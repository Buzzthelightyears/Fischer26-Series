<a id="fischer26m-mass"></a>
<!-- page: /chapters/fischer26m-mass-closure.html | slug: fischer26m-mass-closure -->

```yaml
id: "F.M-MASS"
title: Fischer 26-M — Weight, Balance and Design Closure
cluster: FISCHER26
source: /chapters/fischer26m-mass-closure.html
depends_on: ["F.M-PD", "F.M-SD", "F.M-LOFT", "F.M-CAV", "F.M-AE", "F.M-IN", "F.M-DYN", "F.M-SYS", "F.M-REC", "F.M-PR", "F.M-LAM", "F.M", "F.1"]
related: ["F.M-MFG", "F.BM", "F.B", "F.9"]
influences: ["F.M-PD", "F.M-SD", "F.BM"]
status: reference
trl: 2
```

## Fischer 26-M — Weight, Balance and Design Closure

*Source page:* `/chapters/fischer26m-mass-closure.html`

*Ref:* FSG-A // FISCHER 26 ISR/EW // F.M-MASS

*Summary:* One consolidated group weight statement built by importing every mass the eleven other modules computed and reconciling it, part by part, against what layer 1 has since **adopted** from this same package — the defect this revision fixes is a feedback loop, not an arithmetic slip. The CG envelope and static margin are recomputed through layer 2's own release sequence at those masses and at both ends of the published neutral-point band; the performance chain is re-run at layer 1's derived cruise speed; the loaded drag polar and the `prop`/`sys` mission radius are settled; and a closure loop asks whether layer 2's spar, its V-n envelope and its catapult interface are still valid at the mass that results. Computed by `fischer26m_mass.py`; this page is generated from it.

> **KEY TAKEAWAY:** **The aeroplane closes, and the reason this page had to be rewritten is a feedback loop that closed while nobody was looking.** Layer 1 has ADOPTED this closure package — `lam`'s ply-built structure, `dyn`'s servos at the wing station, `flutter`'s balance lead on a 100 mm horn, `rec`'s converged recovery system, the alternator upgrade this module invented, and a 35 mm aft wing station — all folded into the fourteen row *names* every downstream module reads. This module went on reading those rows as though they were still layer 1's original allowances and carried the same items **again** beside them: 1.026 kg counted twice, 0.580 kg of it at x = 2.30 m rather than at the 1.06 m layer 1's own adoption had already moved it to, against a 0.150 kg wiring allowance subtracted twice the other way. Net **+0.876 kg of MTOW and +3.07% of MAC on the aft CG limit**, and the balance verdict, the mission radius, the launch energy and the not-to-exceed table were all computed on it. Corrected, MTOW is **52.182 kg** — layer 1's own 52.224 kg revised by -0.042 kg — the **CG envelope closes** on layer 2's neutral point (6.71% aft static margin against a 5% gate) and misses by 0.41 points on `cav`'s, the **catapult is met** (10,489 J against layer 1's 10,506 J), the **spar holds**, and the **loaded drag polar is settled in layer 1's favour**. The fix is not the subtraction. It is §1a: this module no longer *assumes* what layer 1 contains, it **decomposes** layer 1's rows into the parts layer 3 owns and the residual layer 1 still owns, carries each exactly once, and `selfcheck()` fails loudly if the composed statement with every layer-3 revision zeroed stops reproducing `pd.MTOW`, `sd.CG_FWD` and `sd.CG_AFT` exactly.

### 1. The group weight statement — every mass from the module that computed it

Datum is the nose tip, x positive aft. MAC leading edge at x = 0.755 m, MAC 0.514 m. The structural masses are sourced **lam+flutter**. The `basis` column is the point of the table: it says whether a line is a module's bottom-up calculation, a manufacturer's figure, a layer-1 layout estimate nothing has yet replaced, or an allocation with no design behind it at all.

**Structure**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
| wing (box, skins, ribs, ailerons) | 6.890 | 0.971 | 6.690 | `lam+flutter` | CALCULATED |
| fuselage shell, frames, keel, firewall | 6.533 | 0.950 | 6.206 | `lam` | CALCULATED |
| empennage + tail boom | 2.601 | 2.349 | 6.109 | `lam+flutter` | CALCULATED |
| **STRUCTURE — group total** | **16.024** | **1.186** | **19.005** | | |

**Propulsion**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
| engine, dry, with ignition | 3.000 | 0.300 | 0.900 | `pd` | CITED |
| propeller + spinner | 0.450 | 0.120 | 0.054 | `pd/prop` | ESTIMATED |
| mount plate | 0.235 | 0.430 | 0.101 | `install` | CALCULATED |
| isolators (4) | 0.059 | 0.420 | 0.025 | `install` | CALCULATED |
| snubber blocks (4) | 0.065 | 0.420 | 0.027 | `install` | CALCULATED |
| firewall bolts + bushings | 0.064 | 0.440 | 0.028 | `install` | CALCULATED |
| exhaust, engine-mounted | 0.407 | 0.380 | 0.155 | `install` | CALCULATED |
| exhaust heat shield | 0.166 | 0.400 | 0.066 | `install` | CALCULATED |
| cowl, plenum, ducting | 0.527 | 0.270 | 0.142 | `install` | CALCULATED |
| fuel bladder cells | 0.228 | 0.800 | 0.182 | `install` | CALCULATED |
| header tank + check valve | 0.170 | 0.500 | 0.085 | `install` | CALCULATED |
| lift pump | 0.180 | 0.550 | 0.099 | `install` | CALCULATED |
| filter | 0.090 | 0.580 | 0.052 | `install` | CALCULATED |
| valves, vent, drain | 0.120 | 0.750 | 0.090 | `install` | CALCULATED |
| lines and fittings | 0.051 | 0.620 | 0.031 | `install` | CALCULATED |
| **PROPULSION — group total** | **5.812** | **0.351** | **2.039** | | |

**Systems**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
| elevator servo, installed | 0.222 | 1.063 | 0.236 | `dyn` | CALCULATED |
| rudder servo, installed | 0.359 | 1.063 | 0.382 | `dyn` | CALCULATED |
| aileron servos, installed | 0.218 | 1.063 | 0.232 | `dyn` | CALCULATED |
| aileron mass balance (2) | 0.227 | 1.041 | 0.237 | `flutter` | CALCULATED |
| elevator mass balance (1) | 0.116 | 2.404 | 0.280 | `flutter` | CALCULATED |
| rudder mass balance (1) | 0.249 | 2.495 | 0.621 | `flutter` | CALCULATED |
| avionics, autopilot, air data (less wiring) | 0.800 | 0.550 | 0.440 | `pd/sys` | ESTIMATED |
| electrical harness | 0.541 | 0.833 | 0.450 | `sys` | CALCULATED |
| battery pack + PMU, regulators | 1.127 | 0.575 | 0.648 | `sys` | CALCULATED |
| alternator upgrade over layer 1's 250 W | 0.446 | 0.300 | 0.134 | `mass` | ALLOCATED |
| comms + RF mast cluster | 1.220 | 0.570 | 0.695 | `pd/loft` | ESTIMATED |
| **SYSTEMS — group total** | **5.525** | **0.788** | **4.354** | | |

**Recovery**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
| main canopy + suspension lines | 1.510 | 1.247 | 1.882 | `rec` | CALCULATED |
| deployment bag | 0.120 | 1.247 | 0.150 | `rec` | CALCULATED |
| pilot chute + bridle | 0.100 | 1.247 | 0.125 | `rec` | CALCULATED |
| reefing rings and lines (3 stages) | 0.060 | 1.247 | 0.075 | `rec` | CALCULATED |
| reefing cutters (6, dual per stage) | 0.180 | 1.247 | 0.224 | `rec` | CALCULATED |
| riser + bridle legs (webbing) | 0.097 | 1.247 | 0.121 | `rec` | CALCULATED |
| swivel | 0.100 | 1.247 | 0.125 | `rec` | CALCULATED |
| mortar tube, breech, sabot | 0.380 | 1.247 | 0.474 | `rec` | CALCULATED |
| gas generator + initiator | 0.170 | 1.247 | 0.212 | `rec` | CALCULATED |
| forward pickup lug + pad + bolts | 0.071 | 0.947 | 0.067 | `rec` | CALCULATED |
| aft pickup lug + pad + bolts | 0.054 | 1.247 | 0.067 | `rec` | CALCULATED |
| airbag, inflator, valve | 0.979 | 1.011 | 0.990 | `rec` | CALCULATED |
| altimeter, sequencer, squib drivers | 0.150 | 1.247 | 0.187 | `rec` | CALCULATED |
| **RECOVERY — group total** | **3.971** | **1.183** | **4.698** | | |

**Launch interface, payload provisions and useful load**

| Item | kg | arm m | kg·m | src | basis |
|---|---|---|---|---|---|
| shoe, hardpoint, holdback fitting | 0.450 | 0.789 | 0.355 | `pd` | ESTIMATED |
| **LAUNCH INTERFACE — group total** | **0.450** | **0.789** | **0.355** | | |
| release gear, 4 bays (latches, ejectors) | 1.800 | 0.869 | 1.563 | `pd/cav` | ESTIMATED |
| **PAYLOAD PROVISIONS — group total** | **1.800** | **0.869** | **1.563** | | |
| fuel, mission | 4.600 | 0.800 | 3.680 | `pd/install` | ALLOCATED |
| store 1 (3.5 kg) | 3.500 | 0.629 | 2.200 | `pd/cav` | CITED |
| store 2 (3.5 kg) | 3.500 | 0.629 | 2.200 | `pd/cav` | CITED |
| store 3 (3.5 kg) | 3.500 | 1.049 | 3.670 | `pd/cav` | CITED |
| store 4 (3.5 kg) | 3.500 | 1.049 | 3.670 | `pd/cav` | CITED |
| **USEFUL LOAD — group total** | **18.600** | **0.829** | **15.419** | | |

| | Value |
|---|---|
| Empty mass, no fuel, no stores | **33.58 kg** at 0.953 m, CG 38.6% MAC |
| Operating empty, + reserve fuel | 34.18 kg |
| **MTOW, mid load-out, 4 × 3.5 kg** | **52.18 kg** |
| Wing loading | 20.87 kg/m² |

**Growth against layer 1.** Useful load is unchanged at 18.60 kg, so every kilogramme of it is empty mass:

| | layer 1 | this file | delta |
|---|---|---|---|
| Empty mass | 33.62 kg | 33.58 kg | **-0.042 kg, -0.1%** |
| MTOW | 52.22 kg | 52.18 kg | **-0.042 kg, -0.1%** |
| Wing loading | 20.89 kg/m² | 20.87 kg/m² | -0.1% |
| Empty fraction of MTOW | 64.4% | 64.4% | |

### 1a. The adoption ledger — what layer 1 already holds

This is the section the rest of the page depends on, and the one that did not exist when this module was written. Layer 1's 14 rows decompose into **22 parts**, 8 of them layer-3 items layer 1 has folded into a row of its own (marked **A**) and 14 of them layer 1's own remaining content. Every part is built from a `pd` symbol, so the decomposition moves when layer 1 moves; where a row is a rollup, the parts layer 3 owns are subtracted **by mass and by moment** and the remainder is derived rather than retyped. Each line of the statement above supersedes exactly one part, so the "revision" column is the only mass this module adds to layer 1:

| Part | A | layer 1 kg | arm m | this file kg | arm m | revision | lines | layer-1 row |
|---|---|---|---|---|---|---|---|---|
| fuselage shell |  | 6.654 | 0.950 | 6.533 | 0.950 | **-0.121** | 1 | `fuselage structure` |
| empennage + boom |  | 2.532 | 2.349 | 2.601 | 2.349 | **+0.069** | 1 | `tail surfaces + booms` |
| recovery (chute+airbag) |  | 3.934 | 1.183 | 3.971 | 1.183 | **+0.037** | 13 | `recovery (chute+airbag)` |
| alternator upgrade | **A** | 0.463 | 0.300 | 0.446 | 0.300 | **-0.017** | 1 | `engine + ignition` |
| aileron servos | **A** | 0.222 | 1.063 | 0.218 | 1.063 | **-0.004** | 1 | `wing structure` |
| engine installation |  | 1.527 | 0.357 | 1.523 | 0.358 | **-0.004** | 7 | `engine installation` |
| elevator servo | **A** | 0.224 | 1.063 | 0.222 | 1.063 | **-0.002** | 1 | `fuselage structure` |
| harness | **A** | 0.540 | 0.833 | 0.541 | 0.833 | **+0.001** | 1 | `power system` |
| wing box |  | 6.890 | 0.971 | 6.890 | 0.971 | **+0.000** | 1 | `wing structure` |
| fuel system (dry) |  | 0.839 | 0.644 | 0.839 | 0.644 | **-0.000** | 6 | `fuel system (dry)` |
| battery + PMU |  | 1.127 | 0.575 | 1.127 | 0.575 | **+0.000** | 1 | `power system` |
| rudder balance | **A** | 0.249 | 2.495 | 0.249 | 2.495 | **-0.000** | 1 | `tail surfaces + booms` |
| aileron balance | **A** | 0.227 | 1.041 | 0.227 | 1.041 | **-0.000** | 1 | `wing structure` |
| elevator balance | **A** | 0.116 | 2.404 | 0.116 | 2.404 | **+0.000** | 1 | `tail surfaces + booms` |
| rudder servo | **A** | 0.359 | 1.063 | 0.359 | 1.063 | **+0.000** | 1 | `fuselage structure` |
| engine dry |  | 3.000 | 0.300 | 3.000 | 0.300 | **+0.000** | 1 | `engine + ignition` |
| propeller + spinner |  | 0.450 | 0.120 | 0.450 | 0.120 | **+0.000** | 1 | `propeller + spinner` |
| fuel (mission) |  | 4.600 | 0.800 | 4.600 | 0.800 | **+0.000** | 1 | `fuel (mission)` |
| avionics + autopilot |  | 0.800 | 0.550 | 0.800 | 0.550 | **+0.000** | 1 | `avionics + autopilot` |
| comms + RF mast cluster |  | 1.220 | 0.570 | 1.220 | 0.570 | **+0.000** | 1 | `comms + RF mast cluster` |
| release gear (4 bays) |  | 1.800 | 0.869 | 1.800 | 0.869 | **+0.000** | 1 | `release gear (4 bays)` |
| catapult shoe + fittings |  | 0.450 | 0.789 | 0.450 | 0.789 | **+0.000** | 1 | `catapult shoe + fittings` |
| **— total** | | **38.224** | | **38.182** | | **-0.042** | | |

**Where the revision is,** by the module that owns it. This is *not* the eight-module growth stack this page used to print: layer 1 has adopted that growth and it is inside `M_EMPTY_L1`. What is left is the residual between each module's **live** calculation and the figure layer 1 restated from it, two orders of magnitude smaller and far more interesting:

| Module | delta kg | % of layer-1 MTOW | What it is |
|---|---|---|---|
| `lam/flutter` | +0.069 | +0.13% | flutter's HT+VT boxes + lam's boom, live vs restated |
| `rec` | +0.037 | +0.07% | converged canopy, mortar, bridle, airbag |
| `sys` | +0.001 | +0.00% | battery pack, PMU, regulators |
| `lam` | +0.000 | +0.00% | ply-built wing box, live vs layer 1's restated figure |
| `flutter/cs` | -0.000 | -0.00% | balance lead on layer 1's adopted horn arm |
| `install` | -0.004 | -0.01% | designed mount, cowl, exhaust, shield |
| `dyn` | -0.007 | -0.01% | sized servos + linkage, live vs restated |
| `mass` | -0.017 | -0.03% | this file's line; sys's requirement has moved |
| `lam/pd` | -0.121 | -0.23% | lam's 13-item fuselage vs layer 1's restatement |
| **TOTAL** | **-0.042** | **-0.08%** | |

**The two double-counts.** The first is *within* layer 3 and is avoided: `flutter`'s bottom-up wing carries 170 g of aileron servo inside the wing box while `dyn` sizes the same servos properly, and adding the two statements as published would count them twice. It does not arise because `lam` is present and its ply-built wing — 6.89 kg — contains no servo at all, so the servos are carried once, under systems, at `dyn`'s sized 0.798 kg.

The second is *between* layers, and this module committed it. Layer 1's `fuselage structure` row now contains the elevator and rudder servos at the wing station and its `engine + ignition` row contains the alternator upgrade — both stated in the rows' own notes — and this module carried them again: **1.026 kg twice**, 0.580 kg of it at the empennage station layer 1's adoption had already vacated, plus 0.150 kg lost the other way to a wiring allowance subtracted twice. It is the cross-audit's finding B3 arriving from the opposite side: five modules once each added mass to an un-revised baseline, and now one module adds mass to a baseline that has been revised. Subtracting the kilogramme would fix the instance and leave the class alive.

> **THE GUARD.** `selfcheck()` asserts that all 14 layer-1 rows are claimed by exactly one part list; that every decomposed row's parts sum back to its mass *and* its moment-weighted arm; that every derived residual equals the `pd` constant that names it; that every part is carried by at least one line of this statement; and that the composed statement **with every layer-3 revision set to zero** reproduces `pd.MTOW` = 52.224 kg and `sd.CG_FWD` / `sd.CG_AFT` to machine precision. The next upstream adoption that changes what a row contains stops this file rather than being published as growth.

**Basis mix — how much of the empty mass has a design behind it:**

| Basis | kg | % of empty mass |
|---|---|---|
| CALCULATED | 25.416 | 75.7% |
| CITED | 3.000 | 8.9% |
| ESTIMATED | 4.720 | 14.1% |
| ALLOCATED | 0.446 | 1.3% |

**5.17 kg of the empty mass — 15% — is still a layout estimate or a bare allocation, and none of it is structure.** That is the change: `lam` now closes a 13-item fuselage as well as the wing and the empennage, so all three structural rows are built-up laminate and each comes back within a few per cent of the figure layer 1 restated from it (wing 1.00×, fuselage 0.98×, empennage 1.03×). What is left un-designed is the RF mast cluster, the avionics box, the release gear, the catapult shoe, the propeller and the alternator this module allocated — and none of those is where a light aeroplane usually dies.

### 2. The CG envelope — this is what breaks

Neutral point **44.8% MAC**, imported from `sd.neutral_point()`: no lifting surface has moved, so it is unchanged. Release order is layer 1's adopted aft-pair-first sequence. Layer 2's own verdict band on the static margin is 5% to 35% of MAC.

**Calibration first.** Feeding layer 1's own mass items through this file's machinery must reproduce layer 2's published envelope, and it does — to machine precision, which `selfcheck()` asserts rather than assumes:

| State | kg | CG %MAC |
|---|---|---|
| launch, full fuel, 4 stores | 52.22 | 29.52% |
| cruise, half fuel, 4 stores | 49.92 | 30.48% |
| aft pair released | 42.72 | 26.22% |
| all four released | 35.62 | 36.26% |
| recovery, reserve fuel only | 34.22 | 37.38% |
| **envelope** | | **26.22% to 37.38%** |

Layer 2 publishes CG_FWD 26.22% / CG_AFT 37.38%; the residual is 0.0e+00.

**Now the same machinery with every layer-3 mass at the station layer 1 has adopted for it:**

| State | kg | x_cg m | CG %MAC | Static margin | |
|---|---|---|---|---|---|
| launch, full fuel, 4 stores | 52.18 | 0.909 | 29.96% | +14.81% | OK |
| cruise, half fuel, 4 stores | 49.88 | 0.914 | 30.94% | +13.83% | OK |
| aft pair released | 42.68 | 0.893 | 26.75% | +18.02% | OK |
| all four released | 35.58 | 0.945 | 36.91% | +7.87% | OK |
| recovery, reserve fuel only | 34.18 | 0.951 | 38.06% | +6.71% | OK |
| **envelope** | | | **26.75% to 38.06%** | **18.02% to 6.71%** | |

The forward limit moves +0.53% of MAC and the aft limit +0.68%.

**The neutral point is a band, and layer 1 sized the wing shift on its bad end.** Layer 2 publishes the handbook downwash gradient; `cav` solves the same gradient on a vortex lattice and puts the neutral point 2.13% of MAC further forward. Layer 1 sizes its adopted 35 mm shift against `cav`'s end **on purpose**, calling the band "a live disagreement, not a margin", and rounds 33.1 mm up to 35 mm of layout to buy margin. A verdict quoted on the optimistic end would not be comparable with that, so both are given:

| Downwash gradient | dε/dα | Neutral point | SM fwd | SM aft | |
|---|---|---|---|---|---|
| Layer 2, handbook form | 0.3050 | 44.77% | 18.02% | **6.71%** | OK |
| `cav`, vortex lattice | 0.3797 | 42.65% | 15.89% | **4.59%** | BELOW GATE |

> **THE ENVELOPE CLOSES ON LAYER 2'S NEUTRAL POINT AND MISSES ON `cav`'s.** 6.71% of MAC against the 5% gate on the handbook gradient, 4.59% on the vortex-lattice one — 0.41 points short. The rounding layer 1 built in was 1.9 mm and this statement spends it: the revision in §1a is only -0.042 kg of *mass* but it moves the aft CG limit +0.68% of MAC, because what it revises — the empennage boxes and the converged recovery system — sits behind the CG. Closing `cav`'s end again costs a further **2.9 mm** of wing station or **86 g** of nose ballast. It is written up as a requirement on layer 1 (R-MASS-CG) and is **not** taken by changing anything in this module.

**Why the revisions do not add.** Each module's revision, taken alone against layer 1's aft limit of 37.38%:

| Module | CG fwd | CG aft | Δ(aft) | What moves |
|---|---|---|---|---|
| `dyn` | 26.21% | 37.38% | -0.00% | sized servo + linkage, live vs restated |
| `flutter/cs` | 26.22% | 37.38% | -0.00% | balance lead on layer 1's adopted horn arm |
| `install` | 26.23% | 37.40% | +0.02% | designed mount, cowl, exhaust, shield |
| `lam` | 26.22% | 37.38% | +0.00% | ply-built wing box, live vs layer 1's restated figure |
| `lam/flutter` | 26.68% | 37.93% | +0.55% | flutter's HT+VT boxes + lam's boom, live vs restated |
| `lam/pd` | 26.19% | 37.38% | -0.00% | lam's 13-item fuselage vs layer 1's restatement |
| `mass` | 26.27% | 37.45% | +0.06% | this file's line; sys's requirement has moved |
| `rec` | 26.27% | 37.43% | +0.05% | converged canopy, mortar, bridle, airbag |
| `sys` | 26.22% | 37.38% | -0.00% | computed loom, by gauge and run length |
| **sum of the eight, taken one at a time** | | | **+0.68%** | |
| **ACTUAL combined** | | | **+0.68%** | |

They differ by 0.00% of MAC because CG is a mass-weighted mean, not a sum: each module's revision is divided by a denominator the others have already moved. The differences are small *now* only because layer 1 has adopted the package; before it did, this same table showed five modules each concluding on its own that the envelope still closed while the composed statement was statically unstable. The only way to get it right is to build one statement, take the moment once, and decompose what the upstream statement already holds before adding to it.

#### 2b. The closure package — adopted upstream, priced here by reverting it

This module sized four fixes for a CG envelope that did not close and published F1 + F2 + a wing-station shift as the least-disturbance package. **Layer 1 has adopted all three.** `pd.X_SERVO_WING` carries the elevator and rudder servos at the wing carry-through frame, `pd.BALANCE_HORN_ARM` is 100 mm, and `pd.WING_X_SHIFT` is 35 mm aft. They are therefore *in* the statement above, and the only honest way to say what each is worth is to take it out again and look. Every row below is a reversion, not a proposal; the residual-shift column is the **further** aft wing station that reversion would need on top of the 35 mm already taken, sized on `cav`'s downwash gradient:

| Configuration | MTOW kg | CG aft | SM aft | Residual shift |
|---|---|---|---|---|
| **F0 — the statement as it stands, all three adopted** | **52.18** | **38.06%** | **+6.71%** | **2.9 mm** |
| F1 reverted — servos back at `dyn`'s empennage station | 52.18 | 42.14% | +2.63% | 31.8 mm |
| F2 reverted — balance horns back to 50 mm | 52.77 | 41.60% | +3.17% | 28.2 mm |
| F1 and F2 both reverted | 52.77 | 45.62% | -0.84% | 56.7 mm |
| F3 — never adopted: recovery pack forward to the spar frame | 52.18 | 31.31% | +13.46% | 0.0 mm |
| F4 — nose ballast at x 0.10 m instead of more wing shift | 52.27 | 37.65% | +5.00% | 0.0 mm — **86 g of lead** |

F1 was free and `dyn` recommended it itself: 580 g from x 2.30 to 1.06 m at the cost of two pushrods, and reverting it costs +4.08% of MAC. F2 was free and *saved* mass — the balance lead is m = S_β/r, so halving the arm doubles it, 0.59 → 1.19 kg. What is still assumed about F2 is that the horn is buildable: the fixed-surface cove is only 13–62 mm, so all three horns are **external** and streamlined, and their own drag and mass are not in this statement. **F3 remains unadopted**: moving the canopy and the mortar onto the spar frame invalidates `rec`'s bridle hang geometry, its mortar reaction path and its pack-volume closure.

| | CG fwd | CG aft | SM fwd | SM aft |
|---|---|---|---|---|
| Layer 1 as published | 26.22% | 37.38% | 18.55% | 7.39% |
| This statement, as it stands | 26.75% | 38.06% | 18.02% | **6.71%** |
| — the same, on `cav`'s downwash | | | 15.89% | **4.59%** |
| **With the residual 2.9 mm shift** | **26.28%** | **37.61%** | **18.45%** | **7.12%** |
| — the same, on `cav`'s downwash | | | 16.33% | **5.00%** |

MTOW **52.182 kg** (-0.08% on layer 1). **ENVELOPE CLOSES on both ends of the neutral-point band.** The residual shift is not free: the tail arm falls 1.5150 → 1.5121 m and the effective tail volume coefficient 0.3714 → 0.3707, so the neutral point comes forward with it and gives back part of what the shift buys. That is why it is a bisection and not a subtraction.

**And the slack that is left is the finding.** How much *more* mass the composed statement can absorb at a given station before layer 2's aft gate is lost:

| Station | on layer 2's neutral point | on `cav`'s |
|---|---|---|
| At the empennage, x = 2.30 m | 0.225 kg | 0.000 kg |
| At the recovery frame, x = 1.18 m | 1.345 kg | 0.000 kg |
| At the wing carry-through, x = 1.06 m | 2.893 kg | 0.000 kg |

Layer 1 asks the same question of its own statement — `pd.aft_mass_slack()` gives 0.314 kg at the empennage on the handbook neutral point and 0.035 kg on `cav`'s — and the composed statement has less, because the §1a revision lands aft. Either way **this is a CG budget of a few hundred grammes at the back of the aeroplane, against a not-to-exceed table that allows 2.15 kg of growth.** The balance, not the mass, is what runs out first, and no weight-control plan that tracks kilogrammes alone will see it coming.

### 3. Performance re-baselined — every layer-3 correction at once

Each corrected coefficient is read back from the module that computed it, not restated here:

| Quantity | Unit | layer 1 | corrected | change | src | How |
|---|---|---|---|---|---|---|
| propeller efficiency at cruise | - | 0.7200 | 0.7597 | +5.5% | `prop` | BEMT blade design, converged |
| BSFC at the cruise load | kg/kWh | 0.3690 | 0.3614 | -2.0% | `prop` | Willans line at 91% load |
| accessory shaft power | W | 0.0000 | 345.4134 | — | `sys` | 190 W electrical / 0.55 chain |
| store carriage drag coefficient | - | 0.3635 | 0.3648 | +0.4% | `cav` | layer 1 restates cav; this is cav live |
| empty-bay drag, four bays | CD0 | 0.0021 | 0.0021 | -0.6% | `cav` | already adopted by layer 1 — see U-4 |
| fuselage wetted area | m^2 | 2.4299 | 2.4299 | -0.0% | `loft` | already adopted by layer 1 |
|   the box it replaced | m^2 | 2.8290 | 2.4299 | -14.1% | `loft` | the historical correction, for scale |
| CD0, loaded | - | 0.0310 | 0.0310 | +0.1% | `cav+loft` | composed |
|   cav's own loaded polar | - | 0.0310 | 0.0341 | +9.9% | `cav` | U-4: open bays charged under installed stores |
| CD0, stores gone | - | 0.0266 | 0.0266 | +0.0% | `cav+loft` | composed |
|   cav's own empty-bay polar | - | 0.0266 | 0.0287 | +7.9% | `cav` | U-4: the bay penalty charged twice |
| L/D max, loaded | - | 13.8416 | 13.8354 | -0.0% | `cav+loft` | 0.5*sqrt(1/(k*CD0)) |
|   on layer 1's old box body | - | 13.4552 | 13.8354 | +2.8% | `loft` | what the real body was worth |
| design cruise speed | m/s | 30.0000 | 26.8178 | -10.6% | `pd` | DERIVED from V_max, not published |
| MTOW | kg | 52.2240 | 52.1816 | -0.1% | `mass` | section 1 + the section 2 package |

#### 3b. The mission radius — a corroboration, not the conflict it was

Two modules published different mission radii for the same aircraft and both said they had charged the alternator, and this section existed to say which was right. They have since moved a long way towards each other: `prop`'s mission now closes at layer 1's **derived** cruise speed of 26.82 m/s rather than at the 30 m/s layer 1 used to *require* and cannot hold at the re-baselined mass, and layer 1 has adopted `prop`'s propeller efficiency and its part-load BSFC. `prop` publishes **229 km** and `sys` **237 km** — 3.6% apart on two entirely different methods. The ladder below is still run rung by rung, because proving a corroboration takes the same work as settling a conflict:

| | Step | Radius | Source | Note |
|---|---|---|---|---|
| A | layer 1 as published: Breguet, eta 0.72, BSFC 0.369 | **294 km** | `pd (re-run by sys)` | published |
| B | sys: + the alternator charged to the crankshaft | **237 km** | `sys` | sys PUBLISHES this |
| C | prop: layer 1's coefficients, integrated not Breguet | **305 km** | `prop` | method only |
| D | prop: + the alternator charged (its own list) | **219 km** | `prop` | compare with B |
| E | prop: + BEMT propeller efficiency, not 0.72 | **219 km** | `prop` |  |
| F | prop: + Willans-line BSFC at the actual cruise load | **229 km** | `prop` | prop PUBLISHES this |
| G | the same basis as F, in this file's own integrator | **221 km** | `mass` | method check on F |
| H | + sys's electrical load, not layer 1's printed list | **229 km** | `mass+sys` | 345 W shaft, not 389 |
| I | + cav's LIVE store drag (layer 1 restates it) | **229 km** | `mass+cav+loft` | worth little: already adopted |
| J | + the MTOW this file's weight statement produces | **229 km** | `mass` | 52.18 kg, not 52.22 |
| K | + out and back, stores released at the turn | **252 km** | `mass` | THE PUBLISHED NUMBER |
| L | K on layer 1's CONSERVATIVE BSFC 0.46, not 0.369 | **183 km** | `mass` | the band's lower edge |
| M | K on cav's own polar, with its bays charged twice | **236 km** | `cav` | U-4, for scale — NOT published |

**The alternator is confirmed.** Rungs B and D are the two modules' own answers to the same question — layer 1's coefficients with the alternator charged — and they differ by 18 km, 7.7%, with `sys` closing Breguet and scaling it by the shaft-power split while `prop` integrates the burn against a BEMT propeller map. Layer 1's un-charged 294 km is high by 19%. Of what remains, the BEMT propeller is worth -0 km at this cruise speed — essentially nothing, because the derived speed sits close to where the blade was trimmed — and the Willans-line BSFC +10 km.

**What neither of them does** is the whole of this module's correction. Both compute radius as range/2 on the loaded polar, which this aircraft does not fly: it drops 14 kg, 27% of its mass, at the turn and opens four cavities doing it. Integrated as two legs with the release between them the answer is +24 km **better** than the range/2 convention (+10%), because the induced-drag saving on a leg flown that much lighter beats the open-bay parasite drag. The mass correction is now nearly nil — rung J is +0 km for the -0.04 kg this statement revises layer 1 by — and so is the store-drag correction (-0 km, -16 km if `cav`'s own double-charged polar is used instead; see U-4).

> **PUBLISHED FIGURE: mission radius 252 km** — at 52.18 kg with 4.60 kg of fuel, 4 × 3.5 kg released at the turn, 30 min on task and a 15% reserve, cruising at the derived 26.82 m/s at 3,000 m. Outbound 252 km on 1.61 kg, return 252 km on 1.29 kg — +25% fuel for the same distance. Total endurance 4.75 h. Against layer 1's published 294 km: -14%.

**It is a band, not a point.** Rung L is the same mission on layer 1's own conservative BSFC of 0.46 kg/kWh instead of the 0.361 its Willans line gives: **183 km**. That one assumption is worth 69 km — 38% — which is larger than every other correction in the ladder put together, and `prop` says plainly that its Willans line rests on an assumed fmep. Until there is a dyno the honest statement is **183–252 km**, and a dyno map is the single highest-value test in the package: it is worth 69 km of published radius.

#### 3c. The loaded drag polar — settled, in layer 1's favour

The design report lists the loaded polar as the one genuinely unresolved disagreement in the package and assigns it here. It is the same class of defect as the mass double-count, and it resolves the same way.

`cav.drag_polar_corrected(state='loaded')` builds the loaded polar as `pd.drag_polar(..., stores=False)` plus a built-up installed-store term. When `cav` was written, layer 1's `stores=False` branch was a *clean* airframe. Layer 1 has since adopted `cav`'s own finding F-04, and that branch now carries `pd.CD_BAY_OPEN` = 0.00210 **and** `loft`'s recess wetted area. So `cav`'s loaded polar charges four open cavities on four bays it then fills with stores, plus the wetted area of the recesses those stores are plugging. In the empty-bay state it is worse: `cav` adds 4 × dCD0 = 0.00209 on top of a clean polar that already contains `pd.CD_BAY_OPEN` = 0.00210 — and those two *are* the same number to three figures.

| Loaded polar at 26.82 m/s, 3,000 m | CD0 | L/D max |
|---|---|---|
| Layer 1's build-up, as it now stands | 0.03102 | 13.84 |
| **This module, layer 1's build-up + `cav`'s live store term** | **0.03104** | **13.84** |
| `cav.drag_polar_corrected()` as published | 0.03412 | 13.20 |

**Layer 1 is right, and the difference was never a modelling disagreement.** 0.00210 of the gap is the double-charged bays, 0.00085 is the double-charged recess wetted area, and the cooling and protuberance terms that scale off the clean total carry the rest. What survives is +0.00003 in CD0 — +0.09% — which is `cav`'s live installed-store coefficient against the value layer 1 restated from it, and that is a rounding. There is a third, quieter half to this: `loft._layer1_geometry()` substitutes `pd.SWET_FUSE` / `D_FUSE_EQ` / `L_FUSE`, and layer 1 no longer reads any of them in `drag_polar()` — it has adopted `loft`'s mesh-integrated figures as constants of its own. The hook is a **no-op**, and every caller that used it to build a "layer 1 box" comparison was silently comparing layer 1 with itself. Restored properly, `loft`'s geometry is worth +2.8% of cruise L/D. Both are written up as U-4 and U-5; neither `cav` nor `loft` is edited here.

### 4. The flight envelope at the new mass

The same function evaluated at 52.22 kg and at 52.18 kg, on the corrected polar in both columns, so the column difference is mass alone:

| Quantity | Unit | at 52.22 | at 52.18 | change |
|---|---|---|---|---|
| Wing loading | kg/m² | 20.89 | 20.87 | -0.1% |
| Stall speed, sea level | m/s | 16.72 | 16.71 | -0.0% |
| Catapult exit speed, 1.2 V_s | m/s | 20.06 | 20.05 | -0.0% |
| **Catapult kinetic energy** | J | **10,506** | **10,489** | **-0.2%** |
| Launch thrust at exit speed | N | 79.67 | 79.67 | +0.0% |
| **Launch T/W** | — | **0.156** | **0.156** | +0.1% |
| Climb gradient at release | — | 0.083 | 0.083 | +0.2% |
| Best rate of climb, sea level | m/s | 1.73 | 1.73 | +0.2% |
| Best rate of climb, 3,000 m | m/s | 0.59 | 0.60 | +0.3% |
| Ceiling, RoC = 0.5 m/s | m | 3,254 | 3,260 | +0.2% |
| Mission radius, out and back | km | 252 | 252 | +0.1% |
| Cruise endurance | h | 4.74 | 4.75 | +0.1% |

> **THE CATAPULT GATE STILL FAILS — at layer 1's own mass.** Layer 1 states T/W ≥ 0.30 at launch mass and publishes it as a pass. On `prop`'s actual propeller at the 20.1 m/s exit speed the thrust is 79.7 N and T/W is 0.156 — a 48% shortfall. It fails at 52.22 kg (T/W 0.156) as well, before any layer-3 revision at all, so this is not a mass-growth finding: it is a criterion applied to an actuator-disc thrust that `prop`'s blade does not produce. `prop`'s reading — that a static T/W gate is the wrong criterion for an aircraft that leaves the rail already flying at 1.2 V_s, and that the right one is a climb gradient at release — is sound, and on that criterion the gradient is 0.083. But layer 1's own published gate is not met, and the ledger has to say so. (U-3.)

**The launch ENERGY, by contrast, is met, and that is a change this revision makes.** Energy goes as m·V_exit² and V_exit as √(m/(S·CL_max)), so it goes as **m²/S**. This page used to publish the launcher as the binding constraint — +1.7% over the rail on a mass that was 0.88 kg too heavy, and that mass was the cross-layer double-count §1a now prevents. At the corrected mass the requirement is 10,489 J against the 10,506 J layer 1's own mass implies, -0.16%, and **nothing has to be bought**. The exponent has not gone away: the rail is reached again at 52.22 kg, only +0.04 kg away, against a not-to-exceed table that allows 2.15 kg. The launcher is not the constraint today and it is the first thing the growth allowance breaks — which is why the requirement in §6 is written at the NTE mass and not at today's.

### 5. The closure loop — is layer 2's structure still valid?

Layer 2 sized the wing at 52.22 kg. Everything below is **layer 2's own function** re-run at 52.18 kg, with layer 2 itself unmodified: `sd.MTOW` and `sd.W_MASS_FRAC` are substituted for the duration of the call and put back.

| Quantity | Unit | at 52.22 | at 52.18 | change |
|---|---|---|---|---|
| Gust load factor at V_c | g | 4.716 | 4.718 | +0.0% |
| Positive limit load factor | g | 4.716 | 4.718 | +0.0% |
| Negative limit load factor | g | -3.118 | -3.120 | +0.1% |
| Ultimate root bending moment | N·m | 1,720.6 | 1,719.9 | -0.0% |
| Ultimate root shear | N | 1,556.9 | 1,556.3 | -0.0% |
| **Cap area required** | mm² | **90.4** | **90.4** | **-0.0%** |
| Web thickness required | mm | 1.200 | 1.200 | +0.0% |
| Tip deflection, spar re-sized at that mass | mm | 125.0 | 125.1 | +0.1% |
| Tip deflection, layer 2's as-sized cap | mm | 125.0 | 125.1 | +0.0% |
| — against layer 2's allowable | mm | 125.0 | 125.0 | |
| Spar driver | — | stiffness | stiffness | |

**The gust relief, and why the answer is small.** Layer 2's positive limit is gust-critical at 4.716 g — it fell there from the manoeuvre minimum when the wing loading rose with the re-baselined mass — and stays gust-critical at 4.718 g. n at V_c moves 4.716 → 4.718 g in the *opposite* direction to the mass, because the discrete-gust mass parameter μ_g goes as wing loading and the alleviation factor k_g rises with it: a heavier aeroplane on the same wing responds *less* to the same gust. That is why the ultimate root moment moves -0.04% for a -0.08% change of mass rather than tracking it. The mass change is small here because the composed statement is a **revision** of layer 1's rather than a stack of deltas on top of it, and §1a is why; the mechanism is stated anyway, because it is what makes the answer robust to the growth §7 budgets.

**The spar holds.** The cap area layer 2 sized, 90 mm², is still what the new mass asks for (90 mm², -0.0%), because the sizing is stiffness-driven and that criterion is a deflection limit the reduced gust factor holds down. **The spar is not the thing the mass growth breaks.**

### 6. The resize — what it would take to put the launch energy back

Layer 1 sizes the wing from the catapult and says so. Composing its own two relations gives KE ∝ m²/S, so the wing area that holds launch energy fixed goes as m². The catapult is a fixed ground installation, so its energy is the constraint and the aeroplane is resized to it. In the loop the wing mass is split into a part that scales with **load** and a part that scales with **area**; the split is 16.2% / 83.8% and it is measured from `lam` by re-integrating its own running-mass function with the caps and the web deleted. That 84% area-proportional share is what makes the loop expensive.

| Option | S m² | MTOW kg | W/S | V_s m/s | Launch KE J | vs gate | Radius | SM aft |
|---|---|---|---|---|---|---|---|---|
| O1  frozen wing, 4 stores, catapult as built | 2.500 | 52.18 | 20.87 | 16.71 | 10,489 | -0% | 252 km | +5.00% |
| O2  frozen wing, 3 stores, catapult as built | 2.500 | 48.65 | 19.46 | 16.13 | 9,117 | -13% | 269 km | +5.00% |
| O3  frozen wing, 2 stores, catapult as built | 2.500 | 45.11 | 18.05 | 15.54 | 7,840 | -25% | 285 km | +5.00% |
| O4  frozen wing, 1 store, catapult as built | 2.500 | 41.57 | 16.63 | 14.91 | 6,659 | -37% | 299 km | +5.00% |
| O5  wing resized to the catapult, 4 stores | 2.494 | 52.16 | 20.92 | 16.71 | 10,506 | +0% | 252 km | +5.04% |
| Layer 1 as published | 2.500 | 52.22 | 20.89 | 16.72 | 10,506 | — | — | +7.39% |

**The catapult is met, and that is a change.** This section used to report the launcher as the binding constraint, because the composed statement was 0.88 kg heavy — the cross-layer double-count §1a now prevents — and launch energy goes as m². At the corrected 52.18 kg the four-store point needs 10,489 J against the 10,506 J layer 1's own mass implies: **-0.16%**. Nothing has to be bought. What the relation says instead is how much room there is: the frozen wing reaches layer 1's energy at 52.22 kg, +0.04 kg of growth away, and §7 allows 2.15 kg.

**Growing the wing is still the wrong direction,** and it is worth saying why while the option is cheap rather than after it is needed. Holding the launch energy with four stores asks for 2.494 m² (-0.2%, a 4.99 m span) at 52.16 kg. The loop converges, but slowly and expensively, because 84% of any added wing is minimum-gauge skin that buys no load capability and every square metre of it is wetted area. On this airframe a kilogramme of growth asks for 925 cm² of extra wing to hold the launch energy, and that wing brings its own mass back into the loop. **The resize is a contingency, not a design.**

**Shedding load is the other lever, and it is the one that is free.** At the frozen geometry the catapult launches all 4 stores inside its published energy. Two stores sit 25% **below** it at 45.11 kg, and the radius goes **up** to 285 km (+13%) because 7 kg have left the aeroplane. A four-store 26-M and a two-store 26-M are different products, and that is a programme decision rather than an engineering one — but it is now a *choice* rather than a fallback, which is the difference this correction makes.

> **WHAT THE PACKAGE SHOULD CARRY:** the frozen geometry at 52.18 kg with layer 1's adopted closure package and the further 2.9 mm of wing station §2b sizes, four stores, and a **catapult requirement of 10,489 J at 20.1 m/s exit speed** — -0.16% on what layer 1 assumed, so it is the rail the programme already believes it has. §7 shows the requirement must nonetheless be **written at the not-to-exceed mass**, because energy goes as m² and the growth allowance does not. The two-store variant stays frozen as the fallback product: 45.11 kg, 285 km, 25% inside the rail, and it needs nothing bought under any growth scenario in this file.

### 7. Weight control — the budget that has to be defended during the build

Nothing in this statement has been on a scale. The growth allowances are a stated convention of this file and not a citation: 5% on CALCULATED, 2% on CITED, 15% on ESTIMATED, 25% on ALLOCATED — allowance falls as fidelity rises. The useful load carries none: fuel is a tank size and the stores are a specification.

| Group | now kg | NTE kg | margin | Owner |
|---|---|---|---|---|
| STRUCTURE | 16.024 | 16.826 | 0.801 | lam / flutter |
| PROPULSION | 5.812 | 6.057 | 0.246 | install / prop |
| SYSTEMS | 5.525 | 6.092 | 0.567 | dyn / sys |
| RECOVERY | 3.971 | 4.170 | 0.199 | rec |
| LAUNCH INTERFACE | 0.450 | 0.517 | 0.067 | sd |
| PAYLOAD PROVISIONS | 1.800 | 2.070 | 0.270 | cav |
| USEFUL LOAD | 18.600 | 18.600 | 0.000 | operator |
| **TOTAL (MTOW)** | **52.182** | **54.332** | **2.150** | |

**What the NTE MTOW costs at the catapult:** 10,489 J today, **11,372 J at the not-to-exceed mass** — +8% on layer 1 against -0.16%. The requirement in §6 must therefore be specified at 11,372 J and not at today's 10,489 J: energy goes as m², so 4% of allowed airframe growth is 8% of launcher. Specifying the rail at today's mass buys a launcher with zero growth margin.

**The fuselage is no longer the un-sized line, and that finding is closed.** This page used to publish a skin-only *lower bound* on layer 1's fuselage allocation — `lam`'s shell laminate multiplied by `loft`'s triangulated wetted area — because nothing in the package had sized the fuselage and the bound was the cheapest check available. `lam` has since built it properly:

| | Value |
|---|---|
| The old skin-only bound: `lam`'s shell laminate × `loft`'s wetted area | 1.716 kg/m² × 2.430 m² = **4.17 kg** |
| `lam`'s designed fuselage, 13 items | **6.53 kg** (+57% on the bound) |
| Layer 1 restates it as | 6.65 kg (+1.9%) |

The four heaviest items `lam` builds are the sandwich shell over the full wetted area, the firewall, the centre keel web and the wing-root joint pads. The bound was -36% out, low — which is the direction a skin-only bound must be out in and the reason it was published as a bound rather than an estimate. What is left un-designed is **5.17 kg**, none of it structural.

Six weight-control requirements follow, and they are in the listing. The first one has changed: **track stations, not only kilogrammes.** The NTE table allows 2.15 kg of growth; the CG envelope allows 0.225 kg of it at the empennage on layer 2's neutral point and 0.000 kg on `cav`'s — between one and two orders of magnitude less. Mass is not the binding budget on this aeroplane and has not been since the wing station was reopened; balance is, and every weight-report line must carry a station as well as a mass. The others: weigh every part at first article and re-run this file with the weighed masses substituted; report monthly against the NTE table with one owner per group; add no mass without naming the group it comes out of, the station it sits at and the catapult energy it adds — every kilogramme is 402 J of launcher at this mass; freeze the two-store variant as the fallback product; and **re-run this file whenever layer 1 adopts anything**, because the defect this revision fixes was not a wrong number but a stale assumption about what the upstream statement contained, and it survived a cross-audit because both files were individually right.

### 8. Upstream findings — reported, not edited

Nothing outside this module is modified. Each finding names the file, what it does, and the number this file computes in its place. One is **closed**: it was real, it was reported, and the owning module has since fixed it.

**U-1 — `fischer26m_sd.py`, `sd.vn_diagram(m, rho)`.** It computes the gust load factors at the mass it is *given* but returns `n_pos`/`n_neg` from module constants evaluated once at import at 52.22 kg. Called off-design — which is the only reason to pass it a mass — it returns a stale limit load factor beside fresh gust factors. At 52.18 kg the returned value is 4.716 g and the correct one is 4.718 g. Layer 2 never calls it off-design, so nothing published is wrong; this file does, and `vn_limits()` applies layer 2's own combination rule at the new mass instead. Fix: return the max/min computed inside the function.

**U-2 — `fischer26m_sd.py`, `sd.W_MASS_FRAC` — CLOSED.** This module used to report the spanwise inertia relief as understated, because layer 1's wing was a 9.85 kg three-row budget with nothing built up behind it. Layer 1 has re-baselined: `WING_STRUCT_MASS` is now `lam`'s ply-built box plus `dyn`'s aileron servos plus the aileron balance lead, 7.340 kg, and the same three lines of *this* statement come to 7.336 kg — 4 g apart. What remains is a definition trap this module had to fall into first: `W_MASS_FRAC` counts the **whole** wing, so substituting the ply-built box alone (6.890 kg) understates the relief by the servos and the lead. `wing_group_mass()` is what is substituted now, and it is read off the statement rather than assembled by hand.

**U-3 — `fischer26m_pd.py`, the catapult gate.** `pd.propulsion_report()` states the gate as T/W ≥ 0.30 at launch mass and prints an actuator-disc table that passes it. On `prop`'s actual blade at the 20.1 m/s exit speed the thrust is 79.7 N and T/W is 0.156 — **the gate fails at layer 1's own mass**, before any layer-3 revision. That `prop` argues the gate is the wrong criterion is sound and is not the point; the point is that layer 1 publishes a pass against a gate it does not meet.

**U-4 — `fischer26m_cav.py`, `cav.drag_polar_corrected()` — OPEN, and it is the loaded drag polar.** Detailed in §3c. `cav` builds its loaded state on layer 1's `stores=False` branch, which layer 1 has since given an open-bay penalty and the recess wetted area, so `cav` charges four open cavities on four bays it then fills with stores; in the empty-bay state it charges the same bay penalty twice, because `pd.CD_BAY_OPEN` **is** `cav`'s own four-bay figure. Loaded CD0 0.03412 against 0.03104 (+9.9%); worth -16 km of published radius. Fix: build `state='loaded'` on `stores=True` and add nothing, and `state='empty_bays'` on `stores=False` and add nothing.

**U-5 — `fischer26m_loft.py`, `loft._layer1_geometry()` — DEAD HOOK.** It substitutes `pd.SWET_FUSE`, `pd.D_FUSE_EQ` and `pd.L_FUSE` so layer 1's drag build-up can be run on the real body. Layer 1 reads none of those three in `drag_polar()` any more: it has adopted `loft`'s own figures as `SWET_BODY` 2.4299 m², `D_BODY_EQ` 0.3904 m and `L_BODY` 2.7674 m. The context manager is a **no-op**, and every caller that used it to build a "layer 1 box" comparison was comparing layer 1 with itself. Restored here by `_l1_box_geometry`, which patches the names layer 1 actually uses. Fix: have `_layer1_geometry` set the new names, or delete it.

**R-MASS-CG — `fischer26m_pd.py`, `WING_X_SHIFT` — a requirement, not a defect.** Layer 1 sizes its 35 mm wing shift on `cav`'s vortex-lattice downwash gradient and rounds 33.1 mm up to 35 mm of layout. On the composed statement the aft static margin at that station is 4.59% on `cav`'s gradient against the 5% gate and 6.71% on layer 2's. **Acceptance:** a further 2.9 mm of aft wing station, or 86 g of ballast at x = 0.10 m, or a tunnel or panel-method determination of the downwash gradient that retires the band. The third is the one worth buying: the band is 25% wide in dε/dα and 2.13% of MAC wide in neutral point, which is more than the entire margin under discussion.

### 9. What this module changes about the aeroplane

| | |
|---|---|
| **The correction that matters** | this module carried 1.026 kg twice — the elevator and rudder servos and the alternator upgrade, both of which layer 1 has since **adopted** into rows this module was still reading as un-revised — and subtracted a 0.150 kg wiring allowance layer 1 had already taken out. Net +0.876 kg of MTOW and +3.07% of MAC on the aft CG limit. §1a replaces the assumption with a decomposition of layer 1's own rows, and `selfcheck()` now fails loudly if the null revision stops reproducing `pd.MTOW` and `sd.CG_FWD`/`CG_AFT` |
| **MTOW** | 52.224 → **52.182 kg** (-0.08%). The statement is a revision of layer 1's, item by item: 8 of 22 parts are layer-3 items layer 1 already holds, and the whole revision is -0.042 kg |
| **Empty mass** | 33.624 → 33.582 kg, 64.4% of MTOW. 5.17 kg of it (15%) is still an estimate or an allocation, and none of that is structure |
| **CG envelope** | 26.75% to 38.06% MAC. **Closes** on layer 2's neutral point: SM 18.02% forward, 6.71% aft against a 5%–35% band. **Misses** on `cav`'s by 0.41 points (4.59%); a further 2.9 mm of wing station closes both ends — R-MASS-CG |
| **Layer 2's spar** | valid. Limit load factor gust-critical at 4.718 g, and layer 2's 90 mm² cap is still what the mass asks for (90 mm²). U-2 closed |
| **Mission radius** | **252 km**, in a 183–252 km band set entirely by an un-measured BSFC. `prop` 229 km and `sys` 237 km — 3.6% apart on two unrelated methods, a corroboration. The +24 km this module adds is the out-and-back integration neither of them does |
| **The loaded drag polar** | **settled**, in layer 1's favour: CD0 0.03104, L/D 13.84 loaded against layer 1's 0.03102 / 13.84 (+0.09%). The 0.0341 this module used to publish was `cav`'s double-charged bays. U-4 |
| **The catapult** | **met**: 10,489 J at 52.18 kg against the 10,506 J layer 1's own mass implies, -0.16%. It was published as the binding constraint and it was the double-count talking. Layer 1's own T/W ≥ 0.30 gate still fails, at layer 1's own mass — U-3 |
| **What runs out first** | the **balance**, not the mass: 0.225 kg of aft slack at the empennage on layer 2's neutral point and 0.000 kg on `cav`'s, against a not-to-exceed table that allows 2.15 kg |
| **The resize** | not needed at this mass, and kept as the contingency it now is. Holding the launch energy with four stores asks for 2.494 m² (-0.2%) at 52.16 kg. Two-store fallback: 45.11 kg, 285 km, 25% inside the rail |

### 10. What this layer still does not close

Nothing here has been weighed, and the 15% of empty mass carried as an estimate or an allocation is the whole uncertainty of the statement · the aft static margin misses `cav`'s end of the neutral-point band by 0.41 points and the band itself is 2.13% of MAC wide, which no analysis in this package can retire — only a tunnel or a panel method can · the BSFC band is 69 km wide and only a dyno closes it · `cav` has not been re-run against U-4, so the polar this page publishes is this module's reading of a disagreement rather than an agreed figure · `loft` has not been re-run against `rec`'s actual pack volume, so the recovery centroid is somewhere in a 64 mm band and the conservative end of it is used here · `rec` has not been re-run against a forward pack location, so F3 cannot be claimed · the resized-wing point is a sizing result and not a design · layer 1's T/W launch gate is not met on the propeller the package actually selected · and the two-store fallback and the four-store aircraft are two different products, of which the package must eventually choose one.

### 11. Data provenance

**CALCULATED / DESIGN GOAL**, computed by `fischer26m_mass.py` and re-runnable. Every mass on this page is either a layer-3 module's bottom-up calculation at the station layer 1 has adopted for it, a layer-1 allocation no module has yet replaced, or an allocation made in this file and labelled as one — the `basis` column says which, on every line, and §1a says which layer-1 part each line supersedes. CG bookkeeping uses layer 2's own `_cg_envelope()` state list; `selfcheck()` asserts that with layer-1 masses this file reproduces `sd.CG_FWD` and `sd.CG_AFT` to machine precision, that all 14 layer-1 rows are claimed by exactly one part list, that every part is carried by exactly one line of this statement, and that the composed statement with every layer-3 revision zeroed reproduces `pd.MTOW`. The neutral point is evaluated at **both** ends of the published band, because layer 1 sizes its wing shift against the pessimistic end. Gust factors, spanwise loads and spar criteria are layer 2's own functions called at the new mass, not re-derived. The cruise speed is `pd.V_CRUISE_DESIGN`, which layer 1 **derives** from its own maximum level speed — not the 30 m/s it used to require, which this aeroplane cannot hold at the re-baselined mass. The mission is integrated out-and-back with the store release at the turn. The growth allowances, the service-ceiling definition, the resize scaling exponents and the reading of U-4 that settles the loaded polar are **judgements of this file** and are listed as such in the module's ASSUMPTIONS section. Nothing has been on a scale and no 26-M has been built.

<details>
<summary>Full calculator output</summary>

```
============================================================================================
FISCHER 26-M — CONSOLIDATED WEIGHT, BALANCE AND DESIGN CLOSURE
============================================================================================
  fischer26m_mass.py — layer 3. Every mass and every corrected
  coefficient below is imported from the module that computed it.

============================================================================================
1. GROUP WEIGHT STATEMENT — every mass from the module that computed it
============================================================================================
  datum = nose tip, x positive aft.  MAC leading edge at x = 0.755 m, MAC 0.514 m.
  structural mass source: LAM+FLUTTER  (fischer26m_lam.py present)

  item                                               kg   arm m     kg.m  src          basis      
  STRUCTURE
    wing (box, skins, ribs, ailerons)             6.890   0.971    6.690  lam+flutter  CALCULATED 
    fuselage shell, frames, keel, firewall        6.533   0.950    6.206  lam          CALCULATED 
    empennage + tail boom                         2.601   2.349    6.109  lam+flutter  CALCULATED 
    — group total                                16.024   1.186   19.005
  PROPULSION
    engine, dry, with ignition                    3.000   0.300    0.900  pd           CITED      
    propeller + spinner                           0.450   0.120    0.054  pd/prop      ESTIMATED  
    mount plate                                   0.235   0.430    0.101  install      CALCULATED 
    isolators (4)                                 0.059   0.420    0.025  install      CALCULATED 
    snubber blocks (4)                            0.065   0.420    0.027  install      CALCULATED 
    firewall bolts + bushings                     0.064   0.440    0.028  install      CALCULATED 
    exhaust, engine-mounted                       0.407   0.380    0.155  install      CALCULATED 
    exhaust heat shield                           0.166   0.400    0.066  install      CALCULATED 
    cowl, plenum, ducting                         0.527   0.270    0.142  install      CALCULATED 
    fuel bladder cells                            0.228   0.800    0.182  install      CALCULATED 
    header tank + check valve                     0.170   0.500    0.085  install      CALCULATED 
    lift pump                                     0.180   0.550    0.099  install      CALCULATED 
    filter                                        0.090   0.580    0.052  install      CALCULATED 
    valves, vent, drain                           0.120   0.750    0.090  install      CALCULATED 
    lines and fittings                            0.051   0.620    0.031  install      CALCULATED 
    — group total                                 5.812   0.351    2.039
  SYSTEMS
    elevator servo, installed                     0.222   1.063    0.236  dyn          CALCULATED 
    rudder servo, installed                       0.359   1.063    0.382  dyn          CALCULATED 
    aileron servos, installed                     0.218   1.063    0.232  dyn          CALCULATED 
    aileron mass balance (2)                      0.227   1.041    0.237  flutter      CALCULATED 
    elevator mass balance (1)                     0.116   2.404    0.280  flutter      CALCULATED 
    rudder mass balance (1)                       0.249   2.495    0.621  flutter      CALCULATED 
    avionics, autopilot, air data (less wiring)   0.800   0.550    0.440  pd/sys       ESTIMATED  
    electrical harness                            0.541   0.833    0.450  sys          CALCULATED 
    battery pack + PMU, regulators                1.127   0.575    0.648  sys          CALCULATED 
    alternator upgrade over layer 1's 250 W       0.446   0.300    0.134  mass         ALLOCATED  
    comms + RF mast cluster                       1.220   0.570    0.695  pd/loft      ESTIMATED  
    — group total                                 5.525   0.788    4.354
  RECOVERY
    main canopy + suspension lines                1.510   1.247    1.882  rec          CALCULATED 
    deployment bag                                0.120   1.247    0.150  rec          CALCULATED 
    pilot chute + bridle                          0.100   1.247    0.125  rec          CALCULATED 
    reefing rings and lines (3 stages)            0.060   1.247    0.075  rec          CALCULATED 
    reefing cutters (6, dual per stage)           0.180   1.247    0.224  rec          CALCULATED 
    riser + bridle legs (webbing)                 0.097   1.247    0.121  rec          CALCULATED 
    swivel                                        0.100   1.247    0.125  rec          CALCULATED 
    mortar tube, breech, sabot                    0.380   1.247    0.474  rec          CALCULATED 
    gas generator + initiator                     0.170   1.247    0.212  rec          CALCULATED 
    forward pickup lug + pad + bolts              0.071   0.947    0.067  rec          CALCULATED 
    aft pickup lug + pad + bolts                  0.054   1.247    0.067  rec          CALCULATED 
    airbag, inflator, valve                       0.979   1.011    0.990  rec          CALCULATED 
    altimeter, sequencer, squib drivers           0.150   1.247    0.187  rec          CALCULATED 
    — group total                                 3.971   1.183    4.698
  LAUNCH INTERFACE
    shoe, hardpoint, holdback fitting             0.450   0.789    0.355  pd           ESTIMATED  
    — group total                                 0.450   0.789    0.355
  PAYLOAD PROVISIONS
    release gear, 4 bays (latches, ejectors)      1.800   0.869    1.563  pd/cav       ESTIMATED  
    — group total                                 1.800   0.869    1.563
  USEFUL LOAD
    fuel, mission                                 4.600   0.800    3.680  pd/install   ALLOCATED  
    store 1 (3.5 kg)                              3.500   0.629    2.200  pd/cav       CITED      
    store 2 (3.5 kg)                              3.500   0.629    2.200  pd/cav       CITED      
    store 3 (3.5 kg)                              3.500   1.049    3.670  pd/cav       CITED      
    store 4 (3.5 kg)                              3.500   1.049    3.670  pd/cav       CITED      
    — group total                                18.600   0.829   15.419

  EMPTY MASS (no fuel, no stores)              33.582   0.953   CG  38.6% MAC
  OPERATING EMPTY (empty + reserve fuel)       34.182
  MTOW (mid load-out, 4 x 3.5 kg)              52.182
  wing loading                                 20.873 kg/m^2

  GROWTH AGAINST LAYER 1
                                               layer 1   this file   delta kg   delta %
    empty mass, kg                              33.624      33.582     -0.042     -0.1%
    MTOW, kg                                    52.224      52.182     -0.042     -0.1%
    wing loading, kg/m^2                        20.890      20.873     -0.017     -0.1%
    Useful load is unchanged at 18.60 kg, so all of the growth is empty mass:
    the empty-mass fraction goes from 64.4% to 64.4% of MTOW.

  THE ADOPTION LEDGER — what layer 1 already holds, part by part
    Layer 1's 14 rows decomposed into 22 parts, 8 of them layer-3 items layer 1 has folded
    into a row of its own and 14 of them layer 1's own remaining content. 'A' marks an
    adopted part: layer 1 carries it, so the line in the statement above is a REVISION of
    that row and not an addition to it. The revision column is the only mass this file adds
    to layer 1.

    part                       layer 1 kg   arm m this file   arm m  revision  lines  A  layer-1 row
    fuselage shell                  6.654   0.950     6.533   0.950    -0.121      1     fuselage structure
    empennage + boom                2.532   2.349     2.601   2.349    +0.069      1     tail surfaces + booms
    recovery (chute+airbag)         3.934   1.183     3.971   1.183    +0.037     13     recovery (chute+airbag)
    alternator upgrade              0.463   0.300     0.446   0.300    -0.017      1  A  engine + ignition
    aileron servos                  0.222   1.063     0.218   1.063    -0.004      1  A  wing structure
    engine installation             1.527   0.357     1.523   0.358    -0.004      7     engine installation
    elevator servo                  0.224   1.063     0.222   1.063    -0.002      1  A  fuselage structure
    harness                         0.540   0.833     0.541   0.833    +0.001      1  A  power system
    wing box                        6.890   0.971     6.890   0.971    +0.000      1     wing structure
    fuel system (dry)               0.839   0.644     0.839   0.644    -0.000      6     fuel system (dry)
    battery + PMU                   1.127   0.575     1.127   0.575    +0.000      1     power system
    rudder balance                  0.249   2.495     0.249   2.495    -0.000      1  A  tail surfaces + booms
    aileron balance                 0.227   1.041     0.227   1.041    -0.000      1  A  wing structure
    elevator balance                0.116   2.404     0.116   2.404    +0.000      1  A  tail surfaces + booms
    rudder servo                    0.359   1.063     0.359   1.063    +0.000      1  A  fuselage structure
    engine dry                      3.000   0.300     3.000   0.300    +0.000      1     engine + ignition
    propeller + spinner             0.450   0.120     0.450   0.120    +0.000      1     propeller + spinner
    fuel (mission)                  4.600   0.800     4.600   0.800    +0.000      1     fuel (mission)
    avionics + autopilot            0.800   0.550     0.800   0.550    +0.000      1     avionics + autopilot
    comms + RF mast cluster         1.220   0.570     1.220   0.570    +0.000      1     comms + RF mast cluster
    release gear (4 bays)           1.800   0.869     1.800   0.869    +0.000      1     release gear (4 bays)
    catapult shoe + fittings        0.450   0.789     0.450   0.789    +0.000      1     catapult shoe + fittings
    — total                        38.224            38.182            -0.042
    layer 1's own MTOW is 52.224 kg (the parts above plus 4 x 3.5 kg of store);
    this file's is 52.182 kg, i.e. the same statement revised by -0.042 kg.

  WHERE THE REVISION IS — by owning module
    module        delta kg   % of L1 MTOW   what it is
    lam/flutter     +0.069         +0.13%   flutter's HT+VT boxes + lam's boom, live vs restated
    rec             +0.037         +0.07%   converged canopy, mortar, bridle, airbag
    sys             +0.001         +0.00%   battery pack, PMU, regulators
    lam             +0.000         +0.00%   ply-built wing box, live vs layer 1's restated figure
    flutter/cs      -0.000         -0.00%   balance lead on layer 1's adopted horn arm
    install         -0.004         -0.01%   designed mount, cowl, exhaust, shield
    dyn             -0.007         -0.01%   sized servos + linkage, live vs restated
    mass            -0.017         -0.03%   this file's line; sys's requirement has moved
    lam/pd          -0.121         -0.23%   lam's 13-item fuselage vs layer 1's restatement
    TOTAL           -0.042         -0.08%

  THE TWO DOUBLE-COUNTS, AND THE GUARD THAT NOW CATCHES THEM
    FIRST, WITHIN LAYER 3, and avoided. `flutter`'s bottom-up wing carries 170 g of aileron
    servo inside the wing box (85 g per semi-span, its SERVO_MASS) and `dyn` sizes the same
    servos properly at 78 g bare / 109 g installed each. Adding the two statements as
    published would count them twice. It does not arise here because `lam` is present and
    its ply-built wing — 6.89 kg against `flutter`'s 7.68 kg for the same box — contains no
    servo at all; the servos are carried once, under flight controls, at `dyn`'s sized mass.
    `lam` also lays the tail boom up as a real stack rather than by `flutter`'s smearing
    rule and gets 918 g against 828 g, so the boom in the table above is `lam`'s and the
    horizontal and vertical boxes — which `lam` sizes but never integrates a mass from — are
    still `flutter`'s. That split is what the source column 'lam+flutter' means.

    SECOND, BETWEEN LAYERS — and this is the one this file actually committed. Layer 1 has
    ADOPTED this package. Its `fuselage structure` row now contains the elevator and rudder
    servos at the wing station (its adoption of fix F1) and its `engine + ignition` row
    contains the alternator upgrade this file invented; both are stated in the rows' own
    notes. This file read those rows as though they were still layer 1's original allowances
    and carried the same items AGAIN beside them: 1.026 kg counted twice, 0.580 kg of it at
    x = 2.30 m rather than at the 1.06 m layer 1's own adoption had already moved it to. A
    third line went the other way — layer 1's avionics row is already net of the wiring
    allowance the computed harness replaces, and this file subtracted it a second time,
    losing 0.150 kg. The net was +0.876 kg of MTOW and +3.07% of MAC on the aft CG limit,
    and the balance verdict, the mission radius, the launch energy and the not-to-exceed
    table were all computed on it.

    THE GUARD. Subtracting 1.03 kg would fix that instance and leave the next one live, so
    section 1a fixes the class instead: this file no longer ASSUMES what layer 1 holds. It
    DECOMPOSES layer 1's fourteen rows into the parts layer 3 owns and the residual layer 1
    still owns — every one of them built from a `pd` symbol, so the decomposition moves when
    layer 1 moves — and carries each part exactly once. `selfcheck()` then asserts that all
    14 layer-1 rows are claimed, that every part is carried by a line of this statement, and
    that the composed statement with every layer-3 revision set to zero reproduces pd.MTOW
    (52.224 kg) and sd.CG_FWD/CG_AFT to machine precision. The next upstream adoption that
    changes what a row contains stops this file rather than being published as growth.

  BASIS MIX — how much of the empty mass has a design behind it
    CALCULATED   25.416 kg    75.7% of empty mass
    ESTIMATED     4.720 kg    14.1% of empty mass
    ALLOCATED     0.446 kg     1.3% of empty mass
    CITED         3.000 kg     8.9% of empty mass
    5.17 kg of the empty mass — 15% — is still a layout estimate or a bare allocation, and
    NONE OF IT IS STRUCTURE any more. That is the change: `lam` now closes the fuselage as
    well as the wing and the empennage, so layer 1's three structural rows are 17.47 kg of
    built-up laminate against the 9.85 kg it originally budgeted for them (1.77x), and each
    of the three now comes back within a few per cent of the figure layer 1 restated from it
    (wing 1.00x, fuselage 0.98x, empennage 1.03x). The largest un-designed line left is
    'release gear, 4 bays (latches, ejectors)' at 1.80 kg, and the rest is the RF mast
    cluster, the avionics box, the propeller, the catapult shoe and the alternator this file
    allocated. None of it is where a light aeroplane usually dies, which is a better place
    to be than this file was; section 5 budgets them anyway.

============================================================================================
2. CG ENVELOPE AND STATIC MARGIN — layer 2's states, this file's masses
============================================================================================
  Release order: AFT PAIR FIRST, layer 1's adopted sequence. Neutral point
  44.8% MAC, imported from sd.neutral_point() — no lifting surface has
  moved, so it is unchanged. Layer 2's own verdict band on the static margin
  is 5% to 35% of MAC.

  CALIBRATION — layer 1's masses through this file's machinery
    state                                 kg   CG %MAC
    launch, full fuel, 4 stores        52.22    29.52%
    cruise, half fuel, 4 stores        49.92    30.48%
    aft pair released                  42.72    26.22%
    all four released                  35.62    36.26%
    recovery, reserve fuel only        34.22    37.38%
    envelope                                    26.22% to 37.38%
    layer 2 publishes CG_FWD 26.22% / CG_AFT 37.38%   -> match 0.0e+00

  THE NEW ENVELOPE — every layer-3 mass at the station layer 1 adopted
    state                                 kg   x_cg m   CG %MAC       SM  verdict
    launch, full fuel, 4 stores        52.18    0.909    29.96%   14.81%  OK
    cruise, half fuel, 4 stores        49.88    0.914    30.94%   13.83%  OK
    aft pair released                  42.68    0.893    26.75%   18.02%  OK
    all four released                  35.58    0.945    36.91%    7.87%  OK
    recovery, reserve fuel only        34.18    0.951    38.06%    6.71%  OK
    envelope                                             26.75% to 38.06%
    forward limit moves +0.53% MAC, aft limit +0.68% MAC.

  THE NEUTRAL POINT IS A BAND, AND THE SHIFT WAS SIZED ON ITS BAD END
    downwash gradient                    de/da       NP   SM fwd   SM aft  verdict
    layer 2, handbook form              0.3050   44.77%   18.02%    6.71%  OK
    cav, vortex lattice                 0.3797   42.65%   15.89%    4.59%  BELOW GATE
    THE CG ENVELOPE CLOSES ON LAYER 2'S NEUTRAL POINT AND MISSES ON `cav`'s. The aft static
    margin is 6.71% of MAC on the handbook downwash gradient — comfortably inside layer 2's
    5% gate — and 4.59% on `cav`'s vortex-lattice gradient, which is 0.41 points of MAC
    SHORT of it. That is not a rounding difference and it is not this file's choice of
    neutral point: layer 1 sized its adopted 35 mm wing shift against `cav`'s end of the
    band ON PURPOSE, calling the band 'a live disagreement, not a margin', and rounded 33.1
    mm up to 35 mm of layout to buy margin. That rounding bought 1.9 mm, and this statement
    spends it: the revision in section 1a is only -0.042 kg of MASS but it moves the aft CG
    limit +0.68% of MAC, because what it revises — the empennage boxes and the converged
    recovery system — sits behind the CG. Closing `cav`'s end again costs a FURTHER 2.9 mm
    of wing station (37.9 mm in total, still 5.9% of the root chord) or 86 g of nose ballast
    at x = 0.10 m. It is written here as a requirement on layer 1 (R-MASS-CG below); it is
    not taken by changing anything in this file.

  WHY THE REVISIONS DO NOT ADD — each module alone, and combined
    module          CG fwd    CG aft    d(aft)   what moves
    dyn             26.21%    37.38%    -0.00%   sized servo + linkage, live vs restated
    flutter/cs      26.22%    37.38%    -0.00%   balance lead on layer 1's adopted horn arm
    install         26.23%    37.40%    +0.02%   designed mount, cowl, exhaust, shield
    lam             26.22%    37.38%    +0.00%   ply-built wing box, live vs layer 1's restated figure
    lam/flutter     26.68%    37.93%    +0.55%   flutter's HT+VT boxes + lam's boom, live vs restated
    lam/pd          26.19%    37.38%    -0.00%   lam's 13-item fuselage vs layer 1's restatement
    mass            26.27%    37.45%    +0.06%   this file's line; sys's requirement has moved
    rec             26.27%    37.43%    +0.05%   converged canopy, mortar, bridle, airbag
    sys             26.22%    37.38%    -0.00%   computed loom, by gauge and run length
    sum of the revisions                +0.68%
    ACTUAL combined shift               +0.68%
    They differ by 0.00% of MAC because CG is a mass-weighted mean, not a sum: each module's
    revision is divided by a denominator the others have already moved. The differences are
    small NOW only because layer 1 has adopted the package; before it did, the same table
    showed each of five modules concluding on its own that the envelope still closed while
    the composed statement was statically unstable. The only way to get it right is to build
    one statement and take the moment once, which is what the table above does — and to
    decompose what the upstream statement already holds before adding to it, which is what
    section 1a does.

────────────────────────────────────────────────────────────────────────────────────────────
  2b. THE CLOSURE PACKAGE — adopted upstream, priced here by reverting it
────────────────────────────────────────────────────────────────────────────────────────────
    This file sized four fixes for a CG envelope that did not close, and published F1 + F2 +
    a wing-station shift as the least-disturbance package. LAYER 1 HAS ADOPTED ALL THREE.
    `pd.X_SERVO_WING` carries the elevator and rudder servos at the wing carry-through
    frame, `pd.BALANCE_HORN_ARM` is 100 mm, and `pd.WING_X_SHIFT` is 35 mm aft. They are
    therefore IN the statement above, and the only honest way to say what each is worth is
    to take it out again and look. Every row below is a reversion, not a proposal; the
    'residual shift' column is the FURTHER aft wing station that reversion would need on top
    of the 35 mm already taken.

    configuration                                               MTOW   CG aft   SM aft  residual shift
    F0  the statement as it stands (all three adopted)         52.18   38.06%    6.71%          2.9 mm
    F1  REVERTED: servos back at dyn's empennage station       52.18   42.14%    2.63%         31.8 mm
    F2  REVERTED: balance horns back to 50 mm                  52.77   41.60%    3.17%         28.2 mm
    F1 and F2 both reverted                                    52.77   45.62%   -0.84%         56.7 mm
    F3  NOT ADOPTED: recovery pack forward to the spar frame   52.18   31.31%   13.46%          0.0 mm
    F4  nose ballast at x 0.10 m instead of more wing shift    52.27   37.65%    5.00%         0.0 mm   (86 g of lead)
    residual shift and F4 are both sized on cav's downwash gradient, the pessimistic end.

      F1 REVERTED: 580 g from x 1.06 back to 2.30 m
      F2 REVERTED: m = S_beta/r, so halving the arm doubles the lead: 0.59 -> 1.19 kg
      F3 NOT ADOPTED: 2.92 kg of canopy, bag and mortar from x 1.18 to 0.88 m; dorsal mortar

    The wing shift is not free: at a further 2.9 mm the tail arm falls 1.5150 -> 1.5121 m,
    the effective tail volume coefficient 0.3714 -> 0.3707, and the neutral point forward
    with it (42.647% -> 42.613% MAC on cav's gradient), which gives back 6% of what the
    shift buys. That is why the residual is a bisection and not a subtraction.

  ADOPTED: layer 1's package as it stands, plus a further 2.9 mm of wing station
                                        CG fwd    CG aft   SM fwd   SM aft
    layer 1 as published                26.22%    37.38%   18.55%    7.39%
    this statement, as it stands        26.75%    38.06%   18.02%    6.71%
      on cav downwash                                      15.89%    4.59%
    with the residual shift             26.28%    37.61%   18.45%    7.12%
      on cav downwash                                      16.33%    5.00%
    MTOW 52.18 kg (-0.08% on layer 1).  ENVELOPE CLOSES on both ends of the NP band

  THE SLACK THAT IS LEFT — the number the weight-control plan lives in
    at layer 1's adopted wing station, i.e. before the residual shift above is taken.
    station                              handbook NP      cav NP
    at the empennage, x = 2.30 m            0.225 kg    0.000 kg
    at the recovery frame, x = 1.18 m       1.345 kg    0.000 kg
    at the wing frame, x = 1.06 m           2.893 kg    0.000 kg
    Layer 1 asks the same question of its own statement with `pd.aft_mass_slack()` and gets
    0.314 kg at the empennage on the handbook neutral point and 0.035 kg on cav's. The
    composed statement has less, because the revision in section 1a lands aft. Either way
    this is a CG budget of a few hundred grammes at the back of the aeroplane, and the
    not-to-exceed table in section 5 allows far more growth than that — which is the
    finding, not the arithmetic: the balance, not the mass, is what runs out first, and no
    weight-control plan that tracks kilogrammes alone will see it coming.

============================================================================================
3. PERFORMANCE RE-BASELINED — every layer-3 correction at once
============================================================================================
  3.1  THE CORRECTED COEFFICIENTS, each read back from its own module

    quantity                              unit    layer 1   corrected    change  src      how
    propeller efficiency at cruise           -     0.7200      0.7597     +5.5%  prop     BEMT blade design, converged
    BSFC at the cruise load             kg/kWh     0.3690      0.3614     -2.0%  prop     Willans line at 91% load
    accessory shaft power                    W     0.0000    345.4134            sys      190 W electrical / 0.55 chain
    store carriage drag coefficient          -     0.3635      0.3648     +0.4%  cav      layer 1 restates cav; this is cav live
    empty-bay drag, four bays              CD0     0.0021      0.0021     -0.6%  cav      already adopted by layer 1 — see U-4
    fuselage wetted area                   m^2     2.4299      2.4299     -0.0%  loft     already adopted by layer 1
      the box it replaced                  m^2     2.8290      2.4299    -14.1%  loft     the historical correction, for scale
    CD0, loaded                              -     0.0310      0.0310     +0.1%  cav+loft composed
      cav's own loaded polar                 -     0.0310      0.0341     +9.9%  cav      U-4: open bays charged under installed stores
    CD0, stores gone                         -     0.0266      0.0266     +0.0%  cav+loft composed
      cav's own empty-bay polar              -     0.0266      0.0287     +7.9%  cav      U-4: the bay penalty charged twice
    L/D max, loaded                          -    13.8416     13.8354     -0.0%  cav+loft 0.5*sqrt(1/(k*CD0))
      on layer 1's old box body              -    13.4552     13.8354     +2.8%  loft     what the real body was worth
    design cruise speed                    m/s    30.0000     26.8178    -10.6%  pd       DERIVED from V_max, not published
    MTOW                                    kg    52.2240     52.1816     -0.1%  mass     section 1 + the section 2 package

────────────────────────────────────────────────────────────────────────────────────────────
  3.2  THE ADJUDICATION — prop's radius against sys's, re-run
────────────────────────────────────────────────────────────────────────────────────────────
        step                                                         radius   source              note
    A   layer 1 as published: Breguet, eta 0.72, BSFC 0.369           294 km  pd (re-run by sys)  published
    B   sys: + the alternator charged to the crankshaft               237 km  sys                 sys PUBLISHES this
    C   prop: layer 1's coefficients, integrated not Breguet          305 km  prop                method only
    D   prop: + the alternator charged (its own list)                 219 km  prop                compare with B
    E   prop: + BEMT propeller efficiency, not 0.72                   219 km  prop                
    F   prop: + Willans-line BSFC at the actual cruise load           229 km  prop                prop PUBLISHES this
    G   the same basis as F, in this file's own integrator            221 km  mass                method check on F
    H   + sys's electrical load, not layer 1's printed list           229 km  mass+sys            345 W shaft, not 389
    I   + cav's LIVE store drag (layer 1 restates it)                 229 km  mass+cav+loft       worth little: already adopted
    J   + the MTOW this file's weight statement produces              229 km  mass                52.18 kg, not 52.22
    K   + out and back, stores released at the turn                   252 km  mass                THE PUBLISHED NUMBER
    L   K on layer 1's CONSERVATIVE BSFC 0.46, not 0.369              183 km  mass                the band's lower edge
    M   K on cav's own polar, with its bays charged twice             236 km  cav                 U-4, for scale — NOT published

    VERDICT: THIS IS NOW A CORROBORATION, NOT A CONFLICT. `prop` publishes 229 km and `sys`
    publishes 237 km — 9 km apart, 3.6%. They were far further apart when this section was
    written, and what closed the gap was not an argument: `prop`'s mission now closes at
    layer 1's DERIVED cruise speed of 26.82 m/s instead of the 30 m/s layer 1 used to
    REQUIRE and could not hold at the re-baselined mass, and layer 1 has adopted `prop`'s
    propeller efficiency and its part-load BSFC. Two modules that never spoke, on two
    different methods — `sys` closes Breguet and scales it by the shaft-power split, `prop`
    integrates the burn against a BEMT propeller map — now agree to inside four per cent.
    That is worth more as evidence than either number is on its own, and it is reported as
    such.

    WHAT IS LEFT OF THE GAP, rung by rung. The alternator is confirmed: rungs B and D are
    the two modules' own answers to the same question and differ by 18 km (7.7%), so layer
    1's un-charged 294 km is high by 19%. The BEMT propeller is worth -0 km at this cruise
    speed — essentially nothing, because the derived speed sits close to where the blade was
    trimmed — and the Willans-line BSFC +10 km. Neither module is wrong about what it
    computed; `sys` answers 'what does the alternator cost' and `prop` answers 'what do this
    engine and this propeller actually do'.

    WHAT NEITHER OF THEM DOES, and it is the whole of this file's correction. Both compute
    radius as range/2 on the loaded polar, which this aircraft does not fly: it drops 14 kg
    — 27% of its mass — at the turn and opens four cavities doing it. Integrated as two legs
    with the release between them the answer is +24 km BETTER than the range/2 convention
    (+10%), because the induced-drag saving on a leg flown that much lighter beats the
    open-bay parasite drag. The mass correction is now nearly nil — rung J is +0 km for the
    -0.04 kg this file's statement revises layer 1 by — and so is the store-drag correction
    (-0 km), because layer 1 has taken both. Rung M is the same mission on `cav`'s own
    published polar, which charges four open bays under four installed stores and the
    open-bay penalty twice again on the return leg: -16 km, 6%. It is printed for scale and
    it is NOT the published number — see U-4.

    PUBLISHED FIGURE: mission radius 252 km
      at 52.18 kg with 4.60 kg of fuel, 4 x 3.5 kg released at the turn,
      30 min on task, 15% reserve, cruise 26.82 m/s (DERIVED) at 3,000 m.
      outbound 252 km on 1.61 kg, return 252 km on 1.29 kg  (+25% more fuel for the same distance)
      total time aloft 6.02 h, cruise endurance 4.75 h.
      against layer 1's published 294 km: -14%

    BAND, NOT A POINT. Rung L is the same mission on layer 1's own conservative BSFC of 0.46
    kg/kWh instead of the 0.361 its Willans line gives: 183 km. That single assumption is
    worth 69 km — 38% — which is larger than every other correction in this table put
    together, and prop says plainly that its Willans line rests on an assumed fmep and an
    assumed placement of the manufacturer's published figure. Until there is a dyno the
    honest statement is 183-252 km, and the 252 km above is the top of it. A dyno map is the
    single highest-value test in the package: it is worth 69 km of published radius.

────────────────────────────────────────────────────────────────────────────────────────────
  3.3  THE FLIGHT ENVELOPE AT THE NEW MASS
────────────────────────────────────────────────────────────────────────────────────────────
    Everything below is the same function evaluated at 52.22 kg and at 52.18 kg,
    on the corrected polar in both columns, so the column difference is mass alone.

    quantity                                   unit    at 52.22    at 52.18    change
    wing loading                             kg/m^2       20.89       20.87     -0.1%
    stall speed, sea level                      m/s       16.72       16.71     -0.0%
    stall speed, 3,000 m                        m/s       19.40       19.40     -0.0%
    manoeuvre speed V_A (sea level)             m/s       36.30       36.29     -0.0%
    catapult exit speed, 1.2 V_s                m/s       20.06       20.05     -0.0%
    catapult kinetic energy                       J       10506       10489     -0.2%
    launch thrust at exit speed                   N       79.67       79.67     +0.0%
    static-ish launch T/W                         -        0.16        0.16     +0.1%
    climb gradient at release                     -        0.08        0.08     +0.2%
    best rate of climb, sea level               m/s        1.73        1.73     +0.2%
      at speed                                  m/s       21.39       21.38     -0.0%
    best rate of climb, 3,000 m                 m/s        0.59        0.60     +0.3%
    ceiling (RoC = 0.5 m/s)                       m        3254        3260     +0.2%
    best-range speed                            m/s       26.81       26.81     -0.0%
    best-endurance speed                        m/s       22.31       22.31     -0.0%
    specific range at best-range V            km/kg      151.68      151.76     +0.1%
    time to climb to 3,000 m                    min       46.51       46.40     -0.2%
    fuel to climb to 3,000 m                     kg        0.61        0.61     -0.2%
    mission radius, out and back                 km         252         252     +0.1%
    cruise endurance                              h        4.74        4.75     +0.1%

    ──────────────────────────────────────────────────────────────────────────────────────
    CATAPULT GATE FAILS. Layer 1 states T/W >= 0.30 at launch mass and publishes it as a
    pass. On prop's actual propeller at the 20.1 m/s exit speed the thrust is 79.7 N, T/W
    0.156 — a 48% shortfall. It already failed at 52.22 kg (T/W 0.156); the mass growth
    makes it -0% worse. prop's reading — that a static T/W gate is the wrong criterion for
    an aircraft that leaves the rail already flying at 1.2 V_s, and that the right one is a
    climb gradient at release — is sound, and on that criterion the gradient is +0.083
    against prop's proposed 0.08. But layer 1's own published gate is not met and the ledger
    must say so.

    THE CATAPULT ENERGY, and what it is now sensitive to. Launch kinetic energy goes as m x
    V_exit^2 and V_exit as sqrt(m/(S CL_max)), so it goes as m^2/S. This file used to
    publish it as the binding constraint — over layer 1's rail on a mass that was a
    kilogramme too heavy, and the kilogramme was the cross-layer double-count section 1a now
    prevents. At the corrected mass the requirement is 10,489 J against layer 1's own 10,506
    J, -0.16%, and nothing has to be bought. The exponent has not gone away though: on this
    wing the rail is reached again at 52.22 kg, only +0.04 kg away, and section 5 shows the
    not-to-exceed table allows several times that. The launcher is the first constraint the
    growth allowance breaks, which is why the requirement in section 4b is written at the
    NTE mass and not at today's.

============================================================================================
4. THE CLOSURE LOOP — is layer 2's structure still valid at this mass?
============================================================================================
  Layer 2 sized the wing at 52.22 kg. This file's statement, on
  layer 1's adopted closure package, is 52.18 kg (-0.1%). Everything
  below is layer 2's own function re-run at the second mass, with layer 2
  itself unmodified — sd.MTOW and sd.W_MASS_FRAC are substituted for the
  call and put back.

    quantity                                     unit    at 52.22    at 52.18    change
    gust load factor at V_c (15.2 m/s)              g       4.716       4.718     +0.0%
    gust load factor at V_Cmax                      g       3.286       3.288     +0.0%
    positive limit load factor                      g       4.716       4.718     +0.0%
    negative limit load factor                      g      -3.118      -3.120     +0.1%
    ultimate root bending moment                  N.m      1720.6      1719.9     -0.0%
    ultimate root shear                             N      1556.9      1556.3     -0.0%
    cap area required                            mm^2        90.4        90.4     -0.0%
      strength branch                            mm^2        60.8        60.8     -0.0%
      stiffness branch                           mm^2        90.4        90.4     -0.0%
    web thickness required                         mm       1.200       1.200     +0.0%
    tip deflection, spar re-sized                  mm       125.0       125.1     +0.1%
    tip deflection, layer 2's as-sized cap         mm       125.0       125.1     +0.0%
      against layer 2 allowable                    mm       125.0       125.0
    spar driver                                     -   stiffness   stiffness
    web driver                                      -    buckling    buckling

    THE GUST RELIEF, AND WHY THE ANSWER IS SMALL. Layer 2's positive limit is gust-critical
    at 4.716 g — it fell there from the manoeuvre minimum when the wing loading rose with
    the re-baselined mass — and it stays gust-critical at 4.718 g (gust at Vc). n at V_c
    goes 4.716 -> 4.718, in the opposite direction to the mass, because the discrete-gust
    mass parameter mu_g goes as wing loading and the alleviation factor k_g rises with it: a
    heavier aeroplane on the same wing responds LESS to the same gust. That is why the
    ultimate root moment moves -0.04% for a -0.08% change of mass rather than tracking it.
    The mass change here is small — the composed statement is a REVISION of layer 1's, not a
    stack of deltas on top of it, and section 1a is why — so the loads barely move at all.
    The mechanism is stated anyway because it is what makes the answer robust to the growth
    section 5 budgets: at the not-to-exceed mass the same relief applies.

    THE SPAR HOLDS. The cap area layer 2 sized, 90 mm^2, is still what the new mass asks for
    (90 mm^2, -0.0%), because the sizing is stiffness-driven and the stiffness criterion is
    a deflection limit that the reduced gust factor holds down. The spar is NOT the thing
    the mass growth breaks.

────────────────────────────────────────────────────────────────────────────────────────────
  4b. THE RESIZE — what it takes to put the launch energy back
────────────────────────────────────────────────────────────────────────────────────────────
    Layer 1 sizes the wing from the catapult and says so: 'launch kinetic energy goes as
    m*v_to^2 and v_to goes as sqrt(W/S)'. Composing those two gives KE = 1.44 m^2 g / (rho S
    CL_max) — the launch energy goes as m^2/S — and the wing area that holds it fixed
    therefore goes as m^2. That is layer 1's own relation and it is what is iterated below.
    The catapult is a fixed ground installation, so its energy is the constraint and the
    aeroplane is resized to it.

    The wing mass in the loop is split into the part that scales with LOAD (the 0-degree cap
    plies and the shear web, which go as n_ult*m*sqrt(S)) and the part that scales with AREA
    (skins, ribs, aileron, bondlines, paint, all at minimum gauge, which go as S). The split
    is 16.2%/83.8% and it comes from lam, by re-integration: `lam`'s own running-mass
    function integrated twice, once as built and once with the caps and the web deleted.
    That 84% area-proportional share is what makes the loop expensive — a bigger wing is
    nearly all minimum-gauge skin, and it does not shrink when the load falls. The empennage
    follows the tail volume coefficients on a fixed tail arm, so it goes as S^1.5.

    option                                            S m^2    MTOW    W/S    V_s  launch KE  vs gate
    O1  frozen wing, 4 stores, catapult as built      2.500   52.18  20.87  16.71     10,489      -0%
    O2  frozen wing, 3 stores, catapult as built      2.500   48.65  19.46  16.13      9,117     -13%
    O3  frozen wing, 2 stores, catapult as built      2.500   45.11  18.05  15.54      7,840     -25%
    O4  frozen wing, 1 store, catapult as built       2.500   41.57  16.63  14.91      6,659     -37%
    O5  wing resized to the catapult, 4 stores        2.494   52.16  20.92  16.71     10,506      +0%
    layer 1 as published, for reference               2.500   52.22  20.89  16.72     10,506      +0%

    MISSION AND BALANCE AT EACH POINT
    Each option is balanced on its OWN least wing shift, because the shift the
    closure package needed was sized at the four-store mass.
    option                                             radius  endur h   shift   CG aft  SM aft  verdict
    O1  frozen wing, 4 stores, catapult as built        252 km     4.75     3mm   37.61%   5.00%  closes
    O2  frozen wing, 3 stores, catapult as built        269 km     5.08     3mm   37.61%   5.00%  closes
    O3  frozen wing, 2 stores, catapult as built        285 km     5.39     3mm   37.61%   5.00%  closes
    O4  frozen wing, 1 store, catapult as built         299 km     5.68     3mm   37.61%   5.00%  closes
    O5  wing resized to the catapult, 4 stores          252 km     4.75     3mm   37.57%   5.04%  closes

    THE CATAPULT IS MET, AND THAT IS A CHANGE. This section used to report the launcher as
    the binding constraint, because the composed statement was +0.88 kg heavy — the
    cross-layer double-count section 1a now prevents — and launch energy goes as m^2. At the
    corrected 52.18 kg the four-store point needs 10,489 J against the 10,506 J layer 1's
    own mass implies: -0.16%. Nothing has to be bought. What the relation says instead is
    how much room there is: the frozen wing reaches layer 1's energy at 52.22 kg, which is
    +0.04 kg of growth — 0.1% of MTOW — and the not-to-exceed table in section 5 allows a
    great deal more than that. The catapult is not the constraint today and it is the first
    thing that becomes one.

    GROWING THE WING IS STILL THE WRONG DIRECTION, and it is worth saying why while the
    option is cheap rather than after it is needed. Holding the launch energy with four
    stores asks for 2.494 m^2 (-0.2%, a 4.99 m span) at 52.16 kg. The loop converges — gain
    0.35, below one — but it converges slowly and expensively, because 84% of any added wing
    is minimum-gauge skin that buys no load capability and every square metre of it is
    wetted area. On this airframe a kilogramme of growth asks for 925 cm^2 of extra wing to
    hold the launch energy, and that wing brings its own mass back into the loop. The resize
    is a contingency, not a design.

    SHEDDING LOAD IS THE OTHER LEVER, and it is the one that is free. At the frozen geometry
    the catapult launches all 4 stores inside its published energy. Two stores sit 25% BELOW
    it at 45.11 kg, and the radius goes UP to 285 km (+13%) because 7 kg have left the
    aeroplane. A four-store 26-M and a two-store 26-M are different products and that is a
    programme decision, not an engineering one — but it is now a CHOICE rather than a
    fallback, which is the difference this correction makes.

    WHAT THE PACKAGE SHOULD CARRY: the frozen geometry at 52.18 kg with layer 1's adopted
    closure package and the further 2.9 mm of wing station section 2b sizes, four stores,
    and a CATAPULT REQUIREMENT of 10,489 J at 20.1 m/s exit speed. That is -0.16% on what
    layer 1 assumed, so it is the rail the programme already believes it has — but section 5
    shows the requirement must be WRITTEN at the not-to-exceed mass and not at today's,
    because energy goes as m^2 and the growth allowance does not. The two-store variant
    stays frozen as the fallback product; it is 45.11 kg, 285 km, and it needs nothing
    bought under any growth scenario in this file.

                                       FROZEN (O1)    2-STORE (O3)
    wing area, m^2                           2.500           2.500
    MTOW, kg                                 52.18           45.11
    stores carried                               4               2
    launch energy, J                        10,489           7,840
    energy vs layer 1                        -0.2%          -25.4%
    growth to the energy gate, kg            +0.04           +7.11
    stall speed SL, m/s                      16.71           15.54
    radius, km                                 252             285
    aft static margin                        5.00%           5.00%
    wing station shift, mm                     2.9             2.9

============================================================================================
5. WEIGHT CONTROL — the budget that has to be defended during the build
============================================================================================
  Nothing in this statement has been on a scale. The difference between a
  computed mass and a weighed one is where light aircraft die, so the
  budget below is stated as NOT-TO-EXCEED per group, with a growth
  allowance that depends on how much design is behind each line.

    basis           allowance   what it means
    CALCULATED             5%   a module built it from geometry and material
    CITED                  2%   a manufacturer's published figure
    ESTIMATED             15%   a layout estimate no module has replaced
    ALLOCATED             25%   a budget line with no design behind it
    ASSUMED. The shape is conventional — allowance falls as fidelity
    rises — but the four numbers are this file's choice, not a citation.

  NOT-TO-EXCEED BY GROUP
    (the useful load carries no allowance: fuel is a tank size and the stores are a specification)
    group                    now kg   NTE kg   margin   owner
    STRUCTURE                16.024   16.826    0.801   lam / flutter
    PROPULSION                5.812    6.057    0.246   install / prop
    SYSTEMS                   5.525    6.092    0.567   dyn / sys
    RECOVERY                  3.971    4.170    0.199   rec
    LAUNCH INTERFACE          0.450    0.517    0.067   sd
    PAYLOAD PROVISIONS        1.800    2.070    0.270   cav
    USEFUL LOAD              18.600   18.600    0.000   operator
    TOTAL (MTOW)             52.182   54.332    2.150

  WHAT THE NTE MTOW COSTS AT THE CATAPULT
    launch energy at 52.18 kg (today)        10,489 J      -0% on layer 1
    launch energy at 54.33 kg (NTE)          11,372 J      +8% on layer 1
    The catapult requirement written in section 4b must therefore be specified at 11,372 J,
    not 10,489 J. Specifying the rail at today's mass buys a launcher with zero growth
    margin on an airframe whose statement is 15% un-designed by mass. Energy goes as m^2, so
    the 4% of allowed growth is 8% of launcher.

  THE LARGEST LINE IN THE STATEMENT, AND WHAT IS NOW BEHIND IT
    the old SKIN-ONLY bound this file used to publish:
      lam's shell laminate, areal mass             1.716 kg/m^2   (0.99 mm of face, 4.01 mm core)
      x loft's triangulated wetted area            2.430 m^2
      = fuselage SHELL alone                       4.169 kg
    lam's DESIGNED fuselage, 13 items            6.533 kg   +57% on the bound
    layer 1 restates it as                         6.654 kg   +1.9%
    the four heaviest items lam builds:
      shell (sandwich, full wetted area)            3.968 kg   loft wetted area 2.312 m^2 x 1.716
      firewall (E-glass + CRES barrier)             0.686 kg   4.99 kg/m^2 over 1376 cm^2
      centre keel web                               0.563 kg   frame laminate over the bay length
      wing-root joint pads (4, in the carry-through)  0.324 kg   28-ply pad-up, 4 pads
    THE FINDING THIS FILE USED TO CARRY HERE IS CLOSED. It said the fuselage was the largest
    un-sized line in the statement and that a skin-only bound already exceeded its
    allocation. `lam` has since built the fuselage properly — 13 items, 6.533 kg — and layer
    1 carries it. The bound was -36% out, low, which is the direction a skin-only bound must
    be out in and is the reason it was published as a bound rather than an estimate. What is
    left un-designed is now 5.17 kg — the RF mast cluster, the avionics box, the release
    gear, the catapult shoe, the propeller and the alternator — and not one of them is a
    structural item. R-MASS-1 is rewritten accordingly.

  THE PLAN
    R-MASS-1: TRACK STATIONS, NOT ONLY KILOGRAMMES. The not-to-exceed table above allows
    2.15 kg of growth. The CG envelope allows 0.225 kg of it at the empennage on layer 2's
    neutral point and 0.000 kg on cav's — between one and two orders of magnitude less. Mass
    is not the binding budget on this aeroplane and has not been since the wing station was
    reopened; BALANCE is. Acceptance: every weight-report line carries a station as well as
    a mass, and the monthly report prints the aft static margin, not only the total.
    R-MASS-2: Weigh every part at first article and re-run this file with the weighed masses
    substituted for the computed ones. The basis column exists so that this is a
    substitution, not a rewrite. 5.17 kg — 15% of the empty mass — has no design behind it
    at all, and the largest single such line is 'release gear, 4 bays (latches, ejectors)'
    at 1.80 kg.
    R-MASS-3: Monthly weight report against the NTE table above, one owner per group as
    listed. A group over its NTE is a programme issue at the next review, not a note in a
    file.
    R-MASS-4: No mass may be added without naming the group it comes out of, the station it
    sits at, and the catapult energy it adds. Every kilogramme is 402 J of launcher at this
    mass, and the rail is reached at 52.22 kg — +0.04 kg away, well inside the NTE. The
    launcher is not the constraint today and it is the second one to break.
    R-MASS-5: Freeze the two-store variant as the fallback product. It is 45.11 kg, it
    launches 25% inside the published energy, and it is the configuration that needs nothing
    bought under any growth scenario in this file.
    R-MASS-6: RE-RUN THIS FILE WHENEVER LAYER 1 ADOPTS ANYTHING. The defect this revision
    fixes was not a wrong number, it was a stale assumption about what the upstream
    statement contained, and it survived a cross-audit because both files were individually
    right. `selfcheck()` now fails loudly on it. Acceptance: `python3 fischer26m_mass.py` is
    in the build gate, and a failure of the adoption guard is a blocking finding, not a
    warning.

============================================================================================
6. UPSTREAM FINDINGS — defects found while running the other modules
============================================================================================
  Nothing outside this file is edited. Each item names the file, what it
  does, and the number this file computes in its place. One of them is
  CLOSED: it was real, it was reported, and the owning module has since
  fixed it. It is kept so the closure is visible. The last entry is not
  a defect at all but a requirement this file's own numbers raise.

  U-1  fischer26m_sd.py, sd.vn_diagram(m, rho)
       vn_diagram() computes the gust load factors at the mass it is GIVEN but returns n_pos
       = sd.N_LIMIT_POS and n_neg = sd.N_LIMIT_NEG, which are module constants evaluated
       once at import at 52.22 kg. Called off-design — which is the only reason to pass it a
       mass — it returns a stale limit load factor alongside fresh gust factors, and the two
       disagree. At 52.18 kg the returned n_pos is 4.716 g and the correct value is 4.718 g,
       a -0.0% error in the conservative direction. Layer 2 itself never calls it off-design
       so nothing published is wrong; this file does, and `vn_limits()` applies layer 2's
       own combination rule at the new mass instead. Fix: return the max/min computed inside
       the function rather than the module constants.

  U-2  fischer26m_sd.py, sd.W_MASS_FRAC  —  CLOSED, was a finding
       The spanwise inertia relief is W_MASS_FRAC = pd.WING_STRUCT_MASS/MTOW = 0.1405. This
       file used to report that as understated, because layer 1's wing was a 9.85 kg
       three-row budget with nothing built up behind it. Layer 1 has since re-baselined:
       WING_STRUCT_MASS is now `lam`'s ply-built box plus `dyn`'s aileron servos plus the
       aileron balance lead, 7.340 kg, and the same three lines of THIS statement come to
       7.336 kg — a difference of 4 g, 0.06%. The finding is closed. What remains is a
       definition trap this file had to fall into first: W_MASS_FRAC counts the WHOLE wing,
       so substituting the ply-built BOX alone (6.890 kg) understates the relief by the
       servos and the lead. `wing_group_mass()` is what is substituted now, and it is read
       off the statement rather than assembled by hand. The ultimate root moment at 52.18 kg
       is 1720 N.m against 1721 N.m at layer 1's mass, -0.0%, and NOT the -0.1% that scaling
       the mass alone would give.

  U-3  fischer26m_pd.py, the catapult gate
       pd.propulsion_report() states 'Catapult gate is T/W >= 0.30 at launch mass' and
       prints a table of static thrusts from an actuator-disc match that passes it. On
       `prop`'s actual blade at the 20.1 m/s exit speed the thrust is 79.7 N and T/W is
       0.156 — the gate fails at layer 1's OWN mass, before any of this package's growth.
       `prop` reports this and argues the gate is the wrong criterion; that argument is
       sound and is not the point. The point is that layer 1 publishes a pass against a gate
       it does not meet.

  U-4  fischer26m_cav.py, cav.drag_polar_corrected()  —  OPEN, and it
       is the loaded drag polar this package could not settle
       `cav.drag_polar_corrected(state='loaded')` builds the loaded polar as
       pd.drag_polar(..., stores=False) plus a built-up installed-store term. When `cav` was
       written, layer 1's stores=False branch was a CLEAN airframe. Layer 1 has since
       ADOPTED cav's own finding F-04 and that branch now carries pd.CD_BAY_OPEN = 0.00210
       and loft's SWET_RECESS_OPEN = 0.5141 m^2. So cav's loaded polar charges four OPEN
       CAVITIES on four bays it then fills with stores, and the wetted area of the recesses
       those stores are plugging. Loaded CD0 0.03412 against 0.03104 — +9.9% — and L/D max
       13.20 against 13.84. In the empty-bay state the same adoption bites harder: cav adds
       4*dCD0 = 0.00209 on top of a clean polar that already contains pd.CD_BAY_OPEN =
       0.00210, and those two ARE the same number to three figures. The open-bay penalty is
       counted exactly twice on the return leg: 0.02866 against 0.02657, +7.9%. Fix: build
       state='loaded' on stores=True and subtract nothing, and build state='empty_bays' on
       stores=False and ADD nothing, since layer 1 now carries cav's own figure. Worth -16
       km of published radius.

       THIS SETTLES THE LOADED DRAG POLAR, which the design report lists as the one
       genuinely unresolved disagreement in the package and assigns to this file. Layer 1
       computes CD0 0.03102 and L/D 13.84; this file used to publish 0.0341 and 13.20. LAYER
       1 IS RIGHT and the difference was never a modelling disagreement: 0.00210 of it is
       the double-charged bays, 0.00085 is the double-charged recess wetted area, and the
       cooling and protuberance terms that scale off the clean total carry the rest. What
       remains once those are removed is +0.00003 in CD0 — +0.09% — which is `cav`'s LIVE
       installed-store coefficient (0.3648) against the 0.3635 layer 1 restated from it, and
       that is a rounding, not a disagreement. The polar this file publishes from here on is
       layer 1's build-up with cav's live store term: CD0 0.03104, L/D 13.84 loaded. NOTHING
       in it is a third polar and nothing in it is tuned.

  U-5  fischer26m_loft.py, loft._layer1_geometry()  —  DEAD HOOK
       `loft._layer1_geometry()` substitutes pd.SWET_FUSE, pd.D_FUSE_EQ and pd.L_FUSE so
       that layer 1's drag build-up can be run on the real body. Layer 1 no longer reads any
       of those three in `drag_polar()`: it has adopted loft's own figures as SWET_BODY
       2.4299 m^2, D_BODY_EQ 0.3904 m and L_BODY 2.7674 m and reads those instead. The
       context manager is therefore a NO-OP, and every caller that used it to produce a
       'layer 1 box' comparison — this file included — was silently comparing layer 1 with
       itself. The comparison is restored here by `_l1_box_geometry`, which patches the
       names layer 1 actually uses: on the old box body the loaded L/D max is 13.46 against
       13.84 on the lofted one, so loft's geometry was worth +2.8% of cruise L/D. Fix: have
       `_layer1_geometry` set SWET_BODY / D_BODY_EQ / L_BODY, or delete it now that layer 1
       carries the numbers.

  R-MASS-CG  fischer26m_pd.py, WING_X_SHIFT — a REQUIREMENT, not a defect
       Layer 1 sizes its 35 mm wing shift on `cav`'s vortex-lattice downwash gradient — the
       pessimistic end of the neutral-point band — and rounds 33.1 mm up to 35 mm of layout.
       On the composed statement the aft static margin at that station is 4.59% on cav's
       gradient against the 5% gate, and 6.71% on layer 2's. ACCEPTANCE: either a further
       2.9 mm of aft wing station (38 mm total, 5.9% of root chord), or 86 g of ballast at x
       = 0.10 m, or a tunnel or panel-method determination of the downwash gradient that
       retires the band. The third is the one worth buying: the band is 25% wide in de/da
       and 2.13% of MAC wide in neutral point, which is more than the entire margin under
       discussion.

============================================================================================
7. ASSUMPTIONS — every number in this file that is neither derived nor cited
============================================================================================

  * balance-horn arm, BALANCE_ARM — NO LONGER AN ASSUMPTION OF THIS FILE
      100 mm ahead of the hinge line, IMPORTED as pd.BALANCE_HORN_ARM. `flutter` sizes the
      balance lead in the surface NOSE at 0.15 c_s and `dyn` at 0.60 c_f; neither is a
      layout, and this file chose 50 mm and then published 100 mm as fix F2. Layer 1 has
      ADOPTED F2, so the arm is now layer 1's and is imported rather than re-chosen — sizing
      the lead here on the old arm while layer 1 carries it on the new one would put 0.59 kg
      of lead into the statement that the aeroplane does not have. What IS still assumed is
      that a 100 mm horn is buildable at each surface: the fixed-surface cove is 13-62 mm,
      so all three horns are EXTERNAL and streamlined, not internal, and their own drag and
      mass are not in this statement.

  * alternator specific power, ALT_SPECIFIC_W_PER_KG
      300 W/kg installed, including rectifier and regulator, applied to the 134 W of rating
      `sys` adds over layer 1's 250 W. No alternator has been selected. The mass is 0.45 kg
      and it is the only line in the statement this file invents.

  * recovery-system station
      `rec` places its thirteen items at its own arms, for a system centroid of 1.120 m.
      Layer 1 carries the same converged masses at `loft`'s PACKED stations for a centroid
      of 1.183 m and says in its own note that the conservative one is used. The composed
      statement here keeps rec's itemisation and TRANSLATES the group onto layer 1's
      station, which is +0.064 m aft — the unfavourable direction for the aft CG limit this
      whole file is fighting, and taken deliberately for that reason. What is still assumed
      is that either station is right: `loft` has not been re-run against `rec`'s actual
      pack volume, and until it is, the true centroid is somewhere in that 64 mm band.

  * the loaded drag polar adopted here
      Layer 1's own component build-up with `cav`'s LIVE installed-store coefficient
      substituted for the value layer 1 restated from it, and NOTHING added for open bays
      under installed stores. That is a JUDGEMENT about which of two sibling modules is
      right, not a computation: see U-4, where the double charge in
      `cav.drag_polar_corrected()` is quantified term by term. It is adopted because the
      arithmetic is unambiguous — pd.CD_BAY_OPEN and cav's four-bay figure are the same
      number — but `cav` has not been re-run and does not agree with this file until it is.
      The underlying cavity coefficient is still an estimate and the completion ledger's
      'cavity C_d from CFD or a tunnel run' remains the required test.

  * mission structure
      start/taxi/launch 0.10 kg, 30 min on task, 15% reserve — all three are layer 1's,
      carried unchanged so that the radius ladder in section 3 compares like with like. The
      ground allowance in particular is a flat allocation in layer 1 and `prop` computes it
      from a stated ground run; the difference is inside the method noise and is visible as
      rung F -> G.

  * service-ceiling definition, ROC_CEILING
      0.5 m/s. Neither layer 1 nor layer 2 defines a ceiling, so one is defined here. It is
      the usual light-aircraft value; a different choice moves the altitude, not the
      comparison between the two masses.

  * growth allowances, GROWTH_ALLOWANCE
      5 / 2 / 15 / 25 per cent on CALCULATED / CITED / ESTIMATED / ALLOCATED. The shape is
      conventional — allowance falls as fidelity rises — but the four numbers are this
      file's convention, not a citation, and the not-to-exceed table and the catapult
      specification both scale with them.

  * resize mass model
      In the resize only, the wing mass is split into a load-scaling part (n_ult*m*sqrt(S))
      and an area-scaling part (S), and the empennage follows the tail volume coefficients
      as S^1.5 on a fixed tail arm. The split is 16.2% load / 83.8% area and it is MEASURED
      from `lam` by re-integrating its own running-mass function with the caps and the web
      deleted — but the SCALING EXPONENTS are classical, not computed, and a resized wing
      has not been laid up. The resized point is therefore a sizing result, not a design.

  * resized-geometry balance
      The static margin quoted for the resized-wing option is first-order: the MAC and the
      wing's own arm follow the new planform and the tail volume coefficients are held so
      the neutral point stays at the same MAC fraction, but no equipment has been re-packed
      into a longer fuselage and `loft` has not been re-run. It is used only to reject that
      option, which it does by a wide margin.

  * the two stores retained in the reduced load-out
      The forward pair, at layer 1's own forward store arms, because they are abreast and
      the lateral balance closes. The aft pair would move the loaded CG aft and worsen the
      very limit section 2 is fighting.

    Everything else in this file is imported from the module that computed it, or is
    arithmetic on such imports. There is no mass literal here that is not in the list above.

============================================================================================
8. SUMMARY — what this module changes about the aeroplane
============================================================================================

  THE CORRECTION THAT MATTERS
      this file was carrying 1.026 kg twice — the elevator and rudder servos and the
      alternator upgrade, both of which layer 1 has since ADOPTED into rows this file was
      still reading as un-revised — and subtracting a 0.150 kg wiring allowance layer 1 had
      already taken out. Net +0.876 kg of MTOW and +3.07% of MAC on the aft CG limit.
      Section 1a replaces the assumption with a decomposition of layer 1's own rows and
      selfcheck() asserts the null revision reproduces pd.MTOW and sd.CG_FWD/CG_AFT exactly,
      so the next upstream adoption stops this file instead of being published as growth

  MTOW
      52.224 kg -> 52.182 kg (-0.08%). The composed statement is a REVISION of layer 1's,
      item by item: 8 of 22 parts are layer-3 items layer 1 already holds, and the whole
      revision is -0.042 kg

  EMPTY MASS
      33.624 -> 33.582 kg; the empty fraction is 64.4% of MTOW. 5.17 kg of it (15%) is still
      an estimate or an allocation, and none of that is structure any more — `lam` now
      closes the fuselage too

  CG ENVELOPE
      26.75% to 38.06% MAC. CLOSES on layer 2's neutral point (44.77% MAC): static margin
      18.02% forward, 6.71% aft against a 5%-35% band. MISSES on cav's (42.65% MAC): 4.59%
      aft, 0.41 points short. A further 2.9 mm of wing station closes both ends and is
      written up as R-MASS-CG; it is a layer-1 layout change and is not taken here

  LAYER 2'S SPAR
      valid. The limit load factor is gust-critical at 4.718 g and layer 2's 90 mm^2 cap is
      still what the mass asks for (90 mm^2). U-2 — that layer 2's inertia relief came off a
      wing budget nothing had built — is now CLOSED: pd.WING_STRUCT_MASS and this
      statement's wing group agree to 4 g

  MISSION RADIUS
      252 km, in a 183-252 km band set entirely by an un-measured BSFC. `prop` publishes 229
      km and `sys` 237 km — 3.6% apart on two unrelated methods, which is a CORROBORATION
      and is reported as one. The +24 km this file adds is the out-and-back integration with
      the store release at the turn, which neither of them does

  THE LOADED DRAG POLAR
      SETTLED, in layer 1's favour. CD0 0.03104 and L/D 13.84 loaded, against layer 1's
      0.03102 / 13.84 — +0.09%. The figure this file used to publish (0.0341) came from
      `cav.drag_polar_corrected()`, which charges four OPEN CAVITIES on the four bays it
      then fills with stores, and charges the open-bay penalty twice again on the return
      leg, because layer 1 has since adopted cav's own F-04 into the clean polar cav builds
      on. U-4

  THE CATAPULT
      MET, and that is a change. 10,489 J at 52.18 kg against the 10,506 J layer 1's own
      mass implies — -0.16%. It was published as the binding constraint and it was the
      double-count talking. What is left is the headroom: the frozen wing reaches layer 1's
      energy at 52.22 kg, +0.04 kg away. Layer 1's own T/W >= 0.30 launch gate still fails,
      at layer 1's own mass, on prop's actual blade — U-3

  WHAT RUNS OUT FIRST
      the BALANCE, not the mass. The composed statement can absorb 0.225 kg more at the
      empennage before layer 2's aft gate is lost on the handbook neutral point and 0.000 kg
      on cav's, while the not-to-exceed table allows 2.15 kg of growth. No weight-control
      plan that tracks kilogrammes alone sees that coming, which is why section 5 tracks
      stations too

  THE RESIZE
      not needed at this mass, and kept as the contingency it now is. Holding the launch
      energy with four stores asks for 2.494 m^2 (-0.2%) at 52.16 kg. The two-store variant
      stays frozen as the fallback product: 45.11 kg, 285 km, 25% inside the rail

============================================================================================
selfcheck: PASS
============================================================================================
```

</details>

*Related:* [26-M Preliminary Design](/chapters/fischer26m-preliminary-design.html) · [26-M Structures and Dynamics](/chapters/fischer26m-structures-dynamics.html) · [26-M Flight Dynamics](/chapters/fischer26m-flight-dynamics.html) · [26-M Production Package](/chapters/fischer26m-production-package.html) · [Fischer 26-M](/chapters/fischer26m.html) · [Honesty Standard](/chapters/honesty-standard.html)

*Chapter nav:* ← Prev: [26-M Production Package](/chapters/fischer26m-production-package.html) · Next →: [Build: 26-M](/chapters/fischer26-build-mothership.html)
