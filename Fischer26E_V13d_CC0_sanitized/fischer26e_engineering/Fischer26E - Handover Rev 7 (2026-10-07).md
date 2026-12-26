# HANDOVER: Fischer 26E engineering package, after revision 7 (2026-10-07)

Baseline: this tree. Read `Fischer26E - Design Report.md` (section 1a), `Fischer26E - Build State.md` (gate record), `briefs/Fischer26E - Rebaseline 6.md` (the
loop recipe) and `Fischer26E - Cross Audit.md` first. Everything in the rev 6 handover (`Fischer26E - Handover Rev 6 (2026-10-07).md`) not listed
below as done is still open.

## Done in revision 7: the operator's "budget heaters" decision
No parts change. The component floors in `research/Fischer26E - Research R6 Component Specs.md` (Jetson Orin Nano module -25 C, Cube Orange+ -10 C,
Starlink Mini -30 C) are met at the -40 C corner by heat and insulation.
* **Avionics bay at cold** (`fischer26e_env.py` section 8a; ASSUMED inputs listed in `env.ASSUMPTIONS`): foam box 5 mm (UA 0.251 W/K,
  outside 133 x 175 x 70 mm) with a film heater lining 0.0748 m^2; **0.037 kg** (foam 0.014, film 0.022). In flight the bay air is the pod
  air (-33.1 C at the -40 C corner, the pack film holds the pack at +5 C) plus 20 W / UA = +46.6 C, so the Cube's -10 C floor plus a 5 K
  ASSUMED margin needs **no in-flight heater (0 W)**; the heater would enter the hotel through `env_extras` only if non-zero (a tripwire
  selfcheck fails if it ever is). Ground: from the -40 C soak the film brings the parts to -5 C in 30 min (the pack's own window,
  ASSUMED) at **18.3 W, 9.2 Wh** (umbilical 433 -> 451 W). The Starlink was already handled by the cold radome box (R-PD-SL-T).
* **Mass**: two rows in `env.ENV_MASS_ROWS`; `pd.HEATER_MASS` 0.1718 kg carried the REBASELINE-6 way; `pd`<->`mass` loop re-converged in three
  passes: **MTOW 65.00 -> 65.08 kg** (`mass` 65.05 -> 65.11 kg), motor factor 1.39 -> 1.40, pack 12S20P unchanged, **frozen wing 4.70 m^2 stands**
  (next fixed point 4.684 m^2 rounds up to the same 0.05), on station 1.599 -> 1.595 h on layer 1's chain (1.591 h on `mass`'s), +0.095 h
  over the requirement. `pd.ETA_PROP_CLIMB` stays 0.6893 (`prop` says 0.6887, -0.1%): adopting it flips the discrete loom gauge.
* **Claims**: 203 (196 + 7 `E26_BAY_*`, each an independent derivation with `snapshot_of`); every snapshot literal re-pinned to its rev 7
  output, no tolerance loosened, none deleted. **Tests**: `TestAvionicsBay` (7). R-ENV-11 (chamber test) and R-ENV-12 (hot side) added.
* **Docs**: README, design report (section 1a, the unit-cost row, the descent row), build state, radio-security section 8, this file.

## What does not close
1. **The closed bay fails hot (R-ENV-12).** The same box that costs nothing in the cold reaches +112 C air on the +50 C day's cruise against
   the Cube's +55 C; it needs a switched path of at least 1.16 W/K (4.6x the closed bay): thermostatic louvre, fan or strap to the skin, or
   the foam box becomes a cold-theatre kit like the Starlink box. Static on the sunlit rail the pod air itself is +67 C before the bay. The cold
   decision closes; the hot decision is the operator's. The design is ceiling-limited, not floor-limited, so no thicker foam helps.
2. The bay model is lumped (two nodes); the Jetson module datasheet (DS-11105) is unread (floors are from secondary sources, r6 row 1e).
3. All rev 6 open items except the Lua/SITL line below.

## ArduPilot SITL
See `Fischer26E - Build State.md` for what ran on which aircraft. `ardupilot/sitl_results.json` is the record; the rev 7 aircraft differs from the rev 6
one by 0.08 kg.

## Facts to carry
* ASSUMED in the bay: 5 K margin, 10 mm clearance, 5 mm minimum wall, parts cp 900 J/kg K, parts emissivity 0.80, warm-up in 30 min at 2 K/min
  (the pack's), soak air as the sink, outside film `H_IN_NAT`; parts at `pd`'s 0.25 + 0.20 kg (the FC row is conservative: the Cube alone is 73 g).
* The loop recipe is unchanged (`briefs/Fischer26E - Rebaseline 6.md`): run `mass`, read section 7, update `pd`'s CITED snapshots (skip `HARNESS_MASS` and
  `HOTEL_W`), wing relaxation 0.5, check `pd` selfcheck 17 and `MOTOR_KG_PER_FACTOR`; freeze discrete flips at the lower residue.
* CPU: an ArduPilot SITL run occupies both cores for about 50 min; do not start build/test gates while `pgrep -f run_sitl` shows it.
* `26E-LE-PIN-MANIFEST.sha256` was regenerated for this tree.

## Decisions owed by the operator
R-ENV-12 (hot-side path for the bay), plus R-RELAY-1, R-RELAY-2, R-RELAY-5, R-RELAY-7, R-RELAY-8, loss rate per sortie.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
