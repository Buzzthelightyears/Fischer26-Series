<a id="fischer26e-dyn"></a>
<!-- page: /chapters/fischer26e-flight-dynamics.html | slug: fischer26e-flight-dynamics -->

```yaml
id: "F.E-DYN"
title: Fischer 26E — Inertia, Flight Dynamics, Handling and Actuation
cluster: FISCHER26
source: /chapters/fischer26e-flight-dynamics.html
depends_on: ["F.E-PD", "F.E-SD", "F.7E"]
related: ["F.E-FCS", "F.E-ISR", "F.E-SYS", "F.E-LOFT"]
influences: ["F.E-FCS", "F.E-ISR", "F.E-SYS", "F.E-MASS", "F.E-LOFT"]
status: reference
trl: 2
```

## Fischer 26E — Inertia, Flight Dynamics, Handling and Actuation

*Source page:* `/chapters/fischer26e-flight-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-DYN

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Mass moments of inertia for every payload fit, the longitudinal and lateral-directional derivatives and modes graded against MIL-F-8785C, the pusher's power coupling, the RMS airframe rates a belly gimbal must reject in Dryden turbulence with the line-of-sight jitter and ground smear that follow, and the hinge moments, servos, actuation mass and power for `sys`. Computed by `fischer26e_dyn.py`; this page is generated from it.

> **KEY TAKEAWAY:** On the re-baselined 61.57 kg aircraft (wing root at 1.30 m, 6.67 m span) the plant `fcs` flies is **57.40 / 59.88 / 115.67 kg m²** (I_xx / I_yy / I_zz, full fit). The short period is 3.44 rad/s, ζ 0.71; its CAP 1.85 is inside the MIL-F-8785C Level 1 band on every fit and point. The dutch roll is no worse than Level 1 anywhere (1.98 rad/s, ζ 0.23 at cruise). The **spiral** is Level 3: T_double **6.4 s** against 20 s, because 2° of dihedral gives only C_l_β -0.0486 against C_n_β +0.0709; 8.8° of dihedral would buy Level 1, or `fcs` holds bank (R-DYN-5). Re-baseline convergence: the distributed tail row sits at 0.933 L_tail against layer 1's 0.93 (-1 mm, converged); the servos select at **0.850 kg** against the 0.85 kg snapshot (-0.000 kg, converged), and with them in place the most-aft fit's static margin is **6.6%** against the 5% gate (met; 6.6% on layer 1's servo row). The h-tail sits 180 mm above the thrust line inside the pusher's wake (A-39): power-on η_t up to 1.41 at rail exit, and the power-off→on trim step is 2.95° against R-DYN-4's 2° (outside on the upper bound — a trim test decides). In moderate turbulence the airframe rolls at 2.59 °/s RMS; a 2-axis turret cannot hold the EO ID pixel at nadir (1.9 px smear, R-DYN-GIM-1). Actuation power for `sys`: 3.4 W average / 150 W peak.

### 1. Inertia roll-up

Direct summation over `pd.mass_items()` with own-inertias for the wing (200 chord-proportional strips), the booms (layer 2's tube), the tail plates, the pod shell, the two-layer pack block, the harness rod, the gimbal sphere and the Starlink plate; everything else a point at its layer-1 station. Body axes, x forward, z down, about each fit's CG.

| Fit | kg | CG (L1) | I_xx | I_yy | I_zz | I_xz |
|---|---:|---:|---:|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 61.57 | 24.3% | 57.40 | 59.88 | 115.67 | +3.72 |
| salvage EO gimbal, Starlink, masts, dome | 58.80 | 32.9% | 57.28 | 55.23 | 111.11 | +3.05 |
| full set, masts removed (workshop swap) | 60.07 | 23.1% | 54.69 | 59.41 | 112.50 | +3.69 |
| salvage gimbal, masts removed | 57.30 | 31.9% | 54.57 | 54.81 | 107.99 | +3.02 |
| full set, no Starlink (LOS-only sortie) | 60.31 | 27.6% | 57.39 | 58.37 | 114.15 | +3.82 |
| salvage gimbal, no Starlink, masts removed | 56.04 | 35.6% | 54.56 | 53.15 | 106.33 | +3.12 |

Point-mass placement guesses are 18% of I_yy and 9% of I_xx; a swing test (R-DYN-1) with 10 % / 15 % acceptance replaces the roll-up.

### 2. Derivatives at the design cruise

Lift slopes, downwash and tail volume are layer 1's, so C_m_α = a_w (cg − x_np) is layer 2's static margin by construction. Rate and acceleration terms by Nelson's tail forms; the lateral set by strip theory on the planform (I2 = 0.0712), a potential-flow crossflow integral for the high-wing dihedral effect (-0.0054, DATCOM's closed form -0.0059), Munk's slender-body term for the pod, and layer 2's C_l_p, C_l_δa and C_n_δr.

| Longitudinal | per rad |
|---|---:|
| C_L_α | +5.0952 |
| C_m_α | -0.8761 |
| C_L_q | +2.6925 |
| C_m_q | -8.9051 |
| C_m_α̇ | -2.4655 |
| C_m_δe | -0.7404 |

| Lateral-directional | per rad |
|---|---:|
| C_y_β | -0.2702 |
| C_l_β | -0.0486 |
| C_n_β | +0.0709 |
| C_l_p | -0.6863 |
| C_n_r | -0.0600 |
| C_l_r | +0.2310 |
| C_n_p | -0.1104 |
| C_l_δa | +0.2688 |
| C_n_δr | +0.0361 |
| C_n_δa | -0.0429 |

The h-tail is 180 mm above the thrust line inside a 368 mm full-power wake (39% of its span): power-on η_t up to 1.41 at rail exit, an elevator trim step of +2.47° (upper bound); the modes are on the power-off tail. The thrust line sits 23 mm from the CG: full power costs 0.34° of elevator, and the disc 1.32 m aft of the CG is worth +0.47% MAC of stabilising normal force.

### 3. Modes and handling grade (MIL-F-8785C Class I, cat B cruise / cat C launch)

| Fit | Flight point | ω_sp / ζ_sp | CAP (L) | ζ_ph (L) | ω_dr / ζ_dr (L) | τ_R s (L) | spiral T₂ s (L) |
|---|---|---|---|---|---|---|---|
| full set: cooled gimbal, Starl | design cruise, 3,700 m | 3.44 / 0.71 | 1.85 (1) | 0.013 (2) | 1.98 / 0.23 (1) | 0.102 (1) | 6.4 (3) |
| full set: cooled gimbal, Starl | 1.2 Vs at the design altit | 3.19 / 0.71 | 1.87 (1) | 0.002 (2) | 1.91 / 0.26 (1) | 0.112 (1) | 5.1 (3) |
| full set: cooled gimbal, Starl | 1.2 Vs at sea level (rail  | 3.45 / 0.79 | 2.19 (1) | 0.005 (2) | 1.93 / 0.32 (1) | 0.093 (1) | 4.3 (3) |
| full set, masts removed (works | design cruise, 3,700 m | 3.54 / 0.70 | 1.91 (1) | 0.014 (2) | 2.01 / 0.23 (1) | 0.097 (1) | 6.5 (3) |
| full set, masts removed (works | 1.2 Vs at the design altit | 3.28 / 0.71 | 1.93 (1) | 0.003 (2) | 1.92 / 0.26 (1) | 0.106 (1) | 5.2 (3) |
| full set, masts removed (works | 1.2 Vs at sea level (rail  | 3.54 / 0.78 | 2.25 (1) | 0.005 (2) | 1.95 / 0.32 (1) | 0.089 (1) | 4.4 (3) |
| salvage gimbal, no Starlink, m | design cruise, 3,700 m | 2.88 / 0.91 | 1.18 (1) | 0.048 (1) | 2.00 / 0.22 (1) | 0.097 (1) | 7.0 (3) |
| salvage gimbal, no Starlink, m | 1.2 Vs at the design altit | 2.68 / 0.91 | 1.20 (1) | 0.040 (2) | 1.92 / 0.25 (1) | 0.106 (1) | 5.6 (3) |
| salvage gimbal, no Starlink, m | 1.2 Vs at sea level (rail  | 3.00 / 0.97 | 1.50 (1) | 0.075 (1) | 1.94 / 0.31 (1) | 0.088 (1) | 4.7 (3) |

Eigenvalues are checked against the closed forms: short period 3.43 rad/s / ζ 0.71 (exact 3.44 / 0.71); Lanchester phugoid 0.692 rad/s (exact 0.552). The dihedral sweep gives spiral Level 1 at 8.8° and Level 2 at 3.7°.

### Re-baseline 2 convergence

| Figure | dyn | layer 1 snapshot | Δ | verdict |
|---|---:|---:|---:|---|
| tail-row centroid, m | 3.392 | 3.393 | -0.001 | converged |
| tail-row arm, × L_tail | 0.933 | 0.934 | -0.001 | |
| servos + linkages, kg | 0.850 | 0.850 | -0.000 | converged |
| aft SM, most-aft fit | 6.61% (dyn servos) | 7.07% (row CG) | -0.47% | gate 5%: met |

### 4. What the gimbal needs

Dryden (MIL-F-8785C, L 533 m), σ 1.54 m/s, open loop through the section-3 matrices: q_rms **2.80 °/s**, p_rms **2.59 °/s**, r_rms 3.21 °/s; the airframe's own attitude is 4.82° pitch / 5.17° roll RMS. On the tilt axis a type-2 loop at 20 Hz leaves 3.8 µrad (1.2 cm at 3,200 m, 0.16 EO px); the 0.33 px budget needs **13.9 Hz** for the EO ID channel and 7.2 Hz for the 27 cm MWIR pixel (R-DYN-GIM-2). Roll is the axis a 2-axis turret does not have: the pan rate to hold the line of sight is p tan δ + r.

| Depression | pan rate RMS °/s | 3σ °/s |
|---|---:|---:|
| 45° | 5.8 | 17.4 |
| 60° | 7.7 | 23.1 |
| 75° | 12.9 | 38.6 |
| 85° | 32.8 | 98.5 |

At nadir the pan axis is the line of sight, roll is uncorrectable, and the base roll rate smears the EO ID pixel by **1.93 px** (14.5 cm) and the MWIR pixel by 2.63 px — R-DYN-GIM-1, `isr` picks.

### 5. Actuation

Thin-airfoil plain-flap hinge moments (Glauert), sizing on theory with a 60%–80% viscous band; V_D with full deflection and the surface's local α (capped at its stall) governs every surface.

| Surface | design HM Nm | servo torque Nm (×1.5) | rate °/s | class | g × n |
|---|---:|---:|---:|---|---|
| aileron (per side) | 4.13 | 6.20 | 214 | UAV industrial, 150 g | 150 × 2 |
| elevator (one surface) | 5.76 | 8.63 | 34 | UAV industrial, 150 g | 150 × 1 |
| rudder (per fin) | 3.45 | 5.18 | 29 | UAV industrial, 150 g | 150 × 2 |

Actuation **0.850 kg** (0.750 servos + 0.100 linkages) against layer 1's `servos + linkages` row of 0.85 kg: **-0.000 kg**. Power for `sys`: 3.4 W average in moderate turbulence, 150 W peak (18.8 A at 8 V). No servo in the class table is rated below -20 °C against a -40 °C envelope (R-DYN-SERVO-T).

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3 `dyn`: INERTIA, FLIGHT DYNAMICS, HANDLING, ACTUATION
==============================================================================

1. INERTIA ROLL-UP  (body axes, x forward, z down, about the CG of each fit)
  from pd.mass_items(): 224 elements (200 wing strips, 2 booms, 3 tail plates, pod shell, pack block, harness rod, sphere, plate, points)
  pack block 316 x 184 x 153 mm (layer 1's two-layer closure); booms 0.639 kg each, 1.94 m (layer 2)
  paired items given a y here: mast gimbals +/-1.501 m (layer 1's station), aileron servos +/-2.702 m, rudder servos +/-0.817 m (ASSUMED)

  fit                                                kg   CG L1 CG elem    I_xx    I_yy    I_zz    I_xz  kg m^2
  full set: cooled gimbal, Starlink, masts, dom   61.57  24.33%  24.76%  57.401  59.885 115.666   3.719
  salvage EO gimbal, Starlink, masts, dome        58.80  32.91%  33.36%  57.283  55.229 111.109   3.050
  full set, masts removed (workshop swap)         60.07  23.13%  23.57%  54.691  59.413 112.498   3.691
  salvage gimbal, masts removed                   57.30  31.87%  32.33%  54.573  54.811 107.995   3.023
  full set, no Starlink (LOS-only sortie)         60.31  27.61%  28.05%  57.386  58.368 114.150   3.824
  salvage gimbal, no Starlink, masts removed      56.04  35.57%  36.04%  54.560  53.146 106.328   3.120
  CG L1 = layer 1's row CG (the envelope every derivative below is evaluated at); CG elem = the
  CG of the distributed elements, +0.43% MAC from it on the full fit — see UPSTREAM FINDING

  full fit: radii of gyration  k_x 0.966 m (0.145 b)   k_y 0.986 m (0.36 L_pod)   k_z 1.371 m
  I_xx + I_yy - I_zz = +1.619 kg m^2 (must be >= 0: it is MET)
  I_xy +5.55e-16, I_yz +6.02e-16 (symmetry, must be ~0)
  I_xz +3.719 kg m^2 = +0.046 of sqrt(I_xx I_zz): the pack sits 84 mm below and 925 mm ahead of the CG, the tail 136 mm above and 2.06 m aft

  WHERE EACH INERTIA COMES FROM (full fit): own-inertia of the distributed items,
  parallel-axis terms of distributed items at layer-1 stations, and parallel-axis
  terms of POINT masses at layer-1 stations that are a placement guess
    Ixx: own   1.3%   distributed-at-station  89.2%   point-mass placement   9.5%
    Iyy: own  10.1%   distributed-at-station  72.0%   point-mass placement  17.9%
    Izz: own   5.6%   distributed-at-station  80.5%   point-mass placement  13.9%

  item                                            I_xx    I_yy    I_zz   share of I_yy
    battery pack, as built                         0.182  13.434  13.338    22.4%
    h-tail plate                                   0.519  10.012  10.451    16.7%
    fin plate                                      1.517   9.966  11.244    16.6%
    gimbal (cooled-MWIR zoom, or salvage fit)      0.162   6.370   6.235    10.6%
    motor + ESC + propeller + mount                0.004   3.891   3.886     6.5%
    recovery system (canopy, bag, airbag)          0.002   3.425   3.424     5.7%
    fuselage pod                                   0.112   3.385   3.364     5.7%
    boom                                           0.859   2.070   2.918     3.5%
  R-DYN-1: the inertias shall be measured by a bifilar/compound-pendulum swing test on
  the built airframe in the full fit; acceptance: I_yy and I_zz within 10% and I_xx within
  15% of the values above, else the derivatives in section 2 are re-run on the measured set.

==============================================================================
2. STABILITY DERIVATIVES  (per rad; handbook forms named in the docstrings)
==============================================================================
  at the design cruise: V 20.05 m/s TAS, rho 0.845, q 169.9 Pa, CL 0.799, CD 0.0536, full fit CG 24.33% MAC, x_np 42.65% (layer 1)
  a_w 4.784, a_t 3.731, a_v 2.004 (plain AR 1.6; end-plated x1.35 -> 2.488, band only), deps/da 0.305, eta_t 0.90 (layer 1, power-off; the power-on band is section 4)
  tail arm from the CG 2.062 m = 3.01 MAC; Vh about the CG 0.401 (layer 1's 0.400 is about the wing c/4)

  LONGITUDINAL                    cruise      1.2Vs alt   1.2Vs SL
    C_L_alpha                                       5.0952      5.0952     5.0952
    C_m_alpha  (= a_w (cg - x_np), layer 2's SM)   -0.8761     -0.8761    -0.8761
    C_D_alpha                                       0.3425      0.4019     0.4019
    C_L_q     (tail, Nelson 3.3)                    2.6925      2.6925     2.6925
    C_m_q     (tail x 1.1 wing-body, Nelson)       -8.9051     -8.9051    -8.9051
    C_L_alphadot (downwash lag, Nelson)             0.8200      0.8200     0.8200
    C_m_alphadot (downwash lag, Nelson)            -2.4655     -2.4655    -2.4655
    C_X_u     (-3 C_D, constant-power prop)        -0.1608     -0.1923    -0.1907
    C_Z_u     (-2 C_L, M = 0)                      -1.5976     -1.8750    -1.8750
    C_m_de    (tau_e 0.55)                         -0.7404     -0.7404    -0.7404
    C_L_de                                          0.2463      0.2463     0.2463

  LATERAL-DIRECTIONAL             cruise      1.2Vs alt   1.2Vs SL
    C_y_beta  (fins + pod + dihedral)              -0.2702     -0.2702    -0.2702
    C_l_beta  (dihedral + high wing + fins)        -0.0486     -0.0486    -0.0486
    C_n_beta  (fins - Munk pod/booms + wing)        0.0709      0.0728     0.0728
    C_l_p     (layer 2 wing + fins + tailplane)    -0.6863     -0.6863    -0.6863
    C_n_p     (strip -2 I2 CL + fins)              -0.1104     -0.1302    -0.1302
    C_l_r     (strip 4 I2 CL + fins)                0.2310      0.2705     0.2705
    C_n_r     (strip -4 I2 CD + fins)              -0.0600     -0.0630    -0.0628
    C_y_p                                          -0.0110     -0.0110    -0.0110
    C_y_r                                           0.1446      0.1446     0.1446
    C_l_da    (layer 2)                             0.2688      0.2688     0.2688
    C_n_da    (K -0.2 C_L C_l_da)                  -0.0429     -0.0504    -0.0504
    C_n_dr    (layer 2)                             0.0361      0.0361     0.0361
    C_y_dr                                          0.1169      0.1169     0.1169
    C_l_dr                                          0.0028      0.0028     0.0028

  C_l_beta build-up (cruise): dihedral (strip, 2.0 deg) -0.0377; high wing, potential-flow crossflow -0.0054
    (DATCOM closed form for the same geometry -0.0059 — agrees to 9%); fins -0.0055 (their ac 157 mm above the CG)
    the high wing is worth 0.3 deg of dihedral on a 0.040 d/b pod — small, because the pod is slender
  C_n_beta build-up (cruise): fins +0.0723; pod + booms (Munk, k2-k1 0.9, fill 0.65) -0.0065; wing CL^2/(4 pi A) +0.0051
    layer 2's yaw_authority() C_n_beta 0.0706 carries a -0.0015 pod term; this file's pod term is 4.3x larger and C_n_beta is 1.00x layer 2's
  |C_l_beta / C_n_beta| 0.69
  strip-theory factor I2 = int y^2 c dy/(S b^2) = 0.0712: C_l_r/C_L 0.285 (handbook 0.25), C_n_p/C_L -0.142 (handbook -0.125), C_n_r/C_D -0.285
  C_l_p: wing -0.682 + fins -0.0003 + tailplane -0.0045
  R-DYN-2: C_n_beta and C_l_beta shall be identified in flight (doublets, 1.2 Vs and V_C) or in a
  tunnel; acceptance: within 25% of the values above, else `fcs` re-tunes the yaw damper on the
  measured set. The twin-fin end-plating alone moves C_n_beta by +25%.

==============================================================================
3. THE MODES AND THE HANDLING GRADE  (MIL-F-8785C Class I; the 26E is unmanned and
   the bands are an airframe-quality proxy for the autopilot `fcs` closes)
==============================================================================

  FIT: full set: cooled gimbal, Starlink, masts, dome  (61.57 kg, CG 24.33%, I_xx 57.40 I_yy 59.88 I_zz 115.67 I_xz +3.72)
  flight point                                   V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 3,700 m                     20.05  3.44 0.710  1.85 1  0.552  0.013 2  1.98 0.230 1  0.10 1    6.4 3
  1.2 Vs at the design altitude (loiter tur  18.50  3.19 0.711  1.87 1  0.595  0.002 2  1.91 0.259 1  0.11 1    5.1 3
  1.2 Vs at sea level (rail exit)            15.37  3.45 0.789  2.19 1  0.661  0.005 2  1.93 0.316 1  0.09 1    4.3 3

  FIT: full set, masts removed (workshop swap)  (60.07 kg, CG 23.13%, I_xx 54.69 I_yy 59.41 I_zz 112.50 I_xz +3.69)
  flight point                                   V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 3,700 m                     20.05  3.54 0.705  1.91 1  0.556  0.014 2  2.01 0.230 1  0.10 1    6.5 3
  1.2 Vs at the design altitude (loiter tur  18.50  3.28 0.706  1.93 1  0.599  0.003 2  1.92 0.259 1  0.11 1    5.2 3
  1.2 Vs at sea level (rail exit)            15.37  3.54 0.784  2.25 1  0.667  0.005 2  1.95 0.315 1  0.09 1    4.4 3

  FIT: salvage gimbal, no Starlink, masts removed  (56.04 kg, CG 35.57%, I_xx 54.56 I_yy 53.15 I_zz 106.33 I_xz +3.12)
  flight point                                   V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 3,700 m                     20.05  2.88 0.909  1.18 1  0.435  0.048 1  2.00 0.224 1  0.10 1    7.0 3
  1.2 Vs at the design altitude (loiter tur  18.50  2.68 0.906  1.20 1  0.467  0.040 2  1.92 0.251 1  0.11 1    5.6 3
  1.2 Vs at sea level (rail exit)            15.37  3.00 0.965  1.50 1  0.502  0.075 1  1.94 0.305 1  0.09 1    4.7 3

  DESIGN CRUISE, FULL FIT — the eigenvalues and the closed forms they must reproduce
    longitudinal: -2.4405-2.4173j, -2.4405+2.4173j, -0.0071-0.5522j, -0.0071+0.5522j
    short period  w_n 3.435 rad/s (2.60 s), zeta 0.710, T_half 0.28 s;  closed form w_n 3.427, zeta 0.706
    phugoid       w_n 0.5523 rad/s (11.4 s), zeta 0.013, T_half 98 s;  Lanchester w_n 0.6918, zeta 0.071
    n/alpha 6.38 g/rad -> CAP 1.850 1/(g s^2); MIL-F-8785C cat B level 1 band CAP 0.085..3.6, zeta 0.3..2.0 -> LEVEL 1
    phugoid zeta 0.013 against level 1 >= 0.04 -> LEVEL 2  (a low-drag electric aircraft with a constant-power prop: the phugoid is lightly damped, `fcs` holds it)
    lateral:      -9.79173, -0.4569-1.9313j, -0.4569+1.9313j, +0.10904
    dutch roll    w_n 1.985 rad/s (3.25 s), zeta 0.230, zeta.w_n 0.457;  closed form w_n 1.723, zeta 0.143
                  level 1 (cat B) needs zeta >= 0.08, zeta.w_n >= 0.15, w_n >= 0.4 -> LEVEL 1
    roll mode     tau_R 0.102 s (level 1 cat B <= 1.4 s) -> LEVEL 1
    spiral        divergent, T_double 6.4 s (level 1 cat B >= 20.0 s) -> LEVEL 3

  THE DUTCH ROLL across all 6 fits x 3 points: worst level 1; lowest zeta 0.224, lowest w_n 1.90 rad/s
  the fins carry 102% of C_n_beta and 75% of C_n_r; the dutch-roll damping is the fins'
  R-DYN-3: `fcs` shall carry a yaw damper; acceptance: closed-loop dutch-roll zeta >= 0.08 at every fit and flight point above, with the rudder authority of layer 2.

==============================================================================
3b. THE SPIRAL — the mode that fails, and what dihedral would buy it back
==============================================================================
  cruise, full fit: spiral root +0.1090 1/s -> T_double 6.4 s against MIL-F-8785C cat B
  level 1 >= 20 s, level 2 >= 8 s, level 3 >= 4 s -> LEVEL 3: FAILED level 1
  why: the approximate root is (L_b N_r - N_b L_r)/L_b, and with C_l_beta -0.0486 (2.0 deg dihedral on a
  0.040 d/b pod, fins 157 mm above the CG) against C_n_beta 0.0709 and C_l_r 0.231 at
  cruise CL 0.80, the weathercock wins: N_b L_r 0.01638 > L_b N_r 0.00291

   dihedral deg  C_l_beta      spiral  L   w_dr   z_dr  L  tau_R
           2.00   -0.0486 T2    6.4 s  3   1.98  0.230  1  0.102
           3.00   -0.0675 T2    7.3 s  3   2.03  0.215  1  0.102
           4.00   -0.0863 T2    8.4 s  2   2.08  0.200  1  0.102
           5.00   -0.1052 T2    9.8 s  2   2.12  0.187  1  0.101
           6.00   -0.1240 T2   11.5 s  2   2.16  0.174  1  0.101
           8.00   -0.1617 T2   16.7 s  2   2.25  0.151  1  0.100
           8.80   -0.1769 T2   20.0 s  1   2.28  0.143  1  0.100
  dihedral for level 1 (T2 >= 20 s): 8.80 deg; for level 2: 3.66 deg — and the dutch roll is no worse than level 1 through the sweep
  at 8.80 deg the worst spiral level over all fits and points is 2
  the alternative is the autopilot: a bank-angle loop holds a T_double 6 s spiral without
  effort, which is what every unmanned mapper does; the choice is `loft`'s (dihedral costs
  2.4% of roll-plane span efficiency, negligible) and `fcs`'s
  R-DYN-5: EITHER pd.DIHEDRAL >= 8.8 deg (spiral T2 >= 20 s open loop) OR `fcs`
  demonstrates a bank hold with the spiral above; acceptance: no bank divergence in 60 s hands-off.

==============================================================================
4. PUSHER EFFECTS — the slipstream at the tail (A-39), and the thrust line
==============================================================================
  layer 1 sets eta_t 0.90 as 'out of the prop wash'. Actuator-disc far wake of the 32 in prop, tail plane
  180 mm above the thrust line (pd.Z_TAIL - Z_THRUST), 1.634 m span; fins at +/-0.817 m:
  case                              T N      a R_wake mm  q_w/q  f_span  eta_on  fins
  rail exit, full power           108.3  0.281       368  2.442   39.3%   1.410   out
  design cruise, trim thrust       40.5  0.104       388  1.460   42.1%   1.074   out
  the h-tail IS in the slipstream (upper bound, no mixing): the tail derivatives are power-DEPENDENT.
    rail exit, full power        elevator trim -5.74 -> -3.26 deg (+2.47); x_np +11.06% MAC; w_sp 3.45 -> 4.27 rad/s, zeta 0.789 -> 0.764
    design cruise, trim thrust   elevator trim -3.77 -> -2.64 deg (+1.13); x_np +3.78% MAC; w_sp 3.44 -> 3.75 rad/s, zeta 0.710 -> 0.696
  the modes of section 3 are on the power-OFF tail (the conservative case for stability and elevator
  authority); a power cut at rail exit drops the tail q by 36% at once — the trim step above is what `fcs` sees.
  For scale, a tractor at climb power at 1.2 Vs would see eta_t ~ 1.40 (ASSUMED band 1.3-1.5) over the
  whole tail: C_m_de -0.7404 -> -1.1518;  C_m_q -8.905 -> -13.852
  fins: outside the slipstream tube at both points, so C_n_beta and the yaw-damper gain are one number at every power setting.

  thrust line vs CG, full set: cooled gimbal, Starlink, masts, do:
    thrust line z +0.020 m, CG z +0.064 m -> thrust 23 mm BELOW the CG: power pitches the nose UP
    cruise thrust  T   40.5 N -> dC_m +0.00180 -> elevator +0.14 deg to hold trim
    full power     T   99.1 N -> dC_m +0.00441 -> elevator +0.34 deg to hold trim
    full-power cut at cruise: dC_m +0.00441 -> pitch acceleration +2.2 deg/s^2 (I_yy 59.88)
    prop normal force at alpha, disc 1.32 m AFT of the CG: dC_m_alpha -0.0224 = x_np +0.47% MAC, STABILISING (a tractor's is the reverse)

  thrust line vs CG, salvage gimbal, no Starlink, masts removed:
    thrust line z +0.020 m, CG z +0.072 m -> thrust 29 mm BELOW the CG: power pitches the nose UP
    cruise thrust  T   37.0 N -> dC_m +0.00207 -> elevator +0.17 deg to hold trim
    full power     T   99.1 N -> dC_m +0.00555 -> elevator +0.45 deg to hold trim
    full-power cut at cruise: dC_m +0.00555 -> pitch acceleration +3.1 deg/s^2 (I_yy 53.15)
    prop normal force at alpha, disc 1.24 m AFT of the CG: dC_m_alpha -0.0211 = x_np +0.44% MAC, STABILISING (a tractor's is the reverse)

  gyroscopics at cruise: prop 7.50 + bell 2.65 = 10.15 g m^2 at 2114 rpm -> H 2.246 N m s
    a pitch rate of 1 rad/s yaws with 2.25 Nm = 0.36 deg of sideslip to balance; at the turbulence pitch rate of section 5 it is 0.018 deg — negligible
  R-DYN-4: power-off -> full-power trim change shall stay below 2 deg of elevator on every fit, measured
  in a power-on/off trim test at rail-exit speed; predicted: thrust line 0.47 deg worst fit + slipstream 2.47 deg (upper bound, full fit) = 2.95 deg -> OUTSIDE the 2 deg budget.

==============================================================================
5. WHAT THE GIMBAL NEEDS FROM THE AIRFRAME — Dryden turbulence at cruise
==============================================================================
  MIL-F-8785C Dryden, medium/high altitude: L 533 m isotropic; intensity 'moderate' sigma 1.54 m/s (0.1 x 15.4 m/s, ASSUMED at 3,700 m)
  open loop (no autopilot), rigid airframe, gust penetration lag neglected, 3000 log-spaced
  frequencies 0.001..1000 rad/s through the section-3 state matrices

  intensity                  sigma   q_rms   p_rms   r_rms n_z rms p from beta p from p_g
  light (15 kt)               0.77    1.40    1.30    1.60   0.246        0.32       1.26   deg/s, g
  MODERATE (30 kt)            1.54    2.80    2.59    3.21   0.491        0.63       2.51   deg/s, g
  severe (45 kt)              2.31    4.20    3.89    4.81   0.737        0.95       3.77   deg/s, g
  the rolling gust p_g alone (a perfect follower) would be 2.93 deg/s: the wing's C_l_p -0.686 on a 6.67 m span at 0.97 m k_x makes the airframe follow it
  at 1.2 Vs (rail exit, sea level, same sigma): q_rms 4.32, p_rms 2.54 deg/s

  GIMBAL: 2-axis pan/tilt turret, the 262 mm N6 ball layer 1 adopts; sensor from isr: MWIR_PITCH, MWIR_F_N6 (the N6 zoom), F7E_GSD_ID
  stabilisation modelled as a type-2 (PI rate)
  loop with closed poles at f_c 20 Hz, zeta 0.7 (ASSUMED class), the base rate entering 1:1 —
  i.e. NO credit for bearing/cable isolation; a first-order integrator loop is shown for the band
  the airframe's own attitude in this turbulence: pitch 4.82 deg RMS, roll 5.17 deg RMS (a strapped-down camera)
  pixels at 3,200 m: MWIR 15 um / 175 mm -> IFOV 86 urad, GSD 27 cm/px at the long end; EO ID 7.5 cm/px -> IFOV 23.4 urad
  integration MWIR 5 ms, EO 1 ms (ASSUMED); jitter budget 0.33 px

  TILT axis (rejects pitch): base q_rms 2.80 deg/s
    residual at 20 Hz: rate 70 urad/s, angle 3.8 urad (type-2); a first-order loop would leave 389 urad
    rejection the loop delivers: 87 dB on the attitude, 57 dB on the rate
    -> ground jitter 1.21 cm, blur MWIR 0.11 cm, EO 0.02 cm
    jitter is 0.16 EO px / 0.044 MWIR px
    required crossover for 0.33 px: EO ID 13.9 Hz, MWIR 7.20 Hz
      f_c     5 Hz: residual angle    58.5 urad =  18.73 cm =  2.50 EO px; rate    535 urad/s   (first-order loop:   1556 urad)
      f_c    10 Hz: residual angle    15.0 urad =   4.79 cm =  0.64 EO px; rate    195 urad/s   (first-order loop:    778 urad)
      f_c    20 Hz: residual angle     3.8 urad =   1.21 cm =  0.16 EO px; rate     70 urad/s   (first-order loop:    389 urad)
      f_c    50 Hz: residual angle     0.6 urad =   0.19 cm =  0.03 EO px; rate     18 urad/s   (first-order loop:    156 urad)

  ROLL — the axis a 2-axis pan/tilt turret does NOT have. Base p_rms 2.59 deg/s.
  Looking at depression d below the horizon, roll moves the LOS cross-track at p sin d and the
  pan axis can cancel it only at psi_dot = p tan d + r, which diverges at nadir:
     depression  pan rate rms  pan rate 3-sigma  vs class
           30 deg          4.70             14.11        ok   deg/s (60 deg/s class)
           45 deg          5.80             17.40        ok   deg/s (60 deg/s class)
           60 deg          7.70             23.09        ok   deg/s (60 deg/s class)
           75 deg         12.88             38.64        ok   deg/s (60 deg/s class)
           85 deg         32.83             98.50   EXCEEDS   deg/s (60 deg/s class)
           89 deg        151.70            455.10   EXCEEDS   deg/s (60 deg/s class)
    at NADIR (90 deg) the pan axis is the LOS: roll is uncorrectable by a 2-axis turret and the
    full base rate goes to blur: MWIR 72.4 cm (2.63 px), EO 14.5 cm (1.93 px of the ID GSD)
    -> the EO ID channel at nadir is smeared by MORE than a pixel in moderate turbulence
    IF a roll stage existed (3-axis): at 20 Hz the residual would be 14.2 urad (0.60 EO px); the crossover for 0.33 px is 27.1 Hz (type-2)

  R-DYN-GIM-1: the turret shall be a 3-axis (roll-stabilised) unit, OR nadir mapping shall be flown
  at <= 75 deg depression with the pan axis rated for 39 deg/s, OR `fcs` shall hold
  p_rms below 0.45 deg/s closed-loop in moderate turbulence (the EO blur budget) — `isr` picks.
  R-DYN-GIM-2: the turret's stabilisation loop shall reject a 2.8 deg/s RMS base rate (Dryden,
  sigma 1.54 m/s, through THIS airframe's short period at 3.44 rad/s) to <= 7.8 urad RMS on the tilt axis:
  acceptance on a rate table driven with the section-3 pitch-rate PSD; on a type-2 loop with the base
  rate entering 1:1 that is a 14 Hz crossover (81 dB of attitude rejection); MWIR needs 7.2 Hz.

==============================================================================
6. ACTUATION — hinge moments, servos, mass and power
==============================================================================
  thin-airfoil plain flap (Glauert), 20000 stations; viscous band 0.60-0.80 of theory
  surface                     E   tau   cl_d   C_h_a   C_h_d   per rad
  aileron (per side)       0.25 0.609  3.826 -0.5653 -0.9436
  elevator (one surface)   0.35 0.707  4.440 -0.6869 -0.9884
  rudder (per fin)         0.35 0.707  4.440 -0.6869 -0.9884
  (layer 2 uses tau_a 0.45, tau_e 0.55, tau_r 0.5: thin airfoil gives 0.61 / 0.71 / 0.71 — layer 2's are the viscous values)
  local alpha: wing at CLmax 16.2 deg; tail trim at V_D 4.3 + gust 18.2 -> 15.4 deg (capped at cl_max 1.0); fin gust at V_Cmax 40.3 -> capped 28.6 deg

  surface                   S m^2  c_f m d_max  HM@V_D HM@V_Cmax  DESIGN  d only  Nm
  aileron (per side)       0.1733 0.1368    20   4.132     3.347   4.132   2.784  (V_D)
  elevator (one surface)   0.2077 0.1271    25   5.756     4.662   5.756   4.034  (V_D)
  rudder (per fin)         0.1010 0.1486    25   3.452     3.336   3.452   2.294  (V_D)
  V^2 check: the aileron at V_D/2 gives 0.2500 of the V_D value (0.25 by construction)
  structural: the hinge itself carries SF_HINGE 4.45 (layer 2): aileron hinge ultimate 18.39 Nm — `lam`

  SURFACE RATES from the modes at 1.2 Vs SL (full throw in tau_R, T_sp/4, T_dr/4):
    aileron (per side)          214 deg/s (0.093 s to full throw) = 0.280 s/60 deg
    elevator (one surface)       34 deg/s (0.742 s to full throw) = 1.781 s/60 deg
    rudder (per fin)             29 deg/s (0.856 s to full throw) = 2.054 s/60 deg

  SERVO SELECTION: linkage 1.0:1, torque factor 1.5, class table (ASSUMED figures):
  surface                  T_req Nm   rate   servo class                        kg    Nm  s/60  Wpk  n
  aileron (per side)          6.198    214   UAV industrial, 150 g          0.150  9.00  0.20   30  2
  elevator (one surface)      8.634     34   UAV industrial, 150 g          0.150  9.00  0.20   30  1
  rudder (per fin)            5.178     29   UAV industrial, 150 g          0.150  9.00  0.20   30  2
  servos 0.750 kg + linkages 5 x 20 g = 0.100 kg -> ACTUATION 0.850 kg
  layer 1 row 'servos + linkages' 0.85 kg -> delta -0.000 kg (lighter); `mass` composes it

  ACTUATION POWER (for `sys`): autopilot bandwidth 2.0 Hz (ASSUMED, `fcs`), moderate turbulence, servo eta 0.35
  surface                   d_rms ddot_rms  HM_rms  P_mech P_el each
  aileron (per side)         1.39      6.2  0.0928   0.010      0.63   deg, deg/s, Nm, W
  elevator (one surface)     5.18      4.4  0.4010   0.031      0.69   deg, deg/s, Nm, W
  rudder (per fin)           8.61      7.3  0.3789   0.048      0.74   deg, deg/s, Nm, W
  average 3.4 W (idle alone 3.0 W; layer 1's hotel row carries 'servo quiescent + BMS + telemetry' at 5 W)
  peak 150 W with every servo at its peak draw at once — the BEC sizing case at 8 V = 18.8 A
  R-DYN-SERVO-T: the class table's published floor is -20 C against a -40 C envelope;
  acceptance: each selected servo holds >= 1.5 x its design hinge moment and reaches 60 deg in <= 1.5 x
  its class figure (aileron 0.30 s) at -40 C after a 2 h soak, or the wing servos get the heater film (`env`).
  R-DYN-HM-1: the aileron hinge moment shall be measured on the built wing at V_D (bench, loaded
  span) and fall inside 60%-100% of 4.13 Nm.

  selfcheck: 294 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * Wing mass spanwise proportional to chord, uniform chordwise; booms at Z_WING; fins centred on Z_TAIL; pod a thin shell; pack the two-layer block; servo and mast y-stations
      the inertia distribution — a swing test (R-DYN-1) replaces it.
  * K_WB_CMQ 1.1, SIDEWASH_FIN 1.0, ENDPLATE_FIN 1.35 (band only), K2K1 0.9, POD_VOL_FILL 0.65, K_ADVERSE_YAW -0.2
      handbook factors on the derivatives; a lattice or a tunnel (R-DYN-2) moves them.
  * CX_U_POWER -3 (constant-power prop), TAU_E 0.55, TAU_R 0.5, CLMAX_TAIL 1.0
      the speed derivative model and the flap effectivenesses layer 2 uses inline.
  * Z_THRUST 0.02 m, CN_ALPHA_PROP 0.1, MOTOR_BELL_R 0.053 m, bell fraction 0.6, tractor eta_t 1.4
      pusher and gyroscopic figures; `install` and `prop` own the motor and disc.
  * SIGMA_TURB_MODERATE 1.54 m/s at 3,700 m, L 533 m, open-loop airframe, no gust penetration lag
      the MIL-F-8785C Dryden case adopted as the design turbulence; `fcs` closes the loop.
  * GIMBAL_F_C_CLASS 20 Hz, pan rate 60 deg/s, MWIR 15 um / 175 mm, EO ID 7.5 cm/px, t_int 5/1 ms, 0.33 px budget
      the gimbal loop and the sensor placeholders; `isr` owns the sensor, the turret vendor the loop.
  * LINKAGE_RATIO 1.0, SF_ACTUATOR 1.5, ETA_SERVO 0.35, servo class table, linkage 20 g each, autopilot bandwidth 2 Hz, servo bus 8 V
      actuation sizing constants; no servo bench-tested, none rated to -40 C (R-DYN-SERVO-T).
  * Viscous hinge-moment band 0.60-0.80 of thin-airfoil theory
      Abbott & von Doenhoff ch. 8; theory is the sizing case.
  * Slipstream at the tail: actuator-disc far wake, no mixing or swirl loss, tube undeflected by the wing, power-on eta_t = ETA_TAIL x (1 + f ((1+2a)^2 - 1))
      an UPPER bound on A-39; a power-on/off trim test (R-DYN-4) measures it.
  * Convergence tolerances: tail row 25 mm, servos 10% of pd.SERVO_MASS, CG shift 0.5% MAC
      decisions on what counts as agreement with layer 1's snapshots.

==============================================================================
RE-BASELINE 2 CONVERGENCE — this file's figures vs the snapshots layer 1 now carries
==============================================================================
  figure                                       dyn        pd     delta      tol  verdict
  tail-row centroid x (m)                    3.392     3.393    -0.001    0.025  CONVERGED
    as TAIL_ROW_ARM_FRAC of L_TAIL           0.933     0.934    -0.001
  servos + linkages (kg)                     0.850     0.850    -0.000    0.085  CONVERGED
  element CG - row CG, full fit (%MAC)      24.76%    24.33%    +0.43%     0.5%  CONVERGED
  the tail row's 5.525 kg is layer 1's 5.525 kg (+8.9e-16 kg); its centroid difference moves the CG -0.014% MAC

  AFT STATIC MARGIN, most-aft fit, x_np 42.65% MAC (layer 1), gate 5%, layer 1's design target 7%:
    on layer 1's row CG                                  7.07%  -> MET (+2.07% on the gate)
    on this file's element CG (layer 1's servo row)      6.61%  -> MET (+1.61% on the gate)
    ... with this file's servos + linkages in place      6.61%  -> MET (+1.61% on the gate)
    full set: cooled gimbal, Starlink, masts, dome     CG 24.33% -> 24.76%
    salvage EO gimbal, Starlink, masts, dome           CG 32.91% -> 33.36%
    full set, masts removed (workshop swap)            CG 23.13% -> 23.57%
    salvage gimbal, masts removed                      CG 31.87% -> 32.33%
    full set, no Starlink (LOS-only sortie)            CG 27.61% -> 28.05%
    salvage gimbal, no Starlink, masts removed         CG 35.57% -> 36.04%
  the element CG differs from the row CG because the servos sit at their surfaces (layer 1 lumps
  them halfway to the tail) and the wing strips carry the chord-weighted 42% line, not the MAC's.

==============================================================================
UPSTREAM FINDING
==============================================================================
  1. fischer26e_pd.py ETA_TAIL = 0.90 'OUT of the prop wash' (v1 cross-audit A-39): on layer 1's own
     Z_TAIL the h-tail is 180 mm above the thrust line inside a 368 mm full-power wake; power-on eta_t up to 1.41
     at rail exit (upper bound). The power-off value stands for stability; the trim step is R-DYN-4's.
  No layer-1 file was edited; `mass` composes these rows.

==============================================================================
REQUIREMENTS ISSUED BY THIS MODULE
==============================================================================
  R-DYN-1      swing test: I_yy, I_zz within 10%, I_xx within 15% of section 1 (full fit 57.40/59.88/115.67 kg m^2).
  R-DYN-2      C_n_beta 0.0709 and C_l_beta -0.0486 identified in flight or tunnel to 25%; fin end-plating alone is a +25% band on C_n_beta.
  R-DYN-3      yaw damper in `fcs`: closed-loop dutch-roll zeta >= 0.08 at every fit/point (open loop 0.230 at cruise).
  R-DYN-4      power-on/off trim test at rail-exit speed: the trim change < 2 deg of elevator on every fit (predicted 2.95 deg incl. the slipstream upper bound, eta_t on 1.41); measures A-39.
  R-DYN-GIM-1  3-axis turret, OR mapping at <= 75 deg depression with a pan axis rated 39 deg/s, OR closed-loop p_rms <= 0.45 deg/s (`isr`/`fcs`).
  R-DYN-GIM-2  tilt loop rejects 2.8 deg/s RMS (section-5 PSD) to <= 7.8 urad RMS: a 14 Hz type-2 crossover with the base rate entering 1:1 (MWIR 7.2 Hz), on a rate table.
  R-DYN-SERVO-T servos hold 1.5 x design hinge moment and 60 deg in <= 1.5 x class time (aileron 0.30 s) at -40 C after a 2 h soak (class floor -20 C).
  R-DYN-HM-1   aileron hinge moment measured on the built wing at V_D: 60%-100% of 4.13 Nm.

```
