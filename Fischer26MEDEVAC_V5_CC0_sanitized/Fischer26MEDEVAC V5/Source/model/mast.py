#!/usr/bin/env python3
# Fischer26MEDEVAC V5 casevac UGV
# RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
# INVENTOR AND DESIGNER: Jan Fischer.
# All rights in this document, in the vehicle design it describes and in the software of this package belong to
# Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.
"""
Overwatch mast + Fischer26E-LE ISR gimbal: geometry, wind, stability, stiffness,
line of sight over obstacles, sensor detection range and cue-to-confirm timeline.

Sensor-only module. No weapon, no fire control.
Values marked ASSUMED are placeholders for the Fischer26E-LE gimbal data the owner holds.

V3: the mast base moves off the consumable cage onto the capsule roof. A 400 mm stub post rises
from the capsule roof (vehicle.hull_roof_m) through the cage roof; the 4.0 m stroke starts at the top
of the stub. Base moment and stress are at the capsule roof. Tip slope is the exact cantilever
superposition plus the rotation of the stub top. Gimbal stabilisation is a stated REQUIREMENT; the
mast-up-on-move interlock (doc 16 FM-MST-022) excludes the mast/hull-bounce coupling case.

V4: mast stiffened (base OD 80 -> 100 mm x 3, tip OD 40 -> 60 mm); mast_mass_kg from the 5-section tube
geometry with collars (+25 %); the gust tip slope (lower bound) shall be <= 25 mrad, which the owner's
60 x 2.5 tip tube does not meet (published as owner_geometry_check), so the tip wall is raised to the
smallest 0.5 mm step that meets it (60 x 4.0, OD unchanged); gimbal stabilisation requirement 0.1 mrad
against <= 25 mrad base motion (250:1, 48 dB); raise time 10 s as a REQUIREMENT on the mast drive.

Reads spec.json, writes mast.json. Pure stdlib, deterministic.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "spec.json")))
V, P, PERF = S["vehicle"], S["params"], S["performance"]
G = 9.81

A = dict(
    # Mast (telescoping, 5 sections, 6061-T6 aluminium; tilt-down base)
    stroke_m=4.0,                 # extension above the top of the stub post
    stub_m=P["cage_standoff_roof_m"],   # V3: stub post, capsule roof -> through the cage roof; V5 FOLLOW-UP: follows the
                                  # roof cage standoff (0.40 -> 0.50 m)
    stub_od_m=0.100, stub_wall_m=0.003,   # stub section = mast base section, 6061-T6 (V4: 80 -> 100 mm)
    cd_stub=1.2,                  # stub drag taken fully exposed (cage slats ignored: conservative)
    stowed_len_m=1.20,
    sections=5,
    base_od_m=0.100, base_wall_m=0.003,   # V4 owner decision (80 -> 100 mm)
    tip_od_m=0.060,                       # V4 owner decision (40 -> 60 mm)
    tip_wall_m=0.004,                     # V4: owner 2.5 mm gives 33.2 mrad > 25 mrad; smallest 0.5 mm step meeting it
    tip_wall_owner_m=0.0025,              # owner-specified tip wall, kept for the comparison (owner_geometry_check)
    tip_slope_max_mrad=25.0,              # V4 requirement: gust tip slope (lower bound) <= 25 mrad
    wall_step_m=0.0005,                   # tube wall increment searched for the tip wall
    section_len_m=1.20,                   # each of the 5 sections = stowed length (overlap 0.2 m at 4.0 m stroke)
    collar_factor=1.25,                   # collars, locks, slide pads on the bare tube mass (owner +25 %)
    E_pa=69e9, yield_pa=240e6, rho_al=2700.0,
    mast_mass_kg=None,            # V4: derived below from the 5-section geometry x collar_factor
    raise_time_s=10.0,            # V4 REQUIREMENT on the mast drive (not a measured value), stationary only
    drive_w=150.0,                # transient, raise/lower only (ASSUMED electrical input)
    drive_eff=0.40,               # ASSUMED drive efficiency (motor + screw/winch), for the lift-power check
    # Gimbal (Fischer26E-LE ISR gimbal) -- ALL ASSUMED until the owner supplies Fischer26E-LE data
    gimbal_mass_kg=1.5,
    gimbal_power_w=P["gimbal_w_each"],   # from calc.py params (hotel budget line)
    gimbal_frontal_area_m2=0.030,
    gimbal_slew_dps=60.0,
    eo_pixel_m=3.0e-6, eo_f_max_m=0.135, eo_h_px=1920,
    ir_pixel_m=12.0e-6, ir_f_m=0.035, ir_h_px=640,
    # Target and criteria
    fpv_critical_dim_m=0.30,      # 7-10 inch FPV, motor-to-motor diagonal
    johnson_detect_px=2.0,        # ~1 cycle across critical dimension (Johnson, 50 % detection)
    johnson_recog_px=6.0,         # ~3 cycles (recognition)
    fpv_speed_ms=30.0,
    radar_bearing_err_deg=5.0,    # cue accuracy from the 24 GHz radar (doc 13), DESIGN INTENT
    # Wind
    rho_air=1.225, cd_tube=1.2, cd_gimbal=1.2,
    v_wind_op_ms=15.0,            # mast-up operating limit
    v_wind_gust_factor=1.5,
    # Gimbal stabilisation REQUIREMENT (V4): residual line-of-sight jitter <= 0.1 mrad for base angular
    # motion up to the 25 mrad slope limit (computed gust slope below it) at frequencies up to 2 Hz.
    los_jitter_req_mrad=0.1, stab_freq_max_hz=2.0,
    # Mast-up-on-move interlock (doc 16 FM-MST-022/023, doc 09 FM-ICD-039): any motion command first
    # auto-stows; stowed-and-locked switch (2 channels) in the traction enable chain.
    interlock_mast_up_on_move_prohibited=True,
    # Horizon: effective earth radius k R_e. Optical (EO/IR) k = 7/6, radio k = 4/3. R_e = 6371 km.
    earth_radius_m=6371e3, k_optical=7.0 / 6.0, k_radio=4.0 / 3.0,
)


def tube_I(od, wall):
    idd = od - 2 * wall
    return math.pi / 64 * (od ** 4 - idd ** 4)


def tube_Z(od, wall):
    return tube_I(od, wall) / (od / 2)


def sections(tip_wall):
    """5 sections, OD and wall linear from base to tip."""
    n = A["sections"]
    return [(A["base_od_m"] + (A["tip_od_m"] - A["base_od_m"]) * i / (n - 1),
             A["base_wall_m"] + (tip_wall - A["base_wall_m"]) * i / (n - 1)) for i in range(n)]


def mast_mass(tip_wall):
    bare = sum(A["rho_al"] * math.pi * (od - w) * w * A["section_len_m"] for od, w in sections(tip_wall))
    return bare, bare * A["collar_factor"]


bare_kg, A["mast_mass_kg"] = mast_mass(A["tip_wall_m"])
secs = sections(A["tip_wall_m"])
nest_gap_mm = [round((secs[i][0] - 2 * secs[i][1] - secs[i + 1][0]) / 2 * 1000, 3) for i in range(len(secs) - 1)]


h_mount = V["hull_roof_m"]                         # V3: stub base on the capsule roof
h_stub_top = h_mount + A["stub_m"]                 # = cage roof plane (roof standoff)
h_sensor = h_stub_top + A["stroke_m"]
h_roof_cam = V["overall_hgt_m"]                    # roof cameras stay on the cage roof
mean_od = (A["base_od_m"] + A["tip_od_m"]) / 2

# ---- wind load (gust) -------------------------------------------------------
v = A["v_wind_op_ms"] * A["v_wind_gust_factor"]
q = 0.5 * A["rho_air"] * v ** 2
F_tube = q * A["cd_tube"] * mean_od * A["stroke_m"]
F_gimbal = q * A["cd_gimbal"] * A["gimbal_frontal_area_m2"]
F_stub = q * A["cd_stub"] * A["stub_od_m"] * A["stub_m"]
# moment at the top of the stub (mast base section) and at the capsule roof (stub base)
M_mast_base = F_tube * A["stroke_m"] / 2 + F_gimbal * A["stroke_m"]
M_base = F_tube * (A["stub_m"] + A["stroke_m"] / 2) + F_gimbal * (A["stub_m"] + A["stroke_m"]) + F_stub * A["stub_m"] / 2
sigma_mast_base = M_mast_base / tube_Z(A["base_od_m"], A["base_wall_m"])
sigma_base = M_base / tube_Z(A["stub_od_m"], A["stub_wall_m"])
V_base = F_tube + F_gimbal + F_stub

# ---- overturning (lateral, about the downwind track outer edge) -------------
# V5 SUSPENSION REDESIGN pass (coordinator): the tipping edge is the track outer edge (track centres / 2 + track width / 2), not
# half the overall width (the overall width is now set by the cage, 2.162 m, which overhangs the tracks)
m_gross = PERF["gross_mass_kg"]
half_track = P["track_centres_m"] / 2 + P["track_width_m"] / 2
M_restore = m_gross * G * half_track
M_overturn = (F_tube * (h_stub_top + A["stroke_m"] / 2) + F_gimbal * h_sensor
              + F_stub * (h_mount + A["stub_m"] / 2))
# side wind on the vehicle body itself (cage envelope as a flat plate, Cd 1.2)
cage = S["cage"]["envelope_m"]
A_side = cage[0] * (V["overall_hgt_m"] - P["ground_clearance_m"])
F_body = q * 1.2 * A_side
M_overturn += F_body * (P["ground_clearance_m"] + (V["overall_hgt_m"] - P["ground_clearance_m"]) / 2)

# ---- stiffness: tip deflection, tip slope and first natural frequency ------
# Mast (stroke L above the stub top) as a uniform cantilever: lower-bound EI = whole stroke as the tip
# tube; mean EI = mean section. Loads: gimbal drag P at the tip, tube drag w = F_tube / L uniform.
# Exact Euler-Bernoulli: delta = P L^3/3EI + w L^4/8EI, slope = P L^2/2EI + w L^3/6EI.
# The stub (length s, EI_s) carries shear V_m = P + wL and moment M_m at its top; its top rotates by
# theta_s = V_m s^2/2EI_s + M_m s/EI_s, and that rotation carries rigidly to the sensor (superposition).
EI_low = A["E_pa"] * tube_I(A["tip_od_m"], A["tip_wall_m"])
EI_mean = A["E_pa"] * tube_I(mean_od, (A["base_wall_m"] + A["tip_wall_m"]) / 2)
EI_stub = A["E_pa"] * tube_I(A["stub_od_m"], A["stub_wall_m"])
L = A["stroke_m"]
s_len = A["stub_m"]
w_tube = F_tube / L
V_m = F_gimbal + F_tube
theta_stub = V_m * s_len ** 2 / (2 * EI_stub) + M_mast_base * s_len / EI_stub
delta_stub_top = V_m * s_len ** 3 / (3 * EI_stub) + M_mast_base * s_len ** 2 / (2 * EI_stub)


def mast_defl(EI):
    return F_gimbal * L ** 3 / (3 * EI) + w_tube * L ** 4 / (8 * EI)


def mast_slope(EI):
    return F_gimbal * L ** 2 / (2 * EI) + w_tube * L ** 3 / (6 * EI)


def slope_lower_bound(tip_wall):
    """Gust tip slope, lower-bound EI (whole stroke as the tip tube) + stub-top rotation."""
    EI_t = A["E_pa"] * tube_I(A["tip_od_m"], tip_wall)
    return F_gimbal * L ** 2 / (2 * EI_t) + w_tube * L ** 3 / (6 * EI_t) + theta_stub


slope_owner = slope_lower_bound(A["tip_wall_owner_m"])
k_ = 0
while slope_lower_bound(A["tip_wall_owner_m"] + k_ * A["wall_step_m"]) * 1000 > A["tip_slope_max_mrad"]:
    k_ += 1
tip_wall_req = round(A["tip_wall_owner_m"] + k_ * A["wall_step_m"], 6)
assert abs(tip_wall_req - A["tip_wall_m"]) < 1e-9, "tip wall %.4f m is not the smallest step meeting the slope limit (%.4f)" % (A["tip_wall_m"], tip_wall_req)
owner_check = dict(tip_tube_mm=[A["tip_od_m"] * 1000, A["tip_wall_owner_m"] * 1000],
                   slope_low_mrad=round(slope_owner * 1000, 2), limit_mrad=A["tip_slope_max_mrad"],
                   meets_limit=slope_owner * 1000 <= A["tip_slope_max_mrad"],
                   mast_mass_kg=round(mast_mass(A["tip_wall_owner_m"])[1], 2),
                   resolution="tip wall raised to %.1f mm (OD unchanged), smallest %.1f mm step with slope <= %.0f mrad"
                              % (tip_wall_req * 1000, A["wall_step_m"] * 1000, A["tip_slope_max_mrad"]))

delta_low, delta_mean = mast_defl(EI_low), mast_defl(EI_mean)
slope_low, slope_mean = mast_slope(EI_low), mast_slope(EI_mean)
slope_total_low = slope_low + theta_stub
slope_total_mean = slope_mean + theta_stub
delta_total_low = delta_low + delta_stub_top + theta_stub * L


def tip_flex(EI):
    """Tip flexibility (m/N) of stub + mast for a unit force at the sensor."""
    return (L ** 3 / (3 * EI) + s_len ** 3 / (3 * EI_stub) + L * s_len ** 2 / (2 * EI_stub)
            + (s_len ** 2 / (2 * EI_stub) + L * s_len / EI_stub) * L)


m_eff = A["gimbal_mass_kg"] + 33.0 / 140.0 * A["mast_mass_kg"]     # Rayleigh, uniform cantilever
fn_low = math.sqrt(1 / tip_flex(EI_low) / m_eff) / (2 * math.pi)
fn_mean = math.sqrt(1 / tip_flex(EI_mean) / m_eff) / (2 * math.pi)

# ---- gimbal stabilisation requirement (D-08) ------------------------------------
ifov_eo_ = A["eo_pixel_m"] / A["eo_f_max_m"]
half_fov_eo = A["eo_h_px"] * ifov_eo_ / 2
rejection = slope_total_low * 1000 / A["los_jitter_req_mrad"]
rejection_req = A["tip_slope_max_mrad"] / A["los_jitter_req_mrad"]
stab = dict(requirement="residual LOS jitter <= %.2f mrad for base angular motion up to %.0f mrad at <= %.0f Hz (%.0f:1, %.0f dB)"
            % (A["los_jitter_req_mrad"], A["tip_slope_max_mrad"], A["stab_freq_max_hz"], rejection_req, 20 * math.log10(rejection_req)),
            los_jitter_req_mrad=A["los_jitter_req_mrad"], base_motion_limit_mrad=A["tip_slope_max_mrad"],
            requirement_rejection_ratio=round(rejection_req), requirement_rejection_db=round(20 * math.log10(rejection_req), 1),
            base_motion_mrad=round(slope_total_low * 1000, 2),
            freq_max_hz=A["stab_freq_max_hz"],
            required_rejection_ratio=round(rejection), required_rejection_db=round(20 * math.log10(rejection), 1),
            computed_within_requirement=rejection <= rejection_req,
            residual_over_half_fov_eo=round(A["los_jitter_req_mrad"] / (half_fov_eo * 1000), 5),
            residual_over_ifov_eo=round(A["los_jitter_req_mrad"] / (ifov_eo_ * 1000), 2),
            residual_inside_half_fov=A["los_jitter_req_mrad"] / 1000 < half_fov_eo,
            status="REQUIREMENT on the Fischer26E-LE gimbal (performance ASSUMED until owner data / test T-MST-02)")

# ---- line of sight over an obstacle ------------------------------------------
def min_visible_alt(h, H, D, R):
    """Lowest target altitude visible at range R behind an obstacle of height H at distance D.
    The sightline through the obstacle top descends when the sensor is above it (H < h), but it still
    hides targets below it; floor at ground level (V3 fix: was 0 whenever H <= h)."""
    return max(0.0, h + (H - h) * R / D)

cases = [
    ("3 m embankment / shrub line at 20 m", 3.0, 20.0),
    ("6 m hedgerow at 40 m", 6.0, 40.0),
    ("12 m forest belt at 50 m", 12.0, 50.0),
]
los = []
for name, H, D in cases:
    for R in (150.0, 300.0):
        los.append(dict(obstacle=name, range_m=R,
                        roof_camera_min_alt_m=round(min_visible_alt(h_roof_cam, H, D, R), 1),
                        mast_min_alt_m=round(min_visible_alt(h_sensor, H, D, R), 1)))

# Horizon to a 50 m FPV cruise altitude, smooth earth: d = sqrt(2 k R_e) (sqrt h1 + sqrt h2).
# Optical (EO/IR) k = 7/6 -> sqrt(2 x 7/6 x 6371 km) = 3.86 km/sqrt(m); radio k = 4/3 -> 4.12 km/sqrt(m).
K_OPT = math.sqrt(2 * A["k_optical"] * A["earth_radius_m"]) / 1000
K_RAD = math.sqrt(2 * A["k_radio"] * A["earth_radius_m"]) / 1000


def horizon_km(h1, h2, k=K_OPT):
    return k * (math.sqrt(h1) + math.sqrt(h2))

# ---- sensor detection range (Johnson) ------------------------------------------
ifov_eo = A["eo_pixel_m"] / A["eo_f_max_m"]
ifov_ir = A["ir_pixel_m"] / A["ir_f_m"]
d = A["fpv_critical_dim_m"]
R_det_eo = d / (A["johnson_detect_px"] * ifov_eo)
R_rec_eo = d / (A["johnson_recog_px"] * ifov_eo)
R_det_ir = d / (A["johnson_detect_px"] * ifov_ir)
R_rec_ir = d / (A["johnson_recog_px"] * ifov_ir)
fov_eo_deg = math.degrees(A["eo_h_px"] * ifov_eo)
fov_ir_deg = math.degrees(A["ir_h_px"] * ifov_ir)

# ---- cue-to-confirm timeline ---------------------------------------------------
slew_worst_s = 180.0 / A["gimbal_slew_dps"]
slew_typ_s = 90.0 / A["gimbal_slew_dps"]
eo_fov_covers_cue = fov_eo_deg >= 2 * A["radar_bearing_err_deg"]
ir_fov_covers_cue = fov_ir_deg >= 2 * A["radar_bearing_err_deg"]
timeline = []
for R0 in (300.0, 150.0):
    t_avail = R0 / A["fpv_speed_ms"]
    timeline.append(dict(detect_range_m=R0, time_to_impact_s=round(t_avail, 1),
                         after_worst_slew_s=round(t_avail - slew_worst_s, 1),
                         after_typ_slew_s=round(t_avail - slew_typ_s, 1)))

# ---- energy ------------------------------------------------------------------
E_raise_wh = A["drive_w"] * A["raise_time_s"] * 2 / 3600     # raise + lower
# Lift power: potential-energy change of the stack over raise_time. Section k (k = 0 is the base, fixed)
# rises k x stroke/(n-1); the gimbal rises the full stroke. Section masses x collar_factor.
sec_kg = [A["rho_al"] * math.pi * (od - w) * w * A["section_len_m"] * A["collar_factor"] for od, w in secs]
lift_work_j = (sum(m * G * k * A["stroke_m"] / (A["sections"] - 1) for k, m in enumerate(sec_kg))
               + A["gimbal_mass_kg"] * G * A["stroke_m"])
P_lift_mech = lift_work_j / A["raise_time_s"]
P_lift_elec = P_lift_mech / A["drive_eff"]
m_kit = P["m_mast_kit"]

out = dict(
    assumptions=A,
    geometry=dict(mount_height_m=round(h_mount, 3), mount="capsule roof (vehicle.hull_roof_m)",
                  stub_m=A["stub_m"], stub_top_m=round(h_stub_top, 3), sensor_height_m=round(h_sensor, 3),
                  roof_camera_height_m=round(h_roof_cam, 3),
                  stowed_len_m=A["stowed_len_m"], n_masts_fitted=P["n_masts"], mount_positions=2),
    wind=dict(gust_ms=v, q_pa=round(q, 1), F_tube_n=round(F_tube, 2), F_gimbal_n=round(F_gimbal, 2),
              F_stub_n=round(F_stub, 2), V_base_n=round(V_base, 1),
              M_mast_base_nm=round(M_mast_base, 1), sigma_mast_base_mpa=round(sigma_mast_base / 1e6, 2),
              M_base_nm=round(M_base, 1), M_base_location="capsule roof (stub base)",
              sigma_base_mpa=round(sigma_base / 1e6, 2),
              base_utilisation=round(sigma_base / A["yield_pa"], 3)),
    stability=dict(M_restore_knm=round(M_restore / 1000, 1), M_overturn_knm=round(M_overturn / 1000, 2),
                   safety_factor=round(M_restore / M_overturn, 1), F_body_n=round(F_body, 1),
                   tipping_lever_m=round(half_track, 4),
                   tipping_lever_basis="track outer edge: track centres / 2 + track width / 2 (was half the overall width, "
                                       "which the cage now sets)",
                   safety_factor_half_oaw_superseded=round(m_gross * G * V["overall_wid_m"] / 2 / M_overturn, 1)),
    stiffness=dict(tip_deflection_low_mm=round(delta_low * 1000, 1), tip_deflection_mean_mm=round(delta_mean * 1000, 1),
                   tip_deflection_total_low_mm=round(delta_total_low * 1000, 1),
                   stub_top_rotation_mrad=round(theta_stub * 1000, 2),
                   mast_slope_low_mrad=round(slope_low * 1000, 1), mast_slope_mean_mrad=round(slope_mean * 1000, 1),
                   pointing_error_low_mrad=round(slope_total_low * 1000, 1),
                   pointing_error_mean_mrad=round(slope_total_mean * 1000, 1),
                   pointing_basis="exact slope P L^2/2EI + w L^3/6EI + stub-top rotation",
                   fn_low_hz=round(fn_low, 2), fn_mean_hz=round(fn_mean, 2),
                   fn_basis="Rayleigh m_eff = M + 33/140 m on the stub+mast tip flexibility",
                   tip_slope_max_mrad=A["tip_slope_max_mrad"],
                   slope_ok=slope_total_low * 1000 <= A["tip_slope_max_mrad"],
                   EI_low_nm2=round(EI_low, 1), EI_mean_nm2=round(EI_mean, 1), EI_stub_nm2=round(EI_stub, 1),
                   m_eff_kg=round(m_eff, 3)),
    owner_geometry_check=owner_check,
    tube_stack=dict(sections_od_wall_mm=[[round(od * 1000, 2), round(w * 1000, 3)] for od, w in secs],
                    section_len_m=A["section_len_m"], bare_kg=round(bare_kg, 2), collar_factor=A["collar_factor"],
                    mast_mass_kg=round(A["mast_mass_kg"], 2),
                    nesting_radial_gap_mm=nest_gap_mm,
                    kit_allowance_kg=P["m_mast_kit"],
                    kit_build_up_kg=round(A["mast_mass_kg"] + A["gimbal_mass_kg"] + 5.0 + 1.5, 2),
                    kit_covers_build_up=P["m_mast_kit"] >= A["mast_mass_kg"] + A["gimbal_mass_kg"] + 5.0 + 1.5,
                    stub_tube_kg=round(A["rho_al"] * math.pi * (A["stub_od_m"] - A["stub_wall_m"]) * A["stub_wall_m"] * A["stub_m"], 3),
                    stub_allowance_kg=P["m_mast_stub_kg"],
                    stub_covers=P["m_mast_stub_kg"] >= A["rho_al"] * math.pi * (A["stub_od_m"] - A["stub_wall_m"]) * A["stub_wall_m"] * A["stub_m"] + 0.7,
                    basis="5 sections, OD and wall linear base -> tip, each section_len_m long; mass x collar_factor; "
                          "kit = mast + gimbal 1.5 + tilt base/actuator 5.0 + cabling 1.5 kg"),
    stabilisation=stab,
    interlock=dict(mast_up_on_move_prohibited=A["interlock_mast_up_on_move_prohibited"],
                   basis="FM-MST-022: any motion command first auto-stows; stowed-and-locked switch in the "
                         "traction enable chain (FM-ICD-039)",
                   hull_bounce_hz=S["suspension"]["hull_bounce_hz"],
                   mast_mode_brackets_hull_bounce=fn_low <= S["suspension"]["hull_bounce_hz"] <= fn_mean,
                   coupling_case_excluded=A["interlock_mast_up_on_move_prohibited"]),
    line_of_sight=los,
    horizon_to_50m_km=dict(basis="optical (EO/IR), k = 7/6", k_km_per_sqrt_m=round(K_OPT, 3),
                           roof=round(horizon_km(h_roof_cam, 50), 1), mast=round(horizon_km(h_sensor, 50), 1)),
    radio_horizon_to_50m_km=dict(basis="radio, k = 4/3", k_km_per_sqrt_m=round(K_RAD, 3),
                                 roof=round(horizon_km(h_roof_cam, 50, K_RAD), 1), mast=round(horizon_km(h_sensor, 50, K_RAD), 1)),
    sensor=dict(ifov_eo_urad=round(ifov_eo * 1e6, 1), ifov_ir_urad=round(ifov_ir * 1e6, 1),
                fov_eo_narrow_deg=round(fov_eo_deg, 2), fov_ir_deg=round(fov_ir_deg, 1),
                R_detect_eo_m=round(R_det_eo), R_recog_eo_m=round(R_rec_eo),
                R_detect_ir_m=round(R_det_ir), R_recog_ir_m=round(R_rec_ir),
                eo_narrow_fov_covers_radar_cue=eo_fov_covers_cue, ir_fov_covers_radar_cue=ir_fov_covers_cue),
    timeline=dict(slew_worst_s=slew_worst_s, slew_typ_s=slew_typ_s, raise_time_s=A["raise_time_s"],
                  raise_time_basis="REQUIREMENT on the mast drive (V4), not a measured value", cases=timeline),
    energy=dict(raise_lower_wh=round(E_raise_wh, 2), gimbal_w=A["gimbal_power_w"],
                lift_work_j=round(lift_work_j, 1), lift_power_mech_w=round(P_lift_mech, 1), lift_power_elec_w=round(P_lift_elec, 1),
                drive_eff=A["drive_eff"],
                drive_w=A["drive_w"], drive_covers_lift=P_lift_elec <= A["drive_w"]),
    mass=dict(kit_each_kg=m_kit, stub_each_kg=P["m_mast_stub_kg"], fitted_kg=(m_kit + P["m_mast_stub_kg"]) * P["n_masts"]),
)
json.dump(out, open(os.path.join(HERE, "mast.json"), "w"), indent=2)

if __name__ == "__main__":
    w, st, sf, se = out["wind"], out["stability"], out["stiffness"], out["sensor"]
    print(f"Sensor height {h_sensor:.3f} m (capsule roof {h_mount:.3f} m + stub {A['stub_m']} m + {A['stroke_m']} m stroke)")
    print(f"Gust {v} m/s: base moment {w['M_base_nm']} N.m, stress {w['sigma_base_mpa']} MPa, util {w['base_utilisation']}")
    print(f"Overturning SF {st['safety_factor']} (restore {st['M_restore_knm']} kN.m vs {st['M_overturn_knm']} kN.m)")
    print(f"Tip deflection {sf['tip_deflection_mean_mm']}-{sf['tip_deflection_low_mm']} mm, fn {sf['fn_low_hz']}-{sf['fn_mean_hz']} Hz, "
          f"slope {sf['pointing_error_mean_mrad']}-{sf['pointing_error_low_mrad']} mrad; stab rejection {stab['required_rejection_ratio']} "
          f"({stab['required_rejection_db']} dB)")
    print(f"EO narrow FOV {se['fov_eo_narrow_deg']} deg, detect {se['R_detect_eo_m']} m, recog {se['R_recog_eo_m']} m; "
          f"IR FOV {se['fov_ir_deg']} deg, detect {se['R_detect_ir_m']} m, recog {se['R_recog_ir_m']} m")
    for c in los:
        print(f"  {c['obstacle']}, R {c['range_m']:.0f} m: roof {c['roof_camera_min_alt_m']} m, mast {c['mast_min_alt_m']} m")
    for t in timeline:
        print(f"  FPV detected at {t['detect_range_m']:.0f} m: {t['time_to_impact_s']} s; after worst slew {t['after_worst_slew_s']} s")
    print(f"Horizon to 50 m target: roof {out['horizon_to_50m_km']['roof']} km, mast {out['horizon_to_50m_km']['mast']} km")
