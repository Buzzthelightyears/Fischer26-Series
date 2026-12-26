Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Overwatch Mast and Fischer26E-LE Gimbal

| Field | Value |
|---|---|
| Document | FM-DOC-16 |
| Revision | V5 final (re-baseline): overturning safety factor, tipping lever (track outer edge of the 0.57 m tracks on 1.64 m centres), hull bounce and gross mass re-rendered from the re-sized vehicle; static stability of the vehicle with the mast deployed is in doc 03 section 3d (FM-SYS-150). V5: stub post 400 -> 500 mm, following the 0.50 m roof cage standoff, so the stub top stays at the cage roof plane, now 2.262 m; sensor height 6.262 m; wind, stiffness, line-of-sight and transport figures recomputed; roof now has seven stiffeners at 312.5 mm pitch; fibre spool replaced by a stationary bobbin with a guide tube |
| Date | 2026-11-05 |
| Source of numbers | `model/mast.json` (from `model/mast.py`), `model/bom.csv`, `model/spec.json` (`params.m_mast_kit`, `params.m_mast_stub_kg`, `params.n_masts`, `params.aux_load_w`, `vehicle.hull_roof_m`) |
| Status | Concept. No mast part selected, no Fischer26E-LE data received, nothing built or measured. |

## 1 Purpose and scope

An optional telescoping mast standing on the capsule roof, through a 500 mm stub post and a framed opening in the cage roof, carrying the Fischer26E-LE ISR gimbal, the sensor ball of the owner's no-weapon Fischer26E-LE ISR aircraft. Requirement IDs are FM-MST-nnn; parent is FM-SYS-130 to -134 (doc 01).

"Protect the humans" means two things here, and nothing more:

1. Earlier and confirmed warning for the two loaders and the casualties during the 90 s loading halt (doc 06 section 8): an EO/IR sensor above the hedgerow line confirms, by eye, a radar or acoustic cue from doc 13. With the V5 blast protection limit (doc 17: the capsule does not survive an FPV HE warhead of the reference class bursting at the cage), the seconds this buys matter more, not less (doc 13 section 4a).
2. An operator view over obstacles at a stationary halt (route choice, cover check).

**Scope exclusion.** The kit is sensor-only: no weapon, no fire control, no laser designator or rangefinder output, and no targeting output to any effector. Its video and track go to the operator and the threat list of doc 13; nothing in it selects, aims or fires anything.

All Fischer26E-LE values in this document (mass, power, slew rate, sensor formats, interface) are **ASSUMED** placeholders in `mast.py` until the owner supplies the Fischer26E-LE data.

| ID | Requirement |
|---|---|
| FM-MST-001 | The kit shall contain no weapon, no fire-control function, no designator and no targeting output, and shall reserve no interface for an effector (FM-SYS-123, FM-TWS-001). |
| FM-MST-002 | Gimbal output shall be video and a track (bearing, elevation, confidence) to the AC only; the discharger pair selection of FM-TWS-033 remains on the radar bearing and shall not use gimbal data. |

## 2 Configuration

| Item | Value | Status |
|---|---|---|
| Mount positions | 2 on the capsule roof, front (150 mm left of centre) and rear (150 mm right), each between two of the seven roof stiffeners (312.5 mm pitch); 1 fitted (front), rear is a provision (`params.n_masts` 1); the rear provision shall clear the fibre bobbin and its guide tube (positions and clearances: `cad/README.md`) | DESIGN INTENT |
| Mount height (capsule roof) | 1.762 m (`geometry.mount_height_m` = `vehicle.hull_roof_m`) | CALCULATED |
| Stub post | **500 mm**, 100 x 3 mm 6061-T6 (stub section equals the mast base section), flange-bolted to the 8 mm capsule roof between two roof stiffeners (doc 09 FM-ICD-037); top at 2.262 m, the cage roof plane (`geometry.stub_top_m`); passes through a framed opening in the cage roof panel with a clear gap below 85 mm all round (PG-7 caliber); stub tube 1.23 kg (`tube_stack.stub_tube_kg`), inside the 2.3 kg stub allowance with flange and bolts (V5 CAD stub: tube 1.23 kg + 10 / 6 mm plates 1.09 kg = 2.32 kg, within the 5 % reconciliation gate) | stub section ASSUMED; opening and gap design OPEN |
| Mast | 5-section telescoping 6061-T6 tube, 1.2 m sections, OD and wall linear from 100 x 3.0 mm (base) through 90 x 3.25, 80 x 3.5, 70 x 3.75 to 60 x 4.0 mm (tip), radial nesting gaps 2.0 to 1.25 mm, 4.0 m stroke above the stub top; 16.7 kg including +25 % for collars, locks and pads (`tube_stack`). The owner's 60 x 2.5 mm tip tube gives a lower-bound gust slope of 33.65 mrad, above the 25 mrad limit of FM-MST-013; the tip wall is raised to 4.0 mm (OD unchanged), the smallest 0.5 mm step that meets it (`owner_geometry_check`). The walls thicken toward the tip, an artefact of the tip-tube lower-bound method. | ASSUMED geometry |
| Sensor height raised | 6.262 m (`geometry.sensor_height_m` = 1.762 + 0.50 + 4.0) | CALCULATED |
| Stowed | 1.2 m long, tilted down along the cage roof (front mast points aft, rear mast forward); adds up to 220 mm (allowance) to the 2.262 m roof, 2.482 m against the 2.280 m 20 ft container door (-202 mm), so the kit is removed and crated for container transport (doc 09 FM-ICD-038) | DESIGN INTENT |
| Tilt base | electric tilt, stowed horizontal / raised vertical, mechanical lock in both, stowed-and-locked switch | DESIGN INTENT |
| Drive | 24 V, about 150 W transient (`assumptions.drive_w`); raise and stow each ≤ 10 s (`timeline.raise_time_s`, a REQUIREMENT on the drive); lifting the sections and gimbal (365.8 J) in 10 s needs 36.6 W mechanical, 91.4 W electrical at an assumed 40 % drive efficiency, inside the 150 W (`energy`) | drive ASSUMED; time is a requirement |
| Cabling | helical cable inside the sections; service loop through the tilt base; continuous pan through a slip ring inside the gimbal | ASSUMED (Fischer26E-LE) |
| Gimbal | Fischer26E-LE: 1.5 kg, 25 W, 60 deg/s slew; EO 1920 px, 3 um pitch, 135 mm max focal length; LWIR 640 px, 12 um pitch, 35 mm | ASSUMED, all |

| ID | Requirement |
|---|---|
| FM-MST-010 | The mast tilt base shall mount with 4 x M10 on the top plate of a 500 mm stub post flange-bolted to the capsule roof at either position (doc 09 FM-ICD-037); the stub shall pass through a framed opening in the cage roof panel with a clear gap below 85 mm and shall not touch the cage. The kit shall come off at the 4 x M10 joint for container transport (FM-ICD-038). |
| FM-MST-011 | Raise and stow shall each take not more than 10 s and shall be possible by a manual crank with the 24 V drive dead. |
| FM-MST-012 | Gimbal stabilisation requirement on the Fischer26E-LE: residual line-of-sight jitter not more than 0.10 mrad for base angular motion up to 25 mrad at frequencies up to 2 Hz, i.e. a rejection of 250:1 (48 dB) (`mast.json` `stabilisation`). The computed gust slope of 23.4 mrad needs 234:1 (47.4 dB), inside the requirement. Unverified: the Fischer26E-LE performance is ASSUMED until owner data and T-MST-02. |
| FM-MST-013 | The lower-bound sensor slope at the 22.5 m/s design gust (whole stroke taken as the tip tube, rigid flange) shall not exceed 25 mrad (`assumptions.tip_slope_max_mrad`). CALCULATED 23.4 mrad with the 60 x 4.0 mm tip tube and the 500 mm stub (`stiffness.pointing_error_low_mrad`); verified by T-MST-02. |

## 3 Operating rules

| ID | Requirement |
|---|---|
| FM-MST-020 | The mast shall be raised only with the vehicle stationary (speed below 0.1 km/h for 2 s, brakes applied) and only in LOADING or HALT (section 5). |
| FM-MST-021 | The stowed-and-locked switch shall be in the traction enable chain: no torque while the mast is not stowed and locked. |
| FM-MST-022 | Any motion command shall first auto-stow the mast; torque is released when the lock switch closes. |
| FM-MST-023 | The mast shall auto-stow on fibre link loss above 2 s, on SAFE_STOP and FAULT (24 V aux), and when the head anemometer reads above 15 m/s mean (10 s) or 22.5 m/s gust. Entry to ABORT_TO_COVER while stationary does not stow it (FM-MST-031); any motion command does (FM-MST-022). |
| FM-MST-024 | The operator shall confirm overhead clearance on the gimbal looking up before each raise; no raise under overhead lines or tree canopy. |
| FM-MST-025 | The mast shall be stowed in a thunderstorm (operator rule; no lightning detection is fitted). |

**Beacon trade-off.** A mast with a ball on top at 6.3 m is visible from further than the vehicle, against the sky. The mast is never raised in the open. The useful position is close behind a hedgerow, embankment or tree line where the mast top sits at or just above the crest and has a background. Each raise trades visual signature for warning time; the operator makes that call per halt.

**Halt-time cost.** Raising starts after the stop and stowing must finish before motion: no view for the first 10 s of the 90 s loading target, and up to 10 s added to the halt unless the stow is commanded while the door is being closed.

## 4 Calculated performance (`model/mast.json`)

### 4.1 Wind, strength, overturning

| Quantity | Value | Meaning |
|---|---|---|
| Design gust | 22.5 m/s (15 m/s limit x 1.5), q 310 Pa | `wind.gust_ms`, `q_pa` |
| Drag, tube / gimbal / stub | 119.07 N / 11.16 N / 18.6 N | Cd 1.2, mean diameter 80 mm; the 500 mm stub of 100 mm taken fully exposed (cage slats ignored, conservative) |
| Moment at the mast base (stub top) | 282.8 N m | `wind.M_mast_base_nm`; 13.14 MPa in the 100 x 3 base tube |
| Moment and shear at the capsule roof (stub base) | 352.6 N m, 148.8 N | `wind.M_base_nm`, `V_base_n`; design load for the stub flange and roof plate (no bolt calculation yet) |
| Stub base stress, utilisation | 16.38 MPa, 0.068 of 240 MPa yield | `sigma_base_mpa`, `base_utilisation`; strength is not the issue |
| Overturning safety factor | 13.7 (50.3 kN m restoring at 4638 kg vs 3.66 kN m, incl. 2204 N on the vehicle side) | `stability.*`; level ground; the vehicle body, not the mast, takes most of the moment. Tipping edge: the track outer edge, lever 1.64/2 + 0.57/2 = 1.105 m (`stability.tipping_lever_m`). Static vehicle stability on slopes with the mast deployed: doc 03 section 3d |

### 4.2 Stiffness and sway

| Quantity | Value |
|---|---|
| Bending stiffness EI | 19 131 N m2 (lower bound: 60 x 4.0 tip tube over the whole stroke), 42 547 N m2 (mean: 80 x 3.5 middle section), stub 74 261 N m2 (`stiffness.EI_*`) |
| Tip deflection of the mast at design gust | 28.0 mm (mean section) to 62.2 mm (lower bound); 71.3 mm at the sensor including the stub (lower bound) |
| Stub-top rotation | 2.12 mrad (`stub_top_rotation_mrad`; the longer stub adds rotation) |
| Sensor slope (exact $PL^2/2EI + wL^3/6EI$ plus stub rotation) | 11.7 mrad (mean) to 23.4 mrad (lower bound), against the 25 mrad limit of FM-MST-013 (`pointing_error_*_mrad`); 1.6 mrad (6.4 %) of margin |
| First natural frequency (Rayleigh, stub plus mast, $m_{eff}$ 5.44 kg) | 1.94 Hz (lower bound) to 2.73 Hz (mean) |
| Hull bounce | 1.623 Hz (48.26 N/mm wheel rate, coil-over suspension, doc 03 section 3): below the calculated mast band (1.94 to 2.73 Hz); flange compliance lowers the real mast frequency toward it; coupling is excluded only because the mast is never up on the move (FM-MST-021, -022) |

Consequence: the mast sways at about 2 to 3 Hz in gusts. Translation (up to 71 mm) does not matter at hundreds of metres; angular sway does. The sway at the sensor (up to 23.4 mrad) is about the 21.3 mrad half-width of the narrow EO field, so the gimbal must reject it: FM-MST-012 sets 0.10 mrad residual, 250:1 (48 dB) at up to 2 Hz. The mast's own first mode (1.94 to 2.73 Hz) lies around the 2 Hz edge of that band. The 23.4 mrad is a static deflection under the gust pressure; dynamic amplification near the mode is not calculated. Even if met, 0.10 mrad is 4.5 EO pixels (22.2 urad each), so narrow-field EO in gusts is somewhat blurred; IR (343 urad per pixel) is adequate. Whether the Fischer26E-LE achieves 48 dB is unknown. The stub flange on the capsule roof is assumed rigid; it is not, so the real frequency is lower than 1.94 to 2.73 Hz and the real slope larger than 23.4 mrad, with only 1.6 mrad to the 25 mrad limit.

### 4.3 Line of sight over obstacles

Lowest visible target height behind an obstacle, roof sensor (2.262 m) vs mast (6.262 m):

| Obstacle | Range | Roof | Mast |
|---|---|---|---|
| 3 m embankment / shrub line at 20 m | 150 m | 7.8 m | 0 (ground) |
| 3 m embankment / shrub line at 20 m | 300 m | 13.3 m | 0 (ground) |
| 6 m hedgerow at 40 m | 150 m | 16.3 m | 5.3 m |
| 6 m hedgerow at 40 m | 300 m | 30.3 m | 4.3 m |
| 12 m forest belt at 50 m | 150 m | 31.5 m | 23.5 m |
| 12 m forest belt at 50 m | 300 m | 60.7 m | 40.7 m |

The mast clears embankments and shrub lines completely and sees over a 6 m hedgerow down to about 4 to 5 m. **It does not see over forest belts**: behind a 12 m belt a drone below 24 to 41 m is invisible. The horizon to a 50 m target is never the limit: optical (EO/IR, k = 7/6) 33.1 km from the roof and 36.9 km from the mast; radio (k = 4/3) 35.3 and 39.5 km.

### 4.4 Sensor ranges (Johnson criteria, ASSUMED optics)

Target 0.30 m critical dimension (7 to 10 in FPV), 2 pixels for detection, 6 for recognition.

| Channel | IFOV | FOV | Detect | Recognise |
|---|---|---|---|---|
| EO, narrow | 22.2 urad | 2.44 deg | 6750 m | 2250 m |
| LWIR | 342.9 urad | 12.6 deg | 438 m | 146 m |

These are theoretical, pixel-limited ranges. **The EO 6.75 km figure is not a real-world claim**: atmosphere, contrast, stabilisation and target motion limit it far below that. The 2.44 deg narrow EO field cannot search; it is pointed by the cue. The radar bearing (doc 13) is assumed good to +/-5 deg: the 12.6 deg IR field covers that cue (`ir_fov_covers_radar_cue` true), the narrow EO field does not (false). Sequence: radar bearing, gimbal slews, IR acquires, EO zooms onto the IR track.

### 4.5 Cue-to-confirm timeline (FPV at 30 m/s)

| Cue range | Time to arrival | Left after worst slew (180 deg, 3 s) | After typical slew (90 deg, 1.5 s) |
|---|---|---|---|
| 300 m | 10 s | 7.0 s | 8.5 s |
| 150 m | 5 s | 2.0 s | 3.5 s |

What this buys: at 300 m an IR detection inside the cue within about 3 s, so the operator can tell a bird or friendly drone from an FPV before the loaders are sent to cover or smoke is fired; this attacks the false-alarm problem of FM-HAZ-16. At 150 m there is no time to confirm; doc 13 acts on the radar alone. The mast adds nothing if the radar does not detect, and IR recognition (146 m) comes about 5 s before impact.

## 5 Integration with docs 13 and 05

| ID | Requirement |
|---|---|
| FM-MST-030 | MAST_UP shall be a flag of the doc 05 state machine, settable only in LOADING and in HALT, a stationary sub-state of TELEOP and OUTBOUND_RECORD (velocity zero, brakes applied, operator-selected; exit on any motion command after stow). |
| FM-MST-031 | ABORT_TO_COVER entered while the vehicle is stationary shall keep the mast up, so the gimbal view of the threat is kept at the moment of threat; the mast shall stow on any motion command (FM-MST-022), including the cover drive and speed re-draw of doc 13 FM-TWS-032, -035, and torque shall wait for lock. |
| FM-MST-032 | On a radar or acoustic detection below the confirmation threshold the AC shall cue the gimbal to the bearing; a gimbal IR track inside the cue raises the fused confidence (FM-TWS-011), a clear cue does not lower it. |
| FM-MST-033 | Gimbal tracks, cues, raise, stow and wind stows shall be logged as events (FM-SW-013) with video. |

## 6 Interfaces

| Interface | Definition (ASSUMED until Fischer26E-LE data) |
|---|---|
| Video | Ethernet, M12 X-coded, to the AC camera segment; H.265 as a fourth stream on demand |
| Gimbal control | CAN B, M12 A-coded |
| Power | 24 V gimbal branch 25 W; 24 V mast drive branch 150 W transient via a CAN B I/O node |
| Interlock | stowed-and-locked switch, 2-channel, into the traction enable chain |
| Mechanical | tilt base on 4 x M10 on the stub-top plate; 500 mm stub post flange-bolted to the capsule roof through a framed cage-roof opening (doc 09 FM-ICD-037) |

## 7 Mass and power

| Item | Value |
|---|---|
| Kit, each | 27.1 kg fitted: kit 24.8 kg (`params.m_mast_kit`), which covers the build-up of tube stack 16.7 (13.37 kg bare x 1.25), tilt base and actuator 5.0, gimbal 1.5 (ASSUMED) and cabling 1.5 = 24.71 kg; plus stub post and flange 2.3 kg (`params.m_mast_stub_kg`; V5 CAD stub: tube 1.23 kg + 10 / 6 mm plates 1.09 kg; `tube_stack.stub_covers` true) |
| Gross mass | 4638 kg with one kit fitted |
| Hotel | 25 W gimbal line of the 825 W `aux_load_w` (600 base + 150 threat warning + 25 gimbal + 50 reserve); the gimbal is second in the load-shed order, after the cooling kit (`power_budget_w.load_shed_priority`) |
| Raise plus stow energy | 0.83 Wh per cycle (150 W x 2 x 10 s) |

## 8 Safety

Hazards FM-HAZ-21 to -24 (doc 12): strike on overhead lines and branches, crush at the tilt base, falling mast, lightning. The e-stop halts mast motion; the mast holds on its locks.

## 9 Test hooks

T-MST-01 to -04 in doc 10 section 4.14: raise and stow time and interlock, wind and sway on the 500 mm stub, line of sight and detection range against the reference drone, auto-stow on motion and abort. Hooks: mast state on CAN B, a raise inhibit test mode, anemometer and gimbal rate logs.

## 10 Open items and limitations

1. No Fischer26E-LE data: mass, power, slew rate, stabilisation, sensor formats and interface are ASSUMED; every range and timeline above changes when they arrive. The stabilisation requirement FM-MST-012 (0.10 mrad residual, 250:1, 48 dB at up to 2 Hz) is stated but unverified; if the Fischer26E-LE does not meet it, narrow-field EO in gusts is unusable and the wind limit must be lowered.
2. No mast part selected; the tube sizes and drive power are assumptions, and the 10 s raise/stow is a requirement a selected drive must meet. A commercial mast with the 60 x 4.0 mm tip and a thinner base wall would be lighter and has to be re-checked against FM-MST-013.
3. Sway is measured nowhere; the stub flange is taken as rigid, so its compliance and the flange bolt loads are not in `mast.py`; the real first mode is below 1.94 to 2.73 Hz (and may fall towards the 1.623 Hz hull bounce, which only the interlock covers) and the real gust slope is above 23.4 mrad, with only 1.6 mrad (6.4 %) to the 25 mrad limit: thinner than before, because the 500 mm stub adds 0.5 mrad of slope. The stub flange must fit between two of the seven roof stiffeners (312.5 mm pitch) and their fillet welds (doc 09 FM-ICD-037).
4. The raised mast increases visual signature; the beacon trade-off is an operator decision, not a design control.
5. The CAD carries the stub post and the stowed and raised mast envelopes only (V5 CAD: `cad/README.md`); there is no detailed CAD of the tilt base, flange, bolts or framed cage-roof opening. The rear mount is a provision. The stowed mast does not fit the 20 ft container door (-202 mm with the 220 mm allowance), so the kit travels crated.
6. The framed opening in the cage roof panel and its clear gap below 85 mm are design OPEN; the stub is a 500 mm unarmoured post that a fragment can bend.
7. Keeping the mast up through ABORT_TO_COVER at a halt keeps the view, but the raised mast stays visible during the threat and any cover drive waits up to 10 s for the stow.
8. Detection ranges are pixel-limited theory; no measured range, no false-alarm data.
9. No cost estimate, no EMC test.
