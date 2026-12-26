#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — POWERTRAIN AND PACK INSTALLATION, LAYER 3 (`install`)
====================================================================

The pusher installation at the motor bulkhead, the cooling of the ESC, the
motor and the pack on the hot day and at the mountain corner, the pack as a
structure (cell block, interconnect, crash-retention keel, catapult-shoe path,
swap access) and the high-current bus from the pack to the ESC — for the 26E
ISR mapper. Imports layer 1 (`fischer26e_pd.py`) and layer 2
(`fischer26e_sd.py`) and never redefines a number that exists there. The
propulsion module (`fischer26e_prop.py`) is imported under a guard: when it is
present its climb and static points (bus current, motor losses, winding
temperature, the propeller it chose) are used and cross-checked; when it is
absent the same quantities come from layer 1's motor model and the report says
which it used.

WHAT THIS IS
------------
The installation layer: it closes the layer-1 rows "motor + ESC + propeller +
mount" and "pack mounting + crash retention" with build-ups by geometry, sizes
the motor bulkhead and its four bolts against the ultimate load factors, the
thrust, the torque, the gyroscopic moment, the USAR.561 forward crash case and
a one-blade-out unbalance, checks the propeller against the booms and the
ground at airbag contact, sizes an ESC heatsink in a ram duct by a stated
Nusselt correlation and re-runs it at +50 C and at 4,700 m, puts a two-
resistance thermal model on the outrunner in the pod's wake, computes the
pack's self-heating at the max-power climb and its convective path for `env`,
builds layer 1's pack block cell by cell with its nickel and copper interconnect
sized to a stated resistance rule, sizes the crash keel and the frames the
R-SD-PACK-1 and R-SD-SHOE-1 loads pass through at `sd`'s allowables, states a
tool-free pack swap with a timed sequence and a rated connector, and gauges
the high-current bus by a computed still-air ampacity and a stated voltage-
drop limit. It publishes `installation_items()` so `mass` can compose the two
groups, and the thermal and electrical interfaces `env` and `sys` need.

WHAT THIS IS NOT
----------------
Not a laminate schedule, not a CFD of the pod wake, not a thermal test. The
ESC junction temperature, the winding temperature, the pack's hot-day rise and
the bus ampacity are single-node handbook estimates whose constants are
ASSUMED and marked; where the only honest answer is a chamber, a bench or a
crash sled the file states a REQUIREMENT `R-INSTALL-<n>` with an acceptance
number rather than a computed margin. The heater film and the cold-soak case
are `env`'s; the full loom is `sys`'s; the propeller map is `prop`'s.

METHOD AND SOURCES
------------------
Load factors, crash cases, the ultimate factor and the materials are layer 2's
(STANAG 4671 USAR.303/.337/.561, the family's wet-laid carbon allowables).
Plates by Roark, *Formulas for Stress and Strain* (clamped circular plate,
central load; sandwich flexural rigidity D = E_f t_f d^2 / 2). Fitting factor
USAR.625. A4-70 stainless bolt properties from ISO 3506-1; 6061-T6 from
MMPDS-01 table 3.6.2.0(b). Forced convection by the laminar flat-plate
correlation Nu_L = 0.664 Re_L^0.5 Pr^(1/3) (Incropera & DeWitt, *Fundamentals
of Heat and Mass Transfer*, eq. 7.30, valid Re_L < 5e5), the rotating-cylinder
correlation Nu_D = 0.133 Re_w^(2/3) Pr^(1/3) (Kays & Bjorklund, Trans. ASME
1958, Re_w > 8e3), natural convection on a horizontal cylinder by Morgan's
banded Nu = C Ra^n (Morgan, Adv. Heat Transfer 11, 1975), fin efficiency by
the straight-fin closed form, and the uniform-wall heat-exchanger relation
P = m_dot c_p (T_s - T_in)(1 - exp(-NTU)). Resistivities: annealed copper
1.72e-8 ohm m (IEC 60028), nickel 6.99e-8 ohm m (Ni 200, ASTM B162); copper
temperature coefficient 0.393 %/K (IEC 60287). Wire gauge from the ASTM B258
AWG definition. Momentum-theory induced velocity at the disc. Layer 2's
joint_report() and recovery_report() are called for their return values
through a stdout capture (io + contextlib, stdlib) so their listings do not
appear in this one. Everything assumed rather than derived or cited is marked
ASSUMED in the output and is listed at the end.

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now sizes a ~58 kg, 2.0 h aircraft on a 12S20P pack placed hard against
the turret well (R-PD-CG), with R-PD-MOTOR: a motor giving MOTOR_POWER_FACTOR x
the U11's WOT shaft power, which `prop` solves as a torque- and KV-scaled U11.
This revision rebuilds the motor group on that motor (mass, bell length, mount,
heatsink at the new climb current), the pack module on layer 1's pack (a parallel
group that cannot span the block's width is tiled as a narrower rectangle), the retention at the new crash and shoe
loads, the bus over the new pack-to-ESC distance, exports MOTOR_GROUP_MASS as
its ITEMS sum (v1 cross-audit A-7), cites env's foam thickness (A-13), and
publishes every figure layer 1 carries from this module in a section named
RE-BASELINE 2 CONVERGENCE.

REVISION 3 (2026-09-29) — cross-audit A-8, A-9, A-46, A-52
----------------------------------------------------------
A-8/A-9: the keel and the retention frames are `lam`'s, laid on one pack load
set (lam.PACK_LOADS); this file imports the keel (guarded) and carries only the
pack hardware. PACK_STRUCT_MASS is the 'pack mounting' row = lam.M_KEEL_LAM +
M_PACK_HARDWARE; the frames are inside lam.M_POD_LAM. A-46: ONE ESC loss model
(prop.esc_loss) and ONE winding thermal model (this file's network, its
winding-to-bell resistance anchored on the motor's rating through prop's anchor
statement); the sink is re-sized on the agreed loss, and the hot-field climb
is solved on prop's WOT points with a torque-current limit where either limit
binds, and its cost in on-station time on layer 1's bookkeeping. A-52: env owns
the pack conductance; UA_PACK cites it, the foam-only figure is SUPERSEDED.
"""
import math
import io
import sys
import contextlib
import fischer26e_pd as pd
import fischer26e_sd as sd

# layer-3 sibling: used when present AND complete, never required. Siblings are
# re-baselined concurrently, so a prop that imports but lacks any symbol this
# file reads (a mid-edit or an older revision) is treated as absent, and the
# report says why.
_PROP_NEEDS = ("PROP", "PROP_D", "PROP_D_IN", "PROP_MASS_BUILT", "X_HUB", "HUB_MASS", "RPM_CRUISE",
               "CLIMB_PTS", "T_STATIC_SL_N", "STATIC_SL", "STATIC_SL_HOT", "LAUNCH_PT", "CORNER_HOT",
               "BRIEF_HOT", "T_WIND_MAX", "esc_loss", "iron_loss", "MOTOR", "MOTOR_MASS", "MOTOR_KQ",
               "RM", "KV", "I_MAX", "ESC_P_QUIESCENT", "rm_at", "wot_point", "climb_speed", "T_WIND_RATED",
               "T_AMB_RATED", "V_COOL_REF")
try:
    with contextlib.redirect_stdout(io.StringIO()):
        import fischer26e_prop as prop
    PROP_STATUS = [a for a in _PROP_NEEDS if not hasattr(prop, a)]
except Exception as _e:                # ImportError, or a sibling that fails to import
    prop = None
    PROP_STATUS = [f"import failed: {type(_e).__name__}"]
HAVE_PROP = not PROP_STATUS
if not HAVE_PROP:
    prop = None

# REVISION 3 (A-8/A-9): `lam` owns every pod laminate — the pack keel and the
# retention frames included — sized on ONE pack load set. This file imports the
# keel for the mounting row and carries only the hardware. lam imports pd and sd
# only, so the import is acyclic (env and loft import this file; flutter and mfg
# import lam). Guarded like prop: a lam mid-edit or missing a symbol is absent.
_LAM_NEEDS = ("M_KEEL_LAM", "KEEL", "KEEL_SPAN", "KEEL_L", "PACK_LOADS", "P_SHOE", "P_PACK_LAUNCH_LIMIT",
              "RETENTION_SPLIT", "M_RETENTION_FRAMES_LAM", "PACK_AFT_FRAME", "X_RET_FWD", "X_RET_AFT")
try:
    with contextlib.redirect_stdout(io.StringIO()):
        import fischer26e_lam as lam
    LAM_STATUS = [a for a in _LAM_NEEDS if not hasattr(lam, a)]
except Exception as _e:                # ImportError, or a sibling that fails to import
    lam = None
    LAM_STATUS = [f"import failed: {type(_e).__name__}"]
HAVE_LAM = not LAM_STATUS
if not HAVE_LAM:
    lam = None


def _wrap(text, indent="  ", hang="     ", width=96):
    """Word-fill a prose line to the listing width; the first line gets
    `indent`, continuation lines `hang`. Tables are never passed through it."""
    lines, cur, filled = [], indent, False
    for w in text.split():
        if filled and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = hang + w
        else:
            cur = cur + (" " if filled else "") + w
        filled = True
    lines.append(cur)
    return "\n".join(lines)


def _quiet(fn, *a, **kw):
    """Call a layer-2 report function for its return value without its listing."""
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
RHO_SL = pd.RHO_SL
SF_ULT = sd.SF_ULT
N_LIMIT_POS = sd.N_LIMIT_POS
N_ULT = N_LIMIT_POS * SF_ULT                       # 7.17 g, the ultimate vertical factor
N_CRASH_FWD_ULT = sd.N_CRASH_FWD * SF_ULT          # 13.5 g, USAR.561 forward at ultimate
N_CRASH_DOWN_ULT = sd.N_CRASH_DOWN * SF_ULT
N_CRASH_SIDE_ULT = sd.N_CRASH_SIDE * SF_ULT
V_BUS_NOM = pd.V_BUS_NOM
V_BUS_MAX = pd.V_BUS_MAX
# The climb current: the highest bus current at any wide-open-throttle point
# prop solves on the R-PD-MOTOR motor (pack sag included); without prop,
# layer 1's U11 electrical rating scaled by R-PD-MOTOR's power factor.
if HAVE_PROP:
    _WOT = [prop.STATIC_SL, prop.STATIC_SL_HOT, prop.LAUNCH_PT, prop.CORNER_HOT, prop.BRIEF_HOT,
            *prop.CLIMB_PTS.values()]
    I_MAX_A = max(w["I_bus"] for w in _WOT)
    P_CLIMB_EL_W = max(w["P_el"] for w in _WOT)
    I_MOT_MAX_A = prop.I_MAX                        # the motor's continuous torque current
else:
    P_CLIMB_EL_W = pd.MOTOR_POWER_FACTOR * pd.MOTOR_P_MAX_W
    I_MAX_A = P_CLIMB_EL_W / pd.V_BUS_NOM
    I_MOT_MAX_A = I_MAX_A
I_CRUISE_A = (pd.P_CRUISE_W - pd.HOTEL_W) / V_BUS_NOM   # propulsion current at cruise
I_HOTEL_A = pd.HOTEL_W / V_BUS_NOM
I_HOTEL_PEAK_A = (pd.HOTEL_W + pd.CRYO_COOLDOWN_W) / V_BUS_NOM   # cryocooler cool-down
PACK = pd.PACK
R_PACK_CELLS = PACK["R_pack"]                      # cell-only DC resistance of layer 1's pack
E_UD, SIG_C_UD, SIG_T_UD = sd.E_UD, sd.SIG_C_UD, sd.SIG_T_UD
TAU_WEB, E_WEB, G_WEB = sd.TAU_WEB, sd.E_WEB, sd.G_WEB
SIG_BRG_WET, RHO_CFRP, MIN_PLY = sd.SIG_BRG_WET, sd.RHO_CFRP, sd.MIN_PLY_WET
TAU_BOLT_A4 = sd.TAU_BOLT_A4
SF_COMPOSITE_ATT = sd.SF_COMPOSITE_ATT
T_FITTING = sd.T_FITTING

# the two layer-2 loads this module carries into structure (R-SD-PACK-1, R-SD-SHOE-1)
_YS, _W, _SH, _MO = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
_JT = _quiet(sd.joint_report, _MO[0], _SH[0])
_REC = _quiet(sd.recovery_report)
P_CRASH_ULT_N = _JT["P_crash"]                     # 9 g x 1.5 on the pack, forward
P_SHOE_ULT_N = _JT["P_shoe"]                       # corner-PEAK rail g x 1.5 on MTOW, through the keel (sd 4b)
P_SHOE_LIMIT_N = P_SHOE_ULT_N / SF_ULT
P_SHOE_ON_PACK_LIMIT_N = P_SHOE_LIMIT_N * pd.PACK_MASS / MTOW   # the pack's share, every launch (the same peak g)
AIRBAG_STROKE_M = _REC["stroke"]
TURRET_PROUD_M = pd.GIMBAL_EXPOSED * pd.GIMBAL_D
V_S1 = sd.V_S1

# ───────────────────────────────────────────────── material and physical data
# (cited unless marked ASSUMED)
RHO_CU_OHM_M = 1.72e-8        # ohm m, annealed copper at 20 C — IEC 60028
RHO_NI_OHM_M = 6.99e-8        # ohm m, nickel 200 — ASTM B162
ALPHA_CU_PER_K = 0.00393      # per K, copper — IEC 60287
T_RESIST_REF_C = 20.0         # C, the temperature the resistivities are quoted at
RHO_CU_KG_M3 = 8960.0         # kg/m^3
RHO_NI_KG_M3 = 8900.0
RHO_AL_KG_M3 = 2700.0
E_AL = 69e9                   # Pa, 6061-T6 — MMPDS
SIG_AL_TY = 241e6             # Pa, 6061-T6 F_ty — MMPDS-01 table 3.6.2.0(b), A-basis
K_AL = 200.0                  # W/m K, 6063/6061 fins
SIG_A4_PROOF = 450e6          # Pa, A4-70 R_p0.2 — ISO 3506-1
FIT_FACTOR = 1.15             # USAR.625 fitting factor on the joints
CP_AIR = 1005.0               # J/kg K
PR_AIR = 0.71
K_AIR_REF = 0.0241            # W/m K at 273.15 K — Incropera table A.4
K_AIR_EXP = 0.81              # k ~ T^0.81 fit to table A.4 between 250 and 400 K
T_REF_K = 273.15
SIGMA_SB = 5.670e-8           # W/m^2 K^4
EMISSIVITY = 0.90             # silicone / anodised / painted surfaces — ASSUMED
K_FOAM = 0.035                # W/m K, closed-cell PE/PU foam — class figure
RHO_FOAM = 35.0               # kg/m^3
RHO_CORE = 80.0               # kg/m^3, PMI/Nomex core in the bulkhead — class figure
RHO_PA = 1100.0               # kg/m^3, PA12 / PA-CF printed cell holders — class figure
CP_CELL = 1000.0              # J/kg K, 21700 Li-ion cell mean — ASSUMED (band 900-1100)
E_QI_WET = 30e9               # Pa, in-plane modulus of a quasi-isotropic wet-laid
#                               carbon laminate — ASSUMED (0/90/+-45 of E_UD 95 GPa)
QI_STRENGTH_FRAC = 0.35       # design strength of a quasi-iso laminate as a fraction
#                               of the UD compression design value — ASSUMED
#                               (MIL-HDBK-17 rule of thumb, ~1/3)
SIG_QI = QI_STRENGTH_FRAC * SIG_C_UD
TAU_BOND = 8e6                # Pa, DESIGN shear of a structural epoxy paste bond on a
#                               wet-laid surface after knockdown — ASSUMED
NU_LAM = 0.30                 # Poisson's ratio for the plate formulae

# ══════════════════════════════════════════════════════ 1. the pusher install
# The motor sits BEHIND the bulkhead that closes the pod, on four standoffs, at
# pd.X_MOTOR. The propeller is the one `prop` chose when it is present, layer
# 1's diameter otherwise. The motor is R-PD-MOTOR's: the U11 class scaled in
# torque (stack length, same diameter) and KV — `prop` solves the scales; without
# prop, layer 1's own rule (torque scaled by MOTOR_POWER_FACTOR) is used.
MOTOR_KQ = prop.MOTOR_KQ if HAVE_PROP else pd.MOTOR_POWER_FACTOR
MOTOR_MASS = prop.MOTOR_MASS if HAVE_PROP else pd.MOTOR_MASS
MOTOR_SOURCE = "prop (R-PD-MOTOR solved)" if HAVE_PROP else "layer 1 (R-PD-MOTOR, mass torque-scaled)"
MOTOR_D = 0.106               # m, T-Motor U11 II class outer diameter — class figure; kept by the scaling
MOTOR_L_U11 = 0.0405          # m, U11 bell length — class figure
MOTOR_L = MOTOR_L_U11 * MOTOR_KQ   # m, active length scales with torque at the same diameter (the rule prop states)
ROTOR_MASS_FRAC = 0.60        # bell + magnets as a share of the outrunner's mass — ASSUMED
PROP_D_INST = prop.PROP_D if HAVE_PROP else pd.PROP_D
PROP_D_IN_INST = prop.PROP_D_IN if HAVE_PROP else pd.PROP_D_IN
PROP_MASS_INST = prop.PROP_MASS_BUILT if HAVE_PROP else pd.PROP_MASS
PROP_SOURCE = "prop (BEMT selection)" if HAVE_PROP else "layer 1 (PROP_D placeholder)"
R_PROP = PROP_D_INST / 2
X_HUB_FRAC = prop.X_HUB if HAVE_PROP else 0.15     # hub radius / tip radius
R_HUB = X_HUB_FRAC * R_PROP
BLADE_CHORD_STOWED = 0.035    # m, folded blade depth beside the hub — ASSUMED
R_STOWED = R_HUB + BLADE_CHORD_STOWED
PCD_MOTOR = 0.060             # m, the four-bolt pattern on the mount plate — ASSUMED
D_BULKHEAD = 0.160            # m, the pod's closing bulkhead — ASSUMED, `loft` draws it
L_STANDOFF = 0.025            # m, standoff length: the bell clears the bulkhead — ASSUMED
D_STANDOFF_MIN = 0.006        # m, the smallest standoff worth threading M5 into — ASSUMED
D_BOLT_MOUNT = 0.005          # m, M5 A4-70
A_BOLT_M5 = 14.2e-6           # m^2, ISO 898 stress area of M5
X_MOTOR_CG = pd.X_MOTOR       # layer 1's station for the motor
X_BULKHEAD = pd.L_POD         # the pod's aft end
L_OVERHANG = X_MOTOR_CG - X_BULKHEAD + 0.5 * MOTOR_L   # CG of the hung group aft of the plate
X_PROP_PLANE = X_MOTOR_CG + 0.5 * MOTOR_L + 0.020        # 20 mm hub spacer — ASSUMED
Q_PITCH_RATE = 1.0            # rad/s, the pitch rate `dyn` will size (a gust response or
#                               the flare) — STATED here, ASSUMED
Q_YAW_RATE = 0.5              # rad/s, rail-exit crosswind response — STATED, ASSUMED
G_BALANCE = 6.3e-3            # m/s, ISO 21940-11 grade G6.3 residual unbalance
BLADE_OUT_DWELL_S = 1.0       # s, the time the mount must survive one blade departed
#                               before the ESC cuts — ASSUMED (R-INSTALL-4)
F_SEPARATION = 1.3            # mount natural frequency at least this factor above the
#                               highest forcing frequency in the rpm band — ASSUMED
RPM_BAND = ((prop.RPM_CRUISE, max(v["rpm"] for v in prop.CLIMB_PTS.values()))
            if HAVE_PROP else
            (pd.prop_rpm_at(pd.V_CRUISE_DESIGN, pd.P_CRUISE_W - pd.HOTEL_W), pd.RPM_CAP))
RPM_CLIMB = (prop.CLIMB_PTS[pd.CRUISE_ALT]["rpm"] if HAVE_PROP
             else pd.prop_rpm_at(pd.CRUISE_VS_MARGIN * pd.stall_speed(MTOW, pd.RHO_CR),
                                 P_CLIMB_EL_W * pd.ETA_ESC * 0.9))
N_BLADES = prop.PROP.B if HAVE_PROP else 2
T_STATIC_N = prop.T_STATIC_SL_N if HAVE_PROP else pd.launch_case()["T_static"]
Q_SHAFT_MAX_NM = (max(prop.STATIC_SL["Q"], prop.STATIC_SL_HOT["Q"]) if HAVE_PROP
                  else P_CLIMB_EL_W * pd.ETA_ESC * 0.9 / (RPM_CLIMB * 2 * math.pi / 60))
M_MOUNT_PLATE_D = 0.120       # m, aluminium mount plate diameter — ASSUMED
M_MOUNT_PLATE_T = 0.003       # m
LIGHTENING_FRAC = 0.35        # of the plate area removed — ASSUMED
CORE_T_BULKHEAD = 0.006       # m, sandwich core — ASSUMED
FLANGE_W_BULKHEAD = 0.020     # m, bonded flange to the pod shell — ASSUMED
INSERT_MASS = 0.005           # kg, potted insert, each — class figure
BOLT_M5_MASS = 0.006          # kg, M5 x 40 A4 with nut and washers — class figure
MIN_FACE_PLIES = 3            # a sandwich face carrying potted inserts — family practice, ASSUMED


def prop_inertia():
    """Polar inertia of the rotating group: blades as uniform rods about the
    hub (root-heavy real blades are lighter than this — conservative) plus the
    outrunner bell as a thin ring. kg m^2."""
    I_blades = PROP_MASS_INST * R_PROP ** 2 / 3.0
    I_bell = ROTOR_MASS_FRAC * MOTOR_MASS * (MOTOR_D / 2) ** 2
    return I_blades + I_bell, I_blades, I_bell


def gyro_moment(rpm, rate):
    """M = I_p * omega * q. Nm."""
    return prop_inertia()[0] * rpm * 2 * math.pi / 60 * rate


def blade_out_force(rpm):
    """One blade departs at the hub: the remaining blade's mass at its own
    centroid (R/2 from the axis, uniform rod) is the unbalance. N."""
    m_blade = (PROP_MASS_INST - (prop.HUB_MASS if HAVE_PROP else 0.0)) / N_BLADES
    omega = rpm * 2 * math.pi / 60
    return m_blade * 0.5 * (R_HUB + R_PROP) * omega ** 2, m_blade


def residual_unbalance_force(rpm):
    omega = rpm * 2 * math.pi / 60
    e = G_BALANCE / omega
    return (PROP_MASS_INST + ROTOR_MASS_FRAC * MOTOR_MASS) * e * omega ** 2


def hung_group_mass(m_standoffs, m_plate):
    """What hangs on the bulkhead bolts: motor, prop, mount plate, standoffs."""
    return MOTOR_MASS + PROP_MASS_INST + m_plate + m_standoffs


def mount_plate_mass():
    return RHO_AL_KG_M3 * math.pi * (M_MOUNT_PLATE_D / 2) ** 2 * M_MOUNT_PLATE_T * (1 - LIGHTENING_FRAC)


def standoff_size(F_radial_ult, n=4, L=L_STANDOFF):
    """Solve the aluminium standoff diameter for the one-blade-out radial load
    reacted as cantilever bending over the standoff length, at the fitting-
    factored 6061-T6 allowable; floor 6 mm. Returns (d, sigma, mass_each)."""
    sig_allow = SIG_AL_TY / FIT_FACTOR
    M = F_radial_ult * L / n           # each standoff a cantilever from the plate
    d_req = (32 * M / (math.pi * sig_allow)) ** (1 / 3)
    d = max(D_STANDOFF_MIN, math.ceil(d_req / 0.001) * 0.001)
    sig = 32 * M / (math.pi * d ** 3)
    m_each = RHO_AL_KG_M3 * math.pi * (d / 2) ** 2 * L
    return d, sig, m_each, d_req


def sandwich_D(t_face, t_core, E_face=E_QI_WET):
    """Flexural rigidity of a symmetric sandwich plate, thin faces."""
    d = t_core + t_face
    return E_face * t_face * d * d / 2.0


def solid_D(t, E=E_QI_WET, nu=NU_LAM):
    return E * t ** 3 / (12 * (1 - nu * nu))


def plate_point_stiffness(D, a):
    """Clamped circular plate, central point load: w = P a^2 / (16 pi D)."""
    return 16 * math.pi * D / (a * a)


def plate_edge_moment_per_length(P, a, r0):
    """Clamped circular plate, load P uniform on a central circle of radius
    r0: radial edge moment M_r = -(P/4pi)(1 - r0^2/(2a^2)) per unit length
    (Roark table 11.2 case 17, r0 -> 0 recovers the point-load P/4pi)."""
    return P / (4 * math.pi) * (1 - r0 * r0 / (2 * a * a))


def bulkhead_design(m_hung, target_f_hz):
    """Sandwich bulkhead: face plies solved so that the axial mode of the hung
    group on the plate clears target_f_hz, then the rocking mode is read back.
    Returns the design dict."""
    a = D_BULKHEAD / 2
    n_ply = MIN_FACE_PLIES
    while True:
        t_f = n_ply * MIN_PLY
        D = sandwich_D(t_f, CORE_T_BULKHEAD)
        k_ax = plate_point_stiffness(D, a)
        f_ax = math.sqrt(k_ax / m_hung) / (2 * math.pi)
        if f_ax >= target_f_hz or n_ply >= 20:
            break
        n_ply += 1
    # rocking: the two bolts in the bending plane at +-PCD/2, each on the plate's
    # point stiffness (the plate is stiffer off-centre, so this is conservative)
    k_rot = 2 * k_ax * (PCD_MOTOR / 2) ** 2
    I_rock = m_hung * (L_OVERHANG ** 2 + MOTOR_D ** 2 / 16 + MOTOR_L ** 2 / 12)
    f_rock = math.sqrt(k_rot / I_rock) / (2 * math.pi)
    t_solid_eq = (12 * (1 - NU_LAM ** 2) * D / E_QI_WET) ** (1 / 3)
    area = math.pi * a * a
    m_faces = 2 * t_f * area * RHO_CFRP
    m_core = CORE_T_BULKHEAD * area * RHO_CORE
    m_flange = math.pi * D_BULKHEAD * FLANGE_W_BULKHEAD * 2 * t_f * RHO_CFRP
    m_inserts = 4 * INSERT_MASS
    return dict(n_ply=n_ply, t_f=t_f, D=D, k_ax=k_ax, f_ax=f_ax, k_rot=k_rot,
                f_rock=f_rock, t_solid_eq=t_solid_eq, m_faces=m_faces, m_core=m_core,
                m_flange=m_flange, m_inserts=m_inserts,
                mass=m_faces + m_core + m_flange + m_inserts, a=a)


def mount_loads(m_hung, rpm=None):
    """Ultimate loads at the bulkhead bolt pattern. Sign convention: x aft,
    thrust is FORWARD (the pusher pushes the pod), so thrust and the forward
    crash inertia of the hung group both compress the standoffs into the
    plate; the vertical ultimate factor and the gyroscopic moment bend the
    pattern; the torque shears the bolts on the PCD."""
    rpm = RPM_CLIMB if rpm is None else rpm
    W = m_hung * G0
    F_vert = N_ULT * W
    F_side = N_CRASH_SIDE_ULT * W
    F_axial = max(SF_ULT * T_STATIC_N, N_CRASH_FWD_ULT * W) + 0.0
    F_axial_sum = SF_ULT * T_STATIC_N + N_CRASH_FWD_ULT * W    # not simultaneous; listed
    M_gyro = SF_ULT * gyro_moment(rpm, Q_PITCH_RATE)
    M_inertia = F_vert * L_OVERHANG
    M_bend = M_inertia + M_gyro                         # both act about the same axis, worst case
    Q_ult = SF_ULT * Q_SHAFT_MAX_NM
    # one blade out: a rotating radial force at the prop plane, so a rotating
    # bending moment on the pattern (arm: prop plane to bulkhead) plus shear
    F_bo = SF_ULT * blade_out_force(RPM_BAND[1])[0]
    M_bo = F_bo * (X_PROP_PLANE - X_BULKHEAD)
    return dict(W=W, F_vert=F_vert, F_side=F_side, F_axial=F_axial,
                F_axial_sum=F_axial_sum, M_gyro=M_gyro, M_inertia=M_inertia,
                M_bend=M_bend, Q_ult=Q_ult, F_bo=F_bo, M_bo=M_bo)


def bolt_check(loads, n=4, pcd=PCD_MOTOR, blade_out=False):
    """Four bolts on a PCD: tension from the bending moment (axis through two
    bolts, F = M / PCD on the outer pair), shear from torque and the vertical
    load, a linear interaction, fitting factor on the allowables. With
    `blade_out` the rotating unbalance replaces the flight bending case."""
    M = loads["M_bo"] if blade_out else loads["M_bend"]
    F_t = M / pcd
    F_s = loads["Q_ult"] / (n * pcd / 2) + (loads["F_bo"] if blade_out else loads["F_vert"]) / n
    sig_t = F_t / A_BOLT_M5
    tau = F_s / A_BOLT_M5
    R = sig_t / (SIG_A4_PROOF / FIT_FACTOR) + tau / (TAU_BOLT_A4 / FIT_FACTOR)
    return dict(F_t=F_t, F_s=F_s, sig_t=sig_t, tau=tau, R=R, MS=1 / R - 1 if R > 0 else 99.0)


def bulkhead_stress(design, loads, blade_out=False):
    """Face stress at the clamped edge from the axial load on the pattern and
    from the bending moment converted to a +-F pair at +-PCD/2, each treated
    as a point load (a bounding superposition — the plate FE is `lam`'s)."""
    a, t_f = design["a"], design["t_f"]
    d = CORE_T_BULKHEAD + t_f
    M_axial = plate_edge_moment_per_length(loads["F_axial"], a, PCD_MOTOR / 2)
    F_pair = (loads["M_bo"] if blade_out else loads["M_bend"]) / PCD_MOTOR
    M_pair = plate_edge_moment_per_length(F_pair, a, 0.0)
    M_edge = M_axial + M_pair
    sig_face = M_edge / (t_f * d)                       # sandwich: M = sigma t_f d
    return dict(M_edge=M_edge, sig_face=sig_face, MS=SIG_QI / sig_face - 1)


def clearances():
    """Prop tip against the booms (lateral, in the disc plane) and against the
    ground at airbag contact and at full airbag stroke, unfolded and folded."""
    y_boom = pd.BOOM_SPACING / 2
    z_boom = pd.Z_WING                  # booms leave the wing at its plane — ASSUMED
    z_prop = 0.02                       # layer 1's motor-row z
    d_axis = math.hypot(y_boom, z_boom - z_prop)
    boom_clear = d_axis - R_PROP - pd.BOOM_D / 2
    z_belly = -pd.D_POD_EQ / 2
    z_turret = z_belly - TURRET_PROUD_M
    z_tip = z_prop - R_PROP
    ground_at_contact = z_belly - (AIRBAG_STROKE_M + TURRET_PROUD_M)   # sd: bag holds the pod this high
    ground_bottomed = z_turret                                           # bag fully stroked, turret touches
    return dict(y_boom=y_boom, boom_clear=boom_clear, z_tip=z_tip,
                clear_contact=z_tip - ground_at_contact,
                clear_bottomed=z_tip - ground_bottomed,
                clear_bottomed_folded=(z_prop - R_STOWED) - ground_bottomed,
                x_tip_folded=X_PROP_PLANE + R_PROP,
                x_boom_tail=pd.X_TAIL_QC)


# solved once at import: the mount, the bulkhead, the bolts
_STANDOFF_SEED = standoff_size(SF_ULT * blade_out_force(RPM_BAND[1])[0])
M_PLATE = mount_plate_mass()
M_STANDOFFS = 4 * _STANDOFF_SEED[2]
M_HUNG = hung_group_mass(M_STANDOFFS, M_PLATE)
F_2P_MAX_HZ = N_BLADES * RPM_BAND[1] / 60
F_1P_MAX_HZ = RPM_BAND[1] / 60
F_MOUNT_TARGET_HZ = F_SEPARATION * F_2P_MAX_HZ
BULKHEAD = bulkhead_design(M_HUNG, F_MOUNT_TARGET_HZ)
LOADS = mount_loads(M_HUNG)
BOLTS = bolt_check(LOADS)
BOLTS_BO = bolt_check(LOADS, blade_out=True)
BH_STRESS = bulkhead_stress(BULKHEAD, LOADS)
BH_STRESS_BO = bulkhead_stress(BULKHEAD, LOADS, blade_out=True)
F_BLADE_OUT_N, M_BLADE = blade_out_force(RPM_BAND[1])
STANDOFF = standoff_size(SF_ULT * F_BLADE_OUT_N)
CLEAR = clearances()
M_MOUNT_TOTAL = M_PLATE + M_STANDOFFS + 4 * BOLT_M5_MASS + BULKHEAD["mass"]


def pusher_report():
    print("=" * 84)
    print("FISCHER 26E — LAYER 3: POWERTRAIN AND PACK INSTALLATION (`install`)")
    print("=" * 84)
    print(f"  propulsion sibling `fischer26e_prop.py`: "
          f"{'FOUND — its prop, R-PD-MOTOR motor, rpm band, thrust, torque and losses are used' if HAVE_PROP else 'NOT USED (' + '; '.join(PROP_STATUS[:4]) + ') — layer-1 motor model and PROP_D used'}")
    print()
    print("1. THE PUSHER INSTALLATION — motor behind the bulkhead at x "
          f"{X_MOTOR_CG:.2f} m, prop plane x {X_PROP_PLANE:.3f} m")
    print(f"  propeller {PROP_D_IN_INST:.0f} in ({PROP_D_INST:.3f} m), {N_BLADES} blades, {PROP_MASS_INST*1000:.0f} g — from {PROP_SOURCE}")
    print(f"  rpm band {RPM_BAND[0]:,.0f} (cruise) .. {RPM_BAND[1]:,.0f} (highest climb point): "
          f"1P {RPM_BAND[0]/60:.1f}..{F_1P_MAX_HZ:.1f} Hz, {N_BLADES}P {N_BLADES*RPM_BAND[0]/60:.0f}..{F_2P_MAX_HZ:.0f} Hz")
    Ip, Ib, Ibell = prop_inertia()
    print(f"  rotating group inertia {Ip*1e3:.2f} g m^2 (blades {Ib*1e3:.2f} as uniform rods, bell {Ibell*1e3:.2f} at "
          f"{ROTOR_MASS_FRAC:.0%} of the motor — ASSUMED)")
    print(f"  gyroscopic moment at {RPM_CLIMB:,.0f} rpm and {Q_PITCH_RATE:.1f} rad/s pitch (STATED, `dyn` owns it): "
          f"{gyro_moment(RPM_CLIMB, Q_PITCH_RATE):.2f} Nm; at {Q_YAW_RATE:.1f} rad/s yaw {gyro_moment(RPM_CLIMB, Q_YAW_RATE):.2f} Nm")
    print(f"  residual unbalance at G{G_BALANCE*1000:.1f} (ISO 21940-11), {RPM_BAND[1]:,.0f} rpm: {residual_unbalance_force(RPM_BAND[1]):.2f} N")
    print(f"  ONE BLADE OUT at {RPM_BAND[1]:,.0f} rpm: {M_BLADE*1000:.0f} g blade at R_cg {0.5*(R_HUB+R_PROP)*1000:.0f} mm -> "
          f"{F_BLADE_OUT_N:,.0f} N rotating, x{SF_ULT} = {SF_ULT*F_BLADE_OUT_N:,.0f} N — THE mount load case")
    print()
    print(f"  hung group {M_HUNG:.3f} kg: motor {MOTOR_MASS:.2f} + prop {PROP_MASS_INST:.3f} + plate {M_PLATE:.3f} + "
          f"standoffs {M_STANDOFFS:.3f}; CG {L_OVERHANG*1000:.0f} mm aft of the bulkhead")
    L = LOADS
    print(f"  ultimate loads at the pattern: vertical {N_ULT:.2f} g = {L['F_vert']:.0f} N; side {N_CRASH_SIDE_ULT:.2f} g = {L['F_side']:.0f} N;")
    print(f"     axial: thrust x{SF_ULT} {SF_ULT*T_STATIC_N:.0f} N, crash {N_CRASH_FWD_ULT:.1f} g {N_CRASH_FWD_ULT*L['W']:.0f} N "
          f"(not simultaneous; the larger, {L['F_axial']:.0f} N, is carried; both compress the standoffs)")
    print(f"     bending {L['M_bend']:.2f} Nm = inertia {L['M_inertia']:.2f} + gyro {L['M_gyro']:.2f};  torque x{SF_ULT} {L['Q_ult']:.2f} Nm")
    B = BOLTS
    print(f"  4 x M{D_BOLT_MOUNT*1000:.0f} A4-70 on a {PCD_MOTOR*1000:.0f} mm PCD: tension {B['F_t']:.0f} N ({B['sig_t']/1e6:.0f} MPa), "
          f"shear {B['F_s']:.0f} N ({B['tau']/1e6:.1f} MPa); interaction {B['R']:.3f} -> MS {B['MS']:+.2f} "
          f"(fitting factor {FIT_FACTOR} on {SIG_A4_PROOF/1e6:.0f} / {TAU_BOLT_A4/1e6:.0f} MPa) {'MET' if B['MS'] >= 0 else 'FAILED'}")
    Bb = BOLTS_BO
    print(f"     blade-out: rotating {L['F_bo']:,.0f} N at {(X_PROP_PLANE-X_BULKHEAD)*1000:.0f} mm = {L['M_bo']:.1f} Nm -> bolt tension "
          f"{Bb['F_t']:,.0f} N ({Bb['sig_t']/1e6:.0f} MPa), shear {Bb['F_s']:.0f} N; interaction {Bb['R']:.3f} -> MS {Bb['MS']:+.2f} "
          f"{'MET' if Bb['MS'] >= 0 else 'FAILED'} — GOVERNS")
    S = STANDOFF
    print(f"  standoffs, blade-out bending over {L_STANDOFF*1000:.0f} mm: required d {S[3]*1000:.1f} mm -> {S[0]*1000:.0f} mm 6061-T6, "
          f"{S[1]/1e6:.0f} MPa vs {SIG_AL_TY/FIT_FACTOR/1e6:.0f} -> MS {SIG_AL_TY/FIT_FACTOR/S[1]-1:+.2f}; {4*S[2]*1000:.0f} g for four")
    bh = BULKHEAD
    print(f"  bulkhead: {D_BULKHEAD*1000:.0f} mm sandwich, {CORE_T_BULKHEAD*1000:.0f} mm core, faces {bh['n_ply']} plies = {bh['t_f']*1000:.2f} mm "
          f"(solid-equivalent {bh['t_solid_eq']*1000:.1f} mm); D {bh['D']:.0f} Nm")
    print(f"     axial mode of the hung group {bh['f_ax']:.0f} Hz, rocking {bh['f_rock']:.0f} Hz vs target {F_MOUNT_TARGET_HZ:.0f} Hz "
          f"= {F_SEPARATION} x {N_BLADES}P_max -> {'MET' if min(bh['f_ax'], bh['f_rock']) >= F_MOUNT_TARGET_HZ else 'FAILED: R-INSTALL-2'}")
    print(f"     the mount is sized by FREQUENCY, not strength: face stress at ultimate {BH_STRESS['sig_face']/1e6:.1f} MPa (flight), "
          f"{BH_STRESS_BO['sig_face']/1e6:.1f} MPa (blade-out) vs {SIG_QI/1e6:.0f} MPa quasi-iso design -> MS {BH_STRESS_BO['MS']:+.1f}")
    print(f"     mass: faces {bh['m_faces']*1000:.0f} + core {bh['m_core']*1000:.0f} + flange {bh['m_flange']*1000:.0f} + inserts "
          f"{bh['m_inserts']*1000:.0f} = {bh['mass']*1000:.0f} g")
    print(f"  mount total {M_MOUNT_TOTAL:.3f} kg (plate {M_PLATE:.3f}, standoffs {M_STANDOFFS:.3f}, bolts {4*BOLT_M5_MASS:.3f}, "
          f"bulkhead {bh['mass']:.3f}) vs layer 1's MOTOR_MOUNT_MASS {pd.MOTOR_MOUNT_MASS:.2f} kg: {M_MOUNT_TOTAL-pd.MOTOR_MOUNT_MASS:+.3f}")
    print(f"  motor group {MOTOR_GROUP_MASS:.3f} kg (incl. the ESC heatsink and ram duct sized in section 2) vs the layer-1 row "
          f"{MOTOR_GROUP_L1:.3f} kg: {MOTOR_GROUP_DELTA:+.3f} kg")
    print()
    c = CLEAR
    print(f"  CLEARANCES: booms at y +-{c['y_boom']:.3f} m, z {pd.Z_WING:.2f} (ASSUMED at the wing plane): tip-to-boom "
          f"{c['boom_clear']*1000:.0f} mm -> {'MET' if c['boom_clear'] >= 0.025 else 'FAILED'} (25 mm rule)")
    print(f"     ground at airbag CONTACT (pod held {(AIRBAG_STROKE_M+TURRET_PROUD_M)*1000:.0f} mm up, sd): unfolded tip clears by "
          f"{c['clear_contact']*1000:+.0f} mm -> {'clears' if c['clear_contact'] > 0 else 'STRIKES at contact'}")
    print(f"     ground at FULL STROKE (turret touching): unfolded tip {c['clear_bottomed']*1000:+.0f} mm "
          f"-> {'clears' if c['clear_bottomed'] > 0 else 'STRIKES FIRST — the prop must be folded before contact'}; "
          f"folded ({R_STOWED*1000:.0f} mm stowed radius) {c['clear_bottomed_folded']*1000:+.0f} mm")
    print(f"     folded blades trail to x {c['x_tip_folded']:.2f} m; tail at x {c['x_boom_tail']:.2f} m; the dorsal canopy streams over them")
    print(f"  R-INSTALL-1: the ESC shall brake the motor and the blades shall be folded (rpm sensor < {RPM_FOLD_CONFIRM:.0f} rpm)")
    print(f"     within {T_FOLD_S:.1f} s of the recovery command and BEFORE the pilot chute fires; the unfolded disc is")
    print(f"     {-c['clear_bottomed']*1000:.0f} mm below the turret at full airbag stroke and would take the ground first.")


RPM_FOLD_CONFIRM = 100.0      # rpm — ASSUMED acceptance
T_FOLD_S = 2.0                # s — ASSUMED acceptance


# ═══════════════════════════════════════════════ 2. cooling — not free
# Air properties at a temperature: Sutherland viscosity with layer 1's
# constants, conductivity by a power-law fit to Incropera table A.4.
SUTHERLAND_S = 110.4          # K — the same constant pd.isa() uses


def air_mu(T_K):
    return pd.MU_SL * (T_K / pd.T_SL) ** 1.5 * (pd.T_SL + SUTHERLAND_S) / (T_K + SUTHERLAND_S)


def air_k(T_K):
    return K_AIR_REF * (T_K / T_REF_K) ** K_AIR_EXP


def nu_plate_laminar(Re_L):
    """Incropera eq. 7.30, average Nusselt over a plate of length L, laminar.
    Valid Re_L < 5e5; above it the mixed-boundary-layer eq. 7.38 is used and
    the report says so."""
    if Re_L <= 0:
        return 0.0
    if Re_L < RE_LAMINAR_MAX:
        return 0.664 * math.sqrt(Re_L) * PR_AIR ** (1 / 3)
    return (0.037 * Re_L ** 0.8 - 871.0) * PR_AIR ** (1 / 3)


RE_LAMINAR_MAX = 5e5
H_NATURAL_FLOOR = 5.0         # W/m^2 K, the least a surface in still pod air sees — ASSUMED

# ── 2a. the ESC and its heatsink in a ram duct
# REVISION 3 (A-46): ONE ESC loss model for the package — prop's (conduction
# I^2 R_on + switching k V I + quiescent, prop.esc_loss): prop owns the motor and
# ESC electrical losses, this file owns the heat path. Rev 2 sized the sink on
# layer 1's flat ETA_ESC split by a stated 55/35/10 rule; that fit is kept ONLY
# as the fallback when prop is absent, and the report says which ran.
ESC_SPLIT_COND = 0.55         # conduction share at I_MAX — ASSUMED (fallback only)
ESC_SPLIT_SW = 0.35           # switching share — ASSUMED (fallback only)
ESC_SPLIT_Q = 1.0 - ESC_SPLIT_COND - ESC_SPLIT_SW
P_ESC_L1_W = P_CLIMB_EL_W * (1 - pd.ETA_ESC)               # rev 2's sizing loss, layer 1's flat eta (printed)
ESC_R_ON_FIT = ESC_SPLIT_COND * P_ESC_L1_W / I_MAX_A ** 2
ESC_K_SW_FIT = ESC_SPLIT_SW * P_ESC_L1_W / (V_BUS_NOM * I_MAX_A)
ESC_P_Q_FIT = ESC_SPLIT_Q * P_ESC_L1_W
ESC_LOSS_SOURCE = "prop.esc_loss (the package's ESC loss model)" if HAVE_PROP else \
    "FALLBACK: layer 1's flat ETA_ESC split 55/35/10 (prop absent)"
ESC_P_Q = prop.ESC_P_QUIESCENT if HAVE_PROP else ESC_P_Q_FIT   # W the devices do NOT carry
ESC_N_FET = 18                # devices: 6 per phase leg on a 12S 80 A FOC board — ASSUMED
ESC_R_JC = 0.5                # K/W junction-to-case per device — class figure
ESC_R_TIM = 0.2               # K/W case-to-sink per device (pad) — ASSUMED
R_JS_TOTAL = (ESC_R_JC + ESC_R_TIM) / ESC_N_FET
T_J_SILICON = 150.0           # C, the MOSFET rating — datasheet class
T_J_MARGIN = 40.0             # K held back — design policy, ASSUMED
T_J_LIMIT = T_J_SILICON - T_J_MARGIN
HS_L = 0.085                  # m, heatsink length along the flow (the ESC footprint) — ASSUMED
HS_W = 0.045                  # m, width (the ESC footprint)
HS_BASE_T = 0.003             # m
HS_FIN_T = 0.001              # m
HS_FIN_H_MAX = 0.030          # m, the depth the pod allows at the ESC station — ASSUMED, `loft`
HS_FIN_H_MIN = 0.008
HS_FIN_H_STEP = 0.002
HS_N_FIN_MAX = 16
HS_N_FIN_MIN = 4
HS_SPACING_MIN = 0.0025       # m, the narrowest fin channel a laminar duct flow fills — ASSUMED
DUCT_V_RATIO = 0.50           # duct velocity / free stream: NACA inlet + diffuser — ASSUMED
DUCT_L = 0.15                 # m, inlet to exit at the pod base — ASSUMED
DUCT_PLIES = 2
CP_AL = 900.0                 # J/kg K
CP_BOARD = 800.0              # J/kg K, FR4 + copper + devices mean — ASSUMED
T_RUNUP_S = 5.0               # s of full power on the rail before release — ASSUMED (ops)


def esc_loss_local(I, V=V_BUS_NOM):
    """FALLBACK ONLY: conduction + switching + quiescent fitted to layer 1's flat eta at I_MAX."""
    return ESC_R_ON_FIT * I * I + ESC_K_SW_FIT * V * I + ESC_P_Q_FIT


def esc_loss_pkg(I, V=V_BUS_NOM):
    """The package's ESC loss at bus current I and pack voltage V: prop's model."""
    return prop.esc_loss(I, V) if HAVE_PROP else esc_loss_local(I, V)


P_ESC_CLIMB_W = esc_loss_pkg(I_MAX_A)                       # W, the sizing loss: the climb current, nominal bus


def heatsink_mass(n_fin=None, fin_h=None, w=None):
    n_fin = HS_N_FIN if n_fin is None else n_fin
    fin_h = HS_FIN_H if fin_h is None else fin_h
    w = HS_W_SINK if w is None else w
    base = HS_L * w * HS_BASE_T
    fins = n_fin * HS_L * fin_h * HS_FIN_T
    return RHO_AL_KG_M3 * (base + fins), RHO_AL_KG_M3 * base, RHO_AL_KG_M3 * fins


def duct_mass():
    perim = 2 * (HS_W_SINK + HS_FIN_H + HS_BASE_T)     # the duct wraps the sized sink
    return DUCT_PLIES * MIN_PLY * perim * DUCT_L * RHO_CFRP * 1.3   # 1.3 for the inlet lip — ASSUMED


def heatsink_point(P, T_in_K, rho, V_duct, n_fin=None, fin_h=None, w=None):
    """Plate-fin sink, flow along the fins between them. Laminar plate
    correlation on the fin length (the channel is developing over its whole
    length: L/D_h below 0.05 Re Pr), straight-fin efficiency, and the
    uniform-wall exchanger relation for the sink temperature with the air
    heating along it. Returns the dict of the point."""
    n_fin = HS_N_FIN if n_fin is None else n_fin
    fin_h = HS_FIN_H if fin_h is None else fin_h
    w = HS_W_SINK if w is None else w
    mu, k = air_mu(T_in_K), air_k(T_in_K)
    s = (w - n_fin * HS_FIN_T) / (n_fin - 1)
    n_ch = n_fin - 1
    A_flow = n_ch * s * fin_h
    mdot = rho * V_duct * A_flow
    Re_L = rho * V_duct * HS_L / mu
    D_h = 2 * s * fin_h / (s + fin_h)
    Re_Dh = rho * V_duct * D_h / mu
    h = max(nu_plate_laminar(Re_L) * k / HS_L, H_NATURAL_FLOOR)
    m_fin = math.sqrt(2 * h / (K_AL * HS_FIN_T))
    eta_f = math.tanh(m_fin * fin_h) / (m_fin * fin_h)
    A_base = n_ch * s * HS_L
    A_fins = n_fin * 2 * fin_h * HS_L
    A_eff = A_base + eta_f * A_fins
    NTU = h * A_eff / (mdot * CP_AIR) if mdot > 0 else float("inf")
    UA = mdot * CP_AIR * (1 - math.exp(-NTU)) if mdot > 0 else h * A_eff
    T_s = T_in_K + P / UA
    T_out = T_in_K + P / (mdot * CP_AIR) if mdot > 0 else T_s
    T_j = T_s + max(P - ESC_P_Q, 0.0) * R_JS_TOTAL     # the devices carry the non-quiescent share
    return dict(P=P, T_in=T_in_K, T_s=T_s, T_out=T_out, T_j=T_j, h=h, eta_f=eta_f,
                A_eff=A_eff, mdot=mdot, Re_L=Re_L, Re_Dh=Re_Dh, NTU=NTU, UA=UA,
                laminar=Re_L < RE_LAMINAR_MAX, s=s, D_h=D_h,
                entry=(HS_L / D_h) < 0.05 * Re_Dh * PR_AIR if Re_Dh > 0 else True)


def esc_derate_current(T_in_K, rho, V_duct, T_lim_C=None):
    """The bus current at which the junction sits at its limit — bisection."""
    T_lim = (T_J_LIMIT if T_lim_C is None else T_lim_C) + T_REF_K
    if heatsink_point(esc_loss_pkg(I_MAX_A), T_in_K, rho, V_duct)["T_j"] <= T_lim:
        return I_MAX_A
    lo, hi = 0.0, I_MAX_A
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if heatsink_point(esc_loss_pkg(mid), T_in_K, rho, V_duct)["T_j"] <= T_lim:
            lo = mid
        else:
            hi = mid
    return lo


HS_W_SEARCH_STEP = 0.001      # m, base-width search step (a resolution)
HS_W_MAX_FRAC = 2.0           # search bound on the base width, x the ESC footprint (a search limit)


def _fin_count_max(w):
    n = int((w + HS_SPACING_MIN) // (HS_FIN_T + HS_SPACING_MIN))
    while n > HS_N_FIN_MIN and (w - n * HS_FIN_T) / (n - 1) < HS_SPACING_MIN - 1e-12:
        n -= 1
    return n


def heatsink_size(T_in_K, rho, V_duct):
    """The sink that holds the junction at its limit at the sizing case, on
    the package's ESC loss: the NARROWEST base that closes — the ESC's own
    footprint first, then widened past it in HS_W_SEARCH_STEP (the 3 mm base
    spreads the heat; ASSUMED uniform) — and on it the lightest (n_fin,
    fin_h). None if nothing up to HS_W_MAX_FRAC x the footprint closes.
    Deterministic grid, ties broken by fewer fins."""
    n_h = int(round((HS_FIN_H_MAX - HS_FIN_H_MIN) / HS_FIN_H_STEP)) + 1
    n_w = int(round(HS_W * (HS_W_MAX_FRAC - 1) / HS_W_SEARCH_STEP))
    for iw in range(n_w + 1):
        w = HS_W + iw * HS_W_SEARCH_STEP
        best = None
        for n_fin in range(HS_N_FIN_MIN, max(HS_N_FIN_MAX, _fin_count_max(w)) + 1):
            if (w - n_fin * HS_FIN_T) / (n_fin - 1) < HS_SPACING_MIN - 1e-12:
                continue
            for i in range(n_h):
                fin_h = HS_FIN_H_MIN + i * HS_FIN_H_STEP
                pt = heatsink_point(esc_loss_pkg(I_MAX_A), T_in_K, rho, V_duct, n_fin, fin_h, w)
                if pt["T_j"] - T_REF_K <= T_J_LIMIT:
                    m = heatsink_mass(n_fin, fin_h, w)[0]
                    if best is None or m < best[0] - 1e-12:
                        best = (m, n_fin, fin_h, pt, w)
        if best is not None:
            return best
    return None


# the sink is SIZED at the hot-field climb (the case the mission plans on at
# +50 C) with the highest WOT bus current anywhere (the bounding combination
# rev 2 used) on prop's ESC loss, and then RE-RUN at the corners; the first
# drawing (8 fins, 12 mm on the footprint) is kept as the reference it failed against
HS_N_FIN_DRAWN, HS_FIN_H_DRAWN = 8, 0.012
HS_W_SINK = HS_W              # m, the footprint until the sizing below widens it
_T_DESIGN_K = pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[1]
_RHO_DESIGN = pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[0]
_V_DUCT_DESIGN = DUCT_V_RATIO * pd.CRUISE_VS_MARGIN * pd.stall_speed(MTOW, _RHO_DESIGN)
HS_SIZED = heatsink_size(_T_DESIGN_K, _RHO_DESIGN, _V_DUCT_DESIGN)
HS_SIZING_CLOSED = HS_SIZED is not None
if HS_SIZING_CLOSED:
    HS_N_FIN, HS_FIN_H, HS_W_SINK = HS_SIZED[1], HS_SIZED[2], HS_SIZED[4]
else:                                             # publish the largest sink the footprint envelope allows
    HS_N_FIN, HS_FIN_H = _fin_count_max(HS_W), HS_FIN_H_MAX
HS_WIDENED = HS_W_SINK > HS_W + 1e-12             # the base overhangs the ESC footprint


def climb_speed_at(rho):
    return pd.CRUISE_VS_MARGIN * pd.stall_speed(MTOW, rho)


def induced_velocity(T, rho):
    """Momentum theory at the disc, v_i = sqrt(T / (2 rho A))."""
    return math.sqrt(max(T, 0.0) / (2 * rho * math.pi * R_PROP ** 2))


def roc_at(P_el_cap, V, rho, mu):
    """Rate of climb with the electrical power capped at P_el_cap, on layer
    1's chain (its R-PD-MOTOR shaft-power table, ETA_PROP_CLIMB, the polar):
    the shaft power falls in proportion to the electrical cap below the
    climb power P_CLIMB_EL_W."""
    P_sh_full = pd.shaft_power_available(V, rho)
    P_sh = P_sh_full * min(1.0, P_el_cap / P_CLIMB_EL_W)
    _, CL, CD, D = pd.power_required_level(MTOW, V, rho, mu, hotel=0.0, eta_prop=pd.ETA_PROP_CLIMB)
    return (P_sh * pd.ETA_PROP_CLIMB - D * V) / (MTOW * G0)


def dt_for_ambient(h, T_amb_C):
    """The ISA offset that puts T_amb_C at altitude h (prop's construction)."""
    return T_amb_C - (pd.T_SL - T_REF_K - pd.LAPSE * h)


# The thermal cases. Every case is (label, h, dT, static?).
THERMAL_CASES = [
    ("design climb top, 3,700 m ISA", pd.CRUISE_ALT, 0.0, False),
    (f"hot field, 500 m ISA{pd.DT_HOT:+.0f}", pd.FIELD_ELEV_DESIGN, pd.DT_HOT, False),
    (f"mountain corner, 4,700 m ISA{pd.DT_HOT:+.0f}", pd.CRUISE_ALT_MAX, pd.DT_HOT, False),
    (f"4,700 m at {pd.T_AMB_MAX:+.0f} C (the brief's corner)", pd.CRUISE_ALT_MAX,
     dt_for_ambient(pd.CRUISE_ALT_MAX, pd.T_AMB_MAX), False),
    (f"static on the rail, {pd.T_AMB_MAX:+.0f} C at sea level", 0.0, pd.DT_HOT, True),
]


def esc_case(label, h, dT, static):
    rho, T_K, mu = pd.isa(h, dT)
    if static:
        V_free = 0.0
        V_duct = DUCT_V_RATIO * 0.5 * induced_velocity(T_STATIC_N, rho)   # half v_i upstream of the disc
    else:
        V_free = climb_speed_at(rho)
        V_duct = DUCT_V_RATIO * V_free
    pt = heatsink_point(esc_loss_pkg(I_MAX_A), T_K, rho, V_duct)
    I_d = esc_derate_current(T_K, rho, V_duct)
    out = dict(label=label, h=h, dT=dT, static=static, rho=rho, T_amb=T_K - T_REF_K,
               V_free=V_free, V_duct=V_duct, pt=pt, I_derate=I_d,
               P_derate=V_BUS_NOM * I_d, met=pt["T_j"] - T_REF_K <= T_J_LIMIT)
    if not static:
        out["roc_full"] = roc_at(P_CLIMB_EL_W, V_free, rho, mu)
        out["roc_derated"] = roc_at(V_BUS_NOM * I_d, V_free, rho, mu)
    return out


def esc_static_dwell(T_in_K, rho, V_duct, P=None):
    """Seconds of full-power static running before the junction reaches its
    limit from a soak at T_in: Euler on one node (sink + board)."""
    P = esc_loss_pkg(I_MAX_A) if P is None else P
    C = heatsink_mass()[0] * CP_AL + pd.ESC_MASS * CP_BOARD
    pt = heatsink_point(P, T_in_K, rho, V_duct)
    T = T_in_K
    t, dt = 0.0, 0.1
    T_lim = T_J_LIMIT + T_REF_K - max(P - ESC_P_Q, 0.0) * R_JS_TOTAL
    while t < 600.0:
        if T >= T_lim:
            return t
        T += dt * (P - pt["UA"] * (T - T_in_K)) / C
        t += dt
    return 600.0


ESC_CASES = [esc_case(*c) for c in THERMAL_CASES]
ESC_HOT_STATIC = ESC_CASES[-1]
ESC_STATIC_DWELL_S = esc_static_dwell(ESC_HOT_STATIC["T_amb"] + T_REF_K, ESC_HOT_STATIC["rho"],
                                      ESC_HOT_STATIC["V_duct"])
ESC_WORST = min(ESC_CASES[:-1], key=lambda c: c["I_derate"])
P_ESC_CRUISE_W = esc_loss_pkg(I_CRUISE_A)
ETA_ESC_CRUISE_LOCAL = 1 - P_ESC_CRUISE_W / (V_BUS_NOM * I_CRUISE_A)
M_HEATSINK = heatsink_mass()[0]
M_DUCT = duct_mass()
X_ESC = pd.X_ESC

# ── 2b. the outrunner in the wake — THE package's winding thermal model (rev 3, A-46)
# Two-resistance network: the losses are prop's (copper I_q^2 Rm(T) on the
# torque current, iron from prop's law) at the winding temperature this network
# finds; convection on the bell by the axial plate correlation in the local
# flow PLUS the rotating-cylinder correlation, combined root-sum-square (STATED
# rule); the pod's near wake charged as a velocity deficit, the disc inflow
# added. The winding-to-bell resistance R_int is no longer an assumed 0.25 K/W:
# it is ANCHORED on the motor's published continuous rating through prop's own
# anchor statement (I_MAX sustained on the bench at the sea-level launch inflow,
# T_WIND_RATED at T_AMB_RATED, no pod wake on a bench). One anchor, one heat
# path: prop's single node is no longer a thermal verdict (prop keeps only the
# copper temperature it evaluates its losses at, and says so).
WAKE_VELOCITY_FRAC = 0.60     # local / free-stream velocity at the pod base — ASSUMED
R_INT_MOTOR_RV2 = 0.25        # K/W, rev 2's ASSUMED winding-to-bell resistance — SUPERSEDED, printed only
T_WIND_LIMIT_C = prop.T_WIND_MAX if HAVE_PROP else 150.0   # class H less margin (prop), else the same policy
T_WIND_RATED_C = prop.T_WIND_RATED if HAVE_PROP else 110.0  # the rating anchor (prop's statement), else the same
T_AMB_RATED_C = prop.T_AMB_RATED if HAVE_PROP else 25.0
MOTOR_A_BELL = math.pi * MOTOR_D * MOTOR_L + math.pi * MOTOR_D ** 2 / 4
RE_ROT_MIN = 8e3              # Kays & Bjorklund validity floor
C_WIND_J_K = 120.0            # J/K, winding node (~0.3 kg copper and tooth iron) — ASSUMED (rev 2 carried it in prop)
DWELL_T_MAX_S = 1800.0        # s, the horizon of the dwell integration (a numerical limit)


# the motor's loss constants: prop's R-PD-MOTOR when present; otherwise layer
# 1's U11 constants scaled by layer 1's rule (Rm / F, no-load loss x F)
MOTOR_RM_20 = prop.RM if HAVE_PROP else pd.MOTOR_RM / pd.MOTOR_POWER_FACTOR


def motor_iron_loss(rpm):
    if HAVE_PROP:
        return prop.iron_loss(rpm)
    return pd.MOTOR_POWER_FACTOR * pd.MOTOR_I0 * rpm / pd.MOTOR_KV


def motor_rm(T_wind_C):
    """Phase resistance at the winding temperature: prop's rm_at (the package's loss model)."""
    if HAVE_PROP:
        return prop.rm_at(T_wind_C)
    return MOTOR_RM_20 * (1 + ALPHA_CU_PER_K * (T_wind_C - T_RESIST_REF_C))


def motor_losses_pd(I_mot, rpm, T_wind_C):
    """The R-PD-MOTOR loss model, copper at temperature: P_cu = I^2 Rm(T) on
    the motor (torque) current, P_fe from prop's iron-loss law (without prop:
    I0 x back-EMF on layer 1's scaled U11)."""
    P_cu = I_mot * I_mot * motor_rm(T_wind_C)
    P_fe = motor_iron_loss(rpm)
    return P_cu + P_fe, P_cu, P_fe


def motor_h(V_cool, rpm, T_K, rho):
    mu, k = air_mu(T_K), air_k(T_K)
    Re_L = rho * V_cool * MOTOR_L / mu
    h_ax = nu_plate_laminar(Re_L) * k / MOTOR_L
    omega = rpm * 2 * math.pi / 60
    Re_w = rho * omega * MOTOR_D ** 2 / mu
    h_rot = 0.133 * Re_w ** (2 / 3) * PR_AIR ** (1 / 3) * k / MOTOR_D if Re_w > 0 else 0.0
    return max(math.hypot(h_ax, h_rot), H_NATURAL_FLOOR), h_ax, h_rot, Re_L, Re_w


def anchor_r_int():
    """R_int from the rating: the continuous torque current I_MOT_MAX_A at
    the sea-level launch inflow (prop.V_COOL_REF = V_exit + v_i), layer 1's
    sea-level matched rpm, T_AMB_RATED ambient, winding at T_WIND_RATED —
    through THIS file's external path with no wake deficit (a bench)."""
    rho = pd.RHO_SL
    T_K = T_AMB_RATED_C + T_REF_K
    if HAVE_PROP:
        V_cool = prop.V_COOL_REF
    else:
        lc = pd.launch_case()
        V_cool = lc["V_exit"] + induced_velocity(lc["T"], rho)
    rpm = pd.PROP_RPM_MATCH_SL
    P = motor_losses_pd(I_MOT_MAX_A, rpm, T_WIND_RATED_C)[0]
    h = motor_h(V_cool, rpm, T_K, rho)[0]
    R_ext = 1.0 / (h * MOTOR_A_BELL)
    R_tot = (T_WIND_RATED_C - T_AMB_RATED_C) / P
    return dict(P=P, h=h, R_ext=R_ext, R_tot=R_tot, R_int=R_tot - R_ext, V_cool=V_cool, rpm=rpm)


R_ANCHOR = anchor_r_int()
R_INT_MOTOR = max(R_ANCHOR["R_int"], 0.0)   # K/W, winding to bell — ANCHORED on the rating (clamped at 0)
R_INT_ANCHOR_OK = R_ANCHOR["R_int"] >= 0.0  # False: this file's external path alone exceeds the rated rise


def motor_point(I_bus, rpm, T_amb_K, rho, V_cool):
    """Steady winding temperature, iterating the copper resistance."""
    h, h_ax, h_rot, Re_L, Re_w = motor_h(V_cool, rpm, T_amb_K, rho)
    T_w = T_amb_K - T_REF_K + 60.0
    for _ in range(80):
        P, P_cu, P_fe = motor_losses_pd(I_bus, rpm, T_w)
        T_bell = T_amb_K - T_REF_K + P / (h * MOTOR_A_BELL)
        T_new = T_bell + P * R_INT_MOTOR
        if abs(T_new - T_w) < 1e-9:
            T_w = T_new
            break
        T_w = T_new
    P, P_cu, P_fe = motor_losses_pd(I_bus, rpm, T_w)
    T_bell = T_amb_K - T_REF_K + P / (h * MOTOR_A_BELL)
    return dict(T_wind=T_bell + P * R_INT_MOTOR, T_bell=T_bell, P=P, P_cu=P_cu, P_fe=P_fe, h=h, h_ax=h_ax,
                h_rot=h_rot, Re_L=Re_L, Re_w=Re_w, V_cool=V_cool,
                met=T_bell + P * R_INT_MOTOR <= T_WIND_LIMIT_C)


def winding_dwell(I_q, rpm, T_amb_K, rho, V_cool, dt=0.5, t_max=DWELL_T_MAX_S):
    """Seconds of a sustained (I_q, rpm) from an ambient soak before the
    winding reaches its limit: Euler on one node of C_WIND_J_K behind this
    network's total resistance. t_max if it never gets there."""
    h = motor_h(V_cool, rpm, T_amb_K, rho)[0]
    R = R_INT_MOTOR + 1.0 / (h * MOTOR_A_BELL)
    T_amb = T_amb_K - T_REF_K
    T, t = T_amb, 0.0
    while t < t_max:
        if T >= T_WIND_LIMIT_C:
            return t
        T += dt * (motor_losses_pd(I_q, rpm, T)[0] - (T - T_amb) / R) / C_WIND_J_K
        t += dt
    return t_max


def operating_point(h, dT, static):
    """prop's WOT equilibrium at (h, dT) — static on the rail or at the 1.3 Vs
    climb speed. None without prop."""
    if not HAVE_PROP:
        return None
    V = 0.0 if static else prop.climb_speed(h, dT)
    return prop.wot_point(prop.PROP, V, h, dT)


def motor_case(label, h, dT, static):
    rho, T_K, mu = pd.isa(h, dT)
    W = operating_point(h, dT, static)
    if W is not None:
        # prop's operating point AT THIS CASE (rev 2 paired the hot cases with prop's
        # nearest ISA climb point: the 'hot field' then compared 259 C with an ISA 86 C)
        I_bus, rpm, T_thrust = W["I_q"], W["rpm"], W["T"]      # the MOTOR current carries the copper loss
        T_wind_prop = W["T_wind"]           # the copper temperature prop evaluates its losses at — not a verdict
    else:
        I_bus, rpm, T_wind_prop = I_MOT_MAX_A, RPM_CLIMB, None
        V = 0.0 if static else climb_speed_at(rho)
        T_thrust = (T_STATIC_N if static else
                    pd.shaft_power_available(V, rho) * pd.ETA_PROP_CLIMB / V)
    V_free = 0.0 if static else (W["V"] if W is not None else climb_speed_at(rho))
    V_cool = WAKE_VELOCITY_FRAC * V_free + induced_velocity(T_thrust, rho)
    pt = motor_point(I_bus, rpm, T_K, rho, V_cool)
    return dict(label=label, T_amb=T_K - T_REF_K, rho=rho, I_bus=I_bus, rpm=rpm,
                V_free=V_free, v_i=induced_velocity(T_thrust, rho), pt=pt,
                T_wind_prop=T_wind_prop, W=W)


def motor_derate_current(rpm, T_amb_K, rho, V_cool):
    """The motor current at which the winding sits at its limit at a FIXED
    rpm — bisection (the table's quick figure; the climb limit below re-solves
    the whole equilibrium)."""
    if motor_point(I_MOT_MAX_A, rpm, T_amb_K, rho, V_cool)["T_wind"] <= T_WIND_LIMIT_C:
        return I_MOT_MAX_A
    lo, hi = 0.0, I_MOT_MAX_A
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if motor_point(mid, rpm, T_amb_K, rho, V_cool)["T_wind"] <= T_WIND_LIMIT_C:
            lo = mid
        else:
            hi = mid
    return lo


MOTOR_CASES = [motor_case(*c) for c in THERMAL_CASES]
for _c in MOTOR_CASES:
    _c["I_derate"] = motor_derate_current(_c["rpm"], _c["T_amb"] + T_REF_K, _c["rho"], _c["pt"]["V_cool"])
MOTOR_WORST_I = min(MOTOR_CASES[:-1], key=lambda c: c["I_derate"])
# the spread between THE model's winding verdict and the copper temperature prop evaluates its
# losses at (rev 2: between two thermal models, up to 228 K)
T_WIND_MODEL_SPREAD_K = (max(abs(c["pt"]["T_wind"] - c["T_wind_prop"]) for c in MOTOR_CASES)
                         if HAVE_PROP else 0.0)
MOTOR_WORST_FLIGHT = max(MOTOR_CASES[:-1], key=lambda c: c["pt"]["T_wind"])
MOTOR_LOSS_CLIMB_W = MOTOR_CASES[0]["pt"]["P"]
T_WIND_CLIMB_HOT_C = MOTOR_WORST_FLIGHT["pt"]["T_wind"]
T_WIND_STATIC_HOT_C = MOTOR_CASES[-1]["pt"]["T_wind"]
_MS = MOTOR_CASES[-1]
MOTOR_STATIC_DWELL_S = winding_dwell(_MS["I_bus"], _MS["rpm"], _MS["T_amb"] + T_REF_K, _MS["rho"], _MS["pt"]["V_cool"])


# ── 2d. the hot-field climb on ONE loss model and ONE thermal model (A-46)
# At each altitude of the hot-day climb: prop's WOT equilibrium; the winding by
# this network on prop's losses at the temperature it finds; the bus current
# corrected for that copper temperature (prop evaluated its copper cooler or
# hotter); prop's ESC loss on that bus current through the sized sink. If
# either limit is exceeded the torque current is capped (prop's wot_point
# I_lim) until both hold — the derate law R-INSTALL-5/-6 write.
def thermal_state(W, h, dT):
    """install's verdict at a prop operating point W: winding and junction."""
    rho, T_K, _mu = pd.isa(h, dT)
    V = W["V"]
    V_cool = WAKE_VELOCITY_FRAC * V + induced_velocity(W["T"], rho)
    mp = motor_point(W["I_q"], W["rpm"], T_K, rho, V_cool)
    dP_cu = W["I_q"] ** 2 * (motor_rm(mp["T_wind"]) - motor_rm(W["T_wind"]))
    I_bus = W["I_bus"] + dP_cu / W["V_pack"]
    P_esc = esc_loss_pkg(I_bus, W["V_pack"])
    V_duct = DUCT_V_RATIO * (V if V > 0 else 0.5 * induced_velocity(W["T"], rho))
    hs = heatsink_point(P_esc, T_K, rho, V_duct)
    T_j = hs["T_j"] - T_REF_K
    return dict(T_wind=mp["T_wind"], T_j=T_j, I_bus=I_bus, P_esc=P_esc, P_mot=mp["P"], dP_cu=dP_cu,
                ok_w=mp["T_wind"] <= T_WIND_LIMIT_C + 1e-9, ok_j=T_j <= T_J_LIMIT + 1e-9,
                ok=mp["T_wind"] <= T_WIND_LIMIT_C + 1e-9 and T_j <= T_J_LIMIT + 1e-9)


def climb_limit(h, dT):
    """The largest torque current (<= the rating) at which the WOT climb at
    (h, dT) holds the winding and the junction at their limits. Returns the
    full and the limited points and the shaft-power fraction the limit keeps."""
    V = prop.climb_speed(h, dT)
    W_full = prop.wot_point(prop.PROP, V, h, dT)
    th_full = thermal_state(W_full, h, dT)
    if th_full["ok"]:
        W_lim, th_lim, I_lim = W_full, th_full, prop.I_MAX
    else:
        lo, hi = 0.2 * prop.I_MAX, prop.I_MAX
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if thermal_state(prop.wot_point(prop.PROP, V, h, dT, I_lim=mid), h, dT)["ok"]:
                lo = mid
            else:
                hi = mid
        I_lim = lo
        W_lim = prop.wot_point(prop.PROP, V, h, dT, I_lim=I_lim)
        th_lim = thermal_state(W_lim, h, dT)
    gov = ("none" if th_full["ok"] else
           "winding" if not th_full["ok_w"] and (th_full["ok_j"] or th_full["T_wind"] - T_WIND_LIMIT_C
                                                  >= th_full["T_j"] - T_J_LIMIT) else "junction")
    return dict(h=h, dT=dT, V=V, W_full=W_full, th_full=th_full, W_lim=W_lim, th_lim=th_lim, I_q_lim=I_lim,
                I_bus_lim=th_lim["I_bus"], frac=W_lim["P_shaft"] / W_full["P_shaft"], governs=gov,
                roc_full=W_full["roc"], roc_lim=W_lim["roc"])


# the ESC table's cases also at their OWN operating point (the table itself is the
# bounding convention: the highest WOT bus current at every ambient)
for _c in ESC_CASES:
    _W = operating_point(_c["h"], _c["dT"], _c["static"])
    if _W is None:
        _c["I_pt"], _c["T_j_pt"], _c["derate_needed"] = None, None, not _c["met"]
    else:
        _th = thermal_state(_W, _c["h"], _c["dT"])
        _c["I_pt"], _c["T_j_pt"], _c["derate_needed"] = _th["I_bus"], _th["T_j"], _th["T_j"] > T_J_LIMIT + 1e-9
ESC_DERATE_CASES = [c["label"] for c in ESC_CASES[:-1] if c["derate_needed"]]   # flight cases whose OWN point fails
H_CLIMB_STEP_TH = 400.0       # m, altitude step of the thermal limit along the hot climb (a resolution, not a design value)


def hot_climb_profile(h_field=pd.FIELD_ELEV_DESIGN, dT=pd.DT_HOT, h_agl=pd.H_AGL_DESIGN):
    n = int(math.ceil(h_agl / H_CLIMB_STEP_TH - 1e-9))
    return [climb_limit(h_field + h_agl * i / n, dT) for i in range(n + 1)]


def _frac_at(profile, h):
    """Shaft-power fraction the thermal limit keeps at h, linear between stations."""
    if h <= profile[0]["h"]:
        return profile[0]["frac"]
    for a, b in zip(profile, profile[1:]):
        if a["h"] <= h <= b["h"]:
            return a["frac"] + (b["frac"] - a["frac"]) * (h - a["h"]) / (b["h"] - a["h"])
    return profile[-1]["frac"]


def endurance_derated(h_field, dT, frac_fn, m=None, hotel=None, h_agl=None):
    """pd.endurance_at() with the climb's shaft power available x frac_fn(h):
    layer 1's own climb integration (pd.climb_energy_dT, step for step) and its
    station and descent bookkeeping, re-written here only to carry the factor.
    frac_fn = 1 reproduces pd.endurance_at exactly (selfcheck). Returns
    (t_station h, E_climb Wh, t_climb s, RoC at the field m/s)."""
    m = MTOW if m is None else m
    hotel = pd.HOTEL_W if hotel is None else hotel
    h_agl = pd.H_AGL_DESIGN if h_agl is None else h_agl
    E, t, h, roc0 = 0.0, 0.0, h_field, None
    while h < h_field + h_agl - 1e-9:
        rho, _, mu = pd.isa(h, dT)
        V = pd.CRUISE_VS_MARGIN * math.sqrt(2 * m * G0 / (rho * pd.S_REF * pd.CLMAX_3D))
        _P, _CL, _CD, D = pd.power_required_level(m, V, rho, mu, hotel=0.0, eta_prop=pd.ETA_PROP_CLIMB)
        P_sh_avail = pd.shaft_power_available(V, rho, m) * frac_fn(h)
        P_sh_lvl = D * V / pd.ETA_PROP_CLIMB
        roc = min(pd.CLIMB_ROC_TARGET, (P_sh_avail - P_sh_lvl) * pd.ETA_PROP_CLIMB / (m * G0))
        if roc <= 0.05:
            return 0.0, float("inf"), float("inf"), roc
        roc0 = roc if roc0 is None else roc0
        P_el = pd.electric_power_for(P_sh_lvl + m * G0 * roc / pd.ETA_PROP_CLIMB, V, pd.ETA_PROP_CLIMB) + hotel
        dt = pd.CLIMB_STEP_M / roc
        E += P_el * dt / 3600
        t += dt
        h += pd.CLIMB_STEP_M
    rho, _, mu = pd.isa(h_field + h_agl, dT)
    _V, P, _CL, _LD = pd.cruise_point(m, rho, mu)
    P = P - pd.HOTEL_W + hotel
    t_desc = h_agl / pd.DESCENT_RATE / 3600
    return (pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC) - E - hotel * t_desc) / P, E, t, roc0


if HAVE_PROP:
    HOT_PROFILE = hot_climb_profile()
    HOT_CLIMB = HOT_PROFILE[0]                              # the hot field itself
    HOT_CLIMB_I_Q_LIMIT_A = min(c["I_q_lim"] for c in HOT_PROFILE)     # A, the torque-current cap the hot climb needs (= prop.I_MAX: none)
    HOT_CLIMB_I_BUS_LIMIT_A = HOT_CLIMB["I_bus_lim"]
    HOT_CLIMB_ROC_FULL = HOT_CLIMB["roc_full"]              # m/s, prop's WOT at the hot field
    HOT_CLIMB_ROC_LIMITED = HOT_CLIMB["roc_lim"]
    HOT_DERATE_NEEDED = any(c["governs"] != "none" for c in HOT_PROFILE)
    _full = endurance_derated(pd.FIELD_ELEV_DESIGN, pd.DT_HOT, lambda h: 1.0)
    _der = endurance_derated(pd.FIELD_ELEV_DESIGN, pd.DT_HOT, lambda h: _frac_at(HOT_PROFILE, h))
    T_ONSTATION_HOT_FULL, E_CLIMB_HOT_FULL_WH, T_CLIMB_HOT_FULL_S, ROC_HOT_L1_FULL = _full
    T_ONSTATION_HOT_DERATED, E_CLIMB_HOT_DERATED_WH, T_CLIMB_HOT_DERATED_S, ROC_HOT_L1_DERATED = _der
    T_ONSTATION_ISA_L1 = pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]
    HOT_REQ_MET = T_ONSTATION_HOT_DERATED >= pd.T_ONSTATION_REQ
    HOT_DESIGN_MET = T_ONSTATION_HOT_DERATED >= pd.T_ONSTATION_DESIGN
else:
    HOT_PROFILE, HOT_CLIMB = [], None
    HOT_CLIMB_I_Q_LIMIT_A = HOT_CLIMB_I_BUS_LIMIT_A = HOT_CLIMB_ROC_FULL = HOT_CLIMB_ROC_LIMITED = None
    HOT_DERATE_NEEDED = None
    T_ONSTATION_HOT_FULL = T_ONSTATION_HOT_DERATED = T_ONSTATION_ISA_L1 = None
    E_CLIMB_HOT_FULL_WH = E_CLIMB_HOT_DERATED_WH = T_CLIMB_HOT_FULL_S = T_CLIMB_HOT_DERATED_S = None
    HOT_REQ_MET = HOT_DESIGN_MET = None


def cooling_report():
    print()
    print("=" * 84)
    print("2. COOLING — the ESC in a ram duct, the outrunner in the wake, the pack's path")
    print("=" * 84)
    print(f"  2a. ESC loss model: {ESC_LOSS_SOURCE} (A-46: ONE model; prop owns the losses, this file the heat path)")
    print(f"      sizing loss at the climb current {I_MAX_A:.1f} A x {V_BUS_NOM:.1f} V (the highest WOT bus current anywhere, "
          f"taken at the hot field): {P_ESC_CLIMB_W:.1f} W")
    print(f"      rev 2 sized on layer 1's flat eta_ESC {pd.ETA_ESC:.2f} ({P_ESC_L1_W:.1f} W, a 55/35/10 split): "
          f"{P_ESC_CLIMB_W/P_ESC_L1_W-1:+.0%} now; quiescent {ESC_P_Q:.1f} W is the share the devices do not carry")
    print(f"      at cruise {I_CRUISE_A:.1f} A: {P_ESC_CRUISE_W:.1f} W, eta {ETA_ESC_CRUISE_LOCAL:.3f}")
    hm = heatsink_mass()
    drawn = heatsink_point(esc_loss_pkg(I_MAX_A), _T_DESIGN_K, _RHO_DESIGN, _V_DUCT_DESIGN, HS_N_FIN_DRAWN, HS_FIN_H_DRAWN)
    print(f"      heatsink as first drawn ({HS_N_FIN_DRAWN} fins x {HS_FIN_H_DRAWN*1000:.0f} mm, {heatsink_mass(HS_N_FIN_DRAWN, HS_FIN_H_DRAWN)[0]*1000:.0f} g): "
          f"T_j {drawn['T_j']-T_REF_K:.0f} C at the hot-field climb -> FAILED by {drawn['T_j']-T_REF_K-T_J_LIMIT:.0f} K; SIZED instead:")
    print(f"      heatsink: {HS_L*1000:.0f} x {HS_W_SINK*1000:.0f} mm base {HS_BASE_T*1000:.0f} mm, {HS_N_FIN} fins {HS_FIN_H*1000:.0f} x "
          f"{HS_FIN_T*1000:.0f} mm on {ESC_CASES[0]['pt']['s']*1000:.1f} mm pitch, {hm[0]*1000:.0f} g Al "
          f"({'the narrowest base, then the lightest fins, that hold T_j at the bounding hot-field case' if HS_SIZING_CLOSED else 'the LARGEST the envelope allows — sizing did NOT close'});")
    if HS_SIZING_CLOSED and HS_WIDENED:
        pt0 = heatsink_point(P_ESC_CLIMB_W, _T_DESIGN_K, _RHO_DESIGN, _V_DUCT_DESIGN, _fin_count_max(HS_W), HS_FIN_H_MAX, HS_W)
        print(_wrap(f"on the {HS_W*1000:.0f} mm ESC footprint the largest sink ({_fin_count_max(HS_W)} fins x "
                    f"{HS_FIN_H_MAX*1000:.0f} mm) runs the junction at {pt0['T_j']-T_REF_K:.1f} C, "
                    f"{pt0['T_j']-T_REF_K-T_J_LIMIT:+.1f} K over, on prop's loss: the base is WIDENED to "
                    f"{HS_W_SINK*1000:.0f} mm ({(HS_W_SINK-HS_W)*1000:.0f} mm past the footprint, the 3 mm base spreading "
                    f"it — ASSUMED uniform).", indent="      ", hang="      "))
    elif not HS_SIZING_CLOSED:
        print(_wrap(f"SIZING FAILED: no base up to {HS_W_MAX_FRAC:.0f} x the footprint holds the junction at the bounding "
                    f"case; the current limit law of R-INSTALL-5 is the fix.", indent="      ", hang="      "))
    print(f"      ram duct {DUCT_L*1000:.0f} mm, {DUCT_V_RATIO:.2f} x free stream (ASSUMED), {M_DUCT*1000:.0f} g; fin envelope up to "
          f"{HS_N_FIN_MAX} fins x {HS_FIN_H_MAX*1000:.0f} mm at >= {HS_SPACING_MIN*1000:.1f} mm spacing (ASSUMED)")
    print(f"      junction: {ESC_N_FET} devices at {ESC_R_JC+ESC_R_TIM:.1f} K/W each -> {R_JS_TOTAL*1000:.0f} mK/W; limit "
          f"{T_J_LIMIT:.0f} C = {T_J_SILICON:.0f} - {T_J_MARGIN:.0f} K policy")
    print(f"      Nu_L = 0.664 Re^0.5 Pr^1/3 (Incropera 7.30, laminar, Re_L < {RE_LAMINAR_MAX:.0e}), fin efficiency tanh(mH)/mH,")
    print(f"      T_s = T_in + P / [m_dot c_p (1 - e^-NTU)] (uniform-wall exchanger)")
    print(f"  {'case':44s}{'T_amb':>6s}{'V_duct':>7s}{'Re_L':>8s}{'h':>6s}{'eta_f':>6s}{'dT_air':>7s}{'T_j':>6s}{'':>8s}{'I_ok':>5s}"
          f"{'I_pt':>6s}{'T_j,pt':>7s}")
    for c in ESC_CASES:
        p = c["pt"]
        ipt = (f"{c['I_pt']:6.1f}{c['T_j_pt']:7.1f}" if c["I_pt"] is not None else f"{'--':>6s}{'--':>7s}")
        print(f"  {c['label']:44s}{c['T_amb']:6.1f}{c['V_duct']:7.2f}{p['Re_L']:8,.0f}{p['h']:6.1f}{p['eta_f']:6.3f}"
              f"{p['T_out']-p['T_in']:7.1f}{p['T_j']-T_REF_K:6.1f}{'  MET   ' if c['met'] else '  FAILED'}"
              f"{c['I_derate']:5.0f}{ipt}")
    print(f"      (T in C, V in m/s, h in W/m^2 K, dT_air the duct air rise; T_j at the bounding {I_MAX_A:.0f} A, I_ok the bus "
          f"current the junction limit allows; I_pt / T_j,pt the case's OWN WOT point on prop's chain)")
    if ESC_DERATE_CASES:
        print(_wrap(f"DERATE (R-INSTALL-5): the case's own operating point exceeds the junction limit at: "
                    + "; ".join(ESC_DERATE_CASES), indent="      ", hang="      "))
    else:
        wb = [c for c in ESC_CASES[:-1] if not c["met"]]
        print(_wrap(f"no ESC derate in flight: every flight case's own point holds the junction (worst "
                    f"{max(c['T_j_pt'] for c in ESC_CASES[:-1] if c['T_j_pt'] is not None):.1f} C)"
                    + (f"; the bounding current exceeds I_ok only at " + "; ".join(
                        f"'{c['label']}' ({c['I_derate']:.0f} A allowed, {c['I_pt']:.0f} A drawn)" for c in wb)
                       + " — the current limit law holds it there, and it never binds on the climb" if wb else ""),
                    indent="      ", hang="      "))
    hs = ESC_HOT_STATIC
    print(f"      static on the rail at {hs['T_amb']:.0f} C: only the prop inflow feeds the duct ({hs['V_duct']:.2f} m/s); steady "
          f"T_j {hs['pt']['T_j']-T_REF_K:.0f} C -> {'MET' if hs['met'] else 'FAILED'} steady;")
    print(f"      from a soak the junction reaches {T_J_LIMIT:.0f} C after {ESC_STATIC_DWELL_S:.0f} s at full power "
          f"vs the {T_RUNUP_S:.0f} s run-up before release -> {'MET' if ESC_STATIC_DWELL_S >= T_RUNUP_S else 'FAILED'}")
    print(f"      the entry-length condition L/D_h < 0.05 Re Pr holds in {'every' if all(c['pt']['entry'] for c in ESC_CASES) else 'NOT every'} "
          f"case, so the plate correlation is the right one")
    print()
    print(f"  2b. MOTOR — THE package's winding model ({MOTOR_SOURCE}): losses from "
          f"{'prop (rm_at, iron_loss)' if HAVE_PROP else 'layer 1, scaled'}, copper at temperature;")
    print(f"      bell {MOTOR_D*1000:.0f} x {MOTOR_L*1000:.1f} mm, {MOTOR_A_BELL*1e4:.0f} cm^2; h = rss(axial plate, rotating cylinder "
          f"Nu = 0.133 Re_w^2/3 Pr^1/3, Kays & Bjorklund, Re_w > {RE_ROT_MIN:.0e})")
    ra = R_ANCHOR
    print(f"      R_int ANCHORED on the rating: {I_MOT_MAX_A:.1f} A on the bench at {ra['V_cool']:.1f} m/s inflow, "
          f"{ra['rpm']:,.0f} rpm, {T_AMB_RATED_C:.0f} C -> {T_WIND_RATED_C:.0f} C winding")
    print(f"      ({ra['P']:.0f} W, total {ra['R_tot']:.3f} K/W, bell path {ra['R_ext']:.3f} at h {ra['h']:.0f} W/m^2 K) -> "
          f"R_int {R_INT_MOTOR:.3f} K/W"
          + ("" if R_INT_ANCHOR_OK else " (CLAMPED at 0: the bell path alone exceeds the rated rise)")
          + f"; rev 2 ASSUMED {R_INT_MOTOR_RV2:.2f} (superseded)")
    print(f"      in flight the motor sits in the pod's near wake at {WAKE_VELOCITY_FRAC:.0%} of free stream (ASSUMED) plus the "
          f"disc inflow v_i")
    print(f"  {'case':44s}{'T_amb':>6s}{'I A':>5s}{'rpm':>6s}{'V_cool':>7s}{'h_ax':>6s}{'h_rot':>6s}{'P_cu':>6s}{'P_fe':>6s}{'T_bell':>7s}{'T_wind':>7s}{'prop':>6s}{'':>8s}{'I_ok':>5s}")
    for c in MOTOR_CASES:
        p = c["pt"]
        tp = f"{c['T_wind_prop']:6.0f}" if c["T_wind_prop"] is not None else f"{'--':>6s}"
        print(f"  {c['label']:44s}{c['T_amb']:6.1f}{c['I_bus']:5.0f}{c['rpm']:6,.0f}{p['V_cool']:7.1f}{p['h_ax']:6.0f}{p['h_rot']:6.0f}"
              f"{p['P_cu']:6.0f}{p['P_fe']:6.0f}{p['T_bell']:7.0f}{p['T_wind']:7.0f}{tp}"
              f"{'  MET   ' if p['met'] else '  FAILED'}{c['I_derate']:5.0f}")
    print(f"      (T in C; each case on prop's WOT equilibrium AT that case; 'prop' is the copper temperature prop evaluates its")
    print(f"       losses at — no longer a thermal verdict; limit {T_WIND_LIMIT_C:.0f} C; I the motor (torque) current, I_ok the")
    print(f"       current this model allows at the point's rpm; rating {I_MOT_MAX_A:.1f} A)")
    if HAVE_PROP:
        print(_wrap(f"prop's loss-evaluation temperature sits up to {T_WIND_MODEL_SPREAD_K:.0f} K from this model's (rev 2: two "
                    f"thermal models 173-228 K apart); prop ignores the pod wake. The verdict is this file's; R-INSTALL-6 is "
                    f"the chamber run.", indent="      ", hang="      "))
    ms = MOTOR_CASES[-1]
    print(f"      static on the rail at {ms['T_amb']:.0f} C: steady {ms['pt']['T_wind']:.0f} C ({'MET' if ms['pt']['met'] else 'FAILED'} "
          f"steady); from a soak the winding reaches {T_WIND_LIMIT_C:.0f} C "
          + (f"after {MOTOR_STATIC_DWELL_S:.0f} s" if MOTOR_STATIC_DWELL_S < DWELL_T_MAX_S else f"not within {DWELL_T_MAX_S:.0f} s")
          + f" ({C_WIND_J_K:.0f} J/K node, ASSUMED) vs the {T_RUNUP_S:.0f} s run-up")
    print(f"      Re_w at climb {MOTOR_CASES[0]['pt']['Re_w']:,.0f} ({'inside' if MOTOR_CASES[0]['pt']['Re_w'] > RE_ROT_MIN else 'BELOW'} the correlation's band)")
    hot_climb_report()
    pack_thermal_report()


def hot_climb_report():
    """2d: the hot-field climb on one loss model and one thermal model."""
    print()
    print(f"  2d. THE HOT-FIELD CLIMB, {pd.FIELD_ELEV_DESIGN:,.0f} m ISA{pd.DT_HOT:+.0f} to {pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN:,.0f} m, "
          f"on prop's WOT points, prop's losses and this file's heat path (A-46)")
    if not HAVE_PROP:
        print(f"      prop absent ({'; '.join(PROP_STATUS[:3])}): no operating points; not computed in this run")
        return
    print(f"  {'h m':>7s}{'T_amb':>7s}{'I_q A':>7s}{'I_bus':>7s}{'T_wind':>8s}{'T_j':>7s}{'governs':>10s}{'I_q lim':>9s}"
          f"{'P_sh kept':>10s}{'RoC full':>9s}{'RoC lim':>8s}")
    for c in HOT_PROFILE:
        th = c["th_full"]
        print(f"  {c['h']:7,.0f}{c['W_full']['T_amb']:7.1f}{c['W_full']['I_q']:7.1f}{th['I_bus']:7.1f}{th['T_wind']:8.1f}"
              f"{th['T_j']:7.1f}{c['governs']:>10s}"
              + (f"{c['I_q_lim']:9.1f}" if c["governs"] != "none" else f"{'--':>9s}")
              + f"{c['frac']:10.2%}{c['roc_full']:9.2f}{c['roc_lim']:8.2f}")
    print(f"      (T in C, limits {T_WIND_LIMIT_C:.0f} C winding / {T_J_LIMIT:.0f} C junction; I_bus corrected for this model's "
          f"copper temperature; RoC m/s, prop's BEMT chain)")
    hc = HOT_CLIMB
    if HOT_DERATE_NEEDED:
        print(_wrap(f"CURRENT LIMIT (R-INSTALL-5/-6): the hot climb holds {HOT_CLIMB_I_Q_LIMIT_A:.1f} A torque current "
                    f"(rating {prop.I_MAX:.1f} A; {HOT_CLIMB_I_BUS_LIMIT_A:.1f} A bus at the field); RoC at the field "
                    f"{HOT_CLIMB_ROC_FULL:.2f} -> {HOT_CLIMB_ROC_LIMITED:.2f} m/s; the {hc['governs']} governs.",
                    indent="      ", hang="      "))
    else:
        print(f"      NO derate: the rating holds both limits over the whole hot climb")
    print(_wrap(f"on-station on layer 1's bookkeeping (pd.endurance_at, its chain; the climb's shaft power x the fraction "
                f"kept): ISA field {T_ONSTATION_ISA_L1:.3f} h; hot day at full rating {T_ONSTATION_HOT_FULL:.3f} h "
                f"(climb {E_CLIMB_HOT_FULL_WH:.0f} Wh, {T_CLIMB_HOT_FULL_S/60:.1f} min); hot day DERATED "
                f"{T_ONSTATION_HOT_DERATED:.3f} h (climb {E_CLIMB_HOT_DERATED_WH:.0f} Wh, {T_CLIMB_HOT_DERATED_S/60:.1f} min): "
                f"the derate costs {T_ONSTATION_HOT_FULL - T_ONSTATION_HOT_DERATED:.4f} h.", indent="      ", hang="      "))
    print(_wrap(f"against the requirement {pd.T_ONSTATION_REQ:.2f} h (pd.T_ONSTATION_REQ, 'in clear air'): the hot day "
                f"{'MEETS' if HOT_REQ_MET else 'MISSES'} it by {T_ONSTATION_HOT_DERATED - pd.T_ONSTATION_REQ:+.3f} h; against "
                f"the design point {pd.T_ONSTATION_DESIGN:.3f} h (x{1 + pd.ENDURANCE_DESIGN_MARGIN:.2f}) "
                f"{'inside' if HOT_DESIGN_MET else 'OUTSIDE'} it ({T_ONSTATION_HOT_DERATED - pd.T_ONSTATION_DESIGN:+.3f} h). "
                f"The hot day's thinner, hotter air costs {T_ONSTATION_ISA_L1 - T_ONSTATION_HOT_FULL:.3f} h before any "
                f"derate: the 5 % margin is {'NOT ' if not HOT_REQ_MET else ''}enough to carry the +{pd.DT_HOT:.0f} K field.",
                indent="      ", hang="      "))


def pack_thermal_report():
    """Printed inside cooling_report(); the numbers live in section 3."""
    print()
    print(f"  2c. PACK self-heating (the hot-day interface `env` owns the other side of)")
    print(f"      cells {PACK['S']}S{PACK['P']}P, R_cells {R_PACK_CELLS*1000:.1f} mOhm + interconnect {R_INTERCONNECT*1000:.2f} mOhm "
          f"+ connector {R_CONNECTOR*1000:.2f} = {R_PACK_TOTAL*1000:.2f} mOhm at the pack terminals")
    print(f"  {'point':34s}{'I A':>6s}{'per cell':>9s}{'C-rate':>7s}{'cells W':>8s}{'busbar W':>9s}{'total W':>8s}{'duration':>9s}{'adiabatic dT':>13s}")
    for lbl, I, t_s in ((f"max-power climb ({I_MAX_A:.0f} A)", I_MAX_A, pd.MISSION["t_climb"]),
                        (f"cruise ({I_CRUISE_A:.1f} A + hotel)", I_CRUISE_A + I_HOTEL_A, pd.T_ONSTATION_REQ * 3600),
                        (f"cryo cool-down, hotel only", I_HOTEL_PEAK_A, 600.0)):
        q_c, q_b, q = pack_heat(I)
        dT = q * t_s / C_PACK_J_K
        print(f"  {lbl:34s}{I:6.1f}{I/PACK['P']:9.2f}{I/PACK['P']/PACK['cell']['Ah']:7.2f}{q_c:8.1f}{q_b:9.1f}{q:8.1f}"
              f"{t_s/60:7.0f} min{dT:10.2f} K")
    print(f"      heat capacity {C_PACK_J_K/1000:.1f} kJ/K ({PACK['m_cells']:.2f} kg of cells at {CP_CELL:.0f} J/kg K, ASSUMED, + holders)")
    env_mod = sys.modules.get("fischer26e_env")
    env_ua = getattr(env_mod, "UA_INS_ADOPTED", None) if env_mod is not None else None
    print(f"      convective path (A-52): UA {UA_PACK:.3f} W/K = {UA_PACK_SOURCE}, foam + enclosure film — env owns it; "
          f"this file's rev-2 foam-only k A / t")
    print(f"      {UA_FOAM_ONLY_SUPERSEDED:.3f} W/K ({INS_T*1000:.0f} mm, k {K_FOAM}, {A_PACK_SURF:.3f} m^2) is SUPERSEDED. "
          + ("env not loaded in this run: the snapshot stands" if env_ua is None else
             f"env loaded: {env_ua:.3f} W/K ({'agrees' if abs(env_ua / UA_PACK - 1) < 0.02 else 'DISAGREES — re-cite'})"))
    print(f"      steady cruise rise {pack_heat(I_CRUISE_A + I_HOTEL_A)[2]/UA_PACK:.1f} K over the pod air")
    print(f"      hot field: soaked at {pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[1]-T_REF_K:.1f} C, the climb adds "
          f"{pack_heat(I_MAX_A)[2]*pd.MISSION['t_climb']/C_PACK_J_K:.1f} K adiabatic -> {T_PACK_HOT_CLIMB_C:.1f} C vs the cell's "
          f"{T_CELL_MAX_C:.0f} C limit (ASSUMED, R-PD-CELL) -> {'MET' if T_PACK_HOT_CLIMB_C <= T_CELL_MAX_C else 'FAILED'}")
    print(f"      then the pod air at {pd.CRUISE_ALT:,.0f} m ISA{pd.DT_HOT:+.0f} is {pd.isa(pd.CRUISE_ALT, pd.DT_HOT)[1]-T_REF_K:.1f} C: "
          f"the pack relaxes toward it with a {C_PACK_J_K/UA_PACK/3600:.1f} h time constant — the hot day is a climb-start case, not a cruise case")
    print(f"      INTERFACE to `env`: P_pack_climb {pack_heat(I_MAX_A)[2]:.1f} W, P_pack_cruise {pack_heat(I_CRUISE_A + I_HOTEL_A)[2]:.1f} W, "
          f"UA_PACK {UA_PACK:.2f} W/K, C_PACK {C_PACK_J_K:.0f} J/K, heater film area {A_PACK_SURF:.3f} m^2 at {M_HEATER_FILM*1000:.0f} g")


# ═════════════════════════════ 4. high-current bus — computed here, reported after 3
# Wire by the ASTM B258 AWG definition; silicone insulation; ampacity by a
# computed still-air temperature rise (Morgan's horizontal-cylinder natural
# convection plus linearised radiation) at the hot-field ambient; the gauge
# is the lightest that meets a stated rise and a stated voltage-drop limit.
DT_WIRE_MAX = 40.0            # K rise at the climb current in still pod air — ASSUMED rule
V_DROP_FRAC = 0.010           # of V_BUS_NOM, round trip, at the climb current — ASSUMED rule
ROUTING_FACTOR = 1.25         # run length / straight station distance — ASSUMED
SERVICE_LOOP = 0.10           # m per run — ASSUMED
RHO_SILICONE = 1200.0         # kg/m^3
CP_CU, CP_NI, CP_PA = 385.0, 444.0, 1500.0    # J/kg K
BUS_AWG_CANDIDATES = (2, 4, 6, 8, 10, 12, 14)   # v1 stopped at 6; the re-baselined pod puts the pack
#                                                  (R-PD-CG, forward) and the ESC (aft) ~1.6 m apart
AVIONICS_AWG_CANDIDATES = (14, 16, 18, 20, 22)


def awg_area(n):
    """ASTM B258: d = 0.127 mm x 92^((36 - n)/39). Returns (A m^2, d m)."""
    d = 0.127e-3 * 92.0 ** ((36 - n) / 39.0)
    return math.pi * d * d / 4, d


def wire_insulation_t(d_cu):
    return 0.5e-3 + 0.08 * d_cu          # silicone wall — ASSUMED fit to UL 3239 class wire


def wire_r_per_m(A, T_C):
    return RHO_CU_OHM_M * (1 + ALPHA_CU_PER_K * (T_C - T_RESIST_REF_C)) / A


def wire_mass_per_m(n):
    A, d = awg_area(n)
    t = wire_insulation_t(d)
    d_od = d + 2 * t
    return A * RHO_CU_KG_M3 + math.pi / 4 * (d_od ** 2 - d ** 2) * RHO_SILICONE, d_od


def h_natural_cylinder(d, dT, T_amb_K, rho):
    """Morgan (1975) Nu_D = C Ra_D^n for a horizontal cylinder, plus
    linearised radiation at emissivity EMISSIVITY. W/m^2 K."""
    T_f = T_amb_K + 0.5 * dT
    mu, k = air_mu(T_f), air_k(T_f)
    nu = mu / rho
    alpha = k / (rho * CP_AIR)
    Ra = G0 * (1 / T_f) * max(dT, 1e-6) * d ** 3 / (nu * alpha)
    if Ra < 1e-2:
        C, n = 0.675, 0.058
    elif Ra < 1e2:
        C, n = 1.02, 0.148
    elif Ra < 1e4:
        C, n = 0.850, 0.188
    elif Ra < 1e7:
        C, n = 0.480, 0.250
    else:
        C, n = 0.125, 0.333
    h_c = C * Ra ** n * k / d
    h_r = EMISSIVITY * SIGMA_SB * 4 * T_f ** 3
    return h_c + h_r, h_c, h_r, Ra


def wire_temperature(n, I, T_amb_K, rho):
    """Steady rise of a single insulated conductor in still air, iterated."""
    A, d = awg_area(n)
    t = wire_insulation_t(d)
    d_od = d + 2 * t
    dT = 10.0
    for _ in range(60):
        T_C = T_amb_K - T_REF_K + dT
        q = I * I * wire_r_per_m(A, T_C)
        h = h_natural_cylinder(d_od, dT, T_amb_K, rho)[0]
        dT_new = q / (h * math.pi * d_od)
        if abs(dT_new - dT) < 1e-9:
            dT = dT_new
            break
        dT = 0.5 * (dT + dT_new)
    return dT, q, h, d_od


T_POD_HOT_K = pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[1]     # the hot field, where the climb starts
RHO_POD_HOT = pd.isa(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)[0]


def select_gauge(candidates, I, L_round_trip, drop_limit_V, dT_limit=DT_WIRE_MAX):
    """Smallest conductor (largest AWG number) that meets both rules, with
    the table of every candidate for the report."""
    rows = []
    chosen = None
    for n in candidates:
        A, d = awg_area(n)
        dT, q, h, d_od = wire_temperature(n, I, T_POD_HOT_K, RHO_POD_HOT)
        T_C = T_POD_HOT_K - T_REF_K + dT
        R = wire_r_per_m(A, T_C) * L_round_trip
        drop = I * R
        m_per_m, _ = wire_mass_per_m(n)
        row = dict(awg=n, A=A, d=d, d_od=d_od, dT=dT, q=q, h=h, R=R, drop=drop,
                   mass=m_per_m * L_round_trip, met=dT <= dT_limit and drop <= drop_limit_V)
        rows.append(row)
        if row["met"]:
            chosen = row            # candidates run from heavy to light; the last that meets is lightest
    return chosen, rows


# ═══════════════════════════════════════════ 3. the pack as a structure
# ── 3a. the cell block, from layer 1's volume closure
VOL = pd.volume_closure()
PITCH = VOL["pitch"]
COLS = VOL["cols"]
N_LAYERS = 2                  # layer 1 found one layer does not fit and two do
ROWS_PER_LAYER = math.ceil(PACK["n"] / (N_LAYERS * COLS))
BLOCK_L = ROWS_PER_LAYER * PITCH
BLOCK_W = COLS * PITCH
BLOCK_H = VOL["H2"]


def group_tiling(P, cols, rows, n_layers, S):
    """The widest rectangular parallel group (group_cols x group_rows = P
    cells) that tiles the cols x rows layer exactly and gives S groups over
    n_layers. v1's 24P spanned the full 8-cell width (3 rows); a 20P group
    cannot (20 is not a multiple of 8), so the group is narrower and the
    series path snakes along two group columns. None if no tiling exists."""
    for gc in range(cols, 0, -1):
        if cols % gc or P % gc:
            continue
        gr = P // gc
        if rows % gr == 0 and (cols // gc) * (rows // gr) * n_layers == S:
            return gc, gr
    return None


TILING = group_tiling(PACK["P"], COLS, ROWS_PER_LAYER, N_LAYERS, PACK["S"])
TILING_CLOSED = TILING is not None
GROUP_COLS, GROUP_ROWS = TILING if TILING_CLOSED else (COLS, math.ceil(PACK["P"] / COLS))
GROUP_W = GROUP_COLS * PITCH                         # the group's width across the pod
GROUP_L = GROUP_ROWS * PITCH                         # its length along the pod
GROUPS_PER_LAYER = (COLS // GROUP_COLS) * (ROWS_PER_LAYER // GROUP_ROWS)
X_PACK_FWD = pd.X_PACK_C - BLOCK_L / 2
X_PACK_AFT = pd.X_PACK_C + BLOCK_L / 2
HOLDER_T = 0.004              # m, printed PA-CF holder plate — ASSUMED
NI_T_OPTIONS = (0.15e-3, 0.20e-3, 0.25e-3, 0.30e-3)   # m, pure-nickel collector strip gauges: 0.15-0.20 resistance-
#                               spot-welded (class practice), 0.25-0.30 laser-welded — class figures; the lightest
#                               nickel + copper pair that closes the resistance rule is adopted (v1: 0.15 on full-width
#                               24P groups)
CU_T_MAX = 0.005              # m, the thickest bridge considered (a search bound)
CU_W_BRIDGE = GROUP_W         # the copper bridge spans the group's width (a lateral hop is taken the same)
CU_T_MIN = 0.2e-3             # m, thinnest solderable copper strip — ASSUMED
L_BRIDGE = PITCH + 2 * 0.010  # m, one row pitch across the boundary plus overlaps
INTERCONNECT_FRAC = 0.25      # interconnect R as a fraction of the cell R — ASSUMED rule
L_LEAD = 0.15                 # m, each terminal lead to the connector — ASSUMED
R_CONNECTOR = 0.5e-3          # ohm, XT90-S class contact resistance, per pair — spec (0.3-0.6)
CONNECTOR_RATING_A = 90.0     # A continuous, XT90 class — spec
ESC_CLASS_I_A = 80.0          # A continuous, the 12S ESC class layer 1's ESC_MASS row names — class figure
CONNECTOR_MASS = 0.030        # kg, pair — class figure
C_ESC_INPUT_F = 1500e-6       # F, the ESC's bulk input capacitance — ASSUMED
BMS_MASS = 0.120              # kg, 12S board + current sense + contactor — class figure
BMS_HARNESS_MASS = 0.040      # kg, balance leads and NTCs — ASSUMED
ENCLOSURE_PLIES = 2
INS_T = 0.005                 # m, foam between enclosure and cells — CITED fischer26e_env INS_T_ADOPTED
#                               (v1 cross-audit A-13: env owns it). env imports this module, so the
#                               number is carried as a snapshot and cross-checked when env is loaded.
HEATER_FILM_KG_M2 = 0.30      # kg/m^2, polyimide film heater — class figure
POTTING_MASS = 0.150          # kg, adhesive, potting, fasteners in the module — ASSUMED
T_CELL_MAX_C = 60.0           # C, upper operating limit assumed for the Si-anode cell — ASSUMED (R-PD-CELL)
FUSE_RULE = 1.33              # pack fuse at this multiple of the climb current, next 10 A up — ASSUMED rule
FUSE_RATING_A = 10.0 * math.ceil(FUSE_RULE * I_MAX_A / 10.0)


def sheet_r_uniform_injection(rho_e, L, w, t):
    """A collector strip of length L fed uniformly along its length and
    drained at one end dissipates as if its resistance were rho L / (3 w t)."""
    return rho_e * L / (3 * w * t)


def interconnect(cu_t, ni_t):
    """Resistance and mass of the whole interconnect for a copper bridge
    thickness cu_t. Nickel sheets per group (2 planes), a copper bridge per
    series hop, one layer link, two terminal leads at the bus gauge."""
    hops = PACK["S"] - 1
    L_group = GROUP_L
    R_ni_plane = sheet_r_uniform_injection(RHO_NI_OHM_M, L_group, GROUP_W, ni_t)
    R_bridge = RHO_CU_OHM_M * L_BRIDGE / (CU_W_BRIDGE * cu_t)
    A_lead = LEAD_A_M2
    R_link = RHO_CU_OHM_M * (BLOCK_H + 2 * 0.020) / A_lead
    R_leads = 2 * RHO_CU_OHM_M * L_LEAD / A_lead
    R_total = hops * (2 * R_ni_plane + R_bridge) + R_link + R_leads
    m_ni = PACK["S"] * 2 * L_group * GROUP_W * ni_t * RHO_NI_KG_M3
    m_cu = (hops * L_BRIDGE * CU_W_BRIDGE * cu_t + (BLOCK_H + 2 * 0.020) * A_lead
            + 2 * L_LEAD * A_lead) * RHO_CU_KG_M3
    return dict(cu_t=cu_t, ni_t=ni_t, hops=hops, R_ni_plane=R_ni_plane, R_bridge=R_bridge, R_link=R_link,
                R_leads=R_leads, R_total=R_total, m_ni=m_ni, m_cu=m_cu)


def solve_interconnect():
    """The LIGHTEST (nickel gauge, copper bridge) pair that meets the
    resistance rule: every gauge in NI_T_OPTIONS against copper from CU_T_MIN
    in 0.1 mm steps to CU_T_MAX (for each gauge the thinnest copper that
    closes is its candidate). If none closes, the least-resistance pair is
    returned with closed=False and the report says FAILED."""
    best = fallback = None
    for ni_t in NI_T_OPTIONS:
        t = CU_T_MIN
        while t <= CU_T_MAX + 1e-12:
            ic = interconnect(t, ni_t)
            if fallback is None or ic["R_total"] < fallback["R_total"]:
                fallback = ic
            if ic["R_total"] <= INTERCONNECT_FRAC * R_PACK_CELLS:
                if best is None or ic["m_ni"] + ic["m_cu"] < best["m_ni"] + best["m_cu"]:
                    best = ic
                break
            t += 0.1e-3
    out = dict(best if best is not None else fallback)
    out["closed"] = best is not None
    return out


# the bus gauge is needed for the pack leads: select it first
L_BUS_ONE_WAY = (X_ESC - X_PACK_AFT) * ROUTING_FACTOR + SERVICE_LOOP
L_BUS_ROUND_TRIP = 2 * L_BUS_ONE_WAY
BUS_WIRE, BUS_TABLE = select_gauge(BUS_AWG_CANDIDATES, I_MAX_A, L_BUS_ROUND_TRIP, V_DROP_FRAC * V_BUS_NOM)
BUS_CLOSED = BUS_WIRE is not None
if not BUS_CLOSED:                   # publish the heaviest candidate and say FAILED
    BUS_WIRE = BUS_TABLE[0]
BUS_AWG = BUS_WIRE["awg"]
LEAD_A_M2 = BUS_WIRE["A"]
L_AVIONICS_ONE_WAY = (X_PACK_FWD - pd.X_AVIONICS) * ROUTING_FACTOR + SERVICE_LOOP
AVIONICS_WIRE, AVIONICS_TABLE = select_gauge(AVIONICS_AWG_CANDIDATES, I_HOTEL_PEAK_A,
                                             2 * L_AVIONICS_ONE_WAY, V_DROP_FRAC * V_BUS_NOM)
AVIONICS_CLOSED = AVIONICS_WIRE is not None
if not AVIONICS_CLOSED:
    AVIONICS_WIRE = AVIONICS_TABLE[0]
AVIONICS_AWG = AVIONICS_WIRE["awg"]



def governing_rule(table, chosen):
    """Which rule stops the next-lighter gauge: 'temperature', 'drop', 'both'
    or 'none' (the lightest candidate met both)."""
    lighter = [r for r in table if r["awg"] > chosen["awg"]]
    if not lighter:
        return "none — the lightest candidate met both"
    nxt = min(lighter, key=lambda r: r["awg"])
    hot, deep = nxt["dT"] > DT_WIRE_MAX, nxt["drop"] > V_DROP_LIMIT
    return "both" if hot and deep else "temperature" if hot else "drop" if deep else "none"


V_DROP_LIMIT = V_DROP_FRAC * V_BUS_NOM
BUS_GOVERNS = governing_rule(BUS_TABLE, BUS_WIRE) if BUS_CLOSED else "none met — FAILED"
R_BUS_ROUND_TRIP = BUS_WIRE["R"]
V_DROP_BUS = BUS_WIRE["drop"]
P_BUS_LOSS_CLIMB_W = I_MAX_A ** 2 * R_BUS_ROUND_TRIP
M_BUS = BUS_WIRE["mass"] + CONNECTOR_MASS                     # pack side connector counted once here
M_AVIONICS_FEED = AVIONICS_WIRE["mass"] + 0.010                # + a small connector pair — ASSUMED
X_BUS = 0.5 * (X_PACK_AFT + X_ESC)
X_AVIONICS_FEED = 0.5 * (X_PACK_FWD + pd.X_AVIONICS)

INTERCONNECT = solve_interconnect()
R_INTERCONNECT = INTERCONNECT["R_total"]
R_PACK_TOTAL = R_PACK_CELLS + R_INTERCONNECT + R_CONNECTOR
R_TO_ESC = R_PACK_TOTAL + R_BUS_ROUND_TRIP                    # what the ESC sees
V_SAG_CLIMB = I_MAX_A * R_TO_ESC


def pack_heat(I):
    q_c = I * I * R_PACK_CELLS
    q_b = I * I * (R_INTERCONNECT + R_CONNECTOR)
    return q_c, q_b, q_c + q_b


# ── 3b. the module's mass, by geometry
A_PACK_SURF = 2 * (BLOCK_L * BLOCK_W + BLOCK_L * BLOCK_H + BLOCK_W * BLOCK_H)


def holder_mass():
    plates = 2 * N_LAYERS
    cells_per_plate = PACK["n"] / plates
    vol = plates * (BLOCK_L * BLOCK_W * HOLDER_T
                    - cells_per_plate * math.pi * (pd.CELL_D / 2) ** 2 * HOLDER_T)
    return vol * RHO_PA


M_HOLDERS = holder_mass()
M_ENCLOSURE = ENCLOSURE_PLIES * MIN_PLY * A_PACK_SURF * RHO_CFRP
M_FOAM = INS_T * A_PACK_SURF * RHO_FOAM
M_HEATER_FILM = HEATER_FILM_KG_M2 * A_PACK_SURF
M_INTERCONNECT = INTERCONNECT["m_ni"] + INTERCONNECT["m_cu"]
PACK_MODULE_ROWS = [
    ("cells", PACK["m_cells"], "layer 1, cell-by-cell"),
    ("cell holders, 4 printed plates", M_HOLDERS, "geometry, PA-CF"),
    ("nickel collectors + copper bridges + leads", M_INTERCONNECT, "geometry, resistance rule"),
    ("BMS board + contactor + balance harness", BMS_MASS + BMS_HARNESS_MASS, "class figure"),
    ("enclosure, 2-ply carbon", M_ENCLOSURE, "geometry"),
    ("foam insulation (env's adopted thickness)", M_FOAM, f"geometry at {INS_T*1000:.0f} mm (env, CITED)"),
    ("heater film (env sizes the power)", M_HEATER_FILM, "class figure kg/m^2"),
    ("potting, adhesive, fasteners", POTTING_MASS, "ASSUMED"),
    ("main connector, pack half", CONNECTOR_MASS / 2, "class figure"),
]
PACK_MODULE_MASS = sum(m for _, m, _ in PACK_MODULE_ROWS)
PACK_MODULE_DELTA = PACK_MODULE_MASS - pd.PACK_MASS
PACK_CELL_FRAC_BUILT = PACK["m_cells"] / PACK_MODULE_MASS
C_PACK_J_K = (PACK["m_cells"] * CP_CELL + M_HOLDERS * CP_PA + INTERCONNECT["m_ni"] * CP_NI
              + INTERCONNECT["m_cu"] * CP_CU)
# A-52 (rev 3): `env` owns the pack thermal model (env imports this file, so this
# file cannot import env). The foam-only k A / t this file published in rev 2 is
# SUPERSEDED — kept under its own name for the record and used for nothing —
# and UA_PACK is env's adopted conductance (foam + the enclosure's natural-
# convection film), CITED as a snapshot with its source; checked live when env
# is already loaded.
UA_FOAM_ONLY_SUPERSEDED = K_FOAM * A_PACK_SURF / INS_T     # W/K, rev 2's foam-only verdict — SUPERSEDED
UA_PACK = 0.77687             # W/K — CITED fischer26e_env.py UA_INS_ADOPTED = ua_insulation(INS_T_ADOPTED), rev-3 freeze
UA_PACK_SOURCE = "env.UA_INS_ADOPTED (snapshot)"
T_PACK_HOT_CLIMB_C = (T_POD_HOT_K - T_REF_K) + pack_heat(I_MAX_A)[2] * pd.MISSION["t_climb"] / C_PACK_J_K
P_PACK_HEAT_CLIMB_W = pack_heat(I_MAX_A)[2]
P_PACK_HEAT_CRUISE_W = pack_heat(I_CRUISE_A + I_HOTEL_A)[2]

# ── 3c. the pack's retention: lam's laminates, this file's hardware (rev 3, A-8/A-9)
# v1-rev 2 sized a hat-section keel and two ring frames here while `lam` laid
# its own keel and pod frames: one part, two sizings, both composed. Now: `lam`
# owns the keel (beams + floor) and the retention frames on loft's stations, on
# one load set (lam.PACK_LOADS); this file owns the hardware and publishes the
# 'pack mounting + crash retention' row as lam's keel (imported) + the hardware.
# The retention frames are NOT in this row: they are inside lam's pod row.
POD_PERIM = math.pi * pd.D_POD_EQ
RAIL_A = 4.3e-5               # m^2, 15 x 15 x 1.5 aluminium angle section
STRAP_MASS = 0.030            # kg, 25 mm aramid webbing + cam buckle, each — class figure
LATCH_MASS = 0.020            # kg, quarter-turn latch, each — class figure
N_LAUNCH_LIFE = 500           # launches in the airframe's life — ASSUMED programme figure
FATIGUE_SCATTER = 3.0         # test cycles per life cycle — family practice
if HAVE_LAM:
    M_KEEL = lam.M_KEEL_LAM
    KEEL_SOURCE = (f"lam.M_KEEL_LAM (imported): 2 beams + floor over lam's {lam.KEEL_SPAN*1000:.0f} mm span, "
                   f"{lam.PACK_LOADS['down_case']} down + corner-peak shoe")
else:                          # lam absent: layer 1's retention allowance less this file's hardware, and SAY so
    M_KEEL = None
    KEEL_SOURCE = "lam ABSENT — layer 1's allowance less the hardware (no keel is sized in this run)"
M_RAILS = 2 * RAIL_A * BLOCK_L * RHO_AL_KG_M3
M_STRAPS = 2 * STRAP_MASS
M_LATCHES = 2 * LATCH_MASS
M_PACK_HARDWARE = M_RAILS + M_STRAPS + M_LATCHES              # kg, THIS file's share of the mounting row
if M_KEEL is None:
    M_KEEL = max(pd.STRUCT_PACK_FRAC * pd.PACK_MASS - M_PACK_HARDWARE, 0.0)
PACK_STRUCT_ROWS = [
    ("crash keel + floor — lam's laminate, imported", M_KEEL, KEEL_SOURCE),
    ("pack rails, 2 x aluminium angle", M_RAILS, "geometry"),
    ("straps + buckles", M_STRAPS, "class figure"),
    ("hatch latches", M_LATCHES, "class figure"),
    # kept at 0 kg so readers that look this row up by name (mass, mfg) find it and
    # read the truth: the retention frames are lam's, in the POD row, not here
    ("ring frames, fwd + aft — lam's, in lam.M_POD_LAM (0 here)", 0.0, "rev 3: owned by lam (A-9)"),
]
PACK_STRUCT_MASS = sum(m for _, m, _ in PACK_STRUCT_ROWS)     # the 'pack mounting' row: lam keel + hardware
M_RETENTION_FRAMES_LAM = lam.M_RETENTION_FRAMES_LAM if HAVE_LAM else 0.0   # printed; in lam's POD row, not here
# THE RETENTION MASS SPLIT (A-8/A-9), one number per reader:
#   `mass` mounting row  = install.PACK_STRUCT_MASS  (= lam.M_KEEL_LAM + install.M_PACK_HARDWARE)
#   `mass` pod row       = lam.M_POD_LAM (less the pusher bulkhead, as now): it holds the retention frames
#   `mfg` BOM            = lam.M_KEEL_LAM (its 'crash keel' filter keeps working) + install.M_PACK_HARDWARE
RETENTION_SPLIT = dict(keel_lam=M_KEEL, hardware_install=M_PACK_HARDWARE, mounting_row=PACK_STRUCT_MASS,
                       frames_lam_in_pod_row=M_RETENTION_FRAMES_LAM)
PACK_STRUCT_L1 = pd.STRUCT_PACK_FRAC * pd.PACK_MASS
PACK_STRUCT_DELTA = PACK_STRUCT_MASS - PACK_STRUCT_L1
HATCH_L = BLOCK_L + 0.020
HATCH_H = BLOCK_H + 0.020
HATCH_ARC_FRAC = HATCH_H / POD_PERIM
E_SPARK_J = 0.5 * C_ESC_INPUT_F * V_BUS_MAX ** 2
P_CONNECTOR_W = I_MAX_A ** 2 * R_CONNECTOR

# ── 3d. the swap
SWAP_STEPS = [
    ("open the starboard hatch (2 quarter-turn latches)", 15.0),
    ("release two straps", 15.0),
    ("disconnect BMS/telemetry connector", 10.0),
    ("disconnect main connector (anti-spark)", 10.0),
    ("slide the pack out on its rails", 20.0),
    ("slide the fresh pack in to the stop", 25.0),
    ("connect main, connect BMS, BMS self-test", 30.0),
    ("tension straps, close and latch the hatch", 30.0),
]                              # every duration ASSUMED; R-INSTALL-8 times it
T_SWAP_S = sum(t for _, t in SWAP_STEPS)
T_SWAP_REQ_S = 180.0          # s, the stated requirement — ASSUMED


def pack_report():
    print()
    print("=" * 84)
    print("3. THE PACK AS A STRUCTURE")
    print("=" * 84)
    print(f"  3a. block: {PACK['S']}S{PACK['P']}P = {PACK['n']} cells vertical on {PITCH*1000:.1f} mm, {COLS} across x "
          f"{ROWS_PER_LAYER} rows x {N_LAYERS} layers = {BLOCK_L*1000:.0f} x {BLOCK_W*1000:.0f} x {BLOCK_H*1000:.0f} mm "
          f"(layer 1's two-layer closure)")
    print(f"      each {PACK['P']}P group is {GROUP_COLS} x {GROUP_ROWS} cells ({GROUP_W*1000:.0f} x {GROUP_L*1000:.0f} mm), "
          f"{GROUPS_PER_LAYER} groups per layer "
          + ("" if TILING_CLOSED else "— FAILED: no rectangular tiling gives the series count; ") + "adjacent groups flipped so the")
    print(f"      series bridge lies in one plane; pack x {X_PACK_FWD:.3f}..{X_PACK_AFT:.3f} m centred on X_PACK_C")
    ic = INTERCONNECT
    print(f"      interconnect: nickel {ic['ni_t']*1000:.2f} mm collector per group plane, {ic['R_ni_plane']*1e6:.0f} uOhm each "
          f"(uniform injection, rho L / 3wt); copper bridge {ic['cu_t']*1000:.1f} x {CU_W_BRIDGE*1000:.0f} mm, {ic['R_bridge']*1e6:.0f} uOhm;")
    print(f"      {ic['hops']} hops + layer link {ic['R_link']*1e6:.0f} + leads {ic['R_leads']*1e6:.0f} uOhm (AWG {BUS_AWG}) = "
          f"{R_INTERCONNECT*1000:.2f} mOhm = {R_INTERCONNECT/R_PACK_CELLS:.0%} of the cell R (rule {INTERCONNECT_FRAC:.0%}) "
          f"-> {'MET' if R_INTERCONNECT <= INTERCONNECT_FRAC*R_PACK_CELLS else 'FAILED'}; {M_INTERCONNECT*1000:.0f} g")
    print(f"      climb: {I_MAX_A/PACK['P']:.2f} A per cell ({I_MAX_A/PACK['P']/PACK['cell']['Ah']:.2f} C) vs the cell's "
          f"{PACK['cell']['I_cont']:.0f} A; bridge loss {I_MAX_A**2*ic['R_bridge']*1000:.0f} mW per hop into {PACK['P']} cans")
    print(f"      pack terminal R {R_PACK_TOTAL*1000:.2f} mOhm; with the bus the ESC sees {R_TO_ESC*1000:.2f} mOhm -> "
          f"sag {V_SAG_CLIMB:.2f} V at {I_MAX_A:.0f} A ({V_SAG_CLIMB/V_BUS_NOM:.1%})")
    print(f"      BMS on the top face, contactor + {FUSE_RATING_A:.0f} A fuse in the pack (ASSUMED rule 1.33 x I_MAX)")
    print()
    print(f"  3b. module mass by geometry (layer 1: {pd.PACK_MASS:.3f} kg at PACK_CELL_FRAC {pd.PACK_CELL_FRAC:.2f})")
    for n_, m, b in PACK_MODULE_ROWS:
        print(f"      {n_:48s}{m:8.3f} kg   {b}")
    print(f"      {'PACK MODULE':48s}{PACK_MODULE_MASS:8.3f} kg   cell fraction {PACK_CELL_FRAC_BUILT:.3f}; "
          f"delta vs layer 1 {PACK_MODULE_DELTA:+.3f} kg")
    print(f"      layer 1 now carries this module's v1 cell fraction {pd.PACK_CELL_FRAC:.4f} (PACK_CELL_FRAC); re-built on "
          f"{PACK['S']}S{PACK['P']}P the")
    print(f"      overhead is {PACK_MODULE_MASS-PACK['m_cells']:.3f} kg against layer 1's {pd.PACK_MASS-PACK['m_cells']:.3f} kg "
          f"(fraction {PACK_CELL_FRAC_BUILT:.4f}): see RE-BASELINE 2 CONVERGENCE; `mass` composes it")
    wall = INS_T + ENCLOSURE_PLIES * MIN_PLY
    env_mod = sys.modules.get("fischer26e_env")
    env_t = getattr(env_mod, "INS_T_ADOPTED", None) if env_mod is not None else None
    print(f"      foam {INS_T*1000:.1f} mm (env's, CITED) + {ENCLOSURE_PLIES}-ply wall {ENCLOSURE_PLIES*MIN_PLY*1000:.2f} mm = "
          f"{wall*1000:.2f} mm per side vs layer 1's PACK_WALL_ALLOW {pd.PACK_WALL_ALLOW*1000:.1f} mm -> "
          f"{'fits' if wall <= pd.PACK_WALL_ALLOW else 'does NOT fit'}; "
          + ("env not loaded in this run: the snapshot stands" if env_t is None else
             f"env loaded: INS_T_ADOPTED {env_t*1000:.1f} mm ({'agrees' if abs(env_t - INS_T) < 1e-9 else 'DISAGREES — re-cite'})"))
    print()
    print(f"  3c. retention (rev 3, A-8/A-9): ONE owner per part, ONE load set. `lam` lays the keel, the floor and the "
          f"two retention")
    if HAVE_LAM:
        pl, kl, pf = lam.PACK_LOADS, lam.KEEL, lam.PACK_AFT_FRAME
        print(f"      frames on loft's stations (x {lam.X_RET_FWD:.3f} / {lam.X_RET_AFT:.3f} m) on lam.PACK_LOADS: forward crash "
              f"{pl['P_crash_fwd']:.0f} N (sd 4c), down {pl['N_down_ult']:.2f} g ({pl['down_case']}),")
        print(f"      shoe {pl['P_shoe']:.0f} N at the corner-peak {pl['a_rail_peak']:.3f} g (sd 4b; this file's sd return "
              f"{P_SHOE_ULT_N:.0f} N -> {'agrees' if abs(pl['P_shoe'] - P_SHOE_ULT_N) < 1e-6 else 'DISAGREES'}).")
        print(f"      imported: keel + floor {lam.M_KEEL_LAM:.3f} kg ({kl['n_cap']} UD plies a cap, {kl['n_web']}-ply webs, "
              f"{lam.KEEL_L*1000:.0f} mm long), shoe fatigue MS {kl['fatigue_MS']:+.1f} on lam's caps;")
        print(f"      pack-aft frame {pf['m']:.3f} kg ({pf['n_pl']} plies, RF {pf['rf']:.2f}) and the pack-fwd bulkhead: "
              f"{lam.M_RETENTION_FRAMES_LAM:.3f} kg, INSIDE lam's pod row, not here.")
    else:
        print(_wrap(f"lam ABSENT ({'; '.join(LAM_STATUS)}): no keel is sized in this run; the row carries layer 1's "
                    f"allowance less the hardware ({M_KEEL:.3f} kg) and says so.", indent="      ", hang="      "))
    print(f"      this file's hardware: rails {M_RAILS*1000:.0f} g, straps {M_STRAPS*1000:.0f} g, latches "
          f"{M_LATCHES*1000:.0f} g = {M_PACK_HARDWARE:.3f} kg (install.M_PACK_HARDWARE); the rails bear the")
    print(f"      down case into lam's floor, the straps and latches hold the pack against the retention frames — "
          f"they carry no primary crash load")
    print(f"      R-INSTALL-7: {N_LAUNCH_LIFE} launches x {FATIGUE_SCATTER:.0f} = {N_LAUNCH_LIFE*FATIGUE_SCATTER:,.0f} cycles at "
          f"{P_SHOE_LIMIT_N:.0f} N on a keel-and-shoe coupon (lam's layup), no delamination, stiffness within 5%")
    print(_wrap("pack mounting row: " + ", ".join(f"{n_} {m*1000:.0f} g" for n_, m, _ in PACK_STRUCT_ROWS),
                indent="      ", hang="      "))
    print(f"      TOTAL {PACK_STRUCT_MASS:.3f} kg vs layer 1's row (STRUCT_PACK_FRAC {pd.STRUCT_PACK_FRAC:.4f} x pack) {PACK_STRUCT_L1:.3f} kg: "
          f"{PACK_STRUCT_DELTA:+.3f} kg")
    print()
    print(f"  3d. swap: starboard hatch {HATCH_L*1000:.0f} x {HATCH_H*1000:.0f} mm = {HATCH_ARC_FRAC:.0%} of the pod circumference "
          f"at the bay (R-INSTALL-9: `loft`/`lam` frame it)")
    for s_, t in SWAP_STEPS:
        print(f"      {s_:56s}{t:5.0f} s")
    print(f"      {'sequence total (every step ASSUMED)':56s}{T_SWAP_S:5.0f} s vs {T_SWAP_REQ_S:.0f} s required -> "
          f"{'MET' if T_SWAP_S <= T_SWAP_REQ_S else 'FAILED'}; R-INSTALL-8 times it on the bench, no tools")
    print(f"      main connector XT90-S class: {CONNECTOR_RATING_A:.0f} A rating vs {I_MAX_A:.0f} A ({CONNECTOR_RATING_A/I_MAX_A:.2f}x, "
          f"{'MET' if CONNECTOR_RATING_A >= I_MAX_A else 'FAILED'}), "
          f"{R_CONNECTOR*1000:.1f} mOhm -> {P_CONNECTOR_W:.1f} W at climb; anti-spark absorbs "
          f"{E_SPARK_J:.1f} J ({C_ESC_INPUT_F*1e6:.0f} uF at {V_BUS_MAX:.1f} V)")


def bus_report():
    print()
    print("=" * 84)
    print("4. HIGH-CURRENT BUS AND HARNESS")
    print("=" * 84)
    print(f"  pack aft face x {X_PACK_AFT:.3f} -> ESC x {X_ESC:.2f} m: {L_BUS_ONE_WAY:.2f} m per conductor "
          f"(x{ROUTING_FACTOR} routing + {SERVICE_LOOP:.2f} m loop), {L_BUS_ROUND_TRIP:.2f} m round trip")
    print(f"  rules: rise <= {DT_WIRE_MAX:.0f} K at {I_MAX_A:.0f} A in still pod air at {T_POD_HOT_K-T_REF_K:.1f} C (the hot field), "
          f"drop <= {V_DROP_FRAC:.1%} of {V_BUS_NOM:.1f} V = {V_DROP_LIMIT:.2f} V round trip")
    print(f"  natural convection: Morgan Nu = C Ra^n on the wire OD + radiation at eps {EMISSIVITY}; silicone wall "
          f"0.5 mm + 8% d (ASSUMED)")
    print(f"  {'AWG':>5s}{'mm^2':>7s}{'OD mm':>7s}{'W/m':>6s}{'h':>6s}{'rise K':>8s}{'mOhm':>7s}{'drop V':>8s}{'kg':>7s}")
    for r in BUS_TABLE:
        print(f"  {r['awg']:5d}{r['A']*1e6:7.2f}{r['d_od']*1000:7.2f}{r['q']:6.1f}{r['h']:6.1f}{r['dT']:8.1f}{r['R']*1000:7.2f}"
              f"{r['drop']:8.3f}{r['mass']:7.3f}{'   MET' if r['met'] else '   FAILED'}")
    b = BUS_WIRE
    print(f"  {'ADOPTED' if BUS_CLOSED else 'FAILED: no candidate meets both rules; the heaviest shown,'} AWG {BUS_AWG}: {b['A']*1e6:.2f} mm^2, drop {V_DROP_BUS:.3f} V ({V_DROP_BUS/V_BUS_NOM:.2%}), "
          f"{P_BUS_LOSS_CLIMB_W:.1f} W at climb, {I_CRUISE_A**2*R_BUS_ROUND_TRIP:.1f} W at cruise; {b['mass']*1000:.0f} g of wire")
    print(f"  the rule that stops the next-lighter gauge: {BUS_GOVERNS}; both rules are stated and either can be moved")
    a = AVIONICS_WIRE
    print(f"  12S feed to the avionics DC/DC at x {pd.X_AVIONICS:.2f}: {I_HOTEL_A:.1f} A steady, {I_HOTEL_PEAK_A:.1f} A with the "
          f"cryocooler cooling down, {L_AVIONICS_ONE_WAY:.2f} m per conductor -> AWG {AVIONICS_AWG}, rise {a['dT']:.1f} K, "
          f"drop {a['drop']:.3f} V, {a['mass']*1000:.0f} g")
    print(f"  bus mass {M_BUS:.3f} kg + avionics feed {M_AVIONICS_FEED:.3f} kg = {M_BUS+M_AVIONICS_FEED:.3f} kg of layer 1's "
          f"{pd.HARNESS_MASS:.2f} kg harness row — `sys` builds the rest of the loom on this")
    print(f"  the ESC sees {R_TO_ESC*1000:.2f} mOhm behind its terminals (cells {R_PACK_CELLS*1000:.1f} + interconnect "
          f"{R_INTERCONNECT*1000:.2f} + connector {R_CONNECTOR*1000:.2f} + bus {R_BUS_ROUND_TRIP*1000:.2f})")


# ═══════════════════════════════════════════════ 5. exports for `mass`
def installation_items():
    """(name, kg, x m, basis) rows for the motor group and the pack group,
    plus the bus, so `mass` can compose them against layer 1's rows."""
    motor_group = [
        ("motor", MOTOR_MASS, X_MOTOR_CG, MOTOR_SOURCE),
        ("propeller, folding", PROP_MASS_INST, X_PROP_PLANE, PROP_SOURCE),
        ("mount plate + standoffs + bolts", M_PLATE + M_STANDOFFS + 4 * BOLT_M5_MASS,
         X_BULKHEAD + L_STANDOFF / 2, "geometry, blade-out sized"),
        ("motor bulkhead, sandwich", BULKHEAD["mass"], X_BULKHEAD, "geometry, frequency sized"),
        ("ESC", pd.ESC_MASS, X_ESC, "class figure (layer 1)"),
        ("ESC heatsink + ram duct", M_HEATSINK + M_DUCT, X_ESC, "geometry, thermal sized"),
    ]
    pack_group = [(n_, m, pd.X_PACK_C, b) for n_, m, b in PACK_MODULE_ROWS]
    pack_group += [
        ("crash keel + floor (lam's, imported)", M_KEEL, pd.X_PACK_C, KEEL_SOURCE),
        ("pack rails", M_RAILS, pd.X_PACK_C, "geometry"),
        ("straps + buckles", M_STRAPS, pd.X_PACK_C, "class figure"),
        ("hatch latches", M_LATCHES, pd.X_PACK_C, "class figure"),
    ]
    bus_group = [
        (f"HV bus, AWG {BUS_AWG}, + ESC-side connector", M_BUS, X_BUS, "gauge selected"),
        (f"12S avionics feed, AWG {AVIONICS_AWG}", M_AVIONICS_FEED, X_AVIONICS_FEED, "gauge selected"),
    ]
    return dict(motor_group=motor_group, pack_group=pack_group, bus_group=bus_group)


ITEMS = installation_items()
# A-7: the exported scalar IS the sum of the rows `mass` and `mfg` compose — the
# ESC heatsink and ram duct included (v1 exported the sum without them).
MOTOR_GROUP_MASS = sum(m for _, m, _, _ in ITEMS["motor_group"])
MOTOR_GROUP_X = (sum(m * x for _, m, x, _ in ITEMS["motor_group"])
                 / sum(m for _, m, x, _ in ITEMS["motor_group"]))
PACK_GROUP_MASS = sum(m for _, m, x, _ in ITEMS["pack_group"])
PACK_GROUP_X = sum(m * x for _, m, x, _ in ITEMS["pack_group"]) / PACK_GROUP_MASS
BUS_GROUP_MASS = sum(m for _, m, x, _ in ITEMS["bus_group"])
L1_ROWS = {r[0]: r for r in pd.MASS_ITEMS}
PACK_GROUP_L1 = (L1_ROWS["battery pack, as built"][1] + L1_ROWS["pack mounting + crash retention"][1])
PACK_GROUP_DELTA = PACK_GROUP_MASS - PACK_GROUP_L1
MOTOR_GROUP_L1 = L1_ROWS["motor + ESC + propeller + mount"][1]
MOTOR_GROUP_DELTA = MOTOR_GROUP_MASS - MOTOR_GROUP_L1
MTOW_IF_ADOPTED = MTOW + MOTOR_GROUP_DELTA + PACK_GROUP_DELTA


def exports_report():
    print()
    print("=" * 84)
    print("5. INSTALLATION ITEMS — what `mass` composes, against the layer-1 rows")
    print("=" * 84)
    for grp, l1name in (("motor_group", "motor + ESC + propeller + mount"),
                        ("pack_group", "battery pack, as built + pack mounting + crash retention"),
                        ("bus_group", "harness (partial)")):
        print(f"  {grp}  (layer 1 row: {l1name})")
        for n_, m, x, b in ITEMS[grp]:
            print(f"     {n_:46s}{m:8.3f} kg  x {x:6.3f}   {b}")
        tot = sum(m for _, m, x, _ in ITEMS[grp])
        xg = sum(m * x for _, m, x, _ in ITEMS[grp]) / tot
        print(f"     {'group':46s}{tot:8.3f} kg  x {xg:6.3f}")
    r = L1_ROWS["motor + ESC + propeller + mount"]
    print(f"  motor group {MOTOR_GROUP_MASS:.3f} kg at x {MOTOR_GROUP_X:.3f} vs layer 1 {r[1]:.3f} kg at x {r[2]:.3f}: "
          f"{MOTOR_GROUP_DELTA:+.3f} kg")
    print(f"  pack group {PACK_GROUP_MASS:.3f} kg at x {PACK_GROUP_X:.3f} vs layer 1 {PACK_GROUP_L1:.3f} kg at x "
          f"{L1_ROWS['battery pack, as built'][2]:.3f}: {PACK_GROUP_DELTA:+.3f} kg "
          f"(module {PACK_MODULE_DELTA:+.3f}, structure {PACK_STRUCT_DELTA:+.3f})")
    print(f"  bus {BUS_GROUP_MASS:.3f} kg of the {pd.HARNESS_MASS:.2f} kg harness row (`sys` owns the row)")
    print(f"  if `mass` adopted both groups as built: MTOW {MTOW:.3f} -> {MTOW_IF_ADOPTED:.3f} kg ({MTOW_IF_ADOPTED-MTOW:+.3f}); "
          f"NOT adopted here — MTOW stays layer 1's")


# ─────────────────────── RE-BASELINE 2 convergence: this module vs pd's snapshot
# Layer 1 carries this module's v1 build-ups as CITED snapshots (the motor group
# as itemised, the heatsink, the mount, the pack cell fraction, the retention
# fraction). Each is re-built here on THIS aircraft; a difference outside the
# stated tolerance (5% — a policy, ASSUMED) is a finding, not an error.
CONV_TOL = 0.05
CONVERGENCE = [
    # (figure, this module, pd snapshot, pd symbol)
    ("motor group, kg (ITEMS sum, A-7)", MOTOR_GROUP_MASS, MOTOR_GROUP_L1, "MOTOR_GROUP_MASS_L3"),
    ("motor, kg", MOTOR_MASS, pd.MOTOR_MASS, "MOTOR_MASS"),
    ("propeller, kg", PROP_MASS_INST, pd.PROP_MASS, "PROP_MASS"),
    ("mount: plate, standoffs, bolts, bulkhead, kg", M_MOUNT_TOTAL, pd.MOTOR_MOUNT_MASS, "MOTOR_MOUNT_MASS"),
    ("ESC heatsink + ram duct, kg", M_HEATSINK + M_DUCT, pd.ESC_HEATSINK_MASS, "ESC_HEATSINK_MASS"),
    ("pack module, kg", PACK_MODULE_MASS, pd.PACK_MASS, "PACK_MASS"),
    ("pack cell fraction", PACK_CELL_FRAC_BUILT, pd.PACK_CELL_FRAC, "PACK_CELL_FRAC"),
    ("retention / module mass", PACK_STRUCT_MASS / PACK_MODULE_MASS, pd.STRUCT_PACK_FRAC, "STRUCT_PACK_FRAC"),
    ("pack group, kg (module + retention)", PACK_GROUP_MASS, PACK_GROUP_L1, "MASS_ITEMS rows"),
]
CONVERGENCE_OUTSIDE = [c[0] for c in CONVERGENCE if abs(c[1] / c[2] - 1) > CONV_TOL]


def convergence_report():
    print()
    print("=" * 84)
    print("RE-BASELINE 2 CONVERGENCE — this module on the new aircraft vs the snapshot layer 1 carries")
    print("=" * 84)
    print(f"  aircraft {MTOW:.2f} kg, {PACK['S']}S{PACK['P']}P ({pd.PACK_MASS:.2f} kg pack row); motor from {MOTOR_SOURCE}; "
          f"tolerance {CONV_TOL:.0%}")
    print(f"  {'figure':46s}{'this module':>12s}{'pd snapshot':>12s}{'delta':>9s}  verdict  (pd symbol)")
    for name, mine, ref, sym in CONVERGENCE:
        d = mine / ref - 1
        print(f"  {name:46s}{mine:12.4f}{ref:12.4f}{d:+9.1%}  {'inside ' if abs(d) <= CONV_TOL else 'OUTSIDE'}  ({sym})")
    if CONVERGENCE_OUTSIDE:
        print(_wrap("outside tolerance (findings, carried in the UPSTREAM FINDING section): " + "; ".join(CONVERGENCE_OUTSIDE),
                    indent="  ", hang="     "))
    else:
        print("  every figure is inside its tolerance: layer 1's snapshot of this module holds on the new aircraft")


def upstream_report():
    print()
    print("=" * 84)
    print("UPSTREAM FINDING — fischer26e_pd.py")
    print("=" * 84)
    ic = INTERCONNECT
    items = [
        f"MASS_ITEMS 'motor + ESC + propeller + mount' {MOTOR_GROUP_L1:.3f} kg -> {MOTOR_GROUP_MASS:.3f} kg ({MOTOR_GROUP_DELTA:+.3f}) "
        f"at x {MOTOR_GROUP_X:.3f}: motor {MOTOR_MASS:.3f} kg [{MOTOR_SOURCE}], prop {PROP_MASS_INST*1000:.0f} g, mount "
        f"{M_MOUNT_TOTAL:.3f}, ESC sink + duct {M_HEATSINK + M_DUCT:.3f} kg. MOTOR_GROUP_MASS now equals its ITEMS sum (A-7).",
        f"PACK_CELL_FRAC {pd.PACK_CELL_FRAC:.4f} (v1, 12S24P) -> {PACK_CELL_FRAC_BUILT:.4f} on {PACK['S']}S{PACK['P']}P: a {PACK['P']}P "
        f"group {'cannot span' if GROUP_COLS < COLS else 'spans'} the {COLS}-cell width, so it is {GROUP_COLS} x {GROUP_ROWS}; the "
        f"{INTERCONNECT_FRAC:.0%} resistance rule needs {ic['ni_t']*1000:.2f} mm nickel + {ic['cu_t']*1000:.1f} mm copper = "
        f"{M_INTERCONNECT:.3f} kg of interconnect. Pack module {pd.PACK_MASS:.3f} -> {PACK_MODULE_MASS:.3f} kg ({PACK_MODULE_DELTA:+.3f}).",
        f"STRUCT_PACK_FRAC {pd.STRUCT_PACK_FRAC:.4f} -> {PACK_STRUCT_MASS / PACK_MODULE_MASS:.4f} (mounting row {PACK_STRUCT_MASS:.3f} kg "
        f"= lam's keel {M_KEEL:.3f} + hardware {M_PACK_HARDWARE:.3f}; A-8/A-9 decided: lam owns the laminates on one load set, "
        f"the retention frames ({M_RETENTION_FRAMES_LAM:.3f} kg) sit in lam's pod row).",
        f"harness: the high-current bus from the pack (aft face x {X_PACK_AFT:.3f}, R-PD-CG) to the ESC (x {X_ESC:.2f}) is "
        f"{L_BUS_ONE_WAY:.2f} m per conductor and needs AWG {BUS_AWG} for the {V_DROP_FRAC:.0%} drop rule at {I_MAX_A:.0f} A: "
        f"{M_BUS:.3f} kg, {M_BUS / pd.HARNESS_MASS:.0%} of layer 1's {pd.HARNESS_MASS:.3f} kg HARNESS_MASS row ({'`sys` must re-close it' if M_BUS > 0.25 * pd.HARNESS_MASS else 'inside it'}).",
        f"ESC_MASS {pd.ESC_MASS:.2f} kg is an 80 A class; the climb bus current is {I_MAX_A:.1f} A "
        f"({'inside' if I_MAX_A <= ESC_CLASS_I_A else 'ABOVE'} it); fuse {FUSE_RATING_A:.0f} A, connector {CONNECTOR_RATING_A:.0f} A.",
        f"motor thermal (A-46, one model): the package's network (R_int {R_INT_MOTOR:.3f} K/W anchored on the rating, prop's "
        f"losses) puts the winding at {MOTOR_WORST_FLIGHT['pt']['T_wind']:.0f} C at '{MOTOR_WORST_FLIGHT['label']}' against "
        f"{T_WIND_LIMIT_C:.0f} C"
        + (f"; the hot climb needs a torque-current limit of {HOT_CLIMB_I_Q_LIMIT_A:.1f} A of {prop.I_MAX:.1f} "
           f"({'a derate' if HOT_DERATE_NEEDED else 'none'}); on layer 1's bookkeeping the hot day holds "
           f"{T_ONSTATION_HOT_DERATED:.3f} h against the {pd.T_ONSTATION_REQ:.1f} h requirement "
           f"({'met' if HOT_REQ_MET else 'MISSED'}): T_ONSTATION_REQ carries no temperature, and the 5 % margin is taken "
           f"at ISA ({T_ONSTATION_ISA_L1:.3f} h). R-PD-MOTOR needs a continuous rating stated at the hot climb."
           if HAVE_PROP else "; prop absent, no operating points."),
    ]
    for f in items:
        print(_wrap("* " + f, indent="  ", hang="    "))


def requirements_report():
    print()
    print("=" * 84)
    print("6. REQUIREMENTS THIS MODULE ISSUES (tests and other modules' work; not computed margins)")
    print("=" * 84)
    for r in REQUIREMENTS:
        print(_wrap(r, indent="  ", hang="               "))


REQUIREMENTS = [
    f"R-INSTALL-1  motor braked and blades folded (< {RPM_FOLD_CONFIRM:.0f} rpm) within {T_FOLD_S:.1f} s of the recovery command, "
    f"before the pilot chute; the unfolded disc sits {-CLEAR['clear_bottomed']*1000:.0f} mm below the turret at full airbag stroke.",
    f"R-INSTALL-2  motor mount modes measured on the pod (tap test): axial and rocking >= {F_MOUNT_TARGET_HZ:.0f} Hz "
    f"(computed {BULKHEAD['f_ax']:.0f} / {BULKHEAD['f_rock']:.0f} Hz on a plate formula; `flutter`'s GVT list gets them).",
    f"R-INSTALL-3  propeller balanced to G{G_BALANCE*1000:.1f} (ISO 21940-11) after every fold/unfold; residual {residual_unbalance_force(RPM_BAND[1]):.1f} N.",
    f"R-INSTALL-4  one-blade-out: the mount carries {SF_ULT*F_BLADE_OUT_N:,.0f} N rotating for {BLADE_OUT_DWELL_S:.1f} s at {RPM_BAND[1]:,.0f} rpm "
    f"and the ESC cuts on the vibration/current signature within that time — sled or spin-pit test.",
    f"R-INSTALL-5  ESC current limit law on prop's loss model: bus current held at the junction limit {T_J_LIMIT:.0f} C; at the "
    f"bounding current the worst flight case allows {ESC_WORST['I_derate']:.0f} A, and "
    f"{'no flight case draws more at its own point' if not ESC_DERATE_CASES else 'it BINDS at ' + '; '.join(ESC_DERATE_CASES)}; "
    f"the sink ({HS_N_FIN} x {HS_FIN_H*1000:.0f} mm fins) verified in a chamber at {pd.T_AMB_MAX:+.0f} C with the duct at "
    f"{ESC_WORST['V_duct']:.1f} m/s, and the ESC's loss at {I_MAX_A:.0f} A within 10% of {P_ESC_CLIMB_W:.0f} W (R-PROP-5).",
    f"R-INSTALL-6  winding temperature at the climb current, {pd.T_AMB_MAX:+.0f} C, {MOTOR_CASES[1]['pt']['V_cool']:.0f} m/s local flow: "
    f"<= {T_WIND_LIMIT_C:.0f} C steady (THE model {MOTOR_CASES[1]['pt']['T_wind']:.0f} C, R_int {R_INT_MOTOR:.3f} K/W anchored on "
    f"the rating: measure R_int and the bell path separately)"
    + (f"; the hot climb is flown at a torque-current limit of {HOT_CLIMB_I_Q_LIMIT_A:.1f} A "
       f"({'a DERATE' if HOT_DERATE_NEEDED else 'the rating'}) with winding thermistor telemetry" if HAVE_PROP else "")
    + f"; static dwell on the rail <= {0.5 * MOTOR_STATIC_DWELL_S:.0f} s at {pd.T_AMB_MAX:+.0f} C (half the paper "
    f"{MOTOR_STATIC_DWELL_S:.0f} s to the limit) and measured.",
    f"R-INSTALL-7  keel-and-shoe coupon on lam's keel layup: {N_LAUNCH_LIFE*FATIGUE_SCATTER:,.0f} cycles at {P_SHOE_LIMIT_N:.0f} N "
    f"(corner-peak rail g), then ultimate {P_SHOE_ULT_N:.0f} N, no delamination.",
    f"R-INSTALL-8  pack swap timed on the bench: <= {T_SWAP_REQ_S:.0f} s, no tools, sequence as listed (paper: {T_SWAP_S:.0f} s).",
    f"R-INSTALL-9  the starboard hatch removes {HATCH_ARC_FRAC:.0%} of the pod circumference at the pack bay; `loft`/`lam` frame it "
    f"and show the pod's bending and torsion at that station.",
    f"R-INSTALL-10 pack crash retention proof on lam's keel and retention frames with this file's hardware: {P_CRASH_ULT_N:.0f} N "
    f"forward on the module (static sled), no cell displacement, no interconnect rupture; then "
    f"{(lam.N_DOWN_ULT if HAVE_LAM else max(N_ULT, N_CRASH_DOWN_ULT)):.2f} g down and {N_CRASH_SIDE_ULT:.2f} g side.",
    f"R-INSTALL-11 hot-day pack: cell surface <= {T_CELL_MAX_C:.0f} C after a {pd.T_AMB_MAX:+.0f} C soak and the max-power climb "
    f"(paper: {T_PACK_HOT_CLIMB_C:.1f} C adiabatic); the cell's own limit is unpublished (R-PD-CELL).",
    f"R-INSTALL-12 bus and connector: {DT_WIRE_MAX:.0f} K rise at {I_MAX_A:.0f} A for {pd.MISSION['t_climb']/60:.0f} min in the closed pod at "
    f"{pd.T_AMB_MAX:+.0f} C, connector contact resistance <= {R_CONNECTOR*1000:.1f} mOhm after 200 mating cycles.",
]


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(abs(P_CRASH_ULT_N - sd.SF_ULT * sd.N_CRASH_FWD * pd.PACK_MASS * pd.G0) < 1e-9,
       "crash load equals sd's construction")
    _a_pk = pd.CAT_PEAK_TO_MEAN * (pd.launch_case(h=pd.FIELD_ELEV_MAX, dT=pd.DT_HOT)["a_g"]
                                   + math.sin(math.radians(pd.CAT_RAIL_ELEV_DEG)))
    ok(abs(P_SHOE_ULT_N - sd.SF_ULT * _a_pk * MTOW * pd.G0) < 1e-9, "shoe load equals sd's corner-peak construction (4b)")
    if HAVE_LAM:
        ok(abs(lam.P_SHOE - P_SHOE_ULT_N) < 1e-6 and abs(lam.PACK_LOADS["P_crash_fwd"] - P_CRASH_ULT_N) < 1e-6,
           "lam's pack load set is the one this file reads from sd (one load set)")
        ok(abs(M_KEEL - lam.M_KEEL_LAM) < 1e-12, "the keel in the mounting row is lam's")
    # pusher
    ok(gyro_moment(RPM_CLIMB, 0.0) == 0.0, "no gyroscopic moment at zero rate")
    ok(abs(gyro_moment(RPM_CLIMB, 2.0) - 2 * gyro_moment(RPM_CLIMB, 1.0)) < 1e-12, "gyro moment linear in rate")
    ok(blade_out_force(0.0)[0] == 0.0, "no unbalance at zero rpm")
    ok(abs(blade_out_force(2000.0)[0] / blade_out_force(1000.0)[0] - 4.0) < 1e-9, "unbalance goes as rpm^2")
    ok(STANDOFF[1] <= SIG_AL_TY / FIT_FACTOR + 1e-6, "standoff at or below its allowable")
    ok(STANDOFF[0] >= STANDOFF[3] - 1e-12, "standoff diameter not below the solved requirement")
    ok(abs(BOLTS["MS"] - (1 / BOLTS["R"] - 1)) < 1e-12 and abs(BOLTS_BO["MS"] - (1 / BOLTS_BO["R"] - 1)) < 1e-12,
       "bolt margins are the interaction ratios' (the report prints MET/FAILED on their sign)")
    d1, d2 = solid_D(0.002), solid_D(0.004)
    ok(abs(d2 / d1 - 8.0) < 1e-9, "solid plate rigidity goes as t^3")
    ok(abs(plate_edge_moment_per_length(100.0, 0.1, 0.0) - 100.0 / (4 * math.pi)) < 1e-12,
       "point-load edge moment P/4pi recovered")
    ok(BULKHEAD["f_ax"] > 0 and BULKHEAD["f_rock"] > 0, "mount frequencies positive")
    ok(BULKHEAD["mass"] > 0 and M_MOUNT_TOTAL > 0 and MOTOR_GROUP_MASS > 0, "mount masses positive")
    ok(abs(CLEAR["clear_bottomed_folded"] - CLEAR["clear_bottomed"] - (R_PROP - R_STOWED)) < 1e-12,
       "folding gains the blade length less the stowed radius")
    ok(CLEAR["clear_contact"] - CLEAR["clear_bottomed"] > 0, "the bag holds the pod up at contact")
    # cooling: energy balances and limiting cases
    ok(abs(esc_loss_local(I_MAX_A) - P_ESC_L1_W) < 1e-9, "the fallback fit reproduces layer 1's flat eta at I_MAX")
    ok(abs(ESC_SPLIT_COND + ESC_SPLIT_SW + ESC_SPLIT_Q - 1.0) < 1e-12, "ESC loss split sums to one")
    ok(esc_loss_local(0.0) == ESC_P_Q_FIT, "zero current -> quiescent loss only")
    if HAVE_PROP:
        ok(abs(P_ESC_CLIMB_W - prop.esc_loss(I_MAX_A, V_BUS_NOM)) < 1e-12 and ESC_P_Q == prop.ESC_P_QUIESCENT,
           "A-46: the sizing loss and the quiescent share are prop's model")
        ok(abs(esc_loss_pkg(0.0) - prop.ESC_P_QUIESCENT) < 1e-12, "zero current -> prop's quiescent loss")
    for c in ESC_CASES:
        p = c["pt"]
        if p["mdot"] > 0:
            ok(abs(p["mdot"] * CP_AIR * (p["T_out"] - p["T_in"]) - p["P"]) < 1e-6, "duct air carries the ESC loss (energy balance)")
            ok(p["T_s"] >= p["T_out"] - 1e-9, "sink hotter than the exit air")
        ok(0 < p["eta_f"] <= 1.0, "fin efficiency in (0, 1]")
        ok(p["T_j"] >= p["T_s"], "junction hotter than the sink")
        ok(c["I_derate"] <= I_MAX_A + 1e-9 and c["I_derate"] >= 0, "derate current bounded")
        if c["met"]:
            ok(c["I_derate"] >= I_MAX_A - 1e-9, "a met case has no derate")
    rho0, T0, _ = pd.isa(0.0)
    ok(heatsink_point(50.0, T0, rho0, 10.0)["h"] > heatsink_point(50.0, T0, rho0, 5.0)["h"], "more duct speed, more h")
    ok(heatsink_point(50.0, T0, rho0, 10.0)["T_s"] < heatsink_point(50.0, T0, rho0, 5.0)["T_s"], "more duct speed, cooler sink")
    ok(abs(heatsink_point(0.0, T0, rho0, 10.0)["T_j"] - T0) < 1e-9, "no loss -> sink at inlet temperature")
    ok(nu_plate_laminar(0.0) == 0.0, "no flow -> no forced Nusselt")
    ok(abs(nu_plate_laminar(1e4) - 0.664 * 100.0 * PR_AIR ** (1 / 3)) < 1e-9, "laminar plate Nu closed form")
    ok(esc_derate_current(T0, rho0, 10.0) == I_MAX_A, "a cool duct needs no derate")
    ok(ESC_STATIC_DWELL_S > 0, "static dwell positive")
    if HS_SIZING_CLOSED:
        ok(ESC_CASES[1]["met"], "the sized sink holds the junction at the case it was sized for")
        ok(HS_SIZED[0] <= heatsink_mass(HS_N_FIN_MAX, HS_FIN_H_MAX)[0], "sized sink no heavier than the envelope's largest")
    ok(heatsink_point(P_ESC_CLIMB_W, T0, rho0, 10.0, 12, 0.030)["T_j"]
       < heatsink_point(P_ESC_CLIMB_W, T0, rho0, 10.0, 8, 0.012)["T_j"], "more fin area, cooler junction")
    for c in MOTOR_CASES:
        ok(0 <= c["I_derate"] <= I_MOT_MAX_A + 1e-9, "motor derate bounded")
        full = motor_point(I_MOT_MAX_A, c["rpm"], c["T_amb"] + T_REF_K, c["rho"], c["pt"]["V_cool"])
        ok((c["I_derate"] >= I_MOT_MAX_A - 1e-9) == full["met"], "motor derate iff the case fails at the rating")
        ok(abs(motor_point(c["I_derate"], c["rpm"], c["T_amb"] + T_REF_K, c["rho"], c["pt"]["V_cool"])["T_wind"]
               - T_WIND_LIMIT_C) < 1e-3 or c["I_derate"] >= I_MOT_MAX_A - 1e-9, "derate current sits on the limit")
    # motor: with alpha = 0 the rise is independent of ambient; losses positive; zero current -> iron only
    P0, cu0, fe0 = motor_losses_pd(0.0, RPM_CLIMB, T_RESIST_REF_C)
    ok(cu0 == 0.0 and fe0 > 0 and P0 == fe0, "zero current -> iron loss only")
    ok(motor_losses_pd(I_MAX_A, RPM_CLIMB, 120.0)[1] > motor_losses_pd(I_MAX_A, RPM_CLIMB, 20.0)[1],
       "hot copper loses more")
    mpt = motor_point(I_MAX_A, RPM_CLIMB, T0, rho0, 20.0)
    ok(mpt["T_wind"] > mpt["T_bell"] > T0 - T_REF_K, "winding hotter than bell hotter than ambient")
    ok(abs(mpt["T_wind"] - (mpt["T_bell"] + mpt["P"] * R_INT_MOTOR)) < 1e-9, "internal resistance bookkeeping")
    # A-46: the anchor reproduces the rating through this network; the hot climb and its bookkeeping
    if R_INT_ANCHOR_OK:
        _ra = R_ANCHOR
        _pa = motor_point(I_MOT_MAX_A, _ra["rpm"], T_AMB_RATED_C + T_REF_K, pd.RHO_SL, _ra["V_cool"])
        ok(abs(_pa["T_wind"] - T_WIND_RATED_C) < 1e-6, "the anchored network puts the rating at T_WIND_RATED on the bench")
    ok(abs(motor_rm(T_RESIST_REF_C) - MOTOR_RM_20) < 1e-12, "Rm at the reference temperature is prop's Rm")
    ok(winding_dwell(0.0, 0.0, T0, rho0, 10.0) >= DWELL_T_MAX_S or motor_iron_loss(0.0) > 0,
       "no loss, no dwell limit")
    if HAVE_PROP:
        _e1 = endurance_derated(pd.FIELD_ELEV_DESIGN, pd.DT_HOT, lambda h: 1.0)
        _pe = pd.endurance_at(pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
        ok(abs(_e1[0] - _pe[0]) < 1e-9 and abs(_e1[1] - _pe[4]) < 1e-9,
           "endurance_derated at fraction 1 IS pd.endurance_at (layer 1's bookkeeping)")
        ok(T_ONSTATION_HOT_DERATED <= T_ONSTATION_HOT_FULL + 1e-12, "a derate never adds station time")
        for c in HOT_PROFILE:
            ok(0.0 < c["frac"] <= 1.0 + 1e-12 and c["th_lim"]["ok"], "the limited point holds both limits")
            if c["governs"] != "none":
                ok(not c["th_full"]["ok"] and c["I_q_lim"] < c["W_full"]["I_q"], "a derate only where the rating fails")
                _up = thermal_state(prop.wot_point(prop.PROP, c["V"], c["h"], c["dT"], I_lim=c["I_q_lim"] * 1.001),
                                    c["h"], c["dT"])
                ok(not _up["ok"] or c["I_q_lim"] * 1.001 >= c["W_full"]["I_q"], "the limit is the largest current that holds")
        _w = HOT_CLIMB["W_full"]
        _th = thermal_state(_w, pd.FIELD_ELEV_DESIGN, pd.DT_HOT)
        ok(abs(_th["I_bus"] - _w["I_bus"] - _th["dP_cu"] / _w["V_pack"]) < 1e-12, "bus current corrected by the copper delta")
    ok(abs(mpt["T_bell"] - (T0 - T_REF_K) - mpt["P"] / (mpt["h"] * MOTOR_A_BELL)) < 1e-9, "bell convection bookkeeping")
    ok(motor_point(I_MAX_A, RPM_CLIMB, T0, rho0, 30.0)["T_wind"] < mpt["T_wind"], "more flow, cooler winding")
    ok(all(c["pt"]["Re_w"] > RE_ROT_MIN for c in MOTOR_CASES), "rotating-cylinder correlation inside its band")
    # pack thermal
    ok(pack_heat(0.0) == (0.0, 0.0, 0.0), "no current, no pack heat")
    ok(abs(pack_heat(2 * I_MAX_A)[2] / pack_heat(I_MAX_A)[2] - 4.0) < 1e-9, "pack heat goes as I^2")
    ok(C_PACK_J_K > 0 and UA_PACK > 0, "pack thermal constants positive")
    ok(UA_PACK < UA_FOAM_ONLY_SUPERSEDED, "env's film adds a resistance in series with the foam: UA below foam-only (A-52)")
    # pack structure
    ok(COLS * ROWS_PER_LAYER * N_LAYERS >= PACK["n"], "the block holds every cell")
    if TILING_CLOSED:
        ok(GROUP_ROWS * GROUP_COLS == PACK["P"], "a group is a whole rectangle of P cells")
        ok(COLS % GROUP_COLS == 0 and ROWS_PER_LAYER % GROUP_ROWS == 0, "the groups tile the layer exactly")
        ok(GROUPS_PER_LAYER * N_LAYERS == PACK["S"], "the layers hold the series count")
    ok(group_tiling(24, 8, 18, 2, 12) == (8, 3), "v1's 12S24P tiling (full-width 8 x 3 groups) is recovered")
    ok(abs(BLOCK_L - VOL["L2"]) < 1e-12 and abs(BLOCK_H - VOL["H2"]) < 1e-12, "block matches layer 1's closure")
    ok(INTERCONNECT["hops"] == PACK["S"] - 1, "one bridge per series hop")
    ok(INTERCONNECT["closed"] == (R_INTERCONNECT <= INTERCONNECT_FRAC * R_PACK_CELLS + 1e-12),
       "the interconnect verdict is its resistance against the rule")
    ok(interconnect(2 * CU_T_MIN, NI_T_OPTIONS[0])["R_bridge"] * 2 == interconnect(CU_T_MIN, NI_T_OPTIONS[0])["R_bridge"],
       "bridge R inverse in thickness")
    ok(abs(interconnect(CU_T_MIN, 2 * NI_T_OPTIONS[0])["R_ni_plane"] * 2 - interconnect(CU_T_MIN, NI_T_OPTIONS[0])["R_ni_plane"])
       < 1e-15, "nickel plane R inverse in thickness")
    ok(abs(sheet_r_uniform_injection(1.0, 3.0, 1.0, 1.0) - 1.0) < 1e-12, "uniform-injection strip: R/3")
    ok(all(m > 0 for _, m, _ in PACK_MODULE_ROWS)
       and all(m > 0 for n_, m, _ in PACK_STRUCT_ROWS if not n_.startswith("ring frames")), "pack masses positive")
    ok(abs(PACK_MODULE_MASS - sum(m for _, m, _ in PACK_MODULE_ROWS)) < 1e-12, "module mass is its rows")
    ok(abs(PACK_STRUCT_MASS - (M_KEEL + M_PACK_HARDWARE)) < 1e-12, "mounting row = lam keel + install hardware")
    ok(sum(m for n_, m, _b in PACK_STRUCT_ROWS if n_.startswith("ring frame")) == 0.0
       and not any(n_.startswith("ring frame") for n_, _m, _x, _b in ITEMS["pack_group"]),
       "no retention-frame MASS in this file's rows (they are lam's pod row)")
    ok(sum(1 for n_, _m, _b in PACK_STRUCT_ROWS if n_.startswith("crash keel")) == 1, "one keel, once")
    ok(T_SWAP_S == sum(t for _, t in SWAP_STEPS), "swap time is its steps")
    ok(FUSE_RATING_A >= FUSE_RULE * I_MAX_A and FUSE_RATING_A % 10 == 0, "fuse rating follows its rule")
    # bus
    A10, _ = awg_area(10)
    ok(abs(A10 * 1e6 - 5.26) / 5.26 < 0.01, "AWG 10 = 5.26 mm^2 within 1% (ASTM B258)")
    ok(awg_area(8)[0] > awg_area(10)[0] > awg_area(12)[0], "AWG ordering")
    ok(wire_r_per_m(A10, 20.0) < wire_r_per_m(A10, 80.0), "copper resistance rises with temperature")
    ok(wire_temperature(BUS_AWG, 0.0, T_POD_HOT_K, RHO_POD_HOT)[0] < 1e-6, "no current, no rise")
    ok(wire_temperature(BUS_AWG, I_MAX_A, T_POD_HOT_K, RHO_POD_HOT)[0]
       > wire_temperature(BUS_AWG, I_CRUISE_A, T_POD_HOT_K, RHO_POD_HOT)[0], "more current, more rise")
    ok(BUS_CLOSED == any(r["met"] for r in BUS_TABLE), "the bus verdict is the table's")
    if BUS_CLOSED:
        ok(BUS_WIRE["met"] and V_DROP_BUS <= V_DROP_LIMIT + 1e-12 and BUS_WIRE["dT"] <= DT_WIRE_MAX + 1e-9,
           "the adopted bus gauge is within both limits")
        ok(all(not r["met"] for r in BUS_TABLE if r["awg"] > BUS_AWG), "the adopted gauge is the lightest that meets both")
    ok(AVIONICS_CLOSED == any(r["met"] for r in AVIONICS_TABLE), "the avionics feed verdict is the table's")
    ok(abs(P_BUS_LOSS_CLIMB_W - V_DROP_BUS * I_MAX_A) < 1e-9, "bus loss = drop x current")
    d_od_bus = BUS_WIRE["d_od"]
    ok(h_natural_cylinder(d_od_bus, 40.0, T0, rho0)[0] > h_natural_cylinder(d_od_bus, 5.0, T0, rho0)[0], "natural h grows with dT")
    # exports
    for grp, rows in ITEMS.items():
        ok(all(m > 0 for _, m, _, _ in rows), f"{grp} masses positive")
    ok(abs(sum(m for _, m, _, _ in ITEMS["motor_group"]) - MOTOR_GROUP_MASS) < 1e-12,
       "A-7: the exported motor group mass is its ITEMS sum")
    ok(abs(MOTOR_GROUP_MASS - (MOTOR_MASS + pd.ESC_MASS + PROP_MASS_INST + M_MOUNT_TOTAL + M_HEATSINK + M_DUCT)) < 1e-12,
       "motor group = motor + ESC + prop + mount + sink and duct")
    ok(abs(PACK_GROUP_MASS - (PACK_MODULE_MASS + PACK_STRUCT_MASS)) < 1e-12, "pack group = module + structure")
    ok(abs(MTOW_IF_ADOPTED - MTOW - MOTOR_GROUP_DELTA - PACK_GROUP_DELTA) < 1e-12, "adoption arithmetic")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("MOTOR_D 106 mm / U11 bell 40.5 mm scaled in length with the R-PD-MOTOR torque, ROTOR_MASS_FRAC 0.60, PCD 60 mm, D_BULKHEAD 160 mm, standoff 25 mm, "
     "plate 120 x 3 mm at 35% lightening, core 6 mm, flange 20 mm, 3-ply face floor",
     "the pusher mount geometry; `loft` draws the pod's aft end and the motor is a class figure."),
    ("Q_PITCH_RATE 1.0 rad/s, Q_YAW_RATE 0.5 rad/s, blade-out dwell 1.0 s, F_SEPARATION 1.3, G6.3 balance, "
     "fold confirmed < 100 rpm in 2 s, 25 mm boom clearance rule, booms at the wing plane",
     "stated rates and rules for the mount and the recovery sequence; `dyn` supplies the rates, `rec` the sequence."),
    ("E_QI_WET 30 GPa, QI_STRENGTH_FRAC 0.35, core 80 kg/m^3, TAU_BOND 8 MPa, PA holders 1,100 kg/m^3, "
     "pod skin 2 plies, CF fatigue threshold 0.60 at 1e4 cycles",
     "quasi-iso, bonded-joint and fatigue design values derived from sd's UD allowables by rule of thumb; `lam` owns the coupons."),
    ("18 devices at 0.7 K/W, junction policy 150 - 40 C, heatsink 85 x 45 x 3 mm, first drawn with 8 fins 12 x 1 mm, "
     "duct velocity 0.50 x free stream, natural-convection floor 5 W/m^2 K, board c_p 800 J/kg K, 5 s rail run-up; "
     "the 55/35/10 loss split only when prop is absent",
     "the ESC heat path; the LOSS is prop's model (A-46); every constant is a class figure until the chamber run (R-INSTALL-5)."),
    ("WAKE_VELOCITY_FRAC 0.60, rss combination of axial and rotating convection, the rating anchor (prop's: I_MAX at "
     "the launch inflow = 110 C at 25 C), winding node 120 J/K, uniform-rod blade inertia",
     "the package's motor thermal model (A-46); R_int is derived from the anchor, not assumed (R-INSTALL-6)."),
    ("CP_CELL 1,000 J/kg K, T_CELL_MAX 60 C, foam 0.035 W/m K, heater film 0.30 kg/m^2, emissivity 0.90",
     "the pack thermal interface; the cell's limits are unpublished (R-PD-CELL). The foam THICKNESS (A-13) and the pack "
     "conductance UA_PACK (A-52) are env's, CITED as snapshots because env imports this module."),
    ("HOLDER_T 4 mm, nickel gauges 0.15-0.30 mm, copper bridge 0.2-5 mm, INTERCONNECT_FRAC 0.25, leads 0.15 m, connector "
     "0.5 mOhm / 90 A, ESC class 80 A, ESC input 1,500 uF, BMS 120 g + 40 g, potting 150 g, fuse 1.33 x the climb current",
     "the module's construction; the resistance rule is a decision and is written as one."),
    ("rails 15 x 15 x 1.5, straps 30 g, latches 20 g, 500 launches x 3 scatter, swap step times and the 180 s requirement",
     "the retention hardware and the swap; the keel and frames are lam's (rev 3), the swap is timed on the bench (R-INSTALL-8)."),
    ("DT_WIRE_MAX 40 K, V_DROP_FRAC 1.0%, ROUTING_FACTOR 1.25, SERVICE_LOOP 0.10 m, silicone wall 0.5 mm + 8% d, AWG 2-14 bus candidates, "
     "avionics feed connector 10 g",
     "the bus rules; both are decisions and the report says which one governs."),
]


def main():
    pusher_report()
    cooling_report()
    pack_report()
    bus_report()
    exports_report()
    requirements_report()
    convergence_report()
    upstream_report()
    selfcheck()
    print()
    print("=" * 84)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 84)
    for a, why in ASSUMPTIONS:
        print(_wrap(a, indent="  * ", hang="    "))
        print(_wrap(why, indent="      ", hang="      "))


if __name__ == "__main__":
    main()
