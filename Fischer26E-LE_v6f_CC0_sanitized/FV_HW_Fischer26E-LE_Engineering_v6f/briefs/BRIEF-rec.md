# BRIEF — module `rec` : canopy, reefing, airbag, ground line at the EW-fit mass, no proud ball

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Canopy and reefing at `pd.MTOW`
* `rec26e`'s cross canopy and finite-mass opening at the EW-fit mass and the NEW V_D
  (`sd.V_D`), V_C (`sd.V_CRUISE`), 1.1 V_S1: canopy area (`sd.S_CANOPY` is layer 2's
  linear-in-mass figure; converge your own with the recovery mass fixed point), the reefing
  ratio so stage 1 <= `sd.N_LIMIT_POS`, stages, cutters. The recovery-mass fixed point at
  the EW fit vs the 26E's; the delta against layer 1's row 'recovery system' (which carries
  the 26E's REC fraction at the EW-fit mass).
* Deployment floor from an upset at the new V_D and from cruise at 1,000 m AGL — the
  station is 2,200 m lower than the 26E's: the minimum safe deployment altitude vs the
  station altitude, in metres and seconds.

## 2. Airbag and the ground line
* `rec26e`'s adopted bag re-sized with NO proud ball (`sd.TURRET_PROUD` = 0, `sd.H_CONTACT_LE`):
  stroke at `sd.PACK_G_LAND`, bag height, inflator, vent; the pack landing loads
  `sd.P_MAIN_PACK_LAND_ULT`, `sd.P_FWD_TRAY_LAND_ULT`.
* The belly as the lowest point: `sd.ROLL_STRIKE_POD_LE` vs `ROLL_STRIKE_TIP_LE`; the
  rolled-touchdown probability at a stated wind/roll distribution → the pylon-fuse release
  rate per landing (R-SD-LE-3) and the STOW rule for the gimbals before deployment
  (R-SD-LE-11): `STOW_RULE` (time before deployment, the el/az stow position, the interlock
  line `pay` carries).

## 3. Drift and the footprint
Descent from 1,000 m AGL at the sink speed; drift under the parent's wind profile; the
footprint radius vs wind; 5 km behind the FLOT: does the footprint stay behind it?

## 4. DELTA AGAINST THE 26E
Canopy area, recovery mass, opening shock, bag stroke/height, descent time, footprint.

## Round 2 note
Ground line uses `loft`'s belly (-0.1166 m): pod strike 5.39 deg, tip 6.70 deg (not 7.11); strike
probability 0.2731 (pod) / 0.1939 (tip), one fuse release per about 3.7 landings; mast clearances
re-based. The bag does NOT keep a down-pointed mast off the ground: the stow must clear the stroke.

## Round 4 note
`rec` converges on its own fixed point (6.915 kg at 61.295 kg). `mass` re-converges the recovery at
the adopted 3-string mass, 62.688 kg: 6.963 kg (26E-600-1 to 612-1 re-sized at the LE mass in `mfg`).

## selfcheck()
Canopy area linear in mass; reefed <= full-open; finite-mass < infinite-mass; fixed point
reproduces itself; at the 26E's mass and V_D your calls reproduce `rec26e`'s canopy.
