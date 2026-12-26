# Fischer 26E — Changelog, revisions 8 to 13

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


(c) 2026 Jan Fischer / Fischer Ventures EOOD, Bulgaria: proprietary design and software of the owner.

Revisions 8-11: see `Fischer26E - Changelog Rev 8-11.md` (unchanged, kept alongside).

## Revision 12 (2026-11-02) — the sales package
New modules: `fischer26e_dwg.py`, `fischer26e_wire.py`, `fischer26e_cost.py`. New generators: `make_26e_spec.py`,
`make_26e_manual.py`, `gen_26e_cost_page.py`. New documents: `Fischer26E - Ownership, Licence and Export Control.md`, `Fischer26E - Handover Rev 12 (2026-11-02).md`.
New outputs: `out/Fischer26E - Specification.md`, `out/Fischer26E - Operating Manual.md`, `out/dwg/` (5 SVG sheets, SCAD, index), `out/wire/`
(2 SVG sheets, pin-outs, index), `out/Fischer26E - Chapter COST.md`.
Edited: `provable_claims.py` (+3 claims), `test_26e.py` (+`TestRevision12`), `Fischer26E - Read Me.md`, `Fischer26E - Design Report.md` (§1f),
`Fischer26E - Completion Status.md`, `Fischer26E - Build State.md`.
Aircraft: unchanged. Owner line added to every new output; the existing licence line left in place (conflict documented).
Finding: attrition at 5% loss per sortie is 88% of a station-year; the loss rate the buyer assumes is the price.

## Revision 13 (2026-11-02) — "fix everything"; open-source marking withdrawn
New modules: `fischer26e_gcs.py`, `fischer26e_sora.py` (+ pages). New generators: `make_26e_qa.py`, `make_26e_training.py`,
`make_26e_jetson_params.py`. New documents: `Fischer26E - Configuration Management Plan.md`, `Fischer26E - Support Terms.md`, `out/Fischer26E - QA Plan.md`,
`out/Fischer26E - Training Syllabus.md`, `Fischer26E - Handover Rev 13 (2026-11-02).md`. New package: `jetson/` (f26nav + 7 tests).
Edited: every file that carried the erroneous open-source licence line and the FSG-A line (61 files; replaced by the owner line); `fischer26e_dwg.py` (general
notes on every sheet, REV 13); `fischer26e_wire.py` (REV 13); `make_26e_manual.py` (fatigue life = N_SORTIES_LIFE / D, was 1 / D);
`make_26e_spec.py` (package description, module count live); `test_26e.py` (`TestLicence` inverted, `TestRevision13`, wiring test
corrected); `provable_claims.py` (+3 claims: 227); `build_all.py` (document step); `Fischer26E - Ownership, Licence and Export Control.md` (section 2:
the withdrawal recorded); README, design report §1g, completion status, build state.
Aircraft: unchanged.

## Revision 13c (2026-11-03) — document names; inventor and rights owner
Package named `Fischer26E V13c`. 117 documents renamed to `Fischer26E - <Title>`; every reference rewritten (119 files).
New `owner_line.py` (single source of the statement "Invented and designed by Jan Fischer … rights owned by Jan Fischer /
Fischer Ventures EOOD, Bulgaria"); every generator stamps it; drawing title blocks and loft SVGs carry it; new `TestOwnership`
(naming and statement on every document). `build_all.py`, `test_26e.py`, `requirements_register.py` follow the chapter-page name
`Fischer26E - Chapter <TAG>.md`. Aircraft unchanged.

## Revision 13d (2026-11-03) — erroneous licence name erased everywhere
Package named `Fischer26E V13d`. Owner's statement: the open-source licence line of revisions 4 to 11 was added by Claude in
error, without his knowledge; he never granted any open-source licence. Its name is erased from every file, including the change
records (Ownership §2 rewritten; Handover Rev 13, this changelog, Design Report reworded). `test_26e.py` holds the name only
hex-encoded and gains `TestOwnership.test_erased_licence_name_appears_in_no_file` (every file of the tree, any type). Aircraft
unchanged.
