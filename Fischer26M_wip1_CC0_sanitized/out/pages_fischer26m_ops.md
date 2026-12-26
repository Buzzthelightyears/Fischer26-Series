<a id="fischer26m-ops"></a>
<!-- page: /chapters/fischer26m-operations.html | slug: fischer26m-operations -->

```yaml
id: "F.M-OPS"
title: Fischer 26-M — Launch, Mission, Basing and Support
cluster: FISCHER26
source: /chapters/fischer26m-operations.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-MASS", "F.M-PR", "F.M-SYS", "F.M-REC", "F.M-FLUT", "F.M-LOFT", "F.M-CAV", "F.M-DYN", "F.M-MFG", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-SD", "F.M-MASS", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Launch, Mission, Basing and Support

*Source page:* `/chapters/fischer26m-operations.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-OPS

*Summary:* The catapult designed as a machine — energy source chosen on a trade, stroke and rail geometry sized, the acceleration profile integrated over the stroke rather than averaged, tip-off, crosswind, slope, ground reaction, ballast and cycle time all computed; the mission time-stepped through ten legs with fuel, time, distance and battery state carried through each one; the launch and recovery sites specified from the computed climb gradient and `rec`'s descent rate; the logistics tail, turnaround and maintenance schedule built on the intervals `flutter` and `mfg` set; and the sortie rate derived from all of it and `sys`'s FMECA. Computed by `fischer26m_ops.py`; this page is generated from it.

> **KEY TAKEAWAY:** Layer 2 has a catapult shoe and no catapult, and it now reports that interface **EXCEEDED** at the re-baselined mass — exit speed 17.70 → 21.18 m/s (+19.7%), launch energy 6,372 → 13,059 J (+105.0%), shoe reaction 1,274 → 2,612 N (+105.0%) — and declares it "not closeable here". **This file closes it, on layer 2's first branch: the stroke lengthens.** The shoe allowable is quietly a function of a `5.0` m literal no launcher can achieve; with a real 3.0 kg shuttle the heavy load-out needs 5.26 m even at a perfectly constant force, and the closed pneumatic design needs **6.05 m** (+21%). At that stroke the launcher **CLOSES** — 71 mm bore, 30 L at 30 bar, 152 kg, peak shoe load 2,478 N against layer 2's 2,612 N limit, MS +0.05 — and layer 2's fitting needs no change. But there is **no growth margin left**: the binding ceiling is 58.22 kg and the heavy load-out is already 58.22 kg. Three operating limits are tighter than anything the package has published: a **3.8 m/s crosswind** at release, a **1,022 m density-altitude ceiling** set by the climb gate — a sea-level field at 45 °C, or a 1,022 m field on a standard day — and a **7 hectare** recovery site that quadruples if the upwind bias is not flown. The mission the aircraft flies is **289 km of ground radius at 26.81 m/s**, and **the design cruise point now CLOSES**: at 26.82 m/s the sortie peaks at throttle 0.903 with 9.7% in hand and spends 0.00 h of 6.85 h above 100% power. This paragraph used to say the speed did not survive the re-baselining; layer 1 stopped publishing a cruise speed and started deriving it as 0.90 V_h, and the derived speed and the aeroplane's own best-range speed agree to 0.01%. The radius survived and so did the speed — what remains standard-day-only is the margin, since no hot-and-high cruise case exists in this package. It is the speed that sets the sortie rate — **2.11 launches and 1.22 completed missions per aircraft per day**, limited by sortie length and by `sys`'s 42% abort probability.

### 1. What the launcher inherits, and layer 2's verdict

Layer 1 published a 40.67 kg aeroplane. The package now carries 52.22 kg — +28%. Energy goes as m² at fixed wing area, so **a 27% heavier aeroplane is a 61% bigger launcher**, and at the heavy load-out it is worse than that.

`sd.joint_report()` designs the shoe, its backing frame and the holdback to 3,918 N ultimate — but that allowable is 1.5·m·v_to²/(2L) with L a bare `5.0` inside the expression `a = v_to ** 2 / (2 * 5.0)`. Layer 2 has therefore fixed the launcher's stroke without saying so, and its own re-run at the new mass reports the interface EXCEEDED:

| | layer 1, 40.67 kg | heavy load-out, 58.22 kg | change |
|---|---|---|---|
| exit speed | 17.70 m/s | 21.18 m/s | +19.7% |
| launch kinetic energy | 6,372 J | 13,059 J | +105.0% |
| shoe reaction, limit, at 5.0 m | 1,274 N | 2,612 N | +105.0% |

Layer 2 closes that block "NOT CLOSED, AND NOT CLOSEABLE HERE: the launcher stroke is a ground-equipment parameter no layer of this package owns", and offers two branches — *the stroke lengthens, or the heavy load-out is deleted*. **This file owns the parameter and takes the first branch.** Its 2,612 N limit load becomes the ceiling on every launcher below: a design driver, not a check.

### 2. The energy source — three architectures, one job

Each is sized to deliver the heavy load-out's release energy into aircraft **plus shuttle**, 13,732 J, without exceeding that limit load anywhere in the stroke.

| architecture | peak/mean force | stroke m | store | store kg | exit speed over -30…55 °C |
|---|---|---|---|---|---|
| elastic cord (bungee) | 1.48 | 7.79 | 17.0 kJ | 14.2 | -8.1% … +6.7% |
| **pneumatic, air receiver** | **1.15** | **6.05** | **29.6 L** | **24.2** | **+0.0% … +0.0%** |
| hydraulic, N₂ accumulator | 1.05 | 5.52 | 10.4 L | 90.4 | -8.1% … +6.7% |

**The minimum conceivable stroke is 5.26 m** — energy over limit load, at a perfectly constant force — so layer 2's implicit 5.00 m is short of what *any* architecture can do at the heavy load-out. That is finding U-1.

The temperature column is physics, not margin. Rubber is an **entropic** spring: retractive stress goes as absolute temperature, so the energy held at a fixed stretch goes as T and the exit speed as √T. Across the engine's own qualification band that is a 16% spread in release speed from ambient temperature alone, and the cold end is worse than the ideal law because natural rubber strain-crystallises below about 0 °C. **A gas charged to a gauge pressure has no first-order temperature sensitivity at all.**

**Pneumatic is selected**, on two grounds and not on mass. The charge is a number on a gauge, which is the only way to implement the per-load-out charge schedule layer 2 correctly demands — a fixed-energy launcher fires the *light* load-out hardest. And it is temperature-blind: a launcher whose release speed moves 16% with the weather, on an aircraft released at 1.2 V_s, stalls aeroplanes on cold mornings. The hydraulic option gives the best profile and the shortest rail and is rejected on the pump, the oil, the cold-start behaviour and a metering valve whose failure mode is an aircraft off the end of the rail below flying speed.

### 3. The launcher, designed

| | |
|---|---|
| energy source | air, 30 bar abs charge, polytropic n = 1.35 |
| reservoir | 29.6 L (5.0× the swept volume), 24.2 kg |
| ram | 70.6 mm bore × 1.51 m piston, 4:1 rope purchase |
| **working stroke** | **6.05 m** — against layer 2's implicit 5.00 m, +21% |
| rail overall | 7.14 m in 3 spliced sections |
| rail elevation | 8.0° — **chosen**, see section 4 |
| energy stored / ideal | 1.012 — the friction, gravity and drag an energy balance cannot see |

The design is **closed on the integrated exit speed, not on an energy balance**: the reservoir and stroke are grown together at a fixed peak force until a full RK4 run of the real profile — polytropic gas force through the purchase, propeller thrust the engine is already making, gravity along the inclined rail, rail friction on the load still resting on it, and the aircraft's own drag at 20 m/s — reaches the required release speed.

At the governing load-out the acceleration peaks at **4.30 g** against a mean of 3.78 g, so **layer 2's single mean figure understates the airframe's peak longitudinal g by 14%**. Peak shoe load 2,478 N against the 2,612 N limit — **margin of safety +0.05, it passes, and layer 2's fitting needs no change.** Stroke time 547 ms.

One machine, three load-outs, one gauge:

| load-out | mass kg | V_exit m/s | charge bar | peak g | shoe N | shoe MS |
|---|---|---|---|---|---|---|
| light  (8 kg stores) | 46.22 | 18.87 | 19.30 | 3.41 | 1,540 | +0.70 |
| mid    (14 kg stores) | 52.22 | 20.06 | 24.36 | 3.86 | 1,983 | +0.32 |
| heavy  (20 kg stores) | 58.22 | 21.18 | 30.00 | 4.30 | 2,478 | +0.05 |

Every row is the same hardware at a different gauge reading, and every row exits at its own 1.2 V_s. The 3.0 kg shuttle is 4.9% of the launched mass; because the exit speed and the stroke fix the aircraft's own acceleration, its whole penalty appears as **charge pressure**, and it bites by running the receiver into the compressor's ceiling — above about 4 kg of shuttle the heavy load-out no longer makes its release speed.

### 4. At the instant of release

**Tip-off.** The shuttle pushes at the keel and the mass sits 190 mm above it, so while both rail pads are engaged the pad couple holds the difference. The instant the forward pad clears the rail end the couple has one arm left, and the aircraft rotates about the aft pad under the d'Alembert moment of its own 29.0 m/s²: **0.32° nose-up at 25.7°/s** — the dangerous direction on an aircraft released at 1.2 V_s. **R-OPS-1:** the holdback release or the gas cut-off must *lead* the forward pad's departure by at least the 500 mm pad spacing. It costs nothing at design time and cannot be met afterwards.

**The flight path.** The aircraft can hold a 0.111 gradient at release (6.4°) on `mass`'s corrected polar with `prop`'s selected blade — it **passes** `prop`'s own R-PROP-3 gate of 0.08 at 52.22 kg on a standard day. The rail points it at 8.0°, steeper than it can sustain, so it pays the difference out of kinetic energy at 0.28 m/s². **The rail angle is chosen, not assumed:** 8.0° is the elevation that puts the aircraft highest (13.9 m) over the 100 m obstacle gate. Below about 6.5° the gradient is sustainable indefinitely but the aeroplane barely climbs; above about 8.5° the zoom runs out of speed before the gate and the height at the gate *falls* with increasing rail angle. The maximum is interior and it is shallow — a common mistake in this class is to elevate the rail for obstacle clearance and get less of it. **R-OPS-2:** the autopilot must capture the sustainable gradient within 6.0 s of release.

**Crosswind — the tightest limit in the package.** At release the aircraft is at the lowest speed it ever flies, so a given crosswind is the largest sideslip it ever sees. With 50% of throw reserved for the transient, yaw governs at β = 10.7° against roll's 34.5°, giving a **3.81 m/s (7.4 kt) crosswind limit** — tighter than `rec`'s 8 m/s recovery limit. The rail is trainable, so with it within 30° of the wind the total-wind limit is about 7.6 m/s. **R-OPS-3:** the rail must be trainable through 360° inside the turnaround, or the launch wind limit *is* the cross component. Ground slope limit is ±6° along the rail on a ±3% release-speed tolerance; cross-slope is not a tolerance but a levelling procedure, **R-OPS-4**.

### 5. The launcher as a ground installation

Assembled launcher 152.4 kg; with the compressor, 197.4 kg — **3.8× the aeroplane**. The peak reaction along the rail is 2,605 N, of which 2,579 N is rearward and 363 N presses down. Held by friction alone that needs **395 kg of ballast** — 2.6× the launcher's own mass, and uncarriable. **3 driven stakes** replace it, which makes *"the site must take a stake"* a real siting constraint on rock, on hardstanding and on frozen ground. Overturning margin about the forward feet is +0.33. The receiver refills in 3.4 min at the heavy load-out — the launcher's own cycle floor, and nowhere near binding.

### 6. Mass sensitivity — where the launcher stops working

Release speed goes as √m and launch energy as m², so **the launcher grows twice as fast as the aeroplane**: 3.83% of launch energy for every 1% of mass. Three separate ceilings, and they are not the same number:

| ceiling | mass kg | on today's MTOW |
|---|---|---|
| compressor / receiver, 30 bar | 58.22 | +11.5% |
| layer 2's shoe limit load | 59.74 | +14.4% |
| `prop`'s climb gate 0.08 at release | 59.11 | +13.2% |
| **binding** | **58.22** | **+11.5%** |

That leaves +11% of growth at the mid load-out and **+0% at the heavy one** — the load-out the launcher was sized for. There is no margin there at all, and `mass` still carries a large share of empty mass as an estimate rather than a weighed part; anything that turns out heavy comes out of this at twice the rate. What buys margin, in order: a bigger wing (release speed goes as √(W/S), so energy goes as W²/S and area is the only linear lever); a stronger shoe fitting; a longer rail; a 40 bar compressor; and last, the two-store load-out.

### 7. The mission, time-stepped

**The profile as the package specifies it does not fly.** At 27 m/s and 3,000 m at 52.22 kg, `prop`'s solver returns throttle **0.908** with `feasible = True`. Flown anyway, **0.00 h of a 6.85 h sortie — 0% — is above 100% throttle.** Layer 1 states the same closure failure in words; this is the first place in the package where the *mission* is re-planned around it instead of the closure merely being re-stated.

**The profile it can fly** is the best-range speed on the corrected polar, 26.81 m/s, loitering at the best-endurance speed, 22.31 m/s. Fuel flow at every step is `prop`'s BEMT propeller and Willans engine model on `cav`'s corrected polar at the mass the aircraft has *at that step*; the stores come off at the turn and the return leg is flown on the empty-bay polar.

| leg | duration | cum h | km | fuel kg | mass kg | SoC Wh | peak thr |
|---|---|---|---|---|---|---|---|
| 1 start, warm-up, checks | 7.0 min | 0.12 | 0.0 | 0.100 | 52.12 | 137.1 | — |
| 2 catapult stroke + zoom | 0.1 min | 0.12 | 0.1 | 0.002 | 52.12 | 137.1 | — |
| 3 climb to cruise | 46.3 min | 0.89 | 58.6 | 0.611 | 51.51 | 137.1 | — |
| 4 cruise out | 2.38 h | 3.27 | 230.1 | 1.466 | 50.04 | 137.1 | 0.90 |
| 5 loiter / search | 30.0 min | 3.77 | 0.0 | 0.260 | 49.78 | 137.1 | 0.82 |
| 6 terminal run + release | 5.0 min | 3.86 | 0.0 | 0.051 | 49.73 | 132.0 | 0.89 |
| 7 stores away | 0.0 min | 3.86 | 0.0 | 0.000 | 35.73 | 132.0 | — |
| 8 egress / cruise home | 2.83 h | 6.69 | 273.5 | 1.399 | 34.34 | 137.1 | 0.77 |
| 9 descent to deploy height | 9.5 min | 6.85 | 15.3 | 0.020 | 34.32 | 137.1 | — |
| 10 recovery under canopy | 0.4 min | 6.85 | 0.0 | 0.000 | 34.32 | 136.5 | — |
| **total** | | **6.85** | **577.6** | **3.908** | **34.32** | **136.5** | **0.90** |

Reserves are stated separately and never spent above: 0.690 kg of fuel (15% of tank) and 136.5 Wh of 137.1 Wh usable battery at touchdown. The only leg that draws the pack is the terminal run, where `sys`'s 278 W load exceeds the 217 W the alternator makes at that rpm; the recovery leg runs the last 25 s on the battery alone with the engine shut down.

**Radius: 288.8 km as a ground radius**, climb and descent distance counted; 251.8 km on `mass`'s convention (mean of the two cruise legs only), against `mass`'s published 252 km at 27 m/s. The gap is the 59 km the climb covers and the 15 km the powered descent covers. Both are correct answers to different questions — an operator planning a target list needs the first, a performance engineer comparing polars needs the second — and neither is what layer 1 published.

**What it was sold as, and what it flies.** Layer 1's published mission is 294 km of radius with 30 minutes on station and four stores, in 7.25 h. This aircraft flies 289 km of ground radius with the same loiter and the same four stores in 6.85 h — but at 26.8 m/s, not 27. **The radius survived the re-baselining. The speed did not**, and every planning number that depends on transit time — responsiveness to a target, sorties per day, datalink geometry — is built on the speed.

### 8. Payload, radius and loiter

| stores | MTOW kg | V_exit m/s | charge bar | shoe N | radius km | sortie h |
|---|---|---|---|---|---|---|
| 4 | 52.22 | 20.06 | 24.36 | 1,983 | 288.8 | 6.85 |
| 2 | 45.22 | 18.67 | 18.51 | 1,471 | 306.2 | 7.18 |
| 0 | 38.22 | 17.16 | 13.46 | 1,031 | 337.4 | 7.78 |

Radius degrades **gently** with payload — the aircraft is drag-limited, not energy-limited, in cruise: two stores buy +6.0% and dropping the payload entirely buys +16.8%. The launcher does not degrade gently, because it goes as mass squared. **The column that matters is the charge:** the four-store aircraft launches at the compressor's ceiling with nothing left for a warm day, and the two-store aircraft launches with margin to spare. That is the same conclusion `mass` reached from the weight statement, reached here from the ground equipment.

Radius trades against time on station at **0.76 km per minute of loiter**, very nearly linearly, so a planner can trade the two without a table. It is also a small price: two extra hours on station costs 91 km, about 29% of the radius, because loiter at the best-endurance speed is cheap and transit at 27 m/s is slow. **This is a loiterer that happens to have range, not a long-range aircraft that can hold.**

### 9. Launch and recovery sites

**Launch.** Site length 17.14 m by 30 m wide — or a 923 m² circle if the rail must train to any wind — on a surface that takes 3 driven stakes. **The obstacle surface is computed from the trajectory, not from a rule of thumb: a clear plane rising at 0.111 (1 in 9.0) from the rail end**, over a corridor 30 m wide spreading to 60 m at 1 km. It is quoted at the *sustainable* gradient and not at the zoom, deliberately: the zoom is worth 16 m in the first 114 m and it is real, but it is bought with speed and a siting rule that depends on it is a rule that fails on the day it matters.

**Density altitude is where this class of aircraft is lost.**

| ceiling | density altitude m |
|---|---|
| compressor / receiver, 30 bar | 2,096 |
| layer 2's shoe limit load | 2,648 |
| `prop`'s climb gate 0.08 | 1,022 |
| **binding** | **1,022** |

1,022 m of density altitude is a sea-level field at ISA+30 °C — 45 °C ambient — or a 1,022 m field on a standard day. Neither is exotic, and the second is most of the world's high ground. The unwelcome half of the finding is that **the aircraft runs out of climb gradient before the launcher runs out of charge** (1,022 m against 2,096 m), so the cheap fix — a 40 bar compressor and receiver — moves the wrong ceiling. What moves the binding one is thrust or mass, and today the only lever is the two-store load-out. `prop` states the hot-and-high case as UNCHECKED and layer 1 says NOBODY OWNS THAT CASE. **This is that case, checked, and it does not close.**

**Recovery.** From 150 m at `rec`'s 6.0 m/s the canopy is down in 25.0 s, which is 200 m of drift at `rec`'s 8 m/s wind limit. Biased upwind against a 2 m/s forecast error and added to `sys`'s 100 m navigation CEP *requirement*, the footprint is a **150 m radius — 7.07 hectares — and 28.27 ha if the bias is not flown.** The recovery site is two orders of magnitude larger than the launch site and it is the harder one to find: no glide path to steer on, no go-around, and the bias is an operational procedure with no hardware behind it. Separately, `sys`'s glide analysis puts 42 km between recovery areas if the aircraft is to be within gliding distance of one at all times — a siting constraint that section 11's loss rate depends on.

### 10. Logistics and support

Ground support equipment totals **302.4 kg**, of which only the launcher and the compressor are designed here. Per sortie the aircraft eats 3.91 kg of Jet-A and **five one-shot pyrotechnic items** — 4 reefing cutters, a mortar gas generator and an airbag inflator. That is the logistics signature of the recovery system `rec` designed, and it is what the FMECA cares about: the cutter no-fire is a per-*demand* probability, spent afresh every sortie, so no amount of flying builds confidence in the next one. Pyrotechnics also carry shelf lives, a transport classification and a magazine, none of which any module has costed.

**Turnaround is parachute-limited, not aircraft-limited.** The longest serial station is the 30 minutes of canopy repack and cutter fitting, against 153 total person-minutes; adding crew past 6 buys nothing, and the two ways to beat it are both hardware — a second packed canopy assembly as a line-replaceable unit, or a second airframe. The minimum detachment is six, set not by workload but by qualifications: the rigger and the armourer are separate tickets and one of them is the critical path.

The maintenance schedule is keyed entirely to intervals other modules set, and **every one of them is labelled ASSUMED by the module it comes from**: `flutter`'s 200 flight-hour composite interval (= 29 sorties at this sortie length), its 6 g impact trigger, a shoe NDI every 500 launches, and a 1,000-sortie design life = 6,855 flight hours. Note that `flutter` computes its own sortie at 5.86 h on layer 1's mission, so its hours-to-sorties conversion and this one differ by +17% — which matters because one interval is counted in hours and another in launches. **The engine TBO is the real hole: no module in this package states one**, and on a two-stroke heavy-fuel engine it is likely to be the shortest interval of all and the one that sizes the spares float.

**Transport.** The aircraft breaks into 5 cases sized from `loft`'s and `pd`'s geometry — 3.04 m³ and 224.7 kg of shells. One complete system is 579 kg in 3.04 m³: 58% of a 1-tonne pickup's payload but 202% of its bed, **before** the 7.14 m rail, which does not go in a bed at all. **The rail is the transport driver**, and it is the one item section 3 could not shorten, because its length is set by layer 2's shoe limit load and the aircraft's mass. The realistic answer is a light 4×4 with a trailer, or two vehicles per system.

### 11. Sortie generation

| constraint | sorties per aircraft per day |
|---|---|
| sortie length + turnaround | 2.15 |
| sortie + turnaround + maintenance | 2.11 |
| launcher cycle (one rail) | 283.15 |
| **binding** | **2.11** |

**The binding constraint is the sortie, not the turnaround and not the launcher** — a 6.85 h sortie against a 16 h duty day, with a 0.60 h turnaround and a 3.4 min launcher recharge. That is unusual for a catapult-launched system of this size, and it is a direct consequence of section 7: the aircraft cruises at 26.81 m/s — its own best-range speed, which is now also the derived design cruise speed of 26.82 m/s — and a slow aeroplane on a long radius spends the day in the air. This sentence used to blame a cruise point that did not close; the cruise point closes, and the sortie is long because the aeroplane is economical, not because it is power-limited.

`sys`'s fault tree then does most of the damage. At **42% probability of abort per sortie**, 2.11 launches a day become **1.22 completed missions a day**, and a detachment needs 1.73 launches for every mission it must complete — a planning, consumables and fuel factor at once, and nothing upstream states it as one. At 0.0266 loss of aircraft per sortie the expected airframe life is **38 sorties** against `flutter`'s 1,000-sortie design life: the aircraft is expected to be lost about 27 times over before it reaches the fatigue life the structure was sized to. That is not a contradiction — it is a statement about what the design life is *for*, and about the fact that the structure is not what limits this aeroplane's service life. The largest single term is the engine, `sys`'s in-flight shutdown beyond gliding distance of a recovery area, and the fix is the 42 km recovery-area spacing `sys` already computed. Both numbers rest on failure rates `sys` explicitly labels as **class figures with a named basis, not demonstrated reliability**.

At a fixed radius, halving the time on station buys a few percent and halving the payload buys a few percent; **halving the radius buys +70%**. The lever is basing, not the aeroplane. A second airframe on the same launcher and the same crew gives 4.21 sorties a day from the pair, because the ground organisation is idle for most of a 6.9 h sortie.

### 12. Upstream findings

Layers 1–2 are not edited. Three findings are recorded instead.

**U-1 — `fischer26m_sd.py`, `joint_report()`, `a = v_to ** 2 / (2 * 5.0)` (twice).** The shoe allowable is not independent of a stroke: it *is* 1.5·m·v_to²/(2L) at L = 5.0 m. With a 3.0 kg shuttle the energy at the shuttle is 13,732 J, so even a perfectly constant force at the allowable needs **5.26 m**, and the buildable pneumatic design needs **6.05 m** (+21%). Nothing in layer 2 is wrong as a *fitting size* — the allowable is a capability and the fitting meets it — but the sentence "design to 3,918 N ultimate" is only true if somebody builds a 6.05 m rail, and no module said so.

**U-2 — `fischer26m_sd.py`, `joint_report()`, "holds every load-out to the same 3.6 g".** The table immediately under that sentence prints 3.63, 4.10 and 4.57 g. On a *fixed* stroke a = v_to²/2L and v_to² goes as mass, so the acceleration goes as **mass** and a charge schedule cannot flatten it. What flattens it is a variable stroke — 3.97, 4.48 and 5.00 m for a common 4.57 g — which is a launcher with a movable holdback, not one with a pressure gauge. Corrected sentence: *"holds every load-out to its own 1.2 V_s, at 3.63 to 4.57 g"*. This file takes the other branch: it accepts the spread and sizes the rail so the heaviest load-out stays inside the shoe allowable.

**U-3 — `fischer26m_mass.py`, `cruise_point()` / `mission()`: `feasible` is computed and not read.** `prop`'s solver returns a throttle and a feasibility flag; at the design cruise point it returns 0.908 and `True`, and `mission()` integrates that point into a published radius without testing either. **The defect is the missing test, not the value of the flag.** Today the flag is True, so nothing currently published is wrong and the defect is LATENT — it was live one revision ago, when the design cruise speed was a typed 30 m/s, and it goes live again on any hot day or mass growth because nothing in the integrator will notice. Quantified: 0.00 h of a 6.85 h sortie above 100% throttle, peaking at 0.903. Suggested fix, unchanged: `mission()` should refuse a leg whose throttle exceeds 1.0 and return `ok=False` with the speed and altitude at which it first does, the way it already refuses a climb it cannot fly. A guard that is only correct while the design happens to close is not a guard.

### 12b. Two orphaned requirements, accepted here

The cross-check's D3 list holds requirements one module stated and none accepted. Two of them are operations', because neither can be closed by analysis and both have a cost and a schedule.

**D3-4 — firewall fire test, fire detection, extinguishing.** Stated by `install`; no owner. It cannot be computed — it needs a burner test to a standard — so it is accepted here as a **programme item** with an acceptance number: a firewall burner test to FAR 23.1191/AC 20-135 (2,000 °F flame, 15 minutes, no burn-through) on the installed firewall and its penetrations, plus a detection channel on the crew display. The operational half is this file's and it is **not written yet**: the turnaround in section 10 contains **no task** touching fire, cooling or extinguishing, and the detachment refuels 2.11 times a day beside a hot engine. Priced from this file's own schedule, a shutdown-and-cool hold sits in the fuel station, which carries slack against the critical chain — so it is free up to that slack and costs makespan minute-for-minute after it.

**D3-5 — vibration qualification of the avionics, camera and both masts.** Stated by `install` against a **measured** engine spectrum; `sys` sizes the avionics but not to a vibration environment. Also a programme item, and the one with a schedule consequence: every maintenance interval in section 10 is inherited from `flutter` and `mfg` and every one is labelled ASSUMED there, precisely because no vibration environment exists to set them against. R-OPS-VIB: measure the spectrum on the installed engine over the mission rpm range; qualify the avionics, camera and mast drives to it per MIL-STD-810H method 514.8 (or the measured spectrum, whichever is more severe); re-issue the intervals against the measured environment. Until that is done the 2.11 sorties/day figure rests on assumed intervals, and this page says so rather than averaging them quietly.

The other six D3 orphans are resolved elsewhere: the wing-body fillet, the mass-item z/y coordinates, the belly-width closure and the EW payload specification in `pd`; the reefing design, accepted and designed, in `rec`; skin buckling between ribs belongs to `lam`, which owns the rib pitch it sets.

### 13. What this layer does not close

No launcher has been built and no stopwatch has been run over a turnaround — every crew time is an estimate with a stated basis · the launcher's *structure* is not designed here, only the loads it must carry · the rudder throw the crosswind limit is computed against is itself assumed, because layer 2 never sizes the rudder · the 150 m deployment height must be checked against `rec`'s own minimum safe recovery altitude, and the footprint is linear in it · the shoe pad spacing and CG height that set the tip-off are assumptions, since no module draws the shoe · `cav` resolves only "stores installed" and "four bays open", so the two-store outbound leg is flown on the conservative end of a band this package cannot resolve · every maintenance interval is inherited and every one is labelled ASSUMED by its source · **no engine TBO exists anywhere in the package** · and the 42% abort probability that halves the sortie rate is an estimate built on class failure rates, not on a fleet.

### 14. Data provenance

**CALCULATED / DESIGN**, computed by `fischer26m_ops.py` and re-runnable. The shoe allowable and layer 2's EXCEEDED verdict are layer 2's own rule re-evaluated on layer 2's own masses, reproduced rather than copied. The launcher is closed by RK4 integration of the real force profile — gas, thrust, gravity, friction and drag — not by an energy balance, and the integration lands exactly on the rail end so the answer is a property of the machine and not of the step size. The mission is time-stepped leg by leg on `prop`'s BEMT propeller and Willans engine model over `cav`'s corrected polar via `mass.cruise_point()`, with the mass carried forward and the store release and bay opening at the turn; fuel flow is interpolated from a 21-point table of those solves per speed, altitude and bay state, and `selfcheck()` asserts the interpolation matches a direct solve to better than 0.5%. Climb is `mass.climb_leg()`. Reliability is `sys.fault_tree()` unchanged. Inspection intervals are `flutter`'s and `mfg`'s, unchanged and still labelled ASSUMED there. `selfcheck()` runs **60 assertions** covering the scaling laws, the gas energy balance, step-independence of both integrators, monotonicity in mass and payload, the limiting cases, the tip-off scaling and the fuel book. Nothing here has been flown, launched, packed or timed.

<details>
<summary>Full calculator output</summary>

```
============================================================================================
FISCHER 26-M — OPERATIONS: LAUNCH, MISSION, BASING AND SUPPORT
============================================================================================
  MTOW 52.22 kg (mid load-out) | empty 33.62 kg | fuel 4.60 kg | 4 x 3.5 kg stores
  every number below is computed by this file or imported from the module
  that computed it; nothing from layers 1-2 is retyped.

============================================================================================
1. WHAT THE LAUNCHER INHERITS — the constraints, before any design
============================================================================================
  layer 1's published MTOW              40.67 kg
  the MTOW this package now carries     52.22 kg   (+28.4%)
  release speed 1.2 Vs, sea level       17.70 -> 20.06 m/s   (+13.3%)
  aircraft kinetic energy at release    6,372 -> 10,506 J   (+64.9%)
  Energy goes as m*v^2 and v^2 goes as m/S, so launcher energy goes as m^2 at fixed wing
  area. A 27% heavier aeroplane is a 61% bigger launcher. That is the whole of section 1's
  problem.

  LAYER 2'S SHOE ALLOWABLE, rebuilt from its own rule
    governing load-out                heavy  (20 kg stores) at 58.22 kg
    stroke it is implicitly sized on  5.00 m   (sd.joint_report(), a bare literal)
    acceleration at that stroke       44.9 m/s^2 = 4.57 g
    shoe LIMIT load                    2,612 N
    shoe ULTIMATE load  (x1.5)        3,918 N
    This is the ceiling on every launcher below. The shuttle may not pull harder than 2,612
    N on any load-out without invalidating layer 2's fitting, its backing frame and
    `flutter`'s fatigue life for that fitting. It is a design driver, not a check.

  LAYER 2'S VERDICT AT THE NEW MASS — reproduced from its own rule
    Layer 2 re-runs its catapult interface at the re-baselined mass and
    reports it EXCEEDED. Rebuilt here from the same masses and the same
    rule, at the heavy load-out (58.22 kg) against layer 1's 40.67 kg:
      exit speed             17.70 ->  21.18 m/s   +19.7%   (v goes as sqrt m)
      launch kinetic energy  6,372 -> 13,059 J   +105.0%   (goes as m^2)
      shoe reaction, limit   1,274 ->  2,612 N   +105.0%   (at layer 2's own 5.0 m)
    Layer 2's closing words on that block are 'NOT CLOSED, AND NOT CLOSEABLE HERE: the
    launcher stroke is a ground-equipment parameter no layer of this package owns.' THIS
    FILE OWNS IT. Sections 2 to 6 design the launcher, and the answer to layer 2's own
    alternative — 'either the stroke lengthens (energy is fixed by mass and exit speed; only
    a is free) or the heavy load-out is deleted' — is the FIRST branch, quantified: the
    stroke lengthens from 5.0 m to the value section 3 closes on, and the shoe fitting layer
    2 already sized is then adequate without change, at a positive margin. What lengthening
    the rail does NOT recover is growth beyond today's heavy load-out, and section 6 states
    where that wall is.

============================================================================================
2. THE ENERGY SOURCE — sized three ways to the same job
============================================================================================
  the job: put 13,059 J into a 58.22 kg aeroplane and 673 J into a
  3.0 kg shuttle = 13,732 J at the shuttle, without exceeding layer 2's
  2,612 N shoe limit load at any point of the stroke.

  MINIMUM CONCEIVABLE STROKE = E / F_limit = 5.26 m, at a perfectly
  constant force. Layer 2's implicit 5.00 m stroke (sd.joint_report()) is SHORTER than
  that, so no launcher of any architecture fires the heavy load-out off a
  5.0 m stroke inside layer 2's own fitting. That is finding U-1.

  architecture               pk/mean  stroke   store  store mass   exit speed over
                               force       m                  kg     -30..55 C
  elastic cord (bungee)         1.48    7.79   17.0kJ        14.2    -8.1%   +6.7%
  pneumatic, air receiver       1.14    6.00   28.6L        23.4    +0.0%   +0.0%
  hydraulic, N2 accumulator     1.05    5.52   10.4L        90.4    -8.1%   +6.7%
  The temperature columns are the physics of each store, not a margin. Rubber is an ENTROPIC
  spring: retractive stress goes as absolute temperature, so the energy held at a fixed
  stretch goes as T and the exit speed as sqrt(T). Across the engine's own -30 to 55 C
  qualification band that is a 16% spread in release speed from ambient temperature alone,
  and the cold end is worse than the ideal law because natural rubber strain-crystallises
  below about 0 C. A gas charged to a GAUGE PRESSURE has no first-order temperature
  sensitivity at all: the expansion work is a function of p0, V0 and the expansion ratio,
  and the crew sets p0 on a gauge. A sealed nitrogen accumulator sits between the two — its
  precharge does move with temperature, and it has to be re-set, and at the cold end the oil
  viscosity that the metering valve depends on has changed by an order of magnitude.
  SELECTION: PNEUMATIC. It wins on the two things that actually decide this. First, the
  charge is a number on a gauge, which is the only way to implement the per-load-out charge
  schedule layer 2 correctly demands - a fixed-energy launcher fires the light load-out
  hardest. Second, it is temperature-blind, and a launcher whose release speed moves 16%
  with the weather on an aircraft launched at 1.2 Vs is a launcher that stalls aeroplanes on
  cold mornings. The bungee is lighter to buy and it is what this class of UAV usually uses;
  it is rejected here because this aircraft has already grown 27% and has no speed margin
  left to spend on ambient temperature. The hydraulic option gives the best force profile
  and the shortest rail and is rejected on the pump, the oil, the cold-start behaviour and a
  metering valve whose failure mode is an aircraft off the end of the rail below flying
  speed.

============================================================================================
3. THE LAUNCHER, DESIGNED — stroke, geometry and the integrated profile
============================================================================================
  3.1  EXPANSION-RATIO TRADE — reservoir against rail, at a fixed peak force

     V_end/V_0   rail m  reservoir L  vessel kg  peak/mean  exit m/s
          1.05     5.44        106.6       87.0       1.03     21.07
          1.10     5.62         55.1       45.0       1.07     21.07
          1.20     5.98         29.3       23.9       1.14     21.06
          1.40     6.69         16.4       13.4       1.27     21.04
          1.70     7.72         10.8        8.8       1.47     21.02
          2.20     9.40          7.7        6.3       1.79     20.98
    r = 1.20 is taken. Below it the reservoir grows fast for a rail that barely shortens;
    above it the rail grows fast for a bottle that barely shrinks, and the profile gets
    peakier, which costs shoe margin. Every row is sized to the same IDEAL energy, so every
    row falls short of the 21.18 m/s the governing load-out needs — by the friction, gravity
    and drag an energy balance cannot see, and by a little more as the rail lengthens. That
    shortfall is why 3.2 closes the design on the INTEGRATED exit speed instead.

  3.2  THE MACHINE
    energy source                    air, 30 bar abs charge, polytropic n = 1.35
    reservoir                           29.6 L   (5.0 x the swept volume)
    receiver mass (membrane x2.0)       24.2 kg
    ram bore                            70.6 mm   piston stroke 1.51 m
    rope purchase                        4.0 : 1
    SHUTTLE STROKE (rail working)       6.05 m
    rail overall (holdback + runout)    7.14 m   (+18% ASSUMED for the
                                             holdback bay and the shuttle arrestor)
    rail elevation                       8.0 deg
    energy stored / ideal energy       1.012   the friction, gravity and drag
                                             losses the ideal sizing cannot see
    The rail is 6.05 m of working stroke against layer 2's implicit 5.00 m — +21%. It is not
    a choice: the shoe limit load caps the force, the required release speed at the heavy
    load-out fixes the energy, and stroke = energy / mean force follows. The only ways to
    shorten it are a stronger shoe fitting, a lighter aeroplane or a bigger wing.

  3.3  THE ACCELERATION PROFILE, INTEGRATED — governing load-out (58.22 kg)

       t ms     x m   v m/s   a m/s^2    a g   shoe N   p bar
        0.0    0.00    0.00      42.2   4.30    2,478   30.00
      144.0    0.44    6.04      41.4   4.22    2,429   29.43
      225.0    1.06    9.35      40.2   4.10    2,361   28.64
      260.0    1.41   10.75      39.6   4.04    2,325   28.21
      288.0    1.73   11.85      39.1   3.99    2,292   27.83
      330.0    2.26   13.47      38.2   3.90    2,240   27.22
      360.0    2.68   14.61      37.5   3.83    2,199   26.75
      387.0    3.09   15.61      36.9   3.76    2,162   26.31
      416.0    3.56   16.67      36.2   3.69    2,120   25.82
      440.0    3.97   17.53      35.5   3.62    2,084   25.40
      464.0    4.40   18.38      34.8   3.55    2,048   24.98
      483.0    4.75   19.03      34.2   3.49    2,019   24.63
      504.0    5.16   19.74      33.6   3.43    1,986   24.25
      525.0    5.58   20.45      33.0   3.37    1,953   23.87
      546.0    6.02   21.13      32.4   3.31    1,920   23.48
      547.5    6.05   21.18      32.4   3.30    1,918   23.45

    peak acceleration     42.2 m/s^2 = 4.30 g
    mean acceleration     37.1 m/s^2 = 3.78 g   (what layer 2 computes)
    peak / mean           1.14   — layer 2's single figure understates the airframe's
                               peak longitudinal g by 14%
    stroke time            547 ms
    PEAK SHOE FORCE      2,478 N against layer 2's 2,612 N limit
    margin of safety     +0.05   PASSES

  3.4  THE CHARGE SCHEDULE — one machine, three load-outs

    load-out                  mass kg  V_exit  charge bar   peak g   shoe N  shoe MS
    light  (8 kg stores)        46.22   18.87       19.30     3.41    1,540    +0.70
    mid    (14 kg stores)       52.22   20.06       24.36     3.86    1,983    +0.32
    heavy  (20 kg stores)       58.22   21.18       30.00     4.30    2,478    +0.05
    Every row is the SAME hardware at a different gauge reading, and every row exits at its
    own 1.2 Vs. That is what layer 2's charge schedule asks for and what a fixed-energy
    launcher — a bungee wound to a fixed number of turns — cannot do: on a fixed charge the
    light load-out is fired hardest, which is the one carrying the least structure.

  3.5  THE SHUTTLE, AND WHAT IT COSTS
    at the governing load-out (58.22 kg), charge re-solved so every row still exits at 1.2 Vs

     shuttle kg  % launched  charge bar  exit m/s  vs 1.2Vs   peak g   shoe N
            0.0        0.0%       28.51     21.18     +0.0%     4.30    2,478
            1.5        2.5%       29.26     21.18     +0.0%     4.30    2,478
            3.0        4.9%       30.00     21.18     -0.0%     4.30    2,478
            4.5        7.2%       30.00     20.91     -1.3%     4.20    2,416  SHORT: at the cap
            6.0        9.3%       30.00     20.65     -2.5%     4.09    2,357  SHORT: at the cap
    The 3.0 kg shuttle is 4.9% of the launched mass and takes that share of the energy with
    it, all of which is then thrown into the arrestor and lost. The airframe's g and the
    shoe force do not move with it — the exit speed and the stroke fix those — so the
    penalty is entirely charge pressure, and it bites by running the receiver into the
    compressor's ceiling on the heavy load-out. The shuttle also has to be stopped from 21
    m/s in under a metre at the end of every stroke, so it cannot be made arbitrarily light.
    Its mass is an ASSUMPTION of this file and it is the launcher parameter a real design
    iteration would move first.

============================================================================================
4. AT THE INSTANT OF RELEASE — tip-off, flight path, crosswind, slope
============================================================================================
  4.1  TIP-OFF
    pad spacing on the keel             500 mm   (DESIGN CHOICE)
    CG above the shoe/pad plane         190 mm
    CG relative to the aft pad         -132 mm   (negative = CG is FORWARD of it)
    pitch inertia about the aft pad   16.02 kg.m^2   (dyn's Iyy 15.12 + m d^2)
    acceleration at the rail end       29.0 m/s^2 = 2.96 g
    unbalanced nose-up moment         288.1 N.m
    angular acceleration              17.98 rad/s^2
    time on one pad                    24.9 ms   (pad spacing / exit speed)
    ROTATION AT RELEASE                0.32 deg   pitch rate 25.7 deg/s, nose-up
    The direction is what matters. The shuttle pushes at the keel and the mass sits 190 mm
    above it, so the d'Alembert moment is nose-UP, and an aircraft released at 1.2 Vs has
    1.44 in CL between it and the stall — 0.32 deg of it is spent on the tip-off before the
    autopilot has a sample. The rotation is small because the pad spacing is short and the
    exit speed is high; it grows as the SQUARE of the pad spacing and inversely with exit
    speed, so a longer-legged shoe on a slower launch is where this bites.
    REQUIREMENT R-OPS-1. The holdback release or the gas cut-off must LEAD the forward pad's
    departure from the rail end by at least the 500 mm pad spacing, so that the shuttle is
    no longer driving when the couple loses its second arm. If it does not, the tip-off
    above is what the airframe gets; if it does, the tip-off is set by the residual lift
    imbalance instead and is smaller. This is a rail-end geometry requirement and it costs
    nothing to meet at design time and cannot be met afterwards.

  4.2  THE FLIGHT PATH THE RAIL GIVES vs THE ONE THE AIRCRAFT CAN HOLD

     rail deg  charge bar  exit m/s  sustainable    dV/dt  t to 1.1Vs  h at gate
                                        gradient    m/s^2           s          m
            5       24.01     20.06        0.111    +0.23       never        8.7
            6       24.13     20.06        0.111    +0.06       never       10.5
            7       24.24     20.06        0.111    -0.11        15.3       12.2
            8       24.36     20.06        0.111    -0.28         6.0       13.9
            9       24.48     20.06        0.111    -0.45         3.7       11.2
           10       24.59     20.06        0.111    -0.62         2.7        9.0
           12       24.82     20.06        0.111    -0.95         1.8        7.0
           14       25.05     20.06        0.111    -1.29         1.3        6.0
           16       25.27     20.06        0.111    -1.62         1.0        5.5
    'never' = dV/dt is positive at that rail angle, so the aircraft
    ACCELERATES away from release and never reaches 1.1 Vs. The speed
    margin is not on a clock there and R-OPS-2 has nothing to bound;
    the height at the gate is then set by the 100 m gate itself,
    not by where the speed ran out.
    The aircraft can hold a 0.111 gradient at release — 6.4 deg — on `mass`'s corrected
    polar with the propeller `prop` selected, against `prop`'s own R-PROP-3 gate of 0.08. It
    PASSES that gate at 52.22 kg on a standard day. The rail points it at 8.0 deg, a 0.139
    gradient, so the aircraft leaves climbing more steeply than it can sustain and pays the
    difference out of kinetic energy at 0.28 m/s^2. That is deliberate — the zoom is what
    buys obstacle clearance — but it is a TIMED manoeuvre, and nothing upstream says so.
    RAIL ELEVATION IS CHOSEN, NOT ASSUMED: 8.0 deg is the angle that puts the aircraft
    highest (13.9 m) over the 100 m obstacle gate. Below 6.4 deg — the sustainable gradient
    itself — the rail is shallower than the aircraft can hold, dV/dt is positive, and the
    speed margin is sustainable indefinitely (the 'never' rows above), but the aeroplane
    barely climbs; above 8.0 deg the zoom runs out of speed before the gate and the height
    at the gate FALLS with increasing rail angle. The maximum is interior and it is shallow
    — a common mistake in this class is to elevate the rail for obstacle clearance and get
    less of it.
    REQUIREMENT R-OPS-2. The autopilot must capture the sustainable climb gradient within
    6.0 s of release at 8.0 deg rail elevation, at MTOW, sea level, standard day. That is
    the time the launch zoom takes to eat the speed margin down to 1.1 Vs. It shortens with
    mass, with density altitude and with any rail angle chosen for a taller obstacle, and
    section 9 re-computes it hot and high.

  4.3  CROSSWIND
    release speed                     20.06 m/s   — the slowest the aircraft ever flies
    Cn_beta (dyn, = layer 2's)       +0.0603 /rad
    Cl_beta (dyn, = layer 2's)       -0.0762 /rad
    rudder effectiveness tau           0.707   at 35% chord, thin-aerofoil
    Cn_dr                            -0.0648 /rad
    Cl_da (dyn)                      +0.2632 /rad
    throw allowed on the transient       50%   (ASSUMED; the rest is gust reserve)

    axis         usable throw deg   sideslip deg   crosswind m/s     kt
    yaw                      10.0           10.7            3.81    7.4
    roll                     10.0           34.5           13.81   26.8
    CROSSWIND LIMIT  3.81 m/s (7.4 kt), governed by YAW
    This is the tightest operational limit in the whole package — tighter than `rec`'s 8 m/s
    recovery wind limit, and it is not a coincidence: the aircraft is released at the lowest
    speed it ever flies, so a given crosswind is the largest sideslip it ever sees. Layer 2
    explicitly does not size the rudder (`sys`, section 1: no crosswind case, no engine-out
    yaw), so the 20 deg rudder throw this is computed against is itself an assumption. The
    operational answer is the rail: it is trainable in azimuth and it is pointed into wind,
    so the limit is on the CROSS component and a 3.8 m/s cross component with the rail
    within 30 deg of the wind means a total wind limit of about 7.6 m/s. The requirement
    that follows is R-OPS-3: the rail must be trainable through 360 deg by two people in
    under the turnaround time in section 10, or the launch wind limit is the cross component
    above and nothing else.

  4.4  GROUND SLOPE UNDER THE RAIL
    charge held at the nominal 24.36 bar; the slope tilts the whole rail

     slope deg  rail deg  exit m/s  vs required            
            -6       2.0     20.36       +1.50%
            -4       4.0     20.26       +1.00%
            -2       6.0     20.16       +0.50%
            +0       8.0     20.06       -0.00%
            +2      10.0     19.96       -0.50%
            +4      12.0     19.86       -0.99%
            +6      14.0     19.76       -1.49%

    SLOPE LIMIT +6 deg on the release-speed tolerance of +-3%.
    Uphill is the dangerous direction and it is the one that also raises the obstacle. The
    limit above is on EXIT SPEED alone; the flight-path limit in 4.2 is tighter uphill,
    because a rail tilted up by the slope is a rail pointing further above the sustainable
    gradient. Cross-slope is a separate and harder limit: it puts the aircraft into a bank
    at release with no airspeed margin to correct it, and the answer is not a tolerance but
    a procedure — the launcher is levelled in roll on its own screw feet before every
    launch, and R-OPS-4 is that the frame carries a bubble level with a 1 deg graduation and
    the levelling is a card item, not a judgement.

============================================================================================
5. THE LAUNCHER AS A GROUND INSTALLATION
============================================================================================
  5.1  MASS BUDGET
    rail, 7.14 m in 3 spliced sections              49.3 kg
    ram, 71 mm bore x 1.51 m                        17.2 kg
    air receiver, 29.6 L at 30 bar                  24.2 kg
    frame, legs, training ring, screw feet          49.8 kg
    shuttle, cradle and rope end                     3.0 kg
    wire rope, sheaves, arrestor                     9.0 kg
    LAUNCHER, assembled                            152.4 kg
    + compressor (separate item)                    45.0 kg
    GROUND EQUIPMENT TOTAL                         197.4 kg   = 3.8 x the aeroplane

  5.2  REACTION INTO THE GROUND
    peak reaction along the rail        2,605 N   (shoe force + shuttle inertia)
    rearward component                  2,579 N
    downward component                    363 N
    launcher weight                     1,495 N
    normal force available              1,857 N
    normal force needed at mu=0.45       5,732 N
    BALLAST REQUIRED                      395 kg   if held by friction alone
    or DRIVEN STAKES                        3 off   at 2,000 N each, x2.0 design factor,
                                                  carrying the whole rearward reaction
    overturning moment                  1,677 N.m   about the forward feet
    restoring moment                    2,229 N.m   -> MS +0.33  stable
    The ballast figure is the honest one and it is the reason launchers of this class are
    staked and not weighted: 395 kg of ballast is 2.6 times the launcher's own mass and
    cannot be carried. 3 driven stakes replace it, and the price is that the site must take
    a stake — which is a real siting constraint on rock, on hardstanding and on frozen
    ground, and section 9 carries it as one. On a surface that will not take a stake the
    launcher must be anchored to the vehicle that brought it, and the vehicle then becomes
    the ballast.

  5.3  CHARGE TIME AND CYCLE
    receiver 29.6 L, compressor 250 L/min free air delivered (ASSUMED)

    load-out                  charge bar   free air L   fill min
    light  (8 kg stores)           19.30          535        2.1
    mid    (14 kg stores)          24.36          683        2.7
    heavy  (20 kg stores)          30.00          848        3.4

    The charge is the launcher's own cycle floor: 3.4 min at the heavy load-out.
    It is not the turnaround floor — section 11 shows the aircraft takes longer than the
    launcher does — but it becomes the floor the moment two aircraft share one rail, and
    that is the case the detachment in section 10 is sized for. A second receiver charged in
    parallel halves it and costs 24 kg.

============================================================================================
6. MASS SENSITIVITY — at what mass does this launcher stop working?
============================================================================================
  release speed goes as sqrt(m), so dV/dm = V/2m = 0.192 m/s per kg
  launch energy goes as m^2, so dE/dm  = 2E/m = 402 J per kg
  at 52.22 kg that is 0.96% of release speed and 3.83% of launch
  energy for every 1% of mass — the launcher grows twice as fast as the
  aeroplane does, which is why every kilogram found by `mass` lands here.

    mass kg  V_exit  charge bar   peak g   shoe N  shoe MS  climb grad   verdict
      45.00   18.62       18.34     3.32    1,456    +0.79       0.156   ok                    
      52.22   20.06       24.36     3.86    1,983    +0.32       0.111   ok                    
      54.00   20.40       25.97     3.99    2,124    +0.23       0.102   ok                    
      57.66   21.08       29.45     4.26    2,429    +0.08       0.086   ok                    
      60.00   21.50       31.78     4.44    2,635    -0.01       0.077   CHARGE/SHOE/CLIMB     
      63.00   22.03       34.90     4.66    2,909    -0.10       0.066   CHARGE/SHOE/CLIMB     
      66.00   22.55       38.17     4.88    3,197    -0.18       0.057   CHARGE/SHOE/CLIMB     

  THE THREE CEILINGS
    compressor / receiver, 30 bar        58.22 kg   (+11.5% on today's MTOW)
    layer 2 shoe limit load              59.74 kg   (+14.4%)
    prop climb gate 0.08 at release      59.11 kg   (+13.2%)
    BINDING CEILING                      58.22 kg   — charge
  The launcher stops working at 58.22 kg, and the constraint that stops it is the charge.
  Read that against the aeroplane: MTOW today is 52.22 kg at the mid load-out, which leaves
  11.5% of growth — but the HEAVY load-out is already 58.22 kg, which is +0.0%. There is no
  growth margin at all on the load-out the launcher was sized for. `mass` still carries a
  large share of empty mass as an estimate or an allocation rather than a weighed part; any
  of it that turns out heavy comes straight out of this, at twice the rate, because launcher
  energy goes as the square.
  What buys margin, in order of how much it buys per unit of pain: a bigger wing (release
  speed goes as sqrt(W/S), so energy goes as W^2/S and area is the only linear lever), a
  stronger shoe fitting and backing frame (it moves the shoe ceiling but not the compressor
  one), a longer rail (same), a 40 bar compressor and receiver (moves the compressor ceiling
  only, and costs receiver mass linearly in pressure), and last, dropping to a two-store
  load-out, which `mass` has already costed as the fallback product.

============================================================================================
7. THE MISSION, TIME-STEPPED — nine legs with a clock on them
============================================================================================
  7.1  THE PROFILE AS THE PACKAGE SPECIFIES IT
    layer 1/2 design cruise: 26.82 m/s at 3,000 m, and `mass` adjudicates its
    published radius at that point. At 52.22 kg the engine holds it:

     altitude m  throttle     L/D   verdict
              0     0.731   11.91   ok
          1,000     0.781   12.39   ok
          2,000     0.839   12.82   ok
          2,500     0.872   13.01   ok
          3,000     0.908   13.17   ok

    THE DESIGN CRUISE POINT NOW CLOSES, AND IT DID NOT BEFORE.
    Flown end to end, the 26.82 m/s profile spends 0.00 h of a 6.85 h
    sortie above 100% throttle, peaking at 0.903 — 9.7% of throttle in hand at
    the worst moment of the mission. Nothing was tuned to get that:
    layer 1 stopped PUBLISHING the cruise speed and started DERIVING
    it as 0.9 Vh, and 0.9 Vh at this mass is 26.82 m/s.

    THE SUPERSEDED PROFILE, RE-FLOWN — the finding this section
    was written about. Layers 1-2 published 30 m/s at 3,000 m. At 52.22 kg:
     altitude m  throttle     L/D   verdict
              0     0.825   10.53   ok
          1,000     0.874   11.11   ok
          2,000     0.932   11.67   ok
          2,500     0.964   11.93   ok
          3,000     1.000   12.19   ok
    that profile spends 0.00 h of 6.11 h above 100% throttle (0% of the
    sortie), peaking at 0.995.

    AND THAT IS ITSELF A CHANGED CONCLUSION, WHICH THIS FILE WILL NOT
    OVERSTATE. On `mass`'s CORRECTED polar the superseded 30 m/s profile
    no longer busts the throttle stop either: it reaches 1.000 at
    3,000 m — 0.04% in hand, which is not a margin, it is the
    stop. LAYER 1'S OWN POLAR DISAGREES: pd.power_required_level at
    30 m/s is +1.0% ABOVE the power available at 3,000 m, which
    is why layer 1 stopped publishing 30 m/s and derived 26.82 m/s
    (0.9 Vh, Vh = 29.80 m/s) instead. The two polars straddle the
    stop at 30 m/s and agree comfortably at 26.82 m/s, and THAT
    disagreement — not a throttle exceedance — is what the superseded
    cruise point is now a finding about. It is stated, not resolved:
    resolving it needs a dyno and a measured polar, and both are
    REQUIREMENTS elsewhere in this package, not results.
    The re-plan in 7.2 below is therefore no longer FORCED by the
    design cruise speed — but it is still worth doing, because the
    best-range speed and the design cruise speed are not the same
    question, and 7.2 answers the one an operator asks.

  7.2  THE PROFILE THE AIRCRAFT CAN ACTUALLY FLY
    best-range speed on the corrected polar, 52.22 kg at 3,000 m   26.81 m/s
    best-endurance speed, same condition                    22.31 m/s
    the mission below is flown at the best-RANGE speed and loiters at the
    best-ENDURANCE speed, which is what the aeroplane is for.

    leg                              t  cum h      km   fuel   left    mass    SoC   thr
    1 start, warm-up, checks      7.0m   0.12     0.0  0.100  4.500   52.12  137.1     —
    2 catapult stroke + zoom      0.1m   0.12     0.1  0.002  4.498   52.12  137.1     —
    3 climb to cruise            46.3m   0.89    58.6  0.611  3.887   51.51  137.1     —
    4 cruise out                 2.38h   3.27   230.1  1.466  2.421   50.04  137.1  0.90
    5 loiter / search            30.0m   3.77     0.0  0.260  2.161   49.78  137.1  0.82
    6 terminal run + release      5.0m   3.86     0.0  0.051  2.110   49.73  132.0  0.89
    7 stores away                 0.0m   3.86     0.0  0.000  2.110   35.73  132.0     —
    8 egress / cruise home       2.83h   6.69   273.5  1.399  0.712   34.34  137.1  0.77
    9 descent to deploy height    9.5m   6.85    15.3  0.020  0.692   34.32  137.1     —
    10 recovery under canopy      0.4m   6.85     0.0  0.000  0.692   34.32  136.5     —

    TOTAL                                6.85   577.6  3.908  0.692   34.32  136.5  0.90
    (t = leg duration; km = ground distance; fuel, left and mass in kg;
     SoC in Wh; thr = peak throttle demanded on the leg)

    RESERVES, stated separately and never spent above
      fuel reserve, 15% of tank         0.690 kg   = 1.21 h at the mission's
                                            mean burn — the diversion and
                                            hold allowance
      battery at touchdown             136.5 Wh of 137.1 Wh usable
      RADIUS ACHIEVED                  288.8 km   ground radius from the launch site,
                                            climb and descent distance counted
      same mission on `mass`'s convention (mean of the two CRUISE legs,
      climb and descent distance not counted)   251.8 km
    `mass` publishes 252 km at this mass on its own out-and-back integration at 27 m/s. This
    file gets 252 km on the same convention at the best-range speed, and 289 km as a GROUND
    radius, because the climb covers 59 km of it and the powered descent another 15 km. Both
    are correct answers to different questions and the difference is not small: an operator
    planning a target list needs the ground radius, and a performance engineer comparing
    polars needs the cruise-leg one. Neither is what layer 1 published.
    WHAT THE AIRCRAFT WAS SOLD AS, AND WHAT IT FLIES. Layer 1's published mission is 294 km
    of radius with 30 minutes on station and four stores. This aircraft, at the re-baselined
    mass, flies 289 km of GROUND radius with the same 30 minutes and the same four stores —
    but at 26.81 m/s against the 26.82 m/s design cruise point — a -0.0% difference, i.e.
    they have CONVERGED — and the sortie takes 6.85 h instead of the 7.25 h layer 1
    budgeted. THIS SENTENCE USED TO SAY THE SPEED DID NOT SURVIVE, and against the 30 m/s
    layers 1-2 published it still does not: the best-range speed is -10.6% on that. What
    changed is that layer 1 now DERIVES the design cruise as 0.9 Vh rather than publishing
    30, and the derived value and the speed the aeroplane actually wants to fly agree to
    0.004 m/s. The radius survived, the design point moved to meet the aeroplane, and every
    planning number that depends on transit time — responsiveness to a target, sorties per
    day, datalink geometry — is built on the speed and must be read at 26.81 m/s, not at 30.

============================================================================================
8. PAYLOAD, RADIUS AND LOITER — the trade, run not asserted
============================================================================================
  every row: same airframe, same fuel (4.60 kg), same 30 min on station,
  same 26.81 m/s cruise, same 15% reserve — only the store count changes

   stores  load kg  MTOW kg  V_exit  charge bar   shoe N  radius km  sortie h  launcher
        4     14.0    52.22   20.06       24.36    1,983      288.8      6.85        OK
        2      7.0    45.22   18.67       18.51    1,471      306.2      7.18        OK
        0      0.0    38.22   17.16       13.46    1,031      337.4      7.78        OK

  Dropping from four stores to two buys +6.0% of radius and
  +4.7% of sortie time; dropping the payload entirely buys +16.8%
  and +13.5%. The payload is 27% of MTOW and it costs
  9% of the unloaded radius to carry half of it.
  The row that matters is the LAUNCHER column, not the radius column. Radius degrades gently
  with payload — the aeroplane is drag-limited, not energy-limited, in cruise. The launcher
  does not: it goes as mass squared, and section 6 showed there is no charge margin left at
  the heavy load-out. So the operational trade is not 'how far with four stores' but 'the
  four-store aircraft launches at the compressor's ceiling with no margin for a hot day, and
  the two-store aircraft launches with margin to spare'. That is the same conclusion `mass`
  reached from the weight statement, reached here from the ground equipment.

  RADIUS AGAINST TIME ON STATION, four stores, 26.81 m/s

   loiter min  radius km  sortie h  fuel to loiter  km per min
            0      311.5      6.82           0.000
           30      288.8      6.85           0.260       -0.76
           60      266.3      6.89           0.520       -0.75
           90      243.2      6.91           0.784       -0.77
          120      220.5      6.94           1.045       -0.76

  EXCHANGE RATE: 0.76 km of radius per minute of loiter, at four stores.
  It is very nearly linear, which is worth saying because it means the planner can trade the
  two without a table: the aircraft buys loiter with transit and the price does not change
  much across the range. It is also small — two full hours of extra time on station costs 91
  km, about 29% of the radius — because loiter at the best-endurance speed is cheap and
  transit at 25 m/s is slow. This aircraft is a loiterer that happens to have range, not a
  long-range aircraft that can hold.

============================================================================================
9. LAUNCH AND RECOVERY SITE REQUIREMENTS
============================================================================================
  9.1  THE LAUNCH SITE
    rail overall length                 7.14 m
    + clear ground behind              10.00 m   (ASSUMED)
    SITE LENGTH                        17.14 m
    SITE WIDTH                         30.00 m   (ASSUMED, either side of the rail)
    prepared area                        514 m^2
    the rail is TRAINABLE, so that footprint is a CIRCLE of radius
    17.1 m = 923 m^2 if the wind can come from anywhere.
    surface                          must take 3 driven stakes at 2,000 N
    slope                            +-6 deg along the rail, levelled in roll
    crosswind                           3.81 m/s   (7.4 kt) — section 4.3
    total wind, rail trained +-30 deg   7.62 m/s

  9.2  THE OBSTACLE SURFACE — from the trajectory, not a rule of thumb
    release at 20.06 m/s on a 8.0 deg rail; sustainable gradient 0.111;
    the zoom holds the rail angle for 6.0 s = 114 m of ground run.

      distance m   height m  clearance slope
             250       31.1            0.124
             500       58.8            0.118
             750       86.5            0.115
            1000      114.1            0.114
            1250      141.8            0.113
            1500      169.5            0.113
            1750      197.2            0.113
            2000      224.9            0.112

    OBSTACLE SURFACE REQUIREMENT (R-OPS-5): a clear plane rising at
    0.111 (1 in 9.0) from the rail end, over a 30 m wide
    corridor spreading to 60 m at 1000 m. At the 100 m gate that is
    14.1 m; at 500 m it is 58.8 m.
    The surface is quoted at the SUSTAINABLE gradient and not at the zoom, deliberately. The
    zoom is worth 16 m of height in the first 114 m and it is real, but it is bought with
    speed and it is not repeatable if the autopilot captures early, if the day is warm, or
    if the aircraft is at the heavy load-out. A siting rule that depends on the zoom is a
    siting rule that fails on the day it matters.

  9.3  DENSITY ALTITUDE — where this class of aircraft is lost

      elev m  ISA+     rho  dens alt  V_exit  charge bar   shoe N  climb grad  verdict
           0     0  1.2250         0   20.06       24.36    1,983       0.111  ok
           0    20  1.1455       694   20.74       26.08    2,131       0.089  ok
           0    35  1.0923     1,178   21.24       27.37    2,240       0.076  CLIMB
       1,000     0  1.1116     1,000   21.06       26.89    2,199       0.081  ok
       1,000    20  1.0379     1,693   21.79       28.81    2,363       0.062  CLIMB
       1,000    35  0.9888     2,176   22.33       30.24    2,486       0.050  CHARGE/CLIMB
       2,000     0  1.0065     2,000   22.13       29.71    2,440       0.054  CLIMB
       2,000    20  0.9383     2,692   22.92       31.86    2,624       0.038  CHARGE/SHOE/CLIMB
       2,000    35  0.8929     3,174   23.49       33.47    2,761       0.028  CHARGE/SHOE/CLIMB

    THE DENSITY-ALTITUDE CEILINGS, at 52.22 kg, mid load-out
      compressor / receiver 30 bar            2,096 m density altitude
      layer 2 shoe limit load                 2,648 m density altitude
      prop climb gate 0.08                    1,022 m density altitude
      BINDING                                 1,022 m   — grad
    That ceiling is 1,022 m of DENSITY altitude, and on the ground it means a sea-level
    field at ISA+30 C — that is 45 C ambient — or a 1,022 m field on a standard day. Neither
    is exotic and the second one is most of the world's high ground. The AIRCRAFT runs out
    of climb gradient before the LAUNCHER runs out of charge (1,022 m against 2,096 m),
    which is the unwelcome half of the finding: the cheap fix — a 40 bar compressor and
    receiver — moves the wrong ceiling. What moves the binding one is thrust or mass, and
    the only lever the package has today is the two-store load-out, which section 8 shows
    launches with margin. `prop` already states the hot-and-high case as UNCHECKED and layer
    1 says NOBODY OWNS THAT CASE. This is that case, checked, and it does not close.

  9.4  THE RECOVERY SITE
    deployment height                    150 m AGL   (ASSUMED, checked below)
    descent rate under canopy            6.0 m/s   rec.V_DESC_TARGET
    time under canopy                   25.0 s
    drift at rec's 8 m/s wind limit      200 m   if the deployment point is NOT biased
    residual drift, wind biased out       50 m   at a 2 m/s forecast error
    navigation dispersion                100 m   sys.NAV_CEP_REQ, a REQUIREMENT
    RECOVERY FOOTPRINT RADIUS            150 m   biased; 300 m unbiased
    prepared/cleared area               7.07 ha   (28.27 ha unbiased)
    touchdown footprint of the bag   0.60 x 0.90 m   rec, section 8
    recovery wind limit                  8.0 m/s   rec's own
    The recovery site is two orders of magnitude larger than the launch site and it is the
    harder one to find: 7.1 hectares of ground clear of obstacles, water and people, with no
    glide path to steer on and no go-around. `rec` states the same thing from the other end
    — the canopy has no glide and no steering, so the aircraft is flown upwind of the site
    and then dropped, and the wind bias is an operational procedure with no hardware behind
    it. If the bias is not applied the footprint quadruples. Separately, `sys`'s glide
    analysis puts 42 km between recovery areas if the aircraft is to be within gliding
    distance of one at all times, and section 11 uses that number.
    The 150 m deployment height is an ASSUMPTION of this file and it must be checked against
    `rec`'s own minimum safe recovery altitude, which is built from the sequencer latency,
    line stretch, inflation, airbag arming and a 25 m dispersion allowance. If rec's floor
    is above 150 m the footprint above grows in proportion, because drift is linear in time
    under canopy.

============================================================================================
10. LOGISTICS AND SUPPORT
============================================================================================
  10.1  GROUND SUPPORT EQUIPMENT
    catapult, assembled (section 5.1)                  152.4 kg
    compressor, 30 bar portable                         45.0 kg
    ground control station, masts and cabling           35.0 kg
    ground power cart / battery charger                 12.0 kg
    fuel: 20 L can, funnel, filter, sampling kit        25.0 kg
    recovery kit: rigging table, packing tools          14.0 kg
    torque wrenches, rigging gauges, free-play gauge     8.0 kg
    stakes, sledge, levelling and siting kit            11.0 kg
    GSE TOTAL                                          302.4 kg
    Only the first two are DESIGNED here; the rest are ASSUMED masses for
    equipment nothing in the package has specified.

  10.2  CONSUMABLES PER SORTIE
    Jet-A / JP-8 burned         3.91 kg                   section 7
    Jet-A / JP-8 uplifted       4.60 kg                   tank filled, reserve returned
    reefing cutters             4 off                     rec: 2 per stage, one-shot
    mortar gas generator        1 off                     rec section 4, one-shot
    airbag inflator cartridge   1 off                     rec section 8, one-shot
    canopy repack               1                         22 min of a rigger
    store release cartridges    4 off                     layer 1 release gear
    battery cycle               0.6 of 137.1 Wh           alternator carries the rest
    engine hours                6.85 h                    no TBO exists in the package
    Five one-shot pyrotechnic items per sortie — 4 cutters, a gas generator and an inflator
    — is the logistics signature of the recovery system `rec` designed, and it is the item
    the FMECA cares about: C1, the reefing-cutter no-fire, is a per-DEMAND probability, so
    it is spent afresh every sortie and no amount of flying builds confidence in the next
    one. Pyrotechnics also carry shelf lives, transport classification and a magazine, none
    of which any module in this package has costed.

  10.3  TURNAROUND

    station         serial minutes   tasks
    parachute                 30.0   2
    launcher                  24.3   5
    airframe                  21.0   5
    stores                    12.0   1
    fuel                      11.0   2

    longest serial station             30.0 min   (parachute)
    total person-minutes              153.3

      crew   turnaround min            limited by
         2             76.7                 hands
         3             51.1                 hands
         4             38.3                 hands
         6             30.0 the parachute station
         8             30.0 the parachute station
    The floor is the PARACHUTE, not the aeroplane: repacking the canopy and fitting new
    cutters is 30 minutes of a rigger's time and no number of extra people shortens it.
    Adding crew past 6 buys nothing. The two ways to beat it are both hardware: carry a
    second packed canopy assembly and swap it as a line-replaceable unit, or carry a second
    airframe. Section 11 costs both.

  10.4  MAINTENANCE SCHEDULE, keyed to the intervals other modules set

    every sortie
      walk-round for BVID; free-play gauge on all four surfaces; recovery system repack
      source: flutter section 10 / mfg INSPECTIONS

    after any recovery over 6 g
      detailed composite inspection, tap test of the belly and spar region
      source: flutter.IMPACT_G_THRESHOLD, ASSUMED there

    every 200 flight hours (= 29 sorties at this sortie length)
      BVID walk-round of spar and wing skins, tap test
      source: flutter.INSPECT_H_COMPOSITE, ASSUMED there

    every 500 launches
      dye-penetrant or eddy-current the catapult shoe lug and its backing frame
      source: flutter section 10, half the governing safe life

    at every shoe removal
      fretting inspection of the shoe and pad faces
      source: flutter section 10

    life limit 1,000 sorties = 6,855 flight hours
      design service life; nothing beyond it is substantiated
      source: flutter.DESIGN_SORTIES, ASSUMED there

    engine TBO
      NOT STATED ANYWHERE IN THE PACKAGE — see below
      source: no module owns it
    Every interval above is inherited and every one of them is labelled ASSUMED by the
    module it comes from. At this file's 6.85 h sortie the 200-hour composite interval is 29
    sorties and the 1,000-sortie life is 6,855 flight hours — note that `flutter` computes
    its own sortie at 5.86 h on layer 1's mission, so its hours-to-sorties conversion and
    this one differ by +17%. The gap matters because one interval is counted in hours and
    another in launches, and a longer sortie makes the hour-based inspections rarer per
    sortie while leaving the launch-based ones alone. THE ENGINE TBO IS THE REAL HOLE: no
    module in this package states one, and on a two-stroke heavy-fuel engine it is likely to
    be the shortest interval of all and the one that sizes the spares float.

  10.5  FIELD TOOLING AND PERSONNEL
    free-play gauge, +-0.1 N.m
          mfg INSPECTIONS: 'aileron free play' at flutter's limit — a FLIGHT-LINE check, not
          a production one, and the only field measurement that protects the flutter
          clearance
    inclinometer with rib datum-pad adaptors
          mfg INSPECTIONS: wing incidence and panel-to-panel difference, re-checked after
          every wing removal for transport
    torque wrenches, 2-25 N.m, and the root-joint socket
          layer 2's four M8 root bolts (sd.joint_report()) and the shoe fitting
    tap hammer and a printed BVID chart
          flutter's 200 h composite interval and its 6 g impact trigger
    parachute packing table, line separator, seal press
          the critical-path station in 10.3
    pyrotechnic magazine and a conductivity-safe test set
          cutters, gas generator and inflator — five one-shot items a sortie
    fuel sampling jar and a water-detecting paste
          FMECA P1's own mitigation: fuel filtration
    bubble level, 1 deg graduation, and a sledge
          R-OPS-4 levelling and the three stakes in 5.2

    1 x aircraft captain / mission commander
          flies the GCS, owns the go/no-go on wind and density altitude
    1 x air vehicle technician
          airframe, engine, fuel, battery, BIT
    1 x parachute rigger
          the critical-path station; also the pyrotechnics custodian
    1 x armourer / payload technician
          stores, interlocks, release gear — a separate qualification
    2 x launcher crew
          rail training, staking, levelling, charging, mounting
    MINIMUM DETACHMENT 6 people; turnaround stops improving at 6.
    The rigger and the armourer are separate qualifications, not spare hands, and that is
    the constraint that sets the detachment rather than the workload: a four-person team
    cannot run this sortie because two of the four are single-qualified and one of them is
    the critical path.

  10.6  TRANSPORT AND PACKAGING

    case                                              L      W      H     m^3  shell kg
    fuselage, engine and payload bays              2.42   0.55   0.44   0.586      47.5
    two outer wing panels, stacked                 2.62   0.77   0.31   0.629      55.2
    tail unit: boom, tailplane, fin                2.00   1.31   0.49   1.284      76.4
    recovery system, packed canopy and airbag      0.72   0.57   0.47   0.193      18.3
    GCS, antennas, spares and tools                0.92   0.72   0.52   0.344      27.3
    AIRCRAFT SET                                                        3.036     224.7

    longest case 2.62 m against a 2.00 m vehicle bed  ->  DOES NOT FIT
    cased aircraft set + shells               276.9 kg
    launcher and compressor                   197.4 kg
    the rest of the GSE                       105.0 kg
    ONE COMPLETE SYSTEM                       579.4 kg   in 3.04 m^3 of cases
    reference vehicle payload                1000.0 kg   bed 2.0 x 1.5 x 0.5 m = 1.50 m^3
    mass fraction of that payload             57.9%
    volume fraction of that bed              202.4%
    The system is VOLUME-limited, not mass-limited: it is 58% of a 1-tonne pickup's payload
    and 202% of its bed, before the 7.1 m rail — which does not go in a bed at all and has
    to travel on a roof rack, a trailer or as three spliced sections. THE RAIL IS THE
    TRANSPORT DRIVER and it is the one item section 3 could not shorten, because its length
    is set by layer 2's shoe limit load and the aircraft's mass. The realistic answer is a
    light 4x4 with a trailer, or two vehicles: one system per vehicle pair, which is the
    unit section 11 generates sorties from.

============================================================================================
11. SORTIE GENERATION — how many a day, and what stops it
============================================================================================
  sortie length, section 7              6.85 h
  turnaround at 6 crew, x1.20 discipline    0.60 h
  CYCLE TIME                            7.45 h
  crew duty day (ASSUMED)              16.00 h

  constraint                          sorties/aircraft/day
  sortie length + turnaround                          2.15
  sortie + turnaround + maintenance                   2.11
  launcher cycle (one rail)                         283.15
  BINDING                                             2.11
  set by: sortie + turnaround + maintenance
  The binding constraint is the SORTIE, not the turnaround and not the launcher. A 6.85 h
  sortie against a 16 h duty day gives 2.11 sorties per aircraft per day whatever the ground
  crew does: the turnaround is 0.60 h and the launcher recharges in 3.4 minutes. That is a
  useful result and an unusual one — most catapult-launched systems of this size are
  turnaround-limited — and it is a direct consequence of section 7: the aircraft cruises at
  26.81 m/s, the best-range speed on the corrected polar, and not at the 30 m/s layers 1-2
  published, and a slow aeroplane on a long radius spends the day in the air.

  RELIABILITY, from `sys`'s fault tree — the number that changes the answer
    probability of a mission abort per sortie      0.423   sys.fault_tree()
    probability of loss of aircraft per sortie    0.0266
    SORTIES FLOWN per aircraft per day              2.11
    SUCCESSFUL sorties per aircraft per day         1.22   x(1 - P_abort)
    expected sorties before an aircraft is lost     37.6
    ... which at this rate is                       17.8 days
    design service life, 1,000 sorties, is           475 days of flying
    The abort probability dominates everything else in this section. `sys` computes 42% per
    sortie, which turns 2.11 launches a day into 1.22 completed missions a day, and it means
    a detachment needs 1.73 launches for every mission it has to complete. That is a
    planning factor, a consumables factor and a fuel factor all at once, and nothing
    upstream of this file states it as one. It is also an ESTIMATE built on failure rates
    `sys` explicitly labels as class figures with a named basis and not demonstrated
    reliability — the number to challenge is the estimate, not the arithmetic.
    The loss rate is the harder one to look at. At 0.0266 per sortie the expected life of an
    airframe is 38 sorties, against a 1,000-sortie DESIGN life — so the aircraft is expected
    to be lost about 27 times over before it reaches the fatigue life `flutter` sized it to.
    That is not a contradiction, it is a statement about what the design life is FOR: the
    structure is not the thing that limits this aeroplane's service life, and the
    1,000-sortie fatigue substantiation `flutter` calls for is buying margin against a
    failure mode that will almost never be reached. The single largest term in the loss
    probability is the engine — `sys`'s P1, an in-flight shutdown beyond gliding distance of
    a recovery area — and the fix is the 42 km recovery-area spacing `sys` already computed,
    which is a SITING decision that section 9 has to carry and a detachment has to plan for.

  WHAT WOULD RAISE THE RATE — at a FIXED radius, so the comparison is fair
    (every row flies to the same 289 km radius; letting each row
     re-solve its own radius just refills the day and hides the effect)
    measure                                       sortie h   per day    change
    baseline, 4 stores, 30 min station                6.85      2.11          
    15 min on station instead of 30                   6.60      2.22     +5.5%
    two stores instead of four                        6.82      2.16     +2.5%
    base within half the radius of the target         3.86      3.58    +70.2%
    Payload and loiter buy almost nothing, because the sortie is dominated by transit at a
    speed the aircraft cannot raise. Halving the radius nearly doubles the rate. The lever
    is BASING, not the aeroplane, and it is an operational choice rather than a design one.
    A second airframe on the same launcher and the same crew is the other answer, and
    section 10's turnaround shows the ground organisation has the capacity for it: the
    launcher cycles in 3.4 minutes and the crew is idle for most of a 6.9 h sortie.

    TWO AIRFRAMES, one launcher, one crew: 4.21 sorties/day from the pair
    (4.21 if the aircraft were the only constraint; the ground organisation
    can absorb 26.7 turnarounds a day, so it is not the ground that binds.)

============================================================================================
12. UPSTREAM FINDING — layers 1-2 are not edited; this is the record
============================================================================================
  U-1  fischer26m_sd.py, joint_report(), the expression `a = v_to ** 2 / (2 * 5.0)`
       (twice: once in the shoe sizing, once in the charge schedule)
       The shoe, its backing frame and the holdback are designed to 3,918 N ultimate, and
       that allowable is not independent: it is 1.5 x m x v_to^2 / (2 L) with L a bare 5.0
       literal. So layer 2 has fixed the launcher's stroke without saying so, and the number
       it fixed it at is not achievable. Add a real shuttle — this file's is 3.0 kg, 4.9% of
       the launched mass — and the energy at the shuttle is 13,732 J, so even a PERFECTLY
       CONSTANT force at the allowable needs 5.26 m of stroke. No real force profile is
       constant; this file's closed pneumatic design needs 6.05 m.
       CORRECTED NUMBER: the stroke implied by layer 2's own shoe allowable is >= 5.26 m,
       not 5.0 m, and the buildable value is 6.05 m (+21%). Nothing in layer 2 is WRONG as a
       fitting size — the allowable is a capability and the fitting meets it — but the
       sentence 'design to 3,918 N ultimate' is only true if somebody builds a 6.05 m rail,
       and no module said so.

  U-2  fischer26m_sd.py, joint_report(), the line 'The schedule below holds every
       load-out to the same 3.6 g instead:'

       load-out                  mass kg  g at L=5.0 m   stroke for a common g
       light  (8 kg stores)        46.22          3.63                    3.97
       mid    (14 kg stores)       52.22          4.10                    4.48
       heavy  (20 kg stores)       58.22          4.57                    5.00
       The prose says the schedule holds a constant g; the table immediately under it prints
       3.63, 4.10 and 4.57 g. The table is right and the sentence is wrong, and it is wrong
       for a reason worth stating: on a FIXED stroke, a = v_to^2 / 2L and v_to^2 goes as
       mass, so the acceleration goes as MASS and a charge schedule cannot flatten it. What
       flattens it is a variable STROKE — the third column — which is a launcher with a
       movable holdback, not a launcher with a pressure gauge. This file's design takes the
       other branch: it accepts 3.63-4.57 g across the load-outs and sizes the rail so the
       heaviest one stays inside the shoe allowable.
       CORRECTED SENTENCE: 'the schedule below holds every load-out to its own 1.2 Vs, at
       3.63 to 4.57 g'.

  U-3  fischer26m_mass.py, cruise_point() / mission(): `feasible` is computed and not read
       `prop`'s level_flight_point() returns a throttle and a `feasible` flag. At 26.82 m/s
       and 3,000 m at 52.22 kg it returns throttle 0.908 and feasible=True, and
       `mass.mission()` integrates that point into a published radius without testing
       either. THE DEFECT IS THE MISSING TEST, not the value of the flag: today the flag is
       True, so nothing currently published is wrong — the defect is LATENT. It was live one
       revision ago, when the design cruise speed was a typed 30 m/s, and it will be live
       again the moment the mass grows or the day gets hot, because nothing in the
       integrator will notice.
       QUANTIFIED: flown as specified, 0.00 h of a 6.85 h sortie — 0% — is above 100%
       throttle, peaking at 0.903, which is 9.7% inside the stop. SUGGESTED FIX, UNCHANGED:
       `mission()` should refuse a leg whose throttle exceeds 1.0 and return ok=False with
       the speed and altitude at which it first does, the way it already refuses a climb it
       cannot fly. A guard that is only correct while the design happens to close is not a
       guard.

============================================================================================
13. ASSUMPTIONS — every number in this file that is not derived or cited
============================================================================================

   1. catapult stroke of 5.0 m implicit in layer 2's shoe allowable
      CITED from fischer26m_sd.py joint_report(), where it is a bare literal in `a = v_to **
      2 / (2 * 5.0)`. It is the single most consequential inherited number in this file: it
      sets the shoe limit load that caps the launcher.

   2. shuttle mass 3.0 kg
      ASSUMED. It is 4.9% of the launched mass at the governing load-out and it is charged
      in full to the reservoir. Section 3.5 sweeps it and shows the receiver runs into the
      compressor ceiling above about 4 kg.

   3. transmission efficiency 0.92 over a 4:1 purchase
      ASSUMED; band 0.88-0.95 for a wire rope on plain sheaves. Enters the reservoir size
      linearly.

   4. rail friction coefficient 0.10
      ASSUMED, lubricated steel shoe on anodised aluminium; band 0.05-0.15. It is one of the
      three terms in the launcher's 3% loss factor.

   5. polytropic index 1.35 for the air expansion
      ASSUMED between the adiabatic 1.40 and the isothermal 1.0. A real 0.5 s expansion in a
      steel receiver is nearer the adiabatic end; taking 1.35 is the conservative direction
      for reservoir size.

   6. pressure-vessel realisation factor 2.0 on the membrane mass
      ASSUMED; band 1.6-2.5. Only affects the transport mass, not the physics.

   7. bungee usable energy density 1200 J/kg and residual tension 0.35
      ASSUMED handbook band 900-1600 J/kg. Only used in the rejected option; the selection
      does not turn on it, because the temperature argument does.

   8. hydraulic pump and circuit mass 28 kg, metering ratio 1.05
      ASSUMED. Again only in a rejected option.

   9. rail extrusion 6.0 kg/m, frame fraction 0.55
      ASSUMED. The launcher structure is NOT designed in this file — only the loads it must
      carry are. Its mass budget is an estimate.

  10. ground friction 0.45 and stake capacity 2,000 N with a x2.0 design factor
      ASSUMED. Both are strong functions of the soil, which is why section 5 puts the whole
      rearward reaction into the stakes and states the ballast alternative rather than
      relying on friction.

  11. compressor free-air delivery 250 L/min and 45 kg
      ASSUMED for a portable two-stage 30 bar machine. Sets the launcher cycle time, which
      is not the binding constraint anywhere in this file.

  12. shoe pad spacing 500 mm and CG height above the pad plane 190 mm
      ASSUMED — no module in the package draws the shoe. The tip-off rotation goes as the
      square of the first and linearly with the second.

  13. control throw available for a launch transient 50%
      ASSUMED. The crosswind limit is directly proportional to it, and the rudder throw it
      is a fraction of is itself ASSUMED by `sys`, which states that layer 2 never sizes the
      rudder.

  14. release-speed tolerance +-3%
      ASSUMED. It is the tolerance that turns into the ground-slope limit.

  15. obstacle gate at 100 m
      A DESIGN GATE OF THIS FILE, not a standard. The rail elevation is chosen to maximise
      height at it, so a different gate gives a different rail angle.

  16. start/warm-up 7 min and terminal run 5 min
      ASSUMED mission-profile times. The first is built from section 10's turnaround task
      list; the second is a placeholder for a payload employment concept nothing in the
      package states.

  17. parachute deployment height 150 m AGL
      ASSUMED. It must be checked against `rec`'s own minimum safe recovery altitude; the
      recovery footprint is linear in it.

  18. wind forecast error 2 m/s for the upwind bias
      ASSUMED. It is the difference between a 7 ha and a 28 ha recovery site.

  19. battery charge acceptance 0.95
      ASSUMED. The pack is never deeply discharged in the nominal mission, so nothing turns
      on it.

  20. every turnaround task time in section 10.3
      ESTIMATES for a trained team on a rehearsed sequence. No stopwatch has been run over
      any of them. The makespan is a lower BOUND on any schedule, and the discipline factor
      of 1.20 in section 11 is itself assumed.

  21. crew duty day 16 h, maintenance downtime 4 h and shoe NDI 3 h
      ASSUMED. None of them binds: section 11 is sortie-length-limited.

  22. GSE masses other than the launcher and compressor
      ASSUMED. The GCS, power cart, fuel kit, rigging kit and tools are not specified by any
      module in the package.

  23. case wall 20 mm, foam 40 mm, shell 9 kg/m^2
      ASSUMED for rotomoulded transit cases. The case INTERNAL dimensions are computed from
      `loft` and `pd` geometry and are not assumed.

  24. reference vehicle: 1-tonne 4x4 pickup, 2.0 x 1.5 x 0.5 m bed, 1000 kg payload
      CITED as a class figure, not a specific vehicle. The conclusion — that the system is
      volume-limited and the rail does not fit in a bed — is robust across the class.

  25. the mass-interpolated fuel-flow table
      A NUMERICAL DEVICE, not an assumption about the aeroplane: `prop`'s BEMT solver is run
      at 21 masses per speed/altitude/bay state and the time integration interpolates
      between them. selfcheck() asserts it matches a direct solve to better than 0.5%.

  26. two stores modelled on the four-store (loaded) polar
      `cav` resolves only 'stores installed' and 'four bays open'. The two-store outbound
      leg is flown on the loaded polar, which is the conservative end of a band this package
      cannot resolve.

  27. failure rates behind every reliability number in section 11
      `sys`'s own label: class figures with a named basis, NOT demonstrated reliability. The
      42% abort probability is the single largest planning factor in this file and it is an
      estimate.

  28. every maintenance interval in section 10.4
      Inherited from `flutter` and `mfg`, and labelled ASSUMED by them. No engine TBO exists
      anywhere in the package.

============================================================================================
13b. D3 ORPHANED REQUIREMENTS — the two that land on operations
============================================================================================

  D3-4  FIREWALL FIRE TEST, FIRE DETECTION, EXTINGUISHING
        stated by `install`: the bay contains a hot exhaust and the fuel
        load below, and nothing in the package addresses it. No owner.
        RESOLUTION: ACCEPTED HERE AS A PROGRAMME ITEM, NOT A DESIGN ONE.
        No module can compute a fire case: it needs a burner test to a
        standard, and the standard is a certification choice nobody in this
        package is entitled to make. What operations CAN state is the
        hazard this file already carries and what a test would have to show:
          fuel aboard at launch                   4.60 kg
          sorties per aircraft per day            2.11
          refuels per aircraft per day            2.11   each one a spill opportunity
          refuel task in the turnaround           'refuel and sample the fuel',
                                                  6 min, station 'fuel'
          turnaround tasks that mention fire,     0
          cooling or extinguishing                — and that is the finding
        REQUIREMENT R-OPS-FIRE, with an acceptance number so it is a
        requirement and not a worry: a firewall burner test to
        FAR 23.1191/AC 20-135 (2,000 F flame, 15 minutes, no burn-through)
        on the installed firewall and its penetrations, plus a detection
        channel on the crew display. OWNER: `install` designs the
        firewall; the PROGRAMME funds the burner test; this file OWNS the
        operational half, and the operational half is not written yet:
        section 10.3's turnaround has 0 tasks touching fire, cooling or
        extinguishing, and it refuels 2.11 times a day next to a hot engine.
        R-OPS-FIRE THEREFORE HAS A SECOND HALF: add a shutdown-and-cool
        hold before the 'refuel and sample the fuel' task and an extinguisher at the
        fuel station. PRICED: a cool-down hold lands in the 'fuel' station,
        which carries 11 min against a 30 min critical chain, so it is FREE up to
        19 min and costs makespan minute-for-minute after that. Nobody has
        priced it before because nobody owned the requirement.

  D3-5  VIBRATION QUALIFICATION OF AVIONICS, CAMERA AND THE TWO MASTS
        stated by `install` against a MEASURED engine spectrum; `sys` sizes
        the avionics but not to a vibration environment. No owner.
        RESOLUTION: ACCEPTED HERE AS A PROGRAMME ITEM, AND IT IS THE ONE
        WITH A SCHEDULE CONSEQUENCE. It cannot be closed by analysis: the
        input spectrum is a MEASUREMENT on a running engine in this
        airframe, and `install` says so. It is also not free to defer —
        every maintenance interval in section 10.4 is inherited from
        `flutter` and `mfg` and each is labelled ASSUMED by them, because
        no vibration environment exists to set them against.
        REQUIREMENT R-OPS-VIB: (a) measure the engine spectrum on the
        installed engine at the rpm range the mission uses; (b) qualify
        the avionics, the camera and both mast drives to it per
        MIL-STD-810H method 514.8 category 12 (or the measured spectrum,
        whichever is more severe); (c) re-issue section 10.4's intervals
        against the measured environment instead of an assumed one.
        OWNER: `install` for the measurement and the isolator design;
        `sys` for re-qualifying what it specified; the PROGRAMME for the
        run-up and the shaker time. This file OWNS the consequence: until
        (c) is done, the maintenance intervals driving the
        2.11 sorties/day figure in section 11 rest on assumed
        numbers, and section 11 says so rather than quietly averaging them.

  NOT THIS FILE'S, and recorded so the D3 list can be closed out rather
  than re-discovered: the wing-body fillet, the z/y mass coordinates, the
  belly width closure and the EW payload specification are resolved in
  `pd` section 4c; the reefing design is ACCEPTED and designed in `rec`
  section 3; skin buckling between ribs belongs to `lam`, which owns the
  rib pitch it sets.

============================================================================================
14. SUMMARY — what closes, what does not
============================================================================================

  THE LAUNCHER
    6.05 m stroke, 71 mm bore, 30 L at 30 bar, 152 kg — CLOSES, at MS +0.05 on layer 2's
    shoe

  LAYER 2'S 5.0 M STROKE
    DOES NOT CLOSE: 5.26 m is the minimum at constant force (finding U-1)

  GROWTH MARGIN
    58.22 kg binding ceiling — +11.5% on MTOW and +0.000 kg (+0.00%) on the heavy load-out.
    DOES NOT CLOSE AS A MARGIN: there is none at the load-out the launcher is sized for,
    because the launcher is sized ON it.

  HOT AND HIGH
    DOES NOT CLOSE above 1022 m density altitude — a sea-level field at 45 C. The climb gate
    binds before the launcher does.

  CROSSWIND
    3.8 m/s cross component — the tightest limit in the package, and tighter than rec's
    recovery limit

  THE DESIGN CRUISE POINT
    CLOSES: peak throttle 0.903 at 26.82 m/s and 3,000 m, 9.7% in hand at the worst moment
    of the sortie. Finding U-3 is CLOSED — not by this module, but by layer 1 deriving Vc as
    0.9 Vh instead of publishing 30 m/s. The margin is standard-day only: no hot-and-high
    cruise case exists anywhere in this package

  THE MISSION THAT DOES CLOSE
    289 km ground radius at 26.8 m/s with 4 stores and 30 min on station, 6.85 h

  SORTIE GENERATION
    2.11 launches and 1.22 completed missions per aircraft per day, limited by SORTIE LENGTH

  THE RECOVERY SITE
    7 ha biased, four times that if the upwind bias is not flown

  TRANSPORT
    7.1 m rail — does not fit any vehicle bed; the system needs a trailer or a second
    vehicle
  The operations layer does not break the aeroplane; it breaks the OPERATING ENVELOPE around
  it. Three of the rows above are a failure (layer 2's 5.0 m stroke, growth margin, hot and
  high), and they are a consequence of the same 28% of mass growth. 3 of 3 are recovered by
  the same fallback `mass` already identified — two stores instead of four. THE DESIGN
  CRUISE POINT IS NO LONGER ON THAT LIST. It was, and this section counted it among the
  failures while section 7.1 was already showing it closing: layer 1 stopped publishing a
  cruise speed and started deriving it, and at 26.82 m/s the sortie peaks at 0.903 of
  throttle. What is recovered by flying slower is not the cruise point but the
  RESPONSIVENESS argument, and that trade is section 7.2's, not this one's.

  selfcheck: 60 assertions passed
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Weight, Balance and Design Closure](/chapters/fischer26m-mass-closure.html) · [26-M Recovery System](/chapters/fischer26m-recovery.html) · [26-M Systems, Datalink and FMECA](/chapters/fischer26m-systems.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Weight, Balance and Design Closure](/chapters/fischer26m-mass-closure.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
