<a id="fischer26ele-pay"></a>
<!-- page: /chapters/fischer26ele-payload-subsystem.html | slug: fischer26ele-payload-subsystem -->

```yaml
id: "F.LE-PAY"
title: Fischer 26E-LE — The RF Payload as a Physical Subsystem (mass, power, heat, mounting, cabling, coexistence, interlocks)
cluster: FISCHER26
source: /chapters/fischer26ele-payload-subsystem.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-PAY", "F.E-ISR", "F.E-SYS"]
related: ["F.7LE", "F.7A", "F.BLE", "F.E-INSTALL", "F.E-LAM"]
influences: ["F.LE-PD", "F.LE-SD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — The RF Payload as a Physical Subsystem

*Source page:* `/chapters/fischer26ele-payload-subsystem.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-PAY

*Summary:* The RF payload of the 26E-LE as the airframe sees it and nothing more (design decision D7): its mass row by row with stations, its electrical input at the 12S bus per EMCON mode, the heat it dissipates in the tray, the pylon pods and the DOM, its mounting interfaces with the loads layer 2 hands over, its cable runs and connectors, the coexistence the airframe's own GNSS antenna and C2 receiver require, and the hardware interlocks. It is the module layers 1–2 call `ew` where they mean mass, power, heat and mounting; every radiating figure of the payload is cited from F.7A by key and never re-derived. Computed by `fischer26ele_pay.py`; this page is generated from it.

> **KEY TAKEAWAY:** Rebuilt from class parts, the payload is **4.600 kg** against the **3.050 kg** of the five layer-1 rows it replaces (+1.550 kg). The SDR core is 1.265 kg, not 0.85 (+0.415; a 2 mm aluminium enclosure and a 0.297 kg sink govern it), the harness delta is **1.574 kg**, not 0.45 (+1.124: seven LMR-200 class, 4.95 mm coax of 44 g/m over 3.58 m routed runs), while the mast-gimbal LRU builds up to 0.593 kg per side (the frame's 0.60 kg stands; F.7A's 550 g is -2% under the build-up) and the DOM to 0.332 kg (F.7A's 120 g omits the radome and the base). Because layer 1 closed the balance by mass-matching the aircraft to the 26E's 61.57 kg with forward battery strings, every gram here is a string's worth of energy: **+1.550 kg is +1.81 strings**, and the mass match is broken: 2 of the 4 forward strings come out (4,700 Wh usable, -21 min of station, first order) — `mass` re-runs R-LE-CG (R-pay-LE-10). The electrical input reproduces `pd.hotel_w` in every EMCON mode by construction (74.2 / 124.5 / 230.2 W silent / design / surge); the heat at EMCON-2 is 85.3 W of which 17.8 W in the tray, and the EMCON-3 surge puts 0.40 Wh into the tray in 60 s. The airframe requires **70 dB** of isolation from a mast port to its own receiver ports; the geometric path gives 42.0 dB at the GNSS antenna and the airframe's own filters make up the rest with +12.0 / +7.1 dB of margin. EMCON-0 is a relay in the PA supply. TRL 2: nothing has been weighed, traced or swept.

### 1. Mass, row by row

Datum pod nose, x aft, y starboard, z up. The five rows layer 1 ASSUMED are rebuilt from stated class parts; the two LRUs the frame carried as round figures are built up and adjudicated.

**1a. The SDR core** on the forward tray at x 0.20 m:

| Row | kg | Basis |
|---|---:|---|
| Zynq-7020 SoM + carrier + heat spreader | 0.064 | SoM 20 g class + 80 cm^2 carrier at 3.5 kg/m^2 + spreader |
| direct-RF C2 chain (AD9361 module, 0.5 W PA, filters, T/R) | 0.076 | class parts: module, PA board, two band filters + LPF, switch/limiter |
| cluster power conditioning (43 V -> 24/12/5 V, 210 W rated) | 0.222 | 1.25 x EMCON-3 peak 168.0 W at 1200 W/kg + filter + fuses |
| heatsink and ram-air duct for the tray | 0.327 | 17.8 W tray heat at 60 W/kg + duct; `install` re-sizes at +50 C |
| enclosure (2 mm Al box + lid, EMI gasket) and tray plate | 0.576 | 180x120x60 mm shell 0.443 + plate 0.133 |
| **SDR core** | **1.265** | layer 1 ASSUMED 0.850 → +0.415 kg |

The enclosure governs: the 2 mm shell layer 1 drew is 0.428 kg; a 1 mm shell would be 0.214 kg (-0.214). The sink is a class 60 W/kg row on the 17.8 W of steady tray heat until `install` sizes it at +50 °C.

**1b. The mast-gimbal LRU**, per side (F.7A 550 g; the frame 0.60 kg):

| Part | kg | Basis |
|---|---:|---|
| mast LRUs, 3 x 100 g | 0.300 | CITED F.7A |
| pod shell 70 x 120 mm, 2 plies | 0.024 | 341 cm^2 at 0.70 kg/m^2 (lam's twill ply) |
| azimuth drive + encoder | 0.060 | class figure |
| elevation drive | 0.045 | class figure |
| slip ring (power, CAN, 3 coax) | 0.025 | class figure |
| hub, bearings, cradle | 0.030 | ASSUMED |
| pylon fitting on the 4 x M5 pad | 0.035 | ASSUMED |
| pod internal harness | 0.020 | ASSUMED |
| build-up | 0.539 | |
| **adjudicated (+10% growth)** | **0.593** | the frame's figure stands (build-up + allowance within it) |

**1c. The DOM** (F.7A 120 g; the frame 0.30 kg):

| Part | kg | Basis |
|---|---:|---|
| element + feed | 0.015 | class figure |
| SDR front-end LRU (100 g, as a mast's) | 0.100 | CITED F.7A |
| radome 120 x 80 mm, 1.5 mm GRP | 0.118 | 415 cm^2 at 1900 kg/m^3 |
| base plate 2 mm Al on 4 x M4 | 0.061 | computed |
| seal, gasket, fasteners | 0.008 | ASSUMED |
| build-up | 0.302 | |
| **adjudicated (+10% growth)** | **0.332** | the frame's figure is EXCEEDED |

**1d. The closure panel** is the pod's own laid laminate (1.89 kg/m² painted, `fischer26e_lam.POD_CAND`) over the 0.0539 m² aperture plus a 15 mm flange: skin 0.125 + bond 0.005 + frame ring 0.089 + fasteners 0.024 = **0.243 kg** (layer 1 0.25, -0.007).

**1e. The harness delta** is built run by run in section 5: cables 1.436 + connectors 0.138 = **1.574 kg** (layer 1 0.45, +1.124).

**PAYLOAD_ITEMS** (exported, every row with its station):

| Item | kg | x m | y m | z m | Basis |
|---|---:|---:|---:|---:|---|
| SDR core: SoM + carrier | 0.064 | 0.200 | +0.000 | -0.100 | class build-up, section 1a |
| SDR core: C2 chain | 0.076 | 0.200 | +0.000 | -0.100 | class build-up |
| SDR core: power conditioning | 0.222 | 0.200 | +0.000 | -0.100 | sized on 210 W |
| SDR core: heatsink + duct | 0.327 | 0.200 | +0.000 | -0.100 | class; `install` replaces |
| SDR core: enclosure + tray plate | 0.576 | 0.200 | +0.000 | -0.100 | geometry at RHO_AL |
| mast-gimbal LRU, left (adjudicated) | 0.593 | 1.574 | -1.501 | +0.010 | build-up 0.539 + 10% |
| mast-gimbal LRU, right (adjudicated) | 0.593 | 1.574 | +1.501 | +0.010 | build-up 0.539 + 10% |
| DOM LRU (adjudicated) | 0.332 | 2.692 | +0.000 | +0.160 | build-up 0.302 + 10% |
| turret-well closure panel | 0.243 | 0.220 | +0.000 | -0.160 | pod laminate over the aperture |
| coax + CAN + feed harness delta (cables) | 1.436 | 0.956 | +0.000 | +0.000 | run by run, section 5 |
| payload connectors | 0.138 | 0.956 | +0.000 | +0.000 | class, section 5 |
| **payload, this file** | **4.600** | 0.994 | | | the five layer-1 rows: 3.050 → +1.550 kg |

**Mass deltas against `pd.MASS_ITEMS`:**

| Layer-1 row | pd.MASS_BASIS | pd kg | pay kg | Δ kg |
|---|---|---:|---:|---:|
| EW SDR core + power conditioning | layer-1 estimate (this file) | 0.850 | 1.265 | +0.415 |
| mast gimbals (2) | 26E build-up (cited) | 1.200 | 1.186 | -0.014 |
| dorsal dome mast | 26E build-up (cited) | 0.300 | 0.332 | +0.032 |
| turret-well closure panel | layer-1 estimate (this file) | 0.250 | 0.243 | -0.007 |
| cluster coax + CAN + PA feed (harness delta) | layer-1 estimate (this file) | 0.450 | 1.574 | +1.124 |

On layer 1's own statement the deltas put the full-set CG at 22.82% MAC (25.28% published), the aft margin at 19.82% (+2.46%) and the aircraft at 62.962 kg — +1.389 kg against the 26E's mass the closure matched and +0.151 kg against the launcher ceiling 62.812 kg. The mass match is broken: 2 of the 4 forward strings come out (4,700 Wh usable, -21 min of station, first order). Two levers are priced: a 1 mm enclosure (-0.214 kg) and the digital-pod loom F.7A's SDR-front-end-per-mast allows (-0.634 kg). MTOW is not re-bound here; `mass` composes every fit.

**GIMBAL_CG_BOX** (exported): at 0.593 kg the pad's qualified crash moment 9.53 Nm (R-SD-LE-2) allows the LRU's CG 121 mm below the pad (layout 120 mm — inside) and 243 mm fore/aft or sideways of the pad centre; the bolts themselves reach zero margin only at 15.2 m of drop.

### 2. Electrical power at the 12S bus, per EMCON mode

Layer 1's decomposition (`pd.EMCON`, `pd.cluster_power`, `pd.hotel_w`), item by item, with the rails and efficiencies of `fischer26e_sys.RAILS` (24 V at 0.94 for the PAs and servos, 12 V at 0.92 for the core and receive chains, 5 V at 0.90). The converter curve is a fixed 5 W idle plus a proportional loss at the rated efficiency; F.7A's 35% wall-to-RF is read as bus-to-RF.

| Term, W | EMCON-0 | EMCON-1 | EMCON-2 | E2-ALL6 | EMCON-3 |
|---|---:|---:|---:|---:|---:|
| aircraft's own avionics (Jetson, FC/GNSS, servos idle, conversion) | 27.21 | 27.21 | 27.21 | 27.21 | 27.21 |
| mast receive chains, both pods (26E suite, kept) | 30.00 | 30.00 | 30.00 | 30.00 | 30.00 |
| DOM standby (26E, kept) | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 |
| SDR core: Zynq | 4.00 | 4.00 | 4.00 | 4.00 | 4.00 |
| SDR core: C2 chain (AD9361, 0.5 W PA, modem) | 3.00 | 3.00 | 3.00 | 3.00 | 3.00 |
| converter idle (all rails) | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 |
| transmit chains (n × W per mast × duty) | 0.00 | 0.14 | 34.29 | 51.43 | 140.00 |
| gimbal steering servos | 0.00 | 8.00 | 16.00 | 16.00 | 16.00 |
| **POWER_BY_MODE, W at the bus** | **74.21** | **82.35** | **124.50** | **141.64** | **230.21** |
| pd.hotel_w(mode) | 74.21 | 82.35 | 124.50 | 141.64 | 230.21 |
| payload share | 47.00 | 55.14 | 97.29 | 114.43 | 203.00 |
| cold corner, heaters on | 86.21 | 94.35 | 136.50 | 153.64 | 242.21 |

If F.7A's ratio is PA-only, the bus draws a further 3.2 W at EMCON-2 and 10.0 W at EMCON-3 — recorded as an upstream finding against `pd.hotel_w`, measured by R-pay-LE-2. The payload feed carries 1.44 A at 43.2 V in the design mode and 4.67 A at the 36 V soft cut in the surge (fuse **7 A** at the frame's 1.33× rule); each pylon connector 3.67 A at 24 V (fuse 5 A). A mode step EMCON-2 → 3 is +2.94 A and sags the pack 0.032 V; **INRUSH_LIMIT_A = 9.3 A** (2× the surge current) with a soft-start of at least 2 ms on 188 µF; ripple injected on the bus ≤ 0.43 V pk-pk.

### 3. Heat, per mode, split tray / pylon pod / DOM

Electrical minus radiated. The radiated term is n masts × 10 W × duty (EMCON-1: 1 W) — CITED F.7A, the one use of the RF figure. The transmit chain draws 28.57 W per mast at the bus; 6% of it is converter loss in the tray, the rest less the RF is PA heat in the pod (or the DOM for the seventh mast).

| Mode | electrical W | radiated W | tray W | each pod W | DOM W | total W |
|---|---:|---:|---:|---:|---:|---:|
| EMCON-0 SILENT | 47.00 | 0.00 | 14.80 | 13.80 | 4.60 | **47.00** |
| EMCON-1 MINIMAL | 55.14 | 0.05 | 15.29 | 17.60 | 4.60 | **55.09** |
| EMCON-2 NORMAL | 97.29 | 12.00 | 17.82 | 31.43 | 4.60 | **85.29** |
| EMCON-2 ALL-SIX | 114.43 | 18.00 | 18.85 | 36.49 | 4.60 | **96.43** |
| EMCON-3 SURGE | 203.00 | 49.00 | 24.16 | 56.72 | 16.40 | **154.00** |
| EMCON-2, cold corner (heaters on) | 109.29 | 12.00 | 17.82 | 36.43 | 6.60 | **97.29** |

**HEAT_BY_MODE** is exported per mode with this split. The EMCON-3 surge over 60 s is 0.40 Wh in the tray, 0.95 Wh in each pod and 0.27 Wh in the DOM (2.57 Wh, +68.7 W above the design mode); the 0.297 kg sink rises 1.4 K on its thermal mass alone against a 15 K allowance (absorbed). The PA case limit is the frame's junction policy, 110 °C; `install` sets the sink temperature at +50 °C.

### 4. Mounting interfaces

| Drawing | Interface | Station | Fastening | Loads handed (layer 2) | Owner |
|---|---|---|---|---|---|
| **26ELE-PAY-001** | SDR tray + forward module, former turret well | x 0.232 m, z -0.132 m, hung 139 mm ahead of the bulkhead at x 0.371 | hangs from the gimbal bulkhead; bears on neither shell nor panel (R-SD-LE-5) | 565 N fwd + 46 Nm; 283 N down + 39 Nm; 246 N aft per launch; 377 N landing ult | install / lam |
| **26ELE-PAY-002** | mast-gimbal pylon pad, each wing | x 1.574 m, y +/-1.501 m, 120 mm below the wing | 4 x M5 inserts on a 60 mm square (lam's pad); fuse per R-SD-LE-3 | 40 N down (flight ult), 79 N fwd + 9.5 Nm, 0.34 Nm slew (ult); release 40-80 N upward | lam |
| **26ELE-PAY-003** | DOM base, pod crown | x 2.692 m, z +0.160 m | 4 x M4 through a bonded doubler (R-SD-LE-4a) | 27 N pull-through per bolt; 40 N fwd, 1.59 Nm | lam |
| **26ELE-PAY-004** | turret-well closure panel | x 0.220 m, belly, over the 262 mm aperture | 8 x M4 quarter-turn + bonded 15 mm flange (R-SD-LE-7) | 318 Pa both ways; crush-block reaction (`rec`) | lam |

Vibration and shock environment handed to the integrator: launch corner peak 5.87 g along the rail every launch, 6 g landing on the airbag, 13.5 g forward crash ultimate, 0.227 Nm slew reaction per gimbal, mast-pod ground strike at 4.1° of roll (R-SD-LE-3/11).

### 5. Cabling and connectors

Runs are Manhattan-routed from the tray with the frozen loom's routing factor 1.1 and 0.15 m service loops, gauged by `fischer26e_sys.choose_gauge` (3% drop, 10 A/mm²) — the stations are this file's (see the parent-API finding). Coax class LMR-200 class, 4.95 mm: 44 g/m, 0.33 dB/m at 915 MHz as a cable property (the aircraft's own C2 band; the integrator scales it to F.7A's bands), bend radius 25 mm.

| Run | L m | n | kg | gauge / drop / loss |
|---|---:|---:|---:|---|
| tray -> pod_L: 3 x coax (LMR-200 class, 4.95 mm) | 3.58 | 3 | 0.530 | 1.18 dB at 915 MHz |
| tray -> pod_L: 24 V PA/servo feed, AWG 19 | 3.58 | 2 | 0.061 | AWG 19, drop 2.9% |
| tray -> pod_L: CAN-FD pair + stow/inhibit line | 3.58 | 3 | 0.018 | signal gauge |
| tray -> pod_R: 3 x coax (LMR-200 class, 4.95 mm) | 3.58 | 3 | 0.530 | 1.18 dB at 915 MHz |
| tray -> pod_R: 24 V PA/servo feed, AWG 19 | 3.58 | 2 | 0.061 | AWG 19, drop 2.9% |
| tray -> pod_R: CAN-FD pair + stow/inhibit line | 3.58 | 3 | 0.018 | signal gauge |
| tray -> DOM: 1 x coax (LMR-200 class, 4.95 mm) | 3.33 | 1 | 0.164 | 1.10 dB at 915 MHz |
| tray -> DOM: 24 V feed + CAN pair, AWG 24 | 3.33 | 4 | 0.029 | AWG 24, drop 2.6% |
| PDU -> tray: 12S payload feed (7 A fuse), AWG 20 | 1.24 | 2 | 0.017 | AWG 20, drop 1.1% |
| PDU/FC <-> tray: CAN-FD, EMCON-0 line, inhibit, stow (4 signal) | 1.24 | 4 | 0.008 | signal gauge |
| **cables** | 81.4 conductor-m | | **1.436** | |

| Interface | Class | pins | coax | cycles | IP | g |
|---|---|---:|---:|---:|---|---:|
| pylon L: PA/servo feed + CAN + stow/inhibit | circular, size 9, 7-pin | 7 | 0 | 500 | IP67 mated | 18 |
| pylon R: PA/servo feed + CAN + stow/inhibit | circular, size 9, 7-pin | 7 | 0 | 500 | IP67 mated | 18 |
| pylon L: 3 x coax | SMA bulkhead x 3 | 0 | 3 | 500 | IP67 mated | 18 |
| pylon R: 3 x coax | SMA bulkhead x 3 | 0 | 3 | 500 | IP67 mated | 18 |
| DOM: feed + CAN | circular, size 9, 5-pin | 5 | 0 | 500 | IP67 mated | 18 |
| DOM: coax | SMA bulkhead | 0 | 1 | 500 | IP67 mated | 6 |
| tray: 12S feed from the PDU | XT60-class, 7 A fused | 2 | 0 | 500 | IP40 in the pod | 18 |
| tray: aircraft CAN / EMCON-0 / inhibit / stow | circular, size 9, 7-pin | 7 | 0 | 500 | IP40 in the pod | 18 |
| tray: ground-crew key + weight-on-shoe | 2-pin keyed, lanyard | 2 | 0 | 500 | IP67 mated | 6 |

9 interfaces, 0.138 kg of connectors; the 26E's payload loom had 9 runs and 0.184 kg of coax. With F.7A's SDR front-end inside each mast LRU the pod link becomes one coax plus digital pairs and the cables fall to 0.802 kg (-0.634) — priced, not flown.

### 6. Coexistence with the aircraft's own GNSS and C2

The GNSS antenna sits at x 0.42 m dorsal (`fischer26e_sys.X_GNSS_ANT`); the C2 receiver's antenna is on the mast pods (the frozen loom). The path is free space between isotropic reference points at the receiver's band at the geometric separation (`fischer26e_sys.fspl_db`) — the airframe's coupling path, not a payload figure.

| Pair | separation m | band MHz | free-space path dB |
|---|---:|---:|---:|
| GNSS antenna ← nearest mast pod | 1.90 | 1575.42 | 42.0 |
| GNSS antenna ← DOM | 2.27 | 1575.42 | 43.5 |
| C2 receiver on a pod ← DOM | 1.88 | 915.00 | 37.1 |
| C2 receiver on a pod ← other pod | 3.00 | 915.00 | 41.2 |

The mast's conducted 10 W (40 dBm, CITED F.7A) against the stated receiver tolerances (-30 dBm at the GNSS LNA, -20 dBm at the C2 port, class figures) sets what the airframe requires: **ISOLATION_REQ_DB = 70 dB** (70 dB to the GNSS port, 60 dB to the C2 port). The path gives 42.0 / 37.1 dB; the airframe's own filters must add 28.0 / 22.9 dB:

| Receiver | RX_PROTECTION part class | IL dB | rejection dB | g |
|---|---|---:|---:|---:|
| GNSS L1/E1 (FC) | SAW band-pass pre-filter + PIN limiter at the antenna LNA input | 1.2 | 40 | 7 |
| C2 radio (915 MHz) | SAW band-pass + PIN limiter at the receiver port | 2.5 | 30 | 9 |

Margins +12.0 dB (GNSS, met) and +7.1 dB (C2, met); the C2 filter costs 2.5 dB of the radio's -104.0 dBm sensitivity, which `sys` carries. In the GNSS band the payload may not exceed **-68 dBm at its own port** (R-pay-LE-6); its actual out-of-band level is the integrator's number. The masts' own bands are F.7A's and are not restated.

### 7. Hardware safety interlocks

| Line | Sensor | Threshold | Action | Fail-safe state | W |
|---|---|---|---|---|---:|
| TX inhibit on the ground / launcher | weight-on-shoe microswitch AND ground-crew key | shoe loaded OR key out | PA rail contactor open (hardware, in series with EMCON-0) | open = no PA supply | 0.05 |
| EMCON-0 hard line | FC discrete, pulled to inhibit by default | line asserted | PA rail contactor open by relay, not software; SDR keeps receiving | open = no PA supply | 0.45 |
| PA over-temperature | thermistor on each PA case (pods, DOM, C2 PA) | 110 C case (install's junction policy) | that chain's PA rail dropped | open above threshold; latched until reset on the ground | 0.20 |
| pack under-voltage | payload feed voltage at the converter input | < 36.0 V (the pack's soft cut) for 1 s | PA rails dropped; core stays up on the bus | open below threshold | 0.05 |
| gimbal stow before deployment | stow switch per gimbal: az aft, el 0 +/-2 deg | recovery armed AND not stowed | stow commanded on the CAN line; recovery release waits for both stow lines (R-SD-LE-11) | release inhibited until stowed; override by the crew key | 0.20 |
| ground RF-off distance | crew procedure (ops) | ops's figure, from the CITED emitter power only | no radiation with the key out | key out on the ground | 0.00 |

Total 0.95 W, inside the 5 W converter idle layer 1 budgets. EMCON-0 is a relay in the PA supply, not a software state: with the line asserted no PA has supply, whatever the SDR commands.

### 8. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| payload mass, kg | 6.92 | 4.60 | -2.32 | turret + Starlink out; core, panel, LRUs, coax in |
| payload power at the design station, W | 105.00 | 97.29 | -7.71 | EMCON-2 vs camera + sat |
| payload heat at the design station, W | 105.00 | 85.29 | -19.71 | less the RF radiated |
| payload peak power, W | 140.00 | 203.00 | +63.00 | cryo cool-down vs EMCON-3 |
| payload cable mass, kg | 0.18 | 1.44 | +1.25 | RG-316 C2 coax vs 7 LMR-200 + feeds |
| payload interfaces (connector pairs) | 9.00 | 9.00 | +0.00 | sys26e runs vs CONNECTORS |
| payload heat in the pod nose, W | 40.00 | 17.82 | -22.18 | turret/cryo vs the tray |

### 9. Findings

**Parent-API.** `fischer26e_sys.run_length` / `size_run` bind the 26E's station table and have no station argument; the 26E-LE's runs start at the SDR tray, which that table does not hold. Rebuilt here as `run_length()` on this file's stations with `sys26e.choose_gauge`, `awg_area_mm2`, `DENS_CU`, `INSUL_MASS_FACTOR` and `SLEEVE_FACTOR` — the same arithmetic on new endpoints. `fischer26e_sys.c2_budget` binds the 26E's 1 W C2 transmitter; the 26E-LE's own link is `sys`'s. `fischer26e_install.heatsink_size` binds the ESC; the tray's sink is a class row until `install` sizes it.

**Upstream.** `fischer26ele_pd.P_CORE_W` carries the converters as a fixed 5 W idle and reads F.7A's 35% as wall-to-RF; if the ratio is PA-only, `pd.hotel_w` under-reads the bus by 3.2 W at EMCON-2 (124.5 → 127.7 W) and 10.0 W at EMCON-3. The five ASSUMED rows move by +0.415 (core), -0.014 (mast gimbals), +0.032 (DOM), -0.007 (panel) and +1.124 kg (harness): net +1.550 kg, aft margin +2.46%. Not edited; `mass` composes.

### 10. Requirements issued (R-pay-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-pay-LE-1** | Delivered SDR tray (core + enclosure + sink) <= 1.265 kg, weighed; CG within 10 mm of x 0.200 m. Each mast-gimbal LRU <= 0.593 kg and the DOM <= 0.332 kg, weighed; otherwise `mass` re-runs R-LE-CG. |
| **R-pay-LE-2** | Measured electrical input at the 12S bus per mode within 10 % of POWER_BY_MODE: 74.2 / 124.5 / 230.2 W (silent / design / surge); the F.7A 35 % read as bus-to-RF — if PA-only, the surge is +10.0 W and `pd.hotel_w` is re-issued. |
| **R-pay-LE-3** | Tray heat at EMCON-2 <= 17.8 W steady, surge 24.2 W for 60 s (0.40 Wh); each pod 31.4 W / 56.7 W; DOM 4.6 / 16.4 W. `install` holds the PA case <= 110 C at +50 C ground. |
| **R-pay-LE-4** | Converter soft-start holds inrush <= 9.3 A at the feed (t_ss >= 2 ms on 188 uF); feed fuse 7 A, pylon fuses 5 A; ripple injected <= 0.43 V pk-pk at the PDU. |
| **R-pay-LE-5** | Isolation mast port -> GNSS port >= 70 dB at the fundamental and -> C2 port >= 60 dB; the path gives 42.0 / 37.1 dB at 1.90 / 1.88 m, the airframe's filters add 40 / 30 dB: margin +12.0 / +7.1 dB. Tested with a 40 dBm source at the mast port (`mfg` ATP PAY-). |
| **R-pay-LE-6** | The payload's in-band level at 1575.42 MHz at its own port <= -68 dBm (integrator's measurement replaces the ASSUMED -110 dBm desense class). |
| **R-pay-LE-7** | Interlock function test: every line in INTERLOCKS opens the PA contactor within 100 ms; EMCON-0 and the key remove supply with the software held in TX; stow lines inhibit release outside +/-2 deg. Total interlock draw 0.95 W inside the 5 W idle. |
| **R-pay-LE-8** | Mast-gimbal LRU CG inside GIMBAL_CG_BOX: <= 121 mm below the pad (layout 120), <= 243 mm fore/aft and sideways of the pad centre, at <= 0.593 kg; outside it `lam` re-qualifies the pad. |
| **R-pay-LE-9** | Coax runs: 7 x LMR-200 class, 4.95 mm, 1.18 dB per pod run and 1.10 dB to the DOM at 915 MHz (cable property), bend radius >= 25 mm; harness delta 1.574 kg weighed within 5 %. |
| **R-pay-LE-10** | `mass` re-runs R-LE-CG with these rows: +1.550 kg on the statement is +1.81 forward strings; at the 26E's 61.57 kg mass match 2 of 4 strings remain (4,700 Wh, -21 min first order). The digital-pod loom (-0.634 kg) and a 1 mm enclosure (-0.214 kg) are the two levers. |

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3 `pay`: THE RF PAYLOAD AS A PHYSICAL SUBSYSTEM (the `ew` of layers 1-2, D7)
================================================================================================

1. MASS, ROW BY ROW — the layer-1 ASSUMED rows rebuilt from class parts (datum pod nose, x aft, z up)
  1a SDR CORE on the forward tray at x 0.20 m, z -0.10 m
  row                                                          kg   basis
  Zynq-7020 SoM + carrier + heat spreader                   0.064   SoM 20 g class + 80 cm^2 carrier at 3.5 kg/m^2 + spreader
  direct-RF C2 chain (AD9361 module, 0.5 W PA, filters, T/  0.076   class parts: module, PA board, two band filters + LPF, switch/limiter
  cluster power conditioning (43 V -> 24/12/5 V, 210 W rat  0.222   1.25 x EMCON-3 peak 168.0 W at 1200 W/kg + filter + fuses
  heatsink and ram-air duct for the tray                    0.327   17.8 W tray heat at 60 W/kg + duct; `install` re-sizes at +50 C
  enclosure (2 mm Al box + lid, EMI gasket) and tray plate  0.576   180x120x60 mm shell 0.443 + plate 0.133
  SDR CORE                                                  1.265   layer 1 ASSUMED 0.850 -> +0.415 kg

  1b MAST-GIMBAL LRU, per side (F.7A 550 g; frame 0.60 kg)
  mast LRUs, 3 x 100 g                                      0.300   CITED F.7A
  pod shell 70 x 120 mm, 2 plies                            0.024   341 cm^2 at 0.70 kg/m^2 (lam's twill ply)
  azimuth drive + encoder                                   0.060   class figure
  elevation drive                                           0.045   class figure
  slip ring (power, CAN, 3 coax)                            0.025   class figure
  hub, bearings, cradle                                     0.030   ASSUMED
  pylon fitting on the 4 x M5 pad                           0.035   ASSUMED
  pod internal harness                                      0.020   ASSUMED
  build-up                                                  0.539
  ADJUDICATED (build-up + 10% allowance)                    0.593
    the frame's figure stands (build-up + allowance within it); row 'mast gimbals (2)' 1.20 ->
    1.186 kg (-0.014); F.7A's 550 g against the 539 g build-up (-2.0%).

  1c DOM (F.7A 120 g 'element + SDR + base'; frame 0.30 kg)
  element + feed                                            0.015   class figure
  SDR front-end LRU (100 g, as a mast's)                    0.100   CITED F.7A
  radome 120 x 80 mm, 1.5 mm GRP                            0.118   415 cm^2 at 1900 kg/m^3
  base plate 2 mm Al on 4 x M4                              0.061   computed
  seal, gasket, fasteners                                   0.008   ASSUMED
  build-up                                                  0.302
  ADJUDICATED                                               0.332
    the frame's figure is EXCEEDED; row 'dorsal dome mast' 0.30 -> 0.332 kg (+0.032). F.7A's 120
    g omits the radome and the base.

  1d CLOSURE PANEL: the pod's own laid laminate (2 ply/face on 4 mm core, 1.89 kg/m^2 painted) over 0.0539 m^2 + 0.0123 m^2 flange
  skin                            0.125   bond        0.005   frame ring    0.089   fasteners   0.024   PANEL 0.243 kg (layer 1 0.25, -0.007)

  1e HARNESS DELTA: cables 1.436 + connectors 0.138 = 1.574 kg at x 0.96 m (layer 1 0.45, +1.124) — section 5

  PAYLOAD_ITEMS (EXPORT) — every row with its station:
  item                                       kg     x m     y m     z m   basis
  SDR core: SoM + carrier                 0.064   0.200   0.000  -0.100   class build-up, sectio
  SDR core: C2 chain                      0.076   0.200   0.000  -0.100   class build-up
  SDR core: power conditioning            0.222   0.200   0.000  -0.100   sized on 210 W
  SDR core: heatsink + duct               0.327   0.200   0.000  -0.100   class; `install` repla
  SDR core: enclosure + tray plate        0.576   0.200   0.000  -0.100   geometry at RHO_AL
  mast-gimbal LRU, left (adjudicated)     0.593   1.574  -1.501   0.010   build-up 0.539 + 10%
  mast-gimbal LRU, right (adjudicated)    0.593   1.574   1.501   0.010   build-up 0.539 + 10%
  DOM LRU (adjudicated)                   0.332   2.692   0.000   0.160   build-up 0.302 + 10%
  turret-well closure panel               0.243   0.220   0.000  -0.160   pod laminate over the 
  coax + CAN + feed harness delta (cable  1.436   0.956   0.000   0.000   run by run, section 5
  payload connectors                      0.138   0.956   0.000   0.000   class, section 5
  PAYLOAD, this file                      4.600   0.994
  the five layer-1 rows it replaces       3.050   -> +1.550 kg

  MASS DELTAS AGAINST pd.MASS_ITEMS (row, pd.MASS_BASIS, pd kg, pay kg, delta):
    EW SDR core + power conditioning      layer-1 estimate (this file)     0.850   1.265  +0.415
    mast gimbals (2)                      26E build-up (cited)             1.200   1.186  -0.014
    dorsal dome mast                      26E build-up (cited)             0.300   0.332  +0.032
    turret-well closure panel             layer-1 estimate (this file)     0.250   0.243  -0.007
    cluster coax + CAN + PA feed (harnes  layer-1 estimate (this file)     0.450   1.574  +1.124
  On layer 1's statement the deltas move the full-set CG to 22.82% MAC (25.28% published) and
  the aft margin by +2.46% to 19.82% at 62.962 kg; `mass` composes every fit and re-runs
  R-LE-CG. MTOW is NOT re-bound here.
  WHAT IT COSTS THE AIRCRAFT: the closure is mass-matched to the 26E's 61.573 kg (D2/D4) with 4
  forward strings of 0.855 kg / 235 Wh each. The payload grows +1.550 kg = +1.81 strings; 62.962
  kg is +1.389 kg against the 26E's mass and +0.151 kg against the launcher ceiling 62.812. The
  mass match is BROKEN: 2 forward string(s) come out (2 remain), 4,700 Wh usable, -21 min of
  station, first order. `mass` re-runs the closure (R-pay-LE-10).
  The enclosure governs the core: a 2 mm shell is 0.428 kg; at 1 mm it would be 0.214 kg
  (-0.214); `install` decides against the crash case and the EMI need. The harness is governed
  by seven coax of 44 g/m over 3.58 m routed runs; with F.7A's SDR front-end IN each mast LRU
  the pod link is digital and the cables fall to 0.802 kg (-0.634) — priced, not flown (the
  brief's coax-per-mast is flown).

================================================================================================
2. ELECTRICAL POWER AT THE 12S BUS, PER EMCON MODE — layer 1's decomposition, item by item
================================================================================================
  term (W at the 12S bus)                            EMCON-0  EMCON-1  EMCON-2  E2-ALL6  EMCON-3
  aircraft's own avionics (Jetson, FC/GNSS, servos     27.21    27.21    27.21    27.21    27.21
  mast receive chains, both pods (26E suite, kept)     30.00    30.00    30.00    30.00    30.00
  DOM standby (26E, kept)                               5.00     5.00     5.00     5.00     5.00
  SDR core: Zynq                                        4.00     4.00     4.00     4.00     4.00
  SDR core: C2 chain (AD9361, 0.5 W PA, modem)          3.00     3.00     3.00     3.00     3.00
  converter idle (all rails)                            5.00     5.00     5.00     5.00     5.00
  transmit chains: n x W/mast x duty (35% wall-RF)      0.00     0.14    34.29    51.43   140.00
  gimbal steering servos                                0.00     8.00    16.00    16.00    16.00
  POWER_BY_MODE                                        74.21    82.35   124.50   141.64   230.21
  pd.hotel_w(mode)                                     74.21    82.35   124.50   141.64   230.21
  payload share (core, chains, servos)                 47.00    55.14    97.29   114.43   203.00
  cold corner, heaters on                              86.21    94.35   136.50   153.64   242.21
  PA-rail converter efficiency at the load             0.000    0.582    0.855    0.875    0.911
  Rails: 24 V (PA, servos) at 0.94, 12 V (core, receive) at 0.92, 5 V at 0.90 — the frozen
  sys26e.RAILS classes. The converter curve is a fixed idle (5 W, layer 1's budget) plus a
  proportional loss at the rated efficiency. F.7A's 35% is read as BUS-to-RF; if it is PA-only
  the bus draws a further 3.2 W at EMCON-2 and 10.0 W at EMCON-3 (R-pay-LE-2 measures which).

  CURRENTS AND PROTECTION: payload feed 1.44 A at 43.2 V (design), 4.67 A at the 36 V soft cut
  (surge) -> fuse 7 A (1.33 x, install's rule); each pylon connector 3.67 A at 24 V -> fuse 5 A.
  Mode step EMCON-2 -> 3: +2.94 A, pack sag 0.032 V on R_pack 10.9 mohm. Bulk input capacitance
  188 uF holds 0.24 J at 50.4 V; INRUSH_LIMIT_A 9.3 A (2 x the surge current) needs a soft-start
  of >= 2 ms. Ripple injected on the bus <= 0.43 V pk-pk.

================================================================================================
3. HEAT — electrical minus radiated, split tray / pylon pod / DOM (the ONE use of the RF figure)
================================================================================================
  mode                elec W   RF W  tray W  pod W  DOM W  total W   note
  EMCON-0 SILENT       47.00   0.00   14.80  13.80   4.60    47.00   all masts receive-only; 0 W 
  EMCON-1 MINIMAL      55.14   0.05   15.29  17.60   4.60    55.09   one gimbal, 1 W peak, < 5 % 
  EMCON-2 NORMAL       97.29  12.00   17.82  31.43   4.60    85.29   both gimbals, masts A+B, 10 
  EMCON-2 ALL-SIX     114.43  18.00   18.85  36.49   4.60    96.43   both gimbals, all six masts 
  EMCON-3 SURGE       203.00  49.00   24.16  56.72  16.40   154.00   all seven incl. DOM, 70 % du
  EMCON-2, cold corner  109.29  12.00   17.82  36.43   6.60    97.29   + 12 W heaters (F.7A), all heat
  Radiated: n masts x 10 W x duty (EMCON-1: 1 W) — CITED F.7A. The transmit chain draws 28.57 W
  per mast at the bus; 6% of it is converter loss in the TRAY, the rest less the RF is PA heat
  in the POD (or the DOM for the seventh mast). Receive chains (30 W, the 26E suite) and servos
  sit in the pods; DOM standby 5 W in the DOM.
  EMCON-3 SURGE for 60 s: tray 0.40 Wh, each pod 0.95 Wh, DOM 0.27 Wh, total 2.57 Wh (+68.7 W
  above the design mode). The 0.297 kg sink rises 1.4 K over the surge from its thermal mass
  alone (c_p 900 J/kg K) against a 15 K allowance: absorbed. `install` sets the steady sink
  temperature at +50 C and the PA case limit is 110 C (the frame's junction policy).

================================================================================================
4. MOUNTING INTERFACES — stations, fastening, the loads layer 2 hands over, drawing numbers for `mfg`
================================================================================================
  26ELE-PAY-001  SDR tray + forward module, former turret well  [install / lam]
      x 0.232 m, z -0.132 m, hung 139 mm ahead of the bulkhead at x 0.371
      hangs from the gimbal bulkhead; bears on neither shell nor panel (R-SD-LE-5)
      loads: 565 N fwd + 46 Nm; 283 N down + 39 Nm; 246 N aft per launch; 377 N landing ult
  26ELE-PAY-002  mast-gimbal pylon pad, each wing  [lam]
      x 1.574 m, y +/-1.501 m, 120 mm below the wing
      4 x M5 inserts on a 60 mm square (lam's pad); fuse per R-SD-LE-3
      loads: 40 N down (flight ult), 79 N fwd + 9.5 Nm, 0.34 Nm slew (ult); release 40-80 N
      upward
  26ELE-PAY-003  DOM base, pod crown  [lam]
      x 2.692 m, z +0.160 m
      4 x M4 through a bonded doubler (R-SD-LE-4a)
      loads: 27 N pull-through per bolt; 40 N fwd, 1.59 Nm
  26ELE-PAY-004  turret-well closure panel  [lam]
      x 0.220 m, belly, over the 262 mm aperture
      8 x M4 quarter-turn + bonded 15 mm flange (R-SD-LE-7)
      loads: 318 Pa both ways; crush-block reaction (`rec`)
  VIBRATION / SHOCK ENVIRONMENT handed to the integrator:
    launch, corner peak along the rail                      5.871  g, limit, every launch — sd.N_RAIL_PEAK
    landing on the airbag, on the pack and the tray         6.000  g, limit — sd.PACK_G_LAND
    forward crash (USAR.561), ultimate                     13.500  g — sd.N_CRASH_FWD_ULT
    gimbal slew reaction into the pylon                     0.227  Nm per gimbal — sd.T_SLEW
    roll to mast-pod ground strike                          4.104  deg — sd.ROLL_STRIKE_POD_LE (R-SD-LE-3/11)

  GIMBAL_CG_BOX (EXPORT): at the adjudicated 0.593 kg the pad's qualified crash moment 9.53 Nm
  (R-SD-LE-2) allows the LRU CG 121 mm below the pad (layout 120 mm: inside) and 243 mm fore/aft
  or sideways of the pad centre under 6.75 g down. The bolts themselves reach zero margin only
  at 15.18 m of drop (sd.pylon_bolts): the box is set by what `lam` qualifies, not by the
  fasteners.

================================================================================================
5. CABLING AND CONNECTORS — runs from the tray, a stated cable class, the frozen loom's rules
================================================================================================
  run                                                    L m  n     kg   gauge / drop / loss
  tray -> pod_L: 3 x coax (LMR-200 class, 4.95 mm)      3.58  3  0.530   1.18 dB at 915 MHz
  tray -> pod_L: 24 V PA/servo feed, AWG 19             3.58  2  0.061   AWG 19, drop 2.9%, 5.6 A/mm^2
  tray -> pod_L: CAN-FD pair + stow/inhibit line        3.58  3  0.018   signal gauge
  tray -> pod_R: 3 x coax (LMR-200 class, 4.95 mm)      3.58  3  0.530   1.18 dB at 915 MHz
  tray -> pod_R: 24 V PA/servo feed, AWG 19             3.58  2  0.061   AWG 19, drop 2.9%, 5.6 A/mm^2
  tray -> pod_R: CAN-FD pair + stow/inhibit line        3.58  3  0.018   signal gauge
  tray -> DOM: 1 x coax (LMR-200 class, 4.95 mm)        3.33  1  0.164   1.10 dB at 915 MHz
  tray -> DOM: 24 V feed + CAN pair, AWG 24             3.33  4  0.029   AWG 24, drop 2.6%, 5.5 A/mm^2
  PDU -> tray: 12S payload feed (7 A fuse), AWG 20      1.24  2  0.017   AWG 20, drop 1.1%, 9.0 A/mm^2
  PDU/FC <-> tray: CAN-FD, EMCON-0 line, inhibit, stow  1.24  4  0.008   signal gauge
  cables                                                81.4     1.436   conductor-metres / kg
  Coax class LMR-200 class, 4.95 mm: 44 g/m, 0.33 dB/m at 915 MHz (the aircraft's own C2 band, a
  CABLE property — the integrator scales it to F.7A's bands), bend radius 25 mm. Routing factor
  1.1, service loops 0.15 m each end, gauge by sys26e.choose_gauge (3% drop, 10 A/mm^2).
  CONNECTORS (EXPORT):
  interface                               class                    pins coax cycles  IP          kg
  pylon L: PA/servo feed + CAN + stow/inhicircular, size 9, 7-pin     7    0    500  IP67 mated  0.018
  pylon R: PA/servo feed + CAN + stow/inhicircular, size 9, 7-pin     7    0    500  IP67 mated  0.018
  pylon L: 3 x coax                       SMA bulkhead x 3            0    3    500  IP67 mated  0.018
  pylon R: 3 x coax                       SMA bulkhead x 3            0    3    500  IP67 mated  0.018
  DOM: feed + CAN                         circular, size 9, 5-pin     5    0    500  IP67 mated  0.018
  DOM: coax                               SMA bulkhead                0    1    500  IP67 mated  0.006
  tray: 12S feed from the PDU             XT60-class, 7 A fused       2    0    500  IP40 in the 0.018
  tray: aircraft CAN / EMCON-0 / inhibit /circular, size 9, 7-pin     7    0    500  IP40 in the 0.018
  tray: ground-crew key + weight-on-shoe  2-pin keyed, lanyard        2    0    500  IP67 mated  0.006
  9 interfaces, 0.138 kg; HARNESS DELTA 1.574 kg against layer 1's 0.45 (+1.124); the 26E's payload loom had 9 runs, 0.184 kg of coax.

================================================================================================
6. COEXISTENCE WITH THE AIRCRAFT'S OWN GNSS AND C2 — the airframe's coupling path and what it requires
================================================================================================
  GNSS antenna at x 0.42 m, z +0.14 m (sys26e.X_GNSS_ANT, dorsal); the C2 receiver's antenna is
  on the mast pods (sys26e's loom). Emitters: the two pods at x 1.57 m, y +/-1.50 m and the DOM
  at x 2.69 m.
  pair                                      sep m  band MHz  free-space dB
  GNSS <- nearest pod                        1.90   1575.42           42.0
  GNSS <- DOM                                2.27   1575.42           43.5
  C2 on a pod <- DOM                         1.88    915.00           37.1
  C2 on a pod <- other pod                   3.00    915.00           41.2
  The path is free space between isotropic reference points at the RECEIVER's band
  (sys26e.fspl_db at the geometric separation) — the airframe's number. The mast's conducted 10
  W (40 dBm, CITED F.7A) against the stated receiver tolerances (-30 dBm at the GNSS LNA, -20
  dBm at the C2 port, both class figures) sets the isolation the airframe REQUIRES:
  ISOLATION_REQ (EXPORT), mast port -> GNSS port              70.0 dB   path 42.0, filter must add 28.0
  ISOLATION_REQ, mast port -> C2 port                         60.0 dB   path 37.1, filter must add 22.9
  governing ISOLATION_REQ_DB                                  70.0 dB
  RX_PROTECTION (EXPORT) — what the airframe fits on its OWN receivers:
    GNSS L1/E1 (FC)       SAW band-pass pre-filter + PIN limiter at thIL 1.2 dB, rej 40 dB, 7 g
    C2 radio (915 MHz)    SAW band-pass + PIN limiter at the receiver IL 2.5 dB, rej 30 dB, 9 g
  Margins with the filters: GNSS +12.0 dB (MET), C2 +7.1 dB (MET); the C2 filter costs 2.5 dB of
  the radio's -104.0 dBm sensitivity (sys26e) — `sys` carries it in the aircraft's own budget.
  IN the GNSS band the payload may not exceed -68 dBm at its own port (desense class -110 dBm +
  the path); the payload's actual out-of-band level is the INTEGRATOR's number and replaces this
  requirement's class input. The masts' own bands are F.7A's and are not restated here.

================================================================================================
7. HARDWARE SAFETY INTERLOCKS — sensor, threshold, action, fail-safe state, power
================================================================================================
  TX inhibit on the ground / launcher  (0.05 W)
      sensor: weight-on-shoe microswitch AND ground-crew key; threshold: shoe loaded OR key out
      action: PA rail contactor open (hardware, in series with EMCON-0); fail-safe: open = no PA
      supply
  EMCON-0 hard line  (0.45 W)
      sensor: FC discrete, pulled to inhibit by default; threshold: line asserted
      action: PA rail contactor open by relay, not software; SDR keeps receiving; fail-safe:
      open = no PA supply
  PA over-temperature  (0.20 W)
      sensor: thermistor on each PA case (pods, DOM, C2 PA); threshold: 110 C case (install's
      junction policy)
      action: that chain's PA rail dropped; fail-safe: open above threshold; latched until reset
      on the ground
  pack under-voltage  (0.05 W)
      sensor: payload feed voltage at the converter input; threshold: < 36.0 V (the pack's soft
      cut) for 1 s
      action: PA rails dropped; core stays up on the bus; fail-safe: open below threshold
  gimbal stow before deployment  (0.20 W)
      sensor: stow switch per gimbal: az aft, el 0 +/-2 deg; threshold: recovery armed AND not
      stowed
      action: stow commanded on the CAN line; recovery release waits for both stow lines
      (R-SD-LE-11); fail-safe: release inhibited until stowed; override by the crew key
  ground RF-off distance  (0.00 W)
      sensor: crew procedure (ops); threshold: ops's figure, from the CITED emitter power only
      action: no radiation with the key out; fail-safe: key out on the ground
  Total 0.95 W, inside the 5 W converter idle layer 1 budgets (yes). EMCON-0 is a relay in the
  PA supply, not a software state: with the line asserted no PA has supply, whatever the SDR
  commands.

================================================================================================
8. DELTA AGAINST THE 26E — 26E live from the frozen layers, 26E-LE from this file
================================================================================================
  quantity                                           26E    26E-LE     delta   cause
  payload mass, kg                                  6.92      4.60     -2.32   turret + Starlink out; core, panel, LRUs, coax in
  payload power at the design station, W          105.00     97.29     -7.71   EMCON-2 vs camera + sat
  payload heat at the design station, W           105.00     85.29    -19.71   less the RF radiated
  payload peak power, W                           140.00    203.00    +63.00   cryo cool-down vs EMCON-3
  payload cable mass, kg                            0.18      1.44     +1.25   RG-316 C2 coax vs 7 LMR-200 + feeds
  payload interfaces (connector pairs)              9.00      9.00     +0.00   sys26e runs vs CONNECTORS
  payload heat in the pod nose, W                  40.00     17.82    -22.18   turret/cryo vs the tray

================================================================================================
PARENT-API FINDING
================================================================================================
  fischer26e_sys.run_length / size_run bind sys26e.STATIONS (the 26E's PDU, turret, Starlink,
  pods, dome) and have no station argument; the 26E-LE's runs start at the SDR tray
  (pd.X_SDR_CORE), which the frozen table does not hold. Rebuilt here as run_length() on this
  file's STATIONS and power_run_mass() from sys26e.choose_gauge, awg_area_mm2, DENS_CU,
  INSUL_MASS_FACTOR, SLEEVE_FACTOR — the same arithmetic on new endpoints. The pods' and DOM's
  stations are the frame's; the GNSS and PDU stations are sys26e's.
  fischer26e_sys.c2_budget binds P_C2_TX_DBM (1 W) and the 26E's mast figures; the 26E-LE's own
  C2 chain is pd.LINK_TX_RF_W (0.5 W, F.7LE). Not wrapped here: the aircraft's own link budget
  is `sys`'s (D7).
  fischer26e_install.heatsink_size / heatsink_mass bind the ESC's loss and footprint; the tray's
  sink is carried as a class W/kg row until `install` sizes it at the +50 C ground case.

================================================================================================
UPSTREAM FINDING
================================================================================================
  fischer26ele_pd.P_CORE_W carries the converters as a fixed 5 W idle and reads F.7A's 35% as
  wall-to-RF. If the page's ratio is PA-only, pd.hotel_w under-reads the bus by 3.2 W at EMCON-2
  (124.5 -> 127.7 W) and 10.0 W at EMCON-3; POWER_BY_MODE reproduces pd.hotel_w on the
  wall-to-RF reading and R-pay-LE-2 measures which holds. Not edited; recorded.
  fischer26ele_pd.SDR_CORE_ITEMS (0.85 kg ASSUMED) -> 1.265 kg here (+0.415); M_WELL_CLOSURE
  0.25 -> 0.243 (-0.007); M_HARNESS_DELTA 0.45 -> 1.574 (+1.124); 'mast gimbals (2)' 1.20 ->
  1.186 (-0.014); 'dorsal dome mast' 0.30 -> 0.332 (+0.032): net +1.550 kg on the statement, aft
  margin +2.46%. `mass` composes; layer 1 is not edited.

================================================================================================
9. REQUIREMENTS ISSUED (R-pay-LE-n) — each with its acceptance number
================================================================================================
  R-pay-LE-1    Delivered SDR tray (core + enclosure + sink) <= 1.265 kg, weighed; CG within 10
               mm of x 0.200 m. Each mast-gimbal LRU <= 0.593 kg and the DOM <= 0.332 kg,
               weighed; otherwise `mass` re-runs R-LE-CG.
  R-pay-LE-2    Measured electrical input at the 12S bus per mode within 10 % of POWER_BY_MODE:
               74.2 / 124.5 / 230.2 W (silent / design / surge); the F.7A 35 % read as bus-to-RF
               — if PA-only, the surge is +10.0 W and `pd.hotel_w` is re-issued.
  R-pay-LE-3    Tray heat at EMCON-2 <= 17.8 W steady, surge 24.2 W for 60 s (0.40 Wh); each pod
               31.4 W / 56.7 W; DOM 4.6 / 16.4 W. `install` holds the PA case <= 110 C at +50 C
               ground.
  R-pay-LE-4    Converter soft-start holds inrush <= 9.3 A at the feed (t_ss >= 2 ms on 188 uF);
               feed fuse 7 A, pylon fuses 5 A; ripple injected <= 0.43 V pk-pk at the PDU.
  R-pay-LE-5    Isolation mast port -> GNSS port >= 70 dB at the fundamental and -> C2 port >=
               60 dB; the path gives 42.0 / 37.1 dB at 1.90 / 1.88 m, the airframe's filters add
               40 / 30 dB: margin +12.0 / +7.1 dB. Tested with a 40 dBm source at the mast port
               (`mfg` ATP PAY-).
  R-pay-LE-6    The payload's in-band level at 1575.42 MHz at its own port <= -68 dBm
               (integrator's measurement replaces the ASSUMED -110 dBm desense class).
  R-pay-LE-7    Interlock function test: every line in INTERLOCKS opens the PA contactor within
               100 ms; EMCON-0 and the key remove supply with the software held in TX; stow
               lines inhibit release outside +/-2 deg. Total interlock draw 0.95 W inside the 5
               W idle.
  R-pay-LE-8    Mast-gimbal LRU CG inside GIMBAL_CG_BOX: <= 121 mm below the pad (layout 120),
               <= 243 mm fore/aft and sideways of the pad centre, at <= 0.593 kg; outside it
               `lam` re-qualifies the pad.
  R-pay-LE-9    Coax runs: 7 x LMR-200 class, 4.95 mm, 1.18 dB per pod run and 1.10 dB to the
               DOM at 915 MHz (cable property), bend radius >= 25 mm; harness delta 1.574 kg
               weighed within 5 %.
  R-pay-LE-10   `mass` re-runs R-LE-CG with these rows: +1.550 kg on the statement is +1.81
               forward strings; at the 26E's 61.57 kg mass match 2 of 4 strings remain (4,700
               Wh, -21 min first order). The digital-pod loom (-0.634 kg) and a 1 mm enclosure
               (-0.214 kg) are the two levers.

  selfcheck: 392 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * SDR core class parts: SoM 20 g, carrier 80 cm^2 at 3.5 kg/m^2, AD9361 module 40 g,
  PA/filters/switch 36 g
      no part is on a bench; the integrator's measured LRU masses replace each row (R-pay-LE-1)
  * converters at 1200 W/kg rated 1.25 x the EMCON-3 peak; bulk capacitance 188 uF; soft-start
  at 2 x the surge current; 1 % ripple rule
      class figures and design rules; the converter's data sheet replaces them
  * the rail efficiencies are sys26e.RAILS' (0.94/0.92/0.90) and F.7A's 35% is read as bus-to-RF
      the one interpretation of F.7A's ratio; R-pay-LE-2 measures it
  * heatsink 60 W/kg forced air, 15 K surge rise allowance, duct 30 g
      `install` sizes the sink at the +50 C ground case and replaces the row
  * enclosure 180x120x60 mm at 2 mm, tray plate 200x140 mm at 1.5 mm
      layer 1's box; `loft` packs it, `install` details it
  * gimbal LRU: pod 120 mm long in two plies, drives 60/45 g, slip ring 25 g,
  hub/fitting/harness 85 g, 10% growth
      class parts; F.7A gives only the 100 g mast LRU and the 550 g total
  * DOM: 1.5 mm GRP radome at 1900 kg/m^3, 2 mm Al base, element 15 g
      class parts around F.7A's 120 g; the frame's 0.30 kg is the adjudicated figure
  * closure panel: the pod's laid laminate + paint, a 20x2 mm Al frame ring, 8 quarter-turns at
  3 g
      `lam` lays it (R-SD-LE-7)
  * coax LMR-200 class, 4.95 mm: 44 g/m, 0.33 dB/m at 915 MHz, 25 mm bend; one coax per mast;
  connector classes and masses
      datasheet class; the integrator's part numbers replace them
  * receiver tolerances: GNSS LNA -30 dBm out-of-band, -110 dBm in-band; C2 blocking -20 dBm;
  filters 40/30 dB rejection
      class figures; the receivers' data sheets and a swept filter replace them (R-pay-LE-5/6)
  * interlock parts: contactor coil 0.45 W, sensors 0.05 W, stow window +/-2 deg
      class figures; `sys` carries the lines in the FHA
  * the PA case limit is the frame's junction policy (T_J_SILICON - T_J_MARGIN) applied to a PA
  case
      a policy transfer; `install` sets the sink temperature

================================================================================================
NOT IN THIS MODULE — out of scope (D7) or the next ones
================================================================================================
  - every radiating figure of the payload (CITED F.7A / F.7LE where a page states one);
  steering; use
  - the sink at +50 C, the tray as a structure, the nose bus (install); the pod's cold corner
  (env)
  - the composed statement with these rows and the growth gates (mass); the aircraft's own C2
  link and FHA (sys)
  - the pylon pad, the DOM doubler and the panel laminate (lam); the ATP PAY- lines (mfg)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
