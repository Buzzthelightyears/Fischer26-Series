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

*Source page:* `/chapters/fischer26e-aeroelasticity.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-FLUTTER

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* A tapered finite-element model of `lam`'s laid wing box, its bending and torsion modes with an honest band, the tip deflection a proof test can be judged against, bending–torsion flutter of the wing and of the horizontal tail on its two booms by a p-k solution with Theodorsen aerodynamics, divergence, aileron reversal, control-surface mass balance, and a Miner-sum fatigue life over the launch, gust and recovery spectra. Computed by `fischer26e_flutter.py`; this page is generated from it. Re-baseline 2: re-run on the 4.45 m² / 6.67 m, 61.6 kg aircraft and on `lam`'s masses, stiffness and wound boom tube, with the servos (`dyn`'s) out of the structure rows.

> **KEY TAKEAWAY:** On the structure `lam` lays, **the tail is the binding case** at **58.3 m/s EAS = 2.42 V_D** against a 1.2 V_D requirement of 28.9 m/s — **met, margin +102%**. The tail's classic pair is the boom-bending heave at **5.39 Hz** (layer 2's 22.0 Hz is the bare tube) and the pitch mode on boom torsion at 9.89 Hz, and the tube's shear modulus decides it: the requirement closes at **G ≥ 3.86 GPa**; the tube `lam` lays has a CLT shear modulus of 7.58 GPa, 1.96× that, and a pultruded UD tube at 3 GPa would be 0.78× — so R-SD-FLUT-1 is met on the predicted G and open until the delivered tube is torsion-tested (R-FLUT-BOOM-G). The wing is far from flutter — first bending **6.96 Hz** (band 6.41–7.51 from the ±45 restraint bound), torsion 57.3 Hz, coalescence at 211 m/s EAS, divergence 294 m/s, reversal 231 m/s. For `fcs`: notch 1 at **6.96 Hz** (width 2.48), notch 2 at **5.39 Hz** (width 1.08), rate-loop crossover below 1.8 Hz — the wing notch is -16% against v1's 8.24 Hz. The proof-test tip deflection at limit load is **104 mm** (accept 80–134), not layer 2's 167 mm caps-only read-back. The wing row this file integrates is 15.25 kg (converged with layer 1's 15.25 kg, +0.00), the tail row 5.53 kg (converged with layer 1's 5.52 kg, +0.00), with 1.080 kg of balance mass inside them and no servos.

### 1. The wing box

The box is `lam`'s laid: caps: 15 UD plies x 30 mm at the root (111.1 mm^2), ply-dropped outboard; E 96.7 GPa; webs: front 5 / rear 3 plies +/-45 twill at the root; G 22.5 GPa (CLT; layer 2's G_WEB 12); box skin: 1+1 ply / 2 mm PMI at the root (0.49 mm of faces a surface), sandwich shell elsewhere; ribs at 600 mm; aileron, balance, hardpoints, adhesive and paint on `lam`'s mass line; skin spanwise modulus band: 9.1-26.5 GPa (+/-45 free .. restrained, CLT; the sandwich does not buckle at ultimate, so no post-buckled bound). The elastic axis is the cell centroid at 35% chord.

| y (m) | c (m) | EI (Nm²) | GJ (Nm²) | m (kg/m) | section CG |
|---:|---:|---:|---:|---:|---:|
| 0.000 | 0.861 | 82,966 | 65,054 | 2.883 | 44.0% |
| 0.556 | 0.796 | 52,799 | 50,887 | 2.543 | 44.9% |
| 1.112 | 0.732 | 32,110 | 39,485 | 2.225 | 45.4% |
| 1.668 | 0.667 | 20,873 | 29,358 | 1.967 | 46.2% |
| 2.224 | 0.603 | 16,110 | 21,633 | 1.862 | 47.0% |
| 2.780 | 0.538 | 12,110 | 15,398 | 1.680 | 46.8% |
| 3.335 | 0.473 | 8,811 | 10,493 | 1.500 | 46.7% |

Root GJ 65,054 Nm² against layer 2's 102,323 Nm² estimate on its rectangular web-thickness cell (0.64×). The section CG runs from 44.0% c at the root to 46.7% c at the tip, against the 35% c elastic axis.

| Wing mass, both wings | kg |
|---|---:|
| caps | 0.887 |
| front web | 0.866 |
| rear web | 0.678 |
| nose skin | 1.454 |
| box skin | 3.533 |
| aft skin | 2.803 |
| ribs | 0.973 |
| LE shell joint | 0.094 |
| TE shell joint | 0.094 |
| adhesive | 0.408 |
| paint | 0.730 |
| aft skin (fixed) | 0.531 |
| aileron skins | 0.703 |
| aileron hinge web + hinges | 0.147 |
| root fitting pads (2) (x2) | 0.536 |
| mast-gimbal pylon hardpoint (x2) | 0.258 |
| aileron end rib, inboard (x2) | 0.023 |
| aileron end rib, outboard (x2) | 0.023 |
| **structure** | **14.740** |
| + aileron balance masses | 0.509 |
| **wing row** | **15.249** |
| layer 1 row at 3.427 kg/m² | 15.249 |

### 2. Modes and the proof-test deflection

Hermite beam elements for bending, linear elements for torsion, consistent mass, 24 elements on the cantilevered semi-span with the mast gimbal (0.60 kg at 1.501 m), the aileron servo and `lam`'s point items lumped; Cholesky reduction and a cyclic Jacobi solver written inline. The FE reproduces the uniform cantilever's closed-form frequencies to better than 1 % (selfcheck).

| Mode | skin restrained (Hz) | skin free (Hz) |
|---|---:|---:|
| bending 1 | 7.51 | 6.41 |
| bending 2 | 34.84 | 29.18 |
| bending 3 | 91.39 | 76.00 |
| torsion 1 | 57.28 | 57.28 |
| torsion 2 | 133.82 | 133.82 |

**f1 bending 6.96 Hz, band 6.41–7.51 Hz**; torsion 57.28 Hz does not see the bound. Tip deflection at limit load on the full box: **104.0 mm** (3.12 % of semi-span), band 87.6–120.4 mm from the skin bound, acceptance 80–134 mm with ±10% on the laminate moduli. Layer 2's 166.8 mm was its 5% sizing target read back on the caps alone: the webs and skins carry 30% of the root EI at the upper bound and 14% at the lower (R-FLUT-PROOF).

### 3. Wing flutter, divergence, reversal

Theodorsen's lift and moment with C(k) by Jones' two-term approximation (valid k < 1), strip theory with the 3-D lift-slope ratio 0.761 on the circulatory terms, p-k determinant iteration on 4 modes (bending 1 7.5 Hz, bending 2 34.7 Hz, torsion 1 62.8 Hz, torsion 2 142.1 Hz coupled in vacuo). Speeds are EAS at sea-level density.

Wing flutter: **210.6 m/s EAS**, 36.0 Hz, k = 0.37; with the skin at its soft bound 209.4 m/s EAS; binary 215.9 m/s EAS. Divergence **294 m/s EAS (12.2 V_D)** with e = 0.10 c. Aileron reversal **231 m/s EAS**; roll effectiveness 0.998 at V_C and 0.996 at V_D.

### 4. The tail on the booms

The boom is `lam`'s wound tube ([45w]1 [0]10 [45w]1, ⌀50 mm, wall 1.44 mm, 1.94 m): 2,837 N/m in bending at its tip and 506 Nm/rad in torsion on G 7.58 GPa. The tail plate (1.043 kg/m, section CG 47.8% c, 83 mm behind the boom axis) is a beam on those two supports with the fins (0.977 kg each with rudder and balance) on its ends.

| Tail-on-booms mode | Hz |
|---|---:|
| symmetric heave on boom bending | 5.39 |
| antisymmetric roll (booms out of phase) | 6.64 |
| tail-plate bending between the booms | 26.67 |
| pitch on boom torsion | 9.89 |
| tail-plate torsion between the booms | 30.97 |

**UPSTREAM FINDING** (`fischer26e_sd.py`, `boom_sizing()['f1']`): the 22.0 Hz layer 2 publishes is the bare tube; loaded, the boom's first bending is 5.39 Hz (0.24×).

p-k on 5 modes (bending 1 5.3, bending 2 6.6, torsion 1 10.3, bending 3 26.7, torsion 2 31.6 Hz in vacuo), strip theory on the tail chord about the boom axis at the tail c/4, dynamic-pressure ratio 0.90:

| V EAS | bending 1 f / ζ | bending 2 f / ζ | torsion 1 f / ζ | bending 3 f / ζ | torsion 2 f / ζ |
|---:|---:|---:|---:|---:|---:|
| 10 | 5.25 / +0.025 | 6.59 / +0.008 | 10.29 / +0.005 | 26.13 / +0.004 | 31.58 / +0.001 |
| 20 | 5.35 / +0.056 | 6.61 / +0.019 | 10.20 / +0.010 | 26.15 / +0.008 | 31.57 / +0.001 |
| 30 | 5.49 / +0.091 | 6.63 / +0.032 | 10.02 / +0.017 | 26.18 / +0.012 | 31.56 / +0.002 |
| 40 | 5.69 / +0.132 | 6.65 / +0.045 | 9.72 / +0.022 | 26.21 / +0.017 | 31.54 / +0.003 |
| 50 | 5.97 / +0.182 | 6.67 / +0.059 | 9.26 / +0.021 | 26.25 / +0.022 | 31.52 / +0.004 |
| 60 | 6.29 / +0.259 | 6.69 / +0.073 | 8.65 / -0.008 | 26.28 / +0.028 | 31.49 / +0.005 |

Tail flutter: **58.3 m/s EAS**, 8.75 Hz — 2.42 V_D against 1.2 V_D (28.9 m/s): met, margin +102%.

| tube G (GPa) | pitch mode (Hz) | V_flutter EAS | verdict |
|---:|---:|---:|---|
| 3 | 6.22 | 20.8 (0.86 V_D) | **FAILED** |
| 5 | 8.04 | 38.9 (1.62 V_D) | met |
| 10 | 11.36 | 73.5 (3.06 V_D) | met |
| 20 | 16.06 | 122.3 (5.08 V_D) | met |

The requirement closes at **G ≥ 3.86 GPa**; the tube `lam` lays has a CLT shear modulus of 7.58 GPa, 1.96× that, and a pultruded UD tube at 3 GPa would be 0.78× — so R-SD-FLUT-1 is met on the predicted G and open until the delivered tube is torsion-tested (R-FLUT-BOOM-G).

### 5. Control-surface balance and convergence

Full static balance about every hinge on a 100 mm horn: **254 g per aileron**, 267 g on the elevator, 152 g per rudder — 1.080 kg in all (R-FLUT-AIL-BAL); the masses are `lam`'s laminate's static moments, this file's own integration agrees (25.4 vs 25.4 g m per aileron).

RE-BASELINE 2 CONVERGENCE (tolerance ±5%, `lam`'s first-article weighing band):

| Row | this file (kg) | `lam` (kg) | layer 1 (kg) | vs layer 1 | |
|---|---:|---:|---:|---:|---|
| wing incl. ailerons and balance | 15.249 | 15.249 | 15.249 | +0.0% | CONVERGED |
| tail booms + empennage | 5.527 | 5.527 | 5.525 | +0.0% | CONVERGED |

The v1 rows carried all five servos (0.850 kg) that `dyn` owns; they are now only in the modal models as point masses.

### 6. Fatigue

One sortie: a launch at the shoe load 3,554 N (layer 2's ultimate / 1.5), 1.60 h at V_C in a Press–Steiner gust spectrum (Hoblit ch. 3, parameters **ASSUMED**), a canopy opening reefed to 3 g and an airbag landing at 3 g. Laminate S-N σ_max/σ_ult = 1 − 0.07 log₁₀N (**ASSUMED**); bolts to EN 1993-1-9 detail 100, m = 5, γ_Mf 1.35. Miner's rule over 1,000 sorties:

| Point | stress per cycle | D per 1,000 | life (sorties) | |
|---|---|---:|---:|---|
| wing root cap | 28.3 MPa/g | 2.8e-07 | 3.5e+09 | met |
| wing root bolts (4 × M8) | 7.8 MPa/g range | 1.1e-06 | 8.8e+08 | met |
| boom root | 5.1 MPa per m/s gust | 4.2e-08 | 2.4e+10 | met |
| catapult shoe bolts | 17.7 MPa per launch | 0.0e+00 | unbounded | met |
| shoe bearing on the keel | 56 MPa per launch | 9.2e-08 | 1.1e+10 | met |
| pack retention | 0.30 of its ultimate | 9.2e-08 | 1.1e+10 | met |

### 7. GVT, the notch, requirements

| GVT mode (R-FLUT-GVT-1) | predicted (Hz) | accept (Hz) |
|---|---:|---:|
| wing first bending | 6.96 | 6.41–7.51 |
| wing second bending | 34.84 | 29.18–34.84 |
| wing first torsion | 57.28 | 51.56–63.01 |
| tail heave on the booms | 5.39 | 4.85–5.92 |
| tail roll on the booms | 6.64 | 5.98–7.31 |
| tail pitch on boom torsion | 9.89 | 8.90–10.88 |

A tail pitch frequency below 7.06 Hz means the tube is below 3.86 GPa and the aircraft does not fly. **R-FLUT-BOOM-G**: tube shear modulus ≥ 3.86 GPa by a torsion test on the delivered tube (103.5 Nm on a 1 m sample). **R-FLUT-NOTCH** for `fcs`: notch 1 at 6.96 Hz, width 2.48 Hz (wing bending); notch 2 at 5.39 Hz, width 1.08 Hz (tail heave); tail pitch 9.89 Hz; rate-loop crossover below 1.8 Hz. **R-FLUT-PROOF**: first-article proof to limit load, tip 80–134 mm, set < 1 mm. **R-FLUT-FIN**, **R-FLUT-WHIRL**, **R-FLUT-FAT-1/2** stay open, each with its acceptance in the listing.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3: AEROELASTICITY, WING-BOX FE AND FATIGUE (`flutter`)
==============================================================================

==============================================================================
1. THE WING BOX — members, EI(y), GJ(y), m(y), section CG (per semi-span)
==============================================================================
  THE BOX `lam` LAYS (re-baseline 2; SOURCE fischer26e_lam): cell 15%-55% chord on the contour, elastic axis 35% c (cell centroid)
  caps: 15 UD plies x 30 mm at the root (111.1 mm^2), ply-dropped outboard; E 96.7 GPa
  webs: front 5 / rear 3 plies +/-45 twill at the root; G 22.5 GPa (CLT; layer 2's G_WEB 12)
  box skin: 1+1 ply / 2 mm PMI at the root (0.49 mm of faces a surface), sandwich shell elsewhere; ribs at 600 mm; aileron, balance, hardpoints, adhesive and paint on `lam`'s mass line
  skin spanwise modulus band: 9.1-26.5 GPa (+/-45 free .. restrained, CLT; the sandwich does not buckle at ultimate, so no post-buckled bound)

     y m    c m   h mm   EI Nm^2   caps   skin   GJ Nm^2  m kg/m  x_cg/c     I_ea
   0.000  0.861  103.6    82,966    70%    29%    65,054   2.883   0.440   0.1852
   0.556  0.796   95.9    52,799    62%    36%    50,887   2.543   0.449   0.1453
   1.112  0.732   88.1    32,110    52%    46%    39,485   2.225   0.454   0.1105
   1.668  0.667   80.3    20,873    44%    54%    29,358   1.967   0.462   0.0833
   2.224  0.603   72.5    16,110    47%    52%    21,633   1.862   0.470   0.0662
   2.780  0.538   64.8    12,110    50%    49%    15,398   1.680   0.468   0.0475
   3.335  0.473   57.0     8,811    53%    46%    10,493   1.500   0.467   0.0327
  (EI at the restrained bound.) Root GJ 65,054 Nm^2 against layer 2's 102,323 Nm^2 (its rectangular cell, web-thickness skins, G_WEB) -> 0.64x
  section CG 44.0% c at root, 46.7% c at tip — aft of the 35% c elastic axis: the classic flutter geometry

  WING MASS, BOTTOM-UP (both wings; no servos — `dyn` owns them, A-4)
    caps                                       0.887 kg
    front web                                  0.866 kg
    rear web                                   0.678 kg
    nose skin                                  1.454 kg
    box skin                                   3.533 kg
    aft skin                                   2.803 kg
    ribs                                       0.973 kg
    LE shell joint                             0.094 kg
    TE shell joint                             0.094 kg
    adhesive                                   0.408 kg
    paint                                      0.730 kg
    aft skin (fixed)                           0.531 kg
    aileron skins                              0.703 kg
    aileron hinge web + hinges                 0.147 kg
    root fitting pads (2) (x2)                 0.536 kg
    mast-gimbal pylon hardpoint (x2)           0.258 kg
    aileron end rib, inboard (x2)              0.023 kg
    aileron end rib, outboard (x2)             0.023 kg
    structure                                 14.740 kg
    aileron balance masses (2)                 0.509 kg
    WING ROW                                  15.249 kg = 3.427 kg/m^2
    `lam`'s row 15.249 kg: this file's integration of its line -0.00%
    (layer 2's spar alone: 2.11 kg; the second web, the shell and the ribs are the rest)

==============================================================================
2. WING MODES — cantilevered semi-span, Hermite/linear FE, Jacobi eigen-solver
==============================================================================
  24 elements, 48 bending DOF, 24 torsion DOF; mast gimbal 0.60 kg at y 1.501 m and the aileron servo 0.170 kg (`dyn`'s) at y 2.702 m lumped, with lam's 5 point items
  mode                  skin restrained   skin free           band Hz   gen. mass (unit tip)
  bending 1                     7.51        6.41           6.4-7.5   1.455 kg
  bending 2                    34.84       29.18         29.2-34.8   1.275 kg
  bending 3                    91.39       76.00         76.0-91.4   0.860 kg
  torsion 1                    57.28       57.28         57.3-57.3   0.0922 kg m^2
  torsion 2                   133.82      133.82       133.8-133.8   0.0667 kg m^2
  f1 bending PUBLISHED 6.96 Hz, band 6.41-7.51 Hz from the skin-restraint bound alone;
  torsion does not see the bound (GJ is the box skin in shear, whose G is the +/-45 laminate's own).
  f_torsion / f_bending = 8.23 — a well-separated pair; the ratio is what sets the flutter margin.

  TIP DEFLECTION AT LIMIT LOAD ON THE FULL BOX — the proof-test prediction
  n = 4.54 g, layer 2's Schrenk moment, EI = caps + webs + skins:
    skin restrained            87.6 mm = 2.63% of semi-span
    skin free                 120.4 mm = 3.61%
    PREDICTION                104.0 mm  (mid-band)
    first-article acceptance band 80-134 mm (skin bound x laminate modulus +/-10%, ASSUMED scatter)
    layer 2 reads back 166.8 mm (5%) on caps alone: the skins and webs carry 30% of the root EI at the
    upper bound and 14% at the lower, which is the whole gap; the cap was sized to the target without them.
    R-FLUT-PROOF: static proof to limit load on the first article; tip deflection inside 80-134 mm,
    permanent set < 1 mm on unload, no audible ply failure. Outside the band, the box as built is not the
    laminate `lam` lays: re-run this file on the measured stiffness.

==============================================================================
3. WING FLUTTER — Theodorsen (Jones' C(k)), strip theory, p-k determinant iteration
==============================================================================
  modes in the model: bending 1 7.5 Hz, bending 2 34.7 Hz, torsion 1 62.8 Hz, torsion 2 142.1 Hz (coupled in vacuo through the section CG offset)
  elastic axis 35% c (a = -0.30), AC 25% c, 3-D slope ratio 0.761 on the circulatory terms; rho = sea level, speeds EAS
    V EAS     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta
     20.0     7.16  +0.090    32.23  +0.018    60.55  +0.015   136.29  +0.008
     40.0     7.34  +0.212    32.34  +0.038    60.08  +0.031   136.11  +0.016
     60.0     7.37  +0.357    32.50  +0.058    59.28  +0.048   135.80  +0.025
     80.0     7.16  +0.521    32.71  +0.080    58.09  +0.065   135.38  +0.033
    100.0     6.56  +0.709    32.95  +0.105    56.46  +0.084   134.82  +0.042
    120.0     5.33  +0.894    33.21  +0.131    54.27  +0.103   134.13  +0.050
    140.0     5.39  +0.951    33.49  +0.161    51.35  +0.124   133.31  +0.059
    160.0     6.61  +0.961    33.77  +0.196    47.35  +0.140   132.34  +0.068
    180.0     7.80  +0.969    33.63  +0.244    42.07  +0.126   131.21  +0.078
    200.0     8.29  +0.979    32.90  +0.273    37.82  +0.052   129.93  +0.087
    210.0     8.31  +0.983    33.01  +0.280    36.07  +0.003   129.23  +0.092
    212.5     8.30  +0.984    33.06  +0.282    35.68  -0.010   129.04  +0.093
    220.0     8.25  +0.986    33.23  +0.291    34.64  -0.053   128.48  +0.097
    240.0     8.08  +0.991    33.59  +0.323    32.58  -0.165   126.83  +0.107
  FLUTTER at 210.6 m/s EAS, 36.0 Hz, in the torsion 1 branch, k_ref 0.37 (inside Jones' k < 1 band)
  = 8.76 V_D against the 1.2 V_D requirement (28.9 m/s) -> MET, margin +630%
  with the skin free (soft bound): 209.4 m/s EAS at 35.5 Hz
  binary (bending 1 + torsion 1 only): 215.9 m/s EAS at 33.7 Hz, k 0.34
  the wing is NOT the binding case: a 8.2:1 torsion/bending ratio on a closed carbon cell puts its coalescence at 210.6 m/s EAS (8.76 V_D).
  Validity: strip theory on AR 10, incompressible (M < 0.1), rho constant with V (EAS).

  DIVERGENCE AND AILERON REVERSAL (static torsion on the same FE)
  divergence q 53,008 Pa -> 294 m/s EAS = 12.2 V_D (e = 0.10 c) -> MET
  layer 2's strip estimate on its stiffer cell was 406 m/s (e = 0.10 MAC, root GJ everywhere)
  aileron: Cl_delta 2.83/rad, Cm_delta(c/4) -0.480/rad (thin-airfoil x layer 2's tau 0.45 against theory 0.61)
  reversal q 32,558 Pa -> 231 m/s EAS = 9.6 V_D; roll effectiveness 0.998 at V_C, 0.996 at V_D (`dyn`'s roll rates lose 0.4% at V_D)

==============================================================================
4. THE TAIL ON THE BOOMS — the binding case (R-SD-BOOM, R-SD-FLUT-1)
==============================================================================
  boom: `lam`'s 50 mm tube, [45w]1 [0]10 [45w]1, wall 1.44 mm, I 64,677 mm^4, L 1.94 m, 0.648 kg bare
    bending stiffness at the tip 3EI/L^3 = 2,837 N/m per boom (E 106.1 GPa)
    torsional stiffness GJ/L = 506.2 Nm/rad per boom on G 7.58 GPa — the wound laminate's CLT value (lam), NOT yet measured (R-LAM-10)
    band swept below: 3-5 GPa a pultruded UD tube (matrix-dominated) .. 20 GPa a +/-45 filament-wound one
  tail plate: c 0.363 m on the boom axis at 25% c; EI 1,991 Nm^2, GJ 3,344 Nm^2 (lam),
    1.043 kg/m, section CG 47.8% c (83 mm aft of the boom axis — the elevator), I 0.0171 kg m^2/m
  fins: 0.601 kg + rudder 0.225 kg + balance 0.152 kg each, CG +64 mm aft and 340 mm above the boom axis; boom tip-equivalent mass 0.195 kg (incl. the tail post); elevator balance 0.267 kg at the centre

  TAIL-GROUP MASS, BOTTOM-UP (no servos — `dyn` owns them, A-5)
    h-tail + elevator (between the booms)                  1.704 kg
    fins + rudders (2)                                     1.651 kg
    booms (2), roll-wrapped prepreg                        1.297 kg
    boom sockets (2 bonded QI sleeves)                     0.171 kg
    tail posts (2)                                         0.085 kg
    boom paint                                             0.049 kg
    balance masses (elevator, 2 rudders)                   0.571 kg
    TAIL ROW                                               5.527 kg vs layer 1 'tail booms + empennage' 5.525 kg -> +0.003 kg

  MODES OF THE TAIL ON ITS BOOMS (beam on two elastic supports, the fins on the ends)
    symmetric heave (both booms bend)                  5.39 Hz
    antisymmetric roll (booms out of phase)            6.64 Hz
    tail-plate first bending between the booms        26.67 Hz
    pitch on boom torsion                              9.89 Hz
    tail-plate torsion between the booms              30.97 Hz
  UPSTREAM FINDING (fischer26e_sd.py, boom_sizing()['f1']): the 22.0 Hz layer 2 publishes is the BARE
  tube. With the tail, fins and servos on its end the boom's first bending is 5.39 Hz — 0.24x — and it sits
  1.84x below the pitch mode on boom torsion: the classic flutter pair, 4.5 Hz apart.

  p-k on 5 modes (bending 1 5.3, bending 2 6.6, torsion 1 10.3, bending 3 26.7, torsion 2 31.6 Hz in vacuo), strip theory on the tail chord, a = -0.50, q ratio 0.90:
    V EAS     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta
     10.0     5.25  +0.025     6.59  +0.008    10.29  +0.005    26.13  +0.004    31.58  +0.001
     20.0     5.35  +0.056     6.61  +0.019    10.20  +0.010    26.15  +0.008    31.57  +0.001
     30.0     5.49  +0.091     6.63  +0.032    10.02  +0.017    26.18  +0.012    31.56  +0.002
     40.0     5.69  +0.132     6.65  +0.045     9.72  +0.022    26.21  +0.017    31.54  +0.003
     50.0     5.97  +0.182     6.67  +0.059     9.26  +0.021    26.25  +0.022    31.52  +0.004
     58.0     6.24  +0.241     6.68  +0.070     8.77  +0.001    26.28  +0.027    31.49  +0.005
     60.0     6.29  +0.259     6.69  +0.073     8.65  -0.008    26.28  +0.028    31.49  +0.005
  FLUTTER at 58.3 m/s EAS, 8.75 Hz, torsion 1 branch (pitch on boom torsion coalescing with heave on boom bending), k 0.17
  = 2.42 V_D against 1.2 V_D = 28.9 m/s -> MET, margin +102%; 3.50 V_C, 2.69 V_Cmax
  THE TAIL IS THE BINDING CASE, as layer 2 suspected: the wing's flutter speed is 3.6x higher.

  SENSITIVITY TO THE ONE NUMBER NOBODY HAS MEASURED — the tube's shear modulus
    G GPa  pitch Hz   V_f EAS  V_f/V_D  f_f Hz   verdict
        3      6.22      20.8     0.86    6.40   FAILED
        5      8.04      38.9     1.62    7.50   met
       10     11.36      73.5     3.06    9.78   met
       20     16.06     122.3     5.08   13.03   met
  the requirement closes at G >= 3.86 GPa on this tube (bracketed): R-FLUT-BOOM-G below.
  The tube's CLT 7.58 GPa is 1.96x that; the low end of a pultruded tube's band (3 GPa) is 0.78x.
  R-SD-FLUT-1 therefore stands MET on the predicted G and OPEN on the fact: the tube's G decides it, and nobody has measured it (margin x1.96 on G).
  the pitch frequency scales as sqrt(G); the flutter speed roughly as the pitch/heave separation.
  Alternatives to a stiffer tube, each a `loft`/`lam` decision: a torsion-stiff tail spar that
  ties the two boom ends (the pitch mode then loads the booms in DIFFERENTIAL bending, k = 3,787 Nm/rad, 4x the torsion), a larger tube, or a V-brace.
  Not modelled and written as requirements: fin/rudder lateral modes on the booms, the
  antisymmetric tail-roll + plate-torsion pair beyond what the 5-mode model holds, whirl flutter.

==============================================================================
5. CONTROL-SURFACE MASS BALANCE — the substantiation for surface flutter
==============================================================================
  ailerons: 0.449 kg each (`lam`'s laminate), static moment 25.4 g m about the hinge (this file's own integration of the section: 25.4 g m)
    100 % static balance on a 100 mm horn: 254 g per aileron, 509 g total (R-FLUT-AIL-BAL)
  elevator: 0.469 kg, balance 267 g on a 100 mm horn
  rudders: 0.225 kg each, balance 152 g each
  total balance mass 1.080 kg — inside the wing and tail rows; it is real mass,
  and it is cheaper than the analysis that might remove it. The balance masses are in the modal
  models too (ailerons at mid aileron span, elevator at the centre, rudders on the fins).
  R-FLUT-AIL-ROT: aileron and elevator rotation modes (servo powered, linkage as built) at least 1.5x the
  first bending of the carrying surface: ailerons >= 11.3 Hz, elevator >= 40.0 Hz (ASSUMED criterion, measured at GVT).

==============================================================================
RE-BASELINE 2 CONVERGENCE — the rows this file integrates, against `lam` and layer 1
==============================================================================
  this file now flutters the structure `lam` lays (its section, mass line, tails and tube);
  servos are OUT of the rows (`dyn` owns them; v1 counted all five a second time — 0.850 kg at today's pd.SERVO_MASS — A-4/A-5).
  tolerance +/-5% (lam's first-article weighing band)
  row                             flutter      lam       pd   vs lam    vs pd  verdict
  wing (incl. ailerons, bal.)      15.249   15.249   15.249   -0.00%    +0.0%  CONVERGED (vs pd)
  tail booms + empennage            5.527    5.527    5.525   +0.00%    +0.0%  CONVERGED (vs pd)
  what the re-run moves (v1 figures CITED from the cross-audit):
    wing f1 bending 6.96 Hz (band 6.41-7.51) against v1's 8.24: -16% — the notch `fcs` centres moves with it
    tail-on-booms flutter 58.3 m/s EAS against v1's 31.5 on the assumed tube; requirement 28.9 m/s
    tube G 7.58 GPa on a 1.44 mm wall ([45w]1 [0]10 [45w]1); the requirement closes at 3.86 GPa

==============================================================================
6. FATIGUE — Miner's rule over 1,000 sorties (R-SD-SHOE-1)
==============================================================================
  one sortie: 1 launch at the shoe load 3,554 N (= layer 2's ultimate / 1.5), 1.60 h at V_C in the gust
  spectrum, 1 canopy opening reefed to 3.0 g (ASSUMED), 1 airbag landing at 3.0 g on the airframe (ASSUMED)
  gust exceedances, Press-Steiner form (Hoblit ch. 3), parameters ASSUMED: N0 0.5 Hz, P1 1 b1 1.0 m/s, P2 1e-03 b2 3.5 m/s
    2,887 gust cycles per sortie above 0.25 m/s; exceedances of 2 m/s: 391.9, 5 m/s: 20.1, 10 m/s: 0.3, 15 m/s: 0.0
    the 15.24 m/s design gust is exceeded 37.76 times in 1,000 sorties on this curve
  S-N: laminate sigma_max/sigma_ult = 1 - 0.07 log10(N) (ASSUMED, wet-laid carbon); bolts EN 1993-1-9 category 100, m 5, gamma_Mf 1.35

  point                                   stress per cycle  D per 1,000  life, sorties   verdict
  wing root cap (lam's)             28.3 MPa/g, 129 at limit     2.83e-07        3.5e+09   MET
  wing root bolts, 4 x M8 double shear       7.8 MPa/g range     1.13e-06        8.8e+08   MET
  boom root (gust + trim on the tail)  5.1 MPa per m/s gust     4.19e-08        2.4e+10   MET
  catapult shoe bolts, 4 x M8          17.7 MPa per launch     0.00e+00      unbounded   MET
  shoe bearing on the keel laminate      56 MPa per launch     9.17e-08        1.1e+10   MET
  pack retention (if sized to the crash case)  0.30 of its ultimate     9.21e-08        1.1e+10   MET
  the wing is a stiffness structure: its cap sees 32% of its design stress at LIMIT
  load and the gust spectrum is a small fraction of that. The boom is strength-driven (84% of allowable at ultimate)
  and is the fatigue item to watch; the shoe and pack loads are low-stress, high-count (every life > 100x the target).
  R-FLUT-FAT-1: `lam` coupons at R = 0.1 to 1e6 cycles on the wet-laid laminate; if the slope is worse than
  0.07/decade the boom life above is re-run. R-FLUT-FAT-2: the shoe fitting is inspected for bearing
  elongation every 100 launches until 500 launches have been logged on one airframe.

==============================================================================
7. GVT, THE NOTCH, AND THE REQUIREMENTS THIS FILE ISSUES
==============================================================================
  R-FLUT-GVT-1  ground vibration test before first flight, aircraft on soft supports (rigid-body
                modes < 1/3 of the lowest elastic mode), surfaces balanced, servos powered. Acceptance:
                  wing first bending (sym.)          6.96 Hz predicted, accept   6.41-  7.51 Hz
                  wing second bending               34.84 Hz predicted, accept  29.18- 34.84 Hz
                  wing first torsion                57.28 Hz predicted, accept  51.56- 63.01 Hz
                  tail heave on the booms            5.39 Hz predicted, accept   4.85-  5.92 Hz
                  tail roll on the booms             6.64 Hz predicted, accept   5.98-  7.31 Hz
                  tail pitch on boom torsion         9.89 Hz predicted, accept   8.90- 10.88 Hz
                a tail pitch frequency below 7.06 Hz means the tube is below 3.86 GPa and the aircraft does not fly.
  R-FLUT-BOOM-G the boom tube shear modulus shall be >= 3.86 GPa, measured by a torsion test on the delivered tube
                (1 m sample, torque 103.5 Nm = 20 MPa shear, twist by dial gauge, G = T L / (J theta));
                a pultruded UD tube at 3-5 GPa does not reliably pass; a +/-45 wound tube at 20 GPa passes; the tube `lam` lays (7.58 GPa CLT) passes by x1.96.
  R-FLUT-1      V_flutter >= 28.9 m/s EAS on the as-measured GVT modes, re-run in this file with the
                measured frequencies substituted; on the numbers here the binding case (tail) is 58.3 m/s EAS (2.42 V_D) -> MET.
  R-FLUT-NOTCH  for `fcs`: notch 1 centred 6.96 Hz, width 2.48 Hz (wing bending, the
                skin band plus GVT tolerance); notch 2 centred 5.39 Hz, width 1.08 Hz (tail heave on the booms — the
                mode the pod's pitch gyro sees first). Both re-centred on the GVT result. Rate-loop crossover
                shall sit below 1.8 Hz (a third of the first structural mode).
  R-FLUT-PROOF  first-article static proof to limit load: tip 80-134 mm, set < 1 mm, no acoustic emission events above the noise.
  R-FLUT-AIL-BAL every surface 100 % statically balanced about its hinge (1.080 kg total); checked on the bench with the horn fitted.
  R-FLUT-AIL-ROT surface rotation modes >= 1.5x the carrying surface's first bending, at GVT.
  R-FLUT-FIN    fin lateral bending on the boom and fin torsion with the rudder are not in the model: GVT
                measures them, and the rudder is balanced (152 g each) until they are.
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
  R-SD-FLUT-1  computed: wing 211 m/s EAS, tail 58.3 m/s EAS against 28.9 -> MET on G_TUBE 7.58 GPa; OPEN until R-FLUT-BOOM-G is measured.
  R-SD-BOOM    the loaded boom mode is 5.39 Hz, not 22.0; GVT acceptance written (R-FLUT-GVT-1).
  R-SD-SHOE-1  launch spectrum integrated: the shortest shoe/pack-retention life is 1.1e+10 sorties against 1,000 -> MET.
  R-SD-GVT-1   the modes and their acceptance bands are in section 7; the notch for `fcs` is published.
  tip deflection prediction 104 mm (80-134) replaces layer 2's 167 mm read-back.
  for `fcs`/`sys`: NOTCH_WING_HZ 6.96 (bw 2.48), NOTCH_TAIL_HZ 5.39 (bw 1.08), NOTCH_TAIL_PITCH_HZ 9.89 Hz.

```
