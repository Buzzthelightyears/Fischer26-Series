# Fischer 26E — Build and Regression State (revision 13)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

**Revision 13d (2026-11-03, erroneous licence name erased everywhere):** documents and `test_26e.py` only; no module, generator
or generated output changed, so the build, audit and register gates of 13c stand. Package `Fischer26E V13d`. Gate record
(Python 3.13):

| Gate | Result |
|---|---|
| `python3 test_26e.py` | 120 tests OK (1,193 s) |
| `python3 provable_claims.py --check` | 227 claims verified |
| `python3 jetson/tests/test_f26nav.py` | 7 tests OK |

**Revision 13c (2026-11-03, document names; inventor and rights owner on every document):** 117 documents renamed to
`Fischer26E - <Title>`, `owner_line.py` added, `TestOwnership` added; package `Fischer26E V13c`. Gate record (Python 3.13):

| Gate | Result |
|---|---|
| `python3 build_all.py` | 71 steps, 71 OK, 0 failed (3,905 s) |
| `python3 test_26e.py` | 119 tests; first run 2 failures (stale assertions on the rev-12 owner wording: Read Me and drawing title block), both pointed at `owner_line`; TestLicence, TestRevision12, TestOwnership re-run: 12 OK |
| `python3 provable_claims.py --check` | 227 claims verified |
| `python3 audit_crosscheck.py` | 58 checks: 55 PASS, 3 FAIL (C-39, C-41, C-46; the same three open findings as rev 12 and 13, unchanged by renaming) |
| `python3 requirements_register.py --check` | 278 IDs, 33 tags |
| `python3 jetson/tests/test_f26nav.py` | 7 tests OK |

**Revision 13 (2026-11-02, "fix everything"; open-source marking withdrawn):** `fischer26e_gcs.py`, `fischer26e_sora.py` and
their pages, `make_26e_qa.py`, `make_26e_training.py`, `make_26e_jetson_params.py`, `jetson/`, the CM and support documents;
claims 227, tests 116, pages 33, modules 33. Gate record (2026-11-02 UTC, Python 3.13, build -> tests -> claims -> audit -> register):

| Gate | Result |
|---|---|
| `python3 build_all.py` | **OK — exit 0. 71 steps, 71 OK, 0 FAILED, 4,376 s.** 33 module self-checks PASS, 33 pages, 5 documents (spec, manual, QA plan, training syllabus, Jetson parameters). |
| `python3 test_26e.py` | First run: 116 tests in 1,442 s, **1 failure**: `TestRevision12.test_generated_documents_carry_the_owner_line` looked for lower-case "proprietary" after the owner line was standardised to "Proprietary"; assertion made case-insensitive; `TestRevision12` + `TestRevision13` + `TestLicence` re-run: **OK, 16 tests in 89 s**. The other 115 tests passed, byte-reproducibility 33 / 33. (The first attempt at this run was cut off by a container restart after the build; the build result stood, tests were re-run from the start.) |
| `python3 provable_claims.py --check` | **OK — 227 / 227 verified** (3 new). |
| `python3 audit_crosscheck.py` | **58 checks, 3 live** (A-39, A-41, A-46), unchanged. |
| `python3 requirements_register.py --check` | **OK — 278 IDs, 33 tags**, every cited ID has an issuer. |
| `python3 jetson/tests/test_f26nav.py` | **OK — 7 tests**, pure stdlib. |

Earlier revisions follow.

**Revision 12 (2026-11-02, "the sales package"; open-source markings withdrawn on the owner's instruction):** `fischer26e_dwg.py`,
`fischer26e_wire.py`, `fischer26e_cost.py` and their pages, `make_26e_spec.py`, `make_26e_manual.py` (new build step "doc"),
`Fischer26E - Ownership, Licence and Export Control.md`; claims 224, tests 107, pages 31, modules 31. Gate record (2026-11-02 UTC, Python 3.13,
build -> tests -> claims -> audit -> register, after the licence relabelling):

| Gate | Result |
|---|---|
| `python3 build_all.py` | **OK — exit 0. 64 steps, 64 OK, 0 FAILED, 3,777 s.** 31 module self-checks PASS, 31 pages, 2 documents. |
| `python3 test_26e.py` | First run: 107 tests in 1,388 s, **1 failure** in the new `TestRevision12.test_wiring_runs_are_sys_harness_and_totals_match` (the test compared `wire.RUNS` to all 24 `sys.HARNESS` rows; the 24th is the conductor-less regulator row that `wire` rightly excludes). Test corrected; `TestRevision12` + `TestLicence` re-run: see the line below. The other 106 tests passed, byte-reproducibility 31 / 31. |
| re-run `python3 test_26e.py TestRevision12 TestLicence` | **OK — 9 tests in 95 s, 0 failures.** |
| `python3 provable_claims.py --check` | **OK — 224 / 224 verified** (3 new; the wire claim's calc then narrowed to the same row set as `wire`, re-checked: 224 / 224, exit 0). |
| `python3 audit_crosscheck.py` | **58 checks, 3 live** (A-39, A-41, A-46), unchanged. |
| `python3 requirements_register.py --check` | **OK — 269 IDs, 31 tags**, every cited ID has an issuer. |

Earlier revisions follow.

**Revision 11 (2026-11-02, "it needs to be measured"):** `fischer26e_cell.py`, its page and `cell_bench_reduce.py` added; claims 221,
tests 97. Gate record (2026-11-02 UTC, Python 3.13, after the final edit, build -> tests -> claims -> audit -> register):

| Gate | Result |
|---|---|
| `python3 build_all.py` | **OK — exit 0. 56 steps, 56 OK, 0 FAILED, 3,255 s.** 28 module self-checks PASS, 28 pages. |
| `python3 test_26e.py` | **OK — 97 tests in 1,068 s, 0 failures** (`TestCellMeasurement` 5, incl. the reducer on a synthetic file); byte-reproducibility 28 / 28. |
| `python3 provable_claims.py --check` | **OK — 221 / 221 verified** (2 new, both live from `pd`). |
| `python3 audit_crosscheck.py` | **58 checks, 3 live** (A-39, A-41, A-46), unchanged. |
| `python3 requirements_register.py --check` | **OK — 260 IDs, 28 tags**, every cited ID has an issuer. |

Not a gate failure: the cell is still unmeasured; `cell`'s acceptance numbers are the package's, its planning figures ASSUMED.

# Revision 10 record

**Revision 10 (2026-11-02, "as hardened as possible, purely ISR"):** `fischer26e_hard.py` and its page added; `aj` 1b/6a, `nav`
and `modes` edited (GNSS never primary, 5.8 GHz second band, fit adopted); claims 219, tests 89. Gate record: section 0 below.

## 0. Revision 10 gate record

**Snapshot:** 2026-11-02 UTC, Python 3.13, one run per gate: build -> tests -> claims -> audit -> register, after the final edit.
**Package:** 27 analysis modules + 27 page generators (new since rev 7: `nav`, `wind`, `modes`, `ftp`, `icd`, `aj`, `hard`), the
verification layer, `requirements_register.py`, and `ardupilot/` (outside the gates, NOT re-run: the rev 8-10 parameter file,
rally mission and Lua are UNTESTED in SITL).

| Gate | Command | Result |
|---|---|---|
| Build | `python3 build_all.py` | **OK — exit 0. 54 steps, 54 OK, 0 FAILED, 3,008 s.** All 27 module self-checks PASS; 27 pages; no `nan`/`inf`, no unformatted placeholder. |
| Tests | `python3 test_26e.py` | **OK — 91 tests in 956 s, 0 failures** (`TestRevision8` 8, `TestAntiJamming` 5, `TestHardened` 5, plus the discovered self-check tests); byte-reproducibility 27 / 27. |
| Claims | `python3 provable_claims.py --check` | **OK — exit 0. 219 / 219 verified** (rev 8: 10, rev 9: 4, rev 10: 2; the rev 9 fit claim re-pinned to the rev 10 fit). |
| Audit | `python3 audit_crosscheck.py` | **58 checks, 3 live contradictions, 55 clean** (A-39, A-41, A-46, unchanged since rev 6). |
| Register | `python3 requirements_register.py --check` | **OK — exit 0. 255 IDs, 27 tags**; 41 carry `sys`'s verdict, 214 none; every cited ID has an issuer. |

**Not a gate failure, new in revisions 9-10:** the baseline mesh's J/S tolerance is -0.5 dB (the lowest operating point sits at the
noise floor in `sys`'s derived table); the C2 link has none; the full hardening fit leaves -0.1 min on the frozen airframe and the
re-converged hardened aircraft (69.05 kg, 12S22P) is an UNFROZEN fixed point (rev 11, R-HARD-1); `aj`'s UPSTREAM FINDING that the
adopted fit is not in layer 1's books stands.

**Reproducing revision 10:** `python3 build_all.py && python3 test_26e.py && python3 provable_claims.py --check && python3 audit_crosscheck.py && python3 requirements_register.py --check` (about 75 min on this machine).

# Revision 9 record

**Revision 9 (same day, "continue improving the anti-jamming capabilities"):** `fischer26e_aj.py` and its page added; 4 claims
(217), 5 tests (`TestAntiJamming`), the register re-run. Gate record for rev 9: see the top of section 1 (filled after the run).

# Revision 8 gate record

**Revision 8 (operator direction 2026-11-01: no return to home; denial as the design case; flight-controller behaviour and the
operator's command set; wind aloft; the antenna in the orbit; stand-off; the flight-test plan; the ICD; the requirements register).**
The aircraft is unchanged from revision 7 (65.08 kg, 4.70 m^2, 12S20P, 1.595 h on layer 1's chain). The rev 7 record below is kept
for the aircraft; this header is the rev 8 gate record.

**VERIFICATION RECORD (rev 8).** All gates run to completion, in order, against this tree after the final edit, on one machine.

**Snapshot:** 2026-11-01 UTC, Python 3.13, one run per gate: build -> tests -> claims -> audit -> register.
**Package:** 25 analysis modules + 25 page generators (five new: `nav`, `wind`, `modes`, `ftp`, `icd`; `relay` and `ardu` extended)
plus the verification layer, `requirements_register.py` (new) and `ardupilot/` (outside the gates, NOT re-run: ArduPilot SITL is not
installed here; the rev 8 parameter file, rally mission and Lua are UNTESTED).

| Gate | Command | Result |
|---|---|---|
| Build | `python3 build_all.py` | **OK — exit 0. 50 steps, 50 OK, 0 FAILED, 2,620 s.** All 25 module self-checks PASS (`nav` 37, `wind` 95, `modes` 20, `ftp` 12, `icd` 10, `relay` 33, `ardu` 29 assertions); 25 pages written; no `nan`/`inf`, no unformatted placeholder. |
| Tests | `python3 test_26e.py` | **OK — 79 tests in 853 s, 0 failures** (66 + 5 discovered self-check tests + the 8 of `TestRevision8`); byte-reproducibility 25 / 25. |
| Claims | `python3 provable_claims.py --check` | **OK — exit 0. 213 / 213 verified** (203 + 10 rev 8 claims, each with `snapshot_of` where it pins an ASSUMED input). |
| Audit | `python3 audit_crosscheck.py` | **58 checks, 3 live contradictions, 55 clean** (A-39, A-41, A-46, unchanged). |
| Register | `python3 requirements_register.py --check` | **OK — exit 0. 242 IDs, 25 tags**; 41 carry `sys`'s verdict (1 complied, 11 analysis-only, 24 open, 3 do not comply, 2 not raised), 201 none; every cited ID has an issuer. |

**New in revision 8, not a gate failure:** the orbit's own 20 deg bank costs 5.3 min of station that layer 1 books as level flight
(`wind` UPSTREAM FINDING, inside the 5% margin); a ground-fixed orbit cannot be held above 19.6 m/s at station height; on dead
reckoning alone the aircraft is 9.2 km out at the station's end; the worst-point antenna loss in the orbit is 4.0 dB (3 dB ASSUMED);
`wind`'s climatology is a PLACEHOLDER (R-WIND-2). Two scripts are requirements, not code (R-MODES-4, R-MODES-5).

**Module runtimes (rev 8 additions):** relay 64 s, wind 70 s, nav 79 s, modes 82 s, ardu 81 s, ftp 87 s, icd 82 s. Build 44 min,
tests 14 min, claims 10 s, audit about 2 min, register about 2 min on this machine.

**Reproducing revision 8:**
```sh
python3 build_all.py && python3 test_26e.py && python3 provable_claims.py --check && \
python3 audit_crosscheck.py && python3 requirements_register.py --check
```

---

# Revision 7 record (the aircraft; superseded as the gate record)

**Revision 7 (operator decision "budget heaters"):** the avionics bay (Jetson Orin Nano -25 C, Cube Orange+ -10 C) is insulated
and film-heated in `fischer26e_env.py` section 8a; the aircraft re-converged to 65.08 kg. The rev 6 record is superseded.

**VERIFICATION RECORD.** All four gates were run to completion, in order, against this tree after the final edit
(the ArduPilot SITL run on the machine finished first, so no gate shared the cores with it).

**Snapshot:** 2026-10-07 UTC, Python 3.11, two cores, one run per gate: build -> tests -> claims -> audit.
**Package:** 20 analysis modules + 20 page generators plus the verification layer, and `ardupilot/` (outside the gates).

**ArduPilot SITL:** the `--mission sortie` run on this machine (calm, speedup 12, 69 parameters, none missing or wrong) ended
LANDED under the canopy after the 2.75 h sortie. It was flown on the parameter files generated from the **revision 6 tree** (65.00 kg), not
this one (0.08 kg lighter): station power 1,390 W against the model's 1,368 W; the descent from 3,200 m AGL to the 416 m floor took
28.6 min and drew about 155 Wh (the sim's descent draw is about 300 W, against the 183.5 W hotel the books use), where `pd.descent_glide`
derives 30.8 min to the ground and 94 Wh. **The energy does not agree: the simulator bridge's descent draw is open** (R-ARDU / R-RO-3);
the 94 Wh is a derived figure, not a flown one. `ardupilot/sitl_results.json` still holds the rev 4 record; the new run's
`result.json` and `sim26e_truth.csv` are in `/home/claude/sitl/out_sortie/`.

**Design baseline in force (revision 7, frozen):** the 26E as a flying mast on the Tier B8 radio (8 W RF, 43 W DC at the 12 V rail,
258 g, Starlink Mini kept), glide-down derived from the drag polar, avionics bay insulated and heated. MTOW **65.08 kg**
(`mass` composes 65.11 kg, 5 of 5 convergence rows inside tolerance); S 4.70 m^2 (the frozen wing stands), span 6.856 m,
pod 2.754 m, wing root LE 1.270 m, pack 12S20P (4,700 Wh usable), R-PD-MOTOR 1.40x U11, station hotel 183.5 W; on station
**1.595 h** on layer 1's chain, **1.591 h** on the full layer-3 chain at the composed mass, 1.593 h on `prop`'s; +0.095 h over the 1.5 h
requirement. Avionics bay: 5 mm foam, UA 0.251 W/K, 0.037 kg, 0 W in flight, 18.3 W / 9.2 Wh for 30 min on the ground.

## 1. The four commands

| Gate | Command | Result |
|---|---|---|
| Build | `python3 build_all.py` | **OK — exit 0. 40 steps, 40 OK, 0 FAILED, 1,758 s.** All 20 module self-checks PASS (`env` now 146 assertions incl. the bay); 20 pages written. |
| Tests | `python3 test_26e.py` | **OK — 66 tests in 651 s, 0 failures** (59 + the 7 `TestAvionicsBay`), byte-reproducibility 20 / 20. |
| Claims | `python3 provable_claims.py --check` | **OK — exit 0. 203 / 203 verified** (196 + 7 bay claims). |
| Audit | `python3 audit_crosscheck.py` | **58 checks, 3 live contradictions, 55 clean** (C-39, C-41, C-46, as in rev 6). |

Revision history of the gates on this tree: before the final run, 16 provable claims failed after the `pd`/`mass` loop moved the aircraft
(0.08 kg) and ~70 more drifted; all were re-pinned to the new module outputs (no tolerance loosened, none deleted). The bay claims,
tests and the `env` tripwire (`BAY_HEATER_FLIGHT_W == 0`) were added in the same revision. No test, build step or audit check failed in the
final run.

### 1.1 Build detail

| Module | Status | Runtime | Listing | Self-check |
|---|---|---:|---:|---|
| `fischer26e_pd.py` | OK | 14.45 s | 25,048 B | PASS |
| `fischer26e_sd.py` | OK | 4.99 s | 11,881 B | PASS |
| `fischer26e_isr.py` | OK | 24.33 s | 35,816 B | PASS |
| `fischer26e_lam.py` | OK | 5.80 s | 43,457 B | PASS |
| `fischer26e_mass.py` | OK | 70.67 s | 38,538 B | PASS |
| `fischer26e_prop.py` | OK | 24.25 s | 66,626 B | PASS |
| `fischer26e_rec.py` | OK | 22.67 s | 30,857 B | PASS |
| `fischer26e_sig.py` | OK | 65.14 s | 24,341 B | PASS |
| `fischer26e_sys.py` | OK | 62.19 s | 45,641 B | PASS |
| `fischer26e_dyn.py` | OK | 16.00 s | 29,957 B | PASS |
| `fischer26e_flutter.py` | OK | 23.53 s | 23,217 B | PASS |
| `fischer26e_install.py` | OK | 25.42 s | 30,760 B | PASS |
| `fischer26e_env.py` | OK | 26.56 s | 38,881 B | PASS |
| `fischer26e_fcs.py` | OK | 78.85 s | 51,048 B | PASS |
| `fischer26e_loft.py` | OK | 44.93 s | 29,692 B | PASS |
| `fischer26e_ops.py` | OK | 65.44 s | 37,190 B | PASS |
| `fischer26e_ardu.py` | OK | 76.72 s | 6,709 B | PASS |
| `fischer26e_mfg.py` | OK | 64.71 s | 59,012 B | PASS |
| `fischer26e_relay.py` | OK | 64.83 s | 24,909 B | PASS |
| `fischer26e_ro.py` | OK | 103.07 s | 27,548 B | PASS |

All 20 page generators OK. `loft` also writes `out/Fischer26E - Loft Outer Mould Line.obj`, `out/Fischer26E - Pod Sections.dxf`,
`out/Fischer26E - Loft General Arrangement 3-View.svg`, `out/Fischer26E - Loft Inboard Profile.svg`, `out/Fischer26E - Pod Station Offsets.txt`; `ardu`
writes the ArduPlane files under `out/ardupilot/`.

### 1.2 Determinism

`TestDeterminism.test_every_module_is_byte_reproducible`: 19 / 19 identical on a second
run. `test_provable_claims_is_reproducible` passes.

## 2. Everything still failing, classified

Nothing fails a gate. **3 live cross-module contradictions** (`Fischer26E - Cross Audit.md`): A-39 (power-on trim step 2.29 deg + thrust line
0.44 deg = 2.74 deg against 2.0, needs a trim test), A-41 (unit cost EUR 60.3-141.9k against the F.7E page's EUR 25-45k) and A-46 (motor
winding 151 C on `install`'s model, 134 C on `prop`'s, limit 150 C; needs a dyno run). **New in revision 7, not a gate failure:** R-ENV-12,
the closed avionics bay reaches +112 C air on the +50 C day's cruise against the Cube's +55 C and needs a switched path of at least 1.16 W/K;
R-ENV-11 is the cold chamber test. The SITL descent energy (155 Wh flown against 94 Wh derived, on the rev 6 aircraft) is open.
The aircraft meets 1.5 h by 0.095 h on layer 1's chain.

## 3. What changed in this release

* **Revision 7** (`Fischer26E - Handover Rev 7 (2026-10-07).md`): the "budget heaters" decision. `env` section 8a (bay foam box and film heater,
  ground warm-up on the umbilical, hot-side check), two rows in `env.ENV_MASS_ROWS`, `pd.HEATER_MASS` carried the REBASELINE-6 way, the
  `pd`/`mass` loop re-converged (65.00 -> 65.08 kg, motor factor 1.39 -> 1.40, wing 4.70 m^2 stands), claims ledger 203 (7 new), 7 new tests,
  R-ENV-11/12, docs, `ro` and `mfg` numbers re-run on the new baseline.
* **Revision 6** (`briefs/Fischer26E - Rebaseline 6.md`, `Fischer26E - Handover Rev 6 (2026-10-07).md`): the aircraft re-converged on Tier B8 as one constant
  (`pd.RADIO_TIER`); the descent derived from the polar; A-56 closed; the freeze residue closed.
* **Earlier:** revision 5 put the radio on tiers as overlays (`briefs/Fischer26E - Rebaseline 5.md`); revision 4 added `relay` and `ardu` and the
  identification set (`briefs/Fischer26E - Rebaseline 4.md`).

## 4. Reproducing this

```sh
python3 build_all.py && python3 test_26e.py && \
python3 provable_claims.py --check && python3 audit_crosscheck.py
```

About 45 minutes (1,758 + 651 + 10 + about 150 s) on two cores. Stdlib only. The SITL runs need an ArduPilot build and
pymavlink: `ardupilot/Fischer26E - ArduPilot Read Me.md`.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

## SITL record (ArduPlane 4.7.1, built from source 2026-10-07, run on rev 6 parameters)
* Check mission: 69 of 69 parameters read back, rail launch, climb, speed change, canopy release by mission item, landed.
* Design sortie (2.64 h sim): landed; station EAS 16.65 m/s against AIRSPEED_CRUISE 16.65, altitude error 0.01 m mean, 36.4 % throttle on station.
* Descent from 3,201 m to 300 m: 30.3 min (derived 30.8 min), mean sink 1.6 m/s. **Energy 166 Wh at a mean 326 W** against 94 Wh derived. The truth log shows 4.75 N thrust and 4.7 % throttle at 21 m/s EAS during the descent, i.e. about 140 W of propulsion the derivation books as zero (idle glide). Cause not isolated: HYPOTHESIS is that TECS holds 21 m/s with a small throttle (TECS_SINK_MAX 1.89 limits the pitch-down). The extra is about 70 Wh, half of the 138 Wh margin over 1.5 h. Next run: fly the descent with THR_MAX/TECS settings changed and confirm.
* **Not exercised:** the Lua scripts were loaded onto the simulator but no Lua message appears in the log and the canopy was released by a mission item, not by `fischer26e_recovery.lua`. The Lua fixes remain untested. The sortie was flown on rev 6 parameters and a rev 6 model (rev 7 moves MTOW by 0.08 kg).
