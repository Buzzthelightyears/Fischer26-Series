# BRIEF — verification harness: build script, regression tests, provable claims

The package's whole ethos is that every number is re-derivable by running the code.
Eight new modules just landed (`prop, install, dyn, flutter, cav, rec, loft, sys`,
with `lam`, `mfg`, `mass` possibly arriving while you work). Nothing ties them
together and nothing proves they keep working. Build that.

## 1. `/home/claude/work/build_all.py`
One command that builds the whole package: runs every `fischer26m_*.py` module and
every `gen_26m_*_page.py` generator in dependency order, captures exit codes and
runtimes, writes every page into `out/`, and prints a build summary table (module,
status, runtime, output size, selfcheck result). It must FAIL LOUDLY and non-zero if
anything fails — the completion-status file records that a previous build "printed
OK" while a broken announcement had blanked the site footer, so a build that hides a
failure is the specific defect this package exists to avoid. Discover the modules by
globbing rather than hardcoding a list, so a new module is picked up automatically.
Handle the pre-existing bug where `gen_26m_pd_page.py` and `gen_26m_sd_page.py`
resolve their output to `../../out`, which does not exist: detect it and make the
build work without editing those two files (pass a path, create the directory, or
copy the result — your call, but say which and why).

## 2. `/home/claude/work/test_26m.py`
A regression suite, pure stdlib `unittest`, fast (seconds, not minutes), that would
have caught the defects this package has actually suffered. At minimum:
* **Determinism**: every module produces byte-identical output on two runs.
* **No stale literals**: a source-scanning test that finds decimal literals in one
  module duplicating a constant another module exports — the single defect class the
  package was built to eliminate. Start from the known cases (`4.60` for FUEL_MASS,
  `0.72` for prop efficiency, `0.18` for RECESS_DEPTH, `0.305` / `-0.0344` in the page
  generators) and generalise.
* **No double binding**: a test that flags a module-level name assigned twice at
  module scope with different values (a real live defect: `MIN_PLY` in
  `fischer26m_sd.py` is set at line 161 and silently re-bound at line 336).
* **Cross-module consistency**: MTOW, S, CLMAX, the CG limits and the V-n limits must
  be identical wherever two modules state them.
* **Every module's `selfcheck()` runs and passes.**
* **Physical sanity**: efficiencies in (0,1], masses positive, margins finite, no NaN
  or inf anywhere in any module's printed output.
* **The pages regenerate** and contain no unformatted placeholder or `nan`.

## 3. Extend `provable_claims.py`
It currently proves 168 claims and passes. ADD claims for the layer-3 results —
propeller efficiency and the BEMT/momentum limit, the Willans BSFC point, the
opening-shock and reefing-ratio relation, the flutter margin, the cavity-drag
build-up, the electrical load sum, the link budget and radio horizon, the inertia
roll-up, the fatigue damage sum. Follow the existing `Claim` dataclass exactly: id,
category, title, claim, source formula with its reference, `calc()`, `verify()`,
citation. Keep the Swedish report text style of the existing file. Do NOT change or
delete any existing claim, and `python3 provable_claims.py --check` must still exit 0
with every claim verified, old and new. Each new claim must be independently computed
inside `provable_claims.py` (that is the point — it is a second implementation that
checks the first), not imported from the module it verifies.

## 4. `README.md` in `/home/claude/work`
Short. What each file is, in dependency order; how to build; how to test; how to read
the honesty conventions (ASSUMED, REQUIREMENT, UPSTREAM FINDING); and the licence
line the package already carries (CC BY-SA 4.0, FSG-A).

Report back with: the build result, the test results (including any test that FAILS
against the current code — do not weaken a test to make it pass; a failing test that
documents a real defect is the correct outcome, just say so clearly), and the new
claim count.
