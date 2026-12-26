# BRIEF — cross-module audit and adjudication (writes a document, not a module)

Eight layer-3 modules were written in PARALLEL by agents that could not see each
other's work. They now sit alongside layers 1-2 in /home/claude/work:
`prop, install, dyn, flutter, cav, rec, loft, sys` (each `fischer26m_<tag>.py` with
`out/pages_fischer26m_<tag>.md`), plus `lam`, `mfg` and `mass` which may appear while
you work — include them if they are there and runnable.

Your job is the thing no individual module could do: find where they CONTRADICT each
other or the layers below, and adjudicate.

## Deliverable
`/home/claude/work/26M-CROSS-AUDIT.md` — no code module, no page generator. Plus,
where a defect is cheap and unambiguous to prove, a small pure-stdlib script
`/home/claude/work/audit_crosscheck.py` that mechanically re-tests the numeric
contradictions you found (each as a named check printing PASS/FAIL with both values
and the source line), so the finding is reproducible rather than asserted. Do NOT
modify any `fischer26m_*.py` module — findings only.

## What to do
1. **Run everything.** Every module, and every page generator. Record what passes,
   what fails, and the runtime. Note any module that is not deterministic (run it
   twice and diff).
2. **Build a claim ledger.** Extract the headline numbers each module publishes —
   mission radius, endurance, MTOW, CD0, L/D, CG limits, static margin, stall speed,
   neutral point, load factors, structural masses, electrical load, glide ratio,
   downwash gradient, cavity drag, store inertias — and tabulate every value against
   every module that states one. Then flag every DISAGREEMENT, with both values, the
   ratio, and which module has the better claim to it, with your reasoning.
   Known live conflicts to start from (there will be more):
   * mission radius: `prop` 309 km vs `sys` 222 km, both claiming the alternator charge
   * d(eps)/d(alpha): layers 1-2 handbook 0.305 vs `cav` VLM 0.380, which moves the
     neutral point and hence every static-margin number in the package
   * aft CG limit: `dyn` 37.6% MAC vs `rec` 33.8% vs layer 2's 30.5% — three different
     answers, each computed from a different subset of the added mass
   * structural mass: `flutter`'s bottom-up 7.88 kg wing vs layer 1's 5.10 kg budget
     vs whatever `lam` computes from actual plies
   * first wing bending frequency: `sys` 15.3 Hz vs `flutter`'s modal solution
   * `install` says layer 1's 6% cooling-drag allowance is vindicated; `cav` and
     `loft` both revise the drag build-up — do the three compose?
3. **Adjudicate the UPSTREAM FINDINGS.** The modules collectively report ~25 defects
   in `fischer26m_pd.py` / `fischer26m_sd.py`, several found independently by more
   than one module (the `MIN_PLY` double binding, `weights()`'s `_` rebinding, the
   stale `depth = 0.18` in `separation()`, `Cl_beta` omitting the fin, the `GJ`
   formula, the Breguet alternator omission). For EACH: read the actual source line,
   verify or refute the finding yourself, classify it CONFIRMED / PARTLY / REFUTED,
   rate it CRITICAL / HIGH / MEDIUM / LOW by what it changes about the aircraft, and
   write the exact one-line fix. Number them. This list is what a later pass will
   apply, so it must be precise: file, line, current text, replacement text.
4. **Find what nobody checked.** Where do two modules each assume the other handles
   something? Where does a requirement one module states have no owner? List the
   orphaned requirements and the double-counted masses.
5. **Verdict.** A short section at the top: the five things that most change the
   aircraft, and an honest statement of whether the package is now internally
   consistent. Then a discipline-by-discipline completeness assessment in the same
   format and spirit as `26M-COMPLETION-STATUS.md` (percentages, conservative, an item
   only counts as complete if a competent outside engineer could act on it without
   asking a question) — your assessment feeds the updated ledger, so give a number per
   discipline and one line of justification.
