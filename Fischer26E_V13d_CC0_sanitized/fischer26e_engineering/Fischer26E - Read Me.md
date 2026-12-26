# Fischer 26E — design package

A preliminary/detail-design package for the **Fischer 26E**, a battery-electric,
catapult-launched, parachute-recovered high-altitude ISR mapper: a cooled-MWIR
zoom gimbal on the belly, a Starlink Mini backhaul, two wing mast gimbals and a
dorsal dome mast, 1.5 h on station at 3,200 m AGL over Nordic and Sahel
terrain, −40 to +50 °C. (The F.7E page asks for four hours; this package shows
why that aircraft does not exist and re-baselines to the operator's 1.5 h in
clear air on an ISA day, sized with a 5% margin. Revision 4: 63.39 kg, 1.63 h,
carrying the mesh-relay duty and the fleet identification set. Revision 5 corrected the
comms architecture (Orin Nano Super, MANET radio tiers) as an overlay on that aircraft.
Revision 6 re-converges the aircraft on Tier B8 with the glide-down derived from the polar:
65.00 kg, 4.70 m^2, 12S20P, 183.5 W hotel, 1.60 h. Revision 7 takes the operator's "budget heaters" decision:
the Jetson Orin Nano and Cube Orange+ sit in a 5 mm foam box with a film heater (`fischer26e_env.py` section 8a, 0.037 kg,
no in-flight watt, 18 W for 30 min on the ground), so the package holds -40 C ambient without a parts change; the aircraft
re-converges to 65.08 kg, the 4.70 m^2 wing stands, 1.595 h on station, and the closed bay's hot side fails (R-ENV-12). **Revision 8
(operator direction 2026-11-01) makes denial the design case and defines what the autopilot does:** `fischer26e_nav.py` budgets the
sortie with no GNSS from the rail to the canopy (dead reckoning, VIO, image-referenced fixes, GNSS under jamming with a CRPA), re-budgets
the mapping geolocation and the mesh spacing on each chain, and sets the link-denied policy: no return to home (an RTL reveals the launch
team), the mission continues through an outage, every sortie ends at a rally point at a stand-off; `fischer26e_modes.py` is the mode set,
the sortie state machine, the failsafe matrix and the operator's command set; `fischer26e_wind.py` says in what wind the mast stands;
`fischer26e_relay.py` adds the antenna in the orbit and the stand-off sensitivity; `fischer26e_ftp.py` orders every test into a plan;
`fischer26e_icd.py` is the interface control document; `requirements_register.py` indexes all 242 requirement IDs; `ardu` writes the
rally point, the Continue-on-link-loss failsafes, the mode/fence/arming rows and a flight-test overlay. The aircraft is unchanged. See
`Fischer26E - Handover Rev 8 (2026-11-01).md`, `Fischer26E - Design Report.md` section 1b, and `Fischer26E - Build State.md`. **Revision 9** (same day)
adds `fischer26e_aj.py`: the jammer in every link budget and what each mitigation buys (`Fischer26E - Design Report.md` section 1c,
`Fischer26E - Handover Rev 9 (2026-11-01).md`). **Revision 10** (2026-11-02, "as hardened as possible to fly through jamming,
a purely ISR aircraft") adopts the anti-jamming fit as the flown configuration (`aj` 6a, GNSS never primary) and adds
`fischer26e_hard.py`: the dependency audit, the full fit, the re-converged hardened aircraft (69.05 kg, 12S22P on the unfrozen
fixed point), the silent sortie and the denied-day sortie (`Fischer26E - Design Report.md` section 1d, `Fischer26E - Handover Rev 10 (2026-11-02).md`). **Revision 11** ("it needs to be measured") adds `fischer26e_cell.py` and
`cell_bench_reduce.py`: the cell test matrix with acceptance numbers derived from the mission, the finding that the 5% station margin
is a 3.0% energy margin and therefore the cell's whole fade budget, and the reducer that turns the bench CSV into the package's
symbols (section 1e, `Fischer26E - Handover Rev 11 (2026-11-02).md`). **Revision 12** ("what is lacking for professional use and a professional sales package") adds the deliverables a buyer opens first: the specification sheet (`out/Fischer26E - Specification.md`), the drawing set with its OpenSCAD source (`fischer26e_dwg.py` → `out/dwg/`), the wiring schematic, routing and pin-outs (`fischer26e_wire.py` → `out/wire/`), the operating manual (`out/Fischer26E - Operating Manual.md`), the fleet life-cost model (`fischer26e_cost.py`: attrition is 88% of a station-year at 5% loss per sortie) and `Fischer26E - Ownership, Licence and Export Control.md` (ownership, the licence conflict, controlled items) (section 1f, `Fischer26E - Handover Rev 12 (2026-11-02).md`). Every new output carries the owner line: (c) 2026 Jan Fischer / Fischer Ventures EOOD, Bulgaria, proprietary design and software of the owner; **Revision 13** ("fix everything") closes what rev 12 left open where the package can: the open-source marking withdrawn from every file; `fischer26e_gcs.py` (the ground control station: seats, commands, displays, links, emission discipline), `fischer26e_sora.py` (JARUS SORA 2.5: 8 m column, GRC/ARC/SAIL for the test programme and a rural sortie, tables CITED), `out/Fischer26E - QA Plan.md`, `Fischer26E - Configuration Management Plan.md`, `out/Fischer26E - Training Syllabus.md`, `Fischer26E - Support Terms.md`, the Jetson navigation decision logic as a tested reference implementation (`jetson/`, not flight software), general tolerance/material/surface notes on every drawing sheet (ASSUMED, R-DWG-1), and a corrected fatigue life in the manual (rev 12 divided 1 by the whole-life Miner sum; the life is N_SORTIES_LIFE / D) (section 1g, `Fischer26E - Handover Rev 13 (2026-11-02).md`);
see `Fischer26E - Design Report.md`,
`briefs/Fischer26E - Rebaseline 6.md`, `Fischer26E - Build State.md` and `Fischer26E - Radio Security.md`. The relay-only airframe is re-sized in `fischer26e_ro.py` (`Fischer26E - Relay-Only Section.md`); the verification pass is in `research/`; website wording awaiting sign-off is in `Fischer26E - Website Alignment.md`.)

Everything here is **executable**. There are no numbers in this package that
you have to take on trust: every figure in every report is either a cited
input with its source named on the same line, or the output of code you can
run. If you doubt a number, run the file that prints it.

Pure Python 3 standard library — `math`, `cmath`, `dataclasses`, `itertools`.
No numpy, no scipy, no network, no file I/O outside the page generators,
`loft`'s geometry outputs and `ardu`'s autopilot files. Deterministic: no
clocks, no randomness, byte-identical output on every run. The one exception
is `ardupilot/`: the SITL flight model talks UDP to ArduPilot and draws seeded
turbulence, and its runs are recorded, not rebuilt (see `ardupilot/Fischer26E - ArduPilot Read Me.md`).

**Licence: proprietary. Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.**

**Read `Fischer26E - Design Report.md` first.** It says what the aircraft is, what the
package found, and which headline numbers the encyclopedia page has to change.

---

## The files, in dependency order

Every module imports the layers below it and **never redefines a number that
already exists upstream**. Copying a literal from another file is the single
defect class this package was built to eliminate; `test_26e.py` enforces it.

### Layer 1 — the aircraft

| file | what it holds |
|---|---|
| `fischer26e_pd.py` | ISA, requirements, the cell and pack, geometry, drag polar, weight and balance with a what-is-fitted CG envelope, electric propulsion match, the **design fixed point** (mass is solved, not asserted: R-PD-MASS / R-PD-VC / R-PD-CELL), performance across the envelope. MTOW, `S_REF`, `B_SPAN`, `MAC`, `CLMAX_3D`, `PACK`, `MASS_ITEMS`, `HOTEL_W` — the authority for all of them. |

### Layer 2 — structures and dynamics

| file | what it holds |
|---|---|
| `fischer26e_sd.py` | V-n on the derived cruise speed (gust-critical), Schrenk loads with point-mass relief from the mast gimbals, spar/web sizing, joints (root, catapult shoe, pack retention, booms, gimbal mount), static stability and trim, control authority, aeroelastic requirements, recovery sizing. Imports layer 1. |

### Layer 3 — one module per discipline

Each closes one row of `Fischer26E - Completion Status.md`. Each imports layers 1–2,
prints an 80–96 column fixed-width report, and ends in a `selfcheck()` that
asserts its own internal consistency and is called from `main()`.

| file | discipline |
|---|---|
| `fischer26e_prop.py` | Propeller BEMT map, electric motor/ESC map, climb and cruise equilibria at altitude |
| `fischer26e_install.py` | Motor and ESC installation, cooling at −40/+50 °C, pack build-up, BMS, bus |
| `fischer26e_dyn.py` | Inertia roll-up, longitudinal and lateral-directional modes, turbulence, gimbal coupling |
| `fischer26e_flutter.py` | Wing and tail-on-booms flutter, divergence, reversal, fatigue spectrum |
| `fischer26e_isr.py` | Cooled-MWIR / EO imaging chain, GSD, GIQE NIIRS, coverage, geolocation error |
| `fischer26e_rec.py` | Parachute sizing, reefing, opening shock, airbag landing, drift |
| `fischer26e_loft.py` | Outer mould line, sections, packaging, OBJ/DXF/SVG outputs under `out/` |
| `fischer26e_sys.py` | Electrical load, hotel power, datalinks, Starlink, harness |
| `fischer26e_lam.py` | Classical lamination theory, allowables, ply schedules, ply-built structural mass |
| `fischer26e_env.py` | Thermal environment, cold soak, solar load, icing, heaters, the avionics bay at cold (rev 7) |
| `fischer26e_ops.py` | Pneumatic catapult design, launch/recovery envelope, 24 h overwatch logistics, ground hazards |
| `fischer26e_sig.py` | Radar, IR, acoustic and visual signatures; what altitude costs in station time |
| `fischer26e_mass.py` | The composed weight statement, CG envelope, mission re-run, growth gates (wave 2) |
| `fischer26e_mfg.py` | Manufacturing plan, tooling, BOM and cost, acceptance test procedure (wave 2) |
| `fischer26e_fcs.py` | Control laws, stability margins, notch, terrain following, reversion modes (wave 2) |
| `fischer26e_ardu.py` | `fcs`'s laws as an ArduPlane Plane-4.7.1 parameter file, the SITL flight model's data, Lua recovery and icing scripts, the sortie mission (rev 6: the descent leg at V_Cmax) |
| `fischer26e_relay.py` | The mesh-backbone role: burst peak current, RELAY_RESERVE adjudicated, Starlink Mini pointing in the orbit, `would_break_link_to()`, identification-antenna placement (rev 4); the antenna in the orbit and the stand-off behind the line (rev 8, 3.9-3.10) |
| `fischer26e_nav.py` | Navigation and control under denial (rev 8): dead reckoning over the sortie, VIO, image-referenced fixes, GNSS under jamming (J/S, CRPA), geolocation and mesh re-budgeted per chain, the no-RTL rally policy, Starlink under denial, the ArduPilot mapping |
| `fischer26e_wind.py` | Wind aloft (rev 8): holding a ground-fixed orbit in wind, what it costs in station time, a climatology (PLACEHOLDER until `research/era5_wind_650hPa.py` replaces it), availability by month, the fleet on the expected station time |
| `fischer26e_modes.py` | Flight-controller behaviour (rev 8): the mode set, the sortie state machine, the failsafe matrix, arming without GNSS, the operator's MAVLink command set, the RC handset's place, the parameter rows and the flight-test overlay |
| `fischer26e_ftp.py` | The flight-test plan (rev 8): ground gates, the rail campaign, nine flight phases with entry gates and acceptance numbers, the programme's flights, hours, energy and loss probability |
| `fischer26e_aj.py` | Anti-jamming (rev 9): the jammer in every link budget (mesh ground and air-to-air hops, C2, GNSS), each mitigation as decibels and a cost, L5 and the airframe shield for GNSS, the mesh as a jammer locator, buffer-and-burst, the recommended fit |
| `fischer26e_hard.py` | The hardened ISR configuration (rev 10): the threat as the design case, the dependency audit, the full fit with the onboard reference map and recorder, the aircraft re-converged to carry it, the silent sortie, the denied-day sortie step by step, what hardening does not buy |
| `fischer26e_cell.py` | The cell measurement (rev 11): the chain from the announced Wh/kg to the flown energy, the cell's duty profile, twelve tests with acceptance numbers from the mission, the fade budget, sensitivity to delivered energy, sample/equipment/duration, the measured-quantity-to-symbol mapping |
| `fischer26e_dwg.py` | The drawing set (rev 12): five A3 SVG sheets at stated scales (GA 1:25, wing 1:10, pod 1:8 with a 1:5 section, tail, sections) from `loft`/`sd`/`sys`, and `Fischer26E - Parametric Model.scad` (pod and wing polyhedra, booms, tails, turret, mast, prop) for CAD import. R-DWG-1..3. |
| `fischer26e_wire.py` | The wiring (rev 12): the schematic, the routing on the pod from `sys.STATIONS`, and the pin-outs, all from `sys.HARNESS` and `icd.DATA_LINKS`; 23 runs, 83 conductors, 179 m. Pin names ASSUMED (R-WIRE-1). |
| `fischer26e_cost.py` | The fleet life-cost model (rev 12): unit prices from `mfg`, the station from `ops`, the pack as a consumable from `cell`, attrition from `mfg`'s loss sweep; one station-year by line, per station-hour, sensitivity. Ground kit, crew, fuel, utilisation ASSUMED. R-COST-1..3. |
| `fischer26e_gcs.py` | The ground control station (rev 13): the four links that terminate at it, five seats owning the fifteen `modes` commands without overlap, eight display pages, power and mast, emission discipline, ASSUMED set-up times. R-GCS-1..4. |
| `fischer26e_sora.py` | The safety case (rev 13): JARUS SORA 2.5 iGRC/mitigation/SAIL tables and the AEC-to-ARC table (CITED) applied to the aircraft; SAIL I for the test programme in segregated airspace, IV without; rural sortie SAIL IV; OSO titles with the package's evidence index. R-SORA-1..5. |
| `fischer26e_icd.py` | The interface control document (rev 8): rails and loads, the pack interface, data links and protocols, servo channels, antennas, joints, the launcher and charger, configuration items |

### `ardupilot/` — the aircraft in ArduPilot's simulator

`sim26e.py` (JSON SITL flight model), `run_sitl.py`, `analyze_sitl.py`,
`sitl_results.json` (the recorded runs; see `Fischer26E - Build State.md` for which aircraft each was flown on) and its own `Fischer26E - Read Me.md`: how to load
the parameter file on an aircraft and how to reproduce every run.

### Page generators

`gen_26e_<tag>_page.py` runs its module, captures the listing and writes
`out/Fischer26E - Chapter <TAG>.md` with YAML frontmatter. The prose interpolates
numbers from the module — nothing is typed in by hand.

### The harness and the verification layer

| file | what it does |
|---|---|
| `Fischer26E - Layer 3 Specification.md`, `briefs/` | The contributor spec, the per-module briefs, `briefs/Fischer26E - Rebaseline 2.md` (the 1.5 h re-baseline), `briefs/Fischer26E - Rebaseline 3.md` (the margin, the cold corner and the cross-audit closures) and `briefs/Fischer26E - Rebaseline 4.md` (the handover of 2026-10-06: relay duty, identification set, ArduPilot). |
| `build_all.py` | Builds the package. Discovers modules and generators by **globbing**, so a new module is picked up with no edit here. |
| `test_26e.py` | Regression suite: determinism, source hygiene, cross-module consistency, selfchecks, pages, the ledger, the licence. |
| `provable_claims.py` | Independently recomputed claims — a second implementation that imports only layers 1–2. |
| `audit_crosscheck.py` | Re-tests every contradiction adjudicated in `Fischer26E - Cross Audit.md`. PASS = the two sides agree; FAIL = the contradiction is live. |
| `requirements_register.py` | The single index of every `R-<TAG>-<n>` (rev 8): issuer, owner, `sys`'s compliance verdict, the `ftp` phase that closes it, every page that cites it. Writes `out/Fischer26E - Requirements Register.md`. |
| `cell_bench_reduce.py` | NOT part of the build: reads the cell bench's CSV (format printed by `--format`) and prints the `pd`/`env`/`sys` symbols the measurement replaces (R-CELL-5). |
| `research/era5_wind_650hPa.py` | NOT part of the build: the CDS-API script that replaces `wind`'s PLACEHOLDER climatology from ERA5 (R-WIND-2). |
| `Fischer26E - Completion Status.md` | The honest ledger of what is and is not done. |
| `Fischer26E - Ownership, Licence and Export Control.md` | Ownership (Jan Fischer / Fischer Ventures EOOD, proprietary, all rights reserved), the record of the open-source marking withdrawn at rev 12, and the controlled items by regime with each left open for counsel. |
| `out/Fischer26E - QA Plan.md`, `out/Fischer26E - Training Syllabus.md` | Generated by `make_26e_qa.py` / `make_26e_training.py` (rev 13): incoming inspection, build record, the 61-line ATP, configuration table, qualification gates, inspection and life, nonconformance; the syllabus per seat with the failsafe matrix and state machine. |
| `Fischer26E - Changes Rev 8-13 (EN).md` / `.pdf`, `Fischer26E - Changes Rev 8-13 (UK).md` / `.pdf` | Every change from revision 8 to 13a, in English and Ukrainian: owner decisions, per-revision changes, the corrected fatigue error, what remains open (2026-11-03). |
| `Fischer26E - Configuration Management Plan.md`, `Fischer26E - Support Terms.md` | The CM plan (baselines, change control, status accounting, audits) and the support framework with every commercial term marked [owner] (rev 13). |
| `jetson/` | `f26nav`: the EKF source-set manager (R-AJ-8), position sigma, time ceiling and VISION_POSITION_ESTIMATE fields, parameters exported by `make_26e_jetson_params.py`; 7 unit tests. Not flight software. |
| `out/Fischer26E - Specification.md`, `out/Fischer26E - Operating Manual.md` | Generated by `make_26e_spec.py` / `make_26e_manual.py` (rev 12): the one-page spec with † on every ASSUMED figure, and the manual (limits, pre-flight, launch, sortie, recovery, pack handling, inspection and life, silent sortie). |
| `Fischer26E - Cross Audit.md` | Numbered adjudications of every cross-module disagreement. |
| `Fischer26E - Build State.md` | The verification record for this release. |

---

## How to build

```sh
python3 build_all.py            # full build; writes every page into out/
python3 build_all.py --list     # print the discovered build order and stop
python3 build_all.py --modules-only
python3 build_all.py --quiet    # summary table only
```

`build_all.py` runs each module and generator in its own interpreter, records
exit code, wall time, stdout size and selfcheck result, prints a fixed-width
summary and writes `out/build_manifest.json`. **It fails loudly and exits
non-zero** on a non-zero exit, a traceback, `nan`/`inf` in a listing, an empty
listing, a page not written, an unformatted `{...}` placeholder, or a
`selfcheck()` that does not pass.

Several layer-3 modules import many siblings and take 30–90 s each; a full
build is tens of minutes on one core.

## How to test

```sh
python3 test_26e.py             # everything, including determinism (~25 min)
python3 test_26e.py --fast      # skip slow modules; skips are REPORTED
python3 provable_claims.py --check      # the ledger; exits non-zero if any claim fails
python3 provable_claims.py --snapshots  # the re-baseline checklist
python3 audit_crosscheck.py             # live contradiction count
python3 requirements_register.py        # out/Fischer26E - Requirements Register.md: every R-id, issuer, owner, status, ftp phase (rev 8)
python3 requirements_register.py --check   # exit 1 on an id cited by no module (none at rev 8)
```

> **A failing test is the suite doing its job.** Do not weaken one to get a
> green run. Fix the module, or record the finding as an `UPSTREAM FINDING`.

---

## The honesty conventions

**`ASSUMED`** — a number that is neither derived in this file nor cited. Every
module ends in an `ASSUMPTIONS` list naming each one. An assumption is not a
defect; an *unlabelled* assumption is.

**`REQUIREMENT`** — where only a real test answers (cell on the bench at
−40 °C, GVT, whirl rig, drop test, icing tunnel, flyover), the report states a
test and an acceptance number instead of a computed margin, as `R-<TAG>-<n>`.

**`UPSTREAM FINDING`** — where a module believes a layer below it has a
defect, it does **not** edit that file. It names the file, the symbol and the
corrected number. Disagreement is published, not silently patched.

* **Compute, do not assert.** No decimal literal in prose or in a report line
  that is not a cited input or the result of code in the same file.
* **State failures.** A margin that is negative, a requirement the aircraft
  cannot meet, a cell that has no −40 °C rating — say so, quantify it, and
  write the requirement or the fix. Do not tune an input until the answer is
  green.

## Scope

The package covers the airframe, propulsion, energy, structures, dynamics,
control, recovery, imaging chain, manufacturing, ground operations and the
aircraft's own passive signatures. RF emission budgets and threat/survival
modelling are out of scope; they belong to the operator's EMCON and
mission-planning process. Revision 4 books the relay and identification
emitters as power, mass, heat and antenna placement, nothing more. Revision 8
brings navigation and control under denial, the autopilot's behaviour and the
wind aloft into scope; jammer powers appear only as the independent variable
of a J/S table, and the stand-off behind the line only as a sensitivity.

---

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
