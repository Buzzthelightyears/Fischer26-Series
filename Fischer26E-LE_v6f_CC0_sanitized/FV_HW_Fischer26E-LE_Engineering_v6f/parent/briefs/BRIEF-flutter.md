# BRIEF — module `flutter` : aeroelasticity, box FE, fatigue

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes R-SD-FLUT-1 and R-SD-BOOM, and provides the ONE tip-deflection prediction the
proof test needs (layer 2's 5% figure is a sizing target read back, not a prediction).

## 1. Wing structural model
* A tapered finite-element beam of the wing box: sd.spar_size() caps, sd's web, and a
  skin whose thickness `lam` will set — until it does, carry a stated +/-45 skin at
  sd.MIN_PLY_WET x a stated ply count and mark it. Bending EI(y), torsional GJ(y) by
  Bredt on the closed box, mass per unit length from a bottom-up distribution
  (caps, web, skin, ribs, aileron, the mast gimbal at pd.Y_MAST_GIMBAL).
* First three bending and first two torsion modes with a stated eigen-solver (write
  Jacobi or QR inline). Publish f1 bending WITH A BAND from the named uncertainties
  (skin restraint bound: a +/-45 skin's spanwise modulus is bounded, not single-valued).
* Tip deflection at limit load on the FULL box (caps + web + skin) — the proof-test
  prediction — with a first-article acceptance band from the named sensitivities.
  Compare with sd.tip_deflection() and explain the gap mechanically.

## 2. Flutter, divergence, reversal
* Binary bending–torsion flutter (Theodorsen or a stated quasi-steady approximation
  with the validity band stated) — p-k or a determinant sweep in V; V_flutter EAS vs
  1.2 V_D. Elastic-axis and CG positions from your section model. Aileron with a
  stated mass balance: publish the balance mass needed for a 100 mm horn.
* THE TAIL ON THE BOOMS: sd.boom_sizing() gives a 50 mm tube at ~30 Hz per boom; the
  horizontal tail spans the two booms. Model the tail-on-booms as a beam on two
  elastic supports with the tail's own torsion: is this the binding flutter case, as
  layer 2 suspects? Compute it.
* Divergence and aileron reversal speeds.

## 3. Fatigue
* The catapult shoe load passes through the pack retention every launch
  (R-SD-SHOE-1): a spectrum of N launches at sd.joint_report()['P_shoe']/SF_ULT plus a
  gust spectrum (a stated exceedance curve) at cruise; Miner sum for a 1,000-sortie
  life on a stated S-N for wet-laid carbon and for the A4-70 bolts. Publish the life.

## 4. Requirements
* GVT: which modes, acceptance bands. The notch centre frequency and width for `fcs`.

## selfcheck()
The FE reproduces a uniform cantilever's closed-form frequency to 1% when fed uniform
properties; a stiffer wing flutters faster; the eigenvalues are real and positive;
Miner's sum is monotone in N.
