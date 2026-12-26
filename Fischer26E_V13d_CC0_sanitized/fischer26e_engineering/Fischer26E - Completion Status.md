---
id: "audit-26e-completion"
title: FISCHER 26E — COMPLETION STATUS (revision 8)
cluster: TRANSPARENCY
source: /audits/26e-completion.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.7E", "audit-26e-cross", "audit-26e-design-report"]
influences: []
status: reference
trl: null
---

# Fischer 26E — what is complete, what is not (revision 8)

**Revision 8 (2026-11-01).** The aircraft is unchanged. The revision adds five rows the package did not have and that an outside
engineer would have asked for first: navigation and control under denial (`nav`), flight-controller behaviour (`modes`), wind aloft
(`wind`), the flight-test plan (`ftp`) and the interface control document (`icd`), plus the antenna-in-orbit and stand-off sections of
`relay`, the no-RTL rally policy in `ardu`, and a register of all 242 requirement IDs (`requirements_register.py`). The gate record
is in `Fischer26E - Build State.md`. The whole-package figure moves from ~74% to **~76%** (revision 9 adds the anti-jamming row at 45%; the figure stands): the new rows are complete at the level of a
specification with every input labelled, and none of them has been flown, simulated or measured.

Percentages are **fraction of the engineering effort to a first flight article**,
weighted by effort, not by page count. They are estimates and deliberately
conservative: an item is "complete" only if a competent outside engineer could
act on it without asking a question.

Revision 1 covered layers 1–2 and the first layer-3 round and found that the
aircraft layer 1 froze did not close. Revision 2 re-baselined to the operator's
1.5 h and the N6 turret, carried every layer-3 build-up into layer 1 and
converged, at zero margin, with 20 live contradictions. **Revision 3 gives the
aircraft margin and one set of books**: the pack is sized for 1.5 h + 5%, the
requirement is stated in clear air on an ISA day, the cold corner is defined,
one mass statement and one propulsion chain carry the verdict, and layer 1's
stations are `loft`'s. **Revision 4 states the role**: the 26E is a flying mast, a
line of them along the front relaying ground radios forward and between nodes and
backhauling to Delta over Starlink. Relay transmit is booked in every phase, the
fleet identification set is real hardware, the mesh is sized (`relay`), and the
flight laws are an ArduPlane parameter file flown in SITL (`ardu`). The aircraft is
**63.39 kg** and holds **1.600 h** against 1.5 h on the conservative chain.

## Where the package stands

| | Start | After L1 | After L2 | After L3 (rev 1) | Rev 2 | Rev 3 | **Rev 4** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Whole package** | ~10% | ~38% | ~50% | ~64% | ~70% | ~73% | **~74%** |

**The four gates, as run for this release** (full record in `Fischer26E - Build State.md`):

* `build_all.py` — **exit 0. 38 steps, 38 OK: 19 modules, 19 pages, 1,727 s**, every
  `selfcheck()` PASS.
* `test_26e.py` — **53 tests, OK, exit 0** (determinism, source hygiene, cross-module
  consistency, selfchecks, pages, the ledger, the licence).
* `provable_claims.py --check` — **175 / 175 verified**, re-pinned on the revision-4
  aircraft.
* `audit_crosscheck.py` — **58 checks, 8 live contradictions, 50 clean** (rev 3: 3 of
  53; rev 2: 20). Four of the eight are the residue of the frozen limit cycle. Exit 0 by
  convention: a FAIL is a finding, not a crash.

## The aircraft, and how it got here

| | F.7E table | Rev 1 composed | Rev 2 (frozen) | Rev 3 (frozen, converged) | **Rev 4 (frozen, flying mast)** |
|---|---:|---:|---:|---:| ---: |
| Requirement | 4 h | 4 h | 1.5 h | 1.5 h, clear air, ISA day; sized to 1.575 h | **1.5 h with relay + ID on in every phase** |
| MTOW | 29 kg | 55.24 kg | 62.16 kg | 61.57 kg (`mass` 61.61) | **63.39 kg** (`mass` 63.03) |
| Wing | 1.95 m² | 3.30 m² / 5.74 m | 4.50 m² / 6.71 m | 4.45 m² / 6.67 m | **4.55 m² / 6.75 m** |
| Pod | — | (1.88 m, loft) | 2.80 m | 2.76 m | **2.75 m** |
| Pack | 3,340 Wh | 12S24P, 5,640 Wh | 12S18P, 4,230 Wh | 12S18P, 4,230 Wh | **12S19P, 4,465 Wh** |
| On station | 4 h | 2.33 h | 1.50 h (zero margin) | 1.60 h (+0.10 h) | **1.600 h** (+0.100 h) |
| Aft static margin | — | −6.25% | +7.0% (governing +6.7%) | +7.07% (governing +6.43%) | **+7.10%** (governing +7.54%) |
| Motor | — | U11 class | 1.34× U11 power | 1.32× U11 power | **1.36× U11 power** |
| Wing root LE | — | 0.70 m | 1.34 m | 1.300 m | **1.285 m** |

Revision 3 is lighter than revision 2 while carrying 5% more station time. The
reason is A-48: the U11-class motor model layer 1 used in cruise cost about 5%
more power than `prop`'s motor and ESC model at its trim point. With one chain
the loop re-converged on a 0.05 m² smaller wing. The iteration history is in
`briefs/Fischer26E - Rebaseline 3.md` and pd's docstring.

## By discipline

| Discipline | Rev 2 | Rev 3 | **Rev 4** | What changed, and what is still missing |
|---|---:|---:|---:|---|
| Configuration & geometry | 80% | 84% | **84%** | Layer 1's stations are `loft`'s (A-51): avionics, recovery bay, dome, and the recovery row split between the bay, the belly airbag and the crush block. Pack station 0.545 m in both. The N6 does not retract; one flag (A-50). Open: no CAD. Rev 4: wing root 1.285 m on the 12S19P pack; the identification boxes at the boom roots shift the CG +0.85% MAC (inside the 2% design margin). |
| Volume & packaging | 74% | 78% | **78%** | Keel and frames have one owner each (A-8, A-9). Open: the 5 mm foam is volume-limited by the bay width (`env`). |
| Aerodynamics | 77% | 78% | **78%** | Pod area on `loft`'s mesh (A-10). Open: the tail sits in the pusher's wake, trim step 2.95° on an upper bound against 2° (A-39); no tunnel. |
| Energy, cell and pack | 70% | 76% | **76%** | 5% design margin; 1.602 h on one chain; ATP-22 passes at the BOM (A-42). Open: the Si-anode cell is quote-only and unmeasured; on the P45B the design mission closes only at 129 kg. Rev 4: 12S19P, 4,465 Wh; 1.600 h with relay and mapping on, mesh-only 1.69 h. Freeze residue: layer 1 prints 1.632 h (A-18). |
| Propulsion | 80% | 83% | **83%** | One cruise chain in layer 1, `mass` and `prop` (A-48); one ESC loss model (junction 109.7 °C vs 110). Open: the winding at the hot-field climb, `install` 159 °C vs `prop` 129 °C against 150 (A-46); no dyno. |
| Flight envelope | 82% | 82% | **82%** | V-n on the frozen aircraft: +4.54 g limit, gust-critical. Standard day only. |
| Structures | 76% | 80% | **80%** | `sd` carries `lam`'s 5.93 mm root lug (A-44) and sizes the shoe on the corner peak, 5.33 kN ultimate (A-28). Open: no coupon cut. |
| Laminates & materials | 66% | 67% | **67%** | Keel is `lam`'s. 426 coupons specified, none cut. |
| Mass properties | 80% | 86% | **85%** | One statement: `mfg`'s BOM equals `mass`'s composed rows (A-14). Converged 5 of 5. Growth margins published: +1.66 kg to the requirement, +1.21 kg to the launcher, +0.43 kg at the tail to the balance gate. Nothing weighed. Rev 4: converged 5 of 5 but frozen on a limit cycle (prop's blade count); recovery row 25 g apart (A-15). Growth: +2.01 kg to the requirement, +1.22 kg to the launcher. |
| Stability & control | 78% | 80% | **80%** | Governing aft margin +6.43%; tail row arm from `dyn` (A-3). Open: spiral Level 3 (6.4 s, held by `fcs`). |
| Flight control | 64% | 68% | **74%** | Roll crossover and `sys`'s ASE ceiling agree on the wing-mode band (A-49); turbulence integrated on `dyn`'s grid (the 600-point grid read q_rms 16% high). Open: the post-GVT band gates the roll law (R-FCS-2); no software. Rev 4: `fcs`'s laws as an ArduPlane Plane-4.7.1 parameter file, flown rail to canopy in SITL on the package's own flight model; SITL found a takeoff below stall the hand mapping missed (fixed). Open: HIL bench, AUTOTUNE flight, the second pitch notch has no ArduPilot slot (R-ARDU-1..3). |
| Aeroelasticity | 66% | 67% | **67%** | Re-run on the frozen aircraft; tail-on-booms margin +102% on `lam`'s tube. Open: the tube's G is predicted, not measured; no GVT. |
| Recovery | 74% | 77% | **77%** | One turret choice (no retract) and a 625 mm bag that holds the proud ball clear (A-50). Open: the reefed cross-canopy law has no source (drop test R-REC-1). |
| ISR payload | 70% | 71% | **71%** | N6 on this aircraft; night NIIRS 6. Open: turret jitter (R-ISR-1). |
| Vehicle systems | 66% | 70% | **75%** | `sys` no longer sizes the propulsion bus (A-45); harness composed on `install`'s bus. Open: catastrophic rate 4.1 × 10⁻³/FH against 10⁻⁶ (SORA route). Rev 4: relay transmit continuous (+17.3 W), the SWEUKR identification set (322 g, 3.8 W), the burst as a 12 V rating (R-RELAY-6). Open: the relay radio (R-RELAY-2), Starlink cone in `sys` (A-56), antenna coupling test (R-RELAY-4). |
| Environment | 66% | 74% | **74%** | Cold corner defined (A-25): 1.62 h with heaters at the adopted corner; requirement in clear air (A-24); install cites `env`'s pack conductance (A-52). Open: arctic mountain station just below 1.5 h; iced sortie 1.02 h if entered. Rev 4: the arctic mountain station now holds (1.63 h with heaters); iced 1.06 h if entered; hot-and-high 1.46 h. |
| Operations | 70% | 71% | **74%** | 24 h overwatch: 4 aircraft, 6 packs, 3 chargers, 86 kWh, 47 L of fuel a day (clear air). `ops`'s descent integrator could loop forever on a floating-point residue; fixed. Rev 4: the mesh sized as flying masts: n-1 spacing 26 / 8.8 / 4.4 km at 0.115 / 1 / 4 Mbit/s, 20 / 52 / 96 aircraft per 100 km held 24 h; each node's Starlink uplink is the mesh's capacity limit while mapping (R-RELAY-7). SITL found the descent is a 1.2-1.3 m/s clean glide, not the 4 m/s booked: 26 min and 112 Wh more per sortie (on `pd`'s books ~1.51 h on station), fleet unchanged at 4 per station. |
| Signatures | 46% | 46% | **46%** | Re-run on the frozen aircraft. Scope unchanged. |
| Manufacturing & cost | 54% | 58% | **58%** | BOM row for row on the composed statement; ATP-22 +138 Wh at the BOM. Open: first unit €58.4–142.0k against the F.7E's €25–45k (A-41); no CAD, no quote. |
| Navigation under denial (rev 8) | — | — | **55%** | `nav`: DR over the sortie (9.2 km at the station's end), VIO (364 m, anchored at launch), image-referenced fixes (6 m at 10 s), GNSS under jamming (CRPA stand-off table), geolocation and mesh per chain, the no-RTL rally policy, the ArduPilot mapping. Open: every chain input is ASSUMED (R-NAV-4 decides the 6 m chain); no HIL, no jammed flight; Starlink without GNSS unknown (R-NAV-8). |
| Flight-controller behaviour (rev 8) | — | — | **60%** | `modes`: mode set, 11-state sortie machine, 17-row failsafe matrix (none leads home), arming without GNSS, the operator's command set, the handset for test only, the parameter rows and the flight-test overlay. Open: HIL of the machine and the matrix (R-MODES-1/2), two scripts not written (motor-out, degradation ladder), every ArduPilot enumeration to be re-checked against the exact build (R-MODES-7). |
| Wind aloft (rev 8) | — | — | **40%** | `wind`: a ground-fixed orbit holds 15.0 m/s at cruise, 19.6 m/s at V_Cmax for 1.13 h; the orbit's own bank costs 5.3 min layer 1 does not book. Open: the climatology is a PLACEHOLDER (R-WIND-2); the hold fraction is ASSUMED (R-WIND-3); the operator has not stated a station wind (R-WIND-1). |
| Flight-test plan (rev 8) | — | — | **50%** | `ftp`: 8 ground gates, the rail, 9 phases, each with entry gate and acceptance numbers from the owners; 61 flights, 93 h, 29% chance of a loss at sys's rate. Open: flight counts ASSUMED; no test cards; no safety case. |
| Anti-jamming (rev 9) | — | — | **45%** | `aj`: the jammer in the mesh, C2 and GNSS budgets (J/S tolerance -0.5 dB at the base rate; a 100 W jammer breaks the ground hop from anywhere in view and the air-to-air hop from 125 km), mitigations in dB (sector +4, shield +10, processing +10, ground directional +10), the stacked stand-offs (52 km ground hop, 7.9 km air-to-air), L5 and the shield for GNSS, the jammer fix by power ratio, the fit (0.54 kg, 16 W, -3.7 min). Open: processing gain and shield are ASSUMED (R-AJ-1/3); the jammer to survive is the operator's (R-AJ-2); the C2 link has no jammer tolerance. |
| Hardened configuration (rev 10) | — | — | **40%** | `hard`: 12 outside dependencies audited (8 closed in design), the full fit 1.06 kg / 20 W / EUR 13.6k incl. a 105 GB onboard map, the aircraft re-converged to carry it (69.05 kg, 4.99 m², 12S22P, unfrozen), the silent sortie (1.69 h, no emitter), the denied-day sortie. Open: the frozen re-baseline (rev 11, R-HARD-1); the image chain's match rate (R-NAV-4); every decibel ASSUMED; R-HARD-4 unflown. |
| Cell measurement (rev 11) | — | — | **30%** | `cell`: the test matrix (12 tests, 30 cells, 2 lots, 14-day screen + 26-day life test), acceptance numbers from the mission (97.0% of the announcement at zero margin; 17.26 Wh per cell on the profile), the 3.0% fade budget, the sensitivity (71.8 kg at 90%, 82.9 kg at 80%), the reducer. Open: nothing measured; the Si-anode cell is still quote-only (R-PD-CELL); the fade-per-cycle class figure is ASSUMED until C8. |
| Sales package (rev 12-13) | — | — | **55%** | spec sheet, 5 drawing sheets with general notes + SCAD, wiring, operating manual (fatigue life corrected), fleet life-cost, ownership/export statement (marking withdrawn), GCS definition, SORA determination, QA plan, CM plan, training syllabus, support framework, Jetson decision logic with tests. Missing: every export classification, connector part numbers (pin names ASSUMED), ground-kit and crew quotes, per-feature tolerances, OSO robustness mapping and any authority submission, the image matcher and MAVLink transport, GCS software selection, demonstrator evidence, every [owner] commercial term. |
| Interface control (rev 8) | — | — | **45%** | `icd`: rails, pack interface, 13 data links, channel map, antennas, joints, ground, configuration items, composed from the owners. Open: connector families and pin-outs are choices, no wiring diagram (R-ICD-1). |

**The finding that runs across the table.** The 26E exists at 1.5 h with a
measurable margin, but only on a cell nobody has measured. As a flying mast its
limits are outside the airframe: the users' data rate sets how many aircraft a
front needs, and each node's Starlink uplink sets what reaches Delta.

## Outstanding, in dependency order

−1. **Fly revision 8 in SITL, then HIL** (R-ARDU, R-MODES-1/2, R-NAV-5): the no-RTL rally policy, the mode rows and the new Lua are
   unflown; then **R-NAV-4** (night MWIR matching over snow and sand), which decides whether the 6 m navigation chain exists, and
   **R-WIND-2** (ERA5), which turns the wind availability from a placeholder into a result.
0. **State the mesh** (R-RELAY-1, -2, -7, -8): station time and mapping duty, the
   relay radio, the users' data rate and uplink priority, the reach across a lost
   node's gap. They fix spacing and fleet size.
1. **Settle the hot-climb winding model** (A-46): a motor meeting R-PD-MOTOR on a
   dyno, hot (R-INSTALL-6).
2. **Power-on trim test** (A-39).
3. **Decide the corner**: whether hot-and-high (1.46 h) belongs inside the
   requirement. The arctic mountain station now holds (1.63 h).
4. **The measurements**: the Si-anode cell on a bench (R-PD-CELL); the boom
   tube's shear modulus; the GVT; the recovery drop test; the icing tunnel; the
   coupon programme; a weighed wing panel and pod section.

## Known limits of this assessment

**The percentages are judgement, not measurement.** A straight average of the
nineteen rows is 74.2%; the published ~74% is that figure rounded down.

**Nothing in this package has been measured.** Not a cell, not a coupon, not a part
on a scale, not a shaker, not a drop, not a flight. Revision 8's rows are specifications
with every input labelled; the percentages above them say how much of the way to a first
flight article a specification is.

**The margin is 5% on the requirement, on the design day.** It does not cover a
hot-and-high field or an arctic mountain station; those are published corners.

Everything labelled "complete" is complete *at preliminary- or detail-design
fidelity*: the method is appropriate, the inputs are stated, and the result can be
re-derived by running the file.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
