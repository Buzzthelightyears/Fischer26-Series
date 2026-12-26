# HANDOVER: porting the 26E's revision 8–11 changes onto the Fischer 26E-LE (2026-11-02)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

This is the response to `HANDOVER-2026-11-02-fischer26-family-port.md`. It records, change by change, what was
ported from the 26E's revision 8–11 engineering package (`fischer26e_engineering_11b.zip`) onto the 26E-LE,
what re-derived, what was decided per the target, what did **not** port, and what does not close on this airframe.

The one rule the handover set — **copy the code, never the numbers** — was held: every ported module computes
its figures from the 26E-LE's own layers 1–2 and its layer-3 siblings through imports, and the hygiene tests
(`test_no_duplicated_constant_literals`, `test_no_literal_shadows_an_upstream_constant`) still guard it. No 26E
aircraft number (65.08 kg, 12S20P, 1.595 h, the 3,200 m station) survives into a 26E-LE page.

And the same sentence the family carries, at the end: **nothing in this port has been flown, simulated or measured.**

---

## 1. What was ported (6 of the 8 modules, plus the verification layer)

| 26E module | → 26E-LE | class | status |
|---|---|---|---|
| `nav` (rev 8) | `fischer26ele_nav.py` + page | B/C | ported; the image-referenced chain (§3b) and the mesh/Starlink/geolocation sections (§4, §5, §7) dropped — see §3 |
| `wind` (rev 8) | `fischer26ele_wind.py` + page | B | ported; the orbit upstream finding re-derives against the composed station |
| `modes` (rev 8) | `fischer26ele_modes.py` + page | A/B | ported; the mast-stow interlock and the payload interlocks added, the Starlink rows gone |
| `ftp` (rev 8) | `fischer26ele_ftp.py` + page | A/B | ported; G2 is the cell measurement, G8 adds the payload integration; the EW flight test is the integrator's |
| `icd` (rev 8) | `fischer26ele_icd.py` + page | — | rebuilt from the 26E-LE's owners; no turret/Starlink/radio-tier/ardu rows carried |
| `cell` (rev 11) | `fischer26ele_cell.py` + page | B | ported; the mesh burst dropped (no `relay`); the fade finding is sharper (no budget against the floor) |
| claims (rev 8–11) | 6 `LE_*` claims in `provable_claims.py` | — | second implementations, re-pinned on the 26E-LE's layers 1–2, all VERIFIED |
| tests (rev 8–11) | `TestRevision8Port`, `TestCellMeasurementPort` in `test_26ele.py` | — | ported with the LE symbol names |
| `requirements_register.py` | ported with the `fischer26ele_` prefix | A | writes `out/26ELE-REQUIREMENTS.md`; `--check` for orphans |
| `cell_bench_reduce.py` | copied verbatim (cell-agnostic, the 26E-LE flies the same frozen cell) | — | its synthetic-file test ports |

Twelve new source files (6 modules + 6 generators), six new pages, six re-pinned claims, two new test classes, the
register and the reducer. The frozen parent (`FROZEN-26E-MANIFEST.txt`, 17 files) is untouched; the first build
gate and `TestFrozenParent` still pass on a byte-for-byte parent.

## 2. What did NOT port, and why (the handover's class C)

Two whole modules were **not** built, by design rule D7 (the RF payload is a physical subsystem only; no module
computes gain, EIRP, J/S, jamming or DF range or accuracy, pointing or tracking):

* **`aj` (anti-jamming, rev 9/10).** The 26E's `aj` puts a jammer into the *mesh* link budget — the ground hop,
  the air-to-air hop, the sectored pod antennas, the second radio, the jammer located by two nodes. On the 26E-LE
  the mesh is the payload (`msh` books it as mass, power, heat and a MAVLink stream; D7 gives it no link budget),
  so those sections have no model to run on. The parts of `aj` that ARE platform items — the aircraft's own GNSS
  CRPA under a jammer, and the 915 MHz C2 link's jam tolerance — are kept where they belong: the GNSS J/S table is
  in `nav` §3c (the aircraft's own receiver), and the C2 link's margin is `sys`'s already. A standalone
  `fischer26ele_aj.py` would either duplicate those or compute payload performance, so it was not built.
* **`hard` (the hardened ISR configuration, rev 10).** The 26E's `hard` carries the `aj` fit (the mesh antennas,
  the second radio) and re-converges the aircraft on it. On the 26E-LE the airframe is frozen and the launcher
  ceiling is fixed, so there is no re-convergence to run; the fit's two platform items that matter for navigation
  (the GNSS CRPA and a nadir navigation camera) are carried into `nav` as the chain the aircraft needs and the
  requirement to adopt them (R-NAV-LE-6, R-NAV-LE-8). The silent-sortie profile is `modes`' EMCON-0/SILENT
  command. A standalone `hard` would re-converge a frozen airframe and price RF mitigations (D7), so it was not built.

Within `nav`, the class-C sections the handover flagged were dropped with a stated dependency, not hidden:
§3b (image-referenced fixes with the turret) — **no gimballed camera, no `isr`**; §4 (mapping geolocation) — no
mapping product on this aircraft and the payload's own geolocation is out of scope; §5 (the mesh with a navigation
error) — **no `relay`**; §7 (Starlink under denial) — the terminal left with the payload swap.

## 3. Decisions taken per the target (the handover's §5)

* **The aircraft carries no navigation camera.** Layer 1 fits none (the turret left with the payload swap). So
  under GNSS denial the 26E-LE's position is **dead reckoning** — 19.9 km 1-sigma at the station's end — and the
  recovery zone is 43.5 km, not a point. The VIO chain (`nav` §3a) is computed for the nadir camera of the
  hardened fit and is a **requirement to adopt** (R-NAV-LE-8), not a capability the aircraft has. This is the
  sharpest finding of the port and it is stated in the nav summary, R-NAV-LE-7/8 and the F6 flight-test phase.
* **The hold bank is derived, not the 26E's 45°.** `wind` on the 26E found the downwind bank wanted 48° at the
  hold limit and opened the orbit to stay inside an ASSUMED 45°. On the 26E-LE `ops`'s stall-limited bank at the
  station speed (~43°) is **below** 45°, so `BANK_HOLD_MAX_DEG` is derived from `ops.PHI_MAX_DEG`, not assumed.
* **The rally policy's energy is against `fcs`'s bingo home, not `ardu`'s 600 s RTL.** The 26E-LE has no `ardu`
  module; `fcs` §7 holds a reserve to fly the 8 km home. The no-RTL policy spends that reserve on the
  station-to-rally leg instead. The ArduPilot rows `nav`/`modes` issue are a **specification for a parameter file
  that does not exist** (R-MODES-LE-7).
* **The climatology placeholder is re-stated for 850 hPa**, the 26E-LE's 1,000 m AGL station (the 26E's was
  650 hPa); R-WIND-LE-2 runs ERA5 with `--level 850`.
* **EMCON is the payload's power state**, layer 1's table (EMCON-0 to EMCON-3), selected by command; what the
  payload radiates in each is the integrator's (D7).

## 4. What does NOT close on this airframe

* **The station is under the page floor at full cell delivery.** The composed aircraft holds 3.38 h against the
  3.42 h floor (R-mass-LE-5, an owner-accepted deviation that predates this port). The ported `cell` makes this
  sharper than the 26E's: the 26E had a +3.0% fade budget against its requirement; the 26E-LE has **none** — the
  floor needs more than the pack carries at the cell's full announced energy, so the fade budget against the
  requirement is negative and every cycle of fade only widens it. The cell measurement (`cell`, R-CELL-LE-1/2/3)
  is now the gate on whether the cell even delivers the announcement.
* **No navigation under denial without the camera** (above). Until R-NAV-LE-8 is decided the rally point is a
  43.5 km region.
* **No parameter file, no Lua, no HIL.** `modes`/`nav` specify the rows; nothing is written or flown
  (R-MODES-LE-1 to -7). There is no `fischer26ele_ardu` module.
* **The orbit's own bank cost is not in the station books** (`wind` §8 UPSTREAM FINDING): the 20° orbit's load
  factor costs ~12 min that `ops`/`mass` book as level flight, which widens the already-negative floor gap.
* **The two un-ported modules** (`aj`, `hard`) mean the anti-jamming and hardened-configuration analyses exist for
  the family only on the 26E; on the 26E-LE their platform content lives in `nav`/`modes`/`sys` and their payload
  content is out of scope (D7).

## 5. The gates

Run from the package root, in order (`RUN-AND-VERIFY.md`):

```sh
sha256sum -c FROZEN-26E-MANIFEST.txt     # gate 0: 17 x OK (parent untouched)
python3 build_all.py                     # 26 modules + 26 pages
python3 test_26ele.py                    # regression suite, with the two new port classes
python3 provable_claims.py --check       # 126 claims (120 + 6 ported), all VERIFIED
python3 audit_crosscheck.py              # cross-module audit
python3 requirements_register.py --check # the R-id register, orphan check
```

The standalone runs of all six ported modules pass their self-checks, all six pages generate, and
`provable_claims.py --check` reports all 126 claims verified. `26ELE-BUILD-STATE.md` (revision 5) is written from
the `build_all.py` run, not from this document.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
