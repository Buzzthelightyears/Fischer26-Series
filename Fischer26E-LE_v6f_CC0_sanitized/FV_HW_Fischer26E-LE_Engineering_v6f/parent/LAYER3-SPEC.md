# FISCHER 26E — LAYER 3 CONTRIBUTOR SPEC (read this before writing anything)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

You are writing ONE module of a real preliminary/detail-design package for the
Fischer 26E, a battery-electric, catapult-launched, parachute-recovered
high-altitude ISR mapper: a cooled-MWIR zoom gimbal on the belly, a Starlink
Mini backhaul, two wing mast gimbals and a dorsal dome mast, held on station
for four hours at 3,200 m AGL over Nordic and Sahel terrain, at −40 to +50 °C.
Layers 1 and 2 already exist in this directory and are FROZEN:

* `fischer26e_pd.py` — layer 1: ISA, requirements, the cell and pack, geometry,
  drag polar, weight-and-balance with a what-is-fitted CG envelope, electric
  propulsion match, the design fixed point (R-PD-MASS / R-PD-VC / R-PD-CELL),
  performance across the envelope.
* `fischer26e_sd.py` — layer 2: V-n on the derived cruise speed, Schrenk
  loads, spar/web sizing, joints (root, catapult shoe, pack retention, booms,
  gimbal mount), static stability and trim, control authority, aeroelastic
  requirements, recovery sizing.
* `26E-COMPLETION-STATUS.md` will be the honest ledger of what is and is not
  done; your module closes one row of it.

The aircraft layer 1 froze: **44.22 kg**, **3.30 m² / 5.75 m** SD7062 wing,
twin-boom pusher pod, 12S24P silicon-anode pack (20.9 kg, 5,640 Wh usable),
cruise **19.5 m/s TAS at 3,700 m MSL** (16.2 m/s EAS), **4.08 h** on station,
limit **+4.78 / −2.28 g** (gust at V_Cmax), V_D 23.7 m/s EAS. Read both files
before you type a number: everything you need that they hold, you IMPORT.

## Non-negotiable house rules

1. **Read `fischer26e_pd.py` and `fischer26e_sd.py` first.** Match their style
   exactly: module docstring stating WHAT THIS IS / WHAT THIS IS NOT / METHOD
   AND SOURCES, box-drawing section separators (`# ───── name`), report
   functions that print an 80–96 col fixed-width listing, a `main()` that runs
   them all, and an `ASSUMPTIONS` list at the end naming every number that is
   assumed rather than derived or cited.
2. **Never redefine a number that already exists.** Import it:
   `import fischer26e_pd as pd`, `import fischer26e_sd as sd`. MTOW, S_REF,
   B_SPAN, MAC, CLMAX_3D, the CG envelope, the pack, the spar, the V-n limits,
   the drag polar, the hotel load, the cruise point — all exist. Copying a
   literal from another file is the single defect this package was built to
   eliminate, and `test_26e.py` looks for it. If you need something layers 1–2
   have, import and call it. Wave-1 modules import ONLY `pd` and `sd`; do not
   import a sibling layer-3 module that may not exist yet.
3. **Compute, do not assert.** No decimal literal in prose or in a report line
   that is not either (a) a cited input with its source named inline, or (b)
   the result of code in the same file. Every claim must be re-derivable by
   running the file.
4. **State failures.** If your analysis shows the aircraft does not close — a
   margin that is negative, a requirement it cannot meet, a component that
   does not exist at the temperature the envelope demands — say so in the
   report, quantify it, and write the requirement or the fix that would close
   it. Do NOT tune an input until the answer is green. Layer 1 itself found
   that the encyclopedia's 29 kg table does not hold its own payload and that
   the 4 h mission has no fixed point on the cited cell; it published both. That
   is the standard.
5. **Honest fidelity labels.** Where the method is empirical/handbook rather
   than first-principles, say which handbook and what its validity band is.
   Where a real test is the only honest answer (whirl rig, cold chamber, GVT,
   drop test, tunnel, a cell on the bench), state it as a REQUIREMENT
   `R-<TAG>-<n>` with an acceptance number, not as a computed margin.
6. **Pure stdlib.** `math`, `cmath`, `dataclasses`, `itertools` only. No numpy,
   no scipy — write the small linear algebra you need (2×2/4×4 eigenvalues,
   complex root finding, Gauss elimination) inline. Layers 1–2 are stdlib and
   must stay runnable anywhere.
7. **Deterministic.** No randomness, no clocks, no file I/O other than the page
   generator (and `loft`'s geometry outputs, written under `out/`).
8. **Your file must run clean**: `python3 <yourfile>.py` exits 0 and prints its
   report, in well under 60 s. Run it. Then run `python3 fischer26e_pd.py` and
   `python3 fischer26e_sd.py` to prove you did not break them (you must not
   modify them; if you believe layer 1/2 has a real defect, do NOT edit it —
   write the finding into a section of your own report named
   `UPSTREAM FINDING` with the file, the symbol and the corrected number).
9. **Self-check block.** End the module with a `def selfcheck(verbose=True)`
   that asserts the internal consistency of your own results (energy
   balances, sign conventions, limiting-case behaviour: zero-speed,
   zero-mass, symmetric cases, reduction to a textbook closed form) and is
   called from `main()`. If an assert fires, the file must fail loudly. It
   must also assert `MTOW == pd.MTOW` if you bind MTOW at all.
10. **Units** in every printed line. SI, with the customary engineering unit in
    parentheses where it aids reading.
11. **Exports.** Anything another module will plausibly need — a mass you
    built up, a frequency, a drag coefficient, a temperature, a power — is a
    module-level UPPERCASE constant or a function with a docstring, not a
    number inside a print statement.

## Page generation

Also write `gen_26e_<tag>_page.py` next to your module, modelled on
`gen_26e_sd_page.py`: it captures `main()`'s listing and emits a markdown page
to `out/pages_fischer26e_<tag>.md` (resolve `out/` BESIDE the sources, create
it if missing) with YAML frontmatter of the same shape as
`out/pages_fischer26e_sd.md` — id `"F.E-<TAG>"`, cluster FISCHER26, a
`depends_on` list naming `"F.E-PD"` and `"F.E-SD"`, status reference, trl 2.
The page must name `fischer26e_<tag>.py` in its body, carry a `> **KEY
TAKEAWAY:**` paragraph, a few tables, and the full listing in a fenced block at
the end. The prose must interpolate numbers from the module — no typed
literals, no unformatted `{...}` placeholders.

## Deliverable

* `fischer26e_<tag>.py` — the analysis module (expect 1,500–3,500 lines; the
  26-M's equivalents run 2,500–5,000)
* `gen_26e_<tag>_page.py` — the page generator
* both runnable, both deterministic, both exit 0
* a `RESULT` summary in your final message (≤ 40 lines): what closed, what is
  still open, what the module found that changes the aircraft, every number
  that contradicts a figure layers 1–2 publish, and every mass delta against
  the layer-1 row it replaces (name the `pd.MASS_ITEMS` row).

Do not touch: `fischer26e_pd.py`, `fischer26e_sd.py`, `build_all.py`,
`test_26e.py`, or any file belonging to another module.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
