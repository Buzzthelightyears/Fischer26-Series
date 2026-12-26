---
id: "audit-26e-design-report"
title: FISCHER 26E — DESIGN REPORT (revision 3)
cluster: TRANSPARENCY
source: /audits/26e-design-report.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.7E", "audit-26e-completion", "audit-26e-cross"]
influences: []
status: reference
trl: null
---

# Fischer 26E — design report (revision 3)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The document to read first. It states what the aircraft is, how the package
arrived at it, what still fails and by how much, which tests buy the most, and
what this package is and is not.

Every number below comes from a module that computes it, and the module is named.
Where two modules disagree, the adjudication in `26E-CROSS-AUDIT.md` (revision 3)
is cited as A-n. The completeness ledger is `26E-COMPLETION-STATUS.md`.

**The short version.** The F.7E encyclopedia describes a 29 kg aircraft holding
4 h at 3,200 m AGL. That aircraft cannot be built: with every build-up in the
sizing loop, 4 h closes only at 150.7 kg. The operator set the requirement to
**1.5 h** (clear air, ISA day), adopted the night-NIIRS-6 turret and, in
revision 3, asked for a **5% design margin**. Iterated until layer 1 and the
composed weight statement agree, the 26E is a **61.57 kg** aircraft (`mass`
composes 61.61 kg) on a **4.45 m², 6.67 m** wing with a **2.76 m** pod, a
**12S18P** silicon-anode pack and a motor of **1.32×** the U11's power. It holds
**1.60 h** on station: the requirement by **+0.10 h (6.1 min)** and the 1.575 h
design point by +0.027 h. The cell it depends on has not been measured.

**State of the package as this was written:**

* `build_all.py` — **exit 0. 34 steps, 34 OK: 17 modules, 17 pages, 1,668 s**, every
  `selfcheck()` PASS.
* `test_26e.py` — **51 tests, OK, exit 0** (determinism, source hygiene, cross-module
  consistency, selfchecks, pages, the ledger, the licence).
* `provable_claims.py --check` — **175 / 175 verified**, 58 declared snapshots of
  layer-3 outputs, all re-pinned on the revision-3 aircraft.
* `audit_crosscheck.py` — **53 checks, 3 live contradictions, 50 clean** (rev 2: 20
  live; v1: 42 of 43). Exit 0 by convention: a FAIL is a finding, not a crash.

---

## 1. How the package got here

| Revision | Requirement | MTOW | What it showed |
|---|---:|---:|---|
| F.7E table | 4 h | 29 kg | leaves 8.3 kg for everything that is not pack; the payload alone is 6.6 kg (R-PD-MASS); cruise inside the stall margin at altitude (R-PD-VC) |
| Rev 1, layer 1 | 4 h | 44.22 kg | a fixed point exists only on an announced Si-anode cell (R-PD-CELL) |
| Rev 1, composed by `mass` | 4 h | 55.24 kg | the layer-3 build-ups add 25%; 2.33 h; aft static margin −6.25% |
| Re-baseline at 2.0 h | 2.0 h | 58 → 74 → 90 kg | three passes, still growing |
| Rev 2, frozen | 1.5 h | 62.16 kg | converged 5 of 5; met 1.5 h with no margin; 20 live contradictions |
| **Rev 3, frozen** | **1.5 h, sized to 1.575 h** | **61.57 kg** (`mass` 61.61) | converged 5 of 5; +0.10 h over the requirement; 3 live contradictions |

Revision 3 made four operator decisions and closed the cross-audit items that
decided the requirement:

* **Endurance margin.** The pack is sized for `pd.T_ONSTATION_DESIGN` = 1.5 h ×
  1.05. The requirement stays 1.5 h and now says **in clear air, ISA day**
  (A-24).
* **Cold corner.** −40 °C is the static air temperature **at station altitude**
  (`pd.DT_COLD`, ISA−30.95 K). The ground cold soak runs at −40 °C at the field
  (`pd.DT_COLD_GROUND`). A-25 closed.
* **One propulsion chain (A-48).** Layer 1 and `mass` both fly `prop`'s cruise
  motor and ESC efficiencies (0.923 × 0.980), cited in layer 1. The U11-class
  model survives only in the climb. `prop`'s own chain gives 1.605 h, `mass`'s
  1.602 h.
* **One mass statement (A-14).** `mfg`'s BOM is `mass`'s composed statement row
  for row. The keel (A-8), the ring frames (A-9), the pod shell area (A-10) and
  the propulsion bus (A-45) each have one owner.

The margin cost less than it looked: the cited cruise drive is 5% cheaper than
the U11 model it replaced, so the aircraft came out 0.58 kg **lighter** than
rev 2 while carrying the margin.

Three defects in the verification layer's reach were found and fixed on the way,
all by the package's own cross-checks:

* `pd.size_design()` reported "no fixed point" whenever its relaxed iteration ran
  slow; the claims ledger's bisection closed the same maps. It now brackets and
  bisects. The F.7E's 4 h closes at 150.7 kg (2.46× the design aircraft) and the
  P45B design mission at 129.1 kg (2.11×): fixed points, but not aircraft this
  programme builds.
* `fcs` integrated turbulence on a 600-point grid that stepped over the lightly
  damped phugoid (ζ ≈ 0.006) and read the open-loop pitch rate 16% high. It now
  uses `dyn`'s 3,000-point grid, which agrees with 48,000 points to 0.02%.
* `ops`'s own descent integrator could chase a floating-point residue forever on
  its last step. It now lands the last step exactly.

Layer-1 stations follow `loft` (A-51): the recovery row sits at the canopy,
airbag and crush-block split `loft` packs, not at the bay alone. That moved the
row's centroid 220 mm forward and the wing root to **1.300 m**; the pack now
packs at layer 1's station to the millimetre.

## 2. What the aircraft is

| | |
|---|---|
| MTOW (full set) | **61.57 kg**; composed by `mass` 61.61 kg (+0.1%, inside its 2% band) |
| Wing | 4.45 m², span 6.67 m, AR 10, SD7062, 3.43 kg/m² as `lam` lays it; root LE 1.300 m |
| Pod | 2.76 m; the N6 ball does not retract (A-50) |
| Pack | 12S18P, 216 cells, 15.39 kg module, 4,230 Wh usable |
| Motor / prop | 1.32× U11 power, 32 in three-blade pusher, cruise drive 0.923 × 0.980 (`prop`) |
| Cruise | 20.05 m/s TAS at 3,700 m, L/D 14.90, 132 W hotel, 1,258 W at the pack |
| On station | **1.602 h** (layer 1 and `mass`); 1.605 h on `prop`'s own chain |
| Growth margin | +1.66 kg to the requirement, +1.21 kg to the launcher's 6 g, +0.43 kg at the tail to the balance gate (`mass` NTE) |
| Balance | aft margin +7.07% on layer 1, **+6.43%** governing as composed (gate 5%) |
| Envelope | V_D 24.05 m/s EAS; limit +4.54 g, gust-critical |
| Launch | 3.00 m stroke, 4.65 m rail; corner **5.89 g** peak, 6.78 bar, gradient 0.110 (`ops`); shoe 5.33 kN ultimate on that peak (`sd`, A-28) |
| Recovery | 60.9 m² cross, 4 reefed stages, 625 mm airbag for the proud ball, 411 m upset floor (`rec`) |

## 3. What revision 3 closed

The cross-audit went from **20 live contradictions to 3** (53 checks).
Closed in code: A-3 (tail row arm), A-8 and A-9 (keel and frames, one owner),
A-10 (pod area on `loft`'s mesh), A-14 and A-42 (one mass statement; ATP-22
passes at 4,092 Wh against 4,230), A-16 (on station at the composed mass,
+0.10 h), A-24 and A-25 (the requirement's qualifier and the cold corner),
A-28 (shoe on the corner peak), A-44 (`lam`'s root lug in `sd`), A-45 (one bus
owner), A-48 (one chain), A-49 (the roll crossover on the wing-mode band),
A-50 (no retract, one flag), A-51 (stations), A-52 (one pack conductance). The
ESC half of A-46 closed: one loss model, junction 109.7 °C against 110 °C (0.3 K to spare).

## 4. What still fails, and by how much

| Item | Requirement | Computed | Owner |
|---|---:|---:|---|
| Hot-field climb, motor winding: `install` vs `prop` model | 150 °C | **159 °C vs 129 °C**; `install` derates to 79 A of 81 A | A-46 |
| Power-on trim step (tail in the wake) | 2° | **2.95°** (upper bound) | A-39 |
| Unit cost | €25–45k (F.7E) | **€58.4–142.0k** first unit | A-41 |
| Hot and high station (1,500 m field, ISA+35) | 1.5 h | **1.43 h** | `pd`, `env` (published corner) |
| Arctic mountain station (1,500 m field, same −40 °C air) | 1.5 h | **1.50 h, just below** | `env` (published corner) |
| In icing cloud | clear air only | **1.02 h** if entered | `env`, R-OPS-16 |
| Spiral mode | T₂ ≥ 20 s | **6.4 s**, held by `fcs` | `dyn` |
| Rail-exit crosswind | 8 m/s | **3.5 m/s** (trained rail) | `sd`, `ops` |
| Catastrophic failure rate | 10⁻⁶/FH | **4.1 × 10⁻³/FH** | `sys` |
| Night NIIRS 7 | per F.7E | **not reachable** (6.6 through 300 mm) | `isr` |

The hot-and-high and arctic-mountain corners are outside the requirement as the
operator wrote it (ISA day, design field). They are published so the operator
can decide whether they belong inside it; the 5% margin does not cover them.

**The three that matter.** The motor winding at the hot-field climb depends on
which thermal model is right, and only a dyno run settles it (A-46). The tail
sits in the pusher's wake and the trim step exceeds its budget on an upper-bound
model (A-39). The first tight gate on growth is balance: 0.43 kg added at the
tail takes the aft margin under 5%.

## 5. The cheapest tests that remove the largest uncertainties

1. **The Si-anode cell on a bench** at +25, −20 and −40 °C. The aircraft exists only
   on its announced 372 Wh/kg; on the cited P45B the design mission closes at
   129 kg.
2. **A motor on a dyno** that meets R-PD-MOTOR, run hot: it settles A-46.
3. **Weigh a laid-up wing panel and a pod section.** The wing is 25% of MTOW.
4. **Power-on/off trim test** (A-39).
5. **GVT**: it gates the roll law's post-GVT band (R-FCS-2) and the notch.
6. **Torsion test on the boom tube**, **recovery drop test** (R-REC-1),
   **icing tunnel**.

## 6. What must happen before the next revision

Run the motor dyno and pick one winding model (A-46); run the power-on trim test
(A-39); decide whether the hot-and-high and arctic-mountain corners belong in the
requirement; if weight grows at the tail, move the pack aft (the 5% gate has
0.43 kg of tail growth before it goes).

## 7. What this package is, and is not

A preliminary/detail-design analysis at TRL 2: seventeen executable modules, pure-
stdlib Python, deterministic, each ending in a self-check and publishing its
assumptions, requirements, upstream findings and a convergence table against the
snapshot layer 1 carries; a claims ledger that recomputes 175 numbers by a second
route; a cross-audit that re-tests 53 adjudicated questions.

It is not a substantiation: nothing has been measured. It is not a CAD model or a
drawing set. It does not cover RF emission budgets, threat or survivability
assessment, or flight software. Where it disagrees with the F.7E pages, the pages
should change; the numbers they should carry are in §2 and §4.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
