# BRIEF — module `flutter` : the frozen wing and tail at the new V_D, the nose, fatigue

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Wing
* `flutter26e.wing_modes()` and `wing_flutter_model()` are the frozen wing's: the pods are
  the same point masses at the same station (`sd.Y_PYLON`, `sd.M_PYLON`). Re-run the flutter
  determinant sweep against the 26E-LE's requirement `sd.V_FLUT_REQ` (1.2 x the new V_D)
  and publish V_flutter, the margin and the band. If the parent binds V_D internally, your
  wrapper passes `sd.V_D` (PARENT-API FINDING). Divergence and reversal at the new q.
* Tip deflection at the 26E-LE's LIMIT load on the full box (`sd.N_LIMIT_POS` on the
  governing EW case `sd.WING_GOV`) — the proof-test prediction for `mfg`'s ATP, with the
  first-article band.
* Masts-removed fit: the parent did not check it (sd's UPSTREAM finding); check its modes
  (no pod point mass) and its flutter speed.

## 2. Tail on the booms
* Same tail, same booms, new V_D and the new tail load (`sd.P_TAIL_ULT_LE`): re-run
  `tail_flutter_model` against the new requirement. The nose mass change does not touch the
  tail; say so with the number.

## 3. Fatigue
* The shoe path spectrum at `sd.P_SHOE_ULT_LE`, the NEW forward-tray launch path
  (`sd.P_TRAY_LAUNCH`, R-SD-LE-6) on a stated S-N for the hanger laminate and bolts, the
  gust spectrum at the new V_C and `ops`-class sortie count (`pd.FLEET`): Miner life in
  sorties for cap, root bolt, shoe, tray hangers.

## 4. Requirements and the notch
R-FLUT-LE-n: GVT bands; `F1_BAND` (first wing bending with band) and the tail-on-booms
mode for `fcs`.

## selfcheck()
With the 26E's V_D and loads the wrapper reproduces `flutter26e`'s V_flutter and tip
deflection; a stiffer wing flutters faster; eigenvalues real positive; Miner monotone.
