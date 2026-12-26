#!/usr/bin/env python3
"""
Fischer26MEDEVAC V5 casevac UGV
RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
INVENTOR AND DESIGNER: Jan Fischer.
All rights in this document, in the vehicle design it describes and in the software of this package belong to
Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

structural.py - structural, chassis, cage and litter-isolation checks.
RE-BASELINE: suspension = design B family sized with model/suspension_rules.py (block B); CG height and static stability
(block stability); front-module rails carried in calc.py as the chassis line front_module_rails (params.fm_rails_kg).
Reads model/spec.json (from calc.py), writes model/structural.json.
Every number quoted in docs/02, 03, 07 and 08 comes from here.
All checks are quasi-static hand calculations (Roark plate formulas, beam
formulas, ISO 898-1 bolt data). None replaces FE or test; see the docs.

V4: roof (transverse) and front end-wall (horizontal) T-stiffeners sized here (lightest_T) and checked
against the sections that calc.py carries as explicit mass; plate fields report w/t (small-deflection
validity); structure factor 1.04 allocation; torsion bar sized to 0.85 x allowable at full bump with the
wheel rate kept; litter straps 6.5 kN.

V4b: torsion bar sized on the MOST LOADED road wheel (spec.json mass_distribution, longitudinal CG), bump travel
measured from that wheel's static position; road arm = smallest 10 mm step from 0.47 m keeping the arm angle
<= 30 deg; hatch-frame stiffeners are L sections (flanges turned away from the opening) with flange-outstand,
web-slenderness and tripping-bracket spacing checks.

V5: road arm 0.48 -> 0.52 m (owner decision, params.road_arm_m); torsion bar re-sized on the most loaded wheel to the
V5 baseline target tau <= 0.80 x allowable with the wheel rate kept, arm angle target <= 28 deg; the 265 kg genset
variant is checked on the SAME bar, arm and wheel rate against the limits (tau <= 0.85 x allowable, arm <= 30 deg);
front-module structure check (rails, rail-to-hull bolt groups, deck strip, guard under the fairlead pull); tow-eye
lug plate and pin-hole sizing.

V5 FOLLOW-UP: genset on two S355 adapter flats on the module rails (rails checked with the genset point loads at the flats;
flats checked); deck back to 6 mm, re-checked under the winch, cooling kit, fuel tank and net-cover feet, and under the
winch line-pull reaction; concentric tube-over-bar torsion spring per station (rate kept, bar and tube sized to
tau <= 0.85 x 800 MPa on the peak wheel for the baseline and the 265 kg variant, Donnell torsional buckling of the tube,
installed length and hull clearance); EN 1993-1-8 directional-method fillet welds at the guard posts and the tow-eye
lug; cage standoff per face (side / roof / end); roof stiffener count may be raised by the blast decision.

V5 FINAL MODEL: three-member series torsion spring per station (bar inside an inner tube inside an outer tube, 42CrMo4),
anchored inboard on a bracket on the hull floor: fit (installed <= 0.50 m, >= 50 mm between facing springs), stress in all
three members (baseline and 265 kg variant), Donnell buckling of both tubes, anchor bracket (plate, welds, bolts, floor
pull-through) and its mass; winch on a steel cradle bolted between the module rails (channels, top plate, end bolts) for
the 1.5 x 2 t line pull at the fairlead height at 0 and +-30 deg, rails re-checked under the cradle reaction; the deck no
longer carries the winch.

V5 SUSPENSION REDESIGN (owner decision): the hull torsion springs and anchor brackets are replaced by a trailing arm on the
track-module frame beam and a coil-over spring-damper per road wheel, inside the track loop (block B): track-loop height
(sprocket/idler raise) for the 150 mm bump, arm length and angles, coil-over geometry and motion ratio, wheel path and
clearances, EN 13906-1 54SiCr6 spring (Wahl shear, solid length, buckling, surge), damper coefficient, arm, pivot and beam
local checks, masses. CAD alignment: front-module rails cantilever 1.020 m from the CAD (rail section re-selected), front tow
eyes at the rail tips (rails and rail bolts under 2 W at 0 and +-30 deg), fuel tank at x 1.461 / y +0.095, fairlead x from the CAD.

V5 MASS RECOVERY (owner decisions): spring rule tau_k <= 0.65 Rm with Rm 1700 MPa (54SiCr6 oil-tempered wire, APPROXIMATE) = 1105
MPa at full bump (fatigue by test, doc 10); suspension selection = minimum station mass (spring + damper + arm + pivot) over every
geometry and compliant spring, arm catalogue widened (OD <= spring OD, class 3), pivot pin and bushing length re-optimised (all
utilisations <= 0.8); towing procedure limit 10 deg (rail tow cases 0 / +-10 deg), rail cases under the line pull at the 25 deg
winch procedure limit; rails re-sized from RHS 60x190x4 upward (lightest passing every case).

Usage: python3 structural.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "spec.json")))
P = S["params"]
G = 9.81

# --------------------------------------------------------------------------
# Assumptions local to this script (not in spec.json). Edit here only.
# --------------------------------------------------------------------------
A = dict(
    # Materials
    armox600_yield_mpa=1500.0,     # design intent value for Armox 600T (Rp0.2 typ. >= 1500)
    steel_E_gpa=210.0,
    steel_G_gpa=80.0,
    al6082_yield_mpa=250.0,        # 6082-T6 parent
    al6082_haz_yield_mpa=110.0,    # 6082-T6 HAZ after welding
    al_E_gpa=70.0,
    # Blast-loading design intent (quasi-static, not a blast calculation)
    side_overpressure_kpa=50.0,    # 0.5 bar reflected on side wall / rear door
    roof_overpressure_kpa=100.0,   # 1.0 bar reflected on roof
    dynamic_load_factor=2.0,       # upper bound for an impulsive load on an undamped SDOF
    # Small-deflection validity of the Roark plate formulas (V4). Ideal w/t <= 0.5 (owner); validity limit
    # w/t <= 1.0 (ASSUMED): beyond about 0.5 t membrane action stiffens a clamped plate, so the linear
    # Roark stress and deflection over-predict (conservative); beyond about 1.0 t the linear result is not used.
    plate_w_over_t_ideal=0.5, plate_w_over_t_validity=1.0,
    # Stiffener rules (V4): roof fields utilisation <= 0.5 at DLF 2; stiffener utilisation <= 0.8 (max of
    # bending and web shear, DLF 2); S355 fabricated T catalogue for lightest_T.
    roof_field_util_max=0.5, stiffener_util_max=0.8, s355_fy_mpa=355.0,
    stiff_cat_web_h_mm=list(range(40, 205, 5)), stiff_cat_t_mm=[4.0, 5.0, 6.0, 8.0, 10.0],
    stiff_cat_flange_w_mm=[30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 100.0],
    stiff_web_h_over_t_max=30.0,   # stocky web: no shear-buckling / web-crippling check needed
    stiff_flange_outstand_eps=9.0, # outer-flange outstand c/t <= 9 eps (EN 1993-1-1 Table 5.2, class 1)
    # V4b hatch-frame L stiffeners: local-buckling proportions of DNV-RP-C201 type (approximate, cited as such):
    # flange outstand b_f/t_f <= 0.4 sqrt(E/fy), web h_w/t_w <= 1.35 sqrt(E/fy).
    L_flange_outstand_k=0.4, L_web_slenderness_k=1.35,
    # Rear door: top-hinged, aperture 900 x 650 mm in the rear end wall (CAD plate ID RAMP_DOOR,
    # 910 x 680 x 6 mm). Loading is by telescoping litter slide rails, not a ramp. Keys keep
    # the historical ramp_* names so that nothing downstream breaks.
    ramp_w_m=P["rear_door_w_m"], ramp_h_m=P["rear_door_h_m"], ramp_eff_mm=6.0, n_latches=4, latch_factor=3.0,
    latch_pin_shear_allow_mpa=400.0,  # 42CrMo4 QT pin, tau_allow ~0.6*Rp0.2(700)
    # Shear mounts: four mounts, 20 g vertical, 10 g lateral and longitudinal (inertial design cases).
    # V3: M20 -> M24 10.9 so that friction slip capacity >= 1.25 x the 10 g lateral load per mount
    # (the 1.00 m cell made the capsule heavier and M20 slip fell below 1.0). ISO 898-1 property class 10.9:
    # M24 stress area 353 mm2, proof stress 830 MPa -> proof load 293 kN, f_u 1040 MPa.
    n_mounts=4, mount_g_vert=20.0, mount_g_lat=10.0,
    mount_bolt="M24 10.9", mount_bolt_d_mm=24.0,
    mount_stress_area_mm2=353.0, mount_proof_kn=293.0, mount_uts_mpa=1040.0,
    mount_slip_min_ratio=1.25,
    bolt_K=0.18, preload_frac=0.70,
    # Lifting
    lift_factor=1.5, sling_ratio=2.0, legs_effective=2,
    # Suspension: V5 SUSPENSION REDESIGN rules in block B (SU); the torsion-spring rules (42CrMo4 800 MPa x 0.85, arm angle
    # 30 / 28 deg on 0.52 m arms, three-member spring fit) are retired with the springs
    bump_travel_m=0.15, track_mu=0.8,
    track_pitch_m=P["track_pitch_m"],   # from spec.json params (single source); was a local copy before the mud revision
    track_pretension_frac=0.5,     # of traction-limited tractive effort per track
    # Track module interface
    module_bolts=8, module_g=3.0,
    m16_stress_area_mm2=157.0, m16_proof_kn=130.0, m16_uts_mpa=1040.0, slip_mu=0.2,
    # Obstacle (design intent)
    step_m=0.40, trench_m=0.80,
    # Soft-soil mobility and self-recovery (design intent, mud revision)
    fording_m=0.60,                # design fording depth
    cleat_height_mm=[40.0, 50.0],  # open cleat profile window for mud
    winch_line_pull_t=2.0, winch_rope_m=30.0, winch_rope_breaking_factor=2.0,   # rope MBL >= 2 x line pull
    fairlead_factor=1.5,           # fairlead and its mounting rated at 1.5 x line pull (rope-angle and shock allowance)
    tow_eye_factor=2.0,            # each tow eye rated at 2 x gross weight
    bog_drag_coeff=0.60,           # drag to extract a bogged tracked vehicle, fraction of gross weight (open literature, worst case)
    # Cage
    pg7_caliber_mm=85.0, pg7vl_caliber_mm=93.0, slat_w_mm=30.0, slat_t_mm=5.0,
    frame_sq_mm=40.0, frame_t_mm=3.0, cage_g=2.0, post_pitch_m=1.12,
    al_density=2700.0, qr_pin_d_mm=12.0, n_qr_pins=12, qr_pin_shear_allow_mpa=300.0,
    # Litter isolation
    iso_zeta=0.15, iso_stroke_mm=25.0, strap_kn=6.5, n_straps=4,   # V4: straps 5 -> 6.5 kN each
    strap_util_max=0.75,           # V4 owner rule at 20 g / 10 g
    strap_g_vert=20.0, strap_g_long=10.0,   # litter retention design case, same as the capsule mounts
    track_input_hz=20.0,
)

out = dict(assumptions=A)

# --------------------------------------------------------------------------
# Roark: rectangular plate, all edges fixed, uniform load q.
#   sigma_max = beta*q*b^2/t^2 (centre of long edge), w_max = alpha*q*b^4/(E*t^3)
# --------------------------------------------------------------------------
ROARK = [(1.0, .3078, .0138), (1.2, .3834, .0188), (1.4, .4356, .0226), (1.6, .4680, .0251),
         (1.8, .4872, .0267), (2.0, .4974, .0277)]
ROARK_INF = (.5000, .0284)        # a/b -> infinity (Roark tabulates 2.0 and infinity only beyond 1.8)


def roark(ab):
    """Tabulated points interpolated linearly in a/b up to 2; beyond 2, linearly in b/a towards
    the infinite-strip limit (b/a = 0.5 at the last table point, 0 at infinity)."""
    for (r0, b0, a0), (r1, b1, a1) in zip(ROARK, ROARK[1:]):
        if ab <= r1:
            f = (ab - r0) / (r1 - r0)
            return b0 + f * (b1 - b0), a0 + f * (a1 - a0)
    _, b2, a2 = ROARK[-1]
    f = (1 / ab) / 0.5                # 1 at a/b = 2, 0 at infinity
    return ROARK_INF[0] + f * (b2 - ROARK_INF[0]), ROARK_INF[1] + f * (a2 - ROARK_INF[1])


def plate(name, a_m, b_m, t_mm, q_kpa, design_field=True):
    a, b = max(a_m, b_m), min(a_m, b_m)
    beta, alpha = roark(a / b)
    t = t_mm / 1000
    sig = beta * q_kpa * 1e3 * b ** 2 / t ** 2 / 1e6
    w = alpha * q_kpa * 1e3 * b ** 4 / (A["steel_E_gpa"] * 1e9 * t ** 3) * 1000
    return dict(panel=name, a_m=a, b_m=b, t_mm=t_mm, q_kpa=q_kpa, a_over_b=round(a / b, 2),
                beta=round(beta, 3), sigma_static_mpa=round(sig), sigma_dlf_mpa=round(sig * A["dynamic_load_factor"]),
                w_static_mm=round(w, 1), util_static=round(sig / A["armox600_yield_mpa"], 2),
                util_dlf=round(sig * A["dynamic_load_factor"] / A["armox600_yield_mpa"], 2),
                w_over_t=round(w / t_mm, 2), w_dlf_over_t=round(w * A["dynamic_load_factor"] / t_mm, 2),
                design_field=design_field,
                small_deflection_ideal=bool(w / t_mm <= A["plate_w_over_t_ideal"]),
                small_deflection_valid=bool(w / t_mm <= A["plate_w_over_t_validity"]))


# ---- A. capsule --------------------------------------------------------------
L, W, H = P["cap_len"], P["cap_wid"], P["cap_hgt"]
steel_areal = lambda t: t / 1000 * P["steel_density"]
plates = dict(
    side_wall=dict(t_mm=P["wall_steel_mm"], size_m=[L, H], areal_steel=round(steel_areal(P["wall_steel_mm"]), 1)),
    floor=dict(t_mm=P["wall_steel_mm"], size_m=[L, W], areal_steel=round(steel_areal(P["wall_steel_mm"]), 1)),
    end_wall=dict(t_mm=P["wall_steel_mm"], size_m=[W, H], areal_steel=round(steel_areal(P["wall_steel_mm"]), 1)),
    roof=dict(t_mm=P["roof_steel_mm"], size_m=[L, W], areal_steel=round(steel_areal(P["roof_steel_mm"]), 1)),
)
for k in plates:
    plates[k]["areal_total"] = round(plates[k]["areal_steel"] + P["liner_areal_kg_m2"], 1)

# AEP-55 Vol.1 artillery levels, 20 mm FSP (STANAG 2920) nominal V50 requirement,
# open-literature values - verify against the current AEP-55 edition before any claim.
fsp = dict(mass_g=53.8, dia_mm=20.0)
aep_art = {"L1": dict(dist_m=100, v_ms=520), "L2": dict(dist_m=80, v_ms=630),
           "L3": dict(dist_m=60, v_ms=770), "L4": dict(dist_m=25, v_ms=960)}


def thor_mild_steel(t_mm):
    """Project THOR ballistic-limit equation, mild steel, normal impact, 20 mm FSP.
    V_bl[ft/s] = 10^6.523 * (h*A)^0.906 * m^-0.963 ; h in, A in^2, m grains.
    Mild steel only: gives a FLOOR for high-hardness armour, not a prediction."""
    h = t_mm / 25.4
    area = math.pi / 4 * (fsp["dia_mm"] / 25.4) ** 2
    m_gr = fsp["mass_g"] * 15.432
    v = 10 ** 6.523 * (h * area) ** 0.906 * m_gr ** -0.963
    return v * 0.3048


thor = {k: round(thor_mild_steel(v["t_mm"])) for k, v in plates.items()}

# V3: the 1.00 m cell makes the unstiffened side wall marginal (utilisation ~0.92 with DLF 2,
# deflection ~31 mm, outside thin-plate validity). One horizontal T-stiffener at mid-height on each
# side wall, outside the armour, splits the panel into two 2.5 x 0.5 m fields.
SW_STIFF = dict(n_per_side=1, web_h_mm=130.0, web_t_mm=6.0, out_flange_w_mm=70.0, out_flange_t_mm=8.0,
                eff_flange_t_widths=40, fy_mpa=355.0,
                material="S355 fabricated T (web 130x6, outer flange 70x8), web fillet-welded to the Armox wall "
                         "with austenitic consumable (E307); lightest section with utilisation <= 0.8 under DLF 2")
side_field_h = H / (SW_STIFF["n_per_side"] + 1)
# Left wall carries the 900 x 650 mm side hatch centred on cell height, so a mid-height stiffener
# would cross the opening. Left wall: two stiffeners at the hatch sill and head, continuous over the
# cell length; with vertical members of the same section they form the hatch frame.
HATCH_H = P["side_hatch_h_m"]
left_stiff_z = [(H - HATCH_H) / 2, (H + HATCH_H) / 2]
left_fields = [left_stiff_z[0], left_stiff_z[1] - left_stiff_z[0], H - left_stiff_z[1]]
left_trib = max((left_fields[0] + left_fields[1]) / 2, (left_fields[1] + left_fields[2]) / 2)
# V4 field layout: roof split by roof_stiff_n transverse stiffeners into (n+1) fields of W x L/(n+1);
# front end wall split at mid-height by front_stiff_n stiffener; rear end wall = sill + door + header.
roof_n = P["roof_stiff_n"]
roof_pitch = L / (roof_n + 1)
front_field_h = H / (P["front_stiff_n"] + 1)
rear_sill_h = P["rear_door_sill_m"]
rear_header_h = H - P["rear_door_sill_m"] - P["rear_door_h_m"]
panels = [plate("side wall 6 mm, RIGHT, field between mid-height stiffener and edge", L, side_field_h, P["wall_steel_mm"], A["side_overpressure_kpa"]),
          plate("side wall 6 mm, LEFT, middle field between hatch-sill and hatch-head stiffeners", L, left_fields[1], P["wall_steel_mm"], A["side_overpressure_kpa"]),
          plate("side wall 6 mm, full span, no stiffener credit (V2 basis, comparison only)", L, H, P["wall_steel_mm"], A["side_overpressure_kpa"], False),
          plate("front end wall 6 mm, field between mid-height stiffener and edge", W, front_field_h, P["wall_steel_mm"], A["side_overpressure_kpa"]),
          plate("end wall 6 mm, full span, no stiffener credit (V3 basis, comparison only)", W, H, P["wall_steel_mm"], A["side_overpressure_kpa"], False),
          plate("rear end wall 6 mm, header field above the door", W, rear_header_h, P["wall_steel_mm"], A["side_overpressure_kpa"]),
          plate("rear end wall 6 mm, sill field below the door", W, rear_sill_h, P["wall_steel_mm"], A["side_overpressure_kpa"]),
          plate("roof 8 mm, field between transverse stiffeners", W, roof_pitch, P["roof_steel_mm"], A["roof_overpressure_kpa"]),
          plate("roof 8 mm, full span, no stiffener credit (V3 basis, comparison only)", L, W, P["roof_steel_mm"], A["roof_overpressure_kpa"], False),
          plate("rear door 6 mm, latched edges", A["ramp_h_m"], A["ramp_w_m"], A["ramp_eff_mm"], A["side_overpressure_kpa"])]
design_fields = [pc for pc in panels if pc["design_field"]]
plate_validity = dict(
    ideal_w_over_t=A["plate_w_over_t_ideal"], validity_w_over_t=A["plate_w_over_t_validity"],
    max_w_over_t=max(pc["w_over_t"] for pc in design_fields),
    governing_field=max(design_fields, key=lambda pc: pc["w_over_t"])["panel"],
    all_design_fields_valid=all(pc["small_deflection_valid"] for pc in design_fields),
    fields_above_ideal=[dict(panel=pc["panel"], w_over_t=pc["w_over_t"]) for pc in design_fields if not pc["small_deflection_ideal"]],
    note="w/t from the static Roark deflection; with DLF 2 the dynamic peak is twice (w_dlf_over_t). Comparison rows "
         "(no stiffener credit) are not design fields and are excluded.")

# Side-wall stiffener: fixed-fixed beam over the capsule length, tributary height = one field,
# T-section = web + effective plate flange (40 t, Armox wall).
def t_section(web_h, web_t, fl_w, fl_t, of_w=0.0, of_t=0.0):
    """Plate flange (fl_w x fl_t, the armour wall) + web + optional outer flange; returns I, Z_min, centroid."""
    parts = [(fl_w * fl_t, fl_t / 2, fl_w * fl_t ** 3 / 12),
             (web_h * web_t, fl_t + web_h / 2, web_t * web_h ** 3 / 12),
             (of_w * of_t, fl_t + web_h + of_t / 2, of_w * of_t ** 3 / 12)]
    Atot = sum(a for a, _, _ in parts)
    yc = sum(a * y for a, y, _ in parts) / Atot
    I = sum(i0 + a * (y - yc) ** 2 for a, y, i0 in parts)
    c = max(yc, fl_t + web_h + of_t - yc)
    return I, I / c, yc
tw = P["wall_steel_mm"]
I_st, Z_st, yc_st = t_section(SW_STIFF["web_h_mm"], SW_STIFF["web_t_mm"], SW_STIFF["eff_flange_t_widths"] * tw, tw,
                              SW_STIFF["out_flange_w_mm"], SW_STIFF["out_flange_t_mm"])
w_line = A["side_overpressure_kpa"] * 1e3 * max(side_field_h, left_trib)   # N/m, governing tributary height
M_st = w_line * L ** 2 / 12                                          # fixed ends at the end walls
sig_st = M_st / (Z_st * 1e-9) / 1e6
tau_st = w_line * L / 2 / (SW_STIFF["web_h_mm"] * SW_STIFF["web_t_mm"] * 1e-6) / 1e6   # end shear on the web


def t_check(web_h, web_t, of_w, of_t, plate_t, span, trib, q_kpa, fy=A["s355_fy_mpa"]):
    """Fixed-fixed T-stiffener (plate flange 40 t) under q over a tributary width: bending at the ends
    M = w L^2/12 and web shear V = w L/2, both with DLF 2. Utilisation = max(bending, shear)."""
    I_, Z_, yc_ = t_section(web_h, web_t, 40 * plate_t, plate_t, of_w, of_t)
    w_ = q_kpa * 1e3 * trib
    M_ = w_ * span ** 2 / 12
    V_ = w_ * span / 2
    dlf = A["dynamic_load_factor"]
    sig_ = dlf * M_ / (Z_ * 1e-9) / 1e6
    tau_ = dlf * V_ / (web_h * web_t * 1e-6) / 1e6
    ub, us = sig_ / fy, tau_ / (fy / math.sqrt(3))
    return dict(I_mm4=round(I_), Z_min_mm3=round(Z_), centroid_from_plate_mm=round(yc_, 2),
                line_load_kn_per_m=round(w_ / 1e3, 3), M_end_knm=round(M_ / 1e3, 3), V_end_kn=round(V_ / 1e3, 2),
                sigma_dlf_mpa=round(sig_, 1), tau_dlf_mpa=round(tau_, 1),
                util_bending_dlf=round(ub, 3), util_shear_dlf=round(us, 3), util_dlf=round(max(ub, us), 3),
                area_mm2=web_h * web_t + of_w * of_t, depth_mm=web_h + of_t)


def lightest_T(plate_t, span, trib, q_kpa):
    """Lightest catalogue S355 T (web + outer flange area; tie: shallower) with utilisation <= stiffener_util_max,
    web h/t <= stiff_web_h_over_t_max, outer-flange outstand (b - t_w)/2/t_f <= 9 eps."""
    eps = math.sqrt(235.0 / A["s355_fy_mpa"])
    best = None
    for h in A["stiff_cat_web_h_mm"]:
        for t_w in A["stiff_cat_t_mm"]:
            if h / t_w > A["stiff_web_h_over_t_max"]:
                continue
            for b_f in A["stiff_cat_flange_w_mm"]:
                for t_f in A["stiff_cat_t_mm"]:
                    if (b_f - t_w) / 2 / t_f > A["stiff_flange_outstand_eps"] * eps:
                        continue
                    r = t_check(h, t_w, b_f, t_f, plate_t, span, trib, q_kpa)
                    if r["util_dlf"] <= A["stiffener_util_max"]:
                        key = (r["area_mm2"], r["depth_mm"], h, t_w, b_f, t_f)
                        if best is None or key < best[0]:
                            best = (key, [float(h), t_w], [b_f, t_f])
    return best[1], best[2]
# ---- hatch-frame L stiffeners (V4b) -------------------------------------------------------
# Left-wall sill and head stiffeners and the two hatch verticals are angles: web 130 x 6 on the armour, flange
# 70 x 8 at the web tip on one side only, turned away from the hatch opening (sill flange down, head flange up,
# verticals outboard of the opening). Area and second moment about the axis parallel to the wall equal the T's
# (the flange's lateral position does not enter that I), so the bending check above holds unchanged.
E_mpa = A["steel_E_gpa"] * 1000
root = math.sqrt(E_mpa / A["s355_fy_mpa"])
hw, tw_L = SW_STIFF["web_h_mm"], SW_STIFF["web_t_mm"]
bf, tf = SW_STIFF["out_flange_w_mm"], SW_STIFF["out_flange_t_mm"]
I_L, Z_L, _ = t_section(hw, tw_L, SW_STIFF["eff_flange_t_widths"] * tw, tw, bf, tf)   # same parts, same y-positions
# lateral offset of the free section's centroid from the web mid-plane (angle without the plate flange): the
# shear centre sits at the web/flange junction, so a load through the web plane twists the section
e_lat = bf * tf * (bf - tw_L) / 2 / (hw * tw_L + bf * tf)
n_br = P["tripping_brackets_per_stiff"]
spacing = P["cap_len"] / (n_br + 1)              # brackets equally spaced between the end-wall supports
vert_len = P["side_hatch_h_m"]                   # verticals: span between the sill and head stiffeners, no brackets
br_kg = 0.5 * hw * (bf - tw_L) * 1e-6 * P["tripping_bracket_t_mm"] / 1000 * P["steel_density"]
hatch_L = dict(
    members="left-wall sill and head stiffeners (continuous over the cell length) + 2 x %.2f m hatch verticals" % vert_len,
    section="L (angle), S355: web %gx%g on the armour, flange %gx%g on one side, flanges turned away from the hatch opening"
            % (hw, tw_L, bf, tf),
    area_mm2=hw * tw_L + bf * tf, I_mm4=round(I_L), Z_min_mm3=round(Z_L),
    same_area_and_I_as_T=bool(abs(I_L - I_st) < 1e-6 * I_st),
    E_over_fy_sqrt=round(root, 3),
    flange_outstand_ratio=round(bf / tf, 3), flange_outstand_limit=round(A["L_flange_outstand_k"] * root, 3),
    flange_outstand_ok=bool(bf / tf <= A["L_flange_outstand_k"] * root),
    flange_outstand_util=round(bf / tf / (A["L_flange_outstand_k"] * root), 3),
    web_slenderness_ratio=round(hw / tw_L, 3), web_slenderness_limit=round(A["L_web_slenderness_k"] * root, 3),
    web_slenderness_ok=bool(hw / tw_L <= A["L_web_slenderness_k"] * root),
    web_slenderness_util=round(hw / tw_L / (A["L_web_slenderness_k"] * root), 3),
    proportions_basis="DNV-RP-C201-type stiffener proportions (approximate): b_f/t_f <= 0.4 sqrt(E/fy), "
                      "h_w/t_w <= 1.35 sqrt(E/fy)",
    centroid_offset_from_web_mm=round(e_lat, 2),
    twist_note="the angle's shear centre (web/flange junction) is offset from its centroid, so lateral load through "
               "the web induces twist; tripping brackets at <= %.2f m spacing are specified" % P["tripping_spacing_max_m"],
    tripping_brackets_per_stiffener=n_br, tripping_bracketed_stiffeners=P["hatch_L_stiff_n"],
    tripping_brackets_total=n_br * P["hatch_L_stiff_n"],
    tripping_bracket="S355 triangular plate %g mm, legs %g x %g mm (web height x flange width - web), ASSUMED"
                     % (P["tripping_bracket_t_mm"], hw, bf - tw_L),
    tripping_bracket_each_kg=round(br_kg, 3), tripping_brackets_kg=round(n_br * P["hatch_L_stiff_n"] * br_kg, 2),
    tripping_spacing_m=round(spacing, 4), tripping_spacing_max_m=P["tripping_spacing_max_m"],
    tripping_spacing_ok=bool(spacing <= P["tripping_spacing_max_m"]),
    verticals_unbraced_m=vert_len, verticals_ok=bool(vert_len <= P["tripping_spacing_max_m"]),
    note="bracket mass included in the 'Capsule stiffeners' BOM line (side walls)")

stiffener = dict(spec=SW_STIFF, field_height_m=round(side_field_h, 3), I_mm4=round(I_st), Z_min_mm3=round(Z_st),
                 line_load_kn_per_m=round(w_line / 1e3, 2), M_end_knm=round(M_st / 1e3, 2),
                 sigma_static_mpa=round(sig_st), sigma_dlf_mpa=round(sig_st * A["dynamic_load_factor"]),
                 util_dlf=round(sig_st * A["dynamic_load_factor"] / SW_STIFF["fy_mpa"], 2),
                 tau_dlf_mpa=round(tau_st * A["dynamic_load_factor"], 1),
                 util_shear_dlf=round(tau_st * A["dynamic_load_factor"] / (SW_STIFF["fy_mpa"] / math.sqrt(3)), 3),
                 layout=dict(right_wall_z_m=[round(side_field_h, 3)], left_wall_z_m=[round(z, 3) for z in left_stiff_z],
                             left_fields_m=[round(f, 3) for f in left_fields], governing_tributary_m=round(max(side_field_h, left_trib), 3),
                             hatch_frame_verticals="2 x 0.65 m L sections of the same web and flange closing the 900 mm "
                                                   "hatch opening, flanges turned away from the opening"),
                 mass_kg_total=round((3 * L + 2 * HATCH_H) * (SW_STIFF["web_h_mm"] * SW_STIFF["web_t_mm"]
                                     + SW_STIFF["out_flange_w_mm"] * SW_STIFF["out_flange_t_mm"]) * 1e-6 * P["steel_density"]
                                     + hatch_L["tripping_brackets_total"] * br_kg, 1),
                 sections="right wall: T at mid-height; left wall: L sections (angles) at the hatch sill and head, "
                          "flanges turned away from the opening (sill down, head up), see hatch_L_stiffeners",
                 note="V4: explicit mass, calc.py BOM line 'Capsule stiffeners' (no longer inside the structure factor); "
                      "V4b: incl. %d tripping brackets on the hatch L stiffeners" % hatch_L["tripping_brackets_total"])
assert [SW_STIFF["web_h_mm"], SW_STIFF["web_t_mm"]] == P["side_stiff_web"] and \
    [SW_STIFF["out_flange_w_mm"], SW_STIFF["out_flange_t_mm"]] == P["side_stiff_flange"], "side stiffener differs from calc.py"


# ---- roof and front end-wall stiffeners (V4) ------------------------------------------
# Roof: smallest number of equally spaced transverse stiffeners such that every 8 mm roof field has
# utilisation <= roof_field_util_max at DLF 2 AND w/t <= the ideal 0.5 (new design: both met).
def roof_field(n):
    return plate("roof field", W, L / (n + 1), P["roof_steel_mm"], A["roof_overpressure_kpa"])
roof_n_req = next(n for n in range(0, 20) if roof_field(n)["util_dlf"] <= A["roof_field_util_max"]
                  and roof_field(n)["small_deflection_ideal"])
roof_n_quasi_static = roof_n_req
roof_n_req = max(roof_n_req, P.get("roof_stiff_n_blast", 0))   # V5 FOLLOW-UP: blast decision may raise the count
roof_n_util_only = next(n for n in range(0, 20) if roof_field(n)["util_dlf"] <= A["roof_field_util_max"])
roof_web, roof_fl = lightest_T(P["roof_steel_mm"], W, roof_pitch, A["roof_overpressure_kpa"])
front_web, front_fl = lightest_T(P["wall_steel_mm"], W, front_field_h, A["side_overpressure_kpa"])
assert roof_n_req == P["roof_stiff_n"], "calc.py roof_stiff_n %d, required %d (quasi-static %d, blast %d)" % (
    P["roof_stiff_n"], roof_n_req, roof_n_quasi_static, P.get("roof_stiff_n_blast", 0))
assert roof_web == P["roof_stiff_web"] and roof_fl == P["roof_stiff_flange"], "calc.py roof section is not the lightest_T %s %s" % (roof_web, roof_fl)
assert front_web == P["front_stiff_web"] and front_fl == P["front_stiff_flange"], "calc.py front section is not the lightest_T %s %s" % (front_web, front_fl)
roof_chk = t_check(roof_web[0], roof_web[1], roof_fl[0], roof_fl[1], P["roof_steel_mm"], W, roof_pitch, A["roof_overpressure_kpa"])
front_chk = t_check(front_web[0], front_web[1], front_fl[0], front_fl[1], P["wall_steel_mm"], W, front_field_h, A["side_overpressure_kpa"])
rf_n, rf_n1 = roof_field(roof_n_req), roof_field(roof_n_util_only)
roof_stiffener = dict(
    n=roof_n_req, pitch_m=round(roof_pitch, 4), span_m=W, orientation="transverse, outside the armour, under the cage",
    web_mm=roof_web, outer_flange_mm=roof_fl, plate_flange="40 t = %g mm of the %g mm roof" % (40 * P["roof_steel_mm"], P["roof_steel_mm"]),
    q_kpa=A["roof_overpressure_kpa"], tributary_m=round(roof_pitch, 4), **roof_chk,
    field_util_dlf=rf_n["util_dlf"], field_w_over_t=rf_n["w_over_t"],
    n_quasi_static=roof_n_quasi_static, n_blast=P.get("roof_stiff_n_blast", 0),
    n_for_util_only=roof_n_util_only, n_for_util_only_field_util_dlf=rf_n1["util_dlf"], n_for_util_only_w_over_t=rf_n1["w_over_t"],
    clear_standoff_to_flange_mm=round(P["cage_standoff_roof_m"] * 1000 - roof_chk["depth_mm"]),
    mass_kg=round(roof_n_req * W * roof_chk["area_mm2"] * 1e-6 * P["steel_density"], 2),
    selection="n = max(smallest count with field utilisation <= %.1f (DLF 2) and w/t <= %.1f, blast decision "
              "roof_stiff_n_blast); section = lightest_T at the resulting pitch" % (A["roof_field_util_max"], A["plate_w_over_t_ideal"]))
front_stiffener = dict(
    n=P["front_stiff_n"], z_m=round(front_field_h, 3), span_m=W, orientation="horizontal at mid-height, outside the armour",
    web_mm=front_web, outer_flange_mm=front_fl, plate_flange="40 t = %g mm of the %g mm end wall" % (40 * P["wall_steel_mm"], P["wall_steel_mm"]),
    q_kpa=A["side_overpressure_kpa"], tributary_m=round(front_field_h, 3), **front_chk,
    clear_standoff_to_flange_mm=round(P["cage_standoff_end_m"] * 1000 - front_chk["depth_mm"]),
    mass_kg=round(P["front_stiff_n"] * W * front_chk["area_mm2"] * 1e-6 * P["steel_density"], 2),
    selection="section = lightest_T at 50 kPa, tributary half the cell height")
stiff_rules = dict(catalogue_t_mm=A["stiff_cat_t_mm"], catalogue_flange_w_mm=A["stiff_cat_flange_w_mm"],
                   web_h_range_mm=[A["stiff_cat_web_h_mm"][0], A["stiff_cat_web_h_mm"][-1], 5],
                   web_h_over_t_max=A["stiff_web_h_over_t_max"], flange_outstand_max="9 eps (EN 1993-1-1 Table 5.2, class 1)",
                   util_max=A["stiffener_util_max"], util_definition="max(bending 2M/Z / fy, web shear 2V/(h t_w) / (fy/sqrt3)), fixed-fixed")
side_mass_exact = ((3 * L + 2 * HATCH_H) * (SW_STIFF["web_h_mm"] * SW_STIFF["web_t_mm"] + SW_STIFF["out_flange_w_mm"]
                   * SW_STIFF["out_flange_t_mm"]) * 1e-6 * P["steel_density"] + hatch_L["tripping_brackets_total"] * br_kg)
stiff_mass_sum = side_mass_exact + roof_stiffener["mass_kg"] + front_stiffener["mass_kg"]   # V4b: unrounded side mass
stiffener_mass = dict(side_walls_kg=stiffener["mass_kg_total"], roof_kg=roof_stiffener["mass_kg"],
                      front_end_wall_kg=front_stiffener["mass_kg"], total_kg=round(stiff_mass_sum, 1),
                      calc_bom_kg=S["stiffeners"]["total_kg"], closes_on_bom=abs(stiff_mass_sum - S["stiffeners"]["total_kg"]) < 0.06)

# Structure-factor allowance accounting (V4: calc.py multiplies bare steel + liner by 1.04; stiffeners explicit)
sf_allow = (P["structure_factor"] - 1) * (C_bare_kg := (S["capsule"]["m_steel"] + S["capsule"]["m_liner"]))
structure_factor_allocation = dict(
    structure_factor=P["structure_factor"],
    allowance_kg=round(sf_allow, 1), bare_steel_plus_liner_kg=C_bare_kg,
    weld_metal_kg_est=10.0, door_frame_hinges_latches_kg_est=15.0,
    remaining_kg=round(sf_allow - 10.0 - 15.0, 1),
    stiffeners="explicit BOM line (%.1f kg), not in the allowance" % S["stiffeners"]["total_kg"],
    gross_margin_kg=S["performance"]["gross_mass_kg"] - round(S["performance"]["gross_mass_kg"] / (1 + P["m_margin_frac"])),
    note="weld and door-hardware masses are estimates verified at the weigh-in hold point (doc 11)")
structure_factor_allocation["closes"] = structure_factor_allocation["remaining_kg"] >= 0

# Rear door and latches
ramp_area = A["ramp_w_m"] * A["ramp_h_m"]
ramp_mass = ramp_area * (steel_areal(A["ramp_eff_mm"]) + P["liner_areal_kg_m2"])
ramp_blast_kn = A["side_overpressure_kpa"] * ramp_area
latch_design_kn = ramp_blast_kn * A["latch_factor"] / A["n_latches"]
pin_area = latch_design_kn * 1e3 / A["latch_pin_shear_allow_mpa"]   # single shear
pin_d = math.sqrt(4 * pin_area / math.pi)
pin_d_double = math.sqrt(4 * pin_area / 2 / math.pi)
door = dict(area_m2=ramp_area, mass_kg=round(ramp_mass), blast_total_kn=round(ramp_blast_kn),
            design_total_kn=round(ramp_blast_kn * A["latch_factor"]), per_latch_kn=round(latch_design_kn, 1),
            inertia_10g_kn=round(ramp_mass * 10 * G / 1000, 1),
            pin_d_single_shear_mm=round(pin_d, 1), pin_d_double_shear_mm=round(pin_d_double, 1), pin_d_selected_mm=20)

# Shear mounts: capsule (armour + fit-out) + payload
bom = {r[0].split(":")[0]: r[1] for r in S["bom"]}
m_capsule = S["capsule"]["m_armour_total"] + S["stiffeners"]["total_kg"] + P["m_capsule_fitout"]   # V4: + explicit stiffeners
m_payload = P["casualties"] * P["casualty_mass_kg"] + P["kit_mass_kg"]
m_cp = m_capsule + m_payload
Fv = m_cp * G * A["mount_g_vert"] / A["n_mounts"] / 1000
Fl = m_cp * G * A["mount_g_lat"] / A["n_mounts"] / 1000
shear_cap = 0.6 * A["mount_uts_mpa"] * A["mount_stress_area_mm2"] / 1000
preload = A["preload_frac"] * A["mount_proof_kn"]
torque = A["bolt_K"] * A["mount_bolt_d_mm"] / 1000 * preload * 1e3
interact = (Fv / A["mount_proof_kn"]) ** 2 + (Fl / shear_cap) ** 2
slip = preload * A["slip_mu"]
mounts = dict(bolt=A["mount_bolt"], m_capsule_kg=m_capsule, m_payload_kg=m_payload, m_capsule_plus_payload_kg=m_cp,
              per_mount_vert_kn=round(Fv, 2), per_mount_lat_kn=round(Fl, 2),
              bolt_proof_kn=A["mount_proof_kn"], bolt_shear_cap_kn=round(shear_cap, 1),
              tension_util=round(Fv / A["mount_proof_kn"], 3), shear_util=round(Fl / shear_cap, 3),
              interaction=round(interact, 4), preload_kn=round(preload, 1), torque_nm=round(torque, -1),
              slip_cap_kn=round(slip, 2), slip_ratio=round(slip / Fl, 3),
              slip_ok=slip >= A["mount_slip_min_ratio"] * Fl)

# Lifting (capsule lifted empty: armour + fit-out)
sling_angle = math.degrees(math.acos(1 / A["sling_ratio"]))   # 2:1 => 60 deg to horizontal
W_lift = m_capsule * G / 1000
per_leg = A["lift_factor"] * W_lift / (A["legs_effective"] * math.sin(math.radians(sling_angle)))
lifting = dict(m_lift_kg=m_capsule, design_kg=round(A["lift_factor"] * m_capsule), sling_angle_deg=round(sling_angle),
               per_eye_kn=round(per_leg, 2), per_eye_kg=round(per_leg * 1000 / G), eye_wll_selected_t=1.0,
               horizontal_component_per_eye_kn=round(per_leg * math.cos(math.radians(sling_angle)), 2))

out["capsule"] = dict(plates=plates, fsp=fsp, aep55_artillery=aep_art, thor_mild_steel_v50_ms=thor,
                      panel_checks=panels, plate_validity=plate_validity, side_wall_stiffener=stiffener,
                      hatch_L_stiffeners=hatch_L, roof_stiffener=roof_stiffener,
                      front_end_wall_stiffener=front_stiffener, stiffener_rules=stiff_rules, stiffener_mass=stiffener_mass,
                      structure_factor_allocation=structure_factor_allocation, door=door, mounts=mounts, lifting=lifting)

# ---- B. chassis --------------------------------------------------------------
sp = S["suspension"]
MD = S["mass_distribution"]
VR = S["variants"][P["variant_name"]]

# ---- RE-BASELINE: coil-over suspension design B family (owner decision 1), per road-wheel station inside the track module ----
# Trailing arm on the frame beam; coil-over from a lug (on a saddle / doubler) on the arm to a real upper bracket (clevis plates,
# transverse SHS outrigger, RHS post on the beam top); SKF GE..ES spherical bearings in both eyes; internal MCU jounce bumper on the
# damper shaft. The rule set is model/suspension_rules.py (executed below in its own namespace). The geometry key (arm length,
# lug position f, lug height e, coil-over angle at rebound, pivot height step) and the spring (d, D) are the SELECTION of the
# RE-BASELINE station search (grid and result summary in suspension.selection); this block re-sizes that station at the published
# loads from first principles (zero-preload root of the selected spring by bisection, parts, clearances, additions) and asserts
# that it meets every rule and that calc.py carries its masses and geometry.
import collections as _collections
import sys as _sys
_sys.path.insert(0, HERE)
import calc as _calc_mod      # CAD FINDINGS CLOSED: calc.py geometry relations (rear tow frame), single source
_NS = dict(P=P, S=S, sp=sp, MD=MD, VR=VR, A=dict(s355_fy_mpa=A["s355_fy_mpa"]), math=math, collections=_collections, json=json, os=os)
exec(compile(open(os.path.join(HERE, "suspension_rules.py")).read(), "suspension_rules.py", "exec"), _NS)
N_ = _NS
SU = N_["SU"]
SB = dict(arm_L_m=0.345, mount_f=0.95, lug_e_m=0.1475, alpha_deg=52.5, pivot_dz_m=0.0, spring_d_mm=19.5, spring_D_mm=114.0,
          search=json.loads('{"rule": "raise: the smallest 10 mm step at or above the wheel-rule raise at which a compliant station exists; station: the lightest compliant key (L, f, e, alpha, dz) and spring (d, D) at the converged loads; idler offset held at 0.12 m during the search", "raise_steps": {"0.20": "no pass: development grids of 145 + 440 + 178 keys (earlier loads, gross ~4.25 t, the full CAD-findings rule set)", "0.21": "one pass at the earlier loads ((0.345, 0.875, 0.1425, 55.0), spring 19.5 x 113) in 173 keys; at the band-0.54 m spiral loads (gross 4319 kg, wheel rate 45.98 N/mm) the 51-key neighbourhood of that pass gave no pass with the idler offset at 0.12, 0.14 and 0.16 m (153 evaluations; the former pass fails spring buckling at the 3 g stroke or the 35 mm band rule); not repeated at the final loads", "0.22": "full grid at the band-0.55 loads (wheel rate 46.23 N/mm): 221 keys (L 0.33..0.35, f 0.85..0.975, e 0.135..0.1475, alpha 52.5..57.5 deg, dz 0), 20 keys pass the rules without the static-load rule; with the static-load rule (spring force at the peak static position within 2 % of the static load) those 20 keys re-evaluated at the final loads (46.24 N/mm): 17 pass"}, "method": "per key: every admissible spring (d, D) over the 0.30..0.50 m coil-over range, every zero-preload root bisected, roots in spring-mass order: parts, clearances (35 band / 15 moving / 10 fixed, saddle and coil-over ends in the shapes, 5 mm eye gaps), additions; all passing roots kept", "scripts": "SCRATCH/cf/susp/harness.py, probe_full.py (results n21.jsonl, n21b.jsonl, n21c.jsonl, n22.jsonl, n22b.jsonl, n22w55.jsonl, conv_2.jsonl); SCRATCH/cf/tools/converge.py; not re-run in the chain", "edge_note": "selected key interior in L (0.33..0.35), f (0.85..0.975), e (0.135..0.1475) and alpha (52.5..57.5 deg); dz != 0 not searched at the 0.22 raise", "passing": [{"key": [0.345, 0.95, 0.1475, 52.5, 0.0], "total_kg": 26.8516, "station_kg": 26.7905, "spring": [19.5, 114.0]}], "converged_reselection": "the mass spiral moved the band to 0.55 m; the static-load rule (an existing proofs.py claim) was added to the station rules after the lightest grid pass (0.34, 0.95, 0.145, 53.75; 19.5 x 112) failed it (+2.23 %); lightest at the final loads: (0.345, 0.925, 0.145, 53.75, 0), spring 19.5 x 113", "n_keys": 221, "selected_total_kg": 26.8516, "loads": "HULL HARD POINTS final published loads (gross 4638 kg, band 0.57 m, contact 2.90 m, wheel rate 48.26 N/mm); passing list = station + bump stop (0.0611 kg)", "final_engineering_pass": {"loads": "final FINAL-PASS loads (gross 4407 kg, wheel rate 45.92 N/mm at 0.22; the 0.21 copy re-settled to 45.92 before the grid)", "grid": "the 221-key grid of the 0.22 search (L 0.33..0.35, f 0.85..0.975, e 0.14..0.15, alpha 52.5..55 deg, dz 0), rules unchanged", "raise_0_21": {"n_keys": 221, "passing": [{"key": [0.35, 0.9, 0.1425, 53.75, 0.0], "total_kg": 26.2848, "station_kg": 26.2263, "spring": [19.5, 114.0]}, {"key": [0.345, 0.875, 0.145, 55.0, 0.0], "total_kg": 26.4766, "station_kg": 26.4223, "spring": [19.5, 112.0]}], "adopted_comparison": "lightest 0.21 pass (0.35, 0.9, 0.1425, 53.75; 19.5 x 114) re-converged: station 26.226 kg (vs 26.043), wheel rate 45.94, GP margin 8.20 % (headroom 9.7 kg) vs 8.26 % (12.4 kg), band clearance 35.0 vs 36.3 mm, moving 15.0 vs 15.0, fixed 23.5 vs 18.5 mm, idler-rule clearance 26.7 vs 40.2 mm", "decision": "NOT adopted: compliant, but heavier and with smaller GP, band and idler margins; 0.22 kept"}, "raise_0_22": {"n_keys": 221, "n_passing_keys": 31, "passing_lightest": [{"key": [0.345, 0.925, 0.145, 53.75, 0.0], "total_kg": 26.075, "station_kg": 26.0147, "spring": [19.5, 112.0]}, {"key": [0.34, 0.925, 0.1475, 53.75, 0.0], "total_kg": 26.1038, "station_kg": 26.0427, "spring": [19.5, 114.0]}, {"key": [0.35, 0.9, 0.145, 53.75, 0.0], "total_kg": 26.1317, "station_kg": 26.0706, "spring": [19.5, 113.0]}, {"key": [0.34, 0.925, 0.145, 53.75, 0.0], "total_kg": 26.1623, "station_kg": 26.1038, "spring": [19.5, 112.0]}, {"key": [0.345, 0.9, 0.1475, 53.75, 0.0], "total_kg": 26.1698, "station_kg": 26.1087, "spring": [19.5, 115.0]}, {"key": [0.35, 0.9, 0.1425, 53.75, 0.0], "total_kg": 26.1787, "station_kg": 26.1176, "spring": [19.5, 111.0]}, {"key": [0.345, 0.9, 0.145, 53.75, 0.0], "total_kg": 26.2075, "station_kg": 26.149, "spring": [19.5, 113.0]}, {"key": [0.34, 0.875, 0.145, 53.75, 0.0], "total_kg": 26.2121, "station_kg": 26.1556, "spring": [19.5, 114.0]}], "selection": "the grid-lightest (0.345, 0.925, 0.145, 53.75; 19.5 x 112) has no self-consistent fixed point at these loads: re-sizing alternates the station 26.0147 / 26.0273 kg (bump stop 0.0603 / 0.0611) and the wheel-rate rule 45.91 / 45.92 N/mm without end; SELECTED the next lightest, (0.34, 0.925, 0.1475, 53.75; 19.5 x 114), a stable fixed point (station 26.0427 + bump stop 0.0611 kg)"}, "scripts": "SCRATCH/fin/susp/probe_full.py, harness.py (grid21.jsonl, grid22.jsonl); SCRATCH/fin/tools/converge.py, adopt.py, spiral.py"}, "hull_hard_points_pass": {"loads": "HULL HARD POINTS spiral loads (band 0.56 m, contact 2.90 m, gen 28 kW, gross ~4.57 t, wheel rate 47.44 N/mm before re-settling)", "grid": "the same 221-key grid at the 0.22 raise (L 0.33..0.35, f 0.85..0.975, e 0.14..0.15, alpha 52.5..55 deg, dz 0), rules unchanged, idler offset 0.12 m", "n_keys": 221, "n_passing_keys": 4, "passing": [{"key": [0.335, 0.95, 0.145, 52.5, 0.0], "station_kg": 26.2048, "spring": [19.5, 114.0]}, {"key": [0.35, 0.925, 0.145, 52.5, 0.0], "station_kg": 26.7596, "spring": [19.5, 114.0]}, {"key": [0.345, 0.925, 0.145, 52.5, 0.0], "station_kg": 26.8161, "spring": [19.5, 114.0]}, {"key": [0.35, 0.925, 0.1475, 53.75, 0.0], "station_kg": 27.4803, "spring": [20.0, 115.0]}], "edge_note": "the lightest passing key has alpha 52.5 deg, the grid\'s lower alpha bound (not searched below); L 0.335 interior", "previous_selection": "(0.34, 0.925, 0.1475, 53.75; 19.5 x 114) does NOT pass at these loads", "scripts": "SCRATCH/hp/susp/probe_full.py, harness.py (grid_hp1.jsonl); SCRATCH/hp/tools/spiral.py, adopt.py", "second_grid": {"loads": "after the end liners were added (wheel rate 48.16 N/mm, band 0.57 m, contact 2.90 m, gen 28.5 kW)", "n_keys": 221, "passing": [{"key": [0.345, 0.95, 0.1475, 52.5, 0.0], "station_kg": 26.8152, "spring": [19.5, 114.0]}], "note": "only ONE key passes the unchanged rules (alpha 52.5 deg = the grid\'s lower bound); the first-grid selection (0.335, 0.95, 0.145, 52.5) fails at these loads", "scripts": "SCRATCH/hp/susp/grid_hp2.jsonl"}, "final_grid": {"n_keys": 221, "n_passing": 1, "scripts": "SCRATCH/hp/susp/grid_hp_final.jsonl", "note": "re-run at the final published loads: the selected key is the only passing key of the unchanged 221-key grid (alpha 52.5 deg is the grid lower bound; not searched below)"}}, "previous_pass_selection_record": {"passing": [{"key": [0.345, 0.925, 0.145, 53.75, 0.0], "total_kg": 26.0538, "station_kg": 25.9928, "spring": [19.5, 113.0]}, {"key": [0.34, 0.925, 0.1475, 53.75, 0.0], "total_kg": 26.0922, "station_kg": 26.0311, "spring": [19.5, 115.0]}, {"key": [0.345, 0.925, 0.1425, 53.75, 0.0], "total_kg": 26.1207, "station_kg": 26.0596, "spring": [19.5, 111.0]}, {"key": [0.34, 0.925, 0.145, 53.75, 0.0], "total_kg": 26.1327, "station_kg": 26.0716, "spring": [19.5, 113.0]}, {"key": [0.34, 0.9, 0.145, 53.75, 0.0], "total_kg": 26.2503, "station_kg": 26.1919, "spring": [19.5, 114.0]}, {"key": [0.34, 0.95, 0.1475, 53.75, 0.0], "total_kg": 26.2797, "station_kg": 26.2186, "spring": [19.5, 113.0]}, {"key": [0.34, 0.9, 0.1425, 53.75, 0.0], "total_kg": 26.2828, "station_kg": 26.2262, "spring": [19.5, 112.0]}, {"key": [0.345, 0.925, 0.1475, 53.75, 0.0], "total_kg": 26.335, "station_kg": 26.2739, "spring": [19.5, 114.0]}, {"key": [0.34, 0.9, 0.1475, 53.75, 0.0], "total_kg": 26.3507, "station_kg": 26.2941, "spring": [19.5, 115.0]}, {"key": [0.345, 0.925, 0.1425, 52.5, 0.0], "total_kg": 26.3855, "station_kg": 26.3265, "spring": [19.5, 115.0]}, {"key": [0.34, 0.925, 0.1475, 53.75, 0.0], "total_kg": 26.4118, "station_kg": 26.3533, "spring": [19.5, 114.0]}, {"key": [0.345, 0.9, 0.1475, 53.75, 0.0], "total_kg": 26.4314, "station_kg": 26.373, "spring": [19.5, 115.0]}, {"key": [0.345, 0.9, 0.145, 53.75, 0.0], "total_kg": 26.466, "station_kg": 26.4094, "spring": [19.5, 113.0]}, {"key": [0.345, 0.95, 0.1425, 52.5, 0.0], "total_kg": 26.4847, "station_kg": 26.4237, "spring": [19.5, 114.0]}, {"key": [0.345, 0.875, 0.145, 53.75, 0.0], "total_kg": 26.5451, "station_kg": 26.4885, "spring": [19.5, 114.0]}, {"key": [0.345, 0.9, 0.1475, 53.75, 0.0], "total_kg": 26.5564, "station_kg": 26.4998, "spring": [19.5, 114.0]}, {"key": [0.34, 0.875, 0.145, 53.75, 0.0], "total_kg": 26.609, "station_kg": 26.5546, "spring": [19.5, 114.0]}], "selected_total_kg": 26.0538, "n_keys": 221, "loads": "passing list at the final published loads (masses = station + bump stop)", "converged_reselection": "the mass spiral moved the band to 0.55 m; the static-load rule (an existing proofs.py claim) was added to the station rules after the lightest grid pass (0.34, 0.95, 0.145, 53.75; 19.5 x 112) failed it (+2.23 %); lightest at the final loads: (0.345, 0.925, 0.145, 53.75, 0), spring 19.5 x 113"}}'))
k_w, F_mean, F_pk_b, F_pk_v = N_["k_w"], N_["F_mean"], N_["F_pk_b"], N_["F_pk_v"]
z_free, z_ride, z_stop, z_3g, z_top = N_["z_free"], N_["z_ride"], N_["z_stop"], N_["z_3g"], N_["z_top"]
z_stat_b, z_stat_v, z_bump_b, trav, F3 = N_["z_stat_b"], N_["z_stat_v"], N_["z_bump_b"], N_["trav"], N_["F3"]
r_env, r_w, t_band = N_["r_env"], N_["r_w"], N_["t_band"]
# raise rule (suspension_rules.py header): the wheel-clearance raise is a LOWER bound; the published raise is the smallest 10 mm step at
# which a compliant station exists. CAD FINDINGS CLOSED: with the saddle, the coil-over ends and the 5 mm eye gaps in the clearance
# model the station search found no compliant station at the wheel-rule raise (search recorded in SB["search"], not re-run here)
assert P["sprocket_raise_m"] >= N_["_raise_req"] - 1e-9 and abs(round(P["sprocket_raise_m"] / SU["raise_step_m"]) * SU["raise_step_m"] - P["sprocket_raise_m"]) < 1e-9, \
    "sprocket_raise_m %.3f is below the wheel-clearance raise %.3f or off the 10 mm steps" % (P["sprocket_raise_m"], N_["_raise_req"])
_L, _f, _e, _al = SB["arm_L_m"], SB["mount_f"], SB["lug_e_m"], SB["alpha_deg"]
_zp0 = N_["pivot_z"](_L)
assert _zp0 is not None, "no admissible pivot height for the selected arm"
z_p = round(_zp0 + SB["pivot_dz_m"], 4)
_hb = next((h for h in SU["beam_h_cat_mm"] if z_p + SU["pivot_edge_m"] <= N_["z_beam_bot"] + h / 1000 + 1e-9), None)
assert _hb is not None


def _roots(dd, DD, step=0.001):
    """Zero-preload roots l_reb = L0(l_reb) + seat allowance of the selected spring over the coil-over length range (bisection)."""
    out_, prev = [], None
    for i in range(int(0.20 / step) + 1):
        l = 0.30 + step * i
        g = N_["lc_geom"](_L, z_p, _f, _e, _al, l)
        K = N_["lc_kin"](g) if g else None
        s_ = N_["spring_check"](dd, DD, K["ks"] / 1000, K["ks"] * K["ds"], K["ds"] * 1000) if K else None
        gp = (s_["L0_mm"] / 1000 + SU["seat_allow_m"] - l) if s_ else None
        if prev and gp is not None and prev[1] * gp < 0:
            lo, hi, glo, ok_ = prev[0], l, prev[1], True
            for _ in range(50):
                mid = (lo + hi) / 2
                gm_ = N_["lc_geom"](_L, z_p, _f, _e, _al, mid)
                Km = N_["lc_kin"](gm_) if gm_ else None
                sm = N_["spring_check"](dd, DD, Km["ks"] / 1000, Km["ks"] * Km["ds"], Km["ds"] * 1000) if Km else None
                if sm is None:
                    ok_ = False
                    break
                gmv = sm["L0_mm"] / 1000 + SU["seat_allow_m"] - mid
                if gmv * glo > 0:
                    lo, glo = mid, gmv
                else:
                    hi = mid
            if ok_:
                lr = sm["L0_mm"] / 1000 + SU["seat_allow_m"]
                if lr <= SU["l_ext_max_m"] and lr >= 2 * Km["ds"] + SU["dead_len_m"]:
                    out_.append((sm["mass_kg"], mid, gm_, sm, Km))
        prev = (l, gp) if gp is not None else None
    return sorted(out_, key=lambda r: r[0])


_cands = []
for _m, _l, GEO, SPR, KIN in _roots(SB["spring_d_mm"], SB["spring_D_mm"]):
    DP = N_["lc_parts"](GEO, KIN, SPR, _hb, "plane")
    if DP is None:
        continue
    W0 = N_["lc_clear"](GEO, DP, SPR)
    if N_["lc_viol"](W0) > 1e-9:
        continue
    RES = N_["station_with_additions"](GEO, SPR, KIN, DP)
    if RES["ok"]:
        _cands.append((RES["station_kg"], _l, GEO, SPR, KIN, DP, W0, RES))
assert _cands, "the selected station does not meet every rule at the published loads"
_cands.sort(key=lambda c: c[0])
_, l_reb, GEO, SPR, KIN, DP, W0, RES = _cands[0]
susp_compliant = True
UB, BS, BR = RES["upper_bracket"], RES["bump_stop"], RES["bearing"]
st_kg = RES["station_kg"]
bs_kg = RES["bump_stop_kg"]
for nm_, pv_, mv_, tol_ in (("susp_station_kg", P["susp_station_kg"], st_kg, 5e-4), ("susp_bump_stop_kg", P["susp_bump_stop_kg"], bs_kg, 5e-4),
                            ("susp_arm_L_m", P["susp_arm_L_m"], _L, 1e-9), ("susp_pivot_z_m", P["susp_pivot_z_m"], z_p, 1e-9),
                            ("susp_beam_h_mm", P["susp_beam_h_mm"], _hb, 1e-9), ("susp_beam_bot_z_m", P["susp_beam_bot_z_m"], N_["z_beam_bot"], 1e-9),
                            ("susp_z_stop_m", P["susp_z_stop_m"], round(z_stop, 4), 1e-9), ("susp_arm_y_mm", P["susp_arm_y_mm"], SU["y_arm_mm"], 1e-9),
                            ("susp_wheel_y0_mm", P["susp_wheel_y0_mm"], N_["y_wheel"][0], 1e-9),
                            ("susp_arm_od_mm", P["susp_arm_od_mm"], DP["arm"]["od_mm"], 1e-9)):
    assert abs(pv_ - mv_) <= tol_, "calc.py %s %.4f differs from the sized %.4f" % (nm_, pv_, mv_)
# ---- per-state wheel path ----
_xs = MD["wheel_stations_m"]
_th_r = N_["_theta"](_L, z_p, z_ride)
_xP = [x + _L * math.cos(_th_r) for x in _xs]

# ---- CAD FINDINGS CLOSED (owner decision 1): idler position rule ----
# Station 1's upper-bracket post stood in the idler axle boss (CAD clash). A handed station-1 bracket cannot clear: the region ahead of
# the upper eye is the boss within 90 mm, a post behind the eye leaves the outrigger in the boss, and turning the clevis upward puts the
# outrigger into the spring at the bump stop or the top run under 35 mm. The idler (front axle boss, stub axle, idler wheel,
# tensioner) moves forward instead by idler_dx_m (a design input, 0.12 m): rule: every station-1 fixed part >= clear_fix (10 mm,
# ASSUMED assembly / weld-access rule) from the idler boss ring and stub axle (side view, parts within 10 mm laterally). The idler x
# also sets the front band ramp and so the pivot height of the ramp rule (suspension_rules.py pivot_z): the station search ran with
# the idler at this offset, so the offset is held there (the smallest 5 mm step that clears this station is reported, not adopted:
# adopting it moves the ramp, the pivot height and the station, and the station search was not repeated for each idler offset).
_D2 = dict(DP, pins=dict(DP["pins"], U=BR["d_mm"]), saddle=RES["saddle"])
_st1_fx = N_["shapes_real"](GEO, _D2, SPR, _xP[0], None, UB, None)[0]


def _idler_clear(dx):
    xa, zi = P["drive_sprocket_x_abs_m"] + dx, N_["z_id"]
    caps = [N_["_cap"]((xa, zi), (xa, zi), P["ext_boss_R_m"], SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"], "boss_ring", False),
            N_["_cap"]((xa, zi), (xa, zi), N_["LC"]["stub_axle_r_m"], SU["edge_mm"] + SU["beam_b_mm"], 270.0, "stub_axle", False)]
    best = (9.9, "")
    for sh in _st1_fx:
        for c in caps:
            if N_["_lat_gap"](sh, c) >= SU["clear_fix_m"] * 1000 - 1e-9:
                continue
            v = N_["_dist"](sh, c)
            if v < best[0]:
                best = (v, "st1 %s / idler %s" % (sh["tag"], c["tag"]))
    return best


idler_dx_req = next(round(0.005 * i, 3) for i in range(200) if _idler_clear(0.005 * i)[0] >= SU["clear_fix_m"] - 1e-9)
assert _idler_clear(P["idler_dx_m"])[0] >= SU["clear_fix_m"] - 1e-9 and idler_dx_req <= P["idler_dx_m"] + 1e-9, \
    "idler offset %.3f m leaves %.1f mm to station 1 (rule 10 mm)" % (P["idler_dx_m"], _idler_clear(P["idler_dx_m"])[0] * 1000)
_bm_sel = N_["frame_beam"](_hb, _L, z_p)[1]
_outl = {tag: N_["ext_outline"](_bm_sel, P["ext_boss_R_m"], sx) for sx, tag in ((1, "front"), (-1, "rear"))}
for _tag in ("front", "rear"):
    _pub = S["chassis"]["beam"]["ext_outline_%s_m" % _tag]
    assert len(_pub) == len(_outl[_tag]) and max(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(_pub, _outl[_tag])) < 5e-5, \
        "calc.py extension outline (%s) differs from suspension_rules.py ext_outline by more than 0.05 mm (calc uses the rounded bump-stop height)" % _tag
idler_rule = dict(idler_dx_m=P["idler_dx_m"], idler_x_m=P["idler_x_abs_m"], sprocket_x_m=P["drive_sprocket_x_abs_m"],
                  clear_at_dx_mm=round(_idler_clear(P["idler_dx_m"])[0] * 1000, 1), tag_at_dx=_idler_clear(P["idler_dx_m"])[1],
                  smallest_clearing_step_m=idler_dx_req,
                  clear_at_dx0_mm=round(_idler_clear(0.0)[0] * 1000, 1), rule_mm=SU["clear_fix_m"] * 1000,
                  basis="idler (front axle boss) forward offset, design input held at the station-search position; rule: every station-1 "
                        "fixed part >= 10 mm from the idler boss ring (R %.0f) and stub axle (R %.0f) in side view (owner decision 1; handed "
                        "station-1 bracket not feasible, see structural.py comment); the sprocket stays. smallest_clearing_step_m is "
                        "information (a smaller offset moves the band ramp, the pivot height and the station)" % (P["ext_boss_R_m"] * 1000, N_["LC"]["stub_axle_r_m"] * 1000))


def _state(zc):
    th, u, n, M_, W_ = N_["_armpts"](GEO, zc)
    l_ = N_["lc_len"](GEO, zc)
    mr = N_["lc_mr"](GEO, zc)
    s_ = KIN["l_reb"] - l_
    fw = lambda z: KIN["ks"] * (KIN["l_reb"] - N_["lc_len"](GEO, z)) * N_["lc_mr"](GEO, z)
    kt = (fw(zc + 1e-4) - fw(zc - 1e-4)) / 2e-4
    return dict(z_wheel_m=round(zc, 4), arm_angle_deg=round(math.degrees(th), 2), arm_angle_basis="+ = wheel below the pivot",
                wheel_rel_pivot_m=[round(W_[0], 4), round(W_[1], 4)], lower_eye_rel_pivot_m=[round(M_[0], 4), round(M_[1], 4)],
                coilover_len_m=round(l_, 4), spring_compression_m=round(s_, 4), motion_ratio=round(mr, 4),
                spring_force_n=round(KIN["ks"] * s_, 1), wheel_force_n=round(KIN["ks"] * s_ * mr, 1), wheel_rate_n_per_mm=round(kt / 1000, 2),
                wheel_top_to_top_run_mm=round((z_top - (zc + r_w)) * 1000, 1),
                band_under_wheel_to_beam_mm=round((N_["z_beam_bot"] - (zc - r_w)) * 1000, 1))


path = dict(rebound_free=_state(z_free), ride_cad=_state(z_ride), static_baseline_peak=_state(z_stat_b), static_variant_peak=_state(z_stat_v),
            bump_baseline=_state(z_bump_b), bump_stop_variant=_state(z_stop), three_g=_state(z_3g))
ang_all = [path[k]["arm_angle_deg"] for k in path if k != "three_g"]
stations = []
for i, xs in enumerate(_xs):
    px = _xP[i]
    st_ = dict(station=i + 1, wheel_centre_xz_m=[round(xs, 4), round(z_ride, 4)], pivot_xz_m=[round(px, 4), round(z_p, 4)],
               upper_eye_xz_m=[round(px + GEO["U"][0], 4), round(z_p + GEO["U"][1], 4)],
               outrigger_axis_xz_m=[round(px + UB["outrigger"]["axis_rel_pivot_m"][0], 4), round(z_p + UB["outrigger"]["axis_rel_pivot_m"][1], 4)],
               post_x_m=round(px + UB["post"]["x_rel_pivot_m"], 4))
    for tag_, zz_ in (("", z_ride), ("_rebound", z_free), ("_bump_stop", z_stop)):
        _, _, _, M_, W_ = N_["_armpts"](GEO, zz_)
        if tag_:
            st_["wheel_centre%s_xz_m" % tag_] = [round(px + W_[0], 4), round(z_p + W_[1], 4)]
        st_["lower_eye%s_xz_m" % tag_] = [round(px + M_[0], 4), round(z_p + M_[1], 4)]
    stations.append(st_)
# ---- damper, surge ----
m_s_w = S["performance"]["gross_mass_kg"] / (2 * P["road_wheels_per_side"])
c_wheel = 2 * SU["zeta"] * math.sqrt(k_w * m_s_w)
c_damper = c_wheel / KIN["MR"] ** 2
f_surge = SPR["d_mm"] / 1000 / (2 * math.pi * SPR["n"] * (SPR["D_mm"] / 1000) ** 2) * math.sqrt(SU["spring_G_mpa"] * 1e6 / (2 * SU["spring_rho"]))
f_pitch_cruise = P["cruise_speed_kmh"] / 3.6 / P["track_pitch_m"]
n_st = 2 * P["road_wheels_per_side"]
MS = RES["mass"]
_arm_kg = MS["arm"] + MS["arm_fittings"] + MS["lug"] + MS["saddle"]
_coil_kg = MS["spring"] + MS["damper"] + MS["spherical_bearings"] + MS["pins"]
_piv_kg = MS["pivot"] + MS["upper_bracket"] + MS["clevis_web"]
assert abs(_arm_kg + _coil_kg + _piv_kg - st_kg) < 1e-9
_CL = RES["clear"]
_pairs = sorted(((k_, round(v_ * 1000, 1)) for k_, v_ in _CL["pairs"].items()), key=lambda t: t[1])[:10]
_bi = RES.get("bump_stop_internal") or {}
_r4 = lambda v: round(v, 4) if isinstance(v, float) else v
_rd = lambda d_: {k_: (_rd(v_) if isinstance(v_, dict) else _r4(v_)) for k_, v_ in d_.items()}
_y_inner = (P["track_centres_m"] - P["track_width_m"]) / 2
susp = dict(
    type="RE-BASELINE (owner decision 1, design B family): per road wheel a trailing arm on the track-module frame beam and a coil-over "
         "from a lug (on a saddle / doubler) on the arm to an upper bracket (clevis plates, SHS outrigger, RHS post) on the beam top; "
         "SKF GE..ES spherical bearings in both eyes; internal MCU jounce bumper on the damper shaft; inside the track loop",
    rules=dict({k_: v_ for k_, v_ in SU.items() if not callable(v_)}, plane_layout=N_["LC"], additions=N_["AD"]),
    rule_set="model/suspension_rules.py (provenance and edits in its header)",
    wheel_rate_n_per_mm=P["susp_wheel_rate_n_per_mm"],
    wheel_rate_basis="RE-BASELINE wheel_rate_rule (calc.py): max(baseline, variant) peak static wheel / (0.25 - 0.15 m), rounded up to "
                     "0.01 N/mm (V5: 37.77 N/mm fixed)",
    loads=dict(mean_wheel_n=F_mean, peak_wheel_baseline_n=F_pk_b, peak_wheel_variant_n=F_pk_v, design_3g_n=round(F3, 1),
               peak_station_baseline=MD["max_wheel_station"], peak_station_variant=VR["max_wheel_station"]),
    travel=dict(mean_static_m=round(F_mean / k_w, 4), static_baseline_peak_m=round(F_pk_b / k_w, 4), static_variant_peak_m=round(F_pk_v / k_w, 4),
                bump_m=SU["bump_m"], total_baseline_m=round(F_pk_b / k_w + SU["bump_m"], 4), total_variant_m=round(F_pk_v / k_w + SU["bump_m"], 4),
                total_design_m=round(trav, 4), governing="265 kg variant" if F_pk_v >= F_pk_b else "baseline",
                basis="total = static deflection of the peak wheel (F / k_w) + 0.15 m bump; the bump stop at the larger"),
    track_loop=dict(road_wheel_envelope_r_m=r_env, road_wheel_bare_r_m=r_w, band_t_m=t_band, z_ride_wheel_m=z_ride,
                    z_free_wheel_m=round(z_free, 4), z_bump_stop_wheel_m=round(z_stop, 4), z_3g_wheel_m=round(z_3g, 4),
                    sprocket_raise_m=P["sprocket_raise_m"], sprocket_raise_wheel_rule_m=N_["_raise_req"], sprocket_raise_cad_v5_m=SU["raise_from_m"],
                    sprocket_idler_z_m=round(N_["z_id"], 4), top_run_inner_z_m=round(z_top, 4), top_run_outer_z_m=round(z_top + t_band, 4),
                    wheel_top_to_top_run_at_stop_mm=round((z_top - z_stop - r_w) * 1000, 1),
                    cage_bottom_z_m=N_["z_cage_bottom"],
                    top_run_outer_to_cage_bottom_mm=round((N_["z_cage_bottom"] - z_top - t_band - P["track_guard_t_m"]) * 1000, 1),
                    band_at_bump_stop_z_m=round(N_["band_bump"], 4),
                    raise_rule="wheel rule (lower bound): smallest 10 mm step from 0.060 m with the wheel top >= 35 mm under the top run at "
                               "the bump stop; published raise: the smallest 10 mm step from the wheel rule at which the station search found a "
                               "compliant station (CAD FINDINGS CLOSED: %s); FINAL ENGINEERING PASS (owner decision 4): 0.21 m is compliant at "
                               "the final loads but is adopted only if it also improves the margins without breaking anything - it does not "
                               "(selection.search.final_engineering_pass), so 0.22 m is kept" % ("= the wheel rule" if abs(P["sprocket_raise_m"] - N_["_raise_req"]) < 1e-9
                                                                                 else "%.0f mm above the wheel rule, see selection.search" % ((P["sprocket_raise_m"] - N_["_raise_req"]) * 1000))),
    beam=dict(section="RHS 80x%gx5 S355" % _hb, h_mm=_hb, z_bottom_m=N_["z_beam_bot"], z_top_m=round(N_["z_beam_bot"] + _hb / 1000, 4),
              top_to_top_run_mm=round((z_top - N_["z_beam_bot"] - _hb / 1000) * 1000, 1),
              bottom_to_band_at_stop_mm=round((N_["z_beam_bot"] - N_["band_bump"]) * 1000, 1),
              util_local=round(DP["beam"]["util"], 4), pivot_reaction_n=round(DP["loads"]["Rp"], 1),
              basis="frame beam catalogue RHS 80 x {120, 140, 160} x 5: smallest with the pivot edge distance; local check at the pivot "
                    "(R at mid-span of a wheel pitch, simply supported, ASSUMED module mounts); in the chassis frame_beams line"),
    geometry=dict(arm_length_m=_L, mount_fraction=_f, lower_eye_from_pivot_m=round(GEO["a"], 4), lug_height_m=_e, alpha_rebound_deg=_al,
                  pivot_z_m=z_p, pivot_z_ramp_rule_m=_zp0, pivot_dz_m=SB["pivot_dz_m"],
                  upper_eye_rel_pivot_m=[round(GEO["U"][0], 4), round(GEO["U"][1], 4)], upper_eye_z_m=round(z_p + GEO["U"][1], 4),
                  pivot_ahead_of_wheel_at_ride_m=round(_L * math.cos(_th_r), 4),
                  coilover_len_rebound_m=round(KIN["l_reb"], 6), static_force_ratio=round(RES["static_force_ratio"], 4),
                  static_force_rule="|spring wheel force at the peak static position / static load - 1| <= %g (station rule)" % SU["static_force_tol"], coilover_len_bump_stop_m=round(KIN["l_stop"], 4),
                  coilover_len_3g_m=round(KIN["l_3g"], 4), coilover_stroke_used_m=round(KIN["ds"], 4), coilover_stroke_baseline_m=round(KIN["ds_b"], 4),
                  motion_ratio_static=round(KIN["MR"], 4), motion_ratio_range=[round(KIN["mr_range"][0], 4), round(KIN["mr_range"][1], 4)],
                  wheel_rate_ratio_over_travel=[round(KIN["rate"][0], 4), round(KIN["rate"][1], 4)], wheel_rate_ratio_band=list(SU["rate_band"]),
                  coilover_angle_from_vertical_deg=[round(x, 2) for x in KIN["coil_ang_from_vertical_deg"]],
                  arm_angle_rebound_deg=round(KIN["arm_ang"][0], 2), arm_angle_bump_stop_deg=round(KIN["arm_ang"][1], 2),
                  arm_angle_max_abs_deg=round(max(abs(x) for x in ang_all), 2), arm_angle_limit_deg=SU["angle_max_deg"],
                  arm_angle_ok=bool(max(abs(x) for x in ang_all) <= SU["angle_max_deg"] + 1e-9),
                  station_mass_kg=round(st_kg, 4)),
    selection=SB, compliant=susp_compliant,
    finding="COMPLIANT: the selected station meets every rule at the published loads (spring %g x %g mm, tau_k %.1f MPa at the bump "
            "stop = %.4f x the 0.95 x 0.65 Rm design limit; closest moving clearance %.1f mm (>= 15), band %.1f mm (>= 35))"
            % (SPR["d_mm"], SPR["D_mm"], SPR["tau_k_mpa"], SPR["tau_k_mpa"] / N_["tau_lim_sp"], _CL["move"][0] * 1000, _CL["band"][0] * 1000),
    wheel_path=path,
    wheel_path_checks=dict(top_run_clear_min_mm=round(min(v["wheel_top_to_top_run_mm"] for k, v in path.items() if k != "three_g"), 1),
                           wheel_clearance_min_mm=SU["clear_band_m"] * 1000,
                           band_to_beam_min_mm=round(min(v["band_under_wheel_to_beam_mm"] for k, v in path.items() if k != "three_g"), 1),
                           ok=bool(min(v["wheel_top_to_top_run_mm"] for k, v in path.items() if k != "three_g") >= SU["clear_band_m"] * 1000 - 1e-6
                                   and min(v["band_under_wheel_to_beam_mm"] for k, v in path.items() if k != "three_g") >= SU["clear_band_m"] * 1000 - 1e-6)),
    clearances=dict(band_min_mm=round(_CL["band"][0] * 1000, 1), band_tag=_CL["band"][1], moving_min_mm=round(_CL["move"][0] * 1000, 1),
                    moving_tag=_CL["move"][1], band_min_3g_mm=round(RES["clear_3g"]["band"][0] * 1000, 1),
                    moving_min_3g_mm=round(RES["clear_3g"]["move"][0] * 1000, 1), band_tag_3g=RES["clear_3g"]["band"][1],
                    moving_tag_3g=RES["clear_3g"]["move"][1], closest_pairs_mm=_pairs,
                    rule_scope="35 mm / 15 mm over the travel rebound .. bump stop (rule); the 3 g overload state (wheel 15 mm into the internal "
                               "bumper) is reported, not part of the rule",
                    rule_band_mm=SU["clear_band_m"] * 1000, rule_moving_mm=SU["clear_move_m"] * 1000,
                    # CAD FINDINGS CLOSED: fixed-to-fixed rule (owner decision 1), 3 g fixed parts to the band (owner decision 8),
                    # parts on one pin (eye axial / eye end, reported), saddle / coil-over ends in the moving set (decision 3)
                    fixed_min_mm=round(_CL["fixed"][0] * 1000, 1), fixed_tag=_CL["fixed"][1], rule_fixed_mm=SU["clear_fix_m"] * 1000,
                    rule_fixed_basis="ASSUMED assembly / weld-access rule: fixed parts that are not joined (welded, bolted or on one pin) "
                                     ">= 10 mm apart unless >= 10 mm apart laterally (side view, every station and the frame)",
                    fixed_closest_mm=sorted(((k_, round(v_ * 1000, 1)) for k_, v_ in _CL["fixed_pairs"].items()), key=lambda t: t[1])[:8],
                    band_min_3g_fixed_mm=round(RES["fixed_band_3g"][0] * 1000, 1), band_tag_3g_fixed=RES["fixed_band_3g"][1],
                    band_3g_fixed_per_part_mm={k_: round(v_ * 1000, 1) for k_, v_ in sorted(RES["fixed_band_3g"][2].items(), key=lambda t: t[1])[:8]},
                    band_3g_note="information values, NOT rules: the 35 mm band rule applies over the travel to the bump stop; in the 3 g "
                                 "state (one wheel 15 mm into the internal bumper, others at the bump stop) the moving parts come within "
                                 "band_min_3g_mm and the fixed frame parts within band_min_3g_fixed_mm of the band; no contact (both > 0)",
                    band_3g_contact=bool(min(RES["clear_3g"]["band"][0], RES["fixed_band_3g"][0]) <= 0.0),
                    specials_mm={k_: [round(v_[0] * 1000, 1), v_[1]] for k_, v_ in sorted(_CL["special"].items())},
                    specials_note="parts on one pin, not under the 15 mm side-view rule: eye_axial = coil-over eye / collar to the lug or "
                                  "clevis plates in side view (they are separated laterally by the eye gap, the 5 mm joint rule); eye_end = "
                                  "seat back face to the plate eye end on the same pin",
                    ok=bool(_CL["band"][0] >= SU["clear_band_m"] - 1e-9 and _CL["move"][0] >= SU["clear_move_m"] - 1e-9
                            and _CL["fixed"][0] >= SU["clear_fix_m"] - 1e-9),
                    basis="study clearance model with the real upper bracket: side view, 13 travel states (rebound .. bump stop) + the 3 g "
                          "state, neighbours at rebound / ride / stop, full axle boss ring and stub axle at idler and sprocket; pairs >= 15 mm "
                          "apart laterally pass"),
    lateral=dict(basis="track-local y from the band inner (hull-side) edge, mm; the band extends to y = %.0f" % (P["track_width_m"] * 1000),
                 beam_y_mm=[SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"]], arm_plane_y_mm=SU["y_arm_mm"],
                 coilover_plane_y_mm=[N_["LC"]["y_plane_lo_mm"], N_["LC"]["y_plane_hi_mm"]], coilover_centre_y_mm=DP["y_c"],
                 wheel_y_mm=list(N_["y_wheel"]), wheel_width_mm=P["wheel_w_mm"], arm_to_wheel_centre_mm=N_["e_y_wheel"],
                 boss_y_mm=[SU["edge_mm"] + SU["beam_b_mm"] + SU["clevis_gap_mm"], SU["edge_mm"] + SU["beam_b_mm"] + SU["clevis_gap_mm"] + DP["pivot"]["boss_len_mm"]],
                 clevis_plate_y_mm=[SU["edge_mm"] + SU["beam_b_mm"] + 2 * SU["clevis_gap_mm"] + DP["pivot"]["boss_len_mm"],
                                    SU["edge_mm"] + SU["beam_b_mm"] + 2 * SU["clevis_gap_mm"] + DP["pivot"]["boss_len_mm"] + SU["clevis_t_mm"]],
                 lug_plates_y_mm=DP["lug"]["y_mm"], upper_clevis_y_mm=UB["clevis"]["y_mm"], eye_gap_mm=SU["eye_gap_mm"],
                 band_outboard_of_wheel_mm=round(P["track_width_m"] * 1000 - N_["y_wheel"][1], 1), band_inner_edge_abs_y_m=_y_inner),
    spring=dict(material="54SiCr6, EN 13906-1, closed and ground ends (n_t = n + 2), shot-peened, preset (ASSUMED)",
                Rm_mpa_approx=SU["spring_Rm_mpa"], tau_limit_mpa=N_["tau_rule_sp"], tau_design_limit_mpa=round(N_["tau_lim_sp"], 2),
                d_mm=SPR["d_mm"], D_mm=SPR["D_mm"], OD_mm=SPR["D_mm"] + SPR["d_mm"], ID_mm=SPR["D_mm"] - SPR["d_mm"],
                index_w=round(SPR["w"], 3), wahl_k=round(SPR["k_wahl"], 4), n_active=SPR["n"], n_total=SPR["n_t"],
                rate_required_n_per_mm=round(KIN["ks"] / 1000, 3), rate_n_per_mm=round(SPR["rate_n_per_mm"], 3),
                force_bump_stop_n=round(KIN["ks"] * KIN["ds"], 1), tau_k_bump_stop_mpa=round(SPR["tau_k_mpa"], 1),
                tau_k_bump_baseline_mpa=round(SPR["tau_k_mpa"] * KIN["ds_b"] / KIN["ds"], 1),
                util_tau=round(SPR["tau_k_mpa"] / N_["tau_rule_sp"], 4), util_tau_design=round(SPR["tau_k_mpa"] / N_["tau_lim_sp"], 4),
                tau_k_3g_mpa=round(DP["loads"]["tau3"], 1), L0_mm=round(SPR["L0_mm"], 1), L_bump_stop_mm=round(SPR["L0_mm"] - KIN["ds"] * 1000, 1),
                L_3g_mm=round(DP["loads"]["L_spring_3g_mm"], 1), L_c_mm=round(SPR["L_c_mm"], 1), S_a_dyn_mm=round(SPR["S_a_mm"], 1),
                solid_margin=round((SPR["L0_mm"] - KIN["ds"] * 1000) / SPR["L_c_mm"] - 1, 4), solid_margin_min=SU["solid_margin"],
                preload="zero at full rebound (l_reb = L0 + seat allowance, root by bisection)",
                buckling=_rd(RES["buckling"]), surge_hz=round(f_surge, 1), track_pitch_hz_cruise=round(f_pitch_cruise, 1),
                surge_above_track_pitch_cruise=bool(f_surge > f_pitch_cruise), mass_each_kg=round(SPR["mass_kg"], 3),
                fatigue="NOT covered by the static rule: to be verified by test (doc 10)"),
    damper=dict(class_="long-travel motorcycle / ATV coil-over damper, ASSUMED (stroke <= %.0f mm, eye-to-eye <= %.0f mm)"
                       % (SU["stroke_max_m"] * 1000, SU["l_ext_max_m"] * 1000),
                zeta=SU["zeta"], sprung_mass_per_wheel_kg=round(m_s_w, 1), c_wheel_ns_per_m=round(c_wheel, 1), c_damper_ns_per_m=round(c_damper, 1),
                force_at_ref_velocity_n=round(c_damper * SU["ref_damper_v_ms"], 1), ref_velocity_ms=SU["ref_damper_v_ms"],
                basis="c_wheel = 2 zeta sqrt(k_wheel m_s), m_s = gross / 10; c_damper = c_wheel / MR^2 at the static MR",
                mass_each_kg=SU["damper_kg"]),
    arm=dict(_rd(DP["arm"]), length_m=_L, load_n=round(F3, 1), lateral_offset_mm=N_["e_y_wheel"], mass_tube_boss_kg=round(MS["arm"], 3),
             fittings_kg=MS["arm_fittings"], mass_each_kg=round(_arm_kg, 3),
             mass_each_basis="arm tube + boss + fittings + lug + saddle"),
    lug=dict(_rd({k_: v_ for k_, v_ in DP["lug"].items() if k_ != "y_mm"}), y_mm=DP["lug"]["y_mm"], mass_drawn_each_station_kg=round(MS["lug"], 4)),
    saddle=_rd(RES["saddle"]), upper_bracket=_rd(UB),
    clevis_web=dict(t_mm=SU["clevis_web_t_mm"], mass_kg=round(MS["clevis_web"], 4),
                    y_mm=[SU["edge_mm"] + SU["beam_b_mm"], SU["edge_mm"] + SU["beam_b_mm"] + 2 * SU["clevis_gap_mm"] + DP["pivot"]["boss_len_mm"] + SU["clevis_t_mm"]],
                    basis="pivot clevis support web ahead of the pivot, beam outer web to the clevis plate (was a CAD-only part)"),
    idler_rule=idler_rule,
    eye_pins_bearings=dict(bearing=_rd(BR), pin_at_bore=_rd({k_: v_ for k_, v_ in RES["pin_at_bore"].items() if not isinstance(v_, dict)}),
                           pin_at_bore_lower=_rd(RES["pin_at_bore"]["lower"]), pin_at_bore_upper=_rd(RES["pin_at_bore"]["upper"]),
                           pin_ok=RES["pin_ok"], design_eye_force_n=round(RES["F_eye_n"], 1),
                           eye_gap_mm=SU["eye_gap_mm"], eye_gap_rule_mm=SU["joint_axial_gap_mm"],
                           eye_gap_tolerances_mm=SU["eye_gap_tol_mm"],
                           eye_gap_worst_case_mm=round(SU["eye_gap_mm"] - sum(SU["eye_gap_tol_mm"].values()), 2),
                           eye_gap_rss_mm=round(SU["eye_gap_mm"] - math.sqrt(sum(v_ * v_ for v_ in SU["eye_gap_tol_mm"].values())), 2),
                           eye_gap_basis="CAD FINDINGS CLOSED (owner decision 4): eye-to-plate axial gap each side = the 5 mm joint rule "
                                         "(was 1 mm); worst case = 5 - (plate position, weld +-2.0; coil-over eye width 30, bought-in, "
                                         "+-0.5 ASSUMED; eye / bearing axial float on the pin 0.5) > 0; pins checked with the real outer "
                                         "plate thickness a and the gap c (EN 1993-1-8 Table 3.10; was a = 8, c = 1) and gated <= 0.8",
                           source=N_["AD"]["bearing_url"], s0_rule="C0 / P0 >= %g (ASSUMED)" % N_["AD"]["bearing_s0"],
                           life="NOT computed (P/C %.2f at the design eye force)" % BR["P_over_C"]),
    pivot=dict(pin_d_mm=DP["pivot"]["d"], bush_len_over_d=DP["pivot"]["lr"], utils=_rd(DP["pivot"]["u"]),
               util_max=round(max(DP["pivot"]["u"].values()), 4), design_load_n=round(DP["loads"]["Rp"], 1),
               design_load_basis="3 g peak wheel + spring force at 3 g + bump-stop share (scalar sum, conservative)",
               mass_pin_clevis_kg=round(MS["pivot"], 3), mass_each_kg=round(_piv_kg, 3),
               mass_each_basis="pivot pin + clevis plate + upper bracket"),
    bump_stop=_rd(BS), bump_stop_external_trials=RES.get("bump_stop_trials"),
    stations=stations, stations_basis="CAD frame: x from the capsule centre, z from the ground at the ride position; both tracks; "
                                      "track-local y from the band inner edge at |Y| = %.3f m (lateral)" % _y_inner,
    mass=dict(station_kg=round(st_kg, 4), station_parts_kg={k_: round(v_, 4) for k_, v_ in MS.items()}, bump_stop_each_kg=round(bs_kg, 4),
              mass_basis_cad="CAD FINDINGS CLOSED (owner decision 6): arm, lug and upper clevis plates by the drawn geometry (were the "
                             "tube area x L, a rectangle / trapezoid and 2 t b (s + a)); clevis support web added",
              arms_kg=round(n_st * _arm_kg, 3), coilovers_kg=round(n_st * _coil_kg, 3), pivots_kg=round(n_st * _piv_kg, 3),
              total_kg=round(n_st * st_kg, 3), bump_stops_kg=round(n_st * bs_kg, 3),
              basis="arms = arm tube + boss + fittings + lug + saddle; coil-overs = spring + damper + spherical bearings + eye pins; "
                    "pivots = pivot pin + clevis plate + clevis support web + upper bracket; bump stops separate (chassis line bump_stops)"),
    not_covered="fatigue of spring, arm, lug, saddle and welds (by test, doc 10); EN 1993-1-8 chapter 7 joint formulas in the additions "
                "as implemented (to be checked against the standard text); damper valving and the coil-over supplier's eye / body drawing; "
                "spherical-bearing life; module-to-hull mounts (checked separately: module_mounts); beam web local bending beyond the local check; wheel-hop dynamics; track "
                "tension change with the wheel travel; the 3 g shock on the press-on tyre",
)
# HULL HARD POINTS pass: the variant's OWN full bump (z_free + F_pk_v / k_w + bump) is published; the bump stop (path key
# "bump_stop_variant", historical name) sits at the larger of the baseline and variant travels: with the 28.5 kW / 270.75 kg baseline
# genset the BASELINE peak wheel now governs the bump stop (it used to be the variant's); spring utilisation stays at the bump stop
_z_bv = z_free + F_pk_v / k_w + SU["bump_m"]
_st_bv = _state(_z_bv)
_Fs_bv = KIN["ks"] * (KIN["l_reb"] - N_["lc_len"](GEO, _z_bv))
variant_susp = dict(name=VR["name"], basis="same wheel rate %.2f N/mm and stations as the baseline; the bump stop is set by the larger "
                                           "of the baseline (%.1f N) and variant (%.1f N) peak wheel loads: %s" % (
                                               k_w / 1000, F_pk_b, F_pk_v, "baseline" if F_pk_b > F_pk_v else "variant"),
                    max_wheel_load_n=round(F_pk_v, 1), static_deflection_m=round(F_pk_v / k_w, 4), bump_travel_total_m=round(F_pk_v / k_w + SU["bump_m"], 4),
                    arm_angle_bump_deg=_st_bv["arm_angle_deg"],
                    arm_angle_ok=bool(abs(_st_bv["arm_angle_deg"]) <= SU["angle_max_deg"] and abs(path["bump_stop_variant"]["arm_angle_deg"]) <= SU["angle_max_deg"]),
                    arm_angle_at_bump_stop_deg=path["bump_stop_variant"]["arm_angle_deg"],
                    spring_force_n=round(_Fs_bv, 1),
                    spring_tau_k_mpa=round(SPR["tau_k_mpa"] * _Fs_bv / (KIN["ks"] * KIN["ds"]), 1),
                    util_spring=round(SPR["tau_k_mpa"] / N_["tau_rule_sp"], 4), util_spring_basis="at the bump stop (the larger travel)",
                    governs_bump_stop="baseline" if F_pk_b > F_pk_v else "variant",
                    no_lift_off=VR["no_lift_off"])

m_g = S["performance"]["gross_mass_kg"]
per_track = S["performance"]["load_per_track_kg"]
# Exact incline, same form as calc.py: m g (c cos th + sin th), th = atan(grade)
th = math.atan(P["max_grade"])
F_grade = m_g * G * (P["rolling_coeff_soft"] * math.cos(th) + math.sin(th))
F_trac_lim = A["track_mu"] * per_track * G
# Motor-limited sprocket force at creep: SHAFT peak x final-drive efficiency / speed (V3 convention)
F_motor_creep = P["motor_peak_kw_each"] * 1e3 * P["final_drive_eff"] / (P["creep_speed_kmh"] / 3.6)
F_track_max = min(F_trac_lim, F_motor_creep)
pretension = A["track_pretension_frac"] * F_track_max
track = dict(load_per_track_kg=per_track, ground_pressure_kpa=S["performance"]["ground_pressure_kpa"],
             road_wheel_static_kg=sp["load_per_wheel_kg"], road_wheel_3g_kn=round(sp["load_per_wheel_kg"] * G * 3 / 1000, 1),
             road_wheel_peak_static_kg=round(S["mass_distribution"]["max_wheel_load_n"] / G, 1),
             road_wheel_3g_rating_kn=round(max(sp["load_per_wheel_kg"] * G, S["mass_distribution"]["max_wheel_load_n"]) * 3 / 1000, 1),
             road_wheel_max_static_kg=MD["max_wheel_load_kg"],
             grade_tractive_total_n=round(F_grade), per_track_traction_limit_n=round(F_trac_lim),
             per_track_motor_limit_creep_n=round(F_motor_creep), per_track_design_tractive_n=round(F_track_max),
             pretension_n=round(pretension), pretension_pct_gvw=round(pretension / (m_g * G) * 100, 1),
             step_m=A["step_m"], trench_m=A["trench_m"],
             trench_over_contact=round(A["trench_m"] / P["track_contact_len_m"], 2),
             step_over_clearance=round(A["step_m"] / P["ground_clearance_m"], 2))

# Soft-soil mobility and self-recovery (mud revision). MMP itself is in spec.json performance.
W_kn = m_g * G / 1000
winch_kn = A["winch_line_pull_t"] * G
bog_drag_kn = A["bog_drag_coeff"] * W_kn
mobility = dict(
    mmp_kpa=S["performance"]["mmp_kpa"], mmp_band=S["performance"]["mmp_band"],
    ground_pressure_kpa=S["performance"]["ground_pressure_kpa"],
    rolling_coeff=dict(hard=P["rolling_coeff_hard"], firm_field=P["rolling_coeff_firm_field"], mud=P["rolling_coeff_soft"]),
    rolling_resistance_n=dict(hard=round(m_g * G * P["rolling_coeff_hard"]),
                              firm_field=round(m_g * G * P["rolling_coeff_firm_field"]),
                              mud=round(m_g * G * P["rolling_coeff_soft"])),
    mud_drawbar_margin_n=round(2 * F_track_max - m_g * G * P["rolling_coeff_soft"]),  # traction left over on level mud
    fording_m=A["fording_m"], fording_over_clearance=round(A["fording_m"] / P["ground_clearance_m"], 2),
    fording_above_pan_apex_m=round(A["fording_m"] - P["ground_clearance_m"], 2),   # water depth up the V pan (pan apex at clearance height)
    fording_below_pan_rim_m=round(P["ground_clearance_m"] + 0.20 - A["fording_m"], 2),  # freeboard from water line to pan rim (capsule floor datum)
    fording_battery_bay_wetted=(A["fording_m"] > P["ground_clearance_m"] + 0.20 - 0.12),  # bay bottom = pan rim - 120 mm (cad BAY_H)
    cleat_height_mm=A["cleat_height_mm"], track_pitch_m=A["track_pitch_m"],
    winch=dict(line_pull_t=A["winch_line_pull_t"], line_pull_kn=round(winch_kn, 1), rope_m=A["winch_rope_m"],
               rope_mbl_min_kn=math.ceil(winch_kn * A["winch_rope_breaking_factor"]),   # a minimum rounds UP
               pull_over_gvw=round(winch_kn / W_kn, 2),
               bog_drag_kn_assumed=round(bog_drag_kn, 1),
               single_line_sufficient=winch_kn >= bog_drag_kn,
               double_line_pull_kn=round(2 * winch_kn, 1), double_line_sufficient=2 * winch_kn >= bog_drag_kn,
               fairlead_design_kn=round(winch_kn * A["fairlead_factor"], 1),
               fairlead_bolts="4 x M16 10.9 through the hull end plate, same stock as the module rail"),
    tow_eyes=dict(factor=A["tow_eye_factor"], design_kn_each=round(W_kn * A["tow_eye_factor"], 1),
                  design_t_each=round(m_g * A["tow_eye_factor"] / 1000, 2), n=4,
                  location="V5: front pair at the front-module rail tips (x about %.2f m, reached from the front through a slit "
                           "in the FPV net; checked with the rails in front_module.tow_eye_rails); "
                           "rear pair on the rear tow frame (ties through the hull rear end plate onto backing plates; checked in chassis.mobility.tow_eyes.rear_tow_frame and plate_fe.json tow_base)"
                           % (S["cage"]["envelope_m"][0] / 2 + P["front_module_len_m"] - 0.010)),
)

F_mod = per_track * G * A["module_g"]
per_bolt = F_mod / A["module_bolts"]
m16_shear = 0.6 * A["m16_uts_mpa"] * A["m16_stress_area_mm2"] / 1000
m16_pre = A["preload_frac"] * A["m16_proof_kn"]
slip = m16_pre * A["slip_mu"] * A["module_bolts"]
module = dict(bolts=A["module_bolts"], size="M16 10.9", load_3g_kn=round(F_mod / 1000, 1),
              per_bolt_kn=round(per_bolt / 1000, 2), m16_shear_cap_kn=round(m16_shear), shear_util=round(per_bolt / 1000 / m16_shear, 3),
              preload_kn=round(m16_pre), slip_capacity_kn=round(slip), slip_ratio=round(slip / (F_mod / 1000), 1),
              combined_with_tractive_kn=round((F_mod + F_track_max) / 1000, 1),
              torque_nm=round(A["bolt_K"] * 0.016 * m16_pre * 1e3, -1))
out["chassis"] = dict(suspension=susp, track=track, mobility=mobility, module_interface=module)
out["variant_suspension"] = variant_susp

# ---- C. cage -----------------------------------------------------------------
gap = P["cage_bar_pitch_mm"] - A["slat_t_mm"]
sq, t = A["frame_sq_mm"], A["frame_t_mm"]
area_mm2 = sq ** 2 - (sq - 2 * t) ** 2
I_mm4 = (sq ** 4 - (sq - 2 * t) ** 4) / 12
Z_mm3 = I_mm4 / (sq / 2)
frame_kg_m = area_mm2 * 1e-6 * A["al_density"]
env = S["cage"]["envelope_m"]
roof_area = env[0] * env[1]
roof_mass = roof_area * (P["cage_areal_kg_m2"] + P["net_areal_kg_m2"])
w_lin = (roof_mass / 2 / env[0] + frame_kg_m) * G * (1 + A["cage_g"])   # N/m per top longitudinal


def beam(Lb):
    M = w_lin * Lb ** 2 / 8
    sig = M / Z_mm3 * 1e3
    w = 5 * w_lin * Lb ** 4 / (384 * A["al_E_gpa"] * 1e9 * I_mm4 * 1e-12) * 1000
    return dict(span_m=round(Lb, 2), moment_nm=round(M, 1), sigma_mpa=round(sig, 1), defl_mm=round(w, 1),
                util_haz=round(sig / A["al6082_haz_yield_mpa"], 2))


pin_load = S["cage"]["mass_kg"] * G * (1 + A["cage_g"]) / A["n_qr_pins"]
pin_cap = 2 * A["qr_pin_shear_allow_mpa"] * math.pi / 4 * A["qr_pin_d_mm"] ** 2 / 1000
cage = dict(envelope_m=env, area_m2=S["cage"]["area_m2"], mass_kg=S["cage"]["mass_kg"], standoff_m=S["cage"]["standoff_m"],
            pitch_mm=P["cage_bar_pitch_mm"], slat="%gx%g flat, edge-on" % (A["slat_w_mm"], A["slat_t_mm"]),
            clear_gap_mm=gap, gap_over_pg7=round(gap / A["pg7_caliber_mm"], 2), gap_over_pg7vl=round(gap / A["pg7vl_caliber_mm"], 2),
            pitch_over_pg7=round(P["cage_bar_pitch_mm"] / A["pg7_caliber_mm"], 2),
            frame=dict(section="SHS %gx%gx%g 6082-T6" % (sq, sq, t), area_mm2=round(area_mm2), I_mm4=round(I_mm4),
                       Z_mm3=round(Z_mm3), kg_per_m=round(frame_kg_m, 2)),
            roof_panel_mass_kg=round(roof_mass), load_per_longitudinal_n_per_m=round(w_lin),
            beam_with_posts=beam(A["post_pitch_m"]), beam_no_posts=beam(env[0] / 2),
            qr_pins=dict(n=A["n_qr_pins"], d_mm=A["qr_pin_d_mm"], load_each_n=round(pin_load),
                         double_shear_cap_kn=round(pin_cap, 1), util=round(pin_load / 1000 / pin_cap, 3)),
            net=dict(mesh_mm=50, material="knotless HDPE", areal_kg_m2=P["net_areal_kg_m2"],
                     mass_kg=round(S["cage"]["area_m2"] * P["net_areal_kg_m2"])),
            effectiveness_open_literature=0.5)
out["cage"] = cage
# ---- FINAL ENGINEERING PASS (owner decision 3): rear bay standoff hood on the loading gate ---------------------------------------
# Frame check as the cage roof longitudinal (same SHS, 3 g = self weight + 2 g): each top-panel edge member carries half the top
# panel over the hood length, each rear-panel top rail half the rear upper panel over the hood width (simply supported). Gate hinge
# moment about the hinge axis (information; the hinge, latch and any opening assist are not designed): hood alone and gate + hood,
# closed and at 90 deg open. Gate mass for the moment: frame line (m_cage_gate + fairlead) + gate slats and net at the cage areal mass
# over the gate panel (gate z from the bay lid + 30 mm to the cage top - tube, width = cage width - 2 tubes).
HD = S.get("bay_hood")
if HD:
    _hx0, _hx1 = HD["x_m"]
    _Lh, _Wh = _hx1 - _hx0, 2 * HD["y_half_m"]
    _w_top = (HD["panel_mass_kg"]["top"] / 2 / _Lh + frame_kg_m) * G * (1 + A["cage_g"])
    _w_rear = (HD["panel_mass_kg"]["rear_upper"] / 2 / _Wh + frame_kg_m) * G * (1 + A["cage_g"])
    _hood_beam = lambda w_, L_: dict(span_m=round(L_, 3), moment_nm=round(w_ * L_ ** 2 / 8, 1), sigma_mpa=round(w_ * L_ ** 2 / 8 / Z_mm3 * 1e3, 2),
                              util_haz=round(w_ * L_ ** 2 / 8 / Z_mm3 * 1e3 / A["al6082_haz_yield_mpa"], 3))
    _xg_h = -env[0] / 2 - 0.015                                             # hinge axis 15 mm outboard of the cage rear plane (cad)
    _zg_h = P["ground_clearance_m"] + P["floor_pan_m"] + env[2] - P["cage_frame_tube_m"]
    _zg0 = P["ground_clearance_m"] + P["bay_rear_h_m"] + P["bay_hood_side_gap_m"]
    _A_gate = (env[1] - 2 * P["cage_frame_tube_m"]) * (_zg_h - _zg0)
    _m_gate = P["m_cage_gate"] + P["m_fibre_fairlead_kg"] + _A_gate * (P["cage_areal_kg_m2"] + P["net_areal_kg_m2"])
    _dxh, _dzh = HD["cg_xz_m"][0] - _xg_h, HD["cg_xz_m"][1] - _zg_h
    _dzg = (_zg0 + _zg_h) / 2 - _zg_h
    _Mh_closed = HD["mass_kg"] * G * abs(_dxh)
    _Mh_90 = HD["mass_kg"] * G * abs(_dzh)
    _Mg_90 = _m_gate * G * abs(_dzg)
    out["cage"]["bay_hood"] = dict(
        frame_top_edge=_hood_beam(_w_top, _Lh), frame_rear_top_rail=_hood_beam(_w_rear, _Wh),
        util_max=max(_hood_beam(_w_top, _Lh)["util_haz"], _hood_beam(_w_rear, _Wh)["util_haz"]),
        hinge_axis_xz_m=[round(_xg_h, 4), round(_zg_h, 4)], gate_mass_for_moment_kg=round(_m_gate, 2), gate_panel_area_m2=round(_A_gate, 3),
        hood_moment_closed_nm=round(_Mh_closed, 1), hood_moment_closed_sense="hood CG aft of the hinge: holds the closed gate against its stops",
        hood_moment_90deg_nm=round(_Mh_90, 1), gate_moment_90deg_nm=round(_Mg_90, 1), total_moment_90deg_nm=round(_Mh_90 + _Mg_90, 1),
        hand_force_90deg_n=round((_Mh_90 + _Mg_90) / (_zg_h - _zg0), 1),
        hand_force_basis="moment at 90 deg / gate length (hand at the gate bottom rail), no assist",
        basis="FINAL ENGINEERING PASS (owner decision 3): frame as the cage roof longitudinal at 3 g (6082-T6 HAZ allowable); hinge moments "
              "information only",
        not_covered="gate hinges, latches and an opening assist (gas struts) for the heavier gate are not designed; the hood-to-gate bolting "
                    "is design intent")

# ---- D. litter isolation ----------------------------------------------------
m_s = P["litter_sprung_mass_kg"]
k_iso = sp["litter_isolator_rate_each_n_per_mm"] * 1e3
fn = math.sqrt(4 * k_iso / m_s) / (2 * math.pi)
z = A["iso_zeta"]


def transmissibility(f):
    r = f / fn
    return math.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2))


v_cruise = P["cruise_speed_kmh"] / 3.6
v_creep = P["creep_speed_kmh"] / 3.6
f_res_speed_kmh = fn * A["track_pitch_m"] * 3.6
strap_total = A["strap_kn"] * A["n_straps"]
iso = dict(sprung_mass_kg=m_s, rate_each_n_per_mm=sp["litter_isolator_rate_each_n_per_mm"], fn_hz=round(fn, 2),
           static_deflection_mm=sp["litter_static_deflection_mm"], zeta=z,
           T_hull_bounce=round(transmissibility(sp["hull_bounce_hz"]), 3),
           T_at_fn=round(transmissibility(fn), 2), T_track_20hz=round(transmissibility(A["track_input_hz"]), 3),
           isolation_at_20hz_pct=round((1 - transmissibility(A["track_input_hz"])) * 100),
           crossover_hz=round(fn * math.sqrt(2), 1),
           track_pitch_hz_cruise=round(v_cruise / A["track_pitch_m"], 1), track_pitch_hz_creep=round(v_creep / A["track_pitch_m"], 1),
           speed_at_resonance_kmh=round(f_res_speed_kmh, 1),
           stroke_mm=A["iso_stroke_mm"], bottom_out_g=round(A["iso_stroke_mm"] / sp["litter_static_deflection_mm"], 1),
           straps=dict(n=A["n_straps"], each_kn=A["strap_kn"], total_kn=strap_total,
                       casualty_kg=P["casualty_mass_kg"], g_capacity_if_shared=round(strap_total * 1e3 / (P["casualty_mass_kg"] * G), 1),
                       g_capacity_two_straps=round(2 * A["strap_kn"] * 1e3 / (P["casualty_mass_kg"] * G), 1),
                       design_g_vert=A["strap_g_vert"], design_g_long=A["strap_g_long"],
                       load_vert_total_kn=round(P["casualty_mass_kg"] * G * A["strap_g_vert"] / 1000, 2),
                       load_vert_per_strap_kn=round(P["casualty_mass_kg"] * G * A["strap_g_vert"] / 1000 / A["n_straps"], 2),
                       util_vert_shared=round(P["casualty_mass_kg"] * G * A["strap_g_vert"] / 1000 / strap_total, 2),
                       load_long_total_kn=round(P["casualty_mass_kg"] * G * A["strap_g_long"] / 1000, 2),
                       util_long_two_straps=round(P["casualty_mass_kg"] * G * A["strap_g_long"] / 1000 / (2 * A["strap_kn"]), 3),
                       util_max=A["strap_util_max"]))
iso["straps"]["util_vert_shared"] = round(P["casualty_mass_kg"] * G * A["strap_g_vert"] / 1000 / strap_total, 3)
iso["straps"]["util_ok"] = max(iso["straps"]["util_vert_shared"], iso["straps"]["util_long_two_straps"]) <= A["strap_util_max"]
out["isolation"] = iso


# ---- E. FRONT MODULE (V5) ------------------------------------------------------------------------------------
# Members (CAD front module): two RHS 60 (Y) x 190 (Z) x 4 S355 rails bolted to the hull front end plate at |Y| 440..500,
# cantilevered from the hull front end plate (X = capsule external length / 2 = 1.281 m) to the FPV front net
# (X = cage L/2 + 0.600 - 0.040 guard - 0.005 net = 2.236 m, i.e. 0.955 m: the 0.60 m is the module length ahead of the
# CAGE, not of the hull plate; the genset at x = +1.98 sits 0.70 m ahead of the hull plate); deck plate 6082-T6
# 1.00 x 1.06 m; SHS guard frame. Loads: every front-module mass on the rails (conservative: the deck is not credited
# as a cantilever), at its x from params.cg_x_m and an ASSUMED height from the CAD envelopes.
# Load cases (owner): 3 g vertical, 2 g longitudinal, 1 g lateral, each combined with 1 g static, read literally:
#   V = 1 g + 3 g = 4 g down;  L = 1 g down + 2 g forward (braking/impact, inertia at height adds hogging);
#   T = 1 g down + 1 g lateral. Winch: 1.5 x 2 t line pull at the fairlead, horizontal forward (package fairlead rule,
#   FM-ICD-032 29.4 kN), + 1 g down.
# Allowables (owner): S355 at fy/1.5; 6082-T6 HAZ 115 MPa; bolts EN 1993-1-8 resistances (gamma_M2 = 1.25).
# Utilisation limit 0.8 (owner). Members that fail are sized to the smallest catalogue size meeting 0.8; calc.py carries
# the sized members (mass) and this block asserts they are the smallest compliant sizes.
FM = dict(
    s355_allow_mpa=A["s355_fy_mpa"] / 1.5, al_haz_allow_mpa=115.0, util_max=0.8,
    x_hull_m=S["capsule"]["external_m"][0] / 2, front_ahead_m=P["front_module_len_m"], guard_sec_m=0.040, net_t_m=0.005,
    # V5 CAD alignment: front face of the guard front rails at cage/2 + 0.630 m (X 2.311); rail tips 10 mm behind it (X 2.301,
    # the front-post front face), cantilever 1.020 m from the hull front end plate; fairlead centre 50 mm behind the front face
    rail_tip_inset_m=0.010, fairlead_from_front_m=0.050,
    # rail section: RHS b (lateral) x 190 (CAD depth, fixed: deck top to the adapter flats) x t, S355; inner web at |Y| 0.44
    # (cradle span, cooling kit at |Y| <= 0.43); outer face <= the deck edge |Y| 0.53 (5 mm to the track band) -> b <= 90 mm.
    # The lightest section meeting every rail case (V, L, T, winch, winch cradle, front tow eye) at utilisation <= 0.8.
    rail_b_cat_mm=[60.0, 70.0, 80.0, 90.0], rail_t_cat_mm=[4.0, 5.0, 6.0, 8.0, 10.0],
    rail_base_mm=(60.0, 190.0, 4.0), rail_base_len_m=0.955,   # in m_chassis (cad/README; V5 final model cantilever)
    # front tow eye (V5 CAD alignment / owner): lug on a welded end cap at each rail tip, lug plate HORIZONTAL (in the plane of
    # the horizontal pulls) at the rail centroid height, reached from the front through a slit in the FPV net; the lateral
    # component is shared equally by the two rails (ASSUMED: tip tie through the guard bottom front rail and the deck), the
    # axial component stays in the rail carrying the eye; + 1 g static of the module items
    # V5 MASS RECOVERY (owner): towing procedure limit <= 10 deg lateral off the vehicle axis; the rail tow cases are 2 W axial plus
    # the lateral component at 0 / +-10 deg (were 0 / +-30 deg). Winch rope procedure limit 25 deg (FM-ICD-032): the rail cases
    # under the line pull (fairlead and winch-cradle reaction) are at 0 / +-25 deg (were 0 deg fairlead, 0 / +-30 deg cradle).
    # The winch cradle itself stays checked at 0 / +-30 deg (CR.angles_deg, conservative). Rails re-sized from RHS 60x190x4 up.
    tow_share_lat=0.5, tow_angles_deg=(0.0, 10.0, -10.0), tow_cap_t_mm=12.0, tow_procedure_limit_deg=10.0,
    winch_procedure_limit_deg=25.0, winch_rail_angles_deg=(0.0, 25.0, -25.0),
    rail=[60.0, 190.0, 4.0], rail_y_inner_m=0.440, deck_z0_m=P["ground_clearance_m"],
    g_vert_dyn=3.0, g_long=2.0, g_lat=1.0, g_static=1.0,
    # ASSUMED heights (m) of the item centroids above ground, from the CAD envelopes (cad/build_cad.py front module)
    z_gen_from_rail_top=P["genset_adapter_bar_mm"][2] / 1000 + P["genset_envelope_m"][2] / 2,   # V5 FOLLOW-UP: 20 mm adapter
                                                                  # flats (no baseplate) + half the 675 mm envelope
    z_winch_above_deck=0.090, z_cool_above_deck=0.125, z_fuel_m=0.80, z_net_m=1.20, z_guard_m=0.97,
    y_cool_m=-0.305,               # cooling kit centre (CAD Y -430..-180); every other item on the centreline
    # rail-to-hull bolt group, per rail: 6 x M16 10.9 (owner), 2 columns x 3 rows on an end plate (ASSUMED pattern):
    # columns at +-60 mm from the rail centreline, rows at -125 / 0 / +125 mm about the rail centroid. Prying ignored.
    bolt_n=6, bolt_col_dy_m=0.060, bolt_row_dz_m=0.125, bolt_As_mm2=157.0, bolt_fub_mpa=1000.0, gamma_M2=1.25,
    # genset skid on the adapter flats (V5 FOLLOW-UP): skid runners ASSUMED at the envelope edges 50 mm inset
    # (|Y| = 0.870/2 - 0.050); each flat simply supported on the two rail centrelines (span 2 x 0.47 m) and loaded by the
    # two skid runners; each flat carries half the genset (flats at x_genset +- dx).
    foot_inset_m=0.050, foot_pad_m=0.100,
    # deck strip (owner idealisation kept): one-way strip spanning between the rail centrelines, simply supported (rails
    # free to roll: conservative). V5 FINAL MODEL: it carries the cooling kit, fuel tank and net-cover feet only. Each
    # item stands on 4 feet in 2 rows across Y (ASSUMED at its CAD envelope edges, 25 mm inset); the two feet of a row are
    # s_x apart in X; effective strip width per row = s_x + pad + 2 a (a = row to the nearer support, 45 deg spread to the
    # supports), capped at the deck length; items checked one at a time (their strips do not overlap in X: approximate).
    # (item, mass key, row y positions m, s_x m, footprint X m); fuel = tank + 25 L; net cover feet at the guard post line.
    # V5 FINAL MODEL: the winch stands on its cradle between the rails (block "winch cradle"), not on the deck
    deck_items=[("cooling_kit", "m_cooling_kit", (-0.405, -0.205), 0.290),
                ("fuel_tank", "fuel", (P["fuel_tank_y_m"] - 0.225, P["fuel_tank_y_m"] + 0.225), 0.250),   # V5 CAD y +0.095
                ("net_cover_feet", "m_front_net_cover", (-0.510, 0.510), 0.700)],
    deck_len_m=P["fm_deck_l_m"],
    # (V5 follow-up winch-feet-on-deck parameters removed: the winch cradle block CR carries the foot geometry)
    # EN 1993-1-8 4.5.3.2 directional method, S355: f_u 470 MPa (EN 10025-2, 3 <= t <= 100 mm), beta_w 0.9, gamma_M2 1.25;
    # throat catalogue (mm), smallest with utilisation <= util_max; a >= 3 mm (EN 1993-1-8 4.5.2)
    weld_fu_mpa=470.0, weld_beta_w=0.9, weld_throats_mm=[3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0],
    # guard front frame under the fairlead: fairlead centre at deck top + 40 (bottom rail) + 5 + 70 mm, X = front end
    # - 20 mm; bottom rail centre at deck top + 20 mm, mid rail at deck top + 190 + 20 mm (adapter-flat level);
    # the fairlead load splits between them by the lever rule; each rail simply supported between the front post
    # centres (|Y| 0.51 m: span 1.02 m, conservative vs the welded frame), point load at mid-span; front posts are
    # cantilevers from the deck carrying the rail end reactions.
    fairlead_dz_above_deck_m=0.115, guard_post_span_m=1.02,
    shs_catalogue=[(40, 3), (40, 4), (50, 3), (50, 4), (60, 3), (60, 4), (60, 5), (70, 4), (70, 5), (80, 4), (80, 5),
                   (90, 5), (100, 5), (100, 6), (120, 6)],
)
zd = FM["deck_z0_m"] + P["fm_deck_t_mm"] / 1000             # deck top
x_front = S["cage"]["envelope_m"][0] / 2 + FM["front_ahead_m"]   # front face of the guard front rails (CAD 2.311)
x_tip = x_front - FM["rail_tip_inset_m"]                               # rail tips (CAD 2.301)
L_rail = x_tip - FM["x_hull_m"]


def set_rail(b, h, t):
    """Make RHS b x h x t the module rail (globals used by every rail check)."""
    global rw, rh, rt, z_rail, y_rail, A_rail, Ix_rail, Iy_rail, Zx_rail, Zy_rail, m_rail
    FM["rail"] = [b, h, t]
    rw, rh, rt = b, h, t
    z_rail = zd + rh / 2000                                   # rail centroid
    y_rail = FM["rail_y_inner_m"] + rw / 2000                 # rail centreline |Y| (inner web fixed at 0.44)
    A_rail = rw * rh - (rw - 2 * rt) * (rh - 2 * rt)          # mm2
    Ix_rail = (rw * rh ** 3 - (rw - 2 * rt) * (rh - 2 * rt) ** 3) / 12
    Iy_rail = (rh * rw ** 3 - (rh - 2 * rt) * (rw - 2 * rt) ** 3) / 12
    Zx_rail, Zy_rail = Ix_rail / (rh / 2), Iy_rail / (rw / 2)
    m_rail = A_rail * 1e-6 * L_rail * P["steel_density"]


set_rail(*FM["rail"])
fmm = S["front_module_mass"]
XG = P["cg_x_m"]


# ---- V5 FINAL MODEL: winch cradle between the module rails (owner decision; replaces the winch feet on the deck) ----
# Idealisation (ASSUMED geometry, CAD OPEN): two S355 press-braked channels h x b x t (web vertical) run across the vehicle
# between the inner webs of the two module rails, one under the front and one under the rear foot row of the winch
# (feet at x_winch +- s_x/2, y = +-y_f); a 5 mm S355 top plate welded over both channels carries the winch feet and acts as
# the horizontal diaphragm. COORDINATOR DECISION (V5 FINAL MODEL): no part below the deck underside (ground clearance
# 0.500 m kept): the channels stand on the deck top, inside the 190 mm rail depth (h + top plate <= 190 mm), and the winch,
# the rope line and the fairlead (with its guard frame rails) rise by the cradle height h + t_p. Each channel end has a
# welded 8 mm end plate (deck top to max(h, 165 mm)) bolted through the rail (through-bolts with crush tubes, 2 bolts in
# one vertical column at deck top + 50 / + 140 mm).
# Load (owner): 1.5 x 2 t line pull at the fairlead height (h_f = 0.115 m above the cradle top, as in the CAD above the deck), horizontal, at 0 and +-30 deg
# off the vehicle axis, applied to the winch as if the rope ran straight to the drum (with a roller fairlead the drum sees
# only the axial pull and the fairlead the deflection: the owner case is conservative for the cradle), + the winch and
# cradle weight (1 g).
# Feet: overturning F_x h_f shared by the front/rear rows (s_x), F_y h_f by the left/right columns (2 y_f); shears F/4 each.
# Each channel: simply supported over the span between the rail inner webs, vertical point loads from its two feet ->
# bending sigma_b = M / W_el; horizontal F_x: the cradle as a horizontal beam (channels = flanges at s_x, top plate = web),
# sigma_h = M_h / (s_x A); F_y: axial F_y / 2 per channel, all taken out at one end (conservative): sigma_N = F_y / (2 A).
# Combined |sigma_b| + sigma_h + sigma_N <= 0.8 x fy/1.5; web shear V / (h t) <= 0.8 x fy/(1.5 sqrt 3); top-plate shear.
# End bolts (per channel end): shear V_z/2 and V_x/2 + the in-plane moment V_x e (e from the channel centroid to the bolt
# centroid) over the bolt pair; tension F_y/2 / 2 per bolt; EN 1993-1-8 Table 3.4 (F_v/F_v,Rd + F_t/(1.4 F_t,Rd)), and
# bearing on the 4 mm rail web (k1 2.5, alpha_b from the edge distance); prying IGNORED. Section classes: flange outstand
# (b - t)/t <= 9 eps, web (h - 2t)/t <= 72 eps (EN 1993-1-1 Table 5.2, class 1). Lateral-torsional buckling where the
# BOTTOM flange is in compression (upward net foot loads): EN 1993-1-1 6.3.2.2, curve d (alpha_LT 0.76), C1 = 1.0, M_cr of
# the free channel (the top-plate restraint of the tension flange is NOT credited: conservative); sigma_b = M / (chi_LT W).
# The welds and the channel torsion (load on the web line, not the shear centre; restrained by the welded top plate) are
# NOT checked.
CR = dict(feet_sx_m=0.130, feet_y_m=0.200, rope_h_m=0.115, top_plate_t_mm=5.0, end_plate_t_mm=8.0, end_plate_extra_w_mm=40.0,
          end_plate_above_deck_m=0.165, bolt_z_m=(0.050, 0.140), fasteners_kg_each=0.15, angles_deg=(0.0, 30.0, -30.0),
          h_cat_mm=[40, 50, 60, 70, 80, 90, 100, 120], b_cat_mm=[30, 40, 50, 60], t_cat_mm=[3.0, 4.0, 5.0, 6.0, 8.0],
          bolts=[("M12", 12.0, 13.0, 84.3), ("M16", 16.0, 18.0, 157.0), ("M20", 20.0, 22.0, 245.0)],
          rail_fu_mpa=470.0, k1=2.5, eps=math.sqrt(235.0 / A["s355_fy_mpa"]),
          depth_max_mm=FM["rail"][1], winch_h_m=0.115, fairlead_dz_cad_m=FM["fairlead_dz_above_deck_m"],
          winch_skid_clear_min_m=0.010)   # V5 SUSPENSION REDESIGN pass: CAD winch-to-genset-skid clearance kept (>= 10 mm)
# cradle height limit so that the winch top stays >= 10 mm under the genset skid (rail top + 20 mm adapter flats)
CR["h_max_mm"] = round((FM["rail"][1] / 1000 + P["genset_adapter_bar_mm"][2] / 1000 - CR["winch_skid_clear_min_m"]
                        - CR["winch_h_m"]) * 1000 - CR["top_plate_t_mm"], 3)
# V5: winch_h_m = 0.115: low-profile 2 t winch, envelope <= 360 x 125 x 115 mm (ASSUMED, ATV-class 4500 lb)
L_cr = 2 * FM["rail_y_inner_m"]                                    # span between the rail inner webs
F_cr = A["winch_line_pull_t"] * G * 1000 * A["fairlead_factor"]    # N, 1.5 x 2 t


def channel_props(h, b, t):
    """Formed channel h x b x t (square corners): area, I and W about the strong axis (horizontal)."""
    Ach = h * t + 2 * (b - t) * t
    I = t * h ** 3 / 12 + 2 * ((b - t) * t ** 3 / 12 + (b - t) * t * (h / 2 - t / 2) ** 2)
    return Ach, I, I / (h / 2)


def channel_ltb(h, b, t, L_m):
    """chi_LT of the free channel over L (EN 1993-1-1 6.3.2.2, curve d, C1 = 1.0). Thin-walled properties on the
    centreline dimensions h' = h - t, b' = b - t/2: I_z about the weak axis, I_t = sum b t^3 / 3,
    I_w = t b'^3 h'^2 / 12 (3 b' + 2 h') / (6 b' + h') (equal thicknesses)."""
    Ach, I, W = channel_props(h, b, t)
    hc, bc = h - t, b - t / 2
    xc = (2 * bc * t * bc / 2) / (2 * bc * t + hc * t)                # centroid from the web centreline
    Iz = hc * t * xc ** 2 + 2 * (t * bc ** 3 / 12 + bc * t * (bc / 2 - xc) ** 2)
    It = (hc + 2 * bc) * t ** 3 / 3
    Iw = t * bc ** 3 * hc ** 2 / 12 * (3 * bc + 2 * hc) / (6 * bc + hc)
    E, Gs, L = A["steel_E_gpa"] * 1e3, A["steel_G_gpa"] * 1e3, L_m * 1000
    Mcr = math.pi ** 2 * E * Iz / L ** 2 * math.sqrt(Iw / Iz + L ** 2 * Gs * It / (math.pi ** 2 * E * Iz))   # N.mm
    lam = math.sqrt(W * A["s355_fy_mpa"] / Mcr)
    phi = 0.5 * (1 + 0.76 * (lam - 0.2) + lam ** 2)
    chi = min(1.0, 1 / (phi + math.sqrt(phi ** 2 - lam ** 2)))
    return dict(Iz_mm4=Iz, It_mm4=It, Iw_mm6=Iw, Mcr_nm=Mcr / 1000, lambda_LT=lam, chi_LT=chi)


def cradle_mass(h, b, t):
    Ach = channel_props(h, b, t)[0]
    bp = CR["feet_sx_m"] * 1000 + b
    he = max(h, CR["end_plate_above_deck_m"] * 1000)
    v = 2 * Ach * L_cr * 1000 + bp * CR["top_plate_t_mm"] * L_cr * 1000 + 4 * (b + CR["end_plate_extra_w_mm"]) * he * CR["end_plate_t_mm"]
    return v * 1e-9 * P["steel_density"] + 8 * CR["fasteners_kg_each"]


def cradle_case(h, b, t, bolt, theta, m_cr):
    th = math.radians(theta)
    Fx, Fy = F_cr * math.cos(th), F_cr * math.sin(th)
    hf, sx, yf = CR["rope_h_m"], CR["feet_sx_m"], CR["feet_y_m"]
    Ww = P["m_winch"] * G
    Ach, I, W = channel_props(h, b, t)
    allow = FM["s355_allow_mpa"]
    res = {}
    for ch, sgn in (("front", +1), ("rear", -1)):
        # downward foot loads (N) at y = -yf and +yf
        Pf = [sgn * Fx * hf / (2 * sx) + sy * Fy * hf / (2 * 2 * yf) + Ww / 4 for sy in (-1, +1)]
        q = m_cr * G / 2 / L_cr                                     # cradle self-weight per channel, N/m
        ys = [-yf, +yf]
        R_lo = sum(Pi * (L_cr / 2 - yi) / L_cr for Pi, yi in zip(Pf, ys)) + q * L_cr / 2   # reaction at y = -L/2
        R_hi = sum(Pf) + q * L_cr - R_lo
        Ms = []
        for yc in ys + [0.0]:
            u_ = yc + L_cr / 2
            M = R_lo * u_ - sum(Pi * (yc - yi) for Pi, yi in zip(Pf, ys) if yi < yc) - q * u_ * u_ / 2
            Ms.append(M)
        Mb = max(abs(m) for m in Ms)
        M_sgn = max(Ms, key=abs)
        chi = channel_ltb(h, b, t, L_cr)["chi_LT"] if M_sgn < 0 else 1.0   # upward loads: bottom flange in compression
        Mh = (Fx / 2) * (L_cr / 2 - yf)                             # horizontal beam, Fx/2 at each foot column
        sig = Mb * 1000 / (chi * W) + Mh * 1000 / (sx * 1000 * Ach) + abs(Fy) / 2 / Ach
        Vmax = max(abs(R_lo), abs(R_hi))
        tau = Vmax / (h * t)
        # end bolts, worse end of this channel
        name, d, d0, As = bolt
        zb = CR["bolt_z_m"]
        dzb = zb[1] - zb[0]
        e = abs((zb[0] + zb[1]) / 2 - h / 2000)                     # bolt centroid to channel centroid (both above the deck top)
        Vx = Fx / 4
        Ftb = abs(Fy) / 2 / 2                                       # per bolt, all F_y/2 of this channel at one end
        FvRd = 0.6 * FM["bolt_fub_mpa"] * As / FM["gamma_M2"]
        FtRd = 0.9 * FM["bolt_fub_mpa"] * As / FM["gamma_M2"]
        e1 = zb[0] * 1000 - FM["rail"][2]                           # lower bolt to the rail bottom flange inner face
        ab = min(1.0, e1 / (3 * d0), FM["bolt_fub_mpa"] / CR["rail_fu_mpa"])
        FbRd = CR["k1"] * ab * CR["rail_fu_mpa"] * d * FM["rail"][2] / FM["gamma_M2"]
        worst_b = None
        for Vz in (R_lo, R_hi):
            Fvx = Vx / 2 + Vx * e / dzb
            Fv = math.hypot(Fvx, Vz / 2)
            ub = max(Fv / FvRd + Ftb / (1.4 * FtRd), Ftb / FtRd, Fv / FbRd)
            if worst_b is None or ub > worst_b[0]:
                worst_b = (ub, Fv, Fv / FvRd + Ftb / (1.4 * FtRd), Fv / FbRd)
        res[ch] = dict(foot_loads_n=[round(x, 1) for x in Pf], R_end_n=[round(R_lo, 1), round(R_hi, 1)],
                       M_vert_nm=round(Mb, 1), bottom_flange_compression=bool(M_sgn < 0), chi_LT=round(chi, 4),
                       M_horiz_nm=round(Mh, 1), sigma_mpa=round(sig, 1), tau_mpa=round(tau, 1),
                       util_section=round(max(sig / allow, tau / (allow / math.sqrt(3))), 4),
                       bolt_shear_n=round(worst_b[1], 1), bolt_tension_n=round(Ftb, 1),
                       util_bolt_interaction=round(worst_b[2], 4), util_bolt_bearing_rail_web=round(worst_b[3], 4),
                       util_bolts=round(worst_b[0], 4), FvRd_n=round(FvRd, 1), FtRd_n=round(FtRd, 1), FbRd_n=round(FbRd, 1))
    bp = CR["feet_sx_m"] * 1000 + b
    tau_p = 1.5 * (Fx / 2) / (bp * CR["top_plate_t_mm"])
    res["top_plate_shear_util"] = round(tau_p / (allow / math.sqrt(3)), 4)
    res["util_max"] = round(max(res["front"]["util_section"], res["rear"]["util_section"], res["front"]["util_bolts"],
                                res["rear"]["util_bolts"], res["top_plate_shear_util"]), 4)
    return res


_crs = []
for h in CR["h_cat_mm"]:
    for b in CR["b_cat_mm"]:
        for t in CR["t_cat_mm"]:
            if (b - t) / t > 9 * CR["eps"] or (h - 2 * t) / t > 72 * CR["eps"] or b >= h + 20 \
                    or h + CR["top_plate_t_mm"] > CR["depth_max_mm"]:
                continue
            m_ = cradle_mass(h, b, t)
            for bolt in CR["bolts"]:
                if all(cradle_case(h, b, t, bolt, th, m_)["util_max"] <= FM["util_max"] for th in CR["angles_deg"]):
                    _crs.append((round(m_, 6), h, b, t, bolt[1], bolt))
                    break
assert _crs, "no winch cradle meets the limits"
_crs_sorted = sorted(_crs, key=lambda r: r[:5])


def apply_cradle(r):
    """Make candidate r the cradle: section, cases, heights (the winch, rope line and fairlead rise by h + t_p)."""
    global m_cradle, h_cr, b_cr, t_cr, bolt_cr, CR_cases, z_cradle, rise_cr
    m_cradle, h_cr, b_cr, t_cr, _, bolt_cr = r
    CR_cases = {"%+g" % th: cradle_case(h_cr, b_cr, t_cr, bolt_cr, th, m_cradle) for th in CR["angles_deg"]}
    z_cradle = zd + h_cr / 2000                                     # cradle centroid (channels) for the inertial cases
    rise_cr = (h_cr + CR["top_plate_t_mm"]) / 1000
    FM["fairlead_dz_above_deck_m"] = CR["fairlead_dz_cad_m"] + rise_cr


apply_cradle(_crs_sorted[0])        # provisional; the final choice also keeps the rails within 0.8 (after rail_cradle below)


def fm_items(m_gen, x_gen):
    """(name, mass kg, x, y, z) of every front-module item carried by the rails."""
    zg = zd + rh / 1000 + FM["z_gen_from_rail_top"]
    dx = P["genset_adapter_bar_dx_m"]
    zb = zd + rh / 1000 + P["genset_adapter_bar_mm"][2] / 2000
    return [("genset_at_rear_flat", m_gen / 2, x_gen - dx, 0.0, zg),       # V5 FOLLOW-UP: point loads at the adapter flats
            ("genset_at_front_flat", m_gen / 2, x_gen + dx, 0.0, zg),
            ("adapter_flats", P["m_genset_adapter_bars"], XG["genset_adapter_bars"], 0.0, zb),
            ("winch", P["m_winch"], XG["winch"], 0.0, zd + rise_cr + FM["z_winch_above_deck"]),
            ("winch_cradle", P["m_winch_cradle"], XG["winch_cradle"], 0.0, z_cradle),   # V5 FINAL MODEL
            ("cooling_kit", P["m_cooling_kit"] * P["cooling_kit_fitted"], XG["cooling_kit"], FM["y_cool_m"], zd + FM["z_cool_above_deck"]),
            ("fuel", P["m_fuel_system"] + P["fuel_l"] * P["fuel_density"], XG["fuel"], P["fuel_tank_y_m"], FM["z_fuel_m"]),
            ("net_cover", P["m_front_net_cover"], XG["front_net_cover"], 0.0, FM["z_net_m"]),
            ("deck", fmm["deck_kg"], FM["x_hull_m"] + P["fm_deck_l_m"] / 2, 0.0, FM["deck_z0_m"] + P["fm_deck_t_mm"] / 2000),
            ("guard", fmm["guard_kg"], XG["front_module_guard"], 0.0, FM["z_guard_m"]),
            ("rails", 2 * m_rail, FM["x_hull_m"] + L_rail / 2, 0.0, z_rail)]


def bolt_forces(Mv, Mlat, N, Vz, Vy):
    """Worst bolt, per rail group: tension from the vertical-plane moment (rotation about the compression-edge row),
    the lateral moment (rotation about one column) and the axial pull, shared shear. Prying ignored (stated)."""
    dz, dy = FM["bolt_row_dz_m"], FM["bolt_col_dy_m"]
    d = [0.0, dz, 2 * dz]
    t_mv = abs(Mv) * d[-1] / (2 * sum(x * x for x in d))
    t_ml = abs(Mlat) * (2 * dy) / (3 * (2 * dy) ** 2)
    t_n = max(N, 0.0) / FM["bolt_n"]
    Ft = t_mv + t_ml + t_n
    Fv = math.hypot(Vz, Vy) / FM["bolt_n"]
    FvRd = 0.6 * FM["bolt_fub_mpa"] * FM["bolt_As_mm2"] / FM["gamma_M2"]
    FtRd = 0.9 * FM["bolt_fub_mpa"] * FM["bolt_As_mm2"] / FM["gamma_M2"]
    u = max(Ft / FtRd, Fv / FvRd, Fv / FvRd + Ft / (1.4 * FtRd))
    return dict(Ft_kn=round(Ft / 1000, 3), Fv_kn=round(Fv / 1000, 3), FtRd_kn=round(FtRd / 1000, 2), FvRd_kn=round(FvRd / 1000, 2),
                util=round(u, 4))


def rail_case(items, case):
    """Root actions on the worse rail (N, N.m) and the resulting stress utilisation."""
    xh = FM["x_hull_m"]
    s2 = 2 * y_rail
    worst = None
    for side in (+1, -1):
        Mv = Mlat = N = Vz = Vy = 0.0
        for _, m, x, y, z in items:
            share = (y_rail + side * y) / s2                  # lever rule between the rails
            W = m * G
            if case == "V":
                fz = share * W * (FM["g_static"] + FM["g_vert_dyn"])
                Mv += fz * (x - xh); Vz += fz
            elif case == "L":
                fz = share * W * FM["g_static"]
                fx = share * W * FM["g_long"]
                Mv += fz * (x - xh) + fx * (z - z_rail); Vz += fz; N += fx
            elif case == "T":
                fz = share * W * FM["g_static"] + W * FM["g_lat"] * (z - z_rail) / s2   # overturning couple onto this rail
                Mv += fz * (x - xh); Vz += fz
                fy = 0.5 * W * FM["g_lat"]                                             # deck diaphragm: rails share equally
                Mlat += fy * (x - xh); Vy += fy
        sig = abs(Mv) / (Zx_rail * 1e-9) + abs(Mlat) / (Zy_rail * 1e-9) + abs(N) / (A_rail * 1e-6)
        tau = math.hypot(Vz / (2 * rh * rt * 1e-6), Vy / (2 * rw * rt * 1e-6))
        u = max(sig / 1e6 / FM["s355_allow_mpa"], tau / 1e6 / (FM["s355_allow_mpa"] / math.sqrt(3)))
        r = dict(rail="left" if side > 0 else "right", M_vert_knm=round(Mv / 1e3, 3), M_lat_knm=round(Mlat / 1e3, 3),
                 N_kn=round(N / 1e3, 3), V_kn=round(math.hypot(Vz, Vy) / 1e3, 3), sigma_mpa=round(sig / 1e6, 1),
                 tau_mpa=round(tau / 1e6, 1), util=round(u, 4), bolts=bolt_forces(Mv, Mlat, N, Vz, Vy))
        if worst is None or r["util"] > worst["util"]:
            worst = r
    return worst


F_fl = A["winch_line_pull_t"] * G * 1000 * A["fairlead_factor"]       # N, 1.5 x line pull (FM-ICD-032)
x_fl = x_front - FM["fairlead_from_front_m"]                          # CAD fairlead X 2.241..2.281 (centre 2.261)
z_fl = zd + FM["fairlead_dz_above_deck_m"]


def winch_rail(items, theta_deg=0.0):
    """Fairlead pull at angle theta off the vehicle axis (horizontal) + 1 g static, worse rail."""
    xh = FM["x_hull_m"]
    th = math.radians(theta_deg)
    Fx, Fy = F_fl * math.cos(th), F_fl * math.sin(th)
    Mv = sum(0.5 * m * G * (x - xh) for _, m, x, y, z in items) + 0.5 * Fx * (z_fl - z_rail)
    Vz = sum(0.5 * m * G for _, m, x, y, z in items)
    N = 0.5 * Fx
    Mlat = 0.5 * Fy * (x_fl - xh)
    sig = abs(Mv) / (Zx_rail * 1e-9) + abs(Mlat) / (Zy_rail * 1e-9) + N / (A_rail * 1e-6)
    tau = math.hypot(Vz / (2 * rh * rt * 1e-6), 0.5 * Fy / (2 * rw * rt * 1e-6))
    u = max(sig / 1e6 / FM["s355_allow_mpa"], tau / 1e6 / (FM["s355_allow_mpa"] / math.sqrt(3)))
    return dict(theta_deg=theta_deg, M_vert_knm=round(Mv / 1e3, 3), M_lat_knm=round(Mlat / 1e3, 3), N_kn=round(N / 1e3, 3),
                sigma_mpa=round(sig / 1e6, 1), util=round(u, 4), bolts=bolt_forces(Mv, Mlat, N, Vz, 0.5 * Fy))


def rail_cradle(items, theta_deg):
    """V5 FINAL MODEL: rails under the winch-cradle reaction: 1.5 x 2 t at the fairlead height above the cradle top (x of the
    winch), angle theta off the axis, + 1 g on every front-module item (lever-rule share between the rails); the lateral
    component also overturns onto the rails (+-F_y (z - z_rail) / (2 y_rail)); rail torsion from the cradle end reactions
    at the rail inner web (eccentricity half the rail width), tau_t = T / (2 A_m t)."""
    xh, xc = FM["x_hull_m"], XG["winch_cradle"]
    th = math.radians(theta_deg)
    Fx, Fy = F_cr * math.cos(th), F_cr * math.sin(th)
    zc = zd + rise_cr + CR["rope_h_m"]
    s2 = 2 * y_rail
    cc = cradle_case(h_cr, b_cr, t_cr, bolt_cr, theta_deg, m_cradle)       # cradle end reactions at this rope angle
    worst = None
    for side in (+1, -1):
        Mv = Vz = 0.0
        for _, m, x, y, z in items:
            share = (y_rail + side * y) / s2
            Mv += share * m * G * (x - xh); Vz += share * m * G
        fz = side * Fy * (zc - z_rail) / s2
        Mv += fz * (xc - xh) + 0.5 * Fx * (zc - z_rail); Vz += fz
        N = 0.5 * Fx
        Mlat = 0.5 * Fy * (xc - xh)
        Vy = 0.5 * Fy
        R_web = sum(abs(cc[ch]["R_end_n"][1 if side > 0 else 0]) for ch in ("front", "rear"))
        T_r = R_web * rw / 2000
        tau_t = T_r / (2 * (rw - rt) * (rh - rt) * 1e-6 * rt * 1e-3)
        sig = abs(Mv) / (Zx_rail * 1e-9) + abs(Mlat) / (Zy_rail * 1e-9) + N / (A_rail * 1e-6)
        tau = math.hypot(Vz / (2 * rh * rt * 1e-6), Vy / (2 * rw * rt * 1e-6)) + tau_t
        u = max(sig / 1e6 / FM["s355_allow_mpa"], tau / 1e6 / (FM["s355_allow_mpa"] / math.sqrt(3)))
        r = dict(theta_deg=theta_deg, rail="left" if side > 0 else "right", M_vert_knm=round(Mv / 1e3, 3),
                 M_lat_knm=round(Mlat / 1e3, 3), N_kn=round(N / 1e3, 3), torsion_nm=round(T_r, 1),
                 sigma_mpa=round(sig / 1e6, 1), tau_mpa=round(tau / 1e6, 1), util=round(u, 4),
                 bolts=bolt_forces(Mv, Mlat, N, Vz, Vy))
        if worst is None or max(r["util"], r["bolts"]["util"]) > max(worst["util"], worst["bolts"]["util"]):
            worst = r
    return worst


# V5 FINAL MODEL (coordinator): the raised cradle lifts the line of pull; the cradle is the LIGHTEST candidate for which the
# cradle itself AND the rails and rail bolts under its reaction (baseline and 265 kg variant) stay <= 0.8. V5 MASS RECOVERY:
# rail cases at the winch procedure limit 0 / +-25 deg (the cradle itself at 0 / +-30 deg)
def _rails_ok_under_cradle():
    for mg_, xg_ in ((P["m_gen"], XG["genset"]), (P["variant_m_gen"], P["variant_gen_x_m"])):
        it_ = fm_items(mg_, xg_)
        for th_ in FM["winch_rail_angles_deg"]:
            rr = rail_cradle(it_, th_)
            if max(rr["util"], rr["bolts"]["util"]) > FM["util_max"]:
                return False
    return True


F_te = W_kn * A["tow_eye_factor"] * 1000                 # N, each tow eye rated 2 x gross weight
# lug hole centre ahead of the end cap = lug outer radius (same EN 1993-1-8 Type A sizing as block F, asserted there)
_t_te0 = next(t for t in (10.0, 12.0, 15.0, 20.0, 25.0) if F_te / (1.5 * t * 22.0 * A["s355_fy_mpa"]) <= FM["util_max"])
tow_lug_e_m = (24.0 / 2 + math.ceil((F_te / FM["util_max"] / (2 * _t_te0 * A["s355_fy_mpa"]) + 2 * 24.0 / 3) / 5.0) * 5.0) / 1000


def tow_rail(items, theta_deg):
    """V5: front tow eye at the rail tip, 2 W horizontal at theta off the vehicle axis, at the rail centroid height; the rail
    carrying the eye takes the axial component, the lateral component is shared (tow_share_lat); + 1 g on the module items."""
    xh = FM["x_hull_m"]
    th = math.radians(theta_deg)
    Fx, Fy = F_te * math.cos(th), F_te * math.sin(th)
    x_eye = x_tip + FM["tow_cap_t_mm"] / 1000 + tow_lug_e_m
    s2 = 2 * y_rail
    worst = None
    for side in (+1, -1):
        Mv = sum((y_rail + side * y) / s2 * m * G * (x - xh) for _, m, x, y, z in items)
        Vz = sum((y_rail + side * y) / s2 * m * G for _, m, x, y, z in items)
        N = Fx
        Vy = FM["tow_share_lat"] * Fy
        Mlat = Vy * (x_eye - xh)
        sig = abs(Mv) / (Zx_rail * 1e-9) + abs(Mlat) / (Zy_rail * 1e-9) + abs(N) / (A_rail * 1e-6)
        tau = math.hypot(Vz / (2 * rh * rt * 1e-6), Vy / (2 * rw * rt * 1e-6))
        u = max(sig / 1e6 / FM["s355_allow_mpa"], tau / 1e6 / (FM["s355_allow_mpa"] / math.sqrt(3)))
        r = dict(theta_deg=theta_deg, rail="left" if side > 0 else "right", x_eye_m=round(x_eye, 4), M_vert_knm=round(Mv / 1e3, 3),
                 M_lat_knm=round(Mlat / 1e3, 3), N_kn=round(N / 1e3, 3), sigma_mpa=round(sig / 1e6, 1), tau_mpa=round(tau / 1e6, 1),
                 util=round(u, 4), bolts=bolt_forces(Mv, Mlat, N, Vz, Vy))
        if worst is None or max(r["util"], r["bolts"]["util"]) > max(worst["util"], worst["bolts"]["util"]):
            worst = r
    return worst


def _build_crs():
    out_ = []
    for h in CR["h_cat_mm"]:
        for b in CR["b_cat_mm"]:
            for t in CR["t_cat_mm"]:
                if (b - t) / t > 9 * CR["eps"] or (h - 2 * t) / t > 72 * CR["eps"] or b >= h + 20 \
                        or h + CR["top_plate_t_mm"] > CR["depth_max_mm"] or h > CR["h_max_mm"] + 1e-9:
                    continue
                m_ = cradle_mass(h, b, t)
                for bolt in CR["bolts"]:
                    if all(cradle_case(h, b, t, bolt, th, m_)["util_max"] <= FM["util_max"] for th in CR["angles_deg"]):
                        out_.append((round(m_, 6), h, b, t, bolt[1], bolt))
                        break
    return sorted(out_, key=lambda r: r[:5])


def _rail_cases_ok():
    """Every rail case (V, L, T, winch at the fairlead 0 / +-25 deg, front tow eye 0 / +-10 deg) for both gensets <= 0.8 (rail and
    bolts)."""
    for mg_, xg_ in ((P["m_gen"], XG["genset"]), (P["variant_m_gen"], P["variant_gen_x_m"])):
        it_ = fm_items(mg_, xg_)
        rs_ = [rail_case(it_, c) for c in ("V", "L", "T")] + [winch_rail(it_, th_) for th_ in FM["winch_rail_angles_deg"]] \
            + [tow_rail(it_, th_) for th_ in FM["tow_angles_deg"]]
        if max(max(r["util"], r["bolts"]["util"]) for r in rs_) > FM["util_max"]:
            return False
    return True


# V5 CAD alignment: the lightest rail section (catalogue) for which a winch cradle exists that keeps the cradle, the rails and
# the rail bolts within 0.8 under its reaction, and every other rail case (incl. the front tow eye) is within 0.8
_rail_cands = sorted(((b * 190.0 - (b - 2 * t) * (190.0 - 2 * t), b, t) for b in FM["rail_b_cat_mm"] for t in FM["rail_t_cat_mm"]))
_rail_rejected = []
_rail_sel = None
for _ar, _b, _t in _rail_cands:
    set_rail(_b, 190.0, _t)
    _crs_sorted = _build_crs()
    if not _crs_sorted:
        _rail_rejected.append(dict(rhs_mm=[_b, 190.0, _t], reason="no cradle"))
        continue
    _crs = _crs_sorted
    _cr_rejected = []
    _ok_cr = False
    for _r in _crs_sorted:
        apply_cradle(_r)
        z_fl = zd + FM["fairlead_dz_above_deck_m"]
        if _rails_ok_under_cradle():
            _ok_cr = True
            break
        _cr_rejected.append(dict(channel_mm=[float(_r[1]), float(_r[2]), _r[3]], bolt=_r[5][0], mass_kg=round(_r[0], 3)))
    if _ok_cr and _rail_cases_ok():
        _rail_sel = (_b, 190.0, _t)
        break
    _rail_rejected.append(dict(rhs_mm=[_b, 190.0, _t], reason="cradle reaction" if not _ok_cr else "rail cases (incl. tow eye)"))
assert _rail_sel is not None, "no module rail in the catalogue meets the limits"
assert abs(m_cradle - P["m_winch_cradle"]) < 0.05, \
    "calc.py m_winch_cradle %.3f differs from the sized cradle %.3f kg" % (P["m_winch_cradle"], m_cradle)
_rb = FM["rail_base_mm"]
m_rails_base = 2 * (_rb[0] * _rb[1] - (_rb[0] - 2 * _rb[2]) * (_rb[1] - 2 * _rb[2])) * 1e-6 * FM["rail_base_len_m"] * P["steel_density"]
m_rails_delta = 2 * m_rail - m_rails_base
assert abs(2 * m_rail - P["fm_rails_kg"]) < 5e-4, \
    "calc.py fm_rails_kg %.3f differs from the sized rails %.3f kg (RE-BASELINE: chassis line front_module_rails)" % (P["fm_rails_kg"], 2 * m_rail)
z_fl = zd + FM["fairlead_dz_above_deck_m"]                           # the fairlead rises with the winch

def adapter_flat(m_gen):
    """V5 FOLLOW-UP: one adapter flat, simply supported on the two rail centrelines, two skid-runner loads (4 g)."""
    L_b, b_b, t_b = P["genset_adapter_bar_mm"]
    y_run = P["genset_envelope_m"][0] / 2 - FM["foot_inset_m"]
    a = y_rail - y_run
    P_run = m_gen / 2 * G * (FM["g_static"] + FM["g_vert_dyn"]) / 2      # half the genset per flat, two runners
    M = P_run * a
    Z = b_b * t_b ** 2 / 6                                                 # flat on its 25 mm face, bending about Y
    sig = M * 1000 / Z
    tau = 1.5 * P_run / (b_b * t_b)
    u = max(sig / FM["s355_allow_mpa"], tau / (FM["s355_allow_mpa"] / math.sqrt(3)))
    return dict(flat_mm=[L_b, b_b, t_b], span_m=round(2 * y_rail, 3), runner_y_m=round(y_run, 4), a_m=round(a, 4),
                runner_load_n=round(P_run, 1), M_nm=round(M, 2), Z_mm3=round(Z, 1), sigma_mpa=round(sig, 1),
                tau_mpa=round(tau, 2), util=round(u, 4),
                mass_each_kg=round(L_b * b_b * t_b * 1e-9 * P["steel_density"], 3))


def deck_item(name, m, ys, s_x, t_mm, g_tot):
    """One deck item on the simply supported strip between the rail centrelines: rows at ys share the item by the lever
    rule; moment from both rows at each row position; sigma = 6 M / (b_eff t^2) with b_eff of that row."""
    Ls = 2 * y_rail
    W = m * G * g_tot
    yc = sum(ys) / 2
    if abs(ys[1] - ys[0]) < 1e-9:
        loads = [(ys[0], W)]
    else:
        f1 = (ys[1] - yc) / (ys[1] - ys[0])
        loads = [(ys[0], W * f1), (ys[1], W * (1 - f1))]
    worst = None
    for yi, _ in loads:
        u = yi + y_rail                                             # from the left support (y = -y_rail)
        if u <= 0 or u >= Ls:                                       # outboard of the rail: cantilever overhang
            a_o = abs(abs(yi) - y_rail)
            M = sum(w for yj, w in loads if abs(yj - yi) < 1e-9) * a_o
            a_near = a_o
        else:
            R_left = sum(w * (Ls - (yj + y_rail)) / Ls for yj, w in loads if 0 < yj + y_rail < Ls)
            M = R_left * u - sum(w * (u - (yj + y_rail)) for yj, w in loads if 0 < yj + y_rail < u)
            a_near = min(u, Ls - u)
        b = min(s_x + FM["foot_pad_m"] + 2 * a_near, FM["deck_len_m"])
        sig = 6 * abs(M) / (b * (t_mm / 1000) ** 2) / 1e6
        r = dict(row_y_m=yi, M_nm=round(M, 2), b_eff_m=round(b, 4), sigma_mpa=round(sig, 1),
                 util=round(sig / FM["al_haz_allow_mpa"], 4))
        if worst is None or r["util"] > worst["util"]:
            worst = r
    return dict(item=name, mass_kg=round(m, 2), rows_y_m=list(ys), s_x_m=s_x, **worst)


def deck_check(t_mm):
    g_tot = FM["g_static"] + FM["g_vert_dyn"]
    rows = []
    for name, key, ys, s_x in FM["deck_items"]:
        m = P["m_fuel_system"] + P["fuel_l"] * P["fuel_density"] if key == "fuel" else P[key]
        if name == "cooling_kit":
            m *= P["cooling_kit_fitted"]
        rows.append(deck_item(name, m, ys, s_x, t_mm, g_tot))
    return dict(t_mm=t_mm, span_m=round(2 * y_rail, 3), load_case="4 g down (1 g + 3 g)", items=rows,
                util=max(r["util"] for r in rows), governing=max(rows, key=lambda r: r["util"])["item"])


def shs_Z(a, t):
    return (a ** 4 - (a - 2 * t) ** 4) / 12 / (a / 2)        # mm3, square-corner idealisation


def guard_actions():
    zb, zm = zd + 0.020 + rise_cr, zd + rh / 1000 + 0.020 + rise_cr   # fairlead frame rails rise with the fairlead
    f_m = (z_fl - zb) / (zm - zb)
    P_m, P_b = F_fl * f_m, F_fl * (1 - f_m)
    L = FM["guard_post_span_m"]
    M_mid, M_bot = P_m * L / 4, P_b * L / 4
    M_post = P_m / 2 * (zm - zd) + P_b / 2 * (zb - zd)
    return dict(P_mid_n=P_m, P_bot_n=P_b, M_rail_mid_nm=M_mid, M_rail_bot_nm=M_bot, M_post_base_nm=M_post)


def smallest_shs(M):
    for a, t in sorted(FM["shs_catalogue"], key=lambda at: (at[0] ** 2 - (at[0] - 2 * at[1]) ** 2, at[0])):
        if M / (shs_Z(a, t) * 1e-9) / 1e6 / FM["s355_allow_mpa"] <= FM["util_max"]:
            return [float(a), float(t)]
    raise ValueError("no SHS in the catalogue")


def shs_util(M, a, t):
    return M / (shs_Z(a, t) * 1e-9) / 1e6 / FM["s355_allow_mpa"]


GA = guard_actions()
g_req = dict(front_rail_mid=smallest_shs(GA["M_rail_mid_nm"]), front_rail_bot=smallest_shs(GA["M_rail_bot_nm"]),
             front_posts=smallest_shs(GA["M_post_base_nm"]))
for k, v in g_req.items():
    assert P["fm_guard"][k][2:] == v, "calc.py fm_guard %s %s is not the smallest compliant SHS %s" % (k, P["fm_guard"][k][2:], v)


# ---- V5 FOLLOW-UP: fillet welds, EN 1993-1-8 4.5.3.2 directional method ----------------------------------------------
FW = dict(limit_vm=FM["weld_fu_mpa"] / (FM["weld_beta_w"] * FM["gamma_M2"]), limit_perp=0.9 * FM["weld_fu_mpa"] / FM["gamma_M2"])


def weld_util(sig_w, tau_par):
    """sig_w: force per unit length normal to the weld axis / throat (MPa, acting normal to the connected face); on the
    45 deg throat of a fillet sigma_perp = tau_perp = sig_w / sqrt 2. tau_par: shear along the weld axis / throat.
    Utilisation = max(sqrt(s_perp^2 + 3 (t_perp^2 + t_par^2)) / (f_u / (beta_w gamma_M2)), s_perp / (0.9 f_u / gamma_M2))."""
    sp = tp = abs(sig_w) / math.sqrt(2)
    vm = math.sqrt(sp ** 2 + 3 * (tp ** 2 + tau_par ** 2))
    return max(vm / FW["limit_vm"], sp / FW["limit_perp"]), vm, sp


def shs_all_round(a_shs, M_nm, V_n, N_n=0.0):
    """All-round fillet weld on an a x a SHS end: weld lines on the 4 faces (throat at the face line). Bending M about one
    axis, shear V in the bending plane carried by the 2 lines parallel to V, axial N shared over the perimeter.
    Worst point: the corner of a line parallel to V (normal stress from M at the extreme fibre + N, and tau_par from V).
    Returns a function throat -> (util, vm, s_perp, tau_par)."""
    def f(a):
        I_w = a * (2 * a_shs * (a_shs / 2) ** 2 + 2 * a_shs ** 3 / 12)          # mm4
        sig = M_nm * 1000 * (a_shs / 2) / I_w + N_n / (4 * a_shs * a)
        tpar = V_n / (2 * a_shs * a)
        u, vm, sp = weld_util(sig, tpar)
        return u, vm, sp, tpar
    return f


def size_weld(fn, max_throat=None):
    for a in FM["weld_throats_mm"]:
        if max_throat is not None and a > max_throat:
            break
        u, vm, sp, tpar = fn(a)
        if u <= FM["util_max"]:
            return dict(throat_mm=a, util=round(u, 4), sigma_vm_mpa=round(vm, 1), sigma_perp_mpa=round(sp, 1),
                        tau_par_mpa=round(tpar, 1))
    return dict(throat_mm=None, util=None, note="no catalogue throat meets the limit")


_fa = P["fm_guard"]["front_posts"][2]
_ra = P["fm_guard"]["front_rail_mid"][2]
_aa = P["fm_guard"]["aft_posts"][2]
# front post base on the module rail: post-base moment and shear from the fairlead pull (guard_actions, each post takes
# half of both guard-rail reactions)
_V_post = (GA["P_mid_n"] + GA["P_bot_n"]) / 2
w_post = size_weld(shs_all_round(_fa, GA["M_post_base_nm"], _V_post))
# guard front rails (70 x 70) to the posts: end shear P/2; end moment of a FIXED-ended span P L / 8 (the rail check uses
# simple supports, P L / 4 at mid-span; the welded end is checked for the fixed-end moment: conservative for the weld)
_Pr = max(GA["P_mid_n"], GA["P_bot_n"])
_Mr = _Pr * FM["guard_post_span_m"] / 8
w_rail = size_weld(shs_all_round(_ra, _Mr, _Pr / 2))
# aft posts (40 x 40) on the rail tops: inertia only. Tributary: post + half a top longitudinal + quarter of the net cover,
# all at the post top (conservative), 2 g longitudinal with 1 g down (axial, compression ignored)
_m_aft = (_aa ** 2 - (_aa - 2 * P["fm_guard"]["aft_posts"][3]) ** 2) * 1e-6 * P["steel_density"] * P["fm_guard"]["aft_posts"][1] \
    + 0.5 * (P["fm_guard"]["top_longitudinals"][2] ** 2 - (P["fm_guard"]["top_longitudinals"][2] - 2 * P["fm_guard"]["top_longitudinals"][3]) ** 2) \
    * 1e-6 * P["steel_density"] * P["fm_guard"]["top_longitudinals"][1] + 0.25 * P["m_front_net_cover"]
_h_aft = P["fm_guard"]["aft_posts"][1]
w_aft = size_weld(shs_all_round(_aa, _m_aft * G * FM["g_long"] * _h_aft, _m_aft * G * FM["g_long"]))
welds = dict(
    method="EN 1993-1-8 4.5.3.2 directional method: sqrt(s_perp^2 + 3 (t_perp^2 + t_par^2)) <= f_u / (beta_w gamma_M2) "
           "and s_perp <= 0.9 f_u / gamma_M2; f_u %g MPa (S355), beta_w %g, gamma_M2 %g; limits %.1f / %.1f MPa; "
           "utilisation <= %.1f" % (FM["weld_fu_mpa"], FM["weld_beta_w"], FM["gamma_M2"], FW["limit_vm"], FW["limit_perp"],
                                    FM["util_max"]),
    idealisation="all-round fillet at the SHS faces, throat area at the face line; bending stress at the extreme corner; "
                 "shear on the two lines parallel to it; 45 deg throat: s_perp = t_perp = (force per length / throat) / sqrt 2",
    front_post_base=dict(member="SHS %gx%gx%g front post to the module rail" % tuple(P["fm_guard"]["front_posts"][2:3] * 2
                                                                                  + P["fm_guard"]["front_posts"][3:]),
                         M_nm=round(GA["M_post_base_nm"], 1), V_n=round(_V_post, 1), **w_post,
                         geometry_note="CAD OPEN: the front posts stand ahead of the rail tips (X 2.241..2.281 vs rail end "
                                       "2.236) and outboard of them (|Y| 0.49..0.53 vs 0.44..0.50); the weld check assumes "
                                       "the post base sits on the rail (rail extended / post moved over it)"),
    guard_rail_to_post=dict(member="SHS %gx%gx%g guard front rail end to the post" % (_ra, _ra, P["fm_guard"]["front_rail_mid"][3]),
                            M_nm=round(_Mr, 1), V_n=round(_Pr / 2, 1), **w_rail),
    aft_post_base=dict(member="SHS %gx%gx%g aft post to the rail top" % (_aa, _aa, P["fm_guard"]["aft_posts"][3]),
                       tributary_kg=round(_m_aft, 2), M_nm=round(_m_aft * G * FM["g_long"] * _h_aft, 1),
                       V_n=round(_m_aft * G * FM["g_long"], 1), **w_aft))
welds["util_max"] = max(welds[k]["util"] for k in ("front_post_base", "guard_rail_to_post", "aft_post_base"))

cases = {}
for tag, mg, xg in (("baseline", P["m_gen"], XG["genset"]), ("variant_265kg", P["variant_m_gen"], P["variant_gen_x_m"])):
    it = fm_items(mg, xg)
    rc = {c: rail_case(it, c) for c in ("V", "L", "T")}
    rc["winch"] = winch_rail(it)
    for _th in FM["winch_rail_angles_deg"][1:]:                      # V5 MASS RECOVERY: fairlead pull at the 25 deg procedure limit
        rc["winch%+g" % _th] = winch_rail(it, _th)
    for _th in FM["tow_angles_deg"]:                                 # V5: front tow eye at the rail tip (MASS RECOVERY: 0 / +-10 deg)
        rc["tow%+g" % _th] = tow_rail(it, _th)
    for _th in FM["winch_rail_angles_deg"]:                          # line pull through the winch cradle (MASS RECOVERY: 0 / +-25 deg)
        rc["cradle%+g" % _th] = rail_cradle(it, _th)
    cases[tag] = dict(items=[dict(item=n, mass_kg=round(m, 2), x_m=round(x, 4), y_m=y, z_m=round(z, 4)) for n, m, x, y, z in it],
                      total_kg=round(sum(i[1] for i in it), 2), rail=rc,
                      rail_util_max=max(r["util"] for r in rc.values()),
                      bolt_util_max=max(r["bolts"]["util"] for r in rc.values()),
                      adapter_flat=adapter_flat(mg))
# largest rope angle off the axis for which the rails stay within 0.8 (variant, conservative): bisection
_lo, _hi = 0.0, 90.0
_itv = fm_items(P["variant_m_gen"], P["variant_gen_x_m"])
for _ in range(50):
    _md = (_lo + _hi) / 2
    if max(winch_rail(_itv, _md)["util"], winch_rail(_itv, _md)["bolts"]["util"]) <= FM["util_max"]:
        _lo = _md
    else:
        _hi = _md
theta_max = _lo
# V5 MASS RECOVERY: largest tow angle off the axis for which the rails and bolts stay within 0.8 (both gensets): bisection
_lo, _hi = 0.0, 90.0
_its_both = [fm_items(P["m_gen"], XG["genset"]), fm_items(P["variant_m_gen"], P["variant_gen_x_m"])]
for _ in range(50):
    _md = (_lo + _hi) / 2
    if all(max(tow_rail(_i, _md)["util"], tow_rail(_i, _md)["bolts"]["util"]) <= FM["util_max"]
           and max(tow_rail(_i, -_md)["util"], tow_rail(_i, -_md)["bolts"]["util"]) <= FM["util_max"] for _i in _its_both):
        _lo = _md
    else:
        _hi = _md
tow_theta_max = _lo
DECK = deck_check(P["fm_deck_t_mm"])
_cr_ch = channel_props(h_cr, b_cr, t_cr)
WCR = dict(
    idealisation="two S355 press-braked channels across the vehicle between the rail inner webs (under the front and rear "
                 "winch foot rows) + 5 mm S355 top plate (winch base and horizontal diaphragm); top flush with the deck top "
                 "standing on the deck top inside the 190 mm rail depth (nothing below the deck underside); 8 mm end plates "
                 "through-bolted to the rail webs (crush tubes); simply supported; prying IGNORED; geometry ASSUMED (CAD OPEN)",
    rules=dict(CR, bolts=[list(x) for x in CR["bolts"]]),
    load="1.5 x 2 t line pull = %.2f kN at %.3f m above the cradle top (fairlead height), at 0 / +30 / -30 deg off the axis, "
         "+ winch and cradle weight" % (F_cr / 1000, CR["rope_h_m"]),
    line_pull_design_kn=round(F_cr / 1000, 2), span_m=round(L_cr, 3), x_m=XG["winch_cradle"],
    channel_mm=[float(h_cr), float(b_cr), t_cr], channel_area_mm2=round(_cr_ch[0], 1), channel_I_mm4=round(_cr_ch[1]),
    channel_W_mm3=round(_cr_ch[2], 1), top_plate_mm=[round(CR["feet_sx_m"] * 1000 + b_cr, 1), CR["top_plate_t_mm"]],
    end_plates="4 x %g mm, %g x %g mm" % (CR["end_plate_t_mm"], b_cr + CR["end_plate_extra_w_mm"],
                                          h_cr + CR["end_plate_above_deck_m"] * 1000),
    bolts="8 x %s 10.9 through-bolts (2 per channel end)" % bolt_cr[0], bolt=bolt_cr[0],
    cradle_height_above_deck_top_mm=round(h_cr + CR["top_plate_t_mm"], 1), depth_max_mm=CR["depth_max_mm"],
    within_rail_depth=bool(h_cr + CR["top_plate_t_mm"] <= CR["depth_max_mm"]),
    cradle_bottom_z_m=round(zd, 4), deck_underside_z_m=FM["deck_z0_m"],
    local_ground_clearance_m=round(min(FM["deck_z0_m"], zd), 3),
    ground_clearance_ok=bool(min(FM["deck_z0_m"], zd) >= P["ground_clearance_m"] - 1e-9),
    rise_m=round(rise_cr, 4), fairlead_dz_above_deck_m=round(FM["fairlead_dz_above_deck_m"], 4),
    fairlead_dz_cad_m=CR["fairlead_dz_cad_m"],
    winch_top_above_deck_m=round(rise_cr + CR["winch_h_m"], 4),
    genset_skid_bottom_above_deck_m=round(rh / 1000 + P["genset_adapter_bar_mm"][2] / 1000, 4),
    winch_genset_overlap_mm=round(max(0.0, rise_cr + CR["winch_h_m"] - rh / 1000 - P["genset_adapter_bar_mm"][2] / 1000) * 1000, 1),
    winch_genset_note="the raised winch (low-profile, ASSUMED 115 mm envelope, X 1.951..2.131) overlaps the genset skid (X 1.71..2.25, bottom "
                      "at the adapter-flat top) by winch_genset_overlap_mm: CAD OPEN (lower-profile winch, winch moved ahead of the "
                      "skid, or skid raised)",
    cases=CR_cases, util_max=round(max(c["util_max"] for c in CR_cases.values()), 4),
    governing_angle_deg=float(max(CR_cases, key=lambda k: CR_cases[k]["util_max"])),
    ok=bool(max(c["util_max"] for c in CR_cases.values()) <= FM["util_max"]),
    mass_kg=round(m_cradle, 3), mass_basis="2 channels x span + top plate + 4 end plates (x rho) + 8 x %.2f kg fasteners"
                                            % CR["fasteners_kg_each"],
    selection="lightest channel h x b x t (catalogue, class 1 proportions, h + top plate <= 190 mm) with the smallest bolt "
              "size meeting utilisation <= 0.8 in all three rope directions, for the cradle AND for the rails and rail bolts "
              "under its reaction (the cradle height lifts the line of pull)",
    rejected_lighter_for_rails=_cr_rejected,
    ltb=dict({k: round(v, 4) for k, v in channel_ltb(h_cr, b_cr, t_cr, L_cr).items()},
             basis="EN 1993-1-1 6.3.2.2 curve d, C1 = 1.0, free channel over the span (top-plate restraint not credited); "
                   "applied where the bottom flange is in compression"),
    depth_options=[dict(channel_mm=[float(r[1]), float(r[2]), r[3]], bolt=r[5][0], mass_kg=round(r[0], 3),
                        rise_mm=float(r[1] + CR["top_plate_t_mm"]))
                   for r in sorted({rr[1]: min((q for q in _crs if q[1] == rr[1]), key=lambda q: q[:5]) for rr in _crs}.values(),
                                   key=lambda q: q[1])],
    not_covered="welds, channel torsion (load on the web line; the welded top plate restrains it), the deck under the cradle "
                "(not credited); the raised winch vs the genset skid (CAD OPEN); depth_options lists the lightest section of each depth",
    deck_feet_finding_superseded="V5 follow-up: the winch feet on the 6 mm deck gave utilisation 8.01 (FLAG D-33); the "
                                 "winch now stands on this cradle")
front_module = dict(
    allowables=dict(s355_mpa=round(FM["s355_allow_mpa"], 2), al6082_haz_mpa=FM["al_haz_allow_mpa"], util_max=FM["util_max"],
                    bolts="EN 1993-1-8 Table 3.4: F_v,Rd = 0.6 f_ub A_s / 1.25, F_t,Rd = 0.9 f_ub A_s / 1.25, "
                          "F_v/F_v,Rd + F_t/(1.4 F_t,Rd) <= 1; f_ub 1000 MPa; prying IGNORED"),
    geometry=dict(x_hull_m=FM["x_hull_m"], x_rail_tip_m=round(x_tip, 4), rail_cantilever_m=round(L_rail, 4),
                  x_front_face_m=round(x_front, 4), front_module_len_m=FM["front_ahead_m"],
                  rail_cantilever_v5_final_m=0.955,
                  module_length_statement="V5 CAD: the front module is %.2f m ahead of the cage; the rails cantilever %.3f m "
                                          "from the hull front end plate and the genset centre is %.3f m ahead of it"
                                          % (FM["front_ahead_m"], L_rail, XG["genset"] - FM["x_hull_m"]),
                  rail_section="RHS %gx%gx%g S355" % tuple(FM["rail"]), rail_y_centre_m=round(y_rail, 4),
                  rail_z_centroid_m=round(z_rail, 4), A_rail_mm2=round(A_rail), Zx_rail_mm3=round(Zx_rail), Zy_rail_mm3=round(Zy_rail),
                  rail_mass_each_kg=round(m_rail, 2),
                  rail_mass_note="RE-BASELINE: both rails are the chassis line front_module_rails (params.fm_rails_kg = %.3f kg); the V5 "
                                 "base allowance 2 x RHS %gx%gx%g x %.3f m (%.2f kg) + delta is history"
                                 % ((2 * m_rail,) + FM["rail_base_mm"] + (FM["rail_base_len_m"], m_rails_base)),
                  bolt_pattern="per rail 6 x M16 10.9, 2 columns at +-%.0f mm x 3 rows at -%.0f/0/+%.0f mm (ASSUMED end plate)"
                               % (FM["bolt_col_dy_m"] * 1000, FM["bolt_row_dz_m"] * 1000, FM["bolt_row_dz_m"] * 1000),
                  genset_mounting="V5 FOLLOW-UP: skid frame (inside the genset mass) on 2 S355 adapter flats %gx%gx%g mm across "
                                  "both rails at x = %.2f and %.2f m; no baseplate" % (tuple(P["genset_adapter_bar_mm"])
                                  + (XG["genset"] - P["genset_adapter_bar_dx_m"], XG["genset"] + P["genset_adapter_bar_dx_m"]))),
    load_cases="V: 1 g + 3 g = 4 g down; L: 1 g down + 2 g forward; T: 1 g down + 1 g lateral; winch: 1.5 x 2 t forward at "
               "the fairlead + 1 g down (owner text 'each combined with 1 g static' read literally); the genset enters the "
               "rails as two point loads at the adapter flats",
    cases=cases,
    fairlead=dict(load_kn=round(F_fl / 1000, 2), basis="1.5 x 2 t line pull (fairlead_factor, FM-ICD-032)", x_m=round(x_fl, 4),
                  z_m=round(z_fl, 4), rope_angle_max_deg_rails=round(theta_max, 1),
                  rope_angle_note="largest horizontal rope angle off the vehicle axis for which the rails and bolts stay "
                                  "within 0.8 (265 kg variant). Procedure limit (FM-ICD-032): winch rope <= 25 deg off the vehicle "
                                  "axis; larger angles via a snatch block anchored ahead of the vehicle"),
                  procedure_limit_deg=25.0, procedure_limit_ok=bool(25.0 <= theta_max),
    guard=dict(actions=dict({k: round(v, 1) for k, v in GA.items()}),
               required_shs=g_req,
               utils=dict(front_rail_mid=round(shs_util(GA["M_rail_mid_nm"], *P["fm_guard"]["front_rail_mid"][2:]), 4),
                          front_rail_bot=round(shs_util(GA["M_rail_bot_nm"], *P["fm_guard"]["front_rail_bot"][2:]), 4),
                          front_posts=round(shs_util(GA["M_post_base_nm"], *P["fm_guard"]["front_posts"][2:]), 4)),
               utils_v4_40x40x3=dict(front_rail_mid=round(shs_util(GA["M_rail_mid_nm"], 40, 3), 3),
                                     front_rail_bot=round(shs_util(GA["M_rail_bot_nm"], 40, 3), 3),
                                     front_posts=round(shs_util(GA["M_post_base_nm"], 40, 3), 3)),
               not_checked="guard self-weight and net loads on the members (small); post-to-rail geometry is OPEN in CAD"),
    welds=welds,
    deck=dict(DECK, selected_t_mm=P["fm_deck_t_mm"], v5_first_pass_t_mm=8.0,
              basis="owner idealisation: one-way strip between the rail centrelines, simply supported; the genset no longer "
                    "loads the deck (it bears on the rails through the adapter flats); V5 FINAL MODEL: nor does the winch (cradle); items one at a time"),
    winch_cradle=WCR,
    shs_catalogue=[list(at) for at in FM["shs_catalogue"]],
    sized_members=dict(deck_t_mm=P["fm_deck_t_mm"], guard={k: v[2:] for k, v in P["fm_guard"].items()}),
)
front_module["adapter_flat_util_max"] = max(c["adapter_flat"]["util"] for c in cases.values())
front_module["rails"] = dict(
    section_mm=list(_rail_sel), material="S355", cantilever_m=round(L_rail, 4), area_mm2=round(A_rail), Zx_mm3=round(Zx_rail),
    Zy_mm3=round(Zy_rail), mass_each_kg=round(m_rail, 3), mass_both_kg=round(2 * m_rail, 3), base_allowance_kg=round(m_rails_base, 3),
    mass_delta_kg=round(m_rails_delta, 3), v5_final_section_mm=list(FM["rail_base_mm"]),
    selection="lightest RHS b x 190 x t (b %s, t %s mm; inner web at |Y| 0.44, outer face <= the deck edge), searched from "
              "RHS 60x190x4 upward by area, for which every rail case (4 g, 1+2 g, 1+1 g, winch at the fairlead and winch-cradle "
              "reaction at 0/+-25 deg (winch procedure limit), front tow eye 2 W at 0/+-10 deg (towing procedure limit); "
              "baseline and 265 kg variant) and the rail bolts stay <= 0.8" % (FM["rail_b_cat_mm"], FM["rail_t_cat_mm"]),
    v5_susp_section_mm=[80.0, 190.0, 8.0], v5_susp_basis="front tow eye 2 W at 0/+-30 deg (superseded by the 10 deg procedure limit)",
    governing_case=None,
    rejected_lighter=_rail_rejected,
    cad_change=("rail outer face moves from |Y| 0.500 to %.3f m (inner web at 0.440 kept)" % (0.44 + _rail_sel[0] / 1000))
               if _rail_sel[0] != FM["rail_base_mm"][0] else "outer dimensions unchanged (wall %g mm)" % _rail_sel[2])
_tw = {tag: [c["rail"]["tow%+g" % th] for th in FM["tow_angles_deg"]] for tag, c in cases.items()}
front_module["tow_eye_rails"] = dict(
    rating_kn=round(F_te / 1000, 2), basis="2 x gross weight per eye, horizontal at 0 and +-%g deg off the vehicle axis (towing "
                                           "procedure limit), at the rail centroid height; axial in the rail with the eye, lateral "
                                           "shared by the two rails (tip tie, ASSUMED); + 1 g static; prying ignored"
                                           % FM["tow_procedure_limit_deg"],
    procedure_limit_deg=FM["tow_procedure_limit_deg"],
    x_eye_m=round(x_tip + FM["tow_cap_t_mm"] / 1000 + tow_lug_e_m, 4), end_cap_t_mm=FM["tow_cap_t_mm"],
    lug_plane="horizontal (the 0 / +-10 deg procedure pulls act in the lug plane; the lug weld stays checked at 30 deg)",
    rail_util_max=round(max(r["util"] for v in _tw.values() for r in v), 4),
    bolt_util_max=round(max(r["bolts"]["util"] for v in _tw.values() for r in v), 4),
    cases={tag: {"%+g" % r["theta_deg"]: r for r in v} for tag, v in _tw.items()},
    lug_width_vs_rail_mm=None,
    not_covered="the rail end cap and its welds, the guard bottom front rail as the lateral tie, the deck diaphragm (not "
                "credited), the net slit")
_gov = max(((tag, k, max(r["util"], r["bolts"]["util"])) for tag, c in cases.items() for k, r in c["rail"].items()), key=lambda q: q[2])
front_module["rails"]["governing_case"] = dict(genset=_gov[0], case=_gov[1], util=round(_gov[2], 4))
front_module["tow_procedure"] = dict(
    limit_deg=FM["tow_procedure_limit_deg"],
    statement="TOWING PROCEDURE LIMIT (front tow eyes at the rail tips): tow line within %g deg of the vehicle axis in plan "
              "(lateral); larger angles only through a snatch block or a second vehicle that brings the line back within %g deg; "
              "rating 2 x gross weight per eye axial plus the lateral component at %g deg" % ((FM["tow_procedure_limit_deg"],) * 3),
    rail_capacity_angle_deg=round(tow_theta_max, 1), procedure_within_capacity=bool(FM["tow_procedure_limit_deg"] <= tow_theta_max),
    capacity_basis="largest tow angle off the axis for which the selected rails and rail bolts stay <= 0.8 (2 W, both gensets, bisection)",
    winch_procedure_limit_deg=FM["winch_procedure_limit_deg"],
    winch_rail_angles_deg=list(FM["winch_rail_angles_deg"]))
front_module["util_max_all"] = max(max(c["rail_util_max"], c["bolt_util_max"], c["adapter_flat"]["util"]) for c in cases.values())
front_module["util_max_all"] = max(front_module["util_max_all"], DECK["util"], welds["util_max"], WCR["util_max"],
                                   *front_module["guard"]["utils"].values())
front_module["util_max_all_scope"] = "rails (incl. the line pull through the winch cradle at 0 / +-30 deg), rail bolts, adapter " \
                                     "flats, deck (inertial), guard members, guard welds, winch cradle (channels, top plate, bolts)"
front_module["all_within_limit"] = front_module["util_max_all"] <= FM["util_max"]
out["front_module"] = front_module

# ---- F. TOW EYES (V5): lug plate and pin hole -----------------------------------------------------------------------
# Each eye rated 2 x gross weight (tow_eye_factor). Lug: S355 plate welded to the hull end plate, hole for the 22 mm
# bow-shackle pin (FM-CHS-016). EN 1993-1-8 Table 3.9 pin-connection geometry, Type A (given thickness):
#   a >= F gM0 / (2 t fy) + 2 d0 / 3 (beyond the hole, in the load direction), c >= F gM0 / (2 t fy) + d0 / 3 (sides);
# bearing Table 3.10: F_b,Rd = 1.5 t d fy / gM0. Design force F = rating / 0.8 so every check is at utilisation <= 0.8.
# The shackle and its pin are rated by the shackle WLL (select >= the service tow load); the pin double-shear figure
# below is indicative for a grade 8.8 pin (f_up 800 MPa ASSUMED). Weld to the hull end plate NOT checked.
TE = dict(pin_d_mm=22.0, hole_clear_mm=2.0, fy=A["s355_fy_mpa"], gM0=1.0, gM2=1.25, t_catalogue_mm=[10.0, 12.0, 15.0, 20.0, 25.0],
          pin_fup_mpa=800.0, round_mm=5.0)
F_te = W_kn * A["tow_eye_factor"] * 1000                 # N
F_te_d = F_te / FM["util_max"]
d0 = TE["pin_d_mm"] + TE["hole_clear_mm"]
t_te = next(t for t in TE["t_catalogue_mm"] if F_te / (1.5 * t * TE["pin_d_mm"] * TE["fy"] / TE["gM0"]) <= FM["util_max"])
a_min = F_te_d * TE["gM0"] / (2 * t_te * TE["fy"]) + 2 * d0 / 3
c_min = F_te_d * TE["gM0"] / (2 * t_te * TE["fy"]) + d0 / 3
rnd = lambda v: math.ceil(v / TE["round_mm"]) * TE["round_mm"]
A_pin = math.pi / 4 * TE["pin_d_mm"] ** 2
tow_lug = dict(rating_kn=round(F_te / 1000, 2), design_force_kn=round(F_te_d / 1000, 2), pin_d_mm=TE["pin_d_mm"], hole_d0_mm=d0,
               plate_t_mm=t_te, plate_grade="S355",
               a_min_mm=round(a_min, 2), a_mm=rnd(a_min), c_min_mm=round(c_min, 2), c_mm=rnd(c_min),
               lug_width_mm=2 * rnd(c_min) + d0, outer_radius_mm=d0 / 2 + rnd(a_min),
               bearing_rd_kn=round(1.5 * t_te * TE["pin_d_mm"] * TE["fy"] / TE["gM0"] / 1000, 1),
               bearing_util=round(F_te / (1.5 * t_te * TE["pin_d_mm"] * TE["fy"] / TE["gM0"]), 4),
               pin_double_shear_rd_kn=round(2 * 0.6 * A_pin * TE["pin_fup_mpa"] / TE["gM2"] / 1000, 1),
               pin_double_shear_util=round(F_te / (2 * 0.6 * A_pin * TE["pin_fup_mpa"] / TE["gM2"]), 4),
               basis="EN 1993-1-8 Tables 3.9 (Type A) and 3.10 at F = rating / 0.8; previous revisions published the load only "
                     "(no plate/pin calc existed); hull end plate not checked; pin rated by the shackle; weld: tow_lug.weld")
# V5 FOLLOW-UP: lug-to-hull-plate weld, double fillet (one each face of the lug plate) along the lug base. ASSUMED: base
# length = lug width (2c + d0, no flare: conservative), hole centre e = outer radius from the hull plate face; the lug plate
# lies in the vertical plane through the vehicle axis. Cases at the rating F (2 W): (1) pull along the lug axis; (2) pull
# at +-30 deg to the axis in the lug plane (in-plane eccentric: tension + shear along the weld + in-plane moment F sin x e).
# Out-of-plane (lateral) pull is NOT covered: the lug is not designed for it (procedure / shackle alignment).
TLW = dict(angle_deg=30.0)
_Lw = tow_lug["lug_width_mm"]
_e = tow_lug["outer_radius_mm"]


def lug_weld(a, th_deg):
    th = math.radians(th_deg)
    Fn, Ft = F_te * math.cos(th), F_te * math.sin(th)
    I_w = 2 * a * _Lw ** 3 / 12
    sig = Fn / (2 * _Lw * a) + Ft * _e * (_Lw / 2) / I_w
    tpar = Ft / (2 * _Lw * a)
    u, vm, sp = weld_util(sig, tpar)
    return u, vm, sp, tpar


_lw_ax = size_weld(lambda a: lug_weld(a, 0.0))
_lw_an = size_weld(lambda a: lug_weld(a, TLW["angle_deg"]))
_a_sel = max(x["throat_mm"] for x in (_lw_ax, _lw_an))
_u_sel = {k: lug_weld(_a_sel, th)[0] for k, th in (("axial", 0.0), ("angled", TLW["angle_deg"]))}
tow_lug["weld"] = dict(type="double fillet, both faces of the %g mm lug plate, along the lug base" % tow_lug["plate_t_mm"],
                       base_length_mm=_Lw, eccentricity_mm=_e, rating_kn=round(F_te / 1000, 2),
                       axial=dict(_lw_ax, case="pull along the lug axis"),
                       angled=dict(_lw_an, case="pull at %g deg to the axis in the lug plane" % TLW["angle_deg"]),
                       throat_selected_mm=_a_sel, leg_mm=round(_a_sel * math.sqrt(2), 1),
                       util_axial=round(_u_sel["axial"], 4), util_angled=round(_u_sel["angled"], 4),
                       ok=bool(max(_u_sel.values()) <= FM["util_max"]),
                       throat_over_plate_t=round(_a_sel / tow_lug["plate_t_mm"], 2),
                       method="EN 1993-1-8 4.5.3.2 directional method (welds block of the front module)",
                       not_covered="out-of-plane (lateral) pull, the lug base section, the hull end plate and its local "
                                   "bending; base length and e ASSUMED to CAD")
assert abs(tow_lug["outer_radius_mm"] / 1000 - tow_lug_e_m) < 1e-9
assert abs(P["tow_front_lug_z_bot_m"] - round(z_rail - tow_lug["plate_t_mm"] / 2000, 4)) < 1e-9, \
    "calc.py tow_front_lug_z_bot_m %.4f is not the rail centroid - lug t / 2 = %.4f" % (P["tow_front_lug_z_bot_m"], z_rail - tow_lug["plate_t_mm"] / 2000)
front_module["tow_eye_rails"]["lug_width_vs_rail_mm"] = [tow_lug["lug_width_mm"], FM["rail"][0]]
tow_lug["front_lugs"] = "V5: on a %g mm end cap at each module-rail tip, lug plate horizontal (procedure pulls within +-10 deg in its plane); the " \
                        "cap must be at least the lug width (%g mm) wide (rail %g mm)" % (FM["tow_cap_t_mm"], tow_lug["lug_width_mm"], FM["rail"][0])
tow_lug["rear_lugs"] = "on the hull rear plate as before (lug plate vertical; lateral pull out of plane, not covered)"
out["chassis"]["mobility"]["tow_eyes"]["lug"] = tow_lug

# ---- CAD FINDINGS CLOSED (owner decision 9): track-module-to-hull mounts ----------------------------------------------------------
# Per module 4 bolted mounts (was 8 x 1.5 kg ASSUMED, no design). Each mount: an RHS riser on the frame-beam top (between the
# stations' upper brackets and clevis webs, >= 10 mm from them) up to the ground-clearance plane, a welded plate box from the riser
# inboard under the hull V plate (top 35 mm under the band top run where it is beside the band, |Y| >= band edge - 35 mm), and a
# sloped seat plate on the V-plate underside, 4 x M16 10.9 through the seat and the 6 mm V plate. Load cases per mount (ASSUMED equal
# share between the 4 mounts of a module; load applied at the frame-beam centroid): V = 3 g x load per track (vertical, model
# module_g); LAT = 2 g x GROSS (all lateral on ONE module, conservative) + 1 g vertical; LONG = max(braking track_mu x load per track,
# towing 2 W shared by the two modules) + 1 g vertical. Checks (utilisation <= 0.8): bolts EN 1993-1-8 Table 3.4 (tension from the
# moments about the bolt-group centroid, elastic, prying ignored), bearing and punching on the 6 mm V plate, seat plate bending
# (cantilever from the box side plate, b_eff = 2 m + d0), box section at the band-side step, riser (RHS) at its top, riser and
# welds (EN 1993-1-8 4.5.3.2), riser-on-beam RHS joint (as the upper post). FINAL PASS: the hull V-plate local bending at the seats
# FAILS without hull structure (plate_fe.py module_mount_seats reference rows); HULL HARD POINTS (owner decision on D-49): the bolts
# thread into tapped blocks in closed knee boxes (calc.py hull_hard_points, checked in plate_fe.py hull_hard_points); NOT checked
# here: fatigue, the box side plates in shear.
MM = dict(n_side=4, g_vert=A["module_g"], g_lat=2.0, g_static=1.0, lat_share="one module carries the full 2 g lateral (ASSUMED)",
          bolt="M16 10.9", bolt_n=4, bolt_d_mm=16.0, bolt_d0_mm=18.0, bolt_As_mm2=157.0, bolt_fub_mpa=1000.0, gamma_M2=1.25,
          bolt_dm_mm=24.0, v_plate_t_mm=P["pan_t_mm"], v_plate_fu_mpa=470.0, bolt_edge_mm=20.0,
          box_bx_cat_mm=[80.0, 100.0, 120.0, 140.0, 160.0], box_t_cat_mm=[5.0, 6.0, 8.0, 10.0],
          seat_t_cat_mm=[8.0, 10.0, 12.0, 15.0, 20.0, 25.0], sy_cat_mm=[80.0, 100.0, 120.0, 140.0, 160.0],
          riser_bx_cat_mm=[60.0, 80.0, 100.0, 120.0], riser_t_cat_mm=[4.0, 5.0, 6.3, 8.0], clear_fix_m=SU["clear_fix_m"],
          weld_throats_mm=[3.0, 4.0, 5.0, 6.0, 8.0],
          box_end_h_min_m=0.030,          # ASSUMED minimum inner end-plate height of the mount box
          bolt_row_y_min_m=0.345,         # ASSUMED: inner bolt row |Y| >= 0.345 m (under-floor bays end at |Y| 0.323 m, CAD; nut and washer)
          washer_od_mm=30.0)              # FINAL PASS: M16 washer OD 30 (ISO 7089), for the nut clearance to the rear tie-base backing
_pan_hw = P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]
_z_knee = P["ground_clearance_m"] + P["floor_pan_m"] - P["pan_side_drop_m"]
_zV = lambda y: P["ground_clearance_m"] + (_z_knee - P["ground_clearance_m"]) * abs(y) / _pan_hw   # V plate underside (outer face)
_y_band = P["track_inner_gap_m"] / 2
_y_beam = (_y_band + SU["edge_mm"] / 1000, _y_band + (SU["edge_mm"] + SU["beam_b_mm"]) / 1000)
_zb_bot, _zb_top = N_["z_beam_bot"], N_["z_beam_bot"] + _hb / 1000
_z_box0 = P["ground_clearance_m"]                                   # box bottom on the ground-clearance plane
_z_box1 = N_["z_top"] - SU["clear_band_m"]                          # box top 35 mm under the top run (beside / under the band)
_y_seat1 = _y_band - SU["clear_band_m"]                             # seat outer end 35 mm from the band inner edge
_x_hull = S["capsule"]["external_m"][0] / 2
_load_pt = ((_y_beam[0] + _y_beam[1]) / 2, (_zb_bot + _zb_top) / 2)
_per_track = S["performance"]["load_per_track_kg"]
_m_gross = S["performance"]["gross_mass_kg"]
_cases_mm = dict(
    V=(0.0, 0.0, MM["g_vert"] * _per_track * G / MM["n_side"]),
    LAT=(0.0, MM["g_lat"] * _m_gross * G / MM["n_side"], MM["g_static"] * _per_track * G / MM["n_side"]),
    LONG=(max(A["track_mu"] * _per_track * G, W_kn * 1000 * A["tow_eye_factor"] / 2) / MM["n_side"], 0.0,
          MM["g_static"] * _per_track * G / MM["n_side"]))
_FtRd = 0.9 * MM["bolt_fub_mpa"] * MM["bolt_As_mm2"] / MM["gamma_M2"]
_FvRd = 0.6 * MM["bolt_fub_mpa"] * MM["bolt_As_mm2"] / MM["gamma_M2"]
_FbRd = 2.5 * min(1.0, MM["bolt_fub_mpa"] / MM["v_plate_fu_mpa"]) * MM["v_plate_fu_mpa"] * MM["bolt_d_mm"] * MM["v_plate_t_mm"] / MM["gamma_M2"]
_BpRd = 0.6 * math.pi * MM["bolt_dm_mm"] * MM["v_plate_t_mm"] * MM["v_plate_fu_mpa"] / MM["gamma_M2"]
_ALLOW_M = 0.8 * A["s355_fy_mpa"] / 1.5 / 0.8                      # fy / 1.5; utilisations below compared with 0.8


def _rhs_props(b, h, t):
    """RHS b (x) x h (z) x t: A, W about the axis along b (depth h), W about the axis along h (depth b), Am (mm)."""
    A_ = b * h - (b - 2 * t) * (h - 2 * t)
    Ih = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    Ib = (h * b ** 3 - (h - 2 * t) * (b - 2 * t) ** 3) / 12
    return A_, Ih / (h / 2), Ib / (b / 2), (b - t) * (h - t)


def mount_check(bx, tb, ts, sy, rbx, rt):
    """One mount: geometry and every check (utilisations), or None if the geometry does not fit."""
    e_ = MM["bolt_edge_mm"]
    sx = bx - 2 * (tb + e_)
    if sx < 2.5 * MM["bolt_d0_mm"]:
        return None
    L_seat = (sy + 2 * (e_ + MM["bolt_d0_mm"] / 2)) / 1000
    y_s0 = _y_seat1 - L_seat
    if _zV(y_s0) - ts / 1000 < _z_box0 + MM["box_end_h_min_m"] - 1e-9 or y_s0 + (e_ + MM["bolt_d0_mm"] / 2) / 1000 < MM["bolt_row_y_min_m"] - 1e-9:
        return None                                   # inner end plate >= 30 mm high; inner bolt row outboard of the under-floor bays
    y_b, z_b = (y_s0 + _y_seat1) / 2, _zV((y_s0 + _y_seat1) / 2)
    ry, rz = _load_pt[0] - y_b, _load_pt[1] - z_b
    h_box = (_z_box1 - _z_box0) * 1000
    Ab, Wb_h, Wb_b, Amb = _rhs_props(bx, h_box, tb)
    Ar, Wr_y, Wr_x, Amr = _rhs_props(rbx, SU["beam_b_mm"], rt)      # riser: bx along x, 80 along y; W depth 80 (about x), depth bx
    r_b = math.hypot(sx / 2, sy / 2)
    m_ = MM["bolt_edge_mm"] + 0.0
    beff = 2 * m_ + MM["bolt_d0_mm"]
    u = _collections.defaultdict(float)
    acts = {}
    for cn, (Fx, Fy, Fz) in _cases_mm.items():
        for sgy in (1, -1):
            Fy_ = sgy * Fy
            Mx = ry * 1000 * Fz - rz * 1000 * Fy_
            My = rz * 1000 * Fx
            Mz = -ry * 1000 * Fx
            Ft = abs(Mx) / (2 * sy) + abs(My) / (2 * sx)               # Fz pushes the seat onto the hull (compression)
            Fv = math.hypot(Fx, Fy_) / MM["bolt_n"] + abs(Mz) / (4 * r_b)
            u["bolt"] = max(u["bolt"], Ft / _FtRd, Fv / _FvRd, Fv / _FvRd + Ft / (1.4 * _FtRd))
            u["bearing_v_plate"] = max(u["bearing_v_plate"], Fv / _FbRd)
            u["punching_v_plate"] = max(u["punching_v_plate"], Ft / _BpRd)
            u["seat_plate"] = max(u["seat_plate"], 6 * Ft * m_ / (beff * ts * ts) / _ALLOW_M)
            # box at the band-side step (|Y| = _y_seat1): lever ry2 to the load point, rz2 from the box centroid
            ry2, rz2 = (_load_pt[0] - _y_seat1) * 1000, (_load_pt[1] - (_z_box0 + _z_box1) / 2) * 1000
            Mv = abs(Fz) * ry2 + abs(Fy_) * abs(rz2)
            Mh = abs(Fx) * ry2
            T_ = abs(Fx) * abs(rz2)
            sig = abs(Fy_) / Ab + Mv / Wb_h + Mh / Wb_b
            tau = T_ / (2 * Amb * tb) + math.hypot(Fx, Fz) / (Ab / 2)
            u["box"] = max(u["box"], math.sqrt(sig ** 2 + 3 * tau ** 2) / _ALLOW_M)
            # riser at its top (z_box0) and base (beam top), load at the beam centroid on the riser axis
            for zz, tag in ((_z_box0, "riser_top"), (_zb_top, "riser_base")):
                lz = (_load_pt[1] - zz) * 1000
                Mrx, Mry = abs(Fy_ * lz), abs(Fx * lz)
                sig_r = abs(Fz) / Ar + Mrx / Wr_y + Mry / Wr_x
                tau_r = math.hypot(Fx, Fy_) / (Ar / 2)
                u[tag] = max(u[tag], math.sqrt(sig_r ** 2 + 3 * tau_r ** 2) / _ALLOW_M)
                acts[(cn, sgy, tag)] = (Fz, Mrx, Mry, math.hypot(Fx, Fy_))
                if tag == "riser_base":
                    uj, _ = N_["_rhs_chord_joint"](Fz, Mry, Mrx, rbx, h0=_hb, n_chord=0.36)
                    u["beam_joint"] = max(u["beam_joint"], uj)
    # welds: riser all round at its top and base (worst actions)
    aw_sel = None
    for aw in MM["weld_throats_mm"]:
        if aw > 0.7 * min(rt, tb) + 1e-9:
            break
        Aw, Wwx, Wwy, _ = N_["weld_group_rect"](rbx, SU["beam_b_mm"], aw)
        uw = max(N_["weld_u"](abs(N) / Aw + Mx_ / Wwx + My_ / Wwy, V / Aw) for (N, Mx_, My_, V) in acts.values())
        if uw <= 0.8 + 1e-12:
            aw_sel = (aw, uw)
            break
    if aw_sel is None:
        return None
    u["riser_welds"] = aw_sel[1]
    rho = P["steel_density"]
    # mass: riser + box plates (2 side plates on the profile, bottom, band-side top, step, 2 end plates) + seat plate
    prof = [(y_s0, _z_box0), (_y_beam[1], _z_box0), (_y_beam[1], _z_box1), (_y_seat1, _z_box1), (_y_seat1, _zV(_y_seat1) - ts / 1000),
            (y_s0, _zV(y_s0) - ts / 1000)]
    A_prof = N_["poly_area"](prof)
    L_bot, L_top = _y_beam[1] - y_s0, _y_beam[1] - _y_seat1
    h_step, h_in = _zV(_y_seat1) - ts / 1000 - _z_box1, _zV(y_s0) - ts / 1000 - _z_box0
    L_seat_sl = math.hypot(L_seat, _zV(_y_seat1) - _zV(y_s0))
    m_riser = Ar * 1e-6 * (_z_box0 - _zb_top) * rho
    m_box = (2 * A_prof * tb / 1000 + (L_bot + L_top + h_step + h_in + h_box / 1000) * bx / 1000 * tb / 1000) * rho
    m_seat = L_seat_sl * bx / 1000 * ts / 1000 * rho
    return dict(box_bx_mm=bx, box_t_mm=tb, seat_t_mm=ts, bolt_sy_mm=sy, bolt_sx_mm=sx, riser_mm=[rbx, SU["beam_b_mm"], rt],
                riser_weld_throat_mm=aw_sel[0], y_seat_m=[round(y_s0, 4), round(_y_seat1, 4)], bolt_centroid_yz_m=[round(y_b, 4), round(z_b, 4)],
                box_z_m=[_z_box0, round(_z_box1, 4)], box_y_m=[round(y_s0, 4), round(_y_beam[1], 4)], riser_z_m=[round(_zb_top, 4), _z_box0],
                profile_yz_m=[[round(a_, 4), round(b_, 4)] for a_, b_ in prof], utils={k_: round(v_, 4) for k_, v_ in u.items()},
                util_max=round(max(u.values()), 4), mass_parts_kg=dict(riser=round(m_riser, 4), box=round(m_box, 4), seat=round(m_seat, 4)),
                mass_kg=m_riser + m_box + m_seat)


_mcands = []
for _bx in MM["box_bx_cat_mm"]:
    for _tb in MM["box_t_cat_mm"]:
        for _ts in MM["seat_t_cat_mm"]:
            for _sy in MM["sy_cat_mm"]:
                for _rbx in MM["riser_bx_cat_mm"]:
                    if _rbx > _bx + 1e-9:
                        continue
                    for _rt in MM["riser_t_cat_mm"]:
                        r_ = mount_check(_bx, _tb, _ts, _sy, _rbx, _rt)
                        if r_ is not None and r_["util_max"] <= 0.8 + 1e-9:
                            _mcands.append(r_)
assert _mcands, "no module mount meets the checks"
MOUNT = min(_mcands, key=lambda r_: (round(r_["mass_kg"], 6), r_["box_bx_mm"]))
assert abs(P["module_mount_bracket_kg"] - round(MOUNT["mass_kg"], 3)) < 6e-4, \
    "calc.py module_mount_bracket_kg %.3f differs from the sized mount %.3f kg" % (P["module_mount_bracket_kg"], MOUNT["mass_kg"])
assert P["module_mount_brackets"] == 2 * MM["n_side"]
# mount x positions: free x ranges on the beam top (y 10..90) between the stations' fixed parts that share that lateral band (post,
# outrigger, clevis web: lateral gap < 10 mm), inflated by clear_fix; mounts under the hull pan (10 mm inside its end plates) and on
# the main beam; the front-most and rear-most free positions and the two interior free-range midpoints nearest to +-x_hull / 2
_occ = []
for i_, xp_ in enumerate(_xP):
    O_ = xp_ + UB["outrigger"]["axis_rel_pivot_m"][0]
    hx_ = max(UB["post"]["bx_mm"], UB["outrigger"]["a_mm"]) / 2000
    xw0 = xp_ + SU["clevis_plate_mm"][0] / 2000
    _occ.append((min(O_ - hx_, xw0, xp_ - SU["clevis_plate_mm"][0] / 2000) - MM["clear_fix_m"], max(O_ + hx_, xw0 + SU["clevis_web_t_mm"] / 1000) + MM["clear_fix_m"]))
_half = max(MOUNT["box_bx_mm"], MOUNT["riser_mm"][0]) / 2000
_lim = (-(_x_hull - P["pan_t_mm"] / 1000 - MM["clear_fix_m"]) + _half, (_x_hull - P["pan_t_mm"] / 1000 - MM["clear_fix_m"]) - _half)   # 10 mm
# FINAL ENGINEERING PASS: at the REAR end plate the tie-base backing plates (|Y| >= tow_base_backing_y_in_m, t_b forward of the end-plate
# inner face) stand over the V plate: a bolt row whose nut / washer (OD MM washer_od_mm) reaches into the backing's |Y| band keeps its
# washer >= clear_fix from the backing's inner face, so the rear end mount moves forward
_rows_y = [MOUNT["bolt_centroid_yz_m"][0] + sg_ * MOUNT["bolt_sy_mm"] / 2000 for sg_ in (1, -1)]
_r_w = MM["washer_od_mm"] / 2000
_bk_overlap = any(y_ + _r_w > P["tow_base_backing_y_in_m"] - MM["clear_fix_m"] for y_ in _rows_y)
_lim_bk = -(_x_hull - P["pan_t_mm"] / 1000 - P["tow_base_backing_t_mm"] / 1000) + MM["clear_fix_m"] + _r_w + MOUNT["bolt_sx_mm"] / 2000
_lim_rear_rule = "10 mm inside the pan end plate" if (not _bk_overlap or _lim_bk <= _lim[0]) else "washer >= 10 mm from the rear tie-base backing"
if _bk_overlap:
    _lim = (max(_lim[0], _lim_bk), _lim[1])
# HULL HARD POINTS (D-49): the rear station's aft support is the tow-base backing face (with the knee box's rear closure block flush
# with it); the rear mount seat and its bolting block start at or forward of that face: x >= backing face + seat half-length (calc.py
# hull_hard_points; plate_fe.py hull_hard_points asserts the block start and the bolt edge distance). The bolts thread into the
# block, so the washer rule above no longer describes a nut inside the pan; it is kept (it is the binding limit, unchanged position)
_lim_hp = None
if P.get("hp_fitted"):
    _lim_hp = -(_x_hull - P["pan_t_mm"] / 1000 - P["tow_base_backing_t_mm"] / 1000) + MOUNT["box_bx_mm"] / 2000
    if _lim_hp > _lim[0]:
        _lim = (_lim_hp, _lim[1])
        _lim_rear_rule = "hard points: seat aft edge at the tow-base backing face"
# inside the pan end plates' inner faces (CAD verify found 4.5 mm when the limit was taken from the outer face)
_free = []
_edges = sorted(_occ)
_x0 = _lim[0]
for a_, b_ in _edges:
    if a_ - _half > _x0 + 1e-9:
        _free.append((_x0, min(a_ - _half, _lim[1])))
    _x0 = max(_x0, b_ + _half)
if _x0 < _lim[1]:
    _free.append((_x0, _lim[1]))
_free = [(a_, b_) for a_, b_ in _free if b_ >= a_ - 1e-9 and a_ <= _lim[1] and b_ >= _lim[0]]
assert len(_free) >= 3, "not enough free beam length for 4 module mounts: %s" % _free
_xlo, _xhi = min(a_ for a_, b_ in _free), max(b_ for a_, b_ in _free)
MOUNT_X = []
for _k in range(MM["n_side"]):                     # spread: nearest free point to evenly spaced targets, 0.5 mm inside the free ranges
    _tgt = _xlo + (_xhi - _xlo) * _k / (MM["n_side"] - 1)
    _pts = [min(max(_tgt, a_ + 0.0005), b_ - 0.0005) if b_ - a_ > 0.001 else (a_ + b_) / 2 for a_, b_ in _free]
    MOUNT_X.append(min(_pts, key=lambda p_: abs(p_ - _tgt)))
MOUNT_X = sorted(MOUNT_X, reverse=True)
assert all(MOUNT_X[i_] - MOUNT_X[i_ + 1] >= 2 * _half + MM["clear_fix_m"] for i_ in range(len(MOUNT_X) - 1)), "module mounts too close: %s" % MOUNT_X
assert all(not (a_ - _half < x_ < b_ + _half) for x_ in MOUNT_X for a_, b_ in _occ), "a mount lies on a station's fixed parts"
MOUNT_X = [round(x_, 4) for x_ in MOUNT_X]
module_mounts = dict(
    n_per_module=MM["n_side"], n_total=2 * MM["n_side"], x_m=MOUNT_X, design=MOUNT, mass_each_kg=round(MOUNT["mass_kg"], 4),
    mass_total_kg=round(2 * MM["n_side"] * MOUNT["mass_kg"], 3),
    loads_per_mount_n={k_: [round(v_, 1) for v_ in vv_] for k_, vv_ in _cases_mm.items()},
    load_point_yz_m=[round(_load_pt[0], 4), round(_load_pt[1], 4)], bolt_capacities_kn=dict(FtRd=round(_FtRd / 1000, 2), FvRd=round(_FvRd / 1000, 2),
    FbRd_v_plate=round(_FbRd / 1000, 2), BpRd_v_plate=round(_BpRd / 1000, 2)), rules=MM, free_x_ranges_m=[[round(a_, 4), round(b_, 4)] for a_, b_ in _free],
    station_keepout_x_m=[[round(a_, 4), round(b_, 4)] for a_, b_ in _occ],
    rear_end_limit=dict(x_min_m=round(_lim[0], 4), rule=_lim_rear_rule, bolt_rows_y_m=[round(y_, 4) for y_ in _rows_y],
                        backing_limit_x_m=round(_lim_bk, 4), hard_point_closure_limit_x_m=(round(_lim_hp, 4) if _lim_hp is not None else None)),
    basis="CAD FINDINGS CLOSED (owner decision 9): 4 bolted mounts per module (riser on the frame beam, box under the hull V plate, sloped "
          "seat, 4 x M16 10.9); cases V 3 g x load per track, LAT 2 g x gross on one module + 1 g, LONG max(braking 0.8 g x load per track, "
          "towing 2 W / 2) + 1 g, equal share of the 4 mounts (ASSUMED), load at the beam centroid; lightest catalogue combination with every "
          "utilisation <= 0.8; box top 35 mm under the top run, seat end 35 mm from the band inner edge, box bottom on the ground-clearance plane",
    not_covered="hull V plate at the seats and the hull side of the bolts: HULL HARD POINTS (the bolts thread into tapped bolting blocks "
                "in the knee boxes), checked in plate_fe.json hull_hard_points and module_mount_seats (the bare-plate / doubler rows there are "
                "the FINAL PASS reference, which fails); the bearing / punching checks on the 6 mm V plate are kept as computed (the bolt now "
                "threads into the block, so punching under a nut no longer applies; bearing still does); bolt prying; the 12.9 deg seat slope "
                "(bolt group treated as horizontal); box side-plate shear and the box-to-seat welds (continuous fillets ASSUMED); fatigue")
_mi_bolts = 2 * MM["n_side"] * MM["bolt_n"]
module = dict(bolts=_mi_bolts, size=MM["bolt"], per_module=MM["n_side"] * MM["bolt_n"], load_3g_kn=round(MM["g_vert"] * _per_track * G / 1000, 1),
              per_bolt_kn_max_tension=round(max(MOUNT["utils"]["bolt"], 0) * _FtRd / 1000, 2), bolt_util_max=MOUNT["utils"]["bolt"],
              m16_tension_cap_kn=round(_FtRd / 1000, 1), m16_shear_cap_kn=round(_FvRd / 1000, 1),
              torque_nm=round(A["bolt_K"] * 0.016 * A["preload_frac"] * A["m16_proof_kn"] * 1e3, -1),
              basis="CAD FINDINGS CLOSED: replaced the generic 8-bolt shear check by the designed mounts (chassis.module_mounts)",
              superseded_v5_check=dict(bolts=A["module_bolts"], note="V5 generic: 8 x M16 in shear at 3 g, no bracket design"))
out["chassis"]["module_interface"] = module
out["chassis"]["module_mounts"] = module_mounts

# ---- CAD FINDINGS CLOSED (owner decision 5): rear tow eyes relocated AFT on a rear tow frame ---------------------------------------
# The V5 rear lugs stood in the 85 mm slot between the rear bay side and the band: any shackle (pin along Y) reached the band, and a
# rigid tow bar pinned to them cannot meet the 35 mm band rule (slot 85 = 10 to the bay + 35 to the band + 40 left for a fork, pin
# heads and lug) nor carry the +-10 deg lateral component (out of the lug plane). Robust option: the eyes move aft of the rear bay,
# behind the bay rear face, horizontal lug plates (the +-10 deg procedure pulls act in the lug plane, as the front lugs), a standard
# bow shackle allowed (ASSUMED 4.75 t class envelope, pin 22, eye OD 48). Load path: two RHS ties in the slots (welded to the hull rear
# end plate and stitched to the bay side walls, not credited) joined behind the bay by an RHS cross beam (portal in plan, moment
# joints); the lug on a cap plate at each tie end. Rating per eye = 2 x gross weight (tow_eye_factor, as the front eyes); cases:
# towing load 2 W (as the front rails: one eye at its rating) on one eye, or shared by both eyes (bridle, W each), 0 / +-10 deg lateral
# (towing procedure limit, front rule used for the rear), horizontal. Frame analysis: 2D plan frame (portal: 2 ties + cross beam),
# direct stiffness, tie ends FIXED at the hull rear end plate (all-round weld, checked) AND, FINAL ENGINEERING PASS, tie ends on a
# rotational SPRING = the base stiffness of the backed end plate (each tie passes through a cut-out in the 6 mm end plate onto a
# backing plate in the pan corner; full-width top chord; plate_fe.py tow_base FE, which also checks the plate, backing, chord and
# welds under these base actions); every check is the envelope of the two supports. Utilisation
# <= 0.8 (members fy / 1.5 as the front-module rails; lug EN 1993-1-8 Tables 3.9 / 3.10 at F / 0.8; welds 4.5.3.2).
RT = dict(tie_by_cat_mm=[40.0, 50.0], tie_hz_cat_mm=[60.0, 70.0, 80.0], tie_t_cat_mm=[4.0, 5.0, 6.3, 8.0],
          beam_bx_cat_mm=[40.0, 50.0, 60.0], beam_hz_cat_mm=[60.0, 80.0, 100.0], beam_t_cat_mm=[4.0, 5.0, 6.3, 8.0],
          lug_t_cat_mm=[10.0, 12.0, 15.0, 20.0, 25.0], cap_t_cat_mm=[8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0],
          angles_deg=(0.0, 10.0, -10.0),
          weld_angle_deg=30.0, E=210000.0, pin_d_mm=22.0, hole_clear_mm=2.0, util_max=0.8,
          base_k_nmm_rad=P["tow_rear_base_k_knm_rad"] * 1e6,   # FINAL PASS: semi-rigid base (plate_fe.py tow_base FE stiffness, rounded down)
          base_supports=("fixed", "spring"))
_rbg_x = S["vehicle"]["rear_bay_x_m"]
_trk_end = P["drive_sprocket_x_abs_m"] + P["road_wheel_dia_m"] / 2


def _frame2d(nodes, members, supports, loads, springs=None):
    """Linear 2D frame (x, y, rz) direct stiffness. nodes: {name: (x, y)} mm; members: [(a, b, E, A, I)]; supports: {name: (fx, fy, fr)}
    True = fixed DOF; loads: {name: (Fx, Fy, Mz)} N, Nmm. Returns {member index: (N_a, V_a, M_a, N_b, V_b, M_b)} local end forces."""
    names = list(nodes)
    idx = {n_: i_ for i_, n_ in enumerate(names)}
    nd = 3 * len(names)
    K = [[0.0] * nd for _ in range(nd)]
    F = [0.0] * nd
    kloc = []
    for a_, b_, E_, A_, I_ in members:
        (x1, y1), (x2, y2) = nodes[a_], nodes[b_]
        L_ = math.hypot(x2 - x1, y2 - y1); c, s_ = (x2 - x1) / L_, (y2 - y1) / L_
        k = [[E_ * A_ / L_, 0, 0, -E_ * A_ / L_, 0, 0],
             [0, 12 * E_ * I_ / L_ ** 3, 6 * E_ * I_ / L_ ** 2, 0, -12 * E_ * I_ / L_ ** 3, 6 * E_ * I_ / L_ ** 2],
             [0, 6 * E_ * I_ / L_ ** 2, 4 * E_ * I_ / L_, 0, -6 * E_ * I_ / L_ ** 2, 2 * E_ * I_ / L_]]
        k += [[-k[0][0], 0, 0, k[0][0], 0, 0], [0, -k[1][1], -k[1][2], 0, k[1][1], -k[1][2]], [0, k[2][1], k[2][5], 0, -k[2][1], k[2][2]]]
        T = [[c, s_, 0, 0, 0, 0], [-s_, c, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, c, s_, 0], [0, 0, 0, -s_, c, 0], [0, 0, 0, 0, 0, 1]]
        kg = [[sum(T[r][i] * k[r][q] * T[q][j] for r in range(6) for q in range(6)) for j in range(6)] for i in range(6)]
        dofs = [3 * idx[a_] + i_ for i_ in range(3)] + [3 * idx[b_] + i_ for i_ in range(3)]
        for i_ in range(6):
            for j_ in range(6):
                K[dofs[i_]][dofs[j_]] += kg[i_][j_]
        kloc.append((k, T, dofs))
    for n_, (fx, fy, mz) in loads.items():
        F[3 * idx[n_]] += fx; F[3 * idx[n_] + 1] += fy; F[3 * idx[n_] + 2] += mz
    for n_, kr in (springs or {}).items():                 # FINAL PASS: rotational base spring (N mm / rad) on rz
        K[3 * idx[n_] + 2][3 * idx[n_] + 2] += kr
    free = [i_ for i_ in range(nd) if not supports.get(names[i_ // 3], (False, False, False))[i_ % 3]]
    n_ = len(free)
    Mx = [[K[free[i_]][free[j_]] for j_ in range(n_)] + [F[free[i_]]] for i_ in range(n_)]
    for c_ in range(n_):                                   # Gauss-Jordan with partial pivoting
        p_ = max(range(c_, n_), key=lambda r_: abs(Mx[r_][c_]))
        Mx[c_], Mx[p_] = Mx[p_], Mx[c_]
        for r_ in range(n_):
            if r_ != c_:
                f_ = Mx[r_][c_] / Mx[c_][c_]
                Mx[r_] = [a__ - f_ * b__ for a__, b__ in zip(Mx[r_], Mx[c_])]
    d = [0.0] * nd
    for i_ in range(n_):
        d[free[i_]] = Mx[i_][n_] / Mx[i_][i_]
    res = {}
    for m_i, (k, T, dofs) in enumerate(kloc):
        dl = [sum(T[i_][j_] * d[dofs[j_]] for j_ in range(6)) for i_ in range(6)]
        res[m_i] = [sum(k[i_][j_] * dl[j_] for j_ in range(6)) for i_ in range(6)]
    return res


def tow_frame_check(tie, beam, t_lug, t_cap):
    """Rear tow frame utilisations for sections tie (by, hz, t), beam (bx, hz, t), lug t, cap t; None if the geometry does not fit."""
    by, hz, tt = tie
    bx, hb_, tb = beam
    Pq = dict(P, tow_rear_tie_mm=list(tie), tow_rear_beam_mm=list(beam), tow_rear_cap_t_mm=t_cap)
    d0 = RT["pin_d_mm"] + RT["hole_clear_mm"]
    F_d = F_te / RT["util_max"]
    a_min = F_d / (2 * t_lug * A["s355_fy_mpa"]) + 2 * d0 / 3
    c_min = F_d / (2 * t_lug * A["s355_fy_mpa"]) + d0 / 3
    rnd5 = lambda v: math.ceil(v / 5.0) * 5.0
    R_l, w_l = d0 / 2 + rnd5(a_min), 2 * rnd5(c_min) + d0
    Pq["tow_rear_lug"] = [t_lug, R_l, w_l, d0]
    g_ = _calc_mod.rear_tow_frame(Pq, dict(x_front_m=_rbg_x[0], x_rear_m=_rbg_x[1]))
    if not g_["tie_fits_end_plate"] or -g_["lug_tip_x_m"] > _trk_end + 1e-9 or by / 1000 > _y_band - SU["clear_band_m"] - P["bay_rear_w_m"] / 2 + 1e-9:
        return None
    if F_te / (1.5 * t_lug * RT["pin_d_mm"] * A["s355_fy_mpa"]) > RT["util_max"] + 1e-9:
        return None
    if g_["lug_y_m"] - w_l / 2000 < 0 or hb_ > 2 * (g_["tie_z_m"][1] - P["ground_clearance_m"]) * 1000:
        return None
    y_t = (g_["tie_y_m"][0] + g_["tie_y_m"][1]) / 2 * 1000
    xh, xb = g_["tie_x_m"][1] * 1000, (g_["beam_x_m"][0] + g_["beam_x_m"][1]) / 2 * 1000   # FINAL PASS: tie end on the backing face
    At, Wt_ip, Wt_op, Amt = _rhs_props(by, hz, tt)             # in-plan bending: depth by -> W about the axis along hz = Wt_op
    Ab_, Wb_v, Wb_ip, Amb_ = _rhs_props(bx, hb_, tb)            # beam: in-plan depth bx -> Wb_ip
    It = Wt_op * by / 2
    Ib = Wb_ip * bx / 2
    nodes = dict(AL=(xh, y_t), BL=(xb, y_t), AR=(xh, -y_t), BR=(xb, -y_t))
    mem = [("AL", "BL", RT["E"], At, It), ("AR", "BR", RT["E"], At, It), ("BL", "BR", RT["E"], Ab_, Ib)]
    xl, yl = g_["lug_hole_x_m"] * 1000, g_["lug_y_m"] * 1000
    u = _collections.defaultdict(float)
    worst = {}
    base = []
    for sup in ("fixed", "spring"):
        sp = {"AL": (True, True, sup == "fixed"), "AR": (True, True, sup == "fixed")}
        spr = {"AL": RT["base_k_nmm_rad"], "AR": RT["base_k_nmm_rad"]} if sup == "spring" else None
        for both in (False, True):
            for th in RT["angles_deg"]:
                Fe = F_te / 2 if both else F_te                # towing load 2 W: on one eye, or shared by both (bridle)
                Fx, Fy = -Fe * math.cos(math.radians(th)), Fe * math.sin(math.radians(th))
                loads = {}
                for nn, sg in (("BL", 1), ("BR", -1)):
                    if nn == "BR" and not both:
                        continue
                    dxl, dyl = xl - xb, sg * yl - sg * y_t
                    loads[nn] = (Fx, Fy, dxl * Fy - dyl * Fx)
                rr = _frame2d(nodes, mem, sp, loads, spr)
                base.append(dict(support=sup, case="both eyes at W" if both else "one eye at 2 W", deg=th,
                                 left=dict(N_n=round(rr[0][0], 1), V_n=round(rr[0][1], 1), M_nmm=round(rr[0][2], 1)),
                                 right=dict(N_n=round(rr[1][0], 1), V_n=round(rr[1][1], 1), M_nmm=round(rr[1][2], 1))))
                for m_i, (Na, Va, Ma, Nb, Vb, Mb) in rr.items():
                    A_, W_, h_, t_ = (At, Wt_op, hz, tt) if m_i < 2 else (Ab_, Wb_ip, hb_, tb)
                    M_ = max(abs(Ma), abs(Mb)); N_ax = max(abs(Na), abs(Nb)); V_ = max(abs(Va), abs(Vb))
                    sig = N_ax / A_ + M_ / W_
                    tau = V_ / (2 * h_ * t_)
                    key = "tie" if m_i < 2 else "beam"
                    uu = math.sqrt(sig ** 2 + 3 * tau ** 2) / (A["s355_fy_mpa"] / 1.5)
                    if uu > u[key]:
                        u[key] = uu
                        worst[key] = dict(case="%s base, %s, %+g deg" % (sup, "both eyes at W" if both else "one eye at 2 W", th), N_kn=round(N_ax / 1000, 2),
                                          M_knm=round(M_ / 1e6, 3), V_kn=round(V_ / 1000, 2))
                    # end welds (all-round fillet): tie end on the hull plate (end a), beam ends on the ties
                    if (m_i < 2) or True:
                        wb_, wh_ = (by, hz) if m_i < 2 else (bx, hb_)
                        for aw in N_["SU"]["weld_throats_mm"]:
                            if aw > 0.7 * t_ + 1e-9:
                                aw = None
                                break
                            Aw, _w1, Ww_ip, _ = N_["weld_group_rect"](wb_, wh_, aw)
                            uw = N_["weld_u"](N_ax / Aw + M_ / Ww_ip, V_ / Aw)
                            if uw <= RT["util_max"] + 1e-12:
                                break
                        kw = "weld_tie_hull" if m_i < 2 else "weld_beam_tie"
                        u[kw] = max(u[kw], uw if aw else 9.9)
                        u[kw + "_throat"] = max(u.get(kw + "_throat", 0.0), aw if aw else 99.0)
    # lug: bearing, Type A geometry (by construction), base section in plane at +-10 deg, weld to the cap at 30 deg (as the front lugs)
    u["lug_bearing"] = F_te / (1.5 * t_lug * RT["pin_d_mm"] * A["s355_fy_mpa"])
    th = math.radians(max(RT["angles_deg"]))
    u["lug_base"] = (F_te * math.cos(th) / (t_lug * w_l) + 6 * F_te * math.sin(th) * R_l / (t_lug * w_l ** 2)) / (A["s355_fy_mpa"] / 1.5)
    thw = math.radians(RT["weld_angle_deg"])
    aw_l = None
    for aw in N_["SU"]["weld_throats_mm"]:
        if aw > 0.7 * t_lug + 1e-9:
            break
        Iw = 2 * aw * w_l ** 3 / 12
        uw = N_["weld_u"](F_te * math.cos(thw) / (2 * w_l * aw) + F_te * math.sin(thw) * R_l * (w_l / 2) / Iw, F_te * math.sin(thw) / (2 * w_l * aw))
        if uw <= RT["util_max"] + 1e-12:
            aw_l = (aw, uw)
            break
    if aw_l is None:
        return None
    u["weld_lug_cap"] = aw_l[1]
    # lug welded on the outer face of the tie end cap. The cap (Z-quality plate, EN 10164 Z35: through-thickness tension) is a beam
    # spanning between the tie side-wall centrelines with overhangs, loaded by the lug base line load over the lug width w_l:
    # q(y) = F_x / w_l + Mz (y - y_l) / (w_l^3 / 12), Mz = |F_y| R (lateral component at the hole, lever R to the cap face); statics for
    # the two wall reactions, bending moment scanned over the lug width (1 mm steps). Beam width = h_z (the tie depth; EN 1993-1-8 eq.
    # (4.6a) effective width t_lug + 2 sqrt(2) a + 7 t_c is larger for every catalogue cap, the top / bottom walls not credited).
    # Each side wall takes its reaction through the cap (45 deg spread: wall t x (t_lug + 2 t_c), bearing / through-thickness).
    # Cap to tie: all-round fillet on the tie end (pull, Mz + pull x lug offset from the tie axis, F_y).
    y_a = g_["tie_y_m"][0] * 1000 + tt / 2
    y_b = g_["tie_y_m"][1] * 1000 - tt / 2
    y_c = g_["lug_y_m"] * 1000
    e_y = abs(y_c - (y_a + y_b) / 2)
    aw_c = None
    for aw in N_["SU"]["weld_throats_mm"]:
        if aw > 0.7 * min(t_cap, tt) + 1e-9:
            break
        Aw, _w1, Ww_ip, _ = N_["weld_group_rect"](by, hz, aw)
        uw = max(N_["weld_u"](F_te * math.cos(math.radians(th_)) / Aw
                              + (abs(F_te * math.sin(math.radians(th_))) * R_l + F_te * math.cos(math.radians(th_)) * e_y) / Ww_ip,
                              abs(F_te * math.sin(math.radians(th_))) / Aw) for th_ in RT["angles_deg"])
        if uw <= RT["util_max"] + 1e-12:
            aw_c = (aw, uw)
            break
    if aw_c is None:
        return None
    u["weld_cap_tie"] = aw_c[1]
    n_q = int(round(w_l))
    ys_ = [y_c - w_l / 2 + (i_ + 0.5) * w_l / n_q for i_ in range(n_q)]
    for th_ in RT["angles_deg"]:
        Fx_, Mz_ = F_te * math.cos(math.radians(th_)), abs(F_te * math.sin(math.radians(th_))) * R_l
        for sgn in (1, -1):
            Pi = [(Fx_ / w_l + sgn * Mz_ * (y_ - y_c) / (w_l ** 3 / 12)) * w_l / n_q for y_ in ys_]
            R_b = sum(p_ * (y_ - y_a) for p_, y_ in zip(Pi, ys_)) / (y_b - y_a)
            R_a = sum(Pi) - R_b
            M_max = 0.0
            for k_ in range(int(w_l) + 1):
                yq = y_c - w_l / 2 + k_
                m_ = (R_a * (yq - y_a) if yq > y_a else 0.0) + (R_b * (yq - y_b) if yq > y_b else 0.0) \
                    - sum(p_ * (yq - y_) for p_, y_ in zip(Pi, ys_) if y_ < yq)
                M_max = max(M_max, abs(m_))
            sig = M_max / (hz * t_cap ** 2 / 6)
            tau = 1.5 * max(abs(R_a), abs(R_b)) / (hz * t_cap)
            u["cap_bending"] = max(u["cap_bending"], math.sqrt(sig ** 2 + 3 * tau ** 2) / (A["s355_fy_mpa"] / 1.5))
            u["cap_wall_bearing"] = max(u["cap_wall_bearing"], max(abs(R_a), abs(R_b)) / (tt * (t_lug + 2 * t_cap)) / (A["s355_fy_mpa"] / 1.5))
    um = max(v_ for k_, v_ in u.items() if not k_.endswith("_throat"))
    return dict(tie_mm=list(tie), beam_mm=list(beam), cap_t_mm=t_cap, lug=dict(t_mm=t_lug, outer_radius_mm=R_l, width_mm=w_l, hole_d0_mm=d0,
                a_mm=rnd5(a_min), c_mm=rnd5(c_min), weld_throat_mm=aw_l[0], cap_weld_throat_mm=aw_c[0], cap_quality="EN 10164 Z35"),
                geometry={k_: v_ for k_, v_ in g_.items() if k_ != "low_rear_points"},
                utils={k_: round(v_, 4) for k_, v_ in u.items()}, util_max=round(um, 4), worst_actions=worst, mass_kg=g_["mass_kg"],
                base_actions=base)


_EIL = RT["E"] * _rhs_props(*[float(v) for v in P["tow_rear_tie_mm"]])[2] * P["tow_rear_tie_mm"][0] / 2 \
    / (_calc_mod.rear_tow_frame(P, dict(x_front_m=_rbg_x[0], x_rear_m=_rbg_x[1]))["tie_len_m"] * 1000)   # E I (in plan) / L of the tie, N mm
_tcands = []
for _tie in [(b_, h_, t_) for b_ in RT["tie_by_cat_mm"] for h_ in RT["tie_hz_cat_mm"] for t_ in RT["tie_t_cat_mm"]]:
    for _bm in [(b_, h_, t_) for b_ in RT["beam_bx_cat_mm"] for h_ in RT["beam_hz_cat_mm"] for t_ in RT["beam_t_cat_mm"]]:
        for _tl in RT["lug_t_cat_mm"]:
            for _tc in RT["cap_t_cat_mm"]:
                r_ = tow_frame_check(_tie, _bm, _tl, _tc)
                if r_ is not None and r_["util_max"] <= RT["util_max"] + 1e-9:
                    _tcands.append(r_)
assert _tcands, "no rear tow frame meets the checks"
TOWF = min(_tcands, key=lambda r_: round(r_["mass_kg"], 6))
for _k, _v in (("tow_rear_tie_mm", TOWF["tie_mm"]), ("tow_rear_beam_mm", TOWF["beam_mm"])):
    assert [float(x) for x in P[_k]] == [float(x) for x in _v], "calc.py %s %s is not the sized %s" % (_k, P[_k], _v)
assert abs(P["tow_rear_cap_t_mm"] - TOWF["cap_t_mm"]) < 1e-9
assert [float(x) for x in P["tow_rear_lug"]] == [TOWF["lug"]["t_mm"], TOWF["lug"]["outer_radius_mm"], TOWF["lug"]["width_mm"], TOWF["lug"]["hole_d0_mm"]], \
    "calc.py tow_rear_lug %s is not the sized lug" % P["tow_rear_lug"]
assert abs(S["chassis"]["rear_tow_frame"]["mass_kg"] - round(TOWF["mass_kg"], 4)) < 1e-4
# front lugs and caps as drawn (cad/build_cad.py lug_outline / end cap): Type A outline, hole at the outer radius from the cap
_tl_ = out["chassis"]["mobility"]["tow_eyes"]["lug"]
_Rf, _wf, _tf, _d0f = _tl_["outer_radius_mm"], _tl_["lug_width_mm"], _tl_["plate_t_mm"], _tl_["hole_d0_mm"]
_segf = (_wf / 2) * math.sqrt(_Rf ** 2 - (_wf / 2) ** 2) + _Rf ** 2 * math.asin(_wf / 2 / _Rf)
_m_front_lugs = 2 * _tf * (_Rf * _wf + _segf - math.pi * (_d0f / 2) ** 2) * 1e-9 * P["steel_density"]
_m_front_caps = 2 * FM["tow_cap_t_mm"] * max(_wf, FM["rail"][0]) * FM["rail"][1] * 1e-9 * P["steel_density"]
assert abs(P["tow_front_lugs_kg"] - round(_m_front_lugs, 3)) < 6e-4 and abs(P["tow_front_caps_kg"] - round(_m_front_caps, 3)) < 6e-4, \
    "calc.py front tow lugs / caps %.3f / %.3f differ from the drawn %.3f / %.3f kg" % (P["tow_front_lugs_kg"], P["tow_front_caps_kg"], _m_front_lugs, _m_front_caps)
rear_tow_frame = dict(TOWF, rating_kn_each=round(F_te / 1000, 2), design_force_kn=round(F_te / RT["util_max"] / 1000, 2), rules=RT,
                      track_end_x_m=round(-_trk_end, 4), shackle_envelope="ASSUMED 4.75 t bow shackle: pin 22, eye OD 48 (+-24 mm about the lug), "
                      "bow 75 beyond the pin; the shackle WLL must be selected >= the service tow load (the eye rating is 2 W)",
                      band_clearance_rule="lug and shackle eyes >= 35 mm from the band inner edge (|Y| <= %.3f m)" % (_y_band - SU["clear_band_m"]),
                      front_lugs_drawn_kg=round(_m_front_lugs, 4), front_caps_drawn_kg=round(_m_front_caps, 4),
                      basis="CAD FINDINGS CLOSED (owner decision 5): see the structural.py block comment; lightest catalogue combination "
                            "with every utilisation <= 0.8 and the lug tip inside the rear track end; FINAL PASS: every check for a FIXED "
                            "base and for the SPRING base of the backed end plate (plate_fe.json tow_base stiffness, rounded down), envelope",
                      base_stiffness=dict(k_param_knm_rad=P["tow_rear_base_k_knm_rad"], tie_EI_over_L_knm_rad=round(_EIL / 1e6, 1),
                                          ratio_k_over_EI_L=round(P["tow_rear_base_k_knm_rad"] * 1e6 / _EIL, 2),
                                          rigid_if_ratio_ge=30.0, classification="rigid" if P["tow_rear_base_k_knm_rad"] * 1e6 >= 30 * _EIL else "semi-rigid",
                                          basis="EN 1993-1-8 5.2.2.5 (column bases, k = 30 for unbraced frames): S_j,ini >= 30 E I_tie / L_tie "
                                                "-> rigid; else semi-rigid: the portal is checked with the spring (and fixed) base"),
                      not_covered="the tie-to-bay-side stitch welds (not credited); vertical pull components (towing procedure: horizontal "
                                  "pulls, as the front eyes); fatigue; the hull rear end plate, backing and chord are checked in plate_fe.json "
                                  "tow_base (FINAL PASS)")
out["chassis"]["mobility"]["tow_eyes"]["rear_tow_frame"] = rear_tow_frame
out["chassis"]["mobility"]["tow_eyes"]["lug"]["rear_lugs"] = ("CAD FINDINGS CLOSED: relocated aft onto the rear tow frame (tow_eyes.rear_tow_frame), "
                                                               "lug plate horizontal, pulls within +-10 deg in its plane; the V5 lugs in the "
                                                               "slot beside the bay are removed")

# ---- RE-BASELINE: CG height and static stability (owner task 5) -----------------------------------------------------------------
# CG height from the itemised component z positions (every BOM line; the chassis by its parametric lines), static side-slope and
# grade tipping with body roll / pitch on the springs. Requirement ASSUMED applicable: MIL-DTL-62013E(AT) para 3.5.15 (US Army
# M548A1 / M730A1 full-tracked carriers): 60 % grade, 30 % side slope (operating requirements used as static tipping checks; the
# model's own grade requirement stays FM-SYS-004, 35 %). Functions below: SCRATCH lc/stability.py (COIL-OVER B pass), unchanged.
REQ = dict(side_slope=0.30, grade=0.60,
           source="MIL-DTL-62013E(AT) para 3.5.15 (US Army, M548A1/M730A1 full-tracked carriers): 60 % grade, 30 % side slope; "
                  "https://combatassaulttacticalvehiclestra.emilspec.com/MIL-DTL-62013/page11.html (ASSUMED applicable; operating "
                  "requirements, used here as static tipping requirements)")


def band_path_centroid_z(P):
    """Band mid-plane path: offset (radius r_env - t/2) of the convex wheel-centre polygon (idler, front/rear road wheel, sprocket).
    Returns (length, z centroid), sampled."""
    r_env = P["road_wheel_dia_m"] / 2; t = P["track_band_t_m"]; rho = r_env - t / 2
    Lc = P["track_contact_len_m"]; xi = Lc / 2 + P["drive_sprocket_offset_m"]; zi = r_env + P["sprocket_raise_m"]
    pts = [(xi, zi), (Lc / 2, r_env), (-Lc / 2, r_env), (-xi, zi)]       # convex, clockwise in (x, z)? build hull samples
    samp = []
    for k in range(3600):
        a = 2 * math.pi * k / 3600
        nx, nz = math.cos(a), math.sin(a)
        # support point of the polygon in direction n, then offset by rho
        p = max(pts, key=lambda q: q[0] * nx + q[1] * nz)
        samp.append((p[0] + rho * nx, p[1] + rho * nz))
    Ltot = 0.0; mz = 0.0
    for i in range(len(samp)):
        a, b = samp[i], samp[(i + 1) % len(samp)]
        s = math.hypot(b[0] - a[0], b[1] - a[1]); Ltot += s; mz += s * (a[1] + b[1]) / 2
    return Ltot, mz / Ltot


def capsule_items(S):
    P = S["params"]
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    H_ext = P["cap_hgt"] + 2 * t_wall
    z0 = P["ground_clearance_m"] + P["floor_pan_m"]                       # capsule reference bottom (CAD Z_CAP_REF_BOT)
    rho = P["steel_density"]; L, W, H = P["cap_len"], P["cap_wid"], P["cap_hgt"]
    z_floor, z_roof, z_mid = z0 + t_wall / 2, z0 + H_ext - t_wall / 2, z0 + H_ext / 2
    parts = [(L * W * P["roof_steel_mm"] / 1000 * rho, z_roof), (L * W * P["wall_steel_mm"] / 1000 * rho, z_floor),
             ((2 * L * H + 2 * W * H) * P["wall_steel_mm"] / 1000 * rho, z_mid),
             (L * W * P["liner_areal_kg_m2"], z_roof), (L * W * P["liner_areal_kg_m2"], z_floor),
             ((2 * L * H + 2 * W * H) * P["liner_areal_kg_m2"], z_mid)]
    z_arm = sum(m * z for m, z in parts) / sum(m for m, _ in parts)
    st = S["stiffeners"]
    z_st = (st["side_walls_kg"] * z_mid + st["roof_kg"] * (z0 + H_ext + 0.035) + st["front_end_wall_kg"] * z_mid) / st["total_kg"]
    z_cell_floor = z0 + (H_ext - (H + 2 * (P["wall_steel_mm"] + P["liner_mm"]) / 1000)) / 2 + (P["wall_steel_mm"] + P["liner_mm"]) / 1000
    return dict(z0=z0, H_ext=H_ext, z_armour=z_arm, z_stiff=z_st, z_cell_floor=z_cell_floor, z_mid=z_mid)


def cage_z(S):
    P = S["params"]; env = S["cage"]["envelope_m"]; Lc, Wc, Hc = env
    z0 = P["ground_clearance_m"] + P["floor_pan_m"]
    A_roof, A_sides, A_ends = Lc * Wc, 2 * Lc * Hc, 2 * Wc * Hc
    return (A_roof * (z0 + Hc) + (A_sides + A_ends) * (z0 + Hc / 2)) / (A_roof + A_sides + A_ends)


def items(S, T, chassis_lines=None, chassis_lump_z=None, mast="stowed", susp_z=None):
    """List of (name, mass, x, y, z, basis). chassis_lines: [(key, mass, ...)] (bottom-up) or None (lump at chassis_lump_z)."""
    P = S["params"]; X = P["cg_x_m"]
    cap = capsule_items(S)
    fm = {i["item"]: i for i in T["front_module"]["cases"]["baseline"]["items"]}
    r_env = P["road_wheel_dia_m"] / 2; zi = r_env + P["sprocket_raise_m"]
    bom = {k: m for (k, m) in zip(["chassis", "motors", "battery", "bay_box", "genset", "genset_adapter_bars", "fuel", "winch", "winch_cradle",
                                   "mud_kit", "capsule_armour", "stiffeners", "fitout", "cooling_kit", "cage", "cage_gate", "bay_hood", "front_net_cover",
                                   "front_module_guard", "electronics", "threat_warning", "mast_kit", "payload", "margin"], [b[1] for b in S["bom"]])}
    out = []
    if chassis_lines is None:
        out.append(("chassis (lump)", bom["chassis"], X["chassis"], 0.0, chassis_lump_z, "ASSUMED z = bottom-up chassis CG height"))
    else:
        zt = {}
        blen, bz = band_path_centroid_z(P)
        zt["track_bands"] = (bz, "band mid-plane path centroid (wheel-centre polygon offset)")
        Zp_bot = P["ground_clearance_m"]; Zp_top = Zp_bot + P["floor_pan_m"]
        zt["hull_tub_plates"] = ((Zp_bot + Zp_top - 0.080) / 2 * 0.80 + (Zp_top - 0.040) * 0.12 + (Zp_bot + Zp_top) / 2 * 0.08,
                                 "V plates (80 %) at the V mid-height, side strips (12 %) at the strip mid, end plates (8 %) at mid (mass shares of the CAD plates)")
        zt["frame_beams"] = (susp_z["beam"], "RHS centroid (main beam) / extensions")
        zt["road_wheels"] = (r_env, "wheel centres at ride")
        zt["sprockets"] = (zi, "sprocket centre"); zt["idlers"] = (zi, "idler centre")
        zt["hubs_bearings"] = (r_env * 0.85 + zi * 0.15, "road-wheel hubs at the wheel centres, idler hubs at the idler centres (mass weighted)")
        zt["tensioners"] = (zi, "at the idler")
        zt["suspension_stations"] = (susp_z["station"], "station part centroids (arm, saddle/lug, coil-over, upper bracket, pivot)")
        zt["bump_stops"] = (susp_z["coilover"], "inside the coil-over")
        zt["module_mount_brackets"] = (Zp_top - 0.05, "hull side, ASSUMED")
        zt["front_module_rails"] = (fm["rails"]["z_m"], "structural.json front_module items")
        zt["tow_eyes"] = (0.63, "CAD rear lug Z 660, front lugs at the rail centroid Z 601 (mean)")
        _tbb = S["chassis"]["tow_base_backing"]; _mb = _tbb["mass_parts_kg"]
        _zb_ = (_tbb["backing_z_m"][0] + _tbb["backing_z_m"][1]) / 4 + _tbb["backing_z_m"][2] / 2
        zt["tow_base_backing"] = ((_mb["backings"] * _zb_ + _mb["chord"] * sum(_tbb["chord_z_m"]) / 2 + _mb["tie_cutouts"] * sum(S["chassis"]["rear_tow_frame"]["tie_z_m"]) / 2)
                                  / (_mb["backings"] + _mb["chord"] + _mb["tie_cutouts"]),
                                  "FINAL PASS: backings (mean of the V-line and chord heights), chord at its mid, cut-outs at the tie centre (mass weighted)")
        if "hull_hard_points" in S["chassis"]:
            zt["hull_hard_points"] = (S["chassis"]["hull_hard_points"]["cg_z_m"], "HULL HARD POINTS: part centroids (top plates, webs, bulkheads, blocks), mass weighted (calc.py)")
        mz = sum(m * zt[k][0] for k, m, *_ in chassis_lines if k in zt); mm = sum(m for k, m, *_ in chassis_lines if k in zt)
        zt["fasteners_allowance"] = (mz / mm, "at the CG of the other chassis lines")
        for k, m, *_ in chassis_lines:
            xk = -P["drive_sprocket_x_abs_m"] if k == "sprockets" else (P["drive_sprocket_x_abs_m"] if k in ("idlers", "tensioners") else
                 (fm["rails"]["x_m"] if k == "front_module_rails" else 0.0))
            out.append(("chassis: " + k, m, xk, 0.0, zt[k][0], zt[k][1]))
    out.append(("motors", bom["motors"], X["motors"], 0.0, zi, "hub motors at the sprockets"))
    nb = P["batt_cells_bays"]; fr = nb[2] / sum(nb)
    out.append(("battery under floor", bom["battery"] * (1 - fr), X["battery_under_floor"], 0.0, Zp(P) - P["bay_under_h_m"] / 2, "bay centre (CAD z 0.58..0.70)"))
    out.append(("battery rear bay", bom["battery"] * fr, X["battery_rear_bay"], 0.0, P["ground_clearance_m"] + P["bay_rear_h_m"] / 2, "rear bay centre (CAD z 0.50..0.75)"))
    out.append(("rear bay box", bom["bay_box"], X["bay_box"], 0.0, P["ground_clearance_m"] + P["bay_rear_h_m"] / 2, "rear bay box centre"))
    out.append(("genset", bom["genset"], X["genset"], 0.0, fm["genset_at_rear_flat"]["z_m"], "structural.json front_module items"))
    out.append(("genset adapter bars", bom["genset_adapter_bars"], X["genset_adapter_bars"], 0.0, fm["adapter_flats"]["z_m"], "structural.json"))
    out.append(("fuel", bom["fuel"], X["fuel"], P["fuel_tank_y_m"], fm["fuel"]["z_m"], "structural.json"))
    out.append(("winch", bom["winch"], X["winch"], 0.0, fm["winch"]["z_m"], "structural.json"))
    out.append(("winch cradle", bom["winch_cradle"], X["winch_cradle"], 0.0, fm["winch_cradle"]["z_m"], "structural.json"))
    out.append(("mud kit", bom["mud_kit"], X["mud_kit"], 0.0, 0.60, "ASSUMED (track guards over the top run z 0.65, belly smoothing z 0.50)"))
    out.append(("capsule armour", bom["capsule_armour"], X["capsule_armour"], 0.0, cap["z_armour"], "plate areas: floor, roof, walls (incl. liner)"))
    out.append(("capsule stiffeners", bom["stiffeners"], X["stiffeners"], 0.0, cap["z_stiff"], "side/front at wall mid-height, roof above the roof"))
    out.append(("capsule fit-out", bom["fitout"], X["fitout"], 0.0, cap["z_cell_floor"] + P["cap_hgt"] / 2, "ASSUMED at cell mid-height"))
    out.append(("cooling kit", bom["cooling_kit"], X["cooling_kit"], fm["cooling_kit"]["y_m"], fm["cooling_kit"]["z_m"], "structural.json"))
    out.append(("cage + net", bom["cage"], X["cage"], 0.0, cage_z(S), "cage panel areas (roof at the top, sides/ends at mid-height)"))
    out.append(("cage gate", bom["cage_gate"], X["cage_gate"], 0.0, 0.78 + (2.262 - 0.78) / 2, "CAD gate z 0.78..2.262, mid"))
    if bom["bay_hood"]:
        out.append(("bay hood", bom["bay_hood"], X["bay_hood"], 0.0, S["bay_hood"]["cg_xz_m"][1], "FINAL PASS: spec.json bay_hood cg (panel areas, gate rail)"))
    out.append(("front net cover", bom["front_net_cover"], X["front_net_cover"], 0.0, fm["net_cover"]["z_m"], "structural.json"))
    zg = (fm["deck"]["mass_kg"] * fm["deck"]["z_m"] + fm["guard"]["mass_kg"] * fm["guard"]["z_m"]) / (fm["deck"]["mass_kg"] + fm["guard"]["mass_kg"])
    out.append(("front-module guard + deck", bom["front_module_guard"], X["front_module_guard"], 0.0, zg, "structural.json (deck + guard)"))
    out.append(("electronics", bom["electronics"], X["electronics"], 0.0, 0.90, "ASSUMED: fibre spool on the rear bay lid (CAD lid z 0.75, spool 300 mm)"))
    out.append(("threat warning", bom["threat_warning"], X["threat_warning"], 0.0, P["cage_oah_max_m"], "ASSUMED on the cage roof frame"))
    z_roof = P["ground_clearance_m"] + P["floor_pan_m"] + cap["H_ext"]
    stub_top = z_roof + 0.5
    m_stub = P["m_mast_stub_kg"]; m_kit = P["m_mast_kit"]
    if mast == "stowed":
        z_mast = (m_stub * (z_roof + 0.25) + m_kit * (stub_top + 0.06 + 0.05)) / (m_stub + m_kit)
        bm = "stub at its mid; kit stowed horizontal on the tilt base (CAD TILT_H 60 mm + tube radius), ASSUMED"
    else:
        sensor = stub_top + 4.0
        m_tube = m_kit - 5.0 - 1.5 - 1.5
        z_mast = (m_stub * (z_roof + 0.25) + m_tube * (stub_top + sensor) / 2 + 5.0 * (stub_top + 0.03) + 1.5 * sensor + 1.5 * (stub_top + sensor) / 2) / (m_stub + m_kit)
        bm = "deployed: tubes and cabling at the mid of stub top .. sensor (%.3f m), tilt base at the stub top, gimbal at the sensor" % sensor
    out.append(("mast kit + stub (%s)" % mast, bom["mast_kit"], X["mast_kit"], 0.150, z_mast, bm))
    zf = cap["z_cell_floor"]
    zl, zu = zf + P["litter_lower_bed_m"] + 0.12, zf + P["litter_lower_bed_m"] + P["litter_pitch_m"] + 0.12
    m_c = P["casualty_mass_kg"]
    zpay = (m_c * zl + m_c * zu + P["kit_mass_kg"] * (zf + 0.20)) / bom["payload"]
    out.append(("payload", bom["payload"], X["payload"], 0.0, zpay, "casualty CG 0.12 m above each litter bed (ASSUMED), kit 0.20 m above the cell floor (ASSUMED)"))
    m0 = sum(i[1] for i in out); z0 = sum(i[1] * i[4] for i in out) / m0; y0 = sum(i[1] * i[3] for i in out) / m0
    x0 = sum(i[1] * i[2] for i in out) / m0
    out.append(("margin", bom["margin"], X["margin"], y0, z0, "x as calc.py (cg_x_m margin), y and z at the CG of the other lines"))
    return out


def Zp(P):
    return P["ground_clearance_m"] + P["floor_pan_m"]


def stability(S, its, label):
    P = S["params"]
    m = sum(i[1] for i in its)
    h = sum(i[1] * i[4] for i in its) / m
    y = sum(i[1] * i[3] for i in its) / m
    x = sum(i[1] * i[2] for i in its) / m
    C, Wt, L = P["track_centres_m"], P["track_width_m"], P["track_contact_len_m"]
    k_w = P["susp_wheel_rate_n_per_mm"] * 1000; n = P["road_wheels_per_side"]
    W = m * 9.81
    K_roll = 2 * n * k_w * (C / 2) ** 2                     # N m / rad, wheel rates at +-C/2
    xs = S["mass_distribution"]["wheel_stations_m"]
    K_pitch = 2 * k_w * sum(xx * xx for xx in xs)

    def tip(d, Kc, hcg):
        """tan of the tipping slope with suspension compliance: W cos(phi) (d - hcg theta) = W sin(phi) hcg,
        theta = W hcg sin(phi) / (K - W hcg) (body roll/pitch on the springs, small angle)."""
        lo, hi = 0.0, math.radians(80)
        for _ in range(80):
            ph = (lo + hi) / 2
            th = W * hcg * math.sin(ph) / max(Kc - W * hcg, 1e-9)
            if math.cos(ph) * (d - hcg * th) - math.sin(ph) * hcg > 0:
                lo = ph
            else:
                hi = ph
        return math.tan(lo), math.degrees(lo)
    d_c = C / 2 - abs(y)                                    # tipping edge at the track centreline (conservative), downhill side
    d_o = C / 2 + Wt / 2 - abs(y)                           # outer track edge (rigid ground; mast.py lever)
    tr_c, ar_c = tip(d_c, K_roll, h)
    tr_o, ar_o = tip(d_o, K_roll, h)
    tg_up, ag_up = tip(L / 2 + x, K_pitch, h)               # climbing nose up, tipping backwards about the rear contact end
    tg_dn, ag_dn = tip(L / 2 - x, K_pitch, h)               # descending nose down, tipping forwards about the front contact end
    return dict(label=label, mass_kg=round(m, 1), cg_x_m=round(x, 4), cg_y_m=round(y, 4), cg_h_m=round(h, 4),
                ssf_track_centres=round((C / 2) / h, 3), ssf_outer_edge=round((C / 2 + Wt / 2) / h, 3),
                ssf_basis="SSF = (C/2) / h with C = track centres (tipping on the track centreline, conservative); outer-edge value for "
                          "rigid ground",
                rigid_rollover_deg_centreline=round(math.degrees(math.atan(d_c / h)), 2),
                rollover_tan_centreline=round(tr_c, 3), rollover_deg_centreline=round(ar_c, 2),
                rollover_tan_outer_edge=round(tr_o, 3), rollover_deg_outer_edge=round(ar_o, 2),
                roll_stiffness_knm_per_rad=round(K_roll / 1000, 1), pitch_stiffness_knm_per_rad=round(K_pitch / 1000, 1),
                compliance_basis="body roll / pitch on the wheel springs (published wheel rate), small-angle, rigid tracks; lateral CG "
                                 "offset taken on the downhill side",
                side_slope_req=REQ["side_slope"], side_slope_req_deg=round(math.degrees(math.atan(REQ["side_slope"])), 2),
                side_slope_margin_centreline=round(tr_c / REQ["side_slope"] - 1, 3),
                grade_req=REQ["grade"], grade_req_deg=round(math.degrees(math.atan(REQ["grade"])), 2),
                grade_tipping_tan_climbing=round(tg_up, 3), grade_tipping_deg_climbing=round(ag_up, 2),
                grade_tipping_tan_descending=round(tg_dn, 3), grade_tipping_deg_descending=round(ag_dn, 2),
                grade_margin=round(min(tg_up, tg_dn) / REQ["grade"] - 1, 3),
                side_slope_ok=bool(tr_c >= REQ["side_slope"]), grade_ok=bool(min(tg_up, tg_dn) >= REQ["grade"]),
                source=REQ["source"])


_th_r_ = N_["_theta"](_L, z_p, z_ride)
_u_ = (-math.cos(_th_r_), -math.sin(_th_r_)); _n_ = (-math.sin(_th_r_), math.cos(_th_r_))
_Mr = (GEO["a"] * _u_[0] + GEO["e"] * _n_[0], GEO["a"] * _u_[1] + GEO["e"] * _n_[1])
_zM, _zU = z_p + _Mr[1], z_p + GEO["U"][1]
_parts_z = [(MS["arm"], z_p - _L / 2 * math.sin(_th_r_)), (MS["arm_fittings"], z_ride),
            (MS["lug"], z_p + GEO["a"] * _u_[1] + (GEO["e"] + 0.0508) / 2 * _n_[1]), (MS["saddle"], z_p + GEO["a"] * _u_[1] + 0.055 * _n_[1]),
            (MS["spring"] + MS["damper"], (_zM + _zU) / 2), (MS["pins"] + MS["spherical_bearings"], (_zM + _zU) / 2), (MS["pivot"], z_p),
            (UB["clevis"]["mass_kg"] + UB["outrigger"]["mass_kg"], z_p + UB["outrigger"]["axis_rel_pivot_m"][1]),
            (UB["post"]["mass_kg"], (N_["z_beam_bot"] + _hb / 1000 + z_p + UB["post"]["z_top_rel_pivot_m"]) / 2)]
susp_z = dict(station=sum(a_ * b_ for a_, b_ in _parts_z) / sum(a_ for a_, _ in _parts_z), coilover=(_zM + _zU) / 2,
              beam=N_["z_beam_bot"] + _hb / 2000 + 0.01)
_ch_lines = [(l_["item"], l_["mass_kg"]) for l_ in S["chassis"]["lines"]]
_stab = {}
for _mast in ("stowed", "deployed"):
    _its = items(S, out, chassis_lines=_ch_lines, mast=_mast, susp_z=susp_z)
    _r = stability(S, _its, "mast " + _mast)
    _stab[_mast] = dict(_r, items=[dict(item=i_[0], mass_kg=round(i_[1], 2), x_m=round(i_[2], 4), y_m=round(i_[3], 4), z_m=round(i_[4], 4),
                                        basis=i_[5]) for i_ in _its])
    assert abs(_r["mass_kg"] - S["mass"]["m_gross_exact_kg"]) < 0.5, "stability items do not close on the gross"
_chz = [i_ for i_ in _stab["stowed"]["items"] if i_["item"].startswith("chassis")]
out["stability"] = dict(
    stowed=_stab["stowed"], deployed=_stab["deployed"], susp_z_m={k_: round(v_, 4) for k_, v_ in susp_z.items()},
    chassis_cg_z_m=round(sum(i_["mass_kg"] * i_["z_m"] for i_ in _chz) / sum(i_["mass_kg"] for i_ in _chz), 4),
    cg_h_m=_stab["stowed"]["cg_h_m"], cg_h_deployed_m=_stab["deployed"]["cg_h_m"],
    side_slope_ok=bool(_stab["stowed"]["side_slope_ok"] and _stab["deployed"]["side_slope_ok"]),
    grade_ok=bool(_stab["stowed"]["grade_ok"] and _stab["deployed"]["grade_ok"]),
    requirement=REQ, basis="items: every BOM line at its x (calc.py cg_x_m) and an itemised z (basis per item); tipping with the body roll / "
                           "pitch on the published wheel rate (small angle, rigid tracks); side slope about the downhill track centreline "
                           "(conservative), grade about the contact ends",
    not_covered="dynamic rollover, soft-soil sinkage, payload shift, track-edge compliance; item z positions partly ASSUMED (per item)")

json.dump(out, open(os.path.join(HERE, "structural.json"), "w"), indent=2)
if __name__ == "__main__":
    print(json.dumps(out, indent=1))
