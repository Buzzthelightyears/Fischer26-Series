#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — PROPULSION, LAYER 3 (`prop`): the 26E's propeller and motor at the 26E-LE's points
====================================================================================================

Layer 3 of the Fischer 26E-LE package, module `prop`. The propeller, the motor, the ESC
and every physics function are the Fischer 26E's (`fischer26e_prop.py`, revision 3,
frozen 2026-09-29): the BEMT map of the chosen folding prop, the torque- and KV-scaled
R-PD-MOTOR motor, the ESC loss model, the pack sag. Nothing in them is retyped. What this
file does is CALL them at the 26E-LE's points — the derived cruise at 1,000 m AGL on the
EW-fit polar, the climb from the 500 m field to the 1,500 m station and at the hot-and-high
and arctic corners, the catapult release at the EW-fit mass, the 26E's own station as a
cross-check — on the 12S22P pack layer 1 closed, and hand the efficiencies back to layer 1's
mission the way the 26E's module hands its own back.

WHAT THIS IS
------------
  * the cruise equilibrium (thrust = the EW-fit drag) at `pd.V_CRUISE_DESIGN` and
    `pd.STATION_ALT`: eta_prop, rpm, torque, J, motor and ESC efficiency, bus current, the
    electrical power at the pack — beside the chain layer 1 flies (`pd26e.ETA_PROP_CRUISE`
    and the cited motor/ESC product), with the verdict on whether layer 1's cruise point
    moves; the same point with layer 2's trim drag (`sd.CD_TRIM_CRUISE`) on it, at the
    end-of-mission pack voltage, at the cold and hot corners, and at the hot-and-high and
    mountain stations;
  * the climb: the WOT shaft power of the frozen pair at the 26E-LE's 1.3 Vs, tabulated
    against density and handed to `pd.mission(...)` through the parent's own controlled
    swap (`prop26e.run_pd_with`), so the climb energy is layer 1's bookkeeping on this
    module's power-available; the hot-and-high and arctic climbs likewise;
  * the on-station time at this module's efficiencies, by calling `pd.mission` with the
    globals set and restored, and on the FULL CHAIN (BEMT prop, loss-model motor and ESC,
    the 22P pack's sag), nominal and trimmed;
  * launch: the WOT thrust at the corner's exit speed and the climb gradient against
    `pd.CAT_CLIMB_GATE`, at the design field and at sea level;
  * the 26E's station (3,200 m AGL) with the EW fit, against `pd.MISSION_26E_ALT`;
  * where the aircraft now sits on the eta-J map, whether the 26E's pitch is still the
    right one at 1,000 m, and a pitch OPTION of the same family (R-PROP-LE-1) if it buys
    more than a stated threshold of station time — not an adoption: the prop is a common
    part (D5 spirit);
  * the copper temperature at the lower-altitude climb through `install26e.motor_point`
    (the parent's thermal network is parameterised, so it is called, not copied);
  * tip speed, tip Mach and blade-passing frequency at the new cruise rpm for `sig`;
  * the DELTA AGAINST THE 26E, row by row, the 26E's figures read live.

WHAT THIS IS NOT
----------------
Not a new propeller, motor or ESC: the pair is the 26E's and is frozen (D5 spirit — a
common part); a different pitch is published as a priced option, never adopted here. Not a
measured map: nothing has been on a whirl rig, a dyno or a thrust stand; the 26E's
R-PROP-1..9 stand unchanged on the common pair. Not the thermal VERDICT (install's) nor
the acoustic signature (sig's). Not the payload's radiating performance — D7: nothing
here computes gain, EIRP, J/S or any DF or pointing figure; the RF payload enters only as
the hotel load `pd.HOTEL_W` per EMCON mode.

METHOD AND SOURCES
------------------
Every function is `fischer26e_prop`'s: `bemt`, `rpm_for_thrust`, `rm_at`, `iron_loss`,
`esc_loss`, `winding_temperature`, `induced_velocity`, `climb_speed`, `_illinois`,
`run_pd_with`, the `Prop` and `Motor` dataclasses, the chosen `PROP` and `MOTOR`. Where
the parent's equilibrium functions bind 26E constants internally — the 12S18P pack
resistance in `motor_state`, the 26E's drag polar in `drag_at`, the 26E's hotel in the
`P_el_total` of `trim_point` / `wot_point` — the smallest wrapper is rebuilt here from
those lower-level helpers, term for term, and the rebuild is proved against the parent's
published cruise, launch and static points in `selfcheck()` (PARENT-API FINDING section).
The EW-fit drag is `pd.power_required_level` (layer 1's polar, turret and Starlink off),
the trim drag `sd.CD_TRIM_CRUISE` (layer 2). Mission bookkeeping is `pd.mission` itself.
Anything assumed is marked ASSUMED in the output and listed at the end.
"""
import math

import fischer26e_pd as pd26e          # layer 0: the frozen LE frame, its layer 1
import fischer26e_prop as prop26e      # layer 0: the 26E's prop, motor, ESC, equilibria
import fischer26e_install as install26e  # layer 0: the motor thermal network (parameterised)
import fischer26ele_pd as pd           # layer 1 of THIS package: the EW fit, closed
import fischer26ele_sd as sd           # layer 2 of THIS package: CD_TRIM_CRUISE

# ─────────────────────────────────────────────── constants, imported, nothing retyped
G0 = pd26e.G0
RHO_SL = pd26e.RHO_SL
MTOW = pd.MTOW                          # asserted == pd.MTOW in selfcheck()
MTOW_26E = pd26e.MTOW
S_REF = pd26e.S_REF
PROP = prop26e.PROP                     # the 26E's chosen propeller — a COMMON PART
MOTOR = prop26e.MOTOR                   # the 26E's R-PD-MOTOR motor — a COMMON PART
PROP_D = prop26e.PROP_D
PROP_D_IN = prop26e.PROP_D_IN
RPM_RAD = prop26e.RPM_RAD
M_MOD_MAX = prop26e.M_MOD_MAX
T_RM_REF = prop26e.T_RM_REF
THERMAL_ITER = prop26e.THERMAL_ITER
RPM_FLOOR = prop26e.RPM_FLOOR
V_BUS_NOM = pd26e.V_BUS_NOM
V_OC = prop26e.V_OC                     # full / nominal / end-of-mission open-circuit voltages
R_PACK_26E = prop26e.R_PACK             # 12S18P, what the parent's equilibria bind
R_PACK_LE = pd.PACK["R_pack"]           # 12S22P: four more parallel strings, less resistance
HOTEL_W = pd.HOTEL_W                    # EMCON-2 NORMAL station hotel, layer 1
HOTEL_26E_W = pd26e.HOTEL_W
V_CRUISE_TAS = pd.V_CRUISE_DESIGN       # the derived cruise at the station, layer 1
V_CRUISE_EAS = pd.V_CRUISE_EAS
STATION_ALT = pd.STATION_ALT
STATION_ALT_MTN = pd.STATION_ALT_MTN
FIELD_ELEV_DESIGN = pd.FIELD_ELEV_DESIGN
FIELD_ELEV_MAX = pd.FIELD_ELEV_MAX
DT_HOT, DT_COLD = pd.DT_HOT, pd.DT_COLD
CD_TRIM_CRUISE = sd.CD_TRIM_CRUISE      # layer 2's trim-drag finding, EXPORTED there for prop/mass
CAT_CLIMB_GATE = pd.CAT_CLIMB_GATE
RESERVE_FRAC = pd.RESERVE_FRAC
E_USABLE_WH = pd.E_USABLE_WH
PD26E_ETA_AT_IMPORT = (pd26e.ETA_PROP_CRUISE, pd26e.ETA_PROP_CLIMB)   # to prove the swap restores them
atm = prop26e.atm
bemt = prop26e.bemt
RHO_ST, T_ST, MU_ST, A_ST = atm(STATION_ALT)


# ──────────────────────────────────────────── 1. the aircraft's drag at the 26E-LE points
def drag_le(V, rho, mu, m=MTOW, cd_trim=0.0):
    """Level-flight drag on the EW-fit polar (layer 1's `pd.power_required_level`,
    turret and Starlink off), plus an optional trim-drag increment referenced to S
    (layer 2's CD_TRIM_CRUISE). N."""
    D = pd.power_required_level(m, V, rho, mu, hotel=0.0)[3]
    return D + 0.5 * rho * V * V * S_REF * cd_trim


def drag_26e(V, rho, mu, m=MTOW_26E):
    """The parent's own drag (its polar, turret on) — for the derivative identity only."""
    return prop26e.drag_at(V, rho, mu, m)


def climb_speed_le(h, dT=0.0, m=MTOW):
    """1.3 Vs at the EW-fit mass — the parent's helper with its mass argument used."""
    return prop26e.climb_speed(h, dT, m=m)


# ──────────────────── 2. PARENT-API FINDING — the equilibria rebuilt on the parent's helpers
# fischer26e_prop.motor_state binds R_PACK = pd26e.PACK["R_pack"] (the 12S18P module) at
# module scope and takes no pack argument; trim_point / wot_point bind the 26E's drag polar
# through drag_at (pd26e.power_required_level, turret and Starlink ON) and the 26E's hotel
# in P_el_total, and call that motor_state. The 26E-LE flies a 12S22P pack, the EW-fit
# polar and a different hotel. The three functions below are the parent's arithmetic term
# for term on the parent's own helpers (rm_at, iron_loss, esc_loss, bemt, rpm_for_thrust,
# winding_temperature, induced_velocity, _illinois), with the pack resistance, the drag
# function and the hotel as ARGUMENTS. With the parent's values they reproduce the parent's
# published points to machine precision (selfcheck).
def motor_state_le(Q, rpm, V_oc, T_wind=T_RM_REF, loss_scale=1.0, mot=None, r_pack=R_PACK_LE):
    """fischer26e_prop.motor_state with the pack resistance as an argument."""
    mot = MOTOR if mot is None else mot
    omega = rpm * RPM_RAD
    I_q = max(Q, 0.0) / mot.KT
    R = prop26e.rm_at(T_wind, mot) * loss_scale
    P_shaft = Q * omega
    P_cu = I_q * I_q * R
    P_fe = prop26e.iron_loss(rpm, loss_scale, mot)
    P_in = P_shaft + P_cu + P_fe
    V_pack = V_oc
    I_bus = P_el = 0.0
    for _ in range(12):
        P_esc = prop26e.esc_loss(I_bus, V_pack, loss_scale)
        P_el = P_in + P_esc
        I_bus = P_el / V_pack
        V_pack = V_oc - I_bus * r_pack
    V_m = mot.KT * omega + I_q * R
    eta_m = P_shaft / P_in if P_in > 0 else 0.0
    eta_esc = P_in / P_el if P_el > 0 else 0.0
    return dict(Q=Q, rpm=rpm, I_q=I_q, P_shaft=P_shaft, P_cu=P_cu, P_fe=P_fe,
                P_in=P_in, P_esc=P_el - P_in, P_el=P_el, I_bus=I_bus,
                V_pack=V_pack, V_m=V_m, V_m_max=M_MOD_MAX * V_pack,
                feasible=V_m <= M_MOD_MAX * V_pack + 1e-9, eta_m=eta_m,
                eta_esc=eta_esc, eta_chain=eta_m * eta_esc, R=R, T_wind=T_wind)


def rpm_cap_le(V_oc, I_q, T_wind=T_RM_REF, mot=None, r_pack=R_PACK_LE):
    """fischer26e_prop.rpm_cap on motor_state_le: the back-EMF ceiling with the sag of
    THIS pack."""
    mot = MOTOR if mot is None else mot
    n = mot.KV * M_MOD_MAX * V_oc
    for _ in range(20):
        st = motor_state_le(mot.KT * I_q, n, V_oc, T_wind, mot=mot, r_pack=r_pack)
        n = mot.KV * (M_MOD_MAX * st["V_pack"] - I_q * st["R"])
    return max(n, 0.0)


def trim_point_le(prop, V, h, dT=0.0, V_oc=None, var=None, loss_scale=1.0, T_req=None,
                  m=MTOW, mot=None, r_pack=R_PACK_LE, hotel=HOTEL_W, drag_fn=None, cd_trim=0.0):
    """fischer26e_prop.trim_point with the pack resistance, the drag function, the trim
    drag and the hotel as arguments. Thrust = drag: the rpm at which the prop gives the
    drag at (V, h, dT), then the motor, ESC and pack behind it, winding converged."""
    mot = MOTOR if mot is None else mot
    V_oc = V_BUS_NOM if V_oc is None else V_oc
    rho, T_K, mu, _a = atm(h, dT)
    if T_req is None:
        T_req = (drag_le(V, rho, mu, m, cd_trim) if drag_fn is None else drag_fn(V, rho, mu))
    n = prop26e.rpm_for_thrust(prop, T_req, V, rho, T_K, mu, var)
    if n is None:
        return None
    b = bemt(prop, V, n, rho, T_K, mu, var)
    T_amb = T_K - 273.15
    T_wind = T_amb + 20.0
    st = None
    for _ in range(THERMAL_ITER):
        st = motor_state_le(b["Q"], n, V_oc, T_wind, loss_scale, mot, r_pack)
        V_cool = V + prop26e.induced_velocity(b["T"], rho, prop.D)
        T_wind, _runaway = prop26e.winding_temperature(st["I_q"], n, T_amb, rho, V_cool, loss_scale, mot)
    eta_p = b["T"] * V / b["P"] if b["P"] > 0 else 0.0
    out = dict(prop=prop, V=V, h=h, dT=dT, rho=rho, T_amb=T_amb, mode="trim",
               T=b["T"], T_req=T_req, D=T_req, rpm=n, J=b["J"], CT=b["CT"], CP=b["CP"],
               eta_prop=eta_p, P_shaft=b["P"], Q=b["Q"], M_tip=b["M_tip"], V_tip=b["V_tip"],
               Re_lo=b["Re_lo"], Re_hi=b["Re_hi"], n_stall=b["n_stall"], n_buhl=b["n_buhl"],
               n_multi=b["n_multi"], resid=b["resid"], a_w_max=b["a_w_max"],
               n_annuli=b["n_annuli"], alpha_75=b["alpha_75"], T_wind=T_wind, V_cool=V_cool,
               P_el_total=st["P_el"] + hotel, hotel=hotel, eta_total=b["T"] * V / st["P_el"],
               rpm_cap=rpm_cap_le(V_oc, st["I_q"], T_wind, mot, r_pack), motor=mot, r_pack=r_pack)
    out.update({k: v for k, v in st.items() if k not in ("Q", "rpm")})
    return out


def wot_point_le(prop, V, h, dT=0.0, V_oc=None, var=None, loss_scale=1.0, I_lim=None,
                 m=MTOW, mot=None, r_pack=R_PACK_LE, hotel=HOTEL_W, drag_fn=None, cd_trim=0.0):
    """fischer26e_prop.wot_point with the same arguments added: the rpm where the torque
    the motor can deliver at the modulation-limited, sagged pack voltage (clipped at
    I_lim) equals the torque the prop absorbs; thrust, excess power, rate of climb and
    gradient on the EW-fit drag."""
    mot = MOTOR if mot is None else mot
    V_oc = V_BUS_NOM if V_oc is None else V_oc
    I_lim = mot.I_MAX if I_lim is None else I_lim
    KT_, KV_ = mot.KT, mot.KV
    rho, T_K, mu, _a = atm(h, dT)
    T_amb = T_K - 273.15
    T_wind = T_amb + 40.0
    b = st = None
    n = 0.0
    runaway = False
    for _ in range(THERMAL_ITER):
        R = prop26e.rm_at(T_wind, mot) * loss_scale

        def Q_motor(n_):
            V_pack = V_oc
            I_q = 0.0
            for _i in range(10):
                I_q = (M_MOD_MAX * V_pack - KT_ * n_ * RPM_RAD) / R
                I_q = min(max(I_q, 0.0), I_lim)
                s_ = motor_state_le(KT_ * I_q, n_, V_oc, T_wind, loss_scale, mot, r_pack)
                V_pack = s_["V_pack"]
            return KT_ * I_q

        def f(n_):
            return Q_motor(n_) - bemt(prop, V, n_, rho, T_K, mu, var)["Q"]

        n_hi = KV_ * M_MOD_MAX * V_oc
        if f(n_hi) >= 0:
            n = n_hi
        else:
            n = prop26e._illinois(f, RPM_FLOOR, n_hi, tol=1e-6)[0]
        b = bemt(prop, V, n, rho, T_K, mu, var)
        st = motor_state_le(b["Q"], n, V_oc, T_wind, loss_scale, mot, r_pack)
        V_cool = V + prop26e.induced_velocity(b["T"], rho, prop.D)
        T_wind, runaway = prop26e.winding_temperature(st["I_q"], n, T_amb, rho, V_cool, loss_scale, mot)
    if V > 0:
        D = drag_le(V, rho, mu, m, cd_trim) if drag_fn is None else drag_fn(V, rho, mu)
    else:
        D = 0.0
    roc = (b["T"] - D) * V / (m * G0) if V > 0 else 0.0
    eta_p = b["T"] * V / b["P"] if (b["P"] > 0 and V > 0) else 0.0
    limiter = ("rating" if st["I_q"] >= I_lim - 1e-6 else
               "back-EMF" if st["V_m"] >= M_MOD_MAX * st["V_pack"] - 1e-6 else "torque match")
    out = dict(prop=prop, V=V, h=h, dT=dT, rho=rho, T_amb=T_amb, mode="WOT",
               T=b["T"], D=D, rpm=n, J=b["J"], CT=b["CT"], CP=b["CP"], eta_prop=eta_p,
               P_shaft=b["P"], Q=b["Q"], M_tip=b["M_tip"], V_tip=b["V_tip"],
               Re_lo=b["Re_lo"], Re_hi=b["Re_hi"], n_stall=b["n_stall"], n_buhl=b["n_buhl"],
               n_multi=b["n_multi"], alpha_75=b["alpha_75"], resid=b["resid"], a_w_max=b["a_w_max"],
               n_annuli=b["n_annuli"], T_wind=T_wind, V_cool=V_cool, roc=roc,
               grad=(b["T"] - D) / (m * G0), TW=b["T"] / (m * G0), limiter=limiter,
               P_el_total=st["P_el"] + hotel, hotel=hotel,
               rpm_cap=rpm_cap_le(V_oc, st["I_q"], T_wind, mot, r_pack), runaway=runaway,
               motor=mot, r_pack=r_pack)
    out.update({k: v for k, v in st.items() if k not in ("Q", "rpm")})
    return out


# the derivative identity: the rebuilt wrappers at the PARENT's inputs
_D26 = lambda V, rho, mu: drag_26e(V, rho, mu)
CRUISE_IDENTITY = trim_point_le(PROP, pd26e.V_CRUISE_DESIGN, pd26e.CRUISE_ALT, m=MTOW_26E,
                                r_pack=R_PACK_26E, hotel=HOTEL_26E_W, drag_fn=_D26)
LAUNCH_IDENTITY = wot_point_le(PROP, prop26e.V_EXIT, 0.0, m=MTOW_26E, r_pack=R_PACK_26E,
                               hotel=HOTEL_26E_W, drag_fn=_D26)
STATIC_IDENTITY = wot_point_le(PROP, 0.0, 0.0, m=MTOW_26E, r_pack=R_PACK_26E, hotel=HOTEL_26E_W,
                               drag_fn=_D26)
# the 22P pack's sag at the 26E's own cruise point: what the pack alone does to the chain
CRUISE_26E_ON_22P = trim_point_le(PROP, pd26e.V_CRUISE_DESIGN, pd26e.CRUISE_ALT, m=MTOW_26E,
                                  hotel=HOTEL_26E_W, drag_fn=_D26)

# ─────────────────────────────────────────── 3. the equilibria at the 26E-LE's points
# cruise at the design station: thrust = the EW-fit drag at the derived cruise speed
CRUISE = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT)
CRUISE_TRIM = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT, cd_trim=CD_TRIM_CRUISE)
CRUISE_END = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT, V_oc=V_OC["end of mission"])
CRUISE_TRIM_END = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT, V_oc=V_OC["end of mission"],
                                cd_trim=CD_TRIM_CRUISE)
CRUISE_SILENT = dict(CRUISE, hotel=pd.HOTEL_SILENT_W, P_el_total=CRUISE["P_el"] + pd.HOTEL_SILENT_W)
# the other stations layer 1 publishes, each at the cruise speed layer 1 picked there
CRUISE_COLD = trim_point_le(PROP, pd.MISSION_COLD["V"], STATION_ALT, dT=DT_COLD, hotel=pd.HOTEL_COLD_W)
CRUISE_HOT_STATION = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT, dT=DT_HOT)   # hot day, design field
CRUISE_HOT_HIGH = trim_point_le(PROP, pd.MISSION_HOT["V"], STATION_ALT_MTN, dT=DT_HOT)
CRUISE_MTN = trim_point_le(PROP, pd.MISSION_MTN["V"], STATION_ALT_MTN)
CRUISE_26E_ALT = trim_point_le(PROP, pd.MISSION_26E_ALT["V"], pd26e.CRUISE_ALT)   # the 26E's station, EW fit
# the published cruise figures
ETA_PROP_CRUISE_LE = CRUISE["eta_prop"]
ETA_MOTOR_CRUISE_LE = CRUISE["eta_m"]
ETA_ESC_CRUISE_LE = CRUISE["eta_esc"]
RPM_CRUISE_LE = CRUISE["rpm"]
Q_CRUISE_LE = CRUISE["Q"]
J_CRUISE_LE = CRUISE["J"]
P_SHAFT_CRUISE_LE_W = CRUISE["P_shaft"]
P_EL_CRUISE_LE_W = CRUISE["P_el_total"]            # full chain, incl. the EMCON-2 hotel
P_EL_CRUISE_TRIM_LE_W = CRUISE_TRIM["P_el_total"]  # with layer 2's trim drag
I_BUS_CRUISE_LE_A = CRUISE["I_bus"]
ETA_CHAIN_26E_CITED = pd26e.ETA_M_CRUISE_CITED * pd26e.ETA_ESC_CRUISE_CITED   # what layer 1's chain flies
ETA_CHAIN_CRUISE_LE = CRUISE["eta_chain"]
# layer 1's chain, decomposed: P = D V / eta_prop / (eta_m eta_esc) + hotel
P_PROP_L1_W = pd.P_CRUISE_W - HOTEL_W
P_EL_L1_AT_ETA_LE_W = CRUISE["D"] * V_CRUISE_TAS / ETA_PROP_CRUISE_LE / ETA_CHAIN_26E_CITED + HOTEL_W
# where the 26E-LE sits on the eta-J map against the 26E, and the peak of the map at this rpm
ETA_MAP_J = [0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1.0]
ETA_MAP_LE = [prop26e.bemt_J(PROP, J, RHO_ST, T_ST, MU_ST, rpm=RPM_CRUISE_LE) for J in ETA_MAP_J]
ETA_MAP_PEAK = max(ETA_MAP_LE, key=lambda r: r["eta"])
J_ETA_PEAK = ETA_MAP_PEAK["J"]


# ──────────────────────────────── 4. the climb: the frozen pair's WOT power, handed to layer 1
CLIMB_ALTS_LE = (FIELD_ELEV_DESIGN, 1000.0, STATION_ALT)      # the 500 -> 1,500 m climb band
CLIMB_PTS = {h: wot_point_le(PROP, climb_speed_le(h), h) for h in CLIMB_ALTS_LE}
CLIMB_HOT_HIGH = {h: wot_point_le(PROP, climb_speed_le(h, DT_HOT), h, DT_HOT)
                  for h in (FIELD_ELEV_MAX, STATION_ALT_MTN)}       # 1,500 m field, ISA+35, to 2,500 m
CLIMB_COLD = {h: wot_point_le(PROP, climb_speed_le(h, DT_COLD), h, DT_COLD) for h in CLIMB_ALTS_LE}
CLIMB_MTN = {h: wot_point_le(PROP, climb_speed_le(h), h) for h in (FIELD_ELEV_MAX, STATION_ALT_MTN)}
ETA_PROP_CLIMB_LE = sum(CLIMB_PTS[h]["eta_prop"] for h in CLIMB_ALTS_LE) / len(CLIMB_ALTS_LE)
ROC_CLIMB_TOP_LE = CLIMB_PTS[STATION_ALT]["roc"]
# PARENT-API FINDING: prop26e.shaft_power_available_bemt(V, rho, m) scales the motor with
# pd26e.motor_power_factor(m) — a convenience for the 26E's sizing loop. The 26E-LE's motor
# is the FROZEN pair, so its WOT table is re-tabulated at the EW-fit climb speed and the
# mass argument layer 1 passes is accepted and IGNORED. (pd.climb_energy calls
# pd26e.shaft_power_available(V, rho, m) with m = pd.MTOW — see UPSTREAM FINDING.)
SURROGATE_H_MAX = prop26e.SURROGATE_H_MAX
SURROGATE_H_STEP = prop26e.SURROGATE_H_STEP


def _surrogate_table_le():
    tab = []
    h = 0.0
    while h <= SURROGATE_H_MAX + 1e-9:
        rho = atm(h)[0]
        tab.append((rho, wot_point_le(PROP, climb_speed_le(h), h)["P_shaft"]))
        h += SURROGATE_H_STEP
    return sorted(tab)


SHAFT_SURROGATE_LE = _surrogate_table_le()


def _interp_rho(tab, rho):
    if rho <= tab[0][0]:
        return tab[0][1]
    if rho >= tab[-1][0]:
        return tab[-1][1]
    for (r0, p0), (r1, p1) in zip(tab, tab[1:]):
        if r0 <= rho <= r1:
            return p0 + (p1 - p0) * (rho - r0) / (r1 - r0)
    return tab[-1][1]


def shaft_power_available_le(V_air, rho, m=None):
    """Drop-in for pd26e.shaft_power_available inside pd.mission: the frozen pair's WOT
    BEMT shaft power at the 26E-LE's 1.3 Vs, linear in density. `m` is accepted for the
    interface and ignored — the motor does not scale with the derivative's mass."""
    return _interp_rho(SHAFT_SURROGATE_LE, rho)


# the table against what layer 1 actually flies for the LE: pd26e.shaft_power_available at
# m = pd.MTOW (its U11 table x motor_power_factor(61.41 kg)), and the 26E's own BEMT table
F_MOTOR_L1_LE = pd26e.motor_power_factor(MTOW)         # what pd.climb_energy scales the table by
F_MOTOR_FROZEN = pd26e.MOTOR_POWER_FACTOR               # the frozen motor's factor
WOT_TABLE_LE = [(rho, P, pd26e.shaft_power_available(0.0, rho, MTOW), pd26e.shaft_power_available(0.0, rho),
                 prop26e.shaft_power_available_bemt(0.0, rho))
                for rho, P in SHAFT_SURROGATE_LE]
WOT_TABLE_LE_WORST = max(abs(P / Pr - 1) for _r, P, Pr, _f, _b in WOT_TABLE_LE)   # vs what pd flies
WOT_TABLE_VS_26E_WORST = max(abs(P / Pb - 1) for _r, P, _pr, _f, Pb in WOT_TABLE_LE)  # vs the 26E's BEMT table


def mission_at(eta_cr, eta_cl, shaft_fn=None, **kw):
    """pd.mission(**kw) with pd26e's ETA_PROP_CRUISE / ETA_PROP_CLIMB (and optionally its
    shaft_power_available) swapped for the given ones and RESTORED afterwards — the
    parent's own controlled swap, prop26e.run_pd_with. Layer 1 reads them live."""
    return prop26e.run_pd_with(pd.mission, eta_cr, eta_cl, shaft_fn, **kw)


MISSION_L1 = pd.MISSION                                           # layer 1 as published
MISSION_ETA_SWAP = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE)              # the brief's letter
MISSION_ETA_SWAP_BEMT = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE, shaft_power_available_le)
MISSION_SILENT_BEMT = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE, shaft_power_available_le,
                                 hotel=pd.HOTEL_SILENT_W)
MISSION_COLD_BEMT = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE, shaft_power_available_le,
                               dT=DT_COLD, hotel=pd.HOTEL_COLD_W)
MISSION_HOT_BEMT = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE, shaft_power_available_le,
                              h_field=FIELD_ELEV_MAX, dT=DT_HOT)
MISSION_MTN_BEMT = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE, shaft_power_available_le,
                              h_field=FIELD_ELEV_MAX)
MISSION_26E_ALT_BEMT = mission_at(ETA_PROP_CRUISE_LE, ETA_PROP_CLIMB_LE, shaft_power_available_le,
                                  h_agl=pd26e.H_AGL_DESIGN)
E_CLIMB_LE_WH = MISSION_ETA_SWAP_BEMT["E_climb"]
T_CLIMB_LE_S = MISSION_ETA_SWAP_BEMT["t_climb"]
E_CLIMB_HOT_WH = MISSION_HOT_BEMT["E_climb"]
E_CLIMB_COLD_WH = MISSION_COLD_BEMT["E_climb"]


# ─────────────────────────────── 5. the station time on the full chain; does cruise move?
def onstation_le(P_el_total, E_climb, E_usable=E_USABLE_WH, E_desc=None):
    """Layer 1's bookkeeping (pd.mission) with THIS module's cruise electrical power:
    (usable / (1 + reserve) - climb - descent) / P. Reproduces pd.T_ONSTATION on layer
    1's own numbers (selfcheck)."""
    E_desc = MISSION_L1["E_desc"] if E_desc is None else E_desc
    return (E_usable / (1 + RESERVE_FRAC) - E_climb - E_desc) / P_el_total


T_ONSTATION_L1 = pd.T_ONSTATION
T_ONSTATION_ETA_SWAP = MISSION_ETA_SWAP["t"]
T_ONSTATION_ETA_SWAP_BEMT = MISSION_ETA_SWAP_BEMT["t"]
T_ONSTATION_FULL = onstation_le(P_EL_CRUISE_LE_W, E_CLIMB_LE_WH)
T_ONSTATION_TRIM = onstation_le(P_EL_CRUISE_TRIM_LE_W, E_CLIMB_LE_WH)       # with CD_TRIM_CRUISE
T_ONSTATION_SILENT = onstation_le(CRUISE_SILENT["P_el_total"], MISSION_SILENT_BEMT["E_climb"],
                                  E_desc=pd.MISSION_SILENT["E_desc"])
T_ONSTATION_COLD = onstation_le(CRUISE_COLD["P_el_total"], E_CLIMB_COLD_WH, E_desc=pd.MISSION_COLD["E_desc"])
T_ONSTATION_HOT_HIGH = onstation_le(CRUISE_HOT_HIGH["P_el_total"], E_CLIMB_HOT_WH, E_desc=pd.MISSION_HOT["E_desc"])
T_ONSTATION_MTN = onstation_le(CRUISE_MTN["P_el_total"], MISSION_MTN_BEMT["E_climb"], E_desc=pd.MISSION_MTN["E_desc"])
T_ONSTATION_26E_ALT = onstation_le(CRUISE_26E_ALT["P_el_total"], MISSION_26E_ALT_BEMT["E_climb"],
                                   E_desc=pd.MISSION_26E_ALT["E_desc"])
DT_TRIM_H = T_ONSTATION_TRIM - T_ONSTATION_FULL
# the band from the parent's named model choices, at THIS cruise point
VAR_LOW, VAR_HIGH = prop26e.VAR_LOW, prop26e.VAR_HIGH
LOSS_BAND = prop26e.LOSS_BAND
CRUISE_LO = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT, var=VAR_LOW, loss_scale=1 + LOSS_BAND)
CRUISE_HI = trim_point_le(PROP, V_CRUISE_TAS, STATION_ALT, var=VAR_HIGH, loss_scale=1 - LOSS_BAND)
ETA_PROP_CRUISE_LE_LO, ETA_PROP_CRUISE_LE_HI = CRUISE_LO["eta_prop"], CRUISE_HI["eta_prop"]
E_CLIMB_LO_WH = mission_at(CRUISE_LO["eta_prop"], ETA_PROP_CLIMB_LE * CRUISE_LO["eta_prop"] / ETA_PROP_CRUISE_LE,
                           shaft_power_available_le)["E_climb"]
E_CLIMB_HI_WH = mission_at(CRUISE_HI["eta_prop"], ETA_PROP_CLIMB_LE * CRUISE_HI["eta_prop"] / ETA_PROP_CRUISE_LE,
                           shaft_power_available_le)["E_climb"]
T_ONSTATION_FULL_LO = onstation_le(CRUISE_LO["P_el_total"], E_CLIMB_LO_WH)
T_ONSTATION_FULL_HI = onstation_le(CRUISE_HI["P_el_total"], E_CLIMB_HI_WH)


def cruise_scan(cd_trim=0.0, dV=0.1, span=1.8):
    """The best-endurance speed on the FULL chain: the trim equilibrium swept from
    1.3 Vs (layer 1's floor) to `span` x Vs at the station; (V, point) at minimum
    pack power. Layer 1's cruise_point held eta_prop constant over V; here the BEMT
    eta moves with J, so the minimum may move."""
    V_s = pd26e.stall_speed(MTOW, RHO_ST)
    V = pd26e.CRUISE_VS_MARGIN * V_s
    best = None
    while V <= span * V_s + 1e-9:
        p = trim_point_le(PROP, V, STATION_ALT, cd_trim=cd_trim)
        if p is not None and (best is None or p["P_el_total"] < best[1]["P_el_total"]):
            best = (V, p)
        V += dV
    return best


V_CRUISE_FULL, CRUISE_FULL_BEST = cruise_scan()
CRUISE_MOVES = V_CRUISE_FULL > V_CRUISE_TAS + 0.05       # more than one layer-1 scan step
T_ONSTATION_FULL_BEST = onstation_le(CRUISE_FULL_BEST["P_el_total"], E_CLIMB_LE_WH)

# ──────────────────────────────────────────────────── 6. launch on the 26E's catapult
LAUNCH_CORNER = wot_point_le(PROP, pd.LAUNCH_CORNER["V_exit"], FIELD_ELEV_MAX, DT_HOT)
LAUNCH_FIELD = wot_point_le(PROP, pd.LAUNCH_FIELD["V_exit"], FIELD_ELEV_DESIGN)
LAUNCH_SL = wot_point_le(PROP, pd.LAUNCH_SL["V_exit"], 0.0)
STATIC_SL = wot_point_le(PROP, 0.0, 0.0)
STATIC_CORNER = wot_point_le(PROP, 0.0, FIELD_ELEV_MAX, DT_HOT)
T_LAUNCH_CORNER_N = LAUNCH_CORNER["T"]
GRAD_LAUNCH_CORNER = LAUNCH_CORNER["grad"]
GRAD_LAUNCH_FIELD = LAUNCH_FIELD["grad"]
LAUNCH_GATE_MET = GRAD_LAUNCH_CORNER >= CAT_CLIMB_GATE
# the band at the corner release: the LOW set's -2 deg pitch lets a torque-limited prop turn
# faster at low J, so "LOW" is not necessarily lower here — the worst of the named set is taken
LAUNCH_CORNER_BAND = [(lbl, wot_point_le(PROP, pd.LAUNCH_CORNER["V_exit"], FIELD_ELEV_MAX, DT_HOT, var=var,
                                         loss_scale=ls))
                      for lbl, var, ls in (("LOW", VAR_LOW, 1 + LOSS_BAND), ("HIGH", VAR_HIGH, 1 - LOSS_BAND))]
GRAD_LAUNCH_CORNER_WORST = min(GRAD_LAUNCH_CORNER, *(p_["grad"] for _l, p_ in LAUNCH_CORNER_BAND))
GRAD_LAUNCH_CORNER_WORST_CASE = min([("nominal", LAUNCH_CORNER)] + LAUNCH_CORNER_BAND, key=lambda t: t[1]["grad"])[0]
# UPSTREAM FINDING material: layer 1's launch drag is on the 26E polar (turret ON)
_rho_c, _T_c, _mu_c, _a_c = atm(FIELD_ELEV_MAX, DT_HOT)
D_EXIT_CORNER_LE = drag_le(pd.LAUNCH_CORNER["V_exit"], _rho_c, _mu_c)
D_EXIT_CORNER_L1 = pd.LAUNCH_CORNER["D"]
T_STATIC_SL_N = STATIC_SL["T"]

# ─────────────────────────────────────────── 7. the pitch option, same family (R-PROP-LE-1)
# Every pitch ratio of the parent's family at the chosen diameter and blade count, on the
# FROZEN motor, at the 26E-LE's cruise: full-chain pack power and station time, and the
# two gates the prop must still make (launch gradient at the corner, cruise held). The
# prop is a common part: a gain above OPTION_THRESHOLD_H is published as an OPTION.
OPTION_THRESHOLD_H = 0.10       # h (6 min) of station time — ASSUMED, written as a decision
PITCH_RATIOS = prop26e.PITCH_RATIOS


def pitch_row(pdr):
    p = prop26e.Prop(PROP_D_IN, pdr, B=PROP.B)
    cr = trim_point_le(p, V_CRUISE_TAS, STATION_ALT)
    la = wot_point_le(p, pd.LAUNCH_CORNER["V_exit"], FIELD_ELEV_MAX, DT_HOT)
    t = onstation_le(cr["P_el_total"], E_CLIMB_LE_WH) if cr is not None else float("nan")
    ok = cr is not None and cr["feasible"] and la["grad"] >= CAT_CLIMB_GATE
    return dict(prop=p, cruise=cr, launch=la, t=t, ok=ok)


PITCH_SCREEN = [pitch_row(pdr) for pdr in PITCH_RATIOS]
PITCH_BEST = max((r for r in PITCH_SCREEN if r["ok"]), key=lambda r: r["t"])
PITCH_BEST_OTHER = max((r for r in PITCH_SCREEN if r["ok"] and r["prop"].PD != PROP.PD), key=lambda r: r["t"])
PITCH_GAIN_H = PITCH_BEST_OTHER["t"] - T_ONSTATION_FULL
PITCH_OPTION = PITCH_GAIN_H > OPTION_THRESHOLD_H       # True -> R-PROP-LE-1 names it as an option
PITCH_IS_26E = PITCH_BEST["prop"].PD == PROP.PD

# ─────────────────────────────────────────── 8. tip speed, tip Mach, BPF — for `sig`
TIP_SPEED_CRUISE_LE = CRUISE["V_tip"]
TIP_MACH_CRUISE_LE = CRUISE["M_tip"]
BPF_CRUISE_LE_HZ = PROP.B * RPM_CRUISE_LE / 60.0
TIP_SPEED_CLIMB_LE = CLIMB_PTS[STATION_ALT]["V_tip"]
TIP_MACH_CLIMB_LE = CLIMB_PTS[STATION_ALT]["M_tip"]
BPF_CLIMB_LE_HZ = PROP.B * CLIMB_PTS[STATION_ALT]["rpm"] / 60.0
TIP_MACH_MAX_LE = max(p_["M_tip"] for p_ in (STATIC_SL, STATIC_CORNER, LAUNCH_CORNER, LAUNCH_FIELD, LAUNCH_SL,
                                             *CLIMB_PTS.values(), *CLIMB_HOT_HIGH.values(), *CLIMB_COLD.values()))
DISC_LOADING_CRUISE = CRUISE["T"] / (math.pi * PROP.R ** 2)

# ──────────────────────── 9. the copper at the lower-altitude climb — install26e's network
# fischer26e_install.motor_point(I_bus, rpm, T_amb_K, rho, V_cool) is parameterised: it
# is CALLED at the 26E-LE's WOT climb points (the way install's own motor_case() calls it),
# with the cooling velocity built by install's rule. The verdict is install's, not this
# file's; it is reported here because the brief asks where the lower, denser climb puts it.
WAKE_FRAC = install26e.WAKE_VELOCITY_FRAC
T_WIND_LIMIT_C = install26e.T_WIND_LIMIT_C


def winding_install(pt):
    """install26e.motor_point at a WOT point of this file: (T_wind C, met)."""
    rho, T_K, _mu, _a = atm(pt["h"], pt["dT"])
    V_cool = WAKE_FRAC * pt["V"] + install26e.induced_velocity(pt["T"], rho)
    r = install26e.motor_point(pt["I_q"], pt["rpm"], T_K, rho, V_cool)
    return r["T_wind"], r["met"], r


WINDING_CASES = [
    (f"climb WOT {FIELD_ELEV_DESIGN:,.0f} m ISA (first metres after release)", CLIMB_PTS[FIELD_ELEV_DESIGN]),
    (f"climb WOT {STATION_ALT:,.0f} m ISA (top of the design climb)", CLIMB_PTS[STATION_ALT]),
    (f"climb WOT {FIELD_ELEV_MAX:,.0f} m ISA{DT_HOT:+.0f} (hot-and-high field)", CLIMB_HOT_HIGH[FIELD_ELEV_MAX]),
    (f"climb WOT {STATION_ALT_MTN:,.0f} m ISA{DT_HOT:+.0f} (hot-and-high top)", CLIMB_HOT_HIGH[STATION_ALT_MTN]),
    (f"static WOT {FIELD_ELEV_MAX:,.0f} m ISA{DT_HOT:+.0f} (on the rail)", STATIC_CORNER),
]
WINDING = [(lbl, pt, *winding_install(pt)[:2]) for lbl, pt in WINDING_CASES]
WINDING_WORST = max(WINDING, key=lambda w: w[2])
# the 26E's own hottest install case, live, for scale
WINDING_26E_WORST = max(install26e.MOTOR_CASES, key=lambda c: c["pt"]["T_wind"])
WINDING_26E_WORST_CLIMB = max((c for c in install26e.MOTOR_CASES if c["V_free"] > 0), key=lambda c: c["pt"]["T_wind"])
WINDING_WORST_CLIMB = max((w for w in WINDING if w[1]["V"] > 0), key=lambda w: w[2])

# ───────────────────────────────────────────────────── 10. the delta against the 26E
DELTA_ROWS = [
    ("cruise TAS, m/s", pd26e.V_CRUISE_DESIGN, V_CRUISE_TAS, "station, mass, polar (pd)"),
    ("cruise density, kg/m^3", pd26e.RHO_CR, RHO_ST, "1,000 m AGL"),
    ("cruise thrust = drag, N", prop26e.CRUISE["T"], CRUISE["T"], "EW-fit polar, denser air"),
    ("cruise rpm", prop26e.RPM_CRUISE, RPM_CRUISE_LE, "lower J at lower V"),
    ("cruise J", prop26e.J_CRUISE, J_CRUISE_LE, ""),
    ("cruise torque, Nm", prop26e.CRUISE["Q"], Q_CRUISE_LE, ""),
    ("cruise shaft power, W", prop26e.P_SHAFT_CRUISE_W, P_SHAFT_CRUISE_LE_W, ""),
    ("eta_prop cruise", prop26e.ETA_PROP_CRUISE_BEMT, ETA_PROP_CRUISE_LE, "where on the eta-J map"),
    ("eta_motor cruise", prop26e.ETA_MOTOR_CRUISE, ETA_MOTOR_CRUISE_LE, "lower torque, lower rpm"),
    ("eta_ESC cruise", prop26e.ETA_ESC_CRUISE, ETA_ESC_CRUISE_LE, "lower bus current"),
    ("cruise bus current, A", prop26e.CRUISE["I_bus"], I_BUS_CRUISE_LE_A, ""),
    ("cruise pack sag, V", V_BUS_NOM - prop26e.CRUISE["V_pack"], V_BUS_NOM - CRUISE["V_pack"], "12S22P: less R, less I"),
    ("P_el cruise incl. hotel, W", prop26e.P_EL_CRUISE_W, P_EL_CRUISE_LE_W, "full chain; hotel 124.5 vs 131"),
    ("P_el cruise, trimmed, W", prop26e.P_EL_CRUISE_W, P_EL_CRUISE_TRIM_LE_W, "+ sd.CD_TRIM_CRUISE (LE only)"),
    ("eta_prop climb (mean of 3 alt.)", prop26e.ETA_PROP_CLIMB_BEMT, ETA_PROP_CLIMB_LE, "500-1,500 m vs 500-3,700 m"),
    ("climb energy, Wh", prop26e.E_CLIMB_BEMT_WH, E_CLIMB_LE_WH, "1,000 m AGL vs 3,200 m"),
    ("top-of-climb RoC, m/s", prop26e.ROC_TOP_BEMT, ROC_CLIMB_TOP_LE, "denser air, lighter"),
    ("launch thrust at exit, N", prop26e.T_LAUNCH_N, LAUNCH_SL["T"], "sea level, 1.2 Vs at the LE mass"),
    ("launch thrust at the corner, N", prop26e.CORNER_HOT["T"], T_LAUNCH_CORNER_N, "26E: 4,700 m climb pt; LE: 1,500 m exit"),
    ("launch gradient at release (SL)", prop26e.GRAD_LAUNCH, LAUNCH_SL["grad"], "EW-fit drag"),
    ("static thrust SL, N", prop26e.T_STATIC_SL_N, T_STATIC_SL_N, "22P pack sags less"),
    ("tip speed at cruise, m/s", prop26e.TIP_SPEED_CRUISE, TIP_SPEED_CRUISE_LE, "for sig"),
    ("tip Mach at cruise", prop26e.TIP_MACH_CRUISE, TIP_MACH_CRUISE_LE, "warmer, slower"),
    ("BPF at cruise, Hz", prop26e.BPF_CRUISE_HZ, BPF_CRUISE_LE_HZ, "for sig"),
    ("highest tip Mach at any WOT point", prop26e.TIP_MACH_MAX, TIP_MACH_MAX_LE, "LE envelope tops at 2,500 m"),
    ("on station, h (full chain)", prop26e.T_ONSTATION_FULL, T_ONSTATION_FULL, "22P pack, 1,000 m AGL, EMCON-2"),
    ("propeller, in x in", PROP_D_IN, PROP_D_IN, "COMMON PART (D5 spirit)"),
    ("motor torque scale kq", prop26e.MOTOR_KQ, MOTOR.kq, "COMMON PART"),
]

# ═══════════════════════════════════════════════════════════════════════ reports
W = pd.W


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


def _pt_line(label, p):
    if p is None:
        return f"  {label:34s}{'CANNOT HOLD THE POINT below the modulation ceiling':>50s}"
    lim = p.get("limiter", "thrust=drag")
    return (f"  {label:34s}{p['V']:6.2f}{p['rho']:7.3f}{p['rpm']:7.0f}{p['J']:6.2f}{p['T']:7.1f}"
            f"{p['eta_prop']:7.3f}{p['P_shaft']:7.0f}{p['I_q']:6.1f}{p['V_pack']:6.1f}{p['eta_m']:7.3f}"
            f"{p['eta_esc']:6.3f}{p['P_el_total']:7.0f}{p['T_wind']:6.0f}  {lim}")


def _pt_header():
    return (f"  {'point':34s}{'V m/s':>6s}{'rho':>7s}{'rpm':>7s}{'J':>6s}{'T N':>7s}{'eta_p':>7s}"
            f"{'P_sh W':>7s}{'I_q A':>6s}{'V_pk':>6s}{'eta_m':>7s}{'e_esc':>6s}{'P_el W':>7s}{'T_w C':>6s}  limiter")


def header_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `prop`: THE 26E'S PROPELLER AND MOTOR AT THE 26E-LE'S POINTS")
    _hr()
    print()
    print("1. THE PAIR (frozen, fischer26e_prop) AND THE POINTS IT IS CALLED AT")
    say(f"propeller {PROP.name} (P/D {PROP.PD:.2f}, pitch {prop26e.PROP_PITCH_IN:.1f} in), folding "
        f"{prop26e.BLADE_WORD[PROP.B]}-blade, solidity {prop26e.PROP_SOLIDITY:.4f}; motor {MOTOR.name}: KV "
        f"{MOTOR.KV:.1f} rpm/V, {MOTOR.I_MAX:.1f} A / {MOTOR.Q_MAX:.2f} Nm continuous, kq {MOTOR.kq:.4f}, kkv "
        f"{MOTOR.kkv:.4f}; ESC and loss constants the parent's. Both are COMMON PARTS and are not re-selected.")
    say(f"aircraft: {MTOW:.2f} kg (26E {MTOW_26E:.2f}), EW-fit polar (turret and Starlink off), 12S{pd.P_TOTAL}P pack "
        f"R_pack {R_PACK_LE * 1000:.2f} mOhm (26E 12S{pd26e.PACK['P']}P {R_PACK_26E * 1000:.2f}), hotel {HOTEL_W:.1f} W at "
        f"{pd.EMCON_DESIGN} (26E {HOTEL_26E_W:.1f}); station {STATION_ALT:,.0f} m MSL, rho {RHO_ST:.4f} kg/m^3 "
        f"(26E {pd26e.CRUISE_ALT:,.0f} m, {pd26e.RHO_CR:.4f}); cruise {V_CRUISE_TAS:.2f} m/s TAS = {V_CRUISE_EAS:.2f} EAS "
        f"(26E {pd26e.V_CRUISE_DESIGN:.2f} TAS).")
    say(f"the climb: {FIELD_ELEV_DESIGN:,.0f} -> {STATION_ALT:,.0f} m ISA; hot-and-high {FIELD_ELEV_MAX:,.0f} -> "
        f"{STATION_ALT_MTN:,.0f} m at ISA{DT_HOT:+.0f}; arctic ISA{DT_COLD:+.2f} (-40 C at the station). Launch at "
        f"the corner's 1.2 Vs = {pd.LAUNCH_CORNER['V_exit']:.2f} m/s, {FIELD_ELEV_MAX:,.0f} m ISA{DT_HOT:+.0f}.")


def parent_api_report():
    print()
    _hr()
    print("2. PARENT-API FINDING — fischer26e_prop binds 26E constants inside its equilibria")
    _hr()
    say("(a) fischer26e_prop.motor_state binds R_PACK = pd26e.PACK['R_pack'] (12S18P) at module scope, no "
        "pack argument. Rebuilt as motor_state_le(..., r_pack) on the parent's rm_at / iron_loss / esc_loss, "
        "same arithmetic. rpm_cap -> rpm_cap_le on it.")
    say("(b) fischer26e_prop.trim_point / wot_point bind the 26E's drag (drag_at -> pd26e.power_required_level, "
        "turret and Starlink ON), the 26E's HOTEL_W in P_el_total, and that motor_state. Rebuilt as trim_point_le / "
        "wot_point_le on bemt, rpm_for_thrust, _illinois, winding_temperature, induced_velocity, with the drag "
        "function, the trim drag, the hotel and the pack resistance as arguments. The mass argument the parent "
        "already has is used.")
    say("(c) fischer26e_prop.shaft_power_available_bemt(V, rho, m) scales the motor by "
        "pd26e.motor_power_factor(m) — right for the 26E's sizing loop, wrong for a FROZEN motor on a derivative. "
        "Replaced by shaft_power_available_le, the same pair's WOT table re-tabulated at the EW-fit 1.3 Vs, "
        "ignoring m. run_pd_with is the parent's and is used as is.")
    say("(d) fischer26e_install.motor_point(I_bus, rpm, T_amb_K, rho, V_cool) is parameterised: called, not "
        "copied (section 9).")
    print()
    print(f"  THE DERIVATIVE IDENTITY (the rebuilt wrappers at the parent's inputs, 26E pack, polar, hotel):")
    print(f"  {'figure':<30}{'fischer26e_prop':>16}{'rebuilt here':>16}{'delta':>12}")
    for lbl, a, b in (("cruise rpm", prop26e.CRUISE["rpm"], CRUISE_IDENTITY["rpm"]),
                      ("cruise eta_prop", prop26e.CRUISE["eta_prop"], CRUISE_IDENTITY["eta_prop"]),
                      ("cruise P_el incl. hotel, W", prop26e.CRUISE["P_el_total"], CRUISE_IDENTITY["P_el_total"]),
                      ("cruise V_pack, V", prop26e.CRUISE["V_pack"], CRUISE_IDENTITY["V_pack"]),
                      ("cruise rpm_cap", prop26e.CRUISE["rpm_cap"], CRUISE_IDENTITY["rpm_cap"]),
                      ("launch WOT rpm", prop26e.LAUNCH_PT["rpm"], LAUNCH_IDENTITY["rpm"]),
                      ("launch thrust, N", prop26e.LAUNCH_PT["T"], LAUNCH_IDENTITY["T"]),
                      ("launch gradient", prop26e.LAUNCH_PT["grad"], LAUNCH_IDENTITY["grad"]),
                      ("static thrust SL, N", prop26e.STATIC_SL["T"], STATIC_IDENTITY["T"]),
                      ("static T_wind, C", prop26e.STATIC_SL["T_wind"], STATIC_IDENTITY["T_wind"])):
        print(f"  {lbl:<30}{a:16.6f}{b:16.6f}{b - a:12.2e}")
    say(f"the 22P pack alone, at the 26E's own cruise point: sag {V_BUS_NOM - prop26e.CRUISE['V_pack']:.3f} -> "
        f"{V_BUS_NOM - CRUISE_26E_ON_22P['V_pack']:.3f} V, P_el {prop26e.CRUISE['P_el_total']:.2f} -> "
        f"{CRUISE_26E_ON_22P['P_el_total']:.2f} W ({CRUISE_26E_ON_22P['P_el_total'] - prop26e.CRUISE['P_el_total']:+.2f} W: "
        f"the sag enters the ESC's switching term only).")


def cruise_report():
    print()
    _hr()
    print(f"3. CRUISE — thrust = the EW-fit drag at {V_CRUISE_TAS:.2f} m/s TAS, {STATION_ALT:,.0f} m, on the 12S{pd.P_TOTAL}P pack")
    _hr()
    print(_pt_header())
    print(_pt_line(f"the 26E at its cruise (live, parent)", prop26e.CRUISE))
    print(_pt_line(f"26E-LE cruise {STATION_ALT:,.0f} m ISA", CRUISE))
    print(_pt_line(f"  + sd.CD_TRIM_CRUISE {CD_TRIM_CRUISE:.5f}", CRUISE_TRIM))
    print(_pt_line("  end-of-mission pack", CRUISE_END))
    print(_pt_line("  trimmed, end-of-mission pack", CRUISE_TRIM_END))
    print(_pt_line(f"  cold ISA{DT_COLD:+.0f}, heaters on", CRUISE_COLD))
    print(_pt_line(f"  hot day ISA{DT_HOT:+.0f}, design field", CRUISE_HOT_STATION))
    print(_pt_line(f"  hot-and-high {STATION_ALT_MTN:,.0f} m ISA{DT_HOT:+.0f}", CRUISE_HOT_HIGH))
    print(_pt_line(f"  mountain {STATION_ALT_MTN:,.0f} m ISA", CRUISE_MTN))
    print(_pt_line(f"  the 26E's station {pd26e.CRUISE_ALT:,.0f} m, EW fit", CRUISE_26E_ALT))
    print(f"  (P_el includes the hotel of the case: {HOTEL_W:.1f} W EMCON-2, {pd.HOTEL_COLD_W:.1f} W cold; the 26E row "
          f"{HOTEL_26E_W:.0f} W. T_w is the copper")
    print(f"   temperature the losses are evaluated at, not a verdict)")
    print()
    print(f"  THE CHAIN AGAINST LAYER 1'S — P = D V / eta_prop / (eta_m eta_esc) + hotel:")
    print(f"  {'':<48}{'layer 1 (pd)':>14}{'this module':>14}")
    print(f"  {'drag at cruise, N':<48}{CRUISE['D']:14.3f}{CRUISE['T']:14.3f}")
    print(f"  {'eta_prop':<48}{pd26e.ETA_PROP_CRUISE:14.4f}{ETA_PROP_CRUISE_LE:14.4f}")
    print(f"  {'eta_motor x eta_ESC':<48}{ETA_CHAIN_26E_CITED:14.4f}{ETA_CHAIN_CRUISE_LE:14.4f}")
    print(f"  {'  eta_motor':<48}{pd26e.ETA_M_CRUISE_CITED:14.4f}{ETA_MOTOR_CRUISE_LE:14.4f}")
    print(f"  {'  eta_ESC':<48}{pd26e.ETA_ESC_CRUISE_CITED:14.4f}{ETA_ESC_CRUISE_LE:14.4f}")
    print(f"  {'propulsive power at the pack, W':<48}{P_PROP_L1_W:14.2f}{CRUISE['P_el']:14.2f}")
    print(f"  {'P_el at the pack incl. hotel, W':<48}{pd.P_CRUISE_W:14.2f}{P_EL_CRUISE_LE_W:14.2f}")
    print(f"  {'layer 1 chain at this eta_prop, W':<48}{'':>14}{P_EL_L1_AT_ETA_LE_W:14.2f}")
    say(f"eta_prop at the 26E-LE's cruise is {ETA_PROP_CRUISE_LE:.4f} against the {pd26e.ETA_PROP_CRUISE:.4f} layer "
        f"1 carries (the 26E's own cruise figure, CITED there): {ETA_PROP_CRUISE_LE - pd26e.ETA_PROP_CRUISE:+.4f}. "
        f"The prop takes {P_EL_L1_AT_ETA_LE_W - pd.P_CRUISE_W:+.2f} W on layer 1's chain and the motor/ESC at "
        f"this lower torque and current give {P_EL_CRUISE_LE_W - P_EL_L1_AT_ETA_LE_W:+.2f} W back: the pack power "
        f"is {P_EL_CRUISE_LE_W - pd.P_CRUISE_W:+.2f} W ({P_EL_CRUISE_LE_W / pd.P_CRUISE_W - 1:+.2%}) against "
        f"pd.P_CRUISE_W. With layer 2's trim drag it is {P_EL_CRUISE_TRIM_LE_W:.1f} W "
        f"({P_EL_CRUISE_TRIM_LE_W - pd.P_CRUISE_W:+.1f} W).")
    say(f"THE eta-J MAP at {RPM_CRUISE_LE:,.0f} rpm, station density (the 26E-LE sits at J {J_CRUISE_LE:.3f}; the "
        f"26E at J {prop26e.J_CRUISE:.3f}, {prop26e.RPM_CRUISE:,.0f} rpm):")
    print("   J   " + "".join(f"{r['J']:7.2f}" for r in ETA_MAP_LE))
    print("   eta " + "".join(f"{r['eta']:7.3f}" for r in ETA_MAP_LE))
    print("   C_T " + "".join(f"{r['CT']:7.4f}" for r in ETA_MAP_LE))
    say(f"the map peaks at J {J_ETA_PEAK:.2f} (eta {ETA_MAP_PEAK['eta']:.3f}); the 26E-LE flies {J_ETA_PEAK - J_CRUISE_LE:+.3f} "
        f"in J {'below' if J_CRUISE_LE < J_ETA_PEAK else 'above'} it, {ETA_MAP_PEAK['eta'] - ETA_PROP_CRUISE_LE:.3f} "
        f"under the peak — denser air, a lower TAS and a lower rpm move the point down the map's shoulder; whether "
        f"a different pitch of the family pays at this point is section 7's question.")
    say(f"DOES LAYER 1'S CRUISE POINT MOVE? Layer 1 holds eta_prop constant over V and sits on its 1.3 Vs floor "
        f"({pd26e.CRUISE_VS_MARGIN:.1f} x {pd.MISSION['V_s']:.2f} = {V_CRUISE_TAS:.2f} m/s). Swept on the full chain "
        f"from the floor to 1.8 Vs: minimum pack power {CRUISE_FULL_BEST['P_el_total']:.1f} W at "
        f"{V_CRUISE_FULL:.2f} m/s -> the point {'MOVES' if CRUISE_MOVES else 'does NOT move'}"
        + (f" ({V_CRUISE_FULL - V_CRUISE_TAS:+.2f} m/s, {T_ONSTATION_FULL_BEST - T_ONSTATION_FULL:+.3f} h)."
           if CRUISE_MOVES else ": the floor still governs; pd.V_CRUISE_DESIGN stands."))
    say(f"BACK-EMF CEILING at the cruise current: {CRUISE['rpm_cap']:,.0f} rpm nominal, {CRUISE_END['rpm_cap']:,.0f} at "
        f"end of mission; cruise turns {RPM_CRUISE_LE:,.0f} -> holds to the end of the pack: "
        f"{'MET' if CRUISE_END['feasible'] and CRUISE_TRIM_END['feasible'] else 'FAILED'}. "
        f"Blade Re {CRUISE['Re_lo']:.1e}-{CRUISE['Re_hi']:.1e}; {CRUISE['n_stall']} stalled annuli.")


def climb_report():
    print()
    _hr()
    print("4. CLIMB — WOT at 1.3 Vs on the frozen pair; the energy by pd.mission on this module's power")
    _hr()
    print(_pt_header())
    for h in CLIMB_ALTS_LE:
        print(_pt_line(f"climb WOT {h:,.0f} m ISA", CLIMB_PTS[h]))
    for h, p in CLIMB_HOT_HIGH.items():
        print(_pt_line(f"climb WOT {h:,.0f} m ISA{DT_HOT:+.0f} (hot-high)", p))
    for h in CLIMB_ALTS_LE:
        print(_pt_line(f"climb WOT {h:,.0f} m ISA{DT_COLD:+.0f} (arctic)", CLIMB_COLD[h]))
    for h, p in CLIMB_MTN.items():
        print(_pt_line(f"climb WOT {h:,.0f} m ISA (mountain)", p))
    print()
    print(f"  {'case':<40}{'V':>6}{'T N':>7}{'D N':>7}{'RoC':>7}{'grad':>7}{'L1 P_sh':>9}{'L1 RoC':>8}  governs")
    for lbl, p in ([(f"{h:,.0f} m ISA", CLIMB_PTS[h]) for h in CLIMB_ALTS_LE]
                   + [(f"{h:,.0f} m ISA{DT_HOT:+.0f}", p) for h, p in CLIMB_HOT_HIGH.items()]
                   + [(f"{h:,.0f} m ISA{DT_COLD:+.0f}", CLIMB_COLD[h]) for h in CLIMB_ALTS_LE]):
        P_l1 = pd26e.shaft_power_available(p["V"], p["rho"], MTOW)
        roc_l1 = (P_l1 * pd26e.ETA_PROP_CLIMB - p["D"] * p["V"]) / (MTOW * G0)
        print(f"  {lbl:<40}{p['V']:6.2f}{p['T']:7.1f}{p['D']:7.1f}{p['roc']:7.2f}{p['grad']:7.3f}{P_l1:9.0f}"
              f"{roc_l1:8.2f}  {p['limiter']}")
    say(f"the L1 column is what pd.climb_energy flies: pd26e.shaft_power_available(V, rho, m = pd.MTOW) at "
        f"pd26e.ETA_PROP_CLIMB {pd26e.ETA_PROP_CLIMB:.4f}. Climb eta_prop here, mean of the three ISA points, "
        f"{ETA_PROP_CLIMB_LE:.4f} (26E {prop26e.ETA_PROP_CLIMB_BEMT:.4f} over 500-3,700 m).")
    print()
    print(f"  THE WOT TABLE (1.3 Vs at the EW-fit mass, ISA; shaft W) handed to pd.mission:")
    print(f"  {'rho kg/m^3':>12}{'this module':>13}{'pd flies (m=LE)':>17}{'pd frozen':>11}{'26E BEMT':>10}{'d vs pd':>9}")
    for rho, P, Pr, Pf, Pb in WOT_TABLE_LE:
        print(f"  {rho:12.4f}{P:13.0f}{Pr:17.0f}{Pf:11.0f}{Pb:10.0f}{P / Pr - 1:+9.1%}")
    say(f"worst node {WOT_TABLE_LE_WORST:.1%} against what layer 1 flies (its table x motor_power_factor({MTOW:.2f} kg) = "
        f"{F_MOTOR_L1_LE:.4f}; the frozen motor is {F_MOTOR_FROZEN:.2f}); {WOT_TABLE_VS_26E_WORST:.2%} against the "
        f"26E's own BEMT table (the climb speed moved with the mass, nothing else did).")
    print()
    print(f"  {'climb case (pd.mission re-run through run_pd_with)':<58}{'E Wh':>7}{'t min':>7}{'RoC top':>9}")
    rows = [(f"layer 1 as published ({FIELD_ELEV_DESIGN:,.0f} -> {STATION_ALT:,.0f} m)", MISSION_L1),
            ("  eta swapped (brief's letter), pd's power-available", MISSION_ETA_SWAP),
            ("  eta swapped + this module's WOT table", MISSION_ETA_SWAP_BEMT),
            (f"hot-and-high {FIELD_ELEV_MAX:,.0f} -> {STATION_ALT_MTN:,.0f} m ISA{DT_HOT:+.0f}: layer 1", pd.MISSION_HOT),
            ("  this module", MISSION_HOT_BEMT),
            (f"arctic ISA{DT_COLD:+.0f}, heaters on: layer 1", pd.MISSION_COLD),
            ("  this module", MISSION_COLD_BEMT),
            (f"mountain {FIELD_ELEV_MAX:,.0f} -> {STATION_ALT_MTN:,.0f} m ISA: layer 1", pd.MISSION_MTN),
            ("  this module", MISSION_MTN_BEMT)]
    for lbl, m in rows:
        print(f"  {lbl:<58}{m['E_climb']:7.1f}{m['t_climb'] / 60:7.2f}{m['roc']:9.2f}")
    say(f"climb energy {E_CLIMB_LE_WH:.1f} Wh against pd.MISSION['E_climb'] {MISSION_L1['E_climb']:.1f} "
        f"({E_CLIMB_LE_WH / MISSION_L1['E_climb'] - 1:+.1%}); the 26E's own climb was {prop26e.E_CLIMB_BEMT_WH:.0f} Wh to "
        f"{pd26e.H_AGL_DESIGN:,.0f} m AGL. The climb is {pd26e.CLIMB_ROC_TARGET:.0f} m/s-capped in layer 1's loop where the "
        f"power allows; here the top of the design climb gives {ROC_CLIMB_TOP_LE:.2f} m/s WOT "
        f"({CLIMB_PTS[STATION_ALT]['limiter']}).")


def mission_report():
    print()
    _hr()
    print("5. ON STATION — layer 1's bookkeeping with this module's efficiencies, and the full chain")
    _hr()
    print(f"  {'construction':<78}{'h':>8}{'delta':>8}")
    rows = [(f"layer 1 as published (pd.T_ONSTATION: eta {pd26e.ETA_PROP_CRUISE:.4f}, cited chain, pd power-avail.)", T_ONSTATION_L1),
            (f"pd.mission with eta {ETA_PROP_CRUISE_LE:.4f} / {ETA_PROP_CLIMB_LE:.4f} swapped in (globals set and restored)",
             T_ONSTATION_ETA_SWAP),
            ("  + this module's WOT table in place of pd26e.shaft_power_available (climb)", T_ONSTATION_ETA_SWAP_BEMT),
            ("FULL CHAIN: that climb + this cruise P_el (BEMT prop, motor, ESC, 22P sag)", T_ONSTATION_FULL),
            (f"  full chain, trimmed (sd.CD_TRIM_CRUISE {CD_TRIM_CRUISE:.5f}, R-SD-LE-8)", T_ONSTATION_TRIM),
            ("  full chain, LOW band (section pessimistic, losses +10%)", T_ONSTATION_FULL_LO),
            ("  full chain, HIGH band (section optimistic, losses -10%)", T_ONSTATION_FULL_HI),
            (f"  full chain, EMCON-0 silent ({pd.HOTEL_SILENT_W:.1f} W)", T_ONSTATION_SILENT),
            (f"  full chain, arctic ISA{DT_COLD:+.0f}, heaters on (upper bound, env owns the cold)", T_ONSTATION_COLD),
            (f"  full chain, hot-and-high station {STATION_ALT_MTN:,.0f} m ISA{DT_HOT:+.0f}", T_ONSTATION_HOT_HIGH),
            (f"  full chain, mountain station {STATION_ALT_MTN:,.0f} m ISA", T_ONSTATION_MTN),
            (f"  full chain, the 26E's station {pd26e.H_AGL_DESIGN:,.0f} m AGL (pd.MISSION_26E_ALT {pd.MISSION_26E_ALT['t']:.2f})",
             T_ONSTATION_26E_ALT)]
    for lbl, t in rows:
        print(f"  {lbl:<78}{t:8.2f}{t - T_ONSTATION_L1:+8.2f}")
    say(f"PUBLISHED: {T_ONSTATION_FULL:.2f} h [{T_ONSTATION_FULL_LO:.2f} .. {T_ONSTATION_FULL_HI:.2f}] on the full chain "
        f"at {pd.EMCON_DESIGN}; {T_ONSTATION_TRIM:.2f} h trimmed ({DT_TRIM_H * 60:+.1f} min; layer 2 priced "
        f"{sd.DT_TRIM_H * 60:+.1f} min on layer 1's chain). Layer 1's {T_ONSTATION_L1:.2f} h "
        f"{'holds' if abs(T_ONSTATION_FULL - T_ONSTATION_L1) / T_ONSTATION_L1 <= prop26e.CONV_TOL_T_FRAC else 'does NOT hold'} "
        f"inside the parent's {prop26e.CONV_TOL_T_FRAC:.1%} convergence tolerance "
        f"({T_ONSTATION_FULL / T_ONSTATION_L1 - 1:+.2%}). The eta band is worth "
        f"{T_ONSTATION_FULL_HI - T_ONSTATION_FULL_LO:.2f} h; a measured map (26E R-PROP-1) collapses it.")
    say(f"cross-check at the 26E's station with the EW fit: layer 1's pd.MISSION_26E_ALT gives "
        f"{pd.MISSION_26E_ALT['t']:.2f} h at {pd.MISSION_26E_ALT['P']:.0f} W; the full chain {T_ONSTATION_26E_ALT:.2f} h at "
        f"{CRUISE_26E_ALT['P_el_total']:.0f} W (eta_prop {CRUISE_26E_ALT['eta_prop']:.4f} at J {CRUISE_26E_ALT['J']:.3f} — "
        f"back near the 26E's own point).")


def launch_report():
    print()
    _hr()
    print("6. LAUNCH ON THE 26E'S CATAPULT — WOT at the exit speed, EW-fit mass and drag")
    _hr()
    print(_pt_header())
    print(_pt_line(f"corner {FIELD_ELEV_MAX:,.0f} m ISA{DT_HOT:+.0f}, 1.2 Vs", LAUNCH_CORNER))
    print(_pt_line(f"design field {FIELD_ELEV_DESIGN:,.0f} m ISA, 1.2 Vs", LAUNCH_FIELD))
    print(_pt_line("sea level ISA, 1.2 Vs", LAUNCH_SL))
    print(_pt_line("static WOT, SL ISA", STATIC_SL))
    print(_pt_line(f"static WOT, corner ISA{DT_HOT:+.0f}", STATIC_CORNER))
    print(_pt_line("the 26E's launch (live, SL, its mass)", prop26e.LAUNCH_PT))
    print()
    print(f"  {'':<44}{'this module':>13}{'layer 1 (pd)':>14}{'delta':>9}")
    for lbl, a, b in (("thrust at exit, corner, N", T_LAUNCH_CORNER_N, pd.LAUNCH_CORNER["T"]),
                      ("drag at exit, corner, N", LAUNCH_CORNER["D"], D_EXIT_CORNER_L1),
                      ("climb gradient at release, corner", GRAD_LAUNCH_CORNER, pd.LAUNCH_CORNER["grad"]),
                      ("T/W at exit, corner", LAUNCH_CORNER["TW"], pd.LAUNCH_CORNER["TW"]),
                      ("thrust at exit, design field, N", LAUNCH_FIELD["T"], pd.LAUNCH_FIELD["T"]),
                      ("climb gradient, design field", GRAD_LAUNCH_FIELD, pd.LAUNCH_FIELD["grad"]),
                      ("static thrust SL, N", T_STATIC_SL_N, pd.LAUNCH_SL["T_static"])):
        print(f"  {lbl:<44}{a:13.3f}{b:14.3f}{a - b:+9.3f}")
    say(f"gate pd.CAT_CLIMB_GATE {CAT_CLIMB_GATE:.2f}: corner gradient {GRAD_LAUNCH_CORNER:.3f} nominal "
        f"({GRAD_LAUNCH_CORNER / CAT_CLIMB_GATE:.2f}x), worst over the parent's named band {GRAD_LAUNCH_CORNER_WORST:.3f} "
        f"({GRAD_LAUNCH_CORNER_WORST_CASE}; the LOW set's -2 deg pitch turns faster at the torque limit, so it is not "
        f"the low side here) -> {'MET' if LAUNCH_GATE_MET and GRAD_LAUNCH_CORNER_WORST >= CAT_CLIMB_GATE else 'FAILED'}; "
        f"limiter at the corner "
        f"'{LAUNCH_CORNER['limiter']}', bus current {LAUNCH_CORNER['I_bus']:.1f} A against the "
        f"{prop26e.ESC_I_CONT:.0f} A ESC class.")
    say(f"UPSTREAM note: pd.LAUNCH_CORNER evaluates the drag at exit on the 26E polar (turret ON) and the "
        f"shaft power on a motor scaled to {MTOW:.2f} kg: D {D_EXIT_CORNER_L1:.2f} N there, "
        f"{D_EXIT_CORNER_LE:.2f} N on the EW-fit polar ({D_EXIT_CORNER_LE - D_EXIT_CORNER_L1:+.2f} N). The BEMT thrust "
        f"at exit on the frozen pair is {T_LAUNCH_CORNER_N - pd.LAUNCH_CORNER['T']:+.1f} N against layer 1's "
        f"momentum-theory figure; both margins are conservative in layer 1.")
    say(f"BEMT at J = 0 reads high by up to {prop26e.BEMT_STATIC_OPTIMISM:.0%} against a thrust stand (the parent's "
        f"ASSUMED band); static {T_STATIC_SL_N:.0f} N here is {T_STATIC_SL_N - prop26e.T_STATIC_SL_N:+.1f} N against the "
        f"26E's (the 22P pack sags less at WOT). 26E R-PROP-1 stands.")


def pitch_report():
    print()
    _hr()
    print(f"7. IS THE 26E'S PITCH STILL RIGHT AT 1,000 m? — the family's pitches on the FROZEN motor (R-PROP-LE-1)")
    _hr()
    print(f"  {'prop':<16}{'P/D':>5}{'cr rpm':>8}{'J':>6}{'eta_cr':>8}{'eta_m':>7}{'P_el W':>8}{'h':>7}{'la T N':>8}"
          f"{'grad':>7}{'tip M':>7}  verdict")
    for r in PITCH_SCREEN:
        c, la = r["cruise"], r["launch"]
        cs = (f"{c['rpm']:8.0f}{c['J']:6.2f}{c['eta_prop']:8.3f}{c['eta_m']:7.3f}{c['P_el_total']:8.0f}{r['t']:7.2f}"
              if c is not None else f"{'--':>8}{'--':>6}{'--':>8}{'--':>7}{'--':>8}{'--':>7}")
        verdict = ("THE 26E's (common part)" if r["prop"].PD == PROP.PD else
                   ("best of the others" if r is PITCH_BEST_OTHER else ("ok" if r["ok"] else "fails a gate")))
        print(f"  {r['prop'].name:<16}{r['prop'].PD:5.2f}{cs}{la['T']:8.1f}{la['grad']:7.3f}{la['M_tip']:7.3f}  {verdict}")
    say(f"gates: cruise held below the modulation ceiling, launch gradient >= {CAT_CLIMB_GATE:.2f} at the corner; the "
        f"station time is the full chain on the design climb. Threshold for an OPTION: {OPTION_THRESHOLD_H * 60:.0f} min "
        f"(ASSUMED, a decision).")
    if PITCH_IS_26E:
        say(f"The 26E's P/D {PROP.PD:.2f} is the best of the family at the 26E-LE's point too (the next, "
            f"{PITCH_BEST_OTHER['prop'].name}, is {PITCH_GAIN_H * 60:+.1f} min): no option is opened; the prop stays a "
            f"common part.")
    else:
        say(f"{PITCH_BEST_OTHER['prop'].name} (P/D {PITCH_BEST_OTHER['prop'].PD:.2f}) buys {PITCH_GAIN_H * 60:+.1f} min of station "
            f"over the 26E's {PROP.name} -> "
            + (f"ABOVE the threshold: published as OPTION R-PROP-LE-1, NOT adopted (the prop is a common part; "
               f"adopting it is the operator's, with `mfg` and `sig` re-run)."
               if PITCH_OPTION else
               f"below the {OPTION_THRESHOLD_H * 60:.0f} min threshold: not worth a second part number; the 26E's "
               f"pitch stands."))


def signature_report():
    print()
    _hr()
    print("8. TIP SPEED, TIP MACH, BLADE-PASSING FREQUENCY — for `sig` at the new cruise rpm")
    _hr()
    say(f"cruise: {RPM_CRUISE_LE:,.0f} rpm (26E {prop26e.RPM_CRUISE:,.0f}), tip {TIP_SPEED_CRUISE_LE:.1f} m/s "
        f"(M {TIP_MACH_CRUISE_LE:.3f}; 26E {prop26e.TIP_SPEED_CRUISE:.1f}, M {prop26e.TIP_MACH_CRUISE:.3f}), BPF "
        f"{BPF_CRUISE_LE_HZ:.1f} Hz (26E {prop26e.BPF_CRUISE_HZ:.1f}), shaft {P_SHAFT_CRUISE_LE_W:.0f} W, disc loading "
        f"{DISC_LOADING_CRUISE:.1f} N/m^2.")
    say(f"climb WOT at the station: {CLIMB_PTS[STATION_ALT]['rpm']:,.0f} rpm, tip {TIP_SPEED_CLIMB_LE:.1f} m/s "
        f"(M {TIP_MACH_CLIMB_LE:.3f}), BPF {BPF_CLIMB_LE_HZ:.1f} Hz. Static WOT SL: {STATIC_SL['rpm']:,.0f} rpm, tip "
        f"{STATIC_SL['V_tip']:.1f} m/s (M {STATIC_SL['M_tip']:.3f}) — the loudest state, on the rail. Highest tip Mach "
        f"at any 26E-LE WOT point {TIP_MACH_MAX_LE:.3f} (26E {prop26e.TIP_MACH_MAX:.3f}; section model valid to "
        f"M {prop26e.M_MODEL_MAX:.1f}): the lower envelope never asks the thin-air rpm the 26E's corner did.")
    say(f"a {prop26e.BLADE_WORD[PROP.B]}-blade at M {TIP_MACH_CRUISE_LE:.2f} is in the loading-noise regime (Gutin/Deming), "
        f"as the 26E's; `sig` builds the acoustic signature at the lower station on these figures. The RF emission "
        f"of the payload is not modelled (D7).")


def thermal_report():
    print()
    _hr()
    print("9. THE COPPER AT THE LOWER CLIMB — fischer26e_install.motor_point, called at these points")
    _hr()
    print(f"  {'case':<58}{'I_q A':>7}{'rpm':>7}{'T_amb':>7}{'T_w C':>7}  verdict (limit {T_WIND_LIMIT_C:.0f} C)")
    for lbl, pt, T_w, met in WINDING:
        print(f"  {lbl:<58}{pt['I_q']:7.1f}{pt['rpm']:7.0f}{pt['T_amb']:7.1f}{T_w:7.1f}  {'MET' if met else 'EXCEEDED'}")
    say(f"the 26E's own hottest install cases, live: static '{WINDING_26E_WORST['label']}' at "
        f"{WINDING_26E_WORST['pt']['T_wind']:.1f} C (its rail dwell), climbing '{WINDING_26E_WORST_CLIMB['label']}' at "
        f"{WINDING_26E_WORST_CLIMB['pt']['T_wind']:.1f} C. The 26E-LE's ISA climb is in denser, cooler air and the "
        f"copper is cooler than the 26E's design climb; but its HOT corner is {FIELD_ELEV_MAX:,.0f} m at "
        f"ISA{DT_HOT:+.0f} = {CLIMB_HOT_HIGH[FIELD_ELEV_MAX]['T_amb']:+.0f} C ambient, where the 26E's corner was "
        f"{pd26e.CRUISE_ALT_MAX:,.0f} m at {prop26e.CORNER_HOT['T_amb']:+.1f} C: the lower station makes the hot-and-high "
        f"climb a HOTTER case. Worst 26E-LE climb '{WINDING_WORST_CLIMB[0][:40]}' at {WINDING_WORST_CLIMB[2]:.1f} C -> "
        f"{'MET' if WINDING_WORST_CLIMB[3] else 'EXCEEDED on install26e' + chr(39) + 's network'} "
        f"({WINDING_WORST_CLIMB[2] - WINDING_26E_WORST_CLIMB['pt']['T_wind']:+.1f} C against the 26E's own hot-field climb, "
        f"which install already derates: the 26E-LE's hot corner is the SAME class of case, not a new one — R-PROP-LE-5); "
        f"worst static '{WINDING_WORST[0][:40]}' {WINDING_WORST[2]:.1f} C -> "
        f"{'MET' if WINDING_WORST[3] else 'EXCEEDED, as the 26E on its own rail (a dwell, install R-INSTALL-5)'}. The "
        f"dwell, the derate and the verdict remain install's; the 26E-LE `install` re-runs them.")


def delta_report():
    print()
    _hr()
    print("10. DELTA AGAINST THE 26E — 26E live from fischer26e_prop, 26E-LE, cause")
    _hr()
    print(f"  {'quantity':<36}{'26E (frozen)':>13}{'26E-LE':>11}{'delta':>10}   cause")
    for name, a, b, cause in DELTA_ROWS:
        if name.startswith("eta") or "J" == name[-1] or "Mach" in name or "scale" in name:
            fa, fb, fd = f"{a:13.4f}", f"{b:11.4f}", f"{b - a:+10.4f}"
        elif "gradient" in name:
            fa, fb, fd = f"{a:13.3f}", f"{b:11.3f}", f"{b - a:+10.3f}"
        else:
            fa, fb, fd = f"{a:13.2f}", f"{b:11.2f}", f"{b - a:+10.2f}"
        print(f"  {name[:35]:<36}{fa}{fb}{fd}   {cause[:38]}")
    print()
    say(f"MASS: the propeller and the motor are COMMON PARTS; this module replaces no row of pd.MASS_ITEMS. The "
        f"parent's build-up against the 26E's 'motor + ESC + propeller + mount' row stands: prop "
        f"{prop26e.PROP_MASS_BUILT * 1000:.1f} g ({prop26e.PROP_MASS_DELTA * 1000:+.1f} g on pd26e.PROP_MASS), motor "
        f"{prop26e.MOTOR_MASS:.3f} kg ({prop26e.MOTOR_MASS_DELTA * 1000:+.1f} g on pd26e.MOTOR_MASS); delta against "
        f"the 26E-LE row: {0.0:+.1f} g (basis '{pd.MASS_BASIS['motor + ESC + propeller + mount']}').")


REQUIREMENTS = [
    ("R-PROP-LE-1", (f"PITCH OPTION, not adopted: {PITCH_BEST_OTHER['prop'].name} (P/D {PITCH_BEST_OTHER['prop'].PD:.2f}) on the frozen "
                     f"motor gives {PITCH_BEST_OTHER['t']:.2f} h against {T_ONSTATION_FULL:.2f} h on the common {PROP.name} "
                     f"({PITCH_GAIN_H * 60:+.1f} min, threshold {OPTION_THRESHOLD_H * 60:.0f} min); launch gradient at the "
                     f"corner {PITCH_BEST_OTHER['launch']['grad']:.3f}. Adopt only with a whirl-rig map (26E R-PROP-1 on that "
                     f"pitch) and `sig`/`mfg` re-run."
                     if PITCH_OPTION else
                     f"The 26E's {PROP.name} stays the common part: the best other pitch of the family "
                     f"({PITCH_BEST_OTHER['prop'].name}) buys {PITCH_GAIN_H * 60:+.1f} min against a {OPTION_THRESHOLD_H * 60:.0f} "
                     f"min threshold; no option is opened. Acceptance: the flight-test cruise (R-PROP-LE-3) within the "
                     f"band.")),
    ("R-PROP-LE-2", f"Climb-energy acceptance: the measured pack energy from release to {STATION_ALT:,.0f} m at "
                    f"{MTOW:.1f} kg within {prop26e.CONV_TOL_FRAC:.0%} of {E_CLIMB_LE_WH:.0f} Wh (layer 1 flies "
                    f"{MISSION_L1['E_climb']:.0f}); rate of climb at the top >= {ROC_CLIMB_TOP_LE * 0.9:.2f} m/s "
                    f"(90% of {ROC_CLIMB_TOP_LE:.2f})."),
    ("R-PROP-LE-3", f"Flight-test cruise at {V_CRUISE_TAS:.1f} m/s TAS, {STATION_ALT:,.0f} m density, {pd.EMCON_DESIGN}: pack "
                    f"power within {CRUISE_HI['P_el_total']:.0f}-{CRUISE_LO['P_el_total']:.0f} W (nominal "
                    f"{P_EL_CRUISE_LE_W:.0f}; trimmed {P_EL_CRUISE_TRIM_LE_W:.0f}); bus current {CRUISE_HI['I_bus']:.1f}-"
                    f"{CRUISE_LO['I_bus']:.1f} A at {RPM_CRUISE_LE:,.0f} +/- {0.05 * RPM_CRUISE_LE:.0f} rpm. Outside it the "
                    f"on-station time ({T_ONSTATION_FULL:.2f} h) is re-published."),
    ("R-PROP-LE-4", f"Catapult release at the corner ({FIELD_ELEV_MAX:,.0f} m, ISA{DT_HOT:+.0f}): thrust at "
                    f"{pd.LAUNCH_CORNER['V_exit']:.1f} m/s >= {T_LAUNCH_CORNER_N * (1 - prop26e.BEMT_STATIC_OPTIMISM):.0f} N on "
                    f"the stand (BEMT {T_LAUNCH_CORNER_N:.0f} N less the parent's {prop26e.BEMT_STATIC_OPTIMISM:.0%} band), "
                    f"i.e. gradient >= {(T_LAUNCH_CORNER_N * (1 - prop26e.BEMT_STATIC_OPTIMISM) - LAUNCH_CORNER['D']) / (MTOW * G0):.3f} "
                    f"against the {CAT_CLIMB_GATE:.2f} gate; the 22P pack's sag at WOT {V_BUS_NOM - LAUNCH_CORNER['V_pack']:.2f} V "
                    f"measured within 20%."),
    ("R-PROP-LE-5", f"Winding at the hot-and-high climb: `install` (26E-LE) re-runs its network at "
                    f"{CLIMB_HOT_HIGH[FIELD_ELEV_MAX]['I_q']:.1f} A / {CLIMB_HOT_HIGH[FIELD_ELEV_MAX]['rpm']:,.0f} rpm, "
                    f"{CLIMB_HOT_HIGH[FIELD_ELEV_MAX]['T_amb']:+.0f} C ambient (this call: {WINDING[2][2]:.0f} C, "
                    f"{'MET' if WINDING[2][3] else 'EXCEEDED'} against {T_WIND_LIMIT_C:.0f}; the 26E's hot-field climb "
                    f"{WINDING_26E_WORST_CLIMB['pt']['T_wind']:.0f} C carries install's derate, which applies here unchanged); "
                    f"the rail dwell at {STATIC_CORNER['I_q']:.1f} A static is its."),
]


def requirements_report():
    print()
    _hr()
    print("11. REQUIREMENTS ISSUED BY THIS MODULE (R-PROP-LE-n) — the 26E's R-PROP-1..9 stand on the common pair")
    _hr()
    for rid, text in REQUIREMENTS:
        words, line = text.split(), f"  {rid:<13}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 15 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)


def upstream_report():
    print()
    _hr()
    print("UPSTREAM FINDING — fischer26ele_pd.py (layer 1), recorded, not edited")
    _hr()
    items = [
        f"pd.climb_energy and pd.launch_case-based LAUNCH_* call pd26e.shaft_power_available(V, rho, m) with m = "
        f"pd.MTOW, so layer 1's climb and launch run on a motor at motor_power_factor({MTOW:.2f} kg) = "
        f"{F_MOTOR_L1_LE:.4f} x U11 instead of the FROZEN {F_MOTOR_FROZEN:.2f} ({F_MOTOR_L1_LE / F_MOTOR_FROZEN - 1:+.2%}): "
        f"the motor is a common part and does not shrink with the derivative's mass. Negligible here; the "
        f"frozen pair's own table is {WOT_TABLE_LE_WORST:.1%} off what layer 1 flies at the worst node.",
        f"pd.LAUNCH_CORNER['D'] = {D_EXIT_CORNER_L1:.2f} N is the drag on the 26E polar (pd26e.launch_case, turret and "
        f"Starlink ON); the EW-fit polar gives {D_EXIT_CORNER_LE:.2f} N. LAUNCH_CORNER['grad'] {pd.LAUNCH_CORNER['grad']:.3f} "
        f"is conservative; BEMT on the frozen pair gives {GRAD_LAUNCH_CORNER:.3f}.",
        f"pd.P_CRUISE_W = {pd.P_CRUISE_W:.1f} W -> {P_EL_CRUISE_LE_W:.1f} W on the full chain "
        f"({P_EL_CRUISE_LE_W - pd.P_CRUISE_W:+.1f} W): eta_prop {pd26e.ETA_PROP_CRUISE:.4f} (the 26E's cruise figure, "
        f"carried unchanged) -> {ETA_PROP_CRUISE_LE:.4f} at J {J_CRUISE_LE:.3f}; the cited motor x ESC product "
        f"{ETA_CHAIN_26E_CITED:.4f} -> {ETA_CHAIN_CRUISE_LE:.4f}. pd.T_ONSTATION {T_ONSTATION_L1:.2f} h -> "
        f"{T_ONSTATION_FULL:.2f} h ({T_ONSTATION_FULL / T_ONSTATION_L1 - 1:+.2%}); trimmed {T_ONSTATION_TRIM:.2f} h.",
        f"pd.MISSION['E_climb'] {MISSION_L1['E_climb']:.1f} Wh -> {E_CLIMB_LE_WH:.1f} Wh on the frozen pair's WOT table "
        f"({E_CLIMB_LE_WH / MISSION_L1['E_climb'] - 1:+.1%}).",
        f"BRIEF-prop names pd26e.ETA_MOTOR_CRUISE / ETA_ESC_CRUISE; the layer-0 symbols are "
        f"pd26e.ETA_M_CRUISE_CITED ({pd26e.ETA_M_CRUISE_CITED:.4f}) and pd26e.ETA_ESC_CRUISE_CITED "
        f"({pd26e.ETA_ESC_CRUISE_CITED:.4f}); fischer26e_prop exports ETA_MOTOR_CRUISE / ETA_ESC_CRUISE. Compared here "
        f"against both.",
    ]
    for f in items:
        say("* " + f)


# ═══════════════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_prop selfcheck {n}: {msg}")

    tol = 1e-9
    # 1. bindings: nothing retyped
    ok(MTOW == pd.MTOW, "MTOW is not pd.MTOW")
    ok(PROP is prop26e.PROP and MOTOR is prop26e.MOTOR, "the pair is not the parent's")
    ok(abs(R_PACK_LE - pd26e.PACK_S * pd.CELL["R_dc"] / pd.P_TOTAL) < 1e-15, "the 22P resistance is layer 1's")
    ok(R_PACK_LE < R_PACK_26E, "more strings do not lower the pack resistance")
    # 2. the derivative identity: rebuilt wrappers reproduce the parent at the parent's inputs
    for k in ("rpm", "eta_prop", "P_el", "P_el_total", "V_pack", "I_q", "T_wind", "rpm_cap", "eta_m", "eta_esc"):
        ok(abs(CRUISE_IDENTITY[k] - prop26e.CRUISE[k]) < 1e-6 * max(1.0, abs(prop26e.CRUISE[k])),
           f"cruise identity: {k} {CRUISE_IDENTITY[k]} vs {prop26e.CRUISE[k]}")
    for k in ("rpm", "T", "grad", "roc", "P_shaft", "I_q", "V_pack", "T_wind", "P_el_total"):
        ok(abs(LAUNCH_IDENTITY[k] - prop26e.LAUNCH_PT[k]) < 1e-6 * max(1.0, abs(prop26e.LAUNCH_PT[k])),
           f"launch identity: {k}")
        ok(abs(STATIC_IDENTITY[k] - prop26e.STATIC_SL[k]) < 1e-6 * max(1.0, abs(prop26e.STATIC_SL[k])),
           f"static identity: {k}")
    ok(LAUNCH_IDENTITY["limiter"] == prop26e.LAUNCH_PT["limiter"], "launch limiter identity")
    st_a = motor_state_le(2.0, 2500.0, V_BUS_NOM, r_pack=R_PACK_26E)
    st_b = prop26e.motor_state(2.0, 2500.0, V_BUS_NOM)
    ok(all(abs(st_a[k] - st_b[k]) < tol for k in ("P_el", "V_pack", "I_bus", "eta_m", "eta_esc")),
       "motor_state_le at the 26E pack is motor_state")
    ok(abs(rpm_cap_le(V_BUS_NOM, 10.0, r_pack=R_PACK_26E) - prop26e.rpm_cap(V_BUS_NOM, 10.0)) < tol, "rpm_cap identity")
    ok(abs(drag_26e(pd26e.V_CRUISE_DESIGN, pd26e.RHO_CR, pd26e.MU_CR) - prop26e.CRUISE["D"]) < tol, "drag_26e is the parent's drag")
    # 3. energy balances, sign conventions, limiting cases at every equilibrium
    for name, p in (("cruise", CRUISE), ("cruise trim", CRUISE_TRIM), ("cold", CRUISE_COLD), ("hot-high", CRUISE_HOT_HIGH),
                    ("26E alt", CRUISE_26E_ALT), ("launch corner", LAUNCH_CORNER), ("launch field", LAUNCH_FIELD),
                    ("static", STATIC_SL), *((f"climb {h}", CLIMB_PTS[h]) for h in CLIMB_ALTS_LE)):
        ok(p is not None, f"{name}: cannot hold the point")
        ok(abs(p["P_el"] - (p["P_shaft"] + p["P_cu"] + p["P_fe"] + p["P_esc"])) < 1e-6, f"energy balance at {name}")
        ok(abs(p["P_shaft"] - p["Q"] * p["rpm"] * RPM_RAD) < 1e-6, f"shaft power = Q omega at {name}")
        ok(abs(p["I_bus"] * p["V_pack"] - p["P_el"]) < 1e-6, f"bus power = I V at the sagged pack at {name}")
        ok(abs(p["P_el_total"] - p["P_el"] - p["hotel"]) < tol, f"P_el_total = P_el + hotel at {name}")
        ok(0.0 < p["eta_m"] < 1.0 and 0.0 < p["eta_esc"] < 1.0, f"motor/ESC efficiencies in (0,1) at {name}")
        ok(p["I_q"] <= MOTOR.I_MAX + 1e-6, f"torque current within the rating at {name}")
        ok(p["V_pack"] < V_BUS_NOM + tol and p["n_buhl"] == 0, f"pack sags and no brake state at {name}")
        if p["V"] > 0:
            ok(0.0 < p["eta_prop"] < 1.0, f"eta_prop in (0,1) at {name}")
            ok(abs(p["T"] * p["V"] - p["eta_prop"] * p["P_shaft"]) < 1e-6, f"eta_prop = T V / P at {name}")
    ok(abs(CRUISE["T"] - CRUISE["D"]) < 1e-3, "cruise thrust equals the EW-fit drag")
    ok(abs(CRUISE["D"] - pd.power_required_level(MTOW, V_CRUISE_TAS, RHO_ST, MU_ST)[3]) < tol, "the cruise drag is layer 1's")
    ok(abs(CRUISE_TRIM["D"] - CRUISE["D"] - 0.5 * RHO_ST * V_CRUISE_TAS ** 2 * S_REF * CD_TRIM_CRUISE) < tol,
       "trim drag added as q S dCD")
    ok(CRUISE_TRIM["P_el_total"] > CRUISE["P_el_total"] and T_ONSTATION_TRIM < T_ONSTATION_FULL, "trim drag costs power and time")
    ok(CRUISE["feasible"] and CRUISE_END["feasible"] and CRUISE_TRIM_END["feasible"], "cruise below the modulation ceiling to end of mission")
    ok(CRUISE["rpm"] < prop26e.CRUISE["rpm"] and CRUISE["T"] < prop26e.CRUISE["T"], "lower TAS in denser air: less thrust, lower rpm")
    ok(CRUISE_END["V_pack"] < CRUISE["V_pack"], "the end-of-mission pack is lower")
    ok(CRUISE["rpm_cap"] > CRUISE["rpm"], "cruise below the back-EMF ceiling")
    ok(STATIC_SL["T"] > LAUNCH_SL["T"] > LAUNCH_FIELD["T"], "static > launch SL > launch field thrust")
    ok(STATIC_SL["T"] > prop26e.STATIC_SL["T"] - tol, "the 22P pack does not reduce static thrust")
    ok(STATIC_SL["M_tip"] < prop26e.M_MODEL_MAX and TIP_MACH_MAX_LE <= prop26e.M_MODEL_MAX, "tip Mach inside the section model")
    ok(0.0 < BPF_CRUISE_LE_HZ < 500.0 and BPF_CRUISE_LE_HZ < prop26e.BPF_CRUISE_HZ, "BPF physical and below the 26E's")
    ok(abs(ETA_MAP_PEAK["eta"] - max(r["eta"] for r in ETA_MAP_LE)) < tol and ETA_MAP_PEAK["eta"] >= ETA_PROP_CRUISE_LE - 0.02,
       "the map's peak bounds the cruise eta (same rpm, one-J-step tolerance)")
    # 4. the climb table and the controlled swap
    ok(len(SHAFT_SURROGATE_LE) == len(prop26e.SHAFT_SURROGATE), "the LE table spans the parent's densities")
    for rho_i, P_i in SHAFT_SURROGATE_LE:
        ok(abs(shaft_power_available_le(0.0, rho_i) - P_i) < tol, "surrogate interpolates through its nodes")
        ok(abs(shaft_power_available_le(0.0, rho_i, MTOW) - P_i) < tol, "the mass argument is ignored (frozen motor)")
    ok(WOT_TABLE_VS_26E_WORST < 0.02, f"the frozen pair's table moved by more than 2% with the climb speed ({WOT_TABLE_VS_26E_WORST:.3%})")
    ok((pd26e.ETA_PROP_CRUISE, pd26e.ETA_PROP_CLIMB) == PD26E_ETA_AT_IMPORT
       and pd26e.shaft_power_available.__module__ == pd26e.__name__, "layer 0's globals restored after the re-runs")
    ok(abs(mission_at(pd26e.ETA_PROP_CRUISE, pd26e.ETA_PROP_CLIMB)["t"] - pd.T_ONSTATION) < 1e-12,
       "the controlled re-run reproduces pd.T_ONSTATION at layer 1's eta")
    ok(abs(onstation_le(pd.P_CRUISE_W, MISSION_L1["E_climb"]) - pd.T_ONSTATION) < 1e-12,
       "the bookkeeping reproduces pd.T_ONSTATION on layer 1's own numbers")
    ok(E_CLIMB_LE_WH > 0 and math.isfinite(E_CLIMB_LE_WH) and E_CLIMB_LE_WH < prop26e.E_CLIMB_BEMT_WH,
       "a 1,000 m climb costs less than the 26E's 3,200 m")
    ok(E_CLIMB_HOT_WH > 0 and E_CLIMB_COLD_WH > 0, "corner climbs finite")
    ok(T_ONSTATION_FULL_LO < T_ONSTATION_FULL < T_ONSTATION_FULL_HI, "the on-station band brackets the nominal")
    ok(ETA_PROP_CRUISE_LE_LO < ETA_PROP_CRUISE_LE < ETA_PROP_CRUISE_LE_HI, "the eta band brackets the nominal")
    ok(T_ONSTATION_SILENT > T_ONSTATION_FULL > T_ONSTATION_HOT_HIGH, "silent/design/hot ordering")
    ok(T_ONSTATION_26E_ALT < T_ONSTATION_FULL, "the higher station costs endurance")
    ok(abs(T_ONSTATION_FULL - T_ONSTATION_L1) / T_ONSTATION_L1 < 0.05, "full chain within 5% of layer 1 (else layer 1 re-closes)")
    # 5. the cruise equilibrium reproduces pd.P_CRUISE_W within the eta difference reported
    ratio = pd26e.ETA_PROP_CRUISE / ETA_PROP_CRUISE_LE
    ok(abs((P_EL_L1_AT_ETA_LE_W - HOTEL_W) / (pd.P_CRUISE_W - HOTEL_W) - ratio) < 1e-9, "layer 1's chain moves by the eta ratio")
    ok(abs(P_EL_CRUISE_LE_W - P_EL_L1_AT_ETA_LE_W) / P_EL_L1_AT_ETA_LE_W < 0.08,
       "full-chain cruise power within 8% of layer 1's chain at the same eta")
    ok(CRUISE_FULL_BEST["P_el_total"] <= CRUISE["P_el_total"] + tol, "the swept minimum is at or below the design point")
    ok(CRUISE_MOVES == (V_CRUISE_FULL > V_CRUISE_TAS + 0.05), "the cruise-moves verdict matches the sweep")
    # 6. launch
    ok(LAUNCH_GATE_MET == (GRAD_LAUNCH_CORNER >= CAT_CLIMB_GATE), "launch verdict matches")
    ok(abs(LAUNCH_CORNER["V"] - pd.LAUNCH_CORNER["V_exit"]) < 1e-12, "launch speed is layer 1's corner exit speed")
    ok(abs(LAUNCH_CORNER["D"] - D_EXIT_CORNER_LE) < tol and D_EXIT_CORNER_LE < D_EXIT_CORNER_L1,
       "the EW-fit drag at exit is below layer 1's turret-on figure")
    ok(GRAD_LAUNCH_CORNER_WORST <= GRAD_LAUNCH_CORNER + tol and all(math.isfinite(p_["grad"]) for _l, p_ in LAUNCH_CORNER_BAND),
       "the band's worst gradient is at or below the nominal")
    # 7. the pitch screen
    ok(len(PITCH_SCREEN) == len(PITCH_RATIOS) and any(r["prop"].PD == PROP.PD for r in PITCH_SCREEN), "the screen covers the family incl. the 26E's pitch")
    ok(all(r["t"] <= PITCH_BEST["t"] + tol for r in PITCH_SCREEN if r["ok"]), "PITCH_BEST is the best")
    ok(PITCH_OPTION == (PITCH_GAIN_H > OPTION_THRESHOLD_H), "the option verdict matches the threshold")
    r26 = next(r for r in PITCH_SCREEN if r["prop"].PD == PROP.PD)
    ok(abs(r26["t"] - T_ONSTATION_FULL) < tol and r26["ok"], "the 26E's pitch row is the published point")
    # 8. thermal call
    ok(all(math.isfinite(T_w) for _l, _p, T_w, _m in WINDING), "install's network returns finite copper temperatures")
    ok(WINDING_WORST[2] >= max(w[2] for w in WINDING) - tol, "the worst case is the max")
    # 9. delta table, requirements, D7
    ok(all(math.isfinite(a) and math.isfinite(b) for _n, a, b, _c in DELTA_ROWS), "delta table finite")
    ok(all(any(ch.isdigit() for ch in t) for _r, t in REQUIREMENTS), "every requirement carries a number")
    ok(len(ASSUMPTIONS) >= 4, "assumptions listed")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"OPTION_THRESHOLD_H {OPTION_THRESHOLD_H * 60:.0f} min of station time before a pitch of the same family is opened as an option",
     "a decision written as a decision; the prop is a common part (D5 spirit) and stays one here"),
    ("the EW-fit cruise is flown at pd.V_CRUISE_DESIGN (layer 1's 1.3 Vs floor) and layer 1's cruise speed at each corner",
     "the full-chain sweep in section 3 says whether the minimum moves; it is reported, not adopted"),
    ("the WOT table is tabulated at ISA against density and interpolated for the hot and cold days",
     "the parent's construction; temperature enters the BEMT only through Re and Mach, at the few-tenths level"),
    ("the climb eta is the mean of the WOT points at 500, 1,000 and 1,500 m",
     "the parent's rule over its own climb band, applied to this one"),
    ("the LOW/HIGH climb energies scale the climb eta by the cruise-eta band ratio",
     "the parent's band is defined on the cruise point; the climb is a small share of the pack here"),
    ("everything the parent assumes: the Clark-Y section fit, the planform, the loss constants, the 3.3 V end-of-mission cell, "
     "the 10% static optimism, the modulation limit",
     "imported, not restated; fischer26e_prop's ASSUMPTIONS list and its R-PROP-1..9 stand on the common pair"),
    ("install26e.motor_point's network (bell convection, anchored internal resistance, 0.60 wake fraction)",
     "the parent's thermal model called at these points; the 26E-LE `install` module owns the verdict"),
]


def main():
    header_report()
    parent_api_report()
    cruise_report()
    climb_report()
    mission_report()
    launch_report()
    pitch_report()
    signature_report()
    thermal_report()
    delta_report()
    requirements_report()
    upstream_report()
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
    print("NOT IN THIS MODULE")
    _hr()
    for x in ("the winding verdict, the derate and the rail dwell at the EW fit (install)",
              "the acoustic signature at the lower station on the tip speed and BPF published here (sig)",
              "the pack heater energy and the cell capacity at -40 C: the cold row above is an upper bound (env)",
              "the composed on-station time with every layer-3 build-up (mass); the launcher at the corner in detail (ops)",
              "the RF payload's radiating performance and employment (D7: the integrator's; it enters here as pd.HOTEL_W only)"):
        say("- " + x)


if __name__ == "__main__":
    main()
