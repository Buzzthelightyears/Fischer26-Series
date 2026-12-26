# Relay-only sizing: revision 6 port report

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Edited only in /home/claude/rev6: fischer26e_ro.py, gen_26e_ro_page.py, PROPOSED_CLAIMS.py, Fischer26E - Proposed Tests.md, Fischer26E - Relay-Only Section.md, this report; regenerated out/Fischer26E - Chapter RO.md. No other file touched; build_all and the gates not run. Hooks into existing modules: none.

## What changed in the port
- Removed rl.SITL_DESCENT_EXTRA_WH (SITL_EXTRA_WH, SITL / SAME_SITL / LADDER_SITL tables, section 2a SITL book, SITL column, selfcheck lines). The descent is pd.descent_glide inside size_design and endurance_at; +112 Wh is not applied.
- Radio mass: the overlay now sets AVIONICS_MASS = pd.AVIONICS_MASS - pd.RADIO_KG + tier radio mass, because pd's row already holds the B8 radio (it was added on top in rev 5).
- Baseline is B8 (65.00 kg, 4.70 m2, 12S20P, 183.5 W); the B8 "mapping" row equals it. Tier A radio 8 W (ASSUMED upstream on analogues); text updated. Selfcheck 131 assertions pass; no line over 96 columns, no nan/inf. Hotel and tier masses come from rl.OVERLAY / RELAY_ONLY_T as before; X_LE_ROOT 1.270 flows through the exec of pd sections 8-10.
- PROPOSED_CLAIMS.py ported: independent loop now integrates the glide-down itself (1.3 x best-endurance EAS, no thrust, pd.drag_polar), hotel from pd.RAIL_12V_ETA / RADIO_DC_W, radio-mass swap, Tier A CG rows with the turret heaters out. 13/13 verified.

## Results, 1.5 h on station
| Tier | Converged / frozen MTOW (kg) | Wing m2 / span m | Pack | Hotel W | Mapping at tier (kg) |
|---|---|---|---|---:|---:|
| A | 40.94 / 41.28 | 3.00 / 5.48 | 12S12P 144 cells 2,820 Wh | 71.3 | 57.29 |
| B1 | 47.38 / 48.29 | 3.45 / 5.87 | 12S15P 180 cells 3,525 Wh | 120.3 | 63.94 |
| B8 | 48.08 / 48.63 | 3.50 / 5.92 | 12S15P 180 cells 3,525 Wh | 140.9 | 64.66 |
| B+ | 46.31 / 46.59 | 3.35 / 5.79 | 12S14P 168 cells 3,290 Wh | 108.3 | 62.84 |

Frozen relay-only is 25.2-36.5% lighter than the 65.00 kg baseline.

Hold ladder, converged MTOW (kg) at 1.5 / 2 / 3 h, marginal kg/h (1.5-2, 2-3), mean:
| Tier | 1.5 h | 2 h | 3 h | kg/h | kg/h | mean |
|---|---:|---:|---:|---:|---:|---:|
| A | 40.94 | 47.34 | 65.87 | 12.8 | 18.5 | 16.6 |
| B1 | 47.38 | 55.05 | 77.54 | 15.3 | 22.5 | 20.1 |
| B8 | 48.08 | 56.00 | 79.28 | 15.9 | 23.3 | 20.8 |
| B+ | 46.31 | 53.76 | 75.54 | 14.9 | 21.8 | 19.5 |
Packs at 2 h: A 12S16P 3,760 Wh; B1 12S19P 4,465; B8 12S20P 4,700; B+ 12S19P 4,465. At 3 h: A 12S27P 6,345; B1 12S33P 7,755; B8 12S34P 7,990; B+ 12S32P 7,520. Mapping ladder mean 24.5-29.4 kg/h (relay's published 20.6).

Same airframe, turret out, on the 12S20P pack: station time 2.44 / 2.14 / 2.09 / 2.19 h (A/B1/B8/B+; 1.93 / 1.73 / 1.68 / 1.77 h with the turret aboard). CG moves aft 0.114 MAC; SM 0.025-0.028 MAC (gate 0.05). Pack forward 101-108 mm (limit 0.419 m allows it) or ballast 1.21-1.30 kg; 0.63-0.72 kg reaches only the gate. Re-sized airframes: pack stations 0.540-0.580 m, slack 121-161 mm, SM +0.071, no ballast.

Ops: no cool-down, cycle 213.4-213.7 vs 221.0 min; fleet 4/station at 1.5 h, 3 at 2 h and 3 h (hold 8.5-18 sorties/day: 18.0 / 13.1 / 8.5); packs 5-6 at 1.5 h. Nodes per 100 km front 14 (A), 8 (B1), 4 (B8, B+), aircraft 56 / 32 / 16 / 16.
Launcher (1500 m, ISA+35 K): exit speed 17.5-17.65 m/s, KE 6.3-7.5 kJ vs 10.0 kJ; 26-M rail work margin 0.90 baseline (short), 1.43 / 1.20 / 1.20 / 1.25 relay-only; largest launchable 58.8-60.6 kg; shoe ultimate 3.55-4.23 kN vs 5.62.

Cost, option D re-sized, Ukrainian labour (first unit, EUR): A 17.5-43.0k, B1 21.2-49.5k, B8 21.3-49.6k, B+ 20.9-48.7k. mfg D bound 21.0-51.0k (A), 23.6-54.9k (others). EU labour re-sized: A 26.1-55.4k, B1 30.3-62.6k, B8 30.4-62.7k, B+ 29.9-61.7k against option A 60.2-141.6k (50-56% less). Turret row EUR 26.4-72k = 44-51% of the baseline unit; 6.1% of baseline mass; whole camera path 26-28% of mapping mass at the same tier.

Attrition per station-day (18 sorties x loss x unit price), D re-sized, UA labour, EUR:
| Tier | 2% | 5% | 10% |
|---|---|---|---|
| A | 6,286-15,488 | 15,715-38,721 | 31,429-77,441 |
| B1 | 7,649-17,818 | 19,122-44,545 | 38,245-89,090 |
| B8 | 7,660-17,841 | 19,151-44,601 | 38,301-89,203 |
| B+ | 7,528-17,543 | 18,821-43,857 | 37,642-87,715 |
Mapping aircraft (option A, EU labour) at 5%: 51,820-123,949 (A) and 54,196-127,448 (B tiers).

## ASSUMED inputs
NOSE_FREED_FRAC 0.5; relay-only heater row 0.085 kg (env turret heaters 0.05 kg out); Tier A 8 W radio (ASSUMED in sys on analogues); airframe, pack and recovery scaled by area/cells/mass as in mfg Part model; wing/pod/harness/servo rows as pd; MAX_MASS_ITER, tolerances.

## Does not close / findings
1. pd.REC_FRAC proportional to MTOW; rec's own build adds +1.3 to +2.2 kg to the relay-only airframes (A +2.17, B1 +1.36, B8 +1.27, B+ +1.49).
2. pd.py line ~214 comment still says "Tier A's 6 W is ASSUMED"; it is 8 W now (upstream text only).
3. 26-M rail cannot launch the mapping aircraft at the corner (0.90) but launches relay-only.
4. The turret cannot be unbolted from the frozen airframe (CG).
5. mfg double-counts keel prefix 26E-21/26E-217 (EUR 20-35).
6. Not run: build_all, test_26e.py, provable_claims gate (per instruction); tests only described in Fischer26E - Proposed Tests.md.

> **Revision 7 note.** The numbers in this report are the revision 6 run. `fischer26e_ro.py` re-ran on the revision 7 baseline (65.08 kg, 64.83 kg converged): see `Fischer26E - Relay-Only Section.md` for the current figures (A 41.10, B1 47.54, B8 48.24, B+ 46.47 kg converged).
