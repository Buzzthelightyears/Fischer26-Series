# Fischer 26-M — Build and Regression State

**FINAL VERIFICATION RECORD.** All four gates were run to completion, in order,
against the settled tree. This document is the record of that run and the
classification of everything still failing.

**Snapshot:** 2026-09-03, 22:27–23:07 UTC. Build 22:27–22:44, tests 22:45–22:52, claims 22:55, audit 22:56–23:07.
**Package:** 16 analysis modules + 16 page generators
(`pd, sd, cav, dyn, fcs, flutter, install, lam, loft, mass, mfg, ops, prop,
rec, sig, sys`), plus the verification layer — `build_all.py`, `test_26m.py`,
`provable_claims.py`, `audit_crosscheck.py`.

**Design baseline in force:** MTOW **52.224 kg**; design cruise **DERIVED** as
`pd.V_CRUISE_DESIGN = 26.818 m/s` (the superseded 30.0 kept as
`pd.V_CRUISE_DESIGN_L1`); gust factor **4.716 g**; wing station shifted
**35 mm aft** (`pd.WING_X_SHIFT`); layer 1 has **adopted the layer-3 closure
package** into its fourteen-row weight statement.

---

## 1. The four commands

| Gate | Command | Result |
|---|---|---|
| Build | `python3 build_all.py` | **OK — exit 0. 32 steps, 32 OK, 0 FAILED, 995.03 s, 2,473.5 kB.** All 16 module self-checks PASS. 16 pages written to `out/`. |
| Tests | `python3 test_26m.py` | **FAILED — exit 1. Ran 50 tests in 382.0 s; 49 pass, 1 fails** (`TestSourceHygiene.test_no_duplicated_constant_literals`). |
| Claims | `python3 provable_claims.py --check` | **OK — exit 0. 200 / 200 claims mathematically proved.** |
| Audit | `python3 audit_crosscheck.py` | **52 checks, 46 clean, 6 live contradictions.** Determinism 16 / 16 PASS. |

### 1.1 Build detail

Every module runs, self-checks and prints; every generator writes inside the
tree. Nothing in the build is skipped and nothing exits 0 while printing
nothing — the failure mode `F-00` was written against.

| Module | Status | Self-check | | Module | Status | Self-check |
|---|---|---|---|---|---|---|
| pd | OK | PASS | | fcs | OK | PASS |
| sd | OK | PASS | | lam | OK | PASS |
| cav | OK | PASS | | mass | OK | PASS |
| dyn | OK | PASS | | mfg | OK | PASS |
| flutter | OK | PASS | | ops | OK | PASS |
| install | OK | PASS | | sig | OK | PASS |
| loft | OK | PASS | | prop | OK | PASS |
| rec | OK | PASS | | sys | OK | PASS |

All 16 page generators: OK.

### 1.2 Determinism

`audit_crosscheck.py` group E runs every module's `main()` twice in-process and
compares the bytes. **16 / 16 identical.** `test_26m.py`
`TestDeterminism.test_every_module_is_byte_reproducible` runs the same check as
subprocesses against the build's captured output and passes. The package is
byte-reproducible from source.

---

## 2. Everything still failing, classified

Three classes: **(a) real defect**, **(b) a test correctly documenting an open
finding**, **(c) stale verification**. After this pass there is **nothing in
class (c)** — the whole of section 3 is the removal of it.

| # | Where | What | Class | Owner |
|---|---|---|---|---|
| 1 | `test_26m.py` `TestSourceHygiene.test_no_duplicated_constant_literals` | 10 findings: a decimal literal repeated ≥ 5 times in one file where a constant in scope already holds that value. LAYER3-SPEC rule 2. | **(b)** | `cav, install (×2), mfg (×3), ops, rec, sig, sys` |
| 2 | audit **A11** | One tip deflection, or three? `sd.tip_deflection()` and `sd.deflection()` now agree (125.0 mm, one `CAP_TAPER_FLOOR`); `flutter`'s FE box, which carries the skins and webs, gives 75.8 mm. Spread 1.65×. `mfg` needs ONE number for the proof-test acceptance band. | **(b)** | `sd` / `flutter` / `mfg` |
| 3 | audit **B2** | `d(eps)/d(alpha)`: layer 2's handbook `2·a_w/(π·AR)` = 0.3050 against `cav`'s vortex lattice 0.3826, 25% apart. The **consequence** is closed — layer 2 imports `sd.DEPS_DA_VLM`, prints the band and asserts the aft margin clears the gate on **both** (5.18% on cav's). The **method** disagreement stands, and only one of the two can be the number quoted. | **(b)** | `sd` |
| 4 | audit **B5** | First wing bending: `sys` 12.74 Hz (uniform cantilever on root EI) against `flutter` 11.47 Hz (tapered FE beam). `sys`'s aeroservoelastic finding is that the 14.6 Hz control bandwidth sits above the first wing mode; on `flutter`'s number the separation is **worse**, so the notch requirement `sys` writes is needed at a lower frequency than it states. | **(b)** | `sys` / `flutter` |
| 5 | audit **C9** | Laminate bearing allowable. Layer 2 **fixed** its half: it publishes `sd.SIG_BRG_WET = 250 MPa` and uses it, and `rec` imports the same convention. `install` still carries `BRG_ALLOW = 350 MPa` — the unscaled prepreg figure — with a comment citing layer 2 for a number layer 2 has stopped using. Its firewall-joint bearing margins are 1.18× optimistic on the same laminate. | **(a)** | `install` |
| 6 | audit **D2** | Inertia relief runs on `pd.WING_STRUCT_MASS` (7.34 kg, layer 1's adopted `lam` figure) while `flutter` carries 7.85 kg into its own modal model — 7.0% apart. Conservative in the direction that matters; the spar is not resized. | **(b)** | `flutter` / `lam` |
| 7 | audit **D3** | Orphaned requirements. Three of the eleven now have a live owner and are proved closed (tail boom → `lam.boom_laminate()`; actuation mass and power → `pd.M_SERVO_*` at `pd.X_SERVO_WING` and `pd.ELEC_ACTUATION_W`; store inertia and derivatives → `sd` cites `cav`). **Eight remain open and this file has no mechanical test for them** — they are listed, not checked. | **(b)** | programme |

**The one class-(a) defect is C9**, and it is one constant in `fischer26m_install.py`.
It is outside this layer's ownership; it is not fixed here and it is not
suppressed.

**On the one failing test.** `test_no_duplicated_constant_literals` is doing its
job. Its heuristic — a literal repeated ≥ `REPEAT_THRESHOLD` (5) times in a file
where a constant *in that file's import scope* holds the same value — will name a
candidate constant by numeric coincidence in some cases (`sig`'s 300.0 matched to
`loft.SVG_SCALE`), but the **rule** it enforces is LAYER3-SPEC rule 2 and the
repeats are real. The threshold was **not** raised, the modules were **not**
excluded, and the test was **not** touched. Fixing it means naming the constants
in eight design modules, which is their authors' work.

---

## 3. What was repaired in the verification layer this pass

### 3.1 The audit had the defect it was written to catch

`audit_crosscheck.py` checks **B3** and **B3b** composed the five layer-3 module
mass deltas on top of `pd.MASS_ITEMS` rows that **already contained them** —
layer 1 has adopted the closure package. B3 therefore reported

* MTOW **52.22 → 57.63 kg (+5.403 kg, +10.3%)**,
* the aft CG limit **9.3 points of MAC** further aft, and
* the aircraft **statically unstable** at that limit (−4.15% on `cav`'s NP),

**every one of which was fictitious.** It was the cross-layer double-count the
check exists to find, living inside the audit tool — the same class of defect
`fischer26m_mass.py` §1a had just removed from itself, arriving from the other
side. B3c already flipped to PASS against it and the disagreement was read as
`mass` being wrong.

**The fix is §1a's rule: do not assume what layer 1 contains — decompose it.**
`_l1_parts()` now decomposes layer 1's **14 rows into 22 parts**, every part
built from a `pd` module-level symbol so the decomposition moves when layer 1
moves, derived inside the audit independently of `mass` (this is a cross-check,
not a call into the module under test). Four guards, all of which hold:

1. every rollup's parts sum back to its row's **mass and moment**;
2. every derived residual equals the `pd` constant that names it
   (`WING_BOX_MASS`, `FUSE_STRUCT_MASS`, `TAIL_STRUCT_MASS`, `ENG_MASS`,
   `M_BATT_PMU`);
3. every `MASS_ITEMS` row is claimed by exactly one part list;
4. the sweep with every revision set to zero reproduces `pd.MTOW`, `sd.CG_FWD`
   and `sd.CG_AFT` **exactly**.

Each module's **live** figure is then carried against the part it supersedes,
once, as a revision `(m₃−m₁, m₃x₃−m₁x₁)`. What B3 measures now is the **residual**
between each module's current output and the value layer 1 restated from it:

```
MTOW                              52.224 -> 52.080 kg   (-0.144 kg, -0.28%)
aft CG limit                      37.38% -> 37.25% MAC
aft static margin, layer 2's NP    7.39% ->  7.52%
aft static margin, cav's VLM NP    5.18% ->  5.32%
verdict                            CLEARS the 5% gate on both neutral points

largest residuals, part by part
  lam   fuselage shell        6.654 -> 6.533 kg   -0.121   layer 1's copy has drifted
  rec   recovery system       3.934 -> 3.971 kg   +0.037
  lam   empennage + boom      2.532 -> 2.500 kg   -0.032   layer 1's copy has drifted
  sys   alternator upgrade    0.463 -> 0.446 kg   -0.017
  ...   every other part agrees to better than 5 g
```

**B3b** guarded a finding that is closed: `rec` credited layer 1's 2.05 kg
allowance *and* added its own 1.32 kg beside it. `rec.cg_state()` now reads
`pd.MASS_ITEMS` — the rows that already carry its converged system — and
`rec.cg_envelope()` with no extras reproduces `sd.CG_FWD` / `sd.CG_AFT` to the
last digit. The check is now that regression test, and it **prices** the closed
defect rather than remembering it: re-adding the system beside the row that
holds it puts the aft limit at 42.11% MAC instead of 37.38% — **+4.7 points**,
and a static margin of 2.66% instead of 7.39%. That is the shape of the error,
and it is the shape B3 itself had.

**B3c** is now what it was meant to be: two independent decompositions of the
same statement, compared. Its left-hand value was the **string `"-0.0061"`** —
B3's static margin as it stood at audit time — and its note quoted an MTOW of
48.34 kg, an aft limit of 45.84% MAC, two items "B3 does not carry", and the
claim that `mass` has no `main()` and prints nothing. None of that was true any
more. Both sides are read live, and the comparison surfaces a real finding:

> B3 and `mass` land **0.81 points of MAC** apart, and all of it is the
> **empennage row**. B3 carries `lam.tail_mass()`, the function `pd`'s own
> comment names as the source of `TAIL_STRUCT_MASS`; `mass` builds the same row
> as `flutter`'s HT and VT boxes plus `lam`'s boom, on the grounds that `lam`
> sizes the tail surfaces without integrating them. **The row has two claimed
> owners.** That is a finding, not a rounding error, and it is now recorded as
> one. Owner: `lam` / `flutter`.

### 3.2 The staleness sweep

**17 checks were stale in their verdict** — they measured a fiction, or could
only have passed by a discredited number coming back, or could not pass at all.
Each was re-expressed against live symbols, or retired with the record of what
it guarded.

| Check | How it was stale | Now |
|---|---|---|
| **A3** | Compared a hardcoded `0.18` against `pd.RECESS_DEPTH`. Layer 2 reads `pd.RECESS_DEPTH` now, so the check could **only** pass if layer 1 re-adopted the discredited 0.18 m. | Evaluates the `depth =` expression `sd.separation()` actually runs; also counts remaining `0.18` sites. **PASS** |
| **A7** | Both values came from `dyn` — `Cl_beta_sd` is `dyn`'s reconstruction of layer 2's superseded two-term formula. It compared `dyn` with `dyn` and reported a defect in `sd`. | Reads `sd.stability_report()['cl_beta']` live against `dyn`'s. **PASS** (0.25% apart) |
| **A8** | Retyped layer 2's **superseded** `0.62·E_UD·I·0.35`, so it stayed FAIL whatever layer 2 did. | Reads the `GJ =` line layer 2 runs. 47,282 vs `flutter` 47,170 N·m², +0.24%. **PASS** |
| **A11** | Verdict fed by a hardcoded `fe = 0.0757` copied from `flutter`'s printed report; note asserted `sd.deflection()` exceeds the limit, which is no longer true. | `flutter.classical_checks()['tip_fe']`, read live. Still **FAIL** — honestly, see §2. |
| **B3** | The double-count. | §3.1. **PASS** |
| **B3b** | Composed a +1.320 kg addition onto the already-adopted statement — the same double-count, so it could not have flipped. | §3.1. **PASS** |
| **B3c** | Left-hand value was a hardcoded string; note quoted five superseded numbers. | §3.1. **PASS**, with a new finding. |
| **C1** | Evaluated the polar at a hardcoded `V = 30.0` (layer 1 derives 26.818 now) **and** composed `loft`'s body credit, `cav`'s cavity Cd and `cav`'s open-bay penalty on top of a layer-1 polar that has **adopted all three**. | Quoted at `pd.V_CRUISE_DESIGN`; adoption proved rather than assumed; the one un-adopted revision (`install`'s cooling duct) read live: +0.27% on loaded CD0. **PASS** |
| **C3** | Retyped layer 2's superseded `Iyy = m·0.09²`. Permanent FAIL. | Reads `IYY_STORE` from the line layer 2 runs; 0.0480 vs `cav` 0.0480. **PASS** |
| **C4** | Its "sd as published" side was reconstructed from two literals and layer 2's superseded ultimate-factor convention. Layer 2 applied both corrections as one edit. | Both literals read from layer 2's source; proves the conclusion (reef the canopy) is invariant to the convention. **PASS** |
| **C5** | Typed `75 + 74 + 12` — three numbers copied out of a print statement, because at audit time there was no symbol. Layer 1 publishes `ELEC_LOADS`, `ELEC_L1_STEADY_W`, `ELEC_EQUIP_CRUISE_W`, `ELEC_ACTUATION_W`, `ELEC_STEADY_W` now. | Reads the symbols: 190.8 W adopted vs `sys` 190.0 W. **PASS** |
| **C6** | Retyped the superseded `GJ` **and** the assumed `0.15·MAC` shear-centre offset. | Reads both from layer 2's source; 402.2 vs `flutter` 459.5 m/s, and prices the improvement from the 133.3 m/s layer 2 used to publish. **PASS** |
| **C7** | Ratio built from `dyn`'s reconstruction of the superseded `Cl_beta`. | Reads layer 2's live ratio (1.721) — which **fails layer 2's own 1.5 heuristic**, exactly as the finding said it would, and layer 2 now prints no verdict beside it. **PASS**, finding recorded. |
| **C9** | `agree=False` **hardcoded**, with both values typed as strings. It could not pass, could not fail differently, and could not notice anything. | Reads `sd.SIG_BRG_WET` against `install.BRG_ALLOW`. **FAIL** — and now for a real reason (§2, item 5). |
| **D1b** | Searched for the **substring `".."`** anywhere in a generator — which matched the **comment each fixed generator carries describing the defect it no longer has**. It reported the fix as the defect. | Parses each generator's `HERE`/`OUTDIR`/`OUT` assignment chain and resolves the path. 16 examined, 0 outside the tree. **PASS** |
| **D3** | A typed list with `RESULTS.append((..., False))` hardcoded. It could not notice an orphan being adopted, and three had been. | Each row carries a live owner predicate; 3 proved closed, 8 open with no mechanical test, and it says which are which. **FAIL**, honestly. |
| **F3** | `agree = not other_072` demanded that **no** non-eta `0.72` exist in `pd` — but `X_LE_ROOT_BASE = 0.720` is a permanent geometric fact. The check scored an unavoidable condition as a live contradiction for the whole release. | Asserts the edit F-18 asked for is **done** (`pd.ETA_PROP` exists, no bare eta site left), so nothing is pending that could hit the datum. The trap stays recorded. **PASS** |

**18 further checks carried stale source references or notes** that asserted
numbers the package has since corrected. Their verdicts were live, but their
line numbers pointed at nothing (`sd:161`, `sd:336`, `sd:707`, `sd:672`,
`pd:342`, `pd:587`, `pd:255`, `sys:1569`) and their notes quoted the 5.10 kg
structural budget, the 30 m/s cruise, an 87 km radius gap, a 276 km published
radius, "`lam` is absent", "`lam` was still being written at audit time", and
"`mass` has no `main()` and prints nothing". All of these were re-expressed
against live symbols or discovered line numbers: **A1, A2, A4, A5, A6, A10, B1,
B2, B4, B4b, B5, C2, C8, D1, D2, F1, F2, F5**.

Two of those are worth calling out:

* **B4b** compared `lam.wing_mass()['both']` (the box) against
  `pd.WING_STRUCT_MASS` (box **+ servos + balance lead**) at a 10% tolerance —
  a category error that passed only because 10% swallowed the 0.45 kg
  difference. It now compares like with like at 0.5 g, and is the regression
  test on layer 1's adoption of `lam`.
* **C2**'s 20% tolerance was sized for a disagreement between two *methods*.
  Layer 1 has **adopted** `cav`'s figure, so what the check measures now is
  whether the **cited copy** is still `cav`'s number — a copy tolerance (2%),
  because layer 1 cannot import `cav` and a cited copy is precisely the thing
  that goes stale in silence.

**Net effect on the audit: 17 live contradictions → 6.** Eleven of the seventeen
were the audit being wrong about the package, not the package being wrong.

---

## 4. Verdict

**Is the package reproducible from source?  Yes.**
`build_all.py` runs 16 modules and 16 generators from a clean tree in 995 s,
all 32 steps OK, every module self-check PASS, 2,473.5 kB of report and page
output written to `out/` with a manifest. Every module is byte-identical across
two runs, proved twice by independent means (`audit_crosscheck.py` group E
in-process, `test_26m.py` as subprocesses against the build's captured output).
No module exits 0 while printing nothing. Every page generator resolves inside
the tree. The 200-claim ledger checks clean, and `test_26m.py` proves separately
that no claim in it is unfalsifiable and that frozen claims declare themselves.

**Is it releasable?  Yes, with one defect named and open.**

* **One real defect**, and it is one constant: `install.BRG_ALLOW = 350 MPa`
  where layer 2's design allowable for the same wet-laid laminate is 250 MPa.
  The bearing margins `install` publishes for the firewall joint are 1.18×
  optimistic. It is a one-line fix in a module this layer does not own, and it
  should be made before the joint drawings go out.
* **Five open engineering findings** (A11, B2, B5, D2, and the 8 unowned
  requirements in D3) are disagreements between two honest methods or gaps with
  no owner. Each is recorded, each names its owner, none is suppressed, and
  none blocks a release that ships the report rather than the aircraft.
* **One failing test**, and it is failing correctly: eight design modules repeat
  a literal a named constant already holds. LAYER3-SPEC rule 2. The test was not
  weakened.

The thing that changed most in this pass is not a number in the aircraft. It is
that **the verification layer no longer scores a defect's return as success.**
Seventeen checks had reached the state where the only way to pass them was to
put a discredited number back — the audit tool had acquired, in miniature, every
failure mode it was written to detect: a retyped literal, a cited copy gone
stale, a composition applied twice, an assertion that could not fail, and a
verdict that could not change. A package is only as reproducible as the thing
that checks it, and until this pass that thing was not.
