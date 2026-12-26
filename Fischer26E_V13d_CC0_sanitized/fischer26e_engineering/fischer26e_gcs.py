#!/usr/bin/env python3
"""
Fischer 26E — THE GROUND CONTROL STATION DEFINITION, LAYER 3 (`gcs`)
=====================================================================

Revision 13. Every earlier module names "the GCS" and none defines it: `sys` gives it a mast and a Yagi, `ops` gives it
400 W and five crew per shift, `icd` gives it the C2 port and MAVLink signing, `modes` gives it fifteen commands and
six handset functions, `aj`/`hard` take its radio away for the silent sortie. This module collects those into one
definition: what the station is, who sits at it, what it must show, which links terminate at it, what it draws, how
long it takes to raise, and what it may never do (originate RTL-to-home, transmit on the mesh from the launch site
after the aircraft is away). Nothing here is new physics; the parts list and the set-up times are ASSUMED and labelled.

* 1. Links that terminate at the station: from `icd.DATA_LINKS` and `sys` (C2 at 915 MHz, mesh node, Starlink backhaul,
     RC handset in flight test).
* 2. Positions and roles: `ops.CREW_PER_SHIFT` seats, each with the commands of `modes.COMMANDS` it may issue.
* 3. Displays: the pages the operator needs, each tied to the failsafe or state that demands it.
* 4. Power and mast: `ops.GCS_W`, `sys.H_GCS_M`, the horizon `sys.D_HORIZON_GCS`.
* 5. Emission discipline: what transmits from the launch site and when (the no-RTL policy's ground half).
* 6. Set-up and tear-down: ASSUMED times, to be measured in the field trial (R-GCS-1).
"""
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_sys as sysm
import fischer26e_ops as ops
import fischer26e_icd as icd
import fischer26e_modes as modes
import fischer26e_nav as nav
import fischer26e_aj as aj

G0 = pd.G0
MTOW = pd.MTOW
LISTING_W = 92
S_PER_MIN = 60.0
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


# ───────────────────────────────────────────── 1. links at the station
F_C2_HZ = sysm.F_C2_HZ
H_MAST_M = sysm.H_GCS_M
G_MAST_DBI = sysm.G_GCS_DBI
D_HORIZON_M = sysm.D_HORIZON_GCS
R_MESH_GND_M = nav.R_GND_M                       # the mesh node's ground radius at the base rate (relay via nav)
MESH_NAME = sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["name"]
SL_UPLINK_MBPS = sysm.SL_UPLINK_MBPS
MAVLINK_SIGNED = icd.MAVLINK_SIGNING
RC_LOS_M = modes.RC_LOS_RANGE_M
# (name, carrier, terminates at, carries, when)
LINKS = [
    ("C2", f"{F_C2_HZ/1e6:.0f} MHz, 1 W, {H_MAST_M:.0f} m mast {G_MAST_DBI:.0f} dBi", "GCS laptop (MAVLink2 signed)",
     "command, telemetry", f"rear-area link only; horizon {D_HORIZON_M/1e3:.0f} km to the station height; loss = Continue"),
    ("mesh", MESH_NAME, "GCS mesh node", "telemetry mirror, product, relay traffic",
     f"ground reach {R_MESH_GND_M/1e3:.0f} km to a mast; the station's node is one of the fleet's; silent sortie: off"),
    ("backhaul", f"Starlink Mini, {SL_UPLINK_MBPS:.0f} Mbit/s up", "GCS router", "product to the rear, map tiles in",
     "ground terminal at the GCS; in-motion terms unresolved (R-NAV-8)"),
    ("RC", f"handset, {RC_LOS_M/1e3:.0f} km LOS", "handset", "FBWA hand flying, mode switch",
     "flight test only; never carried in operations (modes)"),
]

# ───────────────────────────────────────────── 2. positions
N_SEATS = ops.CREW_PER_SHIFT                     # the shift ops sizes: 5
COMMAND_IDS = [c[0] for c in modes.COMMANDS]
# (seat, role, commands it may issue (from modes.COMMANDS by name), what it watches)
SEATS = [
    ("1 mission commander", "owns the sortie: plan, origin, arm decision, early recovery, the time ceiling",
     ["UPLOAD mission / rally / fence", "SET ORIGIN", "ARM", "RECOVER NOW", "DEPLOY NOW"], "state machine, energy, ceiling clock"),
    ("2 aircraft operator", "flies the plan: HOLD / GOTO / RESUME, the rally re-plan, the failsafe matrix",
     ["HOLD", "RESUME", "GOTO", "RE-PLAN RALLY", "MODE OVERRIDE to FBWA"], "attitude, nav solution, failsafes, link quality"),
    ("3 sensor operator", "turret and mapping: cue, track, record, the mapping legs", ["GIMBAL", "MAPPING LEG accept / defer"],
     "video, map progress, storage"),
    ("4 comms / mesh", "the node, the backhaul, the emission discipline, the relay customers",
     ["EMCON", "RADIO TIER / POWER"], "mesh topology, J/S, backhaul state"),
    ("5 ground chief", "launcher, recovery team, packs, chargers, genset", ["RAIL ABORT"],
     "rail pressure, pack SoC, charger queue, weather"),
]


def _known(cmds):
    return [c for c in cmds if c in COMMAND_IDS]


# ───────────────────────────────────────────── 3. displays
# (page, must show, demanded by)
DISPLAYS = [
    ("state", "the 11-state machine with time in state and the ceiling countdown", f"modes STATES; nav ceiling {nav.T_DEPLOY_CEILING_S/3600:.2f} h"),
    ("energy", "pack Wh remaining vs the rally energy line, the 1.5 h requirement clock", f"modes E_RALLY {modes.E_RALLY_WH:,.0f} Wh"),
    ("navigation", "active EKF source set, DR time since last fix, position sigma, rally zone radius", f"nav ZONE, DR {nav.DR_SIGMA_STATION_M/1e3:.1f} km at station end"),
    ("links", "C2 RSSI, mesh neighbours and rate, backhaul up/down, J/S estimate", f"aj J/S tolerance {aj.BASE_AC['JS_tol']:+.1f} dB"),
    ("failsafes", f"the {len(modes.FAILSAFES)}-row matrix with each trigger's live value", "modes FAILSAFES"),
    ("map", "aircraft, orbit, fence, rally point, relay customers, no-fly polygon", "modes fence/rally upload"),
    ("recovery", "canopy sequence state, surface wind at the rally, airbag arm", f"rec release {modes.H_DEPLOY_NOM:.0f} m"),
    ("sensor", "video, turret state, mapping coverage, onboard storage", "isr, hard MAP_GB"),
]

# ───────────────────────────────────────────── 4. power and mast
P_GCS_W = ops.GCS_W
GENSET_KVA = ops.GENSET_KVA
E_GCS_DAY_WH = P_GCS_W * ops.H_PER_DAY

# ───────────────────────────────────────────── 5. emission discipline
# (emitter, before launch, aircraft away, silent sortie)
EMISSIONS = [
    ("C2 915 MHz", "on for upload and arming", "receive-only unless a command is issued; no periodic uplink", "off"),
    ("mesh node", "on", "on: the station is a fleet node; may be relocated after launch", "off"),
    ("Starlink", "on", "on", "off, or relocated to the rally"),
    ("RC handset", "flight test only", "flight test only", "n/a"),
]
# The no-RTL policy's ground half: the launch site is never a mission destination, so the station may move after launch
# and the aircraft never carries a bearing to it. The rally point is where the recovery team, not the GCS, waits.

# ───────────────────────────────────────────── 6. set-up (ASSUMED, R-GCS-1)
T_SETUP_MIN = 20.0        # min, vehicle stop to C2 link up: mast, genset, laptops, node — ASSUMED
T_TEARDOWN_MIN = 15.0     # min — ASSUMED
T_RELOCATE_MIN = T_SETUP_MIN + T_TEARDOWN_MIN
KIT = [                   # (item, qty, kg, ASSUMED class figures)
    ("ruggedised laptop, GCS software", 2, 3.0), ("C2 radio + 10 m mast + Yagi", 1, 12.0), ("mesh node + omni", 1, 2.5),
    ("Starlink Mini + router", 1, 2.0), ("genset + fuel for a day", 1, 45.0), ("RC handset (flight test)", 1, 1.0),
    ("cases, cables, spares", 1, 15.0),
]
KIT_KG = sum(q * m for _, q, m in KIT)

REQUIREMENTS = [
    ("R-GCS-1", "operator", f"Measure the set-up and tear-down times in the field trial; {T_SETUP_MIN:.0f} / {T_TEARDOWN_MIN:.0f} min are ASSUMED."),
    ("R-GCS-2", "programme", "Select the GCS software (Mission Planner or QGroundControl, MAVLink2 signed per icd) and build the eight display pages "
                             "of section 3 as plugins or custom widgets; the failsafe and state pages do not exist in either stock product."),
    ("R-GCS-3", "operator", "No GCS function shall command a return to the launch site; RTL resolves to the rally point (nav). The GCS may "
                            "relocate after launch and the aircraft is never told where it went."),
    ("R-GCS-4", "programme", f"The station is a fleet mesh node: its emission is governed by the same discipline as the aircraft's (aj, hard); "
                             f"the silent sortie leaves it with no emitter on."),
]

ASSUMPTIONS = [
    (f"T_SETUP_MIN {T_SETUP_MIN:.0f}, T_TEARDOWN_MIN {T_TEARDOWN_MIN:.0f}", "class figures, R-GCS-1"),
    (f"KIT {KIT_KG:.0f} kg", "class masses of a two-laptop station"),
    ("seat-to-command mapping", "an operating concept, not a tested procedure"),
]


def report():
    _hdr("0. SUMMARY — the ground control station")
    print(f"  {N_SEATS} seats, {len(LINKS)} links terminating at the station, {len(DISPLAYS)} display pages, {P_GCS_W:.0f} W from a "
          f"{GENSET_KVA:.0f} kVA genset ({E_GCS_DAY_WH/1e3:.1f} kWh/day), kit {KIT_KG:.0f} kg; set-up {T_SETUP_MIN:.0f} min (ASSUMED)")
    _hdr("1. LINKS")
    for n, carrier, term, carries, when in LINKS:
        print(f"  {n:9s} {carrier:48s} -> {term}\n            carries {carries}; {when}")
    _hdr("2. SEATS")
    for seat, role, cmds, watch in SEATS:
        print(f"  {seat:22s} {role}\n            commands: {', '.join(cmds) if cmds else 'none (ground)'}; watches: {watch}")
    _hdr("3. DISPLAYS")
    for page, show, by in DISPLAYS:
        print(f"  {page:11s} {show}  [{by}]")
    _hdr("4. POWER AND MAST")
    print(f"  {P_GCS_W:.0f} W continuous; mast {H_MAST_M:.0f} m, {G_MAST_DBI:.0f} dBi; radio horizon to {pd.H_AGL_DESIGN:,.0f} m AGL {D_HORIZON_M/1e3:.0f} km "
          f"(C2 reaches less: sys c2_budget); mesh ground reach {R_MESH_GND_M/1e3:.0f} km")
    _hdr("5. EMISSION DISCIPLINE")
    for e, a, b, c in EMISSIONS:
        print(f"  {e:13s} pre-launch: {a}; airborne: {b}; silent: {c}")
    _hdr("6. SET-UP (ASSUMED)")
    for item, q, m in KIT:
        print(f"  {q} x {item:36s} {q*m:5.1f} kg")
    print(f"  relocate = {T_RELOCATE_MIN:.0f} min; {OWNER_LINE}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(N_SEATS == len(SEATS), "one seat definition per crew member of the shift")
    for seat, _, cmds, _ in SEATS:
        ok(len(_known(cmds)) == len(cmds), f"{seat}: every command names a modes.COMMANDS entry")
    all_cmds = {c for _, _, cmds, _ in SEATS for c in cmds}
    ok(len(all_cmds) == sum(len(c) for _, _, c, _ in SEATS), "no command is owned by two seats")
    ok(all_cmds == set(COMMAND_IDS), "every modes command has exactly one seat")
    ok(not any("home" in r[0].lower() for r in modes.COMMANDS), "no command returns to home (nav policy)")
    ok(abs(KIT_KG - sum(q * m for _, q, m in KIT)) < 1e-9, "kit mass sums")
    ok(D_HORIZON_M > R_MESH_GND_M, "the C2 horizon exceeds the mesh ground radius (mesh is rate-limited before horizon-limited)")
    ok(len({r[0] for r in REQUIREMENTS}) == len(REQUIREMENTS), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `gcs`: THE GROUND CONTROL STATION DEFINITION (revision 13)")
    report()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        print(f"  {t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
