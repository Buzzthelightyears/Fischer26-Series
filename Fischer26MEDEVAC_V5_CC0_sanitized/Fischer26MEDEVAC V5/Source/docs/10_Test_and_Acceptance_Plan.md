Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Test and Acceptance Plan

| Field | Value |
|---|---|
| Document | FM-DOC-10 |
| Revision | V5 final (re-baseline, gross 4638 kg): acceptance values re-rendered from the re-sized model; suspension tests for coil-over design B; new tests for static stability (T-STAB-01), road wheel (T-RW-01), track band mass (T-TRK-01), module mounts (T-MM-01), rear tow frame (T-TOW-02) and the gate with the bay standoff hood (T-GATE-02); elastomer suspension test recorded as not applicable |
| Date | 2026-11-05 |
| Verifies | FM-DOC-01 System Requirements Specification, V5; the V5 blast screening of doc 17 (`model/blast_sdof.json`) |
| Status | Plan only. No test in this document has been run. |

V5 additions: front-module static load (T-FM-01), winch pull at 0 and ±25 deg, cradle also at ±30 deg (T-FM-02), front tow-eye proof load (T-TOW-01), rear tow-frame proof load (T-TOW-02), module-mount proof load (T-MM-01), road-wheel load test (T-RW-01), track band supplier mass (T-TRK-01), stability tilt test (T-STAB-01), gate and hood hinge test (T-GATE-02), coil-over suspension tests (T-SPR-01 to -05), fibre pay-out (T-LINK-05), blast arena panel tests that validate doc 17 (T-BLAST-02), exhaust ingestion with a tail wind (T-LS-05). Every acceptance value below is rendered from the model JSON files; the key is given with each.

## 1 Scope and principles

This plan defines the tests that convert DESIGN INTENT claims in document 01 into verified results. Until a test record listed in section 6 is signed, the corresponding claim remains DESIGN INTENT. Tests use the methods of AEP-55 Volumes 1 and 2 where a method exists; where no standard method exists (supine occupant in blast, panel blast screening), this plan says so and defines a substitute whose limits are stated.

Requirement references are FM-SYS-nnn from document 01. Test IDs are of the form T-XXX-nn.

## 2 Test sequence and gating

| Gate | Condition to pass gate | Tests released |
|---|---|---|
| G0 | Plate material certificates received; weld procedure qualified (doc 11), including the stiffener fillet welds (T-STF-01) | T-BAL-01 to -03 (coupons) |
| G1 | Coupon tests pass per section 4.1; stiffener weld tests T-STF-01 pass | T-CAP-01 (full capsule fragment); T-STF-02 on the first capsule; T-BLAST-02 (panel blast arena) |
| G2 | T-CAP-01 passes, T-BLAST-02 reported and doc 17 updated with its result, capsule dimensional report accepted | T-BLAST-01 (mine, capsule on vehicle) |
| G3 | Structural defects D1 to D3 (section 7) closed and their fixes released (safety hold); chassis and HV safety tests T-SAF-01/02/03/05 pass; suspension tests T-SPR-02, -03, -04 and T-RW-01 pass and T-SPR-01 (a), (b) pass with the fatigue runs (c), (d) started; T-MM-01, T-FM-01, T-FM-02, T-TOW-01 and T-TOW-02 pass; T-TRK-01 recorded; mass-properties weigh T-MASS-01, stability tilt T-STAB-01 and clearance checks T-GATE-01, T-GATE-02 recorded | All mobility, endurance, link and environmental tests |
| G4 | Mobility and endurance pass | T-CAGE-01 (live RPG) on an endurance-run vehicle or dedicated hull |
| G5 | All above plus human factors, life support (incl. T-LS-05), threat warning (T-TWS-01 to -04) and, with the kit fitted, overwatch mast (T-MST-01 to -04) | Acceptance review |

Coupons before capsule; panels before capsule blast; safety and structure before any powered trial; the live cage test last because it consumes a cage and may damage a hull.

**Safety hold (structural defects D1 to D3, section 7):** the vehicle shall not be built, towed or road-tested until D1 to D3 are closed. T-FM-01 and T-TOW-01 are run on the production hull front end plate, and only after D1 (end plates under the knee-box ends) and D3 (front rail-to-hull bolt pattern) are fixed; a rigid fixture representing the end plate is not accepted for either test, because the end plate and the rail-to-hull joint are the parts in question. T-MM-01 is run only after D1 and D2 are fixed.

## 3 Instrumentation (common)

| Item | Specification | Used in |
|---|---|---|
| Velocity screens or Doppler radar | ±1 % at 400 to 1000 m/s | T-BAL |
| Witness plate | 0.5 mm Al 2024-T3 per AEP-55 Vol 1, 150 mm behind armour | T-BAL, T-CAP, T-BLAST-02 |
| Pressure transducers, cell | 0 to 2 bar, ≥ 50 kHz | T-BLAST-01 |
| Blast pressure gauges, arena | side-on (pencil) gauges 0 to 10 MPa and flush reflected-pressure gauges 0 to 100 MPa (the model predicts up to 73 MPa reflected for 3 kg at 0.50 m), ≥ 1 MHz sampling, rise time ≤ 2 us | T-BLAST-02 |
| Deflection-time, arena | high-speed stereo digital image correlation from behind the panel (≥ 50 000 fps) or laser displacement sensors on a blast-isolated stand, ±0.5 mm | T-BLAST-02 |
| Accelerometers | ±500 g on hull, ±200 g on litter frame, ≥ 10 kHz | T-BLAST-01, T-MOB |
| ATD-equivalent | Hybrid III 50th male, supine on litter with isolators, pelvis and lumbar load cells, head accelerometers; see section 4.3 caveat | T-BLAST-01 |
| High-speed video | ≥ 10 000 fps, two views | T-BAL, T-BLAST, T-CAGE |
| GNSS/INS reference | Post-processed, < 0.1 m | T-MOB, T-LINK |
| Power analyser | DC bus V, I, energy; 0 to 400 V, 0 to 200 A | T-MOB, T-END |
| Gas analysers | CO₂ 0 to 5 %, CO 0 to 500 ppm, O₂ 0 to 25 %, 1 Hz logging; one sampling probe at the ventilation intake mouth | T-LS |
| Anemometer, vehicle-height | 0 to 30 m/s, direction, 1 Hz, on a mast 10 m from the vehicle at 1.75 m height | T-LS-05 |
| Climate chamber | -40 °C to +60 °C, vehicle-size, with a roof radiant panel giving up to 800 W/m2 on the cage roof | T-ENV |
| Insulation tester | 500 V DC and 1000 V DC, megohm range | T-SAF |
| Differential pressure gauge and leak rate flow meter | 0 to 100 mbar, 0 to 50 L/min | T-LS, doc 11 |
| Suspension test equipment | servo-hydraulic spring fatigue rig (25 kN, 150 mm stroke, 5 Hz); damper dynamometer (to 1 m/s, 150 mm stroke, force ±1 %); arm and pivot static fixture with a 25 kN actuator; wheel jack with load cell and laser height gauge for the wheel-path check | T-SPR |
| Hydraulic actuators and load cells | 0 to 100 kN, ±1 %, with swivel heads and angle templates for 0, ±10, ±25 and ±30 deg | T-FM, T-TOW |
| Fibre tension and loss | in-line fibre tension sensor 0 to 10 N, ±0.02 N, ≥ 1 kHz; capstan puller to 5 m/s; OTDR at 1550 nm | T-LINK-05 |
| Reference drone | quadcopter FPV class, 7 in, about 1 kg, RCS unmeasured, with GNSS/INS logger | T-TWS |
| Spectrum monitor | 24 GHz band and the vehicle control band | T-TWS, T-LINK-02 |
| Strain gauges and displacement transducers | rosettes, LVDT at plate field centres and member mid-spans, 1 kHz | T-STF-02, T-FM, T-TOW, T-BLAST-02 (stiffeners) |
| Anemometer (reference) and mast-tip IMU | 0 to 30 m/s, 10 Hz; tri-axis accelerometer and gyro at the gimbal mount, 100 Hz | T-MST-02 |
| Total station or laser rangefinder | obstacle heights and ranges | T-MST-03 |

## 4 Test matrix

### 4.1 Ballistic coupons (AEP-55 Vol 1 method)

Coupons: 500 x 500 mm, same heat as production plates, each set includes at least two coupons with a production butt weld across the centre, at least two 6 mm wall coupons with a production side-wall stiffener fillet weld (S355 web 6 mm to Armox, E307, doc 11) across the centre, at least two 8 mm roof coupons with a roof-stiffener fillet weld (S355 web 4 mm to Armox, E307) and two 6 mm coupons with a front end-wall stiffener fillet weld (web 4 mm), all shot on the weld toe and in the HAZ. The rear battery bay rear and top plates (6 mm Armox 600T) are covered by the wall coupons. Backing: 10 mm UHMWPE liner bonded as in production. Obliquity 0° (NATO) and 30°.

| Test | Threat | Plate | Acceptance | Req |
|---|---|---|---|---|
| T-BAL-01 | 7.62x51 ball (KE L1), velocity per AEP-55 Vol 1 | 6 mm wall coupon + liner | No perforation, no witness-plate perforation, 3 shots per coupon, 2 coupons plain + 2 welded | FM-SYS-020 |
| T-BAL-02 | 7.62x39 API (KE L2), velocity per AEP-55 Vol 1 | 6 mm wall coupon + liner | As above. Weld coupons shot on weld and in HAZ. A single perforation fails the set. | FM-SYS-020 |
| T-BAL-03 | 20 mm FSP, V50 determination (fragment class for artillery levels) | 6 mm wall and 8 mm roof coupons, plain and welded | V50 reported with 95 % confidence; no acceptance value yet (OPEN); result feeds doc 02 | FM-SYS-021, -022 |
| T-BAL-04 | 7.62x51 AP(WC) (KE L3), information only | 6 mm | Not an acceptance test. Expected perforation. | — |

Pass/fail: any perforation of armour or witness plate in T-BAL-01/02 is a fail of the coupon set; welded coupons that fail while plain coupons pass trigger a weld procedure review (doc 11) before retest.

### 4.1a Capsule stiffener welds and stiffeners

The capsule carries 116.5 kg of S355 stiffeners welded outside the armour (doc 02; doc 11 steps 3.4a and 3.4b): right side wall a T at mid-height, web 130 x 6 + flange 70 x 8; left side wall angle (L) sections of the same web and flange at the hatch sill and head plus two 0.65 m angle verticals, with 8 tripping brackets; **seven** transverse roof T at 312.5 mm pitch, web 60 x 4 + flange 40 x 4; one horizontal front end-wall T at mid-height, web 60 x 4 + flange 30 x 4.

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-STF-01 | Weld procedure test for each stiffener joint (6 mm web to 6 mm Armox; 4 mm web to 8 mm Armox; 4 mm web to 6 mm Armox; web-to-flange S355 double fillet): macro sections, HAZ hardness traverse, fillet-weld break test, per the WPS of doc 11 | ISO 5817 level B; no crack in the Armox HAZ; HAZ hardness within the FM-MFG-024 range (figure OPEN until the data sheet is on file); fillet break shows full root fusion | FM-SYS-020, doc 02 FM-STR-008, -010 |
| T-STF-02 | Static load check on the first capsule, before liner bonding: one roof stiffener loaded through a whiffletree to 28.1 kN (static, DLF 1 design load 100 kPa x 0.3125 m x 0.90 m), the front end-wall stiffener to 22.5 kN (50 kPa x 0.5 m x 0.9 m), one right side-wall stiffener to 62.5 kN over 2.5 m (50 kPa x 0.5 m), and the left-wall hatch sill angle with its brackets to 51.6 kN over 2.5 m (50 kPa x 0.4125 m tributary), with the rotation of its outer flange measured at mid-span and next to a bracket; strain at the stiffener ends and mid-span, plate-field centre deflection | No permanent set after unloading (residual deflection below 0.2 mm); measured end strains reported against the fixed-end prediction (roof stiffener 138 MPa at the outer flange, front 139 MPa, side wall 134 MPa; half the DLF 2 values of `capsule.roof_stiffener`, `front_end_wall_stiffener`, `side_wall_stiffener`); an end strain below about two thirds of the prediction means the ends act closer to pinned, and both the stiffener check of doc 15 section 8 and the stiffener SDOF of doc 17 (fixed-fixed beam) are to be redone before T-BLAST-02 results are used; hatch-angle flange rotation reported | doc 02 FM-STR-010, doc 15 section 8 |

**Pre-test predictions.** `model/plate_fe.json` gives, for every capsule plate field at its design pressure, the linear-elastic centre deflection, edge and centre stresses, mesh convergence and, for fields above w/t 0.5, an approximate large-deflection estimate. They are static linear-elastic predictions with ideally clamped edges: they predict nothing about a blast response. The blast predictions are in `model/blast_sdof.json` (T-BLAST-02).

### 4.2 Full-capsule fragment test

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-CAP-01 | Complete welded capsule with liner, rear door and hatch fitted, latches closed. Fragment simulation by 20 mm FSP at the velocity corresponding to the T-BAL-03 V50 minus 10 %, 12 impacts: 4 roof, 4 side, 2 end, 1 door, 1 hatch, including 3 on or within 20 mm of welds and 2 at door seals. | No perforation into cell, witness plates inside at 150 mm clean, doors and hatch open by hand after test, liner not delaminated beyond 100 mm radius at any impact | FM-SYS-020, -021, -026, -035, -093 |

### 4.3 Mine blast test (AEP-55 Vol 2 method, adapted)

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-BLAST-01 | 6 kg TNT equivalent under one track (Level 2a geometry per AEP-55 Vol 2) with vehicle at gross mass, chassis module, battery and floor pan fitted, capsule fitted with two litters, one ATD on the lower litter, one 95 kg ballast on the upper. Charge in sand bed per the standard. | Capsule cell not ruptured; no floor deformation into the litter envelope (the lower litter underside is 90 mm above the cell floor, `litters.lower_underside_mm`: post-test permanent floor set shall not reach it, and the clear height above each litter bed shall stay at or above the 350 mm rule, 390 / 400 mm as built); ATD lumbar and pelvic loads below the Vol 2 seated criteria used as a proxy (see caveat); no battery thermal event within 2 h post-test; doors open by hand; internal cell overpressure not above 10 kPa peak | FM-SYS-023, -035, -094, -041 |

Caveat (stated plainly): AEP-55 Vol 2 criteria and the Hybrid III instrumentation are defined for a seated occupant. There is no standard protocol or injury criterion for a supine casualty on a litter; the result is reported as "measured against seated criteria, supine validity OPEN". **There is no mine-blast analysis anywhere in the package** (the SDOF screening of doc 17 covers free-air bursts on the plate fields and stiffeners only), so T-BLAST-01 has no model prediction to compare with. Levels 2b, 3a and 3b are not tested and not claimed.

### 4.3a Blast arena panel tests: validation of doc 17 (V5)

Doc 17 and `model/blast_sdof.json` publish, per capsule face, the largest free-air charge (kg TNT equivalent) that keeps each plate field and stiffener within (a) moderate damage and (b) the heavy-damage / no-breach threshold, for every burst distance from the cage standoff out to 3 m, with the incident pressure multiplied by 1.30. That is a screening model. T-BLAST-02 is the test that decides whether the published protection limit stands.

**Articles.** Flat test articles that reproduce one SDOF element each, in production plate (same heat as the capsule), with production welds and the 10 mm UHMWPE liner bonded behind, welded to a rigid reaction frame that represents the stiffener lines (clamped edges), with an open rear for the deflection measurement and a witness plate 150 mm behind:

| Article | Element (`blast_sdof.json` `elements`) | Size, plate |
|---|---|---|
| P1 | side wall, LEFT, middle field between hatch-sill and hatch-head stiffeners | 2.50 x 0.65 m, 6 mm |
| P2 | side wall, RIGHT, field between mid-height stiffener and edge | 2.50 x 0.50 m, 6 mm |
| P3 | roof field between transverse stiffeners | 0.90 x 0.3125 m, 8 mm |
| P4 | front end wall field | 0.90 x 0.50 m, 6 mm |
| P5 | rear door, latched edges (production leaf, hinge and four latches in a rigid frame) | 0.90 x 0.65 m, 6 mm |
| S1 | roof stiffener T 60x4 + 40x4 with 320 mm of 8 mm plate (40 t), 0.90 m span, ends welded to the frame | |
| S2 | side-wall stiffener T 130x6 + 70x8 with 240 mm of 6 mm plate, 2.50 m span | |
| S3 | front end-wall stiffener T 60x4 + 30x4 with 240 mm of 6 mm plate, 0.90 m span | |

**Shots.** Bare spherical charges (TNT, or a plastic explosive with its TNT equivalence for peak pressure stated by the supplier), centred on the article normal, at the distances below. One shot per article (destructive); two articles per line where the article budget allows. Charges in kg TNT equivalent from `blast_sdof.json` (`damage_thresholds`, `case_table`):

| Line | Article | Charge and distance | Model prediction |
|---|---|---|---|
| B1 | P1 | 0.21 kg at 0.60 m | at the no-breach threshold (theta 12.0 deg) |
| B2 | P1 | 0.5 kg at 0.70 m (worst distance of the 0.5 kg side case) | beyond no-breach (limit ratio 1.46) |
| B3 | P2 | 0.35 kg at 0.60 m | at the no-breach threshold |
| B4 | P3 | 1.5 kg at 0.50 m (reference roof threat) | beyond moderate, within no-breach (ratio 0.72) |
| B5 | P3 | 1.71 kg at 0.50 m | at the no-breach threshold |
| B6 | P4 | 0.42 kg at 0.65 m | at the no-breach threshold |
| B7 | P5 | 0.25 kg at 0.55 m | at the no-breach threshold |
| B8 | S1 | 0.15 kg at 0.50 m | at the stiffener no-breach threshold (mu 12) |
| B9 | S1 | 1.5 kg at 0.50 m (reference roof threat) | beyond no-breach (ratio 6.35) |
| B10 | S2 | 0.36 kg at 0.65 m | at the stiffener no-breach threshold |
| B11 | S3 | 0.049 kg at 0.40 m | at the stiffener no-breach threshold |
| B12 | P1 or P2 spare | 0.09 kg at 0.60 m | at the moderate-damage threshold (theta 6.0 deg) |

The pre-test prediction for each line (peak deflection, mu, theta, time of peak) shall be run with `blast_sdof.py` at the measured charge mass and distance before the shot and filed with the shot record.

**Measurements.** Side-on incident pressure and positive-phase impulse at the article distance (two pencil gauges on an arc at the same distance, outside the article's shadow); reflected pressure and impulse on a rigid reflecting plate flush with the article face beside it; article centre (or stiffener mid-span) deflection-time from behind; permanent set by profile scan; magnetic-particle and dye-penetrant inspection of the whole plate and every weld; liner and witness plate inspection; stiffener end strain.

**Acceptance.**

1. Load model: for every shot the measured peak incident overpressure shall not exceed 1.30 x the Kinney-Graham value at the same scaled distance (the factor that every case of doc 17 already carries). The measured reflected impulse shall not exceed the model's triangular-pulse impulse by more than 30 %; the model's ideal-gas reflection is known to be non-conservative at high overpressure (doc 15 section 30; doc 17 section 4), so this is a real possibility. A shot outside either bound means the load model is not validated at that scaled distance.
2. Response model: the measured peak deflection shall not exceed the SDOF prediction at the measured charge and distance. Where it does, the measured/predicted ratio is reported and applied to that element's published charges.
3. No-breach threshold (B1, B3, B5, B6, B7, B8, B10, B11): plates theta ≤ 12 deg; stiffeners mu ≤ 12 and theta ≤ 10 deg; **no through-thickness crack in the Armox or any weld, no tear at a latch or hinge, no liner perforation, witness plate clean**. A crack or tear at or below a predicted no-breach charge withdraws that face's statement in doc 17 and doc 14 and lowers the published limit to the largest charge tested without one.
4. Reference threats (B2, B4, B9): results reported plainly as breach / no breach, with permanent set; no acceptance value: the model already says the side plate (B2) and the roof stiffener (B9) are beyond the no-breach threshold. A breach at B4 (1.5 kg on the roof field, predicted within no-breach) withdraws the roof-plate statement.
5. Moderate damage (B12): permanent set and theta reported against the 6 deg limit.

What T-BLAST-02 does not cover, stated plainly: fragments and the combined blast-fragment loading of a real FPV warhead (bare charges only); the effect of the cage and net in front of the panel (a second series with a production cage section at the standoff is proposed, OPEN); oblique incidence; the assembled capsule (edge conditions are those of a rigid frame, not of the welded cell); mine loading; and the casualties: the panel test says nothing about injury from the panel's deflection into the cell, spall behind the liner or the cell overpressure.

### 4.4 Slat cage live test

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-CAGE-01 | PG-7V class warheads (static firing or launched at ≤ 50 m) against the cage on a hull-representative section with 6 mm plate and liner behind, at the side standoff 600 mm and at the end standoff 400 mm, 60 mm pitch. 3 shots at 0°, 3 at 30° obliquity per standoff, aim points distributed across the bar pitch (on-bar, mid-gap, bar edge). | Reported: fraction of warheads defeated (fuze crushed, no jet) vs. functioning. No perforation of the 6 mm plate for defeated shots. For shots that function, report jet penetration depth; no acceptance claim beyond "defeat fraction". Cage replacement time after damage recorded for T-MNT-02. | FM-SYS-025 |

Slat cages do not defeat all shaped-charge hits; results are reported as a defeat fraction, not a level.

### 4.5 Mobility

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-MOB-01 | Soft ground: wet loam cone index measured, 500 m run at gross mass, repeat 3 times; then firm field at 15 km/h with the genset running and the cooling kit on, and again with it off; with a 17.9 kW set fitted (variant), firm field at the operating limit (kit shed, 9.2 km/h) | No immobilisation; sinkage < 150 mm; recorded DC power compared with 23.70 kW (firm field) and 42.66 kW (mud) CALC, cone index recorded against each; firm-field genset balance reported against +1826 W CALC with the kit on and +2478 W with it off (28.5 kW set, `power_budget_w`), against the owner rule of at least +1500 W; with the 17.9 kW set at the operating limit, balance ≥ +1500 W (CALC +1591 W). A measured balance below +1500 W fails the rule: with the baseline set the kit is then shed on firm ground; with the variant set the speed cap is lowered | FM-SYS-011, -043, -143 |
| T-MOB-02 | 35 % grade, dry packed surface, start from rest, climb 30 m, hold on brake | Climb completed; DC bus current ≤ 143.8 A peak (CALC) and grade power reported against 39.52 kW DC (36.36 kW at the shafts); holding brake holds 5 min | FM-SYS-004 |
| T-MOB-03 | 400 mm vertical step, forward and reverse | Negotiated without manual aid | FM-SYS-005 |
| T-MOB-04 | 800 mm trench, perpendicular crossing | Crossed without bellying | FM-SYS-005 |
| T-MOB-05 | Speed: 1 km hard surface at 15 km/h; 100 m at 5 km/h creep | Speeds held ±5 %; cruise power logged vs 11.85 kW DC CALC | FM-SYS-002, -003 |
| T-MOB-07 | Skid-steer turning: at gross mass with 250 kg payload simulant, pivot turns of 360 deg left and right, then steady turns at 5 and 10 km/h at the smallest radius the vehicle holds, on dry hard surface, on firm field and on the mud course of 4.5a; DC bus and per-motor current, track speeds, yaw rate and turn radius logged; tracks and sprockets inspected after each surface | Pivot turn completed in both directions on hard surface and firm field without a current-limit trip, DC bus current ≤ 143.8 A peak; no track thrown, no sprocket climb; turning resistance and minimum steady radius per surface reported. The length-to-centres ratio is L/C 1.768 (2.90 m contact over 1.64 m track centres), inside the 1.2 to 1.8 band and near its top, so turning resistance is expected to be higher than at V4; L/C is a geometry rule, not a turning prediction | FM-SYS-004, -005, -012, doc 03 |
| T-MOB-06 | Litter vibration: 1 km over 25 mm washboard at 15 km/h with accelerometers on hull and litter | Isolator transmissibility at hull bounce 1.623 Hz (CALC) and above; litter vertical RMS reported | FM-SYS-041 |

### 4.5a Mud mobility (saturated-soil course)

Course: a ploughed chernozem or loam field track in spring or autumn thaw, saturated to the surface, with cone index measured at 0 to 150 mm and 150 to 300 mm depth at 50 m intervals before each run (ASAE S313 cone); at least 300 m with a 0 to 150 mm cone index below 200 kPa. All at gross mass with 250 kg payload simulant.

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-MOB-10 | Mud course, 1 km at 15 km/h command (or the sustained speed the motors allow), 3 runs, outbound in fresh soil and return in own ruts | No immobilisation on the sub-200 kPa section; sustained speed on the genset alone reported against 9.0 km/h (`mud_speed_genset_only_kmh`, baseline set, kit on); speed with battery assist reported against the 7.6 km/h motor-continuous limit; rolling coefficient derived from bus power and speed reported against 0.18; sinkage ≤ 250 mm; slip ratio per track reported; drawbar ≥ 2 x the measured rolling resistance (FM-CHS-011) | FM-SYS-002, -012, FM-CHS-010, -011, -017 |
| T-MOB-11 | Fording: 600 mm still water, 30 m crossing at creep, genset stopped before entry (FORD state), 3 crossings, then 10 min standing in 600 mm; IMD value logged | No water in any HV enclosure, battery bay or the cell; IMD isolation after the ford ≥ the pre-ford value minus 10 % and above the 194 kohm warning; pan drains clear; hull floor drains inspected | FM-SYS-061, FM-CHS-014 |
| T-MOB-12 | Winch self-recovery: vehicle driven into a prepared bog (cone index < 150 kPa, 400 mm slurry over firm base) until it bellies; recovery by own winch to the stake-kit anchor set 25 m ahead, single line, then double line through a snatch block on a second bogging; rope tension logged; one recovery rearward through the rear fairlead; rope angle at the front fairlead kept within the 25 deg procedure limit | Vehicle recovered without external pull (single line: CALC 19.6 kN against an assumed bog drag of 27.3 kN, sufficient no; double line 39.2 kN); peak rope tension reported; anchor holds without creep > 100 mm; aux SoC ≥ 30 % at the end | FM-SYS-013, FM-CHS-015, -016, FM-ICD-032 to -035 |
| T-MOB-13 | Mud-packing track run: 10 km in saturated soil at cruise, two 10 min halts, then 1 km hard surface; tracks, sprockets, guards and belly inspected, track tension checked before and after | No thrown track, no sprocket climb, no manual clearing; track tension change ≤ 30 % of pretension (6261 N); packed mud mass weighed | FM-SYS-014, FM-CHS-012, -013 |

### 4.5b Mass properties and clearances

Run on the first complete vehicle before G3 mobility trials, at the doc 11 step 3.15 build state, fuel tank full, 250 kg payload simulant on the two litters, on a level floor (±0.1 deg). Predicted values from `spec.json` `mass_distribution`, `performance` and `structural.json` `stability`.

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-MASS-01 | Static wheel-load and CG weigh: (a) four platform scales, gross mass and splits; (b) wheel-load pads under each road wheel: load per station; (c) inclinometer on the capsule roof and hull height at the front and rear stations; (d) overall length, height and width measured (as-built OAL, OAH and OAW) | Recorded: gross against 4638 kg CALC; per side 2319 kg; CG against 44 mm ahead of the capsule centre (`x_cg_m` 0.0440); station loads per side, front to rear, against 491.9 / 477.9 / 463.8 / 449.7 / 435.7 kg; static pitch against 0.226 deg nose down; wheel centre height at ride against 0.220 m. **Pass/fail:** gross ≤ 4903 kg (15 kPa with the 3 % margin of FM-SYS-011 on 2 x 0.57 x 2.90 m); a gross more than 12.4 kg above the CALC value misses the 8 % ground-pressure target and is a non-conformance against that target; peak static road-wheel load ≤ the larger of the baseline and variant peak wheels (491.9 / 489.8 kg), which set the wheel rate and the bump-stop travel; no wheel below 0 kg. As-built OAH ≤ 2.262 m and OAW ≤ 2.25 m, else the container fit (18 mm door-height clearance) or the width bound is lost | FM-SYS-007, -011, -054, doc 03, doc 09 section 7 |
| T-GATE-01 | Gate swing and tight-clearance check (doc 09 FM-ICD-010, -009b, -037). (a) With the rear bay lid, its fittings and gasket fitted and the bay standoff hood on the gate, the gate swung from closed to 90 deg in 5 deg steps, gaps of gate and hood to the bay lid and the bay measured; (b) rear door opened with the gate closed and with it open; (c) measured on the build: every tight clearance listed in `cad/README.md` (gate to lid, bobbin and guide tube to the rear mast-mount provision and to the rear roof stiffener, winch top to genset skid, pads to bays, genset to slats and guard) | (a) No contact; minimum gap reported against the CAD value; a gap below half the CAD value is a non-conformance. (b) Door swing clear with the gate open; with the gate closed the door meets the gate. (c) Each reported against its CAD value; any gap below half its CAD value is a non-conformance; the winch-top-to-skid gap (10 mm with the 115 mm envelope) shall be positive | FM-ICD-010, -032a, -037, FM-SYS-110 |
| T-STAB-01 | **Stability tilt test (static).** Complete vehicle at gross mass with payload simulant, mast stowed, then mast kit raised (dummy gimbal mass): (a) CG height by the axle-lift (or tilt-table) method, three repeats; (b) on a tilt table, side tilt to 30 % (16.7 deg) left and right and fore-aft tilt to 60 % (31.0 deg) nose up and nose down, with tracks restrained against sliding, held 2 min each; uphill wheel loads logged; then tilt continued in small steps to the angle at which the uphill wheel loads reach 10 % of their level value (no tip) | (a) CG height reported against 0.847 m stowed / 0.856 m deployed CALC (`structural.json` `stability`); (b) no wheel lift-off at 30 % side and 60 % fore-aft tilt; the extrapolated tipping angle reported against 41.28 deg side (track centreline, roll included) and 57.37 deg fore-aft CALC. Requirement source MIL-DTL-62013E para 3.5.15, ASSUMED applicable | FM-SYS-150, doc 03 section 3d |
| T-GATE-02 | **Loading gate with the bay standoff hood: hinge, latch and hold test.** Gate with the hood fitted: (a) hinge moment measured at 0, 30, 60 and 90 deg open with a load cell at the bottom rail; (b) gate held open at 90 deg for 10 min, then released from 90 deg to closed under control 20 times; (c) gate closed and latched, the hood loaded with 3 g of its mass on the top panel; hinges, latch and hold-open inspected; (d) gate closed and opened with the ASSUMED 24 mm tow rope attached to a rear eye at 0 and +/-10 deg | (a) Moment at 90 deg reported against 643 N m CALC (hood 317 N m + gate 326 N m), hand force against 446 N; (b), (c) no permanent set of hinges, latch or frame; (d) gate closes with the rope attached, rope ≥ 35 mm from the hood tongue. The gate hinges, latches and an opening assist are NOT designed (OPEN): this test is run on the selected design | FM-SYS-025, doc 07 section 2a, doc 12 |

### 4.6 Endurance

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-END-03 | Generator-failure contingency: genset disabled, 40 km round trip on hard surface on battery alone at 15 km/h with the 825 W hotel load (cooling kit shed), 250 kg payload, from 100 % SoC; 3 repeats | Trip completed each time; usable energy used reported against 33.80 kWh CALC (`full_mission_on_battery_kwh`); battery-only range extrapolated and reported against 45.8 km (41.6 km with the 10 % contingency factor, FM-SYS-009) | FM-SYS-009 |
| T-END-01 | 10 missions of 40 km each (60 % hard, 30 % firm field, 10 % mud course of 4.5a), full CONOPS profile with silent zone, 250 kg payload | All 10 completed; no mission-abort failure; energy per mission logged; residual battery ≥ 25 % at each return | FM-SYS-001, -070 |
| T-END-02 | Silent legs only: 8 km battery-only plus 10 min loading halt, 5 repeats, on the mud course of 4.5a and on firm field | Energy used ≤ 23.41 kWh × 1.15 in mud (`silent_leg_kwh`; mast kit fitted, gimbal on, 825 W hotel, cooling kit off; the model value excludes the 10 min loading halt, about 0.14 kWh at 825 W, which the 1.15 factor covers); firm-field figure reported | FM-SYS-008 |

### 4.7 Link and autonomy

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-LINK-01 | Fibre pay-out over 20 km mixed route including 3 water crossings and 2 road crossings | Link maintained to 20 km; no snag damage; fibre pays off the stationary bobbin through the gate fairlead without a break | FM-SYS-034 |
| T-LINK-02 | Link-loss behaviour: fibre cut at 5 km | Ramp to creep within 2 s, no stop, no radio emission, reverse replay begins at 30 s | FM-SYS-030 |
| T-LINK-03 | Replay accuracy: 4 km outbound recorded, 4 km replay in reverse, GNSS reference, GNSS denied to vehicle | Lateral deviation reported as mean and max per km; measurement only | FM-SYS-031 |
| T-LINK-04 | Obstacle and person detection during replay reversing: soft mannequin in the path | Stop before contact, 10/10 | FM-SYS-032 |
| T-LINK-05 | **Fibre pay-out bench test (V5).** A production-wound bobbin (G.657.A2, 250 um coating) on its roof bracket, the production guide tube and the gate roller fairlead mounted in their CAD geometry; fibre drawn off by a capstan at 0.5, 2.0, 4.17 (15 km/h) and 5.0 m/s, 2 km per speed, plus 10 starts from rest to 4.17 m/s in 1 s and 10 abrupt stops; in-line tension sensor at the fairlead exit and at the bobbin exit; guide-tube bend radii checked with templates; OTDR trace of the whole length before and after; repeated at -20 °C and +45 °C (chamber) for 2 km at 4.17 m/s | **Peak tension below 2.0 N** at every speed, start and stop (24 % of the 8.46 N proof-test load of the glass, `fibre.proof_load_n`); mean tension at 4.17 m/s reported against the 0.5 N ASSUMED design value (`fibre.unwind_tension_max_n`; above 0.5 N the doc 15 proof C-868 is re-run with the measured value); every guide-tube bend ≥ 50 mm radius and the roller 40 mm radius (design minimum 30 mm, `fibre.design_min_bend_r_mm`); no fibre break; added loss after the run reported against the 14.4 dB link margin | FM-SYS-034, doc 09 FM-ICD-009b |

### 4.8 Environmental

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-ENV-01 | Cold soak -30 °C 12 h, then start, battery heater function, 2 km drive in chamber | Start within 15 min; no charging below 0 °C cell temperature; litter pad surface reaches set point and cell interior reaches 10 °C within 30 min | FM-SYS-060, -062, -043 |
| T-ENV-02 | Hot soak with the cooling kit: chamber at +45 °C, 6 h soak, roof radiant panel 800 W/m2 on the cage roof, then 2 h at cruise power with the genset running, cooling kit on, ventilation 50 m3/h, two heated mannequins at 100 W each and 200 W in-cell electronics; then genset stopped for 1 h with the kit shed; then repeated at +50 °C | Pass/fail: steady cell air temperature with the kit on ≤ 40 °C at +45 °C (CALC 39.5 °C, `cell_heat_balance.t_cell_kit_on_c`, on assumed inputs); kit draw ≤ 600 W and cooling ≥ 1.0 kW at +45 °C; kit de-energised within 2 s of genset stop and never powered from the aux battery; battery ≤ 55 °C. Measured only: the rise after the genset stops, against the 53.4 °C kit-off steady state, and the +50 °C run | FM-SYS-060, -043, FM-MED-030 |
| T-ENV-03 | Rain: 2 h spray then drive | No water in cell or HV enclosures | FM-SYS-061 |
| T-ENV-04 | Immersion pre-screen at 500 mm before T-MOB-11 | No ingress to HV, motors or cell | FM-SYS-061 |
| T-EMC-01 | Emissions and immunity to the standard selected (OPEN) | Per standard | FM-SYS-063 |

### 4.9 Life support

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-LS-01 | Cell closed, 2 occupants (or CO₂ injection equivalent), genset running, 3 h, wind from ahead and from the left; then CO injected at the cell sensor to 30 ppm | CO₂ ≤ 0.5 %, CO ≤ 30 ppm, O₂ ≥ 19.5 %; genset stops within 2 s of the sensor reading 30 ppm and operator alarm raised (FM-MED-027) | FM-SYS-042, -092 |
| T-LS-02 | Heating, ventilation and cooling capacity in chamber (with T-ENV-01/02) | Per T-ENV-01 and T-ENV-02 | FM-SYS-043 |
| T-LS-03 | O₂ supply duration at 4 L/min, both cylinders, 20 °C | ≥ 2.5 h (CALC 3.17 h: 2 × 380.4 L usable, `oxygen.usable_l`) | FM-SYS-042 |
| T-LS-04 | Cell pressure test at 50 mbar, leak rate | Leak rate recorded; limit OPEN | FM-SYS-094 |
| T-LS-05 | **Exhaust ingestion with a tail wind (V5).** Genset at full load (28.5 kW, or the fitted set's rating) through the production exhaust outlet (model (2.20, +0.50, 1.30) m), cell ventilation on at 50 m3/h, intake shutter open, cell closed with no occupant; CO sampled at the ventilation intake mouth and by the in-cell sensor, 1 Hz; ambient wind measured beside the vehicle. Runs: vehicle stationary with the natural wind from astern at 2, 4 and 6 m/s (vehicle turned to the wind, 10 min each); vehicle at creep (5 km/h) and at 10 km/h with a following wind faster than the vehicle; wind from the left rear quarter; with the gate open and the rear door closed; repeated with the cooling kit running | Measured: CO at the intake mouth (peak and 1 min mean) and in the cell, per run, reported against the 3.466 m straight-line separation of `exhaust_intake` (the model has no plume calculation). **Pass/fail:** in-cell CO never above 30 ppm in any run; whenever the in-cell sensor reads 30 ppm the genset stops within 2 s and the intake shutter closes (FM-MED-027, -028). If the intake CO 1 min mean exceeds 30 ppm in any tail-wind run, an operating rule is added (genset off or vehicle turned when stationary with a tail wind) and the exhaust outlet is re-routed before acceptance | FM-SYS-092, doc 09 FM-ICD-012a |

### 4.10 Human factors

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-HF-01 | Two loaders, two 95 kg mannequins on NATO litters, loaded through the rear door on the slide rails, day and night, 10 trials each | Mean ≤ 60 s litter transfer and mean ≤ 90 s from stop to door closed and latched | FM-SYS-110, -111, -113 |
| T-HF-02 | Rear door and hatch operation from inside and outside, unpowered, by one person | All openings operable; force ≤ 150 N; side hatch clear opening 900 x 650 mm measured | FM-SYS-093 |
| T-HF-03 | Cage loading gate: opened and closed by one loader with gloves, 20 cycles, with the rear door and rail extension; hold-open latch under a 200 N side push; vehicle commanded to move with the gate open; door opening attempted with the gate closed; with the rear bay lid, the bobbin, guide tube and gate fairlead fitted | Gate opens first and latches open without tools; rails and leg clear of the gate and bay box; the closed-and-latched switch inhibits traction every time; the fibre is not pinched or bent below 30 mm radius by the gate swing; gate cycle inside the 90 s of T-HF-01 | FM-SYS-110, -111 |

### 4.11 Safety

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-SAF-01 | E-stop at each corner, in the cell and at the station, vehicle at 15 km/h | Traction and genset open ≤ 500 ms from each of the six e-stops | FM-SYS-091 |
| T-SAF-02 | HV interlock: open each interlock point, measure bus | Bus < 60 V within 5 s; insulation ≥ 1 MΩ at 500 V DC | FM-SYS-090 |
| T-SAF-03 | Runaway: command loss during replay with e-stop inhibited (rig) | Watchdog stops vehicle ≤ 2 s | FM-SYS-030, doc 12 |
| T-SAF-04 | Rear battery bay thermal runaway propagation and fire barrier, in a representative rear bay box with a capsule rear-wall section beside it; one cell forced into runaway; repeated with a fragment-damaged lid | No propagation beyond the initiating module (reported, acceptance OPEN); capsule-side face of the barrier and the liner below 100 °C for 60 min; no flame or vent gas on the capsule side; BMS opens the rear-bay contactors within 2 s | doc 12 FM-HAZ-08, -25 |
| T-SAF-05 | **Coil-over stored energy at module swap and coil-over removal** (doc 12 FM-HAZ-32): on the vehicle, hull jacked until every road wheel of one module hangs; each coil-over checked for zero preload (spring free to turn by hand between its seats) before the module bolts are released; then one coil-over removed and refitted with the spring compressor of the tool kit, by the written procedure, 3 trials | Zero spring force at full rebound on every station before unbolting (any station with the spring still loaded is a non-conformance: damper top-out or a bent arm holds preload); coil-over removed and refitted without the spring leaving the compressor; no pinch point between arm and frame beam reachable during the procedure with the guards fitted | doc 12 FM-HAZ-32, -36, section 5a, FM-ICD-006 |

### 4.12 Maintainability

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-MNT-01 | Track module swap by two people with a jack and the field tool kit, HV MSD pulled, 3 trials | Mean ≤ 60 min from stop to driving on the new module; track tension within FM-CHS-004 | FM-SYS-080, FM-ICD-006 |
| T-MNT-02 | Cage panel swap: one side or roof panel, or the rear gate, removed and refitted by two people without tools, 3 trials per panel type; also after T-CAGE-01 | Mean ≤ 20 min per panel; standoff after the swap within ±10 mm of side 600, roof 500 and end 400 mm at four points | FM-SYS-081, FM-CAG-006 |

### 4.13 Threat warning and evasion (doc 13)

The subsystem is sensor-only; no test here involves a weapon or any response other than alert, speed change, door-hold and obscurant discharge.

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-TWS-01 | Detection range: reference drone at 30 m/s inbound on 8 bearings at 10 and 30 m height, 5 runs each, vehicle stationary then at 15 km/h | Measured range per bearing and sensor reported; no acceptance value (300 m / 0.01 m2 is DESIGN INTENT) | FM-SYS-120 |
| T-TWS-02 | False-alarm run: 8 h of mixed driving and halts with no drone present, with birds, vehicles, blank fire at 100 m and a friendly drone at 500 m | Confirmed detections per hour reported | FM-SYS-120, -122 |
| T-TWS-03 | Abort-to-cover timing: simulated-threat injection and live runs, TELEOP at 15 km/h with a tagged cover waypoint 100 m ahead, then LOADING with a mannequin aboard; 10 trials each | Alert within 100 ms of confirmation; speed re-draw 5 to 15 km/h within 0.5 s; cover reached and stop within 150 m; door-open refused in LOADING; exit 90 ± 2 s after last detection; override within 500 ms | FM-SYS-121, -122 |
| T-TWS-04 | Discharger function into lamp loads (SAFE, ARM without operator arm, ARM with arm), then live grenades on a pyrotechnics range | No output in SAFE or without operator arm in 20 attempts each; pair fires within 50 ms; bloom measured; intake shutter closed within 1 s and reopened at 120 s | FM-SYS-124, -125 |

### 4.14 Overwatch mast and Fischer26E-LE gimbal (doc 16)

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-MST-01 | Raise and stow time and interlock: 20 cycles at 24.0 V and 22 V; raise attempted while moving and in every state other than LOADING and HALT; manual crank stow once | Raise and stow each ≤ 10 s (REQUIREMENT on the mast drive); drive input ≤ 150 W (CALC 91.4 W); no raise accepted while moving or outside LOADING and HALT; no torque until the stowed-and-locked switch closes | FM-SYS-131, -132, FM-MST-011, -020 to -022 |
| T-MST-02 | Wind and sway on the 500 mm stub post: mast up in natural wind up to 15 m/s, reference anemometer, tip IMU and gimbal video; pluck test for the natural frequency | First frequency and tip deflection reported against 1.94 to 2.73 Hz and 28.0 mm (mean section, mast only) to 71.3 mm (lower bound, stub plus mast) (`mast.json` `stiffness`), no acceptance value; acceptance: measured sensor slope scaled to the 22.5 m/s design gust ≤ 25 mrad (FM-MST-013; CALC 11.7 to 23.4 mrad); residual stabilised line-of-sight jitter ≤ 0.10 mrad for base motion up to 25 mrad at ≤ 2 Hz (250:1, 48 dB; the computed 23.4 mrad needs 234:1, 47.4 dB) | FM-SYS-133, FM-MST-023 |
| T-MST-03 | Line of sight and detection behind a measured embankment, hedgerow and forest belt; reference drone inbound at 5, 10 and 30 m height | IR detection, IR recognition and EO recognition ranges reported against 438 / 146 / 2250 m; visible / not visible per obstacle against the `mast.json` line-of-sight table | FM-SYS-134 |
| T-MST-04 | Auto-stow and mast-up hold: with the mast up in LOADING and HALT, inject a confirmed threat; then command motion, cut the fibre, press each e-stop; 5 trials each | On ABORT_TO_COVER while stationary the mast stays up; on any motion command the stow is commanded within 0.5 s and the lock closes within 10 s; no torque before lock | FM-SYS-132, FM-MST-022, -023, -031 |

### 4.15 Running gear, module mounts, front module and tow eyes (V5 final)

| Test | Method | Acceptance | Req |
|---|---|---|---|
| T-SPR-01 | **Spring fatigue test (coil-over spring, doc 03 section 3.6).** Six production springs, 54SiCr6 wire d 19.5 mm, D 114.0 mm, 6.34 active / 8.34 total coils, closed and ground, preset and shot-peened (doc 11), from at least two wire heats. (a) Wire certificate: tensile strength. (b) Each spring: free length, rate between 20 % and 80 % of the working travel, length at block, before and after presetting. (c) Three springs cycled on a servo-hydraulic rig between the ride length (54.4 mm compression, 8.22 kN) and the bump stop (141.4 mm, 21.37 kN), sinusoidal, at most 5 Hz, spring temperature logged; free length and rate re-measured every 10^5 cycles; run to fracture or to the cycle count set from the mission duty cycle. (d) Three springs cycled from free (0 kN) to the bump stop. MT of every spring after the test | (a) R_m ≥ 1700 MPa (the APPROXIMATE value the 0.65 Rm rule rests on; a lower certificate value re-opens the check). (b) Free length 334.1 mm and rate 151.0 N/mm CALC, tolerance grade per EN 15800 agreed with the supplier; block length ≤ 162.6 mm. (c), (d) No fracture or crack (MT) up to the required cycle count; relaxation reported. **The required cycle count is OPEN**: the static rule (Wahl shear 1042.0 MPa at the bump stop) says nothing about fatigue life, and no duty cycle exists in the model | doc 03, doc 15, FM-SYS-140 |
| T-SPR-02 | **Coil-over damper and bump-stop characterisation.** Each damper type on a damper dynamometer, at 20 °C and after 10 min of continuous cycling: force-velocity curve in bump and rebound at 0.05, 0.1, 0.25, 0.5 and 1.0 m/s, stroke and eye-to-eye lengths, fluid temperature; then 10^5 cycles at ± 25 mm, 2 Hz, and the curve repeated; internal MCU bumper compressed to the 3 g deflection, force-deflection recorded; spherical eye bearings inspected | Fully extended eye-to-eye ≥ 404.1 mm (coil-over length at full rebound, so the damper does not top out and preload the spring), length at the bumper contact ≤ 262.7 mm, body length ≥ the stroke to 3 g (149.7 mm); damping coefficient (mean of bump and rebound at 0.5 m/s) reported against the linear 8889 N s/m CALC (damping ratio 0.3 at 1.623 Hz); bumper force at 8.3 mm reported against 3725 N CALC (MCU data ASSUMED). Acceptance band on damping and the bump/rebound split: OPEN | doc 03 section 3.7 |
| T-SPR-03 | **Arm, lug, saddle, upper bracket and pivot static test.** One production station (arm CHS 101.6 x 5.0 S355, 0.345 m, saddle and lug welded; pivot pin 22 mm with PTFE bushings; upper bracket with post and outrigger; coil-over replaced by a rigid strut with spherical eyes) in a fixture reproducing the frame beam; load at the wheel spindle at the lateral offset. (a) 3 g on the peak wheel, 14.48 kN vertical, held 2 min; (b) proof at 1.5 x that load, held 2 min; (c) strut force to the design eye force 32.1 kN. Strain rosettes at the arm root, on the saddle edges, at the lug root and on the post base; MT of every weld after the test | (a) Strains reported against the `structural.json` `chassis.suspension` predictions (arm 0.676, saddle on tube 0.595, lug 0.786, post 0.778); a measured stress more than 15 % above its prediction is a non-conformance (the EN 1993-1-8 chapter 7 joint formulas behind the saddle and lug are checked by this test); (b), (c) no permanent set, no crack (MT), no bushing extrusion | doc 03 sections 3.8 to 3.11 |
| T-SPR-04 | **Wheel path and clearance check at bump and rebound.** On the first complete track module with the track fitted and tensioned, and again on the vehicle: each of the five stations driven by a jack under the road wheel from full rebound (spring free) to the bump stop in 10 steps, the other wheels at ride; at each step wheel load, wheel centre height, arm angle and coil-over length measured; clearances measured with feeler gauges or a laser scanner; eye-to-plate axial gaps measured | Band to every part ≥ 35 mm over the travel (CALC minimum 35.8 mm), moving parts ≥ 15 mm (CALC 15.0 mm), non-joined fixed parts ≥ 10 mm, wheel top to the top run at the bump stop ≥ 35 mm (CALC 64.3 mm), station-1 fixed parts to the idler boss ≥ 10 mm (CALC 43.3 mm); eye axial gaps ≥ the worst case 2.0 mm (nominal 5 mm). Arm angle +33.27 / -10.14 deg reported. Measured wheel rate within 0.80 to 1.50 x 48.26 N/mm over the travel (CALC 0.887 / 1.103 x) | doc 03 sections 3.4, 3.5, 3.13; doc 09 FM-ICD-005b |
| T-SPR-05 | **Elastomer torsion suspension unit test: NOT APPLICABLE.** The elastomer torsion unit studied in V5 was not applied (doc 03 section 3.1); the torque-angle at -30 / +23 / +50 C, creep and heat build-up tests that it would need are recorded here only so that the item is not lost if the concept is reopened | - | - |
| T-RW-01 | **Road-wheel load test.** Two production road wheels (A356 hub, press-on tyre, 2 x SKF 32009 X, spindle) on a wheel test rig: (a) static load to the catalogue rolling capacity 1246 kg and to the 3 g design load 14.48 kN with the lateral fraction (0.30 x vertical) applied, held 2 min; (b) rolling endurance at the peak static wheel load 492 kg at 15 km/h on a drum, 100 km; (c) wheel mass weighed | (a) No permanent set of hub or spindle, no tyre separation; spindle stress reported against 241 MPa CALC; (b) tyre temperature and wear reported; no bond failure; (c) mass reported against 23.99 kg CALCULATED (no catalogue mass exists; the chassis line is re-run with the measured value). The tyre capacity scaling with width is ASSUMED until this test | doc 03 section 3a, FM-CHS-003 |
| T-TRK-01 | **Track band supplier mass and dimensions.** Supplier sample or production band: mass per metre weighed, width, thickness, pitch and cleat height measured | Areal mass reported against the ASSUMED 40 kg/m^2 behind the 416.6 kg chassis line; a difference of more than 10 % re-runs the design rule (band width / contact selection) before the band is ordered | doc 03 section 2b |
| T-MM-01 | **Module-mount proof load.** One production mount (riser, box, seat, 4 x M16 10.9) bolted into a production hull hard-point block in a fixture reproducing the frame beam and the hull knee; loads at the beam centroid: (a) V case 0 / 0 / 17062 N, (b) LAT case 0 / 22749 / 5687 N, (c) LONG case 11375 / 0 / 5687 N, each to 1.0 and then 1.25 x, held 2 min; strain gauges on the riser, seat and the hull plate around the block; bolt preload monitored | No permanent set, no bolt slip, no crack (MT); strains reported against the `structural.json` `chassis.module_mounts` utilisations (maximum 0.790) and the `plate_fe.json` hull predictions.  | doc 03 section 7, FM-CHS-006 |
| T-FM-01 | **Front-module static load test.** Front module (rails, adapter flats, deck, guard, cradle) on the vehicle with the hull on stands, bolted to the production hull front end plate through the corrected rail-to-hull joint; run only after D1 and D3 are fixed (safety hold, section 2); no rigid fixture representing the end plate; genset replaced by a 265 kg dummy mass with the production skid footprint on the adapter flats (then the baseline genset mass); fuel tank, cooling kit and net-frame loads as dummy masses on the deck. Hydraulic actuators through spreader frames apply (a) 4 g vertical (3 g added to 1 g), (b) 1 g + 2 g forward, (c) 1 g + 1 g lateral, each in 25 % steps and held 2 min. Strain gauges on both rails at the hull root and at the adapter-flat stations, on both adapter flats mid-span, on the deck under the fuel tank; displacement at the rail tips | No permanent set (residual rail-tip deflection ≤ 0.5 mm, no visible yield, no bolt slip); measured stresses reported against the `structural.json` `front_module` predictions at the same set (maximum module utilisation 0.7926; adapter flats 0.673; deck 0.272); a measured stress more than 15 % above its prediction is a non-conformance | doc 09 FM-ICD-011, -011a, -012b |
| T-FM-02 | **Winch pull at 0 and ±30 deg.** On the vehicle (hull anchored to a test pad), production cradle and low-profile winch fitted. (a) Cradle: the rope paid out from the drum with the fairlead roller frame unpinned, pulled by an anchored actuator with an in-line load cell to 29.43 kN (1.5 x 2 t), horizontally at 0, +30 and -30 deg off the vehicle axis, rope height at the drum exit; held 2 min each. (b) Front fairlead and guard: the rope through the roller fairlead pulled to 29.43 kN at 0 and at +25 and -25 deg (the winch rope procedure limit, FM-ICD-033; rail capacity angle 52.8 deg). Gauges on the cradle rear channel mid-span (bottom flange), both module rails at the hull root, guard front posts at the base and guard front rails mid-span; displacement of the cradle mid-span | No permanent set (cradle residual ≤ 0.5 mm, no bolt slip, no visible deformation of the deck under the cradle); measured stresses reported against the `structural.json` `front_module` predictions (cradle maximum 0.7868, guard front posts 0.7926, guard front rails 0.7212). A pull beyond 25 deg through the fairlead is outside the procedure and is not part of this test | FM-ICD-032, -032a, -033 |
| T-TOW-01 | **Front tow-eye proof load.** Front eyes (rail-tip end caps), each, with the front module on the vehicle on the production hull front end plate, run only after D1 and D3 are fixed (safety hold, section 2; no rigid fixture representing the end plate), first with the 265 kg dummy genset and then with a dummy of the baseline genset mass (270.8 kg) fitted: (a) along the vehicle axis to 113.8 kN (design force = rating / 0.8), (b) at +10 and -10 deg in plan (the towing procedure limit) to 91.0 kN (rating), each held 2 min through a 22 mm shackle pin; strain gauges on both rails at the hull root and on the rail bolts. Hole diameter measured along the pull before and after; MT of the lug welds, end-cap welds and the plate around the lug | No crack (MT); hole elongation ≤ 0.5 mm; no visible set of lug, end cap or rails; rail stresses reported against the `front_module.tow_eye_rails` predictions. A tow beyond 10 deg and vertical pulls are not designed for and not tested | FM-ICD-023, -034 |
| T-TOW-02 | **Rear tow-frame proof load.** On the vehicle (or on a production hull rear section with the backing plates and top chord): each rear eye pulled through a 22 mm shackle pin (a) along the vehicle axis to 113.8 kN (design force), (b) at +10 and -10 deg in plan to 91.0 kN (rating); (c) both eyes together at the rating each, along the axis; each held 2 min. Strain gauges on both ties at the end plate, on the cross beam, on the backing plates and the top chord; rotation of the tie bases measured | No crack (MT of the tie-to-backing welds, cap and lug welds and the end-plate cut-outs); no visible set; strains reported against the `rear_tow_frame.utils` (maximum 0.796) and `plate_fe.json` `tow_base` (maximum 0.727) predictions; tie-base rotational stiffness reported against 9471 kN m/rad FE | FM-CHS-016, FM-ICD-034 |

## 5 Pass/fail policy

A requirement is VERIFIED only when its test record is signed by the test engineer and an independent witness. A test with a caveat (T-BLAST-01, T-BLAST-02, T-CAGE-01, T-LINK-03, T-TWS-01, T-TWS-02, T-MST-02, T-MST-03, T-LS-05) is reported with measured values and the caveat text; it does not raise a claim above DESIGN INTENT unless the acceptance criterion is met without the caveat applying. Any fail stops progression through the gate in section 2. A T-BLAST-02 result that withdraws a protection statement is published in doc 17 and doc 14 before the next gate, whatever the gate status.

## 6 Record forms

| Form | Content |
|---|---|
| FM-TR-00 | Test readiness review checklist (gate record) |
| FM-TR-01 | Ballistic coupon shot record |
| FM-TR-02 | Full-capsule impact record with photo log |
| FM-TR-03 | Mine blast record (T-BLAST-01) |
| FM-TR-03a | Blast arena panel record (T-BLAST-02): article ID, plate heat, charge mass and type, TNT equivalence, distance, pre-test SDOF prediction, incident and reflected pressure and impulse traces, deflection-time, permanent set, MT/PT result, witness plate |
| FM-TR-04 | Cage live-fire record |
| FM-TR-05 | Mobility run sheet |
| FM-TR-06 | Endurance mission log |
| FM-TR-07 | Link and replay log, incl. T-LINK-05 tension traces and OTDR |
| FM-TR-08 | Environmental chamber log |
| FM-TR-09 | Life support gas log, incl. T-LS-05 intake CO and wind |
| FM-TR-10 | Human factors and maintainability timing sheet |
| FM-TR-11 | Safety test record |
| FM-TR-12 | Non-conformance report |
| FM-TR-13 | Threat warning log |
| FM-TR-14 | Overwatch mast log |
| FM-TR-15 | Capsule stiffener record (T-STF-01, T-STF-02) |
| FM-TR-16 | Mass properties, stability and clearance record (T-MASS-01, T-STAB-01, T-GATE-01, T-GATE-02) |
| FM-TR-17 | Structure record (T-MM-01, T-FM-01, T-FM-02, T-TOW-01, T-TOW-02 loads and strains), against the `structural.json` and `plate_fe.json` predictions |
| FM-TR-18 | Suspension and running-gear record (T-SPR-01 to -04, T-RW-01, T-TRK-01: wire certificate, spring rates and lengths, cycle counts, damper and bumper curves, station strains, wheel path, clearances and eye gaps, wheel load test, band mass), against `structural.json` `chassis.suspension` and `spec.json` `wheel_end`, `chassis` |

## 7 Open items and limitations

**Structural defects D1 to D3 are a safety hold: do not build, tow or road-test the vehicle until they are closed (section 2).**

**Known structural defects shipped in V5 (found after the last closed model state; NOT fixed in this package).** A further pass found the defects below and designed fixes, but the fixes add about 51 kg of gross mass, and at that mass no suspension station meets the station rules; it was stopped and is not part of V5. These three items must be closed before any build:

- **D1 Hull end plates under the knee-box ends.** Each knee-box end delivers up to 17.8 kN m, 46 kN lateral and 34 kN vertical into the 6 mm end plates, which this package treats as rigid supports. Checked by plane-stress FE in the stopped pass, the bare 6 mm front end plate FAILS as that support. Fixes sized there (not in this package): front top chord 140 x 10 mm and keel gussets 150 x 6 mm front and rear, utilisation 0.796 / 0.787; a conservative bound model of the same plates still fails (about 9.9).
- **D2 Capsule shear mounts, hull side.** The four M24 10.9 capsule mount bolts are checked (doc 02 section 6), but their seats, blocks and bulkheads in the floor pan are not designed in this package. A design sized in the stopped pass (120 x 120 x 15 seats, 30 mm tapped blocks, 8 mm bulkheads) reached utilisation 0.790 with 108 kN uplift per mount; it turns the four pads into a defined stiff path from the pan into the capsule, which the blast model does not assess.
- **D3 Front tow-eye rail bolt pattern.** Only 1 of the 6 bolts per front rail lands on the front end plate (outer column outboard of the plate edge; inner column bottom row below the V edge and top row above the pan top). The rail-to-hull joint as drawn cannot carry the towing load. A fix sized in the stopped pass (20 mm flange, 2 x M20 10.9 into a tapped block in the knee-box front end cell, utilisation 0.70) is not in this package.

Also open from the same pass: the pan weld schedule (31 welds, ISO 5817 B, EN 1090-2 EXC3 ASSUMED) is not in this package; the 265 kg genset variant is now LIGHTER than the 28.5 kW baseline genset (270.8 kg), so it no longer represents the heaviest credible genset; the suspension station sits at the edge of the rules (one compliant key, alpha at the grid edge) with no gross-mass headroom shown, so any mass added by D1 to D3 re-opens the suspension design (a larger coil-over class or mass recovery is the likely route).

1. No test in this plan has been run; every claim in document 01 remains DESIGN INTENT or OPEN.
2. The blast protection limit published in doc 17 and doc 14 is an SDOF screening result, not a test. T-BLAST-02 is the first evidence; until it is run, the limit is a model output with the stated uncertainty (load x 1.30, approximate damage thresholds, no fracture prediction for Armox 600T). The model already says that no face meets moderate damage against its reference FPV threat and that the side, end and rear-door faces and the roof stiffeners are beyond the no-breach threshold at those threats; the test can confirm or lower these limits, it is not expected to raise them.
3. There is no mine-blast analysis; T-BLAST-01 has no prediction to compare with. No supine litter injury criterion exists.
4. V50 acceptance value for T-BAL-03 is OPEN.
5. KE L3 is not an acceptance test; 6 mm Armox 600T is not expected to meet it.
6. Slat cage results are a defeat fraction, not a protection level.
7. Replay drift (T-LINK-03) is measured, not accepted.
8. EMC standard and the cell leak-rate limit are OPEN.
9. T-ENV-02: the CALC cell temperature is 39.5 °C against 40 °C on a steady-state model with assumed inputs; a fail is a real possibility.
10. Test ranges, blast arena, ATD availability, explosives and warhead sourcing are not arranged; no cost or schedule; T-BLAST-02 consumes at least 12 articles.
11. T-TWS-01, -02 and T-MST-03 are measurements with no acceptance value.
12. Mud tests depend on season and course; the 0.18 rolling coefficient, 0.6 x W bog drag and 2 x drawbar factor are assumptions until T-MOB-10.
13. T-END-03: the contingency range is 41.6 km against 40 km; a measured hard-surface rolling coefficient above 0.05 or a cold pack can fail it.
14. T-MASS-01 limits: 12.4 kg of gross to the 8 % ground-pressure target and 18 mm of door height. The chassis carries 590.8 kg of ASSUMED lines (T-TRK-01 and T-RW-01 close the two largest).
15. Suspension: T-SPR-01 has no cycle-count acceptance until a duty cycle is defined; the spring is designed to 0.9927 of its static design limit, so a wire below 1700 MPa fails the design, not only the test. T-SPR-02 has no damping acceptance band. Spherical-bearing life and wheel hop are not tested separately; T-MOB and T-END cover them only as whole-vehicle running. T-SPR-05 (elastomer unit) is not applicable.
16. T-FM-01/02, T-TOW-01/02 and T-MM-01 are static; the cradle welds, channel torsion, rail end caps, tie-to-bay stitch welds and dynamic winch snatch or tow jerk loads are not calculated, and rope angles beyond the 25 deg winch procedure limit or tow angles beyond the 10 deg towing procedure limit are outside the checked range. T-MM-01 depends on the hull hard points (D-49) and on D1 and D2; T-FM-01 and T-TOW-01 depend on D1 and D3 (safety hold, section 2).
17. T-LINK-05 is a bench test; vehicle vibration, mud and ice on the fibre path are seen only in T-LINK-01.
18. T-LS-05 measures; there is no plume model to predict it.
19. T-STAB-01 uses a requirement source (MIL-DTL-62013E) ASSUMED applicable; the tilt test is static.
20. T-GATE-02 tests a gate hinge, latch and assist design that does not yet exist (OPEN).
