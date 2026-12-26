---
id: "audit-26m-design-report"
title: FISCHER 26-M — DESIGN REPORT
cluster: TRANSPARENCY
source: /audits/26m-design-report.html
depends_on: ["F.M-PD", "F.M-SD"]
related: ["F.M", "F.BM", "audit-26m-completion", "audit-26m-cross"]
influences: []
status: reference
trl: null
---

# Fischer 26-M — design report

The document to read first. It states what the aircraft is, which findings made
it that, what still fails and by how much, which tests would buy the most, and
what this package is and is not.

Every number below comes from a module that computes it, and the module is
named. Where two modules disagreed and the disagreement has since been
adjudicated, the adjudicated value is used and the word *adjudicated* appears.
Where something is genuinely unresolved, this report says so rather than
picking. The completeness ledger is `26M-COMPLETION-STATUS.md`.

**State of the package as this was written — all four gates green.**
`build_all.py` exit 0: 32 steps, 32 OK, 16 modules, 16 pages, 1,557 s.
`test_26m.py`: 50 tests, OK, exit 0. `provable_claims.py --check`: 200 / 200.
`audit_crosscheck.py`: 52 checks, **4 live contradictions against 48 clean**, all
sixteen modules deterministic. The four live checks are residuals of adjudicated
questions rather than open ones, and §3 says exactly what each is.

---

## 1. What the aircraft now is

A 52.22 kg catapult-launched composite UAV carrying four 3.5 kg semi-recessed
stores. Same planform, same airfoil, same tails, 28% more mass, a wing station
35 mm further aft, and a cruise speed that is derived rather than asserted.

### 1.1 Mass and balance — `pd`, composed by `mass`

| | Before layer 3 | **Now** | Change |
|---|---:|---:|---|
| MTOW, mid load-out | 40.67 kg | **52.22 kg** | +28.4% |
| Empty mass | 22.07 kg | **33.62 kg** | +52.3% |
| Empty fraction | 54.3% | **64.4%** | +10.1 points |
| Useful load | 18.60 kg | 18.60 kg | unchanged |
| Wing loading | 16.3 kg/m² | **20.89 kg/m²** | +28.4% |
| CG envelope | 18.9 – 30.5% MAC | **26.22 – 37.38% MAC** | wing station 35 mm aft |
| Neutral point | 45.2% MAC | **44.77%** handbook / **43.13%** lattice | tail arm 1.550 → 1.515 m |
| Static margin, aft limit | +14.8% | **+7.39%** / **+5.75%** | against a +5% gate |

The composed statement agrees with layer 1's to **−0.042 kg, −0.08%**: 52.224 kg
published, 52.182 kg composed, resolved item by item into nine module deltas none
larger than 0.121 kg.

Where the +11.55 kg came from, each row from the module that owns it:

| Contributor | Δ kg | % of the old MTOW |
|---|---:|---:|
| Structure, ply-built (`lam` + `flutter`) | +6.23 | +15.31% |
| Recovery system (`rec`) | +1.88 | +4.63% |
| Engine installation and fuel system (`install`) | +0.92 | +2.25% |
| Actuation — servos and linkage (`dyn`) | +0.81 | +1.98% |
| Battery, PMU, computed harness (`sys`) | +0.67 | +1.64% |
| Control-surface mass balance (`flutter`/`lam`) | +0.59 | +1.46% |
| Alternator 250 → 389 W (`sys`/`mass`) | +0.46 | +1.14% |
| **Total** | **+11.55** | **+28.41%** |

**Three-quarters of the empty mass is built up rather than budgeted.** The basis
mix is 75.7% CALCULATED, 14.1% ESTIMATED, 8.9% CITED, 1.3% ALLOCATED, and the
5.17 kg that is still an estimate contains **no structure**: it is the propeller,
the avionics box, the RF mast cluster, the release gear, the catapult shoe and
the alternator. `lam` has closed the fuselage as well as the wing and empennage.

Two named corrections to the statement are on the table and neither has been
taken: **R-PD-WING-1**, which puts the wing 0.825 kg heavier than layer 1 carries
(§2.2), and **R-SD-STIFF-1**, which would take 17% off the spar cap (§2.3).

### 1.2 Geometry — `pd`, lofted by `loft`

Wing frozen: S 2.500 m², b 5.000 m, AR 10.0, root/tip 0.645/0.355 m, taper 0.55,
MAC 0.5141 m, NACA 4415, −2.0° washout, 2.0° dihedral, 2.0° incidence.
Horizontal tail 0.315 m², **V_h 0.371 effective** against the 0.380 it was sized
on — the wing moved 35 mm aft for balance and the tail arm fell to **1.515 m**.
Vertical tail 0.363 m², V_v 0.044. Aileron 25% chord over 38% semi-span, balance
horns 100 mm. Tail incidence −6.0°.

Fuselage: the bay is 2.30 × 0.430 × 0.320 m; the body it actually needs is
**2.767 m** nose to tailcone with a mesh-integrated wetted area of **2.4299 m²**.
Deliverables: a 23,177-vertex OBJ, a DXF of every frame section, a 3-view, an
inboard profile and a station-offset table.

**Two geometry requirements are now free and mandatory.** **R-CAV-HT**: the
horizontal tail's chord plane shall lie on the tail-boom **axis**, z = +55 mm
±10 mm — which is what the loft draws in all four of its outputs, so it costs
nothing to hold, and skinning the tail onto the boom crown instead (the obvious
build shortcut, 40 mm up) costs 0.21 points of static margin and puts the
tailplane inside the wing wake sheet at cruise. **R-PD-FILLET**: the loft must
carry a wing-body fillet, because layer 1's build-up already charges Raymer's
*filleted* Q = 1.00 — see §2.6.

### 1.3 Flight envelope — `sd`

| | Before layer 3 | After the re-baseline | **Now** |
|---|---:|---:|---:|
| V_s1, sea level | 14.75 m/s | 16.63 m/s | **16.72 m/s** |
| V_A (manoeuvre) | — | 37.87 m/s | **36.30 m/s** |
| V_c (design cruise) | 30.0 m/s asserted | 30.0 m/s asserted | **26.82 m/s derived** |
| V_Cmax / V_D | 33.0 / 36.67 m/s | unchanged | unchanged |
| Limit load factor | +5.95 / −4.00 g | +5.19 / −3.19 g | **+4.72 / −3.12 g** |
| Ultimate | +8.92 g | +7.78 / −4.78 g | **+7.07 / −4.68 g** |

**A design requirement was reduced, and layer 2 says so in those words.** The
gust load factor is linear in V_c, so deriving the cruise speed downward took the
design limit with it: 5.16 g at 30 m/s against 4.72 g at 26.82 m/s, −8.6%.
Layer 2 records that anything already built to the old number is *stronger than
it now has to be, not weaker*, and that V_Cmax, V_D, the dive case, the gust at
V_Cmax and the flutter requirement are unchanged — so nothing else was relaxed by
it. Everything the reduction does touch was re-sized to the new number: the spar,
the recovery allowable, the reefing schedule and the airbag stroke.

The gust still governs and V_A still exceeds V_c: the wing is aerodynamically
stall-limited to 2.57 g, and the design factor is reachable only by a gust the
autopilot never commanded.

### 1.4 Aerodynamics and performance

| | Before layer 3 | **Now** | Source |
|---|---:|---:|---|
| Cavity/store C_d | 0.10 | **0.3648** | `cav` build-up |
| CD0, loaded, at V_c | 0.02685 | **0.03102** | `pd`, settled |
| CD0, clean | 0.02479 | **0.02657** | `pd` |
| L/D max, loaded | 14.88 | **13.84** | `pd` |
| Downwash gradient dε/dα | 0.305 handbook | **0.3627**, band 0.3546–0.3702 | `cav`, adjudicated |
| Propeller efficiency at cruise | 0.72 assumed | **0.7597** BEMT | `prop` |
| Part-load BSFC | 0.46 kg/kWh assumed | **0.3614 kg/kWh** Willans | `prop` |
| Accessory shaft power | 0 W | **389 W** (23% of cruise shaft power) | `sys` |
| Design cruise speed | 30.0 m/s asserted | **26.82 m/s derived** | `pd`, `prop` |
| Throttle to hold V_c at 3,000 m | — | **0.926**, +7.4% in hand | `prop` |
| Highest altitude holding V_c | — | **3,896 m** | `prop` |
| Mission radius | 276 km | **252 km**, band 183–252 | `mass`, adjudicated |
| Catapult exit speed, 1.2 V_s | 17.70 m/s | **20.05 m/s** | `pd` |
| Launch kinetic energy | — | **10,489 J**, gate 10,506 J | `mass` |

**The radius is a corroboration, not a conflict.** `prop` publishes 229 km
integrating the burn against a BEMT propeller map; `sys` publishes 237 km closing
Breguet and scaling by the shaft-power split. Two unrelated methods, **3.6%
apart**. `mass` adjudicates at **252 km**, and its +24 km over their convention is
the one thing neither does: it integrates out and back with the store release at
the turn, because the aircraft drops 27% of its mass and opens four cavities
doing it, and the induced-drag saving on the lighter leg beats the open-bay
parasite drag. **The range/2 convention is conservative here by 10%, and no
module had noticed.**

---

## 2. The findings that most changed the aircraft

### 2.1 The composed statement stopped assuming what layer 1 held

Layer 1 adopted the closure package `mass` recommended — and `mass` went on
reading the affected rows as though they were still un-revised, carrying the
elevator and rudder servos and the alternator upgrade **twice**: 1.026 kg, of
which 0.580 kg sat at x = 2.30 m rather than the 1.06 m the adoption had moved it
to. A third line went the other way, losing 0.150 kg of wiring allowance. Net
**+0.876 kg of MTOW and +3.07% of MAC on the aft CG limit**, and the balance
verdict, the radius, the launch energy and the not-to-exceed table were all
computed on it.

**The fix is the class, not the instance.** Subtracting 1.03 kg would have
corrected this occurrence and left the next one live. `mass` now **decomposes
layer 1's fourteen rows into 22 parts**, every one built from a `pd` symbol so
the decomposition moves when layer 1 moves, carries each part exactly once, and
asserts in `selfcheck()` that **the composed statement with every layer-3
revision set to zero reproduces `pd.MTOW` and `sd.CG_FWD`/`CG_AFT` to machine
precision**. The next upstream adoption stops the file instead of being published
as growth. Three published failures dissolved with the correction: the catapult
overrun, part of the CG shortfall, and the mass term in the radius.

### 2.2 The wing mass — 855 g in a place no region covered

D2 asked whether `lam`'s ply-by-ply wing and `flutter`'s smeared box described
the same part. They were **+11.5% apart**, and the cause was specific: `lam`'s
`SKIN_REGIONS` table covers 0–75% of chord and adds the aileron skin outboard of
y = 1.55 m, so the strip from 75% chord to the trailing edge **inboard** of the
aileron — real structure, **855 g** — was covered by no region at all. Corrected,
the two independent methods land **0.79% apart**, an order of magnitude inside
the bonding-and-paint allowance either carries.

**Adopted: 7.715 kg wing box, 8.165 kg wing group**, which makes
`pd.WING_STRUCT_MASS` **0.825 kg light** (R-PD-WING-1).

And it was *proved* not to move the spar rather than assumed not to. The inertia
relief in `sd.spanwise_loads()` distributes the wing's own mass with the same
Schrenk shape as the air load, so the running load goes as (m − m_wing); add
825 g to the wing and the same 825 g arrives in MTOW, leaving the root ultimate
moment invariant to **4 × 10⁻¹⁶ relative**. The second-order effect runs the
helpful way — the gust-limited factor falls 0.89% at the heavier mass — and is
ignored as conservative.

### 2.3 The proof test has an acceptance number, and the 1.66× spread was section content

This was the last of the cross-audit's defects inside layers 1–2, and it was
never three opinions about one quantity.

`sd.tip_deflection()` returns **125.0 mm by construction** — `spar_size()`
bisects the cap area until it equals the 5%-of-semi-span limit, so quoting it as
evidence the design meets its limit is circular; it is the sizing target read
back. `sd.deflection()` re-integrates the *same* caps-only beam and confirms the
integration, not the wing. Both carry **caps only**, because layer 2 sizes one
web and no skin.

Running the **identical FE on the identical load with only the section changed**
settles it: **120.8 mm caps-only against 75.5 mm for the closed box.** The whole
gap is section content. The mechanism is worth stating because it explains why
23% of root EI produces a 1.66× spread: the caps taper with bending moment and
the skins taper with chord cubed, so the skin share of EI **grows outboard** —
2.00× the caps-only EI at mid-semi-span, 1.77× at the tip — exactly where the
deflection double-integral has its lever arm. The residual +3.5% between layer 2's
caps-only answer and the FE's is layer 2's forward-Euler double integration.

| | tip deflection at limit | |
|---|---:|---|
| `sd.tip_deflection()` — sizing kernel | 125.0 mm | not a prediction |
| `sd.deflection()` — caps-only beam | 125.0 mm | integration check |
| Same FE, caps-only section | 120.8 mm | |
| Same FE, full box | 75.5 mm | |
| **Published prediction, as-built laminates** | **73.2 mm** | `flutter.proof_deflection()` |

**First-article acceptance band 62.3 – 89.0 mm (−14.9% / +21.5%); recurring
±8.3%** about the first article's own measured value. `mfg` line G-11 now
**judges** rather than records, and R-MFG-ATP-1 is closed.

**The band is built from named sensitivities, not from the spread**, and its
dominant term is a genuine and well-stated limit of analysis: **a ±45 skin's
spanwise modulus is bounded, not single-valued.** Poisson's ratio approaches 1,
and the chordwise-restrained and chordwise-free bounds differ by **2.7×**. A box
skin is restrained at the caps and ribs and free between them, **so no analysis
closes it** — R-FL-A11-1 makes the first article's own measured deflection the
thing that fixes it.

**The consequence, stated and not taken.** Layer 2 sizes its stiffness branch on
a section that omits **37% of the real EI**, span-averaged through the deflection
integral, so the wing uses only 59% of its deflection allowance and the adopted
cap is conservative by **1.60×**. On the real box the stiffness branch asks for
35.1 mm² and the **crippling floor at 75.0 mm² would govern — 17% below the
adopted 90.4 mm²**. Re-sizing is a design change that moves `lam`'s ply count,
`mfg`'s BOM and the weight statement, so **R-SD-STIFF-1** records it and does not
take it.

### 2.4 The downwash gradient — and the premise this report gave it was wrong

The previous revision of this report named the neutral-point band as the single
most consequential open number and said the whole difference was a tail height
`cav` assumed. **That premise does not survive `cav`'s own ladder**, and the
module says so plainly:

| Lever, one at a time, same lattice, same quadrature | dε/dα | Δ |
|---|---:|---:|
| Flat wake, tail height assumed −100 mm | 0.3830 | |
| Flat wake, tail height **from the loft** −105 mm | 0.3820 | −0.0010 |
| **Relaxed wake, same lofted height — ADJUDICATED** | **0.3627** | −0.0193 |
| Layers 1–2, handbook 2·a_w/(π·AR) | 0.3050 | |

**Fixing the tail height moved the gradient 0.3%. Fixing the flat wake moved it
twenty times as much.** The tail height was never the driver, and it is now a
lofted number rather than a free one.

The adjudicated value is a converged, banded, spanwise-averaged result rather
than a point: the wake relaxation is shown sweep by sweep and the last sweep
moved the gradient **0.07%**, so it is at a fixed point rather than stopped after
a budget; sampling the tail centreline alone would publish 3.5% high, so it is
averaged over 13 strips; and the band — **0.3546 to 0.3702** — is the *envelope*
of named model choices, not a quadrature of scatter, with one asymmetry stated
rather than hidden (refining the wing lattice is still climbing by 0.0018 on the
last doubling, and that drift is inside the band rather than under it).

**Adjudicated: dε/dα = 0.3627, neutral point 43.13% MAC.** The two neutral points
were 2.13 points of MAC apart; they are now **1.64**, and the whole band spans
0.44. Against the composed weight statement:

| Gradient | aft static margin | vs the 5% gate |
|---|---:|---|
| Handbook | 6.71% | closes by 1.71 |
| **Adjudicated lattice** | **5.07%** | **closes by 0.07** |
| Band low | 5.30% | closes by 0.30 |
| Band high (crown mount) | 4.86% | **misses by 0.14** |

**The closure is relaxed, and `cav` refuses to report it as comfort:** 0.07
points of MAC is **0.4 mm of CG travel** on a PDR-fidelity mass model. R-MASS-CG's
two sized closures — a further 2.9 mm of wing station, or 86 g of nose ballast —
are no longer *required* by this gradient, and the weight-control plan should
keep them priced. The band's high end is the crown mount, and that end is **a
drawing decision, not an unknown**: R-CAV-HT removes it for the price of a note.

**What is not fixed, and it is the first item on the outstanding list:**
`pd.DEPS_DA_VLM` is still **0.37972**, the superseded flat-wake snapshot, and
both `sd` and `mass` print their "on `cav`'s downwash" margins from it — 4.59%,
*below* the gate, against the adjudicated 5.07% *above* it. The error is
conservative, so nothing published is unsafe; but the package's headline
stability number is quoted against an aerodynamic model that has been superseded.

### 2.5 The first wing bending frequency, and why settling it made a finding worse

`sys` computed 12.74 Hz from a uniform cantilever on the caps-only **root** EI;
`flutter` computes **11.47 Hz** from a tapered FE beam with bending–torsion
coupling and a bottom-up 7.85 kg mass distribution. The adjudication is not a
split, and the reason matters: `sys` holds the root EI constant over the whole
semi-span, and the first bending mode carries its motion **outboard**, where the
real EI has fallen to 10% of the root value. Its answer sits **above the stiffest
credible section of the FE band**, so it is outside the shared uncertainty rather
than inside it.

**Published: f1 = 11.47 Hz, band 10.56 – 12.63 Hz.** `sys` has adopted it and
retained its own closed form as a labelled alternative.

**And the adjudication makes `sys`'s own aeroservoelastic finding worse, which is
the right outcome.** On the adopted frequency the two ways of keeping the control
loop out of the wing are: notch the rate feedback at 11.47 Hz, or hold the roll
loop below **2.29 Hz**. But **the roll mode itself is 2.93 Hz** — the cap is
**22% below the mode it has to control**, and a loop cannot control a 2.93 Hz
mode from 2.29 Hz of bandwidth. **The structural notch is therefore mandatory,
not one of two options**, and R-FCS-NOTCH-1 now centres it on 11.47 Hz with its
−3 dB width covering the whole band until a GVT replaces the band with a
measurement.

### 2.6 The wing-body fillet is already spent

D3-1 had sat as an orphan: `loft` listed a wing-body fillet as not closed and no
module owned it. `pd` resolves it by **accepting it, because the polar has
already charged for it.** The build-up uses Q = 1.00 at the wing–body junction,
which is Raymer table 12.6's **filleted** value; the unfilleted band starts at
1.10.

**So the fillet is not an improvement the programme may choose to make. Every
drag, power and radius number in this package is already conditional on it
existing.** Priced at the design cruise point: CD0 0.03102 and L/D 13.84 with it,
0.03251 and 13.52 without — **+0.00149 in CD0, −2.3% of L/D, and because Breguet
range is linear in L/D, the same −2.3% off the radius.** R-PD-FILLET makes it a
requirement on the loft.

This is the most useful of the eight orphan resolutions because it inverts the
question: the orphan was not a missing improvement, it was an **unbilled
dependency**.

### 2.7 The alternator nobody charged

Layer 1's Breguet gave the propeller the whole crankshaft and generated the
electrical load for free. `sys` and `prop` found it independently; **adjudicated
CONFIRMED**.

Layer 1's load was a three-item list — 75 + 74 + 12 = 161 W — inside a print
statement, so the three modules that needed it could not import it and all three
copied it. Both sides were wrong. The demand is **213.8 W continuous** (190.8 W
of equipment from `sys` plus **23 W of actuation from `dyn` that was in neither
count**) and 304.5 W at surge; the supply is not constant, giving about 224 W at
cruise rpm and 157 W in descent. The requirement at a 20% margin is **389 W** —
0.46 kg of hardware and **23% of cruise shaft power** taken before the propeller
sees any of it. Layer 1's un-charged 294 km was high by **19%**.

*Still open:* the EW payload that drives the terminal load has no specification.
`sys` assumes 130 W at 50% duty and says so, and that assumed duty is 65 W of the
282 W terminal figure. `pd` §4c records it as a **programme item, not a design
item** — the correct resolution, and one that names an owner rather than a fix.

### 2.8 The cavity drag, and the polar that was double-charged

Layer 1 charged the four semi-recessed stores at C_d 0.10, from Hoerner. `cav`
builds it up and gets **0.3648 — 3.6×** — on the argument that Hoerner's band
describes an *empty faired notch*. Layer 1 has adopted it; store parasite drag is
0.00751, **24.2% of the loaded CD0** and the second-largest item after the wing.

The loaded polar itself was this package's last unresolved disagreement and it
was **settled in layer 1's favour**, for a reason that was not a modelling
dispute: `cav.drag_polar_corrected()` builds the loaded polar on layer 1's
`stores=False` branch, which *used to be* a clean airframe and now carries `cav`'s
own adopted open-bay term. So `cav` was charging four **open cavities** on four
bays it then fills with stores, and on the return leg charging the open-bay
penalty **exactly twice**. Remove those and the residual is **+0.09%**, a
rounding. **Published: CD0 0.03102, L/D max 13.84 loaded.** A second artefact
went with it: `loft._layer1_geometry()` had become a no-op, so every "layer 1 box"
comparison in the package was **comparing layer 1 with itself**; restored, the
lofted body is worth **+2.8% of cruise L/D**.

**The caveat travels with the fix:** the cavity C_d replaces one estimate with
another, and the CFD-or-tunnel item is unchanged. What has changed is that the
old figure is now known to be at the wrong end of the range rather than merely
uncertain.

### 2.9 The store tumbles, and the mechanism published for it was wrong

Layer 2 attributed the whole tumble to an assumed 40 mm drag-line offset. `cav`
sets that offset to **exactly zero and the store still tumbles**, because the
centre of pressure of a finless bluff body sits at 7.6% of its length against a
CG at 50.5%, making C_m,α positive. **The offset changes when, not whether.**
`cav` also finds layer 2 **over-predicts the angular acceleration by 1.69×**.

Two requirements fall out that appear nowhere in the published material: the
store's controller must arrest the tumble **from a tumbling entry, not a benign
drop**, and there is a minimum release altitude. And the 6-DOF release adds a
failure layer 2 could not see: **simultaneous tandem release is unsafe** — the
pair converges to **0.287 m inside a 0.49 m contact diameter**, because the
forward bay sits in upwash and the aft in downwash so their drag histories
differ. **Minimum ripple interval 400 ms.** The abreast pair may be released
together and should be.

### 2.10 The reefing requirement, owned and closed

There is no flyable full-open parachute deployment, and the conclusion has
**strengthened against the aircraft**: the full-open crossing speed of 11.89 m/s
is now **12% below** the 13.53 m/s recovery-mass stall, where the same claim used
to read 21% *above* an 11.01 m/s stall. There is no speed at which the aircraft
is both flying and able to take a full-open canopy.

`rec` accepts the orphaned requirement explicitly and satisfies two of its three
parts from computation rather than choice: the **reefing ratio is solved** from
the infinite-mass bound at V_D, the **disreef delays** are each the largest area
the sizing bound permits at the speed the aircraft has actually reached, and the
**bridle** is sized at the peak. One stage does not close — under the stage-1
canopy the aircraft settles at 19.27 m/s against the 11.89 m/s it must reach, and
no delay fixes it because the constraint is a velocity — so the schedule is
**four stages, three reefed**, six cutters, **stage-1 sizing bound MS +0.15,
integrated peak MS +0.65**.

Two numbers the operator needs and nobody had: **minimum safe recovery altitude
114 m AGL** from a V_D upset (68 m from level cruise — the flight manual needs
both), and an **airbag stroke of 689 mm**, set not by the bag but by the airframe,
because a landing is a limit load and carries the same ×1.5.

**The residual is explicitly a test with an acceptance number rather than a
modelling gap:** the reefed drag-area law for a *cross* canopy has no published
source, because Knacke figure 5-72 measures solid flat circular canopies only.

### 2.11 The catapult — met, and the launch gate that still is not

The launch energy is **met**: 10,489 J against the 10,506 J layer 1's own mass
implies, −0.16%, nothing to be bought. This report once carried the launcher as
the binding constraint and **that was the +0.876 kg of §2.1 talking**; energy goes
as m², so a kilogramme the aircraft did not have cost 4% of a rail. What is left
is thin headroom — the frozen wing reaches layer 1's energy at **+0.04 kg** — and
the not-to-exceed mass would need **11,372 J, +8%**, so `mass` writes the
requirement at the NTE mass.

**The launch gate is a different matter and it does not close.** Layer 1 states
T/W ≥ 0.30 at launch mass and publishes a table of static thrusts that passes it.
On `prop`'s actual blade the thrust at the 20.05 m/s exit speed gives **T/W
0.156 — a 48% shortfall — and `prop` publishes it as a failure.** Its argument
that a static T/W is the wrong criterion for an aircraft leaving the rail at
1.2 V_s is sound, and its climb-gradient gate is met at 0.083 against 0.08 on a
standard day. **The point stands regardless: layer 1 publishes a pass against a
gate it does not meet.**

`ops` designs the rail — **6.05 m stroke, 71 mm bore, 30 L at 30 bar, 152 kg**,
MS +0.05 on layer 2's shoe — and finds layer 2 had fixed the stroke without
saying so, in the expression `v_to² / (2 × 5.0)`, where **5.26 m is the minimum at
constant force**. **Hot-and-high does not close** above **1,022 m density
altitude** — a sea-level field at 45 °C — and it is the *aircraft's* climb
gradient that binds, not the launcher's charge, which reaches 2,115 m. The cheap
fix, a bigger compressor, moves the wrong ceiling.

### 2.12 The largest signature is the aircraft's own radio

`sig` computes detection ranges in five channels from other modules' numbers:

| Rank | Channel | Range | Note |
|---:|---|---:|---|
| 2 | Visual, uncued search | 3.9 km | essentially overhead |
| 3 | Acoustic, ground microphone + FFT | 5.4 km | the 108 Hz exhaust firing tone |
| 4 | Radar, X-band counter-UAS, loaded | 11.3 km | stores aboard |
| 6 | Infrared, LWIR look-up | 21.4 km | skin against a 230 K sky |
| 7 | Radar, X-band, bays **empty** | 77.8 km | RCS rises 35 dB when the stores leave |
| 8 | RF, EW transmitter, wideband ESM | 113.8 km | 900 s of the sortie |
| 9 | **RF, C2 link, matched ESM** | **140.0 km** | **100% of the sortie** |

Four channels put detection between 4 and 21 km, the same order as the weapon
envelopes they would cue. The fifth is at 140 km, it is **passive** so it gives no
warning it has happened, it runs the whole sortie, and its **47.1 m TDOA CEP
beats the aircraft's own 100 m navigation requirement.**

Re-flown over the corrected 237 km radius — a 19% shorter exposed track —
per-sortie survival goes **4.48% → 6.39%**, +43% relative. **The conclusion is
unchanged, which is why it is worth reporting.** EMCON is still first on both of
`sig`'s cost rankings and still **weighs nothing**: +16.7 points of survival for
a minimum-power link, a duty plan and a steered antenna. There is a named source
of margin to pay for it — `sys` closes the C2 link at 690 km for a 237 km
mission, so **9 dB of EIRP is being radiated that the mission does not need** and
an adversary is intercepting for free.

*One caveat `sig` states rather than hides:* the RCS is physical optics and has no
standing at L-band. If that row is wrong by 10 dB it moves by less than a factor
of two and the ranking does not change; the RF rows do not depend on it.

### 2.13 Two that remain, and one number this report had wrong

**The engine cooling duct fails in the climb** (`install`). At full power, at
best-climb speed, on a +55 °C day — the engine's own published ambient limit,
where full power, low airspeed and hot air coincide — the duct delivers **38.1 of
91.4 g/s, 42%**, and the head metal reaches **295 °C against a 200 °C limit**. It
is not undersized: there is not enough ram pressure at 17.6 m/s to push 91 g/s
through any fin bank with the surface to do the job. The only fix inside the
envelope is derating to 85% in the climb.

**Two requirements cannot both be met, and `fcs` reports it rather than moving a
number.** `dyn`'s DYN-R2 asks for a pitch loop at 36.2 rad/s with 45° of phase
margin, and **no actuator of any bandwidth delivers it**: with the actuator
removed entirely the fastest loop holding 45° crosses at 34.63 rad/s, because
**11.91 ms of pure sensor and computer lag alone costs 25°** of the 135°
available. With the structural notch fitted there is no phase left at all.
`fcs`'s position is that DYN-R2 is a correct concern about the *rate* loop —
which the design meets by a factor of five — and an incorrect requirement on the
*attitude* loop, which does not damp the short period and needs to be slower than
it.

**A correction to this report.** The cross-audit quoted `install`'s bearing
optimism as 1.18×, and this report repeated it. **The correct figure is 1.40×**,
because bearing stress does not depend on the allowable, so the ratio of the
margins is simply the ratio of the allowables (0.714 = 1/1.40). The defect is
fixed: `install.BRG_ALLOW` now imports `sd.SIG_BRG_WET`, **no margin goes
negative** — the worst bearing margin moves +117.4 → **+83.6** — and the
governing case is unchanged.

---

## 3. What now fails, and by how much

Fourteen open failures. Each is a module's own published result, not a tuned one.

| # | What fails | By how much | Module |
|---:|---|---|---|
| 1 | Layer 1's catapult T/W ≥ 0.30 gate | **0.156** — a 48% shortfall; failed at the old mass too | `prop` |
| 2 | Engine cooling in the climb | 38.1 of 91.4 g/s (42%); head metal **295 °C** against a 200 °C limit | `install` |
| 3 | Hot-and-high launch | binding at **1,022 m** density altitude; the aircraft's climb gate binds before the launcher's charge | `ops` |
| 4 | Layer 2's implicit catapult stroke | 5.00 m against a **5.26 m** minimum at constant force | `ops` |
| 5 | Launcher growth margin | **+0.000 kg** at the load-out the launcher is sized for, because it is sized *on* it | `ops` |
| 6 | Catapult shoe fitting, as statically sized | **19 launches** against a 1,000-sortie life | `flutter` |
| 7 | Full-open parachute deployment | **does not exist at any speed** — 11.89 m/s is 12% below the 13.53 m/s recovery stall | `sd`, `rec` |
| 8 | Simultaneous tandem store release | 0.287 m separation inside a 0.49 m contact diameter; needs 400 ms ripple | `cav` |
| 9 | DYN-R2 vs structural protection | **incompatible**: no actuator of any bandwidth; 11.91 ms of lag costs 25° of 135° | `fcs` |
| 10 | Roll-loop bandwidth vs the wing | the 2.29 Hz cap is **22% below** the 2.93 Hz roll mode — **the notch is mandatory** | `sys` |
| 11 | Quantitative safety objective | 3.7 × 10⁻³ /h against an assumed 1 × 10⁻³ /h; 2.2 × 10⁻³ /h with the planning rule | `sys` |
| 12 | Systems compliance | 18 requirements: 6 analysis-only, 10 open, 2 do not comply, **0 complied** | `sys` |
| 13 | Store bay width / fuselage aft body | 4.6 mm short a side (14.0 mm with build stack); 15.35° worst generator against Raymer 12° / Hoerner 15° | `loft`, `mfg` |
| 14 | Store ejector | two-spring stack 3.45 mm against `cav`'s 1.92 mm allowance | `mfg` |

Two further items are **quantified findings carried as decisions not yet taken**,
which is different from a failure and is recorded as such: **R-PD-WING-1** (layer 1
is 0.825 kg light on the wing) and **R-SD-STIFF-1** (the spar is 1.60×
conservative on stiffness; re-sizing would take the cap −17%). They pull in
opposite directions on mass.

### The four live cross-checks are residuals, not open questions

A reader who counts them as unanswered will be misled, so each is stated:

* **A11** compares `sd.tip_deflection()` (125.0 mm) with `flutter`'s box FE
  (75.8 mm). Both are correct and they are *supposed* to differ — one is a sizing
  target read back from a bisection, one is a prediction. **The deliverable the
  check gated is closed** (§2.3); what it left behind is R-SD-STIFF-1.
* **B2** is the method disagreement between a handbook 2·a_w/(π·AR) and a
  relaxed-wake lattice, 19% apart. **The consequence is closed** — layer 2 imports
  the band, prints it, and its self-check asserts the gate clears on both ends —
  but only one of the two can be the number quoted, and that choice is not made.
* **D2** now measures a +7.0% residual between layer 1's adopted wing figure and
  `flutter`'s smeared box, having been +11.5%. It is conservative in the direction
  that matters, and it was **proved** not to move the spar.
* **D3** lists eight orphaned requirements for which the checker **has no
  mechanical test** and records them so the list stays reproducible. **All eight
  have been resolved inside the modules** — `pd` §4c (fillet, z/y coordinates,
  belly width, EW payload), `rec` §3 (reefing), `ops` §13b (fire, vibration),
  `lam` (rib pitch and skin buckling). The orphan *list* is closed; the checker
  cannot see it.

### One stale value, and it is the first thing to fix

The previous revision of this report recorded four modules whose summary prose
contradicted their own tables. **All four are fixed, and fixed properly** — each
now branches on the computed test rather than asserting. A search-bracket defect
surfaced with them and was corrected: `prop`'s highest altitude holding cruise is
**3,896 m, not the 2,999 m** it used to print, which was an artefact that read as
a 1 m shortfall against the cruise altitude.

What remains is smaller in count and worse in kind. **`pd.DEPS_DA_VLM` is a stale
*number*, not stale prose**: it is 0.37972, the superseded flat-wake snapshot,
and `sd` and `mass` both compute their "on `cav`'s downwash" margins from it. The
package therefore publishes **two different aft static margins on the same
nominal model — 4.59%, below the gate, and 5.07%, above it.** It errs
conservatively, and `sd`'s accompanying text still attributes the disagreement to
a tail height `cav` has since shown is worth 0.3%. It should be the first thing
corrected.

---

## 4. The cheapest tests that remove the largest uncertainties

Items 1–4 are free and are analysis or drawing notes, not tests.

1. **Propagate `cav`'s adjudicated gradient into layers 1 and 2** and re-issue the
   static margin once. It removes the package's last stale value and the two
   conflicting margins that come with it.
2. **Decide whether the neutral point is the handbook form or the lattice.** The
   consequence is closed; the choice of instrument is not, and 19% is too wide to
   leave as a band in a published margin.
3. **Adopt R-CAV-HT and R-PD-FILLET as drawing notes.** Both are free, both are
   what the loft already draws, and between them they are worth 0.21 points of
   static margin and 2.3% of radius. The fillet in particular is not optional —
   the polar has already spent it.
4. **Take, or explicitly decline, R-PD-WING-1 and R-SD-STIFF-1.**

**Then the measurements, ranked by uncertainty removed per unit of cost.**

5. **Dyno map.** Worth **69 km of published radius — 38% of the 183–252 km
   band** — and larger than every other correction in `mass`'s ladder put
   together. **The single highest-value test in the package.**
6. **Weigh and swing a real store.** `cav` and `sd` now agree on the pitch
   inertia and both figures rest on an assumed internal breakdown. The tumble, the
   400 ms ripple interval and the minimum release altitude rest on them. **Still
   the cheapest test on the list, and it has not moved since the first version of
   the ledger.**
7. **Ground vibration test.** It now has four named consumers and an acceptance
   band waiting for it: `flutter`'s modal model, the notch centre and width
   (11.47 Hz over 10.56–12.63 Hz, R-FCS-NOTCH-1), `fcs`'s aeroservoelastic gain
   γ, and the `lam`/`flutter` GJ disagreement.
8. **Propeller map or whirl rig** (R-PROP-2), which collapses the other half of
   the performance band and is what the launch gate is argued on.
9. **Build the first article and measure its tip deflection** (R-FL-A11-1). It is
   the only thing that fixes the ±45 skin's chordwise restraint between its two
   bounds, and it narrows the proof-test band from 43% wide to ±8%.
10. **A hot-and-high re-run of the cruise point and the launch case.** V_c and the
    launch gradient were both derived on a standard day; `ops` already finds the
    launch fails at 1,022 m, and on `prop`'s model the service ceiling is 90 m
    above the cruise altitude. Neither has an owner and both are arithmetic on
    models that already exist.
11. **Weigh every part at first article** and substitute — 15% of the empty mass
    is still an estimate and nothing has been on a scale — and then **the
    334-coupon allowables programme**, of which none is cut. That is the expensive
    one, and it is what converts the structural package from a design into a
    substantiation.

**Free, and not a test at all:** an EMCON concept of operations. The largest
single survivability improvement available to this aircraft, it weighs nothing,
`sys` is carrying 9 dB of unused link margin to pay for it, and it belongs to no
module of this package.

---

## 5. What this package is, and is not

**It is** a preliminary and early-detail design package for a 52.22 kg
catapult-launched UAV, comprising sixteen analysis modules that run, exit 0,
self-check, print their own reports and are byte-reproducible run to run. All
four gates are green: the build runs 32 of 32 steps and writes 16 pages, the test
suite passes 50 of 50, 200 of 200 provable claims verify against live imports,
and 48 of 52 cross-module checks agree with the four residuals enumerated above.
Every number in every report is computed by the file that prints it. Where a
module could only state a requirement honestly, it states one with an acceptance
number rather than a computed margin. Where a design requirement had to be
*reduced*, the reduction is published as a reduction. And where two modules
disagreed, the settlement wave adjudicated from computed models — an identical FE
with only the section changed, a wake relaxed sweep by sweep to a fixed point, a
skin region table read against the part it was supposed to cover — rather than
splitting the difference.

**It is not** a certified design, a flight-proven design, or a substantiated one.

**No allowable in this package has a measurement behind it.** Every material
property, every knockdown and every structural margin is a handbook mean through
an assumed chain, and `lam`, which owns them, says so: *until the coupon
programme runs, this is a design, not a substantiation.* There is no dyno map, no
propeller map, no measured cylinder-head temperature, no shaker, no ground
vibration test, no tunnel entry, no CFD solution, no drop test, no weighed part,
and no flight. **The analysis and integration effort is largely done; the
verification effort is entirely undone**, and the ledger's percentage counts the
former.

**Some limits are limits of analysis, not gaps in it, and the package now says
which.** The ±45 skin's spanwise modulus is **bounded and not single-valued** —
the restrained and free bounds differ by 2.7× — and no analysis closes it, which
is why the proof-test band is 43% wide on the first article and why the first
article's own measurement is what narrows it. The cavity C_d is a build-up
replacing an estimate, and the tunnel item is unchanged by it. The store's mass
properties are assumed at both ends of what is now an agreement. The RCS is
physical optics and is not valid at L-band. The threat laydown is a scenario, not
a property of the aircraft, and two of its terms are stated because nothing here
can compute them.

**The fidelity labels are per-discipline and they are honest.** Configuration and
geometry are at a fidelity a shop could work to if the reopened dimensions were
closed — but the aft body fails its separation criteria, the store bay is short,
and the wing station has moved twice for balance with nothing redrawn. Structures
now have one published prediction, one acceptance band and one ATP line that
judges against it — on **allowables nobody has measured**. Flight control meets
its stability standard at every condition it evaluates, on **linear models at
trim points**, against a *wing* mode because no layer has fuselage, fin or
tailplane modes. Vehicle systems records **18 requirements of which none is
complied**, because analysis is not compliance. Manufacturing data is content
without sheets: a drawing tree, GD&T callouts, stack-ups, a BOM, tooling, an
operations list and a complete ATP — and **no CAD model and no drawing**.

**Two cautions specific to this revision.** First, **balance and not mass is what
runs out first**: the not-to-exceed table allows 2.15 kg of growth and the CG
envelope allows 0.225 kg of it at the empennage on layer 2's neutral point and
essentially none on the lattice. The composed statement clears the aft gate by
**0.07 points of MAC — 0.4 mm of CG travel** — on a PDR-fidelity mass model, and
`cav` refuses to call that comfort. Every margin in this report is quoted at a
balance with no room left in it. Second, **the package's remaining bookkeeping
risk is one stale constant.** The cross-layer double count that dominated two
revisions ago was fixed as a class with a self-check that stops the file on the
next upstream adoption; the four stale summaries of the last revision are fixed
and now branch on the computed test. What is left is `pd.DEPS_DA_VLM`, a number
that has been superseded and is still being printed. It is conservative, it is
one edit, and it is the first thing on the list.
