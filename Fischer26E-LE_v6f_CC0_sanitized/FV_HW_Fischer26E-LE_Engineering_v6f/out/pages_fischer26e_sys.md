<a id="fischer26e-sys"></a>
<!-- page: /chapters/fischer26e-systems.html | slug: fischer26e-systems -->

```yaml
id: "F.E-SYS"
title: Fischer 26E — Electrical, Links, RF, Safety and Requirements
cluster: FISCHER26
source: /chapters/fischer26e-systems.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.7A", "F.1"]
related: ["F.E-ENV", "F.E-DYN", "F.E-INSTALL", "F.M-SD"]
influences: ["F.E-MASS", "F.E-FCS", "F.E-OPS", "F.E-FLUTTER"]
status: reference
trl: 2
```

## Fischer 26E — Electrical, Links, RF, Safety and Requirements

*Source page:* `/chapters/fischer26e-systems.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-SYS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The hotel load built up by item and phase, the DC/DC rails, a harness by gauge and length, the pack as a managed system (balancing, cut-off, SOC on a silicon-anode cell, heater interface, field charging), the Starlink backhaul re-derived from slant range, gases and rain height, a C2 link budget against the radio horizon with an EMCON buffer-and-burst trade, the roll loop against the first structural modes, a top-level FHA, and the requirements-compliance matrix for the package. Computed by `fischer26e_sys.py`; this page is generated from it. Re-baseline 2: the figures `dyn`, `flutter`, `env` and `ops` own are guarded imports, each tagged with its source below.

> **KEY TAKEAWAY:** Re-run on the 61.57 kg, 6.67 m aircraft, the hotel builds up to **132.21 W** against the 132.21 W layer 1 now carries (-0.00 W, inside the 2% convergence band — `dyn`'s servos -4.66 W, R-SYS-16's servo regulators +1.16 W, `env`'s probe +0.54 W, the Starlink's own 48 V converter -0.34 W) and holds **1.60 h** against the 1.5 h requirement; 1 of 6 excursions fall short: hot. The loom is now R-SYS-16's, as layer 1 adopted it: servo power at 24 V to a local regulator at each servo gives **2.091 kg** of loom against **3.241 kg** for the rejected 8 V loom (-1.150 kg), for 1.13 W of regulator loss on station. The harness row converges: the installed loom (sys's runs plus `install`'s propulsion bus as built — sys no longer sizes that cable, A-45) plus `ops`'s umbilical is **2.121 kg** against layer 1's 2.130 kg (-0.009 kg, the pass-1 snapshot taken on the smaller aircraft). A-40 is closed: layer 1 carries the converter's 60 g and this build-up its 1.58 W. The roll loop is now shaped on `flutter`'s modes — wing 6.96 Hz, loaded boom 5.39 Hz — which cap the crossover at **6.8 rad/s**, 3.1× below v1's placeholder ceiling; with the wing mode anywhere in its band (A-49) the admissible roll-rate crossover is **5.81 rad/s** on the post-GVT band (R-FCS-2 gate) — the roll law is `fcs`'s, and the GVT is a gate before first flight; the roll-control rule is **not met** (0.59× the roll break against 2×). The Starlink "0.9 dB" is not a fade margin: the real gain is being **above the 2.9 km Nordic rain height**. The FHA stays honest: recovery is demanded every flight, so the catastrophic rate is **4.1e-03/FH against 1e-06** (R-SYS-11). The matrix counts **41 requirements**: 1 complied, 11 analysis-only, 24 open, 3 do not comply.

### Re-baseline 2 convergence

| figure | sys | pd snapshot | Δ | tolerance | verdict |
|---|---:|---:|---:|---:|---|
| station hotel W (pd.HOTEL_W) | 132.207 | 132.210 | -0.003 | 2% | converged |
| R-SYS-16 harness row kg (pd.HARNESS_MASS) | 2.121 | 2.130 | -0.009 | 5% | converged |
| 8 V loom row kg (HARNESS_MASS_12S_SERVO) | 3.271 | 3.258 | +0.013 | 5% | converged |
| saving kg (HARNESS_R_SYS_16_SAVING) | 1.150 | 1.128 | +0.022 | 5% | converged |

What moved the hotel from v1's build-up (the figure layer 1 now carries), W:

| item | Δ W |
|---|---:|
| servos: dyn's station mean vs v1's placeholder (8 V rail) | -4.66 |
| servos: R-SYS-16 regulators (+ idle) vs v1's 8 V rail | +1.16 |
| pitot: env's icing figure vs v1's class figure, at the ISA duty | +0.54 |
| Starlink: own 48 V converter vs v1's 24 V rail | -0.34 |
| residual | +3.28 |

Every figure a sibling owns, and where this run took it from:

| figure | source |
|---|---|
| pitot | env.P_PITOT_ICING_W |
| servo_avg | dyn.ACTUATION_P_AVG_W |
| servo_peak | dyn.ACTUATION_P_PEAK_W |
| servo_idle | dyn.ACT_POWER['P_idle'] |
| film | env.P_PACK_FILM_STATION_W |
| env_arctic | env.T_ARCTIC_WITH_HEATER_H |
| env_arctic_m40 | env.T_ARCTIC_M40_WITH_HEATER_H |
| bus | install.ITEMS['bus_group'] HV bus |
| umbilical | ops.UMBILICAL_MASS |
| packs | ops.N_PACKS |
| ixx | dyn.I_XX |
| tau_r | dyn.ROLL_TAU |
| spiral | dyn.SPIRAL_T2 |
| wing_f1 | flutter.NOTCH_WING_HZ |
| boom_f1 | flutter.F_TAIL_HEAVE |
| tail_roll | flutter.F_TAIL_ROLL |
| gvt_tol | flutter.GVT_TOL |
| wing_bw | flutter.NOTCH_WING_BW_HZ |

### 1. Electrical load by phase

Built item by item from stated specifications (Starlink Mini 25-40 W, Jetson Orin NX modes, the F.7E cooled-MWIR block, class figures marked ASSUMED for the F.7A mast suite and the rest) and phase by phase, each rail through its converter. The steady figures layer 1 carries are imported by name from `pd.HOTEL_ITEMS`, so the two files cannot drift.

| Phase | s | pack W | DC/DC loss W | Wh |
|---|---:|---:|---:|---:|
| pre-launch, cryocooler cool-down | 480 | 184.2 | 12.7 | 24.6 |
| launch | 60 | 149.0 | 12.1 | 2.5 |
| climb | 1,767 | 135.6 | 10.3 | 66.6 |
| station | 5,400 | 132.2 | 9.6 | 198.3 |
| station, relay-active | 5,400 | 151.0 | 11.1 | 226.6 |
| station, EW-active on the dome | 5,400 | 167.7 | 11.7 | 251.5 |
| station, cold corner | 5,400 | 143.6 | 10.5 | 215.4 |
| station, hot corner | 5,400 | 142.8 | 10.2 | 214.3 |
| descent, glide | 800 | 126.2 | 9.3 | 28.0 |
| post-landing | 300 | 95.0 | 7.4 | 7.9 |

Sortie hotel energy 328 Wh against the 293 Wh layer 1 charges (+35 Wh, 25 Wh of it the 8 min cool-down on internal power). The corrected steady figure is handed to layer 1 by calling `pd.endurance_at(hotel=…)`:

| Case | hotel W | on station h | Δ h | 2 h |
|---|---:|---:|---:|---|
| layer 1 HOTEL_W | 132.2 | 1.60 | +0.00 | met |
| this build-up, station | 132.2 | 1.60 | +0.00 | met |
| relay-active throughout | 151.0 | 1.57 | -0.03 | met |
| EW-active throughout | 167.7 | 1.54 | -0.06 | met |
| cold corner, terminal boxed + `env`'s film | 149.3 | 1.67 | +0.07 | met |
| cold corner, bare-fairing terminal heater | 161.4 | 1.65 | +0.05 | met |
| hot corner | 142.8 | 1.48 | -0.12 | **fails** |

The rails: the Starlink Mini's 48 V input ceiling sits below V_BUS_MAX 50.4 V, so the terminal has its own 48 V converter — its mass is in layer 1's Starlink row now, its 1.58 W loss in this build-up (A-40 closed). The servo supply is rated on `dyn`'s 150 W peak, not its 3.4 W mean: 3.8 A out of each local regulator and 167 W on the 24 V feed (R-SYS-2); the regulators cost 1.13 W on station (0.75 W of it idle) and put the station hotel +1.16 W above the 8 V rail's 131.04 W. At the cold corner the air at 3,700 m is -40 °C against the terminal's -30 °C rating; on a bare fairing that is 16 W of heater (R-SYS-1), and `env`'s cold box is the answer. The cold rows here carry this build-up plus `env`'s pack film only; `env`'s full corner is 1.62 h on layer 1's ISA-31 and 1.62 h at a static -40 °C — `env` owns it and its definition.

### 2. Harness and the pack as a system

Runs are Manhattan-routed between layer 1's stations, gauged to the smaller of a 3% round-trip drop and 10 A/mm² bundled, with signal at AWG 26. The eight heaviest of 24 runs:

| Run | m | A | AWG | kg |
|---|---:|---:|---:|---:|
| pack -> ESC bus, install's AWG 4 (as built) | 2.52 | 81.1 | 4 | 1.092 |
| C2 radio -> mast antenna L (coax) | 2.76 | 0.0 | — | 0.075 |
| C2 radio -> mast antenna R (coax) | 2.76 | 0.0 | — | 0.075 |
| PDU -> mast pod L 12 V + data | 2.76 | 1.3 | 21 | 0.066 |
| PDU -> mast pod R 12 V + data | 2.76 | 1.3 | 21 | 0.066 |
| PDU -> rudder servo L 24 V (via boom) | 4.44 | 1.4 | 22 | 0.060 |
| PDU -> rudder servo R 24 V (via boom) | 4.44 | 1.4 | 22 | 0.060 |
| local 8 V regulators at the servos, 5 x 12 g | 0.00 | 0.0 | — | 0.060 |

Total **2.091 kg** over 52.2 m of route (the 5 regulators 0.060 kg included), centroid at x 1.559 m, 5.2 W of I²R at the station load. The servo-power architectures on the same stations and rules:

| Architecture | status | V out of the pod | servo runs + regulators kg | loom kg | station hotel W |
|---|---|---:|---:|---:|---:|
| 24 V rail to a local 8 V regulator per servo | **adopted** | 24 | 0.342 | 2.091 | 132.21 |
| 8 V centralised at the PDU (v1's loom) | rejected | 8 | 1.492 | 3.241 | 131.04 |
| raw 12S bus to a local 8 V regulator per servo | option | 36 | 0.271 | 2.020 | 132.50 |

The propulsion bus has one owner: `install` (A-45). The loom carries install's cable as built (1.092 kg, `HARNESS_BUS_KG`); sys does not size it. As a cross-check only, at R-PD-MOTOR's rating 1.32 × 60 A = 79.2 A sys's own route and loom rules would take AWG 5 at 0.99% drop, 1.163 kg (+0.072 kg on install's — the double count rev 2's BOM carried); `install` sizes its cable on 81.1 A at AWG 4 (1.092 kg) and it meets install's own rules at the full rating (0.88% drop, 15.7 K rise). The row is one figure for `mass` and `mfg`, nothing subtracted: `HARNESS_MASS_KG` (sys's runs 0.999 + install's bus 1.092) + ops's umbilical 0.030 = **2.121 kg** (`HARNESS_COMPOSED_KG`), -0.009 kg on layer 1's 2.130 kg (R-SYS-14); the R-SYS-16 saving on this aircraft is 1.150 kg against the 1.128 kg layer 1 took (R-SYS-16).

The pack: a 1% group mismatch is 1.15 Ah, which a 0.15 A passive balancer needs 7.7 h to bleed against a 3.7 h charge — **active balancing is required** (R-SYS-3). The 3.0 V cut is a loaded-voltage cut: the IR drop strands 1.1% at cruise and 7.3% in a climb at the +5 °C floor, so the cut is taken on IR-compensated voltage (R-SYS-4). SOC on a silicon-anode cell whose OCV curve is unpublished: coulomb counting is worth 0.43% of capacity over the sortie, a knee-voltage backstop 2.7%, a mid-band voltage estimate 8% — the estimator is a counter re-zeroed at full charge, and R-SYS-5 measures the curve. Field charging: 4.23 kWh usable takes **3.7 h on a 1.5 kW charger** (4,668 Wh AC, 2.6 L of petrol on a small genset), 1.9 h on 3 kW; one aircraft cycles at least 3 packs and the field kit carries 6 (`ops.N_PACKS`, A-33), and nothing charges below +5 °C cell temperature (R-SYS-6).

### 3. Links

| Climate | el ° | clear-air gain dB | rain, ground dB | rain, aircraft dB | total gain dB |
|---|---:|---:|---:|---:|---:|
| Nordic (P.837 zone E) | 25 | 0.23 | 4.4 | 0.0 | **4.6** |
| Nordic (P.837 zone E) | 45 | 0.16 | 2.9 | 0.0 | **3.0** |
| Nordic (P.837 zone E) | 90 | 0.13 | 2.2 | 0.0 | **2.3** |
| Sahel (P.837 zone N) | 25 | 0.23 | 25.5 | 11.3 | **14.5** |
| Sahel (P.837 zone N) | 45 | 0.16 | 21.3 | 7.7 | **13.7** |
| Sahel (P.837 zone N) | 90 | 0.13 | 22.9 | 6.2 | **16.8** |

Doppler at 20.0 m/s is 953 Hz against the satellite's 360 kHz — trivial. The array's 50° half-cone clears the wing in level flight (crest at 1.5°) but a 25° satellite on the high-wing side leaves it above 15° of bank: orbit radius ≥ 153 m, or a tilted mount (R-SYS-7). The uplink need is 11.2 Mbit/s against 12 sustained (R-SYS-8).

C2 at 915 MHz, 1 W into a 2 dBi mast to a 12 dBi GCS: the radio horizon from 3,200 m AGL is 246 km, the 10 dB fade rule holds to **164 km**; the relay-down to a 300 m AGL client holds to 52 km dipole-to-dipole. EMCON buffer-and-burst cuts emission time from 1.7% to 0.05% of the sortie for +0.06 W — the cost is not energy but sensitivity: at 4 Mbit/s the same watt reaches 28 km, not 164.

### 4. Aeroservoelastic

Roll break 9.8 rad/s (τ_R 0.102 s, I_xx 57.40 kg m², `dyn.ROLL_TAU`; the sum over `pd.MASS_ITEMS` here gives 57.80). Structural modes from `flutter` (A-34): wing 6.96 Hz (`flutter.NOTCH_WING_HZ`), boom with the tail on it 5.39 Hz (`flutter.F_TAIL_HEAVE`) — against v1's placeholders of 16.53 Hz (Rayleigh, antisymmetric) and 22.0 Hz (`sd`'s bare tube). The crossover ceiling f_struct/5 falls from 20.8 to **6.8 rad/s**.

| Loop | ω_c rad/s | PM ° | GM dB | gain at f1 dB |
|---|---:|---:|---:|---:|
| roll rule, no notch | 19.6 | 69 | -13.0 | 14.4 |
| roll rule, notch at f1 | 19.6 | 53 | 11.2 | -8.2 |
| structural rule, no notch | 6.8 | 127 | -7.4 | 8.8 |
| structural rule, notch at f1 | 6.8 | 122 | 17.2 | -14.2 |

With the wing mode fixed at its nominal 6.96 Hz, v1's rule admitted 19.6 rad/s; that figure is superseded (A-49). The band-consistent construction — `fcs`'s, on this file's one-mode loop — holds |L| ≤ −8 dB over 0.7–1.4 f with the mode at both edges and the centre of the band, one 20 dB notch of searched width, ≤ 20° of notch phase at crossover:

| band | Hz | notch ζ_p | K_max | ω_c rad/s | notch phase ° |
|---|---|---:|---:|---:|---:|
| flutter | 5.72–8.20 | 1.0 | 0.270 | none | – |
| flutter | 5.72–8.20 | 1.5 | 0.358 | none | – |
| flutter | 5.72–8.20 | 2.0 | 0.420 | none | – |
| gvt | 6.26–7.66 | 1.0 | 0.445 | 2.98 | -7.0 |
| gvt | 6.26–7.66 | 1.5 | 0.529 | 5.81 | -19.8 |
| gvt | 6.26–7.66 | 2.0 | 0.572 | 6.12 | -26.5 |

On flutter's band no notch width leaves the roll-rate loop a crossover; on the post-GVT band it is 5.81 rad/s. `WC_MAX_OK` = **5.81 rad/s** (post-GVT band (R-FCS-2 gate)), 0.59× the roll break: the loop is a rate damper, and the design crossover with the f_struct rule is **5.81 rad/s** — the 2× roll-control rule is not met. This is a cross-check, not a published ceiling: the roll law is `fcs`'s (`fcs.W_TARGET['p']`, full plants, every condition) and it rests on the GVT — R-FCS-2 / R-SD-GVT-1 is a gate before first flight. The notch is centred on a GVT-measured frequency (R-SD-GVT-1, R-SYS-9).

### 5. Safety and compliance

| Hazard | rate /FH | class | mitigation | catastrophic /FH |
|---|---:|---|---|---:|
| H1 loss of thrust | 5.5e-04 | hazardous | glide + forced recovery | 5.5e-06 |
| H2 loss of both links | 4.9e-06 | hazardous | autonomous return + recovery | 4.9e-08 |
| H3 pack thermal runaway | 1.2e-07 | catastrophic | none in flight (barriers: R-SYS-10) | 1.2e-07 |
| H4 gimbal failure | 5.0e-04 | minor | mission abort | 0.0e+00 |
| H5 recovery failure | 4.1e-03 | catastrophic | none (it IS the landing) | 4.1e-03 |
| H6 loss of control (FC, servo) | 1.1e-03 | catastrophic | parachute if commanded | 1.1e-05 |

Sum 4.1e-03/FH against 1e-06; a drop-tested recovery at 1e-03/deployment gives 4.3e-04. Demonstrating 1e-02 with no failures takes 230 drops (R-SYS-13). The pack holds 4.98 kWh, 20 MJ of heat in a full runaway (R-SYS-10).

| ID | owner | status | statement |
|---|---|---|---|
| R-PD-MASS | mass | analysis-only | MTOW solved at 61.57 kg; layer-3 rows replace layer-1 estimates one by one (this file: harness -0.01 kg) |
| R-PD-VC | sd | complied | cruise derived 20.05 m/s TAS; V-n built on it |
| R-PD-CELL | programme | open | Si-anode cell on the bench: capacity at 0.2 C from +25 to -40 C, OCV curve (R-SYS-5), cycle life |
| R-PD-MOTOR | prop/install | open | a motor/prop pair giving 1.32x the U11's WOT shaft power at every density; the propulsion bus carries 79 A of climb here |
| R-PD-CG | pd/mass | analysis-only | wing root LE at 1.300 m solved for balance with the pack against the turret well; mass re-composes it |
| R-PD-PROP | prop | analysis-only | BEMT map replaces the two assumed efficiencies |
| R-PD-PACK-T | env | analysis-only | heater film 5.7 W on station at the layer-1 cold corner (env.P_PACK_FILM_STATION_W); interface in 2b |
| R-PD-SL-T | env/sys | does not comply | terminal rated -30 C, cruise air -40 C at the cold corner; bare-fairing heater 16 W (R-SYS-1), env's cold box |
| R-PD-GIMBAL-G | isr/ops | open | gimbal shock rating quote-only against the rail g |
| R-PD-FILLET | loft | open | filleted junction assumed in the polar |
| R-PD-TURRET | isr | open | turret C_D build-up |
| R-PD-MAST | sys/loft | analysis-only | mast pods are 2 x (7 W) electrically; the drag re-run with faired masts is loft's |
| R-PD-MWIR | isr | open | MWIR GSD vs the ID role |
| R-PD-VOL | loft | not raised | pack fits the pod in two layers at the frozen design |
| R-SD-NP | dyn/isr | open | lattice downwash to band the neutral point |
| R-SD-SHOE-1 | install/lam | open | shoe-through-pack fatigue spectrum |
| R-SD-PACK-1 | install/lam | analysis-only | crash keel sized by install |
| R-SD-BOOM | flutter | analysis-only | boom f1 22.0 Hz bare (sd), 5.39 Hz with the tail on it (flutter.F_TAIL_HEAVE); GVT measures it |
| R-SD-FLUT-1 | flutter | open | V_flutter >= 1.2 V_D = 28.9 m/s EAS |
| R-SD-GVT-1 | programme | open | four modes measured before flight; the notch in section 4 is centred on them |
| R-SD-REEF | rec | analysis-only | full-open deployment below 1.1 V_S1; reefing |
| R-SD-GIMBAL-LAND | isr/rec | open | turret retracts or is qualified to the landing g |
| R-SD-XWIND | ops | does not comply | fins hold 3.5 m/s against 8 m/s |
| R-SD-REC-MASS | rec/mass | analysis-only | recovery mass fixed point |
| R-SD-TRIM | sd | not raised | trim within the elevator reserve at the frozen design |
| R-SYS-1 | env/sys | open | Starlink held >= -30 C at the cold corner: heater <= 16 W on a bare fairing, or env's box; acceptance: -40 C chamber, 30 min at cruise airflow, terminal online |
| R-SYS-2 | sys | analysis-only | servo supply rated for dyn's 150 W peak with 20% headroom: each local regulator 3.8 A at 8 V, the 24 V converter 167 W of servo feed on top of its own loads |
| R-SYS-3 | sys | open | active balancing >= 1.5 A: a 1% group mismatch balanced within one charge (3.7 h) |
| R-SYS-4 | sys | open | low-voltage cut on IR-compensated cell voltage at 3.0 V; stranded capacity <= 1% at the climb current at +5 C |
| R-SYS-5 | programme | open | OCV-SOC curve and hysteresis of the baseline cell measured at +25, +5 and -20 C; SOC estimator error <= 3% of nominal at recovery |
| R-SYS-6 | sys/ops | open | charge inhibit below +5 C cell temperature; field charger 1.5 kW, 3.7 h; 6 packs in the field kit (ops.N_PACKS) |
| R-SYS-7 | ops/isr | open | station bank <= 15 deg (orbit radius >= 153 m) for an uninterrupted Starlink at 25 deg, or a tilted/gimballed terminal mount |
| R-SYS-8 | sys | open | sustained uplink >= 11 Mbit/s measured airborne at 25 deg elevation with the fairing fitted |
| R-SYS-9 | fcs/flutter | open | roll loop: |L| <= -8 dB at every GVT-measured mode below 30 Hz, PM >= 45 deg, GM >= 6 dB; crossover <= f_struct/5 (1.08 Hz on the 5.39 Hz loaded-boom mode, flutter.F_TAIL_HEAVE); the roll law is fcs's: sys's band-consistent cross-check admits 5.81 rad/s on the post-GVT band (R-FCS-2 gate) — the GVT (R-FCS-2 / R-SD-GVT-1) is a gate before first flight |
| R-SYS-10 | install/sys | open | cell-to-cell propagation barrier: a single-cell runaway shall not propagate in a nail test; pack vent sized for 216 x cell gas; rate <= 1e-06/FH |
| R-SYS-11 | ops | does not comply | catastrophic rate 4.1e-03/FH vs 1e-06 objective; a SORA ground-risk case with a cleared recovery zone replaces the 1309 number |
| R-SYS-12 | fcs/ops | open | lost-link (both links) contingency: autonomous return to the recovery point and deploy, demonstrated in HIL and one live flight |
| R-SYS-13 | rec/programme | open | recovery reliability demonstrated <= 1e-02/deployment: 230 failure-free drops at 90% confidence |
| R-SYS-14 | sys/mass | analysis-only | R-SYS-16 loom 0.999 kg by gauge (bus excluded) + install's bus + ops's umbilical = 2.121 kg against layer 1's 2.130 kg row (-0.009 kg); `mass` composes it |
| R-SYS-16 | sys/install | open | ADOPTED (layer 1, pass 2): servo power distributed at 24 V to a local 8 V regulator per servo: loom 2.091 kg vs 3.241 kg centralised (rejected), regulators 1.13 W on station; open until accepted: regulator input >= 23.28 V and output 8 V +/-3% at the 150 W all-servo peak on the built loom, no-load loss <= 0.15 W each |
| R-SYS-15 | sys | open | C2 link: 10 dB fade margin at 164 km demonstrated on a ground-to-air range test at 915 MHz |

**41 requirements** — complied 1, analysis-only 11, open 24, does not comply 3, not raised 2; layers 1-2 print 23 distinct IDs and every one is in the matrix (asserted in `selfcheck()`).

### Calculator listing

```
================================================================================================
FISCHER 26E — LAYER 3 `sys`: ELECTRICAL LOAD, POWER SYSTEM, LINKS, RF, SAFETY, REQUIREMENTS
================================================================================================

1. ELECTRICAL LOAD BY ITEM AND PHASE (W at the rail; the pack sees rail / eta_DCDC)
  item                                          rail  modes (W)
  Starlink Mini terminal                         48V  idle 25.0, mean 30.0, peak 40.0   [Starlink Mini spec 25-40 W]
  Jetson Orin NX + carrier                       12V  10W 12.5, 15W 17.5, 25W 27.5   [NVIDIA power modes + ASSUMED carrier]
  flight controller + GNSS + air data             5V  on 3.7   [ASSUMED class figures]
  pitot heat                                     12V  on 14.0   [env.P_PITOT_ICING_W]
  servos (5), quiescent + actuation               8V  quiescent 3.0, station 3.4, active 17.0   [dyn.ACTUATION_P_AVG_W; active ASSUMED]
  mast-gimbal RF suite, receive (2 pods)         12V  on 14.0   [ASSUMED, F.7A]
  mast-gimbal relay transmit (2 pods)            12V  on 17.3   [ASSUMED, F.7A]
  dorsal dome mast                               24V  standby 5.0, ew 38.3   [layer 1 + ASSUMED]
  C2 / telemetry radio                           12V  rx 3.0, tx 6.3   [ASSUMED class figure]
  cooled-MWIR cryocooler                         24V  cooldown 60.0, steady 25.0, hot 35.0   [F.7E table + layer 1]
  gimbal electronics + stabilisation             24V  on 15.0, slew 35.0   [F.7E table]
  BMS quiescent                                 PACK  on 1.5   [ASSUMED]
  ESC logic, zero throttle                      PACK  on 1.0   [ASSUMED]

  phase                                      s   48V   24V   12V    8V    5V  raw DC/DC  PACK W     Wh
  pre-launch, cryocooler cool-down         480  40.0  75.5  46.8   3.0   3.7  2.5  12.7   184.2   24.6
  launch                                    60  30.0  47.5  36.3  17.0   3.7  2.5  12.1   149.0    2.5
  climb                                   1767  30.0  45.0  35.6   8.5   3.7  2.5  10.3   135.6   66.6
  station                                 5400  30.0  45.0  38.0   3.4   3.7  2.5   9.6   132.2  198.3
  station, relay-active                   5400  30.0  45.0  55.3   3.4   3.7  2.5  11.1   151.0  226.6
  station, EW-active on the dome          5400  30.0  78.3  38.0   3.4   3.7  2.5  11.7   167.7  251.5
  station, cold corner                    5400  30.0  45.0  48.5   3.4   3.7  2.5  10.5   143.6  215.4
  station, hot corner                     5400  30.0  55.0  38.0   3.4   3.7  2.5  10.2   142.8  214.3
  descent, glide                           800  30.0  45.0  30.6   5.1   3.7  2.5   9.3   126.2   28.0
  post-landing                             300  30.0   5.0  43.4   3.0   3.7  2.5   7.4    95.0    7.9
  sortie hotel energy (pre-launch + launch + climb + station + descent + post-landing): 328 Wh
  layer 1 charges 132 W over climb + station + descent = 293 Wh; this build-up: +35 Wh, of which the pre-launch cool-down on internal power is 25 Wh

  STATION STEADY LOAD: 132.2 W at the pack vs layer 1's HOTEL_W 132 W (-0.0 W, -0.0%); DC/DC loss 9.6 W of it
  bus current at the hotel: 3.06 A at 43.2 V nominal, 5.12 A at the 36 V cut on the peak phase

  HANDED TO LAYER 1 — pd.endurance_at(hotel=...) at the frozen pack, on-station hours:
  case                                                  hotel W      h  delta h    P W
  layer 1 HOTEL_W (reference)                             132.2   1.60    +0.00   1258
  this build-up, station                                  132.2   1.60    +0.00   1258
  station, relay-active throughout                        151.0   1.57    -0.03   1277
  station, EW-active throughout                           167.7   1.54    -0.06   1294
  station, cold corner ISA-31, terminal boxed (env)       143.6   1.68    +0.08   1187
    ... boxed + env's 6 W pack film                       149.3   1.67    +0.07   1193
  station, cold corner ISA-31 + bare-fairing heater       161.4   1.65    +0.05   1205
  station, hot corner ISA+35                              142.8   1.48    -0.12   1358
  against the 1.5 h requirement (pd.T_ONSTATION_REQ): station MET (+0.102 h), relay-active MET
     (+0.068 h), EW-active MET (+0.039 h), cold boxed+film MET (+0.173 h), cold bare-fairing MET
     (+0.149 h), hot FAILED (-0.015 h).
  the cold rows above carry this build-up's items and env's pack film only; env's full corner
     (turret hold heater, bearing drag, cold I^2R, probe) is 1.62 h at ISA-31 and 1.62 h at a
     static -40 C [env.T_ARCTIC_WITH_HEATER_H] — env owns that corner, and its definition
     (A-25).
  1 of 6 cases fall short: hot. The base case holds +0.10 h of margin; an excursion that costs
     more than about 86 W of steady hotel for the whole station fails it.
  Starlink at the cold corner: the air at 3,700 m on an ISA-31 day is -40.0 C against the
     terminal's -30 C rating (R-PD-SL-T). On 0.155 m^2 of fairing at 30 W/m^2K (ASSUMED) its own
     30 W lifts it 6.5 K; holding -30 C needs 16 W of heater or an insulated fairing — R-SYS-1;
     `env` refines the fairing.

  DC/DC RAILS (ASSUMED class efficiencies; the loss is heat `env` carries in the pod)
     48V  48.0 V  eta 0.95  station   30.0 W out,   31.6 W in, loss   1.6 W,  0.62 A
     24V  24.0 V  eta 0.94  station   49.5 W out,   52.7 W in, loss   3.2 W,  2.06 A *
     12V  12.0 V  eta 0.92  station   38.0 W out,   41.3 W in, loss   3.3 W,  3.17 A
      5V   5.0 V  eta 0.90  station    3.7 W out,    4.1 W in, loss   0.4 W,  0.74 A
      8V   8.0 V  eta 0.90  station    3.4 W out,    4.5 W in, loss   1.1 W,  0.43 A *
    * 8V: the 5 local servo regulators, 0.75 W idle incl.; their 4.5 W input is in the 24V output
    raw bus 2.5 W (BMS + ESC logic)
  R-SYS-16 ADOPTED, 24 V rail to a local 8 V regulator per servo: 5 regulators at eta 0.90 and
     0.15 W idle each (ASSUMED class figures) cost 1.13 W on station (0.75 W of it idle) and
     17.4 W at dyn's 150 W all-servo peak; at the pack the station hotel is 132.21 W against
     131.04 W on the rejected central 8 V rail (eta 0.93): +1.16 W, the price of regulating
     twice.
  A-40 CLOSED: V_BUS_MAX 50.4 V is above the Starlink Mini's 48 V input ceiling (+2.4 V). Layer
     1 now carries the converter's MASS (60 g, pd.STARLINK_DCDC_MASS, in the 'Starlink Mini +
     mount' row); this build-up carries its LOSS: a 48 V buck-boost at eta 0.95 (ASSUMED) costs
     1.58 W at the 30 W mean draw and 2.11 W at the 40 W peak, inside the 9.6 W station DC/DC
     loss above; layer 1's 2.21 W correction row is where it lives in pd.HOTEL_W.

  SIBLING FIGURES, IMPORTED (guarded) — source of every figure a sibling owns:
    servo actuation, station mean incl. idle        3.42 W   [dyn.ACTUATION_P_AVG_W]
    servo idle (holding)                            3.00 W   [dyn.ACT_POWER['P_idle']]
    servo peak (all at once)                      150.00 W   [dyn.ACTUATION_P_PEAK_W]
    pitot heater budget                            14.00 W   [env.P_PITOT_ICING_W]
    pack film, station, layer-1 cold corner         5.70 W   [env.P_PACK_FILM_STATION_W]
  v1's placeholders beside them: servos 7.75 W on station (-4.33 W), pitot 12.0 W (+2.00 W when
     ON, +0.50 W at the 25% ISA duty). The 150 W servo peak is 3.8 A out of each local regulator
     and 167 W (7.0 A) on the 24 V feed: the regulators and the feeding converter are sized on
     it, not on the mean (R-SYS-2).

================================================================================================
2a. THE HARNESS — a loom by gauge and length from layer 1's stations
================================================================================================
  rules: 3% round-trip drop (power), 1% (propulsion bus), J <= 10 A/mm^2 bundled (ASSUMED), AWG 8-28 (bus to 4), signal AWG 26; Manhattan route x 1.10 + 0.30 m loops
  run                                                    m     A  AWG  drop  A/mm2 wires     kg
  pack -> ESC signal (BMS enable, sense)              2.63   0.0    -  0.0%    0.0     3  0.028
  pack -> PDU hotel feed                              0.77   5.1   20  0.7%    9.9     2  0.024
  pack BMS sense + heater control                     0.77   0.0    -  0.0%    0.0     4  0.021
  PDU -> Starlink 48 V (its converter at the PDU)     0.94   0.8   27  0.5%    8.2     2  0.016
  Jetson <-> Starlink Ethernet                        0.94   0.0    -  0.0%    0.0     8  0.033
  PDU -> gimbal 24 V (cryo cool-down + slew)          1.24   4.0   21  1.7%    9.6     2  0.027
  Jetson <-> gimbal Ethernet + control                1.24   0.0    -  0.0%    0.0    12  0.049
  PDU -> Jetson 12 V                                  0.30   2.3   23  0.8%    8.9     2  0.016
  Jetson <-> FC serial, FC -> ESC signal              2.24   0.0    -  0.0%    0.0     6  0.041
  PDU -> mast pod L 12 V + data                       2.76   1.3   21  2.5%    3.2     6  0.066
  PDU -> mast pod R 12 V + data                       2.76   1.3   21  2.5%    3.2     6  0.066
  C2 radio -> mast antenna L (coax)                   2.76   0.0    -  0.0%    0.0     1  0.075
  C2 radio -> mast antenna R (coax)                   2.76   0.0    -  0.0%    0.0     1  0.075
  PDU -> dome mast 24 V + CAN                         2.39   1.6   24  2.7%    7.8     4  0.037
  PDU -> aileron servo L 24 V                         4.25   1.4   22  2.6%    4.3     3  0.058
  PDU -> aileron servo R 24 V                         4.25   1.4   22  2.6%    4.3     3  0.058
  PDU -> elevator servo 24 V (via boom)               3.52   1.4   23  2.7%    5.4     3  0.045
  PDU -> rudder servo L 24 V (via boom)               4.44   1.4   22  2.7%    4.3     3  0.060
  PDU -> rudder servo R 24 V (via boom)               4.44   1.4   22  2.7%    4.3     3  0.060
  PDU -> pitot heat 12 V                              1.32   1.2   25  2.7%    7.2     2  0.020
  GNSS antenna coax                                   0.96   0.0    -  0.0%    0.0     1  0.035
  recovery release + pilot-chute firing               1.99   0.0    -  0.0%    0.0     4  0.029
  pack -> ESC bus, install's AWG 4 (as built)         2.52  81.1    4  0.8%    3.8     2  1.092
  local 8 V regulators at the servos, 5 x 12 g        0.00   0.0    -  0.0%    0.0     0  0.060
  TOTAL                                               52.2                          2.091
  SERVO POWER (R-SYS-16, ADOPTED by layer 1 in pass 2): 24 V rail to a local 8 V regulator per
     servo. Each run carries dyn's 30 W per-servo peak [dyn.ACTUATION_P_PEAK_W] over the
     regulator's eta 0.90 plus its 0.15 W idle at 24 V, sized by the same drop / density / gauge
     rules; the 5 regulators (0.060 kg) are a row of the loom.
  the 5 servo runs are 0.282 kg + 0.060 kg of regulators, against 1.492 kg of 8 V runs from the
     pod: the loom is 2.091 kg against 3.241 kg for the centralised 8 V loom (-1.150 kg).

  SERVO-POWER ARCHITECTURES (same stations, same rules; the drawn design first)
  architecture                                                  AWG servo kg  loom kg  hotel W
  24 V rail to a local 8 V regulator per servo       ADOPTED  22/23    0.342    2.091   132.21
  8 V centralised at the PDU (v1's loom)            REJECTED  13/14    1.492    3.241   131.04
  raw 12S bus to a local 8 V regulator per servo      option  25/26    0.271    2.020   132.50
  the raw-bus option is -0.071 kg and +0.30 W against the adopted 24 V feed; it saves copper but
     costs station power (+0.44 Wh over the 1.5 h station) and puts the whole discharge on a 60
     V part at each servo; the regulated 24 V feed stands.

  PROPULSION BUS (pack -> ESC): ONE OWNER, install (A-45). The loom above carries install's
     cable as built, 1.092 kg [install.ITEMS['bus_group'] HV bus]; sys does not size it into the
     loom. CROSS-CHECK only (not carried): at R-PD-MOTOR's rating 1.32 x 60 A = 79.2 A on sys's
     own route (2.63 m, pack centre to ESC) and loom rules, sys would take AWG 5 at 0.99% drop
     and 4.7 A/mm^2 (meets the 1% / 10 A/mm^2 rules), 1.163 kg with sleeving and routing —
     +0.072 kg on install's figure, the double count rev 2's BOM carried.
  install sizes its bus on 81.1 A (prop's worst WOT point; +1.9 A against the rating), 2.52 m
     per conductor, AWG 4, 1.092 kg [install.ITEMS['bus_group'] HV bus]. At the full 79.2 A its
     AWG 4 gives 0.88% drop and a 15.7 K rise: it MEETS install's own rules at the up-rated
     current.
  THE ROW, one figure for `mass` and `mfg`: HARNESS_MASS_KG 2.091 kg is the loom as installed
     (sys's runs 0.999 = HARNESS_LOOM_KG, install's bus 1.092 = HARNESS_BUS_KG); + ops's
     umbilical 0.030 = HARNESS_COMPOSED_KG 2.121 kg. Nothing is to be subtracted.
  sleeving/lacing 12%, connectors 0.345 kg; centroid x 1.559 m (layer 1: 1.380 m)
  I^2R at the station load 5.19 W (not in the hotel: the rail figures are at the load)
  pd.MASS_ITEMS 'harness' 2.130 kg = pd.HARNESS_MASS_12S_SERVO 3.258 - R-SYS-16 saving 1.128
     (pass-1 aircraft); on the 6.67 m span and 2.76 m pod the composed row is 2.121 kg (-0.009
     kg) and the saving 1.150 kg (+0.022 kg) — `mass` composes it.
  the longest run is 'PDU -> rudder servo L 24 V (via boom)' at 4.44 m: the servo runs along the
     booms and out to 2.70 m of semi-span are where the copper went on the 8 V loom; at 24 V the
     same 150 W peak takes AWG 22 on a run that carries 0.68 W on average.

================================================================================================
2b. THE PACK AS A SYSTEM — BMS, cut-off, SOC, heater interface, field charging
================================================================================================
  12S18P, 115.2 Ah per group, 4,977 Wh nominal / 4,230 usable; cell current 1.62 A cruise, 4.40 A climb (rated 12 A)
  balancing: 1% group mismatch = 1.15 Ah; passive 0.15 A needs 7.7 h, active 1.5 A needs 0.77 h, against a 3.7 h charge -> ACTIVE BALANCING REQUIRED (R-SYS-3)
  cut-off at 3.0 V/cell under load, cruise, +25 C                       : IR drop  32.4 mV -> 1.1% of nominal stranded (54 Wh)
  cut-off at 3.0 V/cell under load, climb, +25 C                        : IR drop  88.0 mV -> 2.9% of nominal stranded (146 Wh)
  cut-off at 3.0 V/cell under load, cruise, +5 C floor (R x 2.5)        : IR drop  80.9 mV -> 2.7% of nominal stranded (134 Wh)
  cut-off at 3.0 V/cell under load, climb, +5 C floor                   : IR drop 220.0 mV -> 7.3% of nominal stranded (365 Wh)
  The cut-off is therefore a LOADED-voltage cut on the cruise current, not a rest-OCV cut; a BMS
     that cuts on loaded voltage during a climb at the cold floor would strand 7.3% — the cut
     shall be taken on IR-compensated voltage (R-SYS-4).

  SOC estimation over a 2.21 h sortie of 86.0 Ah:
    coulomb counting: 0.5% gain + 30 mA offset -> 0.43% of capacity (21 Wh)
    voltage lookup:   80 mV hysteresis on 30 mV/% at the knee -> 2.7% (133 Wh); on 10 mV/% mid-band -> 8%
    the reserve is 372 Wh (10%); the coulomb-count error consumes 6% of it, a knee-voltage cross-check 36%
  RISK: every SOC figure above assumes a Si-anode OCV curve stated here as slopes and a
     hysteresis; the curve is unpublished for the cell class (R-PD-CELL). The estimator is a
     coulomb counter re-zeroed at full charge with a knee-voltage backstop; a mid-band voltage
     estimate is worth 8% and is not used. R-SYS-5 measures the curve.

  heater film interface: two layers, 316 x 184 x 153 mm block; `env` sizes the energy: 5.7 W on station at the cold corner [env.P_PACK_FILM_STATION_W];
    the film is switched from the raw bus at 0.13 A steady; the BMS owns the +5 C charge inhibit and the -40 C discharge inhibit on the cell sensors

  field charger 1.5 kW: 29.8 A (charger-limited; cell allows 58 A), 3.67 h to full, 4.67 kWh AC, 2.57 L petrol at 0.55 L/kWh
  bigger charger 3.0 kW: 57.6 A (cell C-rate-limited; cell allows 58 A), 1.90 h to full, 4.67 kWh AC, 2.57 L petrol at 0.55 L/kWh
  sortie 2.45 h gate to gate; one aircraft on one 1.5 kW charger cycles at least 3 packs (sys's
     floor). The field kit carries 6 [ops.N_PACKS] = 92 kg and 25.4 kWh of packs: `ops` owns the
     count (A-33); its rotation and availability add +3 to the floor.
  4.23 kWh usable is a lot of energy for a field: the generator runs 3.1 h per sortie at 1.5 kW,
     and below +5 C the pack must be brought up on its own film before the charger is allowed to
     start (R-SYS-6: charge inhibit below +5 C cell temperature).

================================================================================================
3a. STARLINK FROM 3,200 m AGL — the encyclopedia's 0.9 dB, re-derived
================================================================================================
  shell 550 km, min elevation 25 deg, uplink 14.25 GHz; aircraft at 3,700 m vs a ground terminal at 500 m
  climate                      el  slant km  dFSPL   dGas rain gnd rain air  dRain TOTAL dB
  Nordic (P.837 zone E)        25      1117  0.045  0.183     4.35     0.00   4.35     4.58
  Nordic (P.837 zone E)        45       744  0.049  0.109     2.86     0.00   2.86     3.02
  Nordic (P.837 zone E)        90       546  0.051  0.077     2.21     0.00   2.21     2.34
  Sahel (P.837 zone N)         25      1117  0.045  0.183    25.54    11.32  14.23    14.46
  Sahel (P.837 zone N)         45       744  0.049  0.109    21.27     7.73  13.54    13.69
  Sahel (P.837 zone N)         90       546  0.051  0.077    22.90     6.24  16.65    16.78
  Free-space and gaseous gains are 0.23 dB at 25 deg — the altitude buys almost nothing in clear
     air. The link is 'nearly free' at altitude for one reason: at 3,700 m the aircraft is ABOVE
     the 2.9 km Nordic rain height, so the 4.4 dB of 0.01%-rain fade a ground terminal sees at
     25 deg does not exist for it; in the Sahel it is still inside the 4.9 km rain column and
     keeps 11.3 of 25.5 dB. The encyclopedia's 0.9 dB matches neither corner as a fade figure;
     it is of the order of the clear-air gain at zenith plus a fraction of a dB of cloud, and
     should be read as 'clear air, zenith', not as a rain margin.

  field of view: array half-cone 50 deg (ASSUMED) -> clear sky needed above 40 deg elevation; wing crest aft at 1.5 deg, wing tip at 2.0 deg -> CLEAR in level flight
  bank: a 25 deg satellite on the high-wing side leaves the cone above 15 deg of bank; the 20 deg orbit (ASSUMED) raises the usable minimum elevation to 60 deg on that side
        orbit radius at 20.0 m/s: 113 m at 20 deg, 153 m at the 15 deg cone limit -> R-SYS-7 (`ops`/`isr`)
  Doppler: aircraft 953 Hz at 20.0 m/s vs the satellite's own 360 kHz at 7.58 km/s (0.26%) — trivial, the modem tracks the satellite
  uplink: MWIR 3 + EO 8 + metadata 0.2 = 11.2 Mbit/s against 12 Mbit/s sustained (ASSUMED) -> margin +7%; R-SYS-8 measures it at 25 deg with the fairing on

================================================================================================
3b. C2 / TELEMETRY VIA THE MAST GIMBALS — Friis at a stated band, and EMCON
================================================================================================
  915 MHz, 1 W (30 dBm) into a 2 dBi mast; GCS 12 dBi on a 10 m mast; cables 1 dB each; NF 5 dB, 115.2 kbit/s in 200 kHz, SNR 12 dB -> sensitivity -104.0 dBm
  radio horizon from 3,200 m AGL to a 10 m mast: 246 km (4/3 Earth); to a 300 m AGL relay client: 305 km
    at the GCS horizon                       FSPL  139.5 dB  rx   -97.5 dBm  margin   +6.5 dB below the 10 dB fade rule
    at 100 km                                FSPL  131.7 dB  rx   -89.7 dBm  margin  +14.3 dB MET
    at 50 km                                 FSPL  125.7 dB  rx   -83.7 dBm  margin  +20.3 dB MET
    relay-down at 100 km (dipole to dipole)  FSPL  131.7 dB  rx   -99.7 dBm  margin   +4.3 dB below the 10 dB fade rule
  C2 range at 10 dB fade margin: 164 km (power-limited); relay-down 52 km (power-limited)

  EMCON buffer-and-burst: 2 kbit/s of telemetry, buffered T_s then burst at R_b
     T_s s  R_b kbit/s  burst s  emit duty  radio W  range km
        60         115     1.04      1.71%     3.06       164
        60        1000     0.12      0.20%     3.01        56
        60        4000     0.03      0.05%     3.00        28
       300         115     5.21      1.71%     3.06       164
       300        1000     0.60      0.20%     3.01        56
       300        4000     0.15      0.05%     3.00        28
       900         115    15.62      1.71%     3.06       164
       900        1000     1.80      0.20%     3.01        56
       900        4000     0.45      0.05%     3.00        28
  Emission time falls from 1.7% to 0.05% of the sortie between the first and last rows; the
     energy cost is +0.06 W of mean radio draw — nothing. What a wide burst costs is
     SENSITIVITY: at 4 Mbit/s the same 1 W reaches 28 km at the fade rule, not 164. The EMCON
     trade is range for silence, not energy for silence.

================================================================================================
4. AEROSERVOELASTIC — the roll loop against the first structural modes
================================================================================================
  roll inertia I_xx 57.40 kg m^2 [dyn.I_XX]; the sum over pd.MASS_ITEMS here gives 57.80 (wing + mast pods 51.22) -> 1.01x
  Clp -0.682 (sd), q 169.9 Pa at 20.05 m/s -> L_p -571.8 N m s/rad; tau_R 0.102 s [dyn.ROLL_TAU] (placeholder 0.101 s), break 9.8 rad/s
  aileron: Cl_da 0.2688/rad -> 1355.5 N m/rad, steady roll rate 136 deg/s per rad
  STRUCTURAL MODES (v1 cross-audit A-34):
    wing first bending 6.96 Hz [flutter.NOTCH_WING_HZ]; v1's Rayleigh placeholder on sd's spar: cantilever 5.58, antisymmetric 16.53 Hz (0.42x)
    boom with the tail on it 5.39 Hz [flutter.F_TAIL_HEAVE], tail roll 6.64 Hz; sd's bare tube 22.04 Hz (0.24x)
  binding mode 5.39 Hz (loaded boom); servo 6 Hz, delay 17.5 ms, structural zeta 0.02, modal gain 0.15 (ASSUMED)
  crossover CEILING f_struct/5: 6.8 rad/s (1.08 Hz) on these modes vs 20.8 rad/s on v1's placeholders (3.1x too permissive)
  crossover wanted (>= 2 x roll break) 19.6 rad/s = 3.12 Hz; allowed (<= f1/5) 6.8 rad/s = 1.08 Hz -> CONFLICT: the roll mode is faster than the structure allows
  case                              wc rad/s       K  PM deg   GM dB  |L| at f1 dB  rule
  roll rule, no notch                   19.6   0.972    68.6   -13.0          14.4  FAILED
  roll rule, notch at f1                19.6   1.025    52.7    11.2          -8.2  MET
  structural rule, no notch              6.8   0.513   127.2    -7.4           8.8  FAILED
  structural rule, notch at f1           6.8   0.515   122.4    17.2         -14.2  MET
  v1's rule (SUPERSEDED as a ceiling, A-49): with the wing mode FIXED at 6.96 Hz the largest
     crossover meeting 45 deg / 6 dB / -8 dB with the notch is 19.6 rad/s (3.12 Hz) =
     WC_NOMINAL_MODE_RAD_S, reported only.
  THE BAND-CONSISTENT CROSSOVER (A-49, fcs's construction on this one-mode loop): |L| <= -8 dB
     over 0.7-1.4 f with the mode at both edges and the centre of the band, one 20 dB notch at
     6.96 Hz of searched width, <= 20 deg of notch phase at crossover:
  band                                         Hz notch zp   K_max  |L1| dB  wc rad/s notch deg
  flutter's (skin + 2 x 10% GVT)      5.72-8.20        1.0   0.270      3.4      none         -
  flutter's (skin + 2 x 10% GVT)      5.72-8.20        1.5   0.358      0.9      none         -
  flutter's (skin + 2 x 10% GVT)      5.72-8.20        2.0   0.420     -0.5      none         -
  post-GVT (+/-10% measured)          6.26-7.66        1.0   0.445     -1.0      2.98      -7.0
  post-GVT (+/-10% measured)          6.26-7.66        1.5   0.529     -2.5      5.81     -19.8
  post-GVT (+/-10% measured)          6.26-7.66        2.0   0.572     -3.1      6.12     -26.5
  on flutter's band 5.72-8.20 Hz NO notch width leaves the roll-rate loop a crossover; on the
     post-GVT band 6.26-7.66 Hz it is 5.81 rad/s. WC_MAX_OK = 5.81 rad/s [post-GVT band (R-FCS-2
     gate)], 0.59 x the roll break: the loop is a rate DAMPER below the roll mode, not a shaper
     of it; with the f_struct/5 rule the design crossover is 5.81 rad/s -> the roll-control rule
     is NOT met.
  THE ROLL LAW IS fcs's (fcs.W_TARGET['p'], on its full plants, every condition and the fit
     schedule); this figure is sys's cross-check of it, not a published ceiling. The law rests
     on the GVT: R-FCS-2 / R-SD-GVT-1 must land the wing mode inside the post-GVT band before
     first flight — a GATE, not a test to schedule later. The 5.39 Hz loaded-boom mode is not in
     this loop model; the f_struct rule carries it.
  On a 6.67 m span at 3.43 kg/m^2 the wing mode is 6.96 Hz and the loaded boom 5.39 Hz: the
     structure, not the servo, sets the roll loop. The structural rule allows 6.8 rad/s against
     the 19.6 rad/s the roll-control rule wants -> the loop CANNOT shape the roll mode inside
     the structural rule; the roll mode is left to its own damping (tau_R 0.102 s) and the loop
     closes on attitude below the ceiling. The notch is centred on a GVT-measured frequency
     (R-SD-GVT-1) and R-SYS-9 states the margins it must show.

================================================================================================
5a. FUNCTIONAL HAZARD ASSESSMENT — top level, stated rates against a stated objective
================================================================================================
  objectives (JARUS AMC RPAS.1309 issue 2, light class, ASSUMED): catastrophic 1e-06, hazardous 1e-05, major 1e-04 per FH; sortie 2.45 FH
  hazard                              rate /FH  class         mitigation                             cat /FH
  H1 loss of thrust                    5.5e-04  hazardous     glide + forced recovery                5.5e-06
  H2 loss of both links                4.9e-06  hazardous     autonomous return + recovery           4.9e-08
  H3 pack thermal runaway              1.2e-07  catastrophic  none in flight (barriers: R-SYS-10)    1.2e-07
  H4 gimbal failure                    5.0e-04  minor         mission abort                          0.0e+00
  H5 recovery failure                  4.1e-03  catastrophic  none (it IS the landing)               4.1e-03
  H6 loss of control (FC, servo)       1.1e-03  catastrophic  parachute if commanded                 1.1e-05
  SUM catastrophic                                                                                   4.1e-03  vs 1e-06 -> FAILED by 4104x
  with a drop-tested recovery at 1e-03/deployment: 4.3e-04 /FH -> STILL FAILED by 425x
  The recovery system is demanded on EVERY flight, so its per-deployment reliability divided by
     a 2.4 h sortie is the aircraft's catastrophic rate whatever else is done: 4.1e-03/FH now,
     4.1e-04 after qualification. Demonstrating 1e-02 at 90% confidence with no failures takes
     230 drops; 1e-03 takes 2302. A 1309-style 1e-06 is therefore not reachable by this
     architecture; the honest objective is a ground-risk one (SORA): a cleared recovery zone and
     an uninvolved-population exposure, which `ops` owns (R-SYS-11).
  loss of thrust: glide 47.7 km from 3,200 m AGL (pd), so a recovery point inside 48 km is reachable on 99% of thrust losses
  loss of both links: 1e-03 x 1e-03 x 2 x 2.4 h = 4.9e-06/FH; the contingency is autonomous and needs no link (R-SYS-12: lost-link logic tested in HIL)
  the pack: 4.98 kWh nominal stored, 20 MJ of heat in a full runaway at 4 kJ/Wh; 216 cells at 1e-11/cell-h x 100 (unqualified) x 0.5 propagation = 1.2e-07/FH — inside the objective on its own; R-SYS-10 is the cell-to-cell barrier and the vent
  ground impact: 18 kJ at V_D 24.1 m/s, 0.77 kJ under canopy at 5 m/s; the airframe is 61.6 kg

================================================================================================
5b. REQUIREMENTS-COMPLIANCE MATRIX — every R-PD-*, R-SD-* layers 1-2 print, plus R-SYS-*
================================================================================================
  layers 1-2 print 23 distinct IDs: R-PD-CELL, R-PD-CG, R-PD-FILLET, R-PD-GIMBAL-G, R-PD-MASS, R-PD-MAST, R-PD-MOTOR, R-PD-MWIR, R-PD-PACK-T, R-PD-PROP, R-PD-SL-T, R-PD-TURRET, R-PD-VC, R-SD-BOOM, R-SD-FLUT-1, R-SD-GIMBAL-LAND, R-SD-GVT-1, R-SD-NP, R-SD-PACK-1, R-SD-REC-MASS, R-SD-REEF, R-SD-SHOE-1, R-SD-XWIND
  id                owner           status           statement
  R-PD-MASS         mass            analysis-only    MTOW solved at 61.57 kg; layer-3 rows replace layer-1 estimates one by one (this file: harness
                                                    -0.01 kg)
  R-PD-VC           sd              complied         cruise derived 20.05 m/s TAS; V-n built on it
  R-PD-CELL         programme       open             Si-anode cell on the bench: capacity at 0.2 C from +25 to -40 C, OCV curve (R-SYS-5), cycle life
  R-PD-MOTOR        prop/install    open             a motor/prop pair giving 1.32x the U11's WOT shaft power at every density; the propulsion bus
                                                    carries 79 A of climb here
  R-PD-CG           pd/mass         analysis-only    wing root LE at 1.300 m solved for balance with the pack against the turret well; mass
                                                    re-composes it
  R-PD-PROP         prop            analysis-only    BEMT map replaces the two assumed efficiencies
  R-PD-PACK-T       env             analysis-only    heater film 5.7 W on station at the layer-1 cold corner (env.P_PACK_FILM_STATION_W); interface
                                                    in 2b
  R-PD-SL-T         env/sys         does not comply  terminal rated -30 C, cruise air -40 C at the cold corner; bare-fairing heater 16 W (R-SYS-1),
                                                    env's cold box
  R-PD-GIMBAL-G     isr/ops         open             gimbal shock rating quote-only against the rail g
  R-PD-FILLET       loft            open             filleted junction assumed in the polar
  R-PD-TURRET       isr             open             turret C_D build-up
  R-PD-MAST         sys/loft        analysis-only    mast pods are 2 x (7 W) electrically; the drag re-run with faired masts is loft's
  R-PD-MWIR         isr             open             MWIR GSD vs the ID role
  R-PD-VOL          loft            not raised       pack fits the pod in two layers at the frozen design
  R-SD-NP           dyn/isr         open             lattice downwash to band the neutral point
  R-SD-SHOE-1       install/lam     open             shoe-through-pack fatigue spectrum
  R-SD-PACK-1       install/lam     analysis-only    crash keel sized by install
  R-SD-BOOM         flutter         analysis-only    boom f1 22.0 Hz bare (sd), 5.39 Hz with the tail on it (flutter.F_TAIL_HEAVE); GVT measures it
  R-SD-FLUT-1       flutter         open             V_flutter >= 1.2 V_D = 28.9 m/s EAS
  R-SD-GVT-1        programme       open             four modes measured before flight; the notch in section 4 is centred on them
  R-SD-REEF         rec             analysis-only    full-open deployment below 1.1 V_S1; reefing
  R-SD-GIMBAL-LAND  isr/rec         open             turret retracts or is qualified to the landing g
  R-SD-XWIND        ops             does not comply  fins hold 3.5 m/s against 8 m/s
  R-SD-REC-MASS     rec/mass        analysis-only    recovery mass fixed point
  R-SD-TRIM         sd              not raised       trim within the elevator reserve at the frozen design
  R-SYS-1           env/sys         open             Starlink held >= -30 C at the cold corner: heater <= 16 W on a bare fairing, or env's box;
                                                    acceptance: -40 C chamber, 30 min at cruise
                                                    airflow, terminal online
  R-SYS-2           sys             analysis-only    servo supply rated for dyn's 150 W peak with 20% headroom: each local regulator 3.8 A at 8 V,
                                                    the 24 V converter 167 W of servo feed on
                                                    top of its own loads
  R-SYS-3           sys             open             active balancing >= 1.5 A: a 1% group mismatch balanced within one charge (3.7 h)
  R-SYS-4           sys             open             low-voltage cut on IR-compensated cell voltage at 3.0 V; stranded capacity <= 1% at the climb
                                                    current at +5 C
  R-SYS-5           programme       open             OCV-SOC curve and hysteresis of the baseline cell measured at +25, +5 and -20 C; SOC estimator
                                                    error <= 3% of nominal at recovery
  R-SYS-6           sys/ops         open             charge inhibit below +5 C cell temperature; field charger 1.5 kW, 3.7 h; 6 packs in the field
                                                    kit (ops.N_PACKS)
  R-SYS-7           ops/isr         open             station bank <= 15 deg (orbit radius >= 153 m) for an uninterrupted Starlink at 25 deg, or a
                                                    tilted/gimballed terminal mount
  R-SYS-8           sys             open             sustained uplink >= 11 Mbit/s measured airborne at 25 deg elevation with the fairing fitted
  R-SYS-9           fcs/flutter     open             roll loop: |L| <= -8 dB at every GVT-measured mode below 30 Hz, PM >= 45 deg, GM >= 6 dB;
                                                    crossover <= f_struct/5 (1.08 Hz on the 5.39
                                                    Hz loaded-boom mode, flutter.F_TAIL_HEAVE);
                                                    the roll law is fcs's: sys's band-consistent
                                                    cross-check admits 5.81 rad/s on the
                                                    post-GVT band (R-FCS-2 gate) — the GVT
                                                    (R-FCS-2 / R-SD-GVT-1) is a gate before
                                                    first flight
  R-SYS-10          install/sys     open             cell-to-cell propagation barrier: a single-cell runaway shall not propagate in a nail test; pack
                                                    vent sized for 216 x cell gas; rate <=
                                                    1e-06/FH
  R-SYS-11          ops             does not comply  catastrophic rate 4.1e-03/FH vs 1e-06 objective; a SORA ground-risk case with a cleared recovery
                                                    zone replaces the 1309 number
  R-SYS-12          fcs/ops         open             lost-link (both links) contingency: autonomous return to the recovery point and deploy,
                                                    demonstrated in HIL and one live flight
  R-SYS-13          rec/programme   open             recovery reliability demonstrated <= 1e-02/deployment: 230 failure-free drops at 90% confidence
  R-SYS-14          sys/mass        analysis-only    R-SYS-16 loom 0.999 kg by gauge (bus excluded) + install's bus + ops's umbilical = 2.121 kg
                                                    against layer 1's 2.130 kg row (-0.009 kg);
                                                    `mass` composes it
  R-SYS-16          sys/install     open             ADOPTED (layer 1, pass 2): servo power distributed at 24 V to a local 8 V regulator per servo:
                                                    loom 2.091 kg vs 3.241 kg centralised
                                                    (rejected), regulators 1.13 W on station;
                                                    open until accepted: regulator input >=
                                                    23.28 V and output 8 V +/-3% at the 150 W
                                                    all-servo peak on the built loom, no-load
                                                    loss <= 0.15 W each
  R-SYS-15          sys             open             C2 link: 10 dB fade margin at 164 km demonstrated on a ground-to-air range test at 915 MHz

  COUNT: 41 requirements — complied 1, analysis-only 11, open 24, does not comply 3, not raised 2
  of which layer 1: 14, layer 2: 11, this file: 16

================================================================================================
RE-BASELINE 2 CONVERGENCE — this file's owned numbers re-derived on the new aircraft
================================================================================================
  aircraft 61.57 kg, span 6.67 m, pod 2.76 m, 12S18P, requirement 1.5 h on station
  figure                                             sys  pd snapshot     delta    tol  verdict
  station hotel W (pd.HOTEL_W)                   132.207      132.210    -0.003     2%  CONVERGED
  R-SYS-16 harness row kg (pd.HARNESS_MASS)        2.121        2.130    -0.009     5%  CONVERGED
  8 V loom row kg (HARNESS_MASS_12S_SERVO)         3.271        3.258    +0.013     5%  CONVERGED
  saving kg (HARNESS_R_SYS_16_SAVING)              1.150        1.128    +0.022     5%  CONVERGED
  the harness rows compare like with like: pd's row is the composed loom (sys's runs, install's
     bus 1.092 kg [install.ITEMS['bus_group'] HV bus], ops's umbilical); pd's hotel snapshot
     predates R-SYS-16, whose regulators add 1.13 W on station (+1.16 W at the pack against the
     8 V rail); the rejected loom's station hotel is 131.04 W.
  on-station hours at the build-up: 1.602 h vs 1.602 h at pd.HOTEL_W (+0.000 h)
  what moved the hotel from v1's build-up (which pd now carries):
    servos: dyn's station mean vs v1's placeholder (8 V rail)        -4.66 W
    servos: R-SYS-16 regulators (+ idle) vs v1's 8 V rail            +1.16 W
    pitot: env's icing figure vs v1's class figure, at the ISA duty   +0.54 W
    Starlink: own 48 V converter vs v1's 24 V rail                   -0.34 W
    residual (every other change)                                    +3.28 W
  A-40 closed: pd carries the 60 g converter; its 1.58 W loss is in the build-up. A-23 closed:
     the pitot budget is env's 14.00 W [env.P_PITOT_ICING_W]. A-35 closed: servo power, I_xx and
     tau_R are imported [dyn.ACTUATION_P_AVG_W, dyn.I_XX, dyn.ROLL_TAU]. A-34 closed: the loop
     is shaped on 6.96 / 5.39 Hz [flutter.NOTCH_WING_HZ, flutter.F_TAIL_HEAVE], ceiling 6.8
     rad/s. A-33 deferred: 6 packs [ops.N_PACKS].

================================================================================================
UPSTREAM FINDING
================================================================================================
  1. fischer26e_pd.py, HOTEL_ITEMS: 'flight controller...' at 5 W folds the pitot heater into an
     idle figure; at the cold corner the heater alone is 14.0 W [env.P_PITOT_ICING_W] and the
     station load is 143.6 W before the Starlink question. Layer 1's cold-day endurance (1.71 h)
     is optimistic by 0.02 h on the pitot and duty cycles alone, by 0.04 h with env's pack film,
     and by 0.06 h if the terminal is heated on a bare fairing rather than boxed (env owns the
     full corner, heaters included).

  selfcheck: 170 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * Component draws: Starlink 25/30/40 W, Jetson modes + 2.5 W carrier, FC 2.5 / GNSS 0.8 / air
    data 0.4 W, servos +14 W active over idle, mast pods 5 + 2 W, relay 2 W RF, dome 10 W RF, PA
    eta 0.30, C2 3 W rx + 1 W RF, cryocooler 35 W hot, gimbal 30 W slewing, BMS 1.5 W, ESC logic
    1 W; fallbacks used only when a sibling is absent: pitot 12 W, servos 0.35 W each + 6 W, 20
    W each peak
      manufacturer figures where named; class figures otherwise. Servo mean/idle/peak are dyn's,
      the pitot env's.
  * DC/DC rail efficiencies 0.95 (Starlink 48 V buck-boost) / 0.94 / 0.92 / 0.90, servo
    regulators as below; phases 8 min cool-down, 60 s launch, 5 min post-landing; pitot duty
    0.25 at ISA; pre-launch on internal power
      the phase construction; each duty is a decision written as one.
  * Harness: J 10 A/mm^2 bundled, 3% / 1% drop rules, insulation x1.30, sleeving 12%, 6 g shells
    + 0.5 g pins, RG-316 20 g/m, routing x1.10 + 0.15 m loops, PDU on the avionics tray, pitot
    at 0.02 m, GNSS at 0.42 m, propulsion cable to AWG 4; R-SYS-16 (adopted): 24 V to a 12 g
    local regulator per servo at eta 0.90 and 0.15 W idle; the raw-bus option's 60 V part 15 g /
    eta 0.88 / 0.25 W idle; the rejected central 8 V buck eta 0.93
      loom rules and two stations layer 1 does not draw; `loft` draws them.
  * Pack system: 0.15 A passive / 1.5 A active balancers, 1% grading, 30 / 10 mV per % SOC
    slopes, 80 mV hysteresis, R x2.5 at +5 C, 0.5% / 30 mA shunt, eta 0.985 / 0.92, 1.5 and 3 kW
    chargers, 0.5 C charge, 10% CV tail, 0.55 L/kWh genset, 20 min turnaround, +5 C charge floor
      a Si-anode OCV curve is unpublished (R-PD-CELL, R-SYS-5); the rest are class figures and
      choices.
  * Starlink: 550 km shell, 25 deg minimum, 12 / 14.25 GHz, P.676 zenith 0.04 + 0.10 dB with 6 /
    2 km scale heights, P.838 k 0.02386 / alpha 1.1825, R_0.01 22 / 95 mm/h, rain heights 2.9 /
    4.9 km, 50 deg scan half-cone, 12 Mbit/s sustained uplink, 3 + 8 + 0.2 Mbit/s of streams, 20
    deg orbit bank
      public constellation figures and ITU-R tabulated values; the scan cone and the sustained
      uplink are unverified.
  * C2: 915 MHz, 1 W, 2 / 12 dBi, 1 dB cables, NF 5 dB, 115.2 kbit/s in 200 kHz at 12 dB SNR, 10
    dB fade margin, 10 m GCS mast, 300 m AGL relay client, 2 kbit/s telemetry
      a stated radio; the allocation and the GCS are `ops`'.
  * ASE: servo 6 Hz / 0.7, 17.5 ms delay, structural zeta 0.02, modal gain 0.15, notch 0.02 /
    0.30, crossover <= f_struct/5 and >= 2x the roll break, MIL-F-9490D margins; band-consistent
    crossover (A-49): 20 dB notch, zeta_p 1.0/1.5/2.0, 20 deg notch-phase budget, 0.7-1.4 f
    window, mode at band edges and centre (fcs's choices)
      `dyn` gives tau_R and I_xx, `flutter` the wing and loaded-boom modes (imported); the loop
      is a rate loop with the wing mode and one notch — the boom mode enters through the
      f_struct rule only.
  * Convergence tolerances: hotel 2% of pd.HOTEL_W, harness row 5% of pd's composed snapshot
      the bands inside which a re-derived figure is called converged with layer 1's snapshot; a
      decision.
  * FHA: JARUS light-class objectives, component rates 1e-4..1e-3/FH, cell 1.1e-11/cell-h x100
    unqualified x0.5 propagation, parachute 1e-2 -> 1e-3 per deployment, autonomy 1e-2, 4 kJ/Wh
    runaway heat
      class figures; no fleet history exists for any of them.

```
