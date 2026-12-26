---
id: "audit-26e-completion"
title: FISCHER 26E — COMPLETION STATUS (revision 3)
cluster: TRANSPARENCY
source: /audits/26e-completion.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.7E", "audit-26e-cross", "audit-26e-design-report"]
influences: []
status: reference
trl: null
---

# Fischer 26E — what is complete, what is not (revision 3)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Percentages are **fraction of the engineering effort to a first flight article**,
weighted by effort, not by page count. They are estimates and deliberately
conservative: an item is "complete" only if a competent outside engineer could
act on it without asking a question.

Revision 1 covered layers 1–2 and the first layer-3 round and found that the
aircraft layer 1 froze did not close. Revision 2 re-baselined to the operator's
1.5 h and the N6 turret, carried every layer-3 build-up into layer 1 and
converged, at zero margin, with 20 live contradictions. **Revision 3 gives the
aircraft margin and one set of books**: the pack is sized for 1.5 h + 5%, the
requirement is stated in clear air on an ISA day, the cold corner is defined,
one mass statement and one propulsion chain carry the verdict, and layer 1's
stations are `loft`'s. The aircraft holds **1.60 h** against 1.5 h.

## Where the package stands

| | Start | After L1 | After L2 | After L3 (rev 1) | Rev 2 | **Rev 3** |
|---|---:|---:|---:|---:|---:|---:|
| **Whole package** | ~10% | ~38% | ~50% | ~64% | ~70% | **~73%** |

**The four gates, as run for this release** (full record in `26E-BUILD-STATE.md`):

* `build_all.py` — **exit 0. 34 steps, 34 OK: 17 modules, 17 pages, 1,668 s**, every
  `selfcheck()` PASS.
* `test_26e.py` — **51 tests, OK, exit 0** (determinism, source hygiene, cross-module
  consistency, selfchecks, pages, the ledger, the licence).
* `provable_claims.py --check` — **175 / 175 verified**, 58 declared snapshots of
  layer-3 outputs, all re-pinned on the revision-3 aircraft.
* `audit_crosscheck.py` — **53 checks, 3 live contradictions, 50 clean** (rev 2: 20
  live; v1: 42 of 43). Exit 0 by convention: a FAIL is a finding, not a crash.

## The aircraft, and how it got here

| | F.7E table | Rev 1 composed | Rev 2 (frozen) | **Rev 3 (frozen, converged)** |
|---|---:|---:|---:|---:|
| Requirement | 4 h | 4 h | 1.5 h | **1.5 h, clear air, ISA day; sized to 1.575 h** |
| MTOW | 29 kg | 55.24 kg | 62.16 kg | **61.57 kg** (`mass` 61.61) |
| Wing | 1.95 m² | 3.30 m² / 5.74 m | 4.50 m² / 6.71 m | **4.45 m² / 6.67 m** |
| Pod | — | (1.88 m, loft) | 2.80 m | **2.76 m** |
| Pack | 3,340 Wh | 12S24P, 5,640 Wh | 12S18P, 4,230 Wh | **12S18P, 4,230 Wh** |
| On station | 4 h | 2.33 h | 1.50 h (zero margin) | **1.60 h** (+0.10 h) |
| Aft static margin | — | −6.25% | +7.0% (governing +6.7%) | **+7.07%** (governing +6.43%) |
| Motor | — | U11 class | 1.34× U11 power | **1.32× U11 power** |
| Wing root LE | — | 0.70 m | 1.34 m | **1.300 m** |

Revision 3 is lighter than revision 2 while carrying 5% more station time. The
reason is A-48: the U11-class motor model layer 1 used in cruise cost about 5%
more power than `prop`'s motor and ESC model at its trim point. With one chain
the loop re-converged on a 0.05 m² smaller wing. The iteration history is in
`briefs/REBASELINE-3.md` and pd's docstring.

## By discipline

| Discipline | Rev 2 | **Rev 3** | What changed, and what is still missing |
|---|---:|---:|---|
| Configuration & geometry | 80% | **84%** | Layer 1's stations are `loft`'s (A-51): avionics, recovery bay, dome, and the recovery row split between the bay, the belly airbag and the crush block. Pack station 0.545 m in both. The N6 does not retract; one flag (A-50). Open: no CAD. |
| Volume & packaging | 74% | **78%** | Keel and frames have one owner each (A-8, A-9). Open: the 5 mm foam is volume-limited by the bay width (`env`). |
| Aerodynamics | 77% | **78%** | Pod area on `loft`'s mesh (A-10). Open: the tail sits in the pusher's wake, trim step 2.95° on an upper bound against 2° (A-39); no tunnel. |
| Energy, cell and pack | 70% | **76%** | 5% design margin; 1.602 h on one chain; ATP-22 passes at the BOM (A-42). Open: the Si-anode cell is quote-only and unmeasured; on the P45B the design mission closes only at 129 kg. |
| Propulsion | 80% | **83%** | One cruise chain in layer 1, `mass` and `prop` (A-48); one ESC loss model (junction 109.7 °C vs 110). Open: the winding at the hot-field climb, `install` 159 °C vs `prop` 129 °C against 150 (A-46); no dyno. |
| Flight envelope | 82% | **82%** | V-n on the frozen aircraft: +4.54 g limit, gust-critical. Standard day only. |
| Structures | 76% | **80%** | `sd` carries `lam`'s 5.93 mm root lug (A-44) and sizes the shoe on the corner peak, 5.33 kN ultimate (A-28). Open: no coupon cut. |
| Laminates & materials | 66% | **67%** | Keel is `lam`'s. 426 coupons specified, none cut. |
| Mass properties | 80% | **86%** | One statement: `mfg`'s BOM equals `mass`'s composed rows (A-14). Converged 5 of 5. Growth margins published: +1.66 kg to the requirement, +1.21 kg to the launcher, +0.43 kg at the tail to the balance gate. Nothing weighed. |
| Stability & control | 78% | **80%** | Governing aft margin +6.43%; tail row arm from `dyn` (A-3). Open: spiral Level 3 (6.4 s, held by `fcs`). |
| Flight control | 64% | **68%** | Roll crossover and `sys`'s ASE ceiling agree on the wing-mode band (A-49); turbulence integrated on `dyn`'s grid (the 600-point grid read q_rms 16% high). Open: the post-GVT band gates the roll law (R-FCS-2); no software. |
| Aeroelasticity | 66% | **67%** | Re-run on the frozen aircraft; tail-on-booms margin +102% on `lam`'s tube. Open: the tube's G is predicted, not measured; no GVT. |
| Recovery | 74% | **77%** | One turret choice (no retract) and a 625 mm bag that holds the proud ball clear (A-50). Open: the reefed cross-canopy law has no source (drop test R-REC-1). |
| ISR payload | 70% | **71%** | N6 on this aircraft; night NIIRS 6. Open: turret jitter (R-ISR-1). |
| Vehicle systems | 66% | **70%** | `sys` no longer sizes the propulsion bus (A-45); harness composed on `install`'s bus. Open: catastrophic rate 4.1 × 10⁻³/FH against 10⁻⁶ (SORA route). |
| Environment | 66% | **74%** | Cold corner defined (A-25): 1.62 h with heaters at the adopted corner; requirement in clear air (A-24); install cites `env`'s pack conductance (A-52). Open: arctic mountain station just below 1.5 h; iced sortie 1.02 h if entered. |
| Operations | 70% | **71%** | 24 h overwatch: 4 aircraft, 6 packs, 3 chargers, 86 kWh, 47 L of fuel a day (clear air). `ops`'s descent integrator could loop forever on a floating-point residue; fixed. |
| Signatures | 46% | **46%** | Re-run on the frozen aircraft. Scope unchanged. |
| Manufacturing & cost | 54% | **58%** | BOM row for row on the composed statement; ATP-22 +138 Wh at the BOM. Open: first unit €58.4–142.0k against the F.7E's €25–45k (A-41); no CAD, no quote. |

**The finding that runs across the table.** The 26E exists at 1.5 h with a
measurable margin, but only on a cell nobody has measured, and its tightest
growth gate is balance, not energy.

## Outstanding, in dependency order

1. **Settle the hot-climb winding model** (A-46): a motor meeting R-PD-MOTOR on a
   dyno, hot (R-INSTALL-6).
2. **Power-on trim test** (A-39).
3. **Decide the corners**: whether hot-and-high (1.43 h) and arctic-mountain
   (1.50 h, just below) belong inside the requirement.
4. **The measurements**: the Si-anode cell on a bench (R-PD-CELL); the boom
   tube's shear modulus; the GVT; the recovery drop test; the icing tunnel; the
   coupon programme; a weighed wing panel and pod section.

## Known limits of this assessment

**The percentages are judgement, not measurement.** A straight average of the
nineteen rows is 73.5%; the published ~73% is that figure rounded down.

**Nothing in this package has been measured.** Not a cell, not a coupon, not a part
on a scale, not a shaker, not a drop, not a flight.

**The margin is 5% on the requirement, on the design day.** It does not cover a
hot-and-high field or an arctic mountain station; those are published corners.

Everything labelled "complete" is complete *at preliminary- or detail-design
fidelity*: the method is appropriate, the inputs are stated, and the result can be
re-derived by running the file.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
