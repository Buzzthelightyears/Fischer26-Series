# RE-BASELINE 2 — instructions for every layer-3 module (2026-09-28)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Layer 1 (`fischer26e_pd.py`) and layer 2 (`fischer26e_sd.py`) have been re-baselined.
Read the new `pd` docstring section "RE-BASELINE 2" and section 4 ("THE LAYER-3
CLOSURE PACKAGE") first, then `python3 fischer26e_pd.py` output. v1 of the whole
tree is preserved read-only in `../v1_snapshot/` for comparison (`git diff` in this
directory also works; commit "rebaseline pd/sd" is the new baseline).

What changed in layer 1 (all numbers come from pd — import them, never retype):
* Requirement: **2.0 h on station** (`pd.T_ONSTATION_REQ`), operator decision.
  The F.7E's 4 h survives only as `pd.T_ONSTATION_F7E` for reference.
* Turret: the **N6** (3.973 kg, 262 mm ball, C_D 0.4117), operator decision (R-ISR-6 closed).
* Every v1 layer-3 build-up is now IN layer 1 as a CITED snapshot: lam's wing and
  tail areal densities, loft's pod (d_eq, length rule), install's pack cell fraction
  and retention, sys's harness and hotel (135.5 W), dyn's servos and tail-row
  station, rec's recovery fraction (re-converged), env's heaters, prop's eta and
  WOT shaft-power table, ops's 3.00 m stroke, mfg's pack-wall allowance.
* R-PD-MOTOR: a motor with 1.25x the U11's WOT shaft power (a requirement, mass
  ASSUMED torque-scaled). R-PD-CG: wing root LE moved to 1.14 m so the pack
  (hard against the turret well) balances the aircraft. Pod length follows the
  wing (`pd.pod_length`), recovery bay is aft of the root TE.
* Result: MTOW ~58.2 kg, S 4.40 m², span 6.63 m, pod 2.43 m, 12S20P pack,
  2.07 h on station, aft static margin ~7%.
* Row rename: "wing structure incl. ailerons + servos" is now
  "wing structure incl. ailerons" (v1 cross-audit A-6). Look rows up by prefix,
  not by the full old name.
* New pd API: `endurance_at(..., h_agl=)`, `launch_case(m, rho=None, h=None, dT=0.0)`,
  `shaft_power_available` (table x factor) and `shaft_power_available_u11`,
  `pod_length(S)`, `pod_mass(L)`, `DESCENT_RATE`, `CAT_STROKE`,
  `FALLBACK_WH_KG_USABLE_TABLE` (161.5, the encyclopedia identity) vs
  `FALLBACK_WH_KG_USABLE` (as built), `MOTOR_POWER_FACTOR`, `X_PACK_CLOSE`.
* sd: `SIG_BRG_WET` is now lam's 189 MPa; the root joint bearing with the 1.5
  fitting factor now FAILS (published by sd); sd's deployment-height placeholder
  was deleted (rec owns it).

## What your module must do now

1. Run it. Fix every crash and every selfcheck that fails **because it hard-coded a
   v1 finding** (e.g. "the build-up exceeds layer 1's row" — with layer 1 now
   carrying your v1 build-up, the difference should be near zero: that is
   CONVERGENCE, and the assertion must become a computed branch, not deleted).
   Never tune an input to make a check pass; never weaken a physics identity.
2. Re-derive your owned number on THIS aircraft and publish, in a section named
   `RE-BASELINE 2 CONVERGENCE`, your figure vs the snapshot pd now carries, the
   difference, and whether it is inside a stated tolerance. Differences are
   findings, not errors.
3. Replace any typed v1 values the cross-audit (`26E-CROSS-AUDIT.md`) flags in YOUR
   file with imports or computed values (e.g. sys's typed dyn constants and
   placeholder structural modes → import from dyn/flutter with a guarded fallback;
   install's MOTOR_GROUP_MASS must equal its ITEMS sum).
4. Prose must branch on computed results: no "4 h" text that is no longer true,
   no "FAILED"/"MET" typed where the verdict can change. Use pd.T_ONSTATION_REQ.
5. Update `gen_26e_<tag>_page.py` so the page regenerates and its KEY TAKEAWAY is
   true on the new aircraft (it must interpolate, not type, numbers).
6. Keep: stdlib only, deterministic, runtime < 120 s, house style, ASSUMPTIONS,
   UPSTREAM FINDING convention (do NOT edit pd.py or sd.py or another module).
7. Verify: `python3 fischer26e_<tag>.py` exits 0, runs twice byte-identical,
   `python3 gen_26e_<tag>_page.py` exits 0. Then run only the hygiene tests:
   `python3 -m unittest test_26e.TestSourceHygiene -v 2>&1 | tail -20` (takes a few
   minutes) and fix anything for your files.
8. Final message ≤ 25 lines: what broke and how you fixed it (each fix one line),
   your convergence table (figure, pd snapshot, delta), every new finding, and any
   number the next modules (mass, mfg, fcs) need.

## PASS 2 (after the first layer-3 round)

The first layer-3 round on the 58 kg aircraft composed 63.7 kg and no fixed point
at 2.0 h. Layer 1 then took `mass.NEXT_PD_SNAPSHOTS`, ADOPTED R-SYS-16 (24 V servo
distribution, harness −1.505 kg), and made R-PD-MOTOR scale with mass at constant
power loading (`pd.motor_power_factor(m)`, frozen `pd.MOTOR_POWER_FACTOR` ≈ 1.58).
The operator confirmed 2.0 h at the resulting mass. New baseline: **MTOW ≈ 74.0 kg,
S 5.60 m², span 7.48 m, pod 2.80 m, wing root LE 1.31 m, 12S25P pack (5,875 Wh),
2.04 h on station, aft SM 7.06 %**. Every module re-runs on this aircraft; the
convergence tables must now be against these snapshots.
