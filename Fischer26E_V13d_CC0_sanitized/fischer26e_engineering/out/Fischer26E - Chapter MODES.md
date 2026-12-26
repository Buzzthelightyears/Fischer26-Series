<a id="fischer26e-modes"></a>
<!-- page: /chapters/fischer26e-modes.html | slug: fischer26e-modes -->

```yaml
id: "F.E-MODES"
title: Fischer 26E — Flight-controller behaviour: modes, the sortie state machine, failsafes, the operator's command set
cluster: FISCHER26
source: /chapters/fischer26e-modes.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-FCS", "F.E-NAV", "F.E-REC", "F.E-OPS", "F.E-SYS"]
related: ["F.E-ARDU", "F.E-FTP"]
influences: ["F.E-ARDU", "F.E-FTP"]
status: reference
trl: 2
```

## Fischer 26E — What the autopilot does

*Source page:* `/chapters/fischer26e-modes.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-MODES
*Summary:* The flight controller's behaviour as a specification: the ArduPlane modes the 26E uses and the ones it never enters airborne, the sortie as a state machine (phase, mode, trigger in, trigger out, duration from `ops`, altitude band from `rec`), a failsafe matrix of 17 events with detection, action and the parameter or script that carries each, arming without GNSS, the operator's MAVLink command set, the RC handset's place (bench and flight test only) and the parameter rows `ardu` writes for all of it. Computed by `fischer26e_modes.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E flies the whole sortie in AUTO, 2.65 h from the rail to the rally loiter; the operator's modes are LOITER (hold), GUIDED (go to) and RTL (recover now, to the rally point, never home). It arms without GNSS on a surveyed origin (ARMING_CHECK 28598: all checks except GPS lock, GPS configuration and RC), carries no RC receiver on operations (THR_FAILSAFE 0; the handset shares the mesh radio's 2.4 GHz band and a 65 kg aircraft at 1.3 Vs is not hand-flown), and treats every link loss as *Continue* (`nav`). Every detectable failure has one action and none of them leads to the launch site; four end in the canopy, and the Lua time ceiling 2.97 h after arming is the last line against a fly-away under denial. Two scripts are still requirements, not code: the motor-out glide-to-rally (R-MODES-4) and the Jetson's degradation ladder (R-MODES-5). A flight-test overlay (`fischer26e_flighttest.param`) puts the handset, FBWA and the GPS-disable switch back for the first flights and is never loaded on an operational airframe (R-MODES-6). Mode numbers, aux functions and bitmask bits are ArduPilot facts cited to the 4.7 parameter list and re-checked against the exact build before HIL (R-MODES-7).

### The sortie as a state machine

| phase | mode | enters on | leaves on | min | m AGL |
|---|---|---|---|---:|---:|
| 0 ground: pre-flight | disarmed (MANUAL for surface checks) | pack in, umbilical on, rail loaded | checks pass, EKF origin set from the surveyed launch point, ARM | 15.0 | 0–0 |
| 0b ground: cool-down | disarmed | cryocooler on the umbilical | turret cold, bay warm (env 8a) | 8.0 | 0–0 |
| 1 rail | AUTO / NAV_TAKEOFF | ARM in AUTO, ground crew fires the rail; throttle on at TKOFF_THR_MINACC | NAV_TAKEOFF complete at rec.H_MIN_UPSET | 1.0 | 0–417 |
| 2 climb | AUTO / NAV_LOITER_TO_ALT over the field | takeoff complete | station height reached | 30.2 | 417–3200 |
| 3 transit | AUTO / NAV_WAYPOINT | climb complete | station centre reached | 0.0 (-) | 3200–3200 |
| 4 station | AUTO / NAV_LOITER_TIME (HOLD = LOITER, GOTO = GUIDED, RESUME = AUTO) | station centre | loiter time elapsed, or RTL on energy low, or the operator's early-recover | 90.0 | 3200–3200 |
| 5 glide | AUTO / DO_CHANGE_SPEED then NAV_LOITER_TO_ALT at the rally | loiter time elapsed | rally point reached at RTL_ALTITUDE | 38.0 | 3200–290 |
| 6 rally loiter | AUTO (or RTL) / loiter at RTL_ALTITUDE | at the rally point | Lua: inside 1.5 loiter radii, height and speed held 10 s -> release; or the time ceiling | 0.0 (-) | 290–290 |
| 7 release | CHUTE sequence (motor braked, prop folded, hatch) then canopy | Lua release / DO_PARACHUTE 2 / CRT_SINK | line stretch | 0.0 | 290–290 |
| 8 under canopy | AUTO with throttle disabled by the CHUTE | canopy open | touchdown (airbag), DISARM by the land detector or the ground crew | 1.0 | 290–0 |
| 9 post-landing | disarmed | touchdown | download, safe cutters, power down | 5.0 | 0–0 |

### The failsafe matrix

| event | detected by | action | carried by | cost / note |
|---|---|---|---|---|
| C2 link lost (915 MHz) | no MAVLink heartbeat on the C2 port | Continue the mission (no RTL) | FS_GCS_ENABL 1, FS_SHORT/LONG_ACTN 0 (nav) | none; telemetry falls to the mesh path |
| mesh link lost | no heartbeat on the mesh port | Continue; the radio drops to its lowest operating point and the second band (5.8 GHz) is keyed (aj 6a) | same; Jetson radio manager | none; relay role suspended until it returns |
| both links lost | no heartbeat on either for FS_LONG_TIMEOUT 1200 s | Continue; the sortie ends at the rally point on its planned timeline | nav section 6; Lua time ceiling | none (nav) |
| GNSS lost or jammed | EKF GPS innovation / no fix | nothing changes: the image chain (source set 1) is the default and GNSS is only ever taken as set 2 when the Jetson validates it (rev 10, aj R-AJ-8); DR between fixes | EK3_SRC1_* (nav section 8) | 6 m on the image chain; 2,044 m after 20 min of DR |
| GNSS spoofed | fix inconsistent with the image chain / OSNMA fail (Jetson) | set 1 held; the fix is logged as a spoofing event and never selected | Jetson nav manager + Lua (aj R-AJ-8) | as above |
| Jetson external nav lost | no VISION_POSITION_ESTIMATE for 5 s | Lua selects set 2 (GNSS, if a validated fix was held before the loss) else set 3 (DR on airspeed, wind and compass); time ceiling still fires | Lua ahrs:set_posvelyaw_source_set | DR at 102 m/min |
| EKF position unhealthy (no fix of any kind) | EKF variances / DCM without position | CIRCLE on attitude alone; the Lua time ceiling releases the canopy where it is | ArduPlane fallback; nav R-NAV-5 | zone of 31.7 km on DR alone |
| airspeed sensor failed / iced | ARSPD consistency with the EKF wind (ARSPD_OPTIONS) or SCR_USER2 | synthetic airspeed; fly fcs's floor | ARSPD_OPTIONS; fischer26e_icing.lua | 1.32x cruise power until the probe clears (fcs) |
| battery low | BATT_LOW_MAH | RTL -> the RALLY point (never home) | BATT_FS_LOW_ACT 1 + RALLY_TOTAL 1 | the rally leg's 174 Wh is inside the threshold (ardu) |
| battery critical | BATT_CRT_MAH | canopy where it is | BATT_FS_CRT_ACT 5 | an off-zone landing |
| fence breach (the no-fly line) | FENCE polygon / altitude | RTL -> rally | FENCE_ACTION 1 (RTL = rally) | the station is lost for the sortie |
| motor / ESC failure | ESC telemetry rpm 0 with throttle > 0 for 3 s (Lua) | glide at best L/D to the rally if inside the glide range, else canopy | fischer26e_motorout.lua (R-MODES-4, not yet written) | glide 42 km from the station to the floor in 35 min (fcs); rally 30 km |
| servo / control failure | EKF attitude error, or sink above CHUTE_CRT_SINK | canopy | CHUTE_CRT_SINK (ardu) | P(canopy fails) 1e-02 per deployment (sys, ASSUMED) |
| upset / excessive sink | CHUTE_CRT_SINK for 1 s | canopy | CHUTE_CRT_SINK | deployment above the floor only by chance |
| time ceiling | 2.97 h after arming (Lua) | canopy where it is | fischer26e_recovery.lua | the last line of defence against a fly-away under denial (nav) |
| over-temperature (ESC, Jetson, pack) | ESC / Jetson / BMS telemetry | reduce: mapping off, radio to the lower tier, then RTL -> rally | Jetson mission manager (R-MODES-5) | A-46's winding is the case that matters |
| RC lost | no RC receiver fitted on operations (section 6); in flight test THR_FAILSAFE 1 | operations: nothing; flight test: FS_SHORT/LONG = Continue in AUTO, else LOITER | THR_FAILSAFE, FS_*_ACTN | none |

### The operator's command set

| command | who | what | how | guard |
|---|---|---|---|---|
| UPLOAD mission / rally / fence | GCS, pre-flight | the sortie, its rally point and the no-fly polygon | MISSION protocol (mission, rally and fence types) | disarmed; the rally point is mandatory (RALLY_TOTAL 1) |
| SET ORIGIN | GCS, pre-flight | the EKF origin from the surveyed launch point: the only absolute position the aircraft gets all day under denial | SET_GPS_GLOBAL_ORIGIN (msg 48) | before ARM; sigma 1 m ASSUMED |
| ARM | GCS (or the handset in flight test) | arms in AUTO; the rail is fired by the crew, the throttle comes on at TKOFF_THR_MINACC | COMPONENT_ARM_DISARM (400) | ARMING_CHECK 28598 (no GPS, no RC); the recovery script armed (SCR_USER1) |
| RAIL ABORT | crew, on the rail | disarm before the rail fires | COMPONENT_ARM_DISARM 0, or the rail's own interlock (ops) | on the rail only |
| HOLD | GCS, in flight | LOITER where it is | DO_SET_MODE (176) LOITER 12 | energy: the hold is station time |
| RESUME | GCS | back to AUTO at the current mission item | DO_SET_MODE AUTO 10 | - |
| GOTO | GCS | a position and height (new station, cued look) | GUIDED 15 + DO_REPOSITION (192) | inside the fence; energy_to_rally checked on the Jetson |
| RE-PLAN RALLY | GCS | a new rally point for this sortie | rally upload (NAV_RALLY_POINT 5100) | the Lua re-reads it; must stay inside the rally leg's energy (nav) |
| RECOVER NOW | GCS | end the sortie: RTL -> rally | DO_SET_MODE RTL 11 | - |
| DEPLOY NOW | GCS | canopy where it is | DO_PARACHUTE (208) param1 = 2 (release) | above rec's floor 417 m AGL unless the aircraft is already lost |
| EMCON | GCS or pre-planned | radio silence: the mesh and C2 transmitters keyed off, the Starlink off; the mission continues silent; the aircraft re-keys on schedule or on the Lua's time | Jetson (sys 3b buffer-and-burst); DO_SET_RELAY (181) to the radio PA enable | the same Continue policy as a link loss |
| MAPPING LEG accept / defer | operator or Jetson | a mapping waypoint that would break the relay (relay.would_break_link_to) | mission item flag in the Jetson's plan | relay has priority (R-RELAY-1) |
| GIMBAL | operator | point, zoom, record | DO_MOUNT_CONTROL (205) / gimbal protocol v2 | isr's jitter and look limits |
| RADIO TIER / POWER | operator | the mesh radio's power level and waveform (sys.RADIO_TIERS) | radio API via the Jetson (vendor-specific) | R-RELAY-2; never the vendor's cloud |
| MODE OVERRIDE to FBWA | test pilot, flight test only | hand flying | handset switch (FLTMODE) or DO_SET_MODE | RC line of sight; prohibited on operations |

### Parameter rows issued to `ardu` (operations)

| parameter | value | source |
|---|---:|---|
| `FLTMODE1` | 10 | modes: AUTO (RC-less: a MAVLink mode target, section 1) |
| `FLTMODE2` | 12 | modes: LOITER (RC-less: a MAVLink mode target, section 1) |
| `FLTMODE3` | 11 | modes: RTL (RC-less: a MAVLink mode target, section 1) |
| `FLTMODE4` | 15 | modes: GUIDED (RC-less: a MAVLink mode target, section 1) |
| `FLTMODE5` | 5 | modes: FBWA (RC-less: a MAVLink mode target, section 1) |
| `FLTMODE6` | 5 | modes: FBWA (RC-less: a MAVLink mode target, section 1) |
| `INITIAL_MODE` | 10 | modes: the aircraft boots in AUTO; the rail is flown by NAV_TAKEOFF |
| `ARMING_CHECK` | 28598 | modes section 4: all checks except GPS lock, GPS config and RC (none fitted) |
| `ARMING_RUDDER` | 0 | modes: no rudder arming on a pusher |
| `THR_FAILSAFE` | 0 | modes section 6: no RC receiver on an operational sortie |
| `ARSPD_OPTIONS` | 3 | modes section 3: airspeed dropped on inconsistency, restored when consistent |
| `FENCE_ENABLE` | 1 | modes: the no-fly line and the altitude cap |
| `FENCE_TYPE` | 5 | polygon + max altitude |
| `FENCE_ACTION` | 1 | RTL = the rally point (RALLY_TOTAL 1), never home |
| `FENCE_ALT_MAX` | 3600 | 10% above the station (ASSUMED margin) |

### Listing
```
FISCHER 26E — LAYER 3 `modes`: FLIGHT-CONTROLLER BEHAVIOUR, MODES, FAILSAFES, COMMAND SET (revision 8)

============================================================================================
0. SUMMARY — what the autopilot does
============================================================================================
  The 26E flies the whole sortie in AUTO, 2.65 h from the rail to the rally loiter, and the
  only modes an operator commands are LOITER (hold), GUIDED (go to) and RTL (recover now,
  which goes to the rally point and never home). It arms without GNSS on a surveyed origin
  (ARMING_CHECK 28598), carries no RC receiver on operations, and treats every link loss as
  Continue. 17 events are defined with a detection, an action and the parameter or script
  that carries it; two of the scripts (motor-out, the Jetson's degradation ladder) are
  requirements, not code. The time ceiling (2.97 h after arming) is the last line against a
  fly-away. The handset exists for the bench and the FBWA flight-test phase inside 3 km, on
  a separate parameter overlay; it shares the mesh radio's 2.4 GHz band, one more reason it
  does not fly on operations.

============================================================================================
1. THE MODE SET (ArduPlane mode numbers CITED)
============================================================================================
  AUTO (10) [operations]: the sortie, rail to canopy: NAV_TAKEOFF on the rail, the climb
  loiter, the transit, the station loiter (NAV_LOITER_TIME), the DO_CHANGE_SPEED glide, the
  rally loiter; the Lua releases the canopy there
  LOITER (12) [operations]: HOLD: the operator freezes the aircraft where it is (a station
  re-plan, a deconfliction, a mapping leg deferred by would_break_link_to); RESUME returns
  it to AUTO at the same mission item
  GUIDED (15) [operations]: GOTO: the operator points the aircraft at a position and height
  (a new station, a new rally, a cued look); the mission is resumed with RESUME
  RTL (11) [operations]: energy-low only: resolves to the RALLY point (RALLY_TOTAL 1, nav),
  never to home; also the operator's early-recover command
  CIRCLE (1) [fallback, never commanded]: where ArduPlane puts itself with no position
  solution at all (EKF and DCM both without a fix): a constant-bank circle on attitude
  alone; the time ceiling still releases the canopy (nav R-NAV-5)
  FBWA (5) [flight test]: flight test only, RC handset inside RC line of sight:
  attitude-stabilised hand flying for the first flights and the trim test (A-39)
  AUTOTUNE (8) [flight test]: flight test only: ArduPlane's own rate-loop tuning on top of
  fcs's gains (R-ARDU-3)
  MANUAL (0) [ground]: bench and surface checks only, disarmed; PROHIBITED airborne: a 65
  kg aircraft at 1.3 Vs is not hand-flown without stabilisation
  never airborne: MANUAL, STABILIZE, TAKEOFF.  FLTMODE1-6 operations: AUTO, LOITER, RTL, GUIDED, FBWA, FBWA; flight test: FBWA, FBWA, AUTO, LOITER, RTL, FBWA

============================================================================================
2. THE SORTIE AS A STATE MACHINE (ops timeline, rec floors, nav rally)
============================================================================================
  phase                   mode                                          duration         m AGL
  0 ground: pre-flight    disarmed (MANUAL for surface checks)          15.0 min      0-0     
      enters: pack in, umbilical on, rail loaded. leaves: checks pass, EKF origin set from
      the surveyed launch point, ARM.
  0b ground: cool-down    disarmed                                       8.0 min      0-0     
      enters: cryocooler on the umbilical. leaves: turret cold, bay warm (env 8a).
  1 rail                  AUTO / NAV_TAKEOFF                             1.0 min      0-417   
      enters: ARM in AUTO, ground crew fires the rail; throttle on at TKOFF_THR_MINACC.
      leaves: NAV_TAKEOFF complete at rec.H_MIN_UPSET.
  2 climb                 AUTO / NAV_LOITER_TO_ALT over the field       30.2 min    417-3200  
      enters: takeoff complete. leaves: station height reached.
  3 transit               AUTO / NAV_WAYPOINT                                  -   3200-3200  
      enters: climb complete. leaves: station centre reached.
  4 station               AUTO / NAV_LOITER_TIME (HOLD = LOITER, GOTO   90.0 min   3200-3200  
      enters: station centre. leaves: loiter time elapsed, or RTL on energy low, or the
      operator's early-recover.
  5 glide                 AUTO / DO_CHANGE_SPEED then NAV_LOITER_TO_A   38.0 min   3200-290   
      enters: loiter time elapsed. leaves: rally point reached at RTL_ALTITUDE.
  6 rally loiter          AUTO (or RTL) / loiter at RTL_ALTITUDE               -    290-290   
      enters: at the rally point. leaves: Lua: inside 1.5 loiter radii, height and speed
      held 10 s -> release; or the time ceiling.
  7 release               CHUTE sequence (motor braked, prop folded,     0.0 min    290-290   
      enters: Lua release / DO_PARACHUTE 2 / CRT_SINK. leaves: line stretch.
  8 under canopy          AUTO with throttle disabled by the CHUTE       1.0 min    290-0     
      enters: canopy open. leaves: touchdown (airbag), DISARM by the land detector or the
      ground crew.
  9 post-landing          disarmed                                       5.0 min      0-0     
      enters: touchdown. leaves: download, safe cutters, power down.
  planned airborne time 2.65 h; the Lua's time ceiling 2.97 h (nav)

============================================================================================
3. THE FAILSAFE MATRIX — nothing leads the aircraft to the launch site
============================================================================================
  * C2 link lost (915 MHz): detected by no MAVLink heartbeat on the C2 port. ACTION:
  Continue the mission (no RTL). Carried by FS_GCS_ENABL 1, FS_SHORT/LONG_ACTN 0 (nav).
  Cost: none; telemetry falls to the mesh path.
  * mesh link lost: detected by no heartbeat on the mesh port. ACTION: Continue; the radio
  drops to its lowest operating point and the second band (5.8 GHz) is keyed (aj 6a).
  Carried by same; Jetson radio manager. Cost: none; relay role suspended until it returns.
  * both links lost: detected by no heartbeat on either for FS_LONG_TIMEOUT 1200 s. ACTION:
  Continue; the sortie ends at the rally point on its planned timeline. Carried by nav
  section 6; Lua time ceiling. Cost: none (nav).
  * GNSS lost or jammed: detected by EKF GPS innovation / no fix. ACTION: nothing changes:
  the image chain (source set 1) is the default and GNSS is only ever taken as set 2 when
  the Jetson validates it (rev 10, aj R-AJ-8); DR between fixes. Carried by EK3_SRC1_* (nav
  section 8). Cost: 6 m on the image chain; 2,044 m after 20 min of DR.
  * GNSS spoofed: detected by fix inconsistent with the image chain / OSNMA fail (Jetson).
  ACTION: set 1 held; the fix is logged as a spoofing event and never selected. Carried by
  Jetson nav manager + Lua (aj R-AJ-8). Cost: as above.
  * Jetson external nav lost: detected by no VISION_POSITION_ESTIMATE for 5 s. ACTION: Lua
  selects set 2 (GNSS, if a validated fix was held before the loss) else set 3 (DR on
  airspeed, wind and compass); time ceiling still fires. Carried by Lua
  ahrs:set_posvelyaw_source_set. Cost: DR at 102 m/min.
  * EKF position unhealthy (no fix of any kind): detected by EKF variances / DCM without
  position. ACTION: CIRCLE on attitude alone; the Lua time ceiling releases the canopy
  where it is. Carried by ArduPlane fallback; nav R-NAV-5. Cost: zone of 31.7 km on DR
  alone.
  * airspeed sensor failed / iced: detected by ARSPD consistency with the EKF wind
  (ARSPD_OPTIONS) or SCR_USER2. ACTION: synthetic airspeed; fly fcs's floor. Carried by
  ARSPD_OPTIONS; fischer26e_icing.lua. Cost: 1.32x cruise power until the probe clears
  (fcs).
  * battery low: detected by BATT_LOW_MAH. ACTION: RTL -> the RALLY point (never home).
  Carried by BATT_FS_LOW_ACT 1 + RALLY_TOTAL 1. Cost: the rally leg's 174 Wh is inside the
  threshold (ardu).
  * battery critical: detected by BATT_CRT_MAH. ACTION: canopy where it is. Carried by
  BATT_FS_CRT_ACT 5. Cost: an off-zone landing.
  * fence breach (the no-fly line): detected by FENCE polygon / altitude. ACTION: RTL ->
  rally. Carried by FENCE_ACTION 1 (RTL = rally). Cost: the station is lost for the sortie.
  * motor / ESC failure: detected by ESC telemetry rpm 0 with throttle > 0 for 3 s (Lua).
  ACTION: glide at best L/D to the rally if inside the glide range, else canopy. Carried by
  fischer26e_motorout.lua (R-MODES-4, not yet written). Cost: glide 42 km from the station
  to the floor in 35 min (fcs); rally 30 km.
  * servo / control failure: detected by EKF attitude error, or sink above CHUTE_CRT_SINK.
  ACTION: canopy. Carried by CHUTE_CRT_SINK (ardu). Cost: P(canopy fails) 1e-02 per
  deployment (sys, ASSUMED).
  * upset / excessive sink: detected by CHUTE_CRT_SINK for 1 s. ACTION: canopy. Carried by
  CHUTE_CRT_SINK. Cost: deployment above the floor only by chance.
  * time ceiling: detected by 2.97 h after arming (Lua). ACTION: canopy where it is.
  Carried by fischer26e_recovery.lua. Cost: the last line of defence against a fly-away
  under denial (nav).
  * over-temperature (ESC, Jetson, pack): detected by ESC / Jetson / BMS telemetry. ACTION:
  reduce: mapping off, radio to the lower tier, then RTL -> rally. Carried by Jetson
  mission manager (R-MODES-5). Cost: A-46's winding is the case that matters.
  * RC lost: detected by no RC receiver fitted on operations (section 6); in flight test
  THR_FAILSAFE 1. ACTION: operations: nothing; flight test: FS_SHORT/LONG = Continue in
  AUTO, else LOITER. Carried by THR_FAILSAFE, FS_*_ACTN. Cost: none.
  Rates behind the matrix (sys, ASSUMED class figures, per FH): ESC 3e-04, motor 1e-04,
  propeller/hub 5e-05, propulsion bus/connector 1e-04, Starlink terminal (consumer
  hardware) 1e-03, C2 link (LOS, terrain, interference) 1e-03, flight controller hardware
  1e-04, servo, each 2e-04, gimbal (mission) 5e-04, BMS/pack electrical 2e-04; canopy 1e-02
  per deployment.

============================================================================================
4. ARMING WITHOUT GNSS
============================================================================================
  ARMING_CHECK operations 28598 = all minus GPS lock (8), GPS config (4096) and RC (64); flight test 28662 (RC back on)
  The EKF needs an origin to navigate at all: it is set from the surveyed launch point by
  SET_GPS_GLOBAL_ORIGIN (message 48) before arming, sigma 1 m (ASSUMED). That origin is the
  anchor of nav's VIO chain and the datum of the image chain; the rally point and the fence
  are relative to it in the aircraft's mind, so a wrong origin moves the recovery zone by
  the same error.

============================================================================================
5. THE OPERATOR'S COMMAND SET (MAVLink over the C2 and the mesh)
============================================================================================
  * UPLOAD mission / rally / fence [GCS, pre-flight]: the sortie, its rally point and the
  no-fly polygon. How: MISSION protocol (mission, rally and fence types). Guard: disarmed;
  the rally point is mandatory (RALLY_TOTAL 1).
  * SET ORIGIN [GCS, pre-flight]: the EKF origin from the surveyed launch point: the only
  absolute position the aircraft gets all day under denial. How: SET_GPS_GLOBAL_ORIGIN (msg
  48). Guard: before ARM; sigma 1 m ASSUMED.
  * ARM [GCS (or the handset in flight test)]: arms in AUTO; the rail is fired by the crew,
  the throttle comes on at TKOFF_THR_MINACC. How: COMPONENT_ARM_DISARM (400). Guard:
  ARMING_CHECK 28598 (no GPS, no RC); the recovery script armed (SCR_USER1).
  * RAIL ABORT [crew, on the rail]: disarm before the rail fires. How: COMPONENT_ARM_DISARM
  0, or the rail's own interlock (ops). Guard: on the rail only.
  * HOLD [GCS, in flight]: LOITER where it is. How: DO_SET_MODE (176) LOITER 12. Guard:
  energy: the hold is station time.
  * RESUME [GCS]: back to AUTO at the current mission item. How: DO_SET_MODE AUTO 10.
  Guard: -.
  * GOTO [GCS]: a position and height (new station, cued look). How: GUIDED 15 +
  DO_REPOSITION (192). Guard: inside the fence; energy_to_rally checked on the Jetson.
  * RE-PLAN RALLY [GCS]: a new rally point for this sortie. How: rally upload
  (NAV_RALLY_POINT 5100). Guard: the Lua re-reads it; must stay inside the rally leg's
  energy (nav).
  * RECOVER NOW [GCS]: end the sortie: RTL -> rally. How: DO_SET_MODE RTL 11. Guard: -.
  * DEPLOY NOW [GCS]: canopy where it is. How: DO_PARACHUTE (208) param1 = 2 (release).
  Guard: above rec's floor 417 m AGL unless the aircraft is already lost.
  * EMCON [GCS or pre-planned]: radio silence: the mesh and C2 transmitters keyed off, the
  Starlink off; the mission continues silent; the aircraft re-keys on schedule or on the
  Lua's time. How: Jetson (sys 3b buffer-and-burst); DO_SET_RELAY (181) to the radio PA
  enable. Guard: the same Continue policy as a link loss.
  * MAPPING LEG accept / defer [operator or Jetson]: a mapping waypoint that would break
  the relay (relay.would_break_link_to). How: mission item flag in the Jetson's plan.
  Guard: relay has priority (R-RELAY-1).
  * GIMBAL [operator]: point, zoom, record. How: DO_MOUNT_CONTROL (205) / gimbal protocol
  v2. Guard: isr's jitter and look limits.
  * RADIO TIER / POWER [operator]: the mesh radio's power level and waveform
  (sys.RADIO_TIERS). How: radio API via the Jetson (vendor-specific). Guard: R-RELAY-2;
  never the vendor's cloud.
  * MODE OVERRIDE to FBWA [test pilot, flight test only]: hand flying. How: handset switch
  (FLTMODE) or DO_SET_MODE. Guard: RC line of sight; prohibited on operations.
  Every command is signed (MAVLink2 signing, 26E-RADIO-SECURITY §3) and the Cube accepts
  commands only from the Jetson's signed stream; the C2 radio carries the same signed
  stream without the Jetson in the path, so a Jetson failure does not take the operator's
  commands with it.

============================================================================================
6. THE RC HANDSET — ground tests and the FBWA flight-test phase only
============================================================================================
  mode switch (FLTMODE1-6)            ('FBWA', 'FBWA', 'AUTO', 'LOITER', 'RTL', 'FBWA')   the handset's 6-position switch in flight test
  ARM/DISARM                                         153   rudder-arming disabled (ARMING_RUDDER 0): a pusher with a folded prop
  parachute ENABLE / RELEASE                    (21, 22)   the test pilot's manual canopy; the same aux 22 the Lua drives
  motor E-STOP                                        31   ground runs and the rail abort with the handset
  GPS DISABLE                                         65   the denied-navigation test (R-NAV-1): the fix is dropped in flight on a switch
  EKF SOURCE SET                                      90   forces set 1 (GNSS) or set 2 (image chain) for the test
  On operations no receiver is fitted: it would add 15 g and 0.3 W, it shares the 2.4 GHz
  band with the mesh radio (yes: desense, R-RELAY-4), its 3 km reach is irrelevant at the
  station, and a 65 kg aircraft at 1.3 Vs is not hand-flown. THR_FAILSAFE 0 so its absence
  is not a failsafe.

============================================================================================
7. PARAMETER ROWS ISSUED TO ardu (operations) AND THE FLIGHT-TEST OVERLAY
============================================================================================
  FLTMODE1              10   modes: AUTO (RC-less: a MAVLink mode target, section 1)
  FLTMODE2              12   modes: LOITER (RC-less: a MAVLink mode target, section 1)
  FLTMODE3              11   modes: RTL (RC-less: a MAVLink mode target, section 1)
  FLTMODE4              15   modes: GUIDED (RC-less: a MAVLink mode target, section 1)
  FLTMODE5               5   modes: FBWA (RC-less: a MAVLink mode target, section 1)
  FLTMODE6               5   modes: FBWA (RC-less: a MAVLink mode target, section 1)
  INITIAL_MODE          10   modes: the aircraft boots in AUTO; the rail is flown by NAV_TAKEOFF
  ARMING_CHECK       28598   modes section 4: all checks except GPS lock, GPS config and RC (none fitted)
  ARMING_RUDDER          0   modes: no rudder arming on a pusher
  THR_FAILSAFE           0   modes section 6: no RC receiver on an operational sortie
  ARSPD_OPTIONS          3   modes section 3: airspeed dropped on inconsistency, restored when consistent
  FENCE_ENABLE           1   modes: the no-fly line and the altitude cap
  FENCE_TYPE             5   polygon + max altitude
  FENCE_ACTION           1   RTL = the rally point (RALLY_TOTAL 1), never home
  FENCE_ALT_MAX       3600   10% above the station (ASSUMED margin)
  flight-test overlay (fischer26e_flighttest.param, never on an operational airframe):
  FLTMODE1               5   flight test: FBWA on the handset switch
  FLTMODE2               5   flight test: FBWA on the handset switch
  FLTMODE3              10   flight test: AUTO on the handset switch
  FLTMODE4              12   flight test: LOITER on the handset switch
  FLTMODE5              11   flight test: RTL on the handset switch
  FLTMODE6               5   flight test: FBWA on the handset switch
  INITIAL_MODE           5   flight test: boots in FBWA for the hand-flown first flights
  ARMING_CHECK       28662   flight test: RC check back on
  THR_FAILSAFE           1   flight test: RC failsafe on
  RC7_OPTION           153   arm/disarm switch
  RC8_OPTION            22   manual canopy
  RC9_OPTION            31   motor emergency stop
  RC10_OPTION           65   GPS disable for the denied-navigation test (R-NAV-1)
  RC11_OPTION           90   EKF source set select

============================================================================================
REQUIREMENTS
============================================================================================
  R-MODES-1 [ardu/HIL] The state machine of section 2 is flown end to end in HIL on the
  flight controller with the Jetson in the loop: every transition on its trigger, no
  transition on any other, and the sortie timeline within 5% of ops's.
  R-MODES-2 [ardu/HIL] Every row of the failsafe matrix is injected in HIL (each link cut,
  GNSS cut, spoofed fix, external nav cut, airspeed frozen, battery thresholds, fence, ESC
  rpm 0, time ceiling) and produces the stated action and no other; no injected event
  brings the aircraft within the rally stand-off of the launch site.
  R-MODES-3 [ardu] Arming without GNSS on the bench: origin set by SET_GPS_GLOBAL_ORIGIN,
  ARMING_CHECK 28598, arms in AUTO, and refuses to arm without the origin, without the
  rally point and without SCR_USER1.
  R-MODES-4 [ardu] Write and prove fischer26e_motorout.lua: ESC telemetry rpm 0 with
  throttle commanded for 3 s declares a motor failure; glide to the rally at best L/D if
  the Jetson's energy/range check says it is inside 42 km, else release the canopy above
  the floor.
  R-MODES-5 [sys/software] The Jetson's mission manager owns the degradation ladder
  (mapping off, radio tier down, then RTL to the rally) on the telemetry thresholds A-46
  and env set; the flight controller never depends on the Jetson for a safe recovery.
  R-MODES-6 [ops] No RC receiver on an operational airframe; the flight-test overlay is
  loaded only on a test airframe with the handset present, and the two parameter sets are
  hash-checked at pre-flight (the 26E-LE manifest).
  R-MODES-7 [research/r9] Re-check every mode number, RC_OPTION and ARMING_CHECK bit of
  this file against the exact Plane build's parameter list before the HIL (R-ARDU).

  selfcheck: 20 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * ORIGIN_SIGMA_M 1 m
      the surveyed launch point under denial
  * RC_LOS_RANGE_M 3 km, RC_RX_MASS_KG 15 g, RC_RX_W 0.3 W
      handset class figures, flight test only
  * FENCE_ALT_MAX_M 3600 m
      10% above the station
  * motor failure declared at rpm 0 with throttle > 0 for 3 s
      R-MODES-4's script
  * external nav declared lost after 5 s
      EKF fallback timing
  * mode numbers, RC_OPTION values, ARMING_CHECK bits, MAVLink ids
      ArduPilot facts CITED to the 4.7 parameter list and common.xml; R-MODES-7 re-checks them

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
