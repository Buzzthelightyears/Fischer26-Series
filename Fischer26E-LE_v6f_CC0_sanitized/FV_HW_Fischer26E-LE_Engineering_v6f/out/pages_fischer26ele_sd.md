<a id="fischer26ele-sd"></a>
<!-- page: /chapters/fischer26ele-structures-dynamics.html | slug: fischer26ele-structures-dynamics -->

```yaml
id: "F.LE-SD"
title: Fischer 26E-LE — Structures and Dynamics (the EW fit on the frozen LE frame)
cluster: FISCHER26
source: /chapters/fischer26ele-structures-dynamics.html
depends_on: ["F.LE-PD", "F.E-SD", "F.E-PD"]
related: ["F.7LE", "F.7A", "F.BLE", "F.M-SD"]
influences: ["F.LE-PD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Structures and Dynamics (the EW fit on the frozen LE frame)

*Source page:* `/chapters/fischer26ele-structures-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-SD

*Summary:* The flight envelope at the 26E-LE's own derived cruise speed and mass, the frozen 26E wing and spar checked against the EW fit's loads for every fit, the joints the payload swap changes or adds (mast-gimbal pylon with slew torque, DOM mount, forward pack module, turret-well closure panel, catapult shoe and root lug), static stability and trim at the frozen tail incidence with the trim-drag penalty exported, control and crosswind, recovery sizing with no proud turret ball, and aeroelastic requirements at the new V_D. Every load, stability and recovery function is the 26E's (`fischer26e_sd.py`), called at the 26E-LE's numbers. Computed by `fischer26ele_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The mass-matched closure in layer 1 bought exactly what it was meant to: at **61.41 kg** and V_C 16.63 m/s EAS the EW fit pulls **4.543 g** of gust against the 26E's 4.543 (+0.013%), and the frozen wing holds with strength margins within a few thousandths of the 26E's (cap +0.749, web +0.728; shoe +0.52% under its frozen load, root lug +0.667, booms +0.232). The governing wing case is not the full set but the **masts-removed workshop fit** — lighter, no hung-mass relief, more gust g — at 2,229 Nm (+0.37% on the 26E's published figure; the 26E's own masts-off fit does the same and was not checked — an upstream finding). The new load paths are small in force and large in consequence: the gimbal slew torque is **0.23 Nm**, the closure panel sees **17 N** at V_D, but the **4.27 kg forward tray sits 139 mm ahead of the crash keel's bulkhead** and its 565 N forward crash case has no structure under it until `install`/`lam` build what R-SD-LE-5 specifies. The tail was set for the 26E's envelope mid-point; the EW fit flies 4.1% MAC forward of it and pays **CD_TRIM_CRUISE 0.00249** (+5.0% of cruise drag, -9.9 min of station), which layer 1's untrimmed polar does not carry. And with no proud turret ball the belly is the lowest point: on a rolled touchdown the **mast-gimbal pod touches the ground at 4.1° of roll**, before the wing tip (6.5°) — the 26E's ball bought 5.4° the EW fit no longer has — so the pylon becomes a designed fuse (R-SD-LE-3) and the gimbals must stow before deployment (R-SD-LE-11). TRL 2: nothing here has been tested.

### 1. Flight envelope at the EW fit

All speeds EAS at sea level. V_C is the cruise layer 1 **derives** at 1,500 m MSL (17.90 m/s TAS → 16.63 m/s EAS); V_Cmax is the 26E's decision at 1.30 V_C; V_D follows USAR.335 at V_Cmax × 1.1111, read back from the frozen layer.

| | 26E (frozen) | 26E-LE | Δ m/s |
|---|---:|---:|---:|
| V_S1 | 12.81 | 12.79 | -0.017 |
| V_A | 24.97 | 24.94 | -0.033 |
| V_C (derived cruise EAS) | 16.65 | 16.63 | -0.022 |
| V_Cmax | 21.65 | 21.62 | -0.028 |
| V_D | 24.05 | 24.02 | -0.031 |

| Gust at | 26E μ / K_g | 26E n | 26E-LE n | Δn |
|---|---:|---:|---:|---:|
| VC | 6.89 / 0.497 | +3.725 / -1.725 | +3.726 / -1.726 | +0.0005 |
| VCmax | 6.89 / 0.497 | +4.543 / -2.543 | +4.543 / -2.543 | +0.0006 |
| VD | 6.89 / 0.497 | +2.968 / -0.968 | +2.968 / -0.968 | +0.0003 |

Limit **4.543 / -2.285 g**, ultimate 6.815 / -3.427 g, governed by the gust at V_Cmax. The EW fit is 0.161 kg lighter at a 0.022 m/s lower V_C and pulls more gust g by 0.0006 g. The gust increment in *load* grows with mass only through K_g, so a lighter fit pulls more g but less root load: the lightest fit (58.76 kg) pulls 4.632 g limit. V_A (24.94) exceeds V_C, as on the 26E.

### 2. The frozen wing against the EW fit's loads

Schrenk with the frozen wing's own 15.25 kg relieved (a common part — it does not scale with the derivative's MTOW), the 0.60 kg mast gimbal hung at 1.501 m when fitted, no wing fuel. Every fit at its own gust g:

| Fit | kg | masts | n limit | M_ult root, Nm | V_ult root, N | |
|---|---:|:---:|---:|---:|---:|---|
| full EW set: core, 2 mast gimbals, DOM | 61.41 | on | +4.543 | 2213.7 | 1502.5 |  |
| masts removed (workshop swap), DOM on | 60.06 | off | +4.588 | 2229.5 | 1512.0 | **governing** |
| DOM removed, masts on | 61.07 | on | +4.554 | 2202.3 | 1494.8 |  |
| masts and DOM removed (transit fit) | 59.72 | off | +4.599 | 2218.1 | 1504.3 |  |
| bare frame: core, masts and DOM all removed | 58.76 | off | +4.632 | 2185.6 | 1482.2 |  |

The masts-off fit loses the hung mass's relief at 1.50 m and nearly all of its own lift reduction: a workshop swap is the heaviest wing case by a hair. The spar is the 26E's — `sd26e.spar_size` on the 26E's 2,221 Nm / 1,508 N: root depth 103.6 mm, cap 110.6 mm² (stiffness-driven), web 1.50 mm (buckling-driven) — checked, not re-sized, at the governing EW case; the deflection is the frozen cap's M/EI integral on the case's own moment shape (asserted identical to `sd26e.tip_deflection` on the 26E's loads):

| Criterion | allowable | 26E | 26E-LE | MS 26E | MS 26E-LE |
|---|---:|---:|---:|---:|---:|
| cap stress at ultimate, MPa | 340.0 | 193.7 | 194.4 | +0.755 | +0.749 |
| web shear at ultimate, MPa | 45.0 | 9.7 | 9.7 | +3.640 | +3.626 |
| web shear vs buckling, MPa | 16.8 | 9.7 | 9.7 | +0.733 | +0.728 |
| tip deflection at limit, mm (target) | 166.8 | 166.8 | 165.6 | +0.000 | +0.007 |

**Strength holds** (least margin +0.728, web_buckle); the 5% tip-deflection sizing target is met on the governing fit (165.6 mm against 166.8) and the full EW set sits at 166.2 mm. No laminate changes (R-SD-LE-1).

**Upstream finding.** `fischer26e_sd` evaluates its root loads at MTOW with the mast gimbal hung. Its own masts-removed fit ('full set, masts removed (workshop swap)', 60.07 kg) at its own gust g gives 2,232.3 Nm ultimate (+0.495% on the published 2,221.3), cap stress 194.7 MPa (MS +0.746) and root cap load 21.54 kN. The strength margins hold; the tip deflection is not exceeded by it (165.8 mm — the lighter fit's lift leaves the outboard wing, which the tip integral weights most). Not edited; recorded.

### 3. The joints the EW fit changes or adds

| Joint | Ultimate load set | Sized on / basis | Margin or requirement |
|---|---|---|---|
| mast-gimbal pylon, crash case (4 × M5, lam's pad) | 79 N fwd + 9.5 Nm; slew 0.227 Nm; drag at V_D 6.2 N ult | bolt shear/tension, bearing on sd26e.T_FITTING | +110 (least) |
| pylon ground-strike fuse (R-SD-LE-3) | release 40–80 N upward | mast pod touches at 4.1° roll | requirement |
| DOM mount, pod crown | 40 N fwd, 1.59 Nm; 18 N per bolt | pull-through of a 2 mm face | R-SD-LE-4 (doubler) |
| forward tray: module + core, ahead of the keel | 565 N fwd + 46 Nm; 283 N down + 39 Nm | hangs from the bulkhead at x 0.371 m, 139 mm cantilever | R-SD-LE-5 (nothing sized yet) |
| forward tray, launch (every launch) | 246 N aft at 5.87 g | a new fatigue path | R-SD-LE-6 |
| turret-well closure panel at V_D | 318 Pa ult = 17 N; 2.1 N per fastener | Cp band -0.60..+0.40; crush-block slap governs | bond +7197; R-SD-LE-7 |
| catapult shoe (frozen) | 5.303 kN vs frozen 5.331 | corner peak 5.87 g × 61.41 kg × 1.5 | +0.52% under; bearing MS +3.56 |
| wing root lug (frozen) | 21.51 kN cap load | bearing 113 MPa on 5.93 mm | +0.667 (26E +0.673) |
| tail booms (frozen tube) | 763 N tail ultimate | 325 MPa vs 400 | +0.232 |

The pylon's slew reaction is built from F.7A's 3 × 100 g masts as 300 mm rods at the pod radius (I_slew 9.46 g m², ASSUMED build-up) on an S-curve reaching 3 rad/s in 250 ms (ASSUMED): 24 rad/s² → **0.227 Nm** per gimbal, 10.0% of the crash bolt shear — an FCS disturbance, not a structural case. The forward tray's load path is the finding: the 26E's crash keel starts at the gimbal bulkhead (x 0.371 m) and the tray sits 139 mm ahead of it, 82 mm below the keel line, with only the round nose shell in front; it must hang from the bulkhead and bear on neither the shell nor the closure panel. The main pack's shoe path (26E R-SD-SHOE-1) carries 886 N per launch here; the forward module adds 197 N on a new path. The closure panel's 17 N of air load does not size it; the nose crush block (79 g, under the turret on the 26E) now sits under the panel and delivers the landing slap through it.

### 4. Static stability and trim on the EW envelope

Neutral point 42.65% MAC (the frame's). CG envelope 23.77%–26.24% MAC against the 26E's 23.13%–35.57%; static margins 18.88% / 16.41% against 30% / 5%: met. The tailplane is a common part at I_TAIL_DEG -5.5°, set for the 26E's envelope mid-point (29.35%); the EW fit's design CG (25.28%) is 4.07% MAC forward of that and +0.95% against the 26E's own full-set CG — it flies where the 26E's full set flew, tail downloading, and never visits the aft half of the 26E's envelope. Trim by `sd26e.trim` at V_C (16.63 m/s, which is also 1.3 V_S1: the derived cruise sits on the 1.3 Vs floor) and at the 26E's slow case 1.1 V_S1 (14.07 m/s):

| Fit | case | V | α ° | CL_w | CL_t | δ_e ° |
|---|---|---:|---:|---:|---:|---:|
| full EW set: core, 2 mast gimbals, DOM | V_C | 16.63 | 6.40 | 0.826 | -0.228 | -3.13 |
| full EW set: core, 2 mast gimbals, DOM | 1.1 Vs | 14.07 | 10.16 | 1.141 | -0.209 | -7.36 |
| masts removed (workshop swap), DOM on | V_C | 16.63 | 6.20 | 0.810 | -0.242 | -3.26 |
| masts removed (workshop swap), DOM on | 1.1 Vs | 14.07 | 9.90 | 1.118 | -0.228 | -7.54 |
| DOM removed, masts on | V_C | 16.63 | 6.37 | 0.824 | -0.250 | -3.70 |
| DOM removed, masts on | 1.1 Vs | 14.07 | 10.13 | 1.138 | -0.239 | -8.16 |
| masts and DOM removed (transit fit) | V_C | 16.63 | 6.18 | 0.808 | -0.263 | -3.84 |
| masts and DOM removed (transit fit) | 1.1 Vs | 14.07 | 9.86 | 1.116 | -0.258 | -8.34 |
| bare frame: core, masts and DOM all removed | V_C | 16.63 | 5.95 | 0.789 | -0.209 | -2.05 |
| bare frame: core, masts and DOM all removed | 1.1 Vs | 14.07 | 9.55 | 1.089 | -0.183 | -5.87 |

Largest trim deflection 8.34° of 17.5° available: met (26E 8.98° by the same rule).

**Trim drag at cruise** — the penalty layer 1's untrimmed polar does not carry: the wing carrying more than the aircraft's lift when the tail downloads, the tail's own induced drag, and the elevator's profile increment (one new coefficient, 1.1e-04/deg², Hoerner):

| Case | CG | δ_e ° | ΔCD_i wing | ΔCD_i tail | ΔCD elevator | ΔCD | L/D trimmed |
|---|---:|---:|---:|---:|---:|---:|---:|
| 26E-LE full EW set (design fit) | 25.28% | -3.13 | 0.00187 | 0.00049 | 0.00013 | **0.00249** | 15.25 |
| 26E-LE forward limit | 23.77% | -4.16 | 0.00216 | 0.00065 | 0.00023 | **0.00304** | 15.09 |
| 26E-LE aft limit | 26.24% | -2.48 | 0.00169 | 0.00040 | 0.00008 | **0.00217** | 15.34 |
| 26E-LE full set, tail shimmed -1.72° | 25.28% | -0.00 | 0.00187 | 0.00049 | 0.00000 | **0.00236** | 15.29 |
| 26E full set at its cruise (live) | 24.33% | -3.77 | 0.00205 | 0.00059 | 0.00019 | **0.00283** | 14.15 |
| 26E envelope mid-point (the tail's design) | 29.35% | -0.41 | 0.00111 | 0.00018 | 0.00000 | **0.00129** | 14.55 |

**CD_TRIM_CRUISE = 0.00249**, +4.99% of the cruise CD: L/D 16.01 → 15.25, +46.6 W of the 933 W propulsive share, -9.9 min of the 3.92 h station. A -1.72° shim under the common tailplane (i_t -7.22°) zeroes the elevator and cuts the penalty to 0.00236; the download itself stays. Priced, not adopted (R-SD-LE-8).

### 5. Control and crosswind

| Quantity | 26E | 26E-LE | Δ |
|---|---:|---:|---:|
| pb/2V at V_C, rad | 0.138 | 0.138 | +0.000 |
| roll rate at V_C, °/s | 39.384 | 39.332 | -0.051 |
| roll rate at 1.2 V_S1, °/s | 36.354 | 36.307 | -0.047 |
| rudder to hold 8 m/s crosswind at exit, ° | 53.843 | 53.903 | +0.060 |
| crosswind limit at rail exit, m/s | 3.483 | 3.478 | -0.005 |

The authority is the frozen tail's; the deltas are the 0.16 kg and the speeds. The crosswind requirement fails as on the 26E (R-SD-XWIND stands). The gimbals as disturbances (R-SD-LE-9): both slewing together 0.454 Nm = 0.143° of rudder at V_C; one pod broadside and one aligned 2.75 Nm = 0.87° of rudder; gyroscopic couple 19.5 mNm.

### 6. Recovery at the EW-fit mass, no proud ball

| Quantity | 26E | 26E-LE | |
|---|---:|---:|---|
| canopy S_o, m² | 60.87 | 60.71 | linear in mass |
| full-open shock at V_D, kN | 17.80 | 17.71 | 29.4 g against a 4.54 g wing |
| full-open deployment speed, m/s EAS | 9.44 | 9.44 | 0.74 V_S1 — reefed (R-SD-REEF) |
| airbag stroke, mm | 326.83 | 326.83 | 6 g on the pack (CAT_G_MAX) |
| pod height at bag contact, mm | 470.93 | 326.83 | no proud ball |
| roll to mast-pod ground strike, ° | 9.52 | 4.10 | the belly is now the lowest point |
| roll to wing-tip ground strike, ° | 8.96 | 6.53 |  |

The governing landing limit is no longer a dewar: it is the cells, at the frame's own 6 g (CAT_G_MAX, the catapult rule's basis). At 6 g × 1.5: 1359 N on the main pack's retention, 377 N on the forward tray. The bag holds the pod 327 mm up at contact instead of 471 (R-SD-LE-10). Once the bag has stroked the aircraft settles on its lowest point — the belly at z -133 mm, where the 26E had the ball at -277 — and the mast pod (bottom at z -25 mm, y 1.50 m) touches at **4.1° of roll**, before the wing tip at 6.5°. A mast at el −45° would reach z -202 mm, below the belly: the gimbals stow before deployment (R-SD-LE-11).

### 7. Aeroelastic requirements

R-SD-LE-12: V_flutter ≥ 1.2 V_D = **28.83 m/s EAS** (26E 28.87), all surfaces mass-balanced, mast pods as 0.60 kg point masses at 45% semi-span — the same pods the 26E carried, so the wing's flutter case is the 26E's. Frozen box GJ 102,323 Nm², crude strip-theory divergence 406 m/s EAS. Nose pitch inertia about the CG: 7.64 kg m² out, 7.13 in (-0.51), for `dyn`.

### 8. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| MTOW, kg | 61.57 | 61.41 | -0.16 | swap, mass-matched (pd) |
| V_C EAS, m/s | 16.65 | 16.63 | -0.02 | derived cruise, 1,500 m |
| V_Cmax, m/s EAS | 21.65 | 21.62 | -0.03 | 1.30 V_C |
| V_D, m/s EAS | 24.05 | 24.02 | -0.03 | V_Cmax / 0.9 |
| V_S1, m/s EAS | 12.81 | 12.79 | -0.02 | mass |
| V_A, m/s EAS | 24.97 | 24.94 | -0.03 | mass |
| n limit positive, g | 4.54 | 4.54 | +0.00 | gust V_Cmax; lighter: +g |
| n limit negative, g | -2.28 | -2.28 | +0.00 | gust floor |
| root moment ult, Nm (governing) | 2,221.29 | 2,229.46 | +8.17 | masts-off fit governs |
| root shear, ultimate, N | 1,507.65 | 1,512.02 | +4.37 |  |
| cap stress MS | 0.755 | 0.749 | -0.006 | frozen spar |
| web shear MS (vs buckling) | 0.733 | 0.728 | -0.005 | frozen web |
| tip deflection MS at limit | 0.000 | 0.007 | +0.007 | frozen cap |
| root lug bearing MS | 0.673 | 0.667 | -0.006 | frozen lug |
| catapult shoe ultimate, kN | 5.33 | 5.30 | -0.03 | corner peak g x mass |
| tail ultimate load, N | 764.43 | 763.25 | -1.18 | V_Cmax, n, mass |
| boom stress MS | 0.231 | 0.232 | +0.002 | frozen tube |
| pylon vertical ult, N | 40.09 | 40.10 | +0.01 | same pod, new n |
| pylon slew torque, Nm | 0.00 | 0.23 | +0.23 | NEW: F.7A 3 rad/s slew |
| nose item under crash, kg | 3.97 | 4.27 | +0.30 | turret -> tray, new path |
| CG forward limit, % MAC | 23.13% | 23.77% | +0.64% | what is fitted |
| CG aft limit, % MAC | 35.57% | 26.24% | -9.33% | no turret; strings fwd |
| neutral point, % MAC | 42.65% | 42.65% | +0.00% | same pod, same tail |
| full-set elevator at V_C, deg | -3.77 | -3.13 | +0.65 | frozen i_t |
| worst trim elevator, deg | 8.98 | 8.34 | -0.64 | both at 1.1 Vs, all fits |
| trim drag at cruise, dCD | 0.00283 | 0.00249 | -0.00034 | EXPORT CD_TRIM_CRUISE |
| roll rate at V_C, deg/s | 39.38 | 39.33 | -0.05 |  |
| crosswind limit at exit, m/s | 3.48 | 3.48 | -0.00 | R-SD-XWIND stands |
| canopy S_o, m^2 | 60.87 | 60.71 | -0.16 | mass |
| full-open shock at V_D, kN | 17.80 | 17.71 | -0.09 | V_D, S_o |
| airbag stroke, mm | 326.83 | 326.83 | +0.00 | 6 g on the pack, no ball |
| pod height at bag contact, mm | 470.93 | 326.83 | -144.10 | no proud ball |
| roll to mast-pod strike, deg | 9.52 | 4.10 | -5.42 | belly is the low point |
| 1.2 V_D for flutter, m/s EAS | 28.87 | 28.83 | -0.04 |  |

### 9. Requirements issued (R-SD-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-SD-LE-1** | The frozen wing holds at the EW fit: least strength margin +0.728 (web_buckle) on the governing fit 'masts removed (workshop swap' at 2229 Nm; tip at 166.2 mm against the 166.8 mm target; no laminate change. `lam` re-reads its 26E wing unchanged. |
| **R-SD-LE-2** | `lam` qualifies the mast-gimbal hardpoint to: 40 N down (flight ult), 79 N fwd + 9.5 Nm (crash), 6.2 N drag at V_D, 0.34 Nm slew torque (ult). |
| **R-SD-LE-3** | The pylon-to-wing joint is a designed FUSE: releases upward between 40 and 80 N (1.0-2.0 x flight ult), so a mast-pod ground strike at 4.1 deg roll does not damage the wing pad. Drop-tested. |
| **R-SD-LE-4** | DOM: (a) a bonded doubler under the 4 x M4 base, face pull-through >= 27 N per bolt; (b) `rec` proves the canopy bridle clears the DOM 0.30 m behind the hatch at deployment. |
| **R-SD-LE-5** | Forward tray (4.27 kg: module + core) hangs from the gimbal bulkhead at x 0.371 m, 139 mm cantilever: 565 N fwd + 46 Nm, 283 N down + 39 Nm, 94 N side (ult); bears on neither shell nor panel. `install`/`lam`; sled or analysis. |
| **R-SD-LE-6** | Launch fatigue, new path: 246 N aft per launch on the tray (5.87 g corner peak); the main pack's 886 N (26E R-SD-SHOE-1) stands. `ops` states the launch count; `install` the spectrum. |
| **R-SD-LE-7** | Closure panel: proof to 318 Pa both ways (17 N, 8 fasteners), framed to the bulkhead, carrying the nose crush block's landing reaction `rec` computes; flush to the OML. |
| **R-SD-LE-8** | `prop`/`mass` carry CD_TRIM_CRUISE 0.00249 (+47 W, -9.9 min); a -1.72 deg tail shim (i_t -7.22) is the priced option (0.00236); `fcs` carries -3.13 deg steady elevator. |
| **R-SD-LE-9** | `dyn`/`fcs`: gimbal disturbances — 0.454 Nm yaw (pair slewing), 2.75 Nm yaw (one pod broadside at V_C) = 0.87 deg rudder; gyro 19.5 mNm. |
| **R-SD-LE-10** | `rec`: airbag stroke >= 327 mm at 0.65 efficiency onto 6 g (pack), contact plane = belly (held 327 mm up, 26E 471); canopy S_o 60.71 m^2; reefing as R-SD-REEF. |
| **R-SD-LE-11** | Gimbal stow interlock before deployment: az aft, el 0 (a mast at el -45 reaches z -202 mm, below the belly at -133); `fcs`/`ops`. |
| **R-SD-LE-12** | `flutter`: V_flutter >= 28.83 m/s EAS (1.2 V_D), mast pods as 0.60 kg at 1.50 m; R-SD-GVT-1 stands. |

The 26E's R-SD-NP, R-SD-SHOE-1, R-SD-PACK-1, R-SD-BOOM, R-SD-FLUT-1, R-SD-GVT-1, R-SD-REEF, R-SD-XWIND and R-SD-REC-MASS stand on the common parts; R-SD-GIMBAL-LAND is retired with the turret.

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 2: STRUCTURES AND DYNAMICS OF THE EW FIT ON THE FROZEN FRAME
================================================================================================

1. FLIGHT ENVELOPE (EAS, sea level) — the EW fit beside the 26E, both read live
                         26E (frozen)   26E-LE   delta   basis
  mass, kg                      61.57    61.41  -0.161   pd.MTOW, mass-matched to the 26E
  wing loading, N/m^2          135.69   135.34  -0.354   same S_REF
  V_S1, m/s                     12.81    12.79  -0.017   CLmax 3-D, the frame's
  V_A, m/s                      24.97    24.94  -0.033   V_S1 sqrt(3.8)
  V_C, m/s (derived)            16.65    16.63  -0.022   min power at 1,500 m = 17.90 TAS
  V_Cmax, m/s                   21.65    21.62  -0.028   1.30 V_C (the 26E's decision)
  V_D, m/s                      24.05    24.02  -0.031   V_Cmax x 1.1111 (USAR.335)
  gusts on the frozen wing (CS-VLA 341 via sd26e.gust_n), Ude 15.24 / 7.62 m/s EAS:
  at        26E mu     Kg           n +/-   LE mu     Kg           n +/-     dn g
  VC          6.89  0.497  +3.725/ -1.725    6.87  0.497  +3.726/ -1.726  +0.0005
  VCmax       6.89  0.497  +4.543/ -2.543    6.87  0.497  +4.543/ -2.543  +0.0006
  VD          6.89  0.497  +2.968/ -0.968    6.87  0.497  +2.968/ -0.968  +0.0003
  manoeuvre floor +3.8 g; stall-limited at V_Cmax 2.86 g (26E 2.86); attainable negative -2.28
  g.
  LIMIT +4.543 / -2.285 g, ULTIMATE +6.815 / -3.427 g, governing: gust at V_Cmax (26E +4.543 /
  -2.285, gust at V_Cmax).
  The EW fit is 0.161 kg lighter at a 0.022 m/s lower V_C: it pulls MORE gust g by 0.0006 g
  (+0.013%). The gust INCREMENT in load, dn x m g = rho V a Kg Ude S / 2, grows with mass only
  through Kg, so a lighter fit pulls more g but less root load — section 2 checks the wing at
  every fit.
  fit                                                   kg   n_lim   n_ult   governing
  full EW set: core, 2 mast gimbals, DOM             61.41  +4.543  +6.815   gust at V_Cmax
  masts removed (workshop swap), DOM on              60.06  +4.588  +6.882   gust at V_Cmax
  DOM removed, masts on                              61.07  +4.554  +6.832   gust at V_Cmax
  masts and DOM removed (transit fit)                59.72  +4.599  +6.899   gust at V_Cmax
  bare frame: core, masts and DOM all removed        58.76  +4.632  +6.948   gust at V_Cmax
  lightest fit 58.76 kg pulls +4.632 g limit (+0.089 g over the full set); V_A (24.94) exceeds
  V_C: the design factor is reached only by a gust, as on the 26E. Every figure is a
  standard-day EAS figure.

================================================================================================
2. THE FROZEN WING AGAINST THE EW LOADS — Schrenk, 15.25 kg wing relieved, 0.60 kg at y 1.50 m
================================================================================================
  case                                          n  root V N  root M Nm  tip N/m
  26E limit                                +4.543    1005.1     1480.9    109.3
  26E ULTIMATE                             +6.814    1507.6     2221.3    164.0
  26E-LE full set, limit                   +4.543    1001.7     1475.8    109.0
  26E-LE full set, ULTIMATE                +6.815    1502.5     2213.7    163.4
  full-set ultimate root moment 2213.7 Nm = -0.343% of the 26E's; mast relief off at the same
  mass 2274.5 Nm (+2.75%).
  EVERY FIT at its own gust g (masts on = hung mass relieves; masts off = no relief):
  fit                                          kg   n_ult  M_ult Nm  V_ult N  masts
  full EW set: core, 2 mast gimbals, DOM    61.41  +6.815    2213.7   1502.5  on 
  masts removed (workshop swap), DOM on     60.06  +6.882    2229.5   1512.0  off <- GOVERNING
  DOM removed, masts on                     61.07  +6.832    2202.3   1494.8  on 
  masts and DOM removed (transit fit)       59.72  +6.899    2218.1   1504.3  off
  bare frame: core, masts and DOM all re    58.76  +6.948    2185.6   1482.2  off
  Governing wing case: 'masts removed (workshop swap), DOM on' — 2229.5 Nm, +0.368% against the
  26E's 2221.3 Nm. The masts-off fit loses the hung mass's relief at 1.50 m and nearly all of
  its own lift reduction: a workshop swap is NOT a lighter wing case, it is the heaviest by a
  hair.

  THE FROZEN SPAR (sd26e.spar_size on the 26E's 2221 Nm / 1508 N): root depth 103.6 mm, cap
  110.6 mm^2 (stiffness-driven), web 1.50 mm (buckling-driven). Checked, NOT re-sized, at the
  governing EW case; the deflection is the frozen cap's M/EI integral on the case's own moment
  shape:
  criterion                            allowable         26E      26E-LE   MS 26E    MS LE
  cap stress at ultimate, MPa              340.0       193.7       194.4   +0.755   +0.749
  web shear at ultimate, MPa                45.0         9.7         9.7   +3.640   +3.626
  web shear vs buckling, MPa                16.8         9.7         9.7   +0.733   +0.728
  tip deflection at limit, mm (target)       166.8       166.8       165.6   +0.000   +0.007
  -> STRENGTH: the frozen wing HOLDS at the EW fit, least margin +0.728 (web_buckle); the cap
  margin is the strength margin a stiffness-driven cap carries. STIFFNESS: the 5% tip-deflection
  sizing TARGET is met on the governing fit by 0.70% (1.2 mm); on the full EW set the tip sits
  at 166.2 mm (-0.34%). It is a target read back, not an allowable, and the skins are not in it
  (as on the 26E). No laminate changes. R-SD-LE-1 records it.

================================================================================================
UPSTREAM FINDING — fischer26e_sd checks its wing at one fit; its masts-off fit is the harder one
================================================================================================
  fischer26e_sd.loads_report / spar_report evaluate the root loads at MTOW with the mast gimbal
  hung (sd26e.spanwise_loads defaults). The 26E's CG_CASES include two masts-removed fits;
  lighter, with no point-mass relief and a higher gust g, they load the root MORE. Re-read with
  the 26E's own functions:
  26E fit                                        kg   n_ult  M_ult Nm  tip mm  masts
  full set: cooled gimbal, Starlink, masts    61.57  +6.814    2221.3   166.8  on 
  salvage EO gimbal, Starlink, masts, dome    58.80  +6.953    2127.1   159.8  on 
  full set, masts removed (workshop swap)     60.07  +6.888    2232.3   165.8  off <- governing
  salvage gimbal, masts removed               57.30  +7.031    2137.5   158.8  off
  full set, no Starlink (LOS-only sortie)     60.31  +6.876    2178.9   163.6  on 
  salvage gimbal, no Starlink, masts remov    56.04  +7.098    2093.3   155.5  off
  Corrected numbers for the frozen layer: governing ultimate root moment 2232.3 Nm (published
  2221.3, +0.495%) and root shear 1513.9 N on 'full set, masts removed (workshop swap)'; cap
  stress 194.7 MPa, MS +0.746 (published +0.755); web 9.7 MPa. The strength margins hold. The
  tip deflection is NOT exceeded by it: the lighter fit's lift leaves the outboard wing, which
  the tip integral weights most, so its tip sits at 165.8 mm and the full set's 166.8 mm stays
  the maximum (the 166.8 mm target). Symbols: sd26e.loads_report / spar_report / joint_report
  (root cap load 21.54 kN against the published 21.43). Not edited (frozen); a 0.5% finding,
  recorded.

================================================================================================
3. THE JOINTS THE EW FIT CHANGES OR ADDS
================================================================================================
  3a MAST-GIMBAL PYLON at y 1.501 m: 0.60 kg hung 120 mm below the wing on lam's 26E hardpoint
  (4 x M5 inserts on a 60 mm square, CITED fischer26e_lam).
     slew reaction: triplet 3 x 100 g rods of 300 mm at 35 mm offset -> I 9.37 g m^2; rotating
     pod 150 g -> 0.092 g m^2; I_slew 9.46 g m^2 (ASSUMED build-up). S-curve to 3 rad/s in 250
     ms (ASSUMED): peak 24 rad/s^2 -> T_slew 0.227 Nm per gimbal, 0.454 Nm for the pair; H 28.4
     g m^2/s at peak rate.
     drag at V_D 24.02 m/s EAS (q 353 Pa): CdA 117.6 cm^2 per gimbal (the frame's own build-up)
     -> 4.2 N limit, 6.2 N ult, drop moment 0.75 Nm. Inertial: flight n_ult 6.81 g -> 40.1 N
     down; crash fwd 13.5 g -> 79.4 N with a 9.53 Nm drop moment; down 39.7 N; side 13.2 N.
     case        V/bolt N  T/bolt N  brg MPa  MS shear  MS tens MS brg x1.5
     flight           3.6      16.3     0.18   +1761.1   +610.3      +705.7
     crash           20.1      89.4     1.01    +311.1   +110.2      +124.2
     governing: crash, least MS +110.2. The slew torque is 9.97% of the crash bolt shear: an FCS
     disturbance (section 5), not a structural case. R-SD-LE-2 hands `lam` the load set;
     R-SD-LE-3 makes the pylon a FUSE releasing upward between 40 and 80 N (1.0-2.0 x the
     positive flight ultimate, ASSUMED band; the negative-g upward ultimate is 20 N), because
     section 6 shows the pod is the first ground contact on a rolled touchdown.

  3b DOM MOUNT on the pod crown at x 2.692 m: 0.30 kg, 120 x 80 mm, centroid 40 mm up; ASSUMED 4
  x M4 on the base diameter.
     n_ult 20.0 N; crash fwd 39.7 N -> 1.59 Nm overturning; down 19.9 N; drag at V_D 0.85 N
     (1.27 ult). Per bolt: tension 18.3 N (MS +336), shear 9.9 N, bearing in the 2 mm face 1.24
     MPa (MS +100.5 with x1.5).
     The loads are trivial; the two real items are the FACE PULL-THROUGH of a thin sandwich skin
     under 18 N per bolt (a bonded doubler, `lam` — R-SD-LE-4a) and the canopy bridle that
     leaves the hatch 0.303 m ahead of the DOM and passes over it (`rec` — R-SD-LE-4b).

  3c FORWARD PACK MODULE + SDR CORE in the nose: 3.421 + 0.850 = 4.271 kg at x 0.232 m, z -0.132
  m.
     LOAD PATH: the 26E's crash keel starts at the gimbal bulkhead, x 0.371 m. The tray is 139
     mm AHEAD of it and 82 mm below the keel line, with only the round nose shell in front. It
     must hang from the bulkhead, not rest on the shell or the closure panel. Design set
     (ultimate, not simultaneous):
     case                                          g        N   at the bulkhead
     USAR.561 forward crash                    13.50    565.4   axial + 46.4 Nm offset couple
     USAR.561 down                              6.75    282.7   39.3 Nm cantilever
     USAR.561 side                              2.25     94.2   13.1 Nm
     airbag landing, 6 g limit x SF             9.00    377.0   52.4 Nm cantilever
     launch, corner peak (limit, each launch)   5.87    245.9   AFT (5.68 g + sin theta)
     The main pack's shoe path (26E R-SD-SHOE-1) is 886 N per launch here (889 on the 26E); the
     forward module ADDS 197 N per launch on a NEW path. The 26E's largest load, 2.04 kN of
     main-pack crash retention, is unchanged (same module). R-SD-LE-5 (tray) and R-SD-LE-6
     (launch fatigue) carry these to `install`/`lam`.

  3d TURRET-WELL CLOSURE PANEL over the 262 mm aperture (0.0539 m^2), 0.25 kg (layer 1).
     pressure at V_D: Cp band -0.60..+0.40 (ASSUMED) x q 353 Pa -> 212 Pa limit, 318 Pa ult =
     17.2 N on the panel; 8 fasteners at 2.14 N each; bonded frame 15 mm x 823 mm at 1.39 kPa
     (MS +7197).
     Air load does not size this panel. What does: (i) the nose crush block (79 g, the 26E's,
     under the turret at x 0.22 m) now sits under the PANEL and delivers the landing slap
     through it; (ii) if the tray bore on the panel it would see 283 N in the down crash — it
     must not (R-SD-LE-5). R-SD-LE-7: proof the panel to 318 Pa both ways and to the crush-block
     reaction `rec` computes; frame it to the bulkhead; flush to the OML (layer 1's R-LE-PANEL,
     no excrescence).

  3e CATAPULT SHOE AND ROOT LUG — frozen parts, EW loads
     shoe: corner peak 5.871 g x 61.41 kg x 1.5 = 5.303 kN ult vs the frozen 5.331 kN -> +0.516%
     under it; 4 x M8 single shear MS +11.13; bearing 41.4 MPa, MS +3.56.
     root lug: cap load 21.51 kN (26E 21.43); bolts MS +4.98; bearing 113.4 MPa on 5.93 mm vs
     189 -> MS +0.667, x1.5 attachment factor MET (26E +0.673).
     booms: tail ultimate 763.2 N (gust 402.1 + trim 106.7, x1.5) vs the 26E's 764.4; the frozen
     50 mm / 1.25 mm tube at 324.6 MPa -> MS +0.232 (26E +0.231); f1 22.0 Hz unchanged.

================================================================================================
4. STATIC STABILITY AND TRIM ON THE EW ENVELOPE — frozen tailplane, frozen incidence
================================================================================================
  neutral point 42.65% MAC (the frame's: same pod, same tail; handbook downwash 0.305, R-SD-NP
  stands). CG envelope 23.77% .. 26.24% MAC (26E 23.13% .. 35.57%); static margin fwd 18.88% /
  aft 16.41% against gates 30% / 5% -> MET; the full EW set sits at 25.28% with 17.36% of
  margin.
  THE TAIL IS A COMMON PART: I_TAIL_DEG -5.5 deg was set for the 26E's envelope mid-point 29.35%
  MAC. The EW fit's design CG 25.28% is 4.07% MAC FORWARD of that and +0.95% against the 26E's
  own full-set CG (24.33%): the EW fit flies where the 26E's full set flew, with the tail
  downloading, and never visits the aft half of the 26E's envelope.
  trim across the envelope (sd26e.trim at i_t -5.5) at V_C 16.63 EAS, at 1.3 V_S1 = 16.63 (which
  IS V_C: the derived cruise sits on the 1.3 Vs floor, so one row) and at the 26E's own slow
  case 1.1 V_S1 = 14.07:
  fit                                               case     V  alpha   CL_w   CL_t    d_e
  full EW set: core, 2 mast gimbals, DOM             V_C 16.63   6.40  0.826 -0.228  -3.13
  full EW set: core, 2 mast gimbals, DOM          1.1 Vs 14.07  10.16  1.141 -0.209  -7.36
  masts removed (workshop swap), DOM on              V_C 16.63   6.20  0.810 -0.242  -3.26
  masts removed (workshop swap), DOM on           1.1 Vs 14.07   9.90  1.118 -0.228  -7.54
  DOM removed, masts on                              V_C 16.63   6.37  0.824 -0.250  -3.70
  DOM removed, masts on                           1.1 Vs 14.07  10.13  1.138 -0.239  -8.16
  masts and DOM removed (transit fit)                V_C 16.63   6.18  0.808 -0.263  -3.84
  masts and DOM removed (transit fit)             1.1 Vs 14.07   9.86  1.116 -0.258  -8.34
  bare frame: core, masts and DOM all removed        V_C 16.63   5.95  0.789 -0.209  -2.05
  bare frame: core, masts and DOM all removed     1.1 Vs 14.07   9.55  1.089 -0.183  -5.87
  largest trim deflection 8.34 deg ('masts and DOM removed (transit' at 14.07 m/s) of 17.5
  available (70% of 25) -> MET; at V_C the worst is 3.84 deg. The 26E's worst by the same rule
  was 8.98 deg. Full set at V_C: -3.13 deg (26E -3.77).

  TRIM DRAG AT CRUISE (the penalty layer 1's untrimmed polar does not carry; EXPORT):
  case                                     CG   d_e   CL_t  dCDi_w  dCDi_t  dCD_de     dCD   L/D
  26E-LE full EW set (design fit)      25.28% -3.13 -0.228 0.00187 0.00049 0.00013 0.00249 15.25
  26E-LE forward limit                 23.77% -4.16 -0.263 0.00216 0.00065 0.00023 0.00304 15.09
  26E-LE aft limit                     26.24% -2.48 -0.206 0.00169 0.00040 0.00008 0.00217 15.34
  26E-LE full set, shim -1.72 deg      25.28% -0.00 -0.228 0.00187 0.00049 0.00000 0.00236 15.29
  26E full set at its cruise (live)    24.33% -3.77 -0.250 0.00205 0.00059 0.00019 0.00283 14.15
  26E envelope mid (the tail's design  29.35% -0.41 -0.137 0.00111 0.00018 0.00000 0.00129 14.55
  CD_TRIM_CRUISE 0.00249 = +4.99% of the cruise CD 0.04988: L/D 16.01 -> 15.25 trimmed (layer 1
  publishes 16.01). Priced: +46.6 W of the 933 W propulsive share, -9.9 min of the 3.92 h
  station. The 26E's own full set paid 0.00283 at its cruise; the EW fit pays -0.00034 against
  it — slightly LESS, because its design CG is +0.95% MAC aft of the 26E's full set.
  The elevator term (0.00013) uses one new coefficient (1.1e-04/deg^2, Hoerner); the induced
  terms are the frame's own k and tail geometry. A -1.72 deg shim under the common tailplane
  (i_t -7.22 deg zeroes the elevator on the design fit; -7.33 at the EW mid-CG) would cut the
  penalty to 0.00236 (-9.4 min) at no part change — the download itself stays; a priced option,
  R-SD-LE-8, not adopted here. `prop` and `mass` shall carry CD_TRIM_CRUISE on the station
  power; `fcs` the -3.13 deg steady elevator.

================================================================================================
5. CONTROL AND CROSSWIND AT THE 26E-LE'S SPEEDS — sd26e's authority functions, with the delta
================================================================================================
  quantity                                      26E   26E-LE   delta   note
  pb/2V at V_C, rad                           0.138    0.138  +0.000   floor 0.07; speed-free
  roll rate at V_C, deg/s                    39.384   39.332  -0.051   V_C 16.65 -> 16.63
  roll rate at 1.2 V_S1, deg/s               36.354   36.307  -0.047   V_S1 12.81 -> 12.79
  sideslip, 8 m/s xwind at exit, deg         27.493   27.524  +0.031   
  rudder to hold it, deg                     53.843   53.903  +0.060   of 25: FAILED, as the 26E
  crosswind LIMIT at rail exit, m/s           3.483    3.478  -0.005   R-SD-XWIND stands (`ops`)
  The authority is the frozen tail's; the deltas are the 0.16 kg and the speeds, nothing else.
  THE GIMBALS AS DISTURBANCES (hand to `dyn`/`fcs`, R-SD-LE-9):
    both gimbals slewing together: 0.454 Nm yaw = 0.143 deg of rudder at V_C (3.2 Nm/deg)
    one pod broadside, one aligned, at V_C: 2.75 Nm yaw = 0.87 deg of rudder
    gyroscopic couple of a slewing triplet at the full-aileron roll rate: 19.5 mNm
  None of these is a structural case; the broadside asymmetry is the one the autopilot will
  notice.

================================================================================================
6. RECOVERY AT THE EW-FIT MASS — the 26E's canopy family, no proud turret ball
================================================================================================
  quantity                                      26E   26E-LE   basis
  canopy S_o, 5.0 m/s, mountain field, m^2    60.87    60.71   canopy_area(m), linear: -0.26%
  canopy D_o, m                                8.80     8.79   cross, C_D 0.75
  full-open shock at V_D, kN (inf. mass)      17.80    17.71   V_D 24.05 -> 24.02
    as a load factor, g                       29.48    29.40   wing limit 4.54 g: FAILED
  full-open speed at n_limit, m/s EAS          9.44     9.44   0.74 V_S1: REEF (R-SD-REEF)
  airbag stroke, mm                          326.83   326.83   6 g on the PACK, not the turret
  pod height at bag contact, mm              470.93   326.83   no ball: 144 mm less bag height
  landing energy, J                          769.66   767.65   a LIMIT load, x1.5
  THE GOVERNING LANDING LIMIT is no longer a dewar: it is the cells. The pack's allowable is the
  frame's own 6 g (CAT_G_MAX, the catapult rule's basis; ASSUMED there, CITED here). At 6 g x
  1.5: main pack 1359 N on its retention, forward tray 377 N on the bulkhead (52.4 Nm).
  R-SD-LE-10 gives `rec` the stroke (327 mm at 0.65 efficiency), the contact plane (the belly)
  and the g.

  ROLLED TOUCHDOWN — what touches first once the bag has stroked (geometry from the frame's
  stations). Lowest point: 26E the ball at z -277 mm; 26E-LE the belly at z -133 mm. Mast pod
  bottom z -25 mm at y 1.50 m; wing lower surface at the tip z +249 mm at y 3.34 m (2 deg
  dihedral from the pod crown, ASSUMED placement).
  roll to first contact, deg                    26E   26E-LE
  mast-gimbal pod                               9.5      4.1
  wing tip                                      9.0      6.5
  -> on the 26E-LE the MAST POD touches first, at 4.1 deg of roll (before the tip at 6.5); the
  26E's ball bought 5.4 deg of roll margin the EW fit no longer has. Under a swinging canopy
  this is a routine landing, not an upset. Hence R-SD-LE-3 (the pylon is a fuse) and R-SD-LE-11:
  masts stowed at el 0 before deployment — a mast at el -45 deg reaches z -202 mm, BELOW the
  belly, and would be the first thing to touch on a level landing. R-SD-REEF, R-SD-REC-MASS and
  the minimum deployment height stay `rec`'s, as on the 26E.

================================================================================================
7. AEROELASTIC REQUIREMENTS AT THE NEW V_D — hand to `flutter` and `dyn`
================================================================================================
  frozen box GJ at root 102,323 Nm^2; strip-theory divergence 405.8 m/s EAS vs 1.2 V_D 28.8 ->
  MET (crude; `flutter` computes it).
  R-SD-LE-12: V_flutter >= 1.2 V_D = 28.83 m/s EAS (26E 28.87, -0.04), all surfaces
  mass-balanced, with the mast pods as 0.60 kg point masses at 45% semi-span and I_slew 9.46 g
  m^2 about a vertical axis — the same pods the 26E carried: the wing's flutter case is the
  26E's. R-SD-GVT-1 stands (four modes before flight).
  nose pitch inertia about the CG: out 7.64 kg m^2 (turret + Starlink), in 7.13 kg m^2 (module,
  core, panel, coax): -0.51 kg m^2 on the pod's pitch mode — `dyn` composes the full tensor; the
  booms' f1 22.0 Hz is unchanged.

================================================================================================
8. DELTA AGAINST THE 26E — every figure above, 26E live from fischer26e_sd, 26E-LE, cause
================================================================================================
  quantity                            26E (frozen)    26E-LE    delta   cause
  MTOW, kg                                   61.57     61.41    -0.16   swap, mass-matched (pd)
  V_C EAS, m/s                               16.65     16.63    -0.02   derived cruise, 1,500 m
  V_Cmax, m/s EAS                            21.65     21.62    -0.03   1.30 V_C
  V_D, m/s EAS                               24.05     24.02    -0.03   V_Cmax / 0.9
  V_S1, m/s EAS                              12.81     12.79    -0.02   mass
  V_A, m/s EAS                               24.97     24.94    -0.03   mass
  n limit positive, g                         4.54      4.54    +0.00   gust V_Cmax; lighter: +g
  n limit negative, g                        -2.28     -2.28    +0.00   gust floor
  root moment ult, Nm (governing)          2221.29   2229.46    +8.17   masts-off fit governs
  root shear, ultimate, N                  1507.65   1512.02    +4.37   
  cap stress MS                              0.755     0.749   -0.006   frozen spar
  web shear MS (vs buckling)                 0.733     0.728   -0.005   frozen web
  tip deflection MS at limit                 0.000     0.007   +0.007   frozen cap
  root lug bearing MS                        0.673     0.667   -0.006   frozen lug
  catapult shoe ultimate, kN                  5.33      5.30    -0.03   corner peak g x mass
  tail ultimate load, N                     764.43    763.25    -1.18   V_Cmax, n, mass
  boom stress MS                             0.231     0.232   +0.002   frozen tube
  pylon vertical ult, N                      40.09     40.10    +0.01   same pod, new n
  pylon slew torque, Nm                       0.00      0.23    +0.23   NEW: F.7A 3 rad/s slew
  nose item under crash, kg                   3.97      4.27    +0.30   turret -> tray, new path
  CG forward limit, % MAC                   23.13%    23.77%   +0.64%   what is fitted
  CG aft limit, % MAC                       35.57%    26.24%   -9.33%   no turret; strings fwd
  neutral point, % MAC                      42.65%    42.65%   +0.00%   same pod, same tail
  full-set elevator at V_C, deg              -3.77     -3.13    +0.65   frozen i_t
  worst trim elevator, deg                    8.98      8.34    -0.64   both at 1.1 Vs, all fits
  trim drag at cruise, dCD                 0.00283   0.00249 -0.00034   EXPORT CD_TRIM_CRUISE
  roll rate at V_C, deg/s                    39.38     39.33    -0.05   
  crosswind limit at exit, m/s                3.48      3.48    -0.00   R-SD-XWIND stands
  canopy S_o, m^2                            60.87     60.71    -0.16   mass
  full-open shock at V_D, kN                 17.80     17.71    -0.09   V_D, S_o
  airbag stroke, mm                         326.83    326.83    +0.00   6 g on the pack, no ball
  pod height at bag contact, mm             470.93    326.83  -144.10   no proud ball
  roll to mast-pod strike, deg                9.52      4.10    -5.42   belly is the low point
  1.2 V_D for flutter, m/s EAS               28.87     28.83    -0.04   

  COMMON PARTS confirmed by this layer: wing, spar, root lug, catapult shoe, tail, booms,
  tailplane incidence, canopy family (re-sized by mass only). CHANGED or NEW: pylon
  qualification (slew, fuse), DOM doubler, forward tray, closure panel, airbag height, gimbal
  stow interlock, CD_TRIM_CRUISE.

================================================================================================
9. REQUIREMENTS ISSUED BY THIS LAYER (R-SD-LE-n) — each with its acceptance number
================================================================================================
  R-SD-LE-1    The frozen wing holds at the EW fit: least strength margin +0.728 (web_buckle) on
              the governing fit 'masts removed (workshop swap' at 2229 Nm; tip at 166.2 mm
              against the 166.8 mm target; no laminate change. `lam` re-reads its 26E wing
              unchanged.
  R-SD-LE-2    `lam` qualifies the mast-gimbal hardpoint to: 40 N down (flight ult), 79 N fwd +
              9.5 Nm (crash), 6.2 N drag at V_D, 0.34 Nm slew torque (ult).
  R-SD-LE-3    The pylon-to-wing joint is a designed FUSE: releases upward between 40 and 80 N
              (1.0-2.0 x flight ult), so a mast-pod ground strike at 4.1 deg roll does not
              damage the wing pad. Drop-tested.
  R-SD-LE-4    DOM: (a) a bonded doubler under the 4 x M4 base, face pull-through >= 27 N per
              bolt; (b) `rec` proves the canopy bridle clears the DOM 0.30 m behind the hatch at
              deployment.
  R-SD-LE-5    Forward tray (4.27 kg: module + core) hangs from the gimbal bulkhead at x 0.371
              m, 139 mm cantilever: 565 N fwd + 46 Nm, 283 N down + 39 Nm, 94 N side (ult);
              bears on neither shell nor panel. `install`/`lam`; sled or analysis.
  R-SD-LE-6    Launch fatigue, new path: 246 N aft per launch on the tray (5.87 g corner peak);
              the main pack's 886 N (26E R-SD-SHOE-1) stands. `ops` states the launch count;
              `install` the spectrum.
  R-SD-LE-7    Closure panel: proof to 318 Pa both ways (17 N, 8 fasteners), framed to the
              bulkhead, carrying the nose crush block's landing reaction `rec` computes; flush
              to the OML.
  R-SD-LE-8    `prop`/`mass` carry CD_TRIM_CRUISE 0.00249 (+47 W, -9.9 min); a -1.72 deg tail
              shim (i_t -7.22) is the priced option (0.00236); `fcs` carries -3.13 deg steady
              elevator.
  R-SD-LE-9    `dyn`/`fcs`: gimbal disturbances — 0.454 Nm yaw (pair slewing), 2.75 Nm yaw (one
              pod broadside at V_C) = 0.87 deg rudder; gyro 19.5 mNm.
  R-SD-LE-10   `rec`: airbag stroke >= 327 mm at 0.65 efficiency onto 6 g (pack), contact plane
              = belly (held 327 mm up, 26E 471); canopy S_o 60.71 m^2; reefing as R-SD-REEF.
  R-SD-LE-11   Gimbal stow interlock before deployment: az aft, el 0 (a mast at el -45 reaches z
              -202 mm, below the belly at -133); `fcs`/`ops`.
  R-SD-LE-12   `flutter`: V_flutter >= 28.83 m/s EAS (1.2 V_D), mast pods as 0.60 kg at 1.50 m;
              R-SD-GVT-1 stands.
  The 26E's R-SD-NP, R-SD-SHOE-1, R-SD-PACK-1, R-SD-BOOM, R-SD-FLUT-1, R-SD-GVT-1, R-SD-REEF,
  R-SD-XWIND and R-SD-REC-MASS all stand on the common parts; R-SD-GIMBAL-LAND is RETIRED (no
  turret) and replaced by R-SD-LE-3 / R-SD-LE-10 / R-SD-LE-11.

  selfcheck: 81 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * slew inertia build-up: 3 x 100 g masts as rods pivoted at the pod axis + half the pod mass
  rotating
      F.7A gives the masses, not the layout; `ew` replaces it with the gimbal's drawing
  * S-curve ramp 250 ms to the 3 rad/s peak (peak acceleration 2x the ramp mean)
      no page states the acceleration; `ew`/`dyn` take it from the gimbal's controller
  * pylon fuse band 1.0-2.0 x the flight vertical ultimate
      a design decision written as a requirement; `lam` sets the pin
  * DOM mount 4 x M4 on the dome base diameter; panel 8 fasteners, 15 mm bonded flange, 10 MPa
  design lap shear
      layout choices; `lam`/`mfg` replace them
  * closure-panel Cp band -0.60 .. +0.40 at V_D
      a belly panel under a round nose at alpha; `loft`/`env` refine
  * pod face 2 mm, A4-70 tensile 700 MPa, ISO 898 stress areas
      class/standard figures, cited inline
  * elevator profile-drag increment 1.1e-4 per deg^2 on the tail area
      Hoerner plain-flap class figure; the one new trim-drag coefficient
  * the pack's landing allowable = the frame's CAT_G_MAX (6 g)
      the catapult rule already assumes it; install's 9 g is the crash, not a landing figure
  * mast pod centred at the mass row's z; wing lower surface on the pod crown with the stated
  dihedral
      loft's stations; the roll-to-strike angles move with them
  * tail-load scaling: gust term ~ V_Cmax, trim term ~ (n-1) m
      sd26e.tail_load_ult has no arguments; its own proportionalities are applied

================================================================================================
NOT IN THIS LAYER — the next ones
================================================================================================
  - the pylon pad and fuse pin, the forward tray, the DOM doubler and the panel laminate (lam,
  install)
  - the airbag's integrated landing with the belly as the contact plane and the crush block
  (rec)
  - flutter of the frozen wing and tail at the new V_D with the pods as point masses (flutter)
  - the full inertia tensor, the modes and the gimbal slew as a disturbance (dyn, fcs)
  - the station power with CD_TRIM_CRUISE on it (prop, mass)
  - the launch count and spectrum for the tray's fatigue case (ops, install)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
