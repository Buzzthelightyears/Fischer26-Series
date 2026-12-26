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

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-installation.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-INSTALL

*Summary:* The pusher installation at the motor bulkhead, the ESC in its ram duct, the outrunner in the pod's wake, the pack's hot-day self-heating, the 12S20P block with its interconnect and crash keel, the catapult-shoe path, the tool-free pack swap and the high-current bus — for the 26E ISR mapper. Re-baselined on the 65.1 kg aircraft and the R-PD-MOTOR motor. Computed by `fischer26e_install.py`; this page is generated from it. `fischer26e_prop.py` was found: its propeller, rpm band, thrust, torque, bus currents and its motor and ESC LOSS models are used (A-46: prop owns the losses, this module the heat path).

> **KEY TAKEAWAY:** On the re-baselined aircraft the motor group is **2.084 kg** — the R-PD-MOTOR motor 1.376 kg, the 32 in prop, a 0.212 kg mount and a 167 g ESC sink and duct — against layer 1's 2.086 kg row (-0.002), and the exported `MOTOR_GROUP_MASS` is now exactly its `ITEMS` sum (A-7). The 12S20P module builds to **17.125 kg** (cell fraction 0.869 against layer 1's 0.869): each 20P group is a 4 × 5 rectangle, and the 25% resistance rule needs 0.30 mm nickel, 0.824 kg of interconnect. The bus from the pack (forward, R-PD-CG) to the ESC is 2.47 m per conductor: AWG 4, **1.072 kg**, 51% of layer 1's whole harness row. Thermally, **the ESC heatsink as first drawn does not work**: 8 fins of 12 mm put the junction at 244 °C on the hot-field climb against a 110 °C policy limit; re-sized on prop's ESC loss (134.6 W, +26% on rev 2's flat-η figure) the sink (15 fins × 30 mm on a 50 mm base, 138 g) holds 107 °C there at the 85 A climb current, and no flight case's own operating point needs an ESC derate on the sized sink; on this module's motor model the hot-field climb needs a torque-current limit of **85.0 A** of the 85.4 A rating (winding governs; RoC at the field 1.73 → 1.71 m/s); on layer 1's bookkeeping the hot day then holds **1.504 h** (0.0004 h for the limit), meeting the 1.5 h requirement by +0.004 h — the +35 K day alone costs 0.090 h against the ISA 1.595 h. Structurally, the mount is sized by a blade, not by flight loads: one blade departing at 3,567 rpm is 2,048 N rotating, 20× the 6.75 g vertical case; the unfolded 32 in propeller sits **110 mm below the turret** at full airbag stroke, so the recovery sequence must fold it first (R-INSTALL-1); the pack's crash retention (2.27 kN) is now `lam`'s keel and frames on one load set, and this module's mounting row is lam's keel (213 g, imported) plus 179 g of hardware. None of these deltas is adopted here — `mass` composes them.

### 1. The pusher installation

Motor 1.38 kg on four 9 mm 6061-T6 standoffs behind a 160 mm sandwich bulkhead at x 2.75 m; propeller 32 in from prop (BEMT selection), plane at x 2.839 m. Rotating-group inertia 9.41 g m²; gyroscopic moment 3.34 Nm at a stated 1.0 rad/s pitch rate (`dyn` owns the rate).

| Load at the bolt pattern (ultimate) | value |
|---|---:|
| vertical, 6.75 g on 1.582 kg | 105 N |
| axial (thrust ×1.5 or 13.5 g crash, not simultaneous) | 241 N |
| bending, inertia + gyro | 11.90 Nm |
| torque ×1.5 | 12.64 Nm |
| **one blade out at 3,567 rpm, ×1.5** | **2,048 N, 175.6 Nm** |

| Check | result | margin |
|---|---|---:|
| 4 × M5 A4-70, flight case | interaction 0.069 | +13.50 |
| 4 × M5 A4-70, blade-out | interaction 0.683 | +0.46 |
| standoffs, blade-out bending | 179 MPa vs 210 | +0.17 |
| bulkhead face, blade-out | 40.4 MPa vs 119 | +1.9 |
| mount axial / rocking mode | 284 / 163 Hz vs 155 | met |

Mount total 0.212 kg against layer 1's 0.211 kg (+0.001); motor group (ESC sink and duct included) 2.084 kg against the 2.086 kg row. Tip-to-boom clearance 415 mm; at airbag contact the unfolded tip is +217 mm from the ground, at full stroke -110 mm from it and the folded prop (96 mm stowed radius) clears by 201 mm.

### 2. Cooling

**ESC.** One loss model for the package (A-46): prop.esc_loss (the package's ESC loss model). At the bounding 85 A (the highest WOT bus current anywhere) at the hot field it is 134.6 W, against rev 2's 107.2 W on layer 1's flat η 0.97. Plate-fin sink in a ram duct at 0.50× free stream; laminar plate Nusselt (Incropera 7.30), straight-fin efficiency, uniform-wall exchanger. Re-sized on it: **15 fins × 30 mm on a 85 × 50 mm base, 138 g** (widened past the 45 mm ESC footprint), then re-run at the bounding current and at each case's own operating point:

| Case | T_amb °C | V_duct m/s | h W/m²K | air rise K | T_j °C | | I allowed A | I at the point A | T_j at the point °C |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| design climb top, 3,700 m ISA | -9.1 | 10.03 | 33.9 | 15.1 | **59** | met | 85 | 81.1 | 53.4 |
| hot field, 500 m ISA+35 | 46.8 | 9.04 | 38.8 | 13.6 | **107** | met | 85 | 74.9 | 95.5 |
| mountain corner, 4,700 m ISA+35 | 19.4 | 11.27 | 33.4 | 16.9 | **89** | met | 85 | 77.5 | 78.5 |
| 4,700 m at +50 C (the brief's corner) | 50.0 | 11.84 | 34.0 | 17.8 | **119** | FAILED | 78 | 69.6 | 98.8 |
| static on the rail, +50 C at sea level | 50.0 | 2.98 | 22.9 | 39.2 | **155** | FAILED | 61 | 79.5 | 143.7 |

From a +50 °C soak on the rail the junction reaches 110 °C after 168 s at full power against a 5 s run-up.

**Motor — the package's one winding model (A-46).** prop's losses (prop (R-PD-MOTOR solved); Rm 26.1 mΩ at 20 °C) with the copper at this network's temperature on the motor's torque current, a 71.5 mm bell (the U11's length scaled with torque); convection on the 106 mm bell from the axial plate correlation in the pod's near wake (60% of free stream, stated) plus the disc inflow, combined with the rotating-cylinder correlation (Kays & Bjorklund); winding-to-bell **0.051 K/W anchored on the motor's rating** (the 85.4 A continuous rating = 110 °C at 25 °C on the bench, prop's anchor statement) instead of rev 2's assumed 0.25. Each case on prop's WOT equilibrium at that case. Limit 150 °C.

| Case | T_amb °C | I_motor A | rpm | V_cool m/s | loss W | T_wind °C | prop's copper for its losses | | I allowed A |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| design climb top, 3,700 m ISA | -9.1 | 85 | 3,394 | 22.9 | 309 | **96** | 72 | met | 85 |
| hot field, 500 m ISA+35 | 46.8 | 85 | 3,083 | 20.6 | 343 | **151** | 134 | FAILED | 85 |
| mountain corner, 4,700 m ISA+35 | 19.4 | 77 | 3,630 | 24.9 | 283 | **121** | 102 | met | 85 |
| 4,700 m at +50 C (the brief's corner) | 50.0 | 69 | 3,647 | 25.4 | 253 | **143** | 127 | met | 72 |
| static on the rail, +50 C at sea level | 50.0 | 85 | 3,269 | 11.9 | 352 | **157** | 201 | FAILED | 83 |

prop's column is no longer a second thermal model: it is the copper temperature prop evaluates its own equilibria at (up to 45 K from this model; prop ignores the pod wake). The verdict is this module's; R-INSTALL-6 measures it. On a +50 °C rail the winding reaches its limit 131 s after a soak (120 J/K node, assumed).

**The hot-field climb.** Solved on prop's WOT points every 400 m from 500 m at ISA+35 to station: the hot-field climb needs a torque-current limit of **85.0 A** of the 85.4 A rating (winding governs; RoC at the field 1.73 → 1.71 m/s); on layer 1's bookkeeping the hot day then holds **1.504 h** (0.0004 h for the limit), meeting the 1.5 h requirement by +0.004 h — the +35 K day alone costs 0.090 h against the ISA 1.595 h.

**Pack.** 111.1 W at the climb current (4.24 A per cell) and 15.5 W at cruise on 15.48 mΩ; heat capacity 16.3 kJ/K; the climb adds 12.4 K adiabatic, so a +50 °C field puts the pack at 59.1 °C at the top of the climb against a 60 °C cell limit that is itself unpublished. Convective path UA 0.821 W/K — **`env`'s adopted value** (foam plus the enclosure's film), cited here as a snapshot because `env` imports this module; this module's rev-2 foam-only 1.970 W/K is superseded (A-52). `env` owns the thickness, the conductance and the heater.

### 3. The pack as a structure

12S20P = 240 cells in 8 × 15 × 2 layers, 339 × 181 × 153 mm, each 20P group 4 × 5. Nickel collectors (0.30 mm) and copper bridges (0.2 mm) sized to a stated rule — interconnect ≤ 25% of the cell resistance — give 2.98 mΩ; the ESC sees 20.21 mΩ and 1.71 V of sag at 85 A.

| Module row | kg | basis |
|---|---:|---|
| cells | 14.880 | layer 1, cell-by-cell |
| cell holders, 4 printed plates | 0.709 | geometry, PA-CF |
| nickel collectors + copper bridges + leads | 0.824 | geometry, resistance rule |
| BMS board + contactor + balance harness | 0.160 | class figure |
| enclosure, 2-ply carbon | 0.253 | geometry |
| foam insulation (env's adopted thickness) | 0.049 | geometry at 5 mm (env, CITED) |
| heater film (env sizes the power) | 0.084 | class figure kg/m^2 |
| potting, adhesive, fasteners | 0.150 | ASSUMED |
| main connector, pack half | 0.015 | class figure |
| **module** | **17.125** | cell fraction 0.869; layer 1 17.125 at 0.869 |

**Retention (A-8/A-9).** One owner per part on one load set: `lam` lays the keel, its floor and the two retention frames on `loft`'s stations, sized on the 2,267 N USAR.561 forward crash, the down case and the 5,636 N catapult shoe at the corner-peak rail load factor. This module imports the keel (213 g; lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe) and carries only the hardware — rails, straps, latches, **179 g** (`M_PACK_HARDWARE`). The mounting row it publishes, `PACK_STRUCT_MASS`, is keel plus hardware; the retention frames (166 g) are inside `lam.M_POD_LAM` and never in this row.

| Pack mounting row | g | basis |
|---|---:|---|
| crash keel + floor — lam's laminate, imported | 213 | lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe |
| pack rails, 2 x aluminium angle | 79 | geometry |
| straps + buckles | 60 | class figure |
| hatch latches | 40 | class figure |
| ring frames, fwd + aft — lam's, in lam.M_POD_LAM (0 here) | 0 | rev 3: owned by lam (A-9) |
| **total** | **392** | layer 1 row 392 g (-0) |

Swap through a starboard hatch (359 × 173 mm, 21% of the pod circumference — R-INSTALL-9) with an XT90-S class connector (90 A, 0.5 mΩ, 1.9 J pre-charge):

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

4.95 m round trip from the pack's aft face to the ESC. Rules: ≤ 40 K rise at 85 A in still pod air at 46.8 °C (Morgan natural convection + radiation), ≤ 1.0% drop.

| AWG | mm² | rise K | drop V | g | |
|---|---:|---:|---:|---:|---|
| 2 | 33.63 | 10.1 | 0.245 | 1635 | met |
| 4 | 21.15 | 17.8 | 0.401 | 1042 | met |
| 6 | 13.30 | 31.1 | 0.665 | 666 | FAILED |
| 8 | 8.37 | 54.5 | 1.137 | 428 | FAILED |
| 10 | 5.26 | 96.0 | 2.032 | 277 | FAILED |
| 12 | 3.31 | 170.0 | 3.864 | 180 | FAILED |
| 14 | 2.08 | 298.1 | 7.889 | 119 | FAILED |

Adopted **AWG 4**: 0.401 V drop, 33.9 W at climb; the rule that stops the next-lighter gauge is the drop rule. Avionics feed AWG 22 for 5.6 A. Bus and feed together are 1.076 kg of the 2.10 kg harness row.

### 5. Installation items for `mass`

| group | item | kg | x m | basis |
|---|---|---:|---:|---|
| motor group | motor | 1.376 | 2.784 | prop (R-PD-MOTOR solved) |
| motor group | propeller, folding | 0.129 | 2.839 | prop (BEMT selection) |
| motor group | mount plate + standoffs + bolts | 0.101 | 2.766 | geometry, blade-out sized |
| motor group | motor bulkhead, sandwich | 0.111 | 2.754 | geometry, frequency sized |
| motor group | ESC | 0.200 | 2.634 | class figure (layer 1) |
| motor group | ESC heatsink + ram duct | 0.167 | 2.634 | geometry, thermal sized |
| pack group | cells | 14.880 | 0.565 | layer 1, cell-by-cell |
| pack group | cell holders, 4 printed plates | 0.709 | 0.565 | geometry, PA-CF |
| pack group | nickel collectors + copper bridges + leads | 0.824 | 0.565 | geometry, resistance rule |
| pack group | BMS board + contactor + balance harness | 0.160 | 0.565 | class figure |
| pack group | enclosure, 2-ply carbon | 0.253 | 0.565 | geometry |
| pack group | foam insulation (env's adopted thickness) | 0.049 | 0.565 | geometry at 5 mm (env, CITED) |
| pack group | heater film (env sizes the power) | 0.084 | 0.565 | class figure kg/m^2 |
| pack group | potting, adhesive, fasteners | 0.150 | 0.565 | ASSUMED |
| pack group | main connector, pack half | 0.015 | 0.565 | class figure |
| pack group | crash keel + floor (lam's, imported) | 0.213 | 0.565 | lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe |
| pack group | pack rails | 0.079 | 0.565 | geometry |
| pack group | straps + buckles | 0.060 | 0.565 | class figure |
| pack group | hatch latches | 0.040 | 0.565 | class figure |
| bus group | HV bus, AWG 4, + ESC-side connector | 1.072 | 1.684 | gauge selected |
| bus group | 12S avionics feed, AWG 22 | 0.004 | 0.643 | gauge selected |

Motor group 2.084 kg (-0.002 against the layer-1 row); pack group 17.517 kg (+0.000: module +0.000, structure -0.000). Adopted together they would take MTOW from 65.079 to 65.077 kg; this module does not adopt them.

### 6. RE-BASELINE 2 convergence

Layer 1 carries this module's v1 build-ups as CITED snapshots; each is re-built here. Tolerance 5%; a difference outside it is a finding.

| Figure | this module | pd snapshot | Δ | verdict | symbol |
|---|---:|---:|---:|---|---|
| motor group, kg (ITEMS sum, A-7) | 2.0837 | 2.0861 | -0.1% | inside | `pd.MOTOR_GROUP_MASS_L3` |
| motor, kg | 1.3763 | 1.3793 | -0.2% | inside | `pd.MOTOR_MASS` |
| propeller, kg | 0.1287 | 0.1287 | +0.0% | inside | `pd.PROP_MASS` |
| mount: plate, standoffs, bolts, bulkhead, kg | 0.2118 | 0.2113 | +0.2% | inside | `pd.MOTOR_MOUNT_MASS` |
| ESC heatsink + ram duct, kg | 0.1668 | 0.1668 | +0.0% | inside | `pd.ESC_HEATSINK_MASS` |
| pack module, kg | 17.1253 | 17.1251 | +0.0% | inside | `pd.PACK_MASS` |
| pack cell fraction | 0.8689 | 0.8689 | -0.0% | inside | `pd.PACK_CELL_FRAC` |
| retention / module mass | 0.0229 | 0.0229 | -0.1% | inside | `pd.STRUCT_PACK_FRAC` |
| pack group, kg (module + retention) | 17.5173 | 17.5173 | +0.0% | inside | `pd.MASS_ITEMS rows` |

### 7. Requirements issued

- R-INSTALL-1  motor braked and blades folded (< 100 rpm) within 2.0 s of the recovery command, before the pilot chute; the unfolded disc sits 110 mm below the turret at full airbag stroke.
- R-INSTALL-2  motor mount modes measured on the pod (tap test): axial and rocking >= 155 Hz (computed 284 / 163 Hz on a plate formula; `flutter`'s GVT list gets them).
- R-INSTALL-3  propeller balanced to G6.3 (ISO 21940-11) after every fold/unfold; residual 2.2 N.
- R-INSTALL-4  one-blade-out: the mount carries 2,048 N rotating for 1.0 s at 3,567 rpm and the ESC cuts on the vibration/current signature within that time — sled or spin-pit test.
- R-INSTALL-5  ESC current limit law on prop's loss model: bus current held at the junction limit 110 C; at the bounding current the worst flight case allows 78 A, and no flight case draws more at its own point; the sink (15 x 30 mm fins) verified in a chamber at +50 C with the duct at 11.8 m/s, and the ESC's loss at 85 A within 10% of 135 W (R-PROP-5).
- R-INSTALL-6  winding temperature at the climb current, +50 C, 21 m/s local flow: <= 150 C steady (THE model 151 C, R_int 0.051 K/W anchored on the rating: measure R_int and the bell path separately); the hot climb is flown at a torque-current limit of 85.0 A (a DERATE) with winding thermistor telemetry; static dwell on the rail <= 66 s at +50 C (half the paper 131 s to the limit) and measured.
- R-INSTALL-7  keel-and-shoe coupon on lam's keel layup: 1,500 cycles at 3757 N (corner-peak rail g), then ultimate 5636 N, no delamination.
- R-INSTALL-8  pack swap timed on the bench: <= 180 s, no tools, sequence as listed (paper: 155 s).
- R-INSTALL-9  the starboard hatch removes 21% of the pod circumference at the pack bay; `loft`/`lam` frame it and show the pod's bending and torsion at that station.
- R-INSTALL-10 pack crash retention proof on lam's keel and retention frames with this file's hardware: 2267 N forward on the module (static sled), no cell displacement, no interconnect rupture; then 6.75 g down and 2.25 g side.
- R-INSTALL-11 hot-day pack: cell surface <= 60 C after a +50 C soak and the max-power climb (paper: 59.1 C adiabatic); the cell's own limit is unpublished (R-PD-CELL).
- R-INSTALL-12 bus and connector: 40 K rise at 85 A for 30 min in the closed pod at +50 C, connector contact resistance <= 0.5 mOhm after 200 mating cycles.

### Calculator listing

```
====================================================================================
FISCHER 26E — LAYER 3: POWERTRAIN AND PACK INSTALLATION (`install`)
====================================================================================
  propulsion sibling `fischer26e_prop.py`: FOUND — its prop, R-PD-MOTOR motor, rpm band, thrust, torque and losses are used

1. THE PUSHER INSTALLATION — motor behind the bulkhead at x 2.78 m, prop plane x 2.839 m
  propeller 32 in (0.813 m), 2 blades, 129 g — from prop (BEMT selection)
  rpm band 2,539 (cruise) .. 3,567 (highest climb point): 1P 42.3..59.5 Hz, 2P 85..119 Hz
  rotating group inertia 9.41 g m^2 (blades 7.09 as uniform rods, bell 2.32 at 60% of the motor — ASSUMED)
  gyroscopic moment at 3,394 rpm and 1.0 rad/s pitch (STATED, `dyn` owns it): 3.34 Nm; at 0.5 rad/s yaw 1.67 Nm
  residual unbalance at G6.3 (ISO 21940-11), 3,567 rpm: 2.25 N
  ONE BLADE OUT at 3,567 rpm: 42 g blade at R_cg 234 mm -> 1,365 N rotating, x1.5 = 2,048 N — THE mount load case

  hung group 1.582 kg: motor 1.38 + prop 0.129 + plate 0.060 + standoffs 0.017; CG 66 mm aft of the bulkhead
  ultimate loads at the pattern: vertical 6.75 g = 105 N; side 2.25 g = 35 N;
     axial: thrust x1.5 241 N, crash 13.5 g 209 N (not simultaneous; the larger, 241 N, is carried; both compress the standoffs)
     bending 11.90 Nm = inertia 6.88 + gyro 5.02;  torque x1.5 12.64 Nm
  4 x M5 A4-70 on a 60 mm PCD: tension 198 N (14 MPa), shear 131 N (9.3 MPa); interaction 0.069 -> MS +13.50 (fitting factor 1.15 on 450 / 320 MPa) MET
     blade-out: rotating 2,048 N at 86 mm = 175.6 Nm -> bolt tension 2,926 N (206 MPa), shear 617 N; interaction 0.683 -> MS +0.46 MET — GOVERNS
  standoffs, blade-out bending over 25 mm: required d 8.5 mm -> 9 mm 6061-T6, 179 MPa vs 210 -> MS +0.17; 17 g for four
  bulkhead: 160 mm sandwich, 6 mm core, faces 3 plies = 0.90 mm (solid-equivalent 6.2 mm); D 643 Nm
     axial mode of the hung group 284 Hz, rocking 163 Hz vs target 155 Hz = 1.3 x 2P_max -> MET
     the mount is sized by FREQUENCY, not strength: face stress at ultimate 5.4 MPa (flight), 40.4 MPa (blade-out) vs 119 MPa quasi-iso design -> MS +1.9
     mass: faces 54 + core 10 + flange 27 + inserts 20 = 111 g
  mount total 0.212 kg (plate 0.060, standoffs 0.017, bolts 0.024, bulkhead 0.111) vs layer 1's MOTOR_MOUNT_MASS 0.21 kg: +0.001
  motor group 2.084 kg (incl. the ESC heatsink and ram duct sized in section 2) vs the layer-1 row 2.086 kg: -0.002 kg

  CLEARANCES: booms at y +-0.840 m, z 0.13 (ASSUMED at the wing plane): tip-to-boom 415 mm -> MET (25 mm rule)
     ground at airbag CONTACT (pod held 471 mm up, sd): unfolded tip clears by +217 mm -> clears
     ground at FULL STROKE (turret touching): unfolded tip -110 mm -> STRIKES FIRST — the prop must be folded before contact; folded (96 mm stowed radius) +201 mm
     folded blades trail to x 3.25 m; tail at x 3.56 m; the dorsal canopy streams over them
  R-INSTALL-1: the ESC shall brake the motor and the blades shall be folded (rpm sensor < 100 rpm)
     within 2.0 s of the recovery command and BEFORE the pilot chute fires; the unfolded disc is
     110 mm below the turret at full airbag stroke and would take the ground first.

====================================================================================
2. COOLING — the ESC in a ram duct, the outrunner in the wake, the pack's path
====================================================================================
  2a. ESC loss model: prop.esc_loss (the package's ESC loss model) (A-46: ONE model; prop owns the losses, this file the heat path)
      sizing loss at the climb current 84.7 A x 43.2 V (the highest WOT bus current anywhere, taken at the hot field): 134.6 W
      rev 2 sized on layer 1's flat eta_ESC 0.97 (107.2 W, a 55/35/10 split): +26% now; quiescent 5.0 W is the share the devices do not carry
      at cruise 27.4 A: 23.4 W, eta 0.980
      heatsink as first drawn (8 fins x 12 mm, 56 g): T_j 244 C at the hot-field climb -> FAILED by 134 K; SIZED instead:
      heatsink: 85 x 50 mm base 3 mm, 15 fins 30 x 1 mm on 2.5 mm pitch, 138 g Al (the narrowest base, then the lightest fins, that hold T_j at the bounding hot-field case);
      on the 45 mm ESC footprint the largest sink (13 fins x 30 mm) runs the junction at 115.3
      C, +5.3 K over, on prop's loss: the base is WIDENED to 50 mm (5 mm past the footprint, the
      3 mm base spreading it — ASSUMED uniform).
      ram duct 150 mm, 0.50 x free stream (ASSUMED), 29 g; fin envelope up to 16 fins x 30 mm at >= 2.5 mm spacing (ASSUMED)
      junction: 18 devices at 0.7 K/W each -> 39 mK/W; limit 110 C = 150 - 40 K policy
      Nu_L = 0.664 Re^0.5 Pr^1/3 (Incropera 7.30, laminar, Re_L < 5e+05), fin efficiency tanh(mH)/mH,
      T_s = T_in + P / [m_dot c_p (1 - e^-NTU)] (uniform-wall exchanger)
  case                                         T_amb V_duct    Re_L     h eta_f dT_air   T_j         I_ok  I_pt T_j,pt
  design climb top, 3,700 m ISA                 -9.1  10.03  43,129  33.9 0.909   15.1  58.6  MET      85  81.1   53.4
  hot field, 500 m ISA+35                       46.8   9.04  41,221  38.8 0.898   13.6 107.4  MET      85  74.9   95.5
  mountain corner, 4,700 m ISA+35               19.4  11.27  35,414  33.4 0.911   16.9  88.9  MET      85  77.5   78.5
  4,700 m at +50 C (the brief's corner)         50.0  11.84  31,235  34.0 0.909   17.8 119.0  FAILED   78  69.6   98.8
  static on the rail, +50 C at sea level        50.0   2.98  14,157  22.9 0.937   39.2 155.1  FAILED   61  79.5  143.7
      (T in C, V in m/s, h in W/m^2 K, dT_air the duct air rise; T_j at the bounding 85 A, I_ok the bus current the junction limit allows; I_pt / T_j,pt the case's OWN WOT point on prop's chain)
      no ESC derate in flight: every flight case's own point holds the junction (worst 98.8 C);
      the bounding current exceeds I_ok only at '4,700 m at +50 C (the brief's corner)' (78 A
      allowed, 70 A drawn) — the current limit law holds it there, and it never binds on the
      climb
      static on the rail at 50 C: only the prop inflow feeds the duct (2.98 m/s); steady T_j 155 C -> FAILED steady;
      from a soak the junction reaches 110 C after 168 s at full power vs the 5 s run-up before release -> MET
      the entry-length condition L/D_h < 0.05 Re Pr holds in every case, so the plate correlation is the right one

  2b. MOTOR — THE package's winding model (prop (R-PD-MOTOR solved)): losses from prop (rm_at, iron_loss), copper at temperature;
      bell 106 x 71.5 mm, 326 cm^2; h = rss(axial plate, rotating cylinder Nu = 0.133 Re_w^2/3 Pr^1/3, Kays & Bjorklund, Re_w > 8e+03)
      R_int ANCHORED on the rating: 85.4 A on the bench at 24.8 m/s inflow, 3,800 rpm, 25 C -> 110 C winding
      (331 W, total 0.257 K/W, bell path 0.206 at h 149 W/m^2 K) -> R_int 0.051 K/W; rev 2 ASSUMED 0.25 (superseded)
      in flight the motor sits in the pod's near wake at 60% of free stream (ASSUMED) plus the disc inflow v_i
  case                                         T_amb  I A   rpm V_cool  h_ax h_rot  P_cu  P_fe T_bell T_wind  prop         I_ok
  design climb top, 3,700 m ISA                 -9.1   85 3,394   22.9    56    90   247    62     80     96    72  MET      85
  hot field, 500 m ISA+35                       46.8   85 3,083   20.6    64   103   289    54    134    151   134  FAILED   85
  mountain corner, 4,700 m ISA+35               19.4   77 3,630   24.9    54    83   215    68    107    121   102  MET      85
  4,700 m at +50 C (the brief's corner)         50.0   69 3,647   25.4    54    81   185    69    130    143   127  MET      72
  static on the rail, +50 C at sea level        50.0   85 3,269   11.9    50   111   293    59    139    157   201  FAILED   83
      (T in C; each case on prop's WOT equilibrium AT that case; 'prop' is the copper temperature prop evaluates its
       losses at — no longer a thermal verdict; limit 150 C; I the motor (torque) current, I_ok the
       current this model allows at the point's rpm; rating 85.4 A)
      prop's loss-evaluation temperature sits up to 45 K from this model's (rev 2: two thermal
      models 173-228 K apart); prop ignores the pod wake. The verdict is this file's;
      R-INSTALL-6 is the chamber run.
      static on the rail at 50 C: steady 157 C (FAILED steady); from a soak the winding reaches 150 C after 131 s (120 J/K node, ASSUMED) vs the 5 s run-up
      Re_w at climb 202,075 (inside the correlation's band)

  2d. THE HOT-FIELD CLIMB, 500 m ISA+35 to 3,700 m, on prop's WOT points, prop's losses and this file's heat path (A-46)
      h m  T_amb  I_q A  I_bus  T_wind    T_j   governs  I_q lim P_sh kept RoC full RoC lim
      500   46.8   85.4   74.9   151.0   95.5   winding     85.0    99.28%     1.73    1.71
      900   44.1   85.4   76.3   150.0   95.0   winding     85.4    99.99%     1.76    1.76
    1,300   41.6   85.4   77.7   149.1   94.8      none       --   100.00%     1.79    1.79
    1,700   38.9   85.4   79.2   148.2   94.6      none       --   100.00%     1.82    1.82
    2,100   36.4   85.4   80.7   147.4   94.6      none       --   100.00%     1.86    1.86
    2,500   33.8   85.4   82.3   146.7   94.8      none       --   100.00%     1.89    1.89
    2,900   31.1   85.4   83.9   146.1   95.1      none       --   100.00%     1.93    1.93
    3,300   28.6   85.4   85.5   145.6   95.6      none       --   100.00%     1.96    1.96
    3,700   25.9   83.8   84.7   140.9   92.8      none       --   100.00%     1.92    1.92
      (T in C, limits 150 C winding / 110 C junction; I_bus corrected for this model's copper temperature; RoC m/s, prop's BEMT chain)
      CURRENT LIMIT (R-INSTALL-5/-6): the hot climb holds 85.0 A torque current (rating 85.4 A;
      74.4 A bus at the field); RoC at the field 1.73 -> 1.71 m/s; the winding governs.
      on-station on layer 1's bookkeeping (pd.endurance_at, its chain; the climb's shaft power x
      the fraction kept): ISA field 1.595 h; hot day at full rating 1.505 h (climb 1987 Wh, 28.9
      min); hot day DERATED 1.504 h (climb 1988 Wh, 28.9 min): the derate costs 0.0004 h.
      against the requirement 1.50 h (pd.T_ONSTATION_REQ, 'in clear air'): the hot day MEETS it
      by +0.004 h; against the design point 1.575 h (x1.05) OUTSIDE it (-0.071 h). The hot day's
      thinner, hotter air costs 0.090 h before any derate: the 5 % margin is enough to carry the
      +35 K field.

  2c. PACK self-heating (the hot-day interface `env` owns the other side of)
      cells 12S20P, R_cells 12.0 mOhm + interconnect 2.98 mOhm + connector 0.50 = 15.48 mOhm at the pack terminals
  point                                I A per cell C-rate cells W busbar W total W duration adiabatic dT
  max-power climb (85 A)              84.7     4.24   0.66    86.1     25.0   111.1     30 min     12.37 K
  cruise (27.4 A + hotel)             31.7     1.58   0.25    12.0      3.5    15.5     90 min      5.14 K
  cryo cool-down, hotel only           5.6     0.28   0.04     0.4      0.1     0.5     10 min      0.02 K
      heat capacity 16.3 kJ/K (14.88 kg of cells at 1000 J/kg K, ASSUMED, + holders)
      convective path (A-52): UA 0.821 W/K = env.UA_INS_ADOPTED (snapshot), foam + enclosure film — env owns it; this file's rev-2 foam-only k A / t
      1.970 W/K (5 mm, k 0.035, 0.281 m^2) is SUPERSEDED. env not loaded in this run: the snapshot stands
      steady cruise rise 18.9 K over the pod air
      hot field: soaked at 46.8 C, the climb adds 12.4 K adiabatic -> 59.1 C vs the cell's 60 C limit (ASSUMED, R-PD-CELL) -> MET
      then the pod air at 3,700 m ISA+35 is 25.9 C: the pack relaxes toward it with a 5.5 h time constant — the hot day is a climb-start case, not a cruise case
      INTERFACE to `env`: P_pack_climb 111.1 W, P_pack_cruise 15.5 W, UA_PACK 0.82 W/K, C_PACK 16300 J/K, heater film area 0.281 m^2 at 84 g

====================================================================================
3. THE PACK AS A STRUCTURE
====================================================================================
  3a. block: 12S20P = 240 cells vertical on 22.6 mm, 8 across x 15 rows x 2 layers = 339 x 181 x 153 mm (layer 1's two-layer closure)
      each 20P group is 4 x 5 cells (90 x 113 mm), 6 groups per layer adjacent groups flipped so the
      series bridge lies in one plane; pack x 0.396..0.735 m centred on X_PACK_C
      interconnect: nickel 0.30 mm collector per group plane, 97 uOhm each (uniform injection, rho L / 3wt); copper bridge 0.2 x 90 mm, 41 uOhm;
      11 hops + layer link 157 + leads 244 uOhm (AWG 4) = 2.98 mOhm = 25% of the cell R (rule 25%) -> MET; 824 g
      climb: 4.24 A per cell (0.66 C) vs the cell's 12 A; bridge loss 291 mW per hop into 20 cans
      pack terminal R 15.48 mOhm; with the bus the ESC sees 20.21 mOhm -> sag 1.71 V at 85 A (4.0%)
      BMS on the top face, contactor + 120 A fuse in the pack (ASSUMED rule 1.33 x I_MAX)

  3b. module mass by geometry (layer 1: 17.125 kg at PACK_CELL_FRAC 0.87)
      cells                                             14.880 kg   layer 1, cell-by-cell
      cell holders, 4 printed plates                     0.709 kg   geometry, PA-CF
      nickel collectors + copper bridges + leads         0.824 kg   geometry, resistance rule
      BMS board + contactor + balance harness            0.160 kg   class figure
      enclosure, 2-ply carbon                            0.253 kg   geometry
      foam insulation (env's adopted thickness)          0.049 kg   geometry at 5 mm (env, CITED)
      heater film (env sizes the power)                  0.084 kg   class figure kg/m^2
      potting, adhesive, fasteners                       0.150 kg   ASSUMED
      main connector, pack half                          0.015 kg   class figure
      PACK MODULE                                       17.125 kg   cell fraction 0.869; delta vs layer 1 +0.000 kg
      layer 1 now carries this module's v1 cell fraction 0.8689 (PACK_CELL_FRAC); re-built on 12S20P the
      overhead is 2.245 kg against layer 1's 2.245 kg (fraction 0.8689): see RE-BASELINE 2 CONVERGENCE; `mass` composes it
      foam 5.0 mm (env's, CITED) + 2-ply wall 0.60 mm = 5.60 mm per side vs layer 1's PACK_WALL_ALLOW 13.0 mm -> fits; env not loaded in this run: the snapshot stands

  3c. retention (rev 3, A-8/A-9): ONE owner per part, ONE load set. `lam` lays the keel, the floor and the two retention
      frames on loft's stations (x 0.482 / 0.848 m) on lam.PACK_LOADS: forward crash 2267 N (sd 4c), down 6.75 g (flight ultimate),
      shoe 5636 N at the corner-peak 5.887 g (sd 4b; this file's sd return 5636 N -> agrees).
      imported: keel + floor 0.213 kg (2 UD plies a cap, 3-ply webs, 485 mm long), shoe fatigue MS +1.1 on lam's caps;
      pack-aft frame 0.088 kg (5 plies, RF 1.15) and the pack-fwd bulkhead: 0.166 kg, INSIDE lam's pod row, not here.
      this file's hardware: rails 79 g, straps 60 g, latches 40 g = 0.179 kg (install.M_PACK_HARDWARE); the rails bear the
      down case into lam's floor, the straps and latches hold the pack against the retention frames — they carry no primary crash load
      R-INSTALL-7: 500 launches x 3 = 1,500 cycles at 3757 N on a keel-and-shoe coupon (lam's layup), no delamination, stiffness within 5%
      pack mounting row: crash keel + floor — lam's laminate, imported 213 g, pack rails, 2 x
      aluminium angle 79 g, straps + buckles 60 g, hatch latches 40 g, ring frames, fwd + aft —
      lam's, in lam.M_POD_LAM (0 here) 0 g
      TOTAL 0.392 kg vs layer 1's row (STRUCT_PACK_FRAC 0.0229 x pack) 0.392 kg: -0.000 kg

  3d. swap: starboard hatch 359 x 173 mm = 21% of the pod circumference at the bay (R-INSTALL-9: `loft`/`lam` frame it)
      open the starboard hatch (2 quarter-turn latches)          15 s
      release two straps                                         15 s
      disconnect BMS/telemetry connector                         10 s
      disconnect main connector (anti-spark)                     10 s
      slide the pack out on its rails                            20 s
      slide the fresh pack in to the stop                        25 s
      connect main, connect BMS, BMS self-test                   30 s
      tension straps, close and latch the hatch                  30 s
      sequence total (every step ASSUMED)                       155 s vs 180 s required -> MET; R-INSTALL-8 times it on the bench, no tools
      main connector XT90-S class: 90 A rating vs 85 A (1.06x, MET), 0.5 mOhm -> 3.6 W at climb; anti-spark absorbs 1.9 J (1500 uF at 50.4 V)

====================================================================================
4. HIGH-CURRENT BUS AND HARNESS
====================================================================================
  pack aft face x 0.735 -> ESC x 2.63 m: 2.47 m per conductor (x1.25 routing + 0.10 m loop), 4.95 m round trip
  rules: rise <= 40 K at 85 A in still pod air at 46.8 C (the hot field), drop <= 1.0% of 43.2 V = 0.43 V round trip
  natural convection: Morgan Nu = C Ra^n on the wire OD + radiation at eps 0.9; silicone wall 0.5 mm + 8% d (ASSUMED)
    AWG   mm^2  OD mm   W/m     h  rise K   mOhm  drop V     kg
      2  33.63   8.59   4.2  15.4    10.1   2.90   0.245  1.635   MET
      4  21.15   7.02   6.9  17.5    17.8   4.73   0.401  1.042   MET
      6  13.30   5.77  11.4  20.2    31.1   7.85   0.665  0.666   FAILED
      8   8.37   4.79  19.5  23.8    54.5  13.42   1.137  0.428   FAILED
     10   5.26   4.00  34.8  28.8    96.0  23.98   2.032  0.277   FAILED
     12   3.31   3.38  66.2  36.6   170.0  45.61   3.864  0.180   FAILED
     14   2.08   2.89 135.1  49.9   298.1  93.11   7.889  0.119   FAILED
  ADOPTED AWG 4: 21.15 mm^2, drop 0.401 V (0.93%), 33.9 W at climb, 3.6 W at cruise; 1042 g of wire
  the rule that stops the next-lighter gauge: drop; both rules are stated and either can be moved
  12S feed to the avionics DC/DC at x 0.89: 4.2 A steady, 5.6 A with the cryocooler cooling down, -0.52 m per conductor -> AWG 22, rise 13.0 K, drop -0.357 V, -6 g
  bus mass 1.072 kg + avionics feed 0.004 kg = 1.076 kg of layer 1's 2.10 kg harness row — `sys` builds the rest of the loom on this
  the ESC sees 20.21 mOhm behind its terminals (cells 12.0 + interconnect 2.98 + connector 0.50 + bus 4.73)

====================================================================================
5. INSTALLATION ITEMS — what `mass` composes, against the layer-1 rows
====================================================================================
  motor_group  (layer 1 row: motor + ESC + propeller + mount)
     motor                                            1.376 kg  x  2.784   prop (R-PD-MOTOR solved)
     propeller, folding                               0.129 kg  x  2.839   prop (BEMT selection)
     mount plate + standoffs + bolts                  0.101 kg  x  2.766   geometry, blade-out sized
     motor bulkhead, sandwich                         0.111 kg  x  2.754   geometry, frequency sized
     ESC                                              0.200 kg  x  2.634   class figure (layer 1)
     ESC heatsink + ram duct                          0.167 kg  x  2.634   geometry, thermal sized
     group                                            2.084 kg  x  2.758
  pack_group  (layer 1 row: battery pack, as built + pack mounting + crash retention)
     cells                                           14.880 kg  x  0.565   layer 1, cell-by-cell
     cell holders, 4 printed plates                   0.709 kg  x  0.565   geometry, PA-CF
     nickel collectors + copper bridges + leads       0.824 kg  x  0.565   geometry, resistance rule
     BMS board + contactor + balance harness          0.160 kg  x  0.565   class figure
     enclosure, 2-ply carbon                          0.253 kg  x  0.565   geometry
     foam insulation (env's adopted thickness)        0.049 kg  x  0.565   geometry at 5 mm (env, CITED)
     heater film (env sizes the power)                0.084 kg  x  0.565   class figure kg/m^2
     potting, adhesive, fasteners                     0.150 kg  x  0.565   ASSUMED
     main connector, pack half                        0.015 kg  x  0.565   class figure
     crash keel + floor (lam's, imported)             0.213 kg  x  0.565   lam.M_KEEL_LAM (imported): 2 beams + floor over lam's 365 mm span, flight ultimate down + corner-peak shoe
     pack rails                                       0.079 kg  x  0.565   geometry
     straps + buckles                                 0.060 kg  x  0.565   class figure
     hatch latches                                    0.040 kg  x  0.565   class figure
     group                                           17.517 kg  x  0.565
  bus_group  (layer 1 row: harness (partial))
     HV bus, AWG 4, + ESC-side connector              1.072 kg  x  1.684   gauge selected
     12S avionics feed, AWG 22                        0.004 kg  x  0.643   gauge selected
     group                                            1.076 kg  x  1.680
  motor group 2.084 kg at x 2.758 vs layer 1 2.086 kg at x 2.764: -0.002 kg
  pack group 17.517 kg at x 0.565 vs layer 1 17.517 kg at x 0.565: +0.000 kg (module +0.000, structure -0.000)
  bus 1.076 kg of the 2.10 kg harness row (`sys` owns the row)
  if `mass` adopted both groups as built: MTOW 65.079 -> 65.077 kg (-0.002); NOT adopted here — MTOW stays layer 1's

====================================================================================
6. REQUIREMENTS THIS MODULE ISSUES (tests and other modules' work; not computed margins)
====================================================================================
  R-INSTALL-1 motor braked and blades folded (< 100 rpm) within 2.0 s of the recovery command,
               before the pilot chute; the unfolded disc sits 110 mm below the turret at full
               airbag stroke.
  R-INSTALL-2 motor mount modes measured on the pod (tap test): axial and rocking >= 155 Hz
               (computed 284 / 163 Hz on a plate formula; `flutter`'s GVT list gets them).
  R-INSTALL-3 propeller balanced to G6.3 (ISO 21940-11) after every fold/unfold; residual 2.2 N.
  R-INSTALL-4 one-blade-out: the mount carries 2,048 N rotating for 1.0 s at 3,567 rpm and the
               ESC cuts on the vibration/current signature within that time — sled or spin-pit
               test.
  R-INSTALL-5 ESC current limit law on prop's loss model: bus current held at the junction limit
               110 C; at the bounding current the worst flight case allows 78 A, and no flight
               case draws more at its own point; the sink (15 x 30 mm fins) verified in a
               chamber at +50 C with the duct at 11.8 m/s, and the ESC's loss at 85 A within 10%
               of 135 W (R-PROP-5).
  R-INSTALL-6 winding temperature at the climb current, +50 C, 21 m/s local flow: <= 150 C
               steady (THE model 151 C, R_int 0.051 K/W anchored on the rating: measure R_int
               and the bell path separately); the hot climb is flown at a torque-current limit
               of 85.0 A (a DERATE) with winding thermistor telemetry; static dwell on the rail
               <= 66 s at +50 C (half the paper 131 s to the limit) and measured.
  R-INSTALL-7 keel-and-shoe coupon on lam's keel layup: 1,500 cycles at 3757 N (corner-peak rail
               g), then ultimate 5636 N, no delamination.
  R-INSTALL-8 pack swap timed on the bench: <= 180 s, no tools, sequence as listed (paper: 155
               s).
  R-INSTALL-9 the starboard hatch removes 21% of the pod circumference at the pack bay;
               `loft`/`lam` frame it and show the pod's bending and torsion at that station.
  R-INSTALL-10 pack crash retention proof on lam's keel and retention frames with this file's
               hardware: 2267 N forward on the module (static sled), no cell displacement, no
               interconnect rupture; then 6.75 g down and 2.25 g side.
  R-INSTALL-11 hot-day pack: cell surface <= 60 C after a +50 C soak and the max-power climb
               (paper: 59.1 C adiabatic); the cell's own limit is unpublished (R-PD-CELL).
  R-INSTALL-12 bus and connector: 40 K rise at 85 A for 30 min in the closed pod at +50 C,
               connector contact resistance <= 0.5 mOhm after 200 mating cycles.

====================================================================================
RE-BASELINE 2 CONVERGENCE — this module on the new aircraft vs the snapshot layer 1 carries
====================================================================================
  aircraft 65.08 kg, 12S20P (17.13 kg pack row); motor from prop (R-PD-MOTOR solved); tolerance 5%
  figure                                         this module pd snapshot    delta  verdict  (pd symbol)
  motor group, kg (ITEMS sum, A-7)                    2.0837      2.0861    -0.1%  inside   (MOTOR_GROUP_MASS_L3)
  motor, kg                                           1.3763      1.3793    -0.2%  inside   (MOTOR_MASS)
  propeller, kg                                       0.1287      0.1287    +0.0%  inside   (PROP_MASS)
  mount: plate, standoffs, bolts, bulkhead, kg        0.2118      0.2113    +0.2%  inside   (MOTOR_MOUNT_MASS)
  ESC heatsink + ram duct, kg                         0.1668      0.1668    +0.0%  inside   (ESC_HEATSINK_MASS)
  pack module, kg                                    17.1253     17.1251    +0.0%  inside   (PACK_MASS)
  pack cell fraction                                  0.8689      0.8689    -0.0%  inside   (PACK_CELL_FRAC)
  retention / module mass                             0.0229      0.0229    -0.1%  inside   (STRUCT_PACK_FRAC)
  pack group, kg (module + retention)                17.5173     17.5173    +0.0%  inside   (MASS_ITEMS rows)
  every figure is inside its tolerance: layer 1's snapshot of this module holds on the new aircraft

====================================================================================
UPSTREAM FINDING — fischer26e_pd.py
====================================================================================
  * MASS_ITEMS 'motor + ESC + propeller + mount' 2.086 kg -> 2.084 kg (-0.002) at x 2.758: motor
    1.376 kg [prop (R-PD-MOTOR solved)], prop 129 g, mount 0.212, ESC sink + duct 0.167 kg.
    MOTOR_GROUP_MASS now equals its ITEMS sum (A-7).
  * PACK_CELL_FRAC 0.8689 (v1, 12S24P) -> 0.8689 on 12S20P: a 20P group cannot span the 8-cell
    width, so it is 4 x 5; the 25% resistance rule needs 0.30 mm nickel + 0.2 mm copper = 0.824
    kg of interconnect. Pack module 17.125 -> 17.125 kg (+0.000).
  * STRUCT_PACK_FRAC 0.0229 -> 0.0229 (mounting row 0.392 kg = lam's keel 0.213 + hardware
    0.179; A-8/A-9 decided: lam owns the laminates on one load set, the retention frames (0.166
    kg) sit in lam's pod row).
  * harness: the high-current bus from the pack (aft face x 0.735, R-PD-CG) to the ESC (x 2.63)
    is 2.47 m per conductor and needs AWG 4 for the 1% drop rule at 85 A: 1.072 kg, 51% of layer
    1's 2.103 kg HARNESS_MASS row (`sys` must re-close it).
  * ESC_MASS 0.20 kg is an 80 A class; the climb bus current is 84.7 A (ABOVE it); fuse 120 A,
    connector 90 A.
  * motor thermal (A-46, one model): the package's network (R_int 0.051 K/W anchored on the
    rating, prop's losses) puts the winding at 151 C at 'hot field, 500 m ISA+35' against 150 C;
    the hot climb needs a torque-current limit of 85.0 A of 85.4 (a derate); on layer 1's
    bookkeeping the hot day holds 1.504 h against the 1.5 h requirement (met): T_ONSTATION_REQ
    carries no temperature, and the 5 % margin is taken at ISA (1.595 h). R-PD-MOTOR needs a
    continuous rating stated at the hot climb.

  selfcheck: 142 assertions passed.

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
