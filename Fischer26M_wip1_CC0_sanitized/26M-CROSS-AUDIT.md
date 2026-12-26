---
id: "audit-26m-cross"
title: FISCHER 26-M — CROSS-MODULE AUDIT AND ADJUDICATION
cluster: TRANSPARENCY
source: /audits/26m-cross-audit.html
depends_on: ["F.M-PD", "F.M-SD"]
related: ["F.M", "F.BM", "audit-26m-completion"]
influences: []
status: reference
trl: null
---

# Fischer 26-M — cross-module audit

**Scope.** Layers 1 and 2 (`fischer26m_pd.py`, `fischer26m_sd.py`) plus **eleven**
layer-3 modules: the eight written in parallel — `prop`, `install`, `dyn`, `flutter`,
`cav`, `rec`, `loft`, `sys` — and the three that landed while this audit was being
written, `lam`, `mfg` and `mass`.

**All thirteen files now run, exit 0 and print a report.** That was not true when this
audit began: `lam`, `mfg` and `mass` were each truncated mid-function, with no
`main()`, no `__main__` block and no output, and they exited 0 anyway. All three were
finished during the audit and have been **re-run and re-verified from scratch**; every
statement below about them reflects the finished modules, not the truncated ones. One
gap remains and is a deliverable gap, not an analysis gap:

* **`fischer26m_mass.py` has no page generator.** The module runs (88 s), self-checks
  and reports, but `gen_26m_mass_page.py` does not exist, so `out/` carries twelve
  pages and not thirteen. Its result cannot reach a page the way every other module's
  does. This is the one row in §6 held down for a reason that is not engineering.

The episode is itself a finding and is carried as **F-00**: for most of this audit a
returncode-based build gate could not distinguish a finished module from a truncated
one, because all three truncated files exited 0 and printed nothing.

**Method.** Every module and every page generator was executed, twice, and every
module was additionally run twice in-process and its output compared
character-for-character. Every numeric disagreement below was re-derived by importing
the modules and calling their own functions — not by reading their prose — and the
mechanical re-tests are in `audit_crosscheck.py` (46 checks in six groups, each
printing PASS/FAIL with both values and the source). Every upstream finding was
checked against the actual source line before being classified, **and every file/line
citation in §4 was re-opened and re-read**, which corrected twelve of them and turned
up three traps that would have corrupted a mechanical apply pass (§4.0). Nothing in
this file is quoted from a module's report where the function could be called instead.
This file changes no code.

## 0. Verdict

### The five things that most change the aircraft

**1. The composed weight statement does not close, and the aircraft is statically
unstable at the aft CG limit — but there is now a sized package that closes it.**
Eight modules each added mass to the *same* layer-1 weight statement, each recomputed
layer 1's CG sweep with its own delta alone, and each concluded the envelope still
closes. It does not. `fischer26m_mass.py` now runs and takes the moment **once**:
MTOW **40.67 → 49.09 kg (+20.7 %)**, all of it empty mass (empty fraction 54.3 % →
62.1 %), forward CG 18.90 → 37.23 % MAC, **aft CG 30.46 → 50.67 % MAC** against a
neutral point of 45.23 %. **Aft static margin −5.44 %** against layer 2's +5 % gate:
in both stores-expended states the CG is *aft of the neutral point*, in exactly the
states the aircraft recovers in. `mass` also shows why nobody caught it — the eight
individual shifts sum to +24.88 % of MAC but the true combined shift is +20.21 %,
because CG is a mass-weighted mean and not a sum, so *adding published shifts is
itself wrong.* The adopted closure package — **move the elevator and rudder servos
to the wing station (`dyn`'s own recommendation, free), lengthen the balance horns
to 100 mm (halves the lead, saves 0.59 kg), and shift the wing station 14 mm aft** —
gives MTOW 48.50 kg, aft CG 40.05 % MAC and **SM +5.00 %: the envelope closes.**
This is the single largest finding in the audit and it exists *only* because the
modules were written in parallel.

**2. The primary structure is 78 % over budget, and `lam` settles it from real
plies.** `lam` builds wing, fuselage and empennage ply by ply through classical
lamination theory and gets **17.50 kg against layer 1's 9.85 kg** for the same three
rows — **+7.65 kg, 1.78×** — which alone takes MTOW to 48.32 kg. It supersedes
`flutter`'s partial 7.88 kg smeared-box wing estimate, and the two **agree** on tail
and boom at 2.53 kg against a 1.35 kg budget, which is the useful part: two
independent methods say the empennage budget is wrong by about a factor of two.
Two items inside it are findings in their own right:
* **1.26 kg of aileron balance lead that appears in no weight statement anywhere.**
  It is not optional — `flutter` requires the aileron CG on the hinge line — and it
  is 25 % of layer 1's *entire* wing budget. It **is** reducible: on a 100 mm horn
  the same static unbalance needs 0.59 kg (closure fix F2 above).
* **The 5 mm fuselage shell is a geometric artefact, not a structural result.**
  Layer 1's width closure `2*STORE_W + KEEL_W + 2*SKIN_T` fixes `SKIN_T` at 5 mm so
  the payload fits exactly; the shell then carries margins of +35 and +147 on the
  only two loads it sees. A solid minimum-gauge shell is **0.74 kg lighter** and
  still passes both — but recovering it reopens the 430 mm width closure.
Of the 7.65 kg, `lam` names 1.61 kg as recoverable and **6.04 kg as irreducible
without a redesign**, and it does not tune any of it away.

**3. `sd.spar_size()` silently ignores the load it is given, so the spar does not
resize for any of the above.** This is the newest and quietest finding and it is
what makes findings 1 and 2 dangerous rather than merely expensive. `spar_size(M_ult,
V_ult, …)` sizes the cap by the largest of strength, crippling and **stiffness** —
and the stiffness branch bisects on `tip_deflection(mid)`, which calls
`spanwise_loads()` with its *default* `m=MTOW`, the module-scope constant. The
`M_ult` argument reaches only the strength branch, which does not govern. Proved
directly (check **A10**): feeding the function 1.19× the root moment — exactly the
MTOW growth findings 1 and 2 produce — returns an **unchanged 90.36 mm²** cap.
`lam` computes the cap the deflection limit actually demands at that weight as
**107.4 mm²**, an 18.9 % shortfall. **Applying F-01 or F-08 without fixing this
first produces a heavier aeroplane on an unchanged spar and a file that still
reports a pass.**

**4. The mission radius is not 276 km, and three modules now agree why.** `prop`,
`sys` and `mass` all find that layer 1's Breguet charges the crankshaft for
propeller power only and never for the 250 W alternator that makes the electrical
load. Charged on layer 1's own η and BSFC, `sys` gets **222 km** and `prop` **226 km**
— 1.8 % apart on two different methods. `mass` re-baselines every layer-3 correction
at once, including the +19.2 % MTOW, and gets **233 km**. `prop`'s further
corrections (η 0.72 → 0.781 from BEMT, BSFC 0.46 → 0.369 from a Willans line) lift it
to 309 km, but both rest on models with no measurement behind them. **Adjudication:
the alternator correction is CONFIRMED and must be applied; publish a band, not a
point.**

**5. The loaded drag polar is 14.5 % worse than published, and the three revisions
compose rather than cancel.** `cav` charges the semi-recessed stores at Cd 0.364
instead of layer 1's 0.10; `loft` gives 28 % of the fuselage drag back because the
box never tapers; `install` finds the 6 % cooling allowance defensible. Composed
(check **C1**): loaded CD0 **0.02685 → 0.03075 (+14.5 %)**, L/D max 14.88 → 13.90.
Clean CD0 rises only 2.2 % — but *only* because `cav`'s four open bays and `loft`'s
fuselage credit nearly cancel there, which is luck, not design. `install`'s "the 6 %
allowance is vindicated, +10 %" was measured against layer 1's over-large box
fuselage; on `loft`'s geometry the same duct is **+19 %** over the allowance.

*Two further findings narrowly missed this list and are in §4: the store-separation
model, whose conclusion survives but whose stated mechanism is the opposite of the
geometry both files define (F-10); and the three mutually inconsistent predictions of
the same tip deflection, which decide whether the proof test has an acceptance number
at all (F-30).*

### Is the package internally consistent?

**No — but it is now consistent enough to say precisely where it is not, and one of
the two aircraft-level failures has a sized fix.**

* **34 of the 49 mechanical checks in `audit_crosscheck.py` FAIL**, i.e. the
  contradiction is live in the code as it stands. Of the 15 that pass, 13 are the
  determinism checks, one is an adjudication that came out in layer 2's favour, and
  one (**F4**) passes *only because the three late modules were finished during this
  audit* — it is retained as the regression test for F-00. Four of the failures
  (group **F**) are not engineering disagreements at all but traps in the *fix list
  itself* — ways the apply pass can appear to succeed and not (§4.0).
* **All thirteen modules are deterministic** — each run twice in-process, output
  character-identical (group **E**) — and all thirteen exit 0 and print a report.
  Ten of the eleven layer-3 modules have a working page generator; `mass` has none,
  and the two layer-1/2 generators the spec names as models do not run. The package
  *runs*; it does not *agree*.
* The disagreements are not evenly distributed. Geometry, the V-n envelope and the
  CG *method* are consistent everywhere, because every module imports them. They are
  concentrated in the three places where a module had to supply something layers 1–2
  do not export: **mass deltas** (eight modules, one composition, and it took the
  eleventh module to do it), **electrical load** (three counts, none importable), and
  **derivatives that layer 2 prints and discards** (F-19).
* **One reported finding is REFUTED as stated**: `rec`'s aft-CG shift of +3.38 % MAC
  (check **B3b**). `rec` adds its +1.32 kg at the designed system's arm while still
  crediting layer 1's 2.05 kg allowance at *its* arm, double-counting 0.2604 kg·m of
  moment — verified by direct arithmetic. The correct shift is **+1.26 points, to
  31.72 % MAC**, which is what `mass` computes.
* **One reported double-count is real and is already resolved**: `flutter`'s
  bottom-up wing carries 170 g of aileron servo inside the box, and `dyn` sizes the
  same servos at 111 g installed each. Adding the two as published counts them twice.
  It does not arise in the composed statement only because `lam` is now present and
  its ply-built wing contains no servo at all.
* **`fischer26m_mass.py` is the one module still incomplete as a deliverable**: it
  runs, self-checks and reports, but it has **no page generator**, so its result
  cannot reach a page the way every other module's does.


## 1. What ran, and what it cost

Every module and every page generator was executed from `/home/claude/work`, and every
module was additionally run **twice in-process** and its output compared
character-for-character. Runtimes are from the final pass, after `lam`, `mfg` and
`mass` were finished.

| module | exit | runtime | report lines | deterministic | page generator |
|---|---|---:|---:|---|---|
| `fischer26m_pd` | 0 | 0.03 s | 223 | yes | **FAILS (exit 1)** |
| `fischer26m_sd` | 0 | 0.2 s | 319 | yes | **FAILS (exit 1)** |
| `fischer26m_prop` | 0 | 16.5 s | 782 | yes | 0 |
| `fischer26m_install` | 0 | 0.9 s | 684 | yes | 0 |
| `fischer26m_dyn` | 0 | 0.7 s | 736 | yes | 0 |
| `fischer26m_flutter` | 0 | 14.6 s | 818 | yes | 0 |
| `fischer26m_cav` | 0 | 15.9 s | 865 | yes | 0 |
| `fischer26m_rec` | 0 | 3.5 s | 724 | yes | 0 |
| `fischer26m_loft` | 0 | 5.2 s | 591 | yes | 0 |
| `fischer26m_sys` | 0 | 0.1 s | 966 | yes | 0 |
| `fischer26m_lam` | 0 | 3.4 s | 1,363 | yes | 0 |
| `fischer26m_mfg` | 0 | 1.2 s | 2,997 | yes | 0 |
| `fischer26m_mass` | 0 | 88.5 s | 637 | yes | **MISSING** |

Three things in that table are findings in their own right.

**`gen_26m_pd_page.py` and `gen_26m_sd_page.py` do not run.** Both exit 1 with
`FileNotFoundError: '/home/claude/work/../../out/pages_fischer26m_*.md'`. These are
the two files `LAYER3-SPEC.md` names as the models to copy, and the spec tells each
layer-3 author to change the path to a plain `out/`. All eleven layer-3 generators
did; nobody changed it in the two originals. `out/pages_fischer26m_pd.md` and
`…_sd.md` exist — they are produced by `build_all.py` — but the two generators the
spec points contributors at are broken, in a package whose stated premise is that
page text is generated from the module rather than typed alongside it. Check **D1b**,
finding **F-26**.

**`fischer26m_mass.py` has no page generator at all.** It is the only module of the
eleven without one. Its 637-line report — which contains the closure package the whole
package now depends on — has no route to `out/`. Finding **F-32**.

**All three late modules exited 0 while truncated.** For most of this audit `lam`,
`mfg` and `mass` had no `main()` and printed nothing, and
`python3 fischer26m_*.py && echo OK` passed on all thirteen files. `lam` and `mfg`
acquired a `selfcheck()` before they acquired a `main()` to call it from, so for a
period the file contained an unexecuted self-check — the exact shape of a test that
cannot fail. All three are now complete and self-checking; the **gate** that could not
see the problem is not, and that is **F-00**, first in the fix list. Check **F4**.


## 2. Claim ledger

Headline numbers, and every module that states one. A row with a single value is a
number the package agrees on because every module imports it; those are listed
first, and they are the good news.

### 2.0 Agreed, because imported rather than retyped

| quantity | value | stated by |
|---|---:|---|
| MTOW, mid load-out | 40.67 kg | `sd`, `dyn`, `sys`, `cav`, `loft`, `install`, `flutter`, `rec` |
| wing area / span / MAC | 2.50 m² / 5.00 m / 0.5141 m | all |
| C_L,max (3-D, Re-corrected) | 1.197 | all |
| V_s1 at MTOW, sea level | 14.75 m/s | all |
| limit load factors | +5.95 / −4.00 g | all |
| ultimate root bending | 1,720 N·m | `sd`, `flutter`, `rec`, `install` |
| cap area / web thickness | 90.4 mm² (stiffness) / 1.25 mm (buckling) | `sd`, `flutter`, `sys`, `rec` — **but see §2.1: `lam` disputes both, and the 90.4 mm² is invariant to load (F-29)** |
| CG envelope, layer-1 mass statement | 18.90 – 30.46 % MAC | `sd`, `dyn`, `sys`, `rec`, `install` |
| neutral point, layer-2 method | 45.23 % MAC | `sd`, `dyn`, `sys`, `rec`, `install` |
| V_D | 36.67 m/s | all |

This is the part of the package that works, and it works for exactly the reason the
house rules say it should: these numbers exist once and everything else calls them.

### 2.1 Disagreements

| quantity | values, by module | ratio | who has the better claim, and why |
|---|---|---:|---|
| **aft CG limit** | `sd` 30.46 % · `install` 26.5 % · `sys` 30.11 % · `rec` 33.84 % (should be 31.73 %) · `dyn` 37.62 % · `flutter` — · **composed 45.84 %** · `mass` **50.67 %** | 1.63× | **Nobody.** These are not five answers to one question; they are five *deltas* against one baseline, each computed alone. The composition is the answer, and neither `sd`'s 30.5 % nor any single module's revision is it. `mass` — which exists to do this — gets 50.67 % and `closes = False`. |
| **static margin, aft limit** | `sd` +14.77 % · composed **−0.61 %** · composed on `cav`'s NP **−2.78 %** · `mass` **−5.44 %** | — | The composed value. Layer 2's own gate is +5 %. **The aircraft as currently specified is statically unstable at the aft limit.** |
| **MTOW** | layer 1 40.67 kg · composed 48.34 kg · `mass` 49.09 kg | 1.22× | `mass`, which carries two items this audit's B3 does not (control-surface mass balance +1.19 kg, alternator upgrade +0.46 kg) and which now takes its wing structure from `lam`'s ply count rather than `flutter`'s smeared box. |
| **primary structural mass** (wing + fuselage + empennage) | `pd` **9.85 kg** budget · `lam` **17.50 kg** ply-built | 1.78× | **`lam`, and it adjudicates.** It is the only bottom-up count of all three rows. Wing box 6.89 kg (vs `flutter`'s smeared 7.71 kg for the same box, −11 %); fuselage 6.65 kg vs a 3.40 kg budget (1.96×); empennage + boom 2.53 kg vs 1.35 kg (1.88×). MTOW 40.67 → 48.32 kg on this row alone. |
| **wing structural mass** | `pd` 5.10 kg budget · `lam` box **6.89 kg**, wing total **8.32 kg** · `flutter` 7.71–7.88 kg smeared | 1.63× | **`lam`.** Its wing total adds two items `flutter` does not carry: the servos it assumed (0.17 kg) and **1.26 kg of aileron balance lead that appears in no weight statement in the package** and that `flutter`'s own requirement makes mandatory. |
| **aileron balance lead** | every other module **0 kg** · `lam` **1.26 kg** (0.59 kg on a 100 mm horn) | ∞ | **`lam`.** m = S_β/r, so the mass is set by the horn length. Nobody carried it; `mass`'s closure package now does, and lengthening the horn is one of the two free fixes that close the CG envelope. |
| **tail + boom mass** | `pd` 1.35 kg · `flutter` 2.53 kg · `lam` **2.53 kg** | 1.88× | **Settled.** Two independent methods — `flutter`'s smeared box and `lam`'s ply stack — agree to three figures on a budget that is wrong by a factor of 1.88. This is the most solid structural number in the audit. `loft` independently shows the boom is *mandatory* (the tail quarter-chord lands 99 mm aft of `L_FUSE`). |
| **mission radius** | `pd` 276 km · `sys` 222 km · `prop` 226 km (same corrections) · `mass` **233 km** (all layer-3 corrections + 48.50 kg) · `prop` 309 km (full model) | 1.39× | **Split, and `mass` is the number to publish.** The alternator charge is confirmed by three modules; `sys` and `prop` agree to 1.8 % on two different methods. `mass` is the only one that also carries the +19.2 % MTOW and the revised polar. `prop`'s further +87 km rests on a BEMT propeller and a Willans-line BSFC, neither measured. Publish **233 km, band 222–309**; the ledger's items 2 and 3 (prop map, dyno) are what collapse the band. |
| **d(ε)/d(α)** | `sd`/`dyn`/`sys` 0.3050 (handbook) · `cav` 0.3797 (VLM) | 1.24× | `cav`, with a caveat: its VLM tail height is itself ASSUMED. Moves the NP 45.23 % → 43.05 % and takes 2.2 points off every static margin in the package. |
| **loaded CD0 at 30 m/s** | `pd` 0.02685 · `install` 0.02699 · `loft` 0.02508 · `cav` 0.03230 · **composed 0.03075** | 1.29× | The composition. The three revisions are of independent components and add; see §3. |
| **cavity C_d** | `pd` 0.10 (Hoerner) · `cav` 0.364 (build-up) | 3.64× | `cav` on argument (Hoerner's band is an *empty* faired notch), but the ledger's "cavity C_d from CFD or tunnel" item is untouched — this replaces one estimate with another. |
| **first wing bending** | `sys` 15.28 Hz · `flutter` 11.5 Hz | 0.75× | `flutter`. `sys` holds the *root* EI constant over the whole semi-span and uses the disputed 5.10 kg. `flutter`'s own uniform-property band is 3.9–17.1 Hz and its FE lands inside; `sys` sits at the stiff end of that band by construction. **`sys`'s aeroservoelastic finding gets worse, not better**: bandwidth/f₁ goes 1.54× → 2.04×. |
| **divergence speed** | `sd` 133 m/s · `flutter` 463 m/s | 3.48× | `flutter`. `sd` computes GJ from a *bending* inertia times two guessed factors. Both clear 1.2·V_D = 44.0 m/s, so nothing fails; layer 2's number should simply not be quoted. |
| **store pitch inertia** | `sd` 0.0284 kg·m² (assumed k=90 mm) · `cav` 0.0480 kg·m² (derived, k=117 mm) | 1.69× | `cav`, but both rest on assumptions — `cav`'s on an assumed internal breakdown of the store. The ledger's item 1 ("measure a real store") is unmoved and is still the cheapest test on the list. |
| **aircraft Iyy** | `sys` 6.12 kg·m² · `dyn` 8.72 kg·m² · `cav` 5.72 kg·m² (lower bound, declared) | 1.42× | `dyn`. It enumerates a z and y for every layer-1 item with reasoning, sweeps them (Ixx moves ~1 % for ±50 mm), and asserts the x-centroid against layer 1 in `selfcheck()`. `sys` says openly it is estimating "pending a `dyn` module"; `cav` labels its figure a lower bound. |
| **continuous electrical load** | `pd` 161 W (a print literal) · `sys` 190.8 W cruise / 281.5 W terminal · `dyn` +23 W average of actuation | 1.75× | `sys` for the equipment, `dyn` for the actuation — **and the two have never been added together.** `sys`'s servo line uses its own duty model; `dyn`'s +23 W is not in it. |
| **alternator requirement** | `pd` 250 W assumed constant · `sys` 324 W to close / 389 W at 20 % margin | 1.56× | `sys`. It also finds the *supply* is not constant: a PM alternator at cruise rpm gives ~224 W and 157 W in descent. |
| **laminate bearing allowable** | `sd` 350 MPa · `install` 350 MPa (citing `sd`) · `rec` 250 MPa | 0.71× | `rec`. `sd`'s own material block argues wet layup is ~0.57× prepreg and sets σ_c = 340 MPa on that basis, then checks bearing against an unscaled prepreg figure 390 lines later. |
| **\|Cl_β/Cn_β\|** | `sd` 1.222 · `dyn` 1.680 (fin included) | 1.37× | `dyn` on the number; **neither on the criterion.** `dyn` solves the eigenvalue and finds dutch roll Level 1 everywhere (worst ζ 0.221), so the heuristic was the wrong instrument. The 2° dihedral decision survives; the reason published for it does not. |
| **tip deflection at limit load** | `sd.tip_deflection()` **125.0 mm** · `sd.deflection()` **133.1 mm** · `flutter` FE box **75.7 mm** | 1.76× | **`flutter` on physics, none of them on process.** `sd`'s two differ only because of the two cap-taper laws (F-15) and neither carries the skins, which `flutter` shows are 23 % of root EI. But the decisive point is that **`sd.tip_deflection()` = 125.0 mm is not a prediction at all** — `spar_size()` bisects the cap area until it equals the limit exactly, so quoting it as evidence the design meets its limit is circular. `sd.deflection()` = 133.1 mm **exceeds layer 2's own 125.0 mm limit by 6.4 %**. `mfg` needs one number for the proof-test acceptance band and the package cannot supply it. See **F-30**. |
| **spar cap area at the real MTOW** | `sd.spar_size()` **90.4 mm²** at any load · `lam` **107.4 mm²** at 48.32 kg | 1.19× | **`lam`.** `sd.spar_size()`'s stiffness branch ignores the `M_ult` it is passed and reads the module-scope `MTOW`, so it returns 90.4 mm² for a 19 % heavier aeroplane. Verified directly (check **A10**). See **F-29** — this is the defect that makes F-01 and F-08 unsafe to apply on their own. |
| **dynamic modes** | `sys` (estimates, declared provisional) vs `dyn` (4×4 eigen, 15 conditions) | — | `dyn`, and `sys` says so itself. They agree closely on dutch roll (4.588 vs 4.58 rad/s) and roll subsidence (34 vs 35 ms). Only `dyn` computes the spiral, and finds it **divergent, Level 2, T₂ = 13.1 s** at recovery entry — a mode `sys`'s handling-qualities table does not have a row for. |

---

## 3. Do the independent revisions compose?

The brief asks this of the drag build-up specifically. The answer generalises: the
revisions compose, they mostly do not cancel, and in two places composing them
changes a published *conclusion*, not just a published number.

### 3.1 Drag — `loft` + `cav` + `install`

They touch three different components of the same sum, so they add. Check **C1**:

| component | layer 1 | revised | by |
|---|---:|---:|---|
| fuselage | 0.00551 | 0.00395 | `loft` — the box never tapers; the loft spends 1.24 m tapering |
| cooling | 0.00130 | 0.00144 | `install` — momentum method, not a 6 % allowance |
| stores | 0.00207 | 0.00752 | `cav` — C_d 0.10 → 0.364 |
| **loaded CD0** | **0.02685** | **0.03075** | **+14.5 %**, L/D max 14.88 → 13.90 |
| **clean CD0** | **0.02479** | **0.02534** | **+2.2 %** (loft's credit nearly cancels cav's open bays) |

Two consequences the individual modules could not see.

First, `install`'s conclusion — "layer 1's 6 % cooling allowance is DEFENSIBLE; the
finding is that the allowance survives being checked" — was measured against layer
1's *over-large box fuselage*. Six per cent of the **lofted** clean total is
0.00121, so on the corrected geometry the same physical duct is **+19 %** over the
allowance, not +10 %. The conclusion still holds (it is a small term either way),
but its stated margin is wrong by a factor of two, and it is the exact failure mode
the package was built to avoid: a percentage allowance validated against a
superseded absolute.

Second, `loft`'s headline — "layer 1's fuselage drag is CONSERVATIVE, so the
published polar is on the safe side by 6.6 % loaded" — is **false once `cav` is
composed in**. `loft` says so itself in its own caveat ("still WRONG in both
directions of its parts, and the parts do not cancel at other load-outs"), but its
summary sentence is the one that would reach a page. Composed, the loaded polar is
14.5 % *worse*, not 6.6 % better.

### 3.2 Mass — the composition nobody performed, and the one that closes it

This is finding 1. Eight modules revised layer 1's weight statement; none owned it;
`fischer26m_mass.py` was written to own it and now does. Its `growth_by_module()`,
read by calling the function rather than quoting the report:

| group | Δm kg | % of layer-1 MTOW | what it is |
|---|---:|---:|---|
| structure | +3.063 | +7.53 % | bottom-up wing and empennage (`lam` + `flutter`) vs layer 1's budgets |
| `rec` | +1.320 | +3.25 % | reefed canopy, mortar, bridle, pickups, airbag |
| `flutter`/cs | +1.186 | +2.91 % | control-surface mass balance on a 50 mm horn |
| `install` | +0.916 | +2.25 % | designed mount, cowl, silencer, header tank, fuel system |
| `dyn` | +0.805 | +1.98 % | servos and linkage — layer 1 has no actuation mass |
| `sys` | +0.667 | +1.64 % | battery pack, PMU and the computed harness |
| `mass` | +0.463 | +1.14 % | alternator 250 → 389 W, charged by nobody |
| **total** | **+8.419** | **+20.70 %** | |

Useful load is unchanged at 18.60 kg, so **all** of the growth is empty mass: 22.07 →
30.49 kg, and the empty-mass fraction goes 54.3 % → 62.1 % of MTOW.

**Why nobody caught it, stated precisely.** The eight individual aft-CG shifts sum to
+24.88 % of MAC. The true combined shift is **+20.21 %**. They differ because CG is a
mass-weighted mean and not a sum — each module's delta is divided by a denominator the
other seven have already increased. **Adding published CG shifts is itself an error**,
which is why five modules could each apply their own delta, each get a plausible
answer, and all five be wrong. The only correct procedure is to build one statement
and take the moment once.

| module's delta applied alone | aft CG | as the module publishes it |
|---|---:|---|
| structure | 45.42 % | *no CG sweep in either `lam` or `flutter`* |
| `flutter`/cs | 40.89 % | *none* |
| `dyn` | 37.61 % | 37.6 % ✓ |
| `rec` | 31.72 % | 33.84 % ✗ — **F-27, refuted** |
| `sys` | 29.73 % | SM 15.12 %, i.e. 30.11 % ✓ |
| `loft` | 28.42 % | *none* |
| `mass` | 28.22 % | — |
| `install` | 26.55 % | 26.5 % ✓ |
| **all eight, by moment** | **50.67 %** | **nobody** |

**The result.** MTOW **49.09 kg**, forward CG 37.23 %, aft CG **50.67 % MAC**, neutral
point 45.23 %, forward SM +8.00 %, **aft SM −5.44 %**, `closes = False`. In the two
stores-expended states the CG is aft of the neutral point.

**What closes it.** `mass` sizes four fixes and adopts a package:

| fix | MTOW | CG aft | SM aft | residual wing shift |
|---|---:|---:|---:|---:|
| F0 as the statement stands | 49.09 | 50.67 % | −5.44 % | 78 mm |
| F1 elevator + rudder servos to the wing station | 49.09 | 46.04 % | −0.81 % | 43 mm |
| F2 balance horns lengthened to 100 mm | 48.50 | 46.79 % | −1.56 % | 49 mm |
| F3 recovery pack forward to the spar carry-through | 49.09 | 44.02 % | +1.21 % | 28 mm |
| **F1 + F2 + F3 together** | **48.50** | **35.29 %** | **+9.94 %** | **0 mm** |
| F4 nose ballast at x = 0.10 m, no relocation | 51.11 | 40.23 % | +5.00 % | 0 mm (2.02 kg of lead) |

**Adopted: F1 + F2 + a 14 mm aft wing station** → MTOW 48.50 kg, CG 28.15–40.05 % MAC,
**SM aft +5.00 %, the envelope closes.** F1 is free and `dyn` already recommends it
(0.583 kg from x = 2.30 to 1.03 m, cost two pushrods). F2 is free and *saves* 0.59 kg,
because m = S_β/r and doubling the arm halves the lead. F3 is deliberately **not**
adopted: moving the canopy and mortar onto the spar frame invalidates `rec`'s bridle
hang geometry, its mortar reaction path and its pack-volume closure, and `rec` would
have to be re-run first — a discipline this audit endorses. The residual 14 mm is a
layer-1 layout change worth 2.1 % of the root chord, and it is not free either: at a
78 mm shift the tail arm falls 1.550 → 1.472 m and the neutral point with it, which is
why `mass` re-evaluates the NP inside the bisection rather than holding it fixed.

**Basis mix — how much of this has a design behind it.** 62.0 % of the empty mass is
CALCULATED, 26.6 % ESTIMATED, 9.8 % CITED, 1.5 % ALLOCATED. **8.58 kg — 28 % — is
still a layer-1 layout estimate**, of which the 3.40 kg fuselage shell is the largest
single item. On the evidence of the wing (1.35× its budget) and the empennage (1.88×),
a bottom-up fuselage is more likely to be heavy than light — and `lam` has since
built one at **6.65 kg, 1.96×**. The growth above is therefore a floor, not a ceiling.

**The one real double-count, and why it does not bite.** `flutter`'s bottom-up wing
carries 170 g of aileron servo inside the box (its `SERVO_MASS`, 85 g per semi-span);
`dyn` sizes the same servos properly at 79 g bare / 111 g installed each. Adding the
two statements as published counts them twice. It does not arise in the composed
statement **only because `lam` is present**: its ply-built wing contains no servo at
all, so the servos are carried once, under flight controls, at `dyn`'s sized mass.
Had `lam` not landed, the composed statement would have been wrong by ~0.17 kg in the
conservative direction and nobody would have known.


### 3.3 Recovery — two findings in the same four lines that pull opposite ways

`rec` reports two defects in `sd.recovery_report()` lines 819–826:

* **(a)** the safe deployment speed is computed at the *recovery* mass and then
  compared with `vn_diagram()['vs1']`, the 1 g stall at *MTOW*. Correct stall at
  22.67 kg is 11.01 m/s, not 14.75 m/s.
* **(b)** the opening shock is checked against `N_LIMIT_POS × SF_ULT`, i.e. the
  structure is allowed to reach ultimate on a load event with no factor left. An
  opening shock is a limit load.

(a) alone makes layer 2's own case **feasible** and its headline wrong. (b) alone
makes it harder by √1.5. Composed (check **C4**): V_ok = 10.91 m/s against a stall
of 11.01 m/s — **still not feasible, by 0.11 m/s.** Layer 2's *conclusion* (the
canopy must be reefed) survives; `rec` reaches the same conclusion in its own §2 on
envelope grounds. But layer 2 reaches a correct answer through an apples-to-oranges
comparison with 0.11 m/s to spare, and `rec`'s finding (a), applied on its own by a
later pass, **would have reversed a correct conclusion**. Apply (a) and (b)
together or neither.

### 3.4 Where a revision propagates into a load nobody re-ran — and where it silently does not

Two mechanisms, and the second is worse than the first.

**The inertia relief moves and nobody ran it.** `sd.W_MASS_FRAC` — inside
`spanwise_loads()` — is `pd.WING_STRUCT_MASS / MTOW`, i.e. it runs on the 5.10 kg
figure `lam` now puts at 6.89 kg for the box and 8.32 kg for the wing. A heavier wing
relieves more root bending (conservative); the same heavier wing raises MTOW, which
raises the load (non-conservative). **Nobody has run both together.** Check **D2**.
`mass` is the only module that even attempts it — it substitutes both `sd.MTOW` and
`sd.W_MASS_FRAC` for the duration of a call, leaving layer 2 unmodified — and gets an
ultimate root bending of 2,044 N·m against layer 2's 1,720 N·m, **+18.8 %**.

**The spar does not resize, and the file reports a pass anyway.** This is F-29 and it
is the more serious of the two. `sd.spar_size(M_ult, V_ult, …)` takes the largest of
three criteria; on this wing **stiffness governs**, and the stiffness branch bisects on
`tip_deflection(mid)`, which calls `spanwise_loads()` with its default `m=MTOW` — the
module-scope constant. The `M_ult` argument reaches only the strength branch. So:

| root moment fed in | A_cap returned | driver |
|---|---:|---|
| 1.00× (1,720 N·m) | 90.36 mm² | stiffness |
| **1.19× (the actual growth)** | **90.36 mm²** | stiffness |
| 1.50× | 91.18 mm² | strength |
| 2.00× | 121.57 mm² | strength |

The cap area is **invariant to load** until strength finally overtakes stiffness at
about 1.5×. `lam` computes the cap the deflection limit genuinely demands at 48.32 kg
as **107.4 mm²** — an 18.9 % shortfall — and notes the spiral converges: 1,170 g of
built cap × 1.188 adds another 220 g, i.e. one turn of the mass spiral costs 2.9 % on
top of the overrun.

The consequence for the apply pass is direct. **F-01 and F-08 both raise the mass that
`spar_size()` is supposed to respond to, and it will not respond.** The file will
re-run clean, print "stiffness" as the driver, and report the same 90.4 mm² cap for an
aeroplane 19 % heavier. F-29 must be applied **before** F-01 and F-08, not after.

---

## 4. Adjudicated upstream findings, and the fix list

Every finding below was verified against the actual source line before being
classified. Severity is by what it changes about the *aircraft*, not by how wrong
the code is. `audit_crosscheck.py` re-tests the ones that are cheap to prove
mechanically; the check ID is given where one exists.

### 4.0 Line citations re-verified, and three traps that would corrupt the apply pass

Every file/line citation in this section was re-opened and read during this audit.
**Twelve of them were wrong** in the draft this file replaces — off by between 1 and
23 lines — which matters more than it sounds, because §4.1 is written to be applied
mechanically. The table below is the corrected mapping; the fix list now uses it.

| finding | cited before | **actual** | the text actually at the corrected line |
|---|---:|---:|---|
| F-04 | `pd` 255 | **`pd` 253** | `CD_CAVITY = 0.10` |
| F-06 | `sd` 592–596 | **`sd` 594** | `cl_beta = cl_beta_dih + cl_beta_high` |
| F-07 | `sd` 562 | **`sd` 548** | `deps_da = 2 * a_w / (math.pi * AR)` |
| F-08 | `pd` 180, 321 | **`pd` 158, 323** | `WING_STRUCT_MASS = 5.10` / the `MASS_ITEMS` wing row |
| F-10 | `sd` 709, 714, 719 | **`sd` 710, 717, 722** | `Iyy = store_m * 0.09 ** 2` / `az = G0 - 0.0` / `M_drive = D * 0.04 * emerge` |
| F-12 | `sd` 823–826 | **`sd` 819–825** | `n_ult = N_LIMIT_POS * SF_ULT` … the two `vs1` comparisons |
| F-17 | `pd` 143 | **`pd` 113** | `BAY_GAP_L = 0.10` |
| F-18 | `pd` 180 | **`pd` 157** | `FUEL_MASS = 4.60` |
| F-21 | `pd` 480 | **`pd` 482** | `print("     Catapult gate is T/W >= 0.30 at launch mass.")` |
| F-23 | `sd` 690 | **`sd` 689–691** | the string spans a line break — see trap 2 |
| F-24 | `pd` 256 | **`pd` 254** | `CD_STORE_PYLON = 0.80` |
| F-28 | `pd` 112 | **`pd` 93** | `CM0_AIRFOIL = -0.09` |

Citations that were already correct and are re-confirmed: F-02 (`sd` 707), F-05
(`sd` 336, against the earlier binding at `sd` 161), F-11 (`pd` 588–593), F-13
(`sd` 510), F-14 (`pd` 342), F-15 (`sd` 353 / 431), F-16 (`sd` 672–673), F-25
(`sd` 645).

#### Trap 1 — `MASS_ITEMS` retypes three constants, so F-08 and F-18 do not reach the weight statement

This is a finding in its own right and it was not in the draft. `fischer26m_pd.py`
defines named constants and then **retypes their values as literals** inside
`MASS_ITEMS`:

| constant | defined | retyped as a bare literal in `MASS_ITEMS` |
|---|---|---|
| `WING_STRUCT_MASS = 5.10` | line 158 | line 323 `("wing structure", 5.10, …)` |
| `FUEL_MASS = 4.60` | line 157 | line 330 `("fuel (mission)", 4.60, …)` |
| `ENG_MASS = 3.00` | line 423 | line 326 `("engine + ignition", 3.00, …)` |

The consequence is specific and severe. `sd.W_MASS_FRAC` is
`pd.WING_STRUCT_MASS / MTOW`, so **F-08 applied as written — editing line 158 to
6.89 — changes the spar's inertia relief and changes nothing at all about the
weight statement, the CG envelope or MTOW**, because those read line 323. The two
would silently diverge and the file would still run clean. The same is true of
`FUEL_MASS`. **F-08 and F-18 must both replace the literal in `MASS_ITEMS` with a
reference to the constant, in the same edit**, or they make the package less
consistent than they found it. The fix list below now says so explicitly.

#### Trap 2 — F-23's string occurs twice, and one of them is correct

F-23 strikes "and spar root" from the fatigue paragraph. That phrase is at
`sd` 689–691 and is **split across a line break** (`… shoe fitting and spar` /
`root, which is a low-cycle …`), so no single-line edit and no naive
`sed s/and spar root//` will match it. Worse, the same phrase appears again at
**`sd` 853**, in the ASSUMPTIONS/requirements list —
`"fatigue coupon programme for the shoe fitting and spar root"` — where it is
**correct and must not be touched**: a coupon programme for the spar root is
exactly what layer 2 should be requiring. Edit 689–691 only.

#### Trap 3 — two of F-18's literals are not the constant

F-18 replaces six occurrences of `0.72` with a new `ETA_PROP`. `0.72` occurs at
**eight** places in `fischer26m_pd.py`. The six that are propeller efficiency are
lines 438, 465, 523, 536, 567, 576. The other two must be left alone:

* **line 317 `X_LE_ROOT = 0.72`** — the wing leading-edge station in metres. A
  global replace here moves the wing 0 mm but renames the geometry datum to a
  propeller constant, and every CG number in the file is computed from it.
* line 599, inside the `ASSUMPTIONS` prose string.

Symmetrically, F-18's `4.60` has six real sites (330, 368, 392, 404, 406, 531) plus
the definition at 157; and a naive global replace of `0.60` for anything would hit
`STORE_BURY = 0.60` at line 104, which is a *fraction*, not a mass. **The apply pass
must edit by line number, not by pattern.**

### CRITICAL

**F-01 · CONFIRMED · check B3, B3c — the composed weight statement does not close.**
*File:* `fischer26m_pd.py` `MASS_ITEMS` (lines 321–336), and the five layer-3
modules that revise it.
*Current:* five independent mass deltas, never summed.
*Fix (this one is not a one-liner, and pretending it is would be the defect):*
adopt `fischer26m_mass.py`'s composed statement as the single weight statement,
finish that module (it has no `main()`), and take one of the two closures it
prices — **move the wing box 77.8 mm aft**, or **carry 2.02 kg of ballast at
x = 0.10 m** — then re-run `sd`, `dyn`, `rec` and `install` against the new
envelope. `dyn` also offers a cheaper partial: mounting the elevator and rudder
servos at the wing station and driving through pushrods inside the boom recovers
6.1 points of MAC for two pushrods and their supports.
*Why critical:* aft static margin −0.6 % (this audit's five-module composition) to
**−5.4 %** (`mass`, which carries seven groups) against a +5 % gate. Everything downstream of the CG envelope — trim, short period, spiral,
elevator authority, the release sequence — is computed at a CG the aircraft does
not have.

**F-29 · CONFIRMED · check A10 — `spar_size()` ignores the load it is given.**
*File:* `fischer26m_sd.py` lines **360–386**, specifically the bisection at **379–384**.
*Current:*
```
    lo, hi = 5e-6, 6000e-6                # stiffness, by bisection on deflection
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if tip_deflection(mid) > DEFL_LIMIT * (B / 2):
```
`tip_deflection(A_cap_root, n_factor=N_LIMIT_POS)` calls `spanwise_loads()` with its
default `m=MTOW`, the module-scope constant. The `M_ult` and `V_ult` arguments reach
only `A_str` (strength), which does not govern.
*Replace with:* give `tip_deflection()` a mass argument and thread it through —
`def tip_deflection(A_cap_root, n_factor=N_LIMIT_POS, m=MTOW)` calling
`spanwise_loads(n_factor, m=m)`, and `spar_size(M_ult, V_ult, c_local=None,
tc=pd.TC_WING, m=MTOW)` passing `m` into the bisection. Every existing call site keeps
its behaviour; the new argument is what F-01 and F-08 will set.
*Why critical:* the cap area is **invariant to load** over the whole range that
matters. Fed 1.19× the root moment — exactly the growth findings 1 and 2 produce — it
returns an unchanged **90.36 mm²**; `lam` puts the true requirement at **107.4 mm²**,
an 18.9 % shortfall. **This defect silently disarms F-01 and F-08.** Apply it first,
before any mass change, or the package will re-run clean on an undersized spar.

**F-02 · CONFIRMED · check A3 — stale recess depth in `separation()`.**
*File:* `fischer26m_sd.py` line 707.
*Current:* `depth = 0.18                        # m the store must fall to clear the recess`
*Replace with:* `depth = pd.RECESS_DEPTH             # m, = STORE_BURY * STORE_H = 0.102`
*Why critical:* 0.18 m is the number layer 1's own store-definition comment names as
the discredited assertion the store definition replaced, retyped into the file that
imports `pd`. The emergence ramp is 1.76× too long, so local q, drag and the
nose-down moment all arrive late. Found independently by `cav` and `sys`.

**F-03 · CONFIRMED · check C5 — the alternator is never charged to the crankshaft.**
*File:* `fischer26m_pd.py` line 567 (Breguet), lines 536 and 576 (climb).
*Current:* `R = (0.72 / (c * G0)) * LD * math.log(m1 / m2) / 1000`
*Replace with:* a shaft-power split that deducts the accessory load before the
propeller gets it — the minimum honest edit is
`R = (ETA_PROP * (1 - P_ACCESSORY / P_shaft) / (c * G0)) * LD * math.log(m1/m2) / 1000`
with `P_ACCESSORY = ELEC_STEADY_W / ALT_ETA` exposed as module constants.
*Why critical:* it is a 19.7 % (`sys`) to 21 % (`prop`) cut in the published mission
radius, and it is the largest single correction to a layer-1 headline figure. The
two modules that found it independently agree to 1.8 %.

**F-04 · CONFIRMED · check C1 — the loaded drag polar is 14.5 % optimistic.**
*File:* `fischer26m_pd.py` line **253** `CD_CAVITY = 0.10`, and `drag_polar(stores=False)`
which charges nothing for four open bays.
*Replace with:* `CD_CAVITY = 0.364` (`cav` §5 build-up) and a bay-open term
`dCD0 = 0.00210` in the clean polar; `SWET_FUSE` from `loft`'s section 3.
*Why critical:* it moves the outbound cruise L/D by −14.1 % and the return leg —
which layer 1 believed was free — by −7.2 %, and both feed Breguet linearly.
*Caveat that must travel with the fix:* this replaces one estimate with another.
The ledger's "cavity C_d from CFD or tunnel" item is unchanged.

### HIGH

**F-00 · CONFIRMED · check F4 — the build gate cannot tell a finished module from a truncated one.**
*File:* the package's build/CI convention, and `build_all.py`.
*Current:* modules are validated by running them and checking the return code.
`fischer26m_lam.py`, `fischer26m_mfg.py` and `fischer26m_mass.py` each end mid-function
with no `main()`, no `selfcheck()` and no `__main__` block. All three **exit 0 and
print nothing**, so `python3 fischer26m_*.py && echo OK` passes on all thirteen files
today.
*Fix:* assert non-empty stdout (and, better, that `selfcheck()` exists and is called)
for every `fischer26m_*.py`, and fail the build otherwise.
*Why high, and why it is first in the fix list:* LAYER3-SPEC house rules 8 and 9 are
both satisfied on the letter and failed on the substance by three of eleven modules,
and the gate that is supposed to catch that cannot see it. Every other fix in this
list will be verified by re-running the package; if the gate is blind, so is the
verification.

**F-30 · CONFIRMED · check A11 — three predictions of one tip deflection, and the proof test needs one.**
*File:* `fischer26m_sd.py` — `tip_deflection()` (343) and `deflection()` (417); and
`fischer26m_flutter.py`'s FE box.
*Current:* the package predicts the same limit-load tip deflection three ways:

| source | value | what it models |
|---|---:|---|
| `sd.tip_deflection(A_cap)` | **125.0 mm** | two-cap beam, 0.25 cap-taper floor |
| `sd.deflection()` | **133.1 mm** | two-cap beam, 0.15 cap-taper floor |
| `flutter` FE box | **75.7 mm** | caps **plus skins (23 % of root EI) and webs (3 %)** |

a spread of **76 %**, all verified by direct call. Two things follow, and the second
is the finding.
*First:* the 6.4 % gap between `sd`'s own two answers is entirely **F-15** — the two
cap-taper floors — and `sd.deflection()` at 133.1 mm **exceeds layer 2's own 125.0 mm
limit by 6.4 %**. Layer 2's integration says the adopted spar misses the stiffness
criterion that sized it.
*Second, and decisive:* **`sd.tip_deflection()` = 125.0 mm is not a prediction.**
`spar_size()` bisects `A_cap` until `tip_deflection(A_cap)` equals
`DEFL_LIMIT * (B/2)` exactly. Verified: it returns the limit to −0.0 %. Quoting it as
evidence that the design meets its deflection limit is circular — it is the sizing
target read back.
*Replace with:* publish **one** predicted deflection, from the model that carries the
skins, with a stated band. `mfg` states the requirement as **R-MFG-ATP-1** and it
should be adopted verbatim: layer 2 shall publish one predicted tip deflection with a
tolerance, or the proof test records deflection rather than judging it.
*Why high:* `mfg` needs an acceptance number for the static proof test and the package
cannot supply one. An acceptance band has to be wider than the spread of the
predictions inside it, and −43 % is not a band. Until this is fixed the proof test can
only **record** deflection, which means the wing's stiffness is not actually verified
before first flight.

**F-31 · CONFIRMED — 1.26 kg of mandatory balance lead is in no weight statement.**
*File:* `fischer26m_pd.py` `MASS_ITEMS` (321–336); `fischer26m_flutter.py`'s balance
requirement; `fischer26m_lam.py` §7.
*Current:* `flutter` requires the aileron CG on the hinge line to clear its binding
control-surface flutter case. Nothing anywhere carries the mass that requirement
implies. `lam` computes it: **1.256 kg of lead in two ailerons**, 25 % of layer 1's
*entire* 5.10 kg wing budget.
*Replace with:* carry it — and then reduce it. `m = S_β / r`, so the lead is set by
the balance-horn arm: on a **100 mm** horn instead of 50 mm the same static unbalance
needs **0.59 kg**, a saving of 0.67 kg, at the cost of a horn that must clear the wing
lower surface. This is fix **F2** in `mass`'s adopted closure package and it is one of
the two free items that close the CG envelope.
*Why high:* it is a mandatory mass that no weight statement had, it sits at the hinge
line well aft of the CG, and the fix for it is simultaneously a fix for finding 1.

**F-32 · CONFIRMED — `fischer26m_mass.py` has no page generator.**
*File:* missing `gen_26m_mass_page.py`.
*Current:* eleven layer-3 modules, ten page generators. `mass` runs, self-checks and
prints a 637-line report containing the closure package the whole package now depends
on, and there is no route from it to `out/`.
*Replace with:* a `gen_26m_mass_page.py` modelled on the other ten, writing
`out/pages_fischer26m_mass.md`.
*Why high, despite being a deliverable gap rather than an engineering one:* the
package's premise is that page text is generated from the module. The single most
consequential result in the audit — the aircraft does not balance, and here is what
closes it — is currently reachable only by running an 88-second module.

**F-05 · CONFIRMED · check A1 — `MIN_PLY` bound twice; the prepreg value wins.**
*File:* `fischer26m_sd.py` line 336.
*Current:* `MIN_PLY = 0.25e-3         # m per UD ply, typical prepreg`
*Replace with:* **delete the line.** Line 161 already sets `MIN_PLY = MIN_PLY_WET`.
*Why high:* both are module-scope, the later wins, and every ply count and web gauge
in a file whose material block spends a paragraph ruling prepreg out is therefore a
*prepreg* count. Published cap: 12 plies of 0.25 mm; correct: 10 plies of 0.30 mm.
The web lands on 1.25 mm either way (buckling drives it, not gauge) but the buckling
margin goes +0.21 → +0.07. A shop given the published schedule orders the wrong
material and lays up the wrong number of plies. Found independently by `install`,
`dyn`, `flutter` and `sys` — the most-reported defect in the package.

**F-06 · CONFIRMED · checks A7, C7 — `Cl_beta` omits the fin.**
*File:* `fischer26m_sd.py` line **594** (`cl_beta = cl_beta_dih + cl_beta_high`).
*Current:* `cl_beta = cl_beta_dih + cl_beta_high`
*Replace with:* `cl_beta = cl_beta_dih + cl_beta_high + (z_v / B) * cy_beta_v`
(the fin term is −0.0286 /rad; `dyn.derivatives()` computes it as `Cl_beta_v`).
*And, in the same edit, delete the printed `|Cl_beta/Cn_beta|` verdict line.*
*Why high:* the ratio goes 1.222 → 1.680 across layer 2's own "dutch-roll prone
above 1.5" gate, and layer 1 cut the dihedral from 3° to 2° *because of that ratio*.
On the corrected number, 2° fails the same heuristic that rejected 3°. `dyn` settles
it with an eigenvalue solution — dutch roll is Level 1 everywhere, worst ζ 0.221 —
so the geometry decision survives and the *reason published for it does not*. The
fix is to correct the derivative **and stop publishing the heuristic**, because
leaving a corrected 1.68 on the page against a printed 1.5 gate creates a failure
that the dynamics show does not exist.

**F-07 · CONFIRMED · check B2 — the downwash gradient, and every static margin.**
*File:* `fischer26m_sd.py` line **548**.
*Current:* `deps_da = 2 * a_w / (math.pi * AR)`  → 0.3050
*Replace with:* `deps_da = cav.tail_downwash_gradient()[0]` → 0.3797, **or** keep the
handbook form and publish the VLM value as a stated ±25 % band on the neutral point.
*Why high:* NP 45.23 % → 43.05 % MAC, and 2.2 points off every static margin in the
package including the composed one in F-01. `dyn` and `sys` both import layer 2's
`neutral_point()` unchanged and neither has seen `cav`'s number.
*Caveat:* `cav`'s VLM tail *height* is itself ASSUMED, so this is a better estimate,
not a measurement.

**F-08 · CONFIRMED AND ADJUDICATED · checks B4, B4b, D2 — the structural mass budget.**
*File:* `fischer26m_pd.py` line **158** `WING_STRUCT_MASS = 5.10` **and line 323**,
where `MASS_ITEMS` retypes the same 5.10 as a bare literal (trap 1, §4.0); plus lines
**324** (`fuselage structure` 3.40) and **325** (`tail surfaces + booms` 1.35).
*Current:* a 9.85 kg budget across three rows, of which layer 2 checks only the *spar*
against the 5.10 kg, finds it at 32 % of it, prints "PLAUSIBLE", and never asks what
the other 68 % must contain.
*Replace with — `lam` now settles all three rows from real plies:*

| row | layer 1 | `lam`, ply-built | ratio |
|---|---:|---:|---:|
| wing structure (box) | 5.10 kg | **6.89 kg** | 1.35× |
| — wing total incl. servos + balance lead | — | **8.32 kg** | 1.63× |
| fuselage structure | 3.40 kg | **6.65 kg** | 1.96× |
| tail surfaces + booms | 1.35 kg | **2.53 kg** | 1.88× |
| **total** | **9.85 kg** | **17.50 kg** | **1.78×** |

`lam`'s wing box (6.89 kg) is **−11 %** against `flutter`'s smeared 7.71 kg for the
same box, which is the expected direction: a real sandwich schedule against a smeared
skin allowance. On tail and boom the two methods **agree at 2.53 kg**, which makes
that the most solid structural number in the audit.
*Then, in the same pass:* apply **F-29 first** or the spar will not resize; re-run
`sd.spanwise_loads()`, whose `W_MASS_FRAC` is derived from this constant (check
**D2**); and re-run the composed CG of F-01.
*Why high:* +7.65 kg is +18.8 % of MTOW on this finding alone. `lam` names 1.61 kg of
it as recoverable — 0.74 kg by replacing the 5 mm sandwich shell with a solid
minimum-gauge one (which reopens layer 1's 430 mm width closure) and 0.87 kg by
lengthening the balance horns (F-31) — and **6.04 kg as irreducible without a
redesign**. It tunes none of it away, which is the right call.
*One caution that survives:* the fuselage shell's 5 mm thickness is a **geometric**
result, not a structural one — layer 1's width closure `2*STORE_W + KEEL_W + 2*SKIN_T`
fixes it so the payload fits exactly, and the shell then shows margins of +35 and +147
on the only two loads it carries. The largest single recoverable item in the roll-up
is therefore **a layer-1 layout decision, not a laminate one**.

**F-09 · CONFIRMED · check B5 — first wing bending frequency.**
*File:* `fischer26m_sys.py` lines 1569–1577.
*Current:* `f1 = (1.875**2)/(2*pi) * sqrt(EI/(m_per_m * L**4))` with **root** EI held
over the whole semi-span and layer 1's 5.10 kg.
*Replace with:* `f1 = fischer26m_flutter.modes()[0][0]["f"]` (the FE bending-1 mode),
or state the uniform closed form as the stiff bound of a 3.9–17.1 Hz band, which is
what it is.
*Why high:* `sys` writes a real requirement off this number — "notch the rate
feedback at 15.3 Hz, or hold the roll loop below 3.1 Hz". At `flutter`'s 11.5 Hz the
notch must be **lower** and the loop separation is **worse** (2.04× rather than
1.54×). The requirement is understated, not overstated.

**F-10 · CONFIRMED · check C3 — three defects in the separation model.**
*File:* `fischer26m_sd.py` lines **710, 717, 722**.
*Current:* `Iyy = store_m * 0.09 ** 2` / `az = G0 - 0.0` / `M_drive = D * 0.04 * emerge`
*Replace with:* `Iyy = 0.0480` (`cav`'s derived value, k = 117 mm); an `az` that
carries the store's normal force `C_N_alpha = 2.02 /rad`; and a moment driven by
`Cm_alpha` with the offset decaying on emergence rather than growing with it.
*Why high:* layer 2 over-predicts angular acceleration by 1.69× for any moment, and
its stated mechanism ("drag acts above the CG") is the **opposite** of the geometry
both files define — a 60 %-buried store presents its *belly*, so the axial force
acts *below* the CG. `cav` sets the drag-line offset to exactly zero and the store
still tumbles, because the driver is the C_p of a finless bluff body at 8 % of
length against a CG at 51 %. **The tumble finding is CONFIRMED; the sensitivity
study built on the 40 mm offset should be deleted, not corrected**, and layer 2's
"measuring that offset removes the largest uncertainty in this section" is wrong —
it removes an uncertainty that does not govern.

**F-11 · CONFIRMED · check C5 — the electrical load is a print literal.**
*File:* `fischer26m_pd.py` lines **588–593**.
*Current:* `loads = [("avionics + autopilot", 75), ...]` inside `performance_report()`.
*Replace with:* module-scope constants `ELEC_LOADS`, `ELEC_STEADY_W = 161.0`,
`ELEC_SURGE_W = 294.0`, and have the report read them.
*Why high:* three modules need this number and none can import it, so all three
copied it — the exact defect the package exists to eliminate, one level up. It is
also wrong on both sides: `sys` builds 190.8 W at cruise and 281.5 W in the terminal
phase, and finds the *supply* is 224 W at cruise rpm and 157 W in descent, not a
constant 250 W. `sys`'s alternator requirement is **389 W at a 20 % margin**, and
`dyn`'s +23 W of actuation is in neither count.

**F-12 · PARTLY CONFIRMED · check C4 — the recovery deployment comparison.**
*File:* `fischer26m_sd.py` lines **819–825** (`n_ult` at 819, `v_ok` at 820, the two
`vs1` comparisons at 823–825).
*Current:* `v_ok = v_sel * math.sqrt(n_ult / CX_UNREEFED)` compared against
`vn_diagram()['vs1']`.
*Replace with, as a single edit and never separately:*
`v_ok = v_sel * math.sqrt(N_LIMIT_POS / CX_UNREEFED)` **and**
`vs_rec = math.sqrt(2 * m_rec * G0 / (pd.RHO_SL * S * CLMAX))` in place of `vs1`.
*Why partly:* `rec` reports two defects here and they pull opposite ways. Applied
together the conclusion is unchanged (10.91 vs 11.01 m/s, still not feasible) but
the margin is 0.11 m/s instead of 1.39 m/s. **Applying `rec`'s stall-speed
correction alone would reverse a correct conclusion.** Flagged for the later pass in
the strongest terms: these two lines are a single atomic fix.

**F-13 · CONFIRMED · check C9 — prepreg bearing allowable in a wet-layup file.**
*File:* `fischer26m_sd.py` line 510.
*Current:* `('OK vs ~350 MPa typical' if brg < 350e6 else 'EXCEEDS typical bearing')`
*Replace with:* a module constant `SIG_BRG_WET = 250e6` beside `SIG_C_UD`, and the
check against it.
*Why high:* `sd`'s own material block argues at length that wet layup is ~0.57×
prepreg and sets `SIG_C_UD = 340e6` on that basis, then checks bearing against an
unscaled prepreg figure 390 lines later. `install` has since **propagated** the
350 MPa one layer further, citing `sd`, so the fix must reach both files.

### MEDIUM

**F-14 · CONFIRMED · check A2 — `weights()` tests the note, not the name.**
*File:* `fischer26m_pd.py` line 342.
*Current:* `empty = sum(m for _, m, _, _ in MASS_ITEMS if not _startswith_fuel(_))`
*Replace with:* `empty = sum(m for n, m, _a, _n in MASS_ITEMS if not _startswith_fuel(n))`
*Why medium, not high:* `_` is rebound three times so the *note* is tested, nothing
is ever excluded, and the function returns 26.67 kg against a true empty of
22.07 kg (+20.8 %). But nothing in layers 1–2 calls it, and every layer-3 module
that touched it called it only to report it. It is latent — a loaded gun in the file
whose premise is that numbers are computed rather than copied. Found independently
by `prop` and `install`.

**F-15 · CONFIRMED · check A6 — two cap-taper laws for one spar.**
*File:* `fischer26m_sd.py` line 353 (`0.25 * A_cap_root`) vs line 431
(`0.15 * root["A_cap"]`).
*Current:* `spar_size()` bisects against `tip_deflection()`; `spar_report()` prints
`deflection()`.
*Replace with:* one floor. Use 0.25 in both, or expose `CAP_TAPER_FLOOR = 0.25` and
reference it twice.
*Why medium:* the adopted cap meets the 5 % deflection limit only under the first
law; under the second the same spar deflects 5.32 % and misses. `flutter` shows the
real answer is 76 mm once skins (23 % of root EI) and webs (3 %) are included, so
layer 2 is conservative — **by accident, not by design.**

**F-16 · CONFIRMED · check A8, C6 — `GJ` from a bending inertia.**
*File:* `fischer26m_sd.py` lines 672–673.
*Current:* `GJ = 0.62 * E_UD * spar["I"] * 0.35` and `e_ac = 0.15 * MAC`
*Replace with:* `GJ = fischer26m_flutter.box_props(0.0)["GJ"]` (Bredt-Batho closed
cell, 47,282 N·m² at root) and the solved shear-centre offset, 62 mm.
*Why medium:* `I = 2*A_cap*(h/2)²` knows nothing about the enclosed area of the
torsion cell, and the torsional stiffness of a two-cap spar with one web is
essentially zero until the skins close the box. V_div goes 133 → 463 m/s. **Both
clear the 1.2·V_D = 44.0 m/s gate, so nothing fails** — the fix is to stop
publishing a number that is a factor of 3.5 out.

**F-17 · CONFIRMED · check C8 — the length stack-up and the arms disagree.**
*File:* `fischer26m_pd.py` line **113** `BAY_GAP_L = 0.10` vs line **338** `STORE_ARMS`.
*Current:* `volume_closure()` budgets a 100 mm gap between the tandem store rows;
`STORE_ARMS` place them 420 mm apart with a 420 mm store, i.e. a gap of **0 mm**.
*Replace with:* either `BAY_GAP_L = 0.0`, or arms at 0.5785 / 1.0985 m.
*Why medium:* the volume check and the weight-and-balance describe two different
aircraft, and only one of them can be built. `loft` also finds `fits_width` reports
OK on a *rectangle* check applied to a rounded belly: at the recess roof line the
loft offers 205.4 mm of half-breadth and the store pair needs 210.0 mm — **FALSE by
4.6 mm a side, before any sway-pad clearance.**

**F-18 · CONFIRMED · checks A4, A5 — retyped literals in the file that forbids them.**
*File:* `fischer26m_pd.py`.
*Current:* `4.60` retyped at lines 330, 368, 392, 404, 406, 531 with
`FUEL_MASS = 4.60` at line **157** described in its own comment as "referenced
everywhere, defined once"; `0.72` at lines 438, 465, 523, 536, 567, 576 with no
constant anywhere.
*Replace with:* `pd.FUEL_MASS` at all six sites; add `ETA_PROP = 0.72` beside
`ENG_BSFC` and reference it at all six.
*Why medium:* nothing is numerically wrong today. Both are exactly the defect house
rule 2 exists to prevent, in the file that states the rule, and `loft` had to copy
`0.72` to do its endurance sweep because there is no symbol to import.

**F-19 · CONFIRMED — layer 2 prints its derivatives and discards them.**
*File:* `fischer26m_sd.py` `stability_report()` and `control_report()`.
*Current:* `Cn_beta`, `Cl_beta`, `a_v`, `Cm_de`, `Cl_da`, `Cl_p` are computed,
formatted into `print()` and lost. `neutral_point()` returns its six values, which
is precisely why downstream modules can import *that* and not *these*.
*Replace with:* have both report functions return a dict, as `neutral_point()`
already does.
*Why medium:* `dyn` re-typed six expressions to proceed and marked every one at its
definition; `cav` re-typed `tau = 0.55` and said so. The defect is structural, not
numeric, and it is the mechanism by which most of §2.1 became possible.

**F-20 · CONFIRMED — layer 1 has no actuation mass or power at all.**
*File:* `fischer26m_pd.py` `MASS_ITEMS` (321–336) and the `ELECTRICAL` block (588–593).
*Current:* no servo, linkage or actuator line anywhere. The nearest items are
"avionics + autopilot 0.95 kg" and "wing structure (spar, skins, ribs, ailerons)".
*Replace with:* `dyn`'s four servo lines (0.805 kg installed) and its +23 W average
/ 96 W hardover, **reconciled with `sys`'s independent servo model first** — the two
have never been added together.
*Why medium in isolation and critical in composition:* alone it is +0.805 kg. It is
the single largest contributor to F-01 because 0.583 kg of it sits at x = 2.30 m.
If the 0.95 kg avionics line silently contains it, that leaves 0.14 kg for a flight
computer, GNSS, air data and the entire loom, which is not credible.

**F-21 · CONFIRMED — the catapult T/W gate does not close, and may be the wrong gate.**
*File:* `fischer26m_pd.py` line 445 (`* 0.65` figure of merit) and line **482**
("Catapult gate is T/W >= 0.30 at launch mass").
*Current:* an actuator-disc static thrust degraded by a figure of merit of 0.65,
printed against a stated gate of 0.30, with the table showing 0.31–0.32 for the
larger diameters.
*Replace with:* `prop`'s BEMT figure — 83.9 N at the 17.70 m/s launch equilibrium,
**T/W 0.210, a 30 % shortfall** — and, per `prop`'s R-PROP-3, replace the static
T/W gate with a climb-gradient gate: ≥ 0.08 at release at MTOW on a 35 °C day
(this propeller gives 0.141 standard day, unchecked hot-and-high).
*Why medium:* `prop`'s reading is that the gate is the wrong criterion for a
catapult launch — the aircraft is already flying at 1.2 V_s — and that reading is
sound. But **layer 1 states the gate and publishes it as a pass, and on its own
criterion it is not one.** Note also that `prop`'s 0.141 gradient was computed at
40.67 kg; at F-01's composed 48–50 kg it must be re-run.

**F-22 · PARTLY CONFIRMED — the partial-load BSFC.**
*File:* `fischer26m_pd.py` line 425 `ENG_BSFC_PARTIAL = 0.46`.
*Current:* commented "ASSUMED at ~50% load".
*`prop`'s finding:* the cruise point is not at 50 % load — at 3,000 m the engine can
make 1,982 W and the propeller plus accessories want 1,599 W, which is 82 % — and a
Willans line anchored on the manufacturer's published 0.340 gives **0.369 kg/kWh**.
*Why partly, and why NOT to patch it:* layer 1 already labels this ASSUMED and the
ledger already lists the dyno map as outstanding item 3. `prop`'s 0.369 is a model
output resting on an assumed fmep of 1.00 bar and an assumed placement of the
published 0.340 at the rated point — `prop` says both plainly. Replacing an honest
assumption with a modelled number of the same epistemic status is not an
improvement. **Fix: correct the comment (the load fraction is 82 %, not ~50 %), keep
0.46 as the conservative published value, and publish the radius as a band.**

### LOW

**F-23 · CONFIRMED — `sd.aeroelastic_report()` mis-describes the catapult cycle.**
*File:* `fischer26m_sd.py` lines **689–691**. "the catapult delivers one 5.9 g-class cycle
per sortie into the same shoe fitting **and spar root**". The catapult accelerates
along the flight path: it is a longitudinal inertia case for the shoe, the backing
frame and the fuselage, not wing-root bending. The wing's launch cycle is the exit
rotation, at 1.44 g not 5.95 g. `flutter` §10 counts it correctly. *Fix: strike
"and spar root".*

**F-24 · CONFIRMED — `pd.CD_STORE_PYLON = 0.80`.** `cav`'s build-up for a folded
quadrotor with a rounded cap and blunt base gives C_D 0.43, so 0.80 is 1.86×
conservative. In layer 1 it only makes the *pylon comparison* look worse than it is;
in `sd.separation()` the same 0.80 overstates the drag separation directly.
*Fix: 0.43, cited to `cav` §2, in both places.*

**F-25 · CONFIRMED — hardcoded aileron span fraction.** `fischer26m_sd.py` line 645
uses `y1 = 0.62 * B / 2` where `pd.FRAC_AILERON_B = 0.38` gives exactly
1 − 0.38 = 0.62. They agree today and diverge silently the moment layer 1's aileron
changes. `gen_26m_sd_page.py` line 59 has the same shape, typing the high-wing
`Cl_beta` term as −0.0344 where the module computes −0.0006 × 57.3 = −0.03438.
*Fix: `y1 = (1 - pd.FRAC_AILERON_B) * B / 2`, and interpolate the page value.*

**F-26 · CONFIRMED · check D1b — the two model page generators do not run.**
*Files:* `gen_26m_pd_page.py` line ~248, `gen_26m_sd_page.py` line ~217.
*Current:* `OUT` resolves to `.../work/../../out/pages_fischer26m_*.md`.
*Replace with:* a plain `out/` beside the sources, as all ten layer-3 generators do.
*Why it matters more than its severity suggests:* these are the two files the spec
names as the models to copy, and `pages_fischer26m_pd.md` / `pages_fischer26m_sd.md`
at the tree root are now stale artefacts that cannot be regenerated.

**F-27 · REFUTED AS STATED · check B3b — `rec`'s aft-CG shift.**
*File:* `fischer26m_rec.py`, §7 "CG RECHECK".
*Claim:* "the delta moves the aft CG limit +3.38 % MAC", to 33.84 %.
*Verified:* `rec` adds +1.320 kg at 1.193 m while still crediting layer 1's 2.050 kg
allowance at 1.320 m. Layer 1's allowance is *replaced* by the designed system, not
supplemented by it, so 0.260 kg·m of moment is double-counted. The correct shift is
**+2.68 points, to 31.73 % MAC**. `rec`'s mass (+1.320 kg) and its direction are
right; its magnitude is overstated by 2.1 points of MAC. *No fix to layers 1–2; the
correction belongs in `rec` and in `mass`'s composed statement, which already
handles it by moment.*

**F-28 · CONFIRMED, NO CHANGE — `pd.CM0_AIRFOIL = -0.09`.** `cav`'s thin-airfoil
camber integrals over the actual NACA 4415 mean line give −0.1062. Thickness and the
boundary layer both unload the aft camber, so a *measured* value smaller in
magnitude than thin-airfoil theory is the expected direction. Layer 1's wind-tunnel
value stands. Recorded so it is not re-discovered as a defect.

### 4.1 The fix list, in application order

Apply top to bottom. Everything above the rule is a one- or two-line edit that can
be made and verified in one pass; everything below it needs a module finished first.
**Re-run `audit_crosscheck.py` after each block** — a check that flips from FAIL to
PASS is the fix landing, and a check that flips the other way is the fix breaking
something else.

| # | file | line (**verified**) | severity | verdict | the edit |
|---|---|---:|---|---|---|
| **F-00** | `build_all.py` / CI | — | **HIGH** | CONFIRMED | **do this first:** gate on non-empty stdout and on `selfcheck()` being *called*, not on returncode — three modules exited 0 while truncated, and two carried an unexecuted self-check (check **F4**) |
| **F-29** | `fischer26m_sd.py` | **343, 360, 379–384** | **CRITICAL** | CONFIRMED | **do this before any mass change:** thread a mass argument through `tip_deflection()` and `spar_size()` so the stiffness bisection sees the load it is given. Today `A_cap` is invariant to `M_ult` (check **A10**) |
| F-02 | `fischer26m_sd.py` | **707** | CRITICAL | CONFIRMED | `depth = 0.18` → `depth = pd.RECESS_DEPTH` |
| F-05 | `fischer26m_sd.py` | **336** | HIGH | CONFIRMED | delete the line (line **161** already binds `MIN_PLY = MIN_PLY_WET`) |
| F-14 | `fischer26m_pd.py` | **342** | MEDIUM | CONFIRMED | `for _, m, _, _` → `for n, m, _a, _n`; test `n`, not `_` |
| F-13 | `fischer26m_sd.py` | **510** | HIGH | CONFIRMED | `350e6` → new constant `SIG_BRG_WET = 250e6`; **also patch `install`**, which propagated it |
| F-23 | `fischer26m_sd.py` | **689–691** | LOW | CONFIRMED | strike "and spar root" — ⚠ **trap 2**: phrase spans a line break and recurs *correctly* at line **853** |
| F-25 | `fischer26m_sd.py` | **645** | LOW | CONFIRMED | `0.62 * B/2` → `(1 - pd.FRAC_AILERON_B) * B/2` |
| F-26 | `gen_26m_{pd,sd}_page.py` | ~248 / ~217 | LOW | CONFIRMED | `../../out/` → `out/` |
| **F-32** | *(new file)* `gen_26m_mass_page.py` | — | HIGH | CONFIRMED | write it — `mass` is the only module with no page generator |
| F-17 | `fischer26m_pd.py` | **113** | MEDIUM | CONFIRMED | `BAY_GAP_L = 0.10` → `0.0` (or move `STORE_ARMS`, line 338) |
| F-18 | `fischer26m_pd.py` | **157** + 6 sites; new `ETA_PROP` + 6 sites | MEDIUM | CONFIRMED | `4.60` → `FUEL_MASS` at **330, 368, 392, 404, 406, 531**; add `ETA_PROP = 0.72`, use at **438, 465, 523, 536, 567, 576**. ⚠ **traps 1 and 3**: line **330** is in `MASS_ITEMS` and must be included; **317** (`X_LE_ROOT`) and **599** (prose) must **not** be touched |
| F-11 | `fischer26m_pd.py` | **588–593** | HIGH | CONFIRMED | promote the load list to module scope as `ELEC_LOADS`, `ELEC_STEADY_W`, `ELEC_SURGE_W` |
| F-19 | `fischer26m_sd.py` | 570–650 | MEDIUM | CONFIRMED | return a dict from `stability_report()` and `control_report()` |
| F-24 | `fischer26m_pd.py` | **254** | LOW | CONFIRMED | `CD_STORE_PYLON = 0.80` → `0.43` (cited to `cav` §2) |
| F-16 | `fischer26m_sd.py` | **672–673** | MEDIUM | CONFIRMED | `GJ` from Bredt-Batho (47,282 N·m²); `e_ac` 77 → 62 mm |
| F-06 | `fischer26m_sd.py` | **594** | HIGH | CONFIRMED | add `+ (z_v / B) * cy_beta_v`; **and delete the printed `\|Cl_β/Cn_β\|` verdict** |
| F-12 | `fischer26m_sd.py` | **819–825** | HIGH | PARTLY | **atomic**: limit-load `n` (819–820) **and** recovery-mass stall (823–825), together or neither |
| F-15 | `fischer26m_sd.py` | **353 / 431** | MEDIUM | CONFIRMED | one cap-taper floor as `CAP_TAPER_FLOOR = 0.25` — **prerequisite for F-30** |
| **F-30** | `fischer26m_sd.py` | **343, 417** | HIGH | CONFIRMED | publish **one** predicted tip deflection, from a model that carries the skins, with a tolerance; adopt `mfg`'s **R-MFG-ATP-1**. Note `tip_deflection()` returns the *limit* by construction and is not a prediction |
| F-03 | `fischer26m_pd.py` | **536, 567, 576** | CRITICAL | CONFIRMED | deduct `P_ACCESSORY = ELEC_STEADY_W / ALT_ETA` from shaft power |
| F-04 | `fischer26m_pd.py` | **253** + `drag_polar()` | CRITICAL | CONFIRMED | `CD_CAVITY = 0.10` → `0.364`; charge `dCD0 = 0.00210` for four open bays in the clean polar |
| F-07 | `fischer26m_sd.py` | **548** | HIGH | CONFIRMED | `deps_da` 0.3050 → 0.3797, **or** publish it as a stated ±25 % band on the NP |
| F-10 | `fischer26m_sd.py` | **710, 717, 722** | HIGH | CONFIRMED | `Iyy` → 0.0480; normal force in `az`; `Cm_alpha`-driven moment; **delete the 40 mm offset sensitivity study** |
| F-22 | `fischer26m_pd.py` | **425** | MEDIUM | PARTLY | **comment only** — load fraction is 82 %, not ~50 %; keep 0.46, publish a band |
| F-21 | `fischer26m_pd.py` | **445, 482** | MEDIUM | CONFIRMED | BEMT static thrust; replace the static T/W gate with a climb-gradient gate ≥ 0.08 |
| F-09 | `fischer26m_sys.py` | 1569–1577 | HIGH | CONFIRMED | take `f1` from `flutter.modes()` (11.5 Hz); re-issue the notch **lower** |
| — | | | | | *— rule: below here, the mass statement changes; F-29 must already be applied —* |
| F-08 | `fischer26m_pd.py` | **158 and 323**; also 324, 325 | HIGH | ADJUDICATED | wing 5.10 → **6.89** (box) / 8.32 (total), fuselage 3.40 → **6.65**, tail 1.35 → **2.53**; total 9.85 → **17.50 kg**. ⚠ **trap 1**: editing 158 alone moves only `sd.W_MASS_FRAC` |
| **F-31** | `fischer26m_pd.py` | `MASS_ITEMS` | HIGH | CONFIRMED | carry the **1.26 kg** aileron balance lead, then reduce it to **0.59 kg** on a 100 mm horn (= closure fix F2) |
| F-20 | `fischer26m_pd.py` | `MASS_ITEMS` (321–336) | MEDIUM | CONFIRMED | add actuation (0.805 kg) at `dyn`'s sized mass; ⚠ `flutter`'s wing carries 170 g of the same servos — do not double-count |
| F-01 | `fischer26m_pd.py` | `MASS_ITEMS` (321–336) | CRITICAL | CONFIRMED | adopt `mass`'s composed statement **and its closure package**: servos to the wing station + 100 mm balance horns + **14 mm** aft wing station → MTOW 48.50 kg, SM aft +5.00 %, envelope closes |
| F-27 | `fischer26m_rec.py` | §7 | LOW | **REFUTED** | do **not** apply as stated: the correct combined shift is to **31.72 %**, not 33.84 % |
| F-28 | `fischer26m_pd.py` | **93** | — | NO CHANGE | `CM0_AIRFOIL = -0.09` stands; cross-check succeeded, recorded so it is not re-found |

---

## 5. What nobody checked

### 5.1 Where two modules each assume the other handles it

1. **The mass statement itself.** Eight modules revised it; none owned it. `mass` was
   written to own it and now does — *this was finding 1, and it is the one item in this
   list that has since been closed.* It took the eleventh module to notice, and the
   reason no earlier module could is in §3.2: adding published CG shifts is itself an
   error, so every module that checked its own delta got a plausible answer.
2. **Actuation, still unreconciled.** `dyn` sizes servos at 0.805 kg and +23 W average;
   `sys` sizes a servo load from its own duty model and hinge coefficients and never
   sees `dyn`'s; `flutter` carries 170 g of aileron servo *inside its wing box*. `mass`
   resolves the **mass** overlap (§3.2) because `lam`'s wing carries no servo. The
   **power** overlap is untouched: `dyn`'s +23 W is in nobody's electrical budget, and
   both modules write requirements against the same alternator. F-11 and F-20.
3. **The tail boom.** `loft` shows one is *mandatory* — the tail quarter-chord lands at
   x = 2.399 m against `L_FUSE` = 2.30 m — assumes 80 mm diameter and says "no layer
   sizes the boom". `flutter` models a boom with its own assumed OD and wall to get its
   **binding** flutter case. `lam` now lays one up as a real stack (8-ply tube, 2.37 mm
   wall, 973 g) and agrees with `flutter` on tail+boom total. **Three booms, two now
   reconciled by mass, and the drag build-up still has no boom component at all** —
   `loft` adds 0.1174 m² of wetted area that layer 1 does not carry.
4. **Inertias.** `cav`, `dyn` and `sys` each invented a vertical spread for layer 1's
   mass items, because layer 1 gives x only. Three assumed z-columns exist and Iyy
   differs by 42 % between `dyn` and `sys`. Every rate response in the package rests on
   whichever one the reader picked up. **`mass` now publishes per-item arms but still
   not z**, so this is *not* closed.
5. **The store's mass properties.** `sd` assumes a 90 mm radius of gyration and a 40 mm
   drag-line offset; `cav` derives 117 mm and 54 mm from an assumed internal breakdown.
   Both are assumptions dressed differently. Ledger item 1 ("measure a real store") is
   unmoved and is still the cheapest test on the list.
6. **Wet-layup bearing.** `rec` scales it to 250 MPa; `install` assumes 350 MPa citing
   `sd`; `sd` has 350 MPa unscaled. `lam` now *derives* it with knockdowns, so the
   correct value is in the package twice and the wrong one twice. F-13 must reach both
   `sd` and `install`.
7. **The proof-test acceptance number.** `mfg` writes the ATP and needs one predicted
   tip deflection; `sd` publishes two that disagree by 6.4 % and `flutter` a third that
   is 43 % lower. **Each assumed the other owned the number.** F-30.

### 5.2 Requirements stated by one module with no owner

Reproduced mechanically by check **D3**. The ones with real consequences:

* **Fire.** `install`: "there is no firewall fire test, no fire detection and no
  extinguishing in this design, and the bay contains a 700 °C pipe and 5.7 litres of
  kerosene." Nothing anywhere addresses it, and it is not a row in the ledger. `lam`
  sizes a firewall *stack*; nobody tests it.
* **Vibration qualification** of the avionics tray, camera mount and the two rotating
  masts, against a *measured* engine spectrum. `install` states it; `sys` sizes the
  avionics to no vibration environment at all.
* **EW payload specification.** Layer 1 names a "133 W dorsal jammer surge" as a
  literal in a print statement. `sys` assumes 130 W at 50 % duty and says plainly there
  is no specification anywhere. That assumed duty is 65 W of the 282 W terminal load
  that drives the entire alternator finding.
* **Skin buckling between ribs.** `loft`: "not sized in any layer, and it is what
  actually sets rib pitch." `lam` now sizes the panels and checks face wrinkling —
  **but against `loft`'s assumed 208 mm rib pitch**, so the circularity is unbroken.
* **The reefed drag-area curve for a cross canopy**, which `rec` states has no
  published source and is its largest single geometric assumption.
* **Hot-and-high launch.** `prop` computes a climb gradient of 0.141 at release on a
  standard day at 40.67 kg and says the hot-and-high case is unchecked. At `mass`'s
  48.50 kg it must be re-run — and `lam` adds that catapult energy goes 6.4 → 9.0 kJ
  (+41 %) at an exit speed of 19.3 m/s, **against a launcher `sd` sized for 17.7 m/s**.
  Nobody owns either.
* **The 430 mm width closure.** `lam` shows the 5 mm fuselage shell exists to make the
  payload fit, not to carry load, and that 0.74 kg is recoverable by reopening it.
  Reopening it is a layer-1 geometry decision with no owner.

### 5.3 Double-counted masses

* **Resolved, and it was real.** `flutter`'s bottom-up wing carries 170 g of aileron
  servo (85 g per semi-span); `dyn` sizes the same servos at 111 g installed each.
  Adding the two statements as published double-counts them. It does not bite **only
  because `lam` landed** and its ply-built wing contains no servo, so the composed
  statement carries them once at `dyn`'s mass. Had `lam` not arrived, the composed
  statement would have been wrong and nobody would have known. Any later pass that
  reverts to `flutter`'s wing mass reintroduces it.
* **Layer 1's `avionics + autopilot` 0.95 kg** is carved up twice: `sys` assumes
  0.15 kg of it is wiring and replaces that with a computed 0.540 kg harness; `dyn`
  argues the line cannot silently contain 0.805 kg of servos. Both are right, and the
  residual — what is actually left for the flight computer, GNSS and air data — has
  still never been stated.
* **`flutter`'s "tail + boom" and `loft`'s tail boom** describe the same physical part
  with different assumed sections. `lam` now lays it up properly and `mass` carries
  `lam`'s boom with `flutter`'s tail boxes — a split `mass` documents explicitly. That
  is a defensible composition, but it is a *mixture*, and it should be replaced by one
  method when `lam` integrates the empennage boxes it already sizes.
* **Not a double count, and worth saying so:** `rec`'s +1.32 kg and `flutter`'s tail
  overrun are independent items at similar arms, and `mass` composes them by moment
  correctly.


## 6. Completeness assessment

Same convention as `26M-COMPLETION-STATUS.md`: fraction of the engineering effort to a
first flight article, weighted by effort, deliberately conservative, and an item counts
as complete only if a competent outside engineer could act on it without asking a
question. Three things hold these numbers *down* against what the individual modules
would claim for themselves:

1. a discipline whose result rests on the layer-1 mass statement cannot be more
   complete than that statement — and finding 1 says it does not close, though it now
   has a sized package that does;
2. a module that computed the right answer through a wrong comparison (F-12) has not
   closed its row, it has been lucky;
3. **F-29** means several structural results were computed by a function that could not
   respond to the load it was given, so they must be re-run before they can be counted.

| Discipline | Was | **Now** | Justification |
|---|---:|---:|---|
| Configuration & geometry | 85 % | **90 %** | `loft` delivers a real lofted body, station offsets, a 3-view, an inboard profile, OBJ and DXF. Held back by two live geometry contradictions in layer 1 — the bay length stack-up (F-17) and a width check that is FALSE by 4.6 mm a side on a rounded belly — and by an overall length of 2.767 m against a frozen 2.30 m. |
| Volume & packaging | 70 % | **80 %** | Item-by-item clash check against real bounding boxes, usable volume by station. Not higher: the arrangement proves *a* credible layout exists, not that this one is buildable, and the re-loft at the wider `W_FUSE` the bay actually needs has not been done. `lam` has since shown the 5 mm shell that closes the width is a geometric artefact carrying margins of +35 and +147 — reopening it is now a live trade. |
| Aerodynamics | 75 % | **80 %** | Component build-up now has a VLM behind the downwash, a derived cavity C_d, a real wetted area and a momentum-method cooling drag. Not higher because the three do not compose to what any of them published (§3.1) and the loaded polar is 14.5 % worse than the figure everything downstream still uses. Cavity C_d remains an estimate; the tunnel item is unmoved. |
| Mass properties | 80 % | **70 %** | **Still below where it started, and no longer for want of a module.** `mass` now composes one statement from eight modules, takes the moment once, shows the envelope does **not** close (aft SM −5.44 %), sizes four fixes and adopts a package that closes it at +5.00 % — and publishes a basis mix. That is a real discipline where there was an unowned sum. It is not 80 % because **the package is priced, not applied**; because **28 % of the empty mass is still a layer-1 estimate**, including the 3.40 kg fuselage shell that `lam` independently builds at 6.65 kg; because no part has been weighed; and because the closure needs a 14 mm layer-1 wing move that `loft` says interacts with two of its own fixes. |
| Propulsion | 60 % | **75 %** | `prop` delivers a BEMT propeller design, a design-point trade, a Willans-line part-load BSFC and an honest 174–364 km radius band. `install` delivers mount, isolators, cooling duct, exhaust, fuel system and the fire gap. Not higher: no dyno, no prop map, no measured CHT, and the catapult T/W gate does not close on layer 1's own criterion (F-21). `mass` has since re-based the radius at the real MTOW (233 km). |
| Flight envelope | 85 % | **85 %** | Unchanged, and correctly so — nothing in layer 3 moved the V-n. It **will** move when F-01 is applied: at 48.50 kg the gust increment falls and the wing loading rises 20.7 %, and `lam` notes catapult energy goes 6.4 → 9.0 kJ (+41 %) at an exit speed the launcher in `sd` is not sized for. The envelope must be re-issued, and that work is not started. |
| Structures | 65 % | **78 %** | `lam` closes the row the ledger listed as missing: classical lamination theory, allowables with knockdowns, first- and last-ply failure, ply drops, bonded and bolted joints, face wrinkling, a coupon count — and a ply-built mass for all three primary rows. `flutter` adds the modal model, shear centres, a real GJ and fatigue counting. Held below 80 by three live defects: **F-29** (the spar is invariant to the load it is given, so it has never been sized for the real aircraft), **F-30** (three predictions of one tip deflection, so the proof test has no acceptance number), and F-15. No supplier B-basis allowables and no fatigue test. |
| Stability & control | 75 % | **85 %** | `dyn` closes the row the ledger listed as missing: dynamic modes across 15 conditions with a real eigensolver, hinge moments, servo sizing, an honest Level 2 short period and a **divergent spiral** (T₂ 13.1 s) no other module has a row for. Not higher because every number in it is computed at a CG the composed aircraft does not have — and now that `mass` supplies the CG that closes, re-running `dyn` against it is a known, bounded job that nobody has done. |
| Aeroelasticity | 15 % | **55 %** | `flutter` computes what layer 2 declined to: 16 flutter cases, V_g sweeps, divergence, control reversal, and the finding that the *binding* case is not the wing but an unbalanced control surface on a flexible boom. Not higher because it is a modal model on **estimated** mass and stiffness, and layer 2's own requirement — a GVT — is exactly what it cannot substitute for. `lam` has since supplied the balance mass that requirement implies (F-31), which is progress on the *consequence*, not on the model. |
| Store separation | 55 % | **70 %** | `cav` replaces a 3-DOF cavity guess with a 6-DOF release from a computed bay flow field, a VLM carrier field, cavity acoustics with Rossiter tones, salvo interference and an ejector design. It also demolishes the mechanism layer 2 published (F-10). Not higher: still no CFD, no tunnel drop, and the store's mass properties are still assumed. |
| Recovery | 45 % | **70 %** | `rec` designs the reefing layer 2 could only require: schedule, cutters, mortar, bridle, pickups into a real frame, airbag stroke, FMEA. Held down by F-12 — its headline correction, applied alone, would have reversed a correct conclusion — by a reefed drag-area curve with no published source for this canopy, and by F-27, where its own CG shift is overstated by double-counted moment. |
| Vehicle systems | *(new row)* | **65 %** | `sys` delivers electrical load by phase, battery and bus architecture, harness by gauge, two link budgets, FMECA and a fault tree. It found the alternator is 1.6× short. Not higher: the EW payload it sizes against does not exist as a specification, and its inertias and wing frequency are both superseded by `dyn` and `flutter` (F-09). |
| Manufacturing data | 2 % | **45 %** | **The row that moves furthest.** `mfg` now runs and delivers 2,997 lines: a drawing tree with zones mapped to the analysis files that own each number, GD&T callouts, tolerance stack-ups for the bay, shoe, ejector and hinge freeplay, a BOM with material costs, tooling and oven sizing with spring-in, an operations list with a learning curve, inspection, and an ATP with acceptance numbers. That is the first real manufacturing content in the package. Held to 45 % because there are **no drawing sheets** — a tree and callouts are not drawings; because the allowables it inspects to have no supplier B-basis data behind them; and because **its own proof-test acceptance number is blocked on F-30**, which it found and cannot fix from inside. |
| **Whole package** | **~62 %** | **~72 %** | Eleven modules of real analysis, all thirteen files running and deterministic, and two aircraft-level findings — the weight statement does not close, and the spar cannot respond to the load — one of which now has a sized closure. The honest reading: the package knows a great deal more about an aircraft that has been shown not to balance, and it now also knows what would make it balance. |

### What would move the number most

1. **Apply F-29 first.** It is a small edit, it is a prerequisite for two of the three
   biggest fixes, and until it lands every structural result computed at the new mass
   is meaningless. Nothing else in this list is safe to do before it.
2. **Apply F-01 with `mass`'s closure package** — servos to the wing station, 100 mm
   balance horns, 14 mm aft wing station — then re-run `sd`, `dyn`, `rec`, `install`
   and the V-n envelope against 48.50 kg. This is the aircraft-level change.
3. **Apply F-02 through F-28**, one- and two-line edits with quantified consequences,
   respecting the three traps in §4.0, re-running `audit_crosscheck.py` after each
   block.
4. **Write `gen_26m_mass_page.py`** (F-32) and settle F-30 so the proof test has an
   acceptance number — the two cheapest items with real consequences.
5. Then the tests the ledger already lists — a store, a prop map, a dyno, a GVT — none
   of which this audit moves, and three of which are now *more* clearly the binding
   constraint than they were.


## 7. Reproducing this

```
cd /home/claude/work
python3 audit_crosscheck.py
```

**49 named checks in six groups.** **PASS means the two sides agree**, i.e. there is
no contradiction or it has since been fixed; **FAIL means the contradiction is live in
the code as it stands.** At the time of writing: 49 run, **34 FAIL**, 15 PASS. The
script imports the real modules and calls their own functions; no number in it is
retyped from a printed report. It modifies nothing.

| group | what it tests | result |
|---|---|---|
| **A** | defects internal to layers 1–2 | 10 checks, all FAIL |
| **B** | layer-3 modules against each other and against layers 1–2 | 8 checks, all FAIL |
| **C** | do the independent revisions compose? | 9 checks, 8 FAIL |
| **D** | what depends on what is missing | 4 checks, all FAIL |
| **E** | determinism — every module run twice in-process | **13 checks, all PASS** |
| **F** | traps that would corrupt a mechanical apply pass | 5 checks, 4 FAIL |

Two checks are the ones to watch during the apply pass:

* **A10** is the regression test for F-29. It must flip to PASS *before* F-01 or F-08
  is applied. If it is still FAIL when the mass changes, the spar has silently not
  resized and the package will report a clean pass on an undersized cap.
* **F1** and **F3** must be re-run after every edit to `fischer26m_pd.py`. They are the
  two that would let a wrong apply pass look clean — F1 because editing a constant
  without its retyped twin changes nothing the weight statement can see, F3 because a
  pattern-based replace of `0.72` would rename the wing leading-edge datum.

**F4 passes today and did not when this audit began** — `lam`, `mfg` and `mass` were
each truncated, exited 0 and printed nothing. Keep the check: it is the only thing in
the package that can tell a finished module from a truncated one, which is F-00.

Runtime is dominated by the determinism group, which runs every module's `main()`
twice — about 6 minutes end to end, of which `mass` alone is ~3 minutes. Groups A–D
and F together take under 3 minutes.
