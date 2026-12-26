---
id: "audit-26ele-completion"
title: FISCHER 26E-LE COMPLETION STATUS (revision 1)
cluster: TRANSPARENCY
source: /audits/26ele-completion.html
depends_on: ["F.LE-PD", "F.LE-SD"]
related: ["F.7LE", "audit-26e-completion", "audit-26ele-design-report"]
influences: []
status: reference
trl: 2
---

# Fischer 26E-LE: what is complete, what is not (revision 1)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

> **Revision 8–11 port (2026-11-02).** Six layer-3 modules carrying the 26E's revision 8–11 work were added:
> `nav` (navigation under GNSS denial), `wind` (wind aloft and the fleet), `modes` (flight-controller behaviour),
> `ftp` (the flight-test plan), `icd` (the interface document) and `cell` (the cell measurement), each with a page,
> plus six re-pinned claims, two test classes, a requirements register and the cell-bench reducer. The 26E's `aj`
> (anti-jamming) and `hard` (hardened configuration) of that revision were **not** built — their content is
> payload-RF performance (out of scope, D7) or a re-convergence of a frozen airframe. The build is 52 steps,
> 52 OK; 126 claims verify. The sharpest finding: the aircraft has **no fade budget against the page floor**
> (the composed station is under it at the cell's full delivery, R-mass-LE-5), and under GNSS denial it has
> **no navigation chain without a camera it does not carry** (R-NAV-LE-8). See
> `26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md` and `26ELE-BUILD-STATE.md` (revision 5).
>
> **Revision 6 (2026-11-02, the hold pattern).** The station books (`mass`, `ops`) now carry the racetrack hold the
> aircraft is planned to fly (legs along the wind, 20 deg turns at each end; the orbit is the fallback), chosen for the
> gimbal pad's base motion — steady wind has no quiet direction, but straight legs carry no commanded roll and no turn
> yaw. The booked station is **3.35 h (3.346 h), 266 s under the 3.42 h floor** (level flight 3.376 h / 157 s; the orbit
> throughout would be 3.168 h / 907 s). R-mass-LE-5 stays NOT MET, owner-accepted. `stab` now carries the orbit's rates as
> numbers; `wind` R-WIND-LE-6/7 and `modes` R-MODES-LE-9 define the behaviour and its tests. 128 claims verify. See
> `26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md` and `26ELE-BUILD-STATE.md` (revision 6).


This ledger lists the gates as run, then each module as closed or open. The parent's ledger
carried effort percentages; this one does not. Those were judgement, and every number in this
package is either a cited input or a module output, so a typed percentage has no place here.
"Closed" means a competent outside engineer could act on the module's output without asking
a question. "Open" means a computed failure, an ASSUMED input still standing, or a
disagreement with another module. Nothing here has been measured: not a cell, a coupon, a
part on a scale, a shaker, a drop or a flight.

The aircraft is the composed statement of `mass`: **62.688 kg, 3 forward strings (12S21P,
4,935 Wh), 3.38 h on station (3.376 h, -157 s against the 3.42 h floor, NOT met), aft static margin
14.02%, launcher margin +0.123 kg**. The owner's rule of 2026-10-06 (`mass.STRINGS_RULE`
'station-time floor first') asks for the string count that holds the floor. With the Silvus mesh
node (`msh`, 0.452 kg, +17.4 W) that count is 4 strings (63.657 kg, 3.456 h), which is 0.845 kg over
the 62.812 kg launcher ceiling, so the floor cannot be held under the ceiling. Rev 10 changes the
rule's fallback to the most strings the launcher accepts, which is 3 strings; **the owner confirmed
this on 2026-10-07** (section 4). The loft needs the keel bulkhead and main pack 20 mm aft. The statement
supersedes layer 1's 61.41 kg, 4 strings and 3.92 h. R-mass-LE-4 (26E mass match) is NOT MET as an
owner-accepted deviation, +1.116 kg over the 26E's 61.573 kg; R-mass-LE-5 (station time) and
R-mass-LE-9 (growth reserve, station-time gate -0.538 kg) are NOT MET. The rejected alternative is
the mass-matched 1 string (60.751 kg, 3.210 h, 754 s short of the floor).

## 1. The gates, as run for this release

| Gate | Command | Result |
|---|---|---|
| Manifest | `sha256sum -c FROZEN-26E-MANIFEST.txt` (audit S-1) | 17 entries, 0 mismatches, no parent module on disk outside the manifest |
| Build | `python3 build_all.py` (`out/build_manifest.json`) | see `26ELE-BUILD-STATE.md` section 3 |
| Claims | `python3 provable_claims.py --check` | see `26ELE-BUILD-STATE.md` section 3 |
| Audit | `python3 audit_crosscheck.py` | **33 live contradictions**: 26 cross-module (42 checks run: 16 PASS, 26 FAIL) plus 7 structural literal shadows; manifest mismatches 0; D7 scope findings 0. Exit 0 by convention: a FAIL is a finding. Listed in section 3. |
| Tests | `python3 test_26ele.py` | see `26ELE-BUILD-STATE.md` section 3 |

## 2. Per module: closed and open

| Module | Closed | Open |
|---|---|---|
| `pd` (layer 1) | Payload swap, hotel per EMCON mode, W&B, R-LE-CG closed at 4 strings (aft margin 16.41%), 1,000 m AGL mission, launch corner 5.87 g against 6.0 g, fleet screen | **Superseded by `mass`** at 3 strings. SDR core, closure panel and harness rows were ASSUMED and are replaced by `pay`, `lam`, `sys`. Gated-radiation fraction 15.2% is cited |
| `sd` (layer 2) | V-n (+4.54 g), frozen wing margins (cap +0.749, web +0.728, root lug +0.667, booms +0.232), slew torque 0.23 Nm, CD_TRIM_CRUISE 0.00249 | Crosswind 3.48 m/s against 8 (XWIND_MET False); fuse floor FUSE_LO 40.1 N below the 45.4 N iced ultimate (X-16 FAIL, adjudicated; the derivative band lives in `rec`, X-16b PASS); forward tray crash path (565 N) had no structure under it at layer 2's station; mast-pod strike 4.10 deg against `loft` 3.49 and `rec` 5.39 |
| `pay` | Payload built up row by row (4.600 kg), power and heat per mode, mounting and cabling, interlocks, out-of-band isolation margin +12.0 dB (GNSS) and +7.1 dB (C2) | Co-band C2 isolation (no filter helps); every class-part row awaits the integrator's measured mass, power, heat and out-of-band level; F.7A's 35% read as bus-to-RF (if PA-only, hotel is 127.7 W at EMCON-2) |
| `prop` | The 26E's propeller and motor hold at the new points; 3.93 h on the full chain; climb 542 Wh; corner gradient 0.106 against 0.08 | Runs at `pd.MTOW` 61.41 kg, 1.276 kg under the composed 62.688 kg; 3.75 h with trim drag; winding at the hot-and-high corner 157 C against 150 C (same class as the 26E's hot-field case); no dyno |
| `install` | Common parts hold (mount bolt MS +1.19); forward module built (3.545 kg); nose bus; tray 0.275 kg | Runs at layer 1's 4 strings and `pd.MTOW` 61.41 kg, 1.276 kg under the composed 62.688 kg; tray case 106.5 C on the +50 C ground soak against 85 C; PA heat cannot be sunk in the tray; winding 158.8 C against 150 C at the hot-field climb, derated; tray hangers sized on a 139 mm arm that `lam` finds is 250 mm |
| `dyn` | Inertias, modes at the station, slew 0.61 arcmin, servos unchanged (least margin +0.05) | Spiral diverges in 5.7 s (level 3); phugoid unstable open-loop at 1.2 Vs, held by `fcs`; power-on trim step 2.51 deg against 2 deg |
| `flutter` | Wing 210.6 m/s and tail 58.3 m/s unchanged; tail margin +102% on 1.2 V_D (28.83 m/s EAS), wing about +631%; tray hanger life 57,753 sorties on an ASSUMED S-N; pad plies at the adopted mass (QA scratch re-run, not a module output: 46.36 g per pylon at 45% semi-span, 0.336 x/c): wing bending -0.070% to -0.077%, flutter speed -0.059% to +0.092%, F_TARGET -0.012 Hz; at 1.25x (58.0 g) -0.087% to -0.096%, +/-0.115%, -0.015 Hz; pod already modelled at 0.60 kg against the 0.593 kg gimbal, no double count | Tube G is predicted, not measured (closure needs 3.85 GPa); no GVT; notch must cover both the full and the masts-off fit |
| `lam` | Nothing frozen re-laid (least RF 1.001); four new parts close (least RF 1.07, hanger bend); bulkhead doubler 0.089 kg; fuse as a 57.4 N pin | Nothing tested; 510 coupon specimens specified, none cut; the closure panel has no vent row by design; a 12 cm^2 relief flap is proposed (R-LAM-LE-9), site open (X-25b), not booked in mass |
| `loft` | Well closes flush (relief 0.00 mm); CD0 0.02306; OML is the 26E's (D5) | Layer 1's module, tray and panel stations sit below the belly line; 4 strings fit only with the keel bulkhead 45 mm aft; the unmoved well holds 2 with the tray, so the composed 3 need the 20 mm shift (`mass`); `loft`'s own tables are still at 4 strings; bond land 10 mm against `sd`'s 15 mm; belly strike 3.49 deg |
| `sys` | Hotel built item by item (158.1 W at EMCON-2 with the mesh node's 17.4 W at the rail; 94.4 / 113.2 / 158.1 / 176.3 / 270.5 W by mode, cold corner 183.3 W); nose bus fused at 10 A; harness 1.99 kg added; 48-requirement matrix; own C2 link a platform item (D7 ruling 2026-10-06, keys `radiated_power_dbm`, `ant_gain_dbi`); roll floor read in the primary MIL-F-8785C Table VII p.23 | Catastrophic 2.4e-03/FH against 1e-06; the C2 link is the only link (1e-03/FH, 204x the 26E's rate for losing both) and sits 57 mm from the forward module; the parent's roll-rate crossover rule (2 x break, 21.87 rad/s) NOT MET against a 6.07 rad/s ceiling (the flown 4.03 rad/s sits in the 1.00 to 6.07 rad/s band: floor MIL-F-8785C para 3.3.1.2 Table VII p.23 Level 1 Cat C, tau 1.0 s, launch and recovery as Cat C by analogy; Cat B floor 0.71 rad/s kept separately; see `fcs`); co-band isolation; pack cannot be recharged in 1.0 h |
| `env` | Cold corner defined (98.2 Wh heater energy per sortie); warm-up and umbilical power (476 W); icing exit time 18.58 min; iced pylon ultimate 45.45 N now carried by `rec`'s fuse band (X-16b PASS) | Forward module peaks at 88 C on the hot sortie against the cell's 60 C unless the PAs stay out of the nose bay; cluster heaters (12 W) do not cover the silent modes (81.3 W); T_CLUSTER_MIN_C -46.5 C; the 1.06 margin of the pin's 48.3 N band floor over 45.4 N rests on the ASSUMED 20 min ice exposure |
| `rec` | Converges at 6.915 kg; upset floor 413 m AGL; bag 0.773 kg at 430 mm; footprint inside the stand-off to 8.6 m/s; ground line now on `loft`'s drawn belly (-0.1166 m); R-rec-LE-5 fuse band live: hold above the larger of the dry and iced ultimates (45.45 N iced), release by sd.FUSE_HI (80.2 N), X-16b PASS | Mast pod touches at 5.39 deg of roll at the bottom of the stroke (3.49 bag empty), tip at 6.70 deg; strike probability 0.2731 (pod) and 0.1939 (tip) per landing inside the wind limit, about one fuse release per 3.7 landings, 28 spare pins per 100; a down-pointed mast tip is 123 mm below the ground at the bottom of the stroke, so the stow, not the bag, clears it (earlier prose had this wrong); gimbals must stow within 1.30 s; hang window -9.0 to -3.4 deg nose-up (R-rec-LE-11); the bag pitches the aircraft nose-up over the stroke (upstream finding); no drop test |
| `ops` | Launcher, recovery and stand-off sortie fly the composed MTOW (`ops.MTOW_COMPOSED`, 62.69 kg): corner 7.017 bar(g), 5.988 g against 6.0 g (margin 0.012 g, used up by a 0.02 m/s tailwind), DA ceiling 2,710 m standard and 2,697 m +35 K (1,522 m field), field 360 m, deployment 290 m AGL, upset floor 413 m AGL; station time 3.328 h per sortie (`mass`'s composed 3.38 h less the 54 Wh homeward cruise); X-7b PASS on the composed corner; rotation option A2 (two technicians, 20 min turn) and charging sized; hazards on the composed 21P set (23.22 MJ over 350 s) | Fleet 6 airframes, 9 pack sets, 6 chargers, 68 L and 27 crew per 24 h, 22.8 sorties a day, against layer 1's and `mass`'s 5 airframes; climb and descent (`T_CLIMB_S`, `E_CLIMB_WH`, `E_DESC_WH`) still come from layer 1's mission at 61.41 kg (labelled); shoe 5,521 N ultimate at the corner against layer 2's 5,303 N, not covered; nose vent of at least 9 cm² (8.77 cm², unchanged at 3 strings because it is flow-rate sized; 346 L of gas, 17x the at most 21 L compartment) is in no part; forward module is 3.3 MJ over 50 s beside the crew |
| `sig` | Passive RCS, IR and acoustic at 1,000 m; RF emission not modelled (D7) | All five requirements need a measurement; acoustic margin -4.6 dB at 1,000 m |
| `fcs` | Every rigid margin met (worst 48.0 deg and 8.0 dB over 16 conditions); all poles stable; reversion 470 Wh against 333 Wh | Pitch structural peak -7.11 dB against -8 dB as flown (x0.902 re-tune); roll law rests on the GVT (-5.4 dB on flutter's unmeasured band; on the pre-GVT band the same search admits only 3.27 rad/s, below the flown 4.03). Roll basis: crossover 4.03 rad/s inside the 1.00 to 6.07 rad/s band (`sys` ceiling 6.07; `fcs` at its structural gain ceiling 6.30, the same notch and phase edge, so a consistency check and not an independent one). Floor: MIL-F-8785C para 3.3.1.2 Table VII p.23 (primary, owner-supplied), Level 1 Class I Cat C tau 1.0 s (Cat A 1.0, Cat B 1.4 s; 0.71 rad/s kept separately); MIL-HDBK-1797 Table XXIV p.522 [396] the same; Cat C (TO, CT, PA, WO, L) for rail launch and recovery and Class I are analogies; the handbook finds no strong evidence for scaling with size (p.523-524) and does not cover remotely piloted vehicles (p.836); roll ratcheting above 1/tau_R 3 rad/s (p.533; airframe 10.94, band top 6.07, flown 4.03 rad/s) is information only, the loop flies without a pilot; STANAG 4671 starts at 150 kg; the binding code is STANAG 4703 / AEP-83 (UL.47, UL.50.2, UL.42, UL.46), qualitative; Cotting 2010 and Kim 2016 say manned limits do not transfer directly; reconnaissance is Cat A in MIL-F-8785C (also 1.0 s, so the floor does not move). Limits: the floor is vacuous (open-loop airframe tau about 0.09 s against 1.0 s), so the 6.07 ceiling is the real gate; \|L\| is flat at 0.955 to 1.016 over 3 to 5 rad/s and a gain loss of about 1.5% removes the crossing, so the bounded quantity is loop gain against the structural-ceiling gain (K_p x1.137, R-fcs-LE-1) |
| `idn` | Fleet identification set booked bottom-up: 179.7 g, 1.36 W mean and 7.6 W burst at the 12 V rail, per-site heat, placement and clearances, tail-mode shift -0.047 Hz; wired into `mass` (owner `idn`), `sys` (load row `id`) and `mfg` (26ELE-781 to 786, 1.25 h); R-IDN-2, 3, 4, 5, 7, 8, 9, 10 MET (7 with two 0.5 W film heaters; 8 and 9 by geometry only), R-IDN-6 OPEN (bench soak); audit X-36 and X-37 PASS; the set (0.180 kg) sits in the avionics row of the composed 62.688 kg beside the mesh node |
| `stab` | Plate and pad by an own Kirchhoff plate FE (Bogner-Fox-Schmit, validated on the square-plate coefficients 0.01160 ss / 0.00560 clamped and within 2% of QA's fine-mesh FE; beam strips overstated plate 4.54x and pad 2.80x, kept as cross-check columns). Flown base **12 adapter-plate plies and 8 wing-pad plies per pylon**, block order: FE floor 19.607 Hz (nominal 20.58, ceiling 24.42) = 2.59x the 7.58 Hz wing band top, clearing 1.10 x 15.16 = 16.68 Hz; +92.7 g for both pylons in `mass` and the `mfg` BOM (26ELE-761, X-35 PASS), EUR 13 to 22 per aircraft; handover ceiling 3.92 Hz (f/5). Skin credit QUANTIFIED, kept uncredited by owner decision: 19.607 to 22.422 Hz (+14.4% on 12/8, a quantified reserve; +6.1% on 8/8, where QA's +7% was estimated). Ply bond is requirement R-STAB-LE-7 (pad co-laid, one cure); secondary-bond brackets: zero shear 12.78 Hz (breaks 16.68 and 15.16), full transfer 21.02, adhesive 0.70 GPa (ASSUMED) 20.98, 0.07 GPa 20.65. Gust basis DECIDED: von Karman L = 2,500 ft, quasi-steady, no Sears credit, governed by the primaries (MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678]: von Karman where feasible, for consistency with structural analyses) and by 14 CFR 25.341(b), FAA AC 25.341-1, NASA NTRS 19870012922, MathWorks; Dryden kept as a column (the handbook's Dryden at L_w 875 ft is the same spectrum, no second Dryden). Fig. 7 p.49 sigmas at 1,000 m AGL 2.220 / 3.159 / 6.624 m/s, CONFIRMED against the primary figure (digitized about 7.0 / 10.0 / 22 ft/s against 7.28 / 10.36 / 21.73 ft/s); severity mapping MathWorks', not 8785C; moderate at the pad 2.95 m/s² vertical, 4.29 deg/s roll (Dryden 1.74, 3.55); light 2.07 (1.22), severe 6.19 (3.65) m/s²; wing-line band von Karman / Dryden 2.11x on a_z, 2.14x on roll; wing line moderate 1.92 m/s² (Dryden 0.85, Sears lower bracket 0.75). QA reimplemented the PSDs: maximum relative error 0.0. Flutter at the adopted mass: see `flutter` | Nothing measured: GVT (R-STAB-LE-1, 19.6 to 24.4 Hz), rocking stiffness >= 481 N m/rad (R-STAB-LE-2), flight record (R-STAB-LE-3), gimbal crossover <= 3.92 Hz (R-STAB-LE-4; the integrator's loop, D7), no servo resonance in 6.4 to 7.6 Hz (R-STAB-LE-5). **R-STAB-LE-6 DEFERRED by owner to prototype tuning (2026-10-06):** 1P inside the 20% guard (15.7 to 29.3 Hz) at cold cruise 1,702 rpm and cold 1.2 Vs 1,655 rpm, kept as information; no order in the mode band. **R-STAB-LE-7** (co-laid, one cure) needs the manufacturer's acceptance. Model limits: SHEAR_KD 0.95 ASSUMED; 5x handover ASSUMED (no source; owner-accepted for prototype tuning); FE a lower bound (no preload, no plate-pad contact) but omits wing-box flexibility under the pad; Fig. 7 altitude datum (MSL or AGL) not stated by the document, taken as AGL; Sears by the Liepmann approximation (exact \|S\| 0.441 against 0.416 at k 0.76, lower bracket about 6% low in \|S\|); accelerations inertial, not specific force; governing point differs by channel; the wing-line column adds in quadrature |
| `msh` | Silvus StreamCaster mesh node set booked part by part (0.452 kg: node 258 g, the standard single-band SC4400E, mount 40 g, 2 whips 20 g each, 2 coax runs, 12 V feed, Ethernet) at x 0.89 m with the whips on the boom tops (x 2.21 m, y +/-0.82 m); 17.4 W mean at the 12 V rail where transmit is permitted, 8 W receive-only in EMCON-0, ceiling 26.7 W, 14.1 s of station time per watt (about 245 s); wired into `mass` (avionics row), `sys` (load row) and `mfg` (26ELE-787 to 789); MAVLink 2 interface: signed stream 16.4 kbit/s, 2.2% of the 921600 baud FC to core link, link ids 0 mesh / 1 own 915 MHz / 2 USB, system id plan (a proposal); R-MSH-1 and R-MSH-10 BOOKED (cold start: ground pre-warm, node off until tray air is at or above -35 C on a ground probe), R-MSH-2 to 7, 11 and 12 MET (variant ruled: SC4400E, 258 g, -40 to +85 C); audit X-38 and X-39 PASS (page F.LE-MSH, R-MSH-1 to 12) | R-MSH-8 and 9 OPEN (bench): hot flight case 78 C against 85 C (+7 K, bracket-coupled coefficient; 124 C in still air); hot ground soak 82 C with transmit inhibited (+3 K), 98 C at the mean draw (-13 K), so on the ground the node is powered only with transmit inhibited and the ground-support fan on the bay inlet, never at the mean draw; cold switch-on is 6.5 K below the -40 C limit at the corner and is booked as a ground pre-warm (bench cold soak proves it, thermostat film heater the fallback); the 2021 sheet's 1134 g and +65 C is superseded, and the purchase order names the SKU and Silvus confirms (sheet read through a summariser); mean draw ASSUMED (50% position); mesh-loss 5 s and both-loss 30 s timeouts ASSUMED (the encyclopedia's quoted 5 to 30 s reconvergence leaves the 30 s no margin; the owner sets it after a bench measurement); no range, link budget or antenna figure (D7); both encyclopedia chapters read 2026-10-07, neither gives MAVLink routing, system ids or signing detail, so the identifier plan stays a PROPOSAL; router reference code `toolkit/mesh_router_ref.py` (10 tests pass) is reference only, not compiled for the aircraft, not run in SITL, not on a bench |
| `mass` | Composed statement 62.688 kg at 3 strings (12S21P, 4,935 Wh), converged, with the mesh node (0.452 kg) in the avionics row; owner ruling 2026-10-06 printed (`STRINGS_RULE` 'station-time floor first') and its rev 10 fallback to the ceiling count (the station-time count, 4 strings, 63.657 kg, 3.456 h, is 0.845 kg over the ceiling); every layer-1 row claimed once; adjudication total 16.708 kg (6.372 kg competing claims across 7 items plus 10.336 kg of exclusions); R-mass-LE-1 to 3, 8 and 10 MET | R-mass-LE-5 NOT MET (3.376 h, -157 s against the 3.42 h floor); R-mass-LE-9 NOT MET (station-time gate -0.538 kg, secant step `time_gate()`; the first gate to run out, then the launcher ceiling +0.123 kg); R-mass-LE-4 NOT MET, owner-accepted deviation (+1.116 kg over the 26E's 61.573 kg; the 26E's load cases re-qualified at 62.688 kg); the ceiling-count fallback awaits the owner's confirmation; 3 strings need the 20 mm keel shift; first-article weighing and harness weighing OPEN until built (R-mass-LE-6, 7); other layer-3 modules were sized at 4 strings and `pd.MTOW` 61.41 kg |
| `mfg` | BOM equals the composed statement row for row (62.688 kg; stab's 12/8 plies in 26ELE-761, material plus 0.08 h labour, EUR 13 to 22); 116-drawing tree; 92 BOM lines (26ELE-787 node, 788 whips, 789 harness; avionics group 20 lines, 5.603 kg, EUR 7,081 to 17,556); 91 acceptance lines; 252 cells; forward-module cell line 26ELE-551 (36 cells, 3 strings x 12S); first unit EUR 33,516 / 51,285 / 69,055 (lo / mid / hi; USD mid 57,568 at 1.1225), lot-of-10 average 27,237 / 42,392 / 57,547; tooling NRE EUR 8,291 to 24,054 (9 new tools EUR 7,850 to 21,400, rework of 3 modified tools EUR 441 to 2,654); cell and motor EUR prices re-based to 1.1225 USD/EUR from the parent's USD sources (P45B USD 6.99, U11 II USD 349.90): first unit +68 / +113 / +159 EUR, lot-of-10 +101 mid; the 26E column stays at the parent's 1.1367, so EUR 113 of the mid LE-against-26E change is currency; ECB rates confirmed by QA on the graph page (2026-09-24 1.1367, 09-25 1.1403, 10-02 1.1225); P45B price closed by owner ruling (information: regular USD 9.99 moves the first-unit mid +3,536 EUR); R-mfg-LE-1 to 10 pass | ATP line PAY-20 passes only with a 1.0 m/s ground-support fan (106.5 C in still air); the weighed aircraft is 1.28 kg heavier than layer 1 as published, so owners that sized the tray at 4 strings must re-run it; the mesh node's price is ASSUMED (USD 3,000 to 9,000, quote only, ITAR) and moved the first-unit mid from EUR 45,744 to 51,285; ECB daily sheet not fetched; no quote, no CAD |

Requirements by status (module tables in the design report, section 5): `mass` 5 MET
(R-mass-LE-1 to 3, 8, 10), 3 NOT MET (R-mass-LE-4 as an owner-accepted deviation; R-mass-LE-5 and
R-mass-LE-9 on the station-time floor) and 2 OPEN until built (R-mass-LE-6, 7); `msh` 8 MET, 2 BOOKED
and 2 OPEN (R-MSH-8, 9); `mfg` 10 pass; `sys` 10 open, 1 analysis-only and 1 does not comply
(R-sys-LE-11). `stab` issues
R-STAB-LE-1 to 7 as acceptance tests, with R-STAB-LE-6 (propeller 1P inside the guard) DEFERRED
by owner to prototype tuning and R-STAB-LE-7 (co-laid pad) awaiting the manufacturer's
acceptance. The other modules issue acceptance tests with no computed verdict.

## 3. Audit: the 33 live contradictions

Source: `python3 audit_crosscheck.py`. Every row is a live symbol disagreement (26 cross-module rows and one row for the 7 structural shadows); the
adjudication is in `26ELE-CROSS-AUDIT.md`. "Layer 1" rows are the 4-string layer-1 state
against the composed statement; they close when the layer-3 owners re-run at 3 strings.

| Id | Subject | Values |
|---|---|---|
| X-1 | harness delta mass | `pd` 0.45 kg, `pay` 1.57372 kg, `sys` 1.99411 kg |
| X-2 | SDR core mass | `pd` 0.85 kg, `pay` 1.26503 kg |
| X-3 | SDR heat sink and duct | `install` allocation 0.15 kg, `pay` 0.326952 kg, `install` sized 0.115492 kg |
| X-4 | closure panel mass | `pd` 0.25, `lam` 0.113368, `loft` 0.198609, `pay` 0.243206 kg |
| X-5 | tray hangers mass | `lam` 0.0742381 kg, `install` 0.129515 kg |
| X-6 | forward module mass | `pd` 3.42108 kg, `install` 3.54491 kg (both at 4 strings) |
| X-7 | composed mass at 4 strings against the ceiling | 63.657 kg against 62.8116 kg (+0.845 kg); `mass` adopts 3 strings, 62.688 kg |
| X-8 | MTOW | `pd` 61.412 kg, `mass` and `mfg` 62.688 kg (spread 1.27649 kg) |
| X-9 | time on station | `pd` 3.92375, `prop` 3.75168, `sys` 3.7961, `ops` 3.328, `mass` 3.3763 h (`ops` reads `mass`'s composed time less the homeward cruise; worst spread `pd` against `ops`, 0.595566 h) |
| X-10 | EMCON-2 hotel | `pd` 124.496 W, `sys` 158.076 W (the figure rests on an unmeasured RF-suite row: 140.685 W with that row at the 26E's own `sys` figure; closer to a REQUIREMENT than an adjudication) |
| X-11 | fleet | `pd`, `sys`, `mass` 5 airframes; `ops` 6 (on the composed 3.33 h sortie; cycle `ops` 4.62872 h against `pd` 5.32628 h) |
| X-12 | pack turn-round | `pd` 1 h (cited swap), `sys` 1.89848 h, `ops` 3.34022 h (`pd`'s 1.0 h swap still sits inside the turn-round and the fleet of 5) |
| X-13 | keel bulkhead station | `sd` 0.371, `loft` 0.416, `lam` 0.4825 m |
| X-14 | tray cantilever arm | `sd` and `install` 0.138961, `loft` 0.108221, `lam` 0.250461 m (at 3 strings the 3.659 kg tray on `lam`'s arm is 0.916 kg m against 0.594 kg m on `sd`'s case, 54% higher: re-run, do not assume `sd` conservative) |
| X-15 | closure bond flange | `sd` 15 mm, `loft` 10 mm |
| X-16 | pylon fuse against the iced ultimate, layer 2's band | 45.4471 N against sd.FUSE_LO 40.0988 N (layer 2's floor; adjudicated, `sd` is an upstream finding). The derivative's band is X-16b, which passes |
| X-17 | cold-corner heaters | `pd` 12 W, `env` 44.1138 W |
| X-18 | C2 link margin at 50 km | `pd` ledger 5.97 dB, `sys` 17.3238 dB |
| X-20 | tray heat, PA in the pods | `install` and `env` 16.3727 W, `pay` 17.8171 W (design failure 4) |
| X-21 | motor winding, hot-day climb | `install` 158.817 C, `prop` 156.613 C (different field elevations) |
| X-22 | gimbal stow | `rec` 1.2972 s against 0.5 s sequence |
| X-23 | roll-strike, mast pod | `sd` 4.10423, `loft` 3.49128, `rec` 5.38715 deg (`rec` re-run on `loft`'s drawn belly -0.1166 m; `rec`'s figure is the bottom of the stroke, `loft`'s the bag empty; spread 1.896 deg) |
| X-23b | roll-strike, wing tip | `sd` 6.53141, `loft` 5.84607, `rec` 6.69603 deg (same re-run; QA's earlier 7.11 deg estimate superseded; spread 0.850 deg) |
| X-24 | full-set CG station | `pd` 1.47341, `loft` 1.49148, `mass` 1.48487 m |
| X-24b | aft static margin | `pd` 0.164084, `loft` 0.136468, `mass` 0.1402 MAC |
| X-25b | nose relief flap site | belly suction Cp 0.60 against the largest suction a flap site may see, 0.40 (`lam`); the 212 Pa panel limit equals the belly suction at V_D, so a belly flap has no opening window; site open, to be chosen from a measured Cp (design failure 8; the one OPEN DESIGN FAILURE). X-25 (vent area: `ops` 8.76985 cm² against the 12 cm² flap `lam` proposes, R-LAM-LE-9) now passes on paper. Flap mass about 8 g, ESTIMATED, not booked |
| S-2 | literal shadows (7) | `mass` N_BISECT 12 against the parent's 16; `mfg` M_FWD_MODULE 2.70293 against `sd` 3.42108; `pay` M_SDR_CORE, M_WELL_CLOSURE, M_HARNESS_DELTA against `pd`; `prop` DT_TRIM_H -0.181383 against `sd` -0.165564; `idn` ROUTE_FACTOR 1.2 against `sys` 1.1 (ASSUMED harness factor, ADJUDICATED) |

Passing checks (16): X-7b (launcher ceiling, 62.8116 kg in `pd`, `mass` and `ops`'s corner case at the
composed MTOW), X-15b (panel bond land), X-16b (`env`'s iced ultimate 45.4471 N does not exceed `rec`'s
release-band floor 45.4471 N; band to 80.1976 N), X-19 (roll crossover: `fcs` 4.02775 rad/s does not exceed
`sys` 6.0708 rad/s), X-19b (`sys` ceiling 6.0708 against `fcs` at its gain ceiling 6.30467, 3.71% apart),
X-19c (both modules read the roll-rate crossover rule as NOT MET), X-35 (stab's 0.0927185 kg equals the
`mass` part and the `mfg` 26ELE-761 increment), X-20b and X-20c (tray heat with the PA in the tray,
`install` equals `env`), X-21b (winding at the top of climb), X-22b (stow window), X-25 (vent area: `ops` 8.77 cm² does not exceed the 12 cm² flap `lam` proposes), X-36 to X-39 (identification set and mesh node, mass and mean load). Failures 1, 2, 5, 7
of the design report are not audit rows: they are module verdicts (`sys`, `install` and `mfg`, `sd`).

**Numbering convention.** The design report numbers its eight open design failures for itself. The audit's
disposition (`26ELE-CROSS-AUDIT.md`) counts one OPEN DESIGN FAILURE: X-25b, the nose relief flap site (failure 8; X-25, the vent area, now passes on paper). The roll-rate
crossover rule (21.87 rad/s asked, 6.07 allowed) is carried as an acceptance-basis item (design failure 3), not as an
audit FAIL: X-19 passes.

**Pylon base (`stab`), prose only.** The first-mode check (FE floor against the wing band with the 1.10 margin) and the propeller-order clearance (R-STAB-LE-6) are the module's own results in section 2; they are not audit ids. X-35 is the mass-equality check.

## 4. Outstanding, in dependency order

1. Gate results for the final tree (build, claims, tests): `26ELE-BUILD-STATE.md` section 3.
2. Re-run the layer-3 owners at the composed 3 strings and 62.688 kg so that `install`, `prop`,
   `loft`, `lam`, `sd`, `env` and `sys` carry the same aircraft as `mass`, `mfg` and `ops`; they
   run at `pd.MTOW` 61.41 kg, 1.276 kg under the composed mass (`install` and `loft` at 4 strings).
   This closes most of X-1 to X-14 and X-24. `ops`'s climb and descent still read layer 1's
   mission at 61.41 kg. `loft` draws the 20 mm keel shift the 3 strings need.
3. Re-qualify the 26E's load cases at 62.688 kg: R-mass-LE-4 is NOT MET by owner-accepted
   deviation (+1.116 kg over the 26E's 61.573 kg).
4. Decide the PA location (pods or tray) and re-run `install` and `env`: failures 4 and 5.
5. Decide the C2 frequency plan and the TX inhibit for the co-band case: failure 1.
6. Roll acceptance basis (failure 3): the `sys`/`fcs` ceiling disagreement is closed (6.07 against 6.30 rad/s, X-19b); the roll-rate crossover rule stays NOT MET and cannot be met on the frozen wing; the flown law rests on the GVT (R-FCS-2, R-fcs-LE-2).
7. Choose the site of the nose relief flap and draw it in `loft`: failure 8, audit X-25b. `lam` proposes the flap (R-LAM-LE-9, 12 cm² against 8.77 cm² required, so X-25 passes on paper); the belly has no opening window (Cp 0.60 against the 0.40 limit), so the structural lead picks a site from a measured Cp. Mass about 8 g, ESTIMATED, not booked; the closure panel stays sealed and flush. The third string does not enlarge the vent (flow-rate sized) but raises the gas to 346 L, 17x the compartment.
8. Decide the crosswind requirement or the rail's training: failure 7.
9. Decide the safety objective: a SORA ground-risk case replaces the 1309 number
   (`sys`, R-sys-LE-11): failure 2.
10. Open model items (none waits on the owner): D7 none; the co-laid cure (R-STAB-LE-7) needs the
    manufacturer's acceptance (a zero-shear bond gives 12.78 Hz and breaks the 16.68 Hz and
    15.16 Hz floors); SHEAR_KD 0.95 ASSUMED; the plate FE is a lower bound (no preload, no
    plate-pad contact); the audit's 26 FAILs stand as 22 ADJUDICATED, 3 REQUIREMENT and 1 OPEN
    DESIGN FAILURE (X-25b) on 42 checks (16 PASS), plus 7 shadows: 33 in all.
11. The measurements: the cell, the boom tube G, the GVT, the pod-on-base GVT and stiffness
    test, the recovery drop test, the coupon programme, a weighed airframe, the integrator's
    measured LRU masses, power, heat and out-of-band levels (`26ELE-NOT-IN-SCOPE.md` section 3).
12. Owner decisions from the mesh node (design report section 8, items i to m). Ruled 2026-10-07:
    the ceiling-count fallback is CONFIRMED (3 strings, 3.376 h, 157 s under the floor; R-mass-LE-5
    and R-mass-LE-9 stay NOT MET, accepted deviation); the node variant is the standard single-band
    SC4400E, 258 g, -40 to +85 C (the 2021 sheet's 1134 g and +65 C is superseded); the cold start
    is a ground pre-warm; LTE is not added; Starlink stays none. Still open: EMCON-0 and the mesh
    (receive-only at 8 W as booked, or leave the mesh); the 915 MHz link (adopted, keep); node draw
    and its station-time cost (bench-measure); the purchase order names the SKU and Silvus confirms.
13. Mesh node open items: R-MSH-8 (hot flight case) and R-MSH-9 (hot ground soak, with the
    ground-support fan and transmit inhibited), both bench; a bench cold soak of the pre-warm
    rule (tray air at or above -35 C); the port and proof of the router (`toolkit/mesh_router_ref.py`
    is reference only); a two-airframe bench test of the interface with the
    Fischer 26E; firmware compile and a signed bench link.

**Closed, with the evidence.** Items closed by owner decisions and primary sources on 2026-10-06
come first.

| Item | Evidence |
|---|---|
| String-count closure (3 strings) | Owner decision 2026-10-06, `mass.STRINGS_RULE` 'station-time floor first'; rev 10 changes its basis (the node breaks the ceiling at the station-time count, so 3 strings are adopted as the ceiling count; confirmed by the owner 2026-10-07, outstanding item 12). Adopted: 3 strings, 62.688 kg, 3.376 h (-157 s), gate -0.538 kg, launcher +0.123 kg, aft margin 14.02%; R-mass-LE-5 and -9 NOT MET, R-mass-LE-4 NOT MET as accepted; 1 string (60.751 kg, 3.210 h, 754 s short) rejected |
| D7 ruling on the C2 link keys | Owner-delegated ruling 2026-10-06: C2 datalink is a platform item; keys renamed `radiated_power_dbm`, `ant_gain_dbi`; `D7_KEY_ALLOWLIST` empty; scanner flags dict keys, subscripts, kwargs, getattr names; no known hits; audit S-3 0 findings |
| MIL-F-8785C and MIL-HDBK-1797 originals | Read (owner-supplied): roll-mode limit CONFIRMED in 8785C Table VII p.23 and handbook Table XXIV p.522 [396]; von Karman where feasible (8785C para 3.7.1 p.45, handbook p.804 [678]); remotely piloted vehicles not covered (p.836), so the UAV use stays an analogy |
| Fig. 7 sigma transcription | CONFIRMED against Fig. 7 p.49 digitized at 3,281 ft: about 7.0 / 10.0 / 22 ft/s against 7.28 / 10.36 / 21.73 ft/s |
| P45B price | Closed as a non-issue by owner ruling: builder sources at best price; information only, regular USD 9.99 against the USD 6.99 sale price moves the first-unit mid +3,536 EUR |
| Propeller 1P inside the guard (R-STAB-LE-6) | DEFERRED by owner to prototype tuning (2026-10-06); clearances kept as information |
| Skin credit under the pad | Owner decision: kept uncredited; floor stays 19.607 Hz, +14.4% kept as a quantified reserve |
| 5x gimbal handover ratio | Owner accepted as an assumption for prototype tuning; still ASSUMED |
| `ops` launcher at 61.41 kg | `ops.MTOW_COMPOSED` = `mass.MTOW_COMPOSED` drives launcher, recovery and sortie; at 62.69 kg the corner is 7.017 bar(g), 5.988 g; X-7b PASS |
| Fuse band 40 to 80 N below the iced ultimate | R-rec-LE-5 holds to 45.45 N and releases by sd.FUSE_HI 80.2 N; X-16b PASS (`rec.FUSE_LO_REC` 45.4471 N); X-16 (sd.FUSE_LO) stays FAIL, adjudicated |
| Flutter checked at 35 g per pylon | QA re-run at the adopted 46.36 g per pylon and at 58.0 g (1.25x): changes under 0.12%, F_TARGET -0.012 / -0.015 Hz; wing about +631%, tail +102% governs |
| D7 scanner did not see dict keys | the scanner flags dict-key strings, subscripts, kwargs and getattr/setattr names; tests in `TestScopeRule` |
| Cell and motor prices on the parent's 1.1367 | re-based to 1.1225: first unit EUR 33,516 / 51,285 / 69,055 (at 1.1367: 30,537 / 45,485 / 60,432) |
| Pad plies co-laid or bonded, undefined | requirement R-STAB-LE-7 (co-laid, one cure); bonded brackets 12.78 to 21.02 Hz |
| Gust basis | von Karman, L = 2,500 ft, quasi-steady, no Sears credit, as the primaries require; Dryden kept as a column |

QA provenance and this round's independent checks: `26ELE-DESIGN-REPORT.md` section 9.

## 5. Known limits of this assessment

**Composition.** `mass` and `mfg` carry the composed aircraft (3 strings, 62.688 kg) and `ops` reads its station
time and flies the composed MTOW (launcher, recovery, sortie; its climb and descent are layer 1's at 61.41 kg); the other modules (`pd` and `sd` included) ran at layer 1's state (4 strings, `pd.MTOW` 61.41 kg, 1.276 kg under the composed mass). Their figures are correct for the state they were run at and are
labelled so in the design report.

**Scope.** The payload's radiating performance and employment are the integrator's (D7).
The package sizes the aircraft around the payload as mass, power, heat, mounting, cabling,
coexistence and interlocks, and says nothing about whether the payload works.

**Nothing in this package has been measured.** Everything labelled "closed" is closed at
preliminary-design fidelity: the method is appropriate, the inputs are stated, and the result
can be re-derived by running the file.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
