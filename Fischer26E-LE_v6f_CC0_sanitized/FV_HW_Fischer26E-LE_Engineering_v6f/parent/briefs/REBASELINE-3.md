# REVISION 3 — closing the live cross-audit items (2026-09-29)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Read `26E-CROSS-AUDIT.md` (revision 2) for the item you are given, `briefs/REBASELINE-2.md`
for how the package got here, and `LAYER3-SPEC.md` for the house rules (all still apply:
compute don't assert, state failures, never tune an input to pass, UPSTREAM FINDING for
layer 1–2 defects, stdlib, deterministic, selfcheck, page generator interpolates).

## Operator decisions in layer 1 for revision 3 (fischer26e_pd.py, already made)

* **Endurance margin:** the pack is sized for `pd.T_ONSTATION_DESIGN` = 1.5 h × 1.05; the
  requirement `pd.T_ONSTATION_REQ` stays 1.5 h and is now stated **in clear air**
  (R-ENV-7 / R-OPS-16).
* **Cold corner (closes A-25):** −40 °C is the static air temperature **at station
  altitude**: `pd.DT_COLD` ≈ −30.95 K is the ISA offset that gives it. The ground
  cold-soak case (pack and turret at −40 °C on the ground before launch) is
  `pd.DT_COLD_GROUND` ≈ −51.75 K at the design field. Use DT_COLD for flight, and
  DT_COLD_GROUND for anything that happens on the ground.
* **Layer-1 stations from `loft` (A-51):** `pd.X_AVIONICS` 0.845 m, `pd.REC_BAY_X_AFT_TE`
  0.228 m, `pd.X_DOME` = X_REC + 0.294; `pd.TAIL_ROW_ARM_FRAC` 0.934 (`dyn`, A-3).
* **Layer 2:** `sd.T_ROOT_LUG` = lam's 5.93 mm lug (A-44 closed); the catapult shoe is sized
  on the corner PEAK rail load factor (A-28).
* Frozen point at release: MTOW 61.57 kg (`mass` composes 61.61, 5 of 5 converged),
  S 4.45 m², 12S18P, 1.602 h, wing root 1.300 m.

## Found and decided while re-converging (after the module wave)

* **A-48, one chain.** Layer 1 flies `prop`'s cruise motor × ESC efficiency
  (`pd.ETA_MOTOR_CRUISE` × `pd.ETA_ESC_CRUISE`, cited); the U11-class model is the
  climb model only. Mid-wave the loop limit-cycled 62.5 ↔ 63.6 kg and 12S18P ↔
  12S19P because `mass` and layer 1 flew different cruise chains; with one chain it
  settled at 12S18P.
* **A-51, the recovery row.** `loft` packs the airbag on the belly and the crush
  block under the turret; layer 1 now carries the row at that split
  (`pd.REC_SPLIT`, `pd.X_REC_BAG`). Before, the row sat 220 mm aft of where `loft`
  packs it and `loft` moved the pack 95 mm aft to hold layer 1's CG.
* **`pd.size_design()`** brackets and bisects when the relaxed iteration runs out
  of steps (the claims ledger closed maps pd called "no fixed point").
* **`fcs`** integrates turbulence on `dyn`'s grid; **`ops`**'s descent integrator
  lands its last step exactly (it could loop forever).

Other agents are editing sibling modules concurrently: guarded imports must survive a
sibling that is mid-edit. Do not edit files you were not given. Verify: your modules exit
0, byte-identical twice, page generators exit 0, `python3 -m unittest
test_26e.TestSourceHygiene test_26e.TestPhysicalSanity`. Final message ≤ 20 lines: each
A-n you were given — CLOSED (how) or still LIVE (why, with the number) — plus anything
the `mass`/`mfg` owners must read.
