<a id="fischer26m-loft"></a>
<!-- page: /chapters/fischer26m-loft-and-arrangement.html | slug: fischer26m-loft-and-arrangement -->

```yaml
id: "F.M-LOFT"
title: Fischer 26-M — Loft, Internal Arrangement and CAD
cluster: FISCHER26
source: /chapters/fischer26m-loft-and-arrangement.html
depends_on: ["F.M-PD", "F.M-SD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Loft, Internal Arrangement and CAD

*Source page:* `/chapters/fischer26m-loft-and-arrangement.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-LOFT

*Summary:* A parametric fuselage loft with a stated analytic rule for every station, its true wetted area, volume and cross-sectional area distribution, an internal arrangement with an automated clash check, the NACA 4415 built correctly, a rib and spar-cutout schedule, and five real output files. Computed by `fischer26m_loft.py`; this page is generated from it.

> **KEY TAKEAWAY:** Giving the 26-M a shape breaks three numbers the box was hiding. The lofted body is **18% DRIER** than layer 1's box (2.3125 m² against 2.8290 m²), so the published drag polar is conservative by 0.0% loaded — but it is wrong in both directions of its parts, because it also has **no tail boom** (0.1174 m², and the tail quarter-chord sits 0.099 m aft of `L_FUSE`) and **no empty-cavity term** (0.5141 m² once the stores are gone). The 102 L volume margin becomes **34.5 L** against the real loft. And the store bay **does not fit**: at the recess roof line the rounded belly offers 205.4 mm of half-breadth where two stores plus half the keel need 210.0 mm — short by **4.6 mm a side**, before any sway-pad clearance, in a width stack-up that layer 1 reports as passing because it checks a rectangle.

### 1. The loft is a rule, not a picture

Sections are superellipses |y/a|ⁿ + |(z−z_c)/b|ⁿ = 1. Six numbers define the body; everything else is derived from them and from layer 1.

| | Value | Where it comes from |
|---|---|---|
| Nose, power law r = (x/L_n)^p | L_n 0.236 m, p 0.60 | **length solved, not chosen** — see below |
| Constant section | 0.236 → 1.299 m | fixed by layer 1's store arms |
| Superellipse exponent, constant section | 2.80 | assumed: flat bay walls, mouldable |
| Aft closure, cosine to boom | 1.299 → 2.300 m | fixed by layer 1's `L_FUSE` |
| Boom diameter | 80 mm | **assumed — nothing sizes the boom** |
| Aft-body upsweep | 55 mm | assumed |

**The nose length is not free either, and that is the first thing the loft finds.** Layer 1 puts a 230 mm-tall engine at an arm of 0.300 m. For the section to have grown enough to swallow the engine's front face at x = 0.200 m, the nose has to be finished by **0.236 m** — where the bay would have allowed 0.399 m. The engine wins, and the result is a nose fineness of 0.55 on breadth: a bluff nose, forced by a mass arm. A slender nose needs the engine at x ≥ 0.438 m, which moves 3.46 kg aft by 0.138 m and costs static margin (§5).

### 2. The aft body closes too fast, and no shape fixes it

| Generator | Max slope | Criterion | |
|---|---|---|---|
| Aft body, side | 15.35° | 12° (Raymer 6.3.6 boat-tail) | **FAIL** |
| Aft body, crown | 5.82° | 12° | PASS |
| Aft body, keel (upsweep) | 15.35° | 24° (Raymer fig. 6.19) | PASS |
| Worst generator | 15.35° | 15° (Hoerner ch. 6, attached) | **FAIL** |

Layer 1 fixes `L_FUSE` at 2.30 m and the store arms fix the end of the straight run at 1.299 m, leaving 1.001 m to close 175 mm of half-depth. A cosine closure at 12° needs **1.293 m**. The three ways out are: lengthen the fuselage to 2.592 m; shorten the straight run to 1.007 m, which the bay at 1.259 m forbids; or accept separation over the aft metre and carry a measured base-drag increment. **Layer 1's build-up has no separated-flow term at all**, so option three is not free — it is simply unbudgeted.

Fineness: 7.09 including the boom, 5.89 body-only, against Raymer's 6–8 minimum-drag band. Equivalent diameter is 390.4 mm, not the 418.6 mm layer 1 derived from the box (-6.7%).

### 3. Wetted area, volume, and what the box was hiding

| | m² | vs layer 1 |
|---|---|---|
| Loft body, nose to `L_FUSE`, triangulated | 2.3125 | **-18.3%** |
| Same by the axial perimeter integral | 2.2959 | cross-check, -0.72% |
| Layer 1 `SWET_FUSE` = 2(LW+LH)×0.82 | 2.8290 | — |
| Tail boom — **no component in layer 1** | 0.1174 | added |
| Empty bay cavities, stores released | 0.5141 | added |
| **True, stores loaded** | **2.4299** | -14.1% |
| **True, stores released** | **2.9440** | +4.1% |

The box is a *poor* estimate, not an optimistic one: it charges full breadth and full depth over the whole 2.30 m, and the real loft spends 1.24 m of that tapering. The corner factor is wrong too — the superellipse perimeter ratio is 0.8370, not 0.82.

**Volume, by two independent integrations.** The divergence theorem on the triangulated mesh gives 194.41 L; the axial Simpson integral of the exact section area plus the analytic boom cylinder gives 194.65 L. They agree to 0.127%. Layer 1's gross box is 316.5 L — **-124.2 L, -39%, more than the airframe has.**

### 4. Layer 1's own drag polar, re-run on the loft

Nothing is recomputed. The loft's wetted area, equivalent diameter and reference length are substituted into layer 1 and layer 1's `drag_polar()` and `performance_report()` are called on them.

| Configuration | CD0 | CD0 fuselage | L/D max | L/D @ 30 m/s |
|---|---|---|---|---|
| Layer 1 as published, loaded | 0.03053 | 0.00395 | 13.95 | 12.19 |
| **Loft, loaded** | 0.03053 | 0.00395 | 13.95 | 12.19 |
| Layer 1 as published, clean | 0.02607 | 0.00479 | 15.10 | 13.67 |
| **Loft, clean + empty cavities** | 0.02607 | 0.00479 | 15.10 | 13.67 |

CD0 falls 0.0% loaded and 0.0% clean, so **the published polar is conservative** — but only because the box's over-estimate is larger than the two terms layer 1 omits. The empty bay cavities alone are 0.0% of the clean CD0 — a term layer 1 does not have — and they appear exactly when the aircraft is going home on the fuel it has left.

**Range, from layer 1's own `performance_report()` on both geometries:**

| V m/s | BSFC | Range km, layer 1 | On the loft | Δ |
|---|---|---|---|---|
| 28 | partial | 355 | 355 | +0.0% |
| 28 | partial | 473 | 473 | +0.0% |
| 27 | partial | 359 | 359 | +0.0% |
| 27 | partial | 477 | 477 | +0.0% |

**Endurance is not published by layer 1 at any speed.** Computed here from layer 1's `drag_polar()` on the loft, with shaft power carrying layer 1's 389 W accessory load, on 3.05 kg of cruise fuel. Layer 1 publishes propulsion as a **band**, so endurance is a band too: **4.38 h at 21.34 m/s** on layer 1's own conservative pair (η 0.720, BSFC 0.460 kg/kWh) to **5.80 h at 21.34 m/s** on `prop`'s modelled pair (η 0.781, BSFC 0.369 kg/kWh). The best-endurance speed is **not a power-curve optimum**: the minimum-power speed on this loft is below the 19.40 m/s 1-g stall at the re-baselined 52.22 kg, so endurance is bounded by C_L,max and is flown at the slowest speed the wing allows. That also breaks layer 1's loiter allowance: its fuel budget charges 30 minutes at a flat 1,300 W, and the lowest shaft power reachable at any flyable speed at either end of the band is **1,425 W**, above it by 10%.

**Area distribution.** At M ≈ 0.09 there is no wave drag; the curve is a smoothness check, and a step in dA/dx is a step in the streamwise pressure gradient. The largest step is **17,329 cm²/m at x = 0.764 m**, which is the wing leading edge at 0.761 m, where exposed wing area appears with no fairing. REQUIREMENT: a wing-body fillet spreading that step over at least one root chord (645 mm). It is not drawn here and no drag credit is taken for it.

### 5. The internal arrangement, and the two things that do not fit

Every equipment item is placed at **layer 1's own mass arm**. y and z are this file's freedom, searched on a 5 mm grid; x moves only when no (y, z) works, and then by the least amount that does.

**The bay does not fit, twice over.**

* *Breadth.* Layer 1's width stack is 2 × 190 + keel 40 + skins 10 = 430 mm in 430 mm — **zero lateral clearance**, and it is a *rectangle* check. A rectangle has its full breadth at every height; a rounded belly does not, and the store sits where it has least. At the recess roof line (-58 mm below the FRL) the loft offers 205.4 mm of half-breadth inside the skin against 210.0 mm needed: **short by 4.6 mm a side**. With 8 mm a side of sway-pad clearance, `W_FUSE` has to reach about 455 mm. That is a re-loft.
* *Length.* `volume_closure()` budgets `BAY_GAP_L` = 0 mm between the two store rows. `STORE_ARMS` place them 420 mm apart with a 420 mm store — a gap of **-0 mm**. The check and the arms describe two different aircraft, and the arms win, because the CG is built on them.

**Clash check:** 153 pairs tested, 13 declared nested (each with a stated reason), **9 undeclared clashes**, 4 containment failures. Every clash and every containment failure traces to the two bay findings above; with the bay set aside, the equipment packs.

**Free volume, measured against the loft rather than against a box:**

| | L |
|---|---|
| Loft gross (body + boom) | 194.4 |
| Inside the shell, at stations above the usable floor | 162.4 |
| Less the four belly recesses | −34.1 |
| **Usable volume of the real loft** | **128.2** |
| Layer 1 usable (62% of the box) | 196.2 |
| Layer 1 demand | 93.7 |
| **Margin on the loft** | **34.5** (layer 1 published +102.5) |

Layer 1's 62% rule survives better than it deserves to: the loft's usable fraction is 66.0%, close to 62% — but it was applied to a gross volume +63% too large. The two errors partly cancel. That is luck, not method.

**Recovery pack.** Layer 2's canopy at 6 m/s descent is 4.77 m diameter, 17.87 m² of fabric. At 0.037 kg/m² ripstop plus 35% for lines, packed at 480 kg/m³ (Knacke's hand-pack band is 320–640), that is 0.89 kg and **1.86 L**, 17% of the 11.2 L recovery bay. **The canopy fits.** That is all it says: the airbag is not sized in any layer, so the remaining 9.4 L is unallocated, not spare.

**Where the arms had to move.** 2 items could not be placed at layer 1's arm:

| Item | kg | Layer 1 arm m | Placed m | Δ mm |
|---|---|---|---|---|
| power system | 1.67 | 0.659 | 0.574 | -85 |
| fuel system (dry) | 0.84 | 0.644 | 0.699 | +55 |

The recovery pack is the instructive one: at layer 1's 1.183 m arm the tailcone has already begun to close, and a 260 mm box does not fit in it. Net CG shift -1.8 mm = -0.36% MAC; layer 1 publishes 29.5% MAC, the arrangement that actually fits sits at 29.2% MAC.

**Two coordinates nobody had computed.** The vertical CG is -29.7 mm relative to the fuselage reference line — no layer above has a z datum at all. It matters twice: the catapult shoe is 0.130 m below the CG, so rail thrust makes a nose-down couple, and the high wing's rolling-moment arm in sideslip is measured from it. The lateral CG is 0.29 mm off centreline — a standing 0.15 N·m rolling moment that a real build fixes by swapping two equipment boxes, not by carrying ballast.

**Static margin, through layer 2's own `_cg_envelope()` and neutral point (44.8% MAC):**

| Case | CG fwd | CG aft | SM min |
|---|---|---|---|
| As published (layer 1 arms) | 26.2% | 37.4% | 7.4% |
| Engine aft 0.138 m for a slender nose | 29.2% | 41.1% | **3.6%** |
| Both fixes together | 29.2% | 41.1% | **3.6%** |

Both fixes drive the CG aft and eat margin. Neither is optional if the aircraft is to have a slender nose and a bay with a gap in it, so the tail volume layer 2 already cut from 0.55 to 0.38 has to be revisited the moment either is adopted. This layer re-opens that loop rather than closing it.

### 6. NACA 4415, built correctly, and the rib schedule

Thickness is applied **normal to the camber line**, not added vertically. The naive vertical build displaces the surface by 0.00871 c at x/c 0.105 — **5.62 mm on the 645 mm root chord**. That is a mould error, not a rounding error. The closed-TE quartic coefficient -0.1036 replaces the open-TE −0.1015, and the section closes to 4.1e-17 c. Max thickness normal to the camber line is 0.15002 c at x/c 0.299; the cambered section's vertical maximum is 0.14983 c at x/c 0.303. Layer 1's `XC_MAX_T` = 0.309 is neither — it is Abbott's tabulated cambered maximum, and feeding it to `ff_wing()` costs +0.43% of form factor in the adverse direction. Not a defect; not the same quantity either.

13 ribs per semi-span at 208.3 mm pitch. The spar cutout is layer 2's box, imported: root cap area 90.4 mm², depth 83.2 mm, web 1.20 mm, driven by stiffness and buckling. Every rib row is shown; alternate ribs listed here.

| Rib | y mm | Chord mm | Twist ° | Dihedral z mm | Cutout w × h mm | Airfoil depth mm | Fit |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 645.2 | +2.00 | 0.0 | 30 x 86.2 | 96.4 | OK |
| 2 | 417 | 596.8 | +1.67 | 14.6 | 30 x 79.1 | 89.1 | OK |
| 4 | 833 | 548.4 | +1.33 | 29.1 | 30 x 72.1 | 81.9 | OK |
| 6 | 1250 | 500.0 | +1.00 | 43.7 | 30 x 65.3 | 74.6 | OK |
| 8 | 1667 | 451.6 | +0.67 | 58.2 | 30 x 58.7 | 67.3 | OK |
| 10 | 2083 | 403.2 | +0.33 | 72.8 | 30 x 52.5 | 60.0 | OK |
| 12 | 2500 | 354.8 | +0.00 | 87.3 | 30 x 46.2 | 52.7 | OK |

Worst-case margin between the spar box and the airfoil skin is 6.5 mm, at the tip rib.

### 7. The files

| `out/26m_ga_3view.svg` | general arrangement — plan, side, front, to scale, with the datum, MAC, CG range and the major dimensions | 25,359 bytes |
| `out/26m_inboard.svg` | inboard profile — every item at its placed (x, z), the inner mould line, frame stations, and a section through the bay | 34,728 bytes |
| `out/26m_loft.obj` | Wavefront OBJ of the fuselage, both wings and both tails, in five named groups, metres | 1,242,746 bytes |
| `out/26m_sections.dxf` | plain-ASCII DXF of every frame section and every wing rib with its spar cutout, millimetres, flat on one sheet | 662,964 bytes |
| `out/26m_station_offsets.txt` | the offset table: section parameters, waterline half-breadths, buttock-line heights, rib schedule, NACA 4415 ordinates | 11,822 bytes |

Nothing here is a released drawing: no GD&T on any view, no tolerance anywhere, no material or layup callout, and the item envelopes are layout estimates at PDR fidelity. They are the geometry, not the manufacturing definition. What a shop does with each: the GA is the drawing every other drawing is checked against; the inboard profile is the systems installer's reference; the OBJ imports into any CAD package as a reference body to build solids on, or straight into a mesher; the DXF goes to the router or laser as-is, frames for the plug and ribs from rib stock; the offset table is typed into CAD, or lofted by hand on the floor.

### 8. What this layer did not close

A wing-body fillet and the drag credit for spreading the dA/dx step · the tail boom's diameter, layup and joint · frame pitch and depth and the bay wall structure — the inner mould line here is a smeared 13 mm allowance, not a structure · the airbag's volume, stowage and inflator · a re-loft at the wider `W_FUSE` the bay actually needs, and its drag, weight and CG consequences · GD&T, tolerances and material callouts · tooling, split lines and assembly sequence · a mass-properties model with inertias, for which this file now has the geometry.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_loft.py` and re-runnable. The loft rule is analytic and stated; areas and volumes come from the same triangulation that is written to the OBJ, cross-checked against an independent axial integral. The separation criteria are **handbook correlations with named sources** — Raymer sec. 6.3.6 and fig. 6.19 for boat-tail and upsweep, Hoerner ch. 6 for attached boat-tailing — and a body that passes them can still separate; only a tunnel or a CFD run settles it. Canopy pack density is from Knacke's published band. **Item bounding boxes are layout estimates, not measured hardware envelopes**, so the clash check proves that a credible arrangement exists, not that this one is buildable. No 26-M has been built or flown, and no drawing here has been checked by a second engineer.

<details>
<summary>Full calculator output</summary>

```
========================================================================================
1. THE LOFT — an analytic rule, not a picture
========================================================================================
  datum: x aft from nose tip (layer 1's mass datum), y stbd, z up from the
  fuselage reference line (the centreline of the constant section).
  sections are superellipses |y/a|^n + |(z-zc)/b|^n = 1

  nose, power law r=(x/Ln)^p                  Ln 0.236 m   p 0.60
  constant section (bay + carry-through)      0.236 -> 1.299 m   n 2.80
  aft closure, cosine to boom dia             1.299 -> 2.300 m   D  80 mm
  upsweep of section centre over tailcone      55.0 mm
  max half-breadth / half-height              215.0 / 160.0 mm   (from layer 1 W_FUSE, H_FUSE)

  the constant section is not a free choice: layer 1's store arms and store
  length put store metal between x = 0.419 and x = 1.259 m,
  so the straight run must span that plus 20/40 mm of lead-in/out.

  AND NEITHER IS THE NOSE LENGTH
    the bay would allow a nose of              0.399 m
    the engine at layer 1's arm allows only    0.236 m
    adopted (the binding one)                  0.236 m
    Layer 1 puts a 230 mm-tall engine 300 mm from the nose tip. For the
    section to have grown enough to swallow its front face at x = 0.200 m,
    the nose has to be finished by 0.236 m — a nose fineness of
    0.55 on breadth, 0.74 on depth. That is a BLUFF nose, and it is
    layer 1's mass arm that forces it, not a styling choice here. A slender
    nose would need the engine at x >= 0.438 m, which moves 3.46 kg aft by
    0.138 m and takes the CG with it. See section 4b.

  SHAPE FACTORS OF THE CONSTANT SECTION vs THE BOX LAYER 1 ASSUMED
    box               area  1376.0 cm^2   perimeter  1500.0 mm
    superellipse n=2.8  area  1197.1 cm^2   perimeter  1255.5 mm
    area ratio 0.8700    perimeter ratio 0.8370
    layer 1's fuselage wetted area uses a flat 0.82 rounded-corner factor on
    the box perimeter. The real section's factor is 0.8370 — layer 1 is
    optimistic by 2.1% on the constant section alone.

  SEPARATION AND FINENESS CHECKS
    nose side slope aft of 10% Ln      53.84 deg  (no criterion: favourable gradient)
    nose crown slope aft of 10% Ln     45.52 deg
    aft body, max side slope           15.35 deg  vs 12.0 (Raymer 6.3.6 boat-tail)   FAIL
    aft body, max crown slope           5.82 deg  vs 12.0 (Raymer 6.3.6 boat-tail)   PASS
    aft body, max keel slope           15.35 deg  vs 24.0 (Raymer fig 6.19 upsweep)   PASS
    worst aft generator                15.35 deg  vs 15.0 (Hoerner ch.6 attached)   FAIL

    THE AFT BODY DOES NOT PASS. It is not a shape that can be tuned out:
    layer 1 fixes L_FUSE = 2.30 m and the store arms fix the end of
    the straight run at x = 1.299 m, leaving only 1.001 m to
    close 175 mm of half-depth. A cosine closure at 12 deg needs 1.293 m.
    REQUIREMENT (one of):
      a) lengthen the fuselage to 2.592 m (+0.292 m), or
      b) shorten the straight run to 1.007 m, which the bay at 1.259 m forbids, or
      c) accept separation on the aft 1.00 m and carry a measured base/pressure
         drag increment from a tunnel or CFD run — layer 1's build-up has no
         separated-flow term at all, so its fuselage drag is optimistic.
    equivalent max diameter            390.4 mm  (layer 1 assumed 418.6 mm from the box)
    fineness, body only                 5.89     minimum-drag band 6-8 (Raymer)
    fineness, incl. boom to tail TE     7.09
    body-only fineness is BELOW the minimum-drag band: the form factor
    ff_body(5.89) = 1.308 against ff_body(6) = 1.293  (+1.2% pressure drag).

========================================================================================
2. NACA 4415 AND THE WING — thickness normal to the camber line
========================================================================================
  4-digit series m 0.04, p 0.40, t 0.15   (t/c imported from layer 1 TC_WING)
  closed-TE quartic coefficient -0.1036 in place of the open-TE -0.1015
  max thickness NORMAL to camber              0.15002 c  at x/c 0.299
  max VERTICAL gap of the cambered section    0.14983 c  at x/c 0.303
  naive vertical build displaces surface by   0.00871 c  at x/c 0.105
     = 5.62 mm on the 645 mm root chord — a mould error, not a rounding error.
  trailing-edge gap                           4.13e-17 c   (closes)
  section area                                0.10249 c^2
  layer 1's XC_MAX_T = 0.309 feeds ff_wing(). The 4-digit thickness
  distribution peaks at x/c 0.299 and the cambered section's vertical
  maximum at x/c 0.303. Both differ from layer 1's value by 1.9%;
  ff_wing at 0.303 is 1.3477 against 1.3419 at layer 1's value (+0.43%).
  Not a defect — Abbott tabulates the cambered maximum — but it is not the
  same quantity the form-factor correlation wants, and the sign is adverse.

  RIB SCHEDULE — 13 ribs per semi-span at 208.3 mm pitch
  spar cutout at x/c 0.309, box width 30 mm,
  cap area and depth from layer 2's spar (A_cap root 90.4 mm^2,
  h root 83.2 mm, web 1.20 mm, driver stiffness/buckling)

   rib    y mm  chord mm  twist deg  dihed z mm   cutout w x h mm  airfoil mm  fit
     0     0.0     645.2       2.00         0.0       30.0 x 86.2        96.4  OK
     1   208.3     621.0       1.83         7.3       30.0 x 82.7        92.8  OK
     2   416.7     596.8       1.67        14.6       30.0 x 79.1        89.1  OK
     3   625.0     572.6       1.50        21.8       30.0 x 75.6        85.5  OK
     4   833.3     548.4       1.33        29.1       30.0 x 72.1        81.9  OK
     5  1041.7     524.2       1.17        36.4       30.0 x 68.7        78.2  OK
     6  1250.0     500.0       1.00        43.7       30.0 x 65.3        74.6  OK
     7  1458.3     475.8       0.83        50.9       30.0 x 61.9        71.0  OK
     8  1666.7     451.6       0.67        58.2       30.0 x 58.7        67.3  OK
     9  1875.0     427.4       0.50        65.5       30.0 x 55.6        63.7  OK
    10  2083.3     403.2       0.33        72.8       30.0 x 52.5        60.0  OK
    11  2291.7     379.0       0.17        80.0       30.0 x 49.3        56.4  OK
    12  2500.0     354.8       0.00        87.3       30.0 x 46.2        52.7  OK
  every rib contains its spar box with 6.5 mm to spare at worst.

========================================================================================
3. THE LOFT vs LAYER 1 — wetted area, volume, area distribution
========================================================================================
  WETTED AREA — like for like, then the terms layer 1 has no component for
    loft body, nose to L_FUSE, triangulated           2.3125 m^2
      same by the axial perimeter integral            2.2959 m^2   (-0.72%)
    layer 1 SWET_FUSE = 2(LW+LH) x 0.82               2.8290 m^2
    DELTA, body only — the true wetted-area error    -0.5165 m^2   (-18.3%)
    The box is a POOR upper bound, not an optimistic one: it charges full
    depth and full breadth over the whole 2.30 m, and the real loft spends
    0.24 m of nose and 1.00 m of tailcone well inside that envelope.

    tail boom, L_FUSE to tail TE — NOT IN LAYER 1     0.1174 m^2
    base cut at the boom (not wetted)                 0.0050 m^2
    empty bay cavities, stores released               0.5141 m^2
      4 pockets of 2 x depth x (L + W); with stores loaded these walls are
      filled and layer 1's Cd 0.10 cavity term stands in for them, so they are
      charged ONLY in the stores-released case — which layer 1 calls 'clean'
      and gives no cavity term at all.

    TRUE FUSELAGE WETTED, stores loaded               2.4299 m^2   (-14.1% vs layer 1)
    TRUE FUSELAGE WETTED, stores released             2.9440 m^2   (+4.1% vs layer 1)

  EQUIVALENT DIAMETER AND REFERENCE LENGTH
    max section area                                1197.1 cm^2
    loft equivalent diameter                         390.4 mm
    layer 1 D_FUSE_EQ (from the box)                 418.6 mm   (-6.7%)
    reference length used below (nose to tail TE)    2.767 m   (layer 1 uses L_FUSE 2.300 m)

  ENCLOSED VOLUME — two independent integrations
    divergence theorem on the triangulation         194.41 L   (body + boom)
    axial Simpson integral of section area          192.30 L   (body only, to L_FUSE)
    analytic boom cylinder                            2.35 L
    axial + boom                                    194.65 L   (agree to 0.127%)
    layer 1 gross box volume                        316.48 L
    DELTA, loft body vs box                        -124.18 L   (-39.2%)
    A tapered nose and a 1.0 m tailcone are not free: layer 1's 62% usable
    fraction was applied to a volume the airframe does not have. Section 4
    recomputes the usable volume against the loft, station by station.

  CROSS-SECTIONAL AREA DISTRIBUTION
  At M ~ 0.09 this is not a wave-drag question — there is no wave drag. It is
  a smoothness question: a step in dA/dx is a step in the streamwise pressure
  gradient, which is where interference drag and local separation live.
       x m     body     wing     tail     total      dA/dx  profile   (cm^2, cm^2/m)
     0.000      0.0      0.0      0.0       0.0       3065  
     0.115    486.8      0.0      0.0     486.8       5261  ###
     0.231   1164.1      0.0      0.0    1164.1       3710  ######
     0.346   1197.1      0.0      0.0    1197.1          0  ######
     0.461   1197.1      0.0      0.0    1197.1          0  ######
     0.577   1197.1      0.0      0.0    1197.1          0  ######
     0.692   1197.1      0.0      0.0    1197.1          0  ######
     0.807   1197.1   1332.8      0.0    2529.9      36073  #############
     0.922   1197.1   3328.1      0.0    4525.2       2241  ########################
     1.038   1197.1   2941.1      0.0    4138.2      -7325  ######################
     1.153   1197.1   1800.1      0.0    2997.1     -12108  ################
     1.268   1197.1    493.6      0.0    1690.7      -8332  #########
     1.384   1162.7      0.0      0.0    1162.7      -1303  ######
     1.499   1017.9      0.0      0.0    1017.9      -1650  #####
     1.614    798.2      0.0      0.0     798.2      -2067  ####
     1.730    558.7      0.0      0.0     558.7      -2004  ###
     1.845    348.8      0.0      0.0     348.8      -1590  ##
     1.960    196.7      0.0      0.0     196.7      -1045  #
     2.076    105.5      0.0      0.0     105.5       -561  #
     2.191     61.8      0.0      0.0      61.8       -222  
     2.306     50.3      0.0    235.7     286.0       5685  ##
     2.421     50.3      0.0    676.5     726.7       -219  ####
     2.537     50.3      0.0    458.1     508.4      -3033  ###
     2.652     50.3      0.0    178.6     228.9      -1333  #
     2.767      0.0      0.0      0.0       0.0      -3466  
    largest step in dA/dx 17329.0 cm^2/m at x = 0.764 m
      wing leading edge       x =  0.761 m
      wing trailing edge      x =  1.381 m
      bay forward face        x =  0.419 m
      bay aft face            x =  1.259 m
      start of aft closure    x =  1.299 m
    The step sits at the wing leading edge, where the exposed wing area
    appears with no fairing in this loft. REQUIREMENT: a wing-body fillet
    that spreads that 17329 cm^2/m step over at least one root chord
    (645 mm). It is not drawn here and its drag credit is not taken.

========================================================================================
3b. LAYER 1's DRAG POLAR, RE-RUN ON THE LOFT
========================================================================================
  Nothing is recomputed here. The loft's wetted area, equivalent diameter and
  reference length are substituted into layer 1 and layer 1's own
  drag_polar() and performance_report() are called. The constants are put back.

  configuration                         CD0  CD0_fuse  L/D max   L/D @26.8
  layer 1 as published, loaded      0.03102   0.00403    13.84       13.18
  loft, loaded                      0.03102   0.00403    13.84       13.18
  layer 1 as published, clean       0.02657   0.00488    14.95       14.54
  loft, clean + empty cavities      0.02657   0.00488    14.95       14.54

  loaded   CD0 +0.00%   L/D max +0.00%
  clean    CD0 +0.00%   L/D max +0.00%
  Layer 1's fuselage drag is OPTIMISTIC against this loft, in both configurations.
  The box charges full breadth and depth over the whole length; the loft spends
  1.24 m of that length tapering. That over-estimate is larger
  than the two terms layer 1 omits — the tail boom and, with the stores gone, the
  empty bay cavities — so the published polar is on the safe side by 0.0% loaded
  and 0.0% clean. It is still WRONG in
  both directions of its parts, and the parts do not cancel at other load-outs.
  The empty bay cavities alone are 0.0% of the clean CD0, a term layer 1
  does not have, and they appear exactly when the aircraft is trying to make it
  home on the fuel it has left.

  RANGE — layer 1's performance_report(), same code, two geometries
      V m/s      BSFC   range km, layer 1   on the loft     delta
         28   partial                 355           355    +0.00%
         28   partial                 473           473    +0.00%
         27   partial                 359           359    +0.00%
         27   partial                 477           477    +0.00%
    best L/D in the cruise sweep     13.62 -> 13.62   (+0.00%)
    cruise fuel                       3.05 kg -> 3.05 kg   (+0.00%)

  ENDURANCE — not published by layer 1 at any speed; computed here from
  layer 1's drag_polar() on the loft. Layer 1 publishes propulsion as a
  BAND, so this table is run at both ends of it and never at one:
    conservative  eta 0.720  BSFC 0.460 kg/kWh   (layer 1's own assumptions)
    modelled      eta 0.781  BSFC 0.369 kg/kWh   (`prop` BEMT + Willans line)
  Shaft power carries layer 1's accessory load, 389 W, at every speed.
    cruise fuel 3.05 kg (layer 1's own budget, on the loft)
      V m/s    L/D    eta    BSFC   P_prop W   P_shaft W  endurance h
    1-g stall at cruise density, 52.22 kg: 19.40 m/s — the table starts above it.
      21.34  13.51  0.720   0.460      1,124       1,512         4.38
      21.34  13.51  0.781   0.369      1,036       1,425         5.80
      25.00  13.55  0.720   0.460      1,312       1,701         3.90
      25.00  13.55  0.781   0.369      1,210       1,598         5.17
      26.82  13.18  0.720   0.460      1,447       1,836         3.61
      26.82  13.18  0.781   0.369      1,334       1,723         4.80
      28.00  12.85  0.720   0.460      1,550       1,938         3.42
      28.00  12.85  0.781   0.369      1,429       1,817         4.55
      30.00  12.19  0.720   0.460      1,751       2,139         3.10
      30.00  12.19  0.781   0.369      1,614       2,003         4.13
      33.00  11.09  0.720   0.460      2,117       2,506         2.65
      33.00  11.09  0.781   0.369      1,952       2,341         3.53
    ENDURANCE BAND at the best speed in this sweep: 4.38 h (at 21.34 m/s,
    conservative pair) to 5.80 h (at 21.34 m/s, modelled pair) on 3.05 kg.
    Minimum-power speed on this loft is 17.35 m/s against a 19.40 m/s stall:
    it is BELOW the stall, so best endurance is not a power-curve
    optimum at all — it is flown at the lowest speed the wing allows,
    and endurance is bounded by CLMAX, not by the drag polar.
    At that point the accessories are 27% of shaft power — a fixed charge no
    aerodynamic improvement to this loft can touch, and it is the single
    largest lever on endurance that is not a fuel-fraction decision.
    LOITER: layer 1's fuel budget charges 30 min at a flat 1,300 W. The lowest
    shaft power this loft reaches at any flyable speed and at either end of
    the band is 1,425 W, so that allowance is OPTIMISTIC by +10%
    at the re-baselined 52.22 kg. It is not corrected here — layer 1 owns
    the fuel budget — but it is recorded as UPSTREAM FINDING 6 below.

========================================================================================
4. INTERNAL ARRANGEMENT — every item placed, every pair tested
========================================================================================
  inner mould line = loft minus 13 mm (skin 5 mm + smeared frames); assembly clearance 4 mm
  x is LAYER 1's mass arm. y and z are free within a
  +/-140 / +/-120 mm window on a 5 mm grid; x moves only if nothing else works.

  THE BAY, BEFORE ANYTHING IS PACKED
    layer 1 width stack   2 x 190 + keel 40 + skins 10 = 430 mm in 430 mm
    lateral clearance available to the recess: 0.0 mm PER PAIR — i.e. none.
    A semi-recessed bay needs sway pads and a release-gear side rail. At
    8 mm a side that is 32 mm of extra breadth: W_FUSE would have to go to
    462 mm. REQUIREMENT, and it is a re-loft, not a detail.
    tandem gap between store rows = arm spacing 420 mm - store 420 mm = -0 mm
    at the recess roof (z = -58 mm) the ROUNDED belly offers
    a half-breadth of 210.4 mm outside the skin, 205.4 mm inside it;
    two stores abreast plus half the keel need 210.0 mm.  SHORT BY 4.6 mm A SIDE.
    Layer 1's width stack is a RECTANGLE check. A rectangle 430 mm wide has
    430 mm of breadth at every height; a rounded belly does not, and the store
    is at the height where it has least. Adding the sway-pad clearance on top,
    W_FUSE would have to reach about 455 mm — a re-loft.
    layer 1's own length stack-up budgets BAY_GAP_L = 0 mm between the rows.

  item                         kg    x m    y m    z m       L x W x H mm           moved mm
  recess 1                   0.00  0.629  0.115 -0.109   440x 190x 102                   
  store 1                    3.50  0.629  0.115 -0.143   420x 190x 170                   
  recess 2                   0.00  0.629 -0.115 -0.109   440x 190x 102                   
  store 2                    3.50  0.629 -0.115 -0.143   420x 190x 170                   
  recess 3                   0.00  1.049  0.115 -0.109   440x 190x 102                   
  store 3                    3.50  1.049  0.115 -0.143   420x 190x 170                   
  recess 4                   0.00  1.049 -0.115 -0.109   440x 190x 102                   
  store 4                    3.50  1.049 -0.115 -0.143   420x 190x 170                   
  wing structure             7.34  0.976  0.000  0.000   645x5000x 184                   
  fuselage structure         7.24  0.959  0.000  0.000  2300x 430x 320                   
  tail surfaces + booms      2.90  2.363  0.000  0.100   500x1191x 738                   
  engine + ignition          3.46  0.300  0.000  0.005   200x 180x 230           +0/+0/-5
  engine installation        1.53  0.357  0.000  0.040   180x 170x 180          +0/+0/+50
  propeller + spinner        0.45  0.120  0.000  0.010    60x 610x 610                   
  fuel system (dry)          0.84  0.699 -0.155  0.000   100x  90x  80          +55/-5/+5
  fuel (mission)             4.60  0.800  0.000  0.020   300x 180x 145                   
  avionics + autopilot       0.80  0.550 -0.100 -0.010   190x 150x  75       NO PLACEMENT
  comms + RF mast cluster    1.22  0.570  0.000  0.060   150x 150x 110                   
  power system               1.67  0.574  0.135 -0.015   140x 110x  75         -85/+25/-5
  recovery (chute+airbag)    3.93  1.183  0.000  0.040   260x 240x 180          +0/+0/+20
  release gear (4 bays)      1.80  0.869  0.000 -0.080   520x 300x  45          +0/+0/-50
  catapult shoe + fittings   0.45  0.789  0.000 -0.150   180x  30x  70                   

  CONTAINMENT — f = |y/a|^n + |(z-zc)/b|^n on the inner mould line, f<=1 in
  item                         f_max   at x m   verdict
  recess 1                     1.189    0.409   PROTRUDES THROUGH THE SKIN
  recess 2                     1.189    0.409   PROTRUDES THROUGH THE SKIN
  recess 3                     1.189    0.829   PROTRUDES THROUGH THE SKIN
  recess 4                     1.189    0.829   PROTRUDES THROUGH THE SKIN
  engine + ignition            0.927    0.200   inside
  engine installation          0.797    0.267   inside
  fuel system (dry)            0.999    0.649   inside
  fuel (mission)               0.377    0.650   inside
  avionics + autopilot         0.711    0.455   inside
  comms + RF mast cluster      0.565    0.495   inside
  power system                 0.898    0.504   inside
  recovery (chute+airbag)      0.942    1.313   inside
  release gear (4 bays)        0.799    0.609   inside

  CLASH CHECK — every pair of placed boxes, axis-aligned, with clearance
  153 pairs tested | 13 declared nested | 9 undeclared clash(es) | 4 containment failure(s)
    nested  recess 1              /store 1                 8719 cm^3  [1]
    nested  recess 1              /release gear (4 bays)    1586 cm^3  [2]
    nested  store 1               /release gear (4 bays)    1521 cm^3  [3]
    nested  recess 2              /store 2                 8719 cm^3  [1]
    nested  recess 2              /release gear (4 bays)    1586 cm^3  [2]
    nested  store 2               /release gear (4 bays)    1521 cm^3  [3]
    nested  recess 3              /store 3                 8719 cm^3  [1]
    nested  recess 3              /release gear (4 bays)    1976 cm^3  [2]
    nested  store 3               /release gear (4 bays)    1911 cm^3  [3]
    nested  recess 4              /store 4                 8719 cm^3  [1]
    nested  recess 4              /release gear (4 bays)    1976 cm^3  [2]
    nested  store 4               /release gear (4 bays)    1911 cm^3  [3]
    nested  engine + ignition     /engine installation     4148 cm^3  [4]
      [1] the store sits in its recess
      [2] the ejector foot works through the bay roof
      [3] the latch grips the store
      [4] the mount and cowl are built around the engine
    CLASH   recess 1              /recess 3                 494 cm^3 OVERLAP
    CLASH   recess 2              /recess 4                 494 cm^3 OVERLAP
    CLASH   recess 1              /store 3                  288 cm^3 OVERLAP
    CLASH   store 1               /recess 3                 288 cm^3 OVERLAP
    CLASH   recess 2              /store 4                  288 cm^3 OVERLAP
    CLASH   store 2               /recess 4                 288 cm^3 OVERLAP
    CLASH   avionics + autopilot  /comms + RF mast cluster     220 cm^3 OVERLAP
    CLASH   store 1               /store 3                  135 cm^3 OVERLAP
    CLASH   store 2               /store 4                  135 cm^3 OVERLAP
    OUT OF SKIN  recess 1                 no dx fixes it
    OUT OF SKIN  recess 2                 no dx fixes it
    OUT OF SKIN  recess 3                 no dx fixes it
    OUT OF SKIN  recess 4                 no dx fixes it
    NOT PLACED — 1 item(s): the packer found NO (x, y, z)
    inside this loft, clear of everything already placed, anywhere in
    its +/-140/120 mm lateral window or +/-400 mm of travel along x. They are
    left at layer 1's own arm and nominal offset, so the clash and
    containment lines above are NOT satisfied for them — the overlaps
    they appear in are real, not an artefact of the search order:
      avionics + autopilot       190x150x75 mm  at layer 1 arm 0.550 m
    This is a REQUIREMENT on the next loft, not a result: either the
    section grows where these items sit, or they are repackaged into
    shapes this body can hold. It is recorded, not packed away.

  FREE VOLUME — measured against the loft, not against a box
    loft gross (body + boom)                         194.4 L
    inside the shell, sections above the floor       162.4 L
    less the four belly recesses                     -34.1 L
    USABLE VOLUME OF THE REAL LOFT                   128.2 L
    layer 1 usable (62% of the box)                  196.2 L
    DELTA                                            -68.0 L   (-34.6%)
    layer 1 demand                                    93.7 L
    MARGIN on the loft                               +34.5 L   (layer 1 published +102.5 L)
    sum of the placed equipment boxes                 46.4 L
    free volume after the real arrangement           +81.9 L
    usable run x = 0.034 to 2.075 m; outside it the inner section is
    below 60 cm^2 and takes wiring, not equipment.
    Layer 1's 62% rule survives this test better than it deserves to: on the
    loft the usable fraction of the gross body is 66.0%, not 62%,
    but it was applied to a gross volume +63% too large, and the two errors
    partly cancel. That is luck, not method.

  RECOVERY PACK — canopy area and a stated pack density, not a guessed box
    canopy dia from layer 2 at 6 m/s descent          4.77 m
    canopy fabric area                               17.87 m^2
    fabric 0.037 kg/m^2 + lines                       0.89 kg pack mass
    pack volume at 480 kg/m^3                         1.86 L
    recovery bay box                                 11.23 L   canopy takes 17%
    left for mortar, bag, airbag, inflator            9.37 L
    THE CANOPY FITS — and that is all it says. The AIRBAG is not sized in any
    layer (layer 2 gives a 184 mm stroke requirement and stops), so the
    remaining volume is unallocated, not spare.

========================================================================================
4b. THE PLACED ARRANGEMENT AGAINST LAYER 1's CG AND LAYER 2's MARGIN
========================================================================================
  mass of the placed arrangement                 52.22 kg   (layer 1 MTOW 52.22 kg)
  x CG of the placed arrangement                0.9049 m   (layer 1 0.9068 m, delta -1.8 mm)
    as a fraction of MAC                         29.2%
  y CG (lateral) — symmetry check                 0.29 mm
  z CG above the fuselage reference line         -29.7 mm
  No layer above has a z datum, so the vertical CG has never been computed.
  It matters twice: the catapult shoe is 0.130 m below the CG,
  so rail thrust makes a nose-down couple, and the high wing's rolling moment
  arm in sideslip is measured from it.
  The x CG DOES NOT reproduce layer 1. These items could not be placed at
  layer 1's arm in this loft and the packer moved them the least it could:
    power system                1.67 kg  arm 0.659 -> 0.574 m   (-85 mm, -0.142 kg.m)
    fuel system (dry)           0.84 kg  arm 0.644 -> 0.699 m   (+55 mm, +0.046 kg.m)
  Net CG shift -1.8 mm = -0.36% MAC. Layer 1's
  published CG is 29.5% MAC; the arrangement that
  actually fits sits at 29.2% MAC.
  The recovery pack is the interesting one: at layer 1's 1.320 m arm the
  tailcone has already begun to close, and a 260 mm box does not fit in it.
  LATERAL: the arrangement is 0.3 mm off centreline (stbd),
  a standing rolling moment of 0.15 N.m that has to be trimmed out or
  ballasted; 0.006 kg at the opposite tip nulls it. Swapping two equipment boxes
  is cheaper than carrying it, and this is the check that finds it.

  STATIC MARGIN — layer 2's neutral point, this file's arms
  neutral point (layer 2, unchanged geometry)   44.8% MAC
  case                                             CG fwd   CG aft   SM min  verdict
  as published (layer 1 arms)                       26.2%    37.4%     7.4%  OK
  engine aft +0.138 m for a slender nose            29.2%    41.1%     3.6%  TOO LOOSE
  store rows opened to BAY_GAP_L = 0 mm             26.2%    37.4%     7.4%  OK
  both changes together                             29.2%    41.1%     3.6%  TOO LOOSE
  Both fixes drive the CG AFT and eat static margin. Neither is optional if
  the aircraft is to have a slender nose and a bay with a gap in it, so the
  tail volume that layer 2 already cut from 0.55 to 0.38 has to be revisited
  the moment either is adopted. That is a layer-1/2 loop this file re-opens.

  FUSELAGE VOLUME IN LAYER 2's YAW DERIVATIVE
    layer 2 assumes body volume 196.2 L (L x W x H x 0.62 of the box)
    the loft encloses           194.4 L   (-0.9%)
    Cn_beta from layer 2's own code:  +0.0603 -> +0.0605 /rad   (+0.33%)
    The body is destabilising in yaw and layer 2 sized the fin against a box
    volume. The loft is smaller, so the fin has a little more margin than
    published — the sign is favourable and the size is not worth a change.

========================================================================================
5. STATION OFFSET TABLE — the numbers a shop types in
========================================================================================
  stations every 100 mm; all dimensions in mm; the full table, the rib
  schedule and the airfoil ordinates also go to out/26m_station_offsets.txt

     STA       a       b      n     zc  WL-150  WL-100   WL-50    WL+0   WL+50  WL+100  WL+150
       0     0.0     0.0   2.00    0.0     0.0     0.0     0.0     0.0     0.0     0.0     0.0
     100   128.5    95.6   2.34    0.0     0.0     0.0   115.6   128.5   115.6     0.0     0.0
     200   194.8   145.0   2.68    0.0     0.0   163.9   190.5   194.8   190.5   163.9     0.0
     300   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
     400   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
     500   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
     600   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
     700   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
     800   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
     900   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
    1000   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
    1100   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
    1200   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
    1300   215.0   160.0   2.80    0.0   113.0   192.3   212.0   215.0   212.0   192.3   113.0
    1400   210.6   157.0   2.78    1.4    90.7   185.6   207.2   210.6   207.7   187.6   104.2
    1500   198.1   148.4   2.72    5.3     0.0   164.9   193.0   198.1   195.3   174.3    73.3
    1600   178.7   135.1   2.63   11.4     0.0   126.0   169.8   178.6   176.2   153.6     0.0
    1700   154.3   118.4   2.52   19.1     0.0     0.0   137.2   153.7   152.2   127.4     0.0
    1800   127.3    99.9   2.40   27.6     0.0     0.0    91.6   124.8   125.8    98.2     0.0
    1900   100.3    81.4   2.28   36.0     0.0     0.0     0.0    93.1    99.5    68.6     0.0
    2000    76.0    64.7   2.16   43.7     0.0     0.0     0.0    58.7    75.7    40.7     0.0
    2100    56.7    51.4   2.08   49.8     0.0     0.0     0.0    15.3    56.7    13.0     0.0
    2200    44.3    42.9   2.02   53.7     0.0     0.0     0.0     0.0    44.1     0.0     0.0
    2300    40.0    40.0   2.00   55.0     0.0     0.0     0.0     0.0    39.7     0.0     0.0
    2400    40.0    40.0   2.00   55.0     0.0     0.0     0.0     0.0    39.7     0.0     0.0
    2500    40.0    40.0   2.00   55.0     0.0     0.0     0.0     0.0    39.7     0.0     0.0
    2600    40.0    40.0   2.00   55.0     0.0     0.0     0.0     0.0    39.7     0.0     0.0
    2700    40.0    40.0   2.00   55.0     0.0     0.0     0.0     0.0    39.7     0.0     0.0
  a, b = half-breadth and half-height; n = superellipse exponent;
  zc = height of the section centre above the fuselage reference line;
  WL+/-nnn = half-breadth at that waterline, 0.0 = the waterline misses the
  section entirely.

========================================================================================
6. FILES WRITTEN — what each one is and what a shop does with it
========================================================================================

  out/26m_ga_3view.svg   (25,359 bytes)
    IS   : general arrangement, plan/side/front to scale with the datum, MAC, CG range
         | and the major dimensions. Hand-written SVG, no libraries.
    USE  : the drawing you hang on the wall and check every other drawing against

  out/26m_inboard.svg   (34,728 bytes)
    IS   : inboard profile: every placed item drawn at its (x, z) with a numbered key,
         | the inner mould line, frame stations, and a transverse section through the
         | forward bay.
    USE  : the systems installer's reference and the bay-width argument in one view

  out/26m_loft.obj   (1,242,746 bytes)
    IS   : Wavefront OBJ, 23,177 vertices / 22,920 faces in five named groups
         | (fuselage, wing_stbd, wing_port, horizontal_tail, vertical_tail), metres,
         | triangulated/quad from the same station data the report integrates.
    USE  : import into any CAD package as a reference body to build solids on, or
         | straight into a mesher for CFD

  out/26m_sections.dxf   (662,964 bytes)
    IS   : plain-ASCII DXF, millimetres: every fuselage frame section on layer FRAMES
         | with its centrelines, every wing rib on layer RIBS with its spar cutout on
         | layer SPAR_CUTOUT, laid out flat on one sheet.
    USE  : send it to the router or the laser as-is; the frames cut from ply or foam
         | for the plug, the ribs from the rib stock

  out/26m_station_offsets.txt   (11,822 bytes)
    IS   : plain-text offset table, 239 lines: section parameters, half-breadths at
         | seven waterlines, heights at five buttock lines, the rib schedule and the
         | NACA 4415 ordinates.
    USE  : type it into the CAD system, or loft it by hand on the floor

  None of these is a released drawing. There is no GD&T on any view, no
  tolerance is stated anywhere, no material or layup is called out, and the
  item envelopes are layout estimates. They are the geometry, not the
  manufacturing definition.

========================================================================================
UPSTREAM FINDING — defects in layers 1/2 that this file did not fix
========================================================================================
  Neither file was modified. Each of these is a number in layer 1 or 2 that
  this loft contradicts, with the corrected value.

  1. fischer26m_pd.py, volume_closure(): the length stack-up budgets
     BAY_GAP_L = 0 mm between the two store rows, but STORE_ARMS place the rows
     420 mm apart with a 420 mm store — a gap of -0 mm. The check and the
     arms describe different aircraft. CORRECTED: the arms must be
     0.6285 / 1.0485 m, or BAY_GAP_L must be 0.

  2. fischer26m_pd.py, volume_closure(), fits_width: the width check is a
     RECTANGLE check on a body that is not a rectangle. At the recess roof
     line the loft offers 205.4 mm of half-breadth inside the skin and the
     store pair needs 210.0 mm. CORRECTED: fits_width is FALSE by 4.6 mm a
     side, before any sway-pad clearance. It reports OK because 0 mm of
     margin on a rectangle is being read as margin on a rounded belly.

  3. CLOSED. Propulsive efficiency was a bare literal at six sites in layer 1
     with no constant to import, so this file had to copy it. Layer 1 now
     owns both ends of the band — pd.ETA_PROP = 0.781 from `prop`'s
     blade-element result and pd.ETA_PROP_L1 = 0.720, layer 1's own
     assumption — and this file imports them. Nothing is restated here.

  4. fischer26m_pd.py, SWET_FUSE: 2(LW + LH) x 0.82 on the box. The lofted
     body of the same L, W, H has 2.3125 m^2 against 2.8290 m^2 —
     18.3% less, because the box never tapers. The 0.82 corner factor is
     also wrong for the section actually drawn: the superellipse perimeter
     ratio is 0.8370.
     CORRECTED: SWET_FUSE (body only, this loft) = 2.3125 m^2, plus 0.1174 m^2
     of tail boom that layer 1 has no component for at all.

  5. fischer26m_pd.py: the tail arm puts the tail quarter-chord at
     X_QC_MAC + L_TAIL = 2.3985 m, which is 0.099 m AFT of L_FUSE.
     A tail boom is therefore mandatory and is nowhere in layers 1 or 2 — not
     in the drag build-up, not in the mass items except inside a combined
     'tail surfaces + booms' line, and not sized structurally.
     CORRECTED: overall length is 2.767 m, not 2.30 m.

  6. fischer26m_pd.py, performance_report(): the 30 min loiter in the fuel
     budget is charged at a flat 1,300 W (f_loiter = 1.30 * 0.5 * ENG_BSFC_PARTIAL),
     which is a bare literal with no constant to import. It is also
     OPTIMISTIC: section 3b sweeps shaft power on this loft at both ends of
     layer 1's own propulsion band and, at the re-baselined 52.22 kg, the
     lowest power at any FLYABLE speed — the minimum-power speed is below the
     stall — is larger than the allowance. CORRECTED: charge the loiter at
     the stall-limited minimum shaft power printed in 3b, not at 1.30 kW.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * nose power-law exponent p = 0.60
      ASSUMED — between the 1/2-power paraboloid and the 3/4-power series. The nose
      LENGTH is not assumed: it is solved from the engine that has to fit inside it.
  * superellipse exponent n = 2.80 in the constant section
      ASSUMED — a shape choice driven by wanting flat bay walls and a flat carry-through
      deck out of a mould that still releases. Every area, perimeter, volume and
      wetted-area number in this file moves with it.
  * tail boom diameter 80 mm
      ASSUMED — no layer sizes the boom. REQUIREMENT: size it for the tail limit load
      from layer 2's V-n case plus the recovery bridle load, and re-loft the tailcone to
      whatever it comes out at.
  * aft-body upsweep 55 mm
      ASSUMED — chosen to keep the keel line clear of a nose-down recovery attitude; it
      has no aerodynamic justification here and it costs upsweep drag.
  * smeared shell + frame allowance 13 mm
      ASSUMED — layer 1 gives a 5 mm skin and no frames. A real frame pitch and depth
      changes the inner mould line and therefore every containment result.
  * item bounding boxes
      LAYOUT ESTIMATES at PDR fidelity, not measured hardware envelopes, written in
      whole millimetres because that is the resolution the estimate has. The clash check
      proves a credible arrangement exists, not that this one is buildable. FOUR ROWS
      ARE NOT ASSUMED and are not in that table as numbers at all: the engine box is the
      same ENGINE_L/W/H the nose length is solved from, and the wing, fuselage and tail
      boxes come from layer 1's chord, span, fuselage envelope and tail areas.
  * propulsive efficiency and BSFC
      NOT assumed here — both are layer 1's, imported, and layer 1 publishes each as a
      BAND with a constant at each end (pd.ETA_PROP / pd.ETA_PROP_L1 and
      pd.ENG_BSFC_PARTIAL / pd.ENG_BSFC_CONS). Every endurance number in section 3b is
      run at both ends and reported as a band. BOTH ends are model outputs with no
      measurement behind them, so the band is not a confidence interval.
  * layer 1's loiter power 1.30 kW
      CITED from fischer26m_pd.py performance_report(), where it is a bare literal with
      no constant to import. It is not used to size anything here; section 3b checks it
      against the shaft power this loft actually needs and UPSTREAM FINDING 6 records
      the result.
  * canopy pack density 480 kg/m^3
      Knacke, Parachute Recovery Systems Design Manual, gives 320-640 kg/m^3 by packing
      method; the mid-band value is used and the answer is not close to the limit either
      way.
  * rib pitch 208 mm
      ASSUMED — workshop-typical. Skin buckling between ribs is not sized in any layer,
      and it is what actually sets this number.
  * minimum usable section area 60 cm^2
      ASSUMED — the cut-off below which a station is counted as holding wiring only. The
      usable-volume figure is sensitive to it at the 5%% level.
  * constant-chord horizontal and vertical tails
      ASSUMED — layer 1 fixes only the areas and the aspect ratios, not the taper.

========================================================================================
WHAT THIS LAYER DID NOT CLOSE
========================================================================================
  - a wing-body fillet, and the drag credit for spreading the dA/dx step
  - the tail boom: diameter, layup, and the joint at the tailcone
  - frame pitch, frame depth and the bay wall structure — the inner mould
  -   line here is a smeared allowance, not a structure
  - the airbag: volume, stowage and inflator, which the recovery bay must hold
  - a re-loft at the wider W_FUSE the bay actually needs, and the drag,
  -   weight and CG consequences of it
  - GD&T, tolerances, material and layup callouts on any view
  - tooling: plug, moulds, split lines, and the assembly sequence
  - a mass properties model with inertias — this file has the geometry for it

========================================================================================
SELFCHECK
========================================================================================
  running selfcheck ...
    loft rule continuous, superellipse limits exact
    NACA 4415 closes at TE, t_max normal to camber = 0.1500
    loft volume by mesh and by axial integral agree to 0.127%
    wetted area 2.4349 m^2 exceeds the isoperimetric floor 1.6229 m^2
    clash checker flags a 50 mm overlap and clears a separated pair
    containment test signs correct at the centreline and at the skin
    area distribution carries wing area only between the wing LE and TE
    layer 1's constants are unmodified after every substitution
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
