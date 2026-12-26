---
id: "audit-26m-completion"
title: FISCHER 26-M — COMPLETION STATUS
cluster: TRANSPARENCY
source: /audits/26m-completion.html
depends_on: ["F.M-PD", "F.M-SD"]
related: ["F.M", "F.BM", "audit-26m-cross", "audit-26m-design-report"]
influences: []
status: reference
trl: null
---

# Fischer 26-M — what is complete, what is not

Percentages are **fraction of the engineering effort to a first flight article**,
weighted by effort, not by page count. They are estimates, and they are
deliberately conservative: an item is only "complete" if a competent outside
engineer could act on it without asking a question.

This revision covers the layer-3 round, the re-baselining of layers 1 and 2 onto
the composed weight statement, and the settlement wave that followed — in which
five of the six cross-module disagreements this file previously listed as open
were adjudicated from computed models rather than split. The numbered
adjudications are in `26M-CROSS-AUDIT.md`, and where this file uses an
adjudicated value it says so.

## Where the package stands

| | At the start | After layer 1 | After layer 2 | After layer 3 | Settled | **Now** |
|---|---:|---:|---:|---:|---:|---:|
| **Whole package** | ~20% | ~45% | ~62% | ~74% | ~78% | **~81%** |

**All four gates are green for the first time.**

* `build_all.py` — **exit 0. 32 steps, 32 OK, 16 modules, 16 pages, 1,557 s.**
  One non-fatal warning: an unresolved import ordering among seven modules.
* `test_26m.py` — **50 tests, OK, exit 0.** The source-hygiene failure this file
  previously carried is gone, and it was cleared **by naming constants across
  nine modules and both legacy generators, not by suppressing the check.**
* `provable_claims.py --check` — **200 / 200 verified.**
* `audit_crosscheck.py` — 52 checks, **4 live contradictions against 48 clean**,
  from 6 / 46 one revision ago, 19 / 30 before that and 34 / 15 at the
  cross-audit. All sixteen modules are deterministic.

Every defect the cross-audit found inside layers 1 and 2 is now fixed. The four
remaining live checks are each a *residual* of a question that has been
adjudicated — the checker compares two live numbers and they still differ,
because in three of the four cases they are *supposed* to. Each is explained
under *Known limits*.

## By discipline

"Settled" is the column this file published last revision.

| Discipline | Was | After L2 | After L3 | Settled | **Now** | What closed it, or what is still missing |
|---|---:|---:|---:|---:|---:|---|
| Configuration & geometry | 8% | 85% | 80% | 80% | **81%** | Two orphans landed here and both were resolved rather than deferred: the **430 mm belly width closure** is split with both halves named and owned, and the **wing-body fillet turns out to be already spent** — layer 1's build-up charges Raymer's *filleted* Q = 1.00 at the junction, so the fillet is not an improvement the programme may choose to make; it is **mandatory, and worth −2.3% of L/D and radius if it is not built** (R-PD-FILLET). `cav` adds one drawing requirement worth holding: R-CAV-HT, the horizontal tail's chord plane on the boom **axis** at z = +55 mm ±10, which is what the loft already draws and is worth 0.21 points of static margin against the crown-mount shortcut. Still not higher: the aft body **fails** two separation criteria at 15.35°, the store bay is **4.6 mm short a side** (14.0 mm with the build stack), overall length is 2.767 m against a frozen 2.30 m, and the wing station has now moved twice for balance with nothing redrawn. |
| Volume & packaging | 0% | 70% | 72% | 72% | **73%** | The width closure is no longer an orphan — the stack-up half and the layout half each have a name — but the bay it packs into still does not close and the re-loft `mfg` prices at $20,033 is not spent. |
| Aerodynamics | 15% | 75% | 78% | 83% | **86%** | **The downwash gradient — the last handbook form in the aerodynamic build-up — is now a computed, converged, banded number.** `cav` runs a relaxed-wake vortex lattice over **13 tail strips** and publishes **dε/dα = 0.3627, band 0.3546–0.3702**, with a sweep-by-sweep relaxation table showing the last sweep moved it 0.07% (a fixed point, not a budget) and a spanwise table showing that sampling the centreline alone would read 3.5% high. It also **refutes the premise this file gave it**: fixing the tail height moved the gradient 0.3%; fixing the flat wake moved it **twenty times as much**. Not higher: layers 1 and 2 still carry the superseded flat-wake constant (see *Known limits*); the cavity C_d is still an estimate, so the tunnel item is **unmoved**; the separated aft body still has no drag term; and every polar is a standard-day polar. |
| Mass properties | 35% | 80% | 75% | 85% | **86%** | **D2 is adjudicated and the cause was mundane and specific**: `lam`'s skin-region table covers 0–75% of chord and adds the aileron skin outboard of y = 1.55 m, so the strip from 75% chord to the trailing edge **inboard** of the aileron — 855 g of real structure — was covered by no region. Two independent methods went from +11.5% apart to **−0.79%**, an order of magnitude inside the bonding-and-paint allowance either carries. Adopted **7.715 kg box / 8.165 kg group**, which makes `pd.WING_STRUCT_MASS` **0.825 kg light** (R-PD-WING-1). It was also *proved* not to move the spar: the inertia relief distributes wing mass with the same Schrenk shape as the air load, so the running load goes as (m − m_wing) and adding 825 g to both leaves the root moment invariant to 4 × 10⁻¹⁶. Still 86% and not higher: nothing has been weighed, the CG budget is spent, and the composed statement's own CG verdict is quoted against a stale gradient. |
| Propulsion | 25% | 60% | 72% | 78% | **80%** | `prop` now publishes the design cruise point as **CLOSED** rather than as its headline failure: 26.82 m/s at 3,000 m is held at 52.22 kg on **0.926 of the throttle range, +7.4% in hand**. A search-bracket defect surfaced with it and is fixed — the **highest altitude holding cruise is 3,896 m, not the 2,999 m** the module used to print, which was a 1 m shortfall against the cruise altitude and an artefact. Unchanged and still failing: layer 1's own **T/W ≥ 0.30 launch gate, met at 0.156 — a 48% shortfall, published as a failure**; the **cooling duct in the climb** (38.1 of 91.4 g/s, 42%; head metal **295 °C against a 200 °C limit**); and no dyno, no propeller map, no measured CHT. `prop` names its own binding margin honestly: on its BEMT model the service ceiling is **90 m above the cruise altitude on a standard day**, and no hot-and-high case is run anywhere. |
| Flight envelope | 0% | 85% | 85% | 86% | **86%** | Unchanged. **Limit +4.72 / −3.12 g, ultimate +7.07 / −4.68 g**, gust-critical, re-issued at the derived cruise speed with the reduction published *as* a reduction in a design requirement. V_A still exceeds V_c, so the wing is aerodynamically stall-limited to 2.57 g and the design factor is reachable only by a gust. Still standard-day only. |
| Structures | 8% | 65% | 80% | 82% | **87%** | **The proof test has an acceptance number.** A11 was never three opinions: `sd.tip_deflection()` returns the value `spar_size()` bisects to (125.0 mm **by construction**, so it is a sizing target read back and not a prediction), `sd.deflection()` re-integrates the same caps-only beam, and running the **identical FE on the identical load with only the section changed** gives **120.8 mm caps-only against 75.5 mm closed-box — the whole 1.66× gap is section content**, because the caps taper with bending moment while the skins taper with chord cubed, so the skin share of EI *grows* outboard exactly where the deflection double-integral has its lever arm. Published prediction **73.2 mm**, first-article band **62.3–89.0 mm**, recurring **±8.3%**; `mfg` line G-11 now **judges** rather than records, and R-MFG-ATP-1 is closed. The adjudication produced a new finding instead of hiding one: **R-SD-STIFF-1** — layer 2 sizes its stiffness branch on a section omitting **37% of the real EI**, so the adopted cap is conservative by 1.60× and sizing on the real box would take it **−17%**, to a crippling-driven 75.0 mm². Not taken, because it moves `lam`'s ply count, `mfg`'s BOM and the weight statement. Still: **not one of the 334 specified coupons has been cut**, and the mass spiral is unconverged. |
| Laminates & materials | *(no row)* | 0% | 60% | 64% | **66%** | `lam`'s region table gained the fixed trailing edge that closed D2, and `lam` now owns rib pitch and skin buckling between ribs under the orphan sweep. One genuinely new and well-stated limit came out of the deflection work and it belongs here: **a ±45 skin's spanwise modulus is bounded, not single-valued** — ν_xy approaches 1, and the restrained and free bounds differ by **2.7×**. A box skin is restrained at the caps and ribs and free between them, **so no analysis closes it**; it is the dominant term in the proof-test band and it is exactly what a first-article measurement settles. Still 66%: **not one coupon cut**, so every margin is a handbook mean through an assumed knockdown chain; and the firewall still runs **95 °C against the 85 °C** the post-cure buys. |
| Stability & control | 0% | 75% | 82% | 84% | **86%** | The neutral-point band went from 2.13 points of MAC to **1.64**, and — more usefully — from an assumption to a computed band with its sensitivities separated. On the adjudicated gradient the neutral point is **43.13% MAC** and **the composed weight statement closes by 0.07 points (5.07%)**, where on the superseded flat-wake gradient it missed by 0.41 (4.59%). `cav` reports that as it should be reported: *0.07 points of MAC is 0.4 mm of CG travel, and this is a PDR-fidelity mass model* — so R-MASS-CG's two sized closures are no longer required by the gradient but stay priced. The band's high end (the crown mount) still misses at 4.86%, and **R-CAV-HT removes that end for the price of a drawing note.** Not higher: layers 1 and 2 still publish the superseded gradient; the **method** disagreement — a handbook 2·a_w/(π·AR) against a relaxed-wake lattice, 19% apart — is unresolved and only one of the two can be the number quoted; and layer 1 still gives x arms only, so three modules hold three z-columns and their I_yy differ by 42%. |
| Flight control | *(no row)* | 0% | 55% | 65% | **67%** | The structural notch is now centred on a **published frequency with a band** rather than an estimate — R-FCS-NOTCH-1, centred on 11.47 Hz with its −3 dB width covering 10.56–12.63 Hz until a GVT replaces the band with a measurement. **And the notch became mandatory rather than one of two options** (see *Vehicle systems*), which is a firmer design and a worse finding. Everything from the previous revision stands: all 15 conditions meet MIL-F-9490D's 6 dB / 45° in the normal state **and in the rate-only reversion**, the damping target is selected by a stated rule rather than assumed, and FCS-F1 is reported as a **requirements conflict** — DYN-R2's 36.2 rad/s pitch loop is unreachable by *any* actuator, because 11.91 ms of sensor and computer lag alone costs 25° of the 135° available. Not higher: linear models at trim points, no 6-DOF, no fuselage/fin/tail modes, γ needs a GVT, and no software architecture or assurance-level allocation exists anywhere. |
| Aeroelasticity | 0% | 15% | 60% | 60% | **66%** | **`flutter` settled three cross-module questions from one model in this wave** — the package's single published tip deflection and its band (A11), the authoritative first wing bending frequency and its band (B5), and the wing-mass adjudication (D2) — and in each case it explained the disagreement mechanically rather than splitting it. Its own results stand: **V_flutter 299.9 m/s EAS, 6.82×** the 44 m/s requirement, with the binding case an unbalanced control surface on a flexible boom rather than the wing. Not higher: **no GVT**, the tail boom is invented in the file, the skin restraint is bounded rather than known, and the catapult shoe fitting still **fails at 19 launches** against a 1,000-sortie life as statically sized. |
| Store separation | 20% | 55% | 70% | 71% | **72%** | `cav`'s separation content is unchanged and its lattice work is credited to aerodynamics and stability above. **Simultaneous tandem release still fails** — the pair converges to 0.287 m inside a 0.49 m contact diameter — and needs a 400 ms ripple. No CFD, no tunnel drop, no fuselage in the lattice, and the store's mass distribution is still assumed at both ends of what is now an agreement. |
| Recovery | 0% | 45% | 72% | 73% | **75%** | **The reefed sequence closes and the requirement is owned rather than orphaned.** `rec` accepts D3-3 explicitly and satisfies two of its three parts from computation: the reefing ratio is **solved** from the infinite-mass bound at V_D rather than chosen, the disreef delays are each the largest area the sizing bound permits at the speed the aircraft has actually reached, and the bridle is sized at the peak. Four stages, three reefed, **stage-1 sizing bound MS +0.15, integrated peak MS +0.65**. Layer 2's conclusion **reproduces** at the right mass on both conventions — there is no full-open deployment speed. The residual is explicitly a **test item with an acceptance number, not a modelling gap**: the reefed drag-area law for a *cross* canopy has no published source, because Knacke figure 5-72 measures solid flat circular canopies only. |
| Vehicle systems | *(no row)* | 0% | 62% | 62% | **63%** | `sys` **adopted `flutter`'s 11.47 Hz** and retained its own closed form as a labelled alternative — and the adjudication makes its own aeroservoelastic finding **worse and more specific**, which is the right outcome. Its closed form was not scatter inside a shared uncertainty: it holds the caps-only *root* EI constant over the whole semi-span, and the first bending mode carries its motion outboard where the real EI has fallen to 10% of the root value, so its 12.74 Hz sits **above** the stiffest credible section of the FE band. On the adopted frequency, holding the roll loop below the wing caps it at **2.29 Hz — 22% below the 2.93 Hz roll mode it has to control.** **The structural notch is therefore mandatory, not one of two options.** Everything else unchanged: **18 requirements, 6 analysis-only, 10 open, 2 do not comply, 0 complied**; the safety objective misses by 3.7× (2.2× with the planning rule); and **no flight-termination system exists anywhere in layers 1–3**. |
| Operations | *(no row)* | 0% | 58% | 63% | **65%** | Two orphans landed here and both were accepted as **programme items with acceptance numbers** rather than deferred: the firewall fire test / detection / extinguishing, and vibration qualification of the avionics, camera and two masts against a *measured* engine spectrum. §14 now branches on the computed test instead of asserting, and reports the design cruise point as **CLOSING at 0.903 peak throttle, 9.7% in hand** — noting that the margin is standard-day only. Still failing, and published as failures: layer 2's **implicit 5.00 m stroke** against a 5.26 m minimum at constant force; **hot-and-high above 1,022 m density altitude**, where the aircraft's climb gate binds before the launcher's charge; a growth margin of **+0.000 kg at the load-out the launcher is sized for**, because the launcher is sized *on* it; a 3.8 m/s crosswind limit; and a 7.1 m rail that fits no vehicle bed. No engine TBO exists anywhere in the package. |
| Survivability & signatures | *(no row)* | 0% | 45% | 47% | **48%** | Re-flown over the corrected 237 km radius, per-sortie survival goes **4.48% → 6.39%** (+43% relative) on a 19% shorter exposed track. **The conclusion is unchanged**, which is the point of reporting it: the largest signature is still the aircraft's own radio by an order of magnitude — 140 km on the C2 link against 5.4 km acoustic and 11.3 km radar — its 47.1 m TDOA geolocation still beats the aircraft's own 100 m navigation requirement, and **EMCON is still first on both cost rankings and still weighs nothing**, with 9 dB of unused C2 range margin to pay for it. Held at 48%: the RCS is physical optics and **is not valid at L-band**; plume emissivities and transmittances are stated, not modelled; and P(E\|D) and P(H\|E) are stated per threat because nothing in this package can compute them. |
| Manufacturing data | 2% | 2% | 45% | 48% | **53%** | **Every line of the ATP now has a number it can be failed against.** G-11, the wing proof-load test, was the last line that could only *record*: it now **judges** tip deflection against 62–89 mm about the 73.2 mm prediction, read straight from `flutter.proof_deflection()`. R-MFG-ATP-1 is closed, and the CG line's gauge-capability pass (3.07:1 against a 3:1 rule) stands from the previous wave. What replaces R-MFG-ATP-1 is an honest residual rather than a silence: **R-MFG-ATP-2** — the first-article band is 43% wide *because* the ±45 skin's chordwise restraint is bounded and not known, and the first article's own measurement is what narrows it to ±8%. Held to 53%: **there is still no CAD model and no drawing sheet**; the store bay does not close; the ejector cannot be built from two springs; the allowables it inspects to have no supplier data; and every shop process capability is an estimate of a distribution nobody has sampled. |

**The finding that runs across the whole table, and it has not changed.**
**Balance, not mass, is what runs out first.** The not-to-exceed table allows
2.15 kg of growth; the CG envelope allows **0.225 kg** of it at the empennage on
layer 2's neutral point and essentially none on `cav`'s — one to two orders of
magnitude less. No weight-control plan that tracks kilogrammes alone sees that
coming, which is why R-MASS-1 requires a station on every weight-report line and
the aft static margin on every monthly report.

## What changed about the aircraft

- **It is 52.22 kg and the two weight statements agree to −0.042 kg.** MTOW
  40.67 → 52.22 kg (+28.4%), all of it empty mass; empty fraction 54.3% → 64.4%.
  Three-quarters of the empty mass is now built up rather than budgeted, and the
  15% that is not contains **no structure**.
- **It balances, on a 35 mm aft wing station, and the station is load-bearing.**
  CG 26.22–37.38% MAC; aft static margin **+7.39%** on the handbook downwash and
  **+5.75%** on the adjudicated lattice. The composed statement clears the gate
  by 0.07 points. Put the elevator and rudder servos back at the empennage and
  the closure does not survive it.
- **The cruise speed is derived, not published**: 26.82 m/s = 0.9 V_h, with
  `prop`'s independent best-range search landing 0.03% away and 0.926 of the
  throttle range holding it.
- **The design load factor was reduced and it was said out loud** — 5.19 →
  **4.72 g limit**, because the gust factor is linear in V_c — and everything it
  touches was re-sized to the new number.
- **The mission is 252 km, adjudicated, in a 183–252 km band** set entirely by an
  unmeasured BSFC. `prop` 229 km and `sys` 237 km, 3.6% apart on unrelated
  methods: corroboration, not conflict.
- **The catapult is met** at 10,489 J against a 10,506 J gate — the overrun this
  file once published was the cross-layer double-count talking — but the headroom
  is +0.04 kg and the requirement must be written at the not-to-exceed mass.
- **The wing is 0.825 kg heavier than layer 1 carries** (R-PD-WING-1) and the
  spar is **1.60× conservative on stiffness** (R-SD-STIFF-1). Neither has been
  taken, and both are named with the number.
- **The wing-body fillet is mandatory.** The polar already spends it. Not
  building it costs 2.3% of L/D and the same 2.3% of radius.

## Outstanding, in dependency order

Items 1–3 are free and each decides a number the rest of the package quotes.

1. **Propagate `cav`'s adjudicated downwash gradient into layers 1 and 2.**
   `pd.DEPS_DA_VLM` is **0.37972 — the superseded flat-wake snapshot** — and
   both `sd` and `mass` print their "on `cav`'s downwash" margins from it. The
   package therefore publishes **two different aft static margins on the same
   nominal model**: 4.59% (stale, *below* the gate) and 5.07% (adjudicated,
   *above* it). The error is conservative, so nothing published is unsafe — but
   the headline stability number is quoted against an aerodynamic model that has
   been superseded, and `sd`'s accompanying text still attributes the
   disagreement to a tail height `cav` has since shown is worth 0.3%.
   **This is the largest single stale value left in the package.**
2. **Decide whether the neutral point is the handbook form or the lattice.** The
   *consequence* is closed — layer 2 imports the band, prints it, and its
   self-check asserts the gate clears on both ends — but the **method**
   disagreement is 19% and only one of the two can be the number quoted.
   (Check B2. Owner: `sd`, to adopt `cav`'s or to say why not.)
3. **Adopt R-CAV-HT and R-PD-FILLET as drawing notes.** Both are free, both are
   what the loft already draws, and between them they are worth 0.21 points of
   static margin and 2.3% of radius.
4. **Take, or explicitly decline, R-PD-WING-1 (+0.825 kg) and R-SD-STIFF-1
   (−17% of cap).** They pull in opposite directions on mass and both are
   currently carried as findings rather than decisions.
5. **Weigh and swing a real store.** `cav` and `sd` now agree on the pitch
   inertia, and both figures still rest on an assumed internal breakdown. The
   tumble, the 400 ms ripple interval and the minimum release altitude rest on
   them. **Still the cheapest test on the list, and it has not moved since the
   first version of this file.**
6. **Dyno map.** Worth **69 km of published radius — 38% of the band** — which is
   larger than every other correction in `mass`'s ladder put together. The single
   highest-value test in the package.
7. **Propeller map or whirl rig** (R-PROP-2), which collapses the other half of
   the band and is what the launch gate and the climb-gradient gate are argued on.
8. **Ground vibration test.** It now has four named consumers and an acceptance
   band waiting for it: `flutter`'s modal model, the notch centre frequency and
   width (R-FCS-NOTCH-1, 11.47 Hz over 10.56–12.63 Hz), `fcs`'s aeroservoelastic
   gain γ, and the `lam`/`flutter` GJ disagreement.
9. **Build the first article and measure its tip deflection** (R-FL-A11-1). It is
   the only thing that fixes the ±45 skin's chordwise restraint between its two
   bounds, and it narrows the proof-test band from 43% wide to ±8%.
10. **The 334-coupon allowables programme**, of which none is cut, plus the
    fatigue coupons for the shoe fitting — the expensive one, and what converts
    the structural package from a design into a substantiation. **Then** the
    production package: a CAD model and drawing sheets, the re-loft the bay
    needs, the equalising linkage the ejector needs, a hot-and-high re-run of
    both the cruise point and the launch case, and the software architecture and
    assurance-level allocation no layer makes.

## Known limits of this assessment

The percentages are judgement, not measurement. Five cautions.

**The published figure is above a straight roll-up, and here is the gap.**
Effort-weighting the seventeen rows above gives about **75%**. The published
**~81%** adds the package-level work that has no discipline row: one composed
weight statement with a structural guard against cross-layer double counting; a
build that runs 32 of 32 steps clean; a test suite that passes 50 of 50; 48 of
52 cross-checks agreeing; 200 claims verifying against live imports; sixteen
deterministic modules and sixteen generated pages. That integration is real
engineering effort and it is why the number is where it is — but a reader who
wants the conservative figure should take **75%**, and this file would not argue.

**Nothing in this package has been measured.** Not a coupon, not a part on a
scale, not a dyno cell, not a shaker, not a tunnel entry, not a drop test, not a
GVT, not a flight. **Eighty-one per cent of the analysis and integration effort
is done and zero per cent of the verification effort is**, and this ledger has
always counted the former. `lam` puts it in one sentence: *until the coupon
programme runs, this is a design, not a substantiation.*

**The four live checks are residuals, not open questions.** Each is worth
understanding precisely, because a reader who counts them as unanswered will be
misled:

* **A11** compares `sd.tip_deflection()` (125.0 mm) with `flutter`'s box FE
  (75.8 mm) and calls it a contradiction. Both numbers are correct and they are
  *supposed* to differ: the first is a sizing target read back from a bisection,
  the second is a prediction. The deliverable the check gated — one number for
  the proof test — **is closed**, and what the adjudication left behind is
  R-SD-STIFF-1.
* **B2** is the method disagreement of item 2 above. Its consequence is closed;
  its choice of instrument is not.
* **D2** now measures a +7.0% residual between layer 1's adopted wing figure and
  `flutter`'s smeared box, having been +11.5%. It is conservative in the
  direction that matters — a heavier wing relieves more root bending — and it
  was proved not to move the spar.
* **D3** lists eight orphaned requirements for which **the checker has no
  mechanical test**, and records them so the list stays reproducible. All eight
  have since been resolved inside the modules — `pd` §4c (fillet, z/y
  coordinates, belly width, EW payload), `rec` §3 (reefing), `ops` §13b (fire,
  vibration), `lam` (rib pitch and skin buckling). **The check is stale relative
  to the modules that answered it**, and the honest reading is that the orphan
  *list* is closed while the checker cannot see it.

**One stale value, and it is the item at the top of the outstanding list.** The
previous revision of this file recorded four modules whose summary prose
contradicted their own tables. **All four are fixed, and fixed properly** — each
now branches on the computed test rather than asserting a verdict. What remains
is worse in kind though smaller in count: `pd.DEPS_DA_VLM` is a **stale number**,
not stale prose, and it propagates through `sd` and `mass` into the package's
headline static margin. It errs conservatively, and it should still be the first
thing corrected.

**One number this file previously published was wrong and is corrected here.**
The cross-audit quoted `install`'s bearing optimism as 1.18×; the correct figure
is **1.40×**, because bearing stress does not depend on the allowable, so the
ratio of the margins is simply the ratio of the allowables. The defect itself is
fixed — `install.BRG_ALLOW` now imports `sd.SIG_BRG_WET`, no margin goes
negative (worst bearing margin +117.4 → **+83.6**), and the governing case is
unchanged.

Everything labelled "complete" is complete *at preliminary- or detail-design
fidelity*, which is not the same as being right; it means the method is
appropriate, the inputs are stated, and the result can be re-derived by running
the file.
