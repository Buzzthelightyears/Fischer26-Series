<a id="fischer26m-pd"></a>
<!-- page: /chapters/fischer26m-preliminary-design.html | slug: fischer26m-preliminary-design -->

```yaml
id: "F.M-PD"
title: Fischer 26-M — Preliminary Design (Foundation)
cluster: FISCHER26
source: /chapters/fischer26m-preliminary-design.html
depends_on: ["F.M", "F.BM", "F.1"]
related: ["F.B", "F.9", "F.7E"]
influences: ["F.M", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Preliminary Design (Foundation)

*Source page:* `/chapters/fischer26m-preliminary-design.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-PD

*Summary:* The geometry, drag polar, weight-and-balance, engine match and corrected performance the 26-M did not previously have. Everything is computed by `fischer26m_pd.py` and this page is generated from it, so the prose cannot drift from the arithmetic.

> **KEY TAKEAWAY:** The 26-M now has a frozen external geometry, a component drag build-up, a closed weight and balance with a CG envelope through every release step, and a propeller matched to a specific published engine. Two decisions changed the aircraft: the four FPVs are carried **semi-recessed** rather than on pylons (0.0701 → 0.0269 C_D0, L/D max 9.2 → 14.9), and the engine is **right-sized to 50 cc** rather than 100 cc, moving cruise from ~19% of rated power to ~51% where a two-stroke's fuel consumption is survivable. With an honest fuel budget — start, climb, 30 min loiter and a 15% reserve all deducted — combat radius is **276–296 km**, which brackets the 250 km the earlier pages claimed without any of their optimism. This is a **preliminary design at TRL 2**, not a manufacturing package: there are no drawings, no layup schedules and no acceptance test here, and structures, stability and separation are the next layer, not this one.

### Why this page exists

The earlier 26-M material sized masses and energies against an **assumed** lift-to-drag ratio and an **assumed** propeller, with no geometry underneath either. That is why an independent review could show four exposed stores adding more drag than the whole clean airframe while the pages went on applying L/D 13 to the loaded ingress. Nothing downstream — no spar, no stability derivative, no separation trajectory — can be computed until the shape and the drag are real. This page is that layer and nothing more.

### 1. Frozen geometry

| Item | Value | Basis |
|---|---|---|
| Wing area S | 2.50 m² | set by catapult energy, not cruise |
| Span / aspect ratio | 5.00 m / 10.0 | endurance-biased, still catapult-able |
| Root / tip chord | 0.645 / 0.355 m | taper 0.55 |
| Mean aerodynamic chord | 0.514 m at y = 1.129 m | computed |
| Airfoil | NACA 4415, t/c 15% | Abbott & von Doenhoff, wind-tunnel |
| Washout / dihedral / incidence | -2.0° / 2.0° / 2.0° | tip stalls after root |
| Fuselage | 2.30 × 0.430 × 0.32 m | sized around four recessed bays — see §1b |
| Horizontal tail | 0.315 m², V_h 0.38 | volume coefficient, arm 1.55 m |
| Vertical tail | 0.363 m², V_v 0.045 | volume coefficient |

### 1b. Volume closure — does the payload fit?

The store is now **defined** (420 × 190 × 170 mm, 3.5 kg) and its frontal area **derived** from those dimensions rather than asserted. The first pass asserted a frontal area and a recess depth independently; together they implied a store 300 mm tall and 167 mm wide, two of which need 334 mm inside a 340 mm fuselage. The payload did not fit, and nothing in the file could notice, because no dimension was ever written down.

| | |
|---|---|
| Fuselage gross / usable at 62% | 316 L / 196 L |
| Total demand | 94 L |
| **Margin** | **102 L** |
| Width: 2×190 + keel + skins | 430 mm in 430 mm |
| Depth: recess + spar box + structure | 219 mm in 320 mm |

A geometry freeze that has never been asked whether the parts fit is not a freeze. This check now runs on every build.

NACA 4415 was chosen over a higher-lift modern section for three reasons: 15% thickness gives the spar depth and the bay volume this fuselage needs, its stall is gentle and well documented, and its data is **wind-tunnel measured** rather than panel-code output — which matters on a site that separates cited data from computed estimates.

### 2. The drag polar, and what carriage does to it

Component build-up by the standard flat-plate/form-factor method (Raymer ch. 12), at 3000 m and 30 m/s.

| Configuration | C_D0 | L/D max | Note |
|---|---|---|---|
| Clean, stores released | **0.02479** | 15.48 | egress condition |
| **Semi-recessed stores** | **0.02685** | **14.88** | adopted |
| Exposed pylons | 0.07013 | 9.21 | the earlier assumption |

On exposed pylons the four stores alone are **59% of the total parasite drag** and the aircraft cannot reach its own L/D max — the required lift coefficient exceeds C_L,max. Semi-recessing them costs fuselage volume and a more complex release, and buys back a factor of 2.6 in parasite drag (1.62× in L/D max). That trade is the single most consequential decision on this page.

Oswald efficiency e = 0.757, induced factor k = 0.0421, both from the planform.

### 3. Weight and balance

Datum at the nose tip, x positive aft. MAC leading edge at x = 0.720 m.

| | kg |
|---|---|
| Empty (no fuel, no stores) | **22.07** |
| Mission fuel | 4.60 |
| Four stores at 3.5 kg | 14.00 |
| **MTOW, mid load-out** | **40.67** |
| Wing loading | 16.27 kg/m² |

This is heavier than the 37 kg the earlier pages carried, and deliberately so: the 1.22 kg RF mast cluster both pages say the aircraft carries, and a 2.05 kg parachute-and-airbag recovery system, were absent from that budget entirely.

**The release sequence is a stability decision, not a preference.** The bays are *tandem* — a semi-recessed fuselage has no inboard and outboard — so the family's "inboard pair, then outboard pair" rule does not transfer. Dropping the **forward** pair first unloads the nose and drives the CG aft, toward the stability limit, at the worst possible moment. Dropping the **aft** pair first keeps the CG inside the envelope reported in the listing below across the whole mission. Aft pair first is adopted. This is provisional until the neutral point is computed in the next layer.

### 4. Powerplant — and why 50 cc, not 100 cc

**Selected: Orbital Corporation 50 cc heavy-fuel two-stroke.** 2.8 kW at 6500 rpm, ~3.0 kg dry, BSFC 0.340 kg/kWh typical, ~250 W electrical output, −30 to +55 °C, JP-5/JP-8/Jet-A and gasoline, TBO 300–500 h.

Cruise shaft power required at 30 m/s is **1,417 W**. Against that:

| Engine | Rated | Cruise as % of rated |
|---|---|---|
| DA-100L, 100 cc | 7,300 W | 19.4% |
| DA-100 EFI, 100 cc | 5,500 W | 25.8% |
| **Orbital 50 cc HFE** | 2,800 W | 50.6% |

A two-stroke at 15–20% load sits far off its consumption island. Right-sizing the engine is worth more range here than any change to the airframe. Heavy fuel additionally removes the gasoline logistics chain and cuts the thermal signature the signature-reduction page (F.9) has to work against.

**Two honest caveats.** The engine's published lower limit is −30 °C against the family's −40 °C Norrbotten requirement — that gap needs either a qualification programme, a heated installation, or an explicit restriction on the arctic role. And the 250 W alternator covers the 161 W steady electrical load with margin but **not** the ~294 W surge when the dorsal jammer fires; that surge must come from the buffer battery, and the battery must be sized for it.

### 5. Corrected performance

C_L,max, 3-D and Reynolds-corrected, is **1.20** — which vindicates the 26-M's published 1.2 and means the family's 1.5 standard does not apply to this section at this Reynolds number.

| | Value |
|---|---|
| Stall, sea level, 40.7 kg | 14.75 m/s |
| Catapult exit at 1.2 V_s | 17.70 m/s |
| Launch kinetic energy | **6,372 J** |
| Cruise L/D at 30 m/s, loaded | 11.73 |
| Best L/D, loaded | 14.41 at 21 m/s |
| Rate of climb, sea level | 3.87 m/s |
| Rate of climb at 3000 m | 2.20 m/s |

**Mission fuel budget**, deducted before any radius is claimed: 0.10 kg start and launch, 0.31 kg climb (17.0 min to 3000 m), 0.30 kg for 30 minutes of loiter over the target, 0.69 kg reserve — leaving **3.20 kg of 4.60 kg** for cruise.

| Cruise | BSFC | Radius |
|---|---|---|
| 28 m/s | 0.340 (manufacturer typical) | 400 km |
| 28 m/s | 0.46 (partial-load, ASSUMED) | **296 km** |
| 30 m/s | 0.340 | 374 km |
| 30 m/s | 0.46 | **276 km** |

The pessimistic column is the one to plan against until a dyno map exists. It still brackets the 250 km the earlier pages claimed — the earlier figure was approximately right for the wrong reasons, arriving there through an optimistic BSFC and an optimistic L/D that happened to cancel the fuel it never budgeted.

### 6. What is assumed rather than derived or cited

Stated plainly, because the rest of this page is only as good as these:

- **Propeller efficiency 0.72 in cruise** — needs a real propeller map or a blade-element run against the chosen diameter and pitch.
- **BSFC 0.46 kg/kWh at ~50% load** — the manufacturer publishes 0.340 "typical"; the partial-load island needs the dyno map.
- **Cavity C_d 0.10 for a semi-recessed store** — Hoerner shallow-cavity regime; a real number needs CFD or a tunnel run on the actual recess.
- **Cooling drag 6% and protuberances 8% of clean C_D0** — standard build-up allowances; refine once the cowl and masts are drawn.
- **Component masses** — layout estimates at preliminary-design fidelity, not weighed parts.
- **C_L,max 3-D = 0.90 × 2-D at design Re** — standard finite-wing factor; washout and the fuselage carry-through will move it.

### 7. What this page does not contain

The next layer, in dependency order. None of it can be done before the above is reviewed, and no amount of additional executable proof substitutes for it:

V-n diagram and limit/ultimate load cases · Schrenk lift distribution, spar shear, moment, deflection and cap sizing · wing-root joint, fittings, catapult shoe and bay-cutout load paths · neutral point, static margin, stability derivatives, control authority and hinge moments · trim across the CG range and across each release step · flutter and divergence margin · 3-DOF store separation from a recessed bay, where the store leaves a cavity rather than free stream · parachute and airbag sizing against the recovery energy · engine cooling airflow, fuel head under g, vibration isolation.

After that, and only after that: drawings with GD&T, bill of materials, layup schedules, tooling, assembly sequence, inspection and acceptance test.

### 8. Data provenance

**CALCULATED / DESIGN GOAL** throughout, computed by `fischer26m_pd.py` and re-runnable. Geometry, drag build-up and performance are derived here from first principles by standard methods (Raymer ch. 12; Abbott & von Doenhoff for the section). Engine figures are **cited from the manufacturer**. The six items in §6 are **ASSUMED** and labelled as such. No 26-M has been built or flown, and nothing on this page is a measurement.

<details>
<summary>Full calculator output</summary>

```
==========================================================================
1. GEOMETRY — frozen
==========================================================================
  wing area S             2.500 m^2
  span b                  5.000 m        AR 10.0
  root / tip chord        0.645 / 0.355 m   taper 0.55
  MAC                     0.514 m   at y = 1.129 m from centreline
  airfoil                NACA 4415 (t/c 15%), washout -2.0 deg
  dihedral / incidence   2.0 / 2.0 deg
  fuselage               2.30 x 0.43 x 0.32 m  (equiv. dia 0.419 m, fineness 5.49)
  horizontal tail         0.315 m^2   Vh 0.38, arm 1.55 m
  vertical tail           0.363 m^2   Vv 0.045
  aileron                25% chord over 38% semi-span

==========================================================================
2b. VOLUME CLOSURE — does the payload actually fit?
==========================================================================
  store 420 x 190 x 170 mm  -> frontal 0.0323 m^2 (DERIVED, not asserted)
  fuselage 2.30 x 0.430 x 0.32 m  gross 316 L, usable at 62% 196 L
    4 stores (recessed part)       32.6 L
    recovery, packed               18.0 L
    engine + installation          14.0 L
    avionics + power                9.0 L
    fuel incl. tank walls           7.2 L
    RF mast cluster                 7.0 L
    release gear                    6.0 L
    TOTAL DEMAND                   93.7 L    margin +102.5 L

  linear packing, two stores abreast x two tandem
    width   2x190 + keel 40 + skins 10 = 430 mm in 430 mm   OK
    length  2x420 + gap 100 = 940 mm in 1265 mm of bay length   OK
    depth   recess 102 + spar box 97 + structure 20 = 219 mm in 320 mm   OK

  VOLUME CLOSES

==========================================================================
3. DRAG BUILD-UP  (V = 30 m/s, 3000 m, rho 0.909)
==========================================================================

  clean (stores released)
     wing             0.01281   (51.7%)
     fuselage         0.00551   (22.2%)
     protuberances    0.00174   ( 7.0%)
     v-tail           0.00173   ( 7.0%)
     h-tail           0.00170   ( 6.8%)
     cooling          0.00130   ( 5.3%)
     TOTAL CD0        0.02479    e 0.757   k 0.0421
     L/D max          15.48   at CL 0.768

  semi-recessed stores
     wing             0.01281   (47.7%)
     fuselage         0.00551   (20.5%)
     stores           0.00207   ( 7.7%)
     protuberances    0.00174   ( 6.5%)
     v-tail           0.00173   ( 6.5%)
     h-tail           0.00170   ( 6.3%)
     cooling          0.00130   ( 4.9%)
     TOTAL CD0        0.02685    e 0.757   k 0.0421
     L/D max          14.88   at CL 0.799

  exposed pylons (old assumption)
     stores           0.04134   (59.0%)
     wing             0.01281   (18.3%)
     fuselage         0.00551   ( 7.9%)
     pylons           0.00400   ( 5.7%)
     protuberances    0.00174   ( 2.5%)
     v-tail           0.00173   ( 2.5%)
     h-tail           0.00170   ( 2.4%)
     cooling          0.00130   ( 1.9%)
     TOTAL CD0        0.07013    e 0.757   k 0.0421
     L/D max           9.21   at CL 1.291

==========================================================================
4. WEIGHT AND BALANCE   (datum = nose tip, x positive aft)
==========================================================================
  MAC leading edge at x = 0.720 m ; MAC = 0.514 m ; quarter-chord at 0.849 m

  item                           kg    arm m     kg.m
  wing structure               5.10    0.936    4.773   spar, skins, ribs, ailerons
  fuselage structure           3.40    0.950    3.230   shell, frames, bay walls
  tail surfaces + booms        1.35    2.349    3.170   HT, VT, boom
  engine + ignition            3.00    0.300    0.900   Orbital 50cc HFE, dry, cited
  engine installation          0.85    0.340    0.289   mount, isolators, cowl, exhaust + cooler
  propeller + spinner          0.45    0.120    0.054   matched below
  fuel system (dry)            0.60    0.780    0.468   tank, pump, lines, filter
  fuel (mission)               4.60    0.800    3.680   sized below; near CG so burn-off is small
  avionics + autopilot         0.95    0.580    0.551   FC, GNSS, air data, wiring
  comms + RF mast cluster      1.22    0.660    0.805   2 rotating masts + dorsal dome
  power system                 0.85    0.620    0.527   buffer LiPo, regulators, PMU
  recovery (chute+airbag)      2.05    1.320    2.706   parachute, mortar, bag, inflator
  release gear (4 bays)        1.80    0.869    1.563   latches, ejectors, sway pads
  catapult shoe + fittings     0.45    0.789    0.355   hardpoint, holdback
  store 1 (3.5 kg)             3.50    0.629    2.200
  store 2 (3.5 kg)             3.50    0.629    2.200
  store 3 (3.5 kg)             3.50    1.049    3.670
  store 4 (3.5 kg)             3.50    1.049    3.670

  MTOW (mid load-out)         40.67    0.856   CG 26.4% MAC
  empty (no fuel/stores)      22.07
  wing loading                16.27 kg/m^2

  RELEASE SEQUENCE — which pair goes first is a real decision, not a
  preference. The bays are TANDEM (a semi-recessed fuselage has no inboard
  and outboard), so the family's 'inboard pair then outboard' rule does not
  transfer. Dropping the forward pair first unloads the nose and drives the
  CG aft, toward the stability limit, at the worst moment.

     forward pair first
        launch, full fuel, 4 stores      40.67 kg   CG  26.4% MAC
        cruise, half fuel, 4 stores      38.37 kg   CG  27.1% MAC
        after first pair released        31.17 kg   CG  37.3% MAC
        after all four released          24.07 kg   CG  29.6% MAC
        recovery, reserve fuel only      22.67 kg   CG  30.5% MAC
        CG range 26.4% to 37.3% MAC   spread 10.8%

     AFT pair first
        launch, full fuel, 4 stores      40.67 kg   CG  26.4% MAC
        cruise, half fuel, 4 stores      38.37 kg   CG  27.1% MAC
        after first pair released        31.17 kg   CG  18.9% MAC
        after all four released          24.07 kg   CG  29.6% MAC
        recovery, reserve fuel only      22.67 kg   CG  30.5% MAC
        CG range 18.9% to 30.5% MAC   spread 11.6%

     ADOPTED: aft pair first. CG stays within 18.9%-30.5% MAC.
     A neutral point near 40-45% MAC is expected for this tail volume, so the
     aft-first sequence keeps a positive static margin at every step. That is
     provisional until the neutral point is actually computed in the next layer.

==========================================================================
5. PROPULSION — engine choice and propeller match
==========================================================================
  SELECTED: Orbital Corporation 50 cc heavy-fuel two-stroke
     2.8 kW @ 6500 rpm | 3.0 kg dry | BSFC 0.340 kg/kWh typical
     250 W electrical | -30 to +55 C | JP-5/JP-8/Jet-A + gasoline

  WHY NOT THE 100 cc CLASS THE PAGES ASSUME
     cruise shaft power required at 30 m/s = 1,417 W
     DA-100L (100cc)        7,300 W rated -> cruise at 19.4% of rated
     DA-100 EFI (100cc)     5,500 W rated -> cruise at 25.8% of rated
     Orbital 50cc HFE       2,800 W rated -> cruise at 50.6% of rated
     A two-stroke at 15% load runs far off its BSFC island; at ~50% it does not.
     Right-sizing the engine is worth more range than any airframe change here.

  PROPELLER MATCH
     D 22.0 in  cruise thrust   47.6 N | static (SL, full)  109.1 N | T/W 0.27
     D 24.0 in  cruise thrust   47.6 N | static (SL, full)  115.5 N | T/W 0.29
     D 26.0 in  cruise thrust   47.6 N | static (SL, full)  121.7 N | T/W 0.31
     D 28.0 in  cruise thrust   47.6 N | static (SL, full)  127.8 N | T/W 0.32
     Catapult gate is T/W >= 0.30 at launch mass.

==========================================================================
6. PERFORMANCE — re-derived from the geometry above
==========================================================================
  CL_max (3-D, Re-corrected)   1.20   [was 1.2 asserted, family standard says 1.5]
  stall, sea level, 40.7 kg   14.75 m/s   -> catapult exit at 1.2 Vs = 17.70 m/s
  stall at 3000 m            17.12 m/s
  launch kinetic energy        6,372 J   (mid load-out, this geometry)

  CRUISE SWEEP (semi-recessed stores, loaded)
      V m/s      CL       CD    L/D   P_req W  % rated
         22   0.725   0.0505  14.37       848    30.3%
         25   0.562   0.0410  13.70     1,011    36.1%
         28   0.448   0.0356  12.57     1,234    44.1%
         30   0.390   0.0333  11.73     1,417    50.6%
         33   0.322   0.0308  10.47     1,746    62.4%
         36   0.271   0.0291   9.30     2,144    76.6%
         40   0.219   0.0276   7.95     2,788    99.6%
    best L/D 14.37 at 22 m/s

  MISSION FUEL BUDGET — taken out before any range is claimed
     start, taxi, launch           0.10 kg
     climb to 3000 m (17.0 min)    0.31 kg
     30 min loiter over target     0.30 kg
     reserve (15%)                 0.69 kg
     -> available for cruise       3.20 kg  of 4.60 kg

  RANGE — Breguet on the CRUISE fuel only, with the real drag model
    28 m/s (best-endurance-ish  ) BSFC manufacturer typical 0.340   range     802 km  radius    401 km
    28 m/s (best-endurance-ish  ) BSFC partial-load ASSUMED 0.46    range     592 km  radius    296 km
    30 m/s (design cruise       ) BSFC manufacturer typical 0.340   range     748 km  radius    374 km
    30 m/s (design cruise       ) BSFC partial-load ASSUMED 0.46    range     553 km  radius    276 km
    Radius = range/2. Start, climb, loiter and reserve are already deducted
    above, so these are out-and-back figures, not still-air maxima.

  CLIMB
        0 m   V  17.0 m/s   P_avail  2,016 W   P_req    471 W   RoC  3.87 m/s
     1000 m   V  17.9 m/s   P_avail  1,805 W   P_req    496 W   RoC  3.28 m/s
     2000 m   V  18.8 m/s   P_avail  1,609 W   P_req    522 W   RoC  2.72 m/s
     3000 m   V  19.7 m/s   P_avail  1,427 W   P_req    551 W   RoC  2.20 m/s
     4000 m   V  20.8 m/s   P_avail  1,260 W   P_req    582 W   RoC  1.70 m/s

  ELECTRICAL
    steady 161 W vs 250 W engine alternator  -> margin +89 W
    dorsal jammer surge 294 W -> -44 W, covered by the buffer LiPo, not the alternator

==========================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==========================================================================
  * prop efficiency 0.72 in cruise
      ASSUMED — needs a real prop map or a blade-element run against the chosen diameter and pitch
  * BSFC 0.46 kg/kWh at ~50% load
      ASSUMED — manufacturer publishes 0.340 'typical'; the partial-load island needs the dyno map
  * cavity Cd 0.10 for a semi-recessed store
      Hoerner shallow-cavity regime; a real number needs CFD or a tunnel run on the actual recess
  * cooling drag 6%, protuberances 8% of clean CD0
      standard build-up allowances (Raymer); refine when the cowl and masts are drawn
  * component masses
      layout estimates at PDR fidelity, not weighed parts
  * CL_max 3-D = 0.90 x (2-D at design Re)
      standard finite-wing factor; washout and the fuselage carry-through will move it

==========================================================================
NOT IN THIS LAYER — the next one
==========================================================================
  - V-n diagram and limit/ultimate load cases
  - Schrenk lift distribution, spar shear/moment/deflection, cap sizing
  - wing-root joint, fittings, catapult shoe and bay-cutout load paths
  - neutral point, static margin, stability derivatives, control authority
  - trim across the CG range and across each release step
  - flutter and divergence margin
  - 3-DOF store separation from a recessed bay (cavity flow, not free stream)
  - parachute and airbag sizing against the recovery energy
  - engine cooling airflow, fuel head under g, vibration isolation
```

</details>

*Related:* [Fischer 26-M](/chapters/fischer26m.html) · [Build: 26-M](/chapters/fischer26-build-mothership.html) · [Signature Reduction](/chapters/fischer26-signature-reduction.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [Fischer 26-M](/chapters/fischer26m.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
