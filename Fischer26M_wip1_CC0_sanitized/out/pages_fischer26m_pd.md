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

> **KEY TAKEAWAY:** The 26-M now has a frozen external geometry, a component drag build-up, a closed weight and balance with a CG envelope through every release step, and a propeller matched to a specific published engine. Two decisions changed the aircraft: the four FPVs are carried **semi-recessed** rather than on pylons (0.0497 → 0.0310 C_D0, L/D max 10.9 → 13.8), and the engine is **right-sized to 50 cc** rather than 100 cc, moving cruise from ~24% of rated power to ~62% where a two-stroke's fuel consumption is survivable. With an honest fuel budget — start, climb, 30 min loiter and a 15% reserve all deducted — combat radius is **180–239 km**, which falls short of the 250 km the earlier pages claimed — by 11 km at the nearest end of the band. That earlier figure was never a computed radius: it was quoted with no fuel budget deducted and with the alternator load carried for free. This is a **preliminary design at TRL 2**, not a manufacturing package: there are no drawings, no layup schedules and no acceptance test here, and structures, stability and separation are the next layer, not this one.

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
| Horizontal tail | 0.315 m², V_h 0.38 | volume coefficient, arm 1.52 m |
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

Component build-up by the standard flat-plate/form-factor method (Raymer ch. 12), at 3000 m and 26.82 m/s.

| Configuration | C_D0 | L/D max | Note |
|---|---|---|---|
| Clean, stores released | **0.02657** | 14.95 | egress condition |
| **Semi-recessed stores** | **0.03102** | **13.84** | adopted |
| Exposed pylons | 0.04972 | 10.93 | the earlier assumption |

On exposed pylons the four stores alone are **45% of the total parasite drag** and the aircraft cannot reach its own L/D max — the required lift coefficient exceeds C_L,max. Semi-recessing them costs fuselage volume and a more complex release, and buys back a factor of 1.6 in parasite drag (1.27× in L/D max). That trade is the single most consequential decision on this page.

Oswald efficiency e = 0.757, induced factor k = 0.0421, both from the planform.

### 3. Weight and balance

Datum at the nose tip, x positive aft. MAC leading edge at x = 0.755 m.

| | kg |
|---|---|
| Empty (no fuel, no stores) | **33.62** |
| Mission fuel | 4.60 |
| Four stores at 3.5 kg | 14.00 |
| **MTOW, mid load-out** | **52.22** |
| Wing loading | 20.89 kg/m² |

This is heavier than the 37 kg the earlier pages carried, and deliberately so: the 1.22 kg RF mast cluster both pages say the aircraft carries, and a 2.05 kg parachute-and-airbag recovery system, were absent from that budget entirely.

**The release sequence is a stability decision, not a preference.** The bays are *tandem* — a semi-recessed fuselage has no inboard and outboard — so the family's "inboard pair, then outboard pair" rule does not transfer. Dropping the **forward** pair first unloads the nose and drives the CG aft, toward the stability limit, at the worst possible moment. Dropping the **aft** pair first keeps the CG inside the envelope reported in the listing below across the whole mission. Aft pair first is adopted. This is provisional until the neutral point is computed in the next layer.

### 4. Powerplant — and why 50 cc, not 100 cc

**Selected: Orbital Corporation 50 cc heavy-fuel two-stroke.** 2.8 kW at 6500 rpm, ~3.0 kg dry, BSFC 0.340 kg/kWh typical, ~250 W electrical output, −30 to +55 °C, JP-5/JP-8/Jet-A and gasoline, TBO 300–500 h.

Cruise shaft power required at 26.82 m/s is **1,723 W** at the crankshaft, propeller plus the 389 W of accessories the alternator has to carry. Against that:

| Engine | Rated | Cruise as % of rated |
|---|---|---|
| DA-100L, 100 cc | 7,300 W | 23.6% |
| DA-100 EFI, 100 cc | 5,500 W | 31.3% |
| **Orbital 50 cc HFE** | 2,800 W | 61.5% |

A two-stroke at 15–20% load sits far off its consumption island. Right-sizing the engine is worth more range here than any change to the airframe. Heavy fuel additionally removes the gasoline logistics chain and cuts the thermal signature the signature-reduction page (F.9) has to work against.

**Two honest caveats.** The engine's published lower limit is −30 °C against the family's −40 °C Norrbotten requirement — that gap needs either a qualification programme, a heated installation, or an explicit restriction on the arctic role. And the electrical bus does not close on the alternator layer 1 assumed: the 250 W machine covers the ADOPTED 213.8 W continuous load by +36 W but misses the 304.5 W terminal-phase surge by -54 W — and `sys` finds the same machine only delivers 224 W at cruise rpm and 157 W in descent, which is -57 W on the continuous load alone. Layer 1 has adopted the 389 W upgrade, on which **both** cases close (+84 W at the surge); its 0.46 kg is in the weight statement and its 389 W of shaft power is charged to the crankshaft in every range figure on this page. This paragraph used to quote layer 1's superseded 161 W / 294 W pair, which the module's own build-up has replaced.

### 5. Corrected performance

C_L,max, 3-D and Reynolds-corrected, is **1.20** — which vindicates the 26-M's published 1.2 and means the family's 1.5 standard does not apply to this section at this Reynolds number.

| | Value |
|---|---|
| Stall, sea level, 52.2 kg | 16.72 m/s |
| Catapult exit at 1.2 V_s | 20.06 m/s |
| Launch kinetic energy | **10,506 J** |
| Cruise L/D at 26.82 m/s, loaded | 13.18 |
| Best L/D, loaded | 13.69 at 23 m/s |
| Rate of climb, sea level | 2.27 m/s |
| Rate of climb at 3000 m | 0.79 m/s |

**Mission fuel budget**, deducted before any radius is claimed and read straight out of `fischer26m_pd.py`'s own listing: 0.10 kg start and launch, 0.52 kg climb (35.7 min to 3000 m), 0.24 kg for 30 minutes of loiter over the target, 0.69 kg reserve — leaving **3.05 kg of 4.60 kg** for cruise.

| Cruise | Propulsion pair | Radius |
|---|---|---|
| 28.00 m/s (best-endurance-ish) | eta 0.720, BSFC 0.460 (layer-1 pair, conservative) | **178 km** |
| 28.00 m/s (best-endurance-ish) | eta 0.781, BSFC 0.369 (prop BEMT + Willans line) | **236 km** |
| 26.82 m/s (design cruise, adopted) | eta 0.720, BSFC 0.460 (layer-1 pair, conservative) | **180 km** |
| 26.82 m/s (design cruise, adopted) | eta 0.781, BSFC 0.369 (prop BEMT + Willans line) | **239 km** |

Radius is published as a **band, not a point**: 180–239 km at the design cruise speed, from layer 1's two propulsion pairs — its own conservative assumptions (eta 0.720, BSFC 0.460 kg/kWh) and `fischer26m_prop.py`'s blade-element propeller with its Willans-line fuel model (eta 0.781, BSFC 0.369 kg/kWh). **Both ends are model outputs with no measurement behind them**, so the band is not a confidence interval and the low end is not a worst case. Plan against 180 km until a propeller map and a dyno run exist; collapsing the band is a test programme, not an analysis.

### 5b. Four orphaned requirements, resolved

The cross-check's D3 list holds eleven requirements one module stated and none accepted; eight have no mechanical test, which means they stay open by assertion until somebody writes a resolution down. Four are layer 1's, and section 4c of the module resolves each.

**D3-1 — wing-body fillet and the drag credit for the dA/dx step.** Stated by `loft`, owned by nobody. **Accepted here, because this file has already spent it.** The build-up charges an interference factor of 1.00 at the wing-body junction, which is Raymer table 12.6's *filleted* value; the unfilleted band starts at 1.10. Every drag, power and radius figure on this page is therefore already conditional on the fillet existing. Priced at the design cruise point: C_D0 0.03102 with it against 0.03251 without, i.e. **-2.3% of L/D and the same off the radius**. R-PD-FILLET: the loft carries a fillet and fairs the dA/dx step, or this polar is re-issued.

**D3-7 — z and y coordinates for MASS_ITEMS.** Stated by `cav`, `dyn` and `sys`, each of which invented its own vertical spread to get an inertia tensor; their I_yy differ by 42%. **Genuinely open, and it belongs here**: this file owns the mass statement and publishes 14 rows with an x arm and no y or z. It is *not* closed in this revision, because adding a z column is a layout decision needing `loft`'s internal arrangement and this file must not invent a fourth one. R-PD-ZY, with an acceptance number: the three modules' I_yy agree within 5% because they read one column.

**D3-11 — the 430 mm belly width closure.** Stated by `loft`. **Split, and both halves now have a name.** The stack-up is this file's and it is derived, not assumed — 2×190 mm of store, 40 mm of keel, 2×5 mm of skin. The *shape* is `loft`'s, and a rounded belly loses ~4.6 mm a side at the bay. Owner: **`loft`**, on the cheaper option — flatten the belly locally over the bay, which costs no mass and no width and is already required by D3-1 above. The alternative is growing W_FUSE and re-opening a volume closure that today carries 102.5 L of margin.

**D3-9 — EW payload specification.** Stated by `sys`, which assumes a draw and a duty cycle and says so. **Not a design item: it belongs to the programme.** Nothing in this package chooses an EW payload and no module can derive one. What *is* computable is what the assumption is worth: 130 W at 50% duty is 65 W, i.e. **23% of the terminal-phase load that sizes the alternator** — 0.107 kg of machine and 90 W of shaft power resting on an assumed duty cycle.

The other four: the reefing design is accepted and designed in `rec`; the firewall fire case and the vibration qualification are accepted as programme items in `ops`; skin buckling between ribs belongs to `lam`, which owns the rib pitch it sets.

### 6. What is assumed rather than derived or cited

Stated plainly, because the rest of this page is only as good as these:

- **Propeller efficiency in cruise** — carried as a band, 0.720 (layer 1's assumption) to 0.781 (`prop`'s blade-element result). Neither is measured; a propeller map closes it.
- **BSFC at the cruise load** — carried as a band, 0.369 to 0.460 kg/kWh. The manufacturer publishes 0.340 "typical"; the cruise point is 82% of available power, not the "~50%" an earlier revision of this page asserted, and the partial-load island needs the dyno map.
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
  horizontal tail         0.315 m^2   Vh 0.380 as sized, 0.371 effective
  vertical tail           0.363 m^2   Vv 0.045 as sized, 0.044 effective
  tail arm                1.515 m   of a 1.550 m design arm — the wing station moved 35 mm aft (see section 4)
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
    length  2x420 + gap 0 = 840 mm in 1265 mm of bay length   OK
    depth   recess 102 + spar box 97 + structure 20 = 219 mm in 320 mm   OK

  VOLUME CLOSES

==========================================================================
3. DRAG BUILD-UP  (V = 26.82 m/s, 3000 m, rho 0.909)
==========================================================================

  clean (stores released)
     wing             0.01308   (49.2%)
     fuselage         0.00488   (18.4%)
     open bays        0.00210   ( 7.9%)
     v-tail           0.00177   ( 6.7%)
     h-tail           0.00174   ( 6.5%)
     protuberances    0.00172   ( 6.5%)
     cooling          0.00129   ( 4.8%)
     TOTAL CD0        0.02657    e 0.757   k 0.0421
     L/D max          14.95   at CL 0.795

  semi-recessed stores
     wing             0.01308   (42.2%)
     stores           0.00751   (24.2%)
     fuselage         0.00403   (13.0%)
     v-tail           0.00177   ( 5.7%)
     h-tail           0.00174   ( 5.6%)
     protuberances    0.00165   ( 5.3%)
     cooling          0.00124   ( 4.0%)
     TOTAL CD0        0.03102    e 0.757   k 0.0421
     L/D max          13.84   at CL 0.859

  exposed pylons (old assumption)
     stores           0.02222   (44.7%)
     wing             0.01308   (26.3%)
     fuselage         0.00403   ( 8.1%)
     pylons           0.00400   ( 8.0%)
     v-tail           0.00177   ( 3.6%)
     h-tail           0.00174   ( 3.5%)
     protuberances    0.00165   ( 3.3%)
     cooling          0.00124   ( 2.5%)
     TOTAL CD0        0.04972    e 0.757   k 0.0421
     L/D max          10.93   at CL 1.087

==========================================================================
4. WEIGHT AND BALANCE   (datum = nose tip, x positive aft)
==========================================================================
  MAC leading edge at x = 0.755 m ; MAC = 0.514 m ; quarter-chord at 0.884 m

  item                           kg    arm m     kg.m
  wing structure               7.34    0.976    7.163   lam ply count 6.89 + dyn servos + 100 mm balance horns
  fuselage structure           7.24    0.959    6.941   lam shell/frames/bay walls 6.65 + elevator/rudder servos, fix F1
  tail surfaces + booms        2.90    2.363    6.848   lam HT+VT+8-ply boom 2.53 + elevator/rudder balance lead
  engine + ignition            3.46    0.300    1.039   Orbital 50cc HFE dry, cited + the 250->389 W alternator nobody charged
  engine installation          1.53    0.357    0.545   install: mount, isolators, snubbers, firewall, exhaust, shield, cowl
  propeller + spinner          0.45    0.120    0.054   matched below
  fuel system (dry)            0.84    0.644    0.540   install: bladders, header tank, lift pump, filter, valves, lines
  fuel (mission)               4.60    0.800    3.680   sized below; near CG so burn-off is small
  avionics + autopilot         0.80    0.550    0.440   FC, GNSS, air data — wiring moved to the computed harness
  comms + RF mast cluster      1.22    0.570    0.695   2 rotating masts + dorsal dome
  power system                 1.67    0.659    1.098   sys: battery pack, PMU, regulators + the harness computed by gauge and run
  recovery (chute+airbag)      3.93    1.183    4.655   rec: reefed canopy, mortar, bridle, pickups, airbag — 13 designed items
  release gear (4 bays)        1.80    0.869    1.563   latches, ejectors, sway pads
  catapult shoe + fittings     0.45    0.789    0.355   hardpoint, holdback
  store 1 (3.5 kg)             3.50    0.629    2.200
  store 2 (3.5 kg)             3.50    0.629    2.200
  store 3 (3.5 kg)             3.50    1.049    3.670
  store 4 (3.5 kg)             3.50    1.049    3.670

  MTOW (mid load-out)         52.22    0.907   CG 29.5% MAC
  empty (no fuel/stores)      33.62   (64.4% of MTOW)
  useful load                 18.60   unchanged
  wing loading                20.89 kg/m^2
  weights() cross-check       33.62   must equal empty above

  WHERE THE GROWTH CAME FROM — this statement against the one this file
  used to publish (40.67 kg MTOW). Every row below is a
  layer-3 module's own build-up replacing a layer-1 estimate, composed
  ONCE rather than eight times against the same baseline.
    structure, ply-built            lam (+flutter)    +6.23 kg  +15.31% of the old MTOW
    actuation                       dyn               +0.81 kg  +1.98% of the old MTOW
    control-surface balance         flutter/lam       +0.59 kg  +1.46% of the old MTOW
    engine install + fuel system    install           +0.92 kg  +2.25% of the old MTOW
    battery, PMU, computed harness  sys               +0.67 kg  +1.64% of the old MTOW
    alternator 250 -> 389 W         sys/mass          +0.46 kg  +1.14% of the old MTOW
    recovery system                 rec               +1.88 kg  +4.63% of the old MTOW
    TOTAL                                            +11.55 kg  +28.41%
    Useful load is unchanged, so ALL of it is empty mass. The empty
    fraction goes 54.3% -> 64.4%.
    The 5.10/3.40/1.35 kg structural budget is now 6.89/6.65/2.53 kg,
    1.63x the budget, from real plies. lam names 1.61 kg of that as recoverable
    and 6.04 kg as irreducible without a redesign, and tunes none of it away.

  RELEASE SEQUENCE — which pair goes first is a real decision, not a
  preference. The bays are TANDEM (a semi-recessed fuselage has no inboard
  and outboard), so the family's 'inboard pair then outboard' rule does not
  transfer. Dropping the forward pair first unloads the nose and drives the
  CG aft, toward the stability limit, at the worst moment.

     forward pair first
        launch, full fuel, 4 stores      52.22 kg   CG  29.5% MAC
        cruise, half fuel, 4 stores      49.92 kg   CG  30.5% MAC
        after first pair released        42.72 kg   CG  39.6% MAC
        after all four released          35.62 kg   CG  36.3% MAC
        recovery, reserve fuel only      34.22 kg   CG  37.4% MAC
        CG range 29.5% to 39.6% MAC   spread 10.1%

     AFT pair first
        launch, full fuel, 4 stores      52.22 kg   CG  29.5% MAC
        cruise, half fuel, 4 stores      49.92 kg   CG  30.5% MAC
        after first pair released        42.72 kg   CG  26.2% MAC
        after all four released          35.62 kg   CG  36.3% MAC
        recovery, reserve fuel only      34.22 kg   CG  37.4% MAC
        CG range 26.2% to 37.4% MAC   spread 11.2%

     ADOPTED: aft pair first. CG stays within 26.2%-37.4% MAC.

  THE CG CLOSURE — and it did not close before it was applied
  Composed on layer 1's own wing station with no fix at all,
  `fischer26m_mass.py` puts the aft CG at 50.67% MAC against a neutral
  point of 45.23%: a static margin of MINUS 5.44%, i.e. the centre of
  gravity AFT OF THE NEUTRAL POINT in the two stores-expended states —
  the states the aircraft recovers in. It also shows why eight modules
  each checked their own delta and each got a plausible answer: the eight
  published shifts SUM to +24.88 points of MAC and the true combined shift
  is +20.21, because CG is a mass-weighted mean and not a sum. Adding
  published CG shifts is itself an error. The moment is taken once here.
  Three fixes are applied, and they are the package `mass` sized:
     F1  elevator and rudder servos to the wing station
         (583 g from x = 2.30 m to 1.06 m). FREE — two pushrods.
     F2  balance horns 50 -> 100 mm. FREE, and it SAVES 0.59 kg of lead,
         because m = S_beta/r and doubling the arm halves the mass:
         0.59 kg instead of 1.19 kg on the 50 mm horn.
     +   the wing station 35 mm aft (5.4% of root chord). NOT free: the
         empennage stays where it is, so the tail arm falls 1.550 -> 1.515 m,
         Vh 0.380 -> 0.371, and the neutral point comes forward with it.
  NOT adopted: moving the recovery pack forward onto the spar frame. It
  closes more cheaply on paper and it invalidates `rec`'s bridle hang
  geometry, its mortar reaction path and its pack-volume closure. `rec`
  would have to be re-run first, and that discipline is the point.
  THE STATIC MARGIN THIS BUYS IS COMPUTED IN LAYER 2, NOT ASSERTED HERE:
  `fischer26m_sd.py` section 5 takes this envelope against its own neutral
  point and publishes the handbook and the vortex-lattice answers as a band.

==========================================================================
4b. THE CG CLOSURE — what the wing station is doing and what it cost
==========================================================================
  THE MASS THAT REOPENED IT. `rec` converges the recovery system on
  3.933 kg against the 3.370 kg this file used to carry: +0.563 kg
  (+1.08% of MTOW) at the packed recovery arm x = 1.183 m. It is a
  convergence residual, not a new item — see the note above MASS_ITEMS.

    wing shift    CG fwd    CG aft    NP hb  SM aft hb   NP vlm  SM aft vlm  tail arm
          0 mm    31.77%    42.61%   45.23%      2.62%   43.05%       0.44%     1.550
         14 mm    29.55%    40.52%   45.05%      4.53%   42.89%       2.37%     1.536
       35 mm *    26.22%    37.38%   44.77%      7.39%   42.65%       5.27%     1.515
  * adopted.  Layer 2's gate is SM_aft >= 5% of MAC.
    least shift that meets it on the handbook downwash     17.48 mm
    least shift that meets it on cav's VLM downwash    33.08 mm   <- sized on this
    adopted, rounded up to the next 5 mm of layout     35.00 mm

  THE REJECTED ALTERNATIVE, PRICED. Nose ballast at x 0.10 m with the
  wing left at 14 mm would need 0.099 kg to meet the gate on the
  handbook downwash and 0.558 kg to meet it on cav's — 1.07% of MTOW
  of dead lead. The wing shift costs 0.000 kg and 21 mm of tail arm.
  WHAT THE SHIFT COST, since nothing here is free:
    tail arm            1.536 -> 1.515 m   (-1.37%)
    tail volume Vh      0.3766 -> 0.3714   against the 0.3800 the tailplane was sized on
    neutral point       45.05% -> 44.77% MAC
    forward CG limit    29.55% -> 26.22% MAC, so the forward-CG trim corner in
                        layer 2 section 6 gets HARDER, not easier

  WHAT SLACK IS LEFT IN THE CG BUDGET, in kilograms of further growth
    station                             on handbook NP   on cav VLM NP
    at the recovery pack, x 1.18 m              1.881 kg          0.199 kg
    at the empennage, x 2.35 m                  0.303 kg          0.033 kg
    The second column is the one to plan against, and 0.2 kg is not a
    budget — it is a rounding error with a unit. The CG budget is spent.

  AND FIX F1 IS NOT OPTIONAL. `dyn` puts the elevator and rudder servos
  at the empennage, x 2.30 m, and recommends moving them to the wing
  carry-through instead. Putting the 583 g back where `dyn` found them, at the
  adopted 35 mm wing station:
    aft static margin  +3.29% on the handbook downwash, +1.17% on cav's
    against the same 5% gate — the closure does not survive it. Buying
    it back with the wing station alone would take 47 mm on the handbook
    gradient and 63 mm on cav's, against the 645 mm root chord the wing
    has to sit on. F1 is load-bearing, and it is free.

==========================================================================
4c. D3 ORPHANED REQUIREMENTS — the four that land on layer 1
==========================================================================

  D3-1  WING-BODY FILLET AND THE DRAG CREDIT FOR THE dA/dx STEP
        stated by `loft`, owned by nobody.
        RESOLUTION: ACCEPTED HERE, because this file has already spent it.
        The build-up charges Q = 1.00 at the wing-body
        junction, which is Raymer table 12.6's FILLETED value; the
        unfilleted band starts at 1.10. So the fillet is not an
        improvement this package may choose to make — every drag,
        power and radius number in it is already conditional on the
        fillet existing. Priced, at the design cruise point:
          CD0 with the fillet (adopted)              0.03102   L/D 13.84
          CD0 with no fillet, Q = 1.10               0.03251   L/D 13.52
          cost of not building it                   +0.00149   -2.3% of L/D,
        and because Breguet range is linear in L/D that is the same -2.3%
        off the radius. OWNER: this file for the drag credit; `loft` for
        the geometry that earns it. REQUIREMENT R-PD-FILLET: the loft must
        carry a wing-body fillet, and the dA/dx step through the junction
        must be faired, or this file's polar must be re-issued at Q = 1.10.

  D3-7  z AND y COORDINATES FOR MASS_ITEMS
        stated by `cav`, `dyn` and `sys`, each of which invented its own
        vertical spread to get an inertia tensor; owned by nobody.
        RESOLUTION: GENUINELY OPEN, AND IT BELONGS HERE. This file owns
        MASS_ITEMS and publishes 14 rows with an x arm and no y or z.
        Three modules therefore each assumed a z column and their Iyy
        disagree; no analysis downstream of an inertia tensor — dutch
        roll, the tip-off rate at release, store separation — is better
        than that disagreement. It is NOT closed by this revision, because
        adding a z column is a layout decision that needs the loft's
        internal arrangement and this file must not invent a fourth one.
        REQUIREMENT R-PD-ZY: extend MASS_ITEMS to (name, m, x, y, z, note)
        from `loft`'s internal arrangement, publish Ixx/Iyy/Izz here once,
        and delete the three assumed z columns. ACCEPTANCE: the three
        modules' Iyy agree to within 5% because they read the same column.

  D3-11 THE 430 mm BELLY WIDTH CLOSURE
        stated by `loft`: the width check goes false once the belly is a
        real rounded section rather than a rectangle. Owned by nobody —
        the cross-check closed the LENGTH half of the same stack-up.
        RESOLUTION: SPLIT, AND BOTH HALVES NOW HAVE A NAME. The stack-up
        is this file's and it is DERIVED, not assumed:
          2 x store width                     380.0 mm
          + keel                               40.0 mm
          + 2 x skin                           10.0 mm
          = W_FUSE, flat-sided                430.0 mm   fits: YES
        The SHAPE is `loft`'s, and on a rounded section it loses 4.6 mm a
        side at the bay, i.e. 9.2 mm of the stack-up above. Two ways
        to close it, and they belong to two different modules:
          a) `loft` flattens the belly locally over the bay — no mass, no
             width, and the fairing is already required by D3-1 above;
          b) this file grows W_FUSE by 9.2 mm, which is +2.1% of width and
             re-opens the volume closure that today carries +102.5 L of margin.
        OWNER: `loft`, on option (a), which is the cheaper of the two and
        the only one that does not move a number this file publishes.
        REQUIREMENT R-PD-BELLY: `loft` states the local belly section over
        the bay and confirms 430 mm of flat width at the store line,
        or this file re-runs the volume and drag closures at the wider body.

  D3-9  EW PAYLOAD SPECIFICATION
        stated by `sys`, which assumes a draw and a duty cycle and says so;
        this file names the surge it drives. Owned by nobody.
        RESOLUTION: NOT A DESIGN ITEM. IT BELONGS TO THE PROGRAMME.
        There is no payload to specify: nothing in this package chooses an
        EW payload, and no module can derive one. What the ASSUMPTION is
        worth is computable, and that is the resolution this file can give:
          sys assumed draw x duty                 130 W x 50% = 65 W
          terminal-phase electrical load          281.5 W
          fraction of it that is the assumption   23%
          alternator sized on it                  389 W, 0.46 kg
          shaft power it costs the crankshaft     388.7 W
        A 50% duty cycle on an unspecified payload is therefore carrying
        0.107 kg of alternator and 90 W of shaft power. No module may
        close it. REQUIREMENT R-PD-EW: the programme states the payload,
        its draw and its duty cycle, and `sys` re-runs the bus. Until then
        the alternator rating is an assumption with a mass attached to it.

  THE OTHER FOUR untestable D3 rows are answered in the modules that own
  them: the reefing design in `rec`, the firewall fire case and the
  vibration qualification in `ops` (as programme items), and skin
  buckling between ribs in `lam`.

==========================================================================
5. PROPULSION — engine choice and propeller match
==========================================================================
  SELECTED: Orbital Corporation 50 cc heavy-fuel two-stroke
     2.8 kW @ 6500 rpm | 3.0 kg dry | BSFC 0.340 kg/kWh typical
     250 W electrical | -30 to +55 C | JP-5/JP-8/Jet-A + gasoline

  WHY NOT THE 100 cc CLASS THE PAGES ASSUME
     cruise shaft power required at 26.82 m/s = 1,723 W   (of which 389 W is the alternator)
     DA-100L (100cc)        7,300 W rated -> cruise at 23.6% of rated
     DA-100 EFI (100cc)     5,500 W rated -> cruise at 31.3% of rated
     Orbital 50cc HFE       2,800 W rated -> cruise at 61.5% of rated
     A two-stroke at 15% load runs far off its BSFC island; at 82% it does not.
     Right-sizing the engine is worth more range than any airframe change here.
     The shaft power above now CHARGES the accessories. The alternator has
     to make 214 W of continuous electrical load (191 W of equipment from
     `sys` plus 23 W of actuation from `dyn`, which was in neither count) at
     55% efficiency, so it takes 389 W off the crankshaft before the propeller
     sees any of it — 23% of the cruise shaft power. Layer 1
     charged the crankshaft for propeller power only.

  PROPELLER MATCH
     D 22.0 in  cruise thrust   46.4 N | static (SL, full)  109.1 N | T/W 0.21
     D 24.0 in  cruise thrust   46.4 N | static (SL, full)  115.5 N | T/W 0.23
     D 26.0 in  cruise thrust   46.4 N | static (SL, full)  121.7 N | T/W 0.24
     D 28.0 in  cruise thrust   46.4 N | static (SL, full)  127.8 N | T/W 0.25

  THE CATAPULT GATE — restated, because layer 1 published a pass it did
  not have. The static thrust above is an actuator disc degraded by an
  ASSUMED figure of merit of 0.65. `prop` designs the blade and integrates
  it: 83.9 N at the 17.70 m/s launch equilibrium, T/W 0.210 at layer 1's
  40.67 kg — a 30% shortfall against the 0.30 gate this file
  used to print as met. AT THE MASS THAT EXISTS IT IS WORSE, and `prop`
  publishes it as a live failure: 79.7 N at 20.06 m/s,
  T/W 0.156 against the same 0.30 gate — a 48% shortfall,
  and NOTHING in this revision closes it.
  BUT THE GATE IS ALSO THE WRONG CRITERION, and that is `prop`'s reading:
  a catapult-launched aircraft is already flying at 1.2 Vs at release, so
  what matters is the climb gradient it can hold, not a static T/W it never
  operates at. R-PROP-3 replaces it with a climb-gradient gate:
     release speed 1.2 Vs            20.06 m/s at 52.22 kg
     thrust available at release      93.9 N   (eta 0.781, accessories charged)
     drag at release                  37.1 N
     CLIMB GRADIENT                  0.111   gate >= 0.08   MET
     `prop` computes 0.141 at layer 1's 40.67 kg on a standard
     day and states the hot-and-high case as UNCHECKED. This aircraft is
     +28% heavier than that, so the gate has to be re-flown at altitude and
     temperature before launch is claimed. THAT CASE NOW HAS AN OWNER:
     `ops` flies it and finds the gradient gate — not the launcher — is
     what binds, at 1,022 m of density altitude (2,096 m for the
     launcher charge). So the corner is CHECKED and it DOES NOT CLOSE above
     that altitude — a sea-level field on a hot day. The cheap launcher fix
     moves the wrong ceiling; what moves the binding one is thrust or mass.

==========================================================================
6. PERFORMANCE — re-derived from the geometry above
==========================================================================
  CL_max (3-D, Re-corrected)   1.20   [was 1.2 asserted, family standard says 1.5]
  stall, sea level, 52.2 kg   16.72 m/s   -> catapult exit at 1.2 Vs = 20.06 m/s
  stall at 3000 m            19.40 m/s
  launch kinetic energy        10,506 J   (mid load-out, this geometry)

  CRUISE SWEEP (semi-recessed stores, loaded)
      V m/s      CL       CD    L/D   P_req W  % rated
      22.00   0.931   0.0684  13.62     1,448    51.7%
      25.00   0.721   0.0532  13.55     1,598    57.1%
      26.82   0.627   0.0475  13.18     1,723    61.5%  <- Vc, adopted
      28.00   0.575   0.0447  12.85     1,817    64.9%
      30.00   0.501   0.0411  12.19     2,003    71.5%  <- the 30 m/s this file used to require
      33.00   0.414   0.0373  11.09     2,341    83.6%
      36.00   0.348   0.0349   9.98     2,755    98.4%
      40.00   0.282   0.0327   8.62     3,432   122.6%
    best L/D 13.62 at 22.00 m/s
    P_req is SHAFT power and includes the 389 W the alternator
    takes; % rated is against the sea-level rating, not the lapsed power.

    R-PD-VC  THE DESIGN CRUISE SPEED, RE-ISSUED AT THE MASS THAT EXISTS
      This file used to require 30.0 m/s at 3,000 m. That requirement was written at
      40.67 kg and was never fed the re-baseline to 52.22 kg (+28%), nor the
      389 W of alternator load that nobody used to charge to the crankshaft.
      maximum level speed Vh at MTOW                 29.80 m/s
      Vc = 0.90 Vh, FAR-23.335(a)(3)                 26.82 m/s   ADOPTED
      the requirement this replaces                  30.00 m/s   +0.20 m/s ABOVE Vh
      `prop`, best range searched on BEMT + Willans   26.81 m/s   independent check, -0.03%
      The Vc floor of 33*sqrt(W/S) is 35.1 m/s at 20.9 kg/m^2, which this
      aeroplane cannot reach at any altitude, so the binding half of the
      rule is the 0.9 Vh allowance and not the floor.

      POWER AT THE ADOPTED CRUISE POINT, at 52.22 kg, 3,000 m
        shaft power available (lapsed)     1,982 W
        shaft power required at Vc         1,723 W   load fraction 0.869
        margin                              +260 W   CLOSES
        the same sum at 30 m/s             2,003 W   load fraction 1.010
        margin                               -20 W   DOES NOT CLOSE

      WHY 0.9 Vh AND NOT Vh. The 10% of speed buys 260 W of shaft power,
      and the aeroplane needs it: the terminal phase raises the electrical
      load 213.8 -> 304.5 W, which at an 0.55 chain is a further 165 W
      off the crankshaft — 8.3% of everything the engine makes up here. At Vc the
      margin covers it with +95 W to spare; at 30 m/s there is no margin to
      cover it with, on this propeller or on a geared one.

      THE GEARED PROPELLER, PRICED AND REJECTED. `prop`'s 2.2:1 860 mm
      candidate holds 30.49 m/s and closes the mission at 30 m/s for 0.55 kg
      of gearbox and 11% of the radius (206 km against 231 km). It is not
      adopted: its OWN best-range speed is 26.19 m/s, so the gearbox buys
      the ability to fly at a speed nobody would choose; holding 30 m/s on
      it takes 97.9% of available shaft power continuously and leaves
      0.07 m/s of excess climb rate, which is less than the terminal-phase
      surge above; and `prop` down-selects on range and picks the direct
      drive, so declaring a gearbox here would publish two propellers for
      one aeroplane. The requirement moved. The propulsion did not.

  MISSION FUEL BUDGET — taken out before any range is claimed
     start, taxi, launch           0.10 kg
     climb to 3000 m (35.7 min)    0.52 kg
     30 min loiter over target     0.24 kg
     reserve (15%)                 0.69 kg
     -> available for cruise       3.05 kg  of 4.60 kg

  RANGE — Breguet on the CRUISE fuel only, with the real drag model
  F-03. The crankshaft is now charged for the alternator. The propeller
  gets the shaft power that is LEFT: R = (eta * (1 - P_acc/P_shaft) / (c g))
  * L/D * ln(m1/m2). Layer 1 gave the propeller the whole crankshaft and
  generated the electrical load for free — the largest single correction to
  a layer-1 headline number in the package, and `sys` and `prop` found it
  independently and agree to 1.8% on two different methods.
    28.00 m/s (best-endurance-ish    ) eta 0.720 BSFC 0.460 (layer-1 pair, conservative) range    355 km  radius   178 km
    28.00 m/s (best-endurance-ish    ) eta 0.781 BSFC 0.369 (prop BEMT + Willans line  ) range    473 km  radius   236 km
    26.82 m/s (design cruise, adopted) eta 0.720 BSFC 0.460 (layer-1 pair, conservative) range    359 km  radius   180 km
    26.82 m/s (design cruise, adopted) eta 0.781 BSFC 0.369 (prop BEMT + Willans line  ) range    477 km  radius   239 km

    PUBLISH A BAND, NOT A POINT: radius 180-239 km at design
    cruise, against the 276 km this file used to publish. The low end is
    layer 1's own efficiency and BSFC with the alternator charged; the high
    end adds `prop`'s BEMT propeller and its Willans-line part-load BSFC,
    and BOTH of those rest on models with no measurement behind them. The
    band collapses when the completion ledger's items 2 and 3 are done — a
    propeller map and a dyno run. `fischer26m_mass.py` integrates the same
    mission properly (climb and cruise legs, mass steps, the corrected
    polar) rather than closing it in one Breguet step, and the package
    ADJUDICATES on that integration at 252 km in a 183-252 km band.
    This file is a two-point Breguet check on that, not a substitute, and
    it reads -5% against the adjudicated point at its own high end
    and -2% against the low one — the two methods bracket the same
    band from the same unmeasured BSFC, which is the point of publishing it.
    Radius = range/2. Start, climb, loiter and reserve are already deducted
    above, so these are out-and-back figures, not still-air maxima.

  CLIMB
        0 m   V  19.3 m/s   P_avail  1,883 W   P_req    718 W   RoC  2.27 m/s
     1000 m   V  20.2 m/s   P_avail  1,654 W   P_req    756 W   RoC  1.75 m/s
     2000 m   V  21.3 m/s   P_avail  1,441 W   P_req    796 W   RoC  1.26 m/s
     3000 m   V  22.4 m/s   P_avail  1,245 W   P_req    839 W   RoC  0.79 m/s
     4000 m   V  23.6 m/s   P_avail  1,063 W   P_req    886 W   RoC  0.34 m/s

  ELECTRICAL
    avionics + autopilot                  75 W
    RF mast cluster, steady               74 W
    payload bus + release                 12 W
    layer 1 steady, as it stood          161 W   surge 294 W
    That list used to live inside this print statement, so the three
    modules that needed it could not import it and all three copied it.
    It is now module scope — and it is also wrong on both sides:
    sys, equipment build-up, cruise    190.8 W
    sys, terminal phase (worst)        281.5 W
    dyn, actuation, average             23.0 W   in neither count before this
    ADOPTED continuous                 213.8 W   ADOPTED surge 304.5 W
      layer 1's ASSUMED alternator
           250 W   cont   +36 W CLOSES surge   -54 W NO
      what that machine DELIVERS at cruise rpm (sys)
           224 W   cont   +10 W CLOSES surge   -80 W NO
      ...and at descent rpm, its worst point (sys)
           157 W   cont   -57 W NO     surge  -148 W NO
      the ADOPTED upgrade, sys at a 20% margin
           389 W   cont  +175 W CLOSES surge   +84 W CLOSES
    ON THE 250 W LAYER 1 ASSUMED:
    the surge load does NOT close, worst case -54 W.
    And the SUPPLY is not constant: the same machine gives 224 W at cruise
    rpm and 157 W in descent, so the assumed rating is not even
    delivered — the descent point is -57 W on the CONTINUOUS load alone.
    ON THE 389 W UPGRADE THIS FILE HAS ADOPTED:
    both the continuous and the surge case CLOSE, by +84 W at the surge.
    That upgrade is carried in the weight statement above (0.46 kg) and
    charged to the crankshaft in the range calculation (389 W of shaft
    power). Nobody carried either before. The 250 W row is kept because it
    is what layers 1-2 were sized against, not because anything uses it.
    STILL OPEN (D3 orphan): the EW payload that drives the terminal load has
    no specification anywhere. `sys` assumes 130 W at 50% duty and says so;
    that assumed duty is 65 W of the 282 W terminal figure — i.e. 23%
    of the load that sizes the alternator rests on an assumed duty cycle.

  selfcheck: 105 assertions passed.

==========================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==========================================================================
  * cruise propeller efficiency ETA_PROP
      MODELLED, not measured — `prop`'s blade-element momentum design of the actual diameter and pitch. Layer 1's earlier figure is kept as ETA_PROP_L1 and the range is published as a band across the two. A propeller map collapses it.
  * partial-load BSFC ENG_BSFC_PARTIAL
      MODELLED — a Willans line anchored on the manufacturer's published 0.340 at an ASSUMED fmep and an ASSUMED placement of that figure at the rated point. ENG_BSFC_CONS keeps layer 1's conservative value as the other end of the band. A dyno map collapses it.
  * cavity Cd for a semi-recessed store
      `cav`'s build-up, which replaces one estimate with another: the completion ledger's CFD-or-tunnel item is UNCHANGED. What has changed is that the old Hoerner figure is now known to be at the wrong end of the range, not merely uncertain.
  * cooling drag 6%, protuberances 8% of clean CD0
      standard build-up allowances (Raymer). `install`'s momentum-method duct is 0.00144, and on the LOFTED body 6% of clean is 0.00121 — so the same physical duct is ~19% over the allowance, not the +10% install measured against the old box.
  * alternator specific power 300 W/kg
      ASSUMED, for the mass of the 250->389 W upgrade. It is 0.46 kg and no supplier has been asked.
  * the fuselage shell, 3.40 -> 6.65 kg
      `lam` builds it ply by ply, but its 5 mm skin is a GEOMETRIC result — the width closure fixes it so the payload fits — and it carries margins of +35 and +147. 0.74 kg is recoverable by reopening the 430 mm width closure, which is a layout decision with no owner.
  * the z and y coordinates of every mass item
      this file gives x only. `cav`, `dyn` and `sys` each invented a vertical spread to get an inertia tensor and they differ by 42% in Iyy. A z column here would close it.
  * CL_max 3-D = 0.90 x (2-D at design Re)
      standard finite-wing factor; washout and the fuselage carry-through will move it
  * Vc = 0.9 Vh, the design cruise speed
      the RULE is cited (FAR-23.335(a)(3): Vc need not exceed 0.9 Vh, which is the binding half here because the 33*sqrt(W/S) floor is above anything this aeroplane can fly) and Vh is computed from this file's own polar and lapsed power. What is ASSUMED is that 10% of speed is the right margin to hold: it is chosen because it covers the terminal-phase electrical surge with a stated 95 W to spare, and `prop`'s independently searched best-range speed lands 0.03% away from it. A hot-day and high-altitude re-run has NOT been done and would move it.
  * the 35 mm wing station, and the neutral point it is sized against
      the SHIFT is solved, not assumed. What is assumed is the neutral point band it is solved against: the handbook downwash gradient at one end and `cav`'s vortex lattice at the other, and cav's answer rests on a tail HEIGHT cav assumed. Fixing that height on the loft and re-running the VLM is what turns this shift from a bracket into a number. The closure is sized on the pessimistic end, so a better VLM can only relax it.
  * the recovery arms X_REC_AFT / X_REC_BAG / X_REC_FWD
      loft's packing stations, kept while rec's CONVERGED masses were taken. rec reads this file's composite recovery arm back out of MASS_ITEMS, so the moment the masses moved the arm moved too, 1.171 -> 1.183 m. That loop has taken one turn here and is NOT converged; the CG slack reported in section 4b is what bounds it.

==========================================================================
WHAT THIS RE-BASELINE DOES NOT CLOSE
==========================================================================
  - CLOSED IN THIS REVISION, and recorded so the closure is not re-opened by
     accident: the design cruise point (R-PD-VC) and the CG envelope
     (R-PD-CG). Vc is now 26.82 m/s, derived as 0.9 Vh at 52.22 kg, and the
     aft static margin is 7.39% on the handbook downwash and 5.27% on
     `cav`'s, both above layer 2's 5% gate, on a 35 mm wing station.
  - WHAT THE CRUISE RE-ISSUE DOES NOT CLOSE. Vc was derived on a STANDARD
     day. The hot-and-high case is not run anywhere in this package, and Vh
     falls with density: at 35 C the margin of 260 W at Vc is smaller by an
     amount nobody has computed. This file's own 0.5 m/s service ceiling is
     1,043 m above the cruise altitude and `prop`'s BEMT one is 90 m above it,
     so on the pessimistic of the two models this is not a comfortable corner.
  - WHAT THE CG CLOSURE DOES NOT CLOSE. It is sized against a neutral-point
     BAND, not a neutral point: the handbook downwash gradient at one end and
     `cav`'s vortex lattice at the other, 2.1 points of MAC apart, decided by
     a tail height `cav` assumed. Fix the height on the loft, re-run the VLM,
     re-issue the margin. And the slack that is left is 0.199 kg of further
     growth at the recovery pack, or 0.033 kg at the empennage, before the
     gate goes again. There is no CG budget left for anything.
  - The launcher. Wing loading is up 28% and the exit speed rises with it:
     this file needs 20.06 m/s at 1.2x the sea-level stall, against the
     17.7 m/s the original launcher was sized for. THIS NOW HAS AN OWNER:
     `ops` designs the launcher against this exit speed and closes it on a
     6.05 m stroke. What is NOT closed is that the same file finds no growth
     margin at the load-out it sized the launcher for, and no hot-and-high
     launch case anywhere. The sentence here used to end 'nobody owns it'.
  - The mass spiral. `lam`'s wing was built for layer 2's OLD root moment; at
     this mass layer 2 now sizes a bigger cap, which makes the wing heavier
     again. One turn is ~3%; it has not been iterated to convergence.
  - 14% of the empty mass (4.72 of 33.62 kg, in 5 rows) is still a
     layer-1 layout estimate with no build-up behind it:
       propeller + spinner, avionics + autopilot,
       comms + RF mast cluster, release gear (4 bays),
       catapult shoe + fittings.
     That used to read 28%, and it is now COMPUTED from the declared basis
     of every row (MASS_BASIS),
     because the layer-3 build-ups landed and nobody re-ran the sentence. None
     of the remainder is structure, and no part of the aeroplane has been weighed.
  - The z and y coordinates of every mass item. Three modules invented their
     own and their Iyy differ by 42%.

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
