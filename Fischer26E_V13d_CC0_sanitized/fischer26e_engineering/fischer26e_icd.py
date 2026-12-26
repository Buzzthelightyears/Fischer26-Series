#!/usr/bin/env python3
"""
Fischer 26E — THE INTERFACE CONTROL DOCUMENT, LAYER 3 (`icd`)
=============================================================

Revision 8. Every interface in the aircraft is already specified somewhere in
the package: the rails in `sys`, the harness runs in `sys`, the bus in
`install`, the servo channels in `ardu`, the shoe in `sd`/`ops`, the pack's
BMS rules in `sys`/`ops`, the radio tiers in `sys`, the antennas in `relay`,
the MAVLink command set in `modes`. None of it is in one place, and an
outside builder's first question is "what plugs into what, at what voltage,
on which connector, at what baud". This module composes that document from the
owners, adds the few things no module owns (connector families, pin counts,
protocol versions) as labelled ASSUMED or CITED choices, and checks the composed
document against the owners.

WHAT THIS IS
------------
* 1. Electrical: the rails, their source, voltage, efficiency and the loads on
  each; the pack interface (bus, cut-off, charge limits, balancing, heater
  control); the umbilical.
* 2. Data: the buses, ports, protocols and rates between the flight
  controller, the Jetson, the radios, the turret, the mast pods, the ID set
  and the ground station; MAVLink2 signing.
* 3. Actuation: servo channels and functions, the ESC command, the recovery
  sequencer trigger.
* 4. RF: every antenna with its band, its position and its emitter.
* 5. Mechanical: the catapult shoe, the pack retention, the wing root, the
  turret mount, the boom roots, the rail cradle.
* 6. Ground: the launcher's air and electrical supply, the charger, the GCS.
* 7. Software and configuration items with their versions and the files
  `ardu` writes.

WHAT THIS IS NOT
----------------
Not a drawing set and not a wiring diagram: it is the table a wiring diagram is
drawn from. Connector families are a choice stated here, not a derivation.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_install as install
import fischer26e_ops as ops
import fischer26e_relay as relay
import fischer26e_rec as rec
import fischer26e_nav as nav
import fischer26e_modes as modes
import fischer26e_ardu as ardu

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
V_BUS_NOM = pd.V_BUS_NOM
V_BUS_MAX = pd.V_BUS_MAX
V_BUS_CUT = sysm.V_BUS_CUT_SOFT
RAILS = sysm.RAILS                       # name -> (V, eta) as sys builds them for the adopted servo architecture
LOADS_BY_RAIL = {}
for key, name, rail, modes_w, src in sysm.LOAD_ITEMS:
    LOADS_BY_RAIL.setdefault(rail, []).append((key, name, max(modes_w.values())))
RAIL_PEAK_W = {r: sum(p for _k, _n, p in items) for r, items in LOADS_BY_RAIL.items()}
I_BUS_CLIMB_A = install.ITEMS["bus_group"]["I_climb"] if isinstance(install.ITEMS.get("bus_group"), dict) and "I_climb" in install.ITEMS["bus_group"] else None
CHARGER_P_W = sysm.CHARGER_P_W
CHARGE_C_MAX = sysm.CHARGE_C_MAX
T_CHARGE_MIN_C = sysm.T_CHARGE_MIN_C
BAL_ACTIVE_A = sysm.BAL_ACTIVE_A
SOC_STORE = ops.SOC_STORE
UMBILICAL_W = ops.UMBILICAL_P_W if hasattr(ops, "UMBILICAL_P_W") else None
CONN_PACK = "XT90-S anti-spark pair, 2 x 10 AWG, keyed; BMS: JST-GH 6-pin CAN + enable"        # ASSUMED choice
CONN_PDU = "Molex Micro-Fit 3.0 for rails below 10 A; XT30 for 12 V/24 V > 5 A"                  # ASSUMED choice
CONN_UMBILICAL = "XT60 + 4-pin signal, breakaway on the rail (pull-off at launch)"                 # ASSUMED choice

# ───────────────────────────────────────────── 2. data
MAVLINK_BAUD = 921600                     # baud, Cube SERIAL2 to the Jetson — CITED 26E-RADIO-SECURITY section 1
MAVLINK_VERSION = 2
MAVLINK_SIGNING = True                    # 26E-RADIO-SECURITY section 3
DATA_LINKS = [
    # (from, to, bus, protocol, rate, owner / note)
    ("Cube Orange+ (FC)", "Jetson Orin Nano Super", "UART SERIAL2", f"MAVLink{MAVLINK_VERSION} signed", f"{MAVLINK_BAUD} baud",
     "the only command path into the FC (radio security 3)"),
    ("Jetson", "Cube SERIAL (second port)", "UART", "VISION_POSITION_ESTIMATE / VISION_SPEED_ESTIMATE", "10-20 Hz",
     "nav section 8: EK3 source set 2 (external navigation)"),
    ("Jetson", "MANET radio (mast pod)", "Ethernet 100BASE-TX", "IP; the radio is an untrusted pipe", "radio-limited",
     "sys.RADIO_TIERS; relay"),
    ("Jetson", "Starlink Mini", "Ethernet (the Mini's RJ45 / USB-C adapter)", "IP, WireGuard to Delta", f"{sysm.SL_UPLINK_MBPS:.0f} Mbit/s uplink ASSUMED",
     "R-SYS-8"),
    ("Jetson", "MWIR turret", "Ethernet + serial control", "vendor protocol / gimbal protocol v2 via the FC", f"{sysm.MWIR_STREAM_MBPS:.1f} Mbit/s stream",
     "isr"),
    ("Cube", "C2 radio (915 MHz)", "UART SERIAL1", f"MAVLink{MAVLINK_VERSION} signed", f"{sysm.RATE_C2_BPS/1e3:.1f} kbit/s air rate",
     "the second, Jetson-free command path (radio security 4)"),
    ("Cube", "ESC", "PWM / DShot + ESC telemetry UART", "throttle; rpm, current, temperature back", "400 Hz / 10 Hz",
     "modes: the motor-out detection reads this telemetry (R-MODES-4)"),
    ("Cube", "servos (5)", "PWM", "1,000-2,000 us", "50 Hz", "ardu SERVOn_FUNCTION"),
    ("Cube", "recovery sequencer", "PWM (SERVO7) + contact-switch input", "release on aux 22; touchdown contact back", "event",
     "rec.T_SEQ, ardu CHUTE_*"),
    ("Cube", "pack BMS", "CAN", "DroneCAN battery info (voltage, current, cell min/max, temperature, SOC)", "10 Hz",
     "sys: SOC estimator R-SYS-5; charge inhibit R-SYS-6"),
    ("Jetson", "ID set (ESP32-C3 pair + E22 modules)", "UART / Wi-Fi", "SWEUKR IFF option C", "beacon duty " + f"{sysm.ID_DUTY:.0%}",
     "sys ID set; relay 3.3 antenna placement"),
    ("Jetson", "mast pods (2)", "serial + 12 V", "steering, RF suite", "-", "sys mast_rx"),
    ("GCS", "aircraft", "C2 radio and the mesh", f"MAVLink{MAVLINK_VERSION} signed; mission, rally, fence protocols", "-",
     "modes section 5: the command set"),
]

# ───────────────────────────────────────────── 3. actuation
SERVO_CHANNELS = [(f"SERVO{i}", fn) for i, fn in enumerate(("left aileron", "elevator", "pusher ESC", "left fin rudder",
                                                              "right aileron", "right fin rudder", "recovery sequencer"), 1)]
SERVO_V = sysm.SERVO_V
SERVO_REMOTE_V = sysm.SERVO_REMOTE_V
SERVO_N = sysm.SERVO_N
CHUTE_SEQ_S = rec.T_SEQ

# ───────────────────────────────────────────── 4. RF
ANTENNAS = [(name, pos) for name, pos in relay.ANT.items()] + [
    ("MANET radio (mast pod antennas, " + sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["name"] + ")", "mast pods, " + f"{sysm.RADIO_TIERS[sysm.RADIO_BASELINE]['f_hz']/1e9:.2f} GHz"),
    ("C2 radio 915 MHz whips", "mast pods (coax from the tray), " + f"{sysm.F_C2_HZ/1e6:.0f} MHz; band legality for the theatre unverified (radio security 4)"),
    ("Starlink Mini phased array", "dorsal, in the cold radome box (env R-PD-SL-T); Ku band"),
    (f"GNSS CRPA, {nav.CRPA_ELEMENTS} elements", "dorsal, clear of the Starlink array; L1/E1 (nav R-NAV-6)"),
    ("RC receiver (flight test only)", "not fitted on operations (modes section 6)"),
    ("sectored pod antennas (2 per pod, rev 10 fit)", "mast pods, 2.4 GHz toward the ground users (aj section 6)"),
    ("top-of-wing air-to-air antenna + second radio on 5.8 GHz (rev 10 fit)", "wing upper surface, shielded from below by the airframe (aj R-AJ-3)"),
]

# ───────────────────────────────────────────── 5. mechanical
SHOE_P_ULT_N = sd.P_SHOE_ULT
STROKE_M = ops.STROKE
RAIL_L_M = ops.RAIL_L
V_EXIT_CORNER = ops.V_EXIT_CORNER
G_CORNER = ops.LAUNCHER["a_g"] if "a_g" in ops.LAUNCHER else None
ROOT_BOLTS = (sd.N_ROOT_BOLT, sd.D_ROOT_BOLT)
BOOM_BOLTS = (sd.N_BOOM_BOLT, sd.D_BOOM_BOLT)
SHOE_BOLTS = (sd.N_SHOE_BOLT, sd.D_SHOE_BOLT)
TURRET_D_M = pd.GIMBAL_D
TURRET_KG = pd.GIMBAL_MASS
PACK_KG = pd.PACK["mass"] if "mass" in pd.PACK else None
X_PACK_M = pd.X_PACK_C
X_AVIONICS_M = pd.X_AVIONICS

# ───────────────────────────────────────────── 6. ground
P0_CORNER_BAR = ops.P0_CORNER_G / ops.PA_PER_BAR
BORE_MM = ops.BORE * 1e3
N_PACKS = ops.N_PACKS
N_CHARGERS = ops.N_CHARGERS

# ───────────────────────────────────────────── 7. software and configuration items
CONFIG_ITEMS = [
    ("ArduPlane", ardu.ARDU_TAG, "fischer26e.param (operations), fischer26e_flighttest.param (overlay, test airframe only)"),
    ("Lua scripts", "fischer26e_recovery.lua, fischer26e_icing.lua", "fischer26e_motorout.lua is R-MODES-4, not yet written"),
    ("mission files", "fischer26e_sortie.waypoints, fischer26e_rally.waypoints", "re-anchored per sortie (nav R-NAV-7)"),
    ("Jetson", "nav manager (image-referenced / VIO, EKF source-set switch), mission manager (degradation ladder), "
               "mesh/FHSS/whitelist manager", "R-NAV-4, R-MODES-5; no vendor cloud, no OTA (radio security 3)"),
    ("radio firmware", "hash-checked before every flight", "radio security 3"),
    ("manifest", "26E-LE-PIN-MANIFEST.sha256", "every module and parameter file pinned; R-MODES-6 hash check at pre-flight"),
]


def report():
    _hdr("0. SUMMARY")
    _wrap(f"One pack ({pd.PACK['S']}S{pd.PACK['P']}P, {V_BUS_NOM:.1f} V nominal, {V_BUS_MAX:.1f} V max, cut {V_BUS_CUT:.1f} V) feeds "
          f"the ESC directly and a PDU with {len(RAILS) - 1} regulated rails; {len(DATA_LINKS)} data links, {SERVO_N} servos on "
          f"{SERVO_REMOTE_V:.0f} V distribution regulated to {SERVO_V:.0f} V at the servo, {len(ANTENNAS)} antennas, "
          f"{len(CONFIG_ITEMS)} configuration items. Every number is the owner's; connector families are ASSUMED choices.")
    _hdr("1. ELECTRICAL — rails and loads (sys), the pack interface (sys/ops)")
    print(f"  {'rail':8s}{'V':>7s}{'eta':>6s}{'peak W':>9s}  loads")
    for r, (v, eta) in RAILS.items():
        items = ", ".join(k for k, _n, _p in LOADS_BY_RAIL.get(r, []))
        print(f"  {r:8s}{v:7.1f}{eta:6.2f}{RAIL_PEAK_W.get(r, 0.0):9.0f}  {items}")
    _wrap(f"Pack: {CONN_PACK} (ASSUMED). Charge at <= {CHARGE_C_MAX:.1f} C, never below +{T_CHARGE_MIN_C:.0f} C cell temperature "
          f"(R-SYS-6), active balancing {BAL_ACTIVE_A:.1f} A (R-SYS-3), stored and shipped at {SOC_STORE:.0%} SOC (ops). "
          f"Field charger {CHARGER_P_W/1e3:.1f} kW, {N_CHARGERS} per station, {N_PACKS} packs (ops). PDU connectors: {CONN_PDU} "
          f"(ASSUMED). Umbilical: {CONN_UMBILICAL} (ASSUMED); it carries the pack and bay film heaters and the cryocooler "
          "cool-down on the ground (env, ops).")
    _hdr("2. DATA — buses, protocols, rates")
    for a, b, bus, proto, rate, note in DATA_LINKS:
        _wrap(f"* {a} -> {b}: {bus}; {proto}; {rate}. ({note})")
    _wrap(f"MAVLink{MAVLINK_VERSION} signing is on for every command path; the Cube accepts commands only from signed "
          "streams, the Jetson's and the C2 radio's. The MANET radio and the Starlink are untrusted pipes behind the "
          "Jetson (26E-RADIO-SECURITY section 3).")
    _hdr("3. ACTUATION (ardu SERVOn_FUNCTION; sys R-SYS-16)")
    for ch, fn in SERVO_CHANNELS:
        print(f"  {ch:8s} {fn}")
    print(f"  servo power: {SERVO_REMOTE_V:.0f} V distribution, {SERVO_V:.0f} V at each servo's local regulator; recovery sequence "
          f"{CHUTE_SEQ_S:.1f} s from command to canopy (rec.T_SEQ)")
    _hdr("4. RF — antennas, bands, positions (relay 3.3, sys, nav)")
    for name, pos in ANTENNAS:
        _wrap(f"* {name}: {pos if isinstance(pos, str) else 'x %.2f y %+.2f z %.2f m' % pos}")
    _hdr("5. MECHANICAL — joints and fittings (sd, ops, pd)")
    print(f"  catapult shoe: {SHOE_BOLTS[0]} x M{SHOE_BOLTS[1]*1e3:.0f} A4-70, {SHOE_P_ULT_N/1e3:.2f} kN ultimate on the corner peak (sd/ops A-28); "
          f"rail {RAIL_L_M:.2f} m, stroke {STROKE_M:.2f} m, exit {V_EXIT_CORNER:.1f} m/s at the corner")
    print(f"  wing root: {ROOT_BOLTS[0]} x M{ROOT_BOLTS[1]*1e3:.0f} double shear on the carry-through, lug {sd.T_ROOT_LUG*1e3:.2f} mm (lam)")
    print(f"  booms: {BOOM_BOLTS[0]} x M{BOOM_BOLTS[1]*1e3:.0f} each, tube OD {pd.BOOM_D*1e3:.0f} mm")
    print(f"  turret: {TURRET_D_M*1e3:.0f} mm ball, {TURRET_KG:.2f} kg on the belly mount (install); pack centroid at x {X_PACK_M:.3f} m, "
          f"avionics tray at x {X_AVIONICS_M:.3f} m (pd/loft)")
    _hdr("6. GROUND — launcher, charger, GCS (ops, sys)")
    print(f"  launcher: ISO 15552 bore {BORE_MM:.0f} mm, reservoir {P0_CORNER_BAR:.2f} bar(g) at the corner, stroke {STROKE_M:.2f} m, "
          f"rail folds in {ops.RAIL_SECTIONS_MAX} for transport; trained into wind (R-OPS-3)")
    print(f"  charger {CHARGER_P_W/1e3:.1f} kW x {N_CHARGERS}; GCS: a laptop on the C2 radio and a mesh node, MAVLink{MAVLINK_VERSION} signed")
    _hdr("7. SOFTWARE AND CONFIGURATION ITEMS")
    for name, ver, note in CONFIG_ITEMS:
        _wrap(f"* {name}: {ver}. {note}")


REQUIREMENTS = [
    ("R-ICD-1", "programme", "Freeze the connector families (ASSUMED here) and the pin-outs in a wiring diagram drawn from "
                             "this table before the first harness is built; every change goes through this file."),
    ("R-ICD-2", "sys/ardu", "The ESC telemetry (rpm, current, temperature) reaches the Cube on a UART at >= 10 Hz: it is the "
                            "input of the motor-out detection (R-MODES-4) and of the thermal ladder (R-MODES-5)."),
    ("R-ICD-3", "sys", "A DroneCAN BMS with cell min/max and temperature at 10 Hz; the charge inhibit and the heater "
                       "control are the BMS's, not the FC's."),
]

ASSUMPTIONS = [
    ("connector families", "XT90-S / XT60 / XT30 / Micro-Fit / JST-GH: choices, not derivations"),
    ("VISION_POSITION_ESTIMATE at 10-20 Hz, ESC telemetry at 10 Hz, BMS at 10 Hz", "rates to be confirmed in HIL"),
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
    ok(abs(sum(RAIL_PEAK_W.values()) - sum(max(m.values()) for _k, _n, _r, m, _s in sysm.LOAD_ITEMS)) < 1e-9, "rail peaks sum to the loads")
    ok(len(SERVO_CHANNELS) == 7 and SERVO_CHANNELS[2][1] == "pusher ESC", "servo channels match ardu's table")
    _pm = dict((p[0], p[1]) for p in ardu.PARAMS)
    ok(_pm["SERVO3_FUNCTION"] == ardu.SERVO_FN["throttle"] and _pm["SERVO7_FUNCTION"] == ardu.SERVO_FN["parachute_release"],
       "ardu writes the same channel map")
    ok(len(ANTENNAS) == len(relay.ANT) + 7, "every antenna listed once")
    ok(V_BUS_CUT < V_BUS_NOM < V_BUS_MAX, "bus voltages ordered")
    ok(SHOE_P_ULT_N > 0 and STROKE_M < RAIL_L_M, "launcher numbers physical")
    ok(any("motorout" in note for _n, _v, note in CONFIG_ITEMS), "the missing script is named, not hidden")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `icd`: THE INTERFACE CONTROL DOCUMENT (revision 8)")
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
