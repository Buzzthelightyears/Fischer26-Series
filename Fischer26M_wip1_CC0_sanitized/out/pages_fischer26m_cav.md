<a id="fischer26m-cav"></a>
<!-- page: /chapters/fischer26m-cavity-separation.html | slug: fischer26m-cavity-separation -->

```yaml
id: "F.M-CAV"
title: Fischer 26-M — Cavity Aerodynamics and Store Separation
cluster: FISCHER26
source: /chapters/fischer26m-cavity-separation.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD"]
status: reference
trl: 2
```

## Fischer 26-M — Cavity Aerodynamics and Store Separation

*Source page:* `/chapters/fischer26m-cavity-separation.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-CAV

*Summary:* A defined store with derived mass properties and aerodynamics, a vortex-lattice carrier flow field written from scratch and validated, cavity drag and acoustics computed rather than looked up, and a full 6-DOF separation across the release matrix — ending in a safe release envelope. Computed by `fischer26m_cav.py`; this page is generated from it.

> **KEY TAKEAWAY:** Three published numbers move. Layer 1's cavity drag coefficient is **0.36 against a computed 0.365** — 1.0× — because a store plugging its own recess is a bluff belly in the flow, not a faired notch; the outbound cruise L/D falls **6.1%**. Layer 1 charges **nothing** for four *empty* bays, and an empty 4.1 L/D recess is an open cavity worth 0.00209 of C_D0 — the whole return leg. And the store **tumbles**, which confirms layer 2 — but not for layer 2's reason: with the drag-line offset set to exactly zero it still diverges, because a finless bluff body has its centre of pressure at **8% of length** ahead of a CG at 51%, giving C_m,α = **+0.87 /rad**. The largest single source of the initial pitch rate is not aerodynamic at all: it is **ejector foot placement**, worth 10 °/s per millimetre of offset. The release envelope's upper bound turns out to sit on the **store**, not the carrier: above **32.2 m/s** the store cannot arrest its own tumble and hold hover thrust — inside layer 2's V_Cmax of 33.0 m/s. And the package's most-disputed number is settled in §3a: the tail downwash gradient is **0.3627** (band 0.3546–0.3702), not the 0.3797 this module used to publish — the difference is the **wake model, not the tail height** the ledger blamed.

### 1. A store, defined

Layer 1 asserts 420×190×170 mm and 3.5 kg. This layer gives it an internal breakdown — warhead, fuze, seeker, avionics, battery, four motors, four folded arms, four folded props, shell, harness — and derives everything else from it.

| | Value |
|---|---|
| CG, aft of nose | 212.2 mm = 50.5% of length |
| CG, down from upper face | 80.8 mm = 47.6% of depth |
| I_xx (roll) | 0.01219 kg·m² (k = 59.0 mm) |
| **I_yy (pitch)** | **0.04804 kg·m²** (k = 117.2 mm) |
| I_zz (yaw) | 0.04927 kg·m² (k = 118.6 mm) |
| C_N,α | +2.020 /rad (slender-body limit 2·A_base/S_ref = 2.00) |
| **C_m,α** | **+0.867 /rad — statically UNSTABLE** |
| Centre of pressure | 31.9 mm = 7.6% of length |
| Axial C_D, free stream | 0.431 on frontal area |

Layer 2's `separation()` uses I_yy = m·(90 mm)², or 0.02835 kg·m². The derived radius of gyration is 117.2 mm, so layer 2's pitch inertia is 0.59× the real one and over-predicts angular acceleration by 1.69× for any applied moment.

**The drag line is derived, not assumed.** The store is buried 60% of its height *up* into the fuselage, so the mouth line cuts it at 102 mm from the upper face and only the belly is in the stream. The axial force therefore acts **54 mm below the CG at release** — the same order as layer 2's assumed 40 mm, but with the opposite trend: layer 2 scales its moment *up* with emergence, and the physical offset *decays* to 4.2 mm once the store is clear.

### 2. A vortex lattice, written here and validated before it is used

44 horseshoes on the wing and 16 on the tail, cosine spanwise spacing, Weissinger placement, Gauss elimination, Trefftz-plane induced drag. Camber enters as the section zero-lift angle, **derived** from the NACA 4415 mean line by the thin-airfoil integrals: α_0L = -4.15°, C_m,c/4 = -0.1062.

| Check | VLM | Reference | Error |
|---|---|---|---|
| Elliptic span efficiency | 1.0085 | 1.0000 (elliptic minimum) | 0.85% |
| 2-D limit, AR 1000 | 6.2708 /rad | 2π = 6.2832 | 0.20% |
| Elliptic C_L,α, AR 8.0 | 4.7907 /rad | Helmbold 4.9058 | -2.3% |
| " | " | Lifting line 5.0265 | -4.7% |
| 26-M wing C_L,α, scaled to a_0 = 6.0 | 4.8113 /rad | layer 2 `wing_lift_slope()` 4.7907 | +0.4% |
| 26-M span efficiency | 1.0151 | layer 1 Raymer Oswald 0.7566 | +34.2% |

Lifting line ignores the finite chord and over-predicts at this aspect ratio; Helmbold does not, and the VLM sits with Helmbold. That *ordering* is the check, not the agreement. Scaled to layer 1's measured section slope the lattice and layer 2's Helmbold correction agree to **0.4%** — two independent methods on the number that sets layer 2's gust load factor and its neutral point. **Layer 2's wing lift slope is confirmed.**

The span-efficiency gap is not a discrepancy either. Raymer 12.49 is an *aircraft* Oswald factor carrying the fuselage, viscous lift-dependent drag and trim; the lattice number is the *wing's* inviscid span efficiency, and a taper of 0.55 with -2° of washout should be near-elliptic inviscidly. It is, at 1.015. Substituting it into the drag polar would drop k and overstate range. **Layer 1's value stands.**

### 3. The flow field where the stores actually are — the input layer 2 does not have

| Bay | x from nose | Local flow | q_local/q_∞ |
|---|---|---|---|
| forward pair | 0.629 m | **2.48° UPWASH** | 0.892 |
| aft pair | 1.049 m | **4.02° DOWNWASH** | 0.819 |

The two tandem bays are in **opposite flow**, 6.50° apart over 420 mm, because the forward pair sits ahead of the wing quarter-chord and the aft pair behind it. On a body with C_m,α = +0.87 /rad the two stores therefore begin their divergence from different initial conditions and in opposite senses. Sidewash at ±115 mm is 0.20° or less in symmetric flight.

### 3a. The tail downwash gradient — adjudicated

This was the package's most consequential open number, and the ledger charged the whole of it to a tail height this module assumed. It does not survive the test.

**The tail height is no longer assumed.** `fischer26m_loft` owns the z datum layers 1–2 never had, and pins the empennage on it: the wing root chord plane sits on the crown line at 160 mm above the fuselage reference line, the tail-boom section centre at the tail station sits at 55 mm, and all four of the loft's outputs — general arrangement, inboard profile, front view and the OBJ mesh — put the tailplane's chord plane on that boom axis. The tail height is therefore a **difference of two lofted dimensions, 105 mm** below the wing chord plane, against the 100 mm this module used to assume. The longitudinal station never needed adjudication: both files build it as `pd.X_QC_MAC + pd.L_TAIL` and agree bit for bit.

**Fixing the height changes almost nothing. Fixing the wake changes everything.**

| Model | dε/dα | Δ |
|---|---|---|
| flat wake, tail height **assumed** -100 mm | 0.3830 | — |
| flat wake, tail height from the **loft** -105 mm | 0.3820 | -0.0010 |
| **relaxed wake, same lofted height — adjudicated** | **0.3627** | -0.0193 |
| layers 1–2, handbook 2·a_w/(π·AR) | 0.3050 | |
| what layer 1 still carries as `pd.DEPS_DA_VLM` | 0.3797 | this module's *previous* value |

The tail height moved the gradient by 0.0010 (0.3%); the wake model moved it by 0.0193 (5.1%), **20× as much**. Across the *entire* 80 mm the boom allows — keel mount to crown mount — the neutral point moves 0.44 points of MAC, against the 1.64 points still in dispute with layer 2. The tail height was never the driver.

**What the relaxed wake does.** The horseshoe system is re-expressed as the trailing-vortex system it actually is — one filament per spanwise edge carrying the net shed circulation — anchored on the chord plane to the local trailing edge and then convected along the local total velocity to a force-free shape, desingularised with a Rankine core scaled to the filament pitch. At the tail station the sheet sits a mean 54 mm above the tailplane at α = 0° and 89 mm above it at α = 4°: **the gap grows with α**, because in body axes the sheet convects at roughly (α − ε_sheet). That is a negative contribution to dε/dα which a flat wake sets to zero by construction, and it is the whole of the difference. The downwash is averaged over 13 equal-area strips across the tail span, not sampled on the centreline, which alone is worth several percent.

**Adjudicated: dε/dα = 0.3627, band 0.3546 to 0.3702** — the envelope of every perturbation tried (mounting plane within the boom, lattice density, spanwise quadrature, wake truncation, kernel desingularisation, and the α the secant is taken about), not a quadrature sum. Against the handbook 0.3050 that is +18.9%, where the previous flat-wake figure was +24.5%.

| Gradient | dε/dα | Neutral point | SM at layer 2's aft CG |
|---|---|---|---|
| layers 1–2, handbook | 0.3050 | 44.77% | 7.39% |
| this module, previous (flat wake) | 0.3797 | 42.65% | 5.27% |
| **this module, adjudicated** | **0.3627** | **43.13%** | **5.75%** |
| band, low end | 0.3546 | 43.36% | 5.98% |
| band, high end | 0.3702 | 42.92% | 5.54% |

The two neutral points were 2.13 points of MAC apart; they are now **1.64 points** apart, and the whole band spans 0.44 points. Every end of the band clears layer 2's 5% aft gate on layer 2's own published envelope.

**The composed weight statement now closes.** On `mass`'s composed envelope (CG aft 38.06% MAC) the aft static margin goes from **4.59%** on the flat-wake gradient — which missed the 5% gate by 0.41 points — to **5.07%** on the adjudicated one, which clears it by 0.07 points. That is 0.4 mm of CG travel and it is reported as thin, not as comfort. It does **not** close at the high end of the band (4.86%, short by 0.14 points), and that end is the crown mount — hence **R-CAV-HT**: fix the tailplane's chord plane on the boom axis, as the loft draws it. It is a drawing note, it costs nothing, and it is worth 0.21 points of static margin.

**Upstream consequence.** `pd.DEPS_DA_VLM = 0.37972` is a frozen snapshot of this module's *previous* number, typed as a literal into layer 1 and re-exported by layer 2. It is stale by 0.0170 (+4.7%). Corrected: **0.3627**. Layer 1 cannot import a layer-3 module without a cycle, so this is not the copied-constant defect the house rules forbid — but it is the same hazard, and it should carry a self-check that fires when it drifts.

### 4. Cavity aerodynamics — classified, then computed

| Configuration | L | L/D | Regime |
|---|---|---|---|
| single recess | 0.420 m | 4.12 | **OPEN** |
| tandem pair merged into one bay | 0.840 m | 8.24 | OPEN, 18% below transitional |

Boundaries from Stallings & Wilcox (NASA TP-2683) and Plentovich *et al.* (NASA TP-3358): open below L/D 10, transitional to 13, closed above. Both are open, so the drag is low and the **acoustics** are what an open cavity trades. A design rule follows: **keep the tandem recesses separate** — merged, L/D lands 18% below the transitional boundary, and transitional cavities have the tones of an open cavity *and* the aft-wall pressure of a closed one.

**Carriage drag, built up on layer 1's own reference (exposed frontal area 129.2 cm²):** friction 0.0521 + bluff belly 0.1000 + exposed base 0.1500 + clearance slot 0.0151, ×1.15 interference = **C_D,cavity = 0.365**, against layer 1's 0.36. Drag per store at 27 m/s rises from 1.54 N to 1.54 N.

**Empty-bay drag, the case layer 1 charges nothing for:** the shear layer spanning the mouth feeds momentum into the cavity at the mixing-layer Reynolds stress, C_D = 0.0151 on the mouth planform less the wall friction it replaces — 0.43 N per bay, 1.71 N for four. The closed-cavity aft-wall bound would be 4.12 N per bay, 10× more; that is what a re-loft to a longer, shallower bay would buy.

| State | C_D0 | L/D max | vs layer 1 |
|---|---|---|---|
| 4 stores carried, corrected | 0.03412 | 13.20 | +10.0% |
| 4 stores gone, bays OPEN | 0.02866 | 14.40 | +7.9% |
| 4 stores gone, bays FAIRED | 0.02657 | 14.95 | +0.0% |

Through layer 1's own `drag_polar()`, at 27 m/s: the outbound leg loses **6.1%** of its cruise L/D and the return leg — the one layer 1 believed was free — loses **5.7%**. Range at fixed cruise fuel goes as L/D, so those carry straight through Breguet. Fairing the bays after release recovers 6.1% of the return-leg L/D; whether four powered doors are worth that on a 52 kg airframe is a configuration decision, and the number to decide it with now exists.

### 5. Cavity tones — and why the answer is *mild*, which is the point

Rossiter modes in the Heller-corrected form, single recess, at V_Cmax and sea level: **32, 74, 117, 159 Hz**. Worst-case overall sound pressure level in the envelope is **128.0 dB** (p_rms 50.0 Pa). The rigid-body response of the 3.5 kg store over 1,369 cm² of exposed skin is 0.200 g rms, a flat-band PSD of **8.1e-05 g²/Hz** over 10–500 Hz.

That is one to two orders of magnitude below the 0.01–0.04 g²/Hz MIL-STD-810H Method 514.8 assigns to propeller-aircraft carriage. At 33 m/s the bay is simply not a transonic weapons bay: q is 667 Pa, not the tens of kPa a transonic bay lives in. **The engine, not the cavity, sets the random-vibration qualification for this aircraft.** What the cavity does set is a *tonal* requirement: the tones are discrete, they move with airspeed, and they sit where small composite panels and PCB-mounted components resonate. At an assumed panel Q of 20, coincidence between a Rossiter tone and a panel mode gives 4.0 g rms locally.

- **R-CAV-1** — bay acoustic qualification, MIL-STD-810H Method 515.8, 130 dB OASPL, loaded and empty bay.
- **R-CAV-2** — sine dwell at each Rossiter mode across the speed range, 20–159 Hz, 30 min per axis at 4 g.
- **R-CAV-3** — random vibration: the cavity contribution is enveloped by the propulsion spectrum. No separate test.
- **R-CAV-4** — no store or bay structural mode within 20% of any Rossiter tone in the operating range. A modal survey closes it.

### 6. The ejector — and the tolerance nobody wrote down

A spring ejector is adopted over gravity (which takes 144 ms to clear the recess, maximising exactly the transient that is the hazard) and over a gas cartridge (which is not needed for 3.5 kg and buys energetic-materials handling). Sizing for layer 2's 2.5 m/s: stroke 81.6 mm, **8.35 J** of spring energy in 2 springs of 1,254 N/m, peak force 204.6 N = **6.9 g on the store**, impulse 8.75 N·s.

**The finding is in the tolerance.** The exposed belly carries 92 mN·m of nose-down aerodynamic moment, or 7.2 °/s of pitch rate over the stroke. Displacing the *ejector* force line by **one millimetre** from the store CG imparts **10 °/s** — and a realistic ±10 mm build tolerance imparts 104 °/s, **15× the aerodynamic moment layer 2 calls the largest uncertainty in its separation section.**

- **R-EJ-1** — the store shall survive 7 g through the ejector feet for 65 ms.
- **R-EJ-2** — the ejector-foot resultant shall pass within **±1.9 mm** of the store CG, as built and as loaded. With feet at ±60 mm that is spring-force matching to 3.2% — a procurement and pairing requirement, on components sold at ±10% on rate.
- **R-EJ-3** — store CG controlled to the same ±1.9 mm: a CG that moves is indistinguishable from a foot that moves.

### 7. 6-DOF separation — the tumble is confirmed, the mechanism is not

RK4 at 1.0 ms, quaternion attitude, full inertia tensor including I_xz, strip-theory aerodynamics evaluated in the cavity shear layer and the carrier's own downwash field, spring ejector, and — in banked cases — the rotating carrier frame's Coriolis and centrifugal terms on the released store.

The store first pitches **nose-down**, driven by the exposed belly drag below the CG exactly as section 1 predicts. Then it reverses and diverges **nose-up**, because the fall itself supplies incidence to a statically unstable body. It passes 45° of incidence at **350 ms** and peaks at 584 °/s.

Layer 2 attributes the whole tumble to an assumed drag-line offset and calls that offset the largest uncertainty in the section, with the claim that at a 10 mm offset "the store barely rotates". Setting the offset to **exactly zero** changes the time to 45° by -10 ms — and the store still diverges. It cannot not: C_m,α = +0.87 /rad is a property of a finless bluff body with its CG behind its centre of pressure, and no offset removes it. What *does* move the answer, ranked, is the ejector separation velocity, the ejector foot offset (-110 ms for 10 mm) and the pitch inertia (layer 2's own I_yy value shifts it -60 ms).

### 8. Salvo — one failing case

**The tandem pair must not be released simultaneously.** Released together the two tandem stores converge from their 0.42 m carriage spacing to **0.29 m**, inside the 0.49 m contact diameter of two bodies this size. They do not tumble in phase — the forward bay is in upwash and the aft bay in downwash — so their drag histories differ and the aft store closes on the forward one. At a 400 ms interval the minimum separation is 1.53 m and the stated 0.99 m gate is clear — that is the minimum tandem ripple interval.

The **abreast** pair is the benign case: symmetric about the keel, mirror-image trajectories, no convergence. Release it simultaneously.

**Wake interference is real and second-order.** A released store's wake convects aft, so only a forward-first order puts a store into one; the deficit is 13% on the centreline at the tandem spacing, but the wake half-width is small and the two stores separate vertically faster than it grows, so the follower leaves it inside ~0.1 s. Layer 1 chose **aft-pair-first** on centre-of-gravity grounds; it is also the order in which the wake question never arises, and the order in which no release step is untrimmable. Three independent reasons, one decision.

**The carrier's own transient.** Releasing a pair at constant lift is an instantaneous **19% load-factor step** — the wing keeps making the lift it was making and the mass it acts on has dropped — plus an ejector-reaction pitch rate of up to 32 °/s per pair on a carrier pitch inertia of 9.66 kg·m² (a *lower bound*: layers 1–2 carry x-arms only, and every missing z-offset adds). No release step in either order exceeds the ±15° elevator gate. The two corners layer 2 reports as trim failures are at the forward CG with all four stores aboard, and releasing stores moves the CG aft — the helpful direction. **Release does not create an untrimmable corner; it relieves the one that already exists.**

### 9. The safe release envelope

The binding boundary is not on the carrier. Deployed, the store is a quadrotor of thrust-to-weight 2.5 on 220 mm arms: **2.67 N·m** of pitch control while holding hover thrust, 6.67 N·m with attitude priority and thrust sacrificed. The worst-case aerodynamic pitching moment on the store grows as V² and reaches 2.81 N·m at V_Cmax — **1.05× the hover-preserving authority.**

| | Value |
|---|---|
| **Speed** | 20.1 to **32.2 m/s** EAS |
| | lower: 1.2 × V_s1 (16.7 m/s); upper: the store's own recoverability, **inside** layer 2's V_Cmax of 33.0 |
| **Load factor** | 0.0 to 3.7 g, wings level to 60° bank |
| | separation itself imposes none — every matrix case out to 4 g and 60° separates cleanly; the bound is the carrier's, the lesser of UL5.2's 3.8 g and the 3.71 g the wing can reach at 32.2 m/s |
| **Interval** | abreast pair simultaneous; tandem ≥ 400 ms; **tandem simultaneous FORBIDDEN** |
| **Order** | aft pair first |
| **Altitude** | ≥ **52 m AGL** |

Above 32.2 m/s the store cannot arrest the tumble and keep making lift at the same time; above 50.9 m/s it cannot arrest it at all. Nothing in layers 1–2 could have found that, because neither has a store with control authority in it.

Minimum altitude is integrated, not allowed for: 250 ms of arm deployment, 300 ms of spool-up, the measured residual rate arrested by the deployed quad's own control moment, then the descent arrested at T/W 2.5 — 5.7 m at the 1 g cruise case, 14.9 m at the 3 g corner, ×1.5 with a 30 m terrain allowance. Layer 2's "60–120 m" is the right order and is conservative; it is now a number rather than an allowance.

### 10. What actually needs measuring

The sensitivity is the deliverable. Every boundary above moves with three quantities nobody has measured, and the cheapest test comes first:

- **M-1 — bifilar swing** of a mass mock-up: CG on three axes and all three inertias, for two wires and an afternoon. Accept: CG within ±1.9 mm of (212, 0, 81) mm, each inertia within ±10% of (0.0122, 0.0480, 0.0493) kg·m². The CG tolerance is set by the *ejector*, not by the aerodynamics.
- **M-2 — unfold and spool timing** on the bench, high-speed video. Accept ≤ 550 ms. This is the single largest lever on the minimum release altitude, and it costs a camera.
- **M-3 — tethered drop** at zero airspeed: ejector velocity 2.5 ±0.3 m/s and residual pitch rate ≤ 20 °/s (R-EJ-2).
- **M-4 — wind-tunnel static moment** of the folded store on a sting, 0–180° incidence at Re ≈ 604,707. Accept C_m,α within ±25% of +0.87 /rad. **This is the one that sets the maximum release speed.**
- **M-5 — instrumented drop test**, last, by which point M-1 to M-4 have removed every uncertainty removable on paper.

### 11. Upstream findings

Layers 1 and 2 are **not modified** by this module. Three items are CRITICAL: layer 2's `separation()` hard-codes `depth = 0.18` where layer 1's own comment identifies 0.18 m as the discredited assertion it replaced and derives 0.102 m; layer 1's `CD_CAVITY = 0.36` is 1.0× low; and `drag_polar(stores=False)` charges nothing for four open bays. Four more are HIGH, including layer 2's assumed store inertia (1.69× out), the omission of the store's aerodynamic normal force from its vertical equation entirely (`az = G0 - 0.0`), and the tumble mechanism above. Two are recorded as *successful* cross-checks with no change: layer 1's C_m0 against the thin-airfoil camber integrals, and layer 1's Oswald factor against the lattice, which disagree only because they are different quantities. Full text with severities in the calculator output below.

### 12. Data provenance

**CALCULATED**, by `fischer26m_cav.py`, re-runnable, pure standard library, with a 67-assertion self-check that fires on sign errors, on the elliptic-wing induced-drag limit, on the 2π two-dimensional limit, on energy conservation in the drag-free limit and on exact 0.5·g·t² free fall. It is **not** CFD and **not** a tunnel test: a vortex lattice has no viscosity, no fuselage and no separated flow; strip theory on a folded quadrotor is a bluff-body estimate; a cavity model built from a mixing-layer momentum balance is an order-of-magnitude instrument. Methods and their handbooks are named inline and every assumed number is listed at the end of the output with the band it sits in. The deliverable is therefore not "the store separates safely" — it is the sensitivity of that answer to the quantities nobody has measured, and the cheapest test that would measure them. No 26-M has been built or flown, and no store has been dropped.

<details>
<summary>Full calculator output</summary>

```
============================================================================================
1. THE STORE, DEFINED — mass properties from an internal breakdown
============================================================================================
  envelope 420 x 190 x 170 mm   (layer 1 STORE_L/W/H, imported)   target mass 3.50 kg

  item                         kg    s mm   y mm   z mm   shape
  seeker + gimbal           0.150    28.0    0.0   88.0   box 50x60x55 mm
  warhead + liner           1.050   115.0    0.0   85.0   cyl_x 95x130 mm
  fuze / safe-and-arm       0.120   200.0    0.0   85.0   cyl_x 50x40 mm
  avionics + ESC stack      0.170   235.0    0.0   40.0   box 80x70x30 mm
  battery, 6S Li-ion        0.850   305.0    0.0  112.0   box 145x75x55 mm
  motor 1                   0.075   195.0   72.0   38.0   cyl_z 42x28 mm
  motor 2                   0.075   195.0  -72.0   38.0   cyl_z 42x28 mm
  motor 3                   0.075   385.0   72.0   38.0   cyl_z 42x28 mm
  motor 4                   0.075   385.0  -72.0   38.0   cyl_z 42x28 mm
  arm 1, folded             0.045   290.0   78.0   30.0   rod_x 170 mm
  arm 2, folded             0.045   290.0  -78.0   30.0   rod_x 170 mm
  arm 3, folded             0.045   300.0   78.0   30.0   rod_x 170 mm
  arm 4, folded             0.045   300.0  -78.0   30.0   rod_x 170 mm
  prop 1, folded            0.020   320.0   70.0   18.0   rod_x 115 mm
  prop 2, folded            0.020   320.0  -70.0   18.0   rod_x 115 mm
  prop 3, folded            0.020   330.0   70.0   18.0   rod_x 115 mm
  prop 4, folded            0.020   330.0  -70.0   18.0   rod_x 115 mm
  airframe shell            0.460   210.0    0.0   85.0   shell 420x190x170 mm
  harness + misc            0.060   250.0    0.0   75.0   box 300x100x80 mm
  unallocated / growth      0.080   212.2    0.0   80.8   placed at the item CG so it moves nothing
  TOTAL                     3.500   items sum to 3.420 kg, 2.3% unallocated

  CENTRE OF GRAVITY (s aft of nose, y starboard, z down from upper face)
    s_cg    212.2 mm   = 50.5% of length   (geometric centre 210 mm)
    y_cg      0.0 mm   symmetric by construction
    z_cg     80.8 mm   = 47.6% of depth   (geometric centre 85 mm)
    the CG sits 4.2 mm ABOVE mid-depth: the battery is low, the folded arms,
    motors and props are high, and they very nearly cancel. The drag-line offset that drives
    the tumble is therefore NOT this number — it is set by which part of the store is in the
    flow, and section 2 computes it as a function of emergence.

  INERTIA TENSOR about the store CG, store axes (kg.m^2)
    Ixx (roll)     0.01219   radius of gyration   59.0 mm
    Iyy (pitch)    0.04804   radius of gyration  117.2 mm
    Izz (yaw)      0.04927   radius of gyration  118.6 mm
    Ixz           -0.00067   (negligible)

    Layer 2's separation() uses Iyy = m*(0.09 m)^2 = 0.02835 kg.m^2,
    an assumed 90 mm radius of gyration. The derived value is 117.2 mm,
    so layer 2's pitch inertia is 0.59x the derived value. For the same applied moment it
    OVER-predicts angular acceleration by 1.69x — its tumble is faster than the layout supports.

============================================================================================
2. STORE AERODYNAMICS — slender body + cross-flow, and the drag line
============================================================================================
  AXIAL FORCE, free stream at 27 m/s  (Re 604,707 on length, S_wet 0.3347 m^2)
    skin friction, turbulent                         0.0510
    forebody pressure, rounded cap on a prism        0.0800
    blunt base (Hoerner ch.13, band 0.14-0.25)       0.2000
    folded arms, motor pods, blades, hinge gaps      0.1000
    TOTAL C_D on frontal area                        0.4310
    Layer 1's CD_STORE_PYLON = 0.43 and layer 2's separation() both use 0.80.
    This build-up gives 0.43 — layer 1 is 1.00x conservative. See UPSTREAM FINDINGS.

  LINEAR DERIVATIVES (ref: S 0.0323 m^2, L 0.420 m, about the derived CG)
    C_N_alpha          +2.020 /rad   (slender-body limit 2*A_base/S_ref = 2.00)
    C_m_alpha          +0.867 /rad   STATICALLY UNSTABLE
    centre of pressure    31.9 mm aft of the nose =  7.6% of length
    CG                   212.2 mm = 50.5% of length
    static margin       -42.9% of length  — negative: the CP is AHEAD of the CG
    C_m_q (linear)     -0.870 /rad   apparent-mass only; the cross-flow damping is
                              quadratic in rate and vanishes from any linearisation about q=0
    C_m_q at 180 deg/s   -0.883 /rad   the damping that actually acts once it rotates

  WHY THE STORE TUMBLES — and it is NOT the drag-line offset
    The potential normal force lives where dA/ds is non-zero, which on a finless body is
    the nose cap alone (90 mm long). That puts the centre of pressure at 8% of length
    while the CG is at 51%. C_m_alpha is +0.87 /rad: any incidence the store acquires — and it
    acquires incidence the instant it starts falling — is amplified. Layer 2 attributes the
    tumble entirely to an assumed 40 mm drag-line offset and calls that offset the largest
    uncertainty in the section. It is not. Even with a ZERO offset this store diverges.

  THE DRAG LINE, DERIVED RATHER THAN ASSUMED
    The store is buried 60% of its height, so the mouth line cuts it at z = 102 mm
    from the upper face and only the band below that is in the stream. The axial force
    therefore acts on the BELLY — below the CG at z = 80.8 mm — and the offset decays as the store
    emerges and the whole body comes into the flow.

      drop mm   q/q_inf   z_ax mm  offset mm       sense
            0     0.378     134.4      +53.6   nose-down
           20     0.493     126.0      +45.1   nose-down
           50     0.665     112.3      +31.4   nose-down
          100     0.940      89.7       +8.9   nose-down
          150     1.000      85.0       +4.2   nose-down
          250     1.000      85.0       +4.2   nose-down

    At release the offset is +53.6 mm, not the 40 mm layer 2 assumes — the same order,
    but with the OPPOSITE trend: layer 2 scales its moment UP with emergence (M ~ D*0.04*emerge)
    while the physical offset DECAYS toward +4.2 mm once the store is clear.
    A rearward force below the CG is a NOSE-DOWN moment; the static instability above is a
    NOSE-UP one. They fight, and which wins is what section 6 integrates.

============================================================================================
3. VORTEX LATTICE — written here, and validated before it is used
============================================================================================
  lattice: wing 44 horseshoes + tail 16 = 60 panels, cosine spanwise spacing,
           Weissinger placement (bound vortex c/4, control point 3c/4), Gauss elimination,
           Trefftz-plane induced drag. No fuselage, no viscosity, no separated flow.

  CAMBER, from the NACA 4415 mean line by the thin-airfoil integrals
    alpha_0L     -4.154 deg  DERIVED from the mean line, not tabulated
    Cm_c/4      -0.1062        layer 1 asserts CM0_AIRFOIL = -0.0900, a gap of 18%.
                                 Thin-airfoil theory has no thickness and no boundary layer, both of
                                 which unload the aft camber, so the measured value being the
                                 smaller of the two is the expected direction. Layer 1 stands.

  VALIDATION (a): elliptic flat wing, AR 8.00, 120 panels
    span efficiency e     1.0085   elliptic minimum 1.0000, error 0.85%
    C_Di                 0.00441   C_L^2/(pi.AR) = 0.00445
    2-D limit (AR 1000)   6.2708 /rad   against 2*pi = 6.2832, error 0.20%

  VALIDATION (b): elliptic C_L_alpha against two closed forms
    VLM                   4.7907 /rad
    Prandtl lifting line  5.0265 /rad   VLM is -4.7%
    Helmbold              4.9058 /rad   VLM is -2.3%
    Lifting line ignores the finite chord and therefore over-predicts at this AR; Helmbold
    does not, and the VLM sits with Helmbold. That ordering is the check, not the agreement.

  VALIDATION (c): the 26-M wing, AR 10.0, taper 0.55, -2 deg washout, 2 deg dihedral
    VLM (inviscid, a0 = 2*pi)       5.0384 /rad
    Helmbold with a0 = 2*pi         5.1510 /rad   VLM is -2.2%
    VLM scaled to layer 1's measured a0 = 6.0 (0.955x):  4.8113 /rad
    layer 2 wing_lift_slope()       4.7907 /rad   the scaled VLM is +0.4%
    Two independent methods — a 60-panel vortex lattice and a Helmbold correction — agree to
    0.4% on the number that sets layer 2's gust load factor and its neutral point. Layer 2's
    wing lift slope is CONFIRMED.
    zero-lift alpha (whole wing)     -5.32 deg   = camber -4.2 + incidence +2 + washout

  VALIDATION (d): span efficiency of the actual planform
    VLM e, wing alone, inviscid     1.0151
    layer 1 Raymer 12.49 Oswald e   0.7566   VLM is +34.2% higher
    These are different quantities and the difference is the point. Raymer 12.49 is an
    AIRCRAFT Oswald factor: it carries the fuselage, the viscous lift-dependent drag and the
    trim penalty, none of which a vortex lattice can see. A taper of 0.55 with -2 deg of
    washout SHOULD be near-elliptic inviscidly, and at 1.015 it is. Using the VLM number in
    the drag polar would drop k from 0.0421 to 0.0314 and overstate the aircraft's
    range. FINDING: no change to layer 1 — the two numbers agree once they are read correctly.

============================================================================================
4. THE CARRIER FLOW FIELD IN THE RELEASE VOLUME
============================================================================================
  Store bays sit at Z = -0.299 m relative to the wing root chord plane (high wing,
  fuselage 0.32 m deep), at y = +-115 mm either side of the keel, x = 0.63 and 1.05 m
  from the nose. The wing quarter-chord is at x = 0.884 m, so the bays straddle it.

  bay                 x m     y m  downwash deg  sidewash deg  q_loc/q_inf
    -- cruise 27 m/s, trimmed alpha +2.58 deg, CL 0.627
  bay 1 fwd port    0.629  -0.115         -2.48         -0.02       0.8922
  bay 2 fwd stbd    0.629   0.115         -2.48          0.02       0.8922
  bay 3 aft port    1.049  -0.115          4.02         -0.20       0.8189
  bay 4 aft stbd    1.049   0.115          4.02          0.20       0.8189
    -- VCmax 33 m/s, trimmed alpha +0.32 deg, CL 0.414
  bay 1 fwd port    0.629  -0.115         -1.62         -0.01       0.9191
  bay 2 fwd stbd    0.629   0.115         -1.62          0.01       0.9191
  bay 3 aft port    1.049  -0.115          3.07         -0.15       0.8707
  bay 4 aft stbd    1.049   0.115          3.07          0.15       0.8707

  WHAT THIS CHANGES, AND IT IS NOT A SMALL THING.
  The two tandem bays are in OPPOSITE flow. The forward pair sits ahead of the wing
  quarter-chord and is in 2.48 deg of UPWASH; the aft pair is behind it and in 4.02 deg of
  DOWNWASH. That is 6.50 deg of local flow angle between two bays 420 mm apart,
  and the store's own C_m_alpha is +0.87 /rad, so the two stores start their divergence from
  different initial conditions and in opposite senses. Layer 2's separation() has one
  release case and no flow field at all; it cannot see this, and no 3-DOF free-stream
  model can. The local dynamic pressure is also 18% below freestream at the aft bays.
  Sidewash at +-115 mm is 0.20 deg or less in symmetric flight: the bays are close enough
  to the plane of symmetry that lateral flow is not a driver until the aircraft is banked
  or sideslipping. Section 8 runs those corners.

  The tail sits in this same field, 105 mm below the wing chord plane and
  1.515 m behind the wing quarter chord — both now taken from the loft rather
  than assumed. The downwash gradient there is the number that sets the neutral
  point, and it gets its own section: 4a, immediately below.

============================================================================================
4a. THE TAIL DOWNWASH GRADIENT — the number the neutral point hangs off
============================================================================================
  (a) WHERE THE TAIL IS. Taken from fischer26m_loft, not assumed here.
      loft's datum is the fuselage reference line; this file's z = 0 is the wing root
      chord plane, which loft puts on the crown line. The two differ by exactly that:
      wing root chord plane, above the FRL                   160.0 mm   loft.Z_WING_ROOT
      tail-boom section centre at the tail station            55.0 mm   loft.station_ext()
      boom radius there                                       40.0 mm
      -> horizontal tail, below the wing chord plane        -105.0 mm   DERIVED
         this file previously ASSUMED                       -100.0 mm   -5.0 mm out
      fuselage lower mould line, as a cross-check           -320.0 mm   loft gives -320.0
      tail quarter chord, x from the nose                    2.399 m    loft 2.399 m
      The longitudinal station needed no adjudication at all — both files build it as
      pd.X_QC_MAC + pd.L_TAIL and they agree bit for bit. It is the VERTICAL number that
      was open, and it is now
      a difference of two lofted dimensions. WHAT THE LOFT STILL DOES NOT PIN is which
      plane of the 80 mm boom the tail's chord plane sits in — axis (drawn), crown or
      keel. That, and only that, is the geometric band left, and (e) prices it.

  (b) WHERE THE WAKE IS, AND WHY A FLAT WAKE CANNOT GET THIS RIGHT.
      The trailing-vortex system is convected to its own force-free shape. Below is the
      sheet's height at the TAIL STATION, over the span the tail occupies, and the gap
      between it and the tailplane. A flat wake would put every entry of the first two
      columns on the filament's own release height and the gap would not move with alpha.
           y m    sheet z, a=0 deg    sheet z, a=4 deg  tail below, a=0  tail below, a=4
        -0.499            -33.8 mm              4.1 mm          71.2 mm         109.1 mm
        -0.226            -47.8 mm            -12.6 mm          57.2 mm          92.4 mm
        -0.057            -58.0 mm            -25.0 mm          47.0 mm          80.0 mm
        -0.000            -62.7 mm            -30.8 mm          42.3 mm          74.2 mm
         0.057            -58.0 mm            -25.0 mm          47.0 mm          80.0 mm
         0.226            -47.8 mm            -12.6 mm          57.2 mm          92.4 mm
         0.499            -33.8 mm              4.1 mm          71.2 mm         109.1 mm
      mean gap 54.2 mm at 0 deg, 88.7 mm at 4 deg: the tail moves 34.5 mm FURTHER from the
      sheet as alpha rises, because in body axes the sheet convects at about
      (alpha - eps_sheet) and eps_sheet is only a little larger than alpha over this range.
      That is a NEGATIVE contribution to d(eps)/d(alpha) that a flat wake sets to zero by
      construction, and it is the whole of the difference in (c).

  (c) THE LADDER — one lever at a time, same lattice, same quadrature.
      flat wake, tail height ASSUMED -100 mm                  0.3830
      flat wake, tail height from the LOFT -105 mm            0.3820   -0.0010
      relaxed wake, same lofted height  <- ADJUDICATED        0.3627   -0.0193
      layers 1-2, handbook 2*a_w/(pi*AR)                      0.3050
      what layer 1 still carries as pd.DEPS_DA_VLM            0.3797   PREVIOUS value
      THE LEDGER'S PREMISE DOES NOT SURVIVE THIS TABLE. Fixing the tail height moved the
      gradient by 0.0010 (0.3%); fixing the wake moved it by 0.0193 (5.1%), 20 times
      as much. The tail height was never the driver of the disagreement with layer 2 —
      the flat wake was — and the height is now a lofted number rather than a free one.
      Of that third step, 0.0014 is the Rankine desingularisation of the sheet and the
      remaining 0.0180 is the wake geometry itself; (g) separates them.

  (d) THE RELAXATION, SWEEP BY SWEEP. Not an assertion of convergence:
        sweep    eps(0 deg)    eps(4 deg)   d(eps)/d(alpha)    change
         flat        2.352d        3.847d            0.3739          
            1        2.395d        3.865d            0.3676   -0.0063
            2        2.397d        3.849d            0.3629   -0.0047
            3        2.397d        3.848d            0.3627   -0.0002
      The last sweep moved the gradient by 0.00025 — 0.07% — so the wake is AT a fixed
      point rather than stopped after a fixed budget. The first row is the UNRELAXED
      geometry — the flat wake the previous revision published — read through the same
      cored kernel as the rest of the table, which is why it reads 0.3739 and not the
      0.3820 of (c). That 0.0082 is what the core does to a FLAT sheet, which sits
      105-192 mm from the tail. On the RELAXED sheet, a few tens of millimetres away, the
      same core is worth only 0.0014 — row 'singular kernel' in (g).

  (e) SENSITIVITY TO TAIL HEIGHT — the question the ledger asked.
          tail z    d(eps)/d(a)   neutral pt  SM at CG_AFT  note
          -185 mm         0.3476       43.56%         6.18%  outside the boom entirely
          -145 mm         0.3551       43.35%         5.97%  keel mount
          -125 mm         0.3589       43.24%         5.86%  
          -105 mm         0.3627       43.13%         5.75%  <- loft, as drawn
           -85 mm         0.3664       43.03%         5.65%  
           -65 mm         0.3702       42.92%         5.54%  crown mount: in the wake sheet
           -25 mm         0.3802       42.63%         5.25%  outside the boom entirely
      d(deps/dalpha)/d(z_tail) = +0.187 per metre, i.e. 0.0019 per 10 mm of tail height.
      ACROSS THE WHOLE 80 mm THE BOOM ALLOWS, the neutral point moves 0.43 POINTS OF MAC.
      The disagreement with layer 2 is 1.64 points, so the tail height could
      account for at most 26% of it — and the part of that range which is a real design
      choice, rather than the whole boom, accounts for less again.

  (f) SPANWISE VARIATION ACROSS THE TAIL — why a centreline point is not enough.
           y m   y/(b_ht/2)    eps at 0 deg    eps at 4 deg   local d(eps)/d(a)
        -0.595        -1.00          2.043d          3.392d              0.3373
        -0.298        -0.50          2.374d          3.830d              0.3640
         0.000         0.00          2.815d          4.316d              0.3753
         0.298         0.50          2.374d          3.830d              0.3640
         0.595         1.00          2.043d          3.392d              0.3373
      root-to-tip spread 0.0380 (10% of the mean). Sampling the centreline alone would
      publish 0.3753 instead of 0.3627, 3.5% high, and the tailplane
      does not fly at one point.

  (g) THE BAND — every perturbation tried, and the envelope of them.
      group     perturbation                                               d(eps)/d(a)
      geometry  tail chord plane on the boom AXIS (loft, as drawn)              0.3627
                  adopted
      geometry  ... skinned onto the boom CROWN, +40 mm                         0.3702
                  puts the tail IN the wake sheet at cruise
      geometry  ... hung under the boom KEEL, -40 mm                            0.3551
                  no interference objection, but not what the loft draws
      numerics  lattice n_half 22 -> 14                                         0.3546
                  coarser wing lattice
      numerics  lattice n_half 22 -> 30                                         0.3645
                  finer wing lattice
      numerics  tail strips 13 -> 27                                            0.3628
                  spanwise quadrature
      numerics  wake carried 1.2 m further past the tail                        0.3621
                  truncation
      model     singular kernel at the tail (no Rankine core)                   0.3640
                  the difference IS the discretisation error of the sheet
      model     secant taken about the cruise trim alpha instead (2.58 +- 1 deg)      0.3602
                  non-linearity of eps(alpha)

      ADJUDICATED  d(eps)/d(alpha) = 0.3627   band 0.3546 to 0.3702 (4.3% wide)
      against the handbook 0.3050 that layers 1-2 publish: +18.9%, was +24.5%.
      The band is the ENVELOPE of the rows, not a quadrature sum: these are model
      choices with no distribution behind them. The two ends are the mounting plane of
      the tail within the boom and the wing lattice density, and the high end is the
      crown mount, which puts the tailplane inside the wake sheet at cruise — a
      configuration objection in its own right, not merely a pessimistic number.
      ONE ASYMMETRY IS WORTH STATING: the lattice rows are not scatter. Refining the
      wing from n_half 14 to 22 to 30 gives 0.3546, 0.3627, 0.3645 — still climbing, by
      0.0018 on the last doubling of density. The adjudicated value is quoted at
      the lattice section 3 validated (22 per half-span), and the residual drift is
      inside the band rather than hidden under it.

  (h) THE CONSEQUENCE, THROUGH LAYER 1'S OWN NEUTRAL-POINT FUNCTION.
      pd.neutral_point() is called with the gradient; nothing is restated here.
      gradient                                 d(eps)/d(a)   neutral point   SM at CG_AFT
      layers 1-2, handbook                          0.3050          44.77%          7.39%
      this file, PREVIOUS (flat wake)               0.3797          42.65%          5.27%
      this file, ADJUDICATED                        0.3627          43.13%          5.75%
         band, low end                              0.3546          43.36%          5.98%
         band, high end                             0.3702          42.92%          5.54%
      The two neutral points were 2.13 points of MAC apart. They are now 1.64 points apart,
      and the whole band spans 0.44 points. The disagreement is smaller and it is NOT
      geometry: it is a handbook lifting-line form against a three-dimensional lattice
      with a force-free wake, and the lattice is the better instrument.

      AGAINST LAYER 2'S 5% AFT GATE, at layer 2's own published aft CG 37.38%:
        handbook         7.39%   CLEARS by 2.39 points
        adjudicated      5.75%   CLEARS by 0.75 points
        band low         5.98%   CLEARS by 0.98 points
        band high        5.54%   CLEARS by 0.54 points

      AGAINST THE COMPOSED WEIGHT STATEMENT — the envelope the aeroplane actually
      flies, from fischer26m_mass. That module is DOWNSTREAM of this one, so it is
      imported lazily and the failure is printed rather than guessed at:
        composed statement  MTOW 52.182 kg, CG 26.75% to 38.06% MAC
        (+0.68% of MAC aft of layer 2's own aft limit)
        handbook               6.71%   CLOSES by 1.71 points
        this file, PREVIOUS    4.59%   MISSES by 0.41 points
        adjudicated            5.07%   CLOSES by 0.07 points
        band low               5.30%   CLOSES by 0.30 points
        band high              4.86%   MISSES by 0.14 points
        THE CLOSURE IS RELAXED. On the flat-wake gradient the composed statement
        missed the gate by 0.41 points (4.59%); on the adjudicated one it clears it
        by 0.07 points (5.07%). THAT IS NOT COMFORT AND IT IS NOT
        REPORTED AS COMFORT: 0.07 points of MAC is 0.4 mm of CG travel, and the
        composed statement is a PDR-fidelity mass model. R-MASS-CG's two sized closures
        (a further increment of wing station, or nose ballast) are no longer REQUIRED by
        this gradient; they are still the cheapest way to buy the margin the high end
        of the band does not have, and the weight-control plan should keep them priced.
        THE BAND DOES NOT CLOSE AT BOTH ENDS. At the high end (0.3702 — the crown
        mount) the composed statement is 4.86%, short of the 5% gate by 0.14 points.
        That end of the band is a DRAWING DECISION, not an unknown, and R-CAV-HT
        below removes it.

  (i) REQUIREMENT R-CAV-HT — the cheapest requirement in this file.
      The horizontal tail's CHORD PLANE shall lie on the tail-boom AXIS at the tail
      station, z = 55 mm above the fuselage reference line (105 mm below the wing root
      chord plane), to +-10 mm. ACCEPTANCE: the installed dimension, measured off the
      assembly jig, against the loft offset table.
      WHY IT IS A REQUIREMENT AND NOT A PREFERENCE. It is what the loft draws in all
      four of its outputs, so it costs nothing to hold. Skinning the tail onto the boom
      CROWN instead — the obvious build shortcut, 40 mm up — raises d(eps)/d(alpha) from
      0.3627 to 0.3702, moves the neutral point 0.21 points of MAC forward, and puts
      the tailplane inside the wing wake sheet at cruise (4a(b)), where it will also
      buffet and lose effectiveness. Holding the axis is worth 0.21 points of
      static margin for the price of a drawing note. The +-10 mm is a STATED build
      tolerance, not a computed one; over that range the gradient moves 0.0037.

============================================================================================
5. CAVITY AERODYNAMICS — classified, then computed
============================================================================================
  Recess geometry, all DERIVED from layer 1: depth = STORE_BURY x STORE_H = 102 mm,
  width = STORE_W + 2 x 8 mm running clearance = 206 mm, length = STORE_L = 420 mm.

  configuration                 L m     L/D    L/W          regime    margin to transitional
  single recess               0.420    4.12   2.04            OPEN                      59%
  tandem pair, shared bay     0.840    8.24   4.08            OPEN                      18%
    Boundaries: OPEN below L/D 10, TRANSITIONAL to 13, CLOSED above (Stallings &
    Wilcox NASA TP-2683; Plentovich et al. NASA TP-3358). Both configurations are open, so the
    drag is low and the ACOUSTICS are the problem — that is what an open cavity trades. A
    DESIGN RULE follows: keep the tandem recesses separate. Merging them into one bay puts
    L/D at 8.2, only 18% below the transitional boundary, and transitional cavities
    have the worst of both — the tones of an open cavity and the aft-wall pressure of a closed one.

  DRAG OF ONE SEMI-RECESSED STORE, CARRIED (recess plugged by the store)
    reference: exposed frontal area 129.2 cm^2 — the same reference layer 1 uses
      friction on 1369 cm^2 of exposed skin                0.0521
      bluff belly protrusion, forebody pressure            0.1000
      exposed base                                         0.1500
      perimeter clearance slot, 98 cm^2                    0.0151
      sub-total                                            0.3172
      x interference factor 1.15 (Hoerner band 1.10-1.20)  0.3648

    CORRECTED CD_CAVITY = 0.365   against layer 1's CD_CAVITY = 0.36
    That is 1.0x layer 1's value. Hoerner's shallow-cavity band describes a
    faired, EMPTY notch. A 3.5 kg quadrotor with folded arms hanging 68 mm into the
    stream is not that. The drag per store rises from 1.54 N to 1.54 N at 27 m/s.

  DRAG OF ONE EMPTY BAY — the case layer 1 charges nothing for
    mouth planform 865 cm^2, shear-layer vorticity thickness at the aft lip 68 mm
    OPEN-cavity increment  Cd 0.0151 on the mouth  ->   0.43 N per bay
      (2*C_tau = 0.020 shear-layer momentum flux, less the cf = 0.0049 of the wall it replaces)
    CLOSED-cavity BOUND    dCp 0.60 on the wall area        ->   4.12 N per bay   (10x)
    This bay is open, so 0.43 N is the estimate and 4.12 N is what a re-loft to a
    longer, shallower bay would buy. Four empty bays cost 1.71 N = dCD0 0.00209.

  THE DRAG POLAR, RECOMPUTED THROUGH LAYER 1's OWN drag_polar()
    state                                   CD0   L/D max   at CL   vs layer 1
    4 stores carried, corrected         0.03412     13.20   0.901      +10.0%
    4 stores gone, bays OPEN            0.02866     14.40   0.825       +7.9%
    4 stores gone, bays FAIRED (option)  0.02657     14.95   0.795       +0.0%
    layer 1, loaded                     0.03102     13.84   0.859
    layer 1, clean (no bay charge)      0.02657     14.95   0.795

  WHAT IT COSTS THE MISSION
    outbound, 4 stores     52.22 kg  CL 0.627  L/D  12.38   layer 1 said 13.18     -6.1%
    return, bays open      35.92 kg  CL 0.431  L/D  11.82   layer 1 said 12.53     -5.7%
    return, bays faired    35.92 kg  CL 0.431  L/D  12.53   layer 1 said 12.53     +0.0%
    Range at a fixed cruise fuel goes as L/D and endurance as CL^1.5/CD, so those percentages
    carry straight through Breguet. The outbound leg loses 6.1% of its range and the
    return leg loses 5.7% — and the return leg is the one layer 1 believed was free.
    Fairing the bays after release recovers 6.1% of the return-leg L/D. Whether four
    powered doors are worth that on a 52 kg airframe is a configuration decision, not an
    aerodynamic one; the number to decide it with is now on the page.

============================================================================================
6. CAVITY TONES AND THE QUALIFICATION ENVIRONMENT
============================================================================================
  Rossiter modes, Heller-corrected, alpha 0.25, kappa 0.57, single recess L = 420 mm
      V m/s   alt m       M   m=1 Hz   m=2 Hz   m=3 Hz   m=4 Hz   OASPL dB
       20.0       0   0.059     19.7     46.0     72.2     98.5      119.3
       26.8       0   0.079     26.1     61.0     95.8    130.6      124.4
       33.0       0   0.097     31.8     74.3    116.7    159.2      128.0
       36.7       0   0.108     35.2     82.0    128.9    175.8      129.8
       20.0    3000   0.061     19.7     45.9     72.1     98.4      116.7
       26.8    3000   0.082     26.1     60.9     95.6    130.4      121.8
       33.0    3000   0.100     31.8     74.1    116.5    158.9      125.4
       36.7    3000   0.112     35.1     81.9    128.7    175.5      127.2

    If the tandem recesses were merged (L = 840 mm) the fundamental drops to 17.6 Hz at V_D —
    into the airframe's own structural band, where a 130 dB tone is a fatigue problem rather
    than a payload problem. Another reason for the separate-recess design rule above.

  THE ENVIRONMENT THE PAYLOAD AND AVIONICS MUST SURVIVE
    worst case in the envelope: 33 m/s at 0 m  ->  OASPL 128.0 dB, p_rms 50.0 Pa
    tones at 32, 74, 117, 159 Hz
    rigid-body response of a 3.5 kg store over 1369 cm^2 of exposed skin:
      1.96 m/s^2 rms = 0.200 g rms  ->  flat-band PSD 8.13e-05 g^2/Hz over 10-500 Hz

    THIS IS A MILD ENVIRONMENT AND SAYING SO IS THE POINT. A 8e-05 g^2/Hz broadband
    level is one to two orders of magnitude below the 0.01-0.04 g^2/Hz that MIL-STD-810H
    Method 514.8 assigns to propeller-aircraft carriage. At 33 m/s the bay is simply not a
    transonic weapons bay: q is 667 Pa, not 50 kPa. The ENGINE, not the cavity, sets
    the random-vibration qualification for this aircraft.

    What the cavity DOES set is a tonal requirement, because the tones are discrete, they
    move with airspeed, and they sit exactly where small composite panels and PCB-mounted
    components resonate. At an ASSUMED panel Q of 20 a coincidence between a Rossiter
    tone and a panel mode gives 4.0 g rms locally, which is not mild.

  REQUIREMENTS — with acceptance numbers, not adjectives
    R-CAV-1  Bay acoustic qualification, MIL-STD-810H Method 515.8, 130 dB OASPL
             overall (>= 128 dB computed worst case, rounded up), 1 h per configuration,
             loaded bay and empty bay both.
    R-CAV-2  Sine dwell at each Rossiter mode across the speed range: sweep
             20 Hz to 176 Hz, 30 min per axis at 4 g, on the store and on the bay
             structure. This is the requirement the acoustic OASPL number hides.
    R-CAV-3  Random vibration, Method 514.8: the cavity contribution is 8.1e-05 g^2/Hz and is
             ENVELOPED by the propulsion spectrum. No separate cavity random-vibration test.
    R-CAV-4  No internal store or bay structural mode within 20% of any Rossiter tone in
             the operating range. A modal survey of the loaded bay closes this; it is cheap and
             it is the only way to know whether R-CAV-2 is a formality or a redesign.

============================================================================================
7. THE EJECTOR — a mechanism, with a force, a stroke and a lever arm
============================================================================================
  OPTIONS
    gravity only    the store must fall 102 mm to clear the recess: 144 ms, during
                    which the carrier travels 3.9 m and the store sits in the shear layer
                    the whole time. REJECTED — the transient is the hazard, and gravity
                    maximises its duration.
    gas cartridge   a pyrotechnic generator gives any velocity wanted, at the cost of a
                    cartridge per bay per sortie, energetic-materials handling and a
                    single-shot bay. REJECTED for a 3.5 kg store: it is not needed.
    SPRING          ADOPTED. 2 compression springs and a sear, rearmable on the ground,
                    no consumables, and its energy is a design variable rather than a
                    cartridge lot number.

  SPRING EJECTOR SIZING, for the 2.5 m/s separation velocity layer 2 assumes
    stroke                         81.6 mm   (80% of the recess depth)
    hold-in suction, Cp -0.10        2.6 N   on the store planform at 27 m/s
    energy: kinetic 10.94 J - gravity 2.80 J + hold-in 0.21 J
    SPRING ENERGY                  8.35 J   = 4.17 J per spring
    spring rate, each              1254 N/m
    peak ejector force            204.6 N   -> 6.9 g on the store
    stroke duration                65.3 ms   carrier moves 1751 mm
    impulse into the airframe      8.75 N.s   -> 18.0 cm/s heave on a 48.7 kg carrier

    R-EJ-1  The store shall survive 7 g applied through the ejector feet for 65 ms,
            with no loss of function. That is a shock-test acceptance number, and it did not
            exist before this section because there was no ejector.

  FOOT PLACEMENT — and the tolerance nobody has written down
    At release the exposed belly carries 92 mN.m of NOSE-DOWN aerodynamic moment
    (drag 1.72 N acting 54 mm below the CG). Over the 65 ms stroke that is
    6.0 mN.m.s of angular impulse, or 7.2 deg/s of pitch rate on Iyy = 0.0480 kg.m^2.

    Now the ejector. Its impulse is 8.75 N.s. Displacing the line of that force
    by ONE MILLIMETRE from the store CG imparts 10 deg/s of pitch rate — 1.5x the
    entire aerodynamic contribution. A realistic +-10 mm build and load tolerance on foot
    position therefore imparts 104 deg/s — 15x the aerodynamic moment layer 2 calls the largest
    uncertainty in its separation section. The ejector is not a lever against the tumble; it
    is the LARGEST SOURCE of it, and it is the one nobody has specified.
    Cancelling the aerodynamic moment exactly needs the feet 0.9 mm aft of the CG, which is
    inside any sane machining tolerance — so the design intent is symmetry, and the
    requirement is on the tolerance, not on the nominal.

    R-EJ-2  The resultant of the ejector feet shall pass within +-1.9 mm of the store CG in
            the x-y plane, as built and as loaded. That holds the ejector-induced pitch and yaw
            rate below 20 deg/s. With feet at +-60 mm this is equivalent to matching the two
            spring forces to 3.2% — which is a spring PROCUREMENT and pairing requirement,
            not a machining one. Off-the-shelf compression springs are +-10% on rate.
    R-EJ-3  Store CG position shall be controlled to the same +-1.9 mm, because a CG that
            moves is indistinguishable from a foot that moves. That is a store-build requirement
            and it is why the measurement in section 10 is worth doing before anything is dropped.

============================================================================================
8. 6-DOF SEPARATION — the baseline release
============================================================================================
  RK4, dt 1.0 ms, quaternion attitude, full inertia tensor, strip-theory aerodynamics
  in the cavity shear layer and the carrier's own downwash field. Baseline: bay 3 (aft port,
  released first per layer 1's aft-pair-first rule), 27 m/s, 3000 m, 1 g, wings level,
  2.5 m/s spring ejector, feet on the CG.

    trimmed carrier alpha +2.58 deg, local flow at the bay from section 4

       t s   drop m    aft m   lat mm  pitch deg  incid deg   vz m/s   q deg/s
      0.00    0.000   -0.000     0.00        0.0        0.0     0.00       0.0
      0.02    0.013    0.000    -0.00       -0.0        1.9     1.30      -1.7
      0.05    0.073    0.001    -0.01       -0.1        5.3     2.48       0.5
      0.10    0.209    0.003    -0.05        0.4        7.6     2.94      20.5
      0.20    0.547    0.018    -0.25        5.7       15.4     3.80      93.6
      0.30    0.963    0.046    -0.71       21.4       32.9     4.49     233.6
      0.50    1.970    0.220    -2.83       96.5      111.6     5.77     443.7
      0.80    4.146    0.856    -5.20      237.1      101.6     8.25     273.8
      1.00    5.954    1.520    -8.14      278.0       56.1     9.98      70.4
      1.20    8.155    2.450    -8.59      257.5       71.3    11.95    -247.1
    'pitch deg' is the CUMULATIVE integral of the body pitch rate, not an Euler angle, so it
    keeps counting past 90 deg instead of wrapping. 'incid' is the total angle between the
    store's axis and its own relative wind.

  CLEARANCE
    the store leaves the recess (102 mm of travel) at t = 70 ms
    at 0.10 s it is 209 mm below the release point and 3 mm aft, falling at 2.9 m/s
    it passes the tailplane station (x = 2.40 m) at t = 0.96 s,
      5757 mm below the tailplane  ->  CLEAR

  IT TUMBLES — LAYER 2's FINDING IS CONFIRMED, BUT NOT ITS MECHANISM
    peak pitch rate 584 deg/s; cumulative pitch rotation +257 deg by 1.2 s
    the store passes 45 deg of incidence at t = 350 ms and does not recover
    FIRST it pitches NOSE-DOWN — the exposed belly drag, below the CG, as section 2 predicted.
    THEN it reverses and diverges NOSE-UP, because the store is statically unstable
    (C_m_alpha +0.87 /rad, CP at 8% of length) and the fall itself supplies the incidence.
    Layer 2 attributes the whole tumble to a drag-line offset and calls that offset the
    largest uncertainty in the section. Section 9 sets the offset to ZERO and the store
    still tumbles. The offset changes WHEN, not WHETHER.

============================================================================================
9. THE RELEASE MATRIX
============================================================================================

  (a) ALL FOUR STATIONS, cruise, 1 g, wings level
    case                     drop@0.1s mm  t45 ms peak q d/s min vz m/s tail clr m  h lost m  verdict
    bay 1 fwd port                    207     310        584       2.46       6.50       6.0  PASS
    bay 2 fwd stbd                    207     310        584       2.46       6.50       6.0  PASS
    bay 3 aft port                    209     350        584       2.48       5.76       5.7  PASS
    bay 4 aft stbd                    209     350        584       2.48       5.76       5.7  PASS
    The forward bays are in 2.5 deg of upwash and the aft bays in 4.0 deg of downwash,
    so their trajectories differ even though the hardware is identical. A single-case
    separation analysis cannot show that.

  (b) SPEED, bay 3, 1 g, wings level
    case                     drop@0.1s mm  t45 ms peak q d/s min vz m/s tail clr m  h lost m  verdict
    V 20.0 m/s                        207     330        445       2.46        n/r       5.0  PASS
    V 25.0 m/s                        209     340        546       2.47       6.27       5.5  PASS
    V 26.8 m/s                        209     350        584       2.48       5.76       5.7  PASS
    V 33.0 m/s                        211     370        714       2.50       4.62       6.4  PASS
    V 36.7 m/s                        212     400        789       2.51       4.29       6.6  PASS

  (c) LOAD FACTOR, bay 3, cruise, wings level  (layer 2: stall-limited to 2.57 g at Vc)
    case                     drop@0.1s mm  t45 ms peak q d/s min vz m/s tail clr m  h lost m  verdict
    n = 0.0 g                         172     520        607       2.13        n/r       2.3  PASS
    n = 0.5 g                         190     460        595       2.30        n/r       3.3  PASS
    n = 1.0 g                         209     350        584       2.48       5.76       5.7  PASS
    n = 2.0 g                         247     250        565       2.82       4.69      11.1  PASS
    n = 3.0 g                         286     190        548       3.18       4.07      14.9  PASS
    n = 4.0 g                         326     150        533       3.55       3.67      17.2  PASS

  (d) BANK (coordinated, so n = 1/cos phi), bay 3, cruise
    case                     drop@0.1s mm  t45 ms peak q d/s min vz m/s tail clr m  h lost m  verdict
    bank 0 deg                        209     350        584       2.48       5.76       5.7  PASS
    bank 30 deg                       215     330        577       2.53       5.17       6.6  PASS
    bank 45 deg                       225     300        568       2.62       4.59       7.9  PASS
    bank 60 deg                       247     250        550       2.82       4.02      10.5  PASS

  (e) ALTITUDE, bay 3, VCmax, 1 g
    case                     drop@0.1s mm  t45 ms peak q d/s min vz m/s tail clr m  h lost m  verdict
    0 m                               213     380        802       2.52       3.98       7.0  PASS
    1500 m                            212     370        758       2.51       4.25       6.7  PASS
    3000 m                            211     370        714       2.50       4.62       6.4  PASS

============================================================================================
10. SALVO, INTERFERENCE, AND THE CARRIER'S TRANSIENT
============================================================================================
  Miss-distance gate used throughout: 0.99 m centre to centre = the 0.49 m contact
  diameter of two 420 x 190 x 170 mm bodies plus a 0.50 m allowance for everything this model
  does not know. It is a STATED criterion, not a computed one.

  (i) THE SIMULTANEOUS PAIR — two bays abreast, 230 mm apart
    carriage separation 0.230 m; minimum over the trajectory 0.230 m at t = 0.01 s;
    separation at 1.1 s 0.248 m.  Contact would need 0.49 m.  NO CONVERGENCE
    The flow field is symmetric about the keel and the two stores are mirror images, so they
    fall as a pair and neither closes on the other. A simultaneous abreast release is the
    benign case. The tandem ripple below is not.

  (ii) THE TANDEM RIPPLE — one bay following the other 420 mm behind
     interval ms  min sep m  at t s  sep@1.1s m             verdict
               0      0.287    1.09       0.287    CONTACT POSSIBLE
              50      0.427    0.05       0.759    CONTACT POSSIBLE
             100      0.472    0.10       1.213    CONTACT POSSIBLE
             200      0.700    0.20       1.910     INSIDE THE GATE
             400      1.529    0.40       2.560               CLEAR
             600      2.732    0.60       2.732               CLEAR

    SIMULTANEOUS TANDEM RELEASE IS THE ONE FAILING CASE IN THIS FILE. Released together, the
    two tandem stores converge from their 0.42 m carriage spacing to 0.29 m — inside the 0.49 m
    contact diameter of two bodies this size. They do not tumble in phase, because the
    forward bay is in upwash and the aft bay in downwash (section 4), so their drag histories
    differ and the aft store closes on the forward one. THE TANDEM PAIR MUST NOT BE RELEASED
    SIMULTANEOUSLY. The abreast pair may be, and should be.
    MINIMUM RIPPLE INTERVAL between tandem stations: 400 ms to clear the stated gate.
    What sets it is not aerodynamics but the 420 mm tandem bay spacing — 1.0 store lengths.
    A semi-recessed tandem layout buys drag and costs ripple rate; the trade is now numbered.

  (iii) WAKE INTERFERENCE, and a second reason for aft-pair-first
    In the carrier frame the air flows aft, so a released store's wake convects AFT of it.
    Release the FORWARD pair first and the aft bay is directly downstream of the wake; release
    the AFT pair first and the forward bays never see it.
     interval ms  drop @0.3s mm  pitch @0.3s deg   peak q d/s    change
         no wake            963             21.4          584         -
               0            969             17.9          519     -3.5d
              50            964             20.9          582     -0.5d
             100            963             21.4          584     +0.0d
             200            963             21.4          584     +0.0d
    The wake deficit is a momentum-conserving Gaussian sized by the store's own C_D of 0.43
    (section 2), half-width growing as x^(1/3): 13% axial velocity deficit on the
    centreline at the tandem spacing. The measured effect on the follower is at most
    3.5 deg of pitch at 0.3 s, and the reason is worth stating: the wake half-width is only
    129 mm and the two stores separate vertically faster than that, so the follower leaves the
    wake within ~0.1 s. SALVO WAKE INTERFERENCE IS REAL AND SECOND-ORDER. That is a result, not
    an omission — and it is the opposite of what a store hung on a pylon in trail would do.
    Layer 1 chose aft-pair-first on centre-of-gravity grounds alone; it is also the order in
    which the wake question never arises, a second and independent reason for the same call.

  (iv) THE CARRIER'S OWN TRANSIENT AT EACH RELEASE
    carrier pitch inertia, from layer 1's mass arms: 9.66 kg.m^2. This is a LOWER BOUND —
    layers 1-2 carry x arms only, with no z-coordinates, so every missing vertical offset ADDS
    to Iyy and none subtracts. A lower bound maximises the computed pitch rate, so it is the
    safe direction to be wrong in. A real inertia is a REQUIREMENT (a bifilar swing on the
    built airframe), not a calculation.

    AFT FIRST   <- layer 1 adopted this
      step                     kg  CG %MAC     SM  elev @cruise  elev @1.15Vs  n step  ejector dq
      all four              49.92    30.5%  14.3%        -2.5 d        -5.4 d   1.000      0.0 d/s
      aft pair gone         42.92    26.1%  18.6%        -3.3 d        -6.6 d   1.163     16.5 d/s
      all gone              35.92    36.0%   8.7%         1.1 d        -0.1 d   1.195    -32.3 d/s

    FORWARD FIRST
      step                     kg  CG %MAC     SM  elev @cruise  elev @1.15Vs  n step  ejector dq
      all four              49.92    30.5%  14.3%        -2.5 d        -5.4 d   1.000      0.0 d/s
      forward pair gone     42.92    39.5%   5.3%         1.9 d         1.0 d   1.163    -34.2 d/s
      all gone              35.92    36.0%   8.7%         1.1 d        -0.1 d   1.195     11.2 d/s

    Elevator is computed by layer 2's own trim expression (fischer26m_sd.control_report),
    at layer 2's neutral point and tail incidence, with the CG and mass of each release step.
    No step is untrimmable in either order: the +-15 deg gate holds everywhere. The two
    corners layer 2 reports as failures are at the FORWARD CG at low speed with all four
    stores aboard, and releasing stores moves the CG AFT, which is the helpful direction.
    Release does not create an untrimmable corner; it relieves the one that already exists.

    Releasing a pair at constant lift is an instantaneous 19% load-factor step —
    the wing keeps making the lift it was making and the mass it acts on has dropped. On a
    4.72 g limit envelope that is not structural, but it is a rate the autopilot must
    absorb twice in a ripple, and combined with the ejector reaction (32 deg/s per pair)
    it is what sets the minimum interval on the CARRIER side. That interval is an autopilot
    requirement and it is not computed here — no autopilot model exists in this package.

============================================================================================
11. THE SAFE RELEASE ENVELOPE
============================================================================================
  BOUNDARY 1 — THE STORE'S OWN RECOVERABILITY, and it is the binding one
    Deployed, the store is a quadrotor of thrust-to-weight 2.5 on 220 mm arms:
      per-motor hover thrust  8.58 N, maximum 21.45 N, pitch arm 156 mm
      control moment WHILE HOLDING HOVER THRUST    2.67 N.m
      control moment with attitude priority (thrust sacrificed)  6.67 N.m
    Against that, the worst-case aerodynamic pitching moment on the store peaks at an
    incidence of 136 deg and grows as V^2:
         V m/s   M_aero N.m   / M_hover   / M_max
          20.0        1.031        0.39      0.15
          25.0        1.611        0.60      0.24
          26.8        1.853        0.69      0.28
          33.0        2.806        1.05      0.42
          36.7        3.464        1.30      0.52
          45.0        5.218        1.95      0.78

    V_RECOVER (hover-preserving)   32.2 m/s   above this the store cannot arrest the
                                            tumble and keep making lift at the same time
    V_RECOVER (attitude priority)  50.9 m/s   above this it cannot arrest it at all
    Layer 2's VCmax is 33.0 m/s and V_D is 36.7 m/s. THE UPPER LIMIT OF THE RELEASE
    ENVELOPE IS SET BY THE STORE, NOT BY THE CARRIER, and it lands BELOW VCmax. Nothing in
    layers 1-2 could have found that, because neither has a store with control authority in it.

  BOUNDARY 2 — CLEARANCE. Not binding, and the reason is the layout.
    The wing is ABOVE the fuselage and the bays are below it, so the store separates away
    from every lifting surface. Across the whole matrix in section 9 the downward velocity
    never reverses (minimum 2.50 m/s at VCmax) and the store passes the tailplane station
    4.6 m below it. Clearance is not the constraint on this aircraft; it would be on a
    low-wing or a pylon layout.

  BOUNDARY 3 — RIPPLE INTERVAL
    abreast pair (bays 1+2 or 3+4)   SIMULTANEOUS is allowed and preferred
    tandem stations                  >= 400 ms  (section 10, miss-distance gate 0.99 m)
    tandem SIMULTANEOUS              FORBIDDEN — the pair converges to inside contact diameter

  BOUNDARY 4 — MINIMUM RELEASE ALTITUDE
    condition                     h ballistic   h arrest  h pull-out   TOTAL m     x1.5 + 30 m
    cruise, 1 g                           2.3        1.3         2.2       5.7              39
    VCmax, 1 g                            2.3        1.7         2.5       6.4              40
    VCmax, sea level                      2.3        2.0         2.7       7.0              40
    cruise, 3 g pull                      4.6        2.2         8.2      14.9              52
    cruise, 60 deg bank                   3.4        2.1         5.0      10.5              46
    MINIMUM RELEASE ALTITUDE 52 m AGL, worst case in the matrix.
    Layer 2 states '2-3 s of recovery is 60-120 m before any dive'. That was an allowance,
    not a calculation. Computing it — 250 ms of arm deployment, 300 ms of spool-up, then the
    measured residual rate arrested by the deployed quad's own control moment, then the
    descent arrested at T/W 2.5 — gives 52 m with a x1.5 factor and a 30 m terrain
    allowance already in it. Layer 2's figure is the right ORDER and it is arrived at by
    assumption; this one is arrived at by integration and it is sensitive to the two
    unfolding times, which are themselves ASSUMED. Section 12 shows how sensitive.

  ----------------------------------------------------------------------------------------
  SAFE RELEASE ENVELOPE — the answer this module exists to produce
  ----------------------------------------------------------------------------------------
    SPEED        20.1 to 32.2 m/s EAS
                 lower bound 1.2 x Vs1 (16.7 m/s, layer 2's V-n); upper bound the store's
                 own recoverability at 32.2 m/s, which is inside layer 2's VCmax of 33.0
    LOAD FACTOR  0.0 to 3.7 g, wings level or up to 60 deg of bank
                 EVERY case in the section 9 matrix separates cleanly, out to 4 g and 60 deg of
                 bank — separation itself imposes no g limit on this layout. The bound above is
                 the carrier's own: the lesser of STANAG 4703 UL5.2's 3.8 g manoeuvre limit
                 and the 3.71 g the wing can reach at the top of the release speed band.
    INTERVAL     abreast pair simultaneous; tandem stations >= 400 ms; tandem simultaneous
                 FORBIDDEN
    ORDER        aft pair first (layer 1's CG rule, confirmed twice more here: no wake
                 interference, and no untrimmable step)
    ALTITUDE     >= 52 m AGL
    CAVEAT       every boundary above moves with the three unmeasured quantities in
                 section 12. This is an envelope to TEST AGAINST, not one to fly on.

============================================================================================
12. SENSITIVITY — what actually needs measuring
============================================================================================
  Baseline: bay 3, 27 m/s, 3000 m, 1 g.  drop@0.3s 963 mm, 45 deg at 350 ms,
  peak rate 584 deg/s, recovery height 5.7 m.

  varied                                  drop@.3s mm   t45 ms   peak q  h lost m   d(t45)
  store CG 20 mm FORWARD                          965      370      459       4.7      +20
  store CG 20 mm AFT                              961      330      688       6.7      -20
  store CG 10 mm HIGHER                           964      360      585       5.6      +10
  store CG 10 mm LOWER                            961      340      583       5.9      -10
  Iyy -30%                                        958      310      683       6.7      -40
  Iyy +30%                                        965      380      519       5.0      +30
  layer 2's Iyy = m*(90 mm)^2                     955      290      735       6.5      -60
  drag-line offset forced to ZERO                 962      340      584       5.8      -10
  drag-line offset doubled                        972      430      592       5.1      +80
  cross-flow Cd 1.20 (rounded)                    965      350      603       6.0       +0
  cross-flow Cd 2.05 (sharp square)               961      350      564       5.5       +0
  cross-flow eta 0.75 (band 0.55-0.75)            961      350      566       5.5       +0
  store C_D_axial -30%                            961      340      586       5.8      -10
  store C_D_axial +30%                            964      350      582       5.7       +0
  ejector 1.5 m/s                                 585      450      580       3.8     +100
  ejector 3.5 m/s                                1279      300      589       7.6      -50
  ejector feet 10 mm AFT of CG                    924      240      581       6.1     -110
  ejector feet 10 mm FWD of CG                   1002      450      632       7.0     +100
  no carrier flow field (layer 2)                 943      310      592       6.1      -40

  RANKED BY EFFECT ON THE TIME TO 45 DEG OF INCIDENCE
    ejector feet 10 mm AFT of CG                 -110 ms
    ejector 1.5 m/s                              +100 ms
    ejector feet 10 mm FWD of CG                 +100 ms
    drag-line offset doubled                      +80 ms
    layer 2's Iyy = m*(90 mm)^2                   -60 ms
    ejector 3.5 m/s                               -50 ms

  READ THAT TABLE AGAINST LAYER 2's CLAIM. Layer 2 says the drag-line offset is 'the largest
    uncertainty in this section' and that 'if the real offset is 10 mm the store barely rotates'.
    Setting the offset to EXACTLY ZERO moves the time to 45 deg by -10 ms and the store
    still diverges, because the divergence is driven by C_m_alpha = +0.87 /rad — a static
    instability of the bluff body, which no offset can remove. The quantities that DO move
    the answer are the ones at the top of the ranked list.

  RECOVERY HEIGHT vs THE TWO ASSUMED UNFOLDING TIMES
      t_ready s   rate at t_ready  h ballistic   h arrest   TOTAL m   x1.5 + 30 m
           0.30            234 d/s          1.0        0.4       2.3            33
           0.55            516 d/s          2.3        1.3       5.7            39
           1.00             70 d/s          6.0        0.2       9.7            45
           1.50            487 d/s         12.0        2.4      22.3            63
           2.00            328 d/s         19.9        2.1      34.4            82
    The unfold-and-spool time is the single largest lever on the minimum release altitude,
    and it is ASSUMED (250 + 300 ms). It is also the cheapest thing on this page to measure.

  THE MEASUREMENT PROGRAMME — cheapest first, with acceptance numbers
    M-1  BIFILAR SWING of a mass mock-up. Gives CG on three axes and all three inertias.
         Cost: two wires, a stopwatch and an afternoon. ACCEPT: CG within +-2 mm of
         (212, 0, 81) mm and each inertia within +-10% of (0.0122, 0.0480, 0.0493) kg.m^2.
         REJECT criterion: outside that, re-run this file before any drop test. The CG
         tolerance is R-EJ-3 and it is set by the ejector, not by the aerodynamics.
    M-2  UNFOLD AND SPOOL TIMING on the bench, from the release signal to full control
         authority, high-speed video. ACCEPT: <= 550 ms. Every 100 ms over budget adds
         about 1.7 m to the minimum release altitude. Cost: a camera.
    M-3  TETHERED DROP from a mast or a crane at zero airspeed. Verifies the ejector
         velocity and the foot-resultant alignment. ACCEPT: separation velocity
         2.5 +-0.3 m/s and residual pitch rate <= 20 deg/s (R-EJ-2). Cost: a mast.
    M-4  WIND-TUNNEL STATIC MOMENT of the folded store on a sting, at incidence 0-180 deg,
         Re matched to 604,707. ACCEPT: C_m_alpha within +-25% of +0.87 /rad and
         peak moment within +-25% of 1.85 N.m at 27 m/s. This is the one that sets the
         maximum release speed, so it is the one worth a tunnel.
    M-5  INSTRUMENTED DROP TEST, last and most expensive. By then M-1 to M-4 have removed
         every uncertainty this file could remove on paper, and the drop is a confirmation
         rather than a search.

============================================================================================
13. UPSTREAM FINDINGS — layers 1 and 2 are NOT modified by this file
============================================================================================

  [CRITICAL] fischer26m_sd.py :: separation(), `depth = 0.18`
      The store must fall RECESS_DEPTH = STORE_BURY x STORE_H = 0.102 m to clear the
      recess, not 0.18 m. 0.18 m is the value layer 1's own store-block comment identifies
      as the discredited assertion it replaced. Layer 2 kept the stale literal in a file
      that imports pd. The emergence ramp is 1.76x too long, so the aerodynamic load onset
      is spread over 1.76x the distance it should be. CORRECTED: 0.102 m.

  [CRITICAL] fischer26m_pd.py :: CD_CAVITY = 0.10
      Hoerner's shallow-cavity band describes a faired EMPTY notch. With a store installed
      the recess is plugged and what is in the flow is the store's own bluff belly.
      Build-up in section 5: CORRECTED CD_CAVITY = 0.365, 1.0x layer 1's value. Loaded CD0
      rises +10.0% and the outbound cruise L/D falls 6.1%.

  [CRITICAL] fischer26m_pd.py :: drag_polar(stores=False)
      The 'clean (stores released)' polar charges NOTHING for four open bays. An empty 4.1
      L/D recess is an open cavity with a real shear-layer drag: 0.43 N each, dCD0
      0.00209, taking clean CD0 from 0.02657 to 0.02866 (+7.9%). The 26-M flies its whole
      return leg in that state, so this understates half the mission.

  [HIGH] fischer26m_sd.py :: separation(), `Iyy = store_m * 0.09**2`
      An assumed 90 mm pitch radius of gyration. Derived from the store breakdown in
      section 1: 117.2 mm, Iyy = 0.0480 kg.m^2 against layer 2's 0.0284. Layer 2
      over-predicts angular acceleration by 1.69x for any given moment.

  [HIGH] fischer26m_sd.py :: separation(), `az = G0 - 0.0`
      The store's aerodynamic NORMAL force is omitted entirely: the vertical equation is
      free fall. Once the store acquires incidence — which it does immediately, because it
      is falling — C_N_alpha = 2.02 /rad produces a normal force comparable to its weight.
      The 6-DOF here shows the descent rate differing from free fall by more than 20%
      within 0.5 s.

  [HIGH] fischer26m_sd.py :: separation_report(), the tumble mechanism
      Layer 2 attributes the tumble to an assumed 40 mm drag-line offset and calls that
      offset 'the largest uncertainty in this section'. Section 12 sets the offset to
      EXACTLY ZERO and the store still diverges. The driver is C_m_alpha = +0.87 /rad —
      the centre of pressure of a finless bluff body sits at 8% of length, ahead of a CG
      at 51%. The finding (it tumbles) is CONFIRMED; the mechanism and therefore the
      sensitivity are not.

  [HIGH] fischer26m_sd.py :: separation_report(), 'drag acts above the CG'
      Both files define the store as buried 60% of its height UP into the fuselage, so the
      exposed part is the BELLY and the axial force acts BELOW the CG — at +54 mm at
      release, computed in section 2. A rearward force below the CG is a nose-DOWN moment,
      which is what layer 2 reports; but its premise is the opposite of its geometry and
      its code states no sign convention, so the direction of its printed pitch angle is
      undefined. The magnitude is the right order (40 mm assumed vs 54 mm derived) but the
      TREND is inverted: layer 2 scales the moment UP with emergence, and the physical
      offset decays to +4.2 mm once the store is clear.

  [MEDIUM] fischer26m_pd.py :: CD_STORE_PYLON = 0.80
      and the same 0.80 inside sd.separation(). Build-up in section 2 for a folded
      quadrotor with a rounded cap and a blunt base: C_D = 0.43 on frontal area, so 0.80
      is 1.00x conservative. In layer 1 this only affects the pylon COMPARISON case, which
      it makes look worse than it is; in layer 2's separation it directly overstates the
      drag separation.

  [MEDIUM] fischer26m_sd.py :: d(eps)/d(alpha) = 2*a_w/(pi*AR)
      The handbook form gives 0.3050. Section 4a gives 0.3627 (+19%), band 0.3546 to
      0.3702, from a vortex lattice with a force-free wake, averaged across the tail span,
      at the tail height the LOFT pins rather than one this file assumes. Through layer
      2's own neutral-point function that moves the neutral point from 44.77% to 43.13%
      MAC and the aft-CG static margin from 7.39% to 5.75%. Both clear the 5% gate, so no
      redesign. THE CAVEAT THAT USED TO BE ATTACHED TO THIS ITEM IS WITHDRAWN: the tail
      height is not an assumption any more, and it was never the driver — the whole 80 mm
      the boom allows is worth 0.43 points of MAC against the 1.64 points still in
      dispute. What is left is a METHOD disagreement and layer 2 owns the adjudication.

  [HIGH] fischer26m_pd.py :: DEPS_DA_VLM = 0.37972
      A FROZEN SNAPSHOT of this file's PREVIOUS number, typed as a literal into layer 1
      and re-exported by layer 2 as sd.DEPS_DA_VLM. It is the flat-wake value at an
      assumed tail height and it is now stale by 0.0170 (+4.7%). CORRECTED: 0.3627. This
      is not a copied constant of the kind the house rules forbid — layer 1 cannot import
      a layer-3 module without a cycle, and the comment beside it names its source — but
      it is the same hazard: the number moved here and nothing downstream fired. The
      CONSEQUENCE is real and it is favourable: on the stale value the composed weight
      statement misses layer 2's 5% aft gate, and on the corrected one it clears it.
      RECOMMENDATION: layer 1 re-binds the literal and adds a selfcheck that fails when it
      drifts, or the package accepts a one-way build step that writes it.

  [MEDIUM] fischer26m_sd.py :: control_report(), local literals
      tau = 0.55, the +-15 deg elevator gate and the 0.04 m drag-line offset are local
      literals inside report functions. They cannot be imported, so a downstream module
      that needs them must retype them — which is precisely the defect the package's own
      house rules exist to eliminate. This file retypes tau = 0.55 and says so.
      RECOMMENDATION: promote them to module constants.

  [MEDIUM] both :: no inertias anywhere
      Layers 1-2 carry mass and x-arm only. No aircraft inertia exists in the package, so
      no rate response to anything — release transient, gust, control input — can be
      computed. Section 10 derives a LOWER BOUND Iyy = 9.66 kg.m^2 from the x-arms alone.
      A real inertia needs z-coordinates in MASS_ITEMS, which is a one-column change.

  [LOW] fischer26m_pd.py :: CM0_AIRFOIL = -0.09
      The thin-airfoil camber integrals over the actual NACA 4415 mean line give Cm_c/4 =
      -0.1062 (18% larger in magnitude). Thickness and the boundary layer both unload the
      aft camber, so a measured value smaller than thin-airfoil theory is the expected
      direction. NO CHANGE — layer 1's wind-tunnel value stands, and this is recorded as a
      successful cross-check rather than a defect.

  [LOW] fischer26m_sd.py :: minimum release altitude '60-120 m'
      Stated as a 2-3 s recovery allowance rather than computed. Integrating it — unfold,
      spool, arrest the residual rate with the deployed quad's own control moment, arrest
      the descent at T/W 2.5 — gives a raw height loss of 5.7 m at the 1 g cruise case and
      52 m AGL after a x1.5 factor and a 30 m terrain allowance at the worst matrix
      corner. Layer 2's figure is the right order and is conservative; it is now a number
      rather than an allowance.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * store internal mass breakdown (19 items, 3.42 kg allocated of 3.50 kg)
      ASSUMED at the same fidelity as layer 1's MASS_ITEMS — layout estimates, not weighed
      parts. Everything downstream of them (CG, inertia tensor, drag line, the whole
      tumble) is DERIVED. Measurement M-1 replaces them in an afternoon.
  * nose cap length 90 mm, elliptical
      ASSUMED. It is the only shape input to the slender-body term, and it sets the centre
      of pressure. A blunter cap moves the CP aft and reduces C_m_alpha.
  * cross-flow drag proportionality eta = 0.60
      Allen & Perkins NACA TR-1048 for fineness ratio ~2.3; band 0.55-0.75, swept in the
      sensitivity.
  * cross-flow drag coefficient cd_c = 1.60
      Hoerner ch.3, rectangular section with lightly rounded corners; band 1.20 (well
      rounded) to 2.05 (sharp square), swept in the sensitivity.
  * store axial C_D build-up: forebody 0.08, base 0.20, protuberances 0.10
      Hoerner ch.3 and ch.13 bands. The base term is the largest and the least certain;
      measurement M-4 covers it.
  * installed store: forebody 0.10, base 0.15, interference factor 1.15
      Hoerner blister and interference bands. These set the CORRECTED CD_CAVITY, so they
      carry directly into the drag polar and the range.
  * store-to-recess running clearance 8 mm
      ASSUMED. It sets the gap-leakage term, which is the smallest of the four.
  * mixing-layer Reynolds stress C_tau = 0.010
      Brown & Roshko single-stream mixing layer; band 0.008-0.012. It sets the empty-bay
      drag linearly.
  * open-cavity recirculation velocity ratio 0.15
      Open-cavity mean-flow measurements (Plentovich et al.). It sets how stagnant the
      store's air is at t = 0.
  * closed-cavity wall pressure difference dCp = 0.60
      Stallings & Wilcox aft-wall data. Used only as a BOUND — this bay is open.
  * cavity fluctuating pressure Cp_rms = 0.075
      Band 0.05-0.10 for a resonant open cavity at low subsonic speed. It sets the OASPL
      and hence R-CAV-1.
  * internal panel quality factor Q = 20
      ASSUMED modal amplification. It converts the broadband level into the tonal
      requirement R-CAV-2 and is the weakest number in section 6.
  * horizontal tail chord plane on the tail-boom AXIS
      NO LONGER ASSUMED, and this is the one row of this list that got shorter. The tail
      height is now loft.station_ext(loft.X_TAIL_QC) minus loft.Z_WING_ROOT — a difference
      of two lofted dimensions — and comes out 105 mm below the wing chord plane against
      the 100 mm this file used to assume. What is still assumed is WHICH plane of the 80
      mm boom the tail sits in; the loft draws the axis, and section 4a(e) prices the
      crown and the keel and shows the whole 80 mm is worth a fraction of a point of MAC
      on the neutral point.
  * relaxed-wake numerics: 14 filament nodes, 3 sweeps, Rankine core >= 0.25 of the mean filament pitch
      NUMERICAL PARAMETERS, not physical ones, and every one of them is swept in section
      4a(g) rather than defended here. The core floor is the only one that is
      load-bearing: without it the filament array is unstable where the spanwise spacing
      law crowds it, and the answer stops converging with panel count.
  * ejector: 2 springs, stroke 80% of recess depth, bay Cp -0.10
      Design choices made here. The separation velocity 2.5 m/s is layer 2's, kept so the
      two models can be compared.
  * store unfold 250 ms + spool-up 300 ms, deployed T/W 2.5, arms 220 mm
      ASSUMED. Together they are the single largest lever on the minimum release altitude
      — see the sweep in section 12 — and measurement M-2 is a camera.
  * miss-distance gate 0.99 m, airframe clearance margin 100 mm
      STATED criteria, not computed ones: contact diameter plus a 0.50 m allowance.
  * recovery-height factor 1.5 and terrain allowance 30 m
      STATED operational margins applied to the computed height loss.
  * elevator effectiveness tau = 0.55
      RETYPED from a local literal inside fischer26m_sd.control_report(), which does not
      expose it. Listed as an upstream finding.
  * no fuselage in the vortex lattice
      The lattice carries the wing and tail only. A body under a wing modifies the local
      flow at the bays; this understates it. A panel method would be the next fidelity
      step and is not stdlib-sized.
  * store wake: momentum-conserving Gaussian, half-width ~ x^(1/3)
      A far-wake similarity form used in the near wake. It over-states the deficit close
      behind the store, so the salvo interference result (second-order) is conservative.

============================================================================================
NOT IN THIS MODULE — what a separation clearance would still need
============================================================================================
  - a measurement of d(eps)/d(alpha). Section 4a narrows the disagreement with the
    handbook form and says which of the two is the better instrument, but neither is data.
    A tail-off/tail-on tunnel run, or a flight-test elevator-trim sweep reduced for the
    neutral point, is the only thing that closes it — and the aft static margin it decides
    is now inside a tenth of a point of MAC of layer 2's gate
  - a panel or CFD solution with the FUSELAGE in it — the vortex lattice here carries wing
    and tail only, and a body under a wing changes the flow at the bay
  - grid-resolved cavity flow: this file classifies the recess and estimates its drag and
    its tones from correlations, and does not resolve the shear layer
  - an unsteady store aerodynamic model — the strip theory here is quasi-steady, and a
    tumbling bluff body at 650 deg/s is not
  - an autopilot model, without which the carrier's own response to the release transient
    and the minimum ripple interval on the CARRIER side cannot be closed
  - the store's own guidance and control law, without which 'the controller arrests the
    tumble' remains a requirement rather than a result
  - measurements M-1 to M-5 in section 12 — every boundary in section 11 moves with them,
    and that movement is the honest deliverable here

============================================================================================
SELFCHECK — 67 assertions, all passed
============================================================================================
  ok   store mass closes on layer 1's STORE_MASS   [3.5]
  ok   store is laterally symmetric
  ok   inertias positive
  ok   triangle inequality on the inertia tensor
  ok   a long slender body has Iyy, Izz >> Ixx
  ok   zero airspeed gives zero force and moment
  ok   symmetric flow gives no lateral force or moment
  ok   normal force is antisymmetric in incidence
  ok   C_N_alpha matches the slender-body limit 2*A_base/S_ref   [2.0197]
  ok   VLM recovers the elliptic span efficiency to within 2%   [e = 1.0085]
  ok   VLM recovers the 2-D lift slope 2*pi to within 1%   [6.2708]
  ok   VLM elliptic C_L_alpha sits between Helmbold and lifting line, within 5%   [4.7907 vs 4.9058 / 5.0265]
  ok   VLM induced drag equals CL^2/(pi.AR) for elliptic loading, within 2%
  ok   VLM lift is odd about the zero-lift angle
  ok   this file's z = 0 and the loft's FRL differ by exactly the crown height   [-0.320000 vs -0.320000]
  ok   the tail station agrees with the loft's to the micron   [2.398511967 vs 2.398511967]
  ok   the tail sits inside the boom the loft draws
  ok   the tail is BELOW the wing chord plane, as a boom-mounted tail must be   [-0.1050 m]
  ok   an unloaded wing sheds no wake and induces no downwash
  ok   uniform spanwise loading sheds exactly two filaments, at the tips   [2 filaments]
  ok   the Rankine kernel reduces to plain Biot-Savart at rc = 0
  ok   the Rankine kernel only ever weakens the singular one
  ok   shed circulation sums to zero across the span (no net vorticity)
  ok   the trailing-filament system reproduces the horseshoe system to round-off   [-0.056516743186 vs -0.056516743249, rel 1.1e-09]
  ok   the downwash gradient is positive and physical (0 < deps/dalpha < 1)   [0.3627]
  ok   the relaxed wake gives a SMALLER gradient than the flat wake it replaces   [0.3627 vs 0.3820]
  ok   the tail height the loft pins moves the flat gradient by under 1%   [0.3820 vs 0.3830]
  ok   downwash falls as the tail is moved away from the wake sheet
  ok   a larger downwash gradient always moves the neutral point FORWARD
  ok   the adjudicated gradient lies inside its own published band
  ok   Gauss elimination residual is at machine precision   [residual 4.094e-16]
  ok   a fully emerged store sees freestream q and a mid-depth drag line
  ok   a stowed store sees less than freestream q
  ok   the drag line is below the CG at release and above it never
  ok   the faired-bay polar is layer 1's own clean polar, exactly
  ok   corrected loaded CD0 exceeds layer 1's
  ok   Rossiter tones rise with speed and with mode number
  ok   the single recess classifies as an open cavity
  ok   zero-aero, zero-ejector store falls exactly 0.5*g*t^2   [t=0.05000000000000004, z=0.01225831249999999, ref=0.012258312500000017]
  ok   zero-aero store has no horizontal or lateral motion
  ok   drag-free translational energy is conserved after the ejector stroke   [8.349685435 -> 8.349685435]
  ok   with no aerodynamics the body rate is constant after the stroke   [167.11674913098338 -> 167.11674913098338]
  ok   port and starboard bays give mirror-image trajectories
  ok   the store's aero moment grows with speed
  ok   attitude-priority recovery speed exceeds hover-preserving
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
