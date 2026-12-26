Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Chassis, Suspension and Running Gear

| Field | Value |
|---|---|
| Document | FM-DOC-03 |
| Revision | V5 final (re-baseline). Change: the chassis mass is now built bottom-up from itemised lines (the former 470 kg lump was not a real chassis); the vehicle was re-sized to 4638 kg on a 0.57 x 2.90 m track; per road wheel a trailing arm with a coil-over lying along and above it (lug and saddle on the arm, upper bracket on the frame beam, SKF spherical eye bearings, internal bump stop); press-on-tyre road wheels; bolted module-to-hull mounts; rear tow frame; CG height and static stability added. History: V4 torsion bars; V5 intermediate hull torsion springs (removed, not buildable); V5 margins coil-over (superseded) |
| Date | 2026-11-05 |
| Source of numbers | `model/spec.json` (`calc.py`), `model/structural.json` (`structural.py`, suspension block `chassis.suspension`, rule set `model/suspension_rules.py`), `model/plate_fe.json` (local hull checks), design-rule checks D-nn of `model/proofs.py` (doc 15); CAD positions `cad/README.md` |
| Status | Draft for internal review. No mine level is verified. Nothing is built or tested. |

## 1 Scope

This document covers the sacrificial chassis below the capsule: the hull tub with its V floor pan, the bolt-on track modules with their road-wheel suspension (section 3 is the suspension and running-gear master; every other document summarises it and refers here), the road wheels and wheel ends, the rubber-band tracks, the module-to-hull mounts, the front-module structure (rails, deck, guard, winch cradle, front tow eyes), the rear tow frame, mass distribution, CG height and static stability, the mine-protection rationale and soft-soil mobility for saturated Ukrainian field terrain (section 11). The chassis is designed to be lost; the capsule above it is designed to survive.

All numbers are from `calc.py` (chassis lines, masses, ground pressure, MMP, mass distribution, design rule, wheel end), `structural.py` (suspension, module mounts, front module, tow frames, stability) and `plate_fe.py` (hull rear end plate at the tow-frame base, hull at the module mounts). No mine-blast calculation exists in this package; the SDOF blast screening of doc 17 covers the capsule faces above ground only.

## 2 Configuration

| Item | Value | Source |
|---|---|---|
| Gross vehicle mass | 4638 kg (45.5 kN; exact 4638.19 kg) | `performance.gross_mass_kg`, `mass.m_gross_exact_kg` |
| Load per track | 2319 kg | `performance.load_per_track_kg` |
| Track width / contact length / centres | 570 / 2900 / 1640 mm (L/C 1.768); inner gap between the bands 1070 mm (held) | `vehicle`, `performance.length_to_centres`, `chassis.track_inner_gap_m` |
| Track pitch / road-wheel envelope | 100 mm / 440 mm (bare wheel 360 mm on the 40 mm band) | `params`, `chassis.road_wheel` |
| Nominal ground pressure | 13.8 kPa (limit 15 kPa; margin 8.25 % against the 3 % minimum and the 8 % target; mass headroom to the target 12.4 kg) | `performance` |
| Mean maximum pressure (Rowland) | 47.9 kPa (limit 50 kPa) | `performance.mmp_kpa` |
| Road wheels per side | 5, stations at x = +1.450 / +0.725 / +0.000 / -0.725 / -1.450 m from the capsule centre (pitch 725.0 mm) | `mass_distribution.wheel_stations_m` |
| Road wheel | A356 aluminium hub with a press-on rubber tyre on a steel base band, D 360 x 199 mm, 23.99 kg each (CALCULATED); 2 x SKF 32009 X taper roller bearings on a 45 mm 42CrMo4 spindle (section 3a) | `chassis.road_wheel`, `wheel_end` |
| Static load per road wheel | mean 463.8 kg; front (station 1) 491.9 kg, rear (station 5) 435.7 kg (section 3b) | `suspension.load_per_wheel_kg`, `mass_distribution.wheel_loads_kg` |
| Wheel rate | 48.26 N/mm, set by the static-deflection rule (section 3.2) | `wheel_rate_rule`, `suspension.wheel_rate_n_per_mm` |
| Hull bounce (ride) frequency | 1.623 Hz | `suspension.hull_bounce_hz` |
| Ground clearance / V floor pan depth | 500 mm, also under the front module / 200 mm | `vehicle` |
| Overall width | 2.210 m (track outer faces: centres + width = 1.64 + 0.57 m; side cage 2.162 m) | `vehicle.overall_wid_m`, `cage.envelope_m` |
| Overall length | 4.652 m body (bay standoff hood rear panel at x -2.341 m to the guard front face); 4.748 m over the front tow lugs | `vehicle.overall_len_m`, `overall_len_over_tow_lugs_m`, `rear_extremity_x_m` |
| Sprocket / idler | drive sprockets at the rear x -1.886 m (L/2 + 0.436 m); idlers at the front x +2.006 m (sprocket offset + 120 mm, section 3.3); both raised 0.22 m above the road-wheel centre line | `params`, `chassis.suspension.track_loop` |
| Drive | 2 hub motors at the rear drive sprockets, 20 kW peak / 10 kW continuous each (shaft power) | `params` |
| Approach / departure angle | 52.0 deg / 26.8 deg (section 6) | `vehicle.approach_angle_deg`, `departure_angle_deg` |
| CG height (mast stowed / deployed) | 0.847 / 0.856 m (section 3d) | `structural.json` `stability` |
| Winch | 2 t line pull, 30 m synthetic rope, 35 kg, on a 26.3 kg cradle in the front module | `params.m_winch`, `front_module.winch_cradle` |
| Mud kit | sprocket windows, track guards, belly smoothing, sealed bay doors, 47.9 kg | `mud_kit.line_kg`, section 11.4 |
| Chassis BOM line | 1766.6 kg, sum of Sacrificial module, bolt-on; 16 parametric lines (spec.json chassis) (section 2b) | `chassis.total_kg`, `bom.csv` |

**FM-CHS-001** The chassis shall be a bolt-on sacrificial module carrying the track modules (suspension, tracks, drive), the battery (two under-floor bays outboard of the V and the armoured rear bay low below the door sill) and, in the front module ahead of the cage, the genset, fuel, cooling kit and winch, with the capsule attached only through the four shear mounts of FM-STR-006. DESIGN INTENT.

### 2a Running-gear geometry and the design rule

Model positions (x forward from the capsule centre, z up from the ground at the ride position): road wheels at x = +1.450 / +0.725 / +0.000 / -0.725 / -1.450 m, wheel centres z 0.220 m at ride; drive sprockets at the rear (rear-drive layout ASSUMED), idlers at the front, both at z 0.440 m. The CAD uses the same origin and axes: X_CAD = 1000 x model x, Z_CAD = 1000 x model z (`cad/README.md` section 2).

**Design rule** (`spec.json` `design_rule`, D-checks in doc 15): the inner gap between the bands is held at 1.07 m so that the floor pan, the under-floor bays, the rear bay width and the rear tow frame keep their positions; the overall width over the tracks is 1.07 m + 2 w <= 2.25 m, so the band width w runs from 0.43 m to 0.59 m in 10 mm steps. For each width the contact length steps down in 0.05 m steps from floor(1.80 C) to the shortest length that meets a ground-pressure margin of at least 8 %, MMP <= 50 kPa and L/C <= 1.80; every step is a full mass-spiral run (genset rule, rear-bay rule, battery cell). The selected design is the lowest gross. Result: band 0.57 m, contact 2.90 m, centres 1.64 m, L/C 1.768, gross 4638 kg. The narrower widths of the grid have no compliant contact length at their L/C limit; the full grid with every step is in `design_rule.grid`.

No requirement value is set for the approach and departure angles or the overhangs; step and trench are not verified by an obstacle calculation (FM-CHS-005).

### 2b Chassis mass, bottom-up

Every earlier revision (V1 to V4, and the earlier V5 figures up to the V5 margins model) carried the chassis as a lump: 470 kg plus 78.3 kg of running-gear deltas in the V5 margins model (`chassis.history`). That lump was not derived from a design and underestimated the chassis. A staged bottom-up estimate (COIL-OVER B pass) gave 1283.2 kg on the old track and showed that the old vehicle could not meet the ground-pressure requirement with a real chassis. The chassis is now the sum of itemised lines, each with its basis and status; the vehicle was re-sized around it (section 2a).

| Line | kg | Basis | Status |
|---|---|---|---|
| Track bands | 416.6 | 2 x band length 9.135 m (mid-plane, wheel-centre polygon + wrap) x width 0.570 m x 40 kg/m2 | ASSUMED areal mass (supplier value OPEN); length CALCULATED |
| Hull tub plates | 160.9 | V floor pan 6 mm S355 (cad/build_cad.py relations): 2 V plates 2550 x 532.4 mm 127.88 kg, 2 side strips 2550 x 80 mm 19.22 kg, 2 pentagon end plates 147000 mm2 13.85 kg (half-width 525 mm = inner gap / 2) | CALCULATED (CAD relations) |
| Frame beams | 122.3 | RHS 80x120x5 S355, 2 x 2.884 m main beam 86.03 kg (1900 mm2; +-1.442 m = front/rear wheel x at the bump stop); extensions to the idler/sprocket bosses 2 x 2 side plates per end, 8 mm, drawn outline minus the boss disc (front 0.0446, rear 0.0267 m2) 17.91 kg (t ASSUMED); 4 boss rings OD 160 x 10 wall x 80 mm 11.84 kg (ASSUMED); 8 boss end discs (D 140, outer with a 80 bore) 6.47 kg | CALCULATED geometry / ASSUMED plates |
| Road wheels | 239.9 | 10 x 23.991 kg: A356 hub 6.026 kg + press-on tyre 17.965 kg (rubber 10.191, steel band 7.774), D 360 x 199 mm; CALCULATED: rubber annulus D 360 / 270 x 199 mm at 1150 kg/m3 + steel base band 6 mm + A356 hub (rim 8 mm, web 12 mm, boss OD 95 mm over the bearing OD 75 mm); capacity CATALOG Camso 14x5x10 press-on 795 kg at 25 km/h x b / 127 mm (https://admin.bigtyres.co.uk/media/landingpages/documents/camso_presson_tyre_databook.pdf) | CALCULATED mass / CATALOG capacity |
| Sprockets | 42.0 | 2 x 20.98 kg: 2 S355 discs D 360 x 10 mm (15.98 kg) + drive bars 3.0 + hub flange 2.0 kg | ASSUMED (no sprocket design) |
| Idlers | 48.0 | 2 x 23.991 kg: same wheel as the road wheels | ASSUMED (same wheel) |
| Hubs and bearings | 72.3 | 10 road wheels x (spindle 45 mm 42CrMo4 x 319 mm 3.983 kg + 2 x SKF 32009 X 0.344 kg + sundries 0.30 + collar 0.40 kg) + 2 idlers x (stub axle OD 80 x 200 mm 7.89 kg + same bearing set); sprockets on the hub motors (motor line) | CALCULATED spindle / CATALOG bearings / ASSUMED sundries, stub axle |
| Tensioners | 20.0 | 2 x 10.0 kg idler tensioner (grease cylinder, recoil spring, slide) | ASSUMED |
| Suspension stations | 267.9 | 10 x 26.791 kg coil-over station (arm, saddle, lug, spring, damper, spherical bearings, pins, upper bracket, pivot) | SIZED (structural.py suspension) |
| Bump stops | 0.61 | 10 x 0.061 kg internal MCU jounce bumper + cup washer | SIZED / ASSUMED material data |
| Module-to-hull mounts | 63.9 | 8 x 7.988 kg bolted track-module-to-hull mounts (riser on the frame beam, cross box under the hull V plate, seat plate, 4 x M16 10.9; structural.py module_mounts) | SIZED (structural.py module_mounts) |
| Front-module rails | 34.8 | 2 x module rail (structural.py front_module.rails) | SIZED (structural.py) |
| Tow eyes and rear tow frame | 36.1 | rear tow frame 31.97 kg (2 RHS 50x80x8 ties 20.79, RHS 50x80x5 cross beam 8.48, 2 caps 1.61, 2 lugs 15 mm 1.09) + front 2 lugs 0.958 + 2 end caps 3.222 kg | SIZED (structural.py rear_tow_frame, front lugs) / drawn geometry |
| Tow-frame base backing | 14.7 | FINAL PASS: tie-base reinforcement of the hull rear end plate: 2 backing plates 25 mm (0.0094 m2 each, \|Y\| 0.400..0.519 m, EN 10164 Z35) 3.68 kg + top chord flat 140x10 x 1.038 m 11.41 kg - 2 tie cut-outs in the 6 mm end plate -0.38 kg | SIZED (plate_fe.py tow_base) |
| Hull hard points | 162.3 | HULL HARD POINTS (D-49): 2 knee boxes S355 x 2.525 m: top plates 10 mm (\|Y\| 0.334..0.519, top Z 0.679) 73.34 kg, inner webs 8 mm (\|Y\| 0.334..0.342) 27.14 kg; 16 bulkheads 8 mm (cell 0.01141 m2) 10.80 kg; 8 tapped bolting blocks 30 x 0.182 x 0.100 m 33.63 kg; 2 rear closure blocks 25 mm (0.00587 m2) 2.30 kg; end liners 6 mm on the V plate and the side strip (front 0.377 / rear 0.351 m) 15.06 kg | SIZED (plate_fe.py hull_hard_points) |
| Fasteners and welds allowance | 64.3 | 5 % of the itemised lines other than the bands (1285.7 kg): fasteners, welds, small brackets | ASSUMED |
| Total | 1766.6 | sum of the lines | lines with an ASSUMED status: 590.8 kg |

Not in the chassis line: hub motors (drive line), mud kit (its own line), rear battery bay box (its own line). The largest single uncertainty is the track band: its areal mass (40 kg/m^2) is ASSUMED until a supplier value exists, and a change of +/-10 kg/m^2 moves the gross by roughly +/-100 kg and can change the selected band width (RE-BASELINE record).

## 3 Track-module suspension

### 3.1 Concept, history and rejected concepts

Each road wheel is carried by a trailing arm pivoted on the frame beam of the bolt-on track module. A coil-over spring-damper lies along and above the arm: its lower eye sits on a lug welded through a saddle (doubler) onto the arm tube, its upper eye in an upper bracket (two clevis plates on an SHS outrigger on an RHS post) on the beam top. Both eyes run on SKF spherical plain bearings; the bump stop is an internal jounce bumper on the damper shaft inside the spring (`chassis.suspension.type`). Everything lies inside the track loop; nothing of the suspension crosses the hull or the battery bays. The arm trails: the pivot is ahead of the wheel, so a wheel meeting an obstacle is pushed up and back.

History and rejected concepts (V5; records in the scratch studies, summarised here):

| Concept | Result | Reason |
|---|---|---|
| V4 transverse torsion bars, 0.48 m road arms | replaced in V5 | the bars crossed the hull under the capsule and split the battery bays |
| V5 intermediate three-member hull torsion springs with 10 hull-floor anchor brackets | removed | could not be built: spring axis in the hull at Z 0.661 m against wheel centres at Z 0.220 m; the arm would have crossed the track top run |
| Bell-crank: short trailing arm, pushrod, bell-crank on a torque tube, horizontal coil-over on the beam top | rejected | of about 247 000 screened designs none met every rule: most failed the spring stress rule, and the closest spring designs failed the station-1 clearances (input lever into the band at the bump stop, torque tube and spring overlapping at full rebound) |
| Horstmann-type bogie: two interlinked arms per bogie with a horizontal spring nest between the crank tips | rejected | the coupled spring gives a both-wheel rate of about 1.5 to 1.6 x the single-wheel rate, so the 0.80 to 1.50 rate band cannot be met for single and paired wheel inputs together; the spring nests ran 1.5 to 2.5 x the shear limit, and the moving clearances (spring cups to brackets and bosses) failed |
| Elastomer torsion unit coaxial with the pivot (ROSTA-type rubber units) | not applied | inside the envelope the strongest catalogue combination gave 0.05 to 0.13 x the required wheel rate; with packaging ignored no combination met the rate band because the catalogue torque curves are strongly progressive; rubber damping, creep (3 to 5 deg permanent set) and temperature stiffening were also open |
| Coil-over along the arm (design A of the margins model) | superseded | built on the 470 kg chassis lump; at the real loads (gross about 3.9 t and more) none of the 8 study geometries kept the 15 mm moving clearance |
| Coil-over design B with lug, saddle, upper bracket, spherical bearings, internal bump stop | adopted | meets every rule at the converged loads (section 3.14); re-searched at each mass-spiral pass |

### 3.2 Design rules and loads

| Rule | Value | Source (`chassis.suspension.rules` unless stated) |
|---|---|---|
| Wheel rate | static-deflection rule: k_w = max(peak static wheel, baseline and variant) / (0.25 - 0.15 m), rounded up to 0.01 N/mm: 48.26 N/mm (peak static wheel 4825.8 N). It replaces the fixed V5 rate of 37.77 N/mm, which at the real loads would have given more than 0.25 m of travel | `spec.json` `wheel_rate_rule` |
| Total travel | static deflection of the peak wheel + 0.15 m bump = 0.250 m (governing: baseline); zero spring preload at full rebound | `travel` |
| Tangent wheel rate over the travel | 0.80 / 1.50 x the published rate | `rate_band` |
| Arm angle | <= 35 deg either side of horizontal over the travel | `angle_max_deg` |
| Spring stress | Wahl-corrected shear at the bump stop tau_k <= 0.95 x 0.65 Rm = 1049.75 MPa (rule 0.65 Rm = 1105 MPa; Rm 1700 MPa for 54SiCr6, APPROXIMATE; preset, shot-peened) | `tau_design_frac`, `spring` |
| Spring fatigue | not covered by the static rule; spring fatigue test (doc 10) | `spring.fatigue` |
| Solid length | margin >= 10.0 %; EN 13906-1 buckling with nu = 1.0 (both eyes on spherical bearings, ASSUMED) checked against the deflection to the stop and to 3 g | `spring` |
| Coil-over class | stroke <= 150 mm, eye-to-eye <= 500 mm (long-travel motorcycle / ATV class, ASSUMED) | `damper.class_` |
| Static load | spring wheel force at the peak wheel's static position within 2 % of the static load | `geometry.static_force_rule` |
| Band clearance | every part >= 35 mm from the band over the travel (rebound to bump stop) | `clear_band_m` |
| Moving clearance | moving parts >= 15 mm from each other and from fixed parts | `clear_move_m` |
| Fixed-to-fixed | non-joined fixed parts >= 10 mm apart (ASSUMED assembly / weld-access rule) | `clearances.rule_fixed_basis` |
| Joints | eye-to-plate axial gap 5 mm each side | `joint_axial_gap_mm` |
| Members | utilisation <= 0.8 (fy / 1.5); pivot bushing <= 0.75 | `util_max`, `bush_util_max` |
| Damping | damping ratio 0.3 at the hull bounce frequency | `damper.zeta` |

Loads (`chassis.suspension.loads`, `travel`): mean wheel 4549.9 N; peak static wheel 4825.8 N (baseline, station 1) and 4804.6 N (265 kg variant, station 1); 3 g design load 14477.4 N. Mean static deflection 94.3 mm; hull bounce 1.623 Hz (`suspension.hull_bounce_basis`: sqrt(10 k_w / gross) / 2 pi, unsprung mass not separated).

### 3.3 Track loop, sprocket/idler raise and idler position

| Item (`chassis.suspension.track_loop`) | Value |
|---|---|
| Road-wheel envelope radius (bare wheel + band) | 0.220 m (0.180 + 0.040 m) |
| Wheel centre z: full rebound / ride / bump stop / 3 g | 0.1257 / 0.2200 / 0.3757 / 0.3907 m |
| Sprocket/idler raise above the road-wheel centre line | 0.220 m (wheel-clearance rule alone: 0.200 m; V5 CAD loop: 0.060 m) |
| Sprocket and idler centres | sprocket x -1.886 m, idler x +2.006 m, z 0.440 m |
| Top run, inner / outer face | z 0.620 / 0.660 m |
| Wheel top to top-run inner face at the bump stop | 64.3 mm (rule >= 35 mm) |
| Top-run outer face to the cage bottom frame (z 0.700 m) | 38.0 mm |
| Band under the wheel at the bump stop | z 0.1957 m |

Raise rule: the wheel-clearance rule gives a lower bound; the published raise is the smallest 10 mm step at or above it at which a compliant suspension station exists (`selection.search.rule`; step record in `selection.search.raise_steps`). In the FINAL ENGINEERING PASS a station was also found at 0.21 m; it was heavier and left smaller ground-pressure, band and idler margins, so the 0.22 m raise was kept (`selection.search.final_engineering_pass`).

Idler forward offset: the station-1 upper-bracket post clashed with the idler axle boss in the CAD. A handed station-1 bracket was checked and is not feasible, so the idler moved forward by 120 mm (the sprocket stays). Idler rule (`idler_rule`): every station-1 fixed part at least 10 mm from the idler boss ring and stub axle in side view: 43.3 mm at the adopted offset (st1 ub_post / idler boss_ring). The front track end moves forward with the idler.

**FM-CHS-022** (V5 final, re-baseline) The sprocket and idler of each track module shall be raised 0.22 m above the road-wheel centre line and the idler shall stand 120 mm further forward than the sprocket offset, so that at the bump stop the road wheel stays at least 35 mm below the top-run inner face and every station-1 fixed part stays at least 10 mm from the idler boss. CALCULATED (`track_loop`, `idler_rule`): 64.3 mm; 43.3 mm. Track tension change over the wheel travel is not calculated (OPEN).

### 3.4 Geometry per station (CAD input)

All ten stations are identical (both tracks); only x changes. Frame: x from the capsule centre (+ forward), z from the ground at the ride position (mean static load, hull level), m (`chassis.suspension.stations`, `stations_basis`).

| Station | Wheel ride | Wheel rebound | Wheel bump stop | Pivot | Lower eye ride | Lower eye bump stop | Upper eye |
|---|---|---|---|---|---|---|---|
| 1 (front) | 1.4500 / 0.2200 | 1.4932 / 0.1257 | 1.4420 / 0.3757 | 1.7817 / 0.3150 | 1.4260 / 0.3665 | 1.4850 / 0.5179 | 1.7473 / 0.5045 |
| 2 | 0.7250 / 0.2200 | 0.7682 / 0.1257 | 0.7170 / 0.3757 | 1.0567 / 0.3150 | 0.7010 / 0.3665 | 0.7600 / 0.5179 | 1.0223 / 0.5045 |
| 3 | 0.0000 / 0.2200 | 0.0432 / 0.1257 | -0.0080 / 0.3757 | 0.3317 / 0.3150 | -0.0240 / 0.3665 | 0.0350 / 0.5179 | 0.2973 / 0.5045 |
| 4 | -0.7250 / 0.2200 | -0.6818 / 0.1257 | -0.7330 / 0.3757 | -0.3933 / 0.3150 | -0.7490 / 0.3665 | -0.6900 / 0.5179 | -0.4277 / 0.5045 |
| 5 (rear) | -1.4500 / 0.2200 | -1.4068 / 0.1257 | -1.4580 / 0.3757 | -1.1183 / 0.3150 | -1.4740 / 0.3665 | -1.4150 / 0.5179 | -1.1527 / 0.5045 |

Geometry (`chassis.suspension.geometry`): arm length 0.345 m (pivot to wheel centre); pivot z 0.315 m (ramp-rule height 0.315 m), 0.3317 m ahead of the wheel at ride; lower eye on the lug at 0.950 L along the arm and 147.5 mm above the arm axis (0.3277 m from the pivot); upper eye at (-0.0343 / +0.1895) m from the pivot (z 0.5045 m); coil-over axis 52.5 / 67.6 / 92.9 deg from vertical at rebound / static / bump stop, i.e. lying along and above the arm. Coil-over eye-to-eye 0.4041 m at full rebound, 0.2627 m at the bump stop, 0.2544 m at 3 g (stroke used 141.4 mm of 150).

### 3.5 Wheel path

Arm angle + = wheel below the pivot. Coil-over length is eye to eye; spring compression is from full rebound, where the spring force is zero. Wheel rate is the tangent rate at that position (`chassis.suspension.wheel_path`).

| Position | Wheel z (m) | Arm angle (deg) | Coil-over (m) | Spring compression (mm) | Motion ratio | Spring force (N) | Wheel force (N) | Wheel rate (N/mm) | Wheel top to top run (mm) | Beam underside to band (mm) |
|---|---|---|---|---|---|---|---|---|---|---|
| Full rebound (free) | 0.1257 | +33.27 | 0.4041 | 0.0 | 0.5937 | 0.0 | 0.0 | 53.27 | 314.3 | 289.3 |
| Ride (CAD, mean load) | 0.2200 | +15.98 | 0.3497 | 54.4 | 0.5659 | 8219.7 | 4651.6 | 47.21 | 220.0 | 195.0 |
| Static, baseline peak wheel | 0.2257 | +15.00 | 0.3465 | 57.6 | 0.5651 | 8708.2 | 4921.2 | 47.10 | 214.3 | 189.3 |
| Static, variant peak wheel | 0.2253 | +15.07 | 0.3467 | 57.4 | 0.5652 | 8670.7 | 4900.5 | 47.11 | 214.7 | 189.7 |
| Bump stop | 0.3757 | -10.14 | 0.2627 | 141.4 | 0.5522 | 21373.6 | 11801.8 | 42.78 | 64.3 | 39.3 |
| 3 g (15 mm into the bumper; overload, information) | 0.3907 | -12.68 | 0.2544 | 149.7 | 0.5495 | 22622.3 | 12430.4 | 40.93 | 49.3 | 24.3 |

The tangent wheel rate stays within 0.887 / 1.103 x the published rate over the travel (band 0.80 / 1.50). Motion ratio 0.5651 at static (0.5522 / 0.5937 over the travel). The arm swings from +33.27 deg (rebound) to -10.14 deg (bump stop), limit 35 deg. Spring force at the peak static position / static load: 1.0198 (rule within 2 %).

### 3.6 Coil-over spring (EN 13906-1)

Spring per station (`chassis.suspension.spring`): 54SiCr6, EN 13906-1, closed and ground ends (n_t = n + 2), shot-peened, preset (ASSUMED).

| Quantity | Value |
|---|---|
| Wire d / mean coil D / OD / ID | 19.5 / 114.0 / 133.5 / 94.5 mm |
| Spring index w / Wahl factor | 5.846 / 1.2453 |
| Active / total coils | 6.34 / 8.34 |
| Rate (G d^4 / 8 D^3 n) | 151.05 N/mm (required k_w / MR^2: 151.12 N/mm) |
| Force at the bump stop | 21373.6 N |
| Corrected shear tau_k at the bump stop / at 3 g | 1042.0 / 1102.9 MPa |
| Utilisation of the design limit 1049.75 MPa / of the 0.65 Rm rule | 0.9927 / 0.9430 |
| Free length L0 / length at the bump stop / at 3 g / solid length L_c | 334.1 / 192.7 / 184.4 / 162.6 mm (solid margin 18.5 %; S_a,dyn 28.1 mm) |
| Buckling (EN 13906-1 9.3, nu 1.0) | buckling deflection s_K 151.4 mm against 141.4 mm to the stop and 149.7 mm to 3 g: OK (buckling-resistant in itself: no; the spherical eyes and the damper body guide it) |
| Surge | 84.2 Hz, above the 41.7 Hz track-pitch excitation at cruise |
| Mass | 7.002 kg each |

The selection runs the spring close to its design limit (utilisation 0.9927). Rm 1700 MPa is approximate (EN 10089 / EN 13906-1) and shall be confirmed by the supplier's wire certificate for d 19.5 mm. The 3 g state is an overload with the wheel 8.3 mm into the bumper; tau_k there is reported, not ruled.

**FM-CHS-002** (V5 final, re-baseline) Each road wheel shall be sprung by a coil-over spring-damper lying along and above a trailing arm inside the track module, with the wheel rate set by the static-deflection rule (48.26 N/mm) and a tangent wheel rate of 0.80 to 1.50 x that value over the whole travel; total travel 0.250 m (static deflection of the most loaded wheel plus 0.150 m bump), zero preload at full rebound. Spring: 54SiCr6, closed and ground ends, preset and shot-peened, d 19.5 mm, D 114.0 mm, 6.34 active coils, Wahl-corrected shear at the bump stop <= 1049.75 MPa, solid margin >= 10 %, EN 13906-1 buckling deflection beyond the 3 g deflection, surge above the track-pitch excitation at cruise; the same unit at every station. CALCULATED (`chassis.suspension`; doc 15): tau_k 1042.0 MPa, rate ratio 0.887 / 1.103, solid margin 18.5 %, surge 84.2 Hz. Spring fatigue and wheel hop are not calculated (OPEN; fatigue by test, doc 10).

### 3.7 Damper and internal bump stop

`chassis.suspension.damper`: long-travel motorcycle / ATV coil-over damper, ASSUMED (stroke <= 150 mm, eye-to-eye <= 500 mm); 2.5 kg each. No part is selected.

| Quantity | Value |
|---|---|
| Damping ratio | 0.3 at the hull bounce frequency 1.623 Hz |
| Sprung mass per wheel (gross / 10, unsprung mass not separated) | 463.8 kg |
| Wheel damping c_wheel = 2 zeta sqrt(k_w m_s) | 2838.6 N s/m |
| Damper damping c_wheel / MR^2 (linear, static MR) | 8888.7 N s/m; 4444 N at 0.5 m/s |

Bump stop (`chassis.suspension.bump_stop`): internal jounce bumper (MCU) on the damper shaft, inside the spring; free height 14 mm, D 50 / bore 22 mm, engages at the bump stop; at 3 g compressed 8.3 mm (strain 0.590, stress 2.35 MPa; MCU data ASSUMED), bumper force 3725 N, coil-over force 26348 N (within the design eye force: yes); fits inside the spring ID 94.5 mm: yes; damper body length 168.7 mm against the stroke to 3 g 149.7 mm: yes; 0.0611 kg. An external pad over the arm was rejected: the spring sweeps that space near rebound.

**FM-CHS-024** (V5 final, re-baseline) Each coil-over shall carry a damper of the long-travel motorcycle / ATV class (stroke used 141.4 mm of at most 150 mm) with a linear-equivalent damping coefficient of about 8889 N s/m for a damping ratio of about 0.3, and an internal jounce bumper on the damper shaft that engages at the bump stop. CALCULATED (sizing), DESIGN INTENT (part); the bump/rebound valving split is not specified and the damper is characterised by test (doc 10); the coil-over supplier shall confirm the eye bearings, body length and bumper. Damper seals shall be rated for the 600 mm ford (section 11.5).

### 3.8 Eye pins, spherical bearings and joint gaps

`chassis.suspension.eye_pins_bearings`: both coil-over eyes carry an SKF GE 17 ES spherical plain bearing (d 17, D 30, B 14 mm, C 21.2 kN, C0 106 kN, tilt 10 deg; source: SKF spherical plain bearings catalogue, GE..ES table). Design eye force 32060 N: static safety s0 = C0 / P0 = 3.31 (rule C0 / P0 >= 2 (ASSUMED)); life: NOT computed (P/C 1.51 at the design eye force). Pins 42CrMo4 d 17 mm, checked at the bearing bore with the real plate thickness and gap (EN 1993-1-8 Table 3.10): lower combined 0.784, upper combined 0.701 (<= 0.8; pins OK: yes).

Joint gaps: eye-to-plate axial gap 5 mm nominal each side; tolerances plate position (weld) +/-2.0 mm, bought-in eye width +/-0.5 mm, axial float 0.5 mm: worst case 2.0 mm, RSS 2.88 mm (both > 0). These are the tolerances for doc 11.

### 3.9 Trailing arm, lug and saddle

| Part | Design | Check |
|---|---|---|
| Arm (`arm`) | S355 CHS 101.6 x 5.0, 0.345 m pivot to wheel; lateral offset to the wheel centre plane 199.5 mm | 3 g load 14477 N: M 4995 N m, T 2888 N m, von Mises 159.9 MPa, utilisation 0.676 (coil-over reaction not credited) |
| Lug (`lug`) | 2 S355 plates t 20 mm, root 50 mm along the arm, height 96.7 mm, on the saddle | plate 0.786; weld a 10 mm 0.687 |
| Saddle / doubler (`saddle`) | S355 half-shell 180 deg, t 12 x 120 mm along the arm, 2.017 kg | lug on saddle 0.118, lug-base punching 0.759, saddle on tube 0.595, tube punching 0.720; bare tube without the saddle 1.82: the saddle is required |

The CHS joint formulas (EN 1993-1-8 chapter 7, longitudinal plate, chord plastification and punching, with the saddle as a CIDECT collar plate) are implemented as written in the model; they must be checked against the standard text (OPEN). A thick saddle welded to a thin-wall tube needs a weld-procedure qualification (doc 11).

### 3.10 Upper bracket and clevis web

`upper_bracket`: two S355 clevis plates t 15 mm (util 0.762) on an SHS 80 x 5 outrigger along y (util 0.713; the outrigger is sized with its real axis-aligned section until it clears the eye by 15 mm: 15.4 mm), on an RHS 120 x 80 x 6.3 post 220.5 mm high on the beam top (util 0.778, beam side-wall joint 0.463, fillet a 3 mm 0.765); 5.904 kg. The post is checked with its 3D actions (axial force, two bending moments and torsion; von Mises on the thin-walled section). Clevis web (`clevis_web`): t 10 mm from the beam outer web to the pivot clevis plate, up to the beam top, welded to the post where they overlap; 0.540 kg.

### 3.11 Pivot and frame beam

Pivot (`pivot`): 22 mm 42CrMo4 pin in double shear between the beam outer web and the clevis plate, the arm boss on two steel-backed PTFE bushings (l/d 1.5). Design load 39202 N (3 g peak wheel + spring force at 3 g + bump-stop share (scalar sum, conservative)). Utilisations: pin shear 0.119, bending 0.486, combined 0.500, bushing pressure 0.675 (limit 0.75), beam web bearing 0.327.

Frame beam (`beam`): RHS 80x120x5 S355 along each track module, z 0.235 to 0.355 m; underside 39.3 mm above the band at the bump stop; local check at a pivot (frame beam catalogue RHS 80 x {120, 140, 160} x 5: smallest with the pivot edge distance; local check at the pivot (R at mid-span of a wheel pitch, simply supported, ASSUMED module mounts); in the chassis frame_beams line): utilisation 0.480 at a pivot reaction of 39202 N. The main beam runs between the end wheels at the bump stop; 8 mm extension side plates carry the idler and sprocket axle boss rings (`chassis.beam`, outline in `ext_outline_*`).

**FM-CHS-023** (V5 final, re-baseline) Each road wheel shall be carried by an S355 CHS 101.6 x 5.0 trailing arm of 0.345 m with a welded saddle and lug, on a 22 mm 42CrMo4 pin in double shear in two steel-backed PTFE bushings, on an RHS 80x120x5 S355 frame beam; the upper coil-over bracket shall be a clevis-plate / SHS outrigger / RHS post assembly on the beam top. Every member and weld at utilisation <= 0.8 under 3 g on the peak wheel, bushing pressure <= 0.75 x 40 MPa, arm angle within 35 deg. CALCULATED (`arm`, `lug`, `saddle`, `upper_bracket`, `pivot`, `beam`): arm 0.676, lug 0.786, saddle on tube 0.595, post 0.778, bushing 0.675. Fatigue of the arm, lug, saddle and welds is not checked (OPEN; test, doc 10).

### 3.12 Lateral stack

Track-local y measured outboard from the band inner (hull-side) edge at |Y| 0.535 m (`chassis.suspension.lateral`):

| Element | Track-local y (mm) |
|---|---|
| Frame beam | 10.0 / 90.0 |
| Arm boss | 95.0 / 161.0 |
| Arm plane (centre) | 170.0 |
| Coil-over plane | 105.0 / 240.0 (centre 172.5) |
| Lug plates | 132.5 / 152.5 and 192.5 / 212.5 |
| Upper clevis plates | 137.5 / 207.5 |
| Road wheel, sprocket and idler plane | 270.0 / 469.0 (wheel 199 mm wide; the band extends 101 mm outboard of the wheel) |

Arm offset to the wheel centre plane 199.5 mm. The beam, arm and coil-over pass beside the wheels, sprocket and idler. Wheel width rule (ASSUMED): 150 mm x w / 0.43 m, so that the wheel covers the same band fraction as in V5; wheel-to-band coverage and the transverse band stiffness are ASSUMED.

### 3.13 Clearances

From the model's side-view clearance model with the real parts (13 travel states plus 3 g, neighbours at rebound, ride and stop; `chassis.suspension.clearances`), confirmed in 3D by `build_cad.py --verify` (`cad/README.md` section 7):

| Clearance | Value | Rule |
|---|---|---|
| Any part to the band, over the travel | 35.8 mm (st1 clevis_web) | >= 35 mm |
| Moving parts | 15.0 mm (st1 spring/ub_eye z0.230) | >= 15 mm |
| Fixed to fixed (non-joined) | 18.5 mm (st1 arm_boss/st1 ub_post) | >= 10 mm |
| Wheel top to the top run at the bump stop | 64.3 mm | >= 35 mm |
| 3 g overload: moving parts / fixed frame parts to the band (information, not a rule) | 25.8 / 24.2 mm; contact: no | - |

Closest moving pairs: lug/spring 15.0 mm, spring/ub_eye 15.0 mm, lug_body/spring 15.1 mm, eye_up/ub_outrigger 15.3 mm. The selection is a lightest compliant design, so several clearances sit at their rule by construction; any input change re-opens the selection (structural.py asserts it). Parts on one pin are not under the 15 mm side-view rule: they are separated laterally by the 5 mm eye gaps (section 3.8).

### 3.14 Selection and masses

Selection (`chassis.suspension.selection.search`): raise: the smallest 10 mm step at or above the wheel-rule raise at which a compliant station exists; station: the lightest compliant key (L, f, e, alpha, dz) and spring (d, D) at the converged loads; idler offset held at 0.12 m during the search. Method: per key: every admissible spring (d, D) over the 0.30..0.50 m coil-over range, every zero-preload root bisected, roots in spring-mass order: parts, clearances (35 band / 15 moving / 10 fixed, saddle and coil-over ends in the shapes, 5 mm eye gaps), additions; all passing roots kept. Selected key: arm L 0.345 m, mount fraction f 0.950, lug height e 0.1475 m, coil-over angle alpha 52.50 deg at rebound, pivot step dz 0.00 m; spring 19.5 x 114.0 mm. The search scripts ran outside the model chain and are not re-run by it; the record is in `selection.search`.

| Item per station (`mass.station_parts_kg`) | kg |
|---|---|
| Arm tube and boss | 4.657 |
| Arm fittings (ASSUMED allowance) | 1.500 |
| Lug | 1.398 |
| Saddle | 2.017 |
| Spring | 7.002 |
| Damper (ASSUMED class) | 2.500 |
| Eye pins | 0.339 |
| Spherical bearings | 0.100 |
| Pivot pin and clevis plate | 0.834 |
| Upper bracket | 5.904 |
| Clevis web | 0.540 |
| Station | 26.791 (10 stations 267.90 kg; bump stops 0.611 kg) |

Masses follow the drawn CAD geometry for the arm, lug, clevis plates and extensions (`mass.mass_basis_cad`); the CAD mass gate checks every row within 5 % (`cad/README.md` section 7).

### 3.15 Margins (suspension)

| Item | Value | Limit |
|---|---|---|
| Spring tau_k at the bump stop | 1042.0 MPa | 1049.75 MPa (utilisation 0.9927) |
| Moving clearance | 15.0 mm | 15 mm |
| Band clearance | 35.8 mm | 35 mm |
| Static-load ratio | 1.0198 | 1 +/- 0.02 |
| Arm angle at rebound | 33.27 deg | 35 deg |
| Arm utilisation | 0.676 | 0.8 |
| Eye pin, lower, combined | 0.784 | 0.8 |
| Upper-bracket post | 0.778 | 0.8 |
| Lug | 0.786 | 0.8 |
| Saddle on tube | 0.595 | 0.8 |
| Bushing pressure | 0.675 | 0.75 |
| Solid margin | 18.5 % | 10 % |

**FM-CHS-018** (V5 intermediate, hull-floor spring anchor brackets): WITHDRAWN with the torsion springs (section 3.1).

## 3a Wheel end: road wheel, hub bearings, spindle

Road wheel (`chassis.road_wheel`): no catalogue mass for a light track road wheel or a press-on tyre was found, so the mass is CALCULATED: A356-T6 hub (rim, web and boss proportions ASSUMED) 6.026 kg plus a press-on tyre 17.965 kg (rubber 10.191 kg at 1150 kg/m^3 ASSUMED, steel base band 7.774 kg, 6 mm ASSUMED), D 360 x 199 mm: 23.991 kg. Load capacity CATALOG: Camso 14x5x10 press-on tyre, 795 kg at 25 km/h for 127 mm width (Camso press-on tyre databook; the column assignment was read from an extracted table and is to be confirmed on the PDF), scaled linearly with width (ASSUMED): 1245.7 kg.

| Wheel-end check (`spec.json` `wheel_end`) | Value | Limit |
|---|---|---|
| Tyre: peak static wheel / capacity at 25 km/h | 491.9 / 1245.7 kg, utilisation 0.395 | 1.0 (catalogue rolling capacity vs peak static wheel load; the 3 g case is a shock load the tyre rating does not cover (not checked)) |
| Bearings 2 x SKF 32009 X (C 67 kN, C0 80 kN), spread 179 mm: static safety at 3 g | s0 6.89 | >= 2.0 (ASSUMED) |
| Bearing rating life at the running load | L10 3.98e+07 km | >= 10000 km (ASSUMED) |
| Spindle d 45 mm 42CrMo4, lever 148.7 mm, 3 g | 240.6 MPa, utilisation 0.694 | 346.7 MPa |

Bearing basis: two bearings at the hub faces (spread = wheel width - T); vertical load shared equally, lateral force (ASSUMED 0.30 x vertical at 3 g, 0.10 running) at the tyre contact radius gives a radial couple over the spread; P0 = max(Fr, 0.5 Fr + Y0 Fa); P = Fr (Fa/Fr <= e) else 0.4 Fr + Y Fa; L10 = (C/P)^(10/3) x 10^6 rev x pi D; e, Y, Y0 ASSUMED. The e, Y and Y0 factors and the lateral fractions (0.30 x vertical at 3 g, 0.10 running) are ASSUMED; one source lists C 71.7 kN for the bearing, the lower 67 kN is used. The road-wheel load test of doc 10 verifies the wheel.

**FM-CHS-003** (V5 final, re-baseline) Road wheels, arms, spindles and wheel bearings shall be rated for 3 g vertical on the most loaded wheel. CALCULATED: 3 g design load 14477 N on the peak static wheel 4826 N (`wheel_end`); tyre rolling capacity utilisation 0.395 at the static peak; bearings s0 6.89; spindle 0.694; arm section 3.9. The 3 g shock on the press-on tyre is not covered by the tyre rating, and the 2 g lateral case is not calculated for the arm, pivot or wheel (OPEN).

## 3b Mass distribution and road-wheel loads

The model places every BOM mass at a fore-aft position and computes the centre of gravity and the static road-wheel loads (`spec.json` `mass_distribution`). Axis: x in m, + forward, origin at the capsule centre; the lateral CG is ASSUMED on the centreline for the wheel loads (the stability block of section 3d uses an itemised lateral and vertical position).

| Mass item (off the capsule centre) | kg | x (m) | Moment (kg m) |
|---|---|---|---|
| Genset (front module) | 270.75 | +1.961 | +530.94 |
| Genset adapter flats | 8.0 | +1.961 | +15.69 |
| Fuel system and fuel | 33.0 | +1.461 | +48.21 |
| Winch | 35.0 | +2.050 | +71.75 |
| Winch cradle | 26.3 | +2.050 | +53.91 |
| Cooling kit | 14.0 | +1.900 | +26.60 |
| Front-module FPV net cover | 10.0 | +1.980 | +19.80 |
| Front-module guard and deck | 56.4 | +1.960 | +110.54 |
| Drive motors (at the rear sprockets) | 80.0 | -1.886 | -150.88 |
| Battery, rear bay (58 of 108 cells) | 154.67 | -1.616 | -249.94 |
| Rear battery bay box | 65.6 | -1.616 | -106.01 |
| Electronics (incl. fibre bobbin) | 60.0 | -1.600 | -96.00 |
| Cage rear loading gate | 7.7 | -1.680 | -12.94 |
| Rear bay standoff hood (on the gate) | 27.8 | -2.079 | -57.80 |
| All other items (chassis, under-floor battery, mud kit, capsule, stiffeners, fit-out, cage, threat warning, mast kit, payload, margin) | | 0 | 0 |
| Total | 4638.0 | | +203.89 |

Centre of gravity x_cg = +0.0440 m, 1.52 % of the contact length. Wheel loads, rigid hull on equal-rate springs (rigid hull on equal-rate springs: F_i = W/n + W x_cg x_i / sum x_j^2, W = weight per side):

| Station (1 = front) | x (m) | Load (N) | Load (kg) | Static deflection (mm) |
|---|---|---|---|---|
| 1 | +1.450 | 4825.8 | 491.9 | 99.99 |
| 2 | +0.725 | 4687.8 | 477.9 | 97.14 |
| 3 | +0.000 | 4549.9 | 463.8 | 94.28 |
| 4 | -0.725 | 4411.9 | 449.7 | 91.42 |
| 5 | -1.450 | 4274.0 | 435.7 | 88.56 |

Front wheel over mean 1.0606; no wheel lifts off: yes. Static pitch 0.226 deg (atan((delta_front - delta_rear) / (x_front - x_rear)), + = nose down). Local ground pressure (APPROXIMATION, `local_pressure_basis`): peak 14.60 kPa under the front wheel, minimum 12.93 kPa; the 15 kPa limit applies to the mean.

## 3c Catalogue-class fallback genset variant (265 kg)

The procurement risk on the ASSUMED baseline genset (28.5 kW, 270.75 kg, section 10) is covered by a variant with a catalogue-class fallback set (265 kg, lighter than the baseline genset; not an upper bound): 265 kg, 17.9 kW (for example Fischer Panda AGT-DC 18000, which fits the 870 x 540 x 675 mm envelope), at the same x, on the same stations and wheel rate (`variants.genset_265kg_variant`, `variant_suspension`):

| Quantity | Baseline | Variant | Limit / rule |
|---|---|---|---|
| Gross mass | 4638 kg | 4632 kg | - |
| Nominal ground pressure / margin | 13.8 kPa / 8.25 % | 13.7 kPa / 8.37 % | <= 15 kPa (8 % target on the baseline only) |
| x_cg | +0.0440 m | +0.0416 m | - |
| Peak wheel / no lift-off | 491.9 kg / yes | 489.8 kg / yes | no lift-off |
| MMP | 47.9 kPa | 47.9 kPa | <= 50 kPa |
| Arm angle at the bump stop | -10.14 deg | -10.06 deg | <= 35 deg |
| Spring tau_k at the bump stop | 1042.0 MPa | 1040.3 MPa | <= 1049.75 MPa |
| Battery (cell / margin / contingency range) | 125 Ah / 4.58 % / 41.6 km | 125 Ah / 4.71 % / 41.6 km | >= 3 % (baseline), >= 0 (variant, packaging-limited) / >= 40 km |

**FM-CHS-019** (V5 final) With the 265 kg / 17.9 kW genset variant the vehicle shall stay within 15 kPa nominal ground pressure, the 35 deg arm angle, the spring stress design limit and no wheel lift-off on the baseline stations. CALCULATED (`variants`, `variant_suspension`). The 8 % ground-pressure target applies to the baseline only. The variant's power and its operating limit (cooling kit shed, firm-field speed limit) are in doc 04.

## 3d CG height and static stability

CG height is computed from an itemised z for every BOM line (the chassis by its lines; basis per item in `structural.json` `stability`; partly ASSUMED). Static tipping includes the body roll and pitch on the suspension (published wheel rate, small angle, rigid tracks). Requirement (FM-SYS-150, doc 01): 30 % side slope and 60 % longitudinal grade without tipping, from MIL-DTL-62013E(AT) para 3.5.15 (US Army full-tracked carriers M548A1 / M730A1), ASSUMED applicable; those are operating requirements, used here as static tipping checks. The 35 % climbing requirement FM-SYS-004 is unchanged.

| Quantity (`stability`) | Mast stowed | Mast deployed |
|---|---|---|
| Mass / CG x / CG y / CG height | 4638 kg / +0.0680 / +0.0007 / 0.8473 m | 4638 kg / +0.0680 / +0.0007 / 0.8564 m |
| Static stability factor (C/2) / h, track centreline / outer edge | 0.968 / 1.304 | 0.958 / 1.290 |
| Side-slope tipping incl. body roll (roll stiffness 324.5 kN m/rad), track centreline / outer edge | 41.28 / 50.19 deg | 40.94 / 49.85 deg |
| Requirement 30 % side slope (16.70 deg): tan at tipping / 0.30 | 1.927; OK | 1.891; OK |
| 60 % grade (30.96 deg): tipping climbing / descending | 59.83 / 57.37 deg; tan ratio 1.603; OK | 59.55 / 57.07 deg; tan ratio 1.573; OK |

Not covered (`stability.not_covered`): dynamic rollover, soft-soil sinkage, payload shift, track-edge compliance; item z positions partly ASSUMED (per item). The stability tilt test of doc 10 verifies the CG height.

## 4 Road wheel loads

See FM-CHS-003 (section 3a). For reference (`chassis.track`): 3 g rating 14.5 kN on the most loaded wheel (491.9 kg static); the mean-wheel figure (13.6 kN) is not a rating basis.

## 5 Tractive effort and track tension

| Quantity (`chassis.track`) | Value |
|---|---|
| Total tractive effort for 35 % grade in mud (rolling 0.18) | 22761 N |
| Traction limit per track, mu 0.8 | 18200 N |
| Motor limit per track at creep 5 km/h | 12522 N |
| Design tractive effort per track (lower of the two) | 12522 N |
| Static track pretension (50 % of design tractive) | 6261 N (13.8 % of GVW) |

**FM-CHS-004** Each track shall be pretensioned to 6261 N by a greased hydraulic idler tensioner, checked by sag of the top run; the tensioner shall vent before the track or sprocket sees more than 2 x design tractive effort. CALCULATED (`chassis.track`). The tensioner is a mass placeholder (ASSUMED 2 x 10 kg), not designed. The rubber-band track supplier's minimum tension and sprocket pitch (100 mm) shall govern once a part is selected. The change of track path length over the wheel travel with the raised top run is not calculated (OPEN).

## 6 Ground pressure, obstacle, approach and departure

Nominal ground pressure 13.8 kPa (4638 kg over 2 x 0.57 x 2.90 m) meets the 15 kPa limit with a 8.25 % margin (FM-CHS-010); the Rowland MMP of 47.9 kPa (section 11.1) is the better soft-soil indicator. L/C = 1.768, inside the 1.2 to 1.8 band; the longer contact increases the skid-steer turning resistance (DESIGN INTENT, turning test in doc 10).

Approach angle (`vehicle.approach_angle_deg`, `approach_angle_points_deg`): the smallest angle over the front body points, each tangent to the idler envelope: front tow-lug tip underside 52.01 deg, deck front-bottom edge 56.18 deg; published 52.0 deg (the front tow lugs govern since the idler moved forward and up). Departure angle (`departure_angle_*`): the smallest tangent over the wheel-5 band envelope to the track rear run (common tangent to the sprocket envelope) or to any body point behind wheel 5: 26.8 deg, governed by the track rear run (wheel 5 to the sprocket envelope); body-limited 31.1 deg at the bay hood rear tongue bottom. Track runs: rear 26.8 deg, front 21.6 deg. These are angles of the real construction; the CAD measures them the same way (`cad/README.md` section 5). An earlier construct (pan keel / bay corner tangent to the sprocket, 29.9 deg) passed inside the wheel-5 envelope and was withdrawn. No approach- or departure-angle requirement exists.

| Capability | Value | Status |
|---|---|---|
| Vertical step | 400 mm (0.80 of ground clearance) | DESIGN INTENT |
| Trench | 800 mm (0.28 of contact length) | DESIGN INTENT |
| Grade 35 % | power 39.52 kW DC, 36.36 kW shaft of 40 kW shaft peak | CALCULATED (power), DESIGN INTENT (traction) |

**FM-CHS-005** The vehicle shall climb a 400 mm vertical step and cross an 800 mm trench at gross mass. DESIGN INTENT, qualified by an obstacle course test; no obstacle calculation verifies it.

## 7 Module-to-hull mounts and hull hard points

Each track module (frame beam, five stations, five road wheels, sprocket, idler, hub motor, tensioner, track and guard) is carried on 4 bolted mounts (8 in total; `structural.json` `chassis.module_mounts`), at x = +0.9562 / +0.2312 / -0.2318 / -0.9568 m in the free beam-top ranges between the stations' fixed parts. Each mount: RHS 60 / 80 / 5 riser on the frame-beam top (weld a 3 mm), a 5 mm plate box beside the band (35 mm from it at the bump stop), a 25 mm sloped seat under the hull V plate, 4 x M16 10.9 on a 50 x 80 mm pattern; 7.988 kg each.

Load cases per mount (equal share of 4, ASSUMED; `mm.basis`): V = 3 g x load per track; LAT = 2 g x gross on one module + 1 g (one module carries the full 2 g lateral (ASSUMED)); LONG = max(0.8 g braking x load per track, towing 2 W / 2) + 1 g. Per-mount forces (x, y, z, N): V 0 / 0 / 17062, LAT 0 / 22749 / 5687, LONG 11375 / 0 / 5687.

| Mount check (`module_mounts.design.utils`) | Utilisation |
|---|---|
| Bolts | 0.430 |
| Bearing on the 6 mm V plate | 0.134 |
| Seat plate | 0.680 |
| Box | 0.619 |
| Riser top / base | 0.760 / 0.339 |
| Riser welds | 0.790 |
| Beam joint | 0.149 |
| Maximum | 0.790 (limit 0.8) |

Hull side of the mounts (design check D-49, doc 15). The FINAL ENGINEERING PASS showed that the 6 mm open V pan cannot carry the mount moments: a local Kirchhoff plate model of the V plate under the LAT case gave utilisations far above 1 without a doubler, and no doubler up to 30 mm closed it (the moment moves to the doubler edges), see `plate_fe.json` `module_mount_seats.reference_without_hard_points`: FAIL: the 6 mm V plate cannot carry the mount moments in local bending; doublers up to 30 mm do not close it (the moment moves to the doubler edges and corners). The knee fold that the local model takes as a support would itself need the side strip (80 x 6 mm, top edge free) to carry the knee reactions as a beam between the end plates: knee_strip_util. Closure needs a hull hard point at each mount (for example transverse web frames in the pan at the mount stations, or a closed longitudinal box at the knee), i.e. a hull pan structural design: owner decision. The owner decided on hull hard points: two knee boxes along the pan knees with bulkheads and tapped bolting blocks into which the mount bolts thread (`spec.json` `chassis.hull_hard_points`, chassis line 162.3 kg). Result of the local checks: the hard-point set passes (`plate_fe.json` `hull_hard_points`, `module_mount_seats`); D-49 is closed. Not covered (`module_mounts.not_covered`): hull V plate at the seats and the hull side of the bolts: HULL HARD POINTS (the bolts thread into tapped bolting blocks in the knee boxes), checked in plate_fe.json hull_hard_points and module_mount_seats (the bare-plate / doubler rows there are the FINAL PASS reference, which fails); the bearing / punching checks on the 6 mm V plate are kept as computed (the bolt now threads into the block, so punching under a nut no longer applies; bearing still does); bolt prying; the 12.9 deg seat slope (bolt group treated as horizontal); box side-plate shear and the box-to-seat welds (continuous fillets ASSUMED); fatigue.

**FM-CHS-006** (V5 final, re-baseline; replaces the generic 8-bolt interface) Each track module shall be carried on 4 bolted mounts (riser on the frame beam, plate box, sloped seat, 4 x M16 10.9 into the hull hard points) with every mount member, weld and bolt at utilisation <= 0.8 under the V, LAT and LONG cases, and the hull at the seats shall carry the mount actions. CALCULATED (`module_mounts`): 0.790; hull side: the hard-point local checks pass (`plate_fe.json` `hull_hard_points`); **D1 open: not met as drawn** (section 13 defects block: the hull end plates fail as the support of the knee-box ends; D2, the capsule-mount seats in the pan, is also open). The bolt count per mount is a design value; module swap time (FM-SYS-080, T-MNT-01) is not verified. The module-mount proof-load test of doc 10 verifies the mount.

## 8 V floor pan and blast rationale

The hull tub has a 200 mm deep V pan under the full capsule footprint, apex on the centreline, pan half-width 525 mm (10 mm inside the band inner edge), with the battery bays outboard of the V and at the rear and the genset in the front module ahead of the cage, so nothing but structure and the sealed battery bays sits between the ground and the capsule floor; the suspension is entirely in the track modules. The rationale is qualitative:

- The V deflects the blast product flow sideways rather than loading the floor normal to its surface.
- The 500 mm ground clearance increases standoff from a buried charge; blast load falls steeply with standoff.
- The tracks and track modules (with the whole suspension) take the under-track charge (mine level 2a) and are intended to detach rather than transmit load; the bolted module mounts are the intended separation plane (not analysed).
- The capsule is held on four shear mounts (FM-STR-006), so hull deformation is not transmitted directly into the capsule floor.
- The litter isolators (document 08) are not blast mitigation; a seat-type energy-absorbing stroke is not fitted.
- The belly plate under the pan is smooth with no pockets (section 11.4), which also removes mud traps.

**No mine-blast calculation exists for this vehicle.** No charge mass, standoff, impulse, hull velocity or floor deflection has been computed or simulated for the mine case. The SDOF screening of doc 17 does not cover it. The hull hard points of section 7 were sized for the mount loads only, not for blast. The statements above are design intent.

## 9 Mine claim matrix

| AEP-55 Vol.2 level | Threat | Status |
|---|---|---|
| 2a | 6 kg under track | DESIGN INTENT: sacrificial track module, 500 mm clearance. Test by AEP-55 Vol.2 with instrumented ATD on litter |
| 2b | 6 kg under centre | NOT CLAIMED |
| 3a | 8 kg under track | NOT CLAIMED |
| 3b | 8 kg under centre | NOT CLAIMED |

**FM-CHS-007** The vehicle shall be designed so that a 6 kg charge under one track (level 2a) does not breach the capsule and does not exceed AEP-55 Vol.2 injury criteria on a supine ATD. DESIGN INTENT; see document 08 for the supine-occupant caveat.

## 10 Rolling-resistance cases and power

Three terrain cases are carried through `calc.py`. The battery is sized by the generator-failure full mission on hard ground (doc 04 section 2.1). Powers are DC at the battery terminals (`performance.power_basis`); battery-only ranges include the hotel load at the HV side (897 W). Genset: 28.5 kW, 270.75 kg, sized by the genset rule (smallest 0.5 kW step from 20 kW with a firm-field balance of at least 1500 W at 15 km/h with the cooling kit; mass 9.5 kg/kW, ASSUMED linear; `genset_rule`). No catalogue set of this rating is known to fit the 870 x 540 x 675 mm envelope at this mass; the rating and mass are ASSUMED and such a set may not exist (doc 04).

| Case | c_r | Cruise power at 15 km/h (DC) | Genset balance, baseline set (genset-on hotel incl. cooling kit) | Battery-only range (no reserve, hotel included) |
|---|---|---|---|---|
| Hard (road, compacted track) | 0.05 | 11.85 kW | +13676 W | 45.8 km |
| Firm field (dry stubble, frozen ground) | 0.10 | 23.70 kW | +1826 W (+2478 W with the cooling kit off; minimum +1500 W: met) | 23.7 km |
| Mud (saturated chernozem, rasputitsa) | 0.18 | 42.66 kW | -17134 W | 13.4 km |

In mud the cruise demand exceeds the 40 kW combined peak / 20 kW combined continuous shaft rating of the motors (`mud_cruise_exceeds_motor_cont`: yes); sustained mud cruise is limited to about 7.6 km/h by the motors and to about 9.0 km/h by the genset alone (`mud_speed_*`). The motors were not re-sized in the re-baseline. With the genset on and the pack full, the mud deficit drains the pack in 2.27 h, about 34 km of continuous mud at 15 km/h. The rolling coefficients are assumed values; T-MOB-10 measures the mud value.

## 11 Soft-soil mobility (Ukrainian mud)

### 11.1 Mean maximum pressure and ground pressure

Rowland's Mean Maximum Pressure for a link track on rigid road wheels: MMP = 1.26 W / (2 n b sqrt(t d)) with W = 45.5 kN, n = 5 road wheels per track, b = 0.57 m, t = 0.10 m, d = 0.44 m: 47.9 kPa (`performance.mmp_kpa`). Rowland's bands: below 150 kPa good for soft soils, 150 to 200 kPa marginal, above 200 kPa firm ground only. MMP uses the mean wheel load and the full band width; it does not predict sinkage on saturated chernozem with a cone index below 200 kPa.

Nominal ground pressure W / (2 b L) = 13.8 kPa. Re-baseline history: the 0.43 x 2.60 m track of the V5 margins model rested on the 470 kg chassis lump; with the bottom-up chassis no contact length within L/C 1.80 met the target on that band, so the design rule of section 2a re-selected band width and contact.

**FM-CHS-010** MMP at gross mass shall not exceed 50 kPa and nominal ground pressure shall not exceed 15 kPa with at least 3 % margin; with the baseline genset the margin shall be at least 8 %. CALCULATED and verified by the weigh-off of FM-MFG-027: MMP 47.9 kPa; nominal ground pressure 13.8 kPa, margin 8.25 %; mass headroom to the 8 % target 12.4 kg (`ground_pressure_mass_headroom_to_target_kg`).

### 11.2 Rolling resistance and traction in mud

Traction in mud is governed by the shear strength of the soil, not by the rubber-to-ground mu of 0.8 assumed in section 5; a saturated loam with cone index 150 to 300 kPa typically delivers a drawbar coefficient of 0.3 to 0.5 for an aggressive track, which is enough for level going (`mobility.mud_drawbar_margin_n` 16854 N) but not for the 35 % grade combined with the mud coefficient. The grade requirement of FM-SYS-004 is claimed on firm ground; in mud the vehicle chooses the route (section 11.7).

**FM-CHS-011** The traction-limited drawbar on level saturated soil (cone index 150 kPa, measured) shall exceed the mud rolling resistance by a factor of 2. DESIGN INTENT, verified by T-MOB-10 drawbar pull.

### 11.3 Track design rules for mud

All DESIGN INTENT until a track supplier is selected (`mobility.cleat_height_mm`, `track_pitch_m`):

| Rule | Value | Reason |
|---|---|---|
| Open cleat profile | cleat height 40 / 50 mm, cleat width not more than 50 % of the pitch, chevron or straight bar, no closed pockets | shear into the soil below the smeared surface layer; open profile sheds mud on the return run |
| Cleat pitch | one cleat per track pitch (100 mm), staggered half a pitch | continuous bite |
| Sprocket mud windows | open-web sprocket with windows between every second tooth | packed mud is pushed through the sprocket |
| Track guards | full-length guard over the top run (3.892 m per side), open at the rear | keeps mud off the cage and the hull side |
| Top run and return rollers | return rollers carry the top run at the raised sprocket/idler line (inner face z 0.620 m) | the top run must not drag mud back onto the road wheels |
| Belly plate | smooth, continuous, no pockets, no exposed bolt heads below the pan rim | mud bulldozing adds drag |
| Track tension for mud packing | tensioner adjustable by one person without removing the guard; idler stroke 60 mm minimum | packed mud shortens the track |
| Road wheels | press-on solid rubber tyre, 199 mm wide, flanged for guiding | double-flange guide keeps the track on under side load |
| Suspension in the loop | damper rod boots, sealed spherical bearings and bushings, no mud pockets on the beam, brackets and saddle | mud destroys seals; packed mud limits bump travel |

**FM-CHS-012** Tracks shall have an open cleat profile of 40 to 50 mm height at 100 mm pitch, an open-web sprocket with mud windows, full-length track guards open at the rear, return rollers at the raised top-run line, booted damper rods and a smooth belly plate with no pockets. DESIGN INTENT; inspected at FM-MFG-011 and run under T-MOB-13.

**FM-CHS-013** Track pretension shall be adjustable in the field with one tool without removing the track guard, over an idler stroke of at least 60 mm. DESIGN INTENT, T-MOB-13.

### 11.4 Mud kit (BOM line, 47.9 kg)

V4 base 20 kg (2.45 x 0.40 m) + track guards 2 x (top run x w - ref) x t x rho: base 20.0 kg (sprocket mud windows, belly-plate smoothing, cover plates, sealed battery-bay doors) plus the track guards 27.93 kg over the 3.892 m top run per side. The split inside the base allocation is an estimate.

### 11.5 Fording, 600 mm design intent

Fording depth 0.6 m (`mobility`): water reaches 100 mm up the V pan from the apex, 100 mm below the pan rim. The lower part of the battery bays is below the water line (`fording_battery_bay_wetted`: yes): the bays are sealed enclosures, not dry compartments. The whole track-module suspension is immersed: damper seals, spherical bearings and PTFE bushings shall be rated for immersion and the frame beam, hard-point boxes and saddles shall drain. Breathers terminate above 900 mm; the genset is off in the ford (FORD state OPEN in doc 05). The capsule cell is above the 600 mm water line.

**FM-CHS-014** The vehicle shall ford 600 mm of still water at creep speed with the genset stopped, with no water entry into any HV enclosure and no water in the capsule cell. DESIGN INTENT, verified by T-MOB-11.

### 11.6 Self-recovery: winch, tow eyes and the rear tow frame

| Item | Value | Source |
|---|---|---|
| Winch line pull, first layer | 2 t (19.6 kN), 0.43 of gross weight | `winch` |
| Rope | 30 m synthetic, minimum breaking load 40 kN | `winch.rope_mbl_min_kn` |
| Bog drag assumed (0.6 x W) | 27.3 kN | `winch.bog_drag_kn_assumed` |
| Single line sufficient | no | `winch.single_line_sufficient` |
| Double line (snatch block) | 39.2 kN, sufficient: yes | `winch.double_line_pull_kn` |
| Front and rear fairleads | 29.4 kN each (1.5 x line pull); rear: 4 x M16 10.9 through the hull end plate, same stock as the module rail | `winch` |
| Winch rope procedure limit | rope within 25 deg of the vehicle axis in plan (rail capacity angle 52.8 deg) | `front_module` |
| Tow eyes | 4, each rated 2 x gross weight = 91.0 kN (9.28 t) | `tow_eyes` |
| Front pair | at the front-module rail tips; lug 10 mm S355, width 74 mm, hole 24 mm, 22 mm shackle pin; bearing 0.777, pin double shear 0.312 at F = rating / 0.8 = 113.8 kN | `tow_eyes.lug` |
| Towing procedure limit (front eyes) | tow line within 10 deg of the vehicle axis in plan; rail capacity angle 11.1 deg | `front_module.tow_procedure` |

With a single line below the assumed bog drag (`single_line_sufficient`: no) the recovery procedure uses the double line through a snatch block. The bog drag is an assumption.

Rear tow frame (`tow_eyes.rear_tow_frame`, `spec.json` `chassis.rear_tow_frame`). The V5 rear lugs in the slot beside the rear battery bay were removed: a shackle on them touched the band, and a rigid tow bar on them could not meet the 35 mm band rule or carry the lateral component. The rear eyes now sit on a tow frame: two ties RHS 50 / 80 / 8 beside the bay (|Y| 0.45 / 0.50 m) passing through cut-outs in the hull rear end plate onto backing plates, a cross beam RHS 50 / 80 / 5 10 mm behind the bay, end caps 20 mm (EN 10164 Z35; the lug is welded on the cap face) and horizontal lugs (Type A, t 15 mm, R 42, width 64, hole 24 mm), lug tip x -2.105 m (rear track end x -2.106 m); 31.97 kg. Rating 91.00 kN per eye (2 x gross weight), design force 113.75 kN; cases one eye at 2 W or both at W, 0 / +/-10 deg, horizontal; tie bases checked FIXED and on the FE spring stiffness of the backed end plate.

| Rear tow frame check (`rear_tow_frame.utils`) | Utilisation |
|---|---|
| Tie | 0.796 |
| Tie-to-hull weld (a 5 mm) | 0.734 |
| Cross beam / beam-to-tie weld | 0.767 / 0.786 |
| Lug bearing / lug base / lug-to-cap weld | 0.518 / 0.668 / 0.698 |
| Cap-to-tie weld / cap bending / cap-to-wall bearing | 0.695 / 0.590 / 0.725 |
| Maximum | 0.796 (limit 0.8) |

Tow-frame base on the hull rear end plate (`plate_fe.json` `tow_base`, Kirchhoff plate FE with exact simple supports): the 6 mm pentagon end plate alone fails, because its top edge is free (the capsule sits on the pads above the pan rim). Fix: each tie passes through a cut-out in the end plate and is welded all round to a 25 mm backing plate in the pan corner pocket (EN 10164 Z35), and a full-width top chord 140 / 10 mm supports the free edge. Utilisations: backing 0.646, 6 mm end plate 0.182, chord 0.727, side-strip end axial 0.701, welds up to 0.306; maximum 0.727. Backing stress evaluated outside one backing thickness from the two knee corners (Kirchhoff corner singularity; backing stress outside one backing thickness from the two 102.9 deg simply supported knee corners (Kirchhoff singularity; the corner force is in the side-edge and V-edge reactions)). Tie-base rotational stiffness 9471 kN m/rad (rigid by EN 1993-1-8 5.2.2.5). Not covered: the side strip and V plate beyond their end sections (the tow pull continues into the pan in-plane), the stitch welds of the ties to the bay side walls (not credited), lamellar tearing other than by the Z35 quality, fatigue.

**FM-CHS-015** The vehicle shall carry a 2 t electric winch with 30 m of synthetic rope, front and rear fairleads each rated 1.5 x line pull, and a ground-anchor stake kit, and shall recover itself from a bogging in saturated soil (cone index below 200 kPa) without external assistance, using the double line where the single line is short of the bog drag. Winch rope pulls shall stay within 25 deg of the vehicle axis (procedure limit). CALCULATED (loads), DESIGN INTENT (recovery), verified by T-MOB-12.

**FM-CHS-016** (V5 final, re-baseline) The four tow eyes (front pair at the module rail tips, rear pair on the rear tow frame) shall each be rated 2 x gross weight (91.0 kN CALCULATED) and accept a 22 mm shackle pin; lug, frame, base and welds at utilisation <= 0.8. They shall not be on the cage or the capsule. CALCULATED: front lug bearing 0.777 (front pair **not met as drawn: D3 open**, section 13; the front rail-to-hull joint cannot carry the towing load, so the front eyes shall not be used for towing or recovery until D3 is closed); rear tow frame 0.796; tow base 0.727. Vertical pull components are excluded by procedure (horizontal pulls only). The rear tow-frame proof-load test of doc 10 verifies it.

**FM-CHS-025** (V5 final) Towing on the tow eyes shall keep the tow line within 10 deg of the vehicle axis in plan; larger angles only through a snatch block or a second vehicle that brings the line back within 10 deg. The limit shall be in the operator documents and marked at the eyes. CALCULATED (`front_module.tow_procedure`): front rail capacity angle 11.1 deg (rails and bolts assuming all 6 bolts per rail act; front eyes not usable until D3 is closed, section 13); the rear frame is checked at 0 and +/-10 deg.

### 11.7 Route discipline as a mobility measure

A vehicle of 4638 kg will bog in deep rasputitsa if it leaves compacted tracks. 47.9 kPa MMP and 50 mm of cleat help on the margins of a wet field, not in the saturated centre of one. The mobility measures that matter there are route recording and route replay (doc 05): the outbound leg is driven on firm, compacted ground chosen by the operator, and the return follows the same ruts.

**FM-CHS-017** The operator station shall display the soil state recorded on the outbound leg (slip ratio and motor current per track) along the recorded route, and the route-replay logic shall not accept a replanned route segment across unrecorded ground in MUD mode without operator confirmation. DESIGN INTENT, doc 05, verified by T-MOB-10.

## 12 Front-module structure

The front module ahead of the cage carries the genset, fuel, cooling kit and winch on two RHS 90 / 190 / 4 S355 rails cantilevered from the hull front end plate (`structural.json` `front_module`; rail selection: lightest RHS b x 190 x t (b [60.0, 70.0, 80.0, 90.0], t [4.0, 5.0, 6.0, 8.0, 10.0] mm; inner web at \|Y\| 0.44, outer face <= the deck edge), searched from RHS 60x190x4 upward by area, for which every rail case (4 g, 1+2 g, 1+1 g, winch at the fairlead and winch-cradle reaction at 0/+-25 deg (winch procedure limit), front tow eye 2 W at 0/+-10 deg (towing procedure limit); baseline and 265 kg variant) and the rail bolts stay <= 0.8). The genset skid stands on two S355 adapter flats across both rails; the 6 mm 6082-T6 aluminium deck carries the cooling kit, the fuel tank and the net-cover feet; the guard is S355 SHS. Load cases: V: 1 g + 3 g = 4 g down; L: 1 g down + 2 g forward; T: 1 g down + 1 g lateral; winch: 1.5 x 2 t forward at the fairlead + 1 g down (owner text 'each combined with 1 g static' read literally); the genset enters the rails as two point loads at the adapter flats.

| Member | Utilisation |
|---|---|
| Rails, governing (baseline, tow+10) | 0.7444 |
| Adapter flats | 0.6734 |
| Deck (governing item: fuel_tank) | 0.2723 |
| Guard front rails / front posts | 0.7212 / 0.7926 |
| Guard welds | 0.7123 |
| Winch cradle | 0.7868 |
| Maximum over the module | 0.7926 |

### 12.1 Winch cradle

Two S355 press-braked channels across the vehicle between the rail inner webs with a top plate and end plates, through-bolted to the rails (26.30 kg; selection: lightest channel h x b x t (catalogue, class 1 proportions, h + top plate <= 190 mm) with the smallest bolt size meeting utilisation <= 0.8 in all three rope directions, for the cradle AND for the rails and rail bolts under its reaction (the cradle height lifts the line of pull)). The cradle stands on the deck top inside the rail depth, so the ground clearance under the module stays 500 mm. Maximum utilisation 0.7868.

**FM-CHS-020** (V5) The front-module structure (rails, rail-to-hull bolts, adapter flats, deck, guard members and guard welds) shall stay at or below utilisation 0.8 under the load cases above for the baseline and the 265 kg variant, and no part of it shall lie below the deck underside. CALCULATED (`front_module`): maximum 0.7926. **D3 open: not met as drawn** (section 13 defects block; D3: only 1 of the 6 rail-to-hull bolts per rail lands on the hull front end plate, so the rail-to-hull joint cannot carry the towing load). Not covered: guard self-weight and net loads, the post-to-rail geometry (CAD), fatigue, prying.

**FM-CHS-021** (V5) The 2 t winch shall be a low-profile unit within 360 x 125 x 115 mm (ASSUMED ATV-class size) on the channel cradle, with cradle utilisation at most 0.8 and its top at least 10 mm under the genset skid. CALCULATED (`front_module.winch_cradle`): 0.7868.

## 13 Open items and limitations

**Known structural defects shipped in V5 (found after the last closed model state; NOT fixed in this package).** A further pass found the defects below and designed fixes, but the fixes add about 51 kg of gross mass, and at that mass no suspension station meets the station rules; it was stopped and is not part of V5. These three items must be closed before any build:

- **D1 Hull end plates under the knee-box ends.** Each knee-box end delivers up to 17.8 kN m, 46 kN lateral and 34 kN vertical into the 6 mm end plates, which this package treats as rigid supports. Checked by plane-stress FE in the stopped pass, the bare 6 mm front end plate FAILS as that support. Fixes sized there (not in this package): front top chord 140 x 10 mm and keel gussets 150 x 6 mm front and rear, utilisation 0.796 / 0.787; a conservative bound model of the same plates still fails (about 9.9).
- **D2 Capsule shear mounts, hull side.** The four M24 10.9 capsule mount bolts are checked (doc 02 section 6), but their seats, blocks and bulkheads in the floor pan are not designed in this package. A design sized in the stopped pass (120 x 120 x 15 seats, 30 mm tapped blocks, 8 mm bulkheads) reached utilisation 0.790 with 108 kN uplift per mount; it turns the four pads into a defined stiff path from the pan into the capsule, which the blast model does not assess.
- **D3 Front tow-eye rail bolt pattern.** Only 1 of the 6 bolts per front rail lands on the front end plate (outer column outboard of the plate edge; inner column bottom row below the V edge and top row above the pan top). The rail-to-hull joint as drawn cannot carry the towing load. A fix sized in the stopped pass (20 mm flange, 2 x M20 10.9 into a tapped block in the knee-box front end cell, utilisation 0.70) is not in this package.

Also open from the same pass: the pan weld schedule (31 welds, ISO 5817 B, EN 1090-2 EXC3 ASSUMED) is not in this package; the 265 kg genset variant is now LIGHTER than the 28.5 kW baseline genset (270.8 kg), so it no longer represents the heaviest credible genset; the suspension station sits at the edge of the rules (one compliant key, alpha at the grid edge) with no gross-mass headroom shown, so any mass added by D1 to D3 re-opens the suspension design (a larger coil-over class or mass recovery is the likely route).



1. Hull at the module mounts (D-49): the hull hard points pass the local checks of `plate_fe.json`, but D1 and D2 are open (defects block above); the pan's global load path to the capsule pads is not designed in this package.
2. No FEA of the hull tub as a whole, the frame beams, trailing arms, module rails or fairlead mounts; local plate FE only at the tow-frame base and the mount seats.
3. No mine-blast analysis; the V-pan depth, clearance and mount concept are untested design choices. Mine 2a is intent only; 2b, 3a and 3b are not claimed.
4. Suspension: spring fatigue is not verified (static rule only; test, doc 10); Rm 1700 MPa is approximate (wire certificate). The selected station is a lightest compliant design and sits at several limits by construction (spring utilisation 0.9927 of the design limit, moving clearance 15.0 mm, static-load ratio 1.0198); any input change re-opens the selection. The EN 1993-1-8 chapter 7 joint formulas (lug, saddle, post) are implemented from the standard as remembered and must be checked against the text; the saddle-to-tube weld needs a procedure qualification. Spherical-bearing life is not computed (P/C above 1 at the design eye force). Not calculated: fatigue of arm, lug, saddle and welds, damper valving, wheel hop, the 2 g lateral case on arm and pivot, the change of track tension over the wheel travel, the 3 g shock on the press-on tyre.
5. Search record: the station searches ran outside the model chain; the grid edges and the keys not searched are recorded in `selection.search` (for example, pivot steps dz other than 0 were not searched at the 0.22 m raise). A 0.21 m raise was compliant in the FINAL ENGINEERING PASS but not adopted.
6. Chassis lines with an ASSUMED status (590.8 kg): track-band areal mass (supplier value OPEN, the largest single uncertainty), sprockets (no sprocket design), idlers (taken as road wheels), tensioners (placeholder), stub axles, extension plate thickness, 5 % fastener allowance. Road-wheel mass is CALCULATED, not a catalogue value; the tyre capacity scaling with width and the column reading of the databook are to be confirmed. The track band supplier mass test of doc 10 closes the band item.
7. Genset 28.5 kW at 270.75 kg in the 870 x 540 x 675 mm envelope is ASSUMED (linear 9.5 kg/kW); such a set may not exist (doc 04).
8. Mud: cruise demand exceeds the motors' continuous rating; mud cruise is about 7.6 km/h at the motor limit and 9.0 km/h on the genset alone; the motors were not re-sized. Rolling coefficients, mu 0.8 and the bog drag are assumptions until T-MOB-10 / T-MOB-12.
9. MMP (Rowland) is an empirical index; it does not predict sinkage on saturated chernozem with cone index below 200 kPa.
10. Fording 600 mm wets the lower part of the battery bays and immerses the whole track-module suspension; sealing is untested.
11. Stability: static only (no dynamic rollover, soft-soil sinkage, payload shift); item z positions partly ASSUMED; the 30 % / 60 % values come from a US Army tracked-vehicle specification, ASSUMED applicable.
12. Rear tow frame and tow base: knife-edge utilisation (rear frame 0.796); Kirchhoff plate with simple supports for the base; side strip and V plate beyond their end sections, tie-to-bay stitch welds and fatigue not checked; Z35 through-thickness quality is a specification, not a check. The ASSUMED 4.75 t shackle and 24 mm rope envelopes are used for the clearances.
13. Front module: utilisations close to 0.8 (maximum 0.7926); the 10 deg towing and 25 deg winch rope limits are procedures; genset, winch, cooling-kit and fuel-tank envelopes are ASSUMED.
14. Not modelled: hub motor (envelope only), tensioner (placeholder), sprocket teeth and drive bars, bolts, closed-and-ground spring end coils, band guides and band dynamics.
15. Owner confirmations of the re-baseline consequences are recorded in the change log: sprocket/idler raise, band width, genset rating, idler offset, plate catalogue extension (16 / 18 mm).
16. Step and trench values are design intent. Approach and departure angles are CALCULATED for the real construction; no requirement exists.
17. No cost estimate. No test of any kind has been performed.
