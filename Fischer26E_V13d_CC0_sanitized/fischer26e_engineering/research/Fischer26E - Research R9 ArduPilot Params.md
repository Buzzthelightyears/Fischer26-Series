# R9 - Plane-4.7.1 check of fischer26e.param, SITL overlay and Lua scripts

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Read-only check of /home/claude/agentA (not edited). Date 2026-10-07.

## Method and sources (read this first)
- ardupilot.org (parameters.html, ReleaseNotes.html) and autotest.ardupilot.org (apm.pdef.xml) were NOT reachable: the egress proxy returned 403 on CONNECT. No pdef XML was fetched.
- Substitute, and stronger: `git clone --depth 1 --branch Plane-4.7.1 https://github.com/ArduPilot/ardupilot.git` (commit dbe792162d06, tag date 2026-09-02). The pdef is generated from the `@Param`/`AP_GROUPINFO` metadata in this source, so I read ranges, units, values, types and defaults from the source at the tag. Every status below cites a file at that tag.
- URL base used below: `B = https://github.com/ArduPilot/ardupilot/blob/Plane-4.7.1/`
- Release notes: `B ArduPlane/ReleaseNotes.txt` (4.7.1 is dated 31-Aug-2026).
- "Range" = the documented `@Range` metadata. I did not trace whether firmware enforces it on param load; Mission Planner / QGC usually warn or refuse out-of-range entries, so treat "out of range" as a real risk when loading through a GCS. Not simulated or run in SITL.

## Verdict on the other agent's claims
| Claim | Result |
|---|---|
| ARMING_CHECK replaced by inverted ARMING_SKIPCHK | CONFIRMED, but in 4.7.0-beta1 (not 4.5). `ARMING_SKIPCHK` is in B libraries/AP_Arming/AP_Arming.cpp (default 0, `-1` = skip all non-mandatory; has a `PARAM_CONVERSION - 4.7 CHECK -> SKIPCHK` block). Release notes: "ARMING_CHECK replaced with ARMING_SKIPCHK (PR:31568)". The generated .param does not set either name, so no impact. |
| FS_SHORT_TIMEOUT removed | CONFIRMED, in 4.7.0-beta1 (notes: "Short failsafe simplified by removing FS_SHORT_TIMEOUT, PR:30350"). No `FS_SHORT_TIMEOUT` in Parameters.cpp; `FS_SHORT_ACTN`, `FS_LONG_ACTN`, `FS_LONG_TIMEOUT`, `FS_GCS_ENABL` remain. Not used in the file. |
| Lua upgraded to 5.3.6 | CONFIRMED (`B libraries/AP_Scripting/lua/src/lua.h` = 5.3.6; notes "Lua upgraded to ver 5.3.6, PR:29116", 4.7.0-beta1). Both scripts are plain Lua with no 5.1-only idioms. |
| NTF_LED_TYPES defaults changed | CONFIRMED in notes (4.7.0-beta1, PR:30889). The file sets no NTF_*, so no impact. |
| TECS fixes | CONFIRMED in notes (4.7.0-beta1): "Load factor and roll formulas fixed along with TECS's TASmin", "Attitude stall prevention adjustments (see AIRSPEED_STALL)", "TECS altitude reset...", "TECS initializes flare sink demand". Semantics relevant to the file are listed under "changed meaning" below. |
Note: the other agent dated these to "since 4.5"; per the release notes they are 4.7.0-beta1 changes.

## Parameter table - fischer26e.param (76 lines, 67 parameters)
Status key: ok / removed / renamed / changed meaning / out of range / unverified.

| Parameter | Value in file | Status in 4.7.1 | Detail / replacement | Source (under B) |
|---|---|---|---|---|
| SCHED_LOOP_RATE | 100 | ok | Range 50-400 Hz, reboot required | libraries/AP_Scheduler/AP_Scheduler.cpp |
| INS_GYRO_FILTER | 20 | ok | `_GYRO_FILTER`, 0-256 Hz, default 20 | libraries/AP_InertialSensor/AP_InertialSensor.cpp |
| SCALING_SPEED | 16.65 | ok | m/s, 0-50 | ArduPlane/Parameters.cpp |
| RLL_RATE_P | 1.1611 | out of range | doc range 0.08-0.35. Name valid (AC_PID subgroup `RLL_RATE_`). 3.3x above the documented max | libraries/APM_Control/AP_RollController.cpp |
| RLL_RATE_I | 0.3946 | ok | range 0.01-0.6 | same |
| RLL_RATE_D | 0.0000 | out of range (benign) | doc range 0.001-0.03; 0 is the normal "off" value in practice | same |
| RLL_RATE_FF | 0.0000 | ok | 0-3.0 | same |
| RLL2SRV_TCONST | 0.2754 | out of range | doc range 0.4-1.0 s | same |
| RLL2SRV_RMAX | 35 | ok | 0-180 deg/s | same |
| RLL_RATE_NEF | 1 | ok, order caveat | 1-8 = FILT index. See FILT note: if FILT1 is allocated but its params are zero when AC_PID first runs, firmware sets NEF back to 0 | same; libraries/AC_PID/AC_PID.cpp (~l.160-190) |
| FILT1_TYPE | 1 | ok, caveat | `FILT` group exists only if `AP_FILTER_ENABLED` = `HAL_PROGRAM_SIZE_LIMIT_KB > 1024`: on a 1 MB board the whole FILT1_/FILT2_ set does not exist. 1 = Notch | libraries/Filter/AP_Filter_config.h; AP_Filter_params.cpp; AP_Vehicle.cpp l.253 |
| FILT1_NOTCH_FREQ | 6.752 | out of range | doc range 10-495 Hz | libraries/Filter/AP_NotchFilter_params.cpp |
| FILT1_NOTCH_Q | 0.7171 | out of range | doc range 1-10. Firmware uses bandwidth = freq/Q, then `calculate_A_and_Q`; I hand-checked that 6.752 Hz / Q 0.7171 gives biquad Q 0.333 and 5.042 / 0.8536 gives 0.500, matching the file comments (libraries/Filter/NotchFilter.cpp) | same |
| FILT1_NOTCH_ATT | 20.0 | ok | 5-50 dB | same |
| FILT2_TYPE | 1 | ok, caveat | as FILT1_TYPE | as above |
| FILT2_NOTCH_FREQ | 5.042 | out of range | doc range 10-495 Hz | as above |
| FILT2_NOTCH_Q | 0.8536 | out of range | doc range 1-10 | as above |
| FILT2_NOTCH_ATT | 20.0 | ok | 5-50 dB | as above |
| PTCH_RATE_P | 1.0471 | out of range | doc range 0.08-0.35 | libraries/APM_Control/AP_PitchController.cpp |
| PTCH_RATE_I | 0.2380 | ok | 0.01-0.6 | same |
| PTCH_RATE_D | 0.0000 | out of range (benign) | 0.001-0.03 | same |
| PTCH_RATE_FF | 0.0000 | ok | 0-3.0 | same |
| PTCH2SRV_TCONST | 0.5173 | ok | 0.4-1.0 | same |
| PTCH_RATE_NEF | 2 | ok, order caveat | 1-8; as RLL_RATE_NEF | same |
| YAW2SRV_DAMP | 1.5092 | ok | 0-2 | libraries/APM_Control/AP_YawController.cpp |
| YAW2SRV_INT | 0.00 | ok | 0-2 | same |
| YAW2SRV_SLIP | 0.00 | ok | 0-4 | same |
| KFF_RDDRMIX | 0.953 | ok | 0-1 | ArduPlane/Parameters.cpp |
| ARSPD_USE | 1 | ok | Now `ARSPD_USE` inside `AP_Airspeed_Params` (per-instance table; `ARSPD2_USE` for sensor 2); 0 DoNotUse / 1 Use / 2 UseWhenZeroThrottle. Also a new `ARSPD_ENABLE` exists, auto-set to 1 when `ARSPD_TYPE` != 0 and ENABLE not yet configured (AP_Airspeed.cpp l.348) | libraries/AP_Airspeed/AP_Airspeed_Params.cpp; AP_Airspeed.cpp |
| AIRSPEED_STALL | 12.81 | ok (semantics changed) | 5-75 m/s, float. 4.7.0-beta1 "Attitude stall prevention adjustments (see AIRSPEED_STALL)". Doc: used for min airspeed while banking when stall prevention on, and as the TECS minimum in landing final; "typically slightly higher than true stall". File sets it to the computed stall speed at MTOW, so no margin | ArduPlane/Parameters.cpp l.306; ReleaseNotes |
| AIRSPEED_MIN | 16 | ok | 5-100 m/s, stored as AP_Int16 (integer) | Parameters.cpp l.288; libraries/AP_Vehicle/AP_FixedWing.h |
| AIRSPEED_CRUISE | 16.65 | ok | AP_Float | same |
| AIRSPEED_MAX | 21 | ok | 5-100 m/s | Parameters.cpp l.297 |
| STALL_PREVENTION | 1 | ok | 0/1 | Parameters.cpp l.274 |
| ROLL_LIMIT_DEG | 31 | ok | name exists in 4.7.1 (old LIM_ROLL_CD absent from Parameters.cpp), 0-90 deg. 4.7.0-beta1 "Load factor and roll formulas fixed" - bank limit behaviour at low speed changed | Parameters.cpp l.519 |
| PTCH_LIM_MAX_DEG | 14 | ok | 0-90 deg | Parameters.cpp l.528 |
| PTCH_LIM_MIN_DEG | -13 | ok | -90-0 deg | Parameters.cpp l.537 |
| TECS_PITCH_MAX | 6 | ok | 0-45; 0 = use PTCH_LIM_MAX_DEG | libraries/AP_TECS/AP_TECS.cpp |
| TECS_CLMB_MAX | 1.89 | ok | 0.1-20 | same |
| TECS_SINK_MIN | 1.33 | ok | 0.1-10 | same |
| TECS_SINK_MAX | 1.89 | ok | 0-20 | same |
| TECS_TIME_CONST | 4.40 | ok | 3-10 | same |
| TRIM_THROTTLE | 36 | ok | 0-100 % | Parameters.cpp l.422 |
| THR_MAX | 100 | ok | 0-100 % | Parameters.cpp l.356 |
| NAVL1_PERIOD | 17.4 | ok | 1-60 s, default 17 | libraries/AP_L1_Control/AP_L1_Control.cpp |
| WP_LOITER_RAD | 148 | ok | AP_Int16, -32767..32767 m | Parameters.cpp l.256 |
| RTL_ALTITUDE | 290 | ok | AP_Float, metres | Parameters.cpp l.659 |
| TKOFF_THR_MINACC | 16.1 | ok | 0-30 m/s/s | Parameters.cpp l.107 |
| TKOFF_THR_DELAY | 0 | ok in range; safety note | 0-127 (1/10 s). Docs say for pusher-prop hand launches it must be >= 2 (0.2 s) so the motor does not start while the aircraft is still on the thrower's arm. File uses a rail launch with motor at full power, so 0 may be deliberate; flag for review. Related new params (not set): TKOFF_THR_IDLE, TKOFF_OPTIONS (4.7.0-beta1) | Parameters.cpp l.116 |
| CHUTE_ENABLED | 1 | ok | | libraries/AP_Parachute/AP_Parachute.cpp |
| CHUTE_TYPE | 10 | ok | 0 relay (values 0-3), 10 servo. Servo type also needs CHUTE_SERVO_ON/OFF (defaults, 1000-2000 PWM) - not set in file | same |
| CHUTE_DELAY_MS | 500 | ok | 0-5000 ms | same |
| CHUTE_ALT_MIN | 0 | ok | 0-32000 m; 0 disables the altitude inhibit in `Plane::parachute_manual_release` | same; ArduPlane/parachute.cpp l.45-57 |
| CHUTE_CRT_SINK | 7.3 | ok | 0-15 m/s (increment 1; fractional OK, AP_Float) | AP_Parachute.cpp l.70 |
| BATT_CAPACITY | 128000 | ok | AP_Int32 mAh, no range | libraries/AP_BattMonitor/AP_BattMonitor_Params.cpp |
| BATT_CRT_MAH | 29091 | ok | AP_Float mAh | same |
| BATT_LOW_MAH | 36542 | ok | AP_Float mAh; low > critical as required | same |
| BATT_FS_LOW_ACT | 1 | ok | Plane values: 0 warn, 1 RTL, 2 Land, 3 Terminate, 4 QLand, 5 Parachute release, 6 Loiter to QLand, 7 AUTOLAND or RTL | same |
| BATT_FS_CRT_ACT | 5 | ok | 5 = Parachute; `Failsafe_Action_Parachute = 5` in ArduPlane/Plane.h l.1247, handled in events.cpp l.350 | same; ArduPlane/events.cpp |
| SERVO1..6_FUNCTION | 4,19,70,21,4,21 | ok | 4 aileron, 19 elevator, 70 throttle, 21 rudder (k_* enums) | libraries/SRV_Channel/SRV_Channel.h |
| SERVO7_FUNCTION | 27 | ok | 27 = k_parachute_release | same |
| SCR_ENABLE | 1 | ok | needs reboot; Lua is 5.3.6 | libraries/AP_Scripting/AP_Scripting.cpp |
| SCR_USER1 | 1 | ok | float | same |
| SCR_USER2 | 0 | ok | float | same |

### SITL overlay fischer26e_sitl.parm
| Parameter | Value | Status | Source |
|---|---|---|---|
| SIM_RATE_HZ | 400 | ok (`SIM_` + `RATE_HZ`, libraries/SITL/SITL.cpp) | B libraries/SITL/SITL.cpp |
| LOG_DISARMED | 0 | ok (0 disabled, 1, 2, 3 values) | B libraries/AP_Logger/AP_Logger.cpp |
| ARSPD_TYPE | 2 | ok (2 = Analog; 100 = SITL also exists) | AP_Airspeed_Params.cpp |
| BATT_MONITOR | 4 | ok (4 = analog voltage and current) | AP_BattMonitor_Params.cpp |

### Names the task asked about that the file does not set
ARMING_*, FS_*, TKOFF_THR_IDLE/OPTIONS, LAND_*, SERIALn_*, NTF_*, LOG_* (except SITL LOG_DISARMED), Q_*: not present, nothing to check. Header says ARSPD_TYPE, BATT_MONITOR, failsafe actions, fence are hardware-set; note that with BATT_MONITOR left at default 0 (real hardware) the BATT_*_MAH failsafes do nothing until it is set.

## Findings that need action (ranked)
1. **Lua: `parachute:release()` does not exist in 4.7.1.** fischer26e_recovery.lua calls it. `libraries/AP_Scripting/generator/description/bindings.desc` and `docs/docs.lua` contain no parachute binding at all (only MAV_TYPE_PARACHUTE). The script will throw a runtime error at the release moment and the canopy will not deploy by script. Candidate replacements, both found in the same bindings.desc, neither run by me: `rc:run_aux_function(22, 2)` (AUX_FUNC PARACHUTE_RELEASE=22, position HIGH=2; Plane handler calls `parachute_manual_release()` in ArduPlane/RC_Channel_Plane.cpp l.378), or `gcs:run_command_int(208, {p1 = 2})` (MAV_CMD_DO_PARACHUTE release, handled in GCS_MAVLink_Plane.cpp l.947). Either requires CHUTE_ENABLED=1 and honours CHUTE_ALT_MIN. Alternatively use a mission DO_PARACHUTE item.
2. **Lua: `ahrs:airspeed_estimate()` is a deprecated alias** of `ahrs:airspeed_EAS()` (bindings.desc l.65; docs.lua marks `@deprecated`). Still works in 4.7.1, but change to `airspeed_EAS()`. It returns nil or a number, as the script already assumes.
3. **Icing script truncates AIRSPEED_MIN.** AIRSPEED_MIN is AP_Int16; `AP_Param::set_float` for INT16 adds only 0.01 before the cast (AP_Param.cpp ~l.2253), so `param:set('AIRSPEED_MIN', 18.934)` stores 18, i.e. BELOW the intended 18.93 m/s iced floor. Use `math.ceil(FLOOR)` = 19. Same issue explains the file's own comment "(integer param)".
4. **Notch filters: values outside documented range and bring-up order.** FILT1/2_NOTCH_FREQ (6.75, 5.04 Hz vs min 10) and NOTCH_Q (0.72, 0.85 vs min 1) are out of range; the filter code itself accepts them (init requires only freq > bandwidth/2 and freq < sample rate/2), but a GCS may refuse them. Also, `AP_Filters::update()` only allocates the FILT1_ sub-params after FILT1_TYPE is set, and runs at 1 Hz when disarmed, so a single param-file load can drop the NOTCH_* lines; load the file twice, or set TYPE first, reboot, then load. And AC_PID resets RLL_RATE_NEF / PTCH_RATE_NEF to 0 if the referenced filter is allocated but its params are zero when first used. Not available on boards with 1 MB flash.
5. **Rate gains and RLL2SRV_TCONST out of documented range** (RLL_RATE_P 1.16 vs 0.35 max, PTCH_RATE_P 1.05 vs 0.35, RLL2SRV_TCONST 0.275 vs 0.4 min; D=0 vs 0.001 min). Names valid; this is a design choice that the GCS may flag. I did not verify the scaling assumption in the file comments ("x45 / DA_MAX").
6. TKOFF_THR_DELAY=0 vs documented pusher-launch guidance (>= 2); AIRSPEED_STALL set at true stall, not slightly above.

## Lua binding check
| Binding used | 4.7.1 status |
|---|---|
| `param:get`, `param:set` (AP_Param get / set_by_name) | ok. `set` takes a float, int params truncate (finding 3) |
| `gcs:send_text(severity, text)` | ok (severity enum, plain integers accepted) |
| `arming:is_armed()` | ok |
| `vehicle:get_mode()` | ok. RTL = 11 in `ArduPlane/mode.h` (checked) |
| `ahrs:get_relative_position_NED_home()` | ok, returns Vector3f or nil; `:x() :y() :z()` fine |
| `ahrs:airspeed_estimate()` | deprecated alias of `airspeed_EAS()` - still works |
| `parachute:release()` | MISSING (finding 1) |
| `return update, ms` pattern, 5.3.6 | ok |
Release-note Lua items that do not affect these scripts: Lua 5.3.6; `vehicle:is_crashed()` added (4.7.0); `SCR_DEBUG_OPTS` runtime-messages gate (4.7.0-beta1).

## Not verified
- Anything on ardupilot.org or in apm.pdef.xml (blocked), so ranges come from the identical source metadata, not from the rendered web pages.
- Runtime behaviour (no SITL run). Whether firmware enforces `@Range` on a raw .param load.
- Waypoint file content (fischer26e_sortie.waypoints) was only skimmed (commands 22, 31, 19, 178, 208 look standard); not part of this check.
- Scaling math behind the rate gains.
