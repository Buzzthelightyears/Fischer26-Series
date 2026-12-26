# REVISION 6: the aircraft re-converged on Tier B8, the descent derived from the polar

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Read `briefs/Fischer26E - Rebaseline 4.md` (rev 4 aircraft) and `briefs/Fischer26E - Rebaseline 5.md` (radio tiers as overlays) first. Revision 5
left the aircraft frozen at rev 4's fixed point and the radio tiers as overlays. Revision 6 closes that: the
aircraft IS the Tier B8 aircraft (Silvus SC4480 class, 8 W RF, 43 W DC at the 12 V rail, 258 g, Starlink Mini kept,
2.4 GHz), the SITL descent finding is booked from the drag polar, A-56 is closed, and the rev 4 freeze residue is
closed or published.

## The aircraft, rev 4 / 5 against rev 6

| | Rev 4/5 (frozen) | Rev 6 |
|---|---:|---:|
| Radio in the aircraft | 17.33 W placeholder relay row | Tier B8: 43 W DC, 258 g |
| Station hotel | 155.3 W | **183.5 W** |
| MTOW (`pd`) / composed (`mass`) | 63.39 / 63.03 kg | **65.00 / 65.05 kg** |
| Wing | 4.55 m^2, span 6.745 m, root chord 0.870 m | **4.70 m^2, span 6.856 m, root chord 0.885 m** |
| Pod | 2.754 m | 2.754 m (unchanged); wing root LE 1.285 to 1.270 m |
| Pack | 12S19P, 228 cells, 4,465 Wh usable | **12S20P, 240 cells, 4,700 Wh usable** |
| R-PD-MOTOR factor | 1.36x U11 | 1.39x (the rounded-up constant-power-loading factor on the 64.66 kg fixed point) |
| Glide-down | 4 m/s ASSUMED, 13.3 min, 35 Wh | **1.73 m/s mean, 30.8 min, 94.2 Wh** (derived) |
| Cruise | 20.11 m/s TAS, L/D 14.99, 1,314 W | 20.04 m/s TAS, L/D 15.10, 1,366 W at the pack |
| On station, layer 1's chain / `mass` / `prop` | 1.632 / 1.621 / 1.600 h | **1.599 / 1.597 / 1.600 h** |
| Margin to 1.5 h / to the 1.575 h design point | +0.132 / +0.057 h (layer 1) | +0.099 / +0.024 h (layer 1); +0.097 h on `mass`'s chain |
| Aft static margin (composed / layer 1) | 7.56 % / 7.10 % | 6.90 % / 7.08 % (gate 5 %) |
| Growth to the requirement / launcher corner / tail balance | +2.01 / +1.22 / +0.55 kg | +1.68 / +1.34 / +0.43 kg |
| Corner launch peak | 5.92 g | 5.88 g (peak/mean 1.0878) |
| Canopy | 62.7 m^2 | 64.3 m^2 |
| Sortie clock | 2.45 h | 2.75 h; 24 h fleet still 4 aircraft (3.68 needed at 75 % availability) |
| Cross-audit live contradictions | 8 | **3** (A-39, A-41, A-46) |

The growth in mass and wing comes from +28.2 W of station hotel (the 43 W radio through the 12 V rail at 0.92 against
the 17.33 W placeholder, plus its converter correction) and 0.258 kg, and from the descent: the honest glide-down
costs 59 Wh more than the 4 m/s booking. Both come back through the pack, the airframe and the
motor (the loop is the same one that produced rev 4).

## What was done, by item

1. **One radio constant.** `pd.RADIO_TIER = "B8"` (with `RADIO_TIERS_SELECTABLE`, `RADIO_DC_W_BY_TIER`,
   `RADIO_KG_BY_TIER`). `pd` owns it because it cannot import `sys`; `sys.RADIO_BASELINE` reads it and
   `sys`'s phase tables carry `manet_<tier>` for it in launch, climb, station and descent. To change the tier: set
   `pd.RADIO_TIER`, re-run `mass` and carry its section 7 snapshots into `pd` (the comment above the constant says so).
   `pd.HOTEL_ITEMS` has the radio row at the tier's DC draw and a layer-3 correction row that carries the 12 V rail's
   conversion loss; `pd.AVIONICS_MASS` includes `RADIO_KG`; `mfg` carries 26E-705 (the radio) and reduces 26E-801 by it,
   so the BOM reconciles to `mass` without double counting. `sys` selfcheck asserts the constant agrees in `pd`, `sys`
   and `mfg`.
2. **Descent from the polar.** `pd.descent_glide()`: constant EAS at V_Cmax (1.3 x the best-endurance cruise EAS),
   zero thrust, sink = V CD / CL on `drag_polar` at each height's density, hotel drawn throughout. `pd.mission_energy`
   and `pd.endurance_at` use it; `pd.DESCENT`, `DESCENT_RATE` (mean) and `MISSION["t_desc"]` agree (asserted). Mean sink
   1.73 m/s (1.89 at the station, 1.60 at the field), 1,848 s, 94.2 Wh. Propagated: `sys` (descent phase time), `ops`
   (cycle, below-floor time at the field's sink rate, fleet), `install.endurance_derated` and `sig.altitude_endurance`
   (glide at each height rather than a constant rate), `env`/`rec` text, `ardu` (a DO_CHANGE_SPEED to 21 m/s EAS, the
   integer floor of V_Cmax, before the descent leg; `TECS_SINK_MAX` and the dive pitch limit from `pd.DESCENT`; the
   mission has 8 lines), and the claims ledger (a second, 50 m-step implementation, `_e26_descent_s`; two new claims).
   **SITL was NOT re-run**: ArduPilot SITL and pymavlink are not installed here. `ardupilot/sitl_results.json` is the
   rev 4 record, unchanged; the README and the `ardu` page say so. The descent leg is derived, not flown.
3. **A-56 closed.** `sys` owns the sky fraction and the availability rule (`sky_fraction`, `SL_FOV_HALF_DEG` 55 deg
   CITED, `SKY_AVAIL_MIN` 0.50 ASSUMED); `relay` imports them. R-SYS-7's bank limit is now the bank at which the
   above-mask sky fraction falls to the floor (43.5 deg), not the inverted geometric limit; the 30 deg station
   orbit has 68 % of the sky. Audit C-56 passes.
4. **Freeze residue.**
   * A-51: `pd.X_DOME` and the recovery bay station are `loft`'s (named constants `DOME_FWD_OF_ROOT_TE`,
     `REC_BAY_X_AFT_TE`); the pack is no longer at the forward end of the run (x 0.565 m on the 5 mm grid, after the wing move below).
   * A-53: `pd.CAT_PEAK_TO_MEAN` 1.0878 = `ops`'s. A-15 and A-18 (recovery row 28 g, chains 1.599 / 1.597 h)
     are inside their bands and C-15 and C-18 pass.
   * `pd.ETA_PROP_CRUISE` 0.7878 = `prop`'s (rev 4: 0.7952 against 0.7899).
   * The loop (wing-only relaxation 0.5) converged with no two/three-blade limit cycle: 5 of 5 rows
     inside tolerance (MTOW +0.051 kg of 1.30, aft margin -0.19 % of 1 %, station -0.003 h of 0.04, recovery +0.044 kg
     of 0.145, I_xx +0.003 of 3.18). Two things had to be fixed by hand to close it. (a) `pd`'s motor-mass slope
     (`MOTOR_KG_PER_FACTOR` 0.9852, CITED to `prop`'s 1.376 kg motor) was re-pinned: the old slope drove the mount
     mass negative at the 1.39x factor (`test_masses_are_positive`). (b) `pd.X_LE_ROOT` moved 1.285 to 1.270 m: the
     pack sits on the 5 mm `X_PACK_C` grid, the nearest grid station put the wing 20.8 mm off the station that closes the
     balance (pd selfcheck 17 allows 20 mm); the mount mass is now 0.205 kg. The harness is no longer a residue: the
     loom gauge flip was resolved by freezing 3.2127 (`pd` 2.103 kg = `mass` 2.103 kg). Published residue: the
     recovery row 7.242 vs 7.286 kg (+0.6 %, 0.044 of the 0.145 kg tolerance), the motor group row +0.3 %, and the next
     `size_design` fixed point of 64.66 kg / S 4.67 m^2 against the 65.00 kg / 4.70 m^2 frozen (S rounds up to 0.05 m^2).
5. **Not resolved, reported precisely.** A-39: dyn's power-on trim step 2.32 deg + 0.45 deg thrust line = 2.76 deg
   against the 2.0 deg budget (upper bound; needs the power-on/off trim test). A-41: unit cost EUR 60.2-141.6k
   against the F.7E's 25-45k: a live finding, left. A-46: motor winding 151 deg C (`install`) against 134 (`prop`)
   with the 150 limit, the two thermal models differ by up to 45 K; a dyno run decides. C-53: see below.

## Radio tiers against the new baseline (`relay` section 3.8)

The baseline row is the aircraft. Other tiers swap the radio row and change the mass by the difference to the baseline radio
(Tier A also drops the Starlink set, 1.26 kg). `relay.PROP_CHAIN_MARGIN_H` and the SITL descent penalty are gone.

| Tier | DC (W) | Hotel (W) | d mass (kg) | Station (h) | Margin to 1.5 h (h) |
|---|---:|---:|---:|---:|---:|
| A | 6 | 111.7 | -1.353 | 1.835 | +0.335 |
| B (1 W) | 24 | 162.8 | +0.000 | 1.639 | +0.139 |
| **B8 (baseline)** | 43 | 183.5 | 0 | 1.599 | +0.099 |
| B+ | 13 | 150.9 | -0.206 | 1.676 | +0.176 |

All four tiers hold 1.5 h on this pack. Mesh-only (camera, cryocooler, gimbal off): A 69 W 1.93 h; B 120 W 1.73 h;
B8 141 W 1.68 h; B+ 108 W 1.77 h. `E26_TIER_*` claims: B8 hotel is now `sum(HOTEL_ITEMS)`; Tier A is the B8 hotel less 43 W,
plus 6 W, at the 12 V rail, less the Starlink's 30 W through its 0.95 converter.

## Gate state

See `Fischer26E - Build State.md` (record of the four gates on this tree).

## Findings and caveats

* The descent assumption was 2.3x too fast. At rev 5's overlay the penalty was 5 min of station: it was real and is now
  in the books. Rev 5's margin figures (+0.036 h for B8 at 63.39 kg) are superseded by +0.099 h at 65.05 kg because the
  aircraft grew with the pack: one more string.
* `ops` fleet is unchanged at 4 aircraft (3.68 at 75 % availability); the sortie is 2.75 h against 2.45 h.
* The 8 W radio is the heaviest hotel line after the camera block. Dropping to Tier B (1 W) saves 20.7 W of hotel and buys
  +0.04 h of station on this pack; that is a decision for the operator (R-RELAY-2), not a design defect.
* Numbers that cannot be defended in this tree: the SITL descent figures (rev 4 runs only), the 55 deg Starlink half-cone
  (CITED to the spec sheet but the real gain pattern is a measurement), the 0.50 availability floor (ASSUMED; R-SYS-8),
  Tier A's 6 W (ASSUMED), and the radio draws (datasheet upper figures, booked continuous).

## Still open

* Re-run `ardupilot/run_sitl.py` on a machine with ArduPlane SITL for the rev 6 aircraft and the new descent leg.
* A-39 (trim test), A-41 (cost), A-46 (dyno), R-RELAY-1, -2, -5, -7, -8.
* Website alignment (not in this tree). 26E-LE must re-pin its module hashes against rev 6 (`pd`, `sys`, `relay`, `mfg`,
  `loft`, `ardu`, `install`, `sig`, `ops`, `env`, `rec`, the ledger and the audit changed).
* Re-size a relay-only airframe (`pd.size_design` takes `HOTEL_W` and the payload as globals).
