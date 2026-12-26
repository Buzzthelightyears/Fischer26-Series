<a id="fischer26m-mfg"></a>
<!-- page: /chapters/fischer26m-production-package.html | slug: fischer26m-production-package -->

```yaml
id: "F.M-MFG"
title: Fischer 26-M — Production Package
cluster: FISCHER26
source: /chapters/fischer26m-production-package.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.M-CAV", "F.M-FLUT", "F.M-INST", "F.M-DYN", "F.M-SYS", "F.M-LAM", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Production Package

*Source page:* `/chapters/fischer26m-production-package.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-MFG

*Summary:* A numbered drawing tree of 46 drawings, geometric tolerances computed from the physics that motivates each one, 7 tolerance stack-ups run worst-case and RSS, a tool list of 20 items sized off the loft, an indented BOM of 52 lines, a 48-operation assembly sequence, an inspection plan keyed to 116 key characteristics, and an acceptance test procedure with a pass/fail number on every line. Computed by `fischer26m_mfg.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M can be built, for **378 labour hours** on the first unit and **$158,102 / $93,329 / $78,046** a copy at 1 / 10 / 100 aircraft — but **three interfaces do not close as drawn**. The store bay is short 4.6 mm a side before a single tolerance is applied and 14.0 mm with the build stack on it. The ejector's two-spring design needs a **0.44% spring force match**, against ±3% for a sorted pair. The wing proof test, which had **no deflection acceptance criterion at all**, now has one: 73.2 mm predicted, 62–89 mm on the first article and ±8% thereafter, so **G-11 judges stiffness instead of recording it**. None of that is expensive: the whole producibility bill is **$25,233 of non-recurring money**, 42% of the tooling programme. The real cost lever is not the shop at all — bought-in equipment is **79% of the 100-off unit cost and the engine alone is 36%**.

### 1. What this layer is, and what it borrows

This is the manufacturing definition: the content a drawing sheet must carry, not the sheet. Every tolerance in it is **derived** from an allowance another module computed, and the chain — physical allowance → allowable error → tolerance — is printed at each step so it can be argued with.

Laminates are not this module's. `fischer26m_lam` owns the ply schedules, the allowables and the joint detail rules; this file **imported all 20 quantities it needs from it**, and section 0 of the listing is the ledger of which is which. Ply schedules are not written here and never should be.

| Borrowed from | What |
|---|---|
| `pd` / `sd` | MTOW 52.22 kg, CG envelope 26.2%–37.4% MAC, limit load 4.72 g, the spar, V-n |
| `loft` | the lines, the frame and rib pitch, the bay breadth measurement, the drawing files already in `out/` |
| `cav` | the ejector-foot position allowance, ±1.92 mm at the 20 °/s store pitch-rate budget |
| `flutter` | the free-play limit (0.13° surfaces, 0.26° rudder), the mass-balance requirement, the flight-flutter build-up |
| `install` | the 60 K post-cure requirement, the CHT limit 200 °C, the firewall bolt |
| `dyn` | servo classes and the commanded surface throws |
| `sys` | the 320 W alternator requirement, the harness, squib no-fire/all-fire |
| `lam` | fibre volume 0.45, ply thicknesses, areal weights, cure shrinkage |

### 2. The drawing tree — a number that carries its own place

46 drawings under one top assembly, numbered `26M-ZZ-Lnnn`. The zone code `ZZ` **mirrors the analysis module that sizes the zone**, so any drawing traces to the file that owns its numbers; that is the whole justification, and it is why a non-conformance can be dispositioned against a module that can be re-run with the as-built value.

The class digit `L` is **not tree depth**, and writing the scheme the obvious way got that wrong first. An installation is not "deeper" than a sub-assembly — it is a different kind of document, and `26M-40-4010 POWERPLANT INSTALLATION` legitimately owns `26M-40-2010 ENGINE MOUNT ASSEMBLY` two classes above it. Depth lives in the parent link and only there. `selfcheck()` asserts the rules the class digit does carry: one top assembly, detail parts are leaves, installations are owned by the top or by a major assembly, no tool in the aircraft tree.

116 distinct key characteristics are declared across the tree, and **every one has an inspection method, a stage, an acceptance criterion and a reject action** — asserted in both directions, so there is no KC nobody measures and no inspection for a KC nobody declared.

### 3. GD&T — computed, not adjectival

| Interface | Callout | Value | Derived from |
|---|---|---|---|
| wing root lug pattern | position, MMC | ⌀0.200 mm floating / ⌀0.100 mm fixed | clearance rule on an M8 bolt in a 8.20 mm hole |
| — its incidence cost | — | 0.039° over a 290 mm lug spacing | worst case, opposite bores |
| engine mount plane | flatness | 0.014 mm | the bolt's own elastic stretch at 6.1 kN preload — a gap larger than this is closed by crushing laminate, not by the bolt |
| propeller mount face | perpendicularity | 296.54 mrad, blade track 3.16 mm | 20% of `install`'s 374 N primary shaking force |
| catapult shoe | parallelism | 0.115° | the **running fit**, not the aerodynamics — the release-yaw criterion allows 5.08°, 44× looser |
| every hinge line | straightness + H7/g6 bearings | 0.086° of free play built | `flutter`'s 0.13° limit |

The catapult shoe is worth dwelling on, because it inverts the expected answer. The brief asked for a squareness tolerance computed from an allowable release yaw. That calculation was done and it gives 5.08°. But a shoe with 0.5 mm of running clearance on 250 mm of pad spacing **binds in the rail at 0.115°** — 44 times tighter. The mechanical fit governs by a large factor, and the honest conclusion is that the release-yaw number is an *assurance*, not a driver: nothing that slides in a rail can be loose enough to matter aerodynamically on this aircraft.

### 4. Tolerance stack-ups — worst case and RSS

Worst case is the arithmetic sum of half-tolerances; RSS assumes independent, roughly normal contributors with the tolerance at ±3σ. **On a two-off build there is no such statistics**, so worst case governs until a process capability exists. Both are printed.

| Stack-up | Nominal | ± worst case | WC total | RSS total | Allowance | Unit | WC | RSS |
|---|---|---|---|---|---|---|---|---|
| wing panel incidence, one panel | — | 0.217 | 0.217 | 0.094 | 1.978 | deg | PASS | PASS |
| panel-to-panel incidence DIFFERENCE | — | 0.434 | 0.434 | 0.132 | 0.973 | deg | PASS | PASS |
| store bay half-breadth demand at the recess roof | 218.000 | 1.400 | 219.400 | 218.678 | 205.432 | mm | **FAIL** | **FAIL** |
| catapult shoe pad plane, z position | — | 3.150 | 3.150 | 2.091 | 4.918 | mm | PASS | PASS |
| ejector force resultant, relative to the store CG | — | 3.450 | 3.450 | 2.089 | 1.916 | mm | **FAIL** | **FAIL** |
| the same stack with COMMERCIAL +-10% springs | — | 7.650 | 7.650 | 6.093 | 1.916 | mm | **FAIL** | **FAIL** |
| aileron total free play at the surface | — | 0.086 | 0.086 | 0.043 | 0.130 | deg | PASS | PASS |

Three of these deserve their own sentence.

**Wing incidence.** The single-panel stack is 0.217° against a 1.978° common-mode reserve — comfortable. The **asymmetry** stack is the same stack twice, because the two panels are built on the same tooling but are independent samples of it: worst case doubles to 0.434° and RSS grows by √2 to 0.132°. An asymmetry allowance therefore needs to be about *twice* the single-panel one — and here it is **half** of it (0.973° against 1.978°). The asymmetry case governs this aircraft, and it still passes only because the tooling is good.

**The store bay does not close.** `loft` measured the half-breadth the *rounded* belly actually offers at the recess roof — 205.4 mm inside the skin — against the 210.0 mm two stores and the keel demand. That is 4.6 mm short **before any tolerance at all**; layer 1's rectangle check called it a fit. Adding the build stack to the demand side takes the shortfall to 14.0 mm worst case, 13.2 mm RSS. `W_FUSE` has to reach 460 mm against layer 1's 430 mm to close the nominal *and* the stack.

**The ejector cannot be built from two springs.** `cav`'s R-EJ-2 allows the ejector force resultant to sit ±1.92 mm from the store CG. Everything in the stack except the spring pair sums to 1.65 mm, which leaves just 0.266 mm for the springs — **a force match of 0.44%**, against ±3% for a sorted pair and ±10% commercial. That is not a purchasing specification; it is a test-and-select operation repeated on every set, and it drifts with set length, temperature and age. The fix is to delete the term: a single central actuator on the store CG plane, or an equalising whiffletree between the feet that forces the resultant to the pivot regardless of spring rate.

### 5. Tooling — and the argument that picks the mould material

Master models are CNC-cut from tooling board **directly off the loft** — `loft` already writes the offset table, the frame/rib DXF and the OBJ, so the master is machined from the analysis file and not from a redrawn CAD model. Female production moulds are splashed off the master, putting the controlled surface on the outside of the part where the aerodynamics needs it.

`install` makes an 60 K post-cure mandatory. A tool and the part on it do not grow together, and over the 5.0 m wing the mismatch is decisive:

| Tool material | CTE μm/m·K | growth over 5.0 m, mm | mismatch vs the part, mm |
|---|---|---|---|
| Invar 36 | 1.5 | +0.45 | -0.45 |
| CFRP tooling laminate | 3.0 | +0.90 | +0.00 |
| MDF / birch ply | 8.0 | +2.40 | +1.50 |
| mild steel | 11.7 | +3.51 | +2.61 |
| GFRP tooling laminate | 22.0 | +6.60 | +5.70 |
| aluminium 6061 | 23.6 | +7.08 | +6.18 |
| epoxy tooling board | 55.0 | +16.50 | +15.60 |

A **GFRP wing mould moves 5.7 mm more than the part**. The entire single-panel incidence stack above is 0.217°, which over the 290 mm lug spacing is 1.10 mm. The tool mismatch alone is several times the whole build budget. **Every mould that sees the post-cure is CFRP tooling laminate**; GFRP survives only on the cowl and the control surfaces, which are short.

The operator's stated constraint was *no autoclave, no oven*. That constraint is gone, and it was removed by the engine bay's thermal environment rather than by a manufacturing preference. The oven is therefore sized rather than wished away: a 5.60 × 1.46 × 0.92 m chamber, 7.5 m³, 11.7 W/K through 100 mm of mineral wool, holding 163 kg of hot tooling — **3.2 kW** with margin, 9.9 kWh a cycle. That is a single-phase resistive hot box, and at $3,963 it is the cheapest line in the tool list and the one that unlocks the only materials decision in the package that was previously blocked.

20 tools, 9 of them hot, **$60,463** total, on a **9-week critical path** (master → mould → prove-out; the jig path is inside it).

### 6. Bill of materials, labour and unit cost

52 indented lines, 37 of them bought, every one pointing at a drawing in the tree — `selfcheck()` asserts no BOM line points at a drawing that does not exist and that the line costs roll up to the printed material total.

| Aircraft | unit hours | lot-avg hours | materials | labour | tooling | **unit cost** |
|---|---|---|---|---|---|---|
| 1 | 378.0 | 378.0 | $61,729 | $35,910 | $60,463 | **$158,102** |
| 10 | 220.3 | 269.0 | $61,729 | $25,554 | $6,046 | **$93,329** |
| 100 | 128.4 | 165.4 | $61,729 | $15,712 | $605 | **$78,046** |

Learning is a Wright/Crawford unit curve at 85%, with the sensitivity printed rather than asserted:

| Learning curve | lot-avg h at 10 | lot-avg h at 100 | unit cost at 100 |
|---|---|---|---|
| 80% | 238.7 | 123.4 | $74,059 |
| 85% | 269.0 | 165.4 | $78,046 |
| 90% | 302.2 | 219.8 | $83,212 |

**The whole 80%–90% band moves the 100-off unit cost by 11.7%.** The learning-curve assumption is not what this estimate is sensitive to. The engine price is: at 100 aircraft, materials and bought-in are 79% of unit cost and **the engine alone is 36%**. Beyond about ten units this aircraft is a procurement problem, not a manufacturing one.

Hand layup and cure are 79 h of the 378 h first unit — 21% of the labour, 5% of the first unit's cost. A process change that attacked layup entirely (prepreg, infusion, a hot-drape former) is aimed at that share and does not touch the engine.

### 7. Assembly sequence, and the last chance to look

48 numbered operations across 8 stations, each with its tooling, the parts it consumes, the check performed and its hours and basis. The hours in section 6 of the listing are the **only** hours in the file — the cost roll-up sums that same list and `selfcheck()` asserts the two agree.

| Station | ops | hours | irreversible |
|---|---|---|---|
| S1 layup | 12 | 136.0 | 1 |
| S2 wing | 7 | 46.0 | 4 |
| S3 fuselage | 7 | 48.0 | 4 |
| S4 empennage | 3 | 18.0 | 2 |
| S5 systems | 7 | 54.0 | 0 |
| S6 final mate | 4 | 27.0 | 0 |
| S7 rigging | 4 | 14.0 | 0 |
| S8 acceptance | 4 | 35.0 | 0 |

11 operations are irreversible and 13 last-look points are declared. **A bonded closure hides its joint forever**, so every one of those steps carries a mandatory hold point immediately before it: the inspection is signed off, by a second person, before adhesive is applied. There is no rework path past any of them that does not involve cutting a structural skin. The two closures — the wing panel and the fuselage — hide the most: between them they close every internal bond, every frame, the servo installations and the wiring.

Rigging applies the numbers the rest of the package computed: control throws to `dyn`'s commanded deflections with the mechanical stops set beyond them, free play to `flutter`'s limit measured at ±0.1 N·m with the actuator powered, and **static mass balance on every surface** — `flutter` shows the elevator fails its flutter requirement unbalanced, so that is not a refinement.

### 8. Inspection, NDI and process control

Every key characteristic is keyed to a method, a stage, an acceptance and a reject action. The general rule on reject: a non-conformance stops the routing at that operation and is dispositioned against **the analysis module that owns the number** — the drawing's zone names it — and a use-as-is disposition requires that module to be re-run with the as-built value. That is the whole reason the drawing zones mirror the analysis files.

The allowable damage limit is what *buys* `lam`'s damage knockdown, and it cannot be computed here — it comes from a compression-after-impact coupon programme. It is therefore stated as a requirement with a number: **R-MFG-NDI-1**, ADL = 25 mm delamination or disbond and 1.0 mm dent depth after 48 h relaxation; **R-MFG-NDI-2**, the method shall demonstrate detection of a **12.5 mm** flaw at the deepest ply interface of the thickest laminate, because a method whose threshold equals the limit finds the limit only on average.

Void content is a **structural** acceptance band, not a cosmetic one: at the published ~7% loss of interlaminar shear strength per 1% of voids, 5% voids costs 35% of the ILSS that `install` uses to size the firewall bolt bearing. Acceptance is ≤2% by acid digestion on a witness coupon from every primary-structure cure.

### 9. Acceptance test — and the proof test that now has an acceptance number

**The CG band had to be invented here, and that is itself a finding.** Layers 1–2 compute the CG envelope from nominal masses at nominal arms; there is no build tolerance anywhere in it, so an as-built CG error has nothing to spend inside the envelope. What it *can* spend is the static-margin slack between the aft envelope limit (37.4% MAC, static margin 7.4%) and the 5% floor layer 2 itself judges margins against — **2.4% MAC, 12 mm**. This file allocates 50% of it to the build, giving an acceptance band of **±6.1 mm**, and reserves the rest for in-service mass growth, which is what actually eats a UAV's aft margin. That allocation is a configuration decision standing in for one nobody made.

**And the shop rig cannot measure it.** A ±6.1 mm band against a ±2.0 mm three-load-cell weighing repeatability is **3.07:1** where 3:1 is the loosest gauge-capability rule in common use — measurement alone consumes 33% of the band, so a conforming aircraft can be rejected and a non-conforming one accepted. This is not a stale assertion: the band is a fixed share of a static-margin slack that collapsed when the 52.22 kg composed weight statement moved the aft CG limit to 37.4% MAC. The rig did not move, and neither number is adjusted here to make the other work.

| Way out | Price |
|---|---|
| **(a) buy resolution** — adopted | a rig repeatable to **±2.05 mm** of CG, ×0.98 better than the shop's. On 933 mm pad separation and 330 N of empty weight that is ±0.72 N ≈ 74 gf per reaction, 0.22% of aircraft weight — a laboratory-class cell with a calibration interval, not a shop scale |
| **(b) buy margin** | move the aft CG limit **-0.06% MAC = -0.3 mm forward**, the same order as the 35 mm wing shift layer 1 has already spent |
| **(c) re-allocate the whole slack** | **does not work** — even at a 100% build share the band is ±12.3 mm against the 6.0 mm the rig needs |

**R-MFG-ATP-CG**: fixture 26M-90-5270 shall demonstrate ±2.05 mm CG repeatability on a 33.6 kg reference mass, by ten consecutive determinations with the article removed and re-levelled between each. **Until then the CG line of the ATP is recorded as NON-COMPLIANT on the acceptance certificate** — not waived, not re-banded, and not measured with a rig that cannot see it.

**The wing proof test: the load, then the acceptance.** 6 whiffletree pads per panel at 1,038 N (4.72 g, 100% of limit), root bending 1,147 N·m. The pad count is set by how well the discretised moment tracks the true one — it converges to 4.7% where the moment exceeds 25% of its root value, and it **does not converge at all** further out (18%), because replacing a smooth load with point loads puts the largest fractional error exactly where the true moment is smallest. The outer wing is cleared by coupon and by the flight envelope, not by this test, and the procedure says so.

Then the deflection:

| Prediction | mm | model |
|---|---|---|
| `sd.tip_deflection()` — the equation `spar_size()` bisects against | 125.0 | not a prediction: the sizing target read back (-0.00% of the limit) |
| `sd.deflection()` — the M/EI integration `spar_report()` prints | 125.0 | the same two-cap beam, re-integrated; checks the integration, not the wing |
| `flutter` closed box, this-file laminates | 75.5 | caps **plus skins and webs** |
| **`flutter.proof_deflection()` — PUBLISHED** | **73.2** | the box with `lam`'s as-built cap and skin laminates — **the ATP number** |
| layer 2's published design limit | 125.0 | 5% of semi-span |

**This is settled, and G-11 now judges.** The three numbers were never three opinions about one wing: two of them are the same caps-only beam and one of them is the sizing bisection reading its own target back. `flutter` §12.1 adjudicates it and publishes one prediction — **73.2 mm** — on the only section that is the section the test loads. The 1.71× against layer 2 is section content, not a discrepancy: the caps taper with the bending moment and the skins taper with chord, so the skin share of EI **grows** outboard, exactly where the deflection double-integral has its lever arm. The skins are 23% of *root* EI and about 44% at mid-semi-span.

**The acceptance is two bands, because it has two jobs.** First article: **62–89 mm** (-15%/+22%). That width is not slack — it is one physical quantity nobody can compute, the chordwise restraint on the ±45 skin, whose spanwise modulus is bounded by a factor of 2.7 between fully restrained and entirely free. Recurring: **±8.3%** of the first article's own measured deflection, once that measurement has fixed the restraint factor — build scatter only. Permanent set ≤3.7 mm as before. A panel above 89 mm is soft — missing cap plies, a dry skin, a disbonded cap-to-skin joint — and is now **rejected even though it survived the load**, which is exactly the failure the old proof-only procedure could not see. **R-MFG-ATP-1 is closed; R-MFG-ATP-2** replaces it: the first article's measurement is what narrows the band, and no article has been built.

And the second-order consequence has inverted. This page used to report that a conforming aircraft measured against layer 2's own 125 mm limit **fails**. It does not: the prediction is 59% of the limit, so the wing carries 1.71× of stiffness margin against its own requirement — cap it is carrying because layer 2 sized stiffness on a caps-only section. **R-SD-STIFF-1** prices that; sizing the same branch on the real box drops the cap to the crippling floor, -17%. That is layer 2's change to make, and it is not made here.

The rest of the ATP carries a number on every line: empty mass 33.62 kg ±2%; throws to `dyn` ±1°; free play ≤0.13°/0.26°; CHT ≤200 °C with static thrust ≥116 N; alternator ≥320 W installed and hot; squib no-fire 1.0 A / all-fire 5.0 A on all 6 circuits; recovery bridle to 1.58 kN limit for 3 s.

The **datalink check is a margin check, not a range check**, and that is deliberate. Every link on this aircraft closes on power long beyond where it closes on geometry — the C2 budget range is 690 km, which would need the aircraft at 26,943 m AMSL for line of sight. Demanding a range in an ATP would demand a flight, at altitude, to prove a number the free-space law already gives exactly. So the acceptance is the measured margin at a 10 km surveyed baseline with the airframe in the flight attitude — which finds the one thing the budget cannot: airframe blockage and a mis-built antenna install.

Flight is a build-up of 12 cards, gated card by card to `flutter`'s flight-flutter-test requirement: damping ≥3% critical at every point, the trend of g vs V non-decreasing, and a 1/g extrapolation that must not cross zero below 42.2 m/s. **V_D = 36.7 m/s is never flown**; it is demonstrated by extrapolation only.

The **first-article programme is separate and done once**: 8 tests, including a coupon programme, a static test to ultimate on a destroyed panel, a GVT, an instrumented launch and a recovery drop. Its whole purpose is to buy the right to a short recurring ATP — every allowable, knockdown and predicted frequency the recurring procedure takes on trust is earned there.

### 10. Producibility findings, priced

| # | Finding | NRE | per aircraft | found by |
|---|---|---|---|---|
| F-1 | store bay does not close, aft body separates — one re-loft | $20,033 | — | `loft` |
| F-2 | ejector cannot be built from two springs | $5,200 | $472 | `cav` + this file |
| F-3 | CFRP hot moulds + post-cure oven (already in the baseline) | $10,332 | — | `install` |
| F-4 | spar cap has no fibre-volume tolerance (a layer-2 change) | — | 67 g | `sd` + `lam` |

**Total new money: $25,233**, +42% on the tooling programme, against a first-unit cost of $158,102.

F-1 is priced once because **one re-loft fixes both halves of it**, and they are coupled in an awkward direction: a wider body makes the aft closure *worse*, not better — more half-breadth to lose over the same tail-cone length (15.35° keel against a 24° criterion today). The re-loft has to solve them together or it will solve neither. Not fixing it means cutting and bonding the bay oversize and hand-fitting all four store stations: conservatively +42.0 h an aircraft, so the re-loft **pays for itself at about 5 aircraft on hours alone** — before any of the drag the separated aft body costs is counted, and layer 1's build-up has no separated-flow term in it at all.

F-2 is the cheapest finding here, it removes a FAIL, and it is the only one that can be retrofitted to a built aircraft.

### 11. Upstream findings — layers 1–2 are not modified

Three, and they have something in common that is worth naming.

1. **The proof test had no acceptance number — CLOSED.** `sd.tip_deflection()` (125.0 mm), `sd.deflection()` (125.0 mm) and `flutter`'s box (75.5 mm) were three predictions of one quantity, and G-11 could only record. `flutter.proof_deflection()` now publishes **73.2 mm** with a first-article band of 62–89 mm and a recurring band of ±8.3%, and this file judges against it. What is left over is layer 2's, not the shop's: the stiffness branch of `spar_size()` runs on a caps-only section, so the adopted cap is conservative by 1.60× and sizing it on the real box would take it to the crippling floor (75 mm² against 90 mm², -17%). **R-SD-STIFF-1**, owner layer 2. **R-MFG-ATP-2**: the first article's own measurement narrows the recurring band, and it has not been built.

2. **The spar cap has no fibre-volume tolerance.** `spar_size()` bisects the cap area to land *exactly* on the deflection limit. Tip deflection goes as 1/(E·A) and E goes with fibre volume, so a cap sized exactly at the limit misses it for any V_f shortfall at all. Holding a ±0.03 band needs 97 mm² instead of 90 mm² (+6.9%) and costs **67 g**, 0.13% of MTOW. There is no shop-floor answer to this: a wet hand layup does not hold a fibre volume with no lower tolerance, and an inspection that rejected on it would reject most of what it built.

3. **No published mass or CG figure carries a build tolerance.** `_cg_envelope()` is exact arithmetic on nominal masses at nominal arms and `stability_report()` checks the static margin at its two ends as if they were hard limits. They are not limits; they are the nominal answer. 12.3 mm of static-margin slack sits unallocated. **R-MFG-CG-1**: layer 1 publishes the envelope with a build tolerance and an in-service growth allowance, and layer 2 checks the margin at the outer edge of that. At 52.22 kg this is no longer advisory — the band it forces this file to invent is **smaller than the weighing rig can resolve**, so the ATP's CG line is non-compliant as specified (§8.1a, **R-MFG-ATP-CG**).

**What they have in common:** none is an arithmetic error. Each is a number that is correct as an *answer* and unusable as a *specification*, because it has no tolerance on it. That is the difference between an analysis package and a production package — and it is why none of them was found by any of the eight analysis modules that ran before this one.

### 12. What is closed, and what is not

**Closed.** A drawing tree of 46 drawings with a justified number and key characteristics on every one; GD&T computed from the allowance that motivates each callout; 7 stack-ups run both ways; 20 tools sized off the loft at $60,463 on a 9-week path; the mould-material decision settled by CTE at the post-cure and the oven that makes it possible; a 52-line BOM at $61,729 of material and bought-in per aircraft; a 48-operation sequence of 378 h with 11 irreversible steps and 13 last-look points; unit cost at 1/10/100; an inspection plan covering every KC in both directions; a recurring ATP with a number on every line and a 8-test first-article programme kept separate from it.

**Not closed.** No CAD model and no drawing sheet exists — this is the content a sheet must carry, not the sheet. The store bay does not close (4.6 mm nominal, 14.0 mm with the stack); $20,033 of re-loft is priced, not spent. The ejector does not close (3.45 mm against 1.92 mm); the linkage fix is priced, not designed. The proof test has no deflection acceptance. The spar cap's V_f tolerance is a layer-2 change, priced at 67 g and not made. **Every shop process capability in the stack-ups is an estimate of a distribution nobody has sampled** — FA-8 replaces them. The ADL is a requirement, not a number. And the labour hours are engineering estimates with their bases printed on each line: the only way to close them is to build one and count.

### 13. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_mfg.py` and re-runnable. Geometric tolerancing follows ASME Y14.5 practice and ISO 286 limits and fits, both evaluated from the defining formulas rather than from tables. Stack-ups are arithmetic and root-sum-square. The learning curve is Wright/Crawford. NDI capability is quoted as a method resolution class and stated as a requirement on the procedure, not as a computed margin.

The **rates and prices are assumed** small-shop 2026 figures — every one is listed in the assumptions block of the listing. What is defensible here is the *structure* of the estimate and its sensitivity, not the absolute dollars, and section 9's findings are expressed as fractions of the tooling programme so they move with it. The **shop process capabilities** in the stack-ups are the single largest lever in the file and none of them is measured. No 26-M has been built; nothing here has been cut, cured or inspected.

<details>
<summary>Full calculator output</summary>

```
============================================================================================
                             FISCHER 26-M — PRODUCTION PACKAGE                              
          drawings and GD&T | tooling | BOM and cost | assembly | inspection | ATP          
============================================================================================

============================================================================================
0. WHAT THIS FILE TAKES FROM THE LAMINATE MODULE
============================================================================================
  fischer26m_lam IS present and was imported cleanly.

  name          used for                                            value  unit     source
  FAW_UD        UD carbon fabric areal weight                        0.24  kg/m^2   lam
  FAW_TW        twill carbon cloth areal weight                       0.2  kg/m^2   lam
  FAW_GL        E-glass cloth areal weight                            0.2  kg/m^2   lam
  AM_UD         cured UD ply areal mass incl. resin                0.4185  kg/m^2   lam
  AM_TW         cured twill ply areal mass incl. resin             0.3488  kg/m^2   lam
  AM_GL         cured glass ply areal mass incl. resin             0.3043  kg/m^2   lam
  T_UD          cured UD ply thickness                           0.000296  m        lam
  T_TW          cured twill ply thickness                       0.0002467  m        lam
  VF            design fibre volume fraction                       0.4504  -        lam
  VOID_FRAC     design void volume fraction                          0.02  -        lam
  CORE_RHO      structural foam core density                           80  kg/m^3   lam
  ADH_T         controlled adhesive bondline thickness             0.0002  m        lam
  ADH_RHO       paste adhesive density                               1200  kg/m^3   lam
  ADH_TAU       adhesive design shear strength                      3e+07  Pa       lam
  PEEL_PLY_AM   peel ply areal mass                                 0.085  kg/m^2   lam
  EM            cured neat resin modulus                          3.2e+09  Pa       lam
  EF1           fibre axial modulus                               2.3e+11  Pa       lam
  RHO_F         carbon fibre density                                 1800  kg/m^3   lam
  RHO_M         cured resin density                                  1150  kg/m^3   lam
  CURE_SHRINK   linear cure shrinkage of the resin                  0.006  -        lam

  20 of 20 taken from lam, 0 substituted here.
  ALSO OWED TO lam, AND NOT SUBSTITUTED ANYWHERE IN THIS FILE:
      * the ply-by-ply schedule for every zone (this file counts plies only where a mass
        or a thickness is needed, and says so at each point)
      * B-basis allowables and the knockdown chain behind them
      * the allowable damage limit (ADL) that section 7's NDI must find — stated here as
        a REQUIREMENT with an acceptance number instead
      * bolted- and bonded-joint detail rules (edge distance, pitch, ramp ratio, taper)
        — section 2's callouts assume only geometry

============================================================================================
1. DRAWING TREE — a number that carries its own place in the tree
============================================================================================
  SCHEME   26M-ZZ-Lnnn
    ZZ   zone, chosen to mirror the analysis module that sizes it, so every drawing
         traces to the file that owns its numbers
    L    level: 0 top, 1 major assembly, 2 sub-assembly, 3 detail part, 4
         installation, 5 tool
    nnn  serial inside zone+level, gapped by 10 for insertion

  The level digit is in the NUMBER, not in the indentation, because the
  tree is flattened the moment it leaves this file — into a BOM line, a
  router job, a receiving-inspection record — and the level has to
  survive that on its own.

  zone  covers                                sized by
  00    general and top level                 pd / this file
  10    wing                                  sd (spar), lam (plies), flutter
  20    fuselage                              loft (lines), sd (frames)
  30    empennage and tail boom               flutter (boom, fin, HT)
  40    propulsion installation               install, prop
  50    systems and electrical                sys
  60    store bay and release                 cav
  70    recovery                              rec
  80    launch and recovery interface         sd (shoe), rec (airbag)
  90    tooling                               this file, section 3

  THE TREE   (46 drawings)
    26M-00-0010  FISCHER 26-M GENERAL ASSEMBLY
      26M-00-4010  MASTER DIMENSION AND DATUM SCHEME  x1
      26M-10-1010  WING ASSEMBLY, COMPLETE  x1
        26M-10-2010  OUTER WING PANEL, PORT/STBD  x2
          26M-10-3010  SPAR, MAIN — CAP LAMINATE  x4
          26M-10-3020  SPAR, MAIN — SHEAR WEB  x2
          26M-10-3030  RIB, WING — SET  x26
          26M-10-3040  SKIN, WING — UPPER AND LOWER  x4
        26M-10-2020  AILERON ASSEMBLY  x2
          26M-10-3050  MASS BALANCE, AILERON  x2
        26M-10-2030  CENTRE CARRY-THROUGH BOX  x1
          26M-10-3060  ROOT FITTING, WING  x4
      26M-20-1010  FUSELAGE ASSEMBLY  x1
        26M-20-2010  FUSELAGE SHELL, PORT/STBD HALF  x2
        26M-20-2020  WING CROWN FITTING AND SADDLE  x1
        26M-20-3010  FRAME SET, FUSELAGE  x28
        26M-20-3020  FIREWALL  x1
        26M-20-4010  ACCESS AND CLOSURE SCHEME  x1
      26M-30-1010  EMPENNAGE ASSEMBLY  x1
        26M-30-2010  TAIL BOOM  x1
        26M-30-2020  HORIZONTAL TAIL ASSEMBLY  x1
          26M-30-3010  ELEVATOR  x1
        26M-30-2030  FIN ASSEMBLY  x1
          26M-30-3020  RUDDER  x1
      26M-40-4010  POWERPLANT INSTALLATION  x1
        26M-40-2010  ENGINE MOUNT ASSEMBLY  x1
          26M-40-3010  MOUNT PLATE  x1
        26M-40-3020  COWL, UPPER AND LOWER  x2
        26M-40-3030  PROPELLER AND SPINNER  x1
        26M-40-4020  FUEL SYSTEM INSTALLATION  x1
      26M-50-4010  ELECTRICAL INSTALLATION  x1
        26M-50-4020  HARNESS ASSEMBLY  x1
      26M-50-4030  AVIONICS AND FLIGHT-CONTROL INSTALLATION  x1
      26M-50-4040  COMMS AND RF INSTALLATION  x1
      26M-60-1010  STORE BAY AND RELEASE ASSEMBLY  x1
        26M-60-2010  BAY STRUCTURE, ONE BAY  x4
        26M-60-2020  EJECTOR UNIT  x4
          26M-60-3010  EJECTOR FOOT  x8
        26M-60-2030  RELEASE UNIT AND LATCH  x4
      26M-70-1010  RECOVERY SYSTEM INSTALLATION  x1
        26M-70-2010  CANOPY, CROSS  x1
        26M-70-2020  MORTAR AND DEPLOYMENT BAG  x1
        26M-70-2030  AIRBAG AND INFLATOR  x1
      26M-80-2010  CATAPULT SHOE AND BACKING STRUCTURE  x1
        26M-80-3010  SHOE, MACHINED  x1
      26M-80-4010  GROUND HANDLING AND JACKING POINTS  x1

    orphan drawings (parent not in the tree): 0

  WHAT EACH DRAWING SHOWS, ITS KEY CHARACTERISTICS AND ITS CRITICAL
  DIMENSIONS. A key characteristic is a feature whose variation drives a
  performance or safety parameter; section 7 gives every one of them an
  inspection method and an acceptance number, and selfcheck() asserts
  that none is left without one.

    26M-00-0010  TOP ASSEMBLY FISCHER 26-M GENERAL ASSEMBLY
      shows  the whole aircraft in three views with the datum, MAC, CG envelope and
             every major-assembly interface identified
      KC     overall length; wing incidence relative to the fuselage datum; empty CG
      dim    span                                     5.000  m
      dim    length over tail                         2.767  m
      dim    wing incidence                           2.000  deg
      dim    CG envelope                             11.161  % MAC wide

    26M-00-4010  INSTALLATION MASTER DIMENSION AND DATUM SCHEME
      shows  the datum reference frame every other drawing calls: A = fuselage
             reference plane (waterline through the wing chord plane at the root), B
             = plane of symmetry, C = station 0 at the nose datum
      KC     datum target positions on the fuselage tooling holes
      dim    station datum                            0.000  m at nose tip
      dim    waterline datum                          0.160  m above body centreline

    26M-10-1010  MAJOR ASSY   WING ASSEMBLY, COMPLETE
      shows  both outer panels and the centre carry-through bolted up, with the
             aileron hung and the servo installed
      KC     wing incidence, each panel; panel-to-panel incidence difference; aileron
          hinge-line straightness; aileron free play
      dim    semi-span                                2.500  m
      dim    root chord                               0.645  m
      dim    washout, root to tip                    -2.000  deg

    26M-10-2010  SUB-ASSY     OUTER WING PANEL, PORT/STBD
      shows  one bonded panel: spar, ribs, upper and lower skins, LE and TE closeouts
      KC     spar cap thickness at the root; web thickness; skin-to-spar bondline; panel
          aerofoil profile
      dim    cap area at root                        90.395  mm^2
      dim    web thickness                            1.200  mm
      dim    cap spacing h                           83.226  mm

    26M-10-2020  SUB-ASSY     AILERON ASSEMBLY
      shows  the moulded surface with its hinges, horn and mass balance fitted
      KC     static balance about the hinge; free play; hinge-line straightness
      dim    chord                                    0.250  of local chord
      dim    span                                   950.000  mm
      dim    throw                                   20.000  deg each way

    26M-10-2030  SUB-ASSY     CENTRE CARRY-THROUGH BOX
      shows  the box that crosses the fuselage crown and carries both root joints
      KC     lug bore position; lug bore parallelism; box incidence
      dim    root joint bolts                             4  off M8, double shear

    26M-10-3010  DETAIL PART  SPAR, MAIN — CAP LAMINATE
      shows  one cap (2 per spar, 2 spars per aircraft) laid to the taper schedule
      KC     ply count and drop-off stagger; cap width
      dim    cap width                               30.000  mm
      dim    plies at root                           10.179  UD plies

    26M-10-3020  DETAIL PART  SPAR, MAIN — SHEAR WEB
      shows  the +-45 web between the caps, with its rib-intersection reinforcement
      KC     web thickness; fibre angle
      dim    thickness                                1.200  mm
      dim    critical buckling stress                16.684  MPa

    26M-10-3030  DETAIL PART  RIB, WING — SET
      shows  the full rib set, one drawing, ribs indexed by station; profile and spar
             cutout as cut on the router from the loft DXF
      KC     rib profile to the loft; spar cutout position
      dim    rib pitch                              208.333  mm
      dim    ribs per panel                              13  off

    26M-10-3040  DETAIL PART  SKIN, WING — UPPER AND LOWER
      shows  the moulded skin, trimmed to the closeout line, with the core plan and
             the ramp-out at every edge
      KC     laminate thickness; core position and ramp; trim line
      dim    core ramp ratio                          3.000  :1 minimum

    26M-10-3050  DETAIL PART  MASS BALANCE, AILERON
      shows  the lead/tungsten balance mass and its bonded seat in the surface nose
      KC     mass; position forward of the hinge

    26M-10-3060  DETAIL PART  ROOT FITTING, WING
      shows  the machined lug that takes the spar cap load into the bolt
      KC     bore diameter and position; bore perpendicularity to the chord plane; bond area
          to the cap
      dim    cap load, ultimate                      20.674  kN

    26M-20-1010  MAJOR ASSY   FUSELAGE ASSEMBLY
      shows  the closed shell with all frames, the bay structure, the firewall and
             the wing crown fitting
      KC     shell profile to the loft; frame station positions; bay width at the recess
          roof; closing bondline
      dim    length                                   2.300  m
      dim    max breadth                              0.430  m
      dim    max depth                                0.320  m

    26M-20-2010  SUB-ASSY     FUSELAGE SHELL, PORT/STBD HALF
      shows  one moulded half-shell to the split line on the plane of symmetry,
             trimmed, with the frame and bay-wall bond footprints marked
      KC     profile to the loft offsets; trim to the split line; laminate thickness
      dim    split line                               0.000  on datum B (plane of symmetry)
      dim    shell thickness                         13.000  mm incl. smeared frames

    26M-20-2020  SUB-ASSY     WING CROWN FITTING AND SADDLE
      shows  the crown structure the carry-through box lands on
      KC     saddle plane parallelism to datum A; lug bore position

    26M-20-3010  DETAIL PART  FRAME SET, FUSELAGE
      shows  every transverse frame, indexed by station, cut from the loft DXF
      KC     frame profile; station position; frame plane perpendicularity
      dim    frames                                      28  off
      dim    station pitch                          100.000  mm

    26M-20-3020  DETAIL PART  FIREWALL
      shows  the engine bulkhead: laminate, doubler, bolt pattern and the fire seal
      KC     bolt pattern position; plane perpendicularity to the thrust line; post-cure
          state
      dim    station                                  0.440  m
      dim    laminate at the bolts                    6.000  mm

    26M-20-4010  INSTALLATION ACCESS AND CLOSURE SCHEME
      shows  every access panel, its fastener pitch and the one bay that has none
      KC     panel flushness

    26M-30-1010  MAJOR ASSY   EMPENNAGE ASSEMBLY
      shows  boom, horizontal tail, fin, elevator and rudder as a removable unit
      KC     HT incidence relative to datum A; fin squareness to datum B; hinge-line
          straightness, both surfaces
      dim    HT area                                  0.315  m^2
      dim    fin area                                 0.363  m^2
      dim    tail arm                                 1.515  m
      dim    HT incidence                            -6.000  deg

    26M-30-2010  SUB-ASSY     TAIL BOOM
      shows  the filament-wound/rolled tube from the fuselage aft frame to the tail
      KC     wall thickness; straightness over the length; torsional stiffness
      dim    outside diameter                        60.000  mm
      dim    wall                                     2.000  mm
      dim    length                                   1.515  m

    26M-30-2020  SUB-ASSY     HORIZONTAL TAIL ASSEMBLY
      shows  the HT box with the elevator hung
      KC     incidence; hinge line
      dim    span                                 1,190.704  mm
      dim    chord                                  264.601  mm

    26M-30-2030  SUB-ASSY     FIN ASSEMBLY
      shows  the fin box with the rudder hung
      KC     squareness to datum B; hinge line
      dim    height                                 737.804  mm
      dim    chord                                  491.869  mm

    26M-30-3010  DETAIL PART  ELEVATOR
      shows  the moulded elevator with hinges, horn and balance
      KC     static balance; free play; throw
      dim    throw                                   25.000  deg each way

    26M-30-3020  DETAIL PART  RUDDER
      shows  the moulded rudder with hinges, horn and balance
      KC     static balance; free play; throw
      dim    throw                                   25.000  deg each way

    26M-40-2010  SUB-ASSY     ENGINE MOUNT ASSEMBLY
      shows  the plate, four isolators and the firewall bolt group
      KC     plate thickness; bolt-group position; isolator stud position
      dim    plate thickness                          3.000  mm
      dim    isolators                                    4  off
      dim    governing inertia factor                10.000  g ultimate

    26M-40-3010  DETAIL PART  MOUNT PLATE
      shows  the machined 6061-T6 plate
      KC     thickness; flatness; hole pattern
      dim    bending stress at ultimate              39.981  MPa

    26M-40-3020  DETAIL PART  COWL, UPPER AND LOWER
      shows  the non-structural cowl halves and the cooling inlet/exit
      KC     inlet area; exit area; standoff to the exhaust

    26M-40-3030  DETAIL PART  PROPELLER AND SPINNER
      shows  the matched propeller and its spinner and adapter
      KC     diameter; track; static balance
      dim    diameter                               610.000  mm

    26M-40-4010  INSTALLATION POWERPLANT INSTALLATION
      shows  engine, mount, isolators, cowl, exhaust, cooling duct and the fuel
             system as installed
      KC     thrust-line alignment; isolator preload; cooling duct area; CHT sensor position
      dim    rated power                              2.800  kW
      dim    rated speed                               6500  rpm
      dim    mounted mass                             4.151  kg

    26M-40-4020  INSTALLATION FUEL SYSTEM INSTALLATION
      shows  tank, pickup, pump, filter, vent and the lines
      KC     tank volume; vent routing; pickup submergence under g
      dim    mission fuel                             4.600  kg

    26M-50-4010  INSTALLATION ELECTRICAL INSTALLATION
      shows  alternator, PMU, battery, buses, harness routing and bonding
      KC     harness routing and clamp pitch; bonding resistance; alternator output
      dim    alternator rating required             383.673  W at rated rpm
      dim    primary bus                             28.000  V
      dim    harness mass                             0.541  kg

    26M-50-4020  INSTALLATION HARNESS ASSEMBLY
      shows  every wire run with its gauge, length and connector, from the sys
             wire-sizing table
      KC     wire gauge per run; connector keying; continuity and insulation
      dim    runs                                        10  off

    26M-50-4030  INSTALLATION AVIONICS AND FLIGHT-CONTROL INSTALLATION
      shows  autopilot, air data, GNSS, servos, linkages and the control runs
      KC     servo linkage lost motion; surface throw; control-run friction
      dim    servos                                       6  off incl. throttle

    26M-50-4040  INSTALLATION COMMS AND RF INSTALLATION
      shows  C2 and payload radios, masts, antennas and feeders
      KC     antenna position and ground plane; feeder loss
      dim    radios                                       2  links

    26M-60-1010  MAJOR ASSY   STORE BAY AND RELEASE ASSEMBLY
      shows  the four semi-recessed bays, their walls, the release units, ejectors
             and sway pads
      KC     recess profile; bay width at the recess roof; ejector foot resultant position;
          sway pad clearance
      dim    bays                                         4  off
      dim    recess depth                           102.000  mm
      dim    running clearance, store to recess       8.000  mm

    26M-60-2010  SUB-ASSY     BAY STRUCTURE, ONE BAY
      shows  the recess moulding, keel and side rails for one store station
      KC     recess width; recess depth; roof flatness
      dim    recess length                          420.000  mm
      dim    recess width                           206.000  mm

    26M-60-2020  SUB-ASSY     EJECTOR UNIT
      shows  the two-spring ejector, its feet, the stroke and the sear
      KC     foot pad position; spring rate matching; stroke
      dim    feet                                         2  off at +-60.0 mm

    26M-60-2030  SUB-ASSY     RELEASE UNIT AND LATCH
      shows  the latch, its initiator and the no-fire/all-fire circuit interface
      KC     latch grip; initiator circuit resistance
      dim    no-fire                                  1.000  A
      dim    all-fire                                 5.000  A

    26M-60-3010  DETAIL PART  EJECTOR FOOT
      shows  the pad that bears on the store
      KC     pad position; pad flatness

    26M-70-1010  MAJOR ASSY   RECOVERY SYSTEM INSTALLATION
      shows  mortar, bag, canopy, reefing line, cutters, risers, bridle and airbag
      KC     riser attachment strength; cutter installation; mortar bore axis; pack density
      dim    canopy cloth area                       25.368  m^2
      dim    nominal diameter                         5.683  m
      dim    reefing cutters                              2  off

    26M-70-2010  SUB-ASSY     CANOPY, CROSS
      shows  two hemmed rectangles sewn crosswise with the radial tapes and the line
             attachment loops
      KC     cloth strength and areal weight; seam strength; line length
      dim    arm length                               6.757  m
      dim    arm width                                2.252  m
      dim    suspension lines                            16  off

    26M-70-2020  SUB-ASSY     MORTAR AND DEPLOYMENT BAG
      shows  the gas-generator mortar, its barrel and the mouth-locked bag
      KC     barrel bore axis relative to datum; sabot fit; stow tension
      dim    barrel stroke                          450.000  mm
      dim    pilot chute diameter                   900.000  mm

    26M-70-2030  SUB-ASSY     AIRBAG AND INFLATOR
      shows  the impact-attenuation bag, its inflator and vent
      KC     stroke; vent area; inflation time
      dim    inflation time                           0.600  s

    26M-80-2010  SUB-ASSY     CATAPULT SHOE AND BACKING STRUCTURE
      shows  the shoe, its two pads, the backing frame and the holdback fitting
      KC     shoe pad plane position relative to datum A; shoe axis squareness to datum B;
          backing frame bond area

    26M-80-3010  DETAIL PART  SHOE, MACHINED
      shows  the machined shoe body
      KC     pad spacing; pad flatness; axis

    26M-80-4010  INSTALLATION GROUND HANDLING AND JACKING POINTS
      shows  the three weighing points and the level datum reference
      KC     point position relative to the datum

  128 key characteristics across 46 drawings.

============================================================================================
2. GD&T ON THE INTERFACES THAT MATTER
============================================================================================
  Every callout is (1) an allowance another module computed,
  (2) the share of it a build tolerance may consume, (3) the tolerance.
  All three are printed so the number can be argued with.

  2.1  WING-TO-FUSELAGE JOINT — bolt pattern position
    Layer 2's root joint: 4 x M8 in double shear, cap load 20.7 kN ultimate.
    Hole 8.20 mm on a 8.0 mm bolt  -> diametral clearance 0.20 mm.
    Floating-fastener rule T = H - F  ->  position tolerance |dia 0.20 mm| M |A|B|C| per
        part.
    (Fixed-fastener rule, if the lug were tapped: dia 0.10 mm.)
    Bearing at ultimate on the 6 mm lug laminate 108 MPa   (inside the 350 MPa layer 2
        uses).
    CONSEQUENCE: the front and rear lug bores are 290 mm apart, so
    two bores at opposite extremes of that zone tilt the panel by
      0.0395 deg   against the 0.973 deg asymmetry allowance below.
    CALLOUT  bore pattern  |POSITION|dia 0.20|M|A|B|C|
             bore axis     |PERPENDICULARITY|dia 0.40|A|   (twice position: an angular
             error over the 12 mm grip cannot exceed the positional zone at either face)

  2.2  WING INCIDENCE AND TWIST
    ALLOWANCE 1 — asymmetry. An antisymmetric incidence error rolls the
    aircraft; the ailerons hold it with a standing deflection.
      dCl/d(di)  0.5411 /rad   (strip theory on the 3-D slope 4.791/rad)
      Cl_da      0.2632 /rad        (dyn, layer 2's value)
      full authority would absorb 9.73 deg of asymmetry;
      reserving 10% of the 20 deg throw for build error gives
      ALLOWABLE panel-to-panel incidence difference  0.973 deg
    ALLOWANCE 2 — common mode. Both panels wrong the same way moves the
    ELEVATOR, not the ailerons. Trimmed at CL 0.627, cruise:
      fwd CG  trim elevator  -2.72 deg,  d(de)/d(i_w) +1.264
      aft CG  trim elevator  +2.99 deg,  d(de)/d(i_w) +1.264
      reserving 10% of the 25 deg elevator throw gives
      ALLOWABLE common-mode incidence error  +-1.978 deg
    CALLOUT  root rib chord plane |PARALLELISM|5.48|A|
             i.e. half the asymmetry allowance, taken as a flatness-zone
             width over the 645 mm root chord.
             tip rib          |PARALLELISM|3.01|A|  basic twist -2.0 deg
             aerofoil surface |PROFILE OF A SURFACE|1.0|A|B|   (see section 3, stack-up 1)

  2.3  CATAPULT SHOE — position and squareness
    On the rail the launch force acts on the shoe line for the whole
    stroke. If that line misses the CG by d the angular impulse is
    F d t_stroke, and with F = m a, a = v_to^2/(2 Lc), t = 2 Lc/v_to the
    stroke length cancels: the rate at release is m v_to d / I. It does
    not matter how long the launcher is.
      v_to (1.2 Vs, layer 2)       20.06 m/s
      Iyy 15.12 kg.m^2 (dyn)  -> 3.97 deg/s of PITCH rate per mm of shoe height error
      Izz 27.47 kg.m^2 (dyn)  -> 2.18 deg/s of YAW rate per mm of lateral error
    ALLOWABLE RELEASE PITCH RATE, from the stall margin at release:
      CL margin CLmax(1 - 1/1.2^2) = 0.366  ->  d(alpha) 4.10 deg
      short period 4.76 rad/s, peak alpha excursion ~ q0/w_sp
      ->  q0 <= 19.5 deg/s
      ->  SHOE PAD PLANE POSITION in z:  +-4.92 mm from datum A
    ALLOWABLE RELEASE YAW, from the sideslip the ailerons hold at 10% throw:
      beta_allow 5.08 deg, dutch roll 3.07 rad/s  ->  r0 <= 16 deg/s
      ->  SHOE LATERAL POSITION:  +-7.14 mm from datum B
    SQUARENESS is a different mechanism: a shoe SKEWED by gamma holds the
    airframe at gamma to the rail for the whole stroke, so the aircraft
    leaves in a steady sideslip beta = gamma. That allows
    5.08 deg — which no shoe would ever be built to, because a shoe
    skewed by even a tenth of that BINDS IN THE RAIL. The aerodynamic
    criterion does not size this feature; the running fit does, and that
    is stack-up 3 in section 3.
    CALLOUT  pad plane |POSITION|9.8|A|B|C|
             shoe axis |PARALLELISM|14.3|B|

  2.4  STORE BAY AND EJECTOR FEET — carrying cav's R-EJ-2
    cav's ejector: impulse 8.75 N.s over a 65 ms stroke.
    One millimetre of offset between the resultant and the store CG is
    10 deg/s of store pitch rate. Against cav's 20 deg/s budget:
      resultant, pitch plane   +-1.92 mm  (Iyy 0.0480 kg.m^2)
      resultant, yaw plane     +-1.97 mm  (Izz 0.0493 kg.m^2)
    The resultant of two feet at +-60 mm is their MEAN, so a tolerance t on each
    foot moves the resultant by t worst case and t/sqrt(2) RSS. The
    per-foot callout is therefore the SAME number, not twice it:
      CALLOUT  foot pad |POSITION|dia 3.83|A|B|C|  per pad
    and the force half of it is a PROCUREMENT requirement, not a
    machining one: the two springs must match to 3.2%, against the
    +-10% commercial compression springs are supplied to (cav's own note).
    BAY: store-to-recess running clearance 8 mm all round (cav), so
      recess width 206 mm and the SWAY PAD faces
      CALLOUT  recess surface |PROFILE OF A SURFACE|8.0|A|B|C|
      which uses the whole running clearance and is why stack-up 2 in
      section 3 fails.

  2.5  ENGINE MOUNT PLANE
    THRUST-LINE ANGLE, from the yaw trim it costs:
      static thrust 116 N at 0.792 m ahead of the CG
      Cn_dr -0.0495 /rad; 10% of the 25 deg rudder buys 8.8 N.m
      ->  eps <= 5.53 deg. That is not a manufacturing tolerance; it is
      an assurance that trim is not what sizes this face.
    WHAT DOES SIZE IT — the 1P couple from a tilted propeller plane:
      prop diametral inertia 4.67 g.m^2 at 681 rad/s
      ->  2.17 N.m of rotating couple per mrad of tilt
      the engine's own primary shaking force is 374 N (install); allowing
      the prop 20% of it across the 150 mm isolator pair gives 11.21 N.m
      ->  PERPENDICULARITY of the prop mounting face to the shaft axis
          17.8 arc-minutes, measured as a blade track of 3.16 mm across the disc
    FLATNESS of the firewall face, against the bolt's own stretch:
      M6 at 75% of proof = 6.11 kN (7.3 N.m dry)
      grip 9.0 mm  ->  bolt stretch at preload 14 um
      A gap larger than that is closed by crushing laminate, not by
      stretching the bolt, and the preload goes with it. A wet-laid
      moulded face over the 297 mm bolt span does not
      hold 14 um. REQUIREMENT: the mount plate is
      LIQUID-SHIMMED to the firewall; flatness is then a shim-thickness
      callout (0.25-0.75 mm nominal bond) and not a moulding tolerance.

  2.6  HINGE LINES — turning flutter's free play into a fit
    flutter's limit: 0.13 deg total at the surface (ailerons, elevator),
    0.26 deg (rudder), FAA AC 23.629-1B / MIL-A-8870C. Free play is
    MEASURED as an angle: apply a hinge moment both ways, read the total
    movement. Two things let the surface move — radial clearance in the
    bearings (a translation, which reads over the surface chord) and lost
    motion in the drive train (a rotation, which reads over the horn).
    60% of the limit is given to the build, the rest left for wear;
    the build share is then split half to bearings, half to the linkage.

    surface     c_s mm   budget  bearing  dia clr    horn  lost mot
                            deg      deg       um      mm        um
    aileron      102.5    0.078    0.039       70    60.0        41
    elevator      92.6    0.078    0.039       63    48.0        33
    rudder       172.2    0.156    0.078      234    48.0        65

    The bearing column is a real fit. For a 4 mm hinge pin, ISO 286:
      H7/g6   clearance   4.1 -  23.1 um   MEETS the 70 um allowance
      H8/f7   clearance   9.9 -  40.0 um   MEETS the 70 um allowance
      H9/e8   clearance  19.9 -  67.5 um   MEETS the 70 um allowance
    CALLOUT  hinge bore |dia 4 H7| and pin |dia 4 g6|, all hinges

    THE LINKAGE COLUMN IS THE PROBLEM. The whole drive train — servo
    output spline, gear backlash, clevis pin, ball link, horn bore —
    must lose less than 41 um of motion at the horn.
    A commercial nylon ball link has 100-200 um of play on its own.
    REQUIREMENT: preloaded spherical rod ends or a direct-drive rotary
    actuator on every surface; no plain ball links anywhere in the
    control run. That is a cost and a mass, and it is priced in section 5.

    HINGE-LINE STRAIGHTNESS. A plain bearing on a bowed axis binds: the
    bow cannot exceed the RADIAL clearance, 35 um, over a
    950 mm aileron. That is not achievable on a bonded composite surface.
    REQUIREMENT: SELF-ALIGNING (spherical) bearings at every hinge but
    one, which decouple straightness from binding entirely. Straightness
    then serves only the gap seal and the callout relaxes to
      CALLOUT  hinge axis |STRAIGHTNESS|0.5|  over the surface span
    with the free-play limit still held by the bearing fit above.

============================================================================================
3. TOLERANCE STACK-UPS — worst case and RSS, against the allowance
============================================================================================
  Worst case is the arithmetic sum of half-tolerances. RSS assumes the
  contributors are independent and normal with the tolerance at +-3
  sigma. On a two-off build there is no such statistics, so WORST CASE
  governs until a process capability exists. Both are printed.

  STACK-UP: wing panel incidence, one panel
    contributor                                        +/-  unit why
    lug bore position in the wing fitting            0.010  deg  3-axis mill, one setup
    fitting seat position in the panel               0.039  deg  bonded to the spar in the
        panel jig
    fitting bondline thickness variation             0.039  deg  paste adhesive, no
        controlled gap
    root rib chord plane in the mould                0.059  deg  moulded feature off the CNC
        plug
    bore-to-bolt clearance (half, floating)          0.020  deg  the joint is free to take
        up inside the fit
    fuselage saddle bore position                    0.010  deg  machined crown fitting
    saddle seat in the fuselage jig                  0.039  deg  bonded in the jig
    WORST CASE (nominal + arithmetic sum)            0.217  deg  
    RSS (nominal + root sum of squares)              0.094  deg  
    ALLOWANCE                                        1.978  deg  common-mode elevator
        reserve (2.2)
    margin on worst case                             +8.11         PASS
    margin on RSS                                   +20.13         PASS

  STACK-UP: panel-to-panel incidence DIFFERENCE
    contributor                                        +/-  unit why
    lug bore position in the wing fitting  (port)     0.010  deg  3-axis mill, one setup
    fitting seat position in the panel  (port)       0.039  deg  bonded to the spar in the
        panel jig
    fitting bondline thickness variation  (port)     0.039  deg  paste adhesive, no
        controlled gap
    root rib chord plane in the mould  (port)        0.059  deg  moulded feature off the CNC
        plug
    bore-to-bolt clearance (half, floating)  (port)     0.020  deg  the joint is free to
        take up inside the fit
    fuselage saddle bore position  (port)            0.010  deg  machined crown fitting
    saddle seat in the fuselage jig  (port)          0.039  deg  bonded in the jig
    lug bore position in the wing fitting  (stbd)     0.010  deg  3-axis mill, one setup
    fitting seat position in the panel  (stbd)       0.039  deg  bonded to the spar in the
        panel jig
    fitting bondline thickness variation  (stbd)     0.039  deg  paste adhesive, no
        controlled gap
    root rib chord plane in the mould  (stbd)        0.059  deg  moulded feature off the CNC
        plug
    bore-to-bolt clearance (half, floating)  (stbd)     0.020  deg  the joint is free to
        take up inside the fit
    fuselage saddle bore position  (stbd)            0.010  deg  machined crown fitting
    saddle seat in the fuselage jig  (stbd)          0.039  deg  bonded in the jig
    WORST CASE (nominal + arithmetic sum)            0.434  deg  
    RSS (nominal + root sum of squares)              0.132  deg  
    ALLOWANCE                                        0.973  deg  aileron trim reserve (2.2)
    margin on worst case                             +1.24         PASS
    margin on RSS                                    +6.35         PASS
    NOTE: the difference stack is the single-panel stack twice, because
    the two panels are built on the same tooling from the same processes
    but are INDEPENDENT samples of it. Worst case therefore doubles and
    RSS grows by sqrt(2), which is why an asymmetry allowance always
    needs to be about twice the single-panel one — and here it is not:
      single-panel allowance 1.978 deg, asymmetry allowance 0.973 deg.
    The ASYMMETRY case is the governing one on this aircraft.

  STACK-UP: store bay half-breadth demand at the recess roof
    contributor                                        +/-  unit why
    NOMINAL (a dimension, not a tolerance)         218.000  mm   
    recess moulded surface position                  0.300  mm   off the bay plug
    bay wall laminate thickness                      0.200  mm   wet layup, one face
    bay wall to keel bondline                        0.200  mm   paste adhesive
    keel position in the fuselage jig                0.200  mm   jig hard point
    store body build tolerance, half                 0.500  mm   the store is bought, not
        built; ASSUMED
    WORST CASE (nominal + arithmetic sum)          219.400  mm   
    RSS (nominal + root sum of squares)            218.678  mm   
    ALLOWANCE                                      205.432  mm   loft: half-breadth INSIDE
        the skin at the recess roof
    margin on worst case                             -0.06         FAIL
    margin on RSS                                    -0.06         FAIL
    loft measured the available half-breadth at the recess roof (z = -58 mm):
      outside the skin 210.4 mm, inside it 205.4 mm
      layer 1's own rectangle check demands 210.0 mm and calls it a fit.
    Before a single tolerance is applied the geometry is short by
      4.6 mm a side. The stack above adds the build to
    the demand and the shortfall becomes 14.0 mm worst case, 13.2 mm RSS.
    To make it close, W_FUSE must reach 460 mm against layer 1's 430 mm
    (+30 mm). loft called the re-loft at 439 mm on the NOMINAL alone;
    the tolerance stack is what turns that from a re-loft into a re-loft
    with margin. Section 9 prices it.

  STACK-UP: catapult shoe pad plane, z position
    contributor                                        +/-  unit why
    shoe pad machined position                       0.050  mm   machined shoe body
    shoe seat on the backing frame                   0.200  mm   bolted, dowelled
    backing frame position in the fuselage jig       0.500  mm   welded jig frame over the
        keel run
    keel laminate thickness under the frame          0.200  mm   wet layup
    shoe-to-frame bondline/shim                      0.200  mm   paste adhesive
    CG height uncertainty (loft's z CG)              2.000  mm   loft is the first file to
        compute a z CG at all
    WORST CASE (nominal + arithmetic sum)            3.150  mm   
    RSS (nominal + root sum of squares)              2.091  mm   
    ALLOWANCE                                        4.918  mm   launch alpha margin (2.3)
    margin on worst case                             +0.56         PASS
    margin on RSS                                    +1.35         PASS
    SQUARENESS, the other half of the shoe. The aerodynamic release-yaw
    criterion allows a skew of 5.08 deg (2.3). A shoe with 0.5 mm of
    running clearance on 250 mm of pad spacing binds in the rail at
    0.115 deg — 44x tighter. The mechanical fit governs by a large
    factor, and the honest conclusion is that the release-yaw calculation
    is an ASSURANCE, not a driver: nothing that slides in a rail can be
    loose enough to matter aerodynamically on this aircraft.
    CALLOUT  shoe axis |PARALLELISM|1.00|B|  (the binding limit, not the aero one)

  STACK-UP: ejector force resultant, relative to the store CG
    contributor                                        +/-  unit why
    foot pad machined position (mean of two)         0.050  mm   the resultant is the MEAN,
        so each pad enters at full value
    ejector body position in the bay                 0.200  mm   bay jig
    bay position in the fuselage jig                 0.200  mm   jig hard point
    spring force mismatch, +-3% matched pair         1.800  mm   a force ratio acts through
        the half-span as a lever
    store CG position, as loaded (cav R-EJ-3)        1.000  mm   cav: a CG that moves is
        indistinguishable from a foot that moves
    pad wear and contamination                       0.200  mm   in-service, ASSUMED at the
        shop's fine increment
    WORST CASE (nominal + arithmetic sum)            3.450  mm   
    RSS (nominal + root sum of squares)              2.089  mm   
    ALLOWANCE                                        1.916  mm   cav R-EJ-2, 20 deg/s
        pitch-rate budget
    margin on worst case                             -0.44         FAIL
    margin on RSS                                    -0.08         FAIL

  STACK-UP: the same stack with COMMERCIAL +-10% springs
    contributor                                        +/-  unit why
    foot pad machined position (mean of two)         0.050  mm   the resultant is the MEAN,
        so each pad enters at full value
    ejector body position in the bay                 0.200  mm   bay jig
    bay position in the fuselage jig                 0.200  mm   jig hard point
    spring force mismatch, +-3% matched pair         6.000  mm   a force ratio acts through
        the half-span as a lever
    store CG position, as loaded (cav R-EJ-3)        1.000  mm   cav: a CG that moves is
        indistinguishable from a foot that moves
    pad wear and contamination                       0.200  mm   in-service, ASSUMED at the
        shop's fine increment
    WORST CASE (nominal + arithmetic sum)            7.650  mm   
    RSS (nominal + root sum of squares)              6.093  mm   
    ALLOWANCE                                        1.916  mm   cav R-EJ-2
    margin on worst case                             -0.75         FAIL
    margin on RSS                                    -0.69         FAIL
    The only line that changed is the spring pair. Matched springs are
    the requirement; commercial tolerance is not a variant of it.

    WHAT MATCH WOULD ACTUALLY CLOSE IT. Everything in the stack except
    the springs sums to 1.65 mm worst case, against a 1.92 mm allowance.
    That leaves 0.266 mm for the springs, i.e. a force match of
      0.44%  — against +-10% commercial and +-3% for a sorted pair.
    A 0.44% force match on a pair of compression springs is not a
    procurable item; it is a test-and-select operation on every set.
    REQUIREMENT (this file, R-MFG-EJ): the ejector shall not rely on two
    independent springs. Either
      (a) a SINGLE central actuator on the store CG plane, which deletes
          the force-match term from the stack entirely, or
      (b) an EQUALISING linkage (whiffletree) between the two feet, which
          forces the resultant to the pivot regardless of spring rate.
    Option (b) is the cheaper retrofit and is what section 9 prices.
    With the force-match line deleted the stack becomes 1.65 mm worst case,
    1.06 mm RSS — still inside the 1.92 mm allowance worst case, which is why cav's
    R-EJ-3 (store CG control) has to be honoured as well as R-EJ-2.

  STACK-UP: aileron total free play at the surface
    contributor                                        +/-  unit why
    hinge bearing diametral clearance, H7/g6         0.013  deg  reads over the surface
        chord
    horn bore to pin, H7/g6                          0.011  deg  reads over the horn
    spherical rod end, preloaded                     0.019  deg  preloaded race, ASSUMED
        residual
    servo output spline + gear backlash              0.033  deg  0.10 deg at the servo
        output, through the linkage ratio
    pushrod axial compliance under the test moment     0.010  deg  0.1 N.m test moment on a
        4 mm CFRP rod, ASSUMED
    WORST CASE (nominal + arithmetic sum)            0.086  deg  
    RSS (nominal + root sum of squares)              0.043  deg  
    ALLOWANCE                                        0.130  deg  flutter FREEPLAY_LIMIT_DEG
        (AC 23.629-1B)
    margin on worst case                             +0.51         PASS
    margin on RSS                                    +2.01         PASS
    Every line here already assumes the fixes section 2.6 requires
    (H7/g6 bearings, preloaded rod ends). With a commercial ball link in
    place of the rod end the linkage line alone is
      0.143 deg against a 0.13 deg total budget — 110% of it in one part.

============================================================================================
4. TOOLING
============================================================================================
  MASTER MODEL AND DUPLICATION
    One master model per major surface, CNC-cut from tooling board directly off the loft
    — `loft` already writes the offset table, the frame/rib DXF and the OBJ, so the
    master is machined from the analysis file and not from a redrawn CAD model. Female
    production moulds are SPLASHED off the master. That puts the controlled surface on
    the OUTSIDE of the part, where the aerodynamics needs it, and lets a damaged mould
    be replaced from the master without re-machining. The master never sees cure heat,
    so it can be tooling board; the moulds do, and that is the whole of the CTE argument
    below.

  THE TOOL LIST
    number       tool                              kind     material                  tol mm
        cost $
    26M-90-5010  wing skin mould, upper            female   CFRP tooling laminate       0.30
        4,326
    26M-90-5020  wing skin mould, lower            female   CFRP tooling laminate       0.30
        4,326
    26M-90-5030  wing master model                 male     epoxy tooling board         0.20
        4,635
    26M-90-5040  fuselage shell mould, port        female   CFRP tooling laminate       0.30
        1,942
    26M-90-5050  fuselage shell mould, starboard   female   CFRP tooling laminate       0.30
        1,942
    26M-90-5060  fuselage master model             male     epoxy tooling board         0.20
        2,081
    26M-90-5070  store recess / bay plug           male     epoxy tooling board         0.20
        460
    26M-90-5080  empennage mould set               female   CFRP tooling laminate       0.30
        2,324
    26M-90-5090  control-surface mould set         female   GFRP tooling laminate       0.30
        1,404
    26M-90-5100  tail boom mandrel                 mandrel  mild steel, chromed         0.10
        2,500
    26M-90-5110  cowl mould set                    female   GFRP tooling laminate       0.50
        720
    26M-90-5200  wing box assembly jig             jig      welded steel frame, machined
        pads    0.20     4,100
    26M-90-5210  fuselage assembly jig             jig      welded steel frame, machined
        pads    0.20     3,506
    26M-90-5220  empennage jig                     jig      welded steel frame          0.20
        3,333
    26M-90-5230  final mate fixture                fixture  welded steel, three-point
        kinematic    0.30     2,800
    26M-90-5240  bay and ejector drill fixture     fixture  aluminium 6061, bushed      0.05
        2,800
    26M-90-5250  hinge-line drill fixture          fixture  aluminium 6061, bushed      0.05
        2,800
    26M-90-5260  post-cure oven / hot box          fixture  insulated panel, resistive
        2000.00     3,963
    26M-90-5270  weighing and CG fixture           fixture  three load cells + level datum
        1.00     6,000
    26M-90-5280  proof-load whiffletree            fixture  steel, adjustable           2.00
        4,500
                 TOTAL TOOLING
                     60,463

  WHAT EACH JIG HOLDS, AND THE DATUMS IT HOLDS THEM ON
    26M-90-5200  wing box assembly jig
      datums: A wing chord plane, B plane of symmetry, C root rib face
      spar to ribs to skins; holds the incidence and washout datums and the root
      fitting bores while the panel is bonded
    26M-90-5210  fuselage assembly jig
      datums: A waterline, B plane of symmetry, C station 0
      both half shells, every frame, the bay walls, the firewall and the catapult
      shoe backing frame at once
    26M-90-5220  empennage jig
      datums: A HT chord plane, B fin plane, C boom axis
      boom, HT and fin; holds tail incidence and fin squareness
    26M-90-5230  final mate fixture
      datums: A waterline, B plane of symmetry, C station 0
      fuselage + wing + empennage; the only place the aircraft's overall alignment
      exists as a physical thing
    26M-90-5240  bay and ejector drill fixture
      datums: keel centreline (B), bay station (C)
      the ejector foot pattern in all four bays, drilled through hardened bushes so
      section 3's stack-up 4 keeps its machining line at 0.05 mm
    26M-90-5250  hinge-line drill fixture
      datums: hinge axis (A)
      all hinge bores on one axis in one setup; this is what makes the straightness
      callout achievable at all
    26M-90-5260  post-cure oven / hot box
      datums: n/a (thermal)
      the 80 C / 8 h post-cure install requires
    26M-90-5270  weighing and CG fixture
      datums: A waterline, C station 0
      the ATP mass and CG measurement in section 8
    26M-90-5280  proof-load whiffletree
      datums: wing chord plane (A)
      distributes the section 8 proof load to the Schrenk shape

  CTE AT THE POST-CURE — THE ARGUMENT THAT PICKS THE MOULD MATERIAL
    `install` makes an 80 C / 8 h post-cure a REQUIREMENT for the engine bay:
    the RT-cured resin has Tg 65 C and a structural limit of 45 C,
    which the bay ambient alone exceeds; post-cured it reaches Tg 105 C
    and a 85 C limit. The excursion is dT = 60 K from a 20 C shop.

    A tool and the part on it do not grow together. Over a length L
    the mismatch is (a_tool - a_part) dT L, and it appears as a locked-in
    strain if the part is cured hot and as a demould interference if it
    is not. Part CTE (quasi-isotropic carbon, in plane) 3 um/m.K.

    tool material             CTE um/m.K   growth over   mismatch   vs the
                                            5.0 m wing         mm     part
    Invar 36                         1.5          0.45      -0.45     0.90
    CFRP tooling laminate            3.0          0.90       0.00     0.90
    MDF / birch ply                  8.0          2.40       1.50     0.90
    mild steel                      11.7          3.51       2.61     0.90
    GFRP tooling laminate           22.0          6.60       5.70     0.90
    aluminium 6061                  23.6          7.08       6.18     0.90
    epoxy tooling board             55.0         16.50      15.60     0.90

    A GFRP wing mould moves 5.7 mm more than the part over the
    5.0 m span at the post-cure. Section 3's whole single-panel
    incidence stack is 0.217 deg, which over the
    290 mm lug spacing is 1.10 mm. The tool mismatch alone is
    5x the entire build budget. A CFRP tool gives 0.00 mm.
    DECISION: every mould that sees the post-cure is CFRP tooling
    laminate. GFRP is used only for the cowl and the control surfaces,
    which are short and, in the cowl's case, non-structural.
    An aluminium mould would move 6.2 mm and is not a candidate at this span.

  CURE SPRING-IN — the other thermal effect, and it is not a CTE one
    A moulded corner closes on cure because the through-thickness
    (matrix-dominated) shrinkage and CTE exceed the in-plane
    (fibre-dominated) ones. Radford's relation with lam's numbers
    (cure shrinkage 0.0060 linear, through-thickness CTE 40 um/m.K):
         90 deg corner  ->  spring-in  0.72 deg, so the tool corner is cut at  90.72 deg
         60 deg corner  ->  spring-in  0.48 deg, so the tool corner is cut at  60.48 deg
         30 deg corner  ->  spring-in  0.24 deg, so the tool corner is cut at  30.24 deg
    This matters most on the BAY WALLS and the frame flanges, where a
    90 deg corner is standard and a 0.72 deg spring-in over the
    102 mm recess depth is 1.28 mm of width error per wall — which section 3's
    stack-up 2 does not have room for. The tool must be cut over-bent.

  THE OVEN — sized, not assumed
    `install` requires the post-cure and notes that the operator's own
    constraint was 'no autoclave, no oven'. An oven is now unavoidable,
    so it is sized here rather than wished away.
    largest hot tool 5.00 m  ->  chamber 5.60 x 1.46 x 0.92 m = 7.5 m^3
    wall area 29.3 m^2, 100 mm mineral wool (k 0.040)  ->  UA 11.7 W/K
    hot tool mass in the chamber 163 kg at 8 mm tooling laminate
    heat-up to 60 K above shop in 2 h:
      tools   1360 W + losses   704 W + air   77 W  x1.5 margin = 3.2 kW
    energy per 8 h cycle 9.9 kWh
    That is a single-phase resistive hot box, not an autoclave, and it
    costs $3,963
    — the cheapest line in the tool list and the one that unlocks the
    only materials decision in the package that was previously blocked.
    REQUIREMENT: 3 thermocouples minimum — one on the tool, one on the
    part, one in the air — with the PART thermocouple controlling; the
    hold starts when the part reaches temperature, not the air.

  LEAD TIME AND COST CLASS
    master models          3 weeks
    moulds splashed off them 3 weeks, SEQUENTIAL
    jigs and fixtures      5 weeks, in parallel
    oven                   4 weeks, in parallel
    critical path = master + mould + prove-out = 6 + 3 = 9 weeks
    (the 5-week jig path is inside it)
    TOTAL TOOLING COST $60,463, i.e. $60k — the class of a small
    composite shop's capital programme, not of a production line.

============================================================================================
5. BILL OF MATERIALS, LABOUR AND UNIT COST
============================================================================================
  Every line names the drawing it belongs to. selfcheck() asserts that
  no BOM line points at a drawing that is not in the tree of section 1.

  FIBRE/RESIN SPLIT, from lam's fibre volume fraction Vf = 0.450:
    Wf = Vf rho_f / (Vf rho_f + (1-Vf) rho_m) = 0.5620 by mass
    buy-to-fly 1.45 on fabric, 1.35 on resin, 1.30 on core (ASSUMED)
    structure mass split laminate 72% / core 14% / adhesive+fittings+finish 14% (ASSUMED)

  lvl drawing      item                                                    qtyunit  m/b
      $/unit         $
  0   26M-00-0010  FISCHER 26-M, ONE AIRCRAFT                             1.00ea    make
      0.00         0
  1   26M-10-1010    wing structure (cured mass)                          7.85kg    make
      0.00         0
  1   26M-20-1010    fuselage structure (cured mass)                      7.24kg    make
      0.00         0
  1   26M-30-1010    tail surfaces + booms (cured mass)                   2.90kg    make
      0.00         0
  2   26M-10-3010      UD carbon fabric, 240 g/m^2                        0.80kg    buy
      55.00        44
  2   26M-20-2010      twill carbon cloth, 200 g/m^2                      9.76kg    buy
      48.00       468
  2   26M-20-3020      E-glass cloth, firewall backing and isolation      0.60kg    buy
      12.00         7
  2   26M-00-0010      epoxy resin + hardener                             7.66kg    buy
      28.00       214
  2   26M-00-0010      structural foam core, 80 kg/m^3                    3.27kg    buy
      22.00        72
  2   26M-00-0010      paste adhesive + machined fitting stock            2.52kg    buy
      60.00       151
  2   26M-00-0010      vacuum-bag consumables                            19.46m^2   buy
      9.00       175
  1   26M-40-4010    PROPULSION                                           1.00set   buy
      0.00         0
  2   26M-40-4010      heavy-fuel engine, 2.8 kW at 6500 rpm              1.00ea    buy
      28000.00    28,000
  2   26M-40-3030      propeller 610 mm + spinner + adapter               1.00ea    buy
      900.00       900
  2   26M-40-2010      vibration isolators                                4.00ea    buy
      45.00       180
  2   26M-40-3010      mount plate, 6061-T6 machined                      0.24kg    make
      14.00         3
  2   26M-40-4010      exhaust, silencer and heat shield                  1.00set   make
      380.00       380
  2   26M-40-4020      fuel tank, pump, filter, lines, vent               1.00set   buy
      720.00       720
  2   26M-40-4010      CHT and EGT instrumentation                        1.00set   buy
      180.00       180
  1   26M-50-4010    ELECTRICAL AND SYSTEMS                               1.00set   buy
      0.00         0
  2   26M-50-4010      alternator, 384 W at 6500 rpm                      1.00ea    buy
      1200.00     1,200
  2   26M-50-4010      PMU, regulators and DC-DC converters               1.00set   buy
      650.00       650
  2   26M-50-4010      battery pack, 14S2P Li-ion, 171 Wh                 1.00ea    buy
      420.00       420
  2   26M-50-4030      servo, 45 kg.cm HV (aileron)                       2.00ea    buy
      180.00       360
  2   26M-50-4030      servo, 12 kg.cm HV (elevator)                      2.00ea    buy
      60.00       120
  2   26M-50-4030      servo, 80 kg.cm HV (rudder)                        1.00ea    buy
      280.00       280
  2   26M-50-4030      throttle actuator                                  1.00ea    buy
      60.00        60
  2   26M-50-4030      spherical rod ends, preloaded, and machined ho    12.00ea    make/buy
      45.00       540
  2   26M-50-4030      hinge bearings, self-aligning                     18.00ea    buy
      22.00       396
  2   26M-50-4030      autopilot, IMU, GNSS and air data                  1.00set   buy
      4500.00     4,500
  2   26M-50-4040      C2 radio, L-band, 2 W                              1.00set   buy
      3200.00     3,200
  2   26M-50-4040      video/payload radio, C-band, 5 W                   1.00set   buy
      5500.00     5,500
  2   26M-50-4040      masts, antennas and feeders                        1.00set   buy
      1100.00     1,100
  2   26M-50-4020      harness: wire, connectors, backshells, clamps      1.00set   make
      900.00       900
  2   26M-50-4010      pitot/air-data probe with heater                   1.00ea    buy
      240.00       240
  1   26M-60-1010    STORE BAY AND RELEASE                                1.00set   make
      0.00         0
  2   26M-60-2030      release unit and latch                             4.00ea    buy
      850.00     3,400
  2   26M-60-2020      ejector, equalising-linkage type                   4.00ea    make
      320.00     1,280
  2   26M-60-2030      electric initiator, no-fire 1 A / all-fire 5 A     4.00ea    buy
      95.00       380
  2   26M-60-2010      sway pads and side rails                          16.00ea    make
      28.00       448
  1   26M-70-1010    RECOVERY                                             1.00set   make
      0.00         0
  2   26M-70-2010      ripstop nylon, MIL-C-7020 Type I                   1.28kg    buy
      26.00        33
  2   26M-70-2010      suspension line and riser cord                     0.55kg    buy
      18.00        10
  2   26M-70-2020      deployment bag, pilot chute and bridle             1.00set   make
      260.00       260
  2   26M-70-2020      mortar tube, sabot and gas generator               1.00set   buy
      1400.00     1,400
  2   26M-70-1010      reefing line and pyrotechnic cutters               2.00ea    buy
      220.00       440
  2   26M-70-2030      airbag, inflator and vent                          1.00set   buy
      1800.00     1,800
  1   26M-80-2010    LAUNCH INTERFACE AND HARDWARE                        1.00set   make
      0.00         0
  2   26M-80-3010      catapult shoe, machined                            1.20kg    make
      14.00        17
  2   26M-10-3060      wing root fittings, machined                       4.00ea    make
      95.00       380
  2   26M-00-0010      fastener and hardware kit (A4-70 stainless)        1.00set   buy
      600.00       600
  2   26M-00-0010      paint, primer and finish                           1.00set   buy
      320.00       320
                   MATERIALS AND BOUGHT-IN, PER AIRCRAFT
                       61,729

  SUPPLIER CLASSES — where each line comes from
    specialist UAV engine OEM           1 line(s)      28,000    45.4%
    datalink                            2 line(s)       8,700    14.1%
    avionics                            1 line(s)       4,500     7.3%
    stores-release specialist           1 line(s)       3,400     5.5%
    machine shop                        5 line(s)       2,128     3.4%
    impact attenuation                  1 line(s)       1,800     2.9%
    pyrotechnic / fabrication           1 line(s)       1,400     2.3%
    PM alternator specialist            1 line(s)       1,200     1.9%
    RF hardware                         1 line(s)       1,100     1.8%
    bearing specialist                  2 line(s)         936     1.5%
    composites distributor              5 line(s)         909     1.5%
    UAV propeller maker                 1 line(s)         900     1.5%
    in-house from bought stock          1 line(s)         900     1.5%
    RC/UAV actuator                     4 line(s)         820     1.3%
    pyrotechnic                         2 line(s)         820     1.3%
    aviation fuel-system                1 line(s)         720     1.2%
    power electronics                   1 line(s)         650     1.1%
    fastener distributor                1 line(s)         600     1.0%
    sensor                              2 line(s)         420     0.7%
    cell integrator                     1 line(s)         420     0.7%
    fabrication                         1 line(s)         380     0.6%
    coatings                            1 line(s)         320     0.5%
    in-house sewing                     1 line(s)         260     0.4%
    elastomer supplier                  1 line(s)         180     0.3%
    adhesive / metals                   1 line(s)         151     0.2%
    core supplier                       1 line(s)          72     0.1%
    parachute fabric                    1 line(s)          33     0.1%
    parachute hardware                  1 line(s)          10     0.0%
    A single supplier — the engine OEM — is 45% of the
    material cost of the aircraft. That is the schedule risk as well as
    the cost risk, and it is the one line the design cannot second-source
    without re-running layer 1's propulsion match.

  LABOUR — from the assembly sequence of section 6, not estimated twice
    station              hours   share
    S1 layup             136.0   36.0%
    S2 wing               46.0   12.2%
    S3 fuselage           48.0   12.7%
    S4 empennage          18.0    4.8%
    S5 systems            54.0   14.3%
    S6 final mate         27.0    7.1%
    S7 rigging            14.0    3.7%
    S8 acceptance         35.0    9.3%
    FIRST-UNIT TOTAL     378.0

    FALSIFIABLE CHECK ON THE LAYUP HOURS. The operations that are
    actually per-area layup (not mould prep, kit cutting, post-cure,
    trim or NDI, which are separate lines) total 79 h.
    The layup area of one shipset — every surface, both faces, plus ribs,
    frames and bay walls at a 2.2x factor on the wetted area — is
    19.5 m^2. That is 4.06 h/m^2 against the 4.0 h/m^2 basis
    (78 h at the rate). The estimate is +1% against its own basis;
    a wider gap than about +-20% means one of the two is wrong.

  LEARNING CURVE — Wright/Crawford unit curve, T_n = T_1 n^b
    LC 85%  ->  b = ln(LC)/ln(2) = -0.2345
    80%-90% is the usual airframe band; the sensitivity is printed below.
    T_1 = 378 h is the ROUTING of section 6 — the planned
    work content of a first article on new tooling. The additional
    non-recurring hours of the first-article programme (procedure
    proving, the ultimate-load article, the GVT) are counted separately
    in section 8 and are NOT on this curve.

      unit n   unit hours   lot avg h   cum hours
           1        378.0       378.0         378
           2        321.3       349.6         699
           5        259.2       304.8        1524
          10        220.3       269.0        2690
          25        177.7       223.8        5595
          50        151.1       192.9        9644
         100        128.4       165.4       16539

  UNIT COST at $95/h burdened, tooling $60,463 amortised over the lot
       lot   materials   labour h   labour $  tooling $   UNIT COST
         1      61,729      378.0     35,910     60,463     158,102
        10      61,729      269.0     25,554      6,046      93,329
       100      61,729      165.4     15,712        605      78,046
    materials are held constant: no volume discount is assumed, which
    is conservative at 100 and roughly right at 10.

    unit 1 to unit 100: -51% on cost, -56% on labour hours.
    At 100 aircraft materials and bought-in are 79% of unit cost
    and the engine alone is 36%. Beyond about 100 units this
    aircraft is a PROCUREMENT problem, not a manufacturing one.

    SENSITIVITY to the learning-curve assumption
        LC   unit 10 h   unit 100 h  unit cost 100
       80%       238.7        123.4         74,059
       85%       269.0        165.4         78,046
       90%       302.2        219.8         83,212
    The whole 80-90% band moves the 100-off unit cost by 11.7%. The
    learning-curve assumption is NOT what this estimate is sensitive to;
    the engine price is.

============================================================================================
6. ASSEMBLY SEQUENCE
============================================================================================
  Ordered, numbered, with the station, the tooling, the parts consumed,
  the check performed and the hours. The hours are the ONLY hours in this
  file: section 5's cost roll-up sums this list, and selfcheck() asserts
  the two agree.

  ── S1 LAYUP
      10  prepare and wax all moulds; apply release
          tooling  26M-90-5010/20/40/50/80/90
          parts    release agent
          check    release film continuity, visual
          hours      6.0   basis: per cure cycle, all tools
      20  cut ply kits from the nesting for one shipset
          tooling  CNC ply cutter / templates from loft DXF
          parts    carbon, glass cloth
          check    kit count against the ply schedule; roll and batch numbers recorded
          hours     14.0   basis: kit cutting, all zones
      30  lay up and bag wing skins, upper and lower
          tooling  26M-90-5010, 26M-90-5020
          parts    twill, UD, core, resin
          check    ply count and orientation witnessed before bagging; bag leak-down test
                   <= 50 mbar in 5 min
          hours     26.0   basis: 5.15 m^2 at 4.0 h/m^2 x 2 surfaces
      40  lay up spar caps and webs on the flat table, cure
          tooling  flat table + cap taper templates
          parts    UD carbon, +-45 cloth, resin
          check    cap thickness at 5 stations; web thickness; cure exotherm log
          hours     12.0   basis: cap area and web area from layer 2's spar
      50  lay up and bag fuselage half shells
          tooling  26M-90-5040, 26M-90-5050
          parts    twill, core, resin
          check    ply count witnessed; bag leak-down
          hours     16.0   basis: 2.31 m^2 at 4.0 h/m^2
      60  lay up empennage and control surfaces
          tooling  26M-90-5080, 26M-90-5090
          parts    twill, core, resin
          check    ply count; hinge-line land flatness
          hours     11.0   basis: 1.38 m^2 tail + surfaces
      70  wind/roll and cure the tail boom
          tooling  26M-90-5100 mandrel
          parts    UD and +-45 carbon, resin
          check    wall thickness at 3 stations; straightness on vee blocks
          hours      6.0   basis: one tube
      80  lay up bay recesses and bay walls
          tooling  26M-90-5070
          parts    twill, resin
          check    recess width and depth at each bay
          hours      8.0   basis: four recesses
      90  router-cut ribs, frames and closeouts from loft DXF
          tooling  CNC router
          parts    ply/foam/laminate stock
          check    first-article dimensional check against the DXF; spar cutout position
          hours      9.0   basis: 26 ribs + 28 frames
     100  POST-CURE the engine bay and all primary structure  [IRREVERSIBLE]
          tooling  26M-90-5260 oven
          check    part thermocouple reaches 80 C and holds 8 h; Tg verified by DMA on a
                   witness coupon from the same cure
          hours      5.0   basis: install's post-cure requirement; 2 h ramp + 8 h hold,
              attended at start and end only
     110  demould, trim and weigh every part
          tooling  trim jigs, scribe lines
          check    part mass against the drawing; profile check on the master
          hours     13.0   basis: all parts, one shipset
     120  NDI: tap test 100%, C-scan the primary structure
          tooling  ultrasonic C-scan
          check    no indication above the allowable damage limit of section 7
          hours     10.0   basis: wing skins, spar, fuselage shells, boom

  ── S2 WING
     130  bond spar caps to webs; cure  [IRREVERSIBLE]
          tooling  26M-90-5200 wing box jig
          parts    spar caps, webs, adhesive
          check    bondline thickness by feeler at 5 stations; squeeze-out continuous
          hours      7.0   basis: one spar per panel, two panels
     140  bond ribs to spar in the jig; set washout
          tooling  26M-90-5200
          parts    ribs, spar, adhesive
          check    rib perpendicularity; tip rib twist -2.0 deg on the jig pads
          hours      9.0   basis: 13 ribs per panel x 2
     150  bond root fittings to the caps; ream lug bores in situ  [IRREVERSIBLE]
          tooling  26M-90-5200 + line reamer
          parts    root fittings, adhesive
          check    bore diameter H7; bore position to section 2.1; bond area by tap test
          hours      6.0   basis: 4 fittings
     160  install aileron servo, harness stub and hinge bearings INSIDE the panel
          tooling  26M-90-5250 hinge drill fixture
          parts    servo, rod end, bearings, wiring
          check    servo travel to the stops; free play at the horn before closure;
                   continuity to the root connector
          hours      5.0   basis: per panel x 2
     170  CLOSE the wing panel: bond upper skin to lower  [IRREVERSIBLE]
          tooling  26M-90-5200 + closure clamps
          parts    skins, spar/rib assembly, adhesive
          check    LAST-LOOK inspection signed off BEFORE adhesive is applied; bondline
                   squeeze-out continuous around the whole perimeter
          hours      8.0   basis: per panel x 2
     180  bond the centre carry-through box; ream its bores  [IRREVERSIBLE]
          tooling  26M-90-5200
          parts    box, adhesive
          check    bore position and parallelism
          hours      5.0   basis: one box
     190  hang ailerons, fit and shim mass balance
          tooling  26M-90-5250
          parts    aileron, hinges, balance mass
          check    static balance on a hinge knife edge, S_beta <= 0, weighed to +-5 g;
                   free play <= 0.13 deg
          hours      6.0   basis: flutter's mass-balance requirement

  ── S3 FUSELAGE
     200  bond frames and bay walls into the port half shell  [IRREVERSIBLE]
          tooling  26M-90-5210 fuselage jig
          parts    frames, bay walls, adhesive
          check    frame station positions to +-1 mm; bay width per section 3 stack 2
          hours     14.0   basis: 28 frames + 4 bays
     210  bond firewall and engine-bay structure  [IRREVERSIBLE]
          tooling  26M-90-5210
          parts    firewall, doublers, adhesive
          check    firewall perpendicularity to the thrust axis; post-cure certificate
                   for this part checked
          hours      5.0   basis: one firewall
     220  bond catapult shoe backing frame and the keel run  [IRREVERSIBLE]
          tooling  26M-90-5210
          parts    backing frame, adhesive
          check    shoe pad plane z position per section 3 stack 3
          hours      5.0   basis: one frame
     230  drill the ejector foot pattern in all four bays
          tooling  26M-90-5240 bushed drill fixture
          check    pattern position per section 2.4; one setup, no re-fixturing
          hours      3.0   basis: four bays in one setup
     240  install bay-internal wiring, release units and ejectors
          tooling  -
          parts    release units, ejectors, harness
          check    initiator circuit resistance and no-fire margin; latch grip test
          hours      7.0   basis: four bays
     250  CLOSE the fuselage: bond starboard half to port  [IRREVERSIBLE]
          tooling  26M-90-5210 + closure clamps
          parts    half shells, adhesive
          check    LAST-LOOK signed off BEFORE adhesive; split-line bondline continuous;
                   internal boroscope through the access cutouts after cure
          hours      9.0   basis: one closure
     260  trim access cutouts, bond nutplates and doublers
          tooling  -
          parts    nutplates, doublers
          check    panel fit and flushness
          hours      5.0   basis: 

  ── S4 EMPENNAGE
     270  bond HT and fin boxes; hang elevator and rudder  [IRREVERSIBLE]
          tooling  26M-90-5220 empennage jig
          parts    tail parts, hinges, adhesive
          check    HT incidence -6.0 deg; fin squareness; free play <= 0.26 deg on the
                   rudder
          hours      9.0   basis: one empennage
     280  fit tail servos, linkages and mass balances
          tooling  -
          parts    servos, rod ends, balance masses
          check    static balance each surface; free play; travel to the stops
          hours      5.0   basis: 
     290  bond the boom to the empennage and the aft frame fitting  [IRREVERSIBLE]
          tooling  26M-90-5220
          parts    boom, fittings, adhesive
          check    boom axis alignment to the fin plane and the HT chord plane
          hours      4.0   basis: 

  ── S5 SYSTEMS
     300  install engine, mount and isolators; LIQUID SHIM the plate
          tooling  -
          parts    engine, mount plate, isolators, shim
          check    shim thickness 0.25-0.75 mm; bolts to 7.3 N.m; thrust-line alignment
                   per section 2.5
          hours      8.0   basis: section 2.5's shim requirement
     310  install cowl, cooling duct and exhaust with its standoff
          tooling  -
          parts    cowl, duct, exhaust, shield
          check    duct inlet and exit area; exhaust-to-structure standoff per install
          hours      6.0   basis: 
     320  install fuel system and pressure-test
          tooling  -
          parts    tank, pump, lines
          check    leak test at 1.5x working pressure, 10 min, no drop
          hours      5.0   basis: 
     330  install alternator, PMU, battery and bond straps
          tooling  -
          parts    alternator, PMU, battery
          check    bonding resistance < 10 mohm; insulation resistance > 20 Mohm at 500 V
          hours      6.0   basis: 
     340  lay in the harness, clamp and terminate
          tooling  harness board
          parts    harness, connectors
          check    continuity and insulation on every run; clamp pitch <= 300 mm
          hours     12.0   basis: 10 runs from sys's wire table
     350  install avionics, air data, GNSS and radios
          tooling  -
          parts    autopilot, probes, radios, antennas
          check    power-on BIT; antenna VSWR < 2.0:1
          hours      8.0   basis: 
     360  pack and install the recovery system
          tooling  packing table, tensioner
          parts    canopy, bag, mortar, cutters, airbag
          check    pack density and pack volume; two-person witnessed pack card; cutter
                   lot numbers recorded
          hours      9.0   basis: rec's pack; a packing card is a controlled document

  ── S6 FINAL MATE
     370  mate wing to fuselage in the fixture, fit root bolts
          tooling  26M-90-5230 final mate fixture
          parts    wing, fuselage, root bolts
          check    wing incidence each panel and the panel-to-panel difference per
                   section 3 stack 1; symmetry to the plane of symmetry
          hours      6.0   basis: the first time the aircraft exists
     380  mate empennage; align tail to the wing chord plane
          tooling  26M-90-5230
          parts    empennage, fasteners
          check    HT incidence relative to the WING, not to the boom; fin squareness
          hours      4.0   basis: 
     390  fit the catapult shoe and holdback
          tooling  26M-90-5230
          parts    shoe, fasteners
          check    shoe pad plane and axis per section 2.3 and stack 3
          hours      3.0   basis: 
     400  close all panels, fair and paint
          tooling  -
          parts    panels, filler, paint
          check    surface waviness on the wing upper surface; mass of applied finish
          hours     14.0   basis: finish is a real mass and a real hour bucket

  ── S7 RIGGING
     410  rig control surfaces to the commanded throws
          tooling  throw board, inclinometer
          check    aileron +-20 deg, elevator +-25 deg, rudder +-25 deg, each +-1 deg
          hours      5.0   basis: dyn's mechanical limits
     420  measure free play on every surface
          tooling  free-play gauge, 0.1 N.m arm
          check    <= 0.13 deg (ailerons, elevator), <= 0.26 deg (rudder), actuator
                   powered
          hours      3.0   basis: flutter's GVT acceptance, applied to every aircraft
     430  verify control-surface static balance in situ
          tooling  balance beam
          parts    trim masses
          check    S_beta <= 0 on every surface; trim mass recorded
          hours      2.0   basis: flutter's mass-balance requirement
     440  weigh and determine empty mass and CG
          tooling  26M-90-5270 weighing fixture
          check    empty mass and CG within the band of section 8
          hours      4.0   basis: three load cells, levelled to the waterline datum

  ── S8 ACCEPTANCE
     450  ground ATP: electrical, release, recovery, datalink
          tooling  test set
          check    every line of section 8's ground ATP
          hours     10.0   basis: 
     460  engine run to the CHT and alternator acceptance
          tooling  run stand, load bank
          parts    fuel
          check    CHT <= 200 C; alternator >= 384 W at 6500 rpm
          hours      6.0   basis: 
     470  structural proof load
          tooling  26M-90-5280 whiffletree
          check    deflection within the acceptance band, permanent set within the limit
                   of section 8
          hours      7.0   basis: recurring proof, not the first-article ultimate test
     480  flight acceptance support (build-up cards)
          tooling  telemetry, instrumentation
          parts    fuel
          check    every card of section 8's flight ATP
          hours     12.0   basis: engineering support hours, not aircrew

    TOTAL, FIRST UNIT                              378.0 h

  IRREVERSIBLE STEPS AND THE LAST CHANCE TO INSPECT
  A bonded closure hides its joint forever. Every one of these steps has
  a MANDATORY HOLD POINT immediately before it: the inspection of section
  7 is signed off, by a second person, BEFORE adhesive is applied. There
  is no rework path past any of them that does not involve cutting a
  structural skin.

    op 30  lay up and bag wing skins, upper and lower
      LAST LOOK: the ply stack — once bagged, only C-scan sees it

    op 50  lay up and bag fuselage half shells
      LAST LOOK: the shell stack

    op 100  POST-CURE the engine bay and all primary structure
      IRREVERSIBLE

    op 130  bond spar caps to webs; cure
      IRREVERSIBLE
      LAST LOOK: the cap-to-web bondline

    op 150  bond root fittings to the caps; ream lug bores in situ
      IRREVERSIBLE
      LAST LOOK: the fitting-to-cap bond — the highest-load bondline on the aircraft
                 and it is never visible again

    op 160  install aileron servo, harness stub and hinge bearings INSIDE the panel
      LAST LOOK: everything inside the wing: servo, wiring, bearing seats

    op 170  CLOSE the wing panel: bond upper skin to lower
      IRREVERSIBLE
      LAST LOOK: THE WHOLE WING INTERIOR. Nothing inside is reachable again without
                 cutting the skin.

    op 180  bond the centre carry-through box; ream its bores
      IRREVERSIBLE
      LAST LOOK: the carry-through box interior and its bore alignment. The box takes
                 the whole wing bending moment across the centreline and nothing
                 inside it is reachable again.

    op 200  bond frames and bay walls into the port half shell
      IRREVERSIBLE
      LAST LOOK: each frame-to-shell bond individually. They stay VISIBLE until op
                 250 closes the shell, so this is the last look at the bond ITSELF
                 but not the last look into the fuselage.

    op 210  bond firewall and engine-bay structure
      IRREVERSIBLE
      LAST LOOK: the firewall doubler bondline that carries the engine bolt bearing
                 install sizes. Once the shell closes it can only be inspected from
                 the engine bay, with the engine off.

    op 220  bond catapult shoe backing frame and the keel run
      IRREVERSIBLE
      LAST LOOK: the shoe backing frame bond, which carries the whole launch load and
                 closes behind the keel

    op 250  CLOSE the fuselage: bond starboard half to port
      IRREVERSIBLE
      LAST LOOK: EVERY INTERNAL BOND AND EVERY FRAME. After this the only access is
                 through the panels of 26M-20-4010.

    op 270  bond HT and fin boxes; hang elevator and rudder
      IRREVERSIBLE
      LAST LOOK: the HT and fin box interiors and their spar-to-skin bonds, and the
                 hinge bearing seats before the surfaces are hung.

    op 290  bond the boom to the empennage and the aft frame fitting
      IRREVERSIBLE
      LAST LOOK: the boom end bonds — a joint flutter's model assumes is a clamp, not
                 a spring

    11 irreversible operations, 13 last-look points.
    The two wing/fuselage CLOSURES (ops [170, 250]) are the two
    that hide the most: between them they close every internal bond,
    every frame, the servo installations and the wiring.

  RIGGING — the numbers the flight-dynamics work needs, applied here
    CONTROL THROWS, to dyn's mechanical limits, each +-1 deg:
      elevator   +- 25.0 deg   (surface area   1103 cm^2 each, 1 off)
      rudder     +- 25.0 deg   (surface area   1270 cm^2 each, 1 off)
      aileron    +- 20.0 deg   (surface area    974 cm^2 each, 2 off)
      Layer 2's roll case uses 20 deg of aileron and its trim gate
      15 deg of elevator; the mechanical stops are set BEYOND those so
      the commanded case is inside the travel, not on it.
    FREE PLAY, measured at +-0.1 N.m applied hinge moment with the
      actuator powered: <= 0.13 deg (ailerons,
      elevator), <= 0.26 deg (rudder). Section 3's
      stack-up 5 shows the build closes this only with the rod ends and
      bearings of section 2.6 fitted.
    MASS BALANCE, flutter's requirement, applied to every surface:
      each surface statically balanced about its hinge to S_beta <= 0
      (nose-heavy or neutral), weighed on a hinge-line knife edge to
      +-5 g. flutter shows the elevator FAILS its flutter requirement
      unbalanced, so this is not a refinement.
    WEIGHING AND CG, op 110:
      three load cells under the two main jack points and the tail;
      aircraft levelled to the waterline datum with an inclinometer on
      the datum pads of 26M-00-4010; fuel drained, stores absent,
      recovery pack installed. Acceptance band in section 8.

============================================================================================
7. INSPECTION AND QUALITY
============================================================================================
  128 key-characteristic instances across 46 drawings,
  116 distinct. Every one has a method, a stage,
  an acceptance criterion and a reject action. selfcheck() asserts the
  cover is complete in both directions — no KC without an inspection and
  no inspection for a KC nobody declared.

  drawing      key characteristic                          method
                                                           stage / accept / on reject
  26M-00-0010  overall length                              tape and datum pads
                                                           final mate | +-5 mm on the GA |
                                                               reject: re-shim the empennage
                                                               joint
               wing incidence relative to the fuselage datuminclinometer on the root and tip
                   rib datum pads
                                                           final mate | section 3 stack-up 1
                                                               | reject: shim the root
                                                               fitting; re-measure
               empty CG                                    three load cells, levelled
                                                           acceptance | section 8 band |
                                                               reject: ballast to the band
                                                               and re-weigh
  26M-00-4010  datum target positions on the fuselage tooling holesCMM or optical tracker
                                                           jig prove-out | +-0.1 mm |
                                                               reject: re-machine the jig
                                                               pads
  26M-10-1010  wing incidence, each panel                  inclinometer on the rib datum
      pads      
                                                           wing assembly | section 3
                                                               stack-up 1, single panel |
                                                               reject: shim; re-measure
               panel-to-panel incidence difference         inclinometer, both panels on the
                   mate fixture
                                                           final mate | section 3 stack-up
                                                               1, difference | reject: shim
                                                               the lighter panel
               aileron hinge-line straightness             straightedge and feeler on the
                   hinge axis
                                                           wing assembly | 0.5 mm over the
                                                               span, section 2.6 | reject:
                                                               re-drill through the fixture
               aileron free play                           free-play gauge at +-0.1 N.m
                                                           rigging | flutter limit, section
                                                               2.6 | reject: replace the rod
                                                               end
  26M-10-2010  spar cap thickness at the root              micrometer at 5 stations +
      cured-ply count
                                                           layup | ply count per lam's
                                                               schedule, thickness +-1 ply |
                                                               reject: scrap the cap
               web thickness                               micrometer
                                                           layup | +-1 ply | reject: scrap
               skin-to-spar bondline                       tap test 100% + C-scan on the
                   first article
                                                           before closure | no disbond > 25
                                                               mm | reject: cut and re-bond,
                                                               or scrap the panel
               panel aerofoil profile                      profile gauge off the master
                   model      
                                                           demould | 1.0 mm profile of a
                                                               surface | reject: re-mould
  26M-10-2020  static balance about the hinge              hinge-line knife edge, weighed
                                                           rigging | S_beta <= 0, +-5 g |
                                                               reject: adjust the balance
                                                               mass
               free play                                   free-play gauge at +-0.1 N.m
                                                           rigging | flutter limit | reject:
                                                               replace the rod end
               hinge-line straightness                     straightedge and feeler
                                                           assembly | 0.5 mm over the span |
                                                               reject: re-drill
  26M-10-2030  lug bore position                           CMM or bore gauge from the datum
                                                           wing assembly | section 2.1
                                                               position tolerance | reject:
                                                               bush and re-ream
               lug bore parallelism                        CMM
                                                           wing assembly | section 2.1 |
                                                               reject: bush and re-ream
               box incidence                               inclinometer on the box datum
                   pads      
                                                           wing assembly | section 3
                                                               stack-up 1 | reject: shim
  26M-10-3010  ply count and drop-off stagger              witness before bagging,
      photographed    
                                                           layup | per lam's schedule |
                                                               reject: strip and re-lay
               cap width                                   caliper
                                                           layup | +-1 mm | reject: trim or
                                                               scrap
  26M-10-3020  web thickness                               micrometer
                                                           layup | +-1 ply | reject: scrap
               fibre angle                                 protractor on the ply, witnessed
                                                           layup | +-3 deg on any structural
                                                               ply | reject: strip and
                                                               re-lay
  26M-10-3030  rib profile to the loft                     first-article CMM against the DXF
                                                           routing | +-0.15 mm | reject:
                                                               re-cut
               spar cutout position                        go/no-go gauge
                                                           routing | +-0.15 mm | reject:
                                                               re-cut
  26M-10-3040  laminate thickness                          micrometer, 5 points per part
                                                           demould | +-1 ply | reject: scrap
               core position and ramp                      visual against the core plan;
                   C-scan    
                                                           before closure | 3:1 ramp
                                                               minimum, no gap | reject:
                                                               re-work the ramp
               trim line                                   scribe line and template
                                                           trim | +-0.5 mm | reject: re-trim
  26M-10-3050  mass                                        scale
                                                           detail part | +-2% of the drawing
                                                               mass | reject: re-make
               position forward of the hinge               caliper from the hinge axis
                                                           rigging | +-1 mm | reject:
                                                               re-seat
  26M-10-3060  bore diameter and position                  plug gauge and CMM
                                                           detail part | H7, section 2.1 |
                                                               reject: bush and re-ream
               bore perpendicularity to the chord plane    CMM
                                                           detail part | section 2.1 |
                                                               reject: re-machine
               bond area to the cap                        tap test 100%
                                                           before closure | no disbond > 25
                                                               mm | reject: cut and re-bond
  26M-20-1010  shell profile to the loft                   profile gauge off the master
                                                           demould | 1.0 mm profile of a
                                                               surface | reject: re-mould
               frame station positions                     tape from station 0 in the jig
                                                           fuselage assy | +-1 mm | reject:
                                                               re-position before cure
               bay width at the recess roof                bore gauge across the recess at 3
                   stations
                                                           before closure | section 3
                                                               stack-up 2 — WHICH DOES NOT
                                                               CLOSE | reject: see section 9
               closing bondline                            squeeze-out continuity 100% +
                   boroscope 
                                                           at closure | continuous bead, no
                                                               dry length > 25 mm | reject:
                                                               inject; if inaccessible,
                                                               scrap the assembly
  26M-20-2010  profile to the loft offsets                 offset table check at 7
      waterlines      
                                                           demould | 1.0 mm | reject:
                                                               re-mould
               trim to the split line                      straightedge on the split line
                                                           trim | +-0.5 mm | reject: re-trim
               laminate thickness                          micrometer, 5 points per part
                                                           demould | +-1 ply | reject: scrap
  26M-20-2020  saddle plane parallelism to datum A         inclinometer/CMM
                                                           fuselage assy | section 3
                                                               stack-up 1 | reject: shim
               lug bore position                           CMM or bore gauge from the datum
                                                           wing assembly | section 2.1
                                                               position tolerance | reject:
                                                               bush and re-ream
  26M-20-3010  frame profile                               first-article CMM against the DXF
                                                           routing | +-0.15 mm | reject:
                                                               re-cut
               station position                            tape from station 0
                                                           fuselage assy | +-1 mm | reject:
                                                               re-position
               frame plane perpendicularity                square from the jig datum
                                                           fuselage assy | 0.5 mm over the
                                                               frame depth | reject:
                                                               re-position
  26M-20-3020  bolt pattern position                       drill fixture, then CMM the first
      article
                                                           detail part | section 2.5 |
                                                               reject: bush and re-drill
               plane perpendicularity to the thrust line   optical/laser alignment from the
                   crankshaft axis
                                                           systems install | section 2.5 |
                                                               reject: re-shim
               post-cure state                             cure chart + DMA on the witness
                   coupon  
                                                           post-cure | Tg >= 105 C | reject:
                                                               re-run the post-cure; a
                                                               second failure scraps the
                                                               part
  26M-20-4010  panel flushness                             step gauge
                                                           final | +-0.5 mm | reject:
                                                               re-shim the doubler
  26M-30-1010  HT incidence relative to datum A            inclinometer on the mate fixture
                                                           final mate | +-0.25 deg | reject:
                                                               shim the boom fitting
               fin squareness to datum B                   square from the plane of symmetry
                                                           final mate | +-0.5 deg | reject:
                                                               shim
               hinge-line straightness, both surfaces      straightedge and feeler
                                                           empennage assy | 0.5 mm | reject:
                                                               re-drill through the fixture
  26M-30-2010  wall thickness                              micrometer at 3 stations
                                                           demould | +-1 ply | reject: scrap
               straightness over the length                vee blocks and dial gauge
                                                           demould | 1.0 mm over the boom
                                                               length | reject: scrap
               torsional stiffness                         torsion rig on the first article
                   of each batch
                                                           first article | within 10% of
                                                               flutter's GJ | reject: review
                                                               the layup
  26M-30-2020  incidence                                   inclinometer
                                                           empennage assy | +-0.25 deg |
                                                               reject: shim
               hinge line                                  straightedge and feeler
                                                           empennage assy | 0.5 mm | reject:
                                                               re-drill
  26M-30-2030  squareness to datum B                       square from the plane of symmetry
                                                           final mate | +-0.5 deg | reject:
                                                               shim
               hinge line                                  straightedge and feeler
                                                           empennage assy | 0.5 mm | reject:
                                                               re-drill
  26M-30-3010  static balance                              balancer
                                                           receiving | manufacturer's class
                                                               | reject: reject to the
                                                               supplier
               free play                                   free-play gauge at +-0.1 N.m
                                                           rigging | flutter limit | reject:
                                                               replace the rod end
               throw                                       throw board and inclinometer
                                                           rigging | +-1 deg | reject:
                                                               re-set the stops
  26M-30-3020  static balance                              balancer
                                                           receiving | manufacturer's class
                                                               | reject: reject to the
                                                               supplier
               free play                                   free-play gauge at +-0.1 N.m
                                                           rigging | flutter limit | reject:
                                                               replace the rod end
               throw                                       throw board and inclinometer
                                                           rigging | +-1 deg | reject:
                                                               re-set the stops
  26M-40-2010  plate thickness                             micrometer
                                                           detail part | +-0.1 mm | reject:
                                                               re-machine
               bolt-group position                         drill fixture then CMM
                                                           detail part | section 2.5 |
                                                               reject: bush and re-drill
               isolator stud position                      CMM
                                                           detail part | +-0.1 mm | reject:
                                                               re-machine
  26M-40-3010  thickness                                   micrometer
                                                           detail part | +-0.1 mm | reject:
                                                               re-machine
               flatness                                    surface plate and feeler
                                                           detail part | liquid-shimmed,
                                                               section 2.5 | reject: shim
               hole pattern                                drill fixture
                                                           detail part | section 2.5 |
                                                               reject: bush
  26M-40-3020  inlet area                                  template
                                                           systems install | +-5% | reject:
                                                               re-work
               exit area                                   template
                                                           systems install | +-5% | reject:
                                                               re-work
               standoff to the exhaust                     gauge block
                                                           systems install | install's
                                                               computed standoff | reject:
                                                               re-route
  26M-40-3030  diameter                                    tape
                                                           receiving | +-2 mm | reject:
                                                               reject to the supplier
               track                                       track gauge at the tip
                                                           systems install | section 2.5's
                                                               blade track | reject: re-shim
                                                               the hub
               static balance                              balancer
                                                           receiving | manufacturer's class
                                                               | reject: reject to the
                                                               supplier
  26M-40-4010  thrust-line alignment                       laser from the crankshaft axis
                                                           systems install | section 2.5 |
                                                               reject: re-shim the mount
               isolator preload                            torque wrench + witness mark
                                                           systems install | 7.3 N.m |
                                                               reject: replace the isolator
                                                               and re-torque
               cooling duct area                           template at inlet and exit
                                                           systems install | +-5% of
                                                               install's area | reject:
                                                               re-work the duct
               CHT sensor position                         visual against the installation
                   drawing 
                                                           systems install | on the hottest
                                                               head fin root | reject:
                                                               re-position
  26M-40-4020  tank volume                                 fill and measure
                                                           systems install | +-2% | reject:
                                                               re-make
               vent routing                                visual against the drawing
                                                           systems install | no trap, vent
                                                               above the full level |
                                                               reject: re-route
               pickup submergence under g                  tilt the airframe to the attitude
                   and observe
                                                           systems install | pickup wetted
                                                               at all attitudes in the
                                                               envelope | reject:
                                                               re-position
  26M-50-4010  harness routing and clamp pitch             visual against the drawing
                                                           systems install | clamp pitch <=
                                                               300 mm | reject: re-clamp
               bonding resistance                          milliohm meter
                                                           systems install | < 10 mohm |
                                                               reject: clean and re-bond
               alternator output                           load bank at rated rpm
                                                           acceptance | >= 384 W | reject:
                                                               reject the alternator
  26M-50-4020  wire gauge per run                          visual against sys's wire table
                                                           systems install | as tabled |
                                                               reject: re-make the run
               connector keying                            mate check
                                                           systems install | every connector
                                                               uniquely keyed | reject:
                                                               re-key
               continuity and insulation                   continuity + 500 V insulation
                   test      
                                                           systems install | > 20 Mohm |
                                                               reject: re-terminate
  26M-50-4030  servo linkage lost motion                   dial gauge at the horn
                                                           rigging | section 3 stack-up 5 |
                                                               reject: replace the rod end
               surface throw                               throw board
                                                           rigging | +-1 deg | reject:
                                                               re-set the stops
               control-run friction                        breakout torque at the horn
                                                           rigging | < 10% of the servo
                                                               stall torque | reject: free
                                                               the run
  26M-50-4040  antenna position and ground plane           visual + VSWR
                                                           systems install | VSWR < 2.0:1 |
                                                               reject: re-position
               feeder loss                                 VNA insertion loss
                                                           systems install | within sys's
                                                               link budget | reject: replace
                                                               the feeder
  26M-60-1010  recess profile                              profile gauge off the bay plug
                                                           before closure | section 2.4 |
                                                               reject: re-work
               bay width at the recess roof                bore gauge across the recess at 3
                   stations
                                                           before closure | section 3
                                                               stack-up 2 — WHICH DOES NOT
                                                               CLOSE | reject: see section 9
               ejector foot resultant position             CMM from the bay datum, and a
                   load-cell balance check on the pair
                                                           bay assembly | section 3 stack-up
                                                               4 — WHICH DOES NOT CLOSE WITH
                                                               SPRINGS | reject: see section
                                                               9
               sway pad clearance                          feeler with a master store fitted
                                                           bay assembly | 8 mm all round |
                                                               reject: re-shim
  26M-60-2010  recess width                                bore gauge
                                                           before closure | section 3
                                                               stack-up 2 | reject: see
                                                               section 9
               recess depth                                depth gauge
                                                           before closure | +-1 mm | reject:
                                                               re-work
               roof flatness                               straightedge and feeler
                                                           before closure | 0.5 mm | reject:
                                                               re-work
  26M-60-2020  foot pad position                           CMM through the drill fixture
                                                           bay assembly | section 2.4 |
                                                               reject: bush and re-drill
               spring rate matching                        load cell at the working
                   deflection, both units
                                                           receiving | section 3 stack-up 4
                                                               | reject: reject; see
                                                               R-MFG-EJ
               stroke                                      dial gauge
                                                           bay assembly | +-2 mm | reject:
                                                               re-work
  26M-60-2030  latch grip                                  pull test with a master store
                                                           bay assembly | grip > 3x the 1 g
                                                               store weight, no release |
                                                               reject: reject
               initiator circuit resistance                4-wire milliohm meter, no-fire
                   current  
                                                           systems install | measured at <
                                                               1.0 A | reject: re-terminate
  26M-60-3010  pad position                                CMM
                                                           detail part | section 2.4 |
                                                               reject: re-machine
               pad flatness                                surface plate
                                                           detail part | 0.05 mm | reject:
                                                               re-machine
  26M-70-1010  riser attachment strength                   proof pull on the first article
      of each batch
                                                           first article | 1.5x the reefed
                                                               opening load rec computes |
                                                               reject: re-design the
                                                               attachment
               cutter installation                         visual + lot number recorded
                                                           packing | two cutters, opposed,
                                                               on the reefing line | reject:
                                                               re-pack
               mortar bore axis                            inclinometer/laser from the datum
                                                           systems install | +-2 deg of the
                                                               design ejection vector |
                                                               reject: re-shim
               pack density                                pack volume and mass
                                                           packing | within 10% of rec's
                                                               packed volume | reject:
                                                               re-pack
  26M-70-2010  cloth strength and areal weight             certificate + coupon per roll
                                                           receiving | MIL-C-7020 Type I |
                                                               reject: reject the roll
               seam strength                               coupon from the same thread and
                   machine setting
                                                           sewing | >= 80% of the cloth
                                                               strength | reject: re-sew
               line length                                 tape under 50 N tension
                                                           sewing | +-1% and matched line to
                                                               line | reject: re-make
  26M-70-2020  barrel bore axis relative to datum          laser
                                                           systems install | +-2 deg |
                                                               reject: re-shim
               sabot fit                                   go/no-go
                                                           receiving | sliding fit, no bind
                                                               | reject: reject
               stow tension                                spring balance on a stow
                                                           packing | 30 N +-20% per stow |
                                                               reject: re-pack
  26M-70-2030  stroke                                      dial gauge
                                                           bay assembly | +-2 mm | reject:
                                                               re-work
               vent area                                   template
                                                           receiving | +-5% | reject: reject
               inflation time                              timed inflation on the bench
                                                           first article | <= 0.60 s |
                                                               reject: reject the inflator
  26M-80-2010  shoe pad plane position relative to datum A CMM/height gauge from the
      waterline datum
                                                           fuselage assy | section 3
                                                               stack-up 3 | reject: shim the
                                                               shoe
               shoe axis squareness to datum B             square/CMM
                                                           fuselage assy | section 3, the
                                                               binding limit | reject:
                                                               re-shim
               backing frame bond area                     tap test 100% + C-scan
                                                           before closure | no disbond > 25
                                                               mm | reject: cut and re-bond
  26M-80-3010  pad spacing                                 CMM
                                                           detail part | +-0.05 mm | reject:
                                                               re-machine
               pad flatness                                surface plate
                                                           detail part | 0.05 mm | reject:
                                                               re-machine
               axis                                        CMM
                                                           detail part | section 3, the
                                                               binding limit | reject:
                                                               re-machine
  26M-80-4010  point position relative to the datum        tape/CMM
                                                           final | +-2 mm | reject:
                                                               re-position

  NDI FOR THE COMPOSITE PRIMARY STRUCTURE
  The allowable damage limit is what BUYS lam's damage knockdown. lam
  applies a factor of 0.65 on 0-deg compression for 'damage (BVID / open hole)',
  and that factor is only
  honest if damage of that size is actually found. The ADL is not
  computed here — it comes from a compression-after-impact coupon
  programme — so it is a REQUIREMENT with a number:
    R-MFG-NDI-1  ADL = 25 mm diameter delamination or disbond, and
                 1.0 mm of dent depth measured after 48 h relaxation.
    R-MFG-NDI-2  The NDI method shall demonstrate detection of a 12.5 mm
                 flaw at the deepest ply interface of the thickest
                 laminate, on a reference standard with implanted
                 defects made from the SAME layup and cure. A method
                 whose threshold equals the limit finds the limit only
                 on average.

  method                    what it is for                          stage             
    tap test, 100%            disbond and near-surface delamination   every bond, before
        closure
    ultrasonic C-scan         delamination, porosity, disbond, depth  spar, skins, shells,
        boom
    through-transmission UT   thick or double-skinned regions         root joint area   
    X-ray / CT                core crush, foreign object, adhesive voidsfirst article and on
        dispute
    dye penetrant             cracks in machined fittings             detail part       
    visual + boroscope        closed-bay bonds after closure          after every closure
    Tap test alone is NOT sufficient for the spar-to-skin bond: it
    finds disbonds but not porosity, and porosity is what a wet layup
    produces. C-scan is the method of record for primary structure.

  PROCESS CONTROL
    RESIN AND FIBRE TRACEABILITY
      every roll and every resin batch carries a lot number recorded
      against the serial number of every part made from it; shelf life
      12 months from manufacture at 20 C, and an
      out-of-life batch is scrapped, not re-tested.
    HUMIDITY AND TEMPERATURE
      layup room <= 65% RH and 18-25 C, logged continuously.
      Amine-cured epoxy blushes above that and the bond surface is
      then contaminated in a way no inspection after closure can see.
    CURE MONITORING
      every cure logged from at least 3 thermocouples (tool, part,
      air) with the PART thermocouple controlling. A witness coupon is
      laid up alongside every primary-structure cure, from the same
      batch, and is the article the acceptance tests below are run on.
      Post-cure: 80 C for 8 h with the part at temperature,
      Tg verified by DMA on the witness coupon, accept Tg >= 105 C.

    FIBRE VOLUME — AND WHY THE BAND HAS NO LOWER TOLERANCE
      lam's fibre volume 0.450 is the value that REPRODUCES layer 2's
      E_UD = 95 GPa through the rule of mixtures
      (E1 = eta Vf Ef + (1-Vf) Em, eta 0.90): 95.0 GPa.
      Layer 2 sizes the spar cap by STIFFNESS, at exactly the 5% tip
      deflection limit. Tip deflection goes as 1/(E A), so:
           Vf    E1 GPa      dE   tip defl   vs limit  A_cap to fix
        0.480     101.1   +6.4%      117.4      -6.0%            85
        0.450      95.0   +0.0%      125.0      -0.0%            90
        0.430      90.9   -4.3%      130.6      +4.5%            94
        0.400      84.8  -10.7%      140.0     +12.0%           101
      (tip deflection limit 125.0 mm; nominal cap 90 mm^2)
      A cap sized EXACTLY at the limit has no fibre-volume tolerance:
      any shortfall busts the deflection limit on the day it is built.
      R-MFG-QA-1  Either the acceptance band on fibre volume is Vf >= 0.450
                  with NO lower tolerance — which no hand layup can hold —
                  or the spar cap is oversized to 97 mm^2 (+6.9%,
                  +67 g of spar cap) to buy a +-0.03 band. The second is
                  the only buildable answer and it is a LAYER 2 change,
                  not a shop-floor one. See UPSTREAM FINDING.

    VOID CONTENT
      acceptance <= 2% by volume (lam's design value),
      measured by acid digestion or matrix burn-off on the witness
      coupon of each primary-structure cure.
      Consequence, at the published ~7% loss of interlaminar shear
      strength per 1% of voids, against install's 30 MPa ILSS allowable:
         voids   ILSS loss   ILSS MPa   vs allowable
            1%          7%       32.4          +8.1%
            2%         14%       30.0          +0.0%
            3%         21%       27.6          -8.1%
            5%         35%       22.7         -24.4%
      At 5% voids the ILSS is -24% against the value
      install uses to size the firewall bolt bearing. The void band is a
      STRUCTURAL requirement, not a cosmetic one.

    ON REJECT — the general rule
      A non-conformance on a KC stops the routing at that operation. It
      is dispositioned by engineering against the analysis module that
      owns the number (the drawing's zone in section 1 names it), and a
      use-as-is disposition requires that module to be RE-RUN with the
      as-built value. That is the whole reason the drawing zones mirror
      the analysis files.

============================================================================================
8. ACCEPTANCE TEST PROCEDURE
============================================================================================
  8.1 THE CG ACCEPTANCE BAND — where it comes from
    Layers 1-2 compute the CG envelope from nominal masses at nominal arms. There is no
    build tolerance anywhere in it, so an as-built CG error has nothing to spend inside
    the envelope. What it can spend is the static-margin slack between the aft envelope
    limit and the stability floor layer 2 itself uses to call a margin acceptable.
    neutral point (layer 2)                     44.8% MAC
    aft CG limit (layer 2 envelope)             37.4% MAC
    static margin there                          7.4% MAC
    stability floor layer 2 judges against       5.0% MAC
    SLACK available to a build error             2.4% MAC  = 12.3 mm
    share allocated to the build (ASSUMED)        50%
    ACCEPTANCE BAND ON THE CG ARM           +-    6.1 mm  (1.20% MAC)

  8.1a GAUGE CAPABILITY OF THE CG LINE — COMPLIANT ON THE EXISTING RIG
    weighing repeatability, 3 load cells    +-    2.0 mm  (0.39% MAC)
    gauge capability rule (band/uncertainty)      3.0 : 1   minimum
    achieved                                     3.07 : 1   PASS
    measurement consumes                          33%   of the band
    THIS FINDING IS NOW CLOSED, AND NOT BY ANYTHING THIS FILE DID.
    The finding was real when it was written: the band is a fixed
    50% share of the aft static-margin slack, the slack is
    (NP - 5%) - aft CG limit, and at the time the composed weight
    statement had pushed the aft limit so far back that the slack left
    a 1.394 mm band -- 0.70:1 against the 3:1 rule, with the rig
    unable to see it (both figures CITED from that revision, not
    re-derived: the wing shift moved the NP and both CG limits at once).
    LAYER 1 HAS SINCE MOVED THE WING STATION
    35 mm AFT to close the CG envelope. That moves the neutral
    point aft with it, and the slack is the distance from the aft CG
    limit up to (NP - 5%), so the slack grew and the band grew with it:
    buildable CG band                           6.15 mm
    aft static-margin slack                    12.29 mm   (2.39% MAC)
    neutral point                             44.77% MAC
    aft CG limit, layer 2                     37.38% MAC
    gauge ratio                                 3.07 : 1   vs 3:1
    The CG line of the ATP is therefore COMPLIANT ON THE EXISTING RIG.
    The margin is thin -- +2.4% on the rule, i.e. 0.15 mm of band
    to spare -- so it is a PASS that must be re-checked, not one that can
    be forgotten: any further aft movement of the CG limit, or any
    reduction of 50% in the build share, puts it back below the rule.
    THE BAND WAS NOT WIDENED TO ACHIEVE THIS. SHARE_CG_BUILD is still
    50% and CG_WEIGH_RESOLUTION is still +-2.0 mm; the
    configuration change closed it.

    THE THREE ROUTES OUT, ALL PRICED -- RETAINED BECAUSE THE PASS IS THIN
    (a) BUY RESOLUTION -- a rig capable at the band the aircraft has.
        required repeatability            +-  2.05 mm of CG
        the 2.0 mm rig is                      +2.4% finer than required
        With pads at x 0.357 and x 1.290 m (933 mm apart, ASSUMED
        rig layout on two layer-1 load-carrying frames) and an empty
        weight of 330 N, dx = (L/W) dR gives a reaction
        repeatability requirement of +-0.72 N = 74 gf, i.e.
        0.22% of aircraft weight, RSS over the three cells.
        The existing +-2.0 mm rig is FINER than the +-2.05 mm this route
        would have had to buy, so it ALREADY MEETS THE REQUIREMENT and no
        procurement is needed. The number is kept as the acceptance the
        rig must go on demonstrating, because it is the figure that
        reopens the finding if the rig degrades.
    (b) BUY MARGIN -- move the aft CG limit until the EXISTING rig is
        capable at the same 3:1.
        band the 2.0 mm rig can support        +-   6.0 mm
        slack that band needs at 50% share        2.33% MAC
        aft CG limit it implies                  37.44% MAC
        against layer 2's                        37.38% MAC
        MOVE STILL AVAILABLE, AFT                 0.06% MAC = 0.3 mm
        THE SIGN HAS REVERSED. This route USED to demand that the aft CG
        limit be bought forward. It no longer does: the band the rig can
        support is 6.0 mm and the aircraft has 6.1 mm, so the aft
        limit could move a further 0.3 mm AFT before the rule bit.
        That 0.3 mm is not spare stability to be spent -- it is the
        whole of the margin by which the rule is met, expressed as CG
        travel. Route (b) is therefore closed as a COST and open as a
        LIMIT: it is the budget against any future aft CG movement.
    (c) RE-ALLOCATE -- give the build the WHOLE slack and leave nothing
        for in-service growth.
        band at 100% share                     +-  12.3 mm   sufficient
        It is sufficient -- and it is still NOT ADOPTED, because the
        50% band already clears the rule and the other 6.1 mm is
        reserved for in-service growth, which is what actually eats a
        UAV's aft margin. Spending it would be a decision, not a fix.

    ADOPTED: NONE OF THE THREE IS NEEDED. R-MFG-ATP-CG stands, but as
    an ACCEPTANCE ON THE EXISTING RIG rather than a procurement:
    the weighing and CG fixture 26M-90-5270 shall demonstrate a CG
    repeatability of +-2.05 mm or better on a reference mass of
    33.6 kg, by ten consecutive determinations with the article
    removed and re-levelled between each. The specified rig is +-2.0 mm,
    which meets it with +2.4% to spare -- so the demonstration is a
    CONFIRMATION, not a hurdle, and until it is run the CG line is
    accepted as compliant on the rig's rated repeatability.
    NOTE the direction of the risk: the remaining 6.1 mm is reserved for
    IN-SERVICE mass growth. The pass above is +2.4% on the rule;
    an aft CG drift of more than 0.3 mm in service reopens this
    finding, and that is the number to watch, not the band.

  8.2 THE STRUCTURAL PROOF TEST — load, location, acceptance
    proof factor                             1.00 x LIMIT
    load factor at proof                     4.72 g  (layer 2 N_LIMIT_POS)
    load per panel                           1038 N  (106 kgf)
    root bending moment                      1147 N.m
    root shear                               1038 N
    whiffletree load points per panel           6
        pads   err inboard   err full span
           2        16.8%          100.0%
           3         9.5%          100.0%
           4         7.4%           32.2%
           6         4.7%           17.5%  <- selected
           8         3.7%           18.2%
          12         2.9%           10.0%
          16         2.3%            7.5%
    inboard = where M >= 25% of the root moment; tolerance 5%
    The full-span error does NOT converge — at 16 pads it is still 8%.
    That is a property of replacing a smooth load with point loads,
    not a rig defect: the largest FRACTIONAL error sits where the true
    moment is smallest. The proof test therefore proves the moment
    curve to 5% everywhere it exceeds 25% of the root value, and only to 18% outboard of
        that;
    the outer wing is cleared by coupon and by the flight envelope, not
    by this test, and the ATP says so rather than implying otherwise.
         pad   y from root m      load N   % of panel
           1           0.198       214.2        20.6%
           2           0.616       209.0        20.1%
           3           1.035       188.1        18.1%
           4           1.452       174.3        16.8%
           5           1.868       144.3        13.9%
           6           2.274       107.9        10.4%

    THE PREDICTED DEFLECTION — ONE answer, and where it comes from
    This was the blocking finding on this file: three predictions of one
    number, so no band could be written and G-11 could only RECORD. It is
    settled. `flutter` section 12.1 adjudicates it and publishes one
    prediction; this file reads it and does not re-derive it.
    sd.tip_deflection(), the sizing kernel         125.0 mm
    sd.deflection(), the same two-cap beam         125.0 mm
    flutter box, this-file laminates                75.5 mm
    PUBLISHED PREDICTION, as-built laminates        73.2 mm  <- the ATP number
    layer 2 design limit                           125.0 mm  (5% of semi-span)

    WHY THE FIRST TWO ARE NOT THE ANSWER, in one line each. sd.tip_deflection() is
    the function spar_size() BISECTS, so it returns the 125 mm limit by
    construction for any load and any mass; it is the sizing target read back.
    sd.deflection() re-integrates the adopted cap and agrees with it, which checks
    the integration and not the wing. Both carry CAPS ONLY — layer 2 sizes one web
    and no skin — and the article this test loads has skins. flutter's box carries
    them, and the 1.71x between the two is section content, not a discrepancy: the
    caps taper with the bending moment and the skins taper with chord, so the skin
    share of EI grows outboard exactly where the deflection integral has its lever
    arm.

    THE ACCEPTANCE BAND, and it is TWO bands because it has two jobs
      FIRST ARTICLE     62.3 to   89.0 mm   (-15% / +22%)
        The width is set by ONE physical quantity nobody can compute: the
        chordwise restraint on the +-45 skin, whose spanwise modulus is
        bounded by a factor of 2.7 between fully restrained and
        entirely free. A wider band than this would be dishonest and a
        narrower one would reject conforming wings.
      RECURRING       +-8.3% of the FIRST ARTICLE's own measured
        deflection, once that measurement has fixed the restraint factor.
        Build scatter only, RSS of:
          cap modulus, +-5% material scatter                  3.30%
          cap cured ply thickness, +-10%                      6.83%
          skin cured ply thickness, +-10%                     3.28%
          FE discretisation, 80 vs 160 elements               0.03%
      PERMANENT SET   <= 3.7 mm (5% of the prediction), unchanged.

    WHAT THE TEST NOW PROVES THAT IT DID NOT. A panel that measures inside the
    first-article band has the stiffness the aeroelastic model assumed, which is
    what the flutter and divergence clearances rest on. A panel that measures
    ABOVE 89 mm is soft — missing cap plies, a dry skin, or a disbonded
    cap-to-skin joint — and is rejected even though it survived the load without
    permanent set, which is the failure the old proof-only procedure could not
    see. A panel BELOW 62 mm is not a bonus: it means the section is not the
    section that was analysed, and it is rejected too.

    R-MFG-ATP-1  CLOSED. `flutter` publishes one prediction with a band
                 and this line judges against it.
    R-MFG-ATP-2  the FIRST ARTICLE's measured deflection shall be recorded
                 on the acceptance certificate and used to set the
                 recurring band. Until one article has been measured, the
                 first-article band applies to every panel.

    AND THE SECOND-ORDER CONSEQUENCE HAS INVERTED. This section used to report
    that a conforming aircraft measured against layer 2's own 125 mm limit FAILS.
    It does not: the prediction is 59% of the limit, so the wing has 1.71x of
    stiffness margin against its own requirement. That is not free — it is cap the
    aircraft is carrying because layer 2 sized stiffness on a caps-only section —
    and R-SD-STIFF-1 prices it. From this file's side it is the good kind of
    finding: the proof test can be run, judged, and passed.

  8.3 THE RECURRING ATP

    ── INCOMING — per batch, per lot, per item
      I-1   reinforcement fabric, each roll
            method  certificate + areal-weight cut coupon, 100 x 100 mm, 3 per roll
            ACCEPT  areal weight within +-5% of 0.240 kg/m^2 (UD) / 0.200 kg/m^2
                    (twill)
            source  lam
            on fail reject the roll
      I-2   resin and hardener, each batch
            method  certificate + gel-time check at 25 C on a 100 g mix + Tg by DSC on
                    a cured witness
            ACCEPT  gel time within the supplier band; cured Tg >= 65 C RT and >= 105
                    C after the 60 K post-cure
            source  install (post-cure requirement)
            on fail quarantine the batch
      I-3   resin shelf life and storage
            method  date-of-manufacture check against the store log
            ACCEPT  <= 12 months at 20 C, unopened; opened containers 3 months
            source  this file, ASSUMED
            on fail scrap; no extension without a re-test
      I-4   engine
            method  supplier test-cell sheet + receipt inspection of the mount face
            ACCEPT  declared shaft power at 6500 rpm >= 2.80 kW (layer 1's match);
                    mount face flat within 0.014 mm (the bolt's own stretch at preload
                    — section 2.4)
            source  pd, install
            on fail return to supplier
      I-5   propeller
            method  static balance on knife edges + track check on the acceptance hub
            ACCEPT  track <= 3.16 mm tip-to-tip; static unbalance <= 161 g.mm (both
                    from the same 20% share of install's 374 N primary shaking force)
            source  install (shaking force)
            on fail reject; do not sand to balance
      I-6   servos, every unit
            method  no-load travel, centring and free play on a bench fixture
            ACCEPT  free play at the output <= 0.10 deg; travel >= 29 deg (15% beyond
                    the largest commanded throw)
            source  dyn, flutter
            on fail reject the servo; do not shim it
      I-7   alternator
            method  output into a resistive load on a bench drive
            ACCEPT  >= 384 W at 6500 rpm, hot (>= 60 min run)
            source  sys R (alternator)
            on fail reject; the phase does not close without it
      I-8   reefing cutters and squibs, every lot
            method  lot-sample fire (destructive) + bridgewire resistance on every
                    unit
            ACCEPT  no-fire >= 1.0 A/5 min, all-fire <= 5.0 A; delay within +-10% of
                    the marked time
            source  sys
            on fail reject the whole lot
      I-9   canopy, lines and webbing
            method  certificate + break test on a 1 m sample of each webbing reel
            ACCEPT  line and webbing rated strength >= the design load of the member
                    it carries with rec's factors applied
            source  rec
            on fail reject the reel

    ── GROUND — every aircraft, before first flight
      G-1   empty mass
            method  three calibrated load cells, aircraft levelled on the datum pads,
                    fuel drained, stores absent, recovery pack installed
            ACCEPT  33.62 kg +-2% = 32.95 - 34.30 kg
            source  sd (M_EMPTY), band ASSUMED here
            on fail weigh the parts against the BOM to find where it went
      G-2   empty CG  [gauge-capable, thin — see R-MFG-ATP-CG]
            method  same weighing; moments about station 0. The shop rig RESOLVES this
                    band: +-2.0 mm repeatability against a +-6.1 mm band is 3.07:1
                    where 3:1 is required — a pass by +2.4%, closed by layer 1's 35 mm
                    aft wing shift and not by any change to the band or the rig.
                    Re-check this line against section 8.1a whenever the CG envelope
                    moves
            ACCEPT  as-built CG shall not move the loaded aft limit beyond 38.6% MAC,
                    i.e. a band of +-6.1 mm on the CG arm
            source  sd (neutral point, CG envelope); share ASSUMED
            on fail ballast to the band and re-weigh; record the ballast in the mass
                    log. Do NOT widen the band to suit the rig: section 8.1a shows the
                    margin over the gauge rule is only 0.15 mm of band
      G-3   control-surface throws
            method  protractor on each surface, transmitter at the mechanical stop
            ACCEPT  each surface to its dyn commanded throw +-1 deg, stops set beyond
                    it
            source  dyn
            on fail re-rig; do not re-scale the transmitter to hide a short linkage
      G-4   control-surface free play
            method  free-play gauge, +-0.1 N.m applied at the surface, actuator
                    powered
            ACCEPT  <= 0.13 deg (ailerons, elevator), <= 0.26 deg (rudder)
            source  flutter (AC 23.629-1B)
            on fail replace the rod end / re-bush; section 3 stack-up 5 shows which
                    line it will be
      G-5   control-surface static balance
            method  each surface off the aircraft on a hinge-line knife edge
            ACCEPT  S_beta <= 0 (nose-heavy or neutral), weighed to +-5 g
            source  flutter (mass-balance requirement)
            on fail add balance mass at the horn; re-weigh
      G-6   engine run and CHT
            method  30 min run on the acceptance stand, full power for the last 5 min,
                    cowl and duct fitted as flown
            ACCEPT  CHT <= 200 C stabilised; static thrust >= 116 N
            source  install (T_HEAD_MAX, static thrust)
            on fail the duct is the suspect, not the engine — see install's cooling
                    work
      G-7   alternator output, installed
            method  clamp meter on the PMU input at the acceptance-stand run
            ACCEPT  >= 320 W at 6500 rpm at the PMU input (installed, hot)
            source  sys
            on fail the aircraft does not fly; the electrical phase does not close
      G-8   datalink margin check
            method  aircraft powered on a surveyed ground baseline at 10 km, airframe
                    in the flight attitude, both links keyed; measure C/N at the
                    ground station
            ACCEPT  C2 measured C/N - C/N_req >= 40.3 dB - 3 dB tolerance = 37.3 dB ;
                    video/payload measured C/N - C/N_req >= 26.8 dB - 3 dB tolerance =
                    23.8 dB
            source  sys (link budget at the surveyed range)
            on fail an installed shortfall is an ANTENNA PATTERN problem, not a radio
                    one: re-check with the airframe present before changing the radio
      G-9   release-circuit continuity, no-fire and all-fire
            method  bridgewire resistance on every circuit with an ohmmeter limited
                    below the no-fire current; then an all-fire pulse into a dummy
                    load
            ACCEPT  no-fire: no function at 1.0 A for 5 min; all-fire: function at 5.0
                    A; all 6 circuits addressed correctly
            source  sys
            on fail a mis-wired release is the one failure that arms a store on the
                    wrong station — full re-test after any rework
      G-10  recovery pack pull test and cutter check
            method  static pull on the installed bridle through the hard points, with
                    the canopy bagged and the mortar inert
            ACCEPT  pack extraction force 100 N +-20%; bridle and hard points to hold
                    1.58 kN (limit) for 3 s with no permanent set; cutter lot
                    certificate and delay recorded
            source  rec (F_ALLOW_LIMIT, extraction force)
            on fail a pack that extracts high has been packed wrong — repack, do not
                    increase the mortar charge
      G-11  wing proof load test
            method  6-point whiffletree per wing panel, load applied at the Schrenk
                    centroids, held 3 s, released, re-measured after 10 min
            ACCEPT  100% of limit (n = 4.72) = 1038 N per panel; root bending 1147
                    N.m. TIP DEFLECTION IS JUDGED: FIRST ARTICLE 62 to 89 mm about the
                    73.2 mm prediction (flutter.proof_deflection(), section 12.1);
                    RECURRING +-8% of the first article's own measured value.
                    Permanent set <= 3.7 mm (5% of the prediction) and no audible or
                    visible damage
            source  flutter (predicted deflection and band), sd (limit loads)
            on fail any permanent set is a scrapped panel — a composite spar that has
                    yielded has broken fibres, not moved metal
      G-12  catapult shoe interface
            method  shoe fitted to a rail section of the launcher; slide by hand end
                    to end
            ACCEPT  no bind over the full stroke; skew <= 0.115 deg (the
                    running-clearance limit, section 3 stack-up 3, which is 44x
                    tighter than the release-yaw criterion)
            source  this file, from cav/loft launch geometry
            on fail re-shim the shoe seat; the fit governs, not the aerodynamics

    ── FLIGHT — the acceptance sortie
      F-1   acceptance sortie
            method  one catapult launch, a fixed profile, one recovery
            ACCEPT  trim within the rigging band hands-off at V_cruise = 27 m/s; no
                    vibration exceedance; recovery on command
            source  pd, dyn, rec
            on fail an out-of-trim aircraft goes back to rigging, not to a transmitter
                    trim offset

  8.4 WHY THE DATALINK CHECK IS A MARGIN CHECK AND NOT A RANGE CHECK
    radio              budget range   alt it needs   margin at   margin at
                                 km         m AMSL   10 km, dB  237 km, dB
    C2                          690          26943        40.3        11.6
    video/payload               160           1269        26.8        -4.1
    Design radius (sys, alternator load charged)  237 km, which needs the
    aircraft at 2961 m AMSL for line of sight against a 10 m mast.
    Every one of these links closes on power long before it closes on geometry.
    Demanding a range in an ATP would therefore be demanding a flight, at altitude, over
    water, to prove a number the free-space law already gives exactly. The acceptance is
    a MARGIN at a short surveyed baseline with the airframe in the flight attitude,
    because the only thing that check can find and the budget cannot is airframe
    blockage and a mis-built antenna install — which is precisely what an ATP is for.

  8.5 FLIGHT — THE BUILD-UP CARD BY CARD
  The envelope is expanded, not entered. Every card has a gate that must
  be met before the next is flown; a gate that is not met stops the
  programme at that speed and the analysis is re-run with the measured
  number. flutter's flight-flutter-test requirement is what sets the
  shape of cards FT-2 to FT-7.

    FT-0  systems and taxi-equivalent checks
          point   ground, engine running
          GATE    CHT <= 200 C, alternator >= 320 W, both links up, all surfaces sweep
                  full travel with the engine at power (EMI check)
          owner   sys / install

    FT-1  first launch and circuit
          point   V_cruise 27 m/s EAS, no stores, half fuel
          GATE    hands-off trim inside the rigging band; no divergent oscillation;
                  recovery on command
          owner   pd / dyn / rec

    FT-2  flutter build-up, 60% V_Cmax
          point   19.8 m/s EAS, chirp sweep + stick rap at each point, held >= 4
                  excitation cycles
          GATE    damping of every tracked mode >= 3% critical; the trend of g vs V
                  non-decreasing; a 2-point extrapolation of 1/g vs V shall not cross
                  zero below 42.2 m/s (1.15 V_D)
          owner   flutter

    FT-3  flutter build-up, 70% V_Cmax
          point   23.1 m/s EAS, chirp sweep + stick rap at each point, held >= 4
                  excitation cycles
          GATE    damping of every tracked mode >= 3% critical; the trend of g vs V
                  non-decreasing; a 2-point extrapolation of 1/g vs V shall not cross
                  zero below 42.2 m/s (1.15 V_D)
          owner   flutter

    FT-4  flutter build-up, 80% V_Cmax
          point   26.4 m/s EAS, chirp sweep + stick rap at each point, held >= 4
                  excitation cycles
          GATE    damping of every tracked mode >= 3% critical; the trend of g vs V
                  non-decreasing; a 2-point extrapolation of 1/g vs V shall not cross
                  zero below 42.2 m/s (1.15 V_D)
          owner   flutter

    FT-5  flutter build-up, 90% V_Cmax
          point   29.7 m/s EAS, chirp sweep + stick rap at each point, held >= 4
                  excitation cycles
          GATE    damping of every tracked mode >= 3% critical; the trend of g vs V
                  non-decreasing; a 2-point extrapolation of 1/g vs V shall not cross
                  zero below 42.2 m/s (1.15 V_D)
          owner   flutter

    FT-6  flutter build-up, 95% V_Cmax
          point   31.3 m/s EAS, chirp sweep + stick rap at each point, held >= 4
                  excitation cycles
          GATE    damping of every tracked mode >= 3% critical; the trend of g vs V
                  non-decreasing; a 2-point extrapolation of 1/g vs V shall not cross
                  zero below 42.2 m/s (1.15 V_D)
          owner   flutter

    FT-7  flutter build-up, 100% V_Cmax
          point   33.0 m/s EAS, chirp sweep + stick rap at each point, held >= 4
                  excitation cycles
          GATE    damping of every tracked mode >= 3% critical; the trend of g vs V
                  non-decreasing; a 2-point extrapolation of 1/g vs V shall not cross
                  zero below 42.2 m/s (1.15 V_D)
          owner   flutter

    FT-8  loaded handling
          point   four stores fitted, full fuel, 27 m/s EAS
          GATE    roll rate and trim inside dyn's predictions at the loaded CG; aft CG
                  limit 37.4% MAC not exceeded
          owner   dyn

    FT-9  separation, single store
          point   27 m/s EAS, aft pair first, one store
          GATE    no contact; measured store pitch rate <= 20 deg/s; aircraft
                  transient inside dyn's prediction
          owner   cav / sd

    FT-10 separation, ripple
          point   the remaining three, in the released sequence layer 2 fixes
          GATE    no contact at any station; CG steps as predicted; the aft-pair-first
                  sequence is FLOWN, not assumed
          owner   cav / sd

    FT-11 recovery
          point   from the operational recovery condition
          GATE    descent rate at touchdown <= rec's target; airframe inertia load <=
                  1.58 kN limit; no permanent set found on the post-flight inspection
          owner   rec

    Envelope cleared on completion: 33.0 m/s EAS operating.
    V_D = 36.7 m/s is NEVER FLOWN; it is demonstrated by the
    1/g extrapolation of card FT-7 only, which is what flutter asks for.

  8.6 THE FIRST-ARTICLE PROGRAMME — separate, and done once
  None of this recurs. Its whole purpose is to buy the right to a short
  recurring ATP: every allowable, every knockdown and every predicted
  frequency the recurring procedure takes on trust is EARNED here.

    FA-1  coupon programme
          article destroyed;  owns the number: lam / this file R-MFG-NDI-1
          method  tension, compression, ILSS and compression-after-impact coupons from
                  panels laid up by the production process, in the production shop, by
                  the production people
          ACCEPT  allowables at or above the design values lam uses; CAI at the 25 mm
                  ADL supports the damage knockdown

    FA-2  static test to ULTIMATE, one wing panel
          article destroyed;  owns the number: flutter / sd
          method  the same whiffletree as G-11, taken in steps 50%, 80%, 100%, 120%,
                  150% of limit, i.e. to 150% = ULTIMATE
          ACCEPT  no failure below 1.5 x limit; deflection linear to 100%; tip
                  deflection at the 100%-of-limit step between 62 and 89 mm
                  (flutter.proof_deflection()), and THAT measurement is what closes
                  R-MFG-ATP-2 and sets the recurring band

    FA-3  ground vibration test, complete aircraft
          article retained;  owns the number: flutter
          method  soft suspension, shaker or impact excitation, all modes flutter
                  tracks
          ACCEPT  every predicted mode frequency within +-10%; free play within the
                  section 8.3 G-4 limits; any mode with structural damping g < 0.01
                  flagged for flight instrumentation

    FA-4  engine dyno and cooling-duct calibration
          article retained;  owns the number: install / prop
          method  instrumented run at the flight cowl pressure ratio, hot day
          ACCEPT  declared power at 6500 rpm confirmed; CHT margin against 200 C
                  established with a MEASURED duct mass flow, not an assumed one

    FA-5  catapult launch, instrumented, unmanned pad or restrained
          article retained;  owns the number: this file / sd
          method  strain-gauged shoe and backing frame, accelerometers at the CG
          ACCEPT  measured shoe load within the design case; no yaw at release beyond
                  the section 2.3 allowance; frame strain linear

    FA-6  drop test of the recovery system, ballasted airframe
          article article may be damaged;  owns the number: rec
          method  from the deployment envelope corners rec defines
          ACCEPT  bridle load <= 1.58 kN limit at every corner; reefing stages
                  function at the marked delays; airbag inflates in <= 600 ms

    FA-7  store separation, wind tunnel or CFD correlation
          article n/a;  owns the number: cav
          method  one grid-and-sting run or one validated CFD case at the release
                  condition
          ACCEPT  measured/computed store pitch rate correlates with cav's model
                  within the band cav states; if it does not, cav is re-run, not the
                  test

    FA-8  first-article inspection of every drawing
          article retained;  owns the number: this file
          method  100% dimensional inspection of every critical dimension on every
                  drawing in the section 1 tree, on the first shipset
          ACCEPT  every critical dimension inside its tolerance, recorded; the KCs of
                  section 7 become the sampling plan only AFTER this passes

    8 first-article tests, 12 flight cards on the first
    aircraft. The recurring ATP is 13 ground and flight lines and
    one sortie.
    THAT RATIO IS THE POINT: a package with no first-article programme
    has to put all of it into every aircraft, and this one cannot afford
    to — section 5's labour estimate has no static test in it.

============================================================================================
9. PRODUCIBILITY FINDINGS — priced
============================================================================================
  F-1  THE STORE BAY DOES NOT FIT, AND THE AFT BODY SEPARATES.
       ONE RE-LOFT FIXES BOTH, WHICH IS WHY IT IS PRICED ONCE.
    loft's measurement at the recess roof:
      half-breadth available inside the skin      205.4 mm
      half-breadth the stores and keel demand     210.0 mm
      SHORTFALL on the nominal alone              4.6 mm a side
    section 3's stack-up 2 adds the build to the demand:
      demand, worst case                        219.4 mm
      shortfall, worst case                      14.0 mm a side
    fuselage width required:
      layer 1's W_FUSE                            430 mm
      to close the NOMINAL (loft)                 439 mm  (+9 mm)
      to close the nominal AND the stack          460 mm  (+30 mm)
    and the same re-loft must close the aft body, which today runs
      max side slope   15.35 deg,  crown  5.82 deg,  keel 15.35 deg
      against loft's 12 deg boat-tail and 24 deg upsweep criteria. A WIDER body makes
      the closure WORSE, not better: more half-breadth to lose over the
      same tail-cone length. The two findings are coupled and the
      re-loft has to solve them together or it will solve neither.

    COST TO FIX
      26M-90-5040  fuselage shell mould, port             1,942
      26M-90-5050  fuselage shell mould, starboard        1,942
      26M-90-5060  fuselage master model                  2,081
      26M-90-5070  store recess / bay plug                  460
                     assembly jig + mate fixture re-pad     2,207
                     engineering, 120 h at $95/h           11,400
                     TOTAL, non-recurring                  20,033
                     as a share of the tooling programme      33%
                     schedule impact                          6 weeks

    COST OF NOT FIXING IT
      The bay is then cut and bonded oversize and every store station is hand-fitted to
      its store. Section 6 has 42.0 h in the bay and ejector operations against a fixture;
      hand-fitting four stations without one is conservatively double that, +42.0 h per
      aircraft = $3,990. Over 100 aircraft that is $399,000, i.e. 19.9 times the cost of
      the re-loft. The re-loft pays for itself at 5 aircraft on hours alone, before any of
      the drag the separated aft body costs is counted — and layer 1's drag build-up has
      no separated-flow term in it at all, so that cost is currently unpriced.

  F-2  THE EJECTOR CANNOT BE BUILT FROM TWO SPRINGS.
    cav's allowance on the ejector force resultant          1.92 mm
    section 3 stack-up 4, worst case                      3.45 mm  FAIL
    everything except the spring pair                     0.27 mm of headroom
    force match that headroom implies                    0.44%
    commercial compression-spring force tolerance          10%
    a sorted, matched pair                                  3%
    A force match of that order is not a purchasing specification; it is a
    test-and-select operation repeated on every set, and it drifts with set length,
    temperature and age. The fix is to delete the term.

    COST TO FIX (equalising linkage, option (b) of section 3)
      engineering, 40 h                                3,800
      drill-fixture re-bush for the link pattern       1,400
      TOTAL, non-recurring                             5,200
      recurring, 4 links + 1.6 h fit                     472  per aircraft
      as a share of the 100-off unit cost             0.60%
    That is the cheapest finding in this section and it removes a FAIL.
    It is also the only one that can be retrofitted to a built aircraft.

  F-3  THE WING MOULDS CANNOT BE GLASS, AND THE OVEN IS NOT OPTIONAL.
    `install` makes an 60 K post-cure a REQUIREMENT. Over the
    5.0 m wing a GFRP tool grows 5.7 mm more than the
    part; section 3's entire single-panel incidence stack is 0.217 deg.
    premium for CFRP over GFRP on the hot moulds       6,369
    the post-cure oven itself                          3,963
    TOTAL, already inside section 4's $60,463              10,332   (17%)
    This is not a fix to be funded; it is a premium the baseline already carries, and it
    is recorded here because the operator's stated constraint was 'no autoclave, no
    oven'. That constraint is gone. It was removed by the engine bay's thermal
    environment, not by a manufacturing preference, and the cheapest possible oven is
    priced.

  F-4  THE SPAR CAP HAS NO FIBRE-VOLUME TOLERANCE.
    Layer 2 sizes the cap by STIFFNESS, exactly at its 5% tip-deflection
    limit. Tip deflection goes as 1/(E A) and E goes with fibre volume,
    so a cap at the limit fails the limit for any Vf shortfall at all.
    design fibre volume (lam)                          0.450
    a realistic hand-layup band                  +-    0.030
    cap area as sized                                     90 mm^2
    cap area to survive the low end of the band           97 mm^2  (+6.9%)
    mass it costs, both panels                            67 g  (0.13% of MTOW)
    There is no manufacturing answer to this. A shop cannot hold a fibre volume with no
    lower tolerance, and an inspection that rejects on it would reject most of what it
    built. The fix is a LAYER 2 change and it is written up as an UPSTREAM FINDING
    below.

  F-5  WHAT THE BUILD ACTUALLY COSTS, AND WHAT WOULD CHANGE IT
    hand layup and cure operations            79.0 h  (21% of the first unit)
    everything else                          299.0 h
    first-unit labour                        378.0 h  = $35,910
    materials and bought-in per aircraft            $61,729
    bought-in as a share of the 100-off unit cost   79%
    Labour is 23% of the first unit and 20% of the hundredth. Process changes that
    attack layup hours — prepreg, infusion, a hot-drape former — are aimed at 21% of the
    labour, which is 5% of the first unit's cost and 3% of the hundredth's. They do not
    touch the engine, which alone is 36% of the 100-off unit cost. THE PRODUCIBILITY
    LEVER ON THIS AIRCRAFT IS PROCUREMENT, NOT PROCESS, and it stops being true only
    below about ten aircraft.

  SUMMARY — the findings, priced
    finding                                                NRE $   per a/c $
    F-1  re-loft: bay fit + aft-body closure              20,033        0.00
    F-2  ejector equalising linkage                        5,200      472.00
    F-3  CFRP hot moulds + oven (already in baseline)      10,332        0.00
    F-4  spar-cap Vf band (a LAYER 2 change)                   0        4.14
    TOTAL NEW MONEY (F-1 + F-2; F-3 is already spent)      25,233      476.14
    against the tooling programme of                      60,463   (+42%)
    against a first-unit cost of                         158,102
    against the 100-off unit cost of                      78,046   (+0.6% recurring)
    The whole producibility bill on this aircraft is $25,233 of non-recurring money and
    $476 an aircraft. That is small against the tooling programme and trivial against
    the airframe. What is NOT small is what F-1 buys: without it the store bay does not
    close, and a store bay that does not close is not an expensive aircraft, it is not
    this aircraft.

============================================================================================
UPSTREAM FINDINGS — layers 1 and 2 are NOT modified by this file
============================================================================================
  FINDING 1 — fischer26m_sd.py tip_deflection() / deflection()
              and fischer26m_flutter.py classical_checks()
    STATUS: CLOSED. This was raised as THE PROOF TEST HAS NO ACCEPTANCE
    NUMBER, because three predictions of one tip deflection existed and
    an acceptance band wider than the disagreement it sits inside would
    have passed a wing built to half the intended stiffness. It is closed
    not by choosing one of the three but by working out what each is:
      sd.tip_deflection(), which spar_size() BISECTS against    125.0 mm
        -> the sizing target read back, -0.00% of the limit. Not a prediction.
      sd.deflection(), the same two-cap beam re-integrated     125.0 mm
        -> agrees with the first to 0e+00; checks the integration,
           not the wing. Both carry CAPS ONLY.
      flutter's closed box, as-built laminates               73.2 mm
        -> the only one whose section is the section that gets loaded.
           PUBLISHED, with a band, at flutter section 12.1.
    The 1.71x between the two-cap beam and the box is not an error in either file. The
    caps taper with the bending moment and the skins taper with chord, so the skin share
    of EI grows outboard, where the deflection double-integral has its lever arm; the
    skins are 23% of ROOT EI and about half of it at mid-span. Layer 2 is therefore
    conservative on stiffness, by accident rather than by design, and R-SD-STIFF-1
    prices the cap that conservatism costs.
    ON LAYER 2's OWN TWO-CAP MODEL the adopted cap is already exact: to
    make the integrated deflection meet the 5% limit it must be
      90.4 mm^2 against the adopted 90.4 mm^2  (-0.00%)
    ON THE SECTION THAT ACTUALLY GETS BUILT it is -17%,
    down to the crippling floor. That is layer 2's change to make or not
    to make, and this file does not make it.
    WHAT THIS FILE TOOK FROM IT: G-11 now JUDGES tip deflection against
    62-89 mm on the first article and +-8% of that article's own
    measurement thereafter. R-MFG-ATP-1 is CLOSED; R-MFG-ATP-2 replaces it.

  FINDING 2 — fischer26m_sd.py:360 spar_size(), stiffness-driven branch
    THE SPAR CAP IS SIZED WITH NO FIBRE-VOLUME TOLERANCE. spar_size()
    bisects the cap area to land EXACTLY on the deflection limit (stiffness-driven).
    Tip deflection goes as 1/(E A) and E goes with fibre volume, so a
    cap sized exactly at the limit misses the limit for ANY Vf shortfall.
      design Vf (lam)                            0.450
      a hand-layup band                    +-    0.030
      cap area as sized                             90 mm^2
      cap area to hold the limit at Vf-0.03          97 mm^2  (+6.9%)
      mass cost, both panels                        67 g  (0.13% of MTOW)
    There is no shop-floor answer. A wet hand layup does not hold a fibre volume with no
    lower tolerance, and an inspection that rejected on it would reject most of what it
    built. Sizing exactly to a limit is correct for a study and wrong for a drawing: a
    drawing has to be buildable at the bottom of its own tolerance band.
    CORRECTED NUMBER: A_cap = 97 mm^2, which buys a
    +-0.03 fibre-volume band for 67 g.

  FINDING 3 — fischer26m_sd.py:47 _cg_envelope(), and layer 1 MASS_ITEMS
    NO PUBLISHED MASS OR CG FIGURE IN LAYERS 1-2 CARRIES A BUILD
    TOLERANCE. _cg_envelope() is exact arithmetic on nominal masses at
    nominal arms; stability_report() then checks the static margin at
    its two ends as if they were hard limits. Neither is a limit: they
    are the nominal answer, and a real aircraft lands somewhere near it.
      static margin at the aft envelope limit      7.4% MAC
      layer 2's own acceptability floor            5.0% MAC
      UNALLOCATED SLACK                            2.4% MAC  = 12 mm
    That 12 mm is the aircraft's entire tolerance to being built and then used, and
    nothing in layers 1-2 spends it or reserves it. Section 8.1 of this file allocates
    50% of it to the build and leaves the rest for in-service growth, because an ATP
    cannot exist without a band. That allocation is a MANUFACTURING decision standing in
    for a configuration one, and it should be made in layer 1 with the mass properties,
    not here.
    REQUIREMENT R-MFG-CG-1: layer 1 shall publish the CG envelope with
    a build tolerance and an in-service growth allowance, and layer 2
    shall check the static margin at the OUTER edge of that, not at the
    nominal. The number this file used, pending that, is +-6.1 mm.
    IT WAS BINDING AND IT NO LONGER IS -- BUT ONLY JUST. When this
    finding was raised the band was 1.394 mm against the 2.0 mm rig
    (0.70:1, both CITED from that revision) and the ATP CG line
    was NON-COMPLIANT. Layer 1's 35 mm aft wing shift took the aft
    static-margin slack up to 12.3 mm, the band to 6.15 mm and the
    gauge ratio to 3.07:1 -- section 8.1a shows the line PASSING
    on the existing rig. THE REQUIREMENT ABOVE IS NOT WITHDRAWN: the
    band is still a manufacturing decision standing in for a
    configuration one, the pass is +2.4% on the rule, and it will
    reopen on an aft CG drift of 0.29 mm. What changed is that it is
    no longer blocking acceptance today.

  WHAT THESE THREE HAVE IN COMMON
    None is an arithmetic error. Each is a number that is correct as an answer and
    unusable as a specification, because it has no tolerance on it. That is the
    difference between an analysis package and a production package, and it is the
    single most common thing a first manufacturing review finds. It is also why none of
    them was found by any of the eight analysis modules that ran before this one.

============================================================================================
SELF-CHECK
============================================================================================
  Every assertion below is about this file's own arithmetic. A
  failure here is a bug; the aircraft's failures are in sections 3,
  8 and 9 and are not asserted against.

  DRAWING TREE
    PASS  drawing numbers unique
    PASS  exactly one top assembly
    PASS  every drawing has a parent in the tree
    PASS  a detail part owns no children
    PASS  an installation is owned by the top, a major assembly or another installation
    PASS  no tool (class 5) appears in the aircraft tree
    PASS  every class digit is one this scheme defines
    PASS  tree is acyclic
    PASS  root is the only level-0 drawing

  KEY CHARACTERISTICS AND INSPECTION
    PASS  every declared KC has an inspection method
    PASS  no inspection for a KC nobody declared
    PASS  every inspection has all four fields
    PASS  NDI threshold is tighter than the damage it must find

  BILL OF MATERIALS
    PASS  every BOM line points at a drawing in the tree
    PASS  every BOM quantity is positive
    PASS  every BOM line is classified make, buy or make/buy
    PASS  BOM cost rolls up to material_cost()
    PASS  no BOM line has a negative cost
    PASS  laminate mass fractions sum to 1
    PASS  fibre weight fraction is between the volume fraction and 1

  ASSEMBLY HOURS AND THE COST ROLL-UP
    PASS  operation numbers are strictly increasing
    PASS  every operation has positive hours
    PASS  assembly hours sum to the printed first-unit total
    PASS  every irreversible operation names what it hides, except the cure
    PASS  every station with an irreversible step declares a last-look point
    PASS  both structural closures declare what they hide
    PASS  unit_hours(1) is the first-unit total
    PASS  lot_average_hours(1) is the first-unit total
    PASS  a 100% learning curve does not learn
    PASS  unit hours fall monotonically with quantity
    PASS  lot average lies between the first and the last unit
    PASS  the learning exponent is negative for a curve under 100%
    PASS  unit cost at 1 amortises the tooling over 1
    PASS  unit cost at 1 is material + labour + tooling
    PASS  unit cost at 10 amortises the tooling over 10
    PASS  unit cost at 10 is material + labour + tooling
    PASS  unit cost at 100 amortises the tooling over 100
    PASS  unit cost at 100 is material + labour + tooling
    PASS  unit cost falls with quantity
    PASS  with no tooling and no learning, unit cost is mat + T1*rate

  TOLERANCE STACK-UPS
    PASS  RSS <= worst case: wing panel incidence, one panel
    PASS  every contributor is non-negative: wing panel incidence, one panel
    PASS  worst case >= any single contributor: wing panel incidence, one panel
    PASS  RSS <= worst case: panel-to-panel incidence DIFFERENCE
    PASS  every contributor is non-negative: panel-to-panel incidence DIFFERENCE
    PASS  worst case >= any single contributor: panel-to-panel incidence DIFFERENCE
    PASS  RSS <= worst case: store bay half-breadth demand at the recess 
    PASS  every contributor is non-negative: store bay half-breadth demand at the r
    PASS  worst case >= any single contributor: store bay half-breadth demand at the
    PASS  RSS <= worst case: catapult shoe pad plane, z position
    PASS  every contributor is non-negative: catapult shoe pad plane, z position
    PASS  worst case >= any single contributor: catapult shoe pad plane, z position
    PASS  RSS <= worst case: ejector force resultant, relative to the sto
    PASS  every contributor is non-negative: ejector force resultant, relative to t
    PASS  worst case >= any single contributor: ejector force resultant, relative to
    PASS  RSS <= worst case: the same stack with COMMERCIAL +-10% springs
    PASS  every contributor is non-negative: the same stack with COMMERCIAL +-10% s
    PASS  worst case >= any single contributor: the same stack with COMMERCIAL +-10%
    PASS  RSS <= worst case: aileron total free play at the surface
    PASS  every contributor is non-negative: aileron total free play at the surface
    PASS  worst case >= any single contributor: aileron total free play at the surfa
    PASS  a one-item stack has RSS exactly equal to worst case
    PASS  an empty stack has zero tolerance both ways
    PASS  the asymmetry stack is exactly twice the single-panel stack, worst case
    PASS  the asymmetry stack is sqrt(2) times the single-panel stack, RSS
    PASS  headroom() is the allowance less the other contributors

  GD&T AND FITS — limiting cases
    PASS  a floating fastener gets twice a fixed one's position tolerance
    PASS  zero clearance gives zero position tolerance
    PASS  position tolerance grows with clearance
    PASS  ISO 286 IT grades increase with grade number
    PASS  ISO 286 IT tolerance grows with diameter
    PASS  an H7/g6 fit has positive clearance

  THERMAL — limiting cases
    PASS  a tool with the part's own CTE has zero mismatch
    PASS  a CFRP tool is the lowest-mismatch tool that is not Invar
    PASS  a zero-angle corner has zero spring-in
    PASS  spring-in survives a zero thermal excursion (cure shrinkage remains)
    PASS  spring-in grows with the thermal excursion
    PASS  spring-in closes the corner (positive for a 90 deg corner)
    PASS  spring-in is linear in the corner angle
    PASS  the oven is larger than the largest hot tool
    PASS  oven power is positive and finite
    PASS  the post-cure excursion matches install's requirement

  ACCEPTANCE TEST PROCEDURE
    PASS  every ATP line has a method, an acceptance and a reject action
    PASS  ATP references are unique
    PASS  every ATP group is one of incoming/ground/flight
    PASS  the CG band is positive and inside the available slack
    PASS  the gauge-capability verdict matches the numbers it is drawn from
    PASS  closure (a) is self-consistent: the required rig exactly meets the rule
    PASS  closure (b) is self-consistent: the implied aft limit restores the rule
    PASS  closure (b)'s required CG move agrees in sign with the gauge verdict
    PASS  the load-cell requirement inverts back to the CG requirement
    PASS  re-allocating the whole slack is tested, and its verdict is consistent
    PASS  ...and if the rig IS capable, the report must not claim otherwise
    PASS  the gauge pass is stated with the aft CG travel that is its whole margin, not
        banked
    PASS  the aft CG limit plus the band still leaves a positive static margin
    PASS  proof load is applied at limit, not ultimate
    PASS  the whiffletree pad loads sum to the panel load
    PASS  every whiffletree pad is inboard of the tip
    PASS  panel load is a sensible share of the aircraft's weight at n
    PASS  the whiffletree error falls as pads are added (inboard)
    PASS  the deflection predictions are all positive
    PASS  spread3 is at least as large as the two-model spread
    PASS  the G-11 acceptance band brackets the published prediction
    PASS  the acceptance band is narrower than the old three-model spread — an acceptance
        wider than the disagreement it sits inside is not a test
    PASS  the recurring band is tighter than the first-article band
    PASS  the whole acceptance band is inside layer 2's deflection limit, so a panel can
        pass the ATP and the design requirement at once
    PASS  the proof load is the limit load, so the published prediction needs no rescaling
    PASS  every flight card has a gate
    PASS  the flutter build-up ends at V_Cmax and no higher
    PASS  the first-article programme is not the recurring one
    PASS  the datalink check range is inside every radio's budget range
    PASS  every radio has positive margin at the check range

  FINDINGS — arithmetic, not verdicts
    PASS  the re-loft width with the stack exceeds the width without it
    PASS  the re-loft total is the sum of its parts
    PASS  every tool the re-loft invalidates is in the tool list
    PASS  the ejector fix costs less than the re-loft
    PASS  sections 3 and 9 agree on the required spring force match
    PASS  the required match is tighter than a sorted pair
    PASS  oversizing the cap for a Vf band adds mass, not removes it
    PASS  a zero Vf band needs no extra cap area
    PASS  layup hours are a proper subset of the total
    PASS  every GD&T interface named has a numbered sub-section in the report

  OUTPUT WIDTH GUARD
    PASS  no emitted line exceeds LINE_W columns
    PASS  a line with no spaces is hard-folded, not truncated
    PASS  a short line is passed through unchanged
    PASS  an embedded newline emits two lines

  IMPORTS — nothing here redefines an upstream number
    PASS  MTOW is layer 2's
    PASS  the spar used here is layer 2's spar_size() output
    PASS  the free-play allowance is flutter's, unmodified
    PASS  the ejector allowance is cav's, unmodified
    PASS  the bay allowance is loft's measurement, unmodified

  ALL CHECKS PASS.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * shop process capabilities: CNC rib 0.15 mm, machined fitting 0.05 mm, mould surface
      0.30 mm, wet-laid laminate thickness 0.20 mm, bondline 0.20 mm, part-to-jig location
      0.20 mm, jig frame 0.50 mm, hand-trimmed edge 0.50 mm, moulded face flatness 0.30 mm
      ASSUMED, and they are the single largest lever in this file: every tolerance
      stack-up in section 3 is built out of them. They are typical of a competent
      wet-layup shop with a CNC router and a small mill, but they are not measured. The
      FIRST-ARTICLE programme (FA-8) is what replaces them with a process capability,
      and until it runs every stack-up in section 3 is an estimate of a distribution
      nobody has sampled.

  * shares of an aerodynamic allowance a BUILD tolerance may consume: 60% of the free-play
      limit, 10% of aileron throw for build asymmetry, 10% of elevator throw for common-mode
      incidence, 10% of rudder throw for thrust-line error, 100% of the launch alpha margin
      ASSUMED allocations. The allowances themselves are imported; how much of each the
      shop is allowed to eat is a programme decision that nobody has made, so this file
      made it and printed it. Every one is a direct multiplier on a published tolerance:
      halve a share and the tolerance halves.

  * servo output free play 0.10 deg and servo arm radius 20 mm
      ASSUMED. The free-play stack-up (section 3, stack 5) is dominated by the servo
      line, and the linkage ratio that converts it to surface angle rests on the arm
      radius. A bench measurement of the actual servo class `dyn` sized removes both in
      an hour.

  * shoe pad spacing 250 mm and shoe/rail running clearance 0.5 mm
      ASSUMED launcher interface geometry. Nothing in layers 1-3 defines the catapult,
      so the squareness callout in section 2.3 rests on these. The conclusion they
      support — that the mechanical fit governs and the release-yaw criterion is an
      assurance — is robust to both, because the aero criterion is more than an order of
      magnitude looser.

  * store body build tolerance 0.5 mm (half), ejector pad wear 0.2 mm, matched-spring
      force tolerance 3% and commercial spring force tolerance 10%
      ASSUMED. The store is bought and its drawing is not in this package. The spring
      tolerances are catalogue figures for sorted and unsorted compression springs.
      Section 3's finding — that the two-spring ejector cannot close cav's allowance —
      does not depend on them: it survives deleting the spring line entirely.

  * tool materials and their CTEs are handbook values; tooling laminate thickness 8 mm,
      tooling laminate density 1550 kg/m^3, specific heat 1000 J/kg.K
      ASSUMED tool construction. They set the hot mass in the oven and therefore the
      oven's heat-up power. The CTE conclusion (CFRP moulds, not GFRP) is a comparison
      of handbook CTEs and does not depend on them.

  * oven: 300 mm clearance each side, 2 h heat-up, x1.5 margin on the computed steady
      power
      ASSUMED sizing rules. The answer is a few kilowatts either way and the oven is the
      cheapest line in the tool list, so the sensitivity is low. What is NOT assumed is
      that an oven is needed at all — `install` requires the post-cure.

  * tooling rates: $900/m^2 machined tooling board, $1400/m^2 finished CFRP tool, $800/m^2
      finished GFRP tool, $2,500 mandrel, $2,800 drill fixture, $6,000 weighing rig, $4,500
      whiffletree, and the lead times in LEAD_WEEKS
      ASSUMED small-shop 2026 figures. The STRUCTURE of the tooling estimate is
      defensible — every tool is named, sized off the loft and priced by its own surface
      area — and the absolute total is not. A real quotation moves it, and section 9's
      findings are all expressed as fractions of it so they move with it.

  * material prices in $/kg: UD carbon fabric 55, twill carbon cloth 48, E-glass cloth 12,
      epoxy resin + hardener 28, PVC/SAN structural foam 22, paste adhesive 60, aluminium
      6061 bar 14, stainless fastener stock 26, ripstop nylon, MIL-C-7020 26, nylon
      suspension cord 18, and consumables $9/m^2 of layup
      ASSUMED. Materials are a small share of unit cost at every quantity in section 5;
      the bought-in equipment dominates, and the engine dominates that. The estimate is
      insensitive to this list and very sensitive to the engine price.

  * buy-to-fly ratios: fabric 1.45, resin 1.35, core 1.30; and the structural mass split
      laminate 72% / core 14% / adhesive and fittings 14%
      ASSUMED. The split is how a structural mass from another module is turned into a
      purchased quantity. It is a hand-layup rule of thumb and selfcheck() asserts only
      that it sums to one.

  * labour: 4.0 h/m^2 of finished laminate for hand wet layup, and the per-operation hours
      in section 6
      ASSUMED, and this is the weakest number in the file. The layup rate is a published
      hand-layup figure; every other operation's hours are an engineering estimate with
      its basis printed on the same line. The TOTAL (378 h for the first unit) should be
      read as a class, not a quotation. It is falsifiable in the obvious way: build one
      and count.

  * shop rate $95/h fully burdened; learning curve 85% unit curve with a 80%-90%
      sensitivity band
      ASSUMED. Section 5 prints the sensitivity: the whole learning band moves the
      100-off unit cost by a few percent, so the curve is not what this estimate rests
      on.

  * allowable damage limit 25 mm delamination and 1.0 mm dent depth, NDI detection margin
      50% of it
      ASSUMED as a REQUIREMENT, not computed. The ADL is what buys `lam`'s damage
      knockdown and it can only come from a compression-after-impact coupon programme
      (FA-1). Stating it as a requirement with a number is the honest form; computing it
      here would not be.

  * void acceptance 2%, ILSS loss 7% per 1% of voids, layup-room humidity 65% RH, resin
      shelf life 12 months
      The ILSS-per-void figure is a published composites rule; the rest are ASSUMED
      process-control bands typical of a wet-layup shop.

  * CG acceptance: stability floor 5% MAC, build share of the slack 50%, weighing
      repeatability 2 mm, empty-mass band 2%
      The stability floor is layer 2's own acceptability band edge, quoted. The SHARE is
      ASSUMED and it is a configuration decision this file had to make because layer 1
      publishes no build tolerance on mass or CG at all — see UPSTREAM FINDING 3. The
      mass band is a contractual ASSUMPTION and is not defended here.

  * proof test: proof factor 100% of limit, permanent-set allowance 5% of the predicted
      deflection, whiffletree moment tolerance 5% over the span where M >= 25% of the root
      moment
      Proof-to-limit on every article and ultimate on the first is standard practice,
      not a computed choice. The permanent-set allowance and the whiffletree tolerance
      are ASSUMED. The deflection ACCEPTANCE is NOT assumed: it is read from
      flutter.proof_deflection(), whose band is built from the as-built laminate
      stiffnesses lam publishes and the bound on the +-45 skin's chordwise restraint.
      What remains assumed inside it is the material scatter and cured-ply-thickness
      tolerance flutter names in its own assumption list.

  * ATP link check at a 10 km surveyed baseline with a 3 dB tolerance on the measured
      margin; engine run 30 min with 5 min at full power
      ASSUMED test conditions. The ACCEPTANCE numbers they are checked against are
      imported (`sys` link budget, `install` CHT limit).

  * first-article and flight programme shape: load steps 50%, 80%, 100%, 120%, 150% of
      limit, GVT frequency band +-10%, flight-flutter damping gate 3% critical
      The flutter build-up fractions and the damping gate are `flutter`'s
      flight-flutter-test requirement, quoted. The static load steps and the GVT
      frequency band are ASSUMED.

  * cost-to-fix inputs in section 9: 120 h to re-loft and re-run the affected modules, 40
      h to design the equalising linkage, 35% of a jig's cost to re-pad it, $320 and 1.6 h
      per aircraft for the linkage, $45,000 a tunnel entry, $12,000 a CFD case
      ASSUMED. They set the size of section 9's price tags but not the findings: the
      store bay does not close and the ejector does not close whatever these cost.


============================================================================================
WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT
============================================================================================
  CLOSED
    - a drawing tree: 46 drawings, one top assembly, every one with a parent, a
          justified number and its key characteristics
    - GD&T on the 6 interfaces that matter, every callout computed from the allowance
          that motivates it and none asserted
    - 7 tolerance stack-ups, worst case AND RSS, each against the allowance it has to
          fit inside
    - a tool list of 20 moulds, jigs and fixtures, sized off the loft, priced at $60,463
          on a 9-week critical path
    - the mould-material decision, settled by the CTE mismatch at the 60 K post-cure
          `install` requires, and the oven that makes it possible, sized and priced
    - an indented BOM of 52 lines rolled up to $61,729 of material and bought-in per
          aircraft
    - a 48-operation assembly sequence totalling 378 h for the first unit, with 11
          irreversible steps and 13 last-look points called out
    - unit cost, tooling amortised over the lot: 1-off $158,102, 10-off $93,329, 100-off
          $78,046
    - an inspection plan covering every declared key characteristic, in both directions,
          with a method, a stage, an acceptance and a reject action
    - a recurring ATP with a pass/fail number on every line, and a separate
          first-article programme of 8 tests
    - a flight build-up of 12 cards to flutter's envelope-expansion requirement
  NOT CLOSED
    - no CAD model and no drawing sheet exists. This file is the CONTENT a sheet must
          carry, not the sheet.
    - the store bay does not close: 4.6 mm short a side on the nominal (loft's finding)
          and 14.0 mm with the build stack. $20,033 of re-loft is priced, not spent.
    - the ejector cannot be built from two springs: section 3's stack is 3.45 mm against
          cav's 1.92 mm allowance. The equalising-linkage fix is priced ($5,200 NRE) and not
          designed.
    - the proof-test deflection band is 43% wide on the first article, because the +-45
          skin's chordwise restraint is bounded and not known. R-MFG-ATP-2: the first
          article's own measurement is what narrows it to +-8%, and no article has been
          built.
    - the spar cap has no fibre-volume tolerance — a LAYER 2 change, priced at 67 g and
          not made.
    - no mass or CG figure in layers 1-2 carries a build tolerance. This file allocated
          +-6.1 mm out of the 12.3 mm of static-margin slack because an ATP cannot exist
          without a band; that allocation belongs upstream.
    - the CG line of the ATP now PASSES the gauge-capability rule, and it is the one
          finding on this list that CLOSED: the +-6.15 mm band is 3.07:1 against the +-2.0
          mm weighing rig where 3:1 is required. It was 1.394 mm and 0.70:1 when raised
          (both CITED); layer 1's 35 mm aft wing shift, not any change to the band or the
          rig, is what closed it. The pass is thin -- +2.4% on the rule, reopening on 0.29
          mm of aft CG drift -- so R-MFG-ATP-CG stands as an acceptance on the existing rig
          rather than a procurement.
    - every shop process capability in section 3 is an estimate of a distribution nobody
          has sampled. FA-8 replaces them.
    - the ADL is a requirement, not a computed number; it needs the CAI coupon programme
          (FA-1).
    - labour hours are engineering estimates with their bases printed. The only way to
          close them is to build one and count.
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Loft and Arrangement](/chapters/fischer26m-loft-and-arrangement.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Loft and Arrangement](/chapters/fischer26m-loft-and-arrangement.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
