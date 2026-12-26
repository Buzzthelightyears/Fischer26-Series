<a id="fischer26e-mass"></a>
<!-- page: /chapters/fischer26e-mass.html | slug: fischer26e-mass -->

```yaml
id: "F.E-MASS"
title: Fischer 26E — The Composed Weight Statement, CG, Mission Re-run and Growth
cluster: FISCHER26
source: /chapters/fischer26e-mass.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-PROP", "F.E-INSTALL", "F.E-DYN", "F.E-ISR", "F.E-REC", "F.E-SYS", "F.E-FLUTTER", "F.E-ENV", "F.E-LAM", "F.E-LOFT", "F.E-OPS"]
related: ["F.E-MFG", "F.E-FCS"]
influences: ["F.E-PD", "F.E-SD", "F.E-OPS", "F.E-REC", "F.E-LOFT", "F.E-DYN"]
status: reference
trl: 2
```

## Fischer 26E — The Composed Weight Statement, CG, Mission Re-run and Growth

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-mass.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-MASS

*Summary:* Layer 1 (re-baseline 2) sized the 26E at 65.08 kg for 1.5 h on station, carrying every v1 layer-3 build-up as a CITED snapshot. The layer-3 modules (`prop`, `install`, `dyn`, `isr`, `rec`, `sys`, `flutter`, `env`, `lam`, `loft`, `ops`) have been re-run on that aircraft. This page composes them: every `pd.MASS_ITEMS` row is decomposed into parts built from layer-1 symbols, each build-up replaces the part it owns exactly once, conflicting claims are adjudicated and the rejected alternative is published, the composed aircraft is flown through layer 1's own mission, launch and recovery functions — and the snapshot values layer 1 must carry next are published with the fixed point they give. Computed by `fischer26e_mass.py`; this page is generated from it.

> **KEY TAKEAWAY:** Composed, the re-baselined 26E weighs **65.11 kg, +0.03 kg (+0.0%) on layer 1's 65.08 kg** — inside the 2% convergence band (largest row movements: `loft` +0.17 kg, `lam` -0.17 kg, `rec` +0.03 kg, `prop` -0.00 kg). At that mass the aircraft holds **1.59 h on station against 1.5 h — MET** (a margin of 328 s; +1.0 min against the 1.575 h design point pd sizes the pack for; on `prop`'s motor/ESC chain, A-48 — the rejected U11 chain gives 1.591 h); growing the pack at the frozen wing closes at +0 strings (65.11 kg). Closing the loop, with the implied snapshots in its loop, pd.size_design() closes 1.5 h at 64.85 kg on a 4.69 m² wing with a 12S20P pack. The governing aft static margin is **+6.93%** against the 5% gate (MET; the pack to x 0.606 m, +46 mm, restores it). `ops`'s launcher at its corner launches the composed aircraft inside every gate. Of the growth budget layer 1 left, the first gate to go was **static-margin gates at +0.46 kg** (growth at the empennage).

### 1. The composed weight statement

Full set, `loft`'s as-packed stations. The owner column names the module(s) whose build-up replaced a part of the row.

| `pd.MASS_ITEMS` row | layer 1 (kg) | composed (kg) | Δ (kg) | owner | x (m) |
|---|---:|---:|---:|---|---:|
| wing structure incl. ailerons | 16.073 | 16.073 | +0.000 | lam | 1.566 |
| fuselage pod | 5.155 | 5.155 | +0.000 | lam, loft | 1.389 |
| tail booms + empennage | 5.799 | 5.799 | +0.000 | lam | 3.421 |
| motor + ESC + propeller + mount | 2.086 | 2.084 | -0.002 | install, prop | 2.751 |
| battery pack, as built | 17.125 | 17.125 | +0.000 | env, install | 0.560 |
| pack mounting + crash retention | 0.392 | 0.392 | -0.000 | install | 0.560 |
| gimbal (cooled-MWIR zoom, or salvage fit) | 3.974 | 3.974 | -0.000 | isr | 0.220 |
| Starlink Mini + mount | 1.260 | 1.260 | +0.000 | — | 0.390 |
| mast gimbals (2) | 1.200 | 1.200 | +0.000 | — | 1.552 |
| dorsal dome mast | 0.300 | 0.300 | +0.000 | — | 2.076 |
| avionics (Jetson, FC, GNSS, air data, ID set, MANET radio) | 1.030 | 1.030 | +0.000 | — | 0.890 |
| harness | 2.103 | 2.103 | +0.000 | ops, sys | 1.377 |
| servos + linkages | 0.900 | 0.900 | +0.000 | dyn | 2.853 |
| recovery system (canopy, bag, airbag) | 7.261 | 7.289 | +0.029 | rec | 2.180 |
| catapult shoe | 0.250 | 0.250 | +0.000 | — | 1.396 |
| heaters (pitot, gimbal hold) | 0.172 | 0.172 | +0.000 | env | 0.560 |
| **MTOW, full set** | **65.079** | **65.106** | **+0.027** | | 1.448 |

Every substituted part, built from layer-1 symbols so the decomposition moves when layer 1 moves:

| row | part | layer 1 (kg) | owner | composed (kg) | Δ (kg) | basis |
|---|---|---:|---|---:|---:|---|
| wing structure incl. ailerons | wing structure, ailerons, balance | 16.073 | lam | 16.073 | +0.000 | CALCULATED |
| fuselage pod | pod shell, frames, carry-through, bulkheads (pd: incl. fillet) | 5.155 | lam | 4.982 | -0.173 | CALCULATED |
| fuselage pod | pod stretch to loft's length, +0.000 m | 0.000 | loft | 0.000 | +0.000 | CALCULATED |
| fuselage pod | pod shell on loft's drawn area (lam's cited area corrected) | 0.000 | loft | -0.055 | -0.055 | CALCULATED |
| fuselage pod | wing-body fillet | 0.000 | loft | 0.228 | +0.228 | CALCULATED |
| tail booms + empennage | booms, h-tail, fins, balance | 5.799 | lam | 5.799 | +0.000 | CALCULATED |
| motor + ESC + propeller + mount | motor (R-PD-MOTOR, torque-scaled) | 1.379 | prop | 1.376 | -0.003 | CALCULATED |
| motor + ESC + propeller + mount | propeller | 0.129 | prop | 0.129 | +0.000 | CALCULATED |
| motor + ESC + propeller + mount | ESC heatsink + ram duct | 0.167 | install | 0.167 | +0.000 | CALCULATED |
| motor + ESC + propeller + mount | mount: plate, standoffs, bolts, motor bulkhead | 0.211 | install | 0.212 | +0.001 | CALCULATED |
| battery pack, as built | pack overhead: holders, interconnect, BMS, enclosure, foam, film, potting | 2.245 | install | 2.245 | +0.000 | CALCULATED |
| battery pack, as built | pack foam beyond install's thickness | 0.000 | env | 0.000 | +0.000 | CALCULATED |
| pack mounting + crash retention | keel (lam) + rails, straps, latches (install) | 0.392 | install | 0.392 | -0.000 | CALCULATED |
| gimbal (cooled-MWIR zoom, or salvage fit) | turret | 3.974 | isr | 3.974 | -0.000 | CALCULATED |
| harness | loom: power, signal, coax, install's propulsion bus (sys.HARNESS_MASS_KG) | 2.073 | sys | 2.073 | +0.000 | CALCULATED |
| harness | ground-power umbilical connector | 0.030 | ops | 0.030 | +0.000 | ESTIMATED |
| servos + linkages | servos + linkages | 0.900 | dyn | 0.900 | +0.000 | CALCULATED |
| recovery system (canopy, bag, airbag) | canopy, lines, reefing, bag, airbag, turret-station item | 7.261 | rec | 7.289 | +0.029 | CALCULATED |
| heaters (pitot, gimbal hold) | pitot, window, turret film, controller | 0.172 | env | 0.172 | +0.000 | ESTIMATED |

### 2. Delta by module, against each module's own published figure

| module | as composed (kg) | published (kg) | symbol |
|---|---:|---:|---|
| `lam` | -0.173 | -0.279 | lam.MASS_DELTA_TOTAL (incl. its keel, rejected here, and its motor bulkhead, removed) |
| `loft` | +0.173 | -1.809 | loft.POD_MASS_DELTA (its whole areal pod, rejected; its length and fillet kept) |
| `install` | +0.001 | -0.002 | install.PACK_GROUP_DELTA + MOTOR_GROUP_DELTA (incl. prop's motor and blade; excl. the bus, which install publishes against no row) |
| `prop` | -0.003 | -0.003 | prop.PROP_MASS_DELTA + MOTOR_MASS_DELTA (propeller and motor parts) |
| `dyn` | +0.000 | +0.000 | dyn.ACTUATION_MASS_DELTA |
| `sys` | +0.000 | +0.000 | sys.HARNESS_DELTA_KG (install's bus inside, as install builds it) |
| `env` | +0.000 | +0.000 | env.HEATER_ROW_DELTA_KG + FOAM_MASS_DELTA |
| `isr` | -0.000 | -0.000 | isr.GIMBAL_MASS_DELTA_N6 |
| `rec` | +0.029 | +0.029 | rec.DELTA_REC (at rec's own converged mass) |
| `ops` | +0.000 | +0.000 | ops.DELTA_HARNESS |
| **total** | **+0.027** | | composed − layer 1 |

| basis | layer 1 (kg) | share | composed (kg) | share |
|---|---:|---:|---:|---:|
| CALCULATED | 14.880 | 22.9% | 60.664 | 93.2% |
| CITED | 45.840 | 70.4% | 1.260 | 1.9% |
| ESTIMATED | 2.730 | 4.2% | 2.932 | 4.5% |
| ALLOCATED | 1.629 | 2.5% | 0.250 | 0.4% |

### 3. Adjudications

Where two modules claim the same hardware, one is adopted and the other is published with its difference (rejected − adopted):

| item | claimants | decision | rejected alternative | Δ (kg) |
|---|---|---|---|---:|
| wing row | lam, flutter | ADOPTED lam | flutter M_WING_TOTAL | -0.001 |
| tail row | lam, flutter | ADOPTED lam | flutter M_TAIL_TOTAL | -0.000 |
| pod row | lam (laminate), loft (length, fillet, own areal pod), rec (bay stretch) | ADOPTED lam's laminate on loft's length and drawn area + loft's fillet | loft POD_MASS_LOFT | -1.809 |
| pack mounting (A-8/A-9 closed by lam + install) | install (hardware), lam (keel, frames) | ADOPTED install.PACK_STRUCT_MASS = lam.M_KEEL_LAM + install.M_PACK_HARDWARE | lam's retention frames added to the mounting row as well | +0.166 |
| motor bulkhead | install (motor row), lam (pod row) | ADOPTED install | lam's pusher/motor bulkhead | -0.039 |
| propeller | prop, install (inside its motor group) | ADOPTED prop | install PROP_MASS_INST | +0.000 |
| motor | prop (R-PD-MOTOR solved), pd (torque rule) | ADOPTED prop | pd MOTOR_MASS | +0.003 |
| ESC heatsink + ram duct | install (ITEMS), pd (ESC_HEATSINK_MASS snapshot) | ADOPTED install, REPLACING pd's part | v1 mass: install's figure ADDED on top | +0.167 |
| pack group (pack + mounting rows) | install | ADOPTED install's build-up | layer 1's 0.869 cell fraction + 0.0229 mount fraction | -0.000 |
| propulsion bus (A-45 closed by sys) | install (bus group, owner of the rule), sys (the loom) | ADOPTED sys.HARNESS_COMPOSED_KG: sys's loom carries install's cable as install builds it | install's HV bus row added on top | +1.072 |
| 12S avionics feed | install (bus group), sys (pack -> PDU hotel feed) | ADOPTED sys | install's feed added as well | +0.004 |
| harness loom architecture (R-SYS-16) | sys | ADOPTED the centralised 8 V loom (drawn) | sys's 24 V remote-regulation loom | +0.000 |
| ground-power umbilical | ops (in pd's harness row) | ADOPTED ops | v1 mass: ops's +0.03 added to the row | +0.030 |
| pack heater film | install (pack module), env (heater power) | ADOPTED install | env's ENV_MASS_ROWS film line added to the heater row | +0.084 |
| pack foam | install (foam row at env's thickness), env (delta on it) | ADOPTED install's foam row, env's delta on it | removing install's whole foam row | -0.049 |
| servos | dyn (row), flutter (modal point masses) | ADOPTED dyn | flutter 5 x SERVO_EACH | -0.000 |
| gimbal row | isr (a band of three turrets) | ADOPTED isr GIMBAL_MASS_N6 (R-ISR-6 closed) | isr GIMBAL_MASS_ZOOM | +4.052 |
| Starlink cold radome box | env (kit) | NOT in the baseline (a theatre kit) | fitted | +0.038 |
| recovery row | rec | ADOPTED rec, RE-CONVERGED at the composed mass | rec M_REC (at rec's own suspended mass) | +0.000 |

### 4. CG envelope against layer 2's neutral point (42.80% MAC)

| fit | L1 kg | L1 CG %MAC | composed kg | composed CG %MAC | SM |
|---|---:|---:|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 65.08 | 25.19% | 65.11 | 25.27% | +17.53% |
| salvage EO gimbal, Starlink, masts, dome | 62.30 | 32.95% | 62.33 | 33.02% | +9.77% |
| full set, masts removed (workshop swap) | 63.58 | 24.49% | 63.61 | 24.57% | +18.23% |
| salvage gimbal, masts removed | 60.80 | 32.40% | 60.83 | 32.49% | +10.31% |
| full set, no Starlink (LOS-only sortie) | 63.82 | 28.15% | 63.85 | 28.23% | +14.57% |
| salvage gimbal, no Starlink, masts removed | 59.54 | 35.73% | 59.57 | 35.81% | +6.99% |

Composed envelope 24.57% .. 35.81% MAC on the row stations (servos at `dyn`'s surfaces); on `dyn`'s element model the most-aft fit is at 35.87%; the governing aft margin is +6.93% against 5%, forward margin +18.23% against 30%. On `loft`'s stretched-pod neutral point (42.84%) the aft margin is +7.03%.

| revisions | full-set MTOW (kg) | most-aft SM |
|---|---:|---:|
| layer 1 (no revision) | 65.079 | +7.07% |
| lam alone | 64.979 | +7.03% |
| loft alone | 65.252 | +7.08% |
| install alone | 65.080 | +7.07% |
| prop alone | 65.076 | +7.08% |
| dyn alone | 65.079 | +7.07% |
| sys alone | 65.079 | +7.07% |
| env alone | 65.079 | +7.07% |
| isr alone | 65.079 | +7.07% |
| rec alone | 65.108 | +7.02% |
| ops alone | 65.079 | +7.07% |
| ALL composed | 65.106 | +6.99% |

### 5. The mission at the composed mass

`pd.endurance_at()` at the design point, frozen wing and pack (4,700 Wh usable). `prop`'s BEMT efficiency (0.788 cruise) and shaft map enter through `prop.run_pd_with()`; `sys`'s station hotel is 183.5 W. Layer 1's own 1.595 h is reproduced exactly at its inputs.

| chain | at 65.08 kg (h) | at 65.11 kg (h) | V TAS (m/s) | P (W) |
|---|---:|---:|---:|---:|
| layer 1: pd eta, pd shaft table, pd hotel | 1.59 | 1.59 | 20.06 | 1,368 |
| prop's BEMT eta + shaft map, pd U11 motor, pd hotel | 1.59 | 1.59 | 20.06 | 1,368 |
| REJECTED A-48: prop eta + map, pd U11 motor, sys hotel | 1.59 | 1.59 | 20.06 | 1,368 |
| prop eta + map + prop's motor/ESC losses, sys hotel | 1.59 | 1.59 | 20.06 | 1,368 |

The 1.5 h mission at the composed mass needs 4,563 Wh usable (+137 Wh on the frozen pack); each further kilogram costs -3.47 min. Pack growth at the frozen wing:

| pack | MTOW (kg) | usable (Wh) | on station (h) |
|---|---:|---:|---:|
| 12S20P | 65.11 | 4,700 | 1.591 |

### 6. Next pd iteration — the snapshots the composed statement implies

Each value is the composed row divided by what layer 1 multiplies it by, so `pd._mass_rows()` with these values reproduces the composed statement at the frozen geometry (asserted in the module's selfcheck).

| pd symbol | pd now | implied | Δ | owner |
|---|---:|---:|---:|---|
| `WING_KG_M2` | 3.4197 | 3.4198 | +0.0001 | lam |
| `BOOM_TAIL_KG_M2` | 4.6907 | 4.6907 | +0.0000 | lam |
| `POD_MASS_REF` | 5.1548 | 5.1548 | +0.0000 | lam+loft |
| `POD_L_REF` | 2.7536 | 2.7536 | +0.0000 | loft |
| `POD_SHELL_KG_M` | 1.4728 | 1.4728 | -0.0000 | lam |
| `POD_AFT_OF_TE` | 0.5990 | 0.5990 | +0.0000 | loft |
| `PROP_MASS` | 0.1287 | 0.1287 | +0.0000 | prop |
| `ESC_HEATSINK_MASS` | 0.1668 | 0.1668 | +0.0000 | install |
| `MOTOR_GROUP_MASS_U11` | 1.4868 | 1.4861 | -0.0007 | install+prop |
| `PACK_CELL_FRAC` | 0.8689 | 0.8689 | -0.0000 | install+env |
| `STRUCT_PACK_FRAC` | 0.0229 | 0.0229 | -0.0000 | install |
| `GIMBAL_MASS` | 3.9742 | 3.9742 | -0.0000 | isr |
| `HARNESS_MASS` | 2.1030 | 2.1031 | +0.0001 | sys+install+ops |
| `SERVO_MASS` | 0.9000 | 0.9000 | +0.0000 | dyn |
| `REC_FRAC` | 0.1120 | 0.1120 | -0.0000 | rec |
| `HEATER_MASS` | 0.1718 | 0.1718 | +0.0000 | env |
| `ETA_PROP_CRUISE` | 0.7878 | 0.7878 | +0.0000 | prop |
| `ETA_PROP_CLIMB` | 0.6893 | 0.6887 | -0.0006 | prop |
| `HOTEL_W` | 183.4899 | 183.4876 | -0.0023 | sys |
| `ETA_M_CRUISE_CITED` | 0.9268 | 0.9268 | -0.0000 | — |
| `ETA_ESC_CRUISE_CITED` | 0.9801 | 0.9801 | +0.0000 | — |

`NEXT_PD_SNAPSHOTS` as exported:

```python
NEXT_PD_SNAPSHOTS = {
    'WING_KG_M2': 3.4197595369808274,
    'BOOM_TAIL_KG_M2': 4.690715315421311,
    'POD_MASS_REF': 5.154838797200905,
    'POD_L_REF': 2.753600593600135,
    'POD_SHELL_KG_M': 1.472766666979631,
    'POD_AFT_OF_TE': 0.599,
    'PROP_MASS': 0.1287418529927412,
    'ESC_HEATSINK_MASS': 0.166833,
    'MOTOR_GROUP_MASS_U11': 1.4860830359734236,
    'PACK_CELL_FRAC': 0.8688878831226118,
    'STRUCT_PACK_FRAC': 0.0228880355108632,
    'GIMBAL_MASS': 3.974182220207384,
    'HARNESS_MASS': 2.1030692582225643,
    'SERVO_MASS': 0.9,
    'REC_FRAC': 0.11196044892321828,
    'HEATER_MASS': 0.17180301600000003,
}
```

`pd.size_design()` re-run with these in its loop, 1.5 h on station:

| chain | MTOW (kg) | S (m²) | pack | climb (min) |
|---|---:|---:|---|---:|
| full layer-3 chain | 64.85 | 4.686 | 12S20P | 30 |
| layer 1's chain (masses only) | 64.82 | 4.684 | 12S20P | 30 |
| full chain + R-SYS-16 loom | 64.85 | 4.686 | 12S20P | 30 |

The map `pd.size_design()` iterates (full chain, one step):

| trial (kg) | → (kg) | excess (kg) | climb (min) |
|---|---:|---:|---:|
| 64.83 | 64.84 | +0.01 | 30 |
| 74.55 | 71.65 | -2.90 | 30 |
| 84.28 | 78.53 | -5.74 | 29 |
| 94.00 | 85.47 | -8.53 | 29 |
| 103.72 | 92.48 | -11.25 | 28 |
| 113.45 | 99.54 | -13.91 | 28 |
| 123.17 | 106.67 | -16.50 | 28 |
| 132.90 | 113.86 | -19.04 | 28 |
| 142.62 | 121.12 | -21.51 | 28 |
| 152.35 | 128.44 | -23.91 | 27 |
| 162.07 | 135.82 | -26.25 | 27 |

With the implied snapshots in its loop, pd.size_design() closes 1.5 h at 64.85 kg on a 4.69 m² wing with a 12S20P pack.

### 7. Re-baseline 2 convergence

| figure | unit | composed | layer 1 | Δ | tolerance | verdict |
|---|---|---:|---:|---:|---:|---|
| MTOW, full set | kg | 65.106 | 65.079 | +0.027 | 1.302 | converged |
| aft static margin, governing | MAC | 6.93% | 7.07% | -0.14% | 1.00% | converged |
| on station, full layer-3 chain | h | 1.591 | 1.595 | -0.003 | 0.040 | converged |
| recovery row | kg | 7.289 | 7.261 | +0.029 | 0.145 | converged |
| roll inertia I_xx (dyn's model) | kg m^2 | 63.693 | 63.690 | +0.003 | 3.184 | converged |

### 8. Launch and recovery

Layer 1's 3.00 m stroke at sea level: 4.02 g and 7,701 J at the composed mass (limit 6.0 g). `ops`'s adopted launcher at its corner needs **7.18 bar(g)** against 8.0 design / 10 rated, stores 130.4 kJ, and puts **5.89 g** on the gimbal; the release climb gradient is 0.107 against 0.08. Layer 2's ideal airbag stroke is 327 mm at any mass; `rec`'s as-built bag (625 mm) at the composed mass peaks at 5.13 g and holds; the composed mass needs a 625 mm bag and a 64.4 m² canopy.

### 9. Not-to-exceed growth

Dead mass at a station, recovery hardware frozen. Negative figures are already exceeded and give the mass that must come off (or, for the balance gates, the least ballast or shed mass that restores them).

**A. From layer 1's aircraft (65.08 kg, layer 1's chain):**

| gate | station x (m) | NTE growth (kg) |
|---|---:|---:|
| on-station >= 1.5 h | — | +1.65 |
| catapult (ops rail at its corner) | — | +1.31 |
| airbag (rec's bag as built) | — | +16.04 |
| catapult sub-gate: reservoir charge <= design | — | +3.87 |
| catapult sub-gate: peak g <= CAT_G_MAX | — | +1.31 |
| catapult sub-gate: climb gradient >= gate | — | +26.92 |
| static-margin gates, growth at the pack (pack group station) | 0.565 | +6.59 |
| static-margin gates, growth at the airframe (wing row station) | 1.566 | +29.29 |
| static-margin gates, growth at the empennage (tail row station) | 3.421 | +0.46 |
| static-margin gates, growth at the nose (pd.X_BALLAST) | 0.050 | +4.00 |

First to go: **static-margin gates**, +0.46 kg (growth at the empennage).

**B. On the composed aircraft (65.11 kg, full layer-3 chain):**

| gate | station x (m) | margin (kg) |
|---|---:|---:|
| on-station >= 1.5 h | — | +1.59 |
| catapult (ops rail at its corner) | — | +1.28 |
| airbag (rec's bag as built) | — | +16.01 |
| catapult sub-gate: reservoir charge <= design | — | +3.85 |
| catapult sub-gate: peak g <= CAT_G_MAX | — | +1.28 |
| catapult sub-gate: climb gradient >= gate | — | +26.89 |
| static-margin gates, growth at the pack (pack group station) | 0.560 | +6.60 |
| static-margin gates, growth at the airframe (wing row station) | 1.566 | +28.16 |
| static-margin gates, growth at the empennage (tail row station) | 3.421 | +0.44 |
| static-margin gates, growth at the nose (pd.X_BALLAST) | 0.050 | +4.03 |

Ranked by exceedance: catapult (ops rail at its corner) +1.28 kg; on-station >= 1.5 h +1.59 kg; airbag (rec's bag as built) +16.01 kg; static-margin gates +28.16 kg (at the airframe).

### 10. Upstream and cross-module findings

| kind | file | symbol | finding |
|---|---|---|---|
| UPSTREAM | `fischer26e_pd.py` | `MTOW / section-4 snapshots` | frozen 65.08 kg; the re-run build-ups compose to 65.11 kg (+0.03). The snapshot values that carry it are NEXT_PD_SNAPSHOTS (section 7). |
| UPSTREAM | `fischer26e_pd.py` | `mass_items() recovery row` | REC_FRAC x pd._SIZED['m'] (64.83 kg) = 7.261 kg, not REC_FRAC x MTOW = 7.289 kg: the row lags the mass it lowers (rec's finding, confirmed here). |
| UPSTREAM | `fischer26e_pd.py` | `HOTEL_W` | 183.49 W against sys's 183.49 W on this aircraft (sys's finding); the full chain flies sys's figure. |
| CROSS-MODULE | `fischer26e_dyn.py` | `I_XX (and the plants fcs flies)` | 63.69 kg m^2 on layer 1's statement; composed 63.69 kg m^2 (+0.0%). |

### Calculator listing

```
============================================================================================
FISCHER 26E — LAYER 3 WAVE 2 `mass`: THE COMPOSED WEIGHT STATEMENT (re-baseline 2)
============================================================================================
  layer 1 sized 65.079 kg, 4.70 m^2, 12S20P for 1.5 h on station, with the v1 layer-3
      build-ups carried as CITED snapshots; this file composes the re-run build-ups over
      it.
  siblings imported (guarded): prop, install, dyn, isr, rec, sys, flutter, env, lam, loft,
      ops
  absent or failed to import: none
  not imported by design: sig — no mass row, no station, no power item — nothing to compose
  not imported by design: mfg — consumes this statement (BOM weigh-in); importing it would
      be circular
  not imported by design: fcs — consumes this statement's inertia and CG; importing it
      would be circular
  revisions composed: lam, loft, install, prop, dyn, sys, env, isr, rec, ops

============================================================================================
1. THE DECOMPOSITION AND THE CLAIMS — every part built from pd symbols, owned once
============================================================================================
  pd.MASS_ITEMS row / part                         L1 kg    owner      kg   delta  basis
  wing structure incl. ailerons
    wing structure, ailerons, balance             16.073      lam  16.073  +0.000  CALCULATED
  fuselage pod
    pod shell, frames, carry-through, bulkheads    5.155      lam   4.982  -0.173  CALCULATED
    pod stretch to loft's length, +0.000 m         0.000     loft   0.000  +0.000  CALCULATED
    pod shell on loft's drawn area (lam's cited    0.000     loft  -0.055  -0.055  CALCULATED
    wing-body fillet                               0.000     loft   0.228  +0.228  CALCULATED
  tail booms + empennage
    booms, h-tail, fins, balance                   5.799      lam   5.799  +0.000  CALCULATED
  motor + ESC + propeller + mount
    motor (R-PD-MOTOR, torque-scaled)              1.379     prop   1.376  -0.003  CALCULATED
    ESC                                            0.200        -   0.200  +0.000  ESTIMATED
    propeller                                      0.129     prop   0.129  +0.000  CALCULATED
    ESC heatsink + ram duct                        0.167  install   0.167  +0.000  CALCULATED
    mount: plate, standoffs, bolts, motor bulkhe   0.211  install   0.212  +0.001  CALCULATED
  battery pack, as built
    cells                                         14.880        -  14.880  +0.000  CALCULATED
    pack overhead: holders, interconnect, BMS, e   2.245  install   2.245  +0.000  CALCULATED
    pack foam beyond install's thickness           0.000      env   0.000  +0.000  CALCULATED
  pack mounting + crash retention
    keel (lam) + rails, straps, latches (install   0.392  install   0.392  -0.000  CALCULATED
  gimbal (cooled-MWIR zoom, or salvage fit)
    turret                                         3.974      isr   3.974  -0.000  CALCULATED
  Starlink Mini + mount                            1.260        -   1.260  +0.000  CITED
  mast gimbals (2)                                 1.200        -   1.200  +0.000  ESTIMATED
  dorsal dome mast                                 0.300        -   0.300  +0.000  ESTIMATED
  avionics (Jetson, FC, GNSS, air data, ID set,    1.030        -   1.030  +0.000  ESTIMATED
  harness
    loom: power, signal, coax, install's propuls   2.073      sys   2.073  +0.000  CALCULATED
    ground-power umbilical connector               0.030      ops   0.030  +0.000  ESTIMATED
  servos + linkages                                0.900      dyn   0.900  +0.000  CALCULATED
  recovery system (canopy, bag, airbag)
    canopy, lines, reefing, bag, airbag, turret-   7.261      rec   7.289  +0.029  CALCULATED
  catapult shoe                                    0.250        -   0.250  +0.000  ALLOCATED
  heaters (pitot, gimbal hold)
    pitot, window, turret film, controller         0.172      env   0.172  +0.000  ESTIMATED
  19 parts substituted; every (row, part) owned by exactly one module (asserted); unowned
      parts keep layer 1's value. The zero-revision decomposition reproduces pd.MTOW and
      pd.cg_envelope() to machine precision (asserted).

============================================================================================
2. THE COMPOSED WEIGHT STATEMENT — full set, loft's as-packed stations
============================================================================================
  row                                            L1 kg      kg   delta     x m    z m   %MAC
  wing structure incl. ailerons                 16.073  16.073  +0.000   1.566  0.130  42.0%
  fuselage pod                                   5.155   5.155  +0.000   1.389 -0.008  16.9%
  tail booms + empennage                         5.799   5.799  +0.000   3.421  0.188 305.2%
  motor + ESC + propeller + mount                2.086   2.084  -0.002   2.751  0.014 210.1%
  battery pack, as built                        17.125  17.125  +0.000   0.560  0.000-100.7%
  pack mounting + crash retention                0.392   0.392  -0.000   0.560 -0.030-100.7%
  gimbal (cooled-MWIR zoom, or salvage fit)      3.974   3.974  -0.000   0.220 -0.130-149.0%
  Starlink Mini + mount                          1.260   1.260  +0.000   0.390  0.146-124.9%
  mast gimbals (2)                               1.200   1.200  +0.000   1.552  0.010  40.0%
  dorsal dome mast                               0.300   0.300  +0.000   2.076  0.135 114.3%
  avionics (Jetson, FC, GNSS, air data, ID set   1.030   1.030  +0.000   0.890  0.074 -53.9%
  harness                                        2.103   2.103  +0.000   1.377  0.000  15.2%
  servos + linkages                              0.900   0.900  +0.000   2.853  0.144 224.6%
  recovery system (canopy, bag, airbag)          7.261   7.289  +0.029   2.180 -0.008 129.1%
  catapult shoe                                  0.250   0.250  +0.000   1.396 -0.104  17.9%
  heaters (pitot, gimbal hold)                   0.172   0.172  +0.000   0.560  0.020-100.7%
  MTOW, full set                                65.079  65.106  +0.027   1.448  0.046  25.3%

  HEADLINE: the composed MTOW is 65.11 kg, +0.03 kg (+0.0%) on layer 1's 65.08 kg.
  The recovery system is re-converged at that mass: 7.289 kg (rec published 7.289 kg at its
      own 65.11 kg).
  motor group 2.0837 kg = install's ITEMS sum 2.0837 kg (heatsink + duct inside it, counted
      once).

  DELTA BY MODULE against the pd.MASS_ITEMS rows it replaces
  module    as composed  published  the module's own symbol
  lam            -0.173     -0.279  lam.MASS_DELTA_TOTAL (incl. its keel, rejected here,
                                  and its motor bulkhead, removed)
                                  rows: fuselage pod; tail booms + empennage; wing
                                  structure incl. ailerons
  loft           +0.173     -1.809  loft.POD_MASS_DELTA (its whole areal pod, rejected; its
                                  length and fillet kept)
                                  rows: fuselage pod
  install        +0.001     -0.002  install.PACK_GROUP_DELTA + MOTOR_GROUP_DELTA (incl.
                                  prop's motor and blade; excl. the bus, which install
                                  publishes against no row)
                                  rows: battery pack, as built; motor + ESC + propeller +
                                  mount; pack mounting + crash retention
  prop           -0.003     -0.003  prop.PROP_MASS_DELTA + MOTOR_MASS_DELTA (propeller and
                                  motor parts)
                                  rows: motor + ESC + propeller + mount
  dyn            +0.000     +0.000  dyn.ACTUATION_MASS_DELTA
                                  rows: servos + linkages
  sys            +0.000     +0.000  sys.HARNESS_DELTA_KG (install's bus inside, as install
                                  builds it)
                                  rows: harness
  env            +0.000     +0.000  env.HEATER_ROW_DELTA_KG + FOAM_MASS_DELTA
                                  rows: battery pack, as built; heaters (pitot, gimbal
                                  hold)
  isr            -0.000     -0.000  isr.GIMBAL_MASS_DELTA_N6
                                  rows: gimbal (cooled-MWIR zoom, or salvage fit)
  rec            +0.029     +0.029  rec.DELTA_REC (at rec's own converged mass)
                                  rows: recovery system (canopy, bag, airbag)
  ops            +0.000     +0.000  ops.DELTA_HARNESS
                                  rows: harness
  TOTAL          +0.027             = composed MTOW - layer 1 MTOW +0.027 kg

  BASIS MIX BY MASS
  basis         layer 1 kg   share  composed kg   share
  CALCULATED        14.880   22.9%       60.664   93.2%
  CITED             45.840   70.4%        1.260    1.9%
  ESTIMATED          2.730    4.2%        2.932    4.5%
  ALLOCATED          1.629    2.5%        0.250    0.4%

============================================================================================
3. ADJUDICATIONS — where two modules claim the same hardware (owner once)
============================================================================================
  wing row [lam, flutter]
      -> ADOPTED lam
      rejected: flutter M_WING_TOTAL, -0.001 kg against the adopted value
      CONVERGED: flutter integrates lam's row (-0.99 g, its own strip integration), so
      there is nothing to choose; flutter's rows carry 0.000 kg of servos (v1: 0.900); its
      modal models carry the servos as point masses of 0.180 kg each
  tail row [lam, flutter]
      -> ADOPTED lam
      rejected: flutter M_TAIL_TOTAL, -0.000 kg against the adopted value
      CONVERGED: flutter integrates lam's row (-0.00 g, its own strip integration), so
      there is nothing to choose; flutter's rows carry 0.000 kg of servos (v1: 0.900); its
      modal models carry the servos as point masses of 0.180 kg each
  pod row [lam (laminate), loft (length, fillet, own areal pod), rec (bay stretch)]
      -> ADOPTED lam's laminate on loft's length and drawn area + loft's fillet
      rejected: loft POD_MASS_LOFT, -1.809 kg against the adopted value
      lam sizes the shell on the frame-bay buckling case (2+2 ply / 4 mm PMI, above its
      floor); loft's pod is an areal estimate at the floor gauge. lam lays it on pd's 2.754
      m; loft owns the length (A-11) and stretches it +0.000 m, priced here at lam's 1.473
      kg/m (0.000 kg; 0.000 kg at pd's POD_SHELL_KG_M). rec's own stretch (+0.000 m, 0.000
      kg at pd's rate) is the minimum its bay needs and is inside loft's; rejected
      (difference +0.000 kg). lam's shell is laid on its CITED snapshot of loft's area
      (2.002 m^2); loft now draws 1.971 m^2 (the proud-ball nose, A-50): -0.055 kg at lam's
      areal mass, owner loft (A-10)
  pack mounting (A-8/A-9 closed by lam + install) [install (hardware), lam (keel, frames)]
      -> ADOPTED install.PACK_STRUCT_MASS = lam.M_KEEL_LAM + install.M_PACK_HARDWARE
      rejected: lam's retention frames added to the mounting row as well, +0.166 kg against
        the adopted value
      lam's keel 0.213 kg + install's rails, straps and latches 0.179 kg = 0.392 kg; the
      two retention frames are lam's, inside lam.M_POD_LAM (the pod row) — counted there
      once
  motor bulkhead [install (motor row), lam (pod row)]
      -> ADOPTED install
      rejected: lam's pusher/motor bulkhead, -0.039 kg against the adopted value
      one bulkhead exists; install sized it for the mount's modes, so lam's is removed from
      the pod row when install is active
  propeller [prop, install (inside its motor group)]
      -> ADOPTED prop
      rejected: install PROP_MASS_INST, +0.000 kg against the adopted value
      install re-exports prop's 32 in blade; claimed once, by prop
  motor [prop (R-PD-MOTOR solved), pd (torque rule)]
      -> ADOPTED prop
      rejected: pd MOTOR_MASS, +0.003 kg against the adopted value
      prop solves the R-PD-MOTOR motor on its own torque scaling; install carries the same
      figure; layer 1's rule is the U11 x MOTOR_POWER_FACTOR
  ESC heatsink + ram duct [install (ITEMS), pd (ESC_HEATSINK_MASS snapshot)]
      -> ADOPTED install, REPLACING pd's part
      rejected: v1 mass: install's figure ADDED on top, +0.167 kg against the adopted value
      layer 1 now carries the heatsink inside MOTOR_GROUP_MASS_U11 (A-7 closed), so the
      substitution replaces pd's part; v1 of this file added it to the mount, which on the
      re-baselined layer 1 is a double count of the value shown
  pack group (pack + mounting rows) [install]
      -> ADOPTED install's build-up
      rejected: layer 1's 0.869 cell fraction + 0.0229 mount fraction, -0.000 kg against
        the adopted value
      a geometric build-up of the same 240 cells (cell fraction 0.8689 as built) against
      the v1 snapshot
  propulsion bus (A-45 closed by sys) [install (bus group, owner of the rule), sys (the loom)]
      -> ADOPTED sys.HARNESS_COMPOSED_KG: sys's loom carries install's cable as install
        builds it
      rejected: install's HV bus row added on top, +1.072 kg against the adopted value
      sys.HARNESS_BUS_KG 1.072 kg = install's HV bus 1.072 kg; the row is read whole
      (sys.HARNESS_COMPOSED_KG 2.103 kg = loom 2.073 + umbilical 0.030); nothing is
      subtracted
  12S avionics feed [install (bus group), sys (pack -> PDU hotel feed)]
      -> ADOPTED sys
      rejected: install's feed added as well, +0.004 kg against the adopted value
      one feed from the pack to the hotel converter; sys routes the hotel, so its run
      stands
  harness loom architecture (R-SYS-16) [sys]
      -> ADOPTED the centralised 8 V loom (drawn)
      rejected: sys's 24 V remote-regulation loom, +0.000 kg against the adopted value
      R-SYS-16 is OPEN (a supply-voltage acceptance on the built loom); until it closes the
      drawn loom is composed and the lighter one is a lever (section 3 prices it)
  ground-power umbilical [ops (in pd's harness row)]
      -> ADOPTED ops
      rejected: v1 mass: ops's +0.03 added to the row, +0.030 kg against the adopted value
      layer 1's harness row now carries it (pd: 'sys 1.611 + ops 0.030'); ops's
      DELTA_HARNESS is +0.000 kg, so the part converges
  pack heater film [install (pack module), env (heater power)]
      -> ADOPTED install
      rejected: env's ENV_MASS_ROWS film line added to the heater row, +0.084 kg against
        the adopted value
      one film; its mass is install's kg/m^2 x area inside the pack module; layer 1's
      heater row excludes it and so does env's HEATER_ROW_KG (0.172 kg)
  pack foam [install (foam row at env's thickness), env (delta on it)]
      -> ADOPTED install's foam row, env's delta on it
      rejected: removing install's whole foam row, -0.049 kg against the adopted value
      install already lays env's 5 mm (install INS_T 5 mm), so env's FOAM_MASS_DELTA is
      +0.000 kg; a -0.049 kg foam 'delta' is install's entire foam row and is not a change
  servos [dyn (row), flutter (modal point masses)]
      -> ADOPTED dyn
      rejected: flutter 5 x SERVO_EACH, -0.000 kg against the adopted value
      dyn selects each servo on its hinge moment at V_D; flutter's point masses are layer
      1's average (pd.SERVO_MASS / 5) and are no longer inside its rows
  gimbal row [isr (a band of three turrets)]
      -> ADOPTED isr GIMBAL_MASS_N6 (R-ISR-6 closed)
      rejected: isr GIMBAL_MASS_ZOOM, +4.052 kg against the adopted value
      the operator adopted the N6; the fixed-85 mm fit would be -1.53 kg
  Starlink cold radome box [env (kit)]
      -> NOT in the baseline (a theatre kit)
      rejected: fitted, +0.038 kg against the adopted value
      a cold-theatre kit item; its endurance cost is in section 6
  recovery row [rec]
      -> ADOPTED rec, RE-CONVERGED at the composed mass
      rejected: rec M_REC (at rec's own suspended mass), +0.000 kg against the adopted
        value
      the canopy is sized by the mass it lowers; rec converged on 65.11 kg (layer 1's
      airframe + its own delta). Layer 1's row (7.261 kg) is REC_FRAC x pd._SIZED['m'], not
      x MTOW (rec's finding, confirmed)
  had R-SYS-16's loom been adopted, MTOW 65.11 kg (before the recovery system re-converges
      on it)

============================================================================================
4. CG ENVELOPE — composed, every pd.cg_cases() fit, against layer 2's neutral point
============================================================================================
  neutral point (sd.neutral_point) 42.80% MAC; loft's pod gives 42.84% (reported, not
      adopted: layer 2 owns the NP)
  fit                                              L1 kg  L1 %MAC      kg    %MAC      SM
  full set: cooled gimbal, Starlink, masts, dome   65.08   25.19%   65.11  25.27%  17.53%
  salvage EO gimbal, Starlink, masts, dome         62.30   32.95%   62.33  33.02%   9.77%
  full set, masts removed (workshop swap)          63.58   24.49%   63.61  24.57%  18.23%
  salvage gimbal, masts removed                    60.80   32.40%   60.83  32.49%  10.31%
  full set, no Starlink (LOS-only sortie)          63.82   28.15%   63.85  28.23%  14.57%
  salvage gimbal, no Starlink, masts removed       59.54   35.73%   59.57  35.81%   6.99%
  envelope layer 1 24.49% .. 35.73% MAC -> composed 24.57% .. 35.81% MAC
  on the row stations: aft margin 6.99% vs gate 5% -> MET;  fwd 18.23% vs limit 30% -> MET
  layer 1's own aft margin 7.07% (design target 7%); on loft's NP the composed aft margin is 7.03%
  on dyn's element CG (wing in strips, booms and surfaces distributed; servos at their
      surfaces in both models) the most-aft fit sits at 35.87% MAC: aft margin 6.93% -> MET
      (-0.05% against the row-station figure)
  GOVERNING aft margin (the more-aft of the two CGs): 6.93% against 5% -> MET
  closure lever (layer 1's): the pack group at x 0.560 m (loft's station). The most-aft
      pack station that clears the aft gate on the row stations is 0.608 m (+48 mm), on the
      governing CG 0.606 m (+46 mm); with layer 1's 2% design margin on the rows 0.565 m.
  loft's feasible pack run is 0.550 .. 1.400 m: the governing gate station is PACKABLE
  loft's feasible pack run is 0.550 .. 1.400 m: the design-margin station is PACKABLE
  at the nose (x 0.05 m) the balance gates hold with +4.03 kg of headroom

  REVISION SWEEP — each module alone, then all (full-set MTOW, most-aft-fit SM)
    layer 1 (no revision)          65.079 kg   aft SM   7.07%
    lam alone                      64.979 kg   aft SM   7.03%
    loft alone                     65.252 kg   aft SM   7.08%
    install alone                  65.080 kg   aft SM   7.07%
    prop alone                     65.076 kg   aft SM   7.08%
    dyn alone                      65.079 kg   aft SM   7.07%
    sys alone                      65.079 kg   aft SM   7.07%
    env alone                      65.079 kg   aft SM   7.07%
    isr alone                      65.079 kg   aft SM   7.07%
    rec alone                      65.108 kg   aft SM   7.02%
    ops alone                      65.079 kg   aft SM   7.07%
    ALL composed                   65.106 kg   aft SM   6.99%

============================================================================================
5. INERTIA — dyn.inertia_tensor() on the composed statement (full set, body axes)
============================================================================================
  Ixx  layer 1   63.690 kg m^2   composed   63.693 kg m^2   (+0.0%)
  Iyy  layer 1   62.488 kg m^2   composed   62.682 kg m^2   (+0.3%)
  Izz  layer 1  124.458 kg m^2   composed  124.651 kg m^2   (+0.2%)
  Ixz  layer 1    3.903 kg m^2   composed    3.142 kg m^2   (-19.5%)
  dyn published I_XX 63.690 kg m^2 on layer 1's statement (reproduced above); the composed
      figure is the plant dyn and fcs must fly (A-32): mass 65.11 kg, element CG 25.32%
      MAC.

============================================================================================
6. THE MISSION AT THE COMPOSED MASS — pd.endurance_at() on four chains
============================================================================================
  design point 500 m field + 3,200 m AGL, ISA; frozen wing 4.70 m^2, frozen pack 4,700 Wh usable
  prop eta cruise/climb 0.788/0.689 (pd 0.788/0.689); sys station hotel 183.5 W (pd 183.5 W)
  chain                                                     at L1 mass  at composed   V TAS    P W
  layer 1: pd eta, pd shaft table, pd hotel                    1.595 h      1.593 h   20.06   1368
  prop's BEMT eta + shaft map, pd U11 motor, pd hotel          1.593 h      1.591 h   20.06   1368
  REJECTED A-48: prop eta + map, pd U11 motor, sys hotel       1.593 h      1.591 h   20.06   1368
  prop eta + map + prop's motor/ESC losses, sys hotel          1.593 h      1.591 h   20.06   1368
  layer 1 reproduced: 1.594611 h = pd.T_ONSTATION_AVAIL 1.594611 h
  A-48: the FULL chain flies prop's motor and ESC losses in cruise (eta_m 0.927 x eta_ESC
      0.980 at prop's cruise trim, against layer 1's U11 model and flat 0.97); at layer 1's
      mass and hotel it gives 1.593 h against prop.T_ONSTATION_FULL 1.593 h (-0.000 h: pd's
      best-endurance speed against prop's trim speed). REJECTED: the U11 chain, 1.591 h at
      the composed mass (+0.000 h).
  ON STATION AT 65.11 kg: 1.591 h against the 1.5 h REQUIREMENT -> MET, margin +5.5 min (+6.1%); against the 1.575 h DESIGN point pd sizes for: +1.0 min (layer 1's chain alone: 1.593 h)
  margin 0.09 h = 5 min; the 1.5 h mission at the composed mass needs 4,563 Wh usable, the
      frozen pack has 4,700 (+137 Wh)
  sensitivity at the composed mass: -3.47 min per kg of growth

  PACK GROWTH AT THE FROZEN WING (whole strings; overhead, retention and recovery follow)
    strings   MTOW kg  usable Wh  on station h
   12S20       65.11      4,700         1.591
  closes at 12S20P: +0 strings, MTOW 65.11 kg (+0.00 kg on the composed aircraft), 1.59 h
    ...and that aircraft needs 7.18 bar(g) and 5.89 g on ops's rail at the corner (design 8.0 bar, 6.0 g)
  cold-theatre kit: the Starlink radome box adds 0.038 kg -> 1.59 h at the design point
  gimbal band (mass only, drag at pd's N6): fixed-85 1.68 h, full zoom 1.37 h

============================================================================================
7. NEXT PD ITERATION — the snapshots the composed statement implies, and the fixed point
============================================================================================
  Each value is the composed row divided by what layer 1 multiplies it by, so that
      pd._mass_rows(S_REF, pack, MTOW) with these values returns the composed statement at
      the frozen geometry (asserted in selfcheck). Layer 1 adopts them; this file does not
      edit pd.
  pd symbol                    pd now    implied     delta       %  owner
  WING_KG_M2                   3.4197     3.4198   +0.0001   +0.0%  lam
  BOOM_TAIL_KG_M2              4.6907     4.6907   +0.0000   +0.0%  lam
  POD_MASS_REF                 5.1548     5.1548   +0.0000   +0.0%  lam+loft
  POD_L_REF                    2.7536     2.7536   +0.0000   +0.0%  loft
  POD_SHELL_KG_M               1.4728     1.4728   -0.0000   -0.0%  lam
  POD_AFT_OF_TE                0.5990     0.5990   +0.0000   +0.0%  loft
  PROP_MASS                    0.1287     0.1287   +0.0000   +0.0%  prop
  ESC_HEATSINK_MASS            0.1668     0.1668   +0.0000   +0.0%  install
  MOTOR_GROUP_MASS_U11         1.4868     1.4861   -0.0007   -0.0%  install+prop
  PACK_CELL_FRAC               0.8689     0.8689   -0.0000   -0.0%  install+env
  STRUCT_PACK_FRAC             0.0229     0.0229   -0.0000   -0.1%  install
  GIMBAL_MASS                  3.9742     3.9742   -0.0000   -0.0%  isr
  HARNESS_MASS                 2.1030     2.1031   +0.0001   +0.0%  sys+install+ops
  SERVO_MASS                   0.9000     0.9000   +0.0000   +0.0%  dyn
  REC_FRAC                     0.1120     0.1120   -0.0000   -0.0%  rec
  HEATER_MASS                  0.1718     0.1718   +0.0000   +0.0%  env
  ETA_PROP_CRUISE              0.7878     0.7878   +0.0000   +0.0%  prop
  ETA_PROP_CLIMB               0.6893     0.6887   -0.0006   -0.1%  prop
  HOTEL_W                    183.4899   183.4876   -0.0023   -0.0%  sys
  ETA_M_CRUISE_CITED           0.9268     0.9268   -0.0000   -0.0%  -
  ETA_ESC_CRUISE_CITED         0.9801     0.9801   +0.0000   +0.0%  -
  unchanged (no layer-3 owner): CAT_SHOE_MASS 0.250 kg, the Starlink, mast, dome and
      avionics rows; ESC_MASS 0.200 kg (install keeps the class figure). POD_AFT_OF_TE
      0.599 m is loft's (L_POD 2.754 m); the pod is then priced by lam's 1.473 kg/m. prop's
      shaft map (shaft_power_available_bemt) replaces pd.SHAFT_WOT_TABLE on the full chain.
  A-48, the cruise motor x ESC the full chain flies (pd has no cruise-motor symbol: its
      motor is the U11 KV/Rm/I0 model; layer 1 adopts prop's losses or these constants):
      eta_motor_cruise (prop.ETA_MOTOR_CRUISE) 0.9268; eta_ESC_cruise (prop.ETA_ESC_CRUISE;
      pd.ETA_ESC) 0.9801 (pd: flat ETA_ESC 0.97).

  pd.size_design() WITH THESE IN ITS LOOP — the next fixed point for the DESIGN station time 1.575 h (pd.T_ONSTATION_DESIGN = 1.5 h requirement x 1.05)
    full layer-3 chain MTOW 64.85 kg, S 4.686 m^2 (b 6.85 m), pack 16.98 kg -> 12S20P, pack
                                    fraction 26.2%, climb 30 min
    layer 1's chain (masses only) MTOW 64.82 kg, S 4.684 m^2 (b 6.84 m), pack 16.96 kg ->
                                    12S20P, pack fraction 26.2%, climb 30 min
    full chain + R-SYS-16 loom MTOW 64.85 kg, S 4.686 m^2 (b 6.85 m), pack 16.98 kg ->
                                    12S20P, pack fraction 26.2%, climb 30 min

  THE MAP pd.size_design() ITERATES, full chain (one step: trial mass -> the mass its rows sum to)
    trial kg     -> kg  excess kg  climb min
       64.83     64.84      +0.01       30.3
       74.55     71.65      -2.90       29.6
       84.28     78.53      -5.74       29.1
       94.00     85.47      -8.53       28.8
      103.72     92.48     -11.25       28.4
      113.45     99.54     -13.91       28.2
      123.17    106.67     -16.50       28.0
      132.90    113.86     -19.04       27.8
      142.62    121.12     -21.51       27.6
      152.35    128.44     -23.91       27.5
      162.07    135.82     -26.25       27.4
  against this iteration's layer 1 (64.83 kg at the fixed point, 4.684 m^2, 12S20P): +0.03
      kg, +0.002 m^2, +0 strings. The package has converged when this row stops moving
      between iterations.

============================================================================================
8. RE-BASELINE 2 CONVERGENCE — the composed statement vs the aircraft layer 1 now carries
============================================================================================
  figure                                 unit   composed    layer 1     delta      tol  verdict
  MTOW, full set                           kg     65.106     65.079    +0.027    1.302  CONVERGED
  aft static margin, governing            MAC      6.93%      7.07%    -0.14%    1.00%  CONVERGED
  on station, full layer-3 chain            h      1.591      1.595    -0.003    0.040  CONVERGED
  recovery row                             kg      7.289      7.261    +0.029    0.145  CONVERGED
  roll inertia I_xx (dyn's model)      kg m^2     63.693     63.690    +0.003    3.184  CONVERGED
  5 of 5 converged. Row by row (composed - pd, and the pd snapshot it tests):
    wing structure incl. ailerons                  16.073   16.073   +0.000   +0.0%
    fuselage pod                                    5.155    5.155   +0.000   +0.0%
    tail booms + empennage                          5.799    5.799   +0.000   +0.0%
    motor + ESC + propeller + mount                 2.086    2.084   -0.002   -0.1%
    battery pack, as built                         17.125   17.125   +0.000   +0.0%
    pack mounting + crash retention                 0.392    0.392   -0.000   -0.1%
    gimbal (cooled-MWIR zoom, or salvage fit)       3.974    3.974   -0.000   -0.0%
    harness                                         2.103    2.103   +0.000   +0.0%
    recovery system (canopy, bag, airbag)           7.261    7.289   +0.029   +0.4%
    heaters (pitot, gimbal hold)                    0.172    0.172   +0.000   +0.0%
  what did NOT converge is the layer-3 re-run moving on the new aircraft (a thicker pod, a
      heavier loom, bigger servos), not an error: section 7 carries each into layer 1's
      next iteration.

============================================================================================
9. LAUNCH AND RECOVERY AT THE COMPOSED MASS
============================================================================================
  layer 1's stroke (3.00 m, sea level): V_exit 15.38 -> 15.38 m/s, KE 7,695 -> 7,701 J,
      4.02 -> 4.02 g (limit 6.0), gradient 0.109 (gate 0.08)
  ops's adopted launcher: stroke 3.00 m, bore 200 mm, reservoir 212.3 L, at its corner
      (1,500 m, ISA+35)
                            at L1 mass   at composed  limit
  reservoir charge, bar(g)        7.18          7.18  8.0 design / 10 rated
  stored energy, kJ             130.30        130.44  192.18 at the rated charge
  aircraft KE at exit, kJ        10.03         10.04  
  climb gradient                 0.107         0.107  >= 0.08
  peak g on the aircraft          5.89          5.89  <= 6.0
  the composed aircraft on ops's rail at the corner: MET

  airbag, layer 2's ideal stroke v^2/(2 n g eta) = 327 mm — independent of mass by
      construction (the bag is sized per unit mass); the mass enters through the vent and
      the bag's pressure, which is rec's model:
    rec's own mass  bag 625 mm, 5.0 m/s: peak 5.13 g (<= 6.0), stroke 346.0 mm, end 279.3 mm
                    MET: the bag stops the aircraft with rec's residual pad under the proud
                    ball
    layer 1 mass    bag 625 mm, 5.0 m/s: peak 5.13 g (<= 6.0), stroke 346.0 mm, end 279.4 mm
                    MET: the bag stops the aircraft with rec's residual pad under the proud
                    ball
    composed mass   bag 625 mm, 5.0 m/s: peak 5.13 g (<= 6.0), stroke 346.0 mm, end 279.3 mm
                    MET: the bag stops the aircraft with rec's residual pad under the proud
                    ball
    bag height the composed mass needs (rec._airbag_sizing, proud ball 144 mm, every corner): 625 mm vs 625 mm as built (+0 mm; rec's retract option, NOT adopted, 432 mm)
    canopy for 5.0 m/s at the composed mass: S_o 64.37 m^2 (rec's build 64.37 m^2)

============================================================================================
10. NOT-TO-EXCEED GROWTH — kg of dead mass before each gate goes (recovery hardware frozen)
============================================================================================
  negative = the gate is already exceeded and the figure is what must come OFF; the balance
  interval is the dead mass at that station that keeps every fit inside both SM gates
  A. from layer 1's aircraft (65.08 kg, layer 1's chain and stations):
    on-station >= 1.5 h                         +1.65 kg
    catapult (ops rail at its corner)           +1.31 kg
    airbag (rec's bag as built)                +16.04 kg
      catapult: reservoir charge <= design        +3.87 kg
      catapult: peak g <= CAT_G_MAX               +1.31 kg
      catapult: climb gradient >= gate           +26.92 kg
    growth at                         x m   balance lo..hi kg   margin  first to go
    pack (pack group station)       0.565        -0.89..+6.59    +6.59  catapult
    airframe (wing row station)     1.566      -25.46..+29.29   +29.29  catapult
    empennage (tail row station)    3.421        -2.54..+0.46    +0.46  balance
    nose (pd.X_BALLAST)             0.050        -0.58..+4.00    +4.00  catapult
    FIRST TO GO: static-margin gates, +0.46 kg (growth at the empennage)
    then: catapult +1.31 kg; on-station >= 1.5 h +1.65 kg; static-margin gates @ nose +4.00
          kg; static-margin gates @ pack +6.59 kg
    (on the full layer-3 chain the on-station gate at layer 1's mass is +1.62 kg)

  B. on the composed aircraft (65.11 kg, full layer-3 chain, loft's stations):
    on-station >= 1.5 h                         +1.59 kg
    catapult (ops rail at its corner)           +1.28 kg
    airbag (rec's bag as built)                +16.01 kg
      catapult: reservoir charge <= design        +3.85 kg
      catapult: peak g <= CAT_G_MAX               +1.28 kg
      catapult: climb gradient >= gate           +26.89 kg
    growth at                         x m   balance lo..hi kg   margin  first to go
    pack (pack group station)       0.560        -0.85..+6.60    +6.60  catapult
    airframe (wing row station)     1.566      -25.64..+28.16   +28.16  catapult
    empennage (tail row station)    3.421        -2.56..+0.44    +0.44  balance
    nose (pd.X_BALLAST)             0.050        -0.56..+4.03    +4.03  catapult
    ranked by exceedance (balance at its cheapest station):
      catapult (ops rail at its corner)           +1.28 kg
      on-station >= 1.5 h                         +1.59 kg
      airbag (rec's bag as built)                +16.01 kg
      static-margin gates                        +28.16 kg  at the airframe

============================================================================================
11. REQUIREMENTS THIS FILE ISSUES
============================================================================================
  R-MASS-1 FIRST-ARTICLE WEIGHING: every composed row weighed; acceptance within the owning
            module's band (lam's +/-5% first-article band on the structure), the total
            within 2% of 65.11 kg, and the CG within 1 % MAC of 25.27% on the full set.
  R-MASS-2 MISSION: at 65.11 kg the 1.5 h requirement is held (1.59 h on the full chain).
            Margin +1.59 kg of growth.
  R-MASS-3 LAUNCH: ops's launcher at its corner at 65.11 kg needs 7.18 bar(g) and gives
            5.89 g -> MET; growth margin +1.28 kg. `ops` owns it.
  R-MASS-4 RECOVERY: rec's canopy and bag re-converged at 65.11 kg — canopy 64.37 m^2, bag
            h0 >= 625 mm; drop test at the composed mass.
  R-MASS-5 BALANCE: on the composed statement the most-aft fit's governing margin is 6.93%
            (gate 5%, MET); the pack group station shall be at most 0.606 m (inside loft's
            packable run), and layer 1 shall re-solve the wing station (R-PD-CG) on the
            composed statement, which leaves the 2% design margin at the packed station.
  R-MASS-6 A MASS-PROPERTIES CONTROL BOARD: every module's row delta is reported against
            the composed statement, not against layer 1's, from this issue on.
  R-MASS-7 CONVERGENCE: layer 1's next iteration shall carry NEXT_PD_SNAPSHOTS (section 7)
            and re-solve R-PD-CG on them; the package is converged when this file's
            composed MTOW is within 2% of layer 1's and every snapshot within its owner's
            tolerance.

============================================================================================
12. UPSTREAM FINDING / CROSS-MODULE FINDING — nothing edited; the owner corrects
============================================================================================
  UPSTREAM FINDING  fischer26e_pd.py  MTOW / section-4 snapshots
      frozen 65.08 kg; the re-run build-ups compose to 65.11 kg (+0.03). The snapshot
      values that carry it are NEXT_PD_SNAPSHOTS (section 7).
  UPSTREAM FINDING  fischer26e_pd.py  mass_items() recovery row
      REC_FRAC x pd._SIZED['m'] (64.83 kg) = 7.261 kg, not REC_FRAC x MTOW = 7.289 kg: the
      row lags the mass it lowers (rec's finding, confirmed here).
  UPSTREAM FINDING  fischer26e_pd.py  HOTEL_W
      183.49 W against sys's 183.49 W on this aircraft (sys's finding); the full chain
      flies sys's figure.
  CROSS-MODULE FINDING  fischer26e_dyn.py  I_XX (and the plants fcs flies)
      63.69 kg m^2 on layer 1's statement; composed 63.69 kg m^2 (+0.0%).

  selfcheck: 112 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * Pack overhead and retention scale linearly with the parallel-string count (section 6
    pack growth).
      install builds one pack; the holders, interconnect, enclosure, film and frames of a
      bigger one are scaled, not re-sized.
  * One recovery system per aircraft, sized on the full-set composed mass and carried by
    every fit.
      rec sizes one canopy; the lighter fits land a little slower.
  * The recovery hardware is frozen for the growth table: canopy at its composed area (sink
    as sqrt(m)), bag at rec's as-built height.
      a growth table is about the aircraft as built; re-sizing it is R-MASS-4.
  * loft's pod stretch is priced at lam's laminate per metre on lam's MEAN wetted perimeter
    plus one ring frame per frame pitch.
      the stretch is aft of the root TE where the section tapers, so this is an upper
      bound; lam should lay the stretched pod (CROSS-MODULE FINDING).
  * Every composed row sits at loft's as-packed station for its layer-1 row.
      a build-up's own intra-row distribution (e.g. the ESC heatsink at the ESC) is not
      re-distributed; dyn's element CG is published beside it.
  * The mission re-run keeps layer 1's drag polar (pd's N6 turret, pd's pod length).
      loft's drawn pod (its length, wetted area and max section) is loft's drag finding,
      published by loft (section 6 there); composing mass does not compose drag. The next
      fixed point does carry loft's length through pd.pod_length().
  * The next fixed point keeps each snapshot constant as the loop re-sizes the aircraft
    (areal densities, fractions, fixed-mass rows).
      that is layer 1's own model; the owners re-derive them on the next aircraft, which is
      the iteration.
  * Convergence tolerances (MTOW 2 %, aft margin 1 % MAC, on-station 2.5 %, I_xx 5 %).
      decisions, in the class of rec's, ops's and prop's bands.
  * The nose growth station is pd.X_BALLAST.
      layer 1's own ballast station.

```
