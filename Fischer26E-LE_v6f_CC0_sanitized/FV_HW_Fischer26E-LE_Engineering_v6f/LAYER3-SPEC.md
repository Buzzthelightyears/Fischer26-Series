# FISCHER 26E-LE — LAYER 3 CONTRIBUTOR SPEC (read this before writing anything)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

You are writing ONE module of the Fischer 26E-LE executable design package. The
26E-LE is a derivative of the Fischer 26E: the 26E's frozen frame with the cooled-MWIR
turret and the Starlink terminal removed and an RF communications payload fitted —
two wing-mounted antenna gimbals (three masts each), a dorsal antenna (the DOM) and
an SDR unit in the former turret well, plus the Silvus StreamCaster mesh datalink node every
Fischer 26 family aircraft flies (module `msh`), holding station at 1,000 m AGL, 3–5 km behind
the FLOT. Layers 0–2 exist in this directory and are FROZEN:

* `fischer26e_*.py` — layer 0, the parent (revision 3). Seventeen modules pinned by
  `FROZEN-26E-MANIFEST.txt`. The frame, the pack chemistry, the drag build-up, the
  motor, the launcher, the neutral point, every layer-3 build-up and every physics
  function the 26E has. You IMPORT them. You never edit them.
* `fischer26ele_pd.py` — layer 1: the payload swap, the hotel per EMCON mode, W&B with
  the forward pack module, the balance closure R-LE-CG, the mission at 1,000 m AGL,
  launch, the fleet, DELTA AGAINST THE 26E.
* `fischer26ele_sd.py` — layer 2: V-n at the EW fit, the frozen wing against its loads
  on every fit, the changed and added joints (pylon with slew torque, DOM mount,
  forward tray, closure panel, shoe, lug, booms), trim with CD_TRIM_CRUISE exported,
  control and crosswind, recovery with no proud ball, aeroelastic requirements,
  R-SD-LE-1..12.

The aircraft layers 1–2 closed: **61.41 kg** (the 26E: 61.57), 12S22P (12S18P main
module + 4 forward strings in the turret well, **5,170 Wh usable**), station
**1,000 m AGL** (1,500 m MSL), cruise **17.90 m/s TAS** (16.63 EAS), **1,057 W** at the
pack, hotel **124.5 W** at EMCON-2, **3.92 h** on station, CG 23.8–26.2% MAC, aft margin
+16.4%. Read `fischer26ele_pd.py` and `fischer26ele_sd.py` before you type a number;
read your parent module (`fischer26e_<tag>.py`) before you type a function.

**These are the layer-1 figures, as issued to the contributors. They are superseded.** The
composed statement (`fischer26ele_mass.py`) fits 3 forward strings, not 4 (owner ruling
2026-10-06, with the ceiling-count fallback of 2026-10-07, confirmed by the owner): MTOW
62.688 kg, 12S21P, 4,935 Wh usable, 3.38 h on station (3.376 h, 157 s under the 3.42 h floor;
R-mass-LE-5 NOT MET), aft static margin 0.140 MAC, launcher margin +0.123 kg. The mesh node
(0.452 kg, 17.4 W) is why the 4-string station-time count now breaks the launcher ceiling.
`26ELE-CROSS-AUDIT.md` holds the adjudication. Layer-3
modules still import the layer-1 symbols as the spec below says; do not quote the numbers above
for the aircraft.

## The scope rule (D7) — read twice

The RF payload is integrated as a **physical subsystem only**: mass, electrical power
per operating mode, heat, mounting, cabling, coexistence with the aircraft's own GNSS
and command link, hardware safety interlocks. Its radiating performance (gain,
pattern, EIRP, J/S, jamming or DF ranges, DF accuracy), any automated pointing or
tracking, and its employment are the integrator's. **No module computes them.** Where
an encyclopedia page states such a figure and your report needs to mention it, cite
it with its ledger key (`CITED F.7A`, `CITED FISCHER26E_LINK_BUDGET_50KM`) and move
on. The aircraft's OWN command/telemetry link and GNSS are the aircraft's, and `sys`
owns their budgets as it did on the 26E. The mesh node (`msh`) follows the same rule: its mass,
placement, power, heat and MAVLink 2 interface are booked; range, link budget and antenna figures
are the encyclopedia's quoted claims and nothing derives from them. `test_26ele.py` greps the
derivative sources for the forbidden computations; a hit fails the build. Layers 1–2 still name `ew` in
prose; `pay` is that module where it concerns mass/power/heat/mounting, and the rest
of what they ascribe to `ew` is out of scope and will not be built.

## Non-negotiable house rules

1. **Read the three files first** (`fischer26ele_pd.py`, `fischer26ele_sd.py`,
   `fischer26e_<tag>.py`). Match their style exactly: module docstring stating WHAT
   THIS IS / WHAT THIS IS NOT / METHOD AND SOURCES, box-drawing section separators
   (`# ───── name`), report functions that print an 80–96 col fixed-width listing, a
   `main()` that runs them all, and an `ASSUMPTIONS` list at the end naming every
   number that is assumed rather than derived or cited.
2. **Never redefine a number that already exists.** Import it:
   `import fischer26e_pd as pd26e`, `import fischer26e_sd as sd26e`,
   `import fischer26e_<tag> as <tag>26e`, `import fischer26ele_pd as pd`,
   `import fischer26ele_sd as sd`. MTOW, the pack, the hotel, the cruise point, the
   V-n, the spar, the joints, the neutral point, the parent's every build-up — all
   exist. Copying a literal from another file is the single defect this package was
   built to eliminate, and `test_26ele.py` looks for it. Wave-1 modules import ONLY
   layers 0–2 and their own parent module (and other parent modules, which are
   frozen and safe); do not import a sibling `fischer26ele_*` layer-3 module that may
   not exist yet. Wave-2 modules (`fcs`, `mass`, `mfg`, `stab`) import wave-1 siblings with a
   guarded import and say which they found. `stab` has no 26E parent module (it adds the
   airframe side of the gimbal mounting base); `idn` (the fleet identification set) imports only
   layers 0 and 1 and the parent `loft` and `flutter`, and `env` lazily, so that `sys`, `mass`
   and `mfg` can import it without a cycle (`mass` carries its parts as owner `idn`, `sys` its
   load row `id`, `mfg` its BOM rows 26ELE-781 to 785); `msh` (the mesh datalink node) imports layers 0 and 1 and the
   parent modules, and `idn` and `env` lazily, for the same reason (`mass` carries
   its parts as owner `msh`, `sys` its mean and floor draw in the hotel, `mfg` its BOM rows
   26ELE-787 to 789; audit checks X-38 and X-39 hold the three together); `mass` and `mfg` carry
   its added plies (`stab.DM_ADOPTED`) by guarded import, and it takes `fcs` lazily. Two wave-1 modules now
   import a sibling after round 2: `ops` takes the composed state from `mass` lazily (and
   `mass` no longer imports `ops`; `ops` exports `MTOW_COMPOSED`, not a module-level `MTOW`), and `rec` imports `loft` for the drawn belly line, mast pod
   and wing-tip section. `build_all.py` orders the build by these real imports.
3. **Reuse by call.** Every physics function is the 26E's. Call
   `<tag>26e.<function>(...)` at the 26E-LE's mass, CG, altitude, speed and payload
   fit. Where the parent's function binds `pd26e` constants internally and has no
   parameter for the thing you need to change, do NOT copy the function: rebuild the
   smallest wrapper from the parent's lower-level helpers, and record it in a report
   section named `PARENT-API FINDING` (file, function, what it binds, what you did).
   `fischer26ele_sd.py` is the worked example of this pattern.
4. **Compute, do not assert.** No decimal literal in prose or in a report line that
   is not (a) a cited input with its source named inline, or (b) the result of code
   in the same file.
5. **State failures.** A negative margin, a requirement the aircraft cannot meet, a
   component that does not exist at the temperature the envelope demands — say so,
   quantify it, write the requirement or the fix. Do NOT tune an input until the
   answer is green.
6. **Honest fidelity labels.** Handbook methods name the handbook and its validity
   band. Where only a test answers, state it as a REQUIREMENT `R-<TAG>-LE-<n>` with
   an acceptance number.
7. **Pure stdlib.** `math`, `cmath`, `dataclasses`, `itertools` only.
8. **Deterministic.** No randomness, no clocks, no file I/O other than the page
   generator (and `loft`'s geometry outputs under `out/`, prefixed `26ele_`).
9. **Your file must run clean**: `python3 fischer26ele_<tag>.py` exits 0 and prints
   its report, byte-identical on a second run, in well under 120 s (the parent
   imports cost 30–90 s; that is allowed). Then run `python3 fischer26ele_pd.py` and
   `python3 fischer26ele_sd.py` and `sha256sum -c FROZEN-26E-MANIFEST.txt` to prove
   you touched nothing upstream. A defect in layers 0–2 goes in a section named
   `UPSTREAM FINDING` (file, symbol, corrected number); you do not edit it.
10. **Self-check block.** End with `def selfcheck(verbose=True)` called from
    `main()`: internal consistency (energy balances, sign conventions, limiting
    cases, reduction to a textbook closed form) AND the derivative identity: with the
    26E's own inputs your wrapper reproduces the parent's published figure to a
    stated tolerance. If an assert fires, the file must fail loudly. Assert
    `MTOW == pd.MTOW` if you bind MTOW.
11. **Units** in every printed line. SI, customary unit in parentheses where it aids.
12. **Exports.** Anything another module will plausibly need is a module-level
    UPPERCASE constant or a function with a docstring, not a number in a print.
13. **DELTA AGAINST THE 26E.** A report section and an exported `DELTA_ROWS` list of
    `(quantity, value_26e, value_26ele, cause)` with the 26E's value READ LIVE from
    the parent module, never typed.
14. **Payload performance and employment are out of scope** (D7, above).

## Page generation

Write `gen_26ele_<tag>_page.py` next to your module, modelled on
`gen_26ele_sd_page.py`: it captures `main()`'s listing and emits
`out/pages_fischer26ele_<tag>.md` (resolve `out/` BESIDE the sources, create it if
missing) with YAML frontmatter of the same shape — id `"F.LE-<TAG>"`, cluster
FISCHER26, `depends_on` naming `"F.LE-PD"`, `"F.LE-SD"` and `"F.E-<TAG>"`, status
reference, trl 2. The page names `fischer26ele_<tag>.py` in its body, carries a
`> **KEY TAKEAWAY:**` paragraph, a DELTA AGAINST THE 26E table, a few more tables,
and the full listing in a fenced block at the end. The prose interpolates numbers
from the module — no typed literals, no unformatted `{...}` placeholders.

## Deliverable

* `fischer26ele_<tag>.py` — the analysis module (expect 800–2,000 lines: shorter than
  the parent's because the physics is imported, longer where the swap adds parts)
* `gen_26ele_<tag>_page.py` — the page generator
* both runnable, both deterministic, both exit 0
* a `RESULT` summary in your final message (≤ 40 lines): what closed, what is still
  open, what the module found that changes the aircraft, every number that
  contradicts a figure layers 1–2 publish (with the symbol), every PARENT-API FINDING,
  and every mass delta against the layer-1 row it replaces (name the `pd.MASS_ITEMS`
  row and the `pd.MASS_BASIS` basis).

Do not touch: any `fischer26e_*.py`, `fischer26ele_pd.py`, `fischer26ele_sd.py`,
`build_all.py`, `test_26ele.py`, or any file belonging to another module.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
