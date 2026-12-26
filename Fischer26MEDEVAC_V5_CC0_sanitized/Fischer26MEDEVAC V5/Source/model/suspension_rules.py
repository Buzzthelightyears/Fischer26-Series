#!/usr/bin/env python3
"""
Fischer26MEDEVAC V5 casevac UGV
RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
INVENTOR AND DESIGNER: Jan Fischer.
All rights in this document, in the vehicle design it describes and in the software of this package belong to
Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

suspension_rules.py - RE-BASELINE: the coil-over suspension rule set (owner decision 1, design "B" family: trailing arm + coil-over
from a lug on the arm to an upper bracket on the frame beam, per road-wheel station). Not run on its own: structural.py executes this
text in a namespace holding P (spec params), S (spec.json), sp (spec suspension), MD (spec mass_distribution), VR (spec 265 kg
variant) and A, then sizes and checks the published station with it.

Provenance (stated, not hidden): the text below is the suspension study rule set used in the V5 COIL-OVER B pass, concatenated
unchanged from three scratch files: (1) the bell-crank study rules (SU dict, loads, travel, band polygon, part sizing, clearance
helpers; the bell-crank search functions are carried but not used), (2) the option-1 coil-over layer (lc_*), (3) the additions
(saddle / doubler under the lug, real upper bracket with 3D actions, SKF GE..ES spherical eye bearings, internal MCU jounce
bumper, buckling at 3 g). Edits for the RE-BASELINE, and only these:
  - station lateral frame: track-local y from the band inner edge with the frame beam at y 10..90, arm plane at y 170, coil-over
    plane y 105..240 and the road wheel at y 270 .. 270 + wheel_w_mm (params; the wheel is 150 x w / 0.43 wide). SU["band_w_mm"]
    is the station-frame width up to the wheel's outer edge + 10 mm; the real band (params.track_width_m) extends further outboard.
    The side-view rules (35 mm to the band, 15 mm between moving parts unless >= 15 mm apart laterally) are unchanged.
  - wheel width from params.wheel_w_mm (was 150 mm fixed).
  - sprocket raise: the wheel-clearance raise (smallest 10 mm step with the wheel top >= 35 mm under the top run at the bump stop)
    is now a lower bound; the published raise is the smallest step at which the station also meets every station clearance
    (structural.py asserts both).
CAD FINDINGS CLOSED edits (owner decisions 1 to 9; each marked "CAD FINDINGS CLOSED" at the place):
  - front idler at idler_x_abs_m (idler_dx_m ahead of the sprocket mirror; band, ramp and boss / stub caps use it at the front).
  - fixed-to-fixed rule clear_fix_m 10 mm (ASSUMED assembly / weld-access rule) between non-joined fixed parts (fixed_fixed,
    clear_real), with the frame shapes (_frame_shapes) and the joined pairs (_FIXJOIN).
  - saddle, coil-over eyes, collars and seats in the clearance shapes (moving set); eye gaps eye_gap_mm 5 mm with the stated
    tolerances (eye_gap_tol_mm); pins checked at the bearing bore (pin_utils, pin_ok); clevis widths / pin lengths from the gaps.
  - upper bracket: the real axis-aligned SHS outrigger clears the upper eye by 15 mm (s grown until it does).
  - masses = the drawn geometry (arm_mass_drawn, lug_mass_drawn, clevis_plate_area_drawn, clevis web, extension outline with the
    step under a pivot, ext_outline); plate catalogue + 16 / 18 mm.
  - 3 g fixed parts to the band reported (fixed_band_3g, information).
  - static-load rule: spring wheel force at the peak static position within static_force_tol (2 %) of the static load (was a
    proofs.py claim only).
Utilisation limit 0.8 (x fy / 1.5 for members), EN 13906-1 54SiCr6 spring with tau_k <= 0.95 x 0.65 Rm at the bump stop, Wahl,
tangent wheel rate 0.80..1.50 x over the travel, zero preload at full rebound, 0.15 m bump, 3 g into the bump stop, 35 mm to the
band (both wraps, top run), 15 mm between moving parts (incl. arm/axle at full rebound), station-1 ramp rule for the pivot height.
EN 1993-1-8 chapter 7 joint formulas in the additions are implemented as written there and must be checked against the standard
text (stated in structural.json suspension.not_covered).
"""

# ======== (1) study rules (bellcrank block) ========
# ---- V5 BELL-CRANK SUSPENSION (owner decision 1): trailing arm + pushrod + bell-crank + horizontal coil-over per road wheel ----
# Inside each bolt-on track module, per road-wheel station: a short trailing arm (wheel behind its pivot on the frame beam), a
# pushrod from a bracket on the arm top to the input lever of a bell-crank, the bell-crank (torque tube in two plain bearings on
# the frame beam, input lever in the arm plane, output lever over the beam), and a coil-over spring-damper lying horizontally
# (x direction) on top of the frame beam between the stations, from the output lever eye to an anchor bracket on the beam.
#
# Frames. Side view of one track: x forward from the capsule centre, z up from the ground at the ride position (mean static load,
# hull level). Station frame: origin at the arm pivot P. Arm unit vector u (P -> wheel), upward arm normal n. Track-local lateral
# y (mm) from the band's inner (hull-side) edge outwards. Every station is identical (one design, 10 off).
# Wheel travel (owner): total = static deflection of the peak wheel + 0.15 m bump (baseline and 265 kg variant, the larger sets
# the bump stop); zero spring preload at full rebound (free position z_free = z_ride - F_mean / k_w).
# Kinematics: A = a u + e n (pushrod lower joint), C fixed (bell-crank axis), B on the circle (C, r1) at distance p from A (two-
# circle intersection, branch of the design position), phi = angle of CB; output eye D = C + r2 (cos(phi + beta), sin(phi + beta));
# coil-over l = |E - D| with the anchor E fixed. Design position (baseline peak-wheel static): input lever perpendicular to the
# pushrod, output lever perpendicular to the coil-over, coil-over horizontal. MR = -dl/dz_wheel; spring rate k_s = k_w / MR^2 at
# the design position.
SU = dict(
    bump_m=0.15, angle_max_deg=35.0, raise_step_m=0.010, raise_from_m=0.060,
    clear_band_m=0.035,            # owner: >= 35 mm to the band along its whole path (incl. the sprocket/idler wraps) and the top run
    clear_move_m=0.015,            # owner: >= 15 mm between moving parts (and moving to fixed) over the full travel
    joint_axial_gap_mm=5.0,        # parts sharing one pin or bearing axis: axial float >= 5 mm (V5 clevis rule), no side-view check
    tau_design_frac=0.95, rate_band=(0.80, 1.5), bush_util_max=0.75, util_max=0.8, gamma_allow=1.5,
    rate_samples=24,
    # geometry catalogues (search)
    arm_L_cat_m=[round(0.31 + 0.01 * i, 2) for i in range(10)],
    push_f_cat=[round(0.30 + 0.10 * i, 2) for i in range(7)],          # pushrod joint a = f L along the arm
    push_e_cat_m=[0.080, 0.090, 0.100, 0.120],                         # pushrod joint above the arm axis (normal)
    push_psi_cat_deg=[-30.0, -20.0, -10.0, 0.0, 10.0, 20.0, 30.0],     # pushrod angle from the arm normal at the design position
    push_p_cat_m=[round(0.06 + 0.02 * i, 2) for i in range(8)],        # pushrod length (joint to joint)
    r1_cat_m=[round(0.06 + 0.02 * i, 2) for i in range(8)],            # input lever (C to B)
    gin_cat_deg=[-20.0, -10.0, 0.0, 10.0, 20.0],                       # input lever angle from perpendicular to the pushrod (design)
    thD_cat_deg=[round(50.0 + 5.0 * i, 1) for i in range(17)] + [round(-130.0 + 5.0 * i, 1) for i in range(17)],   # output lever angle
    r2_cat_m=[round(0.050 + 0.005 * i, 3) for i in range(12)],
    trans_angle_lim_deg=(40.0, 140.0),   # ASSUMED: pushrod-to-input-lever angle within 40..140 deg (no toggle) over the travel
    coil_angle_max_deg=10.0,             # ASSUMED reading of "horizontal": coil-over axis within 10 deg of x over the travel
    # lateral layout (track-local y, mm), ASSUMED
    band_w_mm=None, edge_mm=10.0, beam_b_mm=80.0, y_coil_mm=50.0, y_arm_mm=170.0, arm_od_max_mm=101.6, wheel_w_mm=P['wheel_w_mm'], y_wheel0_mm=270.0,
    wheel_gap_mm=30.0,
    # bell-crank cradle (ASSUMED layout): base plate welded to the beam outboard web at beam-top level (y 90 ->), inner cheek just
    # outboard of the coil-over envelope (y 120), outer cheek outboard of the arm plane (y 236); the torque tube runs in a plain
    # bearing in each cheek; output lever overhangs inboard of the inner cheek, input lever between the cheeks
    cheek_in_y0_mm=120.0, cheek_out_y0_mm=236.0, base_y0_mm=90.0,
    in_plate_y0_mm=10.0, mid_plate_y0_mm=90.0, bc_support="plates",
    # frame beam (S355 RHS b x h x t, b = 80): depth catalogue; bottom = band at the bump stop + 35 mm (5 mm steps)
    beam_h_cat_mm=[120.0, 140.0, 160.0], beam_t_mm=5.0,
    pivot_edge_m=0.040, pivot_z_step_m=0.005, clevis_plate_mm=(80.0, 80.0), clevis_t_mm=10.0, clevis_gap_mm=5.0,
    # coil-over (ASSUMED off-the-shelf class, motorcycle / ATV): stroke <= 150 mm, eye-to-eye <= 500 mm, dead length 80 mm,
    # seat allowance 2 x 35 mm, damper body OD 50 mm, 2.5 kg; eyes 30 mm wide, radius 20 mm
    static_force_tol=0.02,      # CAD FINDINGS CLOSED: |spring wheel force at the peak static position / static load - 1| (proofs.py claim)
    stroke_max_m=0.150, l_ext_max_m=0.500, dead_len_m=0.080, seat_allow_m=0.070, damper_body_od_mm=50.0, damper_kg=2.5,
    eye_w_mm=30.0, eye_r_m=0.020, seat_t_mm=6.0,
    # spring EN 13906-1, 54SiCr6
    spring_G_mpa=78500.0, spring_E_mpa=206000.0, spring_rho=7850.0, spring_Rm_mpa=1700.0, tau_allow_frac_Rm=0.65,
    w_min=4.0, w_max=12.0, d_cat_mm=[x / 2 for x in range(16, 61)], D_cat_mm=list(range(30, 201)),
    solid_margin=0.10, solid_extra_mm=2.0, Sa_dynamic_factor=1.5, buckling_nu=1.0, n_dead=2.0, spring_id_clear_mm=3.0,
    zeta=0.30, ref_damper_v_ms=0.5,
    # loads
    g_arm=3.0, coil_dyn=1.5,       # 3 g on the peak wheel (input side); 1.5 x bump-stop spring force on the coil-over path (V5 rule)
    # materials
    s355_fy=355.0, s355_fu=470.0, pin_fup=900.0, pin_fyp=650.0, cr42_fy=650.0, gamma_M0=1.0, gamma_M2=1.25,
    E_mpa=210000.0, rho=7850.0,
    weld_beta_w=0.9, weld_throats_mm=[3.0, 4.0, 5.0, 6.0, 8.0, 10.0],
    # catalogues
    arm_chs_od_mm=[48.3, 60.3, 76.1, 88.9, 101.6], arm_chs_t_mm=[3.0, 3.2, 3.6, 4.0, 5.0, 6.3, 8.0, 10.0], arm_class3_dt_eps2=90.0,
    tt_chs_od_mm=[42.4, 48.3, 60.3, 76.1], tt_chs_t_mm=[4.0, 5.0, 6.3, 8.0, 10.0],          # bell-crank torque tube, 42CrMo4 QT
    pr_chs_od_mm=[25.0, 30.0, 33.7, 38.0, 42.4, 48.3], pr_chs_t_mm=[2.0, 2.6, 3.2, 4.0, 5.0],  # pushrod, S355
    push_buckle_sf=3.0,
    pin_d_cat_mm=[12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 25.0, 28.0, 30.0, 32.0, 35.0, 40.0],
    plate_t_cat_mm=[5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 16.0, 18.0, 20.0, 25.0],   # CAD FINDINGS CLOSED: + 16 / 18 mm (EN 10029 standard
                                                                                 # plates) - with the real pin lever a the 20 mm lug
                                                                                 # over-stresses the 17 mm eye pin
    plate_b_cat_mm=[30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 100.0, 120.0],
    bush_len_over_d_cat=[0.6, 0.8, 1.0, 1.2, 1.5], bush_wall_mm=2.5, boss_wall_mm=8.0, bush_p_allow_mpa=40.0,
    rod_end_w_mm=25.0, rod_end_kg=0.30,      # ASSUMED spherical rod end (bore = bolt d), bought-in, rated >= the 3 g pushrod force
    housing_wall_mm=8.0,                     # bearing housing ring welded into each bell-crank plate
    # wheel end (owner: spindle 45 mm 42CrMo4); hub and bearings ASSUMED
    spindle_d_mm=45.0, bearing_pair_kg=0.66, hub_kg=1.10, hub_sundries_kg=0.30, spindle_collar_kg=0.40,
    # bump stop: microcellular polyurethane (MCU) on the bell-crank output lever, ASSUMED material data
    axle_od_cat_mm=[50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0], axle_wall_cat_mm=[8.0, 10.0, 12.5, 16.0, 0.0],
    axle_beyond_mm=40.0, axle_boss_wall_mm=10.0, axle_T_factor=2.0,
    bs_eps_max=0.60, bs_sigma_max_mpa=2.5, bs_rho=500.0, bs_extra_wheel_m=0.015, bs_D_min_mm=30.0, bs_lug_kg=0.25,
)
SU["band_w_mm"] = SU["y_wheel0_mm"] + P["wheel_w_mm"] + SU["edge_mm"]   # RE-BASELINE: station frame (see header)
# CAD FINDINGS CLOSED (owner decisions 1-4, 6): rules and drawn-geometry constants added to the rule set
SU.update(
    clear_fix_m=0.010,             # ASSUMED assembly / weld-access rule: fixed parts that are not joined to each other >= 10 mm apart
    eye_gap_mm=SU["joint_axial_gap_mm"],   # eye-to-plate axial gap each side (lug plates, upper clevis plates): the 5 mm joint rule
    eye_gap_tol_mm=dict(plate_position_weld=2.0, eye_width_bought_in=0.5, axial_float_on_pin=0.5),   # worst-case stack (ASSUMED)
    collar_d_mm=26.0,              # coil-over eye-to-seat collar (CAD convention)
    arm_tube_start_m=0.090,        # arm tube starts 90 mm from the pivot (clearance shape and CAD), ends od/2 past the wheel centre
    arm_cap_t_mm=6.0,              # 2 tube end caps (inner diameter discs)
    lug_base_n_mm=30.0,            # drawn lug outline: trapezoid from n = 30 mm above the arm axis (cut by the saddle) to the eye
    clevis_web_t_mm=10.0,          # pivot clevis support web (beam outer web to the clevis plate, ahead of the pivot)
)
G_ = 9.81
rho_s = P["steel_density"]
k_w = P["susp_wheel_rate_n_per_mm"] * 1000.0
assert abs(sp["wheel_rate_n_per_mm"] - P["susp_wheel_rate_n_per_mm"]) < 1e-9
F_mean = MD["mean_wheel_load_n"]
F_pk_b, F_pk_v = MD["max_wheel_load_n"], VR["max_wheel_load_n"]
r_env = P["road_wheel_dia_m"] / 2
t_band = P["track_band_t_m"]
r_w = r_env - t_band
z_ride = r_env
z_free = z_ride - F_mean / k_w
trav_b, trav_v = F_pk_b / k_w + SU["bump_m"], F_pk_v / k_w + SU["bump_m"]
trav = max(trav_b, trav_v)
z_stat_b, z_stat_v = z_free + F_pk_b / k_w, z_free + F_pk_v / k_w
z_bump_b, z_stop = z_free + trav_b, z_free + trav
z_3g = z_stop + SU["bs_extra_wheel_m"]
top_inner = lambda rs: 2 * r_env + rs - t_band
_raise_req = next(round(SU["raise_from_m"] + i * SU["raise_step_m"], 3) for i in range(100)
                  if top_inner(SU["raise_from_m"] + i * SU["raise_step_m"]) >= z_stop + r_w + SU["clear_band_m"] - 1e-9)
assert P["sprocket_raise_m"] >= _raise_req - 1e-9, \
    "calc.py sprocket_raise_m %.3f is below the wheel-clearance raise %.3f m" % (P["sprocket_raise_m"], _raise_req)
z_top = top_inner(P["sprocket_raise_m"])
z_cage_bottom = P["ground_clearance_m"] + P["floor_pan_m"]
band_bump = z_stop - r_w
_ceil5 = lambda v: math.ceil(round(v * 200, 6)) / 200
z_beam_bot = _ceil5(band_bump + SU["clear_band_m"])
pitch_w = P["track_contact_len_m"] / (P["road_wheels_per_side"] - 1)
XS = list(MD["wheel_stations_m"])
x_sp = P["drive_sprocket_x_abs_m"]                  # rear sprocket centre |x|
x_idf = P.get("idler_x_abs_m", x_sp)                  # CAD FINDINGS CLOSED: front idler centre x (idler_dx_m ahead of the sprocket mirror)
x_id = x_sp                                           # legacy name (bell-crank study functions only)
z_id = r_env + P["sprocket_raise_m"]
F3 = SU["g_arm"] * max(F_pk_b, F_pk_v)
NZ = SU["rate_samples"]
ZS = [z_free + i * trav / NZ for i in range(NZ + 1)]
ZCHK = ZS[::2] + [z_stat_b, z_ride]
_fy, _fu = SU["s355_fy"], SU["s355_fu"]
_allow = SU["util_max"] * _fy / SU["gamma_allow"]
y_in_lev = SU["y_arm_mm"]
y_wheel = (SU["band_w_mm"] - SU["edge_mm"] - SU["wheel_w_mm"], SU["band_w_mm"] - SU["edge_mm"])
y_arm = (SU["y_arm_mm"] - SU["arm_od_max_mm"] / 2, SU["y_arm_mm"] + SU["arm_od_max_mm"] / 2)
assert y_wheel[0] - y_arm[1] >= SU["wheel_gap_mm"] - 1e-9, "lateral stack: arm plane to wheel < 30 mm"
od_coil_max = 2 * (y_arm[0] - SU["clear_move_m"] * 1000 - SU["y_coil_mm"])   # coil-over clears the arm plane laterally by 15 mm
id_coil_min = SU["damper_body_od_mm"] + 2 * SU["spring_id_clear_mm"]
e_y_wheel = (y_wheel[0] + y_wheel[1]) / 2 - SU["y_arm_mm"]                    # arm centre plane to wheel centre plane, mm
FWs = dict(limit_vm=_fu / (SU["weld_beta_w"] * SU["gamma_M2"]), limit_perp=0.9 * _fu / SU["gamma_M2"])


# ---------------- 2D geometry helpers (side view) ----------------
def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _pseg(p, a, b):
    ax, az = b[0] - a[0], b[1] - a[1]
    L2 = ax * ax + az * az
    t = 0.0 if L2 < 1e-18 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * az) / L2))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * az)


def _segx(p1, p2, q1, q2):
    d = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = d(q1, q2, p1), d(q1, q2, p2), d(p1, p2, q1), d(p1, p2, q2)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def _segseg(p1, p2, q1, q2):
    if _segx(p1, p2, q1, q2):
        return 0.0
    return min(_pseg(p1, q1, q2), _pseg(p2, q1, q2), _pseg(q1, p1, p2), _pseg(q2, p1, p2))


def _inpoly(p, poly):
    c = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[1] > p[1]) != (b[1] > p[1]):
            xi = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if p[0] < xi:
                c = not c
    return c


def _edges(sh):
    if sh["k"] == "cap":
        return [(sh["p"][0], sh["p"][1])]
    pts = sh["p"]
    return [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


def _dist(a, b):
    """Side-view clear distance between two shapes (capsule = segment + radius, or convex polygon); < 0 = overlap."""
    if a["k"] == "poly" and any(_inpoly(p, a["p"]) for p in (b["p"] if b["k"] == "poly" else b["p"])):
        return -1.0
    if b["k"] == "poly" and any(_inpoly(p, b["p"]) for p in (a["p"] if a["k"] == "poly" else a["p"])):
        return -1.0
    d = min(_segseg(e[0], e[1], f[0], f[1]) for e in _edges(a) for f in _edges(b))
    return d - a["r"] - b["r"]


def _cap(p0, p1, r, y0, y1, tag, mv):
    return dict(k="cap", p=(p0, p1), r=r, y=(y0, y1), tag=tag, mv=mv)


def _poly(pts, y0, y1, tag, mv):
    return dict(k="poly", p=list(pts), r=0.0, y=(y0, y1), tag=tag, mv=mv)


def _rect(p0, p1, r, y0, y1, tag, mv):
    """Cylinder (tube, spring) between p0 and p1 of radius r in side view: rectangle polygon."""
    L_ = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    nx, nz = -(p1[1] - p0[1]) / L_ * r, (p1[0] - p0[0]) / L_ * r
    return _poly([(p0[0] + nx, p0[1] + nz), (p1[0] + nx, p1[1] + nz), (p1[0] - nx, p1[1] - nz), (p0[0] - nx, p0[1] - nz)],
                 y0, y1, tag, mv)


def _shift(sh, dx):
    if sh["k"] == "cap":
        return dict(sh, p=tuple((q[0] + dx, q[1]) for q in sh["p"]))
    return dict(sh, p=[(q[0] + dx, q[1]) for q in sh["p"]])


def _lat_gap(a, b):
    return max(a["y"][0] - b["y"][1], b["y"][0] - a["y"][1])


# ---------------- band (track) inner boundary ----------------
def band_poly(wheels, n_arc=8):
    """Closed polygon of the band inner surface (absolute x, z): idler wrap (front), lower common tangents under the road wheels
    (front -> rear), sprocket wrap (rear), top run. wheels: list of 5 wheel centres front -> rear. All circles bare radius r_w."""
    circ = [(x_idf, z_id)] + list(wheels) + [(-x_sp, z_id)]
    tang = []
    for a, b in zip(circ[:-1], circ[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L_ = math.hypot(dx, dz)
        nd = (-dz / L_, dx / L_)          # normal on the lower side for travel towards -x
        if nd[1] > 0:
            nd = (-nd[0], -nd[1])
        tang.append(((a[0] + r_w * nd[0], a[1] + r_w * nd[1]), (b[0] + r_w * nd[0], b[1] + r_w * nd[1]), nd))
    pts = []
    # idler wrap: from the top tangent point (angle 90 deg) clockwise around the front to the first lower tangent normal
    a0 = math.pi / 2
    a1 = math.atan2(tang[0][2][1], tang[0][2][0])
    while a1 > a0:
        a1 -= 2 * math.pi
    for i in range(n_arc + 1):
        an = a0 + (a1 - a0) * i / n_arc
        pts.append((x_idf + r_w * math.cos(an), z_id + r_w * math.sin(an)))
    for j in range(len(tang)):
        pts.append(tang[j][0]); pts.append(tang[j][1])
        if j + 1 < len(tang):
            c = circ[j + 1]
            b0 = math.atan2(tang[j][2][1], tang[j][2][0]); b1 = math.atan2(tang[j + 1][2][1], tang[j + 1][2][0])
            if abs(b1 - b0) > 1e-6:
                for i in range(1, 3):
                    an = b0 + (b1 - b0) * i / 3
                    pts.append((c[0] + r_w * math.cos(an), c[1] + r_w * math.sin(an)))
    # sprocket wrap: from the last lower tangent normal clockwise around the rear to the top (90 deg)
    b0 = math.atan2(tang[-1][2][1], tang[-1][2][0])
    b1 = math.pi / 2
    while b1 > b0:
        b1 -= 2 * math.pi
    for i in range(1, n_arc + 1):
        an = b0 + (b1 - b0) * i / n_arc
        pts.append((-x_sp + r_w * math.cos(an), z_id + r_w * math.sin(an)))
    return pts


def band_clear(sh, poly):
    """Clear distance of a shape from the band inner surface (m); negative if outside the loop or overlapping."""
    pts = sh["p"]
    if not all(_inpoly(p, poly) for p in pts):
        return -1.0
    n = len(poly)
    return min(_segseg(e[0], e[1], poly[i], poly[(i + 1) % n]) for e in _edges(sh) for i in range(n)) - sh["r"]


# ---------------- pivot height and frame beam ----------------
def _theta(L, zp, zc):
    s_ = (zp - zc) / L
    return None if abs(s_) >= 1 else math.asin(s_)


def _wheel_x(L, zp, xp, zc):
    return xp - L * math.cos(_theta(L, zp, zc))


def _ramp_front(L, zp):
    """Band inner surface z(x) on the front ramp: lower common tangent from wheel 1 at the bump stop to the idler."""
    xp1 = XS[0] + L * math.cos(_theta(L, zp, z_ride))
    c1x = _wheel_x(L, zp, xp1, z_stop)
    sl = (z_id - z_stop) / (x_idf - c1x)
    off = r_w * math.sqrt(1 + sl * sl)
    return (lambda x: z_stop + sl * (x - c1x) - off), xp1, c1x


def pivot_z(L):
    """Common pivot height: lowest 5 mm step >= beam underside + pivot edge such that the station 1 clevis plate (pivot x +- 40 mm,
    bottom = pivot - edge) is >= 35 mm above the band on the front ramp at the bump stop; None if the arm angle exceeds 35 deg."""
    zp = round(z_beam_bot + SU["pivot_edge_m"], 4)
    for _ in range(40):
        ths = [_theta(L, zp, z) for z in (z_free, z_stop)]
        if None in ths or _theta(L, zp, z_3g) is None or max(abs(math.degrees(t)) for t in ths) > SU["angle_max_deg"] + 1e-9:
            return None
        ramp, xp1, _ = _ramp_front(L, zp)
        if zp - SU["pivot_edge_m"] >= ramp(xp1 + SU["clevis_plate_mm"][0] / 2000) + SU["clear_band_m"] - 1e-9:
            return zp
        zp = round(zp + SU["pivot_z_step_m"], 4)
    return None


# ---------------- kinematics ----------------
def _circ2(A_, C_, p, r1, sg):
    dx, dz = C_[0] - A_[0], C_[1] - A_[1]
    d = math.hypot(dx, dz)
    if d > p + r1 - 1e-12 or d < abs(p - r1) + 1e-12:
        return None
    a_ = (p * p - r1 * r1 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, p * p - a_ * a_))
    ux, uz = dx / d, dz / d
    return (A_[0] + a_ * ux - sg * h * uz, A_[1] + a_ * uz + sg * h * ux)


def _armpts(g, zc):
    """(theta, u, n, A, W) rel. pivot at wheel height zc."""
    th = _theta(g["L"], g["zp"], zc)
    if th is None:
        return None
    c, s_ = math.cos(th), math.sin(th)
    u, n = (-c, -s_), (-s_, c)
    A_ = (g["a"] * u[0] + g["e"] * n[0], g["a"] * u[1] + g["e"] * n[1])
    return th, u, n, A_, (g["L"] * u[0], g["L"] * u[1])


def _state(g, zc):
    """Full linkage state at wheel height zc (rel. pivot): dict or None."""
    ap = _armpts(g, zc)
    if ap is None:
        return None
    th, u, n, A_, W_ = ap
    B_ = _circ2(A_, g["C"], g["p"], g["r1"], g["br"])
    if B_ is None:
        return None
    ph = math.atan2(B_[1] - g["C"][1], B_[0] - g["C"][0])
    D_ = (g["C"][0] + g["r2"] * math.cos(ph + g["beta"]), g["C"][1] + g["r2"] * math.sin(ph + g["beta"]))
    return dict(z=zc, th=th, u=u, n=n, A=A_, W=W_, B=B_, ph=ph, D=D_)


def _clen(g, zc):
    st = _state(g, zc)
    return None if st is None else math.hypot(g["E"][0] - st["D"][0], g["E"][1] - st["D"][1])


def _mr(g, zc, h=1e-5):
    a_, b_ = _clen(g, zc - h), _clen(g, zc + h)
    return None if a_ is None or b_ is None else (a_ - b_) / (2 * h)


def _forces(g, st, Fw):
    """Statics at one state for a vertical wheel force Fw: pushrod force (compression > 0), input moment on the bell-crank,
    coil-over force, pivot reaction vector."""
    A_, B_, W_, D_, C_ = st["A"], st["B"], st["W"], st["D"], g["C"]
    v = ((A_[0] - B_[0]) / g["p"], (A_[1] - B_[1]) / g["p"])          # pushrod force direction on the arm (compression)
    m_w = W_[0] * Fw                                                    # moment of the wheel force about P (z-up, x-fwd: r x F)
    m_v = _cross(A_, v)
    if abs(m_v) < 1e-9:
        return None
    Fpr = -m_w / m_v
    fb = (-v[0] * Fpr, -v[1] * Fpr)                                     # pushrod force on the bell-crank at B
    M_in = _cross((B_[0] - C_[0], B_[1] - C_[1]), fb)
    lco = math.hypot(D_[0] - g["E"][0], D_[1] - g["E"][1])
    wco = ((D_[0] - g["E"][0]) / lco, (D_[1] - g["E"][1]) / lco)        # coil-over (compression) force direction on D
    m_c = _cross((D_[0] - C_[0], D_[1] - C_[1]), wco)
    Fco = -M_in / m_c if abs(m_c) > 1e-12 else None
    Rp = (-(Fw * 0.0 + v[0] * Fpr), -(Fw + v[1] * Fpr))                 # reaction at the arm pivot
    arm_c = abs(_cross((B_[0] - C_[0], B_[1] - C_[1]), (-v[0], -v[1])))
    return dict(Fpr=Fpr, M_in=M_in, Fco=Fco, Rp=Rp, arm_in=arm_c, arm_out=abs(m_c))


def build_geom(L, zp, f, e, psi_deg, p, r1, side, r2, updn, l0):
    """Bell-crank linkage from the design parameters (design position = baseline peak-wheel static, input lever perpendicular
    to the pushrod, output lever perpendicular to the horizontal coil-over). Returns g or None."""
    g = dict(L=L, zp=zp, f=f, e=e, psi=psi_deg, p=p, r1=r1, side=side, r2=r2, updn=updn, a=f * L)
    ap = _armpts(g, z_stat_b)
    if ap is None:
        return None
    th, u, n, A0, W0 = ap
    ps = math.radians(psi_deg)
    v = (n[0] * math.cos(ps) + n[1] * math.sin(ps), -n[0] * math.sin(ps) + n[1] * math.cos(ps))   # pushrod A -> B
    B0 = (A0[0] + p * v[0], A0[1] + p * v[1])
    w = (v[1], -v[0])
    C_ = (B0[0] + side * r1 * w[0], B0[1] + side * r1 * w[1])
    g["C"] = C_
    br = None
    for sg in (1, -1):
        Bt = _circ2(A0, C_, p, r1, sg)
        if Bt is not None and math.hypot(Bt[0] - B0[0], Bt[1] - B0[1]) < 1e-7:
            br = sg
    if br is None:
        return None
    g["br"] = br
    phB0 = math.atan2(B0[1] - C_[1], B0[0] - C_[0])
    g["beta"] = updn * math.pi / 2 - phB0
    s1 = _state(dict(g, r2=r2, E=(0, 0)), z_stat_b + 1e-4)
    s0 = _state(dict(g, r2=r2, E=(0, 0)), z_stat_b - 1e-4)
    if s0 is None or s1 is None:
        return None
    dph = s1["ph"] - s0["ph"]
    dirE = 1 if -updn * dph > 0 else -1
    D0 = (C_[0], C_[1] + updn * r2)
    g["D0"], g["dir"] = D0, dirE
    g["E"] = (D0[0] + dirE * l0, D0[1])
    return g


def set_lreb(g, l_reb):
    """Place the anchor E (horizontal from D0, on the side D moves to on bump) so that the coil-over length at full rebound is
    l_reb (zero preload at free length + seat allowance)."""
    st = _state(g, z_free)
    dz = g["D0"][1] - st["D"][1]
    if abs(dz) >= l_reb:
        return False
    g["E"] = (st["D"][0] + g["dir"] * math.sqrt(l_reb * l_reb - dz * dz), g["D0"][1])
    return True


def kin_eval(g):
    """Travel samples, motion ratio, rate band, angle limits; None if any kinematic rule fails."""
    sts = []
    for zc in ZS + [z_3g]:
        st = _state(g, zc)
        if st is None:
            return None
        sts.append(st)
    lim = SU["trans_angle_lim_deg"]
    tB = []
    for st in sts:
        v1 = (st["A"][0] - st["B"][0], st["A"][1] - st["B"][1]); v2 = (g["C"][0] - st["B"][0], g["C"][1] - st["B"][1])
        cs = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
        tB.append(math.degrees(math.acos(max(-1.0, min(1.0, cs)))))
    if min(tB) < lim[0] or max(tB) > lim[1]:
        return None
    ca = [math.degrees(math.atan2(abs(st["D"][1] - g["E"][1]), abs(st["D"][0] - g["E"][0]))) for st in sts]
    if max(ca) > SU["coil_angle_max_deg"] + 1e-9:
        return None
    ls = [math.hypot(g["E"][0] - st["D"][0], g["E"][1] - st["D"][1]) for st in sts]
    l_reb, l_stop, l_3g = ls[0], ls[NZ], ls[-1]
    ds = l_reb - l_stop
    if not (0 < ds <= SU["stroke_max_m"] + 1e-12) or l_3g >= l_stop:
        return None
    mrs = [_mr(g, zc) for zc in ZS]
    if None in mrs or min(mrs) <= 0:
        return None
    MR = _mr(g, z_stat_b)
    ks = k_w / MR ** 2
    fw = lambda zc: ks * (l_reb - _clen(g, zc)) * _mr(g, zc)
    kt = [(fw(zc + 1e-4) - fw(zc - 1e-4)) / 2e-4 / k_w for zc in ZS[1:-1]] + \
         [(fw(z_free + 2e-4) - fw(z_free)) / 2e-4 / k_w, (fw(z_stop) - fw(z_stop - 2e-4)) / 2e-4 / k_w]
    if min(kt) < SU["rate_band"][0] - 1e-9 or max(kt) > SU["rate_band"][1] + 1e-9:
        return None
    angs = [math.degrees(st["th"]) for st in sts[:NZ + 1]]
    phs = [st["ph"] for st in sts]
    dph = [(phs[i] - phs[0] + math.pi) % (2 * math.pi) - math.pi for i in range(len(phs))]
    return dict(sts=sts, l_reb=l_reb, l_stop=l_stop, l_3g=l_3g, ds=ds, ds_b=l_reb - _clen(g, z_bump_b), MR=MR, ks=ks,
                mr_range=(min(mrs), max(mrs)), rate=(min(kt), max(kt)), tB=(min(tB), max(tB)), coil_ang=max(ca),
                ang=(angs[0], angs[-1]), dphi_deg=math.degrees(dph[NZ]))


# ---------------- spring (EN 13906-1, 54SiCr6) ----------------
_Gs, _Es = SU["spring_G_mpa"], SU["spring_E_mpa"]
tau_rule_sp = SU["tau_allow_frac_Rm"] * SU["spring_Rm_mpa"]           # owner rule 0.65 Rm = 1105 MPa
tau_lim_sp = SU["tau_design_frac"] * tau_rule_sp                       # V5 MARGINS design limit 1049.75 MPa
wahl = lambda w: (w + 0.5) / (w - 0.75)


def spring_check(d, D, k_s, F_max, ds_mm):
    """EN 13906-1 checks; spring free length = minimum (length at the bump stop = max(1.10 L_c, L_c + S_a) + 2 mm). None if any fails."""
    w = D / d
    if w < SU["w_min"] or w > SU["w_max"] or D + d > od_coil_max + 1e-9 or D - d < id_coil_min - 1e-9:
        return None
    tau_k = wahl(w) * 8 * F_max * D / (math.pi * d ** 3)
    if tau_k > tau_lim_sp:
        return None
    n = round(_Gs * d ** 4 / (8 * D ** 3 * k_s), 2)
    if n < 2.0:
        return None
    nt = n + SU["n_dead"]
    Lc = nt * d
    Sa = SU["Sa_dynamic_factor"] * n * (0.0015 * D * D / d + 0.1 * d)
    L_bump = max((1 + SU["solid_margin"]) * Lc, Lc + Sa) + SU["solid_extra_mm"]
    L0 = L_bump + ds_mm
    rg = _Gs / _Es
    arg = 1 - (1 - rg) / (0.5 + rg) * (math.pi * D / (SU["buckling_nu"] * L0)) ** 2
    s_K = None if arg < 0 else L0 * 0.5 / (1 - rg) * (1 - math.sqrt(arg))
    if s_K is not None and s_K < ds_mm:
        return None
    m = SU["spring_rho"] * math.pi * d * d / 4 * math.pi * D * nt * 1e-9
    return dict(d_mm=d, D_mm=float(D), w=w, k_wahl=wahl(w), tau_k_mpa=tau_k, n=n, n_t=nt, L_c_mm=Lc, S_a_mm=Sa,
                L_bump_min_mm=L_bump, L0_mm=L0, s_K_mm=s_K, buckling_resistant=s_K is None, mass_kg=m,
                rate_n_per_mm=_Gs * d ** 4 / (8 * D ** 3 * n))


def springs_for(k_s_nmm, ds_m):
    F_max = k_s_nmm * ds_m * 1000
    out_ = []
    for d in SU["d_cat_mm"]:
        for D in SU["D_cat_mm"]:
            if D + d > od_coil_max + 1e-9 or D - d < id_coil_min - 1e-9:
                continue
            r = spring_check(d, D, k_s_nmm, F_max, ds_m * 1000)
            if r is not None:
                out_.append(r)
    out_.sort(key=lambda r: (r["mass_kg"], r["L0_mm"], r["d_mm"], r["D_mm"]))
    return out_


# ---------------- part sizing ----------------
def _chs(od, t):
    A_ = math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2)
    I_ = math.pi / 64 * (od ** 4 - (od - 2 * t) ** 4)
    return A_, I_, I_ / (od / 2)


def weld_u(sig_w, tau_par):
    sp_ = tp_ = abs(sig_w) / math.sqrt(2)
    return max(math.sqrt(sp_ ** 2 + 3 * (tp_ ** 2 + tau_par ** 2)) / FWs["limit_vm"], sp_ / FWs["limit_perp"])


def pin_utils(F, b_in, t_out, gap, d):
    """EN 1993-1-8 Table 3.10 pin checks at a given pin d (same formulas as pin_dshear): a = outer plate thickness, c = gap."""
    Fv = 0.6 * math.pi / 4 * d * d * SU["pin_fup"] / SU["gamma_M2"]
    M = F * (b_in + 4 * gap + 2 * t_out) / 8
    Mrd = 1.5 * math.pi * d ** 3 / 32 * SU["pin_fyp"] / SU["gamma_M0"]
    return dict(shear=F / 2 / Fv, bending=M / Mrd, combined=math.hypot(M / Mrd, F / 2 / Fv),
                bearing_plates=(F / 2) / (1.5 * t_out * d * _fy / SU["gamma_M0"]),
                bearing_inner=F / (1.5 * b_in * d * _fy / SU["gamma_M0"]), M_ed_nmm=M, a_mm=t_out, c_mm=gap, d_mm=d)


def poly_area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


def clip_convex(subj, clip):
    """Sutherland-Hodgman: polygon subj clipped by the convex polygon clip (both counter-clockwise or both clockwise)."""
    def inside(p, a, b, sgn):
        return sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= 0
    sgn = 1 if sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip))) > 0 else -1
    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            ip, iq = inside(p, a, b, sgn), inside(q, a, b, sgn)
            if ip:
                out.append(p)
            if ip != iq:
                dx1, dz1 = q[0] - p[0], q[1] - p[1]
                dx2, dz2 = b[0] - a[0], b[1] - a[1]
                den = dx1 * dz2 - dz1 * dx2
                t_ = ((a[0] - p[0]) * dz2 - (a[1] - p[1]) * dx2) / den
                out.append((p[0] + t_ * dx1, p[1] + t_ * dz1))
    return out


def disc_poly(c, r, n=96):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def arm_mass_drawn(L, od, t, boss_kg):
    """CAD FINDINGS CLOSED: arm as drawn (cad/build_cad.py): CHS tube from arm_tube_start past the pivot to od/2 past the wheel
    centre, 2 end caps (discs of the tube inner diameter, arm_cap_t thick), the pivot boss, minus the spindle bore through the
    outboard wall (one wall, d = spindle d). kg."""
    A_ = math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2)
    tube = A_ * (L * 1000 - SU["arm_tube_start_m"] * 1000 + od / 2)
    caps = 2 * math.pi / 4 * (od - 2 * t) ** 2 * SU["arm_cap_t_mm"]
    hole = math.pi / 4 * SU["spindle_d_mm"] ** 2 * t
    return (tube + caps - hole) * 1e-9 * rho_s + boss_kg


def lug_mass_drawn(lug, e_mm, Ra, ts, y_plates, d_hole):
    """CAD FINDINGS CLOSED: lug plates as drawn: trapezoid from the root width b at n = lug_base_n to 2 x eye_r at the eye (n = e),
    round eye end r = eye_r about the eye, cut by the saddle outer cylinder (radius Ra + ts about the arm axis) and the pin hole
    d_hole; integrated across each plate thickness (Simpson, 40 intervals). y_plates: [(y0, y1)] relative to the arm axis plane. kg."""
    r, b, n0 = SU["eye_r_m"] * 1000, lug["b_mm"], SU["lug_base_n_mm"]
    k = (2 * r - b) / (e_mm - n0)
    R = Ra + ts

    def area(dy):
        nc = math.sqrt(max(0.0, R * R - dy * dy)) if abs(dy) < R else n0
        nc = max(nc, n0)
        return b * (e_mm - nc) + k / 2 * ((e_mm - n0) ** 2 - (nc - n0) ** 2) + math.pi * r * r / 2 - math.pi * (d_hole / 2) ** 2
    vol = 0.0
    for y0, y1 in y_plates:
        n_ = 40
        h_ = (y1 - y0) / n_
        vol += h_ / 3 * sum((1 if i in (0, n_) else (4 if i % 2 else 2)) * area(y0 + i * h_) for i in range(n_ + 1))
    return vol * 1e-9 * rho_s


def clevis_plate_area_drawn(U, O, r_end, b, a_o, d_hole):
    """CAD FINDINGS CLOSED: one upper-bracket clevis plate as drawn: hull of the eye end (radius r_end about U) and the plate end
    (width b) at the outrigger axis O, minus its overlap with the axis-aligned SHS outrigger (a_o square about O) and the pin hole.
    U, O in mm (x, z). mm2."""
    L_ = math.hypot(O[0] - U[0], O[1] - U[1])
    nx, nz = -(O[1] - U[1]) / L_ * b / 2, (O[0] - U[0]) / L_ * b / 2
    st = _hull(disc_poly(U, r_end, 48) + [(O[0] + nx, O[1] + nz), (O[0] - nx, O[1] - nz)])
    h = a_o / 2
    box = [(O[0] - h, O[1] - h), (O[0] + h, O[1] - h), (O[0] + h, O[1] + h), (O[0] - h, O[1] + h)]
    inter = clip_convex(st, box)
    return poly_area(st) - (poly_area(inter) if len(inter) >= 3 else 0.0) - math.pi * (d_hole / 2) ** 2


def pin_dshear(F, b_in, t_out, gap):
    """Smallest 42CrMo4 pin in double shear (EN 1993-1-8 Table 3.10): shear, bending M = F (b + 4c + 2a) / 8, combined, and
    bearing on the outer plates (S355) and the inner part; every utilisation <= 0.8. Returns (d, utils) or None."""
    for d in SU["pin_d_cat_mm"]:
        Fv = 0.6 * math.pi / 4 * d * d * SU["pin_fup"] / SU["gamma_M2"]
        M = F * (b_in + 4 * gap + 2 * t_out) / 8
        Mrd = 1.5 * math.pi * d ** 3 / 32 * SU["pin_fyp"] / SU["gamma_M0"]
        u = dict(shear=F / 2 / Fv, bending=M / Mrd, combined=math.hypot(M / Mrd, F / 2 / Fv),
                 bearing_plates=(F / 2) / (1.5 * t_out * d * _fy / SU["gamma_M0"]),
                 bearing_inner=F / (1.5 * b_in * d * _fy / SU["gamma_M0"]))
        if max(u.values()) <= SU["util_max"] + 1e-12:
            return d, u
    return None


def eye_plate(Fp, t, d0):
    """EN 1993-1-8 Table 3.9 type A pin-plate geometry for a plate force Fp (N): end distance a, side distance c (mm)."""
    k_ = Fp * SU["gamma_M0"] / (2 * t * _fy)
    return k_ + 2 * d0 / 3, k_ + d0 / 3


def lever_pair(F, r_m, d_pin, root_r_mm):
    """Twin S355 lever plates carrying F (N) at the eye r_m from the axis: per plate F/2; root bending at the tube surface
    M = F/2 (r - root), W = t b^2 / 6, util <= 0.8 x fy / 1.5; eye per Table 3.9. Lightest (t, b). Returns dict or None."""
    best = None
    d0 = d_pin + 1.0
    for t in SU["plate_t_cat_mm"]:
        a_, c_ = eye_plate(F / 2, t, d0)
        b_eye = 2 * c_ + d0
        M = F / 2 * max(0.0, r_m * 1000 - root_r_mm)
        b_root = math.sqrt(6 * M / (t * _allow)) if M > 0 else 0.0
        b = max(b_eye, b_root, 2 * root_r_mm * 0.0 + 20.0)
        b = math.ceil(b / 5.0) * 5.0
        m = 2 * t * b * (r_m * 1000 + a_) * 1e-9 * rho_s
        u = (6 * M / (t * b * b)) / (_fy / SU["gamma_allow"]) if M > 0 else 0.0
        if best is None or m < best["mass_kg"] - 1e-12:
            best = dict(t_mm=t, b_mm=b, a_mm=a_, c_mm=c_, util=u, mass_kg=m)
    return best


def post_plate(F, h_mm, d_hole_mm, n_pl, b_max_mm=None):
    """S355 plate(s) standing on the beam top carrying F (N, any direction in the plate plane) at height h (mm): cantilever
    bending M = F h / n_pl per plate about the weld line, W = t b^2 / 6, util <= 0.8 x fy / 1.5; hole per Table 3.9; double fillet
    weld along b (EN 1993-1-8 4.5.3.2 directional method), util <= 0.8. Lightest (t, b, a_w)."""
    best = None
    Fp = F / n_pl
    for t in SU["plate_t_cat_mm"]:
        a_, c_ = eye_plate(Fp, t, d_hole_mm + 1.0)
        for b in SU["plate_b_cat_mm"] + [150.0, 180.0, 200.0]:
            if b < 2 * c_ + d_hole_mm + 1.0 - 1e-9 or (b_max_mm is not None and b > b_max_mm + 1e-9):
                continue
            M = Fp * h_mm
            u_p = 6 * M / (t * b * b) / (_fy / SU["gamma_allow"])
            if u_p > SU["util_max"] + 1e-12:
                continue
            aw_sel = None
            for aw in SU["weld_throats_mm"]:
                if aw > 0.7 * t + 1e-9:
                    break
                sig = M / (2 * aw * b * b / 6) + Fp / (2 * aw * b)
                uw = weld_u(sig, Fp / (2 * aw * b))
                if uw <= SU["util_max"] + 1e-12:
                    aw_sel = (aw, uw)
                    break
            if aw_sel is None:
                continue
            m = t * b * (h_mm + a_) * 1e-9 * rho_s * n_pl
            if best is None or m < best["mass_kg"] - 1e-12:
                best = dict(t_mm=t, b_mm=b, a_mm=a_, util=u_p, weld_throat_mm=aw_sel[0], weld_util=aw_sel[1], h_mm=h_mm,
                            n=n_pl, mass_kg=m)
            break
    return best


def pushrod_tube(F, p_m):
    """Lightest S355 CHS pushrod: Euler pinned-pinned P_cr >= 3 x F (F = 3 g pushrod force), axial F / A <= 0.8 fy / 1.5."""
    best = None
    for od in SU["pr_chs_od_mm"]:
        for t in SU["pr_chs_t_mm"]:
            if t >= od / 2:
                continue
            A_, I_, _ = _chs(od, t)
            Pcr = math.pi ** 2 * SU["E_mpa"] * I_ / (p_m * 1000) ** 2
            if Pcr < SU["push_buckle_sf"] * F or F / A_ > _allow:
                continue
            m = A_ * p_m * 1e-3 * 1e-3 * rho_s
            if best is None or m < best["mass_kg"]:
                best = dict(od_mm=od, t_mm=t, area_mm2=A_, I_mm4=I_, P_cr_n=Pcr, sf=Pcr / F, util_axial=F / A_ / (_fy / SU["gamma_allow"]),
                            mass_kg=m)
    return best


def torque_tube(T_nmm, M_nmm, R_max, l_span_mm):
    """Lightest 42CrMo4 CHS torque tube: von Mises of bending + torsion <= 0.8 x fy / 1.5, and the two plain bearings (steel-
    backed PTFE, journal = tube OD, length = ratio x OD) at p <= 0.75 x 40 MPa. Returns dict or None."""
    best = None
    fy = SU["cr42_fy"]
    for od in SU["tt_chs_od_mm"]:
        for t in SU["tt_chs_t_mm"]:
            if t >= od / 2:
                continue
            A_, I_, W_ = _chs(od, t)
            svm = math.sqrt((M_nmm / W_) ** 2 + 3 * (T_nmm / (2 * W_)) ** 2)
            u = svm / (fy / SU["gamma_allow"])
            if u > SU["util_max"] + 1e-12:
                continue
            for lr in SU["bush_len_over_d_cat"]:
                lb = lr * od
                pb = R_max / (od * lb)
                if pb / SU["bush_p_allow_mpa"] <= SU["bush_util_max"] + 1e-12:
                    break
            else:
                continue
            m = A_ * l_span_mm * 1e-9 * rho_s
            hod = od + 2 * SU["bush_wall_mm"] + 2 * SU["housing_wall_mm"]
            m_h = 2 * math.pi / 4 * (hod ** 2 - (od + 2 * SU["bush_wall_mm"]) ** 2) * lb * 1e-9 * rho_s
            if best is None or m + m_h < best["mass_kg"] + best["housing_kg"] - 1e-12:
                best = dict(od_mm=od, t_mm=t, util=u, sigma_vm_mpa=svm, bush_len_mm=lb, bush_p_mpa=pb,
                            bush_util=pb / SU["bush_p_allow_mpa"], housing_od_mm=hod, mass_kg=m, housing_kg=m_h)
    return best


def arm_tube(L):
    """Lightest CHS arm (S355 first): von Mises <= 0.8 x fy / 1.5 at the pivot, M = 3 g F_peak L (pushrod reaction NOT credited),
    T = 3 g F_peak x lateral offset to the wheel centre plane; OD <= 101.6 (arm plane), class 3."""
    M, T = F3 * L * 1000, F3 * e_y_wheel
    for mat, fy in (("S355", SU["s355_fy"]), ("42CrMo4 QT", SU["cr42_fy"])):
        c = []
        for od in SU["arm_chs_od_mm"]:
            for t in SU["arm_chs_t_mm"]:
                if t >= od / 2 or od > SU["arm_od_max_mm"] + 1e-9 or od / t > SU["arm_class3_dt_eps2"] * 235.0 / fy:
                    continue
                A_, I_, W_ = _chs(od, t)
                svm = math.sqrt((M / W_) ** 2 + 3 * (T / (2 * W_)) ** 2)
                u = svm / (fy / SU["gamma_allow"])
                if u <= SU["util_max"] + 1e-12:
                    c.append((A_, od, t, u, svm))
        if c:
            A_, od, t, u, svm = min(c)
            return dict(material=mat, fy_mpa=fy, od_mm=od, t_mm=t, area_mm2=A_, util=u, sigma_vm_mpa=svm, M_nm=M / 1000, T_nm=T / 1000)
    return None


# ---------------- arm pivot (pin in double shear: beam outboard web + clevis plate; arm boss between) ----------------
def _pivot(dp, lr, R, bt):
    d0 = dp + 1.0
    lb = lr * dp
    boss = 2 * lb
    Fv = 0.6 * math.pi / 4 * dp ** 2 * SU["pin_fup"] / SU["gamma_M2"]
    M_ed = R * (boss + 4 * SU["clevis_gap_mm"] + 2 * (bt + SU["clevis_t_mm"]) / 2) / 8
    M_rd = 1.5 * math.pi * dp ** 3 / 32 * SU["pin_fyp"] / SU["gamma_M0"]
    p = R / (dp * boss)
    e1 = SU["pivot_edge_m"] * 1000
    ab = min(1.0, e1 / (3 * d0), SU["pin_fup"] / _fu)
    Fb_web = 2.5 * ab * _fu * dp * bt / SU["gamma_M2"]
    u = dict(pin_shear=R / (2 * Fv), pin_bending=M_ed / M_rd, pin_shear_bending=math.hypot(M_ed / M_rd, R / 2 / Fv),
             bushing_pressure=p / SU["bush_p_allow_mpa"], beam_web_bearing=(R / 2) / Fb_web)
    return u, dict(d0_mm=d0, bushing_len_each_mm=lb, boss_len_mm=boss, p_mpa=p, M_ed_nmm=M_ed, M_rd_nmm=M_rd)


def _pivot_kg(dp, lr, bt):
    boss = 2 * lr * dp
    od_ = dp + 2 * SU["bush_wall_mm"] + 2 * SU["boss_wall_mm"]
    boss_kg_ = math.pi / 4 * (od_ ** 2 - (dp + 2 * SU["bush_wall_mm"]) ** 2) * boss * 1e-9 * rho_s
    pin_len_ = boss + 2 * SU["clevis_gap_mm"] + bt + SU["clevis_t_mm"] + 2 * 10.0
    return boss_kg_, math.pi / 4 * dp ** 2 * pin_len_ * 1e-9 * rho_s


def best_pivot(R, bt):
    c = []
    for dp in SU["pin_d_cat_mm"]:
        if dp < 20.0 or SU["pivot_edge_m"] * 1000 < 1.2 * (dp + 1.0):
            continue
        for lr in SU["bush_len_over_d_cat"]:
            u_ = _pivot(dp, lr, R, bt)[0]
            if max(u_.values()) <= SU["util_max"] + 1e-12 and u_["bushing_pressure"] <= SU["bush_util_max"] + 1e-12:
                bk, pk = _pivot_kg(dp, lr, bt)
                c.append((round(bk + pk, 9), dp, lr))
    return min(c) if c else None


# ---------------- sprocket / idler stub axles (owner: static check under 2 x track tension) ----------------
def stub_axle(R_design, lever_mm):
    """Lightest hollow (or solid) 42CrMo4 QT stub axle, cantilever from the extension's outboard web to the wheel centre plane:
    von Mises (bending) <= 0.8 x fy / 1.5."""
    best = None
    for od in SU["axle_od_cat_mm"]:
        for t in SU["axle_wall_cat_mm"]:
            if t == 0.0 or t >= od / 2:
                t_ = od / 2
            else:
                t_ = t
            A_, I_, W_ = _chs(od, t_ if t_ < od / 2 else od / 2 - 1e-9)
            if t_ >= od / 2:
                A_ = math.pi / 4 * od * od; W_ = math.pi * od ** 3 / 32
            s_ = R_design * lever_mm / W_
            u = s_ / (SU["cr42_fy"] / SU["gamma_allow"])
            if u <= SU["util_max"] + 1e-12:
                if best is None or A_ < best["area_mm2"] - 1e-9:
                    best = dict(od_mm=od, t_mm=(t_ if t_ < od / 2 else None), area_mm2=A_, sigma_mpa=s_, util=u)
    return best


# ---------------- search: screening of the linkage (input side once per geometry; output lever shape-only, then scaled) ----------------
ZF = ZS + [z_3g]
_hz = trav / NZ
_jd = min(NZ - 1, int((z_stat_b - z_free) / _hz))
_td = (z_stat_b - ZS[_jd]) / _hz


def _rate_shape(xs_):
    """Normalised coil-over displacement samples x_i (spring compression per unit r2 over ZS): (MR_design, rate min, max) or None."""
    n_ = len(ZS)
    mr = [0.0] * n_
    for i in range(n_):
        i0, i1 = max(0, i - 1), min(n_ - 1, i + 1)
        mr[i] = (xs_[i1] - xs_[i0]) / (_hz * (i1 - i0))
    if min(mr) <= 0:
        return None
    MRd = mr[_jd] * (1 - _td) + mr[_jd + 1] * _td
    Fw = [xs_[i] * mr[i] / (MRd * MRd) for i in range(n_)]
    kt = []
    for i in range(n_):
        i0, i1 = max(0, i - 1), min(n_ - 1, i + 1)
        kt.append((Fw[i1] - Fw[i0]) / (_hz * (i1 - i0)))
    return MRd, min(kt), max(kt), mr


def screen(L, zp, zbt, zc_lo, zc_hi, zD_lo, zD_hi):
    """All linkage candidates of one arm length passing the screening rules: list of tuples."""
    cand = []
    tl = SU["trans_angle_lim_deg"]
    tan10 = math.tan(math.radians(SU["coil_angle_max_deg"]))
    for f in SU["push_f_cat"]:
        a = f * L
        for e in SU["push_e_cat_m"]:
            AS = []
            for zc in ZF:
                th = _theta(L, zp, zc)
                c, s_ = math.cos(th), math.sin(th)
                AS.append((a * -c + e * -s_, a * -s_ + e * c))
            th0 = _theta(L, zp, z_stat_b); c0, s0 = math.cos(th0), math.sin(th0)
            n0 = (-s0, c0)
            A0 = (a * -c0 + e * -s0, a * -s0 + e * c0)
            for psi in SU["push_psi_cat_deg"]:
                ps = math.radians(psi)
                v = (n0[0] * math.cos(ps) + n0[1] * math.sin(ps), -n0[0] * math.sin(ps) + n0[1] * math.cos(ps))
                for p in SU["push_p_cat_m"]:
                    B0 = (A0[0] + p * v[0], A0[1] + p * v[1])
                    for r1 in SU["r1_cat_m"]:
                        for side in (1, -1):
                            for gin in SU["gin_cat_deg"]:
                                ga = math.radians(gin)
                                w = (v[1] * side, -v[0] * side)          # perpendicular to the pushrod
                                wr = (w[0] * math.cos(ga) - w[1] * math.sin(ga), w[0] * math.sin(ga) + w[1] * math.cos(ga))
                                C_ = (B0[0] + r1 * wr[0], B0[1] + r1 * wr[1])
                                if not (zc_lo <= zp + C_[1] <= zc_hi):
                                    continue
                                br = None
                                for sg in (1, -1):
                                    Bt = _circ2(A0, C_, p, r1, sg)
                                    if Bt is not None and abs(Bt[0] - B0[0]) + abs(Bt[1] - B0[1]) < 1e-7:
                                        br = sg
                                if br is None:
                                    continue
                                phs = []
                                ok = True
                                for A_ in AS:
                                    B_ = _circ2(A_, C_, p, r1, br)
                                    if B_ is None:
                                        ok = False; break
                                    v1 = (A_[0] - B_[0], A_[1] - B_[1]); v2 = (C_[0] - B_[0], C_[1] - B_[1])
                                    cs = (v1[0] * v2[0] + v1[1] * v2[1]) / (p * r1)
                                    tb = math.degrees(math.acos(max(-1.0, min(1.0, cs))))
                                    if tb < tl[0] or tb > tl[1]:
                                        ok = False; break
                                    phs.append(math.atan2(B_[1] - C_[1], B_[0] - C_[0]))
                                if not ok:
                                    continue
                                phB0 = math.atan2(B0[1] - C_[1], B0[0] - C_[0])
                                phs = [phB0 + ((x - phB0 + math.pi) % (2 * math.pi) - math.pi) for x in phs]
                                for thD in SU["thD_cat_deg"]:
                                    beta = math.radians(thD) - phB0
                                    xs_ = [math.cos(x + beta) for x in phs]
                                    zs_ = [math.sin(x + beta) for x in phs]
                                    dirE = 1 if xs_[NZ] > xs_[0] else -1
                                    sx = [dirE * (x - xs_[0]) for x in xs_]
                                    if sx[-1] <= sx[NZ]:
                                        continue
                                    rs = _rate_shape(sx[:NZ + 1])
                                    if rs is None or rs[1] < SU["rate_band"][0] - 0.02 or rs[2] > SU["rate_band"][1] + 0.02:
                                        continue
                                    zmin, zmax = min(zs_), max(zs_)
                                    zd0 = math.sin(math.radians(thD))
                                    for r2 in SU["r2_cat_m"]:
                                        ds = r2 * sx[NZ]
                                        if ds < 0.03 or ds > SU["stroke_max_m"]:
                                            continue
                                        zD = zp + C_[1] + r2 * zd0
                                        if not (zD_lo <= zD <= zD_hi):
                                            continue
                                        if r2 * (zmax - zmin) > 0.30 * tan10:
                                            continue
                                        cand.append((L, zp, f, e, psi, p, r1, side, gin, thD, r2, C_, br, beta, dirE,
                                                     r2 * rs[0], ds, rs[1], rs[2]))
    return cand


# ---------------- full design of one candidate (exact kinematics, spring, parts, masses) ----------------
def linkage(c):
    L, zp, f, e, psi, p, r1, side, gin, thD, r2, C_, br, beta, dirE = c[:15]
    D0 = (C_[0] + r2 * math.cos(math.radians(thD)), C_[1] + r2 * math.sin(math.radians(thD)))
    return dict(L=L, zp=zp, f=f, e=e, a=f * L, psi=psi, p=p, r1=r1, side=side, gin=gin, thD=thD, r2=r2, C=C_, br=br,
                beta=beta, dir=dirE, D0=D0, E=(D0[0] + dirE * 0.4, D0[1]))


def size_spring(g):
    """Spring and coil-over length by fixed-point iteration: l_reb = L0 + seat allowance (zero preload at full rebound)."""
    l_reb = 0.40
    spr, K = None, None
    for _ in range(12):
        if not set_lreb(g, l_reb):
            return None
        K = kin_eval(g)
        if K is None:
            return None
        if spr is None:
            for s_ in springs_for(K["ks"] / 1000, K["ds"]):
                lr_ = s_["L0_mm"] / 1000 + SU["seat_allow_m"]
                if lr_ <= SU["l_ext_max_m"] + 1e-9 and lr_ >= 2 * K["ds"] + SU["dead_len_m"] - 1e-9:
                    spr = s_
                    break
            if spr is None:
                return None
        else:
            spr = spring_check(spr["d_mm"], spr["D_mm"], K["ks"] / 1000, K["ks"] * K["ds"], K["ds"] * 1000)
            if spr is None:
                return None
        l_new = spr["L0_mm"] / 1000 + SU["seat_allow_m"]
        if abs(l_new - l_reb) < 1e-5:
            break
        l_reb = l_new
    else:
        return None
    if not set_lreb(g, l_new):
        return None
    K = kin_eval(g)
    if K is None or l_new > SU["l_ext_max_m"] + 1e-9 or l_new < 2 * K["ds"] + SU["dead_len_m"] - 1e-9:
        return None
    spr = spring_check(spr["d_mm"], spr["D_mm"], K["ks"] / 1000, K["ks"] * K["ds"], K["ds"] * 1000)
    if spr is None or abs(spr["L0_mm"] / 1000 + SU["seat_allow_m"] - K["l_reb"]) > 2e-5:
        return None
    return spr, K


def size_parts(g, K, spr, hb):
    """Loads and every part of one station; None if a part has no compliant size."""
    bt = SU["beam_t_mm"]
    zbt = z_beam_bot + hb / 1000
    Fs = [_forces(g, st, F3) for st in K["sts"]]
    if None in Fs or min(x["Fpr"] for x in Fs) <= 0 or None in [x["Fco"] for x in Fs]:
        return None                                                        # pushrod must stay in compression
    Fpr = max(x["Fpr"] for x in Fs)
    M_in = max(abs(x["M_in"]) for x in Fs)
    F_out = max(abs(x["M_in"]) / x["arm_out"] for x in Fs)                  # equivalent force at the output eye (spring + pad)
    Rp = max(math.hypot(*x["Rp"]) for x in Fs)
    F_sv = K["ks"] * K["ds"]
    F_co = SU["coil_dyn"] * F_sv
    # bump stop at 3 g: wheel at the stop + 15 mm
    st3, stS = K["sts"][-1], K["sts"][NZ]
    l3 = math.hypot(g["E"][0] - st3["D"][0], g["E"][1] - st3["D"][1])
    Fs3 = K["ks"] * (K["l_reb"] - l3)
    tau3 = spr["tau_k_mpa"] * Fs3 / (K["ks"] * K["ds"])
    if tau3 > tau_rule_sp + 1e-9:
        return None
    MR3 = _mr(g, z_3g)
    dph3 = abs((st3["ph"] - stS["ph"] + math.pi) % (2 * math.pi) - math.pi)
    hh = 1e-5
    s_a, s_b = _state(g, z_3g - hh), _state(g, z_3g + hh)
    dphdz = abs((s_b["ph"] - s_a["ph"] + math.pi) % (2 * math.pi) - math.pi) / (2 * hh)
    r_bs = g["r2"]
    F_pad = max(0.0, (F3 - Fs3 * MR3) / (r_bs * dphdz))
    x_pad = r_bs * dph3 * 1000
    if x_pad <= 0.5:
        return None
    h_pad = math.ceil(x_pad / SU["bs_eps_max"])
    D_pad = max(SU["bs_D_min_mm"], math.ceil(math.sqrt(4 * F_pad / SU["bs_sigma_max_mpa"] / math.pi) / 5.0) * 5.0)
    m_pad = math.pi / 4 * D_pad ** 2 * h_pad * 1e-9 * SU["bs_rho"] + SU["bs_lug_kg"]
    # pins (42CrMo4, double shear): A and B through the rod ends (inner width 25), D and E through the coil-over eyes (30)
    pA = pin_dshear(Fpr, SU["rod_end_w_mm"], 8.0, 1.0)
    pD = pin_dshear(max(F_co, F_out), SU["eye_w_mm"], 8.0, 1.0)
    pE = pin_dshear(F_co, SU["eye_w_mm"], 8.0, 1.0)
    if None in (pA, pD, pE):
        return None
    dA, dD, dE = pA[0], pD[0], pE[0]
    pr = pushrod_tube(Fpr, g["p"])
    if pr is None:
        return None
    if SU["bc_support"] == "plates":
        # bell-crank (plates): torque tube in plain bearings in an inboard plate (beam top, y 10) and a middle plate (beam outboard
        # face, y 90); output lever (y 50) between them, input lever (y 170) on the outboard overhang
        y_i, y_m, y_o, y_n = SU["in_plate_y0_mm"] + 5.0, SU["mid_plate_y0_mm"] + 5.0, SU["y_coil_mm"], y_in_lev
        R_m = (F_out * (y_o - y_i) + Fpr * (y_n - y_i)) / (y_m - y_i)
        R_i = abs(F_out + Fpr - R_m)
        M_tt = max(Fpr * (y_n - y_m), R_i * (y_o - y_i))
        tt = il = ol = None
        for _ in range(3):
            tt_r = (tt["od_mm"] / 2) if tt else 25.0
            il = lever_pair(Fpr, g["r1"], dA, tt_r)
            ol = lever_pair(max(F_out, F_co), g["r2"], dD, tt_r)
            if il is None or ol is None:
                return None
            span = y_n + SU["rod_end_w_mm"] / 2 + 1.0 + il["t_mm"] + 5.0 - SU["in_plate_y0_mm"]
            tt = torque_tube(M_in * 1000, M_tt, max(R_m, R_i), span)
            if tt is None:
                return None
        zC = g["zp"] + g["C"][1]
        h_post = (zC - zbt) * 1000
        ci = post_plate(R_i, h_post, tt["housing_od_mm"], 1)
        co = post_plate(R_m, h_post + 0.5 * hb, tt["housing_od_mm"], 1)
        if ci is None or co is None or ol["t_mm"] + ci["t_mm"] > 19.0 + 1e-9:
            return None
        base = dict(t_mm=0.0, b_mm=0.0, mass_kg=0.0)

    else:
        # bell-crank: torque tube journalled in two cheeks (plain bearings); output lever (y 50) overhangs inboard, input lever between
        y_o, y_n = SU["y_coil_mm"], y_in_lev
        tt = il = ol = ci = co = None
        t_c = 10.0
        for _ in range(4):
            y_i, y_m = SU["cheek_in_y0_mm"] + t_c / 2, SU["cheek_out_y0_mm"] + t_c / 2
            R_m = abs(F_out * (y_i - y_o) - Fpr * (y_n - y_i)) / (y_m - y_i)            # outer cheek (moments about the inner cheek)
            R_i = F_out + Fpr + R_m                                                    # inner cheek (scalar, conservative)
            M_tt = max(F_out * (y_i - y_o), R_m * (y_m - y_n))
            tt_r = (tt["od_mm"] / 2) if tt else 25.0
            il = lever_pair(Fpr, g["r1"], dA, tt_r)
            ol = lever_pair(max(F_out, F_co), g["r2"], dD, tt_r)
            if il is None or ol is None:
                return None
            span = y_m + t_c / 2 + 5.0 - (y_o - SU["eye_w_mm"] / 2 - 1.0 - ol["t_mm"])
            tt = torque_tube(M_in * 1000, M_tt, max(R_m, R_i), span)
            if tt is None:
                return None
            zC = g["zp"] + g["C"][1]
            h_c = (zC - zbt) * 1000 - 20.0
            if h_c <= 0:
                return None
            ci = post_plate(R_i, h_c, tt["housing_od_mm"], 1)
            co = post_plate(R_m, h_c, tt["housing_od_mm"], 1)
            if ci is None or co is None:
                return None
            if max(ci["t_mm"], co["t_mm"]) <= t_c + 1e-9:
                break
            t_c = max(ci["t_mm"], co["t_mm"])
        # base plate: cantilever from the beam outboard web to the outer cheek, width = cheek width
        bb = max(ci["b_mm"], co["b_mm"])
        M_b = R_m * (y_m - SU["base_y0_mm"]) + R_i * (y_i - SU["base_y0_mm"])
        base = None
        for tb_ in SU["plate_t_cat_mm"] + [30.0, 35.0, 40.0]:
            u_b = 6 * M_b / (bb * tb_ * tb_) / (_fy / SU["gamma_allow"])
            if u_b > SU["util_max"]:
                continue
            for aw in SU["weld_throats_mm"]:
                sig = M_b / (aw * bb * (tb_ + aw)) + (R_i + R_m) / (2 * aw * bb)
                uw = weld_u(sig, 0.0)
                if uw <= SU["util_max"] + 1e-12:
                    base = dict(t_mm=tb_, b_mm=bb, util=u_b, weld_throat_mm=aw, weld_util=uw, M_nmm=M_b,
                                mass_kg=bb * tb_ * (SU["cheek_out_y0_mm"] + t_c - SU["base_y0_mm"]) * 1e-9 * rho_s)
                    break
            if base:
                break
        if base is None:
            return None

    zE = g["zp"] + g["E"][1]
    anc = post_plate(F_co, (zE - zbt) * 1000, dE, 2)
    arm = arm_tube(g["L"])
    if anc is None or arm is None:
        return None
    pb = post_plate(Fpr, (g["e"] * 1000 - arm["od_mm"] / 2), dA, 2)
    piv = best_pivot(Rp, bt)
    if pb is None or piv is None:
        return None
    _, d_piv, lr_piv = piv
    u_piv, g_piv = _pivot(d_piv, lr_piv, Rp, bt)
    boss_kg, pin_kg = _pivot_kg(d_piv, lr_piv, bt)
    clevis_kg = SU["clevis_plate_mm"][0] * SU["clevis_plate_mm"][1] * SU["clevis_t_mm"] * 1e-9 * rho_s
    pinlen = lambda d, w, t: w + 2 * (1.0 + t) + 20.0
    m_pins = sum(math.pi / 4 * d * d * pinlen(d, w, t) * 1e-9 * rho_s for d, w, t in
                 ((dA, SU["rod_end_w_mm"], pb["t_mm"]), (dA, SU["rod_end_w_mm"], il["t_mm"]), (dD, SU["eye_w_mm"], ol["t_mm"]),
                  (dE, SU["eye_w_mm"], anc["t_mm"])))
    m = dict(
        arm=arm["area_mm2"] * g["L"] * 1e-3 * 1e-3 * rho_s + boss_kg + 2 * math.pi / 4 * arm["od_mm"] ** 2 * 6.0 * 1e-9 * rho_s,
        pushrod_bracket=pb["mass_kg"], pushrod=pr["mass_kg"] + 2 * SU["rod_end_kg"],
        bellcrank=tt["mass_kg"] + tt["housing_kg"] + il["mass_kg"] + ol["mass_kg"],
        bellcrank_bracket=ci["mass_kg"] + co["mass_kg"] + base["mass_kg"], spring=spr["mass_kg"], damper=SU["damper_kg"],
        anchor_bracket=anc["mass_kg"], pins=m_pins, pivot=pin_kg + clevis_kg, bump_stop=m_pad)
    W_beam = ((80 * hb ** 3 - (80 - 2 * bt) * (hb - 2 * bt) ** 3) / 12) / (hb / 2)
    u_beam = Rp * pitch_w * 1000 / 4 / W_beam / (_fy / SU["gamma_allow"])
    if u_beam > SU["util_max"]:
        return None
    return dict(loads=dict(F3=F3, Fpr=Fpr, M_in=M_in, F_out=F_out, Rp=Rp, F_sv=F_sv, F_co=F_co, R_cheek_out=R_m, R_cheek_in=R_i, M_tt=M_tt,
                           Fs3=Fs3, tau3=tau3, F_pad=F_pad),
                pins=dict(A_B=dA, D=dD, E=dE, u_A=pA[1], u_D=pD[1], u_E=pE[1]), pushrod=pr, in_lever=il, out_lever=ol, torque_tube=tt,
                cheek_in=ci, cheek_out=co, base=base, anchor=anc, arm=arm, push_bracket=pb,
                pivot=dict(d=d_piv, lr=lr_piv, u=u_piv, g=g_piv, boss_kg=boss_kg, pin_kg=pin_kg, clevis_kg=clevis_kg),
                pad=dict(D_mm=D_pad, h_mm=h_pad, x_mm=x_pad, F_n=F_pad, r_m=r_bs), beam=dict(h_mm=hb, util=u_beam, W_mm3=W_beam),
                mass=m, station_kg=sum(m.values()))


# ---------------- clearances: side-view shapes with lateral ranges ----------------
def frame_beam(hb, L, zp):
    """Fixed frame-beam shapes (absolute x, z; y 10..90): main RHS between the end wheels' bump-stop centres, and the front / rear
    extensions = convex hull of the main-beam end face, a point at beam-top height one boss radius short of the axle, and the axle
    boss circle (sprocket rear, idler front). Returns (shapes, geometry dict)."""
    zbt = z_beam_bot + hb / 1000
    xp1 = XS[0] + L * math.cos(_theta(L, zp, z_ride))
    xf = _wheel_x(L, zp, xp1, z_stop)
    xr = -xf
    y = (SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"])
    shapes = [_poly([(xr, z_beam_bot), (xf, z_beam_bot), (xf, zbt), (xr, zbt)], y[0], y[1], "beam", False)]
    return shapes, dict(x_front=xf, x_rear=xr, z_bot=z_beam_bot, z_top=zbt, x_pivots=[XS[i] + L * math.cos(_theta(L, zp, z_ride)) for i in range(5)],
                        zp=zp)


def _hull(pts):
    pts = sorted(set(pts))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p_ in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p_) <= 0:
            lo.pop()
        lo.append(p_)
    for p_ in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p_) <= 0:
            up.pop()
        up.append(p_)
    return lo[:-1] + up[:-1]


EXT_ARC_N = 24          # CAD FINDINGS CLOSED: boss half-arc segments (CAD and calc.py use the same outline, read from structural.json)
EXT_STEP_DX_M = 0.045   # level step half-length around a pivot that lies in an extension (clevis plate half-width 40 mm + 5 mm)


def ext_outline(bm, R_boss, sx):
    """CAD FINDINGS CLOSED: drawn extension side-plate outline (absolute x, z), sx = +1 front (to the idler) / -1 rear (to the
    sprocket): main-beam end at the underside, a straight underside to the bottom of the axle boss with a level step at
    z_pivot - pivot_edge for +-45 mm around every station pivot that lies in the extension (the pivot hole needs the 40 mm edge
    distance; the straight line passes too close), the boss outer half (EXT_ARC_N segments), a straight edge from the boss top to
    beam-top height one boss radius short of the axle, the beam top back to the main-beam end. The boss disc (R_boss) is cut out
    of the plate for the mass (calc.py ext_plate_area) and kept as the 'boss_ring' shape for the clearances."""
    x_end = bm["x_front"] if sx > 0 else bm["x_rear"]
    xa = x_idf if sx > 0 else -x_sp
    zk = bm["zp"] - SU["pivot_edge_m"]
    pts = [(x_end, bm["z_bot"])]
    z_line = lambda x: bm["z_bot"] + (z_id - R_boss - bm["z_bot"]) * (x - x_end) / (xa - x_end)
    for xp in sorted((x for x in bm["x_pivots"] if (x - x_end) * sx > 0), key=lambda x: sx * x):
        if z_line(xp) > zk - 1e-9:
            pts += [(xp - sx * EXT_STEP_DX_M, zk), (xp + sx * EXT_STEP_DX_M, zk)]
    pts += [(xa + sx * R_boss * math.cos(a_), z_id + R_boss * math.sin(a_))
            for a_ in [-math.pi / 2 + math.pi * i / EXT_ARC_N for i in range(EXT_ARC_N + 1)]]
    pts += [(xa - sx * R_boss, bm["z_top"]), (x_end, bm["z_top"])]
    return pts


def extensions(bm, R_boss):
    """Front and rear beam extensions to the idler / sprocket axle bosses (fixed, y 10..90): the drawn outline ext_outline (CAD
    FINDINGS CLOSED: was the straight underside of the study; the CAD needed a level step under the station-1 pivot)."""
    return [_poly(ext_outline(bm, R_boss, sx), SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"], "ext_front" if sx > 0 else "ext_rear", False)
            for sx in (1, -1)]


def station_shapes(g, d, spr, xP, st):
    """Shapes of one station (absolute) at linkage state st (None = fixed parts only)."""
    zp = g["zp"]
    ab = lambda q: (xP + q[0], zp + q[1])
    C_ = ab(g["C"])
    tt, il, ol = d["torque_tube"], d["in_lever"], d["out_lever"]
    ya = SU["y_arm_mm"]; yc = SU["y_coil_mm"]
    zbt = z_beam_bot + d["beam"]["h_mm"] / 1000
    rh = tt["housing_od_mm"] / 2000
    fixed = []
    # arm pivot clevis plate (y 160..170 at the arm plane), arm boss (y 95..155)
    cw, ch = SU["clevis_plate_mm"][0] / 2000, SU["clevis_plate_mm"][1] / 2000
    fixed.append(_poly([(xP - cw, zp - ch), (xP + cw, zp - ch), (xP + cw, zp + ch), (xP - cw, zp + ch)],
                       ya - 10.0, ya, "clevis", False))
    bo = (d["pivot"]["d"] + 2 * SU["bush_wall_mm"] + 2 * SU["boss_wall_mm"]) / 2000
    fixed.append(_cap((xP, zp), (xP, zp), bo, 95.0, 155.0, "arm_boss", False))
    if SU["bc_support"] == "plates":
        for tag, pl, y0 in (("cheek_in", d["cheek_in"], SU["in_plate_y0_mm"]), ("cheek_out", d["cheek_out"], SU["mid_plate_y0_mm"])):
            hb_ = pl["b_mm"] / 2000
            z0 = zbt if tag == "cheek_in" else z_beam_bot + 0.5 * (zbt - z_beam_bot)
            fixed.append(_poly([(C_[0] - hb_, z0), (C_[0] + hb_, z0), (C_[0] + hb_, C_[1] + rh + 0.005), (C_[0] - hb_, C_[1] + rh + 0.005)],
                               y0, y0 + pl["t_mm"], tag, False))

    else:
        # bell-crank cradle: base plate (beam top level, y 90..cheek out), inner and outer cheeks up to the bearing housings
        bbh = d["base"]["b_mm"] / 2000
        zb1 = zbt + d["base"]["t_mm"] / 1000
        fixed.append(_poly([(C_[0] - bbh, zbt), (C_[0] + bbh, zbt), (C_[0] + bbh, zb1), (C_[0] - bbh, zb1)],
                           SU["base_y0_mm"], SU["cheek_out_y0_mm"] + d["cheek_out"]["t_mm"], "base", False))
        for tag, pl, y0 in (("cheek_in", d["cheek_in"], SU["cheek_in_y0_mm"]), ("cheek_out", d["cheek_out"], SU["cheek_out_y0_mm"])):
            hb_ = pl["b_mm"] / 2000
            fixed.append(_poly([(C_[0] - hb_, zb1), (C_[0] + hb_, zb1), (C_[0] + hb_, C_[1] + rh + 0.005), (C_[0] - hb_, C_[1] + rh + 0.005)],
                               y0, y0 + pl["t_mm"], tag, False))

    # coil-over anchor plates at E: from 20 mm on the spring side of E to b on the far side
    E_ = ab(g["E"]); an = d["anchor"]; dr = g["dir"]
    xa0, xa1 = E_[0] - dr * 0.020, E_[0] - dr * 0.020 + dr * an["b_mm"] / 1000
    fixed.append(_poly([(min(xa0, xa1), zbt), (max(xa0, xa1), zbt), (max(xa0, xa1), E_[1] + an["a_mm"] / 1000),
                        (min(xa0, xa1), E_[1] + an["a_mm"] / 1000)],
                       yc - SU["eye_w_mm"] / 2 - 1.0 - an["t_mm"], yc + SU["eye_w_mm"] / 2 + 1.0 + an["t_mm"], "anchor", False))
    if st is None:
        return fixed, []
    mv = []
    u, n = st["u"], st["n"]
    arm = d["arm"]
    Ra = arm["od_mm"] / 2000
    mv.append(_rect(ab((0.090 * u[0], 0.090 * u[1])), ab(((g["L"] - 0.0225) * u[0], (g["L"] - 0.0225) * u[1])), Ra,
                   ya - arm["od_mm"] / 2, ya + arm["od_mm"] / 2, "arm", True))
    A_, B_, D_ = ab(st["A"]), ab(st["B"]), ab(st["D"])
    pbw = d["push_bracket"]["b_mm"] / 2000
    yrw = SU["rod_end_w_mm"] / 2
    mv.append(_cap(ab((g["a"] * u[0] + Ra * n[0], g["a"] * u[1] + Ra * n[1])), A_, pbw,
                   ya - yrw - 1.0 - d["push_bracket"]["t_mm"], ya + yrw + 1.0 + d["push_bracket"]["t_mm"], "push_bracket", True))
    vx, vz = (B_[0] - A_[0]) / g["p"], (B_[1] - A_[1]) / g["p"]
    rre = d["pins"]["A_B"] / 2000 + 0.008
    rp = max(d["pushrod"]["od_mm"] / 2000, rre)
    mv.append(_cap((A_[0] + vx * 0.03, A_[1] + vz * 0.03), (B_[0] - vx * 0.03, B_[1] - vz * 0.03), rp, ya - yrw, ya + yrw, "pushrod", True))
    mv.append(_cap(C_, B_, il["b_mm"] / 2000, ya - yrw - 1.0 - il["t_mm"], ya + yrw + 1.0 + il["t_mm"], "in_lever", True))
    y_tt0 = SU["in_plate_y0_mm"] if SU["bc_support"] == "plates" else yc - SU["eye_w_mm"] / 2 - 1.0 - ol["t_mm"]
    y_tt1 = (ya + yrw + 6.0 + il["t_mm"]) if SU["bc_support"] == "plates" else SU["cheek_out_y0_mm"] + d["cheek_out"]["t_mm"] + 5.0
    mv.append(_cap(C_, C_, tt["od_mm"] / 2000, y_tt0, y_tt1, "torque_tube", True))
    mv.append(_cap(C_, D_, ol["b_mm"] / 2000, yc - SU["eye_w_mm"] / 2 - 1.0 - ol["t_mm"], yc + SU["eye_w_mm"] / 2 + 1.0 + ol["t_mm"],
                   "out_lever", True))
    lco = math.hypot(E_[0] - D_[0], E_[1] - D_[1])
    wx, wz = (E_[0] - D_[0]) / lco, (E_[1] - D_[1]) / lco
    s_ = SU["seat_allow_m"] / 2
    od = (spr["D_mm"] + spr["d_mm"]) / 2000
    mv.append(_rect((D_[0] + wx * s_, D_[1] + wz * s_), (E_[0] - wx * s_, E_[1] - wz * s_), od, yc - od * 1000, yc + od * 1000, "spring", True))
    return fixed, mv


_JOINT = {frozenset(x) for x in (("out_lever", "cheek_in"), ("out_lever", "cheek_out"), ("torque_tube", "cheek_in"), ("torque_tube", "cheek_out"), ("in_lever", "cheek_in"), ("in_lever", "torque_tube"), ("out_lever", "torque_tube"),
                                   ("arm", "push_bracket"), ("pushrod", "push_bracket"), ("pushrod", "in_lever"),
                                   ("arm", "arm_boss"), ("arm_boss", "clevis"), ("spring", "out_lever"))}


def _pair_ok(a, b, lim):
    if frozenset((a["tag"], b["tag"])) in _JOINT and a.get("own", 0) == b.get("own", 0):
        return None
    if frozenset((a["tag"], b["tag"])) in globals().get("_SPECIAL", {}) and a.get("own", 0) == b.get("own", 0):
        return None
    if _lat_gap(a, b) >= SU["clear_move_m"] * 1000 - 1e-9:
        return None
    return _dist(a, b)


def clearances(g, d, spr, K, hb, R_boss, coarse=False):
    """Minimum clearances over the travel (m): band (35 mm), moving pairs (15 mm), neighbours, extensions and axle bosses.
    Returns dict(min_band, min_move, worst) ."""
    L, zp = g["L"], g["zp"]
    xP = [XS[i] + L * math.cos(_theta(L, zp, z_ride)) for i in range(5)]
    beam_sh, bm = frame_beam(hb, L, zp)
    ext = extensions(bm, R_boss)
    zl = ZCHK if not coarse else [z_free, z_stat_b, z_stop]
    states = {zc: _state(g, zc) for zc in set(zl + [z_free, z_ride, z_stop, z_3g])}
    wx_stop = [_wheel_x(L, zp, xP[i], z_stop) for i in range(5)]
    poly_all = band_poly([(wx_stop[i], z_stop) for i in range(5)])
    worst = dict(band=(9.9, ""), move=(9.9, ""))

    def upd(k, v, tag):
        if v < worst[k][0]:
            worst[k] = (v, tag)
    # fixed parts vs band (all wheels at the bump stop)
    for sh in beam_sh + ext:
        upd("band", band_clear(sh, poly_all), sh["tag"])
    fx = {}
    for i in range(5):
        fx[i] = station_shapes(g, d, spr, xP[i], None)[0]
        for sh in fx[i]:
            upd("band", band_clear(sh, poly_all), "st%d %s" % (i + 1, sh["tag"]))
    for i in range(5):
        for zc in zl:
            st = states[zc]
            fi, mv = station_shapes(g, d, spr, xP[i], st)
            wh = [(wx_stop[j], z_stop) for j in range(5)]
            wh[i] = (xP[i] + st["W"][0], zp + st["W"][1])
            poly = band_poly(wh)
            for sh in mv:
                if sh["tag"] in ("arm",):
                    v = band_clear(sh, poly)
                else:
                    v = band_clear(sh, poly)
                upd("band", v, "st%d %s z%.3f" % (i + 1, sh["tag"], zc))
            # own moving vs own fixed + own moving (relative motion) + beam + extensions
            others = fi + beam_sh + ext
            for j in range(5):
                if j != i:
                    others = others + fx[j]
            for a_i, a in enumerate(mv):
                for b in others:
                    v = _pair_ok(a, b, 0)
                    if v is not None:
                        upd("move", v, "st%d %s/%s z%.3f" % (i + 1, a["tag"], b["tag"], zc))
                for b in mv[a_i + 1:]:
                    v = _pair_ok(a, b, 0)
                    if v is not None:
                        upd("move", v, "st%d %s/%s z%.3f" % (i + 1, a["tag"], b["tag"], zc))
            # moving vs the neighbours' moving parts (neighbour at rebound, ride, bump stop)
            for j in (i - 1, i + 1):
                if 0 <= j < 5:
                    for zn in (z_free, z_ride, z_stop):
                        _, mvn = station_shapes(g, d, spr, xP[j], states[zn])
                        for a in mv:
                            for b in mvn:
                                b2 = dict(b, own=1)
                                v = _pair_ok(a, b2, 0)
                                if v is not None:
                                    upd("move", v, "st%d %s / st%d %s" % (i + 1, a["tag"], j + 1, b["tag"]))
    return worst


# ======== (2) coil-over layer ========
# ---- Option 1: trailing arm + coil-over from a LUG on the arm to a bracket on the frame beam (per road-wheel station) ----
# Executed after harness_r.py (block_bc.py namespace: rules SU, loads, travel, band polygon, part sizing, clearance helpers).
# Same rules as block_bc.py: EN 13906-1 spring, tau_k <= 0.95 x 0.65 Rm 54SiCr6 (1049.75 MPa) at the bump stop, Wahl, tangent
# wheel rate 0.80 .. 1.50 x over the travel, zero preload at full rebound, 0.15 m bump (travel 0.25 m), coil-over class (stroke
# <= 150 mm, eye-to-eye <= 500 mm, l_reb >= 2 stroke + 80 mm, seats 2 x 35 mm), 3 g into the bump stop (spring <= 0.65 Rm at 3 g,
# MCU pad takes the rest), 35 mm to the band (whole loop incl. idler / sprocket wraps and top run), 15 mm between moving parts
# (side view, unless laterally >= 15 mm apart), idler / sprocket axle bosses (R 0.08 m, ASSUMED as in the bell-crank study),
# common pivot height from the station-1 ramp rule (pivot_z), arm angle <= 35 deg, frame beam catalogue.
#
# Geometry (side view, station frame at the arm pivot P): arm unit vector u (P -> wheel), upward normal n. Lower eye M = a u + e n
# (a = f L along the arm, e = lug height above the arm axis). Coil-over from M to the upper eye U (fixed, on a bracket from the
# beam); direction at full rebound alpha from vertical (+ = towards +x, forward); U = M_rebound + l_reb (sin alpha, cos alpha),
# l_reb = L0 + seat allowance (zero preload). MR = -dl/dz_wheel.
# Lateral layouts (track-local y from the band inner edge, mm; beam 10..90, wheel 270..420, arm plane 170 as block_bc):
#   "plane": coil-over in (overlapping) the arm plane, envelope 105..240 (15 mm to the beam, 30 mm to the wheel like the arm),
#            OD <= 135; lower eye on a lug standing on the arm tube (e >= tube radius + eye boss), so the eye is outside the tube.
#            Coil-over and arm overlap laterally, so the spring must clear the arm tube in side view (15 mm, relative motion).
#   "over_beam": coil-over over the frame beam, envelope 0..OD (inside the band inner edge), OD <= arm inner face - 15; lug =
#            riser on the arm inboard face (y 105..arm) + crossbar over the beam top to the eye (must clear the beam by 15 mm).
#   "beside" (lower eye laterally beside the tube at the arm axis, coil-over laterally clear of the arm): closed analytically in
#            the report (lateral stack), not searched.
LC = dict(
    f_cat=[0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
    e_cat_plane_m=[0.075, 0.09, 0.105, 0.12, 0.14, 0.16, 0.18],
    e_cat_over_m=[0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22, 0.25],
    alpha_cat_deg=[float(a) for a in range(-80, 81, 5)],
    y_plane_lo_mm=105.0, y_plane_hi_mm=240.0, y_over_lo_mm=0.0,
    arm_fittings_kg=1.5,
    stub_axle_r_m=0.040,     # ASSUMED idler / sprocket stub axle radius (OD 80 mm; the model has no axle size)     # structural.py ASSUMED wheel-spindle housing + clevis per arm (added for comparison with the model)
)


def lc_geom(L, zp, f, e, alpha_deg, l_reb):
    g = dict(L=L, zp=zp, f=f, a=f * L, e=e, alpha=alpha_deg)
    ap = _armpts(g, z_free)
    if ap is None:
        return None
    M0 = ap[3]
    al = math.radians(alpha_deg)
    g["U"] = (M0[0] + l_reb * math.sin(al), M0[1] + l_reb * math.cos(al))
    return g


def lc_len(g, zc):
    ap = _armpts(g, zc)
    if ap is None:
        return None
    M_ = ap[3]
    return math.hypot(g["U"][0] - M_[0], g["U"][1] - M_[1])


def lc_mr(g, zc, h=1e-5):
    a_, b_ = lc_len(g, zc - h), lc_len(g, zc + h)
    return None if a_ is None or b_ is None else (a_ - b_) / (2 * h)


def lc_kin(g):
    """Travel, MR, wheel-rate band, coil-over class (as kin_eval). None if a kinematic rule fails."""
    ls = []
    for zc in ZS + [z_3g]:
        l_ = lc_len(g, zc)
        if l_ is None:
            return None
        ls.append(l_)
    l_reb, l_stop, l_3g = ls[0], ls[NZ], ls[-1]
    ds = l_reb - l_stop
    if not (0 < ds <= SU["stroke_max_m"] + 1e-12) or l_3g >= l_stop:
        return None
    mrs = [lc_mr(g, zc) for zc in ZS]
    if None in mrs or min(mrs) <= 0:
        return None
    MR = lc_mr(g, z_stat_b)
    ks = k_w / MR ** 2
    fw = lambda zc: ks * (l_reb - lc_len(g, zc)) * lc_mr(g, zc)
    kt = [(fw(zc + 1e-4) - fw(zc - 1e-4)) / 2e-4 / k_w for zc in ZS[1:-1]] + \
         [(fw(z_free + 2e-4) - fw(z_free)) / 2e-4 / k_w, (fw(z_stop) - fw(z_stop - 2e-4)) / 2e-4 / k_w]
    if min(kt) < SU["rate_band"][0] - 1e-9 or max(kt) > SU["rate_band"][1] + 1e-9:
        return None
    angs = []
    for zc in (z_free, z_stat_b, z_stop):
        M_ = _armpts(g, zc)[3]
        angs.append(math.degrees(math.atan2(g["U"][0] - M_[0], g["U"][1] - M_[1])))
    return dict(l_reb=l_reb, l_stop=l_stop, l_3g=l_3g, ds=ds, ds_b=l_reb - lc_len(g, z_bump_b), MR=MR, ks=ks,
                mr_range=(min(mrs), max(mrs)), rate=(min(kt), max(kt)), coil_ang_from_vertical_deg=angs,
                arm_ang=(math.degrees(_theta(g["L"], g["zp"], z_free)), math.degrees(_theta(g["L"], g["zp"], z_stop))))


def lc_size_spring(L, zp, f, e, alpha):
    """Fixed point l_reb = L0 + seat allowance (zero preload at rebound), as size_spring. Returns (g, spr, K) or None."""
    spr = None
    for l_reb in (0.35, 0.25, 0.45, 0.30, 0.40):
        g = lc_geom(L, zp, f, e, alpha, l_reb)
        if g is not None and lc_kin(g) is not None:
            break
    else:
        return None
    for _ in range(14):
        g = lc_geom(L, zp, f, e, alpha, l_reb)
        if g is None:
            return None
        K = lc_kin(g)
        if K is None:
            return None
        if spr is None:
            for s_ in springs_for(K["ks"] / 1000, K["ds"]):
                lr_ = s_["L0_mm"] / 1000 + SU["seat_allow_m"]
                if lr_ <= SU["l_ext_max_m"] + 1e-9 and lr_ >= 2 * K["ds"] + SU["dead_len_m"] - 1e-9:
                    spr = s_
                    break
            if spr is None:
                return None
        else:
            spr = spring_check(spr["d_mm"], spr["D_mm"], K["ks"] / 1000, K["ks"] * K["ds"], K["ds"] * 1000)
            if spr is None:
                return None
        l_new = spr["L0_mm"] / 1000 + SU["seat_allow_m"]
        if abs(l_new - l_reb) < 1e-5:
            break
        l_reb = l_new
    else:
        return None
    g = lc_geom(L, zp, f, e, alpha, l_new)
    K = lc_kin(g)
    if K is None or l_new > SU["l_ext_max_m"] + 1e-9 or l_new < 2 * K["ds"] + SU["dead_len_m"] - 1e-9:
        return None
    spr = spring_check(spr["d_mm"], spr["D_mm"], K["ks"] / 1000, K["ks"] * K["ds"], K["ds"] * 1000)
    if spr is None or abs(spr["L0_mm"] / 1000 + SU["seat_allow_m"] - K["l_reb"]) > 2e-5:
        return None
    return g, spr, K


def lc_parts(g, K, spr, hb, layout):
    bt = SU["beam_t_mm"]
    zbt = z_beam_bot + hb / 1000
    F_sv = K["ks"] * K["ds"]
    F_co = SU["coil_dyn"] * F_sv
    l3 = K["l_3g"]
    Fs3 = K["ks"] * (K["l_reb"] - l3)
    tau3 = spr["tau_k_mpa"] * Fs3 / F_sv
    if tau3 > tau_rule_sp + 1e-9:
        return None
    L_spring_3g = spr["L0_mm"] - (K["l_reb"] - l3) * 1000
    if L_spring_3g < spr["L_c_mm"] + 1e-9:
        return None
    MR3 = lc_mr(g, z_3g)
    th3, thS = _theta(g["L"], g["zp"], z_3g), _theta(g["L"], g["zp"], z_stop)
    r_bs = g["a"]
    F_pad = max(0.0, (F3 - Fs3 * MR3) * g["L"] * math.cos(th3) / r_bs)
    x_pad = r_bs * abs(thS - th3) * 1000
    if x_pad <= 0.5:
        return None
    h_pad = math.ceil(x_pad / SU["bs_eps_max"])
    D_pad = max(SU["bs_D_min_mm"], math.ceil(math.sqrt(4 * F_pad / SU["bs_sigma_max_mpa"] / math.pi) / 5.0) * 5.0)
    m_pad = math.pi / 4 * D_pad ** 2 * h_pad * 1e-9 * SU["bs_rho"] + SU["bs_lug_kg"]
    F_eye = max(F_co, Fs3)
    gap = SU["eye_gap_mm"]
    # CAD FINDINGS CLOSED: largest spherical-bearing bore whose outer ring fits the eye (radius eye_r, wall >= eye_wall_min); the
    # pins are sized with the actual outer-plate thickness a and the 5 mm gap c (EN 1993-1-8 Table 3.10; was a = 8, c = 1)
    d_fit = max([b_[1] for b_ in AD["bearings"] if b_[2] + 2 * AD["eye_wall_min_mm"] <= 2 * SU["eye_r_m"] * 1000 + 1e-9] or [0.0])
    pU = pin_dshear(F_eye, SU["eye_w_mm"], SU["clevis_t_mm"], gap)       # preliminary (clevis t re-checked in upper_bracket)
    if pU is None:
        return None
    dU = pU[0]
    arm = arm_tube(g["L"])
    if arm is None:
        return None
    Ra = arm["od_mm"] / 2
    od = spr["D_mm"] + spr["d_mm"]
    if layout == "plane":
        y_c = (LC["y_plane_lo_mm"] + LC["y_plane_hi_mm"]) / 2
        if od > LC["y_plane_hi_mm"] - LC["y_plane_lo_mm"] + 1e-9 or g["e"] * 1000 < Ra + SU["eye_r_m"] * 1000 + 5.0 - 1e-9:
            return None
        h_lug = g["e"] * 1000 - Ra
        lat_U = y_c - (SU["edge_mm"] + SU["beam_b_mm"])
    else:
        y_c = LC["y_over_lo_mm"] + od / 2
        if y_c + od / 2 > y_arm[0] - SU["clear_move_m"] * 1000 + 1e-9:
            return None
        h_lug = math.hypot(g["e"] * 1000 - Ra, SU["y_arm_mm"] - Ra - y_c)
        lat_U = 0.0
    lug, dM = None, None                         # narrowest root width that passes (thicker plates allowed): least seat clash;
    for bmax in SU["plate_b_cat_mm"] + [150.0, 180.0, 200.0]:     # CAD FINDINGS CLOSED: and whose pin (a = lug t, c = gap) fits
        lug_ = post_plate(F_eye, h_lug, d_fit, 2, b_max_mm=bmax)  # a bearing that fits the eye
        if lug_ is None:
            continue
        pu_ = pin_utils(F_eye, SU["eye_w_mm"], lug_["t_mm"], gap, d_fit)     # the pin is the bearing bore that fits the eye
        if max(pu_[k_] for k_ in ("shear", "bending", "combined", "bearing_plates", "bearing_inner")) <= SU["util_max"] + 1e-12:
            lug, dM = lug_, d_fit
            break
    if lug is None:
        return None
    zU = g["zp"] + g["U"][1]
    w = ((g["U"][0] - _armpts(g, z_stat_b)[3][0]), (g["U"][1] - _armpts(g, z_stat_b)[3][1]))
    wl = math.hypot(*w)
    w = (w[0] / wl, w[1] / wl)
    anc0 = post_plate(F_eye, 40.0, dU, 2)
    if anc0 is None:
        return None
    zF = zU + w[1] * anc0["a_mm"] / 1000
    h_anc = max(0.0, (zF - zbt) * 1000) + lat_U
    anc = post_plate(F_eye, max(h_anc, 20.0), dU, 2)
    if anc is None:
        return None
    for pl_, dd_ in ((lug, d_fit), (anc, dU)):         # eye-end width (EN 1993-1-8 Table 3.9: 2c + d0); root width = b
        a__, c__ = eye_plate(F_eye / 2, pl_["t_mm"], dd_ + 1.0)
        pl_["b_eye_mm"] = min(pl_["b_mm"], 2 * c__ + dd_ + 1.0)
    Rp = F3 + Fs3 + F_pad                                        # pivot design load: scalar sum (conservative)
    piv = best_pivot(Rp, bt)
    if piv is None:
        return None
    _, d_piv, lr_piv = piv
    u_piv, g_piv = _pivot(d_piv, lr_piv, Rp, bt)
    boss_kg, pin_kg = _pivot_kg(d_piv, lr_piv, bt)
    clevis_kg = SU["clevis_plate_mm"][0] * SU["clevis_plate_mm"][1] * SU["clevis_t_mm"] * 1e-9 * rho_s
    pinlen = lambda d, w_, t: w_ + 2 * (gap + t) + 20.0
    m_pins = sum(math.pi / 4 * d * d * pinlen(d, SU["eye_w_mm"], t) * 1e-9 * rho_s for d, t in ((dM, lug["t_mm"]), (dU, anc["t_mm"])))
    lug["mass_rect_kg"] = lug["mass_kg"]                         # post_plate rectangle (selection metric only)
    lug["y_mm"] = [[y_c - SU["eye_w_mm"] / 2 - gap - lug["t_mm"], y_c - SU["eye_w_mm"] / 2 - gap],
                   [y_c + SU["eye_w_mm"] / 2 + gap, y_c + SU["eye_w_mm"] / 2 + gap + lug["t_mm"]]]
    lug["eye_gap_mm"] = gap
    lug["outline_base_n_mm"] = SU["lug_base_n_mm"]
    lug["mass_kg"] = lug_mass_drawn(lug, g["e"] * 1000, Ra, 0.0, [(a_ - SU["y_arm_mm"], b_ - SU["y_arm_mm"]) for a_, b_ in lug["y_mm"]],
                                    d_fit + 1.0)                 # preliminary (no saddle); re-drawn on the saddle in station_with_additions
    m = dict(arm=arm_mass_drawn(g["L"], arm["od_mm"], arm["t_mm"], boss_kg),
             arm_fittings=LC["arm_fittings_kg"], lug=lug["mass_kg"], spring=spr["mass_kg"], damper=SU["damper_kg"],
             upper_bracket=anc["mass_kg"], pins=m_pins, pivot=pin_kg + clevis_kg, bump_stop=m_pad)
    W_beam = ((80 * hb ** 3 - (80 - 2 * bt) * (hb - 2 * bt) ** 3) / 12) / (hb / 2)
    u_beam = Rp * pitch_w * 1000 / 4 / W_beam / (_fy / SU["gamma_allow"])
    if u_beam > SU["util_max"]:
        return None
    return dict(layout=layout, y_c=y_c, od=od, loads=dict(F3=F3, F_sv=F_sv, F_co=F_co, Fs3=Fs3, tau3=tau3, F_pad=F_pad, Rp=Rp,
                L_spring_3g_mm=L_spring_3g), pins=dict(M=dM, U=dU, d_fit=d_fit, gap=gap), lug=lug, anchor=anc, arm=arm,
                pivot=dict(d=d_piv, lr=lr_piv, u=u_piv, g=g_piv, boss_len_mm=2 * lr_piv * d_piv), pad=dict(D_mm=D_pad, h_mm=h_pad, x_mm=x_pad, F_n=F_pad, r_m=r_bs),
                beam=dict(h_mm=hb, util=u_beam), mass=m, station_kg=sum(m.values()), w_axis=w)


def lc_shapes(g, d, spr, xP, zc):
    """Fixed and moving shapes of one station at wheel height zc (None = fixed only), absolute (x, z)."""
    zp = g["zp"]
    ab = lambda q: (xP + q[0], zp + q[1])
    ya = SU["y_arm_mm"]
    zbt = z_beam_bot + d["beam"]["h_mm"] / 1000
    y_c, od = d["y_c"], d["od"]
    fixed = []
    cw, ch = SU["clevis_plate_mm"][0] / 2000, SU["clevis_plate_mm"][1] / 2000
    # CAD FINDINGS CLOSED: lateral positions as drawn: boss from the beam outer web + clevis gap over the sized boss length, clevis
    # plate one gap further out (was y 160..170 / boss 95..155); clevis support web ahead of the pivot (was a CAD-only part)
    yb0 = SU["edge_mm"] + SU["beam_b_mm"] + SU["clevis_gap_mm"]
    yb1 = yb0 + d["pivot"].get("boss_len_mm", 60.0)
    ycl = (yb1 + SU["clevis_gap_mm"], yb1 + SU["clevis_gap_mm"] + SU["clevis_t_mm"])
    fixed.append(_poly([(xP - cw, zp - ch), (xP + cw, zp - ch), (xP + cw, zp + ch), (xP - cw, zp + ch)], ycl[0], ycl[1], "clevis", False))
    wt = SU["clevis_web_t_mm"] / 1000
    zw1 = max(zp + ch, zbt)              # the web runs up to the beam top (joins the upper-bracket post where they meet in x)
    fixed.append(_poly([(xP + cw, zp - ch), (xP + cw + wt, zp - ch), (xP + cw + wt, zw1), (xP + cw, zw1)],
                       SU["edge_mm"] + SU["beam_b_mm"], ycl[1], "clevis_web", False))
    bo = (d["pivot"]["d"] + 2 * SU["bush_wall_mm"] + 2 * SU["boss_wall_mm"]) / 2000
    fixed.append(_cap((xP, zp), (xP, zp), bo, yb0, yb1, "arm_boss", False))
    # upper bracket: head from 20 mm on the spring side of U to the far edge a beyond U along the coil-over axis (static), width b;
    # post from the head's far end down to the beam top (if above it)
    an = d["anchor"]
    U_ = ab(g["U"]); w = d["w_axis"]
    hw = an["b_eye_mm"] / 2000          # head: eye-end width; post root at the beam: full width b
    hb_ = an["b_mm"] / 2000
    p0 = (U_[0] - w[0] * 0.020, U_[1] - w[1] * 0.020)
    p1 = (U_[0] + w[0] * an["a_mm"] / 1000, U_[1] + w[1] * an["a_mm"] / 1000)
    yh0 = y_c - SU["eye_w_mm"] / 2 - SU["eye_gap_mm"] - an["t_mm"]
    yh1 = y_c + SU["eye_w_mm"] / 2 + SU["eye_gap_mm"] + an["t_mm"]
    if d["layout"] == "plane":
        yh0 = SU["edge_mm"] + SU["beam_b_mm"]
    # block_bc convention: the bracket reaches 20 mm (eye radius) on the spring side of the eye; modelled as a round eye end (cap
    # r 20 mm about U, rotation-invariant) plus the plate body from U away from the spring (static axis), half-width = eye width / 2
    fixed.append(_cap(U_, U_, SU["eye_r_m"], yh0, yh1, "anchor", False))
    fixed.append(_rect(U_, p1, hw, yh0, yh1, "anchor_body", False))
    if p1[1] > zbt + 1e-6:
        yp0, yp1 = (SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"]) if d["layout"] == "plane" else (yh0, yh1)
        fixed.append(_poly([(p1[0] - hb_, zbt), (p1[0] + hb_, zbt), (p1[0] + hw, p1[1]), (p1[0] - hw, p1[1])], yp0, yp1, "anchor_post", False))
    if zc is None:
        return fixed, []
    th, u, n, M_, W_ = _armpts(g, zc)
    mv = []
    Ra = d["arm"]["od_mm"] / 2000
    a_end = g["L"] + Ra                  # CAD FINDINGS CLOSED: tube to od/2 past the wheel centre as drawn (was L - 22.5 mm)
    a0 = SU["arm_tube_start_m"]
    mv.append(_rect(ab((a0 * u[0], a0 * u[1])), ab((a_end * u[0], a_end * u[1])), Ra,
                    ya - d["arm"]["od_mm"] / 2, ya + d["arm"]["od_mm"] / 2, "arm", True))
    sd = d.get("saddle")
    if sd:                               # CAD FINDINGS CLOSED: saddle / doubler (half shell on the arm top) in the clearance model
        s0, s1, rs = g["a"] - sd["l_mm"] / 2000, g["a"] + sd["l_mm"] / 2000, Ra + sd["t_mm"] / 1000
        mv.append(_poly([ab((s0 * u[0], s0 * u[1])), ab((s1 * u[0], s1 * u[1])), ab((s1 * u[0] + rs * n[0], s1 * u[1] + rs * n[1])),
                         ab((s0 * u[0] + rs * n[0], s0 * u[1] + rs * n[1]))], ya - rs * 1000, ya + rs * 1000, "saddle", True))
    lw = d["lug"]["b_eye_mm"] / 2000     # eye end; the root on the tube is b wide (trapezoid)
    lb = d["lug"]["b_mm"] / 2000
    base = ab((g["a"] * u[0] + Ra * n[0], g["a"] * u[1] + Ra * n[1]))
    Mab = ab(M_)
    yl0, yl1 = y_c - SU["eye_w_mm"] / 2 - SU["eye_gap_mm"] - d["lug"]["t_mm"], y_c + SU["eye_w_mm"] / 2 + SU["eye_gap_mm"] + d["lug"]["t_mm"]
    if d["layout"] == "plane":
        # lug: round eye end (r 20 mm about M) + plate tapering from the root width b. CAD FINDINGS CLOSED: the drawn outline - the
        # trapezoid runs from b at n = lug_base_n to 2 x eye_r at the eye (n = e) and is cut by the arm tube / saddle outer cylinder;
        # in side view its lowest edge is the cut at the plate face farthest from the arm axis (was: b wide at the tube surface)
        e20 = SU["eye_r_m"]
        Rc = Ra * 1000 + (d["saddle"]["t_mm"] if d.get("saddle") else 0.0)
        dyf = max(abs(yy - ya) for pl_ in d["lug"]["y_mm"] for yy in pl_)
        n0, e_mm, b_mm = SU["lug_base_n_mm"], g["e"] * 1000, d["lug"]["b_mm"]
        nb = max(n0, math.sqrt(max(0.0, Rc * Rc - dyf * dyf)))
        wb = (b_mm + (2 * e20 * 1000 - b_mm) * (nb - n0) / (e_mm - n0)) / 2000
        base2 = ab((g["a"] * u[0] + nb / 1000 * n[0], g["a"] * u[1] + nb / 1000 * n[1]))
        mv.append(_poly([(base2[0] - wb * u[0], base2[1] - wb * u[1]), (base2[0] + wb * u[0], base2[1] + wb * u[1]),
                         (Mab[0] + e20 * u[0], Mab[1] + e20 * u[1]), (Mab[0] - e20 * u[0], Mab[1] - e20 * u[1])], yl0, yl1, "lug_body", True))
        mv.append(_cap(Mab, Mab, e20, yl0, yl1, "lug", True))
    else:
        mv.append(_poly([(base[0] - lb * u[0], base[1] - lb * u[1]), (base[0] + lb * u[0], base[1] + lb * u[1]),
                         (Mab[0] + lw * u[0], Mab[1] + lw * u[1]), (Mab[0] - lw * u[0], Mab[1] - lw * u[1])], 105.0, ya, "lug", True))   # riser
        mv.append(_cap(Mab, Mab, lw, yl0, 105.0, "lug_x", True))                                        # crossbar over the beam
    lco = math.hypot(U_[0] - Mab[0], U_[1] - Mab[1])
    wx, wz = (U_[0] - Mab[0]) / lco, (U_[1] - Mab[1]) / lco
    s_ = SU["seat_allow_m"] / 2
    mv.append(_rect((Mab[0] + wx * s_, Mab[1] + wz * s_), (U_[0] - wx * s_, U_[1] - wz * s_), od / 2000, y_c - od / 2, y_c + od / 2,
                    "spring", True))
    # CAD FINDINGS CLOSED: coil-over ends as drawn: eye housing (r eye_r, eye width), collar (d 26) from the eye to the seat, seat
    # disc (spring OD, seat_t) - lower ends move with the arm, upper ends rotate about U; checked by the 15 mm rule against everything
    # except the parts on their own pin (eye-to-plate axial gap and seat back face to the plate eye end: reported specials)
    rE, tS, rC = SU["eye_r_m"], SU["seat_t_mm"] / 1000, SU["collar_d_mm"] / 2000
    for E_, sg, tg in ((Mab, 1.0, "lo"), (U_, -1.0, "up")):
        dx_, dz_ = sg * wx, sg * wz
        pt = lambda t_: (E_[0] + dx_ * t_, E_[1] + dz_ * t_)
        mv.append(_cap(E_, E_, rE, y_c - SU["eye_w_mm"] / 2, y_c + SU["eye_w_mm"] / 2, "eye_" + tg, True))
        mv.append(_rect(pt(rE - 0.001), pt(s_ - tS), rC, y_c - rC * 1000, y_c + rC * 1000, "collar_" + tg, True))
        mv.append(_rect(pt(s_ - tS), pt(s_), od / 2000, y_c - od / 2, y_c + od / 2, "seat_" + tg, True))
    return fixed, mv


_JOINT.update({frozenset(x) for x in (("arm", "lug"), ("arm", "lug_x"), ("lug", "lug_x"), ("lug", "arm_boss"), ("lug_x", "arm_boss"),
                                       ("spring", "lug"), ("spring", "lug_x"), ("anchor", "anchor_post"),
                                       ("anchor", "anchor_body"), ("anchor_body", "anchor_post"),
                                       ("arm", "lug_body"), ("lug", "lug_body"), ("lug_body", "arm_boss"))})
_JOINT.discard(frozenset(("spring", "lug")))      # lower seat to lug eye end: 35 - 20 = 15 mm by construction, rotation-invariant
# CAD FINDINGS CLOSED: the coil-over unit (eyes, collars, seats, spring) is one moving body per end pair (internal, not checked);
# the saddle is welded to the arm and carries the lug; the clevis support web is welded to the beam and the clevis plate
_CO = ("eye_lo", "collar_lo", "seat_lo", "spring", "seat_up", "collar_up", "eye_up")
_JOINT.update({frozenset((a_, b_)) for i_, a_ in enumerate(_CO) for b_ in _CO[i_ + 1:]})
_JOINT.update({frozenset(x) for x in (("saddle", "arm"), ("saddle", "lug"), ("saddle", "lug_body"), ("clevis_web", "clevis"),
                                       ("clevis_web", "arm_boss"))})
# parts on the same pin: reported, not under the side-view rule (the axial gap is the lateral 5 mm joint rule, by construction)
_SPECIAL = {}
for _a in ("eye_lo", "collar_lo"):
    for _b in ("lug", "lug_body"):
        _SPECIAL[frozenset((_a, _b))] = "eye_axial_lower"
for _b in ("lug", "lug_body"):
    _SPECIAL[frozenset(("seat_lo", _b))] = "eye_end_lower"
for _a in ("eye_up", "collar_up"):
    for _b in ("anchor", "anchor_body", "ub_eye", "ub_clevis"):
        _SPECIAL[frozenset((_a, _b))] = "eye_axial_upper"
for _b in ("anchor", "anchor_body", "ub_eye", "ub_clevis"):
    _SPECIAL[frozenset(("seat_up", _b))] = "eye_end_upper"


def lc_clear(g, d, spr, R_boss=0.08, coarse=False, stations=(0, 1, 2, 3, 4), extra_3g=False):
    L, zp = g["L"], g["zp"]
    hb = d["beam"]["h_mm"]
    xP = [XS[i] + L * math.cos(_theta(L, zp, z_ride)) for i in range(5)]
    beam_sh, bm = frame_beam(hb, L, zp)
    ext = extensions(bm, R_boss)
    # stricter than block_bc (its extension models only the outer half of each axle boss and no stub axle): full boss ring
    # (R_boss, y 10..90) and the stub axle crossing from the extension web to the idler / sprocket in the wheel plane
    # (ASSUMED OD 80 mm, y 90..270), at the idler (front) and the sprocket (rear)
    for sx in (1, -1):
        _xa = x_idf if sx > 0 else -x_sp
        ext = ext + [_cap((_xa, z_id), (_xa, z_id), R_boss, SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"], "boss_ring", False),
                     _cap((_xa, z_id), (_xa, z_id), LC["stub_axle_r_m"], SU["edge_mm"] + SU["beam_b_mm"], 270.0, "stub_axle", False)]
    zl = ZCHK if not coarse else [z_free, z_stat_b, z_stop]     # block_bc state set (rebound .. bump stop); z_3g reported separately
    if extra_3g:
        zl = [z_3g]
    wx_stop = [_wheel_x(L, zp, xP[i], z_stop) for i in range(5)]
    poly_all = band_poly([(wx_stop[i], z_stop) for i in range(5)])
    worst = dict(band=(9.9, ""), move=(9.9, ""))
    per = collections.defaultdict(lambda: 9.9)

    def upd(k, v, tag, st):
        per[(k, st)] = min(per[(k, st)], v)
        if v < worst[k][0]:
            worst[k] = (v, tag)
    for sh in beam_sh + ext:
        upd("band", band_clear(sh, poly_all), sh["tag"], 0)
    fx = {i: lc_shapes(g, d, spr, xP[i], None)[0] for i in range(5)}
    for i in stations:
        for sh in fx[i]:
            upd("band", band_clear(sh, poly_all), "st%d %s" % (i + 1, sh["tag"]), i + 1)
    mvs = {}
    for i in range(5):
        for zc in set(zl + [z_free, z_ride, z_stop]):
            mvs[(i, zc)] = lc_shapes(g, d, spr, xP[i], zc)[1]
    for i in stations:
        for zc in zl:
            mv = mvs[(i, zc)]
            st = _armpts(g, zc)
            wh = [(wx_stop[j], z_stop) for j in range(5)]
            wh[i] = (xP[i] + st[4][0], zp + st[4][1])
            poly = band_poly(wh)
            for sh in mv:
                upd("band", band_clear(sh, poly), "st%d %s z%.3f" % (i + 1, sh["tag"], zc), i + 1)
            others = fx[i] + beam_sh + ext
            for j in range(5):
                if j != i:
                    others = others + fx[j]
            for a_i, a in enumerate(mv):
                for b in others:
                    v = _pair_ok(a, b, 0)
                    if v is not None:
                        upd("move", v, "st%d %s/%s z%.3f" % (i + 1, a["tag"], b["tag"], zc), i + 1)
                for b in mv[a_i + 1:]:
                    v = _pair_ok(a, b, 0)
                    if v is not None:
                        upd("move", v, "st%d %s/%s z%.3f" % (i + 1, a["tag"], b["tag"], zc), i + 1)
            for j in (i - 1, i + 1):
                if 0 <= j < 5:
                    for zn in (z_free, z_ride, z_stop):
                        for a in mv:
                            for b in mvs[(j, zn)]:
                                v = _pair_ok(a, dict(b, own=1), 0)
                                if v is not None:
                                    upd("move", v, "st%d %s / st%d %s" % (i + 1, a["tag"], j + 1, b["tag"]), i + 1)
    worst["per_station"] = {k: round(v, 4) for k, v in per.items()}
    return worst


def lc_viol(w):
    return max(0.0, SU["clear_band_m"] - w["band"][0]) + max(0.0, SU["clear_move_m"] - w["move"][0])


# ======== (3) additions ========
# Additions to the study's option-1 station (executed after harness2.py; uses its namespace): saddle/doubler under the arm
# lug, real upper bracket (clevis plates + transverse outrigger + post on the beam top, 3D actions), external bump stop placed
# over the arm and checked in the clearance model, spherical plain bearings in both coil-over eyes, spring buckling at 3 g.
# Utilisation limit 0.8 throughout (model convention), gamma_M5 = 1.0. Formulas of EN 1993-1-8 chapter 7 are implemented as
# written below; they must be verified against the standard text in the doc pass (stated, not hidden).

AD = dict(
    util_max=0.8, gM5=1.0, E=210000.0,
    saddle_t_cat_mm=[4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0], saddle_l_cat_mm=[float(x) for x in range(60, 310, 10)],
    shs_cat=[(40.0, 3.0), (40.0, 4.0), (50.0, 3.0), (50.0, 4.0), (50.0, 5.0), (60.0, 4.0), (60.0, 5.0), (70.0, 4.0), (70.0, 5.0),
             (80.0, 4.0), (80.0, 5.0), (80.0, 6.3), (90.0, 5.0), (100.0, 5.0), (100.0, 6.3)],
    post_bx_cat_mm=[40.0, 50.0, 60.0, 80.0, 100.0, 120.0], post_t_cat_mm=[3.0, 4.0, 5.0, 6.3, 8.0],
    post_by_mm=80.0,                  # post width across the beam = beam width (beta = 1: load into the beam webs)
    clevis_t_cat_mm=[5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0],
    weld_throats_mm=[3.0, 4.0, 5.0, 6.0, 8.0],
    # spherical plain bearings, SKF steel/steel GE..ES (SKF catalogue table): d, D, B, C kN, C0 kN, mass kg, tilt deg
    bearings=[("GE 12 E", 12.0, 22.0, 10.0, 10.8, 54.0, 0.017, 10.0), ("GE 15 ES", 15.0, 26.0, 12.0, 17.0, 85.0, 0.032, 8.0),
              ("GE 17 ES", 17.0, 30.0, 14.0, 21.2, 106.0, 0.050, 10.0), ("GE 20 ES", 20.0, 35.0, 16.0, 30.0, 146.0, 0.065, 9.0),
              ("GE 25 ES", 25.0, 42.0, 20.0, 48.0, 240.0, 0.12, 7.0)],
    bearing_url="https://www.ignera.lt/image/catalog/product/skf-plain-spherical-bearings-catalogue.pdf (SKF spherical plain "
                "bearings catalogue, GE..ES table); GE 20 ES C0 146 kN also https://uk.rs-online.com/web/p/plain-bearings/2176700",
    bearing_s0=2.0,                   # ASSUMED static safety C0 / P0 >= 2 (no SKF value found in the extracted text)
    eye_wall_min_mm=5.0,              # ASSUMED damper eye ring wall around the bearing outer ring (eye radius 20 mm, study)
    misalign_req_deg=2.0,             # ASSUMED misalignment demand (lateral tolerance, frame twist)
    pad_rbs_cat_m=None,               # set from the arm length
    pad_crossbar_clear_mm=5.0,        # pad holder plate under the crossbar (thickness)
    pad_holder_t_mm=6.0,
    combo_max=12,                     # CAD FINDINGS CLOSED: saddle / upper-bracket pairs tried for the clearance (total-mass order)
)


def _shs(a, t):
    A_ = a * a - (a - 2 * t) ** 2
    I_ = (a ** 4 - (a - 2 * t) ** 4) / 12
    Am = (a - t) ** 2
    return A_, I_ / (a / 2), Am


def _rhs(bx, by, t):
    A_ = bx * by - (bx - 2 * t) * (by - 2 * t)
    Ix = (bx * by ** 3 - (bx - 2 * t) * (by - 2 * t) ** 3) / 12     # about x (depth along y)
    Iy = (by * bx ** 3 - (by - 2 * t) * (bx - 2 * t) ** 3) / 12     # about y (depth along x)
    Am = (bx - t) * (by - t)
    return A_, Ix / (by / 2), Iy / (bx / 2), Am


def _vm(sig, tau):
    return math.sqrt(sig * sig + 3 * tau * tau)


ALLOW = AD["util_max"] * _fy / SU["gamma_allow"]      # 0.8 x fy / 1.5 (member convention of the model)


def eye_forces(g, K, F_eye):
    """Per state (ZS + z_3g): unit coil-over axis w (lower eye -> upper eye), arm u, n, and the lug load components
    (spring in compression pushes the lower eye away from U: F on the lug = -F w)."""
    out = []
    for zc in ZS + [z_3g]:
        th, u, n, M_, W_ = _armpts(g, zc)
        wx, wz = g["U"][0] - M_[0], g["U"][1] - M_[1]
        l_ = math.hypot(wx, wz); w = (wx / l_, wz / l_)
        Fpar = -F_eye * (w[0] * u[0] + w[1] * u[1])         # along the arm (+ towards the wheel)
        Fn = -F_eye * (w[0] * n[0] + w[1] * n[1])           # normal (+ = away from the tube, tension on the lug)
        out.append(dict(z=zc, w=w, u=u, n=n, th=th, Fpar=Fpar, Fn=Fn))
    return out


def saddle_design(g, d, F_eye, efs, all_=False):
    """Saddle (half-shell doubler) welded on the arm tube under the lug. Checks per state, worst taken:
    (1) lug on saddle: EN 1993-1-8 Table 7.3 longitudinal plate on a CHS, chord plastification with the saddle thickness as the
        chord wall (CIDECT collar-plate approach, ASSUMED applicable): N_Rd = 5 k_p fy t_s^2 (1 + 0.25 eta), eta = b_lug / d0,
        M_Rd = b_lug N_Rd; N/N_Rd + M/M_Rd <= 0.8; punching (lug base line load) N/b + 6 M / b^2 <= 2 t_s fy / (sqrt 3 gM5) x 0.8;
    (2) saddle on the tube wall t0 over the saddle length l_s: same formulas with t0 and eta = l_s / d0; line load per unit length
        N/l_s + 6 M / l_s^2 <= 0.8 x 2 t0 fy / sqrt 3 (punching of the tube wall at the saddle edges).
    k_p = 1 - 0.3 n_p (1 + n_p) (n_p > 0, chord compression), n_p = sigma(arm, at the lug) / fy, sigma = M_arm / W + N / A."""
    arm = d["arm"]; d0 = arm["od_mm"]; t0 = arm["t_mm"]
    A_, I_, W_ = _chs(d0, t0)
    b_lug = d["lug"]["b_mm"]; h_lug = d["lug"]["h_mm"]
    # arm stress at the lug location at 3 g (cantilever from the wheel side: M = F3 (L - a) cos th) + axial share of the eye force
    M_arm = F3 * (g["L"] - g["a"]) * 1000 * max(math.cos(e["th"]) for e in efs)
    sig_p = M_arm / W_ + max(abs(e["Fpar"]) for e in efs) / A_
    n_p = sig_p / _fy
    k_p = max(0.0, 1 - 0.3 * n_p * (1 + n_p)) if n_p > 0 else 1.0
    worst = None
    best = None
    allc = []
    for ts in AD["saddle_t_cat_mm"]:
        for ls in AD["saddle_l_cat_mm"]:
            if ls < b_lug + 2 * 20.0:
                continue
            u1 = u2 = u3 = u4 = 0.0
            for e in efs:
                N = abs(e["Fn"]); M = abs(e["Fpar"]) * h_lug
                npl = d["lug"]["n"]                                         # lug plates (pair): each carries half
                NRd1 = 5 * k_p * _fy * ts ** 2 * (1 + 0.25 * b_lug / d0) / AD["gM5"]
                u1 = max(u1, (N / npl) / NRd1 + (M / npl) / (b_lug * NRd1))
                u2 = max(u2, ((N / npl) / b_lug + 6 * (M / npl) / b_lug ** 2) / (2 * ts * _fy / math.sqrt(3) / AD["gM5"]))
                M2 = M + abs(e["Fpar"]) * ts                               # lever to the saddle-tube interface
                NRd2 = 5 * k_p * _fy * t0 ** 2 * (1 + 0.25 * ls / d0) / AD["gM5"]
                u3 = max(u3, N / NRd2 + M2 / (ls * NRd2))
                u4 = max(u4, (N / ls + 6 * M2 / ls ** 2) / (2 * t0 * _fy / math.sqrt(3) / AD["gM5"]))
            if max(u1, u2, u3, u4) <= AD["util_max"] + 1e-12:
                r_m = d0 / 2 + ts / 2
                m = math.pi * r_m * ts * ls * 1e-9 * rho_s
                c_ = dict(t_mm=ts, l_mm=ls, arc_deg=180.0, mass_kg=m, util_lug_on_saddle=u1, util_lug_punching=u2,
                          util_saddle_on_tube=u3, util_tube_punching=u4, k_p=k_p, n_p=n_p, chord_d0_mm=d0, chord_t0_mm=t0,
                          b_lug_mm=b_lug, h_lug_mm=h_lug)
                allc.append(c_)
                if best is None or m < best["mass_kg"] - 1e-12:
                    best = c_
    # also report the unreinforced tube for the record
    u_bare = 0.0
    for e in efs:
        N = abs(e["Fn"]); M = abs(e["Fpar"]) * h_lug
        NRd = 5 * k_p * _fy * t0 ** 2 * (1 + 0.25 * b_lug / d0)
        npl = d["lug"]["n"]
        u_bare = max(u_bare, (N / npl) / NRd + (M / npl) / (b_lug * NRd), ((N / npl) / b_lug + 6 * (M / npl) / b_lug ** 2) / (2 * t0 * _fy / math.sqrt(3)))
    if best is not None:
        for c_ in allc:
            c_["util_without_saddle"] = u_bare
    if all_:
        return sorted(allc, key=lambda c_: (round(c_["mass_kg"], 9), c_["t_mm"]))
    return best


def weld_group_rect(bx, by, a):
    """Fillet all round a bx x by footprint, throat a (mm): area, W about x (depth by), W about y (depth bx), polar-like A_m."""
    A_ = 2 * (bx + by) * a
    Ix = 2 * (bx * a * (by / 2) ** 2) + 2 * (a * by ** 3 / 12)
    Iy = 2 * (by * a * (bx / 2) ** 2) + 2 * (a * bx ** 3 / 12)
    return A_, Ix / (by / 2), Iy / (bx / 2), bx * by


def _rhs_chord_joint(N, Mip, Mop, h1, b0=SU["beam_b_mm"], t0=SU["beam_t_mm"], h0=None, n_chord=0.0):
    """EN 1993-1-8 RHS T-joint, beta = 1.0 (brace width = chord width), chord side-wall failure (as implemented):
    N_Rd = k_n f_b t0 (2 h1 + 10 t0) / gM5 (theta 90), f_b = chi fy0 (curve a, lambda = 3.46 (h0/t0 - 2) / (pi sqrt(E/fy0)));
    M_ip,Rd = 0.5 fy0 t0 (h1 + 5 t0)^2 / gM5; M_op,Rd = fy0 t0 (b0 - t0)(h1 + 5 t0) / gM5; interaction N/NRd + Mip/MipRd + Mop/MopRd."""
    lam = 3.46 * (h0 / t0 - 2) / (math.pi * math.sqrt(AD["E"] / _fy))
    ph = 0.5 * (1 + 0.21 * (lam - 0.2) + lam * lam)
    chi = min(1.0, 1 / (ph + math.sqrt(max(ph * ph - lam * lam, 0.0))))
    kn = 1.0 if n_chord <= 0 else min(1.0, 1.3 - 0.4 * n_chord / 1.0)
    NRd = kn * chi * _fy * t0 * (2 * h1 + 10 * t0) / AD["gM5"]
    MipRd = 0.5 * _fy * t0 * (h1 + 5 * t0) ** 2 / AD["gM5"]
    MopRd = _fy * t0 * (b0 - t0) * (h1 + 5 * t0) / AD["gM5"]
    return abs(N) / NRd + abs(Mip) / MipRd + abs(Mop) / MopRd, dict(chi=chi, lambda_=lam, NRd=NRd, MipRd=MipRd, MopRd=MopRd)


def post_on_beam(F_list, x_root, z_root, y_root, h_post_mm, hb, tag):
    """Lightest RHS post (b_x along x, 80 across) on the beam top + fillet weld + beam joint for a list of (point (x, y, z) m,
    force (Fx, Fz) N). Returns dict or None."""
    best = None
    for bx in AD["post_bx_cat_mm"]:
        for tp in AD["post_t_cat_mm"]:
            if tp >= bx / 2:
                continue
            A_, Wx, Wy, Am = _rhs(bx, AD["post_by_mm"], tp)
            u_m = 0.0; acts = None; u_w = None; u_j = 0.0
            for (px, py, pz), (Fx, Fz) in F_list:
                rx, ry, rz = (px - x_root) * 1000, (py - y_root) * 1000, (pz - z_root) * 1000
                Mx, My, Mz = ry * Fz, rz * Fx - rx * Fz, -ry * Fx
                sig = abs(Fz) / A_ + abs(Mx) / Wx + abs(My) / Wy
                tau = abs(Mz) / (2 * Am * tp) + math.hypot(Fx, 0.0) / (A_ / 2)
                u_m = max(u_m, _vm(sig, tau) / ALLOW)
                acts = acts if acts and acts["u"] >= _vm(sig, tau) / ALLOW else dict(u=_vm(sig, tau) / ALLOW, N=Fz, Mx=Mx, My=My, Mz=Mz, V=Fx)
                uj, jd = _rhs_chord_joint(Fz, My, Mx, bx, h0=hb, n_chord=0.36)
                u_j = max(u_j, uj)
            if u_m > AD["util_max"] + 1e-12 or u_j > AD["util_max"] + 1e-12:
                continue
            aw_sel = None
            for aw in AD["weld_throats_mm"]:
                if aw > 0.7 * tp + 1e-9:
                    break
                Aw, Wwx, Wwy, Amw = weld_group_rect(bx, AD["post_by_mm"], aw)
                uw = 0.0
                for (px, py, pz), (Fx, Fz) in F_list:
                    rx, ry, rz = (px - x_root) * 1000, (py - y_root) * 1000, (pz - z_root) * 1000
                    Mx, My, Mz = ry * Fz, rz * Fx - rx * Fz, -ry * Fx
                    sw = abs(Fz) / Aw + abs(Mx) / Wwx + abs(My) / Wwy
                    tw = abs(Mz) / (2 * Amw * aw) + abs(Fx) / Aw
                    uw = max(uw, weld_u(sw, tw))
                if uw <= AD["util_max"] + 1e-12:
                    aw_sel = (aw, uw)
                    break
            if aw_sel is None:
                continue
            m = A_ * h_post_mm * 1e-9 * rho_s
            if best is None or m < best["mass_kg"] - 1e-12:
                best = dict(tag=tag, bx_mm=bx, by_mm=AD["post_by_mm"], t_mm=tp, h_mm=h_post_mm, util=u_m, joint_util=u_j,
                            weld_throat_mm=aw_sel[0], weld_util=aw_sel[1], mass_kg=m, governing=acts)
    return best


def outrigger_design(F_list, y_root, y_end, s_lever_list):
    """Lightest SHS outrigger (axis along y) from the post face (y_root) to y_end; loads (y_load, F, lever for torsion)."""
    best = None
    for a, t in AD["shs_cat"]:
        A_, W_, Am = _shs(a, t)
        u = 0.0
        for (yl, F), s_ in zip(F_list, s_lever_list):
            M = F * (yl - y_root) * 1000
            T = F * s_ * 1000
            u = max(u, _vm(M / W_, T / (2 * Am * t) + F / (A_ / 2)) / ALLOW)
        if u <= AD["util_max"] + 1e-12:
            m = A_ * (y_end - y_root) * 1000 * 1e-9 * rho_s
            if best is None or m < best["mass_kg"] - 1e-12:
                best = dict(a_mm=a, t_mm=t, util=u, len_mm=(y_end - y_root) * 1000, mass_kg=m)
    return best


def bearing_select(F_eye, d_pin_min):
    for nm, dB, DB, B, C, C0, kg, tilt in AD["bearings"]:
        if dB + 1e-9 < d_pin_min:
            continue
        ok_fit = DB + 2 * AD["eye_wall_min_mm"] <= 2 * SU["eye_r_m"] * 1000 + 1e-9
        ok_C0 = C0 * 1000 / AD["bearing_s0"] >= F_eye
        if ok_C0:
            return dict(name=nm, d_mm=dB, D_mm=DB, B_mm=B, C_kn=C, C0_kn=C0, mass_kg=kg, tilt_deg=tilt, P0_over_C0=F_eye / (C0 * 1000),
                        s0=C0 * 1000 / F_eye, fits_eye_r20=ok_fit, tilt_ok=tilt >= AD["misalign_req_deg"], P_over_C=F_eye / (C * 1000))
    return None


def upper_bracket(g, d, K, F_eye, hb, xP_rel=0.0, all_=False):
    """Real upper bracket. Frame: station (pivot at origin). Clevis plates (pair, x-z planes) around the eye at U; transverse SHS
    outrigger (axis along y) at U + s w_static on the side away from the spring; RHS post (80 across the beam) from the beam top to
    the outrigger. Force on the bracket = F_eye along +w(z) for every state (the spring pushes U away from the lower eye)."""
    efs = eye_forces(g, K, F_eye)
    w0 = d["w_axis"]                                  # static axis (lower eye -> U)
    zbt = z_beam_bot + hb / 1000 - g["zp"]            # beam top rel. pivot
    y_c = d["y_c"]
    dU = d["pins"]["U"]
    best = None
    gap = SU["eye_gap_mm"]
    allc = []
    for tc in AD["clevis_t_cat_mm"]:
        a_c, c_c = eye_plate(F_eye / 2, tc, dU + 1.0)
        b_c = 2 * c_c + dU + 1.0
        yh0 = y_c - SU["eye_w_mm"] / 2 - gap - tc
        yh1 = y_c + SU["eye_w_mm"] / 2 + gap + tc
        if yh0 < SU["edge_mm"] + SU["beam_b_mm"] + 5.0:
            continue
        pu_ = pin_utils(F_eye, SU["eye_w_mm"], tc, gap, dU)        # CAD FINDINGS CLOSED: pin at the bore with a = clevis t, c = 5 mm
        if max(v_ for k_, v_ in pu_.items() if k_ in ("shear", "bending", "combined", "bearing_plates", "bearing_inner")) > SU["util_max"] + 1e-12:
            continue
        r_end = max(SU["eye_r_m"] * 1000, c_c + (dU + 1.0) / 2)
        for a_o, t_o in AD["shs_cat"]:
            s = max(a_c, SU["eye_r_m"] * 1000) / 1000 + a_o / 2000 + 0.002     # pin centre to the outrigger axis (study minimum)
            # CAD FINDINGS CLOSED (owner decision 2): the SHS outrigger is axis-aligned (faces along x and z, as drawn), not square to
            # the coil-over axis; s grows until the coil-over eye housing (radius eye_r about U) clears the SHS by the 15 mm moving rule
            while math.hypot(max(0.0, s * abs(w0[0]) - a_o / 2000), max(0.0, s * abs(w0[1]) - a_o / 2000)) < SU["eye_r_m"] + SU["clear_move_m"] - 1e-12:
                s = round(s + 0.0005, 4)
            O = (g["U"][0] + s * w0[0], g["U"][1] + s * w0[1])
            # clevis plates: per plate F/2 at the pin, lever s to the outrigger axis; in-plane bending from the force rotation
            u_c = 0.0
            tors = []
            for e in efs:
                cosd = e["w"][0] * w0[0] + e["w"][1] * w0[1]
                sind = math.sqrt(max(0.0, 1 - cosd * cosd))
                sig = (F_eye / 2) * cosd / (tc * b_c) + 6 * (F_eye / 2) * sind * (s * 1000 - a_o / 2) / (tc * b_c ** 2)
                u_c = max(u_c, abs(sig) / ALLOW)
                tors.append(s * sind)
            if u_c > AD["util_max"] + 1e-12:
                continue
            yr = (SU["edge_mm"] + SU["beam_b_mm"]) / 1000
            orr = outrigger_design([(y_c / 1000, F_eye)] * len(efs), yr, yh1 / 1000, tors)
            if orr is None or orr["a_mm"] != a_o or orr["t_mm"] != t_o:
                if orr is None:
                    continue
                # outrigger section must be the one assumed for the axis position: require exact match
                A_, W_, Am = _shs(a_o, t_o)
                u_o = max(_vm(F_eye * (y_c - (SU["edge_mm"] + SU["beam_b_mm"])) / W_, F_eye * tt * 1000 / (2 * Am * t_o) + F_eye / (A_ / 2)) / ALLOW for tt in tors)
                if u_o > AD["util_max"] + 1e-12:
                    continue
                orr = dict(a_mm=a_o, t_mm=t_o, util=u_o, len_mm=yh1 - (SU["edge_mm"] + SU["beam_b_mm"]),
                           mass_kg=A_ * (yh1 - (SU["edge_mm"] + SU["beam_b_mm"])) * 1e-9 * rho_s)
            z_top_post = O[1] + a_o / 2000
            h_post = (z_top_post - zbt) * 1000
            if h_post < 20.0:
                continue
            Fl = [((g["U"][0], y_c / 1000, g["U"][1]), (F_eye * e["w"][0], F_eye * e["w"][1])) for e in efs]
            post = post_on_beam(Fl, O[0], zbt, (SU["edge_mm"] + SU["beam_b_mm"] / 2) / 1000, h_post, hb, "upper post")
            if post is None:
                continue
            A_cl = clevis_plate_area_drawn((g["U"][0] * 1000, g["U"][1] * 1000), (O[0] * 1000, O[1] * 1000), r_end, b_c, a_o, dU + 1.0)
            m_cl = 2 * tc * A_cl * 1e-9 * rho_s                       # CAD FINDINGS CLOSED: drawn plates (was 2 t b (s + a))
            m = m_cl + orr["mass_kg"] + post["mass_kg"]
            dEye = math.hypot(max(0.0, s * abs(w0[0]) - a_o / 2000), max(0.0, s * abs(w0[1]) - a_o / 2000)) - SU["eye_r_m"]
            if True:
                cand = dict(clevis=dict(t_mm=tc, b_mm=b_c, a_mm=a_c, c_mm=c_c, len_mm=s * 1000 + a_c, util=u_c, mass_kg=m_cl, y_mm=[yh0, yh1],
                                        end_r_mm=r_end, area_drawn_mm2=A_cl, mass_basis="2 drawn plates: eye end r %.1f to the outrigger, "
                                        "minus the SHS overlap and the pin hole" % r_end, pin_at_bore=pu_, eye_gap_mm=gap,
                                        eye_to_outrigger_mm=dEye * 1000),
                            outrigger=dict(orr, axis_rel_pivot_m=[round(O[0], 4), round(O[1], 4)], s_m=s, y_mm=[SU["edge_mm"] + SU["beam_b_mm"], yh1]),
                            post=dict(post, x_rel_pivot_m=round(O[0], 4), z_top_rel_pivot_m=round(z_top_post, 4)), mass_kg=m)
                allc.append(cand)
                if best is None or m < best["mass_kg"] - 1e-12:
                    best = cand
    if all_:
        return sorted(allc, key=lambda c_: round(c_["mass_kg"], 9))
    return best


def bump_stop(g, d, K, spr, hb, r_bs):
    """External bump stop: MCU pad (axis normal to the arm at the bump stop) contacting the arm top at r_bs from the pivot exactly
    at z_stop; pad holder + transverse SHS crossbar over the arm plane + RHS post on the beam top (y 10..90). Pad force at 3 g from
    moment equilibrium about the pivot: F_pad r_bs = (F3 - F_spring,3g MR_3g) L cos th_3g."""
    th3, thS = _theta(g["L"], g["zp"], z_3g), _theta(g["L"], g["zp"], z_stop)
    l3 = lc_len(g, z_3g); Fs3 = K["ks"] * (K["l_reb"] - l3); MR3 = lc_mr(g, z_3g)
    F_pad = max(0.0, (F3 - Fs3 * MR3) * g["L"] * math.cos(th3) / r_bs)
    x_pad = r_bs * abs(thS - th3) * 1000
    h_pad = math.ceil(x_pad / SU["bs_eps_max"])
    D_pad = max(SU["bs_D_min_mm"], math.ceil(math.sqrt(4 * F_pad / SU["bs_sigma_max_mpa"] / math.pi) / 5.0) * 5.0)
    _, u, n, _, _ = _armpts(g, z_stop)
    Ra = d["arm"]["od_mm"] / 2000
    Cp = (r_bs * u[0] + Ra * n[0], r_bs * u[1] + Ra * n[1])                     # contact point (arm top) at the stop
    top = (Cp[0] + n[0] * (h_pad + AD["pad_holder_t_mm"]) / 1000, Cp[1] + n[1] * (h_pad + AD["pad_holder_t_mm"]) / 1000)
    yc_pad = SU["y_arm_mm"]
    best = None
    zbt = z_beam_bot + hb / 1000 - g["zp"]
    for a_o, t_o in AD["shs_cat"]:
        O = (top[0], top[1] + a_o / 2000)
        y_end = (yc_pad + D_pad / 2 + 10.0) / 1000
        orr = outrigger_design([(yc_pad / 1000, F_pad)], (SU["edge_mm"] + SU["beam_b_mm"]) / 1000, y_end, [0.0])
        if orr is None:
            continue
        A_, W_, Am = _shs(a_o, t_o)
        u_o = _vm(F_pad * (yc_pad - 90.0) / W_, F_pad / (A_ / 2)) / ALLOW
        if u_o > AD["util_max"]:
            continue
        h_post = (O[1] + a_o / 2000 - zbt) * 1000
        Fv = (-F_pad * n[0], -F_pad * n[1])                                        # on the pad / bracket: pushed along +n (up)
        Fv = (F_pad * n[0], F_pad * n[1])
        post = post_on_beam([((Cp[0], yc_pad / 1000, Cp[1]), Fv)], O[0], zbt, 0.050, h_post, hb, "bump-stop post")
        if post is None:
            continue
        m_or = A_ * (y_end * 1000 - 90.0) * 1e-9 * rho_s
        m_pad = math.pi / 4 * D_pad ** 2 * h_pad * 1e-9 * SU["bs_rho"]
        m_hold = (D_pad + 20) ** 2 * AD["pad_holder_t_mm"] * 1e-9 * rho_s
        m = m_pad + m_hold + m_or + post["mass_kg"]
        if best is None or m < best["mass_kg"]:
            best = dict(r_bs_m=r_bs, F_pad_n=F_pad, x_pad_mm=x_pad, h_pad_mm=h_pad, D_pad_mm=D_pad, sigma_pad_mpa=F_pad / (math.pi / 4 * D_pad ** 2),
                        contact_rel_pivot_m=[round(Cp[0], 4), round(Cp[1], 4)], axis_n=[round(n[0], 4), round(n[1], 4)],
                        crossbar=dict(a_mm=a_o, t_mm=t_o, util=u_o, axis_rel_pivot_m=[round(O[0], 4), round(O[1], 4)], y_mm=[90.0, y_end * 1000], mass_kg=m_or),
                        post=post, pad_kg=m_pad, holder_kg=m_hold, mass_kg=m)
    return best


def shapes_real(g, d, spr, xP, zc, UB, BS):
    """Study shapes with the idealised anchor replaced by the real upper bracket, plus the bump stop (fixed)."""
    fixed, mv = lc_shapes(g, d, spr, xP, zc)
    fixed = [s for s in fixed if s["tag"] not in ("anchor", "anchor_body", "anchor_post")]
    zp = g["zp"]; ab = lambda q: (xP + q[0], zp + q[1])
    zbt = z_beam_bot + d["beam"]["h_mm"] / 1000
    U_ = ab(g["U"]); w0 = d["w_axis"]
    cl, orr, po = UB["clevis"], UB["outrigger"], UB["post"]
    O = ab(orr["axis_rel_pivot_m"])
    y0, y1 = cl["y_mm"]
    fixed.append(_cap(U_, U_, max(SU["eye_r_m"], (cl["c_mm"] + (d["pins"]["U"] + 1) / 2) / 1000), y0, y1, "ub_eye", False))
    fixed.append(_rect(U_, O, cl["b_mm"] / 2000, y0, y1, "ub_clevis", False))
    ha = orr["a_mm"] / 2000
    fixed.append(_poly([(O[0] - ha, O[1] - ha), (O[0] + ha, O[1] - ha), (O[0] + ha, O[1] + ha), (O[0] - ha, O[1] + ha)], orr["y_mm"][0], orr["y_mm"][1], "ub_outrigger", False))
    hx = po["bx_mm"] / 2000
    fixed.append(_poly([(O[0] - hx, zbt), (O[0] + hx, zbt), (O[0] + hx, O[1] + ha), (O[0] - hx, O[1] + ha)], SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"], "ub_post", False))
    if BS is not None:
        n = BS["axis_n"]; C = ab(BS["contact_rel_pivot_m"])
        hp = (BS["h_pad_mm"]) / 1000
        P1 = (C[0] + n[0] * hp, C[1] + n[1] * hp)
        yc = SU["y_arm_mm"]; Dp = BS["D_pad_mm"]
        fixed.append(_rect(C, P1, Dp / 2000, yc - Dp / 2, yc + Dp / 2, "bs_pad", False))
        P2 = (P1[0] + n[0] * AD["pad_holder_t_mm"] / 1000, P1[1] + n[1] * AD["pad_holder_t_mm"] / 1000)
        fixed.append(_rect(P1, P2, (Dp + 20) / 2000, yc - (Dp + 20) / 2, yc + (Dp + 20) / 2, "bs_holder", False))
        cb = BS["crossbar"]; Ob = ab(cb["axis_rel_pivot_m"]); hb2 = cb["a_mm"] / 2000
        fixed.append(_poly([(Ob[0] - hb2, Ob[1] - hb2), (Ob[0] + hb2, Ob[1] - hb2), (Ob[0] + hb2, Ob[1] + hb2), (Ob[0] - hb2, Ob[1] + hb2)], cb["y_mm"][0], cb["y_mm"][1], "bs_crossbar", False))
        px = BS["post"]["bx_mm"] / 2000
        fixed.append(_poly([(Ob[0] - px, zbt), (Ob[0] + px, zbt), (Ob[0] + px, Ob[1] + hb2), (Ob[0] - px, Ob[1] + hb2)], SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"], "bs_post", False))
    return fixed, mv


for _p in (("ub_eye", "ub_clevis"), ("ub_clevis", "ub_outrigger"), ("ub_outrigger", "ub_post"), ("ub_eye", "ub_outrigger"),
           ("bs_pad", "bs_holder"), ("bs_holder", "bs_crossbar"), ("bs_crossbar", "bs_post"), ("arm", "bs_pad")):
    _JOINT.add(frozenset(_p))
# NOT joints (checked): spring vs ub_eye (seat 35 mm vs eye r: as the study's anchor cap), lug / spring vs the bump stop parts.


# CAD FINDINGS CLOSED (owner decision 1): fixed parts that are not joined to each other must be >= clear_fix (10 mm, ASSUMED assembly
# and weld-access rule) apart unless >= 10 mm apart laterally. Joined pairs (welded / bolted / on one pin) are listed here.
_FIXJOINT = {frozenset(x) for x in (
    ("beam", "ext_front"), ("beam", "ext_rear"), ("ext_front", "boss_ring"), ("ext_rear", "boss_ring"), ("ext_front", "stub_axle"),
    ("ext_rear", "stub_axle"), ("boss_ring", "stub_axle"),
    ("clevis", "arm_boss"), ("clevis_web", "clevis"), ("clevis_web", "arm_boss"), ("ub_eye", "ub_clevis"), ("ub_clevis", "ub_outrigger"),
    ("ub_outrigger", "ub_post"), ("ub_eye", "ub_outrigger"), ("ub_eye", "ub_post"), ("ub_clevis", "ub_post"),
    ("ub_post", "beam"), ("ub_post", "ext_front"), ("ub_post", "ext_rear"), ("clevis_web", "beam"), ("clevis_web", "ext_front"),
    ("clevis_web", "ext_rear"), ("arm_boss", "beam"), ("arm_boss", "ext_front"), ("arm_boss", "ext_rear"), ("clevis", "beam"),
    ("clevis", "ext_front"), ("clevis", "ext_rear"))}


def _frame_shapes(L, zp, hb, R_boss):
    beam_sh, bm = frame_beam(hb, L, zp)
    ext = extensions(bm, R_boss)
    for sx in (1, -1):
        _xa = x_idf if sx > 0 else -x_sp
        ext = ext + [_cap((_xa, z_id), (_xa, z_id), R_boss, SU["edge_mm"], SU["edge_mm"] + SU["beam_b_mm"], "boss_ring", False),
                     _cap((_xa, z_id), (_xa, z_id), LC["stub_axle_r_m"], SU["edge_mm"] + SU["beam_b_mm"], 270.0, "stub_axle", False)]
    return beam_sh, ext, bm


def fixed_fixed(fx, frame):
    """Minimum side-view distance between fixed parts that are not joined (lateral gap < clear_fix), m; (value, tag, pairs)."""
    items = [(None, sh) for sh in frame] + [(i, sh) for i in sorted(fx) for sh in fx[i]]
    worst, pairs = (9.9, ""), collections.defaultdict(lambda: 9.9)
    for ia in range(len(items)):
        for ib in range(ia + 1, len(items)):
            (sa, a), (sb, b) = items[ia], items[ib]
            if (sa is None or sb is None or sa == sb) and frozenset((a["tag"], b["tag"])) in _FIXJOINT:
                continue
            if sa is not None and sa == sb and {a["tag"], b["tag"]} == {"clevis_web", "ub_post"}:
                xa_, xb_ = [p_[0] for p_ in a["p"]], [p_[0] for p_ in b["p"]]
                if min(max(xa_), max(xb_)) - max(min(xa_), min(xb_)) > 1e-9:
                    continue                 # web welded to the post where they overlap in x (web up to the beam top)
            if _lat_gap(a, b) >= SU["clear_fix_m"] * 1000 - 1e-9:
                continue
            v = _dist(a, b)
            ka = ("st%d " % (sa + 1) if sa is not None else "") + a["tag"]
            kb = ("st%d " % (sb + 1) if sb is not None else "") + b["tag"]
            key = ka + "/" + kb
            pairs[key] = min(pairs[key], v)
            if v < worst[0]:
                worst = (v, key)
    return worst, dict(pairs)


def clear_real(g, d, spr, UB, BS, zl=None, R_boss=0.08):
    """lc_clear with the real shapes (same rules: 35 mm to the band, 15 mm between moving and other parts unless >= 15 mm apart
    laterally; neighbours at rebound / ride / stop). The arm-pad pair is the designed contact (excluded); the pad position is set so
    the arm top touches it exactly at z_stop. CAD FINDINGS CLOSED: + saddle, coil-over eyes / collars / seats (d["saddle"] from the
    additions), parts on one pin reported as specials, fixed-to-fixed >= clear_fix (unjoined pairs)."""
    L, zp = g["L"], g["zp"]
    hb = d["beam"]["h_mm"]
    xP = [XS[i] + L * math.cos(_theta(L, zp, z_ride)) for i in range(5)]
    beam_sh, ext, bm = _frame_shapes(L, zp, hb, R_boss)
    zl = zl or ZCHK
    wx_stop = [_wheel_x(L, zp, xP[i], z_stop) for i in range(5)]
    poly_all = band_poly([(wx_stop[i], z_stop) for i in range(5)])
    worst = dict(band=(9.9, ""), move=(9.9, ""))
    pairs = collections.defaultdict(lambda: 9.9)
    special = collections.defaultdict(lambda: (9.9, ""))

    def upd(k, v, tag):
        if v < worst[k][0]:
            worst[k] = (v, tag)
    for sh in beam_sh + ext:
        upd("band", band_clear(sh, poly_all), sh["tag"])
    fx = {i: shapes_real(g, d, spr, xP[i], None, UB, BS)[0] for i in range(5)}
    for i in range(5):
        for sh in fx[i]:
            upd("band", band_clear(sh, poly_all), "st%d %s" % (i + 1, sh["tag"]))
    mvs = {(i, zc): shapes_real(g, d, spr, xP[i], zc, UB, BS)[1] for i in range(5) for zc in set(list(zl) + [z_free, z_ride, z_stop])}
    for i in range(5):
        for zc in zl:
            mv = mvs[(i, zc)]
            st = _armpts(g, zc)
            wh = [(wx_stop[j], z_stop) for j in range(5)]
            wh[i] = (xP[i] + st[4][0], zp + st[4][1])
            poly = band_poly(wh)
            for sh in mv:
                upd("band", band_clear(sh, poly), "st%d %s z%.3f" % (i + 1, sh["tag"], zc))
            others = fx[i] + beam_sh + ext + sum((fx[j] for j in range(5) if j != i), [])
            own_fx = {id(sh) for sh in fx[i]}
            own_mv = {id(sh) for sh in mv}
            for a_i, a in enumerate(mv):
                for b in others + mv[a_i + 1:]:
                    kind = _SPECIAL.get(frozenset((a["tag"], b["tag"])))
                    if kind and (id(b) in own_fx or id(b) in own_mv):
                        v = _dist(a, b)
                        if v < special[kind][0]:
                            special[kind] = (v, "st%d %s/%s z%.3f" % (i + 1, a["tag"], b["tag"], zc))
                        continue
                    v = _pair_ok(a, b, 0)
                    if v is not None:
                        upd("move", v, "st%d %s/%s z%.3f" % (i + 1, a["tag"], b["tag"], zc))
                        pairs[a["tag"] + "/" + b["tag"]] = min(pairs[a["tag"] + "/" + b["tag"]], v)
            for j in (i - 1, i + 1):
                if 0 <= j < 5:
                    for zn in (z_free, z_ride, z_stop):
                        for a in mv:
                            for b in mvs[(j, zn)]:
                                v = _pair_ok(a, dict(b, own=1), 0)
                                if v is not None:
                                    upd("move", v, "st%d %s / st%d %s" % (i + 1, a["tag"], j + 1, b["tag"]))
                                    pairs["nb " + a["tag"] + "/" + b["tag"]] = min(pairs["nb " + a["tag"] + "/" + b["tag"]], v)
    worst["pairs"] = dict(pairs)
    worst["special"] = dict(special)
    worst["fixed"], worst["fixed_pairs"] = fixed_fixed(fx, beam_sh + ext)
    return worst


def fixed_band_3g(g, d, spr, UB, BS, R_boss=0.08):
    """CAD FINDINGS CLOSED (owner decision 8): fixed parts (frame beam, extensions, boss rings, every station's fixed parts) vs the band
    with one wheel at the 3 g state (wheel 15 mm into the internal bumper) and the others at the bump stop. Information value (the
    35 mm rule applies over the travel to the bump stop). Returns (min m, tag, per-tag minima)."""
    L, zp = g["L"], g["zp"]
    hb = d["beam"]["h_mm"]
    xP = [XS[i] + L * math.cos(_theta(L, zp, z_ride)) for i in range(5)]
    beam_sh, ext, bm = _frame_shapes(L, zp, hb, R_boss)
    fx = sum((shapes_real(g, d, spr, xP[i], None, UB, BS)[0] for i in range(5)), [])
    wx_stop = [_wheel_x(L, zp, xP[i], z_stop) for i in range(5)]
    best, per = (9.9, ""), {}
    for i in range(5):
        wh = [(wx_stop[j], z_stop) for j in range(5)]
        wh[i] = (_wheel_x(L, zp, xP[i], z_3g), z_3g)
        poly = band_poly(wh)
        for k_, sh in enumerate(beam_sh + ext + fx):
            v = band_clear(sh, poly)
            per[sh["tag"]] = min(per.get(sh["tag"], 9.9), v)
            if v < best[0]:
                best = (v, "%s (wheel %d at 3 g)" % (sh["tag"], i + 1))
    return best[0], best[1], per


def station_with_additions(g, spr, K, d, verbose=False):
    """Everything added to one study station. Returns dict (None entries mark a failed addition)."""
    hb = d["beam"]["h_mm"]
    F_eye = max(d["loads"]["F_co"], d["loads"]["Fs3"])
    efs = eye_forces(g, K, F_eye)
    res = dict(F_eye_n=F_eye)
    # bearings first (pin d = bearing bore >= the pin_dshear size)
    br = bearing_select(F_eye, max(d["pins"]["M"], d["pins"]["U"]))
    res["bearing"] = br
    if br is not None:
        # recheck the pin at the bearing bore (EN 1993-1-8 Table 3.10). CAD FINDINGS CLOSED: with the real outer-plate thickness a
        # (lug plates / upper clevis plates) and the 5 mm eye gap c (was a = 8, c = 1 for both); gated (was reported only)
        dpin = br["d_mm"]
        lo_ = pin_utils(F_eye, SU["eye_w_mm"], d["lug"]["t_mm"], SU["eye_gap_mm"], dpin)
        res["pin_at_bore"] = dict(lo_, lower=lo_)
    sad_all = saddle_design(g, d, F_eye, efs, all_=True)
    res["saddle"] = sad_all[0] if sad_all else None
    # upper bracket with the pin at the bearing bore
    d2 = dict(d, pins=dict(d["pins"], U=(br["d_mm"] if br else d["pins"]["U"])), saddle=res["saddle"])
    ub_all = upper_bracket(g, d2, K, F_eye, hb, all_=True)
    res["upper_bracket"] = ub_all[0] if ub_all else None
    if br is not None and res["upper_bracket"] is not None:
        up_ = res["upper_bracket"]["clevis"]["pin_at_bore"]
        pa = res["pin_at_bore"]
        pa["upper"] = up_
        for k_ in ("shear", "bending", "combined", "bearing_plates", "bearing_inner"):
            pa[k_] = max(pa["lower"][k_], up_[k_])
    _pk = ("shear", "bending", "combined", "bearing_plates", "bearing_inner")
    res["pin_ok"] = bool(br is not None and res["upper_bracket"] is not None
                         and max(res["pin_at_bore"][k_] for k_ in _pk) <= SU["util_max"] + 1e-12)
    # bump stop: external pad over the arm tried first (largest r_bs that clears), else the internal jounce bumper
    res["bump_stop"] = None
    res["clear"] = None
    if res["upper_bracket"] is not None:
        cands = [round(g["L"] - 0.03 - 0.005 * i, 3) for i in range(int((g["L"] - 0.03 - (g["a"] + 0.03)) / 0.005) + 1)]
        tried = []
        for r_bs in cands:
            bs = bump_stop(g, d, K, spr, hb, r_bs)
            if bs is None:
                tried.append((r_bs, "sizing")); continue
            w = clear_real(g, d2, spr, res["upper_bracket"], bs, zl=[z_free, z_stat_b, z_stop])
            ok = w["band"][0] >= SU["clear_band_m"] - 1e-9 and w["move"][0] >= SU["clear_move_m"] - 1e-9 and w["fixed"][0] >= SU["clear_fix_m"] - 1e-9
            tried.append((r_bs, "band %.1f %s / move %.1f %s" % (w["band"][0] * 1000, w["band"][1], w["move"][0] * 1000, w["move"][1])))
            if ok:
                wf = clear_real(g, d2, spr, res["upper_bracket"], bs)
                w3 = clear_real(g, d2, spr, res["upper_bracket"], bs, zl=[z_3g])
                okf = wf["band"][0] >= SU["clear_band_m"] - 1e-9 and wf["move"][0] >= SU["clear_move_m"] - 1e-9 and wf["fixed"][0] >= SU["clear_fix_m"] - 1e-9
                tried[-1] = (r_bs, tried[-1][1] + (" | full %s band %.1f move %.1f %s" % ("PASS" if okf else "FAIL", wf["band"][0] * 1000, wf["move"][0] * 1000, wf["move"][1])))
                if okf:
                    res["bump_stop"], res["clear"], res["clear_3g"] = bs, wf, w3
                    res["fixed_band_3g"] = fixed_band_3g(g, d2, spr, res["upper_bracket"], bs)
                    break
        res["bump_stop_trials"] = tried
        if res["bump_stop"] is None:
            bi = bump_stop_internal(g, K, spr, d, F_eye)
            res["bump_stop"] = bi if bi["ok"] else None
            res["bump_stop_internal"] = bi
            wf = clear_real(g, d2, spr, res["upper_bracket"], None)
            w3 = clear_real(g, d2, spr, res["upper_bracket"], None, zl=[z_3g])
            okc = lambda w_: w_["band"][0] >= SU["clear_band_m"] - 1e-9 and w_["move"][0] >= SU["clear_move_m"] - 1e-9 and w_["fixed"][0] >= SU["clear_fix_m"] - 1e-9
            if okc(wf):
                res["clear"], res["clear_3g"] = wf, w3
                res["fixed_band_3g"] = fixed_band_3g(g, d2, spr, res["upper_bracket"], None)
            else:
                res["clear_fail"] = wf
                # CAD FINDINGS CLOSED: the lightest saddle / upper-bracket pair failed a clearance; the next pairs in total-mass order
                # (every one meets its own strength checks) are tried, at most AD["combo_max"]: the lightest COMPLIANT combination
                combos = sorted(((sc_, uc_) for sc_ in sad_all for uc_ in ub_all), key=lambda p_: p_[0]["mass_kg"] + p_[1]["mass_kg"])[1:AD["combo_max"]]
                res["combo_trials"] = 1
                for sc_, uc_ in combos:
                    res["combo_trials"] += 1
                    d2c = dict(d2, saddle=sc_)
                    wfc = clear_real(g, d2c, spr, uc_, None, zl=[z_free, z_stat_b, z_stop])
                    if not okc(wfc):
                        continue
                    wfc = clear_real(g, d2c, spr, uc_, None)
                    if okc(wfc):
                        res["saddle"], res["upper_bracket"], d2 = sc_, uc_, d2c
                        res["clear"], res["clear_3g"] = wfc, clear_real(g, d2c, spr, uc_, None, zl=[z_3g])
                        res["fixed_band_3g"] = fixed_band_3g(g, d2c, spr, uc_, None)
                        res.pop("clear_fail", None)
                        break
    if br is not None and res["upper_bracket"] is not None:          # pins with the finally selected upper bracket
        pa = dict(res["pin_at_bore"]["lower"], lower=res["pin_at_bore"]["lower"], upper=res["upper_bracket"]["clevis"]["pin_at_bore"])
        for k_ in _pk:
            pa[k_] = max(pa["lower"][k_], pa["upper"][k_])
        res["pin_at_bore"] = pa
        res["pin_ok"] = bool(max(pa[k_] for k_ in _pk) <= SU["util_max"] + 1e-12)
    # spring buckling (EN 13906-1 9.3, nu from the study): s_K vs the deflection at the stop and at 3 g
    defl_3g = (K["l_reb"] - K["l_3g"]) * 1000
    res["buckling"] = dict(nu=SU["buckling_nu"], s_K_mm=spr["s_K_mm"], buckling_resistant=spr["buckling_resistant"],
                           defl_stop_mm=K["ds"] * 1000, defl_3g_mm=defl_3g,
                           ok=bool(spr["buckling_resistant"] or (spr["s_K_mm"] >= defl_3g - 1e-9)))
    # masses
    m = dict(d["mass"])
    m.pop("upper_bracket"); bsk = m.pop("bump_stop")
    pinlen = lambda dd, t: SU["eye_w_mm"] + 2 * (SU["eye_gap_mm"] + t) + 20.0
    if br:
        m["pins"] = sum(math.pi / 4 * br["d_mm"] ** 2 * pinlen(br["d_mm"], t) * 1e-9 * rho_s for t in (d["lug"]["t_mm"], res["upper_bracket"]["clevis"]["t_mm"] if res["upper_bracket"] else 8.0))
        m["spherical_bearings"] = 2 * br["mass_kg"]
    m["saddle"] = res["saddle"]["mass_kg"] if res["saddle"] else float("nan")
    m["upper_bracket"] = res["upper_bracket"]["mass_kg"] if res["upper_bracket"] else float("nan")
    # CAD FINDINGS CLOSED (owner decision 6): lug as drawn on the saddle; clevis support web (was a CAD-only part)
    if res["saddle"] and br:
        m["lug"] = lug_mass_drawn(d["lug"], g["e"] * 1000, d["arm"]["od_mm"] / 2, res["saddle"]["t_mm"],
                                  [(a_ - SU["y_arm_mm"], b_ - SU["y_arm_mm"]) for a_, b_ in d["lug"]["y_mm"]], br["d_mm"] + 1.0)
    ycl1 = SU["edge_mm"] + SU["beam_b_mm"] + 2 * SU["clevis_gap_mm"] + d["pivot"]["boss_len_mm"] + SU["clevis_t_mm"]
    h_web = max(SU["clevis_plate_mm"][1], (z_beam_bot + hb / 1000 - g["zp"]) * 1000 + SU["clevis_plate_mm"][1] / 2)
    m["clevis_web"] = SU["clevis_web_t_mm"] * h_web * (ycl1 - SU["edge_mm"] - SU["beam_b_mm"]) * 1e-9 * rho_s
    res["mass"] = m
    res["station_kg"] = sum(m.values())
    res["bump_stop_kg"] = res["bump_stop"]["mass_kg"] if res["bump_stop"] else float("nan")
    res["study_bump_stop_kg"] = bsk
    # CAD FINDINGS CLOSED: static-load consistency (an existing proofs.py claim, now a station rule): the zero-preload spring at the
    # peak wheel's static position carries its static load within static_force_tol (the published ride height holds)
    res["static_force_ratio"] = K["ks"] * (K["l_reb"] - lc_len(g, z_stat_b)) * lc_mr(g, z_stat_b) / F_pk_b
    res["static_force_ok"] = abs(res["static_force_ratio"] - 1) <= SU["static_force_tol"] + 1e-12
    res["ok"] = bool(br and res["saddle"] and res["upper_bracket"] and res["bump_stop"] and res["clear"] and res["buckling"]["ok"] and br["fits_eye_r20"]
                     and res["pin_ok"] and res["static_force_ok"])
    return res


def bump_stop_internal(g, K, spr, d, F_eye):
    """Jounce bumper on the damper shaft inside the spring (external pad positions over the arm fail clearance against the spring
    sweep). It engages at z_stop (coil-over length l_stop) and is compressed to l_3g at the 3 g state. Coil-over force at 3 g =
    F3 / MR_3g (virtual work), spring share Fs3, bumper share the rest. MCU data as the study (eps <= 0.60, sigma <= 2.5 MPa,
    500 kg/m3, ASSUMED). Annulus around the damper shaft: shaft OD 20 mm ASSUMED (bumper bore 22 mm)."""
    l3, MR3 = K["l_3g"], lc_mr(g, z_3g)
    Fs3 = K["ks"] * (K["l_reb"] - l3)
    F_co3 = F3 / MR3
    F_b = max(0.0, F_co3 - Fs3)
    x = (K["l_stop"] - l3) * 1000
    h = math.ceil(x / SU["bs_eps_max"])
    bore = 22.0
    D = max(SU["bs_D_min_mm"], math.ceil(math.sqrt(4 * F_b / SU["bs_sigma_max_mpa"] / math.pi + bore ** 2) / 5.0) * 5.0)
    id_spring = spr["D_mm"] - spr["d_mm"]
    fits_id = D <= id_spring - 2 * SU["spring_id_clear_mm"] + 1e-9
    body = K["l_stop"] * 1000 - SU["dead_len_m"] * 1000 - h            # damper body length available with the bumper on the shaft
    stroke_3g = (K["l_reb"] - l3) * 1000
    body_ok = body >= stroke_3g - 1e-9                                 # the body must contain the stroke to the 3 g state
    m = math.pi / 4 * (D ** 2 - bore ** 2) * h * 1e-9 * SU["bs_rho"] + 0.05      # + 0.05 kg cup washer (ASSUMED)
    return dict(type="internal jounce bumper (MCU) on the damper shaft, inside the spring", F_coilover_3g_n=F_co3, F_spring_3g_n=Fs3,
                F_bumper_n=F_b, x_mm=x, h_free_mm=h, D_mm=D, bore_mm=bore, sigma_mpa=F_b / (math.pi / 4 * (D ** 2 - bore ** 2)),
                strain=x / h, spring_id_mm=id_spring, fits_spring_id=fits_id, body_len_mm=body, stroke_to_3g_mm=stroke_3g,
                body_contains_stroke=body_ok, stroke_class_ok=stroke_3g <= SU["stroke_max_m"] * 1000 + 1e-9,
                eye_force_ok=F_co3 <= F_eye + 1e-9, mass_kg=m,
                ok=bool(fits_id and body_ok and F_co3 <= F_eye + 1e-9 and stroke_3g <= SU["stroke_max_m"] * 1000 + 1e-9))

od_coil_max = (LC["y_plane_hi_mm"] - LC["y_plane_lo_mm"])
