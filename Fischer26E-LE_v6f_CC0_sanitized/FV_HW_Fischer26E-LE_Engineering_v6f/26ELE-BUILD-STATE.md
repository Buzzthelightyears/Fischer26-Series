# FISCHER 26E-LE: BUILD AND REGRESSION STATE (revision 6)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

**Snapshot:** 2026-11-02 UTC, Python 3.13 on 2 cores, standard library only. This revision records two things on
top of the revision 8–11 port (revision 5, `26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md`):

1. **The station hold pattern enters the books** (`26ELE-HANDOVER-2026-11-02-rev6-HOLD-PATTERN.md`): `mass` and
   `ops` now carry the racetrack along the wind the aircraft is planned to fly, with the `sys` orbit as the booked
   fallback; `wind`, `modes` and `stab` carry the pattern's geometry, state logic and base-motion rates.
2. **The package-wide licence correction.** A licence notice that had been added to the package in error, without
   the owner's knowledge (footers and licence sections in the parent, the modules, the generators, the toolkit and
   the documents), was erased and replaced by the proprietary notice. Three frozen parent files (`fischer26e_loft.py`, `fischer26e_mass.py`, `fischer26e_sig.py`)
   carried the footer string, so **`FROZEN-26E-MANIFEST.txt` was re-pinned**; nothing numeric in the parent changed,
   and the parent's outputs are byte-identical apart from those footer lines.

As always: this file records what was run and what it said; it is not a claim that every gate is green (section 3).

**Design baseline in force (`fischer26ele_mass.py`):** MTOW 62.688 kg, 12S21P (18P main module plus 3 forward
strings), 4,935 Wh usable, aft static margin 0.1402 MAC, launcher margin +0.123 kg — unchanged from revision 4.
**What changed is the station figure:** the books now carry **3.346 h on station** (racetrack-booked, composed,
clear air, ISA, EMCON-2), **266 s under the page's 3.42 h floor — R-mass-LE-5 NOT MET**, the owner-accepted
deviation of 2026-10-07. Revision 4–5 booked level flight at 3.376 h (157 s under); the orbit alone would be
3.168 h (907 s under). The string count and the growth gate (e) stay on the level chain, as in revision 4; the
pattern debit is booked after adoption and no count holds the floor on either chain.

## 1. What this revision changed

Source modules (layer 3; discovered by the build's glob and run in dependency order):

| File | Bytes | SHA-256 (first 16) | change |
|---|---:|---|---|
| `fischer26ele_mass.py` | 113,806 | `5876dec202cbdbda` | section 5b: `pattern()`, `mission_pattern()`; `T_ONSTATION_COMPOSED` is the racetrack-booked time, `T_ONSTATION_LEVEL` the rev-4 figure, `T_ONSTATION_ORBIT` the fallback; R-mass-LE-5 evaluated on the booked time |
| `fischer26ele_ops.py` | 102,686 | `72e62ba8570aded2` | `P_LEVEL_W`, `P_TURN_W`, `P_ORBIT_W`; `P_STATION_W` is the racetrack lap mean on layer 1's polar; selfcheck requires the two polars agree on the debit to 2 % |
| `fischer26ele_wind.py` | 45,186 | `3be4e4c290114932` | section 1b `racetrack()`/`RACETRACK_TABLE`; section 8 states what the books carry (no longer an UPSTREAM FINDING); R-WIND-LE-6, R-WIND-LE-7 |
| `fischer26ele_modes.py` | 46,821 | `8ff88bf6ac25b29d` | state 4 is AUTO / RACETRACK; section 2b `PATTERN_STATES` with the payload messages and the EMCON command guard; R-MODES-LE-9; imports `wind` |
| `fischer26ele_cell.py`, `fischer26ele_ftp.py`, `fischer26ele_nav.py` | 31,849 / 21,910 / 47,614 | `4ecaa76a1c5fcf45` / `04b0d2aa5b91be00` / `b254e7d118730b28` | hygiene only (section 3): `S_PER_H` imported from the frozen parent instead of the literal `3600.0`; same in `wind` and `modes`. Module output byte-identical (verified by `cmp` against the build's captured stdout) |
| `fischer26ele_stab.py` | 136,041 | `a34ec288b494f7c6` | `ORBIT_BANK_DEG` from `sys26e` (20; revision 5 assumed 30); `orbit_rates()`, `ORBIT_RATE_ROWS` at 0/5/10 m/s |
| `gen_26ele_env_page.py` | — | — | the env page now carries the proprietary footer (it had no footer of any kind before) |
| all other `fischer26ele_*.py`, `gen_26ele_*_page.py` | — | — | footer text only (licence replacement); no numbers changed |

Verification layer (the harness, outside the manifest):

| File | Bytes | SHA-256 (first 16) | change |
|---|---:|---|---|
| `provable_claims.py` | 137,347 | `7bc204266b465c4b` | +2 claims on layer 1 only: `LE_WIND_RACETRACK_TURN_FRACTION` (0.1341), `LE_WIND_RACETRACK_POWER_RATIO` (1.0084); `LE_WIND_ORBIT_STATION_H` re-titled as the fallback. **128 claims** |
| `test_26ele.py` | 79,928 | `9709680b01188166` | +`TestHoldPatternBooking` (5 tests); `TestLicence` now asserts the proprietary notice in `README.md` and `provable_claims.py` |

Frozen parent: `FROZEN-26E-MANIFEST.txt` re-pinned with `sha256sum fischer26e_*.py` (17 files) after the footer
replacement in `fischer26e_loft.py`, `fischer26e_mass.py`, `fischer26e_sig.py`. The 14 other parent files are
byte-identical to revision 5. No parent constant, function or export changed; `fischer26e_loft.py`'s export header
string reads "(invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria; proprietary)".

The three fixes the owner declined on 2026-11-02 (the F.7A cluster mass, the `fcs` yaw-damper gain, promotion of
co-laid plies to a hard inspection item) are **not** in this revision.

## 2. How to rebuild

From the package root, in order:

```sh
sha256sum -c FROZEN-26E-MANIFEST.txt     # gate 0: 17 x OK, or stop
python3 build_all.py                     # build every module and page (52 steps: 26 modules + 26 pages)
python3 test_26ele.py                    # regression suite, with TestHoldPatternBooking
python3 provable_claims.py --check       # 128 claims, second implementation of the headline numbers
python3 audit_crosscheck.py              # cross-module audit (informational, exits 0)
python3 requirements_register.py --check # the R-id index (informational, exits 0 unless nothing is indexed)
```

## 3. The gates: what was run and what it said

| gate | command | result |
|---|---|---|
| 0 manifest | `sha256sum -c FROZEN-26E-MANIFEST.txt` | **17 OK** against the re-pinned manifest (section 1) |
| build | `python3 build_all.py` | **52 steps, 52 OK, 0 FAILED** (26 modules + 26 pages), 4,648 s on 2 cores, from a clean `out/` after the licence change |
| claims | `python3 provable_claims.py --check` | **all 128 claims VERIFIED** (120 + 8 `LE_*`), run on the rebuilt modules |
| regression | `python3 test_26ele.py` | **86 tests, OK** (full suite, 15 classes, incl. `TestHoldPatternBooking` 5/5, `TestLicence`, `TestDeterminism` 26/26 byte-reproducible); 5,507 s on 2 cores — the first full run failed one hygiene test, fixed as described below, and the suite was run again from scratch |
| audit | `python3 audit_crosscheck.py` | 42 cross-module checks: 16 PASS, 26 FAIL; 9 literal shadows, 0 D7 scope findings; **35 live contradictions** (information, exit 0) — the same 35 as revision 5; the pattern booking added none |
| register | `python3 requirements_register.py --check` | 238 R-ids across 23 tags → `out/26ELE-REQUIREMENTS.md` (revision 5: 237 across 25 tags; this revision issues R-WIND-LE-6, R-WIND-LE-7, R-MODES-LE-9); 77 cited-but-unattributed (was 79; see section 4) |
| licence residue | case-insensitive search for the erroneous notice's name and wording over sources, docs and `out/` | 0 hits |

The per-module build log is in `out/build/<tag>.stdout.txt`; the machine-readable result is `out/build_manifest.json`.
Two things happened after the full build and before the second test run, both recorded here rather than hidden
behind a re-run:

* The env page was regenerated alone to add its footer; `build_all` hashes module stdout, not pages, so the manifest
  is unaffected.
* **The first full `test_26ele.py` run failed one test**, `TestSourceHygiene.test_no_literal_shadows_an_upstream_constant`:
  the five modules ported in revision 5 (`cell`, `ftp`, `modes`, `nav`, `wind`) each defined `S_PER_H = 3600.0` as a
  literal while importing the parent that owns `S_PER_H`. Revision 5 ran only its two new test classes, so the full
  suite had not been run on the ported modules until now. Fixed by `S_PER_H = float(sys26e.S_PER_H)` in all five; each
  module was re-run under the build's environment and its stdout compared byte-for-byte with `out/build/<tag>.stdout.txt`
  (all five IDENTICAL), the five pages were regenerated, and the suite was run again. `out/build_manifest.json`'s
  `source_mtime` for those five modules therefore predates the source; its stdout hashes remain valid.

## 4. Known gaps and what does not close

* **The aircraft is under the page floor, and further than revision 5 said.** Booked on the pattern it will fly,
  the composed station is 3.346 h against 3.42 h (−266 s; R-mass-LE-5 NOT MET, owner-accepted). The growth gate
  (e) stays on the level chain and is therefore 1.8 min optimistic against the booked station (stated in `mass`'s
  report). `cell` still shows no fade budget against the floor.
* **Nothing in the pattern work is flown, simulated or measured.** R-WIND-LE-6 (leg heading within 10 deg of the
  wind, bank ≤ 3 deg RMS on the legs, lap power within 5 %) and R-MODES-LE-9 (HIL proof of the pattern logic) are
  the tests. `WIND_REALIGN_DEG` (10) is ASSUMED. The availability and fleet of `wind` sections 4–5 stay on the
  orbit (conservative bound).
* **The register shows 77 cited-but-unattributed requirement IDs** — the twenty pre-existing modules state many
  requirements in free prose the register cannot attribute (revision 5, unchanged in kind). The register is
  informational; the test asserts only that every numbered requirement the ported and the revision-6 modules issue
  is attributed.
* **No navigation under GNSS denial without a camera** (nav R-NAV-LE-8); **no parameter file, no Lua, no HIL, no
  `ardu` module** (R-MODES-LE-1 to -7); **`aj` and `hard` are not built** — all as in revision 5.
* **Attribution (revision 6b, 2026-11-03).** On the owner's instruction every reference to the former organisation
  was removed: the page banner is now `FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // <page>` (37 generators), the
  "every … aircraft" sentences name the Fischer 26 family, and the former external technical encyclopedia is cited
  as the owner's Fischer 26 technical documentation (whitepaper and chapters) wherever `msh`, the design report, the
  spec, HOW-IT-WORKS and the owner documents quote it. The quoted figures themselves are unchanged and remain CITED
  claims (D7). The frozen parent's generic word "encyclopedia" for that documentation is kept (it names no
  organisation; changing it would alter the frozen parent's output). The `SWEUKR IFF beacon` is the owner's own package and keeps its name. No module output changed (`idn` and `msh`, whose docstrings changed, re-run byte-identical); all 43 pages were regenerated; `TestPackageStructure`, `TestSourceHygiene`, `TestFrozenParent`, `TestScopeRule`, `TestPages`, `TestLicence` re-run: 25 tests OK.
* **Package and document names (V6d, 2026-11-03).** On the owner's instruction the package is named
  `Fischer26E-LE V<revision>` (V6c, V6d, …), and the six documents formerly prefixed `Sweukr_EW_Drone_Fischer-26E-LE_`
  are now `Fischer26E-LE_<NAME>_EN-UK.md`; every reference to them was updated. The project name in the README,
  file guide, RUN-AND-VERIFY and the 2026-10-06 handover response titles is now Fischer26E-LE.
* **Rights statement (V6d).** Every document and generated page states the inventor (Jan Fischer) and the rights
  owner (Fischer Ventures EOOD, Bulgaria; owner Jan Fischer), in English and Ukrainian.
* **V6e (2026-11-03): rights in every source file and export.** All 99 Python files carry the
  rights header; all 43 footers and printed rights lines carry the full inventor/rights statement; the OBJ, station-offset, DXF, SVG
  and base-motion CSV exports carry it. The frozen
  parent changed (header and rights marks only), so `FROZEN-26E-MANIFEST.txt` was re-pinned and the package was
  rebuilt from a clean `out/build`. Gates on V6e: frozen manifest 17/17 OK; `build_all.py` 52/52 OK (5,000 s);
  `test_26ele.py` 86/86 OK; claims 128/128 VERIFIED; audit 35 live contradictions (unchanged); register 238 IDs.
* **V6f (2026-11-03).** The erroneous licence notice is now erased everywhere, including from this record and the
  change log, which had named it when describing its removal. Text only; no source, module output or page changed.

## 5. The sentence the family carries

Nothing in this revision has been flown, simulated or measured. The hold pattern's figures are derived from the
frozen frame's polars and the `sys` orbit bank; its behaviour on an emit command is specification, not software.
Every ASSUMED value is labelled.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
