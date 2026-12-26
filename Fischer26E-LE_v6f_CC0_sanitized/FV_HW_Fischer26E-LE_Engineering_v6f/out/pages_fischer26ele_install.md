<a id="fischer26ele-install"></a>
<!-- page: /chapters/fischer26ele-installation.html | slug: fischer26ele-installation -->

```yaml
id: "F.LE-INSTALL"
title: Fischer 26E-LE — Installation (the forward module, the SDR tray's cooling, the nose bus; the pusher and the pack re-checked)
cluster: FISCHER26
source: /chapters/fischer26ele-installation.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-INSTALL", "F.E-PD", "F.E-SD", "F.E-LAM", "F.E-PROP"]
related: ["F.7LE", "F.7A", "F.BLE", "F.E-ENV", "F.E-SYS"]
influences: ["F.LE-PD", "F.LE-SD", "F.7A"]
status: reference
trl: 2
```

## Fischer 26E-LE — Installation (the forward module, the SDR tray's cooling, the nose bus; the pusher and the pack re-checked)

*Source page:* `/chapters/fischer26ele-installation.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-INSTALL

*Summary:* The 26E's installation layer (`fischer26e_install.py`: pusher mount, ESC sink, motor thermal network, the 12S18P module, lam's keel, the HV bus) checked as common parts at the 26E-LE's load factors, rpm band, altitudes and currents; and the parts the EW fit adds, built: the forward pack module of four 12S strings in the former turret well, the tray that hangs it from the keel bulkhead, the SDR tray's cooling at +50 °C, and the nose bus to the tray converters, the pylons and the DOM. Every physics function is the parent's, called at the 26E-LE's state; where the parent binds a 26E constant the smallest wrapper is rebuilt from its helpers and recorded. Computed by `fischer26ele_install.py`; this page is generated from it.

> **KEY TAKEAWAY:** The common parts hold with margins at or above the 26E's: the peak rpm falls -5.0% (a 1,500 m top of climb instead of 3,700), so the blade-out case eases and the mount's bolt margin rises from +0.99 to +1.19; the hot field is the same field, so the ESC junction (98 °C) and the winding (159 °C against 150) are the 26E's, and the same 79.2 A torque-current limit on the hot climb now costs **0.65 min** of station instead of 1.48. The forward module builds to **3.545 kg** (+0.124 on layer 1's row: a small module carries more skin and a sense board per cell), fits the well only as **two layers of six rows** (one layer of twelve is 297 mm against 282 mm of frame pitch — an upstream finding against layer 1's well capacity), takes 15.0% of the climb current through an AWG 18 tie, and reproduces `pd.PACK['R_pack']` cells-only while the built pack shows the ESC 18.25 mΩ. Its tray — two 20 × 40 × 1.0 mm aluminium hangers from the keel bulkhead, a sandwich floor, a 2-ply doubler — is **0.275 kg against 0.084 kg of allowance** in the mounting row: the one mass that changes the aircraft (+0.283 kg if `mass` adopts everything as built). The SDR tray's sink closes on the ESC's extrusion at 0.115 kg (allocation 0.15) for every permitted case with duct flow, but two findings go to `pay`: the **PA's heat cannot be sunk in the tray** — the EMCON-3 pulse through a 0.3 K/W pad gives 0 s of dwell against F.7A's 60, so the PA heat stays in the mast pods where F.7A puts it (dwell then > 600 s); and on the ground at +50 °C with no duct flow even the silent core sits at 107 °C on the natural-convection floor, which is why TX-inhibit on the ground is a thermal interlock as well as an RF one. The main module's landing case is a third finding: layer 2's 6 g pack allowable puts 1359 N on a keel lam sized at 1029 N; it holds (cap MS +2.72), and the load set should say so. TRL 2.

### 1. Common parts at the EW fit

Operating points on prop's chain at the 26E-LE's mass (WOT; the rate of climb on the EW fit's own polar, not prop's 26E one):

| Point | V m/s | rpm | I_bus A | I_q A | T N | RoC m/s |
|---|---:|---:|---:|---:|---:|---:|
| static, sea level ISA | 0.00 | 2,515 | 71.0 | 82.3 | 154.9 | 0.00 |
| static, sea level ISA+35 | 0.00 | 2,673 | 76.4 | 82.3 | 154.4 | 0.00 |
| launch, 500 m field at V_exit | 15.73 | 2,380 | 66.2 | 82.3 | 103.2 | 1.68 |
| climb, station top 1,500 m ISA | 17.90 | 2,520 | 69.8 | 82.3 | 99.8 | 1.85 |
| climb, hot field 500 m ISA+35 | 18.05 | 2,545 | 71.6 | 82.3 | 99.8 | 1.85 |
| climb, mountain station 2,500 m ISA+35 | 19.99 | 2,810 | 78.5 | 82.3 | 99.5 | 2.03 |

Bounding bus current **78.5 A** (26E 81.1: its highest current was at 4,700 m), peak rpm 2,810 (26E 2,957), cruise 1,870 rpm at thrust = 37.6 N. The frozen pusher mount at the new loads, by `install26e.bolt_check` / `bulkhead_stress` on loads rebuilt with the 26E-LE's n_ult 6.815 g, thrust, torque and rpm:

| Load / margin | 26E | 26E-LE | Δ |
|---|---:|---:|---:|
| one-blade-out rotating load × 1.5, N | 1,407.51 | 1,271.14 | -136.36 |
| bending (inertia + gyro), Nm | 13.91 | 13.36 | -0.55 |
| bolt MS, blade-out (governs) | 0.99 | 1.19 | +0.20 |
| standoff MS, blade-out bending | 0.20 | 0.33 | +0.13 |
| bulkhead face MS, blade-out | 2.95 | 3.32 | +0.38 |
| mount frequency target, Hz | 192.22 | 182.67 | -9.55 |
| mount frequency MS (min of axial, rocking) | -0.26 | -0.22 | +0.04 |

The rocking-mode frequency target is missed on both aircraft (the 26E's R-INSTALL-2 tap test stands). With no proud turret ball the propeller's ground clearance changes: at airbag contact the pod is held 327 mm up (26E 471) and the unfolded tip clears by +73 mm (26E +217); at full stroke the belly touches and the unfolded tip is 254 mm below it — R-INSTALL-1's fold-before-chute rule carries 144 mm less margin (R-install-LE-1).

### 2. Cooling at the 26E-LE's cases

The ESC sink is the 26E's (13 fins × 30 mm), not re-sized; `heatsink_point`, `esc_derate_current` and `thermal_state` called at the 26E-LE's cases (T_j bound at 78 A; I_pt / T_j pt the case's own WOT point; limit 110 °C):

| ESC case | T_amb °C | V_duct m/s | T_j bound | I_ok A | I_pt A | T_j pt | own point |
|---|---:|---:|---:|---:|---:|---:|---|
| station top, 1,500 m ISA | 5.2 | 8.95 | 67.1 | 78 | 70.4 | 56.3 | met |
| hot field, 500 m ISA+35 | 46.8 | 9.03 | 106.2 | 78 | 72.2 | 97.9 | met |
| mountain station, 2,500 m ISA+35 | 33.8 | 10.00 | 97.0 | 78 | 79.2 | 97.8 | met |
| 2,500 m at +50 C (the corner) | 50.0 | 10.26 | 113.0 | 76 | 81.6 | 117.3 | **exceeds** |
| static on the rail, +50 C at sea level | 50.0 | 2.92 | 153.5 | 57 | 75.8 | 147.2 | **exceeds** |

| Motor case | T_amb °C | I_q A | rpm | V_cool m/s | T_bell | T_wind | I_ok A | |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| station top, 1,500 m ISA | 5.2 | 82.3 | 2,520 | 20.3 | 96 | 108 | 82 | met |
| hot field, 500 m ISA+35 | 46.8 | 82.3 | 2,545 | 20.4 | 145 | 159 | 79 | **derate** |
| mountain station, 2,500 m ISA+35 | 33.8 | 82.3 | 2,810 | 22.6 | 141 | 155 | 81 | **derate** |
| 2,500 m at +50 C (the corner) | 50.0 | 82.3 | 2,883 | 23.2 | 163 | 178 | 74 | **derate** |
| static on the rail, +50 C at sea level | 50.0 | 82.3 | 2,673 | 11.7 | 152 | 165 | 77 | **derate** |

The hot-field climb, 500 m ISA+35 to 1,500 m, on prop's WOT points at the 26E-LE's mass, prop's losses and the parent's heat path:

| h m | T_amb | I_q A | T_wind | T_j | governs | I_q limit A | P_shaft kept | RoC full | RoC limited |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 500 | 46.8 | 82.3 | 158.8 | 97.9 | winding | 79.2 | 94.64% | 1.85 | 1.72 |
| 833 | 44.6 | 82.3 | 158.0 | 97.7 | winding | 79.5 | 95.20% | 1.88 | 1.76 |
| 1,167 | 42.4 | 82.3 | 157.3 | 97.5 | winding | 79.8 | 95.71% | 1.91 | 1.80 |
| 1,500 | 40.2 | 82.3 | 156.6 | 97.4 | winding | 80.1 | 96.18% | 1.94 | 1.84 |

The winding governs at 79.2 A of 82.3 (the 26E's 79.2). On layer 1's own bookkeeping (`pd.climb_energy` re-run step for step with the kept fraction — layer 1 has no derate hook, a PARENT-API finding) the hot day holds 3.681 h at full rating and 3.670 h derated: **0.65 min** (R-install-LE-2). The pack's self-heating at the climb current, for `env`: 82.9 W (main 67.8, nose 9.9); over the 9.3 min climb from a 46.8 °C soak the main module reaches 49.3 °C adiabatic (26E 59.2), the nose 48.4, against the cell's 60.

### 3. The main module and lam's keel at layer 2's load set

| Load | 26E | 26E-LE | Δ N |
|---|---:|---:|---:|
| forward crash on the module, N (ult) | 2,038.1 | 2,038.1 | +0.0 |
| launch, pack inertia aft per launch, N (limit) | 888.5 | 886.3 | -2.2 |
| shoe through the keel caps, N (ult) | 5,330.6 | 5,303.2 | -27.4 |
| down on the module, N (ult) | 1,028.7 | 1,358.7 | +330.0 |

| Margin | 26E | 26E-LE |
|---|---:|---:|
| keel cap MS, down case | +3.916 | +2.722 |
| keel cap MS, shoe (launch) case | +1.453 | +1.465 |
| keel cap fatigue MS, shoe at limit | +1.207 | +1.219 |
| floor face MS, down case | +2.730 | +1.824 |
| pack-aft frame RF, launch | +1.285 | +1.288 |

The crash load is the same module's; the shoe and launch loads move -0.51%. The down case is the finding: layer 2 strokes the airbag to 6 g on the pack, 9.00 g ultimate (1359 N) against lam's 6.81 g (1029 N); the keel cap (sized by the shoe case) and the floor hold it, and `lam.PACK_LOADS` should carry it on the 26E-LE (R-install-LE-3).

### 4. The forward module

4 × 12S strings, 48 cells at the 26E's 22.6 mm pitch and 13 mm wall allowance. One layer of 12 rows is 297 mm with walls against the well's 282 mm frame pitch (loft's turret frames, cited through lam) — **it does not fit**; two layers of 6 rows (136 × 90 × 153 mm) do, and are adopted (R-install-LE-6). Layer 1's NOSE_P_MAX_VOLUME (8 strings as 12 rows in one layer) is therefore a two-layer question for `loft` — an upstream finding; the 4 adopted strings fit either way.

| Row | kg | basis |
|---|---:|---|
| cells, 48 x 21700 | 2.976 | pd.NOSE_MODULE, cell by cell |
| cell holders, 4 printed plates | 0.142 | geometry, PA-CF (parent's holder rule) |
| nickel collectors + copper bridges + leads | 0.145 | geometry, the parent's resistance rule |
| BMS sense board (slave) + balance harness | 0.100 | ASSUMED 50% of the main BMS + taps |
| enclosure, 2-ply carbon | 0.084 | geometry |
| foam insulation (env's thickness) | 0.016 | geometry, CITED install/env |
| heater film (env sizes the power) | 0.028 | class figure kg/m^2 |
| potting, adhesive, fasteners | 0.033 | parent's figure x cell count (ASSUMED) |
| string fuse + holder | 0.005 | class figure (ASSUMED) |
| connector, module half | 0.015 | class figure, the main pack's family |
| **forward module** | **3.545** | cell fraction 0.8395; layer 1's row 3.421 (+0.124) |

Electrically the nose branch is 60.0 mΩ of cells plus 11.60 mΩ of interconnect (nickel 0.15 mm, copper 0.2 mm, the parent's 25% rule met) and an AWG 18 tie of 0.28 m to the main module's forward face, behind a 20 A string fuse. At the climb current the nose takes **15.0%** against 18.2% of the cells (2.94 A per cell against the main's 3.71; a rate imbalance, not an energy loss, on a common bus). `pd.PACK['R_pack']` (10.91 mΩ) is cells-only and is reproduced; as built the pack is 13.46 mΩ at the connector and the ESC sees 18.25 mΩ, sag 1.43 V at 78 A (26E 1.67).

### 5. The forward tray (R-SD-LE-5 / -6)

Two 20 × 40 mm 6061-T6 rectangular-tube hangers, 207 mm long, cantilevered from the keel bulkhead at x 0.371 m; a 2+2 twill / 5 mm PMI floor; two M5 per hanger into a 2-ply doubler on lam's turret-aft frame. Layer 2's ultimate set, per hanger:

| Case | N axial | M Nm | M side | σ MPa | MS |
|---|---:|---:|---:|---:|---:|
| USAR.561 forward crash | -565 | 46.4 | 0.0 | 21.5 | +8.76 |
| USAR.561 down | 0 | 39.3 | 0.0 | 16.1 | +11.99 |
| USAR.561 side | 0 | 0.0 | 13.1 | 8.0 | +25.24 |
| airbag landing, 6 g x SF | 0 | 52.4 | 0.0 | 21.5 | +8.74 |
| launch, corner peak (limit, each launch) | 246 | 0.0 | 0.0 | 1.1 | +196.73 |

Wall 1.0 mm (the thinnest that closes); governing 'airbag landing, 6 g x SF' at 21.5 MPa against 210; first mode 82 Hz. Launch fatigue: 3.4 MPa per cycle against 84 MPa over 1,500 cycles, MS +23.5 (R-install-LE-5). Bolts MS +5.51; doubler bearing MS +3.40 (the bare 2-ply frame would see 57 MPa); floor face MS +6.21.

| Tray structure | kg | basis |
|---|---:|---|
| hangers, 2 x 20 x 40 x 1.0 mm 6061-T6 tube | 0.130 | sized, section 5 |
| floor, 2+2 twill on 5 mm PMI | 0.039 | lam's menu, lam's allowables |
| bulkhead doubler, 2 plies both faces | 0.022 | bearing-sized on lam's frame |
| bolts, 4 x M5 A4-70 | 0.024 | class figure |
| straps + buckles, 2 | 0.060 | the parent's part |
| **tray structure** | **0.275** | layer 1's allowance 0.084 (+0.191) |

### 6. The SDR tray's cooling

Heat per EMCON mode: P_CORE_W + converter loss at 92% on the cluster draw + the PA dissipation at the wall-to-RF efficiency read back from `pd.cluster_power` (0.35), with the PA heat placed in the tray as a bound or in the mast pods as F.7A has it:

| Mode | cluster W (pd.EMCON) | tray W, PA in tray | tray W, PA in pods |
|---|---:|---:|---:|
| EMCON-0 SILENT | 0.00 | 12.0 | 12.0 |
| EMCON-1 MINIMAL | 8.14 | 12.8 | 12.7 |
| EMCON-2 NORMAL | 50.29 | 38.7 | 16.4 |
| EMCON-2 ALL-SIX | 67.43 | 51.3 | 17.9 |
| EMCON-3 SURGE | 156.00 | 116.6 | 25.6 |

Sink: the ESC's 85 mm extrusion on the 45 mm footprint, **9 fins × 28 mm**, 89 g + duct 27 g = 0.115 kg against the 0.15 kg allocation (-0.035); case = sink + P × 0.3 K/W, limit 85 °C (both ASSUMED):

| Case | W | T_in °C | V_duct m/s | T_sink | T_case | |
|---|---:|---:|---:|---:|---:|---|
| ground static +50 C, EMCON-0 (TX inhibited) | 12.0 | 50.0 | 0.00 | 102.9 | 106.5 | **exceeds** |
| ground static +50 C, EMCON-2 (what the interlock prevents) | 38.7 | 50.0 | 0.00 | 220.5 | 232.1 | **exceeds** (not permitted) |
| hot-field climb 500 m ISA+35, EMCON-2 | 38.7 | 46.8 | 9.03 | 72.6 | 84.2 | met |
| station 1,500 m ISA+35, EMCON-2 cruise | 38.7 | 40.2 | 9.49 | 67.0 | 78.6 | met |
| station 1,500 m ISA+35, EMCON-3 steady (not permitted > 60 s) | 116.6 | 40.2 | 9.49 | 120.8 | 155.7 | **exceeds** (not permitted) |
| station 1,500 m ISA, EMCON-2 cruise | 38.7 | 5.2 | 8.95 | 32.3 | 43.9 | met |
| ground +50 C, EMCON-0, ground-support fan on the duct inlet (1.0 m/s) | 12.0 | 50.0 | 0.99 | 76.4 | 80.0 | met |

**T_SINK_TRAY_C = 102.9 °C** (the hottest permitted steady case, the ground silent soak on the natural-convection floor; hot station EMCON-2 67.0). **SURGE_DWELL_S = > 600 s** with the PA heat in the pods; with the PA heat in the tray the 161 W pulse through the pad is 48 K of case rise before the sink moves and the dwell is 0 s (the pad would have to be ≤ 0.024 K/W): the PA's heat stays in the pods, `pay`/`env`'s. On the ground EMCON-2 would put the case at 232 °C (R-install-LE-8: TX inhibit is also thermal).

### 7. The nose bus

| Feed | V | I peak A | L m | AWG | drop V | rise K | g |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12S pack -> tray converters | 43.2 | 4.23 | 0.33 | 22 | 0.169 | 7.7 | 4 |
| 28 V tray -> port pylon | 28.0 | 3.35 | 3.69 | 14 | 0.226 | 0.7 | 177 |
| 28 V tray -> starboard pylon | 28.0 | 3.35 | 3.69 | 14 | 0.226 | 0.7 | 177 |
| 28 V tray -> DOM | 28.0 | 1.02 | 3.21 | 20 | 0.241 | 0.4 | 49 |

Nose bus 0.407 kg + tie 6 g = 92% of layer 1's 0.45 kg harness delta before any coax or CAN (`pay`/`sys` build those). `NOSE_BUS_GAUGE` carries each feed's gauge, current, drop and mass.

### 8. The layer-1 rows this module replaces or draws on

| `pd.MASS_ITEMS` row | `pd.MASS_BASIS` | layer 1 kg | built kg | Δ kg |
|---|---|---:|---:|---:|
| `forward pack module (balance strings)` | computed, cell-by-cell (cell ASSUMED) | 3.421 | 3.545 | +0.124 |
| `pack mounting + crash retention` | 26E build-up (cited) | 0.463 | 0.654 | +0.192 |
| `EW SDR core + power conditioning (sink + duct row only)` | layer-1 estimate (this file) | 0.150 | 0.115 | -0.035 |
| `cluster coax + CAN + PA feed (harness delta) (nose bus + tie share)` | layer-1 estimate (this file) | 0.450 | 0.413 | -0.037 |

If `mass` adopted every group as built: MTOW 61.412 → 61.695 kg (+0.283). Not adopted here.

### 9. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| pack modules, count | 1.00 | 2.00 | +1.00 | forward module in the well |
| pack mass as built, kg | 15.40 | 18.94 | +3.54 | 12S18P + 12S4P |
| pack strings, P | 18.00 | 22.00 | +4.00 |  |
| pack R to the ESC, mOhm | 20.53 | 18.25 | -2.28 | two branches in parallel |
| bus sag at the climb current, V | 1.67 | 1.43 | -0.23 |  |
| bounding bus current, A | 81.13 | 78.48 | -2.65 | WOT set at the EW mass |
| pack crash retention, N (ult) | 2,038.12 | 2,038.12 | +0.00 | same module |
| shoe through the keel, N (ult) | 5,330.60 | 5,303.25 | -27.36 | MTOW, corner peak g |
| pack down case, N (ult) | 1,028.72 | 1,358.75 | +330.02 | sd's 6 g landing x 1.5 (finding) |
| forward tray crash load, N (ult) | 0.00 | 565.45 | +565.45 | NEW path (R-SD-LE-5) |
| pack mounting row, kg | 0.38 | 0.65 | +0.28 | keel + hardware + tray |
| HV bus + avionics feed, kg | 1.10 | 1.51 | +0.41 | nose bus and tie added |
| ESC junction, top of climb, C | 56.35 | 56.29 | -0.05 | 3,700 -> 1,500 m |
| ESC junction, hot field, C | 97.93 | 97.95 | +0.02 | same field |
| motor winding, top of climb, C | 103.30 | 108.20 | +4.90 |  |
| motor winding, hot field, C | 158.80 | 158.82 | +0.02 |  |
| hot-climb torque-current limit, A | 79.18 | 79.17 | -0.01 | winding governs |
| derate cost on station, min | 1.48 | 0.65 | -0.83 | a 1,000 m climb |
| mount frequency target, Hz | 192.22 | 182.67 | -9.55 | lower peak rpm |
| mount bolt MS (blade-out) | 0.99 | 1.19 | +0.20 |  |
| prop tip below the low point at full stroke, mm | 109.60 | 253.70 | +144.10 | belly, not the ball |
| sink mass, ESC + SDR, kg | 0.15 | 0.27 | +0.12 | SDR sink added |
| pack self-heating at climb, W | 103.59 | 82.86 | -20.73 | 22P, two branches |

### Parent-API findings

| Parent function | binds | what this module did |
|---|---|---|
| `fischer26e_prop.wot_point / climb_speed` | m defaults to pd26e.MTOW and drag_at binds pd26e.drag_polar | m=pd.MTOW passed; RoC recomputed on pd.drag_polar (wot_le) |
| `fischer26e_install.mount_loads` | N_ULT, T_STATIC_N, Q_SHAFT_MAX_NM, RPM_BAND and RPM_CLIMB of the 26E | mount_loads_le takes them as arguments; bolt_check and bulkhead_stress are called unchanged |
| `fischer26e_install.clearances` | TURRET_PROUD_M and the 26E's airbag stroke | clearances_le reads sd.H_CONTACT_LE / sd.Z_LOWEST_LE (the belly is the low point) |
| `fischer26e_install.esc_case / climb_speed_at / esc_derate_current` | climb_speed_at binds pd26e.MTOW; esc_case binds I_MAX_A (the 26E's bounding current) | esc_case_le: 1.3 Vs at pd.MTOW, I_MAX_LE from the 26E-LE's WOT set; heatsink_point, esc_loss_pkg, esc_derate_current and thermal_state called unchanged |
| `fischer26e_install.motor_case / operating_point` | prop.climb_speed and prop.wot_point at pd26e.MTOW | motor_case_le passes m=pd.MTOW; motor_point and motor_derate_current called unchanged |
| `fischer26e_install.climb_limit / hot_climb_profile / endurance_derated` | pd26e.MTOW, pd26e.H_AGL_DESIGN (3,200 m) and pd26e's polar, hotel and pack | climb_limit_le at pd.MTOW over the 1,000 m AGL climb; climb_energy_derated re-runs layer 1's pd.climb_energy step for step with the kept fraction |
| `fischer26e_install.interconnect / solve_interconnect` | PACK['S'], GROUP_W, GROUP_L, L_BRIDGE's bound width and LEAD_A_M2 of the main module | interconnect_nose on the nose block's own group (4 cells across, one row per group) with the tie gauge's lead area; sheet_r_uniform_injection and the parent's gauges, rule and resistivities re-used |
| `fischer26e_install.heatsink_point / heatsink_mass / duct_mass` | HS_L, HS_BASE_T, HS_FIN_T (the ESC extrusion) and the ESC's junction network (R_JS_TOTAL, ESC_P_Q); duct_mass binds the sized ESC sink's perimeter | T_s taken from heatsink_point with n_fin, fin_h, w passed; T_case = T_s + P R_CASE_SINK; the duct mass scaled by perimeter from M_DUCT |
| `fischer26ele_pd.climb_energy / mission (layer 1)` | no hook for a thermal derate of the shaft power | climb_energy_derated re-runs it step for step with the kept fraction; frac=1 reproduces pd.MISSION (asserted) |

### Upstream findings (layers 0–2, not edited)

| Symbol | as published | finding |
|---|---|---|
| `fischer26ele_pd.NOSE_P_MAX_VOLUME` | 8 strings as 12 rows in one layer over the well | at the 26E's 22.6 mm pitch 12 rows need 297 mm with walls against 282 mm of frame pitch (does not fit); the capacity is a two-layer count for `loft`. The 4 adopted strings fit at 2 layer(s). |
| `fischer26e_lam.PACK_LOADS / fischer26ele_sd.PACK_G_LAND` | lam's down case 6.81 g ult (1029 N) | layer 2 strokes the airbag to 6 g on the pack: 9.00 g ult (1359 N) on the keel and floor; they hold (cap MS +2.722, floor face +1.824); the load set should name it. |
| `fischer26ele_pd.MASS_ITEMS 'forward pack module'` | 3.421 kg at the main module's cell fraction | built: 3.545 kg (+0.124), cell fraction 0.8395; and 0.275 kg of tray against 0.084 kg of allowance in the mounting row. |

### 10. Requirements issued (R-install-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-install-LE-1** | Recovery sequence: motor braked and blades folded (< 100 rpm) within 2.0 s of the recovery command (R-INSTALL-1 stands); with no proud ball the unfolded tip sits 254 mm below the belly at full airbag stroke and clears by 73 mm at bag contact; `rec` proves the fold before the pilot chute at the 26E-LE's deployment height. |
| **R-install-LE-2** | Hot-field climb current limit (the 26E's R-INSTALL-5/-6 law): torque current <= 79.2 A (rating 82.3) at the 500 m field at ISA+35, winding <= 150 C, junction <= 110 C; costs 0.65 min of the 3.68 h hot-day station; `sys`/`fcs` carry the law, winding thermistor telemetry. |
| **R-install-LE-3** | lam.PACK_LOADS on the 26E-LE carries the landing down case 1359 N ult (6 g x 1.5) on the main module: keel cap MS +2.722, floor face MS +1.824 as checked here; crash retention proof 2038 N (R-INSTALL-10 stands). |
| **R-install-LE-4** | Forward tray: 2 x 20 x 40 x 1.0 mm 6061-T6 hangers from the keel bulkhead at x 0.371 m; static sled or analysis at 565 N fwd + 46 Nm, 377 N down + 52 Nm, 94 N side, no cell displacement; `lam` lays the 2-ply doubler and proves face pull-through >= 982 N per bolt and the 2+2 / 5 mm floor. |
| **R-install-LE-5** | Launch fatigue, new path (R-SD-LE-6): hanger-and-doubler coupon, 1,500 cycles at 246 N aft (corner-peak 5.87 g) on 4.27 kg, then ultimate 565 N; no crack, bolt preload within 10%. |
| **R-install-LE-6** | `loft` packs the forward module as 2 layer(s) of 6 x 4 cells (162 x 116 x 153 mm with walls) ahead of the bulkhead at x 0.371 m, centroid at x 0.24 m, z -0.14 m within 13 mm, or re-issues layer 1's station. |
| **R-install-LE-7** | SDR tray thermal soak at +50 C static, EMCON-0 heat 12.0 W, no duct flow: case <= 85 C (paper 107 C in still air, so the soak runs with a ground-support fan of at least 1.0 m/s on the duct inlet: paper 80 C); then the hot-field climb at EMCON-2 (38.7 W, duct 9.0 m/s): case <= 85 C (paper 84 C); EMCON-3 pulse 31 W (PA heat in the pods) for 60 s from steady EMCON-2 at the hot station stays under the limit (paper > 600 s; with the PA heat in the tray 0 s — not accepted); the 9 x 28 mm sink's loss within 10% of the stated heat. |
| **R-install-LE-8** | TX inhibit on the ground is also a THERMAL interlock: EMCON-2 heat static at +50 C puts the case at 232 C; `pay`'s weight-on-shoe line shall hold the PA supply off until duct flow is confirmed (airspeed >= 1.2 V_s at release). |
| **R-install-LE-9** | Nose bus and tie: AWG 22 12S feed, AWG 14 28 V pylon feeds (3.69 m), AWG 20 DOM feed, AWG 18 tie; drop <= 1.0% at the pulse current, measured at the pylon connector under the EMCON-3 load; string fuse 20 A opens before the tie reaches 40 K. |
| **R-install-LE-10** | Forward module acceptance: mass 3.545 kg +/- 3%, branch resistance 71.6 mOhm +/- 10% at 20 C, share at 78 A within 2% of 15.0%, cell surface <= 60 C after a +50 C soak and the 9 min climb (paper 48.4 C). |

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3: INSTALLATION (`install`) — common parts checked, the nose built
================================================================================================
  parent fischer26e_install rev 3 imported; prop FOUND, lam FOUND (as the parent found them)

1. COMMON PARTS RE-CHECKED AT THE EW FIT — MTOW 61.41 kg (26E 61.57), n_ult 6.815 g (26E 6.814)
  1a. operating points on prop's chain at the 26E-LE's mass (WOT; I the bus current, pack sag in):
  point                                                 V m/s    rpm I_bus A  I_q A    T N   RoC
  static, sea level ISA                                  0.00  2,515    71.0   82.3  154.9  0.00
  static, sea level ISA+35                               0.00  2,673    76.4   82.3  154.4  0.00
  launch, 500 m field at V_exit                         15.73  2,380    66.2   82.3  103.2  1.68
  climb, station top 1,500 m ISA                        17.90  2,520    69.8   82.3   99.8  1.85
  climb, hot field 500 m ISA+35                         18.05  2,545    71.6   82.3   99.8  1.85
  climb, mountain station 2,500 m ISA+35                19.99  2,810    78.5   82.3   99.5  2.03
  bounding bus current 78.5 A (26E 81.1); peak rpm 2,810 (26E 2,957); cruise 1,870 rpm at the
  station on prop's BEMT with thrust = 37.6 N (26E 2,133); RoC on pd.drag_polar (the EW fit's,
  not prop's 26E polar).

  1b. THE PUSHER MOUNT — frozen plate, standoffs, 4 x M5 and the sandwich bulkhead, new loads:
  load / margin                                        26E      26E-LE   note
  vertical ultimate on the hung group, N            121.35      121.36   n_ult x hung group
  axial carried (max thrust x1.5, crash), N         240.42      240.42   
  bending (inertia + gyro), Nm                       13.91       13.36   gyro at 2,520 rpm
  torque ultimate, Nm                                14.44       14.44   static, sea level
  one-blade-out rotating load x1.5, N              1407.51     1271.14   at 2,810 rpm
  bolt MS, flight                                    11.52       11.79   interaction, fitting factor
  bolt MS, blade-out (governs)                        0.99        1.19   
  standoff MS, blade-out bending                      0.20        0.33   
  bulkhead face MS, blade-out                         2.95        3.32   quasi-iso design
  mount frequency target, Hz                        192.22      182.67   1.3 x 3P at peak rpm
  mount frequency MS (axial/rock min)                -0.26       -0.22   frozen 265 / 142 Hz
  -> the frozen mount HOLDS at the EW fit: every margin is at or above the 26E's because the
  peak rpm is -5.0% (a lower, denser top of climb) and n_ult is +0.0%. The rocking-mode target
  is missed on BOTH aircraft (the 26E's R-INSTALL-2 tap test stands, 22% short here against
  26%). COMMON PART, unchanged.

  1c. PROPELLER CLEARANCES with no proud ball: tip-to-boom 393 mm (unchanged); at airbag CONTACT
  the pod is held 327 mm up (26E 471) and the unfolded tip clears by +73 mm (26E +217); at FULL
  STROKE the belly touches and the unfolded tip is 254 mm below it (26E 110 below the turret);
  folded +57 mm (26E +201). R-INSTALL-1 (brake and fold before the pilot chute) stands with 144
  mm less margin at contact; R-install-LE-1.

================================================================================================
2. COOLING — the frozen ESC sink and the outrunner at the 26E-LE's cases (parent functions, new state)
================================================================================================
  ESC loss: prop.esc_loss (the package's ESC loss model); sizing loss at the 26E-LE's bounding
  78.5 A: 117.7 W (26E 124.8 W at 81.1 A). The sink is the 26E's (13 fins x 30 mm on a 47 mm
  base, 122 g), NOT re-sized.
  ESC case                                 T_amb V_duct T_j bound  I_ok  I_pt T_j pt   verdict
  station top, 1,500 m ISA                   5.2   8.95      67.1    78  70.4   56.3   own point MET
  hot field, 500 m ISA+35                   46.8   9.03     106.2    78  72.2   97.9   own point MET
  mountain station, 2,500 m ISA+35          33.8  10.00      97.0    78  79.2   97.8   own point MET
  2,500 m at +50 C (the corner)             50.0  10.26     113.0    76  81.6  117.3   own point EXCEEDS 110 C
  static on the rail, +50 C at sea level    50.0   2.92     153.5    57  75.8  147.2   own point EXCEEDS 110 C
  (T in C; T_j bound at 78 A; I_ok the bus current the junction allows; I_pt / T_j pt the case's own WOT point; limit 110 C)
  26E, same table: climb top 56.3 C at 3,700 m -> 26E-LE 56.3 C at 1,500 m; hot field 97.9 ->
  97.9 C (the same field, the same current to within 0.02%). Static on the rail at +50 C: from a
  soak the junction reaches 110 C after 170 s vs the 5 s run-up (the parent's, mass-free).

  MOTOR case                               T_amb I_q A    rpm V_cool T_bell T_wind  I_ok   verdict
  station top, 1,500 m ISA                   5.2  82.3  2,520   20.3     96    108    82   MET
  hot field, 500 m ISA+35                   46.8  82.3  2,545   20.4    145    159    79   FAILED at the rating
  mountain station, 2,500 m ISA+35          33.8  82.3  2,810   22.6    141    155    81   FAILED at the rating
  2,500 m at +50 C (the corner)             50.0  82.3  2,883   23.2    163    178    74   FAILED at the rating
  static on the rail, +50 C at sea level    50.0  82.3  2,673   11.7    152    165    77   FAILED at the rating
  (limit 150 C; R_int 0.035 K/W anchored on the rating; wake 60% + disc inflow). 26E: climb top
  103 C -> 26E-LE 108 C; hot field 159 -> 159 C. Worst flight case '2,500 m at +50 C (the
  corner)' at 178 C. Static dwell from a +50 C soak 94 s (parent).

  2d. THE HOT-FIELD CLIMB, 500 m ISA+35 to 1,500 m (1,000 m AGL, not the 26E's 3,200):
      h m  T_amb  I_q A  I_bus  T_wind    T_j   governs  I_q lim P_sh kept RoC full RoC lim
      500   46.8   82.3   72.2   158.8   97.9   winding     79.2    94.64%     1.85    1.72
      833   44.6   82.3   73.3   158.0   97.7   winding     79.5    95.20%     1.88    1.76
    1,167   42.4   82.3   74.4   157.3   97.5   winding     79.8    95.71%     1.91    1.80
    1,500   40.2   82.3   75.5   156.6   97.4   winding     80.1    96.18%     1.94    1.84
  CURRENT LIMIT: the hot climb holds 79.2 A torque current (rating 82.3), the winding governing
  at the field (26E: 79.2 A). On layer 1's bookkeeping (pd.climb_energy re-run with the kept
  fraction, pd.cruise_point at the hot station): hot day at full rating 3.681 h (climb 539 Wh,
  8.8 min; layer 1's pd.mission(dT=+35) gives 3.681 h), DERATED 3.670 h (climb 551 Wh, 9.6 min):
  the derate costs 0.65 min — the climb is a third of the 26E's, so is the cost (26E 1.48 min).
  R-install-LE-2 carries the limit law to `sys`/`fcs`.

================================================================================================
3. THE MAIN 12S18P MODULE AND LAM'S KEEL — common parts at layer 2's EW load set
================================================================================================
  load                                                 26E    26E-LE    delta   basis
  forward crash on the module, N (ult)              2038.1    2038.1     +0.0   same module, R-SD-PACK-1
  launch, pack inertia aft per launch, N (limit)     888.5     886.3     -2.2   corner peak 5.871 g (26E 5.885)
  shoe through the keel caps, N (ult)               5330.6    5303.2    -27.4   MTOW x peak g x 1.5
  down on the module, N (ult)                       1028.7    1358.7   +330.0   lam 6.81 g vs sd's 6 g landing x 1.5
  margin                                               26E    26E-LE
  keel cap MS, down case                            +3.916    +2.722
  keel cap MS, shoe (launch) case                   +1.453    +1.465
  keel cap fatigue MS, shoe at limit                +1.207    +1.219
  floor face MS, down case                          +2.730    +1.824
  pack-aft frame RF, launch                         +1.285    +1.288
  The crash load is identical (same module). The shoe and launch loads are -0.51% (the EW fit is
  0.161 kg lighter at a -0.253% corner peak g): the keel's launch margins move by that much and
  hold.
  FINDING (layers 0-2): layer 2 sets the pack's landing allowable at 6 g (CAT_G_MAX) and strokes
  the airbag to it, so the module may see 9.00 g ultimate DOWN at landing (1359 N); lam sized
  the keel and floor on 6.81 g (1029 N, the larger of the 26E's flight ultimate and the
  crash-down). The keel cap holds it at MS +2.722 (the shoe case sized the cap) and the floor
  face at MS +1.824, core +0.165: no part changes, but lam.PACK_LOADS should carry
  sd.P_MAIN_PACK_LAND_ULT as its down case on the 26E-LE (R-install-LE-3). Recorded under
  UPSTREAM FINDING.
  Hardware (rails, straps, latches) 0.173 kg and the swap sequence (155 s paper vs 180) are the
  26E's, unchanged; the pack hatch is a common part. The forward module does NOT swap: it is a
  fitted part charged in place (section 4).

================================================================================================
4. THE FORWARD MODULE — 4 x 12S strings, 48 cells, in the former turret well (NEW)
================================================================================================
  4a GEOMETRY at the 26E's pitch (22.6 mm) and wall allowance (13 mm/side): the well's frame
  pitch is 282 mm (loft's turret frames at x 0.079 / 0.361, CITED lam26e). One layer of 12 rows:
  271 mm + walls = 297 -> DOES NOT FIT; two layers of 6: 162 mm long, 153 mm high -> fits.
  ADOPTED: 2 layer(s), 6 rows x 4 across = 136 x 90 x 153 mm; each 4P group is one full-width
  row, 11 series hops, one layer link. `loft` packs it (R-install-LE-6).
  UPSTREAM: layer 1's NOSE_P_MAX_VOLUME assumes 8 strings as 12 rows in one layer over the well;
  at the 26E's pitch 12 rows are 297 mm with walls against 282 mm of frame pitch -> does NOT
  fit: the well's capacity is a two-layer question for `loft`, not a 12-row one. The 4 strings
  ADOPTED fit either way.

  4b ELECTRICAL: the nose branch is 12S4P, cells 60.0 mOhm; interconnect nickel 0.15 mm, copper
  bridge 0.2 x 90 mm: 11.60 mOhm = 19.3% of the cell R (rule 25%) -> MET, 145 g.
  THE TIE to the 12S bus at the main module's forward face (x 0.387 -> x 0.24, 0.28 m per
  conductor): gauged by the parent's rules (40 K rise, 1.0% drop) at the ideal share 14.3 A ->
  AWG 18 (the lightest that meets both), 14.37 mOhm round trip, 6 g; a 20 A string fuse (the
  parent's 1.33 rule) in the module.
  branch at the climb current 78.5 A                R mOhm    I A  A/cell  C-rate
  main 12S18P: cells + interconnect                  15.24   66.7    3.71    0.58
  nose 12S4P: cells + interconnect + tie + connector   86.46   11.8    2.94    0.46
  share 15.0% to the nose against 18.2% of the cells: the nose cells run -20.7% against the main
  cells' current (the tie and the thinner 4P collector), both under the cell's 12 A; tie rise
  19.0 K, drop 0.169 V. On a common 12S bus the imbalance is a RATE, not an energy loss: the
  branch that runs cooler keeps a higher open-circuit voltage and takes the share back as the
  other sags; the BMS sees both (R-install-LE-10 measures the share).
  R_PACK CHECK: layer 1's pd.PACK['R_pack'] 10.91 mOhm is cells only and is reproduced (10.91);
  as BUILT the two branches in parallel are 12.96 mOhm at the main terminals, 13.46 with the
  connector (26E 12S18P 15.74); the ESC sees 18.25 mOhm -> sag 1.43 V at 78 A (3.3%; 26E 1.67
  V).

  4c MODULE MASS by geometry (layer 1's row: 3.421 kg at the main module's cell fraction 0.8699)
    cells, 48 x 21700                                      2.976 kg   pd.NOSE_MODULE, cell by cell
    cell holders, 4 printed plates                         0.142 kg   geometry, PA-CF (parent's holder rule)
    nickel collectors + copper bridges + leads             0.145 kg   geometry, the parent's resistance rule
    BMS sense board (slave) + balance harness              0.100 kg   ASSUMED 50% of the main BMS + taps
    enclosure, 2-ply carbon                                0.084 kg   geometry
    foam insulation (env's thickness)                      0.016 kg   geometry, CITED install/env
    heater film (env sizes the power)                      0.028 kg   class figure kg/m^2
    potting, adhesive, fasteners                           0.033 kg   parent's figure x cell count (ASSUMED)
    string fuse + holder                                   0.005 kg   class figure (ASSUMED)
    connector, module half                                 0.015 kg   class figure, the main pack's family
    FORWARD MODULE                                         3.545 kg   cell fraction 0.8395; delta vs layer 1 +0.124 kg
  A small module carries more skin per cell: 19.5 cm^2 of enclosure, foam and film per cell
  against the main module's 12.3, and a BMS sense board that does not shrink. The row it
  replaces: pd.MASS_ITEMS 'forward pack module (balance strings)', basis 'computed, cell-by-cell
  (cell ASSUMED)'.
  SELF-HEATING at the climb current (hand to `env`): pack 82.9 W (main 67.8, nose 9.9 incl. its
  interconnect; 26E 12S18P 103.6 W at its climb current); cruise 8.1 W. Over the 9.3 min climb
  from a 46.8 C soak: main 49.3 C adiabatic (26E 59.2 over its 29.5 min), nose 48.4 C (3.2 kJ/K)
  vs the cell's 60 C -> MET; the nose's foam-only path 0.66 W/K is the parent's superseded form
  — `env` owns the conductance.

================================================================================================
5. THE FORWARD TRAY — 4.271 kg (module + SDR core) hung from the keel bulkhead at x 0.371 m
================================================================================================
  Layer 2's finding: the tray sits 139 mm ahead of the keel's bulkhead with only the nose shell
  in front (R-SD-LE-5). Built here: 2 aluminium rectangular-tube hangers 20 x 40 mm (ASSUMED
  section), 207 mm long, cantilevered from the bulkhead; a sandwich floor between them that the
  module and the SDR box strap to; two M5 per hanger into a doubled pad on lam's 'turret aft'
  frame. Nothing bears on the shell or the closure panel.
  case (ultimate unless stated)                 N axial    M Nm  M side sigma MPa      MS
  USAR.561 forward crash                           -565    46.4     0.0      21.5   +8.76
  USAR.561 down                                       0    39.3     0.0      16.1  +11.99
  USAR.561 side                                       0     0.0    13.1       8.0  +25.24
  airbag landing, 6 g x SF                            0    52.4     0.0      21.5   +8.74
  launch, corner peak (limit, each launch)          246     0.0     0.0       1.1 +196.73
  wall 1.0 mm (the thinnest that closes); governing 'airbag landing, 6 g x SF' at 21.5 MPa vs
  210 (6061-T6 F_ty / 1.15) -> MS +8.74; 130 g for two. First mode of the hung tray 82 Hz (two
  cantilevers, hand to `flutter`/`dyn`).
  LAUNCH FATIGUE (R-SD-LE-6): 246 N aft per launch at 5.87 g: the hangers see 1.06 MPa axial on
  top of 2.4 MPa of steady 1 g bending; 3.4 MPa per cycle against 35% F_ty = 84 MPa (ASSUMED
  endurance class) -> MS +23.5 over 1,500 cycles (500 launches x 3); R-install-LE-5 is the
  coupon.
  BOLTS: top bolt tension 655 N (the largest root moment as a couple over 40 mm), shear 141 N
  (the forward crash if the pad does not bear); M5 A4-70 with the fitting factor: interaction
  0.154 -> MS +5.51.
  DOUBLER: lam's turret-aft frame is 2 plies of twill (0.49 mm): bearing alone 57 MPa against
  189 soaked / x1.5 -> 2 doubler plies each face to 0.99 mm, bearing 28.6 MPa, MS +3.40; 22 g.
  Face pull-through of the top bolt >= 982 N is lam's to prove (R-install-LE-4).
  FLOOR: 162 x 130 mm under 377 N -> 2+2 twill on 5 mm PMI (lam's menu), face 14.0 MPa vs 101 ->
  MS +6.21; 39 g.
  tray structure                                                    kg   basis
    hangers, 2 x 20 x 40 x 1.0 mm 6061-T6 tube                   0.130   sized, section 5
    floor, 2+2 twill on 5 mm PMI                                 0.039   lam's menu, lam's allowables
    bulkhead doubler, 2 plies both faces                         0.022   bearing-sized on lam's frame
    bolts, 4 x M5 A4-70                                          0.024   class figure
    straps + buckles, 2                                          0.060   the parent's part
    TRAY STRUCTURE                                               0.275   at x 0.268 m
  Layer 1 carries 0.084 kg for it (STRUCT_PACK_FRAC x the forward module, inside 'pack mounting
  + crash retention'): the tray as built is +0.191 kg against that allowance — a cantilever
  ahead of the keel costs more than a fraction of a module that sits on it. `mass` composes it.

================================================================================================
6. THE SDR TRAY'S COOLING — heat per EMCON mode into a plate-fin sink of the ESC's extrusion family
================================================================================================
  Heat = P_CORE_W 12 W (layer 1, ASSUMED) + converter loss at 92% (ASSUMED) on the cluster draw
  + PA dissipation at the wall-to-RF efficiency read back from pd.cluster_power (0.35: 10 W RF
  of 28.57 W electrical per mast, CITED F.7A as a POWER). The PA heat is placed in the tray as a
  bound (F.7A puts the PA in the mast LRU; `pay` splits tray/pod).
  mode               cluster W  core W  conv W PA heat W  tray W
  EMCON-0 SILENT          0.00    12.0    0.00      0.00    12.0
  EMCON-1 MINIMAL         8.14    12.0    0.71      0.09    12.8
  EMCON-2 NORMAL         50.29    12.0    4.37     22.29    38.7
  EMCON-2 ALL-SIX        67.43    12.0    5.86     33.43    51.3
  EMCON-3 SURGE         156.00    12.0   13.57     91.00   116.6
  inside an EMCON-3 pulse (duty 1) the tray sees 160.8 W with the PA heat in it, 30.8 W with the
  PA heat in the pods (F.7A's placement; EMCON-2 16.4 W): those are the dwell's two heats.
  SINK: the ESC's 85 mm extrusion on the 45 mm footprint, 9 fins x 28 mm (the lightest that
  holds every permitted case with duct flow), 89 g + duct 27 g = 0.115 kg vs layer 1's 0.15 kg
  allocation (-0.035); case = sink + P x 0.3 K/W (ASSUMED), limit 85 C (ASSUMED industrial
  class).
  case                                                                   W  T_in V_duct T_sink T_case   verdict
  ground static +50 C, EMCON-0 (TX inhibited)                         12.0  50.0   0.00  102.9  106.5   EXCEEDS
  ground static +50 C, EMCON-2 (what the interlock prevents)          38.7  50.0   0.00  220.5  232.1   EXCEEDS (not permitted)
  hot-field climb 500 m ISA+35, EMCON-2                               38.7  46.8   9.03   72.6   84.2   MET
  station 1,500 m ISA+35, EMCON-2 cruise                              38.7  40.2   9.49   67.0   78.6   MET
  station 1,500 m ISA+35, EMCON-3 steady (not permitted > 60 s)      116.6  40.2   9.49  120.8  155.7   EXCEEDS (not permitted)
  station 1,500 m ISA, EMCON-2 cruise                                 38.7   5.2   8.95   32.3   43.9   MET
  ground +50 C, EMCON-0, ground-support fan on the duct inlet (1.0 m/s)  12.0  50.0   0.99   76.4   80.0   MET
  On the ground at +50 C there is no duct flow: natural convection at the parent's floor (5
  W/m^2 K). Silent (core + converter idle) the case sits at 107 C -> EXCEEDS the limit by 22 K
  on the floor h; a ground-support fan of 1.0 m/s on the duct inlet brings it to 80 C (MET;
  ground equipment, no aircraft mass); EMCON-2 on the ground would put it at 232 C — the thermal
  reason behind `pay`'s TX-inhibit on the ground (weight-on-shoe), beside the RF one.
  THE EMCON-3 DWELL from steady EMCON-2 at the hot station to the 85 C case limit: with the PA
  heat IN THE TRAY (the bound) 0 s against F.7A's 60 s -> FAILED: 161 W through a 0.3 K/W pad is
  48 K of case rise before the sink moves; the pad would have to be <= 0.024 K/W to hold 60 s.
  With the PA heat IN THE PODS (F.7A: the PA is in each mast LRU) the pulse is 31 W and the
  dwell is 600 s (ISA station 600 s; the 600 s horizon: no limit reached). FINDING for `pay`:
  the PA's heat cannot be sunk in the tray on a pad; it stays in the pods, and the pods' sink is
  `pay`/`env`'s (env.T_POD_HOT_C).
  EXPORTS: T_SINK_TRAY_C 102.9 C (the hottest permitted steady case; ground silent 102.9 on the
  natural-convection floor, hot station EMCON-2 67.0); SURGE_DWELL_S 600 s (PA heat in the
  pods), SURGE_DWELL_BOUND_S 0 s (in the tray); sink UA at the station 1.45 W/K.

================================================================================================
7. THE NOSE BUS — the parent's gauge rules on the 26E-LE's runs
================================================================================================
  Rules: rise <= 40 K in still pod air at 46.8 C, drop <= 1.0% of the bus, round trip, at the
  PEAK current of the run (an EMCON-3 pulse, duty 1); the 28 V figure is the converters' output
  named in layer 1's SDR row (ASSUMED value). Lengths from the frame's stations x 1.25 + 0.10 m
  loop.
  feed                                V I pk A   L m  AWG  drop V rise K     g
  12S pack -> tray converters      43.2   4.23  0.33   22   0.169    7.7     4
  28 V tray -> port pylon          28.0   3.35  3.69   14   0.226    0.7   177
  28 V tray -> starboard pylon     28.0   3.35  3.69   14   0.226    0.7   177
  28 V tray -> DOM                 28.0   1.02  3.21   20   0.241    0.4    49
  pylon pulse 93.7 W (3 masts + servo), mean at EMCON-3 68.0 W; tray input 168 W peak at EMCON-3
  (EMCON-2 1.57 A). NOSE BUS 0.407 kg = 90% of layer 1's 0.45 kg harness delta (which also holds
  the coax and CAN: `pay`/`sys` build those; the delta row is theirs). Every feed is gauged by
  the drop rule, not the rise: the 28 V runs are long and thin.

================================================================================================
8. INSTALLATION ITEMS — what the EW fit adds, against the layer-1 rows (`mass` composes)
================================================================================================
  nose_module
     cells, 48 x 21700                                            2.976 kg  x  0.240   pd.NOSE_MODULE, cell by cell
     cell holders, 4 printed plates                               0.142 kg  x  0.240   geometry, PA-CF (parent's holder rule)
     nickel collectors + copper bridges + leads                   0.145 kg  x  0.240   geometry, the parent's resistance rule
     BMS sense board (slave) + balance harness                    0.100 kg  x  0.240   ASSUMED 50% of the main BMS + taps
     enclosure, 2-ply carbon                                      0.084 kg  x  0.240   geometry
     foam insulation (env's thickness)                            0.016 kg  x  0.240   geometry, CITED install/env
     heater film (env sizes the power)                            0.028 kg  x  0.240   class figure kg/m^2
     potting, adhesive, fasteners                                 0.033 kg  x  0.240   parent's figure x cell count (ASSUMED)
     string fuse + holder                                         0.005 kg  x  0.240   class figure (ASSUMED)
     connector, module half                                       0.015 kg  x  0.240   class figure, the main pack's family
     group                                                        3.545 kg
  tray_structure
     hangers, 2 x 20 x 40 x 1.0 mm 6061-T6 tube                   0.130 kg  x  0.268   sized, section 5
     floor, 2+2 twill on 5 mm PMI                                 0.039 kg  x  0.268   lam's menu, lam's allowables
     bulkhead doubler, 2 plies both faces                         0.022 kg  x  0.268   bearing-sized on lam's frame
     bolts, 4 x M5 A4-70                                          0.024 kg  x  0.268   class figure
     straps + buckles, 2                                          0.060 kg  x  0.268   the parent's part
     group                                                        0.275 kg
  sdr_cooling
     SDR sink, ESC extrusion family                               0.089 kg  x  0.200   thermal sized, section 6
     SDR ram duct                                                 0.027 kg  x  0.200   perimeter-scaled from the ESC duct
     group                                                        0.115 kg
  nose_bus
     12S pack -> tray converters, AWG 22                          0.004 kg  x  0.293   gauge selected
     28 V tray -> port pylon, AWG 14                              0.177 kg  x  0.887   gauge selected
     28 V tray -> starboard pylon, AWG 14                         0.177 kg  x  0.887   gauge selected
     28 V tray -> DOM, AWG 20                                     0.049 kg  x  1.446   gauge selected
     12S tie, nose module -> main pack, AWG 18                    0.006 kg  x  0.313   gauge selected
     group                                                        0.413 kg
  pd.MASS_ITEMS row (basis)                                               layer 1    built    delta
  forward pack module (balance strings) [computed, cell-by-cell (cell A     3.421    3.545   +0.124
  pack mounting + crash retention [26E build-up (cited)]                    0.463    0.654   +0.192
  EW SDR core + power conditioning (sink + duct row only) [layer-1 esti     0.150    0.115   -0.035
  cluster coax + CAN + PA feed (harness delta) (nose bus + tie share) [     0.450    0.413   -0.037
  The parent's groups (motor, main pack module, keel + hardware, HV bus, avionics feed) are
  common parts and carry the parent's own deltas (+0.001 module, +0.001 motor group). If `mass`
  adopted everything as built: MTOW 61.412 -> 61.695 kg (+0.283); NOT adopted here — MTOW stays
  layer 1's. The harness row is `pay`/`sys`'s: the nose bus and the tie are 92% of it before any
  coax.

================================================================================================
9. DELTA AGAINST THE 26E — 26E live from fischer26e_install, 26E-LE, cause
================================================================================================
  quantity                                       26E (frozen)     26E-LE     delta   cause
  pack modules, count                                    1.00       2.00     +1.00   forward module in the well
  pack mass as built, kg                                15.40      18.94     +3.54   12S18P + 12S4P
  pack strings, P                                       18.00      22.00     +4.00   
  pack R to the ESC, mOhm                               20.53      18.25     -2.28   two branches in parallel
  bus sag at the climb current, V                        1.67       1.43     -0.23   
  bounding bus current, A                               81.13      78.48     -2.65   WOT set at the EW mass
  pack crash retention, N (ult)                       2038.12    2038.12     +0.00   same module
  shoe through the keel, N (ult)                      5330.60    5303.25    -27.36   MTOW, corner peak g
  pack down case, N (ult)                             1028.72    1358.75   +330.02   sd's 6 g landing x 1.5 (finding)
  forward tray crash load, N (ult)                       0.00     565.45   +565.45   NEW path (R-SD-LE-5)
  pack mounting row, kg                                  0.38       0.65     +0.28   keel + hardware + tray
  HV bus + avionics feed, kg                             1.10       1.51     +0.41   nose bus and tie added
  ESC junction, top of climb, C                         56.35      56.29     -0.05   3,700 -> 1,500 m
  ESC junction, hot field, C                            97.93      97.95     +0.02   same field
  motor winding, top of climb, C                       103.30     108.20     +4.90   
  motor winding, hot field, C                          158.80     158.82     +0.02   
  hot-climb torque-current limit, A                     79.18      79.17     -0.01   winding governs
  derate cost on station, min                            1.48       0.65     -0.83   a 1,000 m climb
  mount frequency target, Hz                           192.22     182.67     -9.55   lower peak rpm
  mount bolt MS (blade-out)                              0.99       1.19     +0.20   
  prop tip below the low point at full stroke, mm       109.60     253.70   +144.10   belly, not the ball
  sink mass, ESC + SDR, kg                               0.15       0.27     +0.12   SDR sink added
  pack self-heating at climb, W                        103.59      82.86    -20.73   22P, two branches

================================================================================================
PARENT-API FINDING — where the parent binds a 26E constant, and the wrapper rebuilt from its helpers
================================================================================================
  * fischer26e_prop.wot_point / climb_speed: binds m defaults to pd26e.MTOW and drag_at binds
  pd26e.drag_polar. Done: m=pd.MTOW passed; RoC recomputed on pd.drag_polar (wot_le).
  * fischer26e_install.mount_loads: binds N_ULT, T_STATIC_N, Q_SHAFT_MAX_NM, RPM_BAND and
  RPM_CLIMB of the 26E. Done: mount_loads_le takes them as arguments; bolt_check and
  bulkhead_stress are called unchanged.
  * fischer26e_install.clearances: binds TURRET_PROUD_M and the 26E's airbag stroke. Done:
  clearances_le reads sd.H_CONTACT_LE / sd.Z_LOWEST_LE (the belly is the low point).
  * fischer26e_install.esc_case / climb_speed_at / esc_derate_current: binds climb_speed_at
  binds pd26e.MTOW; esc_case binds I_MAX_A (the 26E's bounding current). Done: esc_case_le: 1.3
  Vs at pd.MTOW, I_MAX_LE from the 26E-LE's WOT set; heatsink_point, esc_loss_pkg,
  esc_derate_current and thermal_state called unchanged.
  * fischer26e_install.motor_case / operating_point: binds prop.climb_speed and prop.wot_point
  at pd26e.MTOW. Done: motor_case_le passes m=pd.MTOW; motor_point and motor_derate_current
  called unchanged.
  * fischer26e_install.climb_limit / hot_climb_profile / endurance_derated: binds pd26e.MTOW,
  pd26e.H_AGL_DESIGN (3,200 m) and pd26e's polar, hotel and pack. Done: climb_limit_le at
  pd.MTOW over the 1,000 m AGL climb; climb_energy_derated re-runs layer 1's pd.climb_energy
  step for step with the kept fraction.
  * fischer26e_install.interconnect / solve_interconnect: binds PACK['S'], GROUP_W, GROUP_L,
  L_BRIDGE's bound width and LEAD_A_M2 of the main module. Done: interconnect_nose on the nose
  block's own group (4 cells across, one row per group) with the tie gauge's lead area;
  sheet_r_uniform_injection and the parent's gauges, rule and resistivities re-used.
  * fischer26e_install.heatsink_point / heatsink_mass / duct_mass: binds HS_L, HS_BASE_T,
  HS_FIN_T (the ESC extrusion) and the ESC's junction network (R_JS_TOTAL, ESC_P_Q); duct_mass
  binds the sized ESC sink's perimeter. Done: T_s taken from heatsink_point with n_fin, fin_h, w
  passed; T_case = T_s + P R_CASE_SINK; the duct mass scaled by perimeter from M_DUCT.
  * fischer26ele_pd.climb_energy / mission (layer 1): binds no hook for a thermal derate of the
  shaft power. Done: climb_energy_derated re-runs it step for step with the kept fraction;
  frac=1 reproduces pd.MISSION (asserted).

================================================================================================
UPSTREAM FINDING — layers 0-2 (not edited; recorded)
================================================================================================
  * fischer26ele_pd.NOSE_P_MAX_VOLUME: 8 strings as 12 rows in one layer over the well. -> at
  the 26E's 22.6 mm pitch 12 rows need 297 mm with walls against 282 mm of frame pitch (does not
  fit); the capacity is a two-layer count for `loft`. The 4 adopted strings fit at 2 layer(s).
  * fischer26e_lam.PACK_LOADS / fischer26ele_sd.PACK_G_LAND: lam's down case 6.81 g ult (1029
  N). -> layer 2 strokes the airbag to 6 g on the pack: 9.00 g ult (1359 N) on the keel and
  floor; they hold (cap MS +2.722, floor face +1.824); the load set should name it.
  * fischer26ele_pd.MASS_ITEMS 'forward pack module': 3.421 kg at the main module's cell
  fraction. -> built: 3.545 kg (+0.124), cell fraction 0.8395; and 0.275 kg of tray against
  0.084 kg of allowance in the mounting row.

================================================================================================
10. REQUIREMENTS ISSUED BY THIS MODULE (R-install-LE-n) — each with its acceptance number
================================================================================================
  R-install-LE-1   Recovery sequence: motor braked and blades folded (< 100 rpm) within 2.0 s of
                  the recovery command (R-INSTALL-1 stands); with no proud ball the unfolded tip
                  sits 254 mm below the belly at full airbag stroke and clears by 73 mm at bag
                  contact; `rec` proves the fold before the pilot chute at the 26E-LE's
                  deployment height.
  R-install-LE-2   Hot-field climb current limit (the 26E's R-INSTALL-5/-6 law): torque current
                  <= 79.2 A (rating 82.3) at the 500 m field at ISA+35, winding <= 150 C,
                  junction <= 110 C; costs 0.65 min of the 3.68 h hot-day station; `sys`/`fcs`
                  carry the law, winding thermistor telemetry.
  R-install-LE-3   lam.PACK_LOADS on the 26E-LE carries the landing down case 1359 N ult (6 g x
                  1.5) on the main module: keel cap MS +2.722, floor face MS +1.824 as checked
                  here; crash retention proof 2038 N (R-INSTALL-10 stands).
  R-install-LE-4   Forward tray: 2 x 20 x 40 x 1.0 mm 6061-T6 hangers from the keel bulkhead at
                  x 0.371 m; static sled or analysis at 565 N fwd + 46 Nm, 377 N down + 52 Nm,
                  94 N side, no cell displacement; `lam` lays the 2-ply doubler and proves face
                  pull-through >= 982 N per bolt and the 2+2 / 5 mm floor.
  R-install-LE-5   Launch fatigue, new path (R-SD-LE-6): hanger-and-doubler coupon, 1,500 cycles
                  at 246 N aft (corner-peak 5.87 g) on 4.27 kg, then ultimate 565 N; no crack,
                  bolt preload within 10%.
  R-install-LE-6   `loft` packs the forward module as 2 layer(s) of 6 x 4 cells (162 x 116 x 153
                  mm with walls) ahead of the bulkhead at x 0.371 m, centroid at x 0.24 m, z
                  -0.14 m within 13 mm, or re-issues layer 1's station.
  R-install-LE-7   SDR tray thermal soak at +50 C static, EMCON-0 heat 12.0 W, no duct flow:
                  case <= 85 C (paper 107 C in still air, so the soak runs with a ground-support
                  fan of at least 1.0 m/s on the duct inlet: paper 80 C); then the hot-field
                  climb at EMCON-2 (38.7 W, duct 9.0 m/s): case <= 85 C (paper 84 C); EMCON-3
                  pulse 31 W (PA heat in the pods) for 60 s from steady EMCON-2 at the hot
                  station stays under the limit (paper > 600 s; with the PA heat in the tray 0 s
                  — not accepted); the 9 x 28 mm sink's loss within 10% of the stated heat.
  R-install-LE-8   TX inhibit on the ground is also a THERMAL interlock: EMCON-2 heat static at
                  +50 C puts the case at 232 C; `pay`'s weight-on-shoe line shall hold the PA
                  supply off until duct flow is confirmed (airspeed >= 1.2 V_s at release).
  R-install-LE-9   Nose bus and tie: AWG 22 12S feed, AWG 14 28 V pylon feeds (3.69 m), AWG 20
                  DOM feed, AWG 18 tie; drop <= 1.0% at the pulse current, measured at the pylon
                  connector under the EMCON-3 load; string fuse 20 A opens before the tie
                  reaches 40 K.
  R-install-LE-10  Forward module acceptance: mass 3.545 kg +/- 3%, branch resistance 71.6 mOhm
                  +/- 10% at 20 C, share at 78 A within 2% of 15.0%, cell surface <= 60 C after
                  a +50 C soak and the 9 min climb (paper 48.4 C).
  The 26E's R-INSTALL-1..12 stand on the common parts (mount, ESC sink, motor, main module,
  keel, swap, HV bus).

  selfcheck: 99 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * hangers 20 x 40 mm 6061-T6 rectangular tube, two M5 per hanger one above the other, wall
  floor 1.0 mm, aluminium endurance 35% F_ty
      the tray's construction; the section is a choice, the endurance a class figure —
      R-install-LE-4/-5 are the sled and the coupon
  * BMS slave sense board at 50% of the main BMS, string fuse 5 g, potting scaled by cell count
      the forward module's non-cell rows; the integrator's measured LRU replaces them
      (26ELE-NOT-IN-SCOPE 3)
  * the forward module's tie gauged at the ideal 4/22 share, then the share re-solved with the
  tie's resistance
      one pass, not iterated: the share moves the tie's drop by less than the rule's margin
  * converter efficiency 92%, case limit 85 C, case-to-sink 0.3 K/W, the SDR boards as 0.49 kg
  of thermal mass at the parent's board c_p
      the SDR tray's thermal network; `pay` replaces them with the LRU's data, R-install-LE-7 is
      the soak
  * the PA dissipation placed in the tray (F.7A puts the PA in the mast LRU)
      a bounding placement for the sink; `pay` splits tray/pod
  * the SDR sink on the ESC's extrusion (85 mm, 45 mm footprint), duct at the parent's 0.50 x
  free stream, natural-convection floor on the ground
      a common extrusion by choice (one tool, `mfg`); the duct ratio and the floor are the
      parent's ASSUMED figures
  * the pylon/DOM feed at 28 V, gauged at the pulse current with the parent's drop rule
      the converter output named in layer 1's row; `pay`/`sys` fix the bus voltages
  * the well's capacity checked against lam's cited frame table (loft's turret frames)
      `loft` packs the module; R-install-LE-6
  * the main module's landing down case at sd's 6 g x 1.5 against lam's load set
      a finding, not a change; R-install-LE-3

================================================================================================
NOT IN THIS MODULE — the others
================================================================================================
  - the SDR core's mass row by row, the tray/pod heat split, the connectors, the interlocks
  (pay)
  - the laminate schedule of the doubler, the floor and the closure panel (lam); the well's
  packing (loft)
  - the cold corner, the 22P pack's heater energy, the pod air temperature (env)
  - the loom beyond the nose bus, the current-limit law in the FCS, the FHA (sys, fcs)
  - the composed statement with these rows and the growth gates (mass); the BOM and the ATP
  lines (mfg)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
