Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Control, Autonomy and Communications

Document: FM-05, V5 final (re-baseline), 2026-11-05 (re-baseline: the variant genset operating limit of FM-SW-019 follows the re-sized model (17.9 kW set: firm-field cruise at most 9.2 km/h); the gate-closed switch now also covers the heavier gate with the bay standoff hood; nothing else in the control architecture changed. V5: fibre on a stationary bobbin with guide tube and roller fairlead in the cage rear gate; genset-variant operating limit logic FM-SW-019; exhaust-to-intake separation and CO stop; mast on a 0.50 m stub. V4: gimbal stabilisation requirement 250:1 / 48 dB; cooling-kit enable and load-shed logic FM-SW-018). Numbers from `model/spec.json` and `model/electrical.json` (`fibre` block, computed in `model/electrical.py`). Autonomy performance is OPEN until field trials; nothing in this document is a measured result. The threat-warning functions are sensor-only: NO weapon, NO automatic targeting.

## 1. Scope

Compute, sensing, the three communication paths (fibre primary, route replay fallback, frequency-hopping radio tertiary), the operator station, the vehicle state machine including ABORT_TO_COVER, HALT and the MAST_UP flag, path replay, software requirements and the cybersecurity minimum. The threat warning sensors and obscurant dischargers that feed ABORT_TO_COVER are defined in doc 13; they are sensor-only, and no kinetic or electronic response to a threat exists or is provided for anywhere in the vehicle. The optional overwatch mast with the Fischer26E-LE ISR gimbal is defined in doc 16; it is likewise sensor-only, with no weapon, fire control or targeting output.

## 2. Compute architecture

| Unit | Role | Interfaces | Power |
|---|---|---|---|
| Vehicle controller (VC) | Safety-rated real-time controller: state machine, torque commands, e-stop, watchdogs, HVIL/BMS supervision, pendant input | CAN A (BMS, inverter L, inverter R, genset DC-DC, DC-DC aux), CAN B (pendant, I/O nodes), discrete e-stop lines, Ethernet to AC | 24 V, part of 120 W compute budget |
| Autonomy computer (AC) | INS fusion, odometry, visual odometry, path record/replay, video encoding, fibre telemetry multiplexing, threat track fusion (doc 13) | Ethernet to cameras, INS, media converter, acoustic front end; CAN B to radar modules; Ethernet to VC | 24 V, part of 120 W plus the 70 W threat processing allocation of doc 13 |

| ID | Requirement |
|---|---|
| FM-CTL-001 | The VC shall be a separate unit from the AC with its own power supply filter and its own watchdog; failure of the AC shall not prevent the VC from reaching SAFE_STOP. |
| FM-CTL-002 | The VC shall be the only node permitted to send torque commands to the inverters. The AC sends a velocity and curvature request to the VC, which limits it against state, SoC, temperature and e-stop. |
| FM-CTL-003 | CAN A shall run at 500 kbit/s with a 10 ms BMS heartbeat and 10 ms inverter status; loss of either for 500 ms is a FAULT. |
| FM-CTL-004 | Cameras and INS shall be on a dedicated Ethernet segment (gigabit, PoE for cameras) separate from the VC-AC link. |

## 3. Sensors

| Sensor | Quantity | Purpose | Note |
|---|---|---|---|
| INS (tactical-grade MEMS IMU with integrated navigation filter) | 1 | attitude, heading, dead reckoning | accepts external odometry input over serial/CAN; no GNSS receiver fitted (FM-CTL-020) |
| Track odometry | 2 (one per sprocket encoder) | distance and differential heading | from inverter resolver counts over CAN |
| Stereo camera, front | 1 pair | teleop view, visual odometry, obstacle cueing | IP67, heated window, 1280x720 at 30 fps |
| Stereo camera, rear | 1 pair | reverse teleop, LINK_LOSS_REVERSE, visual odometry | as front |
| Thermal camera, front | 1 | night and smoke driving, casualty location | uncooled LWIR 640x512 |
| Short-range lidar | 0 to 2 | optional, obstacle stop in LOADING and creep | OPEN: not in the 60 kg electronics mass budget |
| Interior CO2, CO and temperature | 1 each | life support, see FM-06; CO above 30 ppm stops the genset (FM-MED-027). The exhaust outlet is more than 3 m from the ventilation intake (3.466 m between ASSUMED positions, `exhaust_intake`, D-57), but the plume can reach the rear-top intake in a tail wind or at creep (no CFD), so the CO stop remains the mitigation | on CAN B |
| Interior camera and audio | 1 | casualty monitoring | see FM-06 |
| 24 GHz FMCW radar module | 2 (forward, rear) | threat warning: bearing, range, closing speed, confidence of an approaching small UAS; about 100 deg azimuth each | doc 13; detection of 0.01 m2 RCS at 300 m is DESIGN INTENT / OPEN; on CAN B |
| Acoustic array, 4 microphones | 1 | threat warning: bearing and confidence from FPV motor signature | doc 13; range OPEN; Ethernet to AC |
| Fischer26E-LE ISR gimbal on the overwatch mast (optional kit) | 1 fitted, provision for 2 | EO/IR confirmation of a threat-warning cue at a stationary halt; operator view over obstacles from 6.262 m (mast on a 0.50 m stub post on the capsule roof) | doc 16; EO 2.44 deg narrow, LWIR 640 px 12.6 deg, 60 deg/s slew, all ASSUMED until Fischer26E-LE data; stabilisation requirement 250:1, 48 dB (residual LOS jitter <= 0.10 mrad for base motion up to 25 mrad at <= 2 Hz, `mast.json` `stabilisation`), unverified; video on Ethernet to AC, control on CAN B; sensor-only |
| Mast head anemometer | 1 per mast | wind auto-stow above 15 m/s mean / 22.5 m/s gust (FM-MST-023) | doc 16; on CAN B |

## 4. Communications

### 4.1 Fibre-optic link (primary)

The vehicle carries 20 km of ITU-T G.657.A2 bend-insensitive single-mode fibre (250 um coated, 125 um glass) wound on a stationary bobbin on the capsule roof at the rear, inside the slat cage (model x -1.060 m, `assumptions.spool_x_m`; outer radius 0.18 m). The fibre pays off over the end of the bobbin, as on fibre-optic FPVs and wire-guided missiles: the bobbin does not rotate, so there is no spool speed, no spool brake and no start-up inertia (`fibre.spool_basis`). From the bobbin the fibre runs through a guide tube (bend radius 50 mm) to a roller fairlead of 40 mm radius in the top rail of the cage rear loading gate (x -1.681 m, 0.621 m aft of the bobbin, `fibre.path`, `spool_to_fairlead_dx_m`) and leaves the vehicle behind it. Design minimum bend radius 30 mm = 4 x the 7.5 mm G.657.A2 minimum (D-54, D-55). The fairlead is part of the 7.7 kg gate BOM line (0.6 kg, doc 07). The guide-tube route, the bobbin mounting and the clearances of the bobbin and the gate are CAD values: see `cad/README.md`. The operator end is fixed at the dugout. Link budget CALCULATED in `electrical.py` section 9 for a 1310 nm SM optic with 0 dBm launch and -24 dBm sensitivity.

| Item | Value |
|---|---|
| Fibre length on the bobbin | 20 km, G.657.A2, 250 um coated, about 1.2 kg glass and coating [`fibre.spool_fibre_mass_kg`]; bobbin, mounting and guide are the remainder of the electronics budget |
| Attenuation 0.35 dB/km x 20 km | 7.0 dB |
| Connectors 4 x 0.5 dB, splices 2 x 0.3 dB | 2.6 dB |
| Total loss | 9.6 dB |
| Optical budget | 24 dB |
| Margin | 14.4 dB (DESIGN INTENT; measured OTDR trace per bobbin is the acceptance test) |
| Pay-out rate at cruise | 4.17 m/s |
| Unwinding tension | < 0.5 N at 4.17 m/s, ASSUMED (owner value, `fibre.unwind_tension_max_n`); it rises with pay-out speed and with the winding pattern; to be confirmed by an unwinding test |
| Proof-test load on the glass | 8.461 N (100 kpsi = 0.6895 GPa on 0.01227 mm2); unwinding tension / proof load 0.059 (D-56) |
| Pay-off tension device | none fitted on the stationary bobbin; any tension device added in detail design shall not exceed 2.0 N (0.24 of the proof load) |
| Bend radii | guide tube 50 mm, roller fairlead 40 mm, design minimum 30 mm (G.657.A2 minimum 7.5 mm x 4) |
| Traffic | one fibre, one wavelength per direction (1310/1550 bidi optic): H.265 video 3 streams, telemetry 50 Hz, control 50 Hz, audio |
| Media converter | ruggedised bidi SFP to Ethernet, on the AC Ethernet segment |

| ID | Requirement |
|---|---|
| FM-CTL-005 | The fibre shall be the only control path used outside the dugout in normal operation. |
| FM-CTL-006 | On fibre break (loss of link-layer carrier or no valid control frame for 500 ms) the VC shall ramp the velocity command down to creep speed (5 km/h, not zero) within 2 s and continue along the recorded track under AC control, start the 30 s link-loss timer, and switch the AC to prepare a RETURN path. The vehicle does not stop in place. If the link is not restored within 30 s the vehicle enters LINK_LOSS_REVERSE (section 6) and replays the recorded track in reverse. 30 s at cruise would be 125 m of travel if the vehicle were not slowed [`fibre.distance_in_timeout_at_cruise_m`]; at creep it is about 42 m, so the LINK_LOSS_REVERSE entry point is within 50 m of the loss point. Matches FM-SYS-030. |
| FM-CTL-007 | The fibre path shall have a cutter at the fairlead so the operator or the VC can release the fibre on command (end of mission, snag). Cutting the fibre is a deliberate LINK_LOSS and triggers the same behaviour. A snag shall break the fibre rather than load the bobbin mounting (FM-SYS-034). |
| FM-CTL-008 | A pay-out counter at the fairlead roller shall report the paid-out fibre length to the VC; the VC shall refuse OUTBOUND beyond 18 km of pay-out. |
| FM-CTL-008a | (V5) The fibre shall pay off a stationary bobbin through a guide tube and a roller fairlead in the cage rear gate top rail with every bend at or above 30 mm radius; the unwinding tension shall stay below the 8.46 N proof load (ASSUMED < 0.5 N at 4.17 m/s). CALCULATED (D-54 to D-56) on design values; DESIGN INTENT until the unwinding test (doc 10). |

### 4.2 Route replay (secondary)

Not a radio path. If the fibre is lost, the vehicle has no operator; it returns on its own recorded track (section 7).

### 4.3 Frequency-hopping radio (tertiary, last resort)

FM-CTL-009: a frequency-hopping radio link is fitted for control and low-rate telemetry only. It is a last resort. It shall be powered off by default, enabled only by a deliberate operator action at the station, and shall carry no video. It shall never be used to issue commands to a vehicle that still has a working fibre. The radio exists so that a vehicle stranded in FAULT with a cut fibre can be driven out of the grey zone at creep speed; its emission is detectable and its use is an operational decision, not an engineering default.

### 4.4 Operator station

Ruggedised case in the dugout: fibre termination and media converter, a 24 V supply, two displays (front stereo/thermal, rear and status), a hand controller with velocity and curvature axes, a hardware e-stop (FM-CTL-030), an audio headset for the casualty intercom, and a laptop running the station software (map, recorded track, state, SoC, O2, CO2, cell temperature, fibre remaining). The station logs everything the vehicle sends (section 9).

## 5. Operator interface summary

| Control | Action |
|---|---|
| Hand controller | velocity and curvature request in TELEOP and OUTBOUND_RECORD |
| Mode selector | IDLE, TELEOP, OUTBOUND_RECORD, RETURN_REPLAY (guarded) |
| E-stop | hardware, latched, lights SAFE_STOP |
| Genset switch | on, off, auto (BMS-controlled) |
| Rear door | open and close request (vehicle must be IDLE or LOADING) |
| Fibre cut | guarded, two-action |
| Radio enable | guarded, two-action, logged |
| Threat arm | guarded, two-action, logged; energises the obscurant firing circuit only together with the mechanical safe/arm key on the hull (doc 13 FM-TWS-023); auto-expires after 60 s unless refreshed |
| Obscurant fire | guarded, two-action, logged; forward pair or rear pair (FM-TWS-025) |
| Threat override | any mode selection or e-stop leaves ABORT_TO_COVER (FM-TWS-034) |
| Halt | enters HALT from TELEOP or OUTBOUND_RECORD (vehicle stops, brakes applied); any velocity request leaves it after the mast is stowed |
| Mast raise / stow | raise only in LOADING or HALT with the vehicle stationary; stow at any time; logged (doc 16) |
| Gimbal | slew, zoom and channel select from the hand controller while MAST_UP; cue-follow on by default |

## 6. Vehicle state machine

| State | Behaviour | Entry | Exit and timeout |
|---|---|---|---|
| IDLE | contactors closed, torque zero, brakes applied, genset per BMS | power-up, end of any task | operator selects a mode; pendant plugged in goes to LOADING |
| TELEOP | operator drives over fibre, no recording | operator | link loss 30 s then LINK_LOSS_REVERSE; e-stop then SAFE_STOP |
| OUTBOUND_RECORD | operator drives, AC records the track (section 7) | operator, from IDLE at the dugout | arrival: operator selects LOADING; link loss 30 s then LINK_LOSS_REVERSE |
| LOADING | torque zero, brakes applied, genset stopped, rear door may be opened and slide rails extended, pendant drive allowed at 2 km/h max with door closed and rails retracted | operator or pendant | operator selects RETURN_REPLAY; door must be closed and latched (two switches) and rails retracted (switch) first; no timeout |
| RETURN_REPLAY | AC replays the recorded track in reverse, operator supervises and may take over into TELEOP | operator | arrival at start point: IDLE; link loss then LINK_LOSS_REVERSE (continues replay, operator view lost) |
| LINK_LOSS_REVERSE | AC drives back along own track at creep speed 5 km/h without operator; stops only at the start point or on obstacle contact | 30 s without valid control frames in any driving state | link restored for 5 s: previous state with operator confirmation; obstacle stop 60 s: retry 3 times then SAFE_STOP; start point reached: IDLE |
| ABORT_TO_COVER | confirmed threat (doc 13 FM-TWS-011): operator alerted with bearing; if entered from a driving state, speed randomised 5 to 15 km/h on the recorded track and, if a cover waypoint exists within 150 m along the track, drive to it and stop; if entered from LOADING, fire the discharger pair facing the threat (only with safe/arm key in ARM and operator arm present), hold the rear door closed if a casualty is aboard, else continue loading under smoke; no manoeuvre leaves the recorded track; no kinetic response exists | confirmed threat in TELEOP, OUTBOUND_RECORD, RETURN_REPLAY, LINK_LOSS_REVERSE or LOADING | 90 s with no confirmed detection: previous state (previous speed restored); operator override at any time: selected state; e-stop: SAFE_STOP; link loss while in this state from a driving state: LINK_LOSS_REVERSE after the usual 30 s |
| HALT (sub-state of TELEOP and OUTBOUND_RECORD) | torque zero, brakes applied, recording paused, genset per BMS; the only state other than LOADING in which MAST_UP may be set | operator halt command with vehicle speed below 0.1 km/h for 2 s | any velocity request: mast auto-stows first, then the parent state resumes; link loss, threat and e-stop as the parent state |
| SAFE_STOP | torque zero, brakes applied, contactors stay closed, all logging on, beacon off | e-stop, IMD fault, BMS fault, controller fault, replay unable to proceed | operator reset over any link; if no link, after 10 min the VC retries LINK_LOSS_REVERSE once if the track is valid and no HV fault exists |
| FAULT | contactors open, 24 V life support running, radio may be enabled by operator | HV fault, HVIL open, watchdog expiry | manual recovery only |

FM-CTL-010: the vehicle shall never remain stationary in the grey zone by design choice. Every state reachable without an operator (LINK_LOSS_REVERSE, SAFE_STOP) shall attempt to continue toward the recorded start point; stopping in place is accepted only for a hardware fault that removes torque capability or for an obstacle that three retries cannot clear. FM-CTL-011: all timeouts in the table are parameters in a signed configuration file, with the defaults as listed.

| ID | Requirement |
|---|---|
| FM-CTL-030 | ABORT_TO_COVER shall be entered from any driving state or LOADING on a confirmed threat from the AC threat list (doc 13 FM-TWS-011) and shall exit to the previous state after 90 s without a confirmed detection; the 90 s and the confidence threshold are signed configuration parameters. |
| FM-CTL-031 | In ABORT_TO_COVER from a driving state the VC shall draw the velocity command uniformly from 5 to 15 km/h, re-drawn every 3 to 6 s, never above the limit of the previous state, and the AC shall keep the vehicle on the recorded track; if an operator-tagged cover waypoint exists within 150 m along the track the AC shall drive to it and stop. |
| FM-CTL-032 | In ABORT_TO_COVER from LOADING the VC shall refuse a rear door-open request while any litter latch switch reports a casualty aboard; the manual latches and the in-cell e-stop are unaffected. |
| FM-CTL-033 | The VC shall energise a discharger bridgewire output automatically only in ABORT_TO_COVER, only with vehicle speed 5 km/h or less, and only with the hardware safe/arm key and the operator arm relay closed (doc 13 FM-TWS-023, -024); the VC shall never command all four tubes. |
| FM-CTL-034 | The operator shall be able to leave ABORT_TO_COVER at any time by selecting any mode or by e-stop; the override is logged. |
| FM-CTL-035 | No state, output or interface of the control system shall exist for a kinetic or electronic response to a threat (FM-SYS-123, FM-TWS-001). |

**MAST_UP flag (doc 16).** MAST_UP is a flag, not a state. It is true from the start of a raise until the stowed-and-locked switch closes after a stow.

| ID | Requirement |
|---|---|
| FM-CTL-040 | The VC shall accept a mast raise command only in LOADING or HALT, with vehicle speed below 0.1 km/h for 2 s and brakes applied (FM-MST-020). |
| FM-CTL-041 | While MAST_UP is true the VC shall hold torque at zero; the stowed-and-locked switch shall be wired in the traction enable chain as well as read by the VC (FM-MST-021). |
| FM-CTL-042 | Any velocity request, mode change to a driving state or RETURN_REPLAY selection while MAST_UP is true shall command a stow first and release torque only when the lock switch closes (FM-MST-022). |
| FM-CTL-043 | The VC shall command a stow on entry to ABORT_TO_COVER, on fibre link loss above 2 s, on SAFE_STOP or FAULT (from the 24 V aux supply), and on mast-head wind above 15 m/s mean (10 s) or 22.5 m/s gust (FM-MST-023). E-stop halts mast motion where it is; the stow follows the reset. |
| FM-CTL-044 | The AC shall cue the gimbal to every unconfirmed radar or acoustic bearing while MAST_UP is true; a gimbal IR track inside the cue shall add to the fused confidence of FM-TWS-011. The gimbal track shall not select or aim the discharger pair (FM-MST-002). |

## 7. Path record and replay

Method: the AC records at 10 Hz a track of INS position and heading, fused with track odometry (sprocket encoders) and corrected by stereo visual odometry from both camera pairs. On replay the vehicle follows the recorded track in reverse order, using the rear cameras as the forward view, with a pure-pursuit controller on the fused pose and a lateral error limit. There is no GNSS on the vehicle (FM-CTL-020), so the solution drifts with distance; the recorded track and the replay drift the same way only if the sensors behave the same, which is the assumption to be tested.

| Parameter | Value | Status |
|---|---|---|
| Record rate | 10 Hz pose, 30 fps keyframes every 2 m | design |
| Replay speed | 5 km/h (LINK_LOSS_REVERSE), up to 15 km/h (RETURN_REPLAY with operator) | design |
| Drift budget, INS + odometry only, 4 km silent leg | 1 % of distance travelled = 40 m, DESIGN INTENT | to be measured: 10 runs over the 4 km test track, report 95th percentile |
| Drift budget with visual odometry and keyframe matching | 0.3 % of distance = 12 m over 4 km, DESIGN INTENT | same test |
| Lateral tolerance before replay abort | 2.0 m, then SAFE_STOP and retry | design; depends on measured drift |
| Replay over 20 km with fibre intact | operator-supervised; drift corrected by operator | n/a |

FM-CTL-012: the AC shall report an estimated position uncertainty (1 sigma) continuously and shall refuse LINK_LOSS_REVERSE at speeds above 5 km/h when the estimate exceeds 5 m. FM-CTL-013: the track shall be stored in non-volatile memory on both the AC and the VC so that an AC reboot does not lose it. Autonomy performance (drift, obstacle handling, success rate of unaided return) is OPEN until field trials.

## 8. Software requirements

| ID | Requirement |
|---|---|
| FM-SW-001 | The VC shall have a hardware watchdog (external, 100 ms window); expiry opens the torque enable line to both inverters and lights FAULT. |
| FM-SW-002 | The AC shall have a software watchdog supervised by the VC over Ethernet at 10 Hz; AC loss puts the VC into SAFE_STOP unless in TELEOP with fibre, where operator driving continues without autonomy. |
| FM-SW-003 | On any VC fault, loss of CAN A heartbeat, or e-stop, both inverters shall receive torque zero and the torque-enable discrete shall be opened; the inverters shall themselves fall to torque zero on loss of CAN for 100 ms. |
| FM-SW-004 | Hardware e-stops shall exist on the vehicle (four, one per corner, guarded mushroom heads reachable from the ground, the rear ones beside the rear door), one inside the cell reachable from the lower litter (in-cell e-stop, FM-SAF-001), and at the operator station, all in one hardwired loop; any one latches SAFE_STOP. The vehicle e-stops act on the torque-enable line directly, not only through software. |
| FM-SW-005 | A wired pendant (CAN B plus discrete enable, 3 m cable, IP67 connector at the rear) shall provide manual drive at 2 km/h maximum for loading and recovery, with a three-position enabling switch; unplugging the pendant stops the vehicle. Pendant drive is only available in LOADING and IDLE. |
| FM-SW-006 | All CAN frames, Ethernet telemetry, video keyframes, state transitions, operator commands and faults shall be logged on the vehicle (section 9) with a monotonic timestamp; the log shall survive power loss. |
| FM-SW-007 | The VC shall be developed to a documented process (IEC 61508 SIL 2 or ISO 13849 PL d style as DESIGN INTENT); no certification is claimed. |
| FM-SW-008 | Brakes shall be spring-applied, electrically released (inverter-controlled parking brake or hub brake); loss of 24 V applies them. |
| FM-SW-009 | The VC shall limit torque against BMS current limits, inverter temperature and aux SoC; limits are configuration, not code. |
| FM-SW-010 | Firmware update shall be possible only over the wired maintenance port (section 10) with a signed image; the vehicle shall refuse to leave IDLE with an unsigned image. |
| FM-SW-011 | The state machine of section 6 shall be implemented as a single table-driven module with unit tests covering every transition and timeout. |
| FM-SW-013 | The threat list, every ABORT_TO_COVER entry and exit, every speed re-draw, every door-hold refusal, every arm command, safe/arm key state change and discharger firing shall be logged as events (FM-ICD-015) with the sensor data of the preceding 10 s. |
| FM-SW-014 | ABORT_TO_COVER transitions shall be covered by the state-machine unit tests of FM-SW-011, including a simulated-threat injection on the maintenance port (doc 13 section 9), with the firing outputs driven into a test load. |
| FM-SW-015 | The threat-track fusion on the AC shall run in its own process at lower priority than path replay; its failure shall be reported and shall not affect any other AC function (FM-TWS-014). |
| FM-SW-016 | HALT, MAST_UP and every auto-stow trigger (FM-CTL-040 to -043) shall be covered by the state-machine unit tests of FM-SW-011, including a motion request with the mast up, a link loss with the mast up and a simulated wind stow. |
| FM-SW-017 | Gimbal cue, track, raise, stow and wind-stow events shall be logged (FM-SW-013, FM-MST-033); gimbal video shall be recorded with the other streams (FM-ICD-015). |
| FM-SW-018 | The VC shall enable the hot-weather cooling kit (doc 06 FM-MED-030) only while the genset is running and delivering power, shall switch it off when the genset stops or faults, and shall shed 24 V loads in the order of `electrical.json` `power_budget_w.load_shed_priority` (cooling kit first, heating pads last; doc 04 FM-ELE-011). Kit state shall be logged and shown at the operator station with the cell temperature. |
| FM-SW-019 | (V5) When the genset fitted is configured as the 17.9 kW variant set (doc 04 FM-ELE-029), the VC shall shed the cooling kit whenever the genset runs on firm-field cruise and shall limit the cruise speed command to 9.2 km/h in firm-field operation; the operator display shall show the active limit. The terrain case is an operator selection (MUD and firm-field flags), not a sensed value. DESIGN INTENT; not designed or coded. |
| FM-SW-012 | Interior CO2 above 5000 ppm, interior CO above 30 ppm, interior temperature outside 10 to 40 C, or O2 cylinder below 30 bar shall raise an alarm to the operator; none of these shall stop the vehicle. CO above 30 ppm shall stop the genset (FM-ELE-027, FM-MED-027). |

## 9. Data logging

Format and location are defined in FM-09 section 6. Summary: on-vehicle rolling log, 72 h minimum at full rate, on an industrial SSD in the AC, mirrored low-rate (telemetry and events, no video) to the VC's flash, and streamed to the station over fibre.

## 10. Cybersecurity minimum

| ID | Requirement |
|---|---|
| FM-CTL-020 | No GNSS receiver shall be fitted; the vehicle shall not depend on any external RF signal for navigation. |
| FM-CTL-021 | No RF management interface (Wi-Fi, Bluetooth, cellular) shall exist on the vehicle. The FH radio shall carry only the control protocol, authenticated per frame, and shall be hardware-powered off by default. |
| FM-CTL-022 | Firmware images for VC, AC, BMS and inverters shall be signed; the VC shall verify signatures at boot. |
| FM-CTL-023 | The fibre shall be the only control path outside the dugout; the control protocol over fibre shall be authenticated and sequence-numbered so that a spliced-in device cannot inject commands. |
| FM-CTL-024 | The maintenance port (Ethernet, behind a sealed cover) shall be disabled while the vehicle is in any state other than IDLE. |
| FM-CTL-025 | Logs shall contain no cryptographic keys; keys shall be in the VC's secure element and zeroised on a guarded operator command. |

## 11. Open items and limitations

1. Autonomy performance is OPEN: no field trial has been run; the drift budgets in section 7 are design intent, not measurements. The test is 10 runs of the 4 km silent leg, out and back unaided, reporting 95th-percentile lateral error.
2. The fibre pay-out is a concept: stationary bobbin, guide tube and roller fairlead (V5). The unwinding tension (< 0.5 N at 4.17 m/s) is ASSUMED, not measured; it rises with pay-out speed and depends on the winding pattern; the unwinding test is the qualifying test. Behaviour when the vehicle reverses over its own fibre in LINK_LOSS_REVERSE is the single largest unknown in the link-loss case: the fibre leaves the vehicle behind it, into the reversing path. Bend radii are design values not yet modelled in CAD; the guide-tube route and the bobbin and gate clearances are CAD values (`cad/README.md`).
3. The optical budget assumes a 24 dB optic; supplier data and an OTDR acceptance trace per bobbin are needed.
4. Short-range lidar is not in the 60 kg electronics mass budget and is optional; obstacle handling in LINK_LOSS_REVERSE without lidar relies on stereo depth and bump detection by motor current, both unverified.
5. The compute budget (120 W for VC and AC together) is a design allocation; an autonomy computer running stereo visual odometry and H.265 encoding may exceed it. OPEN pending part selection.
6. No cost estimate, no part numbers; INS, cameras, media converter, radio are generic categories.
7. No EMC or environmental test has been done on any electronic unit.
8. The FH radio is a last resort; its range, waveform and detectability are not specified here and depend on the user's radio policy.
9. Functional-safety classification (FM-SW-007) is a process intent; no hazard analysis has been written. That analysis should be the next document in this series.
10. Resolved at V2 (unchanged at V3 and V4): FM-CTL-006 and FM-SYS-030 agree (ramp to creep speed within 2 s and continue along the recorded track, no stop in place, reverse replay at 30 s, no automatic radio). E-stop set per FM-SW-004: four external corner e-stops, one in-cell e-stop and the operator-station e-stop, all in one hardwired loop; this matches doc 09 section 4 and doc 12 FM-SAF-001.
11. ABORT_TO_COVER (FM-CTL-030 to -035) rests on unmeasured sensors (doc 13 section 10): no radar selected, detection range unmeasured, false-alarm rate unknown. A false confirmed detection holds the rear door closed on a casualty for up to 90 s and fires pyrotechnics in LOADING; the operator override is the mitigation. The cover-waypoint source is the operator tag only in this revision. The 70 W threat processing adds to the compute budget problem of item 5.
12. Mud revision (doc 03 section 11) asks this document for three things that are not yet in the state machine of section 6 and are OPEN here: (a) a FORD sub-state (genset stopped before entry, creep only, IMD warning promoted to a stop command, pan-drain reminder on exit; FM-CHS-014, FM-HAZ-19); (b) a WINCH state (torque zero, brakes applied, winch enabled from the operator station or the pendant only, camera check of the exclusion zone, load-cell cut-out at 1.1 x rated pull; FM-CHS-015, FM-HAZ-18); (c) a MUD mode flag for OUTBOUND_RECORD and RETURN_REPLAY that records slip ratio and motor current per track along the route, displays them to the operator, and refuses a replanned segment across unrecorded ground without operator confirmation (FM-CHS-017). None of these is designed or coded.
13. Overwatch mast (doc 16): HALT and MAST_UP are specified here but not designed or coded. Forced stow on ABORT_TO_COVER from LOADING removes the gimbal view while the vehicle stays stationary; the owner should confirm that rule. Gimbal video is a fourth stream on the fibre link and adds to the compute budget of item 5; the 50 W hotel reserve of doc 04 is the only allowance for compute growth. All Fischer26E-LE values are ASSUMED, including whether the gimbal meets the 250:1 (48 dB) stabilisation requirement (T-MST-02). The MAST_UP interlock (no motion with the mast raised) is what excludes mast/hull-bounce coupling (`mast.json` `interlock`); it is a design rule, not a tested function. With the mast on the 0.50 m stub (first mode 1.94 to 2.73 Hz, `mast.json` `stiffness`) the mast mode range no longer brackets the 1.623 Hz hull bounce (`interlock.mast_mode_brackets_hull_bounce` false), but the interlock is kept.
14. Cooling-kit control (FM-SW-018) and the genset-variant operating limit (FM-SW-019) are specified, not designed or coded; the genset-running signal and the terrain selection they depend on are DESIGN INTENT.
15. Exhaust and intake positions are ASSUMED; the measured CAD distance: see `cad/README.md`.
16. No test of any kind has been performed.
