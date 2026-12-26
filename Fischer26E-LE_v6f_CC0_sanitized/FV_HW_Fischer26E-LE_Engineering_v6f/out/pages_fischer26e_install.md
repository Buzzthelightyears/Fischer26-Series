<a id="fischer26e-install"></a>
<!-- page: /chapters/fischer26e-installation.html | slug: fischer26e-installation -->

```yaml
id: "F.E-INSTALL"
title: Fischer 26E — Powertrain and Pack Installation
cluster: FISCHER26
source: /chapters/fischer26e-installation.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.1"]
related: ["F.E-PROP", "F.M-SD", "F.B"]
influences: ["F.E-ENV", "F.E-SYS", "F.E-MASS", "F.E-REC"]
status: reference
trl: 2
```

## Fischer 26E — Powertrain and Pack Installation

*Source page:* `/chapters/fischer26e-installation.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-INSTALL

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The pusher installation at the motor bulkhead, the ESC in its ram duct, the outrunner in the pod's wake, the pack's hot-day self-heating, the 12S18P block with its interconnect and crash keel, the catapult-shoe path, the tool-free pack swap and the high-current bus — for the 26E ISR mapper. Re-baselined on the 61.6 kg aircraft and the R-PD-MOTOR motor. Computed by `fischer26e_install.py`; this page is generated from it. `fischer26e_prop.py` was found: its propeller, rpm band, thrust, torque, bus currents and its motor and ESC LOSS models are used (A-46: prop owns the losses, this module the heat path).

> **KEY TAKEAWAY:** On the re-baselined aircraft the motor group is **2.301 kg** — the R-PD-MOTOR motor 1.572 kg, the 32 in prop, a 0.208 kg mount and a 150 g ESC sink and duct — against layer 1's 2.300 kg row (+0.001), and the exported `MOTOR_GROUP_MASS` is now exactly its `ITEMS` sum (A-7). The 12S18P module builds to **15.396 kg** (cell fraction 0.870 against layer 1's 0.870): each 18P group is a 8 × 3 rectangle, and the 25% resistance rule needs 0.15 mm nickel, 0.638 kg of interconnect. The bus from the pack (forward, R-PD-CG) to the ESC is 2.52 m per conductor: AWG 4, **1.092 kg**, 51% of layer 1's whole harness row. Thermally, **the ESC heatsink as first drawn does not work**: 8 fins of 12 mm put the junction at 232 °C on the hot-field climb against a 110 °C policy limit; re-sized on prop's ESC loss (124.8 W, +22% on rev 2's flat-η figure) the sink (13 fins × 30 mm on a 47 mm base, 122 g) holds 110 °C there at the 81 A climb current, and no flight case's own operating point needs an ESC derate on the sized sink; on this module's motor model the hot-field climb needs a torque-current limit of **79.2 A** of the 82.3 A rating (winding governs; RoC at the field 1.77 → 1.63 m/s); on layer 1's bookkeeping the hot day then holds **1.477 h** (0.0247 h for the limit), **missing** the 1.5 h requirement by -0.023 h — the +35 K day alone costs 0.100 h against the ISA 1.602 h. Structurally, the mount is sized by a blade, not by flight loads: one blade departing at 2,957 rpm is 1,408 N rotating, 12× the 6.81 g vertical case; the unfolded 32 in propeller sits **110 mm below the turret** at full airbag stroke, so the recovery sequence must fold it first (R-INSTALL-1); the pack's crash retention (2.04 kN) is now `lam`'s keel and frames on one load set, and this module's mounting row is lam's keel (206 g, imported) plus 173 g of hardware. None of these deltas is adopted here — `mass` composes them.

### 1. The pusher installation

Motor 1.57 kg on four 8 mm 6061-T6 standoffs behind a 160 mm sandwich bulkhead at x 2.76 m; propeller 32 in from prop (BEMT selection), plane at x 2.851 m. Rotating-group inertia 12.04 g m²; gyroscopic moment 3.54 Nm at a stated 1.0 rad/s pitch rate (`dyn` owns the rate).

| Load at the bolt pattern (ultimate) | value |
|---|---:|
| vertical, 6.81 g on 1.816 kg | 121 N |
| axial (thrust ×1.5 or 13.5 g crash, not simultaneous) | 240 N |
| bending, inertia + gyro | 13.91 Nm |
| torque ×1.5 | 14.44 Nm |
| **one blade out at 2,957 rpm, ×1.5** | **1,408 N, 127.8 Nm** |

| Check | result | margin |
|---|---|---:|
| 4 × M5 A4-70, flight case | interaction 0.080 | +11.52 |
| 4 × M5 A4-70, blade-out | interaction 0.503 | +0.99 |
| standoffs, blade-out bending | 175 MPa vs 210 | +0.20 |
| bulkhead face, blade-out | 30.2 MPa vs 119 | +2.9 |
| mount axial / rocking mode | 265 / 142 Hz vs 192 | FAILED |

Mount total 0.208 kg against layer 1's 0.207 kg (+0.001); motor group (ESC sink and duct included) 2.301 kg against the 2.300 kg row. Tip-to-boom clearance 393 mm; at airbag contact the unfolded tip is +217 mm from the ground, at full stroke -110 mm from it and the folded prop (96 mm stowed radius) clears by 201 mm.

### 2. Cooling

**ESC.** One loss model for the package (A-46): prop.esc_loss (the package's ESC loss model). At the bounding 81 A (the highest WOT bus current anywhere) at the hot field it is 124.8 W, against rev 2's 102.5 W on layer 1's flat η 0.97. Plate-fin sink in a ram duct at 0.50× free stream; laminar plate Nusselt (Incropera 7.30), straight-fin efficiency, uniform-wall exchanger. Re-sized on it: **13 fins × 30 mm on a 85 × 47 mm base, 122 g** (widened past the 45 mm ESC footprint), then re-run at the bounding current and at each case's own operating point:

| Case | T_amb °C | V_duct m/s | h W/m²K | air rise K | T_j °C | | I allowed A | I at the point A | T_j at the point °C |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| design climb top, 3,700 m ISA | -9.1 | 10.02 | 33.9 | 14.4 | **61** | met | 81 | 78.0 | 56.3 |
| hot field, 500 m ISA+35 | 46.8 | 9.04 | 38.7 | 13.0 | **110** | met | 81 | 72.2 | 97.9 |
| mountain corner, 4,700 m ISA+35 | 19.4 | 11.26 | 33.4 | 16.1 | **92** | met | 81 | 75.0 | 82.1 |
| 4,700 m at +50 C (the brief's corner) | 50.0 | 11.84 | 34.0 | 17.0 | **122** | FAILED | 73 | 67.1 | 101.4 |
| static on the rail, +50 C at sea level | 50.0 | 2.92 | 22.7 | 38.1 | **160** | FAILED | 57 | 75.8 | 147.2 |

From a +50 °C soak on the rail the junction reaches 110 °C after 170 s at full power against a 5 s run-up.

**Motor — the package's one winding model (A-46).** prop's losses (prop (R-PD-MOTOR solved); Rm 32.1 mΩ at 20 °C) with the copper at this network's temperature on the motor's torque current, a 81.6 mm bell (the U11's length scaled with torque); convection on the 106 mm bell from the axial plate correlation in the pod's near wake (60% of free stream, stated) plus the disc inflow, combined with the rotating-cylinder correlation (Kays & Bjorklund); winding-to-bell **0.035 K/W anchored on the motor's rating** (the 82.3 A continuous rating = 110 °C at 25 °C on the bench, prop's anchor statement) instead of rev 2's assumed 0.25. Each case on prop's WOT equilibrium at that case. Limit 150 °C.

| Case | T_amb °C | I_motor A | rpm | V_cool m/s | loss W | T_wind °C | prop's copper for its losses | | I allowed A |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| design climb top, 3,700 m ISA | -9.1 | 82 | 2,810 | 22.7 | 344 | **103** | 67 | met | 82 |
| hot field, 500 m ISA+35 | 46.8 | 82 | 2,545 | 20.5 | 384 | **159** | 129 | FAILED | 79 |
| mountain corner, 4,700 m ISA+35 | 19.4 | 74 | 3,020 | 24.7 | 312 | **128** | 98 | met | 81 |
| 4,700 m at +50 C (the brief's corner) | 50.0 | 67 | 3,038 | 25.2 | 274 | **147** | 122 | met | 68 |
| static on the rail, +50 C at sea level | 50.0 | 82 | 2,673 | 11.7 | 393 | **165** | 195 | FAILED | 77 |

prop's column is no longer a second thermal model: it is the copper temperature prop evaluates its own equilibria at (up to 37 K from this model; prop ignores the pod wake). The verdict is this module's; R-INSTALL-6 measures it. On a +50 °C rail the winding reaches its limit 94 s after a soak (120 J/K node, assumed).

**The hot-field climb.** Solved on prop's WOT points every 400 m from 500 m at ISA+35 to station: the hot-field climb needs a torque-current limit of **79.2 A** of the 82.3 A rating (winding governs; RoC at the field 1.77 → 1.63 m/s); on layer 1's bookkeeping the hot day then holds **1.477 h** (0.0247 h for the limit), **missing** the 1.5 h requirement by -0.023 h — the +35 K day alone costs 0.100 h against the ISA 1.602 h.

**Pack.** 103.6 W at the climb current (4.51 A per cell) and 13.4 W at cruise on 15.74 mΩ; heat capacity 14.7 kJ/K; the climb adds 12.5 K adiabatic, so a +50 °C field puts the pack at 59.2 °C at the top of the climb against a 60 °C cell limit that is itself unpublished. Convective path UA 0.777 W/K — **`env`'s adopted value** (foam plus the enclosure's film), cited here as a snapshot because `env` imports this module; this module's rev-2 foam-only 1.864 W/K is superseded (A-52). `env` owns the thickness, the conductance and the heater.

### 3. The pack as a structure

12S18P = 216 cells in 8 × 14 × 2 layers, 316 × 181 × 153 mm, each 18P group 8 × 3 (NO exact tiling — FAILED). Nickel collectors (0.15 mm) and copper bridges (0.2 mm) sized to a stated rule — interconnect ≤ 25% of the cell resistance — give 1.91 mΩ; the ESC sees 20.53 mΩ and 1.67 V of sag at 81 A.

| Module row | kg | basis |
|---|---:|---|
| cells | 13.392 | layer 1, cell-by-cell |
| cell holders, 4 printed plates | 0.674 | geometry, PA-CF |
| nickel collectors + copper bridges + leads | 0.638 | geometry, resistance rule |
| BMS board + contactor + balance harness | 0.160 | class figure |
| enclosure, 2-ply carbon | 0.240 | geometry |
| foam insulation (env's adopted thickness) | 0.047 | geometry at 5 mm (env, CITED) |
| heater film (env sizes the power) | 0.080 | class figure kg/m^2 |
| potting, adhesive, fasteners | 0.150 | ASSUMED |
| main connector, pack half | 0.015 | class figure |
| **module** | **15.396** | cell fraction 0.870; layer 1 15.395 at 0.870 |

**Retention (A-8/A-9).** One owner per part on one load set: `lam` lays the keel, its floor and the two retention frames on `loft`'s stations, sized on the 2,038 N USAR.561 forward crash, the down case and the 5,331 N catapult shoe at the corner-peak rail load factor. This module imports the keel (206 g; lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe) and carries only the hardware — rails, straps, latches, **173 g** (`M_PACK_HARDWARE`). The mounting row it publishes, `PACK_STRUCT_MASS`, is keel plus hardware; the retention frames (166 g) are inside `lam.M_POD_LAM` and never in this row.

| Pack mounting row | g | basis |
|---|---:|---|
| crash keel + floor — lam's laminate, imported | 206 | lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe |
| pack rails, 2 x aluminium angle | 73 | geometry |
| straps + buckles | 60 | class figure |
| hatch latches | 40 | class figure |
| ring frames, fwd + aft — lam's, in lam.M_POD_LAM (0 here) | 0 | rev 3: owned by lam (A-9) |
| **total** | **379** | layer 1 row 379 g (+0) |

Swap through a starboard hatch (336 × 173 mm, 21% of the pod circumference — R-INSTALL-9) with an XT90-S class connector (90 A, 0.5 mΩ, 1.9 J pre-charge):

| Step | s |
|---|---:|
| open the starboard hatch (2 quarter-turn latches) | 15 |
| release two straps | 15 |
| disconnect BMS/telemetry connector | 10 |
| disconnect main connector (anti-spark) | 10 |
| slide the pack out on its rails | 20 |
| slide the fresh pack in to the stop | 25 |
| connect main, connect BMS, BMS self-test | 30 |
| tension straps, close and latch the hatch | 30 |
| **total (every step assumed)** | **155** vs 180 required |

### 4. High-current bus

5.04 m round trip from the pack's aft face to the ESC. Rules: ≤ 40 K rise at 81 A in still pod air at 46.8 °C (Morgan natural convection + radiation), ≤ 1.0% drop.

| AWG | mm² | rise K | drop V | g | |
|---|---:|---:|---:|---:|---|
| 2 | 33.63 | 9.3 | 0.239 | 1666 | met |
| 4 | 21.15 | 16.4 | 0.389 | 1062 | met |
| 6 | 13.30 | 28.7 | 0.644 | 679 | FAILED |
| 8 | 8.37 | 50.2 | 1.095 | 436 | FAILED |
| 10 | 5.26 | 88.3 | 1.942 | 282 | FAILED |
| 12 | 3.31 | 156.1 | 3.654 | 184 | FAILED |
| 14 | 2.08 | 274.5 | 7.384 | 121 | FAILED |

Adopted **AWG 4**: 0.389 V drop, 31.6 W at climb; the rule that stops the next-lighter gauge is the drop rule. Avionics feed AWG 22 for 4.4 A. Bus and feed together are 1.096 kg of the 2.13 kg harness row.

### 5. Installation items for `mass`

| group | item | kg | x m | basis |
|---|---|---:|---:|---|
| motor group | motor | 1.572 | 2.790 | prop (R-PD-MOTOR solved) |
| motor group | propeller, folding | 0.171 | 2.851 | prop (BEMT selection) |
| motor group | mount plate + standoffs + bolts | 0.097 | 2.772 | geometry, blade-out sized |
| motor group | motor bulkhead, sandwich | 0.111 | 2.760 | geometry, frequency sized |
| motor group | ESC | 0.200 | 2.640 | class figure (layer 1) |
| motor group | ESC heatsink + ram duct | 0.150 | 2.640 | geometry, thermal sized |
| pack group | cells | 13.392 | 0.545 | layer 1, cell-by-cell |
| pack group | cell holders, 4 printed plates | 0.674 | 0.545 | geometry, PA-CF |
| pack group | nickel collectors + copper bridges + leads | 0.638 | 0.545 | geometry, resistance rule |
| pack group | BMS board + contactor + balance harness | 0.160 | 0.545 | class figure |
| pack group | enclosure, 2-ply carbon | 0.240 | 0.545 | geometry |
| pack group | foam insulation (env's adopted thickness) | 0.047 | 0.545 | geometry at 5 mm (env, CITED) |
| pack group | heater film (env sizes the power) | 0.080 | 0.545 | class figure kg/m^2 |
| pack group | potting, adhesive, fasteners | 0.150 | 0.545 | ASSUMED |
| pack group | main connector, pack half | 0.015 | 0.545 | class figure |
| pack group | crash keel + floor (lam's, imported) | 0.206 | 0.545 | lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe |
| pack group | pack rails | 0.073 | 0.545 | geometry |
| pack group | straps + buckles | 0.060 | 0.545 | class figure |
| pack group | hatch latches | 0.040 | 0.545 | class figure |
| bus group | HV bus, AWG 4, + ESC-side connector | 1.092 | 1.671 | gauge selected |
| bus group | 12S avionics feed, AWG 22 | 0.004 | 0.638 | gauge selected |

Motor group 2.301 kg (+0.001 against the layer-1 row); pack group 15.775 kg (+0.001: module +0.001, structure +0.000). Adopted together they would take MTOW from 61.573 to 61.575 kg; this module does not adopt them.

### 6. RE-BASELINE 2 convergence

Layer 1 carries this module's v1 build-ups as CITED snapshots; each is re-built here. Tolerance 5%; a difference outside it is a finding.

| Figure | this module | pd snapshot | Δ | verdict | symbol |
|---|---:|---:|---:|---|---|
| motor group, kg (ITEMS sum, A-7) | 2.3010 | 2.2998 | +0.1% | inside | `pd.MOTOR_GROUP_MASS_L3` |
| motor, kg | 1.5723 | 1.5722 | +0.0% | inside | `pd.MOTOR_MASS` |
| propeller, kg | 0.1706 | 0.1702 | +0.2% | inside | `pd.PROP_MASS` |
| mount: plate, standoffs, bolts, bulkhead, kg | 0.2082 | 0.2068 | +0.7% | inside | `pd.MOTOR_MOUNT_MASS` |
| ESC heatsink + ram duct, kg | 0.1499 | 0.1506 | -0.4% | inside | `pd.ESC_HEATSINK_MASS` |
| pack module, kg | 15.3957 | 15.3949 | +0.0% | inside | `pd.PACK_MASS` |
| pack cell fraction | 0.8699 | 0.8699 | -0.0% | inside | `pd.PACK_CELL_FRAC` |
| retention / module mass | 0.0246 | 0.0246 | +0.1% | inside | `pd.STRUCT_PACK_FRAC` |
| pack group, kg (module + retention) | 15.7748 | 15.7736 | +0.0% | inside | `pd.MASS_ITEMS rows` |

### 7. Requirements issued

- R-INSTALL-1  motor braked and blades folded (< 100 rpm) within 2.0 s of the recovery command, before the pilot chute; the unfolded disc sits 110 mm below the turret at full airbag stroke.
- R-INSTALL-2  motor mount modes measured on the pod (tap test): axial and rocking >= 192 Hz (computed 265 / 142 Hz on a plate formula; `flutter`'s GVT list gets them).
- R-INSTALL-3  propeller balanced to G6.3 (ISO 21940-11) after every fold/unfold; residual 2.2 N.
- R-INSTALL-4  one-blade-out: the mount carries 1,408 N rotating for 1.0 s at 2,957 rpm and the ESC cuts on the vibration/current signature within that time — sled or spin-pit test.
- R-INSTALL-5  ESC current limit law on prop's loss model: bus current held at the junction limit 110 C; at the bounding current the worst flight case allows 73 A, and no flight case draws more at its own point; the sink (13 x 30 mm fins) verified in a chamber at +50 C with the duct at 11.8 m/s, and the ESC's loss at 81 A within 10% of 125 W (R-PROP-5).
- R-INSTALL-6  winding temperature at the climb current, +50 C, 20 m/s local flow: <= 150 C steady (THE model 159 C, R_int 0.035 K/W anchored on the rating: measure R_int and the bell path separately); the hot climb is flown at a torque-current limit of 79.2 A (a DERATE) with winding thermistor telemetry; static dwell on the rail <= 47 s at +50 C (half the paper 94 s to the limit) and measured.
- R-INSTALL-7  keel-and-shoe coupon on lam's keel layup: 1,500 cycles at 3554 N (corner-peak rail g), then ultimate 5331 N, no delamination.
- R-INSTALL-8  pack swap timed on the bench: <= 180 s, no tools, sequence as listed (paper: 155 s).
- R-INSTALL-9  the starboard hatch removes 21% of the pod circumference at the pack bay; `loft`/`lam` frame it and show the pod's bending and torsion at that station.
- R-INSTALL-10 pack crash retention proof on lam's keel and retention frames with this file's hardware: 2038 N forward on the module (static sled), no cell displacement, no interconnect rupture; then 6.81 g down and 2.25 g side.
- R-INSTALL-11 hot-day pack: cell surface <= 60 C after a +50 C soak and the max-power climb (paper: 59.2 C adiabatic); the cell's own limit is unpublished (R-PD-CELL).
- R-INSTALL-12 bus and connector: 40 K rise at 81 A for 29 min in the closed pod at +50 C, connector contact resistance <= 0.5 mOhm after 200 mating cycles.

### Calculator listing

```
====================================================================================
FISCHER 26E — LAYER 3: POWERTRAIN AND PACK INSTALLATION (`install`)
====================================================================================
  propulsion sibling `fischer26e_prop.py`: FOUND — its prop, R-PD-MOTOR motor, rpm band, thrust, torque and losses are used

1. THE PUSHER INSTALLATION — motor behind the bulkhead at x 2.79 m, prop plane x 2.851 m
  propeller 32 in (0.813 m), 3 blades, 171 g — from prop (BEMT selection)
  rpm band 2,133 (cruise) .. 2,957 (highest climb point): 1P 35.5..49.3 Hz, 3P 107..148 Hz
  rotating group inertia 12.04 g m^2 (blades 9.39 as uniform rods, bell 2.65 at 60% of the motor — ASSUMED)
  gyroscopic moment at 2,810 rpm and 1.0 rad/s pitch (STATED, `dyn` owns it): 3.54 Nm; at 0.5 rad/s yaw 1.77 Nm
  residual unbalance at G6.3 (ISO 21940-11), 2,957 rpm: 2.17 N
  ONE BLADE OUT at 2,957 rpm: 42 g blade at R_cg 234 mm -> 938 N rotating, x1.5 = 1,408 N — THE mount load case

  hung group 1.816 kg: motor 1.57 + prop 0.171 + plate 0.060 + standoffs 0.014; CG 71 mm aft of the bulkhead
  ultimate loads at the pattern: vertical 6.81 g = 121 N; side 2.25 g = 40 N;
     axial: thrust x1.5 232 N, crash 13.5 g 240 N (not simultaneous; the larger, 240 N, is carried; both compress the standoffs)
     bending 13.91 Nm = inertia 8.59 + gyro 5.32;  torque x1.5 14.44 Nm
  4 x M5 A4-70 on a 60 mm PCD: tension 232 N (16 MPa), shear 151 N (10.6 MPa); interaction 0.080 -> MS +11.52 (fitting factor 1.15 on 450 / 320 MPa) MET
     blade-out: rotating 1,408 N at 91 mm = 127.8 Nm -> bolt tension 2,130 N (150 MPa), shear 472 N; interaction 0.503 -> MS +0.99 MET — GOVERNS
  standoffs, blade-out bending over 25 mm: required d 7.5 mm -> 8 mm 6061-T6, 175 MPa vs 210 -> MS +0.20; 14 g for four
  bulkhead: 160 mm sandwich, 6 mm core, faces 3 plies = 0.90 mm (solid-equivalent 6.2 mm); D 643 Nm
     axial mode of the hung group 265 Hz, rocking 142 Hz vs target 192 Hz = 1.3 x 3P_max -> FAILED: R-INSTALL-2
     the mount is sized by FREQUENCY, not strength: face stress at ultimate 5.8 MPa (flight), 30.2 MPa (blade-out) vs 119 MPa quasi-iso design -> MS +2.9
     mass: faces 54 + core 10 + flange 27 + inserts 20 = 111 g
  mount total 0.208 kg (plate 0.060, standoffs 0.014, bolts 0.024, bulkhead 0.111) vs layer 1's MOTOR_MOUNT_MASS 0.21 kg: +0.001
  motor group 2.301 kg (incl. the ESC heatsink and ram duct sized in section 2) vs the layer-1 row 2.300 kg: +0.001 kg

  CLEARANCES: booms at y +-0.817 m, z 0.13 (ASSUMED at the wing plane): tip-to-boom 393 mm -> MET (25 mm rule)
     ground at airbag CONTACT (pod held 471 mm up, sd): unfolded tip clears by +217 mm -> clears
     ground at FULL STROKE (turret touching): unfolded tip -110 mm -> STRIKES FIRST — the prop must be folded before contact; folded (96 mm stowed radius) +201 mm
     folded blades trail to x 3.26 m; tail at x 3.53 m; the dorsal canopy streams over them
  R-INSTALL-1: the ESC shall brake the motor and the blades shall be folded (rpm sensor < 100 rpm)
     within 2.0 s of the recovery command and BEFORE the pilot chute fires; the unfolded disc is
     110 mm below the turret at full airbag stroke and would take the ground first.

====================================================================================
2. COOLING — the ESC in a ram duct, the outrunner in the wake, the pack's path
====================================================================================
  2a. ESC loss model: prop.esc_loss (the package's ESC loss model) (A-46: ONE model; prop owns the losses, this file the heat path)
      sizing loss at the climb current 81.1 A x 43.2 V (the highest WOT bus current anywhere, taken at the hot field): 124.8 W
      rev 2 sized on layer 1's flat eta_ESC 0.97 (102.5 W, a 55/35/10 split): +22% now; quiescent 5.0 W is the share the devices do not carry
      at cruise 26.1 A: 22.0 W, eta 0.981
      heatsink as first drawn (8 fins x 12 mm, 54 g): T_j 232 C at the hot-field climb -> FAILED by 122 K; SIZED instead:
      heatsink: 85 x 47 mm base 3 mm, 13 fins 30 x 1 mm on 2.8 mm pitch, 122 g Al (the narrowest base, then the lightest fins, that hold T_j at the bounding hot-field case);
      on the 45 mm ESC footprint the largest sink (13 fins x 30 mm) runs the junction at 110.3
      C, +0.3 K over, on prop's loss: the base is WIDENED to 47 mm (2 mm past the footprint, the
      3 mm base spreading it — ASSUMED uniform).
      ram duct 150 mm, 0.50 x free stream (ASSUMED), 28 g; fin envelope up to 16 fins x 30 mm at >= 2.5 mm spacing (ASSUMED)
      junction: 18 devices at 0.7 K/W each -> 39 mK/W; limit 110 C = 150 - 40 K policy
      Nu_L = 0.664 Re^0.5 Pr^1/3 (Incropera 7.30, laminar, Re_L < 5e+05), fin efficiency tanh(mH)/mH,
      T_s = T_in + P / [m_dot c_p (1 - e^-NTU)] (uniform-wall exchanger)
  case                                         T_amb V_duct    Re_L     h eta_f dT_air   T_j         I_ok  I_pt T_j,pt
  design climb top, 3,700 m ISA                 -9.1  10.02  43,114  33.9 0.909   14.4  61.3  MET      81  78.0   56.3
  hot field, 500 m ISA+35                       46.8   9.04  41,206  38.7 0.898   13.0 109.7  MET      81  72.2   97.9
  mountain corner, 4,700 m ISA+35               19.4  11.26  35,401  33.4 0.911   16.1  91.6  MET      81  75.0   82.1
  4,700 m at +50 C (the brief's corner)         50.0  11.84  31,224  34.0 0.909   17.0 121.6  FAILED   73  67.1  101.4
  static on the rail, +50 C at sea level        50.0   2.92  13,891  22.7 0.937   38.1 159.7  FAILED   57  75.8  147.2
      (T in C, V in m/s, h in W/m^2 K, dT_air the duct air rise; T_j at the bounding 81 A, I_ok the bus current the junction limit allows; I_pt / T_j,pt the case's OWN WOT point on prop's chain)
      no ESC derate in flight: every flight case's own point holds the junction (worst 101.4 C);
      the bounding current exceeds I_ok only at '4,700 m at +50 C (the brief's corner)' (73 A
      allowed, 67 A drawn) — the current limit law holds it there, and it never binds on the
      climb
      static on the rail at 50 C: only the prop inflow feeds the duct (2.92 m/s); steady T_j 160 C -> FAILED steady;
      from a soak the junction reaches 110 C after 170 s at full power vs the 5 s run-up before release -> MET
      the entry-length condition L/D_h < 0.05 Re Pr holds in every case, so the plate correlation is the right one

  2b. MOTOR — THE package's winding model (prop (R-PD-MOTOR solved)): losses from prop (rm_at, iron_loss), copper at temperature;
      bell 106 x 81.6 mm, 360 cm^2; h = rss(axial plate, rotating cylinder Nu = 0.133 Re_w^2/3 Pr^1/3, Kays & Bjorklund, Re_w > 8e+03)
      R_int ANCHORED on the rating: 82.3 A on the bench at 24.6 m/s inflow, 3,800 rpm, 25 C -> 110 C winding
      (378 W, total 0.225 K/W, bell path 0.190 at h 146 W/m^2 K) -> R_int 0.035 K/W; rev 2 ASSUMED 0.25 (superseded)
      in flight the motor sits in the pod's near wake at 60% of free stream (ASSUMED) plus the disc inflow v_i
  case                                         T_amb  I A   rpm V_cool  h_ax h_rot  P_cu  P_fe T_bell T_wind  prop         I_ok
  design climb top, 3,700 m ISA                 -9.1   82 2,810   22.7    52    80   289    55     91    103    67  MET      82
  hot field, 500 m ISA+35                       46.8   82 2,545   20.5    59    91   336    48    145    159   129  FAILED   79
  mountain corner, 4,700 m ISA+35               19.4   74 3,020   24.7    51    74   252    60    116    128    98  MET      81
  4,700 m at +50 C (the brief's corner)         50.0   67 3,038   25.2    51    71   213    61    137    147   122  MET      68
  static on the rail, +50 C at sea level        50.0   82 2,673   11.7    46    97   342    51    152    165   195  FAILED   77
      (T in C; each case on prop's WOT equilibrium AT that case; 'prop' is the copper temperature prop evaluates its
       losses at — no longer a thermal verdict; limit 150 C; I the motor (torque) current, I_ok the
       current this model allows at the point's rpm; rating 82.3 A)
      prop's loss-evaluation temperature sits up to 37 K from this model's (rev 2: two thermal
      models 173-228 K apart); prop ignores the pod wake. The verdict is this file's;
      R-INSTALL-6 is the chamber run.
      static on the rail at 50 C: steady 165 C (FAILED steady); from a soak the winding reaches 150 C after 94 s (120 J/K node, ASSUMED) vs the 5 s run-up
      Re_w at climb 167,316 (inside the correlation's band)

  2d. THE HOT-FIELD CLIMB, 500 m ISA+35 to 3,700 m, on prop's WOT points, prop's losses and this file's heat path (A-46)
      h m  T_amb  I_q A  I_bus  T_wind    T_j   governs  I_q lim P_sh kept RoC full RoC lim
      500   46.8   82.3   72.2   158.8   97.9   winding     79.2    94.65%     1.77    1.63
      900   44.1   82.3   73.5   157.9   97.6   winding     79.6    95.32%     1.80    1.68
    1,300   41.6   82.3   74.8   157.0   97.4   winding     79.9    95.91%     1.83    1.73
    1,700   38.9   82.3   76.2   156.2   97.3   winding     80.2    96.44%     1.87    1.77
    2,100   36.4   82.3   77.7   155.5   97.5   winding     80.5    96.91%     1.90    1.82
    2,500   33.8   82.3   79.2   154.9   97.7   winding     80.7    97.30%     1.94    1.86
    2,900   31.1   82.3   80.7   154.4   98.2   winding     80.9    97.63%     1.98    1.91
    3,300   28.6   82.3   82.3   154.0   98.8   winding     81.1    97.90%     2.01    1.95
    3,700   25.9   81.3   82.2   150.2   97.1   winding     81.2    99.89%     2.00    2.00
      (T in C, limits 150 C winding / 110 C junction; I_bus corrected for this model's copper temperature; RoC m/s, prop's BEMT chain)
      CURRENT LIMIT (R-INSTALL-5/-6): the hot climb holds 79.2 A torque current (rating 82.3 A;
      67.8 A bus at the field); RoC at the field 1.77 -> 1.63 m/s; the winding governs.
      on-station on layer 1's bookkeeping (pd.endurance_at, its chain; the climb's shaft power x
      the fraction kept): ISA field 1.602 h; hot day at full rating 1.502 h (climb 1792 Wh, 28.1
      min); hot day DERATED 1.477 h (climb 1825 Wh, 29.8 min): the derate costs 0.0247 h.
      against the requirement 1.50 h (pd.T_ONSTATION_REQ, 'in clear air'): the hot day MISSES it
      by -0.023 h; against the design point 1.575 h (x1.05) OUTSIDE it (-0.098 h). The hot day's
      thinner, hotter air costs 0.100 h before any derate: the 5 % margin is NOT enough to carry
      the +35 K field.

  2c. PACK self-heating (the hot-day interface `env` owns the other side of)
      cells 12S18P, R_cells 13.3 mOhm + interconnect 1.91 mOhm + connector 0.50 = 15.74 mOhm at the pack terminals
  point                                I A per cell C-rate cells W busbar W total W duration adiabatic dT
  max-power climb (81 A)              81.1     4.51   0.70    87.8     15.8   103.6     29 min     12.48 K
  cruise (26.1 A + hotel)             29.1     1.62   0.25    11.3      2.0    13.4     90 min      4.91 K
  cryo cool-down, hotel only           4.4     0.25   0.04     0.3      0.0     0.3     10 min      0.01 K
      heat capacity 14.7 kJ/K (13.39 kg of cells at 1000 J/kg K, ASSUMED, + holders)
      convective path (A-52): UA 0.777 W/K = env.UA_INS_ADOPTED (snapshot), foam + enclosure film — env owns it; this file's rev-2 foam-only k A / t
      1.864 W/K (5 mm, k 0.035, 0.266 m^2) is SUPERSEDED. env not loaded in this run: the snapshot stands
      steady cruise rise 17.2 K over the pod air
      hot field: soaked at 46.8 C, the climb adds 12.5 K adiabatic -> 59.2 C vs the cell's 60 C limit (ASSUMED, R-PD-CELL) -> MET
      then the pod air at 3,700 m ISA+35 is 25.9 C: the pack relaxes toward it with a 5.2 h time constant — the hot day is a climb-start case, not a cruise case
      INTERFACE to `env`: P_pack_climb 103.6 W, P_pack_cruise 13.4 W, UA_PACK 0.78 W/K, C_PACK 14673 J/K, heater film area 0.266 m^2 at 80 g

====================================================================================
3. THE PACK AS A STRUCTURE
====================================================================================
  3a. block: 12S18P = 216 cells vertical on 22.6 mm, 8 across x 14 rows x 2 layers = 316 x 181 x 153 mm (layer 1's two-layer closure)
      each 18P group is 8 x 3 cells (181 x 68 mm), 4 groups per layer — FAILED: no rectangular tiling gives the series count; adjacent groups flipped so the
      series bridge lies in one plane; pack x 0.387..0.703 m centred on X_PACK_C
      interconnect: nickel 0.15 mm collector per group plane, 58 uOhm each (uniform injection, rho L / 3wt); copper bridge 0.2 x 181 mm, 20 uOhm;
      11 hops + layer link 157 + leads 244 uOhm (AWG 4) = 1.91 mOhm = 14% of the cell R (rule 25%) -> MET; 638 g
      climb: 4.51 A per cell (0.70 C) vs the cell's 12 A; bridge loss 133 mW per hop into 18 cans
      pack terminal R 15.74 mOhm; with the bus the ESC sees 20.53 mOhm -> sag 1.67 V at 81 A (3.9%)
      BMS on the top face, contactor + 110 A fuse in the pack (ASSUMED rule 1.33 x I_MAX)

  3b. module mass by geometry (layer 1: 15.395 kg at PACK_CELL_FRAC 0.87)
      cells                                             13.392 kg   layer 1, cell-by-cell
      cell holders, 4 printed plates                     0.674 kg   geometry, PA-CF
      nickel collectors + copper bridges + leads         0.638 kg   geometry, resistance rule
      BMS board + contactor + balance harness            0.160 kg   class figure
      enclosure, 2-ply carbon                            0.240 kg   geometry
      foam insulation (env's adopted thickness)          0.047 kg   geometry at 5 mm (env, CITED)
      heater film (env sizes the power)                  0.080 kg   class figure kg/m^2
      potting, adhesive, fasteners                       0.150 kg   ASSUMED
      main connector, pack half                          0.015 kg   class figure
      PACK MODULE                                       15.396 kg   cell fraction 0.870; delta vs layer 1 +0.001 kg
      layer 1 now carries this module's v1 cell fraction 0.8699 (PACK_CELL_FRAC); re-built on 12S18P the
      overhead is 2.004 kg against layer 1's 2.003 kg (fraction 0.8699): see RE-BASELINE 2 CONVERGENCE; `mass` composes it
      foam 5.0 mm (env's, CITED) + 2-ply wall 0.60 mm = 5.60 mm per side vs layer 1's PACK_WALL_ALLOW 13.0 mm -> fits; env not loaded in this run: the snapshot stands

  3c. retention (rev 3, A-8/A-9): ONE owner per part, ONE load set. `lam` lays the keel, the floor and the two retention
      frames on loft's stations (x 0.482 / 0.848 m) on lam.PACK_LOADS: forward crash 2038 N (sd 4c), down 6.81 g (flight ultimate),
      shoe 5331 N at the corner-peak 5.885 g (sd 4b; this file's sd return 5331 N -> agrees).
      imported: keel + floor 0.206 kg (2 UD plies a cap, 3-ply webs, 485 mm long), shoe fatigue MS +1.2 on lam's caps;
      pack-aft frame 0.088 kg (5 plies, RF 1.28) and the pack-fwd bulkhead: 0.166 kg, INSIDE lam's pod row, not here.
      this file's hardware: rails 73 g, straps 60 g, latches 40 g = 0.173 kg (install.M_PACK_HARDWARE); the rails bear the
      down case into lam's floor, the straps and latches hold the pack against the retention frames — they carry no primary crash load
      R-INSTALL-7: 500 launches x 3 = 1,500 cycles at 3554 N on a keel-and-shoe coupon (lam's layup), no delamination, stiffness within 5%
      pack mounting row: crash keel + floor — lam's laminate, imported 206 g, pack rails, 2 x
      aluminium angle 73 g, straps + buckles 60 g, hatch latches 40 g, ring frames, fwd + aft —
      lam's, in lam.M_POD_LAM (0 here) 0 g
      TOTAL 0.379 kg vs layer 1's row (STRUCT_PACK_FRAC 0.0246 x pack) 0.379 kg: +0.000 kg

  3d. swap: starboard hatch 336 x 173 mm = 21% of the pod circumference at the bay (R-INSTALL-9: `loft`/`lam` frame it)
      open the starboard hatch (2 quarter-turn latches)          15 s
      release two straps                                         15 s
      disconnect BMS/telemetry connector                         10 s
      disconnect main connector (anti-spark)                     10 s
      slide the pack out on its rails                            20 s
      slide the fresh pack in to the stop                        25 s
      connect main, connect BMS, BMS self-test                   30 s
      tension straps, close and latch the hatch                  30 s
      sequence total (every step ASSUMED)                       155 s vs 180 s required -> MET; R-INSTALL-8 times it on the bench, no tools
      main connector XT90-S class: 90 A rating vs 81 A (1.11x, MET), 0.5 mOhm -> 3.3 W at climb; anti-spark absorbs 1.9 J (1500 uF at 50.4 V)

====================================================================================
4. HIGH-CURRENT BUS AND HARNESS
====================================================================================
  pack aft face x 0.703 -> ESC x 2.64 m: 2.52 m per conductor (x1.25 routing + 0.10 m loop), 5.04 m round trip
  rules: rise <= 40 K at 81 A in still pod air at 46.8 C (the hot field), drop <= 1.0% of 43.2 V = 0.43 V round trip
  natural convection: Morgan Nu = C Ra^n on the wire OD + radiation at eps 0.9; silicone wall 0.5 mm + 8% d (ASSUMED)
    AWG   mm^2  OD mm   W/m     h  rise K   mOhm  drop V     kg
      2  33.63   8.59   3.8  15.3     9.3   2.94   0.239  1.666   MET
      4  21.15   7.02   6.3  17.3    16.4   4.80   0.389  1.062   MET
      6  13.30   5.77  10.4  19.9    28.7   7.94   0.644  0.679   FAILED
      8   8.37   4.79  17.6  23.3    50.2  13.50   1.095  0.436   FAILED
     10   5.26   4.00  31.2  28.2    88.3  23.93   1.942  0.282   FAILED
     12   3.31   3.38  58.8  35.5   156.1  45.04   3.654  0.184   FAILED
     14   2.08   2.89 118.8  47.7   274.5  91.01   7.384  0.121   FAILED
  ADOPTED AWG 4: 21.15 mm^2, drop 0.389 V (0.90%), 31.6 W at climb, 3.3 W at cruise; 1062 g of wire
  the rule that stops the next-lighter gauge: drop; both rules are stated and either can be moved
  12S feed to the avionics DC/DC at x 0.89: 3.1 A steady, 4.4 A with the cryocooler cooling down, -0.53 m per conductor -> AWG 22, rise 8.4 K, drop -0.283 V, -6 g
  bus mass 1.092 kg + avionics feed 0.004 kg = 1.096 kg of layer 1's 2.13 kg harness row — `sys` builds the rest of the loom on this
  the ESC sees 20.53 mOhm behind its terminals (cells 13.3 + interconnect 1.91 + connector 0.50 + bus 4.80)

====================================================================================
5. INSTALLATION ITEMS — what `mass` composes, against the layer-1 rows
====================================================================================
  motor_group  (layer 1 row: motor + ESC + propeller + mount)
     motor                                            1.572 kg  x  2.790   prop (R-PD-MOTOR solved)
     propeller, folding                               0.171 kg  x  2.851   prop (BEMT selection)
     mount plate + standoffs + bolts                  0.097 kg  x  2.772   geometry, blade-out sized
     motor bulkhead, sandwich                         0.111 kg  x  2.760   geometry, frequency sized
     ESC                                              0.200 kg  x  2.640   class figure (layer 1)
     ESC heatsink + ram duct                          0.150 kg  x  2.640   geometry, thermal sized
     group                                            2.301 kg  x  2.769
  pack_group  (layer 1 row: battery pack, as built + pack mounting + crash retention)
     cells                                           13.392 kg  x  0.545   layer 1, cell-by-cell
     cell holders, 4 printed plates                   0.674 kg  x  0.545   geometry, PA-CF
     nickel collectors + copper bridges + leads       0.638 kg  x  0.545   geometry, resistance rule
     BMS board + contactor + balance harness          0.160 kg  x  0.545   class figure
     enclosure, 2-ply carbon                          0.240 kg  x  0.545   geometry
     foam insulation (env's adopted thickness)        0.047 kg  x  0.545   geometry at 5 mm (env, CITED)
     heater film (env sizes the power)                0.080 kg  x  0.545   class figure kg/m^2
     potting, adhesive, fasteners                     0.150 kg  x  0.545   ASSUMED
     main connector, pack half                        0.015 kg  x  0.545   class figure
     crash keel + floor (lam's, imported)             0.206 kg  x  0.545   lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe
     pack rails                                       0.073 kg  x  0.545   geometry
     straps + buckles                                 0.060 kg  x  0.545   class figure
     hatch latches                                    0.040 kg  x  0.545   class figure
     group                                           15.775 kg  x  0.545
  bus_group  (layer 1 row: harness (partial))
     HV bus, AWG 4, + ESC-side connector              1.092 kg  x  1.671   gauge selected
     12S avionics feed, AWG 22                        0.004 kg  x  0.638   gauge selected
     group                                            1.096 kg  x  1.667
  motor group 2.301 kg at x 2.769 vs layer 1 2.300 kg at x 2.770: +0.001 kg
  pack group 15.775 kg at x 0.545 vs layer 1 15.774 kg at x 0.545: +0.001 kg (module +0.001, structure +0.000)
  bus 1.096 kg of the 2.13 kg harness row (`sys` owns the row)
  if `mass` adopted both groups as built: MTOW 61.573 -> 61.575 kg (+0.002); NOT adopted here — MTOW stays layer 1's

====================================================================================
6. REQUIREMENTS THIS MODULE ISSUES (tests and other modules' work; not computed margins)
====================================================================================
  R-INSTALL-1 motor braked and blades folded (< 100 rpm) within 2.0 s of the recovery command,
               before the pilot chute; the unfolded disc sits 110 mm below the turret at full
               airbag stroke.
  R-INSTALL-2 motor mount modes measured on the pod (tap test): axial and rocking >= 192 Hz
               (computed 265 / 142 Hz on a plate formula; `flutter`'s GVT list gets them).
  R-INSTALL-3 propeller balanced to G6.3 (ISO 21940-11) after every fold/unfold; residual 2.2 N.
  R-INSTALL-4 one-blade-out: the mount carries 1,408 N rotating for 1.0 s at 2,957 rpm and the
               ESC cuts on the vibration/current signature within that time — sled or spin-pit
               test.
  R-INSTALL-5 ESC current limit law on prop's loss model: bus current held at the junction limit
               110 C; at the bounding current the worst flight case allows 73 A, and no flight
               case draws more at its own point; the sink (13 x 30 mm fins) verified in a
               chamber at +50 C with the duct at 11.8 m/s, and the ESC's loss at 81 A within 10%
               of 125 W (R-PROP-5).
  R-INSTALL-6 winding temperature at the climb current, +50 C, 20 m/s local flow: <= 150 C
               steady (THE model 159 C, R_int 0.035 K/W anchored on the rating: measure R_int
               and the bell path separately); the hot climb is flown at a torque-current limit
               of 79.2 A (a DERATE) with winding thermistor telemetry; static dwell on the rail
               <= 47 s at +50 C (half the paper 94 s to the limit) and measured.
  R-INSTALL-7 keel-and-shoe coupon on lam's keel layup: 1,500 cycles at 3554 N (corner-peak rail
               g), then ultimate 5331 N, no delamination.
  R-INSTALL-8 pack swap timed on the bench: <= 180 s, no tools, sequence as listed (paper: 155
               s).
  R-INSTALL-9 the starboard hatch removes 21% of the pod circumference at the pack bay;
               `loft`/`lam` frame it and show the pod's bending and torsion at that station.
  R-INSTALL-10 pack crash retention proof on lam's keel and retention frames with this file's
               hardware: 2038 N forward on the module (static sled), no cell displacement, no
               interconnect rupture; then 6.81 g down and 2.25 g side.
  R-INSTALL-11 hot-day pack: cell surface <= 60 C after a +50 C soak and the max-power climb
               (paper: 59.2 C adiabatic); the cell's own limit is unpublished (R-PD-CELL).
  R-INSTALL-12 bus and connector: 40 K rise at 81 A for 29 min in the closed pod at +50 C,
               connector contact resistance <= 0.5 mOhm after 200 mating cycles.

====================================================================================
RE-BASELINE 2 CONVERGENCE — this module on the new aircraft vs the snapshot layer 1 carries
====================================================================================
  aircraft 61.57 kg, 12S18P (15.39 kg pack row); motor from prop (R-PD-MOTOR solved); tolerance 5%
  figure                                         this module pd snapshot    delta  verdict  (pd symbol)
  motor group, kg (ITEMS sum, A-7)                    2.3010      2.2998    +0.1%  inside   (MOTOR_GROUP_MASS_L3)
  motor, kg                                           1.5723      1.5722    +0.0%  inside   (MOTOR_MASS)
  propeller, kg                                       0.1706      0.1702    +0.2%  inside   (PROP_MASS)
  mount: plate, standoffs, bolts, bulkhead, kg        0.2082      0.2068    +0.7%  inside   (MOTOR_MOUNT_MASS)
  ESC heatsink + ram duct, kg                         0.1499      0.1506    -0.4%  inside   (ESC_HEATSINK_MASS)
  pack module, kg                                    15.3957     15.3949    +0.0%  inside   (PACK_MASS)
  pack cell fraction                                  0.8699      0.8699    -0.0%  inside   (PACK_CELL_FRAC)
  retention / module mass                             0.0246      0.0246    +0.1%  inside   (STRUCT_PACK_FRAC)
  pack group, kg (module + retention)                15.7748     15.7736    +0.0%  inside   (MASS_ITEMS rows)
  every figure is inside its tolerance: layer 1's snapshot of this module holds on the new aircraft

====================================================================================
UPSTREAM FINDING — fischer26e_pd.py
====================================================================================
  * MASS_ITEMS 'motor + ESC + propeller + mount' 2.300 kg -> 2.301 kg (+0.001) at x 2.769: motor
    1.572 kg [prop (R-PD-MOTOR solved)], prop 171 g, mount 0.208, ESC sink + duct 0.150 kg.
    MOTOR_GROUP_MASS now equals its ITEMS sum (A-7).
  * PACK_CELL_FRAC 0.8699 (v1, 12S24P) -> 0.8699 on 12S18P: a 18P group spans the 8-cell width,
    so it is 8 x 3; the 25% resistance rule needs 0.15 mm nickel + 0.2 mm copper = 0.638 kg of
    interconnect. Pack module 15.395 -> 15.396 kg (+0.001).
  * STRUCT_PACK_FRAC 0.0246 -> 0.0246 (mounting row 0.379 kg = lam's keel 0.206 + hardware
    0.173; A-8/A-9 decided: lam owns the laminates on one load set, the retention frames (0.166
    kg) sit in lam's pod row).
  * harness: the high-current bus from the pack (aft face x 0.703, R-PD-CG) to the ESC (x 2.64)
    is 2.52 m per conductor and needs AWG 4 for the 1% drop rule at 81 A: 1.092 kg, 51% of layer
    1's 2.130 kg HARNESS_MASS row (`sys` must re-close it).
  * ESC_MASS 0.20 kg is an 80 A class; the climb bus current is 81.1 A (ABOVE it); fuse 110 A,
    connector 90 A.
  * motor thermal (A-46, one model): the package's network (R_int 0.035 K/W anchored on the
    rating, prop's losses) puts the winding at 159 C at 'hot field, 500 m ISA+35' against 150 C;
    the hot climb needs a torque-current limit of 79.2 A of 82.3 (a derate); on layer 1's
    bookkeeping the hot day holds 1.477 h against the 1.5 h requirement (MISSED):
    T_ONSTATION_REQ carries no temperature, and the 5 % margin is taken at ISA (1.602 h).
    R-PD-MOTOR needs a continuous rating stated at the hot climb.

  selfcheck: 153 assertions passed.

====================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
====================================================================================
  * MOTOR_D 106 mm / U11 bell 40.5 mm scaled in length with the R-PD-MOTOR torque,
    ROTOR_MASS_FRAC 0.60, PCD 60 mm, D_BULKHEAD 160 mm, standoff 25 mm, plate 120 x 3 mm at 35%
    lightening, core 6 mm, flange 20 mm, 3-ply face floor
      the pusher mount geometry; `loft` draws the pod's aft end and the motor is a class figure.
  * Q_PITCH_RATE 1.0 rad/s, Q_YAW_RATE 0.5 rad/s, blade-out dwell 1.0 s, F_SEPARATION 1.3, G6.3
    balance, fold confirmed < 100 rpm in 2 s, 25 mm boom clearance rule, booms at the wing plane
      stated rates and rules for the mount and the recovery sequence; `dyn` supplies the rates,
      `rec` the sequence.
  * E_QI_WET 30 GPa, QI_STRENGTH_FRAC 0.35, core 80 kg/m^3, TAU_BOND 8 MPa, PA holders 1,100
    kg/m^3, pod skin 2 plies, CF fatigue threshold 0.60 at 1e4 cycles
      quasi-iso, bonded-joint and fatigue design values derived from sd's UD allowables by rule
      of thumb; `lam` owns the coupons.
  * 18 devices at 0.7 K/W, junction policy 150 - 40 C, heatsink 85 x 45 x 3 mm, first drawn with
    8 fins 12 x 1 mm, duct velocity 0.50 x free stream, natural-convection floor 5 W/m^2 K,
    board c_p 800 J/kg K, 5 s rail run-up; the 55/35/10 loss split only when prop is absent
      the ESC heat path; the LOSS is prop's model (A-46); every constant is a class figure until
      the chamber run (R-INSTALL-5).
  * WAKE_VELOCITY_FRAC 0.60, rss combination of axial and rotating convection, the rating anchor
    (prop's: I_MAX at the launch inflow = 110 C at 25 C), winding node 120 J/K, uniform-rod
    blade inertia
      the package's motor thermal model (A-46); R_int is derived from the anchor, not assumed
      (R-INSTALL-6).
  * CP_CELL 1,000 J/kg K, T_CELL_MAX 60 C, foam 0.035 W/m K, heater film 0.30 kg/m^2, emissivity
    0.90
      the pack thermal interface; the cell's limits are unpublished (R-PD-CELL). The foam
      THICKNESS (A-13) and the pack conductance UA_PACK (A-52) are env's, CITED as snapshots
      because env imports this module.
  * HOLDER_T 4 mm, nickel gauges 0.15-0.30 mm, copper bridge 0.2-5 mm, INTERCONNECT_FRAC 0.25,
    leads 0.15 m, connector 0.5 mOhm / 90 A, ESC class 80 A, ESC input 1,500 uF, BMS 120 g + 40
    g, potting 150 g, fuse 1.33 x the climb current
      the module's construction; the resistance rule is a decision and is written as one.
  * rails 15 x 15 x 1.5, straps 30 g, latches 20 g, 500 launches x 3 scatter, swap step times
    and the 180 s requirement
      the retention hardware and the swap; the keel and frames are lam's (rev 3), the swap is
      timed on the bench (R-INSTALL-8).
  * DT_WIRE_MAX 40 K, V_DROP_FRAC 1.0%, ROUTING_FACTOR 1.25, SERVICE_LOOP 0.10 m, silicone wall
    0.5 mm + 8% d, AWG 2-14 bus candidates, avionics feed connector 10 g
      the bus rules; both are decisions and the report says which one governs.

```
