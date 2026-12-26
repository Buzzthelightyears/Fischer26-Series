<a id="fischer26m-rec"></a>
<!-- page: /chapters/fischer26m-recovery.html | slug: fischer26m-recovery -->

```yaml
id: "F.M-REC"
title: Fischer 26-M — Reefed Recovery System
cluster: FISCHER26
source: /chapters/fischer26m-recovery.html
depends_on: ["F.M-SD", "F.M-PD", "F.M", "F.1"]
related: ["F.BM", "F.B", "F.9"]
influences: ["F.M-SD", "F.M-PD"]
status: reference
trl: 2
```

## Fischer 26-M — Reefed Recovery System

*Source page:* `/chapters/fischer26m-recovery.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-REC

*Summary:* The reefing schedule, deployment sequence, bridle, airframe pickup, airbag and FMEA that layer 2 identified as missing. Computed by `fischer26m_rec.py`; this page is generated from it.

> **KEY TAKEAWAY:** The canopy must be reefed. Layer 2 said so for a reason that does not survive checking — it compared a recovery-mass deployment speed against the **MTOW** stall speed, and at the 34.22 kg recovery mass the stall is 13.53 m/s, not 16.72 m/s — but **its conclusion survives anyway**: redone at the right mass, the fastest safe full-open deployment is 11.89 m/s against a 13.53 m/s stall, so **there is still no flyable full-open deployment speed at all — it is 12% BELOW the stall**. This page previously said the headline did not survive the correction; the derived cruise speed lowered the gust load factor to 4.72 g and the converged recovery system raised the recovery mass, and the finding changed sides. Reefing is required over and above that, because full-open deployment is capped at **11.89 m/s — 36% of V_Cmax** and the recovery system has to work over the whole envelope. **One reefing stage does not close either:** the stage-1 terminal velocity is 19.27 m/s and the full canopy may only be opened below 11.89 m/s, so no disreef delay of any length works and the system needs **3** reefing stages. The result: a 5.08 m cross canopy reefed to **30.3% of skirt circumference**, disreefed at **1.0 s, 2.0 s, 3.0 s**, minimum safe recovery altitude **120 m AGL**, and a pickup fitting at **3.07 kN ultimate** (4.72 kN at the confluence) — not the 6.9 kN layer 2 asserted without sizing anything. Three things do not close and are stated as such: recovery **with stores aboard** lands at 6.53 g against a 4.72 g limit; the reliability target is **not demonstrable by drop test** at any affordable sample size; and at 52.22 kg the system's own **convergence residual of 0.039 kg** takes the aft static margin to 7.35% against layer 2's 5% gate — **still closing**.

### 1. The recovery state and the canopy

Recovery mass is 34.22 kg — layer 2's empty mass 33.62 kg plus 0.60 kg of reserve fuel, stores expended. That state is not a new assumption: it is exactly the last release step in layer 2's own CG sweep, and the CG it produces, **37.4% MAC**, *is* layer 2's aft CG limit. The module asserts that identity rather than trusting it.

| Canopy | C_D0 used | S_0 m² | D_0 m | C_x | F full-open at V_Cmax | oscillation |
|---|---:|---:|---:|---:|---:|---:|
| solid flat circular | 0.75 | 20.29 | 5.08 | 1.8 | 18.27 kN | ±25° |
| extended skirt 10% | 0.80 | 19.03 | 4.92 | 1.4 | 14.21 kN | ±12° |
| **cross (cruciform)** | **0.75** | **20.29** | **5.08** | **1.2** | **12.18 kN** | **±3°** |
| ringslot | 0.60 | 25.37 | 5.68 | 1.3 | 13.20 kN | ±4° |

Every one of them exceeds the 1.58 kN airframe limit allowable full-open at V_Cmax, the gentlest by **7.7×**. The **cross** is selected on three grounds, in order: C_x 1.2 against 1.8 for a solid flat circular, which buys 1.50× more reefed stage-1 drag area for the same airframe load; ±3° oscillation against ±25°, which the touchdown attitude in §6 depends on; and construction — **two hemmed rectangles 6.04 × 2.01 m and 16 lines**, against 24 patterned gores. It costs a few percent in cloth and pack volume to get that.

### 2. The failing case, re-derived — and what survives of layer 2's argument

`recovery_report()` in layer 2 computes a safe deployment speed from the **recovery** mass and then compares it with `vn_diagram()['vs1']`, which is the 1 g stall at **MTOW 52.22 kg**. The aircraft recovering weighs 34.22 kg and stalls at **13.53 m/s**. Redoing layer 2's own line with the right stall speed:

| Convention | V_ok | verdict |
|---|---:|---|
| layer 2's ULTIMATE convention (7.07 g) | 11.89 m/s | **NOT feasible**, 0.88× stall |
| the LIMIT convention used everywhere else in layer 2 (4.72 g) | 9.71 m/s | NOT feasible, by 28% |

**Layer 2's conclusion reproduces — on both conventions, at the right mass.** It is not true for layer 2's reason: comparing a recovery-mass deployment speed against an MTOW stall is still wrong. Redone at 34.22 kg it holds anyway, by 12% on the closer of the two conventions. This section used to say the opposite — that the headline was an artefact of a mass mismatch — and it stopped being true when the derived cruise speed lowered the gust load factor to 4.72 g and the converged recovery system raised the recovery mass. **The canopy has to be reefed, and for a second reason layer 2 did not give:** a recovery system is specified over the flight envelope, not at one speed. Full-open deployment is capped at 11.89 m/s — 36% of V_Cmax and 32% of V_D — and every case that is not a leisurely commanded recovery arrives faster: the airframe sees **7.7× limit at V_Cmax and 9.5× at V_D**.

### 3. The reefing schedule — and why one stage cannot work

Opening shock is computed by the **Pflanz method** (Knacke, *Parachute Recovery Systems Design Manual*, NWC TP 6575, §5.4): F = C_D S · q · C_x · X₁. The finite-mass factor X₁ is not read off Knacke's figure 5-52 — Pflanz's own equation of motion is integrated in closed form, giving X₁ = max over τ of τⁿ/(1 + C_x τⁿ⁺¹/(A(n+1)))², which tends to 1 as the ballistic parameter A grows. `selfcheck()` asserts that limit.

Stage 1 is sized on the **infinite-mass bound** at V_D, deliberately: the finite-mass reduction is large (X₁ = 0.719 at A = 2.23 here) but it depends entirely on the fill time, and the fill time of this canopy has never been measured. The infinite-mass bound is fill-time *independent*, so a reefing ratio that closes against it closes for every fill time.

**The sizing target is not the allowable.** The first revision of this module set every stage's opening bound *equal* to the airframe allowable, so its reserve factor was 1.000 by construction at any mass. At the 52.22 kg re-baseline that produced **1,583 N against a 1,583 N allowable — exactly zero margin**, which is a real design outcome and not a rounding accident. The schedule is now sized against **F_size = F_allow / 1.15** = 1,376 N, a stated reserve covering the ±10% band on C_x.

ε₁ = F_size / (C_x q_D C_D S) = **0.0915** → **reefing ratio D_R/D_0 = 0.303**, a reefing line 4.83 m long on a 15.97 m skirt.

**One reefing stage does not close.** Under the stage-1 canopy the aircraft settles at a terminal **19.27 m/s**; the full canopy may only be opened below **11.89 m/s**. The constraint is a terminal velocity, not a time, so no disreef delay of any length works. That — not conservatism — is why the canopy is reefed in 3 stages.

| Stage | Drag area m² | % full | Opens at | Terminal m/s | Cutter delay |
|---|---:|---:|---:|---:|---:|
| 1 (reefed) | 1.393 | 9.2 | 0.0 s | 19.27 | — |
| 2 (reefed) | 3.173 | 20.8 | 1.0 s | 12.97 | **1.0 s** |
| 3 (reefed) | 8.589 | 56.4 | 2.0 s | 7.95 | **1.0 s** |
| 4 (full open) | 15.221 | 100.0 | 3.0 s | 5.98 | **1.0 s** |

Cutter delays come from the standard pyrotechnic ladder, and each stage area is the largest **F_size** permits at the speed the aircraft has actually reached across the whole envelope when that cutter fires — not at the nominal case. The reserve factor cost 3 reefed stages instead of 2, so **6 cutters instead of 4** and one more pyrotechnic event in the FMEA. It did **not** cost altitude: a tighter stage 1 followed by an earlier disreef reaches steady descent sooner.

Integrated worst case (V_D, level, 34.22 kg): peak **962 N = 2.87 g** at t = 0.49 s, MS **0.65** against the 1,583 N allowable. The Pflanz closed form gives 989 N for the same stage; the 2.8% gap is gravity and path curvature, which the closed form neglects and the integrator does not.

### 3b. D3-3 — the orphaned reefing requirement, accepted here

Layer 2 stated a requirement and named the three quantities it could not supply — the reefing ratio, the disreef delay and the bridle load — and the cross-check's D3 list has carried it as an **orphan** ever since, because no module was recorded as accepting it. **This module accepts it.** Two of the three are satisfied and one is not:

| Quantity | This module | Status |
|---|---|---|
| reefing ratio | D_R/D_0 = **0.303** | SATISFIED — solved from the infinite-mass bound at V_D, not chosen |
| disreef delays | **1.0 s, 2.0 s, 3.0 s** | SATISFIED — each stage opens at the largest area the sizing target permits at the speed the aircraft has actually reached |
| bridle load | **4.72 kN** ultimate at the confluence | SATISFIED — section 6 |

**Still open, and it is why this cannot be called CLOSED:** the reefed drag-area law for a *cross* canopy has no published source. (D_R/D_0)² is projected-area scaling; Knacke figure 5-72 measures solid flat circular canopies only. That is a drop-test item with an acceptance number in section 9, not a modelling choice — so D3-3 is **owned here, designed here, and its residual is a test rather than an orphan**.

**And the sequence still closes at the current recovery mass and load factor**, both of which have moved since it was first sized — the mass up with the converged system, the limit factor *down* to the gust case at the derived cruise speed. Against the 1,583 N limit allowable at 34.22 kg and 4.72 g: the stage-1 sizing bound is 1,376 N (MS +0.15), the integrated peak over the whole sequence is 962 N (MS +0.65), and the full canopy is opened below the 11.89 m/s cap. **4 stages, 3 of them reefed, and the binding margin is the sizing bound rather than the integrated peak** — the difference between the two is finite-mass relief this file deliberately does not spend.

### 4. Extraction — a pilot chute cannot do it

Pack extraction needs 100 N (2 active line stows at 30 N plus 40 N of bag friction) over a 8.11 m strip. To develop 2× that at the 13.53 m/s recovery stall a pilot chute would have to be **2.32 m across** — over half the main canopy. The largest that packs in the bay lid, 0.90 m, works only above **26.2 m/s**. The pilot chute is therefore an anti-hesitation device; the **mortar** is the extractor, and it has to work at zero airspeed.

Mortar: 818 J, **31.7 m/s muzzle velocity**, 1,487 J of gas-generator work. A spring ejector storing that energy would need 16.6 kg of steel on a 34.22 kg aircraft.

> **The largest force the recovery system puts into the airframe is not the opening shock.** A 0.45 m barrel gives a 3,635 N peak mortar reaction against a 962 N peak opening load. It is a short compressive impulse into the recovery-bay frame rather than a tension into the bridle, so it takes a different load path — and it appears in neither layer 1 nor layer 2.

**Tail clearance.** The bag must clear a corner 1.09 m aft and 0.74 m up (the fin tip, from layer 1's S_VT and AR_VT). Fired **vertically** it is already metres above the fin by the time it reaches the fin station; tilting the mortar aft *reduces* clearance and buys nothing. The minimum muzzle velocity for 1 m of clearance at V_D is well below the 31.7 m/s the extraction energy already demands, so this is a **geometry-eliminated** failure mode rather than a mitigated one.

### 5. The minimum safe recovery altitude — the number the operator needs

One schedule and one set of cutter delays cover the whole envelope, because a reefing cutter is a timer, not a sensor.

| Case | Peak F | n | Allowable | MS | h to steady descent |
|---|---:|---:|---:|---:|---:|
| stall, level          (min V) | 586 N | 1.75 | 1,583 N | 1.70 | 45.8 m |
| cruise, level         (nominal) | 583 N | 1.74 | 1,583 N | 1.71 | 43.0 m |
| VCmax, level | 786 N | 2.34 | 1,583 N | 1.01 | 42.3 m |
| V_D, level            (design) | 962 N | 2.87 | 1,583 N | 0.65 | 41.9 m |
| V_D, 30 deg dive      (upset) | 1,076 N | 3.21 | 1,583 N | 0.47 | 64.5 m |
| VCmax, level, ABORT w/ stores | 997 N | 1.95 | 2,415 N | 1.42 | 46.6 m |
| V_D, 30 deg dive, ABORT | 1,407 N | 2.75 | 2,415 N | 0.72 | 72.7 m |

| Altitude budget, worst case (V_D in a 30° dive) | m |
|---|---:|
| termination command → mortar fire | 5.9 |
| mortar fire → line stretch | 9.6 |
| line stretch → steady descent (3 stages) | 64.5 |
| airbag arm and inflate | 8.6 |
| dispersion and decision margin | 25.0 |
| **MINIMUM SAFE RECOVERY ALTITUDE** | **113.7** |

**Maximum** deployment altitude is not set by loads — q falls with density, so a high deployment is the gentle one — but by **drift**: from layer 1's 3,000 m cruise the canopy takes 466 s to reach the ground and drifts **3.7 km** in the stated 8 m/s wind limit. It has no glide and no steering, so the release point is the only control.

**120 m AGL** for the flight manual. Below it the sequence does not complete and the aircraft arrives on a partially inflated canopy. A *commanded* recovery from level cruise needs far less, so the manual needs both numbers, not one. This figure appears nowhere in layers 1 or 2.

The design is deliberately insensitive to the one number a drop test would have to measure: sweeping the fill constant from 0.5 to 24 moves the stage-1 peak from 1,355 N down to 735 N — **every value at or below the 1,583 N allowable**, because the sizing was done at the n → 0 limit.

### 6. Bridle — and the hang attitude the geometry refuses to give

The maximum predicted bridle load is the infinite-mass bound for **every** stage at the speed that stage actually opens, across the envelope: **2,099 N limit**, governed by the V_D dive with stores aboard. At ×1.5 (UL2.3) × 1.5 (composite attachment) that is **4.72 kN ultimate** at the confluence. Layer 2's ~6.9 kN came from an infinite-mass full-open shock at a speed the reefed system never sees full-open; the honest comparison is 2.10 kN limit against that 6.9 kN.

Two legs on the keel centreline, at frames that already exist: forward at the **wing spar carry-through** (x = 0.884 m), aft at the **recovery-bay frame** (x = 1.183 m, which also reacts the mortar).

> **The hang attitude is not a free choice.** A leg can only pull, so the confluence must lie between the hard points. Across the admissible range the achievable attitude is **-1.6° to -4.9°** — nose-**down** throughout. The 10° nose-up the touchdown wants would need a forward hard point at x ≤ 0.575 m, forward of the wing entirely and in the bay that carries the engine mount. That third frame is rejected on mass and complexity, and the consequence is carried forward rather than wished away: the aircraft hangs at **-1.59°**, essentially level, so **nothing in §8 may rely on attitude to protect the nose — the airbag stroke has to do it.**

| Leg | Angle from vertical | Limit | Ultimate | Webbing |
|---|---:|---:|---:|---|
| forward (pickup) | 4.5° | 1,364 N | **3,068 N** | Type III  25 mm tubular, MS 1.15 |
| aft | 8.2° | 747 N | 1,682 N | Type III  25 mm tubular, MS 2.93 |
| riser (below swivel) | vertical | 2,099 N | 4,723 N | Type III  25 mm tubular, MS 0.40 |

Textile allowables follow the recovery convention (Knacke ch. 6 / AFFDL-TR-78-151): joint 0.8 × abrasion 0.9 × moisture/temperature 0.85 × fatigue 0.9 = **0.551** on rated strength, with a design factor of 1.5 on the maximum predicted load. A swivel rated to the full 4.72 kN sits between the confluence and the riser.

### 7. The pickup, the mass it costs, and the CG

The forward pickup sits **on** the spar carry-through frame, 64 mm from the recovery CG — a 3.07 kN vertical pull added to a frame layer 2 already sizes for 1,721 N·m of ultimate wing-root bending. That is the whole reason to put it there. 4 × M6 in double shear, a 7075-T651 lug, and a local laminate pad **sized by bearing, not by strength**: 0.90 mm. The fitting is bolted through with a backing plate, never bonded — a bonded pad under a vertical pull loads the bondline in peel.

Bearing is checked against **250 MPa**, not layer 2's "~350 MPa typical". 350 MPa is a prepreg number in a file whose own material block establishes wet layup at 340 MPa compression.

| | Recovery system |
|---|---:|
| designed, itemised, this iteration | **3.971 kg** at x 1.120 m |
| **already carried by layer 1** (`M_REC_AFT`+`M_REC_BAG`+`M_REC_FWD`) | 3.934 kg at x 1.183 m |
| first-iteration difference | 0.037 kg |
| **fixed point, canopy and airbag re-solved at the resulting mass** | **3.973 kg** |
| **genuinely additional to layer 1** | **0.039 kg** |

Layer 1 no longer holds an allowance for this: it carries **these same thirteen items**, at this module's own numbers, split into three sub-items at three arms. So the honest delta is not the designed mass and not the first-iteration difference — it is the **convergence residual**, because the canopy is sized by the mass it lowers (S₀ = 2mg/ρV²C_D0, exactly proportional to m) and layer 1 carries the canopy that was sized for the aircraft *before* that canopy was in it. Iterating the loop closes it in 4 steps.

Recomputed through layer 2's release sequence — not asserted — that residual moves the aft CG limit from 37.38% to **37.42% MAC** and the aft static margin to **7.35%** against a neutral point of 44.8% MAC and layer 2's own 5% gate. **The envelope still closes.** MTOW rises 52.22 → 52.26 kg.

Adding the *designed system* to a layer 1 that already contains it — the cross-audit's check **B3b** — would instead put the aft limit at 40.87% MAC and the static margin at 3.90%. That is arithmetic, not aeroplane.

### 8. Airbag and touchdown

The descent rate the system actually produces is **5.98 m/s** at sea level (7.39 m/s with stores aboard), not the 6.0 m/s it was sized to. With a 2.0 m/s vertical gust (AFFDL-TR-78-151 uses 5–7 ft/s for parachute landing) touchdown is at 7.98 m/s and 1,091 J.

**A landing load is a limit load and carries the same ×1.5 to ultimate as any other**, so the touchdown factor may not exceed the airframe's 4.72 g limit — and that, not the bag, sets the stroke: **689 mm**. Layer 2's table offered 6/10/15 g; 10 g limit is 15.0 g ultimate against an 7.07 g airframe, 2.12× over.

Bag: 0.60 × 0.90 m footprint, working pressure 2,931 Pa, vent-patch blow-off at 3,371 Pa, vent area 1,039 cm² (19% of the footprint — a low-pressure bag needs a large vent), 372 L **aspirated**, 0.98 kg.

**Two things do not close, and are reported as failures rather than tuned away:**

1. **Recovery with stores aboard.** 7.39 m/s + gust into the same stroke is **6.53 g limit, 9.79 g ultimate** against 7.07 g — over by 0.38×. **Requirement: stores are jettisoned before recovery.** Holding the limit at abort mass would need 954 mm of stroke, which does not fit.
2. **The propeller strikes.** At the 1.59° nose-down hang, layer 1's largest candidate propeller (0.71 m — layer 1 does not down-select) puts a tip 218 mm below the belly against 100 mm of residual bag height. Requirement: a folding or frangible propeller, or a blades-horizontal engine stop with that clearance. This is a constraint handed **back** to layer 1.

**Tip-over cannot be prevented by footprint.** With the CG 260 mm above the ground at the end of the stroke, the aircraft rolls above **1.64 m/s** of horizontal speed; standing up in the stated 8 m/s wind limit would need a footprint half-width larger than the wingspan. It must be managed instead — and the number that makes canopy disconnect a **primary function** is this: at the wind limit the still-inflated canopy pulls **597 N horizontally, 1.8× the aircraft's own weight**. It does not merely tip the aircraft, it drags it.

### 9. Sequence and FMEA

The timeline runs 12.41 s from termination command to canopy disconnect. Reefing cutters are pyrotechnic timers armed by a lanyard at line stretch — not commanded, not sensed, not resettable, which is why §3 had to size one schedule for the whole envelope. The airbag arms on **radar altitude**, not on the sequence clock, because the clock does not know where the ground is; disconnect is on **weight-on-bag**, not on a timer, because a timer that fires early puts the aircraft down with no canopy.

Dual initiators and dual cutters take every pyrotechnic mode to ~10⁻⁶ and lift the system from R = 0.98510 single-string to R = **0.997983** across 10 series modes — and that still misses the 0.999 target, because the residual is dominated by the one mode redundancy cannot touch: **deployment-bag hang-up**, a single mechanical event with no parallel path. To reach the target its rate must be ≤ 9.8e-04, 2× better than assumed.

> **And that number cannot be drop-tested.** By the rule of three, demonstrating p ≤ 9.8e-04 at 95% confidence needs **3,052 consecutive successful deployments**. An affordable 20-drop programme demonstrates only p ≤ 0.15. The reliability target is therefore **not demonstrable by test at this budget** and must be argued from a qualified heritage bag and mortar, with the 20 drops as a workmanship check on this installation — not as evidence of the rate. Stating it any other way would be the error this package exists to avoid.

### 10. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_rec.py` and re-runnable; every number on this page is interpolated from that module. The opening-shock method is Pflanz as given in Knacke, *Parachute Recovery Systems Design Manual* (NWC TP 6575); canopy drag, opening-force coefficients and fill constants are Knacke's tables 5-1 and 5-6 with their bands quoted; textile factors follow AFFDL-TR-78-151. Airframe factors and the load envelope are **imported** from `fischer26m_sd.py`, and the mass, geometry and CG data from `fischer26m_pd.py` — nothing is copied across.

Three numbers can only honestly come from a drop test — the canopy fill constant, the reefed drag-area ratio of a cross canopy, and the pack extraction force — and the design is deliberately sized so that it closes at the conservative end of each rather than at the best estimate. No 26-M has been built, no canopy has been dropped, and layer 2's `recovery_report()` has **not** been edited: the six defects this module found are recorded in its UPSTREAM FINDING section instead.

<details>
<summary>Full calculator output</summary>

```
====================================================================================
1. RECOVERY STATE, CANOPY TYPE AND SIZE
====================================================================================
  recovery state: 34.22 kg (empty 33.62 + reserve fuel 0.60, stores expended)
  CG at recovery  x = 0.947 m from nose = 37.4% MAC   (= layer 2's aft CG limit 37.4%)
  target descent rate 6.0 m/s at sea level  -> required C_D*S  15.22 m^2
  deployment envelope: V_stall 13.53 | V_cruise  26.8 | VCmax  33.0 | V_D 36.67  m/s
  airframe allowable at recovery mass: limit 4.72 g =  1,583 N ; ultimate  2,374 N

  canopy                 C_D0    S_0   D_0  cloth   pack  C_x F_inf@VCmax   osc
                         used    m^2     m     kg      L               kN   deg
  solid flat circular    0.75  20.29  5.08   1.51    3.8 1.80       18.27    25
  conical, 25 deg        0.80  19.03  4.92   1.43    3.6 1.80       18.27    20
  extended skirt, 10%    0.80  19.03  4.92   1.43    3.6 1.40       14.21    12
  cross (cruciform)      0.75  20.29  5.08   1.51    3.8 1.20       12.18     3
  ringslot               0.60  25.37  5.68   1.82    4.6 1.30       13.20     4
    C_D0 bands, C_x and the fill constants are Knacke PRSDM tables 5-1/5-6;
    the C_D0 used is stated per row and is inside each published band.

  SELECTION
    lowest opening shock : cross (cruciform) at 12.18 kN
    smallest pack        : conical, 25 deg at 3.6 L
    Every one of them exceeds the 1.58 kN limit allowable full-open at VCmax,
    by 7.7x even for the gentlest. Reefing is not a refinement; it
    is the only way any of these canopies can be used at all (sections 2-3).
    Selected: CROSS (cruciform). Three reasons, in order of weight:
      1. C_x 1.2 against 1.8 for a solid flat circular — the reefed stage-1
         drag area scales as 1/C_x, so the cross buys 1.50x more stage-1 area for
         the same airframe load, which is 1.50x more deceleration before disreef.
      2. oscillation +-3 deg against +-25 deg. Section 8 needs the airframe to
         arrive on its belly with the airbag under it; a canopy that swings +-25 deg
         does not deliver that, and the tip-over check fails on attitude alone.
      3. TWO flat rectangles sewn crosswise; no gore patterning. The operator's stated
         constraint elsewhere in this package is what a small team can actually build;
         a cross canopy is two hemmed rectangles and 16 lines, against 24 patterned
         gores. It costs +6% in system mass and +6% in pack volume
         against the smallest-packing candidate (conical, 25 deg) to get it.

  CROSS CANOPY GEOMETRY
    cloth area S_0         20.29 m^2      (C_D0 0.75, Knacke band 0.60-0.85)
    nominal diameter D_0    5.08 m        = sqrt(4*S_0/pi)
    full-open drag area    15.22 m^2      C_D0*S_0
    arm ratio L/W           3.00          standard cross, 3 to 4
    arm L x W               6.04 x 2.01 m   two rectangles, S_0 = 2LW - W^2
    suspension lines          16          length 5.08 m (1.00*D_0, Knacke 0.8-1.15)
    cloth + line mass       1.51 kg       packed volume 3.8 L

====================================================================================
2. THE FAILING CASE, RE-DERIVED — and it fails for layer 2's reason too, at the right mass
====================================================================================
  Full-open deployment, INFINITE-MASS bound F = C_x q C_D*S, against the
  airframe limit allowable 1,583 N (4.72 g on 34.22 kg):

      V_dep        q     F_inf       n  vs allow
        m/s       Pa        kN       g         x
      13.53    112.2      2.05    6.10      1.29
      15.00    137.8      2.52    7.50      1.59
      20.00    245.0      4.47   13.33      2.83
      25.00    382.8      6.99   20.83      4.42
      26.82    440.5      8.05   23.97      5.08
      33.00    667.0     12.18   36.30      7.70
      36.67    823.5     15.04   44.81      9.50

  Crossing speed, this canopy, LIMIT convention: V* = sqrt(2F/(rho C_x C_D S)) = 11.89 m/s
  Stall speed AT THE RECOVERY MASS (34.22 kg): 13.53 m/s
    -> 11.89 m/s is BELOW stall by 12%.

  LAYER 2's OWN LINE, REDONE AT THE RIGHT MASS. `recovery_report()`
  computes V_ok from the RECOVERY mass and then compares it with vn_diagram()['vs1'],
  which is the 1 g stall at MTOW 52.22 kg = 16.72 m/s. The aircraft
  recovering weighs 34.22 kg and stalls at 13.53 m/s. Redo layer 2's own line
  with the right stall speed:
    layer 2's ULTIMATE convention                  V_ok 11.89 -> NOT FEASIBLE 0.88x stall
    the LIMIT convention used elsewhere            V_ok  9.71 -> NOT FEASIBLE 0.72x stall
    LAYER 2's CONCLUSION REPRODUCES — 'there is NO flyable full-open
    deployment speed' is TRUE, on BOTH conventions and at the RIGHT mass.
    It is not true for layer 2's reason: layer 2 compared a recovery-mass
    deployment speed against an MTOW stall, and that comparison is still
    wrong. Redone at 34.22 kg it holds anyway, by 12% on the closer of the
    two conventions and 28% on the further one. THIS SECTION USED
    TO SAY THE OPPOSITE — that the headline was an artefact of a mass
    mismatch, true only under the limit convention and only by a few per
    cent. It stopped being true when the derived cruise speed lowered the
    gust load factor to 4.72 g and the converged recovery system
    raised the recovery mass. See UPSTREAM FINDING 1, which records the
    change of side rather than hiding it.

  THE CANOPY STILL HAS TO BE REEFED, and for a SECOND reason layer 2 did not give.
  A recovery system is specified over the FLIGHT ENVELOPE, not at one speed.
  Full-open deployment is capped at 11.89 m/s = 36% of VCmax and 32% of V_D.
  Every case that is not a leisurely commanded recovery — engine failure at
  cruise, control upset, flight termination, a deployment while still in the
  gust field — arrives faster than that, and the airframe sees
  7.7x limit at VCmax and 9.5x limit at V_D.
  THAT is the failing case, it is not marginal, and reefing is the fix.

====================================================================================
3. REEFING DESIGN AND THE INTEGRATED TRAJECTORY
====================================================================================
  THE SIZING TARGET, AND WHY IT IS NOT THE ALLOWABLE
    airframe limit allowable at recovery mass     1,583 N   (4.72 g x 34.22 kg)
    reefing design factor (REEF_DESIGN_FACTOR)     1.15
    SIZING TARGET F_size = F_allow / factor        1,376 N
    Every stage below is sized against F_size, not against F_allow. The
    first revision of this file sized against F_allow itself, so the
    predicted opening bound EQUALLED the allowable by construction and the
    reserve factor was 1.000 at any mass. At the 52.22 kg re-baseline
    that produced 1,583 N against a 1,583 N allowable — zero margin,
    which is a real design outcome and is what forced this factor.
    It is paid for below in cutters and reefing lines, not in altitude.

  STAGE 1, sized on the infinite-mass bound at the maximum credible
  deployment speed V_D 36.67 m/s (upset / flight termination):
    eps_1 = F_size / (C_x q_D C_D S) = 1,376 / (1.2 x 823.5 x 15.22) = 0.0915
    stage-1 drag area    1.393 m^2  (9.2% of full open)
    REEFING RATIO D_R/D_0 = sqrt(eps_1) = 0.303  -> reefing line 4.83 m
    (skirt circumference pi*D_0 = 15.97 m; the ratio is the
     reefing-line length as a fraction of it, the usual convention)

  ONE REEFING STAGE DOES NOT CLOSE — and no disreef delay fixes it.
    Under the stage-1 canopy the aircraft settles at a terminal 19.27 m/s.
    The full canopy may only be opened below 11.89 m/s (infinite-mass bound).
    19.27 > 11.89: the aircraft never gets slow enough. A single reefing stage
    is unusable however long the cutter delay, because the constraint is a TERMINAL
    VELOCITY, not a time. This is the reason a second reefing stage exists below;
    it is not conservatism, it is the only schedule that closes.

  THE SCHEDULE (4 stages, 3 reefed)
    stage    drag area  % full  opens at  v_terminal   cutter
                   m^2                 s         m/s         
    1            1.393     9.2       0.0       19.27        -
    2            3.173    20.8       1.0       12.97    1.0 s
    3            8.589    56.4       2.0        7.95    1.0 s
    4           15.221   100.0       3.0        5.98    1.0 s
    cutter delays come from the standard pyrotechnic ladder 1, 1.5, 2, 2.5, 3, 4, 6, 8 s;
    each stage area is the largest F_size permits at the speed the
    aircraft has actually reached when that cutter fires.
    WHAT THE DESIGN FACTOR COST: 3 reefed stages instead of the 2
    the zero-margin schedule needed, so 6 cutters instead of 4 and 3 reefing
    lines instead of 2 — 240 g against 160 g, and one more pyrotechnic event in the
    reliability chain (section 9 re-runs the FMEA with it). It did NOT
    cost altitude: a tighter stage 1 followed by an earlier disreef
    reaches steady descent sooner, not later — the time history below.

  TIME HISTORY — worst case: deployment at V_D 36.67 m/s, level, 34.22 kg
         t       V    C_D S        F      n  alt lost    range  event
         s     m/s      m^2        N      g         m        m
      0.00   36.67    0.000        0   0.00       0.0      0.0  stage 1 inflation starts
      0.25   35.42    0.434      333   0.99       0.3      9.1  
      0.49   30.65    1.671      962   2.87       1.1     17.1  PEAK LOAD
      0.75   25.13    1.524      589   1.76       2.4     24.1  
      1.00   22.01    1.393      413   1.23       4.0     29.7  stage 2 inflation starts
      1.42   17.22    3.804      691   2.06       7.3     37.3  stage 2 full (0.42 s fill)
      1.50   16.06    3.680      581   1.73       8.1     38.5  
      2.00   12.99    3.173      328   0.98      12.5     43.9  stage 3 inflation starts
      3.00   10.28    7.094      459   1.37      22.7     49.9  stage 4 inflation starts
      3.35    8.70    9.157      424   1.26      25.8     50.8  stage 3 full (1.35 s fill)
      4.00    7.12   13.253      412   1.23      30.9     51.6  
      4.44    6.08   18.260      413   1.23      33.8     51.9  stage 4 full (1.44 s fill)
      5.86    5.86   15.258      321   0.96      41.9     52.0  steady descent
      6.00    5.91   15.221      325   0.97      42.8     52.0  
      8.00    5.98   15.221      334   0.99      54.7     52.1  
     10.00    5.98   15.221      334   0.99      66.7     52.1  
    peak load 962 N = 2.87 g at t 0.49 s, V 30.7 m/s
    against the 1,583 N limit allowable: MS +0.65
    per-stage peaks:  stage 1 962 N (2.87 g)  stage 2 691 N (2.06 g)  stage 3 459 N (1.37 g)  stage 4 555 N (1.65 g)

  CROSS-CHECK: PFLANZ CLOSED FORM vs THE INTEGRATOR (stage 1)
    fill time t_f = n*D_R/V = 11.7*1.54/36.67 = 0.491 s
    ballistic parameter A = 2m/(rho V t_f C_D S) = 2.230
    Pflanz X1 = 0.719  ->  F = C_x q C_D S X1 = 989 N
    integrator peak (gravity, airframe drag and path curvature included): 962 N
    agreement 2.8%. The closed form neglects gravity and
    the turning flight path; the integrator does not. Both are far below the
    infinite-mass bound 1,376 N the stage was SIZED on.

  DOES THE REEFED SEQUENCE STILL CLOSE AT 34.22 kg AND 4.72 g?
    Both inputs have moved since this schedule was first sized: the
    recovery mass rose with the converged system and the limit load factor
    FELL to the gust case at the derived cruise speed. Re-checked, against
    the 1,583 N limit allowable at that mass and factor:
      stage-1 sizing bound at V_D, infinite mass     1,376 N   MS  +0.15   OK
      the target every stage is sized against        1,376 N   MS  +0.15   OK
      integrated peak over the whole sequence          962 N   MS  +0.65   OK
      speed when the last cutter fires               10.28 m/s   cap 11.89 m/s  OK
    VERDICT: THE SEQUENCE CLOSES. 4 stages, 3 of them reefed, and the
    binding margin is the stage-1 sizing bound at MS +0.15 —
    the INTEGRATED peak is a further 30% below it,
    and that difference is finite-mass relief this file does not spend.
    The full canopy is opened at 10.28 m/s against a 11.89 m/s cap,
    which is the same cap section 2 shows no FLYING speed can meet:
    the reefed stages are what get the aircraft below it.

  D3-3  REEFING DESIGN: RATIO, DISREEF DELAY, BRIDLE LOAD   [ACCEPTED HERE]
    Layer 2 STATED this requirement and named the three quantities it
    could not supply. The cross-check's D3 list has carried it as an
    orphan ever since, because no module was recorded as accepting it.
    RESOLUTION: THIS MODULE ACCEPTS IT, and it is SATISFIED for two of
    the three and OPEN on one:
      reefing ratio      D_R/D_0 = 0.303  SATISFIED — solved from the
                         infinite-mass bound at V_D, not chosen
      disreef delays     1.0, 2.0, 3.0 s        SATISFIED — each stage opens at
                         the largest area F_size permits at the speed the
                         aircraft has actually reached
      bridle load        section 6 sizes it at the peak above  SATISFIED
    STILL OPEN, and it is the reason this cannot be called CLOSED: the
    reefed drag-area law for a CROSS canopy has no published source.
    (D_R/D_0)^2 is projected-area scaling; Knacke figure 5-72 measures
    SOLID FLAT CIRCULAR canopies only. That is a DROP-TEST item with an
    acceptance number in section 9, not a modelling choice — so D3-3 is
    OWNED here, DESIGNED here, and its residual is a test, not an orphan.

====================================================================================
4. PILOT CHUTE, MORTAR, AND THE TAIL-CLEARANCE CHECK
====================================================================================
  PACK EXTRACTION
    8 line stows, 2 resisting at once at 30 N each            60 N
    canopy-to-bag sliding friction, mouth-locked bag           40 N
    EXTRACTION FORCE                                          100 N
    strip distance: lines 5.08 m + canopy 3.02 m = 8.11 m
    deployed mass (canopy 1.51 + bag 0.12)            1.63 kg
    the deployment bag's OWN drag helps pull the pack out (C_D S 0.030 m^2 broadside):
      at 13.53 m/s it contributes   3.4 N =    3% of the extraction force
      at 26.82 m/s it contributes  13.2 N =   13% of the extraction force
      at 33.00 m/s it contributes  20.0 N =   20% of the extraction force
    — which is the wrong way round: it helps most where help is least needed.

  A PILOT CHUTE CANNOT DO THE EXTRACTION AT THIS AIRCRAFT'S SPEEDS.
    2x100 N at 13.53 m/s needs C_D S  1.78 m^2, D_pilot 1.74 m
    2x100 N at 15.00 m/s needs C_D S  1.45 m^2, D_pilot 1.57 m
    2x100 N at 26.82 m/s needs C_D S  0.45 m^2, D_pilot 0.88 m
    2x100 N at 33.00 m/s needs C_D S  0.30 m^2, D_pilot 0.71 m
    The largest pilot chute that packs in the bay lid is D 0.90 m
    (C_D S 0.48 m^2, conical, C_D0 0.75). It develops 2x the extraction
    force only above 26.2 m/s — and the recovery envelope runs down to the
    13.53 m/s stall, with a commanded recovery normally flown slower still.
    Over 48% of the deployment speed range it cannot extract. The pilot chute is therefore an
    ANTI-HESITATION and lifting device, NOT the extractor. The MORTAR is the
    extractor, and it must work at zero airspeed.

  MORTAR
    energy to strip the pack and arrive at line stretch with 3 m/s residual:
      E = F_ext*strip + 0.5*m*v_res^2 = 100x8.11 + 7 = 818 J
    muzzle velocity  v = sqrt(2E/m) = 31.7 m/s
    gas-generator work at 55% efficiency: 1,487 J
    time from muzzle to line stretch 467 ms

      barrel  ejection time  mean reaction   peak (x2)
           m             ms              N           N
        0.20           12.6          4,089       8,179
        0.30           18.9          2,726       5,452
        0.45           28.4          1,817       3,635
        0.60           37.9          1,363       2,726
    Selected 0.45 m barrel: 1,817 N mean, 3,635 N peak reaction.
  FINDING: the mortar reaction, not the opening shock, is the largest force
  the recovery system puts into the airframe — 3,635 N peak against a peak opening
  load computed in section 3. It is a short compressive impulse into the
  recovery-bay frame rather than a tension into the bridle, so it takes a
  different load path, and it is not in layer 1's or layer 2's load set at all.
    A spring ejector is not a candidate. A helical steel spring stores
    eta*tau^2/(4G) = 0.25*700^2/(4*79.3) = 386 kJ/m^3, so 818 J needs
    2.1 L of steel = 16.6 kg on a 34.22 kg aircraft. A gas generator it is.

  TAIL CLEARANCE — the classic failure is a canopy through the fin
    muzzle at x 1.18 m (layer 1's recovery-bay arm), z 0.160 m above the
    fuselage centreline; fin LE at x 2.28 m, tip 0.74 m up (S_VT 0.363 m^2,
    AR 1.5) -> the bag must clear a corner 1.09 m aft and 0.74 m up.

     tilt aft   V_dep   dz at fin station  clearance
          deg     m/s                   m          m
            0   13.53               18.43      17.69
            0   26.82               12.62      11.88
            0   36.67               10.21       9.47
           15   13.53                3.86       3.13
           15   26.82                3.73       2.99
           15   36.67                3.60       2.86
           30   13.53                1.86       1.12
           30   26.82                1.85       1.11
           30   36.67                1.83       1.09
    worst case 1.09 m clearance at 30 deg tilt, 36.67 m/s
    A vertical mortar is the right answer: the bag leaves at 31.7 m/s upward while
    the relative aft drift is driven only by the bag's own drag, so it is
    already metres above the fin by the time it reaches the fin station.
    Tilting the mortar aft REDUCES clearance and buys nothing.
    REQUIREMENT: minimum muzzle velocity for 1.0 m clearance at the fin
    station at V_D: v_muzzle >= 7.0 m/s. Design 31.7 m/s -> MS +3.53.

====================================================================================
5. DEPLOYMENT ENVELOPE AND THE MINIMUM SAFE RECOVERY ALTITUDE
====================================================================================
  Every case below uses the SAME schedule and the SAME cutter delays — a reefing
  cutter is a timer, not a sensor, so one schedule has to cover the whole envelope.

    case                                 peak F      n    allow     MS  h to steady  V_desc
                                              N      g        N                   m     m/s
    stall, level          (min V)           586   1.75    1,583  +1.70         45.8    5.98
    cruise, level         (nominal)         583   1.74    1,583  +1.71         43.0    5.98
    VCmax, level                            786   2.34    1,583  +1.01         42.3    5.98
    V_D, level            (design)          962   2.87    1,583  +0.65         41.9    5.98
    V_D, 30 deg dive      (upset)         1,076   3.21    1,583  +0.47         64.5    5.98
    VCmax, level, ABORT w/ stores           997   1.95    2,415  +1.42         46.6    7.39
    V_D, 30 deg dive, ABORT               1,407   2.75    2,415  +0.72         72.7    7.39
    The ABORT rows are recovery with all 4 stores and full fuel still aboard —
    a launch abort or an immediate return. The opening force barely moves (it is
    C_x q C_D S, in which mass appears only through the deceleration) but the
    allowable rises with mass, so the ABORT case is the EASY one for the
    airframe and the HARD one for the airbag: descent 7.39 m/s, section 8.

  SENSITIVITY TO THE FILL CONSTANT — why the sizing does not depend on it
      n_fill  t_f stage1       A     X1   peak F  vs allow
                       s                       N          
         0.5       0.021   52.18  0.985    1,355      0.86
         2.0       0.084   13.04  0.941    1,296      0.82
         4.0       0.168    6.52  0.888    1,222      0.77
         8.0       0.336    3.26  0.793    1,092      0.69
        11.7       0.491    2.23  0.719      989      0.63
        16.0       0.671    1.63  0.645      888      0.56
        24.0       1.007    1.09  0.534      735      0.46
    Knacke's table value for a cross canopy is 11.7. The stage-1 area was sized
    on the n_fill -> 0 (infinite-mass) limit, where X1 -> 1 and the load is
    exactly the 1,583 N allowable. EVERY row is at or below it. That is the
    property that makes the design independent of the one number a drop test
    would have to measure.
    A drop test that confirms n_fill >= 8 would justify raising the stage-1
    area by roughly 1/X1 and deleting one reefing stage. That is the single
    highest-value test in this file. ACCEPTANCE: measured t_f >= 0.34 s
    at 36.7 m/s line-stretch speed, over 5 drops.

  DEPLOYMENT ALTITUDE — descent rate depends on where the field is
     field elev     rho   V_desc  touchdown KE
              m  kg/m^3      m/s             J
              0   1.225     5.98           613
            500   1.167     6.13           643
           1000   1.112     6.28           675
           1500   1.058     6.44           709
           2000   1.006     6.60           746

  MAXIMUM DEPLOYMENT ALTITUDE is not set by the loads — q falls with density, so
  a high deployment is the gentle one. It is set by DRIFT:
     deploy at  descent time   drift at wind limit
         m AGL             s                     m
           500            83                   660
          1000           163                 1,305
          2000           318                 2,547
          3000           466                 3,729
    A recovery commanded at layer 1's 3000 m cruise altitude drifts kilometres
    in the 8 m/s wind limit. The canopy has no glide and no steering, so the
    release point is the only control: descend to a stated recovery altitude
    upwind of the site FIRST, then deploy. That is an operational procedure,
    and the minimum safe altitude below is its floor.

    The canopy was sized at sea level. A 1500 m field costs +8% in descent rate
    and +16% in touchdown energy, which the airbag in section 8 must carry.

  ALTITUDE BUDGET — worst case: V_D 36.67 m/s in a 30 deg dive
    phase                                              time s  altitude m
    termination command -> mortar fire (latency)         0.30         5.9
    mortar fire -> line stretch (bag strip)              0.47         9.6
    line stretch -> steady descent (3 stages)            5.85        64.5
    airbag arm and inflate before touchdown              0.60         8.6
    sequence dispersion and decision margin              0.00        25.0
    ---------------------------------------------------------------------
    MINIMUM SAFE RECOVERY ALTITUDE (AGL)                 7.22       113.7
    Round up for the flight manual: 120 m AGL.
    Below that the sequence does not complete and the aircraft arrives on a
    partially inflated canopy. This is the number the operator needs and it
    appears nowhere in layers 1 or 2.
    A commanded recovery from level cruise needs only 43 m of sequence,
    77 m AGL all-in — so a planned recovery has margin the termination case
    does not, and the flight manual needs both numbers, not one.

====================================================================================
6. BRIDLE, RISERS, CONFLUENCE AND THE HANG ATTITUDE
====================================================================================
  MAXIMUM PREDICTED BRIDLE LOAD — infinite-mass bound at every stage, at the
  speed that stage actually opens at, over the whole envelope:
    case                             mass   stage1   stage2   stage3   stage4    allow     MS
                                       kg        N        N        N        N        N
    stall, level          (min V)   34.22      187      540    1,018    1,247    1,583  +0.27
    cruise, level         (nominal)  34.22      736      889    1,039    1,203    1,583  +0.32
    VCmax, level                    34.22    1,115    1,041    1,055    1,189    1,583  +0.33
    V_D, level            (design)  34.22    1,376    1,130    1,065    1,181    1,583  +0.15
    V_D, 30 deg dive      (upset)   34.22    1,376    1,376    1,305    1,188    1,583  +0.15
    VCmax, level, ABORT w/ stores   52.22    1,115    1,380    1,637    1,586    2,415  +0.48
    V_D, 30 deg dive, ABORT         52.22    1,376    1,880    2,099    1,579    2,415  +0.15
    DESIGN LIMIT LOAD  2,099 N  (governed by: V_D, 30 deg dive, ABORT)
    ULTIMATE for the airframe attachment: x1.5 (UL2.3) x1.5 (composite
    attachment, UL2.3 additional) = 4,723 N. Both factors imported from layer 2.
    Layer 2 quoted ~6.9 kN for this attachment from an infinite-mass full-open
    shock at a speed the reefed system never sees full-open. The reefed number is
    4.72 kN ultimate, 0.68x layer 2's figure — and it is an ULTIMATE against
    layer 2's un-factored limit, so the honest comparison is 2.10 kN vs 6.9 kN.

  BRIDLE GEOMETRY — a two-leg harness in the plane of symmetry
    Single-point is rejected: one attachment sets the hang attitude from the
    CG alone and cannot be trimmed, and it puts the whole 4.7 kN into one frame.
    Three-point (two forward, one aft) is rejected on complexity: the lateral
    pair adds two more fittings to carry a load the canopy's +-3 deg oscillation
    never puts off-axis. Two legs on the keel centreline, at existing frames:
      forward hard point  x 0.884 m — wing spar carry-through frame
      aft hard point      x 1.183 m — recovery-bay frame (also the mortar reaction frame)
      CG at recovery      x 0.947 m — between them, 21% of the way aft
      confluence          x 0.989 m, 1.510 m above the centreline
      leg lengths         forward 1.354 m, aft 1.364 m

  THE HANG ATTITUDE IS NOT A FREE CHOICE — and the one we want is not
  available. A leg can only pull, so the confluence must lie between the two
  hard points, and at least 4 deg from vertical at each so both share load:
    confluence station admissible range  x 0.989 to 1.078 m
    hang attitude across that range      -1.6 deg to -4.9 deg (positive = nose-up)
    WANTED +10 deg nose-up. That needs the confluence at x 0.681 m and a
    forward hard point at x <= 0.575 m — forward of the wing entirely, between
    layer 1's engine installation (x 0.36 m) and its avionics bay (x 0.55 m).
    That is a THIRD primary frame carrying 4.7 kN ultimate, in the bay that also
    carries the engine mount. It is rejected here on mass and complexity, and
    the consequence is carried forward honestly:
    SELECTED hang attitude -1.59 deg (nose-down), confluence at the forward
    end of the admissible range. The aircraft hangs essentially LEVEL, not
    nose-up, so nothing in section 8 may rely on attitude to protect the nose
    or the propeller — the airbag stroke has to do it. That is a REQUIREMENT
    this section hands to section 8, and it is the design coupling the brief
    asks about: the bridle geometry constrains the landing gear.
    propeller at x 0.12 m is 0.83 m forward of the CG,
    so at 1.59 deg nose-down its hub sits 23 mm BELOW the CG plane;
    with layer 1's largest candidate propeller D 0.71 m the tip reaches
    0.378 m below the CG plane. Section 8 must keep the belly that far off
    the ground at the end of the airbag stroke.

  LEG LOADS AT THE DESIGN CASE
    leg         angle from vertical    limit  ultimate   share
                                deg        N         N        
    forward                     4.5    1,364     3,068     65%
    aft                         8.2      747     1,682     36%
    check: vertical components sum to 2,099 N = the 2,099 N applied load
    horizontal components sum to +0.0 N (must be zero)

  WEBBING, CORD AND THE SWIVEL
    knockdowns: joint 0.8 x abrasion 0.9 x moisture/temp 0.85 x fatigue 0.9
                = 0.551 on rated strength (Knacke ch.6 / AFFDL-TR-78-151)
    design factor on maximum predicted load: 1.5
    member                      limit N  required rated N                  selected     MS
    main riser (below swivel)     2,099             5,717   Type III  25 mm tubular  +0.40
    forward bridle leg            1,364             3,714   Type III  25 mm tubular  +1.15
    aft bridle leg                  747             2,035   Type III  25 mm tubular  +2.93
    suspension line, 16 lines at 75% sharing: 175 N each -> rated 476 N
      MIL-C-5040 Type III 550 cord is rated 2,450 N -> MS +4.14
    SWIVEL: rated to the ultimate 4,723 N, between the confluence and
    the riser. A cross canopy with 16 lines will take up residual rotation from
    the 3 deg oscillation and from any asymmetry in the disreef; without a
    swivel that torque goes into the lines and reduces the drag area.

====================================================================================
7. AIRFRAME PICKUP STRUCTURE, MASS DELTA AND THE CG RECHECK
====================================================================================
  POSITION
    forward pickup at x 0.884 m — ON the wing spar carry-through
    frame, 64 mm forward of the recovery CG and at the strongest frame in the
    aircraft: layer 2 sizes that frame for 1,721 N.m of ultimate wing root
    bending, so a 3.1 kN vertical pull into it is a small addition to an existing
    load path rather than a new one. That is the whole reason to put it there.
    aft pickup at x 1.183 m — recovery-bay frame, which also reacts
    the 3,635 N mortar impulse in COMPRESSION. Opposite sense, same frame: size it
    for both, not for the larger of the two.

  LOAD PATH AND FITTINGS AT ULTIMATE (x1.5 x1.5 = x2.25)
                limit N    ult N  bolts  bolt shear MS  lam brg MPa     MS
    forward       1,364    3,068    4xM6         +22.59          142  +0.76
    aft             747    1,682    3xM6         +31.28          104  +1.41
    forward lug: 7075-T651, 8 mm thick, 24 mm wide at the pin (e/D 2.0)
      net section 21 MPa vs 524 MPa  MS +23.59
      lug bearing 16 MPa vs 890 MPa  MS +54.69
    local laminate reinforcement, sized by BEARING not by strength:
      forward pad    0.90 mm = 3 wet-laid plies at 0.30 mm, bearing 250 MPa
      aft pad        0.90 mm = 3 wet-laid plies at 0.30 mm, bearing 250 MPa
    Layer 2's joint_report checks bearing against '~350 MPa typical'. That is a
    PREPREG number in a file whose own material block establishes wet layup at
    340 MPa compression, ~0.57x prepreg. 250 MPa is used here. See UPSTREAM FINDING.
    The fitting is BOLTED THROUGH the frame with a backing plate, not bonded.
    A bonded-only pad under a 3.1 kN vertical pull loads the bondline
    in peel, which is the one thing a secondary bond must never be asked to do.

  RECOVERY-SYSTEM MASS — AND WHAT OF IT LAYER 1 ALREADY CARRIES (B3b)
    item                                         kg   arm m
    main canopy + suspension lines            1.510   1.183
    deployment bag                            0.120   1.183
    pilot chute + bridle                      0.100   1.183
    reefing rings and lines (3 stages)        0.060   1.183
    reefing cutters (6, dual per stage)       0.180   1.183
    riser + bridle legs (webbing)             0.097   1.183
    swivel                                    0.100   1.183
    mortar tube, breech, sabot                0.380   1.183
    gas generator + initiator                 0.170   1.183
    forward pickup lug + pad + bolts          0.071   0.884
    aft pickup lug + pad + bolts              0.054   1.183
    airbag, inflator, valve                   0.979   0.947
    altimeter, sequencer, squib drivers       0.150   1.183
    TOTAL, designed, this iteration           3.971   1.120

    LAYER 1 CARRIES THESE SAME THIRTEEN ITEMS. pd.MASS_ITEMS' recovery
    row is not an allowance any more — it is this module's output, split
    into three sub-items so the packer could move them:
    pd.M_REC_AFT  (canopy..sequencer)         2.921   1.290
    pd.M_REC_BAG  (airbag, inflator)          0.942   0.877
    pd.M_REC_FWD  (forward pickup)            0.071   0.849
    CARRIED BY LAYER 1                        3.934   1.183
    RESIDUAL (this iteration)                +0.037  -0.064
    The single lumped ALLOWANCE this section used to argue against no
    longer exists, and the +3.38 points of MAC this section once
    published (cross-audit F-27) is not recoverable here even in
    principle: layer 1 takes the moment once, at the sub-item arms above.

  IS THE RESIDUAL A NEW ITEM, OR A CONVERGENCE ERROR? — it is the second.
    The canopy is sized by the mass it lowers: S_0 = 2 m g / (rho V_desc^2 C_D0),
    exactly proportional to m. Layer 1 carries the canopy that was sized
    for the aircraft BEFORE that canopy was in it. Re-deriving it at the
    resulting recovery state is not adding an item; it is closing a loop.
    iteration     system kg  residual kg  canopy kg  airbag kg
    0                 3.971       +0.037      1.510      0.979
    1                 3.972       +0.038      1.511      0.979
    2                 3.973       +0.039      1.511      0.979
    3                 3.973       +0.039      1.511      0.979
    converged (4)      3.973       +0.039      1.511      0.979
    FIXED POINT: 3.973 kg of recovery system, against 3.934 kg carried.
    GENUINELY ADDITIONAL MASS: +0.039 kg (+0.07% of MTOW).
    The first-iteration residual is +0.037 kg and the loop
    amplifies it by x1.038 — the gearing is small because only the
    canopy and the airbag move with recovery mass, and together they are
    63% of the system.
    STEP ITEMS CHECKED, NOT ASSUMED: the webbing selection is 'Type III  25 mm tubular'
    forward and 'Type III  25 mm tubular' aft at the design load, and both hold over the
    residual; the cutter and reefing-line count is DERIVED from the
    schedule (3 reefed stages -> 6 cutters), not asserted.
    WHAT MUST BE ADDED TO LAYER 1, AND NOTHING ELSE FROM THIS MODULE:
      +0.039 kg at x 1.120 m. Not 3.971 kg, and not the
      +0.037 kg first-iteration difference either.

  CG RECHECK — recomputed through layer 2's release sequence, not asserted
                                        fwd % MAC  aft % MAC   SM fwd   SM aft
    layer 2 as published                    26.22      37.38    18.55     7.39
    reproduced here                         26.22      37.38    18.55     7.39
    + the convergence residual only         26.26      37.42    18.51     7.35
    + the whole system again (B3b)          30.02      40.87    14.75     3.90
    neutral point 44.8% MAC (imported from layer 2's neutral_point()).
    The residual moves the aft CG limit +0.04% MAC and the aft
    static margin to 7.35% — in the 5-35% band. The CG envelope STILL CLOSES.
    The last row is the double-count the cross-audit calls B3b: adding
    the designed system to a layer 1 that already contains it costs a
    further 3.45 points of MAC and 3.90% static margin, and it is
    arithmetic, not aeroplane.
    MTOW rises 52.22 -> 52.26 kg, wing loading 20.9 -> 20.9 kg/m^2.
    Layer 2's gust factor at Vc moves 4.716 -> 4.714 g on that,
    i.e. the residual makes the governing load case MILDER, not harsher.

====================================================================================
8. AIRBAG AND TOUCHDOWN
====================================================================================
  The descent rate this system ACTUALLY produces, from section 3, not the
  6.0 m/s it was sized to: 5.98 m/s at sea level (7.39 m/s with stores aboard).
  Touchdown vertical speed = descent + 2.0 m/s vertical gust (AFFDL-TR-78-151
  uses 5-7 ft/s for parachute landing) = 7.98 m/s, 1,091 J to absorb.

  STROKE vs LOAD FACTOR — and the flight envelope is the ceiling
      stroke  n at touchdown  ultimate x1.5  vs airframe ult
           m               g              g                 
       0.200           16.25          24.37          EXCEEDS
       0.300           10.83          16.25          EXCEEDS
       0.400            8.12          12.19          EXCEEDS
       0.689            4.72           7.07          EXCEEDS
       0.700            4.64           6.96               OK
    A landing load is a LIMIT load in its own right and carries the same x1.5
    to ultimate as any other. The airframe's ultimate is 7.07 g (layer 2, imported),
    so the touchdown limit factor may not exceed 4.72 g — and THAT, not the
    bag, sets the stroke.
    SELECTED STROKE 689 mm at 4.72 g limit / 7.07 g ultimate.
    Layer 2's table offered 6/10/15 g and 184 mm at 10 g. 10 g limit is 15.0 g
    ultimate against an 7.07 g airframe: 2.12x over. See UPSTREAM FINDING.

  BAG SIZING
    footprint 0.60 x 0.90 m = 0.540 m^2  (fuselage 0.43 m wide; the bag is wider on purpose)
    working pressure dp = n m g / A = 2,931 Pa (2.9 kPa, 29 mbar)
    vent-patch blow-off at 1.15 x working = 3,371 Pa, so the bag
      builds force before it vents and then holds it constant through the stroke
    vent efflux velocity sqrt(2 dp/rho) = 69 m/s
    VENT AREA = A * v_td / (Cd * v_vent) = 1,039 cm^2 = 19% of the
      footprint, as 2 patches of 257 mm diameter. A low-pressure bag needs a large
      vent: the efflux is only 9x the closing speed.
    inflated volume 372 L; ASPIRATED (ambient air drawn through one-way
      flaps as the bag deploys), not stored gas — 0.46 kg of air would need a
      bottle heavier than the bag. Fabric 200 g/m^2 over 3.15 m^2 + 0.35 kg hardware
      = 0.98 kg, carried into the mass table in section 7.

  THE ABORT CASE — recovery with stores still aboard
    descent 7.39 m/s + gust = 9.39 m/s into the SAME
    689 mm stroke -> 6.53 g limit, 9.79 g ultimate against 7.07 g.
    FAILS by +38%. REQUIREMENT: stores are jettisoned before recovery.
    A recovery with stores aboard is an emergency-only case and mandates a
    structural inspection afterwards; it is not a normal landing. Holding
    4.72 g at the abort mass would need 954 mm of stroke, which does not fit
    under a 0.32 m fuselage and does not pack in the bay.

  PROPELLER AND GROUND CLEARANCE — the constraint section 6 handed over
    hang 1.59 deg nose-down (section 6), propeller tip
    218 mm below the belly line with layer 1's largest candidate propeller.
    Bag height still standing at the end of the stroke: 100 mm. The propeller STRIKES.
    REQUIREMENT: a folding or frangible propeller, or 218 mm of residual bag
    height, or the engine stopped with the blades horizontal and a 218 mm
    ground clearance under the spinner. Layer 1 does not down-select the propeller
    diameter, so this is a constraint this module hands BACK to layer 1.

  TIP-OVER — and it cannot be prevented by footprint
    CG 260 mm above the ground at the end of the stroke (residual bag 100 mm
    + belly to centreline 160 mm).
      half-width   tip-over speed
               m              m/s
            0.30             1.64
            0.40             2.06
            0.60             2.78
            1.00             3.89
    To stand up in the 8 m/s stated wind limit the footprint
    half-width would have to be 3.55 m — 12x the bag and 1.4x the WINGSPAN.
    Tip-over is therefore NOT preventable and must be managed:
      1. CANOPY DISCONNECT AT TOUCHDOWN. In 8 m/s the still-inflated canopy
         pulls 597 N horizontally = 1.8x the aircraft's own weight. It does not
         merely tip the aircraft, it DRAGS it. Disconnect is a primary
         function, not a convenience: a pyrotechnic riser cutter fired on
         weight-on-bag, with a manual backup on the ground link.
      2. The aircraft is EXPECTED to roll onto a wingtip above 1.6 m/s.
         Wingtip and fin-tip skids, and the masts stowed, are the mitigations.
      3. Land into wind. The canopy has no glide and no steering, so this is
         a launch-site and release-point planning item, not a control input.

====================================================================================
9. DEPLOYMENT SEQUENCE, TIMER/SENSOR LOGIC, AND FMEA
====================================================================================
  Timeline anchored at t=0 = flight-termination command, entered at the worst
  credible condition: V_D 36.67 m/s in a 30 deg dive from the minimum
  safe recovery altitude 114 m AGL.

        t s  h AGL m   V m/s  event                                 trigger
       0.00    113.7   36.67  termination command; ignition cut     FTS / lost-link / op
       0.30    107.7   36.67  mortar fires (dual initiator)         sequencer +300 ms
       0.77     98.1   36.67  line stretch; cutter lanyards pull    lanyard, 467 ms strip
       1.26     88.5   32.42  stage 1 (reefed) inflated             fill 0.49 s
       1.77     79.4   24.29  reefing cutter set 1 fires            pyro 1.0 s, 2 parallel
       2.14     73.2   19.61  stage 2 (reefed) inflated             fill 0.38 s
       2.77     64.8   14.38  reefing cutter set 2 fires            pyro 1.0 s, 2 parallel
       3.99     50.9    9.19  stage 3 (reefed) inflated             fill 1.22 s
       3.77     53.0   10.31  reefing cutter set 3 fires            pyro 1.0 s, 2 parallel
       5.20     41.7    6.09  stage 4 (full open) inflated          fill 1.44 s
       6.62     33.6    5.86  steady descent established            -
      10.80      8.6    5.98  airbag armed and inflating            radar alt 9 m, baro bkp
      11.40      5.0    5.98  airbag at pressure                    600 ms aspirated
      12.24      0.0    7.98  TOUCHDOWN, stroke begins              689 mm @ 4.72 g
      12.41      0.0    0.00  canopy disconnect                     weight-on-bag switch

  LOGIC
    * The reefing cutters are PYROTECHNIC TIMERS armed by a lanyard at line
      stretch. They are not commanded, not sensed and not resettable, which
      is why section 3 had to size one schedule that covers the whole
      envelope rather than a schedule for the nominal case.
    * If attitude and speed ARE controllable, the autopilot should decelerate
      below VCmax before firing: section 5 shows that takes the stage-1 load
      from 1,376 N to 1,115 N. The sequence does not REQUIRE it; it is free margin.
    * The airbag is armed on radar altitude, not on the sequence clock,
      because the sequence clock does not know where the ground is.
    * Canopy disconnect is on weight-on-bag, not on a timer: a timer that
      fires early puts the aircraft on the ground with no canopy.

  FMEA
    failure mode                             single  redundant  effect / mitigation
    mortar squib no-fire                    1.0e-03    1.0e-06
      effect: no deployment; aircraft impacts
      mitigation: two initiators in one gas generator, independently fired
    PREMATURE disreef to full open at V_D   2.0e-03    4.0e-06
      effect: 15.0 kN on the bridle, 9.5x limit — structural failure
      mitigation: cutters are lanyard-armed at line stretch only, and the reefing line is
      rated to the full-open load so a cut is the ONLY release
    deployment-bag hang-up in the bay       2.0e-03    2.0e-03
      effect: partial or no inflation
      mitigation: sabot and a smooth-bore tube; a drop test is the only real evidence
    canopy through the tail                 2.0e-03    0.0e+00
      effect: total loss
      mitigation: vertical mortar with 32 m/s muzzle velocity; computed clearance in section
      4 is large, so this is a GEOMETRY-eliminated mode, not a mitigated one
    airbag vent-patch fails closed          2.0e-03    4.0e-06
      effect: bag rebounds; a second, harder impact
      mitigation: two independent vent patches, each sized for the full flow
    airbag fails to inflate                 2.0e-03    4.0e-06
      effect: 8.0 m/s onto the bare belly
      mitigation: dual aspirator paths; the airframe survives the canopy alone only as a
      repairable write-off
    canopy disconnect fails                 1.0e-03    1.0e-06
      effect: 597 N drag at the wind limit; the aircraft is dragged
      mitigation: two cutters on the riser, plus a manual ground link
    reefing cutter no-fire, stage 1         1.0e-03    1.0e-06
      effect: canopy stays reefed; descent at that stage's terminal rate
      mitigation: 2 cutters per reefing line, either one releases it
    reefing cutter no-fire, stage 2         1.0e-03    1.0e-06
      effect: canopy stays reefed; descent at that stage's terminal rate
      mitigation: 2 cutters per reefing line, either one releases it
    reefing cutter no-fire, stage 3         1.0e-03    1.0e-06
      effect: canopy stays reefed; descent at that stage's terminal rate
      mitigation: 2 cutters per reefing line, either one releases it

  RELIABILITY
    10 series failure modes.
    single-string:  R = 0.98510  (14.90 losses per 1,000 recoveries)
    with the redundancy above: R = 0.997983  (2.017 per 1,000)
    target R >= 0.999: single-string FAILS, redundant FAILS.
    Dual initiators and dual cutters are not optional — single-string misses
    the target by 14.9x — but they are ALSO NOT ENOUGH. Every pyrotechnic
    mode is driven to ~1e-06 by redundancy and the residual is dominated by the ONE
    mode redundancy cannot touch: bag hang-up at 2e-03, a single mechanical
    event with no parallel path. To reach R 0.999 the hang-up rate must be
    <= 9.8e-04, 2x better than assumed.
    AND THAT NUMBER CANNOT BE DROP-TESTED. By the rule of three, demonstrating
    p <= 9.8e-04 at 95% confidence needs 3,052 consecutive successful deployments.
    An affordable 20-drop programme demonstrates only p <= 0.15. The reliability
    target is therefore NOT demonstrable by test at this budget and must be
    argued from a qualified heritage bag and mortar, with the 20 drops as a
    WORKMANSHIP check on this installation — not as evidence of the rate.
    Stating it any other way would be the same error this package exists to
    avoid: a number presented as demonstrated when it is assumed.
    ACCEPTANCE: 20 consecutive successful deployments across the speed
    envelope with no hang-up, on the installed system, before first use.

====================================================================================
UPSTREAM FINDING — defects in layer 2 that this module had to work around
====================================================================================
  Per the contributor spec, layer 2 is NOT edited. Each item below names the
  file, the line and the corrected number.

  1. fischer26m_sd.py:823-824  (recovery_report())
     DEFECT: V_ok is computed from the RECOVERY mass (M_EMPTY+0.60) and then compared with
     vn_diagram()['vs1'], which is the 1 g stall at MTOW.
     CORRECTED: the stall at 34.22 kg is 13.53 m/s, not 16.72 m/s. With the right stall
     speed layer 2's own ULTIMATE-convention result (11.89 m/s) is STILL BELOW that stall,
     by 12%. So the defect is real and layer 2's CONCLUSION survives it: redone at the right
     mass there is still no flyable full-open deployment speed, on the ULTIMATE convention
     or on the LIMIT one (9.71 m/s, 28% below). THIS ENTRY USED TO SAY THE CONCLUSION DID
     NOT FOLLOW; it did follow, once the derived cruise speed lowered the gust factor to
     4.72 g and the converged system raised the recovery mass. Layer 2 was right for the
     wrong reason, and this file was wrong to say otherwise.

  2. fischer26m_sd.py:819-820  (recovery_report())
     DEFECT: the opening shock is checked against n_ult = N_LIMIT_POS*SF_ULT, i.e. the
     structure is allowed to reach ULTIMATE on a load event with no factor left.
     CORRECTED: an opening shock is a limit load. The allowable is 4.72 g = 1,583 N at the
     recovery mass, 1.5x more conservative than layer 2's 7.07 g. Everything in this file
     uses the limit convention.

  3. fischer26m_sd.py:793  (recovery_report())
     DEFECT: canopy diameter is derived at C_d 0.85 for a 'round canopy'.
     CORRECTED: Knacke PRSDM table 5-1 gives C_D0 = 0.75-0.80 for a solid flat circular
     canopy, referenced to S_0. 0.85 is outside the band, so layer 2's 4.77 m canopy is +6%
     too small: at C_D0 0.75 the same drag area needs 5.08 m.

  4. fischer26m_sd.py:510  (joint_report())
     DEFECT: laminate bearing is judged against '~350 MPa typical'.
     CORRECTED: that is a PREPREG figure in a file whose own material block
     (fischer26m_sd.py:97-117) establishes wet layup at 340 MPa compression, ~0.57x prepreg.
     Bearing is fibre-alignment and void sensitive in the same way. 250 MPa is used here,
     and the wing-root joint's bearing margin should be re-run against it.

  5. fischer26m_sd.py:799-803  (recovery_report())
     DEFECT: the airbag table offers 6, 10 and 15 g without noting what they mean
     structurally.
     CORRECTED: 10 g and 15 g LIMIT are 15.0 g and 22.5 g ultimate against the airframe's
     own 7.07 g. Only the 6 g row is usable, and section 8 shows the stroke that row implies
     is 689 mm once a landing gust is allowed for, not the 184 mm layer 2 prints for its 10
     g row.

  6. fischer26m_pd.py:MASS_ITEMS  ('recovery (chute+airbag)')
     DEFECT: CLOSED. This entry used to read: one 2.05 kg allocation covers canopy, mortar,
     bag, bridle, fittings, airbag, inflator and sequencer. Layer 1 now carries this
     module's own thirteen items, split into M_REC_AFT, M_REC_BAG and M_REC_FWD at three
     separate arms.
     CORRECTED: nothing further is due from this section except the convergence residual
     section 7 computes; adding the designed system again is the double-count the
     cross-audit calls B3b, and section 7 prices it.

====================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
====================================================================================
  * reefing design factor 1.15 on the opening-load sizing target
      a CHOICE, and the file states what it buys and what it costs. It is set to cover the
      +-10% honest reading of Knacke's C_x = 1.2 for a cross canopy; it does NOT cover the
      reefed drag-area law or the fill-time model below, which is why the drop test stays a
      requirement. Without it the sizing equation solves for equality with the allowable and
      the reserve factor is 1.000 at any mass, which is what the re-baseline exposed. The
      mass it was exposed at is not quoted here because it has moved twice since; the live
      number is the 1,583 N allowable and the 1,376 N sizing target section 3 prints
  * cross-canopy C_D0 0.75 referenced to cloth area
      inside Knacke PRSDM table 5-1's published 0.60-0.85 band for a cross parachute, but
      the band is wide because C_D0 depends on the arm ratio and on the line length; a drop
      test on the built canopy is the only real source
  * canopy fill constant n = 11.7 with t_f = n*D/V
      Knacke table 5-6 value for a cross parachute. Knacke also publishes t_f = n*D_0/V^0.85
      in ft units, which gives roughly twice the fill time for this canopy. NOTHING in this
      file is SIZED on the fill time for exactly that reason — see section 5's sensitivity
      sweep
  * drag-area growth exponent n = 2 during inflation
      Knacke's approximation for SOLID-cloth canopies (n = 1 for slotted). The cross is
      solid cloth. It sets the shape of the force trace, not its peak
  * reefed drag-area ratio = (D_R/D_0)^2
      projected-area scaling. Knacke figure 5-72 gives measured curves for SOLID FLAT
      CIRCULAR canopies only; no published curve exists for a cross. This is the largest
      single geometric assumption in the file and a drop-test item
  * pack extraction force 100 N (2 active stows at 30 N + 40 N bag friction)
      component estimates. A pull test on the actual pack is a bench test, not a drop test,
      and should be done before the mortar is charged
  * mortar gas-generator efficiency 0.55
      ASSUMED. Sets the propellant charge, not the muzzle velocity, which is fixed by the
      energy the pack extraction needs
  * bag drag area 0.030 m^2 during the tail-clearance transit
      a packed bag of this volume presented broadside. The clearance margin is large enough
      that a 3x error does not change the conclusion
  * airbag fabric 200 g/m^2, hardware 0.35 kg, aspirated fill in 0.60 s
      component estimates at PDR fidelity. The fill time drives the arming altitude directly
      and should be measured on the built bag
  * residual bag height 100 mm at the end of the stroke
      ASSUMED. It sets both the propeller-strike check and the tip-over speed, and both are
      sensitive to it
  * mechanical/textile per-event failure probability 2e-3
      an order-of-magnitude field figure, NOT qualification data. The FMEA's residual risk
      is dominated by it, which is why the acceptance criterion is a drop-test count rather
      than a computed reliability
  * vertical gust 2.0 m/s and wind limit 8.0 m/s at touchdown
      the gust is inside AFFDL-TR-78-151's 5-7 ft/s band for parachute landing; the wind
      limit is an operational choice and belongs in the flight manual
  * component masses for mortar, swivel, cutters, sequencer
      layout estimates, not weighed parts — the same fidelity as layer 1's mass items

====================================================================================
WHAT THIS MODULE DOES NOT CLOSE
====================================================================================
  - a drop-test programme — fill time, reefed drag area, extraction force and bag hang-up
  are all test items, and three of them are assumptions above
  - the canopy's reefed drag-area curve, which has no published source for a cross parachute
  — it is the residual on D3-3, which this module otherwise ACCEPTS and has designed
  (section 3)
  - propellant selection, charge mass and the mortar's pressure-time curve
  - the airbag's fabric pattern, seam layout and aspirator valve design
  - the +0.039 kg convergence residual. It does NOT break the CG: the aft static margin
  lands at 7.35% against layer 2's 5% gate, so R-REC-CG-1 in section 7 does not fire. This
  bullet used to report a residual an order of magnitude larger taking the margin BELOW the
  gate; layer 1 has since adopted the converged sub-items and only the next turn of the loop
  is left. What is NOT closed is the loop itself — it has taken one turn, not been run to
  convergence against a layer 1 that moves with it
  - layers 1 and 2 re-run with this module's convergence residual
  - the propeller down-selection layer 1 leaves open, which section 8 now constrains
  - wet-laid bearing allowables from coupons, in place of the 250 MPa used here

====================================================================================
SELF-CHECK: 12 consistency groups passed
====================================================================================
```

</details>

*Related:* [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
