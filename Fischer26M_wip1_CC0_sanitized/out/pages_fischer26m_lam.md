<a id="fischer26m-lam"></a>
<!-- page: /chapters/fischer26m-laminates.html | slug: fischer26m-laminates -->

```yaml
id: "F.M-LAM"
title: Fischer 26-M — Laminate Design and Layup Schedules
cluster: FISCHER26
source: /chapters/fischer26m-laminates.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.M-FLUT", "F.M-REC", "F.M-INST", "F.BM", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.M-MFG"]
status: reference
trl: 2
```

## Fischer 26-M — Laminate Design and Layup Schedules

*Source page:* `/chapters/fischer26m-laminates.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-LAM

*Summary:* The material system, classical lamination theory written from scratch and verified against a textbook case, design allowables and the coupon programme that would produce them, ply-by-ply stacking sequences for thirteen primary parts with a margin against each owning module's load, the shop rules a laminator needs, and a mass roll-up built from areal weights. Computed by `fischer26m_lam.py`; this page is generated from it.

> **KEY TAKEAWAY:** Turning layer 2's equivalent **areas** into real **laminates** moves mass, and where it moves is not uniform. The ply-built primary structure comes to **17.35 kg against layer 1's 17.47 kg budget** for the same three rows — **-0.13 kg, 0.99×** — but that total is a *cancellation between rows, not a margin*: the **wing overruns by 0.98 kg (1.13×)** while the fuselage and empennage come in light. Carried, MTOW goes 52.22 → **52.10 kg**. The cause is not conservatism: a spar cap is only 71% zero-degree once it is buildable, so its axial modulus is **71.5 GPa, not the 95 GPa** layer 2 sized an *area* against — and the same stiffness then needs **+38% more cap area**. Two further items appear in no mass statement anywhere in the package: **1.26 kg of aileron balance lead** that `flutter`'s own requirement demands, and a **5 mm fuselage shell that is thick because of a geometric stack-up in layer 1**, not because anything loads it. Nothing here is tuned to fit.

### 1. The material system is chosen by an upstream analysis, not a catalogue

`install` puts the engine bay at **95 °C** at the cooling-air exit against an as-laid room-temperature-cure service limit of **45 °C**, and made an 80 °C post-cure a *tooling requirement* to reach **85 °C**. A resin that cannot be post-cured is therefore ruled out for the whole airframe by an analysis in another module. The form is hand wet layup under vacuum bag, room-temperature gel, 80 °C post-cure.

The lamina is **derived, not quoted**. Fibre volume is back-solved so this file's E₁ equals layer 2's own `E_UD`:

| | Value | Route |
|---|---|---|
| Fibre volume fraction V_f | 0.4504 | back-solved from E_UD 95 GPa at η_wave 0.90 |
| E₁ | 95.00 GPa | rule of mixtures — equals layer 2's E_UD by construction |
| E₂ | 6.37 GPa | Halpin–Tsai, ξ = 2 |
| G₁₂ | 2.85 GPa | Halpin–Tsai, ξ = 1 |
| ν₁₂ | 0.318 | rule of mixtures |
| Cured ply density | 1,414 kg/m³ | at 2% voids |
| UD ply thickness | 0.296 mm | t = FAW/(ρ_f·V_f) from 240 gsm |
| Twill ply thickness | 0.247 mm | from 200 gsm cloth |

Two independent routes agree on the ply: the derived 0.296 mm lands **1.3%** from layer 2's asserted wet-layup value of 0.30 mm. They do **not** agree on density: layer 2's 1,500 kg/m³ is **+6.1%** on the fibre volume its own E_UD implies, so every laminate mass in layers 2–3 is that much heavy before a layup is drawn.

### 2. Allowables — typical mean in, a named chain, design values out

Layer 2 states six numbers and says a build must substitute B-basis data. This is that substitution, done as far as it can be without coupons.

| Mode | Mean MPa | Design MPa | Layer 2 sized with | Verdict |
|---|---|---|---|---|
| X_t | 1,200 | **695.2** | 550 | layer 2 21% conservative |
| X_c | 700 | **277.5** | 340 | layer 2 **+23% optimistic** |
| S₁₂ | 60 | **25.6** | 45 | layer 2 **+76% optimistic** |
| ILSS | 50 | **22.7** | — | `install` quotes 30 MPa with no coupon behind it |

The +23% error on compression **does not move the spar**, because the cap is a stiffness structure — it moves the *margin*, from 0.49 to 0.21. That is the useful shape of the finding: an optimistic allowable that changes no dimension still changes what you are allowed to claim.

**The programme that replaces all of it:** 334 coupons across 36 panels, by ASTM standard, condition and specimen count — D3039, D3410, D6641, D3518, D5379, D2344, D7136/D7137, D5961, D5528/D7905, D2584/D3171, D7028, and a fourteenth panel that is not a strength test at all: an unsymmetric [0₄/90₄] coupon whose room-temperature curvature back-solves the **stress-free temperature**. Section 3 shows why that one matters.

### 3. CLT, verified before it is used

Written from scratch in pure standard library — Q̄, A/B/D, engineering constants, hygrothermal resultants, first- and last-ply failure by **both** maximum strain and Tsai–Wu. It reproduces the published T300/5208 case (Jones, *Mechanics of Composite Materials*, 2nd ed.) to better than 1% on every quantity, including the [±45]s Poisson ratio of 0.75 (computed 0.747) that makes an angle-ply laminate counter-intuitive. `selfcheck()` asserts that and 49 further internal-consistency statements — 56 in all: [0]ₙ must reproduce the UD lamina exactly, a balanced symmetric laminate must give **B = 0 and A₁₆ = A₂₆ = 0**, an unsymmetric [0/90] must give **B ≠ 0**, recovered ply stresses must integrate to the applied running load, a ply drop must conserve N_x, and the masses must sum at three levels.

**Residual stress exists before the aircraft flies.** Cooling a quasi-isotropic laminate 60 K from the post-cure gives a peak transverse stress between **15.0** and **33.3 MPa** depending on whether chemical shrinkage is counted — against a mean transverse strength of 40 MPa. At the −40 °C cold coupon condition the bounds are 30.0 and 48.3 MPa — they **straddle transverse microcracking** at a mean Y_t of 40 MPa. Which side the airframe is on is decided by the stress-free temperature, which nobody has measured. Until then, cross-plied laminates on this aircraft are assumed to microcrack cold, which makes a toughened resin a requirement and puts thermal cycling in the qualification plan.

### 4. The wing, ply by ply

**Spar cap** — 14 plies, 4.144 mm, symmetric and balanced, 71%/29%/0% in 0/±45/90. Layer 2 asks for an *area* of 90.4 mm² working at 95 GPa. A cap is a laminate, and a laminate that is 100% zero-degree cannot be built — it splits when handled, has no transverse strength at the ply drops, and leaves nothing to cover a dropped ply with. The ±45 pair on each face pays for those three things in thickness:

| | Value |
|---|---|
| Required axial stiffness E·A | 8.59 MN |
| Delivered E_x·t·w | 8.89 MN |
| Laminate axial modulus | **71.50 GPa** (not 95) |
| Built cap area | 124.3 mm² vs layer 2's 90.4 mm² |
| Penalty | **+38% in area** |
| Compression margin at ultimate | MS 0.04, Tsai–Wu governs |

**The taper is a ply-drop schedule, not a curve.** Layer 2's own deflection integration tapers the cap as A(y) = A_root·(M/M_root)·(h_root/h), floored at 25%. Read from layer 2 and converted to a 0-ply count, that is **2 internal drops per cap per semi-span** at y/(b/2) = 0.215, 0.355, plus 2 plies that run to the tip closeout and are not drops. Every rule is checked, not asserted: the ramp is 1:20 = 5.9 mm of run per 0.296 mm ply; the dropped ply sheds its load through the resin at **11.0 MPa against an ILSS of 22.7 MPa, MS 1.07**; the internal drops are 350 mm apart against a 5.9 mm stagger requirement; and the ±45 covers are continuous root to tip so every termination is buried.

**Shear web** — 4 twill plies at 45°, 0.99 mm, sized by the largest of shear strength (0.73 mm), layer 2's minimum gauge (0.90 mm) and **orthotropic** shear buckling (0.99 mm). Applied N_xy 18,707 N/m against a critical 23,792 N/m — **MS 0.27**. Twill laid at 45° is balanced *within the ply*, so any ply count is balanced and symmetric and layer 2's 3-ply minimum does not have to become four.

**Skin, and the GJ `flutter` depends on.** A solid 2-ply skin closes the cell but fails upper-surface panel buckling between ribs by a factor of 53. The fix is a 3.0 mm core, which buys bending stiffness at almost no fibre cost and leaves G·t identical: MS goes -0.98 → **1.45**. Bredt–Batho on the root cell with G·t taken as the laminate A₆₆ gives **GJ 36.80 kN·m²** against the **47.17 kN·m²** `flutter` assumed — a **22% shortfall**, because `flutter` used a netting shear modulus on the full skin thickness and the real laminate loses tow crimp and puts zero-shear core between the faces. Re-running `flutter`'s own solver with the delivered GJ moves the flutter speed from 311 to 275 m/s against a 44.0 m/s requirement (6.3×): **the shortfall is real and it is harmless**, and the fix if it ever bites is one line of the schedule — [±45]s UD faces in place of the twill box skin give 2.6× the A₆₆ at +140% on the fibre mass of the skin, and it is not taken.

**The mass balance is the wing's biggest surprise.** Computed from *this* aileron's plies, the surface CG sits 42.7 mm aft of the hinge, a static unbalance of 9.65 g·m. On `flutter`'s own 15.4 mm arm that needs **628 g of lead per aileron** — 17% of layer 1's entire wing budget, in two ailerons, appearing in no mass statement in the package. It fits in the nose spar (55.4 cm³ of 449.1 available). A 50 mm balance **horn** would do the same job for 193 g per side.

### 5. Fuselage, bay, fittings and firewall

**The shell is minimum gauge, and its thickness is not a structural result.** Layer 1's width closure — 2·store_W + keel + 2·SKIN_T = 430 mm — fixes SKIN_T at 5 mm with the payload fitting *exactly*, so the shell gets 5 mm and the core is whatever two faces leave (4.01 mm). Against the only two loads anything puts into it — 4,285 N/m from the ultimate tail load on its arm, and the engine-mount shear flow `install` computes — the margins are **+36** and **+147**. Sizing it by strength would give a shell you could put a thumb through.

**The store bay** is a 840 × 380 mm hole in the bottom of a loaded shell. Shear round the hole crosses the two side walls at 759 N/m (laminate R 82); the bending the missing bottom skin used to carry goes into two UD edge longerons, which are **column-buckling critical between frames, MS 0.46**, not strength critical. Every cutout corner gets a radius ≥ 5× the shell thickness and a 4-ply ±45 doubler carried 40 mm past it: a square corner in a cored shell is a delamination starter, not a stress raiser.

**Sonic fatigue.** `cav` computes 128 dB OASPL in the open cavity with Rossiter tones at 32, 74, 117, 159 Hz; the bay wall panel's fundamental is 731 Hz, **above every tone**, which is the check that matters — a coincidence there is how bay doors crack. The single-cycle R is enormous and means nothing; the honest output is a **requirement**: survive that OASPL for the design life with no detectable delamination growth, demonstrated on a progressive-wave-tube or siren test.

**Joints are not bearing-critical.** `rec` sizes its pickup pads on bearing alone and gets 0.51 mm; with **bypass and pull-through** in as well the same pad is 2.37 mm. Bearing is rarely the critical check on a thin laminate joint. The wing-root pad-up is bisected against the **bearing/bypass interaction**: 28 plies, 8.29 mm, R_brg + R_byp = 0.98, MS 0.02.

**The firewall is the one laminate on this aircraft that does not close.** Mechanically it is barely loaded: the worst per-bolt case over all of `install`'s load cases would justify a 2.37 mm pad. **What sizes it is temperature**, and no stacking sequence fixes a resin: the bay is **10 K above** the post-cured service limit `install`'s own requirement buys. The part becomes an 6-ply **E-glass** panel plus a 0.4 mm CRES 321 fire barrier (686 g total) — glass because it keeps more stiffness above T_g, is not galvanically active against the steel barrier and the stainless fasteners, and is not conductive across the engine bay. But that panel is the **same epoxy with the same limit**, and so is the carbon structure behind it. Three ways out are named — ventilate the bay below the limit (an `install` cooling requirement), build the forward airframe in a 120 °C-cure high-T_g system (a second material qualification), or insulate (mass in no budget). **This module cannot choose between them, and the 10 K is stated as open, not tuned away.**

### 6. Shop rules, each with a number behind it

| Rule | Number | Where it comes from |
|---|---|---|
| Ply-drop ramp | 1:20 = 5.9 mm per ply | ILSS at the ramp, MS 1.07 |
| Drop stagger | ≥ 5.9 mm | 20·t_ply |
| Edge distance / pitch | e/D ≥ 3, s/D ≥ 4 | CMH-17 vol.3 practice |
| Bolt/laminate ratio | 0.5 ≤ D/t ≤ 3.0 | below, the bolt bends in the hole; above, the laminate is a shim |
| Core ramp | 3:1 → 9.0 mm run on 3.0 mm core | machinability, **not** any of its three margins |
| Bondline | 0.20 mm controlled | enters shear-lag as 1/√t — the most load-bearing tolerance in the file |
| Scarf repair | 1:20 | the adhesive alone would allow 1:5.5; the taper is the ply-drop rule run backwards |
| EMI bond resistance | ≤ 2.5 mΩ | a requirement with a milliohm meter behind it |

**Free edges.** CLT has no σ_z, so section 6.3 is an order-of-magnitude screen using the Pipes–Pagano scaling: it says *which* interface is the delamination starter, not what the stress is. The worst on this aircraft is the spar cap at **1.68 MPa** across the −45/0 interface, MS 12.5 against ILSS. A ±45 twill web shows **no free-edge driver at all** — a balanced woven ply has zero shear coupling, so no ply wants a different transverse strain from its neighbour. That is a real property of the choice of *form*.

**The one bonded joint that had to be designed.** An elastic lap has a *ceiling*: as the overlap grows the ends saturate and the peak shear tends to P·λ/2, so past that length more overlap buys nothing. The tail boom's root moment (590 N·m) is a running load of **209 kN/m**, and against the bare 5 mm shell the ceiling is **48 MPa against a 30 MPa adhesive — no overlap closes that joint**. 4 UD plies in the socket raise E·t from 33 to 145 MN/m, drop the ceiling to 29.7 MPa and close it at a 71 mm socket for 22 g. **The fix is stiffness, not length.** Every other bondline on the aircraft is governed by the 30·t practice minimum, not by shear-lag.

**Lightning is not claimed.** The shell's computed in-plane conductivity is 14,076 S/m — a sheet resistance of 72.0 mΩ/sq against 29.0 µΩ/sq for the same gauge of aluminium, **2,486× worse**. There is no mesh, no diverter and no bonded metallic path. The honest consequence is an **operating limitation in the flight manual**, not a margin: VMC only, no operation in or near convective cloud. If a requirement later demands protection, the cost is computable now — 73 g/m² expanded copper foil over the loft's 2.43 m² is 177 g plus resin and straps.

**Damage tolerance.** The allowable damage limit is computed, not quoted: a delamination is harmless until the sub-laminate over it buckles, so the ADL is the diameter still stable at each part's own ultimate strain.

| Part | ε_ult µstrain | ADL diameter | Scarf patch diameter |
|---|---|---|---|
| spar cap | 2,326 | 27.2 mm | 193 mm |
| wing skin face | 2,326 | 11.3 mm | 31 mm |
| fuselage shell face | 130 | 47.9 mm | 87 mm |

Three repair categories and no fourth: within the ADL, record and fly; beyond it in a skin, a 1:20 scarf repair with an 85 °C post-cure; **any** damage in a spar cap, a root-joint pad, the catapult pad or a recovery pickup pad is **not repairable — replace the component**, because a scarf repair restores a fraction of strength through a bondline nobody can inspect and none of those four has the margin to spend on it.

### 7. The mass roll-up, and it does not close

Every mass below is an areal weight times an area, or a laminate density times a volume. Nothing is a fraction of anything.

| Group | Ply-built | Layer 1 budget | Delta |
|---|---|---|---|
| Wing (box 6.89 + servos 0.17 + lead 1.26) | **8.32 kg** | 7.34 kg | 0.98 kg (1.13×) |
| Fuselage (shell 3.97 + frames, keel, bay, pads, firewall) | **6.53 kg** | 7.24 kg | -0.70 kg (0.90×) |
| Empennage and boom | **2.50 kg** | 2.90 kg | -0.40 kg (0.86×) |
| **Total** | **17.35 kg** | **17.47 kg** | **-0.13 kg (0.99×)** |

**Adjudicating `flutter`.** `flutter` builds the same wing bottom-up from a *smeared* box — a 2-ply skin at a netting shear modulus, a rear web it added, a 12% bond allowance — and gets 7.85 kg. This module builds it from plies and gets **6.89 kg for the box**, -12% against `flutter`, and then adds the servos `flutter` assumed and the balance lead `flutter`'s own requirement demands. On the tail the two routes **agree**: 2.51 kg smeared against 2.50 kg from plies, both about **0.9× the budget**. Two independent methods saying the same thing is the useful part.

**Where the fuselage mass sits, 0.70 kg under its budget.** 3.97 kg of the 6.53 kg is the shell, and its thickness is a *geometric* stack-up in layer 1, not a load. The same four faces with no core weigh 1.395 kg/m² against 1.716: a solid minimum-gauge shell is **0.74 kg lighter** and still passes both loads, at the cost of impact resistance — and of reopening the 430 mm width closure that the payload fits into with zero to spare. That is a layer 1 decision, not a laminate one.

**What it does to the aircraft.**

| | Now | With the delta carried |
|---|---|---|
| MTOW | 52.22 kg | **52.10 kg** (-0.2%) |
| Wing loading | 20.89 kg/m² | 20.84 kg/m² |
| Stall speed | 16.72 m/s | 16.70 m/s (-0.1%) |
| Root bending at n_ult 7.07 | 1,721 N·m | 1,716 N·m |
| Catapult energy | 10.5 kJ | 10.5 kJ (-0%) |
| Cap area the deflection limit demands | 90.4 mm² | 90.2 mm² |

One turn of the mass spiral moves another 3 g of cap — 2.2% of the roll-up delta — and converges, in whichever direction the delta points. At a fixed 52.22 kg MTOW the 0.13 kg is worth 0.0 of the four stores or 0.03× the whole mission fuel. **It is not banked here.** The net is only net because two rows came in light; the wing row still overruns by **0.98 kg**, and this roll-up is primary structure only — no fasteners, no systems installation, no wiring, no fairings, all additive. **1.61 kg is recoverable** — 0.87 kg on a balance horn and 0.74 kg on a solid shell — and both reopen decisions above this module. Nothing is tuned away.

### 8. Upstream findings — seven, and nothing upstream is edited

1. **`fischer26m_sd.py:161` vs `:336`** — `MIN_PLY` is bound twice at module scope: 0.30 mm wet-layup, then silently re-bound to 0.30 mm prepreg 175 lines later. **The second binding wins**, so every importer sees the prepreg value in a file whose own material block rules prepreg out. It bites twice inside `spar_size()`: minimum gauge becomes 0.90 mm instead of 0.90 mm, and the web rounds to 1.20 mm instead of **1.20 mm**. This module uses neither literal — its ply thickness is derived from a purchasable areal weight, and lands 1.3% from the wet value and 1% from the prepreg one, which is independent evidence about which was meant.
2. **`fischer26m_sd.py:114`** — `E_WEB` = 15 GPa is not a ±45 laminate modulus. CLT on this material gives **10.29 GPa**; layer 2 is +46%. The web is buckling-critical and t ∝ E^(−1/3), so the correct thickness is 1.134× layer 2's: 1.17 → **1.33 mm**.
3. **`fischer26m_sd.py:396–404`** — an isotropic shear-buckling formula applied to an orthotropic laminate using its *in-plane* modulus. At the adopted thickness layer 2's form gives 11,129 N/m against the orthotropic 23,792 N/m — **-53%**. Buckling is a bending instability and wants D₁₁/D₂₂/D₆₆. Findings 2 and 3 push **opposite ways**, which is why the layer-2 web does not look wrong: it is wrong twice.
4. **`fischer26m_sd.py` `spar_size(M_ult, V_ult)`** ignores `M_ult` in the branch that governs. A_stiff is **identical** for M_ult, 2·M_ult and 10·M_ult (90.4 mm² in all three), because the bisection calls `tip_deflection()`, which re-derives its loads at the module-level MTOW. The cap only moves when strength eventually overtakes a stiffness number computed for a different aeroplane (180.8 mm² at 2·M_ult, driver *stiffness*). §7's mass spiral therefore has to be closed in closed form.
5. **`fischer26m_sd.py:116`** — `RHO_CFRP` 1,500 kg/m³ against the 1,414 kg/m³ the file's own E_UD implies: **+6.1%, conservative**. Correcting it would make the budget *harder* to meet, so §7's roll-up is not inflated by it.
6. **`fischer26m_sd.py:510` vs `fischer26m_rec.py:1306`** — two bearing allowables for the same kind of joint: 350 MPa in a report line with no constant behind it, and 250 MPa named and qualified *wet-laid*. They disagree by +40% and the higher is a prepreg number. This module imports `rec.SIG_BRG_WET` everywhere; ASTM D5961 settles it.
7. **`fischer26m_rec.py` `E_OVER_D` = 2.0** is applied to a carbon pad as well as to the aluminium lug. It is **right for the lug** — `rec.SIG_AL_BRG` 890 MPa is an MMPDS 7075-T651 bearing allowable *tabulated at* e/D 2.0, so the two must move together and this module does not import it. It is **wrong for the pad**: `recovery_mass()` charges each pickup pad over a 6D × 4D envelope, i.e. w/D 4, where CMH-17 vol.3 wants e/D ≥ 3 and w/D ≥ 6. §6.2 shows every pad still closing its bearing/bypass interaction at the lug's ratio, so this is a **mass** finding, not a strength one — the forward pad needs 62.2 cm² against the 8.6 cm² charged.

### 9. What this closes, and what it does not

**Closed:** a material system chosen against an upstream thermal constraint with the lamina derived from constituents; CLT verified against a textbook case before use; ply tables for thirteen primary parts with symmetry, balance, stiffness, both failure criteria and a margin against each owning module's load; the cap taper as a drop schedule with ramp, stagger and an interlaminar check; shop rules with numbers; an allowables programme of 334 coupons; and a mass roll-up built from areal weights.

**Not closed:** **the mass** (-0.13 kg over, stated and not tuned); **the firewall** (10 K past its resin limit, three ways out and none of them this module's to choose); **every allowable** — not one coupon has been cut, so every margin here is against handbook means through an assumed knockdown chain, and this is a design, not a substantiation; the **GJ disagreement** with `flutter` (0.78×, quantified and harmless at this margin, open until a GVT); and the **production package** — drawings, GD&T, BOM, tooling, ply nests, assembly, inspection and ATP belong to module `mfg`, which consumes these schedules.

### 10. Data provenance

**CALCULATED**, by `fischer26m_lam.py`, deterministic, re-runnable, pure standard library — the Gauss–Jordan inverse, the CLT, the Halpin–Tsai micromechanics, the Volkersen shear-lag and the orthotropic buckling closed forms are all written in the file, and every load is the return value of the layer-1/2/3 function that computed it. Methods are classical and named: rule of mixtures and Halpin–Tsai for the lamina, Jones/Tsai–Hahn for CLT, Tsai–Wu and maximum strain for failure, Whitney for orthotropic plate buckling, Volkersen and Hart-Smith for bonds, CMH-17 vol.3 for bolted joints, AC 20-107B for damage tolerance. Fidelity limits are stated where they bind: CLT has **no free-edge stress field, no through-thickness stress, no delamination growth law and no notch-size effect**, and the lamina allowables behind every margin are handbook means, not measurements. **No 26-M has been built, no coupon has been cut, and nothing on this page is a substantiation.**

<details>
<summary>Full calculator output</summary>

```
============================================================================================
FISCHER 26-M — LAMINATE DESIGN AND PLY-BY-PLY LAYUP SCHEDULES
============================================================================================
  Layer-3 module `lam`. Turns layer 2's equivalent AREAS into stacking
  sequences, with classical lamination theory behind every one, and
  reports the mass that comes out rather than the mass that was budgeted.
  Loads, geometry and allowables imported from: pd, sd, flutter, rec,
  install, cav, loft. Nothing in this file is a copied literal.
============================================================================================
1. MATERIAL SYSTEM — constituents in, lamina out
============================================================================================
  FORM      hand wet layup, vacuum bag, room-temperature gel, 80 C / 8 h post-cure
  FIBRE     standard-modulus PAN carbon, T700S class: E_f1 230 GPa, rho 1800 kg/m^3,
            sigma_fu 4900 MPa   CITED, manufacturer data sheet
  RESIN     amine-cured laminating/infusion epoxy: E_m 3.2 GPa, nu 0.35,
            rho 1150 kg/m^3, linear cure shrinkage 0.6%

  THE RESIN IS CHOSEN BY AN UPSTREAM ANALYSIS, NOT BY A CATALOGUE.
    `install` puts the engine bay at 95 C (cooling-air exit) against an as-laid
    room-temperature-cure service limit of 45 C (Tg - 20 K), and made an
    80 C post-cure a TOOLING REQUIREMENT to reach 85 C. A resin that cannot be
    post-cured is therefore ruled out for the whole airframe, not just the
    firewall — and 85 C is still 10 K SHORT of the bay. Section 4.11 carries that.

  FIBRE VOLUME FRACTION IS NOT ASSUMED — it is back-solved so that this
  file's lamina E1 equals layer 2's E_UD exactly:
    E1 = eta_wave*Vf*E_f1 + (1-Vf)*E_m = 95 GPa  with eta_wave 0.90  ->  Vf 0.4504
    Layer 2's note says wet layup reaches 45-50% fibre volume: 45.0% is inside it.

  DERIVED LAMINA (micromechanics, nothing typed)
    E1  (rule of mixtures)                      95.00 GPa   = layer 2's E_UD by construction
    E2  (Halpin-Tsai, xi = 2)                    6.37 GPa
    G12 (Halpin-Tsai, xi = 1)                    2.85 GPa
    nu12 (rule of mixtures)                     0.318
    nu21 = nu12*E2/E1                          0.0214
    alpha_1                                     0.628 um/m.K
    alpha_2                                     44.10 um/m.K
    cure shrinkage strain, 1 / 2                 -100 / -3297 ustrain
    cured ply density (2% voids)               1413.9 kg/m^3
      layer 2 uses RHO_CFRP = 1500 kg/m^3, which is +6.1% on this.
      Layer 2's density is CONSERVATIVE for the fibre volume its own E_UD implies;
      every mass in layers 2-3 is therefore 5.7% heavy before any layup is drawn.

  PRODUCT FORMS — a ply is a purchasable areal weight, and the cured
  thickness is DERIVED from it: t = FAW / (rho_fibre * Vf)
    form                               FAW g/m^2  t_cured mm  cured kg/m^2
    UD carbon, stitched unidirectional       240       0.296        0.4185
    2x2 twill carbon cloth                   200       0.247        0.3488
    E-glass twill (isolation/fire)           200       0.175        0.3043
    The UD ply lands at 0.296 mm against layer 2's wet-layup
    MIN_PLY_WET of 0.30 mm — 1.3% apart, from two independent routes
    (layer 2 asserted it; this file derived it from a 240 gsm fabric).
    PVC/SAN foam core, H80 class                                        80 kg/m^3
    toughened epoxy paste adhesive                      0.20        0.2400

============================================================================================
2. ALLOWABLES — typical mean, a named knockdown chain, DESIGN values
============================================================================================
  Layer 2 states six numbers and says a build must substitute B-basis data.
  This is that substitution, done as far as it can be done without coupons:
  start from typical MEAN wet-laid strengths, apply the chain, and compare.

  mode      mean MPa  environment       damage      scatter    wet-layup  design MPa
  Xt            1200        0.950        0.800        0.847        0.900       695.2
  Xc             700        0.800        0.650        0.847        0.900       277.5
  Yt              40        0.700        1.000        0.847        0.900        21.3
  Yc             130        0.700        0.800        0.847        0.900        55.5
  S12             60        0.700        0.800        0.847        0.900        25.6
  ILSS            50        0.700        0.850        0.847        0.900        22.7
    chain: environment (hot/wet), damage (BVID / open hole),
           scatter to B-basis, wet-layup process

  AGAINST WHAT LAYER 2 ACTUALLY SIZED WITH
                   this file    layer 2   layer 2 is        where it bites
    tension  Xt        695.2      550.0   21% conservative  spar cap tension side
    compress Xc        277.5      340.0   +23% optimistic   spar cap — the sizing case
    shear    S12        25.6       45.0   +76% optimistic   shear web, +-45

  DOES THE SPAR STILL CLOSE ON THESE ALLOWABLES? Recomputed, not assumed:
    cap area by strength at Xc 277 MPa:    74.5 mm^2
      against layer 2's 60.8 mm^2 at 340 MPa, and its ADOPTED 90.4 mm^2
      driven by STIFFNESS. STILL NOT CRITICAL — the cap is a stiffness structure and a +23%
      error in the compression allowable does not move the sizing. It moves the MARGIN,
      from +0.49 to +0.21.
    web thickness by shear strength at S12 26 MPa: 0.73 mm
      against layer 2's 0.42 mm and its buckling-driven 1.17 mm. Buckling still governs.

  THE ALLOWABLES TEST PROGRAMME — what replaces all of the above
  CMH-17 vol.1 B-basis needs >= 3 batches and >= 18 specimens per pooled property.
  Conditions: RTD room-temperature dry, CTD cold dry (-40 C),
  ETW elevated-temperature wet (85 C after 85% RH moisture equilibrium).

  standard              specimen                          lay-up               panels    n
  ASTM D3039            0-deg tension                     [0]8                      3   36
      conditions RTD, ETW
      E1, nu12, Xt — the fibre-direction tension allowable and the modulus this
      whole file's Vf back-solve depends on
  ASTM D3039            90-deg tension                    [90]16                    3   36
      conditions RTD, ETW
      E2, Yt — the matrix allowable that governs first-ply failure in every
      off-axis laminate here
  ASTM D6641            0-deg compression (CLC)           [0]12                     3   54
      conditions RTD, CTD, ETW
      Xc — the spar-cap allowable. D6641 combined loading is preferred to D3410
      for a thin wet-laid coupon; it is the number layer 2's SIG_C_UD stands in
      for
  ASTM D3410            90-deg compression                [90]16                    2   24
      conditions RTD, ETW
      Yc
  ASTM D3518            +-45 tension (in-plane shear)     [+45/-45]2s               3   36
      conditions RTD, ETW
      G12 and S12 to 5% shear strain; also the direct check on this file's
      netting-vs-CLT +-45 shear modulus and on layer 2's E_WEB
  ASTM D5379            V-notched beam (Iosipescu) shear  [0/90]4s                  2   12
      conditions RTD
      S12 cross-check against D3518, and the interlaminar value when notched
      through the thickness
  ASTM D2344            short-beam strength               [0]20                     2   24
      conditions RTD, ETW
      ILSS — the interlaminar allowable the pull-off and ply-drop checks use;
      `install` quotes 30 MPa for wet layup with no coupon behind it
  ASTM D7137            compression after impact          [45/0/-45/90]3s           2   12
      conditions RTD
      CAI — the damage knockdown in the chain above, and the allowable damage
      limit in section 6
  ASTM D7136            drop-weight impact (BVID generati [45/0/-45/90]3s           2   12
      conditions RTD
      the impact energy that produces barely-visible damage in THIS laminate at
      THIS thickness; the ADL is meaningless without it
  ASTM D5961            bolted-joint bearing (double shea [45/0/-45/90]2s           2   24
      conditions RTD, ETW
      bearing allowable — replaces the 250 MPa `rec` uses and the 350 MPa layer
      2's joint_report uses, which disagree by 40%
  ASTM D5528 / D7905    Mode I / Mode II fracture toughne [0]24                     2   10
      conditions RTD
      G_Ic and G_IIc — the delamination-onset numbers the ply-drop and free-edge
      rules in section 6 are written against
  ASTM D2584 / D3171    constituent content (burn-off / d process panels            5   15
      conditions as-cured
      Vf and void content on EVERY tool, every process change. This is the
      acceptance test that makes the other eleven transferable
  ASTM D7028            DMA glass transition              process panels            3   27
      conditions as-cured, post-cured, wet
      Tg dry and wet, before and after the 80 C post-cure — the number `install`'s
      whole thermal argument rests on and that nobody has measured
  (no ASTM) curvature o warp of a [0_4/90_4] panel        [0]4/[90]4                2   12
      conditions as-cured, post-cured
      the STRESS-FREE TEMPERATURE. Section 3 shows the cure-shrinkage term doubles
      the residual transverse stress and that using the cure temperature as the
      stress-free temperature over-counts it. Measured curvature back-solves B and
      settles which bound is real

  TOTAL 334 coupons across 36 panels.
  Two of these thirteen are not strength tests and matter more than the
  rest: D2584/D3171 burn-off on every tool proves the Vf this file
  back-solved is the Vf the shop achieves, and D7028 DMA proves the post-
  cure reached the Tg `install`'s whole thermal case assumes. Without them
  the other eleven describe a material nobody is building.

============================================================================================
3. CLASSICAL LAMINATION THEORY — verified before it is used
============================================================================================
  VERIFICATION CASE: T300/5208 graphite/epoxy, E1 181 / E2 10.3 / G12 7.17 GPa,
  nu12 0.28 — the lamina worked in Jones, *Mechanics of Composite
  Materials* 2nd ed. Table 2-3 and section 4.2.5, and in Tsai & Hahn.

  quantity               this file     published     error
  Q11                      181.811       181.800     0.01% GPa
  Q12                        2.897         2.897    -0.00% GPa
  Q22                       10.346        10.340     0.06% GPa
  Q66                        7.170         7.170     0.00% GPa
  [+-45]s Ex                25.051        25.000     0.20% GPa
  [+-45]s Gxy               46.591        46.600    -0.02% GPa
  [+-45]s nu_xy              0.747         0.750    -0.41% 
  The [+-45]s numbers are a stiffer test than the Q's: they exercise the
  full transformation, the A-matrix assembly and the inverse, and the
  large Poisson ratio that makes an angle-ply laminate counter-intuitive.

  BALANCE AND SYMMETRY, on the same laminate
    A16 0.000e+00 N/m, A26 0.000e+00 N/m   (balanced -> both exactly zero)
    max|B| 0.000e+00 N   (symmetric -> exactly zero)
    the UNsymmetric [0/90] of the same plies: max|B| 1382.8 N
    — B is not small, it is the whole
    reason an unsymmetric laminate warps off the tool.

  THE +-45 LAMINATE OF *THIS* MATERIAL — and an upstream disagreement
    [+45/-45]s wet-laid UD carbon, 1.184 mm
      Ex   10.29 GPa      Gxy  24.50 GPa      nu_xy 0.806
    `flutter` uses G_45 = E_UD/4 = 23.75 GPa by NETTING
      ANALYSIS. CLT gives 24.50 GPa — netting is +3.0% against it.
      Netting is CONSERVATIVE here by 3.1%; the flutter GJ is if anything
      understated, so no aeroelastic result in `flutter` is at risk from it.
    Layer 2 uses E_WEB = 15 GPa for the same laminate.
      CLT gives 10.29 GPa. Layer 2 is +46% — and this one DOES bite,
      because the web is buckling-critical and t_buckle goes as E^(-1/3).
      See UPSTREAM FINDING 2.

  CURE AND THERMAL RESIDUAL STRESS — the load that exists before flight
    [45/0/-45/90/45/0/-45/90]s, cooled 60 K from the 80 C post-cure to a 20 C shop:
      thermal only                     peak sigma_2  +14.98 MPa
      thermal + full chemical shrinkage peak sigma_2  +33.33 MPa
      against the MEAN transverse strength 40 MPa: 37% to 83%
      These BRACKET the answer; they are not it. Chemical shrinkage that
      happens before vitrification relaxes and never becomes stress, so the
      upper bound over-counts, and the standard fix is a measured
      stress-free temperature rather than the cure temperature. The
      measurement is cheap and classical: cure an unsymmetric [0_4/90_4]
      coupon, measure its room-temperature curvature, and back out the
      stress-free temperature from B. It is added to the section-2
      programme as the fourteenth panel.
      Comparing either bound against the hot/wet DESIGN Yt (21.3 MPa) would
      double-count: the residual stress is largest COLD and is relieved
      HOT, which is exactly where the environmental knockdown applies.
    THE COLD CORNER — the -40 C the section-2 CTD coupons are run at (dT -120 K)
      thermal only                      sigma_2  +29.95 MPa     75% of mean Yt
      thermal + full chemical shrinkage  sigma_2  +48.31 MPa    121% of mean Yt
      The two bounds STRADDLE transverse microcracking. Which side the
      airframe is on is decided by the stress-free temperature, which is
      the fourteenth panel in section 2 and is not yet measured. Until it
      is, cross-plied laminates on this aircraft are assumed to microcrack
      cold: that is a stiffness and permeability problem, not a strength
      one, but it makes a toughened resin (>= 4% neat failure strain) a
      REQUIREMENT and puts thermal cycling in the qualification plan.

============================================================================================
4. PLY SCHEDULES — WING
============================================================================================
  Loads, all imported: root ultimate bending 1,721 N.m and
  shear 1,557 N at n_ult 7.07 g, from sd.spanwise_loads(); cap depth
  h 83.2 mm and cap area 90.4 mm^2 from sd.spar_size(), which was
  driven by STIFFNESS.

  4.1 SPAR CAP (each of two, per wing)
      Layer 2 asks for an AREA of 90.4 mm^2 working at E_UD 95 GPa, i.e. an
      axial stiffness EA = 8.59 MN. A cap is a LAMINATE, and a
      laminate that is 100% zero-degree cannot be built: it splits when it
      is handled, it has no transverse strength at the ply drops, and there
      is nothing to cover a dropped ply with. The stack below carries a
      +-45 pair on each face for exactly those three reasons and pays for
      them in thickness.
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  full cap width, root to tip
        2 UD carbon 240 gsm              -45  full cap width, root to tip
        3 UD carbon 240 gsm               +0  see taper table
        4 UD carbon 240 gsm               +0  see taper table
        5 UD carbon 240 gsm               +0  see taper table
        6 UD carbon 240 gsm               +0  see taper table
        7 UD carbon 240 gsm               +0  see taper table
        8 UD carbon 240 gsm               +0  see taper table
        9 UD carbon 240 gsm               +0  see taper table
       10 UD carbon 240 gsm               +0  see taper table
       11 UD carbon 240 gsm               +0  see taper table
       12 UD carbon 240 gsm               +0  see taper table
       13 UD carbon 240 gsm              -45  full cap width, root to tip
       14 UD carbon 240 gsm              +45  full cap width, root to tip
          total 14 plies, 4.144 mm cured   (4.144 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 71%/29%/0%
          Ex  71.50  Ey  12.10  Gxy   9.03 GPa   nu_xy 0.634   5.8594 kg/m^2
      axial stiffness  Ex*t*w = 8.89 MN  vs required 8.59 MN   MS +0.035
      built cap area   124.3 mm^2 against layer 2's equivalent 90.4 mm^2
      -> the ply-built cap is +38% in AREA and
         +30% in MASS against the equivalent-area assumption.
         Cause: the laminate axial modulus is 71.5 GPa, not E_UD 95 GPa,
         because 29% of the stack is not pointing along the spar.
      crippling  w/t = 7.2 against layer 2's limit 12   PASS
      compression cap   P  20.67 kN   max-strain R  1.26 (fibre compression), Tsai-Wu R  1.04
                        governs: Tsai-Wu     MS +0.04   last-ply/first-ply 1.00
      tension cap       P  20.67 kN   max-strain R  2.37 (in-plane shear), Tsai-Wu R  2.27
                        governs: Tsai-Wu     MS +1.27   last-ply/first-ply 1.18

  4.2 SPAR-CAP TAPER AND PLY DROPS
      Layer 2's own deflection integration tapers the cap as
      A(y) = A_root*(M(y)/M_root)*(h_root/h(y)), floored at 25% of root.
      That taper is READ from layer 2 and converted to a 0-ply count:
        y/(b/2)  chord mm  0-plies/side  t_cap mm
           0.00       645             5      4.14
           0.20       587             4      3.55
           0.40       529             2      2.37
           0.60       471             2      2.37
           0.80       413             2      2.37
           0.95       369             2      2.37
           1.00       355             2      2.37
      2 INTERNAL ply drops per cap per semi-span, at y/(b/2) = 0.215, 0.355
      2 further 0-plies run the full semi-span and terminate at the tip
      closeout rib, where the cap load is 0.0% of root. They are not drops.
      DROP RULES, checked not asserted:
        one ply per station, never two in the same plane
        ramp 1:20 -> 5.9 mm of run per 0.296 mm dropped
        the dropped ply's load leaves through the resin at tau 11.0 MPa
          against ILSS 22.7 MPa   MS +1.07   PASS
        stagger required 5.9 mm; smallest actual gap between internal drops 350 mm   PASS
        the two tip terminations shall themselves be staggered by >= 5.9 mm
        into the tip closeout — a shop rule, not a margin
        the +-45 cover plies (1, 2, 13, 14) are CONTINUOUS root to tip and
        are never dropped, so every termination is buried.
      RUNNING-LOAD CONSERVATION across a drop is asserted in selfcheck():
      the laminate either side of a drop must carry the same N_x within
      the stiffness step the drop creates, or the taper is not a taper.

  4.3 SHEAR WEB (front spar, one per wing)
      Running shear at the root 18.71 kN/m = V_ult/h, layer 2's own reduction.
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  full web depth, root to 1.00 y/(b/2)
        2 twill carbon 200 gsm           +45  full web depth, root to 1.00 y/(b/2)
        3 twill carbon 200 gsm           +45  full web depth, root to 1.00 y/(b/2)
        4 twill carbon 200 gsm           +45  full web depth, root to 1.00 y/(b/2)
          total 4 plies, 0.987 mm cured   (0.987 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
          Ex  10.21  Ey  10.21  Gxy  22.54 GPa   nu_xy 0.791   1.3951 kg/m^2
      Twill laid at 45 deg is balanced WITHIN the ply, so any ply count
      is balanced and symmetric — the 3-ply minimum layer 2 imposes does
      not have to become 4 to stay balanced.
      sized by the largest of:
        shear strength at S12 25.6 MPa         0.73 mm
        layer 2 minimum gauge, 3 wet plies         0.90 mm
        ORTHOTROPIC shear buckling                 0.99 mm
      -> ADOPTED 4 twill plies, 0.99 mm
        N_xy applied 18,707 N/m   critical 23,792 N/m   MS +0.27   beta 0.409
        strength: max-strain R 6.25 (fill-direction compression), Tsai-Wu R 5.94, Tsai-Wu governs
        Layer 2's isotropic form at this thickness would give 11,129 N/m,
        -53% against the orthotropic answer, because it puts the laminate's
        IN-PLANE modulus into a BENDING instability. See UPSTREAM FINDING 3.
      panel aspect: rib pitch 250 mm over a web depth
        83.2 mm is a/b 3.0 — the long-panel form is valid above ~2.

  4.4 WING SKIN — a torsion box that also has to not buckle
      The skin has two jobs and they want different things: close the
      cell for GJ (wants +-45 fibre) and survive the upper-surface
      compression between ribs at ultimate (wants bending stiffness).
      A solid 2-ply skin does the first and fails the second by a factor
      of 53. The fix is not more plies — it is a core, which buys
      bending stiffness at almost no fibre cost and keeps G*t identical.

      SOLID BUILD  — D-nose only
          # material                    orient  extent
          1 twill carbon 200 gsm           +45  leading-edge D-nose, 0 to 15% chord
          2 twill carbon 200 gsm           +45  leading-edge D-nose, 0 to 15% chord
            total 2 plies, 0.493 mm cured   (0.493 mm of fibre-bearing ply)
            symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
            Ex  10.21  Ey  10.21  Gxy  22.54 GPa   nu_xy 0.791   0.6976 kg/m^2
        G*t (= A66)   11.118 MN/m
        panel compression at ultimate: N_x 11,712 N/m, N_cr 220 N/m
          over a 290 mm bay   MS -0.98   BUCKLES — sandwich required

      SANDWICH BUILD  — box and fixed TE
          # material                    orient  extent
          1 twill carbon 200 gsm           +45  outer face, 15% to 75% chord
          2 H80 foam core 3.0 mm             -  H80 foam, ramped 3:1 at all edges
          3 twill carbon 200 gsm           +45  inner face, 15% to 75% chord
            total 3 plies, 3.493 mm cured   (0.493 mm of fibre-bearing ply)
            symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
            Ex   1.44  Ey   1.44  Gxy   3.18 GPa   nu_xy 0.791   0.9376 kg/m^2
        G*t (= A66)   11.118 MN/m
        panel compression at ultimate: N_x 11,712 N/m, N_cr 28,644 N/m
          over a 290 mm bay   MS +1.45   PASS
        face wrinkling 233 MPa vs face stress 23.7 MPa   MS +8.8
        core shear under a full-chord dP of q_D 0.8 kPa: 0.03 MPa
          against core shear strength 1.15 MPa   MS +32.52

      THE GJ THE `flutter` MODULE DEPENDS ON
        Bredt-Batho on the root cell, G*t taken as the laminate A66:
          skins    11.118 MN/m (x2 surfaces)
          front web  22.235 MN/m   rear web  11.118 MN/m
          enclosed area 241.6 cm^2
        GJ delivered     36.80 kN.m^2
        GJ `flutter` assumed    47.17 kN.m^2   ratio 0.780
        SHORTFALL 22%. `flutter` used a NETTING shear modulus on the
        full skin thickness; the real laminate has 0.92 of that from tow crimp
        and puts 3 mm of zero-shear core between the faces of the box skin.
        (Ex and Gxy printed for a cored stack are smeared over the FULL
        thickness and look small; A66 = G*t is the number the cell uses,
        and it is identical for the solid and the cored build.)
        DOES IT STILL MEET THE FLUTTER REQUIREMENT? Not argued — re-run:
          ae.flutter_case(sea level)               V_f   311.0 m/s at 68.9 Hz
          the same, with GJ scaled to 0.780       V_f   275.3 m/s at 62.1 Hz
          requirement 1.2*V_D = 44.0 m/s   ->  6.3x   PASS
          divergence  459 -> 406 m/s EAS   still 11x V_D
        The GJ shortfall is REAL and it is HARMLESS on this aircraft. If a
        later change made it bite, the fix is one line of the schedule:
        [+45/-45]s UD faces in place of the twill box skin give A66
        29.00 MN/m against 11.12 — 2.6x — at +140% skin mass. Not taken.

  4.5 RIBS
      Rib pitch 250 mm — `flutter`'s assumption, imported; it is what sets the
      skin panel length in 4.4 and the rib count here.
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  rib web, holes flanged
        2 twill carbon 200 gsm           +45  rib web, holes flanged
          total 2 plies, 0.493 mm cured   (0.493 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
          Ex  10.21  Ey  10.21  Gxy  22.54 GPa   nu_xy 0.791   0.6976 kg/m^2
      THE LOAD A RIB ACTUALLY CARRIES is not the air load, it is BRAZIER
      CRUSHING: the two cap forces are no longer parallel once the spar
      bends, and their resultant squeezes the box shut.
        curvature at ultimate  kappa = M/EI = 0.0429 1/m
        crushing line load     2*P_cap*kappa = 1,775 N/m
        per rib bay            444 N over 290 mm  = 1,528 N/m
        rib panel buckling     2,678 N/m   MS +0.75
      LIGHTENING HOLES: diameter <= 0.5 of the rib depth (42 mm max),
      edge land >= 2 hole diameters between holes, every hole flanged or
      doubled with one twill ply — an unflanged hole in a 2-ply wet-laid
      rib is a free edge in a compression member and it will delaminate.
      Solidity after holes 0.55, imported from `flutter`.

  4.6 WING-ROOT JOINT AND ITS BOLTED-FITTING PAD-UP
      Cap load into the joint 20.67 kN (= M_ult/h, layer 2's own reduction),
      carried by 4 x M8 in double shear — the fastener layer 2's joint_report
      sizes. Layer 2 then checks bearing on '6 mm laminate' at 350 MPa.
      Both halves of that need fixing: 350 MPa is a PREPREG bearing
      allowable, and `rec` already established 250 MPa for wet layup; and
      6 mm is asserted, not derived. Here it is derived.
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  pad cover, continuous
        2 UD carbon 240 gsm              -45  pad cover, continuous
        3 UD carbon 240 gsm              +45  root pad-up, station 0 to 41 mm
        4 UD carbon 240 gsm               +0  root pad-up, station 0 to 36 mm
        5 UD carbon 240 gsm              -45  root pad-up, station 0 to 30 mm
        6 UD carbon 240 gsm              +90  root pad-up, station 0 to 24 mm
        7 UD carbon 240 gsm              +45  root pad-up, station 0 to 18 mm
        8 UD carbon 240 gsm               +0  root pad-up, station 0 to 12 mm
        9 UD carbon 240 gsm              -45  root pad-up, station 0 to 6 mm
       10 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       11 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       12 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       13 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       14 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       15 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       16 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       17 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       18 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       19 UD carbon 240 gsm               +0  cap ply, continuous into the joint
       20 UD carbon 240 gsm              -45  root pad-up, station 0 to 6 mm
       21 UD carbon 240 gsm               +0  root pad-up, station 0 to 12 mm
       22 UD carbon 240 gsm              +45  root pad-up, station 0 to 18 mm
       23 UD carbon 240 gsm              +90  root pad-up, station 0 to 24 mm
       24 UD carbon 240 gsm              -45  root pad-up, station 0 to 30 mm
       25 UD carbon 240 gsm               +0  root pad-up, station 0 to 36 mm
       26 UD carbon 240 gsm              +45  root pad-up, station 0 to 41 mm
       27 UD carbon 240 gsm              -45  pad cover, continuous
       28 UD carbon 240 gsm              +45  pad cover, continuous
          total 28 plies, 8.288 mm cured   (8.288 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 50%/43%/7%
          Ex  55.22  Ey  20.53  Gxy  12.13 GPa   nu_xy 0.500   11.7189 kg/m^2
      geometry: pad width 48 mm (e/D 3.0), pitch 32 mm (s/D 4.0),
        4 fasteners in a single spanwise row.
      bearing     78.0 MPa vs 250 MPa      MS +2.21
      bypass     116.9 MPa vs open-hole tension 175 MPa   MS +0.50
      interaction R_brg + R_byp = 0.98   MS +0.02   PASS
      bolt double shear 128.7 kN   MS +5.22
      pull-off / through-thickness: the joint is in-plane; the fitting
        eccentricity 8 mm generates 1.75 kN of prying,
        reacted over 46 cm^2 at 0.38 MPa vs ILSS 22.7   MS +58.58
      PAD-UP RAMP: 14 added plies over 41 mm of run at 1:20,
        staggered, with the outermost +-45 continuous over the whole pad.

  4.7 AILERON
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  aileron outer face
        2 H80 foam core 3.0 mm             -  H80 foam, 3:1 ramp at hinge and nose
        3 twill carbon 200 gsm           +45  aileron inner face
          total 3 plies, 3.493 mm cured   (0.493 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
          Ex   1.44  Ey   1.44  Gxy   3.18 GPa   nu_xy 0.791   0.9376 kg/m^2
      nose spar (hinge-line torsion box):
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  aileron nose spar, hinge line to 5% aft
        2 twill carbon 200 gsm           +45  aileron nose spar, hinge line to 5% aft
        3 twill carbon 200 gsm           +45  aileron nose spar, hinge line to 5% aft
          total 3 plies, 0.740 mm cured   (0.740 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
          Ex  10.21  Ey  10.21  Gxy  22.54 GPa   nu_xy 0.791   1.0463 kg/m^2
      MASS BALANCE is a REQUIREMENT from `flutter`, and this schedule has
      to leave room for it. Computed from THIS aileron's plies:
        aileron mass, one wing       226 g   over 0.950 m of span
        CG aft of the hinge         42.7 mm   static unbalance 9.65 g.m
        balance arm                 15.4 mm   = 0.15 c_s, `flutter`'s own lever, imported
        -> balance mass              628 g per aileron, 2.40% of MTOW
        as lead in the nose spar: 55.4 cm^3 against 449.1 cm^3 of
        internal volume ahead of the hinge   FITS
      `flutter` computes the same requirement from ITS assumed aileron
      (739 g/aileron on the same arm); the 0.85x difference is
      the difference between a smeared 2-ply skin and a cored one, and it
      is why the balance mass has to be recomputed from the schedule.
      On a balance HORN instead of a distributed nose mass:
         30 mm ahead of the hinge ->  322 g per aileron, 1.23% of MTOW
         50 mm ahead of the hinge ->  193 g per aileron, 0.74% of MTOW
         80 mm ahead of the hinge ->  121 g per aileron, 0.46% of MTOW
      1.26 kg of lead in two ailerons is 17% of layer 1's WHOLE
      wing-structure budget, and it appears in no mass statement in
      layers 1-3. It is carried into the roll-up in section 6 as a
      wing item, because that is where it flies.
      The nose spar is 3 twill plies rather than 2 because it is a container
      for that lead as well as a torsion member.

============================================================================================
5. PLY SCHEDULES — FUSELAGE, BAY, FITTINGS AND FIREWALL
============================================================================================
  5.1 FUSELAGE SHELL
      The shell thickness is not free. Layer 1's width closure is
      2*store_W + keel + 2*SKIN_T = 430 mm with SKIN_T 5 mm, and the payload
      fits with zero to spare. So the shell gets exactly 5 mm and the core is
      whatever two faces leave: 4.01 mm.
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  outer face
        2 twill carbon 200 gsm            +0  outer face
        3 H80 foam core 4.01 mm            -  H80 core, 3:1 ramps at every land
        4 twill carbon 200 gsm            +0  inner face
        5 twill carbon 200 gsm           +45  inner face
          total 5 plies, 4.997 mm cured   (0.987 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 50%/50%/0%
          Ex   6.60  Ey   6.60  Gxy   2.51 GPa   nu_xy 0.316   1.7159 kg/m^2
      LOADS, and why this shell is minimum-gauge and not load-sized:
        tail load at V_D: P_ht 389 N ultimate (q_D 0.82 kPa x S_ht x CL 1.0),
          on the 1.52 m arm -> 590 N.m of fuselage bending
          -> couple 1.84 kN over 320 mm depth -> N_x 4,285 N/m
          face stress 4.3 MPa, laminate R 37 (Tsai-Wu)   MS +36
        engine-mount moment into the shell, from ins.firewall_shear_flow():
          q 422 N/m   laminate R 148   MS +147
        `install` checked that shear against a 1.5 mm skin at 45 MPa. This
        shell has 0.99 mm of fibre in two faces at S12 25.6 MPa and still
        passes by two orders of magnitude.
      VERDICT: the fuselage shell is a MINIMUM-GAUGE, HANDLING AND
      DAMAGE-TOLERANCE structure. Nothing in layers 1-3 loads it near
      its capability. Sizing it by strength would give a shell you
      could put a thumb through, so it is sized by the impact/BVID rule
      in section 6 and by layer 1's own stack-up, and both are stated.

  5.2 FRAMES
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  frame web
        2 twill carbon 200 gsm            +0  frame web
        3 twill carbon 200 gsm           +45  frame web
          total 3 plies, 0.740 mm cured   (0.740 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 33%/67%/0%
          Ex  27.17  Ey  27.17  Gxy  15.97 GPa   nu_xy 0.444   1.0463 kg/m^2
      Frame pitch 420 mm (bay boundaries and the spar
      carry-through). SHANLEY general-instability criterion, the
      criterion a frame actually exists for:
        EI_frame >= M*D^2/(16000*L) = 0.02 N.m^2   with D 419 mm
        a 30 mm deep Z-section of this laminate gives 135.76 N.m^2   MS +8831
      An MS of +8831 does not mean the frame is well
      designed; it means Shanley is not what sizes it. This fuselage
      carries a 590 N.m bending moment, which is nothing. The
      frames exist to introduce the STORE and RECOVERY loads (5.3, 5.5)
      and to hold the shell's shape at the bay cutout, and they are
      sized in those sections. Reporting the Shanley margin and calling
      the frame closed would be reporting a check that never binds.

  5.3 STORE-BAY CUTOUT REINFORCEMENT
      The bay is a 840 x 380 mm hole in the bottom of a shell that is
      carrying bending and shear. Two things have to be shown.
      (a) SHEAR ROUND THE HOLE. Four stores at n_ult 7.07 g put
          971 N into the bay frames; with the bottom skin gone that shear
          crosses the two side walls only: q 759 N/m, tau 0.77 MPa
          laminate R 82 (Tsai-Wu, fill-direction compression)   MS +81
      (b) EDGE MEMBER. The missing bottom skin used to carry 814 N of
          the fuselage bending couple; it now goes into two longerons
          along the cutout edges.
            # material                    orient  extent
            1 UD carbon 240 gsm              +45  longeron cover
            2 UD carbon 240 gsm              -45  longeron cover
            3 UD carbon 240 gsm               +0  bay cutout edge longeron, full bay length
            4 UD carbon 240 gsm               +0  bay cutout edge longeron, full bay length
            5 UD carbon 240 gsm               +0  bay cutout edge longeron, full bay length
            6 UD carbon 240 gsm               +0  bay cutout edge longeron, full bay length
            7 UD carbon 240 gsm              -45  longeron cover
            8 UD carbon 240 gsm              +45  longeron cover
              total 8 plies, 2.368 mm cured   (2.368 mm of fibre-bearing ply)
              symmetric YES   balanced YES   0/+-45/90 = 50%/50%/0%
              Ex  53.27  Ey  15.25  Gxy  13.67 GPa   nu_xy 0.719   3.3483 kg/m^2
          8 UD plies over 25 mm: sigma 13.8 MPa, R 8.9   MS +7.9
          column buckling between frames (420 mm): P_cr 1,185 N   MS +0.46
      (c) CORNERS. Every cutout corner gets a radius >= 5x the shell
          thickness (25 mm) and a 4-ply +-45 doubler carried
          40 mm past the corner in both directions. A square corner in a
          cored shell is a delamination starter, not a stress raiser.

  5.4 SONIC FATIGUE OF THE BAY WALLS — the load `cav` found
      `cav` computes 128.0 dB OASPL in the open cavity at the
      worst point of the envelope, p_rms 50.0 Pa, with
      Rossiter tones at 32, 74, 117, 159 Hz.
      Bay wall panel 420 x 160 mm of the 5.1 shell:
        fundamental 731 Hz — above every Rossiter tone, so
          the panel is NOT tone-coupled (the check that matters; a
          coincidence here is how bay doors crack)
        SDOF response at zeta 0.02: w 35.5 um, M_x 0.359 N.m/m
        laminate R 544 on a single cycle   MS +543
      A high R on ONE cycle is not a fatigue clearance. The honest
      statement is a REQUIREMENT: the bay structure shall survive
      128 dB OASPL for the design life with no detectable
      delamination growth, demonstrated on a progressive-wave-tube or
      siren test of a representative bay panel. `cav` already publishes
      the qualification spectrum; this module supplies the panel.

============================================================================================
5.5 CATAPULT SHOE AND RECOVERY PICKUP PAD-UPS
============================================================================================
  CATAPULT SHOE. Layer 2's shoe case, recomputed here from its own
  inputs rather than quoted: heaviest load-out 58.22 kg, exit 21.18 m/s,
  4.57 g over a 5 m stroke -> 2,612 N limit, 3,918 N ULTIMATE.
      # material                    orient  extent
      1 UD carbon 240 gsm              +45  catapult-shoe pad, keel frame
      2 UD carbon 240 gsm               +0  catapult-shoe pad, keel frame
      3 UD carbon 240 gsm              -45  catapult-shoe pad, keel frame
      4 UD carbon 240 gsm              +90  catapult-shoe pad, keel frame
      5 UD carbon 240 gsm              +90  catapult-shoe pad, keel frame
      6 UD carbon 240 gsm              -45  catapult-shoe pad, keel frame
      7 UD carbon 240 gsm               +0  catapult-shoe pad, keel frame
      8 UD carbon 240 gsm              +45  catapult-shoe pad, keel frame
        total 8 plies, 2.368 mm cured   (2.368 mm of fibre-bearing ply)
        symmetric YES   balanced YES   0/+-45/90 = 25%/50%/25%
        Ex  36.09  Ey  36.09  Gxy  13.67 GPa   nu_xy 0.320   3.3483 kg/m^2
    pad 58 mm wide, e/D 3.0, 4 x M6, P_ult 3.92 kN
    bearing     68.9 MPa vs 250      MS +2.63
    bypass      36.9 MPa vs OHT 122   MS +2.29
    interaction R_brg+R_byp 0.58   PASS
    pull-through   9.97 MPa vs ILSS 22.7   MS +1.27
    bolt shear   MS +17.48
    The shoe load is LONGITUDINAL — `flutter`'s UPSTREAM FINDING 5 makes
    that point about the wing; it applies to the pad too. This pad is in
    the keel, in shear and bearing along the fuselage axis, and it is
    NOT a wing-bending fitting.

  RECOVERY PICKUP PAD-UPS. `rec` computes a maximum predicted bridle
  load of 2.10 kN, split 1.36 kN forward / 0.75 kN aft, and applies
  UL2.3's 1.5 x 1.5 composite-attachment factor = 2.25.

    forward (spar carry-through frame)  at x 0.884 m,  P_ult 3.07 kN, 4 x M6
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  forward (spar carry-through frame) pickup pad
        2 UD carbon 240 gsm               +0  forward (spar carry-through frame) pickup pad
        3 UD carbon 240 gsm              -45  forward (spar carry-through frame) pickup pad
        4 UD carbon 240 gsm              +90  forward (spar carry-through frame) pickup pad
        5 UD carbon 240 gsm              +90  forward (spar carry-through frame) pickup pad
        6 UD carbon 240 gsm              -45  forward (spar carry-through frame) pickup pad
        7 UD carbon 240 gsm               +0  forward (spar carry-through frame) pickup pad
        8 UD carbon 240 gsm              +45  forward (spar carry-through frame) pickup pad
          total 8 plies, 2.368 mm cured   (2.368 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 25%/50%/25%
          Ex  36.09  Ey  36.09  Gxy  13.67 GPa   nu_xy 0.320   3.3483 kg/m^2
      pad 58 mm wide, e/D 3.0, 4 x M6, P_ult 3.07 kN
      bearing     54.0 MPa vs 250      MS +3.63
      bypass      28.9 MPa vs OHT 122   MS +3.20
      interaction R_brg+R_byp 0.45   PASS
      pull-through   7.81 MPa vs ILSS 22.7   MS +1.90
      bolt shear   MS +22.59
      `rec` sizes the same pad on BEARING ALONE and gets 0.51 mm.
      With bypass and pull-through in as well it is 2.37 mm — 4.6x. Bearing
      is never the only check on a laminate joint, and on a thin one
      it is rarely the critical one.

    aft (recovery-bay frame)  at x 1.183 m,  P_ult 1.68 kN, 3 x M6
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  aft (recovery-bay frame) pickup pad
        2 UD carbon 240 gsm               +0  aft (recovery-bay frame) pickup pad
        3 UD carbon 240 gsm              -45  aft (recovery-bay frame) pickup pad
        4 UD carbon 240 gsm              +90  aft (recovery-bay frame) pickup pad
        5 UD carbon 240 gsm              +90  aft (recovery-bay frame) pickup pad
        6 UD carbon 240 gsm              -45  aft (recovery-bay frame) pickup pad
        7 UD carbon 240 gsm               +0  aft (recovery-bay frame) pickup pad
        8 UD carbon 240 gsm              +45  aft (recovery-bay frame) pickup pad
          total 8 plies, 2.368 mm cured   (2.368 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 25%/50%/25%
          Ex  36.09  Ey  36.09  Gxy  13.67 GPa   nu_xy 0.320   3.3483 kg/m^2
      pad 58 mm wide, e/D 3.0, 3 x M6, P_ult 1.68 kN
      bearing     39.5 MPa vs 250      MS +5.34
      bypass      12.0 MPa vs OHT 122   MS +9.16
      interaction R_brg+R_byp 0.26   PASS
      pull-through   5.71 MPa vs ILSS 22.7   MS +2.97
      bolt shear   MS +31.28
      `rec` sizes the same pad on BEARING ALONE and gets 0.37 mm.
      With bypass and pull-through in as well it is 2.37 mm — 6.3x. Bearing
      is never the only check on a laminate joint, and on a thin one
      it is rarely the critical one.

============================================================================================
5.6 FIREWALL — the one laminate on this aircraft that does not close
============================================================================================
  MECHANICAL LOADS, from ins.bolt_group() over ins.load_cases().
    governing case: H  airbag touchdown, down 10 g
    worst per-bolt tension 145 N, shear 102 N, on M3
    `install` sizes the laminate at 6 mm and gets bearing 5.7 MPa,
    pull-through 0.43 MPa. Against THIS module's wet-laid
    allowables (250 MPa bearing, 22.7 MPa ILSS) the margins are
    +43 and +52. MECHANICALLY THE FIREWALL IS NOT LOADED.
    The bolt pad the mechanical load alone would justify: 2.37 mm,
    8 plies — a quarter of what `install` assumed, and it is not what
    sizes this part.

  WHAT SIZES IT IS TEMPERATURE.
    `install`: bay air 95 C at the cooling-air exit.
    `install`: as-laid RT-cure service limit 45 C (Tg 65 C - 20 K).
    `install`: after the 80 C post-cure it MADE A REQUIREMENT, 85 C.
    The bay is 10 K ABOVE the post-cured limit.
    THE CARBON/EPOXY LAMINATE OF SECTIONS 1-5 CANNOT BE THE FIREWALL.
    No stacking sequence fixes a resin that is 10 K past its limit; the
    knockdown chain in section 2 already assumes the hot/wet condition
    AT 85 C and has no room above it.

  WHAT THE FIREWALL IS INSTEAD, and it is not a laminate problem:
      # material                    orient  extent
      1 E-glass twill 200 gsm           +0  firewall panel, full section
      2 E-glass twill 200 gsm          +45  firewall panel, full section
      3 E-glass twill 200 gsm           +0  firewall panel, full section
      4 E-glass twill 200 gsm           +0  firewall panel, full section
      5 E-glass twill 200 gsm          +45  firewall panel, full section
      6 E-glass twill 200 gsm           +0  firewall panel, full section
        total 6 plies, 1.049 mm cured   (1.049 mm of fibre-bearing ply)
        symmetric YES   balanced YES   0/+-45/90 = 67%/33%/0%
        Ex  16.23  Ey  16.23  Gxy   4.68 GPa   nu_xy 0.250   1.8256 kg/m^2
    plus a 0.4 mm CRES 321 fire barrier bonded to the engine face
    (3.16 kg/m^2), which is what CS-VLA 1191 asks for anyway and
    which no layer of this package had.
    E-glass, not carbon: glass keeps more of its stiffness above Tg, it
    is not galvanically active against the steel barrier and the stainless
    fasteners, and it is not conductive across the engine bay.
    total 4.986 kg/m^2 over 1376 cm^2 = 686 g

  THE HONEST STATEMENT
    The E-glass panel does NOT fix the resin: it is the same epoxy with
    the same 85 C limit. What protects it is the steel barrier and the
    standoff `install` already sized. And behind it — the
    fuselage shell of 5.1, the mount pad, the keel — is carbon/epoxy
    with an 85 C limit sitting in a 95 C bay. Either
      (a) the bay is ventilated to below 85 C, which is a COOLING-DESIGN
          requirement on `install`, not a laminate one; or
      (b) the airframe forward of x 0.44 m is built in a 120 C-cure
          high-Tg epoxy, which needs an oven and a second material
          qualification and breaks the one-material premise of section 1;
          or
      (c) an insulating blanket holds the structure below 85 C, which is
          mass and is not in any budget.
    This module CANNOT choose between them — (a) is `install`'s, (b) is
    a programme decision, (c) needs a thermal model this file does not
    have. IT IS STATED AS OPEN, WITH THE 10 K, AND NOT TUNED AWAY.

============================================================================================
5.7 EMPENNAGE AND TAIL BOOM
============================================================================================
  Surface design loads, CS-VLA/UL form: q at V_D (36.7 m/s) x area x CL 1.0,
  then layer 2's ultimate factor 1.5.
    horizontal tail 0.315 m^2 -> 389 N ultimate
    vertical tail   0.363 m^2 -> 448 N ultimate

    HORIZONTAL TAIL  span 1.191 m, chord 265 mm, box depth 22.8 mm
    skin (both surfaces, and the closed cell):
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  tail surface skin, full chord
        2 twill carbon 200 gsm           +45  tail surface skin, full chord
          total 2 plies, 0.493 mm cured   (0.493 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
          Ex  10.21  Ey  10.21  Gxy  22.54 GPa   nu_xy 0.791   0.6976 kg/m^2
      A66 11.12 MN/m — the same 2-ply +-45 build `flutter` assumes
    spar cap (each of two):
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  horizontal tail cap cover
        2 UD carbon 240 gsm              -45  horizontal tail cap cover
        3 UD carbon 240 gsm               +0  horizontal tail spar cap, root to 0.8 span
        4 UD carbon 240 gsm               +0  horizontal tail spar cap, root to 0.8 span
        5 UD carbon 240 gsm               +0  horizontal tail spar cap, root to 0.8 span
        6 UD carbon 240 gsm               +0  horizontal tail spar cap, root to 0.8 span
        7 UD carbon 240 gsm              -45  horizontal tail cap cover
        8 UD carbon 240 gsm              +45  horizontal tail cap cover
          total 8 plies, 2.368 mm cured   (2.368 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 50%/50%/0%
          Ex  53.27  Ey  15.25  Gxy  13.67 GPa   nu_xy 0.719   3.3483 kg/m^2
      root bending 115.8 N.m over 22.8 mm -> cap load 5091 N
      over a 28 mm cap: R 1.6 (Tsai-Wu, fibre compression)   MS +0.6

    VERTICAL TAIL  span 0.738 m, chord 492 mm, box depth 42.3 mm
    skin (both surfaces, and the closed cell):
        # material                    orient  extent
        1 twill carbon 200 gsm           +45  tail surface skin, full chord
        2 twill carbon 200 gsm           +45  tail surface skin, full chord
          total 2 plies, 0.493 mm cured   (0.493 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 0%/100%/0%
          Ex  10.21  Ey  10.21  Gxy  22.54 GPa   nu_xy 0.791   0.6976 kg/m^2
      A66 11.12 MN/m — the same 2-ply +-45 build `flutter` assumes
    spar cap (each of two):
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  vertical tail cap cover
        2 UD carbon 240 gsm              -45  vertical tail cap cover
        3 UD carbon 240 gsm               +0  vertical tail spar cap, root to 0.8 span
        4 UD carbon 240 gsm               +0  vertical tail spar cap, root to 0.8 span
        5 UD carbon 240 gsm              -45  vertical tail cap cover
        6 UD carbon 240 gsm              +45  vertical tail cap cover
          total 6 plies, 1.776 mm cured   (1.776 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 33%/67%/0%
          Ex  38.99  Ey  16.46  Gxy  17.28 GPa   nu_xy 0.758   2.5112 kg/m^2
      root bending 82.7 N.m over 42.3 mm -> cap load 1955 N
      over a 21 mm cap: R 1.7 (Tsai-Wu, fibre compression)   MS +0.7

    TAIL BOOM — `flutter` invents this part and says so.
    60 mm OD, wall it assumed 2.0 mm; this layup gives 2.37 mm.
        # material                    orient  extent
        1 UD carbon 240 gsm              +45  boom, full length
        2 UD carbon 240 gsm              -45  boom, full length
        3 UD carbon 240 gsm               +0  boom, full length
        4 UD carbon 240 gsm               +0  boom, full length
        5 UD carbon 240 gsm               +0  boom, full length
        6 UD carbon 240 gsm               +0  boom, full length
        7 UD carbon 240 gsm              -45  boom, full length
        8 UD carbon 240 gsm              +45  boom, full length
          total 8 plies, 2.368 mm cured   (2.368 mm of fibre-bearing ply)
          symmetric YES   balanced YES   0/+-45/90 = 50%/50%/0%
          Ex  53.27  Ey  15.25  Gxy  13.67 GPa   nu_xy 0.719   3.3483 kg/m^2
      EI delivered   9.50 kN.m^2   `flutter` assumed   9.81   ratio 0.97
      GJ delivered   4.88 kN.m^2   `flutter` assumed   4.23   ratio 1.15
      mass 918 g vs 828 g
      `flutter` builds the boom's E from '0.5*E_UD + 0.5*E_45' and its G
      from '0.5*G_45'. Those are smearing rules, not laminates. The stack
      above is a real one and it lands -3% on EI and +15% on GJ.
      Since `flutter` lists the boom torsion frequency as a mode the GVT
      MUST measure, a 15% GJ error is inside the uncertainty it already
      declares — but it is now a NUMBER attached to a stacking sequence
      instead of a factor of one half.

============================================================================================
6. DETAIL DESIGN RULES — what goes on the drawing, and the number behind it
============================================================================================
  6.1 PLY DROPS AND TAPER
      ramp slope                 1:20  -> 5.9 mm of run per 0.296 mm ply
      drop ratio                 one ply per station; never two terminations in one plane
      stagger                    >= 20 t_ply = 5.9 mm along the run
      cover                      the outer +-45 pair is CONTINUOUS over every drop, so no
                                 termination is on a tool or bag surface
      resin pocket               the wedge left by a dropped ply is 0.296 x 5.9 mm;
                                 it is a crack starter and is why the ramp is 1:20 and not 1:10
      interlaminar shear at the ramp 11.0 MPa vs ILSS 22.7 MPa   MS +1.07
      drop toward the TOOL face where the choice exists: a drop under the
      bag is a surface dimple and a paint defect as well as a stress riser.

  6.2 BOLTED JOINTS — one geometry rule set, every joint against it
      minima applied: e/D >= 3, s/D >= 4, 0.5 <= D/t <= 3.0   (CMH-17 vol.3 practice)
      D/t matters in both directions: below 0.5 the bolt bends inside the hole and
      the bearing stress is not uniform through the thickness; above 3.0 the
      laminate is a shim and fails by pull-through before bearing.
      joint                           D  t mm  e/D  s/D  D/t  MSbrg  MSbyp   R_i  MSpth geom
      wing root (cap fitting)         8  8.29  3.0  4.0 0.97  +2.21  +0.50  0.98 +58.58 OK
      catapult shoe                   6  2.37  4.8  4.0 2.53  +2.63  +2.29  0.58  +1.27 OK
      forward pickup (spar frame)     6  2.37  4.8  4.0 2.53  +3.63  +3.20  0.45  +1.90 OK
      aft pickup (recovery frame)     6  2.37  4.8  4.0 2.53  +5.34  +9.16  0.26  +2.97 OK
      firewall / engine mount         3  2.37  4.8  4.0 1.27  +9.02  +8.09  0.21  +5.28 OK
      THE TWO EDGE-DISTANCE RATIOS. `rec` carries E_OVER_D = 2.0 and this
      module builds every laminate pad at e/D = 3.0. They are not the same joint
      and neither is wrong: rec.E_OVER_D sets the net width of the ALUMINIUM
      pickup LUG and is the ratio its bearing allowable is tabulated at —
      rec.SIG_AL_BRG = 890 MPa, '7075-T651 bearing, e/D = 2.0' — while
      e/D >= 3 is CMH-17 vol.3 practice for the CARBON/EPOXY PAD the lug bolts
      to, where shear-out and the bearing/bypass interaction govern long
      before a metal lug yields. The ratios are given distinct names, not
      reconciled to one value. What the difference costs, same stack,
      pad width narrowed from 6D to 4D:
      pad                             R_i @ e/D 3   R_i @ e/D 2    MSbyp @ 2  at the lug ratio
      catapult shoe                          0.58          0.98        +0.41  still closes
      forward pickup (spar frame)            0.45          0.77        +0.80  still closes
      aft pickup (recovery frame)            0.26          0.35        +4.24  still closes
      firewall / engine mount                0.21          0.36        +2.90  still closes
      All of them still close at the lug's ratio, but the catapult shoe pad
      goes to R_i 0.98 against the 1.00 limit — a 2% margin on a
      screening interaction, which is not a margin. e/D 3 is kept: shear-out is
      not in that interaction at all, and CMH-17 vol.3 is what guards it.
      Fasteners: A286 or 316 stainless, NOT cadmium-plated steel and NOT
      aluminium — carbon is cathodic to both and the galvanic couple in a
      wet joint eats the fastener. Every hole is drilled with a backing
      block and reamed; a drilled-through exit ply is a delamination.
      Torque is on the NUT with a washer of >= 2.2 D under the head, and
      is set to seat, not to clamp: a laminate creeps and loses preload.

  6.3 FREE EDGES AND DELAMINATION ONSET
      Every free edge sheds the interlaminar stress CLT cannot see, over a
      boundary layer about one laminate thickness wide. The screening
      estimate below says which interface is the starter, not what the
      stress is:
      laminate                   t mm  tau_yz MPa       interface  MS vs ILSS
      spar cap                   4.14        1.68           -45/0       +12.5
      root-joint pad             8.29        1.17          -45/90       +18.4
      shear web                  0.99        none               -           -
      fuselage shell             5.00        0.08            0/45      +271.8
      bay-edge longeron          2.37        0.17           -45/0      +135.9
      A +-45 twill web shows NO free-edge driver at all: a balanced woven
      ply has zero shear coupling, so no ply wants a different transverse
      strain from its neighbour. That is a real property of the choice of
      form, not an artefact of the estimate.
      RULES: never a 0 next to a 90; group no more than 2 plies of one
      angle; wrap every machined edge with one +-45 twill ply or seal it
      with neat resin; no edge is left as a saw cut.
      EVERY STACK IN THIS MODULE SCANNED AGAINST ITS OWN TWO RULES —
      reported, not asserted:
      laminate                     plies  0-next-to-90  largest group   verdict
      spar cap                        14             0             10   see below
      shear web                        4             0              1   OK
      wing skin (solid)                2             0              1   OK
      rib                              2             0              1   OK
      root-joint pad                  28             0             10   see below
      fuselage shell                   4             0              1   OK
      frame                            3             0              1   OK
      bay-edge longeron                8             0              4   see below
      hardpoint pad (quasi-iso)       16             0              2   OK
      firewall                         6             0              1   OK
      tail boom                        8             0              4   see below
      The stacks that fail the GROUPING rule fail it for the same
      reason and it is not an oversight: a spar cap, a bay longeron and
      a boom are AXIAL members, and an axial member is a block of
      zero-degree plies by definition. The rule exists to stop a
      designer stacking a block by accident; here the block IS the
      design, and the price is paid explicitly — the free-edge estimate
      above and the ply-drop check in 4.2 are exactly the two analyses a
      grouped 0-block makes necessary. No laminate in the module has a 0
      ply against a 90 ply.

  6.4 CORE AND CORE RAMPS
      The core is selected by four numbers, and the one usually quoted
      (shear strength) is the one with the most margin:
        panel shear demand at q_D 0.82 kPa      0.034 MPa
          H80 class shear strength                1.15 MPa   MS +32.5
        face wrinkling needs E_c*G_c >= 2.28e+12 Pa^2
          H80 class E_c*G_c            2.16e+15 Pa^2   ratio 946
        VACUUM BAG flatwise compression, one atmosphere  101 kPa
          H80 class flatwise strength             1.40 MPa   MS +12.8
        machinability: below about 60 kg/m^3 a 3:1 ramp cannot be sanded
          without crumbling the cell walls. THAT is what selects H80 —
          not any of the three margins above, and the honest statement is
          that this core is chosen by process, not by load.
      RAMPS, 3:1 at every core termination:
        wing skin and aileron     core  3.00 mm -> ramp run   9.0 mm
        fuselage shell            core  4.01 mm -> ramp run  12.0 mm
      Every ramp ends in a solid-laminate land at least 36 mm wide before
      any fastener, cutout edge or bond. A fastener through core is a hole
      in a foam block; it needs a potted insert or a solid land, and this
      aircraft uses solid lands because potting is mass with no stiffness.

  6.5 BONDED JOINTS — overlap computed, not drawn
      Volkersen elastic shear-lag with a 0.20 mm controlled
      bondline, adhesive G 1.1 GPa, design shear 30 MPa (hot/wet).
      bond                               N N/mm   L_lag    30t   L mm  tau_pk      MS
      shear web to spar cap               18.71     0.6   29.6   29.6     7.0   +3.27
        web shear flow V_ult/h, layer 2's own reduction; peak/average 11.12
      skin to spar cap (torsion)           0.61     0.1   14.8   14.8     0.3  +92.16
        Bredt shear flow T/(2A) at the root; peak/average 7.80
      rib flange to skin                   0.77     0.1   14.8   14.8     0.6  +51.56
        Brazier crushing per rib bay over the bonded flange length; peak/average 10.94
      tail boom into fuselage socket     208.52    19.2   71.0   71.0    29.7   +0.01
        boom root running load M/(pi r^2) into a doubled socket; peak/average 10.14
      THE ONE THAT HAD TO BE DESIGNED: the tail-boom socket.
        An elastic lap has a CEILING. As the overlap grows the ends
        saturate and the peak tends to P*lambda/2, so past that length
        more overlap buys nothing at all.
        boom root moment 590 N.m -> running load 209 kN/m
        against the BARE 5 mm shell (E*t 33 MN/m) the ceiling is 48 MPa
        against a 30 MPa adhesive: NO OVERLAP CLOSES THAT JOINT.
        4 UD 0-plies in the socket raise E*t to 145 MN/m, ceiling 29.7 MPa -> it closes,
        at a socket length of 71 mm and 22 g of doubler. The fix is STIFFNESS, not length.
      Every bonded faying surface is peel-plied and the peel ply is
      removed WET, immediately before bonding. A sanded, solvent-wiped
      surface is the single most common cause of a bond that tests fine
      and fails in service.

  6.6 THROUGH-THICKNESS AND FITTING PULL-OFF
      No laminate on this aircraft has a through-thickness ALLOWABLE:
      the only interlaminar number here is ILSS 22.7 MPa, knocked down
      from a short-beam value that has not been measured on this material.
      Every fitting is therefore designed so the through-thickness load is
      a SECONDARY consequence of eccentricity, never a primary path:
        wing root (cap fitting)      pull-through MS  +58.58
        catapult shoe                pull-through MS   +1.27
        forward pickup (spar frame)  pull-through MS   +1.90
        aft pickup (recovery frame)  pull-through MS   +2.97
        firewall / engine mount      pull-through MS   +5.28
      A fitting that puts a primary tension load through the thickness of
      a laminate has to be a through-bolted metal fitting with a bearing
      plate on the far face, and none of the joints above is one.

  6.7 LIGHTNING AND EMI — what is claimed, and it is not much
      The shell laminate conducts along its fibres and almost not at all
      across them. Computed from Vf 0.450 and a carbon axial
      resistivity of 16 uohm.m:
        shell in-plane conductivity 14,076 S/m
        sheet resistance            72.0 mohm/sq
        the same gauge in aluminium 29.0 uohm/sq  — carbon is 2,486x worse
      NO LIGHTNING PROTECTION IS CLAIMED. A zone-1 strike attachment on
      this airframe would blow a hole in the shell, and there is no mesh,
      no diverter and no bonded metallic path to take the current. The
      honest consequence is an OPERATING LIMITATION, and it belongs in
      the flight manual, not in a margin: VMC only, no operation within
      convective cloud or within 10 NM of an observed cell.
      If a later requirement demands it, the cost is computable now:
      expanded copper foil at 73 g/m^2 over the 2.43 m^2 of loft-derived
      wetted area is 177 g of airframe, plus its resin and its bonding straps.
      WHAT *IS* CLAIMED is EMI bonding: every metallic fitting, the engine,
      the fire barrier and every antenna ground plane are strapped to one
      structural ground with a bond resistance <= 2.5 mohm, measured at
      build and at every major inspection. That is a REQUIREMENT with an
      acceptance number, and it is testable with a milliohm meter.

  6.8 DAMAGE TOLERANCE, THE ADL AND REPAIR
      BVID is defined here as a 0.3 mm residual dent (AC 20-107B practice);
      the impact energy that produces it in THIS laminate is a D7136
      coupon result and is not known yet — it is panel 8 of section 2.
      The ALLOWABLE DAMAGE LIMIT is computed, not quoted: a delamination
      is harmless until the sub-laminate over it buckles, so the ADL is
      the diameter that is still stable at the part's own ultimate strain
      (clamped circular plate, eps_cr = 1.223*(h/a)^2):
      part                       t mm   eps_ult  sub h mm  ADL dia mm  scarf patch dia mm
      spar cap                   4.14      2326      0.59        27.2                 193
      wing skin face             0.49      2326      0.25        11.3                  31
      fuselage shell face        0.99       130      0.25        47.9                  87
      (eps in microstrain. The fuselage shell's ADL is large because the
      shell is barely strained at all — its real damage limit is a
      handling and puncture rule, not a strain one.)
      REPAIR PHILOSOPHY, three categories and no fourth:
        within the ADL          no action, record and fly
        beyond ADL, in a skin   1:20 scarf repair, wet layup, vacuum bag, 85 C post-cure
                                — the patch diameters above are what that
                                  costs on each part
        any damage in a spar cap, a root joint pad, the catapult pad or a
        recovery pickup pad     NOT REPAIRABLE. Replace the component.
        A scarf repair restores a fraction of a laminate's strength that
        depends on a bondline nobody can inspect, and none of those four
        parts has the margin to spend on it.
      IS 1:20 THE RIGHT SCARF? Checked, not assumed. Over a
      1:m scarf the bond carries tau = sigma/m; the cap laminate runs at
      166 MPa at ultimate, so the ADHESIVE alone needs only
      1:5.5. The 20:1 used here is 3.6x that, and it is set by the
      SAME rule as the ply drops in 6.1 — a repair ply is a ply drop run
      backwards, and it gets the same 1:20 land. Using one
      number for both is the point: a shop cannot hold two taper rules.

============================================================================================
7. MASS ROLL-UP — the ply-built structure against the budget
============================================================================================
  Every mass below is an AREAL WEIGHT times an AREA, or a laminate
  density times a volume. Nothing is a fraction of anything.
  cured areal weights, from section 1:  UD 419   twill 349   E-glass 304 g/m^2
  cured laminate density 1414 kg/m^3, core 80 kg/m^3, lead 11340 kg/m^3

  WING
    wing box, integrated (caps, webs, skins, ribs, ailerons, paint, bond)    6890 g
      spanwise integral of the section-4 laminates, both wings
    aileron servos                                             170 g
      `flutter`'s assumed servo mass, imported
    aileron mass balance (lead)                               1256 g
      628 g per aileron on a 15.4 mm arm — `flutter`'s requirement
    BUILT                                                     8316 g
    layer 1 budget: 'wing structure'                          7340 g
    OVERRUN                                                   +976 g   (1.13x)

  FUSELAGE
    shell (sandwich, full wetted area)                        3968 g
      loft wetted area 2.312 m^2 x 1.716 kg/m^2
    frames                                                     283 g
      6 frames, 1500 mm perimeter x 30 mm deep
    centre keel web                                            563 g
      frame laminate over the bay length + one frame bay each end (1680 mm)
    bay cutout: 2 edge longerons                               141 g
      8 UD plies x 25 mm x 840 mm
    bay cutout: corner doublers                                 36 g
      4 corners, 4 +-45 plies, 40 mm past each corner
    bay side walls                                             179 g
      recess closeouts, both sides of the bay
    catapult-shoe pad                                           21 g
      8 plies over 62 cm^2
    forward pickup (spar frame) pad                             21 g
      8 plies over 62 cm^2
    aft pickup (recovery frame) pad                             16 g
      8 plies over 48 cm^2
    firewall (E-glass + CRES barrier)                          686 g
      4.99 kg/m^2 over 1376 cm^2
    wing-root joint pads (4, in the carry-through)             324 g
      28-ply pad-up, 4 pads
    paint, primer + topcoat                                    208 g
      90 g/m^2 over the wetted area
    bondlines and fillets (shell/frame/keel joins)              88 g
      20 mm lands at every frame and keel join
    BUILT                                                     6533 g
    layer 1 budget: 'fuselage structure'                      7237 g
    UNDERRUN                                                  -704 g   (0.90x)

  EMPENNAGE AND BOOM
    horizontal tail                                            804 g
      skin 466 + caps 227 + 7 ribs 21 + paint 60 + bond 31 g
    vertical tail                                              755 g
      skin 537 + caps 79 + 5 ribs 51 + paint 69 + bond 19 g
    tail boom                                                  941 g
      8-ply tube 2.37 mm wall over 1.52 m, + socket doubler
    BUILT                                                     2500 g
    layer 1 budget: 'tail surfaces + booms'                   2897 g
    UNDERRUN                                                  -398 g   (0.86x)

  TOTAL, ply-built primary structure                       17.35 kg
  layer 1 budget for the same three rows                   17.47 kg
  UNDERRUN                                                 -0.13 kg   (0.99x)
    THE SIGN OF THIS LINE HAS CHANGED WITH THE RE-BASELINE, and it is
    worth saying plainly rather than leaving it to be read off a table.
    This module was written against a lighter aircraft and found the
    ply-built primary structure OVER layer 1's budget. At 52.22 kg
    layer 1's own structural rows have grown faster than the plies
    needed to carry the new loads, and the three rows now come in
    0.13 kg UNDER in total. That is NOT a result to bank:
      WING still OVERRUNS by +976 g (1.13x) —
      the net is a cancellation between rows, not a margin on any one of them.

  ADJUDICATION AGAINST `flutter`
    `flutter` builds the wing bottom-up from a SMEARED box — a 2-ply skin at
    a netting shear modulus, a rear web it added, a 12% bond allowance —
    and gets 7.85 kg against layer 1's 7.34 kg.
    This module builds the same wing from PLIES and gets 6.89 kg for the
    box — -12% against `flutter` — and then adds two items `flutter`
    does not carry: the servos it assumed (170 g) and the mass balance its
    own flutter requirement demands (1256 g of lead).
    Wing total 8.32 kg.
    THE LEAD IS THE FINDING. 1.26 kg of balance mass is
    17% of layer 1's entire wing budget and appears in no mass
    statement in the package. It is not optional: `flutter` requires the
    aileron CG on the hinge line. It IS reducible — on a 50 mm balance horn
    the same static unbalance needs 386 g, a saving of
    0.87 kg for a horn that has to clear the wing lower surface.

    `flutter` reports the tail + boom bottom-up at 2.51 kg (recomputed here from
    ae.uniform_box() and ae.boom_props(), not quoted) against the same
    2.90 kg budget. This module gets 2.50 kg from the plies. The two
    routes AGREE, which is the useful part: the tail budget is wrong by
    about a factor of two and two independent methods say so.

  WHERE THE FUSELAGE MASS ACTUALLY SITS  (UNDER its budget by 704 g)
    The shell is 3.97 kg of the 6.53 kg fuselage, and its thickness is
    not a structural result: layer 1's width closure 2*STORE_W + KEEL_W + 2*SKIN_T
    fixes SKIN_T at 5 mm with the payload fitting exactly, so the shell is
    5 mm because of a GEOMETRIC stack-up, not because anything loads it —
    section 5.1 shows margins of +35 and +147 on the only two loads it
    carries. The same four faces with no core weigh 1.395 kg/m^2 against
    1.716: a solid minimum-gauge shell is 0.74 kg lighter and still
    passes both loads, at the cost of impact resistance and of the
    430 mm width closure, which would have to be reopened.
    That is the second largest recoverable item in this roll-up — the
    balance-horn trade below is larger at 0.87 kg — and it is a
    LAYER 1 decision, not a laminate one.

  WHAT IT DOES TO THE AIRCRAFT
    Carrying it: MTOW 52.22 -> 52.10 kg  (-0.2%)
      wing loading   20.89 -> 20.84 kg/m^2
      stall speed    16.72 -> 16.70 m/s  (-0.1%)
      root bending at n_ult 7.07: 1,721 -> 1,716 N.m
      catapult energy 10.5 -> 10.5 kJ  (-0%) at an exit speed of
        20.1 -> 20.0 m/s — the launcher is sized in `sd` for the first number
      spar cap area demanded by the deflection limit: 90.4 -> 90.2 mm^2
        (sd.spar_size() returns 90.2 mm^2 for the heavier aircraft — it
         ignores the M_ult it is given in the branch that governs; UPSTREAM FINDING 4)
      the spiral: 1170 g of built cap x 0.998 = another -3 g,
        so one turn of the spiral moves the mass by 2.2% of the roll-up delta
        and converges — the sign of the spiral follows the sign of the
        delta, and at this baseline the delta is negative.
    Banking it: at a FIXED 52.22 kg MTOW the 0.13 kg is margin, not payload —
      it is 0.04 of one 3.5 kg store and 0.03x the 4.60 kg
      mission fuel, i.e. it buys nothing the mission can use. AND IT IS
      NOT BANKED HERE, for two reasons stated rather than hidden:
        - the wing row still overruns by +976 g, and a net that
          is only net because two other rows came in light is not a
          margin on the part that is heavy;
        - this roll-up is PRIMARY STRUCTURE ONLY. It carries no
          fasteners, no systems installation, no wiring and no
          fairings or access panels, and every one of those is
          additive. A 0.99x that has to absorb them is not 0.99x.
      The recoverable items below are therefore still live and are what
      the wing row would have to be paid out of:
        solid shell instead of the 5 mm sandwich       0.74 kg   (reopens the width closure)
        balance horn instead of distributed lead  0.87 kg   (aerodynamic and kinematic cost)

============================================================================================
UPSTREAM FINDING — defects found in layers 1-2. Nothing upstream is edited.
============================================================================================
  1. fischer26m_sd.py binds MIN_PLY TWICE at module scope.
       line 161   MIN_PLY = MIN_PLY_WET      = 0.30 mm   'wet layup, not prepreg'
       line 336   MIN_PLY = 0.25e-3          = 0.30 mm   'typical prepreg'
     The second binding wins. Every importer, including this module and
     `flutter`, sees 0.30 mm — the PREPREG value — while the file's own
     material note and `flutter`'s skin both use the WET value. The two
     bindings are 0% apart.
     WHERE IT BITES: sd.spar_size() uses MIN_PLY twice —
       minimum gauge  3 x MIN_PLY:  0.90 mm as bound, 0.90 mm as intended
       web rounded up to a whole ply:  1.20 mm as bound, 1.20 mm as intended  (+0%)
     CORRECTED NUMBER: the layer-2 web is 1.20 mm, not 1.20 mm.
     THIS MODULE'S CHOICE: neither. The material system here is WET
     LAYUP (section 1), so the wet binding is the correct one — but this
     file does not use either literal. Its ply thickness is DERIVED from
     a purchasable areal weight: t = FAW/(rho_f*Vf) = 0.296 mm for the
     240 gsm UD and 0.247 mm for the 200 gsm twill. That lands within
     1.3% of layer 2's WET value and 1% from the prepreg one, which is
     independent evidence about which binding was meant.

  2. fischer26m_sd.py line 114: E_WEB is not a +-45 laminate modulus.
       layer 2   E_WEB = 15 GPa
       CLT       E_x of [+45/-45]s in THIS material = 10.29 GPa
       layer 2 is +46%.
     WHERE IT BITES: the web is buckling-critical and layer 2's own
     t_buckle = (V*h/(k_s*E))^(1/3) goes as E^(-1/3), so the correct
     thickness is 1.134x what layer 2 computed:
       1.17 mm -> 1.33 mm.
     CORRECTED NUMBER: E_WEB = 10.29 GPa; t_web_buckle = 1.33 mm.

  3. fischer26m_sd.py lines 396-404: an ISOTROPIC buckling formula on
     an orthotropic laminate, using its IN-PLANE modulus.
       layer 2's form at the adopted thickness     11,129 N/m
       orthotropic (Whitney ch.5, D11/D22/D66)     23,792 N/m   beta 0.409
       layer 2 is -53%.
     Buckling is a BENDING instability: it wants D11 and D22, and for a
     +-45 laminate the in-plane and flexural moduli are different
     numbers. The two errors in findings 2 and 3 push OPPOSITE ways,
     which is why layer 2's web is not obviously wrong — it is wrong
     twice.

  4. fischer26m_sd.py spar_size(M_ult, V_ult) ignores M_ult in the
     branch that governs.
       call                          A_str   A_stiff    A_cap   driver
       spar_size(M_ult,   V)          60.8      90.4     90.4   stiffness
       spar_size(2*M_ult, V)         121.6     180.8    180.8   stiffness
       spar_size(10*M_ult,V)         608.1     903.9    903.9   stiffness
     A_stiff is IDENTICAL in all three: multiply the root moment by ten
     and the deflection-limited cap area does not move at all. The cap
     only changes when strength eventually overtakes a stiffness number
     that was computed for a different aeroplane. The reason is that
     tip_deflection() calls spanwise_loads() with the MODULE-LEVEL MTOW
     rather than with the moment it was handed. The function is not a
     function of its own argument wherever stiffness governs — which is
     everywhere on this aircraft.
     WHERE IT BITES: section 7's mass spiral cannot be closed through
     layer 2's API. At the 0.99x structural mass section 7 finds, spar_size()
     still returns 'stiffness' and the same 90.4 mm^2, while the real tip
     deflection has moved off its own limit by the mass ratio — the bug is
     the same whichever way the roll-up lands, because the function is
     insensitive to its own argument in both directions. Section 7
     closes it in closed form instead (A ~ m at a fixed deflection
     limit), which is the answer the bisection would give if it were
     passed the load it was handed.

  5. fischer26m_sd.py line 116: RHO_CFRP is heavier than the fibre
     volume implied by the file's own E_UD.
       layer 2   RHO_CFRP = 1500 kg/m^3
       derived   Vf 0.450 from E_UD 95 GPa -> 1414 kg/m^3 at 2% voids
       layer 2 is +6.1% — CONSERVATIVE.
     Every laminate mass in layers 2 and 3 is therefore 6.1% heavy
     before any layup is drawn, including `flutter`'s 7.85 kg wing. This
     module uses the DERIVED density, so section 7's overrun is not
     inflated by it: correcting layer 2's density would make the budget
     harder to meet, not easier.

  6. fischer26m_sd.py line 510 and fischer26m_rec.py line 1306 give
     two different bearing allowables for the same kind of joint.
       sd.joint_report()   'OK vs ~350 MPa typical'   350 MPa, in a
                            report line, with no constant behind it
       rec.SIG_BRG_WET     250 MPa, named, and qualified 'wet-laid'
     They disagree by +40% and the higher one is a PREPREG number.
     THIS MODULE uses rec.SIG_BRG_WET (250 MPa) for every joint, imported,
     and ASTM D5961 in the section-2 programme is what settles it.
     WHERE IT BITES: nowhere yet — every joint in section 5 passes
     bearing by a wide margin and is sized by BYPASS or PULL-THROUGH.
     But layer 2's line would pass a joint at 1.4x the wet allowable.

  7. fischer26m_rec.py: E_OVER_D is applied to a CARBON pad as well as
     to the aluminium lug, and the pad mass is charged on that envelope.
       rec.E_OVER_D = 2.0, commented 'for the lug AND the laminate pad'.
       It is CORRECT for the lug: rec.SIG_AL_BRG = 890 MPa is an MMPDS
       7075-T651 bearing allowable tabulated at e/D = 2.0, so the two must move
       together and this module does NOT import it for the lug.
       It is NOT correct for the pad. rec.recovery_mass() charges each
       pickup pad over a 6D x 4D envelope, which is w/D 4, i.e. e/D 2
       on a laminate; CMH-17 vol.3 wants e/D >= 3 and w/D >= 6 for a
       bearing-critical composite joint. Section 6.2's table shows every
       pad still closing its bearing/bypass interaction at the lug ratio,
       so this is a MASS finding, not a strength one:
       forward pickup (spar frame)            8.6 cm^2 charged ->   62.2 cm^2 needed  (+620%)
       aft pickup (recovery frame)            8.6 cm^2 charged ->   48.4 cm^2 needed  (+460%)
     CORRECTED: rec's pad envelope is 6D x (s/D*(n-1) + 2*e/D)D at e/D 3.
     WHERE IT BITES: the recovery-system mass, and through it the aft CG
     that `rec` itself reports as its closest margin. Section 7 of this
     module uses its OWN pad areas, so nothing here is built on the
     under-count.

  selfcheck: 56 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED, IMPORTED OR CITED
============================================================================================
  * fibre transverse and shear moduli E_f2 15 GPa, G_f12 27 GPa, nu_f12 0.28
      HANDBOOK ESTIMATES. No carbon-fibre maker publishes them, because they
      cannot be measured on a 7 um filament. They set E2 and G12 through
      Halpin-Tsai and therefore every off-axis stiffness in the file. The
      D3039-90 and D3518 coupons in section 2 measure the LAMINA values
      directly, which makes all three irrelevant the day they are cut.
  * neat resin E_m 3.2 GPa, nu 0.35, rho 1150 kg/m^3, sigma_mu 75 MPa, CTE 60
    um/m.K, linear cure shrinkage 0.6%
      TYPICAL amine-cured laminating epoxy. Not a data sheet: no resin has been
      selected by part number, only by the requirement that it post-cure to the
      Tg `install` assumed. The shrinkage figure sets the upper bound of the
      residual-stress bracket in section 3, and section 2's fourteenth panel
      replaces it with a measured stress-free temperature.
  * hand-layup fibre-waviness efficiency eta 0.90, void fraction 2%
      ASSUMED process quality. eta is what makes the back-solved fibre volume
      0.450 rather than 0.405; the void fraction moves the cured density, and
      every mass in section 7 with it, by about its own value. D2584/D3171
      burn-off on every tool measures both.
  * mean lamina strengths Xt 1200, Xc 700, Yt 40, Yc 130, S12 60 MPa
      HANDBOOK BAND for wet-laid carbon/epoxy at this fibre volume, NOT
      measurements. Every margin of safety in sections 4 and 5 is provisional by
      the width of that band. Section 2 is the programme that replaces them;
      until it runs, no margin in this file is a substantiation.
  * knockdown chain (environment / damage / B-basis scatter / process), e.g. Xc 0.80
    x 0.65 x 0.847 x 0.90 = 0.396
      ASSUMED factors inside the CMH-17 band. The B-basis factor in particular
      stands in for a real statistic: it depends on the measured coefficient of
      variation and the sample size, and with the 18 specimens per property the
      programme buys it becomes computable rather than assumed. It scales every
      design allowable and therefore every margin in the file.
  * product forms UD 240 gsm, twill 200 gsm, E-glass 200 gsm; woven crimp knockdowns
    0.92 on modulus and 0.90 on strength
      ASSUMED purchasable areal weights. Every ply thickness and every areal
      mass in the file follows from them, so section 7 scales with them
      directly. The crimp factors are the standard woven-versus-UD allowance and
      are measured by running the same D3039 coupons on woven panels.
  * core H80-class PVC/SAN at 80 kg/m^3, G 27 MPa, tau 1.15 MPa, flatwise 1.40 MPa;
    skin core 3.0 mm; ramp 3:1
      The properties are published H80-class figures; the 3 mm skin-core
      thickness and the 3:1 ramp are ASSUMED. Section 6.4 shows the core has
      roughly 30x margin on panel shear and 13x on the vacuum bag, so it is
      selected by whether a 3:1 ramp can be sanded on it — a shop judgement this
      file cannot compute.
  * adhesive G 1.1 GPa, design shear 30 MPa hot/wet, bondline 0.20 mm, rho 1200
    kg/m^3
      TYPICAL toughened epoxy paste. The bondline thickness is a process
      control, not a property, and it enters the shear-lag parameter as
      1/sqrt(t_a): a bondline twice as thick lowers lambda by 1.41 and raises
      what the tail-boom socket can carry by the same factor. It is the most
      load-bearing manufacturing tolerance in the file.
  * open-hole knockdown Kt_OHT 0.60 on unnotched laminate tension
      CMH-17 screening band for a quasi-isotropic carbon laminate at d/w ~ 1/6.
      It sets the bypass allowable at every bolted joint in section 5, and the
      joints there are bypass- and pull-through-critical rather than
      bearing-critical, so it is load-bearing. ASTM D5766 replaces it.
  * ply-drop ramp 1:20, stagger 20 t_ply, scarf repair 1:20
      ASSUMED shop practice, and deliberately the SAME number for the drop and
      the repair — a repair ply is a ply drop run backwards, and a shop cannot
      hold two taper rules. Section 6.8 shows the adhesive alone would allow
      about 1:5.5, so the taper is set by practice, not by a stress.
  * BVID dent depth 0.3 mm; clamped-disc buckling constant 1.223
      The dent depth is AC 20-107B practice, ASSUMED for this airframe. The
      buckling constant is the classical clamped circular plate result and is
      not assumed; what IS assumed is that a thin-film sub-laminate model is the
      right ADL criterion at all. D7136 and D7137 settle both.
  * free-edge boundary-layer width 1.0 laminate thicknesses
      The Pipes-Pagano SCALING, assumed as an order-of-magnitude screen. CLT has
      no sigma_z and no free edge; section 6.3 says which interface is the
      delamination starter, not what the stress there is. Only a 3-D analysis or
      an edge-replication coupon gives that number.
  * bolted-joint geometry minima e/D 3, s/D 4, D/t 0.5-3.0
      CMH-17 vol.3 PRACTICE, cited but not derived. They are geometry rules that
      keep the failure mode in bearing rather than shear-out or cleavage. They
      are not margins, and section 6.2 does not report them as margins. e/D here
      is DELIBERATELY NOT rec.E_OVER_D = 2.0: that ratio belongs to the
      aluminium pickup lug and is the ratio rec.SIG_AL_BRG is tabulated at,
      while this one belongs to the carbon pad the lug bolts to. Section 6.2
      re-runs every pad at both ratios so the distinction is checked rather than
      argued, and UPSTREAM FINDING 7 records where rec applies the metal ratio
      to a laminate.
  * structural layout layers 1-2 do not define: frame depth 30 mm, longeron width 25
    mm, cutout corner doubler 40 mm, tail rib pitch 200 mm, paint 90 g/m^2, adhesive
    fillet allowance 35%, rib flange factor 1.35
      ASSUMED layout. Layers 1-2 define no frames, no longerons, no ribs and no
      paint. Together these are about a fifth of the fuselage mass in section 7.
      The overrun there does not depend on any one of them, but it is not
      independent of the set, and that is stated rather than buried.
  * balance mass as distributed lead, rho 11340 kg/m^3, in the aileron nose
      The balance ARM is `flutter`'s and is imported. That the balance is
      distributed lead rather than a horn is an ASSUMPTION, and section 7
      computes what it costs: 0.87 kg more than a 50 mm horn. Neither has been
      chosen by anybody yet, and the aircraft cannot fly without one of them.
  * carbon axial resistivity 16 uohm.m; EMI bond resistance 2.5 mohm; expanded
    copper foil 73 g/m^2
      Typical PAN-carbon resistivity, ASSUMED. It supports only the statement
      that this airframe is three orders of magnitude worse than aluminium,
      which no plausible value changes. The bond resistance is a REQUIREMENT
      with a test behind it, not a computed result.
  * tail surface CL_max 1.0 with the control fully deflected
      CS-VLA/UL screening value, ASSUMED. It sets both empennage design loads in
      section 5.7, and through them the tail cap ply counts, the boom root
      moment and therefore the boom socket that section 6.5 had to design. A
      tunnel run or a panel method replaces it.

============================================================================================
WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT
============================================================================================
  CLOSED
    - a material system chosen against an upstream constraint (`install`'s 95 C bay)
      rather than a catalogue, with the lamina DERIVED from constituents and the
      fibre volume back-solved to layer 2's own E_UD (Vf 0.450, rho 1414 kg/m^3)
    - classical lamination theory written from scratch and VERIFIED against
      Jones' T300/5208 case to better than 1% before it is used anywhere
    - ply tables for thirteen primary parts, each with symmetry, balance, CLT
      stiffness, first- and last-ply failure by both criteria, and a margin
      against the load the layer-2/3 module that owns it computed
    - the spar-cap taper as a ply-drop schedule with ramp, stagger and an
      interlaminar check at every drop
    - shop rules with numbers: joint geometry, free edges, core ramps,
      bonded overlaps, pull-off, EMI bonding, an ADL and a repair philosophy
    - an allowables programme: 334 coupons across 36 panels, by ASTM standard
    - a ply-built mass roll-up, part by part, and what it does to MTOW
  NOT CLOSED
    - THE MASS. Ply-built primary structure 17.35 kg against layer 1's
      17.47 kg budget for the same three rows: -0.13 kg, 0.99x. Carried,
      MTOW goes 52.22 -> 52.10 kg. Paid for, it is -0.0 of the four stores.
      It is NOT tuned. 1.61 kg of it is recoverable — 0.87 kg on a balance
      horn and 0.74 kg on a solid shell — and both of those are
      decisions above this module: they reopen `flutter`'s balance and
      layer 1's fuselage width closure respectively.
    - THE FIREWALL. `install`'s bay runs 95 C against the 85 C limit its own
      post-cure requirement buys: 10 K short, and no stacking sequence
      fixes a resin. Three ways out are named in 5.6; none is this
      module's to choose. The 686 g E-glass panel and steel barrier are
      the right PART; they are not the answer to the temperature.
    - EVERY ALLOWABLE. Not one coupon has been cut. Every margin above
      is against handbook means through an assumed knockdown chain, and
      section 2 is the programme that replaces them. Until it runs this
      is a design, not a substantiation.
    - THE GJ SHORTFALL is real and quantified (0.78x what `flutter`
      assumed) and harmless at this flutter margin — but it is an open
      disagreement between two modules until a GVT settles it.
    - THE PRODUCTION PACKAGE. Drawings, GD&T, BOM, tooling, ply-cutting
      nests, assembly sequence, inspection and the ATP belong to module
      `mfg`, which consumes these schedules.
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Aeroelasticity](/chapters/fischer26m-aeroelasticity.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
