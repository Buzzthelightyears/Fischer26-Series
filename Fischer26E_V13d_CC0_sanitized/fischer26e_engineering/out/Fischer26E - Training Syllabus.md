# Fischer 26E — Training syllabus (revision 13, generated)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

**Status.** A syllabus, not a course: the content is the package's (every limit, state and failsafe below is the module's own),
the hours are ASSUMED class figures, and no one has been trained on it. It assumes the operating manual and the GCS definition are
read first. Simulator work uses the ArduPlane SITL model in `ardupilot/` (flown at revision 4; later changes unflown).

## 1. Common module (8 h, every seat)

1. The aircraft: 65.1 kg, 6.86 m span, 3,200 m AGL station, 1.59 h on station, no weapon.
2. The policy that shapes everything: no return to the launch site; link loss is Continue; the rally point is where the aircraft
   goes; a hard time ceiling of 2.97 h after arming releases the canopy wherever the aircraft is.
3. GNSS is never primary: what the image-referenced chain is, what dead reckoning costs (9.2 km at the end of
   a station with no fix), why the rally zone is 30 km.
4. Emission discipline: what transmits when, the silent sortie, why the station itself is a node.
5. The limits table of the manual (wind 2.3 m/s mean crosswind at launch, 5 m/s surface wind at recovery,
   -40 to +50 °C, no icing).
6. Safety: pyrotechnic cutters, pack handling (fire, propagation, the +5 °C heater set-point), the airbag, the rail.

## 2. Seat modules

| seat | role | commands trained | hours |
|---|---|---|---|
| 1 mission commander | owns the sortie: plan, origin, arm decision, early recovery, the time ceiling | UPLOAD mission / rally / fence, SET ORIGIN, ARM, RECOVER NOW, DEPLOY NOW | 24 |
| 2 aircraft operator | flies the plan: HOLD / GOTO / RESUME, the rally re-plan, the failsafe matrix | HOLD, RESUME, GOTO, RE-PLAN RALLY, MODE OVERRIDE to FBWA | 40 |
| 3 sensor operator | turret and mapping: cue, track, record, the mapping legs | GIMBAL, MAPPING LEG accept / defer | 16 |
| 4 comms / mesh | the node, the backhaul, the emission discipline, the relay customers | EMCON, RADIO TIER / POWER | 16 |
| 5 ground chief | launcher, recovery team, packs, chargers, genset | RAIL ABORT | 24 |

### Seat 2 adds 16 h SITL before any live flight
Every row of the failsafe matrix is flown in the simulator with the trigger injected:

| trigger | detected by | action |
|---|---|---|
| C2 link lost (915 MHz) | no MAVLink heartbeat on the C2 port | Continue the mission (no RTL) |
| mesh link lost | no heartbeat on the mesh port | Continue; the radio drops to its lowest operating point and the second band (5.8 GHz) is keyed (aj 6a) |
| both links lost | no heartbeat on either for FS_LONG_TIMEOUT 1200 s | Continue; the sortie ends at the rally point on its planned timeline |
| GNSS lost or jammed | EKF GPS innovation / no fix | nothing changes: the image chain (source set 1) is the default and GNSS is only ever taken as set 2 when the Jetson validates it (rev 10, aj R-AJ-8); DR between fixes |
| GNSS spoofed | fix inconsistent with the image chain / OSNMA fail (Jetson) | set 1 held; the fix is logged as a spoofing event and never selected |
| Jetson external nav lost | no VISION_POSITION_ESTIMATE for 5 s | Lua selects set 2 (GNSS, if a validated fix was held before the loss) else set 3 (DR on airspeed, wind and compass); time ceiling still fires |
| EKF position unhealthy (no fix of any kind) | EKF variances / DCM without position | CIRCLE on attitude alone; the Lua time ceiling releases the canopy where it is |
| airspeed sensor failed / iced | ARSPD consistency with the EKF wind (ARSPD_OPTIONS) or SCR_USER2 | synthetic airspeed; fly fcs's floor |
| battery low | BATT_LOW_MAH | RTL -> the RALLY point (never home) |
| battery critical | BATT_CRT_MAH | canopy where it is |
| fence breach (the no-fly line) | FENCE polygon / altitude | RTL -> rally |
| motor / ESC failure | ESC telemetry rpm 0 with throttle > 0 for 3 s (Lua) | glide at best L/D to the rally if inside the glide range, else canopy |
| servo / control failure | EKF attitude error, or sink above CHUTE_CRT_SINK | canopy |
| upset / excessive sink | CHUTE_CRT_SINK for 1 s | canopy |
| time ceiling | 2.97 h after arming (Lua) | canopy where it is |
| over-temperature (ESC, Jetson, pack) | ESC / Jetson / BMS telemetry | reduce: mapping off, radio to the lower tier, then RTL -> rally |
| RC lost | no RC receiver fitted on operations (section 6); in flight test THR_FAILSAFE 1 | operations: nothing; flight test: FS_SHORT/LONG = Continue in AUTO, else LOITER |

and every state transition is walked:

| state | mode | exit condition |
|---|---|---|
| 0 ground: pre-flight | disarmed (MANUAL for surface checks) | checks pass, EKF origin set from the surveyed launch point, ARM |
| 0b ground: cool-down | disarmed | turret cold, bay warm (env 8a) |
| 1 rail | AUTO / NAV_TAKEOFF | NAV_TAKEOFF complete at rec.H_MIN_UPSET |
| 2 climb | AUTO / NAV_LOITER_TO_ALT over the field | station height reached |
| 3 transit | AUTO / NAV_WAYPOINT | station centre reached |
| 4 station | AUTO / NAV_LOITER_TIME (HOLD = LOITER, GOTO = GUIDED, RESUME = AUTO) | loiter time elapsed, or RTL on energy low, or the operator's early-recover |
| 5 glide | AUTO / DO_CHANGE_SPEED then NAV_LOITER_TO_ALT at the rally | rally point reached at RTL_ALTITUDE |
| 6 rally loiter | AUTO (or RTL) / loiter at RTL_ALTITUDE | Lua: inside 1.5 loiter radii, height and speed held 10 s -> release; or the time ceiling |
| 7 release | CHUTE sequence (motor braked, prop folded, hatch) then canopy | line stretch |
| 8 under canopy | AUTO with throttle disabled by the CHUTE | touchdown (airbag), DISARM by the land detector or the ground crew |
| 9 post-landing | disarmed | download, safe cutters, power down |

### Seat 5 (ground chief) practical
Rail assembly and pressure, train-into-wind, the hold-down and release, pack swap without tools (ATP-45), charger queue
(3 chargers for 7 packs), genset and fuel (52 L/day), recovery-site selection and the canopy
repack, cutter replacement (6 per recovery).

## 3. Maintainer module (40 h)

The QA plan: the build record, the ATP lines a maintainer repeats (ATP-16 to -20 control throws and free play, ATP-22 pack energy,
ATP-31/-32 pitot, ATP-40 cutters, ATP-44 propeller balance, ATP-47 EMC), the inspection intervals of the manual, the pack
retirement rule (3.0% fade budget), nonconformance reporting, and the configuration table (what may not be changed
without a new package revision).

## 4. Currency

A seat is current for **[owner]** days after its last live sortie or SITL session; the first flights of a new airframe are
flown by seat 2 holders who completed the 61-flight test programme's phase F1 or its SITL equivalent.

## 5. Totals

216 instructor-hours for a five-seat crew plus one maintainer, all ASSUMED. The hardening fit (`aj`, `hard`) adds a module on the
CRPA, the second band and the J/S display once those parts are chosen.

Generated by `make_26e_training.py`; MTOW bound to `pd` (65.08 kg).
