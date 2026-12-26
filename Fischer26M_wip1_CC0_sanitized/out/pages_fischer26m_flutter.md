<a id="fischer26m-flutter"></a>
<!-- page: /chapters/fischer26m-aeroelasticity-fatigue.html | slug: fischer26m-aeroelasticity-fatigue -->

```yaml
id: "F.M-AE"
title: Fischer 26-M — Aeroelasticity and Fatigue
cluster: FISCHER26
source: /chapters/fischer26m-aeroelasticity-fatigue.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-SD", "F.M-PD"]
status: reference
trl: 2
```

## Fischer 26-M — Aeroelasticity and Fatigue

*Source page:* `/chapters/fischer26m-aeroelasticity-fatigue.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-AE

*Summary:* The two analyses layer 2 deliberately refused to compute. A spanwise beam built from the spar `fischer26m_sd.py` actually sized, free vibration by a finite-element model with an eigensolver written in the file, flutter by the V-g method with Theodorsen's C(k) at two altitudes for every load-out, divergence and control reversal from a real torsion constant, control-surface and fin flutter with the mass balance stated as a number, and a mission fatigue spectrum with a Miner sum, a safe life and an inspection interval. Computed by `fischer26m_flutter.py`; this page is generated from it.

> **KEY TAKEAWAY:** Wing flutter is **not** the risk item on this aircraft. The lowest flutter speed across four load-outs, two altitudes and both root conditions is **300 m/s EAS at 68 Hz**, against layer 2's requirement of 44.0 m/s — a margin of **6.8×**, and **9× maximum operating speed**. The load-outs move it by **4.0%** in total, and almost all of that is the altitude, not the stores: every store is semi-recessed in the *fuselage* and every kilogram of fuel is ahead of the wing box, so **no load-out puts a gram on the wing** and the clamped-root modes are identical across all four. Layer 2's instruction to "re-check for each store load-out, since stores move the wing modes" does not apply to this aeroplane, and saying so is more useful than a table of four identical numbers. What *does* bind: **739 g of aileron mass balance per surface** (2.8% of MTOW for the pair), a **229 N·m/rad** hinge-stiffness floor, **0.13° free play**, and a **tail boom whose dimensions do not exist anywhere in layers 1–2** but which sets a 18 Hz tail-roll mode. Fatigue closes with margin on the composite (4,492 sorties demonstrated against 1,000) but **fails outright on the catapult shoe fitting if it is sized the way layer 2 sizes it** — 19 launches. Six defects in layers 1–2 are documented in §11, including a torsion constant wrong by **7.3×**. And §12 settles the three cross-module contradictions this module was holding open: **one** predicted tip deflection (73.2 mm, first-article band 62–89 mm) so the wing proof test can judge instead of record; **one** wing mass, where the 11.5% argument with `lam` turns out to be 855 g of trailing edge nobody modelled rather than a modelling difference; and **one** first bending frequency, 11.47 Hz with a 10.56–12.63 Hz band for the structural notch to sit inside.

---

### 1. The wing box — you cannot compute flutter from a spar that has no torsion box

Layer 2 sized a two-cap spar with **one** web and no skin. A single-web I-section has essentially no torsional stiffness, so the first thing this layer has to do is close the cell: a rear web at 0.60 mm and 2 plies of ±45 skin at 0.60 mm, both at layer 2's own wet-layup ply thickness, with the front spar at 15% chord and the rear at 60%. Neither the rear web nor the skin appears in layer 2's mass budget.

| | root | tip |
|---|---|---|
| chord | 645 mm | 355 mm |
| EI | 40.1 kN·m² | 4.0 kN·m² |
| GJ (Bredt–Batho) | 47.2 kN·m² | 7.8 kN·m² |
| running mass | 2.122 kg/m | 1.092 kg/m |
| polar inertia I_θ | 0.0768 kg·m | 0.0142 kg·m |
| elastic axis | 0.347 c | 0.346 c |
| mass axis | 0.458 c | 0.487 c |

The elastic axis is **derived, not assumed**: the closed-cell shear-flow problem is solved with booms at the four corners and the redundant constant shear flow that makes the twist zero. It lands at 0.347 c — forward of the box mid-chord (0.375 c) because the front web is 2.0× the thickness of the rear one, which is itself a consequence of layer 2 sizing the front web for shear buckling and never sizing a rear web at all. The mass axis is 11.2% of chord **aft** of it, because the ±45 skin is spread over the whole chord while every load-carrying element sits forward of 60% c. That offset is the flutter mechanism, and §5 runs the sensitivity on it.

The ±45 shear modulus is a first-principles number, not a handbook one: netting analysis gives Q̄₆₆ = E₁/4 = 23.8 GPa exactly.

**The wing box this module builds is heavier than the one layer 1 carries, and that is a modelling difference, not a missing mass.** Built bottom-up from the box that produces the stiffness above, the wing weighs **7.85 kg** including 170 g of aileron servo inside the box. Layer 1's wing row is 7.34 kg — lam's ply-built box 6.89 kg, plus dyn's servos at the carry-through, plus **this module's own 227 g of aileron balance lead**. Structure against structure, 7.68 kg here against 6.89 kg there: **1.12×**, a smeared box against a ply count, and lam adjudicates it. Nothing from this section is added to the weight statement — the servo would be counted twice if it were, which is the cross-audit's **B3c**. The heavier mass is carried into the modal model anyway, because it is the mass of the box that produces the GJ, and because a heavier wing is conservative for flutter.

### 2. Modes

A 20-element, 3-DOF-per-node beam with consistent mass and bending–torsion coupling through the static unbalance S_θ, solved by a Cholesky reduction and a cyclic Jacobi rotation written in the file (pure stdlib, no numpy anywhere in this package).

| mode | frequency | type |
|---|---|---|
| 1 | 11.5 Hz | bending 1 |
| 2 | 54.1 Hz | bending 2 |
| 3 | 116.0 Hz | torsion 1 |
| 4 | 137.9 Hz | bending 3 |
| 5 | 275.3 Hz | torsion 2 |

ω_torsion1/ω_bending1 = **10.12**. That ratio is the headline: classical bending–torsion flutter needs the two frequencies to be able to merge, and a ratio of ten takes a great deal of dynamic pressure to close.

Two cross-checks. Against the classical uniform-cantilever formulae, the tapered beam must fall between the all-tip and all-root uniform answers — bending 1 lands at 11.5 Hz inside 3.9–17.2 Hz, torsion 1 at 116.0 Hz inside 32.0–182.1 Hz. Against layer 2's static tip deflection, the same limit-load running load on this FE beam gives 75.8 mm against `sd.tip_deflection()`'s 125.0 mm — a ratio of 0.61, because layer 2 counts only the caps and this beam also counts the skins and the webs. That gap is adjudicated in §12 and it is the whole of cross-check A11.

**The published first bending frequency is 11.47 Hz**, band 10.56–12.63 Hz — cross-check B5, §12.

### 3. Unsteady aerodynamics

Theodorsen's C(k) in its exact form, with J₀, J₁, Y₀ and Y₁ from the Abramowitz & Stegun 9.4 polynomial and asymptotic expansions — worst error against published Bessel values 4e-09. Jones's two-lag rational approximation is implemented alongside it purely so its error can be *measured*: **0.0145 maximum, 2.2% of |C|**, at k = 0.40. The exact form is what §4 uses. C(k→0) = 1.0000 and C(k→∞) = 0.5000, both asserted in `selfcheck()`.

Strip theory with a 2-D lift slope over-predicts the force on an AR-10 wing, so the circulatory terms are scaled by a₃D/2π = 0.762. Omitting that correction would have made the flutter speed look about 15% lower — conservative, but wrong, and wrong in the direction that hides where the real margin is.

### 4. Flutter — and why the load-outs do not matter here

Solved by the V-g (k) method. Every term in the Theodorsen force is quadratically homogeneous in ω once V = ωb/k is substituted, so the aerodynamic operator factors as ω²B(k) and the flutter determinant becomes a linear complex eigenvalue problem: [(M+B)⁻¹K]q = μq with μ = ω²/(1+ig). Complex eigenvalues come from a Faddeev–LeVerrier characteristic polynomial, Durand–Kerner roots and a Newton refinement on det(D−λI) by complex LU — all written in the file.

| load-out | mass, kg | lowest V_flutter, m/s EAS | margin vs 44.0 m/s |
|---|---|---|---|
| 4 stores, full fuel | 52.74 | 299.9 | 6.82× |
| 2 stores, half fuel | 43.44 | 299.9 | 6.82× |
| 0 stores, half fuel | 36.44 | 299.9 | 6.82× |
| 0 stores, empty fuel | 34.14 | 299.9 | 6.82× |

Lowest of all 16 cases: **299.9 m/s EAS at 68.4 Hz**, a margin of **6.82×** on the requirement, 8.2× V_D and 9.1× VCmax. The mechanism is classical bending–torsion coalescence: as speed rises the torsion branch falls from 116 Hz and the second-bending branch rises from 54 Hz, and they merge at 68 Hz.

**The stores are in the fuselage.** Layer 1's `STORE_ARMS` are fuselage stations and the bays are cut into the keel; the 4.6 kg of fuel sits at 0.80 m, ahead of the wing box. So the clamped-root wing modes are identical to machine precision across all four load-outs, and the only route by which a load-out can reach wing flutter is **body freedom** — releasing the root plunge onto the fuselage mass instead of pretending the wing is built into a wall. That moves the answer by well under one percent. This is a real finding about the configuration, not a shortcut: on an aircraft with wing pylons the table above would be the whole story, and on this one it is nearly empty.

### 5. What the answer actually rests on

| mass axis shift | x_cg | V_flutter, m/s | change |
|---|---|---|---|
| -0.100 c | 0.358 c | 428.0 | +37.6% |
| -0.050 c | 0.408 c | 355.2 | +14.2% |
| +0.000 c | 0.458 c | 311.0 | +0.0% |
| +0.050 c | 0.508 c | 280.6 | -9.8% |
| +0.100 c | 0.558 c | 258.1 | -17.0% |

| GJ scale | GJ root, kN·m² | V_flutter, m/s | change |
|---|---|---|---|
| ×0.50 | 23.6 | 231.7 | -25.5% |
| ×0.75 | 35.4 | 270.3 | -13.1% |
| ×1.00 | 47.2 | 311.0 | +0.0% |
| ×1.50 | 70.8 | 383.2 | +23.2% |
| ×2.00 | 94.3 | 444.6 | +42.9% |

Both monotonicities are asserted in `selfcheck()` — flutter speed must **rise** with torsional stiffness and **fall** with an aft mass axis. If either ever comes out the other way, the sign of S_θ has been inverted and every number in §4 is worthless. Halving GJ, which is what a one-ply skin would do, still leaves 5.3× the requirement, so **skin gauge is not flutter-critical on this wing**.

### 6. Control surfaces — where the requirement actually has teeth

The aileron (25% chord, 38% semi-span) weighs 277 g with its CG 41.1 mm aft of the hinge — a static unbalance of 11.37 g·m. Its rotation frequency on the assumed 229 N·m/rad hinge is 88.8 Hz against a wing torsion of 116.0 Hz, a ratio of 0.77 — *inside* the 1.5× separation a design would normally want, so it does **not** meet the usual frequency-separation target and the mass balance below is doing the work.

The screening 3-DOF solution (plunge/pitch/rotation, quasi-steady hinge moments with C(k) on the incidence term — *not* the full Theodorsen T-function set, and labelled as such) gives 201.6 m/s unbalanced and 333.2 m/s fully balanced.

**The requirement, with a number:** each aileron shall be statically balanced about its hinge to S_β ≤ 0. In the surface nose at 15.4 mm forward of the hinge that is **739 g per surface** — 1,479 g for the pair, 2.83% of MTOW. On a 50 mm balance horn it falls to 227 g. Free play at the surface shall not exceed **0.13°** (FAA AC 23.629-1B / MIL-A-8870C), because free play turns a stable linear system into a limit-cycle oscillator that no solution in this file can predict at any speed.

The elevator is the same story with worse numbers: 313 g, S_β 11.63 g·m, unbalanced screening flutter 181.6 m/s, and **837 g of balance** required in the nose. Two ailerons and one elevator come to **2,316 g** of lead, 4.4% of MTOW, and it appears in no weight statement upstream.

### 7. The tail boom nobody wrote down

Layers 1 and 2 give the tail an area and a combined "tail surfaces + booms" mass and nothing else — no diameter, no wall, no spar. A tail on a boom is exactly where a small, stiff-winged aircraft flutters, so the boom is **defined in this file as an assumption**: 60 mm OD × 2.0 mm wall carbon, EI 8.44 kN·m², GJ 3.64 kN·m².

Boom lateral bending moves the fin root sideways **and yaws it**, and a fin-root yaw is a fin incidence change, so the boom appears as a coupled 2×2 root spring on the fin's plunge and twist. With that spring the fin's first mode drops from 56.6 Hz built-in to 14.3 Hz, and boom torsion carrying the tail in roll — the classical boom-tail antisymmetric mode — sits at **17.9 Hz**, moving between 12.9 and 21.3 Hz over a 1–3 mm wall. Every fin case still clears the requirement by a wide margin, but **the boom is the largest single unknown in the whole aeroelastic model**, and tail + boom built bottom-up comes to 2.51 kg against lam's ply-built 2.53 kg — two independent methods, 0.8% apart.

### 8. Divergence and control reversal, from a real torsion constant

Layer 2 writes `GJ = 0.62 * E_UD * spar['I'] * 0.35`. That is a *bending* inertia multiplied by two guessed factors; it cannot be a torsion constant, because I = 2A(h/2)² knows nothing about the enclosed area of the cell.

| | layer 2 | this layer |
|---|---|---|
| GJ (root) | 6,454 N·m² | 47,170 N·m² |
| AC-to-EA arm | 77 mm | 63 mm |
| V_divergence | 133.3 m/s | 459.5 m/s |

A 7.3× error in GJ and a 1.2× error in the arm, both pushing the same way. Layer 2's answer was conservative — and wrong by a factor of 3.4 on speed, which is not a margin, it is noise. V_div/V_D = 12.5.

Control reversal, from the same GJ with thin-aerofoil flap constants (ideal τ 0.609 against the viscous 0.44 layer 2 uses; dC_m/dδ -0.6495 /rad), sits at **260.8 m/s** — V_rev/V_D = 7.11. The practical consequence is small but real: layer 2's roll rates assume a rigid wing, and at V_D the aileron actually delivers **98.6%** of the rigid figure. The pb/2V numbers should carry that factor before they are quoted as met.

### 9. What none of this clears

A V-g solution on an analytical beam with strip-theory aerodynamics is a design tool. It has no measured stiffness, no measured mass distribution, no joint compliance, no free play and no damping. The full listing states the **GVT** requirement mode by mode — ten modes from wing bending 1 at 11.5 Hz to boom torsion at 17.9 Hz, each with a ±10% frequency band and a mode-shape MAC ≥ 0.90 — plus free-play, hinge-stiffness, static-balance and damping acceptance numbers, and a **flight-flutter-test build-up** at 60/70/80/90/95/100% of VCmax with a 3%-critical damping floor and a 1/g extrapolation that must not cross zero below 42.2 m/s.

### 10. Fatigue

Layer 2 leaves fatigue entirely as a requirement. Here it is a spectrum. A sortie is 5.86 h — climb, 30 min loiter and 4.88 h of cruise, recomputed from layer 1's own fuel budget — against an **assumed** 1,000-sortie service life. Per sortie: one catapult stroke, one launch rotation, 26 assumed manoeuvre cycles, 4 store-release steps, one recovery shock, and **10,412 turbulence load peaks** from a Dryden mission analysis using layer 2's own gust alleviation factor and a Rayleigh peak distribution.

**(a) The composite spar cap is fatigue-benign, and the reason matters.** Miner sum 1.64e-05 per sortie, unfactored life 60,914 sorties, **4,492 sorties demonstrated** after the 13.56 composite life factor — 4× the target. That is not luck: layer 2 sized the cap for 5% tip deflection, which puts the 1 g stress at 32.3 MPa, or 9.5% of the compression design value. A stiffness-driven part does not fatigue. The largest single cycle is not the catapult — it is the **recovery shock**, which bends the wing root *downward* through the wing's own inertia at the 7.07 g ultimate layer 2's reefed-parachute requirement implies.

**(b) The catapult shoe fitting does not close.** Sized the way layer 2 sizes it — net section = F_ult/F_tu — it carries 254 MPa at limit load, cycled 0→max once every single flight, and a Goodman-corrected Basquin life for 7075-T6 with K_t 2.5 gives **76 cycles**, a safe life of **19 launches** against 1,000. The fitting is fatigue-critical, not static-critical, and layer 2's method never asks.

The fix is a stress cap, not a redesign: net-section stress at limit catapult load ≤ **190 MPa**, which is 1.34× the statically-sized area. Both numbers are tiny in absolute terms — 10 mm² and 14 mm² — so a fitting that can actually be machined (150 mm² of minimum-gauge lug) carries 17 MPa and has unlimited life. **Minimum practical gauge governs the shoe — provided the 190 MPa cap is written on the drawing.** A designer who optimises this fitting to static ultimate alone lands on a 19-launch part.

**Life and inspection.** Metallic parts safe-life, composite parts damage-tolerant. Governing item once the shoe meets the cap: the composite spar cap, at 4,492 sorties. Shoe fitting and backing frame: dye-penetrant or eddy-current at every hole every **500 launches**. Spar and wing skins: **200 flight hours** (34 sorties) of visual/tap for barely-visible impact damage, plus a detailed inspection after any recorded impact or hard recovery above 6 g. The composite interval is **not** derived from the damage sum, which is negligible; it is an impact-threat interval, and saying otherwise would be dishonest.

A **97-coupon and element programme** with counts, environments, stress levels and acceptance criteria is in the full listing, because every allowable in layers 2 and 3 — E_UD 95 GPa, σ_c 340 MPa, τ_web 45 MPa, and this file's G₄₅ 23.8 GPa — is a typical published figure, not an allowable.

### 11. Upstream findings

Layers 1 and 2 are not edited. Six defects, each with the file, the line and the corrected number. Two of them — the wing mass row and the two tip deflections — are now **adjudicated** rather than merely reported; §12 is where that is done:

1. **`fischer26m_sd.py:672–673`** — `GJ = 0.62·E·I·0.35` is not a torsion constant; 7.3× low. `e_ac = 0.15·MAC` is an assumed shear-centre offset; the solved value is 63 mm, not 77 mm. V_div 459 m/s, not 133 m/s.
2. **`fischer26m_pd.py` MASS_ITEMS — SUPERSEDED UPSTREAM, and the delta is not additive.** Layer 1 no longer budgets: it carries lam's ply-built structure plus this module's balance lead, at 52.22 kg MTOW. Tail + boom 2.51 kg here against lam's 2.53 kg — 0.8% on two independent methods, and settled. Wing box 7.68 kg here against 6.89 kg — and §12.2 shows that is **not** a smeared-box-versus-ply-count modelling difference: 855 g of it is the fixed trailing edge inboard of the aileron, which `lam`'s chordwise region table does not cover. **Layer 1 is light by 0.825 kg on this row, and it is a real mass.** It does not move the spar — see §12.2.
3. **`fischer26m_sd.py` `tip_deflection()` / `deflection()` — half superseded, half adjudicated.** The two cap-taper floors are gone and both routes now return 125.0 mm. What is left is that neither carries a skin, and neither is a prediction: `spar_size()` bisects until the first returns the limit (-0.00% of it). §12.1 publishes the prediction; **R-SD-STIFF-1** prices the 1.60× conservatism it costs the cap.
4. **`fischer26m_sd.py:161` vs `:336`** — `MIN_PLY` is set to the wet-layup value 0.30 mm and then silently re-bound to the prepreg value 0.25 mm 175 lines later, in a file whose material block rules prepreg out. Small in magnitude; exactly the class of defect this package exists to eliminate.
5. **`fischer26m_sd.py:690`** — the catapult accelerates the aircraft *along* the flight path. It is a longitudinal case for the shoe and the fuselage, not a wing-root bending cycle. The wing's launch cycle is the exit rotation at 1.44 g, not 4.72 g.
6. **`fischer26m_sd.py:604`** — roll rate and pb/2V assume a rigid wing; 98.6% is retained at V_D.

### 12. Adjudications — three cross-module contradictions settled

Three cross-checks were open on this module, and all three were the same disease: two or three models of one physical quantity, none of them adjudicated. This module owns the highest-fidelity model of the wing box, so this is where they are settled.

**A11 — one predicted tip deflection.** Three numbers existed for the wing's tip deflection at limit load and `mfg` could not write a proof-test acceptance inside them, so ATP line G-11 recorded the deflection instead of judging it. They were never three opinions: `sd.tip_deflection()` = 125.0 mm is the function `spar_size()` **bisects**, so it returns the 125 mm limit by construction; `sd.deflection()` = 125.0 mm re-integrates the same two-cap beam. Both carry **caps only** — layer 2 sizes one web and no skin.

| model, same load, same span | tip, mm | vs the box |
|---|---|---|
| `sd.tip_deflection()` — the sizing kernel | 125.0 | 1.66× |
| `sd.deflection()` — same beam, re-integrated | 125.0 | 1.66× |
| this file, caps-only section, same FE | 120.8 | 1.60× |
| this file, full closed box | 75.5 | 1.00× |
| **PUBLISHED, with `lam`'s as-built laminates** | **73.2** | 0.97× |
| layer 2's design limit | 125.0 | 1.66× |

**Why 23% of root EI produces a 1.66× gap** — the part that looked like an arithmetic error and is not. The skins are 23% of *root* EI, but EI is not what the deflection integral weights. The caps taper with the **bending moment**, which falls to nothing at the tip; the skins taper with chord and depth, i.e. as c³. So the skin share grows monotonically outboard — the box is 2.00× the caps-only EI at mid-semi-span — and the double integral of M/EI sees the span-average of that ratio, not the root value. Running the **identical** FE and the identical load on both sections gives 120.8 mm against 75.5 mm: the whole gap is section content. The residual +3.5% between layer 2's caps-only answer and this file's is layer 2's forward-Euler double integration.

**The band, and why it is that wide.** The dominant term is one quantity nobody can compute. A ±45 skin's *spanwise* modulus is bounded, not single-valued, because ν_xy approaches 1: on `lam`'s as-built sandwich it is 13.45 MN/m of width with the chordwise strain fully restrained and 5.04 MN/m with it entirely free — a factor of 2.7. A box skin is restrained at the caps and the ribs and free between them, so no analysis closes it; a static test does. Hence **two** bands: first article **62–89 mm** (-15%/+22%), and recurring **±8.3%** about the first article's own measurement once that has fixed the restraint factor — build scatter only, RSS of cap modulus, cap and skin cured-ply thickness and FE discretisation. **R-FL-A11-1** is the calibration requirement; `mfg` G-11 now judges against these numbers.

**And what it costs.** The wing uses 59% of its deflection allowance, because layer 2 sized the stiffness branch on a section that omits 37% of the real EI. Sizing that branch on this section needs 35.1 mm² of cap; the crippling floor at 75.0 mm² would then govern, so the cap goes to 75.0 mm² against the adopted 90.4 mm² — **-17%**. That is a design change that moves `lam`'s ply count, `mfg`'s BOM and the weight statement, so **R-SD-STIFF-1** states it and does not take it.

**D2 — one wing mass.** This module's smeared box and `lam`'s ply count were 11.5% apart at a like-for-like boundary, and the cause is not the method. `lam` lays skin from the leading edge to 75% chord and adds the aileron skin outboard of y = 1.55 m. Inboard of that station the wing still has a trailing edge, and no region in `lam`'s table covers it: **855 g**.

| wing box structure, both wings | kg |
|---|---|
| `lam`, ply-by-ply from CLT | 6.890 |
| + fixed trailing edge `lam` does not model | +0.855 |
| = `lam`, corrected | 7.745 |
| this file, smeared box | 7.685 |
| **disagreement after the correction** | **-0.79%** |

Adopted: **7.715 kg** of box, plus 0.222 kg of aileron servos and 0.227 kg of balance lead = **8.165 kg** of wing structure, against `pd.WING_STRUCT_MASS` = 7.340 kg. **Layer 1 is light by 0.825 kg** — a real mass, not a method (**R-PD-WING-1**).

**And it does not move the spar.** The inertia relief distributes the wing's own mass with the *same* Schrenk shape as the air load, so the running load is proportional to (m − m_wing) and the root moment sees nothing else. Add 825 g to the wing and the same 825 g arrives in MTOW: layer 2's root ultimate moment moves by -4.4e-16 relative — it does not move, and `sd.relief_invariance()` proves it live rather than arguing it. The second-order effect runs the safe way: the gust-limited load factor falls from 4.716 g to 4.674 g at the heavier mass (-0.89%), because gust response falls with wing loading. Ignoring it is conservative and it is ignored.

**B5 — one first bending frequency.** Published: **11.47 Hz**, band 10.56–12.63 Hz, from the tapered FE beam with bending–torsion coupling and the aileron servo carried as a consistent point mass. `sys`'s uniform-cantilever estimate holds the caps-only **root** EI constant over the whole semi-span; that is one-sided, and it is the dominant error, because the first bending mode carries its motion outboard where the real EI has fallen to 10% of the root value. Its 12.74 Hz sits **above** the 12.63 Hz this model reaches at its stiffest credible section — outside the shared uncertainty, not inside it. `sys` has adopted this module's number. **R-FCS-NOTCH-1**: the structural notch shall be centred on 11.47 Hz with its −3 dB width covering 10.56–12.63 Hz until a GVT replaces the band with a measurement.

### 13. Data provenance

**CALCULATED**, by `fischer26m_flutter.py`, deterministic and re-runnable, pure standard library — the eigensolvers, the Bessel functions, the complex root finder and the Gauss elimination are all written in the file. Methods are classical: Bredt–Batho for GJ, Hermite/linear finite elements with consistent mass, Theodorsen for unsteady aerodynamics, the V-g method for the flutter determinant, Rayleigh–Ritz for divergence and reversal, Miner with normalised composite S-N and Goodman-corrected Basquin for the metal. Fidelity limits are stated where they bind: strip theory with a steady finite-span correction, quasi-steady control-surface hinge moments rather than Theodorsen's T-functions, an invented tail boom, and a clamped wing root. **No 26-M has been built, flown, ground-vibration-tested or fatigue-tested. Nothing on this page is a clearance.**

<details>
<summary>Full calculator output</summary>

```
====================================================================================
1. WING BOX — EI(y), GJ(y), m(y), I_theta(y) FROM THE SPAR LAYER 2 SIZED
====================================================================================
  imported from fischer26m_sd.spar_size(M_ult=1,721 N.m, V_ult=1,557 N)
    cap area (root)      90.4 mm^2 per cap, driver stiffness
    cap spacing h        83.2 mm
    front web            1.20 mm, driver buckling
  box closed here, because layer 2 sized ONE web and no skin, and a
  single-web I-section has essentially no torsional stiffness:
    front spar 0.15 c, rear spar 0.60 c  -> box width 0.45 c
    skin      2 plies x 0.30 mm = 0.60 mm  +-45
    rear web  0.60 mm  +-45  (NOT in layer 2's mass budget)
    G(+-45) by netting analysis  E_UD/4 = 23.8 GPa; layer 2's E_x(+-45) 15 GPa

   y/(b/2)     c m  EI kN.m2  GJ kN.m2   m kg/m  I_th kgm   x_ea/c   x_cg/c  (cg-ea)/c
      0.00   0.645      40.1      47.2    2.122    0.0768    0.347    0.458      0.112
      0.20   0.587      24.1      35.5    1.841    0.0569    0.346    0.461      0.115
      0.40   0.529      13.4      26.0    1.580    0.0410    0.346    0.465      0.119
      0.60   0.471       8.0      18.3    1.366    0.0285    0.345    0.466      0.121
      0.80   0.413       5.8      12.4    1.269    0.0226    0.346    0.489      0.143
      1.00   0.355       4.0       7.8    1.092    0.0142    0.346    0.487      0.142

  ROOT BENDING STIFFNESS breakdown  caps 29.7 + skins 9.0 + webs 1.3 = 40.1 kN.m^2
  ROOT GJ 47.2 kN.m^2 from an enclosed area of 242 cm^2

  ELASTIC AXIS AND MASS AXIS — the offset that drives the flutter mechanism
    x_ea 0.347 c is forward of the box mid-chord (0.375 c) because the
    front web is 2.0x the thickness of the rear one.
    x_cg 0.458 c is aft of it: the +-45 skin is spread over the
    whole chord while the load-carrying material is all forward of 60% c.
    -> mass axis 11.2% of chord AFT of the elastic axis. An aft mass axis is
       the classical bending-torsion flutter driver; section 5 runs the
       sensitivity.
    aerodynamic centre 0.25 c is 9.7% of chord FORWARD of the elastic axis
    -> nose-up aerodynamic moment about the EA with incidence: divergent
       in torsion (section 8), as every conventional wing is.

  WING MASS, BOTTOM-UP FROM THE SAME BOX
    computed  7.85 kg both wings   vs layer 1's budget  7.34 kg   ratio 1.07
    OVER BUDGET by 0.51 kg = 1.0% of MTOW.  See UPSTREAM FINDING 2.
    The heavier mass is carried forward into the modal model because it
    is the mass of the box that produces the GJ above. Thinning the skin
    to make the budget close would also thin the torsion box, and would
    LOWER the flutter speed, not raise it (section 5 quantifies it).

====================================================================================
2. FREE VIBRATION — 3 bending + 2 torsion, coupled FE beam
====================================================================================
  20 two-node elements, 3 DOF/node, consistent mass, root clamped
   mode      f Hz      type   normalised shape, w/w_tip and phi (rad) at y/(b/2):
                                  0.25    0.50    0.75    1.00
      1     11.47   bending  w  -0.060  -0.256  -0.594  -1.000
                             p   0.005   0.013   0.021   0.026
      2     54.12   bending  w  -0.237  -0.582  -0.193   1.000
                             p   0.098   0.185   0.182   0.116
      3    116.01   torsion  w  -0.077  -0.603  -0.995  -0.267
                             p  -4.414  -9.249 -13.580 -15.677
      4    137.85   bending  w   0.397   0.234  -0.468   1.000
                             p  -0.073   0.279   0.891   0.792
      5    252.12   bending  w   0.458  -0.633   0.549  -1.000
                             p  -2.245  -0.816   1.295   3.541
      6    275.31   torsion  w  -0.538   0.024  -0.035   1.000
                             p  -3.338  -3.491   2.855   7.404

  bending  11.5, 54.1, 137.9 Hz
  torsion  116.0, 275.3 Hz
  frequency ratio omega_torsion1/omega_bending1  10.12

  CROSS-CHECK 1 — classical uniform-cantilever formulae
    bending 1: tapered beam must fall between the all-tip and all-root
      uniform answers  3.9 .. 17.2 Hz;  FE gives 11.5 Hz  INSIDE
      span-average properties give 8.6 Hz
    torsion 1: band 32.0 .. 182.1 Hz;  FE gives 116.0 Hz  INSIDE
      the FE answer sits high in the band because taper puts the
      stiffness at the root and the inertia at the tip.

  CROSS-CHECK 2 — against layer 2's static tip deflection
    same limit-load running load, integrated on this FE beam:   75.8 mm
    fischer26m_sd.tip_deflection(A_cap):                 125.0 mm
    ratio 0.61. The FE beam is stiffer because it
    counts the +-45 skins (23% of root EI) and the webs, which layer 2's caps-only
    section modulus does not. Layer 2 is therefore CONSERVATIVE on
    deflection — it sized the cap for 5% of semi-span using
    only part of the structure that resists it. See UPSTREAM FINDING 3.

====================================================================================
3. UNSTEADY AERODYNAMICS — Theodorsen C(k), and how wrong Jones is
====================================================================================
  Bessel functions: Abramowitz & Stegun 9.4 polynomial/asymptotic forms.
    x=1:  J0 +0.76519769  J1 +0.44005059  Y0 +0.08825696  Y1 -0.78121282
    x=5:  J0 -0.17759677  J1 -0.32757914  Y0 -0.30851762  Y1 +0.14786314
    worst absolute error against published values: 3.50e-09

         k   Re C exact   Im C exact   Re C Jones   Im C Jones     |err|
     0.001     0.998383    -0.007001     0.999917    -0.004741   0.00273
     0.010     0.982422    -0.045652     0.992025    -0.045747   0.00960
     0.050     0.909009    -0.130644     0.900688    -0.136459   0.01015
     0.100     0.831924    -0.172302     0.829800    -0.162698   0.00984
     0.200     0.727580    -0.188624     0.740043    -0.190306   0.01258
     0.400     0.624976    -0.164984     0.622708    -0.179329   0.01452
     0.800     0.554147    -0.116502     0.541833    -0.119491   0.01267
     1.500     0.521013    -0.073564     0.513036    -0.069423   0.00899
     3.000     0.506280    -0.040004     0.503355    -0.035670   0.00523
    10.000     0.500618    -0.012447     0.500305    -0.010792   0.00168

  limits:  C(k->0) = 0.999998 (quasi-steady, must be 1)
           C(k->inf) = 0.500000 (must be 0.5)
  Jones's worst error over this band 0.0145 at k = 0.40 (2.2% of |C|).
  The EXACT form is used in section 4; Jones is carried only to
  quantify what a rational approximation would have cost.

  FINITE-SPAN CORRECTION — strip theory with a 2-D lift slope of 2*pi
  overpredicts the aerodynamic force on an AR-10 wing. The
  circulatory terms are scaled by a_3D/(2*pi) = 4.791/6.283 = 0.762.
  Omitting it would have made the flutter speed look ~15% LOWER, i.e. conservative — but
  wrong, and wrong in a direction that hides where the real margin is.

====================================================================================
4. FLUTTER — V-g (k) solution, every load-out, sea level and cruise
====================================================================================
  requirement IMPORTED from fischer26m_sd.aeroelastic_report():
    V_flutter >= 1.2 x V_D = 1.2 x 36.67 = 44.00 m/s EAS
  reference semichord b_ref = MAC/2 = 257 mm;  6 modes in the basis

  V-g AND V-f TRACES, sea level, clamped root, 4-store load-out
        k     V m/s  branch1 f        g  branch2 f        g  branch3 f        g
    5.000       3.5       10.8   -0.021       50.5   -0.024      112.3   -0.033
    2.840       6.2       10.9   -0.038       50.6   -0.042      111.5   -0.058
    1.613      10.9       10.9   -0.069       50.8   -0.077      109.0   -0.098
    0.916      19.4       11.0   -0.132       51.3   -0.147      101.7   -0.147
    0.520      34.8       11.2   -0.269       52.7   -0.305       84.4   -0.133
    0.296      63.9       11.7   -0.589       54.9   -0.701       61.7    0.106
    0.168     118.9       12.4   -1.342       46.5    0.587       56.3   -1.508
    0.095     214.9       12.7   -2.771       40.7    1.253       50.6   -2.376
    0.054     343.7       11.5   -4.292       35.3    1.796       35.4   -2.099
    0.031     443.2        8.4   -4.201       20.0   -1.105       28.0    1.843
    0.017     481.4        5.2   -2.855       10.5   -0.530       21.9    1.678
    0.010     486.1        3.0   -1.638        5.8   -0.394       16.9    1.489
    (branch 1 = wing bending 1, branch 2 = wing bending 2, branch 3 = wing torsion 1)

  load-out                  altitude        root  V_flut m/s  f_flut Hz  V_f/V_req
  4 stores, full fuel      sea level     clamped       311.0       68.9       7.07
  4 stores, full fuel      sea level free plunge       311.7       69.1       7.08
  4 stores, full fuel        3,000 m     clamped       299.9       68.4       6.82
  4 stores, full fuel        3,000 m free plunge       300.1       68.7       6.82
  2 stores, half fuel      sea level     clamped       311.0       68.9       7.07
  2 stores, half fuel      sea level free plunge       311.7       69.1       7.08
  2 stores, half fuel        3,000 m     clamped       299.9       68.4       6.82
  2 stores, half fuel        3,000 m free plunge       300.2       68.7       6.82
  0 stores, half fuel      sea level     clamped       311.0       68.9       7.07
  0 stores, half fuel      sea level free plunge       311.8       69.1       7.09
  0 stores, half fuel        3,000 m     clamped       299.9       68.4       6.82
  0 stores, half fuel        3,000 m free plunge       300.2       68.8       6.82
  0 stores, empty fuel     sea level     clamped       311.0       68.9       7.07
  0 stores, empty fuel     sea level free plunge       311.9       69.1       7.09
  0 stores, empty fuel       3,000 m     clamped       299.9       68.4       6.82
  0 stores, empty fuel       3,000 m free plunge       300.2       68.8       6.82

  WHICH MODES COALESCE
    at k = 0.392, V = 311 m/s the branch frequencies are 11, 54, 73, 139, 175, 272 Hz
    the two branches nearest the flutter frequency 68.9 Hz are
    branch 3 (73 Hz) and branch 2 (54 Hz):
    still air, wing bending 2 is 54 Hz and wing torsion 1 is 116 Hz. As V
    rises the torsion branch falls and the second-bending branch rises;
    they merge at 69 Hz. This is
    CLASSICAL BENDING-TORSION COALESCENCE, driven by the 11% chord
    aft mass-axis offset computed in section 1.

  RESULT — AGAINST THE REQUIREMENT
    lowest V_flutter over all 16 cases 299.9 m/s EAS at 69 Hz
    requirement (layer 2)                    44.0 m/s EAS
    MARGIN  V_flutter/V_req = 6.82   PASS
    V_flutter/V_D = 8.18,  V_flutter/V_CMax = 9.09

  THE LOAD-OUTS BARELY MOVE IT, AND THAT IS THE POINT
    total spread across 4 store/fuel load-outs and 2 altitudes: 4.0%.
    Layer 2's requirement says flutter must be 're-checked for each
    store load-out, since stores move the wing modes'. On THIS aircraft
    they do not, and the reason is in layer 1's own geometry: all four
    stores are semi-recessed in the FUSELAGE keel (STORE_ARMS are fuselage
    stations) and the 4.6 kg of fuel sits at 0.80 m, ahead of the wing box.
    No load-out puts a single gram on the wing, so the clamped-root wing
    modes are IDENTICAL to machine precision across all four. The only
    route left is body freedom — releasing the root plunge onto the
    fuselage mass — and that moves V_flutter by 0.20%.

    SO WHAT DOES MOVE, AND WHAT ACTUALLY BINDS:
      * mass-axis position (section 5) — a 0.05c aft shift of the
        mass axis is worth far more than any load-out
      * torsional stiffness (section 5) — and GJ here depends on a
        2-ply skin and a rear web that layer 2 never sized
      * the CONTROL SURFACES (section 6) and the TAIL (section 7), which
        is where a small stiff-winged UAV actually flutters
      * this wing's flutter speed is 9x maximum
        operating speed; a wing that stiff is not the risk item, and
        saying so is more useful than a per-load-out table of identical
        numbers.

====================================================================================
5. SENSITIVITY — mass axis, elastic axis, torsional stiffness
====================================================================================
  baseline sea-level V_flutter 311.0 m/s at 68.9 Hz

  MASS AXIS moved aft (+) or forward (-) of the computed 0.458 c
    d(x_cg)/c   x_cg/c  V_flut m/s    change     f Hz
       -0.100    0.358       428.0    +37.6%     65.1
       -0.050    0.408       355.2    +14.2%     66.9
       +0.000    0.458       311.0     +0.0%     68.9
       +0.050    0.508       280.6     -9.8%     70.7
       +0.100    0.558       258.1    -17.0%     72.1
    Monotone: aft mass axis LOWERS the flutter speed. That is the
    classical result and selfcheck() asserts it — if this table ever
    comes out the other way, the sign of S_theta has been inverted and
    every number in section 4 is worthless.

  TORSIONAL STIFFNESS scaled
     GJ scale  GJ root kN.m2  V_flut m/s    change     f Hz
         0.50           23.6       231.7    -25.5%     48.5
         0.75           35.4       270.3    -13.1%     61.1
         1.00           47.2       311.0     +0.0%     68.9
         1.50           70.8       383.2    +23.2%     82.2
         2.00           94.3       444.6    +42.9%     93.8
    V_flutter rises roughly as sqrt(GJ), as the binary theory says it
    must. Halving GJ — which is what a 1-ply skin instead of 2 would do —
    still leaves 5.3x the requirement, so the skin gauge is not flutter-critical.

  ELASTIC AXIS moved (a proxy for getting the rear web thickness wrong)
    d(x_ea)/c   x_ea/c  V_flut m/s    change
       -0.050    0.297       310.3     -0.2%
       +0.000    0.347       311.0     +0.0%
       +0.050    0.397       312.8     +0.6%
    Moving the EA aft moves it TOWARDS the mass axis, which reduces the
    static unbalance and raises V_flutter, and simultaneously increases
    the AC-to-EA arm, which lowers the divergence speed (section 8).
    The two requirements pull in opposite directions; on this aircraft
    both have so much margin that the trade is not live.

====================================================================================
6. CONTROL-SURFACE FLUTTER — aileron and elevator rotation modes
====================================================================================
  INPUTS THAT ARE NOT AERODYNAMIC — state them, then measure them
    hinge-line rotational stiffness (servo + linkage + horn)    229.2 N.m/rad
      = 4.0 N.m at 1 deg. ASSUMED, for a metal-geared HV digital servo.
    free-play limit, ailerons and elevators    0.13 deg total at the surface
    free-play limit, rudder                    0.26 deg
      Source: FAA AC 23.629-1B / MIL-A-8870C. This is a HARD number:
      free play converts a stable linear system into a limit-cycle
      oscillator that no linear flutter solution can predict.
    hinge-moment derivatives Ch_alpha -0.55 /rad, Ch_beta -1.00 /rad
      handbook 2-D plain-flap values, small deflection, attached flow.

  AILERON  25% chord, 38% semi-span, typical section at y/(b/2) = 0.81
    surface chord 102.5 mm, span   950 mm, mass   277 g each
    CG  41.1 mm AFT of the hinge = 40% of surface chord
    static unbalance S_beta   11.37 g.m per surface
    inertia about hinge I_beta    736.0 g.mm^2 x1e3   (7.360e-04 kg.m^2)
    rotation frequency sqrt(K_hinge/I_beta)    88.8 Hz
      vs wing torsion 1 116.0 Hz  -> ratio 0.77
      A rotation frequency close to a wing mode is the classical
      coalescence risk; separation of at least 1.5x is the usual
      design target and this DOES NOT MEET it.

    SCREENING 3-DOF (plunge / pitch / rotation), sea level:
      unbalanced   V_flutter    201.6 m/s at  76.7 Hz
      100% balanced  V_flutter    333.2 m/s at  72.3 Hz

    MASS BALANCE — THE REQUIREMENT, WITH A NUMBER
      to bring S_beta to zero with the balance mass in the surface
      nose at 15.4 mm forward of the hinge:
        m_balance = S_beta / r = 11.37 g.m / 15.4 mm = 739 g per surface
        2 surfaces -> 1479 g total, 2.83% of MTOW
        on a balance horn 30 mm ahead of the hinge:   379 g per surface
        on a balance horn 50 mm ahead of the hinge:   227 g per surface
        on a balance horn 80 mm ahead of the hinge:   142 g per surface
        on a balance horn 100 mm ahead of the hinge:   114 g per surface   <- pd.BALANCE_HORN_ARM, ADOPTED BY LAYER 1

      ALREADY INCORPORATED (cross-audit B3c). This is a REQUIREMENT
      this module raises and layer 1 has since MET: pd carries
      SBETA_AILERON = 11.37 g.m — this section's own S_beta —
      and M_BAL_AIL = 2*S_beta/100 mm = 227 g inside the wing row of
      MASS_ITEMS, at the horn station. Re-derived here at the
      re-baselined mass the same requirement is 227 g:
        re-derived here (2 surfaces, 100 mm horn)     227.4 g
        carried by layer 1 (pd.M_BAL_AIL)             227.4 g
        RESIDUAL                                       -0.0 g
      NOTHING IS ADDED TO THE WEIGHT STATEMENT HERE. What this module
      still owns is the DEPENDENCE: m = S_beta / r, so the lead is set
      by the horn arm and by nothing else. At the 30 mm horn the same
      requirement costs 758 g — 3.3x the adopted mass — so the horn
      length is a WEIGHT decision made in this module's units, and any
      shortening of it re-opens layer 1's aft CG closure.
      REQUIREMENT: each aileron shall be statically balanced about
      its hinge line to S_beta <= 0 (nose-heavy), verified by
      weighing the finished surface on a hinge-line knife edge to
      +-6 g, and total free play at the surface
      shall not exceed 0.13 deg.

    HINGE-STIFFNESS SCAN — what the servo and linkage must deliver
      K_hinge N.m/rad  omega_beta Hz  V_flut m/s  V_f/V_req
                   25           29.3       113.4       2.58
                   50           41.5       124.8       2.84
                  100           58.7       146.7       3.33
                  229           88.8       201.6       4.58
                  400          117.3       233.3       5.30
                  800          165.9       264.1       6.00
      REQUIREMENT: aileron hinge-line rotational stiffness, measured
      at the surface with the servo powered and the linkage installed,
      shall be >= 25 N.m/rad (0.4 N.m per degree).

  ELEVATOR  35% chord on a horizontal tail of
    span 1191 mm, chord 265 mm, area 0.315 m^2 (layer 1)
    HT box: EI 0.77 kN.m^2, GJ 1.67 kN.m^2, mass 800 g
    HT bending 1   53.4 Hz, bending 2  334.7 Hz, torsion 1  282.3 Hz
    elevator mass 313 g, CG 37.1 mm aft of hinge, S_beta 11.63 g.m
    rotation frequency 92.4 Hz vs HT torsion 282.3 Hz -> ratio 0.33
    screening V_flutter unbalanced   181.6 m/s at 101.7 Hz
    screening V_flutter balanced     478.5 m/s at 150.2 Hz
    MASS BALANCE REQUIREMENT: 837 g in the elevator nose
      at 13.9 mm, or 233 g on a 50 mm horn,
      or 116 g on the 100 mm horn layer 1 adopted.
      ALREADY INCORPORATED: pd.SBETA_ELEVATOR = 11.63 g.m and
      pd.M_BAL_ELEV = 116 g are inside the tail row of MASS_ITEMS.
      Re-derived here: 116.3 g, residual +0.0 g. Nothing is added.

====================================================================================
7. FIN AND TAIL — the boom is the flexibility nobody wrote down
====================================================================================
  BOOM (ASSUMED — no boom exists in layers 1 or 2)
    60 mm OD x 2.0 mm wall carbon tube, length 1.52 m
    EI    8.44 kN.m^2   GJ    3.64 kN.m^2   mass   828 g

  SURFACES, each as a uniform 2-web box with 2-ply +-45 skins
    horizontal tail: span 1.191 m, chord   265 mm, area 0.315 m^2
      EI   0.77 kN.m^2  GJ   1.67 kN.m^2  m 0.672 kg/m  x_ea 0.450c  x_cg 0.492c
      cantilever  bending   53.4,  334.7 Hz   torsion  282.3,  846.8 Hz
    vertical tail  : span 0.738 m, chord   492 mm, area 0.363 m^2
      EI   3.62 kN.m^2  GJ  10.70 kN.m^2  m 1.197 kg/m  x_ea 0.450c  x_cg 0.494c
      cantilever  bending   56.6,  354.5 Hz   torsion  229.0,  687.1 Hz

  tail + boom mass, bottom-up  2.51 kg   vs layer 1's CURRENT row for 'tail surfaces + booms' 2.90 kg
    (layer 1 mass item, imported: 'tail surfaces + booms')
    ratio 0.87  inside layer 1s row
    That row is no longer the 1.35 kg BUDGET this section was written
    against: layer 1 now carries lam's ply-built 2.532 kg plus this
    module's own elevator and rudder balance lead (116 + 249 g). The
    smeared box here and lam's ply stack are two independent methods and
    they agree to 0.8% on the structure — which is the most solid
    structural number in the package, and it is NOT a delta to be added.

  FIN ON THE BOOM — root springs from the boom's own stiffness
    lateral bending of the boom moves the fin root sideways AND yaws
    it, and a fin-root yaw IS a fin incidence change. The 2x2 tip
    stiffness of a cantilever boom is therefore a coupled root spring
    on the fin's plunge and twist DOFs:
      k_yy     29.1 kN/m   k_ytheta    -22.1 kN/rad   k_theta     22.3 kN.m/rad
    fin built in at the boom end       modes 57, 232, 354, 699 Hz
                                       V_flutter   594.0 m/s at 136.9 Hz   V_f/V_req 13.50  PASS
    fin on the flexible boom           modes 14, 90, 149, 486 Hz
                                       V_flutter   520.2 m/s at 86.8 Hz   V_f/V_req 11.82  PASS
    fin on the boom, HT mass on top    modes 9, 53, 145, 372 Hz
                                       V_flutter   830.0 m/s at 37.0 Hz   V_f/V_req 18.86  PASS

  BOOM TORSION carrying the tail in roll
    tail roll inertia about the boom axis  191.1 g.m^2
    boom torsion frequency   17.9 Hz
    This is the ANTISYMMETRIC tail mode. It couples the two HT halves
    in opposition and is the classical T-tail / boom-tail flutter
    path. It is listed in the GVT requirement in section 9 as a mode
    that MUST be measured, because its frequency depends entirely on a
    boom whose dimensions do not yet exist in the design.

  BOOM SENSITIVITY — halving the wall thickness
    wall 1.0 mm -> EI   4.44 kN.m^2, GJ   1.92 kN.m^2, boom torsion  12.9 Hz
    wall 2.0 mm -> EI   8.44 kN.m^2, GJ   3.64 kN.m^2, boom torsion  17.9 Hz
    wall 3.0 mm -> EI  12.03 kN.m^2, GJ   5.20 kN.m^2, boom torsion  21.3 Hz

====================================================================================
9. GVT AND FLIGHT-FLUTTER-TEST REQUIREMENTS — numbers, not adjectives
====================================================================================
  A p-k or V-g solution on an analytical beam with strip-theory aero is
  a design tool. It has no measured stiffness, no measured mass
  distribution, no joint compliance, no free play and no damping. The
  following is what turns it into a clearance.

  GVT — MODES TO BE MEASURED, AND THE BAND EACH MUST FALL IN
    Correlation criterion: measured frequency within +-10% of the
    analytical value AND mode-shape MAC >= 0.90 against the
    corresponding analytical mode. A mode outside either gate forces a
    model update and a re-run of section 4 before flight.
    mode                                f_analysis Hz      accept band Hz
    wing symmetric bending 1                     11.5         10.3 - 12.6
    wing symmetric bending 2                     54.1         48.7 - 59.5
    wing torsion 1                              116.0       104.4 - 127.6
    wing bending 3                              137.9       124.1 - 151.6
    wing torsion 2                              275.3       247.8 - 302.8
    HT bending 1                                 53.4         48.1 - 58.7
    HT torsion 1                                282.3       254.0 - 310.5
    fin bending 1 (fin built in)                 56.6         50.9 - 62.2
    fin torsion 1                               229.0       206.1 - 251.9
    boom torsion / tail roll                     17.9         16.1 - 19.6

  GVT — WHAT ELSE IS MEASURED, WITH ITS ACCEPTANCE NUMBER
    control-surface free play, each surface, at the surface trailing
      edge with the actuator powered:  <= 0.13 deg (ailerons, elevator),
      <= 0.26 deg (rudder). Measured at +-0.1 N.m applied hinge moment.
    hinge-line rotational stiffness, each surface: >= 229 N.m/rad
      (section 6 shows the flutter speed falls as sqrt(K) below this).
    static balance of each surface about its hinge: nose-heavy or
      neutral, S_beta <= 0, weighed to +-5 g.
    structural damping of each mode: report g; the V-g solution assumes
      g = 0, so any measured g > 0 is margin, and a mode with
      g < 0.01 is flagged for instrumentation in flight test.

  FLIGHT FLUTTER TEST — BUILD-UP AND ACCEPTANCE
    Excitation: control-surface frequency sweep (chirp) 5-464 Hz
    plus a stick rap, at each test point. Instrumentation: one triaxial
    accelerometer per wing tip, one per HT tip, one on the fin tip, one
    at the boom/fuselage junction; sample >= 2048 Hz.
    Speed build-up in EAS, each point held for >= 4 excitation cycles:
      60% VCmax =  19.8 m/s   damping of every tracked mode
        must be >= 0.03 (3% critical) and the trend of g vs V
        must be non-decreasing; a 2-point extrapolation of 1/g vs V
        must not cross zero below 42.2 m/s (1.15 V_D).
      then 70%, 80%, 90%, 95%, 100% of VCmax on the same gates.
    Envelope cleared on completion: 33.0 m/s EAS operating,
    36.7 m/s design dive demonstrated by extrapolation only.

  WHAT WOULD INVALIDATE SECTION 4 IMMEDIATELY
    * a measured wing torsion 1 more than 10% below 116 Hz — V_flutter
      scales as roughly sqrt(GJ), so a 20% frequency shortfall is a
      36% stiffness shortfall and, since V_flutter also goes
      as sqrt(GJ), a 20% flutter-speed loss;
    * any measurable free play beyond the limits above, which makes the
      linear solution inapplicable at ANY speed;
    * a wing-root joint that behaves as a spring rather than a clamp —
      section 4's clamped-root assumption is the one this model cannot
      verify from first principles.

====================================================================================
8. DIVERGENCE AND CONTROL REVERSAL — recomputed from THIS GJ
====================================================================================
  4-term Rayleigh-Ritz on the tapered GJ(y), EA-to-AC arm from
  section 1's shear-centre solution (9.7% chord at the root).
    q_divergence             129,307 Pa
    V_divergence               459.5 m/s EAS
    V_D (layer 2)               36.7 m/s   -> V_div/V_D 12.53  PASS

  AGAINST LAYER 2's ESTIMATE
    layer 2: GJ = 0.62*E*I*0.35 =     6,454 N.m^2, e = 0.15*MAC = 77 mm
             V_div 133.3 m/s
    here:    GJ(root)          =    47,170 N.m^2, e(root) = 63 mm
             V_div 459.5 m/s
    Layer 2's GJ is 7.3x too SMALL and its EA-to-AC arm is
    1.2x too LARGE. The two errors both push V_div down, so layer 2 was
    conservative — but by a factor of 3.4 on speed, which is
    not a margin, it is noise. See UPSTREAM FINDING 1.

  CONTROL REVERSAL
    thin-aerofoil flap constants for a 25% aileron:
      ideal tau 0.609; layer 2 uses the viscous value 0.44 (imported)
      dCm_ac/d(delta) -0.6495 /rad
    q_reversal 41,657 Pa  ->  V_reversal 260.8 m/s EAS
    V_rev/V_D 7.11  PASS

    AILERON EFFECTIVENESS RETAINED (rolling moment / rigid-wing value)
      Vc      26.8 m/s    0.993   ( 0.7% lost to wing twist)
      VCmax   33.0 m/s    0.989   ( 1.1% lost to wing twist)
      Vd      36.7 m/s    0.986   ( 1.4% lost to wing twist)
    Layer 2's roll-rate calculation assumes a RIGID wing. At V_D the
    aileron delivers 98.6% of that; its pb/2V figures should be
    scaled by this factor before they are quoted as met.

====================================================================================
10. FATIGUE — spectrum, Miner damage, safe life, inspection interval
====================================================================================
  SORTIE, from layer 1's own mission fuel budget recomputed here
    climb  28.7 min + loiter 30 min + cruise/transit 4.88 h
    = 5.86 h per sortie.  ASSUMED design service life 1,000 sorties = 5,858 flight hours.

  STRESS TRANSFER FUNCTIONS (caps-only section, conservative:
  it ignores the skins that section 1 shows carry 23% of root EI)
    wing root bending at 1 g               243.2 N.m
    spar-cap axial stress per g            32.33 MPa/g
    semi-wing mass moment about root       4.463 kg.m  -> inertia bending     43.8 N.m/g

  THE SPECTRUM, PER SORTIE
    event                                    cycles      from        to    units
    catapult stroke, shoe fitting                 1       0.0    2611.8        N
    launch rotation, wing (1 -> 1.2Vs)            1       1.0       1.4        g
    manoeuvre, gentle turn (ASSUMED)             20       1.0       1.5        g
    manoeuvre, hard turn (ASSUMED)                5       1.0       2.0        g
    manoeuvre, evasive (ASSUMED)                  1       1.0       2.5        g
    store release step, wing bending              4     243.2     226.9      N.m
    recovery shock, wing inertia (down)           1     243.2    -309.6      N.m
      catapult: heavy load-out 58.2 kg, exit 21.18 m/s over a 5 m
        stroke -> 4.57 g, 2,612 N limit
      launch rotation: exit at 1.2 Vs, so the attainable load factor is
        1.2^2 = 1.44 g. The catapult itself accelerates the aircraft
        ALONG the flight path, not normal to the wing, so it is NOT a
        wing-bending cycle — layer 2's text implies it is. See UPSTREAM FINDING 4.
      recovery: layer 2 shows there is no flyable full-open deployment
        speed, so the reefed sequence is designed to the structural
        ultimate 7.07 g. The wing's own mass then bends the root
        DOWNWARD, a full reversal from the +1 g flight case. This is the
        largest single cycle in the spectrum.

  TURBULENCE, mission-analysis (Dryden, Kg = 0.636 imported from layer 2)
    segment           sigma_w  sigma_dn   N0 Hz   seconds     peaks
    climb                 0.7     0.138   0.483      1549       748
    climb                 2.1     0.413   0.483       172        83
    cruise/transit        0.7     0.142   0.498     15813      7871
    cruise/transit        2.1     0.426   0.498      1757       875
    loiter                0.7     0.133   0.465      1620       753
    loiter                2.1     0.398   0.465       180        84
    total load peaks per sortie 10,412
    Rayleigh peak distribution, level-crossing counted. For a narrow-
    band Gaussian response this equals rainflow to within a few percent
    (Bendat / Dirlik); the response is narrow-band because the dominant
    filter is the aircraft's own heave mode, not a structural one.

  (a) COMPOSITE SPAR CAP — compression-dominated
    S-N: S_max/S_ult = 1 - 0.10*log10(N), the 'ten percent
    per decade' normalised law for compression-critical carbon/epoxy
    (MIL-HDBK-17 / CMH-17-class data). S_ult = SIG_C_UD = 340 MPa, imported.
    launch rotation, wing (1 -> 1.2Vs)          1 cyc  S_max   46.6 MPa  N  4.27e+08
    manoeuvre, gentle turn (ASSUMED)           20 cyc  S_max   48.5 MPa  N  3.75e+08
    manoeuvre, hard turn (ASSUMED)              5 cyc  S_max   64.7 MPa  N  1.25e+08
    manoeuvre, evasive (ASSUMED)                1 cyc  S_max   80.8 MPa  N  4.20e+07
    store release step, wing bending            4 cyc  S_max   32.3 MPa  N  1.12e+09
    recovery shock, wing inertia (down)         1 cyc  S_max   41.2 MPa  N  6.16e+08
    gust bins (Rayleigh, per sortie)      
      all turbulence                        10412 cyc  damage 1.629e-05
    MINER SUM per sortie 1.642e-05
    unfactored life 60,914 sorties; with the composite life factor 13.56
    (AC 20-107B / Whitehead, single test article, no load enhancement)
    the DEMONSTRATED life is 4,492 sorties
    against the 1,000-sortie target -> PASS, margin x4
    The cap is fatigue-benign because it is a STIFFNESS-driven part:
    layer 2 sized it for 5% tip deflection, which puts the
    1 g stress at 32.3 MPa = 9.5% of the
    compression design value. Cycling is not what will fail this cap.

  (b) METALLIC CATAPULT-SHOE FITTING — 7075-T6, and it does NOT close
    Sized the way layer 2 sizes it — on static ultimate:
      ultimate shoe load 5,877 N (= 1.5 x 1.5 x 2,612 N limit,
      the composite-attachment factor from layer 2's UL2.3 block)
      net section A = F_ult/Ftu = 10 mm^2 at Ftu 572 MPa
      -> nominal stress at LIMIT load 254 MPa,
         cycled 0 -> 254 MPa once per sortie (R = 0)
      Basquin sigma_a = 1466*(2N)^-0.143, Goodman on the mean,
      Kt = 2.5 for a bolted lug:  N = 76 cycles to failure
      safe life = N / scatter 4 = 19 launches
      *** FAIL: 19 launches against a 1,000-sortie life. ***
      The fitting is FATIGUE-CRITICAL, not static-critical. Layer 2
      designs it to an ultimate load and stops; that is the wrong
      criterion for a part that sees its full design load once every
      single flight.

    WHAT WOULD CLOSE IT, WITH THE NUMBER
      target 1,000 launches x scatter 4 = 4,000 cycles
      -> equivalent fully-reversed allowable 406 MPa
      -> nominal limit-load stress must be <= 190 MPa
      -> net section >= 14 mm^2, which is 1.34x the statically-sized area
      REQUIREMENT: the catapult shoe fitting and its backing frame shall
      be sized so the net-section stress at LIMIT catapult load does not
      exceed 190 MPa, with Kt <= 2.5 at every hole,
      or shall be qualified by a 4,000-cycle constant-amplitude
      test at limit load with no detectable crack.
      Mass cost: at 14 mm^2 net section over an ASSUMED 0.30 m load
      path in 7075, 3 g of extra fitting — 0.01% of MTOW.
      Kt is the lever: dropping Kt from 2.5 to 1.8 by a
      generously radiused, cold-worked hole raises the allowable
      nominal stress to 264 MPa and removes most of the area penalty.

    AND NOW THE HONEST QUALIFIER, BECAUSE THE ABSOLUTE NUMBERS ARE TINY
      Both areas are small: 10 mm^2 static, 14 mm^2 fatigue. A fitting
      that can actually be made — two 3 mm lugs 25 mm wide = 150 mm^2 —
      carries only 17 MPa at limit and has N = 2.33e+12
      cycles, i.e. unlimited life. So MINIMUM PRACTICAL GAUGE governs the
      shoe, not fatigue — PROVIDED the 190 MPa cap is written
      into the drawing. A designer who optimises this fitting to static
      ultimate alone, as layer 2's method invites, lands on 10 mm^2 and a
      19-launch part. That is the whole point of writing the number down.

  (c) SHOE BOLTS
    4 x M6 A4-70 stainless in single shear: tau at limit 23 MPa
    A4-70 Rm 700 MPa; a rolled-thread stainless bolt has an
    endurance limit near 0.25 Rm = 175 MPa in axial tension. In SHEAR the
    bolt is not the fatigue-critical element — the HOLE is, and the
    governing damage mechanism is FRETTING at the shoe/frame interface,
    which no S-N curve in this file predicts.
    REQUIREMENT: interference-fit or bushed holes, a controlled preload
    of 8.9 kN per bolt (70% of the A4-70
    proof load), and a fretting inspection at every shoe removal.

  SAFE LIFE, DAMAGE TOLERANCE AND THE INSPECTION INTERVAL
    composite spar cap, demonstrated life          4,492 sorties
    catapult shoe fitting AS STATICALLY SIZED         19 launches   FAIL
    catapult shoe fitting AT MINIMUM GAUGE      5.82e+11 launches   PASS
    GOVERNING ITEM once the shoe meets the 190 MPa cap: composite spar cap,
    at 4,492 sorties against the 1,000-sortie target  ->  PASS

    Metallic parts are handled SAFE-LIFE here (retire at the life),
    because a 7075 lug in a 52 kg airframe has no inspectable crack-
    growth interval worth having. Composite parts are handled DAMAGE-
    TOLERANT: the fatigue sum above is negligible, so the composite
    inspection interval is set by IMPACT DAMAGE, not by cycling.
    INSPECTION INTERVAL, from the governing safe life with the standard
    factor of 2:
      shoe fitting and backing frame:  every 500 launches, dye-penetrant or eddy-
      current at every hole, with the shoe removed.
      If the fitting is sized on static ultimate alone, that interval
      collapses to 9 launches, which is not an inspection programme,
      it is a rebuild programme.
      spar and wing skins: 200 flight hours (= 34 sorties, ASSUMED GA practice)
      visual/tap for BVID over the whole wing box, and a detailed
      inspection after any recorded impact or hard recovery > 6 g;
      the criterion is BVID = damage still visible at 1 m under 500 lux,
      with a no-growth demonstration to 13,560
      sorties of the spectrum above on a damaged element.

  COUPON AND ELEMENT PROGRAMME — counts, levels, acceptance
    test                                         n  x cond   condition / level
    UD compression static, ASTM D6641            6       3   RTD / ETW 70C-85%RH / CTD -40C
                        accept: B-basis per CMH-17 (mean - k*s)
    UD tension static, ASTM D3039                6       1   RTD
                        accept: B-basis
    +-45 in-plane shear, ASTM D3518              6       1   RTD
                        accept: G_xy within 15% of the E_UD/4 netting value used in
                        section 1
    open-hole compression, ASTM D6484            6       2   RTD, ETW
                        accept: B-basis; sets the cap knockdown
    UD compression-compression fatigue, R = 10   6       3   30%, 45%, 60% of static compression
                        accept: no failure below 1e6 cycles at the 30% level
    bolted joint bearing-bypass, ASTM D5961      6       2   RTD, ETW
                        accept: bearing stress at 4% hole deformation >= the section
                        4 demand
    spar-cap splice element                      3       1   RTD
                        accept: static to ultimate then 2 lifetimes of the section
                        10 spectrum
    lug/fitting fatigue, 7075-T6                 4       3   1.00/1.15/1.30 x limit catapult
                        accept: no crack at 4,000 cycles at limit
    impact / CAI, ASTM D7136-D7137               5       2   BVID and 1.5 x BVID energy
                        accept: residual compression >= design ultimate strain
    TOTAL 97 coupons and elements.
    Every allowable used in layers 2 and 3 — E_UD 95 GPa, SIG_C_UD
    340 MPa, TAU_WEB 45 MPa, E_WEB 15 GPa and this file's
    G_45 23.8 GPa — is a TYPICAL PUBLISHED FIGURE, not an
    allowable. This programme is what converts them.

====================================================================================
12. ADJUDICATIONS — cross-checks A11, D2 and B5
====================================================================================

  12.1  A11 — ONE PREDICTED TIP DEFLECTION, AND A PROOF-TEST BAND
    All four rows below are the SAME load — layer 2's own Schrenk running
    load at n = 4.716 g limit — over the same 2.500 m semi-span.
    model                                           tip mm    vs box
    sd.tip_deflection(A_cap)  SIZING KERNEL          125.0      1.66
    sd.deflection()           caps-only beam         125.0      1.66
    this file, caps-only section, same FE            120.8      1.60
    this file, full box (caps+skins+webs)             75.5      1.00
    PUBLISHED PREDICTION, as-built laminates          73.2      0.97
    layer 2 design limit 5% of semi-span             125.0      1.66

    WHY THE SPREAD IS 1.66x WHEN THE SKINS ARE ONLY 23% OF ROOT EI. The caps taper
    with the bending moment and the skins taper with chord cubed, so the skin
    share GROWS outboard: at mid-semi-span the box is 2.00x the caps-only EI and
    at the tip 1.77x. The deflection double-integral weights the OUTBOARD span, so
    it sees the span-average of that ratio, not the root value. Running the
    identical FE and the identical load on both sections gives 120.8 mm caps-only
    against 75.5 mm for the box: the whole of the gap is section content. The
    remaining +3.5% between layer 2's caps-only answer and this file's caps-only
    answer is layer 2's forward-Euler double integration, which accumulates slope
    on the right-hand endpoint.

    THE BAND — built from named sensitivities, not from the spread
    stiffness inputs, source: fischer26m_lam as-built laminates
      cap EA   this file (A_cap x E_UD)        8.588 MN
      cap EA   as built (laminate Ex x t x w)   8.889 MN  (+3.5%)
      skin EA  this file (E_45 x t_skin)        9.000 MN/m of width
      skin EA  as built, chordwise RESTRAINED  13.451 MN/m  (+49%)
      skin EA  as built, chordwise FREE         5.036 MN/m  (-44%)
    A +-45 skin's spanwise modulus is BOUNDED, not single-valued, because
    nu_xy approaches 1: the two bounds above differ by 2.7x. A box skin
    is restrained at the caps and ribs and free between them, so no
    analysis closes it. That is the dominant term in the band and it is
    exactly what a first-article deflection measurement settles.

    PUBLISHED (model band, FIRST ARTICLE)     73.2 mm  62.3 to 89.0 mm  (-14.9% / +21.5%)
    RECURRING band about a calibrated model             +-8.3%, RSS of:
        cap modulus, +-5% material scatter                 3.30%
        cap cured ply thickness, +-10%                     6.83%
        skin cured ply thickness, +-10%                    3.28%
        FE discretisation, 80 vs 160 elements              0.03%
    R-FL-A11-1  the FIRST ARTICLE's measured tip deflection SHALL be used
                to fix the skin chordwise-restraint factor between the two
                bounds above. Until it is, the model band applies. After
                it, the recurring band is +-8.3% about the
                first article's own measured value.

    CONSEQUENCE FOR THE SPAR, stated and NOT taken:
      the wing uses 59% of its 5%-of-semi-span deflection allowance,
      because layer 2 sized the stiffness branch on a section that omits
      37% of the real EI, span-averaged through the deflection integral.
      stiffness branch on the caps-only section      90.4 mm^2  <- ADOPTED
      stiffness branch on THIS section               35.1 mm^2
      strength branch                               60.8 mm^2
      crippling floor                               75.0 mm^2
      -> largest wins: 75.0 mm^2, driven by CRIPPLING, -17% on the adopted cap.
      R-SD-STIFF-1  layer 2's stiffness criterion is evaluated on a
                    caps-only section and is therefore conservative by
                    1.60x. Re-sizing the cap is a DESIGN change
                    that moves lam's ply count, mfg's BOM and the mass
                    statement, so it is NOT taken here. OWNER: layer 2.

  12.2  D2 — ONE WING MASS
    boundary: wing box structure, both wings                kg
      lam, ply-by-ply from CLT                           6.890
      + fixed trailing edge lam does not model          +0.855
      = lam, corrected                                   7.745
      this file, smeared box                             7.685
      DISAGREEMENT after the correction                 -0.79%
    lam's SKIN_REGIONS table covers 0 to 75% of chord and adds the
    aileron skin outboard of y = 1.55 m. Inboard of that station the
    strip from 75% chord to the trailing edge is real structure that no
    region covers: 855 g. Before the correction the two methods
    were +11.5% apart; after it they are -0.8% apart, which is
    an order of magnitude inside the 12% bonding and paint
    allowance either method carries.
    ADOPTED, wing box               7.715 kg   (mean of two methods 0.8% apart)
    + aileron servos (pd)           0.222 kg
    + aileron balance lead (pd)     0.227 kg
    = WING STRUCTURE GROUP          8.165 kg   vs pd.WING_STRUCT_MASS 7.340
      layer 1 is light by          +0.825 kg   (+11.2%)

    WHY THIS DOES NOT MOVE THE SPAR. The inertia relief in sd.spanwise_loads()
    distributes the wing's own mass with the SAME Schrenk shape as the air load,
    so the running load is proportional to (m - m_wing) and the root bending
    moment sees nothing else. Add 825 g to the wing and the same 825 g arrives in
    MTOW, so (m - m_wing) is invariant: layer 2's root ultimate moment moves by
    -4.44e-16 relative, i.e. it does not move. The second-order effect is in the
    OTHER direction from the one that would worry anybody: the gust-limited load
    factor falls from 4.716 g to 4.674 g at the heavier mass (-0.89%), because
    gust response goes down with wing loading. Ignoring it is conservative and it
    is ignored.
    R-PD-WING-1  pd.WING_BOX_MASS shall carry the fixed trailing edge:
                 7.715 kg, not 6.890 kg. OWNER: lam (the region table)
                 and layer 1 (the statement). This file's modal model
                 already runs at 7.855 kg and does not move.

  12.3  B5 — THE AUTHORITATIVE FIRST WING BENDING FREQUENCY
    PUBLISHED   f1 = 11.47 Hz   tapered FE beam, 40 elements, bending-torsion
                     coupled, bottom-up mass 7.85 kg, aileron servo as a
                     consistent point mass
    BAND        10.56 to 12.63 Hz   (-8% / +10%), from the same
                     skin-restraint bound and cap scatter as 12.1
    with lam's as-built laminates at mid-bound: 11.65 Hz
    second bending 54.1 Hz, first torsion 116.0 Hz
    sys, uniform cantilever on ROOT EI     12.74 Hz  (+11.1%)
    sys holds the caps-only ROOT EI constant over the whole semi-span.
    That is one-sided and it is the dominant error: the first bending
    mode carries its motion OUTBOARD, where the real EI has fallen to
    10% of the root value. Its answer sits ABOVE the band this
    model reaches at its stiffest credible section (12.63 Hz), so it is not
    a difference of opinion inside a shared uncertainty — it is outside it.
    sys HAS ADOPTED this model's number: sys.F_WING_1 = 11.47 Hz, and its
    own closed form is retained as F_WING_1_BEAM. B5 is settled in the
    direction this section publishes; the band below is what sys and fcs
    still need and did not have.
    R-FCS-NOTCH-1  the structural notch shall be CENTRED on 11.47 Hz and its
                   -3 dB width shall cover 10.56 to 12.63 Hz until a GVT
                   replaces the band with a measurement.
    R-SYS-BW-1     the control-bandwidth separation shall be written
                   against 11.47 Hz: the 14.6 Hz loop
                   bandwidth sits 1.28x ABOVE the first wing
                   mode, not 1.15x, so the notch is
                   mandatory rather than optional.

====================================================================================
11. UPSTREAM FINDING — defects in layers 1-2 found by this analysis
====================================================================================
  Layers 1 and 2 are NOT edited (spec rule 8). Each finding below names
  the file, the line and the corrected number.

  FINDING 1 — fischer26m_sd.py:672-673, aeroelastic_report()
    `GJ = 0.62 * E_UD * spar['I'] * 0.35` is a BENDING inertia times two
    guessed factors. It is not a torsion constant and cannot be: I is
    2*A_cap*(h/2)^2, which knows nothing about the enclosed area of the
    cell, and the torsional stiffness of a two-cap spar with ONE web is
    essentially zero until skins close the box.
      layer 2 value  GJ =     6,454 N.m^2
      corrected      GJ =    47,170 N.m^2 (Bredt-Batho, root)   x7.3
    Line 673, `e_ac = 0.15 * MAC`, is likewise an assumed shear-centre
    offset. Solving the closed-cell shear flow gives 63 mm at the root
    against layer 2's 77 mm.
    CONSEQUENCE: V_divergence 459 m/s, not 133 m/s. Both pass, but layer 2's
    number is wrong by a factor of 3.4 and should not be quoted.

  FINDING 2 — fischer26m_pd.py MASS_ITEMS, structural mass
    STATUS: SUPERSEDED UPSTREAM, AND THE DELTA IS NOT ADDITIVE (B3c).
    This finding used to read: layer 1 budgets 9.85 kg for wing, fuselage
    and tail with nothing built up behind it, and building the wing from
    the box that produces the stiffness layer 2 relies on overruns it.
    Layer 1 no longer budgets: it carries lam's ply-built structure and
    this module's own control-surface balance lead. Re-stated against the
    weight statement in force:
    row                         bottom-up here  carried by pd   ratio
    wing structure                       7.855          7.340    1.07
    tail surfaces + booms                2.511          2.897    0.87
    TOTAL of these two rows             10.366         10.237    1.01
    RESIDUAL                            +0.128 kg
    Those two rows are not like-for-like, so decompose them. Layer 1's
    rows carry three things this module's boxes do not, and one thing
    this module's boxes carry twice:
    STRUCTURE ONLY, both sides              here        pd   ratio
      wing box, skins, ribs, ailerons      7.685     6.890    1.12
      tail surfaces + boom                 2.511     2.532    0.99
    THE TAIL IS SETTLED: this module's smeared box and lam's ply stack
    are two independent methods and they agree to 0.8%. Layer 1 takes
    lam's, and this module does not dispute it.
    THE WING DIFFERS BY +0.795 kg (+11.5%). That WAS recorded here as a
    MODELLING difference — a smeared box against a ply count — and left
    unadjudicated. Section 12.2 adjudicates it and the answer is not a
    modelling difference: 855 g of it is a chordwise REGION that lam's
    skin table does not cover — the fixed trailing edge inboard of the
    aileron. Add it and the two methods land 0.8% apart. Layer 1 is
    therefore light by +0.825 kg on this row, and it is a real mass,
    not a method. See R-PD-WING-1 — and see 12.2 for why it does NOT move
    the spar: the same mass enters MTOW and the relief together.
    THE 170 g OF AILERON SERVO in this module's box is the same
    hardware as pd.M_SERVO_AIL = 222 g. It sits inside the box HERE
    because the mode shape needs it there, and at the carry-through in
    layer 1 because the CG needs it there. Adding both is the double-count
    the cross-audit records against this module, and it is netted out above.
    WHAT IS NOT DOUBLE-COUNTED, AND IS THIS MODULE'S OWN: the control-
    surface mass balance. pd.M_BAL_AIL + M_BAL_ELEV + M_BAL_RUDD = 593 g
    at pd.BALANCE_HORN_ARM = 100 mm is carried BECAUSE this module
    made it a requirement, and it is carried exactly once.
    CONSEQUENCE FOR MTOW: none from this module. The 52.22 kg in force
    already contains everything above. This module continues to carry its
    own heavier smeared wing into its MODAL model, where a heavier wing is
    conservative for flutter, and that is a deliberate difference, not a
    disagreement about the weight statement.

  FINDING 3 — fischer26m_sd.py tip_deflection() / deflection()
    STATUS: HALF SUPERSEDED, HALF ADJUDICATED IN SECTION 12.
    This finding used to read: the two functions floored the cap area at
    0.25 and 0.15 of the root area, so the same spar met the deflection
    limit under one law and missed it under the other. Layer 2 bound both
    to one CAP_TAPER_FLOOR and they now agree:
      tip_deflection(A_cap)  125.0 mm
      deflection()           125.0 mm   (+0.00%)
    WHAT REMAINS is not a defect in layer 2's arithmetic, and section 12
    settles it rather than restating it. Neither function includes the
    skins or the rear web, which carry 23% and 3% of ROOT EI and a
    growing share outboard. The published prediction is 73.2 mm, so
    layer 2's stiffness sizing is conservative by 1.60x — and the FIRST
    function is not a prediction at all: spar_size() bisects until it
    returns the limit (-0.00% against it), so quoting it as evidence
    the design meets its limit is circular. See 12.1 and R-SD-STIFF-1.

  FINDING 4 — fischer26m_sd.py:161 vs :336, MIN_PLY redefined
    Line 161 sets MIN_PLY = MIN_PLY_WET = 0.30 mm with the comment
    'wet layup, not prepreg'. Line 336 then RE-BINDS the same global to
    0.25 mm, 'typical prepreg' — in a file whose material block says
    prepreg is ruled out by the operator's constraint. Because section 3
    executes after section 1, the prepreg value is the one every
    subsequent line uses.
      web rounded on 0.25 mm plies  1.20 mm  (as built)
      web rounded on 0.30 mm wet plies 1.20 mm  (correct)
      and the printed cap ply count, 12 plies of 0.25 mm, is really
      10 plies of 0.30 mm.
    Small in magnitude, but it is exactly the class of defect the
    package was built to eliminate: a number defined once and silently
    redefined 175 lines later.

  FINDING 5 — fischer26m_sd.py:690, aeroelastic_report() fatigue text
    'the catapult delivers one 4.7 g-class cycle per sortie into the same
    shoe fitting AND SPAR ROOT'. The catapult accelerates the aircraft
    ALONG the flight path. It is a longitudinal inertia case for the shoe,
    the backing frame and the fuselage; it is not wing-root BENDING. The
    wing's launch cycle is the exit rotation, and at 1.2 Vs the attainable
    load factor is 1.44 g, not 4.72 g. Section 10 counts it correctly.

  FINDING 6 — fischer26m_sd.py:604 control_report(), rigid wing
    The roll-rate and pb/2V figures assume a rigid wing. Section 8 of
    this file computes the aeroelastic effectiveness from the same GJ:
    98.6% retained at V_D. The correction is small — but it
    is a correction, and 'meets the 0.07 minimum' is quoted without it.

====================================================================================
SELF-CHECK
====================================================================================
    PASS  generalised eigensolver residual  1.3e-15
    PASS  complex eigensolver trace/det  |dtr| 4.4e-16, |ddet| 9.9e-16
    PASS  shear centre, symmetric box  0.375000 vs 0.375000
    PASS  static unbalance sign  S_theta 0.1527 kg, x_cg-x_ea +0.112 c
    PASS  modal orthogonality wrt M  max |phi_i M phi_j - delta| 2.6e-15
    PASS  modal orthogonality wrt K  3.0e-08
    PASS  bending-1 converges with element count  12->20 1.43e-03, 20->32 3.51e-04
    PASS  torsion-1 converged  20->32 1.20e-04
    PASS  C(k) -> 1 as k -> 0  C(1e-8) = 1.000000
    PASS  C(k) -> 0.5 as k -> inf  C(1e5) = 0.500000-0.000001j
    PASS  C(k) magnitude bounded
    PASS  Bessel J0(1) against published
    PASS  Bessel Y1(1) against published
    PASS  Jones approximation limits
    PASS  zero-speed limit: g -> 0 as V -> 0  V_max 0.520 m/s, |g|_max 0.0004
    PASS  k-method: (M+B)^-1 K == inverse of K^-1 (M+B)  2.0e-16
    PASS  V_flutter RISES with torsional stiffness  GJx0.6 247 < base 311 < GJx1.6 396 m/s
    PASS  V_flutter FALLS with an aft mass axis  cg-0.06c 367 > base 311 > cg+0.06c 276 m/s
    PASS  divergence q positive and scales with GJ  q(GJ) 129,307 Pa, q(GJ/2)/q(GJ) 0.5000
    PASS  Miner: zero stress does no damage
    PASS  Miner: S-N monotone decreasing
    PASS  metal S-N monotone decreasing
    PASS  wing mass build-up is positive and finite
    PASS  V_flutter FALLS as air density rises  2*rho_SL 251 < rho_SL 311 < rho_3km 348 m/s
    PASS  flutter q only weakly density-dependent  q(2rho)/q(rho) 1.302 (mass-ratio term)
    PASS  A11: the caps-only section is SOFTER than the closed box  120.8 > 75.5 mm
    PASS  A11: layer 2's sizing kernel returns its own limit by construction  125.00 vs 125.00 mm
    PASS  A11: the same FE on the same load reproduces layer 2's caps-only beam to within its integration scheme  -3.36%
    PASS  A11: the published band brackets the prediction  62.3 < 73.2 < 89.0 mm
    PASS  A11: the prediction is inside layer 2's deflection limit  softest credible 89.0 mm vs limit 125.0 mm
    PASS  A11: the FE is converged at the published element count  0.03% at 80 vs 160
    PASS  A11: zero load gives zero deflection  0.0e+00 m
    PASS  A11: the static solution is linear in the load factor  2.000000000x for 2x the load
    PASS  D2: the inertia relief is invariant to mass added to BOTH the wing and MTOW  -4.4e-16 relative
    PASS  D2: the two wing-mass methods agree once the missing region is added  -0.79%
    PASS  B5: the published band brackets the published frequency  10.56 < 11.47 < 12.63 Hz
    PASS  B5: a stiffer section gives a higher frequency and a smaller deflection
    37 checks passed.

====================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
====================================================================================
  * cap modulus scatter +-5% and cured ply thickness +-10% in the section 12 deflection band
      ASSUMED. MIL-HDBK-17 3F quotes 4-6% CV on E1 for controlled prepreg and
      more for wet layup, so the modulus figure is the optimistic end; the ply
      thickness figure is the dominant RECURRING build variable because EA is
      linear in it. Neither is measured: R-FL-A11-1 and the section 10 coupon
      programme are what replace them.
  * front spar at 15% chord, rear spar at 60%
      ASSUMED layout. Layers 1-2 define no spar positions. The front spar sets
      the elastic axis and the rear spar sets the torsion box; both drive
      section 4. Section 5 runs the elastic-axis sensitivity.
  * skin 2 plies of +-45 at 0.30 mm = 0.60 mm, rear web 0.60 mm
      ASSUMED minimum reliably wet-laid gauge, using layer 2's own MIN_PLY_WET.
      Layer 2 sizes ONE web and no skin, so the torsion box does not exist
      upstream. GJ scales with this; section 5 halves it as a sensitivity.
  * +-45 shear modulus G = E_UD/4 = 23.8 GPa
      Netting analysis (degenerate-matrix limit of classical lamination theory),
      not a handbook value. A real wet-laid +-45 laminate reaches 0.85-1.0 of
      it; the coupon programme in section 10 measures it, with a 15% acceptance
      band.
  * rib pitch 250 mm, rib solidity 0.55, bonding/paint allowance 12%
      ASSUMED. They enter the running mass and therefore the frequencies; a 10%
      mass error is a 5% frequency error and a ~5% flutter-speed error.
  * aileron servo 85 g at y/(b/2) = 0.81
      ASSUMED mass and station, inside this module's box, for the MODAL model.
      Layer 1 now has a servo line (pd.M_SERVO_AIL = 222 g installed, both
      sides) at the wing carry-through, sized by dyn from the hinge moment. The
      two are the same hardware counted for different purposes: this file needs
      a mass INSIDE the box to get the mode shape right, layer 1 needs it at its
      true station to get the CG right. Adding this file's box mass to layer 1's
      statement would count it twice, and section 11 FINDING 2 nets it out
      explicitly.
  * hinge-line rotational stiffness 229 N.m/rad
      ASSUMED for a metal-geared HV digital servo plus linkage. This is the
      single most uncertain number in section 6 and the scan there shows the
      flutter speed falling as sqrt(K). A build MEASURES it in the GVT.
  * hinge-moment derivatives Ch_alpha -0.55, Ch_beta -1.00
      Handbook 2-D plain-flap values (ESDU/Abbott class), valid for small
      deflections and attached flow, no tab, sealed gap.
  * Theodorsen T1-T14 control-surface aerodynamics NOT implemented
      Section 6 uses quasi-steady hinge moments with C(k) on the incidence term.
      That is a SCREENING model: it sizes the mass balance and shows the
      direction of the effect. It does not clear a surface.
  * boom 60 mm OD x 2.0 mm wall, E 55 GPa, G 12 GPa
      ASSUMED ENTIRELY. No boom exists in layers 1 or 2 — only a combined 'tail
      surfaces + booms' mass. The boom sets the tail modes, and section 7 shows
      the tail-roll frequency moving 12.8-21.1 Hz over a 1-3 mm wall. This is
      the largest single unknown in the whole aeroelastic model.
  * strip theory with no unsteady finite-span or tip correction
      Circulatory terms are scaled by a_3D/2pi = 0.762, which is the steady
      correction. The unsteady one (Reissner, Jones) differs; the error is
      second-order at AR 10 but it is an error.
  * clamped wing root (and a free-plunge variant)
      The wing-root joint's compliance is not modelled. Section 4 shows body
      freedom moves V_flutter <1%; a SOFT joint would move it much more, and
      only the GVT can settle it.
  * design service life 1,000 sorties
      ASSUMED. Nothing upstream states one. Every fatigue life and inspection
      interval in section 10 is proportional to it.
  * turbulence: sigma_w 0.7/2.1 m/s RMS, 10% of time moderate
      MIL-F-8785C low-altitude model for the intensities; the SPLIT between them
      is assumed. The composite damage sum scales roughly with sigma_w^(1/k) and
      is negligible at any plausible split.
  * manoeuvre spectrum 20/5/1 cycles per sortie at 1.5/2.0/2.5 g
      ASSUMED operational spectrum. No mission profile upstream defines one.
  * 7075-T6 Basquin constants sigma_f' 1466 MPa, b -0.143
      Published strain-life fit for 7075-T6; Goodman mean-stress correction. Kt
      2.5 for a bolted lug is a handbook estimate, not a computed concentration
      factor.
  * composite S-N: S/S_ult = 1 - 0.10 log10(N)
      The 'ten percent per decade' normalised law for compression-critical
      carbon/epoxy (MIL-HDBK-17/CMH-17-class data). It is a fit to a data cloud
      with a decade of scatter, applied here to a WET-LAID laminate for which
      the published data is thinner still.
  * composite life factor 13.56, metallic scatter factor 4
      AC 20-107B / Whitehead for the composite; standard safe-life practice for
      the metal. A load-enhancement-factor approach would substitute a smaller
      life factor and a higher test load.
  * composite inspection interval 200 flight hours
      ASSUMED, general-aviation composite practice. It is NOT derived from the
      damage sum, which is negligible; it is an impact-threat interval.

====================================================================================
WHAT THIS LAYER CLOSES, AND WHAT IT DOES NOT
====================================================================================
  CLOSED
    - wing flutter computed, all 4 load-outs, 2 altitudes, clamped and
      body-free: lowest V_flutter 300 m/s EAS vs the 44 m/s requirement
    - divergence and control reversal from a real GJ, not an estimate
    - control-surface mass balance and hinge stiffness, with numbers
    - a fatigue spectrum, a Miner sum, a safe life and an interval
  NOT CLOSED
    - GVT — no measured stiffness, mass distribution, joint
    -   compliance, free play or damping exists
    - the tail boom is invented in this file; its dimensions are the largest aeroelastic unknown
    - Theodorsen T-functions for control surfaces; section 6 is a screening model
    - flight flutter test to the build-up in section 9
    - wet-laid coupon data: every allowable used is a typical published figure
    - the wing and tail mass overruns in UPSTREAM FINDING 2 are flagged, not fixed
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
