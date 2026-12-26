<a id="fischer26e-flutter"></a>
<!-- page: /chapters/fischer26e-aeroelasticity.html | slug: fischer26e-aeroelasticity -->

```yaml
id: "F.E-FLUTTER"
title: Fischer 26E — Aeroelasticity, Wing-Box FE and Fatigue
cluster: FISCHER26
source: /chapters/fischer26e-aeroelasticity.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-LAM", "F.7E"]
related: ["F.E-LAM", "F.E-FCS", "F.E-DYN", "F.E-MASS", "F.M-SD"]
influences: ["F.E-FCS", "F.E-SYS", "F.E-MASS", "F.E-LOFT", "F.E-OPS"]
status: reference
trl: 2
```

## Fischer 26E — Aeroelasticity, Wing-Box FE and Fatigue

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-aeroelasticity.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-FLUTTER

*Summary:* A tapered finite-element model of `lam`'s laid wing box, its bending and torsion modes with an honest band, the tip deflection a proof test can be judged against, bending–torsion flutter of the wing and of the horizontal tail on its two booms by a p-k solution with Theodorsen aerodynamics, divergence, aileron reversal, control-surface mass balance, and a Miner-sum fatigue life over the launch, gust and recovery spectra. Computed by `fischer26e_flutter.py`; this page is generated from it. Re-baseline 2: re-run on the 4.70 m² / 6.86 m, 65.1 kg aircraft and on `lam`'s masses, stiffness and wound boom tube, with the servos (`dyn`'s) out of the structure rows.

> **KEY TAKEAWAY:** On the structure `lam` lays, **the tail is the binding case** at **55.1 m/s EAS = 2.29 V_D** against a 1.2 V_D requirement of 28.9 m/s — **met, margin +91%**. The tail's classic pair is the boom-bending heave at **5.04 Hz** (layer 2's 20.9 Hz is the bare tube) and the pitch mode on boom torsion at 9.23 Hz, and the tube's shear modulus decides it: the requirement closes at **G ≥ 4.04 GPa**; the tube `lam` lays has a CLT shear modulus of 7.58 GPa, 1.87× that, and a pultruded UD tube at 3 GPa would be 0.74× — so R-SD-FLUT-1 is met on the predicted G and open until the delivered tube is torsion-tested (R-FLUT-BOOM-G). The wing is far from flutter — first bending **6.79 Hz** (band 6.26–7.33 from the ±45 restraint bound), torsion 55.9 Hz, coalescence at 209 m/s EAS, divergence 290 m/s, reversal 228 m/s. For `fcs`: notch 1 at **6.79 Hz** (width 2.43), notch 2 at **5.04 Hz** (width 1.01), rate-loop crossover below 1.7 Hz — the wing notch is -18% against v1's 8.24 Hz. The proof-test tip deflection at limit load is **108 mm** (accept 83–139), not layer 2's 171 mm caps-only read-back. The wing row this file integrates is 16.07 kg (converged with layer 1's 16.07 kg, -0.00), the tail row 5.80 kg (converged with layer 1's 5.80 kg, +0.00), with 1.172 kg of balance mass inside them and no servos.

### 1. The wing box

The box is `lam`'s laid: caps: 16 UD plies x 30 mm at the root (118.5 mm^2), ply-dropped outboard; E 96.7 GPa; webs: front 5 / rear 3 plies +/-45 twill at the root; G 22.5 GPa (CLT; layer 2's G_WEB 12); box skin: 1+1 ply / 2 mm PMI at the root (0.49 mm of faces a surface), sandwich shell elsewhere; ribs at 600 mm; aileron, balance, hardpoints, adhesive and paint on `lam`'s mass line; skin spanwise modulus band: 9.1-26.5 GPa (+/-45 free .. restrained, CLT; the sandwich does not buckle at ultimate, so no post-buckled bound). The elastic axis is the cell centroid at 35% chord.

| y (m) | c (m) | EI (Nm²) | GJ (Nm²) | m (kg/m) | section CG |
|---:|---:|---:|---:|---:|---:|
| 0.000 | 0.885 | 92,428 | 70,612 | 2.970 | 43.9% |
| 0.571 | 0.818 | 59,822 | 55,235 | 2.623 | 44.8% |
| 1.143 | 0.752 | 37,299 | 42,859 | 2.299 | 45.3% |
| 1.714 | 0.686 | 22,386 | 31,867 | 2.015 | 46.2% |
| 2.285 | 0.619 | 17,266 | 23,481 | 1.905 | 47.0% |
| 2.857 | 0.553 | 12,969 | 16,714 | 1.718 | 46.9% |
| 3.428 | 0.487 | 9,428 | 11,390 | 1.534 | 46.7% |

Root GJ 70,612 Nm² against layer 2's 111,066 Nm² estimate on its rectangular web-thickness cell (0.64×). The section CG runs from 43.9% c at the root to 46.7% c at the tip, against the 35% c elastic axis.

| Wing mass, both wings | kg |
|---|---:|
| caps | 0.939 |
| front web | 0.925 |
| rear web | 0.710 |
| nose skin | 1.535 |
| box skin | 3.732 |
| aft skin | 2.961 |
| ribs | 1.024 |
| LE shell joint | 0.096 |
| TE shell joint | 0.096 |
| adhesive | 0.420 |
| paint | 0.771 |
| aft skin (fixed) | 0.560 |
| aileron skins | 0.742 |
| aileron hinge web + hinges | 0.154 |
| root fitting pads (2) (x2) | 0.536 |
| mast-gimbal pylon hardpoint (x2) | 0.270 |
| aileron end rib, inboard (x2) | 0.024 |
| aileron end rib, outboard (x2) | 0.024 |
| **structure** | **15.520** |
| + aileron balance masses | 0.552 |
| **wing row** | **16.072** |
| layer 1 row at 3.420 kg/m² | 16.073 |

### 2. Modes and the proof-test deflection

Hermite beam elements for bending, linear elements for torsion, consistent mass, 24 elements on the cantilevered semi-span with the mast gimbal (0.60 kg at 1.543 m), the aileron servo and `lam`'s point items lumped; Cholesky reduction and a cyclic Jacobi solver written inline. The FE reproduces the uniform cantilever's closed-form frequencies to better than 1 % (selfcheck).

| Mode | skin restrained (Hz) | skin free (Hz) |
|---|---:|---:|
| bending 1 | 7.33 | 6.26 |
| bending 2 | 34.07 | 28.51 |
| bending 3 | 89.05 | 73.99 |
| torsion 1 | 55.87 | 55.87 |
| torsion 2 | 130.60 | 130.60 |

**f1 bending 6.79 Hz, band 6.26–7.33 Hz**; torsion 55.87 Hz does not see the bound. Tip deflection at limit load on the full box: **108.1 mm** (3.15 % of semi-span), band 91.2–125.1 mm from the skin bound, acceptance 83–139 mm with ±10% on the laminate moduli. Layer 2's 171.4 mm was its 5% sizing target read back on the caps alone: the webs and skins carry 30% of the root EI at the upper bound and 14% at the lower (R-FLUT-PROOF).

### 3. Wing flutter, divergence, reversal

Theodorsen's lift and moment with C(k) by Jones' two-term approximation (valid k < 1), strip theory with the 3-D lift-slope ratio 0.761 on the circulatory terms, p-k determinant iteration on 4 modes (bending 1 7.3 Hz, bending 2 33.9 Hz, torsion 1 61.3 Hz, torsion 2 138.7 Hz coupled in vacuo). Speeds are EAS at sea-level density.

Wing flutter: **208.5 m/s EAS**, 35.2 Hz, k = 0.37; with the skin at its soft bound 207.2 m/s EAS; binary 213.7 m/s EAS. Divergence **290 m/s EAS (12.1 V_D)** with e = 0.10 c. Aileron reversal **228 m/s EAS**; roll effectiveness 0.998 at V_C and 0.996 at V_D.

### 4. The tail on the booms

The boom is `lam`'s wound tube ([45w]1 [0]10 [45w]1, ⌀50 mm, wall 1.44 mm, 1.99 m): 2,619 N/m in bending at its tip and 493 Nm/rad in torsion on G 7.58 GPa. The tail plate (1.068 kg/m, section CG 47.9% c, 85 mm behind the boom axis) is a beam on those two supports with the fins (1.033 kg each with rudder and balance) on its ends.

| Tail-on-booms mode | Hz |
|---|---:|
| symmetric heave on boom bending | 5.04 |
| antisymmetric roll (booms out of phase) | 6.22 |
| tail-plate bending between the booms | 25.78 |
| pitch on boom torsion | 9.23 |
| tail-plate torsion between the booms | 29.99 |

**UPSTREAM FINDING** (`fischer26e_sd.py`, `boom_sizing()['f1']`): the 20.9 Hz layer 2 publishes is the bare tube; loaded, the boom's first bending is 5.04 Hz (0.24×).

p-k on 5 modes (bending 1 5.0, bending 2 6.2, torsion 1 9.7, bending 3 25.8, torsion 2 30.6 Hz in vacuo), strip theory on the tail chord about the boom axis at the tail c/4, dynamic-pressure ratio 0.90:

| V EAS | bending 1 f / ζ | bending 2 f / ζ | torsion 1 f / ζ | bending 3 f / ζ | torsion 2 f / ζ |
|---:|---:|---:|---:|---:|---:|
| 10 | 4.92 / +0.026 | 6.17 / +0.009 | 9.61 / +0.005 | 25.25 / +0.004 | 30.57 / +0.001 |
| 20 | 5.02 / +0.060 | 6.19 / +0.021 | 9.51 / +0.011 | 25.27 / +0.008 | 30.57 / +0.001 |
| 30 | 5.17 / +0.098 | 6.21 / +0.034 | 9.32 / +0.018 | 25.29 / +0.013 | 30.55 / +0.002 |
| 40 | 5.38 / +0.143 | 6.23 / +0.049 | 8.99 / +0.023 | 25.33 / +0.018 | 30.54 / +0.003 |
| 50 | 5.67 / +0.202 | 6.25 / +0.064 | 8.50 / +0.017 | 25.36 / +0.023 | 30.51 / +0.004 |
| 60 | 5.94 / +0.297 | 6.26 / +0.079 | 7.92 / -0.030 | 25.40 / +0.029 | 30.49 / +0.005 |

Tail flutter: **55.1 m/s EAS**, 8.19 Hz — 2.29 V_D against 1.2 V_D (28.9 m/s): met, margin +91%.

| tube G (GPa) | pitch mode (Hz) | V_flutter EAS | verdict |
|---:|---:|---:|---|
| 3 | 5.81 | 19.6 (0.81 V_D) | **FAILED** |
| 5 | 7.50 | 36.7 (1.53 V_D) | met |
| 10 | 10.61 | 69.5 (2.89 V_D) | met |
| 20 | 15.00 | 115.4 (4.79 V_D) | met |

The requirement closes at **G ≥ 4.04 GPa**; the tube `lam` lays has a CLT shear modulus of 7.58 GPa, 1.87× that, and a pultruded UD tube at 3 GPa would be 0.74× — so R-SD-FLUT-1 is met on the predicted G and open until the delivered tube is torsion-tested (R-FLUT-BOOM-G).

### 5. Control-surface balance and convergence

Full static balance about every hinge on a 100 mm horn: **276 g per aileron**, 290 g on the elevator, 165 g per rudder — 1.172 kg in all (R-FLUT-AIL-BAL); the masses are `lam`'s laminate's static moments, this file's own integration agrees (27.5 vs 27.6 g m per aileron).

RE-BASELINE 2 CONVERGENCE (tolerance ±5%, `lam`'s first-article weighing band):

| Row | this file (kg) | `lam` (kg) | layer 1 (kg) | vs layer 1 | |
|---|---:|---:|---:|---:|---|
| wing incl. ailerons and balance | 16.072 | 16.073 | 16.073 | -0.0% | CONVERGED |
| tail booms + empennage | 5.799 | 5.799 | 5.799 | +0.0% | CONVERGED |

The v1 rows carried all five servos (0.900 kg) that `dyn` owns; they are now only in the modal models as point masses.

### 6. Fatigue

One sortie: a launch at the shoe load 3,757 N (layer 2's ultimate / 1.5), 1.59 h at V_C in a Press–Steiner gust spectrum (Hoblit ch. 3, parameters **ASSUMED**), a canopy opening reefed to 3 g and an airbag landing at 3 g. Laminate S-N σ_max/σ_ult = 1 − 0.07 log₁₀N (**ASSUMED**); bolts to EN 1993-1-9 detail 100, m = 5, γ_Mf 1.35. Miner's rule over 1,000 sorties:

| Point | stress per cycle | D per 1,000 | life (sorties) | |
|---|---|---:|---:|---|
| wing root cap | 28.1 MPa/g | 2.7e-07 | 3.7e+09 | met |
| wing root bolts (4 × M8) | 8.3 MPa/g range | 1.7e-06 | 5.9e+08 | met |
| boom root | 5.5 MPa per m/s gust | 5.0e-08 | 2.0e+10 | met |
| catapult shoe bolts | 18.7 MPa per launch | 0.0e+00 | unbounded | met |
| shoe bearing on the keel | 59 MPa per launch | 1.6e-07 | 6.2e+09 | met |
| pack retention | 0.30 of its ultimate | 9.3e-08 | 1.1e+10 | met |

### 7. GVT, the notch, requirements

| GVT mode (R-FLUT-GVT-1) | predicted (Hz) | accept (Hz) |
|---|---:|---:|
| wing first bending | 6.79 | 6.26–7.33 |
| wing second bending | 34.07 | 28.51–34.07 |
| wing first torsion | 55.87 | 50.28–61.45 |
| tail heave on the booms | 5.04 | 4.54–5.55 |
| tail roll on the booms | 6.22 | 5.60–6.84 |
| tail pitch on boom torsion | 9.23 | 8.31–10.16 |

A tail pitch frequency below 6.75 Hz means the tube is below 4.04 GPa and the aircraft does not fly. **R-FLUT-BOOM-G**: tube shear modulus ≥ 4.04 GPa by a torsion test on the delivered tube (103.5 Nm on a 1 m sample). **R-FLUT-NOTCH** for `fcs`: notch 1 at 6.79 Hz, width 2.43 Hz (wing bending); notch 2 at 5.04 Hz, width 1.01 Hz (tail heave); tail pitch 9.23 Hz; rate-loop crossover below 1.7 Hz. **R-FLUT-PROOF**: first-article proof to limit load, tip 83–139 mm, set < 1 mm. **R-FLUT-FIN**, **R-FLUT-WHIRL**, **R-FLUT-FAT-1/2** stay open, each with its acceptance in the listing.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3: AEROELASTICITY, WING-BOX FE AND FATIGUE (`flutter`)
==============================================================================

==============================================================================
1. THE WING BOX — members, EI(y), GJ(y), m(y), section CG (per semi-span)
==============================================================================
  THE BOX `lam` LAYS (re-baseline 2; SOURCE fischer26e_lam): cell 15%-55% chord on the contour, elastic axis 35% c (cell centroid)
  caps: 16 UD plies x 30 mm at the root (118.5 mm^2), ply-dropped outboard; E 96.7 GPa
  webs: front 5 / rear 3 plies +/-45 twill at the root; G 22.5 GPa (CLT; layer 2's G_WEB 12)
  box skin: 1+1 ply / 2 mm PMI at the root (0.49 mm of faces a surface), sandwich shell elsewhere; ribs at 600 mm; aileron, balance, hardpoints, adhesive and paint on `lam`'s mass line
  skin spanwise modulus band: 9.1-26.5 GPa (+/-45 free .. restrained, CLT; the sandwich does not buckle at ultimate, so no post-buckled bound)

     y m    c m   h mm   EI Nm^2   caps   skin   GJ Nm^2  m kg/m  x_cg/c     I_ea
   0.000  0.885  106.5    92,428    70%    28%    70,612   2.970   0.439   0.2007
   0.571  0.818   98.5    59,822    64%    35%    55,235   2.623   0.448   0.1574
   1.143  0.752   90.5    37,299    55%    43%    42,859   2.299   0.453   0.1197
   1.714  0.686   82.5    22,386    44%    55%    31,867   2.015   0.462   0.0902
   2.285  0.619   74.6    17,266    46%    52%    23,481   1.905   0.470   0.0716
   2.857  0.553   66.6    12,969    49%    49%    16,714   1.718   0.469   0.0514
   3.428  0.487   58.6     9,428    52%    46%    11,390   1.534   0.467   0.0354
  (EI at the restrained bound.) Root GJ 70,612 Nm^2 against layer 2's 111,066 Nm^2 (its rectangular cell, web-thickness skins, G_WEB) -> 0.64x
  section CG 43.9% c at root, 46.7% c at tip — aft of the 35% c elastic axis: the classic flutter geometry

  WING MASS, BOTTOM-UP (both wings; no servos — `dyn` owns them, A-4)
    caps                                       0.939 kg
    front web                                  0.925 kg
    rear web                                   0.710 kg
    nose skin                                  1.535 kg
    box skin                                   3.732 kg
    aft skin                                   2.961 kg
    ribs                                       1.024 kg
    LE shell joint                             0.096 kg
    TE shell joint                             0.096 kg
    adhesive                                   0.420 kg
    paint                                      0.771 kg
    aft skin (fixed)                           0.560 kg
    aileron skins                              0.742 kg
    aileron hinge web + hinges                 0.154 kg
    root fitting pads (2) (x2)                 0.536 kg
    mast-gimbal pylon hardpoint (x2)           0.270 kg
    aileron end rib, inboard (x2)              0.024 kg
    aileron end rib, outboard (x2)             0.024 kg
    structure                                 15.520 kg
    aileron balance masses (2)                 0.552 kg
    WING ROW                                  16.072 kg = 3.420 kg/m^2
    `lam`'s row 16.073 kg: this file's integration of its line -0.01%
    (layer 2's spar alone: 2.25 kg; the second web, the shell and the ribs are the rest)

==============================================================================
2. WING MODES — cantilevered semi-span, Hermite/linear FE, Jacobi eigen-solver
==============================================================================
  24 elements, 48 bending DOF, 24 torsion DOF; mast gimbal 0.60 kg at y 1.543 m and the aileron servo 0.180 kg (`dyn`'s) at y 2.777 m lumped, with lam's 5 point items
  mode                  skin restrained   skin free           band Hz   gen. mass (unit tip)
  bending 1                     7.33        6.26           6.3-7.3   1.528 kg
  bending 2                    34.07       28.51         28.5-34.1   1.328 kg
  bending 3                    89.05       73.99         74.0-89.0   0.904 kg
  torsion 1                    55.87       55.87         55.9-55.9   0.1024 kg m^2
  torsion 2                   130.60      130.60       130.6-130.6   0.0748 kg m^2
  f1 bending PUBLISHED 6.79 Hz, band 6.26-7.33 Hz from the skin-restraint bound alone;
  torsion does not see the bound (GJ is the box skin in shear, whose G is the +/-45 laminate's own).
  f_torsion / f_bending = 8.23 — a well-separated pair; the ratio is what sets the flutter margin.

  TIP DEFLECTION AT LIMIT LOAD ON THE FULL BOX — the proof-test prediction
  n = 4.50 g, layer 2's Schrenk moment, EI = caps + webs + skins:
    skin restrained            91.2 mm = 2.66% of semi-span
    skin free                 125.1 mm = 3.65%
    PREDICTION                108.1 mm  (mid-band)
    first-article acceptance band 83-139 mm (skin bound x laminate modulus +/-10%, ASSUMED scatter)
    layer 2 reads back 171.4 mm (5%) on caps alone: the skins and webs carry 30% of the root EI at the
    upper bound and 14% at the lower, which is the whole gap; the cap was sized to the target without them.
    R-FLUT-PROOF: static proof to limit load on the first article; tip deflection inside 83-139 mm,
    permanent set < 1 mm on unload, no audible ply failure. Outside the band, the box as built is not the
    laminate `lam` lays: re-run this file on the measured stiffness.

==============================================================================
3. WING FLUTTER — Theodorsen (Jones' C(k)), strip theory, p-k determinant iteration
==============================================================================
  modes in the model: bending 1 7.3 Hz, bending 2 33.9 Hz, torsion 1 61.3 Hz, torsion 2 138.7 Hz (coupled in vacuo through the section CG offset)
  elastic axis 35% c (a = -0.30), AC 25% c, 3-D slope ratio 0.761 on the circulatory terms; rho = sea level, speeds EAS
    V EAS     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta
     20.0     6.98  +0.092    31.44  +0.019    59.10  +0.016   132.87  +0.008
     40.0     7.15  +0.217    31.55  +0.039    58.63  +0.032   132.69  +0.017
     60.0     7.17  +0.366    31.71  +0.060    57.82  +0.049   132.38  +0.025
     80.0     6.95  +0.535    31.92  +0.083    56.64  +0.066   131.96  +0.034
    100.0     6.29  +0.728    32.16  +0.108    55.00  +0.085   131.40  +0.043
    120.0     5.09  +0.907    32.42  +0.135    52.80  +0.105   130.71  +0.052
    140.0     5.37  +0.953    32.69  +0.166    49.85  +0.126   129.89  +0.061
    160.0     6.61  +0.962    32.95  +0.203    45.80  +0.141   128.92  +0.070
    180.0     7.73  +0.971    32.67  +0.254    40.61  +0.120   127.80  +0.080
    200.0     8.12  +0.980    32.06  +0.278    36.60  +0.043   126.51  +0.090
    207.5     8.13  +0.983    32.16  +0.284    35.33  +0.005   125.99  +0.093
    210.0     8.12  +0.984    32.22  +0.286    34.94  -0.008   125.81  +0.095
    220.0     8.05  +0.987    32.44  +0.299    33.62  -0.066   125.06  +0.100
    240.0     7.88  +0.991    32.77  +0.333    31.68  -0.177   123.41  +0.110
  FLUTTER at 208.5 m/s EAS, 35.2 Hz, in the torsion 1 branch, k_ref 0.37 (inside Jones' k < 1 band)
  = 8.66 V_D against the 1.2 V_D requirement (28.9 m/s) -> MET, margin +622%
  with the skin free (soft bound): 207.2 m/s EAS at 34.7 Hz
  binary (bending 1 + torsion 1 only): 213.7 m/s EAS at 32.9 Hz, k 0.34
  the wing is NOT the binding case: a 8.2:1 torsion/bending ratio on a closed carbon cell puts its coalescence at 208.5 m/s EAS (8.66 V_D).
  Validity: strip theory on AR 10, incompressible (M < 0.1), rho constant with V (EAS).

  DIVERGENCE AND AILERON REVERSAL (static torsion on the same FE)
  divergence q 51,670 Pa -> 290 m/s EAS = 12.1 V_D (e = 0.10 c) -> MET
  layer 2's strip estimate on its stiffer cell was 400 m/s (e = 0.10 MAC, root GJ everywhere)
  aileron: Cl_delta 2.83/rad, Cm_delta(c/4) -0.480/rad (thin-airfoil x layer 2's tau 0.45 against theory 0.61)
  reversal q 31,735 Pa -> 228 m/s EAS = 9.5 V_D; roll effectiveness 0.998 at V_C, 0.996 at V_D (`dyn`'s roll rates lose 0.4% at V_D)

==============================================================================
4. THE TAIL ON THE BOOMS — the binding case (R-SD-BOOM, R-SD-FLUT-1)
==============================================================================
  boom: `lam`'s 50 mm tube, [45w]1 [0]10 [45w]1, wall 1.44 mm, I 64,677 mm^4, L 1.99 m, 0.666 kg bare
    bending stiffness at the tip 3EI/L^3 = 2,619 N/m per boom (E 106.1 GPa)
    torsional stiffness GJ/L = 492.9 Nm/rad per boom on G 7.58 GPa — the wound laminate's CLT value (lam), NOT yet measured (R-LAM-10)
    band swept below: 3-5 GPa a pultruded UD tube (matrix-dominated) .. 20 GPa a +/-45 filament-wound one
  tail plate: c 0.373 m on the boom axis at 25% c; EI 2,140 Nm^2, GJ 3,630 Nm^2 (lam),
    1.068 kg/m, section CG 47.9% c (85 mm aft of the boom axis — the elevator), I 0.0185 kg m^2/m
  fins: 0.632 kg + rudder 0.237 kg + balance 0.165 kg each, CG +65 mm aft and 349 mm above the boom axis; boom tip-equivalent mass 0.202 kg (incl. the tail post); elevator balance 0.290 kg at the centre

  TAIL-GROUP MASS, BOTTOM-UP (no servos — `dyn` owns them, A-5)
    h-tail + elevator (between the booms)                  1.793 kg
    fins + rudders (2)                                     1.737 kg
    booms (2), roll-wrapped prepreg                        1.332 kg
    boom sockets (2 bonded QI sleeves)                     0.178 kg
    tail posts (2)                                         0.089 kg
    boom paint                                             0.050 kg
    balance masses (elevator, 2 rudders)                   0.619 kg
    TAIL ROW                                               5.799 kg vs layer 1 'tail booms + empennage' 5.799 kg -> +0.000 kg

  MODES OF THE TAIL ON ITS BOOMS (beam on two elastic supports, the fins on the ends)
    symmetric heave (both booms bend)                  5.04 Hz
    antisymmetric roll (booms out of phase)            6.22 Hz
    tail-plate first bending between the booms        25.78 Hz
    pitch on boom torsion                              9.23 Hz
    tail-plate torsion between the booms              29.99 Hz
  UPSTREAM FINDING (fischer26e_sd.py, boom_sizing()['f1']): the 20.9 Hz layer 2 publishes is the BARE
  tube. With the tail, fins and servos on its end the boom's first bending is 5.04 Hz — 0.24x — and it sits
  1.83x below the pitch mode on boom torsion: the classic flutter pair, 4.2 Hz apart.

  p-k on 5 modes (bending 1 5.0, bending 2 6.2, torsion 1 9.7, bending 3 25.8, torsion 2 30.6 Hz in vacuo), strip theory on the tail chord, a = -0.50, q ratio 0.90:
    V EAS     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta
     10.0     4.92  +0.026     6.17  +0.009     9.61  +0.005    25.25  +0.004    30.57  +0.001
     20.0     5.02  +0.060     6.19  +0.021     9.51  +0.011    25.27  +0.008    30.57  +0.001
     30.0     5.17  +0.098     6.21  +0.034     9.32  +0.018    25.29  +0.013    30.55  +0.002
     40.0     5.38  +0.143     6.23  +0.049     8.99  +0.023    25.33  +0.018    30.54  +0.003
     50.0     5.67  +0.202     6.25  +0.064     8.50  +0.017    25.36  +0.023    30.51  +0.004
     55.0     5.83  +0.243     6.25  +0.071     8.19  +0.000    25.38  +0.026    30.50  +0.004
     60.0     5.94  +0.297     6.26  +0.079     7.92  -0.030    25.40  +0.029    30.49  +0.005
  FLUTTER at 55.1 m/s EAS, 8.19 Hz, torsion 1 branch (pitch on boom torsion coalescing with heave on boom bending), k 0.17
  = 2.29 V_D against 1.2 V_D = 28.9 m/s -> MET, margin +91%; 3.31 V_C, 2.54 V_Cmax
  THE TAIL IS THE BINDING CASE, as layer 2 suspected: the wing's flutter speed is 3.8x higher.

  SENSITIVITY TO THE ONE NUMBER NOBODY HAS MEASURED — the tube's shear modulus
    G GPa  pitch Hz   V_f EAS  V_f/V_D  f_f Hz   verdict
        3      5.81      19.6     0.81    5.99   FAILED
        5      7.50      36.7     1.53    7.02   met
       10     10.61      69.5     2.89    9.15   met
       20     15.00     115.4     4.79   12.21   met
  the requirement closes at G >= 4.04 GPa on this tube (bracketed): R-FLUT-BOOM-G below.
  The tube's CLT 7.58 GPa is 1.87x that; the low end of a pultruded tube's band (3 GPa) is 0.74x.
  R-SD-FLUT-1 therefore stands MET on the predicted G and OPEN on the fact: the tube's G decides it, and nobody has measured it (margin x1.87 on G).
  the pitch frequency scales as sqrt(G); the flutter speed roughly as the pitch/heave separation.
  Alternatives to a stiffer tube, each a `loft`/`lam` decision: a torsion-stiff tail spar that
  ties the two boom ends (the pitch mode then loads the booms in DIFFERENTIAL bending, k = 3,693 Nm/rad, 4x the torsion), a larger tube, or a V-brace.
  Not modelled and written as requirements: fin/rudder lateral modes on the booms, the
  antisymmetric tail-roll + plate-torsion pair beyond what the 5-mode model holds, whirl flutter.

==============================================================================
5. CONTROL-SURFACE MASS BALANCE — the substantiation for surface flutter
==============================================================================
  ailerons: 0.474 kg each (`lam`'s laminate), static moment 27.6 g m about the hinge (this file's own integration of the section: 27.5 g m)
    100 % static balance on a 100 mm horn: 276 g per aileron, 552 g total (R-FLUT-AIL-BAL)
  elevator: 0.494 kg, balance 290 g on a 100 mm horn
  rudders: 0.237 kg each, balance 165 g each
  total balance mass 1.172 kg — inside the wing and tail rows; it is real mass,
  and it is cheaper than the analysis that might remove it. The balance masses are in the modal
  models too (ailerons at mid aileron span, elevator at the centre, rudders on the fins).
  R-FLUT-AIL-ROT: aileron and elevator rotation modes (servo powered, linkage as built) at least 1.5x the
  first bending of the carrying surface: ailerons >= 11.0 Hz, elevator >= 38.7 Hz (ASSUMED criterion, measured at GVT).

==============================================================================
RE-BASELINE 2 CONVERGENCE — the rows this file integrates, against `lam` and layer 1
==============================================================================
  this file now flutters the structure `lam` lays (its section, mass line, tails and tube);
  servos are OUT of the rows (`dyn` owns them; v1 counted all five a second time — 0.900 kg at today's pd.SERVO_MASS — A-4/A-5).
  tolerance +/-5% (lam's first-article weighing band)
  row                             flutter      lam       pd   vs lam    vs pd  verdict
  wing (incl. ailerons, bal.)      16.072   16.073   16.073   -0.01%    -0.0%  CONVERGED (vs pd)
  tail booms + empennage            5.799    5.799    5.799   -0.00%    +0.0%  CONVERGED (vs pd)
  what the re-run moves (v1 figures CITED from the cross-audit):
    wing f1 bending 6.79 Hz (band 6.26-7.33) against v1's 8.24: -18% — the notch `fcs` centres moves with it
    tail-on-booms flutter 55.1 m/s EAS against v1's 31.5 on the assumed tube; requirement 28.9 m/s
    tube G 7.58 GPa on a 1.44 mm wall ([45w]1 [0]10 [45w]1); the requirement closes at 4.04 GPa

==============================================================================
6. FATIGUE — Miner's rule over 1,000 sorties (R-SD-SHOE-1)
==============================================================================
  one sortie: 1 launch at the shoe load 3,757 N (= layer 2's ultimate / 1.5), 1.59 h at V_C in the gust
  spectrum, 1 canopy opening reefed to 3.0 g (ASSUMED), 1 airbag landing at 3.0 g on the airframe (ASSUMED)
  gust exceedances, Press-Steiner form (Hoblit ch. 3), parameters ASSUMED: N0 0.5 Hz, P1 1 b1 1.0 m/s, P2 1e-03 b2 3.5 m/s
    2,873 gust cycles per sortie above 0.25 m/s; exceedances of 2 m/s: 390.1, 5 m/s: 20.0, 10 m/s: 0.3, 15 m/s: 0.0
    the 15.24 m/s design gust is exceeded 37.58 times in 1,000 sorties on this curve
  S-N: laminate sigma_max/sigma_ult = 1 - 0.07 log10(N) (ASSUMED, wet-laid carbon); bolts EN 1993-1-9 category 100, m 5, gamma_Mf 1.35

  point                                   stress per cycle  D per 1,000  life, sorties   verdict
  wing root cap (lam's)             28.1 MPa/g, 127 at limit     2.72e-07        3.7e+09   MET
  wing root bolts, 4 x M8 double shear       8.3 MPa/g range     1.69e-06        5.9e+08   MET
  boom root (gust + trim on the tail)  5.5 MPa per m/s gust     4.96e-08        2.0e+10   MET
  catapult shoe bolts, 4 x M8          18.7 MPa per launch     0.00e+00      unbounded   MET
  shoe bearing on the keel laminate      59 MPa per launch     1.61e-07        6.2e+09   MET
  pack retention (if sized to the crash case)  0.30 of its ultimate     9.27e-08        1.1e+10   MET
  the wing is a stiffness structure: its cap sees 32% of its design stress at LIMIT
  load and the gust spectrum is a small fraction of that. The boom is strength-driven (91% of allowable at ultimate)
  and is the fatigue item to watch; the shoe and pack loads are low-stress, high-count (every life > 100x the target).
  R-FLUT-FAT-1: `lam` coupons at R = 0.1 to 1e6 cycles on the wet-laid laminate; if the slope is worse than
  0.07/decade the boom life above is re-run. R-FLUT-FAT-2: the shoe fitting is inspected for bearing
  elongation every 100 launches until 500 launches have been logged on one airframe.

==============================================================================
7. GVT, THE NOTCH, AND THE REQUIREMENTS THIS FILE ISSUES
==============================================================================
  R-FLUT-GVT-1  ground vibration test before first flight, aircraft on soft supports (rigid-body
                modes < 1/3 of the lowest elastic mode), surfaces balanced, servos powered. Acceptance:
                  wing first bending (sym.)          6.79 Hz predicted, accept   6.26-  7.33 Hz
                  wing second bending               34.07 Hz predicted, accept  28.51- 34.07 Hz
                  wing first torsion                55.87 Hz predicted, accept  50.28- 61.45 Hz
                  tail heave on the booms            5.04 Hz predicted, accept   4.54-  5.55 Hz
                  tail roll on the booms             6.22 Hz predicted, accept   5.60-  6.84 Hz
                  tail pitch on boom torsion         9.23 Hz predicted, accept   8.31- 10.16 Hz
                a tail pitch frequency below 6.75 Hz means the tube is below 4.04 GPa and the aircraft does not fly.
  R-FLUT-BOOM-G the boom tube shear modulus shall be >= 4.04 GPa, measured by a torsion test on the delivered tube
                (1 m sample, torque 103.5 Nm = 20 MPa shear, twist by dial gauge, G = T L / (J theta));
                a pultruded UD tube at 3-5 GPa does not reliably pass; a +/-45 wound tube at 20 GPa passes; the tube `lam` lays (7.58 GPa CLT) passes by x1.87.
  R-FLUT-1      V_flutter >= 28.9 m/s EAS on the as-measured GVT modes, re-run in this file with the
                measured frequencies substituted; on the numbers here the binding case (tail) is 55.1 m/s EAS (2.29 V_D) -> MET.
  R-FLUT-NOTCH  for `fcs`: notch 1 centred 6.79 Hz, width 2.43 Hz (wing bending, the
                skin band plus GVT tolerance); notch 2 centred 5.04 Hz, width 1.01 Hz (tail heave on the booms — the
                mode the pod's pitch gyro sees first). Both re-centred on the GVT result. Rate-loop crossover
                shall sit below 1.7 Hz (a third of the first structural mode).
  R-FLUT-PROOF  first-article static proof to limit load: tip 83-139 mm, set < 1 mm, no acoustic emission events above the noise.
  R-FLUT-AIL-BAL every surface 100 % statically balanced about its hinge (1.172 kg total); checked on the bench with the horn fitted.
  R-FLUT-AIL-ROT surface rotation modes >= 1.5x the carrying surface's first bending, at GVT.
  R-FLUT-FIN    fin lateral bending on the boom and fin torsion with the rudder are not in the model: GVT
                measures them, and the rudder is balanced (165 g each) until they are.
  R-FLUT-WHIRL  the pusher's whirl-flutter is not assessed: `prop` supplies the propeller polar moment and
                the motor mount's pitch/yaw stiffness before first flight above V_C.
  R-FLUT-SKIN   CLOSED on analysis: the modes run on `lam`'s laid box (1+1 ply / 2 mm PMI skin); any
                change to `lam`'s schedule re-runs this file (it imports it).

  selfcheck: 80 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * the wing box, its mass line, the tails and the boom tube are `lam`'s (imported, re-baseline 2)
      every GJ, mode and flutter speed moves with lam's schedule; lam's own assumptions list covers the laminate.
  * skin band = +/-45 free .. restrained (CLT, lam); E_SCATTER 10%
      the restraint bound and the coupon scatter that make the f1 band and the proof-test band.
  * tube G 7.58 GPa is lam's CLT prediction, band swept 3-20 GPa
      the boom tube's shear modulus — the number that decides R-SD-FLUT-1 — is predicted, not measured (R-FLUT-BOOM-G).
  * tail c/4 on the boom axis (the reference axis), fin c/4 on the post, fin CG at 40% c_vt; servos (`dyn`'s) lumped at the surfaces for the modes
      where the tail and fins sit on the booms; `loft` draws it.
  * box depth 0.86 t_max (layer 2), cell 15%-55% c, EA at the cell centroid
      section-geometry proportions of the SD7062 box; the EA position is the single biggest lever on divergence.
  * L_HORN 100 mm (brief), rotation-mode factor 1.5
      the balance criterion that substitutes for a T-function analysis.
  * Theodorsen by Jones' approximation, strip theory with the 3-D slope ratio, EAS with sea-level rho
      valid for k < 1 and AR >= 6; the flutter k is printed. No unsteady tip correction, no compressibility (M < 0.1).
  * K_SN_LAMINATE 0.07/decade; gust N0 0.5 Hz, P1 1, b1 1.0, P2 1e-03, b2 3.5; reefed opening 3 g; landing 3 g
      the S-N and the spectra; the bolt curve is EN 1993-1-9 and is not assumed.
  * GVT_TOL 10%, torsion-test shear 20 MPa
      acceptance tolerances written into the requirements.

==============================================================================
STATUS OF THE LAYER-2 REQUIREMENTS THIS FILE CLOSES
==============================================================================
  R-SD-FLUT-1  computed: wing 209 m/s EAS, tail 55.1 m/s EAS against 28.9 -> MET on G_TUBE 7.58 GPa; OPEN until R-FLUT-BOOM-G is measured.
  R-SD-BOOM    the loaded boom mode is 5.04 Hz, not 20.9; GVT acceptance written (R-FLUT-GVT-1).
  R-SD-SHOE-1  launch spectrum integrated: the shortest shoe/pack-retention life is 6.2e+09 sorties against 1,000 -> MET.
  R-SD-GVT-1   the modes and their acceptance bands are in section 7; the notch for `fcs` is published.
  tip deflection prediction 108 mm (83-139) replaces layer 2's 171 mm read-back.
  for `fcs`/`sys`: NOTCH_WING_HZ 6.79 (bw 2.43), NOTCH_TAIL_HZ 5.04 (bw 1.01), NOTCH_TAIL_PITCH_HZ 9.23 Hz.

```
