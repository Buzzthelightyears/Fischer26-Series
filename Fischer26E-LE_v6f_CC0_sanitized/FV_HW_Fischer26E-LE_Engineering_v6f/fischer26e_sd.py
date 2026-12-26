#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — STRUCTURES AND DYNAMICS, LAYER 2
==============================================

Flight envelope, spanwise loads, spar and web sizing, the joints that carry the
aircraft on the rail and on the ground, static stability and control authority,
aeroelastic requirements, and recovery sizing for the 26E ISR mapper. Imports
layer 1 (`fischer26e_pd.py`) and never redefines a number that exists there.

WHAT THIS IS
------------
The load and stability layer between the preliminary design and the discipline
modules. It takes layer 1's frozen geometry, mass statement and DERIVED cruise
speed, builds the V-n diagram on them, distributes the lift, sizes the spar by
the largest of three criteria, sizes four joints, checks the aircraft is
statically stable and controllable across the CG envelope that what-is-fitted
produces, and sizes the parachute and airbag that bring a belly-mounted
cooled-MWIR gimbal to the ground.

WHAT THIS IS NOT
----------------
Not a laminate schedule, not a flutter solution, not a 6-DOF. Where a real
analysis or a test is the only honest answer — flutter, GVT, the opening-shock
reefing law of a cross canopy, the gimbal's shock rating — this file states a
REQUIREMENT with an acceptance number rather than a computed margin.

METHOD AND SOURCES
------------------
Load factors and gusts: STANAG 4671 (USAR) subpart C, which for a fixed-wing UAS
of this mass gives the same manoeuvre floor (3.8 g) and gust velocities
(15.24 m/s at V_C, 7.62 m/s at V_D) as the UL-2 / CS-VLA lineage the 26-M was
built on; gust alleviation by the CS-VLA 341 formula. Lift distribution by
Schrenk. Spar by a two-cap box with the section modulus going as h^2, sized on
strength, crippling and stiffness. Materials are the wet-laid carbon allowables
the family uses, knocked down as stated. Stability by the handbook neutral
point layer 1 publishes, with layer 3's lattice to replace it. Recovery by
Knacke, *Parachute Recovery Systems Design Manual*.
"""
import math
import fischer26e_pd as pd

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
M_EMPTY = MTOW                     # nothing burns; the aircraft lands at MTOW
S = pd.S_REF
B = pd.B_SPAN
MAC = pd.MAC
C_ROOT, C_TIP, TAPER = pd.C_ROOT, pd.C_TIP, pd.TAPER
AR = pd.AR
CLMAX = pd.CLMAX_3D
CG_FWD, CG_AFT, CG_CASES = pd.cg_envelope()          # fractions of MAC
W_MASS_FRAC = (pd.WING_KG_M2 * S) / MTOW              # wing mass, for relief
WS = MTOW * G0 / S                                    # N/m^2

# ───────────────────────────────────────────────────────── factors and gusts
SF_ULT = 1.5              # USAR.303
SF_COMPOSITE_ATT = 1.5    # additional, composite attachments (family practice)
SF_HINGE = 4.45           # control-surface hinges, USAR.395-class special factor
N_LIMIT_MANOEUVRE = 3.8   # USAR.337(a) floor for this mass
N_LIMIT_NEG_MIN = -1.5    # USAR.337(b)
UDE_VC = 15.24            # m/s EAS, USAR.333(c) at V_C
UDE_VD = 7.62             # m/s EAS at V_D
N_CRASH_FWD = 9.0         # g, emergency landing forward, USAR.561(b)
N_CRASH_DOWN = 4.5        # g, emergency landing down
N_CRASH_SIDE = 1.5

# ────────────────────────────────────────────────────── materials, wet-laid
# The family's allowables (26-M layer 2), DESIGN values after knockdowns for a
# wet-laid, room-cured-then-post-cured carbon laminate. `lam` owns the coupon
# programme that would replace them.
E_UD = 95e9           # Pa, wet-laid UD carbon, fibre direction
SIG_C_UD = 340e6      # Pa, DESIGN compression after knockdowns
SIG_T_UD = 550e6      # Pa, DESIGN tension after knockdowns
TAU_WEB = 45e6        # Pa, +/-45 wet-laid web shear
SIG_BRG_WET = 189e6   # Pa, DESIGN bearing: B-basis, elevated-temperature wet, at
#                       the Sahel rail soak — CITED fischer26e_lam (v1 carried the
#                       family's 250 MPa, which was unconservative: A-38)
E_WEB = 15e9          # Pa, in-plane modulus of a +/-45 wet laminate
G_WEB = 12e9          # Pa, shear modulus of the same, for torsion
K_SHEAR = 5.35        # shear-buckling coefficient, long simply-supported panel
RHO_CFRP = 1500.0     # kg/m^3
MIN_PLY_WET = 0.30e-3 # m
E_TUBE = 110e9        # Pa, pultruded/rolled carbon tube, axial — class figure
SIG_TUBE = 400e6      # Pa, DESIGN bending for the tube, after knockdown
TAU_BOLT_A4 = 320e6   # Pa, A4-70 stainless design shear

# ──────────────────────────────────────────────────────────── design speeds
# All EAS. Layer 1 derives cruise at altitude; the envelope is built at sea
# level on the equivalent airspeed, which is what the structure sees.
V_CRUISE = pd.V_CRUISE_EAS                # DERIVED, R-PD-VC
V_CRUISE_TAS = pd.V_CRUISE_DESIGN
V_CMAX_FACTOR = 1.30      # ASSUMED: the mapper has no fast leg; its maximum
#                           operating speed is the transit/descend case at
#                           1.3 V_C, and it descends on a glide at best L/D
V_CMAX = V_CMAX_FACTOR * V_CRUISE
V_D = V_CMAX / 0.9        # USAR.335(b) minimum
V_S1 = pd.stall_speed(MTOW, pd.RHO_SL)
V_A = V_S1 * math.sqrt(N_LIMIT_MANOEUVRE)
I_TAIL_DEG = -5.5         # deg, tail incidence — SOLVED in stability_report()
#                           for trim at the design cruise; this is the value
#                           the solve returns, asserted in selfcheck()


def wing_lift_slope():
    return pd.wing_lift_slope()


def gust_n(V, ude, m=MTOW, rho=pd.RHO_SL):
    """CS-VLA 341: n = 1 +/- rho0 V a Kg Ude / (2 W/S). Returns (n_pos, n_neg, Kg, mu)."""
    a = wing_lift_slope()
    ws = m * G0 / S
    mu = 2 * ws / (rho * MAC * a * G0)
    Kg = 0.88 * mu / (5.3 + mu)
    dn = rho * V * a * Kg * ude / (2 * ws)
    return 1 + dn, 1 - dn, Kg, mu


N_GUST_VC = gust_n(V_CRUISE, UDE_VC)[0]
N_GUST_VCMAX = gust_n(V_CMAX, UDE_VC)[0]
N_GUST_VD = gust_n(V_D, UDE_VD)[0]
N_LIMIT_POS = max(N_LIMIT_MANOEUVRE, N_GUST_VC, N_GUST_VCMAX, N_GUST_VD)
_vs_neg = pd.stall_speed(MTOW, pd.RHO_SL, cl=0.8 * CLMAX)   # ASSUMED negative CLmax
N_ATTAINABLE_NEG = -(V_CMAX / _vs_neg) ** 2
N_LIMIT_NEG = min(N_LIMIT_NEG_MIN, min(gust_n(V_CRUISE, UDE_VC)[1],
                                        gust_n(V_CMAX, UDE_VC)[1]))
N_LIMIT_NEG = max(N_LIMIT_NEG, N_ATTAINABLE_NEG)   # cannot exceed what the wing can pull
N_STALL_LIMITED = (V_CMAX / V_S1) ** 2             # what the wing can pull at V_CMAX
MIN_PLY = MIN_PLY_WET


def vn_diagram(m=MTOW, rho=pd.RHO_SL):
    Vs = pd.stall_speed(m, rho)
    out = dict(Vs=Vs, VA=Vs * math.sqrt(N_LIMIT_MANOEUVRE), VC=V_CRUISE,
               VCmax=V_CMAX, VD=V_D, n_pos=N_LIMIT_POS, n_neg=N_LIMIT_NEG,
               gusts={"VC": gust_n(V_CRUISE, UDE_VC, m, rho),
                      "VCmax": gust_n(V_CMAX, UDE_VC, m, rho),
                      "VD": gust_n(V_D, UDE_VD, m, rho)})
    return out


def envelope_report():
    d = vn_diagram()
    print("=" * 78)
    print("FISCHER 26E — LAYER 2: STRUCTURES AND DYNAMICS")
    print("=" * 78)
    print()
    print("1. FLIGHT ENVELOPE (EAS, sea level, MTOW — nothing burns, so one mass)")
    print(f"  V_S1 {V_S1:.2f}   V_A {V_A:.2f}   V_C {V_CRUISE:.2f} (derived, {V_CRUISE_TAS:.2f} TAS at "
          f"{pd.CRUISE_ALT:,.0f} m)   V_Cmax {V_CMAX:.2f} ({V_CMAX_FACTOR:.2f} V_C, ASSUMED)   V_D {V_D:.2f} m/s")
    print(f"  wing loading {WS:.1f} N/m^2 ({MTOW/S:.2f} kg/m^2) — set by the catapult rule, and it is")
    print(f"  what makes this aircraft GUST-critical:")
    for k, (npos, nneg, Kg, mu) in d["gusts"].items():
        print(f"    gust at {k:5s}: mu {mu:5.2f}  Kg {Kg:.3f}  n = {npos:+.2f} / {nneg:+.2f}")
    print(f"  manoeuvre floor {N_LIMIT_MANOEUVRE:+.1f} g;  stall-limited at V_Cmax {N_STALL_LIMITED:.2f} g")
    print(f"  LIMIT  {N_LIMIT_POS:+.2f} / {N_LIMIT_NEG:+.2f} g   ULTIMATE {N_LIMIT_POS*SF_ULT:+.2f} / "
          f"{N_LIMIT_NEG*SF_ULT:+.2f} g")
    gov = ("gust at V_Cmax" if N_LIMIT_POS == N_GUST_VCMAX else
           "gust at V_C" if N_LIMIT_POS == N_GUST_VC else
           "gust at V_D" if N_LIMIT_POS == N_GUST_VD else "manoeuvre")
    print(f"  governing: {gov}. V_A ({V_A:.2f}) {'exceeds' if V_A > V_CRUISE else 'is below'} V_C: "
          f"the wing is aerodynamically limited to {(V_CRUISE/V_S1)**2:.2f} g at V_C and the")
    print(f"  design factor is reached only by a gust the autopilot never commanded.")
    print(f"  Every figure is a STANDARD-DAY figure; EAS does not change with altitude, which is")
    print(f"  the point of building the envelope on it.")


# ────────────────────────────────────────────────────────── 2. spanwise loads
NSTATION = 201


def chord_planform(y):
    return C_ROOT * (1 - (1 - TAPER) * (2 * y / B))


def chord_elliptic(y):
    r = 2 * y / B
    return (4 * S / (math.pi * B)) * math.sqrt(max(0.0, 1 - r * r))


def schrenk(y):
    return 0.5 * (chord_planform(y) + chord_elliptic(y))


def spanwise_loads(n_factor, m=MTOW, inertia_relief=True, m_wing=None,
                   point_masses=None):
    """Stations, running load, shear and bending moment for one semi-span.
    `point_masses` = [(y, kg)] hang the mast gimbal under the wing at its
    station, which relieves bending outboard of it — the 26E carries 0.6 kg at
    45% semi-span on each wing and the relief is real."""
    half = B / 2
    ys = [half * i / (NSTATION - 1) for i in range(NSTATION)]
    dy = half / (NSTATION - 1)
    area = sum(schrenk(y) * dy for y in ys)
    L_half = n_factor * m * G0 / 2
    w_air = [L_half * schrenk(y) / area for y in ys]
    if inertia_relief:
        m_wing_half = (W_MASS_FRAC * m if m_wing is None else m_wing) / 2
        w_in = [-n_factor * m_wing_half * G0 * schrenk(y) / area for y in ys]
    else:
        w_in = [0.0] * len(ys)
    w = [a + b for a, b in zip(w_air, w_in)]
    pm = [(pd.Y_MAST_GIMBAL, pd.MAST_GIMBAL_MASS)] if point_masses is None else point_masses
    shear, moment = [0.0] * len(ys), [0.0] * len(ys)
    acc = 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += w[i] * dy
        for yp, mp in pm:
            if abs(ys[i] - yp) < dy / 2:
                acc -= n_factor * mp * G0
        shear[i] = acc
    acc = 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += shear[i] * dy
        moment[i] = acc
    return ys, w, shear, moment


def relief_invariance(dm, n_factor=None):
    n = N_LIMIT_POS * SF_ULT if n_factor is None else n_factor
    M0 = spanwise_loads(n)[3][0]
    M1 = spanwise_loads(n, m=MTOW + dm, m_wing=W_MASS_FRAC * MTOW + dm)[3][0]
    return dict(dm=dm, M0=M0, M1=M1, dM=(M1 / M0 - 1.0) if M0 else 0.0)


def loads_report():
    print()
    print("=" * 78)
    print("2. SPANWISE LOADS — Schrenk, inertia relief, mast gimbal hung at "
          f"{pd.Y_MAST_GIMBAL:.3f} m")
    print("=" * 78)
    for n, tag in ((N_LIMIT_POS, "limit"), (N_LIMIT_POS * SF_ULT, "ULTIMATE")):
        ys, w, sh, mo = spanwise_loads(n)
        print(f"  {tag:8s} n {n:+.2f}: root shear {sh[0]:8.1f} N   root moment {mo[0]:8.1f} Nm   "
              f"root running load {w[0]:7.1f} N/m   tip {w[-1]:6.1f} N/m")
    ys, w, sh, mo = spanwise_loads(N_LIMIT_POS * SF_ULT, point_masses=[])
    print(f"  without the mast gimbal: root moment {mo[0]:8.1f} Nm  "
          f"({spanwise_loads(N_LIMIT_POS*SF_ULT)[3][0]/mo[0]-1:+.1%} with it)")
    ri = relief_invariance(0.5)
    print(f"  relief invariance: +0.5 kg on the wing AND on MTOW moves the root moment {ri['dM']:+.2e}")


# ────────────────────────────────────────────────────────────── 3. the spar
MIN_WEB_PLIES = 3
DEFL_LIMIT = 0.05         # tip deflection / semi-span at limit load
CAP_TAPER_FLOOR = 0.25
CRIPPLING_AR = 12.0
CAP_WIDTH = 0.030


def tip_deflection(A_cap_root, n_factor=N_LIMIT_POS, m=MTOW, load_scale=1.0):
    """Double-integrate M/EI outboard on a cap area that tapers with the moment
    (floored at CAP_TAPER_FLOOR) and a depth that tapers with chord."""
    ys, w, sh, mo = spanwise_loads(n_factor, m=m)
    mo = [x * load_scale for x in mo]
    M0 = mo[0] if mo[0] else 1.0
    dy = ys[1] - ys[0]
    curv = []
    for y, M in zip(ys, mo):
        h = 0.86 * pd.TC_WING * chord_planform(y)
        A = A_cap_root * max(CAP_TAPER_FLOOR, M / M0)
        I = 2 * A * (h / 2) ** 2
        curv.append(M / (E_UD * I))
    slope, defl = 0.0, 0.0
    for c in curv:
        slope += c * dy
        defl += slope * dy
    return defl


def spar_size(M_ult, V_ult, c_local=None, tc=pd.TC_WING, m=MTOW):
    c_local = c_local or C_ROOT
    t_max = tc * c_local
    h = 0.86 * t_max
    A_str = M_ult / (SIG_C_UD * h)
    A_crip = CAP_WIDTH * CAP_WIDTH / CRIPPLING_AR
    M_ref = spanwise_loads(N_LIMIT_POS * SF_ULT, m=m)[3][0]
    load_ratio = (M_ult / M_ref) if M_ref > 1e-9 else 1.0
    lo, hi = 5e-6, 60000e-6
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if tip_deflection(mid, m=m, load_scale=load_ratio) > DEFL_LIMIT * (B / 2):
            lo = mid
        else:
            hi = mid
    A_stiff = hi
    A_cap = max(A_str, A_stiff, A_crip)
    driver = ("stiffness" if A_cap == A_stiff else
              "crippling" if A_cap == A_crip else "strength")
    t_web_shear = V_ult / (TAU_WEB * h)
    t_web_min = MIN_WEB_PLIES * MIN_PLY
    t_web_buckle = (V_ult * h / (K_SHEAR * E_WEB)) ** (1 / 3)
    _raw = max(t_web_shear, t_web_min, t_web_buckle)
    t_web = math.ceil(_raw / MIN_PLY) * MIN_PLY
    web_driver = ("buckling" if _raw == t_web_buckle else
                  "minimum gauge" if _raw == t_web_min else "shear")
    I = 2 * A_cap * (h / 2) ** 2
    return dict(h=h, A_cap=A_cap, A_str=A_str, A_stiff=A_stiff, A_crip=A_crip,
                driver=driver, I=I, M_ref=M_ref, load_ratio=load_ratio,
                t_web=t_web, t_web_shear=t_web_shear, t_web_min=t_web_min,
                t_web_buckle=t_web_buckle, tau_applied=V_ult / (h * t_web),
                tau_cr=K_SHEAR * E_WEB * (t_web / h) ** 2,
                web_driver=web_driver, t_max=t_max, width=CAP_WIDTH)


def deflection(n_factor=N_LIMIT_POS):
    ys, w, sh, mo = spanwise_loads(N_LIMIT_POS * SF_ULT)
    spar = spar_size(mo[0], sh[0])
    return tip_deflection(spar["A_cap"], n_factor), spar


def spar_mass(spar):
    """Caps (two per wing, tapered) + one web per wing, two wings."""
    ys = [B / 2 * i / (NSTATION - 1) for i in range(NSTATION)]
    dy = ys[1] - ys[0]
    _, _, _, mo = spanwise_loads(N_LIMIT_POS * SF_ULT)
    M0 = mo[0]
    caps = sum(2 * spar["A_cap"] * max(CAP_TAPER_FLOOR, M / M0) * dy for M in mo) * RHO_CFRP
    web = sum(spar["t_web"] * 0.86 * pd.TC_WING * chord_planform(y) * dy for y in ys) * RHO_CFRP
    return 2 * (caps + web), 2 * caps, 2 * web


def spar_report(M_ult, V_ult):
    sp = spar_size(M_ult, V_ult)
    print()
    print("=" * 78)
    print("3. SPAR — two-cap carbon box, sized by the largest of three criteria")
    print("=" * 78)
    print(f"  root depth {sp['h']*1000:.1f} mm (0.86 x {sp['t_max']*1000:.1f} mm max thickness)")
    print(f"  cap area: strength {sp['A_str']*1e6:6.1f} mm^2   crippling {sp['A_crip']*1e6:6.1f}   "
          f"stiffness {sp['A_stiff']*1e6:6.1f}  ->  ADOPTED {sp['A_cap']*1e6:.1f} mm^2, driven by {sp['driver']}")
    print(f"  cap {CAP_WIDTH*1000:.0f} mm wide x {sp['A_cap']/CAP_WIDTH*1000:.2f} mm thick "
          f"({sp['A_cap']/CAP_WIDTH/MIN_PLY:.1f} plies of UD)")
    print(f"  web: shear {sp['t_web_shear']*1000:.2f} mm, min gauge {sp['t_web_min']*1000:.2f}, "
          f"buckling {sp['t_web_buckle']*1000:.2f} -> {sp['t_web']*1000:.2f} mm ({sp['t_web']/MIN_PLY:.0f} plies), "
          f"driven by {sp['web_driver']}")
    print(f"       applied {sp['tau_applied']/1e6:.1f} MPa vs allowable {TAU_WEB/1e6:.0f}, buckling {sp['tau_cr']/1e6:.1f} MPa")
    d = tip_deflection(sp["A_cap"])
    print(f"  tip deflection at limit {d*1000:.1f} mm = {d/(B/2):.2%} of semi-span (limit {DEFL_LIMIT:.0%}) — "
          f"a sizing target read back, NOT a prediction (the skins are not in this section)")
    tot, caps, web = spar_mass(sp)
    print(f"  spar mass, both wings: caps {caps:.3f} + webs {web:.3f} = {tot:.3f} kg "
          f"({tot/(pd.WING_KG_M2*S):.0%} of layer 1's {pd.WING_KG_M2*S:.2f} kg wing)")
    sig = M_ult * (sp["h"] / 2) / sp["I"]
    print(f"  cap stress at ultimate {sig/1e6:.0f} MPa vs {SIG_C_UD/1e6:.0f} design: MS {SIG_C_UD/sig-1:+.2f} "
          f"(the margin a stiffness-driven cap always carries)")
    return sp


# ─────────────────────────────────────────────────────────────── 4. joints
N_ROOT_BOLT, D_ROOT_BOLT = 4, 0.008
N_SHOE_BOLT, D_SHOE_BOLT = 4, 0.008
N_BOOM_BOLT, D_BOOM_BOLT = 4, 0.006
T_FITTING = 0.004         # m, laminate thickness at the bolted fittings — ASSUMED
T_ROOT_LUG = 0.00593      # m, the wing-root lug laminate `lam` lays (24 quasi-
#                           isotropic plies, ROOT_FIT_T) — CITED; on 4 mm the root
#                           bearing fails the x1.5 fitting factor (rev-2 A-44)
BOOM_OD = pd.BOOM_D
BOOM_WALL = 0.0015        # m — SOLVED in joint_report(), asserted


def tail_load_ult():
    """Horizontal-tail ultimate load: the gust case at V_Cmax on the tail at
    its own lift slope, plus the balancing load, both at ultimate. Each boom
    takes half."""
    q = 0.5 * pd.RHO_SL * V_CMAX ** 2
    a_t = pd.tail_lift_slope()
    dn = N_LIMIT_POS - 1
    # tail increment: the tail's share of the gust, plus the trim load at n
    L_gust = q * pd.S_HT * a_t * (UDE_VC / V_CMAX) * pd.ETA_TAIL
    L_trim = dn * MTOW * G0 * MAC * 0.15 / pd.L_TAIL      # 15% MAC arm — ASSUMED
    return SF_ULT * (L_gust + L_trim), L_gust, L_trim


def boom_sizing(P_boom_ult):
    """Carbon tube boom as a cantilever from the wing spar to the tail post,
    bending on the tail load. Wall solved for stress, then checked for the
    stiffness the flutter module will need (R-SD-BOOM)."""
    L = pd.L_TAIL - 0.25 * MAC + 0.05
    M = P_boom_ult * L
    ro = BOOM_OD / 2
    lo, hi = 0.0005, 0.010
    for _ in range(60):
        t = 0.5 * (lo + hi)
        ri = ro - t
        I = math.pi / 4 * (ro ** 4 - ri ** 4)
        if M * ro / I > SIG_TUBE:
            lo = t
        else:
            hi = t
    t = hi
    t = math.ceil(t / 0.00025) * 0.00025
    ri = ro - t
    I = math.pi / 4 * (ro ** 4 - ri ** 4)
    sig = M * ro / I
    defl = P_boom_ult / SF_ULT * L ** 3 / (3 * E_TUBE * I)
    mass = math.pi * (ro ** 2 - ri ** 2) * L * RHO_CFRP * 1.15
    f1 = (1.875 ** 2 / (2 * math.pi)) * math.sqrt(E_TUBE * I / (mass / 1.15 / L * L ** 4))
    return dict(L=L, M=M, t=t, I=I, sig=sig, defl=defl, mass=mass, f1=f1)


# the catapult shoe is sized on the PEAK rail load factor at the hot-high corner,
# not the sea-level mean (rev-2 A-28): n_pk = ratio x (a_mean/g + sin theta)
A_RAIL_SHOE = pd.CAT_PEAK_TO_MEAN * (pd.launch_case(h=pd.FIELD_ELEV_MAX, dT=pd.DT_HOT)["a_g"]
                                     + math.sin(math.radians(pd.CAT_RAIL_ELEV_DEG)))   # g, corner peak
P_SHOE_ULT = SF_ULT * A_RAIL_SHOE * MTOW * G0                                       # N, ultimate, forward


def joint_report(M_ult, V_ult):
    print()
    print("=" * 78)
    print("4. JOINTS AND FITTINGS")
    print("=" * 78)
    sp = spar_size(M_ult, V_ult)
    # 4a wing root: two-piece wing on a carry-through, caps bolted in double shear
    P_cap = M_ult / sp["h"]
    bolt_cap = N_ROOT_BOLT * 2 * (math.pi * D_ROOT_BOLT ** 2 / 4) * TAU_BOLT_A4
    brg = P_cap / (N_ROOT_BOLT * D_ROOT_BOLT * T_ROOT_LUG)
    print(f"  4a wing root: cap load at ultimate {P_cap/1000:.2f} kN; {N_ROOT_BOLT} x M{D_ROOT_BOLT*1000:.0f} A4-70 double shear "
          f"{bolt_cap/1000:.2f} kN -> MS {bolt_cap/P_cap-1:+.2f}")
    print(f"      bearing {brg/1e6:.0f} MPa on {T_ROOT_LUG*1000:.2f} mm lug (`lam`) vs {SIG_BRG_WET/1e6:.0f} design -> "
          f"MS {SIG_BRG_WET/brg-1:+.2f} (x{SF_COMPOSITE_ATT} attachment factor {'MET' if SIG_BRG_WET/brg >= SF_COMPOSITE_ATT else 'FAILED'})")
    # 4b catapult shoe
    a_rail, P_shoe = A_RAIL_SHOE, P_SHOE_ULT        # corner peak (module level, A-28)
    P_shoe_side = SF_ULT * 0.5 * MTOW * G0        # 0.5 g side/vertical on the rail — ASSUMED
    shoe_bolt = N_SHOE_BOLT * (math.pi * D_SHOE_BOLT ** 2 / 4) * TAU_BOLT_A4
    brg_shoe = P_shoe / (N_SHOE_BOLT * D_SHOE_BOLT * T_FITTING)
    print(f"  4b catapult shoe: corner peak {a_rail:.2f} g x {MTOW:.2f} kg x {SF_ULT} = {P_shoe/1000:.2f} kN ultimate, "
          f"into the pack-bay keel frame")
    print(f"      {N_SHOE_BOLT} x M{D_SHOE_BOLT*1000:.0f} single shear {shoe_bolt/1000:.2f} kN -> MS {shoe_bolt/P_shoe-1:+.2f}; "
          f"bearing {brg_shoe/1e6:.0f} MPa -> MS {SIG_BRG_WET/brg_shoe-1:+.2f}")
    print(f"      the shoe load passes THROUGH the pack: {a_rail:.2f} g on {pd.PACK_MASS:.2f} kg = "
          f"{a_rail*pd.PACK_MASS*G0:.0f} N on the pack retention, every launch (fatigue: R-SD-SHOE-1)")
    # 4c pack retention, crash case
    P_crash = SF_ULT * N_CRASH_FWD * pd.PACK_MASS * G0
    print(f"  4c pack retention, USAR.561 emergency landing {N_CRASH_FWD:.0f} g fwd on {pd.PACK_MASS:.2f} kg: "
          f"{P_crash/1000:.2f} kN ultimate forward — the largest single load in the aircraft,")
    print(f"      and it arrives at the gimbal bulkhead. Layer 1's {pd.STRUCT_PACK_FRAC:.0%} pack-mount allowance "
          f"({pd.STRUCT_PACK_FRAC*pd.PACK_MASS:.2f} kg) is install's build-up, carried by layer 1; the keel is `lam`'s and `install`'s (R-SD-PACK-1, A-8).")
    # 4d booms
    P_t_ult, L_gust, L_trim = tail_load_ult()
    bm = boom_sizing(P_t_ult / 2)
    print(f"  4d tail booms: tail ultimate {P_t_ult:.0f} N (gust {L_gust:.0f} + trim {L_trim:.0f}, x{SF_ULT}), "
          f"{P_t_ult/2:.0f} N per boom on a {bm['L']:.2f} m cantilever -> {bm['M']:.0f} Nm")
    print(f"      {BOOM_OD*1000:.0f} mm tube, wall {bm['t']*1000:.2f} mm: {bm['sig']/1e6:.0f} MPa vs {SIG_TUBE/1e6:.0f}, "
          f"tip deflection at limit {bm['defl']*1000:.1f} mm, {bm['mass']:.3f} kg each, f1 {bm['f1']:.1f} Hz")
    print(f"      R-SD-BOOM: the boom's first bending mode carries the tail; `flutter` needs it as a")
    print(f"      measured frequency, and this is the tube it must be measured on.")
    # 4e gimbal mount
    P_gimbal_land = SF_ULT * 6.0 * pd.GIMBAL_MASS * G0     # 6 g landing on the airbag — ASSUMED
    print(f"  4e gimbal mount: {pd.GIMBAL_MASS:.2f} kg at 6 g airbag landing x{SF_ULT} = {P_gimbal_land:.0f} N; "
          f"the turret's own shock rating is quote-only (R-PD-GIMBAL-G)")
    return dict(P_cap=P_cap, bolt_cap=bolt_cap, brg=brg, P_shoe=P_shoe, boom=bm,
                P_crash=P_crash, P_t_ult=P_t_ult)


# ───────────────────────────────────────────────────── 5. static stability
SM_GATE_LO = pd.SM_GATE
SM_GATE_HI = pd.SM_GATE_HI
DEPS_DA_HANDBOOK = pd.deps_da_handbook()
# `isr`/`dyn` will publish a lattice downwash; until then the handbook value
# is the only one and the band is degenerate. The symbol exists so the band
# has somewhere to land.
DEPS_DA_VLM = None


def neutral_point(deps_da=None):
    return pd.neutral_point(deps_da)


def trim(cg_frac, V=None, rho=pd.RHO_SL, i_t_deg=I_TAIL_DEG, m=MTOW):
    """Longitudinal trim: the tail CL and elevator angle needed at (cg, V).
    Returns (CL_w, CL_t, delta_e deg, alpha deg)."""
    V = V_CRUISE if V is None else V
    q = 0.5 * rho * V * V
    a_w, a_t = pd.wing_lift_slope(), pd.tail_lift_slope()
    deps = DEPS_DA_HANDBOOK
    x_np, _, _, _, dfuse = neutral_point()
    CL_tot = m * G0 / (q * S)
    Vh = pd.VH_EFF * pd.ETA_TAIL
    # moment about the CG: Cm = Cm0 + CL_w (cg - ac_w) - Vh CL_t = 0
    # CL_w = a_w (alpha - alpha0); CL_t = a_t (alpha (1-deps) + i_t - eps0) + tau de
    # Solve for alpha with elevator at zero, then the elevator for the residual.
    alpha0 = math.radians(-3.5)
    eps0 = 2 * 0.2 / (math.pi * AR)     # downwash at zero wing lift — small
    i_t = math.radians(i_t_deg)
    tau_e = 0.55                          # elevator effectiveness, 35% chord flap
    # two unknowns (alpha, de): lift and moment. Solve linear 2x2.
    # L: a_w(alpha-alpha0) + Vh/ (l/c)... use total lift = CL_w + (S_t/S) eta CL_t
    st = pd.S_HT / S * pd.ETA_TAIL
    A11 = a_w + st * a_t * (1 - deps)
    A12 = st * a_t * tau_e
    b1 = CL_tot + a_w * alpha0 - st * a_t * (i_t - eps0)
    x_ac = pd.X_AC_WING - dfuse
    A21 = a_w * (cg_frac - x_ac) - Vh * a_t * (1 - deps)
    A22 = -Vh * a_t * tau_e
    b2 = -pd.CM0_AIRFOIL - a_w * (-alpha0) * (cg_frac - x_ac) + Vh * a_t * (i_t - eps0)
    det = A11 * A22 - A12 * A21
    alpha = (b1 * A22 - A12 * b2) / det
    de = (A11 * b2 - A21 * b1) / det
    CL_w = a_w * (alpha - alpha0)
    CL_t = a_t * (alpha * (1 - deps) + i_t - eps0) + tau_e * a_t * de
    return CL_w, CL_t, math.degrees(de), math.degrees(alpha)


def tail_incidence_for_zero_elevator(cg_frac=None, V=None):
    """The tail incidence that trims the design cruise at the mid CG with the
    elevator at zero — solved, so I_TAIL_DEG is not a guess."""
    cg_frac = 0.5 * (CG_FWD + CG_AFT) if cg_frac is None else cg_frac
    lo, hi = -15.0, 10.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        de = trim(cg_frac, V=V, i_t_deg=mid)[2]
        if de > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


DE_MAX = 25.0             # deg elevator travel — ASSUMED
DE_RESERVE = 0.7          # fraction of travel usable for trim (the rest for manoeuvre)


def stability_report():
    print()
    print("=" * 78)
    print("5. STATIC STABILITY AND TRIM")
    print("=" * 78)
    x_np, a_w, a_t, deps, dfuse = neutral_point()
    print(f"  neutral point {x_np:.2%} MAC on the handbook downwash {deps:.3f} (a_w {a_w:.3f}, a_t {a_t:.3f}, "
          f"pod {-dfuse:+.2%}); no lattice value yet — R-SD-NP")
    print(f"  CG envelope {CG_FWD:.2%} .. {CG_AFT:.2%} MAC from what is fitted:")
    for name, mm, xx, f, zz in CG_CASES:
        print(f"    {name:52s}{mm:7.2f} kg  {f:6.2%}  SM {x_np - f:6.2%}")
    print(f"  static margin fwd {x_np-CG_FWD:.2%} / aft {x_np-CG_AFT:.2%} against gates {SM_GATE_HI:.0%} / {SM_GATE_LO:.0%} -> "
          f"{'MET' if SM_GATE_LO <= x_np-CG_AFT and x_np-CG_FWD <= SM_GATE_HI else 'FAILED'}")
    it = tail_incidence_for_zero_elevator()
    print(f"  tail incidence for zero elevator at cruise, mid CG: {it:.2f} deg (adopted I_TAIL_DEG {I_TAIL_DEG:.1f})")
    print(f"  trim across the envelope at V_C {V_CRUISE:.2f} EAS and at 1.1 V_S1 {1.1*V_S1:.2f}:")
    print(f"  {'case':52s}{'V':>6s}{'alpha':>7s}{'CL_w':>7s}{'CL_t':>7s}{'d_e':>7s}")
    worst = 0.0
    for name, mm, xx, f, zz in CG_CASES:
        for V in (V_CRUISE, 1.1 * V_S1):
            CL_w, CL_t, de, al = trim(f, V=V, m=mm)
            worst = max(worst, abs(de))
            print(f"  {name[:50]:52s}{V:6.2f}{al:7.2f}{CL_w:7.3f}{CL_t:7.3f}{de:7.2f}")
    print(f"  largest trim deflection {worst:.2f} deg of {DE_MAX*DE_RESERVE:.1f} available "
          f"({DE_RESERVE:.0%} of {DE_MAX:.0f}) -> {'MET' if worst <= DE_MAX*DE_RESERVE else 'FAILED: R-SD-TRIM'}")
    return x_np, worst


# ─────────────────────────────────────────────────── 6. control authority
DA_MAX = 20.0             # deg aileron — ASSUMED
DR_MAX = 25.0
TAU_A = 0.45              # 25% chord flap effectiveness — handbook
CLP_FACTOR = -0.5         # roll damping Clp for AR 10 — handbook (-a_w/12 * (1+3 taper)/(1+taper))
PB2V_REQ = 0.07           # rad, MIL-F-8785C class I-ish helix angle floor — ASSUMED
V_XWIND_LAUNCH = 8.0      # m/s crosswind at launch — ASSUMED requirement


def roll_authority(V=None):
    V = V_CRUISE if V is None else V
    a_w = pd.wing_lift_slope()
    # aileron rolling moment coefficient: Cl_da = 2 a_w tau / (S b) * int c y dy over the aileron span
    y1 = (1 - pd.FRAC_AILERON_B) * B / 2
    y2 = B / 2
    n = 100
    integ = 0.0
    for i in range(n):
        y = y1 + (y2 - y1) * (i + 0.5) / n
        integ += chord_planform(y) * y * (y2 - y1) / n
    Cl_da = 2 * a_w * TAU_A * integ / (S * B)
    Clp = CLP_FACTOR * a_w / 12 * (1 + 3 * TAPER) / (1 + TAPER) / (-0.5)  # normalise
    Clp = -a_w / 12 * (1 + 3 * TAPER) / (1 + TAPER)
    pb2v = -Cl_da * math.radians(DA_MAX) / Clp
    p = pb2v * 2 * V / B
    return Cl_da, Clp, pb2v, math.degrees(p)


def yaw_authority(V=None):
    V = 1.2 * V_S1 if V is None else V
    a_v = pd.A0_2D * pd.AR_VT / (pd.AR_VT + 2 * (pd.AR_VT + 4) / (pd.AR_VT + 2))
    Cn_dr = pd.VV_EFF * a_v * 0.5 * pd.ETA_TAIL           # rudder on both fins, tau 0.5
    # crosswind sideslip at launch exit
    beta = math.atan2(V_XWIND_LAUNCH, V)
    # weathercock: Cn_beta ~ Vv a_v eta - pod term
    Cn_beta = pd.VV_EFF * a_v * pd.ETA_TAIL - 0.0015     # pod destabilising — ASSUMED small
    dr_needed = math.degrees(Cn_beta * beta / Cn_dr)
    return Cn_dr, Cn_beta, math.degrees(beta), dr_needed


def crosswind_limit(V=None):
    """The crosswind the rudder can hold at DR_MAX at 1.2 V_S1."""
    V = 1.2 * V_S1 if V is None else V
    Cn_dr, Cn_beta, _, _ = yaw_authority(V)
    beta_max = Cn_dr * math.radians(DR_MAX) / Cn_beta
    return V * math.tan(beta_max)


def control_report(x_np):
    print()
    print("=" * 78)
    print("6. CONTROL AUTHORITY")
    print("=" * 78)
    Cl_da, Clp, pb2v, p = roll_authority()
    print(f"  ailerons {pd.FRAC_AILERON_C:.0%} chord over the outer {pd.FRAC_AILERON_B:.0%} semi-span, +/-{DA_MAX:.0f} deg:")
    print(f"    Cl_da {Cl_da:.4f}/rad, Clp {Clp:.3f}, pb/2V {pb2v:.3f} rad (floor {PB2V_REQ}), "
          f"{p:.1f} deg/s at V_C -> {'MET' if pb2v >= PB2V_REQ else 'FAILED'}")
    p_s = roll_authority(1.2 * V_S1)[3]
    print(f"    at 1.2 V_S1: {p_s:.1f} deg/s — the roll rate on the rail exit, in a gust")
    Cn_dr, Cn_b, beta, dr = yaw_authority()
    print(f"  fins x2, rudders +/-{DR_MAX:.0f} deg: Cn_dr {Cn_dr:.4f}, Cn_beta {Cn_b:.4f} per rad")
    print(f"    {V_XWIND_LAUNCH:.0f} m/s crosswind at 1.2 V_S1 = {beta:.1f} deg sideslip; rudder to hold it {dr:.1f} deg "
          f"-> {'MET' if dr <= DR_MAX else 'FAILED'}")
    xw = crosswind_limit()
    print(f"    crosswind LIMIT at rail exit {xw:.1f} m/s (R-SD-XWIND: the rail is pointed into wind and the")
    print(f"    autopilot crabs; this is the sideslip the fins hold, and `ops` writes the launch limit on it)")
    # dutch roll proxy
    Cl_beta = -(pd.DIHEDRAL * 0.0002 * 57.3) - 0.0005 * 0 - 0.02    # dihedral + high wing — handbook
    print(f"  Cl_beta {Cl_beta:.4f} (2 deg dihedral + high wing), |Cl_beta/Cn_beta| {abs(Cl_beta/Cn_b):.2f} "
          f"({'dutch-roll prone' if abs(Cl_beta/Cn_b) > 1.5 else 'in band'}); `dyn` computes the modes")
    print(f"  the pusher gives NO propwash over the tail: authority at 1.1 V_S1 is what the table")
    print(f"  above says and no more; the elevator sees free stream, which is why the tail is at Vh {pd.VH_EFF:.2f}")


# ──────────────────────────────────────────────── 7. aeroelastic requirements
def aeroelastic_report(spar):
    print()
    print("=" * 78)
    print("7. AEROELASTICITY — stated as requirements, not results")
    print("=" * 78)
    # torsional stiffness of the box: GJ from the closed section (Bredt)
    ys = [B / 2 * i / (NSTATION - 1) for i in range(NSTATION)]
    GJs = []
    for y in ys:
        c = chord_planform(y)
        h = 0.86 * pd.TC_WING * c
        w = 0.40 * c                       # box width, 15-55% chord — ASSUMED
        A = h * w
        perim = 2 * (h + w)
        t = spar["t_web"]
        GJs.append(4 * A * A * G_WEB * t / perim)
    GJ_root = GJs[0]
    # divergence, strip theory: q_div = GJ / (e c^2 a_w ... ) crude: q_D = pi^2 GJ /(4 l^2 c^2 e a)
    e = 0.10 * MAC                        # ac ahead of elastic axis — ASSUMED
    l = B / 2
    q_div = math.pi ** 2 * GJ_root / (4 * l * l * MAC * e * pd.wing_lift_slope())
    V_div = math.sqrt(2 * q_div / pd.RHO_SL)
    print(f"  box GJ at root {GJ_root:,.0f} Nm^2 (web-thickness skins, Bredt, 40% chord box — ASSUMED)")
    print(f"  strip-theory divergence {V_div:.1f} m/s EAS vs 1.2 V_D {1.2*V_D:.1f} -> "
          f"{'MET' if V_div >= 1.2*V_D else 'FAILED'} (crude; `flutter` computes it)")
    print(f"  R-SD-FLUT-1: V_flutter >= 1.2 V_D = {1.2*V_D:.1f} m/s EAS with all surfaces mass-balanced; "
          f"the {pd.B_SPAN:.2f} m span and 50 mm booms make the TAIL the likely binding case, not the wing.")
    print(f"  R-SD-GVT-1: first wing bending, first wing torsion, first boom bending, tail on booms —")
    print(f"  measured by GVT before first flight; the notch `fcs` needs is centred on them.")
    return GJ_root, V_div


# ──────────────────────────────────────────────────────────── 8. recovery
CD_CANOPY = 0.75          # cross canopy, Knacke table 5-2
CX_OPEN = 1.1             # opening-force coefficient, cross, infinite mass
RHO_LAND = pd.isa(pd.FIELD_ELEV_DESIGN)[0]
RHO_LAND_MTN = pd.isa(pd.FIELD_ELEV_MAX)[0]
GIMBAL_G_LAND = 6.0       # g the turret may see on the airbag — ASSUMED (R-PD-GIMBAL-G)
AIRBAG_ETA = 0.65         # stroke efficiency of a vented bag — Knacke ch. 6
V_DEPLOY_MAX = V_D        # the worst deployment: a V_D upset


def canopy_area(m=MTOW, v_sink=pd.RECOVERY_SINK_V, rho=RHO_LAND_MTN):
    return 2 * m * G0 / (rho * v_sink ** 2 * CD_CANOPY)


def opening_shock(S_c, V=V_DEPLOY_MAX, rho=pd.RHO_SL):
    """Infinite-mass bound, Knacke eq. 5-52: F = q S Cd Cx."""
    q = 0.5 * rho * V * V
    return q * S_c * CD_CANOPY * CX_OPEN


def airbag_stroke(v_sink=pd.RECOVERY_SINK_V, g_allow=GIMBAL_G_LAND):
    return v_sink ** 2 / (2 * g_allow * G0 * AIRBAG_ETA)


def recovery_report():
    print()
    print("=" * 78)
    print("8. RECOVERY — parachute + airbag on a gimbal-carrying belly")
    print("=" * 78)
    S_c = canopy_area()
    D_c = math.sqrt(4 * S_c / math.pi)
    print(f"  canopy for {pd.RECOVERY_SINK_V:.1f} m/s at {MTOW:.2f} kg at the {pd.FIELD_ELEV_MAX:,.0f} m field "
          f"(rho {RHO_LAND_MTN:.3f}): S_o {S_c:.2f} m^2, D_o {D_c:.2f} m, cross, C_D {CD_CANOPY}")
    F_open = opening_shock(S_c)
    n_open = F_open / (MTOW * G0)
    print(f"  full-open at V_D {V_D:.2f} m/s EAS, infinite-mass bound: {F_open/1000:.1f} kN = {n_open:.1f} g "
          f"— against a wing built for {N_LIMIT_POS:.2f} g limit -> {'MET' if n_open <= N_LIMIT_POS else 'FAILED'}")
    v_open_ok = math.sqrt(2 * N_LIMIT_POS * MTOW * G0 / (pd.RHO_SL * S_c * CD_CANOPY * CX_OPEN))
    print(f"  the speed a full-open deployment can be taken at: {v_open_ok:.2f} m/s EAS "
          f"({v_open_ok/V_S1:.2f} V_S1) -> {'flyable' if v_open_ok >= 1.1*V_S1 else 'NOT FLYABLE: reefing required, R-SD-REEF'}")
    st = airbag_stroke()
    print(f"  airbag: {pd.RECOVERY_SINK_V:.1f} m/s onto {GIMBAL_G_LAND:.0f} g (the turret's assumed limit) at eta "
          f"{AIRBAG_ETA} -> stroke {st*1000:.0f} mm; the turret sits {pd.GIMBAL_EXPOSED*pd.GIMBAL_D*1000:.0f} mm "
          f"proud of the belly, so the bag must hold the pod {st*1000 + pd.GIMBAL_EXPOSED*pd.GIMBAL_D*1000:.0f} mm off the ground at contact")
    E_land = 0.5 * MTOW * pd.RECOVERY_SINK_V ** 2
    print(f"  landing energy {E_land:.0f} J; a {pd.RECOVERY_SINK_V:.1f} m/s landing is a LIMIT load and carries x{SF_ULT}")
    m_rec = 0.06 * S_c + 0.45 + 0.35 * st * 2      # canopy 60 g/m^2 + bag/pilot/riser + airbag — ASSUMED
    print(f"  mass estimate: canopy + bag + bridle {0.06*S_c+0.45:.2f} kg, airbag {0.35*st*2:.2f} kg -> {m_rec:.2f} kg "
          f"(layer 1 carries {pd.REC_FRAC*pd._SIZED['m']:.2f}); `rec` converges the fixed point")
    # The minimum safe deployment height is `rec`'s integrated V_D upset (307 m
    # in v1); the 2 s + 3 s + 40 m placeholder v1 printed here was a third of it
    # and is deleted rather than corrected (A-30).
    print(f"  minimum safe deployment height: owned by `rec` (integrated V_D upset, staged opening)")
    print(f"  R-SD-GIMBAL-LAND: the turret shall either retract above the airbag contact plane or be")
    print(f"  qualified to {GIMBAL_G_LAND:.0f} g x {SF_ULT} on its mount; the cooled dewar is the fragile item.")
    return dict(S_c=S_c, D_c=D_c, F_open=F_open, n_open=n_open, v_open_ok=v_open_ok,
                stroke=st, m_rec=m_rec)


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(V_S1 < V_CRUISE < V_CMAX < V_D and V_A > V_S1, "speed ordering")
    ok(N_LIMIT_POS >= N_LIMIT_MANOEUVRE, "limit factor at least the floor")
    ok(N_LIMIT_NEG <= N_LIMIT_NEG_MIN, "negative factor at most the floor")
    ok(N_LIMIT_NEG >= N_ATTAINABLE_NEG - 1e-9, "negative factor attainable")
    npos, nneg, Kg, mu = gust_n(V_CRUISE, UDE_VC)
    ok(0 < Kg < 1 and abs((npos - 1) + (nneg - 1)) < 1e-12, "gust symmetric about 1 g")
    ok(gust_n(0.0, UDE_VC)[0] == 1.0, "zero speed -> 1 g")
    ys, w, sh, mo = spanwise_loads(1.0)
    ok(abs(sh[0] - (MTOW * G0 / 2 * (1 - W_MASS_FRAC) - pd.MAST_GIMBAL_MASS * G0)) < 1.0,
       "root shear at 1 g = half the relieved weight less the hung mass")
    dy = ys[1] - ys[0]
    ok(abs(sh[-1]) <= abs(w[-1]) * dy + 1e-9 and abs(mo[-1]) <= abs(sh[-1]) * dy + 1e-9,
       "free tip (one station's worth of running load at most)")
    ok(all(mo[i] >= mo[i + 1] - 1e-9 for i in range(len(mo) - 1)), "moment monotone inboard")
    ok(spanwise_loads(2.0)[3][0] > spanwise_loads(1.0)[3][0], "moment grows with n")
    ok(abs(relief_invariance(0.5)["dM"]) < 1e-9, "relief invariance holds")
    ys, w, sh, mo = spanwise_loads(N_LIMIT_POS * SF_ULT)
    sp = spar_size(mo[0], sh[0])
    ok(sp["A_cap"] >= max(sp["A_str"], sp["A_stiff"], sp["A_crip"]) - 1e-15, "cap is the max of three")
    ok(sp["tau_applied"] <= TAU_WEB and sp["tau_applied"] <= sp["tau_cr"], "web does not fail or buckle")
    ok(abs(tip_deflection(sp["A_stiff"]) - DEFL_LIMIT * B / 2) / (DEFL_LIMIT * B / 2) < 1e-3,
       "stiffness cap reproduces the deflection limit by construction")
    ok(tip_deflection(2 * sp["A_cap"]) < tip_deflection(sp["A_cap"]), "stiffer cap deflects less")
    ok(spar_size(2 * mo[0], 2 * sh[0])["A_cap"] > sp["A_cap"], "more load -> more cap")
    bm = boom_sizing(tail_load_ult()[0] / 2)
    ok(bm["sig"] <= SIG_TUBE, "boom at or below its allowable")
    ok(bm["f1"] > 5.0, "boom first bending above 5 Hz")
    x_np = neutral_point()[0]
    ok(x_np > CG_AFT and x_np - CG_AFT >= SM_GATE_LO, "aft margin gate")
    ok(x_np - CG_FWD <= SM_GATE_HI, "forward margin gate")
    it = tail_incidence_for_zero_elevator()
    ok(abs(it - I_TAIL_DEG) < 0.5, f"tail incidence {it:.2f} vs adopted {I_TAIL_DEG:.1f}: re-set I_TAIL_DEG")
    de_mid = trim(0.5 * (CG_FWD + CG_AFT))[2]
    ok(abs(de_mid) < 1.0, "elevator near zero at mid CG at cruise")
    ok(trim(CG_FWD)[2] < trim(CG_AFT)[2], "forward CG needs more nose-up (negative... sign) elevator than aft")
    _, _, pb2v, _ = roll_authority()
    ok(pb2v > 0, "positive roll helix")
    ok(crosswind_limit() > 0 and crosswind_limit() < V_XWIND_LAUNCH,
       "the crosswind limit is computed and is below the 8 m/s requirement (a published failure)")
    S_c = canopy_area()
    ok(abs(canopy_area(m=2 * MTOW) - 2 * S_c) < 1e-9, "canopy area linear in mass")
    ok(opening_shock(S_c, V=0.0) == 0.0, "no shock at zero speed")
    ok(airbag_stroke(g_allow=12.0) < airbag_stroke(), "more g allowed -> less stroke")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("V_CMAX = 1.30 V_C", "the mapper has no fast leg; the maximum operating speed is a decision, written as one."),
    ("negative CLmax = 0.8 CLmax, tail trim arm 15% MAC in the tail load, 0.5 g rail side load",
     "handbook proportions for the load cases."),
    ("T_FITTING 4 mm, boom OD 50 mm, tube allowables E 110 GPa / 400 MPa, 15% boom fitting mass",
     "class figures for a rolled carbon tube; `lam` owns the laminate."),
    ("elevator tau 0.55, aileron tau 0.45, DE_MAX 25, DA_MAX 20, DR_MAX 25, 70% trim reserve, pb/2V 0.07, 8 m/s crosswind",
     "control-surface effectiveness and travel are handbook; the crosswind is a requirement written here."),
    ("box 40% chord, e = 0.10 MAC, G_WEB 12 GPa", "the torsion box the divergence estimate uses; `flutter` and `lam` replace it."),
    ("cross canopy C_D 0.75, Cx 1.1, airbag eta 0.65, 6 g on the turret, recovery mass 60 g/m^2 + 0.45 kg",
     "Knacke class figures and an assumed gimbal landing limit (R-PD-GIMBAL-G)."),
]


def main():
    envelope_report()
    loads_report()
    ys, w, sh, mo = spanwise_loads(N_LIMIT_POS * SF_ULT)
    spar = spar_report(mo[0], sh[0])
    joint_report(mo[0], sh[0])
    x_np, worst = stability_report()
    control_report(x_np)
    aeroelastic_report(spar)
    recovery_report()
    selfcheck()
    print()
    print("=" * 78)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 78)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 78)
    print("REQUIREMENTS ISSUED BY THIS LAYER")
    print("=" * 78)
    for r in ("R-SD-NP      a computed downwash gradient (lattice) to band the neutral point; the handbook is alone.",
              "R-SD-SHOE-1  the catapult shoe load passes through the pack retention every launch: fatigue spectrum.",
              "R-SD-PACK-1  the 9 g forward pack retention is the largest load in the aircraft and has no structure sized for it.",
              "R-SD-BOOM    boom first bending measured; `flutter` binds on the tail, not the wing.",
              "R-SD-FLUT-1  V_flutter >= 1.2 V_D, all surfaces balanced.   R-SD-GVT-1 four modes measured before flight.",
              "R-SD-REEF    if the full-open deployment speed is below 1.1 V_S1, `rec` must reef.",
              "R-SD-GIMBAL-LAND the turret retracts above the airbag plane or is qualified to the landing g.",
              "R-SD-XWIND   the launch crosswind limit the fins give is below the 8 m/s requirement; `ops` owns it.",
              "R-SD-REC-MASS the recovery estimate here exceeds layer 1's row; `rec` converges the fixed point and `mass` composes it."):
        print(f"  {r}")


if __name__ == "__main__":
    main()
