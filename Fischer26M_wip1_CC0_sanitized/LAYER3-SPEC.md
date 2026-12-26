# FISCHER 26-M — LAYER 3 CONTRIBUTOR SPEC (read this before writing anything)

You are writing ONE module of a real preliminary/detail-design package for the
Fischer 26-M, a 40.7 kg catapult-launched composite UAV that carries four 3.5 kg
semi-recessed stores. Layers 1 and 2 already exist in this directory:

* `fischer26m_pd.py`  — layer 1: ISA, geometry, drag polar, weights/CG, propulsion match, performance
* `fischer26m_sd.py`  — layer 2: V-n, Schrenk loads, spar/web sizing, joints, static stability, control, separation, recovery sizing
* `26M-COMPLETION-STATUS.md` — the honest ledger of what is and is not done. Your module closes one row of it.

## Non-negotiable house rules

1. **Read `fischer26m_pd.py` and `fischer26m_sd.py` first.** Match their style exactly:
   module docstring stating WHAT THIS IS / WHAT THIS IS NOT / METHOD AND SOURCES,
   box-drawing section separators (`# ───── name`), report functions that print an
   80–96 col fixed-width listing, a `main()` that runs them all, and an
   `ASSUMPTIONS` list at the end naming every number that is assumed rather than
   derived or cited.
2. **Never redefine a number that already exists.** Import it:
   `import fischer26m_pd as pd`, `import fischer26m_sd as sd`. MTOW, S, B, MAC,
   CLMAX, the CG envelope, the spar, the V-n limits, the drag polar — all exist.
   Copying a literal from another file is the single defect this package was
   built to eliminate. If you need something layer 1/2 has, import and call it.
3. **Compute, do not assert.** No decimal literal in prose or in a report line
   that is not either (a) a cited input with its source named inline, or (b) the
   result of code in the same file. Every claim must be re-derivable by running
   the file.
4. **State failures.** If your analysis shows the aircraft does not close — a
   mode that is unstable, a margin that is negative, a servo that does not exist
   — say so in the report, quantify it, and write the requirement or the fix that
   would close it. Do NOT tune an input until the answer is green. The previous
   revision of this package was found to have inverted a sign to turn two failing
   trim corners into published passes; that is the failure mode to avoid.
5. **Honest fidelity labels.** Where the method is empirical/handbook rather than
   first-principles, say which handbook and what its validity band is. Where a
   real test is the only honest answer (GVT, dyno, tunnel, drop), state it as a
   REQUIREMENT with an acceptance number, not as a computed margin.
6. **Pure stdlib.** `math`, `cmath`, `dataclasses`, `itertools` only. No numpy,
   no scipy — write the small linear algebra you need (2×2/4×4 eigenvalues,
   QR/complex root finding, Gauss elimination) inline. Layers 1–2 are stdlib and
   must stay runnable anywhere.
7. **Deterministic.** No randomness, no clocks, no file I/O other than the page
   generator.
8. **Your file must run clean**: `python3 <yourfile>.py` exits 0 and prints its
   report. Run it. Then run `python3 fischer26m_pd.py` and
   `python3 fischer26m_sd.py` to prove you did not break them (you must not
   modify them; if you believe layer 1/2 has a real defect, do NOT edit it —
   write the finding into a section of your own report named
   `UPSTREAM FINDING` with the file, the line and the corrected number).
9. **Self-check block.** End the module with a `def selfcheck()` that asserts the
   internal consistency of your own results (energy balances, sign conventions,
   limiting-case behaviour: e.g. zero-speed, zero-mass, symmetric cases) and is
   called from `main()`. If an assert fires, the file must fail loudly.
10. **Units** in every printed line. SI, with the customary engineering unit in
    parentheses where it aids reading (kN, kW, Nm, m/s, kt only if useful).

## Page generation

Also write `gen_26m_<tag>_page.py` next to your module, modelled on
`gen_26m_sd_page.py`: it captures `main()`'s listing and emits a markdown page to
`out/pages_fischer26m_<tag>.md` with YAML frontmatter of the same shape as
`pages_fischer26m_sd.md` (open that file to copy the frontmatter keys). The prose
must interpolate numbers from the module — no typed literals. Create the `out/`
directory if missing (the generator already resolves `../../out`; change the path
to a plain `out/` beside the sources).

## Deliverable

* `fischer26m_<tag>.py` — the analysis module
* `gen_26m_<tag>_page.py` — the page generator
* both runnable, both deterministic
* a short `RESULT` summary in your final message: what closed, what is still
  open, what the module found that changes the aircraft, and any number that
  contradicts an existing published figure in layers 1–2.

Do not touch: `fischer26m_pd.py`, `fischer26m_sd.py`, `provable_claims.py`,
`26M-COMPLETION-STATUS.md`, or any file belonging to another module.
