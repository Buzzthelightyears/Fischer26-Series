<a id="fischer26e-ops"></a>
<!-- page: /chapters/fischer26e-ground-operations.html | slug: fischer26e-ground-operations -->

```yaml
id: "F.E-OPS"
title: Fischer 26E — Ground Operations
cluster: FISCHER26
source: /chapters/fischer26e-ground-operations.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-REC", "F.E-SYS"]
related: ["F.M-SD", "F.1", "F.9"]
influences: ["F.E-MASS", "F.E-ISR", "F.E-ENV", "F.E-LAM"]
status: reference
trl: 2
```

## Fischer 26E — Ground Operations

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-ground-operations.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-OPS

*Summary:* The pneumatic rail catapult (stroke, bore, tackle, reservoir, carriage, the g on the cooled gimbal), whether the family's 26-M rail can launch the 26E, the launch envelope (crosswind rule, hold-down, hot-and-high), the recovery field and its wind limit, the sortie timeline and the charging, fleet, generator and fuel for 24 h overwatch, the transit radius against station time, and the ground-crew hazards (pack thermal runaway, propeller, pyrotechnics, pressure vessels). Computed by `fischer26e_ops.py`; this page is generated from it. Uses `fischer26e_rec.py` and `fischer26e_sys.py` when they import (rec (layer 3); sys (layer 3)).

> **KEY TAKEAWAY:** On the re-baselined 65.08 kg aircraft this file re-derives the launcher and lands on layer 1's snapshot: a **3.00 m stroke on a 4.65 m rail** (= pd.CAT_STROKE), 200 mm bore through a 4:1 tackle from a 212 L reservoir. At the hot-and-high corner (1,500 m, ISA+35) it needs 7.18 bar(g) of the 10 bar rating, puts **5.89 g peak** on the gimbal against 6.0 g, and releases at a 0.107 climb gradient against the 0.08 gate — A-26 **closed** on this aircraft. The build page's 2.5 m rail cannot do it (6.46 g mean). **The 26-M's 6 m rail cannot launch the 26E**, with 0.90× its energy and a gentler 4.12 g, given an adapter cradle (R-OPS-2). The rail is trained into wind because the fins hold only 3.5 m/s (R-OPS-3), and binds on the gimbal's g at density altitude **2,884 m**. Recovery: **V10 ≤ 5.0 m/s into a ≥ 360 m square**, and a 100 m football-pitch-class field does not hold a 290 m deployment at any wind. This file now owns `env`'s icing rule: **no flight in visible moisture at +0 to -20 °C** (R-OPS-16), a band the 3,700 m station sits in from ISA-11 to ISA+9. Holding one aircraft on station for 24 h on 1.5 h sorties takes **4 aircraft, 7 packs, 3 chargers, 95 kWh and 52 L of fuel a day** (18.0 sorties) — 4 more packs than `sys` counts — clear-air figures.

### 1. The catapult

Layer 1's rule releases at 1.2 V_s at the field's altitude and temperature (`pd.launch_case(m, h=, dT=)`): 15.38 m/s and 7,695 J at sea level, 17.56 m/s and 10,029 J at the corner (density altitude 2,675 m). The rail is designed at the corner. The model integrates Newton along the rail with the reservoir expanding isentropically into the swept volume, a 4:1 tackle (η 0.904), cylinder seals (η 0.92), valve pressure loss (η 0.90), rail friction, the 10° rise, zero-lift drag and the motor's run-up thrust; a 9.76 kg carriage (15% MTOW, ASSUMED) is stopped by a 15 g buffer. The bore is the smallest ISO 15552 size whose force at the design pressure (80% of 10 bar) delivers the exit speed; the reservoir holds the gauge-pressure droop to 85%.

| stroke m | bore mm | reservoir L | p0 bar(g) | mean g | peak g | t s | rail m | sections | verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2.00 | 250 | 221.2 | 6.87 | 8.03 | 8.73 | 0.22 | 3.65 | 2 | **g fails**, folds |
| 2.50 | 250 | 276.5 | 5.52 | 6.46 | 7.04 | 0.28 | 4.15 | 2 | **g fails**, folds |
| 3.00 (**adopted**) | 200 | 212.3 | 7.18 | 5.41 | 5.89 | 0.33 | 4.65 | 2 | g OK, folds |
| 3.50 | 200 | 247.7 | 6.17 | 4.66 | 5.08 | 0.39 | 5.15 | 2 | g OK, folds |
| 4.00 | 200 | 283.1 | 5.42 | 4.10 | 4.48 | 0.44 | 5.65 | 2 | g OK, folds |
| 4.50 | 160 | 203.8 | 7.51 | 3.67 | 3.99 | 0.50 | 6.15 | 2 | g OK, folds |
| 5.00 | 160 | 226.5 | 6.78 | 3.32 | 3.61 | 0.55 | 6.65 | 3 | g OK, **does not fit** |
| 5.50 | 160 | 249.1 | 6.18 | 3.03 | 3.31 | 0.61 | 7.15 | 3 | g OK, **does not fit** |
| 6.00 | 160 | 271.8 | 5.68 | 2.79 | 3.05 | 0.66 | 7.65 | 3 | g OK, **does not fit** |

At the corner the gas does 15,572 J of work; × the chain η 0.748 = 11,652 J at the carriage, plus 401 J from the motor, equals aircraft KE 10,029 + carriage KE 1,504 (into the buffer) + rise 382 + friction 108 + drag 29 J — the balance `selfcheck()` asserts. The stroke uses 12% of the 130.3 kJ the charged reservoir holds.

**The family launcher.** The 26-M's rail (6 m, 10.5 kJ, cited) has a usable stroke of 4.35 m with this file's carriage and buffer; at the corner the carriage must deliver 11,705 J, so it launches the 26E with 0.90× energy margin (up to 16.61 m/s, density altitude 1,581 m) at 4.12 g peak. It folds into 2 sections of 3.2 m. It lacks only a cradle for the 26E's shoe.

### 2. The launch envelope

Layer 2's rudder-limited crosswind is V tan β_max: 3.48 m/s at 1.2 V_S1, 3.98 m/s at the corner's exit speed; on a gust factor of 1.5 the mean crosswind limit is 2.32 m/s. The rail therefore trains into wind within a heading tolerance, never with a tailwind component, and the charge takes credit for only 50% of the headwind (the aircraft may leave in a lull):

| mean wind m/s | heading tolerance ° | rail-speed credit m/s | charge at 500 m, bar(g) |
|---:|---:|---:|---:|
| 2 | 90.0 | 0.00 | 5.81 |
| 4 | 35.5 | 1.63 | 4.70 |
| 6 | 22.8 | 2.77 | 4.00 |
| 8 | 16.9 | 3.83 | 3.40 |
| 10 | 13.4 | 4.86 | 2.86 |

A gust from ahead lifts the aircraft off the carriage above 8.5 m/s mean wind; at the 10 m/s launch ceiling the shoe latch holds 246 N (369 N ultimate — inside layer 2's 479 N side/vertical case).

| gate | field m (ISA) | DA m (ISA) | field m (ISA+35) | DA m (ISA+35) |
|---|---:|---:|---:|---:|
| launch climb gradient 0.08 (pd.launch_case) | 6,238 | 6,238 | 5,040 | 6,208 |
| gimbal 6.0 g on the adopted 3.00 m rail | 2,884 | 2,884 | 1,697 | 2,872 |
| 10 bar(g) cylinder rating, adopted rail | 5,855 | 5,855 | 4,681 | 5,849 |
| energy of the 6 m family rail | 1,581 | 1,581 | 403 | 1,581 |

The launch climb gate fails at density altitude 6,238 m on a standard day and 6,208 m on an ISA+35 day — `pd.launch_case` now takes the field's (h, dT) and its viscosity (A-27 closed); it is far from binding. The adopted rail binds on the gimbal's g, and on an ISA+35 day it launches from fields up to 1,697 m (R-OPS-5).

### 2b. Weather operating limit — icing (R-OPS-16, from `env` R-ENV-7)

`env` finds that the aircraft cannot carry wing ice protection; the cross-audit (A-24) found no operating rule carrying its R-ENV-7. This file owns it (band source: imported from env). Where the band sits relative to the sortie from the 500 m field:

| day | field °C | station °C | band, m MSL | climb inside it, m | station |
|---|---:|---:|---|---:|---|
| ISA-31 | -19.2 | -40.0 | 0–623 | 123 | clear |
| ISA-20 | -8.2 | -29.1 | 0–2,308 | 1,808 | clear |
| ISA-10 | 1.8 | -19.1 | 769–3,846 | 2,931 | **in the band** |
| ISA+0 | 11.8 | -9.1 | 2,308–5,385 | 1,392 | **in the band** |
| ISA+15 | 26.8 | 5.9 | 4,615–7,692 | 0 | clear |
| ISA+35 | 46.8 | 25.9 | 7,692–10,769 | 0 | clear |

No launch when visible moisture is forecast in the band anywhere between the field and station; on station, cloud in the band is left at once, with `fcs` holding 1.3 × the iced stall speed. `env` puts the station time in icing cloud at 1.03 h against the 1.5 h requirement, so the requirement holds in clear air only. The 1.5 h requirement and the fleet count below are clear-air figures.

### 3. Recovery field operations

The aircraft glides down from station in 30.8 min and deploys level at V_C at 290 m AGL (rec (layer 3)); 61 s under a 64.4 m² canopy. An emergency deployment at station altitude takes 10.4 min and drifts kilometres. The touchdown dispersion sums navigation (3 m), the wind-estimate error (1.0 m/s × t), a gust random walk (I 0.15, T_L 5 s), canopy glide and the line-stretch distance; the field holds the 95 % circle (2.448 σ), the canopy, 3 s of drag and 10 m clearance:

| V10 m/s | drift m | σ m | R95 m | field side m |
|---:|---:|---:|---:|---:|
| 0 | 0 | 63.5 | 155 | 340 |
| 2 | 170 | 63.9 | 157 | 343 |
| 4 | 340 | 65.2 | 160 | 351 |
| 6 | 510 | 67.3 | 165 | 362 |
| 8 | 680 | 70.0 | 171 | 377 |
| 10 | 850 | 73.5 | 180 | 395 |

Wind limit by field size — 100 m: none; 150 m: none; 200 m: none; 250 m: none; 300 m: none. The stated 300 m field does not hold the recovery at any wind (a calm day needs 340 m), so the field is specified at **360 m**, where `rec`'s bag-first touchdown rule (5.0 m/s) binds: **V10 ≤ 5.0 m/s** (R-OPS-6). The airbag holds recovery fields up to 2,429 m on an ISA+35 day (rec R-REC-11). Below rec's 417 m AGL upset floor — 3.6 min of every sortie — a departure is not recoverable by parachute (R-OPS-8). On the ground the canopy drags the 65.1 kg aircraft above 13.0 m/s (9.5 if fully re-inflated); one crew member holds it to 12.9 m/s. The touchdown release is flight-critical all the same (R-OPS-7).

### 4. The sortie and the day

| phase | min | power |
|---|---:|---|
| pre-flight: pack in, rail loaded, checks | 15.0 | ground |
| cryocooler cool-down on the umbilical | 8.0 | ground |
| launch: run-up, rail, first turn | 1.0 | pack |
| climb to station | 30.2 | pack |
| ON STATION | 90.0 | pack |
| glide-down to the deployment height | 30.8 | pack |
| under canopy | 1.0 | pack |
| retrieval: safe cutters, collapse, drive back | 20.0 | - |
| post-landing: download, safe, power down | 5.0 | pack |
| turnaround: pack swap, recovery module swap, inspection | 20.0 | - |

Aircraft cycle 3.68 h. The pack gives 4,143 Wh per sortie; the 1.5 kW charger returns it in 3.60 h (charger-limited; 1.80 h on 3.0 kW), and the pack cycle is 7.45 h. For 24 h overwatch with a 10 min handover a launch goes every 1.33 h (18.00 sorties/day): **4 aircraft** at 75% availability (2.76 committed), **7 packs** at 90% (5.59 committed), **3 chargers**, 15 crew, 108 pyrotechnic cutters a day. The cryocooler cool-down runs on a ground umbilical (R-OPS-9).

| ground load per day | kWh |
|---|---:|
| pack charging (AC) | 82.30 |
| cryocooler cool-down + pre-flight avionics on the umbilical | 1.77 |
| rail compressor | 0.91 |
| ground control station, 24 h | 9.60 |
| **total** | **94.58** |

At 0.55 L/kWh that is **52.0 L/day** (2.6 jerrycans); the 7.05 kW peak needs a 10.0 kVA set.

**Transit.** Best-range speed at 3,700 m is 21.50 m/s TAS. Station hours left after an out-and-back at that speed (head wind out, tail wind back):

| radius km | W 0 m/s | W 5 m/s | W 10 m/s |
|---:|---:|---:|---:|
| 0 | 1.59 | 1.59 | 1.59 |
| 20 | 1.05 | 1.01 | 0.89 |
| 40 | 0.50 | 0.43 | 0.19 |
| 60 | -0.05 | -0.15 | -0.51 |
| 80 | -0.60 | -0.73 | -1.21 |
| 100 | -1.15 | -1.31 | -1.91 |

The 1.5 h requirement survives a 3.4 km radius in calm air; the climb and glide-down add 33.5 and 37.3 km for free.

### 5. Ground-crew hazards

* **Pack thermal runaway.** 5.53 kWh nominal = 19,907 kJ electrical; a full-pack runaway at 4.0 kJ/Wh releases 22,118 kJ, 74 kW mean over 300 s. Radiant distances (point source, χ 0.30): 0.38 m to 12.5 kW/m², 0.61 m to 4.7, 1.05 m to 1.6. NFPA 855 caps a group at 50 kWh = 9 packs, 0.914 m apart; storage at 30% SOC; quarantine ring 5.0 m for 60 min. One pack's vent gas (2.30 m³) is 11.8× the LFL in a sealed 3 m³ load box: packs ride ventilated (R-OPS-11).
* **Propeller at the run-up.** 32 in at 3800 rpm, tip 162 m/s; a released blade carries 135 J and travels 15 m with drag. Keep-out ±15° of the disc plane; the panel 5 m abeam stands ≥ 1.34 m forward of the disc (R-OPS-12).
* **Pyrotechnics.** 6 reefing cutters per recovery, 756 stocked for 7 days; unfired cutters are live and counted before any reefing line is touched (R-OPS-13).
* **Pressure vessels.** The rail reservoir is 2,123 bar·L at PS, Brode energy 531 kJ: a CE-marked 2014/29/EU receiver with a relief valve (R-OPS-14). The cryocooler's 20 cm³ of helium at 30 bar is 0.60 bar·L and 90 J — a depot item, not a field hazard (R-OPS-15).

### 6. What it changes in the aircraft

Layer 2 sized the catapult shoe on pd's sea-level mean rail g (4.02 g on the 3.00 m stroke, 5,636 N ultimate); the adopted rail's corner peak 5.89 g gives **5,635 N** (-0%). Mass: the `catapult shoe` row (0.25 kg) stands; the `harness` row already carries the 0.03 kg ground-power umbilical connector (+0.00 kg from this file).

### 7. RE-BASELINE 2 convergence

| quantity | ops | layer-1 snapshot | delta | verdict | basis |
|---|---:|---:|---:|---|---|
| catapult stroke | 3.0000 | 3.0000 | +0.0000 | converged | pd.CAT_STROKE; this file picks on a 0.25 m step |
| mean rail g at the corner (along the rail) | 5.2380 | 5.2380 | +0.0000 | converged | pd.launch_case(h, dT)['a_g'] on CAT_STROKE |
| launch climb gradient at the corner | 0.1070 | 0.1070 | +0.0000 | converged | pd.launch_case(h, dT)['grad'] (A-27) |

A-26 closed at the corner; A-28 closed for the rail (5.24 g mean on pd's stroke), while the shoe's corner peak (5,635 N ultimate) remains a finding for `sd`/`lam`; A-27 closed upstream; A-24 owned here (R-OPS-16); A-33: 7 packs, owned here.

### 8. Requirements

| id | closes / answers | requirement and acceptance |
|---|---|---|
| **R-OPS-1** | R-PD-GIMBAL-G | the cooled-MWIR turret (and its mount) qualified to 5.89 g x 1.5 = 8.83 g along x for 332 ms, half-sine or worse; on the family rail 4.12 g suffices. Acceptance: shock table, boresight shift and dewar vacuum unchanged. |
| **R-OPS-2** | reuse | an adapter cradle carries the 26E's catapult shoe on the 26-M's 6 m rail; proof-loaded to 1.5 x 4.12 g x 65.1 kg = 3.94 kN; ten live launches with accelerometer record <= 4.5 g peak. |
| **R-OPS-3** | R-SD-XWIND | the rail base trains through 360 deg; launch only with the rail within the heading tolerance of the mean wind (13 deg at 10 m/s) and no tailwind component; the 8 m/s requirement is met by the rail, not the fins (3.5 m/s). |
| **R-OPS-4** | sd joint 4b | the shoe latch holds 246 N uplift limit (369 N ult) and releases at end of stroke only; launch mean-wind ceiling 10 m/s. |
| **R-OPS-5** | R-PROP-7 (limit) | launch envelope on the adopted 3.00 m rail: density altitude <= 2,884 m (gimbal g binds; field <= 1,697 m at ISA+35); on the family rail <= 1,581 m. The launch climb gate is not binding below 6,238 m DA. |
| **R-OPS-6** | R-REC-8 (field) | recovery only with V10 <= 5.0 m/s into a field of >= 360 m square (95 % touchdown circle 162 m from a 290 m deployment); demonstrated: 20 recoveries, all inside the circle. |
| **R-OPS-7** | rec RELEASE row | the touchdown canopy release fires within 3 s of contact on every landing; ground-drag threshold 13.0 m/s. Procedure: approach from upwind, collapse by a skirt line. |
| **R-OPS-8** | R-SYS-11 | an emergency deployment at station altitude drifts up to 5.8 km at V10 5 m/s: the SORA ground-risk buffer is drawn from that drift, per flight, on the forecast; below rec's 417 m AGL upset floor (3.6 min per sortie) the launch and recovery areas carry the unrecovered-impact risk. |
| **R-OPS-9** | env/sys | a ground-power umbilical carries the 8 min cryocooler cool-down (31 Wh) and pre-flight; with a blower on the umbilical cart for the +50 C cool-down (closes env's R-ENV-3 hand-off); the 0.03 kg connector is in layer 1's harness row (+0.00 kg). |
| **R-OPS-10** | use case A | 24 h overwatch needs 4 aircraft, 7 packs, 3 x 1.5 kW chargers, a 10.0 kVA generator, 52 L of fuel and 15 crew per day; replaces sys's R-SYS-6 pack count. |
| **R-OPS-11** | R-SYS-10 (ground) | packs stored in groups of <= 9, 0.9 m apart, at 30% SOC; carried in a ventilated box (a sealed 3 m^3 box reaches 12x LFL on one pack); quarantine ring 5 m, 60 min. |
| **R-OPS-12** | prop | run-up keep-out 15 m within +/-15 deg of the disc; panel 5 m abeam and >= 1.3 m forward of the disc; motor armed only from the panel. |
| **R-OPS-13** | rec cutters | cutter accounting after every recovery; 756 cutters stocked as UN 1.4S-class articles; no reefing line cut by hand. |
| **R-OPS-14** | rail | the 212 L reservoir is a CE-marked 2014/29/EU receiver (2,123 bar L), relief valve at 10 bar, proof 1.5 PS; drained to 0 bar before work on the carriage. |
| **R-OPS-15** | isr | the cryocooler (0.60 bar L) is a depot item: never opened or recharged in the field. |
| **R-OPS-16** | R-ENV-7 (A-24) | no launch when visible moisture is forecast at +0 to -20 C anywhere between the field and station (the 3,700 m station is in that band from ISA-11 to ISA+9); an inadvertent entry leaves cloud within 15 min with `fcs` holding 1.3 Vs_iced; the 1.5 h requirement and R-OPS-10 are clear-air figures. Acceptance: the launch checklist carries the forecast freezing level and cloud tops. |

### Calculator listing

```
========================================================================================
FISCHER 26E — GROUND OPERATIONS (ops): catapult, launch, recovery, the day, hazards
========================================================================================
  MTOW 65.08 kg (pd); recovery data: rec (layer 3); charging / hotel data: sys (layer 3)

========================================================================================
0. SUMMARY — what ground operations close, and what they find
========================================================================================
  catapult: 3.00 m stroke / 4.65 m rail, 200 mm bore, 4:1 tackle, 212 L reservoir at 7.18 bar(g)
      for the corner;
    gimbal sees 5.89 g peak at the corner, 4.79 g at the design field (R-PD-GIMBAL-G ->
        R-OPS-1). The 26-M's 6 m rail does it at 4.12 g with 0.90x energy margin.
  launch envelope: rail trained into wind (fins hold 3.5 m/s); adopted rail to DA 2,884 m,
      family rail to DA 1,581 m; climb gate fails only at DA 6,238 m.
  recovery: V10 <= 5.0 m/s into >= 360 m square; canopy drags the aircraft above 13.0 m/s;
      emergency drift from station up to 5.8 km.
  24 h overwatch: 4 aircraft, 7 packs, 3 chargers, 95 kWh and 52 L fuel/day, 10.0 kVA set;
      out-and-back 3.4 km keeps 1.5 h on station.
  weather: no flight in visible moisture at +0 to -20 C (R-OPS-16, env R-ENV-7); the station is
      in that band from ISA-11 to ISA+9.
  re-baseline 2: every owned figure converged on the layer-1 snapshot; A-26 closed at 65.08 kg.
  hazards: 22.1 MJ in a pack runaway, storage groups of 9 at 0.9 m; prop keep-out 15 m in-plane;
      reservoir 531 kJ Brode.

========================================================================================
1. THE PNEUMATIC CATAPULT — stroke, bore, reservoir, carriage, g on the gimbal
========================================================================================
  layer 1's launch rule: release at 1.2 Vs (pd.launch_case at the field's h and dT)
  field                                 rho    DA m     Vs  V_exit    KE J   grad
  sea level, ISA                      1.225       0  12.81   15.38    7695  0.109
  500 m design field, ISA             1.167     500  13.13   15.75    8075  0.109
  1,500 m, ISA+35 (THE CORNER)        0.940    2675  14.63   17.56   10029  0.107
  the build page sized its 2.5 m LE rail on 3,227 J at 15 m/s; at the frozen 65.08 kg the
      sea-level launch is 7,695 J (2.38x) and the corner 10,029 J (3.11x)
  on the build page's 2.5 m rail the corner needs 6.46 g mean even with an ideal constant force
      -> ABOVE the 6.0 g allowable (R-PD-GIMBAL-G)

  LAUNCHER MODEL: carriage 9.76 kg (15% MTOW, ASSUMED) on a rail at 10 deg, mu 0.05; 4:1 rope
      tackle (eta 0.904 = 0.975^4); ISO 15552 cylinder (seal eta 0.92); poppet valve (pressure
      eta 0.90); reservoir sized so the gauge pressure droops to 85% at end of stroke
      (isentropic, gamma 1.4), dead volume 10% of swept; the motor at its continuous rating on
      the rail (layer 1's thrust law); zero-lift drag charged. Reservoir-to-carriage chain eta
      0.748; design pressure <= 80% x the 10 bar(g) ISO 15552 rating at the corner.

  STROKE vs g at the corner (17.56 m/s, zero wind), vehicle load length 3.2 m, rail folds into
      <= 2 sections
   stroke m bore mm V_res L p0 bar mean g peak g   t s rail m sect  verdict
       2.00     250   221.2   6.87   8.03   8.73  0.22   3.65    2  g FAILS, folds
       2.50     250   276.5   5.52   6.46   7.04  0.28   4.15    2  g FAILS, folds
       3.00     200   212.3   7.18   5.41   5.89  0.33   4.65    2  g OK, folds
       3.50     200   247.7   6.17   4.66   5.08  0.39   5.15    2  g OK, folds
       4.00     200   283.1   5.42   4.10   4.48  0.44   5.65    2  g OK, folds
       4.50     160   203.8   7.51   3.67   3.99  0.50   6.15    2  g OK, folds
       5.00     160   226.5   6.78   3.32   3.61  0.55   6.65    3  g OK, does NOT fit
       5.50     160   249.1   6.18   3.03   3.31  0.61   7.15    3  g OK, does NOT fit
       6.00     160   271.8   5.68   2.79   3.05  0.66   7.65    3  g OK, does NOT fit

  ADOPTED: stroke 3.00 m, rail 4.65 m (2 sections of <= 3.2 m), bore 200 mm (required 188.9),
      cylinder stroke 750 mm, reservoir 212.3 L, carriage buffer 1048 mm at 15 g
  field            p0 bar(g)   V m/s    t s  mean g  peak g  end bar(g)
  sea level ISA         5.55   15.38   0.38    4.19    4.58        4.66
  500 m ISA             5.81   15.75   0.37    4.39    4.79        4.89
  the corner            7.18   17.56   0.33    5.41    5.89        6.09
  ENERGY at the corner: gas work 15,572 J x chain eta 0.748 = 11,652 J at the carriage, + motor
      401 J = aircraft KE 10,029 + carriage KE 1,504 (into the buffer) + rise 382 + rail
      friction 108 + drag 29 J. The reservoir holds 130.3 kJ isentropic at the corner charge
      (192.2 kJ at 10 bar); the stroke uses 12% of it.
  R-PD-GIMBAL-G is now a number, not a rail length: the gimbal sees 5.89 g peak at the corner
      and 4.79 g at the design field; the turret's shock rating shall be >= 5.89 g x 1.5 = 8.83
      g along x for 332 ms (R-OPS-1)

========================================================================================
1b. THE FAMILY LAUNCHER — can the 26-M's rail launch the 26E?
========================================================================================
  26-M rail: 6.0 m, 10.5 kJ (CITED). Usable stroke with this file's carriage (0.60 m) and buffer
      (1.05 m): 4.35 m
  at the corner (17.56 m/s): n_x mean 3.78 / peak 4.12 g (vs 5.89 g on this file's 3.00 m
      stroke)
  work the carriage must deliver: 11,705 J (aircraft KE 10,029 + carriage 1,504 + rise +
      friction + drag - motor 582)
    read as carriage work: 10,500 / 11,705 = 0.90x -> IT CANNOT; it runs out at 16.61 m/s =
        density altitude 1,581 m
    read as launched KE: up to 17.96 m/s for 65.08 kg -> IT CAN (1.05x the corner KE)
  transport: 6.0 m folds into 2 x 3.2 m sections -> fits the stated vehicle
  VERDICT: the 26-M's rail CANNOT launch the 26E on energy, at 4.12 g instead of 5.89 g — the
      gentler launch for the cooled gimbal. What it does not have is a cradle for the 26E's
      catapult shoe (layer 1 row 'catapult shoe', layer 2 joint 4b); an adapter cradle is
      R-OPS-2. This file's 3.00 m stroke / 4.65 m rail is the minimum-length alternative, the
      one to build only if the family rail is not in theatre. Both are in the launch-limit table
      below.

========================================================================================
1c. THE LAUNCH ENVELOPE — crosswind, rail heading, hold-down, hot-and-high
========================================================================================
  CROSSWIND. Layer 2's fins hold 3.48 m/s at 1.2 V_S1 = 15.38 m/s (sd.crosswind_limit;
      requirement 8 m/s -> R-SD-XWIND FAILED upstream). The limit is V tan(beta_max), so at the
      corner's 17.56 m/s exit it is 3.98 m/s. On a GUST crosswind (x1.5 of the mean, ESDU band)
      the MEAN crosswind limit is 2.32 m/s. The 8 m/s requirement is therefore met the only way
      a 3.5 m/s aircraft can meet it: the rail is TRAINED INTO WIND (a turntable rail base,
      R-OPS-3), inside the heading tolerance below, never with a tailwind component.
   mean wind m/s  heading tol deg  gust xwind at tol  rail-speed credit  p0 at 500 m  peak g
             2.0             90.0               3.00               0.00      5.81 bar    4.79
             4.0             35.5               3.48               1.63      4.70 bar    3.91
             6.0             22.8               3.48               2.77      4.00 bar    3.34
             8.0             16.9               3.48               3.83      3.40 bar    2.86
            10.0             13.4               3.48               4.86      2.86 bar    2.43
            12.0             11.2               3.48               5.89      2.38 bar    2.04
    (credit = 50% of the headwind component: the charge is set for a lull, not the mean)
  HOLD-DOWN. A gust from ahead lifts the aircraft off the carriage at CLmax above 8.5 m/s mean
      wind; at the 10 m/s launch ceiling the shoe latch holds 246 N of uplift (0.39 W) and
      releases only at end of stroke (R-OPS-4).

  HOT-AND-HIGH on the ADOPTED rail (p0 needed, peak g; layer 1's climb gradient at release)
   field  DA ISA+0 p0 bar     g  grad DA ISA+15 p0 bar     g  grad DA ISA+35 p0 bar     g  grad
       0        0    5.55  4.58 0.109      525    5.83  4.81 0.108     1178    6.21  5.11 0.108
     500      500    5.81  4.79 0.109     1025    6.11  5.03 0.108     1677    6.51  5.35 0.108
    1000     1000    6.09  5.02 0.108     1525    6.41  5.27 0.108     2176    6.83  5.61 0.107
    1500     1500    6.39  5.26 0.108     2025    6.73  5.53 0.108     2675    7.18  5.89 0.107
    2000     2000    6.71  5.51 0.108     2525    7.06  5.80 0.107     3174G   7.54  6.18 0.107
    2500     2500    7.04  5.78 0.108     3024G   7.43  6.09 0.107     3673G   7.93  6.49 0.106
    3000     3000G   7.40  6.07 0.107     3524G   7.81  6.39 0.107     4172G   8.35  6.83 0.106
    flag after the DA: P over the cylinder's pressure rating, G over the gimbal's g, C under the
        climb gate

  WHERE EACH GATE FAILS                           standard day                  ISA+35 day
                                         field m        DA m       field m        DA m
  climb gradient 0.08 (pd.launch_case)       6,238       6,238         5,040       6,208
  gimbal 6.0 g on the 3.00 m rail          2,884       2,884         1,697       2,872
  10 bar(g) on the 3.00 m rail             5,855       5,855         4,681       5,849
  energy of the 6 m family rail            1,581       1,581           403       1,581
  The launch climb gate fails at density altitude 6,238 m on a standard day and 6,208 m on an
      ISA+35 day (field 6,238 m vs 5,040 m): -30 m apart — pd.launch_case now takes (h, dT) and
      the hot day's viscosity (A-27 closed); the gap is small because viscosity enters only
      through Re. The adopted rail binds first on the gimbal's g, at DA 2,884 m, +209 m from the
      corner's DA 2,675 m the rail was sized on. On an ISA+35 day it launches from fields up to
      1,697 m (R-OPS-5).
  (this file's own drag with the field's viscosity gives a corner gradient of 0.10695 vs pd's
      0.10695: the same — U-1 is closed upstream)

========================================================================================
1d. WEATHER OPERATING LIMIT — icing in visible moisture (env R-ENV-7, owned here as R-OPS-16)
========================================================================================
  band: visible moisture at +0 to -20 C (imported from env). env finds the aircraft cannot carry
      wing ice protection; ops therefore owns the rule and `fcs` the iced speed floor (A-24).
        day  field C  station C band from m      band to m  climb in band m  station
     ISA-31    -19.2      -40.0           0            623              123  clear of it
     ISA-20     -8.2      -29.1           0          2,308            1,808  clear of it
     ISA-10      1.8      -19.1         769          3,846            2,931  IN THE BAND
      ISA+0     11.8       -9.1       2,308          5,385            1,392  IN THE BAND
     ISA+15     26.8        5.9       4,615          7,692                0  clear of it
     ISA+35     46.8       25.9       7,692         10,769                0  clear of it
  the 3,700 m station sits in the band on days from ISA-11 to ISA+9 (4,700 m mountain station:
      ISA-4 to ISA+16); the climb from the 500 m field crosses it on 4 of the 6 days tabled.
  env: in icing cloud the station time is 1.03 h against the 1.5 h requirement -> the
      requirement is NOT met in cloud: it holds in clear air only
  env: an inadvertent entry reaches the full ice penalty in 15.4 min; the iced speed floor is
      22.8 m/s TAS (1.3 Vs_iced)
  R-OPS-16: no launch when visible moisture is forecast at +0 to -20 C anywhere between the
      field and station; on station, leave cloud in that band within 15 min; the 1.5 h
      requirement and the 24 h fleet below are CLEAR-AIR figures.

========================================================================================
2. RECOVERY FIELD OPERATIONS — descent, drift, field, wind limit, canopy on the ground
========================================================================================
  source: rec (layer 3). Suspended 65.11 kg under S_o 64.37 m^2 (D_o 9.05 m); the nominal
      recovery glides down from 3,200 m AGL in 30.8 min (layer 1's E_desc / hotel) and deploys
      level at V_C at 290 m AGL: 61 s under canopy.
  An emergency deployment at station altitude takes 10.4 min under canopy (this file's
      canopy-only integration 10.36 min: +0.1%, the airframe's own drag in rec's sink).
   V10 m/s  station drift km    with 15 m/s aloft km
       0.0              0.00                    3.07
       3.0              3.50                    5.34
       5.0              5.83                    6.85
       8.0              9.32                    9.12
  An emergency deployment at altitude lands kilometres downwind: a hazard-area problem
      (R-OPS-8), not a field problem.

  TOUCHDOWN DISPERSION of the nominal recovery. Per-axis sigma terms: nav 3 m; wind-estimate 1.0
      m/s x t; gusts sqrt(2 (I V10)^2 T_L t) with I 0.15, T_L 5 s; glide 0.3 m/s x t;
      line-stretch 20% of 25.5 m. 95 % radius = 2.448 sigma (circular normal). Field side = 2
      (R95 + D_o/2 + 10 m) + 3 s of ground drag.
   V10 m/s    t s  drift m  sigma m   R95 m  drag m  field m    touchdown v, h m/s
       0.0   60.6        0     63.5   155.5     0.0      340          4.75,  0.0
       2.0   60.6      170     63.9   156.5     1.2      343          4.75,  0.4
       4.0   60.6      340     65.2   159.6     2.4      351          4.75,  0.8
       6.0   60.6      510     67.3   164.6     3.6      362          4.75,  1.2
       8.0   60.6      680     70.0   171.4     4.8      377          4.75,  1.6
      10.0   60.6      850     73.5   179.8     6.0      395          4.75,  2.0
  wind limit by field size: 100 m none;  150 m none;  200 m none;  250 m none;  300 m none
  A 100 m (football-pitch-class) field does not hold a 290 m deployment at any wind: the
      wind-estimate term (1.0 m/s x 61 s) dominates, and the lever is a lower deployment, not a
      calmer day.
  The stated 300 x 300 m field does NOT hold the recovery at any wind: a calm day needs 340 m.
      rec's bag-first landing rule (touchdown horizontal <= sink) limits the wind to 5.0 m/s,
      where the field needed is 356 m. ADOPTED: a 360 m square recovery field; BINDING RECOVERY
      WIND LIMIT in it: V10 <= 5.0 m/s (rec's landing rule binds; R-OPS-6).
  Recovery field elevation (rec R-REC-11, the airbag's envelope): <= 3,486 m on a standard day,
      <= 2,429 m at ISA+35 -> the whole field envelope (1,500 m) is inside it.
  Upset floor (rec H_MIN_UPSET, A-30): 417 m AGL. Every sortie spends 3.6 min below it
      (climb-out 2.3 min at layer 1's 3 m/s target, glide-down 1.3 min at 1.6 m/s (the polar
      glide near the ground) to the 290 m deployment), where a departure is not recoverable by
      parachute: the launch and recovery areas are ground-risk areas for an unrecovered impact,
      not only for a canopy landing (R-OPS-8).

  THE CANOPY ON THE GROUND. 64.4 m^2 lying on its side re-inflates as a sail (C_D 0.40 on S_o,
      ASSUMED; 0.75 flying). The aircraft slides on grass at mu 0.40: 255 N, so the canopy drags
      it above V10 = 13.0 m/s (9.5 if fully re-inflated). One crew member (250 N) holds it to
      12.9 m/s, two to 18.2 m/s — both above the 5.0 m/s landing limit.
  -> not dragged inside the landing limit, but the touchdown canopy release (rec's RELEASE row)
      stays a flight-critical item, and the crew approach from upwind and collapse the canopy by
      a skirt line, never by the riser (R-OPS-7).

========================================================================================
3. THE SORTIE AND THE DAY — timeline, charging, fleet for 24 h overwatch, energy and fuel
========================================================================================
  source for hotel / charger / genset figures: sys (layer 3)
  phase                                                         min  cum h  holds         power
  pre-flight: pack in, rail loaded, checks                     15.0   0.25  aircraft+pack ground
  cryocooler cool-down on the umbilical                         8.0   0.38  aircraft+pack ground
  launch: run-up, rail, first turn                              1.0   0.40  aircraft+pack pack
  climb to station                                             30.2   0.90  aircraft+pack pack
  ON STATION                                                   90.0   2.40  aircraft+pack pack
  glide-down to the deployment height                          30.8   2.92  aircraft+pack pack
  under canopy                                                  1.0   2.93  aircraft+pack pack
  retrieval: safe cutters, collapse, drive back                20.0   3.27  aircraft+pack -
  post-landing: download, safe, power down                      5.0   3.35  aircraft+pack pack
  turnaround: pack swap, recovery module swap, inspection      20.0   3.68  aircraft      -
  aircraft cycle (launch-ready to launch-ready) 3.68 h; the canopy repack (45 min) runs off the
      critical path on a spare module
  the cool-down (8 min at 235 W = 31 Wh) runs on a GROUND umbilical: on the pack it is 10.3 min
      of station (R-OPS-9)

  PACK: 4,143 Wh drawn per sortie (layer 1's 1.5 h mission, sys's station hotel 183.5 W vs layer
      1's 183.5 W), 557 Wh left of 4,700 usable
    field charger   1.5 kW: 29.8 A (charger-limited) -> 3.60 h, 4.57 kWh AC at eta 0.92 x 0.985
    bigger charger  3.0 kW: 59.5 A (charger-limited) -> 1.80 h, 4.57 kWh AC at eta 0.92 x 0.985
    charge window: cells >= +5 C (R-SYS-6); the pack rests 20 min and is handled 10 min -> pack
        cycle 7.45 h

  24 h OVERWATCH (use case A): one aircraft on station at all times, relief on station 10 min
      before handover
    launch every 1.33 h -> 18.00 sorties/day
    aircraft: 3.68 h cycle / 1.33 h = 2.76 committed; at 75% availability -> FLEET 4 aircraft
        (6.51 sorties/aircraft/day max)
    packs: 7.45 h cycle / 1.33 h = 5.59 committed; at 90% -> 7 PACKS (3.22 sorties/pack/day)
    chargers: 18.00 x 3.60 h = 64.8 charger-h/day at 90% duty -> 3 x 1.5 kW
    crew: 5 per shift x 3 shifts = 15; consumables: 18.0 canopy repacks and 108 pyrotechnic
        cutters per day

  RAIL AIR: 437 L free air per launch at 5.81 bar(g) + 2 bar return -> 2.2 min at 200 L/min, 50
      Wh; first fill 7.5 min
  GROUND ENERGY PER DAY (AC at the generator)
    pack charging (AC)                                             82.30 kWh
    cryocooler cool-down + pre-flight avionics on the umbilical     1.77 kWh
    rail compressor                                                 0.91 kWh
    ground control station, 24 h                                    9.60 kWh
    TOTAL                                                          94.58 kWh
  generator: 0.55 L/kWh -> 52.0 L petrol/day = 2.6 jerrycans; peak ground load 7.05 kW -> a 10.0
      kVA set at <= 80%
  sys's own count: 3 packs on a 2.75 h sortie and a 4.08 h full-pack charge, one aircraft, no
      availability, no
    retrieval or handover: this file's 7 packs replace it (UPSTREAM FINDING U-3)

========================================================================================
3b. TRANSIT — how far out and back, and what station time is left
========================================================================================
  energy for transit + station: 4,700/(1+0.10) - climb 1998 - descent 94 = 2,181 Wh; station at
      1368 W
  best-range speed at 3,700 m: 21.50 m/s TAS at 1454 W (67.6 J/m) vs best-endurance 20.05 m/s at
      1368 W (68.2 J/m)
   radius km  station h, W 0 m/s  station h, W 5 m/s station h, W 10 m/s  at V_endur, calm
           0                1.59                1.59                1.59              1.59
          10                1.32                1.30                1.24              1.32
          20                1.05                1.01                0.89              1.04
          30                0.77                0.72                0.54              0.76
          40                0.50                0.43                0.19              0.49
          60               -0.05               -0.15               -0.51             -0.07
          80               -0.60               -0.73               -1.21             -0.62
         100               -1.15               -1.31               -1.91             -1.18
  radius that keeps the 1.5 h requirement on station: 3.4 km — the 0.09 h layer 1 holds above it
      (1.59 h at zero radius) is all the transit there is; out-and-back limit: 58.0 km
    in a 10 m/s wind: 1.5 h -> 2.7 km;  0.8 h -> 24.1 km;  0.0 h -> 45.5 km
  free distance: the climb covers 33.5 km outbound and the glide-down 37.3 km inbound, add to
      every radius above
  C2 line of sight (sys): 164 km vs the farthest out-and-back point 92 km -> inside it: Starlink
      is the backhaul, not the only link

========================================================================================
4. GROUND-CREW HAZARDS — pack thermal runaway, propeller, pyrotechnics, pressure vessels
========================================================================================
  4a PACK THERMAL RUNAWAY (12S20P, 240 cells, 5.53 kWh nominal)
    electrical energy 19,907 kJ; heat of a full-pack runaway at 4.0 kJ/Wh (sys): 22,118 kJ
        (1.11x the electrical: the electrolyte burns)
    one cell: 92 kJ. Over 300 s of propagation the pack releases 74 kW mean; radiated at chi
        0.30 (point source):
       12.5 kW/m^2 (piloted ignition, adjacent packs / stores) at  0.38 m
        4.7 kW/m^2 (personnel, emergency action)          at  0.61 m
        1.6 kW/m^2 (personnel, continuous)                at  1.05 m
    NFPA 855: <= 50 kWh per group = 9 packs, groups 0.914 m apart; the radiant criterion is
        smaller ->
    STORAGE RULE: groups of <= 9 packs, 0.9 m apart, on non-combustible ground, at 30% SOC (1.66
        kWh electrical per pack) (R-OPS-11)
    vent gas: 1.5 L/Ah -> 9.6 L per cell, 2.30 m^3 per pack; one cell stays below 25% LFL (6.5%)
        in 0.59 m^3,
      a full pack in a 3.0 m^3 load box is 11.8x the LFL: packs ride in a vented, open-topped or
          ventilated box, never a sealed one
    a pack from any landing above the airbag's design g, any BMS fault or any visible swelling
        goes to the quarantine ring (5.0 m: the larger of the 1.0 m radiant figure and a 5 m
        jet/ejecta floor) for 60 min
    handling: 17.13 kg is inside the 25 kg close-to-body reference and 1.7x the 10 kg
        arm's-length figure: two handles, a two-person lift into the bay

  4b PROPELLER AT THE RAIL RUN-UP (pusher, 32 in, 3800 rpm full static power)
    tip speed 162 m/s; a released blade (64 g, CG at 40% R) leaves at 65 m/s with 135 J
    ballistic range with drag (C_D 1.2, 163 cm^2 tumbling): 15 m at 22 deg (vacuum bound 427 m)
    KEEP-OUT during run-up: nobody inside 15 m within +/-15 deg of the disc plane; the launch
        panel 5 m abeam the rail stands
    >= 1.34 m FORWARD of the disc (outside the sector), never aft of the wing trailing edge; the
        motor is armed only from the panel (R-OPS-12)

  4c PYROTECHNICS AND SPRINGS: 6 reefing-line cutters per recovery (rec), 108 per day, 756 held
      for 7 days
    a canopy whose stage record shows a disreef that did not happen carries LIVE cutters: the
        crew counts fired cutters against the record
    before touching a reefing line, and never cuts one by hand (R-OPS-13). Pilot-chute spring:
        9.4 J stored; the hatch is pinned on the ground.

  4d PRESSURE VESSELS
    rail reservoir: 212.3 L at PS 10 bar -> PS.V 2,123 bar L (above the 50 bar L line of
        2014/29/EU, inside its scope)
      Brode energy at PS 531 kJ = 127 g TNT; at the corner charge 381 kJ. A CE-marked receiver,
          relief valve at PS, hose-whip restraints,
      drained and vented to 0 bar before any work on the carriage or tackle (R-OPS-14)
    cryocooler: 20 cm^3 of helium at 30 bar(g) (ASSUMED class) -> PS.V 0.60 bar L, 1.2% of the
        PED art. 4(3) line;
      Brode energy 90 J. Not a field hazard; a field-serviceable item it is NOT: never opened,
          never recharged outside the depot (R-OPS-15)

========================================================================================
5. WHAT OPERATIONS CHANGE IN THE AIRCRAFT — loads on the shoe, the mass rows
========================================================================================
  catapult shoe, forward: layer 2 sizes joint 4b on the corner PEAK (5.89 g at pd.MTOW): 5,636 N
      ult;
    this file's rail at the corner peaks at 5.89 g: 5,635 N ult (-0.0%) — covered (A-28 closed)
  catapult shoe, uplift: the latch's 246 N limit = 369 N ult vs layer 2's 479 N side/vertical
      case -> INSIDE it, no change
  mass: `catapult shoe` 0.25 kg stands (the latch and cradle are carriage-side);
        `harness` 2.103 kg already carries the 0.030 kg ground-power umbilical connector
            (R-OPS-9; pd.HARNESS_MASS's cited 'ops 0.030' (no exported symbol): 0.030 kg) ->
            this file's delta on the row +0.000 kg

========================================================================================
RE-BASELINE 2 CONVERGENCE — this file's numbers vs the snapshot layer 1 now carries
========================================================================================
  tolerance: 2% of the snapshot, or half the stroke step for the stroke (decisions)
  quantity                                           ops  snapshot     delta  verdict
  catapult stroke                                  3.000     3.000    +0.000  CONVERGED
      [m; pd.CAT_STROKE; this file picks on a 0.25 m step]
  mean rail g at the corner (along the rail)      5.2380    5.2380   +0.0000  CONVERGED
      [g; pd.launch_case(h, dT)['a_g'] on CAT_STROKE]
  launch climb gradient at the corner             0.1070    0.1070   +0.0000  CONVERGED
      [-; pd.launch_case(h, dT)['grad'] (A-27)]
  A-26 at the corner on the 65.08 kg aircraft (1,500 m, ISA+35): charge 7.18 bar(g) vs 10 rating
      (OK; design line 8 OK), peak 5.89 g vs 6.0 (OK), release gradient 0.107 vs 0.08 (OK) ->
      CLOSED: the 3.00 m stroke / 4.65 m rail holds
  A-28: pd.launch_case at the corner now gives 5.24 g mean on CAT_STROKE 3.00 m vs 6.0 g ->
      CLOSED for the rail; the shoe finding (corner PEAK, not sea-level mean) stands for sd/lam
      (U-2).
  not owned here, used here: the station hotel 183.5 W (sys (layer 3)) vs pd.HOTEL_W 183.5 W
      (-0.0 W, inside 2%: sys's finding against layer 1, carried into the sortie energy); the
      umbilical 0.030 kg is in pd's harness row (pd.HARNESS_MASS's cited 'ops 0.030' (no
      exported symbol)).
  A-27: CLOSED — pd.launch_case takes (h, dT); A-24: owned here as R-OPS-16 (band imported from
      env).
  A-33: packs for 24 h — ops 7 (fleet rotation, 90% availability) vs sys 3; ops owns the number.
  VERDICT: every owned figure is inside tolerance of the snapshot

========================================================================================
6. REQUIREMENTS ISSUED BY THIS FILE (R-OPS-n) — each with its acceptance number
========================================================================================
  R-OPS-1  [R-PD-GIMBAL-G]
            the cooled-MWIR turret (and its mount) qualified to 5.89 g x 1.5 =
            8.83 g along x for 332 ms, half-sine or worse; on the family rail 4.12
            g suffices. Acceptance: shock table, boresight shift and dewar vacuum
            unchanged.
  R-OPS-2  [reuse]
            an adapter cradle carries the 26E's catapult shoe on the 26-M's 6 m
            rail; proof-loaded to 1.5 x 4.12 g x 65.1 kg = 3.94 kN; ten live
            launches with accelerometer record <= 4.5 g peak.
  R-OPS-3  [R-SD-XWIND]
            the rail base trains through 360 deg; launch only with the rail within
            the heading tolerance of the mean wind (13 deg at 10 m/s) and no
            tailwind component; the 8 m/s requirement is met by the rail, not the
            fins (3.5 m/s).
  R-OPS-4  [sd joint 4b]
            the shoe latch holds 246 N uplift limit (369 N ult) and releases at
            end of stroke only; launch mean-wind ceiling 10 m/s.
  R-OPS-5  [R-PROP-7 (limit)]
            launch envelope on the adopted 3.00 m rail: density altitude <= 2,884
            m (gimbal g binds; field <= 1,697 m at ISA+35); on the family rail <=
            1,581 m. The launch climb gate is not binding below 6,238 m DA.
  R-OPS-6  [R-REC-8 (field)]
            recovery only with V10 <= 5.0 m/s into a field of >= 360 m square (95
            % touchdown circle 162 m from a 290 m deployment); demonstrated: 20
            recoveries, all inside the circle.
  R-OPS-7  [rec RELEASE row]
            the touchdown canopy release fires within 3 s of contact on every
            landing; ground-drag threshold 13.0 m/s. Procedure: approach from
            upwind, collapse by a skirt line.
  R-OPS-8  [R-SYS-11]
            an emergency deployment at station altitude drifts up to 5.8 km at V10
            5 m/s: the SORA ground-risk buffer is drawn from that drift, per
            flight, on the forecast; below rec's 417 m AGL upset floor (3.6 min
            per sortie) the launch and recovery areas carry the unrecovered-impact
            risk.
  R-OPS-9  [env/sys]
            a ground-power umbilical carries the 8 min cryocooler cool-down (31
            Wh) and pre-flight; with a blower on the umbilical cart for the +50 C
            cool-down (closes env's R-ENV-3 hand-off); the 0.03 kg connector is in
            layer 1's harness row (+0.00 kg).
  R-OPS-10 [use case A]
            24 h overwatch needs 4 aircraft, 7 packs, 3 x 1.5 kW chargers, a 10.0
            kVA generator, 52 L of fuel and 15 crew per day; replaces sys's
            R-SYS-6 pack count.
  R-OPS-11 [R-SYS-10 (ground)]
            packs stored in groups of <= 9, 0.9 m apart, at 30% SOC; carried in a
            ventilated box (a sealed 3 m^3 box reaches 12x LFL on one pack);
            quarantine ring 5 m, 60 min.
  R-OPS-12 [prop]
            run-up keep-out 15 m within +/-15 deg of the disc; panel 5 m abeam and
            >= 1.3 m forward of the disc; motor armed only from the panel.
  R-OPS-13 [rec cutters]
            cutter accounting after every recovery; 756 cutters stocked as UN
            1.4S-class articles; no reefing line cut by hand.
  R-OPS-14 [rail]
            the 212 L reservoir is a CE-marked 2014/29/EU receiver (2,123 bar L),
            relief valve at 10 bar, proof 1.5 PS; drained to 0 bar before work on
            the carriage.
  R-OPS-15 [isr]
            the cryocooler (0.60 bar L) is a depot item: never opened or recharged
            in the field.
  R-OPS-16 [R-ENV-7 (A-24)]
            no launch when visible moisture is forecast at +0 to -20 C anywhere
            between the field and station (the 3,700 m station is in that band
            from ISA-11 to ISA+9); an inadvertent entry leaves cloud within 15 min
            with `fcs` holding 1.3 Vs_iced; the 1.5 h requirement and R-OPS-10 are
            clear-air figures. Acceptance: the launch checklist carries the
            forecast freezing level and cloud tops.

========================================================================================
7. UPSTREAM FINDINGS (the upstream files are not edited; the corrected numbers are here)
========================================================================================
  U-1 CLOSED upstream: pd.launch_case(m, h=, dT=) now evaluates the release drag on the field's
      own viscosity (A-27); this file's rebuild gives the same corner gradient, 0.10695.
  U-2 (rail) CLOSED upstream: the build page's 2.5 m rail needs 6.46 g mean at the corner, over
      CAT_G_MAX 6.0; pd.launch_case now launches on CAT_STROKE 3.00 m, which is this file's
      re-derived stroke on this aircraft (RE-BASELINE 2 CONVERGENCE).
  U-2 (shoe) fischer26e_sd.py joint 4b sizes the catapult shoe on pd.launch_case()['a_g'], the
      SEA-LEVEL MEAN 4.02 g on the 3.00 m stroke; the design value is the corner PEAK 5.89 g
      (5,635 N ult, -0%; A-28). `lam`/`sd` re-check the shoe bolts and keel bearing on it.
  U-3 fischer26e_sys.py, PACKS_FOR_CONTINUOUS = 3: one aircraft, a 2.75 h sortie with no
      retrieval, handover,
      rest or availability, and a full-pack charge. With them the count is 7 packs (5.59
          committed / 90%), on 4 aircraft.
      sys also runs the cool-down on the pack (31 Wh); this file moves it to the umbilical
          (R-OPS-9).
  U-4 fischer26e_sd.py, V_XWIND_LAUNCH = 8 m/s is written as an AIRCRAFT requirement the fins
      cannot meet (3.48 m/s);
      it is an OPERATING requirement, met by training the rail (R-OPS-3). The aircraft's own
          number stands.
  U-5 the brief quotes 1.47 x 3,227 J = 4,744 J for layer 1's launch energy; pd.launch_case()
      gives 7,695 J at sea level
      (2.38x) at the frozen 65.08 kg. This file uses pd's number.

  selfcheck: 64 assertions passed.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * carriage 15 % MTOW, 0.60 m long; rail mu 0.05; rail elevation 10 deg; buffer 15 g
      launcher class figures; the carriage mass sets 13 % of the rail's work (its KE goes into
          the buffer).
  * 4:1 tackle at 0.975 per sheave, cylinder seal eta 0.92, valve pressure eta 0.90, dead volume
      10 %
      the pneumatic chain; together they are the 0.75 between stored gas work and carriage work.
  * P_DESIGN_FRAC 0.80 of the ISO 15552 10 bar rating; droop to 85 %; 3.2 m vehicle load length,
      one fold
      decisions: they choose the stroke, the bore and the reservoir; each is priced in the
          stroke table.
  * 26-M rail 6 m / 10.5 kJ with this file's carriage and buffer
      the family figures are CITED; its carriage is not in this package and is assumed equal to
          this one.
  * gust factor 1.5, lull credit 50 %, launch mean-wind ceiling 10 m/s, uplift at CLmax
      the launch wind rules; ESDU band for the gust factor, the rest are decisions.
  * dispersion: nav 3 m, wind estimate 1 m/s, turbulence 0.15 / 5 s, glide 0.3 m/s, line stretch
      20 %
      the recovery field is linear in the wind-estimate term; a measured-wind descent profile is
          the fix.
  * canopy on the ground C_D 0.40 on S_o, grass mu 0.40, 250 N per crew member, 3 s release
      delay, 10 m clearance
      no source gives a cross canopy's ground drag; the flying C_D is printed as the bound.
  * timeline: pre-flight 15, retrieval 20, repack 45 (off path), handover 10, pack rest 20,
      handling 10 min
      procedure times, to be replaced by timed rehearsals.
  * availability 0.75 aircraft / 0.90 packs, charger duty 0.90, GCS 400 W, compressor 1.5 kW /
      200 L/min / eta 0.45
      fleet and ground-equipment class figures; the fleet count is ceil() of them and moves in
          whole aircraft.
  * crew 5 per 8 h shift
      a staffing decision, printed so the day's total can be audited.
  * TR heat 4 kJ/Wh (sys), 300 s propagation, chi_r 0.30, 1.5 L/Ah vent gas, LFL 6.5 %, 3 m^3
      load box
      battery-fire class figures; the separation is a point-source radiation estimate,
          conservative near field.
  * prop blade: 50 % of PROP_MASS, CG at 40 % R, 40 mm mean chord, C_D 1.2 tumbling, 1.5 m hub,
      +/-15 deg sector
      fragment class figures; the sector is the AC 20-128A rotor-burst convention.
  * cryocooler helium 30 bar(g) in 20 cm^3
      a tactical rotary Stirling class figure; quote-only (R-PD-GIMBAL-G's vendor).
  * umbilical connector 0.03 kg
      the only mass this file owns on the aircraft; layer 1's harness row now carries it.

========================================================================================
NOT IN THIS FILE
========================================================================================
  - the carriage and rail structure (a launcher is ground equipment with its own design file)
  - the cold-soak pack warm-up energy and time before charge (`env` owns the film and its
      energy)
  - the SORA itself: this file gives the drift and the field; the ground-risk class is the
      operator's
  - the C2 spectrum allocation and the lost-link procedure (`sys` R-SYS-12)
  - timed rehearsals: every procedure time above is a stated figure until a crew is timed doing
      it

```
