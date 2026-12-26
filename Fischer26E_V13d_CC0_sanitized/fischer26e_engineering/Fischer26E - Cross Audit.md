---
id: "audit-26e-cross"
title: FISCHER 26E — CROSS-MODULE AUDIT AND ADJUDICATION (revision 4)
cluster: TRANSPARENCY
source: /audits/26e-cross-audit.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.7E", "audit-26e-completion"]
influences: []
status: reference
trl: null
---

# Fischer 26E — cross-module audit, revision 7 (numbers re-run on the revision 7 aircraft; text below is the revision 6 adjudication)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


**Revision 7 re-run:** 58 checks, 3 live, 55 clean, the same three (C-39 trim step 2.29° + 0.44° thrust line = 2.74°; C-41 first unit €60.3–141.9k; C-46 winding 151 °C / 134 °C). The avionics bay (R-ENV-11/12) is an `env` finding with its own claims (`E26_BAY_*`), not an adjudicated contradiction.

**Verdict (revision 6): 58 checks, 3 live, 55 clean.** Revision 6 re-converged the aircraft on Tier B8
(65.05 kg, `mass` composes 65.05 kg, 5 of 5 rows inside tolerance, 4.70 m², 12S20P), derived the glide-down from
the polar and closed five of revision 4's eight live items. The three that remain are the physics the package cannot
settle by calculation: **A-39** (power-on trim step 2.32° + thrust line 0.45° = 2.76° against 2.0°, an upper
bound on `dyn`'s wash), **A-41** (first unit €60.2–141.6k against the F.7E page's €25–45k: the page should change) and **A-46** (motor winding at
the hot-field climb 151 °C on `install`'s model, 134 °C on `prop`'s, limit 150 °C; a dyno run decides).

## 0. Revision 6 adjudications

| A-n | Rev 4 | Rev 6 | How |
|---|---|---|---|
| A-15 | live (residue) | **clean** | `rec` re-converged at 65.08 kg suspended; recovery row 7.255 vs 7.288 kg inside the 0.145 kg convergence band and the audit tolerance |
| A-18 | live (residue) | **clean** | layer 1's chain 1.599 h, `mass`'s full chain 1.597 h, `prop`'s 1.600 h: the 0.03 h chain gap of revision 4 is 0.003 h |
| A-39 | live | **live** | 2.76° against 2.0°; unchanged physics |
| A-41 | live | **live** | €60.2–141.6k against €25–45k |
| A-46 | live (motor) | **live (motor)** | 151 °C vs 134 °C against 150 °C; ESC junction 107 °C on both loss models |
| A-51 | live (residue) | **clean** | layer 1's dome and recovery bay stations are `loft`'s (`pd.DOME_FWD_OF_ROOT_TE`, `pd.REC_BAY_X_AFT_TE`); the pack no longer sits at the forward end of the run (x 0.600 m) |
| A-53 | live (residue) | **clean** | `pd.CAT_PEAK_TO_MEAN` 1.0878 = `ops`'s |
| A-55 | clean | **clean** | C-55 rewritten for rev 6: `pd`'s radio row equals `sys`'s `manet_B8` item at the 12 V rail, the avionics row carries 0.258 kg and the BOM's 26E-705 is the same radio |
| A-56 | live | **clean** | `sys` owns the sky fraction and the availability rule; the cone is the cited 55°; R-SYS-7's bank limit (43.5°) is the bank at which 50% (ASSUMED) of the above-mask sky remains. C-56 rewritten to test that `relay` imports it |

Also closed in revision 6: the SITL descent finding is booked (`pd.descent_glide`), and `pd.ETA_PROP_CRUISE` is `prop`'s 0.7878.
ArduPilot SITL is not installed here: the descent leg is derived, not flown.

## 0. Revision 4 adjudications

| A-n | Rev 3 | Rev 4 | How |
|---|---|---|---|
| A-15 | clean | **live (residue)** | `rec` converged on 63.42 kg suspended, the aircraft composes 63.03 kg: recovery system 7.176 vs 7.151 kg (25 g against the 5 g audit tolerance; inside `rec`'s band) |
| A-18 | clean | **live (residue)** | at layer 1's 63.39 kg, layer 1's chain 1.632 h, `mass`'s full chain 1.600 h. **1.600 h governs**: margin +0.100 h. At the composed 63.03 kg, 1.621 h |
| A-39 | live | **live** | trim step 2.34° + thrust line 0.46° = 2.79° against 2.0° on `dyn`'s upper-bound wash (η_t 1.41); a power-on trim test decides |
| A-41 | live | **live** | first unit €58.7–142.7k against the page's €25–45k; the page should change |
| A-46 | live (motor) | **live (motor)** | winding at the hot-field climb: `install` 151 °C, `prop` 133 °C, limit 150 °C. ESC junction 108 °C on both loss models (limit 110). A dyno run decides (R-INSTALL-6) |
| A-51 | clean | **live (residue)** | layer 1's bay 4 mm forward of `loft`'s (band 25 mm) puts layer 1's dome on the recovery hatch by 2 mm; `loft` moves it clear. And the pack sits at the forward end of `loft`'s feasible run (x 0.550 m), so `loft` cannot hold layer 1's CG: +1.5 mm aft (+0.22% MAC, inside the 2% design margin). `loft`'s selfcheck now accepts that case only at the run's end and prints it as an UPSTREAM FINDING |
| A-52 | clean | **clean** | `install`'s cited conductance re-pinned to `env`'s on the 12S19P pack (0.821 W/K); it was the rev-3 18P figure |
| A-53 | clean | **live (residue)** | rail peak/mean: layer 1 cites 1.0883, `ops` gives 1.0879 at 63.39 kg. The W/S rule is not binding (14.11 vs design 13.83 kg/m²) |
| A-54 | new | **clean** | identification set: `pd.ID_SET_MASS` = `sys.ID_SET_KG` = 0.3219 kg |
| A-55 | new | **clean** | layer 1's relay (17.33 W) and identification (3.84 W) hotel rows equal `sys`'s load items; station hotel 155.33 vs 155.34 W |
| A-56 | new | **live** | Starlink Mini field of view: `sys` ASSUMED a 50° half-cone; the spec sheet gives 110° (55°). Worse, `sys`'s R-SYS-7 "bank ≤ 15°" has no geometric basis: a 25° satellite is outside either cone level, and comes into view only on the LOW wing past a 15° (cited cone: 10°) bank. Owner `sys`: adopt the cited cone, take R-SYS-7's availability from `relay` §3.5's sky fraction, and let `relay` import the cone |
| A-57 | new | **clean** | the burst at the WOT climb, end of discharge: 4.28 A per cell against 12 A |
| A-58 | new | **clean** | ArduPlane AIRSPEED_MIN 16 ≥ 15.42 m/s EAS, AIRSPEED_MAX 21 ≤ 21.72; RTL_ALTITUDE 290 m above `rec`'s 283 m cruise floor and CHUTE_ALT_MIN 0, so the planned release is never inhibited |

**Found in SITL, published, not yet in the loop:** The SITL sortie found that the 26E cannot glide down at `pd.DESCENT_RATE` (4 m/s, ASSUMED). It has no drag device, and its clean glide sinks 1.34 m/s at cruise speed and 1.92 m/s at V_Cmax (`pd.drag_polar` at 3,700 m). ArduPilot's TECS holds cruise speed at idle, so the descent from 3,200 m took 39.5 min (1.23 m/s) where `ops` books 13 min, and drew 147 Wh where `pd` books 35 Wh. On `pd`'s books the extra 112 Wh is 5 min of station: 1.600 h becomes about 1.51 h, a margin of under 1 min. In the same sortie the climb drew 1,669 Wh against the 1,880 Wh `pd` books, so the flown mission still closed: 1.5 h held, landing 0.7 Ah above the battery-low threshold. The sortie cycle grows about 26 min and `ops`'s fleet stays at 4 per station (2.54 becomes about 2.9 committed at 0.75 availability). For a flying mast the slow glide is still relay time, because relay transmit is on in descent. A DO_CHANGE_SPEED to V_Cmax for the descent leg halves the penalty. Owners: `pd` (derive the descent from the polar), `ops`, `ardu`.

**Found while building revision 4 and fixed:** the SITL flight model drew
turbulence with one 533 m scale length at every height, a 30-s correlated downdraft
near the ground that put the turbulence run into the ground on its takeoff climb.
`sim26e.py` now uses MIL-HDBK-1797's height-dependent Dryden scales (L_w = h below
1,000 ft). The flight model is outside the gates; the fix is recorded in
`ardupilot/sitl_results.json`.

---

# Revision 3 (kept for the record)

**Verdict: 20 live contradictions → 3** (53 checks, 50 clean). The three still
live are A-39 (power-on trim step), A-41 (unit cost against the F.7E page) and
the motor half of A-46 (hot-climb winding temperature). Each needs a test or a
decision outside the code.

**What changed since revision 2.** The operator sized the pack for 1.5 h + 5%,
stated the requirement in clear air on an ISA day, and defined the cold corner as
−40 °C static at station altitude (`briefs/Fischer26E - Rebaseline 3.md`). Every live item was
handed to its owning module; the loop was re-converged. The frozen aircraft is
**61.57 kg** (`mass` composes 61.61 kg, 5 of 5 convergence rows inside tolerance),
4.45 m², wing root 1.300 m, 12S18P, **1.602 h** on station.

`audit_crosscheck.py` changed where a check still tested a rev-2 symbol or a
superseded option; each check still asks the question it asked:

* **C-25** tests one cold-corner definition (`pd.DT_COLD` gives −40 °C at station,
  `env` runs on it) and the requirement at it, instead of layer 1's heater-free
  figure against `env`'s.
* **C-28** compares `sd.P_SHOE_ULT` (new module-level symbol, the corner peak) with
  `ops`'s rail peak; `ops` no longer reconstructs a sea-level-mean shoe load.
* **C-29** tests the adopted bag (`rec.AIRBAG_H0_ADOPTED`, proud ball), not the
  rejected retract bag.
* **C-44** tests `sd.T_ROOT_LUG` against `lam`'s lug; `sd.T_FITTING` now covers
  only the other bolted fittings.
* **C-50** tests one turret flag across `isr`, `rec` and `loft`, the pod-depth
  verdict, and a bag sized on the flag.
* **C-48**'s note records that layer 1 and `mass` fly the same cited cruise drive.

## 0. Revision 3 adjudications

| A-n | Rev 2 | Rev 3 | How |
|---|---|---|---|
| A-3 | live | **closed** | `pd.TAIL_ROW_ARM_FRAC` 0.934 from `dyn`'s distributed centroid |
| A-8 | live | **closed** | the mount row is `lam`'s keel + `install`'s hardware; `mfg` carries the same |
| A-9 | live | **closed** | the pack-bay frames are `lam`'s, inside the pod row, counted once |
| A-10 | live | **closed** | `lam` builds the pod on `loft`'s wetted fraction |
| A-14 | live | **closed** | `mfg`'s BOM is `mass`'s composed statement row for row: 61.611 = 61.611 kg |
| A-16 | live | **closed** | 1.602 h at the composed mass, +0.102 h over 1.5 h |
| A-24 | live | **closed** | layer 1's requirement reads "in clear air, ISA day"; `ops` owns R-OPS-16 |
| A-25 | live | **closed** | one cold corner; `env` with heaters 1.620 h at it. The mountain station in the same air holds 1.50 h, just below: a published corner, not a contradiction |
| A-28 | live | **closed** | `sd` sizes the shoe on the corner peak, 5.33 kN ultimate, equal to `ops`'s |
| A-39 | live | **live** | trim step 2.47° + thrust line 0.47° = 2.95° against 2.0° on `dyn`'s upper-bound wash (η_t 1.41); a power-on trim test decides |
| A-41 | live | **live** | first unit €58.4–142.0k against the page's €25–45k; the page should change |
| A-42 | live | **closed** | ATP-22 passes at the BOM mass: 4,092 Wh needed, 4,230 usable |
| A-44 | live | **closed** | `sd.T_ROOT_LUG` is `lam`'s 5.93 mm lug |
| A-45 | live | **closed** | `sys` no longer sizes the propulsion bus; `install` owns it (AWG 4, 1.139 kg) |
| A-46 | live | **live (motor)** | ESC closed: one loss model, junction 109.7 °C against 110 °C. Winding at the hot-field climb: `install`'s two-resistance model 159 °C, `prop`'s rating-anchored node 129 °C, limit 150 °C; `install` derates to 79 A of 81 A. A dyno run decides (R-INSTALL-6) |
| A-48 | live | **closed** | layer 1 cites `prop`'s cruise motor × ESC (`pd.ETA_M_CRUISE_CITED` × `pd.ETA_ESC_CRUISE_CITED`); `mass` 1.602 h, `prop` 1.605 h |
| A-49 | live | **closed** | `sys.WC_MAX_OK` is band-consistent (5.81 rad/s) and agrees with `fcs`'s design law |
| A-50 | live | **closed** | no retract; `isr` owns the flag, `rec` and `loft` import it; the bag holds the proud ball |
| A-51 | live | **closed** | layer 1's stations are `loft`'s, including the recovery row's canopy/airbag/crush-block split; pack 0.545 = 0.545 m |
| A-52 | live | **closed** | `install` cites `env`'s adopted conductance (0.777 W/K) |

**Found while re-converging**, outside the 53 checks, and fixed in code:

* `pd.size_design()` reported "no fixed point" when its relaxed iteration ran out
  of steps on slow maps; the claims ledger's bisection closed them. It now
  brackets and bisects: the F.7E's 4 h closes at 150.7 kg, the P45B design mission
  at 129.1 kg.
* `fcs` integrated turbulence on a 600-point grid that missed the phugoid peak
  (ζ ≈ 0.006) and read open-loop q_rms 16% above `dyn`; it now uses `dyn`'s grid.
* `ops.descent_own()` could loop forever on a floating-point residue at its last
  step; it now lands the step exactly.
* Residual, not fixed: `mass`'s rejected "U11" chain now equals its full chain in
  cruise, because layer 1's `electric_power_for` flies the cited drive; the U11
  model survives only in the climb.

Everything below is the revision-2 record, unchanged, for the history of each
adjudication.

---

# Fischer 26E — cross-module audit, revision 2 (final freeze)

**What changed since revision 1.** The package was re-baselined, converged and then
frozen (commit "FINAL FREEZE: 1.5 h, 62.16 kg, converged 5/5"; `briefs/Fischer26E - Rebaseline 2.md`;
the "RE-BASELINE 2" docstring and section 4 of `fischer26e_pd.py`). The operator made
these decisions:

* **The requirement.** **1.5 h on station** (v1 4 h; 2.0 h diverged 58 → 74 → 90 kg).
* **The turret.** The **N6**.
* **Wing loading.** W/S is bounded by `ops`'s 3.00 m-stroke rail at the hot-high corner.
  `ops`'s peak-to-mean is read as a ratio of **load factors**: the mean acceleration is
  `CAT_G_MAX / CAT_PEAK_TO_MEAN − sin 10°` of rail elevation, a correction the claims
  ledger found. The design sits at `WS_DESIGN` = 0.98 × `WS_RULE`: rule 14.12, design
  13.83, frozen 13.81 kg/m².
* **The motor.** **R-PD-MOTOR** at constant power loading (factor 1.34).
* **Servo power.** **R-SYS-16** is adopted.
* **The wing root.** x **1.34 m**.

The frozen aircraft:

* **MTOW 62.155 kg**, composed by `mass` at **62.206 kg**;
* S 4.50 m², span 6.71 m, pod 2.80 m, 12S18P;
* **1.500 h** on station on layer 1's chain (**1.499 h** on `mass`'s full chain at the
  composed mass);
* governing aft SM **6.66 %**;
* `mass` reports 5 of 5 convergence rows inside tolerance.

The loop limit-cycled on discrete choices and was relaxed to this point. **Its
endurance margin is zero.**

**Method, unchanged in kind.** All seventeen modules were re-run standalone (all exit 0)
and every `RE-BASELINE 2 CONVERGENCE`, `UPSTREAM FINDING` and `CROSS-MODULE FINDING` item
outside tolerance or FAILED was collected. `audit_crosscheck.py` was then brought onto
the re-baselined symbols. Each of C-1..C-43 still asks the question it asked in v1.
Renamed rows are looked up by prefix. New keyword arguments are used as the owner
intended: `pd.endurance_at(h_agl=)` and `pd.launch_case(h=, dT=)`. Where a consumer now
binds the owner's symbol, the check follows the bound symbol (`sys.WING_F1_HZ`,
`sys.PACKS_FIELD`, `fcs.H_DEPLOY_MIN`). Ten checks were added (C-44..C-53); **C-53** is
pd's launcher inputs (stroke, rail elevation, peak-to-mean) against `ops`.

One convention is new. Where layer 1 carries a layer-3 owner's snapshot, a check of that
snapshot against its owner uses the **owner's published convergence band**, imported:

* `mass.CONV_TOL_MTOW_FRAC` for C-1;
* `dyn.TOL_TAIL_ROW_X` for C-3;
* `prop.CONV_TOL_T_FRAC` for C-48.

Where a loose band could hide a gate, a separate check tests the gate (C-16, C-42, C-47).

The rest of the convention is unchanged:

* PASS means the two sides agree; FAIL means the contradiction is live.
* The script exits 0 whatever the FAIL count.
* Modules are discovered by glob.
* Every value comes from an import or a source line, and no `main()` is called.
* The output is deterministic: two runs gave byte-identical output.
* Runtime is **90 s**.

## 0. Verdict

**Live contradictions: 42 → 20.**

* The re-baseline and freeze closed **30 of v1's 42**.
* **12 v1 items are still live**: A-3, A-8, A-9, A-10, A-14, A-16, A-24, A-25, A-28,
  A-39, A-41 and A-42.
* **Eight contradictions found in this revision are live**: A-44..A-46 and A-48..A-52.
* **Two new checks pass**: A-47, the launch gate at both masses (narrowly), and A-53,
  pd's launcher inputs against `ops`.
* **53 checks run: 33 PASS, 20 FAIL.**

**Three v1 items re-opened on the final freeze.** A-16 and A-42 had closed on the
pre-freeze aircraft; A-3 is back outside dyn's band.

* **A-16.** The composed aircraft holds **1.499 h** against 1.5 h. Its growth margin is
  **−0.02 kg**: a 4-second shortfall, but the aircraft is sized with zero margin.
* **A-42.** At `mfg`'s BOM mass ATP-22 fails by **106 Wh** (1.43 h).
* **A-3.** Layer 1's tail row sits **33 mm** aft of `dyn`'s centroid, outside dyn's 25 mm
  band. The static margin still holds.

**What the freeze did close.** The fixed point (5/5 rows), static margin, launch at the
composed mass (5.880 g), recovery, modes, loop margins and the launcher inputs all hold.
**But the aircraft is now frozen with no endurance margin. Every live contradiction that
touches mass or propulsion energy decides whether it meets its requirement.**

### The five contradictions that now matter most

**1. The frozen aircraft meets 1.5 h only on layer 1's own mass, and the BOM misses it
(A-14, A-16, A-42; A-8, A-10, A-45).**

* **Layer 1.** pd holds exactly 1.500 h.
* **`mass`.** At the composed **62.206 kg** it holds **1.499 h**, with no growth margin.
* **`mfg`.** The BOM is **63.363 kg** (+1.157 kg). There the aircraft holds **1.43 h**,
  the pack fails ATP-22 by 106 Wh, and the corner launch peaks at **5.984 g** of 6.0.
  That gap is 87 % of the launch margin.
* **Where the gap comes from:** lam's keel (+0.410, A-8), sys's bus (+0.392, A-45),
  loft's pod area (+0.302, A-10) and env's heater kit (+0.055).
* **mfg's claim.** `mfg` calls its BOM "converged" on a ±3.11 kg band.
* **The answer depends on the statement.** The package cannot say whether its aircraft
  meets 1.5 h until one statement is chosen.

**2. The hot-field climb is thermally unresolved, and there is no margin to absorb a
derate (A-46).**

* **ESC.** `install` sized the heatsink on layer 1's flat η_ESC: **104.1 W** at 82.4 A.
  `prop`'s ESC loss model gives **128.2 W (+23 %)**. On it the sized sink runs the junction
  at **124.2 °C against 110 °C**.
* **Motor.** `install`'s model puts the winding at **310 °C**; `prop`'s puts it at
  **82 °C**; the limit is 150 °C. That is 228 K apart.
* **Consequence.** `install` would derate the climb to **57 A of 82 A**. At zero endurance
  margin, any derate fails the requirement.

**3. Whether 1.5 h is met depends on whose propulsion chain is right (A-48).** At
`pd.MTOW`, `mass`'s "FULL" chain gives **1.502 h** and `prop`'s own full chain gives
**1.575 h** (band 1.45–1.63). That is +4.6 % against prop's 2.5 % band. On prop's chain the
aircraft has ~0.07 h in hand; on mass's it has none. Item 2 pulls the other way: prop's
ESC model is lossier in the climb.

**4. The cold and icing envelope fails at 1.5 h on most readings (A-25, A-24).**

* **Arctic, with `env`'s heaters.** At ISA−55 it holds **1.36 h** (500 m field) and
  **1.27 h** (1,500 m), both FAILED. At "−40 °C static" it holds **1.52 h**, MET, and
  **1.45 h**, FAILED.
* **The definition.** `pd.DT_COLD` is −64 °C at cruise. Nobody has written which corner
  is meant.
* **Iced.** The sortie is **0.94 h**. `pd`'s requirement still carries no "clear air"
  qualifier.

**5. The roll law rests on the GVT, and `sys`'s ceiling is stale (A-49).**

* **The two figures.** On `flutter`'s band (5.69–8.17 Hz) no notch leaves the roll-rate
  loop a crossover. `fcs`'s design law (**5.61 rad/s**) exists only on the post-GVT band
  6.24–7.62 Hz. `sys` still publishes **19.61 rad/s**.
* **Image stability.** R-DYN-GIM-1 option 3 is not available (p_rms 1.50 °/s against
  0.45).
* **Consequence.** A-37's closure holds only if R-FCS-2 lands the mode in that band.

*Narrowly outside the five:*

* **A-3.** The tail row is 33 mm off.
* **A-50.** The retract `isr` says does not fit is the one `rec`'s bag is sized on.
* **A-39.** The power-on trim is predicted at 3.09° against the 2° acceptance.
* **A-47.** The launch passes at the BOM by 0.016 g.

### Is the package internally consistent?

**On layer 1's own statement, yes.** Layer 1, `mass`, `rec`, `dyn`, `fcs`, `flutter`,
`ops`, `sd` and `sys` describe the same 62.2 kg aircraft within their bands. pd's launcher
inputs are `ops`'s own (C-53).

**On whether that aircraft meets its requirement, no.**

* The requirement is met with zero margin on one chain and missed by 0.001 h on another.
* It is met by 0.07 h on a third chain.
* It is missed by 0.07 h at the BOM mass.

The remaining live items are of three kinds:

* **Owner disputes:** keel, frames, pod shell, bus, thermal, insulation conductance.
* **Lagging layer-1 and layer-2 text and stations:** the qualifier, the cold corner,
  `sd`'s fitting, `pd`'s stations and turret section, `pd.ETA_TAIL`, `sys`'s ASE ceiling,
  the tail-row snapshot.
* **Programme numbers:** unit cost, ATP-22.


## 1. Summary table

Status:

* **CLOSED** — closed by the re-baseline or the freeze; the check now PASSes.
* **LIVE** — a v1 adjudication still failing.
* **RE-OPENED** — closed before the final freeze, failing on it.
* **NEW** — found in this revision.

Values are as printed by the check on the final freeze.

| A | subject | side 1 | side 2 | status | check |
|---|---|---|---|---|---|
| A-1 | MTOW | `pd.MTOW` 62.155 kg | `mass.MTOW_COMPOSED` 62.206 kg (band ±1.243) | CLOSED | C-1 PASS |
| A-2 | aft static margin | gate +5.0 % | governing +6.66 % | CLOSED | C-2 PASS |
| A-3 | tail-row station | `pd` x 3.4780 m | `dyn` 3.4446 m (band 25 mm) | RE-OPENED | C-3 FAIL |
| A-4 | wing row mass | `flutter` 15.411 kg | `lam` 15.411 kg, servos out | CLOSED | C-4 PASS |
| A-5 | tail row mass | `flutter` 5.581 kg | `lam` 5.581 kg | CLOSED | C-5 PASS |
| A-6 | wing row name | one row says "servo" | one expected | CLOSED | C-6 PASS |
| A-7 | motor group | scalar 2.2962 kg | ITEMS 2.2962 kg | CLOSED | C-7 PASS |
| A-8 | pack keel | `install` 0.055 kg | `lam` 0.4646 kg | LIVE | C-8 FAIL |
| A-9 | pack-bay ring frames | `install` 0.225 kg | `lam` 0.352 kg (15 at 200 mm), both composed | LIVE | C-9 FAIL |
| A-10 | pod shell area / mass | `lam` 1.871 m² | `loft` 2.037 m²; pod row 3.46–5.45 kg four ways | LIVE | C-10 FAIL |
| A-11 | pod length | `pd` 2.805 m | `loft` 2.805 m | CLOSED | C-11 PASS |
| A-12 | pack bay width | `pd.PACK_WALL_ALLOW` 13.0 mm | `mfg` built 13.0 mm | CLOSED | C-12 PASS |
| A-13 | pack foam | `install` 5 mm | `env` 5 mm | CLOSED | C-13 PASS |
| A-14 | whole-aircraft mass | `mfg.BOM_MASS` 63.363 kg | `mass` 62.206 kg | LIVE | C-14 FAIL |
| A-15 | recovery mass | `rec.M_REC` 7.243 kg | `mass` 7.245 kg | CLOSED | C-15 PASS |
| A-16 | requirement at composed mass | 1.500 h | 1.499 h (growth margin −0.02 kg) | RE-OPENED | C-16 FAIL |
| A-17 | fixed point | `pd._SIZED` closes | `mass.SIZED_COMPOSED` closes | CLOSED | C-17 PASS |
| A-18 | requirement at layer 1's mass | `pd` 1.500 h | `mass` FULL 1.502 h | CLOSED | C-18 PASS |
| A-19 | top-of-climb RoC | `pd` 1.939 m/s | `prop` 1.969 m/s | CLOSED | C-19 PASS |
| A-20 | station time off design AGL | `pd.endurance_at(h_agl=)` | `sig` (identical at 300 / 5,000 m) | CLOSED | C-20 PASS |
| A-21 | turret drag | `pd` 0.4117, 262 mm | `isr` 0.4117, 262 mm | CLOSED | C-21 PASS |
| A-22 | station hotel | `pd` 132.22 W | `sys` 132.22 W | CLOSED | C-22 PASS |
| A-23 | pitot heater | `sys` 13.99 W | `env` 13.99 W | CLOSED | C-23 PASS |
| A-24 | icing | 1.5 h, no qualifier in `pd` | `env` 0.940 h iced | LIVE (narrowed) | C-24 FAIL |
| A-25 | arctic corner | `pd` 1.684 h, no heaters | `env` 1.357 h with heaters | LIVE | C-25 FAIL |
| A-26 | launcher, hot-high, composed mass | 6.85 bar / 5.880 g / 0.110 | 10 bar / 6.0 g / 0.08 | CLOSED | C-26 PASS |
| A-27 | `launch_case` viscosity | grad 0.10975 | 0.10975 on field μ | CLOSED | C-27 PASS |
| A-28 | rail g at corner; shoe load | rail 5.225 g ≤ 6.0; shoe `sd` 3,665 N | corner peak 5,371 N | LIVE (shoe only) | C-28 FAIL |
| A-29 | airbag height | `rec` 430.3 mm | needed 388.4 mm | CLOSED | C-29 PASS |
| A-30 | deployment floor | `fcs`, `ops` 411.8 m | `rec` 411.8 m; sd placeholder gone | CLOSED | C-30 PASS |
| A-31 | recovery bay volume | 21.02 L behind root TE | packed 18.41 L | CLOSED | C-31 PASS |
| A-32 | roll inertia | `dyn` 58.611 kg m² | composed 58.586 | CLOSED | C-32 PASS |
| A-33 | packs in the field kit | `sys.PACKS_FIELD` 6 | `ops.N_PACKS` 6 | CLOSED | C-33 PASS |
| A-34 | structural modes | `sys` 6.93 / 5.32 Hz | `flutter` 6.93 / 5.32 Hz | CLOSED | C-34 PASS |
| A-35 | typed dyn constants | 0 literals | imported | CLOSED | C-35 PASS |
| A-36 | boom tube | `flutter` 7.58 GPa / 1.437 mm | `lam` 7.58 GPa / 1.437 mm | CLOSED | C-36 PASS |
| A-37 | loop margins | design law 0 cells fail | 6 dB / 45° | CLOSED | C-37 PASS |
| A-38 | wet bearing allowable | `sd` 189.0 MPa | `lam` soak 189.1 MPa | CLOSED | C-38 PASS |
| A-39 | tail in slipstream | `pd.ETA_TAIL` 0.90 | tail 267 mm up in a 388 mm wake; trim 3.09° vs 2° | LIVE | C-39 FAIL |
| A-40 | bus vs Starlink input | 50.4 V > 48 V | converter carried: 60 g, 1.58 W | CLOSED | C-40 PASS |
| A-41 | unit cost | F.7E €25–45k | `mfg` T1 €59.2–143.8k | LIVE | C-41 FAIL |
| A-42 | ATP-22 pack energy | 4,230 Wh usable | 4,336 Wh needed at BOM mass | RE-OPENED | C-42 FAIL |
| A-43 | propeller mass | `install` 0.1706 kg | `prop` 0.1706 kg, once | clean (never live) | C-43 PASS |
| A-44 | wing-root fitting laminate | `sd.T_FITTING` 4.00 mm (RF 1.12) | `lam` 5.93 mm (RF 1.66) | NEW | C-44 FAIL |
| A-45 | propulsion bus | `sys` AWG 4, 1.510 kg | `install` AWG 4, 1.118 kg | NEW | C-45 FAIL |
| A-46 | hot-field climb thermal | ESC T_j 109.6 °C (install loss) / winding 310 °C (install) | 124.2 °C (prop loss) / 82 °C (prop) | NEW | C-46 FAIL |
| A-47 | launch gate at both masses | 5.880 g at 62.21 kg | 5.984 g at 63.36 kg (limit 6.0) | NEW, passes | C-47 PASS |
| A-48 | on-station, full chain | `mass` 1.502 h | `prop` 1.575 h | NEW | C-48 FAIL |
| A-49 | roll-rate crossover | `sys.WC_MAX_OK` 19.61 rad/s | `fcs` 5.61 rad/s (none on flutter's band) | NEW | C-49 FAIL |
| A-50 | turret retract | `isr`: deficit 104 mm, no retract | `rec`: retract adopted, bag on it | NEW | C-50 FAIL |
| A-51 | `pd` pod stations | pack 0.540 / bay 2.326 / dome 2.526 / avionics 0.300 m | `loft` 0.600 / 2.434 / 2.728 / 0.845 m | NEW | C-51 FAIL |
| A-52 | pack insulation UA | `install` 1.864 W/K | `env` 0.777 W/K | NEW | C-52 FAIL |
| A-53 | launcher inputs of pd's W/S rule | stroke 3.000 m, 10.0°, peak/mean 1.0882 | `ops` 3.000 m, 10.0°, 1.0882 | NEW, passes | C-53 PASS |


## 2. Adjudications

The check prints the line numbers and finds them by pattern, so they stay correct when
a file moves.

### 2a. LIVE and RE-OPENED — v1 adjudications failing on the final freeze

**A-3 · Tail-row station (re-opened).**

* **The two sides.** pd's row "tail booms + empennage" sits at x **3.4780 m**; `dyn`'s
  distributed boom + tail centroid is **3.4446 m**. The difference is −33.4 mm against
  dyn's own 25 mm band (`TOL_TAIL_ROW_X`).
* **Why it moved.** pd's tail-row station is a snapshot of dyn's centroid as a fraction
  of the tail arm. The last relaxation moved the geometry without re-taking it.
* **Right:** `dyn`.
* **Changes:** the error runs the conservative way: it puts layer 1's CG aft of the real
  one. The most-aft fit's SM on dyn's elements is 7.02 %, and mass's governing figure,
  which composes on the owners' stations, is 6.66 %. Re-take the snapshot. **C-3.**

**A-8 · Pack keel.**

* **The two sides.** `install` sizes a crash keel of **0.055 kg** (`PACK_STRUCT_ROWS`,
  fischer26e_install.py:1392). `lam` lays **`M_KEEL_LAM` = 0.4646 kg**
  (fischer26e_lam.py:2157). That is 8.4×.
* **How the whole-aircraft statements carry it.** `mass` adopts install's whole retention,
  a **0.454 kg** row. `mfg`'s BOM carries lam's keel plus install's frames, rails, straps
  and latches, **0.863 kg**, which is **+0.410 kg**.
* **Why lam's table hides it.** lam's keel is within grams of install's *whole* retention,
  so lam's convergence table prints "CONVERGED" on a row it labels "NOT like for like".
* **Right:** **undecided.** It needs one agreed load case, and both sides use sd's low
  shoe load (A-28).
* **Changes:** ±0.41 kg at the pack station. This is the largest term in A-14 and, at zero
  margin, worth 0.025 h. **C-8.**

**A-9 · Pack-bay ring frames.**

* **The two sides.** `install`'s two pack frames (**0.225 kg**) and `lam`'s "ring frames
  (15 at 200 mm)" (**0.352 kg**) are both composed by `mass` and both in `mfg`'s BOM.
* **What is new.** `loft` cuts the stations (`FRAMES`, fischer26e_loft.py:1601):
  8 frames, two of them the pack's "(retention)" frames 342 mm apart. R-INSTALL-9 is
  closed there.
* **Right:** `loft`'s table.
* **Changes:** lam's uniform pitch lays 1–2 extra frames (≈0.023 kg each) in the bay. lam
  should lay its frames on loft's table. **C-9.**

**A-10 · Pod shell: area and mass.**

* **Area.** `lam.A_POD_WET` = **1.871 m²** is π D L × 0.80 on pd's pod, and `env` uses the
  same construction. `loft`'s mesh wets **2.037 m²** (+8.9 %). The lengths agree (A-11);
  the difference is the section, including the 290 mm turret bulge (A-50).
* **The pod row, four ways:**
  * `mass` 5.148 kg (pd's snapshot);
  * `mfg` 5.450 kg (lam at loft's area);
  * `lam` 4.996 kg (lam's own);
  * `loft` 3.459 kg (placeholder 1.05 kg/m²).
* **Right:** `loft` on area, `lam` on laminate. mfg's construction is the right one.
* **Changes:** +0.302 kg on mass's pod row. **R-LOFT-9 weighs the pod against loft's
  3.46 kg ±10 %**, which a pod laid to lam's schedule fails, while R-MASS-1 weighs the
  same part to lam's band. There are two acceptance numbers for one part. **C-10.**

**A-14 · The two whole-aircraft masses.**

* **The two sides.** `mfg.BOM_MASS` = **63.363 kg** against `mass.MTOW_COMPOSED` =
  **62.206 kg**, −1.157 kg. The gimbal, recovery and servos agree.
* **What is left, mfg − mass:**
  * pack mounting **+0.410** (A-8);
  * harness **+0.392** (A-45);
  * pod **+0.302** (A-10);
  * heaters **+0.055** (env's kit, not adjudicated).
* **Right:** `mfg` on the pod; `mass` on the bus; undecided on the keel.
* **The adjudicated statement.** mass plus loft's area gives **62.51 kg**, already short
  of 1.5 h. With lam's keel as well it is **62.92 kg**.
* **Changes.** At the BOM mass the aircraft holds **1.43 h**, fails ATP-22 (A-42) and
  launches at 5.984 g of 6.0 (A-47). `mfg` still calls its BOM "converged" on ATP-1's
  ±3.11 kg band while mass's endurance margin is −0.02 kg. **R-MFG-8's weigh-in decides
  whether the aircraft meets its requirement, so it needs one number.** **C-14.**

**A-16 · The requirement at the composed mass (re-opened).**

* **The two sides.** `pd.T_ONSTATION_REQ` = **1.500 h** (fischer26e_pd.py:140) against
  `mass.T_ONSTATION_COMPOSED` = **1.499 h** (fischer26e_mass.py:577). The shortfall is
  0.001 h, and mass's growth margin is **−0.02 kg**. pd itself holds 1.500 h at 62.155 kg.
* **Right:** `mass` composes the aircraft. The shortfall is inside every convergence band,
  but the check is the requirement itself.
* **Changes:** the aircraft is sized with **no endurance margin at all**. Any positive
  resolution of A-8, A-10, A-45 or A-46 takes it below 1.5 h; A-48 may give it 0.07 h.
  The operator should either state a margin policy or accept 1.5 h as the zero-margin
  point. **C-16.**

**A-24 · Icing (narrowed).**

* **Closed since v1:** the ownership half. `ops` owns the rule as **R-OPS-16** (6 lines).
  It restates env's 0 to −20 °C band as text, because it looks for a band symbol env does
  not export; env publishes the band inside `R_ENV_7`. `fcs` enforces `env`'s floor of
  **22.74 m/s TAS** (fischer26e_fcs.py:599). `env.R_ENV_7` states the requirement "IN
  CLEAR AIR".
* **Still live:** `env.T_ICING_H` = **0.940 h** against 1.5 h. pd's requirement carries no
  qualifier.
* **Right:** `env`, on an assumed 30 % cloud fraction.
* **Changes:** one line in layer 1: "1.5 h on station in clear air". **C-24.**

**A-25 · Arctic corner.**

* **The two sides.** `pd.endurance_at(500 m, DT_COLD)` = **1.684 h** with no heaters,
  against `env.T_ARCTIC_WITH_HEATER_H` = **1.357 h**.
* **env's four readings, with heaters, against 1.5 h:**

  | reading | 500 m field | 1,500 m field |
  |---|---|---|
  | ISA−55 | 1.36 h, FAILED | 1.27 h, FAILED |
  | −40 °C static | 1.52 h, MET | 1.45 h, FAILED |

* **The definition problem.** `pd.DT_COLD` is ISA−55 at every altitude, **−64.1 °C at
  cruise**, against the spec card's −40 °C. Nobody has chosen.
* **Right:** `env` on energy. The definition is layer 1's.
* **Changes:** only the −40 °C static reading at the 500 m field meets 1.5 h. Write the
  corner, and withdraw the mountain arctic case or accept its shortfall. **C-25.**

**A-28 · Rail and shoe (narrowed to the shoe).**

* **Closed:** the rail, at **5.225 g** mean on ops's 3.00 m stroke.
* **Still live:** the shoe. `sd` sizes it on the sea-level mean, **3,665 N** ultimate
  (fischer26e_ops.py:1652). The corner peak on ops's rail is **5,371 N**, +47 % (line
  1651). install's keel, lam's keel and the shoe bolts are all sized on sd's figure.
* **Right:** `ops`.
* **Changes:** re-run install's keel and R-SD-SHOE-1's fatigue at the peak. The bolts and
  bearing carry large margins. **C-28.**

**A-39 · Tail in the slipstream.**

* **The two sides.** `fischer26e_pd.py:1065 ETA_TAIL = 0.90` is power-independent. On
  `loft`'s geometry the h-tail sits **267 mm** above the thrust line inside a **388 mm**
  wake.
* **What dyn now prices.** η_t at the rail exit is **1.41** (upper bound). The trim step
  is **2.58°**, plus 0.51° from the thrust line, which is **3.09°** against R-DYN-4's
  **2°** acceptance. `fcs` carries the step in HIL.
* **Right:** `loft` / `dyn` on geometry. The magnitude needs R-DYN-4.
* **Changes:** either the budget moves or the geometry does (R-LOFT-6). **C-39.**

**A-41 · Unit cost.**

* **The two sides.** The F.7E claims **€25,000–45,000**. `mfg`'s first unit is
  **€59,166–143,839**; the lot average is €50,676–125,240; the payload alone is
  €32,560–90,267. The N6 and the R-PD-MOTOR motor are quote-only (R-MFG-15).
* **Right:** `mfg`. **Changes:** the F.7E page carries mfg's band (R-MFG-7). **C-41.**

**A-42 · ATP-22 pack energy (re-opened).**

* **The two sides.** Set at the BOM mass (R-MFG-9), ATP-22 needs **4,336 Wh** against the
  pack's **4,230 Wh**: it **fails by 106 Wh**. A pack that passes ATP-22 gives **1.43 h** at
  63.36 kg (mass's chain agrees). Layer 1's own mission at 62.155 kg needs exactly
  4,230 Wh.
* **Right:** `mfg`'s own finding.
* **Changes:** it resolves with A-14. On the BOM, the pack is one string or more short.
  **C-42.**

### 2b. NEW — found in revision 2

**A-44 · Wing-root fitting laminate.**

* **The two sides.** On lam's 189 MPa soak allowable, `sd.T_FITTING` = **4.0 mm**
  (fischer26e_sd.py:355) gives a root bearing RF of **1.12**, against the 1.5 fitting
  factor; sd prints "FAILED". `lam` lays **24 plies, 5.93 mm** (`ROOT_FIT_T`,
  fischer26e_lam.py:1460), needing 5.35 mm, at RF **1.66**. `mfg` builds lam's
  (R-MFG-14).
* **Right:** `lam`.
* **Changes:** nothing in mass. Layer 2 publishes a failed joint on a thickness nobody
  builds; sd should cite lam's lug. **C-44.**

**A-45 · The propulsion bus.**

* **The two sides.** Both files now choose **AWG 4**, but they disagree on its mass. `sys`
  carries **1.510 kg** (2.68 m at 80.4 A, loom rules for insulation, sleeving and routing;
  `BUS_ROW`, fischer26e_sys.py:797). `install` carries **1.118 kg** (2.58 m at 82.4 A).
* **Where each lands.** `mass` composes install's (`sys.HARNESS_COMPOSED_KG` 2.256 kg);
  `mfg`'s BOM carries sys's loom (2.649 kg).
* **Right:** `install` owns the cable (sys says so).
* **Changes:** **+0.392 kg** in the BOM, the second term of A-14 and ~0.024 h at zero
  margin. sys must take install's cable. **C-45.**

**A-46 · Hot-field climb thermal: install's models against prop's.**

* **ESC.** `install` sizes its sink (`HS_SIZED`, fischer26e_install.py:700) on layer 1's
  flat `pd.ETA_ESC` 0.97: **104.1 W** at 82.4 A (`P_ESC_CLIMB_W`, line 579). `prop`'s loss
  model gives **128.2 W (+23 %)**. At the sizing case (500 m, ISA+35, climb):

  | loss model | junction T_j | against 110 °C limit |
  |---|---|---|
  | install's | 109.6 °C | 0.4 K margin |
  | prop's | **124.2 °C** | **+14.2 K over** |

* **Motor.** At the hot field, install's two-resistance model puts the winding at
  **310 °C**; prop's rating-anchored node puts it at **82 °C**; the limit is 150 °C. The
  spread is up to 228 K. install derates the hot climb to **57 A of 82 A** (R-INSTALL-6).
* **Right:** `prop` on the ESC loss; re-size the sink on it. On the motor, **undecided**.
  R-PD-MOTOR (factor 1.34) is a requirement, not a part.
* **Changes:** at zero endurance margin, a derated hot climb misses 1.5 h on a hot day.
  R-PD-MOTOR needs a continuous rating at the hot climb, and R-PROP-5 / R-INSTALL-6 close
  it on the bench. **C-46.**

**A-47 · The launch gate at both whole-aircraft masses (passes, narrowly).**

* **The two masses.** `mass.launch_ops()` at the corner (1,500 m, ISA+35):

  | statement | mass | peak | charge | gradient |
  |---|---|---|---|---|
  | `mass` | 62.206 kg | **5.880 g** | 6.85 bar | 0.110 |
  | `mfg` BOM | 63.363 kg | **5.984 g** | 7.09 bar | 0.108 |

  The limit is 6.0 g. The growth margin is **+1.333 kg** (`NTE_CATAPULT`), and the gap
  between the statements is 87 % of it.
* **Kept as a regression test.** CAT_G_MAX is an **assumed**, quote-only gimbal rating
  (R-PD-GIMBAL-G). If A-14 resolves toward lam's keel and loft's area plus a heavier bus,
  this is the next gate to go. **C-47 PASS.**

**A-48 · On-station on the full propulsion chain.**

* **The two sides.** At `pd.MTOW`, mass's "FULL" chain gives **1.502 h**;
  `prop.T_ONSTATION_FULL` = **1.575 h** (band 1.45–1.63). That is +4.6 % against prop's
  2.5 % band.
* **Why they differ.** mass runs prop's η and shaft map on layer 1's motor model and flat
  η_ESC 0.97. prop uses its own motor and ESC loss model (0.980 at cruise).
* **Right:** `prop` owns the chain. mass should compose `prop.T_ONSTATION_FULL`, or rename
  its row.
* **Changes:** on prop's chain the frozen aircraft has ~0.07 h of margin; on mass's it has
  none (A-16). **This one number decides whether the requirement is met.** **C-48.**

**A-49 · The roll-rate loop and sys's ASE ceiling.**

* **The two sides.** `sys.WC_MAX_OK` = **19.61 rad/s** (fischer26e_sys.py:1455). `fcs`
  scans `flutter`'s band **5.69–8.17 Hz** and finds no roll-rate crossover. It builds its
  law on the **post-GVT band 6.24–7.62 Hz**: `W_TARGET['p']` = **5.61 rad/s**.
* **What that makes the loop.** It is a rate damper below the 9.8 rad/s roll break.
  R-DYN-GIM-1 option 3 is **not available** (p_rms 1.50 °/s against 0.45).
* **Right:** `fcs`. **Changes:**
  * sys takes fcs's figure;
  * **R-FCS-2 (GVT) is a gate before first flight**;
  * the turret's stabilisation carries the image.
  **C-49.**

**A-50 · The turret retract the recovery rests on.**

* **isr's side.** `isr.RETRACT` needs **272 mm** and finds **168 mm** on layer 1's 265 mm
  section: a deficit of **104 mm**. isr publishes "no retract exists" (R-ISR-5).
* **rec's side.** `rec` adopts the retract (0.35 kg) and sizes its **430 mm** bag on it.
  isr's no-retract bag is 471 mm.
* **loft's side.** `loft` draws the retracted ball inside a **290 mm** turret section that
  pd and isr do not carry.
* **Right:** `loft`/`rec`.
* **Changes:** isr re-runs on loft's section; pd carries it. If the retract is dropped,
  the bag grows by 41 mm or the dewar becomes the ground contact. **C-50.**

**A-51 · Layer 1's pod stations against loft's packed layout.**

* **The stations:**

  | item | pd | loft | delta | loft band |
  |---|---|---|---|---|
  | pack | 0.540 m | 0.600 m | +60 mm | 10 mm |
  | recovery bay | 2.326 m | 2.434 m | +109 mm | 25 mm |
  | dome | 2.526 m, **on the recovery hatch** | 2.728 m | +202 mm | — |
  | avionics | 0.300 m | 0.845 m | +545 mm | — |

* **What depends on pd's stations.** R-PD-CG solved the wing on them, and
  `rec.bay_volume()` on them is still 3.8 L. On loft's stations the governing SM is
  6.66 %.
* **Right:** `loft`.
* **Changes:** move the dome off the hatch; re-solve R-PD-CG on loft's stations
  (R-MASS-5). **C-51.**

**A-52 · Pack insulation conductance.**

* **The two sides.** `install.UA_PACK` = **1.864 W/K** (foam only) against
  `env.UA_INS_ADOPTED` = **0.777 W/K** (foam plus enclosure film). That is 2.4× for the
  same 5 mm foam.
* **Right:** `env`.
* **Changes:** install's pack thermal time constant and hot-climb rise are optimistic.
  **C-52.**

**A-53 · Launcher inputs of layer 1's W/S rule (passes).**

* **The check.** `pd.CAT_STROKE` 3.000 m = `ops.STROKE`; `pd.CAT_RAIL_ELEV_DEG` 10.0° =
  `ops.RAIL_ELEV_DEG`; `pd.CAT_PEAK_TO_MEAN` 1.0882 = ops's `RUN_CORNER` n_pk / n_mean,
  to the cite's last digit.
* **Why it matters.** `CAT_A_MEAN_MAX_G` now subtracts sin 10° (the ledger's correction).
  The W/S rule is 14.12 kg/m², the design 13.83 and the frozen 13.81. ops's peak at
  pd.MTOW is **5.875 g** ≤ 6.0.
* **Kept as the regression test** that pd's rule tracks the launcher it cites.
  **C-53 PASS.**

### 2c. CLOSED — the check that proves it

* **A-1** 62.155 vs 62.206 kg within mass's ±1.243 kg band; 5 of 5 convergence rows. **C-1.**
* **A-2** governing aft SM 6.66 % ≥ 5 %; root at x 1.340 m; pack 0.600 m against a 0.650 m ceiling. **C-2.**
* **A-4 / A-5** flutter's rows = lam's (15.411 / 5.581 kg), servos out, on lam's section and tube. **C-4, C-5.**
* **A-6** one row names servos. **C-6.**
* **A-7** `MOTOR_GROUP_MASS` = ITEMS = 2.2962 kg. **C-7.**
* **A-11** pod 2.805 m in both pd and loft. **C-11.**
* **A-12** wall allowance 13.0 mm in both; 8 columns hold. **C-12.**
* **A-13** foam 5 mm in both (the conductance difference is A-52). **C-13.**
* **A-15** recovery 7.243 vs 7.245 kg. **C-15.**
* **A-17** a fixed point closes in both pd and mass. **C-17.**
* **A-18** 1.500 vs 1.502 h at pd.MTOW (see A-48). **C-18.**
* **A-19** RoC 1.939 vs 1.969 m/s (−1.5 %). **C-19.**
* **A-20** `endurance_at(h_agl=)` = sig at 300 m (3.134 h) and 5,000 m (0.671 h). **C-20.**
* **A-21** Cd 0.4117 on the 262 mm N6 ball in both. **C-21.**
* **A-22** hotel 132.22 W in both. **C-22.**
* **A-23** pitot 13.99 W, bound. **C-23.**
* **A-26** corner at the composed mass: 6.85 bar, 5.880 g, 0.110. **C-26.**
* **A-27** `launch_case(h, dT)` on the field's viscosity (0.10975). **C-27.**
* **A-29** bag 430.3 ≥ 388.4 mm, not bottomed, 5.14 g. **C-29.**
* **A-30** 411.8 m AGL read from rec by fcs and ops; sd's placeholder gone. **C-30.**
* **A-31** 21.02 L behind the root TE ≥ 18.41 L packed (stations: A-51). **C-31.**
* **A-32** I_xx 58.611 vs 58.586 kg m². **C-32.**
* **A-33** `sys.PACKS_FIELD` = `ops.N_PACKS` = 6. **C-33.**
* **A-34** sys shapes on flutter's 6.93 / 5.32 Hz (ASE crossover: A-49). **C-34.**
* **A-35** no typed dyn literals. **C-35.**
* **A-36** lam's tube 7.58 GPa / 1.437 mm in both: 57.6 vs 28.8 m/s, closing at G ≥ 3.90 GPa. Unmeasured, so R-FLUT-BOOM-G stands. **C-36.**
* **A-37** design law: no failing cells (nominal law 13); plants 56.62 / 62.15 kg (band caveat: A-49). **C-37.**
* **A-38** 189.0 vs 189.1 MPa (which exposed A-44). **C-38.**
* **A-40** the converter is carried (60 g, 1.58 W). **C-40.**
* **A-43** propeller 0.1706 kg, claimed once (regression test). **C-43.**

Checked and not re-opened: prop's WOT bus current is inside the 80 A ESC class, so the
v1-era 95 A figure no longer exists.


## 3. Order of work this revision implies

1. **A margin policy for 1.5 h** (A-16), and **one energy chain** (A-48). Together they
   decide whether the frozen aircraft meets its requirement.
2. **One mass statement** (A-14): decide the keel (A-8), put loft's area on lam's laminate
   (A-10), and have sys take install's bus (A-45). Then re-run ATP-22 (A-42) and the launch
   gate (A-47).
3. **The hot-climb thermal case** (A-46): re-size the ESC sink on prop's loss, and write
   the motor's hot-climb continuous rating into R-PD-MOTOR.
4. **Layer-1 and layer-2 text and stations:**
   * "in clear air" and the cold corner (A-24, A-25);
   * the tail-row snapshot (A-3);
   * the stations and turret section (A-50, A-51);
   * `sd`'s fitting (A-44);
   * `sys`'s ASE ceiling (A-49).
5. **The measurements:**
   * GVT, R-FCS-2 (A-49);
   * boom G, R-FLUT-BOOM-G (A-36);
   * power-on trim, R-DYN-4 (A-39);
   * gimbal shock rating, R-PD-GIMBAL-G (A-47);
   * motor and ESC chamber runs, R-PROP-5 / R-INSTALL-6 (A-46);
   * the icing tunnel, R-ENV-7 (A-24).


## 4. Reproducing this

```
cd <package directory>
python3 audit_crosscheck.py
```

53 checks run in six groups:

* **M** mass and balance;
* **P** performance and energy;
* **L** launch, recovery and operations;
* **S** structure, aeroelasticity, systems and control;
* **F** manufacture and cost;
* **N** new in revision 2.

**PASS means the two sides agree; FAIL means the contradiction is live.**

On the final freeze: **53 run, 20 FAIL, 33 PASS** (v1: 43 run, 42 FAIL).

* **Runtime:** **90 s**, measured twice, dominated by importing the package once.
* **Exit code:** 0 regardless of the FAIL count. It is non-zero only on a crash or a
  missing module (`ImportError` from `load()`).
* **Determinism:** output is byte-identical run to run.
* **Side effects:** the script writes nothing. Bytecode is off and no `main()` is called.
