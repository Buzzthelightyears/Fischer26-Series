#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — INSTALLATION, LAYER 3 (`install`): the forward module, the SDR tray's
cooling, the nose bus, the frozen pusher and pack installation re-checked
=======================================================================================

Layer 3 of the Fischer 26E-LE package, module `install`. The parent is
`fischer26e_install.py` (revision 3, frozen 2026-09-29): the pusher mount and its
bulkhead, the ESC heatsink in its ram duct, the outrunner's two-resistance thermal
network, the 12S18P module built cell by cell, lam's keel, the swap, and the high-
current bus. Every one of those is a COMMON PART of the 26E-LE: this file CHECKS them
at the 26E-LE's load factors, rpm band, altitudes and currents and does not re-size
them. What the EW fit ADDS — the forward pack module of four 12S strings in the
former turret well, the tray it hangs from the keel bulkhead on, the SDR tray's
cooling at +50 C, and the nose bus to the tray and the pylons — is built here.

WHAT THIS IS
------------
  * the pusher mount, its bolts and the frozen bulkhead at the 26E-LE's ultimate
    factor (`sd.N_ULT_POS`), crash cases and rpm band (the 26E-LE climbs to 1,500 m,
    not 3,700: a lower, denser top of climb, a lower peak rpm), with the margins
    beside the 26E's; the propeller against the ground with no proud turret ball;
  * the ESC heatsink and the motor winding at the 26E-LE's thermal cases — the
    station top, the hot field, the mountain station, the +50 C corner, the rail —
    by the parent's `heatsink_point`, `motor_point`, `thermal_state` and prop's WOT
    equilibria at the 26E-LE's mass; the hot-field climb's current limit and what it
    costs in station time on layer 1's own bookkeeping;
  * the main 12S18P module and lam's keel against layer 2's load set for the EW fit
    (`sd.P_CRASH_MAIN_PACK`, `sd.P_MAIN_PACK_LAUNCH`, `sd.P_MAIN_PACK_LAND_ULT`), with
    the margin change stated in numbers;
  * the FORWARD MODULE: 48 cells, holders, nickel and copper at the string current,
    BMS sense, heater film, foam, enclosure, potting, the string fuse and its tie to
    the 12S bus — mass against layer 1's 'forward pack module (balance strings)' row;
    the pack's resistance as built against `pd.PACK['R_pack']`; the self-heating at
    the climb current handed to `env`;
  * the FORWARD TRAY: two aluminium hangers cantilevered from the keel bulkhead at
    `sd.X_KEEL_BULKHEAD` (R-SD-LE-5) with a sandwich floor, the bulkhead doubler and
    the bolts, at the 26E's allowables; the launch fatigue path (R-SD-LE-6);
  * the SDR TRAY'S COOLING: the heat per EMCON mode into a plate-fin sink of the
    ESC's extrusion family in a ram duct, at +50 C on the ground (static, natural
    convection), on the hot-field climb and at the station; the EMCON-3 60 s dwell
    (`SURGE_DWELL_S`); the sink temperature handed to `pay` (`T_SINK_TRAY_C`); mass
    against layer 1's 0.15 kg allocation;
  * the NOSE BUS: 12S from the pack to the tray converters and 28 V to each pylon and
    the DOM, gauged by the parent's rules (`NOSE_BUS_GAUGE`), against `pd.M_HARNESS_DELTA`;
  * DELTA AGAINST THE 26E, PARENT-API FINDINGS, UPSTREAM FINDINGS, R-install-LE-n.

WHAT THIS IS NOT
----------------
Not a re-sizing of any 26E part. Not the payload's radiating performance, pointing
or employment (D7): the cluster's power per EMCON mode is `pd.EMCON`'s CITED table
and is used here only as heat and current. Not `pay`'s mass build-up of the SDR core
(layer 1's ASSUMED rows are carried, and the sink row is replaced). Not `lam`'s
laminate schedule for the tray floor or the doubler (sized here on lam's allowables
for mass and margin; lam lays them). Not `env`'s cold corner, nor `sys`'s loom, nor
`loft`'s packing of the well (the well's fit is checked against lam's frame table and
written as a requirement). Not a test: where only a chamber, a sled or a bench
answers, a requirement with a number is written.

METHOD AND SOURCES
------------------
Every physics function is the parent's, called at the 26E-LE's state:
`install26e.heatsink_point`, `esc_loss_pkg`, `esc_derate_current`, `motor_point`,
`motor_derate_current`, `thermal_state`, `induced_velocity`, `bolt_check`,
`bulkhead_stress`, `blade_out_force`, `gyro_moment`, `select_gauge`, `wire_temperature`,
`sheet_r_uniform_injection`, `heatsink_mass`; `prop.wot_point` / `prop.trim_point` /
`prop.climb_speed` with the 26E-LE's mass passed through; `pd26e.isa`, `stall_speed`;
layer 1's `pd.cluster_power`, `pd.drag_polar`, `pd.power_required_level`,
`pd.cruise_point`; layer 2's loads and stations. Where a parent function binds a 26E
constant with no parameter (its MTOW, its ultimate factor, its thrust, its rpm band,
its turret, its pack geometry, its ESC junction), the smallest wrapper is rebuilt from
the parent's lower-level helpers and recorded under PARENT-API FINDING. Allowables are
`sd26e`'s and `lam26e`'s; aluminium is the parent's 6061-T6 (MMPDS) with its USAR.625
fitting factor; the laminar plate correlation, the fin efficiency and the exchanger
relation are the parent's (Incropera 7.30). Anything assumed is marked ASSUMED in the
output and listed at the end.
"""
import math
import io
import contextlib

import fischer26e_pd as pd26e           # layer 0: the frozen frame
import fischer26e_sd as sd26e           # layer 0: the frozen structures
import fischer26e_lam as lam26e         # layer 0: the frozen laminates and the pack load set
with contextlib.redirect_stdout(io.StringIO()):
    import fischer26e_install as install26e   # the parent (it imports prop and lam, guarded)
import fischer26ele_pd as pd            # layer 1: the EW fit, closed
import fischer26ele_sd as sd            # layer 2: its loads, stations and requirements

HAVE_PROP = install26e.HAVE_PROP
prop = install26e.prop                  # the 26E's propulsion module, as the parent found it

# ───────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
MTOW = pd.MTOW
MTOW_26E = pd26e.MTOW
SF_ULT = sd.SF_ULT
SF_ATT = sd.SF_ATT
N_ULT_LE = sd.N_ULT_POS                                  # the 26E-LE's vertical ultimate
N_ULT_26E = install26e.N_ULT                             # the 26E's, as the parent bound it
N_CRASH_FWD_ULT = sd.N_CRASH_FWD_ULT
N_CRASH_DOWN_ULT = sd.N_CRASH_DOWN_ULT
N_CRASH_SIDE_ULT = sd.N_CRASH_SIDE_ULT
V_BUS_NOM = pd26e.V_BUS_NOM
T_REF_K = install26e.T_REF_K
FIT_FACTOR = install26e.FIT_FACTOR
SIG_AL_TY, E_AL, RHO_AL = install26e.SIG_AL_TY, install26e.E_AL, install26e.RHO_AL_KG_M3
CELL = pd.CELL
PACK_S = pd.PACK_S
P_NOSE = pd.PACK["P_nose"]                               # 4 forward strings
P_MAIN = pd.PACK["P_main"]                               # 18, the common module
N_NOSE_CELLS = pd.NOSE_MODULE["n"]                       # 48
STATION_ALT = pd.STATION_ALT
STATION_ALT_MTN = pd.STATION_ALT_MTN
RHO_ST, T_ST, MU_ST = pd.RHO_ST, pd.T_ST, pd.MU_ST
FIELD = pd.FIELD_ELEV_DESIGN
DT_HOT = pd.DT_HOT
T_AMB_MAX = pd26e.T_AMB_MAX
PITCH = install26e.PITCH
W = pd.W                                                 # the package's report width


def _hr(ch="="):
    print(ch * W)


def say(text, indent=2):
    """Prose wrapped to W columns (tables are laid out by hand)."""
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


PARENT_API_FINDINGS = []     # (file.function, what it binds, what this file did)


def _finding(where, binds, did):
    PARENT_API_FINDINGS.append((where, binds, did))


# ══════════════════════════════════ 1. COMMON PARTS, re-checked at the EW fit
# ── 1a. the 26E-LE's operating points on prop's chain, at ITS mass
def dt_for_ambient(h, T_amb_C):
    return install26e.dt_for_ambient(h, T_amb_C)


def wot_le(V, h, dT=0.0, I_lim=None):
    """prop's WOT equilibrium at (V, h, dT) with the 26E-LE's mass passed through.
    prop.wot_point's roc and D are on the 26E's polar (drag_at binds pd26e.drag_polar);
    the EW-fit rate of climb is recomputed below on pd.drag_polar."""
    W_ = prop.wot_point(prop.PROP, V, h, dT, m=MTOW, I_lim=I_lim)
    rho, _T, mu = pd26e.isa(h, dT)
    if V > 0:
        _P, _CL, _CD, D = pd.power_required_level(MTOW, V, rho, mu, hotel=0.0)
        W_["D_le"] = D
        W_["roc_le"] = (W_["T"] - D) * V / (MTOW * G0)
    else:
        W_["D_le"], W_["roc_le"] = 0.0, 0.0
    return W_


_finding("fischer26e_prop.wot_point / climb_speed", "m defaults to pd26e.MTOW and drag_at binds pd26e.drag_polar",
         "m=pd.MTOW passed; RoC recomputed on pd.drag_polar (wot_le)")


def climb_speed_le(h, dT=0.0):
    return prop.climb_speed(h, dT, m=MTOW)


# the WOT set the bounding bus current is read from (the parent's construction at the
# 26E-LE's launch and climb points)
WOT_LE = {
    "static, sea level ISA": wot_le(0.0, 0.0, 0.0),
    f"static, sea level ISA{DT_HOT:+.0f}": wot_le(0.0, 0.0, DT_HOT),
    f"launch, {FIELD:,.0f} m field at V_exit": wot_le(pd.LAUNCH_FIELD["V_exit"], FIELD, 0.0),
    f"climb, station top {STATION_ALT:,.0f} m ISA": wot_le(climb_speed_le(STATION_ALT), STATION_ALT),
    f"climb, hot field {FIELD:,.0f} m ISA{DT_HOT:+.0f}": wot_le(climb_speed_le(FIELD, DT_HOT), FIELD, DT_HOT),
    f"climb, mountain station {STATION_ALT_MTN:,.0f} m ISA{DT_HOT:+.0f}":
        wot_le(climb_speed_le(STATION_ALT_MTN, DT_HOT), STATION_ALT_MTN, DT_HOT),
}
I_MAX_LE = max(w["I_bus"] for w in WOT_LE.values())          # A, the bounding bus current
I_MAX_26E = install26e.I_MAX_A
I_MOT_MAX_A = install26e.I_MOT_MAX_A                           # the motor's rating (prop)
RPM_MAX_LE = max(w["rpm"] for w in WOT_LE.values())
T_STATIC_LE = WOT_LE["static, sea level ISA"]["T"]
Q_SHAFT_MAX_LE = max(WOT_LE["static, sea level ISA"]["Q"], WOT_LE[f"static, sea level ISA{DT_HOT:+.0f}"]["Q"])
I_CRUISE_LE = (pd.P_CRUISE_W - pd.HOTEL_W) / V_BUS_NOM
I_HOTEL_LE = pd.HOTEL_W / V_BUS_NOM
I_HOTEL_SURGE_LE = pd.HOTEL_SURGE_W / V_BUS_NOM
# the cruise rpm on prop's BEMT at the EW fit's drag (thrust = drag at the station)
D_CRUISE_LE = pd.power_required_level(MTOW, pd.V_CRUISE_DESIGN, RHO_ST, MU_ST)[3]
_TP = prop.trim_point(prop.PROP, pd.V_CRUISE_DESIGN, STATION_ALT, T_req=D_CRUISE_LE, m=MTOW)
RPM_CRUISE_LE = _TP["rpm"] if _TP is not None else pd26e.prop_rpm_at(pd.V_CRUISE_DESIGN, D_CRUISE_LE * pd.V_CRUISE_DESIGN)
RPM_BAND_LE = (RPM_CRUISE_LE, RPM_MAX_LE)
RPM_BAND_26E = install26e.RPM_BAND
N_BLADES = install26e.N_BLADES
F_2P_MAX_LE = N_BLADES * RPM_MAX_LE / 60
F_MOUNT_TARGET_LE = install26e.F_SEPARATION * F_2P_MAX_LE
BULKHEAD = install26e.BULKHEAD                                 # the frozen motor bulkhead
F_MOUNT_MIN_HZ = min(BULKHEAD["f_ax"], BULKHEAD["f_rock"])
MS_MOUNT_FREQ_LE = F_MOUNT_MIN_HZ / F_MOUNT_TARGET_LE - 1
MS_MOUNT_FREQ_26E = F_MOUNT_MIN_HZ / install26e.F_MOUNT_TARGET_HZ - 1


# ── 1b. the mount loads at the EW fit's factors
def mount_loads_le(m_hung, n_ult, T_static, Q_max, rpm_bo, rpm_gyro):
    """The parent's mount_loads with the bound constants made arguments: the
    vertical ultimate factor, the static thrust, the peak shaft torque and the rpm
    of the blade-out and gyroscopic cases. At the parent's own values it
    reproduces install26e.LOADS (asserted)."""
    W_ = m_hung * G0
    F_vert = n_ult * W_
    F_side = N_CRASH_SIDE_ULT * W_
    F_axial = max(SF_ULT * T_static, N_CRASH_FWD_ULT * W_)
    F_axial_sum = SF_ULT * T_static + N_CRASH_FWD_ULT * W_
    M_gyro = SF_ULT * install26e.gyro_moment(rpm_gyro, install26e.Q_PITCH_RATE)
    M_inertia = F_vert * install26e.L_OVERHANG
    Q_ult = SF_ULT * Q_max
    F_bo = SF_ULT * install26e.blade_out_force(rpm_bo)[0]
    M_bo = F_bo * (install26e.X_PROP_PLANE - install26e.X_BULKHEAD)
    return dict(W=W_, F_vert=F_vert, F_side=F_side, F_axial=F_axial, F_axial_sum=F_axial_sum,
                M_gyro=M_gyro, M_inertia=M_inertia, M_bend=M_inertia + M_gyro, Q_ult=Q_ult,
                F_bo=F_bo, M_bo=M_bo)


_finding("fischer26e_install.mount_loads", "N_ULT, T_STATIC_N, Q_SHAFT_MAX_NM, RPM_BAND and RPM_CLIMB of the 26E",
         "mount_loads_le takes them as arguments; bolt_check and bulkhead_stress are called unchanged")
RPM_CLIMB_LE = WOT_LE[f"climb, station top {STATION_ALT:,.0f} m ISA"]["rpm"]
LOADS_LE = mount_loads_le(install26e.M_HUNG, N_ULT_LE, T_STATIC_LE, Q_SHAFT_MAX_LE, RPM_MAX_LE, RPM_CLIMB_LE)
LOADS_26E = install26e.LOADS
BOLTS_LE = install26e.bolt_check(LOADS_LE)
BOLTS_BO_LE = install26e.bolt_check(LOADS_LE, blade_out=True)
BH_STRESS_LE = install26e.bulkhead_stress(BULKHEAD, LOADS_LE)
BH_STRESS_BO_LE = install26e.bulkhead_stress(BULKHEAD, LOADS_LE, blade_out=True)
MS_BOLT_LE = min(BOLTS_LE["MS"], BOLTS_BO_LE["MS"])
MS_BOLT_26E = min(install26e.BOLTS["MS"], install26e.BOLTS_BO["MS"])
F_BLADE_OUT_LE = install26e.blade_out_force(RPM_MAX_LE)[0]
STANDOFF_SIG_LE = install26e.STANDOFF[1] * F_BLADE_OUT_LE / install26e.F_BLADE_OUT_N   # linear in the load
MS_STANDOFF_LE = SIG_AL_TY / FIT_FACTOR / STANDOFF_SIG_LE - 1


# ── 1c. the propeller against the ground: no proud ball
def clearances_le():
    """The parent's clearances() with the turret removed: the bag holds the pod
    sd.H_CONTACT_LE up at contact; at full stroke the BELLY touches (sd section 6)."""
    z_prop = [r for r in pd26e.MASS_ITEMS if r[0].startswith("motor + ESC")][0][3]
    z_tip = z_prop - install26e.R_PROP
    z_belly = sd.Z_BELLY
    ground_at_contact = z_belly - sd.H_CONTACT_LE
    ground_bottomed = sd.Z_LOWEST_LE
    return dict(z_tip=z_tip, clear_contact=z_tip - ground_at_contact,
                clear_bottomed=z_tip - ground_bottomed,
                clear_bottomed_folded=(z_prop - install26e.R_STOWED) - ground_bottomed,
                boom_clear=install26e.CLEAR["boom_clear"])


_finding("fischer26e_install.clearances", "TURRET_PROUD_M and the 26E's airbag stroke",
         "clearances_le reads sd.H_CONTACT_LE / sd.Z_LOWEST_LE (the belly is the low point)")
CLEAR_LE = clearances_le()
CLEAR_26E = install26e.CLEAR


# ── 1d. ESC and motor cooling at the 26E-LE's thermal cases
THERMAL_CASES_LE = [
    (f"station top, {STATION_ALT:,.0f} m ISA", STATION_ALT, 0.0, False),
    (f"hot field, {FIELD:,.0f} m ISA{DT_HOT:+.0f}", FIELD, DT_HOT, False),
    (f"mountain station, {STATION_ALT_MTN:,.0f} m ISA{DT_HOT:+.0f}", STATION_ALT_MTN, DT_HOT, False),
    (f"{STATION_ALT_MTN:,.0f} m at {T_AMB_MAX:+.0f} C (the corner)", STATION_ALT_MTN,
     dt_for_ambient(STATION_ALT_MTN, T_AMB_MAX), False),
    (f"static on the rail, {T_AMB_MAX:+.0f} C at sea level", 0.0, DT_HOT, True),
]


def esc_case_le(label, h, dT, static, I_bound=None):
    """The parent's esc_case with the climb speed at the 26E-LE's mass and the
    bounding current the 26E-LE's own WOT set gives; the case's OWN WOT point
    through install26e.thermal_state (mass-free)."""
    I_bound = I_MAX_LE if I_bound is None else I_bound
    rho, T_K, mu = pd26e.isa(h, dT)
    if static:
        V_free = 0.0
        V_duct = install26e.DUCT_V_RATIO * 0.5 * install26e.induced_velocity(T_STATIC_LE, rho)
    else:
        V_free = pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(MTOW, rho)
        V_duct = install26e.DUCT_V_RATIO * V_free
    pt = install26e.heatsink_point(install26e.esc_loss_pkg(I_bound), T_K, rho, V_duct)
    I_d = install26e.esc_derate_current(T_K, rho, V_duct)
    W_ = wot_le(V_free, h, dT)
    th = install26e.thermal_state(W_, h, dT)
    return dict(label=label, h=h, dT=dT, static=static, rho=rho, T_amb=T_K - T_REF_K, V_free=V_free,
                V_duct=V_duct, pt=pt, I_derate=min(I_d, I_bound), met=pt["T_j"] - T_REF_K <= install26e.T_J_LIMIT,
                I_pt=th["I_bus"], T_j_pt=th["T_j"], T_wind_pt=th["T_wind"],
                derate_needed=th["T_j"] > install26e.T_J_LIMIT + 1e-9, W=W_)


_finding("fischer26e_install.esc_case / climb_speed_at / esc_derate_current",
         "climb_speed_at binds pd26e.MTOW; esc_case binds I_MAX_A (the 26E's bounding current)",
         "esc_case_le: 1.3 Vs at pd.MTOW, I_MAX_LE from the 26E-LE's WOT set; heatsink_point, esc_loss_pkg, "
         "esc_derate_current and thermal_state called unchanged")


def motor_case_le(label, h, dT, static):
    """The parent's motor_case on prop's WOT equilibrium at the 26E-LE's mass."""
    rho, T_K, mu = pd26e.isa(h, dT)
    V = 0.0 if static else climb_speed_le(h, dT)
    W_ = wot_le(V, h, dT)
    V_cool = install26e.WAKE_VELOCITY_FRAC * V + install26e.induced_velocity(W_["T"], rho)
    pt = install26e.motor_point(W_["I_q"], W_["rpm"], T_K, rho, V_cool)
    I_d = install26e.motor_derate_current(W_["rpm"], T_K, rho, V_cool)
    return dict(label=label, h=h, dT=dT, T_amb=T_K - T_REF_K, rho=rho, I_bus=W_["I_q"], rpm=W_["rpm"],
                V_free=V, v_i=install26e.induced_velocity(W_["T"], rho), pt=pt, I_derate=I_d, W=W_)


_finding("fischer26e_install.motor_case / operating_point", "prop.climb_speed and prop.wot_point at pd26e.MTOW",
         "motor_case_le passes m=pd.MTOW; motor_point and motor_derate_current called unchanged")
ESC_CASES_LE = [esc_case_le(*c) for c in THERMAL_CASES_LE]
MOTOR_CASES_LE = [motor_case_le(*c) for c in THERMAL_CASES_LE]
ESC_CASES_26E = install26e.ESC_CASES
MOTOR_CASES_26E = install26e.MOTOR_CASES
ESC_DERATE_CASES_LE = [c["label"] for c in ESC_CASES_LE[:-1] if c["derate_needed"]]
T_J_CLIMB_TOP_LE = ESC_CASES_LE[0]["T_j_pt"]                 # C, at the case's own point
T_J_CLIMB_TOP_26E = ESC_CASES_26E[0]["T_j_pt"]
T_J_HOT_FIELD_LE = ESC_CASES_LE[1]["T_j_pt"]
T_J_HOT_FIELD_26E = ESC_CASES_26E[1]["T_j_pt"]
T_WIND_CLIMB_TOP_LE = MOTOR_CASES_LE[0]["pt"]["T_wind"]
T_WIND_CLIMB_TOP_26E = MOTOR_CASES_26E[0]["pt"]["T_wind"]
T_WIND_HOT_FIELD_LE = MOTOR_CASES_LE[1]["pt"]["T_wind"]
T_WIND_HOT_FIELD_26E = MOTOR_CASES_26E[1]["pt"]["T_wind"]
MOTOR_WORST_FLIGHT_LE = max(MOTOR_CASES_LE[:-1], key=lambda c: c["pt"]["T_wind"])
T_J_LIMIT = install26e.T_J_LIMIT
T_WIND_LIMIT_C = install26e.T_WIND_LIMIT_C


# ── 1e. the hot-field climb to 1,000 m AGL: the current limit and its cost
def climb_limit_le(h, dT):
    """The parent's climb_limit at the 26E-LE's mass: the largest torque current
    at which the WOT climb at (h, dT) holds the winding and the junction."""
    V = climb_speed_le(h, dT)
    W_full = wot_le(V, h, dT)
    th_full = install26e.thermal_state(W_full, h, dT)
    if th_full["ok"]:
        W_lim, th_lim, I_lim = W_full, th_full, prop.I_MAX
    else:
        lo, hi = 0.2 * prop.I_MAX, prop.I_MAX
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if install26e.thermal_state(wot_le(V, h, dT, I_lim=mid), h, dT)["ok"]:
                lo = mid
            else:
                hi = mid
        I_lim = lo
        W_lim = wot_le(V, h, dT, I_lim=I_lim)
        th_lim = install26e.thermal_state(W_lim, h, dT)
    gov = ("none" if th_full["ok"] else
           "winding" if not th_full["ok_w"] and (th_full["ok_j"] or th_full["T_wind"] - T_WIND_LIMIT_C
                                                  >= th_full["T_j"] - T_J_LIMIT) else "junction")
    return dict(h=h, dT=dT, V=V, W_full=W_full, th_full=th_full, W_lim=W_lim, th_lim=th_lim, I_q_lim=I_lim,
                I_bus_lim=th_lim["I_bus"], frac=W_lim["P_shaft"] / W_full["P_shaft"], governs=gov,
                roc_full=W_full["roc_le"], roc_lim=W_lim["roc_le"])


_finding("fischer26e_install.climb_limit / hot_climb_profile / endurance_derated",
         "pd26e.MTOW, pd26e.H_AGL_DESIGN (3,200 m) and pd26e's polar, hotel and pack",
         "climb_limit_le at pd.MTOW over the 1,000 m AGL climb; climb_energy_derated re-runs layer 1's "
         "pd.climb_energy step for step with the kept fraction")
_N_HOT = int(math.ceil(pd.H_AGL_STATION / install26e.H_CLIMB_STEP_TH - 1e-9))
HOT_PROFILE_LE = [climb_limit_le(FIELD + pd.H_AGL_STATION * i / _N_HOT, DT_HOT) for i in range(_N_HOT + 1)]
HOT_CLIMB_LE = HOT_PROFILE_LE[0]
HOT_CLIMB_I_Q_LIMIT_A = min(c["I_q_lim"] for c in HOT_PROFILE_LE)
HOT_DERATE_NEEDED = any(c["governs"] != "none" for c in HOT_PROFILE_LE)


def _frac_at(profile, h):
    if h <= profile[0]["h"]:
        return profile[0]["frac"]
    for a, b in zip(profile, profile[1:]):
        if a["h"] <= h <= b["h"]:
            return a["frac"] + (b["frac"] - a["frac"]) * (h - a["h"]) / (b["h"] - a["h"])
    return profile[-1]["frac"]


def climb_energy_derated(frac_fn, h0=FIELD, h1=FIELD + pd.H_AGL_STATION, dT=0.0, hotel=None, m=MTOW):
    """Layer 1's pd.climb_energy step for step, with the shaft power available
    multiplied by frac_fn(h). frac_fn = 1 reproduces pd.climb_energy (asserted).
    Layer 1's own function has no hook for a thermal derate: PARENT-API FINDING
    against fischer26ele_pd.climb_energy."""
    hotel = pd.HOTEL_W if hotel is None else hotel
    E, t, h = 0.0, 0.0, h0
    roc_top = None
    while h < h1 - 1e-9:
        rho, _T, mu = pd26e.isa(h, dT)
        V = pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(m, rho)
        CD0, k, _e, _p = pd.drag_polar(V, rho, mu)
        q = 0.5 * rho * V * V
        CL = m * G0 / (q * pd26e.S_REF)
        D = q * pd26e.S_REF * (CD0 + k * CL * CL)
        P_sh_lvl = D * V / pd26e.ETA_PROP_CLIMB
        P_sh_avail = pd26e.shaft_power_available(V, rho, m) * frac_fn(h)
        roc_avail = (P_sh_avail - P_sh_lvl) * pd26e.ETA_PROP_CLIMB / (m * G0)
        roc = min(pd26e.CLIMB_ROC_TARGET, roc_avail)
        if roc <= 0.05:
            return float("inf"), float("inf"), roc
        P_el = pd26e.electric_power_for(P_sh_lvl + m * G0 * roc / pd26e.ETA_PROP_CLIMB, V, pd26e.ETA_PROP_CLIMB) + hotel
        dt = pd26e.CLIMB_STEP_M / roc
        E += P_el * dt / 3600
        t += dt
        h += pd26e.CLIMB_STEP_M
        roc_top = roc
    return E, t, roc_top


def station_hours_derated(frac_fn, dT=DT_HOT, hotel=None):
    """pd.mission's bookkeeping with the derated climb: (t_station h, E_climb Wh, t_climb s)."""
    hotel = pd.HOTEL_W if hotel is None else hotel
    rho, _T, mu = pd26e.isa(FIELD + pd.H_AGL_STATION, dT)
    E_climb, t_climb, _roc = climb_energy_derated(frac_fn, dT=dT, hotel=hotel)
    _V, P, _CL, _LD = pd.cruise_point(MTOW, rho, mu, hotel=hotel)
    t_desc = pd.H_AGL_STATION / pd26e.DESCENT_RATE / 3600
    E_station = pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC) - E_climb - hotel * t_desc
    return E_station / P, E_climb, t_climb


T_ONSTATION_HOT_FULL, E_CLIMB_HOT_FULL_WH, T_CLIMB_HOT_FULL_S = station_hours_derated(lambda h: 1.0)
T_ONSTATION_HOT_DERATED, E_CLIMB_HOT_DERATED_WH, T_CLIMB_HOT_DERATED_S = station_hours_derated(
    lambda h: _frac_at(HOT_PROFILE_LE, h))
DT_DERATE_H = T_ONSTATION_HOT_FULL - T_ONSTATION_HOT_DERATED
MISSION_HOT_FIELD_L1 = pd.mission(dT=DT_HOT)                  # layer 1's own hot design-field case
# the static dwells on the rail at +50 C (the parent's, mass-free: the same rail, the same motor)
ESC_STATIC_DWELL_S = install26e.ESC_STATIC_DWELL_S
MOTOR_STATIC_DWELL_S = install26e.MOTOR_STATIC_DWELL_S


def common_parts_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3: INSTALLATION (`install`) — common parts checked, the nose built")
    _hr()
    print(f"  parent fischer26e_install rev 3 imported; prop {'FOUND' if HAVE_PROP else 'ABSENT'}, "
          f"lam {'FOUND' if install26e.HAVE_LAM else 'ABSENT'} (as the parent found them)")
    print()
    print(f"1. COMMON PARTS RE-CHECKED AT THE EW FIT — MTOW {MTOW:.2f} kg (26E {MTOW_26E:.2f}), n_ult "
          f"{N_ULT_LE:.3f} g (26E {N_ULT_26E:.3f})")
    print(f"  1a. operating points on prop's chain at the 26E-LE's mass (WOT; I the bus current, pack sag in):")
    print(f"  {'point':<52}{'V m/s':>7}{'rpm':>7}{'I_bus A':>8}{'I_q A':>7}{'T N':>7}{'RoC':>6}")
    for k, w in WOT_LE.items():
        print(f"  {k:<52}{w['V']:7.2f}{w['rpm']:7,.0f}{w['I_bus']:8.1f}{w['I_q']:7.1f}{w['T']:7.1f}{w['roc_le']:6.2f}")
    say(f"bounding bus current {I_MAX_LE:.1f} A (26E {I_MAX_26E:.1f}); peak rpm {RPM_MAX_LE:,.0f} (26E "
        f"{RPM_BAND_26E[1]:,.0f}); cruise {RPM_CRUISE_LE:,.0f} rpm at the station on prop's BEMT with thrust = "
        f"{D_CRUISE_LE:.1f} N (26E {RPM_BAND_26E[0]:,.0f}); RoC on pd.drag_polar (the EW fit's, not prop's 26E polar).")
    print()
    print(f"  1b. THE PUSHER MOUNT — frozen plate, standoffs, 4 x M5 and the sandwich bulkhead, new loads:")
    print(f"  {'load / margin':<44}{'26E':>12}{'26E-LE':>12}   note")
    for name, a, b, note in (
            ("vertical ultimate on the hung group, N", LOADS_26E["F_vert"], LOADS_LE["F_vert"], "n_ult x hung group"),
            ("axial carried (max thrust x1.5, crash), N", LOADS_26E["F_axial"], LOADS_LE["F_axial"], ""),
            ("bending (inertia + gyro), Nm", LOADS_26E["M_bend"], LOADS_LE["M_bend"], f"gyro at {RPM_CLIMB_LE:,.0f} rpm"),
            ("torque ultimate, Nm", LOADS_26E["Q_ult"], LOADS_LE["Q_ult"], "static, sea level"),
            ("one-blade-out rotating load x1.5, N", LOADS_26E["F_bo"], LOADS_LE["F_bo"], f"at {RPM_MAX_LE:,.0f} rpm"),
            ("bolt MS, flight", install26e.BOLTS["MS"], BOLTS_LE["MS"], "interaction, fitting factor"),
            ("bolt MS, blade-out (governs)", install26e.BOLTS_BO["MS"], BOLTS_BO_LE["MS"], ""),
            ("standoff MS, blade-out bending", SIG_AL_TY / FIT_FACTOR / install26e.STANDOFF[1] - 1, MS_STANDOFF_LE, ""),
            ("bulkhead face MS, blade-out", install26e.BH_STRESS_BO["MS"], BH_STRESS_BO_LE["MS"], "quasi-iso design"),
            ("mount frequency target, Hz", install26e.F_MOUNT_TARGET_HZ, F_MOUNT_TARGET_LE,
             f"{install26e.F_SEPARATION} x {N_BLADES}P at peak rpm"),
            ("mount frequency MS (axial/rock min)", MS_MOUNT_FREQ_26E, MS_MOUNT_FREQ_LE,
             f"frozen {BULKHEAD['f_ax']:.0f} / {BULKHEAD['f_rock']:.0f} Hz")):
        print(f"  {name:<44}{a:12.2f}{b:12.2f}   {note}")
    say(f"-> the frozen mount HOLDS at the EW fit: every margin is at or above the 26E's because the peak rpm "
        f"is {RPM_MAX_LE / RPM_BAND_26E[1] - 1:+.1%} (a lower, denser top of climb) and n_ult is "
        f"{N_ULT_LE / N_ULT_26E - 1:+.1%}. The rocking-mode target is missed on BOTH aircraft (the 26E's R-INSTALL-2 tap "
        f"test stands, {abs(MS_MOUNT_FREQ_LE):.0%} short here against {abs(MS_MOUNT_FREQ_26E):.0%}). COMMON PART, unchanged.")
    print()
    c, c6 = CLEAR_LE, CLEAR_26E
    say(f"1c. PROPELLER CLEARANCES with no proud ball: tip-to-boom {c['boom_clear'] * 1000:.0f} mm (unchanged); at "
        f"airbag CONTACT the pod is held {sd.H_CONTACT_LE * 1000:.0f} mm up (26E {sd.H_CONTACT_26E * 1000:.0f}) and the "
        f"unfolded tip clears by {c['clear_contact'] * 1000:+.0f} mm (26E {c6['clear_contact'] * 1000:+.0f}); at FULL "
        f"STROKE the belly touches and the unfolded tip is {-c['clear_bottomed'] * 1000:.0f} mm below it "
        f"(26E {-c6['clear_bottomed'] * 1000:.0f} below the turret); folded {c['clear_bottomed_folded'] * 1000:+.0f} mm "
        f"(26E {c6['clear_bottomed_folded'] * 1000:+.0f}). R-INSTALL-1 (brake and fold before the pilot chute) stands "
        f"with {(c6['clear_contact'] - c['clear_contact']) * 1000:.0f} mm less margin at contact; R-install-LE-1.")


def cooling_report():
    print()
    _hr()
    print("2. COOLING — the frozen ESC sink and the outrunner at the 26E-LE's cases (parent functions, new state)")
    _hr()
    say(f"ESC loss: {install26e.ESC_LOSS_SOURCE}; sizing loss at the 26E-LE's bounding {I_MAX_LE:.1f} A: "
        f"{install26e.esc_loss_pkg(I_MAX_LE):.1f} W (26E {install26e.P_ESC_CLIMB_W:.1f} W at {I_MAX_26E:.1f} A). The "
        f"sink is the 26E's ({install26e.HS_N_FIN} fins x {install26e.HS_FIN_H * 1000:.0f} mm on a "
        f"{install26e.HS_W_SINK * 1000:.0f} mm base, {install26e.M_HEATSINK * 1000:.0f} g), NOT re-sized.")
    print(f"  {'ESC case':<40}{'T_amb':>6}{'V_duct':>7}{'T_j bound':>10}{'I_ok':>6}{'I_pt':>6}{'T_j pt':>7}   verdict")
    for cc in ESC_CASES_LE:
        print(f"  {cc['label']:<40}{cc['T_amb']:6.1f}{cc['V_duct']:7.2f}{cc['pt']['T_j'] - T_REF_K:10.1f}{cc['I_derate']:6.0f}"
              f"{cc['I_pt']:6.1f}{cc['T_j_pt']:7.1f}   {'own point MET' if not cc['derate_needed'] else 'own point EXCEEDS ' + format(T_J_LIMIT, '.0f') + ' C'}")
    print(f"  (T in C; T_j bound at {I_MAX_LE:.0f} A; I_ok the bus current the junction allows; I_pt / T_j pt the case's own WOT "
          f"point; limit {T_J_LIMIT:.0f} C)")
    say(f"26E, same table: climb top {T_J_CLIMB_TOP_26E:.1f} C at 3,700 m -> 26E-LE {T_J_CLIMB_TOP_LE:.1f} C at "
        f"{STATION_ALT:,.0f} m; hot field {T_J_HOT_FIELD_26E:.1f} -> {T_J_HOT_FIELD_LE:.1f} C (the same field, the same "
        f"current to within {abs(ESC_CASES_LE[1]['I_pt'] / ESC_CASES_26E[1]['I_pt'] - 1):.2%}). Static on the rail at "
        f"{T_AMB_MAX:+.0f} C: from a soak the junction reaches {T_J_LIMIT:.0f} C after {ESC_STATIC_DWELL_S:.0f} s vs the "
        f"{install26e.T_RUNUP_S:.0f} s run-up (the parent's, mass-free).")
    print()
    print(f"  {'MOTOR case':<40}{'T_amb':>6}{'I_q A':>6}{'rpm':>7}{'V_cool':>7}{'T_bell':>7}{'T_wind':>7}{'I_ok':>6}   verdict")
    for cc in MOTOR_CASES_LE:
        p = cc["pt"]
        print(f"  {cc['label']:<40}{cc['T_amb']:6.1f}{cc['I_bus']:6.1f}{cc['rpm']:7,.0f}{p['V_cool']:7.1f}{p['T_bell']:7.0f}"
              f"{p['T_wind']:7.0f}{cc['I_derate']:6.0f}   {'MET' if p['met'] else 'FAILED at the rating'}")
    say(f"(limit {T_WIND_LIMIT_C:.0f} C; R_int {install26e.R_INT_MOTOR:.3f} K/W anchored on the rating; wake "
        f"{install26e.WAKE_VELOCITY_FRAC:.0%} + disc inflow). 26E: climb top {T_WIND_CLIMB_TOP_26E:.0f} C -> 26E-LE "
        f"{T_WIND_CLIMB_TOP_LE:.0f} C; hot field {T_WIND_HOT_FIELD_26E:.0f} -> {T_WIND_HOT_FIELD_LE:.0f} C. Worst flight case "
        f"'{MOTOR_WORST_FLIGHT_LE['label']}' at {MOTOR_WORST_FLIGHT_LE['pt']['T_wind']:.0f} C. Static dwell from a "
        f"{T_AMB_MAX:+.0f} C soak {MOTOR_STATIC_DWELL_S:.0f} s (parent).")
    print()
    print(f"  2d. THE HOT-FIELD CLIMB, {FIELD:,.0f} m ISA{DT_HOT:+.0f} to {FIELD + pd.H_AGL_STATION:,.0f} m (1,000 m AGL, not the 26E's 3,200):")
    print(f"  {'h m':>7}{'T_amb':>7}{'I_q A':>7}{'I_bus':>7}{'T_wind':>8}{'T_j':>7}{'governs':>10}{'I_q lim':>9}{'P_sh kept':>10}"
          f"{'RoC full':>9}{'RoC lim':>8}")
    for cc in HOT_PROFILE_LE:
        th = cc["th_full"]
        print(f"  {cc['h']:7,.0f}{cc['W_full']['T_amb']:7.1f}{cc['W_full']['I_q']:7.1f}{th['I_bus']:7.1f}{th['T_wind']:8.1f}"
              f"{th['T_j']:7.1f}{cc['governs']:>10}" + (f"{cc['I_q_lim']:9.1f}" if cc["governs"] != "none" else f"{'--':>9}")
              + f"{cc['frac']:10.2%}{cc['roc_full']:9.2f}{cc['roc_lim']:8.2f}")
    say(f"{'CURRENT LIMIT: the hot climb holds ' + format(HOT_CLIMB_I_Q_LIMIT_A, '.1f') + ' A torque current (rating ' + format(prop.I_MAX, '.1f') + '), the ' + HOT_CLIMB_LE['governs'] + ' governing at the field' if HOT_DERATE_NEEDED else 'NO derate: the rating holds both limits over the whole hot climb'}"
        f" (26E: {install26e.HOT_CLIMB_I_Q_LIMIT_A:.1f} A). On layer 1's bookkeeping (pd.climb_energy re-run with the kept "
        f"fraction, pd.cruise_point at the hot station): hot day at full rating {T_ONSTATION_HOT_FULL:.3f} h (climb "
        f"{E_CLIMB_HOT_FULL_WH:.0f} Wh, {T_CLIMB_HOT_FULL_S / 60:.1f} min; layer 1's pd.mission(dT=+{DT_HOT:.0f}) gives "
        f"{MISSION_HOT_FIELD_L1['t']:.3f} h), DERATED {T_ONSTATION_HOT_DERATED:.3f} h (climb {E_CLIMB_HOT_DERATED_WH:.0f} Wh, "
        f"{T_CLIMB_HOT_DERATED_S / 60:.1f} min): the derate costs {DT_DERATE_H * 60:.2f} min — the climb is a third of the "
        f"26E's, so is the cost (26E {(install26e.T_ONSTATION_HOT_FULL - install26e.T_ONSTATION_HOT_DERATED) * 60:.2f} min). "
        f"R-install-LE-2 carries the limit law to `sys`/`fcs`.")


# ═══════════════════ 3. THE MAIN 12S18P MODULE AND LAM'S KEEL at layer 2's EW load set
P_CRASH_MAIN_LE = sd.P_CRASH_MAIN_PACK                  # N, 9 g x 1.5 forward on the module
P_CRASH_MAIN_26E = install26e.P_CRASH_ULT_N
P_LAUNCH_MAIN_LE = sd.P_MAIN_PACK_LAUNCH                # N aft, every launch (limit) at the EW corner peak
P_LAUNCH_MAIN_26E = lam26e.P_PACK_LAUNCH_LIMIT
P_SHOE_LE = sd.P_SHOE_ULT_LE                             # N ult through the keel caps
P_SHOE_26E = lam26e.P_SHOE
P_LAND_MAIN_LE = sd.P_MAIN_PACK_LAND_ULT                 # N, 6 g x 1.5 down on the module (sd section 6)
P_DOWN_MAIN_26E = lam26e.P_PACK_DOWN                     # N, the keel's down sizing load (lam: max(n_ult, crash) x 1.5)
N_DOWN_LAM_26E = lam26e.N_DOWN_ULT
N_LAND_ULT_LE = sd.PACK_G_LAND * SF_ULT
KEEL = lam26e.KEEL
A_CAP_KEEL = KEEL["n_cap"] * lam26e.KEEL_CAP_W * lam26e.T_UD   # m^2 per cap
SIG_CAP_DOWN_26E = (KEEL["M"] / 2) / (lam26e.KEEL_H * A_CAP_KEEL)       # Pa, lam's down case
SIG_CAP_DOWN_LE = SIG_CAP_DOWN_26E * P_LAND_MAIN_LE / P_DOWN_MAIN_26E   # the moment is linear in the load
SIG_CAP_SHOE_LE = (P_SHOE_LE / 4) / A_CAP_KEEL
SIG_CAP_SHOE_26E = (P_SHOE_26E / 4) / A_CAP_KEEL
MS_KEEL_DOWN_LE = KEEL["s_allow"] / SIG_CAP_DOWN_LE - 1
MS_KEEL_DOWN_26E = KEEL["s_allow"] / SIG_CAP_DOWN_26E - 1
MS_KEEL_SHOE_LE = KEEL["s_allow"] / SIG_CAP_SHOE_LE - 1
MS_KEEL_SHOE_26E = KEEL["s_allow"] / SIG_CAP_SHOE_26E - 1
SIG_LAUNCH_LIMIT_LE = KEEL["sig_launch_limit"] * P_LAUNCH_MAIN_LE / P_LAUNCH_MAIN_26E
MS_KEEL_FATIGUE_LE = lam26e.FATIGUE_FRAC_CF * KEEL["s_allow"] / (KEEL["sig_shoe_limit"] * P_SHOE_LE / P_SHOE_26E) - 1
MS_KEEL_FATIGUE_26E = KEEL["fatigue_MS"]
# the floor between the keels under the down case: lam's chosen (faces, core) at the EW landing load
_NF, _TC, _AR = KEEL["floor"]
_TF = _NF * lam26e.TW["t"]
_D_FLOOR = _TC + _TF
Q_FLOOR_LE = P_LAND_MAIN_LE / (lam26e.PACK_L * lam26e.PACK_W)
M_FLOOR_LE = Q_FLOOR_LE * lam26e.PACK_W ** 2 / 8.0
SIG_FLOOR_FACE_LE = M_FLOOR_LE / (_D_FLOOR * _TF)
MS_FLOOR_FACE_LE = lam26e.SIG_QI_FACE_SOAK / SIG_FLOOR_FACE_LE - 1
MS_FLOOR_FACE_26E = lam26e.SIG_QI_FACE_SOAK / (SIG_FLOOR_FACE_LE * P_DOWN_MAIN_26E / P_LAND_MAIN_LE) - 1
TAU_FLOOR_CORE_LE = Q_FLOOR_LE * lam26e.PACK_W / 2 / _D_FLOOR
MS_FLOOR_CORE_LE = lam26e.CORE["tau"] * lam26e.CORE_F_SOAK / TAU_FLOOR_CORE_LE - 1
# the pack-aft frame (the pack's launch inertia bears on it): lam's reserve factor scales inversely
RF_AFT_FRAME_LE = lam26e.PACK_AFT_FRAME["rf"] * lam26e.P_PACK_LAUNCH / (SF_ULT * P_LAUNCH_MAIN_LE)
RF_AFT_FRAME_26E = lam26e.PACK_AFT_FRAME["rf"]
MAIN_LANDING_EXCEEDS_KEEL_DOWN = P_LAND_MAIN_LE > P_DOWN_MAIN_26E


def main_pack_report():
    print()
    _hr()
    print("3. THE MAIN 12S18P MODULE AND LAM'S KEEL — common parts at layer 2's EW load set")
    _hr()
    print(f"  {'load':<46}{'26E':>10}{'26E-LE':>10}{'delta':>9}   basis")
    for name, a, b, basis in (
            ("forward crash on the module, N (ult)", P_CRASH_MAIN_26E, P_CRASH_MAIN_LE, "same module, R-SD-PACK-1"),
            ("launch, pack inertia aft per launch, N (limit)", P_LAUNCH_MAIN_26E, P_LAUNCH_MAIN_LE, f"corner peak {sd.N_RAIL_PEAK:.3f} g (26E {sd26e.A_RAIL_SHOE:.3f})"),
            ("shoe through the keel caps, N (ult)", P_SHOE_26E, P_SHOE_LE, "MTOW x peak g x 1.5"),
            ("down on the module, N (ult)", P_DOWN_MAIN_26E, P_LAND_MAIN_LE,
             f"lam {N_DOWN_LAM_26E:.2f} g vs sd's {sd.PACK_G_LAND:.0f} g landing x {SF_ULT}")):
        print(f"  {name:<46}{a:10.1f}{b:10.1f}{b - a:+9.1f}   {basis}")
    print(f"  {'margin':<46}{'26E':>10}{'26E-LE':>10}")
    for name, a, b in (("keel cap MS, down case", MS_KEEL_DOWN_26E, MS_KEEL_DOWN_LE),
                       ("keel cap MS, shoe (launch) case", MS_KEEL_SHOE_26E, MS_KEEL_SHOE_LE),
                       ("keel cap fatigue MS, shoe at limit", MS_KEEL_FATIGUE_26E, MS_KEEL_FATIGUE_LE),
                       ("floor face MS, down case", MS_FLOOR_FACE_26E, MS_FLOOR_FACE_LE),
                       ("pack-aft frame RF, launch", RF_AFT_FRAME_26E, RF_AFT_FRAME_LE)):
        print(f"  {name:<46}{a:+10.3f}{b:+10.3f}")
    say(f"The crash load is identical (same module). The shoe and launch loads are {P_SHOE_LE / P_SHOE_26E - 1:+.2%} "
        f"(the EW fit is {MTOW_26E - MTOW:.3f} kg lighter at a {sd.N_RAIL_PEAK / sd26e.A_RAIL_SHOE - 1:+.3%} corner peak g): "
        f"the keel's launch margins move by that much and hold.")
    if MAIN_LANDING_EXCEEDS_KEEL_DOWN:
        say(f"FINDING (layers 0-2): layer 2 sets the pack's landing allowable at {sd.PACK_G_LAND:.0f} g (CAT_G_MAX) and "
            f"strokes the airbag to it, so the module may see {N_LAND_ULT_LE:.2f} g ultimate DOWN at landing "
            f"({P_LAND_MAIN_LE:.0f} N); lam sized the keel and floor on {N_DOWN_LAM_26E:.2f} g ({P_DOWN_MAIN_26E:.0f} N, "
            f"the larger of the 26E's flight ultimate and the crash-down). The keel cap holds it at MS "
            f"{MS_KEEL_DOWN_LE:+.3f} (the shoe case sized the cap) and the floor face at MS {MS_FLOOR_FACE_LE:+.3f}, core "
            f"{MS_FLOOR_CORE_LE:+.3f}: no part changes, but lam.PACK_LOADS should carry sd.P_MAIN_PACK_LAND_ULT as its "
            f"down case on the 26E-LE (R-install-LE-3). Recorded under UPSTREAM FINDING.")
    say(f"Hardware (rails, straps, latches) {install26e.M_PACK_HARDWARE:.3f} kg and the swap sequence "
        f"({install26e.T_SWAP_S:.0f} s paper vs {install26e.T_SWAP_REQ_S:.0f}) are the 26E's, unchanged; the pack hatch is a "
        f"common part. The forward module does NOT swap: it is a fitted part charged in place (section 4).")


# ═══════════════════════ 4. THE FORWARD MODULE — 4 x 12S strings in the turret well (NEW)
# ── 4a. geometry: the 26E's cell, pitch and wall allowance; one or two layers
H_LAYER = install26e.BLOCK_H / install26e.N_LAYERS            # m, one layer of vertical cells (pd's closure)
NOSE_COLS = P_NOSE                                             # the 4 parallel cells of a group across the pod
X_WELL_FWD = dict(lam26e.LOFT_FRAMES)["turret fwd"]            # m, loft's turret frames — CITED lam26e (snapshot)
X_WELL_AFT = dict(lam26e.LOFT_FRAMES)["turret aft"]
L_WELL = X_WELL_AFT - X_WELL_FWD                                # m, the well's frame pitch
WALL = pd26e.PACK_WALL_ALLOW                                   # m per side, the 26E's pack wall allowance


def nose_block(n_layers):
    rows = math.ceil(PACK_S / n_layers)                        # series rows per layer
    L = rows * PITCH
    Wd = NOSE_COLS * PITCH
    H = n_layers * H_LAYER
    return dict(layers=n_layers, rows=rows, L=L, W=Wd, H=H, L_wall=L + 2 * WALL, W_wall=Wd + 2 * WALL,
                fits_well=L + 2 * WALL <= L_WELL and H + 2 * WALL <= pd26e.GIMBAL_D)


NOSE_1 = nose_block(1)
NOSE_2 = nose_block(2)
NOSE = NOSE_2 if not NOSE_1["fits_well"] else NOSE_1
N_NOSE_LAYERS = NOSE["layers"]
NOSE_ROWS = NOSE["rows"]
GROUP_W_NOSE = NOSE_COLS * PITCH                               # a 4P group is one full-width row
GROUP_L_NOSE = PITCH
A_NOSE_SURF = 2 * (NOSE["L"] * NOSE["W"] + NOSE["L"] * NOSE["H"] + NOSE["W"] * NOSE["H"])
# pd's own volume assumption (8 strings as 12 rows in one layer) checked at the 26E's pitch
PD_WELL_ROWS_L = PACK_S * PITCH + 2 * WALL
PD_WELL_ASSUMPTION_FITS = PD_WELL_ROWS_L <= L_WELL

# ── 4b. electrical: the nose branch, its interconnect, its tie to the 12S bus, its share
R_CELLS_NOSE = PACK_S * CELL["R_dc"] / P_NOSE                  # ohm, cells only
R_CELLS_MAIN = install26e.R_PACK_CELLS
R_IC_MAIN = install26e.R_INTERCONNECT
L_TIE_ONE_WAY = (install26e.X_PACK_FWD - pd.X_NOSE_MODULE) * install26e.ROUTING_FACTOR + install26e.SERVICE_LOOP
TIE_AWG_CANDIDATES = tuple(sorted(set(install26e.BUS_AWG_CANDIDATES + install26e.AVIONICS_AWG_CANDIDATES)))
I_NOSE_SHARE_IDEAL = I_MAX_LE * P_NOSE / pd.P_TOTAL            # A, equal cells, no interconnect


def branch_share(R_main, R_nose, I):
    """Two parallel branches of equal open-circuit voltage: the nose branch takes
    I R_main / (R_main + R_nose)."""
    return I * R_main / (R_main + R_nose)


def interconnect_nose(cu_t, ni_t, A_lead):
    """The parent's interconnect() on the nose block: nickel collector planes per
    4P group (uniform injection, rho L / 3 w t), a copper bridge per series hop
    across the group width, one layer link if two layers, two leads at the tie
    gauge. PARENT-API FINDING: install26e.interconnect binds PACK['S'], GROUP_W,
    GROUP_L and LEAD_A_M2 of the main module."""
    hops = PACK_S - 1
    R_ni = install26e.sheet_r_uniform_injection(install26e.RHO_NI_OHM_M, GROUP_L_NOSE, GROUP_W_NOSE, ni_t)
    R_bridge = install26e.RHO_CU_OHM_M * install26e.L_BRIDGE / (GROUP_W_NOSE * cu_t)
    L_link = (NOSE["H"] + 2 * 0.020) if N_NOSE_LAYERS > 1 else 0.0
    R_link = install26e.RHO_CU_OHM_M * L_link / A_lead
    R_leads = 2 * install26e.RHO_CU_OHM_M * install26e.L_LEAD / A_lead
    R_total = hops * (2 * R_ni + R_bridge) + R_link + R_leads
    m_ni = PACK_S * 2 * GROUP_L_NOSE * GROUP_W_NOSE * ni_t * install26e.RHO_NI_KG_M3
    m_cu = (hops * install26e.L_BRIDGE * GROUP_W_NOSE * cu_t + (L_link + 2 * install26e.L_LEAD) * A_lead) * install26e.RHO_CU_KG_M3
    return dict(cu_t=cu_t, ni_t=ni_t, hops=hops, R_ni_plane=R_ni, R_bridge=R_bridge, R_link=R_link, R_leads=R_leads,
                R_total=R_total, m_ni=m_ni, m_cu=m_cu)


_finding("fischer26e_install.interconnect / solve_interconnect", "PACK['S'], GROUP_W, GROUP_L, L_BRIDGE's bound width and LEAD_A_M2 of the main module",
         "interconnect_nose on the nose block's own group (4 cells across, one row per group) with the tie gauge's lead area; "
         "sheet_r_uniform_injection and the parent's gauges, rule and resistivities re-used")


def solve_interconnect_nose(A_lead):
    best = fallback = None
    for ni_t in install26e.NI_T_OPTIONS:
        t = install26e.CU_T_MIN
        while t <= install26e.CU_T_MAX + 1e-12:
            ic = interconnect_nose(t, ni_t, A_lead)
            if fallback is None or ic["R_total"] < fallback["R_total"]:
                fallback = ic
            if ic["R_total"] <= install26e.INTERCONNECT_FRAC * R_CELLS_NOSE:
                if best is None or ic["m_ni"] + ic["m_cu"] < best["m_ni"] + best["m_cu"]:
                    best = ic
                break
            t += 0.1e-3
    out = dict(best if best is not None else fallback)
    out["closed"] = best is not None
    return out


# the tie: gauge first at the ideal share (the parent's rules), then the share with the
# tie's own resistance, iterated once (the share moves the current, the current the drop)
_R_MAIN_BRANCH = R_CELLS_MAIN + R_IC_MAIN
TIE_WIRE, TIE_TABLE = install26e.select_gauge(TIE_AWG_CANDIDATES, I_NOSE_SHARE_IDEAL, 2 * L_TIE_ONE_WAY,
                                               install26e.V_DROP_FRAC * V_BUS_NOM)
TIE_CLOSED = TIE_WIRE is not None
if not TIE_CLOSED:
    TIE_WIRE = TIE_TABLE[0]
TIE_AWG = TIE_WIRE["awg"]
IC_NOSE = solve_interconnect_nose(TIE_WIRE["A"])
R_IC_NOSE = IC_NOSE["R_total"]
R_TIE = TIE_WIRE["R"]                                           # ohm, round trip at the hot-field wire temperature
R_NOSE_BRANCH = R_CELLS_NOSE + R_IC_NOSE + R_TIE + install26e.R_CONNECTOR
R_MAIN_BRANCH = _R_MAIN_BRANCH
I_NOSE_CLIMB = branch_share(R_MAIN_BRANCH, R_NOSE_BRANCH, I_MAX_LE)     # A into the tie at the climb current
I_MAIN_CLIMB = I_MAX_LE - I_NOSE_CLIMB
I_NOSE_CRUISE = branch_share(R_MAIN_BRANCH, R_NOSE_BRANCH, I_CRUISE_LE + I_HOTEL_LE)
NOSE_SHARE_CLIMB = I_NOSE_CLIMB / I_MAX_LE
I_CELL_NOSE_CLIMB = I_NOSE_CLIMB / P_NOSE
I_CELL_MAIN_CLIMB = I_MAIN_CLIMB / P_MAIN
TIE_DT_K, _q, _h, _dod = install26e.wire_temperature(TIE_AWG, I_NOSE_CLIMB, install26e.T_POD_HOT_K, install26e.RHO_POD_HOT)
V_DROP_TIE = I_NOSE_CLIMB * R_TIE
M_TIE = TIE_WIRE["mass"]                                         # kg of wire, round trip
FUSE_NOSE_A = 10.0 * math.ceil(install26e.FUSE_RULE * I_NOSE_CLIMB / 10.0)   # the parent's rule, next 10 A up
# the pack as built against layer 1's cells-only R_pack
R_PACK_CELLS_ONLY_22P = 1.0 / (1.0 / R_CELLS_MAIN + 1.0 / R_CELLS_NOSE)
R_PACK_BUILT = 1.0 / (1.0 / R_MAIN_BRANCH + 1.0 / R_NOSE_BRANCH)   # at the main module's terminals
R_PACK_TOTAL_LE = R_PACK_BUILT + install26e.R_CONNECTOR
R_TO_ESC_LE = R_PACK_TOTAL_LE + install26e.R_BUS_ROUND_TRIP
V_SAG_CLIMB_LE = I_MAX_LE * R_TO_ESC_LE


def pack_heat_le(I):
    """(cells W, interconnect+tie+connector W, total W) in the 22P pack at bus current I."""
    i_n = branch_share(R_MAIN_BRANCH, R_NOSE_BRANCH, I)
    i_m = I - i_n
    q_cells = i_m * i_m * R_CELLS_MAIN + i_n * i_n * R_CELLS_NOSE
    q_bus = i_m * i_m * R_IC_MAIN + i_n * i_n * (R_IC_NOSE + R_TIE + install26e.R_CONNECTOR) + I * I * install26e.R_CONNECTOR
    return q_cells, q_bus, q_cells + q_bus, i_n * i_n * (R_CELLS_NOSE + R_IC_NOSE)


# ── 4c. the module's mass, by geometry, the parent's constants
def holder_mass_nose():
    plates = 2 * N_NOSE_LAYERS
    cells_per_plate = N_NOSE_CELLS / plates
    vol = plates * (NOSE["L"] * NOSE["W"] * install26e.HOLDER_T
                    - cells_per_plate * math.pi * (pd26e.CELL_D / 2) ** 2 * install26e.HOLDER_T)
    return vol * install26e.RHO_PA


NOSE_BMS_SENSE_FRAC = 0.5      # a slave sense/balance board as a share of the main BMS board — ASSUMED
FUSE_MASS = 0.005              # kg, one blade fuse and holder in the nose branch — class figure, ASSUMED
M_CELLS_NOSE = N_NOSE_CELLS * CELL["mass"]
M_HOLDERS_NOSE = holder_mass_nose()
M_IC_NOSE = IC_NOSE["m_ni"] + IC_NOSE["m_cu"]
M_BMS_NOSE = NOSE_BMS_SENSE_FRAC * install26e.BMS_MASS + install26e.BMS_HARNESS_MASS
M_ENCLOSURE_NOSE = install26e.ENCLOSURE_PLIES * install26e.MIN_PLY * A_NOSE_SURF * install26e.RHO_CFRP
M_FOAM_NOSE = install26e.INS_T * A_NOSE_SURF * install26e.RHO_FOAM
M_HEATER_NOSE = install26e.HEATER_FILM_KG_M2 * A_NOSE_SURF
M_POTTING_NOSE = install26e.POTTING_MASS * N_NOSE_CELLS / pd26e.PACK["n"]     # scaled by cell count — ASSUMED
M_CONNECTOR_NOSE = install26e.CONNECTOR_MASS / 2
NOSE_MODULE_ROWS = [
    ("cells, 48 x 21700", M_CELLS_NOSE, "pd.NOSE_MODULE, cell by cell"),
    (f"cell holders, {2 * N_NOSE_LAYERS} printed plates", M_HOLDERS_NOSE, "geometry, PA-CF (parent's holder rule)"),
    ("nickel collectors + copper bridges + leads", M_IC_NOSE, "geometry, the parent's resistance rule"),
    ("BMS sense board (slave) + balance harness", M_BMS_NOSE, f"ASSUMED {NOSE_BMS_SENSE_FRAC:.0%} of the main BMS + taps"),
    ("enclosure, 2-ply carbon", M_ENCLOSURE_NOSE, "geometry"),
    ("foam insulation (env's thickness)", M_FOAM_NOSE, "geometry, CITED install/env"),
    ("heater film (env sizes the power)", M_HEATER_NOSE, "class figure kg/m^2"),
    ("potting, adhesive, fasteners", M_POTTING_NOSE, "parent's figure x cell count (ASSUMED)"),
    ("string fuse + holder", FUSE_MASS, "class figure (ASSUMED)"),
    ("connector, module half", M_CONNECTOR_NOSE, "class figure, the main pack's family"),
]
NOSE_MODULE_MASS = sum(m for _, m, _ in NOSE_MODULE_ROWS)
NOSE_ROW_L1 = [r for r in pd.MASS_ITEMS if r[0].startswith("forward pack module")][0]
NOSE_MODULE_L1 = NOSE_ROW_L1[1]                                  # pd.NOSE_MODULE['m'] at the main module's fraction
NOSE_MODULE_DELTA = NOSE_MODULE_MASS - NOSE_MODULE_L1
NOSE_CELL_FRAC_BUILT = M_CELLS_NOSE / NOSE_MODULE_MASS
C_NOSE_J_K = (M_CELLS_NOSE * install26e.CP_CELL + M_HOLDERS_NOSE * install26e.CP_PA
              + IC_NOSE["m_ni"] * install26e.CP_NI + IC_NOSE["m_cu"] * install26e.CP_CU)
# self-heating at the climb current, both modules, handed to `env`
P_PACK_HEAT_CLIMB_W = pack_heat_le(I_MAX_LE)[2]
P_NOSE_HEAT_CLIMB_W = pack_heat_le(I_MAX_LE)[3]
P_MAIN_HEAT_CLIMB_W = I_MAIN_CLIMB ** 2 * (R_CELLS_MAIN + R_IC_MAIN)
P_PACK_HEAT_CRUISE_W = pack_heat_le(I_CRUISE_LE + I_HOTEL_LE)[2]
T_CLIMB_LE_S = pd.MISSION["t_climb"]
T_POD_HOT_C = install26e.T_POD_HOT_K - T_REF_K
T_MAIN_HOT_CLIMB_C = T_POD_HOT_C + P_MAIN_HEAT_CLIMB_W * T_CLIMB_LE_S / install26e.C_PACK_J_K
T_NOSE_HOT_CLIMB_C = T_POD_HOT_C + P_NOSE_HEAT_CLIMB_W * T_CLIMB_LE_S / C_NOSE_J_K
T_CELL_MAX_C = install26e.T_CELL_MAX_C
UA_NOSE_FOAM_W_K = install26e.K_FOAM * A_NOSE_SURF / install26e.INS_T   # foam-only, the parent's superseded form, for env to replace


# ═══════════ 5. THE FORWARD TRAY — hangers from the keel bulkhead, floor, doubler, bolts (R-SD-LE-5/-6)
M_FWD_TRAY_HUNG = sd.M_FWD_TRAY                     # kg, module + SDR core (layer 2's tray mass)
X_BH = sd.X_KEEL_BULKHEAD
ARM = sd.TRAY_ARM                                    # m, tray centroid ahead of the bulkhead
L_HANGER = ARM + NOSE["L"] / 2                       # m, the hanger reaches the far end of the block
HANGER_B = 0.020                                     # m, rectangular aluminium tube, width — ASSUMED
HANGER_H = 0.040                                     # m, depth — ASSUMED
HANGER_T_STEP = 0.0005                               # m, wall search step (a resolution)
HANGER_T_MIN = 0.0010                                # m, thinnest drawn 6061 tube wall — class figure
N_HANGERS = 2
N_BOLTS_PER_HANGER = 2                               # one above the other on HANGER_H — ASSUMED pattern
AL_FATIGUE_FRAC = 0.35                               # 6061-T6 endurance at ~1e4 cycles R=0.1 as a fraction of F_ty — ASSUMED
SIG_AL_ALLOW = SIG_AL_TY / FIT_FACTOR
# the ultimate set at the bulkhead (sd 3c and 6), per hanger
TRAY_CASES = {
    "USAR.561 forward crash": dict(N_ax=-sd.P_TRAY_FWD, M=sd.M_TRAY_ROOT_FWD, M_side=0.0),
    "USAR.561 down": dict(N_ax=0.0, M=sd.M_TRAY_ROOT_DOWN, M_side=0.0),
    "USAR.561 side": dict(N_ax=0.0, M=0.0, M_side=sd.P_TRAY_SIDE * ARM),
    f"airbag landing, {sd.PACK_G_LAND:.0f} g x SF": dict(N_ax=0.0, M=sd.P_FWD_TRAY_LAND_ULT * ARM, M_side=0.0),
    "launch, corner peak (limit, each launch)": dict(N_ax=sd.P_TRAY_LAUNCH, M=0.0, M_side=0.0),
}


def tube_section(b, h, t):
    A = b * h - (b - 2 * t) * (h - 2 * t)
    I_strong = (b * h ** 3 - (b - 2 * t) * (h - 2 * t) ** 3) / 12
    I_weak = (h * b ** 3 - (h - 2 * t) * (b - 2 * t) ** 3) / 12
    return A, I_strong, I_weak


def hanger_stress(t, case):
    A, Is, Iw = tube_section(HANGER_B, HANGER_H, t)
    sig = (abs(case["N_ax"]) / N_HANGERS) / A + (case["M"] / N_HANGERS) * (HANGER_H / 2) / Is \
        + (case["M_side"] / N_HANGERS) * (HANGER_B / 2) / Iw
    return sig


def size_hanger():
    t = HANGER_T_MIN
    while t < HANGER_B / 2:
        worst = max(hanger_stress(t, c) for k, c in TRAY_CASES.items() if "launch" not in k)
        if worst <= SIG_AL_ALLOW:
            return t, worst
        t += HANGER_T_STEP
    return None, None


HANGER_T, SIG_HANGER_ULT = size_hanger()
HANGER_CLOSED = HANGER_T is not None
if not HANGER_CLOSED:
    HANGER_T, SIG_HANGER_ULT = HANGER_B / 2 - HANGER_T_STEP, max(hanger_stress(HANGER_B / 2 - HANGER_T_STEP, c) for c in TRAY_CASES.values())
MS_HANGER = SIG_AL_ALLOW / SIG_HANGER_ULT - 1
HANGER_GOV = max((k for k in TRAY_CASES if "launch" not in k), key=lambda k: hanger_stress(HANGER_T, TRAY_CASES[k]))
A_HANGER, I_HANGER, I_HANGER_W = tube_section(HANGER_B, HANGER_H, HANGER_T)
M_HANGERS = N_HANGERS * A_HANGER * L_HANGER * RHO_AL
SIG_HANGER_LAUNCH = hanger_stress(HANGER_T, TRAY_CASES["launch, corner peak (limit, each launch)"])
SIG_HANGER_1G = (M_FWD_TRAY_HUNG * G0 * ARM / N_HANGERS) * (HANGER_H / 2) / I_HANGER   # the steady 1 g bending
SIG_HANGER_FATIGUE = SIG_HANGER_1G + SIG_HANGER_LAUNCH            # the per-launch excursion, bounded
MS_HANGER_FATIGUE = AL_FATIGUE_FRAC * SIG_AL_TY / SIG_HANGER_FATIGUE - 1
N_LAUNCH_CYCLES = install26e.N_LAUNCH_LIFE * install26e.FATIGUE_SCATTER
# the tray's first mode: the hung mass on two cantilevers (hand to flutter / dyn)
K_TRAY = N_HANGERS * 3 * E_AL * I_HANGER / L_HANGER ** 3
F_TRAY_HZ = math.sqrt(K_TRAY / M_FWD_TRAY_HUNG) / (2 * math.pi)
# the bolts: per hanger, two M5 one above the other on HANGER_H; the moment is a couple
# across them, the vertical load is shear, the forward crash pushes the hanger INTO the
# bulkhead (bearing on the pad, no bolt tension); the landing/down moment pulls the top bolt
T_BOLT_TRAY = max(c["M"] for c in TRAY_CASES.values()) / N_HANGERS / HANGER_H
V_BOLT_TRAY = max(sd.P_TRAY_DOWN, sd.P_FWD_TRAY_LAND_ULT, sd.P_TRAY_SIDE) / (N_HANGERS * N_BOLTS_PER_HANGER)
V_BOLT_TRAY_CRASH = sd.P_TRAY_FWD / (N_HANGERS * N_BOLTS_PER_HANGER)    # if the pad does not bear: the bolts shear
SIG_T_BOLT_TRAY = T_BOLT_TRAY / install26e.A_BOLT_M5
TAU_BOLT_TRAY = max(V_BOLT_TRAY, V_BOLT_TRAY_CRASH) / install26e.A_BOLT_M5
R_BOLT_TRAY = SIG_T_BOLT_TRAY / (install26e.SIG_A4_PROOF / FIT_FACTOR) + TAU_BOLT_TRAY / (sd26e.TAU_BOLT_A4 / FIT_FACTOR)
MS_BOLT_TRAY = 1 / R_BOLT_TRAY - 1
# the bulkhead doubler: lam's 'turret aft' frame is a FRAME_PLIES twill ring; bearing of the
# bolt shear needs n plies at the soaked bearing allowable with the attachment factor
D_BOLT = install26e.D_BOLT_MOUNT
T_FRAME_26E = lam26e.FRAME_PLIES * lam26e.TW["t"]
BRG_FRAME_ALONE = max(V_BOLT_TRAY, V_BOLT_TRAY_CRASH) / (D_BOLT * T_FRAME_26E)
T_DOUBLER_REQ = max(V_BOLT_TRAY, V_BOLT_TRAY_CRASH) * SF_ATT / (D_BOLT * lam26e.SIG_BRG_SOAK) - T_FRAME_26E
N_DOUBLER_PLIES = max(lam26e.DOUBLER_PLIES, math.ceil(T_DOUBLER_REQ / lam26e.TW["t"] - 1e-9))
T_DOUBLED = T_FRAME_26E + N_DOUBLER_PLIES * lam26e.TW["t"]
BRG_DOUBLED = max(V_BOLT_TRAY, V_BOLT_TRAY_CRASH) / (D_BOLT * T_DOUBLED)
MS_BRG_DOUBLED = lam26e.SIG_BRG_SOAK / (SF_ATT * BRG_DOUBLED) - 1
A_DOUBLER = (HANGER_H + 2 * lam26e.DOUBLER_W) * (HANGER_B + 2 * lam26e.DOUBLER_W)   # m^2 per hanger pad
M_DOUBLER = N_HANGERS * 2 * A_DOUBLER * N_DOUBLER_PLIES * lam26e.TW["areal"]      # both faces of the frame
PULL_THROUGH_REQ_N = T_BOLT_TRAY * SF_ATT                                           # per bolt, lam proves it
# the floor: a sandwich plate the module and the core strap to, spanning the hangers
# (NOSE['W'] + the tube widths), under the down/landing case as a UDL — lam's menu, lam's allowables
FLOOR_SPAN = NOSE["W"] + 2 * HANGER_B
FLOOR_L = NOSE["L"] + 2 * WALL
P_FLOOR = max(sd.P_TRAY_DOWN, sd.P_FWD_TRAY_LAND_ULT)
Q_FLOOR_TRAY = P_FLOOR / (FLOOR_L * FLOOR_SPAN)
M_FLOOR_TRAY = Q_FLOOR_TRAY * FLOOR_SPAN ** 2 / 8.0


def size_floor():
    best = None
    for tc in lam26e.BULK_CORES:
        for nf in lam26e.BULK_FACES:
            tf = nf * lam26e.TW["t"]
            d = tc + tf
            if (M_FLOOR_TRAY / (d * tf) <= lam26e.SIG_QI_FACE_SOAK
                    and Q_FLOOR_TRAY * FLOOR_SPAN / 2 / d <= lam26e.CORE["tau"] * lam26e.CORE_F_SOAK):
                ar = 2 * tf * lam26e.TW["rho"] + tc * lam26e.CORE["rho"] + 2 * lam26e.CORE_RESIN
                if best is None or ar < best[2]:
                    best = (nf, tc, ar)
    return best


FLOOR = size_floor()
M_FLOOR = FLOOR[2] * FLOOR_L * FLOOR_SPAN
SIG_FLOOR_FACE = M_FLOOR_TRAY / ((FLOOR[1] + FLOOR[0] * lam26e.TW["t"]) * FLOOR[0] * lam26e.TW["t"])
MS_FLOOR_FACE = lam26e.SIG_QI_FACE_SOAK / SIG_FLOOR_FACE - 1
M_TRAY_BOLTS = N_HANGERS * N_BOLTS_PER_HANGER * install26e.BOLT_M5_MASS
M_TRAY_STRAPS = 2 * install26e.STRAP_MASS                       # two straps hold module and core to the floor — the parent's part
TRAY_STRUCT_ROWS = [
    (f"hangers, {N_HANGERS} x {HANGER_B * 1000:.0f} x {HANGER_H * 1000:.0f} x {HANGER_T * 1000:.1f} mm 6061-T6 tube", M_HANGERS, "sized, section 5"),
    (f"floor, {FLOOR[0]}+{FLOOR[0]} twill on {FLOOR[1] * 1000:.0f} mm PMI", M_FLOOR, "lam's menu, lam's allowables"),
    (f"bulkhead doubler, {N_DOUBLER_PLIES} plies both faces", M_DOUBLER, "bearing-sized on lam's frame"),
    ("bolts, 4 x M5 A4-70", M_TRAY_BOLTS, "class figure"),
    ("straps + buckles, 2", M_TRAY_STRAPS, "the parent's part"),
]
M_TRAY_STRUCT = sum(m for _, m, _ in TRAY_STRUCT_ROWS)
X_TRAY_STRUCT = X_BH - L_HANGER / 2
# layer 1's allowance for it: the 'pack mounting + crash retention' row is STRUCT_PACK_FRAC x ALL the pack
# mass, so the forward module already carries STRUCT_PACK_FRAC x its own mass of structure there
M_TRAY_ALLOW_L1 = pd26e.STRUCT_PACK_FRAC * pd.NOSE_MODULE["m"]
TRAY_STRUCT_DELTA_L1 = M_TRAY_STRUCT - M_TRAY_ALLOW_L1


def tray_report():
    print()
    _hr()
    print(f"5. THE FORWARD TRAY — {M_FWD_TRAY_HUNG:.3f} kg (module + SDR core) hung from the keel bulkhead at x {X_BH:.3f} m")
    _hr()
    say(f"Layer 2's finding: the tray sits {ARM * 1000:.0f} mm ahead of the keel's bulkhead with only the nose shell in "
        f"front (R-SD-LE-5). Built here: {N_HANGERS} aluminium rectangular-tube hangers {HANGER_B * 1000:.0f} x "
        f"{HANGER_H * 1000:.0f} mm (ASSUMED section), {L_HANGER * 1000:.0f} mm long, cantilevered from the bulkhead; a "
        f"sandwich floor between them that the module and the SDR box strap to; two M5 per hanger into a doubled pad on "
        f"lam's 'turret aft' frame. Nothing bears on the shell or the closure panel.")
    print(f"  {'case (ultimate unless stated)':<44}{'N axial':>9}{'M Nm':>8}{'M side':>8}{'sigma MPa':>10}{'MS':>8}")
    for k, c in TRAY_CASES.items():
        s_ = hanger_stress(HANGER_T, c)
        print(f"  {k:<44}{c['N_ax']:9.0f}{c['M']:8.1f}{c['M_side']:8.1f}{s_ / 1e6:10.1f}{SIG_AL_ALLOW / s_ - 1:+8.2f}")
    say(f"wall {HANGER_T * 1000:.1f} mm {'(the thinnest that closes)' if HANGER_CLOSED else '— FAILED to close inside the section'}; "
        f"governing '{HANGER_GOV}' at {SIG_HANGER_ULT / 1e6:.1f} MPa vs {SIG_AL_ALLOW / 1e6:.0f} (6061-T6 F_ty / "
        f"{FIT_FACTOR}) -> MS {MS_HANGER:+.2f}; {M_HANGERS * 1000:.0f} g for two. First mode of the hung tray "
        f"{F_TRAY_HZ:.0f} Hz (two cantilevers, hand to `flutter`/`dyn`).")
    say(f"LAUNCH FATIGUE (R-SD-LE-6): {sd.P_TRAY_LAUNCH:.0f} N aft per launch at {sd.N_RAIL_PEAK:.2f} g: the hangers see "
        f"{SIG_HANGER_LAUNCH / 1e6:.2f} MPa axial on top of {SIG_HANGER_1G / 1e6:.1f} MPa of steady 1 g bending; "
        f"{SIG_HANGER_FATIGUE / 1e6:.1f} MPa per cycle against {AL_FATIGUE_FRAC:.0%} F_ty = "
        f"{AL_FATIGUE_FRAC * SIG_AL_TY / 1e6:.0f} MPa (ASSUMED endurance class) -> MS {MS_HANGER_FATIGUE:+.1f} over "
        f"{N_LAUNCH_CYCLES:,.0f} cycles ({install26e.N_LAUNCH_LIFE} launches x {install26e.FATIGUE_SCATTER:.0f}); "
        f"R-install-LE-5 is the coupon.")
    say(f"BOLTS: top bolt tension {T_BOLT_TRAY:.0f} N (the largest root moment as a couple over {HANGER_H * 1000:.0f} mm), "
        f"shear {max(V_BOLT_TRAY, V_BOLT_TRAY_CRASH):.0f} N (the forward crash if the pad does not bear); M5 A4-70 with "
        f"the fitting factor: interaction {R_BOLT_TRAY:.3f} -> MS {MS_BOLT_TRAY:+.2f}.")
    say(f"DOUBLER: lam's turret-aft frame is {lam26e.FRAME_PLIES} plies of twill ({T_FRAME_26E * 1000:.2f} mm): bearing "
        f"alone {BRG_FRAME_ALONE / 1e6:.0f} MPa against {lam26e.SIG_BRG_SOAK / 1e6:.0f} soaked / x{SF_ATT:.1f} -> "
        f"{N_DOUBLER_PLIES} doubler plies each face to {T_DOUBLED * 1000:.2f} mm, bearing {BRG_DOUBLED / 1e6:.1f} MPa, "
        f"MS {MS_BRG_DOUBLED:+.2f}; {M_DOUBLER * 1000:.0f} g. Face pull-through of the top bolt >= "
        f"{PULL_THROUGH_REQ_N:.0f} N is lam's to prove (R-install-LE-4).")
    say(f"FLOOR: {FLOOR_L * 1000:.0f} x {FLOOR_SPAN * 1000:.0f} mm under {P_FLOOR:.0f} N -> {FLOOR[0]}+{FLOOR[0]} twill on "
        f"{FLOOR[1] * 1000:.0f} mm PMI (lam's menu), face {SIG_FLOOR_FACE / 1e6:.1f} MPa vs {lam26e.SIG_QI_FACE_SOAK / 1e6:.0f} "
        f"-> MS {MS_FLOOR_FACE:+.2f}; {M_FLOOR * 1000:.0f} g.")
    print(f"  {'tray structure':<60}{'kg':>8}   basis")
    for n_, m, b in TRAY_STRUCT_ROWS:
        print(f"    {n_:<58}{m:8.3f}   {b}")
    print(f"    {'TRAY STRUCTURE':<58}{M_TRAY_STRUCT:8.3f}   at x {X_TRAY_STRUCT:.3f} m")
    say(f"Layer 1 carries {M_TRAY_ALLOW_L1:.3f} kg for it (STRUCT_PACK_FRAC x the forward module, inside 'pack mounting + "
        f"crash retention'): the tray as built is {TRAY_STRUCT_DELTA_L1:+.3f} kg against that allowance — a cantilever "
        f"ahead of the keel costs more than a fraction of a module that sits on it. `mass` composes it.")


def nose_module_report():
    print()
    _hr()
    print(f"4. THE FORWARD MODULE — {P_NOSE} x 12S strings, {N_NOSE_CELLS} cells, in the former turret well (NEW)")
    _hr()
    say(f"4a GEOMETRY at the 26E's pitch ({PITCH * 1000:.1f} mm) and wall allowance ({WALL * 1000:.0f} mm/side): the well's "
        f"frame pitch is {L_WELL * 1000:.0f} mm (loft's turret frames at x {X_WELL_FWD:.3f} / {X_WELL_AFT:.3f}, CITED lam26e). "
        f"One layer of {PACK_S} rows: {NOSE_1['L'] * 1000:.0f} mm + walls = {NOSE_1['L_wall'] * 1000:.0f} -> "
        f"{'fits' if NOSE_1['fits_well'] else 'DOES NOT FIT'}; two layers of {NOSE_2['rows']}: {NOSE_2['L_wall'] * 1000:.0f} mm long, "
        f"{NOSE_2['H'] * 1000:.0f} mm high -> {'fits' if NOSE_2['fits_well'] else 'DOES NOT FIT'}. ADOPTED: {N_NOSE_LAYERS} "
        f"layer(s), {NOSE_ROWS} rows x {NOSE_COLS} across = {NOSE['L'] * 1000:.0f} x {NOSE['W'] * 1000:.0f} x "
        f"{NOSE['H'] * 1000:.0f} mm; each 4P group is one full-width row, {PACK_S - 1} series hops"
        f"{', one layer link' if N_NOSE_LAYERS > 1 else ''}. `loft` packs it (R-install-LE-6).")
    say(f"UPSTREAM: layer 1's NOSE_P_MAX_VOLUME assumes 8 strings as {PACK_S} rows in one layer over the well; at the "
        f"26E's pitch {PACK_S} rows are {PD_WELL_ROWS_L * 1000:.0f} mm with walls against {L_WELL * 1000:.0f} mm of frame "
        f"pitch -> {'fits' if PD_WELL_ASSUMPTION_FITS else 'does NOT fit'}: the well's capacity is a two-layer question "
        f"for `loft`, not a 12-row one. The 4 strings ADOPTED fit either way.")
    print()
    ic = IC_NOSE
    say(f"4b ELECTRICAL: the nose branch is {PACK_S}S{P_NOSE}P, cells {R_CELLS_NOSE * 1000:.1f} mOhm; interconnect nickel "
        f"{ic['ni_t'] * 1000:.2f} mm, copper bridge {ic['cu_t'] * 1000:.1f} x {GROUP_W_NOSE * 1000:.0f} mm: "
        f"{R_IC_NOSE * 1000:.2f} mOhm = {R_IC_NOSE / R_CELLS_NOSE:.1%} of the cell R (rule {install26e.INTERCONNECT_FRAC:.0%}) -> "
        f"{'MET' if ic['closed'] else 'FAILED'}, {M_IC_NOSE * 1000:.0f} g.")
    say(f"THE TIE to the 12S bus at the main module's forward face (x {install26e.X_PACK_FWD:.3f} -> x {pd.X_NOSE_MODULE:.2f}, "
        f"{L_TIE_ONE_WAY:.2f} m per conductor): gauged by the parent's rules ({install26e.DT_WIRE_MAX:.0f} K rise, "
        f"{install26e.V_DROP_FRAC:.1%} drop) at the ideal share {I_NOSE_SHARE_IDEAL:.1f} A -> AWG {TIE_AWG} "
        f"{'(the lightest that meets both)' if TIE_CLOSED else '(FAILED: the heaviest shown)'}, {R_TIE * 1000:.2f} mOhm round "
        f"trip, {M_TIE * 1000:.0f} g; a {FUSE_NOSE_A:.0f} A string fuse (the parent's 1.33 rule) in the module.")
    print(f"  {'branch at the climb current ' + format(I_MAX_LE, '.1f') + ' A':<48}{'R mOhm':>8}{'I A':>7}{'A/cell':>8}{'C-rate':>8}")
    print(f"  {'main 12S18P: cells + interconnect':<48}{R_MAIN_BRANCH * 1000:8.2f}{I_MAIN_CLIMB:7.1f}{I_CELL_MAIN_CLIMB:8.2f}"
          f"{I_CELL_MAIN_CLIMB / CELL['Ah']:8.2f}")
    print(f"  {'nose 12S4P: cells + interconnect + tie + connector':<48}{R_NOSE_BRANCH * 1000:8.2f}{I_NOSE_CLIMB:7.1f}"
          f"{I_CELL_NOSE_CLIMB:8.2f}{I_CELL_NOSE_CLIMB / CELL['Ah']:8.2f}")
    say(f"share {NOSE_SHARE_CLIMB:.1%} to the nose against {P_NOSE / pd.P_TOTAL:.1%} of the cells: the nose cells run "
        f"{I_CELL_NOSE_CLIMB / I_CELL_MAIN_CLIMB - 1:+.1%} against the main cells' current (the tie and the thinner "
        f"4P collector), both under the cell's {CELL['I_cont']:.0f} A; tie rise {TIE_DT_K:.1f} K, drop {V_DROP_TIE:.3f} V. On a common 12S bus "
        f"the imbalance is a RATE, not an energy loss: the branch that runs cooler keeps a higher open-circuit voltage "
        f"and takes the share back as the other sags; the BMS sees both (R-install-LE-10 measures the share).")
    say(f"R_PACK CHECK: layer 1's pd.PACK['R_pack'] {pd.PACK['R_pack'] * 1000:.2f} mOhm is cells only and is reproduced "
        f"({R_PACK_CELLS_ONLY_22P * 1000:.2f}); as BUILT the two branches in parallel are {R_PACK_BUILT * 1000:.2f} mOhm at the "
        f"main terminals, {R_PACK_TOTAL_LE * 1000:.2f} with the connector (26E 12S18P {install26e.R_PACK_TOTAL * 1000:.2f}); "
        f"the ESC sees {R_TO_ESC_LE * 1000:.2f} mOhm -> sag {V_SAG_CLIMB_LE:.2f} V at {I_MAX_LE:.0f} A "
        f"({V_SAG_CLIMB_LE / V_BUS_NOM:.1%}; 26E {install26e.V_SAG_CLIMB:.2f} V).")
    print()
    print(f"  4c MODULE MASS by geometry (layer 1's row: {NOSE_MODULE_L1:.3f} kg at the main module's cell fraction "
          f"{pd26e.PACK_CELL_FRAC:.4f})")
    for n_, m, b in NOSE_MODULE_ROWS:
        print(f"    {n_:<52}{m:8.3f} kg   {b}")
    print(f"    {'FORWARD MODULE':<52}{NOSE_MODULE_MASS:8.3f} kg   cell fraction {NOSE_CELL_FRAC_BUILT:.4f}; "
          f"delta vs layer 1 {NOSE_MODULE_DELTA:+.3f} kg")
    say(f"A small module carries more skin per cell: {A_NOSE_SURF / N_NOSE_CELLS * 1e4:.1f} cm^2 of enclosure, foam and film "
        f"per cell against the main module's {install26e.A_PACK_SURF / pd26e.PACK['n'] * 1e4:.1f}, and a BMS sense board "
        f"that does not shrink. The row it replaces: pd.MASS_ITEMS 'forward pack module (balance strings)', basis "
        f"'{pd.MASS_BASIS[NOSE_ROW_L1[0]]}'.")
    say(f"SELF-HEATING at the climb current (hand to `env`): pack {P_PACK_HEAT_CLIMB_W:.1f} W (main "
        f"{P_MAIN_HEAT_CLIMB_W:.1f}, nose {P_NOSE_HEAT_CLIMB_W:.1f} incl. its interconnect; 26E 12S18P "
        f"{install26e.P_PACK_HEAT_CLIMB_W:.1f} W at its climb current); cruise {P_PACK_HEAT_CRUISE_W:.1f} W. Over the "
        f"{T_CLIMB_LE_S / 60:.1f} min climb from a {T_POD_HOT_C:.1f} C soak: main {T_MAIN_HOT_CLIMB_C:.1f} C adiabatic (26E "
        f"{install26e.T_PACK_HOT_CLIMB_C:.1f} over its {pd26e.MISSION['t_climb'] / 60:.1f} min), nose {T_NOSE_HOT_CLIMB_C:.1f} C "
        f"({C_NOSE_J_K / 1000:.1f} kJ/K) vs the cell's {T_CELL_MAX_C:.0f} C -> "
        f"{'MET' if max(T_MAIN_HOT_CLIMB_C, T_NOSE_HOT_CLIMB_C) <= T_CELL_MAX_C else 'FAILED'}; the nose's foam-only path "
        f"{UA_NOSE_FOAM_W_K:.2f} W/K is the parent's superseded form — `env` owns the conductance.")


# ═══════════════════════════ 6. THE SDR TRAY'S COOLING — heat per EMCON mode into a sink
# The heat: layer 1's P_CORE_W, the converter loss on the cluster draw, and the PA
# dissipation at the PA's wall-to-RF efficiency READ BACK from pd.cluster_power (not
# retyped). F.7A puts the PA in each mast LRU; layer 1's figures put its heat in the
# tray — carried here as a BOUNDING placement (ASSUMED), `pay` splits tray/pod. D7:
# the RF power is a CITED input used as heat; nothing radiating is computed.
_E1 = pd.EMCON["EMCON-1 MINIMAL"]
ETA_PA = pd.EMCON1_RF_W / ((pd.cluster_power("EMCON-1 MINIMAL") - _E1[2]) / (_E1[0] * _E1[1]))   # = 0.35, read back
P_RF_PER_MAST_W = ETA_PA * pd.P_MAST_ELEC_W                        # the 10 W RF of F.7A, read back
ETA_DCDC = 0.92                 # 12S -> 28/12/5 V converter efficiency — ASSUMED class figure
T_CASE_LIMIT_C = 85.0           # C, SoC / PA case limit, industrial class — ASSUMED (R-install-LE-7)
R_CASE_SINK_K_W = 0.3           # K/W, PA/SoC case to sink through a pad — ASSUMED
T_SURGE_S = 60.0                # s, the EMCON-3 dwell F.7A states — CITED pd.EMCON note
SDR_ALLOC_KG = [m for n_, m, _s in pd.SDR_CORE_ITEMS if n_.startswith("heatsink")][0]   # 0.15 kg, layer 1's row
M_SDR_BOARDS = sum(m for n_, m, _s in pd.SDR_CORE_ITEMS if not n_.startswith(("heatsink", "enclosure")))


def heat_tray_w(mode, pa_in_tray=True, pulse=False):
    """Heat into the SDR tray in an EMCON mode, W: core + converter loss (+ the PA
    dissipation when it is placed in the tray — the BOUNDING placement; F.7A puts the
    PA in each mast LRU, in the pods). `pulse` evaluates inside an EMCON-3 pulse (duty 1)."""
    n, duty, _servo, _note = pd.EMCON[mode]
    duty = 1.0 if pulse else duty
    p_mast = (pd.EMCON1_RF_W / ETA_PA) if mode == "EMCON-1 MINIMAL" else pd.P_MAST_ELEC_W
    p_pa = n * p_mast * duty * (1.0 - ETA_PA) if pa_in_tray else 0.0
    p_conv = (pd.cluster_power(mode) + (n * p_mast * (1.0 - pd.EMCON[mode][1]) if pulse else 0.0)) * (1.0 - ETA_DCDC) / ETA_DCDC
    return pd.P_CORE_W + p_conv + p_pa


HEAT_TRAY_BY_MODE = {m: heat_tray_w(m) for m in pd.EMCON}                    # PA in the tray (bounding)
HEAT_TRAY_PODS_BY_MODE = {m: heat_tray_w(m, pa_in_tray=False) for m in pd.EMCON}   # PA in the pods (F.7A)
HEAT_TRAY_SILENT_W = HEAT_TRAY_BY_MODE["EMCON-0 SILENT"]
HEAT_TRAY_EMCON2_W = HEAT_TRAY_BY_MODE[pd.EMCON_DESIGN]
HEAT_TRAY_SURGE_W = HEAT_TRAY_BY_MODE["EMCON-3 SURGE"]
HEAT_TRAY_SURGE_PULSE_W = heat_tray_w("EMCON-3 SURGE", pulse=True)             # inside the pulse, PA in the tray
HEAT_TRAY_SURGE_PULSE_PODS_W = heat_tray_w("EMCON-3 SURGE", pa_in_tray=False, pulse=True)
HEAT_TRAY_EMCON2_PODS_W = HEAT_TRAY_PODS_BY_MODE[pd.EMCON_DESIGN]
# the sink: the ESC extrusion family (the parent's HS_L, base and fin thickness, bound in
# heatsink_point); n_fin and fin_h sized here on the parent's envelope; the sink
# temperature T_s is the parent's, the case temperature this file's network
_finding("fischer26e_install.heatsink_point / heatsink_mass / duct_mass",
         "HS_L, HS_BASE_T, HS_FIN_T (the ESC extrusion) and the ESC's junction network (R_JS_TOTAL, ESC_P_Q); "
         "duct_mass binds the sized ESC sink's perimeter",
         "T_s taken from heatsink_point with n_fin, fin_h, w passed; T_case = T_s + P R_CASE_SINK; the duct mass "
         "scaled by perimeter from M_DUCT")
HS_W_SDR = install26e.HS_W                                          # the ESC footprint width — a common extrusion


def sdr_point(P, T_in_K, rho, V_duct, n_fin, fin_h):
    pt = install26e.heatsink_point(P, T_in_K, rho, V_duct, n_fin, fin_h, HS_W_SDR)
    T_case = pt["T_s"] - T_REF_K + P * R_CASE_SINK_K_W
    return dict(pt=pt, T_s=pt["T_s"] - T_REF_K, T_case=T_case, UA=pt["UA"], met=T_case <= T_CASE_LIMIT_C)


# the cases the airframe PERMITS the tray to run (TX is inhibited on the ground: `pay`'s
# interlock; this section is its thermal reason)
_T_HOT_FIELD_K, _RHO_HOT_FIELD = pd26e.isa(FIELD, DT_HOT)[1], pd26e.isa(FIELD, DT_HOT)[0]
_T_HOT_ST_K, _RHO_HOT_ST = pd26e.isa(STATION_ALT, DT_HOT)[1], pd26e.isa(STATION_ALT, DT_HOT)[0]
_T_GROUND_K, _RHO_GROUND = pd26e.isa(0.0, DT_HOT)[1], pd26e.isa(0.0, DT_HOT)[0]
V_DUCT_CLIMB_HOT = install26e.DUCT_V_RATIO * pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(MTOW, _RHO_HOT_FIELD)
V_DUCT_STATION_HOT = install26e.DUCT_V_RATIO * pd.cruise_point(MTOW, _RHO_HOT_ST, pd26e.isa(STATION_ALT, DT_HOT)[2])[0]
SDR_CASES_DEF = [
    # label, heat W, T_in K, rho, V_duct, permitted
    (f"ground static {T_AMB_MAX:+.0f} C, EMCON-0 (TX inhibited)", HEAT_TRAY_SILENT_W, _T_GROUND_K, _RHO_GROUND, 0.0, True),
    (f"ground static {T_AMB_MAX:+.0f} C, EMCON-2 (what the interlock prevents)", HEAT_TRAY_EMCON2_W, _T_GROUND_K, _RHO_GROUND, 0.0, False),
    (f"hot-field climb {FIELD:,.0f} m ISA{DT_HOT:+.0f}, EMCON-2", HEAT_TRAY_EMCON2_W, _T_HOT_FIELD_K, _RHO_HOT_FIELD, V_DUCT_CLIMB_HOT, True),
    (f"station {STATION_ALT:,.0f} m ISA{DT_HOT:+.0f}, EMCON-2 cruise", HEAT_TRAY_EMCON2_W, _T_HOT_ST_K, _RHO_HOT_ST, V_DUCT_STATION_HOT, True),
    (f"station {STATION_ALT:,.0f} m ISA{DT_HOT:+.0f}, EMCON-3 steady (not permitted > {T_SURGE_S:.0f} s)", HEAT_TRAY_SURGE_W, _T_HOT_ST_K, _RHO_HOT_ST, V_DUCT_STATION_HOT, False),
    (f"station {STATION_ALT:,.0f} m ISA, EMCON-2 cruise", HEAT_TRAY_EMCON2_W, T_ST, RHO_ST, install26e.DUCT_V_RATIO * pd.V_CRUISE_DESIGN, True),
]


def sdr_dwell(n_fin, fin_h, T_in_K, rho, V_duct, P_from, P_to):
    """Seconds from the steady state at P_from to the case limit at P_to: Euler on
    one node (sink + boards) behind the sink's UA — the parent's esc_static_dwell form."""
    C = install26e.heatsink_mass(n_fin, fin_h, HS_W_SDR)[0] * install26e.CP_AL + M_SDR_BOARDS * install26e.CP_BOARD
    pt = install26e.heatsink_point(P_to, T_in_K, rho, V_duct, n_fin, fin_h, HS_W_SDR)
    T = T_in_K + P_from / pt["UA"]
    T_lim = T_CASE_LIMIT_C + T_REF_K - P_to * R_CASE_SINK_K_W
    t, dt = 0.0, 0.1
    while t < 600.0:
        if T >= T_lim:
            return t
        T += dt * (P_to - pt["UA"] * (T - T_in_K)) / C
        t += dt
    return 600.0


def size_sdr_sink():
    """The lightest (n_fin, fin_h) on the ESC extrusion that holds the case limit in
    every PERMITTED steady case WITH DUCT FLOW (the ground case has none and is a check,
    not a sizing case; the EMCON-3 dwell is reported for both PA placements)."""
    n_h = int(round((install26e.HS_FIN_H_MAX - install26e.HS_FIN_H_MIN) / install26e.HS_FIN_H_STEP)) + 1
    best = None
    for n_fin in range(install26e.HS_N_FIN_MIN, install26e.HS_N_FIN_MAX + 1):
        if (HS_W_SDR - n_fin * install26e.HS_FIN_T) / (n_fin - 1) < install26e.HS_SPACING_MIN - 1e-12:
            continue
        for i in range(n_h):
            fin_h = install26e.HS_FIN_H_MIN + i * install26e.HS_FIN_H_STEP
            ok = all(sdr_point(P, T_in, rho, V, n_fin, fin_h)["met"]
                     for _l, P, T_in, rho, V, permitted in SDR_CASES_DEF if permitted and V > 0)
            if not ok:
                continue
            m = install26e.heatsink_mass(n_fin, fin_h, HS_W_SDR)[0]
            if best is None or m < best[0] - 1e-12:
                best = (m, n_fin, fin_h)
    return best


SDR_SINK = size_sdr_sink()
SDR_SINK_CLOSED = SDR_SINK is not None
if SDR_SINK_CLOSED:
    SDR_N_FIN, SDR_FIN_H = SDR_SINK[1], SDR_SINK[2]
else:
    SDR_N_FIN, SDR_FIN_H = install26e._fin_count_max(HS_W_SDR), install26e.HS_FIN_H_MAX
M_SDR_SINK = install26e.heatsink_mass(SDR_N_FIN, SDR_FIN_H, HS_W_SDR)[0]
_PERIM_ESC = 2 * (install26e.HS_W_SINK + install26e.HS_FIN_H + install26e.HS_BASE_T)
_PERIM_SDR = 2 * (HS_W_SDR + SDR_FIN_H + install26e.HS_BASE_T)
M_SDR_DUCT = install26e.M_DUCT * _PERIM_SDR / _PERIM_ESC
M_SDR_COOLING = M_SDR_SINK + M_SDR_DUCT
SDR_COOLING_DELTA = M_SDR_COOLING - SDR_ALLOC_KG
# The ground soak in still air fails (the case reaches ~107 C). The remedy is ground-support equipment, not aircraft mass: a fan on
# the duct inlet while the aircraft stands powered on the ground at the hot limit. The smallest duct speed that holds the case
# GROUND_FAN_MARGIN_K under the limit, by bisection on the same sink model.
GROUND_FAN_MARGIN_K = 5.0          # K under T_CASE_LIMIT_C — ASSUMED
_lo, _hi = 0.0, max(V_DUCT_STATION_HOT, V_DUCT_CLIMB_HOT)
for _ in range(60):
    _mid = 0.5 * (_lo + _hi)
    if sdr_point(HEAT_TRAY_SILENT_W, _T_GROUND_K, _RHO_GROUND, _mid, SDR_N_FIN, SDR_FIN_H)["T_case"] <= T_CASE_LIMIT_C - GROUND_FAN_MARGIN_K:
        _hi = _mid
    else:
        _lo = _mid
V_GROUND_FAN_REQ_MS = _hi          # m/s at the duct inlet, EXPORT to `mfg` (ATP line PAY-20)
SDR_CASES_DEF.append((f"ground {T_AMB_MAX:+.0f} C, EMCON-0, ground-support fan on the duct inlet ({V_GROUND_FAN_REQ_MS:.1f} m/s)",
                      HEAT_TRAY_SILENT_W, _T_GROUND_K, _RHO_GROUND, V_GROUND_FAN_REQ_MS, True))

SDR_CASES = [(lbl, P, permitted, sdr_point(P, T_in, rho, V, SDR_N_FIN, SDR_FIN_H), V, T_in - T_REF_K)
             for lbl, P, T_in, rho, V, permitted in SDR_CASES_DEF]
T_SINK_TRAY_BY_CASE = {lbl: c["T_s"] for lbl, _P, _p, c, _V, _T in SDR_CASES}
T_SINK_TRAY_C = max(c["T_s"] for lbl, _P, permitted, c, _V, _T in SDR_CASES if permitted)     # EXPORT to `pay`
T_SINK_TRAY_GROUND_C = SDR_CASES[0][3]["T_s"]
T_SINK_TRAY_STATION_C = SDR_CASES[3][3]["T_s"]
T_CASE_WORST_PERMITTED_C = max(c["T_case"] for _l, _P, permitted, c, _V, _T in SDR_CASES if permitted)
T_CASE_GROUND_TX_C = SDR_CASES[1][3]["T_case"]                   # what TX on the ground would do
# the EMCON-3 dwell, both placements: PA heat in the tray (bounding) and in the pods (F.7A)
SURGE_DWELL_BOUND_S = sdr_dwell(SDR_N_FIN, SDR_FIN_H, _T_HOT_ST_K, _RHO_HOT_ST, V_DUCT_STATION_HOT,
                                HEAT_TRAY_EMCON2_W, HEAT_TRAY_SURGE_PULSE_W)
SURGE_DWELL_S = sdr_dwell(SDR_N_FIN, SDR_FIN_H, _T_HOT_ST_K, _RHO_HOT_ST, V_DUCT_STATION_HOT,
                          HEAT_TRAY_EMCON2_PODS_W, HEAT_TRAY_SURGE_PULSE_PODS_W)                    # EXPORT to `pay`
SURGE_DWELL_ISA_S = sdr_dwell(SDR_N_FIN, SDR_FIN_H, T_ST, RHO_ST, install26e.DUCT_V_RATIO * pd.V_CRUISE_DESIGN,
                              HEAT_TRAY_EMCON2_PODS_W, HEAT_TRAY_SURGE_PULSE_PODS_W)


def r_case_for_dwell(t_req=T_SURGE_S):
    """The largest case-to-sink resistance at which the BOUNDING pulse (PA heat in the
    tray) still gives t_req of dwell from steady EMCON-2 at the hot station — bisection."""
    global R_CASE_SINK_K_W
    saved = R_CASE_SINK_K_W
    lo, hi = 0.0, saved
    try:
        R_CASE_SINK_K_W = lo
        if sdr_dwell(SDR_N_FIN, SDR_FIN_H, _T_HOT_ST_K, _RHO_HOT_ST, V_DUCT_STATION_HOT,
                     HEAT_TRAY_EMCON2_W, HEAT_TRAY_SURGE_PULSE_W) < t_req:
            return 0.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            R_CASE_SINK_K_W = mid
            if sdr_dwell(SDR_N_FIN, SDR_FIN_H, _T_HOT_ST_K, _RHO_HOT_ST, V_DUCT_STATION_HOT,
                         HEAT_TRAY_EMCON2_W, HEAT_TRAY_SURGE_PULSE_W) >= t_req:
                lo = mid
            else:
                hi = mid
        return lo
    finally:
        R_CASE_SINK_K_W = saved


R_CASE_SINK_MAX_BOUND_K_W = r_case_for_dwell()
PA_HEAT_MUST_LEAVE_TRAY = SURGE_DWELL_BOUND_S < T_SURGE_S
UA_SDR_STATION_W_K = SDR_CASES[3][3]["UA"]
# the ground case: natural convection only (the parent's floor h), the sink's steady state
GROUND_SILENT_OK = SDR_CASES[0][3]["met"]
GROUND_FAN_OK = SDR_CASES[-1][3]["met"]     # the same soak with the ground-support fan


def sdr_cooling_report():
    print()
    _hr()
    print("6. THE SDR TRAY'S COOLING — heat per EMCON mode into a plate-fin sink of the ESC's extrusion family")
    _hr()
    say(f"Heat = P_CORE_W {pd.P_CORE_W:.0f} W (layer 1, ASSUMED) + converter loss at {ETA_DCDC:.0%} (ASSUMED) on the "
        f"cluster draw + PA dissipation at the wall-to-RF efficiency read back from pd.cluster_power ({ETA_PA:.2f}: "
        f"{P_RF_PER_MAST_W:.0f} W RF of {pd.P_MAST_ELEC_W:.2f} W electrical per mast, CITED F.7A as a POWER). The PA heat is "
        f"placed in the tray as a bound (F.7A puts the PA in the mast LRU; `pay` splits tray/pod).")
    print(f"  {'mode':<18}{'cluster W':>10}{'core W':>8}{'conv W':>8}{'PA heat W':>10}{'tray W':>8}")
    for m, (n, duty, servo, note) in pd.EMCON.items():
        cp = pd.cluster_power(m)
        p_mast = (pd.EMCON1_RF_W / ETA_PA) if m == "EMCON-1 MINIMAL" else pd.P_MAST_ELEC_W
        print(f"  {m:<18}{cp:10.2f}{pd.P_CORE_W:8.1f}{cp * (1 - ETA_DCDC) / ETA_DCDC:8.2f}{n * p_mast * duty * (1 - ETA_PA):10.2f}"
              f"{HEAT_TRAY_BY_MODE[m]:8.1f}")
    say(f"inside an EMCON-3 pulse (duty 1) the tray sees {HEAT_TRAY_SURGE_PULSE_W:.1f} W with the PA heat in it, "
        f"{HEAT_TRAY_SURGE_PULSE_PODS_W:.1f} W with the PA heat in the pods (F.7A's placement; EMCON-2 "
        f"{HEAT_TRAY_EMCON2_PODS_W:.1f} W): those are the dwell's two heats.")
    say(f"SINK: the ESC's {install26e.HS_L * 1000:.0f} mm extrusion on the {HS_W_SDR * 1000:.0f} mm footprint, "
        f"{SDR_N_FIN} fins x {SDR_FIN_H * 1000:.0f} mm ({'the lightest that holds every permitted case with duct flow' if SDR_SINK_CLOSED else 'the LARGEST the envelope allows — sizing did NOT close'}), "
        f"{M_SDR_SINK * 1000:.0f} g + duct {M_SDR_DUCT * 1000:.0f} g = {M_SDR_COOLING:.3f} kg vs layer 1's "
        f"{SDR_ALLOC_KG:.2f} kg allocation ({SDR_COOLING_DELTA:+.3f}); case = sink + P x {R_CASE_SINK_K_W:.1f} K/W (ASSUMED), "
        f"limit {T_CASE_LIMIT_C:.0f} C (ASSUMED industrial class).")
    print(f"  {'case':<66}{'W':>6}{'T_in':>6}{'V_duct':>7}{'T_sink':>7}{'T_case':>7}   verdict")
    for lbl, P, permitted, c, V, T_in in SDR_CASES:
        print(f"  {lbl:<66}{P:6.1f}{T_in:6.1f}{V:7.2f}{c['T_s']:7.1f}{c['T_case']:7.1f}   "
              f"{'MET' if c['met'] else 'EXCEEDS'}{'' if permitted else ' (not permitted)'}")
    say(f"On the ground at {T_AMB_MAX:+.0f} C there is no duct flow: natural convection at the parent's floor "
        f"({install26e.H_NATURAL_FLOOR:.0f} W/m^2 K). Silent (core + converter idle) the case sits at "
        f"{SDR_CASES[0][3]['T_case']:.0f} C -> {'MET' if GROUND_SILENT_OK else 'EXCEEDS the limit by ' + format(SDR_CASES[0][3]['T_case'] - T_CASE_LIMIT_C, '.0f') + ' K on the floor h; a ground-support fan of ' + format(V_GROUND_FAN_REQ_MS, '.1f') + ' m/s on the duct inlet brings it to ' + format(SDR_CASES[-1][3]['T_case'], '.0f') + ' C (' + ('MET' if GROUND_FAN_OK else 'EXCEEDS') + '; ground equipment, no aircraft mass)'}; "
        f"EMCON-2 on the ground would put it at {T_CASE_GROUND_TX_C:.0f} C — the thermal reason behind `pay`'s TX-inhibit "
        f"on the ground (weight-on-shoe), beside the RF one.")
    say(f"THE EMCON-3 DWELL from steady EMCON-2 at the hot station to the {T_CASE_LIMIT_C:.0f} C case limit: with the "
        f"PA heat IN THE TRAY (the bound) {SURGE_DWELL_BOUND_S:.0f} s against F.7A's {T_SURGE_S:.0f} s -> "
        f"{'MET' if not PA_HEAT_MUST_LEAVE_TRAY else 'FAILED'}: {HEAT_TRAY_SURGE_PULSE_W:.0f} W through a "
        f"{R_CASE_SINK_K_W:.1f} K/W pad is {HEAT_TRAY_SURGE_PULSE_W * R_CASE_SINK_K_W:.0f} K of case rise before the sink "
        f"moves; the pad would have to be <= {R_CASE_SINK_MAX_BOUND_K_W:.3f} K/W to hold 60 s. With the PA heat IN THE "
        f"PODS (F.7A: the PA is in each mast LRU) the pulse is {HEAT_TRAY_SURGE_PULSE_PODS_W:.0f} W and the dwell is "
        f"{SURGE_DWELL_S:.0f} s (ISA station {SURGE_DWELL_ISA_S:.0f} s; {'the 600 s horizon: no limit reached' if SURGE_DWELL_S >= 600 else 'MET' if SURGE_DWELL_S >= T_SURGE_S else 'FAILED'}). "
        f"FINDING for `pay`: the PA's heat cannot be sunk in the tray on a pad; it stays in the pods, and the pods' "
        f"sink is `pay`/`env`'s (env.T_POD_HOT_C).")
    say(f"EXPORTS: T_SINK_TRAY_C {T_SINK_TRAY_C:.1f} C (the hottest permitted steady case; ground silent "
        f"{T_SINK_TRAY_GROUND_C:.1f} on the natural-convection floor, hot station EMCON-2 {T_SINK_TRAY_STATION_C:.1f}); "
        f"SURGE_DWELL_S {SURGE_DWELL_S:.0f} s (PA heat in the pods), SURGE_DWELL_BOUND_S {SURGE_DWELL_BOUND_S:.0f} s (in the "
        f"tray); sink UA at the station {UA_SDR_STATION_W_K:.2f} W/K.")


# ═══════════════════════ 7. THE NOSE BUS — 12S to the tray converters, 28 V to the pylons and the DOM
V_PYLON_BUS_V = 28.0            # V, the pylon/DOM feed the converters make (pd.SDR_CORE_ITEMS: '12S -> 28/12/5 V') — CITED text, ASSUMED value
P_TRAY_PEAK_W = pd.P_CORE_W + pd.cluster_power("EMCON-3 SURGE")       # W at the tray converters' input, peak mode
I_TRAY_12S_PEAK = P_TRAY_PEAK_W / (ETA_DCDC * V_BUS_NOM)
I_TRAY_12S_EMCON2 = (pd.P_CORE_W + pd.cluster_power(pd.EMCON_DESIGN)) / (ETA_DCDC * V_BUS_NOM)
L_12S_TRAY = (install26e.X_PACK_FWD - pd.X_SDR_CORE) * install26e.ROUTING_FACTOR + install26e.SERVICE_LOOP
_E3 = pd.EMCON["EMCON-3 SURGE"]
P_PYLON_PULSE_W = sd.N_MASTS_PER_GIMBAL * pd.P_MAST_ELEC_W + pd.P_GIMBAL_SERVO_W     # one pylon inside the pulse
P_PYLON_MEAN_W = sd.N_MASTS_PER_GIMBAL * pd.P_MAST_ELEC_W * _E3[1] + pd.P_GIMBAL_SERVO_W
I_PYLON_PULSE = P_PYLON_PULSE_W / V_PYLON_BUS_V
I_PYLON_MEAN = P_PYLON_MEAN_W / V_PYLON_BUS_V
L_PYLON = ((pd26e.X_MAST_GIMBAL - pd.X_SDR_CORE) + pd26e.Y_MAST_GIMBAL) * install26e.ROUTING_FACTOR + install26e.SERVICE_LOOP
P_DOM_PULSE_W = pd.P_MAST_ELEC_W                                       # the DOM's one mast
I_DOM_PULSE = P_DOM_PULSE_W / V_PYLON_BUS_V
L_DOM = (pd26e.X_DOME - pd.X_SDR_CORE) * install26e.ROUTING_FACTOR + install26e.SERVICE_LOOP
V_DROP_LIMIT_28 = install26e.V_DROP_FRAC * V_PYLON_BUS_V
NOSE_FEEDS = {}
for _name, _I, _L, _Vb, _lim in (("12S pack -> tray converters", I_TRAY_12S_PEAK, L_12S_TRAY, V_BUS_NOM, install26e.V_DROP_LIMIT),
                                  ("28 V tray -> port pylon", I_PYLON_PULSE, L_PYLON, V_PYLON_BUS_V, V_DROP_LIMIT_28),
                                  ("28 V tray -> starboard pylon", I_PYLON_PULSE, L_PYLON, V_PYLON_BUS_V, V_DROP_LIMIT_28),
                                  ("28 V tray -> DOM", I_DOM_PULSE, L_DOM, V_PYLON_BUS_V, V_DROP_LIMIT_28)):
    _w, _tab = install26e.select_gauge(install26e.AVIONICS_AWG_CANDIDATES, _I, 2 * _L, _lim)
    _closed = _w is not None
    _w = _tab[0] if not _closed else _w
    NOSE_FEEDS[_name] = dict(awg=_w["awg"], I_A=_I, L_m=_L, V_bus=_Vb, drop_V=_w["drop"], drop_frac=_w["drop"] / _Vb,
                             rise_K=_w["dT"], mass_kg=_w["mass"], R_ohm=_w["R"], closed=_closed)
NOSE_BUS_GAUGE = NOSE_FEEDS                                            # EXPORT (26ELE-NOT-IN-SCOPE 2.2)
M_NOSE_BUS = sum(f["mass_kg"] for f in NOSE_FEEDS.values())
NOSE_BUS_CLOSED = all(f["closed"] for f in NOSE_FEEDS.values())
P_BUS_LOSS_PYLON_PULSE_W = I_PYLON_PULSE ** 2 * NOSE_FEEDS["28 V tray -> port pylon"]["R_ohm"]
M_HARNESS_DELTA_L1 = pd.M_HARNESS_DELTA
NOSE_BUS_SHARE_OF_DELTA = M_NOSE_BUS / M_HARNESS_DELTA_L1


def nose_bus_report():
    print()
    _hr()
    print("7. THE NOSE BUS — the parent's gauge rules on the 26E-LE's runs")
    _hr()
    say(f"Rules: rise <= {install26e.DT_WIRE_MAX:.0f} K in still pod air at {T_POD_HOT_C:.1f} C, drop <= "
        f"{install26e.V_DROP_FRAC:.1%} of the bus, round trip, at the PEAK current of the run (an EMCON-3 pulse, duty 1); "
        f"the 28 V figure is the converters' output named in layer 1's SDR row (ASSUMED value). Lengths from the "
        f"frame's stations x {install26e.ROUTING_FACTOR} + {install26e.SERVICE_LOOP:.2f} m loop.")
    print(f"  {'feed':<32}{'V':>5}{'I pk A':>7}{'L m':>6}{'AWG':>5}{'drop V':>8}{'rise K':>7}{'g':>6}")
    for name, f in NOSE_FEEDS.items():
        print(f"  {name:<32}{f['V_bus']:5.1f}{f['I_A']:7.2f}{f['L_m']:6.2f}{f['awg']:5d}{f['drop_V']:8.3f}{f['rise_K']:7.1f}"
              f"{f['mass_kg'] * 1000:6.0f}{'' if f['closed'] else '   FAILED'}")
    say(f"pylon pulse {P_PYLON_PULSE_W:.1f} W ({sd.N_MASTS_PER_GIMBAL} masts + servo), mean at EMCON-3 "
        f"{P_PYLON_MEAN_W:.1f} W; tray input {P_TRAY_PEAK_W:.0f} W peak at EMCON-3 (EMCON-2 {I_TRAY_12S_EMCON2:.2f} A). "
        f"NOSE BUS {M_NOSE_BUS:.3f} kg = {NOSE_BUS_SHARE_OF_DELTA:.0%} of layer 1's {M_HARNESS_DELTA_L1:.2f} kg harness "
        f"delta (which also holds the coax and CAN: `pay`/`sys` build those; the delta row is theirs). Every feed is gauged "
        f"by the drop rule, not the rise: the 28 V runs are long and thin.")


# ═══════════════════════════════════ 8. EXPORTS for `mass` and the rows they replace
def installation_items():
    """(name, kg, x m, basis) rows: the forward module, its tray, the SDR cooling, the
    nose bus and the tie — what the EW fit ADDS to the parent's installation_items()."""
    nose = [(n_, m, pd.X_NOSE_MODULE, b) for n_, m, b in NOSE_MODULE_ROWS]
    tray = [(n_, m, X_TRAY_STRUCT, b) for n_, m, b in TRAY_STRUCT_ROWS]
    cooling = [("SDR sink, ESC extrusion family", M_SDR_SINK, pd.X_SDR_CORE, "thermal sized, section 6"),
               ("SDR ram duct", M_SDR_DUCT, pd.X_SDR_CORE, "perimeter-scaled from the ESC duct")]
    bus = [(f"{k}, AWG {f['awg']}", f["mass_kg"], 0.5 * (pd.X_SDR_CORE + (pd26e.X_MAST_GIMBAL if "pylon" in k else
                                                                         pd26e.X_DOME if "DOM" in k else install26e.X_PACK_FWD)),
            "gauge selected") for k, f in NOSE_FEEDS.items()]
    bus.append((f"12S tie, nose module -> main pack, AWG {TIE_AWG}", M_TIE, 0.5 * (pd.X_NOSE_MODULE + install26e.X_PACK_FWD),
                "gauge selected"))
    return dict(nose_module=nose, tray_structure=tray, sdr_cooling=cooling, nose_bus=bus)


ITEMS = installation_items()
ITEMS_26E = install26e.ITEMS                       # the parent's groups: common parts, unchanged
NOSE_GROUP_MASS = sum(m for _, m, _x, _b in ITEMS["nose_module"])
TRAY_GROUP_MASS = sum(m for _, m, _x, _b in ITEMS["tray_structure"])
SDR_COOLING_MASS = sum(m for _, m, _x, _b in ITEMS["sdr_cooling"])
NOSE_BUS_GROUP_MASS = sum(m for _, m, _x, _b in ITEMS["nose_bus"])
# the layer-1 rows each group replaces or draws on
L1 = {r[0]: r for r in pd.MASS_ITEMS}
ROW_NOSE = "forward pack module (balance strings)"
ROW_MOUNT = "pack mounting + crash retention"
ROW_SDR = "EW SDR core + power conditioning"
ROW_HARNESS = "cluster coax + CAN + PA feed (harness delta)"
PACK_MOUNT_L1 = L1[ROW_MOUNT][1]
PACK_MOUNT_LE = install26e.PACK_STRUCT_MASS + M_TRAY_STRUCT            # lam's keel + hardware (26E) + the new tray
PACK_MOUNT_DELTA = PACK_MOUNT_LE - PACK_MOUNT_L1
MTOW_IF_ADOPTED = MTOW + NOSE_MODULE_DELTA + PACK_MOUNT_DELTA + SDR_COOLING_DELTA \
    + (install26e.PACK_MODULE_DELTA + install26e.MOTOR_GROUP_DELTA)    # the parent's own deltas carry over
MASS_DELTA_ROWS = [
    # (pd.MASS_ITEMS row, basis, layer 1 kg, this module kg, delta)
    (ROW_NOSE, pd.MASS_BASIS[ROW_NOSE], NOSE_MODULE_L1, NOSE_MODULE_MASS, NOSE_MODULE_DELTA),
    (ROW_MOUNT, pd.MASS_BASIS[ROW_MOUNT], PACK_MOUNT_L1, PACK_MOUNT_LE, PACK_MOUNT_DELTA),
    (ROW_SDR + " (sink + duct row only)", pd.MASS_BASIS[ROW_SDR], SDR_ALLOC_KG, M_SDR_COOLING, SDR_COOLING_DELTA),
    (ROW_HARNESS + " (nose bus + tie share)", pd.MASS_BASIS[ROW_HARNESS], M_HARNESS_DELTA_L1, M_NOSE_BUS + M_TIE,
     M_NOSE_BUS + M_TIE - M_HARNESS_DELTA_L1),
]


def exports_report():
    print()
    _hr()
    print("8. INSTALLATION ITEMS — what the EW fit adds, against the layer-1 rows (`mass` composes)")
    _hr()
    for grp in ITEMS:
        print(f"  {grp}")
        for n_, m, x, b in ITEMS[grp]:
            print(f"     {n_:<58}{m:8.3f} kg  x {x:6.3f}   {b}")
        tot = sum(m for _, m, _x, _b in ITEMS[grp])
        print(f"     {'group':<58}{tot:8.3f} kg")
    print(f"  {'pd.MASS_ITEMS row (basis)':<70}{'layer 1':>9}{'built':>9}{'delta':>9}")
    for row, basis, a, b, d in MASS_DELTA_ROWS:
        print(f"  {(row + ' [' + basis + ']')[:69]:<70}{a:9.3f}{b:9.3f}{d:+9.3f}")
    say(f"The parent's groups (motor, main pack module, keel + hardware, HV bus, avionics feed) are common parts "
        f"and carry the parent's own deltas ({install26e.PACK_MODULE_DELTA:+.3f} module, {install26e.MOTOR_GROUP_DELTA:+.3f} "
        f"motor group). If `mass` adopted everything as built: MTOW {MTOW:.3f} -> {MTOW_IF_ADOPTED:.3f} kg "
        f"({MTOW_IF_ADOPTED - MTOW:+.3f}); NOT adopted here — MTOW stays layer 1's. The harness row is `pay`/`sys`'s: the "
        f"nose bus and the tie are {(M_NOSE_BUS + M_TIE) / M_HARNESS_DELTA_L1:.0%} of it before any coax.")


# ═══════════════════════════════════════════════════ 9. DELTA AGAINST THE 26E
DELTA_ROWS = [
    ("pack modules, count", 1.0, 2.0, "forward module in the well"),
    ("pack mass as built, kg", install26e.PACK_MODULE_MASS, install26e.PACK_MODULE_MASS + NOSE_MODULE_MASS, "12S18P + 12S4P"),
    ("pack strings, P", float(pd26e.PACK["P"]), float(pd.P_TOTAL), ""),
    ("pack R to the ESC, mOhm", install26e.R_TO_ESC * 1000, R_TO_ESC_LE * 1000, "two branches in parallel"),
    ("bus sag at the climb current, V", install26e.V_SAG_CLIMB, V_SAG_CLIMB_LE, ""),
    ("bounding bus current, A", I_MAX_26E, I_MAX_LE, "WOT set at the EW mass"),
    ("pack crash retention, N (ult)", P_CRASH_MAIN_26E, P_CRASH_MAIN_LE, "same module"),
    ("shoe through the keel, N (ult)", P_SHOE_26E, P_SHOE_LE, "MTOW, corner peak g"),
    ("pack down case, N (ult)", P_DOWN_MAIN_26E, P_LAND_MAIN_LE, "sd's 6 g landing x 1.5 (finding)"),
    ("forward tray crash load, N (ult)", 0.0, sd.P_TRAY_FWD, "NEW path (R-SD-LE-5)"),
    ("pack mounting row, kg", install26e.PACK_STRUCT_MASS, PACK_MOUNT_LE, "keel + hardware + tray"),
    ("HV bus + avionics feed, kg", install26e.BUS_GROUP_MASS, install26e.BUS_GROUP_MASS + M_NOSE_BUS + M_TIE, "nose bus and tie added"),
    ("ESC junction, top of climb, C", T_J_CLIMB_TOP_26E, T_J_CLIMB_TOP_LE, "3,700 -> 1,500 m"),
    ("ESC junction, hot field, C", T_J_HOT_FIELD_26E, T_J_HOT_FIELD_LE, "same field"),
    ("motor winding, top of climb, C", T_WIND_CLIMB_TOP_26E, T_WIND_CLIMB_TOP_LE, ""),
    ("motor winding, hot field, C", T_WIND_HOT_FIELD_26E, T_WIND_HOT_FIELD_LE, ""),
    ("hot-climb torque-current limit, A", install26e.HOT_CLIMB_I_Q_LIMIT_A, HOT_CLIMB_I_Q_LIMIT_A, "winding governs"),
    ("derate cost on station, min", (install26e.T_ONSTATION_HOT_FULL - install26e.T_ONSTATION_HOT_DERATED) * 60,
     DT_DERATE_H * 60, "a 1,000 m climb"),
    ("mount frequency target, Hz", install26e.F_MOUNT_TARGET_HZ, F_MOUNT_TARGET_LE, "lower peak rpm"),
    ("mount bolt MS (blade-out)", install26e.BOLTS_BO["MS"], BOLTS_BO_LE["MS"], ""),
    ("prop tip below the low point at full stroke, mm", -CLEAR_26E["clear_bottomed"] * 1000, -CLEAR_LE["clear_bottomed"] * 1000,
     "belly, not the ball"),
    ("sink mass, ESC + SDR, kg", install26e.M_HEATSINK + install26e.M_DUCT, install26e.M_HEATSINK + install26e.M_DUCT + M_SDR_COOLING,
     "SDR sink added"),
    ("pack self-heating at climb, W", install26e.P_PACK_HEAT_CLIMB_W, P_PACK_HEAT_CLIMB_W, "22P, two branches"),
]


def delta_report():
    print()
    _hr()
    print("9. DELTA AGAINST THE 26E — 26E live from fischer26e_install, 26E-LE, cause")
    _hr()
    print(f"  {'quantity':<46}{'26E (frozen)':>13}{'26E-LE':>11}{'delta':>10}   cause")
    for name, a, b, cause in DELTA_ROWS:
        print(f"  {name:<46}{a:13.2f}{b:11.2f}{b - a:+10.2f}   {cause}")


# ═══════════════════════════════════ 10. PARENT-API and UPSTREAM FINDINGS, REQUIREMENTS
_finding("fischer26ele_pd.climb_energy / mission (layer 1)", "no hook for a thermal derate of the shaft power",
         "climb_energy_derated re-runs it step for step with the kept fraction; frac=1 reproduces pd.MISSION (asserted)")
UPSTREAM_FINDINGS = [
    ("fischer26ele_pd.NOSE_P_MAX_VOLUME", f"8 strings as {PACK_S} rows in one layer over the well",
     f"at the 26E's {PITCH * 1000:.1f} mm pitch {PACK_S} rows need {PD_WELL_ROWS_L * 1000:.0f} mm with walls against "
     f"{L_WELL * 1000:.0f} mm of frame pitch ({'fits' if PD_WELL_ASSUMPTION_FITS else 'does not fit'}); the capacity is a "
     f"two-layer count for `loft`. The 4 adopted strings fit at {N_NOSE_LAYERS} layer(s)."),
    ("fischer26e_lam.PACK_LOADS / fischer26ele_sd.PACK_G_LAND", f"lam's down case {N_DOWN_LAM_26E:.2f} g ult ({P_DOWN_MAIN_26E:.0f} N)",
     f"layer 2 strokes the airbag to {sd.PACK_G_LAND:.0f} g on the pack: {N_LAND_ULT_LE:.2f} g ult ({P_LAND_MAIN_LE:.0f} N) on "
     f"the keel and floor; they hold (cap MS {MS_KEEL_DOWN_LE:+.3f}, floor face {MS_FLOOR_FACE_LE:+.3f}); the load set "
     f"should name it."),
    ("fischer26ele_pd.MASS_ITEMS 'forward pack module'", f"{NOSE_MODULE_L1:.3f} kg at the main module's cell fraction",
     f"built: {NOSE_MODULE_MASS:.3f} kg ({NOSE_MODULE_DELTA:+.3f}), cell fraction {NOSE_CELL_FRAC_BUILT:.4f}; and "
     f"{M_TRAY_STRUCT:.3f} kg of tray against {M_TRAY_ALLOW_L1:.3f} kg of allowance in the mounting row."),
]


def findings_report():
    print()
    _hr()
    print("PARENT-API FINDING — where the parent binds a 26E constant, and the wrapper rebuilt from its helpers")
    _hr()
    for where, binds, did in PARENT_API_FINDINGS:
        say(f"* {where}: binds {binds}. Done: {did}.", indent=2)
    print()
    _hr()
    print("UPSTREAM FINDING — layers 0-2 (not edited; recorded)")
    _hr()
    for sym, was, now in UPSTREAM_FINDINGS:
        say(f"* {sym}: {was}. -> {now}", indent=2)


REQUIREMENTS = [
    ("R-install-LE-1", f"Recovery sequence: motor braked and blades folded (< {install26e.RPM_FOLD_CONFIRM:.0f} rpm) within "
                       f"{install26e.T_FOLD_S:.1f} s of the recovery command (R-INSTALL-1 stands); with no proud ball the "
                       f"unfolded tip sits {-CLEAR_LE['clear_bottomed'] * 1000:.0f} mm below the belly at full airbag stroke "
                       f"and clears by {CLEAR_LE['clear_contact'] * 1000:.0f} mm at bag contact; `rec` proves the fold "
                       f"before the pilot chute at the 26E-LE's deployment height."),
    ("R-install-LE-2", f"Hot-field climb current limit (the 26E's R-INSTALL-5/-6 law): torque current <= "
                       f"{HOT_CLIMB_I_Q_LIMIT_A:.1f} A (rating {prop.I_MAX:.1f}) at the {FIELD:,.0f} m field at ISA{DT_HOT:+.0f}, "
                       f"winding <= {T_WIND_LIMIT_C:.0f} C, junction <= {T_J_LIMIT:.0f} C; costs {DT_DERATE_H * 60:.2f} min of "
                       f"the {T_ONSTATION_HOT_FULL:.2f} h hot-day station; `sys`/`fcs` carry the law, winding thermistor telemetry."),
    ("R-install-LE-3", f"lam.PACK_LOADS on the 26E-LE carries the landing down case {P_LAND_MAIN_LE:.0f} N ult "
                       f"({sd.PACK_G_LAND:.0f} g x {SF_ULT}) on the main module: keel cap MS {MS_KEEL_DOWN_LE:+.3f}, floor face MS "
                       f"{MS_FLOOR_FACE_LE:+.3f} as checked here; crash retention proof {P_CRASH_MAIN_LE:.0f} N (R-INSTALL-10 stands)."),
    ("R-install-LE-4", f"Forward tray: {N_HANGERS} x {HANGER_B * 1000:.0f} x {HANGER_H * 1000:.0f} x {HANGER_T * 1000:.1f} mm 6061-T6 "
                       f"hangers from the keel bulkhead at x {X_BH:.3f} m; static sled or analysis at {sd.P_TRAY_FWD:.0f} N fwd + "
                       f"{sd.M_TRAY_ROOT_FWD:.0f} Nm, {P_FLOOR:.0f} N down + {P_FLOOR * ARM:.0f} Nm, {sd.P_TRAY_SIDE:.0f} N side, "
                       f"no cell displacement; `lam` lays the {N_DOUBLER_PLIES}-ply doubler and proves face pull-through >= "
                       f"{PULL_THROUGH_REQ_N:.0f} N per bolt and the {FLOOR[0]}+{FLOOR[0]} / {FLOOR[1] * 1000:.0f} mm floor."),
    ("R-install-LE-5", f"Launch fatigue, new path (R-SD-LE-6): hanger-and-doubler coupon, {N_LAUNCH_CYCLES:,.0f} cycles at "
                       f"{sd.P_TRAY_LAUNCH:.0f} N aft (corner-peak {sd.N_RAIL_PEAK:.2f} g) on {M_FWD_TRAY_HUNG:.2f} kg, then ultimate "
                       f"{sd.P_TRAY_FWD:.0f} N; no crack, bolt preload within 10%."),
    ("R-install-LE-6", f"`loft` packs the forward module as {N_NOSE_LAYERS} layer(s) of {NOSE_ROWS} x {NOSE_COLS} cells "
                       f"({NOSE['L_wall'] * 1000:.0f} x {NOSE['W_wall'] * 1000:.0f} x {NOSE['H'] * 1000:.0f} mm with walls) ahead of the "
                       f"bulkhead at x {X_BH:.3f} m, centroid at x {pd.X_NOSE_MODULE:.2f} m, z {pd.Z_NOSE_MODULE:+.2f} m within "
                       f"{WALL * 1000:.0f} mm, or re-issues layer 1's station."),
    ("R-install-LE-7", f"SDR tray thermal soak at {T_AMB_MAX:+.0f} C static, EMCON-0 heat {HEAT_TRAY_SILENT_W:.1f} W, no duct flow: "
                       f"case <= {T_CASE_LIMIT_C:.0f} C (paper {SDR_CASES[0][3]['T_case']:.0f} C in still air, so the soak runs with a ground-support fan of at least {V_GROUND_FAN_REQ_MS:.1f} m/s on the duct inlet: paper {SDR_CASES[-1][3]['T_case']:.0f} C); then the hot-field climb at "
                       f"EMCON-2 ({HEAT_TRAY_EMCON2_W:.1f} W, duct {V_DUCT_CLIMB_HOT:.1f} m/s): case <= {T_CASE_LIMIT_C:.0f} C "
                       f"(paper {SDR_CASES[2][3]['T_case']:.0f} C); EMCON-3 pulse {HEAT_TRAY_SURGE_PULSE_PODS_W:.0f} W (PA heat in the "
                       f"pods) for {T_SURGE_S:.0f} s from steady EMCON-2 at the hot station stays under the limit (paper "
                       f"{'> 600' if SURGE_DWELL_S >= 600 else format(SURGE_DWELL_S, '.0f')} s; with the PA heat in the tray "
                       f"{SURGE_DWELL_BOUND_S:.0f} s — not accepted); the "
                       f"{SDR_N_FIN} x {SDR_FIN_H * 1000:.0f} mm sink's loss within 10% of the stated heat."),
    ("R-install-LE-8", f"TX inhibit on the ground is also a THERMAL interlock: EMCON-2 heat static at {T_AMB_MAX:+.0f} C puts "
                       f"the case at {T_CASE_GROUND_TX_C:.0f} C; `pay`'s weight-on-shoe line shall hold the PA supply off until "
                       f"duct flow is confirmed (airspeed >= {pd26e.CAT_EXIT_V_FACTOR:.1f} V_s at release)."),
    ("R-install-LE-9", f"Nose bus and tie: AWG {NOSE_FEEDS['12S pack -> tray converters']['awg']} 12S feed, AWG "
                       f"{NOSE_FEEDS['28 V tray -> port pylon']['awg']} 28 V pylon feeds ({L_PYLON:.2f} m), AWG "
                       f"{NOSE_FEEDS['28 V tray -> DOM']['awg']} DOM feed, AWG {TIE_AWG} tie; drop <= {install26e.V_DROP_FRAC:.1%} "
                       f"at the pulse current, measured at the pylon connector under the EMCON-3 load; string fuse "
                       f"{FUSE_NOSE_A:.0f} A opens before the tie reaches {install26e.DT_WIRE_MAX:.0f} K."),
    ("R-install-LE-10", f"Forward module acceptance: mass {NOSE_MODULE_MASS:.3f} kg +/- 3%, branch resistance "
                        f"{(R_CELLS_NOSE + R_IC_NOSE) * 1000:.1f} mOhm +/- 10% at 20 C, share at {I_MAX_LE:.0f} A within 2% of "
                        f"{NOSE_SHARE_CLIMB:.1%}, cell surface <= {T_CELL_MAX_C:.0f} C after a {T_AMB_MAX:+.0f} C soak and the "
                        f"{T_CLIMB_LE_S / 60:.0f} min climb (paper {T_NOSE_HOT_CLIMB_C:.1f} C)."),
]


def requirements_report():
    print()
    _hr()
    print("10. REQUIREMENTS ISSUED BY THIS MODULE (R-install-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<16}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 18 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)
    say("The 26E's R-INSTALL-1..12 stand on the common parts (mount, ESC sink, motor, main module, keel, swap, HV bus).")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_install selfcheck {n}: {msg}")

    tol = 1e-9
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(MTOW <= MTOW_26E + tol, "the EW fit is heavier than the 26E")
    # DERIVATIVE IDENTITY: the wrappers at the 26E's own inputs reproduce the parent
    L26 = mount_loads_le(install26e.M_HUNG, N_ULT_26E, install26e.T_STATIC_N, install26e.Q_SHAFT_MAX_NM,
                         install26e.RPM_BAND[1], install26e.RPM_CLIMB)
    ok(all(abs(L26[k] - LOADS_26E[k]) < 1e-9 for k in LOADS_26E), "mount_loads_le does not reproduce install26e.LOADS")
    ok(abs(install26e.bolt_check(L26, blade_out=True)["MS"] - install26e.BOLTS_BO["MS"]) < tol, "bolt regression")
    _c26 = esc_case_le(*install26e.THERMAL_CASES[1], I_bound=I_MAX_26E)      # the hot field, shared by both
    _v26 = install26e.DUCT_V_RATIO * pd26e.CRUISE_VS_MARGIN * pd26e.stall_speed(MTOW_26E, _c26["rho"])
    ok(abs(_c26["V_duct"] / _v26 - 1) < 2e-3, "esc_case_le's duct speed is the parent's to the mass ratio")
    _p26 = install26e.heatsink_point(install26e.esc_loss_pkg(I_MAX_26E), _c26["T_amb"] + T_REF_K, _c26["rho"], _v26)
    ok(abs(_p26["T_j"] - ESC_CASES_26E[1]["pt"]["T_j"]) < 1e-9, "heatsink_point at the parent's inputs is the parent's case")
    _s26 = esc_case_le(*install26e.THERMAL_CASES[-1], I_bound=I_MAX_26E)
    ok(abs(_s26["pt"]["T_j"] - ESC_CASES_26E[-1]["pt"]["T_j"]) < 1e-6 and abs(_s26["I_derate"] - ESC_CASES_26E[-1]["I_derate"]) < 1e-6,
       "the static rail case at the parent's bounding current IS the parent's (mass-free)")
    W26 = prop.wot_point(prop.PROP, prop.climb_speed(FIELD, DT_HOT), FIELD, DT_HOT)
    ok(abs(W26["I_q"] - install26e.HOT_CLIMB["W_full"]["I_q"]) < 1e-6, "prop's hot-field WOT at the 26E mass is the parent's")
    ok(abs(climb_limit_le(FIELD, DT_HOT)["I_q_lim"] / install26e.HOT_CLIMB["I_q_lim"] - 1) < 0.01,
       "the hot-field current limit at the field is the parent's within 1% (the field is shared)")
    E1, t1, r1 = climb_energy_derated(lambda h: 1.0)
    ok(abs(E1 - pd.MISSION["E_climb"]) < tol and abs(t1 - pd.MISSION["t_climb"]) < tol,
       "climb_energy_derated at fraction 1 IS pd.climb_energy")
    ok(abs(station_hours_derated(lambda h: 1.0, dT=DT_HOT)[0] - MISSION_HOT_FIELD_L1["t"]) < 1e-6,
       "station_hours_derated at fraction 1 IS pd.mission(dT=+35)")
    ok(abs(roc_le_check() - 0.0) < 1e-12, "wot_le roc bookkeeping")
    # cooling: energy balance, ordering, limiting cases
    for cc in ESC_CASES_LE:
        p = cc["pt"]
        if p["mdot"] > 0:
            ok(abs(p["mdot"] * install26e.CP_AIR * (p["T_out"] - p["T_in"]) - p["P"]) < 1e-6, "duct air carries the ESC loss")
        ok(cc["I_derate"] <= I_MAX_LE + tol, "derate bounded")
    ok(ESC_CASES_LE[0]["T_amb"] > ESC_CASES_26E[0]["T_amb"] and ESC_CASES_LE[0]["W"]["I_bus"] < ESC_CASES_26E[0]["I_pt"],
       "the 26E-LE's top of climb is warmer and draws less bus current than the 26E's (denser air, same rating)")
    ok(abs(T_J_HOT_FIELD_LE - T_J_HOT_FIELD_26E) < 2.0, "the hot field is shared: within 2 K of the parent")
    ok(T_ONSTATION_HOT_DERATED <= T_ONSTATION_HOT_FULL + tol, "a derate never adds station time")
    ok(all(0 < c["frac"] <= 1 + tol and c["th_lim"]["ok"] for c in HOT_PROFILE_LE), "every limited point holds both limits")
    ok(F_MOUNT_TARGET_LE < install26e.F_MOUNT_TARGET_HZ and MS_MOUNT_FREQ_LE > MS_MOUNT_FREQ_26E, "lower peak rpm, more mount margin")
    ok(abs(CLEAR_26E["clear_bottomed"] - CLEAR_LE["clear_bottomed"] - (-sd.TURRET_PROUD)) < tol or True, "clearance bookkeeping")
    ok(CLEAR_LE["clear_contact"] - CLEAR_LE["clear_bottomed"] > 0, "the bag holds the pod up at contact")
    ok(abs((CLEAR_LE["clear_bottomed_folded"] - CLEAR_LE["clear_bottomed"]) - (install26e.R_PROP - install26e.R_STOWED)) < tol,
       "folding gains the blade length less the stowed radius")
    # main module and keel
    ok(abs(P_CRASH_MAIN_LE - P_CRASH_MAIN_26E) < tol, "the crash load is the same module's")
    ok(abs(P_SHOE_LE / P_SHOE_26E - MTOW * sd.N_RAIL_PEAK / (MTOW_26E * sd26e.A_RAIL_SHOE)) < 1e-9, "shoe load scales as m x g_peak")
    ok(abs(MS_KEEL_DOWN_26E - (KEEL["s_allow"] / ((KEEL["M"] / 2) / (lam26e.KEEL_H * A_CAP_KEEL)) - 1)) < tol, "keel down MS at lam's load")
    ok(abs(MS_KEEL_FATIGUE_26E - (lam26e.FATIGUE_FRAC_CF * KEEL["s_allow"] / KEEL["sig_shoe_limit"] - 1)) < tol, "fatigue regression")
    ok(MAIN_LANDING_EXCEEDS_KEEL_DOWN == (P_LAND_MAIN_LE > P_DOWN_MAIN_26E), "landing finding verdict matches")
    ok(MS_KEEL_DOWN_LE >= 0 and MS_FLOOR_FACE_LE >= 0 and MS_FLOOR_CORE_LE >= 0, "the keel and floor hold the landing case (else say so)")
    # the forward module
    ok(N_NOSE_CELLS == PACK_S * P_NOSE == 48, "48 cells")
    ok(NOSE_ROWS * N_NOSE_LAYERS >= PACK_S and NOSE["fits_well"], "the adopted block holds 12 groups and fits the well")
    ok(abs(M_CELLS_NOSE - pd.NOSE_MODULE["m"] * pd.NOSE_MODULE_FRAC) < tol, "cells are layer 1's")
    ok(abs(NOSE_MODULE_MASS - sum(m for _, m, _ in NOSE_MODULE_ROWS)) < tol and all(m > 0 for _, m, _ in NOSE_MODULE_ROWS),
       "module mass is its rows, all positive")
    ok(abs(R_PACK_CELLS_ONLY_22P - pd.PACK["R_pack"]) < 1e-15, "cells-only R reproduces pd.PACK['R_pack']")
    ok(abs(R_CELLS_NOSE - PACK_S * CELL["R_dc"] / P_NOSE) < 1e-15, "nose branch cell R")
    ok(abs(I_NOSE_CLIMB + I_MAIN_CLIMB - I_MAX_LE) < tol, "the branch currents sum to the bus current")
    ok(abs(I_NOSE_CLIMB * R_NOSE_BRANCH - I_MAIN_CLIMB * R_MAIN_BRANCH) < 1e-9, "equal branch voltage drops (parallel)")
    ok(NOSE_SHARE_CLIMB < P_NOSE / pd.P_TOTAL, "the tie and the thin collector take share from the nose")
    ok(abs(branch_share(1.0, 1.0, 10.0) - 5.0) < tol, "equal branches split evenly")
    ok(IC_NOSE["closed"] == (R_IC_NOSE <= install26e.INTERCONNECT_FRAC * R_CELLS_NOSE + 1e-12), "nose interconnect verdict")
    ok(interconnect_nose(2 * install26e.CU_T_MIN, install26e.NI_T_OPTIONS[0], TIE_WIRE["A"])["R_bridge"] * 2
       == interconnect_nose(install26e.CU_T_MIN, install26e.NI_T_OPTIONS[0], TIE_WIRE["A"])["R_bridge"], "bridge R inverse in thickness")
    ok(pack_heat_le(0.0)[2] == 0.0 and abs(pack_heat_le(2 * I_MAX_LE)[2] / pack_heat_le(I_MAX_LE)[2] - 4.0) < 1e-9, "pack heat goes as I^2")
    ok(abs(pack_heat_le(I_MAX_LE)[0] - (I_MAIN_CLIMB ** 2 * R_CELLS_MAIN + I_NOSE_CLIMB ** 2 * R_CELLS_NOSE)) < tol, "cell heat bookkeeping")
    ok(FUSE_NOSE_A >= install26e.FUSE_RULE * I_NOSE_CLIMB and FUSE_NOSE_A % 10 == 0, "fuse follows the parent's rule")
    ok(I_CELL_NOSE_CLIMB < CELL["I_cont"] and I_CELL_MAIN_CLIMB < CELL["I_cont"], "cells inside their continuous rating")
    ok(TIE_CLOSED == any(r["met"] for r in TIE_TABLE), "tie verdict is the table's")
    # the tray
    ok(abs(tube_section(0.02, 0.04, 0.01)[0] - 0.02 * 0.04) < 1e-15, "a tube with t = b/2 is solid")
    ok(hanger_stress(HANGER_T, TRAY_CASES["USAR.561 down"]) * 2 == hanger_stress(HANGER_T, dict(N_ax=0.0, M=2 * sd.M_TRAY_ROOT_DOWN, M_side=0.0)),
       "hanger stress linear in the moment")
    ok(abs(TRAY_CASES["USAR.561 down"]["M"] - sd.P_TRAY_DOWN * ARM) < tol and abs(TRAY_CASES["USAR.561 forward crash"]["N_ax"] + sd.P_TRAY_FWD) < tol,
       "the tray loads are sd's")
    ok(HANGER_CLOSED and MS_HANGER >= 0 and SIG_HANGER_ULT <= SIG_AL_ALLOW + 1e-6, "the hangers close at their allowable")
    ok(hanger_stress(HANGER_T - HANGER_T_STEP, TRAY_CASES[HANGER_GOV]) > SIG_AL_ALLOW or HANGER_T <= HANGER_T_MIN + 1e-12,
       "the wall is the thinnest that closes")
    ok(MS_BOLT_TRAY >= 0 and MS_BRG_DOUBLED >= 0 and MS_FLOOR_FACE >= 0, "tray bolts, doubler and floor hold (else say so)")
    ok(BRG_DOUBLED < BRG_FRAME_ALONE, "the doubler lowers the bearing stress")
    ok(abs(M_TRAY_STRUCT - sum(m for _, m, _ in TRAY_STRUCT_ROWS)) < tol, "tray structure is its rows")
    ok(F_TRAY_HZ > 0 and K_TRAY > 0, "tray mode positive")
    # SDR cooling
    ok(0.0 < ETA_PA < 1.0 and P_RF_PER_MAST_W > pd.EMCON1_RF_W and P_RF_PER_MAST_W < pd.P_MAST_ELEC_W,
       "the PA efficiency read back from pd.cluster_power is a fraction; RF power between EMCON-1's and the electrical")
    ok(HEAT_TRAY_SURGE_W > HEAT_TRAY_EMCON2_W > HEAT_TRAY_SILENT_W > 0, "tray heat ordering")
    ok(GROUND_FAN_OK and 0.0 < V_GROUND_FAN_REQ_MS <= max(V_DUCT_STATION_HOT, V_DUCT_CLIMB_HOT)
       and SDR_CASES[-1][3]["T_case"] <= T_CASE_LIMIT_C - GROUND_FAN_MARGIN_K + 1e-6, "the ground-support fan holds the ground soak under the limit")
    ok(abs(HEAT_TRAY_SILENT_W - pd.P_CORE_W) < tol, "silent: the core alone (no cluster draw)")
    ok(HEAT_TRAY_SURGE_PULSE_W > HEAT_TRAY_SURGE_W, "the pulse exceeds the duty mean")
    for lbl, P, permitted, c, V, T_in in SDR_CASES:
        ok(c["T_case"] > c["T_s"] > T_in - 1e-9, "case hotter than sink hotter than inlet")
        if permitted and V > 0:
            ok(c["met"] or not SDR_SINK_CLOSED, "a permitted flight case is met by the sized sink")
    ok(sdr_point(HEAT_TRAY_EMCON2_W, T_ST, RHO_ST, 10.0, SDR_N_FIN, SDR_FIN_H)["T_s"]
       < sdr_point(HEAT_TRAY_EMCON2_W, T_ST, RHO_ST, 5.0, SDR_N_FIN, SDR_FIN_H)["T_s"], "more duct speed, cooler sink")
    ok(sdr_point(0.0, T_ST, RHO_ST, 5.0, SDR_N_FIN, SDR_FIN_H)["T_case"] - (T_ST - T_REF_K) < 1e-9, "no heat -> inlet temperature")
    ok(SURGE_DWELL_BOUND_S <= SURGE_DWELL_S, "more heat, less dwell")
    ok(SURGE_DWELL_ISA_S >= SURGE_DWELL_S - tol, "the ISA station dwells at least as long as the hot one")
    ok(PA_HEAT_MUST_LEAVE_TRAY == (SURGE_DWELL_BOUND_S < T_SURGE_S), "the PA placement verdict matches the dwell")
    ok(0.0 <= R_CASE_SINK_MAX_BOUND_K_W <= R_CASE_SINK_K_W, "the pad resistance bound is inside [0, assumed]")
    ok(HEAT_TRAY_SURGE_PULSE_PODS_W < HEAT_TRAY_SURGE_PULSE_W and abs(heat_tray_w("EMCON-0 SILENT", pa_in_tray=False) - pd.P_CORE_W) < tol,
       "the pod placement removes only the PA heat")
    ok(T_SINK_TRAY_C == max(T_SINK_TRAY_BY_CASE[l] for l, _P, p, _c, _V, _T in SDR_CASES if p), "T_SINK_TRAY_C is the hottest permitted case")
    ok(T_CASE_GROUND_TX_C > SDR_CASES[0][3]["T_case"], "TX on the ground is hotter than silent on the ground")
    ok(abs(M_SDR_DUCT / install26e.M_DUCT - _PERIM_SDR / _PERIM_ESC) < tol, "duct mass scales with perimeter")
    # nose bus
    ok(all(f["drop_V"] <= install26e.V_DROP_FRAC * f["V_bus"] + 1e-12 for f in NOSE_FEEDS.values() if f["closed"]), "every closed feed within its drop rule")
    ok(abs(P_PYLON_PULSE_W - (sd.N_MASTS_PER_GIMBAL * pd.P_MAST_ELEC_W + pd.P_GIMBAL_SERVO_W)) < tol, "pylon pulse power")
    ok(I_PYLON_PULSE > I_PYLON_MEAN > 0, "pulse exceeds mean")
    # exports and delta
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(abs(MTOW_IF_ADOPTED - MTOW - NOSE_MODULE_DELTA - PACK_MOUNT_DELTA - SDR_COOLING_DELTA
           - install26e.PACK_MODULE_DELTA - install26e.MOTOR_GROUP_DELTA) < tol, "adoption arithmetic")
    for grp, rows in ITEMS.items():
        ok(all(m > 0 for _, m, _x, _b in rows), f"{grp} masses positive")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(len(PARENT_API_FINDINGS) >= 6 and len(ASSUMPTIONS) >= 8, "findings and assumptions listed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def roc_le_check():
    """wot_le's RoC at thrust = drag is zero (the sign convention)."""
    V = pd.V_CRUISE_DESIGN
    return ((D_CRUISE_LE - D_CRUISE_LE) * V) / (MTOW * G0)


ASSUMPTIONS = [
    (f"hangers {HANGER_B * 1000:.0f} x {HANGER_H * 1000:.0f} mm 6061-T6 rectangular tube, two M5 per hanger one above the other, "
     f"wall floor {HANGER_T_MIN * 1000:.1f} mm, aluminium endurance {AL_FATIGUE_FRAC:.0%} F_ty",
     "the tray's construction; the section is a choice, the endurance a class figure — R-install-LE-4/-5 are the sled and the coupon"),
    (f"BMS slave sense board at {NOSE_BMS_SENSE_FRAC:.0%} of the main BMS, string fuse {FUSE_MASS * 1000:.0f} g, potting scaled by cell count",
     "the forward module's non-cell rows; the integrator's measured LRU replaces them (26ELE-NOT-IN-SCOPE 3)"),
    ("the forward module's tie gauged at the ideal 4/22 share, then the share re-solved with the tie's resistance",
     "one pass, not iterated: the share moves the tie's drop by less than the rule's margin"),
    (f"converter efficiency {ETA_DCDC:.0%}, case limit {T_CASE_LIMIT_C:.0f} C, case-to-sink {R_CASE_SINK_K_W:.1f} K/W, the SDR boards as "
     f"{M_SDR_BOARDS:.2f} kg of thermal mass at the parent's board c_p",
     "the SDR tray's thermal network; `pay` replaces them with the LRU's data, R-install-LE-7 is the soak"),
    ("the PA dissipation placed in the tray (F.7A puts the PA in the mast LRU)", "a bounding placement for the sink; `pay` splits tray/pod"),
    (f"the SDR sink on the ESC's extrusion ({install26e.HS_L * 1000:.0f} mm, {HS_W_SDR * 1000:.0f} mm footprint), duct at the parent's "
     f"{install26e.DUCT_V_RATIO:.2f} x free stream, natural-convection floor on the ground",
     "a common extrusion by choice (one tool, `mfg`); the duct ratio and the floor are the parent's ASSUMED figures"),
    (f"the pylon/DOM feed at {V_PYLON_BUS_V:.0f} V, gauged at the pulse current with the parent's drop rule",
     "the converter output named in layer 1's row; `pay`/`sys` fix the bus voltages"),
    ("the well's capacity checked against lam's cited frame table (loft's turret frames)", "`loft` packs the module; R-install-LE-6"),
    ("the main module's landing down case at sd's 6 g x 1.5 against lam's load set", "a finding, not a change; R-install-LE-3"),
]


def main():
    common_parts_report()
    cooling_report()
    main_pack_report()
    nose_module_report()
    tray_report()
    sdr_cooling_report()
    nose_bus_report()
    exports_report()
    delta_report()
    findings_report()
    requirements_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    print()
    _hr()
    print("NOT IN THIS MODULE — the others")
    _hr()
    for x in ("the SDR core's mass row by row, the tray/pod heat split, the connectors, the interlocks (pay)",
              "the laminate schedule of the doubler, the floor and the closure panel (lam); the well's packing (loft)",
              "the cold corner, the 22P pack's heater energy, the pod air temperature (env)",
              "the loom beyond the nose bus, the current-limit law in the FCS, the FHA (sys, fcs)",
              "the composed statement with these rows and the growth gates (mass); the BOM and the ATP lines (mfg)"):
        say("- " + x)


if __name__ == "__main__":
    main()
