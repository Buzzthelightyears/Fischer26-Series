---
id: "audit-26e-design-report"
title: FISCHER 26E — DESIGN REPORT (revision 8)
cluster: TRANSPARENCY
source: /audits/26e-design-report.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.7E", "audit-26e-completion", "audit-26e-cross"]
influences: []
status: reference
trl: null
---

# Fischer 26E — design report (revision 8: denial as the design case, what the autopilot does, the wind aloft; on the revision 7 aircraft)

The document to read first. It states what the aircraft is, how the package
arrived at it, what still fails and by how much, which tests buy the most, and
what this package is and is not.

Every number below comes from a module that computes it, and the module is named.
Where two modules disagree, the adjudication in `Fischer26E - Cross Audit.md` (revision 4)
is cited as A-n. The completeness ledger is `Fischer26E - Completion Status.md`.

**The short version.** The 26E is a **flying mast**. A line of them at 3,200 m AGL
along the front extends the ground radios forward and between nodes, every node
backhauls to Delta over its own Starlink, and losing one node weakens the mesh
without cutting it. Mapping with the night-NIIRS-6 turret rides on top. The F.7E
encyclopedia describes a 29 kg aircraft holding 4 h; with every build-up in the
sizing loop, 4 h closes only at 170 kg. The operator set **1.5 h** (clear air,
ISA day) with a 5% design margin. Revision 4 added the relay transmit as a
continuous load in every phase and the fleet identification set (handover of
2026-10-06); revision 5 put the radio on tiers; **revision 6 re-converges the aircraft
on Tier B8** (an 8 W MANET radio, 43 W DC, 258 g, the Starlink Mini kept) and books the
glide-down from the drag polar. **Revision 7 is the operator's "budget heaters" decision:** the
Jetson Orin Nano (module floor −25 °C) and the Cube Orange+ (−10 °C) sit in a 5 mm foam box with a
film heater, so the package holds −40 °C ambient without a parts change (§1a). The bay adds 0.037 kg.
**Revision 8 (2026-11-01) leaves the aircraft alone and fixes what was missing around it** (§1b): satellite navigation is
denied for the whole sortie and a return to home gives the launch team away, so the package now carries a navigation chain for
the denied case, a no-RTL rally recovery, the autopilot's modes, state machine, failsafe matrix and command set, the wind the mast
stands in, the antenna pattern in the orbit, a flight-test plan, an ICD and a register of every requirement.
Re-converged, the 26E is a **65.08 kg** aircraft (`mass`
composes 65.11 kg) on a **4.70 m², 6.86 m** wing (the frozen wing stands) with a **2.75 m** pod, a **12S20P**
silicon-anode pack and a motor of **1.40×** the U11's power. It holds **1.595 h** on
station with relay and mapping both on (1.591 h on `mass`'s chain, 1.593 h on `prop`'s): the
requirement by **+0.095 h (5.7 min)**. Mesh-only, the same pack holds 1.68 h. The glide-down
is derived, not assumed: 30.8 min at V_Cmax and 94 Wh (rev 4 booked 13.3 min and 35 Wh, the
SITL sortie found it unreachable). The cell it depends on has not been measured.

**State of the package as this was written:** see `Fischer26E - Build State.md` for the gate record.

* `build_all.py` — **OK**, 40 steps, 40 OK, 0 failed, 1,758 s; all 20 module self-checks pass, 20 pages written.
* `test_26e.py` — **OK**, 66 tests, 651 s (byte-reproducibility 20 / 20).
* `provable_claims.py --check` — **203 / 203 verified**, re-pinned on the revision-7
  aircraft (seven new bay claims; no tolerance loosened).
* `audit_crosscheck.py` — 58 checks, **3 live** (C-39 / A-39 trim, C-41 / A-41 cost, C-46 / A-46 winding temperature), 55 clean.

---

## 1. How the package got here

| Revision | Requirement | MTOW | What it showed |
|---|---:|---:|---|
| F.7E table | 4 h | 29 kg | leaves 8.3 kg for everything that is not pack; the payload alone is 6.6 kg (R-PD-MASS); cruise inside the stall margin at altitude (R-PD-VC) |
| Rev 1, layer 1 | 4 h | 44.22 kg | a fixed point exists only on an announced Si-anode cell (R-PD-CELL) |
| Rev 1, composed by `mass` | 4 h | 55.24 kg | the layer-3 build-ups add 25%; 2.33 h; aft static margin −6.25% |
| Re-baseline at 2.0 h | 2.0 h | 58 → 74 → 90 kg | three passes, still growing |
| Rev 2, frozen | 1.5 h | 62.16 kg | converged 5 of 5; met 1.5 h with no margin; 20 live contradictions |
| Rev 3, frozen | 1.5 h, sized to 1.575 h | 61.57 kg (`mass` 61.61) | converged 5 of 5; +0.10 h over the requirement; 3 live contradictions |
| Rev 4, frozen | **1.5 h with relay and ID set on in every phase** | **63.39 kg** (`mass` 63.03) | converged 5 of 5; +0.100 h on the conservative chain; the role stated as a flying mast |
| Rev 5 (overlay) | same aircraft, comms architecture corrected | 63.39 kg | Orin Nano Super; MANET radio by tier (`sys.RADIO_TIERS`); the C2 placeholder was optimistic; tier hotel 111-183 W as an overlay (`relay` §3.8) |
| Rev 6, frozen | 1.5 h, Tier B8 radio in the aircraft, glide-down derived | 65.00 kg (`mass` 65.05) | converged 5 of 5 without the blade-count limit cycle; +0.099 h; descent 30.8 min / 94 Wh from the polar; A-56 closed; 3 live contradictions |
| **Rev 7, frozen** | **1.5 h, avionics bay insulated and film-heated for −40 °C** | **65.08 kg** (`mass` 65.11) | the bay costs 0.037 kg and no in-flight watt; the pd<->mass loop re-converged in three passes; +0.095 h; the frozen 4.70 m² wing stands; the closed bay fails hot (R-ENV-12) |

Revision 4 answered the handover of 2026-10-06 (`Fischer26E - Handover Response.md`,
`briefs/Fischer26E - Rebaseline 4.md`): relay transmit booked continuously, including the climb
(+17.3 W); the SWEUKR Option C identification beacon and the courier receive bank
(322 g, 3.8 W); the burst, RELAY_RESERVE, Starlink pointing and relay arbitration in
the new `relay` module; the mesh sized as a line of flying masts (§2a); and the
autopilot in the new `ardu` module, flown in ArduPilot SITL (§2b). The station
hotel went from 132 W to 155.3 W and the aircraft from 61.57 to 63.39 kg on one
more string (12S19P). The loop limit-cycled on `prop`'s two- versus three-blade
solution and was frozen where `mass` composes inside all five bands; the residue
is published (§4).

Revision 6 (`briefs/Fischer26E - Rebaseline 6.md`) put the Tier B8 radio into `pd` and `sys` as one named constant
(`pd.RADIO_TIER`), derived the glide-down from the polar (`pd.descent_glide`: constant EAS at V_Cmax, no thrust,
hotel drawn: 1.73 m/s mean, 30.8 min, 94 Wh), moved the Starlink sky fraction and the availability rule into `sys`
(A-56), closed the rev 4 freeze residue (A-15, A-18, A-51, A-53, the cited propeller efficiency) and re-ran the
`pd`/`mass` loop to 5 of 5 in three passes. The station hotel went from 155.3 W to 183.5 W and the aircraft from
63.39 to 65.00 kg on one more string (12S20P). The rev 6 descent leg is derived from the polar; the SITL result for it is
in `Fischer26E - Build State.md`.

## 1b. Revision 8: denial as the design case, and what the autopilot does

The operator's direction of 2026-11-01: an RTL to the launch site under a link failsafe tells an observer where the launch team is;
there is no RTL. And the gap review of the same day: the package sized a front-line aircraft on EGNOS and calm air. Revision 8 answers
both without touching the aircraft.

| What was missing | Module | What it says now | What decides it |
|---|---|---|---|
| GNSS denial treated as a 15 min contingency | `nav` §2-5 | Unaided DR is **9.2 km** (1σ) at the station's end and 15.4 km at the canopy: no mapping coordinates (CEP50 10.8 km), 20 aircraft per 100 km instead of 16, a 31.7 km recovery zone. An image-referenced fix every 10 s with the turret holds **6 m** (CEP50 8.5 m, fleet 16, zone 0.86 km); VIO anchored at launch holds 364 m; a 4-element CRPA keeps L1 unless a 100 W jammer is inside 4.0 km (bare antenna 127 km). | R-NAV-4: night MWIR matching over snow and sand; R-NAV-6: the jammer bench |
| Link loss = RTL home | `nav` §6-8, `ardu` | Link loss = **Continue**; every RTL resolves to the sortie's **rally point** (RALLY_TOTAL 1); the recovery is time-and-energy triggered with a hard ceiling 2.97 h after arming; the first 25 km of the station-to-rally leg into 10 m/s are paid by the booked glide-down, the 30 km design leg costs 174 Wh. | R-NAV-5: HIL with both links and GNSS cut; R-NAV-7: the rally per sortie |
| No definition of what the autopilot does | `modes` | AUTO rail to canopy; LOITER/GUIDED/RTL for the operator; FBWA/AUTOTUNE for flight test only; MANUAL never airborne. 11 states, 17 failsafe rows (none leads home, four end in the canopy), ARMING_CHECK 28598 (no GPS, no RC), a 15-command MAVLink set incl. HOLD, GOTO, RE-PLAN RALLY, DEPLOY NOW, EMCON; no RC receiver on operations. | R-MODES-1/2: HIL; R-MODES-4/5: two scripts to write; R-MODES-7: enumerations re-checked |
| No wind at station height | `wind` | A ground-fixed orbit holds **15.0 m/s** at cruise and **19.6 m/s** at V_Cmax for 1.13 h; above that no station. The 20° orbit's own bank costs **5.3 min** that layer 1 books as level flight (upstream finding, inside the 5% margin). On a PLACEHOLDER climatology the station holds at cruise 83% of the year over eastern Ukraine, 71% in January. | R-WIND-1: the operator's wind; R-WIND-2: ERA5; R-WIND-3: the hold flight |
| 2 dBi omni with no pattern | `relay` §3.9 | The dipole rolls with the bank: **4.0 dB** worst-point loss at 20° (3 dB of it an ASSUMED shadow), ground radius 54.8 km against 87.3; the air-to-air hop still binds, fleet 16 at 20°, 20 at the 45° a windy orbit needs. | R-RELAY-11: a range flight |
| Stand-off as a decision with no sensitivity | `relay` §3.10 | Reach beyond the line falls one for one with the stand-off; a lost node's gap keeps no reach beyond the line at **75.6 km** of stand-off. | R-RELAY-8 |
| 172+ requirement IDs, no register | `requirements_register.py` | **242 IDs**, 25 tags, issuer, owner, `sys`'s verdict (41 covered), the `ftp` phase, every citing page; every cited ID has an issuer. | — |
| No flight-test plan, no ICD | `ftp`, `icd` | 8 ground gates, the rail, 9 phases; 61 flights, 93 h, 55 canopy landings, 29% chance of a loss at `sys`'s rate; V_D never flown. 13 data links, the channel map, 8 antennas, the joints, the ground kit. | R-FTP-1..5, R-ICD-1..3 |

Nothing in revision 8 has been flown or simulated; the rev 8 parameter file and Lua are untested in SITL. Every chain input in `nav`
and the climatology in `wind` are ASSUMED and labelled.

## 1c. Revision 9: anti-jamming

"Continue improving the anti-jamming capabilities" (operator, 2026-11-01). `aj` puts a jammer into every link budget. The
finding that matters: the baseline mesh's lowest operating point sits at the receiver's noise floor (sys's derived sensitivity),
so a hop that closes with 10 dB of margin tolerates a jammer only up to its own wanted signal (J/S **−0.5 dB**); a **100 W**
ground jammer anywhere inside the station's 239 km line of sight breaks the ground hop at the disk edge, and breaks the
air-to-air hop at the design spacing from **125 km**. The C2 link's J/S tolerance is −12 dB: any jammer in view takes it, which
the policy of revision 8 already assumes. The altitude that buys the reach puts every jammer in view; what the aircraft can do is
stack decibels at the receiver: a sectored pod antenna (+4 dB), a top-of-wing air-to-air antenna shielded by the airframe (+10 dB,
ASSUMED, R-AJ-3), the waveform's processing gain (+10 dB, ASSUMED, R-AJ-1), a directional antenna at the ground user (+10 dB).
Stacked, the 100 W jammer must be inside **52 km** to break the ground hop and **7.9 km** to break the air-to-air hop, and the mesh
survives a jammed node through its neighbours' hops to 76 km. For GNSS, L5/E5a buys 11.5 dB against the jammers that stop at L1,
and a top-mounted CRPA with the shield takes the 100 W denial stand-off from 127 km (bare) to **1.3 km**. A tactical IMU buys 8%
of the dead-reckoning rate (the wind term is the floor) and is left out. The mesh locates a jammer by power ratio to ±4 km between
two nodes with no timing and no GNSS (R-AJ-5). The recommended fit is **0.54 kg, 16 W, about EUR 4,300, −3.7 min of station**,
leaving +2.0 min over the requirement. Every decibel of it is a class figure until R-AJ-1 and R-AJ-3 are measured, and what the
mesh must survive is the operator's to state (R-AJ-2).

## 1d. Revision 10: as hardened as possible, a purely ISR aircraft

The operator's direction of 2026-11-02. `aj` 6a adopts its fit as the flown configuration and makes GNSS never the primary (EKF
source set 1 is the Jetson's image chain; GNSS is set 2 and only when validated). `hard` goes the rest of the way: every
dependency the sortie has outside the airframe is listed and either removed or duplicated (8 of 12 closed in the design, the
onboard **105 GB** reference map and DEM and the recorder sized here, the image chain's match rate still R-NAV-4); the **full
fit** (the IMU included, for the ground the image chain cannot use) is **1.06 kg, 20 W, about EUR 13,600**, which on the frozen
airframe leaves −0.1 min over 1.5 h, so the aircraft is **re-converged to carry it: 69.05 kg, 4.99 m², 12S22P** (+4.22 kg, +2
strings on the unfrozen fixed point; freezing it is revision 11, R-HARD-1). With it a 100 W jammer must be inside 52 km to break
the ground hop, 7.9 km to break the air-to-air backbone and 1.3 km to deny GNSS. When resisting is not enough the aircraft flies
**silent**: no emitter keyed from the rail to the canopy, 1.69 h on station on the frozen airframe (103 W hotel), the product on
the SSD and on the ground 2.6 h after launch; the identification beacon's silence is the operator's call (R-HARD-5). The
denied-day sortie is written step by step with the module each step rests on, and what hardening does not buy is listed: a user
under the jammer's own antenna, mapping backhaul under Starlink denial, featureless or cloud-covered ground, jammers that cover
every band, being found, and proof. R-HARD-4 (GNSS cut, links cut, radios silent, release in the image chain's zone) is the
acceptance of the configuration.

## 1e. Revision 11: the cell measurement

"It needs to be measured." The package cannot measure the cell; `cell` turns its numbers into the measurement. The chain: an
announced **372 Wh/kg** × cell fraction 0.869 × depth of discharge 0.85 = **274 Wh/kg usable**, / 1.10 reserve = **250 Wh/kg flown**;
the mission needs **97.0%** of the announcement at zero margin. The finding that matters: the 5% design margin on station time is a
**3.0% margin on energy**, because the climb (1,998 Wh) and the glide are fixed costs, so the cell may deliver 3.0% less than announced,
new or aged, before the 1.5 h fails. That turns the cycle-life test into a short, hard number: at an assumed 0.03%/cycle, ~100 cycles
and ~10 packs per 1,000-sortie airframe life. Twelve tests on 30 cells from two lots: a 14-day screen (mass, capacity, the mission
profile at +25/+5/−20 °C, DC resistance and its cold factor, OCV–SOC, the lower knee, charge acceptance, the −40 °C soak, rate and
burst, storage) with an acceptance number each derived from `pd`/`env`/`sys`/`ops`; a 26-day life test; a propagation test on a
1S20P module. Sensitivity: at 90% of the announcement the 1.5 h aircraft is 71.8 kg, at 80% 82.9 kg. `cell_bench_reduce.py` reads
the bench CSV and prints the symbols; nothing measured is ever typed into prose (R-CELL-5).

## 1f. Revision 12: the sales package

"What is lacking for professional use and a professional sales package." Six deliverables, each generated from the modules so that
no figure is typed: the **specification sheet** (TRL 2 on its first line, † on every figure that rests on an ASSUMED input, the F.7E
page's 4 h / 29 kg / EUR 25-45k marked superseded); the **drawing set** (five A3 sheets: GA at 1:25 with side and front views, wing at
1:10 with the spar at the loft's thickness peak and the root bolts from `sd`, pod at 1:8 with frames and boxes and a 1:5 maximum
section, tail, sections; title blocks with the owner line) and `Fischer26E - Parametric Model.scad` (pod and wing polyhedra on the loft's rings and
airfoil loop, plus booms, tails, turret, mast and prop) for import into any CAD; the **wiring** (schematic, routing on the pod from
`sys.STATIONS`, pin-outs: 23 runs, 83 conductors, 179 m, AWG 4..27 + signal; pin names ASSUMED until the connector parts are chosen,
R-WIRE-1); the **operating manual** (limits, pre-flight, launch, the sortie, recovery, pack handling, inspection intervals from the
fatigue lives in `flutter`, the silent sortie, and what it does not cover); the **fleet life-cost model** (`cost`: the lot unit with the
hardening fit EUR 59.0-130.8k; one station held 60% of a year flies 3,942 sorties and at `mfg`'s middle loss rate of 5% per sortie
loses 197 aircraft, EUR 11.6-25.8 M, **88% of the year** — the buyer's assumed loss rate is the price of the station; the pack-life
finding of rev 11 is 2%; ground kit, crew, fuel and utilisation ASSUMED, R-COST-1); and **`Fischer26E - Ownership, Licence and Export Control.md`**: the
owner's statement (proprietary, Jan Fischer / Fischer Ventures EOOD, Bulgaria, all rights reserved), the record that revisions 4-11
carried an open-source licence line added in error by Claude without the owner's knowledge, removed at this revision (every file relabelled; `TestLicence` now
checks the proprietary line and fails on the old one), and the items that plausibly fall under EU 2021/821, ITAR, provider terms or
spectrum law, each left **open** for counsel. Every output carries the owner line.

## 1g. Revision 13: closing the sales package

"Fix everything." Of the gaps rev 12 listed, those that need a measurement, a quote or counsel stay open and are said so; the
rest were built. **The ground control station** (`gcs`): four links (C2 at 915 MHz on a 10 m mast, horizon 246 km to the station
height but rear-area only; the mesh node; Starlink; the handset in flight test), five seats that own the fifteen `modes` commands
with no overlap, eight display pages each tied to the failsafe or state that demands it, 400 W from the genset, an emission
discipline that leaves no emitter on in the silent sortie, and set-up times ASSUMED until the field trial (R-GCS-1). **The safety
case** (`sora`): JARUS SORA 2.5 on the aircraft as defined. Span 6.86 m puts it in the 8 m column; V_D is 29 m/s TAS at station
against the column's 75 m/s cap. On a controlled ground area the iGRC is 2; inside segregated airspace ARC-a gives **SAIL I**, without
it ARC-c (above 500 ft in class G, the AEC table) gives **SAIL IV**: the air risk sets the SAIL and the package offers no detect-and-avoid,
so the test programme must be flown in a TRA/TSA (R-SORA-1). A rural overwatch sortie (< 50 /km²) with the canopy demonstrated to
M2 medium is GRC 4, ARC-c, SAIL IV. The 24 OSO titles are indexed to what the package holds; the robustness levels per SAIL are not
transcribed and no OSO compliance is claimed. **Documents**: the QA plan (incoming inspection, build record, the 61-line ATP with
every band, configuration table, qualification gates, inspection and life, nonconformance, calibration), the configuration-management
plan (what the package already enforces and what it does not), the training syllabus (per seat, with the failsafe matrix and the
state machine walked in SITL; 216 instructor-hours ASSUMED), and the support framework with every commercial term marked [owner].
**The Jetson software**: `jetson/f26nav`, the decision logic of `nav`/`aj`/`modes` as a tested reference implementation: external
navigation by default, GNSS only after agreeing with the image chain within 19 m (3σ of the fix) for 30 s, a disagreement logged as
a spoof event and set 1 held, dead reckoning on chain loss with σ growing at 1.70 m/s, the 2.97 h ceiling, the
VISION_POSITION_ESTIMATE fields; seven unit tests, parameters exported from the package, nothing typed in the runtime; not flight
software, the image matcher and the MAVLink transport are not in it. **Corrections**: the rev 12 manual divided 1 by `flutter`'s
Miner sum, which is accumulated over the 1,000-sortie life, understating every fatigue life by 1,000× (now `flutter.life_sorties`;
the shortest detail, the root bolt, is 5.9 × 10⁵ sorties); the drawing sheets now carry general tolerance, material and surface
notes (ISO 2768-mK and Ra 1.6 µm ASSUMED, R-DWG-1); the open-source marking is withdrawn from every file.

## 1a. Revision 7: the avionics bay at cold

The operator took the "budget heaters" decision: no parts change, so the Jetson Orin Nano module (floor −25 °C, CITED
`research/Fischer26E - Research R6 Component Specs.md`) and the Cube Orange+ (−10 °C) must hold at the −40 °C corner by heat and
insulation. The Starlink Mini (−30 °C) was already held by `env`'s cold radome box (R-PD-SL-T). `env` section 8a sizes a
foam box with a film heater round the two parts:

| Bay item | Value | Basis |
|---|---:|---|
| Foam wall | **5 mm** (181 mm wide outside; 133 x 175 x 70 mm) | the pack's sweep minimum, ASSUMED; the ceiling, not the floor, sizes it |
| Conductance UA | **0.251 W/K** | foam on the mean area in series with the outside film (`env.ua_insulation`, `h_skin_external`) |
| Mass | **0.037 kg** (foam 0.014, film 0.022) | `RHO_FOAM`, `HEATER_FILM_KG_M2`; two rows in `env.ENV_MASS_ROWS` |
| In flight, −40 °C corner | pod air −33.1 °C, bay air +46.6 °C, **heater 0 W** | 20 W of Jetson and FC lifts the bay 80 K over the pod air; floor −5 °C held with +51.6 K to spare |
| Ground warm-up, −40 °C soak | **18.3 W for 30 min, 9.2 Wh** (5.0 Wh leaks); parts −40 -> −5 °C at 1.55 K/min | 30 min and the 2 K/min rate are the pack's own, ASSUMED; umbilical 433 -> 451 W |
| Hot side, +50 °C day's cruise | closed bay **+112 °C** air against the Cube's +55 °C: FAILS by 62 K | needs 1.16 W/K open (R-ENV-12) |

The floor is not what sizes the foam: the pod air stays at −33.1 °C in flight (the pack film holds the pack at +5 °C) and
the bay's own 20 W (`env.P_JETSON_W` + `env.P_FC_W`) holds the Cube's −10 °C plus a 5 K margin (ASSUMED) with no heater,
so the in-flight heater is zero and the hotel does not move. What the heater is for is the ground: the parts begin the
−40 °C soak at −40 °C, and the film brings them to −5 °C on umbilical power in 30 min (the pack's own warm-up window,
ASSUMED). The warm-up is thermal-mass limited, so the power barely falls with thickness; the thinnest buildable wall
(5 mm, ASSUMED, the pack's own sweep minimum) is adopted. **What does not close:** the closed bay is limited by its
ceiling, not its floor. On the +50 °C day's cruise it reaches +112 °C air against the Cube's 55 °C maximum, and the
heat has nowhere to go; a switched path (thermostatic louvre, fan or strap to the skin) of at least 1.16 W/K is needed
(R-ENV-12, owner: `env` and the operator). The cold decision closes; the hot side is open.

The bay's 0.037 kg moved `pd.HEATER_MASS` (0.1718 kg, the REBASELINE-6 recipe: `pd` takes `mass` section 7's snapshot), and
the `pd`<->`mass` loop re-converged in three passes: MTOW 65.00 -> 65.08 kg (`mass` 65.05 -> 65.11 kg), the motor factor
1.39 -> 1.40 (the constant-power-loading factor 1.392 rounded up), the pack stays 12S20P, the wing stays 4.70 m² (the
next fixed point, 4.684 m², rounds up to the same 0.05 m²), and the station time moved 1.599 -> 1.595 h.

Revision 3 made four operator decisions and closed the cross-audit items that
decided the requirement:

* **Endurance margin.** The pack is sized for `pd.T_ONSTATION_DESIGN` = 1.5 h ×
  1.05. The requirement stays 1.5 h and now says **in clear air, ISA day**
  (A-24).
* **Cold corner.** −40 °C is the static air temperature **at station altitude**
  (`pd.DT_COLD`, ISA−30.95 K). The ground cold soak runs at −40 °C at the field
  (`pd.DT_COLD_GROUND`). A-25 closed.
* **One propulsion chain (A-48).** Layer 1 and `mass` both fly `prop`'s cruise
  motor and ESC efficiencies (0.923 × 0.980), cited in layer 1. The U11-class
  model survives only in the climb. `prop`'s own chain gives 1.605 h, `mass`'s
  1.602 h.
* **One mass statement (A-14).** `mfg`'s BOM is `mass`'s composed statement row
  for row. The keel (A-8), the ring frames (A-9), the pod shell area (A-10) and
  the propulsion bus (A-45) each have one owner.

The margin cost less than it looked: the cited cruise drive is 5% cheaper than
the U11 model it replaced, so the aircraft came out 0.58 kg **lighter** than
rev 2 while carrying the margin.

Three defects in the verification layer's reach were found and fixed on the way,
all by the package's own cross-checks:

* `pd.size_design()` reported "no fixed point" whenever its relaxed iteration ran
  slow; the claims ledger's bisection closed the same maps. It now brackets and
  bisects. The F.7E's 4 h closes at 150.7 kg (2.46× the design aircraft) and the
  P45B design mission at 129.1 kg (2.11×): fixed points, but not aircraft this
  programme builds.
* `fcs` integrated turbulence on a 600-point grid that stepped over the lightly
  damped phugoid (ζ ≈ 0.006) and read the open-loop pitch rate 16% high. It now
  uses `dyn`'s 3,000-point grid, which agrees with 48,000 points to 0.02%.
* `ops`'s own descent integrator could chase a floating-point residue forever on
  its last step. It now lands the last step exactly.

Layer-1 stations follow `loft` (A-51): the recovery row sits at the canopy,
airbag and crush-block split `loft` packs, not at the bay alone. That moved the
row's centroid 220 mm forward and the wing root to **1.300 m**; the pack now
packs at layer 1's station to the millimetre.

## 2. What the aircraft is

| | |
|---|---|
| MTOW (full set) | **65.08 kg**; composed by `mass` 65.11 kg (+0.04%, inside its 2% band) |
| Wing | 4.70 m², span 6.86 m, SD7062; root LE 1.270 m |
| Pod | 2.77 m; the N6 ball does not retract (A-50) |
| Pack | 12S20P, 240 cells, 17.13 kg, 4,700 Wh usable (ATP-22 needs 4,560 Wh at the BOM) |
| Motor / prop | 1.40× U11 power (R-PD-MOTOR), 32 in pusher |
| Cruise | 20.05 m/s TAS at 3,700 m, L/D 15.10, 183.5 W hotel (Tier B8 radio, ID set, mapping), 1,368 W at the pack |
| On station | **1.591 h** on the full layer-3 chain at the composed 65.11 kg (governing); 1.593 h on `prop`'s chain, 1.595 h on layer 1's; mesh-only 1.68 h; glide-down 30.8 min / 94 Wh included |
| Growth margin | +1.59 kg to the requirement, +1.28 kg to the launcher's corner, +0.46 kg at the tail to the balance gate (`mass` NTE, composed) |
| Balance | aft margin +7.07% on layer 1, **+6.93%** governing as composed (gate 5%) |
| Envelope | V_D 24.06 m/s EAS; limit +4.50 g, gust-critical |
| Launch | 3.00 m stroke, 4.65 m rail; corner **5.89 g** peak at 7.18 bar(g) (`ops`); shoe 5.64 kN ultimate on that peak (`sd`) |
| Recovery | 64.37 m² cross, 4 reefed stages, 625 mm airbag for the proud ball, 416 m upset floor (`rec`) |

## 2a. The mesh: what one flying mast buys, and what a front costs

Revision 5 budgets the mesh on the fleet's MANET radios by procurement tier (`sys.RADIO_TIERS`, `relay`
§3.6-3.8) instead of the C2 placeholder, which flattered the link. 2 dBi omni at both ends, 10 dB margin,
radio horizon 249 km, so the budget binds on every tier (R-RELAY-2, R-RELAY-9):

* **Altitude is the mast.** To a ground user's 2 m antenna behind a 100 m ridge 2 km away, a 15 m
  ground mast reaches 2.0 km; a 26E at 3,200 m reaches 16 km (Tier A), 31 km (Silvus SC4400E class,
  1 W), 56 km (8 W) or 55 km (SL5200 class).
* **Spacing that survives a lost node**, holding half a node's ground radius across the gap and keeping
  the gap's two neighbours in air-to-air contact, at the 115.2 kbit/s base rate: 8.2 km (A), 15.5 km (B),
  43.7 km (B8), 34.1 km (B+). A 100 km front held 24 h takes 56, 32, 16 or 16 aircraft (4 per
  station, `ops`); rev 4's 20 was the placeholder radio's. At 1 Mbit/s: 56, 56, 24, 28.
* **Backhaul.** On the Starlink tiers each node's uplink to Delta is one Mini at about 12 Mbit/s
  (ASSUMED, R-SYS-8): mapping takes 11.2 of it, leaving 0.8 Mbit/s per cell. Tier A carries no
  Starlink and its chain is the only backhaul: it carries telemetry and orders, **under 0.2 Mbit/s per
  node against the 11.2 that mapping needs**. Tier A is a mesh-and-relay fleet.
* **Cost to the aircraft** (rev 6, held in rev 7: the aircraft is converged on Tier B8; the other tiers are overlays against it,
  `relay` §3.8): station hotel 114 W (A), 163 W (B), 183.5 W (B8, the aircraft), 151 W (B+); margin to 1.5 h
  +0.325, +0.135, +0.095, +0.171 h with the descent in the books; all four hold the 1.5 h on this pack.
  Changing the tier means setting `pd.RADIO_TIER` and re-running the loop.
* **Pointing.** The Mini's 110° field of view keeps 68% of the above-mask sky in the
  30° station orbit (`sys` owns the sky fraction, `relay` §3.5 imports it). R-SYS-7's bank
  limit is now the availability rule: the bank at which 50% (ASSUMED) of the above-mask sky
  remains, 43.5° (A-56 closed). Tracking and re-acquisition are a flight test (R-RELAY-3).

## 2b. The autopilot

`ardu` maps `fcs`'s laws onto ArduPlane Plane-4.7.1 (every parameter names its source)
and `ardupilot/sim26e.py` flies the aircraft in ArduPilot's SITL. **Recorded in
`ardupilot/sitl_results.json` are the rev 4 aircraft's runs (63.39 kg, the 4 m/s descent); ArduPilot SITL is not
installed in the build environment, so revision 6 was not flown.** The runs:

* **Design sortie, calm:** rail, climb at 1.52 m/s, the 1.5 h station at 16.72 m/s EAS
  (AIRSPEED_CRUISE 16.71) drawing 1,345 W in the orbit, descent over home, canopy at
  4.65 m/s. Height error σ 0.08 m, roll tracking σ 0.28°. Landed 0.7 Ah above the
  battery-low threshold; the model's Ah and ArduPilot's battery monitor agree to 0.1%.
* **6 m/s crosswind and moderate turbulence:** lands. The rail exit dips to 1.04 Vs in the
  first 15 s, the climb falls to 1.07 m/s (σ_w 1.54 m/s against 1.4 m/s of excess climb),
  station height error σ 22 m.
* **What the runs found:** without TECS_PITCH_MAX the takeoff climb held 12.4° at
  12.5 m/s EAS, under the stall speed (fixed in the parameter file); the descent could not
  reach the booked 4 m/s (rev 6 books the glide the polar gives instead and the mission carries a DO_CHANGE_SPEED to
  21 m/s EAS before the descent leg: derived, not yet flown); and two defects in the simulator bridge, not the parameter
  file (ArduPilot's SITL takes the JSON airspeed as true airspeed; the first turbulence
  model used one scale length at every height). A HIL bench, a GVT and an AUTOTUNE
  flight remain (R-ARDU-1 to -3).

## 3. What revisions 3 and 4 closed

The cross-audit went from **20 live contradictions to 3** (53 checks); revisions 6 and 7 re-check 58 and leave 3 live.
Closed in code: A-3 (tail row arm), A-8 and A-9 (keel and frames, one owner),
A-10 (pod area on `loft`'s mesh), A-14 and A-42 (one mass statement; ATP-22
passes at 4,092 Wh against 4,230), A-16 (on station at the composed mass,
+0.10 h), A-24 and A-25 (the requirement's qualifier and the cold corner),
A-28 (shoe on the corner peak), A-44 (`lam`'s root lug in `sd`), A-45 (one bus
owner), A-48 (one chain), A-49 (the roll crossover on the wing-mode band),
A-50 (no retract, one flag), A-51 (stations), A-52 (one pack conductance). The
ESC half of A-46 closed: one loss model.

Revision 4 added five cross-checks for the handover (C-54 to C-58). Four agree:
the identification set's mass and power in layer 1 against `sys` (A-54, A-55), the
burst's per-cell current against the cell rating (A-57), and the ArduPlane speed
limits and release height against the envelope and `rec` (A-58). One is live: A-56,
the Starlink field of view. `install`'s cited pack conductance was re-pinned to
`env`'s on the 12S19P pack (A-52).

## 4. What still fails, and by how much

| Item | Requirement | Computed | Owner |
|---|---:|---:|---|
| Hot-field climb, motor winding: `install` vs `prop` model | 150 °C | **151 °C vs 133 °C** | A-46 |
| Power-on trim step (tail in the wake) | 2° | **2.74°** (upper bound) | A-39 |
| Unit cost | €25–45k (F.7E) | **€60.3–141.9k** first unit (rev 7 BOM, mapping aircraft). The relay-only aircraft is re-sized and re-priced in `ro` / `Fischer26E - Relay-Only Section.md` §8 (rev 6): the turret row is 44–51% of the price | A-41 |
| Freeze residue (rev 7 loop) | inside each owner's band | harness 2.103 vs 2.103 kg (closed); recovery row 7.261 vs 7.289 kg (+0.4%); `pd.ETA_PROP_CLIMB` 0.6893 vs `prop`'s 0.6887 (−0.1%, held: adopting it flips the discrete loom gauge); next fixed point 64.83 kg / 4.684 m² against the frozen 65.08 kg / 4.70 m² (S rounds up to 0.05 m²). A-15, A-18, A-51, A-53 closed | next loop iteration |
| Descent from station (`pd.DESCENT`) | derived from the polar | **1.73 m/s** mean at V_Cmax (1.89 at the station, 1.60 at the field), 30.8 min, 94 Wh; SITL (rev 6 aircraft): 30.3 min as derived, but 166 Wh flown against 94 Wh derived; open, see Fischer26E - Build State.md | `pd`, `ardu` (found in SITL at rev 4, closed in the books at rev 6) |
| Mesh backhaul while mapping | clients' traffic to Delta | **0.8 Mbit/s** left per node | R-RELAY-7 |
| Hot and high station (1,500 m field, ISA+35) | 1.5 h | **1.44 h** | `pd`, `env` (published corner) |
| In icing cloud | clear air only | **1.04 h** if entered |
| Avionics bay at the +50 °C day (R-ENV-12) | bay air ≤ +55 °C (Cube) | **+112 °C** closed bay; needs 1.16 W/K of switched path | `env` | `env`, R-OPS-16 |
| Spiral mode | T₂ ≥ 20 s | **6.4 s**, held by `fcs` | `dyn` |
| Rail-exit crosswind | 8 m/s | **3.5 m/s** (trained rail) | `sd`, `ops` |
| Catastrophic failure rate | 10⁻⁶/FH | **3.6 × 10⁻³/FH** (2.75 h sortie) | `sys` |
| Night NIIRS 7 | per F.7E | **not reachable** (6.6 through 300 mm) | `isr` |
| Station in wind (rev 8) | the operator's (R-WIND-1) | holds to **15.0 m/s** at cruise, **19.6 m/s** at V_Cmax (1.13 h); none above | `wind` |
| Orbit's own bank (rev 8) | booked as level flight | **5.3 min** of station not in layer 1's books (inside the 5% margin) | `wind` → `pd` |
| Navigation with no fix (rev 8) | mapping CEP and mesh spacing | **9.2 km** 1σ at the station's end on DR; **6 m** on the image chain (ASSUMED inputs) | `nav`, R-NAV-4 |
| Antenna in the orbit (rev 8) | 2 dBi in the budget | **4.0 dB** down at the worst point of a 20° lap (3 dB ASSUMED shadow) | `relay`, R-RELAY-11 |
| Links under a jammer (rev 9) | the operator's jammer (R-AJ-2) | J/S tolerance **−0.5 dB** (mesh), **−12 dB** (C2): a 100 W jammer breaks the ground hop from anywhere in view, the air-to-air hop from 125 km; 52 / 7.9 km with the fit | `aj` |

The arctic mountain corner (1,500 m field, the same −40 °C air) holds: 1.59 h
with heaters (the bay heater is 0 W there too). The hot-and-high corner is outside the requirement as the operator
wrote it (ISA day, design field); the 5% margin does not cover it.

**The three that matter.** The motor winding at the hot-field climb depends on
which thermal model is right, and only a dyno run settles it (A-46). The tail
sits in the pusher's wake and the trim step exceeds its budget on an upper-bound
model (A-39). The first tight gate on growth is now the launcher at its corner
(+1.28 kg on the composed aircraft), then balance at the tail (+0.46 kg there).

## 5. The cheapest tests that remove the largest uncertainties

1. **The Si-anode cell on a bench** at +25, −20 and −40 °C. The aircraft exists only
   on its announced 372 Wh/kg; on the cited P45B the design mission closes at
   150 kg.
2. **A motor on a dyno** that meets R-PD-MOTOR, run hot: it settles A-46.
3. **Weigh a laid-up wing panel and a pod section.** The wing is 25% of MTOW.
4. **Power-on/off trim test** (A-39).
5. **GVT**: it gates the roll law's post-GVT band (R-FCS-2) and the notch.
6. **Starlink Mini in a 20° orbit** (R-RELAY-3) and **the uplink under load** (R-SYS-8):
   they decide what each mesh node can pass to Delta.
7. **Torsion test on the boom tube**, **recovery drop test** (R-REC-1),
   **icing tunnel**.

## 6. What must happen before the next revision

Fly revision 8 in SITL and HIL (the rally policy, the mode rows, the Lua: R-ARDU, R-MODES-1/2, R-NAV-5); run R-NAV-4 (night MWIR
matching) and R-WIND-2 (ERA5); write the two missing scripts (R-MODES-4/5). The operator states the rally stand-off and zone
(R-NAV-7), the outage to ride through (R-NAV-2), the chain per theatre (R-NAV-9) and the station wind (R-WIND-1). Then: the operator states the mesh's numbers: station time and mapping duty (R-RELAY-1),
the users' data rate to Delta and the uplink priority (R-RELAY-7), the reach across a
lost node's gap and the stand-off (R-RELAY-8), and the relay radio (R-RELAY-2). Then:
fly the rev 6 descent leg and sortie in ArduPilot SITL (see `Fischer26E - Build State.md`); close the bay's hot side (R-ENV-12: a switched path or a cold-theatre-only kit) and run the bay chamber test (R-ENV-11); run the motor dyno (A-46) and
the power-on trim test (A-39);
decide whether hot-and-high belongs in the requirement. 26E-LE re-pins its hashes.

## 7. What this package is, and is not

A preliminary/detail-design analysis at TRL 2: twenty-eight executable modules, pure-
stdlib Python, deterministic, each ending in a self-check and publishing its
assumptions, requirements, upstream findings and a convergence table against the
snapshot layer 1 carries; a claims ledger that recomputes 203 numbers by a second
route; a cross-audit that re-tests 58 adjudicated questions; a register of 242 requirement IDs; and the aircraft as an
ArduPilot SITL flight model with recorded runs (revision 8's parameter file and Lua are not yet among them).

It is not a substantiation: nothing has been measured. It is not a CAD model or a
drawing set. It does not cover RF emission budgets, threat or survivability
assessment. The ArduPlane parameter file is generated and flown in simulation only;
it is not flight-cleared software. Where it disagrees with the F.7E pages, the pages
should change; the numbers they should carry are in §2 and §4.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
