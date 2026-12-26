---
title: "Fischer 26E — All changes, revisions 8 to 13"
subtitle: "Engineering package change record (English)"
date: "2026-11-03"
---

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

# 1. Summary

This document records every change made to the Fischer 26E engineering package from revision 8 to revision 13a
(1–3 November 2026). The aircraft itself is unchanged in all of these revisions: **65.08 kg MTOW, 4.70 m² wing, 6.86 m span,
12S20P silicon-anode pack, 4,700 Wh usable, 1.595 h on station at 3,200 m AGL**. Everything added is around the aircraft: how it
flies under denial and jamming, how it is tested, built, documented, sold and supported.

**Maturity: TRL 2, analysis only.** Nothing in revisions 8–13 has been flown, measured or built. Every figure is computed by the
package from stated inputs; inputs the package could not derive or cite are labelled ASSUMED.

| Revision | Date | Theme | Package state after the revision |
|---|---|---|---|
| 8 | 2026-11-01 | No return to home; navigation under denial; wind; flight-controller modes; test plan; ICD | |
| 9 | 2026-11-01 | Anti-jamming | |
| 10 | 2026-11-02 | Hardened ISR configuration for the Ukrainian front | |
| 11 | 2026-11-02 | The battery cell must be measured | 28 modules, 97 tests, 221 claims |
| 12 | 2026-11-02 | Sales package; ownership | 31 modules, 107 tests, 224 claims |
| 13 | 2026-11-02 | Close remaining gaps; open-source marking withdrawn | 33 modules, 116 tests, 227 claims |
| 13a | 2026-11-03 | Ownership statement recorded | documents only |
| 13c | 2026-11-03 | Document names; inventor and rights owner on every document | documents renamed (117) |
| 13d | 2026-11-03 | Erroneous licence name erased everywhere | 1 test added |

Gate record of revision 13 (Python 3.13): build 71/71 OK; tests 116 (one test-side assertion corrected, affected classes re-run
OK); claims 227/227 verified; cross-audit 58 checks, 3 live contradictions (A-39, A-41, A-46, unchanged since revision 6);
requirements register 278 IDs in 33 tags; Jetson navigation tests 7/7.

# 2. Owner decisions that drove these revisions

| Date | Decision |
|---|---|
| 2026-11-01 | No return to home under any failsafe: an RTL reveals the launch team's position. Every recovery goes to a pre-planned rally point. |
| 2026-11-01 | Define flight-controller behaviour, modes and remote-control functions. |
| 2026-11-01 | Continue improving anti-jamming. |
| 2026-11-02 | Make the aircraft as hardened as possible to fly through jamming on the Ukrainian front; purely ISR, no payload. |
| 2026-11-02 | The battery cell needs to be measured. |
| 2026-11-02 | Build what is missing for professional use and a professional sales package. |
| 2026-11-02 | The drone is proprietary software and design of Jan Fischer, Fischer Ventures EOOD, Bulgaria. |
| 2026-11-02 | Remove all open-source markings: the work is the owner's own. |
| 2026-11-03 | No software and no copy of any revision has ever left the owner's hands; any copy elsewhere is unauthorised and treated as theft of intellectual property. |

# 3. Revision 8 — navigation under denial, no return to home

**New `fischer26e_nav.py`.** GNSS absent from rail to canopy is the design case. Unaided dead reckoning: 2.0 km error after a
20-minute outage, 9.2 km at the end of the station, 15.4 km at the canopy. Three navigation chains as labelled error models: VIO
anchored at the launch point (364 m), image-referenced fixes with the turret (6.3 m with a fix every 10 s), and GNSS under jamming
with and without a 4-element CRPA. The no-RTL policy: link loss = Continue; every RTL resolves to a rally point at a stand-off;
recovery is triggered by time and energy with a hard time ceiling of 2.97 h after arming. Recovery-zone size per chain.
R-NAV-1..9.

**New `fischer26e_wind.py`.** The aircraft holds a ground-fixed orbit to 15.0 m/s wind at cruise and 19.6 m/s at V_Cmax (for
1.13 h). Upstream finding: the 20° orbit bank costs 5.3 min that layer 1 books as level flight. Monthly climatology is a
placeholder until `research/era5_wind_650hPa.py` is run. R-WIND-1..5.

**New `fischer26e_modes.py`.** Mode set (AUTO rail to canopy; LOITER, GUIDED, RTL for the operator; FBWA and AUTOTUNE for flight
test only; MANUAL never airborne); the sortie as an 11-state machine; a 17-row failsafe matrix in which no row leads home and four
end in the canopy; arming without GNSS from a surveyed origin; 15 operator commands (HOLD, RESUME, GOTO, RE-PLAN RALLY,
RECOVER NOW, DEPLOY NOW, EMCON, …); the RC handset for bench and flight test only. R-MODES-1..7.

**New `fischer26e_ftp.py`.** Flight-test plan: 8 ground gates, the rail campaign, 9 flight phases with acceptance numbers;
61 flights, 93 h, 174 kWh; a 29% chance of losing an airframe at the package's failure rate. V_D is never flown. R-FTP-1..5.

**New `fischer26e_icd.py`.** Interface control document: power rails and loads, pack interface, 13 data links, servo channel
map, 8 antennas, joints, launcher and charger, configuration items. R-ICD-1..3.

**Changed `fischer26e_ardu.py`.** ArduPlane parameter file 69 → 106 rows: link-loss failsafes set to Continue, one rally point,
no autoland, EKF source sets (set 1 = Jetson external navigation, set 2 = GNSS only when validated, set 3 = dead reckoning),
flight modes, arming, fence. New rally mission and flight-test overlay. The recovery Lua releases at the rally or on the time
ceiling and never references home. Untested in SITL.

**Changed `fischer26e_relay.py`.** The mesh antenna rolls with the bank: 4.0 dB worst-point loss at 20°, ground radius
54.8 km instead of 87.3 km.

**New tool `requirements_register.py`.** One index of every requirement ID with issuer, owner and verdict.

# 4. Revision 9 — anti-jamming

**New `fischer26e_aj.py`.** The jammer is placed in every link budget. Mesh J/S tolerance −0.5 dB at the base rate (the lowest
operating point sits at the noise floor): a 100 W jammer anywhere in view breaks the ground hop; the C2 link tolerates −12 dB.
Mitigations quantified in dB (rate, power, sectored antenna +4, airframe shield +10 ASSUMED, processing gain +10 ASSUMED,
directional ground antenna +10). Stacked, a 100 W jammer must be inside 52 km (ground hop) or 7.9 km (air-to-air) to break the
link. GNSS with L5 and a top shield; the mesh used as a jammer locator; buffer-and-burst. R-AJ-1..8.

# 5. Revision 10 — hardened configuration for the Ukrainian front

**Changed `fischer26e_aj.py`.** Russian EW classes by reported band (powers ASSUMED). L-band rejected; 5.8 GHz adopted as the
second band. The anti-jam fit (0.748 kg, 13.75 W) adopted as the flown configuration. **GNSS is never primary** (R-AJ-8): the
Jetson switches to GNSS only after it agrees with the image chain within 3σ for 30 s; a disagreement is logged as spoofing.

**New `fischer26e_hard.py`.** The threat as the design case; 12 outside dependencies audited, 8 closed in the design; the full
fit (CRPA, tactical IMU, 2 TB NVMe with a 105 GB onboard reference map, recorder, top antenna farm): 1.06 kg, 20 W, about
EUR 13,600; the aircraft re-converged to carry it (69.05 kg, 12S22P; unfrozen); the **silent sortie** (every emitter off,
103 W hotel, 1.69 h on station, product offloaded at the rally); the denied-day sortie in 11 steps. R-HARD-1..5.

# 6. Revision 11 — measuring the cell

**New `fischer26e_cell.py`.** The chain from the announced 372 Wh/kg to the 250 Wh/kg actually flown. Key finding: the 5% margin
on station time is only a **3.0% margin on energy**, because climb and glide are fixed costs; the cell may deliver 3.0% less than
announced, new or aged, before the 1.5 h requirement fails. At an ASSUMED 0.03%/cycle that is about 101 cycles per pack. Twelve
bench tests (C1–C12) on 30 cells from 2 lots, each with an acceptance number derived from the mission. At 90% of the announced
energy the 1.5 h aircraft grows to 71.8 kg. R-CELL-1..5.

**New tool `cell_bench_reduce.py`.** Reads the bench CSV and prints the package symbols the measurement replaces.

# 7. Revision 12 — sales package and ownership

| New item | What it is |
|---|---|
| `out/Fischer26E - Specification.md` | One-page specification sheet; TRL 2 on line one; † marks every figure that rests on an ASSUMED input; supersedes the old sales-page figures (4 h, 29 kg, EUR 25–45k). |
| `fischer26e_dwg.py` → `out/dwg/` | Five A3 drawing sheets (general arrangement 1:25, wing 1:10, pod 1:8 with 1:5 section, tail, sections) and `Fischer26E - Parametric Model.scad` (pod and wing polyhedra, booms, tails, turret, mast, propeller) for CAD import. |
| `fischer26e_wire.py` → `out/wire/` | Wiring schematic, routing on the pod, pin-outs per connector: 23 runs, 83 conductors, 179 m of wire. Pin names ASSUMED. |
| `out/Fischer26E - Operating Manual.md` | Limits, 8-step pre-flight, launch, sortie, recovery, pack handling, inspection and life, silent sortie. |
| `fischer26e_cost.py` | Fleet life-cost: lot unit price with the hardening fit EUR 59.0–130.8k; one station held 60% of a year flies 3,942 sorties. **At 5% loss per sortie, attrition is 88% of the year's cost** (197 aircraft, EUR 11.6–25.8 M); pack wear is 2%. |
| `Fischer26E - Ownership, Licence and Export Control.md` | Ownership statement; controlled items by regime (EU 2021/821, ITAR, provider terms, spectrum law), each left open for counsel. |

Ownership line added to every new output. Build gained a document step for generated documents.

# 8. Revision 13 — closing the gaps; open-source marking withdrawn

**Marking withdrawn.** The former open-source licence line was removed from all 61 files that carried it and replaced with the
owner line. The test suite now fails if the old marking ever reappears in any source file.

| New item | What it is |
|---|---|
| `fischer26e_gcs.py` | Ground control station: 4 links (C2 915 MHz on a 10 m mast, 246 km radio horizon but rear-area use only; mesh node; Starlink; RC in flight test); **5 seats that between them own all 15 operator commands with no overlap**; 8 display pages; 400 W; emission discipline (no emitter in the silent sortie); no function ever returns the aircraft to the launch site. |
| `fischer26e_sora.py` | Safety case to JARUS SORA 2.5. Span 6.86 m → 8 m column; dive speed 29 m/s TAS against the 75 m/s cap. Flight test on a controlled ground area: **SAIL I in segregated airspace, SAIL IV without** (air risk sets it). Rural overwatch sortie with the parachute demonstrated: GRC 4, ARC-c, SAIL IV. 24 OSO titles indexed to the package's evidence; no OSO compliance claimed. |
| `out/Fischer26E - QA Plan.md` | Quality plan: incoming inspection, build record, the 61-line acceptance test with every band, configuration table, qualification gates, inspection and life, nonconformance, calibration. |
| `Fischer26E - Configuration Management Plan.md` | Baselines, change control, status accounting, audits; what the package enforces and what it does not. |
| `out/Fischer26E - Training Syllabus.md` | Per seat, with every failsafe and state transition flown in the simulator; 216 instructor-hours (ASSUMED). |
| `Fischer26E - Support Terms.md` | Support framework; every commercial term marked [owner]. |
| `jetson/f26nav` | The Jetson navigation decision logic as a tested reference implementation (not flight software): GNSS accepted only after agreeing with the image chain within 19 m for 30 s; a disagreement is logged as spoofing and never moves the estimate; dead reckoning on chain loss; the time ceiling; the MAVLink vision-position message fields. 7 unit tests. |

Also in revision 13: every drawing sheet carries general notes (tolerance ISO 2768-mK, materials, surface; tolerance and surface
ASSUMED).

**Error found and corrected.** The revision 12 manual computed fatigue life as 1/D where D is the Miner sum over the whole
1,000-sortie life, understating every fatigue life by a factor of 1,000. Corrected to 1,000/D; the shortest detail (the root
bolt) is about 590,000 sorties. A test now pins this.

# 9. Revision 13a — ownership statement recorded

`Fischer26E - Ownership, Licence and Export Control.md` §2 closed on the owner's statement of 2026-11-03: no software and no copy of any revision ever
left the owner's hands, so the former marking never created a licence for anyone; the work is entirely the owner's; any copy in
anyone else's possession is unauthorised and treated as theft of intellectual property.

# 9b. Revision 13c — document names and ownership statement

Owner's instructions of 2026-11-03: the package is named `Fischer26E V<revision>` (this one: **Fischer26E V13c**); every
document is renamed to `Fischer26E - <Title>` (117 files: root documents, handovers, briefs, research notes, the generated
chapters, specification, manual, QA plan, training syllabus, requirements register, drawings, wiring, loft geometry, these change
records); and every document states clearly **who invented the drone (Jan Fischer) and who owns the rights (Jan Fischer /
Fischer Ventures EOOD, Bulgaria)**. The statement lives in one place (`owner_line.py`), every generator stamps it into what it
writes, every drawing title block carries it, and `TestOwnership` fails the build's test gate if any document lacks it or is not
named to the standard. Code files keep their names (renaming them would break the imports). Chapter pages are named
`Fischer26E - Chapter <TAG>.md` after the module that generates them.

# 9c. Revision 13d — erroneous licence line erased everywhere

Owner's statement of 2026-11-03: the open-source licence line that revisions 4 to 11 carried was **added by Claude (the AI tool
used to write the package) in error, without the owner's knowledge**; the owner never chose, granted or authorised any open-source
licence for any part of this work. On his instruction the licence's name is erased from every file of the package, including
these change records (this package: **Fischer26E V13d**). The test suite holds the name only in encoded form and fails if it
reappears in any file of any type.

# 10. What remains open

These cannot be closed by analysis; each needs a measurement, a purchase, a quote, or a legal determination:

1. Export classification of the aircraft, datalink, MWIR sensor, CRPA, IMU and the package itself (counsel and the Bulgarian authority).
2. Cell measurement on the bench (C1–C12); every pack and endurance figure rests on the supplier's announcement until then.
3. Connector parts and pin names; per-feature drawing tolerances; ground-kit, crew and fuel quotes; GCS set-up times.
4. OSO robustness mapping per SAIL and any submission to an aviation authority.
5. The image matcher, VIO front end, MAVLink transport and signing; hardware-in-the-loop test of the spoofing rule.
6. SITL and flight test of the revision 8–13 parameter set, rally mission and recovery script.
7. Every [owner] commercial term in the support framework.

The package detects alteration of its source (SHA-256 manifest) but does not prevent copying; there is no copy protection or
access control in the tree.
