#!/usr/bin/env python3
"""
Fischer 26E — ARDUPLANE PARAMETERS, SITL FLIGHT MODEL AND FLIGHT-CODE HOOKS
==========================================================================

Turns the package into something an ArduPlane autopilot can load: a parameter
file whose every line is derived from a module of this package (or is an
ArduPilot fact, cited to its source file), the aircraft's flight model as data
for ArduPilot's software-in-the-loop simulator, two Lua scripts for the two
behaviours ArduPlane does not have, and a mission that flies the design sortie.

Target: ArduPlane **Plane-4.7.1** (ArduPilot tag of that name, commit dbe7921).
Every parameter name below was checked against the parameter list that build
publishes; every unit conversion against the controller source it feeds.

WHAT THIS IS
------------
* `out/ardupilot/fischer26e.param` — ArduPlane parameters (Mission Planner /
  MAVProxy format, `NAME,VALUE`), each with the module and symbol it came from.
* `out/ardupilot/fischer26e_model.json` — the flight model the SITL physics
  backend (`ardupilot/sim26e.py`) flies: mass, inertia tensor, the stability and
  control derivatives `dyn` publishes about the design cruise, `prop`'s cruise
  and static thrust, the rail, the canopy, the servos.
* `out/ardupilot/fischer26e_recovery.lua`, `fischer26e_icing.lua`.
* `out/ardupilot/fischer26e_sortie.waypoints` — the design sortie.

HOW THE GAINS MAP
-----------------
`fcs` designs a successive-closure law in physical units: surface radians per
rad/s of rate error, rad/s of rate per rad of attitude error, scheduled on
q_ref/q. ArduPlane's rate controller (APM_Control/AP_FW_Controller.cpp,
_get_rate_out) runs an AC_PID on rate in radians with target and measurement
pre-multiplied by scaler^2, scaler = SCALING_SPEED / EAS, and returns notional
degrees of surface where 45 is full throw. So a physical rate gain K maps to

    P = K x 45 / delta_max_deg          at EAS = SCALING_SPEED,

and the scaler^2 reproduces `fcs`'s q_ref/q schedule exactly when SCALING_SPEED
is the EAS of `fcs.Q_REF`. The attitude loops map to the time constants
(RLL2SRV_TCONST = 1/K_phi, PTCH2SRV_TCONST = 1/K_theta). `fcs`'s law has no rate
feed-forward, so the FF terms are zero; ArduPlane's own AUTOTUNE would add them
in flight. Where ArduPlane's structure differs from `fcs`'s the difference is
stated next to the parameter, and the SITL run is what checks the result.

WHAT THIS IS NOT
----------------
Not a substitute for a ground test, a hardware-in-the-loop run or an AUTOTUNE
flight. The SITL model is rigid (no wing or boom mode: the notches are carried,
their effect on a flexible airframe is not exercised), linear about cruise up to
the stall, and flies the derivatives `dyn` computed, not measured ones. Servo
directions, PWM end points, sensor types and the RC map depend on the hardware
and are NOT set here.
"""
import json
import math
import os
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_dyn as dyn
import fischer26e_fcs as fcs
import fischer26e_prop as prop
import fischer26e_rec as rec
import fischer26e_ops as ops
import fischer26e_sys as sysm
import fischer26e_nav as nav
import fischer26e_modes as modes

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out", "ardupilot")
DEG = dyn.DEG
G0 = pd.G0
LISTING_W = 92

# ───────────────────────────────── ArduPilot facts (CITED, Plane-4.7.1 source)
ARDU_TAG = "Plane-4.7.1"
AP_FULL_SCALE_DEG = 45.0      # notional degrees = full surface throw: AP_FW_Controller.cpp
#                               _get_rate_out(), constrain_float(out * 100, -4500, 4500)
AP_YAW_HP_OMEGA = 0.2         # rad/s, yaw-damper rate washout: AP_YawController.cpp
#                               ("Use a cut-off frequency of omega = 0.2 rad/sec")
SERVO_FN = dict(aileron=4, elevator=19, throttle=70, rudder=21, parachute_release=27)
#                               SRV_Channel.h k_aileron=4, k_elevator=19, k_throttle=70,
#                               k_rudder=21, k_parachute_release=27
CHUTE_TYPE_SERVO = 10         # AP_Parachute.cpp @Values 0:Relay, 10:Servo
FS_ACTION = dict(rtl=1, parachute=5)  # Plane.h enum Failsafe_Action
FILTER_TYPE_NOTCH = 1         # AP_Filter_params.cpp @Values 1:Notch Filter
L1_DAMPING_DEFAULT = 0.75     # AP_L1_Control.cpp NAVL1_DAMPING default


def ap_notch_q(f_hz, q_param):
    """ArduPilot's internal biquad Q for a FILTn notch of parameter Q
    (NotchFilter.cpp calculate_A_and_Q, fed bandwidth = f / Q by
    AP_NotchFilter_params::setup_notch_filter). None if the filter would not
    initialise (centre <= half the bandwidth)."""
    bw = f_hz / q_param
    if f_hz <= 0.5 * bw:
        return None
    octaves = math.log2(f_hz / (f_hz - bw / 2.0)) * 2.0
    return math.sqrt(2.0 ** octaves) / (2.0 ** octaves - 1.0)


def solve_notch_param(f_hz, q_internal):
    """The FILTn_NOTCH_Q that gives ArduPilot's biquad the continuous notch
    `fcs` designed: Q_internal = 1 / (2 zeta_p). Bisection: the internal Q falls
    monotonically as the parameter falls towards 0.5."""
    lo, hi = 0.5 + 1e-9, 50.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if ap_notch_q(f_hz, mid) < q_internal:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ──────────────────────────────────────────── the aircraft as fcs designed it
G = fcs.GAINS
W = fcs.W_TARGET
DL = dyn.MODES[0][0]["dl"]                 # design cruise, full fit
DLAT = dyn.MODES[0][0]["dlat"]
INERTIA = dyn.INERTIA_BY_FIT[0][1]
DA_MAX_DEG, DE_MAX_DEG, DR_MAX_DEG = sd.DA_MAX, sd.DE_MAX, sd.DR_MAX

SCALING_SPEED = math.sqrt(2.0 * fcs.Q_REF / pd.RHO_SL)      # m/s EAS of fcs's schedule datum


def rate_gain(K_phys, dmax_deg):
    """fcs surface-rad per rad/s -> ArduPlane AC_PID gain at scaler = 1."""
    return K_phys * AP_FULL_SCALE_DEG / dmax_deg


RLL_P = rate_gain(G["K_p"], DA_MAX_DEG)
W_I_ROLL = W["phi"] / fcs.N_INT            # rad/s, PI zero by fcs's own rule (crossover / N_INT)
RLL_I = RLL_P * W_I_ROLL
PTCH_P = rate_gain(G["K_q"], DE_MAX_DEG)
PTCH_I = rate_gain(G["K_q"] * G["w_ith"], DE_MAX_DEG)   # fcs's attitude integrator, moved to the rate loop
RLL_TCONST = 1.0 / G["K_phi"]
PTCH_TCONST = 1.0 / G["K_th"]
YAW_DAMP = rate_gain(G["K_r"], DR_MAX_DEG)
KFF_RDDRMIX = -(DLAT["Cn_da"] * DA_MAX_DEG) / (DLAT["Cn_dr"] * DR_MAX_DEG)

# airspeeds (EAS, as ArduPlane uses them)
V_STALL_EAS = pd.stall_speed(pd.MTOW, pd.RHO_SL)
V_MIN_EAS = pd.CAT_EXIT_V_FACTOR * V_STALL_EAS              # the package's minimum controlled speed
V_CRUISE_EAS = pd.V_CRUISE_EAS
V_MAX_EAS = sd.V_CMAX
N_TURN_AT_CRUISE = (V_CRUISE_EAS / V_MIN_EAS) ** 2          # load factor that brings cruise to V_min
ROLL_LIMIT_DEG = math.floor(math.degrees(math.acos(1.0 / N_TURN_AT_CRUISE)))

# trim about the design cruise: sd's trim gives the wing alpha and the elevator
_TR = sd.trim(DL["cg"], V=pd.V_CRUISE_DESIGN, rho=pd.RHO_CR)
ALPHA_WING_TRIM_DEG = _TR[3]
DE_TRIM_DEG = _TR[2]                                         # sd sign: + trailing edge down
ALPHA_BODY_TRIM = math.radians(ALPHA_WING_TRIM_DEG - pd.INCIDENCE)


def alpha_body_at(CL):
    """Body angle of attack (rad) for a lift coefficient, dyn's linear slope about trim."""
    return ALPHA_BODY_TRIM + (CL - DL["CL"]) / DL["CL_a"]


PITCH_MARGIN_DEG = 5.0        # deg added to the computed climb and dive attitudes — ASSUMED, transient room
LC_SL = pd.launch_case(h=0.0)
GAMMA_CLIMB_MAX = math.asin(LC_SL["grad"])                   # rad, WOT at 1.2 Vs, sea level
CL_V_MIN = pd.CLMAX_3D / pd.CAT_EXIT_V_FACTOR ** 2
THETA_CLIMB_DEG = math.degrees(GAMMA_CLIMB_MAX + alpha_body_at(CL_V_MIN))
PTCH_LIM_MAX = math.ceil(THETA_CLIMB_DEG + PITCH_MARGIN_DEG)
CL_V_MAX = pd.MTOW * G0 / (0.5 * pd.RHO_SL * V_MAX_EAS ** 2 * pd.S_REF)
GAMMA_DIVE = -pd.DESCENT["gamma_top"]                         # rad, the idle glide at V_Cmax from station (rev 6: derived from the polar; rev 4 had asin(4 m/s / V_max EAS))
THETA_DIVE_DEG = math.degrees(GAMMA_DIVE + alpha_body_at(CL_V_MAX))
PTCH_LIM_MIN = math.floor(THETA_DIVE_DEG - PITCH_MARGIN_DEG)



def wot_climb_angle(h, dT, V_eas):
    """Steady WOT climb angle (rad) at an EAS, field (h, dT): pd's shaft power
    available x pd's climb prop efficiency / V against pd's polar."""
    rho, _T, mu = pd.isa(h, dT)
    V = V_eas * math.sqrt(pd.RHO_SL / rho)
    T = pd.shaft_power_available(V, rho) * pd.ETA_PROP_CLIMB / V
    CD0, k, _e, _p = pd.drag_polar(V, rho, mu)
    CL = pd.MTOW * G0 / (0.5 * rho * V * V * pd.S_REF)
    D = 0.5 * rho * V * V * pd.S_REF * (CD0 + k * CL * CL)
    return math.asin((T - D) / (pd.MTOW * G0))


# ArduPilot's own guidance for TECS_PITCH_MAX (AP_TECS.cpp @Description): the
# angle the aircraft climbs at AIRSPEED_CRUISE and THR_MAX. The first SITL run
# flew without it: TECS held 12.4 deg on the takeoff climb at 12.5 m/s EAS,
# under the 12.8 m/s stall speed (26E-ARDUPILOT.md, run 1).
THETA_WOT_CRUISE_SL = math.degrees(wot_climb_angle(0.0, 0.0, V_CRUISE_EAS) + ALPHA_BODY_TRIM)
TECS_PITCH_MAX = math.ceil(THETA_WOT_CRUISE_SL)
THETA_WOT_CRUISE_CORNER = math.degrees(wot_climb_angle(pd.FIELD_ELEV_MAX, pd.DT_HOT, V_CRUISE_EAS) + ALPHA_BODY_TRIM)

DESCENT_CMD_EAS = float(math.floor(V_MAX_EAS))              # m/s EAS: the descent leg's DO_CHANGE_SPEED (AIRSPEED_MAX, an integer parameter)
# the book flies V_Cmax exactly; the autopilot flies its integer floor, a little slower: what that does to the glide
_DSC_CMD = pd.descent_glide(pd.MTOW, pd.S_REF, pd.FIELD_ELEV_DESIGN, pd.H_AGL_DESIGN, 0.0,
                            v_cruise_tas=pd.MISSION["V"], rho_top=pd.RHO_CR, v_eas=DESCENT_CMD_EAS)
T_DESCENT_CMD_S = _DSC_CMD["t_s"]                            # s, the descent at the commanded integer speed (vs pd.MISSION['t_desc'])

# TECS
TECS_CLMB_MAX = fcs.CLIMB_DESIGN["roc"]                      # WOT at the 3,700 m station: the lowest in normal ops
TECS_SINK_MIN = pd.V_CRUISE_DESIGN / pd.LD_CRUISE            # idle glide at the design cruise
TECS_SINK_MAX = pd.DESCENT["rate_top"]                          # m/s, the sink of the V_Cmax idle glide at the station (its deepest): TECS must be allowed it
TECS_TIME_CONST = 1.0 / W["h"]                               # fcs's altitude-loop crossover

# throttle: the SITL model and the ESC both treat throttle as a fraction of the
# shaft power available at (V, rho) — ASSUMED linearisation of the ESC command
P_AVAIL_CRUISE = pd.shaft_power_available(pd.V_CRUISE_DESIGN, pd.RHO_CR)
TRIM_THROTTLE = 100.0 * prop.P_SHAFT_CRUISE_W / P_AVAIL_CRUISE

# navigation: L1 natural frequency = sqrt(2) pi / (damping x period) set to fcs's track crossover
NAVL1_PERIOD = math.sqrt(2.0) * math.pi / (L1_DAMPING_DEFAULT * W["chi"])
LOITER_BANK_FRAC = 0.5        # loiter at half the bank limit, the rest for wind — ASSUMED
WP_LOITER_RAD = pd.V_CRUISE_DESIGN ** 2 / (G0 * math.tan(math.radians(LOITER_BANK_FRAC * ROLL_LIMIT_DEG)))
RLL_RMAX = math.degrees(-DLAT["Cl_da"] * math.radians(DA_MAX_DEG) / DLAT["Cl_p"]
                        * 2.0 * V_MIN_EAS / pd.B_SPAN)       # deg/s full-aileron steady roll at V_min (SL)

# notches: fcs's sets, (wn, zeta_z, zeta_p)
_NR = fcs.NOTCH_SET_ROLL[0]
_NP = fcs.NOTCH_SET_PITCH[0]


def notch_params(n):
    wn, zz, zp = n
    f = wn / (2.0 * math.pi)
    return dict(f=f, q=solve_notch_param(f, 1.0 / (2.0 * zp)), att=20.0 * math.log10(zp / zz),
                q_internal=1.0 / (2.0 * zp))


NOTCH_ROLL = notch_params(_NR)
NOTCH_PITCH = notch_params(_NP)
NOTCH_PITCH_DROPPED = fcs.NOTCH_SET_PITCH[1:]               # one error-notch slot per axis in AC_PID

# loop rate: sys's 17.5 ms transport budget (IMU + frame + servo pulse) does not
# fit a 50 Hz frame (20 ms on its own); 100 Hz leaves 7.5 ms for IMU and pulse
SCHED_LOOP_RATE = 100
assert 1.0 / SCHED_LOOP_RATE < sysm.T_DELAY_S < 1.0 / 50

# battery
CELL = pd.BASELINE_CELL
CAPACITY_MAH = pd.PACK["P"] * CELL["Ah"] * 1000.0
V_NOM = pd.V_BUS_NOM
RESERVE_OF_USABLE = pd.RESERVE_FRAC / (1.0 + pd.RESERVE_FRAC)   # pd: t = (E/(1+r) - ...) / P
CRT_MAH = CAPACITY_MAH * (1.0 - pd.DOD_USABLE) + CAPACITY_MAH * pd.DOD_USABLE * RESERVE_OF_USABLE
RTL_ALLOW_S = 600.0           # s at cruise power: the rev 4-7 return-leg allowance — SUPERSEDED (rev 8) by nav's
#                               rally leg; kept only as the figure nav compares against (nav.RTL_ALLOW_S_ARDU)
E_RALLY_WH = nav.E_RALLY_WH   # Wh, the station-to-rally leg at nav's design range into its worst headwind (rev 8)
LOW_MAH = CRT_MAH + (pd.MISSION["E_desc"] + E_RALLY_WH) / V_NOM * 1000.0

# recovery
RTL_ALTITUDE = rec.H_DEPLOY_NOM
CHUTE_DELAY_MS = rec.T_SEQ * 1000.0
CRT_SINK_MARGIN = 1.25        # x the deepest commanded descent before an upset is declared — ASSUMED
V_MAX_TAS_STATION = V_MAX_EAS * math.sqrt(pd.RHO_SL / pd.RHO_CR)
CHUTE_CRT_SINK = CRT_SINK_MARGIN * V_MAX_TAS_STATION * math.sin(math.radians(-PTCH_LIM_MIN))
assert pd.DESCENT["rate_top"] < CHUTE_CRT_SINK

# launch
LC_COLD = pd.launch_case(h=0.0, dT=pd.DT_COLD_GROUND)        # densest field: lowest rail acceleration
MINACC_FRAC = 0.5             # throttle-on threshold as a fraction of the lowest mean rail accel — ASSUMED
TKOFF_THR_MINACC = MINACC_FRAC * LC_COLD["a_g"] * G0
TKOFF_PITCH_DEG = math.floor(THETA_WOT_CRUISE_CORNER)       # minimum takeoff pitch every field can hold at cruise speed

# icing: fcs's floor (R-ENV-7) for the Lua script
V_ICE_FLOOR_EAS = fcs.V_ICE_FLOOR_EAS


# ───────────────────────────────────────────────────────────── parameter table
def params():
    """(name, value, format, source) in the order they are written."""
    n_r, n_p = NOTCH_ROLL, NOTCH_PITCH
    rows = [
        ("SCHED_LOOP_RATE", SCHED_LOOP_RATE, "d", "sys.T_DELAY_S 17.5 ms > a 20 ms frame; 100 Hz fits it"),
        ("INS_GYRO_FILTER", fcs.F_GYRO_LPF_HZ, ".0f", "fcs.F_GYRO_LPF_HZ (the lag fcs's margins include)"),
        ("SCALING_SPEED", SCALING_SPEED, ".2f", "EAS of fcs.Q_REF: scaler^2 = fcs's q_ref/q schedule"),
        # roll
        ("RLL_RATE_P", RLL_P, ".4f", f"fcs K_p {G['K_p']:.4f} rad/(rad/s) x 45 / sd.DA_MAX"),
        ("RLL_RATE_I", RLL_I, ".4f", f"P x fcs W_phi/N_INT ({W_I_ROLL:.3f} rad/s): ADDED, fcs has no roll integrator"),
        ("RLL_RATE_D", 0.0, ".4f", "fcs law has no rate derivative"),
        ("RLL_RATE_FF", 0.0, ".4f", "fcs law has no feed-forward; AUTOTUNE adds it in flight"),
        ("RLL2SRV_TCONST", RLL_TCONST, ".4f", f"1 / fcs K_phi {G['K_phi']:.4f}"),
        ("RLL2SRV_RMAX", RLL_RMAX, ".0f", "full-aileron steady roll rate at AIRSPEED_MIN (dyn Cl_da, Cl_p)"),
        ("RLL_RATE_NEF", 1, "d", "roll-rate error notch = FILT1 (fcs NOTCH_SET_ROLL, wing mode)"),
        ("FILT1_TYPE", FILTER_TYPE_NOTCH, "d", "notch"),
        ("FILT1_NOTCH_FREQ", n_r["f"], ".3f", "fcs NOTCH_SET_ROLL centre (flutter's wing mode)"),
        ("FILT1_NOTCH_Q", n_r["q"], ".4f", f"gives ArduPilot's biquad Q {n_r['q_internal']:.3f} = 1/(2 zeta_p)"),
        ("FILT1_NOTCH_ATT", n_r["att"], ".1f", "20 log10(zeta_p/zeta_z), fcs depth"),
        # pitch
        ("PTCH_RATE_P", PTCH_P, ".4f", f"fcs K_q {G['K_q']:.4f} x 45 / sd.DE_MAX"),
        ("PTCH_RATE_I", PTCH_I, ".4f", f"fcs K_q x w_ith ({G['w_ith']:.4f}): fcs's attitude integrator on the rate loop"),
        ("PTCH_RATE_D", 0.0, ".4f", "fcs law has no rate derivative"),
        ("PTCH_RATE_FF", 0.0, ".4f", "fcs law has no feed-forward"),
        ("PTCH2SRV_TCONST", PTCH_TCONST, ".4f", f"1 / fcs K_theta {G['K_th']:.4f}"),
        ("PTCH_RATE_NEF", 2, "d", "pitch-rate error notch = FILT2 (fcs NOTCH_SET_PITCH, tail mode)"),
        ("FILT2_TYPE", FILTER_TYPE_NOTCH, "d", "notch"),
        ("FILT2_NOTCH_FREQ", n_p["f"], ".3f", "fcs NOTCH_SET_PITCH[0] centre (tail heave on the booms)"),
        ("FILT2_NOTCH_Q", n_p["q"], ".4f", f"gives ArduPilot's biquad Q {n_p['q_internal']:.3f}"),
        ("FILT2_NOTCH_ATT", n_p["att"], ".1f", "fcs depth"),
        # yaw
        ("YAW2SRV_DAMP", YAW_DAMP, ".4f", f"fcs K_r {G['K_r']:.4f} x 45 / sd.DR_MAX (washout 5 s here vs fcs 1 s)"),
        ("YAW2SRV_INT", 0.0, ".2f", "fcs has no sideslip integrator"),
        ("YAW2SRV_SLIP", 0.0, ".2f", "fcs has no sideslip loop"),
        ("KFF_RDDRMIX", KFF_RDDRMIX, ".3f", "-Cn_da DA_MAX / (Cn_dr DR_MAX), dyn: cancels adverse yaw"),
        # speeds, limits
        ("ARSPD_USE", 1, "d", "the aircraft cruises at 1.3 Vs: airspeed is mandatory"),
        ("AIRSPEED_STALL", V_STALL_EAS, ".2f", "pd.stall_speed(MTOW, rho_SL), EAS"),
        ("AIRSPEED_MIN", math.ceil(V_MIN_EAS), "d", f"pd.CAT_EXIT_V_FACTOR x Vs = {V_MIN_EAS:.2f} EAS, UP (integer param)"),
        ("AIRSPEED_CRUISE", V_CRUISE_EAS, ".2f", "pd.V_CRUISE_EAS (1.3 Vs)"),
        ("AIRSPEED_MAX", math.floor(V_MAX_EAS), "d", f"sd.V_CMAX = {V_MAX_EAS:.2f} EAS, DOWN (integer param)"),
        ("STALL_PREVENTION", 1, "d", "cruise is 8% above V_min"),
        ("ROLL_LIMIT_DEG", ROLL_LIMIT_DEG, "d", "bank at which cruise speed reaches AIRSPEED_MIN x sqrt(n)"),
        ("PTCH_LIM_MAX_DEG", PTCH_LIM_MAX, "d", f"WOT climb at 1.2 Vs, SL: {THETA_CLIMB_DEG:.1f} deg + margin"),
        ("PTCH_LIM_MIN_DEG", PTCH_LIM_MIN, "d", f"TECS_SINK_MAX at V_max: {THETA_DIVE_DEG:.1f} deg - margin"),
        # energy
        ("TECS_PITCH_MAX", TECS_PITCH_MAX, "d", f"WOT climb at AIRSPEED_CRUISE, sea level: {THETA_WOT_CRUISE_SL:.1f} deg (ArduPilot's rule)"),
        ("TECS_CLMB_MAX", TECS_CLMB_MAX, ".2f", "fcs.CLIMB_DESIGN roc, WOT at the 3,700 m station"),
        ("TECS_SINK_MIN", TECS_SINK_MIN, ".2f", "pd: V_cruise / (L/D) at cruise"),
        ("TECS_SINK_MAX", TECS_SINK_MAX, ".2f", "pd.DESCENT['rate_top']: the V_Cmax idle glide from the station, derived from the polar (rev 6)"),
        ("TECS_TIME_CONST", TECS_TIME_CONST, ".2f", "1 / fcs altitude-loop crossover"),
        ("TRIM_THROTTLE", TRIM_THROTTLE, ".0f", "prop cruise shaft power / pd shaft power available at cruise"),
        ("THR_MAX", 100, "d", "R-PD-MOTOR rating is continuous"),
        # navigation
        ("NAVL1_PERIOD", NAVL1_PERIOD, ".1f", "L1 natural frequency = fcs track crossover"),
        ("WP_LOITER_RAD", WP_LOITER_RAD, ".0f", "cruise TAS at half the bank limit"),
        ("RTL_ALTITUDE", RTL_ALTITUDE, ".0f", "rec.H_DEPLOY_NOM: the rally loiter (mission's last leg, or an RTL) is at the deployment height"),
        # launch
        ("TKOFF_THR_MINACC", TKOFF_THR_MINACC, ".1f", "half the lowest mean rail acceleration (cold sea-level field)"),
        ("TKOFF_THR_DELAY", 0, "d", "pd.launch_case puts the motor at full power on the rail"),
        # recovery
        ("CHUTE_ENABLED", 1, "d", "the aircraft lands under its canopy"),
        ("CHUTE_TYPE", CHUTE_TYPE_SERVO, "d", "servo-fired release"),
        ("CHUTE_DELAY_MS", CHUTE_DELAY_MS, ".0f", "rec.T_SEQ: motor braked, prop folded, hatch off"),
        ("CHUTE_ALT_MIN", 0, "d", "a partial canopy beats none below rec's floor (FHA): no inhibit"),
        ("CHUTE_CRT_SINK", CHUTE_CRT_SINK, ".1f", "1.25 x the steepest commanded descent at V_max (station)"),
        # battery
        ("BATT_CAPACITY", CAPACITY_MAH, ".0f", "pd.PACK P x cell Ah"),
        ("BATT_CRT_MAH", CRT_MAH, ".0f", "unusable (1-DOD) + pd's reserve r/(1+r) of usable"),
        ("BATT_LOW_MAH", LOW_MAH, ".0f", f"critical + glide-down + nav's rally leg ({E_RALLY_WH:.0f} Wh, {nav.RALLY_RANGE_DESIGN_M/1e3:.0f} km into {nav.W_TRANSIT_CASES[-1]:.0f} m/s)"),
        ("BATT_FS_LOW_ACT", FS_ACTION["rtl"], "d", "RTL resolves to the RALLY point (RALLY_TOTAL 1), never home: arrives at the deployment height"),
        ("BATT_FS_CRT_ACT", FS_ACTION["parachute"], "d", "reserve gone: canopy where it is, not an impact"),
        # outputs
        ("SERVO1_FUNCTION", SERVO_FN["aileron"], "d", "left aileron"),
        ("SERVO2_FUNCTION", SERVO_FN["elevator"], "d", "elevator"),
        ("SERVO3_FUNCTION", SERVO_FN["throttle"], "d", "pusher ESC"),
        ("SERVO4_FUNCTION", SERVO_FN["rudder"], "d", "left fin rudder"),
        ("SERVO5_FUNCTION", SERVO_FN["aileron"], "d", "right aileron"),
        ("SERVO6_FUNCTION", SERVO_FN["rudder"], "d", "right fin rudder"),
        ("SERVO7_FUNCTION", SERVO_FN["parachute_release"], "d", "recovery sequencer trigger"),
        # scripting
        ("SCR_ENABLE", 1, "d", "fischer26e_recovery.lua, fischer26e_icing.lua"),
        ("SCR_USER1", 1, "d", "1 = recovery script may release the canopy at the rally loiter"),
        ("SCR_USER2", 0, "d", "1 = icing declared (R-ENV-7): raises the speed floor"),
        # rev 8: the denial policy (nav section 8): no RTL on link loss, rally point, external-nav EKF sources
    ] + list(nav.ARDU_POLICY_ROWS) + list(modes.MODE_ROWS)   # rev 8: modes, fence, arming, RC-less operation
    return rows


PARAMS = params()


# ─────────────────────────────────────────────────────────────── flight model
def model():
    """Everything the SITL physics backend needs, as plain numbers."""
    ppc = dyn.power_pitch_coupling(0)
    LC_FIELD = pd.launch_case(h=pd.FIELD_ELEV_DESIGN)
    # prop thrust: actuator disc with a profile efficiency that runs from the
    # static value (prop's static thrust) to the cruise value (prop's BEMT)
    A_disc = math.pi * (pd.PROP_D / 2.0) ** 2
    P_static = pd.shaft_power_available(0.0, pd.RHO_SL)
    eta_x_static = (prop.T_STATIC_SL_N / (2.0 * pd.RHO_SL * A_disc) ** (1.0 / 3.0)) ** 1.5 / P_static
    D_cr = DL["CD"] * DL["q"] * pd.S_REF
    v_i_cr = -pd.V_CRUISE_DESIGN / 2 + math.sqrt(pd.V_CRUISE_DESIGN ** 2 / 4 + D_cr / (2 * pd.RHO_CR * A_disc))
    eta_ideal_cr = pd.V_CRUISE_DESIGN / (pd.V_CRUISE_DESIGN + v_i_cr)
    eta_x_cruise = prop.ETA_PROP_CRUISE_BEMT / eta_ideal_cr
    shaft_table = [(rho, pd.MOTOR_POWER_FACTOR * p) for rho, p in pd.SHAFT_WOT_TABLE]
    stage_t = [0.0]
    for d in rec.SCHEDULE["delays"]:
        stage_t.append(stage_t[-1] + d)
    m = dict(
        source=f"fischer26e_ardu.py on the package as built; ArduPlane {ARDU_TAG}",
        mass=pd.MTOW,
        inertia=dict(Ixx=INERTIA["Ixx"], Iyy=INERTIA["Iyy"], Izz=INERTIA["Izz"], Ixz=INERTIA["Ixz"]),
        S=pd.S_REF, b=pd.B_SPAN, c=pd.MAC,
        trim=dict(CL=DL["CL"], alpha_body=ALPHA_BODY_TRIM, de=math.radians(DE_TRIM_DEG)),
        CLmax=pd.CLMAX_3D,
        long=dict(CD0=DL["CD0"], k=DL["k"], CL_a=DL["CL_a"], CL_q=DL["CL_q"], CL_ad=DL["CL_ad"],
                  CL_de=DL["CL_de"], Cm_a=DL["Cm_a"], Cm_q=DL["Cm_q"], Cm_ad=DL["Cm_ad"], Cm_de=DL["Cm_de"]),
        lat={k: DLAT[k] for k in ("Cy_b", "Cy_p", "Cy_r", "Cy_dr", "Cl_b", "Cl_p", "Cl_r", "Cl_da", "Cl_dr",
                                  "Cn_b", "Cn_p", "Cn_r", "Cn_da", "Cn_dr")},
        surfaces=dict(da_max=math.radians(DA_MAX_DEG), de_max=math.radians(DE_MAX_DEG),
                      dr_max=math.radians(DR_MAX_DEG),
                      bw_hz=fcs.SERVO_BW_HZ, zeta=fcs.SERVO_ZETA, delay_s=fcs.T_DELAY_S,
                      rate_max=dict(a=math.radians(fcs.SERVO_RATE["aileron"]),
                                    e=math.radians(fcs.SERVO_RATE["elevator"]),
                                    r=math.radians(fcs.SERVO_RATE["rudder"]))),
        prop=dict(D=pd.PROP_D, shaft_wot=shaft_table, eta_x_static=eta_x_static, eta_x_cruise=eta_x_cruise,
                  V_cruise=pd.V_CRUISE_DESIGN, dz_thrust=ppc["dz"], tau_thrust=fcs.TAU_THRUST),
        elec=dict(eta_drive=pd.ETA_M_CRUISE_CITED * pd.ETA_ESC_CRUISE_CITED, hotel_w=pd.HOTEL_W,
                  v_max=pd.PACK["S"] * 4.2, v_nom=V_NOM, capacity_ah=CAPACITY_MAH / 1000.0,
                  r_pack=pd.PACK["S"] * CELL["R_dc"] / pd.PACK["P"]),
        rail=dict(stroke=ops.STROKE, elev_deg=pd.CAT_RAIL_ELEV_DEG, a_mean=LC_FIELD["a_g"] * G0,
                  peak_to_mean=pd.CAT_PEAK_TO_MEAN),
        canopy=dict(stage_CDS=list(rec.STAGES), stage_t=stage_t, deploy_delay=rec.T_SEQ),
        field_elev=pd.FIELD_ELEV_DESIGN,
        turb=dict(sigma_moderate=dyn.SIGMA_TURB_MODERATE, L=dyn.L_DRYDEN),
    )
    return m


MODEL = model()
# 4.2 V/cell top of charge is a Li-ion fact, not a package number; the pack's
# own V_max line in pd says the same (12S, 50.4 V)
assert abs(MODEL["elec"]["v_max"] - pd.PACK["S"] * 4.2) < 1e-9


# ───────────────────────────────────────────────────────────────── Lua scripts
def lua_recovery():
    lat_r, lon_r = RALLY_POINT
    return f"""-- fischer26e_recovery.lua — generated by fischer26e_ardu.py ({ARDU_TAG})
-- Recovery at the RALLY point (rev 8, nav section 6: no return to home). The
-- mission's last leg is a loiter at the rally point at the deployment height
-- (RTL_ALTITUDE = rec.H_DEPLOY_NOM); a battery-low RTL resolves to the same
-- point (RALLY_TOTAL = 1). Once the aircraft is inside 1.5 loiter radii of
-- the rally point at that height and has held speed and height for HOLD_S,
-- the canopy is released. Needs no link and no GNSS: position is whatever the
-- EKF believes (external nav, DR). Hard ceiling: T_CEILING_S after arming the
-- canopy is released wherever the aircraft is (R-NAV-5). Armed by SCR_USER1 = 1.
local MODE_AUTO = 10
local MODE_RTL = 11
local RALLY_LAT = {lat_r:.7f}
local RALLY_LON = {lon_r:.7f}
local T_CEILING_S = {nav.T_DEPLOY_CEILING_S:.0f}
local HOLD_S = 10
local ALT_TOL_M = 20
local held_ms = 0
local fired = false
local t_armed_ms = nil

local function release(why)
  gcs:send_text(2, '26E recovery: ' .. why .. ', releasing canopy')
  rc:run_aux_function(22, 2)   -- RC aux function 22 = Parachute Release, position HIGH (parachute:release() is not a 4.7.1 binding); UNTESTED: prove in SITL
  fired = true
end

function update()
  if fired then return update, 200 end
  if not arming:is_armed() then t_armed_ms = nil; held_ms = 0; return update, 200 end
  if not t_armed_ms then t_armed_ms = millis() end
  if param:get('SCR_USER1') ~= 1 then held_ms = 0; return update, 200 end
  if (millis() - t_armed_ms):tofloat() > T_CEILING_S * 1000 then
    release('time ceiling reached (R-NAV-5)')
    return update, 200
  end
  local mode = vehicle:get_mode()
  if mode ~= MODE_RTL and mode ~= MODE_AUTO then held_ms = 0; return update, 200 end
  local loc = ahrs:get_location()
  local eas = ahrs:airspeed_EAS()
  if not loc or not eas then return update, 200 end
  local rally = Location()
  rally:lat(math.floor(RALLY_LAT * 1e7 + 0.5))
  rally:lng(math.floor(RALLY_LON * 1e7 + 0.5))
  local dist = loc:get_distance(rally)
  local ned = ahrs:get_relative_position_NED_origin()   -- origin = the field in this geometry (home is set there)
  if not ned then return update, 200 end
  local alt = -ned:z()
  local ok = dist < 1.5 * param:get('WP_LOITER_RAD')
         and math.abs(alt - param:get('RTL_ALTITUDE')) < ALT_TOL_M
         and eas > param:get('AIRSPEED_MIN') and eas < 1.1 * param:get('AIRSPEED_CRUISE')
  if ok then held_ms = held_ms + 200 else held_ms = 0 end
  if held_ms >= HOLD_S * 1000 then
    release('at the rally point at deployment height')
  end
  return update, 200
end

return update, 1000
"""


def lua_icing():
    return f"""-- fischer26e_icing.lua — generated by fischer26e_ardu.py ({ARDU_TAG})
-- R-ENV-7: the requirement is in clear air; an inadvertent icing entry is
-- flown at fcs's iced speed floor ({V_ICE_FLOOR_EAS:.2f} m/s EAS, env.R_ENV_7).
-- The autopilot cannot see visible moisture, so the operator declares it:
-- SCR_USER2 = 1 raises AIRSPEED_MIN (and AIRSPEED_CRUISE if below it); 0
-- restores the values held when it was declared.
local FLOOR = {V_ICE_FLOOR_EAS:.3f}
local saved = nil

function update()
  local iced = param:get('SCR_USER2') == 1
  if iced and not saved then
    saved = {{param:get('AIRSPEED_MIN'), param:get('AIRSPEED_CRUISE')}}
    param:set('AIRSPEED_MIN', math.ceil(FLOOR))   -- AIRSPEED_MIN is an int16 parameter: round UP, a plain set truncates the floor
    if saved[2] < FLOOR * 1.05 then param:set('AIRSPEED_CRUISE', FLOOR * 1.05) end
    gcs:send_text(1, string.format('26E ICING declared: speed floor %.1f m/s EAS, leave the cloud', FLOOR))
  elseif (not iced) and saved then
    param:set('AIRSPEED_MIN', saved[1])
    param:set('AIRSPEED_CRUISE', saved[2])
    saved = nil
    gcs:send_text(5, '26E icing cleared: speeds restored')
  end
  return update, 500
end

return update, 1000
"""


# ───────────────────────────────────────────────────────────── design sortie
SITL_HOME = (-35.363261, 149.165230)   # ArduPilot's standard SITL site, a TEST anchor only — re-anchor
STATION_OFFSET_M = 3000.0              # station centre north of the field, test geometry — ASSUMED
M_PER_DEG_LAT = 6371000.0 * math.pi / 180.0
# rev 8: the RALLY point (nav section 6), east of the field by nav's stand-off, test geometry — the operator
# names it per sortie (R-NAV-7). The mission's last leg loiters there; an RTL resolves there.
RALLY_POINT = (SITL_HOME[0],
               SITL_HOME[1] + nav.RALLY_STANDOFF_M / (M_PER_DEG_LAT * math.cos(math.radians(SITL_HOME[0]))))
MAV_CMD_NAV_RALLY_POINT = 5100         # MAVLink common.xml


def mission(h_station=pd.H_AGL_DESIGN, t_station_s=pd.T_ONSTATION_REQ * 3600.0):
    """QGC WPL 110 rows: takeoff off the rail, climb in a loiter over the field
    to the station height, transit, hold station, return, descend to the
    deployment height and release. Altitudes relative to home (frame 3)."""
    lat0, lon0 = SITL_HOME
    dlat = STATION_OFFSET_M / 6371000.0 * 180.0 / math.pi
    rows = [
        (0, 1, 0, 16, 0, 0, 0, 0, lat0, lon0, pd.FIELD_ELEV_DESIGN, 1),
        (1, 0, 3, 22, TKOFF_PITCH_DEG, 0, 0, 0, 0, 0, rec.H_MIN_UPSET, 1),
        (2, 0, 3, 31, 0, WP_LOITER_RAD, 0, 1, lat0, lon0, h_station, 1),
        (3, 0, 3, 19, t_station_s, 0, WP_LOITER_RAD, 1, lat0 + dlat, lon0, h_station, 1),
        # rev 6: the descent leg flies at V_Cmax (pd.descent_glide): at AIRSPEED_CRUISE TECS held cruise speed at idle
        # and the SITL descent took 39.5 min against the 13 min rev 4 booked. DO_CHANGE_SPEED, airspeed (type 0), EAS,
        # throttle unchanged; ArduPlane's AIRSPEED_MAX is an integer parameter, so the commanded speed is its floor.
        (4, 0, 3, 178, 0, DESCENT_CMD_EAS, -1, 0, 0, 0, 0, 1),
        # rev 8: the final loiter is at the RALLY point, not over home (nav section 6)
        (5, 0, 3, 31, 0, WP_LOITER_RAD, 0, 1, RALLY_POINT[0], RALLY_POINT[1], RTL_ALTITUDE, 1),
        (6, 0, 3, 208, 2, 0, 0, 0, 0, 0, 0, 1),
    ]
    lines = ["QGC WPL 110"]
    for r in rows:
        lines.append("\t".join(str(x) if isinstance(x, int) else f"{x:.8f}".rstrip("0").rstrip(".") if
                               isinstance(x, float) else str(x) for x in r))
    return "\n".join(lines) + "\n"


def rally_file():
    """QGC WPL 110 rally plan: one MAV_CMD_NAV_RALLY_POINT at the rally point, altitude relative (frame 3)."""
    lat0, lon0 = SITL_HOME
    rows = [(0, 1, 0, 16, 0, 0, 0, 0, lat0, lon0, pd.FIELD_ELEV_DESIGN, 1),
            (1, 0, 3, MAV_CMD_NAV_RALLY_POINT, 0, 0, 0, 0, RALLY_POINT[0], RALLY_POINT[1], RTL_ALTITUDE, 1)]
    lines = ["QGC WPL 110"]
    for r in rows:
        lines.append("\t".join(str(x) if isinstance(x, int) else f"{x:.8f}".rstrip("0").rstrip(".") if
                               isinstance(x, float) else str(x) for x in r))
    return "\n".join(lines) + "\n"


SITL_CHECK_H = 2.0 * rec.H_MIN_UPSET      # m: the check sortie's station, short enough to fly often — test choice
SITL_CHECK_T_S = 900.0                     # s on station in the check sortie — test choice


def sitl_overlay():
    """Simulator-only parameters, loaded after ArduPilot's models/plane.parm and
    before fischer26e.param. Nothing here goes on an aircraft."""
    return "\n".join([
        "# Fischer 26E SITL overlay — simulator only, never load on an aircraft",
        "SIM_RATE_HZ,400    # physics step of ardupilot/sim26e.py (4x the 100 Hz loop)",
        "LOG_DISARMED,0",
        "ARSPD_TYPE,2    # SITL analog pitot fed by the JSON airspeed",
        "BATT_MONITOR,4    # SITL analog voltage+current fed by the JSON battery fields",
    ]) + "\n"


# ───────────────────────────────────────────────────────────────── writers
def param_text():
    out = [f"# Fischer 26E — ArduPlane {ARDU_TAG} parameters, generated by fischer26e_ardu.py",
           f"# MTOW {pd.MTOW:.2f} kg, S {pd.S_REF:.2f} m^2. Every line names its source.",
           "# NOT set here (hardware): servo directions and PWM end points, RC map, sensor",
           "# types (ARSPD_TYPE, BATT_MONITOR), compass, failsafe RC/GCS actions, fence.",
           "# Surface throws must be rigged so full PWM = sd.DA_MAX / DE_MAX / DR_MAX:",
           f"#   aileron +/-{DA_MAX_DEG:.0f} deg, elevator +/-{DE_MAX_DEG:.0f} deg, rudder +/-{DR_MAX_DEG:.0f} deg —",
           "#   every rate gain below assumes it."]
    for name, val, fmt, src in PARAMS:
        out.append(f"{name},{format(val, fmt)}    # {src}")
    return "\n".join(out) + "\n"


def flight_test_text():
    """The flight-test overlay (modes section 7): loaded AFTER fischer26e.param on a test airframe with the
    handset; never on an operational airframe (R-MODES-6)."""
    lines = [f"# Fischer 26E flight-test overlay — generated by fischer26e_ardu.py ({ARDU_TAG}); load after fischer26e.param",
             "# on a TEST airframe with the RC handset. Never on an operational sortie (modes R-MODES-6)."]
    for name, val, fmt, src in modes.FLIGHT_TEST_ROWS:
        lines.append(f"{name},{format(val, fmt)}    # {src}")
    return "\n".join(lines) + "\n"


def write_outputs():
    os.makedirs(OUT_DIR, exist_ok=True)
    files = {
        "fischer26e.param": param_text(),
        "fischer26e_model.json": json.dumps(MODEL, indent=1, sort_keys=True) + "\n",
        "fischer26e_recovery.lua": lua_recovery(),
        "fischer26e_icing.lua": lua_icing(),
        "fischer26e_sortie.waypoints": mission(),
        "fischer26e_sitl_check.waypoints": mission(SITL_CHECK_H, SITL_CHECK_T_S),
        "fischer26e_rally.waypoints": rally_file(),
        "fischer26e_flighttest.param": flight_test_text(),
        "fischer26e_sitl.parm": sitl_overlay(),
    }
    for name, text in files.items():
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
            f.write(text)
    return sorted(files)


# ───────────────────────────────────────────────────────────────── report
def _hdr(t):
    print()
    print("=" * LISTING_W)
    print(t)
    print("=" * LISTING_W)


def report():
    print("FISCHER 26E — ARDUPLANE PARAMETERS, SITL MODEL AND FLIGHT-CODE HOOKS")
    print(f"target ArduPlane {ARDU_TAG}; aircraft MTOW {pd.MTOW:.2f} kg, S {pd.S_REF:.2f} m^2, "
          f"cruise {V_CRUISE_EAS:.2f} m/s EAS")
    _hdr("1. RATE AND ATTITUDE LOOPS — fcs's design law in ArduPlane's units")
    print(f"  scaler datum SCALING_SPEED {SCALING_SPEED:.2f} m/s EAS (fcs.Q_REF {fcs.Q_REF:.1f} Pa): ArduPlane's")
    print("  scaler^2 = (SCALING_SPEED/EAS)^2 is fcs's q_ref/q schedule, so one gain set holds everywhere.")
    print(f"  {'axis':6s} {'fcs gain':>22s} {'surface max':>12s} {'ArduPlane':>26s}")
    print(f"  {'roll':6s} {'K_p ' + format(G['K_p'], '.4f') + ' rad/(rad/s)':>22s} {DA_MAX_DEG:>10.0f} deg "
          f"{'RLL_RATE_P ' + format(RLL_P, '.4f'):>26s}")
    print(f"  {'':6s} {'K_phi ' + format(G['K_phi'], '.3f') + ' 1/s':>22s} {'':>12s} "
          f"{'RLL2SRV_TCONST ' + format(RLL_TCONST, '.3f'):>26s}")
    print(f"  {'pitch':6s} {'K_q ' + format(G['K_q'], '.4f') + ' rad/(rad/s)':>22s} {DE_MAX_DEG:>10.0f} deg "
          f"{'PTCH_RATE_P ' + format(PTCH_P, '.4f'):>26s}")
    print(f"  {'':6s} {'K_th ' + format(G['K_th'], '.3f') + ' 1/s':>22s} {'':>12s} "
          f"{'PTCH2SRV_TCONST ' + format(PTCH_TCONST, '.3f'):>26s}")
    print(f"  {'':6s} {'w_ith ' + format(G['w_ith'], '.3f') + ' rad/s':>22s} {'':>12s} "
          f"{'PTCH_RATE_I ' + format(PTCH_I, '.4f'):>26s}")
    print(f"  {'yaw':6s} {'K_r ' + format(G['K_r'], '.4f') + ' rad/(rad/s)':>22s} {DR_MAX_DEG:>10.0f} deg "
          f"{'YAW2SRV_DAMP ' + format(YAW_DAMP, '.4f'):>26s}")
    print("  Structural differences, stated rather than hidden:")
    print(f"  * ArduPlane carries the pitch integrator on the RATE error, fcs on the attitude error; the")
    print(f"    I gain is matched on the integral of attitude error, which adds {G['w_ith']/G['K_th']:.0%} to the")
    print("    proportional attitude stiffness (the -I x delta-theta term of the rate integral).")
    print(f"  * fcs has no roll integrator; RLL_RATE_I is ADDED at fcs's own PI-zero rule ({W_I_ROLL:.3f} rad/s).")
    print(f"  * ArduPlane's yaw-damper washout is fixed at {AP_YAW_HP_OMEGA} rad/s ({1/AP_YAW_HP_OMEGA:.0f} s); fcs designed")
    print(f"    for {fcs.TAU_WASHOUT:.0f} s. The damper passes more of a steady turn's yaw rate here; YAW2SRV_RLL")
    print("    (turn-rate compensation, default 1) removes the coordinated part.")
    _hdr("2. STRUCTURAL NOTCHES — fcs's sets in ArduPilot's filter")
    for nm, nt, slot in (("roll (wing mode)", NOTCH_ROLL, "FILT1 -> RLL_RATE_NEF"),
                         ("pitch (tail heave)", NOTCH_PITCH, "FILT2 -> PTCH_RATE_NEF")):
        print(f"  {nm:20s} {nt['f']:6.3f} Hz, biquad Q {nt['q_internal']:.3f} (param Q {nt['q']:.4f}), "
              f"{nt['att']:.1f} dB  {slot}")
    for wn, zz, zp in NOTCH_PITCH_DROPPED:
        print(f"  NOT CARRIED: fcs's second pitch notch {wn/(2*math.pi):.2f} Hz (zeta_p {zp}). AC_PID has one error")
        print("  notch per axis; INS_HNTCH would notch the roll gyro too, which fcs did not analyse. R-ARDU-2.")
    print(f"  The FILT parameter documentation gives 10-495 Hz and Q 1-10; these modes sit at 5-7 Hz with")
    print(f"  Q < 1. The code accepts them (it initialises any centre above half the bandwidth); a GCS")
    print("  may warn. At SCHED_LOOP_RATE 100 Hz both centres are far below Nyquist.")
    _hdr("3. SPEEDS, LIMITS, ENERGY")
    print(f"  Vs {V_STALL_EAS:.2f}, V_min {V_MIN_EAS:.2f} (1.2 Vs), cruise {V_CRUISE_EAS:.2f}, V_max {V_MAX_EAS:.2f} m/s EAS")
    print(f"  bank limit {ROLL_LIMIT_DEG} deg: at cruise speed a {N_TURN_AT_CRUISE:.3f} g turn reaches V_min x sqrt(n).")
    print(f"  pitch limits {PTCH_LIM_MIN} / +{PTCH_LIM_MAX} deg (climb attitude {THETA_CLIMB_DEG:.1f}, dive {THETA_DIVE_DEG:.1f}).")
    print(f"  TECS pitch cap {TECS_PITCH_MAX} deg (WOT climb at cruise EAS, SL {THETA_WOT_CRUISE_SL:.1f}); takeoff minimum "
          f"pitch {TKOFF_PITCH_DEG} deg (same at the 1,500 m ISA+35 corner {THETA_WOT_CRUISE_CORNER:.1f}).")
    print(f"  TECS climb {TECS_CLMB_MAX:.2f} m/s, sink {TECS_SINK_MIN:.2f}..{TECS_SINK_MAX:.2f} m/s, time constant "
          f"{TECS_TIME_CONST:.2f} s; trim throttle {TRIM_THROTTLE:.0f}%.")
    print(f"  L1 period {NAVL1_PERIOD:.1f} s, loiter radius {WP_LOITER_RAD:.0f} m, full-aileron roll rate at V_min "
          f"{RLL_RMAX:.0f} deg/s.")
    print(f"  battery {CAPACITY_MAH:,.0f} mAh: low at {LOW_MAH:,.0f} mAh remaining (RTL to the rally point: glide-down + "
          f"nav's {E_RALLY_WH:.0f} Wh rally leg), critical at {CRT_MAH:,.0f} (parachute).")
    print(f"  recovery: rally loiter at {RTL_ALTITUDE:.0f} m, canopy {CHUTE_DELAY_MS:.0f} ms after motor stop, upset sink "
          f"{CHUTE_CRT_SINK:.1f} m/s.")
    print(f"  denial policy (rev 8, nav section 6/8): link loss = Continue (FS_SHORT/LONG_ACTN {nav.AP_FS_CONTINUE}, "
          f"long timeout {nav.FS_LONG_TIMEOUT_S:.0f} s); RALLY_TOTAL 1 so any RTL goes to the rally point, never home; "
          f"the Lua releases at the rally loiter or at {nav.T_DEPLOY_CEILING_S/3600:.2f} h after arming; EK3 source set 2 "
          f"is the Jetson's external navigation. Rally test geometry: {nav.RALLY_STANDOFF_M/1e3:.0f} km east of the field.")
    print(f"  descent (rev 6): DO_CHANGE_SPEED to {DESCENT_CMD_EAS:.0f} m/s EAS (floor of V_Cmax {V_MAX_EAS:.2f}) before the glide-down; idle glide sinks "
          f"{pd.DESCENT['rate_top']:.2f} m/s at the station to {pd.DESCENT['rate_bottom']:.2f} m/s at the field (mean {pd.DESCENT_RATE:.2f}): "
          f"{pd.MISSION['t_desc']/60:.1f} min at V_Cmax as pd books it, {T_DESCENT_CMD_S/60:.1f} min at the integer speed. Left at "
          f"AIRSPEED_CRUISE the same glide takes {pd.descent_glide(pd.MTOW, pd.S_REF, pd.FIELD_ELEV_DESIGN, pd.H_AGL_DESIGN, 0.0, v_cruise_tas=pd.MISSION['V'], rho_top=pd.RHO_CR, v_eas=V_CRUISE_EAS)['t_s']/60:.1f} min "
          f"(rev 4's SITL descent took 39.5 min, the 4 m/s assumption 13).")
    print(f"  rail: throttle on at {TKOFF_THR_MINACC:.1f} m/s^2 ({MINACC_FRAC:.0%} of the cold sea-level mean "
          f"{LC_COLD['a_g']:.2f} g).")
    _hdr("4. THE SITL FLIGHT MODEL")
    mm = MODEL
    print(f"  mass {mm['mass']:.2f} kg, Ixx/Iyy/Izz/Ixz {mm['inertia']['Ixx']:.2f}/{mm['inertia']['Iyy']:.2f}/"
          f"{mm['inertia']['Izz']:.2f}/{mm['inertia']['Ixz']:.2f} kg m^2 (dyn, full fit)")
    print(f"  trim: CL {mm['trim']['CL']:.4f} at body alpha {math.degrees(mm['trim']['alpha_body']):.2f} deg, "
          f"elevator {DE_TRIM_DEG:.2f} deg (sd.trim)")
    print(f"  thrust: actuator disc, profile efficiency {mm['prop']['eta_x_static']:.3f} static -> "
          f"{mm['prop']['eta_x_cruise']:.3f} at cruise (prop static thrust, prop BEMT)")
    print(f"  rail {mm['rail']['stroke']:.2f} m at {mm['rail']['elev_deg']:.0f} deg, mean "
          f"{mm['rail']['a_mean']/G0:.2f} g at the design field; canopy {len(mm['canopy']['stage_CDS'])} reefed stages to "
          f"{mm['canopy']['stage_CDS'][-1]:.1f} m^2 C_D S")
    _hdr("5. FILES WRITTEN")
    for f in FILES:
        print(f"  out/ardupilot/{f}")


REQUIREMENTS = [
    ("R-ARDU-1", "SITL then HIL",
     "Fly the parameter file on ardupilot/sim26e.py (done for the release, see 26E-ARDUPILOT.md), then "
     "on a hardware-in-the-loop bench with the real servos, before any flight."),
    ("R-ARDU-2", "GVT, then flight",
     "fcs's second pitch notch is not carried; confirm on the GVT that the tail's second mode is "
     "outside the pitch loop's band, or carry it as INS_HNTCH and re-run fcs's margins with it."),
    ("R-ARDU-3", "AUTOTUNE flight",
     "The rate FF terms are zero (fcs's law). Run AUTOTUNE level 4-6 in calm air at altitude; accept its "
     "FF if P and I stay within 30% of this file's values."),
]

ASSUMPTIONS = [
    ("PITCH_MARGIN_DEG 5", "transient room above the computed climb and below the computed dive attitude"),
    ("LOITER_BANK_FRAC 0.5", "the other half of the bank limit for wind correction in the orbit"),
    ("RALLY_POINT east of the field by nav.RALLY_STANDOFF_M", "test geometry; the operator names the rally point per sortie (R-NAV-7)"),
    ("CRT_SINK_MARGIN 1.25", "upset declared at 1.25x the steepest commanded descent"),
    ("MINACC_FRAC 0.5", "throttle-on threshold vs the lowest mean rail acceleration"),
    ("throttle = fraction of shaft power available", "ESC command linearisation, in both the param and the SITL model"),
    ("SITL_HOME, STATION_OFFSET_M", "test geometry only; the mission must be re-anchored"),
]


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(SCALING_SPEED - pd.V_CRUISE_EAS) < 0.01, "fcs's schedule datum is the design cruise EAS")
    ok(V_STALL_EAS < V_MIN_EAS < V_CRUISE_EAS < V_MAX_EAS < sd.V_D, "speed ladder Vs < V_min < cruise < V_max < V_D")
    for nt in (NOTCH_ROLL, NOTCH_PITCH):
        ok(abs(ap_notch_q(nt["f"], nt["q"]) - nt["q_internal"]) < 1e-6, "notch Q round-trips through ArduPilot's formula")
        ok(nt["f"] < 0.5 * SCHED_LOOP_RATE, "notch centre below Nyquist of the rate loop")
    ok(0.0 < TRIM_THROTTLE < 100.0, "cruise needs less than full throttle")
    ok(0 < CRT_MAH < LOW_MAH < CAPACITY_MAH, "battery thresholds ordered")
    ok(PTCH_LIM_MIN < 0 < PTCH_LIM_MAX, "pitch limits bracket level")
    ok(0 < ROLL_LIMIT_DEG < 60, "bank limit physical")
    ok(TKOFF_THR_MINACC < LC_COLD["a_g"] * G0, "throttle-on threshold below the lowest rail acceleration")
    ok(0 < TKOFF_PITCH_DEG <= TECS_PITCH_MAX <= PTCH_LIM_MAX, "takeoff pitch <= TECS cap <= attitude limit")
    # the mapping is exact at the datum: a rate error of 1 rad/s gives fcs's surface rad
    for P_ap, K, dmax in ((RLL_P, G["K_p"], DA_MAX_DEG), (PTCH_P, G["K_q"], DE_MAX_DEG),
                          (YAW_DAMP, G["K_r"], DR_MAX_DEG)):
        surf = (math.degrees(P_ap * 1.0) / AP_FULL_SCALE_DEG) * math.radians(dmax)   # rad at 1 rad/s error
        ok(abs(surf - K) < 1e-12, "AC_PID gain reproduces fcs's surface per rate error")
    names = [p[0] for p in PARAMS]
    ok(len(names) == len(set(names)), "no parameter written twice")
    ok(all(math.isfinite(float(p[1])) for p in PARAMS), "every parameter finite")
    ok(MODEL["prop"]["eta_x_static"] < MODEL["prop"]["eta_x_cruise"] < 1.0, "prop profile efficiency rises to cruise")
    # the sortie: home, takeoff, climb, station, descend, release
    ok(mission().count("\n") == 8, "sortie has home + 6 items (incl. the descent DO_CHANGE_SPEED) + header")
    # rev 8: the policy
    ok(f"{RALLY_POINT[1]:.8f}".rstrip("0") in mission() and f"{SITL_HOME[1]:.8f}".rstrip("0") not in mission().split("\n")[6],
       "the final loiter is at the rally point, not home")
    ok(rally_file().count("\n") == 3 and f"\t{MAV_CMD_NAV_RALLY_POINT}\t" in rally_file(), "one rally point written")
    _pm = dict((p[0], p[1]) for p in PARAMS)
    ok(_pm["FLTMODE1"] == modes.MODE_NUM["AUTO"] and _pm["THR_FAILSAFE"] == modes.AP_THR_FAILSAFE_OFF
       and _pm["FENCE_ACTION"] == modes.AP_FENCE_ACTION_RTL, "modes' rows are in the file")
    ok(all(n in _pm for n, _v, _f, _s in modes.MODE_ROWS) and not any(n in _pm for n in ("RC7_OPTION", "RC10_OPTION")),
       "the flight-test overlay stays out of the operational file")
    ok(_pm["FS_LONG_ACTN"] == nav.AP_FS_CONTINUE and _pm["FS_SHORT_ACTN"] == nav.AP_FS_CONTINUE and _pm["RALLY_TOTAL"] == 1,
       "no RTL on link loss; a rally point is declared")
    ok(abs(LOW_MAH - CRT_MAH - (pd.MISSION["E_desc"] + nav.E_RALLY_WH) / V_NOM * 1000.0) < 1e-9, "BATT_LOW_MAH carries the rally leg")
    ok("RALLY_LAT" in lua_recovery() and "T_CEILING_S" in lua_recovery() and "get_relative_position_NED_home" not in lua_recovery(),
       "the recovery script fixes on the rally point and the ceiling, never on home")
    ok(DESCENT_CMD_EAS <= V_MAX_EAS and pd.V_CRUISE_EAS < DESCENT_CMD_EAS and mission().count(f"\t178\t") == 1,
       "the descent leg commands one speed change, above cruise and not above V_Cmax")
    ok(T_DESCENT_CMD_S >= pd.MISSION["t_desc"] * 0.999, "a descent slower than V_Cmax takes at least the book's time (best-glide side of the polar aside)")
    ok(rec.H_MIN_UPSET < SITL_CHECK_H < pd.H_AGL_DESIGN, "check sortie's station above the upset floor, below the design")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    global FILES
    FILES = write_outputs()
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        print(f"  {t:9s} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


FILES = []

if __name__ == "__main__":
    main()
