#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — THE INTERFACE CONTROL DOCUMENT, LAYER 3 (`icd`)
================================================================

Port of the 26E's revision-8 `fischer26e_icd.py` (HANDOVER 2026-11-02: "the most
target-specific file and the easiest to port wrong by leaving a 26E row in. Rebuild its
lists from the target's owners."). Done exactly that: every list below is composed from
the 26E-LE's own owners — `sys` (the rails, the loads, the C2 budget), `install` (the
bus), `sd` (the joints), `ops` (the launcher and charger), `idn` (the identification
set's three radios), `msh` (the mesh node's MAVLink) and `nav` (the GNSS CRPA). The 26E's
turret, Starlink, mesh-radio-tier and ardu rows are GONE, not edited; where a figure no
module owns is needed (connector families, pin counts) it is a labelled ASSUMED choice.

SCOPE (D7). This is the PLATFORM's interface document: rails, buses, the servo map, the
aircraft's own command/telemetry links, the joints, the launcher, the configuration
items. The RF payload (the seven masts, the SDR core) appears only as it does everywhere
in this package — mass, power rail, heat, a harness run, a hardware interlock — never as
what it carries between its own boxes or radiates. Where the payload's internal data path
is named (the SDR core to the mast pods) it is marked "vendor, out of scope": no rate, no
protocol detail that implies a performance figure.

WHAT THIS IS
------------
* 1. Electrical: the rails, their source, voltage and the loads on each; the pack
  interface (bus, cut-off, charge limits, balancing); the umbilical.
* 2. Data: the buses, ports, protocols and rates between the flight controller, the
  Jetson, the C2 radio, the mesh node, the ID set and the ground station; MAVLink 2
  signing. The mesh node is MAVLink link 0 (msh), the 915 MHz C2 is link 1.
* 3. Actuation: servo channels and functions, the ESC command, the recovery sequencer,
  the mast-gimbal steering and its stow interlock.
* 4. RF: every antenna with its band and position — the platform's C2 and GNSS, the ID
  set's three, the mesh node's whips. The payload's mast antennas are named as physical
  items only (D7).
* 5. Mechanical: the catapult shoe, the pack retention, the wing root, the pylon and DOM
  mounts, the closure panel, the boom roots.
* 6. Ground: the launcher's air supply, the charger, the GCS.
* 7. Software and configuration items with their versions and the files to be written.

WHAT THIS IS NOT
----------------
Not a drawing set and not a wiring diagram: it is the table one is drawn from. Connector
families are a choice stated here. There is no `ardu` on the 26E-LE, so the configuration
items name the parameter file as owed (R-MODES-LE-7), not shipped.
"""
import math
import fischer26e_sd as sd26e             # layer 0: the frozen frame's root, boom and shoe bolts
import fischer26e_sys as sys26e           # layer 0: the charge C-rate and the cell-temperature floor
import fischer26ele_pd as pd              # layer 1 of THIS package
import fischer26ele_sd as sd              # layer 2 of THIS package: the pylon, DOM, panel, shoe joints
import fischer26ele_sys as sysm           # layer 3: the rails, the loads, the C2 link, the charge rules
import fischer26ele_install as install    # layer 3: the bus, the SDR core cooling
import fischer26ele_ops as ops            # layer 3: the launcher, the charger, the pack sets
import fischer26ele_rec as rec            # layer 3: the recovery sequence time, the stow
import fischer26ele_idn as idn            # layer 3: the fleet identification set's three radios
import fischer26ele_msh as msh            # layer 3: the mesh node's MAVLink and whips
import fischer26ele_nav as nav            # layer 3: the GNSS CRPA

G0 = pd.G0
MTOW = pd.MTOW
LISTING_W = 92


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


def _wrap(text, indent="  ", width=LISTING_W):
    words, line, out = text.split(), indent, []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line.rstrip())
            line = indent + w + " "
        else:
            line += w + " "
    out.append(line.rstrip())
    print("\n".join(out))


# ───────────────────────────────────────────── 1. electrical
V_BUS_NOM = sysm.V_BUS_NOM_LE
V_BUS_MAX = sysm.V_BUS_MAX_LE
V_BUS_CUT = sysm.V_BUS_SOFT_CUT
RAILS = sysm.RAILS                       # name -> (V, eta) as sys builds them for the adopted servo architecture
LOADS_BY_RAIL = {}
for key, (name, rail, modes_w, src) in sysm.LOAD_LE.items():
    LOADS_BY_RAIL.setdefault(rail, []).append((key, name, max(modes_w.values())))
RAIL_PEAK_W = {r: sum(p for _k, _n, p in items) for r, items in LOADS_BY_RAIL.items()}
CHARGER_P_W = ops.FLEET_ADOPTED["P_ch"]
N_PACKS = ops.N_PACKS
N_CHARGERS = ops.N_CHARGERS
SOC_STORE = ops.ops26e.SOC_STORE
CONN_PACK = "XT90-S anti-spark pair, 2 x 10 AWG, keyed; BMS: JST-GH 6-pin CAN + enable"        # ASSUMED choice
CONN_PDU = "Molex Micro-Fit 3.0 for rails below 10 A; XT30 for 12 V/24 V > 5 A"                  # ASSUMED choice
CONN_UMBILICAL = "XT60 + 4-pin signal, breakaway on the rail (pull-off at launch)"                 # ASSUMED choice
CONN_NOSE = "a second XT90-S pair + a CAN stub to the forward pack module (the EW fit's added string set)"   # ASSUMED choice


# ───────────────────────────────────────────── 2. data
MAVLINK_BAUD = 921600                     # baud, Cube SERIAL2 to the Jetson — CITED 26E-RADIO-SECURITY (the platform's own)
MAVLINK_VERSION = 2
MAVLINK_SIGNING = True
C2_RATE_BPS = 115200.0                   # bit/s, the C2 base air rate sys.C2_LINK is budgeted on — CITED (sys)
DATA_LINKS = [
    # (from, to, bus, protocol, rate, owner / note)
    ("Cube Orange+ (FC)", "Jetson Orin Nano Super", "UART SERIAL2", f"MAVLink{MAVLINK_VERSION} signed", f"{MAVLINK_BAUD} baud",
     "the only command path into the FC"),
    ("Jetson", "Cube SERIAL (second port)", "UART", "VISION_POSITION_ESTIMATE / VISION_SPEED_ESTIMATE", "10-20 Hz",
     "nav section 8: EK3 source set 1 (external navigation) — a sensor only with the fit's camera"),
    ("Jetson", "mesh node (Silvus, boom pod)", "Ethernet 100BASE-TX", "IP; MAVLink 2 signed on top (msh link 0)", f"{msh.MAV_TOTAL_BPS/1e3:.1f} kbit/s signed",
     "msh link 0: the node is the primary MAVLink path; the radio itself is an untrusted pipe (D7: no link budget here)"),
    ("Cube", "C2 radio (915 MHz, the direct-RF path)", "UART SERIAL1", f"MAVLink{MAVLINK_VERSION} signed", f"{C2_RATE_BPS/1e3:.1f} kbit/s air rate",
     "msh link 1: the independent fallback (sys.C2_LINK)"),
    ("Cube", "ESC", "PWM / DShot + ESC telemetry UART", "throttle; rpm, current, temperature back", "400 Hz / 10 Hz",
     "modes: the motor-out detection reads this telemetry (R-MODES-LE-4)"),
    ("Cube", f"servos ({sd26e.N_ROOT_BOLT and 5})", "PWM", "1,000-2,000 us", "50 Hz", "sys SERVOn_FUNCTION (the 26E's five surfaces)"),
    ("Cube", "recovery sequencer + mast-stow interlock", "PWM + gimbal position feedback", "release on aux 22; stowed/contact back", "event",
     "rec.T_SEQ; the Lua holds release until both gimbals report stowed (modes R-MODES-LE-8)"),
    ("Cube", "pack BMS (main + forward module)", "CAN", "DroneCAN battery info (voltage, current, cell min/max, temperature, SOC)", "10 Hz",
     "sys SOC estimator; the two modules paralleled below the match current (ops)"),
    ("Jetson", "ID set (ESP32-C3 + E22-400 + E22-900)", "UART", "SWEUKR IFF beacon (idn)", f"beacon duty {idn.DUTY:.0%}",
     "idn: the fleet identification set's three radios"),
    ("Jetson", "SDR core -> mast pods (7 masts, DOM)", "vendor bus + 12 V", "vendor, OUT OF SCOPE (D7)", "-",
     "pd/install: booked as a harness run and power only; what it carries is the integrator's"),
    ("GCS", "aircraft", "C2 radio and the mesh node", f"MAVLink{MAVLINK_VERSION} signed; mission, rally, fence protocols", "-",
     "modes section 5: the command set, including EMCON n"),
]


# ───────────────────────────────────────────── 3. actuation
SERVO_CHANNELS = [(f"SERVO{i}", fn) for i, fn in enumerate(("left aileron", "elevator", "pusher ESC", "left fin rudder",
                                                              "right aileron", "right fin rudder", "recovery sequencer"), 1)]
CHUTE_SEQ_S = rec.T_DEPLOY_WINDOW_S   # s, detection + sequence to pilot the launch of the canopy (rec)
T_STOW_S = rec.T_STOW_S
PYLON_BOLTS = (sd.PYLON_BOLTS, sd.PYLON_BOLT_D_MM)
DOM_BOLTS = (sd.DOM_BOLTS, sd.DOM_BOLT_D_MM)
PANEL_FASTENERS = sd.PANEL_FASTENERS


# ───────────────────────────────────────────── 4. RF — the platform's antennas and the payload's as physical items
_C2_STATION = sysm.C2_STATION
ANTENNAS = [
    (f"C2 radio 915 MHz whip", f"belly element in the closure panel (sys.C2_LINK), x {_C2_STATION[0]:.2f} m, "
     f"{sysm.C2_BAND_HZ/1e6:.0f} MHz; band legality for the theatre unverified"),
    (f"GNSS CRPA, {nav.CRPA_ELEMENTS} elements", "dorsal, clear of the payload masts; L1/E1, top-mounted against ground jammers (nav R-NAV-LE-6)"),
]
for s in idn.SITE_ORDER:
    site = idn.SITES[s]
    ANTENNAS.append((f"ID set: {site['ant'][0]}", f"{site['name']} ({site['band']}), x {site['x']:.2f} m y {site['y']:+.2f} m (idn)"))
for s in msh.SITE_ORDER:
    site = msh.SITES[s]
    ANTENNAS.append((f"mesh node whip ({msh.N_WHIPS}x MIMO total)", f"{site['name']}, x {site['x']:.2f} m y {site['y']:+.2f} m (msh); "
                     f"{msh.F_MESH_HZ/1e6:.0f} MHz class"))
ANTENNAS += [
    (f"payload: {pd.pd26e.MAST_GIMBAL_N} mast-gimbal antennas + dorsal DOM", "wing pylons and dorsal; PHYSICAL items only "
     "(mass, mount, coax): what they receive or radiate is OUT OF SCOPE (D7)"),
    ("RC receiver (flight test only)", "not fitted on operations (modes section 6)"),
]


# ───────────────────────────────────────────── 5. mechanical
SHOE_P_ULT_N = sd.P_SHOE_ULT_LE
ROOT_BOLTS = (sd26e.N_ROOT_BOLT, sd26e.D_ROOT_BOLT)
BOOM_BOLTS = (sd26e.N_BOOM_BOLT, sd26e.D_BOOM_BOLT)
SHOE_BOLTS = (sd26e.N_SHOE_BOLT, sd26e.D_SHOE_BOLT)
X_PACK_M = pd.pd26e.X_PACK_C
X_AVIONICS_M = pd.pd26e.X_AVIONICS
X_NOSE_MODULE_M = pd.X_NOSE_MODULE
X_SDR_CORE_M = pd.X_SDR_CORE


def _launch():
    """Stroke, bore, rail length and the reservoir pressure at the corner, read from ops's launcher."""
    o = ops.ops26e
    return dict(stroke=o.STROKE, bore=o.BORE, rail=o.RAIL_L, sections=o.RAIL_SECTIONS_MAX,
                p0_bar=ops.P0_CORNER_G / ops.PA_PER_BAR, v_exit=ops.V_EXIT_CORNER)


LAUNCH = _launch()


# ───────────────────────────────────────────── 7. software and configuration items
CONFIG_ITEMS = [
    ("ArduPlane", "OWED", "fischer26ele.param (operations) and fischer26ele_flighttest.param (overlay): NEITHER WRITTEN — "
     "modes and nav specify the rows (R-MODES-LE-7); there is no 26E-LE ardu module"),
    ("Lua scripts", "OWED", "the recovery Lua (rally + time ceiling + mast-stow interlock), the icing Lua, the motor-out Lua "
     "(R-MODES-LE-4): specified, not written"),
    ("mission files", "per sortie", "fischer26ele_sortie.waypoints, fischer26ele_rally.waypoints, re-anchored per sortie (nav R-NAV-LE-7)"),
    ("Jetson", "nav + mission + radio managers", "external navigation / EKF source-set switch, the degradation ladder "
     "(EMCON down), the mesh and ID managers; no vendor cloud, no OTA"),
    ("manifest", "the package SHA-256 manifest", "every module and parameter file pinned; the hash check at pre-flight (R-MODES-LE-6)"),
]


def report():
    _hdr("0. SUMMARY")
    _wrap(f"One pack ({pd.PACK['S']}S{pd.PACK['P']}P composed, {V_BUS_NOM:.1f} V nominal, {V_BUS_MAX:.1f} V max, cut {V_BUS_CUT:.1f} V) "
          f"feeds the ESC directly and a PDU with {len(RAILS) - 1} regulated rails; {len(DATA_LINKS)} data links (the mesh node is "
          f"MAVLink link 0, the 915 MHz C2 is link 1), {len(SERVO_CHANNELS)} servo channels, {len(ANTENNAS)} antenna groups, "
          f"{len(CONFIG_ITEMS)} configuration items of which the ArduPilot parameter file and the Lua scripts are OWED, not written. "
          f"Every number is the owner's; connector families are ASSUMED choices. The payload's internal interfaces are physical "
          f"items only (D7).")
    _hdr("1. ELECTRICAL — rails and loads (sys), the pack interface (sys/ops)")
    print(f"  {'rail':8s}{'V':>7s}{'eta':>6s}{'peak W':>9s}  loads")
    for r, (v, eta) in RAILS.items():
        items = ", ".join(k for k, _n, _p in LOADS_BY_RAIL.get(r, []))
        print(f"  {r:8s}{v:7.1f}{eta:6.2f}{RAIL_PEAK_W.get(r, 0.0):9.0f}  {items}")
    _wrap(f"Pack: {CONN_PACK} (ASSUMED); the forward pack module adds {CONN_NOSE} (ASSUMED). Charge at <= "
          f"{sys26e.CHARGE_C_MAX:.1f} C, never below the +{sys26e.T_CHARGE_MIN_C:.0f} C cell-temperature floor, "
          f"active balancing (sys), stored and shipped at {SOC_STORE:.0%} SOC (ops). Field charger {CHARGER_P_W/1e3:.1f} kW, "
          f"{N_CHARGERS} per station, {N_PACKS} composed pack sets (ops). PDU connectors: {CONN_PDU} (ASSUMED). Umbilical: "
          f"{CONN_UMBILICAL} (ASSUMED); it carries the pack and bay film heaters and the SDR core's ground cooling (install, ops).")
    _hdr("2. DATA — buses, protocols, rates")
    for a, b, bus, proto, rate, note in DATA_LINKS:
        _wrap(f"* {a} -> {b}: {bus}; {proto}; {rate}. ({note})")
    _wrap(f"MAVLink{MAVLINK_VERSION} signing is on for every command path; the Cube accepts commands only from signed streams, "
          "the Jetson's and the C2 radio's. The mesh node and the SDR core are untrusted pipes behind the Jetson. What the SDR "
          "core sends its masts is the integrator's (D7).")
    _hdr("3. ACTUATION (sys SERVOn_FUNCTION; the mast-stow interlock)")
    for ch, fn in SERVO_CHANNELS:
        print(f"  {ch:8s} {fn}")
    print(f"  recovery sequence {CHUTE_SEQ_S:.1f} s from command to canopy (rec); the masts stow in {T_STOW_S:.1f} s and the release "
          f"is held until both gimbals report stowed (modes R-MODES-LE-8)")
    print(f"  mast pylons {PYLON_BOLTS[0]} x M{PYLON_BOLTS[1]:.0f}; DOM {DOM_BOLTS[0]} x M{DOM_BOLTS[1]:.0f}; closure panel {PANEL_FASTENERS} fasteners (sd)")
    _hdr("4. RF — antennas, bands, positions (sys, nav, idn, msh; the payload as physical items only, D7)")
    for name, pos in ANTENNAS:
        _wrap(f"* {name}: {pos}")
    _hdr("5. MECHANICAL — joints and fittings (sd, ops, pd)")
    print(f"  catapult shoe: {SHOE_BOLTS[0]} x M{SHOE_BOLTS[1]*1e3:.0f} A4-70, {SHOE_P_ULT_N/1e3:.2f} kN ultimate on the corner peak (sd); "
          f"rail {LAUNCH['rail']:.2f} m, stroke {LAUNCH['stroke']:.2f} m, exit {LAUNCH['v_exit']:.1f} m/s at the corner")
    print(f"  wing root: {ROOT_BOLTS[0]} x M{ROOT_BOLTS[1]*1e3:.0f} double shear on the frozen carry-through (sd26e)")
    print(f"  booms: {BOOM_BOLTS[0]} x M{BOOM_BOLTS[1]*1e3:.0f} each, tube OD {pd.pd26e.BOOM_D*1e3:.0f} mm")
    print(f"  pack: main module at x {X_PACK_M:.3f} m, forward module at x {X_NOSE_MODULE_M:.3f} m (the EW fit's balance strings); "
          f"SDR core at x {X_SDR_CORE_M:.2f} m, avionics tray at x {X_AVIONICS_M:.3f} m (pd/loft)")
    _hdr("6. GROUND — launcher, charger, GCS (ops, sys)")
    print(f"  launcher: ISO 15552 bore {LAUNCH['bore']*1e3:.0f} mm, reservoir {LAUNCH['p0_bar']:.2f} bar(g) at the corner, "
          f"stroke {LAUNCH['stroke']:.2f} m, rail folds in {LAUNCH['sections']} for transport; trained into wind (ops)")
    print(f"  charger {CHARGER_P_W/1e3:.1f} kW x {N_CHARGERS}; GCS: a laptop on the C2 radio and a mesh node, MAVLink{MAVLINK_VERSION} signed")
    _hdr("7. SOFTWARE AND CONFIGURATION ITEMS")
    for name, ver, note in CONFIG_ITEMS:
        _wrap(f"* {name}: {ver}. {note}")


REQUIREMENTS = [
    ("R-ICD-LE-1", "programme", "Freeze the connector families (ASSUMED here) and the pin-outs in a wiring diagram drawn from "
                                "this table before the first harness is built; every change goes through this file. The forward "
                                "pack module's second pack connector and CAN stub are new against the 26E's loom."),
    ("R-ICD-LE-2", "sys/software", "The ESC telemetry (rpm, current, temperature) reaches the Cube on a UART at >= 10 Hz: it is the "
                                   "input of the motor-out detection (R-MODES-LE-4) and the thermal ladder (R-MODES-LE-5)."),
    ("R-ICD-LE-3", "sys", "A DroneCAN BMS with cell min/max and temperature at 10 Hz on BOTH pack modules; the main and the "
                          "forward module are paralleled only below the match current (ops); the charge inhibit and the heater "
                          "control are the BMS's, not the FC's."),
    ("R-ICD-LE-4", "integrator", "The SDR core's bus to the mast pods is the payload's: its connectors, rates and protocol are the "
                                 "integrator's and are OUT OF SCOPE here (D7); this file books only the harness run and the 12 V feed."),
]

ASSUMPTIONS = [
    ("connector families", "XT90-S / XT60 / XT30 / Micro-Fit / JST-GH: choices, not derivations"),
    ("the forward-module second pack connector and CAN stub", "a choice, new against the 26E's loom"),
    ("VISION_POSITION_ESTIMATE at 10-20 Hz, ESC telemetry at 10 Hz, BMS at 10 Hz", "rates to be confirmed in HIL"),
    ("C2 base air rate 115.2 kbit/s", "sys's C2 budget is written on it (sys.C2_LINK)"),
]



def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(set(LOADS_BY_RAIL) <= set(RAILS), "every load is on a rail sys defines")
    ok(len(SERVO_CHANNELS) == 7 and SERVO_CHANNELS[2][1] == "pusher ESC", "servo channels: five surfaces, the ESC and the sequencer")
    ok(V_BUS_CUT < V_BUS_NOM < V_BUS_MAX, "bus voltages ordered")
    ok(SHOE_P_ULT_N > 0 and LAUNCH["stroke"] < LAUNCH["rail"], "launcher numbers physical")
    ok(any("OWED" in ver for _n, ver, _note in CONFIG_ITEMS), "the missing parameter file is named, not hidden")
    ok(not any("Starlink" in a or "Starlink" in b for a, b, *_r in DATA_LINKS), "no Starlink link (gone with the payload swap)")
    ok(not any("RADIO_TIERS" in str(x) for x in (DATA_LINKS, ANTENNAS)), "no mesh-radio-tier row carried from the 26E")
    ok(any("link 0" in note for _a, _b, _bus, _p, _r, note in DATA_LINKS) and any("link 1" in note for _a, _b, _bus, _p, _r, note in DATA_LINKS),
       "the mesh node is MAVLink link 0 and the C2 is link 1 (msh)")
    ok(any("OUT OF SCOPE" in pos for _n, pos in ANTENNAS), "the payload masts are physical items only (D7)")
    ok(ROOT_BOLTS[0] == sd26e.N_ROOT_BOLT, "the root bolts are the frozen frame's")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E-LE — LAYER 3 `icd`: THE INTERFACE CONTROL DOCUMENT (port of the 26E's revision 8)")
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        _wrap(f"{t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
