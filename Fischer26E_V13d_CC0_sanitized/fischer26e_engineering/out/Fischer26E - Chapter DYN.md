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

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-flight-dynamics.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-DYN

*Summary:* Mass moments of inertia for every payload fit, the longitudinal and lateral-directional derivatives and modes graded against MIL-F-8785C, the pusher's power coupling, the RMS airframe rates a belly gimbal must reject in Dryden turbulence with the line-of-sight jitter and ground smear that follow, and the hinge moments, servos, actuation mass and power for `sys`. Computed by `fischer26e_dyn.py`; this page is generated from it.

> **KEY TAKEAWAY:** On the re-baselined 65.08 kg aircraft (wing root at 1.27 m, 6.86 m span) the plant `fcs` flies is **63.69 / 62.49 / 124.46 kg m²** (I_xx / I_yy / I_zz, full fit). The short period is 3.47 rad/s, ζ 0.72; its CAP 1.89 is inside the MIL-F-8785C Level 1 band on every fit and point. The dutch roll is no worse than Level 1 anywhere (2.00 rad/s, ζ 0.24 at cruise). The **spiral** is Level 3: T_double **6.3 s** against 20 s, because 2° of dihedral gives only C_l_β -0.0482 against C_n_β +0.0712; 8.9° of dihedral would buy Level 1, or `fcs` holds bank (R-DYN-5). Re-baseline convergence: the distributed tail row sits at 0.936 L_tail against layer 1's 0.93 (+4 mm, converged); the servos select at **0.900 kg** against the 0.90 kg snapshot (+0.000 kg, converged), and with them in place the most-aft fit's static margin is **6.9%** against the 5% gate (met; 7.0% on layer 1's servo row). The h-tail sits 180 mm above the thrust line inside the pusher's wake (A-39): power-on η_t up to 1.41 at rail exit, and the power-off→on trim step is 2.74° against R-DYN-4's 2° (outside on the upper bound — a trim test decides). In moderate turbulence the airframe rolls at 2.55 °/s RMS; a 2-axis turret cannot hold the EO ID pixel at nadir (1.9 px smear, R-DYN-GIM-1). Actuation power for `sys`: 3.7 W average / 160 W peak.

### 1. Inertia roll-up

Direct summation over `pd.mass_items()` with own-inertias for the wing (200 chord-proportional strips), the booms (layer 2's tube), the tail plates, the pod shell, the two-layer pack block, the harness rod, the gimbal sphere and the Starlink plate; everything else a point at its layer-1 station. Body axes, x forward, z down, about each fit's CG.

| Fit | kg | CG (L1) | I_xx | I_yy | I_zz | I_xz |
|---|---:|---:|---:|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 65.08 | 25.2% | 63.69 | 62.49 | 124.46 | +3.90 |
| salvage EO gimbal, Starlink, masts, dome | 62.30 | 32.9% | 63.57 | 58.00 | 120.07 | +3.25 |
| full set, masts removed (workshop swap) | 63.58 | 24.5% | 60.83 | 62.35 | 121.47 | +3.89 |
| salvage gimbal, masts removed | 60.80 | 32.4% | 60.71 | 57.89 | 117.11 | +3.24 |
| full set, no Starlink (LOS-only sortie) | 63.82 | 28.2% | 63.68 | 61.03 | 123.00 | +4.01 |
| salvage gimbal, no Starlink, masts removed | 59.54 | 35.7% | 60.70 | 56.29 | 115.51 | +3.33 |

Point-mass placement guesses are 17% of I_yy and 9% of I_xx; a swing test (R-DYN-1) with 10 % / 15 % acceptance replaces the roll-up.

### 2. Derivatives at the design cruise

Lift slopes, downwash and tail volume are layer 1's, so C_m_α = a_w (cg − x_np) is layer 2's static margin by construction. Rate and acceleration terms by Nelson's tail forms; the lateral set by strip theory on the planform (I2 = 0.0712), a potential-flow crossflow integral for the high-wing dihedral effect (-0.0051, DATCOM's closed form -0.0056), Munk's slender-body term for the pod, and layer 2's C_l_p, C_l_δa and C_n_δr.

| Longitudinal | per rad |
|---|---:|
| C_L_α | +5.0952 |
| C_m_α | -0.8423 |
| C_L_q | +2.6849 |
| C_m_q | -8.8544 |
| C_m_α̇ | -2.4514 |
| C_m_δe | -0.7383 |

| Lateral-directional | per rad |
|---|---:|
| C_y_β | -0.2689 |
| C_l_β | -0.0482 |
| C_n_β | +0.0712 |
| C_l_p | -0.6863 |
| C_n_r | -0.0595 |
| C_l_r | +0.2309 |
| C_n_p | -0.1105 |
| C_l_δa | +0.2688 |
| C_n_δr | +0.0361 |
| C_n_δa | -0.0429 |

The h-tail is 180 mm above the thrust line inside a 367 mm full-power wake (38% of its span): power-on η_t up to 1.41 at rail exit, an elevator trim step of +2.29° (upper bound); the modes are on the power-off tail. The thrust line sits 23 mm from the CG: full power costs 0.33° of elevator, and the disc 1.34 m aft of the CG is worth +0.44% MAC of stabilising normal force.

### 3. Modes and handling grade (MIL-F-8785C Class I, cat B cruise / cat C launch)

| Fit | Flight point | ω_sp / ζ_sp | CAP (L) | ζ_ph (L) | ω_dr / ζ_dr (L) | τ_R s (L) | spiral T₂ s (L) |
|---|---|---|---|---|---|---|---|
| full set: cooled gimbal, Starl | design cruise, 3,700 m | 3.47 / 0.72 | 1.89 (1) | 0.016 (2) | 2.00 / 0.24 (1) | 0.102 (1) | 6.3 (3) |
| full set: cooled gimbal, Starl | 1.2 Vs at the design altit | 3.22 / 0.72 | 1.91 (1) | 0.006 (2) | 1.92 / 0.27 (1) | 0.111 (1) | 5.1 (3) |
| full set: cooled gimbal, Starl | 1.2 Vs at sea level (rail  | 3.49 / 0.79 | 2.24 (1) | 0.011 (2) | 1.95 / 0.32 (1) | 0.093 (1) | 4.3 (3) |
| full set, masts removed (works | design cruise, 3,700 m | 3.53 / 0.72 | 1.91 (1) | 0.016 (2) | 2.01 / 0.24 (1) | 0.097 (1) | 6.5 (3) |
| full set, masts removed (works | 1.2 Vs at the design altit | 3.28 / 0.72 | 1.93 (1) | 0.006 (2) | 1.93 / 0.26 (1) | 0.106 (1) | 5.2 (3) |
| full set, masts removed (works | 1.2 Vs at sea level (rail  | 3.55 / 0.79 | 2.26 (1) | 0.010 (2) | 1.96 / 0.32 (1) | 0.088 (1) | 4.4 (3) |
| salvage gimbal, no Starlink, m | design cruise, 3,700 m | 2.92 / 0.91 | 1.23 (1) | 0.052 (1) | 2.01 / 0.23 (1) | 0.097 (1) | 6.9 (3) |
| salvage gimbal, no Starlink, m | 1.2 Vs at the design altit | 2.72 / 0.90 | 1.25 (1) | 0.045 (1) | 1.92 / 0.26 (1) | 0.106 (1) | 5.5 (3) |
| salvage gimbal, no Starlink, m | 1.2 Vs at sea level (rail  | 3.05 / 0.96 | 1.56 (1) | 0.081 (1) | 1.95 / 0.31 (1) | 0.088 (1) | 4.7 (3) |

Eigenvalues are checked against the closed forms: short period 3.47 rad/s / ζ 0.71 (exact 3.47 / 0.72); Lanchester phugoid 0.692 rad/s (exact 0.547). The dihedral sweep gives spiral Level 1 at 8.9° and Level 2 at 3.7°.

### Re-baseline 2 convergence

| Figure | dyn | layer 1 snapshot | Δ | verdict |
|---|---:|---:|---:|---|
| tail-row centroid, m | 3.425 | 3.421 | +0.004 | converged |
| tail-row arm, × L_tail | 0.936 | 0.934 | +0.002 | |
| servos + linkages, kg | 0.900 | 0.900 | +0.000 | converged |
| aft SM, most-aft fit | 6.92% (dyn servos) | 7.07% (row CG) | -0.14% | gate 5%: met |

### 4. What the gimbal needs

Dryden (MIL-F-8785C, L 533 m), σ 1.54 m/s, open loop through the section-3 matrices: q_rms **2.45 °/s**, p_rms **2.55 °/s**, r_rms 3.18 °/s; the airframe's own attitude is 4.20° pitch / 5.14° roll RMS. On the tilt axis a type-2 loop at 20 Hz leaves 3.6 µrad (1.2 cm at 3,200 m, 0.15 EO px); the 0.33 px budget needs **13.6 Hz** for the EO ID channel and 7.0 Hz for the 27 cm MWIR pixel (R-DYN-GIM-2). Roll is the axis a 2-axis turret does not have: the pan rate to hold the line of sight is p tan δ + r.

| Depression | pan rate RMS °/s | 3σ °/s |
|---|---:|---:|
| 45° | 5.7 | 17.2 |
| 60° | 7.6 | 22.8 |
| 75° | 12.7 | 38.1 |
| 85° | 32.3 | 96.9 |

At nadir the pan axis is the line of sight, roll is uncorrectable, and the base roll rate smears the EO ID pixel by **1.90 px** (14.2 cm) and the MWIR pixel by 2.59 px — R-DYN-GIM-1, `isr` picks.

### 5. Actuation

Thin-airfoil plain-flap hinge moments (Glauert), sizing on theory with a 60%–80% viscous band; V_D with full deflection and the surface's local α (capped at its stall) governs every surface.

| Surface | design HM Nm | servo torque Nm (×1.5) | rate °/s | class | g × n |
|---|---:|---:|---:|---|---|
| aileron (per side) | 4.49 | 6.73 | 215 | UAV industrial, 150 g | 150 × 2 |
| elevator (one surface) | 6.25 | 9.38 | 34 | UAV industrial, 200 g | 200 × 1 |
| rudder (per fin) | 3.75 | 5.62 | 29 | UAV industrial, 150 g | 150 × 2 |

Actuation **0.900 kg** (0.800 servos + 0.100 linkages) against layer 1's `servos + linkages` row of 0.90 kg: **+0.000 kg**. Power for `sys`: 3.7 W average in moderate turbulence, 160 W peak (20.0 A at 8 V). No servo in the class table is rated below -20 °C against a -40 °C envelope (R-DYN-SERVO-T).

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3 `dyn`: INERTIA, FLIGHT DYNAMICS, HANDLING, ACTUATION
==============================================================================

1. INERTIA ROLL-UP  (body axes, x forward, z down, about the CG of each fit)
  from pd.mass_items(): 224 elements (200 wing strips, 2 booms, 3 tail plates, pod shell, pack block, harness rod, sphere, plate, points)
  pack block 339 x 184 x 153 mm (layer 1's two-layer closure); booms 0.657 kg each, 1.99 m (layer 2)
  paired items given a y here: mast gimbals +/-1.543 m (layer 1's station), aileron servos +/-2.777 m, rudder servos +/-0.840 m (ASSUMED)

  fit                                                kg   CG L1 CG elem    I_xx    I_yy    I_zz    I_xz  kg m^2
  full set: cooled gimbal, Starlink, masts, dom   65.08  25.19%  25.24%  63.690  62.488 124.458   3.903
  salvage EO gimbal, Starlink, masts, dome        62.30  32.95%  33.00%  63.572  58.001 120.070   3.247
  full set, masts removed (workshop swap)         63.58  24.49%  24.54%  60.828  62.349 121.470   3.892
  salvage gimbal, masts removed                   60.80  32.40%  32.46%  60.710  57.892 117.113   3.235
  full set, no Starlink (LOS-only sortie)         63.82  28.15%  28.20%  63.675  61.033 123.004   4.006
  salvage gimbal, no Starlink, masts removed      59.54  35.73%  35.79%  60.697  56.295 115.514   3.330
  CG L1 = layer 1's row CG (the envelope every derivative below is evaluated at); CG elem = the
  CG of the distributed elements, +0.05% MAC from it on the full fit — see UPSTREAM FINDING

  full fit: radii of gyration  k_x 0.989 m (0.144 b)   k_y 0.980 m (0.36 L_pod)   k_z 1.383 m
  I_xx + I_yy - I_zz = +1.719 kg m^2 (must be >= 0: it is MET)
  I_xy +2.37e-16, I_yz +2.38e-16 (symmetry, must be ~0)
  I_xz +3.903 kg m^2 = +0.044 of sqrt(I_xx I_zz): the pack sits 85 mm below and 883 mm ahead of the CG, the tail 135 mm above and 2.11 m aft

  WHERE EACH INERTIA COMES FROM (full fit): own-inertia of the distributed items,
  parallel-axis terms of distributed items at layer-1 stations, and parallel-axis
  terms of POINT masses at layer-1 stations that are a placement guess
    Ixx: own   1.3%   distributed-at-station  89.4%   point-mass placement   9.3%
    Iyy: own   9.8%   distributed-at-station  72.7%   point-mass placement  17.5%
    Izz: own   5.3%   distributed-at-station  81.2%   point-mass placement  13.5%

  item                                            I_xx    I_yy    I_zz   share of I_yy
    battery pack, as built                         0.204  13.669  13.561    21.9%
    h-tail plate                                   0.576  11.134  11.627    17.8%
    fin plate                                      1.690  11.084  12.513    17.7%
    gimbal (cooled-MWIR zoom, or salvage fit)      0.163   6.155   6.019     9.8%
    recovery system (canopy, bag, airbag)          0.002   3.795   3.793     6.1%
    motor + ESC + propeller + mount                0.004   3.615   3.611     5.8%
    fuselage pod                                   0.112   3.350   3.329     5.4%
    boom                                           0.931   2.232   3.152     3.6%
  R-DYN-1: the inertias shall be measured by a bifilar/compound-pendulum swing test on
  the built airframe in the full fit; acceptance: I_yy and I_zz within 10% and I_xx within
  15% of the values above, else the derivatives in section 2 are re-run on the measured set.

==============================================================================
2. STABILITY DERIVATIVES  (per rad; handbook forms named in the docstrings)
==============================================================================
  at the design cruise: V 20.05 m/s TAS, rho 0.845, q 170.0 Pa, CL 0.799, CD 0.0529, full fit CG 25.19% MAC, x_np 42.80% (layer 1)
  a_w 4.784, a_t 3.731, a_v 2.004 (plain AR 1.6; end-plated x1.35 -> 2.488, band only), deps/da 0.305, eta_t 0.90 (layer 1, power-off; the power-on band is section 4)
  tail arm from the CG 2.113 m = 3.00 MAC; Vh about the CG 0.400 (layer 1's 0.400 is about the wing c/4)

  LONGITUDINAL                    cruise      1.2Vs alt   1.2Vs SL
    C_L_alpha                                       5.0952      5.0952     5.0952
    C_m_alpha  (= a_w (cg - x_np), layer 2's SM)   -0.8423     -0.8423    -0.8423
    C_D_alpha                                       0.3425      0.4019     0.4019
    C_L_q     (tail, Nelson 3.3)                    2.6849      2.6849     2.6849
    C_m_q     (tail x 1.1 wing-body, Nelson)       -8.8544     -8.8544    -8.8544
    C_L_alphadot (downwash lag, Nelson)             0.8177      0.8177     0.8177
    C_m_alphadot (downwash lag, Nelson)            -2.4514     -2.4514    -2.4514
    C_X_u     (-3 C_D, constant-power prop)        -0.1587     -0.1902    -0.1886
    C_Z_u     (-2 C_L, M = 0)                      -1.5976     -1.8750    -1.8750
    C_m_de    (tau_e 0.55)                         -0.7383     -0.7383    -0.7383
    C_L_de                                          0.2463      0.2463     0.2463

  LATERAL-DIRECTIONAL             cruise      1.2Vs alt   1.2Vs SL
    C_y_beta  (fins + pod + dihedral)              -0.2689     -0.2689    -0.2689
    C_l_beta  (dihedral + high wing + fins)        -0.0482     -0.0482    -0.0482
    C_n_beta  (fins - Munk pod/booms + wing)        0.0712      0.0731     0.0731
    C_l_p     (layer 2 wing + fins + tailplane)    -0.6863     -0.6863    -0.6863
    C_n_p     (strip -2 I2 CL + fins)              -0.1105     -0.1303    -0.1303
    C_l_r     (strip 4 I2 CL + fins)                0.2309      0.2704     0.2704
    C_n_r     (strip -4 I2 CD + fins)              -0.0595     -0.0625    -0.0624
    C_y_p                                          -0.0107     -0.0107    -0.0107
    C_y_r                                           0.1442      0.1442     0.1442
    C_l_da    (layer 2)                             0.2688      0.2688     0.2688
    C_n_da    (K -0.2 C_L C_l_da)                  -0.0429     -0.0504    -0.0504
    C_n_dr    (layer 2)                             0.0361      0.0361     0.0361
    C_y_dr                                          0.1169      0.1169     0.1169
    C_l_dr                                          0.0027      0.0027     0.0027

  C_l_beta build-up (cruise): dihedral (strip, 2.0 deg) -0.0377; high wing, potential-flow crossflow -0.0051
    (DATCOM closed form for the same geometry -0.0056 — agrees to 9%); fins -0.0054 (their ac 157 mm above the CG)
    the high wing is worth 0.3 deg of dihedral on a 0.039 d/b pod — small, because the pod is slender
  C_n_beta build-up (cruise): fins +0.0721; pod + booms (Munk, k2-k1 0.9, fill 0.65) -0.0060; wing CL^2/(4 pi A) +0.0051
    layer 2's yaw_authority() C_n_beta 0.0706 carries a -0.0015 pod term; this file's pod term is 4.0x larger and C_n_beta is 1.01x layer 2's
  |C_l_beta / C_n_beta| 0.68
  strip-theory factor I2 = int y^2 c dy/(S b^2) = 0.0712: C_l_r/C_L 0.285 (handbook 0.25), C_n_p/C_L -0.142 (handbook -0.125), C_n_r/C_D -0.285
  C_l_p: wing -0.682 + fins -0.0002 + tailplane -0.0045
  R-DYN-2: C_n_beta and C_l_beta shall be identified in flight (doublets, 1.2 Vs and V_C) or in a
  tunnel; acceptance: within 25% of the values above, else `fcs` re-tunes the yaw damper on the
  measured set. The twin-fin end-plating alone moves C_n_beta by +24%.

==============================================================================
3. THE MODES AND THE HANDLING GRADE  (MIL-F-8785C Class I; the 26E is unmanned and
   the bands are an airframe-quality proxy for the autopilot `fcs` closes)
==============================================================================

  FIT: full set: cooled gimbal, Starlink, masts, dome  (65.08 kg, CG 25.19%, I_xx 63.69 I_yy 62.49 I_zz 124.46 I_xz +3.90)
  flight point                                   V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 3,700 m                     20.05  3.47 0.717  1.89 1  0.547  0.016 2  2.00 0.235 1  0.10 1    6.3 3
  1.2 Vs at the design altitude (loiter tur  18.51  3.22 0.718  1.91 1  0.589  0.006 2  1.92 0.265 1  0.11 1    5.1 3
  1.2 Vs at sea level (rail exit)            15.38  3.49 0.795  2.24 1  0.653  0.011 2  1.95 0.323 1  0.09 1    4.3 3

  FIT: full set, masts removed (workshop swap)  (63.58 kg, CG 24.49%, I_xx 60.83 I_yy 62.35 I_zz 121.47 I_xz +3.89)
  flight point                                   V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 3,700 m                     20.05  3.53 0.717  1.91 1  0.548  0.016 2  2.01 0.235 1  0.10 1    6.5 3
  1.2 Vs at the design altitude (loiter tur  18.51  3.28 0.717  1.93 1  0.590  0.006 2  1.93 0.265 1  0.11 1    5.2 3
  1.2 Vs at sea level (rail exit)            15.38  3.55 0.795  2.26 1  0.656  0.010 2  1.96 0.322 1  0.09 1    4.4 3

  FIT: salvage gimbal, no Starlink, masts removed  (59.54 kg, CG 35.73%, I_xx 60.70 I_yy 56.29 I_zz 115.51 I_xz +3.33)
  flight point                                   V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 3,700 m                     20.05  2.92 0.906  1.23 1  0.433  0.052 1  2.01 0.229 1  0.10 1    6.9 3
  1.2 Vs at the design altitude (loiter tur  18.51  2.72 0.903  1.25 1  0.465  0.045 1  1.92 0.256 1  0.11 1    5.5 3
  1.2 Vs at sea level (rail exit)            15.38  3.05 0.961  1.56 1  0.499  0.081 1  1.95 0.312 1  0.09 1    4.7 3

  DESIGN CRUISE, FULL FIT — the eigenvalues and the closed forms they must reproduce
    longitudinal: -2.4898-2.4186j, -2.4898+2.4186j, -0.0088-0.5465j, -0.0088+0.5465j
    short period  w_n 3.471 rad/s (2.60 s), zeta 0.717, T_half 0.28 s;  closed form w_n 3.466, zeta 0.713
    phugoid       w_n 0.5465 rad/s (11.5 s), zeta 0.016, T_half 79 s;  Lanchester w_n 0.6916, zeta 0.070
    n/alpha 6.38 g/rad -> CAP 1.889 1/(g s^2); MIL-F-8785C cat B level 1 band CAP 0.085..3.6, zeta 0.3..2.0 -> LEVEL 1
    phugoid zeta 0.016 against level 1 >= 0.04 -> LEVEL 2  (a low-drag electric aircraft with a constant-power prop: the phugoid is lightly damped, `fcs` holds it)
    lateral:      -9.83586, -0.4696-1.9404j, -0.4696+1.9404j, +0.10975
    dutch roll    w_n 1.996 rad/s (3.24 s), zeta 0.235, zeta.w_n 0.470;  closed form w_n 1.738, zeta 0.146
                  level 1 (cat B) needs zeta >= 0.08, zeta.w_n >= 0.15, w_n >= 0.4 -> LEVEL 1
    roll mode     tau_R 0.102 s (level 1 cat B <= 1.4 s) -> LEVEL 1
    spiral        divergent, T_double 6.3 s (level 1 cat B >= 20.0 s) -> LEVEL 3

  THE DUTCH ROLL across all 6 fits x 3 points: worst level 1; lowest zeta 0.229, lowest w_n 1.91 rad/s
  the fins carry 101% of C_n_beta and 75% of C_n_r; the dutch-roll damping is the fins'
  R-DYN-3: `fcs` shall carry a yaw damper; acceptance: closed-loop dutch-roll zeta >= 0.08 at every fit and flight point above, with the rudder authority of layer 2.

==============================================================================
3b. THE SPIRAL — the mode that fails, and what dihedral would buy it back
==============================================================================
  cruise, full fit: spiral root +0.1098 1/s -> T_double 6.3 s against MIL-F-8785C cat B
  level 1 >= 20 s, level 2 >= 8 s, level 3 >= 4 s -> LEVEL 3: FAILED level 1
  why: the approximate root is (L_b N_r - N_b L_r)/L_b, and with C_l_beta -0.0482 (2.0 deg dihedral on a
  0.039 d/b pod, fins 157 mm above the CG) against C_n_beta 0.0712 and C_l_r 0.231 at
  cruise CL 0.80, the weathercock wins: N_b L_r 0.01644 > L_b N_r 0.00287

   dihedral deg  C_l_beta      spiral  L   w_dr   z_dr  L  tau_R
           2.00   -0.0482 T2    6.3 s  3   2.00  0.235  1  0.102
           3.00   -0.0670 T2    7.2 s  3   2.04  0.220  1  0.101
           4.00   -0.0859 T2    8.3 s  2   2.09  0.205  1  0.101
           5.00   -0.1047 T2    9.6 s  2   2.13  0.192  1  0.101
           6.00   -0.1236 T2   11.3 s  2   2.17  0.180  1  0.101
           8.00   -0.1613 T2   16.3 s  2   2.26  0.157  1  0.100
           8.94   -0.1791 T2   20.0 s  1   2.30  0.147  1  0.100
  dihedral for level 1 (T2 >= 20 s): 8.94 deg; for level 2: 3.73 deg — and the dutch roll is no worse than level 1 through the sweep
  at 8.94 deg the worst spiral level over all fits and points is 2
  the alternative is the autopilot: a bank-angle loop holds a T_double 6 s spiral without
  effort, which is what every unmanned mapper does; the choice is `loft`'s (dihedral costs
  2.5% of roll-plane span efficiency, negligible) and `fcs`'s
  R-DYN-5: EITHER pd.DIHEDRAL >= 8.9 deg (spiral T2 >= 20 s open loop) OR `fcs`
  demonstrates a bank hold with the spiral above; acceptance: no bank divergence in 60 s hands-off.

==============================================================================
4. PUSHER EFFECTS — the slipstream at the tail (A-39), and the thrust line
==============================================================================
  layer 1 sets eta_t 0.90 as 'out of the prop wash'. Actuator-disc far wake of the 32 in prop, tail plane
  180 mm above the thrust line (pd.Z_TAIL - Z_THRUST), 1.679 m span; fins at +/-0.840 m:
  case                              T N      a R_wake mm  q_w/q  f_span  eta_on  fins
  rail exit, full power           112.4  0.290       367  2.496   38.1%   1.413   out
  design cruise, trim thrust       42.3  0.108       388  1.479   40.9%   1.076   out
  the h-tail IS in the slipstream (upper bound, no mixing): the tail derivatives are power-DEPENDENT.
    rail exit, full power        elevator trim -5.18 -> -2.88 deg (+2.29); x_np +11.14% MAC; w_sp 3.49 -> 4.34 rad/s, zeta 0.795 -> 0.771
    design cruise, trim thrust   elevator trim -3.29 -> -2.22 deg (+1.07); x_np +3.83% MAC; w_sp 3.47 -> 3.80 rad/s, zeta 0.717 -> 0.703
  the modes of section 3 are on the power-OFF tail (the conservative case for stability and elevator
  authority); a power cut at rail exit drops the tail q by 36% at once — the trim step above is what `fcs` sees.
  For scale, a tractor at climb power at 1.2 Vs would see eta_t ~ 1.40 (ASSUMED band 1.3-1.5) over the
  whole tail: C_m_de -0.7383 -> -1.1485;  C_m_q -8.854 -> -13.774
  fins: outside the slipstream tube at both points, so C_n_beta and the yaw-damper gain are one number at every power setting.

  thrust line vs CG, full set: cooled gimbal, Starlink, masts, do:
    thrust line z +0.020 m, CG z +0.065 m -> thrust 23 mm BELOW the CG: power pitches the nose UP
    cruise thrust  T   42.3 N -> dC_m +0.00173 -> elevator +0.13 deg to hold trim
    full power     T  102.9 N -> dC_m +0.00422 -> elevator +0.33 deg to hold trim
    full-power cut at cruise: dC_m +0.00422 -> pitch acceleration +2.2 deg/s^2 (I_yy 62.49)
    prop normal force at alpha, disc 1.34 m AFT of the CG: dC_m_alpha -0.0209 = x_np +0.44% MAC, STABILISING (a tractor's is the reverse)

  thrust line vs CG, salvage gimbal, no Starlink, masts removed:
    thrust line z +0.020 m, CG z +0.072 m -> thrust 29 mm BELOW the CG: power pitches the nose UP
    cruise thrust  T   38.8 N -> dC_m +0.00198 -> elevator +0.16 deg to hold trim
    full power     T  102.9 N -> dC_m +0.00525 -> elevator +0.42 deg to hold trim
    full-power cut at cruise: dC_m +0.00525 -> pitch acceleration +3.0 deg/s^2 (I_yy 56.29)
    prop normal force at alpha, disc 1.26 m AFT of the CG: dC_m_alpha -0.0198 = x_np +0.41% MAC, STABILISING (a tractor's is the reverse)

  gyroscopics at cruise: prop 5.67 + bell 2.32 = 7.99 g m^2 at 2115 rpm -> H 1.770 N m s
    a pitch rate of 1 rad/s yaws with 1.77 Nm = 0.26 deg of sideslip to balance; at the turbulence pitch rate of section 5 it is 0.011 deg — negligible
  R-DYN-4: power-off -> full-power trim change shall stay below 2 deg of elevator on every fit, measured
  in a power-on/off trim test at rail-exit speed; predicted: thrust line 0.44 deg worst fit + slipstream 2.29 deg (upper bound, full fit) = 2.74 deg -> OUTSIDE the 2 deg budget.

==============================================================================
5. WHAT THE GIMBAL NEEDS FROM THE AIRFRAME — Dryden turbulence at cruise
==============================================================================
  MIL-F-8785C Dryden, medium/high altitude: L 533 m isotropic; intensity 'moderate' sigma 1.54 m/s (0.1 x 15.4 m/s, ASSUMED at 3,700 m)
  open loop (no autopilot), rigid airframe, gust penetration lag neglected, 3000 log-spaced
  frequencies 0.001..1000 rad/s through the section-3 state matrices

  intensity                  sigma   q_rms   p_rms   r_rms n_z rms p from beta p from p_g
  light (15 kt)               0.77    1.22    1.27    1.59   0.245        0.31       1.24   deg/s, g
  MODERATE (30 kt)            1.54    2.45    2.55    3.18   0.491        0.62       2.47   deg/s, g
  severe (45 kt)              2.31    3.67    3.82    4.77   0.736        0.93       3.71   deg/s, g
  the rolling gust p_g alone (a perfect follower) would be 2.88 deg/s: the wing's C_l_p -0.686 on a 6.86 m span at 0.99 m k_x makes the airframe follow it
  at 1.2 Vs (rail exit, sea level, same sigma): q_rms 2.77, p_rms 2.50 deg/s

  GIMBAL: 2-axis pan/tilt turret, the 262 mm N6 ball layer 1 adopts; sensor from isr: MWIR_PITCH, MWIR_F_N6 (the N6 zoom), F7E_GSD_ID
  stabilisation modelled as a type-2 (PI rate)
  loop with closed poles at f_c 20 Hz, zeta 0.7 (ASSUMED class), the base rate entering 1:1 —
  i.e. NO credit for bearing/cable isolation; a first-order integrator loop is shown for the band
  the airframe's own attitude in this turbulence: pitch 4.20 deg RMS, roll 5.14 deg RMS (a strapped-down camera)
  pixels at 3,200 m: MWIR 15 um / 175 mm -> IFOV 86 urad, GSD 27 cm/px at the long end; EO ID 7.5 cm/px -> IFOV 23.4 urad
  integration MWIR 5 ms, EO 1 ms (ASSUMED); jitter budget 0.33 px

  TILT axis (rejects pitch): base q_rms 2.45 deg/s
    residual at 20 Hz: rate 69 urad/s, angle 3.6 urad (type-2); a first-order loop would leave 340 urad
    rejection the loop delivers: 86 dB on the attitude, 56 dB on the rate
    -> ground jitter 1.16 cm, blur MWIR 0.11 cm, EO 0.02 cm
    jitter is 0.15 EO px / 0.042 MWIR px
    required crossover for 0.33 px: EO ID 13.6 Hz, MWIR 7.03 Hz
      f_c     5 Hz: residual angle    55.9 urad =  17.88 cm =  2.38 EO px; rate    528 urad/s   (first-order loop:   1357 urad)
      f_c    10 Hz: residual angle    14.3 urad =   4.58 cm =  0.61 EO px; rate    192 urad/s   (first-order loop:    679 urad)
      f_c    20 Hz: residual angle     3.6 urad =   1.16 cm =  0.15 EO px; rate     69 urad/s   (first-order loop:    340 urad)
      f_c    50 Hz: residual angle     0.6 urad =   0.19 cm =  0.02 EO px; rate     18 urad/s   (first-order loop:    136 urad)

  ROLL — the axis a 2-axis pan/tilt turret does NOT have. Base p_rms 2.55 deg/s.
  Looking at depression d below the horizon, roll moves the LOS cross-track at p sin d and the
  pan axis can cancel it only at psi_dot = p tan d + r, which diverges at nadir:
     depression  pan rate rms  pan rate 3-sigma  vs class
           30 deg          4.65             13.96        ok   deg/s (60 deg/s class)
           45 deg          5.73             17.19        ok   deg/s (60 deg/s class)
           60 deg          7.59             22.78        ok   deg/s (60 deg/s class)
           75 deg         12.69             38.07        ok   deg/s (60 deg/s class)
           85 deg         32.30             96.89   EXCEEDS   deg/s (60 deg/s class)
           89 deg        149.12            447.35   EXCEEDS   deg/s (60 deg/s class)
    at NADIR (90 deg) the pan axis is the LOS: roll is uncorrectable by a 2-axis turret and the
    full base rate goes to blur: MWIR 71.1 cm (2.59 px), EO 14.2 cm (1.90 px of the ID GSD)
    -> the EO ID channel at nadir is smeared by MORE than a pixel in moderate turbulence
    IF a roll stage existed (3-axis): at 20 Hz the residual would be 13.8 urad (0.59 EO px); the crossover for 0.33 px is 26.7 Hz (type-2)

  R-DYN-GIM-1: the turret shall be a 3-axis (roll-stabilised) unit, OR nadir mapping shall be flown
  at <= 75 deg depression with the pan axis rated for 38 deg/s, OR `fcs` shall hold
  p_rms below 0.45 deg/s closed-loop in moderate turbulence (the EO blur budget) — `isr` picks.
  R-DYN-GIM-2: the turret's stabilisation loop shall reject a 2.4 deg/s RMS base rate (Dryden,
  sigma 1.54 m/s, through THIS airframe's short period at 3.47 rad/s) to <= 7.8 urad RMS on the tilt axis:
  acceptance on a rate table driven with the section-3 pitch-rate PSD; on a type-2 loop with the base
  rate entering 1:1 that is a 14 Hz crossover (79 dB of attitude rejection); MWIR needs 7.0 Hz.

==============================================================================
6. ACTUATION — hinge moments, servos, mass and power
==============================================================================
  thin-airfoil plain flap (Glauert), 20000 stations; viscous band 0.60-0.80 of theory
  surface                     E   tau   cl_d   C_h_a   C_h_d   per rad
  aileron (per side)       0.25 0.609  3.826 -0.5653 -0.9436
  elevator (one surface)   0.35 0.707  4.440 -0.6869 -0.9884
  rudder (per fin)         0.35 0.707  4.440 -0.6869 -0.9884
  (layer 2 uses tau_a 0.45, tau_e 0.55, tau_r 0.5: thin airfoil gives 0.61 / 0.71 / 0.71 — layer 2's are the viscous values)
  local alpha: wing at CLmax 16.2 deg; tail trim at V_D 4.1 + gust 18.1 -> 15.4 deg (capped at cl_max 1.0); fin gust at V_Cmax 40.3 -> capped 28.6 deg

  surface                   S m^2  c_f m d_max  HM@V_D HM@V_Cmax  DESIGN  d only  Nm
  aileron (per side)       0.1831 0.1405    20   4.488     3.636   4.488   3.024  (V_D)
  elevator (one surface)   0.2193 0.1306    25   6.252     5.064   6.252   4.382  (V_D)
  rudder (per fin)         0.1067 0.1528    25   3.749     3.623   3.749   2.492  (V_D)
  V^2 check: the aileron at V_D/2 gives 0.2500 of the V_D value (0.25 by construction)
  structural: the hinge itself carries SF_HINGE 4.45 (layer 2): aileron hinge ultimate 19.97 Nm — `lam`

  SURFACE RATES from the modes at 1.2 Vs SL (full throw in tau_R, T_sp/4, T_dr/4):
    aileron (per side)          215 deg/s (0.093 s to full throw) = 0.279 s/60 deg
    elevator (one surface)       34 deg/s (0.742 s to full throw) = 1.781 s/60 deg
    rudder (per fin)             29 deg/s (0.853 s to full throw) = 2.047 s/60 deg

  SERVO SELECTION: linkage 1.0:1, torque factor 1.5, class table (ASSUMED figures):
  surface                  T_req Nm   rate   servo class                        kg    Nm  s/60  Wpk  n
  aileron (per side)          6.732    215   UAV industrial, 150 g          0.150  9.00  0.20   30  2
  elevator (one surface)      9.378     34   UAV industrial, 200 g          0.200 14.00  0.20   40  1
  rudder (per fin)            5.624     29   UAV industrial, 150 g          0.150  9.00  0.20   30  2
  servos 0.800 kg + linkages 5 x 20 g = 0.100 kg -> ACTUATION 0.900 kg
  layer 1 row 'servos + linkages' 0.90 kg -> delta +0.000 kg (HEAVIER); `mass` composes it

  ACTUATION POWER (for `sys`): autopilot bandwidth 2.0 Hz (ASSUMED, `fcs`), moderate turbulence, servo eta 0.35
  surface                   d_rms ddot_rms  HM_rms  P_mech P_el each
  aileron (per side)         1.40      6.2  0.1013   0.011      0.63   deg, deg/s, Nm, W
  elevator (one surface)     5.00      4.2  0.4198   0.031      0.89   deg, deg/s, Nm, W
  rudder (per fin)           8.65      7.3  0.4132   0.053      0.75   deg, deg/s, Nm, W
  average 3.7 W (idle alone 3.2 W; layer 1's hotel row carries 'servo quiescent + BMS + telemetry' at 5 W)
  peak 160 W with every servo at its peak draw at once — the BEC sizing case at 8 V = 20.0 A
  R-DYN-SERVO-T: the class table's published floor is -20 C against a -40 C envelope;
  acceptance: each selected servo holds >= 1.5 x its design hinge moment and reaches 60 deg in <= 1.5 x
  its class figure (aileron 0.30 s) at -40 C after a 2 h soak, or the wing servos get the heater film (`env`).
  R-DYN-HM-1: the aileron hinge moment shall be measured on the built wing at V_D (bench, loaded
  span) and fall inside 60%-100% of 4.49 Nm.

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
  tail-row centroid x (m)                    3.425     3.421    +0.004    0.025  CONVERGED
    as TAIL_ROW_ARM_FRAC of L_TAIL           0.936     0.934    +0.002
  servos + linkages (kg)                     0.900     0.900    +0.000    0.090  CONVERGED
  element CG - row CG, full fit (%MAC)      25.24%    25.19%    +0.05%     0.5%  CONVERGED
  the tail row's 5.799 kg is layer 1's 5.799 kg (-8.9e-16 kg); its centroid difference moves the CG +0.050% MAC

  AFT STATIC MARGIN, most-aft fit, x_np 42.80% MAC (layer 1), gate 5%, layer 1's design target 7%:
    on layer 1's row CG                                  7.07%  -> MET (+2.07% on the gate)
    on this file's element CG (layer 1's servo row)      7.01%  -> MET (+2.01% on the gate)
    ... with this file's servos + linkages in place      6.92%  -> MET (+1.92% on the gate)
    full set: cooled gimbal, Starlink, masts, dome     CG 25.19% -> 25.24%
    salvage EO gimbal, Starlink, masts, dome           CG 32.95% -> 33.00%
    full set, masts removed (workshop swap)            CG 24.49% -> 24.54%
    salvage gimbal, masts removed                      CG 32.40% -> 32.46%
    full set, no Starlink (LOS-only sortie)            CG 28.15% -> 28.20%
    salvage gimbal, no Starlink, masts removed         CG 35.73% -> 35.79%
  the element CG differs from the row CG because the servos sit at their surfaces (layer 1 lumps
  them halfway to the tail) and the wing strips carry the chord-weighted 42% line, not the MAC's.

==============================================================================
UPSTREAM FINDING
==============================================================================
  1. fischer26e_pd.py ETA_TAIL = 0.90 'OUT of the prop wash' (v1 cross-audit A-39): on layer 1's own
     Z_TAIL the h-tail is 180 mm above the thrust line inside a 367 mm full-power wake; power-on eta_t up to 1.41
     at rail exit (upper bound). The power-off value stands for stability; the trim step is R-DYN-4's.
  No layer-1 file was edited; `mass` composes these rows.

==============================================================================
REQUIREMENTS ISSUED BY THIS MODULE
==============================================================================
  R-DYN-1      swing test: I_yy, I_zz within 10%, I_xx within 15% of section 1 (full fit 63.69/62.49/124.46 kg m^2).
  R-DYN-2      C_n_beta 0.0712 and C_l_beta -0.0482 identified in flight or tunnel to 25%; fin end-plating alone is a +24% band on C_n_beta.
  R-DYN-3      yaw damper in `fcs`: closed-loop dutch-roll zeta >= 0.08 at every fit/point (open loop 0.235 at cruise).
  R-DYN-4      power-on/off trim test at rail-exit speed: the trim change < 2 deg of elevator on every fit (predicted 2.74 deg incl. the slipstream upper bound, eta_t on 1.41); measures A-39.
  R-DYN-GIM-1  3-axis turret, OR mapping at <= 75 deg depression with a pan axis rated 38 deg/s, OR closed-loop p_rms <= 0.45 deg/s (`isr`/`fcs`).
  R-DYN-GIM-2  tilt loop rejects 2.4 deg/s RMS (section-5 PSD) to <= 7.8 urad RMS: a 14 Hz type-2 crossover with the base rate entering 1:1 (MWIR 7.0 Hz), on a rate table.
  R-DYN-SERVO-T servos hold 1.5 x design hinge moment and 60 deg in <= 1.5 x class time (aileron 0.30 s) at -40 C after a 2 h soak (class floor -20 C).
  R-DYN-HM-1   aileron hinge moment measured on the built wing at V_D: 60%-100% of 4.49 Nm.

```
