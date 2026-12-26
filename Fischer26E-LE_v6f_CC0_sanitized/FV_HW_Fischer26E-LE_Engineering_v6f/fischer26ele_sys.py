#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — ELECTRICAL LOAD BY PHASE AND EMCON MODE, THE NOSE BUS, THE AIRCRAFT'S OWN
LINKS, SAFETY AND REQUIREMENTS, LAYER 3 (`sys`)
===========================================================================================

The electrical system of the 26E-LE as a system. The 26E's `sys` built the hotel item by item
and phase by phase, a loom by gauge and length, a pack as a managed system, a Starlink and a
C2 link, the roll loop against the wing modes, a functional hazard assessment and the
requirements matrix. The 26E-LE removes the cooled-MWIR turret and the Starlink terminal and
fits an RF communications payload: an SDR unit in the former turret well, two wing pylons
with three masts each and a dorsal antenna. This module redoes each of those closures for
the new aircraft, by CALLING the 26E's functions at the 26E-LE's inputs, and states what
changes.

WHAT THIS IS
------------
1. The load by item, by rail and by phase (pre-launch, launch, climb, station in each EMCON
   mode, the cold corner, descent, post-landing), built from layer 1's hotel items, its EMCON
   table and its core figure with the 26E's converter model and duty cycles. The station
   figure is compared with `pd.hotel_w(mode)`; where it differs the corrected steady figure is
   handed to layer 1 by calling `pd.mission(hotel=...)`.
2. The nose bus: the voltage band, the current and power per EMCON mode at the SDR tray and
   at each pylon connector, the converter efficiency, the fuse rating (`NOSE_BUS`).
3. The harness delta against the 26E's loom, run by run (`HARNESS_DELTA_ROWS`), against the
   0.45 kg layer 1 carries.
4. The pack as a managed system at 12S22P with a four-string forward module on its own sense
   harness: module join, balancing, state of charge, the field charger, hours and generator
   fuel for the usable energy.
5. The aircraft's OWN command link (`C2_LINK`), its Friis budget at the 50 km layer 1 states
   against the ledger margin, the radio horizon from the station, what losing the satellite
   path leaves; the aircraft's GNSS and the isolation it requires of any emitter
   (`ISOLATION_REQ_DB`, `RX_PROTECTION`). The C2 link budget is the airframe's own comms (a
   platform item); the RF payload's figures stay out of scope (D7).
6. The aeroservoelastic ceiling on the roll loop at the new plant, the top-level hazard
   assessment, and the requirements matrix with owner and status.

WHAT THIS IS NOT
----------------
Not the payload's electrical design (that is `pay`'s), not a wiring diagram, not a
certified safety assessment. The payload is a physical subsystem here: mass, electrical
power per mode, cabling, coexistence, hardware interlocks. Its radiating performance and its
employment are out of scope (design decision D7, 26ELE-SPEC.md section 3) and nothing in
this file computes them; page figures are cited by ledger key. The GNSS and command link are
the aircraft's own, and this file owns their budgets as the 26E's `sys` did.

METHOD AND SOURCES
------------------
Converter rails, duty cycles, wire gauge rules, the charger model, the loop model and the
hazard rates are `fischer26e_sys`'s, imported, not retyped. Where a 26E function binds module
constants and takes no parameter for the thing the 26E-LE changes, the smallest wrapper is
rebuilt from the same helpers and the identity at the 26E's own inputs is asserted in
selfcheck(): see PARENT-API FINDING. Friis free-space loss, thermal noise at -174 dBm/Hz,
radio horizon on a 4/3 Earth; free-space coupling with a near-field clamp for coexistence.
Everything assumed rather than derived or cited is marked ASSUMED and listed at the end.
"""
import math
import cmath
import fischer26e_pd as pd26e
import fischer26e_sd as sd26e
import fischer26e_sys as sys26e
import fischer26e_dyn as dyn26e
import fischer26ele_pd as pd
import fischer26ele_sd as sd
import fischer26ele_idn as idn   # the fleet identification set: imports layers 0-2 and parent modules only
import fischer26ele_msh as msh   # the Silvus mesh node: imports layers 0-2 and parent modules only (the idn module and env lazily, for geometry and air)


def _wrap(text, indent="  ", hang="     ", width=96):
    """Word-fill a prose line to the listing width."""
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


def _hr(ch="="):
    print(ch * 96)


def db(x):
    return 10.0 * math.log10(x)


def undb(x):
    return 10.0 ** (x / 10.0)


# ───────────────────────────────────────────────────────────── constants, imported
MTOW = pd.MTOW
assert MTOW == pd.MTOW
S_PER_H = sys26e.S_PER_H
PACK = pd.PACK
CELL = pd.CELL
N_PACK_S = pd.PACK_S
N_PACK_P = PACK["P"]
V_BUS_NOM_LE = pd26e.V_BUS_NOM
V_BUS_MAX_LE = pd26e.V_BUS_MAX
V_BUS_SOFT_CUT = sys26e.V_BUS_CUT_SOFT
E_USABLE_LE_WH = pd.E_USABLE_WH
E_NOM_LE_WH = pd.E_NOMINAL_WH
H_STATION_AGL = pd.H_AGL_STATION
MODES = tuple(pd.EMCON)                 # the five EMCON rows, layer 1's order
MODE_DESIGN = pd.EMCON_DESIGN
MODE_SILENT, MODE_MIN, MODE_NORMAL, MODE_SIX, MODE_SURGE = MODES
RAILS, RAIL_FEEDS, RAIL_IDLE_W = sys26e.rails_for(sys26e.SERVO_ARCH)

# ──────────────────────────────────────────── 1. the load, item by item and phase by phase
# Rows: key -> (name, rail, {mode: W}, source). The aircraft's own avionics are the 26E's rows
# (the 26E-LE keeps its Jetson, flight controller, pitot, servos, BMS and ESC unchanged); the
# payload rows come from layer 1 by name and function, never retyped.


def _pd_row(prefix):
    """Layer 1's hotel base row whose name starts with `prefix` (W)."""
    for name, w, _src in pd.HOTEL_BASE_ITEMS:
        if name.startswith(prefix):
            return w
    raise KeyError(prefix)


RF_SUITE_W = _pd_row("mast-gimbal RF suite")      # W, the frame's receive/relay row, kept by layer 1
DOME_STANDBY_LE_W = _pd_row("dome mast")           # W
CORRECTION_ROW_W = sum(w for n, w, _s in pd.HOTEL_BASE_ITEMS if "layer-3 correction" in n)
TELEM_DUTY = sys26e.TELEM_RATE_BPS / sys26e.RATE_C2_BPS   # PA duty at the mean telemetry rate
C2_PA_W = pd.LINK_TX_RF_W / sys26e.PA_ETA          # W of supply while the C2 PA transmits
AVIONICS_KEYS = ("jetson", "fc", "pitot", "servos", "bms", "esc")
PAYLOAD_KEYS = ("rf_rx", "dome", "core", "c2_pa", "cl_tx", "cl_servo", "cl_heat")
ID_KEYS = ("id",)                       # the fleet identification set: not avionics, not payload
MSH_KEYS = ("msh",)                     # the Silvus mesh node: not avionics, not payload


def _tx_servo(mode):
    """(cluster transmit-term W, cluster servo W) at an EMCON mode, from layer 1's table."""
    servo = pd.EMCON[mode][2]
    return pd.cluster_power(mode) - servo, servo


LOAD_LE = {k: sys26e.LOAD_BY_KEY[k] for k in AVIONICS_KEYS}
LOAD_LE["rf_rx"] = ("mast-gimbal RF suite, receive/relay (pd row)", "12V", dict(on=RF_SUITE_W),
                    "pd.HOTEL_BASE_ITEMS, ASSUMED F.7A")
LOAD_LE["dome"] = ("dorsal antenna, standby", "24V", dict(standby=DOME_STANDBY_LE_W),
                   "pd.HOTEL_BASE_ITEMS")
LOAD_LE["core"] = ("SDR core (Zynq, C2 chain, converter idle)", "PACK", dict(on=pd.P_CORE_W),
                   "pd.P_CORE_W, ASSUMED there")
LOAD_LE["c2_pa"] = ("C2 power amplifier, transmit increment", "12V", dict(tx=C2_PA_W),
                    "pd.LINK_TX_RF_W / PA efficiency")
LOAD_LE["cl_tx"] = ("cluster transmit term (F.7A, pd.EMCON)", "24V",
                    {m: _tx_servo(m)[0] for m in MODES}, "pd.cluster_power less servo")
LOAD_LE["cl_servo"] = ("gimbal steering servos (pd.EMCON)", "24V",
                       {m: _tx_servo(m)[1] for m in MODES}, "pd.P_GIMBAL_SERVO_W")
LOAD_LE["cl_heat"] = ("cluster cold heaters (F.7A)", "24V", dict(cold=pd.P_CLUSTER_HEATERS_W),
                      "pd.P_CLUSTER_HEATERS_W, CITED F.7A")
LOAD_LE["id"] = ("fleet identification set: three radios, beacon on in every mode (idn)", "12V", dict(on=idn.ID_RAIL_W, cold=idn.ID_RAIL_W + idn.ID_HEATER_COLD_W),
                 "idn.ID_RAIL_W: bottom-up from the IFF package's currents and air time; cold adds idn.ID_HEATER_COLD_W (thermostat film heaters on the two E22 units)")

LOAD_LE["msh"] = ("Silvus mesh node, transmit permitted except in EMCON-0 (msh)", "12V",
                  dict(on=msh.MSH_MODE_W[pd.EMCON_DESIGN], rx=msh.P_RX_ONLY_W),
                  "msh.P_MEAN_ACTIVE_W: the vendor's published floor and ceiling draw, mean ASSUMED; rx is the vendor floor")

T_PRELAUNCH_LE_S = 120.0      # s, SDR boot, GNSS fix, link check, interlock self-test — ASSUMED (no cool-down now)
SERVO_DEPLOY_DUTY = 0.5       # gimbal servo duty while the masts deploy (climb) or stow (descent) — ASSUMED
SERVO_TEST_DUTY = 0.3         # gimbal servo duty in the pre-launch self-test — ASSUMED
_MODE_DEPLOY = MODE_NORMAL    # the servo row used for deploy, stow and self-test

_BASE = dict(jetson=("15W", 1.0), fc=("on", 1.0), pitot=("on", sys26e.PITOT_DUTY_STD),
             servos=("station", 1.0), bms=("on", 1.0), esc=("on", 1.0), rf_rx=("on", 1.0),
             dome=("standby", 1.0), core=("on", 1.0), c2_pa=("tx", TELEM_DUTY), id=("on", 1.0), msh=("on", 1.0))


def station_assign(mode, cold=False):
    """Assignment of items to (mode, duty) for the station in an EMCON mode."""
    a = dict(_BASE, cl_tx=(mode, 1.0), cl_servo=(mode, 1.0), msh=("on" if msh.EMCON_TX[mode] else "rx", 1.0))
    if cold:
        a["pitot"] = ("on", sys26e.PITOT_DUTY_COLD)
        a["cl_heat"] = ("cold", 1.0)
        a["id"] = ("cold", 1.0)
    return a


def phase_load_le(assign, table=None, arch=sys26e.SERVO_ARCH):
    """Load of one phase over `table` (default: this file's items): per-item W, per-rail W,
    converter output and input W, and the total at the pack terminals. The 26E's
    phase_load() with the item table as a parameter (PARENT-API FINDING 1)."""
    table = LOAD_LE if table is None else table
    rails, feeds, idle = sys26e.rails_for(arch)
    per_item, per_rail = {}, {r: 0.0 for r in rails}
    for key, (mode, duty) in assign.items():
        _name, rail, modes, _src = table[key]
        w = modes[mode] * duty
        per_item[key] = w
        per_rail[rail] += w
    powered = {table[k][1] for k in assign}
    conv_out = dict(per_rail)
    rail_in = {}
    for r, parent in feeds.items():
        rail_in[r] = per_rail[r] / rails[r][1] + (idle.get(r, 0.0) if r in powered else 0.0)
        conv_out[parent] += rail_in[r]
    for r in rails:
        if r not in feeds:
            rail_in[r] = conv_out[r] / rails[r][1]
    total = sum(rail_in[r] for r in rails if r not in feeds)
    return dict(items=per_item, rails=per_rail, conv_out=conv_out, rails_in=rail_in, total=total,
                dcdc_loss=total - sum(per_rail.values()))


def _sub(assign, keys):
    return {k: v for k, v in assign.items() if k in keys}


HOTEL_MODE_W = {m: phase_load_le(station_assign(m))["total"] for m in MODES}
HOTEL_SYS_W = HOTEL_MODE_W[MODE_DESIGN]            # W at the pack, EMCON-2, ISA (the design figure)
HOTEL_SYS_COLD_W = phase_load_le(station_assign(MODE_DESIGN, cold=True))["total"]
HOTEL_PD_MODE_W = {m: pd.hotel_w(m) for m in MODES}
HOTEL_PD_COLD_W = pd.hotel_w(cold=True)
LOAD_STATION = phase_load_le(station_assign(MODE_DESIGN))
AV_PACK_W = phase_load_le(_sub(station_assign(MODE_DESIGN), AVIONICS_KEYS))["total"]
PAYLOAD_PACK_W = phase_load_le(_sub(station_assign(MODE_DESIGN), PAYLOAD_KEYS))["total"]
ID_PACK_W = phase_load_le(_sub(station_assign(MODE_DESIGN), ID_KEYS))["total"]   # the set alone at the pack (own converter loss included)
MSH_PACK_W = phase_load_le(_sub(station_assign(MODE_DESIGN), MSH_KEYS))["total"]   # the mesh node alone at the pack
HOTEL_DELTA_W = HOTEL_SYS_W - pd.HOTEL_W            # W, build-up minus layer 1's figure (design mode)
HOTEL_DELTA_FRAC = HOTEL_DELTA_W / pd.HOTEL_W
HOTEL_TOL_FRAC = sys26e.HOTEL_TOL_FRAC              # the 26E's 2% convergence rule
HOTEL_CONVERGED = abs(HOTEL_DELTA_FRAC) <= HOTEL_TOL_FRAC


def _payload_conv_loss(assign):
    """W lost in the rails that feed payload items (what a pack-side payload would not lose)."""
    rails = RAILS
    loss = 0.0
    for key in PAYLOAD_KEYS:
        if key in assign:
            _n, rail, modes, _s = LOAD_LE[key]
            mode, duty = assign[key]
            w = modes[mode] * duty
            loss += w * (1.0 / rails[rail][1] - 1.0)
    return loss


HOTEL_PAYLOAD_CONV_LOSS_W = _payload_conv_loss(station_assign(MODE_DESIGN))
HOTEL_SYS_LOWER_W = HOTEL_SYS_W - HOTEL_PAYLOAD_CONV_LOSS_W      # payload supplied pack-side: lower bound
# the sensitivity layer 1 does not state: the RF-suite row is 30 W in pd (the frame's) and 14 W in the
# 26E's own `sys` build-up of the same item (two pods x (receive + steering))
RF_SUITE_26E_SYS_W = sys26e.LOAD_BY_KEY["mast_rx"][2]["on"]
LOAD_ALT = dict(LOAD_LE)
LOAD_ALT["rf_rx"] = (LOAD_LE["rf_rx"][0], "12V", dict(on=RF_SUITE_26E_SYS_W), "sys26e mast_rx row")
HOTEL_SYS_RF26E_W = phase_load_le(station_assign(MODE_DESIGN), LOAD_ALT)["total"]

# The waterfall from layer 1's figure to this one (every step is a computed difference)
_AV_PD_ROWS = ("Jetson", "flight controller", "servo quiescent")
AV_PD_W = sum(w for n, w, _s in pd.HOTEL_BASE_ITEMS if n.startswith(_AV_PD_ROWS))
AV_RAIL_W = sum(LOAD_STATION["items"][k] for k in AVIONICS_KEYS)
PAYLOAD_RAIL_W = sum(LOAD_STATION["items"].get(k, 0.0) for k in PAYLOAD_KEYS)
C2_PA_STATION_W = LOAD_STATION["items"]["c2_pa"]
ID_RAIL_STATION_W = LOAD_STATION["items"]["id"]    # W at the 12 V rail
MSH_RAIL_STATION_W = LOAD_STATION["items"]["msh"]  # W at the 12 V rail
PD_PAYLOAD_RAIL_W = (RF_SUITE_W + DOME_STANDBY_LE_W + pd.P_CORE_W + pd.cluster_power(MODE_DESIGN))
WATERFALL = [
    ("layer 1 pd.HOTEL_W (EMCON-2)", pd.HOTEL_W),
    ("less the 26E 'layer-3 correction' row (its conversion loss is built up here)", -CORRECTION_ROW_W),
    ("avionics at the rail: 26E items (Jetson + carrier, FC/GNSS/air data, pitot at duty, "
     "servos, BMS, ESC) against layer 1's three rows", AV_RAIL_W - AV_PD_W),
    ("C2 PA transmit at the telemetry duty (not in a layer-1 row)", C2_PA_STATION_W),
    ("fleet identification set at the rail: beacon on, three radios (idn; in no layer-1 row)", ID_RAIL_STATION_W),
    ("Silvus mesh node at the rail: transmit permitted, mean draw (msh; in no layer-1 row)", MSH_RAIL_STATION_W),
    ("conversion loss, avionics rails (12 V, 5 V, 24 V to the servo regulators)", None),
    ("conversion loss, payload rails (12 V receive, 24 V dome and cluster)", HOTEL_PAYLOAD_CONV_LOSS_W),
]
_CONV_AV_W = HOTEL_SYS_W - (pd.HOTEL_W - CORRECTION_ROW_W + (AV_RAIL_W - AV_PD_W) + C2_PA_STATION_W + ID_RAIL_STATION_W + MSH_RAIL_STATION_W
                            + HOTEL_PAYLOAD_CONV_LOSS_W)
WATERFALL[6] = (WATERFALL[6][0], _CONV_AV_W)
WATERFALL.append(("THIS BUILD-UP at the pack, EMCON-2", HOTEL_SYS_W))

# ── what the corrected figure does to layer 1's mission: handed back by calling pd.mission
MISSION_SYS = pd.mission(hotel=HOTEL_SYS_W)
MISSION_SYS_MODE = {m: pd.mission(hotel=HOTEL_MODE_W[m]) for m in MODES}
MISSION_SYS_COLD = pd.mission(dT=pd.DT_COLD, hotel=HOTEL_SYS_COLD_W)
MISSION_SYS_LOWER = pd.mission(hotel=HOTEL_SYS_LOWER_W)
MISSION_SYS_RF26E = pd.mission(hotel=HOTEL_SYS_RF26E_W)
T_ONSTATION_SYS_H = MISSION_SYS["t"]                 # h, EMCON-2 continuous at the corrected hotel
T_ONSTATION_DELTA_H = T_ONSTATION_SYS_H - pd.T_ONSTATION
T_ONSTATION_DELTA_MIN = T_ONSTATION_DELTA_H * 60.0
P_CRUISE_SYS_W = MISSION_SYS["P"]
T_CLIMB_SYS_S = MISSION_SYS["t_climb"]

T_LAUNCH_LE_S = sys26e.T_LAUNCH_S
T_POSTLAND_LE_S = sys26e.T_POSTLAND_S
T_DESCENT_LE_S = H_STATION_AGL / pd26e.DESCENT_RATE
T_STATION_SYS_S = T_ONSTATION_SYS_H * S_PER_H


def phases_le(t_station_s):
    """The sortie as (name, duration s, assignment) for the 26E-LE, station at EMCON-2."""
    pre = dict(_BASE, pitot=("on", sys26e.PITOT_DUTY_COLD), servos=("quiescent", 1.0),
               c2_pa=("tx", sys26e.PHASES[0][2]["c2"][1]),
               cl_servo=(_MODE_DEPLOY, SERVO_TEST_DUTY), cl_tx=(MODE_SILENT, 1.0))
    launch = dict(_BASE, servos=("active", 1.0), c2_pa=("tx", sys26e.PHASES[1][2]["c2"][1]),
                  cl_tx=(MODE_SILENT, 1.0), cl_servo=(MODE_SILENT, 1.0))
    climb = dict(_BASE, servos=("active", 0.5), c2_pa=("tx", sys26e.PHASES[2][2]["c2"][1]),
                 cl_tx=(MODE_SILENT, 1.0), cl_servo=(_MODE_DEPLOY, SERVO_DEPLOY_DUTY))
    descent = dict(_BASE, jetson=("10W", 1.0), servos=("active", 0.3),
                   c2_pa=("tx", sys26e.PHASES[8][2]["c2"][1]),
                   cl_tx=(MODE_SILENT, 1.0), cl_servo=(_MODE_DEPLOY, SERVO_DEPLOY_DUTY))
    post = dict(_BASE, servos=("quiescent", 1.0), pitot=("on", 0.0), jetson=("25W", 1.0),
                c2_pa=("tx", sys26e.PHASES[9][2]["c2"][1]), rf_rx=("on", 0.0),
                cl_tx=(MODE_SILENT, 1.0), cl_servo=(MODE_SILENT, 1.0))
    rows = [("pre-launch, self-test on internal power", T_PRELAUNCH_LE_S, pre),
            ("launch", T_LAUNCH_LE_S, launch),
            ("climb, masts deploying", T_CLIMB_SYS_S, climb)]
    for m in MODES:
        rows.append((f"station, {m}", t_station_s, station_assign(m)))
    rows.append(("station, cold corner, EMCON-2", t_station_s, station_assign(MODE_DESIGN, cold=True)))
    rows.append(("descent, masts stowing", T_DESCENT_LE_S, descent))
    rows.append(("post-landing", T_POSTLAND_LE_S, post))
    return rows


PHASES_LE = phases_le(T_STATION_SYS_S)
PHASE_LOADS_LE = {n: phase_load_le(a) for n, _t, a in PHASES_LE}
PHASE_T_LE = {n: t for n, t, _a in PHASES_LE}
SORTIE_PHASES = ("pre-launch, self-test on internal power", "launch", "climb, masts deploying",
                 f"station, {MODE_DESIGN}", "descent, masts stowing", "post-landing")
E_HOTEL_SORTIE_LE_WH = sum(PHASE_LOADS_LE[n]["total"] * PHASE_T_LE[n] / S_PER_H for n in SORTIE_PHASES)
E_HOTEL_FLIGHT_LE_WH = sum(PHASE_LOADS_LE[n]["total"] * PHASE_T_LE[n] / S_PER_H for n in SORTIE_PHASES[2:5])
E_PRELAUNCH_LE_WH = PHASE_LOADS_LE[SORTIE_PHASES[0]]["total"] * T_PRELAUNCH_LE_S / S_PER_H
E_HOTEL_PD_FLIGHT_WH = pd.HOTEL_W * (T_CLIMB_SYS_S + T_STATION_SYS_S + T_DESCENT_LE_S) / S_PER_H
T_SORTIE_LE_H = sum(PHASE_T_LE[n] for n in SORTIE_PHASES) / S_PER_H
HOTEL_PEAK_LE_W = max(v["total"] for v in PHASE_LOADS_LE.values())
HOTEL_SURGE_SYS_W = HOTEL_MODE_W[MODE_SURGE]


def _mlabel(m):
    """Short label of an item mode: the EMCON number for EMCON rows, else the mode name."""
    return MODE_SHORT[m] if m in MODE_SHORT else m


MODE_SHORT = dict(zip(MODES, ("E0", "E1", "E2", "E2A", "E3")))


def load_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `sys`: LOAD BY PHASE, NOSE BUS, OWN LINKS, SAFETY, REQUIREMENTS")
    _hr()
    print()
    print("1. ELECTRICAL LOAD BY ITEM AND PHASE (W at the rail; the pack sees rail / converter efficiency)")
    print(f"  {'item':46s}{'rail':>6s}  modes (W)")
    for key in AVIONICS_KEYS + PAYLOAD_KEYS + ID_KEYS + MSH_KEYS:
        name, rail, modes, src = LOAD_LE[key]
        ms = ", ".join(f"{_mlabel(m)} {w:.1f}" for m, w in modes.items())
        print(f"  {name:46s}{rail:>6s}  {ms}   [{src}]")
    print(_wrap("EMCON modes are labelled E0, E1, E2, E2A (all six), E3. The aircraft's own "
                "avionics rows are the 26E's `sys` rows unchanged; the payload rows are layer 1's, by name."))
    print()
    print(f"  {'phase':44s}{'s':>6s}{'24V':>6s}{'12V':>6s}{'8V':>5s}{'5V':>5s}{'raw':>6s}{'loss':>6s}{'PACK W':>8s}{'Wh':>7s}")
    for name, t, _a in PHASES_LE:
        L = PHASE_LOADS_LE[name]
        r = L["rails"]
        print(f"  {name:44s}{t:6.0f}{r['24V']:6.1f}{r['12V']:6.1f}{r['8V']:5.1f}{r['5V']:5.1f}{r['PACK']:6.1f}"
              f"{L['dcdc_loss']:6.1f}{L['total']:8.1f}{L['total'] * t / S_PER_H:7.1f}")
    print(_wrap(f"sortie hotel energy (all six phases, station at EMCON-2): {E_HOTEL_SORTIE_LE_WH:.0f} Wh over "
                f"{T_SORTIE_LE_H:.2f} h gate to gate; the flight part (climb, station, descent) is "
                f"{E_HOTEL_FLIGHT_LE_WH:.0f} Wh against the {E_HOTEL_PD_FLIGHT_WH:.0f} Wh layer 1 charges at "
                f"pd.HOTEL_W; the pre-launch self-test on internal power is {E_PRELAUNCH_LE_WH:.1f} Wh."))
    print()
    print("  STATION HOTEL PER EMCON MODE AT THE PACK (W): this build-up against pd.hotel_w(mode)")
    print(f"  {'mode':20s}{'pd W':>9s}{'sys W':>9s}{'delta W':>9s}{'delta %':>9s}{'t_st h':>8s}{'pd t_st h':>10s}")
    for m in MODES:
        hp, hs = HOTEL_PD_MODE_W[m], HOTEL_MODE_W[m]
        print(f"  {m:20s}{hp:9.1f}{hs:9.1f}{hs - hp:+9.1f}{(hs / hp - 1) * 100:+8.1f}%"
              f"{MISSION_SYS_MODE[m]['t']:8.2f}{pd.mission(hotel=hp)['t']:10.2f}")
    print(f"  {'cold corner, EMCON-2':20s}{HOTEL_PD_COLD_W:9.1f}{HOTEL_SYS_COLD_W:9.1f}{HOTEL_SYS_COLD_W - HOTEL_PD_COLD_W:+9.1f}"
          f"{(HOTEL_SYS_COLD_W / HOTEL_PD_COLD_W - 1) * 100:+8.1f}%{MISSION_SYS_COLD['t']:8.2f}"
          f"{pd.MISSION_COLD['t']:10.2f}")
    print()
    print("  WATERFALL, layer 1 EMCON-2 hotel to this build-up (W at the pack)")
    run = 0.0
    for lbl, w in WATERFALL[:-1]:
        run += w
        print(_wrap(f"{lbl}: {w:+.2f} W  (running {run:.2f} W)", indent="    ", hang="       "))
    print(f"    {WATERFALL[-1][0]}: {WATERFALL[-1][1]:.2f} W   (closes to {run:.2f} W)")
    print()
    verdict = "CONVERGED" if HOTEL_CONVERGED else "DOES NOT CONVERGE"
    print(_wrap(f"UPSTREAM FINDING 1 (pd.HOTEL_W, pd.hotel_w): the item build-up gives {HOTEL_SYS_W:.1f} W at EMCON-2 "
                f"against layer 1's {pd.HOTEL_W:.1f} W ({HOTEL_DELTA_W:+.1f} W, {HOTEL_DELTA_FRAC:+.1%}) — {verdict} "
                f"at the 26E's {HOTEL_TOL_FRAC:.0%} rule. Layer 1 holds the payload at the pack with no "
                f"conversion; the 24 V and 12 V rails that feed the cluster, the dome and the receive "
                f"suite cost {HOTEL_PAYLOAD_CONV_LOSS_W:.1f} W, and the single {CORRECTION_ROW_W:.2f} W correction row "
                f"layer 1 carries was fitted to the conversion of a {pd.HOTEL_BASE_W - CORRECTION_ROW_W:.0f} W "
                f"avionics-and-suite load, not to a cluster drawing {pd.cluster_power(MODE_DESIGN):.0f} W. With the "
                f"payload supplied pack-side (a lower bound, no payload converters) the figure is "
                f"{HOTEL_SYS_LOWER_W:.1f} W ({HOTEL_SYS_LOWER_W - pd.HOTEL_W:+.1f} W): the avionics detail alone "
                f"({AV_RAIL_W - AV_PD_W:+.1f} W) puts layer 1 below it. The sign rests on one row: with the RF-suite "
                f"row at the {RF_SUITE_26E_SYS_W:.0f} W the 26E's own build-up gives the same item, the figure is "
                f"{HOTEL_SYS_RF26E_W:.1f} W ({HOTEL_SYS_RF26E_W - pd.HOTEL_W:+.1f} W; UPSTREAM FINDING 5)."))
    print(_wrap(f"HANDED TO LAYER 1 by calling pd.mission(hotel={HOTEL_SYS_W:.2f}): cruise power "
                f"{P_CRUISE_SYS_W:.0f} W (pd {pd.P_CRUISE_W:.0f} W), on station {T_ONSTATION_SYS_H:.2f} h "
                f"({T_ONSTATION_DELTA_MIN:+.1f} min against pd.T_ONSTATION {pd.T_ONSTATION:.2f} h); at the "
                f"lower bound {MISSION_SYS_LOWER['t']:.2f} h. Layer 1's published endurance and the fleet "
                f"rotation built on it are optimistic by that amount until `mass` and `ops` take it."))
    print()
    print(_wrap(f"Bus current at the design hotel: {HOTEL_SYS_W / V_BUS_NOM_LE:.2f} A at {V_BUS_NOM_LE:.1f} V "
                f"nominal; at EMCON-3 {HOTEL_SURGE_SYS_W / V_BUS_SOFT_CUT:.2f} A at the {V_BUS_SOFT_CUT:.0f} V soft "
                f"cut (peak phase {HOTEL_PEAK_LE_W:.1f} W)."))


# ───────────────────────────────────────────────────────────── 2. the nose bus, NOSE_BUS
# The SDR tray hangs on the raw 12S bus and carries the converters that make the payload's 24 V
# and 12 V (layer 1: "12S -> 28/12/5 V" in the core's conditioning row). The pylons and the
# dorsal antenna take 24 V for transmit and steering and 12 V for the receive suite. The
# current is per connector, per EMCON mode; the fuse is the smallest standard rating that
# carries 1.25 x the burst peak.
STD_FUSES_A = (1.0, 2.0, 3.0, 5.0, 7.5, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0)
FUSE_SIZING = 1.25            # fuse rating >= this x the burst peak current — ASSUMED design rule
N_PYLONS = pd26e.MAST_GIMBAL_N
N_MAST_PYLON = sd.N_MASTS_PER_GIMBAL
CONNECTORS = ("tray", "pylon_L", "pylon_R", "dom")


def p_mast_mode(mode):
    """Electrical W of one transmitting mast in an EMCON mode, from layer 1's decomposition."""
    n, duty, servo, _ = pd.EMCON[mode]
    return (pd.cluster_power(mode) - servo) / (n * duty) if n > 0 else 0.0


def split_masts(n_tx):
    """(left pylon, right pylon, dorsal antenna) transmitting masts for n_tx in total."""
    dom = 1 if n_tx > N_PYLONS * N_MAST_PYLON else 0
    rest = n_tx - dom
    if rest == 1:
        return 1, 0, dom
    return rest - rest // 2, rest // 2, dom


def connector_loads(mode):
    """Per connector at an EMCON mode: (mean W, burst-peak W) on the 24 V rail for the pylons and
    the dorsal antenna, the pack-side tray draw, and the 12 V receive share per pylon."""
    n, duty, servo, _ = pd.EMCON[mode]
    pm = p_mast_mode(mode)
    nl, nr, nd = split_masts(n)
    active = round(servo / pd.P_GIMBAL_SERVO_W)
    sv = [pd.P_GIMBAL_SERVO_W if i < active else 0.0 for i in range(N_PYLONS)]
    out = {}
    for tag, nm, s in (("pylon_L", nl, sv[0]), ("pylon_R", nr, sv[1])):
        out[tag] = (duty * nm * pm + s, nm * pm + s)
    out["dom"] = (DOME_STANDBY_LE_W + duty * nd * pm, DOME_STANDBY_LE_W + nd * pm)
    return out


def tray_loads(mode):
    """(mean, peak) W at the SDR tray's raw feed: the core, the 12 V suite and C2 PA through the
    12 V rail, the 24 V connectors through the 24 V rail."""
    cl = connector_loads(mode)
    e12, e24 = RAILS["12V"][1], RAILS["24V"][1]
    mean = (pd.P_CORE_W + (RF_SUITE_W + C2_PA_STATION_W) / e12
            + sum(v[0] for v in cl.values()) / e24)
    peak = (pd.P_CORE_W + (RF_SUITE_W + C2_PA_W) / e12 + sum(v[1] for v in cl.values()) / e24)
    return mean, peak


TRAY_PEAK_SURGE_W = tray_loads(MODE_SURGE)[1]
I_BUS_PEAK_A = (P_CRUISE_SYS_W + TRAY_PEAK_SURGE_W - tray_loads(MODE_DESIGN)[0]) / V_BUS_SOFT_CUT
V_BUS_LOW_LOADED_V = V_BUS_SOFT_CUT - I_BUS_PEAK_A * PACK["R_pack"]   # V at the tray: cut, minus sag at cruise + surge


def _fuse_for(i_peak):
    need = FUSE_SIZING * i_peak
    for f in STD_FUSES_A:
        if f >= need:
            return f
    return STD_FUSES_A[-1]


def nose_bus():
    """The exported nose-bus table. rows[connector][mode] = dict(V, P_mean_w, P_peak_w, I_mean_a,
    I_peak_a, fuse_a); the tray's current is at the nominal bus (mean) and at the loaded low bus
    (peak); the pylons' 24 V and 12 V feeds are at their rail voltage."""
    rows = {c: {} for c in CONNECTORS + ("pylon_rx_12V",)}
    e12, e24 = RAILS["12V"][1], RAILS["24V"][1]
    v24, v12 = RAILS["24V"][0], RAILS["12V"][0]
    for m in MODES:
        pm_, pk_ = tray_loads(m)
        rows["tray"][m] = dict(V=V_BUS_NOM_LE, P_mean_w=pm_, P_peak_w=pk_, I_mean_a=pm_ / V_BUS_NOM_LE,
                               I_peak_a=pk_ / V_BUS_LOW_LOADED_V, fuse_a=_fuse_for(pk_ / V_BUS_LOW_LOADED_V))
        cl = connector_loads(m)
        for c in ("pylon_L", "pylon_R", "dom"):
            mean, peak = cl[c]
            rows[c][m] = dict(V=v24, P_mean_w=mean, P_peak_w=peak, I_mean_a=mean / v24, I_peak_a=peak / v24,
                              fuse_a=_fuse_for(peak / v24))
        rx = RF_SUITE_W / N_PYLONS
        rows["pylon_rx_12V"][m] = dict(V=v12, P_mean_w=rx, P_peak_w=rx, I_mean_a=rx / v12, I_peak_a=rx / v12,
                                       fuse_a=_fuse_for(rx / v12))
    fuse = {c: max(rows[c][m]["fuse_a"] for m in MODES) for c in rows}
    step_w = tray_loads(MODE_SURGE)[1] - tray_loads(MODE_SILENT)[0]
    return {"modes": MODES, "rows": rows, "fuse_a": fuse,
            "v_bus": {"nominal": V_BUS_NOM_LE, "max": V_BUS_MAX_LE, "soft_cut": V_BUS_SOFT_CUT,
                      "low_loaded": V_BUS_LOW_LOADED_V},
            "eta": {"24V": e24, "12V": e12},
            "step_a": step_w / V_BUS_LOW_LOADED_V,
            "step_sag_v": step_w / V_BUS_LOW_LOADED_V * PACK["R_pack"],
            "pack_r_ohm": PACK["R_pack"]}


NOSE_BUS = nose_bus()
NOSE_TRAY_FUSE_A = NOSE_BUS["fuse_a"]["tray"]
NOSE_STEP_A = NOSE_BUS["step_a"]
NOSE_STEP_SAG_V = NOSE_BUS["step_sag_v"]


def nose_bus_report():
    print()
    _hr()
    print("2. THE NOSE BUS — voltages, current, power per EMCON mode at the SDR tray and each pylon")
    _hr()
    b = NOSE_BUS["v_bus"]
    print(_wrap(f"raw bus {b['nominal']:.1f} V nominal, {b['max']:.1f} V full, {b['soft_cut']:.0f} V at the soft cut "
                f"(pd26e), {b['low_loaded']:.2f} V at the tray at the cut with cruise plus an EMCON-3 burst on the "
                f"pack ({I_BUS_PEAK_A:.1f} A through the {PACK['R_pack'] * 1000:.2f} mOhm of the 12S22P pack). "
                f"Converters: 24 V at eta {NOSE_BUS['eta']['24V']:.2f}, 12 V at eta {NOSE_BUS['eta']['12V']:.2f} "
                f"(the 26E's rails, ASSUMED class figures); the SDR core sits on the raw bus."))
    print(f"  {'connector':14s}{'mode':18s}{'V':>6s}{'P mean W':>10s}{'P peak W':>10s}{'I mean A':>10s}{'I peak A':>10s}{'fuse A':>8s}")
    for c in CONNECTORS + ("pylon_rx_12V",):
        for m in MODES:
            r = NOSE_BUS["rows"][c][m]
            if c == "pylon_R" and r["P_peak_w"] == NOSE_BUS["rows"]["pylon_L"][m]["P_peak_w"]:
                continue
            print(f"  {c:14s}{m:18s}{r['V']:6.1f}{r['P_mean_w']:10.1f}{r['P_peak_w']:10.1f}"
                  f"{r['I_mean_a']:10.2f}{r['I_peak_a']:10.2f}{r['fuse_a']:8.1f}")
    print(f"  fuse ratings (smallest standard rating >= {FUSE_SIZING:.2f} x the burst peak, worst mode): "
          + ", ".join(f"{c} {f:.1f} A" for c, f in NOSE_BUS["fuse_a"].items()))
    print(_wrap(f"Mode change: EMCON-0 to EMCON-3 burst is a {NOSE_STEP_A:.1f} A step on the raw bus at the tray; the "
                f"pack's resistance turns it into {NOSE_STEP_SAG_V * 1000:.0f} mV of sag. The converters shall "
                f"soft-start so no step exceeds pay's inrush limit (R-sys-LE-2); the pylon feeds are burst-limited "
                f"by the masts' duty, not by the converter."))
    print(_wrap(f"The right pylon is listed only where it differs from the left (EMCON-1 powers one gimbal: the left "
                f"carries it, the right one draws {NOSE_BUS['rows']['pylon_R'][MODE_MIN]['P_peak_w']:.1f} W)."))
    print(_wrap(f"Mean attribution at EMCON-2 (W at the pack): avionics {AV_PACK_W:.1f} + identification set {ID_PACK_W:.2f} + mesh node {MSH_PACK_W:.2f} + tray "
                f"{tray_loads(MODE_DESIGN)[0]:.1f} = {AV_PACK_W + ID_PACK_W + MSH_PACK_W + tray_loads(MODE_DESIGN)[0]:.1f}, the station hotel "
                f"{HOTEL_SYS_W:.1f}; the tray's draw is the nose bus, and it holds {tray_loads(MODE_DESIGN)[0] / HOTEL_SYS_W:.0%} "
                f"of the aircraft's electrical load."))


# ───────────────────────────────────────────────────────── 3. the harness delta, by gauge
# The 26E's loom (sys26e.HARNESS) minus the runs the swap removes plus the runs it adds, by the
# 26E's own rules (gauge by drop and density, Manhattan route, service loops, connectors).
# Layer 1 carries 0.45 kg for the additions alone.
COAX_PAYLOAD_KG_M = 0.045     # kg/m, LMR-200-class payload coax — the 45 g/m in pd.M_HARNESS_DELTA's note
N_CAN_WIRES = 2               # CAN-FD pair to each pylon and the dorsal antenna
N_INTERLOCK_WIRES = 3         # TX inhibit, EMCON-0 hard line, stow sense — pay's INTERLOCKS list
N_NTC_NOSE = 2                # thermistors on the forward module
N_SHOE_WIRES = 3              # weight-on-shoe sense and its return, TX inhibit
N_ETH_SERIAL_WIRES = 12       # Jetson to SDR core: Ethernet 8 + serial 4
N_FC_SDR_WIRES = 6            # flight controller to SDR core: EMCON state, inhibit, time
STATIONS_LE = {k: v for k, v in sys26e.STATIONS.items() if k not in ("starlink", "gimbal")}
_SHOE = [r for r in pd.MASS_ITEMS if r[0].startswith("catapult shoe")][0]
STATIONS_LE["tray"] = (pd.X_SDR_CORE, 0.0, pd.Z_SDR_CORE)
STATIONS_LE["fwd_mod"] = (pd.X_NOSE_MODULE, 0.0, pd.Z_NOSE_MODULE)
STATIONS_LE["c2_ant"] = (pd.X_WELL_CLOSURE, 0.0, pd.Z_WELL_CLOSURE)     # belly element in the closure panel
STATIONS_LE["shoe"] = (_SHOE[2], 0.0, _SHOE[3])


def run_length_le(a, b, st, scale=1.0):
    xa, ya, za = st[a]
    xb, yb, zb = st[b]
    return scale * (sys26e.ROUTE_FACTOR * (abs(xb - xa) + abs(yb - ya) + abs(zb - za))
                    + 2 * sys26e.SERVICE_LOOP_M)


def size_run_le(name, a, b, kind, I, V, n_pwr, n_sig, n_coax, st, coax_kg_m=sys26e.COAX_KG_M, scale=1.0):
    """The 26E's size_run() with the station table and the coax class as parameters
    (PARENT-API FINDING 2: size_run and run_length bind sys26e.STATIONS and COAX_KG_M)."""
    L = run_length_le(a, b, st, scale)
    awg, drop, J = sys26e.choose_gauge(I, V, L, kind)
    m_cu = 0.0
    if n_pwr:
        m_cu += n_pwr * sys26e.awg_area_mm2(awg) * 1e-6 * L * sys26e.DENS_CU
    m_cu += n_sig * sys26e.awg_area_mm2(sys26e.AWG_SIGNAL) * 1e-6 * L * sys26e.DENS_CU
    m_wire = m_cu * sys26e.INSUL_MASS_FACTOR + n_coax * coax_kg_m * L
    pins = n_pwr + n_sig + n_coax
    m_conn = 2 * sys26e.CONN_SHELL_KG + 2 * pins * sys26e.CONN_PIN_KG
    return dict(name=name, L=L, awg=awg if n_pwr else None, drop=drop, J=J, I=I,
                m=m_wire * (1 + sys26e.SLEEVE_FACTOR) + m_conn,
                x=0.5 * (st[a][0] + st[b][0]), kind=kind, n_pwr=n_pwr, n_sig=n_sig, n_coax=n_coax)


def _i_at(c, mode=MODE_SURGE, key="I_peak_a"):
    return NOSE_BUS["rows"][c][mode][key]


V24, V12 = RAILS["24V"][0], RAILS["12V"][0]
I_NOSE_SHARE_A = sys26e.I_CLIMB_A * pd.NOSE_MODULE["P"] / N_PACK_P     # A, the forward module's share of the climb current
HARNESS_ADDED_RUNS = [
    ("pack -> SDR tray raw feed (fused)", "pack", "tray", "power", _i_at("tray"), V_BUS_SOFT_CUT, 2, 0, 0, sys26e.COAX_KG_M),
    ("tray -> pylon L 24 V feed + CAN + interlocks", "tray", "mast_L", "power", _i_at("pylon_L"), V24, 2,
     N_CAN_WIRES + N_INTERLOCK_WIRES, 0, sys26e.COAX_KG_M),
    ("tray -> pylon R 24 V feed + CAN + interlocks", "tray", "mast_R", "power", _i_at("pylon_R"), V24, 2,
     N_CAN_WIRES + N_INTERLOCK_WIRES, 0, sys26e.COAX_KG_M),
    ("tray -> pylon L 12 V receive feed", "tray", "mast_L", "power", _i_at("pylon_rx_12V"), V12, 2, 0, 0, sys26e.COAX_KG_M),
    ("tray -> pylon R 12 V receive feed", "tray", "mast_R", "power", _i_at("pylon_rx_12V"), V12, 2, 0, 0, sys26e.COAX_KG_M),
    ("tray -> pylon L coax, one per mast", "tray", "mast_L", "coax", 0.0, 0.0, 0, 0, N_MAST_PYLON, COAX_PAYLOAD_KG_M),
    ("tray -> pylon R coax, one per mast", "tray", "mast_R", "coax", 0.0, 0.0, 0, 0, N_MAST_PYLON, COAX_PAYLOAD_KG_M),
    ("tray -> dorsal antenna 24 V + CAN + interlocks", "tray", "dome", "power", _i_at("dom"), V24, 2,
     N_CAN_WIRES + N_INTERLOCK_WIRES, 0, sys26e.COAX_KG_M),
    ("tray -> dorsal antenna coax", "tray", "dome", "coax", 0.0, 0.0, 0, 0, 1, COAX_PAYLOAD_KG_M),
    ("forward module -> pack power link (its share of climb)", "fwd_mod", "pack", "power", I_NOSE_SHARE_A,
     V_BUS_SOFT_CUT, 2, 0, 0, sys26e.COAX_KG_M),
    ("forward module BMS sense (12S taps, NTC, CAN), separate", "fwd_mod", "pack", "signal", 0.0, 0.0, 0,
     N_PACK_S + 1 + N_NTC_NOSE + N_CAN_WIRES, 0, sys26e.COAX_KG_M),
    ("Jetson <-> SDR core Ethernet + serial", "jetson", "tray", "signal", 0.0, 0.0, 0, N_ETH_SERIAL_WIRES, 0, sys26e.COAX_KG_M),
    ("flight controller <-> SDR core (EMCON state, inhibit)", "fc", "tray", "signal", 0.0, 0.0, 0, N_FC_SDR_WIRES, 0, sys26e.COAX_KG_M),
    ("catapult shoe weight-on-shoe -> tray TX inhibit", "shoe", "tray", "signal", 0.0, 0.0, 0, N_SHOE_WIRES, 0, sys26e.COAX_KG_M),
    ("C2 coax, SDR core -> belly element", "tray", "c2_ant", "coax", 0.0, 0.0, 0, 0, 1, sys26e.COAX_KG_M),
]
HARNESS_ADDED = [size_run_le(n, a, b, k, I, V, p, s, c, STATIONS_LE, cm)
                 for n, a, b, k, I, V, p, s, c, cm in HARNESS_ADDED_RUNS]
REMOVED_PREFIXES = ("PDU -> Starlink", "Jetson <-> Starlink", "PDU -> gimbal 24 V", "Jetson <-> gimbal",
                    "PDU -> mast pod L", "PDU -> mast pod R", "C2 radio -> mast antenna L",
                    "C2 radio -> mast antenna R", "PDU -> dome mast")
HARNESS_REMOVED = [r for r in sys26e.HARNESS if r["name"].startswith(REMOVED_PREFIXES)]
HARNESS_ADDED_KG = sum(r["m"] for r in HARNESS_ADDED)        # kg, the additions: the row pd.M_HARNESS_DELTA carries
HARNESS_REMOVED_KG = sum(r["m"] for r in HARNESS_REMOVED)    # kg, the 26E runs that leave with the turret and Starlink
HARNESS_DELTA_NET_KG = HARNESS_ADDED_KG - HARNESS_REMOVED_KG
HARNESS_LE_KG = sys26e.HARNESS_MASS_KG - HARNESS_REMOVED_KG + HARNESS_ADDED_KG   # the whole 26E-LE loom, same rules
HARNESS_ADDED_X = sum(r["m"] * r["x"] for r in HARNESS_ADDED) / HARNESS_ADDED_KG
HARNESS_ADDED_OVER_PD_KG = HARNESS_ADDED_KG - pd.M_HARNESS_DELTA    # kg against the layer-1 row it replaces
HARNESS_ADDED_L_M = sum(r["L"] for r in HARNESS_ADDED)
HARNESS_OVER_DROP = [r["name"] for r in HARNESS_ADDED if r["n_pwr"]
                     and r["drop"] > sys26e.DROP_LIMIT_POWER + 1e-12]
HARNESS_DELTA_ROWS = ([(r["name"], r["L"], r["awg"] or 0, r["m"], r["x"], "ADDED") for r in HARNESS_ADDED]
                      + [(r["name"], r["L"], r["awg"] or 0, -r["m"], r["x"], "REMOVED") for r in HARNESS_REMOVED])


def harness_report():
    print()
    _hr()
    print("3. THE HARNESS DELTA — the 26E loom, the runs the swap removes, the runs it adds")
    _hr()
    print(_wrap(f"same rules as the 26E (sys26e): {sys26e.DROP_LIMIT_POWER:.0%} round-trip drop, J <= "
                f"{sys26e.J_MAX_A_MM2:.0f} A/mm^2, AWG {sys26e.AWG_MIN}-{sys26e.AWG_MAX}, signal AWG {sys26e.AWG_SIGNAL}, "
                f"Manhattan route x {sys26e.ROUTE_FACTOR:.2f} + {2 * sys26e.SERVICE_LOOP_M:.2f} m loops; power runs "
                f"sized at the burst peak current of NOSE_BUS; payload coax at {COAX_PAYLOAD_KG_M * 1000:.0f} g/m "
                f"(LMR-200 class, the figure in pd.M_HARNESS_DELTA's note), the C2 coax at the 26E's RG-316 class "
                f"{sys26e.COAX_KG_M * 1000:.0f} g/m."))
    print(f"  {'run':58s}{'m':>6s}{'A':>7s}{'AWG':>5s}{'drop':>6s}{'wires':>6s}{'kg':>8s}")
    for r in HARNESS_ADDED:
        awg = f"{r['awg']:d}" if r["awg"] else "-"
        print(f"  {r['name'][:58]:58s}{r['L']:6.2f}{r['I']:7.2f}{awg:>5s}{r['drop']:6.1%}"
              f"{r['n_pwr'] + r['n_sig'] + r['n_coax']:6d}{r['m']:8.4f}")
    print(f"  {'ADDED':58s}{HARNESS_ADDED_L_M:6.1f}{'':24s}{HARNESS_ADDED_KG:8.4f}")
    print(f"  REMOVED with the Starlink, the turret and the old mast/dome feeds:")
    for r in HARNESS_REMOVED:
        print(f"  {r['name'][:58]:58s}{r['L']:6.2f}{r['I']:7.2f}{(str(r['awg']) if r['awg'] else '-'):>5s}{'':6s}"
              f"{r['n_pwr'] + r['n_sig'] + r['n_coax']:6d}{-r['m']:8.4f}")
    print(f"  {'REMOVED':58s}{'':36s}{-HARNESS_REMOVED_KG:8.4f}")
    print(f"  {'NET DELTA':58s}{'':36s}{HARNESS_DELTA_NET_KG:+8.4f}")
    print(_wrap(f"UPSTREAM FINDING 3 (pd.M_HARNESS_DELTA): layer 1's row 'cluster coax + CAN + PA feed (harness delta)' "
                f"({pd.MASS_BASIS['cluster coax + CAN + PA feed (harness delta)']}) carries {pd.M_HARNESS_DELTA:.3f} kg "
                f"at x {pd.X_HARNESS_DELTA:.3f} m; the runs built by gauge add {HARNESS_ADDED_KG:.3f} kg "
                f"({HARNESS_ADDED_OVER_PD_KG:+.3f} kg) with centroid x {HARNESS_ADDED_X:.3f} m. Layer 1 adds the "
                f"cluster's runs and takes nothing out: the 26E's own runs for the Starlink 48 V feed and Ethernet, "
                f"the gimbal 24 V feed and Ethernet, the C2 coax to the pods and the PDU feeds to the pods and "
                f"the dome ({HARNESS_REMOVED_KG:.3f} kg) leave with the hardware they served, so the 'harness' row "
                f"({pd26e.HARNESS_MASS:.3f} kg, 26E) is over by that much and the net is "
                f"{HARNESS_DELTA_NET_KG:+.3f} kg. The whole 26E-LE loom is {HARNESS_LE_KG:.3f} kg against the 26E's "
                f"{sys26e.HARNESS_MASS_KG:.3f} kg (same rules). `mass` takes the two rows from here."))
    if HARNESS_OVER_DROP:
        print(_wrap(f"FINDING: run(s) over the drop limit at the heaviest gauge allowed: {', '.join(HARNESS_OVER_DROP)}"))
    big = max((r for r in HARNESS_ADDED if r["n_pwr"]), key=lambda r: r["I"])
    print(_wrap(f"the heaviest feed is '{big['name']}' at {big['I']:.1f} A: AWG {big['awg']}, {big['drop']:.1%} drop, "
                f"{big['J']:.1f} A/mm^2 on {big['L']:.2f} m; its fuse is {NOSE_TRAY_FUSE_A:.0f} A."))


# ───────────────────────────────────────────────── 4. the pack as a system: 12S22P, two modules
# Main module 12S18P and a four-string forward module in the turret well, on a separate sense
# harness. The joint is a resistance divider: modules of P strings have R = S R_dc / P, so a
# cell in either module carries the same current when the join is stiff.
GROUP_AH_LE = N_PACK_P * CELL["Ah"]                  # Ah per series group, 22P
R_MODULE_MAIN = N_PACK_S * CELL["R_dc"] / pd.P_MAIN
R_MODULE_NOSE = N_PACK_S * CELL["R_dc"] / pd.NOSE_MODULE["P"]
R_PACK_JOIN = 1.0 / (1.0 / R_MODULE_MAIN + 1.0 / R_MODULE_NOSE)
_LINK = [r for r in HARNESS_ADDED if r["name"].startswith("forward module -> pack power")][0]
R_NOSE_LINK = sys26e.RHO_CU * 2 * _LINK["L"] / (sys26e.awg_area_mm2(_LINK["awg"]) * 1e-6)   # ohm, the join cable
NOSE_SHARE_IDEAL = pd.NOSE_MODULE["P"] / N_PACK_P
NOSE_SHARE_LINKED = (1 / (R_MODULE_NOSE + R_NOSE_LINK)) / (1 / (R_MODULE_NOSE + R_NOSE_LINK) + 1 / R_MODULE_MAIN)
NOSE_CELL_I_RATIO = NOSE_SHARE_LINKED / NOSE_SHARE_IDEAL      # nose cell current / main cell current, stiff = 1
I_NOSE_CHG_LIM_A = sys26e.CHARGE_C_MAX * CELL["Ah"] * pd.NOSE_MODULE["P"]    # A into the four strings at the C-rate ceiling
DV_JOIN_LIM_V = I_NOSE_CHG_LIM_A * (R_MODULE_MAIN + R_MODULE_NOSE + R_NOSE_LINK)   # V of module OCV difference at the limit
DV_JOIN_LIM_CELL_V = DV_JOIN_LIM_V / N_PACK_S
SOC_JOIN_LIM_PCT = DV_JOIN_LIM_CELL_V / sys26e.DV_DSOC_MID_V        # % SOC mismatch at that voltage, mid-band slope
JOIN_MARGIN_FRAC = 0.5        # join at no more than this fraction of the limit — ASSUMED design rule
DV_JOIN_REQ_V = JOIN_MARGIN_FRAC * DV_JOIN_LIM_V
SOC_JOIN_REQ_PCT = JOIN_MARGIN_FRAC * SOC_JOIN_LIM_PCT
I_CRUISE_CELL_LE_A = (P_CRUISE_SYS_W / V_BUS_NOM_LE) / N_PACK_P
I_CLIMB_CELL_LE_A = sys26e.I_CLIMB_A / N_PACK_P
E_USE_LE_WH = MISSION_SYS["E_climb"] + MISSION_SYS["E_station"] + MISSION_SYS["E_desc"]
E_RESERVE_LE_WH = E_USABLE_LE_WH - E_USE_LE_WH


def charge_case_le(P_charger, pack=PACK, e_usable=E_USABLE_LE_WH):
    """The 26E's charge_case() with the pack as a parameter (PARENT-API FINDING 3: it binds the
    18P pack's group capacity and E_USABLE_WH)."""
    group = pack["P"] * CELL["Ah"]
    ah = pd.DOD_USABLE * group / sys26e.ETA_COULOMB
    I_lim_cell = sys26e.CHARGE_C_MAX * CELL["Ah"] * pack["P"]
    I_charger = P_charger / V_BUS_MAX_LE
    I = min(I_lim_cell, I_charger)
    t_cc = ah / I
    t = t_cc * (1 + sys26e.CV_TAIL_FRAC)
    E_dc = e_usable / sys26e.ETA_COULOMB
    E_ac = E_dc / sys26e.ETA_CHARGER
    return dict(I=I, I_lim_cell=I_lim_cell, I_charger=I_charger, t=t, E_dc=E_dc, E_ac=E_ac,
                fuel=E_ac / 1000 * sys26e.GENSET_L_PER_KWH,
                limited_by="cell C-rate" if I_lim_cell < I_charger else "charger")


def balance_time_le_h(I_bal, group_ah=GROUP_AH_LE):
    """The 26E's balance_time_h() with the group capacity as a parameter (it binds the 18P group)."""
    return sys26e.CELL_MATCH_FRAC * group_ah / I_bal


def soc_error_le(e_use_wh, t_flight_h, group_ah, v_nom=V_BUS_NOM_LE):
    """The 26E's soc_error() with the sortie energy, flight time and group capacity as parameters."""
    ah_sortie = e_use_wh / v_nom
    err_cc_ah = sys26e.SHUNT_GAIN_ERR * ah_sortie + sys26e.SHUNT_OFFSET_A * t_flight_h
    err_cc = err_cc_ah / group_ah
    err_v_low = sys26e.HYST_V / sys26e.DV_DSOC_LOW_V / 100.0
    err_v_mid = sys26e.HYST_V / sys26e.DV_DSOC_MID_V / 100.0
    return dict(ah=ah_sortie, t=t_flight_h, cc=err_cc, v_low=err_v_low, v_mid=err_v_mid,
                cc_wh=err_cc * E_NOM_LE_WH, v_low_wh=err_v_low * E_NOM_LE_WH)


P_CELL_LIMIT_W = sys26e.CHARGE_C_MAX * CELL["Ah"] * N_PACK_P * V_BUS_MAX_LE   # W at the cell C-rate ceiling
CHARGE_LE = charge_case_le(sys26e.CHARGER_P_W)
CHARGE_LE_BIG = charge_case_le(sys26e.CHARGER_P_BIG_W)
CHARGE_LE_CELL = charge_case_le(P_CELL_LIMIT_W)
T_CHARGE_CELL_H = CHARGE_LE_CELL["t"]
T_CHARGE_FIELD_H = CHARGE_LE["t"]
FUEL_PER_SORTIE_L = CHARGE_LE["fuel"]
E_AC_PER_SORTIE_KWH = CHARGE_LE["E_ac"] / 1000
SOC_LE = soc_error_le(E_USE_LE_WH, (T_CLIMB_SYS_S + T_STATION_SYS_S + T_DESCENT_LE_S) / S_PER_H, GROUP_AH_LE)
BAL_PASSIVE_LE_H = balance_time_le_h(sys26e.BAL_PASSIVE_A)
BAL_ACTIVE_LE_H = balance_time_le_h(sys26e.BAL_ACTIVE_A)
T_TURN_PACK_H = sys26e.TURNAROUND_MIN / 60.0


def fleet_le(t_station_h, t_climb_s, t_recharge_h, v_transit=pd.V_CRUISE_DESIGN):
    """pd.fleet_rotation()'s construction with the climb time and the turn-round as parameters
    (PARENT-API FINDING 4, layer 1: it binds pd.MISSION and pd.T_RECHARGE_H)."""
    t_transit_h = 2 * pd.TRANSIT_KM * 1000 / v_transit / S_PER_H
    t_turn = t_climb_s / S_PER_H + t_transit_h + t_recharge_h
    cycle = t_station_h + t_turn
    need = pd.THREE_UP * cycle / t_station_h
    return dict(t_turn=t_turn, cycle=cycle, need=need, n=math.ceil(need - 1e-9))


FLEET_PD = fleet_le(pd.T_ONSTATION, pd.MISSION["t_climb"], pd.T_RECHARGE_H)           # = pd.FLEET
FLEET_SYS_SWAP = fleet_le(T_ONSTATION_SYS_H, T_CLIMB_SYS_S, pd.T_RECHARGE_H)          # corrected hotel, a 1 h swap
FLEET_INPLACE = fleet_le(T_ONSTATION_SYS_H, T_CLIMB_SYS_S, T_CHARGE_CELL_H + T_TURN_PACK_H)
FLEET_FIELD_CHG = fleet_le(T_ONSTATION_SYS_H, T_CLIMB_SYS_S, T_CHARGE_FIELD_H + T_TURN_PACK_H)
T_AWAY_PACK_H = T_SORTIE_LE_H + T_CHARGE_CELL_H + T_TURN_PACK_H      # h a pack is out of circulation, cell-limited charger
PACKS_SWAP = math.ceil(FLEET_SYS_SWAP["n"] * T_AWAY_PACK_H / FLEET_SYS_SWAP["cycle"] - 1e-9)
CHARGERS_SWAP = math.ceil(FLEET_SYS_SWAP["n"] * (T_CHARGE_CELL_H + T_TURN_PACK_H) / FLEET_SYS_SWAP["cycle"] - 1e-9)
SORTIES_PER_H = FLEET_SYS_SWAP["n"] / FLEET_SYS_SWAP["cycle"]
FUEL_FLEET_L_PER_H = FUEL_PER_SORTIE_L * SORTIES_PER_H


def pack_report():
    print()
    _hr()
    print("4. THE PACK AS A SYSTEM — 12S22P: main module 12S18P + four forward strings on separate sense")
    _hr()
    print(f"  {N_PACK_S}S{N_PACK_P}P, {GROUP_AH_LE:.1f} Ah per group, {E_NOM_LE_WH:,.0f} Wh nominal / {E_USABLE_LE_WH:,.0f} Wh usable "
          f"(26E {sys26e.E_NOM_WH:,.0f} / {sys26e.E_USABLE_WH:,.0f}); {PACK['n']} cells (26E {pd26e.PACK['n']})")
    print(f"  cell current {I_CRUISE_CELL_LE_A:.2f} A cruise, {I_CLIMB_CELL_LE_A:.2f} A climb (rated {CELL['I_cont']:.0f} A); "
          f"26E: {sys26e.I_CRUISE_CELL_A:.2f} / {sys26e.I_CLIMB_CELL_A:.2f} A")
    print(f"  balancing: {sys26e.CELL_MATCH_FRAC:.0%} group mismatch = {sys26e.CELL_MATCH_FRAC * GROUP_AH_LE:.2f} Ah; "
          f"passive {sys26e.BAL_PASSIVE_A:.2f} A needs {BAL_PASSIVE_LE_H:.1f} h, active {sys26e.BAL_ACTIVE_A:.1f} A needs "
          f"{BAL_ACTIVE_LE_H:.2f} h, against a {T_CHARGE_FIELD_H:.1f} h field charge -> "
          f"{'passive suffices' if BAL_PASSIVE_LE_H <= T_CHARGE_FIELD_H else 'ACTIVE BALANCING REQUIRED (R-sys-LE-4)'}")
    print()
    print("  MODULE JOIN (the forward module on its own sense harness)")
    print(f"    R_module = S R_dc / P: main {R_MODULE_MAIN * 1000:.2f} mOhm ({pd.P_MAIN} strings), forward "
          f"{R_MODULE_NOSE * 1000:.2f} mOhm ({pd.NOSE_MODULE['P']} strings); in parallel {R_PACK_JOIN * 1000:.3f} mOhm "
          f"= pd.PACK R_pack {PACK['R_pack'] * 1000:.3f} mOhm")
    print(f"    join cable {_LINK['L']:.2f} m of AWG {_LINK['awg']} = {R_NOSE_LINK * 1000:.2f} mOhm in the forward leg: the "
          f"forward module takes {NOSE_SHARE_LINKED:.1%} of the current against {NOSE_SHARE_IDEAL:.1%} by capacity; a forward "
          f"cell carries {NOSE_CELL_I_RATIO:.2f} x a main-module cell")
    print(_wrap(f"A module closed onto the bus at an open-circuit difference dV drives dV / ({R_MODULE_MAIN * 1000:.1f} + "
                f"{R_MODULE_NOSE * 1000:.1f} + {R_NOSE_LINK * 1000:.1f} mOhm) through the four strings; their charge-rate "
                f"ceiling ({sys26e.CHARGE_C_MAX:.1f} C x {CELL['Ah']:.1f} Ah x {pd.NOSE_MODULE['P']}) is {I_NOSE_CHG_LIM_A:.1f} A, "
                f"reached at {DV_JOIN_LIM_V:.2f} V pack-level ({DV_JOIN_LIM_CELL_V * 1000:.0f} mV per cell, "
                f"{SOC_JOIN_LIM_PCT:.1f} % SOC on the {sys26e.DV_DSOC_MID_V * 1000:.0f} mV/% mid-band slope). Join at "
                f"no more than {JOIN_MARGIN_FRAC:.0%} of it: {DV_JOIN_REQ_V:.2f} V, {SOC_JOIN_REQ_PCT:.1f} % SOC "
                f"(R-sys-LE-4); the nose BMS reads its own 12 taps and two thermistors and reports to the main BMS "
                f"over CAN, so a module is never closed on a sense fault."))
    print()
    s = SOC_LE
    print(f"  SOC over a {s['t']:.2f} h flight of {s['ah']:.1f} Ah: coulomb counting {s['cc']:.2%} of capacity "
          f"({s['cc_wh']:.0f} Wh; 26E {sys26e.SOC['cc']:.2%}); voltage lookup {s['v_low']:.1%} at the knee, {s['v_mid']:.0%} mid-band")
    print(f"  the reserve is {E_RESERVE_LE_WH:.0f} Wh ({pd.RESERVE_FRAC:.0%}); the count error takes "
          f"{s['cc_wh'] / E_RESERVE_LE_WH:.0%} of it")
    for lbl, I, rf in (("cruise, +25 C", I_CRUISE_CELL_LE_A, 1.0), ("climb, +25 C", I_CLIMB_CELL_LE_A, 1.0),
                       (f"climb, +{sys26e.T_CHARGE_MIN_C:.0f} C floor", I_CLIMB_CELL_LE_A, sys26e.R_COLD_FACTOR)):
        dv, loss = sys26e.cutoff_capacity_loss(I, rf)
        print(f"  cut-off at {sys26e.V_CELL_CUT_SOFT:.1f} V/cell under load, {lbl:22s}: IR drop {dv * 1000:5.1f} mV -> "
              f"{loss:.1%} stranded ({loss * E_NOM_LE_WH:.0f} Wh)")
    print()
    print(f"  {'charger':26s}{'A':>7s}{'limited by':>13s}{'h to full':>11s}{'kWh AC':>8s}{'L petrol':>10s}")
    for lbl, c in ((f"field {sys26e.CHARGER_P_W / 1000:.1f} kW", CHARGE_LE), (f"big {sys26e.CHARGER_P_BIG_W / 1000:.1f} kW", CHARGE_LE_BIG),
                   (f"cell-limited {P_CELL_LIMIT_W / 1000:.2f} kW", CHARGE_LE_CELL)):
        print(f"  {lbl:26s}{c['I']:7.1f}{c['limited_by']:>13s}{c['t']:11.2f}{c['E_ac'] / 1000:8.2f}{c['fuel']:10.2f}")
    print(f"  the 26E on its {sys26e.CHARGER_P_W / 1000:.1f} kW charger: {sys26e.CHARGE['t']:.2f} h, "
          f"{sys26e.CHARGE['E_ac'] / 1000:.2f} kWh AC, {sys26e.CHARGE['fuel']:.2f} L per sortie; generator at "
          f"{sys26e.GENSET_L_PER_KWH:.2f} L/kWh, charger eta {sys26e.ETA_CHARGER:.2f}")
    print(_wrap(f"UPSTREAM FINDING 2 (pd.T_RECHARGE_H): layer 1 carries {pd.T_RECHARGE_H:.1f} h between sorties (F.7LE "
                f"section 5, CITED). The pack's own charge-rate ceiling "
                f"({sys26e.CHARGE_C_MAX:.1f} C, {CHARGE_LE_CELL['I_lim_cell']:.0f} A) needs {T_CHARGE_CELL_H:.2f} h even "
                f"on a {P_CELL_LIMIT_W / 1000:.1f} kW charger, and {T_CHARGE_FIELD_H:.1f} h on the field {sys26e.CHARGER_P_W / 1000:.1f} kW "
                f"one. {pd.T_RECHARGE_H:.1f} h is therefore a PACK SWAP time, not an in-place charge: the field kit "
                f"charges packs off the aircraft. Fleet to hold {pd.THREE_UP} up: layer 1 {FLEET_PD['n']} airframes "
                f"(cycle {FLEET_PD['cycle']:.2f} h); at the corrected hotel with a {pd.T_RECHARGE_H:.1f} h swap "
                f"{FLEET_SYS_SWAP['n']} (need {FLEET_SYS_SWAP['need']:.2f}); charging IN PLACE at the cell limit plus "
                f"{sys26e.TURNAROUND_MIN:.0f} min {FLEET_INPLACE['n']} (need {FLEET_INPLACE['need']:.2f}); on the field "
                f"charger {FLEET_FIELD_CHG['n']}."))
    print(_wrap(f"With swapping, a pack is out of circulation {T_AWAY_PACK_H:.2f} h (sortie {T_SORTIE_LE_H:.2f} h + charge "
                f"{T_CHARGE_CELL_H:.2f} h + {sys26e.TURNAROUND_MIN:.0f} min), so {FLEET_SYS_SWAP['n']} airframes on a "
                f"{FLEET_SYS_SWAP['cycle']:.2f} h cycle need {PACKS_SWAP} packs and {CHARGERS_SWAP} chargers at the cell "
                f"limit; the fleet flies {SORTIES_PER_H:.2f} sorties per hour and the generator burns "
                f"{FUEL_FLEET_L_PER_H:.1f} L/h at {FUEL_PER_SORTIE_L:.2f} L per sortie "
                f"({E_AC_PER_SORTIE_KWH:.2f} kWh AC each). `ops` owns the field count (26E: {sys26e.PACKS_FIELD} packs)."))


# ─────────────────────────────────────── 5. the aircraft's OWN links: command/telemetry, GNSS
# The aircraft's own direct-RF link, hosted in the SDR core's C2 chain, antenna a flush belly
# element in the closure panel. The 26E's Starlink path and its section are not called: the
# link count falls from two to one. The antenna figures are the 26E's `sys` (a mast dipole and
# a ground-station Yagi, ASSUMED class figures); F.7LE section 4's cited gains are not in the
# package and the ledger's inputs are not reproduced here.
LINK_PATHS_26E = ("Starlink backhaul", "C2 direct RF")
LINK_PATHS_LE = ("C2 direct RF",)
C2_BAND_HZ = sys26e.F_C2_HZ
P_C2_TX_LE_DBM = db(pd.LINK_TX_RF_W * 1000.0)


def c2_budget_le(d_m, p_tx_dbm=P_C2_TX_LE_DBM, g_rx=sys26e.G_GCS_DBI, rate_bps=sys26e.RATE_C2_BPS,
                 f=C2_BAND_HZ, extra_loss_db=0.0):
    """Friis budget: (received dBm, margin over sensitivity dB). The 26E's c2_budget() with the
    transmit power as a parameter (PARENT-API FINDING 5: it binds P_C2_TX_DBM)."""
    rx = p_tx_dbm + sys26e.G_AC_DBI + g_rx - 2 * sys26e.L_CABLE_DB - sys26e.fspl_db(d_m, f) - extra_loss_db
    return rx, rx - sys26e.sensitivity_dbm(rate_bps)


def range_at_margin_le(margin_db, p_tx_dbm=P_C2_TX_LE_DBM, g_rx=sys26e.G_GCS_DBI, rate_bps=sys26e.RATE_C2_BPS):
    """Bisection on distance for a stated margin (the 26E's range_at_margin() with the power as a parameter)."""
    lo, hi = 1.0, 1e7
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if c2_budget_le(mid, p_tx_dbm, g_rx, rate_bps)[1] > margin_db:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


D_LINK_M = pd.LINK_RANGE_KM * 1000.0
C2_RX_50_DBM, C2_MARGIN_50_DB = c2_budget_le(D_LINK_M)
C2_GAP_DB = C2_MARGIN_50_DB - pd.LINK_MARGIN_DB_LEDGER      # dB the Friis budget is above the ledger
C2_IMPLIED_BAND_HZ = C2_BAND_HZ * 10.0 ** (C2_GAP_DB / 20.0)     # carrier at which the same budget gives the ledger margin
C2_MARGIN_TRANSIT_DB = c2_budget_le(pd.TRANSIT_KM * 1000.0)[1]
C2_HORIZON_M = sys26e.radio_horizon_m(H_STATION_AGL, sys26e.H_GCS_M)
C2_HORIZON_26E_M = sys26e.D_HORIZON_GCS
C2_RANGE_FADE_M = min(C2_HORIZON_M, range_at_margin_le(sys26e.FADE_MARGIN_DB))
C2_RANGE_FADE_POWER_M = range_at_margin_le(sys26e.FADE_MARGIN_DB)
C2_RANGE_LEDGER_M = range_at_margin_le(pd.LINK_MARGIN_DB_LEDGER)
C2_STATION = STATIONS_LE["c2_ant"]
LAMBDA_C2 = sys26e.LAMBDA["C2 link (LOS, terrain, interference)"]
LAMBDA_SL = sys26e.LAMBDA["Starlink terminal (consumer hardware)"]
P_LOSS_C2_SORTIE = LAMBDA_C2 * T_SORTIE_LE_H            # probability the single link fails in one sortie
LAMBDA_BOTH_26E = sys26e.FHA_ROWS[1][1]     # per FH, the 26E's loss of both links (live)
# Scope (D7, owner ruling 2026-10-06): this is the airframe's own C2 comms budget, a platform item; the RF payload's figures stay out of scope.
C2_LINK = {
    "band_hz": C2_BAND_HZ,
    "p_tx_w": pd.LINK_TX_RF_W,
    "p_tx_dbm": P_C2_TX_LE_DBM,
    "radiated_power_dbm": P_C2_TX_LE_DBM + sys26e.G_AC_DBI - sys26e.L_CABLE_DB,
    "antenna_station_xyz_m": C2_STATION,
    "ant_gain_dbi": sys26e.G_AC_DBI,
    "gcs_gain_dbi": sys26e.G_GCS_DBI,
    "range_km": pd.LINK_RANGE_KM,
    "rx_dbm_at_range": C2_RX_50_DBM,
    "sensitivity_dbm": sys26e.sensitivity_dbm(),
    "margin_db_at_range": C2_MARGIN_50_DB,
    "ledger_margin_db": pd.LINK_MARGIN_DB_LEDGER,
    "gap_to_ledger_db": C2_GAP_DB,
    "implied_band_hz": C2_IMPLIED_BAND_HZ,
    "horizon_km": C2_HORIZON_M / 1000.0,
    "range_at_fade_km": C2_RANGE_FADE_M / 1000.0,
    "paths": LINK_PATHS_LE,
}


def c2_report():
    print()
    _hr()
    print("5a. THE AIRCRAFT'S OWN COMMAND LINK — Friis at the layer-1 range, against the ledger margin")
    _hr()
    print(_wrap(f"{C2_BAND_HZ / 1e6:.0f} MHz (the 26E's stated band, ASSUMED), {pd.LINK_TX_RF_W:.1f} W conducted "
                f"({P_C2_TX_LE_DBM:.1f} dBm, pd.LINK_TX_RF_W) into a {sys26e.G_AC_DBI:.0f} dBi belly element, the GCS "
                f"{sys26e.G_GCS_DBI:.0f} dBi on a {sys26e.H_GCS_M:.0f} m mast, cables {sys26e.L_CABLE_DB:.0f} dB each end, "
                f"NF {sys26e.NF_DB:.0f} dB, {sys26e.RATE_C2_BPS / 1000:.1f} kbit/s in {sys26e.BW_C2_HZ / 1000:.0f} kHz, SNR "
                f"{sys26e.SNR_REQ_DB:.0f} dB: sensitivity {sys26e.sensitivity_dbm():.1f} dBm. Antenna station "
                f"x {C2_STATION[0]:.3f} y {C2_STATION[1]:.3f} z {C2_STATION[2]:.3f} m (closure panel, ASSUMED). Radiated level "
                f"at the aircraft's own antenna {C2_LINK['radiated_power_dbm']:.1f} dBm (the aircraft's link, not the payload's)."))
    for lbl, d in (("at the transit leg", pd.TRANSIT_KM * 1000.0), (f"at {pd.LINK_RANGE_KM:.0f} km (layer 1)", D_LINK_M),
                   ("at the radio horizon", C2_HORIZON_M)):
        rx, m = c2_budget_le(d)
        print(f"    {lbl:28s}{d / 1000:7.1f} km  FSPL {sys26e.fspl_db(d, C2_BAND_HZ):6.1f} dB  rx {rx:7.1f} dBm  "
              f"margin {m:+6.1f} dB {'MET' if m >= sys26e.FADE_MARGIN_DB else 'below the fade rule'}")
    print(_wrap(f"UPSTREAM FINDING 4 (pd.LINK_MARGIN_DB_LEDGER): the Friis budget at {pd.LINK_RANGE_KM:.0f} km gives "
                f"{C2_MARGIN_50_DB:+.2f} dB against the ledger's {pd.LINK_MARGIN_DB_LEDGER:.2f} dB (key "
                f"FISCHER26E_LINK_BUDGET_50KM, CITED): {C2_GAP_DB:+.2f} dB DOES NOT REPRODUCE. The ledger's inputs are not "
                f"in the package. The same budget gives the ledger figure at {C2_IMPLIED_BAND_HZ / 1e9:.2f} GHz "
                f"(a carrier {C2_IMPLIED_BAND_HZ / C2_BAND_HZ:.1f}x higher), or with {C2_GAP_DB:.1f} dB of extra loss "
                f"(belly-element blockage by the wing and pylons, a lower-gain antenna, a longer cable run) — `ops` "
                f"must say which band the link is licensed in; the aircraft is built to the Friis figure here and the "
                f"ledger figure is the worst case to survive (R-sys-LE-6)."))
    print(_wrap(f"Range at the {sys26e.FADE_MARGIN_DB:.0f} dB fade rule: {C2_RANGE_FADE_POWER_M / 1000:.0f} km power-limited, "
                f"radio horizon from {H_STATION_AGL:,.0f} m AGL to a {sys26e.H_GCS_M:.0f} m mast "
                f"{C2_HORIZON_M / 1000:.0f} km (26E from {pd26e.H_AGL_DESIGN:,.0f} m: {C2_HORIZON_26E_M / 1000:.0f} km) -> "
                f"{C2_RANGE_FADE_M / 1000:.0f} km "
                f"({'horizon' if C2_RANGE_FADE_M >= C2_HORIZON_M - 1 else 'power'}-limited); at the ledger margin the power "
                f"limit would be {C2_RANGE_LEDGER_M / 1000:.0f} km. The 26E's 1 W gave {sys26e.C2_RANGE_M / 1000:.0f} km."))
    print(_wrap(f"WHAT STARLINK'S REMOVAL REMOVES: the beyond-line-of-sight path. The 26E had two paths "
                f"({', '.join(LINK_PATHS_26E)}); the 26E-LE has {len(LINK_PATHS_LE)}. Loss of both was "
                f"{LAMBDA_BOTH_26E:.1e}/FH (2 x {LAMBDA_SL:.0e} x {LAMBDA_C2:.0e} x sortie); loss of the one now is "
                f"{LAMBDA_C2:.0e}/FH, {LAMBDA_C2 / LAMBDA_BOTH_26E:.0f}x the 26E's, and {P_LOSS_C2_SORTIE:.1e} per "
                f"{T_SORTIE_LE_H:.2f} h sortie. Loss of C2 is now loss of the aircraft's only link: the contingency "
                f"is autonomous (R-sys-LE-9), and the C2 chain shares the SDR tray, "
                f"{math.dist(STATIONS_LE['tray'], STATIONS_LE['fwd_mod']) * 1000:.0f} mm from the forward pack "
                f"module (section 7)."))


# ─────────────────────────────── 5b. GNSS and the coexistence requirement on any emitter
# The aircraft's GNSS and C2 receiver are victims; any emitter fitted is a source. The airframe's
# requirement is a coupling number: isolation in dB at the stated separation and the filter on
# the aircraft's own receivers. Coupling is free space between isotropic points, clamped in the
# near field; it is a bound for the installation, not a calculation of any antenna.
GNSS_L1_HZ = 1575.42e6        # Hz, GPS L1 C/A centre — CITED (IS-GPS-200)
GNSS_BW_HZ = 2.046e6          # Hz, receiver noise bandwidth — ASSUMED C/A main lobe
GNSS_NF_DB = 2.0              # dB, LNA-first front end — ASSUMED class figure
INR_MAX_DB = -10.0            # dB, interference-to-noise ceiling in band — ASSUMED design rule
GNSS_BLOCK_DBM = -30.0        # dBm at the antenna port that compresses a SAW-first GNSS front end — ASSUMED
C2_BLOCK_DBM = -25.0          # dBm at the C2 receiver port, out-of-band blocking — ASSUMED
WALL_TO_RF = 0.35             # wall-to-RF efficiency of one mast — CITED F.7A (layer 1: 10 W RF per mast)
P_MAST_RF_W = pd.P_MAST_ELEC_W * WALL_TO_RF           # W RF conducted per mast, CITED F.7A
P_EMIT_DBM = db(P_MAST_RF_W * 1000.0)
P_EMIT_C2_DBM = P_C2_TX_LE_DBM
EMITTER_BANDS_HZ = (150e6, 433e6, 915e6, 2400e6, 5800e6)   # candidate payload carriers — ASSUMED; the band is the integrator's
CLAMP_K = 2.0                 # near field: 4 pi d / lambda is not allowed below this — the free-space formula's own floor
NF_GNSS_FLOOR_DBM = -174.0 + db(GNSS_BW_HZ) + GNSS_NF_DB
NF_C2_FLOOR_DBM = -174.0 + db(sys26e.BW_C2_HZ) + sys26e.NF_DB
I_MAX_GNSS_DBM = NF_GNSS_FLOOR_DBM + INR_MAX_DB             # dBm in band at the GNSS port
I_MAX_C2_DBM = NF_C2_FLOOR_DBM + INR_MAX_DB
GNSS_STATION = STATIONS_LE["gnss"]
EMITTER_SITES = ("pylon_L", "pylon_R", "dom", "tray")
SITE_STATION = {"pylon_L": "mast_L", "pylon_R": "mast_R", "dom": "dome", "tray": "tray"}
CO_BAND_FRAC = 0.05           # an emitter within this fraction of the victim's centre frequency is co-band
VICTIMS = {"gnss": (GNSS_STATION, GNSS_L1_HZ, I_MAX_GNSS_DBM, GNSS_BLOCK_DBM),
           "c2": (STATIONS_LE["c2_ant"], C2_BAND_HZ, I_MAX_C2_DBM, C2_BLOCK_DBM)}


def coupling_db(d_m, f_hz):
    """Free-space coupling between isotropic points, clamped at 4 pi d / lambda = CLAMP_K (near field)."""
    lam = 299792458.0 / f_hz
    return 20.0 * math.log10(max(4.0 * math.pi * d_m / lam, CLAMP_K))


def isolation_case(site, victim):
    """Required isolation of an emitter site against a victim receiver over the candidate bands:
    the worst OUT-OF-BAND band sets the rejection a filter must give; a co-band carrier needs
    isolation no filter can supply (co_need_db is what the frequency plan and the inhibit must
    deliver beyond the coupling). Returns a dict."""
    v_st, f_v, i_max, block = VICTIMS[victim]
    d = math.dist(STATIONS_LE[SITE_STATION[site]], v_st)
    p_e = P_EMIT_C2_DBM if site == "tray" else P_EMIT_DBM
    worst, co_need, total = None, 0.0, 0.0
    for f_e in EMITTER_BANDS_HZ:
        cpl = coupling_db(d, f_e)
        in_band = abs(f_e - f_v) / f_v < CO_BAND_FRAC
        need = p_e - (i_max if in_band else block)
        total = max(total, need)
        if in_band:
            co_need = max(co_need, need - cpl)
        elif worst is None or need - cpl > worst["extra_db"]:
            worst = dict(f_hz=f_e, coupling_db=cpl, extra_db=max(0.0, need - cpl))
    spur = i_max + coupling_db(d, f_v)              # dBm at the emitter port in the victim band
    return dict(site=site, victim=victim, sep_m=d, p_emit_dbm=p_e, spur_limit_dbm=spur,
                spur_limit_dbc=spur - p_e, total_db=total, co_need_db=co_need,
                co_band=co_need > 0.0, **worst)


ISOLATION_CASES = [isolation_case(s, v) for v in VICTIMS for s in EMITTER_SITES
                   if not (s == "tray" and v == "c2")]     # the C2 PA and receiver are one radio
ISOLATION_REQ_DB = {f"{c['site']}->{c['victim']}": c["total_db"] for c in ISOLATION_CASES}
RX_PROTECTION = {
    v: {"centre_hz": VICTIMS[v][1], "in_band_limit_dbm": VICTIMS[v][2], "block_limit_dbm": VICTIMS[v][3],
        "rejection_db": max(c["extra_db"] for c in ISOLATION_CASES if c["victim"] == v),
        "spur_limit_dbm": min(c["spur_limit_dbm"] for c in ISOLATION_CASES if c["victim"] == v),
        "co_band_cases": sum(1 for c in ISOLATION_CASES if c["victim"] == v and c["co_band"]),
        "co_band_need_db": max(c["co_need_db"] for c in ISOLATION_CASES if c["victim"] == v)}
    for v in VICTIMS}
EMCON0_LEAK_MAX_MA = 1.0      # mA the 24 V cluster rail may leak with the EMCON-0 line asserted — ASSUMED acceptance


def gnss_report():
    print()
    _hr()
    print("5b. GNSS AND COEXISTENCE — what the airframe requires of any emitter fitted to it")
    _hr()
    print(_wrap(f"GNSS receiver {sys26e.GNSS_W:.1f} W (26E class figure) on the 5 V rail, antenna dorsal at "
                f"x {GNSS_STATION[0]:.2f} y {GNSS_STATION[1]:.2f} z {GNSS_STATION[2]:.2f} m (the 26E's station, ahead of the "
                f"removed Starlink); L1 {GNSS_L1_HZ / 1e6:.2f} MHz CITED. In-band limit at the port: noise "
                f"{NF_GNSS_FLOOR_DBM:.1f} dBm ({GNSS_BW_HZ / 1e6:.2f} MHz, NF {GNSS_NF_DB:.0f} dB) + INR {INR_MAX_DB:.0f} dB = "
                f"{I_MAX_GNSS_DBM:.1f} dBm; blocking {GNSS_BLOCK_DBM:.0f} dBm. C2 receiver: {NF_C2_FLOOR_DBM:.1f} dBm noise, "
                f"in-band limit {I_MAX_C2_DBM:.1f} dBm, blocking {C2_BLOCK_DBM:.0f} dBm."))
    print(_wrap(f"Source level: one mast {P_MAST_RF_W:.1f} W RF = {P_EMIT_DBM:.1f} dBm conducted (CITED F.7A: 10 W per "
                f"mast, 35 % wall-to-RF, layer 1's P_MAST_ELEC_W); the aircraft's own C2 PA {P_EMIT_C2_DBM:.1f} dBm. Carrier "
                f"bands tried (ASSUMED, the payload band is the integrator's): "
                f"{', '.join(format(f / 1e6, '.0f') for f in EMITTER_BANDS_HZ)} MHz. Coupling: free space between "
                f"isotropic points, floor at 4 pi d / lambda = {CLAMP_K:.0f} (near field)."))
    print(f"  {'emitter -> victim':20s}{'sep m':>7s}{'cpl dB':>8s}{'need dB':>9s}{'rejection dB':>14s}{'at MHz':>8s}{'spur dBm':>10s}{'spur dBc':>10s}")
    for c in ISOLATION_CASES:
        print(f"  {c['site'] + ' -> ' + c['victim']:20s}{c['sep_m']:7.2f}{c['coupling_db']:8.1f}{c['total_db']:9.1f}"
              f"{c['extra_db']:14.1f}{c['f_hz'] / 1e6:8.0f}{c['spur_limit_dbm']:10.1f}{c['spur_limit_dbc']:10.1f}"
              f"{('  co-band: ' + format(c['co_need_db'], '.0f') + ' dB beyond coupling') if c['co_band'] else ''}")
    g, c2 = RX_PROTECTION["gnss"], RX_PROTECTION["c2"]
    print(_wrap(f"REQUIREMENT (R-sys-LE-7): (a) the GNSS port carries a band filter giving at least {g['rejection_db']:.0f} dB "
                f"of rejection outside {GNSS_L1_HZ / 1e6:.0f} MHz +/- {GNSS_BW_HZ / 2e6:.1f} MHz and the C2 receiver "
                f"{c2['rejection_db']:.0f} dB outside its channel (out-of-band carriers only); (b) no emitter's out-of-band level at the GNSS port may "
                f"exceed {g['spur_limit_dbm']:.0f} dBm (worst separation) nor at the C2 port {c2['spur_limit_dbm']:.0f} dBm, "
                f"which is a spurious level at the emitter's own port of that many dBm in the victim's band; (c) "
                f"{c2['co_band_cases']} of the {sum(1 for c in ISOLATION_CASES if c['victim'] == 'c2')} C2 pairs are co-band if a "
                f"payload carrier falls on {C2_BAND_HZ / 1e6:.0f} MHz, needing {c2['co_band_need_db']:.0f} dB beyond the "
                f"coupling: no filter helps there, the frequency plan and the TX inhibit must. `pay` owns the emitter side (pay.ISOLATION_REQ_DB, pay.RX_PROTECTION) and must meet "
                f"or exceed these; the airframe fits the filters on its own receivers."))
    print(_wrap(f"EMCON-0 is a hardware line: with it asserted the 24 V cluster rail is open at the tray and every PA "
                f"is without supply; acceptance: rail leakage <= {EMCON0_LEAK_MAX_MA:.1f} mA at the pylon connector "
                f"(R-sys-LE-8). The aircraft's own C2 PA is not on that rail: it is the link."))


# ─────────────────────────────────────────────────── 6. aeroservoelastic: the roll-loop ceiling
# The roll plant moves with the station (denser air than the 26E's 3,200 m, a lower speed) and
# the roll inertia moves with the payload; the wing and loaded-boom modes are the 26E's `flutter`
# figures through sys26e (the frame, the wing and the booms are frozen; mast pods are the same
# 0.60 kg at the same station) and `flutter` re-derives them for the EW fit when it is built.
Q_STATION_PA = 0.5 * pd.RHO_ST * pd.V_CRUISE_DESIGN ** 2
L_P_LE = sys26e.CLP * Q_STATION_PA * pd26e.S_REF * pd26e.B_SPAN ** 2 / (2 * pd.V_CRUISE_DESIGN)   # N m s/rad
L_DA_LE = sys26e.CL_DA * Q_STATION_PA * pd26e.S_REF * pd26e.B_SPAN                                 # N m/rad
K_RIGID_LE = L_DA_LE / (-L_P_LE)


def roll_inertia_le(items):
    """I_xx = sum m (y^2 + z^2) over a mass statement, the 26E's roll_inertia() with the rows as
    a parameter (PARENT-API FINDING 6: it binds pd26e.MASS_ITEMS)."""
    ys = [pd26e.B_SPAN / 2 * i / (sd26e.NSTATION - 1) for i in range(sd26e.NSTATION)]
    dy = ys[1] - ys[0]
    y2_wing = (sum(sd26e.chord_planform(y) * y * y * dy for y in ys)
               / sum(sd26e.chord_planform(y) * dy for y in ys))
    _, _, z_cg = pd.statement(items)
    total = 0.0
    for name, m, _x, z, _b in items:
        dz = z - z_cg
        if name.startswith("wing structure"):
            y2 = y2_wing
        elif name.startswith("mast gimbals"):
            y2 = pd26e.Y_MAST_GIMBAL ** 2
        elif name.startswith("tail booms"):
            y2 = sys26e.Y_BOOM ** 2
        elif name.startswith("servos"):
            y2 = 0.4 * sys26e.Y_AIL_SERVO ** 2
        else:
            y2 = (pd26e.D_POD_EQ / 4) ** 2
        total += m * (y2 + dz * dz)
    return total


I_XX_LE_PLACEHOLDER = roll_inertia_le(pd.MASS_ITEMS)
I_XX_RATIO = I_XX_LE_PLACEHOLDER / sys26e.I_XX_PLACEHOLDER
I_XX_LE = sys26e.DYN_I_XX * I_XX_RATIO        # kg m^2, dyn's 26E figure scaled by the mass-statement ratio
ROLL_TAU_LE_S = sys26e.ROLL_TAU_S * I_XX_RATIO * (sys26e.L_P_DIM / L_P_LE)
ROLL_BREAK_LE_RAD_S = 1.0 / ROLL_TAU_LE_S
PLANT_26E = (sys26e.K_RIGID_DC, sys26e.ROLL_BREAK_RAD_S, sys26e.WING_F1_HZ)
PLANT_LE = (K_RIGID_LE, ROLL_BREAK_LE_RAD_S, sys26e.WING_F1_HZ)


def loop_p(s, K, plant, wc_notch=None, with_struct=True, f_mode_hz=None, zz=sys26e.NOTCH_ZETA_Z, zp=sys26e.NOTCH_ZETA_P):
    """Open-loop roll-rate transfer function at complex s for a plant (k_dc, break rad/s, wing Hz):
    the 26E's loop() with the plant as a parameter (PARENT-API FINDING 7: it binds K_RIGID_DC,
    ROLL_BREAK_RAD_S and WING_F1_HZ)."""
    k_dc, brk, f1 = plant
    p = k_dc * brk / (s + brk)
    if with_struct:
        w1 = 2 * math.pi * (f1 if f_mode_hz is None else f_mode_hz)
        p += sys26e.G_MODE * k_dc * (s * w1) / (s * s + 2 * sys26e.ZETA_STRUCT * w1 * s + w1 * w1)
    ws = 2 * math.pi * sys26e.SERVO_BW_HZ
    servo = ws * ws / (s * s + 2 * sys26e.SERVO_ZETA * ws * s + ws * ws)
    delay = cmath.exp(-s * sys26e.T_DELAY_S)
    notch = 1.0
    if wc_notch is not None:
        wn = wc_notch
        notch = (s * s + 2 * zz * wn * s + wn * wn) / (s * s + 2 * zp * wn * s + wn * wn)
    return K * p * servo * delay * notch


def _struct_peak_p(f_mode_hz, zp, plant, n=240):
    wn = 2 * math.pi * plant[2]
    zz = zp * 10 ** (-sys26e.NOTCH_DEPTH_DB / 20)
    w0 = 2 * math.pi * f_mode_hz
    lo, hi = sys26e.STRUCT_WIN
    return max(abs(loop_p(1j * w0 * (lo + (hi - lo) * i / (n - 1)), 1.0, plant, wn, True, f_mode_hz, zz, zp))
               for i in range(n))


def band_crossover_p(band, zp, plant):
    """Admissible gain and roll-rate crossover with the wing mode anywhere in `band` (Hz): the 26E's
    band_crossover() with the plant as a parameter."""
    pos = [band[0] + (band[1] - band[0]) * k / (sys26e.N_BAND_POS - 1) for k in range(sys26e.N_BAND_POS)]
    pk = max(_struct_peak_p(f, zp, plant) for f in pos)
    K_max = 10 ** (-sys26e.GM_STRUCT_DB / 20) / pk
    wn = 2 * math.pi * plant[2]
    zz = zp * 10 ** (-sys26e.NOTCH_DEPTH_DB / 20)
    w_lo, w_hi = 0.02, 0.5 * 2 * math.pi * band[0]
    ws = [math.exp(math.log(w_lo) + (math.log(w_hi) - math.log(w_lo)) * i / 399) for i in range(400)]
    g = [abs(loop_p(1j * w, K_max, plant, wn, False, None, zz, zp)) - 1.0 for w in ws]
    wc = None
    for i in range(len(ws) - 1, 0, -1):
        if g[i - 1] > 0.0 >= g[i]:
            a, b = ws[i - 1], ws[i]
            for _ in range(50):
                mid = math.sqrt(a * b)
                if abs(loop_p(1j * mid, K_max, plant, wn, False, None, zz, zp)) > 1.0:
                    a = mid
                else:
                    b = mid
            wc = math.sqrt(a * b)
            break
    cost = None
    if wc is not None:
        s = 1j * wc
        cost = math.degrees(cmath.phase((s * s + 2 * zz * wn * s + wn * wn) / (s * s + 2 * zp * wn * s + wn * wn)))
    return dict(zp=zp, K_max=K_max, wc=wc, cost=cost, peak_unit_db=20 * math.log10(pk))


ZP_FINE = tuple(0.5 + 0.05 * i for i in range(51))     # notch denominator damping, 0.5 .. 3.0 in 0.05 steps


def band_best_p(band, plant, budget=sys26e.NOTCH_PHASE_BUDGET_DEG):
    """The notch width that buys the most crossover inside the phase budget, searched CONTINUOUSLY in zp.
    The parent's NOTCH_ZP_GRID (1.0, 1.5, 2.0) is three points: when the budget edge falls between two of them
    the answer is a staircase (here the grid's 1.5 spends 20.9 deg against 20, so the grid returns zp 1.0).
    Phase cost rises with zp, so the optimum sits at the budget edge: a fine scan finds the last feasible zp and
    a bisection closes the edge. Returns (best row or None, the fine rows)."""
    rows = [band_crossover_p(band, zp, plant) for zp in ZP_FINE]
    ok = [r for r in rows if r["wc"] and -r["cost"] <= budget]
    if not ok:
        return None, rows
    best = max(ok, key=lambda r: r["wc"])
    i = ZP_FINE.index(best["zp"])
    if i + 1 < len(rows):
        nxt = rows[i + 1]
        if nxt["wc"] and -nxt["cost"] > budget and nxt["wc"] > best["wc"]:
            a, b = best["zp"], nxt["zp"]
            for _ in range(40):
                mid = 0.5 * (a + b)
                r = band_crossover_p(band, mid, plant)
                if r["wc"] and -r["cost"] <= budget:
                    a, best = mid, r
                else:
                    b = mid
    return best, rows


def band_search_p(plant):
    """Per band: the parent's three-point grid rows (kept for the table), the fine rows, and the continuous best."""
    out, pick, src = {}, None, None
    for key, band in (("flutter", sys26e.F_WING_BAND), ("gvt", sys26e.F_WING_BAND_GVT)):
        rows = [band_crossover_p(band, zp, plant) for zp in sys26e.NOTCH_ZP_GRID]
        grid_ok = [r for r in rows if r["wc"] and -r["cost"] <= sys26e.NOTCH_PHASE_BUDGET_DEG]
        best, fine = band_best_p(band, plant)
        out[key] = dict(band=band, rows=rows, fine=fine, best=best,
                        grid_best=max(grid_ok, key=lambda r: r["wc"]) if grid_ok else None)
    # The pick is the band the roll law is CHECKED on: the post-GVT band (fcs's ROLL_ON_GVT, R-FCS-2 is the gate before
    # first flight). The flutter band's figure is the pre-GVT limit and is reported beside it, not used as the ceiling.
    for key in ("gvt", "flutter"):
        if out[key]["best"]:
            pick, src = out[key]["best"], key
            break
    return out, pick, src


BAND_SEARCH_LE, BAND_PICK_LE, BAND_PICK_SRC_LE = band_search_p(PLANT_LE)
WC_MAX_OK_LE = BAND_PICK_LE["wc"] if BAND_PICK_LE else 0.0           # rad/s, band-consistent admissible crossover
WC_CEILING_LE = 2 * math.pi * sys26e.F_STRUCT_HZ / sys26e.XOVER_RULE   # rad/s, the structural-rule ceiling (frozen modes)
WC_WANT_LE = sys26e.ROLL_CTRL_RULE * ROLL_BREAK_LE_RAD_S               # rad/s, what the roll mode asks for
WC_DESIGN_LE = min(WC_MAX_OK_LE, WC_CEILING_LE)
ROLL_RULE_MET_LE = WC_DESIGN_LE >= WC_WANT_LE                          # the parent's roll-rate crossover rule, kept as stated
ROLL_CEILING_HZ = WC_DESIGN_LE / (2 * math.pi)                        # Hz, the ceiling `fcs` shall not exceed
WC_PREGVT_LE = BAND_SEARCH_LE["flutter"]["best"]["wc"] if BAND_SEARCH_LE["flutter"]["best"] else 0.0   # rad/s, before the GVT narrows the band
WC_GRID_PICK_LE = max((bs["grid_best"]["wc"] for bs in BAND_SEARCH_LE.values() if bs["grid_best"]), default=0.0)   # rad/s, the 3-point grid's answer
# The roll-control rule above (crossover >= 2 x break) is the parent's ASSUMED roll-rate crossover rule. It is unreachable
# on a frozen 5-7 Hz wing and boom: WC_WANT_LE sits above WC_CEILING_LE by construction. What the handling spec asks of
# the roll mode is its time constant (MIL-F-8785C para 3.3.1.2, Level 1): the airframe's own roll subsidence is already
# inside it, and a rate loop that crosses over at w_c gives the closed roll response an equivalent lag of 1 / w_c. The
# need is therefore a floor on the crossover, and the admissible band is [WC_NEED_LE, WC_DESIGN_LE].
# Category by flight phase (MIL-F-8785C p.3): climb, cruise, loiter are B; takeoff, catapult takeoff, power approach,
# wave-off, landing are C (the 26E-LE's rail launch and recovery read as C by analogy); Class I (small light
# airplanes) by analogy for a 61 kg UAV. Level 1
# limits, s: Cat B all classes 1.4; Cat C Class I 1.0. The floor takes the strictest category flown.
ROLL_CLASS_LE = "I"                                                   # MIL-F-8785C Class, by analogy
ROLL_CAT_LE = "B"                                                     # the Category fcs grades the cruise plant on
ROLL_CAT_C_LE = "C"                                                   # rail launch and recovery
ROLL_TAU_L1_S = dyn26e.MIL_ROLL_TAU[ROLL_CAT_LE][0]                    # s, Level 1 limit, Cat B (cruise, loiter, ISR orbit)
ROLL_TAU_L1_C_S = dyn26e.MIL_ROLL_TAU[ROLL_CAT_C_LE][0]                # s, Level 1 limit, Cat C Class I (launch, recovery)
ROLL_TAU_L1_BY_CAT = {ROLL_CAT_LE: ROLL_TAU_L1_S, ROLL_CAT_C_LE: ROLL_TAU_L1_C_S}
ROLL_CAT_GATE_LE = min(ROLL_TAU_L1_BY_CAT, key=ROLL_TAU_L1_BY_CAT.get)  # the Category that sets the floor
ROLL_TAU_L1_GATE_S = ROLL_TAU_L1_BY_CAT[ROLL_CAT_GATE_LE]              # s, the strictest Level 1 limit over the phases flown
ROLL_OPEN_LEVEL1_LE = ROLL_TAU_LE_S <= ROLL_TAU_L1_GATE_S             # the airframe alone, against the strictest limit
WC_NEED_B_LE = 1.0 / ROLL_TAU_L1_S                                    # rad/s, the Cat B floor, reported separately
WC_NEED_C_LE = 1.0 / ROLL_TAU_L1_C_S                                  # rad/s, the Cat C floor
WC_NEED_LE = 1.0 / ROLL_TAU_L1_GATE_S                                 # rad/s, the gate floor: the strictest category
ROLL_BAND_OK_LE = WC_NEED_LE <= WC_DESIGN_LE                          # a crossover exists that satisfies both the need and the ceiling
ROLL_TRACK_SHORT_X = WC_WANT_LE / WC_DESIGN_LE                        # how far the parent's crossover rule is from the ceiling
HDBK_RATCHET_INV_TAU = 3.0                                            # rad/s, MIL-HDBK-1797 p533: ratings degrade above this 1/tau_R
ROLL_RATCHET_AIRFRAME_LE = 1.0 / ROLL_TAU_LE_S > HDBK_RATCHET_INV_TAU  # the bare airframe's 1/tau_R above the caution
ROLL_RATCHET_DESIGN_LE = WC_DESIGN_LE > HDBK_RATCHET_INV_TAU          # the band's upper end above the caution
ROLL_BASIS_TXT = (
    "BASIS: MIL-F-8785C para 3.3.1.2, Table VII p.23 (primary, supplied by the owner): 'The roll-mode time constant, "
    "tau_R, shall be no greater than the appropriate value in table VII.' Class I: Cat A 1.0/1.4/10 s, Cat B (all "
    "classes) 1.4/3.0/10 s, Cat C 1.0/1.4/10 s (Levels 1/2/3). MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 gives the same "
    "Level 1 limits. Secondary, corroborating: NASA NTRS 19860021266 Table 5, FAA DOT 57625 Table 10, Cook, Flight "
    "Dynamics Principles. Category C in MIL-F-8785C (p.3) is takeoff, catapult takeoff, power approach, wave-off and "
    "landing; reading the rail launch and the recovery as Cat C is this package's analogy, and the floor is the Cat C "
    "1.0 s limit. Class I is taken by analogy for a 61 kg UAV. SIZE: MIL-HDBK-1797 p.523-524 finds 'no strong evidence "
    "in existing data or theory for allowing this value to increase with airplane size or mission', which supports "
    "1.0 s without scaling for a small vehicle; it does not extend the limit to UAVs, and p.836 states 'Remotely piloted "
    "vehicles are not covered.' UPPER BOUND (information): MIL-HDBK-1797 p.533 reports pilot ratings degrading when "
    f"1/tau_R exceeds {HDBK_RATCHET_INV_TAU:.0f} rad/s (roll ratcheting, in the Level 3 discussion). The airframe alone is "
    f"1/tau_R = {1.0 / ROLL_TAU_LE_S:.2f} rad/s ({'above' if ROLL_RATCHET_AIRFRAME_LE else 'below'}); the band's upper end, "
    f"the design crossover, is {WC_DESIGN_LE:.2f} rad/s ({'above' if ROLL_RATCHET_DESIGN_LE else 'below'}); only "
    f"{WC_NEED_LE:.2f}-{HDBK_RATCHET_INV_TAU:.2f} rad/s of the band sits under it. Ratcheting is a pilot-in-the-loop effect "
    "and the 26E-LE flies its roll loop without a pilot, so this is a note, not a gate. SCOPE: MIL-F-8785C is written "
    "for manned airplanes and STANAG 4671 (USAR) starts at 150 kg; the binding code for a Light UAS under 150 kg is "
    "STANAG 4703 / AEP-83 (UL.47, UL.50.2, with UL.42 and UL.46), which is qualitative, sets no time-constant limit and "
    "names launch and landing; the numbers here are an analogy that the literature (Cotting, VT 2010, ADA522745; Kim, "
    "AFIT 2016) says does not transfer directly to an autonomous UAV. CAVEAT: MIL-F-8785C puts reconnaissance in Cat A "
    "(Class I Level 1 also 1.0 s); the ISR orbit is taken as Cat B because the sensor loop, not a pilot, flies it, an "
    "argument the parent does not make. The Cat A limit equals the Cat C one, so the gate floor does not move either way.")


def ase_report():
    print()
    _hr()
    print("6. AEROSERVOELASTIC — the roll-loop ceiling at the 26E-LE's plant (the ceiling for `fcs`)")
    _hr()
    print(_wrap(f"roll inertia: mass-statement sum {I_XX_LE_PLACEHOLDER:.2f} kg m^2 (26E {sys26e.I_XX_PLACEHOLDER:.2f}), ratio "
                f"{I_XX_RATIO:.3f}; dyn's 26E figure {sys26e.DYN_I_XX:.2f} kg m^2 scaled -> {I_XX_LE:.2f} kg m^2 "
                f"(PLACEHOLDER until `dyn` is built for the EW fit)."))
    print(_wrap(f"plant at {pd.V_CRUISE_DESIGN:.2f} m/s TAS, rho {pd.RHO_ST:.3f} kg/m^3, q {Q_STATION_PA:.1f} Pa (26E "
                f"{sys26e.Q_CRUISE:.1f} Pa): L_p {L_P_LE:.1f} N m s/rad (26E {sys26e.L_P_DIM:.1f}), L_da {L_DA_LE:.1f} N m/rad "
                f"(26E {sys26e.L_DA_DIM:.1f}); roll mode tau {ROLL_TAU_LE_S:.3f} s (26E {sys26e.ROLL_TAU_S:.3f}), break "
                f"{ROLL_BREAK_LE_RAD_S:.2f} rad/s (26E {sys26e.ROLL_BREAK_RAD_S:.2f}); steady roll gain "
                f"{math.degrees(K_RIGID_LE):.0f} deg/s per rad (26E {math.degrees(sys26e.K_RIGID_DC):.0f})."))
    print(_wrap(f"structural modes, the 26E's flutter figures (frame, wing, booms and pod masses frozen): wing first bending "
                f"{sys26e.WING_F1_HZ:.2f} Hz [{sys26e.SIB_SOURCES['wing_f1']}], loaded boom {sys26e.BOOM_F1_LOADED_HZ:.2f} Hz "
                f"[{sys26e.SIB_SOURCES['boom_f1']}]; the governing mode is the {sys26e.F_STRUCT_HZ:.2f} Hz one. The "
                f"EW fit moves the roll inertia, not the modes of a frozen wing: R-SD-LE-12 and R-SD-GVT-1 stand."))
    print(f"  {'case':44s}{'wc rad/s':>10s}{'wc Hz':>8s}")
    print(f"  {'roll-control rule (' + format(sys26e.ROLL_CTRL_RULE, '.0f') + ' x break)':44s}{WC_WANT_LE:10.2f}{WC_WANT_LE / 2 / math.pi:8.2f}")
    print(f"  {'structural rule f_struct / ' + format(sys26e.XOVER_RULE, '.0f'):44s}{WC_CEILING_LE:10.2f}{WC_CEILING_LE / 2 / math.pi:8.2f}")
    for key in ("flutter", "gvt"):
        bs = BAND_SEARCH_LE[key]
        for r in bs["rows"]:
            wc = f"{r['wc']:10.2f}" if r["wc"] else f"{'none':>10s}"
            print(f"  band {key:8s} {bs['band'][0]:5.2f}-{bs['band'][1]:5.2f} Hz, notch zp {r['zp']:.1f} (grid){'':3s}{wc}"
                  f"{(r['wc'] / 2 / math.pi if r['wc'] else 0.0):8.2f}   phase cost {(-r['cost'] if r['cost'] is not None else 0.0):5.1f} deg")
        b = bs["best"]
        if b:
            print(f"  band {key:8s} {bs['band'][0]:5.2f}-{bs['band'][1]:5.2f} Hz, notch zp {b['zp']:.2f} (BEST){'':2s}{b['wc']:10.2f}"
                  f"{b['wc'] / 2 / math.pi:8.2f}   phase cost {-b['cost']:5.1f} deg")
        else:
            print(f"  band {key:8s} {bs['band'][0]:5.2f}-{bs['band'][1]:5.2f} Hz, no notch width meets the {sys26e.NOTCH_PHASE_BUDGET_DEG:.0f} deg budget")
    src = {"flutter": "flutter's band", "gvt": "the post-GVT band (R-FCS-2 gate)", None: "no band"}[BAND_PICK_SRC_LE]
    print(_wrap(f"CEILING FOR `fcs`: the band-consistent admissible crossover on {src} is {WC_MAX_OK_LE:.2f} rad/s "
                f"({WC_MAX_OK_LE / 2 / math.pi:.2f} Hz), found by a continuous search in the notch width at the "
                f"{sys26e.NOTCH_PHASE_BUDGET_DEG:.0f} deg phase budget (before the GVT the band is wider and a notch of zp "
                f"{BAND_SEARCH_LE['flutter']['best']['zp'] if BAND_SEARCH_LE['flutter']['best'] else 0.0:.2f} admits only {WC_PREGVT_LE:.2f} rad/s) (the parent's three-point grid returned {WC_GRID_PICK_LE:.2f} rad/s: "
                f"its zp 1.5 spends {-[r for r in BAND_SEARCH_LE['gvt']['rows'] if r['zp'] == 1.5][0]['cost']:.1f} deg, so the grid falls to zp 1.0, a "
                f"staircase). With the structural rule at {WC_CEILING_LE:.2f} rad/s the loop may use {WC_DESIGN_LE:.2f} rad/s "
                f"({ROLL_CEILING_HZ:.2f} Hz). The 26E: {sys26e.WC_MAX_OK:.2f} / {sys26e.WC_CEILING_RAD_S:.2f} rad/s on its break "
                f"{sys26e.ROLL_BREAK_RAD_S:.2f}. {'The wing mode is the limit and the GVT is the gate before first flight.' if BAND_PICK_SRC_LE != 'flutter' else ''}"))
    print(_wrap(f"ROLL RULE, TWO BASES. (1) The parent's roll-rate crossover rule (crossover >= {sys26e.ROLL_CTRL_RULE:.0f} x break = {WC_WANT_LE:.2f} rad/s) "
                f"is {'MET' if ROLL_RULE_MET_LE else 'NOT MET by ' + format(ROLL_TRACK_SHORT_X, '.1f') + 'x'} against the {WC_DESIGN_LE:.2f} rad/s "
                f"ceiling: it is an ASSUMED rule of thumb that sits above the structural ceiling by construction ({WC_WANT_LE:.2f} vs "
                f"{WC_CEILING_LE:.2f} rad/s on the frozen {sys26e.F_STRUCT_HZ:.2f} Hz mode), and no loop design closes it. It is kept, as a "
                f"stated shortfall, not as the gate. (2) The handling basis, MIL-F-8785C para 3.3.1.2 Level 1 Class {ROLL_CLASS_LE}, "
                f"roll-mode time constant: Category {ROLL_CAT_LE} (cruise, loiter) <= {ROLL_TAU_L1_S:.1f} s, floor {WC_NEED_B_LE:.2f} rad/s; "
                f"Category {ROLL_CAT_C_LE} (rail launch, recovery) <= {ROLL_TAU_L1_C_S:.1f} s, floor {WC_NEED_C_LE:.2f} rad/s. The gate takes the "
                f"stricter, Cat {ROLL_CAT_GATE_LE}: the airframe alone is {ROLL_TAU_LE_S:.3f} s ({'inside' if ROLL_OPEN_LEVEL1_LE else 'OUTSIDE'}), "
                f"and a crossover of {WC_NEED_LE:.2f} rad/s (equivalent lag 1/w_c) already meets the limit, so the admissible band is "
                f"{WC_NEED_LE:.2f}-{WC_DESIGN_LE:.2f} rad/s -> {'NON-EMPTY' if ROLL_BAND_OK_LE else 'EMPTY'}. `fcs` shall land inside it."))
    print(_wrap(ROLL_BASIS_TXT))
    wide = max((r for r in BAND_SEARCH_LE["gvt"]["fine"] if r["wc"]), key=lambda r: r["wc"])
    print(_wrap(f"RULE EDGE: the widest notch (zp {wide['zp']:.2f}) reaches {wide['wc']:.2f} rad/s but spends "
                f"{-wide['cost']:.1f} deg of phase at crossover against the {sys26e.NOTCH_PHASE_BUDGET_DEG:.0f} deg budget "
                f"(the 26E's rule, ASSUMED). The loop gain is nearly flat near crossover, so the crossover is an ill-conditioned "
                f"metric for this loop: a few percent of gain moves it by a rad/s or more. `fcs` takes {ROLL_CEILING_HZ:.2f} Hz as "
                f"the ceiling and the {wide['wc'] / 2 / math.pi:.2f} Hz figure as what a notch design with a larger budget could reach."))


# ───────────────────────────────────── 7. functional hazard assessment, top level
LAMBDA_PYLON_RELEASE = 1e-4   # per FH, an in-flight pylon release other than the commanded fuse — ASSUMED class figure
DELTA_AIL_RESERVE_DEG = 10.0  # deg of aileron held in reserve against a disturbance — ASSUMED
OBJ_CAT_LE = sys26e.OBJ_CAT
OBJ_HAZ_LE = sys26e.OBJ_HAZ


def lam_all_links(lams, t_fh):
    """Rate of losing every link: one path fails at its own rate; two paths, both lost within the
    same sortie with no repair, 2 l1 l2 t (the 26E's construction)."""
    if len(lams) == 1:
        return lams[0]
    return 2 * lams[0] * lams[1] * t_fh


def fha_le(link_lams, t_fh, n_cells, n_servo=sys26e.SERVO_N):
    """The 26E's fha() with the link set, the sortie length and the cell count as parameters
    (PARENT-API FINDING 8: it binds module globals). Returns rows, catastrophic sum, the sum with
    a drop-tested recovery, the recovery rate and its qualified rate."""
    L = sys26e.LAMBDA
    lam_thrust = L["ESC"] + L["motor"] + L["propeller/hub"] + L["propulsion bus/connector"]
    lam_links = lam_all_links(link_lams, t_fh)
    lam_tr = sys26e.LAMBDA_CELL_TR * n_cells * sys26e.TR_UNQUAL_FACTOR * sys26e.P_TR_PROPAGATE
    lam_rec = sys26e.P_CHUTE_FAIL / t_fh
    lam_rec_q = sys26e.P_CHUTE_FAIL_QUAL / t_fh
    lam_ctrl = L["flight controller hardware"] + n_servo * L["servo, each"]
    rows = [
        ("H1 loss of thrust", lam_thrust, "hazardous", "glide + forced recovery", lam_thrust * sys26e.P_CHUTE_FAIL),
        ("H2 loss of all links", lam_links, "hazardous", "autonomous return + recovery", lam_links * sys26e.P_AUTONOMY_FAIL),
        ("H3 pack thermal runaway", lam_tr, "catastrophic", "none in flight (barriers: R-sys-LE-12)", lam_tr),
        ("H4 gimbal failure", L["gimbal (mission)"], "minor", "mission abort", 0.0),
        ("H5 recovery failure", lam_rec, "catastrophic", "none (it IS the landing)", lam_rec),
        ("H6 loss of control (FC, servo)", lam_ctrl, "catastrophic", "parachute if commanded", lam_ctrl * sys26e.P_CHUTE_FAIL),
    ]
    cat = sum(r[4] for r in rows)
    return rows, cat, cat - lam_rec + lam_rec_q, lam_rec, lam_rec_q


M_ROLL_RELEASE_NM = sd.M_PYLON_DROP_AIR * pd.G0 * pd26e.Y_MAST_GIMBAL      # N m of roll moment at 1 g when a pylon leaves
L_AIL_RESERVE_NM = L_DA_LE * math.radians(DELTA_AIL_RESERVE_DEG)           # N m of aileron authority held in reserve
RELEASE_AUTHORITY_RATIO = L_AIL_RESERVE_NM / M_ROLL_RELEASE_NM
RELEASE_CONTROLLABLE = RELEASE_AUTHORITY_RATIO > 1.0
FHA_ROWS_LE, LAMBDA_CAT_LE, LAMBDA_CAT_QUAL_LE, LAMBDA_REC_LE, LAMBDA_REC_QUAL_LE = fha_le(
    (LAMBDA_C2,), T_SORTIE_LE_H, PACK["n"])
FHA_ROWS_LE[1] = ("H2 loss of C2, the only link",) + FHA_ROWS_LE[1][1:]
_H7 = ("H7 pylon release in flight", LAMBDA_PYLON_RELEASE, "major" if RELEASE_CONTROLLABLE else "catastrophic",
       "controllable on the aileron reserve" if RELEASE_CONTROLLABLE else "none",
       0.0 if RELEASE_CONTROLLABLE else LAMBDA_PYLON_RELEASE * sys26e.P_CHUTE_FAIL)
FHA_ROWS_LE.append(_H7)
LAMBDA_CAT_LE += _H7[4]
LAMBDA_CAT_QUAL_LE += _H7[4]
GLIDE_LE_KM = pd26e.glide(m=MTOW, h_agl=H_STATION_AGL)[1] / 1000.0
V_IMPACT_LE = sd.V_D
KE_IMPACT_LE_KJ = 0.5 * MTOW * V_IMPACT_LE ** 2 / 1000
TR_HEAT_PACK_MJ = E_NOM_LE_WH * sys26e.TR_HEAT_KJ_PER_WH / 1000
TR_HEAT_NOSE_MJ = pd.NOSE_MODULE["E_nom"] * sys26e.TR_HEAT_KJ_PER_WH / 1000
TR_HEAT_CELL_KJ = CELL["Wh"] * sys26e.TR_HEAT_KJ_PER_WH
D_NOSE_TRAY_M = math.dist(STATIONS_LE["fwd_mod"], STATIONS_LE["tray"])
D_NOSE_MAIN_M = math.dist(STATIONS_LE["fwd_mod"], STATIONS_LE["pack"])
LAMBDA_NOSE_TR = sys26e.LAMBDA_CELL_TR * pd.NOSE_MODULE["n"] * sys26e.TR_UNQUAL_FACTOR * sys26e.P_TR_PROPAGATE


def fha_report():
    print()
    _hr()
    print("7. FUNCTIONAL HAZARD ASSESSMENT — top level, stated rates against a stated objective")
    _hr()
    print(f"  objectives (JARUS AMC RPAS.1309 issue 2, light class, the 26E's ASSUMED): catastrophic {OBJ_CAT_LE:.0e}, "
          f"hazardous {OBJ_HAZ_LE:.0e} per FH; sortie {T_SORTIE_LE_H:.2f} FH (26E {sys26e.T_SORTIE_FH:.2f})")
    print(f"  {'hazard':34s}{'rate /FH':>10s}  {'class':14s}{'mitigation':38s}{'cat /FH':>10s}{'26E cat':>10s}")
    for i, (name, lam, cls, mit, cat) in enumerate(FHA_ROWS_LE):
        c26 = f"{sys26e.FHA_ROWS[i][4]:10.1e}" if i < len(sys26e.FHA_ROWS) else f"{'-':>10s}"
        print(f"  {name:34s}{lam:10.1e}  {cls:14s}{mit:38s}{cat:10.1e}{c26}")
    print(f"  {'SUM catastrophic':34s}{'':10s}  {'':14s}{'':38s}{LAMBDA_CAT_LE:10.1e}{sys26e.LAMBDA_CAT:10.1e}  vs "
          f"{OBJ_CAT_LE:.0e} -> {'MET' if LAMBDA_CAT_LE <= OBJ_CAT_LE else 'FAILED by ' + format(LAMBDA_CAT_LE / OBJ_CAT_LE, '.0f') + 'x'}")
    print(f"  with a drop-tested recovery at {sys26e.P_CHUTE_FAIL_QUAL:.0e}/deployment: {LAMBDA_CAT_QUAL_LE:.1e} /FH -> "
          f"{'MET' if LAMBDA_CAT_QUAL_LE <= OBJ_CAT_LE else 'STILL FAILED by ' + format(LAMBDA_CAT_QUAL_LE / OBJ_CAT_LE, '.0f') + 'x'}")
    print(_wrap(f"The recovery system is demanded on every flight: {LAMBDA_REC_LE:.1e}/FH now, {LAMBDA_REC_QUAL_LE:.1e} after "
                f"qualification (a {T_SORTIE_LE_H:.2f} h sortie against the 26E's {sys26e.T_SORTIE_FH:.2f} h). The objective "
                f"is out of reach of this architecture exactly as it was for the 26E; the honest objective is a ground-risk "
                f"one (SORA), which `ops` owns."))
    print(_wrap(f"H1 loss of thrust: glide {GLIDE_LE_KM:.1f} km from {H_STATION_AGL:,.0f} m AGL at {MTOW:.2f} kg "
                f"(26E from {pd26e.H_AGL_DESIGN:,.0f} m: {sys26e.GLIDE_KM:.1f} km), so a recovery point beyond that is "
                f"not reachable; the station sits {pd.TRANSIT_KM:.0f} km from the launch site."))
    print(_wrap(f"H2 loss of C2: no Starlink fallback. The rate is the link's own {LAMBDA_C2:.0e}/FH, "
                f"{FHA_ROWS_LE[1][1] / sys26e.FHA_ROWS[1][1]:.0f}x the 26E's {sys26e.FHA_ROWS[1][1]:.1e}/FH for losing both; its "
                f"catastrophic contribution {FHA_ROWS_LE[1][4]:.1e}/FH is {FHA_ROWS_LE[1][4] / OBJ_CAT_LE:.0f}x the {OBJ_CAT_LE:.0e} objective "
                f"on its own (the 26E's {sys26e.FHA_ROWS[1][4]:.1e}) and {FHA_ROWS_LE[1][4] / LAMBDA_CAT_LE:.1%} of the sum. The autonomy that makes it that small is a "
                f"stated {sys26e.P_AUTONOMY_FAIL:.0e} failure probability with no demonstration yet (R-sys-LE-9)."))
    print(_wrap(f"H3 pack thermal runaway: {PACK['n']} cells ({pd.NOSE_MODULE['n']} forward, {pd26e.PACK['n']} main) store "
                f"{E_NOM_LE_WH / 1000:.2f} kWh; a full runaway releases {TR_HEAT_PACK_MJ:.0f} MJ at "
                f"{sys26e.TR_HEAT_KJ_PER_WH:.0f} kJ/Wh, the forward module alone {TR_HEAT_NOSE_MJ:.1f} MJ, one cell "
                f"{TR_HEAT_CELL_KJ:.0f} kJ. Rate {FHA_ROWS_LE[2][1]:.1e}/FH ({PACK['n']} cells at {sys26e.LAMBDA_CELL_TR:.0e} "
                f"x {sys26e.TR_UNQUAL_FACTOR:.0f} unqualified x {sys26e.P_TR_PROPAGATE:.1f}; 26E {sys26e.FHA_ROWS[2][1]:.1e}), "
                f"{'inside' if FHA_ROWS_LE[2][1] <= OBJ_CAT_LE else 'ABOVE'} the objective on its own."))
    print(_wrap(f"PROPAGATION PATH: the forward module is {D_NOSE_TRAY_M * 1000:.0f} mm (centroid to centroid) from the SDR "
                f"tray in the same well and {D_NOSE_MAIN_M * 1000:.0f} mm forward of the main module. A runaway in the forward "
                f"module ({LAMBDA_NOSE_TR:.1e}/FH) reaches the tray first: it takes out the C2 chain that lives in the "
                f"core, so the one link and the pack event fail together, and the lost-link contingency of H2 is not "
                f"available. The tray cannot be treated as an independent path; R-sys-LE-12 puts a barrier and a vent "
                f"between the module and the tray and between the two modules."))
    print(_wrap(f"H7 pylon release: a pylon with its pod ({sd.M_PYLON_DROP_AIR:.2f} kg at {pd26e.Y_MAST_GIMBAL:.2f} m) leaving "
                f"in flight is {M_ROLL_RELEASE_NM:.1f} N m of roll moment at 1 g; the aileron held at "
                f"{DELTA_AIL_RESERVE_DEG:.0f} deg gives {L_AIL_RESERVE_NM:.0f} N m: {RELEASE_AUTHORITY_RATIO:.0f}x, "
                f"{'controllable' if RELEASE_CONTROLLABLE else 'NOT controllable'} (the structural side of the fuse is "
                f"R-SD-LE-3's {sd.FUSE_LO:.0f}-{sd.FUSE_HI:.0f} N band)."))
    print(f"  ground impact: {KE_IMPACT_LE_KJ:.0f} kJ at V_D {V_IMPACT_LE:.1f} m/s; the airframe is {MTOW:.1f} kg")


# ───────────────────────────────────────────────────── 8. the requirements matrix
# (id, owner, status, statement). Vocabulary is the 26E's. The 26E's R-PD-* and R-SD-* that
# still apply to a common part stand; those that belonged to the turret, the cooled MWIR or the
# Starlink are retired; the 26E's R-SYS-* are superseded by R-sys-LE-*; layer 1's R-LE-*, layer 2's
# R-SD-LE-* and this module's R-sys-LE-* are added.
S_COMP, S_ANA, S_OPEN, S_NC, S_NR = sys26e.S_COMP, sys26e.S_ANA, sys26e.S_OPEN, sys26e.S_NC, sys26e.S_NR
S_RET = "retired"
RETIRED_26E = {
    "R-PD-SL-T": "the Starlink terminal is removed",
    "R-PD-GIMBAL-G": "the cooled-MWIR turret is removed",
    "R-PD-TURRET": "the turret C_D build-up is removed (the closed well is flush, R-LE-PANEL)",
    "R-PD-MWIR": "no MWIR sensor on the 26E-LE",
    "R-SD-GIMBAL-LAND": "no proud ball: recovery with a closed well (R-SD-LE-10)",
}
SUPERSEDED_SYS = {
    "R-SYS-1": S_RET + ": Starlink thermal", "R-SYS-7": S_RET + ": Starlink cone and bank",
    "R-SYS-8": S_RET + ": Starlink uplink", "R-SYS-2": "R-sys-LE-1", "R-SYS-3": "R-sys-LE-4",
    "R-SYS-4": "R-sys-LE-4", "R-SYS-5": "R-sys-LE-4", "R-SYS-6": "R-sys-LE-5", "R-SYS-9": "R-sys-LE-10",
    "R-SYS-10": "R-sys-LE-12", "R-SYS-11": "R-sys-LE-11", "R-SYS-12": "R-sys-LE-9",
    "R-SYS-13": "R-sys-LE-11", "R-SYS-14": "R-sys-LE-3", "R-SYS-15": "R-sys-LE-6", "R-SYS-16": "R-sys-LE-3",
}
LE_NOTE = {
    "R-PD-MASS": f"MTOW {MTOW:.2f} kg (26E {pd26e.MTOW:.2f}); layer-3 rows replace layer-1 estimates one by one",
    "R-PD-VC": f"cruise {pd.V_CRUISE_DESIGN:.2f} m/s TAS at the station ({pd.V_CRUISE_EAS:.2f} EAS); V-n rebuilt (sd)",
    "R-PD-CG": f"R-LE-CG: four forward strings close the aft margin ({pd.SM_AFT:.3f} of MAC)",
    "R-PD-VOL": f"the forward module holds {pd.NOSE_MODULE['P']} of the {pd.NOSE_P_MAX_VOLUME} strings the well takes in one layer",
    "R-PD-PACK-T": "film interface covers both modules: the forward module has its own thermistors and film",
    "R-SD-XWIND": f"fins hold {sd.XWIND_LIMIT:.1f} m/s (sd) against the launch crosswind",
    "R-SD-FLUT-1": f"V_flutter >= 1.2 V_D = {1.2 * sd.V_D:.1f} m/s EAS, mast pods as 0.60 kg (R-SD-LE-12)",
}
_SD_LE_OWNER = {1: "sd/lam", 2: "lam", 3: "lam/sd", 4: "lam/rec", 5: "install/lam", 6: "ops/install", 7: "lam/rec",
                8: "prop/fcs", 9: "dyn/fcs", 10: "rec", 11: "fcs/ops", 12: "flutter"}
_SD_LE_STATUS = {1: S_COMP, 2: S_OPEN, 3: S_OPEN, 4: S_OPEN, 5: S_ANA, 6: S_OPEN, 7: S_OPEN, 8: S_ANA, 9: S_ANA,
                 10: S_OPEN, 11: S_OPEN, 12: S_OPEN}
PD_TEXT = (pd.__doc__ or "") + " ".join((getattr(f, "__doc__", "") or "") for f in vars(pd).values()
                                         if callable(f) and getattr(f, "__module__", "") == pd.__name__)
LE_L1_IDS = ("R-LE-CG", "R-LE-E", "R-LE-PAGES", "R-LE-PANEL")
LE_L1_FOUND = [i for i in LE_L1_IDS if i in PD_TEXT]
LE_L1_ROWS = [
    ("R-LE-CG", "pd/mass", S_COMP if pd.CLOSED_BY_STRINGS_ALONE else S_OPEN,
     f"{pd.DP_NOSE} forward strings close the balance: aft margin {pd.SM_AFT:.3f} of MAC against the gate {pd.SM_GATE:.3f}"),
    ("R-LE-E", "pd/sys", S_ANA, f"endurance {pd.T_ONSTATION:.2f} h is a result of the closure; at this module's hotel {T_ONSTATION_SYS_H:.2f} h"),
    ("R-LE-PAGES", "pd", S_OPEN, "the F.7LE, F.7A and F.3 pages change as layer 1 lists; this module adds the figures of its findings"),
    ("R-LE-PANEL", "loft/lam", S_OPEN, "the closed well is faired flush into the OML; the belly C2 element sits in the panel"),
]


def _short(text, n=150):
    """First sentence of a layer-2 requirement, cut at a word boundary."""
    t = text.split(". ")[0]
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0] + " (see sd)"


SD_LE_ROWS = [(rid, _SD_LE_OWNER[i + 1], _SD_LE_STATUS[i + 1], _short(text))
              for i, (rid, text) in enumerate(sd.REQUIREMENTS)]
SYS_LE_ROWS = [
    ("R-sys-LE-1", "sys/pay", S_OPEN,
     f"station hotel at the pack on the bench, payload on its stated loads: EMCON-0 <= {HOTEL_MODE_W[MODE_SILENT] * 1.05:.0f} W, "
     f"EMCON-2 <= {HOTEL_SYS_W * 1.05:.0f} W, EMCON-3 <= {HOTEL_SURGE_SYS_W * 1.05:.0f} W (+5%); layer 1 takes {HOTEL_SYS_W:.1f} W "
     f"for {pd.HOTEL_W:.1f} W (pd.mission(hotel=...), {T_ONSTATION_DELTA_MIN:+.1f} min)"),
    ("R-sys-LE-2", "pay/install", S_OPEN,
     f"nose bus: raw {V_BUS_LOW_LOADED_V:.1f}-{V_BUS_MAX_LE:.1f} V at the tray, 24 V within {sys26e.DROP_LIMIT_POWER:.0%} at the pylon at "
     f"burst; fuses {NOSE_BUS['fuse_a']['tray']:.0f} A tray, {NOSE_BUS['fuse_a']['pylon_L']:.0f} A pylon, "
     f"{NOSE_BUS['fuse_a']['dom']:.0f} A dorsal; soft start so a mode step ({NOSE_STEP_A:.1f} A) stays inside pay's inrush limit"),
    ("R-sys-LE-3", "sys/mass", S_ANA,
     f"harness: added runs {HARNESS_ADDED_KG:.3f} kg (layer 1 {pd.M_HARNESS_DELTA:.2f}), removed {HARNESS_REMOVED_KG:.3f} kg, "
     f"net {HARNESS_DELTA_NET_KG:+.3f} kg; the built loom within {sys26e.HARNESS_TOL_FRAC:.0%} of {HARNESS_LE_KG:.3f} kg"),
    ("R-sys-LE-4", "install/sys", S_OPEN,
     f"forward module on its own sense: join at <= {DV_JOIN_REQ_V:.2f} V ({SOC_JOIN_REQ_PCT:.1f}% SOC) open-circuit difference, "
     f"join cable <= {R_NOSE_LINK * 1000:.0f} mOhm, active balancing >= {sys26e.BAL_ACTIVE_A:.1f} A, IR-compensated cut at "
     f"{sys26e.V_CELL_CUT_SOFT:.1f} V, SOC error <= 3% at recovery"),
    ("R-sys-LE-5", "sys/ops", S_OPEN,
     f"charge: {T_CHARGE_CELL_H:.2f} h at the cell limit ({CHARGE_LE_CELL['I']:.0f} A), {T_CHARGE_FIELD_H:.1f} h on "
     f"{sys26e.CHARGER_P_W / 1000:.1f} kW; pd.T_RECHARGE_H {pd.T_RECHARGE_H:.1f} h is a swap; {PACKS_SWAP} packs and "
     f"{CHARGERS_SWAP} chargers for {FLEET_SYS_SWAP['n']} airframes; no charge below +{sys26e.T_CHARGE_MIN_C:.0f} C"),
    ("R-sys-LE-6", "sys/ops", S_OPEN,
     f"C2 link: >= {sys26e.FADE_MARGIN_DB:.0f} dB at {pd.LINK_RANGE_KM:.0f} km over 360 deg of azimuth and +/-"
     f"{sys26e.ORBIT_BANK_DEG:.0f} deg of bank with the payload in EMCON-3 (Friis {C2_MARGIN_50_DB:+.1f} dB; the "
     f"ledger's {pd.LINK_MARGIN_DB_LEDGER:.2f} dB the floor); belly element in the closure panel"),
    ("R-sys-LE-7", "sys/pay", S_OPEN,
     f"coexistence: GNSS port rejection >= {RX_PROTECTION['gnss']['rejection_db']:.0f} dB and C2 port >= "
     f"{RX_PROTECTION['c2']['rejection_db']:.0f} dB out of band; emitter out-of-band level <= "
     f"{RX_PROTECTION['gnss']['spur_limit_dbm']:.0f} dBm at the GNSS port and {RX_PROTECTION['c2']['spur_limit_dbm']:.0f} dBm at "
     f"the C2 port; a payload carrier near {C2_BAND_HZ / 1e6:.0f} MHz is excluded by the frequency plan"),
    ("R-sys-LE-8", "pay/sys", S_OPEN,
     f"EMCON-0 is a hardware line: asserted, the 24 V cluster rail is open at the tray, leakage <= {EMCON0_LEAK_MAX_MA:.1f} mA at "
     f"each pylon connector; the shoe holds TX inhibit until separation"),
    ("R-sys-LE-9", "fcs/ops", S_OPEN,
     f"loss of C2 (the only link, {LAMBDA_C2:.0e}/FH): autonomous return to the recovery point inside the "
     f"{GLIDE_LE_KM:.0f} km glide radius, failure probability <= {sys26e.P_AUTONOMY_FAIL:.0e}, demonstrated in HIL and one live flight"),
    ("R-sys-LE-10", "fcs/flutter", S_OPEN,
     f"roll loop crossover in {WC_NEED_LE:.2f}-{WC_DESIGN_LE:.2f} rad/s ({WC_NEED_LE / 2 / math.pi:.2f}-{ROLL_CEILING_HZ:.2f} Hz): the floor "
     f"is MIL-F-8785C para 3.3.1.2 Level 1 Class {ROLL_CLASS_LE} Cat {ROLL_CAT_GATE_LE} for rail launch and recovery (roll-mode lag "
     f"<= {ROLL_TAU_L1_GATE_S:.1f} s; Cat {ROLL_CAT_LE} cruise/loiter <= {ROLL_TAU_L1_S:.1f} s, floor {WC_NEED_B_LE:.2f} rad/s), applied by "
     f"analogy: the binding code below 150 kg is STANAG 4703 / AEP-83 UL.47 and UL.50.2, qualitative, with no time-constant "
     f"limit; the ceiling the {sys26e.F_STRUCT_HZ:.2f} Hz "
     f"mode and the notch phase budget; |L| <= -{sys26e.GM_STRUCT_DB:.0f} dB at every GVT-measured mode, PM >= "
     f"{sys26e.PM_RIGID_DEG:.0f} deg, GM >= {sys26e.GM_RIGID_DB:.0f} dB. The parent's roll-rate crossover rule asks {WC_WANT_LE:.1f} rad/s "
     f"and is not met by {ROLL_TRACK_SHORT_X:.1f}x on any loop this wing allows (informational)"),
    ("R-sys-LE-11", "ops/rec", S_NC,
     f"catastrophic rate {LAMBDA_CAT_LE:.1e}/FH vs {OBJ_CAT_LE:.0e}; recovery <= {sys26e.P_CHUTE_FAIL:.0e}/deployment "
     f"({sys26e.drop_tests_for(sys26e.P_CHUTE_FAIL)} failure-free drops at 90%); a SORA ground-risk case replaces the 1309 number"),
    ("R-sys-LE-12", "install/sys", S_OPEN,
     f"thermal barrier: a single-cell runaway in the forward module shall not propagate to the SDR tray "
     f"({D_NOSE_TRAY_M * 1000:.0f} mm) or the main module ({D_NOSE_MAIN_M * 1000:.0f} mm) in a nail test; vent sized for "
     f"{pd.NOSE_MODULE['n']} cells; the tray's C2 chain stays up through the nail test"),
]
STAND_26E_ROWS = []
for _rid, _own, _st, _txt in sys26e.REQUIREMENTS:
    if not _rid.startswith(("R-PD-", "R-SD-")) or _rid in RETIRED_26E:
        continue
    STAND_26E_ROWS.append((_rid, _own, _st, "common part, stands; " + LE_NOTE.get(_rid, "no change on the 26E-LE")))
RETIRED_ROWS = [(rid, "-", S_RET, why) for rid, why in sorted(RETIRED_26E.items())]
REQUIREMENTS = STAND_26E_ROWS + LE_L1_ROWS + SD_LE_ROWS + SYS_LE_ROWS
REQ_IDS = [r[0] for r in REQUIREMENTS]
REQ_COUNT_LE = len(REQUIREMENTS)
REQ_COUNT_26E = len(sys26e.REQUIREMENTS)
REQ_STATUS_LE = {k: sum(1 for r in REQUIREMENTS if r[2] == k) for k in (S_COMP, S_ANA, S_OPEN, S_NC, S_NR)}


def matrix_report():
    print()
    _hr()
    print("8. REQUIREMENTS-COMPLIANCE MATRIX — the 26E's that stand, layer 1-2's R-LE and R-SD-LE, and R-sys-LE")
    _hr()
    print(f"  {'id':14s}{'owner':14s}{'status':16s}")
    for rid, owner, status, stmt in REQUIREMENTS:
        print(f"  {rid:14s}{owner:14s}{status:16s}")
        print(_wrap(stmt, indent="      ", hang="      "))
    print(f"  RETIRED with the turret, the MWIR and the Starlink ({len(RETIRED_ROWS)}):")
    for rid, _o, _st, why in RETIRED_ROWS:
        print(_wrap(f"{rid}: {why}", indent="    ", hang="      "))
    print(_wrap(f"the 26E's R-SYS-* ({sum(1 for r in sys26e.REQUIREMENTS if r[0].startswith('R-SYS-'))}) are superseded: "
                + "; ".join(f"{k} -> {v}" for k, v in SUPERSEDED_SYS.items()), indent="  ", hang="     "))
    print(f"  COUNT: {REQ_COUNT_LE} requirements stand or are added (26E: {REQ_COUNT_26E}) — "
          + ", ".join(f"{k} {v}" for k, v in REQ_STATUS_LE.items()))
    print(f"  of which the 26E's common parts {len(STAND_26E_ROWS)}, layer 1 R-LE {len(LE_L1_ROWS)}, layer 2 R-SD-LE "
          f"{len(SD_LE_ROWS)}, this file {len(SYS_LE_ROWS)}; retired {len(RETIRED_ROWS)}, superseded {len(SUPERSEDED_SYS)}")


# ────────────────────────────────────────────────────────── DELTA AGAINST THE 26E
# (quantity, value_26e, value_26ele, cause): the 26E column is read live from the parent.
DELTA_ROWS = [
    ("station hotel EMCON-0 silent, W at the pack (26E: steady station, Starlink on)",
     sys26e.HOTEL_STATION_W, HOTEL_MODE_W[MODE_SILENT], "no Starlink or cryocooler; the payload receives and the core runs"),
    ("station hotel EMCON-1, W at the pack (26E: steady station)",
     sys26e.HOTEL_STATION_W, HOTEL_MODE_W[MODE_MIN], "one gimbal steers, the low-power transmit at its small duty"),
    ("station hotel EMCON-2 design, W at the pack (26E: relay-active)",
     sys26e.HOTEL_STATION_RELAY_W, HOTEL_SYS_W, "four masts at the EMCON-2 duty and both gimbals steer; payload on 24 V and 12 V rails"),
    ("station hotel EMCON-2 all six, W at the pack (26E: relay-active)",
     sys26e.HOTEL_STATION_RELAY_W, HOTEL_MODE_W[MODE_SIX], "all six masts at the EMCON-2 duty"),
    ("station hotel EMCON-3 surge, W at the pack (26E: EW-active on the dome)",
     sys26e.HOTEL_STATION_EW_W, HOTEL_SURGE_SYS_W, "all seven at the surge duty for the surge dwell"),
    ("station hotel, cold corner EMCON-2, W at the pack (26E: with the bare-fairing heater)",
     sys26e.HOTEL_STATION_COLD_SL_W, HOTEL_SYS_COLD_W, "cluster heaters 12 W replace the Starlink fairing heater"),
    ("hotel figure layer 1 carries, W (pd.HOTEL_W)",
     pd26e.HOTEL_W, pd.HOTEL_W, "layer 1's payload swap; this module's build-up is the EMCON-2 row above"),
    ("on-station time at the design hotel, h (26E at 3,200 m AGL)",
     sys26e.ENDURANCE_SYS[0], T_ONSTATION_SYS_H, "the lower station, the larger pack, the corrected hotel (layer 1: pd.T_ONSTATION)"),
    ("sortie hotel energy, Wh (all six phases)",
     sys26e.E_HOTEL_SORTIE_WH, E_HOTEL_SORTIE_LE_WH, "no cool-down on the ground; a longer station"),
    ("pack cells", float(pd26e.PACK["n"]), float(PACK["n"]), "four forward strings, 12S22P"),
    ("cell current at cruise, A", sys26e.I_CRUISE_CELL_A, I_CRUISE_CELL_LE_A, "more strings share the current"),
    ("harness mass, kg (whole loom, same rules)", sys26e.HARNESS_MASS_KG, HARNESS_LE_KG,
     "coax to the masts and the dome, tray feeds, forward-module link; Starlink and turret runs out"),
    ("field charge time on 1.5 kW, h", sys26e.CHARGE["t"], T_CHARGE_FIELD_H, f"{E_USABLE_LE_WH:,.0f} Wh against {sys26e.E_USABLE_WH:,.0f} Wh"),
    ("generator fuel per sortie, L", sys26e.CHARGE["fuel"], FUEL_PER_SORTIE_L, "same cause"),
    ("aircraft links (count)", float(len(LINK_PATHS_26E)), float(len(LINK_PATHS_LE)), "Starlink removed; one path"),
    ("C2 margin at the layer-1 range, dB", sys26e.c2_budget(D_LINK_M)[1], C2_MARGIN_50_DB, "half the transmit power (pd.LINK_TX_RF_W against the 26E's)"),
    ("C2 range at the 10 dB fade rule, km", sys26e.C2_RANGE_M / 1000.0, C2_RANGE_FADE_M / 1000.0, "less transmit power, and the horizon from a lower station"),
    ("radio horizon to a 10 m mast, km", sys26e.D_HORIZON_GCS / 1000.0, C2_HORIZON_M / 1000.0, "a lower station"),
    ("roll-mode break, rad/s", sys26e.ROLL_BREAK_RAD_S, ROLL_BREAK_LE_RAD_S, "denser air, lower speed"),
    ("roll-loop crossover ceiling, rad/s", sys26e.WC_MAX_OK, WC_MAX_OK_LE, "same wing mode, notch width searched continuously at the phase budget"),
    ("loss of thrust glide, km", sys26e.GLIDE_KM, GLIDE_LE_KM, "from the lower station"),
    ("loss of all links, /FH", sys26e.FHA_ROWS[1][1], FHA_ROWS_LE[1][1], "one path: its own rate"),
    ("FHA catastrophic sum, /FH", sys26e.LAMBDA_CAT, LAMBDA_CAT_LE, "H2 up by the loss of the second path; the recovery demand spread over a longer sortie"),
    ("requirements in the matrix", float(REQ_COUNT_26E), float(REQ_COUNT_LE), f"{len(RETIRED_ROWS)} retired, {len(SUPERSEDED_SYS)} R-SYS superseded, "
     f"{len(LE_L1_ROWS) + len(SD_LE_ROWS) + len(SYS_LE_ROWS)} added"),
]


def delta_report():
    print()
    _hr()
    print("DELTA AGAINST THE 26E (the 26E column is read live from fischer26e_sys and its parents)")
    _hr()
    print(f"  {'quantity':76s}{'26E':>10s}{'26E-LE':>10s}")
    for q, a, b, cause in DELTA_ROWS:
        print(f"  {q[:76]:76s}{a:10.4g}{b:10.4g}")
        print(_wrap(f"cause: {cause}", indent="      ", hang="        "))


# ──────────────────────────────────────────── PARENT-API FINDINGS and UPSTREAM FINDINGS
PARENT_API_FINDINGS = [
    ("fischer26e_sys.py", "phase_load", "binds LOAD_BY_KEY (the 26E's item table)",
     "phase_load_le(assign, table): same arithmetic, table a parameter; identity at every 26E phase"),
    ("fischer26e_sys.py", "size_run, run_length", "bind STATIONS and COAX_KG_M",
     "size_run_le / run_length_le with the station table and the coax class as parameters; identity on every 26E run"),
    ("fischer26e_sys.py", "charge_case, balance_time_h, soc_error", "bind the 18P pack's group capacity, E_USABLE_WH, "
     "pd.MISSION", "charge_case_le, balance_time_le_h, soc_error_le with the pack and the sortie as parameters"),
    ("fischer26ele_pd.py", "fleet_rotation", "binds pd.MISSION['t_climb'] and pd.T_RECHARGE_H",
     "fleet_le with the climb time and the turn-round as parameters; identity at layer 1's inputs"),
    ("fischer26e_sys.py", "c2_budget, range_at_margin", "bind P_C2_TX_DBM",
     "c2_budget_le, range_at_margin_le with the transmit power as a parameter; identity at the 26E's 1 W"),
    ("fischer26e_sys.py", "roll_inertia", "binds pd26e.MASS_ITEMS",
     "roll_inertia_le(items); identity on the 26E's mass items"),
    ("fischer26e_sys.py", "loop, band_crossover, band_search", "bind K_RIGID_DC, ROLL_BREAK_RAD_S, WING_F1_HZ",
     "loop_p, band_crossover_p, band_search_p with the plant as a parameter; identity at the 26E's plant"),
    ("fischer26e_sys.py", "fha", "binds module globals (links, sortie, cell count)",
     "fha_le(link_lams, t_fh, n_cells); identity at the 26E's inputs"),
]
UPSTREAM_FINDINGS = [
    ("pd.HOTEL_W / pd.hotel_w", f"{pd.HOTEL_W:.1f} W at EMCON-2", f"{HOTEL_SYS_W:.1f} W "
     f"(bracket {HOTEL_SYS_RF26E_W:.1f} to {HOTEL_SYS_W:.1f} W with the RF-suite row at the 26E's own sys figure)"),
    ("pd.T_RECHARGE_H", f"{pd.T_RECHARGE_H:.1f} h", f"{T_CHARGE_CELL_H:.2f} h to charge in place at the cell limit: a swap time"),
    ("pd.M_HARNESS_DELTA", f"{pd.M_HARNESS_DELTA:.3f} kg", f"{HARNESS_ADDED_KG:.3f} kg added, {HARNESS_REMOVED_KG:.3f} kg "
     f"removed, net {HARNESS_DELTA_NET_KG:+.3f} kg"),
    ("pd.LINK_MARGIN_DB_LEDGER", f"{pd.LINK_MARGIN_DB_LEDGER:.2f} dB at {pd.LINK_RANGE_KM:.0f} km",
     f"{C2_MARGIN_50_DB:.2f} dB (Friis, {C2_BAND_HZ / 1e6:.0f} MHz)"),
]


def findings_report():
    print()
    _hr()
    print("PARENT-API FINDING — functions that bind module constants, rebuilt as wrappers")
    _hr()
    for i, (f, fn, binds, did) in enumerate(PARENT_API_FINDINGS, 1):
        print(_wrap(f"{i}. {f} {fn}: {binds}. Did: {did}.", indent="  ", hang="     "))
    print()
    _hr()
    print("UPSTREAM FINDING — numbers layers 1-2 publish that this module contradicts")
    _hr()
    for i, (sym, a, b) in enumerate(UPSTREAM_FINDINGS, 1):
        print(_wrap(f"{i}. {sym}: {a} against {b}.", indent="  ", hang="     "))
    rf26 = RF_SUITE_26E_SYS_W
    print(_wrap(f"5. the RF-suite hotel row: pd.HOTEL_BASE_ITEMS carries {RF_SUITE_W:.0f} W for 'mast-gimbal RF suite, "
                f"receive/relay steady'; the 26E's own `sys` builds the same item as two pods x (receive + steering) = "
                f"{rf26:.0f} W. With {rf26:.0f} W the EMCON-2 hotel is {HOTEL_SYS_RF26E_W:.1f} W ({HOTEL_SYS_RF26E_W - pd.HOTEL_W:+.1f} W "
                f"against layer 1, on station {MISSION_SYS_RF26E['t']:.2f} h); and layer 1's cluster term already carries "
                f"{pd.P_GIMBAL_SERVO_W:.0f} W per gimbal of steering, so the steering may be counted twice in the "
                f"{RF_SUITE_W:.0f} W row. The build-up is {HOTEL_SYS_W:.1f} W on layer 1's row as stated and the bracket is the "
                f"honest answer until `pay` replaces the row with a measurement; `ops` and `mass` should carry the "
                f"upper figure.", indent="  ", hang="     "))


# ──────────────────────────────────────────────────────────────────────── self-check
def selfcheck(verbose=True):
    """Internal consistency, limiting cases, and the derivative identity: with the 26E's own
    inputs every wrapper in this file reproduces the 26E's published figure."""
    n = 0

    def ok(cond, msg):
        nonlocal n
        assert cond, "selfcheck FAILED: " + msg
        n += 1

    def close(a, b, tol, msg):
        ok(abs(a - b) <= tol * max(1.0, abs(b)), f"{msg}: {a!r} vs {b!r}")

    # ── the derivative identity, wrapper by wrapper
    ok(MTOW == pd.MTOW, "MTOW is layer 1's")
    ok(abs(sum(r[1] for r in pd.MASS_ITEMS) - MTOW) < 1e-9, "MTOW is the mass-item sum")
    for name, _t, assign in sys26e.PHASES:
        close(phase_load_le(assign, sys26e.LOAD_BY_KEY)["total"], sys26e.PHASE_LOADS[name]["total"], 1e-12,
              f"phase_load_le at the 26E's items, phase {name}")
    close(phase_load_le(sys26e.PHASES[3][2], sys26e.LOAD_BY_KEY)["total"], sys26e.HOTEL_STATION_W, 1e-12,
          "26E station load reproduced")
    for row in sys26e.HARNESS_RUNS:
        name, a, b, kind, I, V, n_pwr, n_sig, n_coax = row
        close(size_run_le(name, a, b, kind, I, V, n_pwr, n_sig, n_coax, sys26e.STATIONS)["m"],
              sys26e.size_run(*row)["m"], 1e-12, f"size_run_le at the 26E's stations, run {name}")
    for P in (sys26e.CHARGER_P_W, sys26e.CHARGER_P_BIG_W):
        a, b = charge_case_le(P, pd26e.PACK, sys26e.E_USABLE_WH), sys26e.charge_case(P)
        for k in ("I", "t", "E_ac", "fuel"):
            close(a[k], b[k], 1e-12, f"charge_case_le at the 18P pack, {k}")
    close(balance_time_le_h(sys26e.BAL_ACTIVE_A, sys26e.GROUP_AH), sys26e.balance_time_h(sys26e.BAL_ACTIVE_A), 1e-12,
          "balance time at the 18P group")
    soc26 = soc_error_le(pd26e.MISSION["E_use"], (sys26e.T_CLIMB_S + sys26e.T_STATION_S + sys26e.T_DESCENT_S) / S_PER_H,
                         sys26e.GROUP_AH)
    for k in ("ah", "cc", "v_low", "v_mid"):
        close(soc26[k], sys26e.SOC[k], 1e-12, f"soc_error_le at the 26E's sortie, {k}")
    f26 = fleet_le(pd.T_ONSTATION, pd.MISSION["t_climb"], pd.T_RECHARGE_H)
    ok(f26["n"] == pd.FLEET["n"] and abs(f26["cycle"] - pd.FLEET["cycle"]) < 1e-12, "fleet_le reproduces pd.FLEET")
    for d in (1e3, 5e4, 2e5):
        a, b = c2_budget_le(d, sys26e.P_C2_TX_DBM), sys26e.c2_budget(d)
        close(a[0], b[0], 1e-12, "c2_budget_le at the 26E's 1 W, rx")
        close(a[1], b[1], 1e-12, "c2_budget_le at the 26E's 1 W, margin")
    close(range_at_margin_le(sys26e.FADE_MARGIN_DB, sys26e.P_C2_TX_DBM), sys26e.range_at_margin(sys26e.FADE_MARGIN_DB),
          1e-9, "range_at_margin_le at the 26E's power")
    close(roll_inertia_le(pd26e.MASS_ITEMS), sys26e.I_XX_PLACEHOLDER, 1e-12, "roll_inertia_le on the 26E's mass items")
    for s_ in (0.5j, 3.0j, 1j * 2 * math.pi * sys26e.WING_F1_HZ, 40.0j):
        for kw in ({}, dict(wc_notch=2 * math.pi * sys26e.WING_F1_HZ)):
            close(abs(loop_p(s_, 2.0, PLANT_26E, **kw) - sys26e.loop(s_, 2.0, **kw)), 0.0, 1e-12,
                  "loop_p at the 26E's plant")
    bc_a = band_crossover_p(sys26e.F_WING_BAND_GVT, 1.0, PLANT_26E)
    bc_b = sys26e.band_crossover(sys26e.F_WING_BAND_GVT, 1.0)
    close(bc_a["K_max"], bc_b["K_max"], 1e-12, "band_crossover_p K_max at the 26E's plant")
    close(bc_a["wc"], bc_b["wc"], 1e-12, "band_crossover_p crossover at the 26E's plant")
    rows26, cat26, _cq, _lr, _lq = fha_le((LAMBDA_SL, LAMBDA_C2), sys26e.T_SORTIE_FH, pd26e.PACK["n"])
    ok(len(rows26) == len(sys26e.FHA_ROWS), "fha_le row count at the 26E's inputs")
    for a, b in zip(rows26, sys26e.FHA_ROWS):
        close(a[1], b[1], 1e-12, f"fha_le rate {a[0]}")
        close(a[4], b[4], 1e-12, f"fha_le cat {a[0]}")
    close(cat26, sys26e.LAMBDA_CAT, 1e-12, "fha_le catastrophic sum at the 26E's inputs")
    close(pd.mission(hotel=pd.HOTEL_W)["t"], pd.T_ONSTATION, 1e-12, "pd.mission at pd.HOTEL_W is pd.T_ONSTATION")

    # ── the load: sums, closure, ordering
    for name, _t, assign in PHASES_LE:
        L = PHASE_LOADS_LE[name]
        ok(abs(sum(L["items"].values()) - sum(L["rails"].values())) < 1e-9, f"items sum to rails in {name}")
        ok(L["total"] >= sum(L["rails"].values()) - 1e-9, f"converters only lose in {name}")
    close(AV_PACK_W + PAYLOAD_PACK_W + ID_PACK_W + MSH_PACK_W, HOTEL_SYS_W, 1e-12, "avionics + payload + identification set + mesh node = the station hotel")
    close(sum(w for _l, w in WATERFALL[:-1]), HOTEL_SYS_W, 1e-12, "the waterfall closes")
    ok(all(HOTEL_MODE_W[a] < HOTEL_MODE_W[b] for a, b in zip(MODES, MODES[1:])), "hotel rises with the EMCON mode")
    ok(HOTEL_SYS_W > HOTEL_SYS_LOWER_W, "payload conversion loss is positive")
    close(E_HOTEL_SORTIE_LE_WH, sum(PHASE_LOADS_LE[p]["total"] * PHASE_T_LE[p] / S_PER_H for p in SORTIE_PHASES), 1e-12,
          "sortie energy is the sum of phase energies")
    ok(MISSION_SYS["t"] < pd.MISSION_SILENT["t"], "a heavier hotel shortens the station")
    ok(all(math.isfinite(v["total"]) for v in PHASE_LOADS_LE.values()), "phase loads finite")

    # ── the nose bus
    close(tray_loads(MODE_DESIGN)[0], PAYLOAD_PACK_W, 1e-12, "tray mean draw is the payload's pack-side load")
    for m in MODES:
        c24 = sum(connector_loads(m)[k][0] for k in ("pylon_L", "pylon_R", "dom"))
        close(c24, LOAD_LE["dome"][2]["standby"] + LOAD_LE["cl_tx"][2][m] + LOAD_LE["cl_servo"][2][m], 1e-12,
              f"connector means sum to the 24 V payload load, {m}")
        for c in CONNECTORS + ("pylon_rx_12V",):
            r = NOSE_BUS["rows"][c][m]
            ok(r["fuse_a"] >= FUSE_SIZING * r["I_peak_a"] - 1e-12 or r["fuse_a"] == STD_FUSES_A[-1], f"fuse carries peak: {c} {m}")
            ok(r["P_peak_w"] >= r["P_mean_w"] - 1e-9, f"peak >= mean: {c} {m}")
    ok(V_BUS_LOW_LOADED_V < V_BUS_SOFT_CUT < V_BUS_NOM_LE < V_BUS_MAX_LE, "bus voltage band ordered")
    ok(all(sum(split_masts(pd.EMCON[m][0])) == pd.EMCON[m][0] for m in MODES), "masts split without loss")

    # ── the harness
    ok(HARNESS_ADDED_KG > 0 and HARNESS_REMOVED_KG > 0, "harness masses positive")
    ok(len(HARNESS_REMOVED) == len(REMOVED_PREFIXES), "every removed 26E run found exactly once")
    base = HARNESS_ADDED_RUNS[1]
    r1 = size_run_le(*base[:9], STATIONS_LE, base[9], 1.0)
    r2 = size_run_le(*base[:9], STATIONS_LE, base[9], 2.0)
    ok(r2["L"] > r1["L"] and r2["m"] > r1["m"], "harness mass scales with length")
    close(HARNESS_LE_KG, sys26e.HARNESS_MASS_KG + HARNESS_DELTA_NET_KG, 1e-12, "loom = 26E + net delta")
    ok(not HARNESS_OVER_DROP, "added power runs meet the drop limit")
    close(sum(abs(r[3]) for r in HARNESS_DELTA_ROWS), HARNESS_ADDED_KG + HARNESS_REMOVED_KG, 1e-12, "delta rows sum")

    # ── the pack
    close(R_PACK_JOIN, PACK["R_pack"], 1e-12, "modules in parallel are pd.PACK's resistance")
    ok(abs(NOSE_SHARE_IDEAL - pd.NOSE_MODULE["n"] / PACK["n"]) < 1e-12, "forward share is the cell fraction")
    ok(0.0 < NOSE_SHARE_LINKED < NOSE_SHARE_IDEAL, "the join cable lowers the forward share")
    ok(CHARGE_LE["t"] > CHARGE_LE_BIG["t"] > CHARGE_LE_CELL["t"] - 1e-12, "a bigger charger is faster until the cell limit")
    ok(T_CHARGE_CELL_H > pd.T_RECHARGE_H, "the cell-limited charge does not fit layer 1's turn-round")
    close(CHARGE_LE["E_ac"] * sys26e.ETA_CHARGER * sys26e.ETA_COULOMB, E_USABLE_LE_WH, 1e-12, "charger energy balance")
    ok(E_RESERVE_LE_WH > 0, "reserve positive")

    # ── the links
    close(c2_budget_le(2 * D_LINK_M)[1], C2_MARGIN_50_DB - 20 * math.log10(2.0), 1e-12, "Friis: 6 dB per doubling of range")
    close(c2_budget_le(D_LINK_M, p_tx_dbm=P_C2_TX_LE_DBM + 3.0)[1], C2_MARGIN_50_DB + 3.0, 1e-12, "margin is linear in power")
    close(c2_budget_le(D_LINK_M, f=C2_IMPLIED_BAND_HZ)[1], pd.LINK_MARGIN_DB_LEDGER, 1e-9, "implied band reproduces the ledger")
    close(sys26e.radio_horizon_m(H_STATION_AGL, sys26e.H_GCS_M), sys26e.radio_horizon_m(sys26e.H_GCS_M, H_STATION_AGL), 1e-12,
          "radio horizon is symmetric")
    ok(C2_HORIZON_M < C2_HORIZON_26E_M, "a lower station sees less horizon")
    ok(len(LINK_PATHS_LE) == len(LINK_PATHS_26E) - 1, "one path fewer")
    close(coupling_db(1e-6, 1e9), 20 * math.log10(CLAMP_K), 1e-12, "near-field floor")
    close(coupling_db(20.0, 1e9) - coupling_db(10.0, 1e9), 20 * math.log10(2.0), 1e-9, "coupling: 6 dB per doubling")
    ok(all(c["total_db"] > 0 for c in ISOLATION_CASES), "isolation requirements positive")
    ok(set(ISOLATION_REQ_DB) == {f"{c['site']}->{c['victim']}" for c in ISOLATION_CASES}, "isolation keys")

    # ── aeroservoelastic
    ok(I_XX_RATIO > 0 and ROLL_BREAK_LE_RAD_S > 0, "roll plant positive")
    ok(WC_DESIGN_LE <= WC_CEILING_LE + 1e-12, "design crossover within the structural ceiling")
    ok(WC_MAX_OK_LE >= WC_GRID_PICK_LE - 1e-9, "the continuous search never returns less than the parent's three-point grid")
    ok(BAND_PICK_LE["cost"] is not None and -BAND_PICK_LE["cost"] <= sys26e.NOTCH_PHASE_BUDGET_DEG + 1e-6, "pick inside the phase budget")
    _gb = BAND_SEARCH_LE[BAND_PICK_SRC_LE]
    ok(all(not (r["wc"] and -r["cost"] <= sys26e.NOTCH_PHASE_BUDGET_DEG) or r["wc"] <= WC_MAX_OK_LE + 1e-6 for r in _gb["fine"]),
       "no feasible fine-scan notch beats the pick")
    ok(abs(WC_NEED_LE * ROLL_TAU_L1_GATE_S - 1.0) < 1e-12 and WC_NEED_LE < WC_DESIGN_LE and ROLL_BAND_OK_LE, "handling floor below the ceiling")
    ok(ROLL_TAU_L1_S == 1.4 and ROLL_TAU_L1_C_S == 1.0 and dyn26e.MIL_ROLL_TAU["A"][0] == 1.0,
       "MIL-F-8785C Class I Level 1 roll-mode limits: A 1.0, B 1.4, C 1.0 s")
    ok(ROLL_CAT_GATE_LE == ROLL_CAT_C_LE and ROLL_TAU_L1_GATE_S == min(ROLL_TAU_L1_BY_CAT.values())
       and WC_NEED_LE >= WC_NEED_B_LE and abs(WC_NEED_B_LE * ROLL_TAU_L1_S - 1.0) < 1e-12,
       "the gate floor is the strictest category (Cat C, launch and recovery); Cat B kept separately")
    ok(ROLL_TAU_LE_S <= ROLL_TAU_L1_C_S, "the airframe roll mode is inside the Cat C Level 1 limit")
    ok(ROLL_RATCHET_AIRFRAME_LE == (1.0 / ROLL_TAU_LE_S > HDBK_RATCHET_INV_TAU) and ROLL_RATCHET_DESIGN_LE == (WC_DESIGN_LE > HDBK_RATCHET_INV_TAU),
       "MIL-HDBK-1797 1/tau_R > 3 rad/s ratcheting note computed from the band (information, not a gate)")
    ok(ROLL_OPEN_LEVEL1_LE and not ROLL_RULE_MET_LE and WC_WANT_LE > WC_CEILING_LE,
       "the parent's roll-rate crossover rule sits above the structural ceiling (kept, informational)")
    ok(BAND_PICK_LE is not None and WC_MAX_OK_LE > 0, "a crossover exists on some band")

    # ── safety and the matrix
    ok(len(set(REQ_IDS)) == len(REQ_IDS), "requirement ids unique")
    ok(REQ_COUNT_LE == sum(REQ_STATUS_LE.values()), "status counts add up")
    ok(len(LE_L1_FOUND) == len(LE_L1_IDS), "every R-LE id is stated in layer 1's text")
    ok(all(r[0] in REQ_IDS for r in SYS_LE_ROWS) and len(SYS_LE_ROWS) == 12, "twelve own requirements")
    ok(all(rid in REQ_IDS for rid, *_ in sd.REQUIREMENTS), "every R-SD-LE-n is in the matrix")
    ok(FHA_ROWS_LE[1][1] > sys26e.FHA_ROWS[1][1], "one link fails more often than two")
    ok(abs(GLIDE_LE_KM - pd26e.glide(m=MTOW, h_agl=H_STATION_AGL)[1] / 1000.0) < 1e-12, "glide radius")
    ok(RELEASE_CONTROLLABLE, "a pylon release is inside the aileron reserve")
    for q, a, b, _c in DELTA_ROWS:
        ok(math.isfinite(a) and math.isfinite(b), f"delta row finite: {q[:40]}")
    ok(all(math.isfinite(v) for v in (HOTEL_SYS_W, T_ONSTATION_SYS_H, HARNESS_LE_KG, C2_MARGIN_50_DB, WC_MAX_OK_LE,
                                       LAMBDA_CAT_LE)), "headline figures finite")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("payload converters are the 26E's rails: 24 V at its efficiency, 12 V at its efficiency", "`pay` states the real conditioning"),
    ("the RF-suite row of layer 1 is the receive load on the 12 V rail", "`pay` measures; the bracket in UPSTREAM FINDING 5"),
    ("C2 PA duty = telemetry rate / modem rate; pre-launch 120 s, launch, climb and descent duties of the 26E", "`ops`, `fcs`"),
    ("gimbal servo duty 50% while deploying or stowing, 30% in the pre-launch self-test", "`fcs` and `ops` set the sequence"),
    ("fuse rating >= 1.25 x burst peak from a standard series; wire gauge at the burst peak by the 26E's rules", "`install` states its gauge"),
    ("tray (x 0.20), forward module (x 0.24), belly C2 element (closure panel) and shoe stations; 26E routing rules", "`loft`, `install`"),
    ("payload coax 45 g/m, three per pylon, one to the dorsal antenna; wire counts per run", "`pay.CABLE_RUNS` replaces"),
    ("module join at 50% of the charge-limited difference; SOC slope 10 mV per % in the mid band", "`install`, the cell bench"),
    ("charger 1.5 and 3 kW, charger 0.92, generator 0.55 L/kWh, 20 min turn-round: the 26E's", "`ops` owns the field kit"),
    ("C2 band 915 MHz, mast-dipole and Yagi gains, 1 dB per cable end: the 26E's `sys` figures; belly element station", "F.7LE section 4's cited gains and the ledger inputs are not in the package"),
    ("GNSS bandwidth 2.046 MHz, NF 2 dB, INR -10 dB, blocking -30 dBm; C2 blocking -25 dBm", "receiver data sheets"),
    ("candidate payload carriers 150 / 433 / 915 / 2400 / 5800 MHz; isotropic free-space coupling with a near-field floor", "the integrator states the band"),
    ("EMCON-0 leakage <= 1 mA acceptance", "`pay.INTERLOCKS`"),
    ("roll inertia scaled by the mass-statement ratio; wing and boom modes the 26E's (frozen frame)", "`dyn`, `flutter` for the EW fit"),
    ("hazard rates are the 26E's class figures; pylon release 1e-4/FH; 10 deg aileron reserve; tray reached by a forward-module runaway", "`ops` SORA case"),
]


def main():
    load_report()
    nose_bus_report()
    harness_report()
    pack_report()
    c2_report()
    gnss_report()
    ase_report()
    fha_report()
    matrix_report()
    delta_report()
    findings_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        print(_wrap(f"* {a}", indent="  ", hang="      "))
        print(f"      {why}")
    print()
    _hr()
    print("NOT IN THIS LAYER — out of scope (D7) or another module's")
    _hr()
    for x in ("antenna gain, pattern, radiated performance, jamming or direction-finding, pointing logic, employment: the integrator's",
              "the payload's own power conditioning, connectors, inrush limit and interlocks: `pay`",
              "the pack-to-ESC propulsion cable and the nose tray's retention: `install`",
              "the roll law and the loss-of-C2 logic: `fcs`; the field kit count and the SORA case: `ops`",
              "the composed mass statement and the growth gates: `mass`; the ATP lines: `mfg`"):
        print(_wrap(f"- {x}", indent="  ", hang="    "))


if __name__ == "__main__":
    main()
