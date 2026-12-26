<a id="fischer26e-isr"></a>
<!-- page: /chapters/fischer26e-sensor-geometry.html | slug: fischer26e-sensor-geometry -->

```yaml
id: "F.E-ISR"
title: Fischer 26E — Sensor Geometry and the Turret
cluster: FISCHER26
source: /chapters/fischer26e-sensor-geometry.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E", "F.7A"]
related: ["F.E-DYN", "F.E-SYS", "F.E-REC", "F.E-LOFT"]
influences: ["F.E-PD", "F.E-MASS", "F.E-LOFT", "F.E-SYS", "F.7E"]
status: reference
trl: 2
```

## Fischer 26E — Sensor Geometry and the Turret

*Source page:* `/chapters/fischer26e-sensor-geometry.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-ISR

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Both channels of the belly turret as sensors; NIIRS by the GIQE (version 5 primary, version 4 check) from a computed MTF, edge response and photon-budget SNR; swath and coverage at the derived cruise speed; the atmosphere over the slant path in three named climates; motion and line-of-sight jitter; the geolocation CEP; the turret and the mast set as drag handed back to layer 1's polar and mission; the field of regard, the retract question and the salvage EO fit. Closes R-PD-MWIR and R-PD-TURRET. Computed by `fischer26e_isr.py`; this page is generated from it.

> **KEY TAKEAWAY:** On the re-baselined aircraft (61.6 kg, 20.05 m/s at 3,200 m AGL) the operator's adopted **N6 turret** — a 175 mm MWIR zoom plus 4K EO in a 262 mm ball at 3.97 kg (R-ISR-6 closed) — converges on the snapshot layer 1 now carries: mass -0.000 kg, bare C_D +0.0000, on station -0.000 h. It holds the 1.5 h requirement bare (1.60 h), 1.69 h with a turret fairing and 1.91 h with the masts faired too; faired masts are worth **+0.21 h** against the turret fairing's +0.09 h — the larger lever (v1 +0.49 h on a 4 h station). The imaging claims come apart into two channels: the **7.5 cm/px "ID"** is the **EO** at 85 mm and rates **NIIRS 7.1** (not the 8.0 its GSD alone would give — the 50 µrad turret floor is 2.1 px at the ID IFOV, R-ISR-1); the **MWIR** through 85 mm is **56 cm/px, NIIRS 5.0**, the N6's 175 mm gives night NIIRS 6, and **NIIRS 7 at night is not reachable** through 300 mm (6.6). The 120 km²/h is the 0.53 m/px swath at the encyclopedia's 16.4 m/s with no sidelap (120.2); at 20.05 m/s with 20% sidelap it is **117.5 km²/h**. The N6 ball **does not retract** into the new pod (deficit 104 mm; a 290 mm blister would take it at -0.002 h, and the adopted choice is **no retract**, A-50), the geolocation CEP50 is **4.42 m at nadir** (9.69 m at 45°) and is an INS claim, and the F.7E's 711× footprint figure is reproduced by no pairing of the stated channels.

### Re-baseline 2 convergence

This file's owned figures, re-derived on the new aircraft, against the CITED snapshot `fischer26e_pd.py` now carries (a difference outside tolerance would be a finding, not an error):

| figure | isr | pd snapshot | Δ | tolerance | verdict | pd symbol |
|---|---:|---:|---:|---:|---|---|
| N6 turret mass | 3.9742 | 3.9742 | -3.46e-05 | 0.0397 | converged | `pd.GIMBAL_MASS` |
| N6 ball diameter | 0.26217 | 0.262 | +0.000172 | 0.005 | converged | `pd.GIMBAL_D` |
| turret C_D, bare (frontal) | 0.4117 | 0.4117 | +0 | 0.001 | converged | `pd.CD_TURRET` |
| turret C_D A / S_ref (in CD0) | 0.0027469 | 0.0027433 | +3.6e-06 | 6.66e-06 | converged | `pd.drag_polar parts` |
| on-station, N6 bare | 1.602 | 1.6022 | -0.00016 | 0.02 | converged | `pd.T_ONSTATION_AVAIL` |

### 1. The two channels and what the F.7E figures belong to

EO: 3840×2160 at 2.0 µm, 4.3–146 mm (34×, which is the F.7E's "34×"), f/1.8–f/4.5. The pitch is fixed by the ID claim: it is the one pairing that puts 7.5 cm/px through the 85 mm the MWIR table implies. MWIR: 640×512 at 15 µm, f/4, through either the 85 mm fixed or a 15–300 mm zoom. All at 3,200 m AGL and 20.05 m/s ground speed (`pd.V_CRUISE_DESIGN`).

| Channel / focal length | f mm | GSD m/px | swath m | km²/h at 20% sidelap | F.7E claim |
|---|---:|---:|---:|---:|---|
| EO wide end | 4.3 | 1.488 | 5,715 | 330.0 | — |
| EO at the 'wide' claim | 12.1 | 0.530 | 2,035 | 117.5 | 0.53 m/px 'wide' (not the wide end) |
| EO at the ID claim | 85.3 | 0.075 | 288 | 16.6 | 7.5 cm/px 'ID' |
| EO narrow end | 146.2 | 0.044 | 168 | 9.7 | — |
| MWIR zoom wide end | 15.0 | 3.200 | 2,048 | 118.2 | — |
| MWIR through 85 mm | 85.0 | 0.565 | 361 | 20.9 | R-PD-MWIR |
| MWIR zoom narrow end | 300.0 | 0.160 | 102 | 5.9 | — |

The 34× is the EO optical zoom ratio. The **711×** is reproduced by no pairing of the stated channels; the nearest is the EO wide-end frame area / EO narrow-end frame area at 1,156× (R-ISR-7: the page must define it or drop it).

### 2. NIIRS by the GIQE

System MTF = diffraction × wavefront error × detector × smear × jitter; RER and the edge overshoot are integrated from it; SNR is a photon budget (a solar-irradiance model on GIQE 4's 7 %/15 % reflectance pair for EO; a Planck integral giving NETD 28.5 mK at 10.0 ms for the MWIR, on a 2 K target). GIQE 5 (Harrington 2015) is primary and GIQE 4 (Leachtenauer 1997) the check; both were fitted on visible imagery and a flag marks extrapolation outside their band. No public IR GIQE exists: the MWIR rows apply the visible fit to the MWIR chain.

| Mode | f mm | GSD m | t ms | SNR | smear px | jitter px | RER | GIQE 5 | GIQE 4 | outside |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| EO 'wide' (53 cm), day Nordic | 12.1 | 0.530 | 1.97 | 35.8 | 0.08 | 0.30 | 0.575 | **5.1** | 4.8 | — |
| EO ID (85 mm), day Nordic | 85.3 | 0.075 | 4.00 | 34.9 | 1.13 | 2.13 | 0.164 | **7.1** | 6.0 | GSD, RER |
| EO ID (85 mm), day Sahel | 85.3 | 0.075 | 1.61 | 35.8 | 0.45 | 2.13 | 0.165 | **7.1** | 6.0 | GSD, RER |
| EO narrow (146 mm), day Nordic | 146.2 | 0.044 | 4.00 | 20.4 | 1.93 | 3.65 | 0.097 | **6.3** | 6.1 | GSD, RER |
| MWIR 85 mm, night Nordic | 85.0 | 0.565 | 10.00 | 61.7 | 0.37 | 0.28 | 0.470 | **5.0** | 4.4 | — |
| MWIR 85 mm, night Sahel dust | 85.0 | 0.565 | 10.00 | 36.8 | 0.37 | 0.28 | 0.470 | **5.0** | 4.4 | — |
| MWIR 300 mm, night Nordic | 300.0 | 0.160 | 10.00 | 61.7 | 1.32 | 1.00 | 0.277 | **6.6** | 5.5 | — |
| MWIR 300 mm, night Sahel dust | 300.0 | 0.160 | 10.00 | 36.8 | 1.32 | 1.00 | 0.277 | **6.6** | 5.5 | — |

| NIIRS | EO day, mm | MWIR night, mm |
|---:|---:|---:|
| 4 | 5.6 | 42 |
| 5 | 11.3 | 84 |
| 6 | 23.3 | 175 |
| 7 | 58.5 | not reachable through 300 mm |

Against the F.7E's 4 / 5 / 7: the "wide" EO rates 5.1, the MWIR through 85 mm rates 5.0, and the EO ID rates 7.1 in Nordic light and 7.1 in Sahel light. The jitter floor is what sets the last figure:

| turret floor µrad | EO ID NIIRS | MWIR 300 mm | MWIR 85 mm |
|---:|---:|---:|---:|
| 25 | 7.7 | 6.8 | 5.0 |
| 50 | 7.1 | 6.6 | 5.0 |
| 100 | 5.3 | 6.1 | 5.0 |

### 3. Atmosphere, range, motion

Beer-Lambert on LOWTRAN-7-class band coefficients with 1.2 km aerosol and 2.0 km water scale heights, integrated along the real slant:

| Condition | vis nadir | vis 45° | MWIR nadir | MWIR 45° |
|---|---:|---:|---:|---:|
| Nordic clear (23 km vis, subarctic winter) | 0.801 | 0.731 | 0.879 | 0.833 |
| Nordic haze (5 km vis, rural, midlatitude summer) | 0.404 | 0.278 | 0.746 | 0.660 |
| Sahel dust (5 km vis, desert aerosol, tropical) | 0.404 | 0.278 | 0.524 | 0.401 |

Range by the Johnson criteria (N50 1/4/6.4 cycles, threshold SNR 2.5, the older method) is in the listing: the MWIR through 300 mm detects a truck at 25.4 km in the Nordic clear case and identifies it at 4.5 km. Forward motion at 20.05 m/s smears 1.07 px on the EO ID channel in Nordic light (the exposure runs to its 4 ms cap under a 10° sun) and 1.25 px on the MWIR at 300 mm. The airframe's rates — the 3.0 °/s placeholder and `dyn`'s 1.65 / 2.99 °/s — come through a 20 Hz loop at -28 dB and smear at most 0.36 px on the EO ID channel; the roll about the LOS that a two-axis turret cannot reject at nadir (`dyn`) moves the EO frame corner 0.46 px.

### 4. Geolocation

| look angle | σ along m | σ cross m | CEP50 m | CEP90 m | Grubbs |
|---:|---:|---:|---:|---:|---:|
| 0 | 3.76 | 3.76 | **4.42** | 8.06 | 4.42 |
| 45 | 7.73 | 8.75 | **9.69** | 17.72 | 9.67 |

The attitude term (0.05° pitch/roll, 0.15° heading, aided MEMS class) dominates: 2.8 m at nadir. The SDK page's 4.4 m is reproduced at nadir (1.00×) and is 2.20× that at 45°. The "5 m AGL" is GNSS-minus-DEM (3.2 m σ); barometric-minus-DEM is 12.1 m at 3,700 m, so the claim assumes GNSS (R-ISR-4).

### 5. The turret and the masts as drag — handed back to layer 1

Hoerner ch. III/V anchors on frontal area (sphere 0.47 subcritical, hemisphere on a wall 0.40, faired protuberance 0.10) with a stated interpolation on exposed height: the 262 mm N6 ball at 55% exposed and Re 265,957 (subcritical) is **C_D 0.412 bare, 0.132 with an aft fairing**. A faired mast (strut t/c 0.30, 40 mm chord, laminar at Re 40,577) is C_D 0.092 against the bare cylinder's 1.00. Every row below is `pd.drag_polar()` and `pd.endurance_at()` with `pd.CD_TURRET`, `pd.GIMBAL_D` and `pd.CD_MAST` set and restored:

| Case | CD0 | L/D | P W | on station h | Δh |
|---|---:|---:|---:|---:|---:|
| layer 1 as published (N6, C_D 0.4117, bare masts) | 0.02677 | 14.90 | 1258 | 1.60 | +0.00 |
| N6 re-derived here (262 mm, -0.000 kg), bare | 0.02677 | 14.90 | 1258 | 1.60 | -0.00 |
| N6, turret faired (C_D 0.132) | 0.02491 | 15.44 | 1219 | 1.69 | +0.09 |
| masts faired (C_D 0.092) | 0.02236 | 16.23 | 1166 | 1.81 | +0.21 |
| N6, turret and masts faired | 0.02050 | 16.87 | 1127 | 1.91 | +0.31 |
| not taken: fixed-85 (180 mm, -1.53 kg), bare | 0.02532 | 15.30 | 1189 | 1.77 | +0.17 |
| not taken: 15-300 zoom (367 mm, +4.05 kg), faired | 0.02572 | 15.24 | 1344 | 1.41 | -0.20 |

### 6. The turret as a mass and a volume

Folded optical train at 90% of the ball, shell 4 kg/m², mechanism 0.90 kg + 0.20 kg/kg scaled with the ball from the F.7E-class anchor (3.00 kg, 180 mm; all ASSUMED class proportions). Δ is against `pd.GIMBAL_MASS` = 3.974 kg, the N6:

| Turret | ball mm | payload kg | shell kg | mech kg | total kg | Δ vs pd | W |
|---|---:|---:|---:|---:|---:|---:|---:|
| fixed 85 mm MWIR + 4K EO | 180 | 0.95 | 0.41 | 1.09 | **2.45** | -1.53 | 38 |
| zoom to 175 mm (night NIIRS 6) + 4K EO | 262 | 1.39 | 0.86 | 1.72 | **3.97** | -0.00 | 46 |
| 15-300 mm zoom + 4K EO | 367 | 3.20 | 1.69 | 3.14 | **8.03** | +4.05 | 60 |

Layer 1's row is now the N6 (operator decision 2026-09-28; R-ISR-6 closed), 3.974 kg in a 262 mm ball; re-derived here at the new cruise speed it is 3.974 kg with a 174.6 mm lens (v1 175 mm). The full-fit CG with it is 24.3% MAC (SM 18.3%, inside the 30% forward gate). The alternatives not taken, priced on this aircraft with the pack frozen: the fixed-85 turret (2.45 kg) holds 1.5 h at 1.77 h bare but gives no night NIIRS 6; the 15–300 zoom (8.03 kg) fails it at 1.41 h faired.

### 7. Field of regard and the retract question

Ray march from the ball centre (x 0.22 m, z -0.1458 m — layer 1's Z_GIMBAL -0.120 does not put 55% of the ball below the belly; UPSTREAM FINDING, nil effect on the CG) against pod, wing, booms, prop disc, mast gimbals and tail: **98.8% of the lower hemisphere is clear**.

| Blocked by | share of lower hemisphere |
|---|---:|
| pod | 2.8% |
| wing | 2.1% |
| mast gimbal | 2.0% |
| prop disc | 0.4% |

The prop disc occupies the aft sector between the horizon and 5.3° depression over ±9.0° of azimuth; the camera looks forward and down. **Retract:** the ball needs 272 mm of pod depth at its station and the re-baselined pod has ~168 mm there — a **104 mm deficit** (v1: 37 mm on the 180 mm ball), and a pod of D_eq 414 mm (this one is 265 mm) would be needed: **it does not retract**. The pack block starts 36 mm aft of the ball and is not the obstacle lengthwise. A retract that fits needs a local round turret station — a 290 mm blister (ball + 10 mm clearance each side + 4 mm wall; loft's turret section), 282 mm deep inside against 272 mm needed. On layer 1's pod it adds 0.0334 m² of wetted area and 59 g of shell; through `pd.drag_polar` (the pod's form factor on L/D_max, its wetted area, the allowances re-taken) it is C_D·A +2.4 cm² and -0.002 h on station at layer 1's MTOW (the whole pod grown to that section, the bound: +8.2 cm², -0.008 h). `rec` prices the landings and the masses of both options. **Adopted (A-50): `TURRET_RETRACTS = False`** — no retract; the ball rides proud through the landing on a bag sized to hold it clear, and `rec` reads this symbol. Without a retract the airbag must hold the pod stroke + ball off the ground (471 mm by layer 2's energy method; `rec` sizes it) and the turret is qualified to 6 g × 1.5 on its mount with the dewar live, and to the rail's 4.02 g every launch (R-ISR-5, closing R-PD-GIMBAL-G and R-SD-GIMBAL-LAND as a requirement).

### 8. The salvage fit

The Supercam EO-only gimbal (1920×1080 at 2.9 µm, 129 mm, 150 µrad class) gives 0.072 m/px and NIIRS 3.0 by day (-4.1 against the canonical EO, the jitter again) and nothing at night; the CG case is layer 1's.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3: SENSOR GEOMETRY, THE TURRET, AND WHAT IT CAN SEE (`isr`)
==============================================================================

1. THE TWO CHANNELS, DEFINED (class figures, ASSUMED until a unit is on the bench)
  EO   3840x2160 at 2.0 um (7.68 mm wide), zoom 4.3-146 mm (34x), f/1.8 to f/4.5, Q 0.50-1.24
  MWIR 640x512 at 15 um (9.60 mm wide), f/4 cold shield, Q 1.12; lens EITHER 85 mm fixed OR 15-300 mm zoom
  design point 3,200 m AGL, ground speed 20.05 m/s (pd.V_CRUISE_DESIGN, no wind)

  GSD AT NADIR, m/px, and the F.7E claim each reproduces
  channel / focal length                    GSD m/px  swath m frame km^2  claim
  EO wide end                                  1.488     5715    18.3742  
  EO at the 'wide' claim's focal length        0.530     2035     2.3299  F.7E 0.53 m/px 'wide' = EO at 12.1 mm, NOT the wide end
  EO at the ID claim's focal length            0.075      288     0.0467  F.7E 7.5 cm/px 'ID' = EO at 85.3 mm (= the MWIR's 85 mm)
  EO narrow end                                0.044      168     0.0159  
  MWIR zoom wide end                           3.200     2048     3.3554  
  MWIR through the F.7E 85 mm                  0.565      361     0.1045  R-PD-MWIR: the MWIR through 85 mm, not the ID channel
  MWIR zoom narrow end                         0.160      102     0.0084  

  GSD vs LOOK ANGLE (EO at the ID focal length; MWIR through 85 mm)
   look deg  slant m  EO cross  EO along   EO gm  MWIR cross  MWIR along  MWIR gm
          0     3200     0.075     0.075   0.075       0.565       0.565    0.565
         15     3313     0.078     0.080   0.079       0.585       0.605    0.595
         30     3695     0.087     0.100   0.093       0.652       0.753    0.701
         45     4525     0.106     0.150   0.126       0.799       1.129    0.950
         60     6400     0.150     0.300   0.212       1.129       2.259    1.597

==============================================================================
2. SWATH, FOOTPRINT AND COVERAGE RATE at pd.V_CRUISE_DESIGN
==============================================================================
  sidelap 20% (mapping practice); coverage = swath x (1 - sidelap) x V_ground
  channel / focal length                    swath m  eff. m  km^2/h
  EO wide end                                  5715    4572   330.0
  EO at the 'wide' claim (53 cm/px)            2035    1628   117.5
  EO at the ID focal length                     288     230    16.6
  MWIR zoom wide end                           2048    1638   118.2
  MWIR through 85 mm                            361     289    20.9
  MWIR zoom narrow end                          102      82     5.9
  the F.7E's 120 km^2/h: the 0.53 m/px swath (2035 m) x the encyclopedia's 16.4 m/s x NO sidelap = 120.2 km^2/h (1.001x)
     at the DERIVED cruise 20.05 m/s the same definition gives 146.9 km^2/h; with 20% sidelap 117.5 km^2/h

  FOOTPRINT RATIOS — which pairing reproduces the F.7E's 711x and 34x
    EO optical zoom ratio, linear (narrow / wide end)                     34.0  <- reproduces 34x
    EO wide-end frame area / EO narrow-end frame area                   1156.0
    EO wide-end frame area / EO ID-focal-length frame area               393.8
    EO 'wide claim' (53 cm) frame area / EO ID frame area                 49.9
    EO 'wide claim' frame area / EO narrow-end frame area                146.6
    EO wide-end frame area / MWIR 85 mm frame area                       175.8
    EO wide-end frame area / MWIR zoom narrow-end frame area            2190.4
    EO 'wide claim' frame area / MWIR zoom narrow-end frame area         277.7
    MWIR zoom wide / narrow frame area                                   400.0
    MWIR zoom linear ratio                                                20.0
    EO ID GSD / EO narrow-end GSD, linear                                  1.7
    F.7E wide GSD / F.7E ID GSD, linear                                    7.1
  711x: NOT reproduced by any pairing of the stated channels (R-ISR-7)
  34x: reproduced by EO optical zoom ratio, linear (narrow / wide end)

==============================================================================
3. NIIRS BY THE GIQE — GIQE 5 (Harrington 2015) primary, GIQE 4 (Leachtenauer 1997) check
==============================================================================
  chain: diffraction x WFE (0.10/0.07 waves) x detector x smear x jitter -> ER -> RER, H;
  SNR from the photon budget on GIQE 4's 7%/15% reflectance pair (EO) and a 2 K target (MWIR, ASSUMED);
  LOS jitter 50 urad rms (turret floor, ASSUMED) + airframe 3.0 deg/s rms through a 20 Hz loop (ASSUMED placeholder);
  MWIR: NETD 28.5 mK at 10.0 ms, f/4, from Planck (no vendor figure).
  Validity flags: GIQE 5 fitted for GSD 3-80 in, RER 0.2-0.9, SNR >= 2; a flag means EXTRAPOLATION.
  The IR NIIRS scale has no public GIQE: the MWIR rows apply the visible GIQE to the MWIR chain.

  DAY, EO, Nordic clear, sun 10 deg
  mode                            f mm  GSD m    Q  t ms   SNR smear jit px   RER   N5   N4  flags
  EO wide end                      4.3  1.488 0.50  1.97  35.8  0.03   0.11 0.641  3.6  3.5  -
  EO 'wide' claim (53 cm/px)      12.1  0.530 0.50  1.97  35.8  0.08   0.30 0.575  5.1  4.8  -
  EO ID claim (85 mm)             85.3  0.075 0.72  4.00  34.9  1.13   2.13 0.164  7.1  6.0  GSD,RER
  EO narrow end                  146.2  0.044 1.24  4.00  20.4  1.93   3.65 0.097  6.3  6.1  GSD,RER

  DAY, EO, Nordic haze, sun 10 deg
  mode                            f mm  GSD m    Q  t ms   SNR smear jit px   RER   N5   N4  flags
  EO wide end                      4.3  1.488 0.50  4.00  33.5  0.06   0.11 0.641  3.6  3.5  -
  EO 'wide' claim (53 cm/px)      12.1  0.530 0.50  4.00  33.5  0.16   0.30 0.574  5.1  4.8  -
  EO ID claim (85 mm)             85.3  0.075 0.72  4.00  22.9  1.13   2.13 0.164  7.0  6.0  GSD,RER
  EO narrow end                  146.2  0.044 1.24  4.00  13.3  1.93   3.65 0.097  6.1  6.1  GSD,RER

  DAY, EO, Sahel dust, sun 55 deg
  mode                            f mm  GSD m    Q  t ms   SNR smear jit px   RER   N5   N4  flags
  EO wide end                      4.3  1.488 0.50  0.76  35.8  0.01   0.11 0.641  3.6  3.5  -
  EO 'wide' claim (53 cm/px)      12.1  0.530 0.50  0.76  35.8  0.03   0.30 0.575  5.1  4.8  -
  EO ID claim (85 mm)             85.3  0.075 0.72  1.61  35.8  0.45   2.13 0.165  7.1  6.0  GSD,RER
  EO narrow end                  146.2  0.044 1.24  4.00  32.9  1.93   3.65 0.097  6.4  6.1  GSD,RER

  NIGHT, MWIR, Nordic clear (2 K target on 290 K ground)
  mode                            f mm  GSD m    Q  t ms   SNR smear jit px   RER   N5   N4  flags
  MWIR zoom wide end              15.0  3.200 1.12 10.00  61.7  0.07   0.05 0.516  2.5  2.2  GSD
  MWIR 85 mm (F.7E)               85.0  0.565 1.12 10.00  61.7  0.37   0.28 0.470  5.0  4.4  -
  MWIR zoom 200 mm               200.0  0.240 1.12 10.00  61.7  0.88   0.67 0.353  6.2  5.3  -
  MWIR zoom narrow end           300.0  0.160 1.12 10.00  61.7  1.32   1.00 0.277  6.6  5.5  -

  NIGHT, MWIR, Nordic haze (2 K target on 290 K ground)
  mode                            f mm  GSD m    Q  t ms   SNR smear jit px   RER   N5   N4  flags
  MWIR zoom wide end              15.0  3.200 1.12 10.00  52.3  0.07   0.05 0.516  2.5  2.2  GSD
  MWIR 85 mm (F.7E)               85.0  0.565 1.12 10.00  52.3  0.37   0.28 0.470  5.0  4.4  -
  MWIR zoom 200 mm               200.0  0.240 1.12 10.00  52.3  0.88   0.67 0.353  6.2  5.3  -
  MWIR zoom narrow end           300.0  0.160 1.12 10.00  52.3  1.32   1.00 0.277  6.6  5.5  -

  NIGHT, MWIR, Sahel dust (2 K target on 290 K ground)
  mode                            f mm  GSD m    Q  t ms   SNR smear jit px   RER   N5   N4  flags
  MWIR zoom wide end              15.0  3.200 1.12 10.00  36.8  0.07   0.05 0.516  2.5  2.2  GSD
  MWIR 85 mm (F.7E)               85.0  0.565 1.12 10.00  36.8  0.37   0.28 0.470  5.0  4.4  -
  MWIR zoom 200 mm               200.0  0.240 1.12 10.00  36.8  0.88   0.67 0.353  6.1  5.3  -
  MWIR zoom narrow end           300.0  0.160 1.12 10.00  36.8  1.32   1.00 0.277  6.6  5.5  -

  THE F.7E's NIIRS 4 / 5 / 7 (wide / classify / ID) AGAINST THIS CHAIN (GIQE 5, Nordic clear)
    wide     EO at 12.1 mm: 5.1   (claim 4)   MWIR at 15 mm: 2.5
    classify MWIR at 85 mm: 5.0   (claim 5)
    ID       EO at 85.3 mm: 7.1 Nordic / 7.1 Sahel   (claim 7)  — GSD alone would give 8.0; jitter and smear take the rest

  FOCAL LENGTH FOR A NIIRS LEVEL (GIQE 5, Nordic clear; bisection on f)
    NIIRS  EO day, mm  MWIR night, mm   lens class
        4         5.6            41.8   fixed 85 mm suffices
        5        11.3            84.2   fixed 85 mm suffices
        6        23.3           174.6   needs the 15-300 mm zoom class
        7        58.5   NOT REACHABLE   -
  R-PD-MWIR: NIIRS 7 at night is NOT reachable at 3,200 m AGL on a 640x512/15 um core through 300 mm (gives 6.6); the F.7E's night 'ID' is an EO daytime figure.

  JITTER BAND — the turret's stabilisation floor sets the EO ID rating
   floor urad  EO ID N5  EO ID RER  MWIR 300 N5  MWIR 85 N5
           25       7.7      0.279          6.8         5.0
           50       7.1      0.164          6.6         5.0
          100       5.3      0.088          6.1         5.0
  R-ISR-1: LOS jitter <= 25 urad rms measured on a rate table with the airframe
  spectrum injected; at 100 urad the EO ID channel is 5.3 NIIRS.

==============================================================================
4. THE ATMOSPHERE OVER THE SLANT PATH, AND DETECTION RANGE vs TARGET SIZE
==============================================================================
  Beer-Lambert on LOWTRAN-7-class band coefficients (1/km at the surface; aerosol scale height 1.2 km, water 2.0 km):
  condition                                            vis aero vis mol MWIR aero MWIR mol
  Nordic clear (23 km vis, subarctic winter)              0.170   0.020     0.030    0.060   dry cold air: low water, low MWIR loss
  Nordic haze (5 km vis, rural, midlatitude summer)       0.782   0.020     0.120    0.100   fine rural aerosol: MWIR sees through most of it
  Sahel dust (5 km vis, desert aerosol, tropical)         0.782   0.020     0.350    0.160   coarse dust: extinguishes MWIR nearly as the visible

  TRANSMISSION from 3,200 m AGL to the ground
  condition                                            vis nadir  vis 45  vis 60 MWIR nadir  MWIR 45  MWIR 60
  Nordic clear (23 km vis, subarctic winter)               0.801   0.731   0.642      0.879    0.833    0.772
  Nordic haze (5 km vis, rural, midlatitude summer)        0.404   0.278   0.163      0.746    0.660    0.556
  Sahel dust (5 km vis, desert aerosol, tropical)          0.404   0.278   0.163      0.524    0.401    0.275

  RANGE BY THE JOHNSON CRITERIA (N50 detect 1.0 / recognise 4.0 / identify 6.4 cycles, threshold SNR 2.5),
  slant range in km, the SMALLER of the Nyquist limit and the contrast limit; 0 = not at 3.2 km. Older method than the NVESD TTP and labelled so.

  EO day at 85 mm, sun 10 deg
  target                condition                                             detect   recog   ident
  person, standing      Nordic clear (23 km vis, subarctic winter)               3.7     0.0     0.0
  person, standing      Nordic haze (5 km vis, rural, midlatitude summer)        0.0     0.0     0.0
  person, standing      Sahel dust (5 km vis, desert aerosol, tropical)          0.0     0.0     0.0
  car / pickup          Nordic clear (23 km vis, subarctic winter)               9.0     0.0     0.0
  car / pickup          Nordic haze (5 km vis, rural, midlatitude summer)        5.1     0.0     0.0
  car / pickup          Sahel dust (5 km vis, desert aerosol, tropical)          5.1     0.0     0.0
  truck / technical     Nordic clear (23 km vis, subarctic winter)              12.4     3.8     0.0
  truck / technical     Nordic haze (5 km vis, rural, midlatitude summer)        5.9     0.0     0.0
  truck / technical     Sahel dust (5 km vis, desert aerosol, tropical)          5.9     0.0     0.0

  EO day at 146 mm
  target                condition                                             detect   recog   ident
  person, standing      Nordic clear (23 km vis, subarctic winter)               0.0     0.0     0.0
  person, standing      Nordic haze (5 km vis, rural, midlatitude summer)        0.0     0.0     0.0
  person, standing      Sahel dust (5 km vis, desert aerosol, tropical)          0.0     0.0     0.0
  car / pickup          Nordic clear (23 km vis, subarctic winter)               5.8     0.0     0.0
  car / pickup          Nordic haze (5 km vis, rural, midlatitude summer)        0.0     0.0     0.0
  car / pickup          Sahel dust (5 km vis, desert aerosol, tropical)          0.0     0.0     0.0
  truck / technical     Nordic clear (23 km vis, subarctic winter)               7.7     0.0     0.0
  truck / technical     Nordic haze (5 km vis, rural, midlatitude summer)        0.0     0.0     0.0
  truck / technical     Sahel dust (5 km vis, desert aerosol, tropical)          0.0     0.0     0.0

  MWIR night at 85 mm
  target                condition                                             detect   recog   ident
  person, standing      Nordic clear (23 km vis, subarctic winter)               0.0     0.0     0.0
  person, standing      Nordic haze (5 km vis, rural, midlatitude summer)        0.0     0.0     0.0
  person, standing      Sahel dust (5 km vis, desert aerosol, tropical)          0.0     0.0     0.0
  car / pickup          Nordic clear (23 km vis, subarctic winter)               7.3     0.0     0.0
  car / pickup          Nordic haze (5 km vis, rural, midlatitude summer)        7.3     0.0     0.0
  car / pickup          Sahel dust (5 km vis, desert aerosol, tropical)          7.3     0.0     0.0
  truck / technical     Nordic clear (23 km vis, subarctic winter)              11.0     0.0     0.0
  truck / technical     Nordic haze (5 km vis, rural, midlatitude summer)       11.0     0.0     0.0
  truck / technical     Sahel dust (5 km vis, desert aerosol, tropical)         11.0     0.0     0.0

  MWIR night at 300 mm
  target                condition                                             detect   recog   ident
  person, standing      Nordic clear (23 km vis, subarctic winter)               6.6     0.0     0.0
  person, standing      Nordic haze (5 km vis, rural, midlatitude summer)        6.3     0.0     0.0
  person, standing      Sahel dust (5 km vis, desert aerosol, tropical)          5.7     0.0     0.0
  car / pickup          Nordic clear (23 km vis, subarctic winter)              17.3     4.6     0.0
  car / pickup          Nordic haze (5 km vis, rural, midlatitude summer)       15.3     4.5     0.0
  car / pickup          Sahel dust (5 km vis, desert aerosol, tropical)         11.9     4.2     0.0
  truck / technical     Nordic clear (23 km vis, subarctic winter)              25.4     7.1     4.5
  truck / technical     Nordic haze (5 km vis, rural, midlatitude summer)       21.3     6.8     4.4
  truck / technical     Sahel dust (5 km vis, desert aerosol, tropical)         15.2     6.1     4.1

==============================================================================
5. MOTION SMEAR AND LINE-OF-SIGHT JITTER at the ID focal lengths
==============================================================================
  ground speed 20.05 m/s (no wind); forward smear = V t_int / GSD; the exposure is what the
  auto-exposure needs on the background (cap 4 ms EO, 10 ms MWIR)
  channel, condition                            t ms  GSD m V smear px IFOV urad rate smear floor px
  EO 85 mm, Nordic sun 10 deg                   4.00  0.075       1.07      23.4      0.357     2.13
  EO 85 mm, Sahel sun 55 deg                    1.61  0.075       0.43      23.4      0.144     2.13
  EO 146 mm, Nordic                             4.00  0.044       1.83      13.7      0.612     3.65
  MWIR 85 mm                                   10.00  0.565       0.35     176.5      0.119     0.28
  MWIR 300 mm                                  10.00  0.160       1.25      50.0      0.419     1.00

  THE AIRFRAME'S RATES THROUGH THE GIMBAL LOOP
  first-order rate-loop sensitivity at 0.8 Hz with a 20 Hz crossover: |S| = 0.040 (-28 dB)
  `dyn` source: v1 `dyn`, CITED fallback (sibling not loadable)
  body rate source                             deg/s rms residual mrad/s EO 85 smear px MWIR 300 px
  PLACEHOLDER (ASSUMED, this file)                  3.00           2.093          0.357       0.419
  `dyn` q_rms at cruise                             1.65           1.151          0.196       0.230
  `dyn` p_rms at cruise                             2.99           2.086          0.356       0.417
  roll about the LOS at nadir (no roll axis, `dyn`): EO 85 mm corner smear 0.46 px at p_rms 2.99 deg/s
  roll about the LOS at nadir (no roll axis, `dyn`): MWIR 300 mm corner smear 0.21 px at p_rms 2.99 deg/s
  Every rate smear above is below the turret's own 50 urad floor (2.13 px at the EO ID IFOV): the floor, not the airframe, is the
  binding item, and it is a bench measurement (R-ISR-1), not an analysis.

==============================================================================
6. GEOLOCATION — pixel to ground, CEP50 / CEP90 at nadir and at 45 deg
==============================================================================
  AGL height: GNSS - DEM sigma 3.18 m (GNSS v 3.0, DEM 1.0, geoid 0.3);
              baro - DEM sigma 12.10 m (1.0 hPa = 12.1 m at 3,700 m)
  the F.7E's '5 m AGL': MET on GNSS-DEM, FAILED on baro-DEM -> the figure implies GNSS is available (R-ISR-4)
  attitude 0.05 deg pitch/roll, 0.15 deg heading; encoder 0.02; boresight 0.03 deg; GNSS h 1.5 m; timing 2 ms — all class, ASSUMED

  look 0 deg from nadir, EO at 85 mm (GSD 0.075 m)
  along-look term                     m     cross-look term                     m
  attitude/boresight (elev)        3.44     attitude/boresight (az)          3.44
  AGL height                       0.00     GNSS horizontal                  1.50
  GNSS horizontal                  1.50     pixel                            0.02
  timing                           0.04
  pixel                            0.02
  sigma along 3.76 m, cross 3.76 m -> CEP50 4.42 m (Grubbs 4.42), CEP90 8.06 m

  look 45 deg from nadir, EO at 85 mm (GSD 0.126 m)
  along-look term                     m     cross-look term                     m
  attitude/boresight (elev)        6.89     attitude/boresight (az)          8.62
  AGL height                       3.18     GNSS horizontal                  1.50
  GNSS horizontal                  1.50     pixel                            0.04
  timing                           0.04
  pixel                            0.04
  sigma along 7.73 m, cross 8.75 m -> CEP50 9.69 m (Grubbs 9.67), CEP90 17.72 m

  the SDK page's 4.4 m: CEP50 at nadir here is 4.42 m (1.00x — reproduced within 5% the claim, at NADIR only); at 45 deg 9.69 m (2.20x, OUTSIDE)
  the attitude term dominates: 0.05 deg at 3,200 m is 2.8 m; the claim is an INS-grade claim, not a camera claim.

==============================================================================
7. THE TURRET AND THE MAST SET AS AERODYNAMICS — R-PD-TURRET, R-PD-MAST
==============================================================================
  N6 turret 262 mm ball (the adopted fit), 55% exposed (144 mm proud), Re_D 265,957 at cruise: SUBCRITICAL (sphere crisis ~3e+05)
  Hoerner anchors on frontal area: sphere 0.47 sub / 0.15 supercritical, hemisphere on wall 0.40, faired protuberance 0.10
  C_D bare cap at h/D 0.55 (interpolated, +/-30%): 0.4117  vs layer 1's snapshot 0.4117 (+0.0000; v1 layer 1 assumed 0.35)
  C_D faired (aft fairing 3 x height = 433 mm, wetted 0.178 m^2, cf 0.0053): 0.132 (0.32x bare)
  masts: bare 2-D cylinder 1.00 (= pd.CD_MAST 1.00); finite L/D 25 -> 0.760;
         faired strut t/c 0.30, chord 40 mm, Re_c 40,577, cf 0.0066 -> 0.092 on frontal area (0.09x bare)

  HANDED BACK TO LAYER 1 — pd.drag_polar() and pd.endurance_at() with the globals set and restored
  case                                                     CD0  turret   masts   L/D   P W     h     dh
  layer 1 as published (N6, C_D 0.4117, bare masts)    0.02677 0.00274 0.00529 14.90  1258  1.60  +0.00
  N6 re-derived here, 262 mm, -0.000 kg, bare          0.02677 0.00275 0.00529 14.90  1258  1.60  -0.00
  N6 re-derived, turret faired C_D 0.132               0.02491 0.00088 0.00529 15.44  1219  1.69  +0.09
  masts finite-AR bare 0.760                           0.02560 0.00274 0.00412 15.23  1234  1.66  +0.05
  masts faired, C_D 0.092                              0.02236 0.00274 0.00088 16.23  1166  1.81  +0.21
  pd turret faired AND masts faired                    0.02050 0.00088 0.00088 16.87  1127  1.91  +0.31
  N6 re-derived, turret AND masts faired               0.02050 0.00088 0.00088 16.87  1127  1.91  +0.31
  alt: fixed-85 180 mm, -1.53 kg, bare                 0.02532 0.00129 0.00529 15.30  1189  1.77  +0.17
  alt: fixed-85 180 mm, faired                         0.02445 0.00042 0.00529 15.56  1171  1.81  +0.21
  alt: 15-300 ZOOM 367 mm, +4.05 kg, bare              0.02940 0.00537 0.00529 14.24  1429  1.25  -0.35
  alt: 15-300 ZOOM 367 mm, faired                      0.02572 0.00169 0.00529 15.24  1344  1.41  -0.20
  R-PD-TURRET: the N6 re-derived bare is -0.000 h against layer 1's snapshot (CONVERGED); faired it is +0.09 h.
  Against the 1.5 h requirement the adopted N6 holds bare (1.60 h) and holds faired (1.69 h).
  R-PD-MAST: the masts are 20% of CD0 bare and 4% faired: +0.21 h on THIS aircraft (v1: +0.49 h) — second to the wing (40% of CD0).
  A drag fraction buys a like fraction of the STATION time, and the station is now 1.60 h (v1 sized to the F.7E's 4 h): the lever is smaller in hours
  (+13.1% of station). The fairing must be RF-transparent (glass, not carbon); `sys` owns the antenna pattern.

==============================================================================
8. THE TURRET AS A MASS AND A VOLUME — what the lens class does to GIMBAL_MASS
==============================================================================
  packing rule: the train is FOLDED (the 120 mm core lies across the lens behind a 30 mm fold), and the longer of the two
  spans 90% of the ball (ASSUMED); shell 4 kg/m^2, mechanism 0.90 kg + 0.20 kg/kg, scaled with the ball
  from the F.7E-class anchor (3.00 kg in a 180 mm ball, v1 layer 1); 'd vs pd' is against pd.GIMBAL_MASS 3.974 kg (the N6)
  turret                         train mm ball mm payload  shell   mech TOTAL kg d vs pd     W  in the 180 mm class ball?
  fixed 85 mm MWIR + 4K EO            150     180    0.95   0.41   1.09     2.45   -1.53    38  yes
  N6: zoom to 175 mm + 4K EO          236     262    1.39   0.86   1.72     3.97   -0.00    46  NO: train 82 mm too long
  15-300 mm zoom MWIR + 4K EO         330     367    3.20   1.69   3.14     8.03   +4.05    60  NO: train 187 mm too long
  layer 1 now carries the N6 (operator decision, R-ISR-6 CLOSED): 3.974 kg in a 262 mm ball, INSIDE the 2.0-4.5 kg class band.
  the N6 re-derived at the new cruise speed: a zoom to 174.6 mm (v1 175 mm; lens 0.694 kg, 206 mm, scaled between the two anchors — ASSUMED law):
     ball 262.2 mm, 3.974 kg (-0.000 kg on pd's row); on-station 1.60 h bare / 1.69 h faired
  the alternatives the operator did not take: fixed-85 2.45 kg (INSIDE band), 15-300 zoom 8.03 kg (OUTSIDE band) in a 367 mm ball (1.40x the N6 diameter, 1.96x the frontal area).
  CG, full fit, turret pd N6 3.97 kg       : MTOW 61.57 kg, CG 24.33% MAC, SM 18.31% (gate fwd 30%) -> inside
  CG, full fit, turret fixed-85 2.45 kg    : MTOW 60.05 kg, CG 28.96% MAC, SM 13.69% (gate fwd 30%) -> inside
  CG, full fit, turret N6 here 3.97 kg     : MTOW 61.57 kg, CG 24.33% MAC, SM 18.31% (gate fwd 30%) -> inside
  CG, full fit, turret zoom 8.03 kg        : MTOW 65.63 kg, CG 13.11% MAC, SM 29.54% (gate fwd 30%) -> inside
  the fixed-85 turret's on-station: 1.77 h bare / 1.81 h faired against 1.5 h -> MET faired, MET bare
  the 15-300 zoom turret's on-station: 1.25 h bare / 1.41 h faired against 1.5 h -> FAILED faired, FAILED bare
  (the pack is frozen at pd's; a different turret would re-solve layer 1's fixed point — `mass` composes it)

==============================================================================
9. FIELD OF REGARD, THE PROP, THE POD — and the retract question (R-SD-GIMBAL-LAND)
==============================================================================
  turret centre x 0.22 m, z -0.1458 m (so 55% of the ball is below the belly at z -0.1327); elevation travel -110..+10 deg (ASSUMED class)
  ray march on a 5 x 2.5 deg grid to 3.5 m against pod, wing, booms, prop disc, mast gimbals, h-tail
  LOWER HEMISPHERE CLEAR: 98.8% (solid-angle weighted)
    blocked by pod              2.8% of the lower hemisphere's solid angle
    blocked by wing             2.1% of the lower hemisphere's solid angle
    blocked by mast gimbal      2.0% of the lower hemisphere's solid angle
    blocked by prop disc        0.4% of the lower hemisphere's solid angle
  the prop disc sits aft between -5.3 deg (disc bottom) and the horizon, +/-9.0 deg of azimuth: an aft look shallower than 5.3 deg below
  the horizon is THROUGH the disc (strobed, blade-passing at `prop`'s rate) — the camera looks forward and down.
   azimuth deg  highest clear el  lowest clear el
             0               0.0           -110.0
            45               0.0           -110.0
            90               0.0           -110.0
           135              -5.0           -110.0
           180              -7.5           -110.0

  RETRACT, on the re-baselined pod (D_eq 265 mm, 2.76 m): the 262 mm N6 ball needs 272 mm of pod depth at x 0.22 m; the pod inside
  depth is 210 mm at the max section and ~168 mm at the turret station (80% ASSUMED, `loft` draws it) -> deficit 104 mm (v1 37 mm on the 180 mm ball):
  IT DOES NOT RETRACT; a pod of D_eq 414 mm would take it. Lengthwise the pack block starts 36 mm aft of the ball (x 0.387 m;
  layer 1 packs it hard against the turret well, R-PD-CG) -> the pack is not the obstacle lengthwise.

  A-50 (b) A RETRACT THAT FITS: a round turret-well blister of D 290 mm (ball 262 + 2 x 10 clearance + 2 x 4 wall; loft's turret section) gives 282 mm inside
  against the 272 mm needed (+10 mm). On pd's 265 mm pod it adds 25 mm of section over 282 mm + two 150 mm ramps: +0.0334 m^2 wetted, 59 g of shell (1.77 kg/m^2, pd.POD_SHELL_KG_M)
  through pd.drag_polar (pod FF on L/D_max, S_wet, allowances re-taken): C_D0 +0.00005, C_D.A +2.4 cm^2, cruise power +1.1 W, on station -0.002 h at pd.MTOW
  (whole pod grown to 290 mm, the bound: C_D0 +0.00019, C_D.A +8.2 cm^2, -0.008 h). `rec` adds the mechanism and bag masses and the landings.
  (a) NO RETRACT: the bag holds the pod stroke + proud ball off the ground (layer 2's rule 327 + 144 = 471 mm; `rec` sizes it by its vented-bag model)
  and the turret is qualified to 6 g x 1.5 on its mount (R-ISR-5); the rail gives 4.02 g along the LOS axis every launch (R-PD-GIMBAL-G -> R-ISR-5).
  ADOPTED (A-50): TURRET_RETRACTS = False — no retract; the ball rides proud through the landing. `rec` reads this symbol and prices (a) against (b).

==============================================================================
10. THE SALVAGE FIT — Supercam EO-only gimbal in the same bay
==============================================================================
  1920x1080 at 2.9 um, 4.3-129 mm (30x), jitter 150 urad (class, ASSUMED); 1.20 kg (pd); no MWIR, no night
  mode                            GSD m  swath m  km^2/h   SNR   RER   N5   N4  flags
  wide end                        2.158     4144   239.2  35.8 0.662  3.1  3.0  GSD
  narrow end                      0.072      138     8.0  28.9 0.057  3.0  4.9  GSD,RER
  CG with the salvage fit (pd.cg_cases): 32.91% MAC, SM 9.74%; the aft case layer 2 trims.
  the salvage fit gives 3.0 NIIRS by day at 0.072 m — -4.1 against the canonical EO — and nothing at night.

==============================================================================
11. RE-BASELINE 2 CONVERGENCE — this file's figures on the new aircraft vs pd's CITED snapshot
==============================================================================
  figure                                   isr  pd snapshot      delta      tol  verdict   pd symbol
  N6 turret mass                        3.9742       3.9742    -0.0000   0.0397  CONVERGED  pd.GIMBAL_MASS [kg]
  N6 ball diameter                      0.2622       0.2620    +0.0002   0.0050  CONVERGED  pd.GIMBAL_D [m]
  turret C_D, bare (frontal)           0.41170      0.41170   +0.00000  0.00100  CONVERGED  pd.CD_TURRET [-]
  turret C_D A / S_ref (in CD0)        0.00275      0.00274   +0.00000  0.00001  CONVERGED  pd.drag_polar parts [-]
  on-station, N6 bare                   1.6020       1.6022    -0.0002   0.0200  CONVERGED  pd.T_ONSTATION_AVAIL [h]
  -> every owned figure converges on the snapshot.

  WHAT RE-BASELINE 2 MOVED (v1 isr, CITED, vs this run — changes of the aircraft, not errors)
  item                                                        v1       now
  cruise / ground speed, m/s                               19.73     20.05
  MWIR focal length for night NIIRS 6, mm                  175.0     174.6
  mast-fairing lever, h on station                         +0.49     +0.21
  retract pod-depth deficit, mm                               37       104
  coverage, EO 'wide' claim, 20% sidelap, km^2/h               -     117.5
  NIIRS (GIQE 5, Nordic clear) at the new speed: EO ID 7.06, MWIR 85 mm 5.01, MWIR 300 mm 6.64

==============================================================================
12. REQUIREMENTS THIS FILE ISSUES, AND WHAT IT CLOSES
==============================================================================
  R-PD-MWIR   CLOSED as a finding: the 7.5 cm/px 'ID' is EO at 85 mm (7.1 NIIRS on this chain); the MWIR through 85 mm is 56 cm/px, 5.0 NIIRS; NIIRS 6 at night needs 175 mm and NIIRS 7 is not reachable through 300 mm.
  R-PD-TURRET CLOSED: layer 1 carries this file's bare C_D 0.4117 on the 262 mm N6 (v1 assumed 0.35); re-derived 0.4117 bare / 0.132 faired; on-station 1.60 / 1.69 h against layer 1's 1.60 h.
  R-ISR-1     LOS jitter <= 25 urad rms on a rate table with `dyn`'s spectrum injected; acceptance: EO at 85 mm rates >= 7.7 NIIRS on a resolution target.
  R-ISR-2     turret + fairing in a tunnel or CFD at Re_D 265,783: C_D on frontal area within +/-30% of 0.132 faired; a trip strip at the drag crisis is the fallback.
  R-ISR-3     faired masts: C_D <= 0.183 on frontal area (2x the strut estimate) AND the antenna pattern through a glass fairing within 1 dB (`sys`): worth +0.21 h on this aircraft (v1 +0.49 h).
  R-ISR-4     geolocation CEP50 <= 4.4 m at nadir requires INS attitude <= 0.05 deg and GNSS; the '5 m AGL' is GNSS-DEM (3.2 m), not baro (12.1 m). Owner: `sys`.
  R-ISR-5     turret shock: 4.02 g rail (x1.5 = 6.0 g) and 6 g x 1.5 landing on the mount, dewar live; no retract exists on pd's section (deficit 104 mm); one fits a 290 mm blister at -0.002 h; ADOPTED (A-50): NO retract, the turret lands proud and is qualified. Owner: `rec`/`ops`.
  R-ISR-6     CLOSED by operator decision (2026-09-28): the N6 is adopted — a 175 mm zoom in a 262 mm ball at 3.97 kg, 1.60 h bare / 1.69 h faired / 1.91 h with the masts faired against 1.5 h. Priced alternatives: fixed-85 2.45 kg 1.77 h bare (no night NIIRS 6); 15-300 zoom 8.03 kg 1.41 h faired. `mfg` builds the N6 (v1 A-14 built the fixed-85).
  R-ISR-7     the F.7E's 711x footprint figure is reproduced by no pairing of the stated channels (nearest: EO wide / EO ID frame area 394x); the page must define it or drop it.
  R-ISR-8     the cryocooler at -40 C and the window's anti-fog at -40 C: `env`; the 25 W steady is a +20 C figure.

  UPSTREAM FINDING
  fischer26e_pd.py Z_GIMBAL = -0.120 m puts the ball's centre -12.7 mm from the belly line; GIMBAL_EXPOSED 0.55 requires
  -0.1458 m. Effect on the CG: -1.67 mm of z at MTOW — nil; corrected number carried here as TURRET_Z_CENTRE.

  selfcheck: 108 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * EO block: 3840x2160 at 2.0 um, 4.3-146 mm f/1.8-4.5, QE 0.55, 2.5 e- read, 7,000 e- well, 0.75 optics, 0.10 waves
      1/1.8" 4K block-camera class figures; the pitch is fixed by the F.7E ID claim and the zoom ratio by its 34x.
  * MWIR: f/4 cold shield, QE 0.70, 7 Me- well, 300 e- read, 0.80 optics, 0.07 waves, half-well integration, 3.7-4.8 um less the CO2 notch
      cooled 640x512/15 um core class figures; the NETD is computed from them, not quoted.
  * 15-300 mm f/4 cooled zoom: 2.5 kg, 300 mm long, 110 mm dia; 85 mm fixed: 0.25 kg, 75 mm; core 0.55 kg, 120 mm; EO block 0.15 kg
      Ophir SupIR-class and HOT-core class figures; no unit weighed.
  * Turret build-up: shell 4 kg/m^2, mechanism 0.90 kg + 0.20 kg/kg on the 180 mm / 3.00 kg class anchor (v1 layer 1), train at 90% of the ball, elevation -110..+10 deg
      class proportions for a 2-axis stabilised ball; a vendor quote replaces them.
  * Stabilisation: airframe 3.0 deg/s rms at 0.8 Hz (PLACEHOLDER; `dyn` gives 1.65 / 2.99 deg/s, v1 `dyn`, CITED fallback (sibling not loadable)), 20 Hz loop, 50 urad floor (band 25-100)
      the floor is the binding item and is a rate-table measurement (R-ISR-1).
  * Atmosphere: LOWTRAN-7-class band extinction, three conditions, scale heights 1.2 / 2.0 km, Koschmieder 3.912/V
      band averages carry +/-30% against a line-by-line run; no MODTRAN was run.
  * Solar: 530 W/m^2 in 0.45-0.65 um at TOA, air-mass exponential, 50% of the scattered light reaching the ground; sun 10 deg Nordic / 55 deg Sahel
      a stated irradiance model; the SNR follows it.
  * GIQE 4 / 5 coefficients and validity bands as published; the visible GIQE applied to the MWIR chain; the 2 K MWIR contrast
      no public IR GIQE exists; the MWIR NIIRS is labelled an application of the visible fit.
  * Johnson N50 1.0 / 4.0 / 6.4, threshold SNR 2.5, target dimensions and night dT 4-6 K, day contrast 0.15
      the older range method; NVESD TTP supersedes it and is not implemented.
  * Hoerner anchors 0.47 / 0.15 / 0.40 / 0.10, the cap interpolation, fairing 3x height, strut t/c 0.30, finite-AR factors
      handbook values on frontal area with a stated interpolation (R-ISR-2).
  * Geolocation sigmas: GNSS 1.5 / 3.0 m, DEM 1.0, geoid 0.3, attitude 0.05 / 0.15 deg, encoder 0.02, boresight 0.03, timing 2 ms, 1 hPa
      tactical aided-MEMS and L1+SBAS class figures.
  * Supercam: 1920x1080 at 2.9 um, 4.3-129 mm, 28 mm pupil, 150 urad jitter
      1/2.8" 30x block class; the gimbal has not been characterised on this programme's bench.
  * Sidelap 20%, forelap 60%, pod depth 80% of max at the turret station
      mapping practice and a layout proportion `loft` replaces.

==============================================================================
MASS DELTAS AGAINST LAYER 1 (pd.MASS_ITEMS row 'gimbal (cooled-MWIR zoom, or salvage fit)')
==============================================================================
  the row IS the N6 since re-baseline 2 (pd.GIMBAL_MASS 3.974 kg, CITED from this file); deltas below
  are against it:
  night-NIIRS-6 zoom to 174.6 mm + 4K EO turret (ADOPTED): 3.974 kg (-0.000 kg — convergence), ball 262.2 mm
  fixed 85 mm MWIR + 4K EO turret (not taken): 2.45 kg (-1.53 kg), ball 180 mm
  15-300 mm zoom MWIR + 4K EO turret (not taken): 8.03 kg (+4.05 kg), ball 367 mm

```
