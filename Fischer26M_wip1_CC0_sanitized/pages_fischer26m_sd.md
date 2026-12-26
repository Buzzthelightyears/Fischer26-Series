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

> **KEY TAKEAWAY:** The 26-M is **gust-critical, not manoeuvre-critical** — a 15.24 m/s gust at cruise demands 5.95 g against a 3.8 g manoeuvre limit, a direct consequence of its 16.3 kg/m² wing loading. The wing is a **stiffness and stability structure, not a strength structure**: strength wants 61 mm² of cap, crippling and stiffness want 90 mm², and strength never governs anywhere in the envelope. The layer-1 tail was **oversized in pitch and marginal in yaw**, and this layer sent it back — V_h 0.55 → 0.38, V_v 0.040 → 0.045, dihedral 3° → 2°. And the released store **tumbles**, which sets a spool-up and minimum-release-altitude requirement that appears nowhere in the published material. Two analyses are stated as **requirements, not results**: flutter and fatigue.

### 1. Flight envelope — the gust case governs, and the structure is built to it

| | Value |
|---|---|
| V_s1, 1 g stall | 14.75 m/s EAS |
| V_a, manoeuvre | 35.98 m/s |
| V_c, design cruise | 30.0 m/s |
| V_d, design dive | 36.7 m/s |
| Manoeuvre limit (what the autopilot commands) | +3.8 |
| **Design limit, set by the gust** | **+5.95 / -4.0** |
| **Ultimate** | **+8.92 / -6.01** |

A 15.24 m/s discrete gust at V_c demands **5.95 g** — 1.6× the manoeuvre limit the family quotes. That is a direct consequence of 16.3 kg/m² wing loading. There are three ways out, and the first version of this page took the wrong one.

**The stall does not shed the load.** The FAR-23 gust form is evaluated at sea-level density, so its V is *equivalent* airspeed — and in EAS the stall-limited load factor is altitude-**invariant**: n = (V/V_s1)² = **4.14 g at V_c, at every altitude**. The earlier argument — 3.71 g at 3,000 m, protection real high and absent low — put a true airspeed into an equivalent-airspeed calculation and was wrong in both halves.

**A rough-air speed restriction is not flyable either.** Staying inside 3.8 g would mean slowing to 16.9 m/s EAS in turbulence — 1.15× stall, and below the 30 m/s cruise.

**So carry the gust case, because it is almost free.** The spar is crippling- and stiffness-driven, and the required cap area is the same 90 mm² at 3.8 g, 5.0 g and 5.95 g alike — strength never overtakes the other two anywhere in that range. Paying for strength the structure already has is the cheapest decision on this page.

**Note that V_a now exceeds V_c.** The wing stalls before it can reach 5.95 g at any speed the aircraft flies: aerodynamically it is stall-limited to 4.14 g, and the design load factor is reachable only by a gust — load the autopilot never commanded.

**The negative envelope was absent from the first version entirely.** Inverted stall is 16.49 m/s EAS, so the wing can pull **-3.31 g** at V_c before it stalls. Against the conventional −1.5 g limit (−2.25 g ultimate) the aircraft could have broken itself in any pushover above 24.7 m/s. The negative limit is therefore -4.0 g, -6.01 g ultimate — which covers the attainable case.

### 2. Spanwise loads

Schrenk approximation, with inertia relief from the wing's own mass. There are no wing-mounted stores to relieve the root — semi-recessed carriage puts all four in the fuselage, which is better for drag and worse for bending.

| Case | Root bending | Root shear |
|---|---|---|
| 5.948800529049482 g limit | 1,147 N·m | 1,038 N |
| **8.92 g ultimate** | **1,720 N·m** | **1,556 N** |

For context on the published figures: the ledger's `WING_SPAR_ROOT_MOMENT` gives 80.7 N·m and `07-fischer26.md` gives 190.1 N·m **for the same 8.5 kg airframe** — a 2.36× contradiction between two pages of the same wiki, and neither is this aircraft.

### 3. The spar — three criteria, and strength is never one of them

| Criterion | Cap area |
|---|---|
| Strength at 340 MPa compression | 60.8 mm² |
| Stiffness, tip deflection ≤ 5% semi-span | 90.4 mm² |
| Crippling, w/t ≤ 12 at 30 mm wide | 75.0 mm² |
| **Adopted — driven by STIFFNESS** | **90 mm²** |

3.0 mm thick × 30 mm wide, 12 plies of UD. Web 1.25 mm, driven by **buckling**: shear strength wants only 0.42 mm, but shear BUCKLING wants 1.17 mm. That check did not exist in the first version, and the 0.75 mm web it adopted buckled at ~55% of ultimate while the file reported a clean pass on minimum gauge. Spar mass 1.64 kg for both wings, 32% of the layer-1 wing budget. Tip deflection **125 mm = 5.0%** of semi-span.

Sizing this spar on strength alone gives a cap of 61 mm² — correct arithmetic and an unflyable wing. That is the deeper version of the published error: fixing "section modulus scales with ply count" to "S ∝ h²" is necessary but not sufficient, because on a light high-aspect-ratio wing **strength is not the binding constraint at all.**

### 4. Joints and the catapult interface

Root bending 1,720 N·m over h = 83 mm gives a cap axial load of **±20.7 kN**. Four M8 bolts in double shear carry 128.7 kN — a large margin, and deliberately so: this joint is assembled and broken in the field.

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
| Neutral point | **45.2% MAC** |
| Static margin, forward CG (18.9%) | 26.3% |
| Static margin, aft CG (30.5%) | 14.8% |
| C_n,β | +0.0624 /rad (band 0.05–0.15) |
| C_l,β | -0.0762 /rad |
| \|C_l,β / C_n,β\| | 1.22 |

The layer-1 tail did not survive this check. V_h 0.55 put the neutral point at 54.3% MAC and the static margin at **35.4%** at the forward CG — excessively stable, paying trim drag and pitch response for nothing. Three degrees of dihedral took \|C_l,β/C_n,β\| to 1.59 **at the old V_v of 0.040** — a caveat worth stating, because enlarging the fin alone would have brought 3° to 1.36. Two changes were made together and only their combined effect was measured. **V_h 0.55 → 0.38, V_v 0.040 → 0.045, dihedral 3° → 2°**, and layer 1 was re-run with the new geometry. That is what a second layer is for.

It also sharpens the layer-1 release finding: forward-pair-first would take the CG to 37.3% MAC, leaving a static margin of just **7.9%**. Aft-pair-first holds ≥ 14.8% at every step.

### 6. Control authority

Elevator trim stays inside ±15° at all four corners of the CG and speed envelope — but only because the tail now carries -6.0° of incidence. The first version had **no tail incidence at all** and, with the pitching-moment sign corrected, its forward-CG low-speed corner needed −24.5°. The sign error and the missing incidence between them turned two failures into two published passes. Roll rate pb/2V = 0.135 at 20° aileron, comfortably above the 0.07 minimum. Rudder is not sized by crosswind — parachute recovery means there is no crosswind landing case — nor by engine-out, which a single tractor installation does not have. It is sized by spin recovery, which is a flight-test item.

### 7. Aeroelasticity — requirements, not margins

Divergence speed is estimated at 133 m/s against V_d 36.7 m/s — a ratio of 3.63 — on an **assumed** torsional stiffness derived from the bending inertia. Treat it as an order-of-magnitude reassurance, not a margin.

**Flutter is not computed on this page, and no number here should be read as a flutter margin.** A binary bending–torsion estimate on a tapered, store-carrying wing with a boom-mounted tail is not trustworthy. The requirement is V_flutter ≥ 1.2 × V_d = **44.0 m/s**, demonstrated on a modal model built from measured ground-vibration data, before first flight, and **re-checked for each store load-out** — stores move the wing modes.

**Fatigue is likewise a requirement.** The catapult puts one 5.948800529049482 g-class cycle per sortie through the same shoe fitting and spar root. That is a low-cycle, high-load spectrum, and it needs a coupon programme, not a hand calculation.

### 8. Store separation — and the tumble

Released from a semi-recessed bay the store is **not** in free stream at t = 0: it sits in a cavity at roughly a quarter of freestream dynamic pressure, rising as it emerges. Modelling it as a pylon store in clean flow — as the earlier 1-D estimate did — overstates the drag separation and understates the time to clear.

At 0.1 s the store is 300 mm below the bay at 3.5 m/s. The wing is above the fuselage, so it separates *away* from the lifting surface: the recessed layout helps here.

**But it tumbles.** Drag acts above the store's CG, so it pitches nose-down through ~43° within 0.3 s and keeps rotating; aerodynamic damping does not arrest it. An unpowered quad released into a 30 m/s stream tumbles — that is physics, not a modelling artefact. Two requirements follow, neither of them anywhere in the published material:

1. **Spool-up.** The store's own controller must arrest the tumble, which sets a motor spool-up time and a low-airspeed control-authority requirement — demonstrated from a *tumbling* entry, not a benign drop.
2. **Minimum release altitude.** Recovery costs height: 2–3 s of recovery is 60–120 m before any dive. Release at 3,000 m has ample margin; a low-level release does not.

**Sensitivity:** the whole tumble is driven by an assumed 40 mm offset between the drag line and the store CG, which nobody has measured. At 10 mm the store barely rotates; at 80 mm it tumbles twice as fast. Measuring it on the actual store is a cheap test that removes the largest uncertainty in this section.

### 9. Recovery

Recovery mass 22.67 kg, stores expended. A 3.89 m round canopy at C_d 0.85 gives 6 m/s descent; the airbag then absorbs 408 J, needing 184 mm of stroke to hold 10 g.

**Opening shock sizes the bridle and the airframe pickup, not the canopy.** A full-open deployment at 25 m/s peaks at **5.4 kN = 24 g** on the airframe; at cruise speed it is worse. Both exceed the structural design case in §1. **Deploy below 25 m/s, or reef the canopy** — this is a hard constraint on the recovery sequence, not a detail.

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
  design mass 40.67 kg, CL_max 1.20, wing loading 16.3 kg/m^2
  Vs1  (1 g stall)           14.75 m/s
  Va   (manoeuvre)           35.98 m/s   = Vs1*sqrt(5.95)
       Va EXCEEDS Vc — the wing stalls before it can reach 5.95 g at any
       speed the aircraft flies. Aerodynamically it is stall-limited to 4.14 g;
       the design load factor is reachable only by a GUST, which adds load
       the autopilot never commanded. That is the whole point of section 1.
  Vc   (design cruise)       30.00 m/s
  VCmax (max operating)      33.00 m/s   UL2.1
  Vd   (design dive)         36.67 m/s   = VCmax/0.9, UL2.1
  limit load factors        +5.95 / -4.00
  ULTIMATE                  +8.92 / -6.01   (x1.5 factor of safety)

  gust envelope (STANAG 4703 UL5.3, Kg 0.590)
    Vc: +-15.20 m/s gust -> n = +5.95 / -3.95
    VCmax: +-7.60 m/s gust -> n = +3.72 / -1.72

  GUST GOVERNS: 5.95 g worst gust vs 3.8 g manoeuvre limit — and the structure is built to the gust.

  This aircraft is gust-critical, and that is a direct consequence of its
  low wing loading (16.3 kg/m^2). A 15.2 m/s gust at Vc demands 5.95 g,
  1.6x the manoeuvre limit the family quotes. Three ways out, and the
  design must pick one rather than leave it implicit:
    (a) design the structure to 5.95 g limit / 8.92 g ultimate — heaviest;
    (b) restrict Vc in turbulence to a published rough-air speed;
    (c) rely on the stall to shed the load before the structure sees it.

  (c) DOES NOT WORK, AND THE FIRST VERSION OF THIS PAGE SAID IT DID
    The FAR-23 gust form is evaluated at sea-level density, which means its
    V is EQUIVALENT airspeed. In EAS the stall-limited load factor is
    altitude-INVARIANT: n_stall = (V/Vs1)^2 with Vs1 = 14.75 m/s EAS.
      Vb = Va       36.0 m/s EAS -> stall-limited to  5.95 g at EVERY altitude
      PD cruise     30.0 m/s EAS -> stall-limited to  4.14 g at EVERY altitude
      Vc            30.0 m/s EAS -> stall-limited to  4.14 g at EVERY altitude
    So the stall sheds the gust load only down to 4.14 g, not to 5.9 g.
    The earlier claim — 3.71 g at altitude, protection real high and absent
    low — mixed a true airspeed into an equivalent-airspeed calculation. It
    was wrong in both halves.

  (b) DOES NOT WORK EITHER
    To stay inside 3.8 g the aircraft would have to slow to 16.9 m/s EAS in rough
    air — 1.15x the stall speed. That is not a flyable restriction,
    and layer 1 cruises at 30.0 m/s.

  (a) IS THE ANSWER, AND IT IS ALMOST FREE
    n_limit 3.80 -> M_ult  1,099 N.m, strength needs  38.8 mm^2, adopted 90 mm^2 (stiffness)
    n_limit 5.00 -> M_ult  1,446 N.m, strength needs  51.1 mm^2, adopted 90 mm^2 (stiffness)
    n_limit 5.95 -> M_ult  1,720 N.m, strength needs  60.8 mm^2, adopted 90 mm^2 (stiffness)
    The cap area does not move: it is set by crippling and stiffness, and
    strength never overtakes them across that range. Designing to the full
    gust case buys the whole envelope for no cap area at all.

    ADOPTED: structure to 5.95 g / 8.92 g ultimate positive and -4.0 g / -6.01 g negative.
    The 3.8 g the family quotes remains the MANOEUVRE limit — what the autopilot
    commands — but it is no longer what the structure is built to.

  NEGATIVE ENVELOPE — absent from the first version entirely
    inverted stall 16.49 m/s EAS -> attainable negative g at Vc = -3.31
    against a negative ultimate of -6.01 g.  COVERED
    The conventional -1.5 g would have been exceeded in any pushover above
    24.7 m/s. Taking a textbook value on faith is how that
    happens; the attainable case has to be checked against the airframe.

============================================================================
2. SPANWISE LOADS — Schrenk approximation
============================================================================

  n = 5.95 g (limit) — inertia relief from wing mass included
      y/(b/2)   chord m     w N/m   shear N  moment N.m
         0.00     0.641     529.8    1037.5      1146.7
         0.25     0.594     491.5     717.3       597.5
         0.50     0.526     434.6     426.4       240.1
         0.75     0.424     350.7     178.6        52.2
         0.90     0.331     273.4      60.0         7.6
    ROOT bending moment 1,146.7 N.m   root shear 1,037.5 N

  n = 8.92 g (ULTIMATE) — inertia relief from wing mass included
      y/(b/2)   chord m     w N/m   shear N  moment N.m
         0.00     0.641     794.7    1556.3      1720.0
         0.25     0.594     737.2    1075.9       896.3
         0.50     0.526     651.9     639.7       360.2
         0.75     0.424     526.1     268.0        78.3
         0.90     0.331     410.1      90.1        11.4
    ROOT bending moment 1,720.0 N.m   root shear 1,556.3 N

  AGAINST THE PUBLISHED FIGURES
    The ledger's 8.5 kg claim gives 80.7 N.m; 07-fischer26.md gives 190.1 N.m
    for the SAME aircraft — a 2.36x contradiction, neither of them this one.
    The 26-M at 40.7 kg and 8.92 g ultimate: 1,720 N.m at the root.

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
       3.0 mm thick x 30 mm wide = 12 plies of 0.25 mm UD

  Strength alone gives 61 mm^2 — correct arithmetic, useless spar.
  It deflects 7% of semi-span and the flange would
  cripple far below 340 MPa. On a light, high-AR wing the spar is a
  STIFFNESS structure. Sizing it by strength — or worse, by counting plies
  against a section modulus assumed linear in thickness — is how a spar ends
  up with a published '4% margin' and no flightworthiness behind it.

  WEB — three criteria, and buckling was never checked before
    shear strength (45 MPa +-45)        0.42 mm
    minimum layup gauge (3 plies)     0.75 mm
    SHEAR BUCKLING (k_s 5.35, E 15 GPa)  1.17 mm
    -> ADOPTED 1.25 mm, driven by BUCKLING
       applied 15.0 MPa vs critical 18.1 MPa   MS +0.21
       At the old 0.75 mm the web carried 15.9 MPa against an 8.7 MPa
       critical stress — it buckled at ~55% of ultimate while the file
       reported a clean pass on minimum gauge.

  spar mass  caps 0.98 kg + webs 0.66 kg = 1.64 kg, both wings
    against 5.10 kg budgeted in layer 1 for the ENTIRE wing -> 32% of it
    PLAUSIBLE — skins, ribs and ailerons fit in the remainder

  tip deflection at 5.948800529049482 g limit   125.0 mm = 5.0% of semi-span   PASS

  NOTE: 600 MPa compression is a typical published design value for
  aerospace UD prepreg, used here to SIZE the spar. It is not an allowable,
  and the crippling ratio is a rule of thumb. A build substitutes supplier
  B-basis data and a real laminate analysis, and re-runs this file.

============================================================================
4. WING-ROOT JOINT, HARDPOINTS AND THE CATAPULT SHOE
============================================================================
  root bending 1,720 N.m over h 83 mm
  -> cap axial load  +-20.7 kN (tension one cap, compression the other)
  4 x M8 bolts in double shear carry 128.7 kN  -> MS +5.23
  bearing on a 6 mm laminate: 108 MPa   (OK vs ~350 MPa typical)

  CATAPULT SHOE — the load path that appeared nowhere before
    light load-out (8 kg stores)   v_to 16.34 m/s  KE  4,630 J  a 2.72 g  shoe    926 N
    mid load-out (14 kg stores)    v_to 17.70 m/s  KE  6,372 J  a 3.20 g  shoe  1,274 N
    heavy load-out (20 kg stores)  v_to 18.96 m/s  KE  8,391 J  a 3.67 g  shoe  1,678 N
    The shoe, its backing frame and the holdback must carry the largest of
    these, with the 1.5 factor: design to 2,517 N ultimate.

  PER-LOAD-OUT CHARGE SCHEDULE — the fix for the inverted g-load argument
    A fixed-energy launcher fires a LIGHTER aircraft HARDER (a = E/mL).
    Charging to one published energy and flying three load-outs gives:
      light   34.67 kg on a fixed 8,131 J charge -> 4.78 g
      mid     40.67 kg on a fixed 8,131 J charge -> 4.08 g
      heavy   46.67 kg on a fixed 8,131 J charge -> 3.55 g
    The schedule below holds every load-out to the same 3.6 g instead:
      light   34.67 kg -> charge  4,630 J  (reservoir  5,788 J at 80% efficiency), 2.72 g
      mid     40.67 kg -> charge  6,372 J  (reservoir  7,965 J at 80% efficiency), 3.20 g
      heavy   46.67 kg -> charge  8,391 J  (reservoir 10,488 J at 80% efficiency), 3.67 g

============================================================================
5. STATIC STABILITY — neutral point and derivatives
============================================================================
  wing lift slope a_w         4.791 /rad (0.0836 /deg)
  tail lift slope a_t         4.077 /rad
  downwash de/da              0.305
  effective tail volume Vh    0.380
  NEUTRAL POINT               45.2% MAC

  static margin across the CG envelope from layer 1
    forward limit    CG 18.9% MAC   SM  26.3%   Cm_alpha  -1.261 /rad   OK
    aft limit        CG 30.5% MAC   SM  14.8%   Cm_alpha  -0.708 /rad   OK

    Aft-pair-first release (layer 1) keeps SM >= 14.8% at every step.
    Forward-pair-first would take the CG to 37.3% MAC -> SM 7.9% — still positive but thin.

  DIRECTIONAL AND LATERAL
    Cn_beta  tail +0.0938  fuselage -0.0314  TOTAL +0.0624 /rad
      stable (>0); 0.05-0.15 /rad is the usual band -> in band
    Cl_beta  dihedral -0.0418  high-wing -0.0344  TOTAL -0.0762 /rad
      stable (<0); |Cl_beta/Cn_beta| = 1.22 (spiral/dutch-roll balance acceptable)

============================================================================
6. CONTROL AUTHORITY
============================================================================
  elevator 35% chord, tau 0.55  ->  Cm_de -0.7669 /rad (-0.01339 /deg)

  TRIM — elevator required at the CG extremes, both ends of the speed range
  tail incidence i_t = -6.0 deg, set to unload the
  elevator at the low-speed forward-CG corner. Without it the elevator
  carries the entire trim load and that corner needs -24.5 deg.
    fwd CG @ 1.15 Vs  V  17.0 m/s  CL  0.91  elevator  -13.6 deg   OK
    fwd CG @ cruise   V  33.0 m/s  CL  0.24  elevator   -0.5 deg   OK
    aft CG @ 1.15 Vs  V  17.0 m/s  CL  0.91  elevator   -5.8 deg   OK
    aft CG @ cruise   V  33.0 m/s  CL  0.24  elevator   +1.5 deg   OK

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
  estimated GJ                 6,451 N.m^2   (from I, ASSUMED torsion factor)
  divergence speed V_div        133.2 m/s
  Vd                             36.7 m/s   -> V_div/Vd 3.63  (meets the 1.2 minimum)

  FLUTTER IS NOT COMPUTED HERE, and no number in this file should be read
  as a flutter margin. A binary bending-torsion estimate on a tapered,
  store-carrying wing with a boom-mounted tail is not trustworthy. The
  REQUIREMENT is:
     V_flutter >= 1.2 x Vd = 44.0 m/s, demonstrated by a proper
     modal model (measured GVT mass/stiffness) before first flight, and
     re-checked for each store load-out, since stores move the wing modes.
  FATIGUE is likewise a requirement, not a result: the catapult delivers one
  5.9 g-class cycle per sortie into the same shoe fitting and spar
  root, which is a low-cycle, high-load spectrum that needs a coupon
  programme rather than a hand calculation.

============================================================================
8. STORE SEPARATION — from a cavity, not from free stream
============================================================================
  store 3.5 kg (the MID load-out, not the 2 kg light one the
  earlier proofs used), released at 30 m/s and 3,000 m, 2.5 m/s ejector

       t s   drop m    aft m  pitch deg   vz m/s
      0.05    0.138    0.002       0.14     2.99
      0.10    0.300    0.009       1.59     3.48
      0.20    0.697    0.047      10.80     4.46
      0.30    1.193    0.115      28.30     5.44
      0.50    2.478    0.342      87.56     7.40

  CLEARANCE CHECK
    at 0.1 s the store is 300 mm below the bay and moving down at 3.5 m/s
    the wing is above the fuselage (high wing), so the store separates AWAY
    from the lifting surface — the recessed layout helps here, not hinders

  THE STORE TUMBLES, AND THAT IS THE REAL RESULT HERE
    Drag acts above the store's CG, so it pitches nose-down through 28 deg
    within 0.3 s and keeps rotating. Aerodynamic damping does not arrest it —
    adding a damping term changes 139 deg to 133 deg at 0.5 s. An unpowered
    quad released into a 30 m/s stream tumbles; this is physics, not an
    artefact, and no amount of ejector design prevents it.

    Two requirements fall out, and neither appears anywhere in the
    published material:
      1. SPOOL-UP. The store's own controller must arrest the tumble. That
         sets a motor spool-up time and a control-authority requirement at
         low airspeed, and it must be demonstrated from a tumbling entry,
         not from a benign drop.
      2. MINIMUM RELEASE ALTITUDE. Recovery consumes height. At the drop
         rates above the store falls ~2.5 m in the first half second
         alone; a 2-3 s recovery allowance is 60-120 m before any dive.
         Release at 3,000 m has ample margin — a low-level release does not.

    SENSITIVITY: the entire tumble is driven by an ASSUMED 40 mm offset
    between the drag line and the store CG. Nobody has measured it. If the
    real offset is 10 mm the store barely rotates; if it is 80 mm it tumbles
    twice as fast. Measuring that offset on the actual store is a cheap test
    that removes the largest uncertainty in this section.

  WHAT THIS STILL DOES NOT MODEL: the carrier's own flow field, cavity
  acoustics, store-to-store interference on a salvo, and the pitch response
  to asymmetric ejector force. Those need CFD or a tunnel drop test. The
  earlier pages called a 1-D drag estimate 'the safety proof'; this is a
  3-DOF estimate and it is still not a safety proof.

============================================================================
9. RECOVERY — parachute and airbag
============================================================================
  recovery mass 22.67 kg (stores expended, reserve fuel only)
    descent 5.0 m/s -> CdS 14.52 m^2 -> round canopy dia 4.66 m at Cd 0.85
    descent 6.0 m/s -> CdS 10.08 m^2 -> round canopy dia 3.89 m at Cd 0.85
    descent 7.0 m/s -> CdS  7.41 m^2 -> round canopy dia 3.33 m at Cd 0.85

  at 6 m/s the airbag absorbs 408 J
    limiting to  6.0 g needs   306 mm stroke, reaction  1,334 N
    limiting to 10.0 g needs   184 mm stroke, reaction  2,223 N
    limiting to 15.0 g needs   122 mm stroke, reaction  3,335 N

  OPENING SHOCK — and why 'deploy below 25 m/s' was not a fix
    The estimate reduces to Cx*(V_deploy/V_descent)^2 — the AIRCRAFT MASS
    CANCELS. That is worth noticing: it means no amount of airframe design
    changes the answer, and a ledger claim built on it cannot fail.
      deploy 25 m/s, Cx 1.4 (extended-skirt      ) ->   5.4 kN =  24.3 g
      deploy 25 m/s, Cx 1.8 (solid flat circular ) ->   6.9 kN =  31.2 g
      deploy 33 m/s, Cx 1.4 (extended-skirt      ) ->   9.4 kN =  42.3 g
      deploy 33 m/s, Cx 1.8 (solid flat circular ) ->  12.1 kN =  54.5 g

    The canopy implied by Cd 0.85 is a solid flat circular, so Cx 1.8,
    not 1.4 — the first version understated its own finding by 29%.

    Solving for a SAFE full-open deployment speed at 8.92 g ultimate:
      V_deploy = V_descent * sqrt(n_ult/Cx) = 13.4 m/s
      stall speed is 14.8 m/s  ->  NOT FEASIBLE
    There is NO flyable full-open deployment speed. 'Deploy below 25 m/s'
    restated the failing case as its own remedy. The recovery sequence must
    therefore REEF the canopy — a two-stage or sliding reefing that caps the
    first-stage drag area — and the reefing ratio, the disreef delay and the
    bridle load are design items that do not exist yet.

    Neither the bridle nor the airframe pickup is sized anywhere. At 6.9 kN
    that is a primary-structure attachment, not a fitting.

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
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Build: 26-M](/chapters/fischer26-build-mothership.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
