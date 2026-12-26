<a id="fischer26e-ardu"></a>
<!-- page: /chapters/fischer26e-ardupilot.html | slug: fischer26e-ardupilot -->

```yaml
id: "F.E-ARDU"
title: Fischer 26E — ArduPlane parameters and SITL model
cluster: FISCHER26
source: /chapters/fischer26e-ardupilot.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-DYN", "F.E-FCS", "F.E-PROP", "F.E-REC", "F.E-OPS", "F.E-SYS"]
related: ["F.E-RELAY"]
influences: []
status: reference
trl: 3
```

## Fischer 26E — ArduPlane parameters and SITL model

*Source page:* `/chapters/fischer26e-ardupilot.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-ARDU
*Summary:* The package as an autopilot can load it: an ArduPlane Plane-4.7.1 parameter file in which every line names its source, the 65.08 kg aircraft as a flight model for ArduPilot's SITL (JSON backend, `ardupilot/sim26e.py`), two Lua scripts and the design sortie. Computed by `fischer26e_ardu.py`; this page is generated from it.

> **KEY TAKEAWAY:** `fcs`'s design law maps onto ArduPlane's controllers exactly at the scaling speed (16.66 m/s EAS, so ArduPlane's scaler² *is* `fcs`'s q_ref/q schedule): RLL_RATE_P 1.168, PTCH_RATE_P 1.047, YAW2SRV_DAMP 1.484, with the attitude loops as time constants 0.272 / 0.517 s. The structural notches go in ArduPilot's FILT notches at 6.79 and 5.04 Hz with parameter Q solved through ArduPilot's own bandwidth formula; `fcs`'s second pitch notch has no slot (R-ARDU-2). The first SITL run found what the hand mapping missed: without TECS_PITCH_MAX the takeoff climb held 12.4° nose-up at 12.5 m/s EAS, **under the 12.8 m/s stall speed**. TECS_PITCH_MAX is now ArduPilot's own rule — the WOT climb angle at cruise speed, 6° — and the recorded runs below fly the sortie from rail to canopy. The runs also found two defects in the simulator bridge, not the parameter file: ArduPilot's SITL takes the JSON airspeed as true airspeed (sent as EAS, the autopilot flew 20% fast at altitude and the sortie ran out of battery early), and the first turbulence model used one scale length at every height; the history rows record both. AIRSPEED_MAX is 21 m/s, 31% above AIRSPEED_MIN where ArduPilot asks for 50%: the 26E has no wider speed range below V_D.

### SITL runs (recorded)
**Rev 6 status.** ArduPilot SITL and pymavlink are not installed in the build environment, so no SITL run was made for the rev 6 aircraft. Every run above is for the rev 4 aircraft and its rev 4 descent. The rev 6 descent leg (DO_CHANGE_SPEED to V_Cmax, `TECS_SINK_MAX` and `TECS_*` from `pd.DESCENT`) is derived from the polar and is not yet exercised in SITL. Re-run `ardupilot/run_sitl.py` on a machine with ArduPlane SITL before relying on it.

| run | end | rail exit / min EAS 15 s (m/s) | climb (m/s) | station EAS, truth (m/s) | station power (W) | station held (h) | alt err σ (m) | roll tracking σ (deg) | max α (deg) | canopy sink (m/s) | Ah model / ArduPilot |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rev 4, check, calm | LANDED | 15.31 / 14.82 | 1.44 | 16.72 ± 0.10 | 1,231 | 0.31 | 0.17 | 0.96 | 2.8 | 4.65 | 17.48 / 17.46 |
| rev 4, check, 6 m/s crosswind + moderate turbulence (seed 7) | LANDED | 16.98 / 13.38 | 1.07 | 17.34 ± 1.42 | 1,263 | 0.30 | 22.31 | 1.64 | 9.5 | 4.21 | 18.04 / 18.01 |
| rev 4, design sortie, calm | LANDED | 15.31 / 14.83 | 1.52 | 16.72 ± 0.04 | 1,345 | 1.55 | 0.08 | 0.28 | 2.8 | 4.65 | 87.47 / 87.38 |
| history: rev 3 first run (bridge defects present) | LANDED | 15.22 / 13.14 | 1.42 | 17.78 ± 0.10 | 1,230 | 0.30 | 0.17 | 0.87 | 6.3 | 4.65 | 17.13 / 17.11 |
| history: turbulence on the first model | CRASH | 16.41 / 15.32 | 0.75 | — ± — | — | — | — | — | 3.3 | — | 2.10 / 1.83 |
| history: sortie on the EAS bridge | STOPPED in RTL (battery low) | 15.31 / 14.82 | 1.52 | 20.12 ± 0.03 | 1,661 | 1.34 | 620.44 | 0.25 | 2.1 | — | 89.06 / 88.94 |

* **rev 4, check, calm** — Every parameter read back; rail to canopy. Station airspeed from the model's truth equals AIRSPEED_CRUISE.
* **rev 4, check, 6 m/s crosswind + moderate turbulence (seed 7)** — Lands. The rail exit dips to 1.04 Vs in the first 15 s; mean climb 1.07 m/s against 1.44 calm (sigma_w 1.54 m/s against 1.4 m/s of excess climb); station height error sigma 22 m; gusts take the indicated airspeed to V_D momentarily. Canopy sink 4.2 +/- 0.7 m/s in the gust field.
* **rev 4, design sortie, calm** — Rail, loiter-climb to 3,200 m AGL, the 1.5 h station (16.72 m/s EAS, 1,345 W in the orbit), descent over home, canopy; landed 0.7 Ah above the battery-low threshold. Energy by phase: climb 1,669 Wh (pd books 1,880), station 2,086 Wh, descent 147 Wh (pd books 35). The descent glided at 1.23 m/s for 39.5 min: the 26E has no drag device and cannot sink at pd.DESCENT_RATE 4 m/s below V_Cmax (UPSTREAM FINDING).
* **history: rev 3 first run (bridge defects present)** — Before TECS_PITCH_MAX: TECS held 12.4 deg nose-up at 12.5 m/s EAS on the takeoff climb, under the stall speed. TECS_PITCH_MAX (WOT climb angle at cruise speed) and TKOFF_PITCH_DEG (hot-high corner) were added.
* **history: turbulence on the first model** — CRASH on the takeoff climb at 31 m: the model drew vertical gusts with one 533 m scale length at every height (a 30 s correlated downdraft near the ground). Model defect; replaced by MIL-HDBK-1797's height-dependent Dryden scales.
* **history: sortie on the EAS bridge** — The bridge sent EAS where ArduPilot's SITL expects true airspeed: the autopilot flew 20.1 m/s EAS believing 16.7, drew 1,661 W on station and hit the battery-low failsafe after 1.34 h. Bridge defect, fixed; the parameter file was not at fault.

### The parameter file
| parameter | value | source |
|---|---|---|
| `SCHED_LOOP_RATE` | 100 | sys.T_DELAY_S 17.5 ms > a 20 ms frame; 100 Hz fits it |
| `INS_GYRO_FILTER` | 20 | fcs.F_GYRO_LPF_HZ (the lag fcs's margins include) |
| `SCALING_SPEED` | 16.66 | EAS of fcs.Q_REF: scaler^2 = fcs's q_ref/q schedule |
| `RLL_RATE_P` | 1.1681 | fcs K_p 0.5192 rad/(rad/s) x 45 / sd.DA_MAX |
| `RLL_RATE_I` | 0.4062 | P x fcs W_phi/N_INT (0.348 rad/s): ADDED, fcs has no roll integrator |
| `RLL_RATE_D` | 0.0000 | fcs law has no rate derivative |
| `RLL_RATE_FF` | 0.0000 | fcs law has no feed-forward; AUTOTUNE adds it in flight |
| `RLL2SRV_TCONST` | 0.2723 | 1 / fcs K_phi 3.6726 |
| `RLL2SRV_RMAX` | 35 | full-aileron steady roll rate at AIRSPEED_MIN (dyn Cl_da, Cl_p) |
| `RLL_RATE_NEF` | 1 | roll-rate error notch = FILT1 (fcs NOTCH_SET_ROLL, wing mode) |
| `FILT1_TYPE` | 1 | notch |
| `FILT1_NOTCH_FREQ` | 6.792 | fcs NOTCH_SET_ROLL centre (flutter's wing mode) |
| `FILT1_NOTCH_Q` | 0.7171 | gives ArduPilot's biquad Q 0.333 = 1/(2 zeta_p) |
| `FILT1_NOTCH_ATT` | 20.0 | 20 log10(zeta_p/zeta_z), fcs depth |
| `PTCH_RATE_P` | 1.0466 | fcs K_q 0.5814 x 45 / sd.DE_MAX |
| `PTCH_RATE_I` | 0.2378 | fcs K_q x w_ith (0.2272): fcs's attitude integrator on the rate loop |
| `PTCH_RATE_D` | 0.0000 | fcs law has no rate derivative |
| `PTCH_RATE_FF` | 0.0000 | fcs law has no feed-forward |
| `PTCH2SRV_TCONST` | 0.5175 | 1 / fcs K_theta 1.9324 |
| `PTCH_RATE_NEF` | 2 | pitch-rate error notch = FILT2 (fcs NOTCH_SET_PITCH, tail mode) |
| `FILT2_TYPE` | 1 | notch |
| `FILT2_NOTCH_FREQ` | 5.042 | fcs NOTCH_SET_PITCH[0] centre (tail heave on the booms) |
| `FILT2_NOTCH_Q` | 0.8536 | gives ArduPilot's biquad Q 0.500 |
| `FILT2_NOTCH_ATT` | 20.0 | fcs depth |
| `YAW2SRV_DAMP` | 1.4842 | fcs K_r 0.8246 x 45 / sd.DR_MAX (washout 5 s here vs fcs 1 s) |
| `YAW2SRV_INT` | 0.00 | fcs has no sideslip integrator |
| `YAW2SRV_SLIP` | 0.00 | fcs has no sideslip loop |
| `KFF_RDDRMIX` | 0.953 | -Cn_da DA_MAX / (Cn_dr DR_MAX), dyn: cancels adverse yaw |
| `ARSPD_USE` | 1 | the aircraft cruises at 1.3 Vs: airspeed is mandatory |
| `AIRSPEED_STALL` | 12.81 | pd.stall_speed(MTOW, rho_SL), EAS |
| `AIRSPEED_MIN` | 16 | pd.CAT_EXIT_V_FACTOR x Vs = 15.38 EAS, UP (integer param) |
| `AIRSPEED_CRUISE` | 16.66 | pd.V_CRUISE_EAS (1.3 Vs) |
| `AIRSPEED_MAX` | 21 | sd.V_CMAX = 21.66 EAS, DOWN (integer param) |
| `STALL_PREVENTION` | 1 | cruise is 8% above V_min |
| `ROLL_LIMIT_DEG` | 31 | bank at which cruise speed reaches AIRSPEED_MIN x sqrt(n) |
| `PTCH_LIM_MAX_DEG` | 14 | WOT climb at 1.2 Vs, SL: 8.2 deg + margin |
| `PTCH_LIM_MIN_DEG` | -13 | TECS_SINK_MAX at V_max: -7.4 deg - margin |
| `TECS_PITCH_MAX` | 6 | WOT climb at AIRSPEED_CRUISE, sea level: 6.0 deg (ArduPilot's rule) |
| `TECS_CLMB_MAX` | 1.90 | fcs.CLIMB_DESIGN roc, WOT at the 3,700 m station |
| `TECS_SINK_MIN` | 1.33 | pd: V_cruise / (L/D) at cruise |
| `TECS_SINK_MAX` | 1.89 | pd.DESCENT['rate_top']: the V_Cmax idle glide from the station, derived from the polar (rev 6) |
| `TECS_TIME_CONST` | 4.40 | 1 / fcs altitude-loop crossover |
| `TRIM_THROTTLE` | 36 | prop cruise shaft power / pd shaft power available at cruise |
| `THR_MAX` | 100 | R-PD-MOTOR rating is continuous |
| `NAVL1_PERIOD` | 17.0 | L1 natural frequency = fcs track crossover |
| `WP_LOITER_RAD` | 148 | cruise TAS at half the bank limit |
| `RTL_ALTITUDE` | 290 | rec.H_DEPLOY_NOM: the rally loiter (mission's last leg, or an RTL) is at the deployment height |
| `TKOFF_THR_MINACC` | 16.2 | half the lowest mean rail acceleration (cold sea-level field) |
| `TKOFF_THR_DELAY` | 0 | pd.launch_case puts the motor at full power on the rail |
| `CHUTE_ENABLED` | 1 | the aircraft lands under its canopy |
| `CHUTE_TYPE` | 10 | servo-fired release |
| `CHUTE_DELAY_MS` | 500 | rec.T_SEQ: motor braked, prop folded, hatch off |
| `CHUTE_ALT_MIN` | 0 | a partial canopy beats none below rec's floor (FHA): no inhibit |
| `CHUTE_CRT_SINK` | 7.3 | 1.25 x the steepest commanded descent at V_max (station) |
| `BATT_CAPACITY` | 128000 | pd.PACK P x cell Ah |
| `BATT_CRT_MAH` | 29091 | unusable (1-DOD) + pd's reserve r/(1+r) of usable |
| `BATT_LOW_MAH` | 35289 | critical + glide-down + nav's rally leg (174 Wh, 30 km into 10 m/s) |
| `BATT_FS_LOW_ACT` | 1 | RTL resolves to the RALLY point (RALLY_TOTAL 1), never home: arrives at the deployment height |
| `BATT_FS_CRT_ACT` | 5 | reserve gone: canopy where it is, not an impact |
| `SERVO1_FUNCTION` | 4 | left aileron |
| `SERVO2_FUNCTION` | 19 | elevator |
| `SERVO3_FUNCTION` | 70 | pusher ESC |
| `SERVO4_FUNCTION` | 21 | left fin rudder |
| `SERVO5_FUNCTION` | 4 | right aileron |
| `SERVO6_FUNCTION` | 21 | right fin rudder |
| `SERVO7_FUNCTION` | 27 | recovery sequencer trigger |
| `SCR_ENABLE` | 1 | fischer26e_recovery.lua, fischer26e_icing.lua |
| `SCR_USER1` | 1 | 1 = recovery script may release the canopy at the rally loiter |
| `SCR_USER2` | 0 | 1 = icing declared (R-ENV-7): raises the speed floor |
| `FS_GCS_ENABL` | 1 | nav R-NAV-5: the FC declares the link loss (logging, Lua); the action is Continue |
| `FS_SHORT_ACTN` | 0 | nav: continue the mission through a link outage (no RTL: operator 2026-11-01) |
| `FS_LONG_ACTN` | 0 | nav: continue the mission through a link outage (no RTL: operator 2026-11-01) |
| `FS_LONG_TIMEOUT` | 1200 | nav T_LINK_OUTAGE_DESIGN_S: 20 min before a long failsafe is even declared |
| `RALLY_TOTAL` | 1 | nav: one rally point per sortie; any RTL (battery low) goes there, never home |
| `RALLY_LIMIT_KM` | 0 | nav: the rally point is used whatever its distance (0 = no limit) |
| `RTL_AUTOLAND` | 0 | nav: no autoland; the canopy is the landing (rec) |
| `EK3_SRC1_POSXY` | 6 | source set 1 (DEFAULT, rev 10): the Jetson's image-referenced / VIO solution (nav section 3) |
| `EK3_SRC1_VELXY` | 6 | source set 1: external navigation velocity |
| `EK3_SRC1_POSZ` | 1 | baro-DEM altitude in both sets (fcs section 8) |
| `EK3_SRC1_YAW` | 6 | the Jetson's heading from the image match (replaces the magnetometer's 2 deg) |
| `EK3_SRC2_POSXY` | 3 | source set 2: GNSS (CRPA, R-NAV-6), selected by the Jetson only when validated against the image chain (aj R-AJ-8) |
| `EK3_SRC2_VELXY` | 3 | source set 2: GNSS |
| `EK3_SRC2_POSZ` | 1 | baro-DEM altitude |
| `EK3_SRC2_YAW` | 1 | compass as the fallback heading (fcs SIGMA_HDG_MAG_DEG, ATP-49 swing) |
| `EK3_SRC3_POSXY` | 0 | source set 3: dead reckoning (no position source): airspeed, wind estimate and compass only |
| `EK3_SRC3_VELXY` | 0 | source set 3: none |
| `EK3_SRC3_POSZ` | 1 | baro-DEM altitude |
| `EK3_SRC3_YAW` | 1 | compass |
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
FISCHER 26E — ARDUPLANE PARAMETERS, SITL MODEL AND FLIGHT-CODE HOOKS
target ArduPlane Plane-4.7.1; aircraft MTOW 65.08 kg, S 4.70 m^2, cruise 16.66 m/s EAS

============================================================================================
1. RATE AND ATTITUDE LOOPS — fcs's design law in ArduPlane's units
============================================================================================
  scaler datum SCALING_SPEED 16.66 m/s EAS (fcs.Q_REF 170.0 Pa): ArduPlane's
  scaler^2 = (SCALING_SPEED/EAS)^2 is fcs's q_ref/q schedule, so one gain set holds everywhere.
  axis                 fcs gain  surface max                  ArduPlane
  roll   K_p 0.5192 rad/(rad/s)         20 deg          RLL_RATE_P 1.1681
                K_phi 3.673 1/s                    RLL2SRV_TCONST 0.272
  pitch  K_q 0.5814 rad/(rad/s)         25 deg         PTCH_RATE_P 1.0466
                 K_th 1.932 1/s                   PTCH2SRV_TCONST 0.517
              w_ith 0.227 rad/s                      PTCH_RATE_I 0.2378
  yaw    K_r 0.8246 rad/(rad/s)         25 deg        YAW2SRV_DAMP 1.4842
  Structural differences, stated rather than hidden:
  * ArduPlane carries the pitch integrator on the RATE error, fcs on the attitude error; the
    I gain is matched on the integral of attitude error, which adds 12% to the
    proportional attitude stiffness (the -I x delta-theta term of the rate integral).
  * fcs has no roll integrator; RLL_RATE_I is ADDED at fcs's own PI-zero rule (0.348 rad/s).
  * ArduPlane's yaw-damper washout is fixed at 0.2 rad/s (5 s); fcs designed
    for 1 s. The damper passes more of a steady turn's yaw rate here; YAW2SRV_RLL
    (turn-rate compensation, default 1) removes the coordinated part.

============================================================================================
2. STRUCTURAL NOTCHES — fcs's sets in ArduPilot's filter
============================================================================================
  roll (wing mode)      6.792 Hz, biquad Q 0.333 (param Q 0.7171), 20.0 dB  FILT1 -> RLL_RATE_NEF
  pitch (tail heave)    5.042 Hz, biquad Q 0.500 (param Q 0.8536), 20.0 dB  FILT2 -> PTCH_RATE_NEF
  NOT CARRIED: fcs's second pitch notch 9.23 Hz (zeta_p 0.6). AC_PID has one error
  notch per axis; INS_HNTCH would notch the roll gyro too, which fcs did not analyse. R-ARDU-2.
  The FILT parameter documentation gives 10-495 Hz and Q 1-10; these modes sit at 5-7 Hz with
  Q < 1. The code accepts them (it initialises any centre above half the bandwidth); a GCS
  may warn. At SCHED_LOOP_RATE 100 Hz both centres are far below Nyquist.

============================================================================================
3. SPEEDS, LIMITS, ENERGY
============================================================================================
  Vs 12.81, V_min 15.38 (1.2 Vs), cruise 16.66, V_max 21.66 m/s EAS
  bank limit 31 deg: at cruise speed a 1.174 g turn reaches V_min x sqrt(n).
  pitch limits -13 / +14 deg (climb attitude 8.2, dive -7.4).
  TECS pitch cap 6 deg (WOT climb at cruise EAS, SL 6.0); takeoff minimum pitch 5 deg (same at the 1,500 m ISA+35 corner 5.9).
  TECS climb 1.90 m/s, sink 1.33..1.89 m/s, time constant 4.40 s; trim throttle 36%.
  L1 period 17.0 s, loiter radius 148 m, full-aileron roll rate at V_min 35 deg/s.
  battery 128,000 mAh: low at 35,289 mAh remaining (RTL to the rally point: glide-down + nav's 174 Wh rally leg), critical at 29,091 (parachute).
  recovery: rally loiter at 290 m, canopy 500 ms after motor stop, upset sink 7.3 m/s.
  denial policy (rev 8, nav section 6/8): link loss = Continue (FS_SHORT/LONG_ACTN 0, long timeout 1200 s); RALLY_TOTAL 1 so any RTL goes to the rally point, never home; the Lua releases at the rally loiter or at 2.97 h after arming; EK3 source set 2 is the Jetson's external navigation. Rally test geometry: 10 km east of the field.
  descent (rev 6): DO_CHANGE_SPEED to 21 m/s EAS (floor of V_Cmax 21.66) before the glide-down; idle glide sinks 1.89 m/s at the station to 1.60 m/s at the field (mean 1.73): 30.8 min at V_Cmax as pd books it, 32.5 min at the integer speed. Left at AIRSPEED_CRUISE the same glide takes 43.8 min (rev 4's SITL descent took 39.5 min, the 4 m/s assumption 13).
  rail: throttle on at 16.2 m/s^2 (50% of the cold sea-level mean 3.30 g).

============================================================================================
4. THE SITL FLIGHT MODEL
============================================================================================
  mass 65.08 kg, Ixx/Iyy/Izz/Ixz 63.69/62.49/124.46/3.90 kg m^2 (dyn, full fit)
  trim: CL 0.7988 at body alpha 0.40 deg, elevator -3.29 deg (sd.trim)
  thrust: actuator disc, profile efficiency 0.721 static -> 0.873 at cruise (prop static thrust, prop BEMT)
  rail 3.00 m at 10 deg, mean 4.22 g at the design field; canopy 4 reefed stages to 48.3 m^2 C_D S

============================================================================================
5. FILES WRITTEN
============================================================================================
  out/ardupilot/fischer26e.param
  out/ardupilot/fischer26e_flighttest.param
  out/ardupilot/fischer26e_icing.lua
  out/ardupilot/fischer26e_model.json
  out/ardupilot/fischer26e_rally.waypoints
  out/ardupilot/fischer26e_recovery.lua
  out/ardupilot/fischer26e_sitl.parm
  out/ardupilot/fischer26e_sitl_check.waypoints
  out/ardupilot/fischer26e_sortie.waypoints

============================================================================================
REQUIREMENTS
============================================================================================
  R-ARDU-1  [SITL then HIL] Fly the parameter file on ardupilot/sim26e.py (done for the release, see 26E-ARDUPILOT.md), then on a hardware-in-the-loop bench with the real servos, before any flight.
  R-ARDU-2  [GVT, then flight] fcs's second pitch notch is not carried; confirm on the GVT that the tail's second mode is outside the pitch loop's band, or carry it as INS_HNTCH and re-run fcs's margins with it.
  R-ARDU-3  [AUTOTUNE flight] The rate FF terms are zero (fcs's law). Run AUTOTUNE level 4-6 in calm air at altitude; accept its FF if P and I stay within 30% of this file's values.

  selfcheck: 29 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * PITCH_MARGIN_DEG 5
      transient room above the computed climb and below the computed dive attitude
  * LOITER_BANK_FRAC 0.5
      the other half of the bank limit for wind correction in the orbit
  * RALLY_POINT east of the field by nav.RALLY_STANDOFF_M
      test geometry; the operator names the rally point per sortie (R-NAV-7)
  * CRT_SINK_MARGIN 1.25
      upset declared at 1.25x the steepest commanded descent
  * MINACC_FRAC 0.5
      throttle-on threshold vs the lowest mean rail acceleration
  * throttle = fraction of shaft power available
      ESC command linearisation, in both the param and the SITL model
  * SITL_HOME, STATION_OFFSET_M
      test geometry only; the mission must be re-anchored

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
