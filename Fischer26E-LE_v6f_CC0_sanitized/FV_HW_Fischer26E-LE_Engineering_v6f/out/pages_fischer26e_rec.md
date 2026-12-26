<a id="fischer26e-rec"></a>
<!-- page: /chapters/fischer26e-recovery.html | slug: fischer26e-recovery -->

```yaml
id: "F.E-REC"
title: Fischer 26E — Recovery System
cluster: FISCHER26
source: /chapters/fischer26e-recovery.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E"]
related: ["F.M-SD", "F.B", "F.9"]
influences: ["F.E-MASS", "F.E-LOFT", "F.E-OPS", "F.E-LAM"]
status: reference
trl: 2
```

## Fischer 26E — Recovery System

*Source page:* `/chapters/fischer26e-recovery.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-REC

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Reefed cross-canopy parachute, its opening-shock schedule from a finite-mass integration, the textile and hardware sizing, the two-point hang, a vented landing airbag solved as a one-degree-of-freedom impact under a belly-mounted cooled gimbal, the descent and its drift from station altitude, the minimum safe deployment altitude, and the recovery-system mass converged as a fixed point with the canopy it lowers. Computed by `fischer26e_rec.py`; this page is generated from it. Closes R-SD-REEF, R-SD-REC-MASS and R-SD-GIMBAL-LAND.

> **KEY TAKEAWAY:** On the re-baselined aircraft the recovery system re-converges on layer 1's snapshot: **7.059 kg** against the 7.013 kg row (+0.046 kg; REC_FRAC 0.1145 vs 0.1146 here) — every owned figure inside the 2% tolerance. The canopy that lowers 61.62 kg at 5.0 m/s is **60.9 m²** of cross, and it cannot be opened in one go anywhere in the flight envelope: a full-open deployment at V_D is 29.5 g on the infinite-mass bound against a 4.54 g wing. The reefing is designed to the wing: **4 stages, 6 cutters**, stage 1 at **5.5%** of the drag area, at the speed the aircraft has actually reached — **39.5 m/s, 1.64 V_D** after 1.0 s of detection and the sequence in a 60° dive; the finite-mass integration puts the worst stage at 3.74 g. The reefed drag-area law of a cross canopy has **no published source** (R-REC-1). The turret choice is `isr`'s (A-50): **no retract — the ball rides 144 mm proud through the landing**, which beats the other option by 0.217 kg and 0.016 h on station and removes the failed-stow ball strike. The airbag is sized on it at the converged mass and to its own acceptance at both temperature corners, the mountain field and the hot-high corner: **624 mm** (239 mm over v1's method, which bottoms on this aircraft — A-29), 5.14 g on a 344 mm stroke through a relief-flap vent (η 0.72 against layer 2's assumed 0.65). The recovery bay (A-31) is **CLOSED BY LAYOUT**: 18.3 L packed against the 5.8 L layer 1 draws; a full-section, pressure-packed bay of 304 mm fits in the 599 mm behind the root TE. The integrated V_D-upset floor **411 m AGL** is the only published deployment height (layer 2's placeholder is deleted, A-30).

### 1. The canopy, sized at the mass it lowers

Layer 1 carries the recovery system as REC_FRAC × the sized mass; the canopy that lowers 54.56 kg of aircraft-less-recovery must also lower itself, so the mass is converged (8 iterations): suspended mass **61.62 kg**, of which 7.059 kg is this system. At 5.0 m/s at the 1,500 m field (ρ 1.058) on C_D0 0.75 (Knacke table 5-2):

| | |
|---|---:|
| S_o (cloth) | 60.92 m² |
| D_o | 8.81 m |
| arms L × W | 10.93 × 3.28 m (W/L 0.30) |
| D_p inflated | 6.16 m (D_p/D_o 0.70) |
| lines | 24 continuous, 48 ends, l_e 8.81 m |
| sink with the airframe's own drag | 4.99 m/s at 1,500 m, 4.64 at sea level, 5.59 at station |

The area is linear in the mass by construction (+0.1% on layer 2's area at MTOW, exactly the mass ratio). The cloth is a porosity and handling choice, not a strength one: MIL-C-7020 Type I at 37.3 g/m² carries a margin of 19 at the peak.

### 2. Opening shock and the reefing schedule (R-SD-REEF)

The wing's limit factor is the design load: the riser may not exceed **2.75 kN** limit (4.12 kN ultimate). The sizing case is a command at V_D in a 60° dive with 1.0 s of detection, 0.5 s of sequence and a bag strip of 11.3 m: line stretch comes at 39.5 m/s after 58 m. Each stage's area is the largest the bound F = q (C_D S) C_x permits at the maximum speed the integration finds during that stage's fill (a diving aircraft is still accelerating while a small stage fills); each disreef waits until the speed has decayed to within 5% of the stage's terminal; delays round up to 0.5 s cutters.

| stage | C_D S m² | of full | D_r/D_o | reef line m | v at open | t_fill s | bound g | integrated g | v_term | cutter |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 2.53 | 5.5% | 0.145 | 4.02 | 39.5 | 0.26 | 4.54 | 3.74 | 19.29 | 3.0 s |
| 2 | 10.17 | 22.3% | 0.367 | 10.16 | 20.0 | 1.29 | 4.54 | 1.85 | 9.79 | 2.5 s |
| 3 | 40.24 | 88.1% | 0.919 | 25.42 | 10.1 | 6.43 | 4.54 | 1.10 | 4.94 | 6.5 s |
| 4 | 45.69 | 100.0% | 1.000 | 27.67 | 5.1 | 17.40 | 1.31 | 1.05 | 4.64 | full open |

**4 stages, 6 cutters** (2 redundant per disreef). Inflation law (C_D S)(t) ∝ (t/t_f)^2 with t_f = n D_r / v, n 8 reefed / 10 full (Knacke table 5-6 band, ASSUMED). The reefed drag-area law (C_D S)_r/(C_D S)_o = (D_r/D_o)^1.5 is a power fit to the *shape* of Knacke fig. 5-72 — which is the solid flat circular. **A cross canopy has no published reefed drag-area law**; the line lengths above are hypotheses until R-REC-1's drop test measures them (acceptance: stage-1 peak ≤ 2.75 kN at 24.1 m/s EAS, each stage's drag area within 15% of design).

| deployment | v at line stretch | stage peaks, integrated g | height lost m | time s |
|---|---:|---|---:|---:|
| V_D upset (sizing case) | 39.55 | 3.74 / 1.85 / 1.10 / 1.05 | 305 | 31.4 |
| V_C, level | 16.17 | 0.79 / 1.67 / 1.10 / 1.04 | 200 | 31.0 |
| 1.1 V_S1, level | 13.70 | 0.79 / 1.67 / 1.10 / 1.04 | 201 | 31.2 |

The same cutter delays flown at V_C and 1.1 V_S1 are benign — the reefed stages never exceed 1.67 g at 1.1 V_S1 — because the delays were set for the fast case and a slow aircraft only waits longer. Sensitivity (dive angle 30–90°, inflation exponent 1–3, command at V_Cmax) moves the stage count between 3 and 4 and keeps the worst integrated peak within 3.84 g; the listing carries the table.

### 3. Riser, bridle, lines, pilot chute, bay

Textile design factor DF = 1.5 / (0.95 · 0.80 · 0.95 · 0.95 · 0.90 · 0.95) = **2.56** (Knacke ch. 6 build-up, factors ASSUMED). Riser MIL-W-4088 Type IV nylon webbing (1 in) (MS 0.14); lines MIL-C-5040 Type II nylon cord at 156 N per end (MS 10.4); bridle MIL-W-4088 Type IV nylon webbing (1 in); swivel ≥ 6.2 kN; fittings 4 × M6 per leg on layer 2's 4 mm laminate (bearing MS 4.9).

The aircraft hangs **8° nose-up** from two fittings at x 1.321 and 2.439 m with the confluence 1.2 m above the CG: legs 1.10 / 1.58 m carrying 0.87 / 0.17 of the weight, so the airbag under the CG touches first and the turret is 174 mm higher than level and 1.25 m ahead of the contact point.

Two findings against layer 1's layout. The dorsal bay (X_REC..X_DOME) is **249 mm ahead of the pusher disc**: a pilot chute would need 36 m/s of launch velocity to clear a turning propeller at V_D, so the motor is braked and the folding prop confirmed stopped before launch (R-REC-4); with the disc clear the h-tail binds at 5.7 m/s against an 8 m/s spring. And the bay (A-31, on the re-baselined pod): layer 1 draws 5.8 L where the packed system needs **18.3 L** at 320 kg/m³ (11.7 L pressure-packed at 500); the whole pod behind the root TE is at most 23.0 L. Verdict: the bay layer 1 DRAWS does not hold it at any packing density up to 500 kg/m^3 (it needs 1005); the pod behind the TE does, if the bay takes the full section for 304 mm pressure-packed, leaving 295 mm against the 240 mm ESC zone layer 1 implies -> closes by a layout change `loft` makes (R-REC-5).

### 4. The airbag, and the gimbal under it (R-SD-GIMBAL-LAND)

One degree of freedom: the converged 61.62 kg at 5.0 m/s onto a 0.45 × 0.60 m bag under the CG, isentropic gas, a vent that opens at 80% of the design pressure 13.4 kPa, C_d 0.60, vent area solved for the least peak g, bag height solved for ≤ 6 g with 50 mm + the 144 mm proud ball left at the bottom of the stroke, and the ball ≥ 30 mm off the ground once the bag has settled and cooled.

| option | h₀ mm | vent mm | bag g | pad g | stroke mm | η | mass kg |
|---|---:|---:|---:|---:|---:|---:|---:|
| (a) turret qualified, rides 144 mm proud (**adopted**) | 624 | 319 | 5.14 | 0.00 | 344 | 0.72 | 0.975 incl. 0.08 crush block |
| (b) turret retracted | 430 | 319 | 5.15 | 0.00 | 336 | 0.74 | 1.123 incl. 0.35 mechanism (+ 0.059 blister in the pod) |
| (b) with a burst patch and fixed orifice | 1,500 | 121 | 7.06 | 7.06 | 1,450 | 0.12 | does not close |

A fixed orifice gives a force that decays as v² and the aircraft arrives at the crush pad at 1.7 m/s; the sprung relief flap holds the pressure and closes at 5.14 g on 344 mm, against layer 2's energy-method 327 mm at an assumed η 0.65. The bag height is solved so that R-REC-3's acceptance holds at every condition in the table below (v1 sized it at layer 1's mass on a standard day, and that bag bottoms at the converged mass — A-29). The hot-high row costs 47 mm and 0.030 kg and is adopted; the bag then holds recovery fields up to 3,511 m on a standard day and 2,449 m at ISA+35 (R-REC-11).

| condition | peak g | stroke mm | end of stroke mm | bottomed |
|---|---:|---:|---:|---|
| cold corner -40 C | 5.18 | 342 | 281 | no |
| hot corner +50 C | 5.12 | 345 | 279 | no |
| 1,500 m field, sink 4.99 m/s | 5.11 | 349 | 274 | no |
| 1,500 m ISA+35, sink 5.30 m/s | 5.12 | 389 | 235 | no |

**A-50, the turret decision priced both ways.** `isr` finds no retract into layer 1's 265 mm section (deficit 104 mm); one fits a 290 mm turret-well blister (loft's turret section).

| | (a) no retract | (b) retract + blister | (b) − (a) |
|---|---:|---:|---:|
| bag height, mm | 624 | 430 | -194 |
| recovery row + blister shell, kg | 7.059 | 7.277 | +0.217 |
| C_D·A through pd's polar, cm² | 0 | 2.4 | +2.4 |
| on station (pd's mission, own mass), h | 1.599 | 1.583 | -0.016 |
| turret peak landing g | 5.14 | 5.15 | +0.00 |

Landing risk: in (a) the ball is 90 mm clear at the bottom of the stroke and 30 mm once the resealed bag has cooled (worst corner), touching only at 14° nose-down; the worst-corner turret load is 5.18 g against the 6 g class limit, and the turret is qualified to 9 g on its mount (R-ISR-5). In (b) a retract that fails to stow in its 16 s puts the ball into the ground at 2.78 m/s on a bag sized for a stowed turret. **Adopted: (a) no retract** (isr.TURRET_RETRACTS, imported); isr and rec agree. The bag grows +194 mm and +0.122 kg for the proud ball and the 0.35 kg retract is removed. Inflation: a 120 g blower for 207 g of air; CO2 would be 1,102 g of cartridges and is at 18% of its vapour pressure at -40 °C. The pack: 15.39 kg at 5.14 g is 1.16 kN ultimate down — above USAR.561's 4.5 g, so **the landing sizes the pack retention vertically** (R-REC-6), while layer 2's 2.04 kN forward case stands. A landing with no bag is 85 g; nothing closes that but the bag's reliability (R-REC-7).

### 5. Where it lands

From station (3,200 m AGL) the descent takes 10.4 min through the density profile (5.59 m/s at the top). Wind: a 1/7 power law to 1,000 m, then linear to the station-height wind (2 × V10, or a stated 15 m/s).

| surface wind m/s | wind at 3,200 m | footprint from station km | with 15 m/s aloft km | nominal (290 m) footprint m |
|---:|---:|---:|---:|---:|
| 0 | 0.0 | 0.02 | 3.09 | 25 |
| 2 | 4.0 | 2.35 | 4.60 | 195 |
| 4 | 8.0 | 4.68 | 6.12 | 365 |
| 6 | 12.0 | 7.01 | 7.63 | 535 |
| 8 | 16.0 | 9.34 | 9.14 | 705 |
| 10 | 20.0 | 11.67 | 10.65 | 875 |

An emergency recovery from station is a kilometres-scale footprint; **the nominal recovery is not from station**. It glides down and deploys level at V_C at **290 m AGL** over the site. Integrated minimum deployment altitudes with a 25% + 30 m margin: **411 m AGL** from a V_D upset (305 m lost in 31.4 s), 280 m from level cruise. It is the only published deployment floor: layer 2 deleted its placeholder (A-30). Landing wind limit 5.0 m/s at 10 m for a bag-first landing (R-REC-8); the canopy release at touchdown is what stops the aircraft being dragged above it.

### 6. Recovery mass, the delta, and the CG (R-SD-REC-MASS)

| item | kg |
|---|---:|
| canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes | 2.726 |
| suspension lines, 24 x MIL-C-5040 Type II nylon cord | 1.713 |
| riser 1.0 m, MIL-W-4088 Type IV nylon webbing (1 in) | 0.022 |
| bridle legs 1.10 + 1.58 m, MIL-W-4088 Type IV nylon webbing (1 in) | 0.059 |
| swivel | 0.060 |
| bridle attachment fittings (2) | 0.080 |
| reefing: 48 rings, 3 reefing lines, 6 cutters | 0.441 |
| pilot chute D_o 1.87 m + spring | 0.345 |
| deployment bag | 0.408 |
| bay hatch, latch, release | 0.120 |
| canopy release at touchdown + contact switch | 0.060 |
| sequencer, cutter firing circuit | 0.050 |
| airbag 0.45 x 0.60 x 0.62 m, blower, doors, straps | 0.895 |
| nose crush block under the turret | 0.080 |
| **recovery system, adopted (no retract)** | **7.059** |
| (other option: retract; blister shell in the pod not included) | 7.218 |
| layer 1's row `recovery system (canopy, bag, airbag)` (REC_FRAC 0.115 × 61.25) | 7.013 |
| **delta** | **+0.046** (+1%) |

The parachute assembly sits in the dorsal bay at x 2.168, the airbag on the belly at x 0.645, the turret crush block at the turret. Against layer 1's rows (A-50): recovery +0.046 kg, gimbal (3.974 kg) +0.000 kg, pod structure +0.000 kg. Through `pd.statement()` the full-set CG moves from 24.33% to 20.81% MAC and the six-fit envelope becomes 19.52%..31.70% (layer 1: 23.13%..35.57%); aft static margin 10.95% against the 5% gate.

| fit | kg | CG | SM |
|---|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 61.62 | 20.81% | 21.83% |
| salvage EO gimbal, Starlink, masts, dome | 58.84 | 29.22% | 13.43% |
| full set, masts removed (workshop swap) | 60.12 | 19.52% | 23.12% |
| salvage gimbal, masts removed | 57.34 | 28.09% | 14.56% |
| full set, no Starlink (LOS-only sortie) | 60.36 | 24.02% | 18.63% |
| salvage gimbal, no Starlink, masts removed | 56.08 | 31.70% | 10.95% |

The recovery fraction at the fixed point is 0.1146 of the suspended mass against layer 1's REC_FRAC 0.1145; `mass` composes the layer-3 rows and re-closes the aircraft on it.

### RE-BASELINE 2 convergence

Layer 1 now carries this file's v1 recovery fraction as a cited snapshot. Re-derived on this aircraft (tolerance 2%, outer airbag → parachute → schedule loop converged in 3 passes):

| quantity | rec | snapshot | delta | relative | verdict | snapshot basis |
|---|---:|---:|---:|---:|---|---|
| recovery system mass vs pd's row | 7.0595 | 7.0135 | +0.0460 | +0.66% | converged | REC_FRAC x pd._SIZED['m'] 61.25 kg |
| recovery system mass vs REC_FRAC x pd.MTOW | 7.0595 | 7.0501 | +0.0094 | +0.13% | converged | REC_FRAC x 61.57 kg |
| recovery fraction of the suspended mass | 0.1146 | 0.1145 | +0.0001 | +0.06% | converged | pd.REC_FRAC (v1, re-converged by mass) |
| suspended mass | 61.6188 | 61.5728 | +0.0460 | +0.07% | converged | pd.MTOW |
| canopy S_o | 60.9185 | 60.8730 | +0.0455 | +0.07% | converged | sd.canopy_area() at pd.MTOW |

Layer 1's row multiplies REC_FRAC by the sized mass (61.253 kg), not the frozen MTOW (61.573 kg): 0.037 kg of the +0.046 kg delta against the row is that basis, not the recovery system (UPSTREAM FINDING). A-29 closed; A-50 closed (isr and rec agree on TURRET_RETRACTS = False); A-30 closed; A-31 CLOSED BY LAYOUT.

### 7. Requirements

R-SD-REEF, R-SD-REC-MASS and R-SD-GIMBAL-LAND are closed by design and decision as above. Issued here: **R-REC-1** (cross-canopy reefing drop test, acceptance ≤ 2.75 kN), **R-REC-2** (the gimbal's shock rating below 5.1 g re-opens the bag), **R-REC-3** (airbag drop test with the turret deployed at -40 and +50 °C and at the mountain field on a standard and a hot day, ≤ 6 g, no bottoming, ball ≥ 30 mm clear at rest), **R-REC-4** (prop stopped and confirmed before launch, sequence ≤ 0.5 s), **R-REC-5** (a full-section bay of ≥ 304 mm behind the root TE, pressure-packed), **R-REC-6** (pack retention vertical case = the landing), **R-REC-7** (redundant inflation), **R-REC-8** (landing wind limit), **R-REC-9** (deployment floors 411 / 290 m AGL), **R-REC-10** (bridle path clear of the empennage), **R-REC-11** (recovery envelope: fields up to 2,449 m at ISA+35). The listing carries each with its acceptance number.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3: RECOVERY (REEFED CROSS CANOPY, AIRBAG, DRIFT, MASS)
==============================================================================

1. THE CANOPY — sized at the mass it lowers, converged (section 8)
  aircraft less layer 1's recovery row  54.559 kg (MTOW 61.573 - row 7.013)
  + this file's recovery system         7.059 kg  ->  suspended 61.619 kg (fixed point in 8 mass iterations, 3 schedule passes)
  sink 5.0 m/s at the 1,500 m field (rho 1.058), C_D0 0.75 (cross, Knacke table 5-2):
  S_o 60.92 m^2   D_o 8.81 m   arms L 10.93 x W 3.28 m (W/L 0.30)   D_p 6.16 m (D_p/D_o 0.70)   S_p 29.9 m^2
  layer 2 sized 60.87 m^2 at MTOW; the converged system is +0.1% on area
  lines: 12 per arm width at 0.30 m -> 24 continuous lines, 48 ends, each 28.54 m (l_e 8.81 m = 1.0 D_o)
  airframe drag under canopy 0.119 m^2 (CD0 0.0268 x S_REF) = 0.3% of the canopy's — credited in the descent, not the sizing
  steady sink, with it: 4.99 m/s at 1,500 m, 4.75 at 500 m, 4.64 at sea level, 5.59 at station (3,700 m)
  cloth at the 2.75 kN peak: dp 92 Pa on S_p, membrane tension 142 N/m x DF 2.56 = 363 vs 7355 N/m (MIL-C-7020 Type I) -> MS +19.3
  the cloth is a porosity and handling choice, not a strength one; 1.1 oz/yd^2 = 37.3 g/m^2 is the lightest MIL ripstop

==============================================================================
2. OPENING SHOCK AND THE REEFING SCHEDULE (R-SD-REEF)
==============================================================================
  suspended weight 604 N; wing limit 4.54 g -> the riser may not exceed 2.75 kN limit (4.12 kN ultimate)
  infinite-mass bound, Knacke: F = q (C_D S) C_x, C_x 1.1
    full open at V_D      24.05 m/s EAS:  17.81 kN =  29.5 g  -> the bound permits  15.4% of the drag area (7.04 m^2)
    full open at V_Cmax   21.65 m/s EAS:  14.43 kN =  23.9 g  -> the bound permits  19.0% of the drag area (8.69 m^2)
    full open at V_C      16.65 m/s EAS:   8.54 kN =  14.1 g  -> the bound permits  32.2% of the drag area (14.69 m^2)
    full open at 1.1 V_S1 14.09 m/s EAS:   6.11 kN =  10.1 g  -> the bound permits  44.9% of the drag area (20.52 m^2)

  THE SIZING CASE: command at V_D in a 60 deg dive (ASSUMED upset), 1.0 s detection + 0.5 s sequence
  + bag strip of 11.31 m of bridle/riser/lines at x1.5: line stretch at t 1.97 s, 39.55 m/s (1.64 V_D), path 74 deg down, 58 m lost
  the diving aircraft is FASTER than V_D at line stretch: the sequence, not V_D, sets stage 1.

  inflation law: (C_D S)(t) = A_prev + (A_k - A_prev)(t/t_f)^2, t_f = n D_r / v, n 8 reefed / 10 full (Knacke table 5-6 band, ASSUMED)
  reefed drag-area law (C_D S)_r/(C_D S)_o = (D_r/D_o)^1.5 — ASSUMED; NO PUBLISHED SOURCE for a cross

  stage   C_D S m^2   ratio  D_r/D_o reef line m  v_open   v_max  t_f s  bound g  integ. g  v_term  cutter s
       1       2.53    5.5%    0.145        4.02   39.55   40.12   0.26     4.54      3.74   19.29       3.0
       2      10.17   22.3%    0.367       10.16   20.01   20.01   1.29     4.54      1.85    9.79       2.5
       3      40.24   88.1%    0.919       25.42   10.06   10.06   6.43     4.54      1.10    4.94       6.5
       4      45.69  100.0%    1.000       27.67    5.06    5.06  17.40     1.31      1.05    4.64      full
  4 stages, 3 disreef events, 6 cutters (2 redundant per event); delays from the start of each stage's fill, rounded up to 0.5 s
  worst stage on the bound 4.54 g (designed to 4.54); finite-mass integration 3.74 g = 82% of the limit
  under canopy (path > 80 deg, sink within 5% of terminal) 17.4 s after the last cutter's stage; total height lost from the upset 305 m in 31.4 s

  THE SAME CUTTER DELAYS FLOWN AT THE OTHER DEPLOYMENTS (level flight, autopilot alive to line stretch)
  case                     v_ls       stage peaks, integrated g                    bounds g  h lost m    t s
  V_D upset (sizing)      39.55       3.74   1.85   1.10   1.05   4.54   4.54   4.54   1.31       305   31.4
  V_C level               16.17       0.79   1.67   1.10   1.04   0.74   3.58   4.59   1.30       200   31.0
  1.1 V_S1 level          13.70       0.79   1.67   1.10   1.04   0.57   3.59   4.59   1.30       201   31.2
  at 1.1 V_S1 the reefed stages are 1.67 g at most: a slow deployment is benign, and the fixed delays only lengthen the descent

  SENSITIVITY OF THE SIZING CASE (stage areas re-solved each time)
  variation                                    stages cutters A1 ratio worst g h lost m
  baseline                                          4       6     5.5%    3.74      305
  dive 30 deg                                       3       4     6.7%    3.59      200
  dive 90 deg (vertical)                            4       6     5.2%    3.78      312
  inflation exponent 1 (linear)                     4       6     5.6%    3.51      298
  inflation exponent 3                              4       6     5.5%    3.84      311
  command at V_Cmax 21.6 m/s                        4       6     6.0%    3.69      305

  R-REC-1  REEFED DRAG-AREA LAW OF THE CROSS CANOPY: no published source (Knacke fig. 5-72 is the
           solid flat circular). Drop test: this canopy, 3 reefed stages at the line lengths above,
           a 61.6 kg test mass, released at 24.1 m/s EAS; ACCEPTANCE: measured stage-1
           riser peak <= 2.75 kN and each stage's steady drag area within +/-15% of the
           2.5, 10.2, 40.2 m^2 designed, else the line lengths are re-cut from the
           measured law and the test repeats.

==============================================================================
3. RISER, BRIDLE, LINES, SWIVEL, PILOT CHUTE, BAG — sized at the peak
==============================================================================
  design factor for textiles DF = 1.5 / (0.95 x 0.80 x 0.95 x 0.95 x 0.90 x 0.95) = 2.56  (Knacke ch. 6 build-up, factors ASSUMED)
  peak riser force 2.75 kN limit x DF -> 7.02 kN required rating
  riser    MIL-W-4088 Type IV nylon webbing (1 in): 8.0 kN rated -> MS +0.14 
  lines    48 ends at convergence 20.5 deg: 156 N each with DF -> MIL-C-5040 Type II nylon cord, 1779 N rated, MS +10.39
  bridle   legs share 0.87 / 0.17 of the weight at the 8 deg hang; sized at 0.75 of the peak x DF = 6.13 kN -> MIL-W-4088 Type IV nylon webbing (1 in), MS +0.31
  swivel   rated >= 6.2 kN (peak x 2.25 hardware factor), 60 g
  fittings 4 x M6 A4-70 double shear per leg at 3.09 kN ultimate: bolt MS +22.44; bearing 32 MPa on 4 mm -> MS +4.88 (x1.5 attachment factor MET)
  stations: forward fitting x 1.321 m (front of the wing box), aft fitting x 2.439 m (recovery-bay rear frame), on the crown z +0.133

  HANG GEOMETRY — the aircraft hangs nose-up; the bag under the CG touches first
  CG x 1.467 z +0.043 (layer 1, full set); confluence 1.2 m above the CG on the earth-vertical
    hang    0 deg nose-up: legs fwd 1.120 m / aft 1.476 m, tensions 0.88 W / 0.17 W
    hang    8 deg nose-up: legs fwd 1.099 m / aft 1.582 m, tensions 0.87 W / 0.17 W
    hang   15 deg nose-up: legs fwd 1.082 m / aft 1.670 m, tensions 0.87 W / 0.16 W
  adopted 8 deg: bridle + riser 2.58 m confluence-to-lines (BRIDLE_RISER_LEN 2.5 used in the line-stretch time, consistent)
  turret bottom z -0.251 m at x 0.22: at 8 deg nose-up it is 174 mm higher than level relative to the bag, 1.25 m ahead of the CG — above and ahead of the contact point

  PILOT CHUTE: 4 x the 5.10 kg canopy assembly at 14.09 m/s (1.1 V_S1) = 200 N -> S_o 2.742 m^2, D_o 1.87 m at C_D 0.60; 285 g; spring 9.1 J for 8 m/s
  THE BAY IS 249 mm AHEAD OF THE PUSHER DISC (x_launch 2.54, X_MOTOR 2.79): a pilot chute must rise 0.37 m in 10 ms at V_D
     -> 36 m/s launch velocity to clear a TURNING prop at V_D (25 m/s at V_C): IMPOSSIBLE with a spring (8 m/s) or a mortar.
     The prop must be STOPPED AND FOLDED before launch (R-REC-4). Folded, the disc is clear and the
     binding item is the h-tail: rise 0.24 m in 41 ms -> 5.7 m/s at V_D (4.0 at V_C) against the 8 m/s spring -> MET
  BAY (A-31), on the re-baselined pod: root TE at x 2.161 m, 599 mm of pod behind it (pd.POD_AFT_OF_TE), inside section 184 x 210 mm
    layer 1 draws 303 mm (X_REC..X_DOME) x 184 mm x 105 mm = 5.8 L; the packed system (5.855 kg) at 320 kg/m^3 is 18.3 L -> DOES NOT FIT: 3.1x the bay; it would need 1005 kg/m^3
    upper bound — the full section over all 599 mm behind the TE, nothing else there: 23.0 L -> hand-packed fits (79% of it), pressure-packed at 500 kg/m^3 11.7 L (51%)
    full-section bay length needed: 476 mm hand-packed, 304 mm pressure-packed, of 599 mm -> 295 mm left for the ESC, the dome mast and the harness
    VERDICT A-31: the bay layer 1 DRAWS does not hold it at any packing density up to 500 kg/m^3 (it needs 1005); the pod behind the TE does, if the bay takes the full section for 304 mm pressure-packed, leaving 295 mm against the 240 mm ESC zone layer 1 implies -> closes by a layout change `loft` makes (R-REC-5).

==============================================================================
4. THE AIRBAG, AND THE GIMBAL UNDER IT (R-SD-GIMBAL-LAND)
==============================================================================
  61.62 kg (the converged suspended mass) at 5.0 m/s = 770 J onto 6 g (the turret's ASSUMED limit)
  TURRET CHOICE (A-50): TURRET_RETRACTS = False (isr.TURRET_RETRACTS, imported); the bag holds the belly 50 + 144 mm off the ground at the bottom of the stroke
  layer 2's energy-method stroke: 327 mm at eta 0.65 (its section-6 bag height, stroke + proud ball: 471 mm)
  bag 0.45 x 0.60 m = 0.270 m^2 under the pack at x 0.65; design pressure 13.4 kPa gauge; pre-fill 500 Pa by blower
  1-DOF vented-bag model: isentropic gas, vent opening at 80% of design pressure, C_d 0.60, vent area solved for the least peak g; the last 50 mm is a crush pad at eta 0.50
  a SEALED bag on this footprint is a 21 g air spring: the vent is the design, not a detail
  option                                          h0 mm  vent mm p_open kPa  bag g  pad g stroke mm  v_pad   eta p_pk kPa
  A: turret PROUD, qualified (ADOPTED)              624    319.2      10.74   5.14   0.00       344   0.00  0.72    11.51
  B: turret RETRACTED                               430    319.2      10.74   5.15   0.00       336   0.00  0.74    11.52
  B with a burst patch + fixed orifice             1500    121.4      10.74   7.06   7.06      1450   1.72  0.12    15.80
  closed-form orifice (outflow = A v0 at design pressure): 143 mm; the search's 121 mm is different because the bag phase and the pad trade
  achieved stroke efficiency: relief flap 0.74, fixed orifice 0.12 (on bag B); layer 2 assumed 0.65 — it sits between the two vent designs
  ADOPTED vent: the relief flap (VENT_MODEL 'flap'): on bag B 430 mm tall vs 1500 mm with a fixed orifice, 1070 mm and 0.674 kg of bag bought by a sprung flap — and the flap RESEALS, which option A needs
  adopted bag wall at 11.51 kPa peak: hoop 2589 N/m x DF 2.56 vs 26.3 kN/m coated 420 D -> MS +3.0
  INFLATOR: 168 L of bag needs 207 g of air — a 120 g blower on the main pack, or 315 g of CO2 = 1102 g of cartridges (3.5x gross/net);
     CO2 vapour pressure falls from 5.7 MPa at +20 C to 1.0 MPa at -40 C (18%) and the charge sublimes as dry ice in the bag: cold gas is 9.2x the blower's mass AND out of envelope. ADOPTED: blower, with a ram-air scoop as the backup (R-REC-7).
  the adopted bag's height is solved so that R-REC-3's acceptance holds at every condition below (v1 sized it on a +15 C day at layer 1's mass only):
  cold corner -40 C                  same bag and vent: peak 5.18 g, stroke 342 mm, end of stroke 281 mm 
  hot corner +50 C                   same bag and vent: peak 5.12 g, stroke 345 mm, end of stroke 279 mm 
  1,500 m field, sink 4.99 m/s       same bag and vent: peak 5.11 g, stroke 349 mm, end of stroke 274 mm 
  1,500 m ISA+35, sink 5.30 m/s      same bag and vent: peak 5.12 g, stroke 389 mm, end of stroke 235 mm 
  the last row is the field envelope's hot-high corner, which v1's R-REC-3 did not name: sized without it the bag is 576 mm and lands there at 5.12 g (5.30 m/s sink); holding it costs +47 mm and +0.030 kg — ADOPTED
  recovery envelope of the adopted bag (R-REC-11): fields up to 3,511 m on a standard day, 2,449 m at ISA+35 (density altitude 3,622 m)
  A-29: v1's method (layer 1's 61.57 kg, standard day, stowed turret) gives a 384.5 mm bag; flown at the converged 61.62 kg it peaks 5.14 g, rests at 50 mm, and at the corners 5.18 g, 5.12 g BOTTOMED, 5.11 g BOTTOMED -> it FAILS R-REC-3; the adopted bag is 623.6 mm (+239.2 mm, +0.151 kg)

  A-50 — THE TURRET DECISION, PRICED BOTH WAYS (isr's pod-depth check, this file's landings)
  isr: no retract into pd's 265 mm section (deficit 104 mm); one fits a 290 mm turret-well blister (loft's section): +0.0334 m^2 wetted, C_D.A +2.4 cm^2 through pd.drag_polar (whole-pod bound +8.2), 59 g of shell
                                        (a) no retract  (b) retract+blister   (b)-(a)
  bag height, mm                                   624                  430      -194
  bag + blower/doors/straps, kg                  0.895                0.773    -0.122
  retract mech. / crush block, kg                0.080                0.350    +0.270
  blister shell (pod structure), kg              0.000                0.059    +0.059
  recovery row + blister, kg                     7.059                7.277    +0.217
  suspended mass, kg                            61.619               61.836    +0.217
  C_D.A, cm^2 (vs pd's polar)                      0.0                  2.4      +2.4
  on station, h (pd mission)                     1.599                1.583    -0.016
  turret peak landing g                           5.14                 5.15     +0.00
  (on station at pd.MTOW on pd's rows: 1.602 h)
  LANDING RISK (a): the turret is below the belly by 144 mm; at the bottom of the stroke the ball is 90 mm clear at the worst corner; the relief flap reseals at 4.8 W/A > the 1.0 W/A of rest,
     so the bag rests at 174 mm (gas cooled back to ambient, worst corner) with the ball 30 mm off the ground (sized to >= 30 mm: the gas heated by the stroke cools and the bag sags); it touches at 14 deg nose-down about the bag's forward edge (125 mm aft of the ball). Worst-corner turret g 5.18 vs 6 -> MET; the turret is QUALIFIED to 6 g x 1.5 = 9 g on its mount, dewar live (R-ISR-5).
  LANDING RISK (b): 16 s of retract travel before touchdown, every landing; a retract that fails to stow puts the ball onto a bag sized for a stowed one: it strikes the ground at 2.78 m/s (239 J of the 772 J left for the ball)
  bag failure, either option: 85 g on a 30 mm belly crush — a write-off of the turret in both (R-REC-7 is the only defence).
  THE TRADE favours (a) no retract: (b) is +0.217 kg and -0.016 h against (a), and adds a stow-failure ball strike.
  ADOPTED: (a) NO RETRACT (isr.TURRET_RETRACTS, imported) -> isr and rec AGREE. The bag grows +194 mm and +0.122 kg for the proud ball; the 0.35 kg retract is removed.

  THE PACK THROUGH THE RETENTION
  15.39 kg at the bag's 5.14 g: 0.78 kN limit down, 1.16 kN ultimate — vs layer 2's P_crash 2.04 kN (9 g FORWARD)
  USAR.561 down case is 4.5 g; the airbag landing is 5.14 g: the LANDING, not the crash case, sizes the pack retention vertically (R-REC-6, lam)
  bag failure: 5.0 m/s onto a 30 mm belly crush at eta 0.50 = 85 g; the pack then loads its retention at 12.8 kN — 6.3x P_crash.
  No structure closes that; the bag's reliability does (blower + ram scoop redundancy, R-REC-7).

==============================================================================
5. WHERE IT LANDS — descent, drift, footprint, minimum deployment altitude
==============================================================================
  from station 3,200 m AGL over the 500 m field: 10.4 min (sink 5.59 m/s at the top, 4.75 at touchdown); over the 1,500 m field 9.9 min
  wind profile: V(h) = V10 (h/10)^0.143 to 1,000 m, then linear to the station-height wind (ASSUMED 2.0 x V10, or a stated 15 m/s)
  surface V10 m/s  V at 3,200 m  drift km  footprint R km  | upper 15 m/s: drift km   R km
               0.0          0.0      0.00            0.02                      3.07   3.09
               2.0          4.0      2.33            2.35                      4.58   4.60
               4.0          8.0      4.66            4.68                      6.09   6.12
               6.0         12.0      6.99            7.01                      7.60   7.63
               8.0         16.0      9.32            9.34                      9.12   9.14
              10.0         20.0     11.65           11.67                     10.63  10.65
  an emergency recovery from station is a 11.7 km footprint at 10 m/s surface wind: the nominal recovery is NOT from station.

  MINIMUM SAFE DEPLOYMENT ALTITUDE (integrated, this file's schedule)
  V_D upset, 60 deg dive, 1.0 s detection          line stretch    58 m + opening   246 m =   305 m in 31.4 s
  level cruise at V_C, commanded                   line stretch     0 m + opening   200 m =   200 m in 31.0 s
  level at 1.1 V_S1, commanded                     line stretch     0 m + opening   201 m =   201 m in 31.2 s
  with 25% + 30 m margin: H_MIN from a V_D upset 411 m AGL, from level cruise 280 m AGL
  this is the authority: layer 2 deleted its 2 s + 3 s + 40 m placeholder in re-baseline 2 (A-30); `fcs` arms deployment on H_MIN_UPSET and `ops` draws its hazard areas from it
  NOMINAL RECOVERY: glide down (layer 1's 4 m/s descent), deploy level at V_C at 290 m AGL over the site
    surface  0.0 m/s:  60.6 s under canopy, drift     0 m, footprint R    25 m, touchdown 4.75 m/s down + 0.0 m/s across
    surface  3.0 m/s:  60.6 s under canopy, drift   255 m, footprint R   280 m, touchdown 4.75 m/s down + 0.6 m/s across
    surface  5.0 m/s:  60.6 s under canopy, drift   425 m, footprint R   450 m, touchdown 4.75 m/s down + 1.0 m/s across
    surface  8.0 m/s:  60.6 s under canopy, drift   680 m, footprint R   705 m, touchdown 4.75 m/s down + 1.6 m/s across
  R-REC-8  landing wind limit: touchdown horizontal speed <= 1 x sink -> surface wind <= 5.0 m/s at 10 m for a bag-first landing; above it the aircraft tumbles onto the wing
           and the canopy release at touchdown (RELEASE_MASS row) is the item that stops it being dragged.
  R-REC-9  the upset trigger: the autopilot shall command deployment within 1.0 s of an unrecovered
           departure and never below 411 m AGL; below that a V_D upset is not recoverable by parachute.

==============================================================================
6. RECOVERY MASS, STATIONS, THE DELTA AGAINST LAYER 1 AND THE CG (R-SD-REC-MASS)
==============================================================================
  item                                                                        kg
  canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes               2.726
  suspension lines, 24 x MIL-C-5040 Type II nylon cord                     1.713
  riser 1.0 m, MIL-W-4088 Type IV nylon webbing (1 in)                     0.022
  bridle legs 1.10 + 1.58 m, MIL-W-4088 Type IV nylon webbing (1 in)       0.059
  swivel                                                                   0.060
  bridle attachment fittings (2)                                           0.080
  reefing: 48 rings, 3 reefing lines, 6 cutters                            0.441
  pilot chute D_o 1.87 m + spring                                          0.345
  deployment bag                                                           0.408
  bay hatch, latch, release                                                0.120
  canopy release at touchdown + contact switch                             0.060
  sequencer, cutter firing circuit                                         0.050
  airbag 0.45 x 0.60 x 0.62 m, blower, doors, straps                       0.895
  nose crush block under the turret                                        0.080
  RECOVERY SYSTEM, ADOPTED (no retract, turret qualified)                  7.059
     (other option: retract, + 0.059 kg blister in the pod)                7.218
  layer 1's row 'recovery system (canopy, bag, airbag)' = REC_FRAC 0.115 x 61.25 kg = 7.013 kg at x 2.168
  DELTA +0.046 kg (+0.7%); layer 2's estimate was 4.33 kg (+2.73 against it)
  the parachute alone is 6.085 kg = 9.9% of the suspended mass; canopy cloth 2.726 kg = 45 g/m^2 of S_o (layer 2's recovery_report assumes 60 g/m^2 all-in)

  stations: parachute assembly at x 2.168 (the dorsal bay, z +0.08), airbag at x 0.645 (belly, z -0.133), turret crush block at x 0.22
  CG through pd.statement(): layer 1 1.4669 m (24.33% MAC) -> with this system 1.4428 m (20.81% MAC), -24.1 mm, MTOW 61.573 -> 61.619 kg
  CG envelope over the six fits, with this system:
    full set: cooled gimbal, Starlink, masts, dome        61.62 kg  20.81% MAC  SM 21.83%
    salvage EO gimbal, Starlink, masts, dome              58.84 kg  29.22% MAC  SM 13.43%
    full set, masts removed (workshop swap)               60.12 kg  19.52% MAC  SM 23.12%
    salvage gimbal, masts removed                         57.34 kg  28.09% MAC  SM 14.56%
    full set, no Starlink (LOS-only sortie)               60.36 kg  24.02% MAC  SM 18.63%
    salvage gimbal, no Starlink, masts removed            56.08 kg  31.70% MAC  SM 10.95%
  envelope 19.52%..31.70% (layer 1: 23.13%..35.57%); static margin aft 10.95% vs gate 5% -> MET
  the mass module composes the layer-3 rows; this file's row is 7.059 kg and the MTOW it implies, all else layer 1, is 61.619 kg
  A-50 MASS DELTAS against layer 1 (for `mass`): recovery row 'recovery system (canopy, bag, airbag)' 7.013 -> 7.059 kg (+0.046; of it -0.158 kg is dropping the retract for the taller bag + crush block); gimbal row 3.9742 kg: +0.000 kg (the turret is unchanged; qualification is a test); pod structure +0.000 kg.

==============================================================================
RE-BASELINE 2 CONVERGENCE — this file's numbers vs the snapshot layer 1 now carries
==============================================================================
  tolerance: 2% of the snapshot (CONV_TOL_FRAC, a decision); outer loop converged in 3 passes (airbag -> parachute -> schedule)
  quantity                                             rec  snapshot     delta     rel  verdict
  recovery system mass vs pd's row                   7.059     7.013    +0.046  +0.66%  CONVERGED  [kg; REC_FRAC x pd._SIZED['m'] 61.25 kg]
  recovery system mass vs REC_FRAC x pd.MTOW         7.059     7.050    +0.009  +0.13%  CONVERGED  [kg; REC_FRAC x 61.57 kg]
  recovery fraction of the suspended mass           0.1146    0.1145   +0.0001  +0.06%  CONVERGED  [-; pd.REC_FRAC (v1, re-converged by mass)]
  suspended mass                                    61.619    61.573    +0.046  +0.07%  CONVERGED  [kg; pd.MTOW]
  canopy S_o                                        60.919    60.873    +0.045  +0.07%  CONVERGED  [m^2; sd.canopy_area() at pd.MTOW]
  airbag height (A-29): 623.6 mm (adopted) at the converged mass and R-REC-3's corners vs 384.5 mm by v1's method on this aircraft (+239.2 mm); v1's bag FAILS R-REC-3 at the converged mass -> A-29 CLOSED by sizing at the converged mass and corners
  turret retract (A-50): TURRET_RETRACTS = False (isr.TURRET_RETRACTS, imported); the bag is sized on it (624 mm, 144 mm proud) -> CLOSED: isr and rec agree
  deployment floor (A-30): layer 2's placeholder is deleted; H_MIN_UPSET 411 m AGL is the only published figure -> A-30 CLOSED
  recovery bay (A-31): CLOSED BY LAYOUT — 18.3 L hand-packed vs 5.8 L drawn, 23.0 L upper bound behind the TE
  recovery mass (A-15): CONVERGED — layer 1's row is +0.046 kg from this file's 7.059 kg
  VERDICT: every owned figure is inside tolerance of the snapshot

==============================================================================
UPSTREAM FINDING — figures layers 1-2 publish that this file contradicts
==============================================================================
  fischer26e_pd.py  REC_FRAC = 0.1145: converged (0.1146 here, +0.06%); no correction.
  fischer26e_pd.py  mass_items(): the recovery row is REC_FRAC x pd._SIZED['m'] (61.253 kg), not x the frozen MTOW (61.573 kg): 7.013 vs 7.050 kg (-0.037). Corrected: this file's 7.059 kg.
  fischer26e_pd.py  X_REC / X_DOME: the dorsal bay they bound is 5.8 L against 18.3 L packed (A-31 CLOSED BY LAYOUT); the bay is 249 mm ahead of the pusher disc and the prop must be stopped before launch (R-REC-4).
  fischer26e_sd.py  recovery_report() m_rec 4.33 kg: 7.059 kg here; the 60 g/m^2 all-in canopy is 100 g/m^2 of S_o once lines, reefing, pilot and bag are built.
  fischer26e_sd.py  AIRBAG_ETA 0.65 and airbag_stroke() 327 mm: the relief-flap bag gives eta 0.72 on a 344 mm stroke (adopted bag); a fixed orifice gives 0.12 and does not close. The figure is right only for a regulated vent.
  fischer26e_sd.py  joint_report() 4c: the pack retention's vertical case is the landing at 5.14 g, above USAR.561's 4.5 g down; the forward 9 g case stands.
  the suspended mass 61.619 kg differs from pd.MTOW 61.573 by +0.046 kg: every EAS in this file is at pd.MTOW's wing loading and moves +0.04% with it.

==============================================================================
7. REQUIREMENTS THIS FILE ISSUES, AND WHAT IT CLOSES
==============================================================================
  R-SD-REEF       CLOSED by design: 4 stages, 6 cutters, stage 1 at 5.5% of the drag area; every stage <= 4.54 g on the bound at the speed reached. OPEN on test: R-REC-1.
  R-SD-REC-MASS   CLOSED: 7.059 kg, +0.046 kg against layer 1's 7.013 kg row. `mass` composes it.
  R-SD-GIMBAL-LAND CLOSED by decision (A-50, isr.TURRET_RETRACTS): NO retract; the 624 mm bag holds the 144 mm-proud ball 90 mm clear at the bottom of the stroke and 30 mm at rest (worst corner); the turret is qualified (R-ISR-5); the bag holds 5.18 g at 5.0 m/s.
  R-REC-1  drop test for the cross canopy's reefed drag-area law: stage-1 peak <= 2.75 kN at 24.1 m/s EAS, stage areas within 15% of design.
  R-REC-2  the gimbal's shock rating (R-PD-GIMBAL-G) is still quote-only; the bag is designed to 6 g and the mount to 9 g; a rating below 5.1 g re-opens the bag height.
  R-REC-3  airbag drop test: 61.6 kg at 5.0 m/s on the 0.45 x 0.60 x 624 mm bag with the turret deployed; ACCEPTANCE: peak <= 6 g at the turret mount, bag height at the bottom of the stroke >= 194 mm (the ball clear), the flap reseals and the ball stays >= 30 mm clear at rest (cooled), no bottoming, at -40 and +50 C and at the 1,500 m field's sink and pressure on a standard and an ISA+35 day (the bag is sized to all four).
  R-REC-4  deployment sequence: motor braked, prop folded and CONFIRMED (rpm = 0) before the pilot chute launches; the whole sequence <= 0.5 s; a pilot chute into a turning pusher prop is unrecoverable (36 m/s would be needed).
  R-REC-5  the dorsal bay: 18.3 L hand-packed / 11.7 L pressure-packed vs 5.8 L drawn; `loft` gives the bay the full pod section for >= 304 mm behind the root TE (centroid x 2.313 vs pd.X_REC 2.389) and the canopy is pressure-packed to 500 kg/m^3; hand-packed it needs 476 mm of the 599 mm there is (A-31 CLOSED BY LAYOUT).
  R-REC-6  pack retention vertical case = the landing, 5.14 g x 1.5 on 15.39 kg = 1.16 kN down, in addition to layer 2's 9 g forward. `lam`.
  R-REC-7  bag inflation redundancy: blower + ram-air scoop; a no-bag landing is 85 g and is a write-off of the pod.
  R-REC-8  landing wind limit 5.0 m/s at 10 m for a bag-first landing; canopy release at touchdown mandatory above it.
  R-REC-9  upset deployment floor 411 m AGL; nominal deployment 290 m AGL, level, at V_C.
  R-REC-10 the bridle path over the h-tail and between the fins is clear in the deployment test (R-REC-1's drop), at the 8 deg hang and at line stretch.
  R-REC-11 recovery envelope: the adopted bag holds 6 g without bottoming at fields up to 3,511 m (standard day) and 2,449 m at ISA+35 (DA 3,622 m); `ops` holds recovery fields inside it (the hot-high corner, 5.30 m/s sink, is in the sizing set).

  selfcheck: 65 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * ARM_RATIO 0.30, DP_DO 0.70, LINE_RATIO 1.0, LINE_SPACING 0.30 m
      cross-canopy proportions inside the Knacke table 5-2 bands; no canopy has been cut.
  * J_INFL 2, N_FILL 8 reefed / 10 full, REEF_EXP 1.5
      the inflation law and the reefed drag-area law; the last has NO source for a cross canopy (R-REC-1).
  * GAMMA_UPSET 60 deg, T_DETECT 1.0 s, T_SEQ 0.5 s, LS_FACTOR 1.5, CUTTER_STEP 0.5 s, 2 cutters per event
      the deployment sequence as a set of decisions; each is banded or tested (R-REC-4, R-REC-9).
  * textile knock-downs 0.95/0.80/0.95/0.95/0.90/0.95, LEG_SHARE_OPEN 0.75, cord/webbing masses per metre
      Knacke ch. 6 design-factor build-up with stated factors; MIL strengths cited, masses class figures.
  * HANG_NOSE_UP 8 deg, H_CONFLUENCE 1.2 m, RISER_LEN 1.0 m, fitting stations, 4 x M6 per fitting
      the hang geometry as drawn; `loft` places the frames.
  * CD_PILOT 0.60, K_PILOT 4, PILOT_SPRING_V 8 m/s, PACK_DENSITY 320 / 500 (pressure) kg/m^3, bay fractions 1.0 / 0.5
      pilot chute and packing practice from Knacke ch. 6; the drawn bay is layer 1's sketch; the upper-bound bay takes the pod as constant-section to the motor bulkhead (optimistic: it tapers).
  * CONV_TOL_FRAC 2 %
      the re-baseline 2 convergence tolerance on layer 1's snapshot — a decision.
  * BAG 0.45 x 0.60 m, residual 50 mm, pre-fill 500 Pa, C_d 0.60, VENT_FRAC 0.80, constant effective area, T 288 K
      the one-DOF vented bag; a real pillow's footprint grows as it flattens (R-REC-3 tests it).
  * RETRACT_MASS 0.35 kg at 10 mm/s, NOSE_SKID 0.08 kg, CRUSH_NOBAG 30 mm at eta 0.5
      the turret decision's prices and the no-bag landing (A-50: isr adopts no retract; the retract is priced, not flown).
  * bag at rest: the relief flap reseals below its opening pressure and the gas cools to ambient; no fabric leak; ball rest clearance 30 mm
      the rest-height check of the proud ball (A-50); the blower tops the bag up on the ground (R-REC-7).
  * wind: 1/7 power law to 1,000 m, then linear to 2 x V10 (or a stated 15 m/s) at station height
      a decision, not a climatology; `ops`/`env` own the site winds.
  * H margin 25% + 30 m, landing wind rule 1 x sink
      operating rules written as such.
  * SWIVEL 60 g, CUTTER 25 g, RING 4 g, FITTING 40 g, HATCH 120 g, RELEASE 60 g, SEQUENCER 50 g, DBAG 8%, cloth seam factor 1.20
      hardware class figures; nothing weighed.

```
