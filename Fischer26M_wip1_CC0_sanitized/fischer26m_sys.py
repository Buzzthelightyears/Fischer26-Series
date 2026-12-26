#!/usr/bin/env python3
"""
Fischer 26-M — SYSTEMS, ELECTRICAL, DATALINK AND FMECA LAYER
============================================================

The third layer above the preliminary design (`fischer26m_pd.py`) and the
structures/dynamics layer (`fischer26m_sd.py`): the electrical load that the
aircraft actually draws, the bus and battery that carry it, the radio links that
make it useful at range, the autopilot's derived duty, and a failure-mode
analysis rolled into a mission-reliability estimate.

WHY IT EXISTS
-------------
Layer 1 carries ONE line about electrical power — `ENG_ELEC_W = 250.0` — and a
three-item load list totalling 161 W that was written before anything was sized.
Layer 2 then specified servos it never sized, four store release units it never
powered, and a REEFED parachute whose reefing cutters are pyrotechnic devices
with a firing current nobody had budgeted. Every one of those is an electrical
load, and none of them was in the 161 W. This file closes that gap: it builds
the load from the equipment up, per flight phase, against a generator whose
output is itself derived from the engine's operating point rather than assumed
constant.

WHAT THIS IS
------------
A systems-level sizing and safety analysis at PDR-to-CDR fidelity. Loads,
battery energy, wire gauges, harness mass, two RF link budgets closed against
the radio horizon, control-loop bandwidth derived from the airframe's own modes,
a tabulated FMECA and a fault tree.

The one structural number this file depends on — the first wing bending
frequency that sets the aeroservoelastic finding in section 5 — is no longer
this module's. `flutter` builds a tapered coupled bending/torsion FE beam of the
same wing and owns wing modal frequencies for the package; section 5 imports its
first bending mode, prints this module's own uniform-beam estimate beside it to
show the size and sign of the error, and re-states the notch and bandwidth
requirements against the FE number.

WHAT THIS IS NOT
----------------
Not a wiring diagram, not a schematic set, not an ICD, not a software safety
case. No part numbers are selected: equipment is represented by published CLASS
figures (a "25 kg.cm digital servo", a "2 W L-band C2 radio"), each marked with
its basis. No EMC/EMI analysis, no lightning or HIRF, no bonding and grounding
scheme, and no software DAL allocation — all four are required before flight and
none is here.

METHOD AND SOURCES
------------------
* Link budgets: classical Friis with ITU-R P.676 gaseous absorption and
  ITU-R P.838/P.530 rain specific attenuation; 4/3-earth radio horizon.
* Noise: kTB with a stated receiver noise figure; required Eb/N0 from published
  coded-modulation thresholds (Proakis / DVB-S2 quasi-error-free points).
* Hinge moments: DATCOM/Roskam plain-flap form H = Ch q S_f c_f. The Ch
  derivatives are the ASSUMED middles of the handbook band and are named as such.
* Dynamic modes: classical short-period and dutch-roll approximations. Inertias
  are computed here from layer 1's mass items because no layer publishes them.
  These are THIS MODULE'S ESTIMATES, pending a dedicated dynamics module.
* Failure rates: order-of-magnitude figures in the MIL-HDBK-217F / NPRD tradition
  plus published small-UAS field-loss statistics. They are estimates with a named
  basis, not a demonstrated reliability.
* Severity classification: MIL-STD-882E (Catastrophic / Critical / Marginal /
  Negligible). Airworthiness basis is layer 2's STANAG 4703 / AEP-83, and its
  factor names are imported rather than restated.

Anything assumed rather than derived or cited is marked ASSUMED in the output
and listed at the end.
"""
import math
import fischer26m_pd as pd
import fischer26m_sd as sd

G0 = pd.G0

# ───────────────────────────────────────── design state, imported not restated
MTOW = sd.MTOW
M_EMPTY = sd.M_EMPTY
S, B, MAC = sd.S, sd.B, sd.MAC
V_CRUISE, V_CMAX, V_D = sd.V_CRUISE, sd.V_CMAX, sd.V_D
CRUISE_ALT = pd.CRUISE_ALT
RHO_CR, T_CR, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
RHO_SL = pd.RHO_SL
CLMAX = sd.CLMAX
X_NP = sd.neutral_point()[0]
CG_FWD, CG_AFT = sd.CG_FWD, sd.CG_AFT

# Boltzmann constant and the speed of light — physical constants, not assumptions
K_BOLTZ = 1.380649e-23
C_LIGHT = 299_792_458.0

# Copper: resistivity at 20 C and at the 70 C a bay harness actually runs at
RHO_CU_20 = 1.724e-8          # ohm.m, IACS annealed copper
CU_ALPHA = 0.00393            # /K temperature coefficient
RHO_CU_MASS = 8960.0          # kg/m^3
HARNESS_T_C = 70.0            # C, ASSUMED bay temperature for the resistance calc
RHO_CU_HOT = RHO_CU_20 * (1 + CU_ALPHA * (HARNESS_T_C - 20.0))


# ═══════════════════════════════════════ 0. MISSION PROFILE — phases and times
# Layer 1 computes the climb time, the fuel split and the Breguet radius INSIDE a
# print-only report and returns none of them. Rather than copy its printed
# numbers (the one defect this package exists to eliminate), the same computation
# is repeated here from layer 1's own functions and constants. selfcheck()
# asserts that the fuel split still balances the tank layer 1 defines.
PROP_ETA = 0.72               # layer 1's ASSUMED cruise propeller efficiency
LOITER_POWER_KW = 1.30        # layer 1's loiter power, used for its fuel figure
LOITER_HOURS = 0.5            # layer 1's 30 min over target
FUEL_START = 0.10             # kg, layer 1's start/taxi/launch allowance
FUEL_RESERVE_FRAC = 0.15      # layer 1's reserve fraction
LAUNCH_PHASE_S = 60.0         # s, ASSUMED — catapult stroke plus the first minute
DESCENT_RATE = 5.0            # m/s, ASSUMED powered descent rate before recovery


def climb_time():
    """Layer 1's excess-power climb integration, re-executed from pd functions."""
    t = 0.0
    for h0, h1 in ((0, 1000), (1000, 2000), (2000, 3000)):
        rho, _, mu = pd.isa((h0 + h1) / 2)
        Pa = pd.power_available((h0 + h1) / 2) * PROP_ETA
        V = math.sqrt(2 * MTOW * G0 / (rho * S * 0.9))
        cd0, k, _, _ = pd.drag_polar(V, rho, mu, stores=True)
        q = 0.5 * rho * V * V
        CL = MTOW * G0 / (q * S)
        Pr = q * S * (cd0 + k * CL * CL) * V
        t += (h1 - h0) / ((Pa - Pr) / (MTOW * G0))
    return t


def mission_profile():
    t_climb = climb_time()
    f_climb = pd.power_available(1500) / 1000 * (t_climb / 3600) * pd.ENG_BSFC_PARTIAL
    f_loiter = LOITER_POWER_KW * LOITER_HOURS * pd.ENG_BSFC_PARTIAL
    f_reserve = FUEL_RESERVE_FRAC * pd.FUEL_MASS
    f_cruise = pd.FUEL_MASS - FUEL_START - f_climb - f_loiter - f_reserve
    cd0, k, _, _ = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)
    q = 0.5 * RHO_CR * V_CRUISE ** 2
    CL = MTOW * G0 / (q * S)
    LD = CL / (cd0 + k * CL * CL)
    c = pd.ENG_BSFC_PARTIAL / (1000 * 3600)          # kg per W.s
    R = (PROP_ETA / (c * G0)) * LD * math.log(MTOW / (MTOW - f_cruise))
    radius = R / 2.0
    t_cruise = R / V_CRUISE                            # s, out and back
    t_descent = CRUISE_ALT / DESCENT_RATE
    phases = [
        ("launch",   LAUNCH_PHASE_S),
        ("climb",    t_climb),
        ("cruise",   t_cruise),
        ("terminal", LOITER_HOURS * 3600.0),
        ("recovery", t_descent),
    ]
    t_total = sum(t for _, t in phases)
    return dict(t_climb=t_climb, f_climb=f_climb, f_loiter=f_loiter,
                f_reserve=f_reserve, f_cruise=f_cruise, LD=LD, CL=CL,
                range_km=R / 1000, radius_km=radius / 1000, t_cruise=t_cruise,
                t_descent=t_descent, phases=phases, t_total=t_total,
                t_total_h=t_total / 3600.0)


MISSION = mission_profile()
PHASE_NAMES = [n for n, _ in MISSION["phases"]]
PHASE_SECONDS = dict(MISSION["phases"])

# ═════════════════════════════════ 0b. MASS DISTRIBUTION AND INERTIAS
# No layer publishes moments of inertia, and both the servo rate requirement
# (section 1) and the control-loop bandwidth (section 4) need them. They are
# computed here from layer 1's mass items and layer 2's chord distribution.
# Layer 1 gives x-arms only, so the vertical spread is an ASSUMED rms offset.
Z_RMS = 0.10              # m, ASSUMED rms vertical offset of the mass items
STORE_Y = pd.STORE_W / 2 + pd.KEEL_W / 2       # m, lateral offset of a store pair


def _cg_x(fuel, stores):
    m = mom = 0.0
    for n_, mi, a, _ in pd.MASS_ITEMS:
        if n_.startswith("fuel ("):
            continue
        m += mi
        mom += mi * a
    m += fuel
    mom += fuel * 0.80
    for a in pd.STORE_ARMS if stores else []:
        m += pd.STORE_MASS
        mom += pd.STORE_MASS * a
    return m, mom / m


def inertias(fuel=pd.FUEL_MASS, stores=True):
    """Ixx, Iyy, Izz about the CG, kg.m^2, from layer 1 mass items."""
    m_tot, x_cg = _cg_x(fuel, stores)
    jx2 = jy2 = 0.0
    half = B / 2
    nst = sd.NSTATION
    dy = half / (nst - 1)
    ys = [half * i / (nst - 1) for i in range(nst)]
    area = sum(sd.chord_planform(y) * dy for y in ys)
    for n_, mi, a, _ in pd.MASS_ITEMS:
        if n_.startswith("fuel ("):
            continue
        jx2 += mi * (a - x_cg) ** 2
        if n_.startswith("wing"):
            # distributed as chord over both semi-spans
            jy2 += 2 * sum((mi / 2) * sd.chord_planform(y) / area * dy * y * y
                           for y in ys)
        elif n_.startswith("tail"):
            b_ht = math.sqrt(pd.S_HT * pd.AR_HT)
            jy2 += mi * (b_ht ** 2) / 12.0       # uniform bar of HT span
        else:
            jy2 += 0.0                            # centreline items
    jx2 += fuel * (0.80 - x_cg) ** 2
    if stores:
        for i, a in enumerate(pd.STORE_ARMS):
            jx2 += pd.STORE_MASS * (a - x_cg) ** 2
            jy2 += pd.STORE_MASS * STORE_Y ** 2
    jz2 = m_tot * Z_RMS ** 2                      # ASSUMED vertical spread
    return dict(Ixx=jy2 + jz2, Iyy=jx2 + jz2, Izz=jx2 + jy2,
                m=m_tot, x_cg=x_cg, jx2=jx2, jy2=jy2, jz2=jz2)


INERTIA = inertias()

# ═══════════════════════ 1. CONTROL SURFACES, HINGE MOMENTS AND SERVO SIZING
# Layer 2 specifies elevator, aileron and rudder deflections and checks the
# authority they give, but never asks what it costs to hold them. That is the
# first electrical load in the aircraft and it is the one that scales with q.
#
# Hinge moment, plain unsealed flap (Roskam Part VI ch. 10 / USAF DATCOM 6.1.6):
#     H = -(Ch_alpha * alpha + Ch_delta * delta) * q * S_f * c_f
# The two derivatives below are the ASSUMED middles of the handbook band for a
# 25-35% chord plain flap without aerodynamic balance. A sealed, horn-balanced or
# Frise surface would halve Ch_delta and the servo class with it; that is a real
# design lever and it is called out in the report rather than quietly taken.
CH_ALPHA = -0.25          # /rad, ASSUMED (band -0.15 to -0.40)
CH_DELTA = -0.45          # /rad, ASSUMED (band -0.35 to -0.65)
DELTA_AIL_MAX = math.radians(20.0)     # layer 2's roll case
DELTA_ELEV_MAX = math.radians(15.0)    # layer 2's trim gate
DELTA_RUD_MAX = math.radians(20.0)     # ASSUMED — layer 2 does not size the rudder
SERVO_TORQUE_MARGIN = 2.0  # ASSUMED practice: stall torque >= 2x max hinge moment
SERVO_SPEED_S60 = 0.10     # s per 60 deg, no load, class figure for HV digital servos
SERVO_LOAD_SPEED_FRAC = 0.60   # ASSUMED derate of no-load speed at working torque

# Bus voltages. A 28 V primary is chosen because harness mass goes as 1/V^2 for a
# fixed voltage-drop budget (section 3 computes it), and 28 V is the one standard
# that small aircraft alternators and regulators already serve. V_SERVO is
# declared HERE, above the servo table, because the published stall torques below
# are quoted AT the servo bus voltage: the servo bus and the voltage its catalogue
# figures are tabulated at are the same quantity, and writing 7.4 once in each of
# five rows made them five independent numbers that could drift apart.
V_PRIMARY, V_ESSENTIAL, V_SERVO = 28.0, 12.0, 7.4
DCDC_ETA = 0.90           # ASSUMED conversion efficiency, 28 V primary to 12 V / V_SERVO

# Published class figures for high-voltage metal-gear digital servos.
# (name, stall torque N.m at V_SERVO, bus V, stall current A, idle current A, kg)
SERVO_CLASSES = [
    ("12 kg.cm HV", 12 * 0.0980665, V_SERVO, 1.8, 0.06, 0.045),
    ("25 kg.cm HV", 25 * 0.0980665, V_SERVO, 3.0, 0.08, 0.060),
    ("45 kg.cm HV", 45 * 0.0980665, V_SERVO, 5.5, 0.10, 0.090),
    ("80 kg.cm HV", 80 * 0.0980665, V_SERVO, 8.0, 0.12, 0.165),
]


def control_surfaces():
    """Areas and mean chords of every moving surface, from layer 1 geometry."""
    half = B / 2
    y1, y2 = (1 - pd.FRAC_AILERON_B) * half, half
    n = 101
    dy = (y2 - y1) / (n - 1)
    ys = [y1 + i * dy for i in range(n)]
    c_mean_ail = sum(sd.chord_planform(y) for y in ys) / n
    s_ail = pd.FRAC_AILERON_C * c_mean_ail * (y2 - y1)      # ONE aileron
    c_ail = pd.FRAC_AILERON_C * c_mean_ail
    c_ht = math.sqrt(pd.S_HT / pd.AR_HT)
    c_vt = math.sqrt(pd.S_VT / pd.AR_VT)
    # Servo count is a FMECA decision, not a convenience: a jammed or runaway
    # elevator is Catastrophic (section 5), so the elevator is split into two
    # halves on independent channels, each carrying half the hinge moment. The
    # ailerons are already two independent surfaces. The rudder is single-channel
    # because a rudder hardover on this aircraft is Critical, not Catastrophic —
    # the wing has enough roll authority to hold heading against a jammed fin.
    return [
        dict(name="aileron", count=2, sps=1, S=s_ail, c=c_ail,
             dmax=DELTA_AIL_MAX, axis="roll"),
        dict(name="elevator", count=1, sps=2, S=pd.FRAC_ELEVATOR_C * pd.S_HT,
             c=pd.FRAC_ELEVATOR_C * c_ht, dmax=DELTA_ELEV_MAX, axis="pitch"),
        dict(name="rudder", count=1, sps=1, S=pd.FRAC_RUDDER_C * pd.S_VT,
             c=pd.FRAC_RUDDER_C * c_vt, dmax=DELTA_RUD_MAX, axis="yaw"),
    ]


SURFACES = control_surfaces()


def hinge_moment(surf, V, rho=RHO_SL, delta=None, alpha=None):
    """Hinge moment magnitude, N.m, for one surface at speed V."""
    q = 0.5 * rho * V * V
    d = surf["dmax"] if delta is None else delta
    if alpha is None:
        a_w = sd.wing_lift_slope()
        alpha = (MTOW * G0 / (q * S)) / a_w        # 1 g angle of attack at V
        if surf["axis"] != "roll":
            alpha *= 0.5     # tail sees downwash-reduced incidence, ASSUMED 0.5
    return abs((CH_ALPHA * alpha + CH_DELTA * d) * q * surf["S"] * surf["c"])


def roll_time_constant(V=V_CRUISE):
    a_w = sd.wing_lift_slope()
    cl_p = -(a_w) / 12 * (1 + 3 * pd.TAPER) / (1 + pd.TAPER)
    q = 0.5 * RHO_CR * V * V
    return -2 * V * INERTIA["Ixx"] / (q * S * B * B * cl_p), cl_p




# Actuator bandwidth requirement. It does NOT come from the full-travel slew time
# — that produces an unmeetable number on an aircraft this small — but from the
# standard rule that the actuator must be about 5x faster than the fastest loop
# closed around it. The fastest airframe mode here is the ROLL mode, and its
# frequency is computed above from this module's own inertia estimate.
ACT_BW_FACTOR = 5.0        # actuator bandwidth / closed-loop bandwidth, standard practice
SMALL_SIGNAL_AMP = 2.0     # deg, amplitude at which the bandwidth is quoted


def servo_select():
    """Pick the smallest published class that carries the design hinge moment."""
    tau_roll, cl_p = roll_time_constant()
    f_roll = 1.0 / (2 * math.pi * tau_roll)                  # Hz
    f_act_req = ACT_BW_FACTOR * f_roll                       # Hz
    rate_max = 60.0 / SERVO_SPEED_S60 * SERVO_LOAD_SPEED_FRAC   # deg/s under load
    out = []
    for su in SURFACES:
        H_surface = hinge_moment(su, V_D)      # per surface, design dive, full throw
        T_req = SERVO_TORQUE_MARGIN * H_surface / su["sps"]
        pick = None
        for cls in SERVO_CLASSES:
            if cls[1] >= T_req:
                pick = cls
                break
        n_servo = su["count"] * su["sps"]
        # amplitude the chosen actuator can sustain AT the required bandwidth
        amp_at_bw = rate_max / (2 * math.pi * f_act_req)
        f_at_amp = rate_max / (2 * math.pi * SMALL_SIGNAL_AMP)
        out.append(dict(surf=su, H=H_surface, T_req=T_req, cls=pick, n=n_servo,
                        amp_at_bw=amp_at_bw, f_at_amp=f_at_amp,
                        hinge_ult=sd.SF_HINGE * H_surface))
    return out, tau_roll, f_roll, f_act_req, rate_max, cl_p


SERVOS, TAU_ROLL, F_ROLL, F_ACT_REQ, SERVO_RATE_MAX, CL_P = servo_select()
N_SERVO_TOTAL = sum(r["n"] for r in SERVOS) + 1       # + throttle actuator
THROTTLE_SERVO = SERVO_CLASSES[0]                     # smallest class, light load


def surfaces_report():
    print("=" * 88)
    print("1. CONTROL SURFACES, HINGE MOMENTS AND ACTUATORS")
    print("=" * 88)
    print("  Layer 2 commands these deflections and checks the authority they give.")
    print("  Nothing has ever asked what it costs to hold them. Hinge moments are")
    print(f"  sized at Vd = {V_D:.1f} m/s (layer 2, UL2.1) at sea level, full throw.")
    print(f"  Ch_alpha {CH_ALPHA:+.2f} /rad, Ch_delta {CH_DELTA:+.2f} /rad — ASSUMED"
          f" handbook middles,")
    print("  plain unsealed flap, no aerodynamic balance (Roskam VI / DATCOM 6.1.6).")
    print(f"\n  {'surface':<10}{'n':>3}{'S_f m^2':>9}{'c_f m':>8}{'dmax':>7}"
          f"{'H N.m':>8}{'T/servo':>9}  {'class selected':<14}{'stall A':>8}")
    for r in SERVOS:
        su, cls = r["surf"], r["cls"]
        print(f"  {su['name']:<10}{r['n']:>3}{su['S']:9.4f}{su['c']:8.4f}"
              f"{math.degrees(su['dmax']):6.0f}d{r['H']:8.2f}{r['T_req']:9.2f}"
              f"  {cls[0]:<14}{cls[3]:8.1f}")
    print(f"  {'throttle':<10}{1:>3}{'-':>9}{'-':>8}{'-':>7}{'-':>8}{'-':>9}"
          f"  {THROTTLE_SERVO[0]:<14}{THROTTLE_SERVO[3]:8.1f}")
    print(f"\n  THE RUDDER IS THE BIGGEST ACTUATOR ON THE AIRCRAFT, and that is a")
    print(f"  consequence of layer 1's fin, not of the rudder's job. AR_VT ="
          f" {pd.AR_VT:.1f} makes")
    c_vt = math.sqrt(pd.S_VT / pd.AR_VT)
    print(f"  the fin chord {c_vt:.3f} m, so a {pd.FRAC_RUDDER_C:.0%}-chord rudder has a"
          f" {pd.FRAC_RUDDER_C*c_vt:.3f} m mean chord —")
    print(f"  larger than the aileron's {SURFACES[0]['c']:.3f} m — and hinge moment goes"
          f" as S_f * c_f.")
    print(f"  Layer 2 explicitly does not size the rudder (no crosswind landing, no")
    print(f"  engine-out yaw), so the {math.degrees(DELTA_RUD_MAX):.0f} deg throw here is"
          f" ASSUMED. If spin recovery does not")
    _r_small = dict(SURFACES[2])
    _r_small["S"] = pd.FRAC_RUDDER_C * 0.7 * pd.S_VT
    _r_small["c"] = pd.FRAC_RUDDER_C * 0.7 * c_vt
    _t_small = SERVO_TORQUE_MARGIN * hinge_moment(_r_small, V_D)
    _cls_small = next(c for c in SERVO_CLASSES if c[1] >= _t_small)
    print(f"  need it, a {pd.FRAC_RUDDER_C*0.7:.0%}-chord rudder needs"
          f" {_t_small:.2f} N.m -> the {_cls_small[0]} class,")
    print(f"  {SERVOS[2]['cls'][3]-_cls_small[3]:.1f} A less stall current and"
          f" {(SERVOS[2]['cls'][5]-_cls_small[5])*1000:.0f} g less actuator.")

    print(f"\n  AERODYNAMIC BALANCE IS THE LEVER NOBODY HAS PULLED")
    for frac, tag in ((1.0, "unbalanced (assumed here)"), (0.5, "sealed + 20% horn balance")):
        tot = sum(SERVO_TORQUE_MARGIN * hinge_moment(r["surf"], V_D) * frac
                  / r["surf"]["sps"] for r in SERVOS)
        print(f"    Ch_delta x {frac:.1f}  ({tag:<26}) sum of servo torques"
              f" {tot:6.2f} N.m")
    print("    Halving Ch_delta halves every actuator, its mass and its stall current.")
    print("    That is a hinge-line detail with a direct effect on the power system.")

    print(f"\n  ACTUATOR BANDWIDTH — derived from the airframe, not assumed")
    print(f"    roll damping Cl_p {CL_P:+.3f} /rad, Ixx {INERTIA['Ixx']:.2f} kg.m^2"
          f" (THIS MODULE'S ESTIMATE)")
    print(f"    roll mode time constant  {TAU_ROLL*1000:6.1f} ms  ->"
          f" {F_ROLL:5.2f} Hz")
    print(f"    actuator bandwidth needed {F_ACT_REQ:5.1f} Hz"
          f"  (x{ACT_BW_FACTOR:.0f} the fastest closed loop)")
    print(f"    class slew rate under load {SERVO_RATE_MAX:5.0f} deg/s"
          f"  -> +-{SERVOS[0]['amp_at_bw']:.2f} deg at {F_ACT_REQ:.1f} Hz,"
          f" or {SERVOS[0]['f_at_amp']:.1f} Hz at +-{SMALL_SIGNAL_AMP:.0f} deg")
    ok = SERVOS[0]["amp_at_bw"] >= 1.0
    print(f"    {'ADEQUATE for stabilisation, MARGINAL for large-amplitude commands'if ok else 'INADEQUATE'}:")
    print(f"    the servo can only move +-{SERVOS[0]['amp_at_bw']:.1f} deg at the"
          f" bandwidth the roll mode demands.")
    print(f"    Gust rejection and rate damping live inside that; a commanded roll")
    print(f"    reversal does not, and the roll loop must be rate-limited accordingly.")

    print(f"\n  STANAG 4703 UL2.3 SPECIAL FACTOR ON HINGES = {sd.SF_HINGE}"
          f" (imported from layer 2)")
    print(f"    That factor lands on the HORN, HINGE AND BACKUP STRUCTURE, not on the")
    print(f"    actuator's stall torque. Design loads:")
    for r in SERVOS:
        print(f"      {r['surf']['name']:<10} limit {r['H']:5.2f} N.m"
              f"  ->  hinge/horn ultimate {r['hinge_ult']:6.2f} N.m")
    print(f"\n    Note the consequence: a jam should destroy the gear train before it")
    print(f"    breaks the horn, so the servo must be the weaker element.")
    for r in SERVOS:
        cap = r["cls"][1] * r["surf"]["sps"]
        print(f"      {r['surf']['name']:<10} servo stall {cap:5.2f} N.m vs hinge"
              f" ultimate {r['hinge_ult']:6.2f} N.m"
              f"  {'servo is the fuse' if cap < r['hinge_ult'] else 'STRUCTURE FIRST — WRONG'}")
    print(f"    That is the right failure order and it is worth keeping deliberately:")
    print(f"    re-check it whenever a larger servo is substituted.")


# ═══════════════════════════════ 2. ELECTRICAL LOAD ANALYSIS, PER FLIGHT PHASE
# The radios are defined ONCE, here, and section 4 closes their link budgets with
# these same numbers. Transmit power appears in the load table as RF power over
# power-added efficiency plus the modem's own draw.
RADIOS = [
    dict(tag="C2", band="L-band", f=1.35e9, p_tx=2.0, pae=0.28, modem_w=4.5,
         rb=64e3, nf_db=3.0, g_air=2.0, g_gnd=15.0, bw_hz=200e3,
         ebn0_req=4.5, coding="conv r=1/2 K=7, GMSK",
         why="lowest FSPL of any band with a legal allocation and an antenna small "
             "enough for the mast; diffracts and tolerates airframe blockage"),
    dict(tag="video/payload", band="C-band", f=5.80e9, p_tx=5.0, pae=0.18,
         modem_w=8.0, rb=4.0e6, nf_db=4.0, g_air=6.0, g_gnd=24.0, bw_hz=6.0e6,
         ebn0_req=2.5, coding="QPSK, LDPC r=1/2 (DVB-S2 QEF point)",
         why="the only band with contiguous bandwidth for a 4 Mbit/s stream and a "
             "ground dish small enough to be man-portable"),
]
for _r in RADIOS:
    _r["dc_w"] = _r["p_tx"] / _r["pae"] + _r["modem_w"]


# ── IDENTIFICATION BEACON — SWEUKR IFF, option C ──────────────────────────────
# Handover 2026-10-06, item 4.1: every FSG-A aircraft carries a beacon, and the
# 26-M was not carrying one. The hardware is the SWEUKR package's default build
# (ENGINEERING.md section 6.3, iff_config.h): an ESP32-C3 running ESP-NOW on
# 2.4 GHz, plus TWO UART LoRa modules (E22-xxxT30x class), one at 433 MHz and one
# at 868/915 MHz, all keyed together every heartbeat. Cited figures carry their
# source; every figure that is NOT in the SWEUKR package is marked ASSUMED, and
# the mass of every part is ASSUMED because the package states none.
BCN_FRAME_BYTES = 30        # SWEUKR ENGINEERING.md s6.2: the 30-byte transport frame
BCN_PERIOD_S = 2.0          # SWEUKR iff_config.h IFF_LORA_PERIOD_MS = 2000, jittered 75-125%
BCN_SF, BCN_BW_HZ = 9, 125.0e3   # SWEUKR s6.3: SF9-SF10 @ 125 kHz recommended; SF9 taken
BCN_CR, BCN_PREAMBLE = 1, 8      # CR 4/5, 8-symbol preamble: rf_math.py's own assumptions
BCN_N_LORA = 2              # SWEUKR option C: 433 MHz + 868/915 MHz
BCN_V_RAIL = 5.0            # V, E22 supply for full power (vendor, SWEUKR s6.2)
BCN_I_TX_A = 0.62           # A, E22 TX current at 30 dBm, UPPER end of 460-620 mA (vendor)
BCN_I_RX_A = 0.020          # A, ASSUMED E22 listen current; not in the SWEUKR package
BCN_P_MCU_W = 0.35          # W, ASSUMED ESP32-C3 with radio hopping and MSP polling
BCN_N_LORA_TX_SIMULTANEOUS = BCN_N_LORA   # firmware keys every module together (s4 Power)


def lora_airtime_s(sf, bw_hz, payload_bytes, cr=1, preamble=8, crc=True):
    """LoRa time on air, Semtech SX126x datasheet formula (explicit header)."""
    tsym = (2 ** sf) / bw_hz
    de = 1 if tsym > 0.016 else 0
    ih = 0
    num = 8 * payload_bytes - 4 * sf + 28 + (16 if crc else 0) - 20 * ih
    n_pay = 8 + max(math.ceil(num / (4 * (sf - 2 * de))) * (cr + 4), 0)
    return (preamble + 4.25 + n_pay) * tsym


BCN_AIRTIME_S = lora_airtime_s(BCN_SF, BCN_BW_HZ, BCN_FRAME_BYTES, BCN_CR, BCN_PREAMBLE)
BCN_DUTY = BCN_AIRTIME_S / BCN_PERIOD_S
BCN_P_LORA_AVG_W = BCN_V_RAIL * (BCN_I_TX_A * BCN_DUTY + BCN_I_RX_A * (1.0 - BCN_DUTY))
BCN_P_AVG_W = BCN_P_MCU_W + BCN_N_LORA * BCN_P_LORA_AVG_W
BCN_P_PEAK_W = BCN_P_MCU_W + BCN_N_LORA_TX_SIMULTANEOUS * BCN_V_RAIL * BCN_I_TX_A

# Mass of every part is ASSUMED (the SWEUKR package states no mass). Class
# figures for the named parts; REPLACE with weighed values from the first unit.
BCN_MASS_BOARD = 0.003      # kg, ASSUMED ESP32-C3 SuperMini-class board
BCN_MASS_E22 = 0.010        # kg, ASSUMED one E22-xxxT30x module with shield + u.FL pigtail
BCN_MASS_ANT_433 = 0.015    # kg, ASSUMED 433 MHz helical antenna with its connector
BCN_MASS_ANT_868 = 0.010    # kg, ASSUMED 868/915 MHz rubber-duck whip with its connector
BCN_MASS_INSTALL = 0.008    # kg, ASSUMED harness, strain relief, epoxy, standoffs
# Stations. SWEUKR s4 'Antenna placement' wants the two external antennas at
# opposite ends of the airframe. The 26-M is a TRACTOR: the propeller sits at
# x = 0.12 m, so the 'nose' antenna cannot be on the nose. It is carried at the
# forward-fuselage RF mast station behind the engine, and the tail one at the
# empennage quarter-chord. BOTH ARE PLACEHOLDERS for `loft`/`install` (see idf).
BCN_X_STACK = pd.X_AVIONICS
BCN_X_ANT_FWD = pd.X_COMMS
BCN_X_ANT_TAIL = pd.X_TAIL_QC


def beacon_items():
    """The beacon as statement lines: (name, mass kg, arm m)."""
    return [
        ("ID beacon: C3 + 2 LoRa modules + wiring",
         BCN_MASS_BOARD + BCN_N_LORA * BCN_MASS_E22 + BCN_MASS_INSTALL, BCN_X_STACK),
        ("ID beacon antenna, 433 MHz (forward)", BCN_MASS_ANT_433, BCN_X_ANT_FWD),
        ("ID beacon antenna, 868/915 MHz (tail)", BCN_MASS_ANT_868, BCN_X_ANT_TAIL),
    ]


BEACON_MASS = sum(m for _, m, _ in beacon_items())


# Pitot/air-data probe heater, computed rather than looked up.
PROBE_D, PROBE_L = 0.006, 0.060       # m, a conventional small pitot mast
PROBE_DT = 10.0                       # K rise required to hold the tip above freezing
LWC = 0.5e-3                          # kg/m^3, ASSUMED continuous-max icing LWC (FAR-25 App C)
COLLECTION_EFF = 0.80                 # ASSUMED, small cylinder in a droplet stream
L_FUSION = 334e3                      # J/kg, latent heat of fusion of water
CP_WATER = 4186.0                     # J/kg.K
HEATER_DESIGN_FACTOR = 3.0            # ASSUMED margin on a first-order thermal balance


def probe_heater_w(V=V_CRUISE, h=CRUISE_ALT):
    rho, T, mu = pd.isa(h)
    k_air = 0.0241 * (T / 273.15) ** 0.8      # W/m.K, weak power law fit
    Re = rho * V * PROBE_D / mu
    Nu = 0.193 * Re ** 0.618 * 0.71 ** (1 / 3)     # Hilpert, cylinder in crossflow
    hc = Nu * k_air / PROBE_D
    A_conv = math.pi * PROBE_D * PROBE_L
    q_conv = hc * A_conv * PROBE_DT
    m_dot = LWC * V * (PROBE_D * PROBE_L) * COLLECTION_EFF
    q_ice = m_dot * (L_FUSION + CP_WATER * PROBE_DT)
    return dict(T=T, Re=Re, hc=hc, q_conv=q_conv, q_ice=q_ice,
                total=HEATER_DESIGN_FACTOR * (q_conv + q_ice))


PROBE = probe_heater_w()

# Flight condition and control activity in each phase. The deflection amplitudes
# and activity fractions are ASSUMED — no autopilot exists to measure them — but
# they are stated here rather than buried, and the load table is linear in them.
def phase_conditions():
    vs1 = sd.vn_diagram()["vs1"]
    rho_climb, _, _ = pd.isa(1500.0)
    rho_rec, _, _ = pd.isa(1000.0)
    v_climb = math.sqrt(2 * MTOW * G0 / (rho_climb * S * 0.9))
    return {
        "launch":   dict(rho=RHO_SL, V=1.2 * vs1, delta=15.0, act=0.80),
        "climb":    dict(rho=rho_climb, V=v_climb, delta=5.0, act=0.35),
        "cruise":   dict(rho=RHO_CR, V=V_CRUISE, delta=2.0, act=0.15),
        "terminal": dict(rho=RHO_CR, V=V_CRUISE, delta=8.0, act=0.50),
        "recovery": dict(rho=rho_rec, V=1.3 * vs1, delta=6.0, act=0.40),
    }


PHASE_COND = phase_conditions()


def servo_power(phase):
    """Average servo bus power in a phase, from hinge moment and duty."""
    c = PHASE_COND[phase]
    tot_w = 0.0
    for r in SERVOS:
        su, cls = r["surf"], r["cls"]
        T_hold = hinge_moment(su, c["V"], rho=c["rho"],
                              delta=math.radians(c["delta"])) / su["sps"]
        i_avg = cls[4] + (cls[3] - cls[4]) * min(1.0, T_hold / cls[1]) * (1 + c["act"])
        tot_w += r["n"] * i_avg * cls[2]
    # throttle actuator: small, slow, always trimming
    tot_w += THROTTLE_SERVO[4] * 3 * THROTTLE_SERVO[2]
    return tot_w


SERVO_W = {p: servo_power(p) for p in PHASE_NAMES}
SERVO_STALL_W = sum(r["n"] * r["cls"][3] * r["cls"][2] for r in SERVOS)

# Pyrotechnics. Reefing cutters (layer 2 §9 makes reefing mandatory) and the store
# release initiators are one-shot devices with a firing-current requirement.
SQUIB_NOFIRE_A = 1.0      # A, 1 A / 1 W no-fire — the classic MIL-DTL-23659 grade
SQUIB_ALLFIRE_A = 5.0     # A all-fire
SQUIB_FIRE_MS = 10.0      # ms firing pulse
N_REEF_CUTTERS = 2        # redundant pair on a single reefing line
RELEASE_PULL_W = 30.0     # W per release unit while the latch is driven, ASSUMED
RELEASE_PULL_S = 0.30     # s, ASSUMED latch travel time
EW_TX_W = 130.0           # W — layer 1's performance_report names a 133 W dorsal
                          # jammer surge; carried here as a duty-cycled load
EW_DUTY_TERMINAL = 0.50   # ASSUMED transmit duty over the target run

# Battery thermal: layer 1's engine is qualified to -30 C, so that is the cold soak
# the power system must also survive. Li-ion must not be discharged below 0 C.
T_COLD = pd.ENG_TMIN
T_CELL_MIN = 0.0
INS_T, INS_K, H_EXT = 0.010, 0.035, 25.0    # m, W/m.K, W/m^2.K — ASSUMED foam + bay air
PACK_DENSITY = 1800.0                        # kg/m^3, cells plus structure


def heater_w(pack_mass):
    if pack_mass <= 0:
        return 0.0
    a = (pack_mass / PACK_DENSITY) ** (1 / 3)
    A = 6 * a * a
    U = 1.0 / (INS_T / INS_K + 1.0 / H_EXT)
    return U * A * (T_CELL_MIN - T_COLD)


def _p(**kw):
    """Per-phase watts; unnamed phases are zero."""
    return {ph: float(kw.get(ph, 0.0)) for ph in PHASE_NAMES}


def _all(w):
    return {ph: float(w) for ph in PHASE_NAMES}


def equipment(pack_mass=0.6):
    h_batt = heater_w(pack_mass)
    c2, vid = RADIOS[0], RADIOS[1]
    return [
        # (name, group, essential, per-phase continuous W, peak W, peak s, basis)
        ("FCC / autopilot (dual)", "avionics", True, _all(6.0), 8.0, 0.0,
         "class figure, dual-redundant Cube/Pixhawk-grade FCC with dual power rails"),
        ("IMU / AHRS, tactical", "avionics", True, _all(4.0), 4.0, 0.0,
         "class figure, 1 deg/h-class MEMS IMU — grade set by the GNSS-denied case, sec 5"),
        ("GNSS + CRPA anti-jam", "avionics", True, _all(4.5), 4.5, 0.0,
         "2.0 W multi-band receiver + 2.5 W 4-element CRPA electronics, class figures"),
        ("air-data probe heater", "avionics", True,
         _p(climb=PROBE["total"], cruise=PROBE["total"], terminal=PROBE["total"],
            recovery=PROBE["total"]), PROBE["total"], 0.0,
         f"COMPUTED: Hilpert convection + {LWC*1000:.1f} g/m^3 icing catch, x{HEATER_DESIGN_FACTOR:.0f} design factor"),
        ("magnetometer + misc sensors", "avionics", True, _all(1.0), 1.0, 0.0,
         "ASSUMED aggregate of mag, AoA vane, temperature and current sensing"),
        ("mission computer / encoder", "avionics", False,
         _p(cruise=15.0, terminal=15.0), 18.0, 0.0,
         "class figure, embedded SoC running H.265 encode + payload autonomy"),
        ("servos (%d) incl. throttle" % N_SERVO_TOTAL, "actuation", True,
         {ph: SERVO_W[ph] for ph in PHASE_NAMES}, SERVO_STALL_W, 0.5,
         "COMPUTED from section 1 hinge moments and the class current model"),
        ("store release units (4)", "actuation", False,
         _p(launch=1.2, climb=1.2, cruise=1.2, terminal=1.2),
         RELEASE_PULL_W, RELEASE_PULL_S,
         f"ASSUMED 0.3 W each for latch-position and continuity monitoring; "
         f"{RELEASE_PULL_W:.0f} W for {RELEASE_PULL_S:.1f} s while the latch is driven"),
        ("arming / safe-arm circuit", "actuation", False,
         _p(launch=0.5, climb=0.5, cruise=0.5, terminal=2.0), 2.0, 0.0,
         "ASSUMED — dual-channel safe/arm with continuity monitoring, armed only in terminal"),
        ("reefing cutters (%d)" % N_REEF_CUTTERS, "recovery", True,
         _p(recovery=N_REEF_CUTTERS * SQUIB_NOFIRE_A * 0.0),
         N_REEF_CUTTERS * SQUIB_ALLFIRE_A * V_ESSENTIAL, SQUIB_FIRE_MS / 1000,
         f"MIL-DTL-23659-grade initiator: {SQUIB_NOFIRE_A:.0f} A no-fire, "
         f"{SQUIB_ALLFIRE_A:.0f} A all-fire for {SQUIB_FIRE_MS:.0f} ms — mandatory because layer 2 sec 9 reefs the canopy"),
        ("parachute mortar initiator", "recovery", True, _p(),
         SQUIB_ALLFIRE_A * V_ESSENTIAL, SQUIB_FIRE_MS / 1000,
         "same initiator grade; fires once at deployment"),
        ("ECU + ignition + air-assist", "propulsion", True,
         _p(launch=40.0, climb=40.0, cruise=40.0, terminal=40.0, recovery=12.0),
         60.0, 0.0,
         "ASSUMED — FADEC 8 W, ignition 12 W, air-assisted DI compressor 20 W. "
         "The compressor is the dominant term and is specific to the chosen HFE"),
        ("fuel pump", "propulsion", True,
         _p(launch=6.0, climb=6.0, cruise=6.0, terminal=6.0, recovery=6.0), 9.0, 0.0,
         "class figure, small brushless lift pump against the head in layer 1's tank"),
        ("nav + anti-collision lights", "misc", False,
         _p(launch=5.0, climb=5.0, recovery=5.0), 12.0, 0.0,
         "class figure, LED position lights + one strobe; shed in cruise"),
        ("battery heater", "misc", True, _all(h_batt), h_batt, 0.0,
         f"COMPUTED for the {T_COLD:.0f} C cold soak layer 1's engine is qualified to, "
         f"{INS_T*1000:.0f} mm foam, cells held above {T_CELL_MIN:.0f} C"),
        ("C2 radio, %.2f GHz" % (c2["f"] / 1e9), "rf", True,
         _all(c2["dc_w"]), c2["dc_w"] * 1.3, 0.0,
         f"COMPUTED: {c2['p_tx']:.1f} W RF / PAE {c2['pae']:.2f} + {c2['modem_w']:.1f} W modem"),
        ("video downlink, %.2f GHz" % (vid["f"] / 1e9), "rf", False,
         _p(cruise=vid["dc_w"], terminal=vid["dc_w"]), vid["dc_w"] * 1.3, 0.0,
         f"COMPUTED: {vid['p_tx']:.1f} W RF / PAE {vid['pae']:.2f} + {vid['modem_w']:.1f} W modem"),
        ("ID beacon, ESP-NOW + %d x LoRa" % BCN_N_LORA, "rf", True,
         _all(BCN_P_AVG_W), BCN_P_PEAK_W, BCN_AIRTIME_S,
         f"SWEUKR option C: {BCN_DUTY:.1%} LoRa duty ({BCN_AIRTIME_S*1000:.0f} ms of "
         f"{BCN_PERIOD_S:.0f} s at SF{BCN_SF}/{BCN_BW_HZ/1e3:.0f} kHz); modules keyed together "
         f"at {BCN_I_TX_A*1000:.0f} mA each (vendor upper bound). Essential: the fleet-wide "
         f"identification requirement has no off state"),
        ("EO/IR gimbal payload", "rf", False, _p(cruise=25.0, terminal=25.0), 35.0, 0.0,
         "class figure, 2-axis micro-gimbal with EO + uncooled LWIR"),
        ("EW payload (dorsal jammer)", "rf", False,
         _p(terminal=EW_TX_W * EW_DUTY_TERMINAL), EW_TX_W, 0.0,
         "layer 1's performance_report names a 133 W dorsal jammer surge; carried "
         f"here at {EW_DUTY_TERMINAL:.0%} transmit duty over the target run"),
    ]


CONVERTED_GROUPS = ("avionics", "actuation", "recovery", "rf")   # fed via DC/DC
NATIVE_GROUPS = ("propulsion", "misc")                            # 28 V direct


def generator_capacity():
    """
    Alternator output per phase, DERIVED from the engine's operating point.

    Layer 1 carries ENG_ELEC_W = 250 W as a flat number. It is a manufacturer
    rating at rated speed. A permanent-magnet alternator's open-circuit voltage
    is proportional to shaft speed, so its deliverable power falls with rpm, and
    a propeller-matched two-stroke does not sit at rated speed in cruise: the
    propeller law P ~ n^3 fixes the speed from the power the aircraft needs.
    """
    out = {}
    for ph in PHASE_NAMES:
        c = PHASE_COND[ph]
        h = {"launch": 0.0, "climb": 1500.0, "cruise": CRUISE_ALT,
             "terminal": CRUISE_ALT, "recovery": 1000.0}[ph]
        rho, _, mu = pd.isa(h)
        Pa = pd.power_available(h)
        if ph in ("launch", "climb"):
            P_req = Pa                      # wide open throttle
        elif ph == "recovery":
            P_req = 0.25 * Pa               # ASSUMED descent throttle setting
        else:
            V = c["V"]
            cd0, k, _, _ = pd.drag_polar(V, rho, mu, stores=True)
            q = 0.5 * rho * V * V
            CL = MTOW * G0 / (q * S)
            P_req = q * S * (cd0 + k * CL * CL) * V / PROP_ETA
            if ph == "terminal":
                P_req = LOITER_POWER_KW * 1000.0
        n_frac = min(1.0, (P_req / Pa) ** (1 / 3))
        out[ph] = dict(P_req=P_req, P_avail=Pa, n_frac=n_frac,
                       rpm=pd.ENG_RPM * n_frac,
                       gen_w=pd.ENG_ELEC_W * n_frac)
    return out


GEN = generator_capacity()


def load_summary(pack_mass=0.6):
    items = equipment(pack_mass)
    per_phase = {}
    for ph in PHASE_NAMES:
        conv = sum(it[3][ph] for it in items if it[1] in CONVERTED_GROUPS)
        nat = sum(it[3][ph] for it in items if it[1] in NATIVE_GROUPS)
        loss = conv * (1.0 / DCDC_ETA - 1.0)
        per_phase[ph] = dict(converted=conv, native=nat, loss=loss,
                             total=conv + nat + loss,
                             gen=GEN[ph]["gen_w"],
                             margin=GEN[ph]["gen_w"] - (conv + nat + loss))
    ess = {}
    for ph in PHASE_NAMES:
        conv = sum(it[3][ph] for it in items if it[2] and it[1] in CONVERTED_GROUPS)
        nat = sum(it[3][ph] for it in items if it[2] and it[1] in NATIVE_GROUPS)
        ess[ph] = conv + nat + conv * (1.0 / DCDC_ETA - 1.0)
    return items, per_phase, ess


ITEMS, PHASE_LOAD, ESSENTIAL_LOAD = load_summary()


GEN_MARGIN_TARGET = 0.20      # ASSUMED design margin on generator rating
# The alternator chain efficiency was ASSUMED here first and has since been
# adopted upstream: layer 1 carries it as pd.ALT_ETA and charges P_ACCESSORY =
# ELEC_STEADY_W / ALT_ETA to the crankshaft in its Breguet. It is imported back
# rather than restated, so the two can never drift (LAYER3-SPEC rule 2).
ALT_ETA = pd.ALT_ETA          # ASSUMED alternator + rectifier + regulator chain eff.


def alternator_range_penalty():
    """Breguet radius once the electrical load is charged to the crankshaft."""
    p_elec = PHASE_LOAD["cruise"]["total"]
    p_shaft_elec = p_elec / ALT_ETA
    cd0, k, _, _ = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)
    q = 0.5 * RHO_CR * V_CRUISE ** 2
    CL = MTOW * G0 / (q * S)
    LD = CL / (cd0 + k * CL * CL)
    p_prop = q * S * (cd0 + k * CL * CL) * V_CRUISE / PROP_ETA
    frac = p_prop / (p_prop + p_shaft_elec)
    c = pd.ENG_BSFC_PARTIAL / (1000 * 3600)
    R = (PROP_ETA / (c * G0)) * LD * math.log(MTOW / (MTOW - MISSION["f_cruise"])) * frac
    return dict(p_elec=p_elec, p_shaft_elec=p_shaft_elec, p_prop=p_prop,
                p_total=p_prop + p_shaft_elec, frac=frac,
                range_km=R / 1000, radius_km=R / 2000)


RADIUS_KM_L1 = MISSION["radius_km"]
RADIUS_KM = alternator_range_penalty()["radius_km"]


def alternator_required():
    """Rated (at rated-speed) alternator output that would close every phase."""
    need = 0.0
    driver = None
    for ph in PHASE_NAMES:
        r = PHASE_LOAD[ph]["total"] / GEN[ph]["n_frac"]
        if r > need:
            need, driver = r, ph
    return need, need * (1 + GEN_MARGIN_TARGET), driver


ALT_REQ, ALT_REQ_MARGIN, ALT_DRIVER = alternator_required()


def load_report():
    print()
    print("=" * 88)
    print("2. ELECTRICAL LOAD — by equipment, by phase, against a DERIVED generator")
    print("=" * 88)
    print(f"  Bus architecture: {V_PRIMARY:.0f} V primary,"
          f" {V_ESSENTIAL:.0f} V essential, {V_SERVO:.1f} V servo."
          f"  DC/DC efficiency {DCDC_ETA:.0%} (ASSUMED).")
    print(f"  Groups {', '.join(NATIVE_GROUPS)} sit on the {V_PRIMARY:.0f} V bus directly;")
    print(f"  {', '.join(CONVERTED_GROUPS)} are fed through")
    print("  converters, and the conversion loss is charged to the load.")
    print(f"\n  {'equipment':<30}{'grp':<11}{'E':>2}"
          + "".join(f"{ph[:7]:>8}" for ph in PHASE_NAMES) + f"{'peak W':>8}")
    for grp in ("avionics", "actuation", "recovery", "propulsion", "misc", "rf"):
        for it in ITEMS:
            if it[1] != grp:
                continue
            name, group, ess, per, pk, pks, basis = it
            print(f"  {name[:29]:<30}{group:<11}{'*' if ess else ' ':>2}"
                  + "".join(f"{per[ph]:8.1f}" for ph in PHASE_NAMES)
                  + f"{pk:8.1f}")
    print("  " + "-" * 83)
    for lbl, vals, fmt in (
            ("CONVERTED SUBTOTAL", [PHASE_LOAD[p_]["converted"] for p_ in PHASE_NAMES], "8.1f"),
            ("28 V NATIVE SUBTOTAL", [PHASE_LOAD[p_]["native"] for p_ in PHASE_NAMES], "8.1f"),
            ("CONVERSION LOSS", [PHASE_LOAD[p_]["loss"] for p_ in PHASE_NAMES], "8.1f"),
            ("TOTAL CONTINUOUS LOAD (W)", [PHASE_LOAD[p_]["total"] for p_ in PHASE_NAMES], "8.1f"),
            ("ESSENTIAL-BUS SUBSET (W)", [ESSENTIAL_LOAD[p_] for p_ in PHASE_NAMES], "8.1f")):
        print(f"  {lbl:<43}" + "".join(format(v, fmt) for v in vals))
    print()
    for lbl, vals, fmt in (
            ("engine shaft power required (W)", [GEN[p_]["P_req"] for p_ in PHASE_NAMES], "8.0f"),
            ("rpm (propeller law n ~ P^1/3)", [GEN[p_]["rpm"] for p_ in PHASE_NAMES], "8.0f"),
            ("ALTERNATOR AVAILABLE (W)", [GEN[p_]["gen_w"] for p_ in PHASE_NAMES], "8.1f"),
            ("MARGIN (W)", [PHASE_LOAD[p_]["margin"] for p_ in PHASE_NAMES], "+8.1f")):
        print(f"  {lbl:<43}" + "".join(format(v, fmt) for v in vals))
    print(f"  {'':<43}"
          + "".join(f"{('OK' if PHASE_LOAD[p_]['margin'] >= 0 else 'SHORT'):>8}"
                   for p_ in PHASE_NAMES))

    print(f"\n  THE {pd.ENG_ELEC_W:.0f} W IS WRONG, AND IT IS WRONG IN TWO SEPARATE WAYS")
    print(f"  (1) The LOAD is bigger than layer 1 thought. Layer 1's"
          f" performance_report()")
    print(f"      listed three items totalling {pd.ELEC_L1_STEADY_W:.0f} W steady and"
          f" {pd.ELEC_L1_SURGE_W:.0f} W in surge — numbers")
    print(f"      typed as literals inside a print statement, so nothing downstream")
    print(f"      could even import them. They are now pd.ELEC_LOADS at module scope,")
    print(f"      and pd.ELEC_EQUIP_CRUISE_W / ELEC_EQUIP_TERMINAL_W carry THIS")
    print(f"      module's build-up. Built from the equipment up, the load is")
    for ph in PHASE_NAMES:
        print(f"        {ph:<10}{PHASE_LOAD[ph]['total']:7.1f} W")
    worst_ph = max(PHASE_NAMES, key=lambda p: PHASE_LOAD[p]["total"])
    print(f"      — a worst phase of {PHASE_LOAD[worst_ph]['total']:.1f} W"
          f" ({worst_ph}),"
          f" {PHASE_LOAD[worst_ph]['total']/pd.ELEC_L1_STEADY_W:.2f}x layer 1's"
          f" original steady figure.")
    print(f"  (2) The SUPPLY is smaller than layer 1 thinks. {pd.ENG_ELEC_W:.0f} W is a")
    print(f"      rating at rated speed. In cruise the propeller law puts the engine at")
    print(f"      {GEN['cruise']['rpm']:.0f} rpm — {GEN['cruise']['n_frac']:.0%} of"
          f" {pd.ENG_RPM} — so a PM alternator delivers about")
    print(f"      {GEN['cruise']['gen_w']:.0f} W, and in the descent only"
          f" {GEN['recovery']['gen_w']:.0f} W.")
    print(f"\n  RESULT: the {ALT_DRIVER} phase is short by"
          f" {-PHASE_LOAD[ALT_DRIVER]['margin']:.1f} W.")
    print(f"  REQUIREMENT: an alternator rated {ALT_REQ:.0f} W at {pd.ENG_RPM} rpm just")
    print(f"  closes it with zero margin; at a {GEN_MARGIN_TARGET:.0%} design margin the")
    print(f"  requirement is {ALT_REQ_MARGIN:.0f} W — i.e. roughly"
          f" {ALT_REQ_MARGIN/pd.ENG_ELEC_W:.1f}x the alternator layer 1 assumed.")
    print(f"  The alternatives, and the design must pick one rather than leave it implicit:")
    print(f"    (a) fit a {ALT_REQ_MARGIN:.0f} W alternator. At {ALT_ETA:.0%} alternator-plus-")
    print(f"        rectifier efficiency that is {ALT_REQ_MARGIN/ALT_ETA/1000:.2f} kW of SHAFT power —"
          f" {ALT_REQ_MARGIN/ALT_ETA/GEN['terminal']['P_req']:.0%} of the")
    print(f"        loiter shaft power the aircraft needs to stay airborne;")
    ew_terminal = [it for it in ITEMS if it[0].startswith("EW payload")][0][3]["terminal"]
    duty_ok = max(0.0, EW_DUTY_TERMINAL + PHASE_LOAD["terminal"]["margin"] / EW_TX_W)
    print(f"    (b) duty-limit the EW payload: it is {ew_terminal:.0f} W of the"
          f" {PHASE_LOAD['terminal']['total']:.0f} W terminal load,")
    print(f"        but closing the phase on the existing alternator needs its duty cut")
    print(f"        from {EW_DUTY_TERMINAL:.0%} to {duty_ok:.0%} — which is not a duty limit,"
          f" it is a prohibition;")
    print(f"    (c) run the terminal phase on the battery — sized in section 3.")
    print(f"  Only (a) and (c) are real, and (c) is bounded by the loiter time. This is")
    print(f"  the first place in the package where the EW payload and the propulsion")
    print(f"  system have been asked to coexist, and they do not, on"
          f" {pd.ENG_ELEC_W:.0f} W.")
    print(f"  ADOPTED UPSTREAM: layer 1 now carries pd.ALT_RATING_W ="
          f" {pd.ALT_RATING_W:.0f} W — option (a) —")
    print(f"  and pd.M_ALTERNATOR_UP = {pd.M_ALTERNATOR_UP*1000:.0f} g for the upgrade, inside")
    print(f"  'engine + ignition'. That mass is NOT re-added by this module; the")
    print(f"  requirement above is the derivation of a number layer 1 already holds.")

    print(f"\n  THE ALTERNATOR IS NOT FREE, AND LAYER 1'S RANGE DOES NOT PAY FOR IT")
    print(f"  Layer 1's cruise shaft power ({GEN['cruise']['P_req']:,.0f} W) is propeller")
    print(f"  power only. The electrical load has to come out of the same crankshaft:")
    r = alternator_range_penalty()
    print(f"    cruise electrical load          {r['p_elec']:7.1f} W")
    print(f"    shaft power to make it at {ALT_ETA:.0%}   {r['p_shaft_elec']:7.1f} W")
    print(f"    propeller shaft power           {r['p_prop']:7.1f} W")
    print(f"    total shaft power               {r['p_total']:7.1f} W"
          f"   (+{r['p_shaft_elec']/r['p_prop']:.1%})")
    print(f"    Breguet radius, layer 1's basis {MISSION['radius_km']:7.0f} km")
    print(f"    radius with the alternator load {r['radius_km']:7.0f} km"
          f"   ({r['radius_km']/MISSION['radius_km']-1:+.1%})")
    print(f"    Both figures are used below: section 4 reports the link shortfall")
    print(f"    against each, because which one is right changes the answer.")

    print(f"\n  PEAK TRANSIENT — the case the brief asks for: every servo at stall")
    print(f"  while a squib fires.")
    i_servo = sum(r["n"] * r["cls"][3] for r in SERVOS)
    p_servo = SERVO_STALL_W
    p_squib = N_REEF_CUTTERS * SQUIB_ALLFIRE_A * V_ESSENTIAL
    p_rel = 4 * RELEASE_PULL_W
    print(f"    {N_SERVO_TOTAL-1} flight servos at stall {i_servo:5.1f} A"
          f" at {V_SERVO:.1f} V = {p_servo:6.1f} W")
    print(f"    {N_REEF_CUTTERS} reefing cutters all-fire  "
          f"{N_REEF_CUTTERS*SQUIB_ALLFIRE_A:5.1f} A at {V_ESSENTIAL:.0f} V ="
          f" {p_squib:6.1f} W for {SQUIB_FIRE_MS:.0f} ms")
    print(f"    4 release latches driven      {p_rel/V_ESSENTIAL:5.1f} A at"
          f" {V_ESSENTIAL:.0f} V = {p_rel:6.1f} W for {RELEASE_PULL_S:.1f} s")
    pk = PHASE_LOAD["recovery"]["total"] + p_servo - SERVO_W["recovery"] + p_squib
    print(f"    worst simultaneous case (recovery phase, servos at stall, cutters"
          f" firing):")
    print(f"      {pk:.0f} W against {GEN['recovery']['gen_w']:.0f} W of alternator"
          f" -> a {pk-GEN['recovery']['gen_w']:.0f} W SHORTFALL")
    print(f"    The battery carries it. Section 3 sizes it and checks the sag.")
    return pk


# ═══════════════════════════════ 3. BATTERY, BUS ARCHITECTURE AND HARNESS
# Cell: a high-energy 18650-format Li-ion, published class figures.
CELL_V, CELL_AH, CELL_G, CELL_IR = 3.60, 3.40, 48.0, 0.050    # V, Ah, g, ohm
CELL_C_CONT, CELL_C_PULSE = 2.0, 4.0        # C-rates, continuous and 10 s pulse
PACK_OVERHEAD = 1.35        # ASSUMED pack mass / cell mass (case, BMS, tabs, heater)
DOD_USABLE = 0.80           # usable depth of discharge, ASSUMED for cycle life
BATT_DESIGN_FACTOR = 1.25   # ASSUMED energy margin on the computed duty
DCDC_VIN_MIN = 18.0         # V, ASSUMED minimum input to the 12 V / 7.4 V converters
N_SERIES = 7                # 7S: 25.2 V nominal, 29.4 V full — serves a 28 V bus


def glide():
    """Engine-out glide from cruise altitude, from layer 1's own drag polar."""
    cd0, k, _, _ = pd.drag_polar(V_CRUISE, RHO_CR, MU_CR, stores=True)
    ldmax = 0.5 * math.sqrt(1 / (k * cd0))
    cl_bg = math.sqrt(cd0 / k)
    rho_m, _, _ = pd.isa(CRUISE_ALT / 2)
    v_bg = math.sqrt(2 * MTOW * G0 / (rho_m * S * cl_bg))
    sink = v_bg / ldmax
    return dict(ldmax=ldmax, cl=cl_bg, v=v_bg, sink=sink,
                range_m=ldmax * CRUISE_ALT, time_s=CRUISE_ALT / sink)


GLIDE = glide()


def battery_requirement():
    """
    Post-generator-failure endurance, stated as a requirement and justified.

    The honest requirement is NOT "fly home": at the design radius that is hours,
    and no battery this aircraft can carry will do it. It is "reach a recovery
    area and complete the recovery sequence". The spacing of recovery areas is
    therefore a mission-planning constraint, and the one that falls out of the
    airframe is the ENGINE-OUT glide range — an aircraft that cannot glide to a
    recovery area is lost anyway (section 5). Sizing the battery to the transit
    time over that same distance makes the two constraints consistent.
    """
    d_transit = GLIDE["range_m"]                    # m, recovery-area spacing
    t_transit = d_transit / V_CRUISE                # s, powered, alternator dead
    t_recovery = CRUISE_ALT / DESCENT_RATE          # s, descend and deploy
    e_transit = ESSENTIAL_LOAD["cruise"] * t_transit
    e_recovery = ESSENTIAL_LOAD["recovery"] * t_recovery
    e_j = (e_transit + e_recovery) * BATT_DESIGN_FACTOR
    e_wh = e_j / 3600.0
    e_name_wh = e_wh / DOD_USABLE
    n_par = max(1, math.ceil(e_name_wh / (N_SERIES * CELL_V * CELL_AH)))
    cells = N_SERIES * n_par
    pack_wh = cells * CELL_V * CELL_AH
    pack_mass = cells * CELL_G / 1000.0 * PACK_OVERHEAD
    return dict(t_transit=t_transit, t_recovery=t_recovery, t_total=t_transit + t_recovery,
                d_transit=d_transit, e_j=e_j, e_wh=e_wh, e_name_wh=e_name_wh,
                n_par=n_par, cells=cells, pack_wh=pack_wh, pack_mass=pack_mass,
                v_nom=N_SERIES * CELL_V,
                r_int=N_SERIES * CELL_IR / n_par,
                i_cont_max=n_par * CELL_AH * CELL_C_CONT,
                i_pulse_max=n_par * CELL_AH * CELL_C_PULSE,
                spec_wh_kg=pack_wh / (cells * CELL_G / 1000.0 * PACK_OVERHEAD))


def battery_converged():
    """The heater load depends on pack size, which depends on the load. Iterate."""
    m = 0.6
    for _ in range(20):
        global ITEMS, PHASE_LOAD, ESSENTIAL_LOAD
        ITEMS, PHASE_LOAD, ESSENTIAL_LOAD = load_summary(m)
        b = battery_requirement()
        if abs(b["pack_mass"] - m) < 1e-4:
            break
        m = b["pack_mass"]
    return b


BATT = battery_converged()
# The heater load depends on the pack, and the pack on the load, so everything
# derived from the load table is refreshed here on the converged values.
ALT_REQ, ALT_REQ_MARGIN, ALT_DRIVER = alternator_required()
RADIUS_KM = alternator_range_penalty()["radius_km"]


# ─── wire sizing. AWG diameter from the defining geometric series, not a table.
def awg_area(n):
    d = 0.127e-3 * 92 ** ((36 - n) / 39.0)      # m
    return math.pi * d * d / 4.0


# MIL-W-5088 style continuous ratings for wire in a BUNDLE (derated from free air).
AMPACITY_BUNDLED = {26: 2.5, 24: 3.5, 22: 5.0, 20: 7.5, 18: 10.0, 16: 13.0,
                    14: 17.0, 12: 23.0, 10: 33.0, 8: 46.0}
AWG_SIZES = sorted(AMPACITY_BUNDLED.keys(), reverse=True)     # 26 (small) -> 8
INSUL_MASS_FRAC = 0.55      # ASSUMED insulation + shield mass as a fraction of copper
ROUTE_FACTOR = 1.4          # ASSUMED routing slack over the straight-line distance
VDROP_FRAC = 0.03           # allowable drop, fraction of bus voltage (standard practice)
PROTECTION_FACTOR = 1.5     # fuse/breaker rating over continuous current, standard

# Feeders. Lengths are straight-line distances taken from layer 1's own layout arms
# and span, multiplied by the routing factor. x_a/x_b locate the run for the CG check.
X_ENG = 0.30            # engine arm, layer 1 mass item
X_PMU = 0.62            # power system arm, layer 1 mass item
X_AVI = 0.58            # avionics arm, layer 1 mass item
X_RF = 0.66             # RF mast cluster arm, layer 1 mass item
X_BAY = pd.X_QC_MAC + 0.02      # release gear arm, layer 1 mass item
X_REC = 1.32            # recovery bay arm, layer 1 mass item
X_TAIL = pd.X_QC_MAC + pd.L_TAIL - 0.05
Y_AIL = 0.81 * (pd.B_SPAN / 2)  # mid-aileron station


def servo_currents(phase):
    """Average and stall current per servo, per surface, in a phase."""
    c = PHASE_COND[phase]
    out = {}
    for r in SERVOS:
        su, cls = r["surf"], r["cls"]
        T = hinge_moment(su, c["V"], rho=c["rho"], delta=math.radians(c["delta"])) / su["sps"]
        i_avg = cls[4] + (cls[3] - cls[4]) * min(1.0, T / cls[1]) * (1 + c["act"])
        out[su["name"]] = dict(n=r["n"], i_avg=i_avg, i_stall=cls[3])
    return out


SERVO_I = {p_: servo_currents(p_) for p_ in PHASE_NAMES}


def _servo_group_current(names, stall=False):
    worst = 0.0
    for ph in PHASE_NAMES:
        tot = sum(SERVO_I[ph][n]["n"] * (SERVO_I[ph][n]["i_stall"] if stall
                                         else SERVO_I[ph][n]["i_avg"]) for n in names)
        worst = max(worst, tot)
    return worst


def feeders(v_servo=None):
    """(name, bus V, working A, transient A, straight length m, x_a, x_b)."""
    vs = V_SERVO if v_servo is None else v_servo
    k = V_SERVO / vs                     # current scales down if distributed higher
    b = BATT
    i_alt = ALT_REQ_MARGIN / V_PRIMARY
    i_ess = ESSENTIAL_LOAD["cruise"] / V_ESSENTIAL
    i_srv_w = _servo_group_current(["aileron", "elevator", "rudder"]) * k
    i_srv_s = _servo_group_current(["aileron", "elevator", "rudder"], True) * k
    i_ail_w = _servo_group_current(["aileron"]) * k
    i_ail_s = _servo_group_current(["aileron"], True) * k
    i_tl_w = _servo_group_current(["elevator", "rudder"]) * k
    i_tl_s = _servo_group_current(["elevator", "rudder"], True) * k
    i_rf = (RADIOS[0]["dc_w"] + RADIOS[1]["dc_w"] + EW_TX_W) / V_PRIMARY
    i_bat = (PHASE_LOAD["recovery"]["total"] + SERVO_STALL_W) / b["v_nom"]
    i_sq = N_REEF_CUTTERS * SQUIB_ALLFIRE_A
    i_rel = 4 * RELEASE_PULL_W / V_ESSENTIAL
    return [
        ("alternator -> PMU", V_PRIMARY, i_alt, i_alt, abs(X_PMU - X_ENG), X_ENG, X_PMU),
        ("battery -> PMU", b["v_nom"], ESSENTIAL_LOAD["cruise"] / b["v_nom"], i_bat,
         0.15, X_PMU, X_PMU + 0.15),
        ("PMU -> essential bus", V_ESSENTIAL, i_ess, i_ess * 1.5,
         abs(X_AVI - X_PMU), X_PMU, X_AVI),
        ("PMU -> servo bus", vs, i_srv_w, i_srv_s, 0.20, X_PMU, X_PMU + 0.20),
        ("servo bus -> ailerons", vs, i_ail_w, i_ail_s, Y_AIL, X_PMU, X_PMU),
        ("servo bus -> tail servos", vs, i_tl_w, i_tl_s, abs(X_TAIL - X_PMU),
         X_PMU, X_TAIL),
        ("PMU -> RF mast + EW", V_PRIMARY, i_rf, i_rf * 1.3,
         abs(X_RF - X_PMU) + 0.25, X_PMU, X_RF),
        ("PMU -> release bays", V_ESSENTIAL, 4 * 0.3 / V_ESSENTIAL, i_rel,
         abs(X_BAY - X_PMU), X_PMU, X_BAY),
        ("PMU -> recovery initiators", V_ESSENTIAL, SQUIB_NOFIRE_A * 0.1, i_sq,
         abs(X_REC - X_PMU), X_PMU, X_REC),
        ("PMU -> ECU / ignition", V_PRIMARY, 46.0 / V_PRIMARY, 60.0 / V_PRIMARY,
         abs(X_PMU - X_ENG), X_ENG, X_PMU),
    ]


TRANSIENT_DROP_LIMIT = 0.10   # brownout / all-fire budget on a transient, ASSUMED


def size_wire(v_bus, i_work, i_trans, length_m, trans_limit=TRANSIENT_DROP_LIMIT):
    """
    Smallest AWG meeting THREE criteria: the steady voltage-drop budget and the
    bundled ampacity at the WORKING current, and a bounded drop at the TRANSIENT.

    Sizing every feeder for a 0.5 s servo stall is how harnesses get heavy, so
    the transient is a drop check rather than an ampacity case — but it is a HARD
    check, because two of these transients are not nuisances. A servo bus that
    sags below the servo's brownout threshold loses the aircraft, and an
    initiator line that cannot deliver all-fire current does not fire the reefing
    cutter, which is the failure mode layer 2's recovery section depends on not
    happening.
    """
    L = length_m * ROUTE_FACTOR
    dv = VDROP_FRAC * v_bus
    a_need = 2 * RHO_CU_HOT * L * i_work / dv if i_work > 0 else 0.0
    n_drop = next((m for m in AWG_SIZES if awg_area(m) >= a_need), AWG_SIZES[-1])
    n_amp = next((m for m in AWG_SIZES if AMPACITY_BUNDLED[m] >= i_work), AWG_SIZES[-1])
    n = n_drop if awg_area(n_drop) > awg_area(n_amp) else n_amp
    gov = "v-drop" if awg_area(n_drop) > awg_area(n_amp) else "ampacity"
    # transient check, upsize until it passes
    def _R(m):
        return 2 * RHO_CU_HOT * L / awg_area(m)
    if i_trans > 0:
        n_tr = next((m for m in AWG_SIZES if _R(m) * i_trans / v_bus <= trans_limit),
                    AWG_SIZES[-1])
        if awg_area(n_tr) > awg_area(n):
            n, gov = n_tr, "TRANSIENT"
    R = _R(n)
    mass = 2 * L * awg_area(n) * RHO_CU_MASS * (1 + INSUL_MASS_FRAC)
    return dict(awg=n, area=awg_area(n), drop=R * i_work, drop_frac=R * i_work / v_bus,
                drop_t=R * i_trans, drop_t_frac=R * i_trans / v_bus,
                mass=mass, length=L, gov=gov, R=R,
                fuse=PROTECTION_FACTOR * i_work)


def harness(v_servo=None):
    rows, m_tot, mom = [], 0.0, 0.0
    for name, v, iw, it, l, xa, xb in feeders(v_servo):
        w = size_wire(v, iw, it, l)
        rows.append((name, v, iw, it, l, w))
        m_tot += w["mass"]
        mom += w["mass"] * 0.5 * (xa + xb)
    m_tot += SIGNAL_HARNESS_KG
    mom += SIGNAL_HARNESS_KG * X_AVI
    return rows, m_tot, mom / m_tot


SIGNAL_HARNESS_KG = 0.18    # ASSUMED — CAN/serial/sensor looms, connectors, backshells
HARNESS_ROWS, HARNESS_MASS, HARNESS_X = harness()
HARNESS_ROWS_28, HARNESS_MASS_28, _ = harness(V_PRIMARY)


PMU_MASS = 0.22           # kg, ASSUMED: regulators, PMU, contactors, fuses, shunts
L1_WIRING_ALLOWANCE = 0.15   # kg, ASSUMED share of layer 1's "avionics + wiring" item

# Load shedding. The order is a design decision and it is written down here so it
# can be argued with: anything that only serves the MISSION goes before anything
# that serves FLIGHT, and anything that serves flight goes before the recovery
# system, which is shed last because it is what makes the aircraft recoverable.
SHED_ORDER = [
    ("1 - mission", ["EW payload (dorsal jammer)", "video downlink, 5.80 GHz",
                     "EO/IR gimbal payload", "mission computer / encoder"]),
    ("2 - stores", ["store release units (4)", "arming / safe-arm circuit",
                    "nav + anti-collision lights"]),
    ("3 - comfort", ["battery heater"]),
    ("4 - engine", ["ECU + ignition + air-assist", "fuel pump"]),
]


def shed_ladder(phase="cruise"):
    """Bus load after each shed step, and the battery endurance it buys."""
    remaining = {it[0]: it[3][phase] for it in ITEMS}
    groups = {it[0]: it[1] for it in ITEMS}
    rows = []
    def _tot():
        conv = sum(w for n_, w in remaining.items() if groups[n_] in CONVERTED_GROUPS)
        nat = sum(w for n_, w in remaining.items() if groups[n_] in NATIVE_GROUPS)
        return conv + nat + conv * (1.0 / DCDC_ETA - 1.0)
    rows.append(("0 - all buses live", _tot()))
    for tag, names in SHED_ORDER:
        for n_ in names:
            remaining[n_] = 0.0
        rows.append((tag, _tot()))
    e_j = BATT["pack_wh"] * 3600 * DOD_USABLE
    return [(tag, w, (e_j / w / 60.0 if w > 0 else float("inf"))) for tag, w in rows]


def battery_report():
    b = BATT
    print()
    print("=" * 88)
    print("3. BATTERY, BUS ARCHITECTURE AND HARNESS")
    print("=" * 88)
    print("  THE REQUIREMENT, STATED AND JUSTIFIED")
    print(f"    'Fly home on the battery' is not a requirement this aircraft can meet:")
    print(f"    the design radius is {RADIUS_KM:.0f} km and the transit alone is"
          f" {RADIUS_KM*1000/V_CRUISE/3600:.1f} h.")
    print(f"    The requirement adopted here is REACH A RECOVERY AREA AND RECOVER, and")
    print(f"    the spacing of recovery areas is set by the one distance the airframe")
    print(f"    itself fixes — the engine-out glide range, because an aircraft that")
    print(f"    cannot glide to a recovery area is lost whatever the battery holds.")
    print(f"      best glide L/D (loaded)      {GLIDE['ldmax']:6.2f}"
          f"   at CL {GLIDE['cl']:.2f}, V {GLIDE['v']:.1f} m/s")
    print(f"      glide range from {CRUISE_ALT:.0f} m    {GLIDE['range_m']/1000:6.1f} km"
          f"   (sink {GLIDE['sink']:.2f} m/s, {GLIDE['time_s']/60:.1f} min)")
    print(f"      -> recovery-area spacing     {b['d_transit']/1000:6.1f} km")
    print(f"      -> powered transit at Vc     {b['t_transit']/60:6.1f} min")
    print(f"      -> plus recovery sequence    {b['t_recovery']/60:6.1f} min"
          f"   (descent at {DESCENT_RATE:.0f} m/s)")
    print(f"      REQUIRED ESSENTIAL-BUS ENDURANCE"
          f" {b['t_total']/60:6.1f} min, x{BATT_DESIGN_FACTOR:.2f} design factor")
    print(f"\n  ENERGY AND PACK")
    print(f"    essential bus, cruise         {ESSENTIAL_LOAD['cruise']:6.1f} W"
          f"   x {b['t_transit']/60:.1f} min")
    print(f"    essential bus, recovery       {ESSENTIAL_LOAD['recovery']:6.1f} W"
          f"   x {b['t_recovery']/60:.1f} min")
    print(f"    energy required (with factor) {b['e_wh']:6.1f} Wh")
    print(f"    at {DOD_USABLE:.0%} usable DoD             {b['e_name_wh']:6.1f} Wh nameplate")
    print(f"    {N_SERIES}S{b['n_par']}P of {CELL_AH:.1f} Ah / {CELL_V:.1f} V cells"
          f" = {b['cells']} cells, {b['pack_wh']:.0f} Wh, {b['v_nom']:.1f} V nominal")
    print(f"    pack mass {b['pack_mass']:.3f} kg"
          f"   ({b['spec_wh_kg']:.0f} Wh/kg including {PACK_OVERHEAD:.2f}x pack overhead)")

    print(f"\n  PEAK TRANSIENT AND VOLTAGE SAG")
    p_peak = PHASE_LOAD["recovery"]["total"] - SERVO_W["recovery"] + SERVO_STALL_W \
        + N_REEF_CUTTERS * SQUIB_ALLFIRE_A * V_ESSENTIAL
    i_peak = p_peak / b["v_nom"]
    v_sag = b["v_nom"] - i_peak * b["r_int"]
    print(f"    worst case: every servo at stall + both reefing cutters all-fire")
    print(f"      {p_peak:6.0f} W  ->  {i_peak:5.1f} A from a {b['v_nom']:.1f} V pack")
    print(f"      pack internal resistance {b['r_int']*1000:.0f} mOhm"
          f" ({N_SERIES} x {CELL_IR*1000:.0f} mOhm / {b['n_par']}P)")
    print(f"      terminal voltage under load {v_sag:5.2f} V"
          f"  ({(b['v_nom']-v_sag)/b['v_nom']:.1%} sag)")
    ok_sag = v_sag >= DCDC_VIN_MIN
    print(f"      converter input minimum {DCDC_VIN_MIN:.0f} V ->"
          f" {'OK' if ok_sag else 'BROWNOUT — pack must be re-configured'}")
    print(f"      cell current {i_peak/b['n_par']:5.2f} A ="
          f" {i_peak/b['n_par']/CELL_AH:.2f}C against {CELL_C_CONT:.1f}C continuous /"
          f" {CELL_C_PULSE:.1f}C pulse")
    over = i_peak > b["i_cont_max"]
    print(f"      {'PULSE-RATED ONLY — acceptable for a ' + f'{SQUIB_FIRE_MS:.0f} ms squib and a 0.5 s stall, but the' if over else 'inside the continuous rating; the'}")
    print(f"      pack is a high-ENERGY chemistry doing a high-POWER job. A"
          f" {b['n_par']+1}P pack, or")
    print(f"      a supercapacitor across the initiator bus, removes the question.")

    print(f"\n  BUS ARCHITECTURE")
    print(f"    PRIMARY   {V_PRIMARY:.0f} V, alternator-fed, carries propulsion, RF and"
          f" the converters")
    print(f"    ESSENTIAL {V_ESSENTIAL:.0f} V, battery-backed through a diode-OR, carries"
          f" FCC, sensors,")
    print(f"              initiators and the servo converter")
    print(f"    SERVO     {V_SERVO:.1f} V, separately converted so a servo stall cannot"
          f" drag the FCC rail")
    print(f"    BATTERY   {b['v_nom']:.1f} V nominal, {N_SERIES}S{b['n_par']}P,"
          f" contactor to primary, permanent feed to essential")
    print(f"\n  LOAD SHEDDING LADDER (cruise loads; endurance on"
          f" {b['pack_wh']*DOD_USABLE:.0f} Wh usable)")
    print(f"    {'step':<22}{'bus load W':>12}{'battery endurance':>20}")
    for tag, w, mins in shed_ladder():
        end = f"{mins:6.1f} min" if mins != float("inf") else "     -"
        print(f"    {tag:<22}{w:12.1f}{end:>20}")
    print(f"    Note where the ladder stops being useful: shedding EVERY mission load")
    print(f"    only buys {shed_ladder()[1][2]-shed_ladder()[0][2]:.0f} minutes, because"
          f" the essential bus is dominated by the")
    print(f"    engine ECU and the servos, and neither can be shed while flying.")

    print(f"\n  FEEDERS, PROTECTION AND WIRE GAUGE")
    print(f"    copper at {HARNESS_T_C:.0f} C, {VDROP_FRAC:.0%} steady drop budget,"
          f" {TRANSIENT_DROP_LIMIT:.0%} transient limit,")
    print(f"    bundled ampacity per MIL-W-5088, routing factor {ROUTE_FACTOR:.1f}")
    print(f"    {'feeder':<27}{'V':>5}{'work':>7}{'tran':>7}{'AWG':>4}"
          f"{'drop%':>7}{'tran%':>7}{'fuse':>6}{'g':>7} governed by")
    for name, v, iw, it, l, w in HARNESS_ROWS:
        print(f"    {name:<27}{v:5.1f}{iw:7.2f}{it:7.2f}{w['awg']:4d}"
              f"{100*w['drop_frac']:7.2f}{100*w['drop_t_frac']:7.2f}"
              f"{w['fuse']:6.1f}{w['mass']*1000:7.1f} {w['gov']}")
    print(f"    {'signal / data looms':<27}{'-':>5}{'-':>7}{'-':>7}{'-':>4}"
          f"{'-':>7}{'-':>7}{'-':>6}{SIGNAL_HARNESS_KG*1000:7.1f} ASSUMED")
    print(f"    {'TOTAL HARNESS':<27}{'':>5}{'':>7}{'':>7}{'':>4}{'':>7}{'':>7}{'':>6}"
          f"{HARNESS_MASS*1000:7.1f}")
    print(f"\n    THREE FEEDERS ARE SIZED BY THE TRANSIENT, NOT BY THE STEADY LOAD, and")
    print(f"    one of them matters more than its mass suggests. The initiator run to")
    print(f"    the recovery bay carries {SQUIB_NOFIRE_A*0.1:.2f} A of continuity monitoring"
          f" and {N_REEF_CUTTERS*SQUIB_ALLFIRE_A:.0f} A for")
    print(f"    {SQUIB_FIRE_MS:.0f} ms when it fires. Sized on the monitoring current it"
          f" would be AWG 26 and")
    ini = [r for r in HARNESS_ROWS if "initiators" in r[0]][0]
    r26 = size_wire(V_ESSENTIAL, SQUIB_NOFIRE_A * 0.1, 0.0, ini[4])
    drop26 = 2 * RHO_CU_HOT * ini[4] * ROUTE_FACTOR / awg_area(26) * N_REEF_CUTTERS * SQUIB_ALLFIRE_A
    print(f"    would drop {drop26:.2f} V of a {V_ESSENTIAL:.0f} V bus at all-fire"
          f" — {drop26/V_ESSENTIAL:.0%}. A reefing cutter that")
    print(f"    does not fire is the failure layer 2's whole recovery section rests on")
    print(f"    NOT happening, and it would have been caused by a wire gauge.")

    print(f"\n    DISTRIBUTING THE SERVOS AT {V_SERVO:.1f} V IS THE HEAVIEST DECISION HERE")
    m_servo = sum(w["mass"] for n_, v, iw, it, l, w in HARNESS_ROWS if "servo" in n_)
    print(f"      servo feeders at {V_SERVO:.1f} V        {m_servo*1000:6.1f} g of"
          f" {HARNESS_MASS*1000:.0f} g total")
    print(f"      whole harness at {V_SERVO:.1f} V         {HARNESS_MASS*1000:6.1f} g")
    print(f"      whole harness at {V_PRIMARY:.0f} V with local per-servo conversion"
          f"  {HARNESS_MASS_28*1000:6.1f} g")
    print(f"      saving {(HARNESS_MASS-HARNESS_MASS_28)*1000:.0f} g, at the cost of"
          f" {N_SERVO_TOTAL} local converters. Conductor area")
    print(f"      goes as I/dV and both scale with V, so harness mass goes as 1/V^2:")
    print(f"      the {V_PRIMARY/V_SERVO:.1f}x voltage is a {(V_PRIMARY/V_SERVO)**2:.1f}x"
          f" reduction in the copper on the long runs.")

    print(f"\n  MASS AND CG — ALREADY INCORPORATED, WITH ONE DISCRETE STEP (B3)")
    pw_l1 = [m for n_, m, a, _ in pd.MASS_ITEMS if n_ == "power system"][0]
    pw_arm = [a for n_, m, a, _ in pd.MASS_ITEMS if n_ == "power system"][0]
    av_l1 = [m for n_, m, a, _ in pd.MASS_ITEMS if n_.startswith("avionics")][0]
    av_arm = [a for n_, m, a, _ in pd.MASS_ITEMS if n_.startswith("avionics")][0]
    pw_new = BATT["pack_mass"] + PMU_MASS
    print(f"    Layer 1's 'power system' row is no longer an allowance. It is")
    print(f"    pd.M_BATT_PMU + pd.M_HARNESS — this module's pack, PMU and COMPUTED")
    print(f"    loom — and pd.M_AVIONICS is layer 1's avionics line with the")
    print(f"    {L1_WIRING_ALLOWANCE:.2f} kg wiring allowance ALREADY REMOVED, because the loom")
    print(f"    replaced it. Re-derived here at the re-baselined aircraft:")
    print(f"    {'':<40}{'here':>10}{'carried by pd':>15}{'residual':>11}")
    print(f"    {'battery pack':<40}{BATT['pack_mass']:10.3f}"
          f"{pd.M_BATT_PMU - PMU_MASS:15.3f}{BATT['pack_mass']-(pd.M_BATT_PMU-PMU_MASS):+11.3f}")
    print(f"    {'PMU, regulators, contactors':<40}{PMU_MASS:10.3f}{PMU_MASS:15.3f}"
          f"{0.0:+11.3f}")
    print(f"    {'harness (computed by gauge and run)':<40}{HARNESS_MASS:10.3f}"
          f"{pd.M_HARNESS:15.3f}{HARNESS_MASS-pd.M_HARNESS:+11.3f}")
    print(f"    {'TOTAL in the power-system row':<40}{pw_new+HARNESS_MASS:10.3f}"
          f"{pw_l1:15.3f}{pw_new+HARNESS_MASS-pw_l1:+11.3f}")
    print(f"    {'wiring inside the avionics row':<40}{0.0:10.3f}"
          f"{av_l1-(0.950-L1_WIRING_ALLOWANCE):15.3f}{0.0:+11.3f}")
    print(f"    THE HARNESS IS ALREADY SWAPPED. Layer 1's avionics row is"
          f" {av_l1:.3f} kg =")
    print(f"    0.950 - {L1_WIRING_ALLOWANCE:.3f}, and the {HARNESS_MASS*1000:.0f} g loom is in the power row at")
    print(f"    x {pd.X_HARNESS:.3f} m. Adding the loom AGAIN — which is what this section")
    print(f"    used to do — counts {HARNESS_MASS*1000:.0f} g twice; that is the cross-audit's B3.")

    print(f"\n    THE ONE REAL RESIDUAL IS THE BATTERY, AND IT IS A DISCRETE STEP")
    b = BATT
    cap_1p = N_SERIES * CELL_V * CELL_AH
    print(f"      required, nameplate            {b['e_name_wh']:7.2f} Wh")
    print(f"      one {N_SERIES}S1P string of"
          f" {CELL_AH:.1f} Ah cells   {cap_1p:7.2f} Wh")
    print(f"      margin on the 1P pack          {cap_1p/b['e_name_wh']-1:+7.2%}")
    print(f"      pack mass at {b['n_par']}P                 {b['pack_mass']:7.3f} kg")
    print(f"      pack mass at {b['n_par']+1}P                 "
          f"{b['pack_mass']*(b['n_par']+1)/b['n_par']:7.3f} kg"
          f"   step {b['pack_mass']/b['n_par']*1000:.0f} g")
    print(f"      pd.M_BATT_PMU - PMU carries    {pd.M_BATT_PMU-PMU_MASS:7.3f} kg"
          f"   = the {b['n_par']+1}P pack")
    print(f"      n_par = ceil(E_required / string capacity) is a STEP function, and")
    print(f"      this design sits {cap_1p/b['e_name_wh']-1:.1%} inside the {b['n_par']}P step. Layer 1 carries the")
    print(f"      {b['n_par']+1}P pack. THIS MODULE DOES NOT ASK FOR IT TO BE REDUCED:")
    print(f"      * the essential-bus load ({ESSENTIAL_LOAD['cruise']:.1f} W cruise) is a build-up of")
    print(f"        component estimates, not a measurement, and a"
          f" {cap_1p/b['e_name_wh']-1:.1%} margin is inside")
    print(f"        the error of that build-up;")
    print(f"      * the recovery-area spacing it is sized on is the ENGINE-OUT GLIDE")
    print(f"        RANGE, {GLIDE['range_m']/1000:.1f} km, which is itself a function of the loaded")
    print(f"        drag polar — and that polar moved {pd.MASS_BASELINE_L1:.2f} -> {sd.MTOW:.2f} kg ago.")
    print(f"      RECOMMENDATION: keep layer 1's"
          f" {pd.M_BATT_PMU-PMU_MASS:.3f} kg pack until the essential")
    print(f"      bus is MEASURED. The {b['pack_mass']/b['n_par']*1000:.0f} g is real and it is available, but it")
    print(f"      is bought by asserting a load to better than"
          f" {cap_1p/b['e_name_wh']-1:.0%}, which nothing here does.")

    print(f"\n    CG EFFECT OF THE RESIDUAL, IF IT WERE TAKEN")
    d_pw = pw_new + HARNESS_MASS - pw_l1
    m0, x0 = _cg_x(pd.FUEL_MASS, True)
    cg0 = (x0 - pd.X_MAC_LE) / MAC
    cg1 = ((m0 * x0 + d_pw * pw_arm) / (m0 + d_pw) - pd.X_MAC_LE) / MAC
    print(f"      mass delta {d_pw:+.3f} kg at x {pw_arm:.3f} m"
          f"  ({d_pw/m0:+.2%} of MTOW)")
    print(f"      CG {cg0:.2%} -> {cg1:.2%} MAC   ({(cg1-cg0)*100:+.2f} points)")
    print(f"      static margin at the aft limit {X_NP-CG_AFT:.2%} ->"
          f" {X_NP-(CG_AFT+(cg1-cg0)):.2%}")
    print(f"      The saving moves the CG AFT (the pack is aft of the CG) and costs")
    print(f"      {abs(cg1-cg0)*100:.2f} points of the aft static margin, which is the margin")
    print(f"      section 6 already reports as the binding one. A weight saving that")
    print(f"      spends stability is not free, and at {X_NP-CG_AFT:.2%} there is nothing to")
    print(f"      spend. That is the second reason not to take it.")
    return dict(pack=BATT, harness=HARNESS_MASS, d_mass=d_pw, cg1=cg1,
                d_harness=HARNESS_MASS - pd.M_HARNESS,
                pw_l1=pw_l1, pw_here=pw_new + HARNESS_MASS)


# ═══════════════════════════════════ 4. DATALINK AND RF BUDGET
K_EARTH = 4.0 / 3.0            # standard refraction factor
R_EARTH = 6_371_000.0          # m
GCS_MAST_H = 10.0              # m, ASSUMED ground antenna height on a mast
T_SYS = 290.0                  # K, receiver reference temperature
L_LINE_AIR, L_LINE_GND, L_POL = 1.5, 1.0, 0.5     # dB, ASSUMED feeder/pol losses
# Fade margin, built from its parts rather than picked
FADE_PARTS = [("multipath / ducting", 3.0), ("airframe blockage in a 30 deg bank", 4.0),
              ("ground antenna pointing and tracking", 2.0),
              ("modem implementation loss", 1.0)]
FADE_MARGIN = sum(v for _, v in FADE_PARTS)
# ITU-R P.676-13 specific gaseous attenuation, sea level, 15 C, 7.5 g/m^3
GAMMA_GAS = {1.35e9: 0.0070, 5.80e9: 0.0100}      # dB/km
# ITU-R P.838-3 rain coefficients (horizontal polarisation)
RAIN_K = {1.35e9: 3.5e-5, 5.80e9: 1.75e-3}
RAIN_A = {1.35e9: 0.90, 5.80e9: 1.308}
RAIN_RATE = 25.0               # mm/h, ASSUMED — moderate rain, ~0.01% temperate


def radio_horizon(h_air=CRUISE_ALT, h_gnd=GCS_MAST_H):
    d_a = math.sqrt(2 * K_EARTH * R_EARTH * h_air)
    d_g = math.sqrt(2 * K_EARTH * R_EARTH * h_gnd)
    return d_a + d_g, d_a, d_g


D_HORIZON, D_HOR_AIR, D_HOR_GND = radio_horizon()


def rain_loss(f, d_m):
    """ITU-R P.530 effective-path reduction applied to P.838 specific attenuation."""
    gamma = RAIN_K[f] * RAIN_RATE ** RAIN_A[f]          # dB/km
    d0 = 35.0 * math.exp(-0.015 * RAIN_RATE)            # km
    d_km = d_m / 1000.0
    d_eff = d_km / (1 + d_km / d0)
    return gamma * d_eff, gamma, d_eff


def gas_loss(f, d_m):
    """Gaseous absorption, scaled to the cruise-altitude density."""
    return GAMMA_GAS[f] * (RHO_CR / RHO_SL) * d_m / 1000.0


def link_budget(r, d_m):
    lam = C_LIGHT / r["f"]
    eirp = 10 * math.log10(r["p_tx"] * 1000) + r["g_air"] - L_LINE_AIR     # dBm
    fspl = 20 * math.log10(4 * math.pi * d_m / lam)
    lg = gas_loss(r["f"], d_m)
    lr, gamma_r, d_eff = rain_loss(r["f"], d_m)
    prx = eirp + r["g_gnd"] - L_LINE_GND - L_POL - fspl - lg - lr
    n_dbm = 10 * math.log10(K_BOLTZ * T_SYS * r["bw_hz"] * 1000) + r["nf_db"]
    cn = prx - n_dbm
    cn_req = r["ebn0_req"] + 10 * math.log10(r["rb"] / r["bw_hz"])
    return dict(lam=lam, eirp=eirp, fspl=fspl, lg=lg, lr=lr, gamma_r=gamma_r,
                d_eff=d_eff, prx=prx, n_dbm=n_dbm, cn=cn, cn_req=cn_req,
                margin=cn - cn_req - FADE_MARGIN)


def link_range(r, lo=1.0e3, hi=3.0e6, tol=1.0):
    """Range at which the fade margin is exactly met. Monotonic, so bisect."""
    if link_budget(r, lo)["margin"] < 0:
        return 0.0
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if link_budget(r, mid)["margin"] >= 0:
            lo = mid
        else:
            hi = mid
    return lo


LINK_RANGE = {r["tag"]: link_range(r) for r in RADIOS}


def antenna_realestate():
    """What the loft actually allows, from layer 1's bay layout."""
    bay_x0 = min(pd.STORE_ARMS) - pd.STORE_L / 2
    bay_x1 = max(pd.STORE_ARMS) + pd.STORE_L / 2
    nose_end = X_ENG + 0.15
    rec_start = X_REC - 0.20
    fwd_belly = bay_x0 - nose_end          # negative means the bays overlap the space
    aft_belly = rec_start - bay_x1
    out = []
    for r in RADIOS:
        lam = C_LIGHT / r["f"]
        patch_l = 0.33 * lam                 # ~0.49*lam/sqrt(2.2), a standard patch
        gp = 2.0 * patch_l                   # ground plane for a clean pattern
        out.append(dict(tag=r["tag"], lam=lam, patch=patch_l, gp=gp,
                        fits_fwd=gp <= fwd_belly, fits_aft=gp <= aft_belly))
    return dict(bay_x0=bay_x0, bay_x1=bay_x1, fwd=fwd_belly, aft=aft_belly, ant=out)


ANT = antenna_realestate()


def dish_diameter(gain_db, f, eta=0.55):
    lam = C_LIGHT / f
    return lam / math.pi * math.sqrt(10 ** (gain_db / 10) / eta)


def altitude_for_horizon(d_m, h_gnd=GCS_MAST_H):
    d_g = math.sqrt(2 * K_EARTH * R_EARTH * h_gnd)
    return max(0.0, (d_m - d_g) ** 2 / (2 * K_EARTH * R_EARTH))


def roc_at(h):
    rho, _, mu = pd.isa(h)
    Pa = pd.power_available(h) * PROP_ETA
    V = math.sqrt(2 * MTOW * G0 / (rho * S * 0.9))
    cd0, k, _, _ = pd.drag_polar(V, rho, mu, stores=True)
    q = 0.5 * rho * V * V
    CL = MTOW * G0 / (q * S)
    Pr = q * S * (cd0 + k * CL * CL) * V
    return (Pa - Pr) / (MTOW * G0)


def datalink_report():
    print()
    print("=" * 88)
    print("4. DATALINK AND RF BUDGET")
    print("=" * 88)
    print(f"  Design radius, layer 1's basis            {RADIUS_KM_L1:6.1f} km")
    print(f"  Design radius, alternator load charged    {RADIUS_KM:6.1f} km  (section 2)")
    print(f"  Radio horizon at {CRUISE_ALT:.0f} m, {GCS_MAST_H:.0f} m GCS mast,"
          f" k = {K_EARTH:.2f}")
    print(f"    aircraft {D_HOR_AIR/1000:6.1f} km + ground {D_HOR_GND/1000:5.1f} km ="
          f" {D_HORIZON/1000:6.1f} km")
    print(f"\n  FADE MARGIN — built from its parts, not picked")
    for n_, v in FADE_PARTS:
        print(f"    {n_:<40}{v:5.1f} dB")
    print(f"    {'TOTAL FADE MARGIN':<40}{FADE_MARGIN:5.1f} dB")

    for r in RADIOS:
        d_lb = LINK_RANGE[r["tag"]]
        d_ach = min(d_lb, D_HORIZON)
        b = link_budget(r, max(d_ach, 1.0))
        binder = "RADIO HORIZON" if D_HORIZON < d_lb else "LINK BUDGET"
        print(f"\n  {'-'*84}")
        print(f"  {r['tag'].upper()}  —  {r['band']}, {r['f']/1e9:.2f} GHz,"
              f" {r['rb']/1e3:,.0f} kbit/s, {r['coding']}")
        for i_, line in enumerate(_wrap("why this band: " + r["why"], 80)):
            print(f"    {line if i_ == 0 else '  ' + line}")
        print(f"    {'transmit power':<34}{10*math.log10(r['p_tx']*1000):8.2f} dBm"
              f"  ({r['p_tx']:.1f} W RF, {r['dc_w']:.1f} W DC)")
        print(f"    {'airborne antenna gain':<34}{r['g_air']:8.2f} dBi")
        print(f"    {'airborne feeder loss':<34}{-L_LINE_AIR:8.2f} dB")
        print(f"    {'EIRP':<34}{b['eirp']:8.2f} dBm")
        print(f"    {'free-space path loss at'} {d_ach/1000:6.1f} km {b['fspl']:8.2f} dB")
        print(f"    {'gaseous absorption (P.676)':<34}{-b['lg']:8.2f} dB"
              f"  at {GAMMA_GAS[r['f']]:.4f} dB/km x rho ratio {RHO_CR/RHO_SL:.3f}")
        print(f"    {'rain (P.838/P.530, ' + f'{RAIN_RATE:.0f} mm/h)':<34}{-b['lr']:8.2f} dB"
              f"  ({b['gamma_r']:.4f} dB/km over {b['d_eff']:.1f} km effective)")
        print(f"    {'polarisation + ground feeder':<34}{-(L_POL+L_LINE_GND):8.2f} dB")
        print(f"    {'ground antenna gain':<34}{r['g_gnd']:8.2f} dBi")
        print(f"    {'RECEIVED POWER':<34}{b['prx']:8.2f} dBm")
        _lbl_n = "noise kTBF, B = %.2f MHz" % (r["bw_hz"] / 1e6)
        print(f"    {_lbl_n:<34}{b['n_dbm']:8.2f} dBm  (NF {r['nf_db']:.1f} dB)")
        print(f"    {'C/N available':<34}{b['cn']:8.2f} dB")
        _lbl_c = "C/N required (Eb/N0 %.1f dB)" % r["ebn0_req"]
        print(f"    {_lbl_c:<34}{b['cn_req']:8.2f} dB")
        print(f"    {'MARGIN over fade allowance':<34}{b['margin']:8.2f} dB")
        print(f"    range from the link budget alone     {d_lb/1000:8.1f} km")
        print(f"    radio horizon                        {D_HORIZON/1000:8.1f} km")
        print(f"    ACHIEVABLE RANGE                     {d_ach/1000:8.1f} km"
              f"   <- limited by the {binder}")
        for tag, rad in (("layer 1 radius", RADIUS_KM_L1), ("corrected radius", RADIUS_KM)):
            sh = rad - d_ach / 1000
            print(f"    against the {tag:<22}{rad:6.1f} km ->"
                  f" {'SHORTFALL ' + f'{sh:6.1f} km' if sh > 0 else 'COVERED, ' + f'{-sh:.0f} km spare'}")

    print(f"\n  {'-'*84}")
    print(f"  WHICH LIMIT BINDS, AND WHY IT MATTERS")
    print(f"    C2 at {RADIOS[0]['f']/1e9:.2f} GHz closes the link budget out to"
          f" {LINK_RANGE['C2']/1000:.0f} km — nearly")
    print(f"    {LINK_RANGE['C2']/D_HORIZON:.1f}x the radio horizon. Adding power, gain or coding to the C2 link")
    print(f"    buys NOTHING: the aircraft is over the horizon before the link runs out")
    print(f"    of energy. The brief's question is answered — for a 3,000 m aircraft the")
    print(f"    geometry binds first on C2, and only on C2.")
    print(f"    The video link is the opposite: {LINK_RANGE['video/payload']/1000:.0f} km"
          f" of link budget against a {D_HORIZON/1000:.0f} km")
    print(f"    horizon, so it is energy-limited and gain, rate or power all move it.")

    print(f"\n  WHAT CLOSES THE GAP")
    d_need = RADIUS_KM * 1000
    print(f"    Target: the corrected design radius, {RADIUS_KM:.0f} km.")
    h_need = altitude_for_horizon(d_need)
    print(f"    (i)  ALTITUDE. The horizon reaches {RADIUS_KM:.0f} km at"
          f" {h_need:,.0f} m — {'BELOW' if h_need < CRUISE_ALT else 'ABOVE'} the"
          f" {CRUISE_ALT:,.0f} m cruise,")
    print(f"         so at the corrected radius the C2 geometry is"
          f" {'already satisfied' if h_need < CRUISE_ALT else 'NOT satisfied'}.")
    print(f"         Rate of climb there is {roc_at(h_need):.2f} m/s against"
          f" {roc_at(CRUISE_ALT):.2f} m/s at {CRUISE_ALT:,.0f} m")
    print(f"         ({'attainable' if roc_at(h_need) > 0.5 else 'NOT attainable — above the practical ceiling'}),"
          f" and every metre of it is climb reserve spent.")
    for tag, rad in (("layer 1 radius", RADIUS_KM_L1),):
        print(f"         For the {tag} of {rad:.0f} km it is"
              f" {altitude_for_horizon(rad*1000):,.0f} m, RoC"
              f" {roc_at(altitude_for_horizon(rad*1000)):.2f} m/s.")
    vid = RADIOS[1]
    b_at = link_budget(vid, d_need)
    deficit = -b_at["margin"]
    print(f"    (ii) VIDEO LINK at {RADIUS_KM:.0f} km is {deficit:.1f} dB short. Three ways:")
    g_new = vid["g_gnd"] + deficit
    print(f"         - ground dish {vid['g_gnd']:.0f} dBi ->"
          f" {g_new:.0f} dBi = {dish_diameter(g_new, vid['f']):.2f} m aperture"
          f" (from {dish_diameter(vid['g_gnd'], vid['f']):.2f} m)")
    rb_new = vid["rb"] / 10 ** (deficit / 10)
    print(f"         - data rate {vid['rb']/1e6:.1f} Mbit/s -> {rb_new/1e3:.0f} kbit/s"
          f"  (a low-rate stream, not full-motion video)")
    p_new = vid["p_tx"] * 10 ** (deficit / 10)
    print(f"         - transmit power {vid['p_tx']:.1f} W -> {p_new:.1f} W RF ="
          f" {p_new/vid['pae']+vid['modem_w']:.0f} W DC,")
    print(f"           which by itself exceeds the alternator shortfall found in"
          f" section 2.")
    beyond_l1 = RADIUS_KM_L1 * 1000 - D_HORIZON
    print(f"    (iii) RELAY, OR A CONCEPT OF OPERATIONS. Which of the above is even")
    print(f"          relevant depends on which radius is real:")
    print(f"          - at the corrected {RADIUS_KM:.0f} km radius C2 is inside the horizon by")
    print(f"            {(D_HORIZON - d_need)/1000:.0f} km and only the video link needs the"
          f" {deficit:.1f} dB above;")
    print(f"          - at layer 1's {RADIUS_KM_L1:.0f} km radius the aircraft is"
          f" {beyond_l1/1000:.0f} km BEYOND line of")
    print(f"            sight on BOTH links, and no amount of gain or power on either end")
    print(f"            closes a geometric horizon.")
    print(f"          The options are then a relay aircraft, a SATCOM terminal, cruising")
    print(f"          at {altitude_for_horizon(RADIUS_KM_L1*1000):,.0f} m instead of"
          f" {CRUISE_ALT:,.0f} m, or an operating concept in which the")
    print(f"          aircraft flies the far part of the mission autonomously and reports")
    print(f"          on the way back. THAT IS A CONOPS DECISION, it changes the autonomy")
    print(f"          requirement in section 5, and it is written nowhere in layers 1-2.")

    print(f"\n  WHERE THE ANTENNAS GO — the loft has already decided")
    print(f"    fuselage {pd.L_FUSE:.2f} m; the four semi-recessed bays occupy"
          f" x = {ANT['bay_x0']:.2f} to {ANT['bay_x1']:.2f} m,")
    print(f"    the engine bay ends at {X_ENG+0.15:.2f} m and the recovery bay starts at"
          f" {X_REC-0.20:.2f} m.")
    print(f"      free belly forward of the bays {ANT['fwd']*1000:+7.0f} mm")
    print(f"      free belly aft of the bays     {ANT['aft']*1000:+7.0f} mm")
    if ANT["fwd"] <= 0 and ANT["aft"] <= 0:
        print(f"    THERE IS NO BELLY. Both numbers are negative: the bays, the engine and")
        print(f"    the recovery bay between them consume the entire lower surface, so a")
        print(f"    downward-looking antenna — the one orientation that points at the")
        print(f"    ground station — has nowhere to sit.")
        for a in ANT["ant"]:
            print(f"      {a['tag']:<14} lambda {a['lam']*1000:6.1f} mm,"
                  f" patch {a['patch']*1000:5.1f} mm, ground plane {a['gp']*1000:5.1f} mm"
                  f"  -> {'fits' if a['fits_fwd'] or a['fits_aft'] else 'NO LOCATION'}")
        print(f"    This is why layer 1 carries"
              f" '{[n_ for n_, m, a, _ in pd.MASS_ITEMS if n_.startswith('comms')][0]}'")
        print(f"    at {[m for n_, m, a, _ in pd.MASS_ITEMS if n_.startswith('comms')][0]:.2f} kg"
              f" — two rotating masts and a dorsal dome. The mass item exists;")
        print(f"    the reason for it has never been written down. It is this.")
        print(f"    The consequence is the {FADE_PARTS[1][1]:.0f} dB blockage term in the fade")
        print(f"    margin above: a dorsal antenna looks at the ground station through the")
        print(f"    airframe whenever the aircraft banks away from it, and the C2 link's")
        print(f"    {LINK_RANGE['C2']/D_HORIZON:.0f}x horizon surplus is exactly the reserve that pays for it.")
    return dict(horizon=D_HORIZON, ranges=LINK_RANGE)


# ══════════════════════════ 5. AVIONICS ARCHITECTURE AND THE AUTOPILOT'S JOB
# No dynamics module exists in this package yet. The short-period and dutch-roll
# estimates below are THIS MODULE'S, derived from layer 1 geometry, layer 2
# derivatives and this module's inertia estimate, and they must be replaced by
# the `dyn` module's results when that exists. They are used only to SIZE the
# autopilot (sample rate, bandwidth, filtering), which is a robust use: the
# requirement scales with the square root of the derivatives.
ETA_TAIL = pd.ETA_TAIL          # tail dynamic-pressure ratio. IMPORTED: layer 1
                                # owns this name (pd.py, and sd.neutral_point()
                                # reads it from there), so restating the literal
                                # here was a second binding of an upstream number
                                # — exactly the defect rule 2 exists to stop.
ZOH_PHASE_BUDGET = 10.0         # deg of lag the loop may spend on sampling, ASSUMED
LOOP_BW_FACTOR = 5.0            # closed-loop bandwidth / mode frequency, standard
NAV_CEP_REQ = 100.0             # m — REQUIREMENT, see report: the store's own
                                # acquisition radius, ASSUMED pending a store spec
IMU_GYRO_BIAS_DEGH = 1.0        # deg/h, tactical-grade MEMS class figure
IMU_ACCEL_BIAS_MG = 1.0         # mg, same class
WIND_UNCERTAINTY = 5.0          # m/s, ASSUMED unmodelled wind for air-data dead reckoning


def modes():
    a_w = sd.wing_lift_slope()
    x_np, _, a_t, deps, eta, Vh = sd.neutral_point()
    U0 = V_CRUISE
    q = 0.5 * RHO_CR * U0 * U0
    Iyy, Izz = INERTIA["Iyy"], INERTIA["Izz"]
    cd0, k, _, _ = pd.drag_polar(U0, RHO_CR, MU_CR, stores=True)
    CL = MTOW * G0 / (q * S)
    CD = cd0 + k * CL * CL
    out = {}
    for tag, cg in (("fwd CG", CG_FWD), ("aft CG", CG_AFT)):
        sm = x_np - cg
        cm_a = -a_w * sm
        cm_q = -2.0 * ETA_TAIL * a_t * Vh * (pd.L_TAIL / MAC)
        cm_ad = cm_q * deps
        Z_a = -q * S * (a_w + CD) / MTOW
        M_a = q * S * MAC * cm_a / Iyy
        M_q = q * S * MAC * MAC * cm_q / (2 * U0 * Iyy)
        M_ad = q * S * MAC * MAC * cm_ad / (2 * U0 * Iyy)
        w2 = Z_a * M_q / U0 - M_a
        w = math.sqrt(abs(w2))
        z = -(M_q + M_ad + Z_a / U0) / (2 * w) if w > 0 else float("nan")
        out[tag] = dict(sm=sm, cm_a=cm_a, w=w, z=z, stable=w2 > 0)
    # dutch roll and spiral, from layer 2's directional derivatives recomputed
    a_v = pd.A0_2D / (1 + pd.A0_2D / (math.pi * 0.8 * pd.AR_VT))
    Vv = (pd.S_VT * pd.L_TAIL) / (S * B)
    vol_body = pd.L_FUSE * pd.W_FUSE * pd.H_FUSE * 0.62
    cn_b = a_v * ETA_TAIL * Vv - 2.0 * vol_body / (S * B)
    cn_r = -2.0 * ETA_TAIL * Vv * (pd.L_TAIL / B) * a_v
    cy_b = -a_v * ETA_TAIL * pd.S_VT / S
    N_b = q * S * B * cn_b / Izz
    N_r = q * S * B * B * cn_r / (2 * U0 * Izz)
    Y_b = q * S * cy_b / MTOW
    w_dr = math.sqrt(abs(N_b))
    z_dr = -(N_r + Y_b / U0) / (2 * w_dr)
    LD = CL / CD
    w_ph = math.sqrt(2.0) * G0 / U0
    z_ph = 1.0 / (math.sqrt(2.0) * LD)
    return dict(sp=out, cn_b=cn_b, cn_r=cn_r, w_dr=w_dr, z_dr=z_dr,
                w_ph=w_ph, z_ph=z_ph, LD=LD, U0=U0)


MODES = modes()


def wing_bending_freq():
    """
    First cantilever bending frequency of the wing, from layer 2's spar.

    UNIFORM-BEAM ESTIMATE. Bernoulli-Euler cantilever, first eigenvalue
    (beta L) = 1.875, on a SPAN-AVERAGE EI and a SPAN-AVERAGE mass per metre.
    It is the right order and it is not the answer: a real wing tapers in both,
    and the two errors do not cancel. It is kept because it is transparent and
    because the ratio between it and a proper FE model is worth printing.
    """
    ys, w, sh, mo = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    spar = sd.spar_size(mo[0], sh[0])
    EI = sd.E_UD * spar["I"]
    m_per_m = pd.WING_STRUCT_MASS / B          # kg/m of span
    L = B / 2
    f1 = (1.875 ** 2) / (2 * math.pi) * math.sqrt(EI / (m_per_m * L ** 4))
    return f1, EI, m_per_m, spar


FLUTTER_NMODES = 8         # modes asked of flutter's FE solve; only the first
                           # bending mode is read, the rest classify it


def fe_wing_bending_freq():
    """
    `flutter`'s FE first wing BENDING frequency, READ from `flutter`, not retyped.

    ADJUDICATION. This module published a uniform-beam estimate; `flutter` builds
    a tapered coupled bending/torsion FE beam of the same wing and solves the
    generalised eigenproblem, and it owns wing modal frequencies for this package.
    Where the two disagree the FE model wins, so the number this file uses for the
    aeroservoelastic finding below is flutter's, imported. The import is deferred
    to call time to keep this module runnable — and its electrical, link and
    mission results unaffected — if `flutter` is absent or mid-edit; when it is,
    the beam estimate is used and the report says so in the same breath.
    """
    try:
        import fischer26m_flutter as fl
        ms, _ = fl.modes(FLUTTER_NMODES)
        bend = [m for m in ms if m["kind"] == "bending"]
        if not bend:
            return None, "flutter.modes() returned no bending mode"
        return bend[0]["f"], None
    except Exception as exc:                    # noqa: BLE001 - reported, not hidden
        return None, "%s: %s" % (type(exc).__name__, exc)


F_WING_1_BEAM, EI_WING, M_WING_PER_M, SPAR = wing_bending_freq()
F_WING_1_FE, F_WING_1_FE_ERR = fe_wing_bending_freq()
# The adjudicated number. Everything downstream — the structural sample rate, the
# notch requirement, the roll-loop cap and the compliance matrix — uses this one.
F_WING_1 = F_WING_1_BEAM if F_WING_1_FE is None else F_WING_1_FE
F_WING_1_SOURCE = ("this module's uniform-beam estimate (flutter unavailable)"
                   if F_WING_1_FE is None else "flutter's FE beam model")


def loop_rates():
    f_fast = max(F_ROLL, MODES["w_dr"] / (2 * math.pi),
                 max(MODES["sp"][t]["w"] for t in MODES["sp"]) / (2 * math.pi))
    f_bw = LOOP_BW_FACTOR * f_fast
    f_s_zoh = 180.0 * f_bw / ZOH_PHASE_BUDGET
    f_s_struct = 2.5 * F_WING_1
    return dict(f_fast=f_fast, f_bw=f_bw, f_s_zoh=f_s_zoh,
                f_s_struct=f_s_struct, f_s=max(f_s_zoh, f_s_struct))


LOOPS = loop_rates()


def ins_drift(t):
    """Free-inertial horizontal position error, small-angle Schuler-free form."""
    eps = math.radians(IMU_GYRO_BIAS_DEGH) / 3600.0        # rad/s
    ba = IMU_ACCEL_BIAS_MG * 1e-3 * G0                     # m/s^2
    return (G0 * eps * t ** 3) / 6.0 + 0.5 * ba * t * t


def ins_time_to(err):
    lo, hi = 0.0, 1e5
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if ins_drift(mid) < err:
            lo = mid
        else:
            hi = mid
    return lo


def avionics_report():
    print()
    print("=" * 88)
    print("5. AVIONICS ARCHITECTURE AND THE AUTOPILOT'S DERIVED DUTY")
    print("=" * 88)
    print("  ARCHITECTURE")
    print(f"    2 x flight-control computer, independently powered from the essential")
    print(f"      bus through separate converters (section 3), cross-monitoring")
    print(f"    2 x IMU/AHRS + 1 magnetometer + 1 air-data probe (heated, section 2)")
    print(f"    1 x GNSS receiver with a {4}-element CRPA")
    print(f"    {N_SERVO_TOTAL} actuators on {2} independent servo-bus segments"
          f" (elevator split across both)")
    print(f"    DETECTION: two channels detect a disagreement but cannot vote. This")
    print(f"    architecture is FAIL-PASSIVE, not fail-operational: on a mismatch it can")
    print(f"    identify that something is wrong and revert to a safe mode, but it cannot")
    print(f"    identify WHICH channel is wrong. Fail-operational needs a third channel or")
    print(f"    a dissimilar monitor. Section 6 decides whether the severity justifies it.")

    print(f"\n  THE AIRFRAME'S MODES — THIS MODULE'S ESTIMATES, pending a `dyn` module")
    print(f"    (inertias from layer 1 mass items: Ixx {INERTIA['Ixx']:.2f},"
          f" Iyy {INERTIA['Iyy']:.2f}, Izz {INERTIA['Izz']:.2f} kg.m^2)")
    print(f"    {'mode':<22}{'omega rad/s':>13}{'f Hz':>8}{'zeta':>8}   note")
    for tag in ("fwd CG", "aft CG"):
        m = MODES["sp"][tag]
        print(f"    {'short period, ' + tag:<22}{m['w']:13.3f}"
              f"{m['w']/(2*math.pi):8.3f}{m['z']:8.3f}   SM {m['sm']:.1%},"
              f" {'stable' if m['stable'] else 'DIVERGENT'}")
    print(f"    {'dutch roll':<22}{MODES['w_dr']:13.3f}"
          f"{MODES['w_dr']/(2*math.pi):8.3f}{MODES['z_dr']:8.3f}"
          f"   Cn_beta {MODES['cn_b']:+.4f}, Cn_r {MODES['cn_r']:+.4f} /rad")
    print(f"    {'phugoid':<22}{MODES['w_ph']:13.3f}"
          f"{MODES['w_ph']/(2*math.pi):8.3f}{MODES['z_ph']:8.3f}   ~sqrt(2)g/U0, 1/(sqrt2 L/D)")
    print(f"    {'roll subsidence':<22}{1/TAU_ROLL:13.3f}{F_ROLL:8.3f}{'-':>8}"
          f"   tau {TAU_ROLL*1000:.0f} ms — THE FASTEST MODE")
    dr = MODES["z_dr"] * MODES["w_dr"]
    print(f"\n    Against MIL-F-8785C Level 1 bands (the usual yardstick, applied here")
    print(f"    to a UAS that is not required to meet them):")
    print(f"      short period zeta 0.35-1.30 :"
          f" {min(MODES['sp'][t]['z'] for t in MODES['sp']):.2f}"
          f"-{max(MODES['sp'][t]['z'] for t in MODES['sp']):.2f}"
          f"  {'IN BAND' if all(0.35 <= MODES['sp'][t]['z'] <= 1.3 for t in MODES['sp']) else 'OUT OF BAND'}")
    print(f"      dutch roll zeta >= 0.08, zeta*omega >= 0.15 :"
          f" {MODES['z_dr']:.3f}, {dr:.3f}"
          f"  {'IN BAND' if MODES['z_dr'] >= 0.08 and dr >= 0.15 else 'OUT OF BAND'}")
    print(f"      phugoid zeta >= 0.04 : {MODES['z_ph']:.3f}"
          f"  {'IN BAND' if MODES['z_ph'] >= 0.04 else 'OUT OF BAND'}")

    print(f"\n  LOOP RATES, DERIVED FROM THOSE MODES")
    print(f"    fastest mode to control          {LOOPS['f_fast']:7.2f} Hz  (roll subsidence)")
    print(f"    closed-loop bandwidth needed     {LOOPS['f_bw']:7.2f} Hz"
          f"  (x{LOOP_BW_FACTOR:.0f})")
    print(f"    sample rate for <= {ZOH_PHASE_BUDGET:.0f} deg of ZOH lag"
          f" {LOOPS['f_s_zoh']:7.0f} Hz  (180*f/fs)")
    print(f"    sample rate to resolve the wing  {LOOPS['f_s_struct']:7.0f} Hz")
    print(f"    REQUIREMENT: inner-loop rate     {LOOPS['f_s']:7.0f} Hz minimum,"
          f" IMU output at or above it")
    print(f"\n    AND THE STRUCTURAL MODE SITS INSIDE THE CONTROL BANDWIDTH")
    print(f"    First wing bending — ADJUDICATED AGAINST `flutter`'s FE MODEL")
    print(f"      This module's uniform-beam estimate, on layer 2's actual spar:")
    print(f"        EI {EI_WING:,.0f} N.m^2 over a {B/2:.2f} m semi-span carrying"
          f" {M_WING_PER_M:.2f} kg/m")
    print(f"        Bernoulli-Euler cantilever, (beta L) = 1.875, SPAN-AVERAGE EI and")
    print(f"        mass/m               f1 = {F_WING_1_BEAM:.2f} Hz")
    if F_WING_1_FE is None:
        print(f"      `flutter` NOT AVAILABLE: {F_WING_1_FE_ERR}")
        print(f"        The number below is therefore this module's estimate, and the")
        print(f"        adjudication against the FE model is an OPEN action, not a result.")
    else:
        print(f"      `flutter`'s coupled bending/torsion FE beam, tapered properties,")
        print(f"      generalised eigenproblem   f1 = {F_WING_1_FE:.2f} Hz")
        print(f"        This module's estimate is"
              f" {F_WING_1_BEAM/F_WING_1_FE-1:+.1%} against it. The sign is what a")
        print(f"        span-average EI always gives on a tapered wing: averaging the")
        print(f"        stiffness overweights the outboard bays that carry least of the")
        print(f"        modal strain energy, so the uniform beam comes out STIFF.")
    print(f"      ADOPTED: f1 = {F_WING_1:.2f} Hz, from {F_WING_1_SOURCE}.")
    print(f"      `flutter` owns wing modal frequencies in this package; where this")
    print(f"      module and the FE model disagree the FE model wins, and every number")
    print(f"      below is re-stated against it rather than against"
          f" {F_WING_1_BEAM:.2f} Hz.")
    coupled = F_WING_1 < LOOPS["f_bw"]
    print(f"      control bandwidth {LOOPS['f_bw']:.2f} Hz vs f1 {F_WING_1:.2f} Hz ->"
          f" {'THE LOOP CAN DRIVE THE WING' if coupled else 'separated'}")
    if coupled:
        sep = LOOPS["f_bw"] / F_WING_1
        sep_beam = LOOPS["f_bw"] / F_WING_1_BEAM
        print(f"      THE ADJUDICATION MAKES THIS WORSE, NOT BETTER. The bandwidth now")
        print(f"      sits {sep:.2f}x above the mode, against {sep_beam:.2f}x on this")
        print(f"      module's own estimate — the wing is {1-F_WING_1/F_WING_1_BEAM:.1%}")
        print(f"      softer than this file published and deeper inside the loop.")
        print(f"      RE-STATED REQUIREMENT, against the FE number:")
        print(f"        either notch the rate feedback at {F_WING_1:.2f} Hz with at least")
        print(f"        {20*math.log10(LOOPS['f_bw']/F_WING_1)+12:.0f} dB of attenuation"
              f" (was {20*math.log10(LOOPS['f_bw']/F_WING_1_BEAM)+12:.0f} dB at"
              f" {F_WING_1_BEAM:.2f} Hz) and re-check the")
        print(f"        phase it costs at {LOOPS['f_bw']:.1f} Hz,")
        print(f"        or hold the roll loop below {F_WING_1/LOOP_BW_FACTOR:.2f} Hz"
              f" (was {F_WING_1_BEAM/LOOP_BW_FACTOR:.2f} Hz) and accept")
        print(f"        the slower roll response.")
        cap = F_WING_1 / LOOP_BW_FACTOR
        if cap < F_ROLL:
            print(f"        BUT the roll mode itself is {F_ROLL:.2f} Hz, and that cap"
                  f" is BELOW it by {1-cap/F_ROLL:.0%}.")
            print(f"        SO THE BANDWIDTH-LIMIT OPTION DOES NOT EXIST. A loop cannot")
            print(f"        control a {F_ROLL:.2f} Hz mode from {cap:.2f} Hz of"
                  f" bandwidth. THE NOTCH IS")
            print(f"        MANDATORY, not one of two alternatives, and it is the only")
            print(f"        remaining route. It was already true at"
                  f" {F_WING_1_BEAM:.2f} Hz ({1-F_WING_1_BEAM/LOOP_BW_FACTOR/F_ROLL:.0%}")
            print(f"        short); the FE number makes the shortfall"
                  f" {1-cap/F_ROLL:.0%} and removes any doubt.")
        else:
            print(f"        that cap leaves {cap/F_ROLL:.2f}x on the mode it has to"
                  f" control.")
        print(f"        The structural sample rate follows too:"
              f" {LOOPS['f_s_struct']:.0f} Hz to resolve the")
        print(f"        wing, against {2.5*F_WING_1_BEAM:.0f} Hz before. Neither governs —"
              f" the {LOOPS['f_s_zoh']:.0f} Hz")
        print(f"        ZOH-phase rate does — so the inner-loop REQUIREMENT of"
              f" {LOOPS['f_s']:.0f} Hz is unchanged.")
        print(f"      Layer 2 defers FLUTTER to a modal model; this is its powered")
        print(f"      cousin and it needs the same model, plus the actuator and sensor")
        print(f"      transfer functions. `flutter` now HAS that modal model, so the")
        print(f"      remaining gap is the actuator and sensor transfer functions and a")
        print(f"      GVT to confirm the FE frequencies — not the structural model.")
        print(f"      NOTE the sensitivity: f1 goes as sqrt(EI), so the number still")
        print(f"      moves with the spar. A strength-only cap instead of layer 2's")
        print(f"      crippling-driven one would put it lower and make this worse again.")

    print(f"\n  NAVIGATION ACCURACY — set by the store, not by the aircraft")
    print(f"    REQUIREMENT (ASSUMED pending a store specification): the carrier must")
    print(f"    place each store within {NAV_CEP_REQ:.0f} m of its release point, because")
    print(f"    beyond that the store's own acquisition has to search rather than see.")
    print(f"    GNSS gives that with two orders of magnitude to spare. The question is")
    print(f"    what happens when it is denied.")
    print(f"\n  GNSS-DENIED FALLBACK AND ITS DRIFT BUDGET")
    print(f"    IMU class: {IMU_GYRO_BIAS_DEGH:.1f} deg/h gyro bias,"
          f" {IMU_ACCEL_BIAS_MG:.1f} mg accel bias (tactical MEMS)")
    print(f"    free-inertial horizontal error e(t) = g*eps*t^3/6 + b*t^2/2")
    for t in (60, 300, 600, 1800):
        print(f"      t = {t:5.0f} s   error {ins_drift(t):10,.0f} m")
    t100 = ins_time_to(NAV_CEP_REQ)
    print(f"    time to exceed the {NAV_CEP_REQ:.0f} m requirement: {t100:.0f} s"
          f" = {t100/60:.1f} min")
    print(f"    mission duration is {MISSION['t_total_h']:.2f} h"
          f" ({MISSION['t_total']:,.0f} s), at which free inertial")
    print(f"    has drifted {ins_drift(MISSION['t_total'])/1000:,.0f} km — i.e. the number is")
    print(f"    meaningless, which is the point: PURE INERTIAL IS NOT A FALLBACK.")
    t_dr = NAV_CEP_REQ / WIND_UNCERTAINTY
    print(f"\n    Air-data dead reckoning is not one either. With"
          f" {WIND_UNCERTAINTY:.0f} m/s of unmodelled")
    print(f"    wind the position error grows at {WIND_UNCERTAINTY:.0f} m/s:"
          f" {NAV_CEP_REQ:.0f} m in {t_dr:.0f} s, and")
    print(f"    {WIND_UNCERTAINTY*MISSION['t_total']/1000:,.0f} km over the mission.")
    print(f"    The CRPA in the load table defends against JAMMING. It does nothing")
    print(f"    against denial or spoofing, and the drift budget above says the aircraft")
    print(f"    has {t100/60:.1f} minutes of navigation after GNSS is gone.")
    print(f"    REQUIREMENT: a terrain- or vision-referenced navigation aid with a")
    print(f"    BOUNDED (non-growing) position error, or an operating limitation that")
    print(f"    the aircraft turns for a recovery area within {t100/60:.0f} minutes of GNSS")
    print(f"    loss. One of those two must be chosen; at present neither is written down.")
    return MODES


# ══════════════════════════════════════════════════════ 6. FMECA
# Severity per MIL-STD-882E. I Catastrophic (loss of aircraft or worse),
# II Critical (mission lost, aircraft damaged), III Marginal, IV Negligible.
#
# Failure rates are ESTIMATES with a named basis, not demonstrated reliability.
# Two kinds appear: RATE modes (per 10^6 operating hours, converted to a
# per-mission probability over the computed mission time) and DEMAND modes
# (a probability per actuation — releases, cutters, mortars — which is the
# honest form for a one-shot device).
SEV_WEIGHT = {"I": 1.0, "II": 0.3, "III": 0.05, "IV": 0.005}
MISSION_H = MISSION["t_total_h"]


def _F(idn, sub, mode, cause, local, end, detect, sev, kind, val, n, basis, mit):
    if kind == "rate":
        p = 1 - math.exp(-val * n * MISSION_H / 1e6)
    else:
        p = 1 - (1 - val) ** n
    return dict(id=idn, sub=sub, mode=mode, cause=cause, local=local, end=end,
                detect=detect, sev=sev, kind=kind, val=val, n=n, p=p,
                crit=p * SEV_WEIGHT[sev], basis=basis, mit=mit)


def fmeca():
    return [
        _F("P1", "propulsion", "in-flight shutdown", "fuel, ignition, seizure, HFE cold start",
           "thrust lost", "glide; loss of aircraft if no recovery area within glide range",
           "rpm + EGT + fuel-flow monitor", "I", "rate", 1500.0, 1,
           "published small-UAS field data, ~1 IFSD per 700 flight hours",
           "recovery-area spacing <= glide range; dual ignition; fuel filtration"),
        _F("P2", "propulsion", "power loss / partial", "detonation, air-assist compressor",
           "reduced power", "unable to hold altitude; early recovery", "MAP + rpm",
           "II", "rate", 800.0, 1, "same source, degraded-power events",
           "ECU derate logic; publish a drift-down profile"),
        _F("P3", "propulsion", "fuel pump failure", "brush wear, debris, vapour lock",
           "fuel starvation", "as P1", "fuel pressure sensor", "I", "rate", 300.0, 1,
           "MIL-HDBK-217F class rate for a small brushless pump",
           "second pump in parallel on the essential bus (not currently fitted)"),
        _F("E1", "electrical", "alternator / regulator failure", "winding, rectifier, belt",
           "bus on battery", "battery endurance clock starts; loss if no recovery area in time",
           "bus voltage + charge current", "II", "rate", 200.0, 1,
           "MIL-HDBK-217F class rate, rotating machine plus rectifier",
           "battery sized in section 3; shed ladder; annunciate immediately"),
        _F("E2", "electrical", "battery / BMS failure", "cell, BMS FET, cold cell",
           "no backup power", "no essential-bus backup; loss if the alternator then fails",
           "cell voltage + temperature monitor", "II", "rate", 50.0, 1,
           "cell-level field data plus a BMS electronics allowance",
           "heater (section 2); pre-flight capacity test; two-string pack"),
        _F("E3", "electrical", "feeder open / chafe", "vibration, connector back-out",
           "one bus segment dead", "depends on segment; servo segment is Catastrophic",
           "current sense per feeder", "I", "rate", 100.0, 1,
           "connector-count-weighted MIL-HDBK-217F estimate",
           "two servo-bus segments; strain relief; no single connector on both"),
        _F("E4", "electrical", "DC/DC converter failure", "FET, capacitor, thermal",
           "one rail dead", "loss of the loads on that rail", "rail voltage monitor",
           "I", "rate", 150.0, 3, "class rate for a small isolated converter",
           "separate converters for FCC and servos, as in section 3"),
        _F("F1", "flight control", "servo jam", "gear tooth, debris, bearing",
           "surface locked", "controllable on the remaining axes if it is one aileron; "
           "Catastrophic if it is the rudder or both elevator halves",
           "position feedback vs command", "I", "rate", 300.0, N_SERVO_TOTAL,
           "high-cycle geared actuator, NPRD-class rate",
           "split elevator; servo is the mechanical fuse (section 1); jam detection"),
        _F("F2", "flight control", "servo runaway / hardover", "potentiometer, driver FET, "
           "loss of position feedback",
           "surface to a stop at full rate", "hardover to the stop; the load factor it "
           "commands is bounded by the surface authority, not by the autopilot",
           "position feedback vs command, rate limit", "I", "rate", 120.0, N_SERVO_TOTAL,
           "fraction of the actuator rate attributable to feedback and driver faults",
           "independent rate/position monitor with a power cut; travel stops"),
        _F("F3", "flight control", "FCC failure", "processor, memory, software",
           "one channel lost", "fail-passive revert; loss if both channels fail",
           "cross-channel compare + watchdog", "I", "rate", 500.0, 2,
           "COTS autopilot field data, order of magnitude",
           "second channel; dissimilar monitor would be needed for fail-operational"),
        _F("F4", "flight control", "IMU failure or drift", "MEMS, thermal, saturation",
           "attitude error", "fail-passive revert on disagreement", "2-way compare + air data",
           "II", "rate", 200.0, 2, "MEMS IMU class rate",
           "two IMUs; air-data and magnetometer cross-check"),
        _F("F5", "flight control", "air-data blockage / icing", "icing, insect, water",
           "airspeed invalid", "loss of the speed loop; stall or overspeed",
           "airspeed vs GNSS groundspeed + heater current", "I", "rate", 250.0, 1,
           "pitot blockage rate for a heated probe, general-aviation experience",
           f"heater computed in section 2 ({PROBE['total']:.0f} W); GNSS-speed fallback"),
        _F("N1", "navigation", "GNSS denied or spoofed", "jamming, spoofing, urban masking",
           "position invalid", f"only {ins_time_to(NAV_CEP_REQ)/60:.1f} min of usable inertial "
           "coasting (section 5); mission lost, aircraft at risk",
           "CRPA null monitor, RAIM, IMU/air-data residual", "II", "demand", 0.05, 1,
           "ASSUMED per-mission probability in a contested area — an operational "
           "input, not a hardware rate",
           "CRPA; terrain/vision aiding REQUIRED (section 5); turn-for-home timer"),
        _F("S1", "structure", "primary structure failure", "gust beyond design, "
           "manufacturing defect, fatigue at the shoe fitting",
           "wing or joint failure", "loss of aircraft", "none in flight",
           "I", "rate", 5.0, 1,
           "design-to-ultimate structure with an unqualified wet layup; ASSUMED "
           "order of magnitude pending the coupon programme layer 2 requires",
           f"layer 2 designs to {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g ultimate; fatigue coupons; NDI"),
        _F("S2", "structure", "control-surface hinge or horn failure", "bearing, bond, fatigue",
           "surface free or departed", "loss of that axis; Catastrophic on the elevator",
           "position feedback anomaly", "I", "rate", 20.0, 4,
           f"hinge line designed to the UL2.3 special factor {sd.SF_HINGE}; rate is a "
           "bonded-fitting estimate",
           "dual load path at each hinge; the servo is the fuse (section 1)"),
        _F("R1", "release", "store hangs up in the recess after a release command",
           "latch friction, ice, sway-pad binding, ejector misfire",
           "store retained, bay doors/latch in an unknown state",
           "asymmetric hung store changes trim and CG; landing with a live store",
           "latch position + weight-on-lug + store power monitor", "II", "demand",
           2.0e-3, pd.STORES_N,
           "ASSUMED per-release rate for an unqualified mechanism; ejection-release "
           "units in service are an order better, after qualification",
           "two independent release paths per bay; a jettison mode; re-test the "
           "latch cold and iced"),
        _F("R2", "release", "inadvertent release", "EMI on the firing line, software, "
           "arming logic",
           "store departs unbidden", "safety event on the ground track; CG step",
           "arming state + continuity monitor", "I", "demand", 1.0e-4, pd.STORES_N,
           "ASSUMED; the two-independent-events rule for inadvertent-release design",
           "safe/arm in series with a weight-off-launcher interlock; shielded "
           "firing lines; no release authority below an armed state"),
        _F("R3", "release", "asymmetric salvo", "one of a pair hangs",
           "lateral CG offset", "roll trim change; layer 1's CG sequence is invalidated",
           "release confirmation per bay", "III", "demand", 4.0e-3, 2,
           "pairwise combination of R1",
           "release singly and confirm; layer 1's aft-pair-first order"),
        _F("C1", "recovery", "reefing cutter no-fire", "initiator, firing circuit, "
           "insufficient all-fire current (section 3)",
           "canopy stays reefed", "descent rate far above design; airframe destroyed on impact",
           "continuity before flight; no in-flight detection", "I", "demand", 5.0e-4,
           1, "one-shot initiator with a redundant pair but a COMMON firing circuit — "
           "the common cause dominates, so redundancy does not divide it",
           "two independent firing circuits from two buses; wire gauge per section 3"),
        _F("C2", "recovery", "parachute fails to deploy or inflate", "mortar, bag, "
           "line dump, canopy damage",
           "no drag area", "loss of aircraft", "none — it is the last event of the flight",
           "I", "demand", 5.0e-3, 1,
           "published recovery-system reliabilities for small UAS parachutes, "
           "pre-qualification",
           "drop-test programme; a second mortar cartridge; layer 2's reefing design"),
        _F("C3", "recovery", "airbag fails to inflate", "inflator, bag, valve",
           "no energy absorption", f"impact at {6.0:.0f} m/s; airframe damage, not loss",
           "inflation pressure", "II", "demand", 1.0e-2, 1,
           "ASSUMED, inflator plus bag, pre-qualification",
           "layer 2 sizes the stroke; qualify the inflator cold"),
        _F("D1", "datalink", "C2 loss at maximum radius", "over-horizon, blockage in a "
           "bank, jamming",
           "no command path", "autonomous return required; mission lost", "link monitor + "
           "lost-link timer", "II", "demand", 0.02, 1,
           f"ASSUMED per-mission; the radio horizon is {D_HORIZON/1000:.0f} km against a "
           f"{RADIUS_KM:.0f} km radius (section 4)",
           "lost-link autonomy; relay or a CONOPS that stays inside the horizon"),
        _F("D2", "datalink", "video/payload downlink loss", "link budget short of the "
           "radius (section 4)",
           "no imagery", "mission objective lost, aircraft safe", "link monitor",
           "III", "demand", 0.35, 1,
           f"COMPUTED: the link closes at {LINK_RANGE['video/payload']/1000:.0f} km against "
           f"a {RADIUS_KM:.0f} km radius, so it is unavailable over the outer part of the leg",
           "bigger dish, lower rate, store-and-forward on the way back"),
    ]


FMECA = fmeca()


def _f(idn):
    return next(r for r in FMECA if r["id"] == idn)


def glide_exposure(n_recovery_areas=1):
    """
    Fraction of the mission spent beyond gliding distance of a recovery area.

    With ONE recovery area (the launch site) the aircraft is within glide only
    over the first and last {glide range} of the cruise leg. With areas spaced at
    the glide range along the route it is always within glide, which is exactly
    the planning constraint section 3 used to size the battery.
    """
    R = RADIUS_KM * 1000.0
    reach = GLIDE["range_m"] * n_recovery_areas
    f_within_leg = min(1.0, reach / R)
    # launch, climb and the recovery descent are at or near a recovery area by
    # definition; the cruise leg is partly covered; the terminal loiter sits at
    # the far point and is covered only if the chain of areas reaches it.
    t_beyond = (1.0 - f_within_leg) * MISSION["t_cruise"] \
        + (0.0 if reach >= R else PHASE_SECONDS["terminal"])
    return dict(f_beyond=t_beyond / MISSION["t_total"], t_beyond=t_beyond,
                reach=reach, f_within_leg=f_within_leg,
                n_needed=math.ceil(R / GLIDE["range_m"]))


EXPOSURE_1 = glide_exposure(1)
EXPOSURE_N = glide_exposure(EXPOSURE_1["n_needed"])


def fmeca_report():
    print()
    print("=" * 88)
    print("6. FMECA — MIL-STD-882E severity, over a"
          f" {MISSION_H:.2f} h mission")
    print("=" * 88)
    print("  Rates are ESTIMATES with a named basis. RATE modes are per 10^6 operating")
    print("  hours; DEMAND modes are per actuation, which is the honest form for a")
    print("  one-shot device. Criticality = per-mission probability x severity weight")
    print(f"  ({', '.join(f'{k}={v}' for k, v in SEV_WEIGHT.items())}).")
    print(f"\n  {'id':<4}{'subsystem':<15}{'failure mode':<36}{'sev':>4}"
          f"{'rate/demand':>14}{'P(miss)':>10}{'crit':>10}")
    for r in FMECA:
        rv = (f"{r['val']:.0f}/1e6h x{r['n']}" if r["kind"] == "rate"
              else f"{r['val']:.0e}/act x{r['n']}")
        print(f"  {r['id']:<4}{r['sub']:<15}{r['mode'][:35]:<36}{r['sev']:>4}"
              f"{rv:>14}{r['p']:10.2e}{r['crit']:10.2e}")
    print()
    for r in FMECA:
        print(f"  [{r['id']}] {r['sub'].upper()} — {r['mode']}")
        for lbl, txt in (("cause", r["cause"]), ("local", r["local"]),
                         ("end effect", r["end"]), ("detection", r["detect"]),
                         ("basis", r["basis"]), ("mitigation", r["mit"])):
            for i_, line in enumerate(_wrap(txt, 72)):
                print(f"        {lbl if i_ == 0 else '':<11}{line}")

    print(f"\n  ENGINE-OUT AT THE FAR POINT — the case the brief asks for, computed")
    print(f"    best glide L/D {GLIDE['ldmax']:.2f} (loaded, layer 1's own polar) at"
          f" CL {GLIDE['cl']:.2f}")
    print(f"    from {CRUISE_ALT:,.0f} m the aircraft glides {GLIDE['range_m']/1000:.1f} km"
          f" in {GLIDE['time_s']/60:.1f} min")
    print(f"    design radius (corrected) {RADIUS_KM:.0f} km")
    print(f"    DOES IT REACH A RECOVERY AREA? Only if one is within"
          f" {GLIDE['range_m']/1000:.1f} km.")
    print(f"      with ONE recovery area (the launch site):"
          f" {EXPOSURE_1['f_beyond']:.1%} of the mission is")
    print(f"        beyond glide — an engine failure in that window is a loss of aircraft")
    print(f"      to stay always within glide the route needs"
          f" {EXPOSURE_1['n_needed']} recovery areas at"
          f" {GLIDE['range_m']/1000:.0f} km spacing")
    print(f"      with that spacing the exposed fraction falls to"
          f" {EXPOSURE_N['f_beyond']:.1%}")
    print(f"    THIS IS A MISSION-PLANNING REQUIREMENT, not an airframe fix, and it is")
    print(f"    the same constraint that sized the battery in section 3. It is the")
    print(f"    single largest lever on loss-of-aircraft probability in section 7.")

    print(f"\n  RANKED BY CRITICALITY")
    print(f"    {'rank':<6}{'id':<5}{'mode':<44}{'crit':>10}")
    for i, r in enumerate(sorted(FMECA, key=lambda x: -x["crit"])[:8], 1):
        print(f"    {i:<6}{r['id']:<5}{r['mode'][:43]:<44}{r['crit']:10.2e}")
    return FMECA


# ═══════════════════════════ 7. RELIABILITY AND MISSION SUCCESS
BETA_CCF = 0.10             # common-cause beta factor for identical channels, ASSUMED
P_CRIT_SURFACE = 0.50       # share of hinge failures on a non-redundant axis, ASSUMED
P_CRIT_SERVO_JAM = 0.25     # share of servo jams that are unrecoverable, ASSUMED
MONITOR_COVERAGE = 0.90     # runaway detection and power-cut coverage, ASSUMED
P_AIRDATA_CRIT = 0.30       # share of air-data losses not saved by GNSS speed, ASSUMED
P_NAV_LOSS = 0.10           # share of GNSS denials that become loss of aircraft, ASSUMED


def _p_or(ps):
    """Exact union of independent events."""
    q = 1.0
    for p in ps:
        q *= (1 - p)
    return 1 - q


def _redundant(p_single, n=2, beta=BETA_CCF):
    """beta-factor model: independent coincidence plus a common-cause fraction."""
    return (1 - beta) * p_single ** n + beta * p_single


def fault_tree(n_areas=1):
    ex = glide_exposure(n_areas)["f_beyond"]
    p_fcc = 1 - math.exp(-_f("F3")["val"] * MISSION_H / 1e6)     # ONE channel
    p_conv = 1 - math.exp(-_f("E4")["val"] * MISSION_H / 1e6)    # ONE converter
    loa = [
        ("engine-out beyond glide of a recovery area",
         _p_or([_f("P1")["p"], _f("P3")["p"]]) * ex),
        ("alternator failure beyond battery reach", _f("E1")["p"] * ex),
        ("alternator AND battery both failed", _redundant(
            math.sqrt(_f("E1")["p"] * _f("E2")["p"]), 2)),
        ("primary structure failure", _f("S1")["p"]),
        ("hinge/horn failure on a non-redundant axis",
         _f("S2")["p"] * P_CRIT_SURFACE),
        ("servo jam, unrecoverable axis", _f("F1")["p"] * P_CRIT_SERVO_JAM),
        ("servo runaway not caught by the monitor",
         _f("F2")["p"] * (1 - MONITOR_COVERAGE)),
        ("both flight-control computers lost", _redundant(p_fcc, 2)),
        ("both servo-bus converters lost", _redundant(p_conv, 2)),
        ("feeder open on a non-redundant segment", _f("E3")["p"] * 0.30),
        ("air data lost and not covered by GNSS speed",
         _f("F5")["p"] * P_AIRDATA_CRIT),
        ("parachute fails to deploy or inflate", _f("C2")["p"]),
        ("reefing cutter no-fire", _f("C1")["p"]),
        ("GNSS denial ending in loss of aircraft", _f("N1")["p"] * P_NAV_LOSS),
    ]
    p_loa_exact = _p_or([p for _, p in loa])
    p_loa_rare = sum(p for _, p in loa)
    abort = [("loss of aircraft (all cut sets above)", p_loa_exact),
             ("partial power loss / early recovery", _f("P2")["p"]),
             ("alternator failure (mission terminated even if recovered)",
              _f("E1")["p"] * (1 - ex)),
             ("GNSS denied, aircraft recovered", _f("N1")["p"] * (1 - P_NAV_LOSS)),
             ("store hang-up", _f("R1")["p"]),
             ("asymmetric salvo", _f("R3")["p"]),
             ("C2 loss at maximum radius", _f("D1")["p"]),
             ("video/payload downlink unavailable", _f("D2")["p"]),
             ("IMU disagreement forcing a revert", _f("F4")["p"])]
    p_ab_exact = _p_or([p for _, p in abort])
    p_ab_rare = sum(p for _, p in abort)
    return dict(loa=loa, abort=abort, p_loa=p_loa_exact, p_loa_rare=p_loa_rare,
                p_abort=p_ab_exact, p_abort_rare=p_ab_rare, exposure=ex)


FT = fault_tree(1)
FT_N = fault_tree(EXPOSURE_1["n_needed"])


def reliability_report():
    print()
    print("=" * 88)
    print("7. RELIABILITY AND MISSION SUCCESS")
    print("=" * 88)
    print(f"  Mission {MISSION_H:.2f} h. Two top events: LOSS OF AIRCRAFT and MISSION")
    print(f"  ABORT. The tree is a flat OR of the cut sets below, each one an AND of")
    print(f"  a failure and the condition that makes it unrecoverable. Redundant pairs")
    print(f"  use a beta-factor common-cause model with beta = {BETA_CCF:.2f}, because a")
    print(f"  pure p^2 on two identical COTS channels is the classic way to publish a")
    print(f"  reliability that no fleet ever demonstrates.")
    print(f"\n  ASSUMPTIONS INSIDE THE TREE, NAMED")
    for tag, v in (("common-cause beta on identical channels", BETA_CCF),
                   ("share of hinge failures on a non-redundant axis", P_CRIT_SURFACE),
                   ("share of servo jams that are unrecoverable", P_CRIT_SERVO_JAM),
                   ("runaway-servo monitor coverage", MONITOR_COVERAGE),
                   ("air-data losses not saved by GNSS groundspeed", P_AIRDATA_CRIT),
                   ("GNSS denials that become loss of aircraft", P_NAV_LOSS)):
        print(f"    {tag:<52}{v:6.2f}")
    print(f"    exposure: fraction of the mission beyond glide of a recovery area"
          f"  {FT['exposure']:.3f}")

    for tag, rows, ex, rare in (("LOSS OF AIRCRAFT", FT["loa"], FT["p_loa"], FT["p_loa_rare"]),
                                ("MISSION ABORT", FT["abort"], FT["p_abort"], FT["p_abort_rare"])):
        print(f"\n  {tag}")
        print(f"    {'cut set':<52}{'P':>12}{'share':>9}")
        for n_, p in sorted(rows, key=lambda x: -x[1]):
            print(f"    {n_:<52}{p:12.3e}{p/rare:9.1%}")
        print(f"    {'EXACT UNION 1 - prod(1-p)':<52}{ex:12.3e}")
        print(f"    {'rare-event sum (upper bound)':<52}{rare:12.3e}"
              f"   {(rare-ex)/ex:+.2%} vs exact")
    print(f"\n  P(loss of aircraft)   {FT['p_loa']:.3e}"
          f"   = 1 in {1/FT['p_loa']:,.0f} sorties")
    print(f"  P(mission success)    {1-FT['p_abort']:.3f}"
          f"   = {1-FT['p_abort']:.1%}")

    print(f"\n  TOP THREE DRIVERS OF LOSS OF AIRCRAFT, AND WHAT MOVES EACH")
    top = sorted(FT["loa"], key=lambda x: -x[1])[:3]
    tests = {
        "engine-out beyond glide of a recovery area":
            "Nothing on the airframe. This is bought with MISSION PLANNING — "
            f"{EXPOSURE_1['n_needed']} recovery areas at {GLIDE['range_m']/1000:.0f} km "
            "spacing takes the exposure to zero (recomputed below). After that, an "
            "engine endurance/dyno programme on the actual HFE at the actual "
            "altitude and fuel, because the 1-per-700-hour rate is a class figure "
            "and this installation has never run.",
        "servo jam, unrecoverable axis":
            "Actuator life testing under the computed hinge moments and the "
            f"{F_ROLL:.1f} Hz duty of section 1, to failure, on the selected part — "
            "not a class figure. Then a jam-tolerance demonstration: fly the "
            "aircraft in the simulator with each surface locked at each deflection "
            "and record which are recoverable, which converts the ASSUMED "
            f"{P_CRIT_SERVO_JAM:.2f} share into a measured one.",
        "parachute fails to deploy or inflate":
            "A drop-test programme at the recovery mass and the reefed deployment "
            "layer 2 requires, enough repetitions to demonstrate the rate rather "
            "than assume it. This is the only cut set here whose probability is a "
            "published class figure for a device that has not been chosen yet.",
        "GNSS denial ending in loss of aircraft":
            "A terrain- or vision-referenced navigation aid, then a denied-"
            "environment flight test that measures the bounded error rather than "
            f"the {ins_time_to(NAV_CEP_REQ)/60:.1f} min of inertial coasting section 5 computes.",
        "both flight-control computers lost":
            "Not more redundancy — the beta-factor term dominates the p^2 term, so "
            "a third identical channel buys almost nothing. What moves it is "
            "DISSIMILARITY and a software-error rate that only a qualification "
            "programme produces.",
        "alternator failure beyond battery reach":
            "Alternator qualification at temperature and vibration, plus the same "
            "recovery-area spacing that fixes the engine-out case.",
    }
    for i, (n_, p) in enumerate(top, 1):
        print(f"    {i}. {n_}  ({p:.2e}, {p/FT['p_loa_rare']:.0%} of the total)")
        for line in _wrap(tests.get(n_, "no test identified"), 78):
            print(f"       {line}")

    print(f"\n  THE SAME TREE WITH {EXPOSURE_1['n_needed']} RECOVERY AREAS AT"
          f" {GLIDE['range_m']/1000:.0f} km SPACING")
    print(f"    exposure {FT['exposure']:.3f} -> {FT_N['exposure']:.3f}")
    print(f"    P(loss of aircraft) {FT['p_loa']:.3e} -> {FT_N['p_loa']:.3e}"
          f"   ({FT_N['p_loa']/FT['p_loa']-1:+.0%})")
    print(f"    P(mission success)  {1-FT['p_abort']:.3f} -> {1-FT_N['p_abort']:.3f}")
    print(f"    One planning rule is worth more than every piece of redundancy in this")
    print(f"    aircraft, and it costs nothing to implement. It is not written down in")
    print(f"    layers 1-2, and it is the single most valuable line in this module.")
    return FT


def _wrap(text, width):
    words, line, out = text.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    if line:
        out.append(line)
    return out


# ══════════════════════ 8. SAFETY AND AIRWORTHINESS ACCOUNTING
# The airworthiness basis is layer 2's: STANAG 4703 / AEP-83. Its factor names are
# imported, not restated, so that changing layer 2 changes this matrix.
# The quantitative safety objective below is ASSUMED: 4703 tailors the target to
# MTOW and operating environment, and layer 2 does not carry a number. 1e-3
# catastrophic events per flight hour is the figure commonly quoted for a light
# UAS operated over sparsely populated terrain, and it is used here so that the
# fault tree in section 7 has something to be compared against.
SAFETY_TARGET_PER_H = 1.0e-3

# Equipment inertial loads: every box in the load table is carried through the
# ultimate load factor layer 2 designs the airframe to.
EQUIP_MOUNTS = [("battery pack", None), ("PMU + regulators", PMU_MASS),
                ("harness (distributed)", None), ("RF mast cluster", None)]


def mount_loads():
    n_ult = sd.N_LIMIT_POS * sd.SF_ULT
    rf_mass = [m for n_, m, a, _ in pd.MASS_ITEMS if n_.startswith("comms")][0]
    rows = [("battery pack", BATT["pack_mass"]), ("PMU + regulators", PMU_MASS),
            ("harness (distributed)", HARNESS_MASS), ("RF mast cluster", rf_mass)]
    return n_ult, [(n_, m, m * n_ult * G0) for n_, m in rows]


def compliance_report():
    print()
    print("=" * 88)
    print("8. SAFETY AND AIRWORTHINESS ACCOUNTING — systems against layer 2's basis")
    print("=" * 88)
    print(f"  Basis: STANAG 4703 / AEP-83, as fixed in layer 2. Factors imported:")
    print(f"    SF_ULT {sd.SF_ULT}, SF_COMPOSITE_ATT {sd.SF_COMPOSITE_ATT},"
          f" SF_HINGE {sd.SF_HINGE},")
    print(f"    N_LIMIT_MANOEUVRE {sd.N_LIMIT_MANOEUVRE},"
          f" design limit {sd.N_LIMIT_POS:.2f} g, ultimate"
          f" {sd.N_LIMIT_POS*sd.SF_ULT:.2f} g")
    n_ult, rows = mount_loads()
    print(f"\n  EQUIPMENT MOUNT LOADS at {n_ult:.2f} g ultimate — the systems side of UL5.2/5.3")
    print(f"    {'item':<26}{'mass kg':>9}{'ultimate N':>12}")
    for n_, m, f in rows:
        print(f"    {n_:<26}{m:9.3f}{f:12.0f}")
    print(f"    A {BATT['pack_mass']:.2f} kg battery is a"
          f" {rows[0][2]:.0f} N inertial load on its tray. That is not a")
    print(f"    velcro strap, and the tray is a primary attachment under"
          f" SF_COMPOSITE_ATT {sd.SF_COMPOSITE_ATT}")
    print(f"    if it is bonded — {rows[0][2]*sd.SF_COMPOSITE_ATT:.0f} N.")

    per_h = FT["p_loa"] / MISSION_H
    per_h_n = FT_N["p_loa"] / MISSION_H
    print(f"\n  QUANTITATIVE SAFETY OBJECTIVE")
    print(f"    ASSUMED objective (see the note in the source): "
          f"{SAFETY_TARGET_PER_H:.0e} catastrophic /flight hour")
    print(f"    computed, baseline (1 recovery area)  {per_h:.2e} /h"
          f"  = {per_h/SAFETY_TARGET_PER_H:.1f}x the objective — DOES NOT COMPLY")
    print(f"    computed, {EXPOSURE_1['n_needed']} recovery areas"
          f"            {per_h_n:.2e} /h"
          f"  = {per_h_n/SAFETY_TARGET_PER_H:.1f}x —"
          f" {'COMPLIES' if per_h_n <= SAFETY_TARGET_PER_H else 'STILL DOES NOT COMPLY'}")
    print(f"    The gap is not closed by the planning rule alone. Section 7 says what")
    print(f"    else has to move, and in what order.")

    matrix = [
        ("UL2.1  design speeds used for systems loads",
         f"hinge moments and actuator selection computed at Vd = {V_D:.1f} m/s (section 1)",
         "ANALYSIS ONLY"),
        (f"UL2.3  ultimate factor {sd.SF_ULT} on equipment attachments",
         f"mount loads at {n_ult:.2f} g computed above; trays and brackets not yet drawn",
         "OPEN"),
        (f"UL2.3  special factor {sd.SF_HINGE} on control-surface hinges",
         "hinge/horn ultimate loads computed in section 1; the servo is deliberately "
         "the weaker element",
         "ANALYSIS ONLY"),
        (f"UL2.3  composite-attachment factor {sd.SF_COMPOSITE_ATT}",
         "applied above to the battery tray and mast bases if bonded",
         "OPEN"),
        ("UL5.2 / UL5.3  equipment survives the design load factors",
         f"inertial loads computed at {n_ult:.2f} g; no shaker or static test",
         "OPEN"),
        ("Electrical power adequate in every flight phase",
         f"COMPUTED in section 2: the terminal phase is short by "
         f"{-PHASE_LOAD['terminal']['margin']:.0f} W on layer 1's {pd.ENG_ELEC_W:.0f} W; "
         f"requirement is a {ALT_REQ_MARGIN:.0f} W alternator",
         "DOES NOT COMPLY"),
        ("Independent essential bus with battery backup",
         f"architecture in section 3; {BATT['pack_wh']:.0f} Wh pack sized to "
         f"{BATT['t_total']/60:.0f} min of essential load",
         "ANALYSIS ONLY"),
        ("Circuit protection on every feeder",
         f"fuse ratings at {PROTECTION_FACTOR:.1f}x continuous, tabulated in section 3",
         "ANALYSIS ONLY"),
        ("Wire sized for current, length and voltage drop",
         f"section 3, {VDROP_FRAC:.0%} steady and {TRANSIENT_DROP_LIMIT:.0%} transient, "
         "MIL-W-5088 bundled ampacity",
         "ANALYSIS ONLY"),
        ("Initiator circuits deliver all-fire current",
         "section 3: the recovery initiator feeder is sized by the firing transient, "
         "not by the monitoring current",
         "ANALYSIS ONLY"),
        ("Inadvertent store release prevented by two independent events",
         "safe/arm in series with a launch interlock (FMECA R2); logic not designed",
         "OPEN"),
        ("Flight termination / lost-link behaviour",
         "NOT DESIGNED. No flight-termination system exists anywhere in layers 1-3, "
         f"and section 4 shows the aircraft operating {max(0.0,(RADIUS_KM*1000-D_HORIZON)/1000):.0f} km "
         "beyond line of sight at the layer-1 radius",
         "OPEN"),
        ("Environmental qualification "
         f"{pd.ENG_TMIN:.0f} to +{pd.ENG_TMAX:.0f} C",
         f"battery heater computed for the {pd.ENG_TMIN:.0f} C soak (section 2); "
         "nothing else qualified",
         "OPEN"),
        ("EMC / EMI, lightning, HIRF",
         "NOT ADDRESSED in this module. A %.0f W dorsal jammer sharing a mast cluster "
         "with the GNSS antenna is an EMC case, not a detail" % EW_TX_W,
         "OPEN"),
        ("Software assurance level allocation",
         "NOT ADDRESSED. The FMECA classes several flight-control functions "
         "Catastrophic, which is what drives the level",
         "OPEN"),
        ("Recovery system reliability demonstrated",
         f"FMECA C2 carries a class figure of {_f('C2')['val']:.0e} per deployment; "
         "layer 2 requires a reefed canopy that has not been designed",
         "OPEN"),
        ("Aeroservoelastic stability",
         f"section 5: first wing bending {F_WING_1:.2f} Hz ({F_WING_1_SOURCE}) sits "
         f"inside the {LOOPS['f_bw']:.1f} Hz control bandwidth; notch or bandwidth "
         "limit required",
         "OPEN"),
        ("Quantitative safety objective",
         f"fault tree in section 7: {per_h:.1e} /h baseline, {per_h_n:.1e} /h with the "
         "planning rule",
         "DOES NOT COMPLY"),
    ]
    print(f"\n  COMPLIANCE MATRIX")
    print(f"    {'requirement':<52}{'status':<18}")
    for req, moc, st in matrix:
        print(f"    {req:<52}{st:<18}")
        for line in _wrap("means: " + moc, 74):
            print(f"        {line}")
    n_open = sum(1 for _, _, s_ in matrix if s_ == "OPEN")
    n_bad = sum(1 for _, _, s_ in matrix if s_ == "DOES NOT COMPLY")
    n_an = sum(1 for _, _, s_ in matrix if s_ == "ANALYSIS ONLY")
    print(f"\n    {len(matrix)} requirements: {n_an} analysis only, {n_open} open,"
          f" {n_bad} do not comply. NONE is")
    print(f"    'complied' — no systems test of any kind has been run on this aircraft,")
    print(f"    and analysis is not compliance.")
    return matrix


# ════════════════════════════════════════════════ UPSTREAM FINDINGS
# House rule 8: layers 1 and 2 are not edited. Defects found in them are reported
# here with the file, the line and the corrected number.
def upstream_report():
    print()
    print("=" * 88)
    print("UPSTREAM FINDING — defects in layers 1 and 2, reported not patched")
    print("=" * 88)

    print("\n  [U1] fischer26m_pd.py, performance_report(), 'ELECTRICAL' block (~line 587)")
    print("       The three-item load list (75 + 74 + 12 = 161 W) and the 133 W surge are")
    print("       decimal literals inside a print statement. Nothing downstream can import")
    print("       them, and both halves of the comparison are wrong:")
    print(f"         load    161 W asserted   vs {PHASE_LOAD['terminal']['total']:.0f} W"
          f" computed in the terminal phase")
    print(f"         supply  {pd.ENG_ELEC_W:.0f} W assumed constant vs"
          f" {GEN['recovery']['gen_w']:.0f}-{GEN['launch']['gen_w']:.0f} W across the phases")
    print(f"       CORRECTED: the alternator requirement is {ALT_REQ_MARGIN:.0f} W at"
          f" {pd.ENG_RPM} rpm, not {pd.ENG_ELEC_W:.0f} W.")

    print("\n  [U2] fischer26m_pd.py, performance_report(), 'RANGE' block (~line 555)")
    print("       The Breguet range charges the crankshaft for propeller power only. The")
    print("       electrical load is made by the same engine and does not appear.")
    r = alternator_range_penalty()
    print(f"         published radius  {MISSION['radius_km']:6.1f} km")
    print(f"         with {r['p_shaft_elec']:.0f} W of alternator shaft load"
          f"   {r['radius_km']:6.1f} km   ({r['radius_km']/MISSION['radius_km']-1:+.1%})")
    print(f"       CORRECTED: design radius {r['radius_km']:.0f} km. This is the largest")
    print(f"       single correction this module makes to a published layer-1 figure.")

    print("\n  [U3] fischer26m_sd.py, separation(), line 707:  depth = 0.18")
    print("       Layer 1 DEFINES the recess depth from the store it defines:")
    print(f"         pd.RECESS_DEPTH = STORE_BURY x STORE_H ="
          f" {pd.STORE_BURY:.2f} x {pd.STORE_H:.2f} = {pd.RECESS_DEPTH:.3f} m")
    print(f"       and layer 1's own docstring names 0.18 m as the DISCREDITED asserted")
    print(f"       value that the store definition replaced. Layer 2 then hardcodes it.")
    print(f"       Effect: the emergence fraction reaches 1.0 after"
          f" {pd.RECESS_DEPTH*1000:.0f} mm of drop, not")
    print(f"       {180:.0f} mm — the store leaves the cavity"
          f" {1 - pd.RECESS_DEPTH/0.18:.0%} sooner, so local q, drag and the")
    print(f"       nose-down moment all rise earlier than section 8 of layer 2 reports.")
    print(f"       The tumble finding survives; its timing does not.")
    print(f"       CORRECTED: depth = pd.RECESS_DEPTH = {pd.RECESS_DEPTH:.3f} m.")

    print("\n  [U4] fischer26m_sd.py, line 336:  MIN_PLY = 0.25e-3  'typical prepreg'")
    print("       Line 161 sets MIN_PLY = MIN_PLY_WET"
          f" ({sd.MIN_PLY_WET*1000:.2f} mm) because the operator's")
    print("       constraint rules out prepreg. Line 336 silently overwrites it with the")
    print(f"       prepreg value, and MIN_PLY ends up {sd.MIN_PLY*1000:.2f} mm at import time.")
    t_cap = SPAR["A_cap"] / SPAR["width"]
    print(f"       Effect on the published ply count for a {t_cap*1000:.2f} mm cap:")
    print(f"         as printed, {t_cap/sd.MIN_PLY:.0f} plies at {sd.MIN_PLY*1000:.2f} mm")
    print(f"         as intended, {t_cap/sd.MIN_PLY_WET:.0f} plies at"
          f" {sd.MIN_PLY_WET*1000:.2f} mm")
    print(f"       CORRECTED: delete line 336. The wet-layup ply is"
          f" {sd.MIN_PLY_WET/sd.MIN_PLY-1:.0%} thicker and the")
    print(f"       laminate is {t_cap/sd.MIN_PLY - t_cap/sd.MIN_PLY_WET:.0f} plies fewer,"
          f" which is a layup-schedule difference, not a")
    print(f"       rounding difference. Neither number is wrong on its own; the file")
    print(f"       contains both and prints the one it argued against.")
    print("\n  None of these files has been modified by this module.")


# ═══════════════════════════════════════════════════════ assumptions
ASSUMPTIONS = [
    ("Ch_alpha -0.25 /rad, Ch_delta -0.45 /rad",
     "ASSUMED middles of the DATCOM/Roskam band for a plain unsealed flap. Every "
     "actuator in section 1 scales linearly with Ch_delta; a sealed, balanced "
     "hinge halves them. Needs a hinge-moment measurement or a panel-method run."),
    ("servo class figures (torque, stall current, speed)",
     "published CLASS figures for HV digital servos, not a selected part. The "
     "load table's servo line and the harness gauge both follow from them."),
    ("servo deflection amplitude and activity fraction per phase",
     "ASSUMED — no autopilot exists to measure them. The load table is linear in "
     "both, and they are printed in the source so the sensitivity is visible."),
    ("ECU + ignition + air-assist 40 W",
     "ASSUMED. The air-assisted direct-injection compressor dominates and is "
     "specific to the chosen HFE; the manufacturer's installation data would "
     "replace it. It is the largest single item on the essential bus."),
    ("alternator output proportional to rpm, ALT_ETA 0.55",
     "ASSUMED PM-alternator behaviour and chain efficiency. The derate is the "
     "mechanism behind the phase shortfall, so it deserves a bench test."),
    ("EW payload 130 W at 50% duty",
     "layer 1's performance_report names a 133 W dorsal jammer surge; the duty "
     "cycle is ASSUMED. There is no EW payload specification anywhere."),
    ("cell 3.4 Ah / 50 mOhm / 48 g, pack overhead 1.35, DoD 0.80",
     "class figures for a high-energy 18650. The sag check in section 3 is the "
     "part most sensitive to the internal resistance."),
    ("antenna gains 2 dBi airborne omni / 6 dBi patch, 15 and 24 dBi ground",
     "ASSUMED installed gains. Installed patterns on a composite airframe with a "
     "mast cluster need a range measurement; the 4 dB blockage term in the fade "
     "margin is standing in for that measurement."),
    ("fade margin 10 dB, built from four named parts",
     "each part ASSUMED. The airframe-blockage term is the one that a pattern "
     "measurement would replace with a real number."),
    ("rain rate 25 mm/h, ITU-R P.838 coefficients at 1.35 and 5.8 GHz",
     "cited method, ASSUMED rain rate. Only the C-band link is sensitive to it."),
    ("moments of inertia Ixx/Iyy/Izz",
     "COMPUTED from layer 1's mass items, but layer 1 gives x-arms only, so the "
     "vertical spread is an ASSUMED 0.10 m rms. Ixx sets the roll mode, which "
     "sets the actuator bandwidth and hence the aeroservoelastic finding."),
    ("first wing bending frequency",
     "NOT ASSUMED AND NOT THIS MODULE'S ANY MORE. It is IMPORTED from "
     "`flutter`'s FE beam model, which owns wing modal frequencies for this "
     "package. This module's own uniform-beam estimate is retained and printed "
     "beside it only to show the size and sign of the error a span-average EI "
     "makes. Both are analysis; a GVT is the only honest source and section 5 "
     "states it as the requirement."),
    ("MIL-F-8785C handling bands applied to a UAS",
     "used as a yardstick only; STANAG 4703 does not impose them."),
    ("failure rates in the FMECA",
     "order-of-magnitude estimates in the MIL-HDBK-217F / NPRD tradition plus "
     "published small-UAS field losses. Each row names its own basis. They are "
     "not demonstrated reliability and no number in section 7 should be quoted "
     "as one."),
    ("fault-tree conditional factors (beta 0.10, jam 0.25, coverage 0.90, "
     "air-data 0.30, nav 0.10)",
     "ASSUMED. They are printed in section 7 precisely so that a reviewer can "
     "move them and watch the answer move."),
    ("quantitative safety objective 1e-3 catastrophic per flight hour",
     "ASSUMED. STANAG 4703 tailors the objective to MTOW and overflown "
     "population and layer 2 does not carry a number; without one the fault tree "
     "has nothing to be compared against."),
    ("navigation requirement 100 m at release",
     "ASSUMED pending a store specification. It is the number that makes the "
     "GNSS-denied drift budget mean anything."),
]


# ═══════════════════════════════════════════════════════ selfcheck
def selfcheck():
    """Internal consistency. Any failure must stop the file loudly."""
    # --- 1. the load table sums to what the report prints
    for ph in PHASE_NAMES:
        conv = sum(it[3][ph] for it in ITEMS if it[1] in CONVERTED_GROUPS)
        nat = sum(it[3][ph] for it in ITEMS if it[1] in NATIVE_GROUPS)
        tot = conv + nat + conv * (1 / DCDC_ETA - 1)
        assert abs(tot - PHASE_LOAD[ph]["total"]) < 1e-9, ("load sum", ph)
        assert ESSENTIAL_LOAD[ph] <= PHASE_LOAD[ph]["total"] + 1e-9, ("essential", ph)
        assert abs(PHASE_LOAD[ph]["margin"]
                   - (GEN[ph]["gen_w"] - PHASE_LOAD[ph]["total"])) < 1e-9
    # every group is classified exactly once
    for it in ITEMS:
        assert (it[1] in CONVERTED_GROUPS) != (it[1] in NATIVE_GROUPS), it[0]

    # --- 2. mission fuel split closes on layer 1's tank
    m = MISSION
    assert abs((FUEL_START + m["f_climb"] + m["f_loiter"] + m["f_reserve"]
                + m["f_cruise"]) - pd.FUEL_MASS) < 1e-9, "fuel split"
    assert m["f_cruise"] > 0 and RADIUS_KM < RADIUS_KM_L1

    # --- 3. the link budget inverts: the computed range reproduces zero margin
    for r in RADIOS:
        d = LINK_RANGE[r["tag"]]
        assert d > 0
        assert abs(link_budget(r, d)["margin"]) < 0.02, ("link inverts", r["tag"])
        assert link_budget(r, d * 1.10)["margin"] < 0 < link_budget(r, d * 0.90)["margin"]
        # free-space loss is monotonic in range
        assert link_budget(r, 2 * d)["fspl"] > link_budget(r, d)["fspl"]
        # zero-range limit: no rain path, no gas path
        assert rain_loss(r["f"], 0.0)[0] == 0.0 and gas_loss(r["f"], 0.0) == 0.0

    # --- 4. battery energy equals the integrated load it was sized from
    b = BATT
    e_int = (ESSENTIAL_LOAD["cruise"] * b["t_transit"]
             + ESSENTIAL_LOAD["recovery"] * b["t_recovery"]) * BATT_DESIGN_FACTOR
    assert abs(b["e_j"] - e_int) < 1e-6, "battery energy balance"
    assert abs(b["e_wh"] - b["e_j"] / 3600) < 1e-9
    assert b["pack_wh"] * DOD_USABLE >= b["e_wh"] - 1e-9, "pack too small"
    assert abs(heater_w(b["pack_mass"])
               - [it[3]["cruise"] for it in ITEMS
                  if it[0] == "battery heater"][0]) < 1e-9, "heater not converged"
    assert heater_w(0.0) == 0.0, "zero-mass heater"

    # --- 5. fault tree: bounded, and cut-set vs direct agree
    for tree in (FT, FT_N):
        for _, p in tree["loa"] + tree["abort"]:
            assert 0.0 <= p <= 1.0, "probability out of range"
        for key, rare in (("p_loa", "p_loa_rare"), ("p_abort", "p_abort_rare")):
            assert 0.0 <= tree[key] <= 1.0
            assert tree[key] <= tree[rare] + 1e-12, "union exceeds rare-event bound"
            assert tree[key] >= max(p for _, p in tree["loa" if key == "p_loa"
                                                    else "abort"]) - 1e-12
        assert abs(tree["p_loa"] - _p_or([p for _, p in tree["loa"]])) < 1e-15
    assert FT_N["p_loa"] < FT["p_loa"], "more recovery areas must not make it worse"
    for r in FMECA:
        assert 0.0 <= r["p"] <= 1.0 and r["sev"] in SEV_WEIGHT
    assert _redundant(0.0) == 0.0 and abs(_redundant(1.0) - 1.0) < 1e-12
    assert _p_or([]) == 0.0 and abs(_p_or([1.0]) - 1.0) < 1e-12

    # --- 6. limiting cases and sign conventions
    assert hinge_moment(SURFACES[0], 0.0, delta=0.2, alpha=0.0) == 0.0, "q=0 hinge"
    assert hinge_moment(SURFACES[0], V_D, delta=0.0, alpha=0.0) == 0.0, "no deflection"
    h2 = hinge_moment(SURFACES[0], 2 * V_D, delta=0.2, alpha=0.0)
    h1 = hinge_moment(SURFACES[0], V_D, delta=0.2, alpha=0.0)
    assert abs(h2 / h1 - 4.0) < 1e-9, "hinge moment must go as V^2"
    assert ins_drift(0.0) == 0.0 and ins_drift(10) < ins_drift(20)
    assert radio_horizon(0.0, 0.0)[0] == 0.0, "zero-height horizon"
    assert CL_P < 0.0, "roll damping must be negative"
    assert MODES["cn_b"] > 0.0, "directional stability must be positive"
    for t in MODES["sp"]:
        assert MODES["sp"][t]["cm_a"] < 0.0, ("Cm_alpha sign", t)
        assert MODES["sp"][t]["z"] > 0.0, ("short-period damping", t)
    assert MODES["z_dr"] > 0.0 and MODES["z_ph"] > 0.0
    # inertia identities: Izz is the in-plane pair, and the three share jz2
    I = INERTIA
    assert abs(I["Izz"] - (I["jx2"] + I["jy2"])) < 1e-9
    assert abs((I["Ixx"] + I["Iyy"] - I["Izz"]) - 2 * I["jz2"]) < 1e-9
    assert I["Ixx"] > 0 and I["Iyy"] > 0 and I["Izz"] > 0
    # a symmetric aircraft with the stores removed must be lighter and no heavier in x
    assert inertias(0.0, False)["m"] < I["m"]

    # --- 7. wire sizing behaves
    for n in AWG_SIZES[:-1]:
        assert awg_area(n) < awg_area(n - 2), "AWG area must grow as gauge falls"
    assert abs(awg_area(10) * 1e6 - 5.261) < 0.02, "AWG10 must be 5.26 mm^2"
    for name, v, iw, it_, l, w in HARNESS_ROWS:
        assert w["drop_frac"] <= VDROP_FRAC + 1e-9, ("steady drop", name)
        assert w["drop_t_frac"] <= TRANSIENT_DROP_LIMIT + 1e-9, ("transient drop", name)
        assert AMPACITY_BUNDLED[w["awg"]] >= iw - 1e-9, ("ampacity", name)
        assert w["mass"] > 0
    assert HARNESS_MASS_28 < HARNESS_MASS, "higher distribution voltage must be lighter"

    # --- 8. generator derate is bounded and monotone in power
    for ph in PHASE_NAMES:
        g = GEN[ph]
        assert 0.0 < g["n_frac"] <= 1.0 and g["gen_w"] <= pd.ENG_ELEC_W + 1e-9
        assert abs(g["gen_w"] - pd.ENG_ELEC_W * g["n_frac"]) < 1e-9
    assert GEN["launch"]["gen_w"] >= GEN["cruise"]["gen_w"] >= GEN["recovery"]["gen_w"]

    # --- 9. servo bookkeeping: a split surface halves the per-servo torque
    el = [r for r in SERVOS if r["surf"]["name"] == "elevator"][0]
    assert abs(el["T_req"] - SERVO_TORQUE_MARGIN * el["H"] / 2) < 1e-12
    for r in SERVOS:
        assert r["cls"] is not None and r["cls"][1] >= r["T_req"] - 1e-12
        assert r["hinge_ult"] > r["H"]
    assert abs(SERVO_STALL_W - sum(r["n"] * r["cls"][3] * r["cls"][2]
                                   for r in SERVOS)) < 1e-9

    # --- 10. exposure: enough recovery areas removes the engine-out exposure
    assert glide_exposure(EXPOSURE_1["n_needed"])["f_beyond"] == 0.0
    assert glide_exposure(1)["f_beyond"] > 0.0
    assert GLIDE["range_m"] > 0 and GLIDE["sink"] > 0
    assert abs(GLIDE["range_m"] - GLIDE["ldmax"] * CRUISE_ALT) < 1e-6

    # --- 11. the adjudicated wing-bending frequency
    #         The number this module PUBLISHES must be the one it USES: nothing
    #         downstream may quietly keep the superseded beam estimate.
    assert F_WING_1_BEAM > 0.0, "the uniform-beam estimate must be positive"
    assert F_WING_1 == (F_WING_1_BEAM if F_WING_1_FE is None else F_WING_1_FE), (
        "the adopted wing bending frequency is neither the FE number nor the "
        "fallback")
    if F_WING_1_FE is not None:
        assert F_WING_1_FE < F_WING_1_BEAM, (
            "the span-average uniform beam has stopped coming out stiffer than "
            "the tapered FE model — one of the two has changed and the "
            "adjudication text no longer describes them",
            F_WING_1_BEAM, F_WING_1_FE)
        assert abs(LOOPS["f_s_struct"] - 2.5 * F_WING_1) < 1e-9, (
            "the structural sample rate is not derived from the adopted "
            "frequency")
    # the aeroservoelastic finding is a consequence, not an input: it must follow
    # from the two numbers rather than being asserted anywhere
    assert (F_WING_1 < LOOPS["f_bw"]) == (LOOPS["f_bw"] / F_WING_1 > 1.0)
    return True


def main():
    surfaces_report()
    load_report()
    battery_report()
    datalink_report()
    avionics_report()
    fmeca_report()
    reliability_report()
    compliance_report()
    upstream_report()
    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        for line in _wrap(why, 80):
            print(f"      {line}")
    print()
    print("=" * 88)
    print("NOT IN THIS MODULE — what a systems CDR still needs")
    print("=" * 88)
    for x in ("wiring diagrams, connector schedule, separation and shielding scheme",
              "EMC/EMI, lightning and HIRF analysis and test — with a dorsal jammer "
              "sharing a mast with the GNSS antenna this is not optional",
              "software assurance level allocation and a system safety assessment "
              "to the standard's process, not just its numbers",
              "a flight-termination system, which does not exist in any layer",
              "environmental qualification of every box across layer 1's "
              f"{pd.ENG_TMIN:.0f} to +{pd.ENG_TMAX:.0f} C range, plus vibration to the "
              "engine's order",
              "measured installed antenna patterns, which is what the 4 dB blockage "
              "term in the fade margin is standing in for",
              "an alternator bench test: the rpm derate is the mechanism behind the "
              "phase shortfall and it is currently an assumption",
              "actuator life test at the computed hinge moments — servo jam is the "
              "largest flight-control cut set in the fault tree",
              "a parachute drop-test programme and a terrain- or vision-referenced "
              "navigation aid, which are the second and third drivers of loss of "
              "aircraft",
              "a dedicated dynamics module: the RIGID-BODY modes in section 5 are "
              "still this module's own estimates, and the aeroservoelastic finding "
              "depends on them through the roll subsidence that sets the bandwidth. "
              "The STRUCTURAL half of that finding is no longer open: the first wing "
              "bending frequency is `flutter`'s FE value, imported"):
        for i, line in enumerate(_wrap(x, 82)):
            print(f"  {'-' if i == 0 else ' '} {line}")
    print()
    selfcheck()
    print("selfcheck: PASS")


if __name__ == "__main__":
    main()
