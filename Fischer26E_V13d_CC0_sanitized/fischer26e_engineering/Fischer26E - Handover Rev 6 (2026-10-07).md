# HANDOVER: Fischer 26E engineering package, after revision 6 (2026-10-07)

Baseline: this tree. Read `Fischer26E - Design Report.md`, `briefs/Fischer26E - Rebaseline 6.md`, `Fischer26E - Build State.md` (gate record) and
`Fischer26E - Cross Audit.md` first. Everything in the rev 5 handover not listed below as done is still open.

## Done in revision 6
* **Aircraft re-converged on Tier B8** (Silvus SC4480 class, 8 W RF, 43 W DC at the 12 V rail, 258 g, Starlink Mini kept,
  2.4 GHz): 65.05 kg (`mass` 65.05), 4.70 m^2, span 6.856 m, 12S20P (4,700 Wh usable), 183.5 W station hotel, 1.599 h on
  layer 1's chain, 1.597 h on `mass`'s, 1.600 h on `prop`'s. The tier is ONE constant, `pd.RADIO_TIER`; to change it see the
  comment above it in `pd` (then re-run `mass` and carry its section 7 snapshots into `pd`).
* **Descent from the polar** (`pd.descent_glide`): 1.73 m/s mean at V_Cmax, 30.8 min, 94.2 Wh, hotel drawn (rev 5 booked 4 m/s,
  13.3 min, 35 Wh). Carried into `pd.endurance_at`/`mission_energy`, `sys`, `ops` (sortie 2.75 h; fleet still 4), `install`,
  `sig`, `ardu` (DO_CHANGE_SPEED to 21 m/s EAS before the descent leg, TECS sink and dive limits from `pd.DESCENT`).
* **A-56**: sky fraction and availability rule in `sys`, imported by `relay`; R-SYS-7 is the availability rule (bank 43.5 deg).
* **Freeze residue** A-15, A-18, A-51, A-53 and the `pd.ETA_PROP_CRUISE` citation closed; loop 5 of 5, no limit cycle.
* **Tiers against the new baseline** (`relay` section 3.8): the baseline row is the aircraft; `PROP_CHAIN_MARGIN_H` and the SITL
  penalty are gone.
* **Claims**: 183 verified (rev 5: 181); the ledger carries its own 50 m-step polar glide (`_e26_descent_s`) in place of the
  constant descent rate; every rev 4 snapshot re-pinned to its rev 6 output.
* Gates: see `Fischer26E - Build State.md`.

## NOT done
1. **ArduPilot SITL was not re-run.** It is not installed in the build environment (no ArduPlane build, no pymavlink).
   `ardupilot/sitl_results.json` is the rev 4 aircraft's record. The rev 6 descent leg and aircraft need
   `ardupilot/run_sitl.py --mission check` and `--mission sortie` on a machine with Plane-4.7.1 SITL; compare the descent
   time (30.8-32.5 min expected) and energy (about 94 Wh) with the derived figures.
2. **Live contradictions (3 of 58)**: A-39 trim step 2.76 deg against 2.0 (power-on/off trim test), A-41 cost (page to change),
   A-46 winding 151 vs 134 deg C against 150 (dyno).
3. **Published residue**: recovery row 7.242 kg composed against 7.286 in `pd` (+0.6 %), motor group +0.3 %; the next
   `size_design` fixed point is 64.66 kg / 4.67 m^2 (S rounds up to 0.05 m^2: the frozen 4.70 m^2 stands). The harness
   is converged (2.103 kg both) after the discrete loom gauge was frozen at 3.2127.
4. Relay-only re-size (`pd.size_design` takes `HOTEL_W` and the payload as globals); website alignment; 26E-LE hashes must be
   re-pinned against this tree.

## Facts to carry
* The loop recipe that converged: run `mass`, read its section 7, update `pd`'s CITED snapshots, wing-only relaxation 0.5;
  3 passes. The harness snapshot flips between two values (a discrete loom gauge); damp by freezing the lower-residue state.
  Then check `pd` selfcheck 17 (wing within 20 mm of the balance-closing station: the pack moves on a 5 mm grid, so
  `X_LE_ROOT` may have to move, it went 1.285 to 1.270 m) and that `MOTOR_KG_PER_FACTOR` still equals `prop`'s motor mass.
* `pd.RADIO_TIERS_SELECTABLE` is ("B1", "B8", "Bp"); Tier A drops the Starlink and is an overlay only (`relay`).
* The first rev 6 `mass` run after a pd edit takes about 75 s; build ~26 min, tests ~15 min, claims 7 s, audit ~2 min.
  `python3 -I` breaks module imports here; run from the package directory without `-I`.
* Numbers that rest on an ASSUMED figure: the 0.50 availability floor (R-SYS-8), Tier A's 6 W, the 12 Mbit/s uplink, the
  radio draws (datasheet upper figures, booked continuous).

## Decisions owed by the operator
R-RELAY-1, R-RELAY-2 (the tier per airframe: B8 is the baseline; B at 1 W saves 20.7 W of hotel), R-RELAY-5, R-RELAY-7,
R-RELAY-8, loss rate per sortie.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

## Added after the first rev 6 build (same revision)
* **Relay-only airframe re-sized** (`fischer26e_ro.py`, 4 tiers, hold ladder 1.5/2/3 h, same-airframe turret-out CG, ops, launcher, re-sized option D price, attrition). 13 claims merged (196 total). Relay-only at 1.5 h is 40.9-48.1 kg converged against 65.00 kg; details in `Fischer26E - Relay-Only Section.md`. Turret cannot be unbolted from the frozen airframe: CG aft 0.114 MAC, SM 0.025-0.028 under the 0.05 gate (pack forward 101-108 mm or 1.21-1.30 kg nose ballast).
* **Verification pass** (`research/r1`-`r9`): Tier A draw 6 W to 8 W ASSUMED; Microhard publishes its full MCS table (4 Mbit/s row replaced); Silvus lowest MCS is 1/20 not 1/10; 8 dBi does not fit the 70 mm pod and one-ended gain is 1.41x, not 4x; the 915 MHz C2 link stays. `Fischer26E - Radio Security.md` rewritten against sources.
* **Lua fixes in `ardu`** (UNTESTED, SITL not run): `ahrs:airspeed_EAS()`, `rc:run_aux_function(22, 2)` for the parachute (no `parachute:release()` binding in 4.7.1), `AIRSPEED_MIN` rounded up.
* **Website** not in tree: `Fischer26E - Website Alignment.md` is proposed wording for sign-off only.
* **26E-LE** not in tree: `26E-LE-PIN-MANIFEST.sha256` lists the sha256 of every rev 6 module for it to pin against.

## Still open from the verification pass
1. Starlink aviation terms (exterior aircraft install, weapon-related use): policy check.
2. Component temperature floors (Jetson -25 C, Cube Orange+ -10 C, Starlink Mini -30 C) against the -40 C ambient: not budgeted.
3. `research/r9`: several ArduPilot parameter values lie outside documented ranges; reported, not changed.
4. C2 radio receive/transmit budget looks inverted against datasheet; band legality unverified.
5. `rec`'s own build adds 1.3-2.2 kg to relay-only airframes that `pd`'s proportional recovery mass does not; `mfg` double-counts the keel prefix 26E-21/26E-217 (about EUR 20-35).
6. Tier A 8 W and the Tier A rate row are still bench items (R-RELAY-9). The ModalAI Microhard power table was not readable.
