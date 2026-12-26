<a id="fischer26m-sd"></a>
<!-- page: /chapters/fischer26m-structures-dynamics.html | slug: fischer26m-structures-dynamics -->

```yaml
id: "F.M-SD"
title: Fischer 26-M — Structures and Dynamics
cluster: FISCHER26
source: /chapters/fischer26m-structures-dynamics.html
depends_on: ["F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Structures and Dynamics

*Source page:* `/chapters/fischer26m-structures-dynamics.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-SD

*Summary:* Flight envelope, spanwise loads, spar sizing, joints and the catapult interface, static stability and control authority, aeroelastic requirements, store separation from a cavity, and recovery. Computed by `fischer26m_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26-M is **gust-critical, not manoeuvre-critical** — a 15.24 m/s gust at cruise demands 4.72 g against a 3.8 g manoeuvre limit, a direct consequence of its 20.9 kg/m² wing loading. The wing is a **stiffness and stability structure, not a strength structure**: strength wants 61 mm² of cap, crippling and stiffness want 90 mm², and strength never governs anywhere in the envelope. The layer-1 tail was **oversized in pitch and marginal in yaw**, and this layer sent it back — V_h 0.55 → 0.38, V_v 0.040 → 0.045, dihedral 3° → 2°. And the released store **tumbles**, which sets a spool-up and minimum-release-altitude requirement that appears nowhere in the published material. Two analyses are stated as **requirements, not results**: flutter and fatigue.

### 1. Flight envelope — the gust case governs, and the structure is built to it

| | Value |
|---|---|
| V_s1, 1 g stall | 16.72 m/s EAS |
| V_a, manoeuvre | 36.30 m/s |
| V_c, design cruise | 26.8 m/s |
| V_d, design dive | 36.7 m/s |
| Manoeuvre limit (what the autopilot commands) | +3.8 |
| **Design limit, set by the gust** | **+4.72 / -3.1** |
| **Ultimate** | **+7.07 / -4.68** |

A 15.24 m/s discrete gust at V_c demands **4.72 g** — 1.2× the manoeuvre limit the family quotes. That is a direct consequence of 20.9 kg/m² wing loading. There are three ways out, and the first version of this page took the wrong one.

**The stall does not shed the load.** The FAR-23 gust form is evaluated at sea-level density, so its V is *equivalent* airspeed — and in EAS the stall-limited load factor is altitude-**invariant**: n = (V/V_s1)² = **2.57 g at V_c, at every altitude**. The earlier argument — 3.71 g at 3,000 m, protection real high and absent low — put a true airspeed into an equivalent-airspeed calculation and was wrong in both halves.

**A rough-air speed restriction is not flyable either.** Staying inside 3.8 g would mean slowing to 20.2 m/s EAS in turbulence — 1.21× stall, and below the 30 m/s cruise.

**So carry the gust case, because it is almost free.** The spar is crippling- and stiffness-driven, and the required cap area is the same 90 mm² at 3.8 g, 5.0 g and 4.72 g alike — strength never overtakes the other two anywhere in that range. Paying for strength the structure already has is the cheapest decision on this page.

**Note that V_a now exceeds V_c.** The wing stalls before it can reach 4.72 g at any speed the aircraft flies: aerodynamically it is stall-limited to 2.57 g, and the design load factor is reachable only by a gust — load the autopilot never commanded.

**The negative envelope was absent from the first version entirely.** Inverted stall is 18.69 m/s EAS, so the wing can pull **-2.06 g** at V_c before it stalls. Against the conventional −1.5 g limit (−2.25 g ultimate) the aircraft could have broken itself in any pushover above 28.0 m/s. The negative limit is therefore -3.1 g, -4.68 g ultimate — which covers the attainable case.

### 2. Spanwise loads

Schrenk approximation, with inertia relief from the wing's own mass. There are no wing-mounted stores to relieve the root — semi-recessed carriage puts all four in the fuselage, which is better for drag and worse for bending.

The relieving wing mass is 7.340 kg, layer 1's adopted figure, and it is **disputed** — `flutter` and `lam` build it two different ways. It matters less than it looks, and for a structural reason rather than a numerical one: the relief is distributed with the *same* Schrenk shape as the air load, so the running load is proportional to (m − m_wing) and the root moment sees no other combination of the two. Mass discovered in the wing therefore also arrives in MTOW, and the difference does not move — `relief_invariance(1 kg)` returns a root ultimate moment change of -4.4e-16 relative. That is exact, not approximate, and it holds only while the two distributions stay identical.

| Case | Root bending | Root shear |
|---|---|---|
| 4.716020492890612 g limit | 1,147 N·m | 1,038 N |
| **7.07 g ultimate** | **1,721 N·m** | **1,557 N** |

For context on the published figures: the ledger's `WING_SPAR_ROOT_MOMENT` gives 80.7 N·m and `07-fischer26.md` gives 190.1 N·m **for the same 8.5 kg airframe** — a 2.36× contradiction between two pages of the same wiki, and neither is this aircraft.

### 3. The spar — three criteria, and strength is never one of them

| Criterion | Cap area |
|---|---|
| Strength at 340 MPa compression | 60.8 mm² |
| Stiffness, tip deflection ≤ 5% semi-span | 90.4 mm² |
| Crippling, w/t ≤ 12 at 30 mm wide | 75.0 mm² |
| **Adopted — driven by STIFFNESS** | **90 mm²** |

3.0 mm thick × 30 mm wide, 10 plies of UD. Web 1.20 mm, driven by **buckling**: shear strength wants only 0.42 mm, but shear BUCKLING wants 1.17 mm. That check did not exist in the first version, and the 0.75 mm web it adopted buckled at ~55% of ultimate while the file reported a clean pass on minimum gauge. Spar mass 1.61 kg for both wings, 22% of the layer-1 wing budget. Tip deflection **125 mm = 5.0%** of semi-span — **and that is the sizing target read back, not a prediction.** `spar_size()` bisects the cap area until `tip_deflection()` *equals* the limit, so quoting it as evidence the design meets its limit is circular; `deflection()` re-integrates the adopted cap and agrees with it to 0e+00, which checks the integration and not the wing. Both carry **caps only** — this layer sizes one web and no skin — and the article a proof test loads has skins, which on this planform grow their share of EI outboard exactly where the deflection integral has its lever arm. The single predicted tip deflection, its band and the proof-test acceptance are published by `fischer26m_flutter.proof_deflection()` (§12.1 of that page), because the model that carries the skins is the closed-cell box, and that module imports this one. **R-MFG-ATP-1 is closed there.** What it leaves here is **R-SD-STIFF-1**: the stiffness branch above is evaluated on the caps-only section, so the adopted cap is conservative against the real box — a design change with package-wide ripple, stated and not taken.

Sizing this spar on strength alone gives a cap of 61 mm² — correct arithmetic and an unflyable wing. That is the deeper version of the published error: fixing "section modulus scales with ply count" to "S ∝ h²" is necessary but not sufficient, because on a light high-aspect-ratio wing **strength is not the binding constraint at all.**

### 4. Joints and the catapult interface

Root bending 1,721 N·m over h = 83 mm gives a cap axial load of **±20.7 kN**. Four M8 bolts in double shear carry 128.7 kN — a large margin, and deliberately so: this joint is assembled and broken in the field.

**The catapult shoe load path, which appeared nowhere in the published material:**

| Load-out | v_to | KE | Acceleration | Shoe reaction |
|---|---|---|---|---|
| Light (8 kg stores) | 16.34 m/s | 4,630 J | 2.72 g | 926 N |
| Mid (14 kg stores) | 17.70 m/s | 6,372 J | 3.20 g | 1,274 N |
| Heavy (20 kg stores) | 18.96 m/s | 8,391 J | 3.67 g | 1,678 N |

Design the shoe, its backing frame and the holdback to **2,517 N ultimate**.

**The per-load-out charge schedule** — the fix for the inverted g-load argument. A fixed-energy launcher fires a *lighter* aircraft *harder* (a = E/mL). On the published 8,131 J charge: light 4.78 g, mid 4.08 g, heavy 3.55 g — the opposite of the published claim that the 5 m rail holds launch to a gentle 3.6 g. Charging per load-out to the energy that aircraft actually needs holds every case at or below 3.67 g.

### 5. Static stability — and the tail this layer sent back

| | Value |
|---|---|
| Neutral point | **44.8% MAC** |
| Static margin, forward CG (26.2%) | 18.6% |
| Static margin, aft CG (37.4%) | 7.4% |
| C_n,β | +0.0603 /rad (band 0.05–0.15) |
| C_l,β | -0.1037 /rad |
| \|C_l,β / C_n,β\| | 1.72 |

The layer-1 tail did not survive this check. V_h 0.55 put the neutral point at 54.3% MAC and the static margin at **35.4%** at the forward CG — excessively stable, paying trim drag and pitch response for nothing. Three degrees of dihedral took \|C_l,β/C_n,β\| to 1.59 **at the old V_v of 0.040** — a caveat worth stating, because enlarging the fin alone would have brought 3° to 1.36. Two changes were made together and only their combined effect was measured. **V_h 0.55 → 0.38, V_v 0.040 → 0.045, dihedral 3° → 2°**, and layer 1 was re-run with the new geometry. That is what a second layer is for. **Those two historical ratios are NOT on the same basis as the table above:** they were computed when C_l,β was the dihedral term plus the high-wing term only, before layer 2's F-06 added the fin's rolling contribution (z_v/b)·C_y,β,v = -0.0275 /rad. On that same two-term basis the geometry as it now stands gives C_l,β -0.0762 /rad and a ratio of 1.26; the 1.72 in the table is the complete three-term value, and it is the one to use.

It also sharpens the layer-1 release finding: forward-pair-first would take the CG to 37.3% MAC, leaving a static margin of just **7.5%**. Aft-pair-first holds ≥ 7.4% at every step.

### 6. Control authority

Elevator trim stays inside ±15° at all four corners of the CG and speed envelope — but only because the tail now carries -6.0° of incidence. The first version had **no tail incidence at all** and, with the pitching-moment sign corrected, its forward-CG low-speed corner needed −24.5°. The sign error and the missing incidence between them turned two failures into two published passes. Roll rate pb/2V = 0.135 at 20° aileron, comfortably above the 0.07 minimum. Rudder is not sized by crosswind — parachute recovery means there is no crosswind landing case — nor by engine-out, which a single tractor installation does not have. It is sized by spin recovery, which is a flight-test item.

### 7. Aeroelasticity — requirements, not margins

Divergence speed is estimated at 133 m/s against V_d 36.7 m/s — a ratio of 3.63 — on an **assumed** torsional stiffness derived from the bending inertia. Treat it as an order-of-magnitude reassurance, not a margin.

**Flutter is not computed on this page, and no number here should be read as a flutter margin.** A binary bending–torsion estimate on a tapered, store-carrying wing with a boom-mounted tail is not trustworthy. The requirement is V_flutter ≥ 1.2 × V_d = **44.0 m/s**, demonstrated on a modal model built from measured ground-vibration data, before first flight, and **re-checked for each store load-out** — stores move the wing modes.

**Fatigue is likewise a requirement.** The catapult puts one 4.716020492890612 g-class cycle per sortie through the same shoe fitting and spar root. That is a low-cycle, high-load spectrum, and it needs a coupon programme, not a hand calculation.

### 8. Store separation — and the tumble

Released from a semi-recessed bay the store is **not** in free stream at t = 0: it sits in a cavity at roughly a quarter of freestream dynamic pressure, rising as it emerges. Modelling it as a pylon store in clean flow — as the earlier 1-D estimate did — overstates the drag separation and understates the time to clear.

At 0.1 s the store is 300 mm below the bay at 3.5 m/s. The wing is above the fuselage, so it separates *away* from the lifting surface: the recessed layout helps here.

**But it tumbles.** Drag acts above the store's CG, so it pitches nose-down through ~43° within 0.3 s and keeps rotating; aerodynamic damping does not arrest it. An unpowered quad released into a 30 m/s stream tumbles — that is physics, not a modelling artefact. Two requirements follow, neither of them anywhere in the published material:

1. **Spool-up.** The store's own controller must arrest the tumble, which sets a motor spool-up time and a low-airspeed control-authority requirement — demonstrated from a *tumbling* entry, not a benign drop.
2. **Minimum release altitude.** Recovery costs height: 2–3 s of recovery is 60–120 m before any dive. Release at 3,000 m has ample margin; a low-level release does not.

**Sensitivity:** the whole tumble is driven by an assumed 40 mm offset between the drag line and the store CG, which nobody has measured. At 10 mm the store barely rotates; at 80 mm it tumbles twice as fast. Measuring it on the actual store is a cheap test that removes the largest uncertainty in this section.

### 9. Recovery

Recovery mass 34.22 kg, stores expended. A 4.77 m round canopy at C_d 0.85 gives 6 m/s descent; the airbag then absorbs 616 J, needing 184 mm of stroke to hold 10 g.

**Opening shock sizes the bridle and the airframe pickup, not the canopy.** A full-open deployment at 25 m/s peaks at **8.2 kN = 24 g** on the airframe; at cruise speed it is worse. Both exceed the structural design case in §1. **Deploy below 25 m/s, or reef the canopy** — this is a hard constraint on the recovery sequence, not a detail.

### 10. What remains before a shop can cut parts

Supplier B-basis allowables substituted for the typical values used here · ply-by-ply layup schedules and a laminate analysis rather than equivalent-area caps · flutter demonstrated on a modal model, per load-out · a fatigue coupon programme for the shoe fitting and spar root · CFD or a tunnel drop test for separation and cavity acoustics · engine cooling airflow, fuel head under g, vibration isolation · drawings with GD&T, BOM, tooling, assembly sequence, inspection and acceptance test.

### 11. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_sd.py` and re-runnable. Methods are classical and standard: Schrenk for the lift distribution, FAR-23-form discrete gust, volume-coefficient tail sizing, standard neutral-point and derivative estimates. The carbon values (E 130 GPa, 600 MPa compression, 60 MPa web shear) are **typical published figures used to size the structure — they are not allowables**, and a build must substitute the supplier's B-basis data and re-run this file. Flutter and fatigue are stated as requirements and are **not** demonstrated. No 26-M has been built or flown.

<details>
<summary>Full calculator output</summary>

```
============================================================================
1. FLIGHT ENVELOPE (V-n)
============================================================================
  design mass 52.22 kg, CL_max 1.20, wing loading 20.9 kg/m^2
  Vs1  (1 g stall)           16.72 m/s
  Va   (manoeuvre)           36.30 m/s   = Vs1*sqrt(4.72)
       Va EXCEEDS Vc — the wing stalls before it can reach 4.72 g at any
       speed the aircraft flies. Aerodynamically it is stall-limited to 2.57 g;
       the design load factor is reachable only by a GUST, which adds load
       the autopilot never commanded. That is the whole point of section 1.
  Vc   (design cruise)       26.82 m/s   DERIVED in layer 1 as 0.9 Vh
       Vc was 30.0 m/s here until layer 1 re-issued it (pd R-PD-VC): at 52.22 kg
       30 m/s needed more shaft power than the lapsed engine has, so the gust
       case was being taken at a speed the aeroplane cannot hold. The gust
       load factor is linear in Vc, so the design load factor fell with it:
       5.16 g at the old 30 m/s against 4.72 g at 26.82 m/s, -8.6%.
       THAT IS A REDUCTION IN A DESIGN REQUIREMENT and it is stated, not
       absorbed: the airframe sized in sections 2-4 below is sized to the
       NEW number, and anything already built to the old one is stronger
       than it now has to be, not weaker. VCmax and Vd are unchanged, so
       the dive case, the gust at VCmax and the flutter speed are not
       relaxed by any of this.
  VCmax (max operating)      33.00 m/s   UL2.1
  Vd   (design dive)         36.67 m/s   = VCmax/0.9, UL2.1
  limit load factors        +4.72 / -3.12
  ULTIMATE                  +7.07 / -4.68   (x1.5 factor of safety)

  gust envelope (STANAG 4703 UL5.3, Kg 0.636)
    Vc: +-15.20 m/s gust -> n = +4.72 / -2.72
    VCmax: +-7.60 m/s gust -> n = +3.29 / -1.29

  GUST GOVERNS: 4.72 g worst gust vs 3.8 g manoeuvre limit — and the structure is built to the gust.

  This aircraft is gust-critical, and that is a direct consequence of its
  low wing loading (20.9 kg/m^2). A 15.2 m/s gust at Vc demands 4.72 g,
  1.2x the manoeuvre limit the family quotes. Three ways out, and the
  design must pick one rather than leave it implicit:
    (a) design the structure to 4.72 g limit / 7.07 g ultimate — heaviest;
    (b) restrict Vc in turbulence to a published rough-air speed;
    (c) rely on the stall to shed the load before the structure sees it.

  (c) DOES NOT WORK, AND THE FIRST VERSION OF THIS PAGE SAID IT DID
    The FAR-23 gust form is evaluated at sea-level density, which means its
    V is EQUIVALENT airspeed. In EAS the stall-limited load factor is
    altitude-INVARIANT: n_stall = (V/Vs1)^2 with Vs1 = 16.72 m/s EAS.
      Vb = Va       36.3 m/s EAS -> stall-limited to  4.72 g at EVERY altitude
      old Vc        30.0 m/s EAS -> stall-limited to  3.22 g at EVERY altitude
      Vc            26.8 m/s EAS -> stall-limited to  2.57 g at EVERY altitude
    So the stall sheds the gust load only down to 2.57 g, not to 4.7 g.
    The earlier claim — 3.71 g at altitude, protection real high and absent
    low — mixed a true airspeed into an equivalent-airspeed calculation. It
    was wrong in both halves.

  (b) DOES NOT WORK EITHER
    To stay inside 3.8 g the aircraft would have to slow to 20.2 m/s EAS in rough
    air — 1.21x the stall speed. That is not a flyable restriction,
    and layer 1 cruises at 26.82 m/s.

  (a) IS THE ANSWER, AND IT IS NOT FREE — THE FILE USED TO SAY IT WAS
    n_limit 3.80 -> M_ult  1,386 N.m, strength needs  49.0 mm^2, adopted 75 mm^2 (crippling)
    n_limit 5.00 -> M_ult  1,824 N.m, strength needs  64.5 mm^2, adopted 96 mm^2 (stiffness)
    n_limit 4.72 -> M_ult  1,721 N.m, strength needs  60.8 mm^2, adopted 90 mm^2 (stiffness)
    THIS PARAGRAPH USED TO READ 'the cap area does not move ... designing
    to the full gust case buys the whole envelope for no cap area at all',
    and it was TRUE ONLY BECAUSE spar_size() could not see the load it was
    handed (F-29). With the stiffness branch responding, the cap goes
    75.0 -> 90.4 mm^2 across that range, +21%, and the driver
    changes from CRIPPLING to STIFFNESS. Designing to the full gust case
    costs 166 g of cap on both wings — 0.32% of MTOW.
    It is still the right decision, and it is now priced instead of
    asserted. Note what this means for anything sized against the OLD
    claim: a conclusion that survived only because a function ignored its
    argument is not a conclusion.

    ADOPTED: structure to 4.72 g / 7.07 g ultimate positive and -3.1 g / -4.68 g negative.
    The 3.8 g the family quotes remains the MANOEUVRE limit — what the autopilot
    commands — but it is no longer what the structure is built to.

  NEGATIVE ENVELOPE — absent from the first version entirely
    inverted stall 18.69 m/s EAS -> attainable negative g at Vc = -2.06
    against a negative ultimate of -4.68 g.  COVERED
    The conventional -1.5 g would have been exceeded in any pushover above
    28.0 m/s. Taking a textbook value on faith is how that
    happens; the attainable case has to be checked against the airframe.

============================================================================
2. SPANWISE LOADS — Schrenk approximation
============================================================================

  n = 4.72 g (limit) — inertia relief from wing mass included
      y/(b/2)   chord m     w N/m   shear N  moment N.m
         0.00     0.641     530.0    1037.9      1147.1
         0.25     0.594     491.6     717.5       597.7
         0.50     0.526     434.7     426.6       240.2
         0.75     0.424     350.9     178.7        52.2
         0.90     0.331     273.5      60.1         7.6
    ROOT bending moment 1,147.1 N.m   root shear 1,037.9 N

  n = 7.07 g (ULTIMATE) — inertia relief from wing mass included
      y/(b/2)   chord m     w N/m   shear N  moment N.m
         0.00     0.641     795.0    1556.9      1720.6
         0.25     0.594     737.5    1076.3       896.6
         0.50     0.526     652.1     639.9       360.4
         0.75     0.424     526.3     268.1        78.4
         0.90     0.331     410.2      90.1        11.4
    ROOT bending moment 1,720.6 N.m   root shear 1,556.9 N

  INERTIA RELIEF — WHAT IT IS SENSITIVE TO, AND WHAT IT IS NOT
    The relief runs on the wing mass layer 1 carries, 7.340 kg
    (pd.WING_STRUCT_MASS / MTOW = 0.14054), and that figure is
    disputed: cross-check D2. It matters less than it looks, and the
    reason is structural rather than numerical. The relief is distributed
    with the SAME Schrenk shape as the air load, so the running load is
    proportional to (m - m_wing) and the root moment sees no other
    combination of the two. Mass discovered in the WING therefore also
    arrives in MTOW, and the difference does not move:
        dm added to BOTH, kg   m - m_wing, kg   root M_ult, N.m    change
                        0.00           44.884            1720.6   0.0e+00
                        0.25           44.884            1720.6  -5.6e-16
                        0.50           44.884            1720.6  -4.4e-16
                        1.00           44.884            1720.6  -4.4e-16
    This is exact, not approximate, and it holds only while the two
    distributions stay identical. A revision that gives the wing its own
    spanwise mass distribution breaks it and has to re-run this table.

  AGAINST THE PUBLISHED FIGURES
    The ledger's 8.5 kg claim gives 80.7 N.m; 07-fischer26.md gives 190.1 N.m
    for the SAME aircraft — a 2.36x contradiction, neither of them this one.
    The 26-M at 52.2 kg and 7.07 g ultimate: 1,721 N.m at the root.

============================================================================
3. SPAR — strength, stiffness and minimum gauge, largest wins
============================================================================
  root chord 0.645 m, t/c 15% -> max thickness 96.8 mm
  cap centroid spacing h          83.2 mm

  THREE CRITERIA
    strength  (340 MPa compression)            60.8 mm^2
    stiffness (tip deflection <= 5%)           90.4 mm^2
    crippling (w/t <= 12 at 30 mm wide)       75.0 mm^2
    -> ADOPTED 90 mm^2 per cap, driven by STIFFNESS
       3.0 mm thick x 30 mm wide = 10 plies of 0.30 mm UD

  F-29 — THE SPAR NOW RESPONDS TO THE LOAD IT IS GIVEN
    The stiffness branch used to bisect on a deflection computed from the
    MODULE-SCOPE MTOW, so `M_ult` reached only the strength criterion, which
    does not govern here. The cap area was invariant to load: 90.4 mm^2 for
    the design case and 90.4 mm^2 for 19% more. Threading a MASS argument
    through fixed half of it; the other half is that a caller-supplied root
    moment now enters the stiffness integral as a ratio. Swept, at this mass:
      1.00x root moment ( 1,721 N.m) ->   90.39 mm^2   driver stiffness
      1.19x root moment ( 2,048 N.m) ->  107.57 mm^2   driver stiffness
      1.50x root moment ( 2,581 N.m) ->  135.59 mm^2   driver stiffness
      2.00x root moment ( 3,441 N.m) ->  180.79 mm^2   driver stiffness
    Monotonic in the load, which is the whole of the fix. Note the driver
    stays STIFFNESS across the sweep: strength never overtakes it, so a file
    that only fed M_ult to the strength branch could never have moved.

  RE-SIZED AT 52.22 kg — WHAT THE REST OF THE PACKAGE IS STILL QUOTING
    cap area   90.4 mm^2 published  ->  90.4 mm^2 here   +0.0%
    web gauge  1.25 mm published     ->  1.20 mm here   -4.0%
    `sd`, `flutter`, `sys` and `rec` all carry the 90.4 mm^2 / 1.25 mm pair
    as an AGREED number (cross-audit section 2.0). It was agreed because
    everyone imported it, and it was wrong for everyone at once. Every one
    of those four modules has to be re-run against the pair above.
    `lam` counts the plies the deflection limit demands at 48.32 kg and gets
    107.4 mm^2; this two-cap beam at 52.22 kg gets 90.4 mm^2, and at
    `lam`'s own mass it would get 83.6 mm^2. The two methods are STILL
    22% apart at the same mass — caps-only against a real stack — so
    this number is now RESPONSIVE, which is not the same as being RIGHT.

  Strength alone gives 61 mm^2 — correct arithmetic, useless spar.
  It deflects 7% of semi-span and the flange would
  cripple far below 340 MPa. On a light, high-AR wing the spar is a
  STIFFNESS structure. Sizing it by strength — or worse, by counting plies
  against a section modulus assumed linear in thickness — is how a spar ends
  up with a published '4% margin' and no flightworthiness behind it.

  WEB — three criteria, and buckling was never checked before
    shear strength (45 MPa +-45)        0.42 mm
    minimum layup gauge (3 plies)     0.90 mm
    SHEAR BUCKLING (k_s 5.35, E 15 GPa)  1.17 mm
    -> ADOPTED 1.20 mm, driven by BUCKLING
       applied 15.6 MPa vs critical 16.7 MPa   MS +0.07
       At the old 0.75 mm the web carried 15.9 MPa against an 8.7 MPa
       critical stress — it buckled at ~55% of ultimate while the file
       reported a clean pass on minimum gauge.

  spar mass  caps 0.98 kg + webs 0.64 kg = 1.61 kg, both wings
    against 7.34 kg carried in layer 1 for the ENTIRE wing -> 22% of it
    Layer 1's wing is no longer a budget: it is `lam`'s ply-by-ply count (6.89 kg
    of box, skins, ribs and ailerons) plus the servos and the balance lead
    that `flutter`'s own requirement makes mandatory. This spar is a
    two-cap equivalent-area check against it, not a substitute for it.

  tip deflection at 4.72 g limit   125.0 mm = 5.0% of semi-span   PASS
  the same number from deflection()   125.0 mm   (agreement 0.0e+00)

  A11 — WHAT THIS NUMBER IS, AND WHAT IT IS NOT
    This file used to publish TWO tip deflections that differed by 6.4%,
    because spar_size() bisected against one cap-taper floor and
    deflection() reported against another. There is now ONE floor
    (CAP_TAPER_FLOOR = 0.25) and the two agree to numerical
    precision, which is the prerequisite and not the answer.
    NEITHER IS A PREDICTION. spar_size() bisects A_cap until
    tip_deflection() EQUALS 125.0 mm, so quoting it as evidence that
    the design meets its deflection limit is circular: it is the sizing
    target read back (-0.00% of it). deflection() re-integrates the
    adopted cap and confirms the integration, not the wing.
    AND BOTH CARRY CAPS ONLY. This file sizes ONE web and NO skin, so the
    section it integrates is a bare two-cap beam. The article a proof test
    loads has skins, and on this planform they are not a small correction:
    the caps taper with the bending moment and the skins taper with chord,
    so the skin share of EI GROWS outboard, exactly where the deflection
    double-integral has its lever arm.
    THE PREDICTION IS NOW PUBLISHED, AND NOT HERE. It cannot be here: the
    model that carries the skins is the closed-cell box in
    `fischer26m_flutter`, which imports this file, so a number computed
    there cannot be computed back into this one without a cycle. The
    adjudication, the single predicted tip deflection, the band and the
    acceptance the ATP judges against are in
      fischer26m_flutter.proof_deflection()      section 12.1
    and `mfg` reads them straight from there for ATP line G-11.
    R-MFG-ATP-1 IS CLOSED by that publication. What it leaves behind is
    R-SD-STIFF-1: the stiffness branch of spar_size() is evaluated on the
    caps-only section above, so the adopted cap is conservative against
    the real box by the ratio section 12.1 computes. Re-sizing it is a
    DESIGN change that moves `lam`'s ply count, `mfg`'s BOM and the weight
    statement, and it is not taken unilaterally here.

  NOTE: 340 MPa compression is a typical published figure for
  ROOM-TEMPERATURE WET-LAID UD carbon after ordinary knockdowns, used here
  to SIZE the spar. It is not an allowable, and the crippling ratio is a
  rule of thumb. (This note used to quote 600 MPa, the prepreg figure the
  material block above rules out — the same defect as F-13 one paragraph
  further on.) A build substitutes supplier B-basis data and a real
  laminate analysis — which `lam` now does — and re-runs this file.

============================================================================
4. WING-ROOT JOINT, HARDPOINTS AND THE CATAPULT SHOE
============================================================================
  root bending 1,721 N.m over h 83 mm
  -> cap axial load  +-20.7 kN (tension one cap, compression the other)
  4 x M8 bolts in double shear carry 128.7 kN  -> MS +5.22
  bearing on a 6 mm laminate: 108 MPa   (OK vs 250 MPa wet-layup design bearing, MS +1.32)

  CATAPULT SHOE — the load path that appeared nowhere before
    light load-out (8 kg stores)   v_to 18.87 m/s  KE  8,231 J  a 3.63 g  shoe  1,646 N
    mid load-out (14 kg stores)    v_to 20.06 m/s  KE 10,506 J  a 4.10 g  shoe  2,101 N
    heavy load-out (20 kg stores)  v_to 21.18 m/s  KE 13,059 J  a 4.57 g  shoe  2,612 N
    The shoe, its backing frame and the holdback must carry the largest of
    these, with the 1.5 factor: design to 3,918 N ultimate.

  PER-LOAD-OUT CHARGE SCHEDULE — the fix for the inverted g-load argument
    A fixed-energy launcher fires a LIGHTER aircraft HARDER (a = E/mL).
    Charging to one published energy and flying three load-outs gives:
      light   46.22 kg on a fixed 6,372 J charge -> 2.81 g
      mid     52.22 kg on a fixed 6,372 J charge -> 2.49 g
      heavy   58.22 kg on a fixed 6,372 J charge -> 2.23 g
    The schedule below holds every load-out to the same 3.6 g instead:
      light   46.22 kg -> charge  8,231 J  (reservoir 10,289 J at 80% efficiency), 3.63 g
      mid     52.22 kg -> charge 10,506 J  (reservoir 13,133 J at 80% efficiency), 4.10 g
      heavy   58.22 kg -> charge 13,059 J  (reservoir 16,324 J at 80% efficiency), 4.57 g

  IS THE CATAPULT INTERFACE STILL VALID AT THE NEW MASS? — NO, AND HERE
  IS BY HOW MUCH
    Everything in this section was sized at layer 1's 40.67 kg. The mass
    statement is now 52.22 kg mid and 58.22 kg heavy, +28% and +43%.
      launch exit speed   17.70 -> 21.18 m/s   +19.7%   (v goes as sqrt(m), so this is the mild one)
      launch KINETIC ENERGY  6,372 -> 13,059 J  +105.0%   (goes as m^2 — the stroke is fixed)
      shoe reaction, limit   1,274 ->  2,612 N  +105.0%
    A launcher built to the 6,372 J the old statement implied is short by
    6,687 J — it cannot fly the heavy load-out at all, and at the mid
    load-out it is +65%. The shoe, its backing frame and the holdback
    are structure, and they are 105% under-designed, not marginal.
    NOT CLOSED, AND NOT CLOSEABLE HERE: the launcher stroke is a ground-
    equipment parameter no layer of this package owns. Either the stroke
    lengthens (energy is fixed by mass and exit speed; only `a` is free) or
    the heavy load-out is deleted. `lam` reaches the same conclusion from
    the other end (+41% energy at 19.3 m/s against a launcher sized for
    17.7 m/s) and nobody owns it there either.

  THE OTHER TWO, FOR THE RECORD
    WING-ROOT JOINT: STILL VALID at the new mass. It was re-run above at
    1,721 N.m — the root ultimate moment at 52.22 kg, not at 40.67 —
    and the bolts clear by MS +5.22 and the bearing by MS +1.32
    on the WET-LAYUP allowable, not the prepreg one it used to quote.
    V-n ENVELOPE: RE-ISSUED, not merely still valid. The gust case is
    unchanged in metres per second and the wing loading is up 28%, so the
    gust-limited load factor FALLS: +5.95 g at 40.67 kg -> +4.72 g here,
    ultimate +7.07 g. Section 1 is computed at the new mass
    throughout. Anything downstream still quoting 5.95/8.93 g is stale.

============================================================================
5. STATIC STABILITY — neutral point and derivatives
============================================================================
  wing lift slope a_w         4.791 /rad (0.0836 /deg)
  tail lift slope a_t         4.077 /rad
  downwash de/da              0.305   (handbook, PUBLISHED)
       band: cav VLM          0.380   (+25%, see F-07 above the function)
  tail arm (effective)        1.515 m   of a 1.550 m design arm — the wing station moved aft
  effective tail volume Vh    0.371   against the 0.380 the tail was sized on
  NEUTRAL POINT               44.8% MAC   (on cav's downwash: 42.6% MAC)

  static margin across the CG envelope COMPUTED from layer 1's statement
    forward limit    CG 26.2% MAC   SM  18.6%   Cm_alpha  -0.889 /rad   OK
    aft limit        CG 37.4% MAC   SM   7.4%   Cm_alpha  -0.354 /rad   OK

    Aft-pair-first release (layer 1) keeps SM >= 7.4% at every step,
    on the mass statement layer 1 now publishes — the composed one, with the
    closure package of fischer26m_mass.py section 2b applied and the wing
    station reopened to 35 mm (pd R-PD-CG).
    ON cav's DOWNWASH THE SAME ENVELOPE GIVES SM +5.27% AT THE AFT
    LIMIT, INSIDE the 5% gate this file states — so the envelope now closes
    at BOTH ends of the published neutral-point band, which is what the
    wing station was reopened for. It did not before: at the 14 mm station and
    with `rec`'s converged recovery mass the two ends were +4.53% and +2.37%.
    The 2.1 points between the two neutral points is STILL a live
    disagreement and it is decided by a tail HEIGHT that cav assumed.
    REQUIREMENT: fix the tail height on the loft, re-run cav's VLM, and
    re-issue this number before first flight. Until then the closure is
    sized on the pessimistic end, so a better VLM can only relax it.
    WHAT IT COST: the tail arm is 1.515 m against the 1.550 m it was sized
    on, the forward CG limit moved to 26.22% MAC, and the forward-CG
    low-speed elevator corner in section 6 gets harder for it.
    WHAT SLACK IS LEFT: 0.199 kg of further growth at the recovery
    pack, 0.033 kg at the empennage, before the gate goes again.

  DIRECTIONAL AND LATERAL
    Cn_beta  tail +0.0916  fuselage -0.0314  TOTAL +0.0603 /rad
      stable (>0); 0.05-0.15 /rad is the usual band -> in band
    Cl_beta  dihedral -0.0418  high-wing -0.0344  fin -0.0275  TOTAL -0.1037 /rad
      stable (<0).  |Cl_beta/Cn_beta| = 1.72, and NO VERDICT IS PRINTED
      against it. This file used to publish a 'dutch-roll prone above 1.5'
      gate here, and layer 1 cut the dihedral from 3 to 2 deg BECAUSE of it.
      With the fin term the ratio crosses that gate, so 2 deg fails the same
      heuristic that rejected 3 deg. `dyn` settles it with an eigenvalue
      solution — dutch roll is Level 1 at every one of its 15 conditions,
      worst zeta 0.221 — so the GEOMETRY decision survives and the REASON
      published for it does not. The heuristic was the wrong instrument and
      is withdrawn rather than corrected.

============================================================================
6. CONTROL AUTHORITY
============================================================================
  elevator 35% chord, tau 0.55  ->  Cm_de -0.7496 /rad (-0.01308 /deg)

  TRIM — elevator required at the CG extremes, both ends of the speed range
  tail incidence i_t = -6.0 deg, set to unload the
  elevator at the low-speed forward-CG corner. Without it the elevator
  carries the entire trim load and that corner needs -24.5 deg.
    fwd CG @ 1.15 Vs  V  19.2 m/s  CL  0.91  elevator   -8.8 deg   OK
    fwd CG @ VCmax    V  33.0 m/s  CL  0.31  elevator   -0.3 deg   OK
    aft CG @ 1.15 Vs  V  19.2 m/s  CL  0.91  elevator   -1.1 deg   OK
    aft CG @ VCmax    V  33.0 m/s  CL  0.31  elevator   +2.3 deg   OK

  ROLL — steady rate from aileron
    V 25.0 m/s, 20 deg aileron -> p  77.1 deg/s, pb/2V 0.135  (meets the 0.07 minimum)
    V 33.0 m/s, 20 deg aileron -> p 101.8 deg/s, pb/2V 0.135  (meets the 0.07 minimum)

  RUDDER — crosswind on recovery is not sized here (parachute recovery,
  so there is no crosswind landing case). Rudder is sized by engine-out
  yaw, which a single tractor installation does not have, and by spin
  recovery, which is a flight-test item.

============================================================================
7. AEROELASTICITY — stated as REQUIREMENTS, not as demonstrated margins
============================================================================
  GJ, closed cell (flutter)    47,282 N.m^2   e_ac 62 mm
     superseded estimate       6,454 N.m^2 -> V_div 133 m/s,
     a factor of 3.0 out. Both clear the gate below, so nothing
     FAILED — but the number this file used to publish should not be quoted.
  divergence speed V_div        402.2 m/s
  Vd                             36.7 m/s   -> V_div/Vd 10.97  (meets the 1.2 minimum)

  FLUTTER IS NOT COMPUTED HERE, and no number in this file should be read
  as a flutter margin. A binary bending-torsion estimate on a tapered,
  store-carrying wing with a boom-mounted tail is not trustworthy. The
  REQUIREMENT is:
     V_flutter >= 1.2 x Vd = 44.0 m/s, demonstrated by a proper
     modal model (measured GVT mass/stiffness) before first flight, and
     re-checked for each store load-out, since stores move the wing modes.
  FATIGUE is likewise a requirement, not a result: the catapult delivers one
  4.7 g-class cycle per sortie into the shoe fitting and its
  backing frame, which is a low-cycle, high-load spectrum that needs a
  coupon programme rather than a hand calculation.
  The WING's launch cycle is the exit rotation, not the stroke: 1.44 g-class,
  not 4.72 g. The spar root's spectrum is the gust and manoeuvre
  spectrum, and it is counted in the aeroelastic module, not here.

============================================================================
8. STORE SEPARATION — from a cavity, not from free stream
============================================================================
  store 3.5 kg (the MID load-out, not the 2 kg light one the
  earlier proofs used), released at 26.82 m/s and 3,000 m, 2.5 m/s ejector

       t s   drop m    aft m  pitch deg   vz m/s
      0.05    0.137    0.001       0.40     2.97
      0.10    0.297    0.005       2.08     3.42
      0.20    0.682    0.022      11.69     4.25
      0.30    1.142    0.053      37.23     4.91
      0.50    2.217    0.153     183.46     6.03

  CLEARANCE CHECK
    at 0.1 s the store is 297 mm below the bay and moving down at 3.4 m/s
    the wing is above the fuselage (high wing), so the store separates AWAY
    from the lifting surface — the recessed layout helps here, not hinders

  THE STORE TUMBLES, AND THAT IS THE REAL RESULT HERE
    The centre of pressure of a finless bluff body sits at 7.6% of its
    length and the CG at 50.5% (cav, from the store's own item list), so
    Cm_alpha is POSITIVE (+0.867 /rad) and any incidence the release
    creates grows. The store passes 37 deg within 0.3 s and keeps
    rotating past 183 deg at 0.5 s. Cross-flow damping does not arrest
    it. An unpowered quad released into a 27 m/s stream tumbles; this is
    physics, not an artefact, and no amount of ejector design prevents it.
    NOTE the earlier version of this file got the right conclusion from the
    WRONG mechanism: it said drag acts ABOVE the CG. A 60%-buried store
    presents its belly, so the axial force acts BELOW the CG. cav sets that
    offset to exactly zero and the store still tumbles.

    Two requirements fall out, and neither appears anywhere in the
    published material:
      1. SPOOL-UP. The store's own controller must arrest the tumble. That
         sets a motor spool-up time and a control-authority requirement at
         low airspeed, and it must be demonstrated from a tumbling entry,
         not from a benign drop.
      2. MINIMUM RELEASE ALTITUDE. Recovery consumes height. At the drop
         rates above the store falls ~2.2 m in the first half second
         alone; a 2-3 s recovery allowance is 60-120 m before any dive.
         Release at 3,000 m has ample margin — a low-level release does not.

    THE SENSITIVITY STUDY THAT USED TO BE HERE IS DELETED, NOT CORRECTED.
    It swept an assumed 40 mm drag-line offset and called measuring it 'the
    cheap test that removes the largest uncertainty in this section'. It
    removes an uncertainty that does not govern: the offset now decays as
    the store leaves the recess and the tumble survives setting it to zero,
    because Cm_alpha drives it. What DOES govern, and is still assumed, is
    the store's mass distribution: this file now carries cav's derived
    Iyy = 0.0480 kg.m^2 (k = 117 mm) in place of an assumed 90 mm radius of
    gyration, and cav's figure rests on an ASSUMED internal breakdown.
    THE CHEAP TEST IS TO WEIGH AND SWING A REAL STORE. That is unchanged
    from the completion ledger's item 1 and it is still the cheapest test
    on the list.

  WHAT THIS STILL DOES NOT MODEL: the carrier's own flow field, cavity
  acoustics, store-to-store interference on a salvo, and the pitch response
  to asymmetric ejector force. Those need CFD or a tunnel drop test. The
  earlier pages called a 1-D drag estimate 'the safety proof'; this is a
  3-DOF estimate and it is still not a safety proof.

============================================================================
9. RECOVERY — parachute and airbag
============================================================================
  recovery mass 34.22 kg (stores expended, reserve fuel only)
    descent 5.0 m/s -> CdS 21.92 m^2 -> round canopy dia 5.73 m at Cd 0.85
    descent 6.0 m/s -> CdS 15.22 m^2 -> round canopy dia 4.77 m at Cd 0.85
    descent 7.0 m/s -> CdS 11.18 m^2 -> round canopy dia 4.09 m at Cd 0.85

  at 6 m/s the airbag absorbs 616 J
    limiting to  6.0 g needs   306 mm stroke, reaction  2,014 N
    limiting to 10.0 g needs   184 mm stroke, reaction  3,356 N
    limiting to 15.0 g needs   122 mm stroke, reaction  5,034 N

  OPENING SHOCK — and why 'deploy below 25 m/s' was not a fix
    The estimate reduces to Cx*(V_deploy/V_descent)^2 — the AIRCRAFT MASS
    CANCELS. That is worth noticing: it means no amount of airframe design
    changes the answer, and a ledger claim built on it cannot fail.
      deploy 25 m/s, Cx 1.4 (extended-skirt      ) ->   8.2 kN =  24.3 g
      deploy 25 m/s, Cx 1.8 (solid flat circular ) ->  10.5 kN =  31.2 g
      deploy 33 m/s, Cx 1.4 (extended-skirt      ) ->  14.2 kN =  42.3 g
      deploy 33 m/s, Cx 1.8 (solid flat circular ) ->  18.3 kN =  54.5 g

    The canopy implied by Cd 0.85 is a solid flat circular, so Cx 1.8,
    not 1.4 — the first version understated its own finding by 29%.

    Solving for a SAFE full-open deployment speed at the 4.72 g LIMIT
    factor (an opening shock is a limit load; the 7.07 g ultimate this
    file used to solve against leaves no factor of safety on the event):
      V_deploy = V_descent * sqrt(n_limit/Cx) = 9.7 m/s
      stall at the RECOVERY mass 34.22 kg is 13.5 m/s  (MTOW stall is 16.7 m/s,
      and comparing against THAT was the second half of the same defect)
      ->  NOT FEASIBLE, by 3.82 m/s
    There is NO flyable full-open deployment speed. 'Deploy below 25 m/s'
    restated the failing case as its own remedy. The recovery sequence must
    therefore REEF the canopy — a two-stage or sliding reefing that caps the
    first-stage drag area — and the reefing ratio, the disreef delay and the
    bridle load are design items that do not exist yet.

    Neither the bridle nor the airframe pickup is sized anywhere. At 10.5 kN
    that is a primary-structure attachment, not a fitting.

  selfcheck: 91 assertions passed.

============================================================================
WHAT REMAINS BEFORE A SHOP CAN CUT PARTS
============================================================================
  - supplier B-basis allowables substituted for the typical values used here
  - ply-by-ply layup schedules and a laminate analysis, not equivalent-area caps
  - flutter demonstrated on a modal model, per load-out
  - fatigue coupon programme for the shoe fitting and spar root
  - CFD or a tunnel drop test for separation and cavity acoustics
  - engine cooling airflow, fuel head under g, vibration isolation
  - drawings with GD&T, BOM, tooling, assembly sequence, inspection, ATP

============================================================================
WHAT THIS RE-BASELINE DOES NOT CLOSE
============================================================================
  - THE MASS SPIRAL IS NOT CONVERGED. spar_size() now responds to the load it
     is given (F-29): at 52.22 kg it sizes 90.4 mm^2 of cap where the same
     function returned 90.4 mm^2 for ANY load before. `lam` built the wing
     mass layer 1 now carries against the OLD cap, so a heavier cap makes the
     wing heavier again — one turn of the spiral is about 3%. Re-run `lam` at
     this cap area and re-close it. Nobody has.
  - THE AFT STATIC MARGIN NOW CLOSES ON BOTH DOWNWASH MODELS — +7.39% on the
     handbook gradient and +5.27% on `cav`'s vortex lattice, against this
     file's own 5% gate — but the 2.1 points of MAC BETWEEN the two
     neutral points is still decided by an ASSUMED tail height, and the
     closure is sized on the pessimistic end because of it. Fix the height on
     the loft and re-run cav's VLM before this is called settled.
  - AND THE CG BUDGET IS SPENT. 0.199 kg of further growth at the recovery
     pack, or 0.033 kg at the empennage, takes the aft margin back through
     the gate. `rec` reads layer 1's composite recovery arm back out of the
     weight statement, and that arm moved when the converged masses went in,
     so one more turn of that loop is due and it has not been taken.
  - ONE PREDICTED TIP DEFLECTION, with skins and webs, per R-MFG-ATP-1. Until
     it exists the static proof test records deflection rather than judging it,
     which means the wing's stiffness is not verified before first flight.
  - THE V-n ENVELOPE AND THE LAUNCHER AT THE NEW MASS. The gust limit falls
     from 5.95 to 4.72 g as the wing loading rises; the catapult energy and
     exit speed rise with it, past what the launcher in section 4 is sized for.
  - THE SEPARATION MODEL still rests on an ASSUMED store mass distribution.
     Weighing and swinging a real store is still the cheapest test on the list.
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Build: 26-M](/chapters/fischer26-build-mothership.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
