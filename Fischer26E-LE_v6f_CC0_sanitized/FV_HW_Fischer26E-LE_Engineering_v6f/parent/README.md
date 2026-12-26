# Fischer 26E — design package

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

A preliminary/detail-design package for the **Fischer 26E**, a battery-electric,
catapult-launched, parachute-recovered high-altitude ISR mapper: a cooled-MWIR
zoom gimbal on the belly, a Starlink Mini backhaul, two wing mast gimbals and a
dorsal dome mast, 1.5 h on station at 3,200 m AGL over Nordic and Sahel
terrain, −40 to +50 °C. (The F.7E page asks for four hours; this package shows
why that aircraft does not exist and re-baselines to the operator's 1.5 h in
clear air on an ISA day, sized with a 5% margin. Revision 3: 61.57 kg, 1.60 h;
see `26E-DESIGN-REPORT.md`.)

Everything here is **executable**. There are no numbers in this package that
you have to take on trust: every figure in every report is either a cited
input with its source named on the same line, or the output of code you can
run. If you doubt a number, run the file that prints it.

Pure Python 3 standard library — `math`, `cmath`, `dataclasses`, `itertools`.
No numpy, no scipy, no network, no file I/O outside the page generators and
`loft`'s geometry outputs. Deterministic: no clocks, no randomness,
byte-identical output on every run.

**Licence: Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.**

**Read `26E-DESIGN-REPORT.md` first.** It says what the aircraft is, what the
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

Each closes one row of `26E-COMPLETION-STATUS.md`. Each imports layers 1–2,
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
| `fischer26e_env.py` | Thermal environment, cold soak, solar load, icing, heaters |
| `fischer26e_ops.py` | Pneumatic catapult design, launch/recovery envelope, 24 h overwatch logistics, ground hazards |
| `fischer26e_sig.py` | Radar, IR, acoustic and visual signatures; what altitude costs in station time |
| `fischer26e_mass.py` | The composed weight statement, CG envelope, mission re-run, growth gates (wave 2) |
| `fischer26e_mfg.py` | Manufacturing plan, tooling, BOM and cost, acceptance test procedure (wave 2) |
| `fischer26e_fcs.py` | Control laws, stability margins, notch, terrain following, reversion modes (wave 2) |

### Page generators

`gen_26e_<tag>_page.py` runs its module, captures the listing and writes
`out/pages_fischer26e_<tag>.md` with YAML frontmatter. The prose interpolates
numbers from the module — nothing is typed in by hand.

### The harness and the verification layer

| file | what it does |
|---|---|
| `LAYER3-SPEC.md`, `briefs/` | The contributor spec, the per-module briefs, `briefs/REBASELINE-2.md` (the 1.5 h re-baseline) and `briefs/REBASELINE-3.md` (the margin, the cold corner and the cross-audit closures). |
| `build_all.py` | Builds the package. Discovers modules and generators by **globbing**, so a new module is picked up with no edit here. |
| `test_26e.py` | Regression suite: determinism, source hygiene, cross-module consistency, selfchecks, pages, the ledger, the licence. |
| `provable_claims.py` | Independently recomputed claims — a second implementation that imports only layers 1–2. |
| `audit_crosscheck.py` | Re-tests every contradiction adjudicated in `26E-CROSS-AUDIT.md`. PASS = the two sides agree; FAIL = the contradiction is live. |
| `26E-COMPLETION-STATUS.md` | The honest ledger of what is and is not done. |
| `26E-CROSS-AUDIT.md` | Numbered adjudications of every cross-module disagreement. |
| `26E-BUILD-STATE.md` | The verification record for this release. |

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
mission-planning process.

---

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
