Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Capsule Structure and Armour

| Field | Value |
|---|---|
| Document | FM-DOC-02 |
| Revision | V5 final (re-baseline): the rear door clear width is 0.895 m (`params.rear_door_w_m`, minimum clear width; 0.90 m nominal), so the rear-door plate check, its FE cross-check, the latch loads and the rear-door blast limit are re-rendered; nothing else in the capsule changed (the capsule masses do not depend on the chassis). V5: seven roof stiffeners at 0.3125 m pitch, cage standoffs 0.60 / 0.50 / 0.40 m, blast response summary (doc 17); V4: roof and front end-wall stiffeners as an explicit BOM line |
| Date | 2026-11-05 |
| Source of numbers | `model/spec.json` (`model/calc.py`), `model/structural.json` (`model/structural.py`), `model/plate_fe.json` and `model/blast_sdof.json` (`model/blast_sdof.py`, doc 17) |
| Status | Draft for internal review. No protection level is verified. |

## 1 Scope

This document defines the welded armour cell ("capsule") for two stacked NATO litters: plate schedule, armour rationale against AEP-55 threats, quasi-static plate checks, the capsule stiffeners (side walls, roof, front end wall), rear door and latches, shear mounts, lifting, welding of Armox 600T and the UHMWPE liner, and a summary of the blast response screening (section 4.6). The quasi-static checks are hand calculations in `model/structural.py`, cross-checked by the linear static FE of `model/plate_fe.py` (section 4.5). The only blast analysis is the SDOF screening of doc 17 (`model/blast_sdof.py`): a screening model, not a test and not a validated blast FE.

## 2 Plate schedule

Internal 2500 x 900 x 1000 mm (since V3; 750 mm at V2), external 2562 x 962 x 1062 mm, plate area 11.3 m2, steel 568 kg, liner 113 kg, armour total 708 kg with structure factor 1.04 (`spec.json` `capsule`); stiffeners 116.5 kg as a separate BOM line (`capsule.m_stiffeners`, section 4.4). The 1000 mm height gives 390 mm and 400 mm clear above the two litters (doc 08 section 2). Capsule roof at 1.762 m above ground (`vehicle.hull_roof_m`).

| Panel | Material | t (mm) | Panel size (m) | Steel areal (kg/m2) | With liner (kg/m2) |
|---|---|---|---|---|---|
| Side walls (2) | Armox 600T | 6 | 2.50 x 1.00 | 47.1 | 57.1 |
| Floor | Armox 600T | 6 | 2.50 x 0.90 | 47.1 | 57.1 |
| End walls (2) | Armox 600T | 6 | 0.90 x 1.00 (front: one mid-height stiffener; rear: 80 mm sill and 270 mm header strip around the door aperture, CAD END_R_SILL / END_R_HEAD) | 47.1 | 57.1 |
| Roof | Armox 600T | 8 | 2.50 x 0.90 | 62.8 | 72.8 |
| Rear door (top-hinged, CAD ID RAMP_DOOR) | Armox 600T | 6 | 0.91 x 0.68 leaf, 0.90 x 0.65 aperture nominal (0.895 m minimum clear width) | 47.1 | 57.1 |
| Liner, all faces | UHMWPE pressed sheet | 10 | - | 10.0 | - |
| Side-wall stiffeners (right wall 1 at mid-height; left wall 2 at the hatch sill and head, plus 2 hatch-frame verticals; outside the armour) | S355; right wall fabricated T, web 130 x 6, outer flange 70 x 8; left-wall sill and head and the 2 hatch verticals angle (L) sections of the same web and flange (same area and second moment), flange turned away from the hatch opening, 8 tripping brackets 6 mm on the sill and head (V4, section 4.1a) | - | 3 x 2.50 + 2 x 0.65 | 94.1 kg total (incl. 1.57 kg brackets) | BOM line "Capsule stiffeners" (section 4.4) |
| Roof transverse stiffeners (V5; 7 at 312.5 mm pitch, outside the armour, under the cage) | S355 fabricated T, web 60 x 4, outer flange 40 x 4 | - | 7 x 0.90 | 19.8 kg total (19.78) | BOM line "Capsule stiffeners" |
| Front end-wall stiffener (V4; 1 at mid-height, outside the armour) | S355 fabricated T, web 60 x 4, outer flange 30 x 4 | - | 1 x 0.90 | 2.5 kg | BOM line "Capsule stiffeners" |

**FM-STR-001** The capsule shall be a closed welded cell of Armox 600T to the schedule above. CALCULATED (mass and areal density, `calc.py`).

**FM-STR-002** Every face shall carry a 10 mm UHMWPE spall liner on the inside. DESIGN INTENT (liner spall performance by AEP-55 Vol.1 behind-armour witness test).

## 3 Armour rationale

### 3.1 Fragment threat (AEP-55 Vol.1 artillery levels)

AEP-55 Vol.1 qualifies artillery protection with the 20 mm fragment-simulating projectile (FSP, 53.8 g, STANAG 2920 geometry) fired at the V50 velocity corresponding to a 155 mm HE burst at the level distance. The nominal FSP velocities used in `structural.py` are open-literature values (L1 100 m 520 m/s, L2 80 m 630 m/s, L3 60 m 770 m/s, L4 25 m 960 m/s) and shall be reconciled with the current AEP-55 edition before any claim is written.

The only closed-form predictor coded is the Project THOR mild-steel equation: 221 m/s for 6 mm, 287 m/s for 8 mm. It does not model high-hardness armour and is a floor only. See the claim matrix in section 10.

**FM-STR-003** Plate-level V50 against the 20 mm FSP shall be established by test on production-batch plate with liner, per AEP-55 Vol.1. No V50 figure in this package is a test result.

### 3.2 KE threat

KE L1 (7.62x51 ball) and KE L2 (7.62x39 API) are DESIGN INTENT for 6 mm Armox 600T with liner, to be qualified by AEP-55 Vol.1 multi-hit test. KE L3 (7.62x51 AP WC) is NOT CLAIMED; 6 mm Armox 600T is not a KE L3 solution.

## 4 Quasi-static plate checks (design intent)

Panels are checked as clamped rectangular plates under uniform pressure (Roark, sigma_max at mid long edge): 50 kPa (0.5 bar) reflected overpressure on side walls, end walls and rear door, 100 kPa on the roof. Beyond a/b = 2 the Roark coefficients are interpolated linearly in b/a to the infinite-strip limit. A dynamic load factor (DLF) 2.0 is shown as the SDOF upper bound for an impulsive load. Yield 1500 MPa (Armox 600T, design intent value; batch certificate governs). Source `structural.json` `capsule.panel_checks`.

Every panel is checked on its design field, the plate field between stiffeners or between a stiffener and the plate edge. The full-span rows without stiffener credit are kept for comparison only; they are not design fields and are excluded from the validity check.

| Panel | a/b | q (kPa) | sigma static (MPa) | sigma x DLF 2 (MPa) | w static (mm) | Utilisation static / dynamic | w/t static |
|---|---|---|---|---|---|---|---|
| Side wall 6 mm, RIGHT, field 2.50 x 0.50 between the mid-height stiffener and the edge | 5.0 | 50 | 173 | 346 | 1.9 | 0.12 / 0.23 | 0.32 |
| Side wall 6 mm, LEFT, middle field 2.50 x 0.65 between the hatch-sill and hatch-head stiffeners (governing field) | 3.85 | 50 | 293 | 585 | 5.5 | 0.20 / 0.39 | 0.92 |
| Front end wall 6 mm, field 0.90 x 0.50 between the mid-height stiffener and the edge (V4) | 1.8 | 50 | 169 | 338 | 1.8 | 0.11 / 0.23 | 0.31 |
| Rear end wall 6 mm, header field 0.90 x 0.27 above the door (V4 row) | 3.33 | 50 | 50 | 101 | 0.2 | 0.03 / 0.07 | 0.03 |
| Rear end wall 6 mm, sill field 0.90 x 0.08 below the door (V4 row) | 11.25 | 50 | 4 | 9 | 0.0 | 0.00 / 0.01 | 0.00 |
| Roof 8 mm, field 0.90 x 0.3125 between transverse stiffeners (V5, 7 stiffeners) | 2.88 | 100 | 76 | 152 | 0.2 | 0.05 / 0.10 | 0.03 |
| Rear door 6 mm, 0.895 x 0.65, latched edges | 1.38 | 50 | 252 | 504 | 4.4 | 0.17 / 0.34 | 0.73 |
| Comparison only: side wall 6 mm, full span 2.50 x 1.00, no stiffener credit (V2 basis) | 2.5 | 50 | 692 | 1383 | 30.7 | 0.46 / 0.92 | 5.11 |
| Comparison only: end wall 6 mm, full span 1.00 x 0.90, no stiffener credit (V3 basis) | 1.11 | 50 | 394 | 787 | 12.0 | 0.26 / 0.52 | 2.00 |
| Comparison only: roof 8 mm, full span 2.50 x 0.90, no stiffener credit (V3 basis) | 2.78 | 100 | 630 | 1261 | 17.0 | 0.42 / 0.84 | 2.13 |

Small-deflection validity (`capsule.plate_validity`): the owner's ideal is w/t <= 0.5; the validity limit used is w/t <= 1.0 (ASSUMED, `assumptions.plate_w_over_t_validity`). On the static Roark deflection every design field is within the validity limit (`all_design_fields_valid`, proofs.py D-02): the largest is the left side-wall middle field at 0.92, then the rear door at 0.73. Both are above the 0.5 ideal; both are V3 geometry not changed since. Under the DLF 2 load the peak deflection doubles (`w_dlf_over_t`): 1.84 for the left middle field and 1.46 for the rear door, beyond 1.0. For those two fields the DLF 2 stresses are therefore indicative only. The comparison rows lie far outside small-deflection theory (w/t 2.0 to 5.1), which is why V3 listed them as an open item and V4 stiffened the roof and the front end wall.

**FM-STR-004** The capsule plates shall remain elastic under 50 kPa side / 100 kPa roof reflected overpressure, quasi-static. CALCULATED (`structural.py`, `capsule.panel_checks`): the highest design-field utilisation at DLF 2 is 0.39 (left side-wall middle field); the roof field between the seven stiffeners is at 0.10. The checks are cross-checked by linear static FE in section 4.5. These are DESIGN INTENT checks only: the true load is an impulse and the response is plastic-membrane. The SDOF blast screening of doc 17 (section 4.6) is the only dynamic analysis; any blast statement beyond its published protection limit requires explicit FE (LS-DYNA or equivalent) with a blast pressure-time history and test.

Stiffener rules common to sections 4.1 to 4.3 (`capsule.stiffener_rules`): S355 fabricated T, web fillet-welded to the armour with E307, outside the armour; utilisation = max(bending 2M/Z / fy, web shear 2V/(h t_w) / (fy/sqrt 3)) at DLF 2, beam fixed-fixed, limit 0.8; web h/t <= 30; outer-flange outstand <= 9 eps (EN 1993-1-1 Table 5.2, class 1); effective plate flange 40 t; catalogue web heights 40 to 200 mm in 5 mm steps, flange widths 30 to 100 mm, plate 4 to 10 mm; the lightest section that passes is selected.

### 4.1 Side-wall stiffener

Raising the cell to 1000 mm at V3 made the unstiffened 2.50 x 1.00 m side wall the governing plate: 692 MPa static, utilisation 0.92 with DLF 2 and 30.7 mm deflection, far beyond small-deflection validity (comparison row above). Both side walls are therefore stiffened on the outside of the armour (`structural.json` `capsule.side_wall_stiffener`). The right wall carries one horizontal stiffener at mid-height (two 2.50 x 0.50 m fields). The left wall carries the 900 x 650 mm side hatch centred on cell height, so a mid-height stiffener would cross the opening; instead it carries two stiffeners at the hatch sill and head (175 mm and 825 mm above the cell floor; fields 0.175 / 0.65 / 0.175 m), continuous over the 2.50 m wall, and two vertical members of the same section close the 900 mm hatch opening. Sill, head and verticals together are the hatch frame: the stiffener end loads at the opening are carried by this frame, not by an interrupted stiffener. From V4 final the sill and head members are angle (L) sections instead of T sections, with the same area and second moment and the outer flange turned away from the opening, so that no flange projects into the hatch and the 900 x 650 mm clear opening is restored (the T flange had reduced it). The two hatch verticals are angle sections of the same web and flange as well, flanges turned outboard of the opening. Because area and I about the axis parallel to the wall are unchanged, the utilisation in the table below is unchanged; the side-wall mass rises from 92.6 to 94.1 kg by the 8 tripping brackets of section 4.1a (`structural.json` `capsule.side_wall_stiffener.sections`, `capsule.hatch_L_stiffeners`).

| Item | Value |
|---|---|
| Section | S355 fabricated T: web 130 x 6 mm, outer flange 70 x 8 mm; effective wall flange 40 t; I = 9.17 x 10^6 mm4, Z_min = 97.2 cm3. Left-wall sill and head: angle (L) section with the same area and I, flange turned away from the hatch opening |
| Attachment | web fillet-welded to the Armox wall with austenitic consumable E307 (FM-STR-008), outside the armour |
| Load | 25 kN/m (50 kPa over the governing 0.50 m tributary height of the right wall; the left-wall stiffeners carry 0.4125 m, 20.6 kN/m), beam fixed-fixed over 2.50 m |
| End moment | 13.02 kN m |
| Stress static / with DLF 2 | 134 MPa / 268 MPa; web shear 80.1 MPa with DLF 2 |
| Utilisation against 355 MPa (DLF 2) | 0.75 bending, 0.391 web shear (the lightest section with utilisation <= 0.8) |
| Plate field check | right 173 MPa, 0.23 with DLF 2, 1.9 mm; left middle field 293 MPa, 0.39 with DLF 2, 5.5 mm |
| Mass | 94.1 kg (3 x 2.50 m stiffeners + 2 x 0.65 m hatch-frame verticals, plus 8 tripping brackets 1.57 kg), in the BOM line "Capsule stiffeners" (section 4.4) |

**FM-STR-010** The right side wall shall carry one horizontal S355 T-stiffener (web 130 x 6, outer flange 70 x 8) at mid-height, and the left side wall two S355 angle (L) sections (web 130 x 6, flange 70 x 8, the same area and second moment as the T) at 175 mm and 825 mm above the cell floor forming the sill and head of the side-hatch frame, outer flange turned away from the opening (sill down, head up) so that the 900 x 650 mm clear hatch is kept, closed by two vertical angle members of the same section with flanges outboard of the opening, the sill and head each carrying four tripping brackets at 0.50 m spacing (section 4.1a); all on the outside of the armour, continuous over the 2.50 m wall length with their ends welded to the end-wall corners, web fillet-welded to the Armox with E307. CALCULATED (`capsule.side_wall_stiffener`: utilisation 0.75 at DLF 2; plate fields 0.23 and 0.39). Weld procedure and weld length DESIGN INTENT (FM-STR-008).

Limitations of the side-wall stiffeners: (a) the hatch-frame corners (sill/head to vertical joints) and the hatch seal land on the frame are DESIGN INTENT, not calculated; the angle sections are credited with the T-section bending result on equal area and I; their local proportions and tripping restraint are checked in section 4.1a, but bending about the inclined principal axes, the extreme-fibre stress of the actual angle and the warping/twist stresses under the wall pressure are not calculated (OPEN); (b) the stiffener projects about 138 mm outside the side wall, so the clearance from the side cage slats to the stiffener flange is about 477 mm (600 mm side standoff plus the 15 mm stiffener allowance less the 138 mm projection), against the 600 mm standoff to the armour (doc 07); (c) the fillet welds lie in the side wall at mid-height, which conflicts with the rule of section 8 (no welds in the central 60 % of the side walls): the stiffener weld is a non-penetrating fillet on the outer face, accepted as a deviation, and its HAZ effect on ballistic performance is OPEN (T-BAL-02 shall include a coupon with the stiffener fillet weld). CAD status of the stiffeners: see `cad/README.md`.

### 4.1a Hatch L stiffeners: proportions and tripping brackets (V4)

The hatch-frame angles (left-wall sill and head, continuous over the cell length, and the two 0.65 m verticals) have the same web 130 x 6 and flange 70 x 8 as the T: area 1340 mm2, I = 9.17 x 10^6 mm4, Z_min = 97.2 cm3 (`structural.json` `capsule.hatch_L_stiffeners`, `same_area_and_I_as_T` true). An angle's shear centre lies at the web/flange junction, 13.4 mm off its centroid (`centroid_offset_from_web_mm`), so lateral load through the web induces twist and the section is prone to tripping. Two checks are made, both approximate:

| Check | Ratio | Limit | Utilisation | Result |
|---|---|---|---|---|
| Flange outstand b_f/t_f <= 0.4 sqrt(E/fy) (DNV-RP-C201-type proportion; sqrt(E/fy) = 24.32) | 70/8 = 8.75 | 9.73 | 0.899 | OK (10.1 % margin) |
| Web slenderness h_w/t_w <= 1.35 sqrt(E/fy) | 130/6 = 21.67 | 32.83 | 0.660 | OK |
| Tripping-bracket spacing, horizontals (4 brackets per stiffener) | 0.50 m | 0.80 m | - | OK |
| Unbraced length, hatch verticals (between sill and head) | 0.65 m | 0.80 m | - | OK |

Tripping brackets: S355 triangular plate 6 mm, legs 130 x 64 mm (web height x flange width less web), ASSUMED geometry; 4 on the sill angle and 4 on the head angle, 8 in total, 0.196 kg each, 1.57 kg, included in the side-wall mass and the BOM line "Capsule stiffeners" (proofs.py D-31, D-32). The verticals are braced at their ends by the sill and head and carry no brackets.

**FM-STR-010a** Each horizontal hatch-frame angle (sill and head) shall carry four S355 tripping brackets of 6 mm plate at not more than 0.80 m spacing (0.50 m selected), welded to the web and the flange on the flange side; the angle proportions shall satisfy b_f/t_f <= 0.4 sqrt(E/fy) and h_w/t_w <= 1.35 sqrt(E/fy). CALCULATED (`capsule.hatch_L_stiffeners`). The proportion limits are DNV-RP-C201-type approximations, not a full code check; the bracket geometry is ASSUMED, and the brackets are in the model mass but not in the CAD (`cad/README.md`). The flange outstand uses 90 % of its limit.

### 4.2 Roof transverse stiffeners (V5)

V3 checked the roof as one 2.50 x 0.90 m plate: 630 MPa static, 0.84 of yield at DLF 2 and 17.0 mm deflection (w/t 2.13), beyond small-deflection theory. V4 added three transverse T-stiffeners at 625 mm pitch. V5 raises the count to seven at 312.5 mm pitch (`params.roof_stiff_n_blast` 7) as part of the blast decision of doc 17 section 12: the quasi-static rule alone needs three (`capsule.roof_stiffener.n_quasi_static`), but the closer pitch was the best roof option within the mass and envelope bounds against the 1.5 kg top-attack case. Each stiffener spans the 0.90 m cell width on the outside of the roof, under the cage (`structural.json` `capsule.roof_stiffener`). The roof fields become 0.90 x 0.3125 m: 76 MPa static, 0.10 at DLF 2, 0.2 mm, w/t 0.03.

Count: n = max(smallest count with field utilisation <= 0.5 at DLF 2 and w/t <= 0.5, blast decision) = max(3, 7) = 7 (`selection`). For information, two stiffeners would meet the utilisation (0.49) but leave w/t at 0.89. The section is the lightest catalogue T that passes at the resulting 0.3125 m tributary.

| Item | Value |
|---|---|
| Section | S355 fabricated T: web 60 x 4 mm, outer flange 40 x 4 mm; effective roof flange 40 t = 320 mm of the 8 mm roof; I = 0.942 x 10^6 mm4, Z_min = 15.3 cm3; depth 64 mm |
| Load | 31.25 kN/m (100 kPa over the 0.3125 m tributary width), beam fixed-fixed over 0.90 m |
| End moment / end shear | 2.109 kN m / 14.06 kN |
| Stress with DLF 2 | bending 276.3 MPa, web shear 117.2 MPa |
| Utilisation (DLF 2) | 0.778 bending, 0.572 web shear; governing 0.778 against the 0.8 limit |
| Mass | 19.8 kg (7 x 0.90 m; 19.78 kg) |
| Clear distance from the cage roof slats to the outer flange | 436 mm (`clear_standoff_to_flange_mm`), against the 500 mm roof standoff |
| Blast screening (doc 17) | the roof face is governed by these stiffeners: 0.056 kg TNT eq. (moderate damage) and 0.15 kg (no breach) against 1.11 kg and 1.71 kg for the roof plate fields |

**FM-STR-011** The roof shall carry seven transverse S355 T-stiffeners (web 60 x 4, outer flange 40 x 4) at 312.5 mm pitch on the outside of the armour, each spanning the 0.90 m cell width with its ends welded to the side-wall top edges, web fillet-welded to the Armox with E307. CALCULATED (`capsule.roof_stiffener`: utilisation 0.778 at DLF 2; roof field 0.10, w/t 0.03). Weld procedure and end connections DESIGN INTENT. The stiffener positions shall be checked against the mast stub posts (doc 16) and the lifting-eye pads (section 7): see `cad/README.md`.

### 4.3 Front end-wall stiffener (V4)

V3 checked the 6 mm end wall as one 1.00 x 0.90 m plate: 394 MPa static, 0.52 at DLF 2 and 12.0 mm deflection (w/t 2.0), beyond small-deflection theory. V4 adds one horizontal T-stiffener at mid-height (0.50 m) on the outside of the front end wall (`capsule.front_end_wall_stiffener`). The fields become 0.90 x 0.50 m: 169 MPa static, 0.23 at DLF 2, 1.8 mm, w/t 0.31. The rear end wall needs no stiffener (`stiffeners.rear_end_wall`): the door aperture divides it into the 0.27 m header field (0.07 at DLF 2), the 0.08 m sill field (0.01) and the door leaf (0.34), all in the table above.

| Item | Value |
|---|---|
| Section | S355 fabricated T: web 60 x 4 mm, outer flange 30 x 4 mm; effective wall flange 40 t = 240 mm of the 6 mm end wall; I = 0.708 x 10^6 mm4, Z_min = 12.1 cm3; depth 64 mm |
| Load | 25 kN/m (50 kPa over a 0.50 m tributary, half the cell height), beam fixed-fixed over 0.90 m |
| End moment / end shear | 1.688 kN m / 11.25 kN |
| Stress with DLF 2 | bending 277.9 MPa, web shear 93.8 MPa |
| Utilisation (DLF 2) | 0.783 bending, 0.457 web shear; governing 0.783 against the 0.8 limit |
| Mass | 2.5 kg (1 x 0.90 m) |
| Clear distance from the cage front slats to the outer flange | 336 mm (`clear_standoff_to_flange_mm`), against the 400 mm end standoff |
| Blast screening (doc 17) | the end face is governed by this stiffener: 0.021 kg TNT eq. (moderate damage) and 0.049 kg (no breach) at the 0.40 m end standoff |

**FM-STR-012** The front end wall shall carry one horizontal S355 T-stiffener (web 60 x 4, outer flange 30 x 4) at mid-height on the outside of the armour, spanning the 0.90 m width with its ends welded to the side-wall front edges, web fillet-welded with E307. CALCULATED (`capsule.front_end_wall_stiffener`: utilisation 0.783 at DLF 2; fields 0.23, w/t 0.31). Welds and end connections DESIGN INTENT; through-wall penetrations of the front end wall (for example the oxygen bay vent, doc 06 FM-MED-013) are not yet placed relative to the stiffener.

Limitations of the roof and front stiffeners: (a) their fillet welds lie in the central 60 % of the roof and of the front end wall, the same deviation from the section 8 weld-placement rule as the side-wall stiffeners, with the same OPEN HAZ question (T-BAL-02 coupon); (b) they reduce the cage standoff locally to 436 mm (roof, against 500 mm) and 336 mm (front, against 400 mm); the front value is below the 350 mm minimum of FM-CAG-001 (doc 07); (c) the roof stiffeners and the mast stub post (doc 16) and lifting-eye pads (section 7) shall not coincide: see `cad/README.md`; (d) both governing utilisations (0.778, 0.783) are within about 3 % of the 0.8 limit; (e) in the blast screening both are weaker than the plates they stiffen (section 4.6).

### 4.4 Stiffener mass and structure-factor allocation

The stiffeners are an explicit BOM line, "Capsule stiffeners", 116.5 kg (`spec.json` `stiffeners`, `structural.json` `capsule.stiffener_mass`, basis length x (web + outer flange) x density, plus the hatch tripping brackets):

| Stiffeners | Mass (kg) |
|---|---|
| Side walls: 3 x 2.50 m + 2 x 0.65 m hatch-frame verticals (8.8 m), incl. 8 tripping brackets (1.57 kg) | 94.1 |
| Roof: 7 x 0.90 m (V5) | 19.8 |
| Front end wall: 1 x 0.90 m | 2.5 |
| Total | 116.5 |

With the stiffeners outside it, the structure factor is reduced from 1.12 to 1.04 (`params.structure_factor`): armour total 708 kg (681 kg bare steel plus liner x 1.04). Allowance accounting (`capsule.structure_factor_allocation`): 27.2 kg against weld metal about 10 kg (estimate) and rear-door frame, hinges and latches about 15 kg (estimate) leaves 2.2 kg spare. The allocation closes without drawing on the 5 % gross margin (`closes`, proofs.py D-30). At V3 the stiffeners sat inside the 1.12 factor and overran it by 35.9 kg, drawn from the gross margin; that open item is resolved. The 2.2 kg spare is 8 % of the allowance and rests on two estimates; both are verified at the weigh-in hold point (doc 11). The capsule mass used for the mounts and lifting (sections 6 and 7) includes the stiffeners: 708 + 116.5 + 180 kg fit-out = 1004.5 kg (`capsule.mounts.m_capsule_kg`).

### 4.5 Linear plate FE cross-check

`model/plate_fe.py` (output `model/plate_fe.json`) re-computes every row of `capsule.panel_checks` (seven design fields and three comparison rows) as a clamped rectangular Kirchhoff plate under uniform pressure, using scikit-fem 12.0.2 Argyris triangles (E 210 GPa, nu 0.3) on four refinement levels; the last refinement changes no result by more than 0.01 %. A numpy/scipy Bogner-Fox-Schmit element runs as a fallback check on each run.

Validation: clamped square plate against Timoshenko and Woinowsky-Krieger, Table 35 (nu 0.3): centre deflection coefficient 0.42 % above the reference, edge moment 0.07 %, centre moment -0.84 %. The reference table gives three significant figures; the FE values equal the more precise series values (0.0012653, 0.05133, 0.02291), so these differences are reference rounding.

| Design field | Roark sigma / FE sigma (MPa) | Roark w / FE w (mm) | Difference stress / deflection | w/t (FE) |
|---|---|---|---|---|
| Side wall RIGHT, 2.50 x 0.50 | 173 / 173.6 | 1.9 / 1.96 | 0.4 % / 3.1 % | 0.33 |
| Side wall LEFT middle, 2.50 x 0.65 | 293 / 293.7 | 5.5 / 5.60 | 0.2 % / 1.9 % | 0.93 |
| Front end wall, 0.90 x 0.50 | 169 / 169.1 | 1.8 / 1.84 | 0.1 % / 2.2 % | 0.31 |
| Rear end wall header, 0.90 x 0.27 | 50 / 50.8 | 0.2 / 0.17 | 1.6 % / 0.0 % | 0.03 |
| Rear end wall sill, 0.90 x 0.08 | 4 / 4.4 | 0.0 / 0.0 | 0.0 % / 0.0 % | 0.00 |
| Roof field, 0.90 x 0.3125 (V5) | 76 / 76.8 | 0.2 / 0.25 | 1.0 % / 0.0 % | 0.03 |
| Rear door, 0.895 x 0.65 | 252 / 252.7 | 4.4 / 4.37 | 0.3 % / -0.6 % | 0.73 |

The three comparison rows agree within 1.1 % (stress) and 2.6 % (deflection). Every published plate result agrees with FE within 3.1 % against a 10 % pass criterion (proofs.py D-34 to D-36, `plate_fe.json` `panels[].diff_pct`). The FE also confirms the validity picture: the largest design-field w/t is 0.93 (left side-wall middle field), under the 1.0 limit.

What the cross-check is and is not: it is a static, linear-elastic check that the hand-calculation coefficients and arithmetic are right for the stated idealisation. It is NOT a blast analysis: no dynamics, no strain-rate effects, no plasticity, no impulse or fragment loading, no weld or HAZ properties. It shares the idealisation of the hand calculation: all edges fully clamped (real welded or latched edges are less stiff, which raises centre deflection and moment and lowers edge moment; the rear door's "latched edges" are the furthest from clamped) and uniform pressure. It does not replace the explicit dynamic FE named in FM-STR-004 or any test in doc 10.

### 4.6 Blast response screening summary (V5; full analysis in doc 17)

`model/blast_sdof.py` screens every design plate field of section 4 and the three stiffener types as equivalent SDOF systems (Biggs / UFC 3-340-02) under Kinney-Graham free-air blast with the incident pressure x 1.30 (model-uncertainty factor from the Wang et al. 2022 validation) and ideal-gas normal reflection. The FPV cases burst on the cage of the face (roof 0.50 m, sides 0.60 m, ends 0.40 m), and the worst burst distance from the cage out to 3 m governs. Limits: moderate damage (plates mu <= 10, theta <= 6 deg; stiffeners mu <= 3, theta <= 3 deg) and heavy damage / no breach (plates theta <= 12 deg; stiffeners mu <= 12, theta <= 10 deg), PDC-TR 06-08 / UFC 3-340-02, APPROXIMATE. It is a screening model, not a test; it does not predict fracture of the Armox 600T, the welds or the fasteners and it ignores fragments.

| Face (standoff) | Reference threat | Largest charge survived, moderate damage (kg TNT eq.) | Largest charge survived, no breach (kg TNT eq.) | Governed by | Reference threat result |
|---|---|---|---|---|---|
| Roof (0.50 m) | 1.5 kg | 0.056 (plate fields 1.11) | 0.15 (plate fields 1.71) | roof stiffener 60 x 4 + 40 x 4 | plate fields beyond moderate, within no breach; stiffeners beyond no breach |
| Sides (0.60 m) | 0.5 kg | 0.090 (stiffeners 0.11) | 0.21 (stiffeners 0.36) | left side-wall hatch-band field 2.50 x 0.65 m | beyond no breach |
| Ends (0.40 m) | 0.5 kg | 0.021 (plate fields 0.062) | 0.049 (plate fields 0.42) | front end-wall stiffener 60 x 4 + 30 x 4 | beyond no breach (rear header field within no breach, sill field within moderate) |
| Rear door (0.40 m) | 0.5 kg | 0.049 | 0.25 | door plate, latched edges | beyond no breach |

Against the blast of a 155 mm HE shell (6.6 kg TNT eq., ASSUMED) at 10, 20 and 60 m every plate field and stiffener stays within moderate damage. The protection statements per face (doc 17 section 10, `blast_sdof.json` `protection_statement`) are the published protection limit of the capsule. They supersede the earlier statement that the capsule stops 1 to 3 kg FPV HE warheads, which is withdrawn.

**FM-STR-013** (V5) No protection statement for the capsule against blast shall exceed the per-face protection limit of doc 17 section 10. CALCULATED (screening, `blast_sdof.json`; proofs D-58 to D-60). Any higher claim requires a validated dynamic FE with fracture criteria for Armox 600T and its welds and a blast test (doc 10).

## 5 Rear door and latches

The rear closure is a top-hinged door, not a ramp: aperture 900 x 650 mm nominal, minimum clear width 895 mm in the rear end wall (`params.rear_door_w_m`, `rear_door_h_m`), 80 mm above the cell floor (`rear_door_sill_m`), leaf 910 x 680 x 6 mm Armox 600T (CAD plate RAMP_DOOR, 29 kg steel; 33 kg with liner over the 0.582 m2 aperture, `capsule.door`). With the 1000 mm cell the door no longer runs to the roof: the rear end wall keeps an 80 mm sill strip below and a 270 mm header strip (1000 - 80 - 650 mm) above the aperture (CAD plates END_R_SILL and END_R_HEAD, liner LINER_END_R_SILL and LINER_END_R_HEAD). Loading is by two telescoping litter slide rails that extend 1200 mm rearward at the door sill line (about 800 mm above ground on hard standing at the 500 mm clearance; doc 06 section 6) with a folding support leg (document 06); the door carries no loading traffic. The cage rear loading gate must be opened before the door: the door leaf meets the closed gate in its swing (doc 07, `cad/README.md`). Four manual over-centre latches.

| Item | Value | Source |
|---|---|---|
| Blast load on door at 50 kPa | 29 kN | `capsule.door` |
| Design load, factor 3 | 87 kN | |
| Per latch (4 latches, equal share) | 21.8 kN | |
| Door inertia at 10 g | 3.3 kN | |
| Pin diameter, single shear at 400 MPa | 8.3 mm | |
| Pin diameter, double shear | 5.9 mm | |
| Pin selected | 20 mm, 42CrMo4 QT, double-shear clevis | |

**FM-STR-005** Each rear door latch shall carry 21.8 kN without yield of pin, hook or keeper, with the hook engaged over-centre so that blast load tightens rather than opens it. CALCULATED (loads); latch hardware DESIGN INTENT (static pull test to 22 kN, 4 latches). The 20 mm pin is retained for handling robustness and is far above the 5.9 mm double-shear minimum. Load path: welded 12 mm doubler frame around the aperture in the end wall; the top hinge shall carry the same per-latch load. Equal sharing between four latches is an assumption. The door shall also carry the 2.9 kN cell overpressure force at 50 mbar (document 06).

## 6 Shear mounts

Capsule (armour 708 kg, fit-out 180 kg, and stiffeners 116.5 kg: 1004.5 kg in total) plus payload 250 kg = 1254.5 kg on four shear mounts, M24 10.9 (ISO 898-1 stress area 353 mm2, proof 293 kN). Design case 20 g vertical, 10 g lateral and 10 g longitudinal (the lateral and longitudinal cases are the same magnitude and are both carried in shear). Source `structural.json` `capsule.mounts`.

| Case | Per mount | Capacity | Utilisation |
|---|---|---|---|
| 20 g vertical | 61.53 kN tension | 293 kN proof | 0.21 |
| 10 g lateral or longitudinal | 30.77 kN shear | 220.3 kN (0.6 UTS) | 0.14 |
| Combined interaction (T/Tp)^2 + (V/Vs)^2 | - | 1.0 | 0.0636 |
| Friction grip, preload 205.1 kN (70 % proof, torque 890 N m), mu 0.2 | 30.77 kN shear | 41.02 kN slip capacity | slip ratio 1.333 (minimum 1.25) |

**FM-STR-006** Each of the four mounts shall use one M24 10.9 bolt preloaded to 205 kN (890 N m at K 0.18) in a hardened shear sleeve; the 10 g lateral and longitudinal loads shall be carried by friction without slip (slip capacity 41.0 kN, ratio 1.333 to the 30.8 kN shear load against a required 1.25, 6.6 % above the requirement; D-03), with the sleeve carrying the load in bearing if slip occurs. CALCULATED (`capsule.mounts`). The friction coefficient 0.2 is an assumption for the faying surface (OPEN to surface preparation). The 20 g / 10 g cases are inertial design cases, not blast cases; mount response to a mine event is OPEN.

## 7 Lifting

Four lifting eyes on the roof corners, rated for 1.5 x capsule mass (1004.5 kg including the stiffeners, design 1507 kg), sling ratio 2:1 (60 deg legs), two legs assumed effective.

**FM-STR-007** Each eye shall carry 8.53 kN (870 kg) at 60 deg, horizontal component 4.27 kN, using 1.0 t WLL swivel eyebolts in welded 12 mm roof pads. CALCULATED (`capsule.lifting`); eye proof test 2 x WLL per LOLER practice. The eyes shall not be obstructed by the mast stub post (doc 16) or the roof stiffeners (section 4.2).

## 8 Welding of Armox 600T

**FM-STR-008** Welding shall follow SSAB "Welding of Armox" guidance:

| Item | Requirement |
|---|---|
| Consumables | Austenitic AWS A5.4 E307 for Armox-to-Armox joints (lowest HAZ cracking risk); E309L for dissimilar Armox 600T to S355 joints (mounts, doublers, floor-pan interface). Stated identically in document 11 FM-MFG-003. Low-hydrogen ferritic (AWS E70/E80 class, H4) only with strict preheat and a qualified WPS |
| Preheat / interpass | Austenitic: no preheat below 6-8 mm, plate above +5 deg C; max interpass 150 deg C. Ferritic: preheat 150-175 deg C, max interpass 200 deg C |
| Heat input | <= 1.0 kJ/mm; stringer beads, no weaving |
| HAZ | Armox 600T softens in the HAZ to roughly 60-70 % of parent hardness over 5-10 mm each side; the HAZ is a known weak zone for ballistics |
| Weld placement | No welds in the central 60 % of side walls or roof (high-threat zone). Corner welds only, backed by internal 6 mm corner angles |
| Joint design | Corner joints, 45 deg bevel, full penetration, 2 mm root gap; roof lapped 10 mm over walls |
| Post-weld | No PWHT. Dye penetrant 100 % of corner welds |

## 9 UHMWPE liner

**FM-STR-009** The 10 mm UHMWPE liner shall be bonded with a flexible two-part polyurethane adhesive over corona- or plasma-treated sheet, and additionally held by 8 mm countersunk fasteners into welded studs on a 300 mm grid so it stays in place after adhesive failure from heat or blast. Edges shall be chamfered and covered by a 1.5 mm aluminium edge strip so an edge cannot delaminate or be lifted by a fragment or by casualty handling. DESIGN INTENT.

## 10 Claim matrix

| Threat (AEP-55) | Wall 6 mm + liner | Roof 8 mm + liner | Status |
|---|---|---|---|
| KE L1 7.62x51 ball | design intent | design intent | DESIGN INTENT |
| KE L2 7.62x39 API | design intent | design intent | DESIGN INTENT |
| KE L3 7.62x51 AP WC | - | - | NOT CLAIMED |
| Artillery L1 100 m | design intent | design intent | DESIGN INTENT |
| Artillery L2 80 m | design intent | design intent | DESIGN INTENT (roof and walls), T-BAL-03 and T-CAP-01 |
| Artillery L3 60 m | - | - | NOT CLAIMED pending coupon V50 testing (T-BAL-03) |
| Artillery L4 25 m | - | - | NOT CLAIMED |
| Blast 50 / 100 kPa quasi-static elastic, design fields | up to 0.20 static, 0.39 at DLF 2 (left side-wall middle field); front end-wall field 0.11 / 0.23 | 0.05 / 0.10 (field between stiffeners) | CALCULATED (static only), FE cross-checked within 3.1 % (linear static, not blast) |
| Artillery blast, 6.6 kg TNT eq. (ASSUMED) at 10 / 20 / 60 m | within moderate damage | within moderate damage | CALCULATED (SDOF screening, doc 17); blast only, fragments per the artillery rows |
| FPV HE, published limit at the cage (moderate / no breach, kg TNT eq.) | sides 0.090 / 0.21 at 0.60 m; ends 0.021 / 0.049 and rear door 0.049 / 0.25 at 0.40 m | 0.056 / 0.15 at 0.50 m (stiffener-governed) | CALCULATED (SDOF screening, doc 17 section 10) |
| FPV HE reference threats (roof 1.5 kg, sides and ends 0.5 kg) | beyond no breach | plate fields within no breach, stiffeners beyond | NOT CLAIMED |
| FPV HE 1 to 3 kg "stopped" (earlier statement) | - | - | WITHDRAWN (superseded by doc 17) |
| Stiffeners at DLF 2 | side 0.75, front end wall 0.783 of 355 MPa | 0.778 of 355 MPa | CALCULATED |
| Mounts 20 g / 10 g, four M24 10.9 | 0.0636 interaction, slip ratio 1.333 | - | CALCULATED |
| Rear door latches 21.8 kN each | pin 20 mm | - | CALCULATED (load), DESIGN INTENT (hardware) |
| Lifting 1.5 x mass | 8.53 kN/eye | - | CALCULATED |

## 11 Open items and limitations

**Known structural defects shipped in V5 (found after the last closed model state; NOT fixed in this package).** A further pass found the defects below and designed fixes, but the fixes add about 51 kg of gross mass, and at that mass no suspension station meets the station rules; it was stopped and is not part of V5. These three items must be closed before any build:

- **D1 Hull end plates under the knee-box ends.** Each knee-box end delivers up to 17.8 kN m, 46 kN lateral and 34 kN vertical into the 6 mm end plates, which this package treats as rigid supports. Checked by plane-stress FE in the stopped pass, the bare 6 mm front end plate FAILS as that support. Fixes sized there (not in this package): front top chord 140 x 10 mm and keel gussets 150 x 6 mm front and rear, utilisation 0.796 / 0.787; a conservative bound model of the same plates still fails (about 9.9).
- **D2 Capsule shear mounts, hull side.** The four M24 10.9 capsule mount bolts are checked (doc 02 section 6), but their seats, blocks and bulkheads in the floor pan are not designed in this package. A design sized in the stopped pass (120 x 120 x 15 seats, 30 mm tapped blocks, 8 mm bulkheads) reached utilisation 0.790 with 108 kN uplift per mount; it turns the four pads into a defined stiff path from the pan into the capsule, which the blast model does not assess.
- **D3 Front tow-eye rail bolt pattern.** Only 1 of the 6 bolts per front rail lands on the front end plate (outer column outboard of the plate edge; inner column bottom row below the V edge and top row above the pan top). The rail-to-hull joint as drawn cannot carry the towing load. A fix sized in the stopped pass (20 mm flange, 2 x M20 10.9 into a tapped block in the knee-box front end cell, utilisation 0.70) is not in this package.

Also open from the same pass: the pan weld schedule (31 welds, ISO 5817 B, EN 1090-2 EXC3 ASSUMED) is not in this package; the 265 kg genset variant is now LIGHTER than the 28.5 kW baseline genset (270.8 kg), so it no longer represents the heaviest credible genset; the suspension station sits at the edge of the rules (one compliant key, alpha at the grid edge) with no gross-mass headroom shown, so any mass added by D1 to D3 re-opens the suspension design (a larger coil-over class or mass recovery is the likely route).



1. No structural FEA beyond the linear static plate cross-check of section 4.5, which shares the clamped-edge, uniform-pressure idealisation and is not a blast analysis. Latch, mount, lifting and stiffener checks are hand calculations with fixed-end and equal-share assumptions.
2. Blast: the only blast analysis is the SDOF screening of doc 17 (section 4.6): not a test, not a validated blast FE, no fracture prediction for Armox 600T, welds or fasteners, fragments ignored, response limits APPROXIMATE. No face meets moderate damage against its FPV reference threat; at the no-breach threshold only the roof plate fields survive 1.5 kg, the roof stiffeners do not, and the side walls, front end wall and rear door do not survive 0.5 kg. No mine-blast analysis exists. The 50 / 100 kPa quasi-static pressures of section 4 are chosen design-intent values, not derived from a charge.
3. No ballistic or blast test. FSP velocities and Armox 600T yield are open-literature or supplier nominal; V50 and KE levels must be established by AEP-55 test on production plate with liner.
4. HAZ ballistic degradation (including the side-wall, roof and front end-wall stiffener fillet welds, which lie in the central 60 % zones of section 8; seven roof stiffeners at V5), latch load sharing, liner bond durability under heat and mount response to mine loading are OPEN.
5. No cost estimate. Adhesives, fasteners, latches and eyebolts are generic categories, not part numbers.
6. Stiffeners (sections 4.1 to 4.4): hatch-frame corner joints and all stiffener end connections are design intent only. Clear distance from the cage slats to the stiffener flanges: about 477 mm (sides, 600 mm standoff), 436 mm (roof, 500 mm) and 336 mm (front end wall, 400 mm, below the 350 mm minimum of FM-CAG-001). Governing utilisations are close to the 0.8 limit: roof 0.778, front 0.783. The structure-factor allocation closes with 2.2 kg spare on weld and door-hardware estimates that the weigh-in must confirm. Hatch L stiffeners (section 4.1a): proportions and tripping-bracket spacing are checked by approximate DNV-RP-C201-type rules (flange outstand at 0.899 of its limit); unsymmetric bending and twist stresses are not calculated; the 8 tripping brackets (ASSUMED geometry) are in the mass but not in the CAD. CAD status (seven roof stiffeners, positions against the stub posts and lifting pads): see `cad/README.md`.
7. Small-deflection validity (section 4): every design field is within the w/t <= 1.0 validity limit (ASSUMED) on the static deflection. Remaining: the left side-wall middle field (0.92 Roark, 0.93 FE) and the rear door (0.73) are above the 0.5 ideal, and under DLF 2 their peak deflections (1.84 t and 1.46 t) are beyond 1.0, so their DLF 2 stresses are indicative only. In the blast screening the FPV-case deflections are many times the plate thickness, far outside small-deflection theory (doc 17 section 1).
8. Fatigue of welds and stiffeners is not checked.
9. No test of any kind has been performed.
