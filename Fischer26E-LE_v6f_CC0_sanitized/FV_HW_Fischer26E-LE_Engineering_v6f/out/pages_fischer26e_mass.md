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

*Source page:* `/chapters/fischer26e-mass.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-MASS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Layer 1 (re-baseline 2) sized the 26E at 61.57 kg for 1.5 h on station, carrying every v1 layer-3 build-up as a CITED snapshot. The layer-3 modules (`prop`, `install`, `dyn`, `isr`, `rec`, `sys`, `flutter`, `env`, `lam`, `loft`, `ops`) have been re-run on that aircraft. This page composes them: every `pd.MASS_ITEMS` row is decomposed into parts built from layer-1 symbols, each build-up replaces the part it owns exactly once, conflicting claims are adjudicated and the rejected alternative is published, the composed aircraft is flown through layer 1's own mission, launch and recovery functions — and the snapshot values layer 1 must carry next are published with the fixed point they give. Computed by `fischer26e_mass.py`; this page is generated from it.

> **KEY TAKEAWAY:** Composed, the re-baselined 26E weighs **61.61 kg, +0.04 kg (+0.1%) on layer 1's 61.57 kg** — inside the 2% convergence band (largest row movements: `loft` +0.18 kg, `lam` -0.18 kg, `rec` +0.05 kg, `sys` -0.01 kg). At that mass the aircraft holds **1.60 h on station against 1.5 h — MET** (a margin of 368 s; +1.6 min against the 1.575 h design point pd sizes the pack for; on `prop`'s motor/ESC chain, A-48 — the rejected U11 chain gives 1.602 h); growing the pack at the frozen wing closes at +0 strings (61.61 kg). Closing the loop, with the implied snapshots in its loop, pd.size_design() closes 1.5 h at 61.19 kg on a 4.42 m² wing with a 12S18P pack. The governing aft static margin is **+6.43%** against the 5% gate (MET; the pack to x 0.614 m, +69 mm, restores it). `ops`'s launcher at its corner launches the composed aircraft inside every gate. Of the growth budget layer 1 left, the first gate to go was **static-margin gates at +0.43 kg** (growth at the empennage).

### 1. The composed weight statement

Full set, `loft`'s as-packed stations. The owner column names the module(s) whose build-up replaced a part of the row.

| `pd.MASS_ITEMS` row | layer 1 (kg) | composed (kg) | Δ (kg) | owner | x (m) |
|---|---:|---:|---:|---|---:|
| wing structure incl. ailerons | 15.249 | 15.249 | +0.001 | lam | 1.588 |
| fuselage pod | 5.163 | 5.160 | -0.003 | lam, loft | 1.392 |
| tail booms + empennage | 5.525 | 5.527 | +0.003 | lam | 3.393 |
| motor + ESC + propeller + mount | 2.300 | 2.301 | +0.001 | install, prop | 2.758 |
| battery pack, as built | 15.395 | 15.396 | +0.001 | env, install | 0.545 |
| pack mounting + crash retention | 0.379 | 0.379 | +0.000 | install | 0.545 |
| gimbal (cooled-MWIR zoom, or salvage fit) | 3.974 | 3.974 | -0.000 | isr | 0.220 |
| Starlink Mini + mount | 1.260 | 1.260 | +0.000 | — | 0.390 |
| mast gimbals (2) | 1.200 | 1.200 | +0.000 | — | 1.574 |
| dorsal dome mast | 0.300 | 0.300 | +0.000 | — | 2.692 |
| avionics (Jetson, FC, GNSS, air data) | 0.450 | 0.450 | +0.000 | — | 0.890 |
| harness | 2.130 | 2.121 | -0.009 | ops, sys | 1.380 |
| servos + linkages | 0.850 | 0.850 | -0.000 | dyn | 2.839 |
| recovery system (canopy, bag, airbag) | 7.013 | 7.059 | +0.046 | rec | 2.167 |
| catapult shoe | 0.250 | 0.250 | +0.000 | — | 1.421 |
| heaters (pitot, gimbal hold) | 0.135 | 0.135 | -0.000 | env | 0.545 |
| **MTOW, full set** | **61.573** | **61.611** | **+0.039** | | 1.471 |

Every substituted part, built from layer-1 symbols so the decomposition moves when layer 1 moves:

| row | part | layer 1 (kg) | owner | composed (kg) | Δ (kg) | basis |
|---|---|---:|---|---:|---:|---|
| wing structure incl. ailerons | wing structure, ailerons, balance | 15.249 | lam | 15.249 | +0.001 | CALCULATED |
| fuselage pod | pod shell, frames, carry-through, bulkheads (pd: incl. fillet) | 5.163 | lam | 4.983 | -0.180 | CALCULATED |
| fuselage pod | pod stretch to loft's length, +0.000 m | 0.000 | loft | 0.000 | +0.000 | CALCULATED |
| fuselage pod | pod shell on loft's drawn area (lam's cited area corrected) | 0.000 | loft | -0.046 | -0.046 | CALCULATED |
| fuselage pod | wing-body fillet | 0.000 | loft | 0.223 | +0.223 | CALCULATED |
| tail booms + empennage | booms, h-tail, fins, balance | 5.525 | lam | 5.527 | +0.003 | CALCULATED |
| motor + ESC + propeller + mount | motor (R-PD-MOTOR, torque-scaled) | 1.572 | prop | 1.572 | +0.000 | CALCULATED |
| motor + ESC + propeller + mount | propeller | 0.170 | prop | 0.171 | +0.000 | CALCULATED |
| motor + ESC + propeller + mount | ESC heatsink + ram duct | 0.151 | install | 0.150 | -0.001 | CALCULATED |
| motor + ESC + propeller + mount | mount: plate, standoffs, bolts, motor bulkhead | 0.207 | install | 0.208 | +0.001 | CALCULATED |
| battery pack, as built | pack overhead: holders, interconnect, BMS, enclosure, foam, film, potting | 2.003 | install | 2.004 | +0.001 | CALCULATED |
| battery pack, as built | pack foam beyond install's thickness | 0.000 | env | 0.000 | +0.000 | CALCULATED |
| pack mounting + crash retention | keel (lam) + rails, straps, latches (install) | 0.379 | install | 0.379 | +0.000 | CALCULATED |
| gimbal (cooled-MWIR zoom, or salvage fit) | turret | 3.974 | isr | 3.974 | -0.000 | CALCULATED |
| harness | loom: power, signal, coax, install's propulsion bus (sys.HARNESS_MASS_KG) | 2.100 | sys | 2.091 | -0.009 | CALCULATED |
| harness | ground-power umbilical connector | 0.030 | ops | 0.030 | +0.000 | ESTIMATED |
| servos + linkages | servos + linkages | 0.850 | dyn | 0.850 | -0.000 | CALCULATED |
| recovery system (canopy, bag, airbag) | canopy, lines, reefing, bag, airbag, turret-station item | 7.013 | rec | 7.059 | +0.046 | CALCULATED |
| heaters (pitot, gimbal hold) | pitot, window, turret film, controller | 0.135 | env | 0.135 | -0.000 | ESTIMATED |

### 2. Delta by module, against each module's own published figure

| module | as composed (kg) | published (kg) | symbol |
|---|---:|---:|---|
| `lam` | -0.177 | -0.278 | lam.MASS_DELTA_TOTAL (incl. its keel, rejected here, and its motor bulkhead, removed) |
| `loft` | +0.178 | -1.812 | loft.POD_MASS_DELTA (its whole areal pod, rejected; its length and fillet kept) |
| `install` | +0.002 | +0.002 | install.PACK_GROUP_DELTA + MOTOR_GROUP_DELTA (incl. prop's motor and blade; excl. the bus, which install publishes against no row) |
| `prop` | +0.000 | +0.000 | prop.PROP_MASS_DELTA + MOTOR_MASS_DELTA (propeller and motor parts) |
| `dyn` | -0.000 | -0.000 | dyn.ACTUATION_MASS_DELTA |
| `sys` | -0.009 | -0.009 | sys.HARNESS_DELTA_KG (install's bus inside, as install builds it) |
| `env` | -0.000 | -0.000 | env.HEATER_ROW_DELTA_KG + FOAM_MASS_DELTA |
| `isr` | -0.000 | -0.000 | isr.GIMBAL_MASS_DELTA_N6 |
| `rec` | +0.046 | +0.046 | rec.DELTA_REC (at rec's own converged mass) |
| `ops` | +0.000 | +0.000 | ops.DELTA_HARNESS |
| **total** | **+0.039** | | composed − layer 1 |

| basis | layer 1 (kg) | share | composed (kg) | share |
|---|---:|---:|---:|---:|
| CALCULATED | 13.392 | 21.7% | 57.786 | 93.8% |
| CITED | 44.209 | 71.8% | 1.260 | 2.0% |
| ESTIMATED | 2.150 | 3.5% | 2.315 | 3.8% |
| ALLOCATED | 1.822 | 3.0% | 0.250 | 0.4% |

### 3. Adjudications

Where two modules claim the same hardware, one is adopted and the other is published with its difference (rejected − adopted):

| item | claimants | decision | rejected alternative | Δ (kg) |
|---|---|---|---|---:|
| wing row | lam, flutter | ADOPTED lam | flutter M_WING_TOTAL | -0.000 |
| tail row | lam, flutter | ADOPTED lam | flutter M_TAIL_TOTAL | +0.000 |
| pod row | lam (laminate), loft (length, fillet, own areal pod), rec (bay stretch) | ADOPTED lam's laminate on loft's length and drawn area + loft's fillet | loft POD_MASS_LOFT | -1.809 |
| pack mounting (A-8/A-9 closed by lam + install) | install (hardware), lam (keel, frames) | ADOPTED install.PACK_STRUCT_MASS = lam.M_KEEL_LAM + install.M_PACK_HARDWARE | lam's retention frames added to the mounting row as well | +0.166 |
| motor bulkhead | install (motor row), lam (pod row) | ADOPTED install | lam's pusher/motor bulkhead | -0.039 |
| propeller | prop, install (inside its motor group) | ADOPTED prop | install PROP_MASS_INST | +0.000 |
| motor | prop (R-PD-MOTOR solved), pd (torque rule) | ADOPTED prop | pd MOTOR_MASS | -0.000 |
| ESC heatsink + ram duct | install (ITEMS), pd (ESC_HEATSINK_MASS snapshot) | ADOPTED install, REPLACING pd's part | v1 mass: install's figure ADDED on top | +0.150 |
| pack group (pack + mounting rows) | install | ADOPTED install's build-up | layer 1's 0.870 cell fraction + 0.0246 mount fraction | -0.001 |
| propulsion bus (A-45 closed by sys) | install (bus group, owner of the rule), sys (the loom) | ADOPTED sys.HARNESS_COMPOSED_KG: sys's loom carries install's cable as install builds it | install's HV bus row added on top | +1.092 |
| 12S avionics feed | install (bus group), sys (pack -> PDU hotel feed) | ADOPTED sys | install's feed added as well | +0.004 |
| harness loom architecture (R-SYS-16) | sys | ADOPTED the centralised 8 V loom (drawn) | sys's 24 V remote-regulation loom | +0.000 |
| ground-power umbilical | ops (in pd's harness row) | ADOPTED ops | v1 mass: ops's +0.03 added to the row | +0.030 |
| pack heater film | install (pack module), env (heater power) | ADOPTED install | env's ENV_MASS_ROWS film line added to the heater row | +0.080 |
| pack foam | install (foam row at env's thickness), env (delta on it) | ADOPTED install's foam row, env's delta on it | removing install's whole foam row | -0.047 |
| servos | dyn (row), flutter (modal point masses) | ADOPTED dyn | flutter 5 x SERVO_EACH | +0.000 |
| gimbal row | isr (a band of three turrets) | ADOPTED isr GIMBAL_MASS_N6 (R-ISR-6 closed) | isr GIMBAL_MASS_ZOOM | +4.052 |
| Starlink cold radome box | env (kit) | NOT in the baseline (a theatre kit) | fitted | +0.038 |
| recovery row | rec | ADOPTED rec, RE-CONVERGED at the composed mass | rec M_REC (at rec's own suspended mass) | +0.000 |

### 4. CG envelope against layer 2's neutral point (42.65% MAC)

| fit | L1 kg | L1 CG %MAC | composed kg | composed CG %MAC | SM |
|---|---:|---:|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 61.57 | 24.33% | 61.61 | 24.93% | +17.72% |
| salvage EO gimbal, Starlink, masts, dome | 58.80 | 32.91% | 58.84 | 33.53% | +9.12% |
| full set, masts removed (workshop swap) | 60.07 | 23.13% | 60.11 | 23.74% | +18.91% |
| salvage gimbal, masts removed | 57.30 | 31.87% | 57.34 | 32.51% | +10.14% |
| full set, no Starlink (LOS-only sortie) | 60.31 | 27.61% | 60.35 | 28.22% | +14.43% |
| salvage gimbal, no Starlink, masts removed | 56.04 | 35.57% | 56.08 | 36.22% | +6.43% |

Composed envelope 23.74% .. 36.22% MAC on the row stations (servos at `dyn`'s surfaces); on `dyn`'s element model the most-aft fit is at 36.21%; the governing aft margin is +6.43% against 5%, forward margin +18.91% against 30%. On `loft`'s stretched-pod neutral point (42.69%) the aft margin is +6.47%.

| revisions | full-set MTOW (kg) | most-aft SM |
|---|---:|---:|
| layer 1 (no revision) | 61.573 | +7.07% |
| lam alone | 61.468 | +7.02% |
| loft alone | 61.750 | +7.07% |
| install alone | 61.575 | +7.08% |
| prop alone | 61.573 | +7.07% |
| dyn alone | 61.572 | +6.59% |
| sys alone | 61.563 | +7.07% |
| env alone | 61.573 | +7.07% |
| isr alone | 61.573 | +7.07% |
| rec alone | 61.619 | +7.00% |
| ops alone | 61.573 | +7.07% |
| ALL composed | 61.611 | +6.43% |

### 5. The mission at the composed mass

`pd.endurance_at()` at the design point, frozen wing and pack (4,230 Wh usable). `prop`'s BEMT efficiency (0.798 cruise) and shaft map enter through `prop.run_pd_with()`; `sys`'s station hotel is 132.2 W. Layer 1's own 1.602 h is reproduced exactly at its inputs.

| chain | at 61.57 kg (h) | at 61.61 kg (h) | V TAS (m/s) | P (W) |
|---|---:|---:|---:|---:|
| layer 1: pd eta, pd shaft table, pd hotel | 1.60 | 1.60 | 20.05 | 1,259 |
| prop's BEMT eta + shaft map, pd U11 motor, pd hotel | 1.60 | 1.60 | 20.05 | 1,259 |
| REJECTED A-48: prop eta + map, pd U11 motor, sys hotel | 1.60 | 1.60 | 20.05 | 1,259 |
| prop eta + map + prop's motor/ESC losses, sys hotel | 1.60 | 1.60 | 20.05 | 1,259 |

The 1.5 h mission at the composed mass needs 4,089 Wh usable (+142 Wh on the frozen pack); each further kilogram costs -3.74 min. Pack growth at the frozen wing:

| pack | MTOW (kg) | usable (Wh) | on station (h) |
|---|---:|---:|---:|
| 12S18P | 61.61 | 4,230 | 1.602 |

### 6. Next pd iteration — the snapshots the composed statement implies

Each value is the composed row divided by what layer 1 multiplies it by, so `pd._mass_rows()` with these values reproduces the composed statement at the frozen geometry (asserted in the module's selfcheck).

| pd symbol | pd now | implied | Δ | owner |
|---|---:|---:|---:|---|
| `WING_KG_M2` | 3.4267 | 3.4268 | +0.0001 | lam |
| `BOOM_TAIL_KG_M2` | 4.7200 | 4.7223 | +0.0023 | lam |
| `POD_MASS_REF` | 5.1828 | 5.1602 | -0.0226 | lam+loft |
| `POD_L_REF` | 2.7733 | 2.7598 | -0.0135 | loft |
| `POD_SHELL_KG_M` | 1.4726 | 1.4728 | +0.0002 | lam |
| `POD_AFT_OF_TE` | 0.5990 | 0.5990 | +0.0000 | loft |
| `PROP_MASS` | 0.1702 | 0.1706 | +0.0004 | prop |
| `ESC_HEATSINK_MASS` | 0.1506 | 0.1499 | -0.0007 | install |
| `MOTOR_GROUP_MASS_U11` | 1.5076 | 1.5049 | -0.0027 | install+prop |
| `PACK_CELL_FRAC` | 0.8699 | 0.8699 | -0.0000 | install+env |
| `STRUCT_PACK_FRAC` | 0.0246 | 0.0246 | +0.0000 | install |
| `GIMBAL_MASS` | 3.9742 | 3.9742 | -0.0000 | isr |
| `HARNESS_MASS` | 2.1301 | 2.1207 | -0.0094 | sys+install+ops |
| `SERVO_MASS` | 0.8504 | 0.8500 | -0.0004 | dyn |
| `REC_FRAC` | 0.1145 | 0.1146 | +0.0001 | rec |
| `HEATER_MASS` | 0.1350 | 0.1350 | -0.0000 | env |
| `ETA_PROP_CRUISE` | 0.7976 | 0.7977 | +0.0001 | prop |
| `ETA_PROP_CLIMB` | 0.7037 | 0.7039 | +0.0002 | prop |
| `HOTEL_W` | 132.2100 | 132.2074 | -0.0026 | sys |
| `ETA_M_CRUISE_CITED` | 0.9226 | 0.9226 | -0.0000 | — |
| `ETA_ESC_CRUISE_CITED` | 0.9803 | 0.9804 | +0.0001 | — |

`NEXT_PD_SNAPSHOTS` as exported:

```python
NEXT_PD_SNAPSHOTS = {
    'WING_KG_M2': 3.426831252877073,
    'BOOM_TAIL_KG_M2': 4.722276025167966,
    'POD_MASS_REF': 5.160167610819489,
    'POD_L_REF': 2.7597525202662148,
    'POD_SHELL_KG_M': 1.4727666669796309,
    'POD_AFT_OF_TE': 0.599,
    'PROP_MASS': 0.1706127794891118,
    'ESC_HEATSINK_MASS': 0.1499445,
    'MOTOR_GROUP_MASS_U11': 1.5049181589840404,
    'PACK_CELL_FRAC': 0.8698537334641712,
    'STRUCT_PACK_FRAC': 0.024623312644584196,
    'GIMBAL_MASS': 3.974165449614283,
    'HARNESS_MASS': 2.120678302368299,
    'SERVO_MASS': 0.85,
    'REC_FRAC': 0.11457285168510495,
    'HEATER_MASS': 0.13499999999999998,
}
```

`pd.size_design()` re-run with these in its loop, 1.5 h on station:

| chain | MTOW (kg) | S (m²) | pack | climb (min) |
|---|---:|---:|---|---:|
| full layer-3 chain | 61.19 | 4.424 | 12S18P | 29 |
| layer 1's chain (masses only) | 61.23 | 4.427 | 12S18P | 29 |
| full chain + R-SYS-16 loom | 61.19 | 4.424 | 12S18P | 29 |

The map `pd.size_design()` iterates (full chain, one step):

| trial (kg) | → (kg) | excess (kg) | climb (min) |
|---|---:|---:|---:|
| 61.25 | 61.23 | -0.02 | 29 |
| 70.44 | 67.67 | -2.77 | 29 |
| 79.63 | 74.16 | -5.47 | 28 |
| 88.82 | 80.71 | -8.11 | 28 |
| 98.01 | 87.31 | -10.69 | 28 |
| 107.19 | 93.97 | -13.23 | 27 |
| 116.38 | 100.68 | -15.71 | 27 |
| 125.57 | 107.44 | -18.13 | 27 |
| 134.76 | 114.26 | -20.49 | 27 |
| 143.95 | 121.14 | -22.81 | 27 |
| 153.13 | 128.07 | -25.06 | 27 |

With the implied snapshots in its loop, pd.size_design() closes 1.5 h at 61.19 kg on a 4.42 m² wing with a 12S18P pack.

### 7. Re-baseline 2 convergence

| figure | unit | composed | layer 1 | Δ | tolerance | verdict |
|---|---|---:|---:|---:|---:|---|
| MTOW, full set | kg | 61.611 | 61.573 | +0.039 | 1.231 | converged |
| aft static margin, governing | MAC | 6.43% | 7.07% | -0.65% | 1.00% | converged |
| on station, full layer-3 chain | h | 1.602 | 1.602 | +0.000 | 0.040 | converged |
| recovery row | kg | 7.059 | 7.013 | +0.046 | 0.140 | converged |
| roll inertia I_xx (dyn's model) | kg m^2 | 57.410 | 57.401 | +0.009 | 2.870 | converged |

### 8. Launch and recovery

Layer 1's 3.00 m stroke at sea level: 4.02 g and 7,284 J at the composed mass (limit 6.0 g). `ops`'s adopted launcher at its corner needs **6.79 bar(g)** against 8.0 design / 10 rated, stores 120.7 kJ, and puts **5.89 g** on the gimbal; the release climb gradient is 0.110 against 0.08. Layer 2's ideal airbag stroke is 327 mm at any mass; `rec`'s as-built bag (624 mm) at the composed mass peaks at 5.14 g and holds; the composed mass needs a 624 mm bag and a 60.9 m² canopy.

### 9. Not-to-exceed growth

Dead mass at a station, recovery hardware frozen. Negative figures are already exceeded and give the mass that must come off (or, for the balance gates, the least ballast or shed mass that restores them).

**A. From layer 1's aircraft (61.57 kg, layer 1's chain):**

| gate | station x (m) | NTE growth (kg) |
|---|---:|---:|
| on-station >= 1.5 h | — | +1.66 |
| catapult (ops rail at its corner) | — | +1.25 |
| airbag (rec's bag as built) | — | +15.34 |
| catapult sub-gate: reservoir charge <= design | — | +5.64 |
| catapult sub-gate: peak g <= CAT_G_MAX | — | +1.25 |
| catapult sub-gate: climb gradient >= gate | — | +28.36 |
| static-margin gates, growth at the pack (pack group station) | 0.545 | +5.13 |
| static-margin gates, growth at the airframe (wing row station) | 1.588 | +26.71 |
| static-margin gates, growth at the empennage (tail row station) | 3.393 | +0.43 |
| static-margin gates, growth at the nose (pd.X_BALLAST) | 0.050 | +3.23 |

First to go: **static-margin gates**, +0.43 kg (growth at the empennage).

**B. On the composed aircraft (61.61 kg, full layer-3 chain):**

| gate | station x (m) | margin (kg) |
|---|---:|---:|
| on-station >= 1.5 h | — | +1.66 |
| catapult (ops rail at its corner) | — | +1.21 |
| airbag (rec's bag as built) | — | +15.29 |
| catapult sub-gate: reservoir charge <= design | — | +5.60 |
| catapult sub-gate: peak g <= CAT_G_MAX | — | +1.21 |
| catapult sub-gate: climb gradient >= gate | — | +28.33 |
| static-margin gates, growth at the pack (pack group station) | 0.545 | +5.43 |
| static-margin gates, growth at the airframe (wing row station) | 1.588 | +18.39 |
| static-margin gates, growth at the empennage (tail row station) | 3.393 | +0.30 |
| static-margin gates, growth at the nose (pd.X_BALLAST) | 0.050 | +3.42 |

Ranked by exceedance: catapult (ops rail at its corner) +1.21 kg; on-station >= 1.5 h +1.66 kg; airbag (rec's bag as built) +15.29 kg; static-margin gates +18.39 kg (at the airframe).

### 10. Upstream and cross-module findings

| kind | file | symbol | finding |
|---|---|---|---|
| UPSTREAM | `fischer26e_pd.py` | `MTOW / section-4 snapshots` | frozen 61.57 kg; the re-run build-ups compose to 61.61 kg (+0.04). The snapshot values that carry it are NEXT_PD_SNAPSHOTS (section 7). |
| UPSTREAM | `fischer26e_pd.py` | `mass_items() recovery row` | REC_FRAC x pd._SIZED['m'] (61.25 kg) = 7.013 kg, not REC_FRAC x MTOW = 7.050 kg: the row lags the mass it lowers (rec's finding, confirmed here). |
| UPSTREAM | `fischer26e_pd.py` | `HOTEL_W` | 132.21 W against sys's 132.21 W on this aircraft (sys's finding); the full chain flies sys's figure. |
| CROSS-MODULE | `fischer26e_flutter.py` | `SERVO_EACH` | the modal models carry 5 servos of 0.170 kg (pd.SERVO_MASS / 5); dyn selects 0.850 kg: the control surfaces' point masses are -0.000 kg off in the aileron and tail modes. |
| CROSS-MODULE | `fischer26e_dyn.py` | `I_XX (and the plants fcs flies)` | 57.40 kg m^2 on layer 1's statement; composed 57.41 kg m^2 (+0.0%). |

### Calculator listing

```
============================================================================================
FISCHER 26E — LAYER 3 WAVE 2 `mass`: THE COMPOSED WEIGHT STATEMENT (re-baseline 2)
============================================================================================
  layer 1 sized 61.573 kg, 4.45 m^2, 12S18P for 1.5 h on station, with the v1 layer-3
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
    wing structure, ailerons, balance             15.249      lam  15.249  +0.001  CALCULATED
  fuselage pod
    pod shell, frames, carry-through, bulkheads    5.163      lam   4.983  -0.180  CALCULATED
    pod stretch to loft's length, +0.000 m         0.000     loft   0.000  +0.000  CALCULATED
    pod shell on loft's drawn area (lam's cited    0.000     loft  -0.046  -0.046  CALCULATED
    wing-body fillet                               0.000     loft   0.223  +0.223  CALCULATED
  tail booms + empennage
    booms, h-tail, fins, balance                   5.525      lam   5.527  +0.003  CALCULATED
  motor + ESC + propeller + mount
    motor (R-PD-MOTOR, torque-scaled)              1.572     prop   1.572  +0.000  CALCULATED
    ESC                                            0.200        -   0.200  +0.000  ESTIMATED
    propeller                                      0.170     prop   0.171  +0.000  CALCULATED
    ESC heatsink + ram duct                        0.151  install   0.150  -0.001  CALCULATED
    mount: plate, standoffs, bolts, motor bulkhe   0.207  install   0.208  +0.001  CALCULATED
  battery pack, as built
    cells                                         13.392        -  13.392  +0.000  CALCULATED
    pack overhead: holders, interconnect, BMS, e   2.003  install   2.004  +0.001  CALCULATED
    pack foam beyond install's thickness           0.000      env   0.000  +0.000  CALCULATED
  pack mounting + crash retention
    keel (lam) + rails, straps, latches (install   0.379  install   0.379  +0.000  CALCULATED
  gimbal (cooled-MWIR zoom, or salvage fit)
    turret                                         3.974      isr   3.974  -0.000  CALCULATED
  Starlink Mini + mount                            1.260        -   1.260  +0.000  CITED
  mast gimbals (2)                                 1.200        -   1.200  +0.000  ESTIMATED
  dorsal dome mast                                 0.300        -   0.300  +0.000  ESTIMATED
  avionics (Jetson, FC, GNSS, air data)            0.450        -   0.450  +0.000  ESTIMATED
  harness
    loom: power, signal, coax, install's propuls   2.100      sys   2.091  -0.009  CALCULATED
    ground-power umbilical connector               0.030      ops   0.030  +0.000  ESTIMATED
  servos + linkages                                0.850      dyn   0.850  -0.000  CALCULATED
  recovery system (canopy, bag, airbag)
    canopy, lines, reefing, bag, airbag, turret-   7.013      rec   7.059  +0.046  CALCULATED
  catapult shoe                                    0.250        -   0.250  +0.000  ALLOCATED
  heaters (pitot, gimbal hold)
    pitot, window, turret film, controller         0.135      env   0.135  -0.000  ESTIMATED
  19 parts substituted; every (row, part) owned by exactly one module (asserted); unowned
      parts keep layer 1's value. The zero-revision decomposition reproduces pd.MTOW and
      pd.cg_envelope() to machine precision (asserted).

============================================================================================
2. THE COMPOSED WEIGHT STATEMENT — full set, loft's as-packed stations
============================================================================================
  row                                            L1 kg      kg   delta     x m    z m   %MAC
  wing structure incl. ailerons                 15.249  15.249  +0.001   1.588  0.130  42.0%
  fuselage pod                                   5.163   5.160  -0.003   1.392 -0.008  13.5%
  tail booms + empennage                         5.525   5.527  +0.003   3.393  0.187 305.2%
  motor + ESC + propeller + mount                2.300   2.301  +0.001   2.758  0.014 212.7%
  battery pack, as built                        15.395  15.396  +0.001   0.545  0.000-110.1%
  pack mounting + crash retention                0.379   0.379  +0.000   0.545 -0.030-110.1%
  gimbal (cooled-MWIR zoom, or salvage fit)      3.974   3.974  -0.000   0.220 -0.130-157.5%
  Starlink Mini + mount                          1.260   1.260  +0.000   0.390  0.146-132.7%
  mast gimbals (2)                               1.200   1.200  +0.000   1.574  0.010  40.0%
  dorsal dome mast                               0.300   0.300  +0.000   2.692  0.154 202.9%
  avionics (Jetson, FC, GNSS, air data)          0.450   0.450  +0.000   0.890  0.074 -59.8%
  harness                                        2.130   2.121  -0.009   1.380  0.000  11.6%
  servos + linkages                              0.850   0.850  -0.000   2.839  0.144 224.4%
  recovery system (canopy, bag, airbag)          7.013   7.059  +0.046   2.167 -0.008 126.4%
  catapult shoe                                  0.250   0.250  +0.000   1.421 -0.104  17.7%
  heaters (pitot, gimbal hold)                   0.135   0.135  -0.000   0.545  0.020-110.1%
  MTOW, full set                                61.573  61.611  +0.039   1.471  0.045  24.9%

  HEADLINE: the composed MTOW is 61.61 kg, +0.04 kg (+0.1%) on layer 1's 61.57 kg.
  The recovery system is re-converged at that mass: 7.059 kg (rec published 7.059 kg at its
      own 61.62 kg).
  motor group 2.3010 kg = install's ITEMS sum 2.3010 kg (heatsink + duct inside it, counted
      once).

  DELTA BY MODULE against the pd.MASS_ITEMS rows it replaces
  module    as composed  published  the module's own symbol
  lam            -0.177     -0.278  lam.MASS_DELTA_TOTAL (incl. its keel, rejected here,
                                  and its motor bulkhead, removed)
                                  rows: fuselage pod; tail booms + empennage; wing
                                  structure incl. ailerons
  loft           +0.178     -1.812  loft.POD_MASS_DELTA (its whole areal pod, rejected; its
                                  length and fillet kept)
                                  rows: fuselage pod
  install        +0.002     +0.002  install.PACK_GROUP_DELTA + MOTOR_GROUP_DELTA (incl.
                                  prop's motor and blade; excl. the bus, which install
                                  publishes against no row)
                                  rows: battery pack, as built; motor + ESC + propeller +
                                  mount; pack mounting + crash retention
  prop           +0.000     +0.000  prop.PROP_MASS_DELTA + MOTOR_MASS_DELTA (propeller and
                                  motor parts)
                                  rows: motor + ESC + propeller + mount
  dyn            -0.000     -0.000  dyn.ACTUATION_MASS_DELTA
                                  rows: servos + linkages
  sys            -0.009     -0.009  sys.HARNESS_DELTA_KG (install's bus inside, as install
                                  builds it)
                                  rows: harness
  env            -0.000     -0.000  env.HEATER_ROW_DELTA_KG + FOAM_MASS_DELTA
                                  rows: battery pack, as built; heaters (pitot, gimbal
                                  hold)
  isr            -0.000     -0.000  isr.GIMBAL_MASS_DELTA_N6
                                  rows: gimbal (cooled-MWIR zoom, or salvage fit)
  rec            +0.046     +0.046  rec.DELTA_REC (at rec's own converged mass)
                                  rows: recovery system (canopy, bag, airbag)
  ops            +0.000     +0.000  ops.DELTA_HARNESS
                                  rows: harness
  TOTAL          +0.039             = composed MTOW - layer 1 MTOW +0.039 kg

  BASIS MIX BY MASS
  basis         layer 1 kg   share  composed kg   share
  CALCULATED        13.392   21.7%       57.786   93.8%
  CITED             44.209   71.8%        1.260    2.0%
  ESTIMATED          2.150    3.5%        2.315    3.8%
  ALLOCATED          1.822    3.0%        0.250    0.4%

============================================================================================
3. ADJUDICATIONS — where two modules claim the same hardware (owner once)
============================================================================================
  wing row [lam, flutter]
      -> ADOPTED lam
      rejected: flutter M_WING_TOTAL, -0.000 kg against the adopted value
      CONVERGED: flutter integrates lam's row (-0.44 g, its own strip integration), so
      there is nothing to choose; flutter's rows carry 0.000 kg of servos (v1: 0.850); its
      modal models carry the servos as point masses of 0.170 kg each
  tail row [lam, flutter]
      -> ADOPTED lam
      rejected: flutter M_TAIL_TOTAL, +0.000 kg against the adopted value
      CONVERGED: flutter integrates lam's row (+0.00 g, its own strip integration), so
      there is nothing to choose; flutter's rows carry 0.000 kg of servos (v1: 0.850); its
      modal models carry the servos as point masses of 0.170 kg each
  pod row [lam (laminate), loft (length, fillet, own areal pod), rec (bay stretch)]
      -> ADOPTED lam's laminate on loft's length and drawn area + loft's fillet
      rejected: loft POD_MASS_LOFT, -1.809 kg against the adopted value
      lam sizes the shell on the frame-bay buckling case (2+2 ply / 4 mm PMI, above its
      floor); loft's pod is an areal estimate at the floor gauge. lam lays it on pd's 2.760
      m; loft owns the length (A-11) and stretches it +0.000 m, priced here at lam's 1.473
      kg/m (0.000 kg; 0.000 kg at pd's POD_SHELL_KG_M). rec's own stretch (+0.000 m, 0.000
      kg at pd's rate) is the minimum its bay needs and is inside loft's; rejected
      (difference +0.000 kg). lam's shell is laid on its CITED snapshot of loft's area
      (2.006 m^2); loft now draws 1.981 m^2 (the proud-ball nose, A-50): -0.046 kg at lam's
      areal mass, owner loft (A-10)
  pack mounting (A-8/A-9 closed by lam + install) [install (hardware), lam (keel, frames)]
      -> ADOPTED install.PACK_STRUCT_MASS = lam.M_KEEL_LAM + install.M_PACK_HARDWARE
      rejected: lam's retention frames added to the mounting row as well, +0.166 kg against
        the adopted value
      lam's keel 0.206 kg + install's rails, straps and latches 0.173 kg = 0.379 kg; the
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
      rejected: pd MOTOR_MASS, -0.000 kg against the adopted value
      prop solves the R-PD-MOTOR motor on its own torque scaling; install carries the same
      figure; layer 1's rule is the U11 x MOTOR_POWER_FACTOR
  ESC heatsink + ram duct [install (ITEMS), pd (ESC_HEATSINK_MASS snapshot)]
      -> ADOPTED install, REPLACING pd's part
      rejected: v1 mass: install's figure ADDED on top, +0.150 kg against the adopted value
      layer 1 now carries the heatsink inside MOTOR_GROUP_MASS_U11 (A-7 closed), so the
      substitution replaces pd's part; v1 of this file added it to the mount, which on the
      re-baselined layer 1 is a double count of the value shown
  pack group (pack + mounting rows) [install]
      -> ADOPTED install's build-up
      rejected: layer 1's 0.870 cell fraction + 0.0246 mount fraction, -0.001 kg against
        the adopted value
      a geometric build-up of the same 216 cells (cell fraction 0.8699 as built) against
      the v1 snapshot
  propulsion bus (A-45 closed by sys) [install (bus group, owner of the rule), sys (the loom)]
      -> ADOPTED sys.HARNESS_COMPOSED_KG: sys's loom carries install's cable as install
        builds it
      rejected: install's HV bus row added on top, +1.092 kg against the adopted value
      sys.HARNESS_BUS_KG 1.092 kg = install's HV bus 1.092 kg; the row is read whole
      (sys.HARNESS_COMPOSED_KG 2.121 kg = loom 2.091 + umbilical 0.030); nothing is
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
      rejected: env's ENV_MASS_ROWS film line added to the heater row, +0.080 kg against
        the adopted value
      one film; its mass is install's kg/m^2 x area inside the pack module; layer 1's
      heater row excludes it and so does env's HEATER_ROW_KG (0.135 kg)
  pack foam [install (foam row at env's thickness), env (delta on it)]
      -> ADOPTED install's foam row, env's delta on it
      rejected: removing install's whole foam row, -0.047 kg against the adopted value
      install already lays env's 5 mm (install INS_T 5 mm), so env's FOAM_MASS_DELTA is
      +0.000 kg; a -0.047 kg foam 'delta' is install's entire foam row and is not a change
  servos [dyn (row), flutter (modal point masses)]
      -> ADOPTED dyn
      rejected: flutter 5 x SERVO_EACH, +0.000 kg against the adopted value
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
      the canopy is sized by the mass it lowers; rec converged on 61.62 kg (layer 1's
      airframe + its own delta). Layer 1's row (7.013 kg) is REC_FRAC x pd._SIZED['m'], not
      x MTOW (rec's finding, confirmed)
  had R-SYS-16's loom been adopted, MTOW 61.61 kg (before the recovery system re-converges
      on it)

============================================================================================
4. CG ENVELOPE — composed, every pd.cg_cases() fit, against layer 2's neutral point
============================================================================================
  neutral point (sd.neutral_point) 42.65% MAC; loft's pod gives 42.69% (reported, not
      adopted: layer 2 owns the NP)
  fit                                              L1 kg  L1 %MAC      kg    %MAC      SM
  full set: cooled gimbal, Starlink, masts, dome   61.57   24.33%   61.61  24.93%  17.72%
  salvage EO gimbal, Starlink, masts, dome         58.80   32.91%   58.84  33.53%   9.12%
  full set, masts removed (workshop swap)          60.07   23.13%   60.11  23.74%  18.91%
  salvage gimbal, masts removed                    57.30   31.87%   57.34  32.51%  10.14%
  full set, no Starlink (LOS-only sortie)          60.31   27.61%   60.35  28.22%  14.43%
  salvage gimbal, no Starlink, masts removed       56.04   35.57%   56.08  36.22%   6.43%
  envelope layer 1 23.13% .. 35.57% MAC -> composed 23.74% .. 36.22% MAC
  on the row stations: aft margin 6.43% vs gate 5% -> MET;  fwd 18.91% vs limit 30% -> MET
  layer 1's own aft margin 7.07% (design target 7%); on loft's NP the composed aft margin is 6.47%
  on dyn's element CG (wing in strips, booms and surfaces distributed; servos at their
      surfaces in both models) the most-aft fit sits at 36.21% MAC: aft margin 6.44% -> MET
      (+0.01% against the row-station figure)
  GOVERNING aft margin (the more-aft of the two CGs): 6.43% against 5% -> MET
  closure lever (layer 1's): the pack group at x 0.545 m (loft's station). The most-aft
      pack station that clears the aft gate on the row stations is 0.614 m (+69 mm), on the
      governing CG 0.614 m (+69 mm); with layer 1's 2% design margin on the rows 0.614 m.
  loft's feasible pack run is 0.540 .. 1.450 m: the governing gate station is PACKABLE
  loft's feasible pack run is 0.540 .. 1.450 m: the design-margin station is PACKABLE
  at the nose (x 0.05 m) the balance gates hold with +3.42 kg of headroom

  REVISION SWEEP — each module alone, then all (full-set MTOW, most-aft-fit SM)
    layer 1 (no revision)          61.573 kg   aft SM   7.07%
    lam alone                      61.468 kg   aft SM   7.02%
    loft alone                     61.750 kg   aft SM   7.07%
    install alone                  61.575 kg   aft SM   7.08%
    prop alone                     61.573 kg   aft SM   7.07%
    dyn alone                      61.572 kg   aft SM   6.59%
    sys alone                      61.563 kg   aft SM   7.07%
    env alone                      61.573 kg   aft SM   7.07%
    isr alone                      61.573 kg   aft SM   7.07%
    rec alone                      61.619 kg   aft SM   7.00%
    ops alone                      61.573 kg   aft SM   7.07%
    ALL composed                   61.611 kg   aft SM   6.43%

============================================================================================
5. INERTIA — dyn.inertia_tensor() on the composed statement (full set, body axes)
============================================================================================
  Ixx  layer 1   57.401 kg m^2   composed   57.410 kg m^2   (+0.0%)
  Iyy  layer 1   59.885 kg m^2   composed   59.828 kg m^2   (-0.1%)
  Izz  layer 1  115.666 kg m^2   composed  115.604 kg m^2   (-0.1%)
  Ixz  layer 1    3.719 kg m^2   composed    3.013 kg m^2   (-19.0%)
  dyn published I_XX 57.401 kg m^2 on layer 1's statement (reproduced above); the composed
      figure is the plant dyn and fcs must fly (A-32): mass 61.61 kg, element CG 24.92%
      MAC.

============================================================================================
6. THE MISSION AT THE COMPOSED MASS — pd.endurance_at() on four chains
============================================================================================
  design point 500 m field + 3,200 m AGL, ISA; frozen wing 4.45 m^2, frozen pack 4,230 Wh usable
  prop eta cruise/climb 0.798/0.704 (pd 0.798/0.704); sys station hotel 132.2 W (pd 132.2 W)
  chain                                                     at L1 mass  at composed   V TAS    P W
  layer 1: pd eta, pd shaft table, pd hotel                    1.602 h      1.600 h   20.05   1259
  prop's BEMT eta + shaft map, pd U11 motor, pd hotel          1.605 h      1.602 h   20.05   1259
  REJECTED A-48: prop eta + map, pd U11 motor, sys hotel       1.605 h      1.602 h   20.05   1259
  prop eta + map + prop's motor/ESC losses, sys hotel          1.605 h      1.602 h   20.05   1259
  layer 1 reproduced: 1.602155 h = pd.T_ONSTATION_AVAIL 1.602155 h
  A-48: the FULL chain flies prop's motor and ESC losses in cruise (eta_m 0.923 x eta_ESC
      0.980 at prop's cruise trim, against layer 1's U11 model and flat 0.97); at layer 1's
      mass and hotel it gives 1.605 h against prop.T_ONSTATION_FULL 1.605 h (-0.000 h: pd's
      best-endurance speed against prop's trim speed). REJECTED: the U11 chain, 1.602 h at
      the composed mass (-0.000 h).
  ON STATION AT 61.61 kg: 1.602 h against the 1.5 h REQUIREMENT -> MET, margin +6.1 min (+6.8%); against the 1.575 h DESIGN point pd sizes for: +1.6 min (layer 1's chain alone: 1.600 h)
  margin 0.10 h = 6 min; the 1.5 h mission at the composed mass needs 4,089 Wh usable, the
      frozen pack has 4,230 (+142 Wh)
  sensitivity at the composed mass: -3.74 min per kg of growth

  PACK GROWTH AT THE FROZEN WING (whole strings; overhead, retention and recovery follow)
    strings   MTOW kg  usable Wh  on station h
   12S18       61.61      4,230         1.602
  closes at 12S18P: +0 strings, MTOW 61.61 kg (+0.00 kg on the composed aircraft), 1.60 h
    ...and that aircraft needs 6.79 bar(g) and 5.89 g on ops's rail at the corner (design 8.0 bar, 6.0 g)
  cold-theatre kit: the Starlink radome box adds 0.038 kg -> 1.60 h at the design point
  gimbal band (mass only, drag at pd's N6): fixed-85 1.70 h, full zoom 1.36 h

============================================================================================
7. NEXT PD ITERATION — the snapshots the composed statement implies, and the fixed point
============================================================================================
  Each value is the composed row divided by what layer 1 multiplies it by, so that
      pd._mass_rows(S_REF, pack, MTOW) with these values returns the composed statement at
      the frozen geometry (asserted in selfcheck). Layer 1 adopts them; this file does not
      edit pd.
  pd symbol                    pd now    implied     delta       %  owner
  WING_KG_M2                   3.4267     3.4268   +0.0001   +0.0%  lam
  BOOM_TAIL_KG_M2              4.7200     4.7223   +0.0023   +0.0%  lam
  POD_MASS_REF                 5.1828     5.1602   -0.0226   -0.4%  lam+loft
  POD_L_REF                    2.7733     2.7598   -0.0135   -0.5%  loft
  POD_SHELL_KG_M               1.4726     1.4728   +0.0002   +0.0%  lam
  POD_AFT_OF_TE                0.5990     0.5990   +0.0000   +0.0%  loft
  PROP_MASS                    0.1702     0.1706   +0.0004   +0.2%  prop
  ESC_HEATSINK_MASS            0.1506     0.1499   -0.0007   -0.4%  install
  MOTOR_GROUP_MASS_U11         1.5076     1.5049   -0.0027   -0.2%  install+prop
  PACK_CELL_FRAC               0.8699     0.8699   -0.0000   -0.0%  install+env
  STRUCT_PACK_FRAC             0.0246     0.0246   +0.0000   +0.1%  install
  GIMBAL_MASS                  3.9742     3.9742   -0.0000   -0.0%  isr
  HARNESS_MASS                 2.1301     2.1207   -0.0094   -0.4%  sys+install+ops
  SERVO_MASS                   0.8504     0.8500   -0.0004   -0.0%  dyn
  REC_FRAC                     0.1145     0.1146   +0.0001   +0.1%  rec
  HEATER_MASS                  0.1350     0.1350   -0.0000   -0.0%  env
  ETA_PROP_CRUISE              0.7976     0.7977   +0.0001   +0.0%  prop
  ETA_PROP_CLIMB               0.7037     0.7039   +0.0002   +0.0%  prop
  HOTEL_W                    132.2100   132.2074   -0.0026   -0.0%  sys
  ETA_M_CRUISE_CITED           0.9226     0.9226   -0.0000   -0.0%  -
  ETA_ESC_CRUISE_CITED         0.9803     0.9804   +0.0001   +0.0%  -
  unchanged (no layer-3 owner): CAT_SHOE_MASS 0.250 kg, the Starlink, mast, dome and
      avionics rows; ESC_MASS 0.200 kg (install keeps the class figure). POD_AFT_OF_TE
      0.599 m is loft's (L_POD 2.760 m); the pod is then priced by lam's 1.473 kg/m. prop's
      shaft map (shaft_power_available_bemt) replaces pd.SHAFT_WOT_TABLE on the full chain.
  A-48, the cruise motor x ESC the full chain flies (pd has no cruise-motor symbol: its
      motor is the U11 KV/Rm/I0 model; layer 1 adopts prop's losses or these constants):
      eta_motor_cruise (prop.ETA_MOTOR_CRUISE) 0.9226; eta_ESC_cruise (prop.ETA_ESC_CRUISE;
      pd.ETA_ESC) 0.9804 (pd: flat ETA_ESC 0.97).

  pd.size_design() WITH THESE IN ITS LOOP — the next fixed point for the DESIGN station time 1.575 h (pd.T_ONSTATION_DESIGN = 1.5 h requirement x 1.05)
    full layer-3 chain MTOW 61.19 kg, S 4.424 m^2 (b 6.65 m), pack 15.17 kg -> 12S18P, pack
                                    fraction 24.8%, climb 29 min
    layer 1's chain (masses only) MTOW 61.23 kg, S 4.427 m^2 (b 6.65 m), pack 15.19 kg ->
                                    12S18P, pack fraction 24.8%, climb 29 min
    full chain + R-SYS-16 loom MTOW 61.19 kg, S 4.424 m^2 (b 6.65 m), pack 15.17 kg ->
                                    12S18P, pack fraction 24.8%, climb 29 min

  THE MAP pd.size_design() ITERATES, full chain (one step: trial mass -> the mass its rows sum to)
    trial kg     -> kg  excess kg  climb min
       61.25     61.23      -0.02       29.4
       70.44     67.67      -2.77       28.7
       79.63     74.16      -5.47       28.3
       88.82     80.71      -8.11       27.9
       98.01     87.31     -10.69       27.6
      107.19     93.97     -13.23       27.3
      116.38    100.68     -15.71       27.1
      125.57    107.44     -18.13       26.9
      134.76    114.26     -20.49       26.8
      143.95    121.14     -22.81       26.6
      153.13    128.07     -25.06       26.5
  against this iteration's layer 1 (61.25 kg at the fixed point, 4.428 m^2, 12S18P): -0.06
      kg, -0.005 m^2, +0 strings. The package has converged when this row stops moving
      between iterations.

============================================================================================
8. RE-BASELINE 2 CONVERGENCE — the composed statement vs the aircraft layer 1 now carries
============================================================================================
  figure                                 unit   composed    layer 1     delta      tol  verdict
  MTOW, full set                           kg     61.611     61.573    +0.039    1.231  CONVERGED
  aft static margin, governing            MAC      6.43%      7.07%    -0.65%    1.00%  CONVERGED
  on station, full layer-3 chain            h      1.602      1.602    +0.000    0.040  CONVERGED
  recovery row                             kg      7.059      7.013    +0.046    0.140  CONVERGED
  roll inertia I_xx (dyn's model)      kg m^2     57.410     57.401    +0.009    2.870  CONVERGED
  5 of 5 converged. Row by row (composed - pd, and the pd snapshot it tests):
    wing structure incl. ailerons                  15.249   15.249   +0.001   +0.0%
    fuselage pod                                    5.163    5.160   -0.003   -0.1%
    tail booms + empennage                          5.525    5.527   +0.003   +0.0%
    motor + ESC + propeller + mount                 2.300    2.301   +0.001   +0.1%
    battery pack, as built                         15.395   15.396   +0.001   +0.0%
    pack mounting + crash retention                 0.379    0.379   +0.000   +0.1%
    gimbal (cooled-MWIR zoom, or salvage fit)       3.974    3.974   -0.000   -0.0%
    harness                                         2.130    2.121   -0.009   -0.4%
    servos + linkages                               0.850    0.850   -0.000   -0.0%
    recovery system (canopy, bag, airbag)           7.013    7.059   +0.046   +0.6%
  what did NOT converge is the layer-3 re-run moving on the new aircraft (a thicker pod, a
      heavier loom, bigger servos), not an error: section 7 carries each into layer 1's
      next iteration.

============================================================================================
9. LAUNCH AND RECOVERY AT THE COMPOSED MASS
============================================================================================
  layer 1's stroke (3.00 m, sea level): V_exit 15.37 -> 15.38 m/s, KE 7,275 -> 7,284 J,
      4.02 -> 4.02 g (limit 6.0), gradient 0.112 (gate 0.08)
  ops's adopted launcher: stroke 3.00 m, bore 200 mm, reservoir 212.3 L, at its corner
      (1,500 m, ISA+35)
                            at L1 mass   at composed  limit
  reservoir charge, bar(g)        6.78          6.79  8.0 design / 10 rated
  stored energy, kJ             120.53        120.73  192.18 at the rated charge
  aircraft KE at exit, kJ         9.48          9.49  
  climb gradient                 0.110         0.110  >= 0.08
  peak g on the aircraft          5.89          5.89  <= 6.0
  the composed aircraft on ops's rail at the corner: MET

  airbag, layer 2's ideal stroke v^2/(2 n g eta) = 327 mm — independent of mass by
      construction (the bag is sized per unit mass); the mass enters through the vent and
      the bag's pressure, which is rec's model:
    rec's own mass  bag 624 mm, 5.0 m/s: peak 5.14 g (<= 6.0), stroke 343.9 mm, end 279.7 mm
                    MET: the bag stops the aircraft with rec's residual pad under the proud
                    ball
    layer 1 mass    bag 624 mm, 5.0 m/s: peak 5.14 g (<= 6.0), stroke 343.9 mm, end 279.7 mm
                    MET: the bag stops the aircraft with rec's residual pad under the proud
                    ball
    composed mass   bag 624 mm, 5.0 m/s: peak 5.14 g (<= 6.0), stroke 343.9 mm, end 279.7 mm
                    MET: the bag stops the aircraft with rec's residual pad under the proud
                    ball
    bag height the composed mass needs (rec._airbag_sizing, proud ball 144 mm, every corner): 624 mm vs 624 mm as built (+0 mm; rec's retract option, NOT adopted, 430 mm)
    canopy for 5.0 m/s at the composed mass: S_o 60.91 m^2 (rec's build 60.92 m^2)

============================================================================================
10. NOT-TO-EXCEED GROWTH — kg of dead mass before each gate goes (recovery hardware frozen)
============================================================================================
  negative = the gate is already exceeded and the figure is what must come OFF; the balance
  interval is the dead mass at that station that keeps every fit inside both SM gates
  A. from layer 1's aircraft (61.57 kg, layer 1's chain and stations):
    on-station >= 1.5 h                         +1.66 kg
    catapult (ops rail at its corner)           +1.25 kg
    airbag (rec's bag as built)                +15.34 kg
      catapult: reservoir charge <= design        +5.64 kg
      catapult: peak g <= CAT_G_MAX               +1.25 kg
      catapult: climb gradient >= gate           +28.36 kg
    growth at                         x m   balance lo..hi kg   margin  first to go
    pack (pack group station)       0.545        -0.79..+5.13    +5.13  catapult
    airframe (wing row station)     1.588      -21.45..+26.71   +26.71  catapult
    empennage (tail row station)    3.393        -2.15..+0.43    +0.43  balance
    nose (pd.X_BALLAST)             0.050        -0.53..+3.23    +3.23  catapult
    FIRST TO GO: static-margin gates, +0.43 kg (growth at the empennage)
    then: catapult +1.25 kg; on-station >= 1.5 h +1.66 kg; static-margin gates @ nose +3.23
          kg; static-margin gates @ pack +5.13 kg
    (on the full layer-3 chain the on-station gate at layer 1's mass is +1.70 kg)

  B. on the composed aircraft (61.61 kg, full layer-3 chain, loft's stations):
    on-station >= 1.5 h                         +1.66 kg
    catapult (ops rail at its corner)           +1.21 kg
    airbag (rec's bag as built)                +15.29 kg
      catapult: reservoir charge <= design        +5.60 kg
      catapult: peak g <= CAT_G_MAX               +1.21 kg
      catapult: climb gradient >= gate           +28.33 kg
    growth at                         x m   balance lo..hi kg   margin  first to go
    pack (pack group station)       0.545        -0.54..+5.43    +5.43  catapult
    airframe (wing row station)     1.588      -22.72..+18.39   +18.39  catapult
    empennage (tail row station)    3.393        -2.28..+0.30    +0.30  balance
    nose (pd.X_BALLAST)             0.050        -0.36..+3.42    +3.42  catapult
    ranked by exceedance (balance at its cheapest station):
      catapult (ops rail at its corner)           +1.21 kg
      on-station >= 1.5 h                         +1.66 kg
      airbag (rec's bag as built)                +15.29 kg
      static-margin gates                        +18.39 kg  at the airframe

============================================================================================
11. REQUIREMENTS THIS FILE ISSUES
============================================================================================
  R-MASS-1 FIRST-ARTICLE WEIGHING: every composed row weighed; acceptance within the owning
            module's band (lam's +/-5% first-article band on the structure), the total
            within 2% of 61.61 kg, and the CG within 1 % MAC of 24.93% on the full set.
  R-MASS-2 MISSION: at 61.61 kg the 1.5 h requirement is held (1.60 h on the full chain).
            Margin +1.66 kg of growth.
  R-MASS-3 LAUNCH: ops's launcher at its corner at 61.61 kg needs 6.79 bar(g) and gives
            5.89 g -> MET; growth margin +1.21 kg. `ops` owns it.
  R-MASS-4 RECOVERY: rec's canopy and bag re-converged at 61.61 kg — canopy 60.91 m^2, bag
            h0 >= 624 mm; drop test at the composed mass.
  R-MASS-5 BALANCE: on the composed statement the most-aft fit's governing margin is 6.43%
            (gate 5%, MET); the pack group station shall be at most 0.614 m (inside loft's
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
      frozen 61.57 kg; the re-run build-ups compose to 61.61 kg (+0.04). The snapshot
      values that carry it are NEXT_PD_SNAPSHOTS (section 7).
  UPSTREAM FINDING  fischer26e_pd.py  mass_items() recovery row
      REC_FRAC x pd._SIZED['m'] (61.25 kg) = 7.013 kg, not REC_FRAC x MTOW = 7.050 kg: the
      row lags the mass it lowers (rec's finding, confirmed here).
  UPSTREAM FINDING  fischer26e_pd.py  HOTEL_W
      132.21 W against sys's 132.21 W on this aircraft (sys's finding); the full chain
      flies sys's figure.
  CROSS-MODULE FINDING  fischer26e_flutter.py  SERVO_EACH
      the modal models carry 5 servos of 0.170 kg (pd.SERVO_MASS / 5); dyn selects 0.850
      kg: the control surfaces' point masses are -0.000 kg off in the aileron and tail
      modes.
  CROSS-MODULE FINDING  fischer26e_dyn.py  I_XX (and the plants fcs flies)
      57.40 kg m^2 on layer 1's statement; composed 57.41 kg m^2 (+0.0%).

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
