# FISCHER 26E-LE: CROSS-MODULE AUDIT AND ADJUDICATION (revision 7)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

**Source of every value below:** the rev 10 live run of `audit_crosscheck.py` (`audit6.out` of 2026-10-07, 42 checks, exit 0 per its last line; a scratch path, not part of the package). Values that did not move since the round-4 log (`audit10.log`) are carried from it. Symbols are read live from the imported modules; adjudication evidence is read from the module listings in `out/build/<tag>.stdout.txt`, the pages `out/pages_*.md` and `out/26ele_base_motion_spec.csv` (build10, round 4) and the module sources. Revision 3 (`audit9.log`) is superseded: it predates the owner's 3-string closure ruling. Where an adjudication quotes a page figure that the audit does not print (mass, ops, rec, mfg, fcs, sys, stab, flutter pages), it is marked as read from that page. No `.py` was edited for this document.
**Convention of the audit (the 26E's, and the opposite of the usual one):** PASS means the modules agree within the stated tolerance; FAIL means the contradiction is live in the code as it stands. A FAIL is information, not a build failure.

## 0. Result and how to read it

| Count | Value |
|---|---|
| Cross-module checks | 42 (PASS 16, FAIL 26, SKIP 0) |
| S-1 manifest mismatches | 0 of 17 entries |
| S-2 literal shadows | 7 |
| S-3 D7 scope findings | 0 (20 modules scanned) |
| Live contradictions, total | 33 |

Revision 7 (2026-10-07, mesh node and string closure): the owner said all Fischer 26 family aircraft talk through a Silvus StreamCaster MANET, and the new layer-3 module `msh` (page F.LE-MSH, requirements R-MSH-1 to R-MSH-12; 18 layer-3 modules) books the node: 452.2 g and 17.4 W at the 12 V rail. Two checks are added, both PASS: X-38 (mesh node mass: `msh` against `mass`'s composed parts and `mfg`'s BOM rows 26ELE-787 to 789) and X-39 (mesh node mean load at the 12 V rail: `msh` against `sys`'s load row and phase load). Counts: 42 checks (PASS 16, FAIL 26), 7 S-2 shadows, 33 live in total; the 26 X FAILs are unchanged (22 ADJUDICATED, 3 REQUIREMENT, 1 OPEN DESIGN FAILURE). The node moves the station-time count to 4 strings, which breaks the launcher ceiling, so the string closure changed in substance: see the governing statement below, X-7 and X-9.

Revision 6 (2026-10-07, nose relief flap): `lam` now proposes a latched relief flap (R-LAM-LE-9, 12 cm^2). X-25 (area) turns PASS, a new check X-25b (flap site) is FAIL and is now the one OPEN DESIGN FAILURE (design failure 8 stays open); shadow 7 (`idn` `ROUTE_FACTOR`) is added. Counts: 40 checks (PASS 14, FAIL 26), 7 S-2 shadows, 33 live in total. The reasoning is in `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md`. The revision 7 run prints 42 checks; earlier counts in this file (40 in revision 6, 39 in revision 5) are superseded.

Revision 5 (2026-10-06, identification set): two checks added, both PASS. X-36: identification set mass, `idn` build-up (179.7 g) against `mass`'s composed parts and `mfg`'s BOM rows 26ELE-781 to 786. X-37: identification set mean load at the 12 V rail, `idn` (1.36 W) against `sys`'s load row and phase load. The live FAIL count stays 26. Headline figures in this document were moved to the rev 10 closure (62.688 kg, +0.123 kg launcher margin, 3.376 h, hotel at EMCON-0/1/2/3 94.4/113.2/158.1/270.5 W); detail rows that quote second-order values (loft static margin, tray arms, energy) are as of the run named in the source line, and `audit_crosscheck.py` is the live reference.

Changes from revision 3, values carried to revision 7: the closure values in X-7 and X-8 (`mass.STRINGS_COMPOSED` 3, `mass.MTOW_COMPOSED` and `mfg.BOM_MASS` 62.688 kg), X-9 (`ops.T_STATION_H` 3.328 h, `mass.T_ONSTATION_COMPOSED` 3.3763 h), X-10 (`sys.HOTEL_SYS_W` 158.1 W), X-11 (`ops` cycle 4.629 h), X-24 (`mass.COMPOSED['x']` 1.48487 m) and X-24b (`mass.SM_AFT_COMPOSED` 0.1402 MAC), and the S-2 line numbers of `mass` (899) and `mfg` (650, `M_FWD_MODULE` 2.70293 kg). X-7b still passes: the `ops` corner case scaled to the catapult gate equals the ceiling at the composed 62.688 kg.

Disposition of the 26 live X checks after adjudication: **22 ADJUDICATED, 3 REQUIREMENT, 1 OPEN DESIGN FAILURE** (unchanged). The seven S-2 shadows are classified in section 3 (six ADJUDICATED, one REQUIREMENT). **One convention for open design failures:** the audit disposition counts exactly one, the nose relief flap site (X-25b; the vent area, X-25, now passes on paper). The roll-rate crossover rule (X-19) is carried as an acceptance-basis item, not as an audit FAIL and not as an open design failure. The pylon base separation result is prose (section "Pylon base"), not an audit id.

**The governing statement.** Layer 1 (`pd`) closed the aircraft at 4 forward strings, 61.412 kg, 5,170 Wh, 3.92 h. `mass` re-ran layer 1's closure on the composed statement, in which every layer-3 build-up is substituted exactly once (71 parts, 67 substituted, 0 unclaimed or doubled, zero-substitution sweep error 0.0e+00). On that statement 4 strings weigh 63.657 kg, 0.845 kg over the launcher ceiling. **Owner rule 2026-10-06** (`mass.USER_RULING`, `STRINGS_RULE` 'station-time floor first'): adopt the fewest strings that hold the F.7LE station-time floor, provided they fit `loft`'s well, stay at or under the launcher ceiling and hold the CG gate. With the mesh node (0.452 kg, 17.4 W) the station-time count is 4 strings (63.657 kg, 3.456 h, +130 s over the 3.42 h floor), and it breaks the ceiling, so the rule cannot be met: the count that holds the floor does not fit the launcher. The rule's old fallback went straight to the mass match, 1 string, 3.210 h, 754 s short of the floor: a cliff. Revision 7 changes the fallback (`mass.py`, `CEIL_RULE_APPLIES`, `STATION_PRIORITY`): when the floor cannot be held under the ceiling, adopt the most strings the launcher accepts. That selects **3 forward strings (12S21P)** again. **The fallback is a package decision of 2026-10-07 extending the 2026-10-06 ruling; the owner must confirm it.** The 3-string composed statement governs aircraft mass and endurance (`mass` page):

| Quantity | Layer 1 (`pd`) | Composed (`mass`) |
|---|---|---|
| Forward strings | `pd.DP_NOSE` = 4 | `mass.STRINGS_COMPOSED` = 3 |
| MTOW | `pd.MTOW` = 61.412 kg | `mass.MTOW_COMPOSED` = 62.688 kg |
| Usable energy | `pd.E_USABLE_WH` = 5,170 Wh | 4,935 Wh |
| Time on station | `pd.T_ONSTATION` = 3.924 h | `mass.T_ONSTATION_COMPOSED` = 3.376 h (floor 3.42 h NOT met, -157 s) |
| Aft static margin | `pd.SM_AFT` = 0.1641 MAC | `mass.SM_AFT_COMPOSED` = 0.1402 MAC |
| Full-set CG | `pd.X_CG` = 1.4734 m | `mass.COMPOSED['x']` = 1.4849 m (26.96% MAC) |
| Launcher margin at the corner | +1.400 kg | +0.123 kg |
| Keel shift (`loft`) | 45 mm at 4 strings | 20 mm |

**R-mass-LE-5 (station time) is NOT MET:** 3.376 h is 157 s (about 1.3%) under the 3.42 h floor (revision 9: +226 s over it). **R-mass-LE-9 (growth reserve) is NOT MET:** the station-time gate is -0.538 kg, so the first gate to run out is the station-time floor, then the launcher ceiling (+0.123 kg). The mesh node is the change: 0.452 kg and 17.4 W of hotel load, about 245 s of station time by itself (14.1 s per watt; `msh` page). **R-mass-LE-4 (mass match to the 26E) is NOT MET as an owner-accepted deviation:** 62.688 kg is +1.116 kg over the 26E's 61.573 kg (revision 9: +0.631 kg), so the 26E's qualified load cases must be re-qualified at 62.688 kg. **Rejected alternative:** the mass-matched 1-string closure (12S19P, 4,465 Wh, 60.751 kg, -0.821 kg against the 26E, ceiling margin +2.060 kg) flies 3.210 h, 754 s short of the floor, with a station-time gate of -2.574 kg and aft SM 0.0994. The 4-string station-time count (12S22P, 5,170 Wh, 63.657 kg, 3.456 h) is not adopted: ceiling -0.845 kg. `pay`'s own first-order bookkeeping (`pay.DP_NOSE_PAY`) still prints a 2-string mass-match result ("2 forward string(s) come out") on layer 1's chain; it is not the aircraft. **Options considered (recommendation first; option 1 was confirmed by the owner on 2026-10-07):** (1) accept 3.376 h and confirm the ceiling-count fallback; (2) raise the launcher ceiling by 0.85 kg, or take mass out elsewhere, to hold the floor at 4 strings; (3) cut the node's draw (it cannot reach the floor at 3 strings even at the 8 W floor: about -11 W is needed and the node's floor alone costs 113 s); (4) relax the floor. Layer 1 and layer 2 are frozen and are not edited; the 4-string figures they publish are recorded here as superseded.

**Rule for the 4-string items.** Modules built at layer 1's 4 strings or mass (`install` at `P_NOSE` = 4, `sd` tray load `M_FWD_TRAY` 4.271 kg, `lam` hangers and pads sized at `P_NOSE`, `loft` with `DP_LOFT == pd.DP_NOSE` and a 45 mm shift, plus `env`, `sys` and `prop` on layer 1's state) are not edited. Each is an upstream finding to re-run at 3 strings; section 4 lists them. `mass` already re-scales the forward module, the tray structure, the keel shift (20 mm) and the recovery to 3 strings inside its statement, so the aircraft numbers above do not wait on those re-runs. `ops` reads the composed station time, the 21P pack and `ops.MTOW_COMPOSED` (62.69 kg on the launcher, the sortie and the recovery field; its climb and descent energies are still layer 1's mission at `pd.MTOW` 61.41 kg and are labelled so); `mfg` builds the BOM on the composed statement; `rec` uses `loft`'s belly and holds the fuse to the iced ultimate.

## 1. Cross-module checks X-1 to X-39 (the audit's own order: X-35 to X-39 follow X-19c)

Values are printed as `symbol = value unit`. Disposition vocabulary: **ADJUDICATED** (one module's number governs, with a reason from the models), **OPEN DESIGN FAILURE** (no model closes it; the design must change or be re-proven), **REQUIREMENT** (the models agree it needs a test or a rule that is issued, and the number cannot be settled in code).

### X-1 Harness delta mass (FAIL)
- Values: `pd.M_HARNESS_DELTA` = 0.45 kg (ASSUMED, 6 coax runs); `sys.HARNESS_ADDED_KG` = 1.99411 kg; `pay.M_HARNESS_DELTA` = 1.57372 kg. Information: `sys.HARNESS_REMOVED_KG` = 0.443798 kg; `install.M_NOSE_BUS + M_TIE` = 0.413225 kg. Worst spread 1.544 kg (77.43%).
- Adjudication (`mass.ADJUDICATIONS` item 8): claimed once, `sys`'s. Like for like, the 9 `sys` runs matched to `pay`'s runs weigh 1.7712 kg against `pay`'s 1.5737 kg (+0.197; `pay` builds 10 runs, `sys` 15); `sys` carries 6 runs `pay` lacks (0.2229 kg: Ethernet, FC link, BMS sense, shoe inhibit, belly C2, forward-module link) and credits the 9 runs the swap removes (-0.4438 kg); `pay` credits none. `install`'s bus is a subset of `sys`'s power runs. Net on the aircraft: `sys` 1.5503 kg against `pay` 1.5737 kg. Rejected: `pay` and `install` (1.9869 kg of claims), and `pd`.
- Disposition: **ADJUDICATED**. R-mass-LE-7 (weigh the delta as built, 1.994 kg +/-5%) stays open until an aircraft exists.
- QA note: the like-for-like comparison covers 9 of `pay`'s 10 runs; the treatment of the tenth `pay` run is not printed in `mass` or here, so the +0.197 kg is not a complete run-by-run comparison. A run-by-run table of `sys` against `pay` (15 against 10 runs) settles it; the 1.994 kg claim is unaffected until then.
- Aircraft: the harness is the largest single mass finding of the derivative, +1.544 kg on the cluster row and +1.100 kg net on the two harness rows. `mass` finding F3.

### X-2 SDR core mass (FAIL)
- Values: `pd.M_SDR_CORE` = 0.85 kg (ASSUMED); `pay.M_SDR_CORE` = 1.26503 kg. Information: `mass.row_kg(COMPOSED, R_CORE)` = 0.956173 kg.
- Adjudication: `pay`'s converters, enclosure, C2 chain and RX protection stand; `pay`'s class heat sink and 1.5 mm plate are replaced by `install`'s sized sink and floor (X-3). Composed parts: SoM 0.064, C2 chain 0.076, power conditioning 0.222, sink and duct 0.115 (`install`), enclosure and fasteners 0.463, RX protection 0.016, total 0.956 kg. `pay`'s 1.265 kg is its own statement before that substitution.
- Disposition: **ADJUDICATED**.
- Aircraft: SDR core row +0.106 kg over layer 1. `pay.M_RX_PROTECTION` (0.016 kg) is in no `pay` or `pd` row and enters as a new part (PARENT-API FINDING 6).

### X-3 SDR heat sink and duct (FAIL)
- Values: `install.SDR_ALLOC_KG` = 0.15 kg (layer 1's allowance); `pay.M_HEATSINK_DUCT` = 0.326952 kg; `install.M_SDR_SINK + M_SDR_DUCT` = 0.115492 kg.
- Adjudication (item 1): `install` stands. It sizes the plate-fin sink on the tray's 38.7 W at the hot station and the 85 C case limit. `pay`'s figure is 17.8 W at 60 W/kg, a class figure in `pay`'s own words ("`install` re-sizes"). Rejected: `pay` 0.327 kg.
- Disposition: **ADJUDICATED**.
- Aircraft: the sink and duct weigh 0.115 kg, not 0.15 kg (allowance) and not 0.327 kg.

### X-4 Turret-well closure panel mass (FAIL)
- Values: `pd.M_WELL_CLOSURE` = 0.25 kg; `lam.M_PANEL` = 0.113368 kg; `loft.M_PANEL_LOFT` = 0.198609 kg; `pay.M_WELL_CLOSURE` = 0.243206 kg.
- Adjudication (item 7): `lam` stands. It lays the panel ply by ply and closes at RF 1.076; `loft`'s and `pay`'s are areal estimates. `loft`: 3.72 kg/m^2 on the 0.0534 m^2 skin it draws (0.1986 kg). `pay`: 1.89 kg/m^2 (`pay.PANEL_AREAL`, 1.894) on `pay`'s own, larger skin of about 0.0663 m^2 (0.125 kg), plus 0.118 kg of frame ring, bond and fasteners (0.2432 kg). Rejected: `loft` and `pay`, 0.4418 kg of claims.
- Disposition: **ADJUDICATED**. The panel's reserve factor is thin (1.076); the nose vent is not cut into it: `lam` proposes a separate relief flap (X-25, X-25b), and the panel stays sealed and flush.
- QA note: the `mass` page prints the 3.72 and 1.89 kg/m^2 pair against one skin area (0.0534 m^2); that sentence is wrong for `pay` and is corrected above. The areal densities are not directly comparable between `loft` and `pay` because the skins differ in area; a single drawn panel area and layup (the `lam` ply table) settles the mass, and `lam`'s RF 1.076 is the only claim here with a load case behind it.
- Aircraft: the closure panel weighs 0.113 kg, -0.137 kg against layer 1.

### X-5 Tray hanger mass (FAIL)
- Values: `lam.M_HANGERS` = 0.0742381 kg; `install.M_HANGERS` = 0.129515 kg. Information: `lam.ARM_REAL` = 0.250461 m; `install.ARM` = 0.138961 m.
- Adjudication (item 3): `lam` stands. It sizes the laminate hanger on the longer 0.250 m arm (X-14) and closes at RF 1.07 in bend. `install`'s 6061-T6 tube is gauge-bound (MS +8.7, 1.0 mm floor), so its mass is the gauge, not the load. One hanger per side exists, so the claims are alternatives, not additive. Rejected: `install` 0.1295 kg. The pads and adhesive follow the same owner (item 4: `lam` 0.0373 kg against `install` 0.0225 kg).
- Disposition: **ADJUDICATED**.
- Aircraft (`mass` parts list at 3 strings, scaled to the tray load): hangers 0.060 kg, doubler pads 0.024 kg, adhesive 0.007 kg, plus a keel-bulkhead disc doubler of 0.072 kg that `lam` adds because the bare bulkhead fails at the tray load (face RF 0.975). `install` has no such item. R-install-LE-4 still specifies a 6061-T6 hanger, which is now the rejected claim and should be reissued as the laminate.

### X-6 Forward pack module mass (FAIL)
- Values: `pd.NOSE_MODULE['m']` = 3.42108 kg; `install.NOSE_MODULE_MASS` = 3.54491 kg; `sd.M_FWD_MODULE` = 3.42108 kg. Information: `install.P_NOSE` = 4 strings; `pd.DP_NOSE` = 4 strings.
- Adjudication (item 9): `pd` and `sd` are one claim (layer 2 reads layer 1's number). `install` builds the part (holders, collectors, box, foam, film, potting), +0.124 kg over layer 1's cell-fraction rule. It is built at its module-level `P_NOSE` = 4; `mass`'s `install_module` scales it exactly at 4 and by a first-order rule elsewhere (PARENT-API FINDING 3).
- Disposition: **ADJUDICATED**.
- Aircraft: the forward module row is 2.703 kg at 3 strings (36 cells) against layer 1's 2.566 kg at the same count (+0.137 kg). `install`'s 3.545 kg is a 4-string figure and is not in the aircraft.

### X-7 Composed mass at layer 1's string count against the ceiling (FAIL)
- Values: `mass.CANDS[pd.DP_NOSE]['m']` = 63.6568 kg (must not exceed); `pd.M_LAUNCH_CEILING` = 62.8116 kg. Information: `mass.STRINGS_COMPOSED` = 3; `pd.DP_NOSE` = 4; `mass.MTOW_COMPOSED` = 62.6885 kg. Excess 0.84524 kg (1.35% of the ceiling).
- Adjudication: the ceiling is `pd`'s and is bound identically by `mass` and `ops` (X-7b PASS, three values equal to 2.1e-14 kg). On the composed statement layer 1's 4 strings do not fit under it (+0.845 kg), and also exceed the 26E's 61.573 kg by 2.084 kg. They are also the station-time count (3.456 h, +130 s over the floor), so the owner's rule (`STRINGS_RULE` 'station-time floor first', 2026-10-06) cannot be met under the ceiling. The rule's fallback, changed in revision 7 (`mass.py`, `CEIL_RULE_APPLIES`, `STATION_PRIORITY`), adopts the most strings the launcher accepts: 3, inside `loft`'s well with the 20 mm keel shift, 0.123 kg under the ceiling, CG gate held. The old fallback, the mass match (1 string, 60.751 kg), flies 3.210 h and misses the floor by 754 s: a cliff, and now the rejected alternative. 3 strings miss the floor by 157 s (R-mass-LE-5 NOT MET) and are +1.116 kg over the 26E (R-mass-LE-4 NOT MET, owner-accepted).
- Disposition: **ADJUDICATED** (the models settle that 4 strings break the ceiling and that 3 is the ceiling count). The fallback itself is a package decision of 2026-10-07, CONFIRMED by the owner on 2026-10-07 (3 strings, 157 s under the 3.42 h floor; R-mass-LE-5 and R-mass-LE-9 stay NOT MET, accepted deviation).
- Aircraft: 12S21P, 4,935 Wh, not 12S22P, 5,170 Wh. `26ELE-SPEC.md` section 2 still carries the 4-string table; the modules are the authority and this file supersedes it.

### X-7b Launcher ceiling agreement (PASS)
`pd.M_LAUNCH_CEILING` = `mass.M_CEILING` = `ops` corner case at the catapult gate = 62.8116 kg (spread 2.1e-14 kg). The `ops` value is `ops.MTOW_COMPOSED x pd26e.CAT_A_MEAN_MAX_G / LAUNCH_ROWS[2]['lc']['a_g']`: the corner launch flown at the composed 62.688 kg, scaled to the mean-g gate (a_g is linear in m). The log labels the row "ops.LAUNCH_ROWS[2] corner case at the catapult gate". No adjudication needed.

### X-8 MTOW (FAIL)
- Values: `pd.MTOW` = 61.412 kg; `mass.MTOW_COMPOSED` = 62.6885 kg; `mfg.BOM_MASS` = 62.6885 kg. Information: `mass.STRINGS_COMPOSED` = 3, `pd.DP_NOSE` = 4. Spread 1.276 kg (2.04%).
- Adjudication: `mass` and `mfg` are one statement (the BOM is the composed statement row for row). The +1.276 kg is -0.990 kg from one fewer string and +2.266 kg from the build-ups (`sys` +1.100, `msh` +0.452, `idn` +0.180, `pay` +0.159, `install` +0.139, `stab` +0.093, `rec` +0.089, `lam` +0.087, `env` -0.026, the 26E's own revisions -0.006, `dyn` -0.0004; `mass` page delta by claimant). `stab` is the 12/8 pylon base plies (X-35, section "Pylon base").
- Disposition: **ADJUDICATED**.
- Aircraft: MTOW 62.688 kg. First-article weighing band +/-5% = 59.55 to 65.82 kg (R-mass-LE-6, OPEN until built).

### X-9 Time on station (FAIL)
- Values: `pd.T_ONSTATION` = 3.92375 h; `prop.T_ONSTATION_TRIM` = 3.75168 h; `sys.T_ONSTATION_SYS_H` = 3.7961 h; `ops.T_STATION_H` = 3.32818 h; `mass.T_ONSTATION_COMPOSED` = 3.37631 h. Information: `prop.T_ONSTATION_FULL` = 3.93306 h; `sys.T_ONSTATION_DELTA_MIN` = -7.6589 min; `mass.T_FLOOR_H` = 3.42 h. Worst spread 0.596 h (15.18%, `pd` against `ops`) against 2%.
- Adjudication: the chains are different by construction. `pd` is layer 1's chain at 4 strings. `sys` adds only its 158.1 W hotel (-7.7 min). `prop` adds the BEMT, motor, ESC and pack chain, 3.933 h clean and 3.752 h with `prop`'s trim. Those three are at layer 1's mass and 4 strings. `mass`'s chain stacks every effect on the composed aircraft (`mass` page section 5): layer 1's chain 3.612 h, prop's eta 3.637, sys hotel 3.520, BEMT chain 3.501, trim 3.376 h (trim costs 7.5 min at dCD 0.00195, against 0.00249 at layer 1's state). `ops` reads that composed figure (3.38 h at zero radius) and pays the 54 Wh homeward cruise of the stand-off sortie: 3.33 h calm, 3.21 h in 10 m/s (`ops` page section 2, R-ops-LE-4). The composed 3.376 h is the only zero-radius figure with all effects and the right pack, so it governs the aircraft; `ops`'s 3.33 h is the same chain less transit and governs sortie planning and the rotation (X-11).
- Disposition: **ADJUDICATED** (which chain governs; the chains differ by construction and the models settle it). The composed 3.376 h is 157 s under the F.7LE page's 3.42 h floor: R-mass-LE-5 is **NOT MET**, and that shortfall is carried as an unmet requirement and an owner decision (X-7), not closed by this adjudication. The station-time gate is -0.538 kg (R-mass-LE-9 NOT MET; `time_gate()` secant, slope -0.0795 h/kg). The first growth gate to run out is the station-time floor, then the launcher ceiling (+0.123 kg). The next string would buy +0.080 h for +0.968 kg and breaks the ceiling (-0.845 kg). The cause is the mesh node: its mean draw of 17.4 W costs about 245 s (X-39).
- Aircraft: F.7LE should carry 3.38 h (trimmed, 3 strings, ISA, clear air, 158 W hotel), not 3.92 h; the stand-off plan is 3.33 h. Layer 1's 3.92 h and `prop`'s 3.75 h are superseded.

### X-10 Station hotel power at EMCON-2 (FAIL)
- Values: `pd.HOTEL_W` = 124.496 W; `sys.HOTEL_SYS_W` = 158.076 W (+33.6 W, 21.24%, against sys's own 2% rule). Information: `sys.HOTEL_SYS_RF26E_W` = 140.685 W.
- Adjudication: `sys`'s item build-up governs. Layer 1 holds the payload at the pack with no conversion; the payload rails cost 6.14 W and the avionics rails 3.66 W. The bracket 140.7 to 158.1 W rests on one row: `pd.HOTEL_BASE_ITEMS` carries 30 W for the receive suite where the 26E's own `sys` builds the same item at 14 W (and layer 1's cluster term already carries steering, so it may be counted twice). `sys` and `mass` carry the upper figure until `pay` replaces the row with a measurement (R-pay-LE-2, within 10% of 74.2 / 124.5 / 230.2 W). `pay` separately notes that if F.7A's 35% is PA-only, `pd.hotel_w` under-reads by 3.2 W at EMCON-2.
- Disposition: **ADJUDICATED** at 158.1 W (conservative end).
- QA note: the 158.1 W rests on one unmeasured row (the 30 W receive suite against 14 W in the 26E's own build-up); the true value lies in 140.7 to 158.1 W and 158.1 W is a bound, not a finding. By its nature this is closer to a REQUIREMENT than an adjudication. A measured receive-suite power (R-pay-LE-2) settles it; until then the 3.38 h of X-9 carries the conservative end.
- Aircraft: hotel 158.1 W in the endurance chain (X-9).

### X-11 Fleet to hold three on station (FAIL)
- Values: `pd.FLEET['n']` = 5; `sys.FLEET_SYS_SWAP['n']` = 5; `ops.N_AC_FLEET` = 6; `mass.FLEET_COMPOSED['n']` = 5 airframes. Information: `pd.FLEET['cycle']` = 5.32628 h; `ops.T_AC_CYCLE_S / 3600` = 4.62872 h.
- Adjudication: `ops` governs, as `sys` itself states ("`ops` owns the field count"). Layer 1, `sys` and `mass` use the 1.0 h swap and no availability (`mass`: cycle 4.78 h, need 4.25; `sys`: need 4.11). `ops` runs on the composed station time (3.33 h after transit, X-9) and the 21P set, adds the parent's availability (75% aircraft, 90% packs) and prices six turn options (`ops` page section 3). Adopted **option A2** (swap both modules, two technicians, 20.0 min turn; the selection rule is fewest airframes, then sets, then chargers): launch every 1.05 h, 22.8 sorties per 24 h, cycle 4.629 h, 4.39 committed at 75% gives **6 airframes**, 9 pack sets (7.72 committed at 90%, set cycle 8.14 h), **6 x 1.5 kW chargers**, 2 x 10 kVA, 68.2 L petrol and 27 crew per 24 h (R-ops-LE-6). Option A (one technician, 28.3 min) now needs 7 airframes (cycle 4.77 h); option B needs 9; charging the 21P set in place (option C) needs 11.
- Disposition: **ADJUDICATED** (6 airframes, option A).
- Revision 9 held 6 airframes with the one-technician turn (option A); at the revision 10 station time (3.33 h) option A needs 7, so the two-technician option A2 is adopted again. The 20 min turn rests on ASSUMED procedure times (X-12).
- Aircraft: no airframe change; the ground fleet is 6 airframes, not 5.

### X-12 Pack turn-round (FAIL)
- Values: `pd.T_RECHARGE_H` = 1 h (CITED); `sys.T_CHARGE_CELL_H` = 1.89848 h; `ops.CHARGE_MAIN_H` = 3.34022 h. Information: `sys.T_CHARGE_FIELD_H` = 4.49073 h.
- Adjudication: the three quantities are different operations, not three measures of one. Layer 1's 1.0 h is a pack swap time (`sys` finding 2: the cell limit of 0.5 C, 70 A needs 1.90 h even on a 3.55 kW charger, 4.49 h on the 1.5 kW field charger). `ops` adopts the swap, so the aircraft's turn is 20.0 min (option A2, two technicians) and the field kit charges packs off the aircraft: the 18P main module on the 1.5 kW charger is charger-limited at 3.34 h, the 3P forward module is cell-limited at 1.73 h. `ops` governs the pack-set cycle and count; `pd`'s 1.0 h is superseded as a recharge figure.
- Disposition: **ADJUDICATED**.
- QA note (partly settled): `ops` shows the 3.34 h charger-limited main charge covered by 9 sets on an 8.14 h set cycle with 6 chargers, so the swap is achievable on the charge side. The 20.0 min turn itself (option A2) rests on ASSUMED procedure times (20 s per fastener, 120 s module handling, 60 s panel check, two technicians). `pd`'s 1.0 h swap is still inside `mass`'s fleet of 5 (cycle 4.78 h less station 3.376 h, about 1.40 h). A swap-time measurement settles it.
- Aircraft: none. Ground: 9 pack sets and 6 chargers (21P, option A2).

### X-13 Keel forward bulkhead station (FAIL)
- Values: `sd.X_KEEL_BULKHEAD` = 0.371 m; `loft.X_KEEL_BULKHEAD_LOFT` = 0.416 m; `lam.X_CARRY` = 0.4825 m. Spread 0.1115 m (23.11%).
- Adjudication: `lam` governs because it is the frame that exists. The 26E's `lam` laid only a light ring at `sd`'s station; the frame it laid is `loft`'s pack-forward retention at 0.4825 m. `loft`'s 0.416 m is as packed at 4 strings with the 45 mm keel shift (`loft.DP_LOFT` equals `pd.DP_NOSE`); at 3 strings `mass` runs `loft` with a 20 mm shift, because the unmoved well holds only 2 strings with the tray (`loft` finding: `NOSE_P_MAX_VOLUME` 8 against 2). `sd`'s 0.371 m is `pd26e.X_NOSE_KIT_AFT`, a layer-2 reading.
- Disposition: **ADJUDICATED**. `sd.X_KEEL_BULKHEAD` is an upstream finding to re-run; `loft` re-runs at 3 strings and 20 mm.
- Aircraft: the bulkhead is at 0.4825 m. `ops` computes the nose-compartment volume (at most 21 L) to `sd.X_KEEL_BULKHEAD` (0.371 m), so it understates the compartment, which is conservative for the gas-to-volume ratio.

### X-14 Tray cantilever arm (FAIL)
- Values: `sd.TRAY_ARM` = 0.138961 m; `loft.TRAY_ARM_LOFT` = 0.108221 m; `lam.ARM_REAL` = 0.250461 m; `install.ARM` = 0.138961 m.
- Adjudication: `lam`'s 0.2505 m governs, being the real frame (X-13). `install` takes `sd`'s value (identical), `loft`'s is at 4 strings with a shifted bulkhead. At the longer arm the bare bulkhead fails (face RF 0.975) and `lam` doubles the disc; `lam`'s hanger closes at RF 1.07. `install`'s tube holds at MS +8.7 because it is gauge-bound. `sd`'s R-SD-LE-5 tray case is on the 4-string load (4.271 kg tray, 139 mm arm). At 3 strings the tray hangs 3.659 kg (`mass` upstream finding 5); by arithmetic on the printed values, 3.659 kg at 0.2505 m is 0.916 kg m against 0.594 kg m at 4 strings and 0.139 m, a moment 54% higher, so the case must be re-run rather than assumed conservative.
- Disposition: **ADJUDICATED**.
- QA note: this conflicts with the `mass` page finding that R-SD-LE-5's case "is conservative by 0.61 kg". That is true of the mass alone (4.271 kg against 3.659 kg); the moment, which governs the hanger and bulkhead, is 54% higher at the longer arm. The conflict is real in the text and is resolved here only by arithmetic on printed values. An `sd` re-run of R-SD-LE-5 at 3.659 kg and 0.2505 m settles it. `sd.TRAY_ARM`, `sd.M_FWD_TRAY`, `install.ARM` and `loft.TRAY_ARM_LOFT` are upstream findings to re-run.
- Aircraft: `lam`'s hanger, pads and bulkhead doubler as in X-5.

### X-15 Closure-panel bond flange (FAIL)
- Values: `sd.PANEL_FLANGE_MM` = 15 mm (CITED); `loft.FLANGE_MIN * 1000` = 10 mm. Information: `lam.PANEL['overlap'][0] * 1000` = 6.87931 mm.
- Adjudication: `loft`'s drawn land governs, 10 mm at the narrowest. `lam`'s need of 6.88 mm at its soak allowable (`lam.L.ADH_SOAK` = 8.15348 MPa) fits inside it (X-15b PASS, margin 3.12 mm, 31%). `sd`'s 15 mm and its margin of +7197 rest on an assumed 10 MPa (`sd.TAU_BOND_DESIGN_MPA`); `loft` restates the margin as +6892 on the available land. `lam` prices its adhesive on `sd`'s 15 mm, so its bond-line mass is conservative by the ratio of the lands and should be re-run at 10 mm.
- Disposition: **ADJUDICATED**.
- Aircraft: the flange is 10 mm; the bond closes at 6.88 mm needed.

### X-15b Bond: needed flange against the land left (PASS)
`lam.PANEL['overlap'][0] * 1000` = 6.87931 mm is under `loft.FLANGE_MIN * 1000` = 10 mm (-3.12 mm). No adjudication needed.

### X-16 Pylon fuse against the iced ultimate (FAIL)
- Values: `env.P_PYLON_V_ULT_ICED` = 45.4471 N (must not exceed); `sd.FUSE_LO` = 40.0988 N. Information: `sd.FUSE_HI` = 80.1976 N; `lam.F_BAND_LO` = 40.0988 N; `lam.F_BAND_HI` = 80.1976 N; `lam.F_PIN` = 57.3573 N; `sd.P_PYLON_V_ULT` = 40.0988 N; `env.ICE_VS_FUSE_LO` = 1.13338.
- Adjudication: `env` governs the floor. `sd` set `FUSE_LO` at the dry flight ultimate; with 80 g of ice per pylon (9 g on the pod, 71 g on three masts) after 20 min, the flight ultimate is 45.4 N, so a pin released at the band floor would let go in an iced gust. R-ENV-LE-8 raises the floor to 45.4 N. `lam`'s adopted pin (0.42 mm 6061-T6, mean 57.4 N, release band 48.3 to 66.4 N) clears it: 48.3 N is 1.06 times 45.4 N, and the band is inside [40.1, 80.2] N.
- Disposition: **ADJUDICATED**. No hardware change. X-16 stays FAIL by construction: it tests layer 2's frozen `sd.FUSE_LO` (40.0988 N), which is not edited. The derivative's own floor is tested in X-16b.
- QA note: the 1.06 margin (48.3 against 45.4 N) depends on the ASSUMED 20 min ice exposure; a longer exposure moves the iced ultimate up and the margin down. `lam`'s band attributes are still `sd`'s 40.1 to 80.2 N, so the pin's 48.3 N floor against 45.4 N is not machine-checked; a `lam` check of the pin's band floor against `env.P_PYLON_V_ULT_ICED` with its scatter settles that. R-rec-LE-5 states the band live as 45.45 N (`rec.FUSE_LO_REC`, the iced ultimate) to 80.2 N (`sd.FUSE_HI`); X-16b checks it.
- Aircraft: the pylon-fuse requirement reads 45.4 to 80.2 N (R-rec-LE-5), not 40.1 to 80.2 N. `sd`'s R-SD-LE-3 is an upstream finding to re-state.

### X-16b Pylon fuse, derivative floor against the iced ultimate (PASS)
- Values: `env.P_PYLON_V_ULT_ICED` = 45.4471 N (must not exceed); `rec.FUSE_LO_REC` = 45.4471 N (limit). Information: `rec.FUSE_HI_REC` = 80.1976 N; `sd.FUSE_LO` = 40.0988 N. a - b = 0 N.
- `rec` holds the fuse to the larger of the dry and iced ultimates, so the floor equals the iced ultimate exactly; layer 2's 40.1 N is superseded in the derivative. Equality passes the hard limit (a <= b) with zero margin: the margin to the hardware is the pin's band floor (48.3 N, X-16), not this check.

### X-17 Cold-corner heater load (FAIL)
- Values: `pd.P_CLUSTER_HEATERS_W` = 12 W (CITED); `env.EX['total']` = 44.1138 W. Information: `env.CLUSTER_NEEDED_W` = 2 W; `pay: 2 * P_GIMBAL_HEATER_W + P_DOM_HEATER_W` = 12 W.
- Adjudication: `env` governs the corner. Layer 1's cold mission charges only the 12 W cluster heaters and no pack film, no cold I^2 R, no tray heater and no pitot heat; `env` builds the whole corner at 44.1 W. The two cluster figures (`env` 2 W needed at the design mode, `pay` 12 W rated) are the cluster alone and are not in conflict with each other. `pd.MISSION_COLD` is labelled an upper bound and is not: layer 1 reads 4.26 h, `env` 4.12 h (`env` finding 2). Both are at layer 1's 4 strings and 3.92 h chain.
- Disposition: **ADJUDICATED**. The cold-corner endurance at the composed 3-string aircraft is not computed anywhere and is an upstream re-run for `env` (not a number this file will estimate).
- Aircraft: heater row is 0.109 kg (`env`); the cold corner carries 44.1 W of heater load.

### X-18 Aircraft C2 link margin at 50 km (FAIL)
- Values: `pd.LINK_MARGIN_DB_LEDGER` = 5.97 dB (CITED, key FISCHER26E_LINK_BUDGET_50KM); `sys.C2_MARGIN_50_DB` = 17.3238 dB. Information: `sys.C2_MARGIN_TRANSIT_DB` = 33.2414 dB at 8 km; `pd.LINK_RANGE_KM` = 50 km.
- Adjudication: neither number can be settled in code. The ledger's inputs are not in the package. `sys`'s Friis budget uses 915 MHz (the 26E's band, ASSUMED), 0.5 W conducted, a 2 dBi belly element, a 12 dBi GCS antenna, NF 5 dB. The same budget reproduces the ledger at 3.38 GHz, or with 11.4 dB of extra loss (belly blockage by the wing and pylons, a lower-gain antenna, a longer run). The aircraft is built to the Friis figure and the ledger figure is the worst case it must survive. This is the aircraft's own C2 link, a platform item and not the RF payload (D7 ruling 2026-10-06; S-3).
- Disposition: **REQUIREMENT** (R-sys-LE-6; `ops` must state the licensed band; an antenna range measurement decides).
- Aircraft: none now. Starlink is removed. Since revision 7 the Silvus mesh (link id 0) is the primary path and this 915 MHz link (link id 1) is the independent fallback (`msh` page; D7: no range or link figure). Beyond the nearest relay only the 915 MHz link remains (the Sten 26 chapter states the 26E-LE is deliberately Starlink-independent, which confirms the booking; LTE is not added, owner ruling 2026-10-07), and there loss of C2 is loss of the aircraft's only link (1e-03 per flight hour, 204 times the 26E's); the contingency is autonomous (R-sys-LE-9).

### X-19 Roll crossover against the admissible crossover (PASS)
- Values: `fcs.W_ROLL_XOVER` = 4.02775 rad/s (must not exceed); `sys.WC_MAX_OK_LE` = 6.0708 rad/s. Information: `sys.WC_CEILING_LE` = 6.76778 rad/s (structural rule, f_struct/5); `fcs.W_ROLL_XOVER_CEIL` = 6.30467 rad/s; `sys.WC_WANT_LE` = 21.8711 rad/s (roll-rate crossover rule, informational); `sys.WC_DESIGN_LE` = 6.0708 rad/s; `sys.WC_PREGVT_LE` = 3.26809 rad/s; `sys.WC_GRID_PICK_LE` = 3.1446 rad/s; `fcs.W_ROLL_XOVER_26E` = 5.69661 rad/s; `sys.WC_NEED_LE` = 1.00 rad/s (Level 1 Cat C floor; audit10 prints it as 1 under X-19c's 0/1 unit label; value read from the `sys` page).
- Adjudication: `sys` runs a continuous notch-width search with bisection at the 20 deg phase-budget edge, on the post-GVT band, and agrees with `fcs` to 3.71% (6.07 against 6.30 rad/s). The flown crossover of 4.03 rad/s is 33.7% under the 6.07 ceiling and inside the admissible band **1.00 to 6.07 rad/s** (`sys` page; R-sys-LE-10).
- Limits of the roll basis (what this PASS does and does not show):
  1. The floor is the Category C Level 1 roll-mode time constant, 1.0 s, 1.00 rad/s; the Category B (cruise, loiter) floor of 1.4 s, 0.71 rad/s, is reported separately. The floor is vacuous: the open-loop airframe roll-mode time constant (0.091 s, break 10.94 rad/s) beats both limits, so the band has one real gate, the 6.07 ceiling.
  2. The 6.07 rad/s is on the post-GVT band. On the pre-GVT (wider) band the same search gives 3.27 rad/s, below the flown 4.03 rad/s, so the check would fail there. The flown law rests on the ground vibration test (R-FCS-2, R-fcs-LE-2), not on this check.
  3. The crossover is a fragile number. |L| is flat at 0.955 to 1.016 over 3 to 5 rad/s. The quantity to bound is the loop gain: the structural-ceiling K_p is x1.137 the flown K_p (0.5917 against 0.5205), and a 1.5% K_p loss removes the crossing (`fcs` page; R-fcs-LE-1 carries both as measured acceptance). QA scan figures not printed on the page: crossover swings from 3.4 to 6.3 rad/s over about -1.6% to +13.7% gain; no crossover at rail exit or at the icing floor; 5.3 to 5.4 rad/s at 1.2 Vs.
  4. Basis, read in the primary documents (owner-supplied MIL-F-8785C of 5 Nov 1980 and MIL-HDBK-1797 of 19 Dec 1997): MIL-F-8785C para 3.3.1.2, Table VII p.23, Class I: Cat A 1.0 / 1.4 / 10 s, Cat B 1.4 / 3.0 / 10 s, Cat C 1.0 / 1.4 / 10 s for Levels 1 / 2 / 3; MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 [396] gives the same limits. CONFIRMED; the NASA NTRS 19860021266, FAA DOT 57625 and Cook printings now corroborate only. Category C in MIL-F-8785C is takeoff, catapult takeoff, power approach, wave-off and landing; reading the rail launch and the recovery as Cat C is this package's analogy. The handbook finds no strong evidence for letting the limit grow with airplane size (p.523-524), which supports 1.0 s without scaling, and states "Remotely piloted vehicles are not covered" (p.836), so the UAV use stays an analogy. Class I is taken by analogy for a 62 kg UAV; STANAG 4671 starts at 150 kg; the binding code below 150 kg is STANAG 4703 / AEP-83 (UL.47, UL.50.2, with UL.42 and UL.46), qualitative, with no time-constant limit. Cotting 2010 (ADA522745) and Kim 2016 (AFIT) say manned limits do not transfer directly to an autonomous UAV. Caveat: MIL-F-8785C puts reconnaissance in Cat A (1.0 s); the ISR orbit is taken as Cat B because the sensor loop, not a pilot, flies it. Cat A equals Cat C, so the floor does not move either way.
  5. Upper bound, information only: the handbook reports roll ratcheting when 1/tau_R exceeds 3 rad/s (p.533). The airframe (10.94 rad/s), the band top (6.07 rad/s) and the flown crossover (4.03 rad/s) are all above it. Ratcheting is a pilot-in-the-loop effect and the roll loop flies without a pilot, so this is a note, not a gate.
  6. The 6.30 rad/s of `fcs` at its structural gain ceiling agreeing with the 6.07 of `sys` is a consistency check at the same notch and phase edge. It is not an independent validation of the ceiling.
- Disposition: **CLOSED as a contradiction.** The ASSUMED roll-rate crossover rule (crossover at least 2 x the roll-mode break) stays NOT MET (21.87 against 6.07 rad/s, 3.6x) and is carried as informational and as an acceptance-basis item, not as an audit FAIL and not as an open design failure. The acceptance basis is the Level 1 Cat C roll-mode lag of 1.0 s (floor 1.00 rad/s) with the 6.07 rad/s structural ceiling as the real gate, which the flown 4.03 rad/s meets on the post-GVT band. Changing the basis is a decision for the operator.

### X-19b Roll crossover ceiling (PASS)
- `sys` continuous-notch ceiling 6.0708 rad/s against `fcs` crossover at its structural gain ceiling 6.30467 rad/s, spread 3.71% (tolerance 5%, not the audit's 2%). Information: `sys.WC_GRID_PICK_LE` = 3.1446 rad/s (the parent's three-point grid), `sys.WC_PREGVT_LE` = 3.26809 rad/s. This is a consistency check at the same notch and phase edge, not independent validation (X-19, limit 6).

### X-19c Roll-rate crossover rule verdicts (PASS)
- Parent rule (crossover >= 2 x break): `sys` and `fcs` both return NOT MET (verdicts 0 and 0). `sys.WC_WANT_LE` = 21.8711 rad/s and `sys.WC_NEED_LE` = 1.00 rad/s are information (printed under the check's 0/1 unit label).

### X-35 Pylon base stiffening plies: stab, mass and mfg mass (PASS)
- Values: `stab.DM_ADOPTED` = 0.0927185 kg; `mass.module_delta(COMPOSED, 'stab')` = 0.0927185 kg; `mfg` BOM item 26ELE-761 `kg0` less `lam.M_FUSE_PAIR` = 0.0927185 kg. Spread 0 kg (identical) against 0.005 kg.
- The check is a mass-equality check: the 12/8 plies are claimed once in `mass` (as a new part of the mast-gimbal row, +0.093 kg) and priced once in the `mfg` BOM (EUR 13 to 22 per aircraft: material 8.2 to 14.5, labour 5 to 7, `stab` page). It says nothing about stiffness. The first-mode and separation result is in the next section.

### X-36 Identification set mass: idn, mass and mfg (PASS)
- Values: `idn.M_SET_KG` = 0.179674 kg; `mass.module_delta(COMPOSED, 'idn')` = 0.179674 kg; `mfg` BOM items 26ELE-781 to 786 `kg0` summed = 0.179674 kg. Spread 0 kg (identical) against 0.005 kg.
- A mass-equality check: the identification set (179.7 g) is claimed once in `mass` and priced once in the `mfg` BOM (six lines). It says nothing about placement or function.

### X-37 Identification set mean load at the 12 V rail: idn, sys row, sys phase load (PASS)
- Values: `idn.ID_RAIL_W` = 1.35885 W; `sys.LOAD_LE['id'][2]['on']` = 1.35885 W; `sys.LOAD_STATION['items']['id']` = 1.35885 W. Spread 0 W (identical) against 2%.

### X-38 Mesh node mass: msh, mass and mfg (PASS)
- Values: `msh.M_SET_KG` = 0.452182 kg; `mass.module_delta(COMPOSED, 'msh')` = 0.452182 kg; `mfg` BOM items 26ELE-787 to 789 `kg0` summed = 0.452182 kg. Spread 5.6e-17 kg (identical) against 0.005 kg.
- A mass-equality check: the node set (452.2 g: node 258 g, mount 40 g, two whips with brackets 20 g each, two coax runs 42.5 g each, 12 V feed 14.4 g, Ethernet to the SDR core 14.8 g) is claimed once in `mass` (new parts of the avionics row) and priced once in the `mfg` BOM: 26ELE-787 node with mount (0.298 kg, EUR 2,673 to 8,018 from an ASSUMED USD 3,000 to 9,000, quote only), 26ELE-788 two whips (0.040 kg, EUR 27 to 80), 26ELE-789 harness M1 to M4 (0.114 kg, EUR 22 to 53).
- The check proves one claim, not which datasheet variant is the part. The booking is the standard single-band SC4400E (258 g, -40 to +85 C, 2026 datasheet revision, ruled by the owner 2026-10-07; R-MSH-11 MET). The 2021 sheet's 1134 g (set 1328 g, +876 g, more than the 0.123 kg launcher margin) and +65 C is superseded and is not a current standard variant. The purchase order names the SKU and Silvus confirms (the sheet was read through a summariser); the dual band variant would be 288 g (+30 g), not booked.

### X-39 Mesh node mean load at the 12 V rail: msh, sys row, sys phase load (PASS)
- Values: `msh.MSH_RAIL_W` = 17.3571 W; `sys.LOAD_LE['msh'][2]['on']` = 17.3571 W; `sys.LOAD_STATION['items']['msh']` = 17.3571 W. Spread 0 W (identical) against 2%.
- The booked mean draw where transmit is permitted; the position between the vendor's 8 W floor and the 26.7 W ceiling at a 2 W setting is ASSUMED, and EMCON-0 books 8 W receive-only (not tested here). Each extra watt of hotel costs 14.1 s of station time: the node costs about 245 s (floor alone 113 s). The load is inside `sys`'s 158.1 W hotel (X-10) and so inside the station time of X-9.

### X-20 SDR tray heat at EMCON-2 with the PA in the pods (FAIL)
- Values: `install.HEAT_TRAY_EMCON2_PODS_W` = 16.3727 W; `env.Q_BAY_DESIGN_W` = 16.3727 W; `pay.HEAT_BY_MODE[MODE_DESIGN]['tray']` = 17.8171 W. Spread 1.44 W (8.11%).
- Adjudication: `pay` owns the source and governs. `pay.heat_split` resolves converter loss rail by rail (`ETA_RAIL_PA` on the transmit and servo loads, `ETA_RAIL_CORE` on the receive suite and DOM standby). `install` and `env` apply one `ETA_CONV` = 0.92 to `pd.cluster_power`. The bounding case, PA in the tray, is identical in both (X-20b PASS, 38.6584 W) and so is the EMCON-3 surge (X-20c PASS, 116.565 W). `install` sizes the sink on the 38.7 W bounding case, so the 1.44 W gap is inside the sized sink and changes no hardware.
- Disposition: **ADJUDICATED**. `install` and `env` re-run on `pay.HEAT_BY_MODE` for consistency; no number in the aircraft moves.
- Aircraft: none (R-pay-LE-3: tray heat at EMCON-2 at most 17.8 W).

### X-20b, X-20c Tray heat, PA in the tray, steady and surge (PASS)
`install.HEAT_TRAY_EMCON2_W` = `env.Q_BAY_HOT_FLIGHT_W` = 38.6584 W; `install.HEAT_TRAY_SURGE_W` = `env.Q_BAY_SURGE_W` = 116.565 W. Efficiencies agree (0.92 converter, 0.35 PA). No adjudication needed.

### X-21 Motor winding, hot-day climb start (FAIL)
- Values: `install.T_WIND_HOT_FIELD_LE` = 158.817 C; `prop.WINDING[2][2]` = 156.613 C. Information: `install.THERMAL_CASES_LE[1][1]` = 500 m; `prop.WINDING[2][1]['h']` = 1,500 m; both limits `T_WIND_LIMIT_C` = 150 C.
- Adjudication: like for like the models agree. The 2.2 C spread is field elevation: `install`'s own table gives 158.8 C at 500 m and 156.6 C at 1,500 m, which is `prop`'s figure to 0.01 C. (The 26E's two models disagreed by 30 C on this item, A-46; they now agree.) Both exceed the 150 C limit, so `install`'s derate governs: torque current held to 79.2 A of 82.3 A, winding the governing limit, costing 0.65 min of the 3.68 h hot-day station (the 26E: 1.48 min).
- Disposition: **REQUIREMENT** (R-install-LE-2: current limit law carried by `sys` and `fcs`, winding thermistor telemetry; R-PROP-LE-5; a dyno run decides the winding model). X-21b (top of climb, 108.202 C) PASS.
- Aircraft: hot-day climb is current-limited to 79.2 A. `install` and `prop` run at layer 1's `pd.MTOW` (61.412 kg), 1.276 kg under the composed 62.688 kg; an upstream re-run at the composed mass is open (section 7).

### X-22 Gimbal stow time against the deployment sequence (FAIL)
- Values: `rec.T_STOW_S` = 1.2972 s (must not exceed); `26E:rec.T_SEQ` = 0.5 s. Information: `rec.T_DEPLOY_WINDOW_S` = 1.5 s; `ops.T_STOW_GIMBAL_S` = 1.2972 s; `fcs.STOW['t_stow']` = 1.2972 s; `rec.STOW_RULE['margin_s']` = 0.202802 s.
- Adjudication: the stow travel (180 degrees at 172 deg/s plus a 250 ms ramp, 1.30 s) cannot fit in the 0.5 s sequence, and it does not have to. `rec`'s window is detection 1.0 s plus sequence 0.5 s, 1.50 s to pilot-chute launch: a stow started at detection completes 0.20 s before it; started at the deployment command it would complete 0.80 s after the pilot chute. Planned recovery commands the stow 1.30 s before the deployment command. `sd`'s R-SD-LE-11 ("masts stowed before deployment") is met only by that start rule. On `loft`'s belly `rec` shows by number that the bag does **not** keep a down-pointed mast off the ground: a mast hanging straight down has its tip 123 mm below the ground at the bottom of the worst-corner stroke, and a mast at el -45 deg (R-SD-LE-11's case) reaches -85 mm against the belly plane, 35 mm below the ground at the bottom of the stroke. The stow is what clears the stroke. X-22b PASS (`pay.STOW_TOL_DEG` 2 deg inside the 24.97 deg that clears the belly).
- Settled since revision 1: the earlier text here ("the bag keeps a down-pointed mast 107 mm off the ground", "-69 mm at el -45 deg") was wrong in sign and basis (equivalent-diameter belly) and is withdrawn. The `ops` page still prints "69 mm below the belly" at el -45 deg (still on the equivalent-diameter belly; upstream, section 4).
- Disposition: **REQUIREMENT** (R-rec-LE-4: stow started at detection, travel at most 1.30 s; deployment-stow line to the gimbals as `pay`'s interlock, which also drops the PA supply).
- Aircraft: the stow command is part of the upset-recovery sequence in `fcs`; no mass.

### X-22b Stow switch window inside the belly-clear elevation (PASS)
`pay.STOW_TOL_DEG` = 2 deg against `rec.-EL_CLEAR_BELLY_DEG` = 24.9687 deg (the mast tip reaches `loft`'s belly plane at el -25.0 deg; revision 1: 28.4028 deg on the equivalent-diameter belly). No adjudication needed.

### X-23 Roll-strike angle, mast pod (FAIL)
- Values: `sd.ROLL_STRIKE_POD_LE` = 4.10423 deg; `loft.ROLL_STRIKE_POD_LOFT` = 3.49128 deg; `rec.ROLL_STRIKE_POD_STROKE` = 5.38715 deg. Information: `loft.ROLL_STRIKE_POD_CHINE` = 3.8617 deg. Worst spread 1.896 deg (35.19%).
- Adjudication: three different physical states, so the three numbers do not compete. `rec` uses `loft`'s drawn belly (z -0.1166 m). `rec`'s landing figure governs the landing event: under the bag the belly is held 50 mm up at the bottom of the worst-corner stroke, so the pod strikes at 5.39 deg. `loft`'s 3.49 deg is the bag-emptied, belly-on-ground case, which `rec` reproduces. `sd`'s 4.10 deg sits on the equivalent-diameter belly (`sd.Z_BELLY` -0.1327 m) and is superseded. Strike per landing (`rec` page): P(mast pod first, at the bottom of the stroke) 0.375 over all winds, 0.2731 inside the landing wind limit; one fuse release per 3.7 landings (1/0.2731; the page rounds to 4); 28 spare pylon pins per 100 landings. The fuse is what makes the roll safe (R-SD-LE-3, R-rec-LE-5).
- Disposition: **ADJUDICATED**. `sd.ROLL_STRIKE_POD_LE` and `sd.Z_BELLY` are upstream findings to restate.
- Aircraft: none; the fuse (X-16) carries it.

### X-23b Roll-strike angle, wing tip (FAIL)
- Values: `sd.ROLL_STRIKE_TIP_LE` = 6.53141 deg; `loft.ROLL_STRIKE_TIP_LOFT` = 5.84607 deg; `rec.ROLL_STRIKE_TIP_STROKE` = 6.69603 deg. Information: `loft.ROLL_STRIKE_TIP_CHINE` = 6.10908 deg. Worst spread 0.850 deg (12.69%).
- Adjudication: same as X-23. `rec` 6.70 deg governs the landing, `loft` 5.85 deg is the bag-emptied belly-on-ground case, `sd` 6.53 deg is on the superseded equivalent-diameter belly. Wing-tip strike per landing 0.1939 inside the wind limit.
- Disposition: **ADJUDICATED**.
- Aircraft: none.

### X-24 Full-set CG station (FAIL)
- Values: `pd.X_CG` = 1.47341 m; `loft.X_CG_PACKED` = 1.49148 m; `mass.COMPOSED['x']` = 1.48487 m. Spread 0.0181 m (1.21%, `loft` against `pd`).
- Adjudication: `mass` governs. Layer 1's arms are not reachable in the drawn aircraft (`loft` finding: `X_CG` corrected to 1.4915 m); `loft` is as packed at layer 1's 4 strings with the 45 mm shift; `mass` is mass-weighted over 48 parts at 3 strings with `loft`'s as-packed stations at the 20 mm shift (pack 0.565 m, forward module 0.325 m, SDR core 0.195 m) and `rec` re-converged (62.688 kg, canopy 61.98 m^2, bag 431 mm). The zero-substitution sweep reproduces layer 1 exactly, so the 0.011 m between `mass` and `pd` is the substitutions and the strings, not a method difference.
- Disposition: **ADJUDICATED**.
- Aircraft: CG 1.4849 m (26.96% MAC full set).

### X-24b Aft static margin (FAIL)
- Values: `pd.SM_AFT` = 0.164084 MAC; `loft.SM_AFT_PACKED` = 0.136468 MAC; `mass.SM_AFT_COMPOSED` = 0.140238 MAC. Information: `pd.SM_GATE` = 0.05 MAC. Worst spread 0.0276 MAC (16.83%, `pd` against `loft`).
- Adjudication: `mass` governs, for the reasons in X-24. The margin falls 0.024 MAC from layer 1's figure and still clears the 0.05 gate and the 0.07 design margin on every pd.FITS fit (R-mass-LE-2 MET). The worst fit is the bare frame at 28.62% MAC aft (SM 14.02%); the forward limit 25.65% (transit fit) gives SM 17.00% against the 0.30 gate (R-mass-LE-3 MET).
- Disposition: **ADJUDICATED**.
- Aircraft: aft margin 0.1402 MAC. 1 string would already close the 7% design margin (0.099).

### X-25 Nose-compartment vent area (PASS)
- Values: `ops.A_VENT_NOSE_CM2` = 8.76985 cm^2 (must not exceed); `lam.RELIEF_FLAP_AREA_CM2` = 12 cm^2 (limit); a - b = -3.23015 cm^2 (-26.9179 % of the limit). Information: `lam.M_RELIEF_FLAP_EST_KG` = 0.008 kg (flap, ESTIMATED, not booked); `lam.M_PANEL` = 0.113368 kg (panel, no cut-out).
- Adjudication: `ops` computes the hazard on the composed 21P set: the forward module's 36 cells vent 346 L of gas (9.6 L per cell) into a compartment of at most 21 L (17x); the module burns 50 s (3.32 MJ), the whole set 350 s; at one cell per 1.39 s the hot gas (600 K, ASSUMED) flows 15 L/s, and holding the closure panel under its 212 Pa limit takes 8.77 cm^2, outboard and aft (R-ops-LE-10; C_D 0.6, ASSUMED). 3 strings do not enlarge the vent (the area is set by the per-cell propagation rate and the gas per cell); they raise the gas volume (346 L against 230 L) and lengthen the event. `lam` now proposes a latched relief flap of 12 cm^2 (R-LAM-LE-9), sealed in flight, about 1.4 times the need (ASSUMED margin), and not a cut-out in the closure panel, which stays sealed and flush (R-LE-PANEL, R-loft-LE-1). The area therefore passes on paper. It is a proposal, not a built or tested part.
- Disposition: **ADJUDICATED** (the area). The site is the open item: see X-25b. The flap's mass (about 8 g) is ESTIMATED and NOT booked in `mass` or `mfg`; `ops.DELTA_PANEL_VENT` stays 0 kg. The reasoning, the options rejected and the acceptance test are in `Fischer26E-LE_NOSE-VENT-DECISION_EN-UK.md`.
- Aircraft: no change to the panel (0.113 kg, RF 1.076) or the drawing; the flap is to be drawn and booked once a site exists.

### X-25b Nose relief flap site (FAIL)
- Values: `lam.CP_MAX` = 0.6 Cp at V_D (must not exceed; layer 2's belly band); `lam.CP_RELIEF_SITE_MAX` = 0.4 Cp at V_D (limit); a - b = 0.2 Cp at V_D (50 % of the limit). Information: `lam.P_RELIEF_NOM_MAX` = 176.742 Pa (highest nominal opening pressure); `sd.P_PANEL_LIM` = 212.09 Pa (panel limit).
- Adjudication: no model closes it. The panel limit (212 Pa) equals the belly suction at V_D (0.60 x q, q = 353 Pa), so a flap on the belly has no opening window: to stay shut at that suction it must open above 212 Pa, and to protect the panel it must open below 212 Pa. With the ASSUMED +/-20 % opening scatter the nominal opening pressure is at most 212.09 / 1.2 = 176.7 Pa and the low-scatter value must still exceed the flight suction, so a site may see at most 0.40 x q of outward suction at V_D. The belly band reaches 0.60. The site must be chosen by the structural lead from a measured Cp (wind tunnel, CFD with a stated method, or flight pressure taps). The package proposes the flap and the window; it does not choose the site.
- Disposition: **OPEN DESIGN FAILURE** (design failure 8 stays open). Acceptance: measured Cp at the chosen site (outward suction at V_D at most 0.40), then a blow-down test at the nominal opening pressure and at the design gas flow with the panel's pressure read.
- Aircraft: flap site, drawing and mass open. Mass about 8 g, ESTIMATED and NOT booked; the launcher margin (+0.123 kg) would absorb it, but it stays out of the weight statement and the BOM until a site and a drawing exist. The closure panel stays sealed and flush.

## Pylon base and the separation rule (stab)

This section is prose, not an audit check. The audit's X-35 is the mass-equality check above. The first-mode result comes from `fischer26ele_stab.py`, `out/pages_fischer26ele_stab.md` and `out/26ele_base_motion_spec.csv` (round 4); the audit does not recompute it.

**Rule.** The pod-on-base first mode (FE floor: E -10%, pad simply supported, worst of the three elevation poses) must be at least 2.0 x the top of the wing's first-bending band (6.41 to 7.58 Hz, full set and masts off, read live from `flutter`) = **15.16 Hz**, which holds the pod to a transmissibility of 1.33 at the band top, undamped. The 2.0 is an engineering rule (the octave rule, Steinberg, secondary), not a standard. **Adoption (margin rule):** the lightest plate/pad pair whose FE floor is at least `KD_MARGIN` = 1.10 x 15.16 Hz = **16.7 Hz**. The margin covers the transverse shear beyond `SHEAR_KD` = 0.95 on the plate's rocking stiffness (ASSUMED) and the wing-box local flexibility under the pad (not modelled).

**Model.** Plate and pad are an own Kirchhoff plate FE (Bogner-Fox-Schmit, pure Python, full laminate D, quarter model on the bolt-square symmetry lines, h 1.5 mm plate / 4 mm pad). Validation: the textbook square-plate centre-load coefficients 0.01160 (simply supported) and 0.00560 (clamped) to under 0.5%, and within 2% of an independent QA fine-mesh FE. The beam-strip models of revision 1 overstated the stiffness (4.54x on the plate, 2.80x on the pad, `stab` table 1) and are kept as cross-check columns only. The FE is a lower bound: no bolt preload or clamp-up, no plate-to-pad contact, point loads at the bolt centres. The pad is the 129.5 mm square of pad laminate only.

**Skin credit: kept uncredited (owner decision 2026-10-06).** The parent's box skin at the pylon station (1 twill ply at 45 deg per face; the pad replaces the 2 mm core, the faces stay), stacked over and under the pad with full composite action, raises the floor from 19.607 to 22.422 Hz (+14.4%) on the adopted 12/8 pair. On the 8/8 pair the same computation gives +6.1% (QA had estimated about 7%). The floor stays at the no-credit value; the +14.4% is a quantified reserve.

**Ply bond (R-STAB-LE-7).** The adopted floor assumes the 8 pad plies co-laid: one laminate, one cure, block order. R-STAB-LE-7 makes that a drawing requirement. Bounds for a secondary-bonded 4 + 4 doubler on the same FE (12/8, E -10%, pad simply supported, lowest pose):

| Pad build | FE floor, Hz | Against 19.61 Hz |
|---|---:|---:|
| co-laid, one cure (adopted) | 19.61 | +0.0% |
| co-laid plus wing skin faces (not credited) | 22.42 | +14.4% |
| bonded, full shear transfer (0.20 mm bondline) | 21.02 | +7.2% |
| bonded, adhesive G 0.70 GPa / 0.20 mm (ASSUMED, gamma method) | 20.98 | +7.0% |
| bonded, adhesive G 0.07 GPa / 0.20 mm (gamma method) | 20.65 | +5.3% |
| bonded, zero shear transfer | 12.78 | -34.8% |

Zero shear transfer breaks both the 16.68 Hz adoption floor and the 15.16 Hz separation line, and the bond's shear transfer is not inspectable after cure. A bonded doubler is a concession that re-opens R-STAB-LE-1 and R-STAB-LE-2 with coupon lap-shear stiffness (G_a / t_a at least 3.5 x 10^12 N/m^3) and a measured rocking stiffness. R-STAB-LE-7 needs the manufacturer's acceptance.

**Result: 12 plate plies and 8 wing-pad plies per pylon** (baseline 4 and 4), +92.7 g for both pylons (`stab.DM_ADOPTED` = 0.0927 kg). FE floor **19.61 Hz** at the 90 deg pose (nominal 20.58, ceiling 24.42), 2.59 x the wing band top, 1.29 x the 15.16 Hz line and 1.18 x the 16.7 Hz adoption level. Rocking stiffness of one base at the floor 534 N m/rad (simply supported pad); R-STAB-LE-2 asks at least 481 N m/rad measured. Handover ceiling for a gimbal-loop crossover: floor/5 = **3.92 Hz** (24.6 rad/s); the 5x ratio has no source found and is accepted by the owner as an assumption for prototype tuning (2026-10-06).

**Baseline.** The 4/4 base has an FE floor of **4.85 Hz** (nominal 5.11, ceiling 5.68), 0.64 x the wing band top: the pod mode sits **below** the wing band, not above it, and the wing line sweeps toward it. Revision 1's strip figure (9.8 Hz, 1.29x) is withdrawn.

| Plate / pad plies | FE floor, Hz | Nominal, Hz | Ceiling, Hz | Added g (pair) | Against the 16.7 Hz adoption level |
|---|---:|---:|---:|---:|---|
| 4 / 4 (baseline) | 4.8 | 5.1 | 5.7 | 0.0 | fails: below the wing band |
| 8 / 4 | 8.5 | 9.0 | 11.7 | 22.8 | fails |
| 12 / 4 (first-pass choice) | 9.6 | 10.1 | 14.2 | 45.6 | fails |
| 8 / 8 (revision 1 choice) | 13.5 | 14.2 | 15.7 | 69.9 | fails, under the 15.16 Hz line |
| 8 / 12 | 14.6 | 15.4 | 16.4 | 117.1 | fails |
| **12 / 8 (flown)** | **19.6** | **20.6** | **24.4** | **92.7** | **met, lightest** |
| 16 / 8 | 23.0 | 24.1 | 30.2 | 115.5 | met |
| 12 / 12 | 23.7 | 24.9 | 27.0 | 139.9 | met |

**Flutter at the adopted mass.** Re-run by QA at the adopted 92.72 g (46.36 g per pylon at 45% semi-span), a QA scratch script, not a module output: wing first bending -0.070% to -0.077%, flutter speed -0.059% to +0.092%, `F_TARGET` -0.012 Hz. At 1.25x the adopted mass: bending -0.087% to -0.096%, flutter speed within +/-0.115%, `F_TARGET` -0.015 Hz. Negligible against the margins on the `flutter` page: wing 210.6 m/s EAS, +631% on 1.2 x V_D = 28.83 m/s EAS; tail on booms 58.3 m/s EAS, +102% (the binding case). No module re-run is needed.

**Turbulence at the pad.** The design height (1,000 m = 3,281 ft AGL) is above the 2,000 ft floor of MIL-F-8785C's medium/high-altitude model, so the spec sigmas are the Fig. 7 exceedance values: light 2.220, moderate 3.159, severe 6.624 m/s (P 1e-2 / 1e-3 / 1e-5), 2.88x, 2.05x and 2.86x the parent's 0.1 x W20 rule (0.772 / 1.543 / 2.315 m/s, kept as CSV column `rms_low_alt_sigma`). The 0.1 x W20 rule is the low-altitude model (below about 2,000 ft AGL, MIL-F-8785C para 3.8.1 p.60, with the Fig. 10/11 scale-length formulas for 10 to 1,000 ft). **Fig. 7 CONFIRMED against the primary figure:** MIL-F-8785C Fig. 7 p.49 ("Medium/High Altitude Only"; altitude axis in thousands of feet, MSL or AGL not stated), digitized at 3,281 ft, reads about 7.0 / 10.0 / 22 ft/s against the package's 7.28 / 10.36 / 21.73 ft/s, within reading accuracy. The severity mapping (light / moderate / severe to 1e-2 / 1e-3 / 1e-5) is NOT in MIL-F-8785C; it is the MathWorks mapping, and MIL-HDBK-1797 Fig. 262 reads similarly.

**Gust basis: von Karman, governed by the primary documents.** von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (`stab.GUST_GOVERNING`). MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678] both say the von Karman form shall be used where feasible, so that flying-qualities analyses are consistent with the structural analyses; 14 CFR 25.341(b), FAA AC 25.341-1 (6.3.1.2, 7.4), Moorhouse and Heffley (NASA NTRS 19870012922) and the MathWorks block documentation agree. The wing line sits far above the integral-scale break (L omega / V about 2,028 on the von Karman scale), where von Karman's omega^-5/3 tail is the more correct form and Dryden's omega^-2 falls away. **Dryden convention:** the handbook's Dryden (L_w 875 ft in its 2 L_w / pi form) is the same w spectrum as the MIL-F-8785C / MathWorks Dryden at 1,750 ft, so there is no second Dryden; the von Karman spectrum is identical in both documents. The Dryden-to-von Karman gap is real: wing-line band RMS ratio 0.47 (von Karman about 2.1x). Only the 8785C form fed 875 ft, which neither document specifies, would give 0.65. Sears is not credited because the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics also lowers; it is the lower bracket. The Liepmann form used on the page (|S| 0.42 at k = 0.76) is an approximation: QA's exact Sears function gives |S| 0.441 against the approximation's 0.416 at k = 0.76. Independent QA re-implemented the PSDs: maximum relative error 0.0.

Moderate RMS at the pad, governing (`stab` page, CSV): 2.95 m/s^2 vertical, 4.29 deg/s roll, 5.99 deg/s yaw (Dryden: 1.74, 3.55, 6.21). The wing line at moderate, vertical at the pad: von Karman quasi-steady 1.92 m/s^2 (governing, CSV `of_which_wing_line`), Dryden 0.85 m/s^2, von Karman with Sears 0.75 m/s^2. Band-limited to the wing-line window 4.81 to 9.48 Hz, von Karman over Dryden is 2.11x on vertical acceleration and 2.14x on roll rate. Accelerations are inertial, not specific force. Not covered (integrator adds): propeller orders, motor and ESC content, launch and landing shock, discrete gust steps, orbit rates (18.1 deg/s at 30 deg bank), gimbal reaction torque, q_g, r_g and u_g, antisymmetric wing and torsion modes.

**Propeller 1P (R-STAB-LE-6): DEFERRED by owner to prototype tuning (2026-10-06).** No propeller order enters the predicted mode band 19.6 to 24.4 Hz; 1P is inside the 20% guard (15.7 to 29.3 Hz) at 1,655 to 1,758 rpm: cold cruise ISA-45 1,702 rpm (28.4 Hz, +16% from the band) and cold 1.2 Vs at the station 1,655 rpm (27.6 Hz, +13%). The clearances are information; the prototype builder tunes on the prototype. The adopted pair is not changed.

**Model limits.**
- FE lower bound as above (no preload, no plate-to-pad contact); transverse shear beyond the 0.95 factor and wing-box flexibility are inside the 1.10 margin, not modelled.
- The plies must be laid in blocks (each angle repeated n/4 times in a row). Block lay equals thickness scaling exactly; a repeated unit carries 0.872 / 0.849 / 0.840 of the block D11 at n = 2 / 3 / 4, but along 45 deg the repeated unit is about 19% stiffer (QA CLT). The material is twill, unit [0,0,45,45,45,45,0,0], not UD. Block order holds only if the pad plies are co-laid with the hardpoint, required by R-STAB-LE-7.
- Transverse shear is `SHEAR_KD` = 0.95 on the plate's rocking stiffness, ASSUMED (the page states 5 to 9% more compliance, not conservative).
- The handover ratio 5 (floor / 5 = 3.92 Hz) is ASSUMED, accepted by the owner for prototype tuning.
- The wing-pad plies are a wing hardpoint layup change (`lam` MAST_HP).
- None of the tests is done: GVT (R-STAB-LE-1), base rocking test (R-STAB-LE-2), flight record of the pad (R-STAB-LE-3); R-STAB-LE-7 awaits the manufacturer's acceptance.

## 2. Structural checks

### S-1 Manifest (PASS)
All 17 `FROZEN-26E-MANIFEST.txt` entries match their files (17 of 17, 0 mismatches); no parent module exists on disk that the manifest does not pin. Full hashes are in `26ELE-BUILD-STATE.md`.
- Disposition: **ADJUDICATED** (no finding).

### S-3 D7 scope (PASS)
`test_26ele.TestScopeRule.scan` (forbidden: `eirp|antenna_gain|j_over_s|jam_range|df_accuracy|doa|pointing|tracking`) over 20 derivative modules: 0 findings.
- D7 ruling (owner delegated, decided 2026-10-06): the aircraft's own C2 datalink is a platform item, not the RF payload. The `sys.C2_LINK` keys were renamed (`radiated_power_dbm`, `ant_gain_dbi`) and `TestScopeRule.D7_KEY_ALLOWLIST` is empty (a test asserts it stays empty). The scanner flags forbidden names in identifiers, dict-key strings, subscripts, keyword arguments and `getattr` names; no known hits.
- Disposition: **ADJUDICATED** (no finding; closed).

### S-2 Literal shadows (7 counted, 110 re-derived same-name results listed as information, 2,467 numeric names examined)

`ops` does not export a module-level `MTOW`; the composed mass is `ops.MTOW_COMPOSED`. A module-level `MTOW` of the composed mass would be an eighth shadow of layer 1's `pd.MTOW` and fail the package-wide MTOW consistency tests.

## 3. The seven S-2 shadows

| # | Location | Values | Adjudication | Disposition |
|---|---|---|---|---|
| 1 | `fischer26ele_mass.py:899` `N_BISECT` | 12 against `fischer26e_mass.N_BISECT` = 16 (typed literal) | Not a design number. It sets the halvings of 2 x `DM_SPAN` (80 kg) in the growth-gate search: by arithmetic, 80 kg / 2^12 = 0.0195 kg of resolution against about 1 g for 16. The station-time gate is found by a secant step (`time_gate()`), so this bisection does not set that gate. The owner should bind `mass26e.N_BISECT` or state why it differs. The test suite's own shadow test passes, so it does not catch this; the audit's rule is stricter. | **REQUIREMENT** (code hygiene, owner `mass`; not edited) |
| 2 | `fischer26ele_mfg.py:650` `M_FWD_MODULE` | 2.70293 kg against `fischer26ele_sd.M_FWD_MODULE` = 3.42108 kg | Same name, different state: `mfg`'s is the BOM row at the composed 3 strings (X-6), `sd`'s is layer 2's 4-string module. `mfg`/`mass` govern the aircraft; `sd` is the upstream re-run. A naming collision that hides the disagreement. | **ADJUDICATED** |
| 3 | `fischer26ele_pay.py:233` `M_SDR_CORE` | 1.26503 kg against `pd.M_SDR_CORE` = 0.85 kg | The X-2 contradiction by name; `mass` composes 0.956 kg. | **ADJUDICATED** |
| 4 | `fischer26ele_pay.py:302` `M_WELL_CLOSURE` | 0.243206 kg against `pd.M_WELL_CLOSURE` = 0.25 kg | The X-4 contradiction by name; `lam`'s 0.1134 kg governs. | **ADJUDICATED** |
| 5 | `fischer26ele_pay.py:565` `M_HARNESS_DELTA` | 1.57372 kg against `pd.M_HARNESS_DELTA` = 0.45 kg | The X-1 contradiction by name; `sys`'s 1.994 kg less the 0.444 kg credit governs. | **ADJUDICATED** |
| 6 | `fischer26ele_prop.py:434` `DT_TRIM_H` | -0.181383 h against `fischer26ele_sd.DT_TRIM_H` = -0.165564 h | `sd` prices the trim on layer 1's chain (-9.9 min); `prop` on its own chain (-10.9 min). The composed trim at the composed mass, CG and speed governs: `mass` TRIM minus FULL is 3.376 h minus 3.501 h, -7.5 min (dCD 0.00195). Both are superseded for the aircraft. | **ADJUDICATED** |
| 7 | `fischer26ele_idn.py:113` `ROUTE_FACTOR` | 1.2 against `fischer26e_sys.ROUTE_FACTOR` = 1.1 (typed literal) | An ASSUMED routed-over-straight length factor chosen for the beacon harness (the boom run has bends and a service loop at each end), not derived from `sys`. Align on the first-article harness measurement; the harness mass effect is small. | **ADJUDICATED** |

Shadows 2 to 5 are the same facts already adjudicated in section 1, surfaced a second time by name; they will clear when layer 1 and layer 2 are re-issued at the composed state.

## 4. Upstream findings to re-run (not edited)

Items sized or stated at layer 1's 4 strings or mass, or on a value this audit supersedes. Each is the owning module's to re-run; none is changed here.

| Owner | Symbol | State now | Re-run at |
|---|---|---|---|
| `pd` | `DP_NOSE`, `MTOW`, `E_USABLE_WH`, `T_ONSTATION`, `X_CG`, `SM_AFT`, `HOTEL_W`, `M_HARNESS_DELTA`, `M_SDR_CORE`, `M_WELL_CLOSURE`, `NOSE_P_MAX_VOLUME`, `T_RECHARGE_H`, `LINK_MARGIN_DB_LEDGER`, `MISSION_COLD`, `FLEET` | frozen layer 1 | superseded by `mass` and `ops` (this file) |
| `sd` | `M_FWD_TRAY` 4.271 kg, `X_KEEL_BULKHEAD`, `TRAY_ARM`, `PANEL_FLANGE_MM`, `TAU_BOND_DESIGN_MPA` (10 MPa assumed against `lam`'s 8.15), `FUSE_LO`, `ROLL_STRIKE_*`, `Z_BELLY`, `CD_TRIM_CRUISE` (0.00249 against 0.00195 composed), `POD_FACE_MM` (2 mm read, `lam` laid 0.49 mm) | frozen layer 2 | tray 3.659 kg at 3 strings, arm 0.2505 m, `loft`'s belly |
| `install` | `P_NOSE` = 4, `NOSE_MODULE_MASS`, tray structure (0.275 kg against 0.084 kg allowance), `ARM`, landing down case (9.00 g ultimate on the pack against `lam`'s 6.81 g); runs at `pd.MTOW` 61.412 kg, 1.276 kg under the composed mass | 4 strings | 3 strings, 62.688 kg |
| `lam` | hangers, pads and bulkhead doubler sized on the 4-string tray; adhesive on a 15 mm flange; `PACK_LOADS` down case; MAST_HP ply table to state the 8-ply block order of the pad | 4 strings | 3 strings, 10 mm land; relief flap site and drawing (X-25b) |
| `loft` | `DP_LOFT` = `pd.DP_NOSE`, keel shift 45 mm, `X_CG_PACKED`, `SM_AFT_PACKED`, `TRAY_ARM_LOFT` | 4 strings | 3 strings, 20 mm shift (as `mass` already runs it) |
| `pay` | `DP_NOSE_PAY` still prints a first-order 2-string mass-match result on layer 1's chain (the mass match on the composed statement is 1 string, the rejected alternative); `heat_split` against `install`/`env` efficiencies | layer 1 state | `install` and `env` on `pay.HEAT_BY_MODE` |
| `ops` | station time, 21P set, hazard, launcher, sortie and recovery field on the composed 62.688 kg (`ops.MTOW_COMPOSED`; X-7b, X-9, X-11, X-25); climb (542 Wh) and descent (8.6 Wh) energies still layer 1's mission at `pd.MTOW` 61.41 kg, labelled "(layer 1)" on the page; stow text "69 mm below the belly" at el -45 deg on the old belly (`rec`: -85 mm); U-5 still quotes the 4.27 kg tray | composed, items mixed | climb and descent at 62.688 kg; stow text on `loft`'s belly |
| `rec` | on `loft`'s belly (X-23); fuse band live, 45.45 to 80.2 N (X-16b); canopy converged on its own 61.295 kg, 1.393 kg under the composed mass (`mass` re-converges at 62.688 kg, canopy 61.98 m^2, bag 431 mm) | layer 1 mass for the canopy | 62.688 kg |
| `env`, `prop`, `sys` | built on `pd.MTOW`, `pd.NOSE_MODULE`, 4 strings; `prop` 1.276 kg under the composed mass; `sys` fleet 5 on a 1.0 h swap | 4 strings | 3 strings, 62.688 kg |

## 5. What changes in the aircraft, in one place

1. **Pack:** 12S21P (18P main module plus a 3-string forward module, 36 cells), 4,935 Wh usable; the 12S22P of `26ELE-SPEC.md` section 2 is withdrawn and the mass-matched 12S19P (1 string) is the rejected alternative.
2. **Mass:** MTOW 62.688 kg; launcher margin +0.123 kg at the hot-and-high corner (peak rail 5.99 g against the 6.0 g allowable). R-mass-LE-4 NOT MET by owner-accepted deviation (+1.116 kg over the 26E's 61.573 kg; the 26E's load cases are re-qualified at 62.688 kg). Adjudication: rejected claims total 16.708 kg, of which 10.336 kg are exclusions (same-module or layer-1 figures, not competing claims) and 6.372 kg competing claims across 7 items (`mass` page).
3. **Mass rows:** harness +1.544 kg on the cluster row, 3.671 kg whole harness; SDR core 0.956 kg; closure panel 0.113 kg; forward module 2.703 kg; hangers, pads and bulkhead doubler per X-5; pylon base plies +0.093 kg (X-35); identification set +0.180 kg (X-36); mesh node set +0.452 kg and 17.4 W at the 12 V rail (X-38, X-39).
4. **Endurance:** 3.38 h (3.376 h) trimmed, clear air, ISA, 158.1 W hotel, 157 s under the F.7LE floor of 3.42 h (R-mass-LE-5 NOT MET); station-time gate -0.538 kg (R-mass-LE-9 NOT MET); the first gate to run out is the station-time floor, then the launcher ceiling (+0.123 kg). Stand-off sortie plan 3.33 h (`ops`).
5. **Balance:** aft margin 0.1402 MAC, CG 1.4849 m (26.96% MAC full set); the fits all hold gate and design margin; `loft`'s 20 mm keel shift is needed at 3 strings.
6. **Fuse:** release band 45.45 to 80.2 N (R-rec-LE-5, X-16b), pin unchanged (band 48.3 to 66.4 N); see the X-16 QA note.
7. **Pylon base:** 12 adapter-plate plies and 8 wing-pad plies per pylon, +92.7 g for both; FE floor 19.61 Hz against the 15.16 Hz line and the 16.68 Hz adoption level; pad co-laid in one cure (R-STAB-LE-7; bonded zero-shear floor 12.78 Hz); skin credit kept uncredited (+14.4%, 22.42 Hz, a quantified reserve); handover 3.92 Hz (5x ratio accepted as an assumption); flutter shift at the adopted 92.72 g negligible (QA); 1P guard deferred to prototype tuning (R-STAB-LE-6); wing-pad plies are a wing layup change. Base-motion spec on von Karman, L = 2,500 ft, no Sears credit, Fig. 7 sigmas confirmed against the primary figure.
8. **Climb:** hot-day current limit 79.2 A (computed at `pd.MTOW`, 1.276 kg under the composed mass).
9. **Recovery:** stow started at detection; roll strike 5.39 deg (pod) and 6.70 deg (tip) at the bottom of the stroke; strike per landing 0.2731 (pod) and 0.1939 (tip) inside the wind limit, one fuse release per 3.7 landings.
10. **Ground:** option A2 (both modules swapped, two technicians, 20 min turn): 6 airframes, 9 21P pack sets, 6 x 1.5 kW chargers, 2 x 10 kVA, 68.2 L petrol, 22.8 sorties and 27 crew per 24 h. Launcher at the corner: 7.02 bar(g), peak 5.99 g against the 6.0 g allowable (margin 0.012 g), tailwind at most 0.02 m/s. Nose hazard: 346 L of vent gas, 17x the compartment; vent 8.77 cm^2 (X-25).
11. **Still open:** the list in section 7.

## 6. Third-party verification

QA provenance: Fable was rate limited (HTTP 429, "Fable limit") in every round including 2026-10-06; all QA ran on Opus. Independent QA in round 4: primary-source verification of MIL-F-8785C (5 Nov 1980) and MIL-HDBK-1797 (19 Dec 1997), both supplied by the owner, by two agents; carried from earlier rounds: the independent re-implementation of the PSDs (maximum relative error 0.0), and the ECB rate and vendor price checks. 'Match' means within the stated tolerance. A source marked 'no URL located' was cited by QA but its page was not fetched for this document.

| Item | Claim in the package | Source | URL | Result |
|---|---|---|---|---|
| 6061-T6 E | 69 GPa | MMPDS (E 68.3 tension, 69.6 compression); nTop/MatWeb 68.9; Protolabs 68.3 (secondary) | https://docs.ntop.com/Product-Documentation/ntop/block-documentation/blocks/design-analysis/sample-materials/al-6061-t6.md ; https://www.protolabs.com/media/h54d0gnp/2026-026-cnc-material-data-sheet_aluminum-6061-t651_t6.pdf ; MMPDS no URL located | Match, within about 1% |
| 6061-T6 G | 26 GPa | nTop/MatWeb (secondary) | as above | Match |
| A2 bolt E | 193 GPa | standard handbook value | no page fetched | Match, unverified against a page |
| M5 stress area | 14.2 mm^2 | Engineering ToolBox citing ISO 898-1; own check 14.18 | https://www.engineeringtoolbox.com/bolt-threads-stress-d_856.html | Match |
| Beam formulas, k = 6EI(s/2)^2/l^3 | as coded | derivation | none | Derived and matched |
| CLT, block lay | block-laid D equals thickness scaling | own CLT | none | Match exactly; repeated unit D11 0.872 / 0.849 / 0.840 of block at n = 2 / 3 / 4, about 19% stiffer along 45 deg; twill 45 deg D is 0.66 D11 in block lay |
| Ply notation | QI unit written as 0, 45, -45, 90 | QA | none | Notation discrepancy: the material is twill, unit [0,0,45,45,45,45,0,0], not UD |
| Plate FE | BFS Kirchhoff plate | square-plate centre-load coefficients 0.01160 ss, 0.00560 clamped; QA fine-mesh FE | none | Match, coefficients under 0.5%, QA FE within 2% |
| Transmissibility | 1.33 at r = 0.5 | closed form | none | Match |
| Separation 2x | octave rule | Steinberg (secondary) | no URL located | Match |
| Gimbal handover 5x | f_base / 5 | none found; forum 3x; patents 'below the first mode'; Rodin 2019: active stabilisation below 5 Hz | https://www.mdpi.com/1424-8220/19/21/4800 | No source for 5x: an engineering rule, ASSUMED; owner accepted for prototype tuning (2026-10-06) |
| Roll-mode tau | Level 1 Class I: A 1.0, B 1.4, C 1.0 s | MIL-F-8785C para 3.3.1.2 Table VII p.23 (primary); MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 [396] (primary); NASA NTRS 19860021266 Table 5 (secondary) | owner-supplied PDFs; https://ntrs.nasa.gov/citations/19860021266 | CONFIRMED in both primary documents (Class I Cat A 1.0 / 1.4 / 10, Cat B 1.4 / 3.0 / 10, Cat C 1.0 / 1.4 / 10 s, Levels 1 / 2 / 3); Cat C = TO, CT, PA, WO, L, so "launch, recovery" is the package's analogy |
| Roll limit and vehicle size | 1.0 s without scaling | MIL-HDBK-1797 p.523-524, p.836 | owner-supplied PDF | Match: no strong evidence for growth with size; "Remotely piloted vehicles are not covered", so the UAV use stays an analogy |
| Roll ratcheting | information only | MIL-HDBK-1797 p.533 (1/tau_R above 3 rad/s) | owner-supplied PDF | Airframe 10.94, band top 6.07, flown 4.03 rad/s all above it; pilot-in-the-loop effect, no pilot in the loop: information, not a gate |
| Manned limits for UAVs | analogy only | Cotting 2010 (ADA522745); Kim 2016 (AFIT) | https://apps.dtic.mil/sti/pdfs/ADA522745.pdf ; https://scholar.afit.edu/etd/434 | Match: both say manned limits do not transfer directly |
| Gust basis | von Karman, L = 2,500 ft, quasi-steady, no Sears credit | MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678] (primary); 14 CFR 25.341(b); FAA AC 25.341-1; NASA NTRS 19870012922; MathWorks | owner-supplied PDFs; https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-25/subpart-C/subject-group-ECFR3e855ea22ea15d0/section-25.341 ; https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25_341-1.pdf ; https://ntrs.nasa.gov/api/citations/19870012922/downloads/19870012922.pdf ; https://www.mathworks.com/help/aeroblks/vonkarmanwindturbulencemodelcontinuous.html | Match: both primary documents require von Karman where feasible for consistency with structural analyses. QA re-implemented the PSDs, maximum relative error 0.0 |
| Turbulence clauses | continuous model forms and scale lengths | MIL-F-8785C para 3.7.1.1 / 3.7.1.2 p.47 (forms), 3.7.2.1 p.47-48 (L above 2,000 ft), 3.8.1 p.60 (low altitude) | owner-supplied PDF | Match; the round-2 clause discrepancy (3.7.2 against 3.7.3, from secondary sources) is settled by the primary text as listed |
| Dryden spectra | MIL-F-8785C form, L = 1,750 ft, kept as a column | MIL-F-8785C p.47; MIL-HDBK-1797 p.804 [678], p.805 [679] fn 14, p.808 [682]; MathWorks Dryden block | owner-supplied PDFs; https://www.mathworks.com/help/aeroblks/drydenwindturbulencemodelcontinuous.html | Match: the handbook's Dryden at L_w 875 ft (2 L_w / pi form) is the same spectrum as 8785C at 1,750 ft; band RMS ratio to von Karman 0.47 in both; 0.65 only for the 8785C form fed 875 ft, which neither document specifies |
| Fig. 7 sigma | 2.220 / 3.159 / 6.624 m/s at 1,000 m AGL (7.28 / 10.36 / 21.73 ft/s) | MIL-F-8785C Fig. 7 p.49 (primary, digitized at 3,281 ft); JSBSim FGWinds.cpp POE_Table | owner-supplied PDF; https://github.com/JSBSim-Team/jsbsim/blob/master/src/models/atmosphere/FGWinds.cpp | CONFIRMED within reading accuracy: about 7.0 / 10.0 / 22 ft/s. The figure does not state MSL or AGL; the package takes AGL |
| Severity mapping | light / moderate / severe = 1e-2 / 1e-3 / 1e-5 | MathWorks von Karman block; MIL-HDBK-1797 Fig. 262 | https://www.mathworks.com/help/aeroblks/vonkarmanwindturbulencemodelcontinuous.html | Not in MIL-F-8785C: the mapping is MathWorks'; the handbook figure reads similarly |
| Pad environment | gust band only | MIL-STD-810H 514.8 Annex D Cat 13; Rodin 2019 Sensors 19(21):4800; Gormus 2023 IJAST | https://www.mdpi.com/1424-8220/19/21/4800 ; MIL-STD-810H and Gormus no URL located | Plausible for the gust band only; propeller content dominates above about 20 Hz (in the not-covered list) |
| Roll rate per gust | 1.155 deg/s per m/s | MIL-F-8785C p_g benchmark, computed: 1.9 to 2.4 deg/s per m/s | none | Low side of the benchmark |
| Vertical accel per gust | 0.546 m/s^2 per m/s | benchmark 0.42 to 0.66 m/s^2 per m/s | none | Plausible |
| Sears function | Liepmann approximation, magnitude 0.42 at k = 0.76 | exact Sears function (QA) | none | Approximation: exact magnitude 0.441 against 0.416; not credited, lower bracket only |
| USD rate | 1.1225 USD/EUR, 2026-10-02 | ECB USD reference series | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html | Match: QA confirmed 2026-09-24 1.1367, 2026-09-25 1.1403, 2026-10-02 1.1225. The `mfg` listing still labels the rate ASSUMED until the ECB sheet is refreshed |
| Cell and motor EUR | re-based to 1.1225 from P45B USD 6.99, U11 II USD 349.90; 36 forward cells (252 in the pack); first unit 33,516 / 51,285 / 69,055 EUR (USD mid 57,568); lot-of-10 average 27,237 / 42,392 / 57,547 EUR (USD mid 47,585) | `mfg` page; vendor listings | none fetched for this document | Re-based (+68 / +113 / +159 EUR on the first unit). P45B USD 6.99 is a vendor sale price (regular USD 9.99); closed as a non-issue (owner, 2026-10-06): a low-cost part the builder sources at the best price. Information only: the regular price moves the first-unit mid by +3,536 EUR (+6.9%) |
| Flutter, pad plies | no re-run needed | QA scratch re-run at the adopted 92.72 g (46.36 g per pylon, 45% semi-span), and at 1.25x | none | Wing bending -0.070% to -0.077%, flutter speed -0.059% to +0.092%, F_TARGET -0.012 Hz; at 1.25x -0.087% to -0.096%, +/-0.115%, -0.015 Hz: negligible |

## 7. Decisions and open items

**Closed by the owner on 2026-10-06, with evidence:**

| # | Item | Decision and evidence |
|---|---|---|
| a | D7 and the C2 link keys | The aircraft's own C2 datalink is a platform item, not the RF payload (owner delegated). `sys.C2_LINK` keys renamed (`radiated_power_dbm`, `ant_gain_dbi`); `D7_KEY_ALLOWLIST` empty; S-3 0 findings (audit10) |
| b | Closure trade, strings (ruling of 2026-10-06, superseded in part on 2026-10-07; see open item 9, confirmed by the owner 2026-10-07) | 3 strings adopted (`mass.STRINGS_COMPOSED`, `STRINGS_RULE` 'station-time floor first', `USER_RULING`): 12S21P, 62.688 kg, 3.376 h, launcher +0.123 kg, aft SM 0.1402, 20 mm keel shift. With the mesh node the floor cannot be held under the ceiling: R-mass-LE-5 and R-mass-LE-9 NOT MET (-157 s, -0.538 kg); R-mass-LE-4 NOT MET, owner-accepted (+1.116 kg). 1 string (60.751 kg, 3.210 h) rejected |
| c | Co-laid against bonded pad plies | Co-laid, one cure, block order (R-STAB-LE-7); bonded zero-shear floor 12.78 Hz. The manufacturer's acceptance stays open (below) |
| d | Skin credit | Kept uncredited; floor stays 19.607 Hz; +14.4% (22.422 Hz) kept as a quantified reserve |
| e | Fig. 7 transcription | Confirmed against the primary figure digitized at 3,281 ft (about 7.0 / 10.0 / 22 against 7.28 / 10.36 / 21.73 ft/s) |
| f | P45B price basis | Low-cost part, non-issue: the builder sources it at the best price. Sale price USD 6.99 against regular USD 9.99; first-unit mid effect +3,536 EUR (+6.9%), information only |
| g | MIL originals | Both read: MIL-F-8785C (roll Table VII p.23, turbulence 3.7.1 p.45, Fig. 7 p.49) and MIL-HDBK-1797 (Table XXIV p.522 [396], p.804 [678]) |
| h | D7 scanner coverage | Scanner reads identifiers, dict-key strings, subscripts, keyword arguments and `getattr` names; no known hits |
| i | Propeller 1P guard (R-STAB-LE-6) | Deferred by owner to prototype tuning; clearances kept as information |
| j | 5x gimbal handover ratio | Accepted as an assumption for prototype tuning |

Also closed in revision 3 and unchanged: the gust basis (von Karman, now also on the primary documents); the flutter check at the adopted mass (92.72 g, QA); the `ops` launcher on the composed mass (X-7b); the fuse band in R-rec-LE-5 (45.45 to 80.2 N, X-16b).

**Open after round 4:**

1. D7: none.
2. R-STAB-LE-7, the co-laid pad cure, needs the manufacturer's acceptance (a zero-shear bond gives 12.78 Hz and breaks the 16.68 Hz adoption floor and the 15.16 Hz line).
3. `SHEAR_KD` 0.95 is ASSUMED.
4. The plate FE is a lower bound (no bolt preload, no plate-to-pad contact).
5. X-25b nose relief flap site (open design failure): the flap is proposed in `lam` (R-LAM-LE-9, 12 cm^2 against 8.77 cm^2 required, so X-25 passes on paper), but the belly cannot host it (Cp 0.60 against the 0.40 limit) and the site is open, to be chosen from a measured Cp. Not booked in mass (about 8 g, ESTIMATED); not drawn in `loft`; the closure panel stays sealed and flush. 3 strings leave the area unchanged and raise the vent gas to 346 L (17x the compartment).
6. The audit categories: 42 checks (PASS 16, FAIL 26), 7 S-2 shadows, 33 live in total; the 26 X FAILs are 22 ADJUDICATED, 3 REQUIREMENT and 1 OPEN DESIGN FAILURE.
7. `install` and `prop` run at `pd.MTOW` 61.412 kg, 1.276 kg under the composed 62.688 kg; their re-run at the composed mass is open.
8. R-mass-LE-4 (mass match to the 26E) NOT MET as an owner-accepted deviation (+1.116 kg); the 26E's qualified load cases are re-qualified at 62.688 kg.
9. **Ceiling-count fallback, CONFIRMED by the owner 2026-10-07** (X-7, X-9): with the mesh node the station-time floor cannot be held under the launcher ceiling, so the package adopts the most strings the launcher accepts (3), at 3.376 h, 157 s under the 3.42 h floor (R-mass-LE-5 NOT MET, R-mass-LE-9 NOT MET). The package decision of 2026-10-07 extends the ruling of 2026-10-06. Alternatives: raise the launcher ceiling by 0.85 kg or take mass out elsewhere (4 strings hold the floor), cut the node's draw (not enough at 3 strings), or relax the floor. R-mass-LE-5 and R-mass-LE-9 remain NOT MET (accepted deviation).
10. Mesh node (page F.LE-MSH): R-MSH-8 (hot flight, 78 C, +7 K) and R-MSH-9 (hot ground soak) OPEN, both bench; on the ground the node is powered only with transmit inhibited and the ground-support fan on the bay inlet (82 C at +3 K; 98 C at the mean draw, not permitted). R-MSH-10 (cold start) BOOKED as a ground pre-warm: the node stays off until the tray air is at or above -35 C on a ground probe (margin ASSUMED), a launch-queue line in the ATP and ops checklist, a bench cold soak proves it, a thermostat film heater is the fallback. R-MSH-11 MET: standard SC4400E, 258 g, -40 to +85 C (the 2021 sheet's 1134 g and +65 C is superseded); the purchase order names the SKU and Silvus confirms. Both encyclopedia chapters were read 2026-10-07; neither gives MAVLink routing, system ids or signing detail, so the identifier plan stays a PROPOSAL. Router reference code `toolkit/mesh_router_ref.py` (10 tests pass) is reference only, not run in SITL or on a bench, not in the 18-module build. Mean draw position between the 8 W floor and the 26.7 W ceiling is ASSUMED. D7: no range, link budget or antenna figure is computed.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
