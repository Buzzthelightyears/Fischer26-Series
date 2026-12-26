# Fischer 26-M — design package

A preliminary/detail-design package for the **Fischer 26-M**, a 40.7 kg
catapult-launched composite UAV carrying four 3.5 kg semi-recessed stores.

Everything here is **executable**. There are no numbers in this package that
you have to take on trust: every figure in every report is either a cited
input with its source named on the same line, or the output of code you can
run. If you doubt a number, run the file that prints it.

Pure Python 3 standard library — `math`, `cmath`, `dataclasses`, `itertools`.
No numpy, no scipy, no network, no file I/O outside the page generators.
Deterministic: no clocks, no randomness, byte-identical output on every run.

**Licence: CC BY-SA 4.0 — FSG-A Fjärrstridsgrupp Alfa.**

---

## The files, in dependency order

Every module imports the layers below it and **never redefines a number that
already exists upstream**. Copying a literal from another file is the single
defect class this package was built to eliminate; `test_26m.py` enforces it.

### Layer 1 — the aircraft

| file | what it holds |
|---|---|
| `fischer26m_pd.py` | ISA atmosphere, geometry, drag polar, weights and CG, propulsion match, performance. MTOW, `S_REF`, `MAC`, `CLMAX`, `FUEL_MASS`, `STORE_ARMS`, `RECESS_DEPTH` — the authority for all of them. |

### Layer 2 — structures and dynamics

| file | what it holds |
|---|---|
| `fischer26m_sd.py` | V-n diagram, Schrenk spanwise loads, spar and web sizing, joints, static stability, control, store separation, recovery sizing. Imports layer 1. |

### Layer 3 — one module per discipline

Each closes one row of `26M-COMPLETION-STATUS.md`. Each imports layers 1-2,
prints an 80-96 column fixed-width report, and ends in a `selfcheck()` that
asserts its own internal consistency and is called from `main()`.

| file | discipline |
|---|---|
| `fischer26m_prop.py` | Propeller BEMT map, Willans-line part-load fuel map, launch and cruise equilibria |
| `fischer26m_install.py` | Engine installation, mounts, cooling, firewall, fuel system |
| `fischer26m_dyn.py` | Inertia roll-up, longitudinal and lateral-directional modes, handling |
| `fischer26m_flutter.py` | Binary bending-torsion flutter, divergence, control reversal, fatigue spectrum |
| `fischer26m_cav.py` | Semi-recessed cavity aerodynamics, store separation trajectories |
| `fischer26m_rec.py` | Parachute sizing, opening shock, reefing schedule, landing attenuation |
| `fischer26m_loft.py` | Outer-mould-line loft, sections, 3-view and OBJ/DXF output |
| `fischer26m_sys.py` | Actuators, electrical load, power budget, datalink and RF budget |
| `fischer26m_lam.py` | Laminate mechanics, CLT, ply schedules, allowables |
| `fischer26m_mfg.py` | Manufacturing plan, tooling, cure cycles, acceptance tests |
| `fischer26m_mass.py` | Mass properties roll-up and mission mass accounting |

### Page generators

`gen_26m_<tag>_page.py` runs its module, captures the listing and writes
`out/pages_fischer26m_<tag>.md` with YAML frontmatter. The prose interpolates
numbers from the module — nothing is typed in by hand.

> **Known upstream bug.** `gen_26m_pd_page.py` and `gen_26m_sd_page.py` resolve
> their output to `../../out`, which is outside this directory and does not
> exist, so running them directly raises `FileNotFoundError`. They are layer-1/2
> sources and the harness is not allowed to edit them. `build_all.py` therefore
> **passes a path**: it launches every generator through an in-process shim that
> rebinds the generator's module-level `OUT`/`OUTDIR` to `out/` beside the
> sources and creates the directory. Nothing on disk is edited, the generator's
> own prose and formatting code is untouched, and the shim is uniform across all
> generators, so one that already resolves `out/` correctly is unaffected. The
> alternative — letting it write to an out-of-tree `/out` and copying the file
> back — would leave the escape-the-package behaviour in place.

### The harness

| file | what it does |
|---|---|
| `build_all.py` | Builds the package. Discovers modules and generators by **globbing**, so a new module is picked up with no edit here. |
| `test_26m.py` | Regression suite. Every test exists because something real went wrong. |
| `provable_claims.py` | 200 independently recomputed claims. The ledger. |
| `audit_crosscheck.py` | Cross-module audit, output in `26M-CROSS-AUDIT.md`. |
| `26M-COMPLETION-STATUS.md` | The honest ledger of what is and is not done. |

---

## How to build

```sh
python3 build_all.py            # full build; writes every page into out/
python3 build_all.py --list     # print the discovered build order and stop
python3 build_all.py --modules-only
python3 build_all.py --quiet    # summary table only
```

`build_all.py` runs each module and generator in its own interpreter and
records exit code, wall time, stdout size and selfcheck result, then prints a
fixed-width summary and writes `out/build_manifest.json`.

**It fails loudly and exits non-zero.** `26M-COMPLETION-STATUS.md` records a
build that "printed OK" while a broken announcement had blanked the site
footer, deleted the CC BY-SA notice and killed the site JavaScript. A build
that hides a failure is the specific defect this file exists to avoid, so any
of the following **fails the build**:

* a non-zero exit code
* a traceback on stderr, even with return code 0
* `nan` or `inf` anywhere in a module's listing
* a module that prints nothing — a truncated or half-written module that
  imports cleanly and exits 0 is exactly the "printed OK while broken" case
* a page that was not written, or written empty
* an unformatted `{...}` placeholder in a page
* a `selfcheck()` that exists but does not pass
* zero modules discovered

Things that are merely *missing* rather than *wrong* — a module with no
`selfcheck()`, a generator with no module — are reported as **WARN**, listed
again in the footer, and do not by themselves fail the build.

## How to test

```sh
python3 test_26m.py             # everything, including determinism
python3 test_26m.py --fast      # skip modules slower than the fast budget;
                                # skips are REPORTED, never silently dropped
python3 build_all.py && python3 test_26m.py --fast     # the usual loop
python3 provable_claims.py --check      # the ledger; exits 1 if any claim fails
```

The suite reuses `build_all.py`'s captured output in `out/build/` when that
build is newer than the sources, so the slow modules are not re-run.

What it checks, and why each check exists:

* **Determinism** — every module byte-identical on two runs. A number that is
  not reproducible is not a proof.
* **No stale literals** — a decimal literal repeated in one file where another
  module already exports a constant of that value. This is the defect class the
  package was built to eliminate.
* **No shadowed constants** — a local whose name matches an upstream constant
  but whose value disagrees with it.
* **No double binding** — a module-scope name assigned twice with different
  values, so the comment on the first binding describes a value nothing uses.
* **Cross-module consistency** — MTOW, `S_REF`, `CLMAX`, the CG limits and the
  V-n limits identical wherever two modules state them.
* **Selfchecks** — every layer-3 module defines `selfcheck()`, calls it from
  `main()`, and it passes.
* **Physical sanity** — efficiencies in (0,1], masses positive, every exported
  constant finite, no `nan` or `inf` in any printed output.
* **Pages** — they regenerate, carry the house frontmatter, name their source
  module and contain no unformatted placeholder.

> **A failing test is the suite doing its job.** Do not weaken one to get a
> green run. Fix the module, or record the finding as an `UPSTREAM FINDING`.
> Every failure message names the file, the line and the authority the value
> should have come from.

---

## The honesty conventions

Three labels appear throughout the reports. They are load-bearing — the whole
point of the package is that a reader can tell derived numbers from assumed
ones without reading the code.

**`ASSUMED`** — a number that is neither derived in this file nor cited from a
source. Every module ends in an `ASSUMPTIONS` list naming every one of them.
An assumption is not a defect; an *unlabelled* assumption is.

**`REQUIREMENT`** — where a real test is the only honest answer, the report
states a test and an acceptance number rather than a computed margin. GVT,
dyno, wind tunnel, whirl rig, drop test. A requirement is written as
`R-<TAG>-<n>` with what must be measured and what it must show.

**`UPSTREAM FINDING`** — where a module believes a layer below it has a real
defect, it does **not** edit that file. It writes a section naming the file,
the line and the corrected number. Layers 1 and 2 are frozen; disagreement is
published, not silently patched.

Two more rules govern what may be written at all:

* **Compute, do not assert.** No decimal literal in prose or in a report line
  that is not either a cited input with its source named inline, or the result
  of code in the same file.
* **State failures.** A mode that is unstable, a margin that is negative, a
  servo that does not exist — say so, quantify it, and write the requirement or
  the fix that would close it. Do not tune an input until the answer is green.
  A previous revision of this package was found to have inverted a sign to turn
  two failing trim corners into published passes. That is the failure mode
  everything here is arranged to prevent.

## The claims ledger

`provable_claims.py` is the inverse of a linter: it takes a claim the package
publishes and **proves it with code**. Each `Claim` carries an id, a category,
the claim in prose, the source formula with its reference, a `calc()` that
recomputes it, an expected value with a tolerance, and the pages that cite it.

The layer-3 claims are deliberately a **second implementation**: they recompute
the propeller momentum limit, the Willans BSFC point, the reefing ratio, the
flutter margin, the cavity-drag build-up, the electrical load sum, the link
budget and radio horizon, the inertia roll-up and the Miner damage sum
*without importing the module that produced them*. If the two implementations
disagree, one of them is wrong and the claim fails.

A claim whose tolerance swallows its own value proves nothing, and the test
suite rejects those too.

```sh
python3 provable_claims.py              # full report
python3 provable_claims.py --verbose
python3 provable_claims.py --markdown   # table for the wiki
python3 provable_claims.py --check      # exit 1 if any claim fails
```

---

CC BY-SA 4.0 — FSG-A Fjärrstridsgrupp Alfa.
