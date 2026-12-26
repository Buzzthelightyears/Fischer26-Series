#!/usr/bin/env python3
"""
Fischer 26E — FLIGHT-CONTROLLER BEHAVIOUR: MODES, THE SORTIE STATE MACHINE, FAILSAFES
AND THE OPERATOR'S COMMAND SET, LAYER 3 (`modes`)
=====================================================================================

Revision 8 (operator question 2026-11-01: "flight controller behaviour and modes;
remote-control functions"). `fcs` designs the control laws, `ardu` maps them onto
ArduPlane parameters and `nav` sets the denial policy. None of them says what the
autopilot DOES: which mode it is in during each phase of the sortie, what moves it
from one to the next, what every failure makes it do, and what the people on the
ground can tell it. This module is that definition, built on the package's own
numbers and checked against the parameter rows `ardu` writes.

WHAT THIS IS
------------
* 1. The mode set: which ArduPlane modes the 26E uses, for what, and which it
  never enters airborne, with the mode numbers of the target build.
* 2. The sortie as a state machine: phase, mode, what enters it, what leaves it,
  the time the phase takes (`ops` timeline) and the altitude it owns (`rec`).
* 3. The failsafe matrix: every event the autopilot can detect, how it detects
  it, what it does, which parameter or script carries it, and what the result
  costs (energy, position, a canopy). Built on `nav`'s policy: nothing leads
  the aircraft to the launch site.
* 4. Arming without GNSS: the origin, the checks and the bitmask.
* 5. The operator's command set over MAVLink (C2 915 MHz, the mesh): what the
  ground can do, with the message or command that does it and its guard.
* 6. The RC handset: ground tests and the FBWA flight-test phase only; its aux
  functions; why no RC receiver flies on an operational sortie.
* 7. The parameter rows this file issues to `ardu` (modes, fence, arming,
  RC-less operation) and the flight-test overlay that puts the RC back.

WHAT THIS IS NOT
----------------
Not flight software and not a HIL result: the state machine and the matrix are
a specification the parameter file and the Lua scripts implement, and R-MODES
requirements name the bench and HIL tests that prove them. Mode numbers, aux
function numbers and bitmask bits are ArduPilot facts of the Plane-4.7 line and
are CITED to its parameter documentation; `research/r9` is the place to re-check
them against the exact build (R-ARDU).

METHOD AND SOURCES
------------------
ArduPlane mode enumeration (Plane/mode.h: MANUAL 0, CIRCLE 1, STABILIZE 2,
FBWA 5, AUTOTUNE 8, AUTO 10, RTL 11, LOITER 12, TAKEOFF 13, GUIDED 15);
RC_OPTIONS and ARMING_CHECK bits from the 4.7 parameter list; MAVLink
commands from common.xml (DO_PARACHUTE 208, DO_SET_MODE 176, NAV_RALLY_POINT
5100, SET_GPS_GLOBAL_ORIGIN message 48). Everything numeric about the aircraft
is imported.
"""
import math
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_fcs as fcs
import fischer26e_rec as rec
import fischer26e_ops as ops
import fischer26e_sys as sysm
import fischer26e_nav as nav

G0 = pd.G0
MTOW = pd.MTOW
S_PER_H = 3600.0
S_PER_MIN = 60.0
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


# ───────────────────────────────────────────── 1. the mode set (ArduPlane, CITED)
MODE_NUM = dict(MANUAL=0, CIRCLE=1, STABILIZE=2, FBWA=5, AUTOTUNE=8, AUTO=10, RTL=11, LOITER=12, TAKEOFF=13, GUIDED=15)
MODES_USED = [
    ("AUTO", "the sortie, rail to canopy: NAV_TAKEOFF on the rail, the climb loiter, the transit, the station "
             "loiter (NAV_LOITER_TIME), the DO_CHANGE_SPEED glide, the rally loiter; the Lua releases the canopy there",
     "operations"),
    ("LOITER", "HOLD: the operator freezes the aircraft where it is (a station re-plan, a deconfliction, a mapping "
               "leg deferred by would_break_link_to); RESUME returns it to AUTO at the same mission item", "operations"),
    ("GUIDED", "GOTO: the operator points the aircraft at a position and height (a new station, a new rally, a "
               "cued look); the mission is resumed with RESUME", "operations"),
    ("RTL", "energy-low only: resolves to the RALLY point (RALLY_TOTAL 1, nav), never to home; also the operator's "
            "early-recover command", "operations"),
    ("CIRCLE", "where ArduPlane puts itself with no position solution at all (EKF and DCM both without a fix): a "
               "constant-bank circle on attitude alone; the time ceiling still releases the canopy (nav R-NAV-5)",
     "fallback, never commanded"),
    ("FBWA", "flight test only, RC handset inside RC line of sight: attitude-stabilised hand flying for the first "
             "flights and the trim test (A-39)", "flight test"),
    ("AUTOTUNE", "flight test only: ArduPlane's own rate-loop tuning on top of fcs's gains (R-ARDU-3)", "flight test"),
    ("MANUAL", "bench and surface checks only, disarmed; PROHIBITED airborne: a 65 kg aircraft at 1.3 Vs is not "
               "hand-flown without stabilisation", "ground"),
]
MODES_NEVER_AIRBORNE = ("MANUAL", "STABILIZE", "TAKEOFF")
FLTMODE_SET_OPS = ("AUTO", "LOITER", "RTL", "GUIDED", "FBWA", "FBWA")       # FLTMODE1..6 (RC-less: slots are MAVLink targets)
FLTMODE_SET_TEST = ("FBWA", "FBWA", "AUTO", "LOITER", "RTL", "FBWA")       # the handset's switch in flight test


# ───────────────────────────────────────────── 2. the sortie as a state machine
T_PREFLIGHT_S = ops.T_PREFLIGHT_S
T_COOLDOWN_S = ops.T_COOLDOWN_S
T_LAUNCH_S = sysm.T_LAUNCH_S
T_CLIMB_S = pd.MISSION["t_climb"]
T_STATION_S = pd.T_ONSTATION_REQ * S_PER_H
T_DESC_S = pd.MISSION["t_desc"]
T_RALLY_S = nav.T_RALLY_S
T_CANOPY_S = ops.DESCENT_NOM["t"]
T_POSTLAND_S = sysm.T_POSTLAND_S
H_DEPLOY_NOM = rec.H_DEPLOY_NOM
H_MIN_UPSET = rec.H_MIN_UPSET
H_STATION = pd.H_AGL_DESIGN
T_CEILING_S = nav.T_DEPLOY_CEILING_S
T_CHUTE_SEQ_S = rec.T_SEQ

STATES = [
    # (phase, mode, enters on, leaves on, duration s, altitude band m AGL)
    ("0 ground: pre-flight", "disarmed (MANUAL for surface checks)",
     "pack in, umbilical on, rail loaded", "checks pass, EKF origin set from the surveyed launch point, ARM",
     T_PREFLIGHT_S, (0.0, 0.0)),
    ("0b ground: cool-down", "disarmed", "cryocooler on the umbilical", "turret cold, bay warm (env 8a)", T_COOLDOWN_S, (0.0, 0.0)),
    ("1 rail", "AUTO / NAV_TAKEOFF", "ARM in AUTO, ground crew fires the rail; throttle on at TKOFF_THR_MINACC",
     "NAV_TAKEOFF complete at rec.H_MIN_UPSET", T_LAUNCH_S, (0.0, H_MIN_UPSET)),
    ("2 climb", "AUTO / NAV_LOITER_TO_ALT over the field", "takeoff complete", "station height reached",
     T_CLIMB_S, (H_MIN_UPSET, H_STATION)),
    ("3 transit", "AUTO / NAV_WAYPOINT", "climb complete", "station centre reached", None, (H_STATION, H_STATION)),
    ("4 station", "AUTO / NAV_LOITER_TIME (HOLD = LOITER, GOTO = GUIDED, RESUME = AUTO)", "station centre",
     "loiter time elapsed, or RTL on energy low, or the operator's early-recover", T_STATION_S, (H_STATION, H_STATION)),
    ("5 glide", "AUTO / DO_CHANGE_SPEED then NAV_LOITER_TO_ALT at the rally", "loiter time elapsed",
     "rally point reached at RTL_ALTITUDE", T_DESC_S + T_RALLY_S, (H_STATION, H_DEPLOY_NOM)),
    ("6 rally loiter", "AUTO (or RTL) / loiter at RTL_ALTITUDE", "at the rally point",
     "Lua: inside 1.5 loiter radii, height and speed held 10 s -> release; or the time ceiling", None,
     (H_DEPLOY_NOM, H_DEPLOY_NOM)),
    ("7 release", "CHUTE sequence (motor braked, prop folded, hatch) then canopy", "Lua release / DO_PARACHUTE 2 / CRT_SINK",
     "line stretch", T_CHUTE_SEQ_S, (H_DEPLOY_NOM, H_DEPLOY_NOM)),
    ("8 under canopy", "AUTO with throttle disabled by the CHUTE", "canopy open", "touchdown (airbag), DISARM by the land "
     "detector or the ground crew", T_CANOPY_S, (H_DEPLOY_NOM, 0.0)),
    ("9 post-landing", "disarmed", "touchdown", "download, safe cutters, power down", T_POSTLAND_S, (0.0, 0.0)),
]
T_SORTIE_PLANNED_S = T_LAUNCH_S + T_CLIMB_S + T_STATION_S + T_DESC_S + T_RALLY_S


# ───────────────────────────────────────────── 3. the failsafe matrix
P_AIRDATA_RATIO = fcs.AIR_DATA["P_ratio"]          # x cruise power on synthetic airspeed (fcs)
GLIDE_RANGE_M = fcs.GLIDE_RANGE_M                  # m, motor-out glide from the station to the deployment floor (fcs)
GLIDE_T_S = fcs.GLIDE["t"]
RALLY_RANGE_M = nav.RALLY_RANGE_DESIGN_M
E_RALLY_WH = nav.E_RALLY_WH
LAMBDA = sysm.LAMBDA                               # per FH, sys's ASSUMED class figures
P_CHUTE_FAIL = sysm.P_CHUTE_FAIL

FAILSAFES = [
    # (event, detection, action, carried by, cost / note)
    ("C2 link lost (915 MHz)", "no MAVLink heartbeat on the C2 port", "Continue the mission (no RTL)",
     "FS_GCS_ENABL 1, FS_SHORT/LONG_ACTN 0 (nav)", "none; telemetry falls to the mesh path"),
    ("mesh link lost", "no heartbeat on the mesh port", "Continue; the radio drops to its lowest operating point and the "
     "second band (5.8 GHz) is keyed (aj 6a)", "same; Jetson radio manager", "none; relay role suspended until it returns"),
    ("both links lost", f"no heartbeat on either for FS_LONG_TIMEOUT {nav.FS_LONG_TIMEOUT_S:.0f} s", "Continue; the "
     "sortie ends at the rally point on its planned timeline", "nav section 6; Lua time ceiling", "none (nav)"),
    ("GNSS lost or jammed", "EKF GPS innovation / no fix", "nothing changes: the image chain (source set 1) is the default and "
     "GNSS is only ever taken as set 2 when the Jetson validates it (rev 10, aj R-AJ-8); DR between fixes", "EK3_SRC1_* (nav section 8)",
     f"{nav.TRN_SIGMA_M:.0f} m on the image chain; {nav.DR_SIGMA_OUTAGE_M:,.0f} m after {nav.T_LINK_OUTAGE_DESIGN_S/S_PER_MIN:.0f} min of DR"),
    ("GNSS spoofed", "fix inconsistent with the image chain / OSNMA fail (Jetson)", "set 1 held; the fix is logged as a spoofing event and never selected",
     "Jetson nav manager + Lua (aj R-AJ-8)", "as above"),
    ("Jetson external nav lost", "no VISION_POSITION_ESTIMATE for 5 s", "Lua selects set 2 (GNSS, if a validated fix was held "
     "before the loss) else set 3 (DR on airspeed, wind and compass); time ceiling still fires", "Lua ahrs:set_posvelyaw_source_set",
     f"DR at {fcs.DR_DRIFT_M_PER_MIN:.0f} m/min"),
    ("EKF position unhealthy (no fix of any kind)", "EKF variances / DCM without position", "CIRCLE on attitude "
     "alone; the Lua time ceiling releases the canopy where it is", "ArduPlane fallback; nav R-NAV-5",
     f"zone of {nav.ZONE_R_DR_SORTIE_M/1e3:.1f} km on DR alone"),
    ("airspeed sensor failed / iced", "ARSPD consistency with the EKF wind (ARSPD_OPTIONS) or SCR_USER2",
     "synthetic airspeed; fly fcs's floor", "ARSPD_OPTIONS; fischer26e_icing.lua",
     f"{P_AIRDATA_RATIO:.2f}x cruise power until the probe clears (fcs)"),
    ("battery low", "BATT_LOW_MAH", "RTL -> the RALLY point (never home)", "BATT_FS_LOW_ACT 1 + RALLY_TOTAL 1",
     f"the rally leg's {E_RALLY_WH:.0f} Wh is inside the threshold (ardu)"),
    ("battery critical", "BATT_CRT_MAH", "canopy where it is", "BATT_FS_CRT_ACT 5", "an off-zone landing"),
    ("fence breach (the no-fly line)", "FENCE polygon / altitude", "RTL -> rally", "FENCE_ACTION 1 (RTL = rally)",
     "the station is lost for the sortie"),
    ("motor / ESC failure", "ESC telemetry rpm 0 with throttle > 0 for 3 s (Lua)", "glide at best L/D to the rally "
     "if inside the glide range, else canopy", "fischer26e_motorout.lua (R-MODES-4, not yet written)",
     f"glide {GLIDE_RANGE_M/1e3:.0f} km from the station to the floor in {GLIDE_T_S/S_PER_MIN:.0f} min (fcs); "
     f"rally {RALLY_RANGE_M/1e3:.0f} km"),
    ("servo / control failure", "EKF attitude error, or sink above CHUTE_CRT_SINK", "canopy", "CHUTE_CRT_SINK (ardu)",
     f"P(canopy fails) {P_CHUTE_FAIL:.0e} per deployment (sys, ASSUMED)"),
    ("upset / excessive sink", "CHUTE_CRT_SINK for 1 s", "canopy", "CHUTE_CRT_SINK", "deployment above the floor only by chance"),
    ("time ceiling", f"{T_CEILING_S/S_PER_H:.2f} h after arming (Lua)", "canopy where it is", "fischer26e_recovery.lua",
     "the last line of defence against a fly-away under denial (nav)"),
    ("over-temperature (ESC, Jetson, pack)", "ESC / Jetson / BMS telemetry", "reduce: mapping off, radio to the lower "
     "tier, then RTL -> rally", "Jetson mission manager (R-MODES-5)", "A-46's winding is the case that matters"),
    ("RC lost", "no RC receiver fitted on operations (section 6); in flight test THR_FAILSAFE 1", "operations: "
     "nothing; flight test: FS_SHORT/LONG = Continue in AUTO, else LOITER", "THR_FAILSAFE, FS_*_ACTN", "none"),
]


# ───────────────────────────────────────────── 4. arming without GNSS
# ARMING_CHECK bitmask (ArduPilot parameter list, CITED): 1 all, 2 baro, 4 compass, 8 GPS lock, 16 INS,
# 32 parameters, 64 RC, 128 board voltage, 256 battery, 512 airspeed, 1024 logging, 2048 safety switch,
# 4096 GPS configuration, 8192 system, 16384 mission, 32768 rangefinder.
ARMING_BITS = dict(baro=2, compass=4, gps_lock=8, ins=16, params=32, rc=64, board_v=128, battery=256,
                   airspeed=512, logging=1024, safety=2048, gps_config=4096, system=8192, mission=16384)
ARMING_CHECK_OPS = sum(v for k, v in ARMING_BITS.items() if k not in ("gps_lock", "gps_config", "rc"))
ARMING_CHECK_TEST = sum(v for k, v in ARMING_BITS.items() if k not in ("gps_lock", "gps_config"))
MAV_SET_GPS_GLOBAL_ORIGIN = 48      # MAVLink message id (common.xml), CITED
ORIGIN_SIGMA_M = 1.0                # m, the surveyed launch point (a map and a tape; a GNSS fix from before the jamming) — ASSUMED


# ───────────────────────────────────────────── 5. the operator's command set (MAVLink)
MAV_CMD = dict(DO_SET_MODE=176, DO_PARACHUTE=208, DO_CHANGE_SPEED=178, NAV_RALLY_POINT=5100, COMPONENT_ARM_DISARM=400,
               DO_SET_SERVO=183, DO_MOUNT_CONTROL=205, DO_DIGICAM_CONTROL=203, MISSION_START=300, DO_JUMP=177,
               DO_SET_HOME=179, DO_REPOSITION=192, DO_FENCE_ENABLE=207, DO_SET_RELAY=181)
COMMANDS = [
    # (name, who, what it does, how (message / command), guard)
    ("UPLOAD mission / rally / fence", "GCS, pre-flight", "the sortie, its rally point and the no-fly polygon",
     "MISSION protocol (mission, rally and fence types)", "disarmed; the rally point is mandatory (RALLY_TOTAL 1)"),
    ("SET ORIGIN", "GCS, pre-flight", "the EKF origin from the surveyed launch point: the only absolute position "
     "the aircraft gets all day under denial", f"SET_GPS_GLOBAL_ORIGIN (msg {MAV_SET_GPS_GLOBAL_ORIGIN})",
     f"before ARM; sigma {ORIGIN_SIGMA_M:.0f} m ASSUMED"),
    ("ARM", "GCS (or the handset in flight test)", "arms in AUTO; the rail is fired by the crew, the throttle comes "
     "on at TKOFF_THR_MINACC", f"COMPONENT_ARM_DISARM ({MAV_CMD['COMPONENT_ARM_DISARM']})",
     f"ARMING_CHECK {ARMING_CHECK_OPS} (no GPS, no RC); the recovery script armed (SCR_USER1)"),
    ("RAIL ABORT", "crew, on the rail", "disarm before the rail fires", "COMPONENT_ARM_DISARM 0, or the rail's own "
     "interlock (ops)", "on the rail only"),
    ("HOLD", "GCS, in flight", "LOITER where it is", f"DO_SET_MODE ({MAV_CMD['DO_SET_MODE']}) LOITER {MODE_NUM['LOITER']}",
     "energy: the hold is station time"),
    ("RESUME", "GCS", "back to AUTO at the current mission item", f"DO_SET_MODE AUTO {MODE_NUM['AUTO']}", "-"),
    ("GOTO", "GCS", "a position and height (new station, cued look)", f"GUIDED {MODE_NUM['GUIDED']} + "
     f"DO_REPOSITION ({MAV_CMD['DO_REPOSITION']})", "inside the fence; energy_to_rally checked on the Jetson"),
    ("RE-PLAN RALLY", "GCS", "a new rally point for this sortie", f"rally upload (NAV_RALLY_POINT {MAV_CMD['NAV_RALLY_POINT']})",
     "the Lua re-reads it; must stay inside the rally leg's energy (nav)"),
    ("RECOVER NOW", "GCS", "end the sortie: RTL -> rally", f"DO_SET_MODE RTL {MODE_NUM['RTL']}", "-"),
    ("DEPLOY NOW", "GCS", "canopy where it is", f"DO_PARACHUTE ({MAV_CMD['DO_PARACHUTE']}) param1 = 2 (release)",
     f"above rec's floor {H_MIN_UPSET:.0f} m AGL unless the aircraft is already lost"),
    ("EMCON", "GCS or pre-planned", "radio silence: the mesh and C2 transmitters keyed off, the Starlink off; the "
     "mission continues silent; the aircraft re-keys on schedule or on the Lua's time", "Jetson (sys 3b buffer-and-burst); "
     f"DO_SET_RELAY ({MAV_CMD['DO_SET_RELAY']}) to the radio PA enable", "the same Continue policy as a link loss"),
    ("MAPPING LEG accept / defer", "operator or Jetson", "a mapping waypoint that would break the relay "
     "(relay.would_break_link_to)", "mission item flag in the Jetson's plan", "relay has priority (R-RELAY-1)"),
    ("GIMBAL", "operator", "point, zoom, record", f"DO_MOUNT_CONTROL ({MAV_CMD['DO_MOUNT_CONTROL']}) / gimbal protocol v2",
     "isr's jitter and look limits"),
    ("RADIO TIER / POWER", "operator", "the mesh radio's power level and waveform (sys.RADIO_TIERS)", "radio API via "
     "the Jetson (vendor-specific)", "R-RELAY-2; never the vendor's cloud"),
    ("MODE OVERRIDE to FBWA", "test pilot, flight test only", "hand flying", "handset switch (FLTMODE) or DO_SET_MODE",
     "RC line of sight; prohibited on operations"),
]


# ───────────────────────────────────────────── 6. the RC handset (flight test only)
# RC_OPTIONS (ArduPilot parameter list, CITED; re-check against the exact build, R-ARDU): 21 parachute enable,
# 22 parachute release, 31 motor emergency stop, 41 arm/disarm, 65 GPS disable, 153 arm/disarm (4.2+),
# 90 EKF source set select (3-position).
RC_OPTION = dict(parachute_enable=21, parachute_release=22, motor_estop=31, arm_disarm=153, gps_disable=65,
                 ekf_source_set=90)
RC_HANDSET_FUNCTIONS = [
    ("mode switch (FLTMODE1-6)", FLTMODE_SET_TEST, "the handset's 6-position switch in flight test"),
    ("ARM/DISARM", RC_OPTION["arm_disarm"], "rudder-arming disabled (ARMING_RUDDER 0): a pusher with a folded prop"),
    ("parachute ENABLE / RELEASE", (RC_OPTION["parachute_enable"], RC_OPTION["parachute_release"]),
     "the test pilot's manual canopy; the same aux 22 the Lua drives"),
    ("motor E-STOP", RC_OPTION["motor_estop"], "ground runs and the rail abort with the handset"),
    ("GPS DISABLE", RC_OPTION["gps_disable"], "the denied-navigation test (R-NAV-1): the fix is dropped in flight on a switch"),
    ("EKF SOURCE SET", RC_OPTION["ekf_source_set"], "forces set 1 (GNSS) or set 2 (image chain) for the test"),
]
RC_LOS_RANGE_M = 3.0e3      # m, the handset's useful line-of-sight range at 2.4 GHz with a 2 dBi whip — ASSUMED class figure
RC_RX_MASS_KG = 0.015       # kg, a 2.4 GHz diversity receiver — ASSUMED class figure
RC_RX_W = 0.3               # W — ASSUMED class figure
F_RC_HZ = 2.4e9             # Hz, the handset band (CITED: the common 2.4 GHz hobby link)
F_MESH_HZ = sysm.RADIO_TIERS[sysm.RADIO_BASELINE]["f_hz"]     # the mesh radio's band (sys)
RC_SHARES_MESH_BAND = abs(F_RC_HZ - F_MESH_HZ) < 0.2e9


# ───────────────────────────────────────────── 7. the parameter rows this file issues
AP_FENCE_ACTION_RTL = 1     # FENCE_ACTION 1 = RTL (ArduPlane), CITED
AP_FENCE_TYPE_ALT_POLY = 1 + 4   # bit 0 max altitude + bit 2 polygon (FENCE_TYPE bitmask), CITED
AP_THR_FAILSAFE_OFF = 0     # THR_FAILSAFE 0 = no RC failsafe (no receiver), CITED
AP_THR_FAILSAFE_ON = 1
AP_ARMING_RUDDER_OFF = 0
AP_ARSPD_OPTIONS = 3        # bit 0 disable on consistency failure + bit 1 re-enable when consistent, CITED
FENCE_ALT_MAX_M = math.ceil(pd.H_AGL_DESIGN * 1.1 / 100.0) * 100.0   # m, 10% above the station — ASSUMED margin


def mode_rows():
    """(name, value, format, source): the rows ardu appends (operations)."""
    rows = []
    for i, m in enumerate(FLTMODE_SET_OPS, 1):
        rows.append((f"FLTMODE{i}", MODE_NUM[m], "d", f"modes: {m} (RC-less: a MAVLink mode target, section 1)"))
    rows += [
        ("INITIAL_MODE", MODE_NUM["AUTO"], "d", "modes: the aircraft boots in AUTO; the rail is flown by NAV_TAKEOFF"),
        ("ARMING_CHECK", ARMING_CHECK_OPS, "d", "modes section 4: all checks except GPS lock, GPS config and RC (none fitted)"),
        ("ARMING_RUDDER", AP_ARMING_RUDDER_OFF, "d", "modes: no rudder arming on a pusher"),
        ("THR_FAILSAFE", AP_THR_FAILSAFE_OFF, "d", "modes section 6: no RC receiver on an operational sortie"),
        ("ARSPD_OPTIONS", AP_ARSPD_OPTIONS, "d", "modes section 3: airspeed dropped on inconsistency, restored when consistent"),
        ("FENCE_ENABLE", 1, "d", "modes: the no-fly line and the altitude cap"),
        ("FENCE_TYPE", AP_FENCE_TYPE_ALT_POLY, "d", "polygon + max altitude"),
        ("FENCE_ACTION", AP_FENCE_ACTION_RTL, "d", "RTL = the rally point (RALLY_TOTAL 1), never home"),
        ("FENCE_ALT_MAX", FENCE_ALT_MAX_M, ".0f", "10% above the station (ASSUMED margin)"),
    ]
    return rows


def flight_test_overlay():
    """Rows that put the handset back for the flight-test phase (a separate file, never loaded for operations)."""
    rows = [(f"FLTMODE{i}", MODE_NUM[m], "d", f"flight test: {m} on the handset switch") for i, m in enumerate(FLTMODE_SET_TEST, 1)]
    rows += [
        ("INITIAL_MODE", MODE_NUM["FBWA"], "d", "flight test: boots in FBWA for the hand-flown first flights"),
        ("ARMING_CHECK", ARMING_CHECK_TEST, "d", "flight test: RC check back on"),
        ("THR_FAILSAFE", AP_THR_FAILSAFE_ON, "d", "flight test: RC failsafe on"),
        ("RC7_OPTION", RC_OPTION["arm_disarm"], "d", "arm/disarm switch"),
        ("RC8_OPTION", RC_OPTION["parachute_release"], "d", "manual canopy"),
        ("RC9_OPTION", RC_OPTION["motor_estop"], "d", "motor emergency stop"),
        ("RC10_OPTION", RC_OPTION["gps_disable"], "d", "GPS disable for the denied-navigation test (R-NAV-1)"),
        ("RC11_OPTION", RC_OPTION["ekf_source_set"], "d", "EKF source set select"),
    ]
    return rows


MODE_ROWS = mode_rows()
FLIGHT_TEST_ROWS = flight_test_overlay()


# ───────────────────────────────────────────── requirements and assumptions
REQUIREMENTS = [
    ("R-MODES-1", "ardu/HIL", "The state machine of section 2 is flown end to end in HIL on the flight controller "
                              "with the Jetson in the loop: every transition on its trigger, no transition on any "
                              "other, and the sortie timeline within 5% of ops's."),
    ("R-MODES-2", "ardu/HIL", "Every row of the failsafe matrix is injected in HIL (each link cut, GNSS cut, spoofed "
                              "fix, external nav cut, airspeed frozen, battery thresholds, fence, ESC rpm 0, time "
                              "ceiling) and produces the stated action and no other; no injected event brings the "
                              "aircraft within the rally stand-off of the launch site."),
    ("R-MODES-3", "ardu", "Arming without GNSS on the bench: origin set by SET_GPS_GLOBAL_ORIGIN, "
                          f"ARMING_CHECK {ARMING_CHECK_OPS}, arms in AUTO, and refuses to arm without the origin, "
                          "without the rally point and without SCR_USER1."),
    ("R-MODES-4", "ardu", "Write and prove fischer26e_motorout.lua: ESC telemetry rpm 0 with throttle commanded for "
                          "3 s declares a motor failure; glide to the rally at best L/D if the Jetson's energy/range "
                          f"check says it is inside {GLIDE_RANGE_M/1e3:.0f} km, else release the canopy above the floor."),
    ("R-MODES-5", "sys/software", "The Jetson's mission manager owns the degradation ladder (mapping off, radio tier "
                                   "down, then RTL to the rally) on the telemetry thresholds A-46 and env set; "
                                   "the flight controller never depends on the Jetson for a safe recovery."),
    ("R-MODES-6", "ops", "No RC receiver on an operational airframe; the flight-test overlay is loaded only on a "
                         "test airframe with the handset present, and the two parameter sets are hash-checked at "
                         "pre-flight (the 26E-LE manifest)."),
    ("R-MODES-7", "research/r9", "Re-check every mode number, RC_OPTION and ARMING_CHECK bit of this file against the "
                                 "exact Plane build's parameter list before the HIL (R-ARDU)."),
]

ASSUMPTIONS = [
    (f"ORIGIN_SIGMA_M {ORIGIN_SIGMA_M:.0f} m", "the surveyed launch point under denial"),
    (f"RC_LOS_RANGE_M {RC_LOS_RANGE_M/1e3:.0f} km, RC_RX_MASS_KG {RC_RX_MASS_KG*1e3:.0f} g, RC_RX_W {RC_RX_W:.1f} W",
     "handset class figures, flight test only"),
    (f"FENCE_ALT_MAX_M {FENCE_ALT_MAX_M:.0f} m", "10% above the station"),
    ("motor failure declared at rpm 0 with throttle > 0 for 3 s", "R-MODES-4's script"),
    ("external nav declared lost after 5 s", "EKF fallback timing"),
    ("mode numbers, RC_OPTION values, ARMING_CHECK bits, MAVLink ids", "ArduPilot facts CITED to the 4.7 parameter list and common.xml; R-MODES-7 re-checks them"),
]


# ───────────────────────────────────────────── report
def report():
    _hdr("0. SUMMARY — what the autopilot does")
    _wrap(f"The 26E flies the whole sortie in AUTO, {T_SORTIE_PLANNED_S/S_PER_H:.2f} h from the rail to the rally loiter, "
          f"and the only modes an operator commands are LOITER (hold), GUIDED (go to) and RTL (recover now, which goes to "
          f"the rally point and never home). It arms without GNSS on a surveyed origin (ARMING_CHECK {ARMING_CHECK_OPS}), "
          f"carries no RC receiver on operations, and treats every link loss as Continue. {len(FAILSAFES)} events are "
          f"defined with a detection, an action and the parameter or script that carries it; two of the scripts "
          f"(motor-out, the Jetson's degradation ladder) are requirements, not code. The time ceiling "
          f"({T_CEILING_S/S_PER_H:.2f} h after arming) is the last line against a fly-away. The handset exists for "
          f"the bench and the FBWA flight-test phase inside {RC_LOS_RANGE_M/1e3:.0f} km, on a separate parameter overlay; "
          f"it shares the mesh radio's {F_MESH_HZ/1e9:.1f} GHz band, one more reason it does not fly on operations.")

    _hdr("1. THE MODE SET (ArduPlane mode numbers CITED)")
    for m, what, use in MODES_USED:
        _wrap(f"{m} ({MODE_NUM[m]}) [{use}]: {what}")
    print(f"  never airborne: {', '.join(MODES_NEVER_AIRBORNE)}.  FLTMODE1-6 operations: "
          + ", ".join(FLTMODE_SET_OPS) + "; flight test: " + ", ".join(FLTMODE_SET_TEST))

    _hdr("2. THE SORTIE AS A STATE MACHINE (ops timeline, rec floors, nav rally)")
    print(f"  {'phase':24s}{'mode':44s}{'duration':>10s}{'m AGL':>14s}")
    for ph, mode, ent, lv, t, band in STATES:
        dur = f"{t/S_PER_MIN:.1f} min" if t is not None else "-"
        print(f"  {ph:24s}{mode[:43]:44s}{dur:>10s}{band[0]:7.0f}-{band[1]:<6.0f}")
        _wrap(f"enters: {ent}.  leaves: {lv}.", indent="      ")
    print(f"  planned airborne time {T_SORTIE_PLANNED_S/S_PER_H:.2f} h; the Lua's time ceiling {T_CEILING_S/S_PER_H:.2f} h (nav)")

    _hdr("3. THE FAILSAFE MATRIX — nothing leads the aircraft to the launch site")
    for ev, det, act, by, cost in FAILSAFES:
        _wrap(f"* {ev}: detected by {det}. ACTION: {act}. Carried by {by}. Cost: {cost}.")
    _wrap(f"Rates behind the matrix (sys, ASSUMED class figures, per FH): " +
          ", ".join(f"{k} {v:.0e}" for k, v in LAMBDA.items()) + f"; canopy {P_CHUTE_FAIL:.0e} per deployment.")

    _hdr("4. ARMING WITHOUT GNSS")
    print(f"  ARMING_CHECK operations {ARMING_CHECK_OPS} = all minus GPS lock ({ARMING_BITS['gps_lock']}), GPS config "
          f"({ARMING_BITS['gps_config']}) and RC ({ARMING_BITS['rc']}); flight test {ARMING_CHECK_TEST} (RC back on)")
    _wrap(f"The EKF needs an origin to navigate at all: it is set from the surveyed launch point by SET_GPS_GLOBAL_ORIGIN "
          f"(message {MAV_SET_GPS_GLOBAL_ORIGIN}) before arming, sigma {ORIGIN_SIGMA_M:.0f} m (ASSUMED). That origin is "
          "the anchor of nav's VIO chain and the datum of the image chain; the rally point and the fence are relative "
          "to it in the aircraft's mind, so a wrong origin moves the recovery zone by the same error.")

    _hdr("5. THE OPERATOR'S COMMAND SET (MAVLink over the C2 and the mesh)")
    for name, who, what, how, guard in COMMANDS:
        _wrap(f"* {name} [{who}]: {what}. How: {how}. Guard: {guard}.")
    _wrap("Every command is signed (MAVLink2 signing, 26E-RADIO-SECURITY §3) and the Cube accepts commands only from "
          "the Jetson's signed stream; the C2 radio carries the same signed stream without the Jetson in the path, so "
          "a Jetson failure does not take the operator's commands with it.")

    _hdr("6. THE RC HANDSET — ground tests and the FBWA flight-test phase only")
    for name, val, what in RC_HANDSET_FUNCTIONS:
        print(f"  {name:36s}{str(val):>18s}   {what}")
    _wrap(f"On operations no receiver is fitted: it would add {RC_RX_MASS_KG*1e3:.0f} g and {RC_RX_W:.1f} W, it shares the "
          f"{F_MESH_HZ/1e9:.1f} GHz band with the mesh radio ({'yes' if RC_SHARES_MESH_BAND else 'no'}: desense, "
          f"R-RELAY-4), its {RC_LOS_RANGE_M/1e3:.0f} km reach is irrelevant at the station, and a 65 kg aircraft at 1.3 Vs "
          "is not hand-flown. THR_FAILSAFE 0 so its absence is not a failsafe.")

    _hdr("7. PARAMETER ROWS ISSUED TO ardu (operations) AND THE FLIGHT-TEST OVERLAY")
    for name, val, fmt, src in MODE_ROWS:
        print(f"  {name:16s}{format(val, fmt):>8s}   {src}")
    print("  flight-test overlay (fischer26e_flighttest.param, never on an operational airframe):")
    for name, val, fmt, src in FLIGHT_TEST_ROWS:
        print(f"  {name:16s}{format(val, fmt):>8s}   {src}")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    ok(all(m in MODE_NUM for m, _w, _u in MODES_USED), "every used mode has a number")
    ok(all(m not in FLTMODE_SET_OPS for m in MODES_NEVER_AIRBORNE), "no prohibited mode on an operations slot")
    ok(all(m not in FLTMODE_SET_TEST for m in MODES_NEVER_AIRBORNE), "no prohibited mode on a flight-test slot")
    ok(abs(T_SORTIE_PLANNED_S - (T_LAUNCH_S + nav.T_SORTIE_S + T_RALLY_S)) < 1e-6, "planned time is nav's sortie plus the rail and the rally leg")
    ok(T_CEILING_S > T_SORTIE_PLANNED_S - T_LAUNCH_S, "the time ceiling is after the planned sortie")
    ok(all(b[0] <= H_STATION and b[1] <= H_STATION for _p, _m, _e, _l, _t, b in STATES), "no phase above the station")
    ok(not any("home" in act.lower() and "never" not in act.lower() for _e, _d, act, _b, _c in FAILSAFES),
       "no failsafe action goes home")
    ok(sum(1 for r in FAILSAFES if "canopy" in r[2].lower()) >= 4, "the canopy is the terminal action of several events")
    ok(ARMING_CHECK_OPS & ARMING_BITS["gps_lock"] == 0 and ARMING_CHECK_OPS & ARMING_BITS["rc"] == 0, "ops arming skips GPS and RC")
    ok(ARMING_CHECK_TEST == ARMING_CHECK_OPS + ARMING_BITS["rc"], "the test set adds RC only")
    ok(ARMING_CHECK_OPS & 1 == 0, "the 'all' bit is not set alongside the individual bits")
    names = [r[0] for r in MODE_ROWS]
    ok(len(names) == len(set(names)), "no row written twice")
    ok(not set(names) & set(r[0] for r in nav.ARDU_POLICY_ROWS), "no overlap with nav's rows")
    ok(dict((r[0], r[1]) for r in MODE_ROWS)["FENCE_ACTION"] == AP_FENCE_ACTION_RTL, "fence breach resolves to RTL (= rally)")
    ok(dict((r[0], r[1]) for r in MODE_ROWS)["THR_FAILSAFE"] == AP_THR_FAILSAFE_OFF
       and dict((r[0], r[1]) for r in FLIGHT_TEST_ROWS)["THR_FAILSAFE"] == AP_THR_FAILSAFE_ON, "RC failsafe off on ops, on in test")
    ok(FENCE_ALT_MAX_M > pd.H_AGL_DESIGN, "the fence cap is above the station")
    ok(any(c[0] == "DEPLOY NOW" for c in COMMANDS) and any(c[0] == "EMCON" for c in COMMANDS), "manual canopy and EMCON exist")
    ok(RC_SHARES_MESH_BAND == (abs(F_RC_HZ - F_MESH_HZ) < 0.2e9), "band-sharing flag consistent")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `modes`: FLIGHT-CONTROLLER BEHAVIOUR, MODES, FAILSAFES, COMMAND SET (revision 8)")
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
