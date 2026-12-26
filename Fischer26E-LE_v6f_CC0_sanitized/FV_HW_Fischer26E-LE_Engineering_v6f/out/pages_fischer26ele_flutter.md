<a id="fischer26ele-flutter"></a>
<!-- page: /chapters/fischer26ele-flutter.html | slug: fischer26ele-flutter -->

```yaml
id: "F.LE-FLUTTER"
title: Fischer 26E-LE — Aeroelasticity and Fatigue of the Frozen Frame at the EW Fit
cluster: FISCHER26
source: /chapters/fischer26ele-flutter.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-FLUTTER"]
related: ["F.E-SD", "F.E-LAM", "F.7LE", "F.7A"]
influences: ["F.LE-FCS", "F.LE-MFG", "F.LE-DYN"]
status: reference
trl: 2
```

## Fischer 26E-LE — Aeroelasticity and Fatigue of the Frozen Frame at the EW Fit

*Source page:* `/chapters/fischer26ele-flutter.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-FLUTTER

*Summary:* The 26E's wing box, tail and booms — `lam`'s laminate as `fischer26e_flutter.py` models it — against what the EW fit asks of them: a lower V_D and its 1.2 V_D flutter requirement, a workshop fit with the mast pods removed (never modelled on the 26E), the tip deflection at the governing EW limit case for the proof test, the tail on the booms re-swept, and Miner fatigue on the 26E-LE's own sortie — the shoe path, the new forward-tray launch path, the gust spectrum over a station leg 2.4× longer. Every finite-element, p-k and S-N function is the parent's, called at layer 1–2's numbers. Computed by `fischer26ele_flutter.py`; this page is generated from it.

> **KEY TAKEAWAY:** Nothing structural moved and the file proves it: the wing's flutter speed **210.6 m/s EAS** and the tail-on-booms' **58.3 m/s EAS** are the 26E's to the last digit (same box, same 0.60 kg pods at 45% semi-span, same tube), and the nose mass swap (-0.51 kg m² of pitch inertia) reaches the pod's pitch mode, not the booms'. What moved is the requirement — V_D 24.02 m/s against 24.05, so 1.2 V_D = **28.83 m/s EAS** — and the binding tail clears it by **+102%**, met on `lam`'s predicted tube modulus and OPEN until it is measured (closure at 3.85 GPa, the CLT value is ×1.97). Two things are new. The **masts-removed fit** — a flight configuration the parent never modelled — raises first bending to 7.03 Hz (+1.0%) and flutters at 212.0 m/s; `fcs`'s notch must cover both fits (R-FLUT-LE-6). And the **forward tray's launch path** (246 N aft every launch, 251 N down every landing on hangers nobody has built) is the shortest fatigue life in the aircraft at 57,753 sorties on an ASSUMED S-N — still 58× the 1,000-sortie target (222 days of continuous screen at the fleet's 4.51 sorties per airframe per day), and vertically it is the 6 g airbag landing, not the 4.5 g crash, that sizes it. The proof-test prediction for `mfg`'s ATP is **103 mm (79–133)** on the governing masts-off case at 4.59 g, replacing layer 2's 166 mm caps-only read-back. Two upstream defects in the parent's fatigue bookkeeping are recorded (pack launch load at the mean rail g; tail fatigue loads divided by SF twice); neither changes a verdict. TRL 2.

### 1. The frozen wing: same box, same pods, new requirement

V_D 24.02 m/s EAS (26E 24.05); requirement V_flutter ≥ 1.2 V_D = 28.83 m/s EAS (26E 28.87). The full-set modal model is the parent's, rebuilt by the same assembly and asserted identical; the masts-removed fit drops only the pod (the servo and `lam`'s hardpoint stay):

| Mode | full set, skin restrained | skin free | masts off, restrained | masts off, free | shift |
|---|---:|---:|---:|---:|---:|
| bending 1 | 7.51 | 6.41 | 7.58 | 6.47 | +1.0% |
| bending 2 | 34.84 | 29.18 | 37.54 | 31.44 | +7.7% |
| bending 3 | 91.39 | 76.00 | 94.29 | 78.69 | +3.2% |
| torsion 1 | 57.28 | 57.28 | 58.06 | 58.06 | +1.4% |
| torsion 2 | 133.82 | 133.82 | 136.34 | 136.34 | +1.9% |

**F1_BAND** (full EW set, exported) 6.41–7.51 Hz; masts off 6.47–7.58 Hz.

| Flutter case | V_f m/s EAS | f_f Hz | V_f / V_D | margin on 1.2 V_D | |
|---|---:|---:|---:|---:|---|
| wing, full EW set (= the 26E's wing), skin restrained | 210.6 | 36.0 | 8.77 | +631% | met |
| wing, full EW set, skin free | 209.4 | 35.5 | 8.72 | +626% | met |
| wing, masts removed (workshop fit) | 212.0 | 37.3 | 8.83 | +636% | met |
| tail on the booms (binding) | 58.3 | 8.8 | 2.43 | +102% | met |

The wing's flutter speed is a property of the wing: the 26E-LE's 210.6 m/s is the 26E's 210.6, read live. The masts-off fit flutters at 212.0 m/s (+0.7%); both clear the requirement by a factor of 7.3. Divergence 294 m/s EAS = 12.2 V_D (met); reversal 231 m/s = 9.6 V_D; roll effectiveness 0.998 at V_C, 0.996 at V_D (26E 0.996).

### 2. Tip deflection at the 26E-LE's limit load — the proof-test prediction

Governing EW case (layer 2's `sd.WING_GOV`): 'masts removed (workshop swap), DOM on', 60.06 kg at +4.588 g limit, pods off; root moment 1,486.3 Nm limit (full set 1,475.8; 26E 1,480.9). Integrated on the parent's full box (caps + webs + skins):

| Case | skin restrained, mm | skin free, mm | mid, mm |
|---|---:|---:|---:|
| 26E-LE governing case (masts off, sd.WING_GOV) | 87.1 | 119.6 | 103.4 |
| 26E-LE full EW set | 87.3 | 119.9 | 103.6 |
| 26E at its own limit (= fischer26e_flutter) | 87.6 | 120.4 | 104.0 |

**Prediction 103.4 mm**, first-article band **79–133 mm** (skin bound × laminate modulus ±10%). Layer 2's caps-only read-back for the same case is 165.6 mm against its 166.8 mm target; the full box sits at 62% of it. The ATP loads the article to 4.59 g on a 60.06 kg Schrenk distribution with the pods off (R-FLUT-LE-5).

### 3. The tail on the booms

Flutter at **58.3 m/s EAS**, 8.75 Hz (pitch on boom torsion coalescing with heave), k 0.17 — identical to the 26E's. Against 28.83 m/s: 2.43 V_D, margin +102% (26E +102%). Modes: heave 5.39, roll 6.64, pitch 9.89, plate bending 26.67, plate torsion 30.97 Hz — every one +0.00 Hz against the 26E, because the model is grounded at the wing and the nose's -0.51 kg m² is `dyn`'s. The tail load did change (763.2 N ultimate against 764.4); it reaches the boom's fatigue, not its stiffness.

| G_tube GPa | pitch Hz | V_f m/s EAS | V_f / V_D | vs 28.83 |
|---:|---:|---:|---:|---|
| 3 | 6.22 | 20.8 | 0.87 | FAILED |
| 5 | 8.04 | 38.9 | 1.62 | met |
| 10 | 11.36 | 73.5 | 3.06 | met |
| 20 | 16.06 | 122.3 | 5.09 | met |

The requirement closes at **G ≥ 3.85 GPa** (26E 3.86); `lam`'s CLT 7.58 GPa is ×1.97. A GVT tail pitch frequency below 7.05 Hz grounds the aircraft (R-FLUT-LE-3).

### 4. Fatigue over 1,000 sorties of the 26E-LE's mission

One sortie: launch at 3,535 N on the shoe (26E 3,554) and 246 N aft on the new tray path; 3.92 h at V_C 16.63 m/s EAS in the gust spectrum (26E 1.60 h) — 7,070 gust cycles (2.45× the 26E's); one reefed opening at 3 g; one landing at 3 g with 251 N down on the tray. The fleet rotation (layer 1) implies 4.51 sorties per airframe per day: 1,000 sorties is 222 days of continuous screen. The tray hangers are ASSUMED (4 × M5, bearing in 4 mm), sized vertically to the airbag landing (6 g pack rule) (377 N ultimate, above the 283 N down-crash case):

| Point | stress per cycle | D per 1,000, 26E | D per 1,000, 26E-LE | life, sorties | |
|---|---|---:|---:|---:|---|
| wing root cap | 28.2 MPa/g | 2.83e-07 | 6.69e-07 | 1.5e+09 | met |
| wing root bolts | 7.8 MPa/g range | 1.13e-06 | 2.73e-06 | 3.7e+08 | met |
| boom root (gust + trim) | 7.6 MPa per m/s gust | 4.19e-08 | 6.55e-07 | 1.5e+09 | met |
| catapult shoe bolts | 17.6 MPa per launch | 0.00e+00 | 0.00e+00 | unbounded | met |
| shoe bearing on the keel pad | 56 MPa per launch | 9.17e-08 | 8.72e-08 | 1.1e+10 | met |
| main-pack retention | 0.43 of ultimate per launch | 9.21e-08 | 8.44e-06 | 1.2e+08 | met |
| **new** tray hanger bolts | 3.1 / 3.2 MPa launch / landing | new path | 0.00e+00 | unbounded | met |
| **new** tray hanger laminate | 0.43 / 0.67 of ultimate launch / landing | new path | 1.73e-02 | 57,753 | met |

Shortest life: tray_hanger_lam at 57,753 sorties, 58× the target → met. The cap sees 32% of its design stress at limit; the longer leg multiplies the gust damage 2.4× and changes no verdict.

### 5. GVT bands, the notch, requirements

| GVT mode | predicted Hz | accept Hz |
|---|---:|---:|
| wing first bending, full EW set | 6.96 | 6.41–7.51 |
| wing first bending, masts REMOVED | 7.03 | 6.47–7.58 |
| wing second bending, full set | 34.84 | 29.18–34.84 |
| wing first torsion, full set | 57.28 | 51.56–63.01 |
| wing first torsion, masts removed | 58.06 | 52.26–63.87 |
| tail heave on the booms | 5.39 | 4.85–5.92 |
| tail roll on the booms | 6.64 | 5.98–7.31 |
| tail pitch on boom torsion | 9.89 | 8.90–10.88 |

Exports for `fcs`: `F1_BAND` 6.41–7.51 Hz, `F1_BAND_NOMAST` 6.47–7.58, `NOTCH_WING_HZ` 6.99 (width 2.57, the union of both fits' bands; 26E 6.96 / 2.48), `NOTCH_TAIL_HZ` 5.39 (width 1.08), `NOTCH_TAIL_PITCH_HZ` 9.89, `TAIL_ON_BOOMS_MODE`; rate-loop crossover below 1.8 Hz.

| Id | Requirement and acceptance |
|---|---|
| **R-FLUT-LE-1** | V_flutter >= 28.83 m/s EAS (1.2 x the 26E-LE's V_D 24.02) on the as-measured GVT modes. On the numbers here: wing 210.6 (+631%), wing masts-off 212.0 (+636%), tail on booms 58.3 (+102%); binding tail -> MET; OPEN until R-FLUT-LE-3 is measured. |
| **R-FLUT-LE-2** | The masts-removed fit is a flight configuration: its wing modes (7.03 Hz bending, 58.06 Hz torsion) are GVT'd beside the full set's, and its flutter speed 212.0 m/s EAS is re-run on the measured modes before it flies without pods. |
| **R-FLUT-LE-3** | Boom tube shear modulus >= 3.85 GPa (the 26E needed 3.86), by the parent's torsion test (103.5 Nm on a 1 m sample); a GVT tail pitch frequency below 7.05 Hz grounds the aircraft. |
| **R-FLUT-LE-4** | Divergence and reversal at the new V_D: V_div 294 m/s EAS = 12.2 V_D (MET); roll effectiveness 0.996 at V_D, 0.998 at V_C — `dyn`/`fcs` carry the 0.4% loss at V_D. |
| **R-FLUT-LE-5** | First-article static proof on the GOVERNING EW case: 'masts removed (workshop swap', 60.06 kg at 4.59 g limit with the pods OFF (1486 Nm root); tip deflection inside 79-133 mm (prediction 103), permanent set < 1 mm, no acoustic emission above the noise (`mfg` ATP). |
| **R-FLUT-LE-6** | `fcs` notch 1 centred 6.99 Hz, width 2.57 Hz — the UNION of the full-set band 6.41-7.51 and the masts-off band 6.47-7.58 plus GVT tolerance (26E: 6.96 / 2.48); notch 2 centred 5.39 Hz, width 1.08 (tail heave, unchanged); rate-loop crossover below 1.8 Hz. Re-centred on the GVT result. |
| **R-FLUT-LE-7** | GVT acceptance bands (R-SD-GVT-1 stands, extended): 8 modes in the table above, +/-10% or the skin band where it is wider; surfaces balanced as the parent's R-FLUT-AIL-BAL (1.080 kg), servos powered. |
| **R-FLUT-LE-8** | Forward tray hangers (R-SD-LE-5/6): 4 x M5 class, bearing 3.1 MPa per launch and 3.1 MPa per landing in a 4 mm lug; life 5.8e+04 sorties on the ASSUMED S-N -> inspect for bearing elongation every 100 launches until 500 are logged (the parent's R-FLUT-FAT-2 rule, extended to the tray); `lam`'s R = 0.1 coupons re-run this life. |
| **R-FLUT-LE-9** | Fatigue life >= 1,000 sorties (222 days of continuous screen at 4.51 sorties/airframe/day): shortest tray_hanger_lam 5.8e+04 -> MET; the shoe path 3535 N per launch is -0.51% on the 26E's (R-SD-SHOE-1 stands). |

### 6. Parent-API and upstream findings

| Parent function | binds | what this file did |
|---|---|---|
| `wing_modes() / wing_flutter_model() / point_masses()` | the mast-gimbal pod is hard-wired into point_masses() (pd26e.Y_MAST_GIMBAL, pd26e.MAST_GIMBAL_MASS); with_points is all-or-nothing (the servo and lam's structural points would leave too) | point_masses_le(masts) filters the pod; wing_modes_le()/wing_flutter_model_le() re-assemble from bending_fe/torsion_fe/modes_from/section/ModalFlutterModel; at the parent's list they reproduce WING_MODEL.M, .K and MODES_HI to 1e-9 (asserted) |
| `tip_deflection_box(skin_E, E_scale, n_factor)` | integrates on sd26e.spanwise_loads(n_factor) — bound to the 26E's MTOW, W_MASS_FRAC wing and hung pod | tip_deflection_box_le(ys, mo, ...) takes layer 2's moment (sd.wing_loads at sd.WING_GOV); on sd26e's own limit moment it reproduces flutter26e.TIP_DEFL_HI exactly (asserted) |
| `miner() / gust_spectrum() / sortie_spectrum()` | module-level per-g stresses, T_STATION_S (the 26E's station), gust_n at the 26E's V_C and MTOW, the 26E's shoe and pack launch loads; no tray path | miner_le()/gust_spectrum_le() on laminate_cycles/bolt_cycles and the parent's Press-Steiner constants with layer 1-2's station, V_C, mass and loads; two new points for the tray hangers |

| Frozen symbol | as published | corrected |
|---|---|---|
| `P_PACK_LAUNCH` | pd.launch_case()['a_g'] x PACK_MASS x g = 606 N uses the SEA-LEVEL MEAN rail g; sd26e.joint_report / R-SD-SHOE-1 state the corner PEAK A_RAIL_SHOE (5.89 g) | 889 N per launch (+47%); the pack-retention life stays >> 1,000 (ratio 0.44 of ultimate) |
| `L_TAIL_TRIM_PER_G, L_TAIL_GUST_PER_MS` | divide sd26e.tail_load_ult()'s L_gust and L_trim by SF_ULT, but the function returns them as LIMIT loads (its ultimate is SF_ULT x their sum): the boom fatigue loads are understated x0.667 | trim 30.2 N/g (published 20.1), gust 20.3 N per m/s; 26E boom life 3.7e+09 sorties (published 2.4e+10) — still >> 1,000, verdict unchanged |

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Cause |
|---|---:|---:|---|
| V_D, m/s EAS | 24.05 | 24.02 | derived cruise, 1,500 m |
| 1.2 V_D flutter requirement, m/s EAS | 28.87 | 28.83 | R-SD-LE-12 |
| wing flutter speed, m/s EAS | 210.60 | 210.60 | same wing, same pods: identical |
| wing flutter margin on 1.2 V_D | +629.6% | +630.6% | requirement moved |
| wing masts-off flutter speed, m/s EAS | — | 212.04 | NEW: parent never modelled it |
| wing f1 bending, full set, Hz | 6.96 | 6.96 | identical |
| wing f1 bending, masts off, Hz | — | 7.03 | NEW |
| tail-on-booms flutter speed, m/s EAS | 58.28 | 58.28 | nose mass does not reach it |
| tail flutter margin on 1.2 V_D | +101.9% | +102.2% | requirement moved |
| tube G to close, GPa | 3.86 | 3.85 | lower V_D |
| tail heave on the booms, Hz | 5.39 | 5.39 | identical |
| divergence V_div / V_D | 12.23 | 12.25 | same box, lower V_D |
| roll effectiveness at V_D | 0.996 | 0.996 |  |
| tip deflection prediction at limit, mm | 103.96 | 103.37 | governing: masts-off fit |
| proof band low, mm | 79.60 | 79.19 |  |
| proof band high, mm | 133.73 | 132.93 |  |
| station leg in the gust spectrum, h | 1.60 | 3.92 | pd.T_ONSTATION |
| gust cycles per sortie | 2,886.72 | 7,069.72 | longer leg |
| shoe load per launch, N | 3,553.73 | 3,535.50 | corner peak x mass |
| tray launch load per launch, N | 0.00 | 245.89 | NEW path (R-SD-LE-6) |
| root cap life, sorties | 3.5e+09 | 1.5e+09 | moment per g, longer leg |
| boom life, sorties | 2.4e+10 | 1.5e+09 | UPSTREAM 2 corrected here |
| shoe bearing life, sorties | 1.1e+10 | 1.1e+10 |  |
| tray hanger laminate life, sorties | — | 57,753 | NEW |
| notch 1 centre, Hz | 6.96 | 6.99 | covers both fits |
| notch 1 width, Hz | 2.48 | 2.57 | union of bands |

This module replaces no `pd.MASS_ITEMS` row: the wing and tail rows are frozen common parts (basis '26E build-up (cited)'); the parent's build-ups read 15.249 kg against the wing row's 15.249 (+0.00%) and 5.527 against the tail row's 5.525 (+0.05%).

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3: AEROELASTICITY AND FATIGUE OF THE FROZEN FRAME, EW FIT (`flutter`)
================================================================================================

1. THE FROZEN WING — same box, same pods, new requirement; the masts-off fit modelled
  V_D 24.02 m/s EAS (26E 24.05, -0.03); requirement V_flutter >= 1.2 V_D = 28.83 m/s EAS (26E
  28.87). The wing is `lam`'s box as `fischer26e_flutter` models it; the mast pod is the same
  0.60 kg at y 1.501 m, z -0.12 m, so the full-set modal model is the parent's — rebuilt here by
  the same assembly and asserted identical (selfcheck).
  mode          full set, restrained        free  masts OFF, restr        free   shift
  bending 1                     7.51        6.41              7.58        6.47   +1.0%
  bending 2                    34.84       29.18             37.54       31.44   +7.7%
  bending 3                    91.39       76.00             94.29       78.69   +3.2%
  torsion 1                    57.28       57.28             58.06       58.06   +1.4%
  torsion 2                   133.82      133.82            136.34      136.34   +1.9%
  F1_BAND (full EW set, EXPORT) 6.41-7.51 Hz, published 6.96; masts off 6.47-7.58 Hz, published
  7.03 (+1.0%): taking 0.60 kg off the wing at 45% semi-span raises first bending — the notch
  `fcs` centres must cover BOTH fits (R-FLUT-LE-6). Torsion moves +1.4% (the pod's pitch inertia
  about the elastic axis leaves).

  WING FLUTTER — p-k (Theodorsen, Jones' C(k)), strip theory, sea-level rho, speeds EAS
  case                                      V_f EAS  f_f Hz     k  V_f/V_D   margin on 1.2 V_D   verdict
  full EW set (= 26E wing), restrained        210.6    36.0  0.37     8.77               +631%   MET
  full EW set, skin free                      209.4    35.5           8.72               +626%   MET
  masts REMOVED, skin restrained              212.0    37.3  0.38     8.83               +636%   MET
  The wing's flutter speed is a property of the wing: the 26E-LE's 210.6 m/s EAS IS the 26E's
  (210.6, read live). What moved is the requirement: margin +631% on the new 28.83 m/s against
  +630% on the 26E's 28.87. The masts-off fit flutters at 212.0 m/s (+0.7%): removing a pod that
  sat ahead of the elastic axis changes the coupling, and the parent never checked it (sd's
  UPSTREAM finding on the loads; this is its aeroelastic twin). Both fits clear the new
  requirement by a factor of 7.3.

  DIVERGENCE AND AILERON REVERSAL — the frozen box's q (parent), at the new speeds
  quantity                                           26E    26E-LE   note
  divergence V_D-ratio, V_div / V_D               12.230    12.246   V_div 294 m/s EAS, MET vs 1.2 V_D
  reversal V_rev / V_D                             9.585     9.597   V_rev 231 m/s EAS
  roll effectiveness at V_C                        0.998     0.998   V_C 16.65 -> 16.63
  roll effectiveness at V_D                        0.996     0.996   `dyn` loses this at V_D
  A lower V_D buys aeroelastic margin everywhere: the roll loss at V_D is 0.42% (26E 0.43%).

================================================================================================
2. TIP DEFLECTION AT THE 26E-LE'S LIMIT LOAD — the proof-test prediction for `mfg`'s ATP
================================================================================================
  Governing EW case (layer 2, sd.WING_GOV): 'masts removed (workshop swap), DOM on', 60.06 kg at
  n +4.588 g limit, masts OFF; root moment 1486.3 Nm limit (full set 1475.8; 26E 1480.9).
  Integrated on the parent's full box, EI = caps + webs + skins, at both skin bounds:
  case                                            skin restrained     skin free     mid   of semi-span
  26E-LE governing (masts off)                              87.1         119.6   103.4   3.10%
  26E-LE full EW set                                        87.3         119.9   103.6   3.11%
  26E at its own limit (= flutter26e)                       87.6         120.4   104.0   3.12%
  PREDICTION 103.4 mm on the governing fit (26E 104.0, -0.6%); first-article acceptance band
  79-133 mm (skin bound x laminate modulus +/-10%, the parent's ASSUMED scatter). Layer 2's
  caps-only read-back for the same case is 165.6 mm against its 166.8 mm target (-0.70%): the
  skins and webs the target never counted bring the full box to 62% of it. The ATP proof case is
  the governing one — the article is loaded to 4.59 g on a 60.06 kg Schrenk distribution with
  the pods OFF, not to the full set's 4.54 g (R-FLUT-LE-5).

================================================================================================
3. THE TAIL ON THE BOOMS — the binding case, re-swept against the new requirement
================================================================================================
  The parent's model (plate between two 50 mm booms, G_tube 7.58 GPa CLT, fins on the ends):
  bending 1 5.3, bending 2 6.6, torsion 1 10.3, bending 3 26.7, torsion 2 31.6 Hz in vacuo.
  Swept to 144 m/s EAS (6 x the new V_D) at 1.0 m/s:
    V EAS     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta     f Hz    zeta
     10.0     5.25  +0.025     6.59  +0.008    10.29  +0.005    26.13  +0.004    31.58  +0.001
     20.0     5.35  +0.056     6.61  +0.019    10.20  +0.010    26.15  +0.008    31.57  +0.001
     30.0     5.49  +0.091     6.63  +0.032    10.02  +0.017    26.18  +0.012    31.56  +0.002
     40.0     5.69  +0.132     6.65  +0.045     9.72  +0.022    26.21  +0.017    31.54  +0.003
     50.0     5.97  +0.182     6.67  +0.059     9.26  +0.021    26.25  +0.022    31.52  +0.004
     58.0     6.24  +0.241     6.68  +0.070     8.77  +0.001    26.28  +0.027    31.49  +0.005
     60.0     6.29  +0.259     6.69  +0.073     8.65  -0.008    26.28  +0.028    31.49  +0.005
     70.0     6.38  +0.369     6.70  +0.087     8.22  -0.077    26.32  +0.034    31.45  +0.006
     80.0     6.21  +0.479     6.72  +0.101     8.00  -0.142    26.34  +0.040    31.41  +0.007
     90.0     5.87  +0.584     6.73  +0.116     7.85  -0.199    26.36  +0.046    31.36  +0.008
    100.0     5.38  +0.686     6.75  +0.130     7.71  -0.251    26.36  +0.052    31.30  +0.009
    110.0     4.68  +0.788     6.76  +0.145     7.57  -0.299    26.36  +0.059    31.24  +0.010
    120.0     3.54  +0.895     6.78  +0.160     7.42  -0.344    26.36  +0.065    31.16  +0.011
    130.0     0.00  +1.000     6.79  +0.175     7.26  -0.388    26.35  +0.071    31.08  +0.012
    140.0     0.00  +1.000     6.81  +0.191     7.09  -0.431    26.33  +0.077    30.99  +0.013
  FLUTTER at 58.3 m/s EAS, 8.75 Hz, torsion 1 branch, k 0.17 — identical to the 26E's 58.3 (same
  tail, same booms, same tube). Against the new 28.83 m/s: 2.43 V_D, margin +102% (26E +102%) ->
  MET. 3.50 V_C, 2.70 V_Cmax.
  THE NOSE MASS CHANGE DOES NOT TOUCH THE TAIL: the swap moves -0.51 kg m^2 of pitch inertia
  about the CG (out 7.64, in 7.13; layer 2) — that is the POD's pitch mode, `dyn`'s. The
  tail-on-booms model is grounded at the wing: heave 5.39 Hz, roll 6.64, pitch on boom torsion
  9.89, plate bending 26.67, plate torsion 30.97 Hz: every one +0.00 Hz against the 26E. The
  tail LOAD did change (layer 2: ultimate 763.2 N against 764.4, -0.2%); that reaches the boom's
  fatigue (section 4), not its stiffness.

  THE ONE NUMBER NOBODY HAS MEASURED — the tube's shear modulus, re-judged on the new requirement
    G GPa  pitch Hz   V_f EAS  V_f/V_D   26E verdict   26E-LE verdict
        3      6.22      20.8     0.87   FAILED        FAILED
        5      8.04      38.9     1.62   met           met
       10     11.36      73.5     3.06   met           met
       20     16.06     122.3     5.09   met           met
  the requirement closes at G >= 3.85 GPa for the 26E-LE (bracketed; 26E 3.86): the lower V_D
  buys +0.1% on the G the tube must deliver. `lam`'s CLT 7.58 GPa is x1.97 that (26E x1.96); a
  tail pitch frequency below 7.05 Hz at GVT means the tube is below it and the aircraft does not
  fly (R-FLUT-LE-3). The binding case is the tail at 58.3 m/s EAS: +102% on the new requirement
  -> MET on the predicted G, OPEN until R-FLUT-BOOM-G is measured, as on the 26E.

================================================================================================
4. FATIGUE — Miner's rule over 1,000 sorties of the 26E-LE's mission
================================================================================================
  ONE 26E-LE SORTIE: one launch at the shoe load 3,535 N (layer 2's ultimate / 1.5; 26E 3,554)
  and 246 N aft on the NEW tray path; 3.92 h at V_C 16.63 m/s EAS in the gust spectrum (26E 1.60
  h at 16.65); one reefed opening at 3 g and one landing at 3 g on the airframe (the parent's
  ASSUMED figures) with 251 N down on the tray. Press-Steiner exceedances (parent's ASSUMED
  constants) over the LONGER leg: 7,070 gust cycles per sortie (2.45x the 26E's 2,887); the
  15.24 m/s design gust is exceeded 92.47 times in 1,000 sorties.
  SORTIE RATE (layer 1, pd.FLEET): cycle 5.33 h per airframe holding 3 up -> 4.51 sorties per
  airframe per day; 1,000 sorties is 222 days of continuous screen. `ops` states the launch
  count; this is the rate the mission implies.
  Stresses per cycle: the frozen cap and root lug at the EW fit's root moment per g (324.8 Nm/g,
  full set with the pods on; 26E 326.0), the frozen tube at the EW fit's tail loads (trim 30.1
  N/g, gust 20.3 N per m/s at V_C), the frozen shoe bolts and keel pad, the main pack's
  retention at the corner-peak launch load, and the NEW tray hangers (4 x M5 ASSUMED, bearing in
  4 mm; vertically sized to the airbag landing (6 g pack rule), 377 N ult, which exceeds the 283
  N down-crash case — the landing, not the crash, governs the tray's vertical path). S-N: the
  parent's (laminate 1 - 0.07 log10 N, ASSUMED; bolts EN 1993-1-9 cat. 100).
  point                                         stress per cycle D/1,000 26E  D/1,000 LE  life, sorties   verdict
  wing root cap (lam's)                 28.2 MPa/g, 128 at limit    2.83e-07    6.69e-07        1.5e+09   MET
  wing root bolts, double shear                  7.8 MPa/g range    1.13e-06    2.73e-06        3.7e+08   MET
  boom root (gust + trim on the tail)       7.6 MPa per m/s gust    4.19e-08    6.55e-07        1.5e+09   MET
  catapult shoe bolts (frozen)               17.6 MPa per launch    0.00e+00    0.00e+00      unbounded   MET
  shoe bearing on the keel pad                 56 MPa per launch    9.17e-08    8.72e-08        1.1e+10   MET
  main-pack retention (crash-sized)     0.43 of ultimate per launch    9.21e-08    8.44e-06        1.2e+08   MET
  NEW tray hanger bolts                 3.1 / 3.2 MPa launch/land    new path    0.00e+00      unbounded   MET
  NEW tray hanger laminate              0.43 / 0.67 of ult launch/land    new path    1.73e-02         57,753   MET
  Shortest life: tray_hanger_lam at 5.8e+04 sorties = 6e+01 x the 1,000-sortie target -> MET.
  The wing is a stiffness structure (cap at 32% of its design stress at LIMIT); the tray hangers
  are crash-sized and see 43% of their ultimate at every launch — a low-stress,
  two-cycles-a-sortie item whose life is set by the laminate's S-N slope, which no coupon has
  measured (R-FLUT-LE-8). The longer station leg multiplies the gust damage 2.4x per sortie; it
  does not change any verdict.

================================================================================================
5. GVT BANDS, THE NOTCH, AND THE REQUIREMENTS THIS FILE ISSUES (R-FLUT-LE-n)
================================================================================================
  GVT mode                                 predicted Hz  accept lo  accept hi
  wing first bending, full EW set                  6.96       6.41       7.51
  wing first bending, masts REMOVED                7.03       6.47       7.58
  wing second bending, full set                   34.84      29.18      34.84
  wing first torsion, full set                    57.28      51.56      63.01
  wing first torsion, masts removed               58.06      52.26      63.87
  tail heave on the booms                          5.39       4.85       5.92
  tail roll on the booms                           6.64       5.98       7.31
  tail pitch on boom torsion                       9.89       8.90      10.88
  EXPORTS for `fcs`/`sys`: F1_BAND 6.41-7.51 Hz, F1_BAND_NOMAST 6.47-7.58, NOTCH_WING_HZ 6.99
  (bw 2.57), NOTCH_TAIL_HZ 5.39 (bw 1.08), NOTCH_TAIL_PITCH_HZ 9.89, TAIL_ON_BOOMS_MODE
  (heave/roll/pitch/flutter). For the integrator (26ELE-NOT-IN-SCOPE §2.4): the vibration
  environment at the pylon is the wing's first bending band F1_BAND at the hung station, with
  launch 5.87 g and landing 6 g from layer 2.

  R-FLUT-LE-1   V_flutter >= 28.83 m/s EAS (1.2 x the 26E-LE's V_D 24.02) on the as-measured GVT
               modes. On the numbers here: wing 210.6 (+631%), wing masts-off 212.0 (+636%),
               tail on booms 58.3 (+102%); binding tail -> MET; OPEN until R-FLUT-LE-3 is
               measured.
  R-FLUT-LE-2   The masts-removed fit is a flight configuration: its wing modes (7.03 Hz
               bending, 58.06 Hz torsion) are GVT'd beside the full set's, and its flutter speed
               212.0 m/s EAS is re-run on the measured modes before it flies without pods.
  R-FLUT-LE-3   Boom tube shear modulus >= 3.85 GPa (the 26E needed 3.86), by the parent's
               torsion test (103.5 Nm on a 1 m sample); a GVT tail pitch frequency below 7.05 Hz
               grounds the aircraft.
  R-FLUT-LE-4   Divergence and reversal at the new V_D: V_div 294 m/s EAS = 12.2 V_D (MET); roll
               effectiveness 0.996 at V_D, 0.998 at V_C — `dyn`/`fcs` carry the 0.4% loss at
               V_D.
  R-FLUT-LE-5   First-article static proof on the GOVERNING EW case: 'masts removed (workshop
               swap', 60.06 kg at 4.59 g limit with the pods OFF (1486 Nm root); tip deflection
               inside 79-133 mm (prediction 103), permanent set < 1 mm, no acoustic emission
               above the noise (`mfg` ATP).
  R-FLUT-LE-6   `fcs` notch 1 centred 6.99 Hz, width 2.57 Hz — the UNION of the full-set band
               6.41-7.51 and the masts-off band 6.47-7.58 plus GVT tolerance (26E: 6.96 / 2.48);
               notch 2 centred 5.39 Hz, width 1.08 (tail heave, unchanged); rate-loop crossover
               below 1.8 Hz. Re-centred on the GVT result.
  R-FLUT-LE-7   GVT acceptance bands (R-SD-GVT-1 stands, extended): 8 modes in the table above,
               +/-10% or the skin band where it is wider; surfaces balanced as the parent's
               R-FLUT-AIL-BAL (1.080 kg), servos powered.
  R-FLUT-LE-8   Forward tray hangers (R-SD-LE-5/6): 4 x M5 class, bearing 3.1 MPa per launch and
               3.1 MPa per landing in a 4 mm lug; life 5.8e+04 sorties on the ASSUMED S-N ->
               inspect for bearing elongation every 100 launches until 500 are logged (the
               parent's R-FLUT-FAT-2 rule, extended to the tray); `lam`'s R = 0.1 coupons re-run
               this life.
  R-FLUT-LE-9   Fatigue life >= 1,000 sorties (222 days of continuous screen at 4.51
               sorties/airframe/day): shortest tray_hanger_lam 5.8e+04 -> MET; the shoe path
               3535 N per launch is -0.51% on the 26E's (R-SD-SHOE-1 stands).
  The parent's R-FLUT-GVT-1, R-FLUT-BOOM-G, R-FLUT-PROOF, R-FLUT-AIL-BAL, R-FLUT-AIL-ROT,
  R-FLUT-FIN, R-FLUT-WHIRL, R-FLUT-SKIN, R-FLUT-FAT-1/2 stand on the common parts; R-FLUT-LE-3
  and R-FLUT-LE-5 restate R-FLUT-BOOM-G and R-FLUT-PROOF at the 26E-LE's numbers. R-SD-LE-12 is
  answered by R-FLUT-LE-1.

================================================================================================
PARENT-API FINDING — where fischer26e_flutter binds a 26E constant and a wrapper was rebuilt
================================================================================================
  fischer26e_flutter.py :: wing_modes() / wing_flutter_model() / point_masses()
      binds: the mast-gimbal pod is hard-wired into point_masses() (pd26e.Y_MAST_GIMBAL,
      pd26e.MAST_GIMBAL_MASS); with_points is all-or-nothing (the servo and lam's structural
      points would leave too)
      done: point_masses_le(masts) filters the pod; wing_modes_le()/wing_flutter_model_le()
      re-assemble from bending_fe/torsion_fe/modes_from/section/ModalFlutterModel; at the
      parent's list they reproduce WING_MODEL.M, .K and MODES_HI to 1e-9 (asserted)
  fischer26e_flutter.py :: tip_deflection_box(skin_E, E_scale, n_factor)
      binds: integrates on sd26e.spanwise_loads(n_factor) — bound to the 26E's MTOW, W_MASS_FRAC
      wing and hung pod
      done: tip_deflection_box_le(ys, mo, ...) takes layer 2's moment (sd.wing_loads at
      sd.WING_GOV); on sd26e's own limit moment it reproduces flutter26e.TIP_DEFL_HI exactly
      (asserted)
  fischer26e_flutter.py :: miner() / gust_spectrum() / sortie_spectrum()
      binds: module-level per-g stresses, T_STATION_S (the 26E's station), gust_n at the 26E's
      V_C and MTOW, the 26E's shoe and pack launch loads; no tray path
      done: miner_le()/gust_spectrum_le() on laminate_cycles/bolt_cycles and the parent's
      Press-Steiner constants with layer 1-2's station, V_C, mass and loads; two new points for
      the tray hangers

================================================================================================
UPSTREAM FINDING — defects in the frozen layer, recorded, not edited
================================================================================================
  fischer26e_flutter.py :: P_PACK_LAUNCH
      as published: pd.launch_case()['a_g'] x PACK_MASS x g = 606 N uses the SEA-LEVEL MEAN rail
      g; sd26e.joint_report / R-SD-SHOE-1 state the corner PEAK A_RAIL_SHOE (5.89 g)
      corrected: 889 N per launch (+47%); the pack-retention life stays >> 1,000 (ratio 0.44 of
      ultimate)
  fischer26e_flutter.py :: L_TAIL_TRIM_PER_G, L_TAIL_GUST_PER_MS
      as published: divide sd26e.tail_load_ult()'s L_gust and L_trim by SF_ULT, but the function
      returns them as LIMIT loads (its ultimate is SF_ULT x their sum): the boom fatigue loads
      are understated x0.667
      corrected: trim 30.2 N/g (published 20.1), gust 20.3 N per m/s; 26E boom life 3.7e+09
      sorties (published 2.4e+10) — still >> 1,000, verdict unchanged

================================================================================================
6. DELTA AGAINST THE 26E — 26E live from fischer26e_flutter, 26E-LE, cause
================================================================================================
  quantity                                26E (frozen)      26E-LE   cause
  V_D, m/s EAS                                   24.05       24.02   derived cruise, 1,500 m
  1.2 V_D flutter requirement, m/s EAS           28.87       28.83   R-SD-LE-12
  wing flutter speed, m/s EAS                   210.60      210.60   same wing, same pods: identical
  wing flutter margin on 1.2 V_D               +629.6%     +630.6%   requirement moved
  wing masts-off flutter speed, m/s EAS             --      212.04   NEW: parent never modelled it
  wing f1 bending, full set, Hz                   6.96        6.96   identical
  wing f1 bending, masts off, Hz                    --        7.03   NEW
  tail-on-booms flutter speed, m/s EAS           58.28       58.28   nose mass does not reach it
  tail flutter margin on 1.2 V_D               +101.9%     +102.2%   requirement moved
  tube G to close, GPa                            3.86        3.85   lower V_D
  tail heave on the booms, Hz                     5.39        5.39   identical
  divergence V_div / V_D                         12.23       12.25   same box, lower V_D
  roll effectiveness at V_D                      0.996       0.996   
  tip deflection prediction at limit, mm        103.96      103.37   governing: masts-off fit
  proof band low, mm                             79.60       79.19   
  proof band high, mm                           133.73      132.93   
  station leg in the gust spectrum, h             1.60        3.92   pd.T_ONSTATION
  gust cycles per sortie                       2886.72     7069.72   longer leg
  shoe load per launch, N                      3553.73     3535.50   corner peak x mass
  tray launch load per launch, N                  0.00      245.89   NEW path (R-SD-LE-6)
  root cap life, sorties                       3.5e+09     1.5e+09   moment per g, longer leg
  boom life, sorties                           2.4e+10     1.5e+09   UPSTREAM 2 corrected here
  shoe bearing life, sorties                   1.1e+10     1.1e+10   
  tray hanger laminate life, sorties                --     5.8e+04   NEW
  notch 1 centre, Hz                              6.96        6.99   covers both fits
  notch 1 width, Hz                               2.48        2.57   union of bands

  MASS: this module replaces no pd.MASS_ITEMS row. The wing and tail rows are the 26E's frozen
  common parts (basis '26E build-up (cited)' / '26E build-up (cited)'); the parent's bottom-up
  build-ups read 15.249 kg against the row's 15.249 (+0.00%) and 5.527 against 5.525 (+0.05%),
  both inside `lam`'s weighing band. The tray hanger hardware (4 x M5) is inside layer 1's
  forward-module row until `install` builds it.

  selfcheck: 98 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * forward tray hangers: 4 x M5 (the pylon pad's insert class) bearing in a 4 mm lug
  (sd26e.T_FITTING), laminate cycles on the ratio to the crash ultimate
      no hanger exists yet; `install`/`lam` replace the hardware and R-SD-LE-5 sizes it
  * the parent's S-N curves (laminate 1 - 0.07 log10 N; bolts EN 1993-1-9) and Press-Steiner
  constants (N0 0.5 Hz, b1 1.0, b2 3.5 m/s)
      inherited, not re-derived; `lam`'s coupons (R-FLUT-FAT-1) replace the laminate slope
  * reefed opening 3 g and landing 3 g on the airframe (the parent's)
      `rec` sets both at the EW-fit mass; the tray's landing load is layer 2's 6 g pack rule
  * skin-restraint band and E_SCATTER 10% (the parent's), GVT_TOL 10%
      the bands on f1, the proof test and the GVT acceptance
  * the masts-off fit keeps `lam`'s pylon hardpoint and the servo on the wing; only the pod
  leaves
      the hardpoint is structure; the pod is the LRU the workshop swap removes
  * sweep ceilings at the parent's ratios to V_D (wing 10x, tail 6x) at the parent's steps (2.5
  / 1.0 m/s)
      the same resolution as the 26E's sweep; the flutter points are crossings interpolated
      between steps

================================================================================================
STATUS OF THE LAYER-2 REQUIREMENT THIS FILE CLOSES
================================================================================================
  R-SD-LE-12 V_flutter >= 28.83 m/s EAS: wing 210.6, wing masts-off 212.0, tail 58.3 -> MET by
  +102% on the binding tail; OPEN on the tube's G (R-FLUT-LE-3), as the 26E's R-SD-FLUT-1 is.
  R-SD-LE-6 the tray launch path's fatigue is integrated: 5.8e+04 sorties on the ASSUMED hanger;
  `install` replaces the hardware, `ops` the count.
  R-SD-LE-1 the proof-test prediction for the governing fit replaces layer 2's 166 mm caps-only
  read-back: 103 mm (79-133).
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
