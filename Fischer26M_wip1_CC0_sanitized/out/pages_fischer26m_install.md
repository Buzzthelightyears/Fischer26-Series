<a id="fischer26m-install"></a>
<!-- page: /chapters/fischer26m-engine-installation.html | slug: fischer26m-engine-installation -->

```yaml
id: "F.M-IN"
title: Fischer 26-M — Engine Installation
cluster: FISCHER26
source: /chapters/fischer26m-engine-installation.html
depends_on: ["F.M-PD", "F.M-SD", "F.M"]
related: ["F.BM", "F.B", "F.1"]
influences: ["F.M-PD", "F.M-SD"]
status: reference
trl: 2
```

## Fischer 26-M — Engine Installation

*Source page:* `/chapters/fischer26m-engine-installation.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-IN

*Summary:* Engine mount and load path, vibration isolation, cooling airflow and cooling drag, exhaust and thermal clearance, fuel system under g, and the mass and CG consequence of all of it. Computed by `fischer26m_install.py`; this page is generated from it.

> **KEY TAKEAWAY:** The installation closes, but not where anyone would have guessed. The mount **is not a strength problem** — the smallest bolt in the standard range passes every ultimate case, and what actually sizes the joint is preload retention in a composite firewall sitting at 95 °C. The isolator **cannot do both jobs**: soft enough to clear the 30 Hz idle order means 98% shear strain at ultimate, so the snubber picks the load up at **3.56 g** and the isolation stops working inside the flight envelope. Air cooling **does not close in the climb** — at best-climb speed on a +55 °C day the head runs 295 °C against a 200 °C limit — and the fix is a power schedule, not a radiator. The fuel pickup **uncovers at any negative g**, which layer 2's envelope reaches at -3.12 g, and the fix is a 100 mL collector. And the 2.36 kg the installation weighs is **already in layer 1's weight statement** — `pd.M_ENG_INSTALL` and `pd.M_FUEL_SYS` *are* this module's totals, so the residual it adds at the 52.22 kg re-baseline is -4.5 g and nothing else.

### 1. The mount — and what really sizes it

The four firewall bolts carry 4.15 kg of engine, propeller, exhaust and mount hardware whose CG sits 143 mm forward of the bolt plane. Eight ultimate cases were run: layer 2's gust-critical ±n, the catapult stroke, gyroscopic and peak torque reaction at rated power, static thrust, the CS-VLA 561 crash factors, and the 10 g airbag touchdown layer 2's recovery section sizes to.

| Ultimate case | T/bolt (N) | V/bolt (N) | governing MS |
|---|---|---|---|
| A  flight +n ultimate (gust) | 112 | 106 | 82.6 |
| B  flight -n ultimate (inverted) | 82 | 83 | &gt;99 |
| C  catapult stroke + full power | 47 | 50 | &gt;99 |
| D  gyroscopic + peak torque | 86 | 94 | 94.4 |
| E  static thrust (tie-down) | 48 | 50 | &gt;99 |
| F  crash fwd 9 g (CS-VLA 561b) | 113 | 0 | 89.1 |
| G  crash side 3 g + down 6 g | 127 | 73 | 79.4 |
| H  airbag touchdown, down 10 g | 145 | 102 | 69.1 |

Governing case **H  airbag touchdown, down 10 g** at MS 69.14. Those margins are the finding, not the achievement. A 4.15 kg engine on a 52.2 kg aircraft produces 407 N in its worst case, shared four ways; the smallest bolt in the standard metric range that still passes everything is **M3**, at MS 17.7. Publishing MS 69 as though it demonstrated something would be exactly the habit this package exists to break.

**The bearing allowable was wrong, and it is now layer 2's.** This module published those bearing margins against 350 MPa — a *prepreg* figure — for a wet-laid bulkhead, in a package whose layer 2 knocks wet layup down to 340 MPa in compression and publishes `SIG_BRG_WET` = 250 MPa on the same basis. The constant is now imported, not typed. Bearing margin is *linear* in the allowable, so every (1+MS) falls by exactly 0.714: the worst bearing margin goes MS 117.4 → **MS 83.6**. **No margin goes negative** — bearing alone needs 0.071 mm of laminate against the 6 mm assumed — the bolt selection is unchanged, and the governing case is still pull-through. (The build audit quotes the optimism as 1.18×, which is the *square root* of the ratio; on a margin the honest figure is 1.40×. That is logged as an upstream finding against the audit, not edited.)

**And it agrees with `lam` §6.2.** `lam` owns the laminate: it reads *these* loads and sizes the bolt pad on bearing, bypass and pull-through together. Its published row for this joint is M3 through a 2.37 mm pad at e/D 4.8, D/t 1.27, MS_brg 9.02, MS_byp 8.09, interaction R = 0.21 — against the same 250 MPa allowable this module now imports. Two differences remain and neither is a disagreement: the 6 mm here is an ASSUMED *bulkhead* gauge while `lam`'s 2.37 mm is the *pad* the load actually needs, and this module checks bearing and pull-through only — bypass is the larger contributor to `lam`'s interaction ratio, and `lam` owns the open-hole allowable it needs.

**Three things do size the joint, and all three are computed.**

*Shaking force.* A single cylinder cannot be balanced in both directions at once. Bore and stroke follow from the 50 cc displacement at 39.9 mm square; the reciprocating mass computes to 81 g from stated piston, pin, ring and rod geometry. After a 50% crank balance factor the residual primary is **374 N at 108 Hz** — 9.2× the mounted weight — with an unbalanceable secondary of 214 N at 217 Hz. Rigidly bolted, that would be the design case. Through the isolators it arrives at the firewall as ±6.4 N.

*Fatigue.* 108 Hz is 0.39 million cycles an hour and 78 million over a 200 h life. That is an infinite-life problem, not an ultimate-strength one. With the isolators fitted the alternating bolt stress is 0.02 MPa against a 245 MPa rolled-thread endurance limit — provided the joint never separates.

*Preload, and its retention.* 75% of proof gives 6.11 kN per bolt at 7.3 N·m dry, 42× the worst bolt tension against a 1.5× requirement. But the clamp bears 27 MPa on a laminate at 95 °C, against a resin whose glass transition is 65 °C. A wet-laid laminate under sustained through-thickness clamp at that temperature creeps and the preload bleeds off. **Steel compression bushings at every bolt, so the clamp path is metal-to-metal, plus prevailing-torque nuts.** That is the most likely in-service failure of this installation and it is a twenty-gram fix.

The out-of-plane mount moment, 58.1 N·m, is reacted as a couple over the 320 mm bulkhead depth — 0.18 kN per flange, 0.42 kN/m of running shear into the shell, 0.3 MPa against a 45 MPa allowable. That load path existed nowhere in layers 1 or 2.

### 2. Vibration — idle sizes the mount, and the snubber breaks the isolation

The forcing is the firing order at 1/rev, 30 Hz at idle to 108 Hz at rated, plus blade passing at 2/rev, up to 217 Hz. **Idle is the sizing case**, because that is where the frequency ratio is worst. Requiring the lowest rigid-body mode to clear idle by 3× fixes it at 10.00 Hz, which fixes the isolator shear rate at 8.63 kN/m. The compression rate that geometry then *has* — 30.45 kN/m — is computed from the bonded-pad shape factor (0.30), not assumed as a ratio.

| Rigid-body mode | Hz |
|---|---|
| vertical / pitch, lower | 10.00 |
| vertical / pitch, upper | 25.83 |
| lateral / yaw, lower | 10.88 |
| lateral / yaw, upper | 29.36 |
| axial (fore-aft) | 27.26 |
| roll about the crank axis | 16.86 |

The isolator plane sits 123 mm aft of the mounted CG, so bounce and pitch couple and the modes come out of a 2×2 generalised eigenproblem. That matters: the uncoupled bounce formula gives 14.51 Hz and hides the 10.00 Hz mode that actually governs.

**The isolator cannot carry the ultimate case.** Static deflection at 1 g is 1.18 mm, 10% shear strain. At 10.00 g ultimate it is 11.8 mm, **98% strain against a 75% design limit**. This is not a sizing error: a mount soft enough to isolate 30 Hz idle *cannot* also carry 10.0 g in one elastomer. The ultimate load goes through a snubber, gapped at 35% strain — 4.20 mm — which means **the snubber engages at 3.56 g and above that the mount is rigid**. Layer 2's positive limit is 4.72 g, so the isolation stops working well inside the flight envelope, at exactly the moment a gust is loading the airframe. Elastomer-faced snubbers, not metal-to-metal.

The resonance crossing is benign for a reason worth stating: isolation begins above a frequency ratio of √2, i.e. above 849 rpm, and below that the mount amplifies by up to 6.3×. But the shaking force goes as ω², so at 849 rpm it is only 6.4 N — 1.7% of the rated figure. **Every start and every shutdown crosses resonance, and it is survivable because the excitation is small there, not because the mount is clever.**

At cruise the transmitted fraction is 0.017. That is good isolation and it is beside the point for the payload, because an IMU does not care about force — it cares about acceleration at its own mounting point and about aliasing. Two requirements follow, neither of which appears anywhere in layers 1 or 2:

1. **The autopilot IMU needs its own isolation**, corner frequency below 36 Hz and above the airframe control bandwidth — a narrow window, and the usual cause of phantom attitude drift on small UAVs.
2. **Anti-aliasing is a hardware requirement.** Blade passing sweeps to 217 Hz; a gyro sampled at 433 Hz is exactly at Nyquist. Sample at ≥ 867 Hz with an **analogue** filter ahead of the ADC. A digital filter after the ADC does not fix aliasing.

### 3. Cooling — the climb corner does not close

Brake thermal efficiency is computed from the manufacturer's BSFC and layer 1's fuel LHV, not taken from a handbook: 0.952 kg/h of fuel is 11,371 W, of which 2,800 W is brake — **24.6%**. Heywood's four-stroke SI proportions then split the 8,571 W of waste into 3,673 W of exhaust enthalpy, **3,673 W to the fins**, and 1,224 W of radiation and oil. A loop-scavenged two-stroke sends more out of the exhaust port; on a two-stroke-weighted split the fin duty falls to 2,286 W. The four-stroke split is used as the design case because it is the conservative one, and the two-stroke figure is carried through the sensitivity.

The worst case is **not cruise**. Full power, low airspeed and hot air all coincide in the climb, and the design ambient is the engine's own published +55 °C limit. At the 17.6 m/s best-climb speed that is 167 Pa of dynamic pressure and 142 Pa of recovered ram. The duty needs 91.4 g/s of air for a 40 K rise, and an LMTD of 124 K at the 200 °C head limit means hA ≥ 29.6 W/K.

Of 56 fin geometries searched across a manufacturable band, 8 meet that duty; the one adopted is the cheapest in *pressure*, because pressure is what the aircraft cannot supply — 43 fins 35 mm tall at 2.0 mm gap, giving hA 31.5 W/K and **451 Pa of core pressure drop against 142 Pa available**.

**So it does not close.** The duct passes 38.1 g/s, 42% of what is needed, and the head metal reaches **295 °C against a 200 °C limit** — 95 K over. The duct is not undersized: there is no fin bank with enough surface to do the job that will also pass 91 g/s on 142 Pa. Three ways out, all costed.

**Climb faster.** The duct passes the required flow at 37.1 m/s — 2.11× best-climb speed and 1.13× VCmax. It exceeds VCmax, so at full power on a +55 °C day *this fix does not exist*. Rate of climb would fall from 2.62 to 0.38 m/s even at VCmax.

**Derate in the climb.**

| Power | Fin duty | Flow | Minimum speed | Envelope |
|---|---|---|---|---|
| 100% | 3,673 W | 91.4 g/s | 37.1 m/s | **outside** |
| 85% | 3,122 W | 77.7 g/s | 32.0 m/s | inside |
| 70% | 2,571 W | 64.0 g/s | 26.8 m/s | inside |
| 60% | 2,204 W | 54.8 g/s | 23.3 m/s | inside |

**Fit a coolant loop.** A liquid core breaks the link between heat-transfer surface and cylinder, so the face area is free and the face velocity — and hence ΔP, which goes as V² — falls to whatever the ram budget allows. Sized for the same duty at 105 °C coolant, the core is 509 cm² × 40 mm at 2.4 m/s face velocity and **13 Pa** — it closes with 129 Pa to spare. It costs 2.10 kg, which is 1.4× layer 1's entire installation allowance.

**Adopted: air cooling with a power schedule.** The liquid loop costs 2.10 kg on an airframe whose mass margin section 6 shows is already gone, and it adds coolant loss as a single-point failure to a single-engine aircraft with no diversion. The shortfall exists only at the simultaneous corner of full power, best-climb speed and +55 °C, and derating removes it for free. **The cost is operational and belongs in the flight manual: on a +55 °C day, climb at no more than 85% power; cylinder-head temperature is a required instrument with a 200 °C limit and an autopilot rollback above it.**

**Did the cruise case move when Vc did?** Yes, and the safe way. Layer 1 re-derived cruise from 30 to 26.82 m/s. On the same frozen duct, cruise shaft power falls 17% and the fin duty with it, which more than pays for the 11% loss of ram flow: the surplus ratio goes 1.16× → **1.24×** and head metal 108 → **96 °C**. Required cooling falls as roughly V³ through the power required while the ram flow the duct can pass falls only as V, so the cruise duct is *more* over-cooled at the lower speed. **The climb corner is untouched** — it is set by best-climb speed and full power on a hot day, neither of which is the cruise speed — so the 295 °C failure above stands. What the lower cruise speed does cost is the climb-faster fix: the minimum cooling speed is now 1.38× the cruise speed against 1.24× at 30 m/s.

**Cooling drag, checked against layer 1's assumption.** By the momentum method at cruise, D = 65.3 g/s × (26.8 − 10.3) = 1.08 N, giving CD_cool 0.00132 against the 0.00124 layer 1 assumed as 6% of the clean build-up — +7%. CD0 moves from 0.03102 to 0.03110, cruise L/D from 13.18 to 13.16, and Breguet range by **-0.2%**. Layer 1's allowance survives being checked, and that is the finding: no change to the drag polar is recommended. The caveat is the exit. The momentum method credits the full exit velocity; with no recovery at all the drag is the full ram drag, CD 0.00214, 1.7× the allowance. **Sealing the plenum is worth more than any fin detail on this page.**

One more consequence falls straight out of the heat balance: the cooling-air exit runs at 95 °C on the design day, and the bay ambient itself is 55 °C, both above the 45 °C service limit of a room-temperature-cured wet layup. See §4.

### 4. Exhaust

At rated power the engine passes 4.89 g/s of exhaust at **708 °C**. A tuned expansion chamber would have to return its wave inside the exhaust port's open period, which needs 1,265 mm — 55% of the entire fuselage length. Tuned pipes are a *low-rpm* engine's problem, because the length goes as 1/rpm. **Adopted: a compact expansion silencer** of 600 cm³ (75 mm × 136 mm), and the manufacturer's published 2.80 kW is read as being *with* its production silencer, so no tuned-pipe power credit is claimed.

Back pressure is 3.08 kPa, costing 16.7 W of pumping work — 0.60% of rated. That is the pumping cost only. On a two-stroke the real cost of back pressure is lost trapping efficiency, which no loss coefficient can predict; the requirement is a dyno run with the flight silencer fitted, accepting no more than 3% below the bare-port figure.

**The resin, not the pipe, is the binding constraint.** The tailpipe wall settles at 405 °C in the cooling exit stream and 520 °C in still air on the ground — the design case. Against an as-laid room-temperature-cured epoxy (Tg 65 °C, structural limit 45 °C) **no standoff works at all**: at infinite distance from the pipe the skin still sits at 58 °C, because the bay ambient alone exceeds the limit. The engine bay must be **post-cured** (80 °C for 8 h, Tg 105 °C, limit 85 °C) or built from something else. The operator's stated constraint was no autoclave and no oven, so **a hot box and a thermocouple for the nose section are now a tooling requirement** — a real, costed consequence of choosing this engine.

Against the post-cured limit, a bare pipe needs 317 mm of clear air — 0.99× the whole fuselage depth, so it cannot be installed anywhere. A 0.15 mm polished stainless shield floats at 284 °C and brings the standoff to **13 mm**, a 25× reduction. Ceramic-fibre blanket where the pipe crosses a frame, and route the tailpipe outside the cowl plenum — a hot pipe inside the cooling duct heats the cooling air before it reaches the fins. Note this is a steady-state result; the worst real case is a hot shutdown with no cooling flow, and that is a soak.

IR and acoustics are stated, not computed: a 520 °C pipe and a 95 °C cooling exit are the aircraft's two brightest features in the mid-wave band, and a single-cylinder two-stroke at 108 Hz is a strong tonal source, which carries and localises far better than broadband noise. Quantifying either needs a threat and a measured spectrum.

### 5. Fuel — the pickup uncovers at any negative g

4.60 kg of Jet-A at 804 kg/m³ is 5.72 L; thermal ullage from a 15 °C fill to a +55 °C bay is a computed 4.0%, giving a 5.95 L tank inside layer 1's 7.19 L volume allowance. The wing carry-through runs through the tank station, so it is two cells joined by a balance tube — 185 mm forward and 51 mm aft — and **the split is solved, not drawn, so the tank centroid lands on layer 1's fuel arm to 0.00 mm**. Layer 1's weight and balance is preserved by construction rather than by luck.

Head at the pump inlet was evaluated across the whole envelope, not at the cruise point. At 4.72 g the column gives 3.72 kPa. At layer 2's negative limit of **-3.12 g** — not the standard's −1.5 g, but what the wing can actually reach inverted at VCmax — the fuel is against the tank roof, the bottom pickup is in air, and the net head is -0.74 kPa. **No pump solves this.** Cavitation margin is 99 kPa, entirely comfortable, because Jet-A's vapour pressure is low; the failure mode is *ingestion*, and on a direct-injection engine an air slug is a flame-out.

The fix is small and the point of computing it is to show how small. Maximum fuel demand is 0.264 g/s, so a 30 s negative-g excursion at full power consumes 9.9 mL. A **100 mL collector tank** therefore runs the engine for 5.1 minutes with no supply at all, 10× the design excursion. Specified: bladder cells with flop-tube pickups, a 100 mL header isolated by a check valve, and a **positive-displacement** lift pump — a centrifugal pump loses prime on the first air slug and does not recover.

Line sizing turns out not to be the constraint. At 10× demand through a 4 mm bore the flow is laminar at Re 526 and the loss over 1.0 m is 0.838 kPa. The dirty filter, at 30 kPa, dominates the whole budget. Required pump delivery is **31.6 kPa at 3.3 mL/s**.

Three details that are cheap now and expensive later: the vent must have a float-operated rollover valve, because under negative g the fuel is against the roof and a roof vent siphons fuel overboard; each cell needs a low-point sump drain, because heavy fuel holds water and this aircraft launches from unimproved sites; and the tank is bladder-in-cavity rather than integral, because the recovery sequence puts the airframe on the ground under a parachute with a full reserve aboard and an integral composite tank in the crush zone splits. No fuel line may run through the recovery bay.

### 6. Mass and CG — already in layer 1's statement

| | Designed here | Carried by layer 1 | Residual |
|---|---|---|---|
| Engine installation | 1.523 kg | 1.527 kg (`pd.M_ENG_INSTALL`) | -0.0042 kg |
| Fuel system (dry) | 0.839 kg | 0.839 kg (`pd.M_FUEL_SYS`) | -0.0003 kg |
| **Total** | **2.362 kg** | **2.366 kg** | **-0.0045 kg** |

**This module adds nothing to the weight statement.** Layer 1's two rows are no longer the 0.85 and 0.60 kg placeholders this section was written to argue against — they *are* this module's totals, at this module's centroids. The residual of -4.5 g is the exhaust and cooling sizes being re-solved at the re-baselined operating point, and it is 0.19% of the mass carried. Adding the designed installation again is the cross-audit's **B3**, and `selfcheck()` now asserts that swapping layer 1's rows for this module's own design cannot move MTOW.

The argument that produced those rows still stands and is worth restating: the cowl and plenum alone are 0.53 kg because they have to enclose a 130 mm fin stack and duct 91 g/s of air; the silencer is 0.41 kg because it has to hold 600 cm³ in stainless. Neither is reducible by detailing.

| Release state | Mass (kg) | CG (% MAC) | Static margin |
|---|---|---|---|
| launch, full fuel, 4 stores | 52.22 | 29.5% | 15.2% |
| cruise, half fuel, 4 stores | 49.92 | 30.5% | 14.3% |
| aft pair released | 42.72 | 26.2% | 18.5% |
| all four released | 35.62 | 36.3% | 8.5% |
| recovery, reserve only | 34.22 | 37.4% | 7.4% |

MTOW is unchanged at 52.22 kg and the minimum static margin through the release sequence is **7.37%**, against layer 2's 5% criterion and an unchanged 44.8% MAC neutral point. The governing state is the last one — recovery on reserve fuel with all stores gone.

**What moved is the baseline underneath this module, not this module.** Layer 1 went 40.67 → 52.22 kg (+28.4%). Re-evaluating layer 2's own gust case at each: the design load factor at V_C falls from 5.42 to 4.72 g (-13.0%) because heavier wing loading *reduces* the gust increment, stall speed rises +13.3%, and launch energy rises +64.9%.

That last change reaches this file, because **the engine mount is sized by the largest inertia factor any case applies**. The ultimate flight factor fell 8.14 → 7.07 g, so the flight case now sits *third* behind the 10 g airbag touchdown and the 9 g CS-VLA crash case rather than second. The governing case is unchanged — the mount was never flight-sized — but the honest description of it has: this is a **landing and crash structure** with a flight case 1.41× inside it.

All of the installation mass is **forward**, which holds the CG forward and the static margin up (18.5% at the forward limit). At the old baseline that was an over-large margin to be spent; at 52.22 kg the aircraft is short of margin at the **aft** end (7.4% against a 5% gate), so re-opening the tail volume is no longer a saving — it is what the aft limit needs. Flagged for layers 1–2, not actioned here.

### 7. Upstream findings — reported, not edited

**`fischer26m_pd.py`, `weights()`.** The comprehension `sum(m for _, m, _, _ in MASS_ITEMS if not _startswith_fuel(_))` binds `_` three times, so the value passed to the test is the item's *note*, not its name. The test never fires and the fuel line is counted as empty mass: the function returns 33.62 kg where the correct empty is 33.62 kg, an error of 0.00 kg (+0.0%). It is not called anywhere, so nothing published today is wrong — it is a loaded gun in a file whose whole premise is that numbers are computed rather than copied. Correction: bind the name.

**`fischer26m_sd.py`, `MIN_PLY` defined twice.** Line 161 sets it to the wet-layup value with the comment "wet layup, not prepreg"; line 336 re-binds it to the prepreg value. Both are module scope, so the second wins and every use runs on prepreg gauge in a file whose material section explicitly rules prepreg out. The published cap ply count is 10.0 where the wet-laid figure is 10.0 — **+0% high**, in the unconservative direction for a shop counting plies onto a mould. The web lands on 1.20 mm either way because buckling drives it. Correction: delete line 336.

### 8. What this layer still does not close

A dyno run for partial-load BSFC, delivered power with the flight silencer, measured EGT and back pressure · a swing test for the engine inertias and a shaker test for isolator rate and loss factor, on which §§1–2 rest · a measured CHT in a hot-day full-power climb, the only honest source for the §3 power schedule · duct internal aerodynamics, baffle sealing and plenum leakage, which a one-dimensional pressure balance cannot see · the propeller map layer 1 also lacks · an IR and acoustic model against a stated threat · vibration qualification of the avionics tray, camera and masts against a *measured* spectrum · **fire: there is no firewall fire test, no detection and no extinguishing in this design, and the bay contains a 520 °C pipe and 5.7 litres of kerosene** · installation drawings, hose and harness routing, and an engine removal procedure.

### 9. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_install.py` and re-runnable. Methods are classical: elastic bolt-group analysis (Bruhn), CS-VLA 561 emergency-landing factors, rigid-body-on-springs with the coupled pairs solved as real eigenproblems (Den Hartog), Heywood's engine heat balance with the brake fraction computed rather than assumed, Shah & London and Dittus-Boelter for the fin passage with Blasius friction, the momentum method for cooling drag, Blair's wave round-trip for tuned length, and ASTM D1655 fuel properties. Three results are stated as **requirements with acceptance numbers, not margins** — the engine's rigid-body inertias, the isolator loss factor, and the cylinder-head temperature limit — because the honest source for each is a measurement on the actual engine. Every airframe number is imported from layers 1 and 2 rather than restated. No 26-M has been built, and no engine of this installation has been run.

<details>
<summary>Full calculator output</summary>

```

========================================================================================
0. DESIGN STATE — every airframe number below is imported, not restated
========================================================================================
  MTOW                         52.22 kg      (layer 1 mass items + stores)
  empty mass                   33.62 kg
  limit load factors           +4.72 / -3.12   (layer 2, gust- and inverted-stall-critical)
  ULTIMATE load factors        +7.07 / -4.68   (x1.5, STANAG 4703 UL2.3)
  Vs1 / Vc / VCmax / Vd      16.7 / 26.8 / 33.0 / 36.7 m/s
  engine                        2.80 kW @ 6500 rpm, 3.00 kg dry, 50 cc
  propeller                      610 mm dia, 0.45 kg with spinner, direct drive at 681 rad/s
  layer-1 mass line allows      1.53 kg 'engine installation' at x = 0.36 m
                                0.84 kg 'fuel system (dry)' at x = 0.80 m
  Section 6 checks the design below against both of those allowances.

========================================================================================
1. ENGINE MOUNT AND LOAD PATH
========================================================================================
  mounted assembly (everything the four firewall bolts carry)
     engine + ignition            3.000 kg   x 0.300 m   z -0.020 m
     propeller + spinner          0.450 kg   x 0.120 m   z +0.000 m
     exhaust, engine-mounted      0.407 kg   x 0.380 m   z -0.090 m
     isolators (4 off)            0.059 kg   x 0.420 m   z +0.000 m
     mount plate                  0.235 kg   x 0.430 m   z +0.000 m
     MOUNTED TOTAL                4.151 kg   CG x 0.297 m, z -0.0233 m
  firewall at x 0.440 m -> mounted CG is 143 mm FORWARD of the bolt plane
  bolt pattern  4 off at +-110 x +-100 mm, M6 A4-70 (Ftu 700 MPa)
  plate         6061-T6, 3.0 mm, 0.235 kg, bending MS +6.25

  RATES AND COUPLES THAT DRIVE CASE D
     propeller polar inertia         9.35 g.m^2   (rod idealisation, ASSUMED)
     max turn rate                   64.1 deg/s  at 33.0 m/s, n 3.89
     max pitch rate (pull-up)        49.2 deg/s  at 33.0 m/s, n 3.89
     gyroscopic couple, turn         7.12 N.m
     gyroscopic couple, pull-up      5.47 N.m
     mean shaft torque               4.11 N.m   peak x4.0 = 16.45 N.m (ASSUMED ratio)
     static thrust (SL, full)       115.5 N   cruise thrust 46.4 N
     catapult acceleration           4.57 g   (heaviest load-out, layer 2 stroke 5 m)

  MARGINS OF SAFETY, PER CASE  (M6 bolts, 6 mm laminate)
    case                              T/blt V/blt   MS_t   MS_s MS_cmb MS_brg MS_pth
    A  flight +n ultimate (gust)        112   106    >99    >99 +82.56 +83.56 +90.23
    B  flight -n ultimate (inverted)     82    83    >99    >99    >99    >99    >99
    C  catapult stroke + full power      47    50    >99    >99    >99    >99    >99
    D  gyroscopic + peak torque          86    94    >99    >99 +98.98 +94.42    >99
    E  static thrust (tie-down)          48    50    >99    >99    >99    >99    >99
    F  crash fwd 9 g (CS-VLA 561b)      113     0    >99    n/a    >99    n/a +89.14
    G  crash side 3 g + down 6 g        127    73    >99    >99 +90.78    >99 +79.36
    H  airbag touchdown, down 10 g      145   102 +95.95    >99 +73.57 +87.43 +69.14
    Loads in N per bolt. MS = capacity/load - 1, printed as >99 above 99 because a
    400x margin is not information. Combined uses (T/Tc)^2 + (V/Vc)^2 <= 1.
    n/a = the case applies no load in that mode, so no margin exists to quote.
    F: shear and bearing read n/a because the case is a pure axial pulse —
       Fy = Fz = 0 and no applied Mx, so every in-plane bolt component is identically
       zero (0 N per bolt). Forward is -x, so the whole 366 N reacts in
       TENSION (113 N per bolt) plus the 8.5 N.m offset couple. Nothing bears, nothing shears.
    GOVERNING CASE: H  airbag touchdown, down 10 g  at MS +69.14

  BEARING ALLOWABLE — CORRECTED (audit C9), AND WHAT IT COST
     Until this revision the MS_brg column above was computed against
     350 MPa — a PREPREG bearing figure — for a WET-LAID bulkhead, in a
     package whose layer 2 argues wet layup down to 340 MPa compression and
     publishes sd.SIG_BRG_WET = 250 MPa on that same knockdown. This file now
     IMPORTS that constant; nothing here types a bearing allowable.
     case                               brg MPa    MS @350    MS @250   1+MS x
     A  flight +n ultimate (gust)         2.957     +117.4      +83.6    0.714
     B  flight -n ultimate (inverted)     2.309     +150.6     +107.3    0.714
     C  catapult stroke + full power      1.375     +253.5     +180.8    0.714
     D  gyroscopic + peak torque          2.620     +132.6      +94.4    0.714
     E  static thrust (tie-down)          1.375     +253.5     +180.8    0.714
     F  crash fwd 9 g (CS-VLA 561b)          --        n/a        n/a       --
     G  crash side 3 g + down 6 g         2.025     +171.9     +122.5    0.714
     H  airbag touchdown, down 10 g       2.827     +122.8      +87.4    0.714
     Bearing margin is LINEAR in the allowable, so every (1+MS) falls by
     the ratio of the allowables, 0.714 = 1/1.40. The build audit quotes the
     optimism as 1.18x, which is the SQUARE ROOT of that ratio; the
     honest figure on a margin is 1.40x. See UPSTREAM FINDING 3.
     RESULT: NO MARGIN GOES NEGATIVE. The worst bearing margin on the
     corrected allowable is +83.6, and the laminate thickness bearing alone
     demands is 0.071 mm against the 6 mm assumed — a factor of
     85. The correction changes no design decision in this file:
     the bolt selection below is unchanged (bearing was never the
     governing mode) and the governing case is still H on pull-through.
     THAT IS THE POINT OF FIXING IT ANYWAY: a wrong allowable that
     happens not to bite here would have bitten in the first joint that
     was actually bearing-critical, and it had already propagated one
     layer past layer 2 before anybody noticed.

  AGREEMENT WITH `lam` SECTION 6.2 — the module that owns this pad
     `lam` reads THIS module's loads and sizes the pad on bearing,
     bypass and pull-through together. Its published row:
       M3 through a 2.37 mm pad, e/D 4.8, s/D 4.0, D/t 1.27  (geometry OK)
       MS bearing +9.02   MS bypass +8.09   MS pull-through +5.28
       bearing/bypass interaction R = 0.21   PASS
     ALLOWABLE: lam uses 250 MPa, this file now uses 250 MPa —
     THE SAME CONSTANT, and the disagreement is closed.
     WHERE THE TWO STILL DIFFER, AND WHOSE NUMBER TO PUBLISH:
       1. THICKNESS. T_FIREWALL = 6 mm here is an ASSUMED bulkhead gauge;
          lam's pad is 2.37 mm, sized from these very loads. On lam's pad
          the worst bearing stress is 15.0 MPa, MS +15.69 — still positive,
          but 2.5x the stress this file's assumed gauge produces. lam's is
          the number to publish for the PAD; 6 mm here is a build assumption
          about the bulkhead, and it is listed as one.
       2. BYPASS. This file checks bearing and pull-through only. Bearing
          alone is never the check on a laminate joint: lam's interaction ratio
          R = 0.21 is what closes it, and the bypass term is the larger
          contributor at MS +8.09. This module does not carry an open-hole
          tension allowable and does not invent one — lam owns it.
       3. GEOMETRY. lam's rule set is e/D >= 3, s/D >= 4, 0.5 <= D/t <= 3.0.
          The strength-minimum M3 — the bolt lam builds its pad around — through
          this file's 6 mm bulkhead gives D/t 0.50, EXACTLY ON the lower bound that band
          — below it the bolt bends inside the hole and the bearing stress is not
          uniform through the thickness, which is another reason the 6 mm gauge
          is a bulkhead assumption and not a pad design.
          — and lam's pad, at D/t 1.27, is inside it.
          The FITTED M6 through 6 mm gives D/t 1.00, also inside.
     CONCLUSION: the two modules now use one bearing allowable, one set
     of loads and one geometry rule set, and both say the firewall joint
     is not strength-critical. What sizes it is below, and it is heat.

  WHERE THE MOMENT GOES — bulkhead into shell
     governing mount moment          58.1 N.m
     reacted as a couple over the 320 mm bulkhead depth -> 0.18 kN per flange
     running shear into the shell    0.42 kN/m over 430 mm
     shell shear stress               0.3 MPa vs 45 MPa allowable   MS +158.99

  WHAT ACTUALLY SIZES THIS JOINT — and it is not strength
     The smallest bolt in the standard range that still passes every case above is
     M3, at MS +17.65. A 4.15 kg engine on a 52.2 kg aircraft simply does not
     generate enough static load to size a fastener: the worst case is 407 N
     total, shared by four bolts. Publishing MS +69 as though it were an achievement
     would be the kind of number this package exists to avoid. Three other things do
     size it, and all three are computed here.
     1. ENGINE SHAKING FORCE — a single cylinder cannot be balanced.
        bore = stroke 39.9 mm (square engine, ASSUMED), crank radius 20.0 mm
        reciprocating mass 81 g (piston + rings + pin + 1/3 rod, from stated geometry)
        primary 1/rev residual after 50% crank balance       374 N at 108 Hz
        secondary 2/rev, unbalanceable in a single           214 N at 217 Hz
        The primary alone is 9.2x the mounted weight. Rigidly bolted, that is the
        load case — which is why the mount is NOT rigidly bolted.
        Through the isolators it reaches the firewall as +-6.4 N.
     2. FATIGUE — 108 Hz is 0.39 million cycles per hour, 78 million in a
        200 h life. That is an INFINITE-LIFE problem: the alternating stress must sit
        below the endurance limit, not below the ultimate. With the isolators fitted the
        alternating bolt stress is 0.02 MPa against a 245 MPa rolled-thread endurance
        limit — 15,329x margin, PROVIDED the joint never separates. Preload is what
        guarantees that, and preload is the item that fails.
     3. PRELOAD AND ITS RETENTION
        preload 75% of proof = 6.11 kN per bolt, torque 7.3 N.m dry (K 0.20)
        separation margin over the worst bolt tension 42x, required 1.5x
        clamp bearing under a 18 mm washer 27 MPa on the laminate
        The engine bay runs at 95 C (cooling-air exit, section 3) against a resin Tg of
        65 C. A wet-laid laminate under sustained through-thickness clamp at that
        temperature CREEPS, and preload bleeds off. FIX: steel compression bushings
        through the laminate at every bolt so the clamp path is metal-to-metal, plus
        prevailing-torque nuts. This is the single most likely in-service failure of
        this installation, and it is a 20-gram fix.

========================================================================================
2. VIBRATION ISOLATION — and why idle, not cruise, sizes the mount
========================================================================================
  EXCITATION
     firing order      1/rev (two-stroke, one event per rev)
       idle   1800 rpm ->   30.0 Hz        rated 6500 rpm ->  108.3 Hz
     single-cylinder primary shaking force is also 1/rev and its secondary is 2/rev;
     a single-cylinder engine cannot be balanced in both directions at once, so 1/rev
     is unavoidable.
     prop blade passing 2/rev -> idle 60.0 Hz, rated 216.7 Hz

  ISOLATOR CHOSEN FOR THE IDLE CASE
     target: lowest rigid-body mode <= idle firing / 3 = 10.00 Hz
     shear rate per isolator         8.63 kN/m
     axial (compression) rate       30.45 kN/m   (shape factor S 0.30, COMPUTED not assumed)
     bonded pad                      14.2 mm dia x 12 mm, 15 g each

  RIGID-BODY MODES ON THE ISOLATORS (about the mounted CG)
     inertias Ixx   39.5 / Iyy   54.8 / Izz   46.0 g.m^2 — ESTIMATED (see below)
     isolator plane sits +123 mm aft of the mounted CG, so bounce and pitch COUPLE:
       vertical/pitch pair         10.00 and  25.83 Hz
       lateral/yaw pair            10.88 and  29.36 Hz
       axial (fore-aft)            27.26 Hz
       roll about the crank axis   16.86 Hz   <- the torque-reaction mode
     LOWEST MODE 10.00 Hz. An uncoupled bounce formula would have given 14.51 Hz
     and hidden the mode that actually governs.

  TRANSMISSIBILITY ACROSS THE RPM BAND  (zeta 0.08 ASSUMED, lowest mode 10.00 Hz)
        rpm  f_fire Hz   ratio   T_fire  f_blade Hz   ratio  T_blade   note
        600       10.0    1.00     6.33        20.0    2.00     0.35   AMPLIFIED
       1200       20.0    2.00     0.35        40.0    4.00     0.08   
       1800       30.0    3.00     0.14        60.0    6.00     0.04   
       2400       40.0    4.00     0.08        80.0    8.00     0.03   
       3000       50.0    5.00     0.05       100.0   10.00     0.02   
       4000       66.7    6.67     0.03       133.3   13.33     0.01   
       5000       83.3    8.33     0.02       166.7   16.67     0.01   
       6000      100.0   10.00     0.02       200.0   20.00     0.01   
       6500      108.3   10.83     0.02       216.7   21.67     0.01   
    Isolation begins only above a frequency ratio of sqrt(2) = 1.41, i.e. above
    849 rpm. Below that the mount AMPLIFIES, worst 6.33x at 600 rpm.
    The engine passes through resonance on every start and every shutdown — and it
    survives it for a reason worth computing rather than asserting. The shaking
    force goes as rpm^2 (section 1), so at 849 rpm it is only 6.4 N against
    374 N at rated — 1.7%. Amplified 6.3x, that is still 40 N. The crossing is
    benign because the EXCITATION is small there, not because the mount is clever;
    it remains a fatigue and a rattle case, not a non-event.

  DEFLECTION AND THE SNUBBER
     static, 1 g                    1.18 mm   shear strain 10%
     ultimate, 10.00 g                11.79 mm   shear strain 98% vs 75% design limit
     THE ELASTOMER CANNOT CARRY THE ULTIMATE CASE. It is 1.3x over its
     shear-strain limit, and this is not a sizing error — a mount soft enough to
     isolate 30 Hz idle CANNOT also carry 10.0 g. The two requirements are
     incompatible in one elastomer, so the ultimate load must go through a SNUBBER.
     snubber gap set at 35% strain = 4.20 mm all round
     -> the snubber picks up the load at 3.56 g and carries everything above it
     -> ABOVE 3.56 g THE MOUNT IS RIGID and the isolation stops working.
     That is inside the flight envelope: layer 2's limit is +4.72 g and the gust
     that produces it is exactly when the airframe is least able to absorb engine
     vibration. The snubber must therefore be elastomer-faced, not metal-to-metal.

  CONSEQUENCE FOR THE AVIONICS, IMU AND CAMERA
     Residual force into the airframe at cruise is T = 0.017 of the
     engine's own shaking force at 108 Hz — good isolation, and irrelevant on
     its own, because the IMU does not care about force, it cares about acceleration
     at ITS mounting point and about ALIASING.
     * The autopilot IMU must be isolated separately, with its own corner frequency
       below 36 Hz and above the airframe's rigid-body and control
       bandwidth (~5 Hz) — a narrow window, and the usual reason small UAV autopilots
       show 'phantom' attitude drift.
     * ALIASING: firing order sweeps 30 Hz to 108 Hz and blade passing to 217 Hz. A gyro
       sampled at 433 Hz is exactly at Nyquist for blade passing at rated rpm.
       REQUIREMENT: IMU sample rate >= 867 Hz with an ANALOGUE anti-alias filter
       ahead of the ADC. A digital filter after the ADC does not fix aliasing.
     * The camera and the two rotating RF masts sit on the same shell that receives
       1.7% of the engine force at 108 Hz. Line-of-sight jitter is a payload
       requirement, not an engine one, and it needs the measured spectrum to close.

  REQUIREMENT — not a result
     The six modes above rest on ESTIMATED engine inertias and an ASSUMED loss factor.
     ACCEPTANCE: measure Ixx/Iyy/Izz by bifilar swing of the engine with prop and
     exhaust fitted, measure the isolator rate and loss factor on a shaker, then
     re-run this file. Demonstrate no rigid-body mode within 33% of any
     firing or blade-passing order between idle and rated rpm.

========================================================================================
3. COOLING — and the climb corner where it does not close
========================================================================================
  ENGINE HEAT BALANCE AT RATED POWER
     fuel flow 0.264 g/s = 0.952 kg/h   (BSFC 0.340 kg/kWh, manufacturer)
     fuel power                     11,371 W
     brake, COMPUTED from BSFC and LHV     2,800 W = 24.6% thermal efficiency
     -> waste                        8,571 W, split in Heywood ch.12 proportions (30/30/10):
        exhaust enthalpy             3,673 W
        to fins                      3,673 W   <- the duct's duty
        radiation, oil, misc         1,224 W
     A loop-scavenged two-stroke short-circuits scavenge air into the exhaust, so its
     real split runs more to exhaust: on a 45/20/10 split the fin duty falls to 2,286 W.
     The four-stroke split is used as the DESIGN case because it is the conservative
     one; the two-stroke figure is carried through the sensitivity below.

  WORST CASE — full power, best-climb speed, sea level, +55 C ambient
     (not cruise: full power, low airspeed and hot air all coincide in the climb,
      and +55 C is the engine's own published ambient limit, not a guess)
     best-climb speed                17.62 m/s   dynamic pressure 167 Pa
     density at +55 C, sea level     1.076 kg/m^3
     cooling air required             91.4 g/s   for a 40 K rise
     LMTD at the 200 C head limit     123.9 K   -> hA required 29.6 W/K

  FIN BANK — chosen for MINIMUM PRESSURE DROP among geometries that meet the duty
     8 of 56 geometries in the manufacturable band meet hA; the one adopted is
     the cheapest in pressure, because pressure is what the aircraft cannot supply.
     43 fins x 35 mm tall, 2.0 mm gap, 1.0 mm thick, over 130 mm of barrel
     passage Re 5,880 (turbulent, Dittus-Boelter), h 155 W/m^2K, fin efficiency 59%
     hA achieved 31.5 W/K vs 29.6 required, core velocity 29.9 m/s
     CORE PRESSURE DROP                451 Pa

  THE DUCT — and it does not close in the climb
     inlet area at VR 0.35          137.7 cm^2   (10.0% of cowl frontal)
     exit area (V_exit = V_inf)       54.1 cm^2
     ram total pressure available    141.9 Pa   at 17.6 m/s, eta_ram 0.85
     core alone demands                451 Pa   -> deficit -309 Pa
     flow achieved                    38.1 g/s   vs 91.4 g/s required   = 42%
     cooling-air rise                 96.0 K
     HEAD METAL TEMPERATURE            295 C   against a 200 C limit   -- EXCEEDED
     THIS IS A FAILURE, NOT A MARGIN. At best-climb speed on a +55 C day the
     engine overheats by 95 K. The duct is not undersized — there is simply not
     enough ram pressure at 17.6 m/s to push 91 g/s through any fin bank that has
     enough surface to do the job. Three ways out, all costed:

  FIX 1 — CLIMB FASTER (free, costs rate of climb)
     minimum airspeed at which the duct passes the required flow   37.1 m/s
     that is 2.11x the best-climb speed and 1.13x VCmax (33 m/s)
     rate of climb at 17.6 m/s (best)        2.62 m/s
     rate of climb at 33.0 m/s (cooling)   0.38 m/s   -> -86%
     But 37.1 m/s EXCEEDS VCmax, so this fix does not exist at full power on a
     +55 C day. It works on a standard day and it works at reduced power.
     time to 3000 m changes from 19.1 to 131.9 min.

  FIX 2 — DERATE IN THE CLIMB (free, costs climb power)
     100% power -> duty 3,673 W, flow  91.4 g/s, min speed  37.1 m/s   still outside
     85% power -> duty 3,122 W, flow  77.7 g/s, min speed  32.0 m/s   INSIDE envelope
     70% power -> duty 2,571 W, flow  64.0 g/s, min speed  26.8 m/s   INSIDE envelope
     60% power -> duty 2,204 W, flow  54.8 g/s, min speed  23.3 m/s   INSIDE envelope

  FIX 3 — LIQUID COOLING (works, costs mass)
     A coolant loop breaks the link between the heat-transfer surface and the
     cylinder. The core face area is then free, so the face velocity and hence dP
     (which goes as V^2) can be made as small as the ram budget requires. That is
     the whole argument, and it is arithmetic, not preference.
     coolant at 105 C -> LMTD 24.9 K, hA required 148 W/K (5.0x the air-cooled duty,
     because the coolant is 95 K cooler than the head metal it replaces)
     core face area 509 cm^2 x 40 mm deep, face velocity 2.4 m/s, Re 316
     CORE PRESSURE DROP                 13 Pa   vs 451 Pa air-cooled and 142 Pa available
     -> the liquid core closes at the climb condition with 129 Pa to spare.
     mass penalty: core 1.12 + coolant 0.63 + pump 0.15 + hoses 0.20 = 2.10 kg
     against a whole-installation allowance of 1.53 kg in layer 1's mass line.

  DECISION
     ADOPT AIR COOLING with a POWER/SPEED SCHEDULE IN THE CLIMB, not a coolant loop.
     Reasons, in order: (1) the liquid loop costs 2.10 kg, 1.4x the entire
     installation allowance, on an airframe whose CG and mass margins section 6 shows
     are already tight; (2) it adds a single-point failure — coolant loss — to a
     one-engine aircraft with no diversion; (3) the shortfall only exists at the
     simultaneous corner of full power, best-climb speed and +55 C, and the schedule
     in FIX 2 removes it for free.
     THE COST IS OPERATIONAL AND MUST BE IN THE FLIGHT MANUAL:
       * on a +55 C day, climb at no more than 85% power
       * cylinder-head temperature is a REQUIRED instrument, not an option, with a
         200 C limit and an autopilot power rollback above it
       * the schedule must be re-derived from a measured CHT, because the 200 C
         limit and the 30% cooling split are both assumptions, and the answer is
         sensitive to each:
           head limit 240 C     hA req  22.4 W/K, minimum speed  31.8 m/s
           two-stroke split     hA req  18.4 W/K, minimum speed  20.9 m/s

  AT CRUISE — the same fixed duct, 27 m/s at 3000 m, -4.5 C
     shaft power 1,447 W (51.7% of rated), fin duty 2,113 W
     required 52.6 g/s, duct passes 65.3 g/s = 1.24x
     head metal temperature             96 C   — cruise was never the problem
     The cruise duct is OVER-cooled. A cowl exit flap closing to about
     44 cm^2 removes the surplus and its drag. Fixed exit is the cheaper build;
     the cost of not fitting the flap is the drag figure below.

  DID THE CRUISE CASE MOVE WHEN Vc DID? Layer 1 re-derived cruise
     from 30 to 26.82 m/s (0.9 Vh at the re-baselined mass). The duct,
     the fin bank and both areas are frozen at what the CLIMB case sized;
     only the flight condition changes. Both points, same hardware:
       Vc m/s   shaft W  fin duty W  req g/s  passed g/s  ratio  T head C  CD_cool
        30.00     1,751       2,556     63.6        73.6   1.16       108  0.00132
        26.82     1,447       2,113     52.6        65.3   1.24        96  0.00132
     YES, IT MOVED, AND IT MOVED THE SAFE WAY. Cruise shaft power fell
     17% and the fin duty with it (17%), which is more than
     enough to pay for the 11% loss of ram flow: the surplus ratio went
     1.16x -> 1.24x and head metal temperature 108 -> 96 C.
     The cruise duct is MORE over-cooled at the lower speed, not less,
     because required cooling falls as roughly V^3 through the power
     required while the ram flow the duct can pass falls only as V.
     THE CLIMB CORNER IS UNAFFECTED: it is set by best-climb speed and
     full power on a +55 C day, neither of which is the cruise speed, so
     the 295 C head temperature above against a 200 C limit is unchanged by
     the re-derivation and REMAINS THE OPEN FAILURE OF THIS SECTION.
     What the lower cruise speed DOES cost is the FIX-1 route: the
     minimum cooling speed is 37.1 m/s, now 1.38x the cruise speed
     (it was 1.24x at 30 m/s), so climbing out of the corner is further
     out of reach than when this section was first written.

  COOLING DRAG BY THE MOMENTUM METHOD, vs LAYER 1'S 6% ALLOWANCE
     D_cool = m_dot*(V_inf - V_exit) = 65.3 g/s x (26.8 - 10.3) = 1.08 N
     computed CD_cool               0.00132
     layer 1 assumed                0.00124   (6% of the clean build-up)
     difference                    +0.00008   = +7%
     CD0 0.03102 -> 0.03110;  cruise L/D 13.18 -> 13.16
     Breguet range goes as L/D at fixed fuel, so range changes by -0.2%.
     Layer 1's 6% allowance is DEFENSIBLE at this fidelity. No change to the polar is
     recommended; the finding is that the allowance survives being checked.
     Caveat: the momentum method credits the full exit velocity, which a leaky
     plenum will not deliver. With no exit recovery at all the drag is the full ram
     drag, CD 0.00214 = 1.7x the allowance. Sealing the plenum and the
     baffles is worth more than any fin detail on this page.

  ONE MORE CONSEQUENCE OF THE HOT DUCT
     cooling-air exit temperature       95 C on the design day (design 40 K rise)
     wet-laid RT-cured epoxy Tg         65 C -> structural limit 45 C
     Everything downstream of the fins is above the resin's service temperature —
     and so is the bay ambient itself, at 55 C on the design day. Section 4 makes
     that a tooling requirement: the nose section must be POST-CURED (105 C Tg, limit
     85 C) rather than left at the room-temperature cure layer 2 assumes.
     The exit duct and the lower cowl must therefore be NON-STRUCTURAL and either
     high-temperature-cured, phenolic, or metal. This is a materials constraint that
     falls straight out of the heat balance and appears nowhere in layers 1 or 2.

========================================================================================
4. EXHAUST — silencer, back pressure, and the composite next to it
========================================================================================
  GAS CONDITIONS AT RATED POWER
     fuel 0.264 g/s + air 4.63 g/s (trapped AFR 14, 20% short-circuited)
     exhaust mass flow                4.89 g/s
     exhaust enthalpy                3,673 W
     EGT                               708 C   (981 K), gas density 0.360 kg/m^3
     speed of sound in the gas         617 m/s

  TUNED PIPE OR SILENCER? — the geometry decides, not preference
     A tuned expansion chamber must return its reflected wave while the exhaust port
     is still open: L = c * Ex / (12 * rpm), with Ex 160 deg (ASSUMED).
     required tuned length            1265 mm   in a 2300 mm fuselage
     -> 55% of the whole airframe length. A tuned pipe is a LOW-RPM engine's
        problem: the length goes as 1/rpm, and at 6500 rpm it does not fit in the
        nose bay without wrapping it around the cylinder, which puts a 708 C
        pipe against the cowl for a metre of run. ADOPTED: a compact expansion
        silencer, and the manufacturer's published 2.80 kW is taken as being
        WITH its production silencer, so no tuned-pipe power credit is claimed.

  SILENCER AND BACK PRESSURE
     chamber volume 12 x swept = 600 cm^3 -> 75 mm dia x 136 mm
     tailpipe 18 mm bore, gas velocity 53.4 m/s
     back pressure                    3.08 kPa   (K 6, ASSUMED)
     pumping power cost               16.7 W = 0.60% of rated
     That is the PUMPING cost only, and it is small. On a two-stroke the real cost of
     back pressure is lost trapping efficiency — exhaust gas pushed back into the
     cylinder displaces fresh charge — and that cannot be computed from a loss
     coefficient. REQUIREMENT: measure delivered power with the flight silencer
     fitted on the dyno; accept no more than 3% below the bare-port figure.

  THERMAL CLEARANCE TO COMPOSITE STRUCTURE
     internal h 113 W/m^2K (Dittus-Boelter, Re 8,432); external h 72 W/m^2K
     (Hilpert cross-flow, Re 8,290, in the 8.5 m/s cowl exit stream)
     pipe wall, in the cooling exit flow       405 C
     pipe wall, still air (ground running)     520 C   <- the design case

     THE RESIN, NOT THE PIPE, IS THE BINDING CONSTRAINT.
     as-laid RT-cured epoxy: Tg 65 C -> structural limit 45 C (Tg - 20 K)
     design bay ambient: 55 C from the engine's own published limit, and 95 C in the
     cooling-air exit stream. Both EXCEED the as-laid structural limit before the
     exhaust is considered at all: at infinite standoff the skin still sits at
     58 C. Standoff needed against 45 C: NONE EXISTS — the bay ambient alone breaks it.
     REQUIREMENT: the engine bay is POST-CURED (80 C / 8 h -> Tg 105 C, limit
     85 C) or it is not built from this resin system. This is a materials
     decision that falls out of the heat balance and contradicts nothing in layers 1
     or 2 only because neither layer asked. An 80 C post-cure needs an oven, and the
     operator's constraint was explicitly 'no autoclave, no oven' — so a hot box and
     a thermocouple for the nose section is now a TOOLING REQUIREMENT.

     Against the post-cured limit of 85 C:
       bare pipe, standoff needed              317 mm   
       that is 0.99x the whole 320 mm fuselage depth: there is no such gap,
       so an unshielded pipe cannot be installed anywhere in this airframe.
       with a 0.15 mm polished stainless shield (eps 0.15) floating at 284 C,
       standoff falls to                        13 mm   -> 25x reduction
     RECOMMENDATION: 0.15 mm polished stainless shield on standoffs, a minimum
     15 mm air gap to any laminate, and a ceramic-fibre blanket where the pipe
     crosses a frame. Route the tailpipe OUTSIDE the cowl plenum: a hot pipe inside
     the cooling duct heats the cooling air before it reaches the fins.
     Note this is a still-air, steady-state result. The worst real case is a hot
     shutdown with no cooling flow, and it is a soak, not a steady state.

  EXIT POSITION
     tailpipe 350 mm long -> exit at x 0.79 m, below the waterline, exhausting
     DOWN and OUTBOARD. Three things it must clear: the store bays (first bay from
     x 0.45 m), the recovery hatch, and the catapult shoe.
     x 0.79 m is ahead of the forward bay, which is the only clear station.

  IR AND ACOUSTIC CONSEQUENCE — stated, not computed
     IR: a 520 C pipe and a 95 C cooling exit are the aircraft's two
     brightest features in the 3-5 um band. Shrouding the pipe inside the fuselage
     line and mixing the exhaust into the cooling exit before it leaves is the
     standard mitigation and costs back pressure. Quantifying it needs a radiometric
     model and a threat, neither of which belongs in this file.
     ACOUSTIC: a single-cylinder two-stroke at 108 Hz firing is a strong tonal
     source, and tonal noise carries and localises far better than broadband. The
     silencer volume above is sized for adequacy, not for a dB target; a covert
     profile needs a stated standoff distance and a measured third-octave spectrum.

  EXHAUST MASS  shell 0.194 + pipe 0.094 + packing 0.060 + brackets 0.060 = 0.407 kg
                 heat shield (airframe-mounted) 0.166 kg   -> total 0.573 kg

========================================================================================
5. FUEL SYSTEM — and the negative-g corner that empties the pickup
========================================================================================
  TANK VOLUME AND SHAPE
     mission fuel 4.60 kg / 804 kg/m^3 (Jet-A at 15 C, ASTM D1655) = 5.72 L
     thermal ullage, 15 C fill to +55 C bay: beta 9.9e-4 /K x 40 K = 4.0%
     tank volume required             5.95 L   (layer 1's budget allowed 7.19 L)
     saddle tank over the forward store bay, 360 mm wide x 70 mm deep, 236 mm of length
     depth available above the 102 mm store recess  198 mm   FITS
     width available between frames                360 mm   FITS
     THE WING CARRY-THROUGH RUNS THROUGH IT at x 0.884 m, so the tank is two
     cells joined by a balance tube: forward cell 185 mm ending at x 0.854 m,
     aft cell 51 mm from x 0.914 m. The split is SOLVED, not drawn, so that
     the tank centroid lands on layer 1's fuel arm: x 0.8000 m vs 0.800 m specified
     -> CG error 0.00 mm. Layer 1's weight and balance is preserved by construction.

  HEAD AT THE PUMP INLET — the whole envelope, not the cruise point
    condition                       n    column      lift   net kPa   pickup
    level, 1 g                  +1.00      0.55      0.24      0.79   wetted
    pull-up, limit +n           +4.72      2.60      1.12      3.72   wetted
    pushover, limit -n          -3.12     -0.00     -0.74     -0.74   UNCOVERED
    ballistic / zero g          +0.00      0.00      0.00      0.00   UNCOVERED
    Column = fuel standing above a bottom pickup; lift = the 30 mm drop to
    the pump, which HELPS at positive g and fights at negative g. Both reverse sign
    with n, which is the point: nothing about the 1 g answer predicts the -3.1 g one.

    Layer 2's negative limit is -3.12 g — not the -1.5 g of the standard, but what
    the wing can actually reach inverted at VCmax. At any negative n the fuel leaves
    the tank floor entirely and a bottom pickup draws AIR. This is not a pressure
    problem and no pump solves it: cavitation margin is 99 kPa, comfortable,
    because Jet-A's vapour pressure is low. The failure is INGESTION, and on a
    direct-injection engine an air slug is a flame-out.

  THE FIX, AND WHAT IT COSTS
     max fuel demand at rated power 0.264 g/s = 0.33 mL/s
     a 30 s negative-g excursion at full power consumes 9.9 mL
     a 100 mL header tank therefore runs the engine for 5.1 minutes
     with no supply at all — 10x the design excursion. The fix is almost free,
     and the reason it is worth computing is that it shows the fix is a 100 mL
     collector, not a 1 L one, and not a fuel-injection redesign.
     SPECIFIED:
       * main tank: two flexible bladder cells, clunk (flop-tube) pickups, balance tube
       * header/collector tank 100 mL, gravity- and scavenge-fed from the main tank,
         isolated by a check valve so negative g cannot drain it back
       * lift pump: positive-displacement (gear or diaphragm), NOT centrifugal —
         a centrifugal pump loses prime on the first air slug and does not recover
       * the engine's own high-pressure DI system is fed by this loop and is not
         resized here; it is the manufacturer's

  LINE SIZING, PUMP DUTY AND PRESSURE BUDGET
     pump delivery 10x demand = 3.29 mL/s through a 4 mm bore
     line velocity 0.262 m/s, Re 526 — laminar (Hagen-Poiseuille)
     line loss over 1.0 m          0.838 kPa   <- negligible; the line is NOT the constraint
     filter, dirty                    30.0 kPa   (clean 10 kPa, 10 um) — the dominant term
     worst suction head              -0.74 kPa
     -> REQUIRED PUMP DELIVERY        31.6 kPa at 3.3 mL/s
     SPECIFY 0.4 bar at 7 mL/s — 2.1x flow and 1.3x pressure margin.
     A 4 mm line is oversized for the flow and correctly sized for debris tolerance
     and vapour handling; going smaller saves nothing and risks a blockage.

  VENT, DRAIN, FILTER AND CRASH
     * VENT: two-way, and it must stay in vapour at every attitude in the envelope.
       Under -3.12 g the fuel is against the tank ROOF, so a roof vent submerges and
       siphons fuel overboard. REQUIRED: vent standpipe to the roof with a float-
       operated rollover valve, vented into the bay rather than overboard, and an
       anti-siphon loop above the maximum fuel level.
     * DRAIN: low-point sump drain at the aft-bottom of each cell. Heavy fuel holds
       water and this aircraft is catapulted from unimproved sites; a water check
       before every launch is a procedure, and it needs a place to happen.
     * FILTER: 10 um between pump and engine, with a differential indicator. The
       30 kPa dirty figure above is the design case; if it is exceeded the engine
       leans and the first symptom is a piston, not a warning.
     * CRASH: the tank carries 451 N at the 10 g airbag touchdown layer 2 sizes
       to. Bladder cells in a composite cavity, strapped, are specified rather than
       an integral composite tank: an integral tank in the crush zone splits, and the
       recovery sequence puts the aircraft on the ground under a parachute with a
       full reserve aboard. No fuel line may run through the recovery bay.

  FUEL SYSTEM DRY MASS
     bladder cells                0.228 kg
     header tank + check valve    0.170 kg
     lift pump                    0.180 kg
     filter                       0.090 kg
     valves, vent, drain          0.120 kg
     lines and fittings           0.051 kg
     TOTAL (dry)                  0.839 kg   vs 0.84 kg allowed by layer 1   -0.000 kg

========================================================================================
6. MASS AND CG — what the installation did to layer 1's weight and balance
========================================================================================
  ENGINE INSTALLATION — designed, and ALREADY IN LAYER 1's STATEMENT
     mount plate                    0.235 kg   x 0.430 m
     isolators (4)                  0.059 kg   x 0.420 m
     snubber blocks (4)             0.065 kg   x 0.420 m
     firewall bolts + bushings      0.064 kg   x 0.440 m
     exhaust, engine-mounted        0.407 kg   x 0.380 m
     exhaust heat shield            0.166 kg   x 0.400 m
     cowl, plenum, ducting          0.527 kg   x 0.270 m
     TOTAL, designed here           1.523 kg   x 0.358 m
     carried by layer 1             1.527 kg   x 0.357 m   (pd.M_ENG_INSTALL)
     RESIDUAL                      -0.004 kg   arm +0.001 m

  FUEL SYSTEM (DRY) — designed, and ALREADY IN LAYER 1's STATEMENT
     fuel bladder cells             0.228 kg   x 0.800 m
     header tank + check valve      0.170 kg   x 0.500 m
     lift pump                      0.180 kg   x 0.550 m
     filter                         0.090 kg   x 0.580 m
     valves, vent, drain            0.120 kg   x 0.750 m
     lines and fittings             0.051 kg   x 0.620 m
     TOTAL, designed here           0.839 kg   x 0.644 m
     carried by layer 1             0.839 kg   x 0.644 m   (pd.M_FUEL_SYS)
     RESIDUAL                      -0.000 kg   arm -0.000 m

  WHAT THIS MEANS, AND IT IS NOT WHAT THIS SECTION USED TO SAY (B3)
    Layer 1's 'engine installation' and 'fuel system (dry)' rows are no
    longer the 0.85 and 0.60 kg PLACEHOLDERS this section was written to
    argue against. They are pd.M_ENG_INSTALL and pd.M_FUEL_SYS, which are
    THIS MODULE'S OWN totals at THIS MODULE'S OWN centroids. The residual
    above is -0.0045 kg — 0.19% of the carried mass — and it
    exists only because the exhaust and cooling sizes are re-solved at the
    re-baselined operating point. VERDICT: ALREADY INCORPORATED. This
    module adds NOTHING to the weight statement. The comparison below is
    kept because it is the proof of that, not because there is a delta.

  MASS AND CG, LAYER 1 vs THIS DESIGN
                                        layer 1   this file     delta
     MTOW, kg                             52.22       52.22     -0.00
     wing loading, kg/m^2                 20.89       20.89     -0.00
     forward CG, % MAC                    26.2%       26.2%     +0.0%
     aft CG, % MAC                        37.4%       37.4%     +0.0%
     static margin at fwd CG              18.6%       18.5%     -0.0%
     static margin at aft CG               7.4%        7.4%     -0.0%
     neutral point 44.8% MAC, unchanged — this file moved no lifting surface.

  CG THROUGH THE RELEASE SEQUENCE (layer 2's adopted aft-pair-first)
     state                                 kg   CG %MAC       SM
     launch, full fuel, 4 stores        52.22     29.5%    15.2%
     cruise, half fuel, 4 stores        49.92     30.5%    14.3%
     aft pair released                  42.72     26.2%    18.5%
     all four released                  35.62     36.3%     8.5%
     recovery, reserve only             34.22     37.4%     7.4%
     minimum static margin 7.4%   ENVELOPE STILL CLOSES
     (criterion: static margin > 5% MAC at every step of the sequence)

  KNOCK-ON EFFECTS OF THE RE-BASELINE — not of this module
    This module changes MTOW by -0.0045 kg, so there is nothing
    here for it to knock on. What DID move is the baseline underneath it:
    layer 1 went 40.67 -> 52.22 kg (+28.4%), and every case in
    this file is computed at the new one. The four quantities that reach
    the mount and the tank:
                                        at 40.67    at 52.22    change
    gust load factor, g (at live Vc)        5.42        4.72    -13.0%
    stall speed, sea level, m/s            14.75       16.72    +13.3%
    catapult launch energy, J              6,372      10,505    +64.9%
    catapult stroke accel, g                   —        4.57  (per load-out)
    TWO inputs moved, not one. Layer 2's superseded +5.95 g was
    computed at 30 m/s and 40.67 kg; layer 1 has since
    DERIVED the cruise speed as 0.9 Vh = 26.82 m/s, because the
    aeroplane cannot hold 30 m/s at 3000 m at the new mass.
    Both moves reduce the gust increment, and they are separable:
    gust limit at 30 m/s, 40.67 kg (published)             5.95 g
      ... mass alone to 52.22 kg                           5.16 g
      ... speed alone to 26.82 m/s                         5.42 g
      ... both, i.e. the adopted envelope                  4.72 g
    So layer 2's re-issued envelope is MILDER at the top: the positive
    limit went 5.95 -> 4.72 g and the ultimate 8.92 -> 7.07 g.
    THAT MATTERS TO THIS FILE, because the engine mount is sized by the
    LARGEST inertia factor any case applies, and the flight case is no
    longer near the top of that list:
      1. airbag touchdown                   10.00 g   <- GOVERNS the mount
      2. crash forward, CS-VLA 561b          9.00 g
      3. flight +n, ultimate (gust)          7.07 g
      4. catapult stroke, ultimate           6.86 g
      5. flight -n, ultimate (inverted)      4.68 g
    At the old 5.95 g limit the flight ultimate was 8.92 g and stood
    below the 9 g crash case, ranked 3 of 5; at 4.72 g it is 7.07 g,
    ranked 3 of 5. The GOVERNING case is unchanged
    (airbag touchdown, 10.0 g) — the mount was never
    flight-sized, and it was not flight-sized before the re-baseline
    either: the flight case held rank 3 then and holds it now. What
    changed is the SIZE of the gap — the flight ultimate went from
    0.99x the crash case to 0.79x it.
    The honest statement is that this mount is a LANDING and CRASH
    structure with a flight case 1.41x inside it.

  VERDICT
     The installation mass is ALREADY IN LAYER 1's STATEMENT and this
     module adds -0.0045 kg to it. What follows is therefore what the
     designed installation IS, not what it would cost to adopt it.
     Layer 1 once wrote 0.85 kg for 'mount, isolators, cowl, exhaust +
     cooler' as a placeholder, and a placeholder is what it turned out to
     be: the cowl and plenum alone are 0.53 kg because they have to
     enclose a 130 mm fin stack and duct 91 g/s of air, and the silencer is
     0.41 kg because it has to hold 600 cm^3 in stainless. Neither is
     reducible by detailing. That argument WON, upstream, and the 2.37 kg
     now in MASS_ITEMS is its result.
     WHAT REMAINS TRUE, AND IS THIS MODULE'S STANDING FINDING: all of this
     mass is FORWARD. It sits at x 0.459 m against an aircraft CG of
     0.907 m at launch, so it holds the CG forward and the static
     margin up. Layer 2 spent its tail redesign moving AWAY from an
     over-large forward margin — it cut Vh from 0.55 to 0.38 precisely because
     that costs trim drag and pitch response for nothing. At the
     re-baselined mass the forward margin is 18.5% and the AFT margin is
     7.4% against layer 2's 5% gate: the aircraft is now short of
     margin at the aft end, not long of it at the forward end, and the
     right response has changed with it. Re-opening the tail volume is no
     longer a saving — it is what the aft limit needs. Flagged for
     layer 1/2, not actioned here.
     ENVELOPE: minimum static margin through the release sequence 7.37%,
     which MEETS the 5% gate — and it is the last state, recovery on reserve
     fuel with all stores gone, that governs.

========================================================================================
UPSTREAM FINDING — defects outside this module, reported and NOT edited
========================================================================================
  Rule 8 of the contributor spec: do not modify layer 1 or 2; write the
  file, the line and the corrected number here. Two were found in layers
  1/2, and both are RE-TESTED below against the live source every time
  this file runs, so a finding cannot outlive its fix. A third is in the
  build audit's own arithmetic and is stated at the end.

  1. fischer26m_pd.py, weights() — was LATENT, not yet published
       def weights():
           empty = sum(m for _, m, _, _ in MASS_ITEMS if not _startswith_fuel(_))
     The comprehension bound `_` three times. The name it passed to
     _startswith_fuel was therefore the NOTE, not the item name, so the test never
     fired and the fuel line was counted as empty mass.
       weights() returns             33.62 kg
       correct empty (no fuel)       33.62 kg
       error                         +0.00 kg = +0.0%
     CORRECTION offered: sum(m for n, m, _, _ in MASS_ITEMS if not _startswith_fuel(n))
     STATUS: CLOSED by layer 1. weights() now reproduces the correct
     empty mass exactly (+0.00 kg residual), and layer 1 carries the
     fix as F-14 with the finding recorded in its own docstring. This
     module raised it, layer 1 adopted it, and nothing further is owed.

  2. fischer26m_sd.py, MIN_PLY bound twice — was PUBLISHED
       MIN_PLY_WET = 0.30e-3   # a wet-laid ply is thicker
       MIN_PLY = MIN_PLY_WET   # wet layup, not prepreg
       MIN_PLY = 0.25e-3       # m per UD ply, typical prepreg  <- 175 lines later
     Both were module scope, so the SECOND won and every use of MIN_PLY ran on the
     PREPREG value — in a file whose material section explicitly rules prepreg out
     ('that rules out prepreg, an autoclave and an oven').
       cap ply count on live MIN_PLY      10.0 plies   (0.30 mm ply)
       cap ply count, wet layup           10.0 plies   (0.30 mm ply)
       live figure is                 +0% against the wet-laid count
       minimum web gauge              0.90 mm vs 0.90 mm wet-laid
     The web lands on 1.20 mm either way because buckling, not gauge, drives it.
     CORRECTION offered: delete the second binding. Layer 2's own material
     section already set MIN_PLY.
     STATUS: CLOSED by layer 2. The prepreg re-binding is gone; sd.MIN_PLY is
     now 0.30 mm = MIN_PLY_WET, layer 2 carries the fix as F-05, and its
     own selfcheck now asserts MIN_PLY == MIN_PLY_WET so the binding
     cannot come back. The published cap count is the wet-laid 10 plies.

  BOTH UPSTREAM FINDINGS ARE NOW CLOSED IN LAYERS 1 AND 2.
  This section is retained because the finding, the correction and the
  evidence that the correction took are all part of the audit trail —
  but nothing here is an open action against layer 1 or layer 2.

  3. audit_crosscheck.py, check C9 — the OPTIMISM FACTOR is a square root
     C9 is right about the defect and this module has now taken layer 2's
     constant (section 1). But C9 reports the size of the error as
       math.sqrt(sig_inst / sig_sd) -> 1.18x
     and that factor is wrong for a bearing margin. Bearing stress is
     P/(D t) and does not depend on the allowable at all; the margin is
     MS = sig_allow/sig_brg - 1, so (1 + MS) is LINEAR in the allowable and
     the published margins were optimistic by
       sig_inst / sig_sd = 350 / 250 = 1.40x,   not 1.18x
     A square root belongs where the load enters quadratically (a thickness or
     a diameter sized from a stress, a buckling allowable), not on a margin.
     CORRECTION offered: report sig_inst/sig_sd. The direction of the
     finding is unchanged and the fix is unchanged; only the number
     quoted in 26M-BUILD-STATE.md, 26M-COMPLETION-STATUS.md and
     26M-DESIGN-REPORT.md moves, from 1.18x to 1.40x.
     This module does not edit the audit; section 1 prints both factors
     and the case-by-case margins behind them.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * installation geometry: firewall at x 0.44 m, engine envelope 0.24 x 0.20 x 0.26 m,
    isolator pattern 170 x 150 mm, bolt pattern 220 x 200 mm, silencer at x 0.38 m
      ASSUMED layout. Nothing in layers 1/2 fixes any of it; a CAD loft does.
  * propeller polar inertia from a slender-rod idealisation, 2/3 of prop+spinner mass
    in the blades
      ASSUMED. The gyroscopic case rests entirely on it. A bifilar-pendulum swing of
      the actual propeller removes it in an afternoon.
  * engine rigid-body inertias from a uniform-block idealisation
      ASSUMED. Every rigid-body mode frequency scales with these. Swing test.
  * peak/mean gas torque ratio 4.0 for a single-cylinder two-stroke
      ASSUMED. Needs a measured torque trace; the mount margins are large enough that
      a factor of 2 either way does not change the conclusion.
  * reciprocating mass from a square-bore piston of stated wall/skirt/crown
    dimensions, rod ratio 3.5, crank balance factor 0.50
      ASSUMED geometry, computed mass. The shaking force goes linearly with it.
  * idle 1800 rpm; isolator damping ratio 0.08; natural-rubber shear modulus 0.65 MPa
    at 50 Shore A; bonded-rubber design shear strain 0.75
      ASSUMED. Idle rpm sets the isolator rate directly. Damping sets the resonance
      amplification. Both are shake-table measurements.
  * cylinder-head metal temperature limit 200 C
      ASSUMED. The manufacturer's CHT limit replaces it, and section 3 shows the
      cooling answer is sensitive to it: 240 C moves the minimum cooling speed.
  * Heywood's 30/30/10 exhaust/coolant/misc split of the waste heat
      CITED for four-stroke SI at rated load, APPLIED to a two-stroke. It is the
      conservative direction for the duct, and the two-stroke-weighted 45/20/10
      sensitivity is printed alongside.
  * cooling-air temperature rise 40 K; inlet velocity ratio 0.35; ram recovery 0.85;
    duct loss coefficient 1.5
      ASSUMED, all within standard cowl-installation practice (Raymer ch. 13). The
      duct closure conclusion is not sensitive to the last two; it is very sensitive
      to the first.
  * compact-core parameters for the liquid alternative: area density 1100 m^2/m^3,
    free-flow ratio 0.75, core density 550 kg/m^3, coolant at 105 C, 0.6 L of coolant,
    0.15 kg pump, 0.20 kg hoses
      ASSUMED, Kays & London band for the first two. Used only to price the option
      that was rejected, so a 30% error does not change the decision.
  * trapped AFR 14, short-circuited scavenge fraction 0.20, exhaust cp 1150 J/kgK,
    exhaust port open 160 deg, silencer volume 12x swept, silencer loss coefficient 6
      ASSUMED. EGT, tuned length and back pressure all follow from them. A dyno with
      an EGT probe and a back-pressure tap settles all six at once.
  * emissivities: pipe 0.80, polished shield 0.15, skin 0.90; still-air convection
    coefficient 8 W/m^2K
      ASSUMED handbook values. The standoff recommendation scales with them.
  * wet-laid RT-cured epoxy Tg 65 C, structures limited to Tg - 20 K
      TYPICAL published figure, not an allowable. The actual resin's DMA curve
      replaces it and moves the exhaust standoff and the cowl material choice.
  * interlaminar shear 30 MPa, firewall laminate 6 mm, shell 1.5 mm
      ASSUMED, and none is a B-basis allowable. The BEARING allowable is no longer on
      this list: it is imported from layer 2 (sd.SIG_BRG_WET) and agrees with the
      value `lam` uses, so it is neither assumed nor restated here. The 6 mm firewall
      gauge is a BULKHEAD assumption; `lam` owns the bolt pad and sizes it thinner,
      and section 1 prints both.
  * bolt nut factor 0.20 dry, preload 75% of proof, joint load factor 0.2, endurance
    limit 0.35 x Ftu, 200 h life
      ASSUMED standard fastener practice. The margins are so large that only the
      preload-retention conclusion depends on them.
  * Jet-A vapour pressure 2 kPa at 55 C, viscosity 1.6 mPa.s, filter pressure drop 10
    kPa clean / 30 kPa dirty, pump flow 10x demand, 30 s negative-g excursion, 100 mL
    header tank
      ASSUMED. Density and expansion coefficient are cited (ASTM D1655). The
      header-tank sizing has 10x margin over the assumed excursion, so the assumption
      is not load-bearing.
  * component masses: fuel pump 0.18 kg, filter 0.09 kg, valves 0.12 kg, bladder
    fabric 0.90 kg/m^2, cowl 2 plies of 200 g/m^2 glass at 50% resin
      ASSUMED catalogue-class figures. Section 6's mass overrun is 0.92 kg and these
      account for roughly a third of it, so they matter.

========================================================================================
WHAT THIS LAYER STILL DOES NOT CLOSE
========================================================================================
  - a dyno run: partial-load BSFC map, delivered power with the flight silencer,
    measured EGT and back pressure
  - a swing test for engine inertias and a shaker test for isolator rate and loss
    factor — sections 1 and 2 rest on estimates of both
  - a measured CHT in a hot-day full-power climb, which is the only honest source for
    the power/speed schedule section 3 specifies
  - cooling-duct internal aerodynamics: baffle sealing, plenum leakage and inlet lip
    separation at high angle of attack, none of which a one-dimensional pressure
    balance can see
  - the propeller map layer 1 also lacks — cooling inflow behind a real disc is not
    free-stream
  - an acoustic and IR signature model against a stated threat
  - vibration qualification of the avionics tray, camera mount and the two rotating
    masts against a MEASURED engine spectrum
  - fire: there is no firewall fire test, no fire detection and no extinguishing in
    this design, and the bay contains a 700 C pipe and 5.7 litres of kerosene
  - installation drawings, hose and harness routing, and an engine removal/refit
    procedure

========================================================================================
SELF-CHECK
========================================================================================
  all internal consistency checks PASSED (energy balances, mass-flow continuity,
  duct pressure balance, transmissibility limits, bolt-group statics,
  pure-couple and zero-load cases, exhaust wall balance, fuel head signs,
  and CG bookkeeping reproduced against layer 2 to 1e-12).
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
