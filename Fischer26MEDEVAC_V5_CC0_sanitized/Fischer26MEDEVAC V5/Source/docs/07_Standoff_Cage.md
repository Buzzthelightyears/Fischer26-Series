Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Standoff Cage

| Field | Value |
|---|---|
| Document | FM-DOC-07 |
| Revision | V5 final (re-baseline): rear bay standoff hood on the loading gate (section 2a, FM-CAG-011) with its uncovered strip and sides; the overall width is now set by the tracks (2.210 m), the cage stays 2.162 m wide; rear-door blast limit and module figures re-rendered. V5: standoffs 0.60 m sides / 0.50 m roof / 0.40 m ends from the blast decision of doc 17; cage 314 kg, envelope 3.362 x 2.162 x 1.562 m; fibre roller fairlead in the rear gate top rail; front-module guard sized; blast protection limit section 8a. V4: rear loading gate, front-module FPV net cover and guard, stiffener deviation |
| Date | 2026-11-05 |
| Source of numbers | `model/spec.json` (`model/calc.py`), `model/structural.json` (`model/structural.py`), `model/electrical.json` (`fibre`), `model/blast_sdof.json` (doc 17) |
| Status | Draft for internal review. Effectiveness is not verified. |

## 1 Scope

This document defines the consumable aluminium slat cage and net fitted around the capsule and chassis: geometry and standoffs, slat pitch rationale against the RPG-7 family, frame member sizing, quick-release pin interface, net specification, rear loading gate with the fibre fairlead, the front-module FPV net cover and guard, field replacement, the effectiveness statement and the blast protection limit that applies behind the cage. The cage is a passive, statistical mitigation of the kind documented in open literature for slat armour; it is not a protection level under AEP-55 and no level is claimed for it.

## 2 Geometry

| Item | Value | Source |
|---|---|---|
| Standoff from the capsule outer surface (armour plate) | sides 600 mm, roof 500 mm, ends 400 mm (V5; 400 mm everywhere at V4) | `params.cage_standoff_side_m`, `_roof_m`, `_end_m`; `cage.standoff_m` |
| Cage envelope (L x W x H) | 3.362 / 2.162 / 1.562 m; width 0.962 m capsule + 2 x 0.60 m; top at 2.262 m above ground = OAH. The overall width of the vehicle is 2.210 m, set by the track outer faces | `cage.envelope_m`, `vehicle` |
| Owner bounds | OAW <= 2.25 m, OAH <= 2.262 m (D-51, D-52); OAH is at its bound | `params.cage_oaw_max_m`, `cage_oah_max_m` |
| Covered area | 24.53 m2 | `cage.area_m2` |
| Cage mass, total: frame, slat bars, net and hull brackets | 314 kg (313.9 kg BOM line) | `cage.mass_kg`: 24.53 m2 x (12.0 kg/m2 frame, bars and brackets + 0.8 kg/m2 net) |
| Slat | 30 x 5 mm 6082-T6 flat bar, edge-on to the threat | `cage.slat` |
| Slat pitch (centre to centre) | 60 mm | `params.cage_bar_pitch_mm` |
| Clear gap between slats | 55 mm | `cage.clear_gap_mm` |
| Panels | five: roof, two sides, two ends (front, rear); at the rear the panel between the fixed rear posts is the top-hinged loading gate over the rear door and the litter slide rails (section 2a) | design, `cad/README.md` |
| Side panel | 3.362 x 1.562 m, 5.25 m2, about 67 kg each with net (at 12.8 kg/m2) | derived from `cage.envelope_m` |
| Roof panel | 3.362 x 2.162 m, 7.27 m2, 93 kg with net | `cage.roof_panel_mass_kg` |
| End panel | 2.162 x 1.562 m, 3.38 m2, about 43 kg each with net | derived |

The cage covers both sides, both ends and the roof in five panels. The floor is not covered. The front panel is split around the forward sensors. The genset front module (doc 04 section 10) stands ahead of the front panel, outside the cage, and is not covered by slats. At the rear the loading gate (section 2a) replaces the rear panel between the fixed rear posts: it is opened for LOADING so that the top-hinged door can swing up and the rails can extend 1200 mm rearward without removing the cage, and is closed and latched for driving. The fibre bobbin is on the capsule roof at the rear, inside the cage (doc 05); the fibre leaves through the roller fairlead in the gate top rail (section 2a). Panel masses sum to 2 x 67.2 + 93.0 + 2 x 43.2 = 313.9 kg; the hull brackets are inside the 12.0 kg/m2 areal allowance.

Standoff change (V5): the V5 blast decision (doc 17 section 12) moved the side cage out to 0.60 m (up to the OAW bound of 2.25 m) and the roof cage up to 0.50 m (the OAH bound of 2.262 m, set by the 2.280 m 20 ft container door with the mast kit removed). The cage mass rose from 268 to 314 kg (+46 kg: roof panel 76 to 93 kg, net 17 to 20 kg). The end standoff stays at 0.40 m; no owner option covers it. The roof standoff leaves 18 mm of container door-height clearance (doc 09).

### 2a Rear loading gate, bay standoff hood and fibre fairlead

The gate replaces the cage rear panel between the fixed rear posts. Frame SHS 40 x 40 x 3 top (hinge) rail, bottom rail and 2 stiles, slats 30 x 5 at 60 mm pitch (55 mm clear gap, as the panels); top-hinged on 2 knuckles under the cage roof rear rail; opens outward and up to 90 deg and latches open; latches closed for driving. The gate's CAD geometry for the V5 roof standoff (hinge line height, open position, swing clearance to the rear battery bay lid, door interaction, gate bottom rail to the bay lid): see `cad/README.md`. At V4 the swing cleared the rear bay lid by only 8.9 mm (tolerance-critical); the V5 value is a CAD value.

Fibre fairlead (V5, doc 05): a roller fairlead of 40 mm radius in the gate top rail at x -1.681 m (the cage rear plane), fed from the roof bobbin (x -1.060 m) through a guide tube of 50 mm bend radius; design minimum bend radius 30 mm = 4 x the 7.5 mm G.657.A2 minimum (`electrical.json` `fibre`; D-54, D-55). The fairlead (0.6 kg, `params.m_fibre_fairlead_kg`) is in the gate BOM line. The fibre passes the fairlead with the gate closed; with the gate open (LOADING, vehicle stationary) the fibre path rotates with the gate, so the guide tube shall accommodate the 90 deg swing without a bend below 30 mm (DESIGN INTENT; route: see `cad/README.md`).

| Item | Value | Source |
|---|---|---|
| Mass, BOM | 7.7 kg: frame, hinges, latch and fibre roller fairlead (`bom.csv` "Cage rear loading gate", `params.m_cage_gate` 7.1 kg + fairlead 0.6 kg, x = -1.68 m in `mass_distribution`); its slats are inside the cage areal mass | `bom.csv` |
| Below the gate | no fixed rear bottom rail; below the gate the rear battery bay, which extends behind the cage rear plane, is covered by the bay standoff hood carried on the gate (below) | CAD |

**Rear bay standoff hood (FINAL ENGINEERING PASS, `spec.json` `bay_hood`, `structural.json` `cage.bay_hood`).** The rear battery bay (650 mm long) stands behind the cage rear plane. It is covered by a hood of the same 30 x 5 slat at 60 mm pitch and net as the cage (12.8 kg/m^2) on an SHS 40x40x3 frame, carried on the loading gate (bolted to the gate bottom rail and a gate cross rail at the hood top level) so that it swings up and aft with the gate; a fixed hood would block the gate and the litter rails.

| Item | Value | Source |
|---|---|---|
| Rear panel | 0.40 m behind the bay rear face (the end standoff), x -2.341 m | `bay_hood.standoff_rear_m`, `x_m` |
| Top panel | 0.50 m above the bay lid (the roof standoff; the lid is a top-attack face), z 1.250 m | `standoff_top_m`, `z_top_m` |
| Side panels | at abs(Y) 0.500 m (35 mm from the band), from z 0.780 m up | `y_half_m`, `z_side_bottom_m` |
| Rope passage | full width only above the tow-rope line + 35 mm (z 0.705 m); below it a central tongue of half-width 0.3712 m down to z 0.500 m, 35 mm perpendicular to the ASSUMED 24 mm rope at 0 / +/-10 deg | `bay_hood` |
| Area / mass | 1.978 m^2, 27.81 kg incl. the gate cross rail 2.50 kg (BOM line "Rear bay standoff hood on the loading gate") | `bay_hood.mass_kg` |
| Frame check | as the cage roof members at 3 g: utilisation 0.031 | `cage.bay_hood` |
| Gate moment | at 90 deg open 643 N m (hood 317 + gate 326 N m), hand force 446 N at the bottom rail without an assist; closed, the hood holds the gate against its stops (104 N m) | `cage.bay_hood` |
| Not covered | an unslatted strip each side of the tongue (0.0162 m^2 each; bay rear face strip beside the tongue, behind the tow lugs: rope passage, no slats (gap > the 85 mm PG-7 caliber)); the bay sides; the hood and bay are not in the blast screening of doc 17 | `bay_hood.bay_rear_unprotected_notches_m`, `cage.bay_hood.not_covered` |

Gate swing (5 to 90 deg) and gate-open clash checks include the hood; hood to the band, tow frame, shackle, rope and bay clearances: `cad/README.md` section 7.

**FM-CAG-011** (V5 final, re-baseline) The rear battery bay behind the cage rear plane shall be covered by a slat-and-net standoff hood carried on the loading gate, with its rear panel at the end standoff and its top panel at the roof standoff, its sides 35 mm from the band, and a tongue that keeps 35 mm to the tow rope at 0 and +/-10 deg so that the gate closes with the rope attached. CALCULATED (geometry, frame check; CAD swing and clearances). The uncovered strip beside the tongue and the bay sides are accepted limitations; the gate hinges, latches and an opening assist for the heavier gate are NOT designed (OPEN; T-GATE-02).

**FM-CAG-008** The rear loading gate shall be opened before the rear door and closed after it (doc 06 FM-MED-031, FM-ICD-010 sequence); it shall latch in the open and in the closed position, and it shall carry the fibre roller fairlead (r 40 mm) in its top rail with the guide tube from the roof bobbin keeping every bend at or above 30 mm through the gate swing. CALCULATED (fibre bend radii, D-54, D-55; CAD swing and clash checks: `cad/README.md`); latch, hinge and fairlead hardware DESIGN INTENT.

### 2b Front module: FPV net cover and genset guard

The genset front module (doc 04 section 10) stands ahead of the front panel, outside the slat cage, and is not covered by slats. It carries its own light protection (`bom.csv`; structure checked in doc 03 section 12):

| Item | Value | Source |
|---|---|---|
| Front-module FPV net cover | net on a light frame over the genset, winch and cooling kit, closing the top, sides and front of the module, with low side skirts back to the hull end plate under the cage line; 10 kg (ASSUMED, `params.m_front_net_cover`, x = 1.98 m) | `bom.csv`; CAD envelope `cad/README.md` |
| Genset guard (V5, sized) | S355 SHS: front rails 70 x 70 x 4 (bottom and middle) and 40 x 40 x 3 (top), front posts 60 x 60 x 4, aft posts and top longitudinals 40 x 40 x 3; 6.91 m, 38.72 kg; utilisations: front rails 0.7212, front posts 0.7926 (V4 40 x 40 x 3 tubes would have been 3.11 and 2.44) | `front_module.guard`, `front_module_mass.guard_members` |
| Guard welds | front post base 3 mm throat, utilisation 0.7123; guard rail to post 0.3321; aft post base 0.0459 (EN 1993-1-8 directional method) | `front_module.welds`, D-45 |
| Deck | 6 mm 6082-T6 aluminium plate 1.03 x 1.06 m, 17.69 kg; carries the cooling kit, fuel tank and net-cover feet only (utilisation 0.2723, fuel_tank) | `front_module.deck` |
| Guard and deck, BOM | "Front-module genset guard and deck" 56.4 kg (deck 17.69 + guard 38.72; V4 30 kg ASSUMED, V5 first pass 61.1 kg) | `bom.csv`, `front_module_mass` |
| Winch fairlead | on the winch line at x 2.261 m, 0.200 m above the deck top (Z 0.706 m); the rope passes through the net at the fairlead; rope within 25 deg of the vehicle axis (procedure limit) | `front_module.fairlead`, doc 03 section 11.6 |
| Front tow eyes | at the module rail tips (hole x 2.355 m), reached through a slit in the net (slit not designed); towing within 10 deg of the vehicle axis (FM-CHS-025); not to be used for towing or recovery until structural defect D3 (front rail-to-hull bolts, README section 6) is closed | `front_module.tow_eye_rails`, doc 03 section 11.6 |

The net is an FPV (drone) net: it is meant to stop or pre-detonate small FPV drones before they reach the genset. It is not RPG protection and no slat geometry is claimed for it. Guard post position against the rail tips: the weld check assumes the post base on the rail; CAD positions: see `cad/README.md`.

**FM-CAG-009** The front module shall carry an FPV net cover over its top, sides and front and a steel guard frame round the genset; neither shall be credited with any shaped-charge, fragment or blast protection. DESIGN INTENT for the net (no effectiveness figure); guard members and welds CALCULATED at utilisation <= 0.8 (doc 03 FM-CHS-020).

**FM-CAG-001** The cage shall stand 600 mm off the side walls, 500 mm off the roof and 400 mm off the end walls (measured to the armour plate), with no point of the cage closer than 350 mm to any capsule steel after installation tolerance. DESIGN INTENT. The capsule stiffeners stand outside the armour (doc 02 section 4) and locally reduce the clear distance from the slats to the stiffener outer flange: about 477 mm on the side walls (600 mm standoff plus the 15 mm stiffener allowance in the capsule envelope, less the 138 mm projection), 436 mm on the roof (seven 64 mm deep transverse stiffeners, `capsule.roof_stiffener.clear_standoff_to_flange_mm`) and 336 mm on the front end wall (one 64 mm mid-height stiffener, `capsule.front_end_wall_stiffener.clear_standoff_to_flange_mm`). Only the front end wall is below the 350 mm figure of this requirement; it is recorded as a deviation in section 10; no analysis shows it is acceptable.

## 3 Slat pitch rationale

The PG-7 family warheads have a caliber of 85 mm (PG-7V) and 93 mm (PG-7VL). Open-literature slat-armour practice sets the clear gap below the warhead caliber so that the body of the round cannot pass between slats, while keeping the gap large enough that a slat edge strikes the thin ogive region between the nose and the body rather than the base.

| Ratio | Value |
|---|---|
| Pitch / PG-7 caliber (60 / 85) | 0.71 |
| Clear gap / PG-7 caliber (55 / 85) | 0.65 |
| Clear gap / PG-7VL caliber (55 / 93) | 0.59 |

**FM-CAG-002** Slat pitch shall be 60 mm with 5 mm slats, giving a 55 mm clear gap, 0.65 of the PG-7 caliber and 0.59 of the PG-7VL caliber. CALCULATED (geometry only, `cage`). The pitch gives no effect against rounds arriving parallel to the slats or against threats smaller than the gap; horizontal slats are used on sides and ends, with the roof panel slatted across the vehicle axis.

## 4 Frame member sizing

Frame: square hollow section 40 x 40 x 3 mm, 6082-T6, welded with 5356 filler. Section properties and the roof longitudinal check under self weight plus 2 g vertical (3 g total) are from `structural.py`.

| Quantity | Value |
|---|---|
| Section area / second moment / modulus | 444 mm2 / 101 972 mm4 / 5099 mm3 |
| Frame mass per metre | 1.20 kg/m |
| Roof panel mass (slats + net, 3.362 x 2.162 m, 12.8 kg/m2) | 93 kg |
| Line load per top longitudinal, 3 g | 442 N/m: half the roof panel mass (46.5 kg over 3.362 m = 13.8 kg/m) plus the longitudinal's own mass (1.20 kg/m), x 9.81 x 3 g. Side-panel mass is carried on the lower hooks, not by the roof longitudinals. |
| Span 1.12 m (posts at thirds): moment / stress / deflection | 69.4 N m / 13.6 MPa / 1.3 mm |
| Span 1.68 m (one post lost): moment / stress / deflection | 156.3 N m / 30.7 MPa / 6.4 mm |
| Allowable, 6082-T6 heat-affected zone | 110 MPa (parent 250 MPa) |
| Utilisation, HAZ, with / without posts | 0.12 / 0.28 |

**FM-CAG-003** Frame members shall be 40 x 40 x 3 6082-T6 SHS with posts at 1.12 m pitch; the frame shall remain within the HAZ allowable with any one post removed. CALCULATED (`cage.frame`, `cage.beam_*`). The 2 g case is a transport and rough-terrain inertia case; it is not an impact or blast case. The 0.60 m side standoff lengthens the roof cross members and the side brackets; the cross members and brackets are not checked (OPEN). Slats are riveted to the frame with 5 mm aluminium blind rivets at 150 mm pitch and are not structural.

## 5 Quick-release pin interface

Each panel hangs on welded hull brackets (lower hooks carry the panel weight) and is held by quick-release pins with a ball-lock and lanyard, 12 mm diameter, 12 pins for the whole cage: 2 per side panel at the top (4), 2 per end panel (4), 4 on the roof (4). This section is the master for the cage attachment; document 09 FM-ICD-008 and FM-ICD-021 refer to it.

| Quantity | Value |
|---|---|
| Load per pin, cage mass at 3 g, 12 pins | 770 N |
| Double-shear capacity, 12 mm pin at 300 MPa | 67.9 kN |
| Utilisation | 0.011 |

**FM-CAG-004** Pins shall be 12 mm ball-lock quick-release type in double shear, removable without tools by one person wearing gloves. CALCULATED (`cage.qr_pins`). Pin capacity is set by handling and bracket wear, not by load; the brackets on the hull shall be welded to the chassis side rails and the roof corner pads, never to the Armox capsule plate within the high-threat zone (FM-STR-008). The side brackets now cantilever 0.60 m from the side walls; their bending is not checked (OPEN).

## 6 Net specification

| Item | Value |
|---|---|
| Material | Knotless HDPE (high-density polyethylene), UV-stabilised, 2.5 mm braided cord |
| Mesh | 50 mm square |
| Areal density | 0.8 kg/m2 (`params.net_areal_kg_m2`) |
| Net mass | 20 kg over 24.53 m2 (`cage.net`) |
| Attachment | Laced to the outer slat edges with 4 mm HDPE cord at 100 mm pitch, perimeter edge rope 6 mm |
| Colour | Olive or tan; no reflective finish |

**FM-CAG-005** A 50 mm knotless HDPE net shall be laced over every slatted panel to catch small objects that the 55 mm gap would pass, and shall be replaceable panel by panel. DESIGN INTENT. The net adds entanglement, not structural strength; it degrades under UV and shall be inspected weekly and replaced at any 100 mm tear.

## 7 Replacement procedure

The cage is a consumable. A damaged panel is replaced, not repaired, in the field.

1. Vehicle stationary, drive disabled, rear door closed.
2. Close and latch the rear loading gate first (its own removal is not defined: the hinge detail is not designed). Pull the lanyards of the affected panel's pins (2 to 4 pins).
3. Two people lift the panel off its lower hooks (side panel 3.362 x 1.562 m, about 67 kg with net; roof panel 93 kg, which is heavy for two people overhead: a third person or a lifting aid is recommended, T-MNT-02).
4. Hang the spare panel on the lower hooks, align the upper bracket holes, insert pins, check ball-lock engagement by pulling each pin.
5. Check the standoff (600 / 500 / 400 mm) at four points with the go gauge for that face.
6. Record the change in the vehicle log.

**FM-CAG-006** Any single panel shall be exchangeable by two people in under 20 minutes without tools (T-MNT-02, document 10); one spare set of side and roof panels shall be held per two vehicles. DESIGN INTENT (timed trial in document 10).

## 8 Effectiveness statement

Open-literature reporting on slat armour against RPG-7 family rounds gives a defeat or degrade rate of roughly 50 percent, depending on angle of arrival, slat geometry and the round variant. This package uses that figure as the planning value (`cage.effectiveness_open_literature` = 0.5) and claims nothing higher.

**FM-CAG-007** The cage shall be treated in all planning as reducing, not preventing, shaped-charge effect, with no more than a 50 percent planning value. OPEN; no test has been performed and no live-fire test is scheduled in this package. The cage has no stated effect against tandem warheads, top-attack munitions, kinetic rounds or fragments, and the slats themselves are a secondary fragment source.

### 8a Blast protection limit behind the cage (V5, doc 17)

An FPV HE warhead that bursts on the cage or its net loads the capsule face behind it at the cage standoff. The SDOF screening of doc 17 (Kinney-Graham x 1.30, normal reflection, worst burst distance from the cage out to 3 m, no attenuation credited to the cage or net) gives the published protection limit per face, as the largest charge in kg TNT equivalent:

| Face | Standoff | Moderate damage | Heavy damage / no breach | Reference threat | Result at the reference threat |
|---|---|---|---|---|---|
| Roof | 0.50 m | 0.056 (stiffener-governed; plate fields 1.11) | 0.15 (plate fields 1.71) | 1.5 kg | plate fields within no breach; roof stiffeners beyond it |
| Sides | 0.60 m | 0.090 | 0.21 | 0.5 kg | beyond no breach |
| Ends | 0.40 m | 0.021 (front end-wall stiffener; plate fields 0.062) | 0.049 (plate fields 0.42) | 0.5 kg | beyond no breach |
| Rear door | 0.40 m | 0.049 | 0.25 | 0.5 kg | beyond no breach |

The statement that the capsule behind the cage stops 1 to 3 kg FPV HE warheads is withdrawn. The cage holds an FPV burst at the standoff; it does not by itself make the capsule survive the reference charges. This is a screening model, not a test; it does not predict Armox 600T fracture and ignores fragments (doc 17 section 1).

**FM-CAG-010** (V5) The cage shall not be credited in any protection statement with more than holding the burst point of an FPV warhead at the face standoff (0.60 / 0.50 / 0.40 m); the protection of the capsule behind it shall be stated as the per-face limit of doc 17 section 10. Rule; CALCULATED limits (D-60).

## 9 Claim matrix

| Threat | Cage contribution | Status |
|---|---|---|
| PG-7V (85 mm) | Geometry 0.65 of caliber | DESIGN INTENT, planning value 50 % |
| PG-7VL (93 mm) | Geometry 0.59 of caliber | DESIGN INTENT, planning value 50 % |
| Tandem (PG-7VR) | none | NOT CLAIMED |
| Small munitions < 55 mm | net only | NOT CLAIMED |
| KE and fragments | none | NOT CLAIMED |
| FPV HE warhead on the cage | holds the burst at 0.60 / 0.50 / 0.40 m; capsule limit per face section 8a | Capsule: CALCULATED (screening) limit; reference threats NOT CLAIMED |
| Frame survival at 3 g | utilisation 0.12 / 0.28 | CALCULATED |
| Front-module FPV net cover (section 2b) | net only, FPV drones | NOT CLAIMED (no effectiveness figure) |

## 10 Open items and limitations

1. No FEA of the cage frame or brackets; the beam check is a simply-supported hand calculation for one load case. The longer side brackets (0.60 m standoff) and the wider roof cross members are not checked.
2. No live-fire test; the 50 percent figure is open literature, not a measurement on this geometry. The only blast analysis is the SDOF screening of doc 17 (section 8a): no face meets its FPV reference threat at moderate damage; the cage and net are credited with no attenuation.
3. The 60 mm pitch was fixed by the project brief; the standoffs were set at V5 by the blast decision within the OAW and OAH bounds, not by an optimisation against shaped charges.
4. Slat section 30 x 5, rivet pitch, pin count and bracket detail are design assumptions; the 2 g inertia case is not a strike case.
5. Net, cord, pins, rivets and SHS are generic categories, not part numbers.
6. Added width (cage 2.162 m, set by the 0.60 m side cage; overall width 2.210 m over the tracks), added height (cage roof at 2.262 m, the vehicle OAH, at the 2.262 m bound; 18 mm container door clearance) and the uncovered floor are accepted limitations. The genset front module ahead of the cage (630 mm, overall length 4.652 m) is not covered by the slat cage; it has only the FPV net cover and the guard frame (section 2b).
7. No cost estimate.
8. Overwatch mast: it stands on a 0.50 m stub post on the capsule roof (1.762 m) that passes through a framed opening in the cage roof panel; the stub top is level with the cage roof at 2.262 m. The mast loads (352.6 N m at the stub base at the design gust, `mast.json` `wind.M_base_nm`) go into the capsule roof, not the cage frame. The framed opening is OPEN: it shall leave a gap to the stub of less than 85 mm (the PG-7 caliber), its framing shall restore the cut slats and the roof longitudinal check of section 4, and the panel shall lift off over the stub (or the stub shall be removable) for a roof panel swap. None of this is designed or analysed. The mast kit is removed and crated for 20 ft container transport (FM-ICD-038).
9. Capsule stiffeners reduce the local standoff (deviation from FM-CAG-001): front end wall 336 mm (one 64 mm deep mid-height stiffener at the 400 mm end standoff), below the 350 mm minimum. Sides about 477 mm and roof 436 mm are above it. Whether a shaped charge initiated at the slats and striking a stiffener flange is worse than one striking the plate is OPEN; no analysis or test addresses it.
10. Rear loading gate (section 2a): CAD geometry, swing and clash for the V5 roof standoff, and the fibre guide-tube route through the gate swing, are CAD values (`cad/README.md`); hinge, latch and fairlead hardware are not modelled and their loads are not calculated; the gate frame is not in the section 4 frame check. The gate must open before the door; the order is procedural only (doc 06). A gate left open or unlatched leaves the rear door without slat cover. Below the gate the rear bay is covered by the standoff hood on the gate, except an unslatted strip each side of the tow-rope tongue and the bay sides; the hood makes the gate heavier and the hinges, latches and opening assist are not designed (FM-CAG-011).
11. Front module (section 2b): the FPV net cover (10 kg) is an ASSUMED mass with no effectiveness figure; the guard and deck are sized (56.4 kg, module maximum utilisation 0.7926); the weld check assumes the guard front-post bases on the rails (CAD, `cad/README.md`); the module rails (RHS 90 / 190 / 4) are carried in the chassis line. The front tow eyes sit at the rail tips and are reached through a slit in the FPV net (slit not designed); towing within 10 deg of the vehicle axis only (doc 03 FM-CHS-025), and not at all until structural defect D3 (front rail-to-hull bolts, README section 6) is closed. Exhaust, intake, fuel tank and front tow eye positions: see `cad/README.md`.
12. Roof panel 93 kg: heavy for a two-person overhead swap (FM-CAG-006 not yet timed).
13. No test of any kind has been performed.
