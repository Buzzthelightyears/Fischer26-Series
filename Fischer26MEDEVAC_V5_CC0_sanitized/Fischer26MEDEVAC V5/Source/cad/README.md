Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.


# CAD package, V5 CAD RE-BASELINE + CAD FINDINGS CLOSED + FINAL ENGINEERING PASS + HULL HARD POINTS (parametric chassis, design-B suspension)

## 1. Regenerating

```
cd cad
python3 build_cad.py            # step/, dxf/, plate_schedule.csv, assembly_iso.svg/.png; prints the reports and the measurements
python3 build_cad.py --verify   # as above, then: STEP re-import (solids, validity, rights stamp), DXF rights text, envelope vs
                                # spec.vehicle, 5 % mass gate, all-solids clash check (ride, every wheel at the bump stop, every
                                # wheel at full rebound), gate open / swing, mast raised, door swing, slide rails, hatch, minimum
                                # distances, rear bay and towing checks, suspension clearance engine, tolerance stacks, openings
cd ../drawings && python3 drawings.py && for f in GA_side GA_plan GA_section; do rsvg-convert -w 1600 $f.svg -o $f.png; done
```

Requirements: Python 3, cadquery 2.8, ezdxf 1.4, `rsvg-convert`. Inputs: `../model/spec.json`, `structural.json`, `electrical.json`, `mast.json`; the only constants in `build_cad.py` are the CAD conventions of section 6. `drawings/drawings.py` imports its geometry from `build_cad.py`. Each run deletes the old `step/*.step` and `dxf/*.dxf`. Every STEP header and every DXF carries the rights stamp (rights owner Fischer Ventures EOOD, Bulgaria; inventor Jan Fischer). `--verify` takes about 16 to 25 minutes on this host (helical springs; about 9 500 BRep distances in the suspension engine).

## 2. Coordinate system and datum

X forward, Y left (side hatch at +Y), Z up, mm, right-handed. Origin on the ground under the capsule centre, suspension at ride (mean static load, hull level, every road wheel centre at Z 220).

**Model to CAD:** the model's positions (`*_x_m`, `*_xz_m` in the JSON files) use the same origin and axes in metres: **X_CAD = 1000 x model x, Z_CAD = 1000 x model z, exactly** (no offset). The station points of `structural.json chassis.suspension.stations` are reproduced by the CAD kinematics to 0.049 mm (JSON rounding), asserted at every run.

**doc 09 datum:** doc 09 uses this CAD frame from V5. The withdrawn V4 doc 09 datum measured X from the V4 rear sprocket centreline, which was at X_CAD -1711: **X_CAD = X_doc09(V4) - 1711**. (The previous README gave +1736, the V5-margins sprocket position; that was not the V4 datum.) The rear sprocket centre is now at X_CAD -1886 (track 0.57 x 2.90 m); it is not a datum.

## 3. Files

| File | Content |
|---|---|
| `step/capsule_shell.step`, `capsule_stiffeners.step`, `liner_panels.step` | unchanged geometry (rear door clear width 900 nominal, 895 min, section 7) |
| `step/cage.step`, `cage_gate_open.step` | cage unchanged; the loading gate now carries the **rear bay standoff hood** (FINAL PASS, section 4b): gate cross rail, SHS 40x40x3 frame and 30x5 slats, X -2341..-1681, Z 500..1250 |
| `step/floor_pan.step` | 6 mm V pan, half-width 525, side strip 80, 2 under-floor bays; rear end plate with 2 tie cut-outs; **tie-base backing** (FINAL PASS): 2 backing plates 25 mm in the pan corners + top chord 140 x 10; **rear tow frame**: 2 ties RHS 50x80x8 (through the end plate onto the backings), cross beam RHS 50x80x5, 2 end caps 20 (Z-quality), 2 horizontal lugs 15 x 64; **hull hard points** (HULL HARD POINTS, section 4c): per side a knee box (top plate 10, inner web 8), 8 bulkheads 8, 4 tapped bolting blocks 30, rear closure block 25, end liners 6 (PAN_HP_*) (56 solids) |
| `step/front_module.step` | deck, rails RHS 90x190x4, front tow eyes (cap 12 x 90 x 190, lug 10 x 74, hole X 2360, tip X 2407), adapter flats, genset **28.5 kW** envelope (870 x 540 x 675 ASSUMED), guard, cradle, winch, fairlead, exhaust, cooling kit, tank, FPV net (37 solids) |
| `step/rear_module.step` | rear battery bay 650 x 900 x 250 (X -1941..-1291), fire barrier, bobbin, guide tube, intake (10 solids) |
| `step/suspension.step` | ride: 2 frame beams RHS 80x120x5 with 8 extension plates, 4 axle boss rings with discs, idler stub axles, idlers, sprockets, hub-motor envelopes (ASSUMED), tensioner placeholders, **8 module-to-hull mounts** (riser, plate box, seat); per station (10): arm CHS 101.6x4 with end caps, boss, 2 bushings, fitting, saddle, 2 lug plates, lower pin, spindle, wheel (tyre, base band, hub, 2 x SKF 32009 X), pivot pin, clevis plate, clevis web (to the beam top), upper bracket (2 clevis plates, SHS 80x5 outrigger, RHS 120x80x6.3 post), upper pin, coil-over lower unit, MCU bumper, upper unit, 2 x GE 17 ES, **helical spring 19.5 x 114** (HULL HARD POINTS station: L 0.345, f 0.95, e 0.1475, alpha 52.5) (378 solids) |
| `step/suspension_bump.step`, `suspension_rebound.step` | the same with every wheel at the bump stop (Z 375.7) / full rebound (Z 125.7), plus the two bands for that position (380 solids each) |
| `step/chassis_envelope.step` | track bands at ride, **570 wide**, contact 2900 (2 solids) |
| `step/mast_*.step` | unchanged |
| `step/assembly.step` | everything except `mast_raised`, `cage_gate_open` and the suspension variants (870 solids) |
| `dxf/<PLATE_ID>.dxf` | **84 flat plates** (HULL HARD POINTS: PAN_HP_TOP, _WEB, _CLOSURE, _BH, _LBH, _BLK_2 / _3, _LBLK_1 / _4, _LINER_BF / _SF / _BR / _SR); FINAL PASS: 71 (FINAL PASS: PAN_END split into PAN_END_F / PAN_END_R with the tie cut-outs; PAN_TB_BACKING, PAN_TB_CHORD); before: 68 (new in this pass: MOUNT_BOX_SIDE / _BOTTOM / _TOP / _STEP / _END_IN / _END_OUT, MOUNT_SEAT, RTOW_CAP; TOW_EYE_REAR is now the 25 mm horizontal lug of the rear tow frame) |
| `plate_schedule.csv` | plate schedule, section cut list (now with RTOW_TIE, RTOW_BEAM, MOUNT_RISER) and the gated reconciliation rows |
| `assembly_iso.svg/.png` | hidden-line isometric (slats and net omitted) |

## 4. What the re-baseline changed in the CAD

Items 1 to 8 are the V5 CAD RE-BASELINE (section history in `V4_to_V5_changes.txt`); the CAD FINDINGS CLOSED pass (section 4a) changed the values in brackets.

1. **Track loop** from the model (current values, after the HULL HARD POINTS mass spiral, section 4c): band 570 wide on |Y| 535..1105 (inner gap 1070), contact 2900, road wheels at X 0, +-725, +-1450, sprocket (rear) X -1886, **idler (front) X +2006**, Z 440 (raise 0.220), top run inner / outer Z 620 / 660, track ends X -2106 / +2226. Band mid-plane length at ride 9134.9 mm (model `chassis.band_len_per_side_m` 9.135 m).
2. **Design-B station**, all 10 identical, pose from the model kinematics at any wheel height: [arm 345, lug at 0.95 L and 147.5 above the arm axis, alpha 52.5 deg, spring 19.5 x 114 (station re-selected in the HULL HARD POINTS pass; static force ratio 1.0198 against the 1.02 rule)]. Lateral frame from the model (`structural.json chassis.suspension.layout`), eye gaps [5 mm each side].
3. **Frame beam** RHS 80x120x5, Z 235..355, X -/+1442 (length 2884.2, model `chassis.beam.x_main_end_m` 1.442); 8 mm extension side plates to the axle boss rings (OD 160 x 10) at X -1886 / +2006 Z 440; outline = the model's drawn outline (`spec.json chassis.beam.ext_outline_*`), trimmed at the main-beam end.
4. **Front-module rails** RHS 90x190x4; guard plane |Y| 500; tow-eye end caps 90 wide (lug 74).
5. **Rear bay** 650 long (X -1941..-1291): 146.2 L, total 270.8 L, 43.2 kWh at 159.5 Wh/L. It extends 260 mm behind the cage rear plane (X -1681); FINAL PASS: covered by the bay standoff hood on the gate (section 4b).
6. **Rear tow eyes:** [relocated to the rear tow frame, section 4a item 5].
7. **Hull pan** half-width 525 (side strip 10 mm inside the band edge); [the model now uses the same relation].
8. **Door:** no geometry change.

### 4b. FINAL ENGINEERING PASS (owner decisions 1 to 5)

1. **Tie bases on the hull rear end plate** (`model/plate_fe.py` tow_base, Kirchhoff plate FE, scikit-fem Argyris, exact simple supports): the 6 mm end plate alone fails (backing-region stresses of the order of 2 GPa at the tow loads; a stiffer local plate alone needs about 57 mm because the pan top edge is free). Design: each tie passes through a cut-out in the end plate onto a **25 mm backing plate** (EN 10164 Z35) in the pan corner pocket (|Y| 400..519, V-plate inner face to the chord), and a **full-width top chord 140 x 10** along the end plate's top edge between the side strips supports the free edge. Max utilisation 0.697 (chord 0.697, backing 0.628 at h = 4 mm, side-strip end axial 0.670; welds <= 0.29). Tie-base stiffness 9471 kNm/rad = 51 x E I / L of the tie: rigid by EN 1993-1-8 5.2.2.5; the portal is now checked for FIXED and SPRING (9400 kNm/rad) bases.
2. **Hull V plate at the module-mount seats** (`plate_fe.py` module_mount_seats): **FAILS** under the owner's design case (2 g x gross lateral on one module): V-plate utilisation 12.2 without a doubler, 5.8 / 8.6 / 8.4 with 10 / 20 / 30 mm doublers (the mount moment of 7.3 kNm per seat moves to the doubler edges); the knee fold the local model takes as a support would need the 80 x 6 side strip to carry about 10 x its capacity. Not closable by a doubler: no doubler is fitted; hull hard points are an owner decision (section 9).
3. **Rear bay standoff hood** on the loading gate: rear panel 400 mm behind the bay rear face (end standoff), top panel 500 mm above the lid (roof standoff), sides at |Y| 500 (35 mm from the band), Z 780 up; below the rope line (Z 705) a central tongue |Y| <= 368 down to Z 500 so the ASSUMED tow rope passes beside it 35 mm clear at 0 / +-10 deg; 27.8 kg. The hood swings with the gate (gate swing and gate-open checks include it). OAL 4392 -> **4652** (over the lugs 4488 -> 4748); departure unchanged 26.8 deg (track governs; body-limited 49.4 -> 30.3 deg at the hood tongue). Each side of the tongue a 82 x 205 mm strip of the bay rear face (behind the tow lugs) has no slats (rope passage, wider than the 85 mm PG-7 caliber).
4. **Raise 0.21 m re-searched** at the final loads (221 keys): 2 keys pass; the lightest 0.21 station is heavier (26.23 vs 26.04 kg) with smaller GP, band and idler-rule margins: **0.22 m kept**. The 0.22 grid-lightest key has no self-consistent fixed point (station / wheel-rate 2-cycle); the next lightest (L 0.34, f 0.925, e 0.1475, alpha 53.75, spring 19.5 x 114) is selected.
5. **Mass spiral re-converged**: gross 4350 -> 4398 kg, GP margin 9.25 -> 8.26 % (>= 8), MMP 47.1 kPa, L/C 1.759, pack 125 Ah (margin 9.9 %), genset 27 kW. Rear end module mount moved to X -1199.5 (washer >= 10 mm from the backing).

### 4c. HULL HARD POINTS (owner decision on D-49)

The module-mount bolts no longer bear on the 6 mm V plate: they thread into **tapped bolting blocks** in a closed **knee box** along each knee (`model/calc.py hull_hard_points`, sized and checked in `model/plate_fe.py hull_hard_points`, D-49 in `proofs.py`):

- **Knee box** per side: the pan's V plate (bottom) and side strip (outer wall) + a new **top plate 10 mm** (|Y| 334..519, top face Z 679: 11 mm under the tow-base top chord, 15 mm under the shear pads; the capsule is not tied to it) + a new **inner web 8 mm** (|Y| 334..342, 11 mm outboard of the under-floor bay), X -1250 (tow-base backing face) to +1275 (front end-plate inner face). Rear end: a **25 mm closure block** fills the pocket between the web and the backing, flush with the backing face.
- **Bulkheads** 8 mm, two per module-mount station (8 per side), at the seat ends; **bolting blocks** 30 mm S355 on the V plate between them (web to side strip), 4 x M16 tapped through (drilled through the V-plate and seat holes after welding; the bolts are not modelled).
- **End liners** 6 mm on the V plate and the side strip inside the box, from each end support to the end station's inner bulkhead (front 377, rear 351 mm), where the box carries about twice a station's torque; the end stations' bulkheads and blocks stand on the liner (PAN_HP_LBH / PAN_HP_LBLK).
- No transverse frame crosses the hull floor: the under-floor bays fill |Y| 83..323 from Z 580 to the pan top over 2162 mm; a frame would cut both bays (pack fit at 159.5 / 160 Wh/L).
- Top-plate seams to the side strip and the top-plate ends are single-bevel full-penetration butt welds on a backing (only the outside is accessible once the box is closed); the other seams are fillets (plate_fe.json hull_hard_points.weld_throats_mm). No Armox is welded in the hard points.
- Mass 162.27 kg (model 162.27; CAD = model). The vehicle changed (mass spiral): band 0.55 -> **0.57 m**, contact 2.85 -> **2.90 m**, genset 27 -> **28.5 kW**, new station (L 0.345, f 0.95, e 0.1475, alpha 52.5 deg, spring 19.5 x 114), wheel stations X 0, +-725, +-1450, module mounts X 956.2, 231.2, -231.8, -956.8 (left), OAW 2170 -> **2210**.

### 4a. CAD FINDINGS CLOSED (owner decisions 1 to 9)

1. **Station-1 post vs idler boss:** a handed station-1 bracket is not feasible (`structural.py` comment); the **idler moved forward by 120 mm** (`calc.py idler_dx_m`; idler X 1981 and sprocket -1861 at that pass; now +2006 / -1886 after the track grew to 2.90 m). Model rule: every station-1 fixed part >= 10 mm from the idler boss ring and stub axle (39.7 mm at 0.12 m; smallest clearing step 0.095 m, not adopted because the idler position moves the band ramp, the pivot height and the station). **New fixed-to-fixed rule >= 10 mm** (ASSUMED assembly / weld-access rule) in the model (`suspension_rules.py fixed_fixed`) and the CAD (`fixed_fixed_check`, every frame, station, mount, pan, tow-frame and bay part; joined pairs listed in `FIX_JOIN`).
2. **Upper eye vs outrigger:** the model sizes the outrigger with the real axis-aligned SHS (it grows s until the SHS clears the eye by 15 mm); CAD 15.1 mm over the full travel.
3. **Saddle and coil-over ends in the clearance shapes:** model shapes `saddle`, `eye_*`, `collar_*`, `seat_*`; station re-searched (`structural.json chassis.suspension.selection.search`), lightest compliant station selected; every earlier rule kept, plus one: the spring force at the peak wheel's static position within 2 % of the static load (an existing `proofs.py` claim that the lightest grid pass failed at +2.23 %).
4. **Eye gaps 5 mm nominal**, worst case 2.0 mm (plate position weld +-2.0, bought-in eye width +-0.5, axial float 0.5), RSS 2.9; pins checked at the bearing bore with the real plate thickness and gap (EN 1993-1-8 Table 3.10, <= 0.8).
5. **Rear towing:** robust option = eyes relocated aft on a **rear tow frame** (a rigid tow bar on the old slot lugs cannot meet the 35 mm band rule nor carry the +-10 deg lateral component). Ties RHS 50x80x8 beside the bay (welded to the hull rear end plate), cross beam RHS 40x80x5 10 mm behind the bay, end caps 15 mm Z-quality, lugs 25 mm horizontal (Type A, hole 24, width 54, R 37), tip X -2080 (1 mm inside the rear track end). **Rating 85.35 kN per eye (2 x gross weight), design force 106.7 kN; max utilisation 0.798** (lug-to-cap weld; tie 0.788, tie-to-hull weld 0.793) for one eye at 2 W or both at W, 0 / +-10 deg; tie bases FIXED (ASSUMED). CAD: frame and lugs 35.0 mm from the band, ASSUMED 4.75 t shackle 52.9, rope 116.8 (every wheel position, +-10 deg); beam 10.0 from the bay.
6. **Model masses = drawn geometry** (arm, lug, upper clevis plates, extensions with the step and boss discs, tow eyes, clevis webs), pan half-width 525; mass spiral re-converged (section 8).
7. **Departure angle** = smallest tangent over the wheel-5 envelope to the track rear run or a rear body point; model and CAD agree (26.8 / 26.77 deg, track governs; body-limited 49.4 / 49.37). The **approach angle** now also includes the front tow-lug tip (it governs since the idler moved forward and up): model 49.1, CAD 49.12.
8. **3 g information values** in `structural.json chassis.suspension.clearances`: moving parts 30.0 mm and fixed beam / extensions **22.3 mm** from the band (no contact; with the new station; the previous station gave 27.1 / 21.9).
9. **Module-to-hull mounts** (4 per module, X +-1214.5, +496.8, -481.3): RHS 60x80x5 riser on the beam top, 5 mm plate box beside the band (35.0 mm from it at the bump stop), 25 mm sloped seat under the hull V plate, 4 x M16 10.9; cases 3 g vertical, 2 g lateral (all on one module), braking / towing; max utilisation 0.741 (riser welds); 7.99 kg each, in the model mass and the CAD.

## 5. Measured key dimensions (CAD, mast kit excluded) vs model

| Item | CAD | Model | Note |
|---|---|---|---|
| OAL body (bay hood rear panel to guard face) | **4652.0** (X -2341..2311) | 4.652 | FINAL PASS: was 4392 (rear track end) |
| OAL over the tow lugs | **4748.0** (front lug tip X 2407 to the bay hood X -2341) | 4.748 | was 4488 |
| OAW | **2210.0** (tracks 2210; cage 2162) | 2.210 | HULL HARD POINTS: band 570 (was 2170 / 550) |
| OAH | **2262.0** | 2.262 | stowed mast +210 (allowance 220) |
| Ground clearance | **500.0** | 0.500 | |
| Approach angle | **52.01 deg** (front tow-lug tip X 2407 Z 596 tangent to the idler envelope, idler X 2006) | 52.0 | was 49.12 (contact 2.85 m) |
| Departure angle | **26.77 deg** (track rear run governs); body-limited 31.07 (bay hood tongue X -2341 Z 500) | 26.8 / 31.1 | body-limited was 30.27 |
| Track front run | 21.59 deg | 21.6 | information |
| 20 ft container | length clearance 1150 over the lugs; door width 130; door height 18 | 1.246 (body) / 0.130 / 0.018 | fits |
| Exhaust outlet to intake mouth (> 3 m) | **3479** | 3.466 | OK |

## 6. CAD conventions (not in the model)

| Item | Value |
|---|---|
| Pan | depth 200, half-width = band edge - 10 (`PAN_BAND_GAP`, = model `pan_band_gap_m`), plate 6, side strip 80 |
| Arm, lug, upper bracket, extensions | as the model's drawn outlines (asserted where published) |
| Coil-over | eye OD 40 x 30 (GE 17 ES housing), collar 26, seat disc, cup 60 x 5, MCU bumper, shaft 20, damper body OD 50; spring as a constant-pitch helix |
| Pivot | boss, 2 bushings, pin 22 through the beam outer web and the clevis plate; clevis web 10 thick from the beam to the clevis plate, up to the beam top (in the model) |
| ASSUMED envelopes | hub motor 250 dia x 180 coaxial with the sprocket; idler tensioner placeholder (no design in the model) |
| Towing checks | ASSUMED 4.75 t bow shackle (pin 22 vertical, eyes 48 dia, bow 75) and a 24 mm rope aft, at 0 / +-10 deg |
| Fixed-to-fixed | parts on the two faces of the pan end plate (V plate / fire barrier, V plate / tow tie) are reported, not gated; the verify asserts their distance is the plate thickness 6.0 |

## 7. Verification (`build_cad.py --verify`)

**Result: PASS** (`verify PASS`, 65 min wall time on this host, HULL HARD POINTS pass; the drawings were regenerated in parallel). Nothing was weakened to pass. The first verify of this pass FAILED on two items, both fixed at their source and re-verified: (1) the rear closure block and the rear bay fire barrier stand on the two faces of the 6 mm rear end plate (6.0 mm) - added to the "two faces of one plate" list, where the verify asserts the distance is the plate thickness; (2) bay hood to the ASSUMED tow rope measured 35.0 against the >= 35 rule with the tongue half-width rounded up at 0.1 mm - `calc.py` now rounds it down.

- **STEP / DXF:** 16 STEP files re-import, all solids valid, all stamped; **84 DXF**, all carry the rights text. **Envelope** OAL 4652, OAL over the lugs 4748, OAW 2210, OAH 2262: 0.0 mm from spec; approach / departure within 0.03 deg of the model.
- **Clashes** (boolean volume > 1 mm3): assembly 870 solids: **0**; every wheel at the bump stop: 0; at full rebound: 0; gate open and gate swing 5..90 deg (with the hood), mast raised, door swing, deployed litter slide rails, hatch prism: clear.
- **Mass gate 5 %:** every gated row passes (**hull_hard_points 162.27 / 162.27**, hull tub 160.57 / 160.57, tow_base_backing 15.09 / 15.09, mounts 61.38 / 63.90 (-3.9 %), ...).
- **Hull hard points:** knee-box web to the under-floor bay 11.0, top plate to the shear pads 15.0, top plate and rear closure block to the tow-base top chord 11.0 (tolerance-stack worst cases 6.0 / 9.0 / 6.0 / 6.0); blocks, bulkheads, closure and bottom liners stand on the inner face of the plate the mount seats are under (6.0 = plate t, asserted); the lined end-station bulkheads / blocks are 12.0 from the seats (gated, >= 10).
- **Rear bay standoff hood:** to the band 125.0, to the rear tow frame and lugs 82.0, to the ASSUMED shackle 72.0, to the ASSUMED rope 35.0 (rules 35).
- **Suspension clearance engine:** moving parts to band min 36.9 (rule 35); wheel to top run 64.3; fixed parts to band at the bump stop 35.0 (mount boxes); 3 g information: moving 25.8, fixed 24.3 (model 25.8 / 24.2).
- **Fixed-to-fixed >= 10 mm:** minimum **10.0** (tow cross beam to the rear bay).
- **Tolerance stacks:** every worst case > 0 (tightest 1.0, genset to the FPV net envelope; pivot axial 1.5).

## 8. Changes made in this pass (HULL HARD POINTS)

**Model:** `calc.py` (hard-point geometry and mass, new chassis line `hull_hard_points`, synced sizes and counts; BOM margin to 0.01 kg; bay-hood tongue rounded down), `plate_fe.py` (`hull_hard_points`: thin-walled closed-section beam with pan-section bending, welds, blocks, the D-49 V plate by plate FE with the hard-point supports, catalogue sizing; `module_mount_seats` now reports the hard-point result, the bare / doubler rows kept as reference), `structural.py` (rear-mount rule text, CG of the new line, variant published at its own full bump, station selection record), `proofs.py` (claims for every new item; D-49 now OK). Chain clean; **proofs 1528 claims, 1384 PASS, 0 FAIL, 144 AXIOM; 83 checks, 0 FLAG**.

**CAD** (`build_cad.py`): hard-point solids and plates (PAN_HP_*), mass row, fixed-to-fixed scope / through-plate rules, minimum-distance pairs and tolerance stacks for the new clearances. `drawings.py`: knee boxes in the section and plan views.

Previous pass (FINAL ENGINEERING PASS): see `SCRATCH/V4_to_V5_changes.txt`.

## 9. Open items

1. **Hull hard points, not covered:** the end plates and the tow-base backing are taken as rigid torsion / shear supports of the knee boxes (each box end delivers up to T 17.8 kNm, Vy 46.0 kN, Vz 34.5 kN); their in-plane stresses and the hull's path beyond them to the capsule mass are not checked; the capsule shear-mount (pad) load path into the pan is still not designed (the box top is 15 mm under the pads, not tied to them); the pan weld specification is open (the end-plate welds of the V plate / side strip need a double fillet a >= 3 for the box end shear flow); bending is taken in the whole pan section (a modelling choice, stated in `plate_fe.json`), torsion and shear in the knee box alone; bolt prying, fatigue, box distortion / warping between bulkheads, corrosion inside the sealed box not checked.
2. **Blast:** `blast_sdof.py` does not cover the floor pan or the mine / under-belly case; the knee box adds a stiff longitudinal line at the web (the keel-to-web V field is 2.47 x stiffer than the old keel-to-knee field; its reaction concentrates at the web-to-V-plate welds). Reported, not assessed.
3. **No floor frames:** the owner's example of transverse frames across the floor was not fitted (they would cut both under-floor bays; pack fit 159.5 / 160 Wh/L).
4. **Knife-edge margins:** hard points 0.797 (inner web), mount bracket 0.790, tow frame 0.796, GP headroom 12.4 kg to the 8 % target, fixed-to-band 35.0 (mount boxes), rope to hood 35.0, tow beam to bay 10.0, moving clearance 15.0.
5. **Station:** only ONE key of the unchanged 221-key grid passes at the final loads (L 0.345, f 0.95, e 0.1475, alpha 52.5 deg, spring 19.5 x 114); alpha 52.5 is the grid's lower bound (not searched below). The raise 0.21 was not re-searched.
6. **Genset variant:** the 28.5 kW baseline genset (270.75 kg) is now heavier than the "265 kg variant"; the baseline sets the bump stop. The CAD genset envelope solid is named `GENSET_28KW` (`build_cad.py` uses round(gen_kw)); its dimensions are the model's; the name is a cosmetic inaccuracy.
7. **Pack margin** 9.91 -> 4.58 % (>= 3 %), contingency range 41.6 km (>= 40).
8. Bay-hood limits, tow-base limits, previous owner confirmations and not-modelled items as in the previous pass (`V4_to_V5_changes.txt` FINAL ENGINEERING PASS open items 2, 3, 6); `docs/` not updated (audit_crosscheck.py: 61 suspected stale mentions, heuristic).
