Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Mathematical Proofs

| Field | Value |
|---|---|
| Document | FM-DOC-15 |
| Revision | V5 final (re-baseline): structure regenerated from `model/proofs.py` and `model/proofs_report.json`; the results tables are generated from the report, one section per claim function; new functions Stability and Hull local checks (FE); the suspension section describes the trailing arm and coil-over station of the re-baseline (doc 03 is the master) |
| Date | 2026-11-05 |
| Source of numbers | `model/proofs_report.json` (output of `model/proofs.py`); the published values it tests come from `model/spec.json`, `structural.json`, `electrical.json`, `mast.json`, `plate_fe.json`, `blast_sdof.json` and `bom.csv` |
| Status | 1528 claims: 1384 PASS, 0 FAIL, 144 AXIOM (assumed inputs); 83 design-rule checks, 0 FLAG. Nothing in this document has been built or tested. |

Freshness check at rendering: all 17 claims whose published value is read from a named model JSON key match the current model JSON files.

## 1 What "proof" means in this package

A proof here is a demonstration that a published figure follows from the stated inputs under the stated model. Nothing more is claimed.

1. **EXACT** claims follow from their inputs by algebra or geometry alone. If the inputs are right, the figure is right.
2. **MODEL** claims follow from a named engineering model: Roark plate formulas, Euler-Bernoulli beams, Rowland mean maximum pressure, single-degree-of-freedom transmissibility, Kinney-Graham free-air blast, Biggs / UFC 3-340-02 equivalent SDOF, EN 13906-1 helical springs, ISO 76 and ISO 281 bearing ratings, EN 1993-1-8 bolt, weld and pin-plate rules, EN 1993-1-1 lateral-torsional buckling, the IEC 60364-5-52 ampacity table, a well-mixed CO2 mass balance, a steady-state heat balance, static tipping, and so on. Such a proof is only as good as the model. A PASS shows that the arithmetic and the model were applied correctly. It does not show that the model describes the vehicle.
3. **ASSUMED** entries are axioms: inputs that cannot be proven, only chosen, measured or looked up. Every axiom any claim uses is listed in section 33, so the reader can see what the package rests on. An axiom is reported as FAIL if two package files declare it differently.

**Nothing in this document proves ballistic, blast, mobility, sensor, thermal or life-support performance in the field.** The blast screening (section 30) is a model with a stated uncertainty factor, not a test, and its own result is that the capsule does **not** survive the reference FPV HE threats within the no-breach threshold on most faces. The mean maximum pressure (47.9 kPa in the current model) is an index, not a sinkage prediction. The cell temperature with the cooling kit (39.5 °C in the current model) is a steady-state model output. Only the tests of doc 10 can establish field performance. No test has been run.

**Independence.** `proofs.py` imports only the Python standard library (`csv`, `json`, `math`, `os`, `sys`). Nothing from `calc.py`, `structural.py`, `electrical.py`, `mast.py`, `plate_fe.py` or `blast_sdof.py` is imported or called. It reads their published outputs (`spec.json`, `structural.json`, `electrical.json`, `mast.json`, `plate_fe.json`, `blast_sdof.json`, `bom.csv`) for two purposes only: the inputs they declare, and the published values under test. Every recomputation is written again inside `proofs.py`. Stated departures: the plate FE cross-check and the hull local FE checks are a second numerical method whose verdicts `proofs.py` reads (sections 9 and 31); the 2D clearance model of the suspension (band polygon, part shapes, travel states, neighbours) is not re-implemented, and its published minima are checked against the rules as design-rule checks (section 16); the blast SDOF response is integrated independently of `blast_sdof.py` (section 30).

**Tolerance.** max(0.5 % of published, half unit of published last digit) unless stated. In formula form, a numerical claim passes if $|x_{\text{pub}} - x_{\text{rec}}| \le \max(0.005\,|x_{\text{pub}}|,\ \tfrac12 u)$, where $u$ is one unit in the last published digit. A wider tolerance is stated in the claim's own row (column Published / Recomputed, and the claim text). An inequality or boolean claim has no tolerance.

**Design-rule checks (D-nn).** Conditions the design basis implies but no single figure states, reported as OK or FLAG and kept apart from the claims. Flagged checks in the report: none.

## 2 How to run

```
cd model
python3 calc.py && python3 structural.py && python3 electrical.py && python3 mast.py
python3 plate_fe.py          # FE cross-check of the plate fields and the hull local checks
python3 blast_sdof.py        # blast SDOF screening, writes blast_sdof.json
python3 proofs.py            # one line per claim and check, summary, writes proofs_report.json
python3 proofs.py --md       # prints the Markdown results table instead
python3 audit_crosscheck.py  # heuristic scan of the documents for stale headline numbers
```

`proofs.py` writes `proofs_report.json` next to itself and exits with status 1 if any claim fails. It uses only the Python standard library and is deterministic. The tables of sections 4 to 32 are generated from `proofs_report.json`: after any model change, re-run `proofs.py` and regenerate this document, otherwise the tables describe an older model (see the freshness check at the top).

## 3 Notation

SI units throughout, except where a published figure uses kW, kWh, km, km/h, mm, kPa or ppm. $g = 9.81\ \mathrm{m/s^2}$. $m$ is gross mass and $W = mg$. Charges $W_c$ in kg TNT equivalent; scaled distance $Z = R/W_c^{1/3}$ in m/kg$^{1/3}$. Each table row gives the claim ID, the claim, its kind, the published value, the value `proofs.py` recomputed, the unit and the result. Claim and check IDs are assigned in the order `proofs.py` runs; they are renumbered whenever claims are added and do not carry over between revisions.

**Efficiency chain.** Motor ratings are shaft power. $\eta_{\text{drive}} = \eta_{\text{mi}}\,\eta_{\text{fd}}$, motor-inverter times final drive (section 18).

**Two hotel loads.** Battery-only cases carry the hotel load without the cooling kit; with the genset running the cooling kit is added. The kit is load-shed priority 1 and never fed from the battery (sections 20 and 21).

## 4 Casualty carriage: litter fit

Litter envelope (STANAG 2040) against the cell length and width; upper bed height from the stack pitch; clear height above each litter against the 350 mm minimum. The rear-door loading height is design-rule check D-01.

Claims of function "Casualty carriage" in `proofs_report.json`: 15 (9 PASS, 0 FAIL, 6 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-007 | Litter length fits the cell: L_litter <= L_cell | EXACT | True | True |  | PASS |
| C-008 | Litter width fits the cell | EXACT | True | True |  | PASS |
| C-009 | Upper bed = lower bed + pitch | EXACT | 600 | 600 | mm | PASS |
| C-010 | Lower litter underside above the floor: z_low - t_bed >= 0 | EXACT | True | True |  | PASS |
| C-011 | Clear height above LOWER bed = pitch - t_bed (to underside of upper litter) | EXACT | 390 | 390 | mm | PASS |
| C-012 | Clear height above UPPER bed = H_cell - z_up (to ceiling) | EXACT | 400 | 400 | mm | PASS |
| C-013 | Clearance above lower bed >= 350 mm | EXACT | True | True |  | PASS |
| C-014 | Clearance above upper bed >= 350 mm | EXACT | True | True |  | PASS |
| C-015 | Loading rail height = clearance + pan depth | EXACT | 700 | 700 | mm | PASS |

Axioms of this function (ASSUMED inputs): C-001 litter envelope L x W = 2290 mm (x 560 mm), C-002 lower litter bed height above floor = 150 mm, C-003 litter tier pitch = 450 mm, C-004 litter bed+frame depth t_bed = 60 mm, C-005 required clear height above each bed = 350 mm, C-006 cell internal height = 1000 mm.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-01 | Casualty carriage | Loaded litter at the lower (loading) rail height passes the rear door: lower bed + 300 mm casualty <= sill + door height | OK | casualty top 450 mm vs aperture top 730 mm above floor; the upper rail set drops to the lower height for loading (doc 08 sec. 2) |

## 5 Mass budget and closure

Every mass line is recomputed from its geometry: capsule plates and explicit stiffeners, cage per face, front module, rear bay and its hood, and, from the re-baseline, the chassis line by line from the parametric geometry (hull V plate and side strips, frame beams, track modules, road wheels, sprockets and idlers, bearings, suspension stations, module mounts, hull hard points, tow eyes and the rear tow frame). The battery is chosen as the least fixed point of the gross-mass loop: the smallest cell count whose usable energy covers the generator-failure return at the gross mass that cell count produces. Closure: the `bom.csv` lines must sum to the published gross.

$$m = 1.05\,\Big(\sum_i m_i + m_{\text{batt}}(m)\Big)$$

Claims of function "Mass budget" in `proofs_report.json`: 130 (110 PASS, 0 FAIL, 20 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-018 | Overhang = front module 0.63 m + rear extremity behind the cage (max of the track end L/2 + 0.436 + 0.22, rear bay, rear lug tip, bay hood rear panel; - cage/2) = 0.660 m | EXACT | 1.29 | 1.29 | m | PASS |
| C-022 | Capsule surface area 2(LW+LH+WH) | EXACT | 11.3 | 11.3 | m2 | PASS |
| C-023 | Capsule steel mass rho\*(A_roof t_roof + A_rest t_wall) | EXACT | 568 | 567.555 | kg | PASS |
| C-024 | Capsule liner mass A\*10 kg/m2 | EXACT | 113 | 113 | kg | PASS |
| C-025 | Capsule armour mass 1.04\*(steel+liner) | EXACT | 708 | 707.777 | kg | PASS |
| C-026 | Capsule stiffeners, explicit: side (3L + 2 x 0.65) + roof n x W + front n x W, x (web + flange) x rho, + 8 tripping brackets | EXACT | 116.5 | 116.46 | kg | PASS |
| C-027 | BOM line 'Capsule stiffeners' = explicit stiffener mass | EXACT | 116.5 | 116.46 | kg | PASS |
| C-028 | Tripping brackets: 2 hatch L stiffeners x 4 = 8 brackets | EXACT | 8 | 8 | - | PASS |
| C-029 | Tripping bracket mass each 0.5 h_w (b_f - t_w) t rho | EXACT | 0.196 | 0.195936 | kg | PASS |
| C-030 | Tripping brackets total (included in the stiffener line) | EXACT | 1.57 | 1.56749 | kg | PASS |
| C-033 | Rear battery bay box: (rear outboard + top) 6 mm Armox + (bottom + capsule-side front + sides) 3 mm S355 + 10 mm fire barrier on the capsule-facing (front) face | EXACT | 65.6 | 65.6003 | kg | PASS |
| C-034 | BOM line 'Rear battery bay box' = bay box mass | EXACT | 65.6 | 65.6003 | kg | PASS |
| C-036 | BOM line 'Cooling kit' = m_cooling_kit x fitted | EXACT | 14 | 14 | kg | PASS |
| C-040 | BOM line 'Front-module FPV net cover' = m_front_net_cover | EXACT | 10 | 10 | kg | PASS |
| C-041 | Capsule external length L + 2(6+10+15) mm | EXACT | 2.562 | 2.562 | m | PASS |
| C-042 | Capsule external height H + 2(6+10+15) mm | EXACT | 1.062 | 1.062 | m | PASS |
| C-044 | Capsule external width W + 2(6+10+15) mm | EXACT | 0.962 | 0.962 | m | PASS |
| C-045 | Cage envelope length L_ext + 2 end standoff | EXACT | 3.362 | 3.362 | m | PASS |
| C-046 | Cage envelope width W_ext + 2 side standoff | EXACT | 2.162 | 2.162 | m | PASS |
| C-047 | Cage envelope height H_ext + roof standoff | EXACT | 1.562 | 1.562 | m | PASS |
| C-048 | Cage area (5 faces, no floor) | EXACT | 24.53 | 24.5256 | m2 | PASS |
| C-049 | Cage + net mass A\*(12.0+0.8) | EXACT | 314 | 313.928 | kg | PASS |
| C-050 | Payload 2 x 95 + 60 | EXACT | 250 | 250 | kg | PASS |
| C-052 | Track centres = inner gap + band width | EXACT | 1.64 | 1.64 | m | PASS |
| C-054 | Track band length per side = polygon perimeter + pi (D - t_band) | EXACT | 9.1349 | 9.13494 | m | PASS |
| C-055 | Chassis line track_bands = 2 x band length x width x areal mass | EXACT | 416.553 | 416.553 | kg | PASS |
| C-057 | Chassis line hull_tub_plates = 2 V plates + 2 side strips + 2 pentagon ends, 6 mm S355 (CAD relations) | EXACT | 160.948 | 160.948 | kg | PASS |
| C-058 | Extension outline (front) = the drawn outline rule (point by point) | EXACT | True | True |  | PASS |
| C-059 | Extension side-plate area (front) = drawn outline minus the boss disc (0.5 mm grid) | EXACT | 0.0446 | 0.0445811 | m2 | PASS |
| C-060 | Extension outline (rear) = the drawn outline rule (point by point) | EXACT | True | True |  | PASS |
| C-061 | Extension side-plate area (rear) = drawn outline minus the boss disc (0.5 mm grid) | EXACT | 0.0267 | 0.0267216 | m2 | PASS |
| C-062 | Beam length per side = 2 x (L/2 + L_arm (cos theta_ride - cos theta_stop)) | EXACT | 2.8841 | 2.88409 | m | PASS |
| C-063 | Chassis line frame_beams = main RHS + 8 drawn extension plates + 4 boss rings + 8 boss end discs | EXACT | 122.255 | 122.252 | kg | PASS |
| C-064 | Wheel width = 150 mm x w / 0.43, rounded up to 1 mm (V5 band coverage kept) | EXACT | 199 | 199 | mm | PASS |
| C-066 | Road wheel mass = rubber + steel base band + A356 hub (rim, web, boss) | EXACT | 23.9912 | 23.9912 | kg | PASS |
| C-067 | Chassis line road_wheels = 10 x wheel | EXACT | 239.912 | 239.912 | kg | PASS |
| C-068 | Chassis line idlers = 2 x the same wheel (ASSUMED) | EXACT | 47.982 | 47.9825 | kg | PASS |
| C-069 | Chassis line sprockets = 2 x (2 discs at the bare wheel diameter + bars + flange) (ASSUMED) | EXACT | 41.961 | 41.9613 | kg | PASS |
| C-071 | Chassis line hubs_bearings = 10 x (45 mm spindle arm plane -> wheel outer face + 20 mm + 2 bearings + sundries + collar) + 2 idler stub axles with the same set | EXACT | 72.266 | 72.2661 | kg | PASS |
| C-072 | Chassis line tensioners = 2 x 10 kg (ASSUMED) | EXACT | 20 | 20 | kg | PASS |
| C-073 | Station mass parameter = the sized station (structural suspension.mass) | EXACT | 26.7905 | 26.7905 | kg | PASS |
| C-074 | Chassis line suspension_stations = 10 x sized station | EXACT | 267.905 | 267.905 | kg | PASS |
| C-075 | Bump-stop parameter = the sized internal bumper (structural suspension.mass) | EXACT | 0.0611 | 0.0611 | kg | PASS |
| C-076 | Chassis line bump_stops = 10 x sized bumper | EXACT | 0.611 | 0.611 | kg | PASS |
| C-077 | Module mount mass = riser + plate box (2 profile side plates, bottom, top, step, 2 ends) + seat (re-derived from the geometry) | EXACT | 7.9883 | 7.98798 | kg | PASS |
| C-078 | Chassis line module_mount_brackets = 8 x the sized mount (structural chassis.module_mounts) | EXACT | 63.904 | 63.9064 | kg | PASS |
| C-079 | Mount mass parameter = the sized mount | EXACT | 7.988 | 7.9883 | kg | PASS |
| C-080 | Module mount bolts M16 10.9: worst Table 3.4 interaction over V / LAT / LONG (re-derived) | MODEL | 0.4302 | 0.430173 | - | PASS |
| C-081 | Chassis line front_module_rails = both sized rails (structural front_module.rails) | EXACT | 34.846 | 34.846 | kg | PASS |
| C-082 | Rear tow frame mass = 2 ties + cross beam + 2 caps + 2 lugs (re-derived from the published geometry) | EXACT | 31.9673 | 31.9673 | kg | PASS |
| C-083 | Front tow lugs (2, drawn Type A outline) and end caps (2) masses = the calc.py inputs | EXACT | 4.18 | 4.17934 | kg | PASS |
| C-084 | Chassis line tow_eyes = rear tow frame + front lugs + front caps | EXACT | 36.147 | 36.1473 | kg | PASS |
| C-085 | Rear lug and shackle eyes (OD 48) >= 35 mm from the band inner edge: lug /Y/ + max(w/2, 24 mm) <= band edge - 35 mm | EXACT | True | True |  | PASS |
| C-086 | Rear tow-frame ties in the slot: >= 35 mm from the band inner edge | EXACT | True | True |  | PASS |
| C-087 | Rear lug tip inside the rear track end (OAL unchanged) | EXACT | True | True |  | PASS |
| C-088 | Tie-base backing area (pocket: /Y/ y_in .. side-strip face, V-plate inner face .. chord underside), midpoint rule | EXACT | 0.0094 | 0.00937919 | m2 | PASS |
| C-089 | Chassis line tow_base_backing = 2 backings + top chord - 2 tie cut-outs in the 6 mm end plate | EXACT | 14.712 | 14.7122 | kg | PASS |
| C-090 | Rear tow-frame ties end on the backing face (end-plate inner face) | EXACT | -1.275 | -1.275 | m | PASS |
| C-091 | Tie E I / L in plan (RHS, sharp corners) | EXACT | 180.4 | 180.413 | kNm/rad | PASS |
| C-092 | Tie-base classification EN 1993-1-8 5.2.2.5: S_j / (E I / L) vs 30 | EXACT | 52.1 | 52.1028 | - | PASS |
| C-093 | Under-floor bay outboard edge /Y/ (CAD relation: bay as deep as the pan allows outboard of the V, centre floored to 1 mm) | EXACT | 0.323 | 0.323 | m | PASS |
| C-094 | Knee-box web bay-side face = bay outboard edge + 11 mm (10 mm fixed-to-fixed rule + 1 mm) | EXACT | 0.334 | 0.334 | m | PASS |
| C-095 | Knee-box length = front end-plate inner face - (rear end-plate inner face + tow-base backing t) | EXACT | 2.525 | 2.525 | m | PASS |
| C-096 | Hard-point bulkhead cell area (web box face .. side-strip face, V-plate inner face .. top-plate underside), midpoint rule | EXACT | 0.0114 | 0.0114068 | m2 | PASS |
| C-097 | Hard-point bulkhead cell area in the end-liner zones (inside the liners), midpoint rule | EXACT | 0.0101 | 0.0100849 | m2 | PASS |
| C-098 | Inner-web section area (sloped foot), midpoint rule | EXACT | 0.0007 | 0.000684705 | m2 | PASS |
| C-099 | Bolting-block width along the slope (web box face .. side-strip face) | EXACT | 0.1816 | 0.181565 | m | PASS |
| C-100 | Bulkheads (both sides) = 2 x the synced count per side | EXACT | 16 | 16 | - | PASS |
| C-101 | Rear closure block section (/Y/ web face .. backing inner edge, V-plate inner face .. top-plate top face), midpoint rule | EXACT | 0.0059 | 0.00587133 | m2 | PASS |
| C-102 | Chassis line hull_hard_points = 2 top plates + 2 inner webs + bulkheads + blocks + 2 rear closure blocks + end liners (re-derived) | EXACT | 162.273 | 162.273 | kg | PASS |
| C-103 | Knee-box top plate >= 10 mm under the tow-base top chord | EXACT | True | True |  | PASS |
| C-104 | Rear module mount: seat aft edge at or forward of the tow-base backing face (hard-point rear support) | EXACT | True | True |  | PASS |
| C-105 | Chassis line fasteners_allowance = 5 %% of the itemised lines other than the bands (ASSUMED) | EXACT | 64.286 | 64.2861 | kg | PASS |
| C-106 | Chassis total = sum of the 16 lines | EXACT | 1766.56 | 1766.56 | kg | PASS |
| C-107 | BOM line 'Chassis' = the parametric chassis total | EXACT | 1766.6 | 1766.56 | kg | PASS |
| C-108 | Every chassis line carries a basis and a status (CALCULATED / CATALOG / ASSUMED / SIZED / CAD) | EXACT | True | True |  | PASS |
| C-109 | BOM line 'Winch cradle' = the sized cradle (structural front_module.winch_cradle) | EXACT | 26.3 | 26.304 | kg | PASS |
| C-110 | Winch-cradle mass parameter = the sized cradle | EXACT | 26.304 | 26.304 | kg | PASS |
| C-111 | BOM line 'Mud kit' = 20 + track guards 2 x (top run x w - ref top run x 0.40) x t x rho | EXACT | 47.9 | 47.9347 | kg | PASS |
| C-113 | BOM line 'Cage rear loading gate' = gate + fibre fairlead | EXACT | 7.7 | 7.7 | kg | PASS |
| C-114 | Bay hood rear panel at the END standoff behind the bay rear face (x = bay rear - 0.40 m) | EXACT | -2.341 | -2.341 | m | PASS |
| C-115 | Bay hood top panel at the ROOF standoff above the bay lid (z = 0.750 + 0.50 m) | EXACT | 1.25 | 1.25 | m | PASS |
| C-116 | Bay hood front = cage rear plane (gate outer face) | EXACT | -1.681 | -1.681 | m | PASS |
| C-117 | Bay hood half-width = band inner edge - 35 mm (band rule) | EXACT | 0.5 | 0.5 | m | PASS |
| C-118 | Bay hood tongue half-width: tongue edge 35 mm perpendicular to the ASSUMED 24 mm rope at -10 deg (axis through the lug pin), at the panel outer plane | EXACT | 0.3712 | 0.3712 | m | PASS |
| C-119 | Bay hood rear panel full width from the rope line + rope radius + 35 mm | EXACT | 0.705 | 0.705 | m | PASS |
| C-120 | Bay hood area = top + rear upper + tongue + 2 sides | EXACT | 1.9776 | 1.97759 | m2 | PASS |
| C-121 | Bay hood mass = area x (cage areal + net areal) + gate cross rail SHS 40x40x3 6082 | EXACT | 27.8091 | 27.8091 | kg | PASS |
| C-122 | BOM line 'Rear bay standoff hood' = hood mass | EXACT | 27.8 | 27.8091 | kg | PASS |
| C-123 | Bay hood: rope clearances (tongue: 35 mm, its half-width rounded down to 0.1 mm, so 35.0..35.1; panel above = 35 mm), sides above the rope | EXACT | True | True |  | PASS |
| C-124 | Bay rear face strip not behind slats (each side, rope passage beside the tongue) = (bay half-width - tongue) x (rope rail - bay bottom) | EXACT | 0.0162 | 0.016154 | m2 | PASS |
| C-125 | Front-module deck 6 mm x 1.03 x 1.06 m x 2700 | EXACT | 17.69 | 17.6872 | kg | PASS |
| C-126 | Front-module guard: sum n l (a\^2 - (a-2t)\^2) rho over the members | EXACT | 38.72 | 38.7162 | kg | PASS |
| C-127 | BOM line 'Front-module genset guard and deck' = deck + guard (V5 derived, V4 30 kg ASSUMED) | EXACT | 56.4 | 56.4034 | kg | PASS |
| C-129 | BOM line 'Genset adapter bars (2 x S355 flat)' = 8 kg | EXACT | 8 | 8 | kg | PASS |
| C-130 | Adapter flats as specified (2 x 1000 x 25 x 20 mm S355) are within the 8 kg line | EXACT | True | True |  | PASS |
| C-135 | Selection map Ah -> Ah is monotone non-decreasing (no two-cycle possible) | EXACT | True | True |  | PASS |
| C-136 | Least fixed point: smallest self-consistent standard cell | EXACT | 125 | 125 | Ah | PASS |
| C-137 | Next smaller cell does not cover its own (lighter) vehicle | EXACT | True | True |  | PASS |
| C-138 | Battery mass follows the fitted pack: 108 x 3.2 V x Ah / 150 Wh/kg | EXACT | 288 | 288 | kg | PASS |
| C-139 | Gross mass (fixed + battery) x 1.05 | EXACT | 4638 | 4638.19 | kg | PASS |
| C-140 | Gross weight m g | EXACT | 45.5 | 45.5007 | kN | PASS |
| C-141 | Mass closure: BOM lines sum to gross (bom.csv) | EXACT | 4638 | 4638 | kg | PASS |
| C-142 | Mass closure: BOM gross equals spec gross | EXACT | 4638 | 4638 | kg | PASS |
| C-143 | Margin = 5 % of (fixed + battery), exact | EXACT | 220.87 | 220.866 | kg | PASS |
| C-144 | Load per track = gross / 2 | EXACT | 2319 | 2319.1 | kg | PASS |
| C-146 | Mast mass = 1.25 x rho x l_section x sum(pi/4 (OD\^2 - ID\^2)), 5 sections linear taper | EXACT | 16.71 | 16.7075 | kg | PASS |
| C-147 | Mast kit allowance >= mast + gimbal 1.5 + tilt base 5.0 + cabling 1.5 kg | EXACT | True | True |  | PASS |
| C-148 | Stub allowance >= stub tube (100x3, 0.50 m) + 0.7 kg flange/bolts | EXACT | True | True |  | PASS |
| C-149 | Stub allowance reconciles with the V5 CAD stub (tube 1.23 kg + 10/6 mm plates 1.09 kg, cad/README 7) within the 5 % gate | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-016 stiffener depth in wall build-up = 15 mm, C-017 front module length ahead of the cage (V5 CAD) = 0.63 m, C-019 V floor pan depth = 0.2 m, C-020 structure factor (V4: welds + rear-door hardware only) = 1.04, C-021 margin fraction = 0.05, C-031 tripping bracket plate thickness = 6 mm, C-032 ceramic-fibre fire barrier density = 320 kg/m3, C-035 cooling kit mass / electrical / cooling = 14 kg (600 W el., 1 kW cooling), C-037 genset mass (28.5 kW) = 270.75 kg, C-038 cage rear loading gate (hinges, frame, latch) = 7.1 kg, C-039 front-module FPV net cover on light frame = 10 kg, C-043 cage standoff side / roof / end (V5 FOLLOW-UP blast decision) = 0.6 m (roof 0.5 m, end 0.4 m), C-051 band inner gap (CAD PAN_SPAN, held) / band width = 1.07 m (band width 0.57 m; track centres = gap + width), C-053 track band areal mass = 40 kg/m2, C-056 pan plate / side drop (cad/build_cad.py PAN_T, PAN_SIDE_DROP) = 6 mm (drop 80 mm), C-065 road wheel: tyre section / base band / rubber density / hub rim, web, boss wall / A356 density = 51 mm (band 6 mm, rubber 1150 kg/m3, hub 8 / 12 / 10 mm, 2680 kg/m3), C-070 wheel bearings SKF 32009 X (catalogue) = 0.344 kg each (C 67 kN, C0 80 kN, d 45 x D 75 x T 20 mm), C-112 fibre roller fairlead in the gate top rail = 0.6 kg, C-128 genset adapter bars (2 x S355 flat, V5 FOLLOW-UP owner) = 8 kg, C-145 mast collars/locks/pads factor on bare tube = 1.25.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-02 | Mass budget | Module mounts: every utilisation <= 0.8 (bolts, V-plate bearing and punching, seat plate, box, riser, riser joint and welds); hull V-plate local bending: separate check (plate_fe.json module_mount_seats) | OK | max 0.790 (riser_welds) |
| D-03 | Mass budget | Rear tow frame: every utilisation <= 0.8 (plan portal, tie bases FIXED (ASSUMED), one eye at 2 W / both at W, 0 / +-10 deg; lug Tables 3.9 / 3.10 and base; lug-to-cap weld; cap bending / wall bearing; cap-to-tie, tie-to-backing and beam-to-tie welds), FIXED and SPRING bases (FINAL PASS); hull rear end plate: plate_fe.json tow_base | OK | max 0.796 (tie) |
| D-04 | Mass budget | Rear tow frame analysed for both the FIXED and the SPRING (FE stiffness) base | OK |  |

## 6 Armour: areal density and THOR floor

Areal density $\rho t$ per face; the floor thickness against the THOR penetration relation for the stated fragment.

Claims of function "Armour" in `proofs_report.json`: 8 (4 PASS, 0 FAIL, 4 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-154 | Wall areal density t\*rho + liner | EXACT | 57.1 | 57.1 | kg/m2 | PASS |
| C-155 | Roof areal density t\*rho + liner | EXACT | 72.8 | 72.8 | kg/m2 | PASS |
| C-156 | THOR mild-steel V50 floor, 6 mm, 20 mm FSP | MODEL | 221 | 221.257 | m/s | PASS |
| C-157 | THOR mild-steel V50 floor, 8 mm roof | MODEL | 287 | 287.138 | m/s | PASS |

Axioms of this function (ASSUMED inputs): C-150 steel density = 7850 kg/m3, C-151 wall/floor/end plate = 6 mm Armox 600T, C-152 roof plate = 8 mm Armox 600T, C-153 liner areal mass = 10 kg/m2.

## 7 Capsule plates: Roark bending checks

Roark Table 11.4 case 8a (all edges fixed, uniform pressure): $\sigma = \beta\,q\,b^2/t^2$, with $\beta$ interpolated in the aspect ratio $a/b$ (tolerance 2 %, stated in the rows).

Claims of function "Capsule plates" in `proofs_report.json`: 52 (47 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-162 | side wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 173 | 173.25 | MPa | PASS |
| C-163 | side wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.23 | 0.231 | - | PASS |
| C-164 | side wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 1.9 | 1.93728 | mm | PASS |
| C-165 | side wall 6 mm: w/t (small-deflection validity measure) | MODEL | 0.32 | 0.32288 | - | PASS |
| C-166 | side wall 6 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |
| C-167 | side wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 293 | 292.609 | MPa | PASS |
| C-168 | side wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.39 | 0.390146 | - | PASS |
| C-169 | side wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 5.5 | 5.51654 | mm | PASS |
| C-170 | side wall 6 mm: w/t (small-deflection validity measure) | MODEL | 0.92 | 0.919423 | - | PASS |
| C-171 | side wall 6 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |
| C-172 | side wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 692 | 691.556 | MPa | PASS |
| C-173 | side wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.92 | 0.922074 | - | PASS |
| C-174 | side wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 30.7 | 30.6878 | mm | PASS |
| C-175 | side wall 6 mm: w/t (small-deflection validity measure) | MODEL | 5.11 | 5.11464 | - | PASS |
| C-176 | front end wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 169 | 169.167 | MPa | PASS |
| C-177 | front end wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.23 | 0.225556 | - | PASS |
| C-178 | front end wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 1.8 | 1.83945 | mm | PASS |
| C-179 | front end wall 6 mm: w/t (small-deflection validity measure) | MODEL | 0.31 | 0.306575 | - | PASS |
| C-180 | front end wall 6 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |
| C-181 | end wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 394 | 397.305 | MPa | PASS |
| C-182 | end wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.52 | 0.52974 | - | PASS |
| C-183 | end wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 12 | 12.15 | mm | PASS |
| C-184 | end wall 6 mm: w/t (small-deflection validity measure) | MODEL | 2 | 2.025 | - | PASS |
| C-185 | rear end wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 50 | 50.4671 | MPa | PASS |
| C-186 | rear end wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.07 | 0.0672894 | - | PASS |
| C-187 | rear end wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 0.2 | 0.163908 | mm | PASS |
| C-188 | rear end wall 6 mm: w/t (small-deflection validity measure) | MODEL | 0.03 | 0.027318 | - | PASS |
| C-189 | rear end wall 6 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |
| C-190 | rear end wall 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 4 | 4.44034 | MPa | PASS |
| C-191 | rear end wall 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.01 | 0.00592045 | - | PASS |
| C-192 | rear end wall 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 0 | 0.00127664 | mm | PASS |
| C-193 | rear end wall 6 mm: w/t (small-deflection validity measure) | MODEL | 0 | 0.000212773 | - | PASS |
| C-194 | rear end wall 6 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |
| C-195 | roof 8 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 76 | 76.0184 | MPa | PASS |
| C-196 | roof 8 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.1 | 0.101358 | - | PASS |
| C-197 | roof 8 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 0.2 | 0.247589 | mm | PASS |
| C-198 | roof 8 mm: w/t (small-deflection validity measure) | MODEL | 0.03 | 0.0309486 | - | PASS |
| C-199 | roof 8 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |
| C-200 | roof 8 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 630 | 630.443 | MPa | PASS |
| C-201 | roof 8 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.84 | 0.840591 | - | PASS |
| C-202 | roof 8 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 17 | 17.0225 | mm | PASS |
| C-203 | roof 8 mm: w/t (small-deflection validity measure) | MODEL | 2.13 | 2.12781 | - | PASS |
| C-204 | rear door 6 mm: sigma_max = beta q b\^2/t\^2 | MODEL | 252 | 252.532 | MPa | PASS |
| C-205 | rear door 6 mm: utilisation with DLF 2 = 2 sigma / 1500 | MODEL | 0.34 | 0.33671 | - | PASS |
| C-206 | rear door 6 mm: w_max = alpha q b\^4/(E t\^3) | MODEL | 4.4 | 4.37173 | mm | PASS |
| C-207 | rear door 6 mm: w/t (small-deflection validity measure) | MODEL | 0.73 | 0.728621 | - | PASS |
| C-208 | rear door 6 mm: w/t <= validity limit 1.0 | MODEL | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-158 Armox 600T yield (design intent) = 1500 MPa, C-159 side overpressure (quasi-static) = 50 kPa, C-160 roof overpressure (quasi-static) = 100 kPa, C-161 dynamic load factor = 2, C-209 small-deflection limits: ideal / validity = 0.5 w/t (validity 1.0).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-05 | Capsule plates | Every design plate field within small-deflection validity (w/t <= 1.0) | OK | above the 0.5 ideal: side wall 6 mm, LEFT 0.92; rear door 6 mm, latched edges 0.73 |

## 8 Capsule stiffeners

Side-wall, hatch-frame (L), roof and front end-wall stiffeners: section properties, plate effective width, bending stress under the design pressure, proportions, lateral-torsional buckling (EN 1993-1-1) and tripping brackets; explicit stiffener masses.

Claims of function "Capsule stiffeners" in `proofs_report.json`: 56 (51 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-671 | T-section second moment I = sum(I0 + A d\^2) about the composite centroid | EXACT | 9166455 | 9.16646e+06 | mm\^4 | PASS |
| C-672 | Section modulus Z_min = I / c_max | EXACT | 97181 | 97180.8 | mm\^3 | PASS |
| C-673 | Line load w = q x governing tributary height (right wall 0.5 m; left 0.4125 m) | EXACT | 25 | 25 | kN/m | PASS |
| C-674 | Fixed-fixed end moment M = w L\^2 / 12 | EXACT | 13.02 | 13.0208 | kN.m | PASS |
| C-675 | Stiffener stress with DLF 2: sigma = 2 M / Z | MODEL | 268 | 267.971 | MPa | PASS |
| C-676 | Side-wall stiffener web shear utilisation 2 (wL/2)/(h t_w) / (fy/sqrt3) | MODEL | 0.391 | 0.390947 | - | PASS |
| C-677 | Side-wall stiffener mass (3 x 2.5 m + 2 x 0.65 m hatch verticals) x A x rho + 8 tripping brackets | EXACT | 94.1 | 94.1347 | kg | PASS |
| C-680 | Roof: smallest equal-spaced transverse count with field util <= 0.5 (DLF 2) and w/t <= 0.5 (quasi-static rule) | MODEL | 3 | 3 | - | PASS |
| C-682 | Roof stiffener count = max(quasi-static rule, blast decision) | EXACT | 7 | 7 | - | PASS |
| C-683 | calc.py roof_stiff_n equals the required count | EXACT | 7 | 7 | - | PASS |
| C-684 | Roof stiffener I (web 60x4, flange 40x4, plate 40t) | EXACT | 941875 | 941875 | mm\^4 | PASS |
| C-685 | Roof stiffener Z_min | EXACT | 15271 | 15271.4 | mm\^3 | PASS |
| C-686 | Roof stiffener line load q x tributary | EXACT | 31.25 | 31.25 | kN/m | PASS |
| C-687 | Roof stiffener end moment w W\^2/12 (fixed-fixed over 0.90 m) | EXACT | 2.109 | 2.10938 | kN.m | PASS |
| C-688 | Roof stiffener bending stress 2 M / Z | MODEL | 276.3 | 276.251 | MPa | PASS |
| C-689 | Roof stiffener web shear 2 (w W/2) / (h t_w) | MODEL | 117.2 | 117.188 | MPa | PASS |
| C-690 | Roof stiffener utilisation max(bending, shear) <= 0.8 | MODEL | 0.778 | 0.778173 | - | PASS |
| C-691 | Roof stiffener is the lightest compliant catalogue T (web) | MODEL | True | True |  | PASS |
| C-692 | Roof stiffener mass n x 0.90 m x A x rho | EXACT | 19.78 | 19.782 | kg | PASS |
| C-693 | Roof stiffener clear standoff to the cage = 500 - depth | EXACT | 436 | 436 | mm | PASS |
| C-694 | Front end wall stiffener I (web 60x4, flange 30x4, plate 40t) | EXACT | 707552 | 707552 | mm\^4 | PASS |
| C-695 | Front end wall stiffener Z_min | EXACT | 12143 | 12143.3 | mm\^3 | PASS |
| C-696 | Front end wall stiffener line load q x tributary | EXACT | 25 | 25 | kN/m | PASS |
| C-697 | Front end wall stiffener end moment w W\^2/12 (fixed-fixed over 0.90 m) | EXACT | 1.688 | 1.6875 | kN.m | PASS |
| C-698 | Front end wall stiffener bending stress 2 M / Z | MODEL | 277.9 | 277.93 | MPa | PASS |
| C-699 | Front end wall stiffener web shear 2 (w W/2) / (h t_w) | MODEL | 93.8 | 93.75 | MPa | PASS |
| C-700 | Front end wall stiffener utilisation max(bending, shear) <= 0.8 | MODEL | 0.783 | 0.782902 | - | PASS |
| C-701 | Front end wall stiffener is the lightest compliant catalogue T (web) | MODEL | True | True |  | PASS |
| C-702 | Front end wall stiffener mass n x 0.90 m x A x rho | EXACT | 2.54 | 2.5434 | kg | PASS |
| C-703 | Front end wall stiffener clear standoff to the cage = 400 - depth | EXACT | 336 | 336 | mm | PASS |
| C-704 | structural.py stiffener masses close on the calc.py BOM line | EXACT | 116.5 | 116.46 | kg | PASS |
| C-705 | Structure-factor allowance (1.04 - 1) x (steel + liner) | EXACT | 27.2 | 27.24 | kg | PASS |
| C-706 | Allowance remaining after welds 10 kg + door frame/hinges/latches 15 kg | EXACT | 2.2 | 2.24 | kg | PASS |
| C-707 | Allocation closes: remaining >= 0 | EXACT | True | True |  | PASS |
| C-710 | Hatch L stiffener area = web + flange = T area | EXACT | 1340 | 1340 | mm2 | PASS |
| C-711 | Hatch L stiffener I about the wall-parallel axis = T value (flange offset does not enter) | EXACT | 9166455 | 9.16646e+06 | mm\^4 | PASS |
| C-712 | L and T have the same area and I | EXACT | True | True |  | PASS |
| C-713 | sqrt(E / fy) for S355 | EXACT | 24.322 | 24.3218 | - | PASS |
| C-714 | Flange outstand b_f / t_f | EXACT | 8.75 | 8.75 | - | PASS |
| C-715 | Flange outstand limit 0.4 sqrt(E/fy) | EXACT | 9.729 | 9.72871 | - | PASS |
| C-716 | Flange outstand utilisation | EXACT | 0.899 | 0.899399 | - | PASS |
| C-717 | Web slenderness h_w / t_w | EXACT | 21.667 | 21.6667 | - | PASS |
| C-718 | Web slenderness limit 1.35 sqrt(E/fy) | EXACT | 32.834 | 32.8344 | - | PASS |
| C-719 | Web slenderness utilisation | EXACT | 0.66 | 0.659877 | - | PASS |
| C-720 | Flange outstand within limit | EXACT | True | True |  | PASS |
| C-721 | Web slenderness within limit | EXACT | True | True |  | PASS |
| C-722 | Angle centroid offset from the web mid-plane (shear centre at web/flange junction -> twist) | EXACT | 13.37 | 13.3731 | mm | PASS |
| C-723 | Tripping bracket spacing = cell length / (4 + 1) | EXACT | 0.5 | 0.5 | m | PASS |
| C-724 | Tripping brackets total on the hatch L stiffeners | EXACT | 8 | 8 | - | PASS |
| C-725 | Tripping bracket each (structural.py) = calc.py value | EXACT | 0.196 | 0.195936 | kg | PASS |
| C-726 | Tripping spacing within limit | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-678 stiffener utilisation limit / roof-field utilisation limit = 0.8 (roof field 0.5), C-679 stiffener catalogue: web h 40-200 mm step 5, t 4-10 mm, flange 30-100 mm, h/t <= 30, outstand <= 9 eps = 30, C-681 roof stiffener count from the blast decision (V5 FOLLOW-UP option iii) = 7, C-708 L stiffener proportion limits k_flange / k_web (DNV-RP-C201 type, approximate) = 0.4 sqrt(E/fy) (web 1.35), C-709 tripping bracket spacing limit = 0.8 m.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-40 | Capsule stiffeners | Side-wall stiffener utilisation with DLF 2 <= 0.8 (S355) | OK | 0.75 |
| D-41 | Capsule stiffeners | Structure-factor allocation closes without drawing on the gross margin | OK | remaining 2.2 kg of 27.2 kg allowance |
| D-42 | Capsule stiffeners | Hatch L stiffener local buckling: flange b_f/t_f <= 0.4 sqrt(E/fy) and web h_w/t_w <= 1.35 sqrt(E/fy) (approx.) | OK | flange 8.75 vs 9.73 (util 0.899); web 21.67 vs 32.83 (util 0.660) |
| D-43 | Capsule stiffeners | Hatch L stiffener tripping: bracket spacing <= 0.80 m (horizontals) and unbraced verticals <= 0.80 m | OK | horizontals 0.50 m (4 brackets each); verticals 0.65 m between sill and head |

## 9 Hull local checks (FE)

Plate FE results of `plate_fe.py`: the rear tow-frame base (backing plate, 6 mm end plate, top chord, their fillet welds and the side-strip end loads, with the mesh-refinement and equilibrium checks of the FE run) and the hull V plate at the track-module mount seats under the owner's design case (lateral 2 g times gross on one module). `proofs.py` takes the FE stresses and reactions as published inputs and re-computes the utilisations and weld stresses from them; it does not re-solve the FE model. In the current `plate_fe.json` the hard-point set passes (`hull_hard_points.ok` true). These checks treat the 6 mm hull end plates as rigid supports of the knee-box ends; that support fails (defect D1) and the capsule-mount seats in the pan are not designed (defect D2), see section 34.

Claims of function "Hull local checks (FE)" in `proofs_report.json`: 45 (45 PASS, 0 FAIL, 0 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-733 | Backing utilisation = FE von Mises (h = 4 mm) / (0.8 fy(t) / 1.5) x 0.8 | EXACT | 0.6456 | 0.645652 | - | PASS |
| C-734 | 6 mm end-plate utilisation = FE von Mises / allowable x 0.8 | EXACT | 0.1822 | 0.182113 | - | PASS |
| C-735 | Backing-to-V-plate double fillet: V-edge reaction / (2 a L) | MODEL | 0.2129 | 0.212837 | - | PASS |
| C-736 | Backing-to-side-strip double fillet: side-edge reaction / (2 a h) | MODEL | 0.1519 | 0.151955 | - | PASS |
| C-737 | Chord ends to the side strips: longitudinal shear end reaction / (2 a b) | MODEL | 0.3063 | 0.306292 | - | PASS |
| C-738 | Side-strip end axial: (side-edge + chord-end reactions) / (80 x 6) / (fy / 1.5) | MODEL | 0.7009 | 0.700872 | - | PASS |
| C-739 | Top chord in-plane bending + shear (simply supported between the side strips) | MODEL | 0.7269 | 0.726863 | - | PASS |
| C-740 | calc.py backing / chord inputs = the plate_fe selection | EXACT | True | True |  | PASS |
| C-741 | Tie-base spring stiffness input <= the FE stiffness (rounded down to 100 kNm/rad) | EXACT | True | True |  | PASS |
| C-742 | Backing FE: refinement h 6 -> 4 mm changes the backing stress by less than 10 % | EXACT | True | True |  | PASS |
| C-743 | Tow-base FE equilibrium: support forces = applied load (relative error < 1e-3) | EXACT | True | True |  | PASS |
| C-744 | V-plate seat utilisation without hard points (reference, no doubler) = FE von Mises / (0.8 x 355 / 1.5) x 0.8 | EXACT | 14.757 | 14.7566 | - | PASS |
| C-745 | calc.py hard-point thicknesses (top, web, bulkhead, block, end liner) = the plate_fe.py selection | EXACT | True | True |  | PASS |
| C-746 | calc.py hard-point counts per side (bulkheads, in the liner zones, lined blocks) = the station-derived counts (plate_fe.py) | EXACT | True | True |  | PASS |
| C-747 | Bulkheads per side = bulkhead planes not at an end support (plate_fe.json geometry) | EXACT | 8 | 8 | - | PASS |
| C-748 | calc.py end-liner lengths = end support to the end station's inner bulkhead (plate_fe.py) | EXACT | True | True |  | PASS |
| C-749 | Front end-liner zone = front station cell aft face - t_bh .. front end plate | EXACT | 898 | 898.2 | mm | PASS |
| C-750 | Hard-point mass in plate_fe.json = chassis line hull_hard_points | EXACT | 162.273 | 162.273 | kg | PASS |
| C-751 | V plate (D-49) combined utilisation = max over x bins of (box-wall von Mises + local FE von Mises) / (355 / 1.5) | EXACT | 0.5707 | 0.570845 | - | PASS |
| C-752 | V plate local utilisation = local FE von Mises (h = 4 mm) / (355 / 1.5) | EXACT | 0.0283 | 0.0283099 | - | PASS |
| C-753 | V-plate combined >= its local and its box-wall parts (superposition bound) | EXACT | True | True |  | PASS |
| C-754 | Block plate utilisation = max(FE h 6, h 4) block von Mises / (fy(t) / 1.5) | EXACT | 0.1162 | 0.116087 | - | PASS |
| C-755 | Hard-point FE: refinement h 6 -> 4 mm changes the block stress by less than 10 % | EXACT | True | True |  | PASS |
| C-756 | Hard-point FE: refinement h 6 -> 4 mm changes the V-plate local stress by less than 10 % (or < 5 MPa) | EXACT | True | True |  | PASS |
| C-757 | Hard-point FE equilibrium: support forces = applied load (relative error < 1e-3) | EXACT | True | True |  | PASS |
| C-758 | Knee-box section area = sum of wall mid-line lengths x t | EXACT | 4031.4 | 4031.73 | mm2 | PASS |
| C-759 | Knee-box enclosed area (mid-line polygon) | EXACT | 13365.2 | 13367.6 | mm2 | PASS |
| C-760 | Knee-box St Venant J = 4 A_enc\^2 / oint ds/t (Bredt) | EXACT | 1.0183e+07 | 1.0186e+07 | mm4 | PASS |
| C-761 | Thin-walled section routine reproduces a 200 x 100 x 5 tube (A, I, J, shear centre, max Vz flow) within 0.1 % | EXACT | True | True |  | PASS |
| C-762 | Box-wall von Mises (6 mm V plate) >= sqrt(3) x the Bredt stress of the largest box torque outside the liners alone (bound) | EXACT | True | True |  | PASS |
| C-763 | Knee-box V plate utilisation = box-wall von Mises / (fy(t) / 1.5) | EXACT | 0.5418 | 0.54169 | - | PASS |
| C-764 | Knee-box side strip utilisation = box-wall von Mises / (fy(t) / 1.5) | EXACT | 0.5347 | 0.534507 | - | PASS |
| C-765 | Knee-box top plate utilisation = box-wall von Mises / (fy(t) / 1.5) | EXACT | 0.661 | 0.660845 | - | PASS |
| C-766 | Knee-box inner web utilisation = box-wall von Mises / (fy(t) / 1.5) | EXACT | 0.7973 | 0.797324 | - | PASS |
| C-767 | Block thread stripping resistance (M16 x 2 in the tapped block, L_e = t - 1 pitch) | MODEL | 216.21 | 216.206 | kN | PASS |
| C-768 | Block thread stripping utilisation = FtRd / F_strip x 0.8 (the bolt governs when <= 0.8) | EXACT | 0.4183 | 0.418267 | - | PASS |
| C-769 | Knee-box seam weld top_plate_to_side_strip (CJP): longitudinal shear flow / (n a) (CJP: / top-plate t, base metal) | MODEL | 0.6409 | 0.640956 | - | PASS |
| C-770 | Knee-box seam weld top_plate_to_web (5.0): longitudinal shear flow / (n a) (CJP: / top-plate t, base metal) | MODEL | 0.7262 | 0.72619 | - | PASS |
| C-771 | Knee-box seam weld web_to_V_plate (3.0): longitudinal shear flow / (n a) (CJP: / top-plate t, base metal) | MODEL | 0.6051 | 0.605158 | - | PASS |
| C-772 | Knee-box end weld top_plate_end (CJP): end shear flow / (n a) | MODEL | 0.6602 | 0.660204 | - | PASS |
| C-773 | Knee-box end weld web_end (3.0): end shear flow / (n a) | MODEL | 0.6233 | 0.623331 | - | PASS |
| C-774 | End-liner edge / end welds: liner share q t_l / (6 + t_l) / a (single fillet) | MODEL | 0.6051 | 0.605158 | - | PASS |
| C-775 | Every hard-point block: bolts >= 1.2 d0 from the block's supports (EN 1993-1-8 Table 3.3 e1) | EXACT | True | True |  | PASS |
| C-776 | Knee-box web >= 10 mm from the under-floor bay; top plate >= 10 mm under the tow-base chord | EXACT | True | True |  | PASS |
| C-777 | Wall slenderness c/t <= 42 eps (class 3) for every knee-box wall and the liner alone | EXACT | True | True |  | PASS |

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-48 | Hull local checks (FE) | Hull rear end plate at the tow-frame tie bases (backing + chord): every check <= 0.8 (plate_fe.json tow_base) | OK | max 0.727 |
| D-49 | Hull local checks (FE) | Hull V plate at the module-mount seats (D-49) under the owner's design case (LAT 2 g x gross on one module, kept): with the hull hard points (knee box, bulkheads, tapped blocks) the V plate (box wall + local bending) and every hard-point check <= 0.8 (plate_fe.json module_mount_seats, hull_hard_points) | OK | V plate combined 0.571 (local 0.028); hard points max 0.797 (box_wall_inner_web); without hard points (reference): doubler 0 mm: V plate 14.76; doubler 10 mm: V plate 7.61, doubler 6.12; doubler 20 mm: V plate 11.45, doubler 4.03; doubler 30 mm: V plate 12.73, doubler 2.43 |

## 10 Door and latches

Rear door aperture; door blast load $pA$; per-latch design load $3pA/4$; latch pin diameter in single and double shear, $d = \sqrt{4F/(\pi\tau)}$; door mass; door force at the 50 mbar cell overpressure.

Claims of function "Door and latches" in `proofs_report.json`: 11 (7 PASS, 0 FAIL, 4 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-214 | Door blast load p A | EXACT | 29 | 29.0875 | kN | PASS |
| C-215 | Per-latch design load 3 p A / 4 | EXACT | 21.8 | 21.8156 | kN | PASS |
| C-216 | Pin diameter, single shear d = sqrt(4F/(pi tau)) | MODEL | 8.3 | 8.33314 | mm | PASS |
| C-217 | Pin diameter, double shear d/sqrt(2) | MODEL | 5.9 | 5.89242 | mm | PASS |
| C-218 | Selected 20 mm pin >= required single-shear diameter | EXACT | True | True |  | PASS |
| C-219 | Door mass A (t rho + liner) | EXACT | 33 | 33.2179 | kg | PASS |
| C-220 | Overpressure force on door at 50 mbar | EXACT | 2.91 | 2.90875 | kN | PASS |

Axioms of this function (ASSUMED inputs): C-210 rear door aperture W = 0.895 m, C-211 rear door aperture H = 0.65 m, C-212 latch design factor = 3, C-213 latch pin shear allowable = 400 MPa.

## 11 Shear mounts

Capsule-to-hull shear mounts, M24 10.9 (ISO 898-1): per-mount loads at 20 g vertical and 10 g lateral, bolt shear capacity $0.6 f_u A_s$, interaction, tightening torque, friction slip capacity and the slip ratio against the 1.25 owner rule.

Claims of function "Shear mounts" in `proofs_report.json`: 11 (8 PASS, 0 FAIL, 3 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-224 | Per-mount vertical load m a / 4 at 20 g | EXACT | 61.53 | 61.5313 | kN | PASS |
| C-225 | Per-mount lateral load at 10 g | EXACT | 30.77 | 30.7656 | kN | PASS |
| C-226 | Bolt shear capacity 0.6 f_u A_s | MODEL | 220.3 | 220.272 | kN | PASS |
| C-227 | Interaction (Fv/Fp)\^2 + (Fl/Vcap)\^2 < 1 | MODEL | 0.0636 | 0.0636098 | - | PASS |
| C-228 | Tightening torque K d F_preload | MODEL | 890 | 886.032 | N m | PASS |
| C-229 | Friction slip capacity per bolt 0.7 F_p mu | MODEL | 41.02 | 41.02 | kN | PASS |
| C-230 | Slip ratio = slip capacity / 10 g lateral load | EXACT | 1.333 | 1.33331 | - | PASS |
| C-231 | Slip ratio >= 1.25 (owner rule, V3) | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-221 mount design accelerations = 20 g vert (10 g lat/long), C-222 M24 10.9 proof load / stress area = 293 kN (353 mm2), C-223 friction coefficient at the mount faying surface = 0.2.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-06 | Shear mounts | Slip capacity per mount >= 1.25 x 10 g lateral load per mount | OK | slip 41.0 kN vs 30.8 kN: ratio 1.33; beyond slip the bolt goes into bearing/shear (capacity 220 kN) |

## 12 Lifting

Lifting eyes: load per eye from the gross, the dynamic factor 1.5, two effective legs and the 60° sling angle, against the 1.0 t WLL eye; vehicle 4-point lift per point.

Claims of function "Lifting" in `proofs_report.json`: 5 (4 PASS, 0 FAIL, 1 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-233 | Sling angle acos(1/2) = 60 deg | EXACT | 60 | 60 | deg | PASS |
| C-234 | Per-eye load 1.5 W / (2 sin 60) | MODEL | 8.53 | 8.5336 | kN | PASS |
| C-235 | Per-eye load <= 1.0 t WLL eye | EXACT | True | True |  | PASS |
| C-236 | Vehicle 4-point lift per point at 1.5, 60 deg | MODEL | 19.7 | 19.7024 | kN | PASS |

Axioms of this function (ASSUMED inputs): C-232 lift dynamic factor / effective legs = 1.5 - (2 legs effective).

## 13 Standoff cage

Slat clear gap against the PG-7 and PG-7VL calibres; cage frame beams under 1 + 2 g (stress, deflection, HAZ utilisation); quick-release pin shear.

Claims of function "Standoff cage" in `proofs_report.json`: 16 (14 PASS, 0 FAIL, 2 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-239 | Clear gap = pitch - slat thickness | EXACT | 55 | 55 | mm | PASS |
| C-240 | Gap / PG-7 caliber < 1 | EXACT | 0.65 | 0.647059 | - | PASS |
| C-241 | Gap < PG-7 caliber (85 mm) and < PG-7VL (93 mm) | EXACT | True | True |  | PASS |
| C-242 | SHS 40x40x3 second moment (sharp corners) | EXACT | 101972 | 101972 | mm4 | PASS |
| C-243 | Line load on each top longitudinal at 1+2 g | EXACT | 442 | 442.498 | N/m | PASS |
| C-244 | Frame beam_with_posts: M = wL\^2/8, sigma = M/Z | MODEL | 13.6 | 13.6084 | MPa | PASS |
| C-245 | Frame beam_with_posts: deflection 5wL\^4/384EI | MODEL | 1.3 | 1.27011 | mm | PASS |
| C-246 | Frame beam_with_posts: HAZ utilisation < 1 | MODEL | 0.12 | 0.123712 | - | PASS |
| C-247 | Frame beam_no_posts: M = wL\^2/8, sigma = M/Z | MODEL | 30.7 | 30.6553 | MPa | PASS |
| C-248 | Frame beam_no_posts: deflection 5wL\^4/384EI | MODEL | 6.4 | 6.44528 | mm | PASS |
| C-249 | Frame beam_no_posts: HAZ utilisation < 1 | MODEL | 0.28 | 0.278685 | - | PASS |
| C-250 | QR pin load = cage weight x 3 / 12 | EXACT | 770 | 770.085 | N | PASS |
| C-251 | QR pin double-shear capacity 2 tau pi d\^2/4 | MODEL | 67.9 | 67.8584 | kN | PASS |
| C-252 | QR pin utilisation | MODEL | 0.011 | 0.0113484 | - | PASS |

Axioms of this function (ASSUMED inputs): C-237 PG-7 / PG-7VL caliber = 85 mm (93 mm VL), C-238 cage bar pitch = 60 mm.

## 14 Mobility

Nominal ground pressure $p = mg/(2\,L\,b)$ with contact length $L$ and band width $b$; Rowland mean maximum pressure

$$\mathrm{MMP} = \frac{1.26\,W}{2\,n\,b\,\sqrt{p_t\,D}}$$

(n road wheels per side, $D$ road-wheel diameter, $p_t$ track pitch); the design rule that sets band width and contact length (lowest gross over the band-width grid, shortest compliant contact length at each width, $L/C$ limit, MMP limit); rolling and grade power, traction and pretension, mud speeds at the motor continuous rating and on the genset alone; wheel end (press-on tyre capacity, wheel bearings to ISO 76 and ISO 281, spindle); overall length over the tow lugs, approach and departure angles.

Claims of function "Mobility" in `proofs_report.json`: 89 (79 PASS, 0 FAIL, 10 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-260 | Nominal ground pressure W / (2 L b) | EXACT | 13.8 | 13.7631 | kPa | PASS |
| C-262 | Ground pressure margin (15 - GP) / 15 | EXACT | 8.25 | 8.24625 | % | PASS |
| C-263 | Ground pressure meets limit with >= 3 % margin | EXACT | True | True |  | PASS |
| C-264 | Track length-to-centres ratio L/C | EXACT | 1.768 | 1.76829 | - | PASS |
| C-265 | Rowland MMP 1.26 W / (2 n b sqrt(t d)) | MODEL | 47.9 | 47.9499 | kPa | PASS |
| C-266 | MMP band: < 150 kPa 'good for soft soils' | MODEL | True | True |  | PASS |
| C-267 | Monotonicity: dMMP/db = -MMP/b < 0 (wider track lowers MMP) | EXACT | True | True |  | PASS |
| C-268 | Cruise power hard c m g v / eta (DC) | MODEL | 11.85 | 11.8491 | kW | PASS |
| C-269 | Cruise power firm field (DC) | MODEL | 23.7 | 23.6983 | kW | PASS |
| C-270 | Cruise power mud (DC) | MODEL | 42.66 | 42.6569 | kW | PASS |
| C-271 | Rolling resistance mud c m g | MODEL | 8190 | 8190.12 | N | PASS |
| C-272 | Final-drive efficiency = drivetrain_eff / motor_inverter_eff | EXACT | 0.869565 | 0.869565 | - | PASS |
| C-273 | Grade force (exact incline) m g (c cos th + sin th), th = atan 0.35, calc.py | EXACT | 22761 | 22761.5 | N | PASS |
| C-274 | Grade force (exact incline), structural.py | EXACT | 22761 | 22761.5 | N | PASS |
| C-275 | Grade power DC = F v / eta | MODEL | 39.52 | 39.5165 | kW | PASS |
| C-276 | Grade power at the shafts = F v / eta_fd | MODEL | 36.36 | 36.3552 | kW | PASS |
| C-277 | Grade shaft power within 2 x 20 kW shaft peak | EXACT | True | True |  | PASS |
| C-278 | Traction limit per track mu m g / 2 | MODEL | 18200 | 18200.3 | N | PASS |
| C-279 | Grade force <= traction of both tracks | EXACT | True | True |  | PASS |
| C-280 | Motor force at creep P_shaft eta_fd / v | MODEL | 12522 | 12521.7 | N | PASS |
| C-281 | Track pretension 0.5 x min(traction, motor) | MODEL | 6261 | 6260.87 | N | PASS |
| C-282 | Mud drawbar margin 2 F_track - c m g | EXACT | 16854 | 16853.4 | N | PASS |
| C-283 | Mud speed at motor continuous rating (20 kW shaft / 0.92 DC) / P_mud x 15 | MODEL | 7.6 | 7.64441 | km/h | PASS |
| C-284 | Genset net to traction = 28.5 x 0.95 - (hotel + cooling kit) / 0.92 | EXACT | 25.526 | 25.5261 | kW | PASS |
| C-285 | Mud speed on genset alone (net of rectifier and hotel) / P_mud x 15 | MODEL | 9 | 8.97607 | km/h | PASS |
| C-286 | Battery bay wetted at 600 mm fording (bay bottom 0.58 m) | EXACT | True | True |  | PASS |
| C-779 | Track contact area 2 L b (RE-BASELINE b = 0.57 m) | EXACT | 3.306 | 3.306 | m2 | PASS |
| C-780 | GP target met flag: (15 - GP)/15 >= 8 % | EXACT | True | True |  | PASS |
| C-781 | Mass headroom to the 8 % target = 15 x 0.92 kPa x A / g - gross | EXACT | 12.4 | 12.4482 | kg | PASS |
| C-1443 | Width grid upper bound = (OAW max 2.25 m - inner gap) / 2 | EXACT | 0.59 | 0.59 | m | PASS |
| C-1444 | Grid w 0.43 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.7 | 2.7 | m | PASS |
| C-1445 | Grid w 0.43 / L 2.70 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1446 | Grid w 0.44 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.7 | 2.7 | m | PASS |
| C-1447 | Grid w 0.44 / L 2.70 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1448 | Grid w 0.45 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.7 | 2.7 | m | PASS |
| C-1449 | Grid w 0.45 / L 2.70 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1450 | Grid w 0.46 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.75 | 2.75 | m | PASS |
| C-1451 | Grid w 0.46 / L 2.75 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1452 | Grid w 0.47 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.75 | 2.75 | m | PASS |
| C-1453 | Grid w 0.47 / L 2.75 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1454 | Grid w 0.48 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.75 | 2.75 | m | PASS |
| C-1455 | Grid w 0.48 / L 2.75 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1456 | Grid w 0.49 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.8 | 2.8 | m | PASS |
| C-1457 | Grid w 0.49 / L 2.80 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1458 | Grid w 0.50 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.8 | 2.8 | m | PASS |
| C-1459 | Grid w 0.50 / L 2.80 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1460 | Grid w 0.51 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.8 | 2.8 | m | PASS |
| C-1461 | Grid w 0.51 / L 2.80 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1462 | Grid w 0.52 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.85 | 2.85 | m | PASS |
| C-1463 | Grid w 0.52 / L 2.85 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1464 | Grid w 0.53 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.85 | 2.85 | m | PASS |
| C-1465 | Grid w 0.53 / L 2.85 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1466 | Grid w 0.54 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.85 | 2.85 | m | PASS |
| C-1467 | Grid w 0.54 / L 2.85 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1468 | Grid w 0.55 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.9 | 2.9 | m | PASS |
| C-1469 | Grid w 0.55 / L 2.90 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1470 | Grid w 0.56 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.9 | 2.9 | m | PASS |
| C-1471 | Grid w 0.56 / L 2.90 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1472 | Grid w 0.57 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.95 | 2.95 | m | PASS |
| C-1473 | Grid w 0.57 / L 2.95 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1474 | Grid w 0.57 / L 2.90 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1475 | Grid w 0.57 / L 2.85 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1476 | Grid w 0.58 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.95 | 2.95 | m | PASS |
| C-1477 | Grid w 0.58 / L 2.95 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1478 | Grid w 0.58 / L 2.90 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1479 | Grid w 0.58 / L 2.85 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1480 | Grid w 0.58 / L 2.80 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1481 | Grid w 0.59 m: contact steps start at floor(1.80 C, 0.05 m) | EXACT | 2.95 | 2.95 | m | PASS |
| C-1482 | Grid w 0.59 / L 2.95 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1483 | Grid w 0.59 / L 2.90 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1484 | Grid w 0.59 / L 2.85 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | True | True |  | PASS |
| C-1485 | Grid w 0.59 / L 2.80 m: meets GP margin >= 8 %, MMP <= 50 kPa, L/C <= 1.80 (from its published gross) | EXACT | False | False |  | PASS |
| C-1486 | Selected band width = the lowest-gross feasible grid entry (ties: narrower) | EXACT | 0.57 | 0.57 | m | PASS |
| C-1487 | Selected contact length = the shortest compliant step at that width | EXACT | 2.9 | 2.9 | m | PASS |
| C-1488 | Published gross = the selected grid entry's gross | EXACT | 4638.19 | 4638.19 | kg | PASS |
| C-1489 | At the selected width the next shorter step misses a rule (or none is shorter) | EXACT | True | True |  | PASS |
| C-1490 | Grid claims checked (steps away from the rounding edge) | EXACT | True | True |  | PASS |
| C-1491 | Ground-pressure mass headroom to the 8 % target = 15 kPa x 0.92 x 2 L w / g - gross | EXACT | 12.4 | 12.4522 | kg | PASS |
| C-1492 | MMP <= 50 kPa flag (FM-SYS-012) | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-253 rolling coeff hard = 0.05, C-254 rolling coeff firm field = 0.1, C-255 rolling coeff mud (sizing case) = 0.18, C-256 drivetrain efficiency battery->sprocket = 0.8, C-257 track pitch = 0.1 m, C-258 track-soil friction mu = 0.8, C-259 Rowland MMP constant = 1.26, C-261 nominal ground pressure limit / margin (FM-SYS-011, V4b) = 15 kPa (margin >= 3 %), C-778 V5 nominal ground-pressure margin target (baseline) = 0.08, C-1442 design rule: width grid start / step, contact step, L/C limit, MMP limit (FM-SYS-012) = 0.43 m (step 0.01 m to (OAW max - gap) / 2; contact step 0.05 m; L/C <= 1.8; MMP <= 50 kPa).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-74 | Mobility | Nominal ground pressure <= 15 kPa with >= 3 % margin (FM-SYS-011, V4b rule) | OK | 13.76 kPa with 2.90 m track contact: margin 8.25 % |
| D-75 | Mobility | Baseline target: nominal ground pressure margin >= 8 % to 15 kPa (baseline genset) | OK | 13.76 kPa at 4638 kg: margin 8.25 %, -12.4 kg over the target mass |
| D-76 | Mobility | Requirements at the selected design: GP margin >= 8 % to 15 kPa (FM-SYS-011), MMP <= 50 kPa (FM-SYS-012), L/C <= 1.80, OAW = gap + 2 w <= 2.25 m | OK | w 0.57 m, L 2.90 m: GP 13.763 kPa (margin 8.25 %), MMP 47.95 kPa, L/C 1.768, OAW over the tracks 2.210 m |

## 15 Mass distribution

Longitudinal centre of gravity from the BOM lines mapped to their positions by item name; static road-wheel loads from force and moment equilibrium over the stations; pitch; local ground pressure under the most loaded wheel.

Claims of function "Mass distribution" in `proofs_report.json`: 37 (33 PASS, 0 FAIL, 4 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-291 | Motor x = -(L/2 + 0.436 m) = sprocket x, both motors at the rear-drive sprockets | EXACT | -1.886 | -1.886 | m | PASS |
| C-292 | Every BOM line has an x position | EXACT | True | True |  | PASS |
| C-293 | Distributed mass = BOM gross | EXACT | 4638 | 4638 | kg | PASS |
| C-294 | Longitudinal CG x_cg = sum(m x) / sum(m) | EXACT | 0.044 | 0.0439598 | m | PASS |
| C-295 | CG moment sum(m x) | EXACT | 203.89 | 203.886 | kg.m | PASS |
| C-296 | Front wheel station = L/2 (CAD: wheels from -L/2 to +L/2 at L/(n-1)) | EXACT | 1.45 | 1.45 | m | PASS |
| C-297 | Road-wheel pitch L/(n-1) | EXACT | 0.725 | 0.725 | m | PASS |
| C-298 | sum x_i\^2 over the stations | EXACT | 5.25625 | 5.25625 | m2 | PASS |
| C-299 | Side weight W/2 (lateral CG on centreline) | EXACT | 22749.4 | 22749.4 | N | PASS |
| C-300 | Static wheel load, station 1 (x = +1.4500 m), rigid-hull equilibrium | MODEL | 4825.8 | 4825.76 | N | PASS |
| C-301 | Static wheel load, station 2 (x = +0.7250 m), rigid-hull equilibrium | MODEL | 4687.8 | 4687.82 | N | PASS |
| C-302 | Static wheel load, station 3 (x = +0.0000 m), rigid-hull equilibrium | MODEL | 4549.9 | 4549.88 | N | PASS |
| C-303 | Static wheel load, station 4 (x = -0.7250 m), rigid-hull equilibrium | MODEL | 4411.9 | 4411.94 | N | PASS |
| C-304 | Static wheel load, station 5 (x = -1.4500 m), rigid-hull equilibrium | MODEL | 4274 | 4274 | N | PASS |
| C-305 | Front wheel load | MODEL | 4825.8 | 4825.76 | N | PASS |
| C-306 | Rear wheel load | MODEL | 4274 | 4274 | N | PASS |
| C-307 | Mean wheel load W_side / n | EXACT | 4549.9 | 4549.88 | N | PASS |
| C-308 | Peak (max) wheel load | MODEL | 4825.8 | 4825.76 | N | PASS |
| C-309 | Peak wheel load in kg | MODEL | 491.9 | 491.922 | kg | PASS |
| C-310 | Peak wheel station | EXACT | 1 | 1 | - | PASS |
| C-311 | Minimum wheel load | MODEL | 4274 | 4274 | N | PASS |
| C-312 | Minimum wheel load in kg | MODEL | 435.7 | 435.678 | kg | PASS |
| C-313 | Peak / mean wheel load | MODEL | 1.0606 | 1.06063 | - | PASS |
| C-314 | Equilibrium: sum of wheel loads = W_side and sum F x = W_side x_cg | EXACT | True | True |  | PASS |
| C-315 | No lift-off: every wheel load > 0 | MODEL | True | True |  | PASS |
| C-316 | Wheel rate used for the deflections = the fixed published rate | EXACT | 48.26 | 48.26 | N/mm | PASS |
| C-317 | Static deflection, front wheel F / k | MODEL | 99.99 | 99.995 | mm | PASS |
| C-318 | Static deflection, rear wheel F / k | MODEL | 88.56 | 88.5619 | mm | PASS |
| C-319 | Static pitch = atan(slope of the deflection line), + nose down | MODEL | 0.226 | 0.225883 | deg | PASS |
| C-320 | Contact length per wheel L/n (mean local pressure = nominal GP) | EXACT | 0.58 | 0.58 | m | PASS |
| C-321 | Peak local ground pressure F_max / (L/n x b) (APPROXIMATION; MMP on the mean load) | MODEL | 14.6 | 14.597 | kPa | PASS |
| C-322 | Minimum local ground pressure F_min / (L/n x b) | MODEL | 12.93 | 12.928 | kPa | PASS |
| C-323 | Mean of local pressures = nominal ground pressure | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-287 x positions per BOM line (+ forward, origin capsule centre) = 1.961 m genset (fuel 1.461, winch 2.05, cooling 1.9, gate -1.68, net cover 1.98, electronics -1.6, rear bay -1.616), C-288 battery cells per bay (under-floor L, R, rear) = 58 cells in the rear bay (25 + 25 under floor), C-289 drive sprockets at the rear (ASSUMED), offset beyond the contact length = 0.436 m, C-290 lateral CG on the vehicle centreline = true.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-07 | Mass distribution | No road-wheel lift-off: every static wheel load > 0 | OK | min 4274 N (435.7 kg) at station 5 |

## 16 Suspension

**Design (doc 03 is the master).** One station per road wheel: a trailing arm pivoted on the track-module frame beam and a coil-over spring-damper running from a lug on the arm to an upper bracket on the frame beam, inside the track loop of the bolt-on track module, with SKF spherical plain eye bearings and an internal bump stop. `proofs.py` re-derives the rules, travel, track loop, pivot height, kinematics, spring, bump stop, arm, pivot, bearings and masses independently from the published inputs (`params`, `structural.json` `chassis.suspension.rules` and `geometry`). The 2D clearance model is not re-implemented; its published minima are checked against the rules as design-rule checks.

**Kinematics.** With arm length $L$, arm angle $\theta$ and pivot height $z_p$, the wheel centre is at $z = z_p - L\sin\theta$; the coil-over length $l = |U - M(\theta)|$ between the upper eye $U$ and the lower eye $M$ on the arm. The motion ratio is $MR = -\,dl/dz$, and the spring rate required for the wheel rate $k_w$ is $k_s = k_w / MR^2$.

**Spring (EN 13906-1).** $k_s = G d^4 / (8 D^3 n)$; corrected shear stress $\tau_k = k\,8FD/(\pi d^3)$ with $k = (w + 0.5)/(w - 0.75)$, $w = D/d$; solid length $L_c = n_t d$; minimum working length $L_c + S_a$; buckling with $\nu = 1$; surge frequency $f = \dfrac{d}{2\pi n D^2}\sqrt{G/2\rho}$. The spring stress limit is a static rule at full bump; **spring fatigue is not proven** (doc 10 spring fatigue test).

**Damper, arm and pivot.** Damping $c_w = 2\zeta\sqrt{k_w m_s}$ at the wheel, $c_w/MR^2$ at the damper; arm bending and torsion at the 3 g design load (von Mises against $f_y/1.5$); pivot pin shear and bending, bushing or bearing pressure, beam web bearing.

Claims of function "Suspension" in `proofs_report.json`: 84 (77 PASS, 0 FAIL, 7 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-324 | Fixed-to-fixed rule value = 10 mm | EXACT | 10 | 10 | mm | PASS |
| C-325 | Eye gap worst case = nominal 5 mm - (plate position 2.0 + bought-in eye width 0.5 + axial float 0.5) | EXACT | 2 | 2 | mm | PASS |
| C-326 | Idler x = sprocket x + idler offset | EXACT | 2.006 | 2.006 | m | PASS |
| C-333 | Rule values are the owner's / study's: 0.15 m bump, 35 / 15 mm, 35 deg, 1700 MPa x 0.65 x 0.95, rate 0.80..1.50 | EXACT | True | True |  | PASS |
| C-334 | Wheel rate = max(baseline, variant) peak static wheel / 0.10 m, rounded up to 0.01 N/mm (RE-BASELINE travel rule) | EXACT | 48.26 | 48.26 | N/mm | PASS |
| C-335 | Wheel rate published in the suspension block = the parameter | EXACT | 48.26 | 48.26 | N/mm | PASS |
| C-336 | Load per wheel m / 10 | EXACT | 463.8 | 463.819 | kg | PASS |
| C-337 | Hull bounce f = sqrt(k_w x 10 / m) / 2 pi | MODEL | 1.623 | 1.62345 | Hz | PASS |
| C-338 | Mean static deflection = (m g / 10) / k_w | EXACT | 0.0943 | 0.0942824 | m | PASS |
| C-339 | Design travel = peak static deflection + 0.15 m | EXACT | 0.25 | 0.249996 | m | PASS |
| C-340 | Design travel <= 0.25 m (travel rule) | EXACT | True | True |  | PASS |
| C-341 | Wheel centre at full rebound (free) = r_env - F_mean / k_w | EXACT | 0.1257 | 0.125721 | m | PASS |
| C-342 | Wheel centre at the bump stop = free + design travel | EXACT | 0.3757 | 0.375717 | m | PASS |
| C-343 | Bump-stop parameter for the beam geometry = the bump stop height | EXACT | 0.3757 | 0.375717 | m | PASS |
| C-344 | 3 g state = bump stop + 15 mm wheel travel into the bumper | EXACT | 0.3907 | 0.390717 | m | PASS |
| C-345 | Wheel-rule raise = smallest 10 mm step from 0.060 m with the wheel top >= 35 mm under the top run at the bump stop | EXACT | 0.2 | 0.2 | m | PASS |
| C-346 | Published raise >= the wheel rule, on its 10 mm steps (rule: the smallest step with a compliant station; CAD FINDINGS CLOSED: the station search, structural selection.search, not re-run here) | EXACT | True | True |  | PASS |
| C-347 | Wheel top to top-run inner face at the bump stop | EXACT | 64.3 | 64.2831 | mm | PASS |
| C-348 | Top run (with the 2 mm mud guard) to the cage bottom frame | EXACT | 38 | 38 | mm | PASS |
| C-349 | Beam underside = band under the wheel at the bump stop + 35 mm, rounded up to 5 mm | EXACT | 0.235 | 0.235 | m | PASS |
| C-350 | Beam underside parameter (chassis beam geometry) = the sized value | EXACT | 0.235 | 0.235 | m | PASS |
| C-351 | Pivot height (ramp rule): lowest 5 mm step >= beam underside + edge with the station-1 clevis >= 35 mm above the front ramp band at the bump stop and /arm angle/ <= 35 deg | EXACT | 0.315 | 0.315 | m | PASS |
| C-352 | Published pivot height = ramp-rule height + the selected step | EXACT | 0.315 | 0.315 | m | PASS |
| C-353 | Pivot parameter (chassis beam geometry) = the sized pivot height | EXACT | 0.315 | 0.315 | m | PASS |
| C-354 | Frame beam depth = smallest catalogue RHS 80 x h x 5 containing the pivot edge distance | EXACT | 120 | 120 | mm | PASS |
| C-355 | Upper eye relative to the pivot = lower eye at rebound + l_reb (sin alpha, cos alpha) | EXACT | -0.0343 | -0.0343339 | m | PASS |
| C-356 | Upper eye height relative to the pivot | EXACT | 0.1895 | 0.189516 | m | PASS |
| C-357 | Coil-over length at the bump stop /U - M(z_stop)/ | EXACT | 0.2627 | 0.262682 | m | PASS |
| C-358 | Coil-over length at the 3 g state | EXACT | 0.2544 | 0.254419 | m | PASS |
| C-359 | Spring travel rebound -> bump stop | EXACT | 0.1414 | 0.141437 | m | PASS |
| C-360 | Motion ratio -dl/dz at the baseline peak-wheel static position | EXACT | 0.5651 | 0.565114 | - | PASS |
| C-361 | Arm angle at full rebound asin((z_p - z) / L) | EXACT | 33.27 | 33.2734 | deg | PASS |
| C-362 | Arm angle at the bump stop | EXACT | -10.14 | -10.1363 | deg | PASS |
| C-363 | Spring rate required k_s = k_wheel / MR\^2 | EXACT | 151.118 | 151.117 | N/mm | PASS |
| C-364 | Spring rate G d\^4 / (8 D\^3 n), EN 13906-1 | MODEL | 151.048 | 151.048 | N/mm | PASS |
| C-365 | Spring rate within 0.5 % of the required rate (n to 0.01 coil) | EXACT | True | True |  | PASS |
| C-366 | Spring force at the bump stop k_s x travel (zero preload) | EXACT | 21373.6 | 21373.6 | N | PASS |
| C-367 | Wahl factor (w + 0.5) / (w - 0.75) | EXACT | 1.2453 | 1.24528 | - | PASS |
| C-368 | Wahl-corrected shear at the bump stop | MODEL | 1042 | 1042.05 | MPa | PASS |
| C-369 | Spring design limit = 0.95 x 0.65 x 1700 MPa | EXACT | 1049.75 | 1049.75 | MPa | PASS |
| C-370 | Solid length L_c = (n + 2) d | EXACT | 162.6 | 162.63 | mm | PASS |
| C-371 | Free length L0 = max(1.10 L_c, L_c + S_a) + 2 mm + travel | EXACT | 334.1 | 334.119 | mm | PASS |
| C-372 | Zero preload at full rebound: eye-to-eye at rebound = L0 + seat allowance (bisection root) | EXACT | 0.404119 | 0.404119 | m | PASS |
| C-373 | Spring shear at the 3 g state | MODEL | 1102.9 | 1102.93 | MPa | PASS |
| C-374 | Spring surge frequency | MODEL | 84.2 | 84.225 | Hz | PASS |
| C-375 | Tangent wheel rate / published rate over the travel: minimum (99 inner steps) | MODEL | 0.8868 | 0.891759 | - | PASS |
| C-376 | Tangent wheel rate / published rate over the travel: maximum | MODEL | 1.1035 | 1.0967 | - | PASS |
| C-377 | Wheel force at the peak wheel's static position = its static load (within 2 %) | MODEL | True | True |  | PASS |
| C-378 | Coil-over force at 3 g = 3 g peak wheel / MR(3 g) (virtual work) | EXACT | 26347.6 | 26347.6 | N | PASS |
| C-379 | Bumper force = coil-over force - spring force at 3 g | EXACT | 3725.3 | 3725.25 | N | PASS |
| C-380 | Bumper free height = ceil(compression / 0.60) | EXACT | 14 | 14 | mm | PASS |
| C-381 | Arm design load 3 g x peak wheel | EXACT | 14477.4 | 14477.4 | N | PASS |
| C-382 | Arm plane to wheel centre plane | EXACT | 199.5 | 199.5 | mm | PASS |
| C-383 | Arm CHS 101.6x5 von Mises at the pivot (M = F L, T = F e_y) | MODEL | 159.898 | 159.898 | MPa | PASS |
| C-384 | Arm OD = the published arm OD parameter (spindle lever) | EXACT | 101.6 | 101.6 | mm | PASS |
| C-385 | Pivot pin shear utilisation | MODEL | 0.1194 | 0.11936 | - | PASS |
| C-386 | Pivot pin bending utilisation | MODEL | 0.4856 | 0.485586 | - | PASS |
| C-387 | Pivot pin shear bending utilisation | MODEL | 0.5 | 0.50004 | - | PASS |
| C-388 | Pivot bushing pressure utilisation | MODEL | 0.675 | 0.674964 | - | PASS |
| C-389 | Pivot beam web bearing utilisation | MODEL | 0.327 | 0.326998 | - | PASS |
| C-390 | Eye design force = max(1.5 x spring force at the stop, spring force at 3 g) | EXACT | 32060.4 | 32060.4 | N | PASS |
| C-391 | Lug plate bending (F_eye / 2) h / (t b\^2 / 6) / (fy / 1.5) | MODEL | 0.786 | 0.785977 | - | PASS |
| C-392 | Spring mass rho pi d\^2/4 pi D n_t | EXACT | 7.002 | 7.00244 | kg | PASS |
| C-393 | Station mass = sum of its parts | EXACT | 26.7905 | 26.7903 | kg | PASS |
| C-394 | Spring part of the station = the spring mass | EXACT | 7.0024 | 7.00244 | kg | PASS |
| C-395 | Suspension total = 10 x station | EXACT | 267.905 | 267.905 | kg | PASS |
| C-396 | Arms + coil-overs + pivots = suspension total | EXACT | 267.905 | 267.905 | kg | PASS |
| C-397 | Front station pivot x = wheel station + L cos(theta at ride) | EXACT | 1.7817 | 1.78166 | m | PASS |
| C-398 | Rear station upper eye x = pivot x + U_x | EXACT | -1.1527 | -1.15267 | m | PASS |
| C-399 | Damping at the wheel 2 zeta sqrt(k_w m_s) | MODEL | 2838.6 | 2838.64 | N s/m | PASS |
| C-400 | Damping at the damper c_wheel / MR\^2 | EXACT | 8888.7 | 8888.69 | N s/m | PASS |
| C-401 | Selected station is the lightest passing station of the recorded search (station + bump stop) | EXACT | True | True |  | PASS |
| C-402 | Selected key and spring = the published geometry | EXACT | True | True |  | PASS |
| C-1508 | Tyre utilisation = peak static wheel / catalogue capacity scaled to the width | EXACT | 0.3949 | 0.394897 | - | PASS |
| C-1509 | Wheel bearing static safety C0 / P0 at 3 g (lateral 0.30 x vertical at the contact radius) | MODEL | 6.893 | 6.89288 | - | PASS |
| C-1510 | Wheel bearing L10 life (km) at the peak static wheel, lateral 0.10 x | MODEL | 39806367 | 3.98064e+07 | km | PASS |
| C-1511 | Spindle 45 mm bending stress at 3 g (arm outer face to the wheel centre plane) | MODEL | 240.6 | 240.638 | MPa | PASS |

Axioms of this function (ASSUMED inputs): C-327 suspension rules: bump / travel / band clearance / moving clearance / arm angle = 0.15 m bump (travel 0.25 m; >= 35 mm to the band, >= 15 mm between moving parts, /arm angle/ <= 35 deg), C-328 spring 54SiCr6: Rm (APPROXIMATE) / 0.65 Rm rule / 0.95 design fraction = 1700 MPa (x 0.65, x 0.95), C-329 spring G / E / density; index range; solid margin; S_a factor; buckling nu; dead coils; +2 mm = 78500 MPa (E 206000, 7850 kg/m3, w 4..12, margin 0.1, S_a x 1.5, nu 1, n_t = n + 2, + 2 mm), C-330 coil-over class (ASSUMED): stroke / eye-to-eye / dead length / seats / damper body OD / damper mass = 0.15 m (<= 0.5 m, dead 0.08 m, seats 0.07 m, body OD 50 mm, 2.5 kg), C-331 lateral stack (track-local y): beam / arm plane / coil-over plane / wheel = 10 mm edge (beam 80, arm plane 170, coil-over plane 105..240, wheel 270..469 mm), C-332 wheel-rate linearity band (tangent / published) = 0.8 to 1.5, C-1507 press-on tyre capacity (Camso 14x5x10, 25 km/h, lower of load / steering wheel) = 795 kg per 127 mm width.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-08 | Suspension | Fixed-to-fixed: every pair of non-joined fixed parts >= 10 mm (ASSUMED assembly / weld-access rule, side view, every station and the frame; published 2D minimum, not re-implemented here) | OK | min 18.5 mm (st1 arm_boss/st1 ub_post) |
| D-09 | Suspension | Eye gaps: nominal >= 5 mm and worst-case tolerance stack > 0 (no eye-to-plate contact) | OK | nominal 5.0 mm, worst case 2.00 mm, RSS 2.88 mm |
| D-10 | Suspension | Eye pins at the bearing bore (lower and upper): EN 1993-1-8 Table 3.10 bending / shear / bearing <= 0.8 (published) | OK | lower {'shear': 0.1635, 'bending': 0.767, 'combined': 0.7842, 'bearing_plates': 0.0885, 'bearing_inner': 0.1181, 'M_ed_nmm': 360679.7568, 'a_mm': 20.0, 'c_mm': 5.0, 'd_mm': 17.0}, upper {'shear': 0.1635, 'bending': 0.6817, 'combined': 0.7011, 'bearing_plates': 0.1181, 'bearing_inner': 0.1181, 'M_ed_nmm': 320604.2282, 'a_mm': 15.0, 'c_mm': 5.0, 'd_mm': 17.0} |
| D-11 | Suspension | Idler offset rule: station-1 fixed parts >= 10 mm from the idler boss ring and stub axle at the published offset (the smallest clearing 5 mm step is reported and is <= the offset) | OK | offset 0.120 m, clearance 43.3 mm (st1 ub_post / idler boss_ring), smallest clearing step 0.090 m |
| D-12 | Suspension | 3 g state: no contact of moving or fixed parts with the band (information values, not the 35 mm rule) | OK | moving 25.8 mm (st1 seat_lo z0.391), fixed 24.2 mm (beam (wheel 2 at 3 g)) |
| D-13 | Suspension | Station selection: lightest passing key of the recorded search at the converged loads (selection.search, not re-run here) | OK | the mass spiral moved the band to 0.55 m; the static-load rule (an existing proofs.py claim) was added to the station rules after the lightest grid pass (0.34, 0.95, 0.145, 53.75; 19.5 x 112) failed it (+2.23 %); lightest at the final loads: (0.345, 0.925, 0.145, 53.75, 0), spring 19.5 x 113 |
| D-14 | Suspension | Track loop: wheel >= 35 mm under the top run at the bump stop; top run outer (with guard) >= 30 mm under the cage bottom frame | OK | raise 0.220 m; 64.3 mm; 38.0 mm |
| D-15 | Suspension | Arm angle <= 35 deg either side of horizontal over the travel | OK | -10.14 .. 33.27 deg, arm 0.34 m |
| D-16 | Suspension | Coil-over class: stroke to the bump stop <= 150 mm, to 3 g <= 150 mm, eye-to-eye <= 500 mm, l_reb >= 2 stroke + 80 mm dead length | OK | stroke 141.4 / 149.7 mm, l_reb 404.1 mm |
| D-17 | Suspension | Spring Wahl shear at the bump stop <= 0.95 x 0.65 Rm (design limit) | OK | 1042.0 vs 1049.75 MPa (0.9927) |
| D-18 | Suspension | Spring at 3 g: shear <= 0.65 Rm (rule) and length > solid length | OK | 1102.9 vs 1105 MPa; 184.4 vs L_c 162.6 mm |
| D-19 | Suspension | Spring buckling (EN 13906-1 9.3, nu 1): buckling-resistant or s_K >= the deflection at 3 g | OK | s_K 151.4 mm vs 149.7 mm |
| D-20 | Suspension | Wheel rate within 0.80 .. 1.50 x the published rate over the travel | OK | 0.892 .. 1.097 |
| D-21 | Suspension | Internal bumper: strain <= 0.60, stress <= 2.5 MPa, fits the spring ID, damper body holds the stroke to 3 g, coil-over force at 3 g <= the eye design force | OK | strain 0.590, 2.35 MPa, D 50 vs ID 94.5 mm, body 168.7 vs 149.7 mm, 26348 vs 32060 N |
| D-22 | Suspension | Arm utilisation <= 0.8 (x fy / 1.5) | OK | 0.676, S355 101.6x5 |
| D-23 | Suspension | Pivot: every utilisation <= 0.8, bushing pressure <= 0.75 x allowable | OK | pin 22 mm, max 0.675 |
| D-24 | Suspension | Spherical eye bearings GE 17 ES: C0 / P0 >= 2 (ASSUMED s0), bearing OD + 2 x 5 mm wall <= 40 mm eye | OK | s0 3.31; life not computed (P/C 1.51) |
| D-25 | Suspension | Lug, saddle and upper bracket utilisations <= 0.8 (EN 1993-1-8 ch. 7 joint formulas as implemented in suspension_rules.py; to be checked against the standard text) | OK | lug 0.786 / weld 0.687; saddle 0.118 / 0.759 / 0.595 / 0.720; clevis 0.762, outrigger 0.713, post 0.778, joint 0.463, weld 0.765 |
| D-26 | Suspension | Station clearances (structural.py 2D model with the real upper bracket; published minima, not re-implemented in proofs): over the travel rebound .. bump stop band >= 35 mm (whole loop, both wraps, top run) and moving parts >= 15 mm (neighbours incl.); 3 g overload state (reported, outside the rule): moving parts >= 15 mm and no band contact | OK | band 35.8 mm (st1 clevis_web), moving 15.0 mm (st1 spring/ub_eye z0.230); at 3 g band 25.8 mm (st1 seat_lo z0.391, BELOW 35 mm: the rule scope ends at the bump stop), moving 15.0 mm; closest pairs [['lug/spring', 15.0], ['spring/ub_eye', 15.0], ['lug_body/spring', 15.1], ['eye_up/ub_outrigger', 15.3]] |
| D-27 | Suspension | Track-module coil-over suspension (design B family) meets every rule at the published loads | OK | COMPLIANT: the selected station meets every rule at the published loads (spring 19.5 x 114 mm, tau_k 1042.0 MPa at the bump stop = 0.9927 x the 0.95 x 0.65 Rm design limit; closest moving clearance 15.0 mm (>= 15), band 35.8 mm (>= 35)) |
| D-78 | Suspension | Wheel end: tyre load <= catalogue capacity at 25 km/h, bearings s0 >= 2 and L10 >= 10 000 km (ASSUMED requirement), spindle <= 0.8 x fy / 1.5 | OK | tyre 0.39, s0 6.89, L10 3.98e+07 km, spindle 0.694; the 3 g shock on the tyre is not covered by its rating |

## 17 Litter isolation

Single-degree-of-freedom isolator: rate per isolator $k = \omega^2 m/4$, static deflection, transmissibility at hull bounce, at the track input and at resonance, crossover $\sqrt2 f_n$, the speed at litter resonance, bottom-out acceleration; retention strap utilisation at 20 g and 10 g against the 0.75 owner rule.

Claims of function "Litter isolation" in `proofs_report.json`: 16 (12 PASS, 0 FAIL, 4 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-406 | Isolator rate each k = omega\^2 m / 4 | MODEL | 113.5 | 113.5 | N/mm | PASS |
| C-407 | Static deflection g / omega\^2 (mass-independent) | EXACT | 2.48 | 2.4849 | mm | PASS |
| C-408 | Transmissibility at hull bounce 1.62 Hz | MODEL | 1.027 | 1.02699 | - | PASS |
| C-409 | Transmissibility at 20 Hz track input | MODEL | 0.381 | 0.381181 | - | PASS |
| C-410 | Transmissibility at resonance sqrt(1+4z\^2)/(2z) | MODEL | 3.48 | 3.4801 | - | PASS |
| C-411 | Isolation crossover sqrt(2) fn (T = 1 for any zeta) | EXACT | 14.1 | 14.1421 | Hz | PASS |
| C-412 | Speed at litter resonance fn x track pitch | EXACT | 3.6 | 3.6 | km/h | PASS |
| C-413 | Resonance speed below creep speed | EXACT | True | True |  | PASS |
| C-414 | Bottom-out acceleration stroke / static deflection | EXACT | 10.1 | 10.0608 | g | PASS |
| C-416 | Strap utilisation at 20 g, 4 straps sharing | EXACT | 0.717 | 0.716885 | - | PASS |
| C-417 | Strap utilisation at 10 g, 2 straps | EXACT | 0.717 | 0.716885 | - | PASS |
| C-418 | Strap utilisation <= 0.75 at 20 g and 10 g (V4 owner rule) | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-403 isolator natural frequency target = 10 Hz, C-404 litter sprung mass (95 casualty + 20 litter) = 115 kg, C-405 isolator damping ratio = 0.15, C-415 strap rating each / count (V4: 5 -> 6.5 kN) = 6.5 kN (x4).

## 18 Energy and battery

Hotel load from its parts and its closure on `electrical.json`; silent-leg energy and full-mission (generator-failure) energy; the sized energy as the larger requirement; pack voltage and energy from 108 series cells and the selected cell capacity; pack margin; usable energy.

Claims of function "Energy and battery" in `proofs_report.json`: 33 (24 PASS, 0 FAIL, 9 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-423 | Hotel load = 600 base + 150 threat + 25 W x n_masts + 50 reserve | EXACT | 825 | 825 | W | PASS |
| C-424 | Hotel closure: electrical.py breakdown (incl. gimbal line) + reserve = aux_load_w | EXACT | 825 | 825 | W | PASS |
| C-425 | Breakdown base lines (pads, vent, compute, comms, cameras) = hotel_base_w | EXACT | 600 | 600 | W | PASS |
| C-426 | Breakdown threat lines = threat_warning_w | EXACT | 150 | 150 | W | PASS |
| C-427 | Gimbal line = mast.json gimbal power x n_masts | EXACT | 25 | 25 | W | PASS |
| C-428 | Genset-on hotel = hotel + cooling kit 600 W (params) | EXACT | 1425 | 1425 | W | PASS |
| C-429 | Genset-on hotel closure: electrical breakdown + genset-only loads | EXACT | 1425 | 1425 | W | PASS |
| C-430 | Cooling kit is load-shedding priority 1 (shed first on genset failure / silent leg) | EXACT | True | True |  | PASS |
| C-431 | Battery sizing cases exclude the cooling kit: silent-leg energy uses the 825 W hotel | MODEL | 23.41 | 23.4103 | kWh | PASS |
| C-432 | Silent-leg energy c_mud m g d / eta + P_h t | MODEL | 23.41 | 23.4103 | kWh | PASS |
| C-433 | Full mission on battery (hard) energy | MODEL | 33.8 | 33.7977 | kWh | PASS |
| C-434 | Silent-leg requirement 1.25 E_silent / 0.9 | MODEL | 32.51 | 32.5144 | kWh | PASS |
| C-435 | Full-mission requirement 1.10 E_full / 0.9 | MODEL | 41.31 | 41.3083 | kWh | PASS |
| C-436 | Sized energy = max of the two requirements | MODEL | 41.31 | 41.3083 | kWh | PASS |
| C-437 | Battery pack follows its rule: 108s 125 Ah (V4 flip from 72 Ah reported) | EXACT | 125 | 125 | Ah | PASS |
| C-438 | Governing case: generator-failure full mission on hard ground (not the mud silent leg) | EXACT | True | True |  | PASS |
| C-440 | Pack V nominal 108 x 3.2 | EXACT | 345.6 | 345.6 | V | PASS |
| C-441 | Pack V max 108 x 3.6 | EXACT | 388.8 | 388.8 | V | PASS |
| C-442 | Pack V min 108 x 2.8 | EXACT | 302.4 | 302.4 | V | PASS |
| C-443 | Pack energy 108 x 3.2 V x Ah | EXACT | 43.2 | 43.2 | kWh | PASS |
| C-444 | Published nominal battery energy is the fitted pack | EXACT | 43.2 | 43.2 | kWh | PASS |
| C-445 | electrical batt_ah equals the selected cell | EXACT | 125 | 125 | Ah | PASS |
| C-446 | Pack margin over sized energy (pack/sized - 1) | EXACT | 4.58 | 4.57948 | % | PASS |
| C-447 | Usable = 0.9 x pack | EXACT | 38.88 | 38.88 | kWh | PASS |

Axioms of this function (ASSUMED inputs): C-131 full-mission-on-battery factor = 1.1, C-132 creep distance at each end of silent leg = 1 km, C-133 pack margin over sized energy = 0.03, C-134 standard cell capacities (108s) = 50 Ah (to 160 Ah), C-419 battery specific energy (pack level) = 150 Wh/kg, C-420 usable fraction = 0.9, C-421 mission reserve = 0.25, C-422 hotel parts: base / threat / gimbal each / reserve = 600 W (150 / 25 / 50 W), C-439 LFP cell voltages nominal/max/min = 3.2 V (3.6 / 2.8).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-28 | Energy and battery | Pack energy >= 1.03 x sized energy (108s x selected Ah) | OK | pack 43200 Wh vs sized 41308 Wh: margin +4.58 % |

## 19 Battery packaging

Bay volumes (under-floor and rear bay), required volumetric energy density against the 160 Wh/L lower bound, rear-bay length rule, energy and gross-growth headroom, the next standard cell, and the placement of the EVE LF125 cells (lying flat in the under-floor bays; split in proportion to the bay volumes).

Claims of function "Battery packaging" in `proofs_report.json`: 21 (19 PASS, 0 FAIL, 2 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-728 | Under-floor bay volume 2 x 0.24 x 0.12 x (capsule ext length - 0.4) | EXACT | 124.5 | 124.531 | L | PASS |
| C-729 | Rear bay volume 0.65 x 0.9 x 0.25 | EXACT | 146.3 | 146.25 | L | PASS |
| C-730 | Required density, under-floor bays only | EXACT | 347 | 346.901 | Wh/L | PASS |
| C-731 | Required density with the rear bay | EXACT | 160 | 159.538 | Wh/L | PASS |
| C-732 | Rear bay box mass in battery_packaging = BOM line | EXACT | 65.6 | 65.6 | kg | PASS |
| C-932 | Under-floor bays back to the V4 volume (no spring crosses them): 124.5 L (V5 CAD split 107.1 L superseded) | EXACT | 124.5 | 124.5 | L | PASS |
| C-933 | Total bay volume = 124.5 L under floor + rear bay l x 0.90 x 0.25 m (RE-BASELINE: rear bay 0.65 m long) | EXACT | 270.8 | 270.781 | L | PASS |
| C-934 | Sized-energy limit before the pack loses its 3 % margin = pack / 1.03 | EXACT | 41941.7 | 41941.7 | Wh | PASS |
| C-935 | Energy headroom = limit - sized energy | EXACT | 633.5 | 631.748 | Wh | PASS |
| C-936 | d(sized energy)/d(gross) of the governing branch | EXACT | 8.3264 | 8.32639 | Wh/kg | PASS |
| C-937 | Gross growth headroom = energy headroom / dE/dm | EXACT | 76.1 | 76.0834 | kg | PASS |
| C-938 | Next standard cell (160 Ah) density in the bays = 108 x 3.2 V x Ah / (bay volume) | EXACT | 204.2 | 204.209 | Wh/L | PASS |
| C-939 | Next standard cell fits the bays (<= 160 Wh/L) | EXACT | False | False |  | PASS |
| C-1500 | Rear-bay litres needed = pack Wh / 160 Wh/L - under-floor litres | EXACT | 145.47 | 145.469 | L | PASS |
| C-1501 | Rear-bay length = smallest 0.01 m step from 0.40 m holding the needed litres (0.90 x 0.25 m section) | EXACT | 0.65 | 0.65 | m | PASS |
| C-1502 | Rear-bay litres added vs V5 (0.40 m) | EXACT | 56.25 | 56.25 | L | PASS |
| C-1503 | Rear-bay rear face x = -(capsule ext / 2 + 10 mm barrier + bay length) | EXACT | -1.941 | -1.941 | m | PASS |
| C-1505 | LF125 lies flat in the 120 mm under-floor bays (<= 105 mm stack) and fits the 240 mm bay width | EXACT | True | True |  | PASS |
| C-1506 | Battery cell split in proportion to the bay volumes | EXACT | 25 | 25 | cells | PASS |

Axioms of this function (ASSUMED inputs): C-727 pack-level volumetric energy density lower bound = 160 Wh/L, C-1504 added cells EVE LF125 (125 Ah) / LF160 (160 Ah) = 125 Ah (LF125 200.7 x 33.25 x 172.0 mm, 2.39 kg; LF160 173.9 x 53.9 x 153.5 mm, 3.0 kg).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-44 | Battery packaging | Pack fits: required density with rear bay <= assumed lower bound | OK | 160 <= 160 Wh/L; under-floor alone would need 347 Wh/L |
| D-77 | Battery packaging | Rear bay inside the track end (rear extremity unchanged by the bay) and the pack fits 160 Wh/L in the bays | OK | bay rear face x -1.941 m, track end x -2.106 m; 160 Wh/L |

## 20 Range

Range on battery, on genset and combined, per terrain class, from the traction power and the hotel load.

Claims of function "Range" in `proofs_report.json`: 11 (11 PASS, 0 FAIL, 0 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-448 | Battery range hard E_u / (P_trac + P_hotel,HV) x v | MODEL | 45.8 | 45.756 | km | PASS |
| C-449 | Battery range firm field | MODEL | 23.7 | 23.7121 | km | PASS |
| C-450 | Battery range mud | MODEL | 13.4 | 13.3904 | km | PASS |
| C-451 | Battery range hard with 25 % planning reserve | MODEL | 34.3 | 34.317 | km | PASS |
| C-452 | Generator-failure contingency range R_hard / 1.10 (FM-SYS-009) | MODEL | 41.6 | 41.5963 | km | PASS |
| C-453 | FM-SYS-009 met: contingency range >= 2 x 20 km | EXACT | True | True |  | PASS |
| C-454 | Monotonicity: R(c) = E_u v / (c m g v / eta + P_h), dR/dc < 0 | EXACT | True | True |  | PASS |
| C-455 | Genset range hard: fuel kWh x 0.95 / (P_hard + (hotel + cooling kit)/0.92) x v | MODEL | 88.6 | 88.6323 | km | PASS |
| C-456 | Genset range hard, cooling kit off | MODEL | 93.2 | 93.1674 | km | PASS |
| C-457 | Combined range hard | MODEL | 134.4 | 134.388 | km | PASS |
| C-458 | Mission time 2 x 20 km / 15 km/h | EXACT | 2.67 | 2.66667 | h | PASS |

## 21 Genset and fuel

Genset sizing rule (smallest step whose firm-field balance with the cooling kit meets the minimum), genset balances, fuel consumption and the 25 L tank.

Claims of function "Genset and fuel" in `proofs_report.json`: 27 (22 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-463 | Genset DC output 28.5 kW x 0.95 | EXACT | 27075 | 27075 | W | PASS |
| C-464 | Hotel at HV side 825 / 0.92 (battery-only cases) | EXACT | 897 | 896.739 | W | PASS |
| C-465 | Genset-on hotel at HV side (825 + 600) / 0.92 | EXACT | 1549 | 1548.91 | W | PASS |
| C-466 | Genset balance hard = 27075 - P_cruise - (hotel + cooling kit)_HV | EXACT | 13676 | 13677 | W | PASS |
| C-467 | Genset balance firm = 27075 - P_cruise - (hotel + cooling kit)_HV | EXACT | 1826 | 1827.81 | W | PASS |
| C-468 | Genset balance soft = 27075 - P_cruise - (hotel + cooling kit)_HV | EXACT | -17134 | -17130.8 | W | PASS |
| C-469 | Genset balance firm, cooling kit off | EXACT | 2478 | 2479.99 | W | PASS |
| C-470 | Firm-field genset balance incl. hotel and cooling kit >= +1.5 kW (V4 owner rule) | EXACT | True | True |  | PASS |
| C-471 | DC-DC aux margin with the cooling kit: 2.5 kW / (hotel + kit) - 1 | EXACT | 75.4 | 75.4386 | % | PASS |
| C-472 | DC-DC aux rating covers the genset-on hotel | EXACT | True | True |  | PASS |
| C-473 | Genset sustains cruise (net of hotel): hard yes, firm yes, mud no | EXACT | True | True |  | PASS |
| C-474 | Mud with genset: pack lasts E_u / deficit | EXACT | 2.27 | 2.2696 | h | PASS |
| C-475 | Mud with genset: distance | EXACT | 34 | 34.0439 | km | PASS |
| C-476 | Fuel endurance at full load 25 / (0.3 x 28.5) | EXACT | 2.92 | 2.92398 | h | PASS |
| C-477 | Fuel energy 25 / 0.30 | EXACT | 83.3 | 83.3333 | kWh | PASS |
| C-941 | Fuel tank internal volume (500 x 300 x 200 mm less 3 mm walls) | EXACT | 28.18 | 28.1758 | L | PASS |
| C-1494 | Genset mass = 9.5 kg/kW x rating | EXACT | 270.75 | 270.75 | kg | PASS |
| C-1495 | Genset rating = smallest 0.5 kW step from 20 kW with the firm-field balance incl. the cooling kit >= 1500 W at 15 km/h | EXACT | True | True |  | PASS |
| C-1496 | Firm-field balance published (calc.py genset rule) = recomputed | EXACT | 1826.1 | 1827.81 | W | PASS |
| C-1497 | Firm-field balance (electrical.py) = recomputed | EXACT | 1826 | 1827.81 | W | PASS |
| C-1498 | Firm-field cruise speed unchanged (no requirement change needed for FM-SYS-002) | EXACT | True | True |  | PASS |
| C-1499 | Mass spiral converged: the last iteration reproduces the published genset rating and rear-bay length | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-459 genset kW = 28.5 kW, C-460 genset SFC = 0.3 L/kWh, C-461 rectifier efficiency = 0.95, C-462 DC-DC aux efficiency = 0.92, C-1493 genset specific mass (anchored on the ASSUMED 20 kW / 190 kg set), rating step and start = 9.5 kg/kW (step 0.5 kW from 20 kW).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-29 | Genset and fuel | Firm-field genset balance with hotel and cooling kit >= 1500 W (V4 requirement; was not checked before V4b) | OK | 1828 W vs 1500 W (28.5 kW genset): margin +21.9 % |
| D-66 | Genset and fuel | Fuel tank internal volume >= 25 L x 1.05 ullage | OK | 28.18 L vs 26.25 L; V5 CAD placement x +1.461 / y +0.095 m (cage front standoff, beside the cooling kit) |

## 22 Genset variant

The 265 kg off-the-shelf class genset variant: gross mass, ground pressure, the variant suspension travel, balances and the firm-field speed limit (speed at a +1500 W balance, rounded down to 0.1 km/h).

Claims of function "Genset variant" in `proofs_report.json`: 24 (23 PASS, 0 FAIL, 1 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-783 | Variant pack: least fixed point with the packaging-limited margin >= 0 | EXACT | 125 | 125 | Ah | PASS |
| C-784 | Variant pack flips vs baseline | EXACT | False | False |  | PASS |
| C-785 | Variant sized energy | MODEL | 41.26 | 41.258 | kWh | PASS |
| C-786 | Variant gross (fixed - 190 + 265 + battery) x 1.05 | EXACT | 4632 | 4632.16 | kg | PASS |
| C-787 | Variant nominal ground pressure | EXACT | 13.7 | 13.7451 | kPa | PASS |
| C-788 | Variant GP margin to 15 kPa | EXACT | 8.37 | 8.36569 | % | PASS |
| C-789 | Variant longitudinal CG | EXACT | 0.0416 | 0.0415825 | m | PASS |
| C-790 | Variant peak wheel load (rigid hull) | MODEL | 4804.6 | 4804.61 | N | PASS |
| C-791 | Variant peak wheel load, kg | MODEL | 489.8 | 489.767 | kg | PASS |
| C-792 | Variant minimum wheel load > 0 (no lift-off) | MODEL | True | True |  | PASS |
| C-793 | Variant total travel F_peak / k_w + 0.15 m (same springs) | EXACT | 0.2496 | 0.249557 | m | PASS |
| C-794 | Variant arm angle at its full bump (same arms and coil-overs) | EXACT | -10.06 | -10.0623 | deg | PASS |
| C-795 | Variant spring force at its full bump | EXACT | 21337 | 21337 | N | PASS |
| C-796 | Variant Wahl-corrected spring shear at its full bump | MODEL | 1040.3 | 1040.26 | MPa | PASS |
| C-797 | Variant firm-field cruise power | MODEL | 23.67 | 23.6674 | kW | PASS |
| C-798 | Variant firm-field genset balance with the cooling kit | EXACT | -8214 | -8211.34 | W | PASS |
| C-799 | Variant firm-field genset balance, cooling kit shed | EXACT | -7562 | -7559.16 | W | PASS |
| C-800 | Operating rule published because the balance with the kit is below 1500 W | EXACT | True | True |  | PASS |
| C-801 | Firm-field speed at which the kit-shed balance reaches 1500 W | EXACT | 9.26 | 9.25846 | km/h | PASS |
| C-802 | Genset kW needed for 1500 W with the kit at 15 km/h on firm field | EXACT | 28.13 | 28.1225 | kW | PASS |
| C-803 | Operating limit speed = speed at balance +1500 W (kit shed) rounded down to 0.1 km/h, capped at 14.0 km/h | EXACT | 9.2 | 9.2 | km/h | PASS |
| C-804 | Variant balance at the operating limit (kit shed, traction linear in speed) | EXACT | 1590.7 | 1592.24 | W | PASS |
| C-805 | Procurement requirement stays >= 20 kW (published) | EXACT | 28.5 | 28.5 | kW | PASS |

Axioms of this function (ASSUMED inputs): C-782 variant genset mass / rating / x = 265 kg (17.9 kW at x = +1.961 m).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-50 | Genset variant | Variant: nominal GP <= 15 kPa | OK | 13.75 kPa, gross 4632 kg |
| D-51 | Genset variant | Variant: arm angle at full bump <= 35 deg (same arms and coil-overs) | OK | -10.06 deg |
| D-52 | Genset variant | Variant: no road-wheel lift-off | OK | min 4283 N |
| D-53 | Genset variant | Variant (17.9 kW set): firm-field genset balance >= 1500 W at the published operating limit (cooling kit shed, cruise <= 9.2 km/h) | OK | 1592 W at 9.2 km/h (balance reaches +1500 W at 9.26 km/h); with the kit at 15 km/h -8211 W, kit shed at 15 km/h -7559 W; the procurement requirement stays >= 28.5 kW |
| D-81 | Genset variant | Variant pack (packaging-limited) covers its sized energy and FM-SYS-009 40 km contingency | OK | 125.0 Ah, margin 4.71 %, contingency 41.6 km |

## 23 Electrical

DC bus and motor phase currents from the shaft ratings and the efficiency chain; C-rates; fuses (next standard size at 1.25 times the current); cable sizes from the IEC 60364-5-52 ampacity table with the 0.82 derate; 24 V branches and feeder volt drop; DC-link pre-charge and active discharge; insulation-monitor thresholds; auxiliary bus loads.

Claims of function "Electrical" in `proofs_report.json`: 51 (46 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-480 | DC bus peak current 2 x 20 kW shaft / 0.92 / V_min | EXACT | 143.8 | 143.777 | A | PASS |
| C-481 | DC bus continuous current 2 x 10 kW shaft / 0.92 / V_nom | EXACT | 62.9 | 62.9026 | A | PASS |
| C-482 | Convention: DC current = shaft / (motor_eff x inverter_eff) / V (one chain in both scripts) | EXACT | 143.8 | 143.78 | A | PASS |
| C-483 | Convention: drivetrain_eff = motor_inverter_eff x final_drive_eff | EXACT | 0.8 | 0.8 | - | PASS |
| C-484 | C-rate peak I / Ah | EXACT | 1.15 | 1.15022 | 1/h | PASS |
| C-485 | C-rate continuous | EXACT | 0.5 | 0.503221 | 1/h | PASS |
| C-486 | Motor phase current P_shaft / (sqrt3 V_ll pf eta_motor) | MODEL | 77.3 | 77.2669 | A | PASS |
| C-488 | Main fuse = next standard size >= 1.25 I_peak | EXACT | 200 | 200 | A | PASS |
| C-489 | Main fuse >= 1.25 I_peak | EXACT | True | True |  | PASS |
| C-490 | Main fuse ratio to peak | EXACT | 1.391 | 1.39082 | - | PASS |
| C-491 | Genset current limit ceil(28.5 kW / V_min) | EXACT | 95 | 95 | A | PASS |
| C-492 | Inverter fuse = next standard size >= 1.25 x 71.9 A | EXACT | 100 | 100 | A | PASS |
| C-493 | Genset fuse = next standard size >= 1.25 x 95.0 A | EXACT | 125 | 125 | A | PASS |
| C-494 | 24 V main fuse = next standard size >= 1.25 x 104.2 A | EXACT | 160 | 160 | A | PASS |
| C-495 | Winch fuse = next standard size >= 1.25 x 187.5 A | EXACT | 250 | 250 | A | PASS |
| C-497 | HV bus (main fuse): smallest IEC size with I_z >= I_n 200 A | MODEL | 70 | 70 | mm2 | PASS |
| C-498 | HV bus (main fuse): load-only size published alongside | MODEL | 35 | 35 | mm2 | PASS |
| C-499 | Inverter feed (inverter fuse): smallest IEC size with I_z >= I_n 100 A | MODEL | 25 | 25 | mm2 | PASS |
| C-500 | Inverter feed (inverter fuse): load-only size published alongside | MODEL | 16 | 16 | mm2 | PASS |
| C-501 | Genset DC (genset fuse): smallest IEC size with I_z >= I_n 125 A | MODEL | 35 | 35 | mm2 | PASS |
| C-502 | Genset DC (genset fuse): load-only size published alongside | MODEL | 25 | 25 | mm2 | PASS |
| C-503 | DC-DC HV in (16 A fuse): smallest IEC size with I_z >= I_n 16 A | MODEL | 2.5 | 2.5 | mm2 | PASS |
| C-504 | DC-DC HV in (16 A fuse): load-only size published alongside | MODEL | 2.5 | 2.5 | mm2 | PASS |
| C-505 | 24 V main (aux main fuse): smallest IEC size with I_z >= I_n 160 A | MODEL | 50 | 50 | mm2 | PASS |
| C-506 | 24 V main (aux main fuse): load-only size published alongside | MODEL | 25 | 25 | mm2 | PASS |
| C-507 | Winch 24 V (winch fuse): smallest IEC size with I_z >= I_n 250 A | MODEL | 95 | 95 | mm2 | PASS |
| C-508 | Winch 24 V (winch fuse): load-only size published alongside | MODEL | 70 | 70 | mm2 | PASS |
| C-509 | Motor phase: smallest IEC size with I_z >= peak phase current (no fuse; inverter current limit) | MODEL | 16 | 16 | mm2 | PASS |
| C-510 | 24 V branch heating_pads: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-511 | 24 V branch ventilation: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-512 | 24 V branch compute: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-513 | 24 V branch comms: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-514 | 24 V branch cameras_lights: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-515 | 24 V branch threat_radar: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-516 | 24 V branch threat_acoustic_processing: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-517 | 24 V branch gimbal: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-518 | 24 V branch cooling_kit: I_B <= I_n <= I_z and drop <= 3 % | MODEL | True | True |  | PASS |
| C-519 | 24 V main feeder volt drop 2 rho L I / A | EXACT | 0.91 | 0.911458 | % | PASS |
| C-521 | Pre-charge R = t95 / (C ln 20)  (95 % at 3 tau) | EXACT | 167 | 166.904 | ohm | PASS |
| C-522 | Pre-charge resistor energy per cycle = C V\^2 / 2 | EXACT | 75.6 | 75.5827 | J | PASS |
| C-523 | Active discharge R = t / (C ln(V0/60)) | EXACT | 2676 | 2675.63 | ohm | PASS |
| C-524 | Discharge time to 60 V with published R | EXACT | 5 | 5.0007 | s | PASS |
| C-525 | IMD fault threshold 100 ohm/V x V_max | EXACT | 38880 | 38880 | ohm | PASS |
| C-526 | IMD warning threshold 500 ohm/V x V_max | EXACT | 194400 | 194400 | ohm | PASS |
| C-527 | Aux bus load 825 W / 24 V | EXACT | 34.38 | 34.375 | A | PASS |
| C-528 | Aux bus load with cooling kit 1425 W / 24 V | EXACT | 59.38 | 59.375 | A | PASS |

Axioms of this function (ASSUMED inputs): C-478 motor + inverter efficiency (DC -> shaft) = 0.92, C-479 motor efficiency (inverter = 0.92/0.95) = 0.95, C-487 fuse rule factor (ceiling to next standard size) = 1.25 x I, C-496 IEC 60364-5-52 B.52.12 ampacity table + 0.82 derate = 0.82 derate at 50 C, C-520 DC-link capacitance = 1000 uF.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-30 | Electrical | Fuse rule never falls below 1.25 I (ceiling to standard list, all I up to 320 A) | OK | by construction |
| D-31 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: HV bus (main fuse) | OK | I_B 143.8 A, I_n 200 A, I_z 237.0 A (70 mm2) |
| D-32 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: Inverter feed (inverter fuse) | OK | I_B 71.9 A, I_n 100 A, I_z 122.2 A (25 mm2) |
| D-33 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: Genset DC (genset fuse) | OK | I_B 95.0 A, I_n 125 A, I_z 151.7 A (35 mm2) |
| D-34 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: DC-DC HV in (16 A fuse) | OK | I_B 9.0 A, I_n 16 A, I_z 29.5 A (2.5 mm2) |
| D-35 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: 24 V main (aux main fuse) | OK | I_B 104.2 A, I_n 160 A, I_z 184.5 A (50 mm2) |
| D-36 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: Winch 24 V (winch fuse) | OK | I_B 187.5 A, I_n 250 A, I_z 288.6 A (95 mm2) |

## 24 Life support

Oxygen contents per cylinder (real-gas $Z$ from the Schmidt-Wagner reference equation of state), CO2 steady state and time to alarm, ventilation power, auxiliary battery runtimes, the steady-state cell heat balance at +45 °C with and without the cooling kit, exhaust-to-intake separation.

Claims of function "Life support" in `proofs_report.json`: 41 (26 PASS, 0 FAIL, 15 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-533 | O2 usable free litres V (p_f/Z_f - p_r/Z_r) / p_atm | MODEL | 380.4 | 380.357 | L | PASS |
| C-534 | O2 duration at 6 L/min = usable / flow | EXACT | 63.4 | 63.3928 | min | PASS |
| C-535 | O2 duration at 15 L/min = usable / flow | EXACT | 25.4 | 25.3571 | min | PASS |
| C-536 | O2 duration two casualties at 6 L/min each | EXACT | 31.7 | 31.6964 | min | PASS |
| C-539 | Cell free volume L W H - 2 x 0.10 | EXACT | 2.05 | 2.05 | m3 | PASS |
| C-540 | CO2 steady state C0 + G/Q (well-mixed) | MODEL | 1020 | 1020 | ppm | PASS |
| C-541 | Time to 5000 ppm, fan off (Q=0): V (C_a - C0)/G | MODEL | 18.8 | 18.778 | min | PASS |
| C-542 | Any leakage Q>0 lengthens it: -(V/Q) ln(1 - Q dC/G) >= V dC/G | EXACT | True | True |  | PASS |
| C-543 | 120 s intake shut-off inside the CO2 margin | EXACT | True | True |  | PASS |
| C-544 | Air changes per hour Q / V_free | EXACT | 24.4 | 24.3902 | 1/h | PASS |
| C-545 | Fan power at 50 mbar: Q (dp + filter)/eta | MODEL | 188 | 187.5 | W | PASS |
| C-546 | 80 W fan budget does NOT close at 50 mbar (published gap) | MODEL | True | True |  | PASS |
| C-547 | Aux battery runtime_h_pads_only = 864 Wh / 300 W | EXACT | 2.88 | 2.88 | h | PASS |
| C-548 | Aux battery runtime_h_pads_vent = 864 Wh / 380 W | EXACT | 2.27 | 2.27368 | h | PASS |
| C-549 | Aux battery runtime_h_full_hotel = 864 Wh / 825 W | EXACT | 1.05 | 1.04727 | h | PASS |
| C-550 | Aux battery pads+vent at -20 C (x0.6) | EXACT | 1.36 | 1.36421 | h | PASS |
| C-551 | Heating alone covers the 2.67 h mission on aux battery | EXACT | True | True |  | PASS |
| C-552 | Aux battery recharge with the cooling kit on: 36 Ah / (104.2 A - (hotel + kit)/24 V) | EXACT | 0.8 | 0.803721 | h | PASS |
| C-562 | Envelope U = 1/(1/h_i + t/k + 1/h_o) (steel resistance neglected) | MODEL | 5 | 5 | W/m2K | PASS |
| C-563 | Envelope UA over the 6 cell faces | MODEL | 56.5 | 56.5 | W/K | PASS |
| C-564 | Ventilation conductance Q rho cp | MODEL | 15.52 | 15.5246 | W/K | PASS |
| C-565 | Solar gain through the roof: U A_roof alpha s G / h_o (sol-air excess) | MODEL | 202.5 | 202.5 | W | PASS |
| C-566 | Cell temperature, kit off: T_amb + (Q_int + Q_sol)/(UA + m cp) | MODEL | 53.4 | 53.3652 | C | PASS |
| C-567 | Cell temperature, kit on: T_amb + (Q_int + Q_sol - 1.0 kW)/(UA + m cp) | MODEL | 39.5 | 39.4811 | C | PASS |
| C-568 | Kit capacity exceeds the cell heat gain (cell held below ambient) | EXACT | True | True |  | PASS |
| C-951 | Exhaust outlet to cell ventilation intake distance | EXACT | 3.466 | 3.46591 | m | PASS |

Axioms of this function (ASSUMED inputs): C-529 O2 cylinder / fill / residual = 2 L (200 / 20 bar), C-530 O2 Z at 200 bar, 20 C = 0.9391, C-531 O2 Z at 20 bar, 20 C = 0.9866, C-532 atmospheric pressure for free litres = 1.01325 bar, C-537 CO2 generation per person = 0.25 L/min, C-538 occupant volume each = 0.1 m3, C-553 heat balance: ambient = 45, C-554 heat balance: casualty heat each = 100, C-555 heat balance: electronics in cell = 200, C-556 heat balance: solar irradiance = 800, C-557 heat balance: shading factor (cage over the roof) = 0.5, C-558 heat balance: liner k = 0.4, C-559 heat balance: inside film h_i = 8, C-560 heat balance: outside film h_o = 20, C-561 heat balance: roof solar absorptance = 0.9.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-70 | Life support | Exhaust to ventilation intake separation > 3 m | OK | 3.466 m (straight line; plume re-ingestion in a tail wind not excluded) |

## 25 Comms

Fibre link budget and margin; distance covered during a 30 s link loss; design minimum bend radius; proof load on the glass; unwinding tension against the proof load; pay-out speed.

Claims of function "Comms" in `proofs_report.json`: 15 (10 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-571 | Fibre link loss | EXACT | 9.6 | 9.6 | dB | PASS |
| C-572 | Fibre link margin = (Tx - Rx) - loss | EXACT | 14.4 | 14.4 | dB | PASS |
| C-573 | Distance in 30 s link loss at cruise | EXACT | 125 | 125 | m | PASS |
| C-574 | Distance in 30 s at creep <= 50 m (doc 05 FM-CTL-006) | EXACT | True | True |  | PASS |
| C-944 | Design minimum bend radius 4 x 7.5 mm | EXACT | 30 | 30 | mm | PASS |
| C-945 | Proof stress 100 kpsi in GPa (lbf/in2 from SI definitions) | EXACT | 0.6895 | 0.689476 | GPa | PASS |
| C-946 | Proof load on the 125 um glass | EXACT | 8.461 | 8.46114 | N | PASS |
| C-948 | Unwinding tension / proof load | EXACT | 0.0591 | 0.0590937 | - | PASS |
| C-949 | Pay-out speed at 15 km/h | EXACT | 4.167 | 4.16667 | m/s | PASS |
| C-950 | Stationary bobbin: no spool rpm or brake figures are published | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-569 fibre attenuation / connectors / splices = 0.35 dB/km (4x0.5, 2x0.3 dB), C-570 Tx power / Rx sensitivity = 0 dBm (-24 dBm), C-942 G.657.A2 minimum bend radius / design margin = 7.5 mm (x 4), C-943 fibre proof test = 100 kpsi, C-947 fibre unwinding tension at 4.17 m/s (stationary bobbin, end pay-off) = 0.5 N (upper bound).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-67 | Comms | Fibre fairlead roller radius >= 30 mm (4 x G.657.A2 7.5 mm) | OK | 40 mm design value (ASSUMED, to CAD) |
| D-68 | Comms | Fibre guide tube bend radius >= 30 mm | OK | 50 mm design value (ASSUMED, to CAD) |
| D-69 | Comms | Fibre unwinding tension (stationary bobbin, ASSUMED < 0.5 N at 4.17 m/s) below the fibre proof-test load | OK | 0.5 N vs 8.46 N (5.9 % of proof); tension to be confirmed by an unwinding test |

## 26 Threat warning

Detection-to-impact timeline (doc 13 section 4 table).

Claims of function "Threat warning" in `proofs_report.json`: 12 (9 PASS, 0 FAIL, 3 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-578 | Time to impact at 300 m = R/v | EXACT | 10 | 10 | s | PASS |
| C-579 | Time left after confirmation at 300 m | EXACT | 8.5 | 8.5 | s | PASS |
| C-580 | Screen formed before arrival at 300 m (yes/marginal/no) | EXACT | 1 | 1 |  | PASS |
| C-581 | Time to impact at 150 m = R/v | EXACT | 5 | 5 | s | PASS |
| C-582 | Time left after confirmation at 150 m | EXACT | 3.5 | 3.5 | s | PASS |
| C-583 | Screen formed before arrival at 150 m (yes/marginal/no) | EXACT | 0 | 0 |  | PASS |
| C-584 | Time to impact at 100 m = R/v | EXACT | 3.3 | 3.33333 | s | PASS |
| C-585 | Time left after confirmation at 100 m | EXACT | 1.8 | 1.83333 | s | PASS |
| C-586 | Screen formed before arrival at 100 m (yes/marginal/no) | EXACT | -1 | -1 |  | PASS |

Axioms of this function (ASSUMED inputs): C-575 FPV closing speed = 30 m/s, C-576 confirmation + state change = 1.5 s, C-577 smoke bloom time = 2 s (to 4 s).

## 27 Overwatch mast

Sensor height; gust loads, base moments and stresses; overturning about the track outer edge; tip deflection, sensor slope and first mode (lower-bound and mean stiffness); tip-wall rule; stabilisation requirement; line-of-sight, horizon and Johnson-criteria ranges; cue-to-confirm times; raise energy and drive power.

Claims of function "Overwatch mast" in `proofs_report.json`: 69 (60 PASS, 0 FAIL, 9 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-594 | Hull (capsule) roof = clearance + pan + H_ext | EXACT | 1.762 | 1.762 | m | PASS |
| C-595 | Stub top = capsule roof + stub = cage roof (OAH) | EXACT | 2.262 | 2.262 | m | PASS |
| C-596 | Sensor height = capsule roof + stub + stroke | EXACT | 6.262 | 6.262 | m | PASS |
| C-597 | Gust dynamic pressure rho v\^2 / 2 | EXACT | 310.1 | 310.078 | Pa | PASS |
| C-598 | Tube drag q Cd d L | MODEL | 119.07 | 119.07 | N | PASS |
| C-599 | Stub drag q Cd d s (taken fully exposed) | MODEL | 18.6 | 18.6047 | N | PASS |
| C-600 | Moment at mast base (stub top) F_t L/2 + F_g L | EXACT | 282.8 | 282.791 | N m | PASS |
| C-601 | Base moment at the capsule roof F_t (s+L/2) + F_g (s+L) + F_s s/2 | EXACT | 352.6 | 352.559 | N m | PASS |
| C-602 | Base stress at capsule roof M / Z (100x3 stub) | MODEL | 16.38 | 16.3791 | MPa | PASS |
| C-603 | Mast base section stress M_mb / Z (100x3) | MODEL | 13.14 | 13.1379 | MPa | PASS |
| C-604 | Base utilisation sigma / 240 MPa | MODEL | 0.068 | 0.0682463 | - | PASS |
| C-605 | Tipping lever = track centres / 2 + track width / 2 (track outer edge, not half the cage-set overall width) | EXACT | 1.105 | 1.105 | m | PASS |
| C-606 | Overturning safety factor M_restore / M_overturn (about the track outer edge) | MODEL | 13.7 | 13.7416 | - | PASS |
| C-607 | Stub-top rotation V s\^2/2EI_s + M s/EI_s | MODEL | 2.12 | 2.12325 | mrad | PASS |
| C-608 | Mast tip deflection P L\^3/3EI + w L\^4/8EI, lower-bound EI (tip tube) | MODEL | 62.2 | 62.2385 | mm | PASS |
| C-609 | Sensor slope P L\^2/2EI + w L\^3/6EI + stub rotation, lower-bound EI (tip tube) | MODEL | 23.4 | 23.3881 | mrad | PASS |
| C-610 | First mode sqrt(k/m_eff)/2pi, stub+mast, m_eff = M + 33/140 m, lower-bound EI (tip tube) | MODEL | 1.94 | 1.94058 | Hz | PASS |
| C-611 | Mast tip deflection P L\^3/3EI + w L\^4/8EI, mean EI | MODEL | 28 | 27.9855 | mm | PASS |
| C-612 | Sensor slope P L\^2/2EI + w L\^3/6EI + stub rotation, mean EI | MODEL | 11.7 | 11.685 | mrad | PASS |
| C-613 | First mode sqrt(k/m_eff)/2pi, stub+mast, m_eff = M + 33/140 m, mean EI | MODEL | 2.73 | 2.73396 | Hz | PASS |
| C-614 | Gust tip slope (lower bound) <= 25 mrad | EXACT | True | True |  | PASS |
| C-615 | Owner tip tube 60x2.5: lower-bound slope (published as not meeting 25 mrad) | MODEL | 33.65 | 33.6539 | mrad | PASS |
| C-616 | Tip wall = smallest 0.5 mm step from 2.5 mm meeting 25 mrad (OD unchanged) | EXACT | 4 | 4 | mm | PASS |
| C-617 | Sections nest: radial gap between each section ID and the next OD > 0 | EXACT | True | True |  | PASS |
| C-619 | Stabilisation REQUIREMENT ratio = 25 mrad / 0.1 mrad | EXACT | 250 | 250 | - | PASS |
| C-620 | Stabilisation REQUIREMENT in dB = 20 log10(250) | EXACT | 48 | 47.9588 | dB | PASS |
| C-621 | Computed gust base motion within the 250:1 requirement | EXACT | True | True |  | PASS |
| C-622 | Required base-motion rejection = gust slope / 0.1 mrad | EXACT | 234 | 233.881 | - | PASS |
| C-623 | Required rejection in dB 20 log10(ratio) | EXACT | 47.4 | 47.3799 | dB | PASS |
| C-624 | Mast mode band brackets hull bounce (coupling possible only if mast up on the move) | EXACT | False | False |  | PASS |
| C-625 | LoS (similar triangles) roof, 3 m embankment / shrub line, R 150 m | EXACT | 7.8 | 7.797 | m | PASS |
| C-626 | LoS (similar triangles) mast, 3 m embankment / shrub line, R 150 m | EXACT | 0 | 0 | m | PASS |
| C-627 | LoS (similar triangles) roof, 3 m embankment / shrub line, R 300 m | EXACT | 13.3 | 13.332 | m | PASS |
| C-628 | LoS (similar triangles) mast, 3 m embankment / shrub line, R 300 m | EXACT | 0 | 0 | m | PASS |
| C-629 | LoS (similar triangles) roof, 6 m hedgerow, R 150 m | EXACT | 16.3 | 16.2795 | m | PASS |
| C-630 | LoS (similar triangles) mast, 6 m hedgerow, R 150 m | EXACT | 5.3 | 5.2795 | m | PASS |
| C-631 | LoS (similar triangles) roof, 6 m hedgerow, R 300 m | EXACT | 30.3 | 30.297 | m | PASS |
| C-632 | LoS (similar triangles) mast, 6 m hedgerow, R 300 m | EXACT | 4.3 | 4.297 | m | PASS |
| C-633 | LoS (similar triangles) roof, 12 m forest belt, R 150 m | EXACT | 31.5 | 31.476 | m | PASS |
| C-634 | LoS (similar triangles) mast, 12 m forest belt, R 150 m | EXACT | 23.5 | 23.476 | m | PASS |
| C-635 | LoS (similar triangles) roof, 12 m forest belt, R 300 m | EXACT | 60.7 | 60.69 | m | PASS |
| C-636 | LoS (similar triangles) mast, 12 m forest belt, R 300 m | EXACT | 40.7 | 40.69 | m | PASS |
| C-637 | Monotonicity: dy/dh = 1 - R/D < 0 for R > D (raising sensor lowers min visible altitude) | EXACT | True | True |  | PASS |
| C-638 | Optical horizon constant sqrt(2 k R_e), k = 7/6 (EO/IR) | EXACT | 3.856 | 3.8556 | km/sqrt(m) | PASS |
| C-639 | Radio horizon constant sqrt(2 k R_e), k = 4/3 (labelled separately) | EXACT | 4.122 | 4.12181 | km/sqrt(m) | PASS |
| C-640 | Optical horizon roof camera to 50 m target | MODEL | 33.1 | 33.062 | km | PASS |
| C-641 | Optical horizon mast to 50 m target | MODEL | 36.9 | 36.9115 | km | PASS |
| C-642 | Radio horizon mast to 50 m target | MODEL | 39.5 | 39.46 | km | PASS |
| C-643 | Johnson detection EO R = d / (n IFOV) | MODEL | 6750 | 6750 | m | PASS |
| C-644 | Johnson recognition EO | MODEL | 2250 | 2250 | m | PASS |
| C-645 | Johnson detection IR | MODEL | 438 | 437.5 | m | PASS |
| C-646 | Johnson recognition IR | MODEL | 146 | 145.833 | m | PASS |
| C-647 | EO narrow FOV = N IFOV | EXACT | 2.44 | 2.44462 | deg | PASS |
| C-648 | EO narrow FOV covers +/-5 deg radar cue | EXACT | False | False |  | PASS |
| C-649 | IR FOV covers +/-5 deg radar cue | EXACT | True | True |  | PASS |
| C-650 | Cue-to-confirm: time left after 180 deg slew at 300 m | EXACT | 7 | 7 | s | PASS |
| C-651 | Cue-to-confirm: time left after 180 deg slew at 150 m | EXACT | 2 | 2 | s | PASS |
| C-653 | Raise+lower energy 150 W x 2 x 10 s | EXACT | 0.83 | 0.833333 | Wh | PASS |
| C-654 | Lift work: section k rises k x stroke/4, gimbal full stroke | EXACT | 365.8 | 365.754 | J | PASS |
| C-655 | Drive input covers lift power at the 10 s requirement: W / t / eta <= drive_w | MODEL | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-587 mast stroke = 4 m, C-588 mast-up operating wind (gust factor 1.5) = 15 m/s, C-589 Fischer26E-LE gimbal data (mass, area, optics) = 1.5 kg etc., C-590 Johnson pixels detect / recognise = 2 px (6 px), C-591 stub post length (capsule roof -> cage roof) = 0.5 m, C-592 mast base / tip OD (V4 owner decision) = 100 mm (tip 60 mm), C-593 gust tip slope limit (lower bound) = 25 mrad, C-618 gimbal stabilisation requirement: residual LOS jitter = 0.1 mrad (base motion <= 2 Hz), C-652 mast raise time (REQUIREMENT on the drive, not measured) = 10 s.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-37 | Overwatch mast | Gimbal stabilisation requirement stated for the full gust slope and residual inside EO narrow half-FOV | OK | requirement: 234:1 (47.4 dB) at <= 2 Hz; residual 0.10 mrad = 0.0047 of the 21.3 mrad half-FOV (4.5 IFOV) |
| D-38 | Overwatch mast | Mast/hull-bounce coupling excluded: mast-up-on-move prohibited by interlock (FM-MST-022) | OK | mast mode 1.94-2.73 Hz vs hull bounce 1.62 Hz; interlock: FM-MST-022: any motion command first auto-stows; stowed-and-locked switch in the traction enable chain (FM-ICD-039) |

## 28 Winch and tow

Winch line pull against bog drag; rope minimum breaking load; tow-eye rating; tow lugs as EN 1993-1-8 pin plates (bearing, minimum edge distances, weld throat); front tow eyes on the rail tips and the rail capacity under a tow, with the 10° towing procedure limit. The rear tow-frame base is in section 9. The rail-to-hull bolt claims below assume all 6 bolts per rail act on the hull front end plate; as drawn only 1 of the 6 lands on it (defect D3, section 34), so these PASS results do not apply to the drawn joint.

Claims of function "Winch and tow" in `proofs_report.json`: 35 (33 PASS, 0 FAIL, 2 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-657 | Line pull 2 t x g | EXACT | 19.6 | 19.62 | kN | PASS |
| C-658 | Bog drag 0.6 W | MODEL | 27.3 | 27.3004 | kN | PASS |
| C-659 | Single line pull >= bog drag | EXACT | False | False |  | PASS |
| C-660 | Rope MBL minimum = ceil(2 x line pull) (a minimum rounds UP) | EXACT | 40 | 40 | kN | PASS |
| C-661 | Tow eye rating 2 W each | EXACT | 91 | 91.0014 | kN | PASS |
| C-662 | Winch 24 V current 4500 W / 24 V | EXACT | 188 | 187.5 | A | PASS |
| C-894 | Tow lug bearing utilisation F / (1.5 t d fy) | EXACT | 0.7768 | 0.776794 | - | PASS |
| C-895 | Tow lug a_min = F/(2 t fy) + 2 d0/3 (F = rating/0.8) | EXACT | 32.02 | 32.0214 | mm | PASS |
| C-896 | Tow lug c_min = F/(2 t fy) + d0/3 | EXACT | 24.02 | 24.0214 | mm | PASS |
| C-897 | Tow lug a, c rounded up to 5 mm | EXACT | True | True |  | PASS |
| C-898 | Tow lug weld base length = lug width 2c + d0; eccentricity = outer radius (ASSUMED) | EXACT | True | True |  | PASS |
| C-899 | Tow lug weld utilisation, pull along the axis, at the selected throat | MODEL | 0.2602 | 0.260175 | - | PASS |
| C-900 | Tow lug weld utilisation, pull at 30 deg in the lug plane, at the selected throat | MODEL | 0.7384 | 0.73845 | - | PASS |
| C-901 | Tow lug weld throat = smallest catalogue throat with both cases <= 0.8 | EXACT | 8 | 8 | mm | PASS |
| C-902 | Front tow eyes at the rail tips: rating 2 W each | EXACT | 91 | 91.0014 | kN | PASS |
| C-903 | Front tow-eye hole x = rail tip + end cap + lug outer radius | EXACT | 2.36 | 2.36 | m | PASS |
| C-904 | Front tow-lug tip beyond the guard front face (calc.py tow_front_lug_beyond_front_m) = hole x + lug outer radius - guard face (CAD RE-BASELINE consistency check) | EXACT | 0.096 | 0.096 | m | PASS |
| C-906 | Published towing procedure limit = 10 deg and the rail tow cases are 0 / +-10 deg | EXACT | True | True |  | PASS |
| C-907 | baseline: rail utilisation under a front tow eye, 2 W at +0 deg (axial + lateral share + 1 g) | MODEL | 0.2374 | 0.237375 | - | PASS |
| C-908 | baseline: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at +0 deg, prying ignored | MODEL | 0.1561 | 0.156095 | - | PASS |
| C-909 | baseline: rail utilisation under a front tow eye, 2 W at +10 deg (axial + lateral share + 1 g) | MODEL | 0.7444 | 0.744428 | - | PASS |
| C-910 | baseline: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at +10 deg, prying ignored | MODEL | 0.3635 | 0.363552 | - | PASS |
| C-911 | baseline: rail utilisation under a front tow eye, 2 W at -10 deg (axial + lateral share + 1 g) | MODEL | 0.7444 | 0.744428 | - | PASS |
| C-912 | baseline: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at -10 deg, prying ignored | MODEL | 0.3635 | 0.363552 | - | PASS |
| C-913 | variant_265kg: rail utilisation under a front tow eye, 2 W at +0 deg (axial + lateral share + 1 g) | MODEL | 0.2366 | 0.236622 | - | PASS |
| C-914 | variant_265kg: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at +0 deg, prying ignored | MODEL | 0.1558 | 0.155823 | - | PASS |
| C-915 | variant_265kg: rail utilisation under a front tow eye, 2 W at +10 deg (axial + lateral share + 1 g) | MODEL | 0.7436 | 0.743675 | - | PASS |
| C-916 | variant_265kg: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at +10 deg, prying ignored | MODEL | 0.3633 | 0.36328 | - | PASS |
| C-917 | variant_265kg: rail utilisation under a front tow eye, 2 W at -10 deg (axial + lateral share + 1 g) | MODEL | 0.7436 | 0.743675 | - | PASS |
| C-918 | variant_265kg: rail-to-hull bolts (6 x M16 10.9) under a front tow eye at -10 deg, prying ignored | MODEL | 0.3633 | 0.36328 | - | PASS |
| C-919 | Rail capacity angle for the front tow (largest angle with rails and bolts <= 0.8, both gensets, bisection) | MODEL | 11.1 | 11.1159 | deg | PASS |
| C-920 | Rail = lightest catalogue RHS b x 190 x t searched from 60x190x4: every lighter catalogue section is rejected and fails a tow (0/+-10 deg), fairlead (0/+-25 deg) or cradle-reaction case (independent recomputation; items held, APPROXIMATE) | EXACT | True | True |  | PASS |
| C-921 | Rail section is the selected catalogue RHS (published front_module.rails = geometry) | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-656 bog drag coefficient = 0.6 x W, C-905 towing procedure limit: tow line <= this angle off the vehicle axis (front tow eyes at the rail tips) = 10 deg.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-60 | Winch and tow | Tow eye lug (2 W each): bearing utilisation <= 0.8 and EN 1993-1-8 Type A geometry met | OK | 10 mm S355 plate, 24 mm hole for the 22 mm shackle pin, a 35 mm, c 25 mm |
| D-61 | Winch and tow | Tow-eye lug weld to the hull plate (2 W each, axial and 30 deg in-plane): utilisation <= 0.8 (EN 1993-1-8 directional method) | OK | double fillet, throat 8 mm (leg 11.3 mm) on the 10 mm lug, utilisation 0.26 axial / 0.74 at 30 deg; out-of-plane pull, lug base section and hull plate not covered |
| D-62 | Winch and tow | Front tow eyes at the rail tips (2 W axial + lateral at 0 and +-10 deg, towing procedure limit): rails and rail-to-hull bolts utilisation <= 0.8 | OK | RHS 90x190x4, max 0.744; lateral share 50/50 through the guard bottom front rail (ASSUMED); end cap, its welds and the net slit not checked |
| D-63 | Winch and tow | Towing procedure limit (10 deg) within the rail capacity angle of the front tow eyes | OK | capacity 11.1 deg with RHS 90x190x4 |

## 29 Front module

Front-module rails (cantilever from the hull front, 4 g vertical, 2 g forward, 1 g lateral), rail-to-hull bolts, genset adapter flats, guard members and welds under the fairlead pull, deck plate, winch cradle (channels, bolts, top plate) at 0 and ±30°, rails under the winch-cradle and fairlead loads at 0 and ±25°, for the baseline genset and the 265 kg variant. The rail-to-hull bolt checks assume all 6 bolts per rail act; as drawn only 1 lands on the hull front end plate (defect D3, section 34).

Claims of function "Front module" in `proofs_report.json`: 88 (83 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-807 | Rail cantilever from the hull front end plate (V5 CAD) = cage/2 + 0.63 - 0.010 - L_ext/2 | EXACT | 1.02 | 1.02 | m | PASS |
| C-808 | Rail tip x (CAD 2.301 m at the V5 cage) | EXACT | 2.301 | 2.301 | m | PASS |
| C-809 | RHS 90x190x4 Z_x = I_x / (h/2) | EXACT | 107866 | 107866 | mm3 | PASS |
| C-810 | RHS 90x190x4 Z_y = I_y / (b/2) | EXACT | 70669 | 70668.6 | mm3 | PASS |
| C-811 | Rails delta = 2 x RHS 90x190x4 x 1.020 m - base 2 x RHS 60x190x4 x 0.955 m | EXACT | 5.819 | 5.81905 | kg | PASS |
| C-812 | baseline: rail utilisation, 4 g vertical (worse rail, lever-rule share) | MODEL | 0.2427 | 0.242675 | - | PASS |
| C-813 | baseline: rail utilisation, 1 g + 2 g forward (axial + hogging) | MODEL | 0.1274 | 0.127358 | - | PASS |
| C-814 | baseline: rail utilisation, 1 g + 1 g lateral (corner stress) | MODEL | 0.1914 | 0.191378 | - | PASS |
| C-815 | baseline: rail-to-hull bolt (M16 10.9, 6 per rail) utilisation, 4 g, prying ignored | MODEL | 0.0877 | 0.087687 | - | PASS |
| C-816 | baseline: genset enters the rails as 2 x m/2 at x_gen -+ 0.22 m (adapter flats) | EXACT | True | True |  | PASS |
| C-817 | baseline: adapter flat 25x20 bending P a / (b t\^2/6) / allowable | MODEL | 0.6734 | 0.673367 | - | PASS |
| C-818 | variant_265kg: rail utilisation, 4 g vertical (worse rail, lever-rule share) | MODEL | 0.2397 | 0.239665 | - | PASS |
| C-819 | variant_265kg: rail utilisation, 1 g + 2 g forward (axial + hogging) | MODEL | 0.1255 | 0.125494 | - | PASS |
| C-820 | variant_265kg: rail utilisation, 1 g + 1 g lateral (corner stress) | MODEL | 0.1888 | 0.188775 | - | PASS |
| C-821 | variant_265kg: rail-to-hull bolt (M16 10.9, 6 per rail) utilisation, 4 g, prying ignored | MODEL | 0.0866 | 0.0865992 | - | PASS |
| C-822 | variant_265kg: genset enters the rails as 2 x m/2 at x_gen -+ 0.22 m (adapter flats) | EXACT | True | True |  | PASS |
| C-823 | variant_265kg: adapter flat 25x20 bending P a / (b t\^2/6) / allowable | MODEL | 0.6591 | 0.659066 | - | PASS |
| C-824 | Winch / rope / fairlead rise = cradle channel height + top plate | EXACT | 0.085 | 0.085 | m | PASS |
| C-825 | Fairlead height above the deck = CAD 0.115 m + rise | EXACT | 0.2 | 0.2 | m | PASS |
| C-826 | Guard front_rail_mid SHS 70x4 under the 1.5 x 2 t fairlead pull: M / Z / allowable | MODEL | 0.7212 | 0.721172 | - | PASS |
| C-827 | Guard front_rail_mid at the V4 SHS 40x40x3 | MODEL | 3.11 | 3.10966 | - | PASS |
| C-828 | Guard front_rail_mid is the lightest catalogue SHS with utilisation <= 0.8 | EXACT | True | True |  | PASS |
| C-829 | Guard front_rail_bot SHS 70x4 under the 1.5 x 2 t fairlead pull: M / Z / allowable | MODEL | 0.7212 | 0.721172 | - | PASS |
| C-830 | Guard front_rail_bot at the V4 SHS 40x40x3 | MODEL | 3.11 | 3.10966 | - | PASS |
| C-831 | Guard front_rail_bot is the lightest catalogue SHS with utilisation <= 0.8 | EXACT | True | True |  | PASS |
| C-832 | Guard front_posts SHS 60x4 under the 1.5 x 2 t fairlead pull: M / Z / allowable | MODEL | 0.7926 | 0.792559 | - | PASS |
| C-833 | Guard front_posts at the V4 SHS 40x40x3 | MODEL | 2.439 | 2.43895 | - | PASS |
| C-834 | Guard front_posts is the lightest catalogue SHS with utilisation <= 0.8 | EXACT | True | True |  | PASS |
| C-836 | Deck 6 mm under the cooling_kit (14 kg, 4 g): sigma / 115 MPa | MODEL | 0.1073 | 0.107309 | - | PASS |
| C-837 | Deck 6 mm under the fuel_tank (33 kg, 4 g): sigma / 115 MPa | MODEL | 0.2723 | 0.272286 | - | PASS |
| C-838 | Deck 6 mm under the net_cover_feet (10 kg, 4 g): sigma / 115 MPa | MODEL | 0.0084 | 0.00836317 | - | PASS |
| C-839 | The deck no longer carries the winch (V5 FINAL MODEL: winch on its cradle) | EXACT | True | True |  | PASS |
| C-840 | Cradle depth limit: winch top >= 10 mm under the genset skid (rail top + 20 mm flats - 10 - 115 winch - 5 plate) | EXACT | 80 | 80 | mm | PASS |
| C-841 | Winch cradle design pull 1.5 x 2 t x g | EXACT | 29.43 | 29.43 | kN | PASS |
| C-843 | Cradle span = distance between the rail inner webs | EXACT | 0.88 | 0.88 | m | PASS |
| C-844 | Cradle channel 80x40x8 area | EXACT | 1152 | 1152 | mm2 | PASS |
| C-845 | Cradle channel elastic modulus W = 2 I / h | EXACT | 25190.4 | 25190.4 | mm3 | PASS |
| C-846 | Cradle channel chi_LT (EN 1993-1-1 6.3.2.2, curve d, C1 = 1, free channel) | MODEL | 0.7548 | 0.754791 | - | PASS |
| C-847 | Cradle mass = 2 channels + top plate + 4 end plates + 8 fasteners | EXACT | 26.304 | 26.3037 | kg | PASS |
| C-848 | Cradle front channel section utilisation, pull at +0 deg (bending incl. chi_LT, horizontal, axial) | MODEL | 0.6295 | 0.629504 | - | PASS |
| C-849 | Cradle front channel end bolts (M12 10.9, shear + tension + rail-web bearing), pull at +0 deg | MODEL | 0.2594 | 0.259403 | - | PASS |
| C-850 | Cradle rear channel section utilisation, pull at +0 deg (bending incl. chi_LT, horizontal, axial) | MODEL | 0.7868 | 0.786829 | - | PASS |
| C-851 | Cradle rear channel end bolts (M12 10.9, shear + tension + rail-web bearing), pull at +0 deg | MODEL | 0.2571 | 0.257089 | - | PASS |
| C-852 | Cradle top-plate shear, pull at +0 deg | MODEL | 0.19 | 0.190045 | - | PASS |
| C-853 | Cradle front channel section utilisation, pull at +30 deg (bending incl. chi_LT, horizontal, axial) | MODEL | 0.6111 | 0.61115 | - | PASS |
| C-854 | Cradle front channel end bolts (M12 10.9, shear + tension + rail-web bearing), pull at +30 deg | MODEL | 0.2757 | 0.275742 | - | PASS |
| C-855 | Cradle rear channel section utilisation, pull at +30 deg (bending incl. chi_LT, horizontal, axial) | MODEL | 0.7587 | 0.758733 | - | PASS |
| C-856 | Cradle rear channel end bolts (M12 10.9, shear + tension + rail-web bearing), pull at +30 deg | MODEL | 0.2733 | 0.273313 | - | PASS |
| C-857 | Cradle top-plate shear, pull at +30 deg | MODEL | 0.1646 | 0.164584 | - | PASS |
| C-858 | Cradle front channel section utilisation, pull at -30 deg (bending incl. chi_LT, horizontal, axial) | MODEL | 0.6111 | 0.61115 | - | PASS |
| C-859 | Cradle front channel end bolts (M12 10.9, shear + tension + rail-web bearing), pull at -30 deg | MODEL | 0.2757 | 0.275742 | - | PASS |
| C-860 | Cradle rear channel section utilisation, pull at -30 deg (bending incl. chi_LT, horizontal, axial) | MODEL | 0.7587 | 0.758733 | - | PASS |
| C-861 | Cradle rear channel end bolts (M12 10.9, shear + tension + rail-web bearing), pull at -30 deg | MODEL | 0.2733 | 0.273313 | - | PASS |
| C-862 | Cradle top-plate shear, pull at -30 deg | MODEL | 0.1646 | 0.164584 | - | PASS |
| C-863 | Local ground clearance under the front module = min(deck underside, cradle bottom) | EXACT | 0.5 | 0.5 | m | PASS |
| C-864 | Cradle height (channel + top plate) within the 190 mm rail depth | EXACT | True | True |  | PASS |
| C-866 | baseline: rail utilisation under the winch-cradle reaction, pull at +0 deg (incl. lateral overturning and rail torsion) | MODEL | 0.1498 | 0.149766 | - | PASS |
| C-867 | baseline: rail utilisation under the winch-cradle reaction, pull at +25 deg (incl. lateral overturning and rail torsion) | MODEL | 0.4663 | 0.466266 | - | PASS |
| C-868 | baseline: rail utilisation under the winch-cradle reaction, pull at -25 deg (incl. lateral overturning and rail torsion) | MODEL | 0.4679 | 0.467913 | - | PASS |
| C-869 | variant_265kg: rail utilisation under the winch-cradle reaction, pull at +0 deg (incl. lateral overturning and rail torsion) | MODEL | 0.149 | 0.149014 | - | PASS |
| C-870 | variant_265kg: rail utilisation under the winch-cradle reaction, pull at +25 deg (incl. lateral overturning and rail torsion) | MODEL | 0.4655 | 0.465513 | - | PASS |
| C-871 | variant_265kg: rail utilisation under the winch-cradle reaction, pull at -25 deg (incl. lateral overturning and rail torsion) | MODEL | 0.4672 | 0.46716 | - | PASS |
| C-872 | Cradle section = lightest catalogue channel (h + plate <= 190 mm) keeping the cradle and the rails <= 0.8 (independent search) | EXACT | True | True |  | PASS |
| C-873 | baseline: rail utilisation under the fairlead pull at +0 deg (+ 1 g, half per rail) | MODEL | 0.1489 | 0.148943 | - | PASS |
| C-874 | baseline: rail-to-hull bolts under the fairlead pull at +0 deg, prying ignored | MODEL | 0.0652 | 0.0651894 | - | PASS |
| C-875 | baseline: rail utilisation under the fairlead pull at +25 deg (+ 1 g, half per rail) | MODEL | 0.505 | 0.504989 | - | PASS |
| C-876 | baseline: rail-to-hull bolts under the fairlead pull at +25 deg, prying ignored | MODEL | 0.2109 | 0.210869 | - | PASS |
| C-877 | baseline: rail utilisation under the fairlead pull at -25 deg (+ 1 g, half per rail) | MODEL | 0.505 | 0.504989 | - | PASS |
| C-878 | baseline: rail-to-hull bolts under the fairlead pull at -25 deg, prying ignored | MODEL | 0.2109 | 0.210869 | - | PASS |
| C-879 | variant_265kg: rail utilisation under the fairlead pull at +0 deg (+ 1 g, half per rail) | MODEL | 0.1482 | 0.14819 | - | PASS |
| C-880 | variant_265kg: rail-to-hull bolts under the fairlead pull at +0 deg, prying ignored | MODEL | 0.0649 | 0.0649175 | - | PASS |
| C-881 | variant_265kg: rail utilisation under the fairlead pull at +25 deg (+ 1 g, half per rail) | MODEL | 0.5042 | 0.504236 | - | PASS |
| C-882 | variant_265kg: rail-to-hull bolts under the fairlead pull at +25 deg, prying ignored | MODEL | 0.2106 | 0.210597 | - | PASS |
| C-883 | variant_265kg: rail utilisation under the fairlead pull at -25 deg (+ 1 g, half per rail) | MODEL | 0.5042 | 0.504236 | - | PASS |
| C-884 | variant_265kg: rail-to-hull bolts under the fairlead pull at -25 deg, prying ignored | MODEL | 0.2106 | 0.210597 | - | PASS |
| C-886 | Weld front_post_base: throat 3 mm, directional-method utilisation | MODEL | 0.7123 | 0.712279 | - | PASS |
| C-887 | Weld front_post_base: smallest catalogue throat (>= 3 mm) with utilisation <= 0.8 | EXACT | 3 | 3 | mm | PASS |
| C-888 | Weld guard_rail_to_post: throat 3 mm, directional-method utilisation | MODEL | 0.3321 | 0.332075 | - | PASS |
| C-889 | Weld guard_rail_to_post: smallest catalogue throat (>= 3 mm) with utilisation <= 0.8 | EXACT | 3 | 3 | mm | PASS |
| C-890 | Weld aft_post_base: throat 3 mm, directional-method utilisation | MODEL | 0.0459 | 0.0458491 | - | PASS |
| C-891 | Weld aft_post_base: smallest catalogue throat (>= 3 mm) with utilisation <= 0.8 | EXACT | 3 | 3 | mm | PASS |
| C-892 | Front post base: M = fairlead post-base moment, V = half of both guard-rail reactions | EXACT | True | True |  | PASS |
| C-893 | Guard rail end: fixed-end moment P L / 8 and shear P / 2 | EXACT | 1876.2 | 1876.16 | N.m | PASS |

Axioms of this function (ASSUMED inputs): C-806 S355 allowable fy/1.5 ; 6082-T6 HAZ ; utilisation limit = 236.67 MPa (115 MPa Al HAZ; util <= 0.8), C-835 front-module deck plate (V5 FOLLOW-UP owner) = 6 mm 6082-T6, C-842 winch cradle geometry: feet s_x / y_f, rope height above the cradle top, bolt rows above the deck = 0.13 m (y_f 0.2 m, h 0.115 m, bolts at +0.05 / +0.14 m), C-865 winch rope procedure limit (FM-ICD-032): rail cases under the line pull at 0 / +-this angle = 25 deg, C-885 weld f_u / beta_w / gamma_M2 (S355, EN 1993-1-8 Table 4.1) = 470 MPa (beta_w 0.9, gamma_M2 1.25).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-54 | Front module | Front module: no part of the winch cradle below the deck underside; local ground clearance >= 0.500 m | OK | cradle 80 + 5 mm on the deck top (bottom at 0.506 m), clearance 0.500 m; winch/rope/fairlead raised 85 mm; raised winch overlaps the genset skid by 0 mm in the CAD envelopes (CAD OPEN) |
| D-55 | Front module | Winch cradle (channels, top plate, end bolts) under 1.5 x 2 t at the fairlead height, 0 and +-30 deg: utilisation <= 0.8 | OK | channels 80x40x8 S355 on the deck top, 8 x M12; max 0.787; 26.3 kg; welds and channel torsion not checked |
| D-56 | Front module | Module rails and rail-to-hull bolts under the winch-cradle reaction (0 and +-25 deg winch procedure limit, baseline and 265 kg variant): utilisation <= 0.8 | OK | max 0.468 (rail or bolt group); prying ignored |
| D-57 | Front module | Module rails and rail-to-hull bolts under the fairlead pull at 0 and +-25 deg (winch procedure limit, baseline and 265 kg variant): utilisation <= 0.8 | OK | max 0.505; prying ignored |
| D-58 | Front module | Guard welds (front post base, guard rail to post, aft post base) utilisation <= 0.8 (EN 1993-1-8 directional method) | OK | throats 3 / 3 / 3 mm, utilisation 0.71 / 0.33 / 0.05 |
| D-59 | Front module | Front module: rails, bolts, adapter flats, deck (inertial), guard members and welds utilisation <= 0.8 (baseline and 265 kg variant; 4 g / 1+2 g / 1+1 g / winch at the fairlead) | OK | max 0.793; rails 0.744, bolts 0.363, flats 0.673, deck 0.272 (fuel_tank), guard 0.793, welds 0.712 |
| D-82 | Front module | Winch rope procedure limit (25 deg) within the rail capacity angle | OK | capacity angle 52.8 deg |
| D-83 | Front module | Low-profile winch clears the genset skid | OK |  |

## 30 Blast SDOF

Kinney-Graham incident pressure with the 1.30 factor, reflection and the load pulse, equivalent SDOF with the UFC 3-340-02 transformation factors, integrated independently in `proofs.py`; survivable-charge search per element and per face; the protection statement per face.

Claims of function "Blast SDOF" in `proofs_report.json`: 490 (485 PASS, 0 FAIL, 5 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-953 | Kinney-Graham ps/p0 at Z = 1 | MODEL | 9.956 | 9.95598 | - | PASS |
| C-954 | Kinney-Graham td/W\^(1/3) at Z = 1 | MODEL | 0.52016 | 0.520159 | ms | PASS |
| C-955 | Mills (1987) comparison ps at Z = 1 (inter-model, not validation) | MODEL | 1766 | 1766 | kPa | PASS |
| C-956 | Dlubal formula 000875 at Z = 1 (p0 101.3 kPa) | MODEL | 1008.54 | 1008.54 | kPa | PASS |
| C-957 | Kinney-Graham ps/p0 at Z = 2 | MODEL | 2.0521 | 2.05208 | - | PASS |
| C-958 | Kinney-Graham td/W\^(1/3) at Z = 2 | MODEL | 1.16995 | 1.16995 | ms | PASS |
| C-959 | Mills (1987) comparison ps at Z = 2 (inter-model, not validation) | MODEL | 247 | 247 | kPa | PASS |
| C-960 | Dlubal formula 000875 at Z = 2 (p0 101.3 kPa) | MODEL | 207.876 | 207.876 | kPa | PASS |
| C-961 | Kinney-Graham ps/p0 at Z = 5 | MODEL | 0.2886 | 0.288558 | - | PASS |
| C-962 | Kinney-Graham td/W\^(1/3) at Z = 5 | MODEL | 2.47221 | 2.47221 | ms | PASS |
| C-963 | Mills (1987) comparison ps at Z = 5 (inter-model, not validation) | MODEL | 31.216 | 31.216 | kPa | PASS |
| C-964 | Dlubal formula 000875 at Z = 5 (p0 101.3 kPa) | MODEL | 29.231 | 29.2309 | kPa | PASS |
| C-965 | Kinney-Graham ps/p0 at Z = 10 | MODEL | 0.0985 | 0.0985479 | - | PASS |
| C-966 | Kinney-Graham td/W\^(1/3) at Z = 10 | MODEL | 3.46785 | 3.46785 | ms | PASS |
| C-967 | Mills (1987) comparison ps at Z = 10 (inter-model, not validation) | MODEL | 11.432 | 11.432 | kPa | PASS |
| C-968 | Dlubal formula 000875 at Z = 10 (p0 101.3 kPa) | MODEL | 9.983 | 9.9829 | kPa | PASS |
| C-970 | 16 measured / KG pairs | EXACT | 16 | 16 | - | PASS |
| C-971 | Measured / KG, 0.1 kg at 2 m | EXACT | 1.1729 | 1.17287 | - | PASS |
| C-972 | Measured / KG, 0.1 kg at 3 m | EXACT | 1.2717 | 1.27174 | - | PASS |
| C-973 | Measured / KG, 0.1 kg at 4 m | EXACT | 1.1917 | 1.19167 | - | PASS |
| C-974 | Measured / KG, 0.1 kg at 5 m | EXACT | 1.1798 | 1.17978 | - | PASS |
| C-975 | Measured / KG, 0.2 kg at 2 m | EXACT | 1.11 | 1.11 | - | PASS |
| C-976 | Measured / KG, 0.2 kg at 3 m | EXACT | 1.1476 | 1.1476 | - | PASS |
| C-977 | Measured / KG, 0.2 kg at 4 m | EXACT | 1.1964 | 1.19643 | - | PASS |
| C-978 | Measured / KG, 0.2 kg at 5 m | EXACT | 1.124 | 1.12397 | - | PASS |
| C-979 | Measured / KG, 0.3 kg at 2 m | EXACT | 1.0125 | 1.01245 | - | PASS |
| C-980 | Measured / KG, 0.3 kg at 3 m | EXACT | 1.1954 | 1.1954 | - | PASS |
| C-981 | Measured / KG, 0.3 kg at 4 m | EXACT | 1.2392 | 1.23923 | - | PASS |
| C-982 | Measured / KG, 0.3 kg at 5 m | EXACT | 1.2177 | 1.21769 | - | PASS |
| C-983 | Measured / KG, 0.4 kg at 2 m | EXACT | 0.9396 | 0.939638 | - | PASS |
| C-984 | Measured / KG, 0.4 kg at 3 m | EXACT | 1.1 | 1.1 | - | PASS |
| C-985 | Measured / KG, 0.4 kg at 4 m | EXACT | 1.1382 | 1.13821 | - | PASS |
| C-986 | Measured / KG, 0.4 kg at 5 m | EXACT | 1.2 | 1.2 | - | PASS |
| C-987 | Ratio min | EXACT | 0.9396 | 0.939638 | - | PASS |
| C-988 | Ratio max | EXACT | 1.2717 | 1.27174 | - | PASS |
| C-989 | Ratio mean | EXACT | 1.1523 | 1.15229 | - | PASS |
| C-990 | Blast-load model-uncertainty factor = max ratio rounded UP to 0.05 | EXACT | 1.3 | 1.3 | - | PASS |
| C-991 | Single TNT-equivalence factor reproducing all 16 published KG predictions: min | MODEL | 0.9519 | 0.951936 | - | PASS |
| C-992 | Single TNT-equivalence factor reproducing all 16 published KG predictions: max | MODEL | 0.9613 | 0.961276 | - | PASS |
| C-993 | KG implementation vs Dlubal form, same p0, Z 0.1..30: max relative difference | EXACT | True | True |  | PASS |
| C-994 | Case a10: Z = R / W\^(1/3) | EXACT | 5.3311 | 5.33112 | m/kg\^(1/3) | PASS |
| C-995 | Case a10: KG incident overpressure | MODEL | 26.058 | 26.0583 | kPa | PASS |
| C-996 | Case a10: incident overpressure x 1.30 uncertainty factor | MODEL | 33.876 | 33.8758 | kPa | PASS |
| C-997 | Case a10: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 77.017 | 77.0167 | kPa | PASS |
| C-998 | Case a10: positive-phase duration | MODEL | 4.83192 | 4.83192 | ms | PASS |
| C-999 | Case a10: triangular-pulse impulse pr td / 2 | EXACT | 186.069 | 186.069 | Pa.s | PASS |
| C-1000 | Case a20: Z = R / W\^(1/3) | EXACT | 10.6622 | 10.6622 | m/kg\^(1/3) | PASS |
| C-1001 | Case a20: KG incident overpressure | MODEL | 9.186 | 9.18581 | kPa | PASS |
| C-1002 | Case a20: incident overpressure x 1.30 uncertainty factor | MODEL | 11.942 | 11.9416 | kPa | PASS |
| C-1003 | Case a20: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 25.069 | 25.0694 | kPa | PASS |
| C-1004 | Case a20: positive-phase duration | MODEL | 6.63498 | 6.63498 | ms | PASS |
| C-1005 | Case a20: triangular-pulse impulse pr td / 2 | EXACT | 83.168 | 83.1676 | Pa.s | PASS |
| C-1006 | Case a60: Z = R / W\^(1/3) | EXACT | 31.9867 | 31.9867 | m/kg\^(1/3) | PASS |
| C-1007 | Case a60: KG incident overpressure | MODEL | 2.67 | 2.6703 | kPa | PASS |
| C-1008 | Case a60: incident overpressure x 1.30 uncertainty factor | MODEL | 3.471 | 3.4714 | kPa | PASS |
| C-1009 | Case a60: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 7.044 | 7.04424 | kPa | PASS |
| C-1010 | Case a60: positive-phase duration | MODEL | 7.72543 | 7.72543 | ms | PASS |
| C-1011 | Case a60: triangular-pulse impulse pr td / 2 | EXACT | 27.21 | 27.2099 | Pa.s | PASS |
| C-1012 | Case b burst distance = the cage standoff of its face | EXACT | 0.5 | 0.5 | m | PASS |
| C-1013 | Case b: Z = R / W\^(1/3) | EXACT | 0.4368 | 0.43679 | m/kg\^(1/3) | PASS |
| C-1014 | Case b: KG incident overpressure | MODEL | 5076 | 5076 | kPa | PASS |
| C-1015 | Case b: incident overpressure x 1.30 uncertainty factor | MODEL | 6598.8 | 6598.8 | kPa | PASS |
| C-1016 | Case b: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 48947.8 | 48947.8 | kPa | PASS |
| C-1017 | Case b: positive-phase duration | MODEL | 0.11547 | 0.115471 | ms | PASS |
| C-1018 | Case b: triangular-pulse impulse pr td / 2 | EXACT | 2826.02 | 2826.02 | Pa.s | PASS |
| C-1019 | Case c burst distance = the cage standoff of its face | EXACT | 0.6 | 0.6 | m | PASS |
| C-1020 | Case c: Z = R / W\^(1/3) | EXACT | 0.756 | 0.755953 | m/kg\^(1/3) | PASS |
| C-1021 | Case c: KG incident overpressure | MODEL | 1814.37 | 1814.37 | kPa | PASS |
| C-1022 | Case c: incident overpressure x 1.30 uncertainty factor | MODEL | 2358.68 | 2358.68 | kPa | PASS |
| C-1023 | Case c: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 15597.7 | 15597.7 | kPa | PASS |
| C-1024 | Case c: positive-phase duration | MODEL | 0.20043 | 0.200429 | ms | PASS |
| C-1025 | Case c: triangular-pulse impulse pr td / 2 | EXACT | 1563.11 | 1563.11 | Pa.s | PASS |
| C-1026 | Case c_end burst distance = the cage standoff of its face | EXACT | 0.4 | 0.4 | m | PASS |
| C-1027 | Case c_end: Z = R / W\^(1/3) | EXACT | 0.504 | 0.503968 | m/kg\^(1/3) | PASS |
| C-1028 | Case c_end: KG incident overpressure | MODEL | 3947.1 | 3947.1 | kPa | PASS |
| C-1029 | Case c_end: incident overpressure x 1.30 uncertainty factor | MODEL | 5131.23 | 5131.23 | kPa | PASS |
| C-1030 | Case c_end: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 37311 | 37311 | kPa | PASS |
| C-1031 | Case c_end: positive-phase duration | MODEL | 0.06618 | 0.0661824 | ms | PASS |
| C-1032 | Case c_end: triangular-pulse impulse pr td / 2 | EXACT | 1234.67 | 1234.67 | Pa.s | PASS |
| C-1033 | Case e15_side: Z = R / W\^(1/3) | EXACT | 0.5241 | 0.524148 | m/kg\^(1/3) | PASS |
| C-1034 | Case e15_side: KG incident overpressure | MODEL | 3675.94 | 3675.94 | kPa | PASS |
| C-1035 | Case e15_side: incident overpressure x 1.30 uncertainty factor | MODEL | 4778.72 | 4778.72 | kPa | PASS |
| C-1036 | Case e15_side: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 34524.1 | 34524.1 | kPa | PASS |
| C-1037 | Case e15_side: positive-phase duration | MODEL | 0.09613 | 0.0961311 | ms | PASS |
| C-1038 | Case e15_side: triangular-pulse impulse pr td / 2 | EXACT | 1659.42 | 1659.42 | Pa.s | PASS |
| C-1039 | Case f3_side: Z = R / W\^(1/3) | EXACT | 0.416 | 0.416017 | m/kg\^(1/3) | PASS |
| C-1040 | Case f3_side: KG incident overpressure | MODEL | 5514.37 | 5514.37 | kPa | PASS |
| C-1041 | Case f3_side: incident overpressure x 1.30 uncertainty factor | MODEL | 7168.68 | 7168.68 | kPa | PASS |
| C-1042 | Case f3_side: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 53476.9 | 53476.9 | kPa | PASS |
| C-1043 | Case f3_side: positive-phase duration | MODEL | 0.16314 | 0.163137 | ms | PASS |
| C-1044 | Case f3_side: triangular-pulse impulse pr td / 2 | EXACT | 4362.03 | 4362.03 | Pa.s | PASS |
| C-1045 | Case f3_roof: Z = R / W\^(1/3) | EXACT | 0.3467 | 0.346681 | m/kg\^(1/3) | PASS |
| C-1046 | Case f3_roof: KG incident overpressure | MODEL | 7420.24 | 7420.24 | kPa | PASS |
| C-1047 | Case f3_roof: incident overpressure x 1.30 uncertainty factor | MODEL | 9646.32 | 9646.32 | kPa | PASS |
| C-1048 | Case f3_roof: reflected pressure 2 ps (7 p0 + 4 ps)/(7 p0 + ps) from the factored ps | MODEL | 73206.4 | 73206.4 | kPa | PASS |
| C-1049 | Case f3_roof: positive-phase duration | MODEL | 0.27133 | 0.271334 | ms | PASS |
| C-1050 | Case f3_roof: triangular-pulse impulse pr td / 2 | EXACT | 9931.7 | 9931.7 | Pa.s | PASS |
| C-1051 | Integrator: elastic step load gives DLF 2 (td = 1000 T) | MODEL | 1.9995 | 2 | - | PASS |
| C-1052 | Integrator: short impulse x = I / (m omega) (td = T/1000) | MODEL | 0.0025 | 0.0025 | m | PASS |
| C-1053 | Integrator: elastic-plastic impulse x = I\^2/(2 m R_u) + x_el/2 | MODEL | 0.00531249 | 0.0053125 | m | PASS |
| C-1054 | side wall 6 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 1087.9 | 1087.9 | kPa | PASS |
| C-1055 | side wall 6 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.042151 | 0.0421513 | m | PASS |
| C-1056 | side wall 6 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1057 | side wall 6 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.628407 | 0.628431 | - | PASS |
| C-1058 | side wall 6 mm, case a10: peak displacement (independent RK4) | MODEL | 4.092 | 4.09184 | mm | PASS |
| C-1059 | side wall 6 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1060 | side wall 6 mm, case a20: peak displacement (independent RK4) | MODEL | 1.478 | 1.47754 | mm | PASS |
| C-1061 | side wall 6 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1062 | side wall 6 mm, case a60: peak displacement (independent RK4) | MODEL | 0.432 | 0.431724 | mm | PASS |
| C-1063 | side wall 6 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1064 | side wall 6 mm, case b: peak displacement (independent RK4) | MODEL | 139.144 | 139.142 | mm | PASS |
| C-1065 | side wall 6 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1066 | side wall 6 mm, case c: peak displacement (independent RK4) | MODEL | 55.948 | 55.9468 | mm | PASS |
| C-1067 | side wall 6 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1068 | side wall 6 mm, case c_end: peak displacement (independent RK4) | MODEL | 42.213 | 42.2117 | mm | PASS |
| C-1069 | side wall 6 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1070 | side wall 6 mm, case e15_side: peak displacement (independent RK4) | MODEL | 60.654 | 60.6522 | mm | PASS |
| C-1071 | side wall 6 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1072 | side wall 6 mm, case f3_side: peak displacement (independent RK4) | MODEL | 304.609 | 304.63 | mm | PASS |
| C-1073 | side wall 6 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1074 | side wall 6 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 1490.52 | 1490.52 | mm | PASS |
| C-1075 | side wall 6 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1076 | side wall 6 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 689.489 | 689.489 | kPa | PASS |
| C-1077 | side wall 6 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.076072 | 0.0760718 | m | PASS |
| C-1078 | side wall 6 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1079 | side wall 6 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.617164 | 0.617184 | - | PASS |
| C-1080 | side wall 6 mm, case a10: peak displacement (independent RK4) | MODEL | 8.964 | 8.96419 | mm | PASS |
| C-1081 | side wall 6 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1082 | side wall 6 mm, case a20: peak displacement (independent RK4) | MODEL | 3.475 | 3.4747 | mm | PASS |
| C-1083 | side wall 6 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1084 | side wall 6 mm, case a60: peak displacement (independent RK4) | MODEL | 1.043 | 1.04329 | mm | PASS |
| C-1085 | side wall 6 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1086 | side wall 6 mm, case b: peak displacement (independent RK4) | MODEL | 221.356 | 221.358 | mm | PASS |
| C-1087 | side wall 6 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1088 | side wall 6 mm, case c: peak displacement (independent RK4) | MODEL | 92.43 | 92.4294 | mm | PASS |
| C-1089 | side wall 6 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1090 | side wall 6 mm, case c_end: peak displacement (independent RK4) | MODEL | 71.23 | 71.2277 | mm | PASS |
| C-1091 | side wall 6 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1092 | side wall 6 mm, case e15_side: peak displacement (independent RK4) | MODEL | 99.674 | 99.6733 | mm | PASS |
| C-1093 | side wall 6 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1094 | side wall 6 mm, case f3_side: peak displacement (independent RK4) | MODEL | 478.022 | 478.053 | mm | PASS |
| C-1095 | side wall 6 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1096 | side wall 6 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 2327.36 | 2327.36 | mm | PASS |
| C-1097 | side wall 6 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1098 | front end wall 6 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 1623.85 | 1623.85 | kPa | PASS |
| C-1099 | front end wall 6 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.05974 | 0.0597398 | m | PASS |
| C-1100 | front end wall 6 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1101 | front end wall 6 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.564845 | 0.564859 | - | PASS |
| C-1102 | front end wall 6 mm, case a10: peak displacement (independent RK4) | MODEL | 3.923 | 3.92344 | mm | PASS |
| C-1103 | front end wall 6 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1104 | front end wall 6 mm, case a20: peak displacement (independent RK4) | MODEL | 1.413 | 1.41287 | mm | PASS |
| C-1105 | front end wall 6 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1106 | front end wall 6 mm, case a60: peak displacement (independent RK4) | MODEL | 0.412 | 0.412431 | mm | PASS |
| C-1107 | front end wall 6 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1108 | front end wall 6 mm, case b: peak displacement (independent RK4) | MODEL | 102.819 | 102.82 | mm | PASS |
| C-1109 | front end wall 6 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1110 | front end wall 6 mm, case c: peak displacement (independent RK4) | MODEL | 52.028 | 52.0277 | mm | PASS |
| C-1111 | front end wall 6 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1112 | front end wall 6 mm, case c_end: peak displacement (independent RK4) | MODEL | 41.129 | 41.1274 | mm | PASS |
| C-1113 | front end wall 6 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1114 | front end wall 6 mm, case e15_side: peak displacement (independent RK4) | MODEL | 55.272 | 55.2714 | mm | PASS |
| C-1115 | front end wall 6 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1116 | front end wall 6 mm, case f3_side: peak displacement (independent RK4) | MODEL | 202.454 | 202.464 | mm | PASS |
| C-1117 | front end wall 6 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1118 | front end wall 6 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 919.278 | 919.27 | mm | PASS |
| C-1119 | front end wall 6 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1120 | rear end wall 6 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 4182.42 | 4182.42 | kPa | PASS |
| C-1121 | rear end wall 6 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.013711 | 0.0137106 | m | PASS |
| C-1122 | rear end wall 6 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1123 | rear end wall 6 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.60976 | 0.609779 | - | PASS |
| C-1124 | rear end wall 6 mm, case a10: peak displacement (independent RK4) | MODEL | 0.453 | 0.45317 | mm | PASS |
| C-1125 | rear end wall 6 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1126 | rear end wall 6 mm, case a20: peak displacement (independent RK4) | MODEL | 0.152 | 0.151938 | mm | PASS |
| C-1127 | rear end wall 6 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1128 | rear end wall 6 mm, case a60: peak displacement (independent RK4) | MODEL | 0.043 | 0.0431704 | mm | PASS |
| C-1129 | rear end wall 6 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1130 | rear end wall 6 mm, case b: peak displacement (independent RK4) | MODEL | 36.56 | 36.5599 | mm | PASS |
| C-1131 | rear end wall 6 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1132 | rear end wall 6 mm, case c: peak displacement (independent RK4) | MODEL | 15.577 | 15.5772 | mm | PASS |
| C-1133 | rear end wall 6 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1134 | rear end wall 6 mm, case c_end: peak displacement (independent RK4) | MODEL | 12.265 | 12.2643 | mm | PASS |
| C-1135 | rear end wall 6 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1136 | rear end wall 6 mm, case e15_side: peak displacement (independent RK4) | MODEL | 16.893 | 16.8923 | mm | PASS |
| C-1137 | rear end wall 6 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1138 | rear end wall 6 mm, case f3_side: peak displacement (independent RK4) | MODEL | 77.62 | 77.6203 | mm | PASS |
| C-1139 | rear end wall 6 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1140 | rear end wall 6 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 359.045 | 359.208 | mm | PASS |
| C-1141 | rear end wall 6 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1142 | rear end wall 6 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 37396.4 | 37396.4 | kPa | PASS |
| C-1143 | rear end wall 6 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.000955 | 0.000954835 | m | PASS |
| C-1144 | rear end wall 6 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1145 | rear end wall 6 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.649545 | 0.649582 | - | PASS |
| C-1146 | rear end wall 6 mm, case a10: peak displacement (independent RK4) | MODEL | 0.004 | 0.00389572 | mm | PASS |
| C-1147 | rear end wall 6 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1148 | rear end wall 6 mm, case a20: peak displacement (independent RK4) | MODEL | 0.001 | 0.00127135 | mm | PASS |
| C-1149 | rear end wall 6 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1150 | rear end wall 6 mm, case a60: peak displacement (independent RK4) | MODEL | 0 | 0.000357578 | mm | PASS |
| C-1151 | rear end wall 6 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1152 | rear end wall 6 mm, case b: peak displacement (independent RK4) | MODEL | 2.228 | 2.22661 | mm | PASS |
| C-1153 | rear end wall 6 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1154 | rear end wall 6 mm, case c: peak displacement (independent RK4) | MODEL | 0.631 | 0.631562 | mm | PASS |
| C-1155 | rear end wall 6 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1156 | rear end wall 6 mm, case c_end: peak displacement (independent RK4) | MODEL | 0.937 | 0.936579 | mm | PASS |
| C-1157 | rear end wall 6 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1158 | rear end wall 6 mm, case e15_side: peak displacement (independent RK4) | MODEL | 1.108 | 1.10769 | mm | PASS |
| C-1159 | rear end wall 6 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1160 | rear end wall 6 mm, case f3_side: peak displacement (independent RK4) | MODEL | 3.869 | 3.86937 | mm | PASS |
| C-1161 | rear end wall 6 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1162 | rear end wall 6 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 18.358 | 18.3565 | mm | PASS |
| C-1163 | rear end wall 6 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1164 | roof 8 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 5856.13 | 5856.13 | kPa | PASS |
| C-1165 | roof 8 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.014499 | 0.0144991 | m | PASS |
| C-1166 | roof 8 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1167 | roof 8 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.60113 | 0.601147 | - | PASS |
| C-1168 | roof 8 mm, case a10: peak displacement (independent RK4) | MODEL | 0.343 | 0.342968 | mm | PASS |
| C-1169 | roof 8 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1170 | roof 8 mm, case a20: peak displacement (independent RK4) | MODEL | 0.115 | 0.114924 | mm | PASS |
| C-1171 | roof 8 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1172 | roof 8 mm, case a60: peak displacement (independent RK4) | MODEL | 0.033 | 0.0326464 | mm | PASS |
| C-1173 | roof 8 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1174 | roof 8 mm, case b: peak displacement (independent RK4) | MODEL | 23.584 | 23.5818 | mm | PASS |
| C-1175 | roof 8 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1176 | roof 8 mm, case c: peak displacement (independent RK4) | MODEL | 11.837 | 11.8373 | mm | PASS |
| C-1177 | roof 8 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1178 | roof 8 mm, case c_end: peak displacement (independent RK4) | MODEL | 9.439 | 9.43905 | mm | PASS |
| C-1179 | roof 8 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1180 | roof 8 mm, case e15_side: peak displacement (independent RK4) | MODEL | 12.67 | 12.6702 | mm | PASS |
| C-1181 | roof 8 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1182 | roof 8 mm, case f3_side: peak displacement (independent RK4) | MODEL | 46.239 | 46.241 | mm | PASS |
| C-1183 | roof 8 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1184 | roof 8 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 203.563 | 203.561 | mm | PASS |
| C-1185 | roof 8 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1186 | rear door 6 mm: yield-line q_u = 48 m_p / (b\^2 (sqrt(3 + (b/a)\^2) - b/a)\^2) | MODEL | 1155.91 | 1155.91 | kPa | PASS |
| C-1187 | rear door 6 mm: x_el = q_u / (E t\^3 / (alpha b\^4)) | MODEL | 0.10081 | 0.101066 | m | PASS |
| C-1188 | rear door 6 mm: K_LM elastic (8/15)\^2 vs (128/315)\^2 product shape | EXACT | 0.580499 | 0.580499 | - | PASS |
| C-1189 | rear door 6 mm: K_LM plastic (1/3 - x/3a) / (1/2 - x/3a) hipped roof | EXACT | 0.537759 | 0.537771 | - | PASS |
| C-1190 | rear door 6 mm, case a10: peak displacement (independent RK4) | MODEL | 7.608 | 7.60779 | mm | PASS |
| C-1191 | rear door 6 mm, case a10: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1192 | rear door 6 mm, case a20: peak displacement (independent RK4) | MODEL | 2.894 | 2.89363 | mm | PASS |
| C-1193 | rear door 6 mm, case a20: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1194 | rear door 6 mm, case a60: peak displacement (independent RK4) | MODEL | 0.862 | 0.862473 | mm | PASS |
| C-1195 | rear door 6 mm, case a60: within mu <= 10 and theta <= 6 deg | MODEL | True | True |  | PASS |
| C-1196 | rear door 6 mm, case b: peak displacement (independent RK4) | MODEL | 150.638 | 150.64 | mm | PASS |
| C-1197 | rear door 6 mm, case b: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1198 | rear door 6 mm, case c: peak displacement (independent RK4) | MODEL | 80.148 | 80.1486 | mm | PASS |
| C-1199 | rear door 6 mm, case c: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1200 | rear door 6 mm, case c_end: peak displacement (independent RK4) | MODEL | 63.329 | 63.3267 | mm | PASS |
| C-1201 | rear door 6 mm, case c_end: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1202 | rear door 6 mm, case e15_side: peak displacement (independent RK4) | MODEL | 85.112 | 85.1107 | mm | PASS |
| C-1203 | rear door 6 mm, case e15_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1204 | rear door 6 mm, case f3_side: peak displacement (independent RK4) | MODEL | 284.021 | 284.041 | mm | PASS |
| C-1205 | rear door 6 mm, case f3_side: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1206 | rear door 6 mm, case f3_roof: peak displacement (independent RK4) | MODEL | 1244.9 | 1244.89 | mm | PASS |
| C-1207 | rear door 6 mm, case f3_roof: within mu <= 10 and theta <= 6 deg | MODEL | False | False |  | PASS |
| C-1208 | side wall stiffener (130x6 + 70x8): K_LM elastic 0.762 / plastic 0.667 (fixed-fixed beam) | EXACT | 0.761905 | 0.761905 | - | PASS |
| C-1209 | side wall stiffener (130x6 + 70x8): plastic moment (exact PNA, all at 355 MPa) | EXACT | 46167.6 | 46167.6 | N.m | PASS |
| C-1210 | side wall stiffener (130x6 + 70x8): R_u = 16 M_p / L | EXACT | 295473 | 295473 | N | PASS |
| C-1211 | side wall stiffener (130x6 + 70x8), case a10: peak displacement (independent RK4) | MODEL | 2.679 | 2.67882 | mm | PASS |
| C-1212 | side wall stiffener (130x6 + 70x8), case a10: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1213 | side wall stiffener (130x6 + 70x8), case a20: peak displacement (independent RK4) | MODEL | 0.978 | 0.978175 | mm | PASS |
| C-1214 | side wall stiffener (130x6 + 70x8), case a20: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1215 | side wall stiffener (130x6 + 70x8), case a60: peak displacement (independent RK4) | MODEL | 0.287 | 0.287024 | mm | PASS |
| C-1216 | side wall stiffener (130x6 + 70x8), case a60: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1217 | side wall stiffener (130x6 + 70x8), case b: peak displacement (independent RK4) | MODEL | 251.685 | 251.686 | mm | PASS |
| C-1218 | side wall stiffener (130x6 + 70x8), case b: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1219 | side wall stiffener (130x6 + 70x8), case c: peak displacement (independent RK4) | MODEL | 79.364 | 79.3679 | mm | PASS |
| C-1220 | side wall stiffener (130x6 + 70x8), case c: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1221 | side wall stiffener (130x6 + 70x8), case c_end: peak displacement (independent RK4) | MODEL | 50.897 | 50.8948 | mm | PASS |
| C-1222 | side wall stiffener (130x6 + 70x8), case c_end: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1223 | side wall stiffener (130x6 + 70x8), case e15_side: peak displacement (independent RK4) | MODEL | 89.094 | 89.0935 | mm | PASS |
| C-1224 | side wall stiffener (130x6 + 70x8), case e15_side: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1225 | side wall stiffener (130x6 + 70x8), case f3_side: peak displacement (independent RK4) | MODEL | 598.039 | 597.834 | mm | PASS |
| C-1226 | side wall stiffener (130x6 + 70x8), case f3_side: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1227 | side wall stiffener (130x6 + 70x8), case f3_roof: peak displacement (independent RK4) | MODEL | 3392.37 | 3386.77 | mm | PASS |
| C-1228 | side wall stiffener (130x6 + 70x8), case f3_roof: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1229 | roof stiffener (60x4 + 40x4): K_LM elastic 0.762 / plastic 0.667 (fixed-fixed beam) | EXACT | 0.761905 | 0.761905 | - | PASS |
| C-1230 | roof stiffener (60x4 + 40x4): plastic moment (exact PNA, all at 355 MPa) | EXACT | 8418.82 | 8418.83 | N.m | PASS |
| C-1231 | roof stiffener (60x4 + 40x4): R_u = 16 M_p / L | EXACT | 149668 | 149668 | N | PASS |
| C-1232 | roof stiffener (60x4 + 40x4), case a10: peak displacement (independent RK4) | MODEL | 0.363 | 0.363018 | mm | PASS |
| C-1233 | roof stiffener (60x4 + 40x4), case a10: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1234 | roof stiffener (60x4 + 40x4), case a20: peak displacement (independent RK4) | MODEL | 0.123 | 0.122642 | mm | PASS |
| C-1235 | roof stiffener (60x4 + 40x4), case a20: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1236 | roof stiffener (60x4 + 40x4), case a60: peak displacement (independent RK4) | MODEL | 0.035 | 0.034945 | mm | PASS |
| C-1237 | roof stiffener (60x4 + 40x4), case a60: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1238 | roof stiffener (60x4 + 40x4), case b: peak displacement (independent RK4) | MODEL | 109.532 | 109.41 | mm | PASS |
| C-1239 | roof stiffener (60x4 + 40x4), case b: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1240 | roof stiffener (60x4 + 40x4), case c: peak displacement (independent RK4) | MODEL | 33.63 | 33.6302 | mm | PASS |
| C-1241 | roof stiffener (60x4 + 40x4), case c: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1242 | roof stiffener (60x4 + 40x4), case c_end: peak displacement (independent RK4) | MODEL | 20.633 | 20.6328 | mm | PASS |
| C-1243 | roof stiffener (60x4 + 40x4), case c_end: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1244 | roof stiffener (60x4 + 40x4), case e15_side: peak displacement (independent RK4) | MODEL | 36.657 | 36.6561 | mm | PASS |
| C-1245 | roof stiffener (60x4 + 40x4), case e15_side: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1246 | roof stiffener (60x4 + 40x4), case f3_side: peak displacement (independent RK4) | MODEL | 274.377 | 274.39 | mm | PASS |
| C-1247 | roof stiffener (60x4 + 40x4), case f3_side: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1248 | roof stiffener (60x4 + 40x4), case f3_roof: peak displacement (independent RK4) | MODEL | 1530.2 | 1526.94 | mm | PASS |
| C-1249 | roof stiffener (60x4 + 40x4), case f3_roof: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1250 | front end wall stiffener (60x4 + 30x4): K_LM elastic 0.762 / plastic 0.667 (fixed-fixed beam) | EXACT | 0.761905 | 0.761905 | - | PASS |
| C-1251 | front end wall stiffener (60x4 + 30x4): plastic moment (exact PNA, all at 355 MPa) | EXACT | 6299.48 | 6299.48 | N.m | PASS |
| C-1252 | front end wall stiffener (60x4 + 30x4): R_u = 16 M_p / L | EXACT | 111991 | 111991 | N | PASS |
| C-1253 | front end wall stiffener (60x4 + 30x4), case a10: peak displacement (independent RK4) | MODEL | 0.745 | 0.745056 | mm | PASS |
| C-1254 | front end wall stiffener (60x4 + 30x4), case a10: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1255 | front end wall stiffener (60x4 + 30x4), case a20: peak displacement (independent RK4) | MODEL | 0.254 | 0.254284 | mm | PASS |
| C-1256 | front end wall stiffener (60x4 + 30x4), case a20: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1257 | front end wall stiffener (60x4 + 30x4), case a60: peak displacement (independent RK4) | MODEL | 0.073 | 0.0727348 | mm | PASS |
| C-1258 | front end wall stiffener (60x4 + 30x4), case a60: within mu <= 3 and theta <= 3 deg | MODEL | True | True |  | PASS |
| C-1259 | front end wall stiffener (60x4 + 30x4), case b: peak displacement (independent RK4) | MODEL | 314.592 | 314.59 | mm | PASS |
| C-1260 | front end wall stiffener (60x4 + 30x4), case b: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1261 | front end wall stiffener (60x4 + 30x4), case c: peak displacement (independent RK4) | MODEL | 96.055 | 96.0566 | mm | PASS |
| C-1262 | front end wall stiffener (60x4 + 30x4), case c: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1263 | front end wall stiffener (60x4 + 30x4), case c_end: peak displacement (independent RK4) | MODEL | 56.806 | 56.8023 | mm | PASS |
| C-1264 | front end wall stiffener (60x4 + 30x4), case c_end: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1265 | front end wall stiffener (60x4 + 30x4), case e15_side: peak displacement (independent RK4) | MODEL | 103.598 | 103.528 | mm | PASS |
| C-1266 | front end wall stiffener (60x4 + 30x4), case e15_side: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1267 | front end wall stiffener (60x4 + 30x4), case f3_side: peak displacement (independent RK4) | MODEL | 791.786 | 790.404 | mm | PASS |
| C-1268 | front end wall stiffener (60x4 + 30x4), case f3_side: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1269 | front end wall stiffener (60x4 + 30x4), case f3_roof: peak displacement (independent RK4) | MODEL | 4371.16 | 4371.05 | mm | PASS |
| C-1270 | front end wall stiffener (60x4 + 30x4), case f3_roof: within mu <= 3 and theta <= 3 deg | MODEL | False | False |  | PASS |
| C-1271 | side wall 6 mm, case c: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 2.3322 | 2.33206 | - | PASS |
| C-1272 | side wall 6 mm, case c: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1273 | side wall 6 mm, case e15_side: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 3.9057 | 3.90581 | - | PASS |
| C-1274 | side wall 6 mm, case e15_side: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1275 | side wall 6 mm, case f3_side: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 8.4372 | 8.43726 | - | PASS |
| C-1276 | side wall 6 mm, case f3_side: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1277 | side wall 6 mm: design standoff of its face | EXACT | 0.6 | 0.6 | m | PASS |
| C-1278 | side wall 6 mm: largest surviving charge 0.1200 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.60 m) | MODEL | True | True |  | PASS |
| C-1279 | side wall 6 mm, case c: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 2.9148 | 2.91471 | - | PASS |
| C-1280 | side wall 6 mm, case c: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1281 | side wall 6 mm, case e15_side: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 4.7026 | 4.70252 | - | PASS |
| C-1282 | side wall 6 mm, case e15_side: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1283 | side wall 6 mm, case f3_side: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 9.2981 | 9.29826 | - | PASS |
| C-1284 | side wall 6 mm, case f3_side: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1285 | side wall 6 mm: design standoff of its face | EXACT | 0.6 | 0.6 | m | PASS |
| C-1286 | side wall 6 mm: largest surviving charge 0.0900 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.60 m) | MODEL | True | True |  | PASS |
| C-1287 | front end wall 6 mm, case c_end: worst limit ratio over burst distances 0.40..3 m (independent RK4) | MODEL | 2.1173 | 2.11729 | - | PASS |
| C-1288 | front end wall 6 mm, case c_end: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1289 | front end wall 6 mm: design standoff of its face | EXACT | 0.4 | 0.4 | m | PASS |
| C-1290 | front end wall 6 mm: largest surviving charge 0.0622 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1291 | rear end wall 6 mm, case c_end: worst limit ratio over burst distances 0.40..3 m (independent RK4) | MODEL | 1.1863 | 1.18611 | - | PASS |
| C-1292 | rear end wall 6 mm, case c_end: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1293 | rear end wall 6 mm: design standoff of its face | EXACT | 0.4 | 0.4 | m | PASS |
| C-1294 | rear end wall 6 mm: largest surviving charge 0.3135 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1295 | rear end wall 6 mm, case c_end: worst limit ratio over burst distances 0.40..3 m (independent RK4) | MODEL | 0.2236 | 0.223557 | - | PASS |
| C-1296 | rear end wall 6 mm, case c_end: within limits at every burst distance >= standoff | MODEL | True | True |  | PASS |
| C-1297 | rear end wall 6 mm: design standoff of its face | EXACT | 0.4 | 0.4 | m | PASS |
| C-1298 | rear end wall 6 mm: largest surviving charge 1.0855 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1299 | roof 8 mm, case b: worst limit ratio over burst distances 0.50..3 m (independent RK4) | MODEL | 1.4305 | 1.43043 | - | PASS |
| C-1300 | roof 8 mm, case b: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1301 | roof 8 mm, case f3_roof: worst limit ratio over burst distances 0.50..3 m (independent RK4) | MODEL | 8.7485 | 8.74859 | - | PASS |
| C-1302 | roof 8 mm, case f3_roof: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1303 | roof 8 mm: design standoff of its face | EXACT | 0.5 | 0.5 | m | PASS |
| C-1304 | roof 8 mm: largest surviving charge 1.1136 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.50 m) | MODEL | True | True |  | PASS |
| C-1305 | rear door 6 mm, case c_end: worst limit ratio over burst distances 0.40..3 m (independent RK4) | MODEL | 2.4946 | 2.49764 | - | PASS |
| C-1306 | rear door 6 mm, case c_end: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1307 | rear door 6 mm: design standoff of its face | EXACT | 0.4 | 0.4 | m | PASS |
| C-1308 | rear door 6 mm: largest surviving charge 0.0488 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1309 | side wall stiffener (130x6 + 70x8), case c: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 4.9407 | 4.94073 | - | PASS |
| C-1310 | side wall stiffener (130x6 + 70x8), case c: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1311 | side wall stiffener (130x6 + 70x8), case e15_side: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 10.3616 | 10.3617 | - | PASS |
| C-1312 | side wall stiffener (130x6 + 70x8), case e15_side: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1313 | side wall stiffener (130x6 + 70x8), case f3_side: worst limit ratio over burst distances 0.60..3 m (independent RK4) | MODEL | 31.9171 | 31.9048 | - | PASS |
| C-1314 | side wall stiffener (130x6 + 70x8), case f3_side: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1315 | side wall stiffener (130x6 + 70x8): design standoff of its face | EXACT | 0.6 | 0.6 | m | PASS |
| C-1316 | side wall stiffener (130x6 + 70x8): largest surviving charge 0.1079 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.60 m) | MODEL | True | True |  | PASS |
| C-1317 | roof stiffener (60x4 + 40x4), case b: worst limit ratio over burst distances 0.50..3 m (independent RK4) | MODEL | 25.416 | 25.3879 | - | PASS |
| C-1318 | roof stiffener (60x4 + 40x4), case b: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1319 | roof stiffener (60x4 + 40x4), case f3_roof: worst limit ratio over burst distances 0.50..3 m (independent RK4) | MODEL | 355.072 | 354.324 | - | PASS |
| C-1320 | roof stiffener (60x4 + 40x4), case f3_roof: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1321 | roof stiffener (60x4 + 40x4): design standoff of its face | EXACT | 0.5 | 0.5 | m | PASS |
| C-1322 | roof stiffener (60x4 + 40x4): largest surviving charge 0.0556 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.50 m) | MODEL | True | True |  | PASS |
| C-1323 | front end wall stiffener (60x4 + 30x4), case c_end: worst limit ratio over burst distances 0.40..3 m (independent RK4) | MODEL | 27.1379 | 27.138 | - | PASS |
| C-1324 | front end wall stiffener (60x4 + 30x4), case c_end: within limits at every burst distance >= standoff | MODEL | False | False |  | PASS |
| C-1325 | front end wall stiffener (60x4 + 30x4): design standoff of its face | EXACT | 0.4 | 0.4 | m | PASS |
| C-1326 | front end wall stiffener (60x4 + 30x4): largest surviving charge 0.0207 kg bracketed (RK4: survives 0.97 x, exceeds at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1327 | Protection limit, roof plate fields = min over the fields | EXACT | 1.1136 | 1.1136 | kg | PASS |
| C-1328 | Protection limit, roof plates survive the 1.5 kg threat (published flag) | EXACT | False | False |  | PASS |
| C-1329 | Protection limit, side plate fields = min over the fields | EXACT | 0.09 | 0.09 | kg | PASS |
| C-1330 | Protection limit, side plates survive the 0.5 kg threat (published flag) | EXACT | False | False |  | PASS |
| C-1331 | Protection limit, end plate fields = min over the fields | EXACT | 0.0488 | 0.0488 | kg | PASS |
| C-1332 | Protection limit, end plates survive the 0.5 kg threat (published flag) | EXACT | False | False |  | PASS |
| C-1333 | Published protection statement carries the roof, side and end plate limits | EXACT | True | True |  | PASS |
| C-1337 | Every element carries the heavy limits (plates theta 12 deg, no mu; stiffeners mu 12, theta 10 deg) | EXACT | True | True |  | PASS |
| C-1338 | Added case e15_side: 1.5 kg at the side cage standoff 0.60 m | EXACT | True | True |  | PASS |
| C-1339 | Added case f3_side: 3 kg at the side cage standoff 0.60 m | EXACT | True | True |  | PASS |
| C-1340 | Added case f3_roof: 3 kg at the roof cage standoff 0.50 m | EXACT | True | True |  | PASS |
| C-1341 | side wall 6 mm, case c: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 1.1661 | 1.16603 | - | PASS |
| C-1342 | side wall 6 mm, case c: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1343 | side wall 6 mm, case e15_side: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 1.9529 | 1.9529 | - | PASS |
| C-1344 | side wall 6 mm, case e15_side: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1345 | side wall 6 mm, case f3_side: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 4.2186 | 4.21863 | - | PASS |
| C-1346 | side wall 6 mm, case f3_side: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1347 | side wall 6 mm: no-breach table standoff = its face standoff | EXACT | 0.6 | 0.6 | m | PASS |
| C-1348 | side wall 6 mm: largest charge within the no-breach threshold 0.3509 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.60 m) | MODEL | True | True |  | PASS |
| C-1349 | side wall 6 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1350 | side wall 6 mm: moderate table = protection-limit value | EXACT | 0.12 | 0.12 | kg | PASS |
| C-1351 | side wall 6 mm, case c: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 1.4574 | 1.45735 | - | PASS |
| C-1352 | side wall 6 mm, case c: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1353 | side wall 6 mm, case e15_side: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 2.3513 | 2.35126 | - | PASS |
| C-1354 | side wall 6 mm, case e15_side: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1355 | side wall 6 mm, case f3_side: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 4.6491 | 4.64913 | - | PASS |
| C-1356 | side wall 6 mm, case f3_side: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1357 | side wall 6 mm: no-breach table standoff = its face standoff | EXACT | 0.6 | 0.6 | m | PASS |
| C-1358 | side wall 6 mm: largest charge within the no-breach threshold 0.2137 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.60 m) | MODEL | True | True |  | PASS |
| C-1359 | side wall 6 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1360 | side wall 6 mm: moderate table = protection-limit value | EXACT | 0.09 | 0.09 | kg | PASS |
| C-1361 | front end wall 6 mm, case c_end: worst no-breach limit ratio over 0.40..3 m (independent RK4) | MODEL | 1.0586 | 1.05865 | - | PASS |
| C-1362 | front end wall 6 mm, case c_end: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1363 | front end wall 6 mm: no-breach table standoff = its face standoff | EXACT | 0.4 | 0.4 | m | PASS |
| C-1364 | front end wall 6 mm: largest charge within the no-breach threshold 0.4185 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1365 | front end wall 6 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1366 | front end wall 6 mm: moderate table = protection-limit value | EXACT | 0.0622 | 0.0622 | kg | PASS |
| C-1367 | rear end wall 6 mm, case c_end: worst no-breach limit ratio over 0.40..3 m (independent RK4) | MODEL | 0.5931 | 0.593055 | - | PASS |
| C-1368 | rear end wall 6 mm, case c_end: within the no-breach threshold at every burst distance (published flag) | MODEL | True | True |  | PASS |
| C-1369 | rear end wall 6 mm: no-breach table standoff = its face standoff | EXACT | 0.4 | 0.4 | m | PASS |
| C-1370 | rear end wall 6 mm: largest charge within the no-breach threshold 0.8007 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1371 | rear end wall 6 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1372 | rear end wall 6 mm: moderate table = protection-limit value | EXACT | 0.3135 | 0.3135 | kg | PASS |
| C-1373 | rear end wall 6 mm, case c_end: worst no-breach limit ratio over 0.40..3 m (independent RK4) | MODEL | 0.1118 | 0.111778 | - | PASS |
| C-1374 | rear end wall 6 mm, case c_end: within the no-breach threshold at every burst distance (published flag) | MODEL | True | True |  | PASS |
| C-1375 | rear end wall 6 mm: no-breach table standoff = its face standoff | EXACT | 0.4 | 0.4 | m | PASS |
| C-1376 | rear end wall 6 mm: largest charge within the no-breach threshold 1.3607 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1377 | rear end wall 6 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1378 | rear end wall 6 mm: moderate table = protection-limit value | EXACT | 1.0855 | 1.0855 | kg | PASS |
| C-1379 | roof 8 mm, case b: worst no-breach limit ratio over 0.50..3 m (independent RK4) | MODEL | 0.7153 | 0.715214 | - | PASS |
| C-1380 | roof 8 mm, case b: within the no-breach threshold at every burst distance (published flag) | MODEL | True | True |  | PASS |
| C-1381 | roof 8 mm, case f3_roof: worst no-breach limit ratio over 0.50..3 m (independent RK4) | MODEL | 4.3743 | 4.3743 | - | PASS |
| C-1382 | roof 8 mm, case f3_roof: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1383 | roof 8 mm: no-breach table standoff = its face standoff | EXACT | 0.5 | 0.5 | m | PASS |
| C-1384 | roof 8 mm: largest charge within the no-breach threshold 1.7149 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.50 m) | MODEL | True | True |  | PASS |
| C-1385 | roof 8 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1386 | roof 8 mm: moderate table = protection-limit value | EXACT | 1.1136 | 1.1136 | kg | PASS |
| C-1387 | rear door 6 mm, case c_end: worst no-breach limit ratio over 0.40..3 m (independent RK4) | MODEL | 1.2473 | 1.24882 | - | PASS |
| C-1388 | rear door 6 mm, case c_end: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1389 | rear door 6 mm: no-breach table standoff = its face standoff | EXACT | 0.4 | 0.4 | m | PASS |
| C-1390 | rear door 6 mm: largest charge within the no-breach threshold 0.2508 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1391 | rear door 6 mm: no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1392 | rear door 6 mm: moderate table = protection-limit value | EXACT | 0.0488 | 0.0488 | kg | PASS |
| C-1393 | side wall stiffener (130x6 + 70x8), case c: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 1.2352 | 1.23518 | - | PASS |
| C-1394 | side wall stiffener (130x6 + 70x8), case c: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1395 | side wall stiffener (130x6 + 70x8), case e15_side: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 2.5904 | 2.59042 | - | PASS |
| C-1396 | side wall stiffener (130x6 + 70x8), case e15_side: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1397 | side wall stiffener (130x6 + 70x8), case f3_side: worst no-breach limit ratio over 0.60..3 m (independent RK4) | MODEL | 7.9793 | 7.97621 | - | PASS |
| C-1398 | side wall stiffener (130x6 + 70x8), case f3_side: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1399 | side wall stiffener (130x6 + 70x8): no-breach table standoff = its face standoff | EXACT | 0.6 | 0.6 | m | PASS |
| C-1400 | side wall stiffener (130x6 + 70x8): largest charge within the no-breach threshold 0.3649 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.60 m) | MODEL | True | True |  | PASS |
| C-1401 | side wall stiffener (130x6 + 70x8): no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1402 | side wall stiffener (130x6 + 70x8): moderate table = protection-limit value | EXACT | 0.1079 | 0.1079 | kg | PASS |
| C-1403 | roof stiffener (60x4 + 40x4), case b: worst no-breach limit ratio over 0.50..3 m (independent RK4) | MODEL | 6.354 | 6.34698 | - | PASS |
| C-1404 | roof stiffener (60x4 + 40x4), case b: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1405 | roof stiffener (60x4 + 40x4), case f3_roof: worst no-breach limit ratio over 0.50..3 m (independent RK4) | MODEL | 88.7679 | 88.5811 | - | PASS |
| C-1406 | roof stiffener (60x4 + 40x4), case f3_roof: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1407 | roof stiffener (60x4 + 40x4): no-breach table standoff = its face standoff | EXACT | 0.5 | 0.5 | m | PASS |
| C-1408 | roof stiffener (60x4 + 40x4): largest charge within the no-breach threshold 0.1505 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.50 m) | MODEL | True | True |  | PASS |
| C-1409 | roof stiffener (60x4 + 40x4): no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1410 | roof stiffener (60x4 + 40x4): moderate table = protection-limit value | EXACT | 0.0556 | 0.0556 | kg | PASS |
| C-1411 | front end wall stiffener (60x4 + 30x4), case c_end: worst no-breach limit ratio over 0.40..3 m (independent RK4) | MODEL | 6.7845 | 6.7845 | - | PASS |
| C-1412 | front end wall stiffener (60x4 + 30x4), case c_end: within the no-breach threshold at every burst distance (published flag) | MODEL | False | False |  | PASS |
| C-1413 | front end wall stiffener (60x4 + 30x4): no-breach table standoff = its face standoff | EXACT | 0.4 | 0.4 | m | PASS |
| C-1414 | front end wall stiffener (60x4 + 30x4): largest charge within the no-breach threshold 0.0489 kg bracketed (RK4: within at 0.97 x, beyond at 1.05 x, every distance >= 0.40 m) | MODEL | True | True |  | PASS |
| C-1415 | front end wall stiffener (60x4 + 30x4): no-breach charge >= moderate-damage charge | EXACT | True | True |  | PASS |
| C-1416 | front end wall stiffener (60x4 + 30x4): moderate table = protection-limit value | EXACT | 0.0207 | 0.0207 | kg | PASS |
| C-1417 | Protection statements published for roof, sides, ends and rear door | EXACT | True | True |  | PASS |
| C-1418 | roof: moderate face limit = min over its plate fields and stiffeners | EXACT | 0.0556 | 0.0556 | kg | PASS |
| C-1419 | roof: heavy_no_breach face limit = min over its plate fields and stiffeners | EXACT | 0.1505 | 0.1505 | kg | PASS |
| C-1420 | roof: reference threat 1.5 kg at 0.50 m: within moderate damage (flag from the case table) | EXACT | False | False |  | PASS |
| C-1421 | roof: reference threat: within the no-breach threshold (flag from the case table) | EXACT | False | False |  | PASS |
| C-1422 | roof: reference threat = 1.5 kg FPV top attack at the roof standoff | EXACT | True | True |  | PASS |
| C-1423 | roof: statement carries both face limits, the reference threat and the screening caveat | EXACT | True | True |  | PASS |
| C-1424 | sides: moderate face limit = min over its plate fields and stiffeners | EXACT | 0.09 | 0.09 | kg | PASS |
| C-1425 | sides: heavy_no_breach face limit = min over its plate fields and stiffeners | EXACT | 0.2137 | 0.2137 | kg | PASS |
| C-1426 | sides: reference threat 0.5 kg at 0.60 m: within moderate damage (flag from the case table) | EXACT | False | False |  | PASS |
| C-1427 | sides: reference threat: within the no-breach threshold (flag from the case table) | EXACT | False | False |  | PASS |
| C-1428 | sides: reference threat = 0.5 kg at the cage | EXACT | True | True |  | PASS |
| C-1429 | sides: statement carries both face limits, the reference threat and the screening caveat | EXACT | True | True |  | PASS |
| C-1430 | ends: moderate face limit = min over its plate fields and stiffeners | EXACT | 0.0207 | 0.0207 | kg | PASS |
| C-1431 | ends: heavy_no_breach face limit = min over its plate fields and stiffeners | EXACT | 0.0489 | 0.0489 | kg | PASS |
| C-1432 | ends: reference threat 0.5 kg at 0.40 m: within moderate damage (flag from the case table) | EXACT | False | False |  | PASS |
| C-1433 | ends: reference threat: within the no-breach threshold (flag from the case table) | EXACT | False | False |  | PASS |
| C-1434 | ends: reference threat = 0.5 kg at the cage | EXACT | True | True |  | PASS |
| C-1435 | ends: statement carries both face limits, the reference threat and the screening caveat | EXACT | True | True |  | PASS |
| C-1436 | rear_door: moderate face limit = min over its plate fields and stiffeners | EXACT | 0.0488 | 0.0488 | kg | PASS |
| C-1437 | rear_door: heavy_no_breach face limit = min over its plate fields and stiffeners | EXACT | 0.2508 | 0.2508 | kg | PASS |
| C-1438 | rear_door: reference threat 0.5 kg at 0.40 m: within moderate damage (flag from the case table) | EXACT | False | False |  | PASS |
| C-1439 | rear_door: reference threat: within the no-breach threshold (flag from the case table) | EXACT | False | False |  | PASS |
| C-1440 | rear_door: reference threat = 0.5 kg at the cage | EXACT | True | True |  | PASS |
| C-1441 | rear_door: statement carries both face limits, the reference threat and the screening caveat | EXACT | True | True |  | PASS |

Axioms of this function (ASSUMED inputs): C-952 155 mm HE TNT equivalent = 6.6 kg TNT (ASSUMED), C-969 Wang et al. 2022 Table 4 measured / Tables 5,7,9,11 KG peak incident overpressure (16 pairs, Semtex 10-SE 0.1-0.4 kg at 2-5 m) = 44.1 kPa (first pair; KG 37.6 kPa), C-1334 heavy-damage / no-breach threshold, steel plates (PDC-TR 06-08 / UFC 3-340-02 categories, APPROXIMATE) = 12 deg support rotation (no ductility limit set), C-1335 heavy-damage / no-breach threshold, stiffeners (PDC-TR 06-08 heavy damage, compact steel members, APPROXIMATE, to be verified) = 12 ductility (theta <= 10 deg), C-1336 moderate-damage limits, plates / stiffeners = 6 deg plates (mu <= 10); stiffeners mu <= 3, theta <= 3 deg.

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-71 | Blast SDOF | Kinney-Graham peak incident overpressure validated against measured data (Wang et al. 2022) and the uncertainty factor (max measured/KG rounded up to 0.05) applied to the incident pressure of every SDOF case | OK | ratios 0.940..1.272 (mean 1.152), factor 1.30; KG reproduces the paper's predictions with one TNT factor 0.952..0.961; Dlubal form identical; CAVEATS: Semtex not TNT, charge suspended 1.25 m, only 10.5..93.4 kPa (Z 2.8..10.9) covered, so cases (b)/(c) are extrapolated |
| D-72 | Blast SDOF | SDOF integrator reproduces DLF 2, I/(m omega) and the elastic-plastic impulse solution within 0.5 % | OK | DLF 1.9995, impulse ratio 1.0000, elastic-plastic ratio 1.0000 |
| D-73 | Blast SDOF | Blast thresholds published: moderate-damage and heavy-damage / no-breach charge per element and per face (worst burst distance standoff..3 m), added cases e15_side / f3_side / f3_roof, and a protection statement per face | OK | roof 0.0556 / 0.1505 kg; sides 0.09 / 0.2137 kg; ends 0.0207 / 0.0489 kg; rear_door 0.0488 / 0.2508 kg (moderate / no-breach, TNT eq.); SDOF screening, not a test |

## 31 Stability

Centre-of-gravity height $h$ from the itemised masses and heights, mast stowed and raised; static side-slope and grade tipping, with body roll on the springs; static stability factor $(C/2)/h$ with $C$ the track centre distance. The requirement (MIL-DTL-62013E(AT) para 3.5.15: 30 % side slope, 60 % grade) is ASSUMED applicable. Static only: no dynamic rollover is proven.

Claims of function "Stability" in `proofs_report.json`: 11 (10 PASS, 0 FAIL, 1 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-1519 | Mast stowed: stability items close on the gross | EXACT | 4638 | 4638.19 | kg | PASS |
| C-1520 | Mast stowed: CG height = sum(m z) / sum(m) over the itemised lines | EXACT | 0.8473 | 0.847311 | m | PASS |
| C-1521 | Mast stowed: side-slope tipping tan (track centreline, body roll on the springs) | MODEL | 0.878 | 0.87803 | - | PASS |
| C-1522 | Mast stowed: grade tipping tan (worse of climbing / descending) | MODEL | 1.562 | 1.56179 | - | PASS |
| C-1523 | Mast stowed: SSF (C/2) / h | EXACT | 0.968 | 0.967767 | - | PASS |
| C-1524 | Mast deployed: stability items close on the gross | EXACT | 4638 | 4638.19 | kg | PASS |
| C-1525 | Mast deployed: CG height = sum(m z) / sum(m) over the itemised lines | EXACT | 0.8564 | 0.856374 | m | PASS |
| C-1526 | Mast deployed: side-slope tipping tan (track centreline, body roll on the springs) | MODEL | 0.867 | 0.867339 | - | PASS |
| C-1527 | Mast deployed: grade tipping tan (worse of climbing / descending) | MODEL | 1.544 | 1.54396 | - | PASS |
| C-1528 | Mast deployed: SSF (C/2) / h | EXACT | 0.958 | 0.957526 | - | PASS |

Axioms of this function (ASSUMED inputs): C-1518 stability requirement: side slope / grade (MIL-DTL-62013E(AT) para 3.5.15, ASSUMED applicable) = 0.3 (grade 0.6).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-79 | Stability | Mast stowed: static tipping >= 30 % side slope and >= 60 % grade (MIL-DTL-62013E para 3.5.15, ASSUMED applicable) | OK | CG h 0.847 m; side slope tan 0.878 (margin +193 %), grade tan 1.562 (margin +160 %); static only |
| D-80 | Stability | Mast deployed: static tipping >= 30 % side slope and >= 60 % grade (MIL-DTL-62013E para 3.5.15, ASSUMED applicable) | OK | CG h 0.856 m; side slope tan 0.867 (margin +189 %), grade tan 1.544 (margin +157 %); static only |

## 32 Transport

Overall length, width and height; 20 ft container fit and door clearances, with the stowed-mast allowance; CAD positions of the front-module items; approach angle; overall length over the tow lugs; track rear run and departure angle.

Claims of function "Transport" in `proofs_report.json`: 25 (23 PASS, 0 FAIL, 2 AXIOM).

| ID | Claim | Kind | Published | Recomputed | Unit | Result |
|----|------------------------------|----|------|------|----|----|
| C-664 | Overall length cage + overhang | EXACT | 4.652 | 4.652 | m | PASS |
| C-665 | Overall width max(cage, centres + track) | EXACT | 2.21 | 2.21 | m | PASS |
| C-666 | Overall height clearance + pan + capsule + standoff | EXACT | 2.262 | 2.262 | m | PASS |
| C-667 | Fits 20 ft container: L <= 5.898, W <= 2.340, H <= 2.280 (vehicle, mast stowed allowance excluded) | EXACT | True | True |  | PASS |
| C-668 | Door-height clearance 2.280 - OAH | EXACT | 0.018 | 0.018 | m | PASS |
| C-669 | Fits with the 220 mm stowed-mast allowance (FM-ICD-038) | EXACT | False | False |  | PASS |
| C-670 | Two vehicles end to end do not fit | EXACT | False | False |  | PASS |
| C-923 | Genset adapter flats at the genset x (CAD flats 1.741 / 2.181 m) | EXACT | True | True |  | PASS |
| C-924 | Sprocket x with the CAD offset at the V5 CAD contact 2.55 m = 1.711 m | EXACT | 1.711 | 1.711 | m | PASS |
| C-925 | Sprocket x at the current contact = L/2 + offset | EXACT | 1.886 | 1.886 | m | PASS |
| C-926 | Front posts 0.735 m (CAD: on the rails, Z 0.696..1.431 m) | EXACT | 0.735 | 0.735 | m | PASS |
| C-927 | Deck length 1.03 m (CAD X 1.281..2.311 m) | EXACT | 1.03 | 1.03 | m | PASS |
| C-928 | Fairlead x = front face - 0.050 m (CAD fairlead X 2.241..2.281 m) | EXACT | 2.261 | 2.261 | m | PASS |
| C-929 | Approach angle formula reproduces the CAD 40.3 deg (deck edge 2.311 m, idler 1.711 m, raise 0.060 m) | MODEL | 40.3 | 40.2726 | deg | PASS |
| C-930 | Approach angle = min over the deck front-bottom edge and the front tow-lug tip underside (idler x 2.006 m, raise 0.220 m) | MODEL | 52 | 52.0079 | deg | PASS |
| C-931 | Idler x = sprocket x + idler_dx (CAD FINDINGS CLOSED) | EXACT | 2.006 | 2.006 | m | PASS |
| C-940 | Container door-width clearance 2.340 - OAW (OAW = max(cage W_ext + 2 x 0.60, track centres + w)) | EXACT | 0.13 | 0.13 | m | PASS |
| C-1512 | Overall length over the tow lugs = cage/2 + front module + 86 mm (lug) + rear extremity | EXACT | 4.748 | 4.748 | m | PASS |
| C-1513 | Overall length over the tow lugs at the V5 geometry (V5 lug: 0.086 m beyond the guard face) reproduces the owner's 4.353 m | EXACT | True | True |  | PASS |
| C-1514 | Track rear run angle = atan(raise / (x_sprocket - L/2)) (wheel 5 to the sprocket envelope, equal radii) | EXACT | 26.8 | 26.7749 | deg | PASS |
| C-1515 | Departure angle, body-limited = smallest tangent from the rear bay bottom rear corner / tow-frame beam / lug tip / bay hood tongue over the wheel-5 envelope | EXACT | 31.1 | 31.0699 | deg | PASS |
| C-1516 | Departure angle = min(track rear run, body-limited) (CAD FINDINGS CLOSED construct, measured in CAD) | EXACT | 26.8 | 26.7749 | deg | PASS |
| C-1517 | Rear door clear width (owner data 895 mm) used by electrical.py | EXACT | 0.895 | 0.895 | m | PASS |

Axioms of this function (ASSUMED inputs): C-663 20 ft container door W x H = 2.34 m (x 2.280 m), C-922 V5 CAD positions: genset x / fuel tank x, y / fibre bobbin x = 1.961 m (fuel +1.461 / +0.095 m, bobbin -0.781 m).

Design-rule checks of this function:

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-39 | Transport | Container transport rule: mast kit removed (FM-ICD-038); vehicle alone OAH <= 2.280 m | OK | vehicle 2.262 m, clearance 18 mm; with mast stowed 2.482 m would exceed the door by 202 mm, so the mast kit (tilt base on 4x M10, 27.1 kg incl. stub) is removed and crated for container transport |
| D-64 | Transport | OAW 2.210 m <= 2.25 m owner bound (side standoff option i) and passes the 20 ft container door 2.340 m | OK | door clearance 0.130 m; the cage is now -24 mm wider than the tracks each side |
| D-65 | Transport | OAH 2.262 m <= 2.262 m owner bound (roof standoff option ii; 20 ft door 2.280 m with the mast removed) | OK | door-height clearance 0.018 m with the mast removed |

Every claim function of `proofs_report.json` is covered by a section above.

## 33 Results

**Summary.** 1528 claims: 1384 PASS, 0 FAIL, 144 AXIOM (assumed inputs); 83 design-rule checks, 0 FLAG.

### 33.1 Failed claims

No claim fails in `proofs_report.json`.

### 33.2 All design-rule checks

| ID | Function | Design-rule check | Result | Note |
|----|--------|--------------------------|----|--------------------------|
| D-01 | Casualty carriage | Loaded litter at the lower (loading) rail height passes the rear door: lower bed + 300 mm casualty <= sill + door height | OK | casualty top 450 mm vs aperture top 730 mm above floor; the upper rail set drops to the lower height for loading (doc 08 sec. 2) |
| D-02 | Mass budget | Module mounts: every utilisation <= 0.8 (bolts, V-plate bearing and punching, seat plate, box, riser, riser joint and welds); hull V-plate local bending: separate check (plate_fe.json module_mount_seats) | OK | max 0.790 (riser_welds) |
| D-03 | Mass budget | Rear tow frame: every utilisation <= 0.8 (plan portal, tie bases FIXED (ASSUMED), one eye at 2 W / both at W, 0 / +-10 deg; lug Tables 3.9 / 3.10 and base; lug-to-cap weld; cap bending / wall bearing; cap-to-tie, tie-to-backing and beam-to-tie welds), FIXED and SPRING bases (FINAL PASS); hull rear end plate: plate_fe.json tow_base | OK | max 0.796 (tie) |
| D-04 | Mass budget | Rear tow frame analysed for both the FIXED and the SPRING (FE stiffness) base | OK |  |
| D-05 | Capsule plates | Every design plate field within small-deflection validity (w/t <= 1.0) | OK | above the 0.5 ideal: side wall 6 mm, LEFT 0.92; rear door 6 mm, latched edges 0.73 |
| D-06 | Shear mounts | Slip capacity per mount >= 1.25 x 10 g lateral load per mount | OK | slip 41.0 kN vs 30.8 kN: ratio 1.33; beyond slip the bolt goes into bearing/shear (capacity 220 kN) |
| D-07 | Mass distribution | No road-wheel lift-off: every static wheel load > 0 | OK | min 4274 N (435.7 kg) at station 5 |
| D-08 | Suspension | Fixed-to-fixed: every pair of non-joined fixed parts >= 10 mm (ASSUMED assembly / weld-access rule, side view, every station and the frame; published 2D minimum, not re-implemented here) | OK | min 18.5 mm (st1 arm_boss/st1 ub_post) |
| D-09 | Suspension | Eye gaps: nominal >= 5 mm and worst-case tolerance stack > 0 (no eye-to-plate contact) | OK | nominal 5.0 mm, worst case 2.00 mm, RSS 2.88 mm |
| D-10 | Suspension | Eye pins at the bearing bore (lower and upper): EN 1993-1-8 Table 3.10 bending / shear / bearing <= 0.8 (published) | OK | lower {'shear': 0.1635, 'bending': 0.767, 'combined': 0.7842, 'bearing_plates': 0.0885, 'bearing_inner': 0.1181, 'M_ed_nmm': 360679.7568, 'a_mm': 20.0, 'c_mm': 5.0, 'd_mm': 17.0}, upper {'shear': 0.1635, 'bending': 0.6817, 'combined': 0.7011, 'bearing_plates': 0.1181, 'bearing_inner': 0.1181, 'M_ed_nmm': 320604.2282, 'a_mm': 15.0, 'c_mm': 5.0, 'd_mm': 17.0} |
| D-11 | Suspension | Idler offset rule: station-1 fixed parts >= 10 mm from the idler boss ring and stub axle at the published offset (the smallest clearing 5 mm step is reported and is <= the offset) | OK | offset 0.120 m, clearance 43.3 mm (st1 ub_post / idler boss_ring), smallest clearing step 0.090 m |
| D-12 | Suspension | 3 g state: no contact of moving or fixed parts with the band (information values, not the 35 mm rule) | OK | moving 25.8 mm (st1 seat_lo z0.391), fixed 24.2 mm (beam (wheel 2 at 3 g)) |
| D-13 | Suspension | Station selection: lightest passing key of the recorded search at the converged loads (selection.search, not re-run here) | OK | the mass spiral moved the band to 0.55 m; the static-load rule (an existing proofs.py claim) was added to the station rules after the lightest grid pass (0.34, 0.95, 0.145, 53.75; 19.5 x 112) failed it (+2.23 %); lightest at the final loads: (0.345, 0.925, 0.145, 53.75, 0), spring 19.5 x 113 |
| D-14 | Suspension | Track loop: wheel >= 35 mm under the top run at the bump stop; top run outer (with guard) >= 30 mm under the cage bottom frame | OK | raise 0.220 m; 64.3 mm; 38.0 mm |
| D-15 | Suspension | Arm angle <= 35 deg either side of horizontal over the travel | OK | -10.14 .. 33.27 deg, arm 0.34 m |
| D-16 | Suspension | Coil-over class: stroke to the bump stop <= 150 mm, to 3 g <= 150 mm, eye-to-eye <= 500 mm, l_reb >= 2 stroke + 80 mm dead length | OK | stroke 141.4 / 149.7 mm, l_reb 404.1 mm |
| D-17 | Suspension | Spring Wahl shear at the bump stop <= 0.95 x 0.65 Rm (design limit) | OK | 1042.0 vs 1049.75 MPa (0.9927) |
| D-18 | Suspension | Spring at 3 g: shear <= 0.65 Rm (rule) and length > solid length | OK | 1102.9 vs 1105 MPa; 184.4 vs L_c 162.6 mm |
| D-19 | Suspension | Spring buckling (EN 13906-1 9.3, nu 1): buckling-resistant or s_K >= the deflection at 3 g | OK | s_K 151.4 mm vs 149.7 mm |
| D-20 | Suspension | Wheel rate within 0.80 .. 1.50 x the published rate over the travel | OK | 0.892 .. 1.097 |
| D-21 | Suspension | Internal bumper: strain <= 0.60, stress <= 2.5 MPa, fits the spring ID, damper body holds the stroke to 3 g, coil-over force at 3 g <= the eye design force | OK | strain 0.590, 2.35 MPa, D 50 vs ID 94.5 mm, body 168.7 vs 149.7 mm, 26348 vs 32060 N |
| D-22 | Suspension | Arm utilisation <= 0.8 (x fy / 1.5) | OK | 0.676, S355 101.6x5 |
| D-23 | Suspension | Pivot: every utilisation <= 0.8, bushing pressure <= 0.75 x allowable | OK | pin 22 mm, max 0.675 |
| D-24 | Suspension | Spherical eye bearings GE 17 ES: C0 / P0 >= 2 (ASSUMED s0), bearing OD + 2 x 5 mm wall <= 40 mm eye | OK | s0 3.31; life not computed (P/C 1.51) |
| D-25 | Suspension | Lug, saddle and upper bracket utilisations <= 0.8 (EN 1993-1-8 ch. 7 joint formulas as implemented in suspension_rules.py; to be checked against the standard text) | OK | lug 0.786 / weld 0.687; saddle 0.118 / 0.759 / 0.595 / 0.720; clevis 0.762, outrigger 0.713, post 0.778, joint 0.463, weld 0.765 |
| D-26 | Suspension | Station clearances (structural.py 2D model with the real upper bracket; published minima, not re-implemented in proofs): over the travel rebound .. bump stop band >= 35 mm (whole loop, both wraps, top run) and moving parts >= 15 mm (neighbours incl.); 3 g overload state (reported, outside the rule): moving parts >= 15 mm and no band contact | OK | band 35.8 mm (st1 clevis_web), moving 15.0 mm (st1 spring/ub_eye z0.230); at 3 g band 25.8 mm (st1 seat_lo z0.391, BELOW 35 mm: the rule scope ends at the bump stop), moving 15.0 mm; closest pairs [['lug/spring', 15.0], ['spring/ub_eye', 15.0], ['lug_body/spring', 15.1], ['eye_up/ub_outrigger', 15.3]] |
| D-27 | Suspension | Track-module coil-over suspension (design B family) meets every rule at the published loads | OK | COMPLIANT: the selected station meets every rule at the published loads (spring 19.5 x 114 mm, tau_k 1042.0 MPa at the bump stop = 0.9927 x the 0.95 x 0.65 Rm design limit; closest moving clearance 15.0 mm (>= 15), band 35.8 mm (>= 35)) |
| D-28 | Energy and battery | Pack energy >= 1.03 x sized energy (108s x selected Ah) | OK | pack 43200 Wh vs sized 41308 Wh: margin +4.58 % |
| D-29 | Genset and fuel | Firm-field genset balance with hotel and cooling kit >= 1500 W (V4 requirement; was not checked before V4b) | OK | 1828 W vs 1500 W (28.5 kW genset): margin +21.9 % |
| D-30 | Electrical | Fuse rule never falls below 1.25 I (ceiling to standard list, all I up to 320 A) | OK | by construction |
| D-31 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: HV bus (main fuse) | OK | I_B 143.8 A, I_n 200 A, I_z 237.0 A (70 mm2) |
| D-32 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: Inverter feed (inverter fuse) | OK | I_B 71.9 A, I_n 100 A, I_z 122.2 A (25 mm2) |
| D-33 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: Genset DC (genset fuse) | OK | I_B 95.0 A, I_n 125 A, I_z 151.7 A (35 mm2) |
| D-34 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: DC-DC HV in (16 A fuse) | OK | I_B 9.0 A, I_n 16 A, I_z 29.5 A (2.5 mm2) |
| D-35 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: 24 V main (aux main fuse) | OK | I_B 104.2 A, I_n 160 A, I_z 184.5 A (50 mm2) |
| D-36 | Electrical | Fuse protects cable, IEC 60364-4-43 433.1 I_B <= I_n <= I_z: Winch 24 V (winch fuse) | OK | I_B 187.5 A, I_n 250 A, I_z 288.6 A (95 mm2) |
| D-37 | Overwatch mast | Gimbal stabilisation requirement stated for the full gust slope and residual inside EO narrow half-FOV | OK | requirement: 234:1 (47.4 dB) at <= 2 Hz; residual 0.10 mrad = 0.0047 of the 21.3 mrad half-FOV (4.5 IFOV) |
| D-38 | Overwatch mast | Mast/hull-bounce coupling excluded: mast-up-on-move prohibited by interlock (FM-MST-022) | OK | mast mode 1.94-2.73 Hz vs hull bounce 1.62 Hz; interlock: FM-MST-022: any motion command first auto-stows; stowed-and-locked switch in the traction enable chain (FM-ICD-039) |
| D-39 | Transport | Container transport rule: mast kit removed (FM-ICD-038); vehicle alone OAH <= 2.280 m | OK | vehicle 2.262 m, clearance 18 mm; with mast stowed 2.482 m would exceed the door by 202 mm, so the mast kit (tilt base on 4x M10, 27.1 kg incl. stub) is removed and crated for container transport |
| D-40 | Capsule stiffeners | Side-wall stiffener utilisation with DLF 2 <= 0.8 (S355) | OK | 0.75 |
| D-41 | Capsule stiffeners | Structure-factor allocation closes without drawing on the gross margin | OK | remaining 2.2 kg of 27.2 kg allowance |
| D-42 | Capsule stiffeners | Hatch L stiffener local buckling: flange b_f/t_f <= 0.4 sqrt(E/fy) and web h_w/t_w <= 1.35 sqrt(E/fy) (approx.) | OK | flange 8.75 vs 9.73 (util 0.899); web 21.67 vs 32.83 (util 0.660) |
| D-43 | Capsule stiffeners | Hatch L stiffener tripping: bracket spacing <= 0.80 m (horizontals) and unbraced verticals <= 0.80 m | OK | horizontals 0.50 m (4 brackets each); verticals 0.65 m between sill and head |
| D-44 | Battery packaging | Pack fits: required density with rear bay <= assumed lower bound | OK | 160 <= 160 Wh/L; under-floor alone would need 347 Wh/L |
| D-45 | Plate FE cross-check | FE validates against Timoshenko clamped square plate within 1 % (w, edge and centre moment, every engine) | OK | scikit-fem w +0.42 %; scikit-fem edge_moment +0.07 %; scikit-fem centre_moment -0.84 %; numpy/scipy w +0.42 %; numpy/scipy edge_moment -0.09 %; numpy/scipy centre_moment -0.80 % |
| D-46 | Plate FE cross-check | Every published plate result agrees with FE within 10 % | OK | 10 panels |
| D-47 | Plate FE cross-check | Every design plate field is within small-deflection validity (w/t <= 1.0) | OK | max w/t 0.93 |
| D-48 | Hull local checks (FE) | Hull rear end plate at the tow-frame tie bases (backing + chord): every check <= 0.8 (plate_fe.json tow_base) | OK | max 0.727 |
| D-49 | Hull local checks (FE) | Hull V plate at the module-mount seats (D-49) under the owner's design case (LAT 2 g x gross on one module, kept): with the hull hard points (knee box, bulkheads, tapped blocks) the V plate (box wall + local bending) and every hard-point check <= 0.8 (plate_fe.json module_mount_seats, hull_hard_points) | OK | V plate combined 0.571 (local 0.028); hard points max 0.797 (box_wall_inner_web); without hard points (reference): doubler 0 mm: V plate 14.76; doubler 10 mm: V plate 7.61, doubler 6.12; doubler 20 mm: V plate 11.45, doubler 4.03; doubler 30 mm: V plate 12.73, doubler 2.43 |
| D-50 | Genset variant | Variant: nominal GP <= 15 kPa | OK | 13.75 kPa, gross 4632 kg |
| D-51 | Genset variant | Variant: arm angle at full bump <= 35 deg (same arms and coil-overs) | OK | -10.06 deg |
| D-52 | Genset variant | Variant: no road-wheel lift-off | OK | min 4283 N |
| D-53 | Genset variant | Variant (17.9 kW set): firm-field genset balance >= 1500 W at the published operating limit (cooling kit shed, cruise <= 9.2 km/h) | OK | 1592 W at 9.2 km/h (balance reaches +1500 W at 9.26 km/h); with the kit at 15 km/h -8211 W, kit shed at 15 km/h -7559 W; the procurement requirement stays >= 28.5 kW |
| D-54 | Front module | Front module: no part of the winch cradle below the deck underside; local ground clearance >= 0.500 m | OK | cradle 80 + 5 mm on the deck top (bottom at 0.506 m), clearance 0.500 m; winch/rope/fairlead raised 85 mm; raised winch overlaps the genset skid by 0 mm in the CAD envelopes (CAD OPEN) |
| D-55 | Front module | Winch cradle (channels, top plate, end bolts) under 1.5 x 2 t at the fairlead height, 0 and +-30 deg: utilisation <= 0.8 | OK | channels 80x40x8 S355 on the deck top, 8 x M12; max 0.787; 26.3 kg; welds and channel torsion not checked |
| D-56 | Front module | Module rails and rail-to-hull bolts under the winch-cradle reaction (0 and +-25 deg winch procedure limit, baseline and 265 kg variant): utilisation <= 0.8 | OK | max 0.468 (rail or bolt group); prying ignored |
| D-57 | Front module | Module rails and rail-to-hull bolts under the fairlead pull at 0 and +-25 deg (winch procedure limit, baseline and 265 kg variant): utilisation <= 0.8 | OK | max 0.505; prying ignored |
| D-58 | Front module | Guard welds (front post base, guard rail to post, aft post base) utilisation <= 0.8 (EN 1993-1-8 directional method) | OK | throats 3 / 3 / 3 mm, utilisation 0.71 / 0.33 / 0.05 |
| D-59 | Front module | Front module: rails, bolts, adapter flats, deck (inertial), guard members and welds utilisation <= 0.8 (baseline and 265 kg variant; 4 g / 1+2 g / 1+1 g / winch at the fairlead) | OK | max 0.793; rails 0.744, bolts 0.363, flats 0.673, deck 0.272 (fuel_tank), guard 0.793, welds 0.712 |
| D-60 | Winch and tow | Tow eye lug (2 W each): bearing utilisation <= 0.8 and EN 1993-1-8 Type A geometry met | OK | 10 mm S355 plate, 24 mm hole for the 22 mm shackle pin, a 35 mm, c 25 mm |
| D-61 | Winch and tow | Tow-eye lug weld to the hull plate (2 W each, axial and 30 deg in-plane): utilisation <= 0.8 (EN 1993-1-8 directional method) | OK | double fillet, throat 8 mm (leg 11.3 mm) on the 10 mm lug, utilisation 0.26 axial / 0.74 at 30 deg; out-of-plane pull, lug base section and hull plate not covered |
| D-62 | Winch and tow | Front tow eyes at the rail tips (2 W axial + lateral at 0 and +-10 deg, towing procedure limit): rails and rail-to-hull bolts utilisation <= 0.8 | OK | RHS 90x190x4, max 0.744; lateral share 50/50 through the guard bottom front rail (ASSUMED); end cap, its welds and the net slit not checked |
| D-63 | Winch and tow | Towing procedure limit (10 deg) within the rail capacity angle of the front tow eyes | OK | capacity 11.1 deg with RHS 90x190x4 |
| D-64 | Transport | OAW 2.210 m <= 2.25 m owner bound (side standoff option i) and passes the 20 ft container door 2.340 m | OK | door clearance 0.130 m; the cage is now -24 mm wider than the tracks each side |
| D-65 | Transport | OAH 2.262 m <= 2.262 m owner bound (roof standoff option ii; 20 ft door 2.280 m with the mast removed) | OK | door-height clearance 0.018 m with the mast removed |
| D-66 | Genset and fuel | Fuel tank internal volume >= 25 L x 1.05 ullage | OK | 28.18 L vs 26.25 L; V5 CAD placement x +1.461 / y +0.095 m (cage front standoff, beside the cooling kit) |
| D-67 | Comms | Fibre fairlead roller radius >= 30 mm (4 x G.657.A2 7.5 mm) | OK | 40 mm design value (ASSUMED, to CAD) |
| D-68 | Comms | Fibre guide tube bend radius >= 30 mm | OK | 50 mm design value (ASSUMED, to CAD) |
| D-69 | Comms | Fibre unwinding tension (stationary bobbin, ASSUMED < 0.5 N at 4.17 m/s) below the fibre proof-test load | OK | 0.5 N vs 8.46 N (5.9 % of proof); tension to be confirmed by an unwinding test |
| D-70 | Life support | Exhaust to ventilation intake separation > 3 m | OK | 3.466 m (straight line; plume re-ingestion in a tail wind not excluded) |
| D-71 | Blast SDOF | Kinney-Graham peak incident overpressure validated against measured data (Wang et al. 2022) and the uncertainty factor (max measured/KG rounded up to 0.05) applied to the incident pressure of every SDOF case | OK | ratios 0.940..1.272 (mean 1.152), factor 1.30; KG reproduces the paper's predictions with one TNT factor 0.952..0.961; Dlubal form identical; CAVEATS: Semtex not TNT, charge suspended 1.25 m, only 10.5..93.4 kPa (Z 2.8..10.9) covered, so cases (b)/(c) are extrapolated |
| D-72 | Blast SDOF | SDOF integrator reproduces DLF 2, I/(m omega) and the elastic-plastic impulse solution within 0.5 % | OK | DLF 1.9995, impulse ratio 1.0000, elastic-plastic ratio 1.0000 |
| D-73 | Blast SDOF | Blast thresholds published: moderate-damage and heavy-damage / no-breach charge per element and per face (worst burst distance standoff..3 m), added cases e15_side / f3_side / f3_roof, and a protection statement per face | OK | roof 0.0556 / 0.1505 kg; sides 0.09 / 0.2137 kg; ends 0.0207 / 0.0489 kg; rear_door 0.0488 / 0.2508 kg (moderate / no-breach, TNT eq.); SDOF screening, not a test |
| D-74 | Mobility | Nominal ground pressure <= 15 kPa with >= 3 % margin (FM-SYS-011, V4b rule) | OK | 13.76 kPa with 2.90 m track contact: margin 8.25 % |
| D-75 | Mobility | Baseline target: nominal ground pressure margin >= 8 % to 15 kPa (baseline genset) | OK | 13.76 kPa at 4638 kg: margin 8.25 %, -12.4 kg over the target mass |
| D-76 | Mobility | Requirements at the selected design: GP margin >= 8 % to 15 kPa (FM-SYS-011), MMP <= 50 kPa (FM-SYS-012), L/C <= 1.80, OAW = gap + 2 w <= 2.25 m | OK | w 0.57 m, L 2.90 m: GP 13.763 kPa (margin 8.25 %), MMP 47.95 kPa, L/C 1.768, OAW over the tracks 2.210 m |
| D-77 | Battery packaging | Rear bay inside the track end (rear extremity unchanged by the bay) and the pack fits 160 Wh/L in the bays | OK | bay rear face x -1.941 m, track end x -2.106 m; 160 Wh/L |
| D-78 | Suspension | Wheel end: tyre load <= catalogue capacity at 25 km/h, bearings s0 >= 2 and L10 >= 10 000 km (ASSUMED requirement), spindle <= 0.8 x fy / 1.5 | OK | tyre 0.39, s0 6.89, L10 3.98e+07 km, spindle 0.694; the 3 g shock on the tyre is not covered by its rating |
| D-79 | Stability | Mast stowed: static tipping >= 30 % side slope and >= 60 % grade (MIL-DTL-62013E para 3.5.15, ASSUMED applicable) | OK | CG h 0.847 m; side slope tan 0.878 (margin +193 %), grade tan 1.562 (margin +160 %); static only |
| D-80 | Stability | Mast deployed: static tipping >= 30 % side slope and >= 60 % grade (MIL-DTL-62013E para 3.5.15, ASSUMED applicable) | OK | CG h 0.856 m; side slope tan 0.867 (margin +189 %), grade tan 1.544 (margin +157 %); static only |
| D-81 | Genset variant | Variant pack (packaging-limited) covers its sized energy and FM-SYS-009 40 km contingency | OK | 125.0 Ah, margin 4.71 %, contingency 41.6 km |
| D-82 | Front module | Winch rope procedure limit (25 deg) within the rail capacity angle | OK | capacity angle 52.8 deg |
| D-83 | Front module | Low-profile winch clears the genset skid | OK |  |

### 33.3 Axioms (ASSUMED inputs)

| ID | Function | Axiom (ASSUMED input) | Source | Result |
|----|--------|----------------------------|------------------|----|
| C-001 | Casualty carriage | litter envelope L x W = 2290 mm (x 560 mm) | STANAG 2040 via params.litter_len_mm/wid_mm | AXIOM |
| C-002 | Casualty carriage | lower litter bed height above floor = 150 mm | params.litter_lower_bed_m (V3 owner decision) | AXIOM |
| C-003 | Casualty carriage | litter tier pitch = 450 mm | params.litter_pitch_m (V3 owner decision) | AXIOM |
| C-004 | Casualty carriage | litter bed+frame depth t_bed = 60 mm | params.litter_depth_m | AXIOM |
| C-005 | Casualty carriage | required clear height above each bed = 350 mm | params.litter_clear_min_m | AXIOM |
| C-006 | Casualty carriage | cell internal height = 1000 mm | params.cap_hgt (V3 0.75 -> 1.00 m) | AXIOM |
| C-016 | Mass budget | stiffener depth in wall build-up = 15 mm | params.wall_stiffener_m | AXIOM |
| C-017 | Mass budget | front module length ahead of the cage (V5 CAD) = 0.63 m | params.front_module_len_m (cad/README 4.8) | AXIOM |
| C-019 | Mass budget | V floor pan depth = 0.2 m | params.floor_pan_m | AXIOM |
| C-020 | Mass budget | structure factor (V4: welds + rear-door hardware only) = 1.04 | params.structure_factor | AXIOM |
| C-021 | Mass budget | margin fraction = 0.05 | params.m_margin_frac | AXIOM |
| C-031 | Mass budget | tripping bracket plate thickness = 6 mm | params.tripping_bracket_t_mm (ASSUMED) | AXIOM |
| C-032 | Mass budget | ceramic-fibre fire barrier density = 320 kg/m3 | params.fire_barrier_density (ASSUMED) | AXIOM |
| C-035 | Mass budget | cooling kit mass / electrical / cooling = 14 kg (600 W el., 1 kW cooling) | params (V4 owner decision) | AXIOM |
| C-037 | Mass budget | genset mass (28.5 kW) = 270.75 kg | params.m_gen = 9.5 kg/kW x gen_kw (RE-BASELINE, ASSUMED linear on the ASSUMED 20 kW / 190 kg open-frame DC set) | AXIOM |
| C-038 | Mass budget | cage rear loading gate (hinges, frame, latch) = 7.1 kg | params.m_cage_gate (V4b owner decision) | AXIOM |
| C-039 | Mass budget | front-module FPV net cover on light frame = 10 kg | params.m_front_net_cover (V4b owner decision) | AXIOM |
| C-043 | Mass budget | cage standoff side / roof / end (V5 FOLLOW-UP blast decision) = 0.6 m (roof 0.5 m, end 0.4 m) | params.cage_standoff_\*_m (owner bounds: side <= 0.60, roof <= 0.50) | AXIOM |
| C-051 | Mass budget | band inner gap (CAD PAN_SPAN, held) / band width = 1.07 m (band width 0.57 m; track centres = gap + width) | params.track_inner_gap_m / track_width_m (RE-BASELINE design rule) | AXIOM |
| C-053 | Mass budget | track band areal mass = 40 kg/m2 | params.track_band_areal_kg_m2 (ASSUMED; supplier value OPEN) | AXIOM |
| C-056 | Mass budget | pan plate / side drop (cad/build_cad.py PAN_T, PAN_SIDE_DROP) = 6 mm (drop 80 mm) | CAD | AXIOM |
| C-065 | Mass budget | road wheel: tyre section / base band / rubber density / hub rim, web, boss wall / A356 density = 51 mm (band 6 mm, rubber 1150 kg/m3, hub 8 / 12 / 10 mm, 2680 kg/m3) | params (section from the Camso 14x5x10 size; others ASSUMED) | AXIOM |
| C-070 | Mass budget | wheel bearings SKF 32009 X (catalogue) = 0.344 kg each (C 67 kN, C0 80 kN, d 45 x D 75 x T 20 mm) | https://sg.rs-online.com/web/p/roller-bearings/0506775 ; https://agrodoctor.eu/drive/75384-32009-x-skf-tapered-roller-bearing-45-x-75-x-20-mm.html | AXIOM |
| C-112 | Mass budget | fibre roller fairlead in the gate top rail = 0.6 kg | params (V5, ASSUMED) | AXIOM |
| C-128 | Mass budget | genset adapter bars (2 x S355 flat, V5 FOLLOW-UP owner) = 8 kg | params.m_genset_adapter_bars | AXIOM |
| C-131 | Energy and battery | full-mission-on-battery factor = 1.1 | params.full_mission_factor | AXIOM |
| C-132 | Energy and battery | creep distance at each end of silent leg = 1 km | params.creep_km_each_end | AXIOM |
| C-133 | Energy and battery | pack margin over sized energy = 0.03 | params.pack_margin_min | AXIOM |
| C-134 | Energy and battery | standard cell capacities (108s) = 50 Ah (to 160 Ah) | params.cell_ah_options | AXIOM |
| C-145 | Mass budget | mast collars/locks/pads factor on bare tube = 1.25 | mast A (owner +25 %) | AXIOM |
| C-150 | Armour | steel density = 7850 kg/m3 | params.steel_density | AXIOM |
| C-151 | Armour | wall/floor/end plate = 6 mm Armox 600T | params.wall_steel_mm | AXIOM |
| C-152 | Armour | roof plate = 8 mm Armox 600T | params.roof_steel_mm | AXIOM |
| C-153 | Armour | liner areal mass = 10 kg/m2 | params.liner_areal_kg_m2 | AXIOM |
| C-158 | Capsule plates | Armox 600T yield (design intent) = 1500 MPa | structural A | AXIOM |
| C-159 | Capsule plates | side overpressure (quasi-static) = 50 kPa | structural A | AXIOM |
| C-160 | Capsule plates | roof overpressure (quasi-static) = 100 kPa | structural A | AXIOM |
| C-161 | Capsule plates | dynamic load factor = 2 | structural A | AXIOM |
| C-209 | Capsule plates | small-deflection limits: ideal / validity = 0.5 w/t (validity 1.0) | structural A (ideal: owner; validity: ASSUMED) | AXIOM |
| C-210 | Door and latches | rear door aperture W = 0.895 m | structural A | AXIOM |
| C-211 | Door and latches | rear door aperture H = 0.65 m | structural A | AXIOM |
| C-212 | Door and latches | latch design factor = 3 | structural A | AXIOM |
| C-213 | Door and latches | latch pin shear allowable = 400 MPa | structural A | AXIOM |
| C-221 | Shear mounts | mount design accelerations = 20 g vert (10 g lat/long) | structural A | AXIOM |
| C-222 | Shear mounts | M24 10.9 proof load / stress area = 293 kN (353 mm2) | ISO 898-1 via structural A | AXIOM |
| C-223 | Shear mounts | friction coefficient at the mount faying surface = 0.2 | structural A | AXIOM |
| C-232 | Lifting | lift dynamic factor / effective legs = 1.5 - (2 legs effective) | structural A | AXIOM |
| C-237 | Standoff cage | PG-7 / PG-7VL caliber = 85 mm (93 mm VL) | structural A | AXIOM |
| C-238 | Standoff cage | cage bar pitch = 60 mm | params | AXIOM |
| C-253 | Mobility | rolling coeff hard = 0.05 | params | AXIOM |
| C-254 | Mobility | rolling coeff firm field = 0.1 | params | AXIOM |
| C-255 | Mobility | rolling coeff mud (sizing case) = 0.18 | params | AXIOM |
| C-256 | Mobility | drivetrain efficiency battery->sprocket = 0.8 | params.drivetrain_eff | AXIOM |
| C-257 | Mobility | track pitch = 0.1 m | params.track_pitch_m | AXIOM |
| C-258 | Mobility | track-soil friction mu = 0.8 | structural A | AXIOM |
| C-259 | Mobility | Rowland MMP constant = 1.26 | Rowland (1972), calc.py constant | AXIOM |
| C-261 | Mobility | nominal ground pressure limit / margin (FM-SYS-011, V4b) = 15 kPa (margin >= 3 %) | params.gp_max_kpa / gp_margin_min | AXIOM |
| C-287 | Mass distribution | x positions per BOM line (+ forward, origin capsule centre) = 1.961 m genset (fuel 1.461, winch 2.05, cooling 1.9, gate -1.68, net cover 1.98, electronics -1.6, rear bay -1.616) | params.cg_x_m (V4b owner decision) | AXIOM |
| C-288 | Mass distribution | battery cells per bay (under-floor L, R, rear) = 58 cells in the rear bay (25 + 25 under floor) | params.batt_cells_bays | AXIOM |
| C-289 | Mass distribution | drive sprockets at the rear (ASSUMED), offset beyond the contact length = 0.436 m | params.drive_sprocket_offset_m / drive_sprockets_at | AXIOM |
| C-290 | Mass distribution | lateral CG on the vehicle centreline = true | ASSUMED (no lateral asymmetry modelled) | AXIOM |
| C-327 | Suspension | suspension rules: bump / travel / band clearance / moving clearance / arm angle = 0.15 m bump (travel 0.25 m; >= 35 mm to the band, >= 15 mm between moving parts, /arm angle/ <= 35 deg) | owner / suspension study rules | AXIOM |
| C-328 | Suspension | spring 54SiCr6: Rm (APPROXIMATE) / 0.65 Rm rule / 0.95 design fraction = 1700 MPa (x 0.65, x 0.95) | owner (V5 MASS RECOVERY / MARGINS) | AXIOM |
| C-329 | Suspension | spring G / E / density; index range; solid margin; S_a factor; buckling nu; dead coils; +2 mm = 78500 MPa (E 206000, 7850 kg/m3, w 4..12, margin 0.1, S_a x 1.5, nu 1, n_t = n + 2, + 2 mm) | EN 13906-1 / study | AXIOM |
| C-330 | Suspension | coil-over class (ASSUMED): stroke / eye-to-eye / dead length / seats / damper body OD / damper mass = 0.15 m (<= 0.5 m, dead 0.08 m, seats 0.07 m, body OD 50 mm, 2.5 kg) | suspension rules (ASSUMED) | AXIOM |
| C-331 | Suspension | lateral stack (track-local y): beam / arm plane / coil-over plane / wheel = 10 mm edge (beam 80, arm plane 170, coil-over plane 105..240, wheel 270..469 mm) | suspension rules (ASSUMED) | AXIOM |
| C-332 | Suspension | wheel-rate linearity band (tangent / published) = 0.8 to 1.5 | suspension rules | AXIOM |
| C-403 | Litter isolation | isolator natural frequency target = 10 Hz | params | AXIOM |
| C-404 | Litter isolation | litter sprung mass (95 casualty + 20 litter) = 115 kg | params | AXIOM |
| C-405 | Litter isolation | isolator damping ratio = 0.15 | structural A | AXIOM |
| C-415 | Litter isolation | strap rating each / count (V4: 5 -> 6.5 kN) = 6.5 kN (x4) | structural A | AXIOM |
| C-419 | Energy and battery | battery specific energy (pack level) = 150 Wh/kg | params | AXIOM |
| C-420 | Energy and battery | usable fraction = 0.9 | params | AXIOM |
| C-421 | Energy and battery | mission reserve = 0.25 | params | AXIOM |
| C-422 | Energy and battery | hotel parts: base / threat / gimbal each / reserve = 600 W (150 / 25 / 50 W) | params | AXIOM |
| C-439 | Energy and battery | LFP cell voltages nominal/max/min = 3.2 V (3.6 / 2.8) | params.cell_v_\* | AXIOM |
| C-459 | Genset and fuel | genset kW = 28.5 kW | params.gen_kw | AXIOM |
| C-460 | Genset and fuel | genset SFC = 0.3 L/kWh | params | AXIOM |
| C-461 | Genset and fuel | rectifier efficiency = 0.95 | params.rectifier_eff | AXIOM |
| C-462 | Genset and fuel | DC-DC aux efficiency = 0.92 | params.dcdc_eff | AXIOM |
| C-478 | Electrical | motor + inverter efficiency (DC -> shaft) = 0.92 | params.motor_inverter_eff | AXIOM |
| C-479 | Electrical | motor efficiency (inverter = 0.92/0.95) = 0.95 | params.motor_eff | AXIOM |
| C-487 | Electrical | fuse rule factor (ceiling to next standard size) = 1.25 x I | params.fuse_factor / fuse_std_a | AXIOM |
| C-496 | Electrical | IEC 60364-5-52 B.52.12 ampacity table + 0.82 derate = 0.82 derate at 50 C | electrical A | AXIOM |
| C-520 | Electrical | DC-link capacitance = 1000 uF | electrical A | AXIOM |
| C-529 | Life support | O2 cylinder / fill / residual = 2 L (200 / 20 bar) | electrical A | AXIOM |
| C-530 | Life support | O2 Z at 200 bar, 20 C = 0.9391 | Schmidt-Wagner 1985 O2 reference EOS (CoolProp 8.0), 20 C | AXIOM |
| C-531 | Life support | O2 Z at 20 bar, 20 C = 0.9866 | Schmidt-Wagner 1985 O2 reference EOS (CoolProp 8.0), 20 C | AXIOM |
| C-532 | Life support | atmospheric pressure for free litres = 1.01325 bar | electrical A | AXIOM |
| C-537 | Life support | CO2 generation per person = 0.25 L/min | electrical A | AXIOM |
| C-538 | Life support | occupant volume each = 0.1 m3 | electrical A | AXIOM |
| C-553 | Life support | heat balance: ambient = 45 | electrical A (owner or ASSUMED) | AXIOM |
| C-554 | Life support | heat balance: casualty heat each = 100 | electrical A (owner or ASSUMED) | AXIOM |
| C-555 | Life support | heat balance: electronics in cell = 200 | electrical A (owner or ASSUMED) | AXIOM |
| C-556 | Life support | heat balance: solar irradiance = 800 | electrical A (owner or ASSUMED) | AXIOM |
| C-557 | Life support | heat balance: shading factor (cage over the roof) = 0.5 | electrical A (owner or ASSUMED) | AXIOM |
| C-558 | Life support | heat balance: liner k = 0.4 | electrical A (owner or ASSUMED) | AXIOM |
| C-559 | Life support | heat balance: inside film h_i = 8 | electrical A (owner or ASSUMED) | AXIOM |
| C-560 | Life support | heat balance: outside film h_o = 20 | electrical A (owner or ASSUMED) | AXIOM |
| C-561 | Life support | heat balance: roof solar absorptance = 0.9 | electrical A (owner or ASSUMED) | AXIOM |
| C-569 | Comms | fibre attenuation / connectors / splices = 0.35 dB/km (4x0.5, 2x0.3 dB) | electrical A | AXIOM |
| C-570 | Comms | Tx power / Rx sensitivity = 0 dBm (-24 dBm) | electrical A | AXIOM |
| C-575 | Threat warning | FPV closing speed = 30 m/s | doc 13 sec. 4 / mast A | AXIOM |
| C-576 | Threat warning | confirmation + state change = 1.5 s | doc 13 sec. 4 (1 s + 0.5 s) | AXIOM |
| C-577 | Threat warning | smoke bloom time = 2 s (to 4 s) | doc 13 sec. 4 | AXIOM |
| C-587 | Overwatch mast | mast stroke = 4 m | mast A | AXIOM |
| C-588 | Overwatch mast | mast-up operating wind (gust factor 1.5) = 15 m/s | mast A | AXIOM |
| C-589 | Overwatch mast | Fischer26E-LE gimbal data (mass, area, optics) = 1.5 kg etc. | mast A | AXIOM |
| C-590 | Overwatch mast | Johnson pixels detect / recognise = 2 px (6 px) | mast A | AXIOM |
| C-591 | Overwatch mast | stub post length (capsule roof -> cage roof) = 0.5 m | mast A (V3 owner decision) | AXIOM |
| C-592 | Overwatch mast | mast base / tip OD (V4 owner decision) = 100 mm (tip 60 mm) | mast A | AXIOM |
| C-593 | Overwatch mast | gust tip slope limit (lower bound) = 25 mrad | mast A (V4 owner requirement) | AXIOM |
| C-618 | Overwatch mast | gimbal stabilisation requirement: residual LOS jitter = 0.1 mrad (base motion <= 2 Hz) | mast A (V3 owner decision) | AXIOM |
| C-652 | Overwatch mast | mast raise time (REQUIREMENT on the drive, not measured) = 10 s | mast A (V4 owner decision) | AXIOM |
| C-656 | Winch and tow | bog drag coefficient = 0.6 x W | structural A | AXIOM |
| C-663 | Transport | 20 ft container door W x H = 2.34 m (x 2.280 m) | ISO 668 via electrical A | AXIOM |
| C-678 | Capsule stiffeners | stiffener utilisation limit / roof-field utilisation limit = 0.8 (roof field 0.5) | structural A (V4 owner rules) | AXIOM |
| C-679 | Capsule stiffeners | stiffener catalogue: web h 40-200 mm step 5, t 4-10 mm, flange 30-100 mm, h/t <= 30, outstand <= 9 eps = 30 | structural A | AXIOM |
| C-681 | Capsule stiffeners | roof stiffener count from the blast decision (V5 FOLLOW-UP option iii) = 7 | params.roof_stiff_n_blast | AXIOM |
| C-708 | Capsule stiffeners | L stiffener proportion limits k_flange / k_web (DNV-RP-C201 type, approximate) = 0.4 sqrt(E/fy) (web 1.35) | structural A (V4b owner rule) | AXIOM |
| C-709 | Capsule stiffeners | tripping bracket spacing limit = 0.8 m | params.tripping_spacing_max_m (V4b owner rule) | AXIOM |
| C-727 | Battery packaging | pack-level volumetric energy density lower bound = 160 Wh/L | params.pack_wh_per_l_min (ASSUMED) | AXIOM |
| C-778 | Mobility | V5 nominal ground-pressure margin target (baseline) = 0.08 | params.gp_margin_target (V5 owner) | AXIOM |
| C-782 | Genset variant | variant genset mass / rating / x = 265 kg (17.9 kW at x = +1.961 m) | params.variant_\* (V5 owner: catalogue 18 kW DC class) | AXIOM |
| C-806 | Front module | S355 allowable fy/1.5 ; 6082-T6 HAZ ; utilisation limit = 236.67 MPa (115 MPa Al HAZ; util <= 0.8) | owner (V5) | AXIOM |
| C-835 | Front module | front-module deck plate (V5 FOLLOW-UP owner) = 6 mm 6082-T6 | params.fm_deck_t_mm | AXIOM |
| C-842 | Front module | winch cradle geometry: feet s_x / y_f, rope height above the cradle top, bolt rows above the deck = 0.13 m (y_f 0.2 m, h 0.115 m, bolts at +0.05 / +0.14 m) | structural front_module.winch_cradle.rules (ASSUMED, CAD OPEN) | AXIOM |
| C-865 | Front module | winch rope procedure limit (FM-ICD-032): rail cases under the line pull at 0 / +-this angle = 25 deg | owner (V5 MASS RECOVERY: rails checked at the procedure limit; cradle itself at 0 / +-30 deg) | AXIOM |
| C-885 | Front module | weld f_u / beta_w / gamma_M2 (S355, EN 1993-1-8 Table 4.1) = 470 MPa (beta_w 0.9, gamma_M2 1.25) | EN 10025-2 / EN 1993-1-8 | AXIOM |
| C-905 | Winch and tow | towing procedure limit: tow line <= this angle off the vehicle axis (front tow eyes at the rail tips) = 10 deg | owner (V5 MASS RECOVERY) | AXIOM |
| C-922 | Transport | V5 CAD positions: genset x / fuel tank x, y / fibre bobbin x = 1.961 m (fuel +1.461 / +0.095 m, bobbin -0.781 m) | cad/README.md V5 section 5 | AXIOM |
| C-942 | Comms | G.657.A2 minimum bend radius / design margin = 7.5 mm (x 4) | ITU-T G.657 | AXIOM |
| C-943 | Comms | fibre proof test = 100 kpsi | G.652/G.657 fibre screening (>= 0.69 GPa) | AXIOM |
| C-947 | Comms | fibre unwinding tension at 4.17 m/s (stationary bobbin, end pay-off) = 0.5 N (upper bound) | owner (V5 FOLLOW-UP), ASSUMED: to be confirmed by test | AXIOM |
| C-952 | Blast SDOF | 155 mm HE TNT equivalent = 6.6 kg TNT (ASSUMED) | owner (V5); FPV 1.5 kg, cage case 0.5 kg | AXIOM |
| C-969 | Blast SDOF | Wang et al. 2022 Table 4 measured / Tables 5,7,9,11 KG peak incident overpressure (16 pairs, Semtex 10-SE 0.1-0.4 kg at 2-5 m) = 44.1 kPa (first pair; KG 37.6 kPa) | Wang et al., "Experimental and Empirical Study for Prediction of Blast Loads", Applied Sciences 2022, 12(5), 2691, https://www.mdpi.com/2076-3417/12/5/2691 | AXIOM |
| C-1334 | Blast SDOF | heavy-damage / no-breach threshold, steel plates (PDC-TR 06-08 / UFC 3-340-02 categories, APPROXIMATE) = 12 deg support rotation (no ductility limit set) | owner (V5 FINAL MODEL) | AXIOM |
| C-1335 | Blast SDOF | heavy-damage / no-breach threshold, stiffeners (PDC-TR 06-08 heavy damage, compact steel members, APPROXIMATE, to be verified) = 12 ductility (theta <= 10 deg) | coordinator decision (V5 FINAL MODEL) | AXIOM |
| C-1336 | Blast SDOF | moderate-damage limits, plates / stiffeners = 6 deg plates (mu <= 10); stiffeners mu <= 3, theta <= 3 deg | blast_sdof A (owner values) | AXIOM |
| C-1442 | Mobility | design rule: width grid start / step, contact step, L/C limit, MMP limit (FM-SYS-012) = 0.43 m (step 0.01 m to (OAW max - gap) / 2; contact step 0.05 m; L/C <= 1.8; MMP <= 50 kPa) | owner task (RE-BASELINE) | AXIOM |
| C-1493 | Genset and fuel | genset specific mass (anchored on the ASSUMED 20 kW / 190 kg set), rating step and start = 9.5 kg/kW (step 0.5 kW from 20 kW) | params (RE-BASELINE, ASSUMED linear) | AXIOM |
| C-1504 | Battery packaging | added cells EVE LF125 (125 Ah) / LF160 (160 Ah) = 125 Ah (LF125 200.7 x 33.25 x 172.0 mm, 2.39 kg; LF160 173.9 x 53.9 x 153.5 mm, 3.0 kg) | https://evlithium.com/LiFePO4-Battery/eve-lf125-125ah-lifepo4-battery-cell.html ; https://new.lifepo4.com.au/?p=5298 | AXIOM |
| C-1507 | Suspension | press-on tyre capacity (Camso 14x5x10, 25 km/h, lower of load / steering wheel) = 795 kg per 127 mm width | https://admin.bigtyres.co.uk/media/landingpages/documents/camso_presson_tyre_databook.pdf | AXIOM |
| C-1518 | Stability | stability requirement: side slope / grade (MIL-DTL-62013E(AT) para 3.5.15, ASSUMED applicable) = 0.3 (grade 0.6) | MIL-DTL-62013E(AT) para 3.5.15 (US Army, M548A1/M730A1 full-tracked carriers): 60 % grade, 30 % side slope; https://combatassaulttacticalvehiclestra.emilspec.com/MIL-DTL-62013/page11.html (ASSUMED applicable; operating requirements, used here as static tipping requirements) | AXIOM |

## 34 Open items and limitations

The proofs below cover the package as shipped; they do not cover the defects found afterwards:

**Known structural defects shipped in V5 (found after the last closed model state; NOT fixed in this package).** A further pass found the defects below and designed fixes, but the fixes add about 51 kg of gross mass, and at that mass no suspension station meets the station rules; it was stopped and is not part of V5. These three items must be closed before any build:

- **D1 Hull end plates under the knee-box ends.** Each knee-box end delivers up to 17.8 kN m, 46 kN lateral and 34 kN vertical into the 6 mm end plates, which this package treats as rigid supports. Checked by plane-stress FE in the stopped pass, the bare 6 mm front end plate FAILS as that support. Fixes sized there (not in this package): front top chord 140 x 10 mm and keel gussets 150 x 6 mm front and rear, utilisation 0.796 / 0.787; a conservative bound model of the same plates still fails (about 9.9).
- **D2 Capsule shear mounts, hull side.** The four M24 10.9 capsule mount bolts are checked (doc 02 section 6), but their seats, blocks and bulkheads in the floor pan are not designed in this package. A design sized in the stopped pass (120 x 120 x 15 seats, 30 mm tapped blocks, 8 mm bulkheads) reached utilisation 0.790 with 108 kN uplift per mount; it turns the four pads into a defined stiff path from the pan into the capsule, which the blast model does not assess.
- **D3 Front tow-eye rail bolt pattern.** Only 1 of the 6 bolts per front rail lands on the front end plate (outer column outboard of the plate edge; inner column bottom row below the V edge and top row above the pan top). The rail-to-hull joint as drawn cannot carry the towing load. A fix sized in the stopped pass (20 mm flange, 2 x M20 10.9 into a tapped block in the knee-box front end cell, utilisation 0.70) is not in this package.

Also open from the same pass: the pan weld schedule (31 welds, ISO 5817 B, EN 1090-2 EXC3 ASSUMED) is not in this package; the 265 kg genset variant is now LIGHTER than the 28.5 kW baseline genset (270.8 kg), so it no longer represents the heaviest credible genset; the suspension station sits at the edge of the rules (one compliant key, alpha at the grid edge) with no gross-mass headroom shown, so any mass added by D1 to D3 re-opens the suspension design (a larger coil-over class or mass recovery is the likely route).



1. **Freshness.** The tables of this document are generated from the last recorded run of `proofs.py`. When the model changes, `proofs.py` must be re-run and this document regenerated; the freshness check at the top states whether that was done.
2. **Hull hard points (D-49).** The hull hard points pass the FE check in the current `plate_fe.json`; they are not tested.
3. **Spring fatigue** is not proven; the spring stress rule is static at full bump (doc 10 spring fatigue test).
4. **Suspension clearance model.** The 2D clearance model is not re-implemented in `proofs.py`; its minima are checked as design-rule checks only.
5. **Blast.** The SDOF screening is a model, not a test, and does not predict cracking of the armour steel or the effect of the warhead's own fragments (doc 17).
6. **Stability** is static, and its requirement source is ASSUMED applicable.
7. **Field performance.** No claim in this document is a test result. No test has been run.
