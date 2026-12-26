# Revision 6 agent report (Fischer 26E)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Tree: /home/claude/agentA. All four gates pass on the final tree. SITL was not re-run (not installed).

## Gate results (final tree, one run each, in order, two cores)

| Gate | Result | Time |
|---|---|---:|
| `build_all.py` | 38 steps, 38 OK, 0 failed; 19 self-checks pass, 19 pages | 1,588 s |
| `test_26e.py` | 53 tests OK (byte-reproducibility 19 / 19) | 546 s |
| `provable_claims.py --check` | 183 / 183 verified (rev 5: 181; two new descent claims) | 5 s |
| `audit_crosscheck.py` | 58 checks, 3 live, 55 clean | 88 s |

Earlier runs that failed, and why: first build failed `gen_26e_relay_page.py` (read the removed rev 5 overlay keys); first
test run failed `pd` selfcheck 17 (wing 20.8 mm off the balance station) and `test_masses_are_positive` (negative motor
mount mass); one audit run showed C-54 live (ID set mass moved 0.3 g with the wing). All three were fixed at source, none by
loosening a tolerance or deleting a check. A first test run also reported relay non-reproducible: I had edited relay.py
between its two runs; the later clean run passes.

## Aircraft, old (rev 4/5 frozen) against new (rev 6)

| | Rev 4/5 | Rev 6 |
|---|---:|---:|
| Radio | 17.33 W placeholder | Tier B8: 8 W RF, 43 W DC at 12 V, 258 g, Starlink kept |
| Station hotel | 155.3 W | 183.5 W |
| MTOW (pd) / composed (mass) | 63.39 / 63.03 kg | 65.00 / 65.05 kg |
| Wing | 4.55 m2, span 6.745 m | 4.70 m2, span 6.856 m, root chord 0.885 m, root LE 1.285 to 1.270 m |
| Pod / pack | 2.754 m / 12S19P, 4,465 Wh | 2.754 m / 12S20P, 4,700 Wh, pack at x 0.565 m |
| Motor factor | 1.36x U11 | 1.39x (64.66 kg fixed point) |
| Glide-down | 4 m/s ASSUMED, 13.3 min, 35 Wh | 1.73 m/s mean, 30.8 min, 94.2 Wh (derived from pd.drag_polar, no thrust, hotel drawn) |
| On station: layer 1 / mass / prop | 1.632 / 1.621 / 1.600 h | 1.599 / 1.597 / 1.600 h (+0.099 h over 1.5 h) |
| Aft static margin (layer 1 / composed) | 7.10 / 7.56 % | 7.08 / 6.90 % (gate 5 %) |
| Growth to requirement / launcher corner / tail balance | +2.01 / +1.22 / +0.55 kg | +1.68 / +1.34 / +0.43 kg |
| Corner launch peak | 5.92 g | 5.88 g |
| Sortie / fleet | 2.45 h / 4 | 2.75 h / 4 (3.68 needed) |
| Live contradictions | 8 | 3 |

Radio tier overlays (relay 3.8, against the new baseline): A 111.7 W, 1.835 h, +0.335; B1 162.8 W, 1.639 h, +0.139;
B8 183.5 W, 1.599 h, +0.099 (the aircraft); B+ 150.9 W, 1.676 h, +0.176. All hold 1.5 h on this pack.

## Changes by module

* pd: single `RADIO_TIER` constant plus tier tables; radio row in `HOTEL_ITEMS` and mass in `AVIONICS_MASS`;
  `descent_glide`, `DESCENT`, `DESCENT_RATE`, `MISSION["t_desc"]` (asserted equal) used by `endurance_at` and `mission_energy`;
  loop snapshots re-adopted from mass section 7; `CAT_PEAK_TO_MEAN` 1.0878 (ops), `ETA_PROP_CRUISE` 0.7878 (prop),
  named loft stations (`DOME_FWD_OF_ROOT_TE`, `REC_BAY_X_AFT_TE`), `MOTOR_KG_PER_FACTOR` 0.9852 (CITED prop motor 1.376 kg),
  `X_LE_ROOT` 1.270, harness 3.2127, `ID_SET_MASS` 0.3219.
* sys: radio baseline from pd; sky fraction and availability rule (55 deg half-cone CITED, 0.50 floor ASSUMED), R-SYS-7 bank
  limit 43.5 deg; descent time from pd; selfcheck 126 rewritten (orbit inside the limit).
* relay: imports sky fraction and availability from sys; tier overlay relative to the baseline, margin and re-size output;
  rev 4 penalties (`PROP_CHAIN_MARGIN_H`, SITL descent) removed; 3.8 rewritten; new selfcheck baseline overlay = aircraft.
* ops, install, sig, env, rec: descent from the polar (sink at each height); text updated.
* ardu: DO_CHANGE_SPEED to 21 m/s EAS before descent, TECS sink and dive limits from `pd.DESCENT`; page and
  `ardupilot/Fischer26E - ArduPilot Read Me.md` state that SITL was not re-run.
* mfg: radio BOM line 26E-705, 26E-801 reduced by it, reconciles to mass.
* audit_crosscheck.py: C-55, C-56 rewritten for the new owners.
* provable_claims.py: all rev 4 snapshots re-pinned; second implementation `_e26_descent_s` (50 m trapezoid steps);
  new claims `E26_DESCENT_GLIDE_TIME` and `E26_DESCENT_ENERGY`; four expected values re-pinned to the new outputs.
* Docs: briefs/Fischer26E - Rebaseline 6.md, Fischer26E - Handover Rev 6 (2026-10-07).md, Fischer26E - Design Report.md, Fischer26E - Handover Response.md,
  Fischer26E - Cross Audit.md, Fischer26E - Read Me.md, Fischer26E - Build State.md.

## Items against the brief

1. Tier B8 as one constant: done. 2. SITL descent finding booked from the polar and propagated: done; SITL itself NOT run.
3. A-56 closed: done. 4. A-15, A-18, A-51, A-53, ETA_PROP_CRUISE closed; loop 5 of 5, no limit cycle (the harness residue is
now zero). 5. A-39, A-41, A-46 not resolved: the physics needs a trim test, a page change and a dyno run. 6. Ledger, tests,
pages and docs re-pinned.

## Residual live contradictions (3)

* A-39 / C-39: power-on trim step 2.32 deg + 0.45 deg thrust line = 2.76 deg against 2.0 deg (upper bound).
* A-41 / C-41: first-unit cost EUR 60.2-141.6k against the F.7E page's 25-45k (left live as instructed).
* A-46 / C-46: motor winding 151 deg C (install) against 134 deg C (prop), limit 150 deg C.

## Unresolved, and numbers I cannot defend

* ArduPilot SITL and pymavlink are not installed. `ardupilot/sitl_results.json` is the rev 4 record; the descent leg is
  derived, not flown. Expected on a real run: 30.8-32.5 min, about 94 Wh.
* Published residue: recovery row 7.242 vs 7.286 kg (+0.6 %), motor group row +0.3 %; next `size_design` fixed point
  64.66 kg / 4.67 m2 against the frozen 65.00 kg / 4.70 m2 (S rounds up to 0.05 m2).
* ASSUMED: the 0.50 Starlink availability floor, Tier A 6 W, the 12 Mbit/s uplink; the 55 deg cone is CITED but the real gain
  pattern is a measurement; radio draws are datasheet upper figures booked continuous.
* Not done: relay-only airframe re-size (`pd.size_design` takes globals; a separate agent was sizing it), website
  alignment, 26E-LE module hashes to re-pin.

## Facts worth saving to memory

* Loop recipe: run mass, read section 7, update pd CITED snapshots, wing-only relaxation 0.5, about 3 passes. After it check
  pd selfcheck 17 (wing within 20 mm of the balance station; pack is on a 5 mm grid so `X_LE_ROOT` may need moving) and that
  `MOTOR_KG_PER_FACTOR` matches prop's motor mass.
* The harness snapshot flips on a discrete loom gauge; damp by freezing the lower-residue state.
* `python3 -I` breaks imports in this package; run from the package directory.
* Gate times on two cores: build about 26.5 min, tests 9-12 min (25 min under contention), claims 5 s, audit 90 s.
* Bash tool calls issued in one block run in parallel: poll long jobs one call at a time.
