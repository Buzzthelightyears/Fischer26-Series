# Fischer 26E — Build and Regression State (revision 3)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

**VERIFICATION RECORD.** All four gates were run to completion, in order, against the
tree delivered in this package, after the final freeze.

**Snapshot:** 2026-09-29 UTC, Python 3.11, one run per gate: build → tests → claims → audit.
**Package:** 17 analysis modules + 17 page generators plus the verification layer.

**Design baseline in force (revision 3, frozen):** 1.5 h on station in clear air on an
ISA day, pack sized for 1.575 h (+5%); cold corner −40 °C static at station altitude;
N6 turret, no retract; MTOW **61.573 kg** (`mass` composes 61.611 kg, 5 of 5
convergence rows inside tolerance); S 4.45 m², span 6.67 m, pod 2.76 m, wing root LE
1.300 m, 12S18P (4,230 Wh usable), R-PD-MOTOR 1.32× U11, cruise on `prop`'s motor ×
ESC 0.923 × 0.980; **1.602 h** on station.

---

## 1. The four commands

| Gate | Command | Result |
|---|---|---|
| Build | `python3 build_all.py` | **OK — exit 0. 34 steps, 34 OK, 0 FAILED, 1,668.3 s.** All 17 module self-checks PASS; 17 pages written. |
| Tests | `python3 test_26e.py` | **OK — exit 0. Ran 51 tests in 1,038.2 s.** |
| Claims | `python3 provable_claims.py --check` | **OK — exit 0. 175 / 175 verified**; 58 declared snapshots (`--snapshots` exit 0). |
| Audit | `python3 audit_crosscheck.py` | **exit 0. 53 checks, 3 live contradictions, 50 clean**, 127 s. |

### 1.1 Build detail

| Module | Status | Runtime | Listing | Self-check |
|---|---|---:|---:|---|
| `fischer26e_pd.py` | OK | 17.00 s | 24,973 B | PASS |
| `fischer26e_sd.py` | OK | 6.84 s | 11,880 B | PASS |
| `fischer26e_isr.py` | OK | 34.13 s | 35,816 B | PASS |
| `fischer26e_lam.py` | OK | 7.58 s | 43,453 B | PASS |
| `fischer26e_mass.py` | OK | 95.38 s | 38,785 B | PASS |
| `fischer26e_prop.py` | OK | 25.55 s | 66,561 B | PASS |
| `fischer26e_rec.py` | OK | 32.81 s | 30,843 B | PASS |
| `fischer26e_sig.py` | OK | 85.84 s | 24,339 B | PASS |
| `fischer26e_sys.py` | OK | 83.47 s | 43,020 B | PASS |
| `fischer26e_dyn.py` | OK | 19.35 s | 29,958 B | PASS |
| `fischer26e_flutter.py` | OK | 29.09 s | 23,219 B | PASS |
| `fischer26e_install.py` | OK | 31.66 s | 30,836 B | PASS |
| `fischer26e_env.py` | OK | 33.09 s | 32,139 B | PASS |
| `fischer26e_fcs.py` | OK | 102.74 s | 51,059 B | PASS |
| `fischer26e_loft.py` | OK | 62.22 s | 29,530 B | PASS |
| `fischer26e_ops.py` | OK | 89.75 s | 37,166 B | PASS |
| `fischer26e_mfg.py` | OK | 83.85 s | 55,945 B | PASS |

All 17 page generators OK. `loft` also writes `out/26e_loft.obj`, `out/26e_sections.dxf`,
`out/26e_ga_3view.svg`, `out/26e_inboard.svg`, `out/26e_station_offsets.txt`.

### 1.2 Determinism

`TestDeterminism.test_every_module_is_byte_reproducible`: 17 / 17 identical on a second
run. `test_provable_claims_is_reproducible` passes. The audit ran twice byte-identical.

## 2. Everything still failing, classified

Nothing fails a gate. The aircraft's open items are published, not suppressed:
**3 live cross-module contradictions** (`26E-CROSS-AUDIT.md` revision 3: A-39, A-41,
the motor half of A-46) and the requirement-level corners in `26E-DESIGN-REPORT.md` §4.
The frozen aircraft meets 1.5 h by 0.102 h.

## 3. What changed in this release

* **Revision 3** (`briefs/REBASELINE-3.md`): the pack sized for 1.5 h + 5%; the
  requirement stated in clear air on an ISA day; the cold corner defined (`pd.DT_COLD`,
  `pd.DT_COLD_GROUND`); `sd` on `lam`'s root lug and the corner-peak shoe load
  (`sd.A_RAIL_SHOE`, `sd.P_SHOE_ULT`); layer-1 stations from `loft`, including the
  recovery row's split; cruise on `prop`'s cited drive (`pd.ETA_M_CRUISE_CITED`,
  `pd.ETA_ESC_CRUISE_CITED`). Re-converged against `mass` to 5 of 5.
* **Layer-3 modules** (the rev-3 wave): `lam` owns the keel; `install` cites `env`'s
  conductance and sizes the heatsink on `prop`'s ESC loss; `sys` no longer sizes the
  propulsion bus and publishes a band-consistent roll crossover; `isr` owns the turret
  flag; `rec` adopts the proud-ball bag; `mass` flies `prop`'s motor and ESC; `mfg`'s BOM
  is the composed statement.
* **Defects found by the verification layer and fixed:** `pd.size_design()` now
  brackets and bisects slow maps instead of reporting "no fixed point" (claims ledger);
  `fcs` integrates turbulence on `dyn`'s grid (its 600 points read q_rms 16% high);
  `ops.descent_own()` lands its last step exactly (it could loop forever); `loft`'s
  layer-1 arms carry the split recovery centroid.
* **Test suite:** unchanged. One run failed on the name rule (layer 1 had named its
  snapshot of `prop`'s efficiencies with `prop`'s own names); layer 1 renamed them
  `*_CITED`.

## 4. Reproducing this

```sh
python3 build_all.py && python3 test_26e.py && \
python3 provable_claims.py --check && python3 audit_crosscheck.py
```

About 50 minutes on two cores. Stdlib only.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
