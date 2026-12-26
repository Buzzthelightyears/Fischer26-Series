<a id="fischer26m-prop"></a>
<!-- page: /chapters/fischer26m-propeller-fuel-map.html | slug: fischer26m-propeller-fuel-map -->

```yaml
id: "F.M-PR"
title: Fischer 26-M — Propeller Map and Partial-Load Fuel Map
cluster: FISCHER26
source: /chapters/fischer26m-propeller-fuel-map.html
depends_on: ["F.M-PD", "F.M-SD", "F.M"]
related: ["F.BM", "F.B", "F.1"]
influences: ["F.M-PD"]
status: reference
trl: 2
```

## Fischer 26-M — Propeller Map and Partial-Load Fuel Map

*Source page:* `/chapters/fischer26m-propeller-fuel-map.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-PR

*Summary:* A blade-element momentum propeller designed, mapped and matched to the engine; a Willans-line partial-load fuel model; and the mission recomputed on both, at the re-baselined mass and with the alternator charged. Closes the two items the completion status named as the largest uncertainties in the design. Its own headline finding — that the design cruise speed no longer existed at the re-baselined mass — is now **closed**, because layer 1 derives that speed rather than publishing one; the launch thrust gate is **not**, and is published as a live failure. Computed by `fischer26m_prop.py`; this page is generated from it.

> **KEY TAKEAWAY:** **The design cruise speed CLOSES, and it was this module's headline failure.** At the re-baselined MTOW of 52.22 kg, with the alternator's 389 W charged to the crankshaft, the maximum level speed at 3,000 m is **29.51 m/s** against a design cruise of 26.82 m/s, which is held on **92.6%** of the throttle range — +7.4% in hand. It stays available up to 61.97 kg (+9.74 kg of growth) and up to 3,896 m (+896 m above the cruise altitude). **Nothing in the propulsion moved to achieve that**: layer 1 stopped publishing a cruise speed and started deriving it as 0.90 V_h, and this module's independently searched best-range speed of 26.82 m/s lands 0.00% away from it. This page previously reported no radius at all at the design speed; the altitude row it quoted was also an artefact of a search bracket that could not return an answer above the cruise altitude, and that is fixed.
>
> **The mission closes** at that speed — radius **229 km**, 4.74 h of cruise and 6.06 h aloft. **The binding margin is now the ceiling, not the speed.** Climb at MTOW is **1.68 m/s** at sea level and **0.53 m/s** at the cruise altitude, giving a service ceiling of 3,090 m — **90 m** above the altitude the mission is flown at, on a standard day, which is a coincidence rather than a margin, and no hot-and-high case is run anywhere in this package.
>
> The propulsion assumptions themselves came out well: propeller efficiency at the cruise point is **0.760** against layer 1's flat 0.72 (+6%) and partial-load BSFC is **0.361 kg/kWh** against its conservative 0.46 (-21%). Both add radius. What removes it is the 213.8 W of continuous electrical load — 389 W of shaft power, 20% of everything the engine can make at 3,000 m — worth **-30% of the radius on its own**, and the 11.55 kg of mass the aircraft has gained since the 40.67 kg baseline the 276 km was published at. Layer 1's **catapult gate of T/W ≥ 0.30 still does not close on any propeller in the trade**; the best is 0.165, and the adopted one gives 0.156.

### 1. What the propeller has to do, and what it is

The duty cycle is read off the aircraft, not chosen: layer 1's drag polar and layer 2's mass give **38.9 N** of thrust at 27 m/s and 3,000 m (1,042 W of thrust power, L/D 13.18), against an engine lapsing to 1,982 W at that altitude and an accessory load of 389 W.

The blade is designed by the **Betz minimum-induced-loss condition** in the Adkins & Liebeck formulation, then converted to the **constant geometric pitch** a moulded blade actually has, and the twist error that conversion costs is reported rather than hidden. The design section lift coefficient is chosen by sweep, not assumed: 0.70.

| | Adopted |
|---|---|
| Drive | direct |
| Diameter | 610 mm (24.0 in) |
| Blades | 2 |
| Geometric pitch | 412 mm (16.2 in), P/D 0.675 |
| Pitch offset from the Betz design | -3.93° |
| Activity factor per blade | 48.3 |
| Disc solidity | 0.0520 |
| Nomenclature | a 24 × 16 propeller |

The fixed pitch is a **solve, not a preference**: it is set so that at wide-open throttle at layer 2's V_Cmax of 33 m/s at cruise altitude the engine turns exactly its rated 6,500 rpm. Finer and it overspeeds in level flight; coarser and it can never reach rated power, losing both top speed and climb.

### 2. Direct drive against a reduction — decided on range, not on efficiency

A belt reduction is unambiguously the more *efficient* propeller: bigger disc, lower tip speed, better advance ratio.

| Drive | D (m) | η installed | Tip speed | Fuel | Screen range | Holds 27 m/s? |
|---|---|---|---|---|---|
|---|---|---|---|---|---|---|
| **direct (adopted)** | 0.61 | **0.7597** | 190 m/s | 4.60 kg | **698 km** | **no** (0.93 throttle) |
| 2.2:1 belt | 0.86 | 0.8093 | 118 m/s | 4.05 kg | 645 km | yes (0.90 throttle) |

The "screen range" column is specific range times fuel at the **design** cruise speed, computed for every candidate at one condition so the ranking is like for like. At 52.22 kg that condition is outside the power envelope for the direct-drive candidates, so those figures rank propellers — they are not missions. Section 5 flies the winner at a speed it can hold.

Efficiency alone is the wrong score. At a fixed MTOW set by the catapult, the 0.55 kg the drive costs comes out of the fuel one for one, and 3% of the shaft power goes into the belt. The reduction wins **+6.5%** on efficiency and loses **7.6%** on range.

It wins decisively on one thing: tip speed falls from 190 to 118 m/s, a 38% reduction, which on the customary fifth-power scaling for loading noise is of order **10 dB**. If acoustic signature is the binding requirement for an ISR platform, the reduction drive is the answer and it costs 8% of the range. **No acoustic requirement exists anywhere in this package for that number to be judged against.** The trade is stated here and deliberately left open; the range-optimal choice is adopted in its absence.

### 3. The map

Peak efficiency is **0.7943 at J 0.52**. Cruise runs at J 0.445, giving **0.7597** — 0.0346 below the peak, which is precisely the price of pitching for rated rpm at V_Cmax rather than for the cruise point.

Efficiency is **not** a constant, which is what layer 1's flat 0.72 assumed. Across the operating points it runs from 0.666 at launch through 0.693 in the climb to 0.760 at cruise. A flat value overstates climb and understates cruise, which is why layer 1's climb figures are optimistic and its range figures pessimistic at the same time.

**Static thrust carries its caveat.** At the wide-open-throttle static equilibrium (6,707 rpm, sea level) the model gives 97.4 N at a figure of merit of 0.473, with 17 of 24 annuli stalled. Layer 1's actuator-disc expression with a figure of merit of 0.65 gives 115.5 N for the same disc — -16%. At J = 0 there is no through-flow to define the annulus streamtubes and most of the blade is past stall, which is exactly where a 2-D section table is least trustworthy; measured static thrust for propellers of this class typically falls 5–15% below a BEMT prediction. It is quoted as an upper bound, and R-PROP-2 sets the acceptance at 83 N.

**A fixed-pitch propeller sits at rated speed only at the one condition it was trimmed for.** Trimmed for rated at V_Cmax at altitude, it runs to 6,707 rpm at the static sea-level point (+3.2%, because at J = 0 it unloads) and only 6,236 rpm at launch (-4.1%, because there it is more heavily loaded). The overspeed is small enough to hold on the governor or to throttle back on the launcher — but it belongs in the flight manual, not in a surprise on the rail.

**Compressibility is not a driver.** The worst helical tip Mach anywhere in the envelope is 0.664 (at V_D), against a design gate of 0.75 and a drag-divergence figure near M 0.8 for a thin propeller section. Cruise tip speed 189.5 m/s, blade passage frequency 198 Hz.

### 4. The partial-load fuel map

A two-stroke's part-load consumption is not a free parameter. Brake power is indicated power minus friction, and friction does not care about the throttle:

`BSFC = (1 / (η_i · LHV)) · (1 + P_friction / P_brake)`

Anchored on the manufacturer's published **0.340 kg/kWh** at the rated point, with an assumed 1.00 bar of friction mean effective pressure, this gives an indicated efficiency of 0.2939 and 542 W of friction power at rated speed.

| Load | 4,500 rpm | 5,000 rpm | 5,500 rpm | 6,000 rpm | 6,500 rpm |
|---|---|---|---|---|---|
| 25% | 0.452 | 0.458 | 0.469 | 0.484 | 0.505 |
| 50% | 0.368 | 0.372 | 0.377 | 0.384 | 0.395 |
| 75% | 0.340 | 0.343 | 0.346 | 0.351 | 0.358 |
| 100% | 0.327 | 0.328 | 0.331 | 0.335 | 0.340 |

**The cruise point is not where layer 1 thought it was — and it is not at the design cruise speed either.** At 52.22 kg the aircraft cannot hold 27 m/s at 3,000 m, so the point below is quoted at **26.8 m/s**, the searched best-range speed, which it can. There the engine can make 1,940 W at the equilibrium 5,934 rpm and the propeller plus accessories want 1,760 W of it — **91% load, not the "~50%" layer 1's comment assumed**. That is only 63% of *sea-level* rated power, which is where the "~50%" came from, and it is the wrong ratio to use. At that load the engine burns **0.3614 kg/kWh** — -21.4% against layer 1's conservative 0.46, -2.0% against the 0.369 layer 1 now carries, and +6.3% against the published full-load figure. Fuel flow 0.636 kg/h.

The 0.46 layer 1 assumed "at ~50% load" is what this engine would burn at a far deeper throttle setting than the aircraft ever uses. The assumption was not conservative; it was mis-placed on the map.

### 5. The mission, one correction at a time

At the **design cruise speed** of 27 m/s at 3,000 m, 52.22 kg:

| | Radius | Endurance | Cruise fuel |
|---|---:|---:|---:|
| layer 1's pair (η 0.72, BSFC 0.46, accessories free) | 233 km | 4.83 h | 3.12 kg |
| + accessory load charged to the crankshaft | 163 km | 3.38 h | 2.78 kg |
| + computed propeller efficiency (BEMT map) | 160 km | 3.32 h | 2.62 kg |
| + computed BSFC (Willans line) | 229 km | 4.74 h | 2.94 kg |

**Every rung closes, and this table used to have dashes in it.** The last rung is the full model — computed propeller efficiency and computed BSFC, with the alternator charged — and it returns 229 km at the design cruise speed. The first rung is larger only because it generates 389 W of accessory shaft power for free; charging it is the single largest correction on the ladder, and the propeller and fuel corrections together very nearly pull it back.

Flown at the **searched best-range speed of 26.82 m/s** — which is the design cruise speed to 0.00% — the mission closes:

| | Value |
|---|---:|
| Radius (range/2, layer 1's convention) | **229 km** |
| Cruise endurance | 4.74 h |
| Total time aloft, incl. climb and loiter | 6.06 h |
| Ground distance covered in the climb (not credited) | 61 km |

The mission structure is layer 1's, kept deliberately: start, climb, 30-minute loiter, 15% reserve, cruise on what is left, radius = range/2. Computed budget: 0.04 kg start and launch, 0.65 kg to climb (49.2 min), 0.28 kg loiter at 22.3 m/s, 0.69 kg reserve, **2.94 kg for cruise** of 4.60 kg loaded.

**Climb and ceiling, at 52.22 kg on the real propeller.** These are the figures that have moved furthest, because climb spends power rather than saving fuel and the aircraft has gained 11.55 kg:

| | Value |
|---|---:|
| Best rate of climb, sea level | **1.68 m/s** at 21.4 m/s |
| Best rate of climb, 3,000 m | **0.53 m/s** at 21.3 m/s |
| Time to climb to 3,000 m | **49.2 min** (0.65 kg) |
| Service ceiling (0.5 m/s) | **3,090 m** (90 m above cruise altitude) |
| Absolute ceiling | 4,426 m |

90 m of service-ceiling margin over the altitude the mission is flown at is not a margin; it is a rounding error. Any hot day or heavier load-out puts the cruise altitude above the ceiling, and that case has **not** been run here.

### 6. Best-range and best-endurance speeds — searched, not assumed

The classical answers hold only for a constant efficiency and a constant BSFC, and neither is constant here.

| | Searched | Classical |
|---|---|---|
| Best range | **26.8 m/s** (151.8 km/kg) | max L/D at 23.2 m/s |
| Best endurance | **22.3 m/s** (1.80 h/kg) | max C_L^1.5/C_D at 17.4 m/s |
| Design cruise | 26.8 m/s — **unattainable**, above the 29.51 m/s maximum level speed | — |

Both searched speeds sit **above** the classical ones — 3.6 and 4.9 m/s respectively — because the propeller and the engine both get worse as the throttle closes, which penalises flying slowly in a way the constant-efficiency form cannot see.

The search band itself now ends at the power limit rather than at an economic one. Every speed above 29.51 m/s is outside the aircraft's installed power at 52.22 kg, the design cruise speed included, so there is no specific range to quote there at all — the aircraft cannot hold it. Best endurance at 22.3 m/s gives a radius of 220 km against 229 km at the best-range speed: the two are close, because the usable speed band has been squeezed to about 7.2 m/s wide.

Best endurance lands on the **lower bound of the search** (22.3 m/s = 1.15 × stall), not on an interior optimum. Fuel flow is still falling there; what stops the aircraft going slower is stall margin against the 4.72 g gust case, not economy. The loiter speed is therefore a handling decision, and it should be recorded as one.

### 7. What the two assumptions were worth

Mission radius, km, with η and BSFC forced constant and the accessory load charged in every cell. **The grid is flown at 26.8 m/s, not the design 27 m/s** — at the design speed every cell is power-limited and the table would measure the power gate rather than the two assumptions it exists to measure:

| BSFC \ η | 0.65 | 0.70 | 0.72 | 0.75 | 0.78 | 0.82 |
|---|---:|---:|---:|---:|---:|---:|
| **0.340** | 212 | 235 | 243 | 255 | 267 | 282 |
| **0.370** | 189 | 210 | 218 | 230 | 240 | 254 |
| **0.400** | 170 | 190 | 197 | 208 | 218 | 230 |
| **0.460** | 138 | 156 | 163 | 172 | 181 | 193 |
| **0.520** | 114 | 131 | 137 | 145 | 153 | 164 |

Across the 30 cells that close, the radius spans **114 to 282 km — a factor of 2.46**. No airframe change available at this stage of the design moves the radius that far. That is the argument for the dyno and the whirl rig being the cheapest engineering on the programme, and against quoting a radius to three figures before either has been run.

Against the 276 km layer 1 published at the 40.67 kg baseline, the corrected figure is 229 km (-17%). Three effects and they do not point the same way: BSFC was pessimistic by 21% and efficiency by 6%, both of which **add** radius; the electrical load was charged to nothing at all, worth -30%; and the aircraft has gained 11.55 kg. **The mass is the dominant term, and it is the only one that is a change to the aircraft rather than to the sums.**

### 8. Requirements — stated as measurements, not as margins

**R-PROP-1 — engine dyno map.** Full-load torque and power 2,500–7,000 rpm in 250 rpm steps (accept ≥ 2,800 W at 6,500 rpm within −3%; torque peak between 3,900 and 5,525 rpm — **the curve shape used here is assumed and this is the measurement that replaces it**). BSFC at five loads × five speeds; the single cell the radius rests on is **≤ 0.361 kg/kWh at 1,760 W / 5,934 rpm** — quoted at 26.8 m/s, because the design cruise speed is not a condition the aircraft can be tested against. Motoring friction within ±25% of 542 W at rated speed. Alternator shaft power ≤ 389 W at the 214 W electrical load.

**R-PROP-2 — propeller characterisation.** Whirl rig or tunnel: static thrust ≥ 83 N (0.85 × the BEMT figure, because BEMT is known to run optimistic at J = 0); η ≥ 0.710 at J = 0.445; and the blade's own structural check, which is **not analysed anywhere in this package**.

**R-PROP-5 — the design cruise speed CLOSES at this mass, and it was this module's headline failure.** It was a *requirements* failure, not a propeller one: layer 2 used to carry a hand-typed V_CRUISE inherited from the 40.67 kg baseline, where the same propeller and engine reach 31.20 m/s, and neither the 11.55 kg of mass nor the 389 W of accessory load was ever fed back into it. It is CLOSED by option (a) below and by nothing this module did to the propeller: layer 2 now imports pd.V_CRUISE_DESIGN, which layer 1 derives as 0.90 V_h = 26.82 m/s, held on 0.926 of throttle against a maximum level speed of 29.51 m/s. The option list is kept because it is what closed it.

| Option | What it delivers |
|---|---|
| a) re-issue the cruise requirement at 26.82 m/s | costs nothing, closes today, radius 229 km — a change to the **spec** — **ADOPTED**: layer 1 derived V_c to 26.82 m/s, which is this speed to 0.00% |
| b) cruise lower | 26.82 m/s is available up to 3,896 m at MTOW (+896 m); the survivability case for 3,000 m is not this module's to overturn |
| c) take mass out | NOT NEEDED — the speed is held at 52.22 kg and stays held up to 61.97 kg (+9.74 kg of growth) |
| d) change the propeller | the 2.2:1 geared 860 mm candidate already in the trade holds 30.46 m/s and its mission closes at 26.82 m/s for radius 210 km against 229 km — **not needed and not adopted**: the direct drive holds the design cruise speed itself, so the gearbox would buy 0.55 kg and -8% of the radius for a speed the aeroplane already has |

The fifth option — more installed power — is not costed here, but note that the throttle at the design point is 0.926 (+7.4% in hand) while the service-ceiling margin is only 90 m. **The radius at the design point may now be published, and it is 229 km.** This paragraph used to end 'no radius may be published at this speed, because there is not one'. There is one — and what remains open is the ceiling margin, not the speed.

**R-PROP-3 — the launch gate does not close.** Layer 1 states T/W ≥ 0.30 at launch. The adopted propeller gives 79.7 N at 20.06 m/s — **T/W 0.156, a 48% shortfall** — and no configuration in the trade exceeds 0.165. That is a genuine failure against layer 1's stated criterion and it is published as one.

It may, however, be a failure of the *gate*. T/W ≥ 0.30 is a conventional-takeoff rule; a catapult releases at 1.2 V_s with the aircraft already flying. The physical requirement is climb gradient at release: thrust 79.7 N against drag 37.1 N gives an excess of 42.5 N, a gradient of **0.083** (4.8°) and 1.67 m/s of climb. **The requirement is to replace the static T/W gate with a stated climb-gradient gate** — layer 1 has since adopted exactly that as `CAT_CLIMB_GATE` = 0.08 at MTOW on a 35 °C day — and to re-check it hot and high, which this module has not done.

### 8b. Findings against layers 1 and 2

Layers 1 and 2 are **not edited**; every finding is written against them with file, line and corrected number, and re-adjudicated on every run so that a regression upstream re-opens a closed one automatically.

**Closed since this module was first written.** Layer 1 has absorbed the large ones: the uncharged alternator is now `P_ACCESSORY` = 388.7 W and is charged in the range integral, the propulsion match and the climb; the mis-placed partial-load BSFC is now `ENG_BSFC_PARTIAL` = 0.369 with layer 1's own 0.46 kept as `ENG_BSFC_CONS`, published as a band; the flat efficiency is now `ETA_PROP` = 0.781 with `ETA_PROP_L1` = 0.72 alongside; the electrical budget is at module scope where downstream modules can import it; and `weights()` now returns 33.62 kg, which agrees with the long way round.

**This module had the same defect and it is recorded rather than quietly fixed.** An earlier revision of `fischer26m_prop.py` rebuilt the accessory load *locally* from the three integers layer 1 used to print, giving 292.7 W of shaft power — 96.0 W light against layer 1's rebuilt budget of 213.8 W electrical. It is imported now. A copied number does not stay right, which is the premise of the whole package.

**Still open.** The static-thrust figure of merit of 0.65 is still in `prop_match()` against a computed 0.473, which is what makes the launch gate above fail. And one more, created by the re-baseline: layer 1 imports *this module's* answers as literals (`ETA_PROP`, `ENG_BSFC_PARTIAL`, `ENG_CRUISE_LOAD_FRAC` = 0.82) which were computed at the 40.67 kg baseline and have since moved — the load fraction most of all, from 0.82 to **0.91**, which is still inside what the engine has, by 9% — a margin, not an exceedance. That sentence used to read "a load fraction above 1.00 is not a cruise condition" beside a figure below 1.00; it is generated from the comparison now. **UF-10 — `fischer26m_sd.py`'s V_CRUISE — is CLOSED**, and R-PROP-5 above says by what. Layer 2 is otherwise untouched: its loads, spar, stability and separation results depend on mass, geometry and the drag polar, none of which this module changes.

### 9. Data provenance

**CALCULATED**, by `fischer26m_prop.py`, re-runnable, pure standard library. The blade-element momentum solver, the Betz/Adkins–Liebeck blade design, the Prandtl tip and hub losses, the Glauert/Buhl high-inflow branch and the Willans-line fuel model are all written from scratch in that file and verified by 87 internal assertions, including that the solver reduces to actuator-disc momentum theory in the lightly loaded inviscid limit and never exceeds it.

Section data is NACA TR-502 (Clark-Y, full-scale tunnel) with an assumed low-Reynolds correction. Engine anchors are the manufacturer's, imported from layer 1; **the shape of the torque curve between them is assumed pending a dyno**, as is the 1.00 bar friction mean effective pressure and the 0.55 alternator chain efficiency. **No propeller has been cut and no engine has been run.** Every figure above is a model output, and the three that carry the whole result are stated as requirements with acceptance numbers rather than as margins already demonstrated.

<details>
<summary>Full calculator output</summary>

```
========================================================================================
1. SECTION AERODYNAMICS — Clark-Y, NACA TR-502 reference, Re-corrected
========================================================================================
  reference data  NACA TR-502 (Silverstein, full-scale tunnel), Re 3.4e+06
    a0 0.0967 /deg (5.541 /rad)   Cl_max 1.29   alpha_L0 -5.0 deg   cd_min 0.0090

  Reynolds corrections (break at Re 2.0e+05):
            Re    cd_min   Cl_max   a0 /rad  (L/D)_max   at Cl
       5.0e+04    0.0364     1.02     5.207       20.1    0.98
       1.0e+05    0.0240     1.06     5.374       27.6    0.87
       2.0e+05    0.0159     1.11     5.541       37.8    0.80
       3.0e+05    0.0146     1.13     5.541       40.2    0.77
       5.0e+05    0.0132     1.17     5.541       43.4    0.75
       1.0e+06    0.0115     1.21     5.541       48.3    0.73
       3.4e+06    0.0090     1.29     5.541       58.2    0.68

  Post-stall: smoothstep blend over 6 deg into a flat-plate model
  (c_n = 2 sin a). Needed — at the static point the inboard third of
  the blade is stalled and an attached-only polar reports nonsense.

========================================================================================
2. PROPELLER CONFIGURATION TRADE — drive ratio, diameter, blade count
========================================================================================
  What the propeller has to do, from layer 1's polar and layer 2's mass:
     cruise 27 m/s at 3,000 m, 52.22 kg: thrust 38.85 N, thrust power 1,042 W (L/D 13.18)
     launch 20.06 m/s at sea level (1.2 Vs, layer 2's rule): drag 37.15 N
     engine 2.80 kW at 6,500 rpm, lapsed to 1,982 W at cruise altitude
     accessories 389 W of crank power (214 W electrical / 0.55 chain) — see UPSTREAM FINDING

  Design section lift coefficient, by design-point sweep at D 0.56 m:
      cl_design     P/D  AF/blade  eta at design pt
           0.40   0.602     119.6            0.7537
           0.50   0.647      95.5            0.7659
           0.60   0.693      79.5            0.7713
           0.70   0.740      68.1            0.7718  <- adopted
           0.80   0.790      59.6            0.7680

  Candidates, each designed by Betz at 5,200 rpm crank, converted to constant pitch,
  then pitch-trimmed so WOT at V_Cmax 33 m/s / 3,000 m gives exactly 6,500 rpm:

       drive  B    D m    P/D   dbeta     AF   eta_p  eta_inst    Vtip  M_hel  T/W lau
      direct  2   0.51  0.827   -4.20   99.4  0.7481    0.7481   158.7  0.490    0.148
      direct  2   0.56  0.740   -3.99   68.1  0.7589    0.7589   173.8  0.535    0.153
      direct  2   0.61  0.675   -3.93   48.3  0.7597    0.7597   189.5  0.583    0.156
      direct  2   0.66  0.623   -3.96   35.3  0.7525    0.7525   205.9  0.632    0.157
      direct  3   0.56  0.741   -4.18   46.2  0.7426    0.7426   174.9  0.538    0.152
       1.6:1  2   0.71  0.879   -3.74   66.4  0.8067    0.7825   135.5  0.421    0.159
       2.2:1  2   0.81  1.029   -3.52   73.1  0.8312    0.8063   111.2  0.348    0.163
       2.2:1  2   0.86  0.964   -3.48   57.6  0.8343    0.8093   118.0  0.368    0.165

  SCORED ON WHAT THE MISSION BUYS, not on efficiency. A reduction drive costs 0.55 kg
  installed and 3% of the shaft power; at a fixed MTOW set by the catapult that mass
  comes out of the 4.60 kg fuel load, one for one.

       drive    D m  eta_inst     BSFC   sp.range  fuel kg  range km  vs best    thr
      direct   0.61    0.7597   0.3614      151.7     4.60     698.0    +0.0%   0.93
      direct   0.56    0.7589   0.3613      151.7     4.60     697.8    -0.0%   0.93
      direct   0.66    0.7525   0.3613      150.7     4.60     693.0    -0.7%   0.93
      direct   0.51    0.7481   0.3607      150.2     4.60     691.1    -1.0%   0.93
      direct   0.56    0.7426   0.3606      149.4     4.60     687.2    -1.6%   0.94
       2.2:1   0.86    0.8093   0.3619      159.2     4.05     644.7    -7.6%   0.90
       2.2:1   0.81    0.8063   0.3617      158.8     4.05     643.0    -7.9%   0.90
       1.6:1   0.71    0.7825   0.3613      155.3     4.05     629.1    -9.9%   0.91

  ADOPTED: direct drive, 2 blades, D 610 mm (24.0 in), P/D 0.675,
  fixed pitch -3.93 deg from the Betz design, P 412 mm (16.2 in).
  Nomenclature: a 24 x 16 propeller.

  THE REDUCTION DRIVE LOSES ON RANGE AND WINS ON NOISE, and both are quantified.
     best geared option 2.2:1 D 0.86 m: installed efficiency 0.8093 against 0.7597,
     +6.5% — but 0.55 kg less fuel, and range -7.6% (645 km against 698 km).
     Tip speed falls 118 m/s against 190 m/s, a 38% reduction.
     Radiated propeller noise scales on roughly the fifth power of tip
     speed for the loading noise of a light propeller, so that is of order
     10 dB. IF acoustic signature is the binding requirement for this
     aircraft, the reduction drive is the answer and it costs 8% of the range.
     That is an operator decision, not an engineering one, and it is put
     here rather than settled here. The range-optimal choice is adopted.

========================================================================================
3. THE PROPELLER MAP — C_T, C_P and eta against advance ratio
========================================================================================
  D 0.610 m, 2 blades, P/D 0.675, hub cut-out 15% R, 24 annuli
  Run at 6,500 rpm, sea level, so J is swept by airspeed.  J = V / (n D).
  Convergence: both induced velocities to 1e-06 m/s, adaptive under-relaxation
  from 0.55; any annulus that will not converge is counted and reported.
  Glauert/Buhl high-inflow branch: fired on 0 annuli across the whole map.
  That is an honest null result, not an omission. The branch replaces the
  momentum parabola once an annulus enters the turbulent-wake state, which
  needs an induction past 0.4 in the braking direction; this propeller's solidity
  is low enough (0.0520) that no annulus reaches it anywhere in the envelope,
  windmilling included. The branch is exercised directly in the selfcheck.

  Blade geometry as built (constant geometric pitch P = 412 mm):
        r/R    c mm     c/D  beta deg  Betz beta   error
      0.168    26.9  0.0441     48.09      46.12   +1.97
      0.274    45.2  0.0740     34.17      32.09   +2.08
      0.380    41.0  0.0672     25.53      24.01   +1.52
      0.486    35.6  0.0583     19.89      18.91   +0.98
      0.593    30.5  0.0500     15.99      15.46   +0.53
      0.699    25.6  0.0420     13.15      12.99   +0.16
      0.805    20.1  0.0329     11.00      11.16   -0.16
      0.911    13.1  0.0214      9.33       9.81   -0.49
     activity factor 48.3 per blade, disc solidity 0.0520
     The 'error' column is the price of manufacturability: a constant-pitch
     blade cannot hold the Betz twist inboard, and that is where the static
     and launch stall comes from.
     The fit is EXACT at 0.75 R by construction — P is solved there,
     and the residual at that radius is 0.0e+00 deg. The error changes
     sign across it: at most +2.21 deg coarse at the root and -0.88 deg fine
     at the tip. Those two, not the smallest number in the column, are the
     cost of a moulded blade; the smallest column entry (0.0516 deg) is only
     how far the nearest of the 24 reporting stations (0.7344 R) sits from 0.75 R.

  C_T  thrust coefficient   T / (rho n^2 D^4)
          J      db-8      db-4      db+0      db+4      db+8     (deg from the adopted pitch)
       0.00    0.0337    0.0438    0.0458    0.0272    0.0303
       0.05    0.0314    0.0428    0.0470    0.0288    0.0297
       0.10    0.0291    0.0414    0.0477    0.0326    0.0288
       0.15    0.0261    0.0394    0.0478    0.0383    0.0276
       0.20    0.0229    0.0366    0.0475    0.0445    0.0263
       0.30    0.0133    0.0299    0.0444    0.0517    0.0281
       0.40    0.0020    0.0192    0.0366    0.0536    0.0465
       0.50   -0.0104    0.0075    0.0256    0.0436    0.0613
       0.55   -0.0169    0.0014    0.0198    0.0382    0.0563
       0.60   -0.0237   -0.0049    0.0139    0.0326    0.0511
       0.65   -0.0306   -0.0113    0.0078    0.0269    0.0458
       0.70   -0.0377   -0.0180    0.0016    0.0210    0.0403
       0.80   -0.0527   -0.0318   -0.0112    0.0090    0.0290
       0.90   -0.0689   -0.0464   -0.0247   -0.0035    0.0174
       1.00   -0.0755   -0.0620   -0.0388   -0.0164    0.0054

  C_P  power coefficient    P / (rho n^3 D^5)
          J      db-8      db-4      db+0      db+4      db+8     (deg from the adopted pitch)
       0.00    0.0085    0.0126    0.0166    0.0191    0.0274
       0.05    0.0086    0.0130    0.0174    0.0186    0.0269
       0.10    0.0088    0.0134    0.0182    0.0187    0.0262
       0.15    0.0087    0.0137    0.0189    0.0200    0.0252
       0.20    0.0086    0.0138    0.0196    0.0224    0.0241
       0.30    0.0068    0.0133    0.0206    0.0268    0.0223
       0.40    0.0033    0.0106    0.0196    0.0301    0.0298
       0.50   -0.0021    0.0062    0.0161    0.0277    0.0412
       0.55   -0.0054    0.0032    0.0138    0.0259    0.0398
       0.60   -0.0093   -0.0003    0.0109    0.0236    0.0380
       0.65   -0.0135   -0.0042    0.0075    0.0209    0.0358
       0.70   -0.0180   -0.0087    0.0036    0.0177    0.0333
       0.80   -0.0279   -0.0189   -0.0057    0.0098    0.0270
       0.90   -0.0384   -0.0305   -0.0170   -0.0001    0.0187
       1.00   -0.0423   -0.0431   -0.0300   -0.0121    0.0084

  eta  propulsive efficiency   C_T J / C_P
          J      db-8      db-4      db+0      db+4      db+8     (deg from the adopted pitch)
       0.00    0.0000    0.0000    0.0000    0.0000    0.0000
       0.05    0.1812    0.1647    0.1352    0.0773    0.0551
       0.10    0.3311    0.3091    0.2628    0.1740    0.1099
       0.15    0.4485    0.4316    0.3795    0.2868    0.1642
       0.20    0.5351    0.5322    0.4836    0.3965    0.2186
       0.30    0.5883    0.6727    0.6468    0.5788    0.3780
       0.40    0.2410    0.7224    0.7468    0.7119    0.6243
       0.50    0.0000    0.6126    0.7921    0.7872    0.7432
       0.55    0.0000    0.2457    0.7919    0.8120    0.7788
       0.60    0.0000    0.0000    0.7653    0.8285    0.8076
       0.65    0.0000    0.0000    0.6766    0.8358    0.8302
       0.70    0.0000    0.0000    0.3102    0.8310    0.8467
       0.80    0.0000    0.0000    0.0000    0.7329    0.8612
       0.90    0.0000    0.0000    0.0000    0.0000    0.8365
       1.00    0.0000    0.0000    0.0000    0.0000    0.6401
  eta is identically zero at J = 0 (no useful work is done on a stationary
  aircraft) and is reported as zero beyond the zero-thrust advance ratio,
  where C_T goes negative and the ratio C_T J / C_P stops meaning anything.
  The adopted setting is the db +0 column.

  Stalled annuli at J = 0, of 24, by pitch setting:  -8: 7  -4: 11  +0: 17  +4: 24  +8: 24
  The coarse columns are entirely stalled at low J and rest wholly on the
  flat-plate post-stall model. They are the least trustworthy numbers in this
  file and are printed to show the trend, not to be used as design data.

  Peak efficiency 0.7943 at J 0.53.  Cruise runs at J 0.445,
  giving eta 0.7597 — 0.0346 below the peak, which is the cost of
  pitching for rated rpm at V_Cmax rather than for the cruise point.

  STATIC THRUST (J = 0) — with the caveat, not without it
     at the WOT equilibrium (6,707 rpm, sea level): 97.4 N, 2,403 W absorbed
     at rated 6,500 rpm for comparison: 91.2 N, 2,185 W absorbed

     A FIXED-PITCH PROPELLER NEVER SITS AT RATED SPEED except at the one
     condition it was trimmed for. Trimmed for rated at V_Cmax at altitude,
     this one runs to 6,707 rpm at the static sea-level WOT point (+3.2% past
     rated, because at J = 0 it unloads relative to the trim point) and only
     6,236 rpm at launch (-4.1%, because at that speed it is more heavily
     loaded). The overspeed is small enough to hold on the governor or to
     throttle back on the launcher, but it belongs in the flight manual
     rather than being discovered on the rail.
     annuli stalled at the static point: 17 of 24; Buhl branch used on 0
     figure of merit FM = T^1.5 / (P sqrt(2 rho A)) = 0.473
     CAVEAT, and it is not a small one: at J = 0 the annulus-independence
     assumption behind blade-element momentum theory is at its weakest — there
     is no through-flow to define the streamtubes, the slipstream contracts
     violently, and most of the blade is stalled, which is exactly where a
     2-D section table is least trustworthy. Measured static thrust for props
     of this class typically falls 5-15% BELOW a BEMT prediction. Treat the
     number above as an upper bound and see the REQUIREMENTS section.

========================================================================================
4. TIP SPEED — compressibility and acoustic signature
========================================================================================
  condition                       rpm   V m/s   V_tip   V_hel   M_tip   M_hel
  static, WOT, sea level        6,707     0.0   214.2   214.2   0.629   0.629
  launch, WOT, sea level        6,236    20.1   199.2   200.2   0.585   0.588
  best climb, WOT, sea level    6,202    21.4   198.1   199.3   0.582   0.586
  cruise, 3,000 m               5,934    26.8   189.5   191.4   0.577   0.583
  V_Cmax WOT, 3,000 m           6,500    33.0   207.6   210.2   0.632   0.640
  V_D dive, 3,000 m             6,732    36.7   215.0   218.1   0.654   0.664

  Worst helical tip Mach in the envelope 0.664 against the 0.75 design gate:
     PASS — margin +0.086. Compressibility is not a driver on this
     propeller. Drag divergence for a 12%-thick propeller section sits near
     M 0.8 (Raymer, propeller sizing); nothing here approaches it.

  ACOUSTIC SIGNATURE — a statement, not a computed spectrum.
     cruise tip speed 189.5 m/s, blade passage frequency 198 Hz (2 x 5,934 rpm)
     Loading and thickness noise from a light propeller scale on high powers
     of tip speed (fifth to sixth for loading noise, higher for thickness),
     so tip speed is the single most effective acoustic design variable.
     190 m/s is a conventional, NOT a quiet, tip speed. The 2.2:1
     geared option in the trade above reaches roughly 120 m/s, of order 8 dB
     quieter on that scaling, at a 9% range cost. No acoustic REQUIREMENT
     exists in this package for the number to be measured against, and this
     module does not invent one. It states the trade and leaves it open.

========================================================================================
5. PROP/ENGINE MATCHING — where absorbed power meets available power
========================================================================================
  ENGINE MODEL. Anchors: rated power and rated speed are the manufacturer's,
  imported from layer 1. The SHAPE of the curve between them is ASSUMED and
  is the single largest modelling liberty in this file. It is not typed as a
  polynomial: two conditions are stated — brake power peaks at rated speed,
  brake torque peaks at 75% of rated speed — and solving them FIXES the
  cubic. Resulting coefficients a 0.000, b 3.000, c -2.000; the implied
  torque rise to the peak is +12.5%, which a dyno sheet can confirm
  or destroy in an afternoon.

      rpm   P_wot SL     Q SL  P_wot 3km    Q 3km   P_fric   P_acc  usable SL
    2,000        632     3.02        448     2.14      109     389        243
    3,000      1,239     3.94        877     2.79      183     389        850
    4,000      1,876     4.48      1,328     3.17      269     389      1,487
    5,000      2,421     4.62      1,714     3.27      369     389      2,033
    5,500      2,622     4.55      1,856     3.22      423     389      2,233
    6,000      2,753     4.38      1,949     3.10      481     389      2,364
    6,500      2,800     4.11      1,982     2.91      542     389      2,411
    7,000      2,748     3.75      1,945     2.65      606     389      2,359
  Units: power W, torque N.m. 'usable' is WOT brake power less the continuous
  accessory load. Below about 1,600 rpm the engine cannot carry the
  accessories at all, which is why the equilibrium solver brackets its root
  rather than assuming one exists.

  ABSORBED vs AVAILABLE at wide-open throttle

     launch, sea level (V = 20.06 m/s)
         rpm  absorbed W  available W  thrust N      J     eta  stalled
       3,000         101          850       2.8  0.658  0.5495        0
       4,000         515        1,487      19.6  0.493  0.7637        0
       5,000       1,190        2,033      43.6  0.395  0.7346        0
       5,500       1,644        2,233      58.1  0.359  0.7089        0
       6,000       2,145        2,364      72.7  0.329  0.6804        4
       6,500       2,716        2,411      88.2  0.304  0.6512        6
       7,000       3,368        2,359     104.6  0.282  0.6228        7

     cruise speed, 3,000 m (V = 26.82 m/s)
         rpm  absorbed W  available W  thrust N      J     eta  stalled
       3,000        -121          488      -6.8  0.879  0.0000        0
       4,000         174          939       3.6  0.659  0.5491        0
       5,000         679        1,326      19.3  0.528  0.7622        0
       5,500       1,021        1,467      29.2  0.480  0.7667        0
       6,000       1,429        1,560      40.4  0.440  0.7581        0
       6,500       1,910        1,594      52.9  0.406  0.7431        0
       7,000       2,468        1,557      66.7  0.377  0.7244        0

  EQUILIBRIUM OPERATING POINTS
     condition                         rpm   thr      J     eta     T N   P_sh W   load    BSFC
     static, WOT, sea level          6,707  1.00  0.000  0.0000    97.4    2,791   1.00  0.3428
     launch 20.1 m/s, WOT, SL        6,236  1.00  0.316  0.6664    79.7    2,787   1.00  0.3369
     best climb 21 m/s, WOT, SL      6,202  1.00  0.339  0.6931    77.6    2,783   1.00  0.3366
     best climb 21 m/s, WOT, 3 km    5,940  1.00  0.353  0.6976    50.7    1,941   1.00  0.3544
     cruise 27 m/s, 3 km, trimmed    5,934  0.93  0.445  0.7597    38.9    1,760   0.91  0.3614
     V_Cmax 33 m/s, WOT, 3 km        6,500  1.00  0.499  0.7819    37.8    1,982   1.00  0.3627
     A row marked OVER needs more than the full throttle range and is NOT an
     operating point — it is an extrapolation printed so the shortfall can be
     read. The WOT rows are wide-open-throttle EQUILIBRIA (absorbed = available
     at that rpm); an equilibrium exists at speeds the aeroplane cannot hold in
     level flight, because nothing in a WOT equilibrium requires thrust to
     equal drag. Level-flight feasibility is section 7's table and section 8's
     maximum level speed, 29.51 m/s at 3,000 m at 52.22 kg.

     Rate of climb, sea level, at 21 m/s: 1.68 m/s
     Rate of climb, 3,000 m, at 21 m/s:  0.53 m/s

========================================================================================
6. THE PARTIAL-LOAD FUEL MAP — a Willans line, not an assumed 0.46
========================================================================================
  A two-stroke's fuel consumption at part load is not a free parameter. Brake
  power is indicated power minus friction, and friction barely cares what the
  throttle is doing:
      P_brake = eta_i * mdot_fuel * LHV  -  fmep * V_d * n
  so   BSFC   = (1 / (eta_i * LHV)) * (1 + P_friction / P_brake)
  which rises hyperbolically as load falls and is the whole reason a part-load
  number differs from a published full-load one.

  ANCHOR: the manufacturer's 0.340 kg/kWh, placed at the RATED
  point (2.80 kW, 6,500 rpm). Everything else follows.
     swept volume 50 cm^3, 2-stroke (one firing per revolution)
     fuel LHV 43 MJ/kg (layer 1, Jet-A)
     fmep at rated 1.00 bar ASSUMED, 50% of it speed-proportional
     -> friction power at rated 542 W
     -> INDICATED efficiency 0.2939, brake efficiency at rated 0.2462
     A 29.4% indicated efficiency is low for a spark-ignition engine and
     that is the point: on a two-stroke it also carries the scavenging and
     short-circuiting losses, which is where a 50 cc HFE's fuel goes.

  BSFC MAP, kg/kWh. Rows are brake load as a fraction of WOT power at
  that speed; columns are crank speed.

       load    3,500    4,500    5,000    5,500    6,000    6,500    7,000
        15%    0.558    0.563    0.574    0.591    0.617    0.652    0.704
        25%    0.449    0.452    0.458    0.469    0.484    0.505    0.536
        40%    0.387    0.389    0.393    0.400    0.409    0.423    0.442
        50%    0.367    0.368    0.372    0.377    0.384    0.395    0.411
        60%    0.353    0.354    0.357    0.362    0.368    0.377    0.390
        70%    0.343    0.344    0.347    0.351    0.356    0.364    0.375
        80%    0.336    0.337    0.339    0.342    0.347    0.354    0.363
        90%    0.330    0.331    0.333    0.336    0.340    0.346    0.355
       100%    0.326    0.327    0.328    0.331    0.335    0.340    0.348

     The published 'typical' 0.340 appears at 100% load. The 0.46 layer 1
     assumed at '~50% load' is what this engine would burn at about 29% load
     at the cruise speed of 5,934 rpm — a much deeper throttle setting than
     the aircraft ever uses. The assumption was not conservative; it was wrong
     about where on the map the cruise point sits.

  THE ACTUAL CRUISE POINT, from the propeller match
     speed                                 26.8 m/s at 3,000 m, 52.22 kg
     crank speed                          5,934 rpm
     shaft power (prop + accessories)     1,760 W   (1,371 + 389)
     WOT power available at that speed    1,940 W  at 3,000 m
     load fraction                        90.7%
     fraction of SEA-LEVEL rated power    62.9%
     BSFC                                0.3614 kg/kWh
     fuel flow                            0.636 kg/h

     Against layer 1's conservative 0.460: -21.4%.
     Against the 0.369 layer 1 now carries (this module's own earlier
     answer, imported back upstream): -2.0% — see UF-1.
     Against the published full-load 0.340: +6.3%.
     Layer 1's own comment describes the cruise point as '~50% load'. It is not: at
     3,000 m the engine has only 1,982 W to give, and the propeller plus
     the accessories want 1,760 W of it — 91%, not 50%. The engine is
     working much harder at altitude than layer 1's sea-level ratio suggests,
     which is good for BSFC and bad for climb margin. Both show up below.

========================================================================================
7. BEST-RANGE AND BEST-ENDURANCE SPEEDS — searched, not assumed
========================================================================================
  The classical results (best range at max L/D, best endurance at max
  C_L^1.5/C_D) assume a constant propeller efficiency and a constant BSFC.
  Neither holds here: efficiency falls away from the design advance ratio and
  BSFC rises as the throttle closes, and both move with speed. So the speeds
  are found by search on the actual fuel flow.

  Level flight at 3,000 m, 52.22 kg   (stall 19.40 m/s)
      V m/s     CL    L/D    rpm   thr    eta    BSFC    kg/h   km/kg   h/kg
       22.3  0.905  13.65  5,460  0.86 0.7314  0.3627   0.556   144.4   1.80  <- best endurance
       22.8  0.866  13.68  5,501  0.87 0.7357  0.3627   0.562   146.1   1.78
       23.3  0.829  13.69  5,546  0.87 0.7395  0.3627   0.569   147.6   1.76
       23.8  0.795  13.67  5,593  0.88 0.7431  0.3626   0.576   148.8   1.74
       24.3  0.762  13.64  5,644  0.88 0.7464  0.3625   0.585   149.8   1.71
       24.8  0.732  13.58  5,697  0.89 0.7494  0.3624   0.593   150.5   1.69
       25.3  0.703  13.50  5,753  0.90 0.7523  0.3622   0.603   151.1   1.66
       25.8  0.676  13.41  5,811  0.91 0.7549  0.3620   0.613   151.5   1.63
       26.3  0.651  13.30  5,871  0.91 0.7574  0.3617   0.624   151.7   1.60
       26.8  0.627  13.18  5,934  0.93 0.7597  0.3614   0.636   151.8   1.57  <- best range
       27.3  0.604  13.05  5,998  0.94 0.7619  0.3611   0.648   151.7   1.54
       27.8  0.583  12.91  6,064  0.95 0.7639  0.3608   0.662   151.4   1.51
       28.3  0.562  12.75  6,132  0.96 0.7658  0.3604   0.675   151.0   1.48
       28.8  0.543  12.59  6,201  0.98 0.7676  0.3600   0.689   150.5   1.45
       29.3  0.524  12.43  6,272  0.99 0.7694  0.3596   0.704   149.8   1.42

     best range       26.8 m/s   (classical max L/D at 23.2 m/s, +3.6)
     best endurance   22.3 m/s   (classical max CL^1.5/CD at 17.4 m/s, +4.9)
     design cruise    26.8 m/s   NOT IN THE TABLE. It is above the
                                 maximum level speed of 29.51 m/s at 52.22 kg, so it
                                 has no specific range to quote — the
                                 aeroplane cannot hold it. Best range is
                                 151.8 km/kg at 26.8 m/s. See UF-10.
     The searched speeds sit ABOVE the classical ones because the propeller
     and the engine both get worse as the throttle closes, which penalises
     flying slowly in a way the constant-efficiency form cannot see.

     NOTE: best endurance lands on the LOWER BOUND of the search (1.15 x stall =
     22.3 m/s), not on an interior optimum. Fuel flow is still falling at that
     speed; what stops the aeroplane going slower is stall margin, not economy.
     The loiter speed is therefore a handling decision. Anything below 22.3 m/s
     trades margin against a gust (4.72 g design case) for a few minutes.

  MISSION AT EACH SPEED (same budget, radius = range/2, reserves in)
      V m/s  radius km  cruise h  total h  cruise kg
       26.8        229      4.74     6.06       2.94   best range
       26.8        229      4.74     6.06       2.94   design cruise
       22.3        220      5.49     6.81       2.94   best endurance
     Reserves: 15% of the fuel load (0.69 kg) is held back and is NOT
     in any figure above, and the 30-minute loiter is deducted before cruise.

========================================================================================
8. PERFORMANCE RECOMPUTED — layer 1's mission, on the real propeller
========================================================================================
  Layer 1's mission structure is kept exactly: start, climb, 30 min loiter,
  15% reserve, cruise on what is left, radius = range/2. What changes is what
  fills it in. The ladder below adds one correction at a time so that each is
  attributable. A rung that returns a dash did not close: there is no such
  thing as a zero-kilometre radius, and the reason is printed under the table.

  AT THE DESIGN CRUISE SPEED, V = 27 m/s at 3,000 m, 52.22 kg
                                                        radius km  endur h  cruise kg
  as published: eta 0.72, BSFC 0.46, accessories free         233     4.83       3.12
  + accessory load charged to the crankshaft                  163     3.38       2.78  (-30.1%)
  + computed propeller efficiency (BEMT map), not 0.72        160     3.32       2.62  (-1.6%)
  + computed BSFC (Willans line), not 0.46                    229     4.74       2.94  (+42.6%)

  THE MISSION THAT DOES CLOSE — full model, flown at the searched
  best-range speed of 26.82 m/s, which IS the design cruise
  speed of 26.82 m/s to 0.00%. This line used to say 'rather than
  the design speed'; there is no longer a 'rather than'.

  MISSION FUEL BUDGET, computed
     start, taxi, launch                 0.04 kg   (10 min at 30% load, 3,000 rpm)
     climb to 3,000 m                    0.65 kg   (49.2 min, 61 km covered)
     30 min loiter at 22.3 m/s           0.28 kg
     reserve (15%)                       0.69 kg
     -> available for cruise             2.94 kg   of 4.60 kg

     range 457 km, endurance 4.74 h in the cruise leg alone;
     radius 229 km on layer 1's convention (range/2). The 61 km covered
     during the climb is NOT credited to it, which is conservative.
     Total time aloft including climb and loiter 6.06 h.

  CLIMB AND CEILING AT 52.22 kg, on the real propeller
     best rate, sea level                1.68 m/s  at 21.4 m/s
     best rate, 3,000 m                  0.53 m/s  at 21.3 m/s
     time to climb to 3,000 m            49.2 min (0.65 kg, 61 km)
     service ceiling (0.5 m/s)          3,090 m   (+90 m above the cruise altitude)
     absolute ceiling                   4,426 m
     The service ceiling is 90 m above the cruise altitude the mission is
     flown at. That is not a margin; it is a rounding error. Any hot day, any
     heavier load-out, and the cruise altitude is above the ceiling.

  WHY RUNG 1 IS NOT EXACTLY LAYER 1's PUBLISHED 276 km AT 27 m/s
     Rung 1 gives 233 km on the same assumptions. Four differences, three of
     them method and one of them the aeroplane:
       - cruise is integrated in 10 mass steps rather than closed in one
         Breguet expression, so L/D is re-evaluated as the fuel burns;
       - the climb is flown at the best-rate speed found by search rather
         than at layer 1's fixed C_L = 0.9;
       - the ground run and the loiter are computed from a stated time and
         load rather than allowed at a flat 0.10 kg and 1.3 kW;
       - and the mass is 52.22 kg, not the 40.67 kg the 276 km was flown at.
     The gap is -16%. The last bullet is the one that matters: it is
     the only one that is a change to the aircraft rather than to the sums.

========================================================================================
9. SENSITIVITY — what the two assumptions were worth
========================================================================================
  This is the point of the module. Both grids run the SAME mission code as
  everything above, with the propeller efficiency and the BSFC forced to
  constants, so the published assumption and the computed answer sit on one
  chart and can be read against each other directly. The accessory load is
  charged in every cell, including the ones that reproduce layer 1's numbers.

  THE GRID IS FLOWN AT 26.81 m/s AGAINST A DESIGN 26.82 m/s — +0.01%
     THESE ARE THE SAME SPEED, AND THAT IS THE FINDING. The searched
     best-range speed and layer 1's derived 0.90 Vh agree to 0.01%, on
     two methods with nothing in common: a BEMT propeller map with a
     Willans-line fuel model on one side, a lapsed-power Vh solve on the
     other. All 30 cells close at the design speed as well, so the
     grid measures what it is meant to measure — what eta_prop and BSFC
     are worth to the radius — and not a power gate. This paragraph used
     to report the gap between the two speeds as a finding; the gap is
     gone, and its disappearance is the more interesting result.

  MISSION RADIUS, km   (cruise at 26.8 m/s, radius = range/2, 15% reserve held)

       BSFC / eta     0.65     0.70     0.72     0.75     0.78     0.82
            0.340      212      235      243      255      267      282
            0.370      189      210      218      230      240      254
            0.400      170      190      197      208      218      230
            0.460      138      156      163      172      181      193
            0.520      114      131      137      145      153      164

     ENDURANCE, h     0.65     0.70     0.72     0.75     0.78     0.82
            0.340     5.77     6.09     6.22     6.41     6.60     6.85
            0.370     5.29     5.58     5.70     5.87     6.05     6.27
            0.400     4.88     5.15     5.26     5.42     5.58     5.79
            0.460     4.23     4.46     4.55     4.69     4.82     5.00
            0.520     3.73     3.92     4.00     4.12     4.24     4.40

  READING THE TABLE   (all four flown at 26.8 m/s at 3,000 m, 52.22 kg)
     layer 1's pair  eta 0.720, BSFC 0.460, accessories free        radius   233 km
     same pair, accessories charged                                 radius   163 km
     computed at 26.8 m/s  eta 0.760, BSFC 0.361, frozen            radius   240 km
     full model, eta and BSFC varying down the mission              radius   229 km

     Three effects, and they do not point the same way. The BSFC was
     pessimistic by 21% and the propeller efficiency by 6%, both of which
     ADD radius; the 389 W of alternator load was not charged at all, which
     costs 30%. Net, at the same speed and the same mass, the radius moves
     from 233 km to 229 km, -2%.
     Against the 276 km layer 1 published at 40.67 kg the change is -17%,
     and most of that is the +11.55 kg of mass, not the propulsion assumptions.

     The gradients matter more than the point. Across the 30 cells that close,
     the radius spans 114 to 282 km — a factor of 2.46. No airframe change
     available at this stage of the design moves the radius that far.
     That is why the dyno and the whirl rig below are the cheapest engineering
     on the programme, and why quoting a radius to three figures before either
     has been run is not a defensible thing to do.

========================================================================================
10. REQUIREMENTS — what has to be MEASURED, and what counts as a pass
========================================================================================
  Nothing in this file has been run on a bench. Every number above is a model
  output, and three of them carry the whole result. These are stated as
  requirements with acceptance figures, not as margins already demonstrated.

  R-PROP-1  ENGINE DYNO MAP
     Measure, on the delivered engine, on the mission fuel, with the
     production intake, exhaust and cooling installed:
       a) full-load torque and power, 2,500-7,000 rpm in 250 rpm steps
          ACCEPT: >= 2,800 W at 6,500 rpm, within -3%
          ACCEPT: torque peak between 3,900 and 5,525 rpm. The curve SHAPE in section 5
          is assumed and this is the measurement that replaces it.
       b) BSFC at 20/40/60/80/100% load at 4,000/5,000/5,500/6,000/6,500 rpm
          ACCEPT: BSFC <= 0.361 kg/kWh at 1,760 W / 5,934 rpm (26.8 m/s).
          This single cell is what the cruise radius rests on. If it comes
          back at layer 1's conservative 0.46 instead, the radius falls from
          240 km to 175 km (-27%) and the mission has to be re-planned.
       c) friction/motoring power at each speed (motored, ignition off)
          ACCEPT: within +/-25% of 542 W at rated speed. The 1.00 bar fmep
          is the assumption the whole part-load curve is built on.
       d) alternator shaft power at the 214 W continuous electrical load
          ACCEPT: <= 389 W of crankshaft power. Layer 1 charges this to
          nothing at all; at 26.8 m/s it is worth 30% of the radius.

  R-PROP-2  PROPELLER CHARACTERISATION
     Whirl rig or wind tunnel on the delivered blade:
       a) static thrust and absorbed power at the WOT equilibrium (6,707 rpm), sea level
          ACCEPT: >= 83 N — deliberately 0.85 x the BEMT figure of
          97 N, because blade-element momentum theory is known to run 5-15%
          optimistic at J = 0, where there is no through-flow to define the
          streamtubes and 17 of 24 annuli are stalled.
       b) C_T, C_P and eta against J from 0.1 to 0.9
          ACCEPT: eta >= 0.710 at J = 0.445 (computed 0.760, less a 0.05
          allowance for the hub, spinner and blade-root effects this method
          does not model). Below that the cruise radius must be re-issued.
       c) the blade's own structural check at 7,406 rpm (110% of the highest
          equilibrium speed anywhere in the envelope, 6,732 rpm) — not analysed in this
          package. Centrifugal blade root stress and 1P bending are a
          structures item and belong with the spar, not here.

  R-PROP-3  LAUNCH THRUST — AND THE GATE THAT DOES NOT CLOSE
     Layer 1 states a catapult gate of T/W >= 0.30 at launch mass.
     NO propeller in the configuration trade of section 2 meets it. The adopted propeller
     gives 79.7 N at 20.06 m/s at the WOT equilibrium of 6,236 rpm,
     which is T/W 0.156 — -0.144 against the gate, a 48% shortfall.
     The best case anywhere in the trade was 0.165.
     Layer 1's own estimate came from an actuator disc with a figure of merit
     of 0.65 evaluated at V = 0; the BEMT figure of merit at the static point
     is 0.473, because a fixed-pitch cruise propeller is deeply stalled
     there. That is the whole discrepancy.

     THIS IS NOT NECESSARILY A FAILURE OF THE AIRCRAFT — it may be a failure
     of the gate. T/W >= 0.30 is a conventional-takeoff rule; a catapult
     launches at 1.2 Vs and the aeroplane is already flying. The physical
     requirement is a positive, adequate climb gradient at release:
        thrust at release 79.7 N, drag 37.1 N, excess 42.5 N
        climb gradient 0.083 = 4.8 deg, rate 1.67 m/s
        best rate of climb 1.68 m/s at 21 m/s, sea level
     REQUIREMENT: adopt a climb-gradient gate in place of the static T/W gate
     and state its number. A conventional light-aircraft minimum is a 4%
     gradient one-engine-inoperative, which does not apply to a single; for a
     catapult-launched UAV over unknown terrain a defensible figure is a
     climb gradient >= 0.08 at release at MTOW on a 35 C day — layer 1 has
     since adopted exactly that as CAT_CLIMB_GATE, so it is imported here
     rather than restated. This propeller
     gives 0.083 on a standard day and that margin must be re-checked hot
     and high, which this module has not done.

  R-PROP-5  THE DESIGN CRUISE SPEED CLOSES AT THIS MASS — RESOLVED
     THIS WAS THE HEADLINE FAILURE OF THIS MODULE AND IT IS NOW CLOSED,
     by option (a) below and by nothing this module did to the propeller.
     fischer26m_sd.py no longer carries a typed cruise speed: it imports
     pd.V_CRUISE_DESIGN, which layer 1 DERIVES as 0.90 Vh at 52.22 kg
     (26.82 m/s), and this module's own searched best-range speed
     is 26.82 m/s — 0.00% away from it. The
     requirement and the aeroplane converged; the propulsion did not move.
     At the design point the aeroplane holds 26.82 m/s at 3,000 m on
     0.926 of the throttle range — 7.4% in hand — and the
     mission closes there: radius 229 km.
     WHAT REMAINS OPEN is the size of that margin, not its sign:
       maximum level speed at MTOW                29.51 m/s  (+2.69 m/s)
       heaviest mass holding 26.8 m/s             61.97 kg  (+9.74 kg)
       highest altitude holding 26.8 m/s          3,896 m   (+896 m)
       service ceiling at MTOW                    3,090 m   (+90 m)
       all four are MARGINs against the design point.
     The altitude row used to read 2,999 m — a 1 m shortfall — and it
     was an artefact of a search bracket that could not return an answer
     above the cruise altitude (ALT_SEARCH_CEILING). Corrected, the
     aeroplane holds the design cruise speed 896 m above the cruise
     altitude. The BINDING number here is the service ceiling (+90 m at
     0.5 m/s of climb), NOT the cruise speed, and that is a
     different requirement with a different owner — see R-PROP-4.
     KEPT FOR THE RECORD, because the option list is what closed this:
       a) re-issue the cruise requirement at the searched best-range speed,
          26.82 m/s at 3,000 m. Costs nothing, closes today, and is what
          section 8 reports the radius at. It is a change to the SPEC.  ADOPTED:
          layer 1 derived Vc to 26.82 m/s and this is that speed to
          0.00%. THIS IS THE OPTION THE PROGRAMME TOOK.
       b) cruise lower. 26.8 m/s is available up to 3,896 m at MTOW; below that the
          aeroplane is faster but burns more, and the survivability case for
          3,000 m is not this module's to overturn.
       c) take mass out — NOT NEEDED: the design speed is held at 52.22 kg and
          stays held up to 61.97 kg, i.e. +9.74 kg of growth before it is not.
       d) change the propeller. The 2.2:1 geared 860 mm candidate from the
          trade in section 2 holds 30.46 m/s at MTOW and its mission DOES close at
          the design 26.8 m/s: radius 210 km, against 229 km for the adopted
          propeller at 26.82 m/s.
          NOT NEEDED, AND NOT ADOPTED. The direct drive holds the
          design cruise speed itself, so the gearbox would buy 0.55 kg and
          +8% of the radius for a speed the aeroplane already has.
          What the geared candidate still buys is TOP speed (30.46 against
          29.51 m/s), which no requirement in this package asks for.
       e) more installed power. At the design point the throttle is
          0.926, i.e. +7.4% in hand; the binding number is the ceiling, not
          the speed. A 0.5 m/s service ceiling 90 m above the cruise altitude
          is not a design, it is a coincidence, and it is the reason this
          requirement is closed on speed and STILL OPEN on altitude margin.
     THE RADIUS AT THE DESIGN POINT MAY NOW BE PUBLISHED, and it is
     229 km. This paragraph used to end 'no radius may be
     published at this speed, because there is not one'. There is one.

  R-PROP-4  WHAT IS STILL NOT ANSWERED HERE
     - blade structural design: centrifugal root stress, 1P bending, whirl mode
     - propeller-airframe interference: the slipstream over a 0.43 m wide nose
     - installed cooling drag and the actual cowl exit, which layer 1 allows at 6%
     - hot-day and high-altitude launch cases at maximum load-out
     - acoustic measurement against an acoustic requirement that does not yet exist
     - torsional vibration of the crank-propeller system and its critical speeds
     - windmilling drag after an engine failure, which sizes the glide

========================================================================================
UPSTREAM FINDING — defects in layers 1 and 2, not fixed here by design
========================================================================================
  This section is re-adjudicated on every run against the CURRENT layers 1
  and 2, not against the versions this module was first written on. Layer 1
  has since absorbed most of what was written here; those entries are kept,
  marked CLOSED, and the closure is verified by code rather than asserted, so
  that a regression upstream re-opens them automatically. What is left OPEN
  is what still contradicts layer 1 today.

  CLOSED — verified against the current fischer26m_pd.py

  UF-1  ENG_BSFC_PARTIAL was 0.460 'ASSUMED at ~50% load'.  [CLOSED]
        Layer 1 now carries ENG_BSFC_PARTIAL = 0.369 kg/kWh from this
        module's Willans line and keeps the old figure as ENG_BSFC_CONS = 0.460,
        publishing the mission as a band between them. That is the right
        treatment. But see UF-9: the value it imported is now stale.

  UF-2  eta_prop was a flat 0.72 retyped at six sites.  [CLOSED]
        Layer 1 now carries ETA_PROP = 0.781 (this module's BEMT
        answer) and ETA_PROP_L1 = 0.72 (its own), both as
        importable constants — which is why this file can name layer 1's
        historical assumption without retyping it. See UF-9.

  UF-3  the alternator was never charged to the crankshaft.  [CLOSED]
        This was recorded here as the largest single error in the package and
        layer 1 has fixed it: P_ACCESSORY = ELEC_STEADY_W / ALT_ETA = 388.7 W
        of shaft power, charged in prop_match, in the range integral and in
        the climb. That is 20% of everything the engine can make at
        3,000 m, and section 8 shows what it does to the mission.
        DEFECT IN THIS FILE, now fixed, recorded because it was the same
        class of error: an earlier revision of fischer26m_prop.py rebuilt the
        accessory load locally from the three integers layer 1 used to print
        inside performance_report() — 161 W at a 0.55 chain, 292.7 W
        of shaft power. Layer 1's budget has since been rebuilt from `sys` and
        `dyn` and is 213.8 W (190.8 W of equipment + 23.0 W of actuation),
        so the local copy was 96.0 W light. It is imported now. A copied number
        does not stay right; that is the whole premise of this package.

  UF-5  weights() returned the item total with the fuel still in it.  [CLOSED]
        The tuple unpacking rebound `_` three times so the fuel test never
        fired. Running it now: weights() = 33.62 kg against 33.62 kg computed here
        the long way — they agree.

  UF-6  FUEL_MASS retyped as a bare 4.60 at six sites.  [CLOSED]
        fischer26m_pd.py:195 defines FUEL_MASS = 4.60 kg and the
        sites that used to retype it now reference it. By inspection of the
        current file; this module has no way to prove a negative in code.

  UF-7  the electrical load list was a literal inside a print().  [CLOSED]
        It is now ELEC_LOADS / ELEC_STEADY_W / ELEC_SURGE_W / ALT_ETA /
        ALT_RATING_W at module scope, which is what made UF-3's fix possible
        here. Layer 1's alternator requirement is ALT_RATING_W = 389 W and the
        shaft load this module charges is 388.7 W — -0.1%, i.e. the same number.

  UF-10 THE DESIGN CRUISE SPEED [CLOSED]   layer 2's V_CRUISE = 26.82 m/s at 3,000 m
        WAS the headline finding of this module: at the re-baselined mass
        the aeroplane could not hold the 30 m/s layers 1-2 then published.
        It is CLOSED, and not by this module: layer 2 stopped typing a
        cruise speed and now imports pd.V_CRUISE_DESIGN, which layer 1
        DERIVES as 0.90 Vh. The finding did its job — the
        requirement moved to the aeroplane instead of the other way round.
        VERIFIED AGAINST THE CURRENT LAYERS, not asserted:
          maximum level speed at MTOW, 3,000 m           29.51 m/s
          the design cruise speed it must exceed         26.82 m/s
          throttle needed to hold it                     0.926
          highest altitude it is available at            3,896 m
          heaviest mass it is available at               61.97 kg
        A radius, an endurance and a cruise BSFC MAY be published at
        26.82 m/s at 3,000 m. This entry used to forbid it.
        WHAT IS NOT CLOSED, and is a different requirement: the service
        ceiling is 90 m above the cruise altitude on a STANDARD day, and
        no hot-and-high case is run anywhere in this package. See R-PROP-4.


  OPEN — still contradicts layer 1 as it stands today

  UF-4  fischer26m_pd.py:803  `return T_cruise, T_static_ideal * 0.65`
        A figure of merit of 0.65 at V = 0 overstates a fixed-pitch
        propeller pitched for cruise. For the adopted 610 mm disc layer 1's
        expression gives 115.5 N; BEMT at the WOT static equilibrium gives
        97.4 N (-16%), figure of merit 0.473, with 17 of 24 annuli
        stalled. At the actual launch speed of 20.06 m/s the thrust is
        79.7 N and T/W is 0.156 against layer 1's stated gate of 0.30;
        the best anywhere in the trade is 0.165. See R-PROP-3. Layer 1 has
        adopted this module's climb-gradient gate (CAT_CLIMB_GATE = 0.08),
        which is the right answer, but the 0.65 FoM is still in prop_match().

  UF-9  fischer26m_pd.py:752-759  layer 1 imports THIS module's answers as
        literals, and they are now stale. NEW, and it is a two-way defect.
        ETA_PROP = 0.781, ENG_BSFC_PARTIAL = 0.369 and ENG_CRUISE_LOAD_FRAC =
        0.82 are attributed in their own comments to `prop` at the cruise
        point. They were computed at the 40.67 kg baseline. At the re-baselined
        52.22 kg the configuration trade — which is itself a function of
        the mass, through the thrust the propeller is designed for — selects a
        610 mm disc, and the cruise point has moved with it:
                                              pd carries  this module     delta
          eta_prop at the cruise point             0.781        0.760     -2.7%
          BSFC at the cruise point                 0.369        0.361     -2.0%
          engine load fraction                      0.82         0.91    +10.7%
        The load fraction is the one that matters: layer 1 states 82% of
        available power at the cruise point. This module computes 91%,
        which is 9% INSIDE what the engine has — a cruise condition, and the
        margin the design point actually carries. This line used to read
        'more than the engine has' beside a figure below 1.00, which is the
        defect this package exists to stop: a verdict typed instead of tested.
        CORRECTED: eta 0.760 and BSFC 0.361 kg/kWh, both at 26.8 m/s at
        3,000 m at 52.22 kg, which is a condition the aeroplane can hold.

  UF-11 fischer26m_sd.py:40  MTOW is computed correctly and then annotated
        `# 40.67 kg` in the same line. It evaluates to 52.22 kg.
        Cosmetic, and exactly the class of stale hand-written number the
        package forbids: a reader who trusts the comment is wrong by +11.55 kg.

  UF-8  fischer26m_pd.py:1030  climb.  [PARTLY CLOSED]
        The two errors this module reported have been fixed: layer 1 now
        computes Pa = (power_available(h) - P_ACCESSORY) * ETA_PROP, deducting
        the accessories and using the BEMT efficiency. Two remain: the climb
        is still flown at a fixed C_L = 0.9 rather than at the best-rate speed,
        and the power is still taken at the RATED speed rather than at the
        speed the propeller actually turns. Decomposed at sea level, each
       correction added to the one above it, at 52.22 kg:
                                                                RoC m/s    delta
          layer 1 as it stands today                               2.27
          + real climb efficiency 0.693, not 0.781                 1.86    -0.41
          + engine power at the actual 6,202 rpm, not rated        1.84    -0.02
          + flown at best-rate 21.4 m/s, not C_L 0.9's 19.3 m/s     1.68    -0.16
        All three remaining corrections push the same way, and the largest is
        the efficiency: 0.781 is the CRUISE value and the propeller is nowhere
        near its design advance ratio in the climb, where it makes 0.693. A
        single flat efficiency cannot be right in both places.
        CORRECTED CLIMB AND CEILING at 52.22 kg:
            altitude   layer 1 RoC   this module    delta
                   0          2.27          1.68     -26%
               3,000          0.79          0.53     -33%
        Time to climb to 3,000 m is 49.2 min burning 0.65 kg,
        against layer 1's 17.0 min and 0.31 kg at the old baseline.
        Service ceiling (0.5 m/s) 3,090 m, absolute ceiling 4,426 m — i.e.
        90 m of service-ceiling margin over the cruise altitude the mission
        is flown at. Layer 1 quotes the engine's 20,000 ft datasheet ceiling;
        that is the ENGINE's ceiling, not the aeroplane's, and the aeroplane
        runs out first by a wide margin.

  NOT A FINDING, recorded so it is not re-discovered: layer 2 is untouched
  by all of this. Its loads, spar, stability and separation results depend on
  mass, geometry and the drag polar, none of which this module changes.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * engine torque-curve SHAPE
      ASSUMED. Rated power and rated speed are the manufacturer's; the curve between
      them is fixed by stating that power peaks at rated speed and torque at 75% of
      it. That 75% is the assumption. R-PROP-1(a) replaces it with a dyno sheet.
  * fmep 1.00 bar at rated, 50% of it speed-proportional
      ASSUMED. It sets the indicated efficiency (0.294) and therefore the whole
      part-load BSFC curve. A motoring test measures it directly — R-PROP-1(c).
  * the published 0.340 kg/kWh sits at the RATED point
      ASSUMED placement. Manufacturers often publish the best-island figure instead,
      which would make this model pessimistic at cruise. The sensitivity table spans
      both readings.
  * alternator + regulator chain efficiency 0.55
      ASSUMED — and NOT assumed here: it and the 213.8 W electrical load are
      imported from layer 1, which derives them from `sys` and `dyn`. Together they
      charge 389 W to the crankshaft, which is 20% of everything the engine makes at
      3,000 m and is the single largest term in the mission. Measured by
      R-PROP-1(d).
  * Clark-Y section, low-Reynolds drag rise
      The reference data (NACA TR-502) is measured; the Reynolds scaling below Re
      2e5 and the 0.15-per-decade C_l,max loss are ASSUMED shapes taken from the
      character of the UIUC low-Reynolds data, not fitted to a specific set.
  * post-stall section model
      Flat-plate (Viterna-style) blend over 6 degrees. It governs the static and
      launch points, where most of the blade is stalled, and it is the least
      trustworthy part of the aerodynamic model.
  * hub cut-out at a fixed fraction of radius, and no spinner blockage model
      ASSUMED geometry. Real spinner and root fairing effects are one of the reasons
      BEMT runs optimistic; the 0.05 efficiency allowance in R-PROP-2(b) is where
      that is carried.
  * belt reduction: 0.97 efficient, 0.55 kg installed
      ASSUMED. Both feed the drive-ratio trade directly; the conclusion (direct
      drive wins on range) survives a wide range of both, but the margin does not.
  * ground run 10 min at 30% load before launch
      ASSUMED. Layer 1 allows a flat 0.10 kg for the same leg; this model computes a
      smaller number, and the difference is not material.
  * no descent credit
      Descent fuel and the ground it covers are both ignored, which is conservative
      for range and slightly optimistic for endurance.
  * BEMT is a design tool, not a measurement
      Near the design advance ratio it is good to a few percent. At J = 0 it is not:
      measured static thrust for propellers of this class typically falls 5-15%
      below it. Both are stated where they are used.

========================================================================================
SELFCHECK
========================================================================================
  [ok] the altitude search returns the aeroplane's answer, not its bracketmax_alt_at_speed hit the ...
  [ok] the altitude at which Vc is held is at or below the absolute ceilinglevel flight at 26.82 m/s...
  [ok] annulus momentum balance, thrust                          40.404620 vs 40.404622 N
  [ok] annulus momentum balance, torque                          2.274761 vs 2.274760 N.m
  [ok] all annuli converged at the cruise point                  0 annuli
  [ok] inviscid BEMT never beats the actuator disc               c x0.30: 0.95182 <= 0.96580
  [ok] inviscid BEMT never beats the actuator disc               c x0.10: 0.98262 <= 0.98808
  [ok] inviscid BEMT never beats the actuator disc               c x0.03: 0.99354 <= 0.99654
  [ok] BEMT -> actuator disc as loading -> 0                     eta/eta_ideal = 0.99698 a...
  [ok] the limit is approached monotonically                     0.98553 < 0.99448 < 0.99698
  [ok] eta = 0 at J = 0                                          eta 0.000e+00
  [ok] static thrust is positive                                 91.18 N
  [ok] static power is positive                                  2185.2 W
  [ok] eta = 0 at the zero-thrust advance ratio                  J0 0.7127, T -0.0000 N
  [ok] C_P > 0 at J 0.0                                          CP 0.01661
  [ok] C_T > 0 at J 0.0                                          CT 0.04581
  [ok] 0 <= eta < 1 at J 0.0                                     eta 0.00000
  [ok] C_P > 0 at J 0.1                                          CP 0.01816
  [ok] C_T > 0 at J 0.1                                          CT 0.04774
  [ok] 0 <= eta < 1 at J 0.1                                     eta 0.26279
  [ok] C_P > 0 at J 0.2                                          CP 0.01964
  [ok] C_T > 0 at J 0.2                                          CT 0.04748
  [ok] 0 <= eta < 1 at J 0.2                                     eta 0.48356
  [ok] C_P > 0 at J 0.3                                          CP 0.02060
  [ok] C_T > 0 at J 0.3                                          CT 0.04442
  [ok] 0 <= eta < 1 at J 0.3                                     eta 0.64683
  [ok] C_P > 0 at J 0.4                                          CP 0.01959
  [ok] C_T > 0 at J 0.4                                          CT 0.03657
  [ok] 0 <= eta < 1 at J 0.4                                     eta 0.74680
  [ok] C_P > 0 at J 0.5                                          CP 0.01615
  [ok] C_T > 0 at J 0.5                                          CT 0.02558
  [ok] 0 <= eta < 1 at J 0.5                                     eta 0.79207
  [ok] C_P > 0 at J 0.6                                          CP 0.01089
  [ok] C_T > 0 at J 0.6                                          CT 0.01389
  [ok] 0 <= eta < 1 at J 0.6                                     eta 0.76526
  [ok] 0 < Prandtl F <= 1                                        r 0.051, F 0.5320
  [ok] 0 < Prandtl F <= 1                                        r 0.181, F 0.9376
  [ok] 0 < Prandtl F <= 1                                        r 0.300, F 0.2201
  [ok] tip loss bites at the tip, not mid-span                   0.3913 vs 1.0000
  [ok] Buhl branch inverts to the induction it was built from    F 0.6, a 0.45, got 0.450000
  [ok] Buhl branch inverts to the induction it was built from    F 0.6, a 0.6, got 0.600000
  [ok] Buhl branch inverts to the induction it was built from    F 0.6, a 0.8, got 0.800000
  [ok] Buhl branch inverts to the induction it was built from    F 0.9, a 0.45, got 0.450000
  [ok] Buhl branch inverts to the induction it was built from    F 0.9, a 0.6, got 0.600000
  [ok] Buhl branch inverts to the induction it was built from    F 0.9, a 0.8, got 0.800000
  [ok] Buhl branch inverts to the induction it was built from    F 1.0, a 0.45, got 0.450000
  [ok] Buhl branch inverts to the induction it was built from    F 1.0, a 0.6, got 0.600000
  [ok] Buhl branch inverts to the induction it was built from    F 1.0, a 0.8, got 0.800000
  [ok] WOT power peaks at rated speed                            
  [ok] WOT power at rated speed = layer 1's sea-level power      2799.998611 W
  [ok] layer 1's sea-level lapse returns the rated power         2799.9986 W
  [ok] torque peaks where the shape was told to put it           0.750 vs 0.75
  [ok] BSFC at the rated point equals the published figure       0.340000000 vs 0.34
  [ok] zero brake power burns no fuel                            
  [ok] BSFC falls monotonically with load                        load 0.2: 0.5604
  [ok] BSFC falls monotonically with load                        load 0.4: 0.4227
  [ok] BSFC falls monotonically with load                        load 0.6: 0.3767
  [ok] BSFC falls monotonically with load                        load 0.8: 0.3538
  [ok] BSFC falls monotonically with load                        load 1.0: 0.3400
  [ok] indicated efficiency exceeds brake efficiency             0.2939
  [ok] absorbed power equals available power at the equilibrium  V 20.1: 2397.79 vs 2397.84 W
  [ok] absorbed power equals available power at the equilibrium  V 26.8: 1578.25 vs 1578.25 W
  [ok] the level-flight point actually makes the thrust it needs 38.8516 vs 38.8510 N
  [ok] propulsive power closes: eta = T V / P_shaft_prop         
  [ok] mission fuel legs sum to the fuel loaded                  4.600000 vs 4.600000 kg
  [ok] cruise fuel is positive                                   2.945 kg
  [ok] the mission closes at the achievable cruise speed         V 26.8 m/s: None
  [ok] a closed mission has a positive radius                    228.7 km
  [ok] radius_km agrees with radius_m when the mission closes    
  [ok] a mission that cannot be flown does not close             V 36.7 m/s
  [ok] a mission that does not close states why                  cruise: power-limited at 3
  [ok] a mission that does not close reports no radius at all    must be None, not 0.0
  [ok] the ladder's percentage guard survives a non-closing rung —
  [ok] max level speed and mission closure are the same statementV_max 29.72 at 51.11 kg
  [ok] the aeroplane gets slower as it gets heavier              29.51 at 52.22 kg
  [ok] the accessory load is layer 1's, not a local copy         388.73 W
  [ok] the ceiling is above the altitude the climb reaches       4,426 m
  [ok] the service ceiling sits below the absolute ceiling       
  [ok] radius increases with propeller efficiency                169.7 -> 230.5 km
  [ok] radius decreases with BSFC                                243.3 -> 136.8 km
  [ok] charging the accessory load cannot increase the radius    163.0 < 233.2 km
  [ok] a zero-thrust requirement designs no blade                must return None, not a b...
  [ok] the constant-pitch fit matches Betz at the fit radius     |error| at 0.75 R = 0.000...
  [ok] the twist error changes sign at the fit radius            inboard >= +0.054, outboa...
  [ok] the smallest station error brackets the fit radius        station 17 (0.7698 R), br...
  [ok] the twist error grows away from the fit radius            0.0254 < 0.1043 deg
  [ok] geometric pitch is positive and physical                  P/D 0.675
  87 assertions, all passed.

========================================================================================
WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT
========================================================================================
  - CLOSED: a real propeller, designed and mapped — items 2 of the completion status
  - CLOSED: a partial-load fuel model with a stated anchor — item 3
  - OPEN, and now quantified: the dyno map itself (R-PROP-1)
  - OPEN, and now quantified: the propeller whirl-rig test (R-PROP-2)
  - OPEN, AND STILL A FAILURE: the launch thrust gate. T/W is 0.156 at the WOT
    equilibrium against layer 1's 0.30 gate — -48%. It does NOT close and it is not
    closed by anything in this revision (R-PROP-3)
  - OPEN: blade structural design, installation, cooling, torsional vibration (R-PROP-4)
  - OPEN: an acoustic requirement against which to judge the tip speed
  - CLOSED, AND IT WAS THE HEADLINE: the design cruise speed. 26.82 m/s at 3,000 m is
    held at 52.22 kg on 0.926 throttle (+7.4% in hand), and layer 1 now DERIVES that
    speed rather than publishing one (R-PROP-5, UF-10)
  - THE MISSION CLOSES, at 26.82 m/s: radius 229 km, 4.74 h of cruise, 6.06 h aloft —
    and it also closes at the design cruise speed, 229 km
  - OPEN, AND THE BINDING MARGIN NOW: the service ceiling is 90 m above the cruise
    altitude on a STANDARD day, and no hot-and-high case is run in this package
  - NOT TOUCHED: layers 1 and 2, whose defects are listed as findings rather than edits
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
