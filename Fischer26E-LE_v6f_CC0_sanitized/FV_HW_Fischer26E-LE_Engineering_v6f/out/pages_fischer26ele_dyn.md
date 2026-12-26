<a id="fischer26ele-dyn"></a>
<!-- page: /chapters/fischer26ele-flight-dynamics.html | slug: fischer26ele-flight-dynamics -->

```yaml
id: "F.LE-DYN"
title: Fischer 26E-LE — Inertia, Flight Dynamics, Slew Disturbance and Actuation (the EW fit)
cluster: FISCHER26
source: /chapters/fischer26ele-flight-dynamics.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-DYN"]
related: ["F.E-PD", "F.E-SD", "F.E-FCS", "F.7LE", "F.7A"]
influences: ["F.LE-FCS", "F.LE-MASS", "F.LE-SYS", "F.LE-FLUTTER"]
status: reference
trl: 2
```

## Fischer 26E-LE — Inertia, Flight Dynamics, Slew Disturbance and Actuation (the EW fit)

*Source page:* `/chapters/fischer26ele-flight-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-DYN

*Summary:* The inertia tensor of the EW fit for every fit in layer 1's envelope, the stability derivatives and the modes at the 26E-LE's own points (design cruise at 1,000 m AGL, 1.2 Vs at the station, 1.2 Vs at rail exit) graded against MIL-F-8785C as the parent grades the 26E, the pusher effects at the EW-fit mass, the mast gimbals' slew torque driven through the lateral plant as a disturbance for `fcs`, Dryden turbulence at the station, and the hinge moments at the new V_D with the 26E's servos checked. Every function is the 26E's (`fischer26e_dyn.py`), called at the 26E-LE's numbers; where the parent binds its own statement or polar internally the wrapper is recorded as a PARENT-API FINDING. Computed by `fischer26ele_dyn.py`; this page is generated from it. The payload's function is out of scope (D7): the gimbals enter only as mass, inertia and a reaction torque.

> **KEY TAKEAWAY:** The payload swap barely moves the aircraft's inertias — I_yy -0.42, I_zz -0.42, I_xx +0.03 kg m² against the 26E (57.4 / 59.5 / 115.2 on the full EW set) — because the forward pack module sits where the turret was. What moves the modes is the **station**: at 17.90 m/s TAS in denser air the short period is **3.54 rad/s, ζ 0.769** (26E 3.44 / 0.710), CAP 1.97 (level 1), dutch roll 2.00 rad/s at ζ 0.258 (level 1), the spiral diverges in 5.7 s (level 3, as the 26E's), and the phugoid is lightly damped (ζ 0.008, level 2) — **and goes unstable open-loop at 1.2 Vs on the station** (ζ -0.0019), which `fcs` holds. The EW fit's design CG (25.28% MAC) sits +0.95% against the 26E's full set, not 10 % forward of it; it is -10.3% against the 26E's aft limit, a region the EW aircraft never visits, and the common tail pays -19.1 °/g of elevator there against -13.0 at the 26E's aft limit. **The gimbal slew is a nuisance, not a handling case**: 0.454 Nm of yaw reaction (both gimbals) gives **0.61 arcmin** of heading open loop at cruise, held by 0.143° of rudder; layer 2's one-pod-broadside drag asymmetry (2.75 Nm, 0.87° of rudder) is the larger input and is a steady trim. Turbulence at the lower station is harsher per m/s of gust: q_rms **3.23 °/s** (26E 2.80) at the parent's moderate σ. The 26E's servos cover the 26E-LE's hinge moments (V_D 24.02 vs 24.05 m/s EAS) with least margin +0.05: no servo changes, the layer-1 row is unchanged (-0.000 kg), actuation 3.5 W average / 150 W peak to `sys`. The power-on trim step at rail exit predicts 2.51° against a 2° budget (an upper bound, as on the 26E) — R-DYN-LE-4 tests it. TRL 2.

### 1. Inertia of the EW fit

`pd.MASS_ITEMS` through the parent's element rules (chord-proportional wing strips, boom rods, tail plates, pod shell, pack block, harness rod, servo stations) with the swap's rows added as a cell block (262 × 262 × 70 mm), a 262 mm disc and a 1.37 m rod (ASSUMED), and each mast pod's own slew inertia `sd.I_SLEW` (9.46 g m², 1.6e-04 of I_zz). Body axes, about each fit's CG. The parent's `inertia_elements()` has no rows argument (PARENT-API FINDING 1); the rebuilt dispatch reproduces `dyn26e.INERTIA_FULL` on the 26E's rows to 1e-9.

| Fit | kg | CG (layer 1) | I_xx | I_yy | I_zz | I_xz |
|---|---:|---:|---:|---:|---:|---:|
| 26E full set (live) | 61.57 | 24.33% | 57.401 | 59.885 | 115.666 | +3.719 |
| full EW set: core, 2 mast gimbals, DOM | 61.41 | 25.28% | 57.426 | 59.468 | 115.243 | +4.041 |
| masts removed (workshop swap), DOM on | 60.06 | 24.73% | 54.720 | 59.378 | 112.434 | +4.045 |
| DOM removed, masts on | 61.07 | 24.35% | 57.423 | 59.000 | 114.778 | +4.004 |
| masts and DOM removed (transit fit) | 59.72 | 23.77% | 54.717 | 58.908 | 111.966 | +4.008 |
| bare frame: core, masts and DOM all removed | 58.76 | 26.24% | 54.695 | 57.452 | 110.533 | +3.832 |

Layer 2's nose hand-off — `sd.I_NOSE_OUT` 7.64 kg m² out, `sd.I_NOSE_IN` 7.13 in — accounts for -0.51 of the -0.42 kg m² I_yy delta; the rest is the common rows seen from a CG +7 mm aft and the re-scaled recovery and pack-mounting rows. Radii of gyration k_x 0.967 m (0.145 b), k_y 0.984 m, k_z 1.370 m. R-DYN-LE-1 is the swing test.

### 2. Derivatives and modes at the 26E-LE's points

The parent's `long_derivs` / `lat_derivs` bind the 26E's drag polar (turret and Starlink on) and the 3,700 m viscosity (PARENT-API FINDING 2); the wrappers re-evaluate C_D, C_D_α, C_X_u and C_n_r's wing term on layer 1's EW polar at the station. C_m_α is layer 1's static margin × a_w by construction (-0.8306 at CG 25.28% on x_np 42.65%). Design cruise, full EW set, beside the 26E's design cruise read live from `fischer26e_dyn`:

| Mode | 26E (live) | 26E-LE | Δ |
|---|---:|---:|---:|
| short period ω_n, rad/s | 3.4350 | 3.5410 | +0.1060 |
| short period ζ | 0.7105 | 0.7695 | +0.0590 |
| CAP, 1/(g s²) | 1.8499 | 1.9658 | +0.1159 |
| phugoid ω_n, rad/s | 0.5523 | 0.5850 | +0.0327 |
| phugoid ζ | 0.0129 | 0.0078 | -0.0051 |
| dutch roll ω_n, rad/s | 1.9846 | 1.9958 | +0.0112 |
| dutch roll ζ | 0.2302 | 0.2583 | +0.0280 |
| roll mode τ_R, s | 0.1021 | 0.0916 | -0.0105 |
| spiral T_double, s | 6.3568 | 5.7161 | -0.6407 |
| elevator per g, °/g | -17.8469 | -19.1379 | -1.2910 |

Every fit at every point (MIL-F-8785C Class I levels, cat B at cruise, cat C at 1.2 Vs; fit 0 = full EW set: core, 2 mast gimbals, DOM; fit 1 = masts removed (workshop swap), DOM on; fit 2 = DOM removed, masts on; fit 3 = masts and DOM removed (transit fit); fit 4 = bare frame: core, masts and DOM all removed):

| Fit | Flight point | V m/s | ω_sp / ζ_sp / CAP | L | ω_ph / ζ_ph | L | ω_dr / ζ_dr | L | τ_R s | L | T₂ spiral s | L |
|---|---|---:|---|:-:|---|:-:|---|:-:|---:|:-:|---:|:-:|
| 0 | design cruise, 1,500 m MSL (1,000 m AGL) | 17.90 | 3.54 / 0.769 / 1.97 | 1 | 0.585 / +0.008 | 2 | 2.00 / 0.258 | 1 | 0.092 | 1 | 5.7 | 3 |
| 0 | 1.2 Vs at the station (loiter turn) | 16.52 | 3.29 / 0.769 / 2.00 | 1 | 0.629 / -0.002 | 3 | 1.92 / 0.291 | 1 | 0.100 | 1 | 4.6 | 3 |
| 0 | 1.2 Vs at sea level (rail exit) | 15.35 | 3.40 / 0.799 / 2.13 | 1 | 0.654 / +0.001 | 2 | 1.93 / 0.314 | 1 | 0.093 | 1 | 4.3 | 3 |
| 1 | design cruise, 1,500 m MSL (1,000 m AGL) | 17.90 | 3.59 / 0.770 / 1.98 | 1 | 0.586 / +0.008 | 2 | 2.01 / 0.258 | 1 | 0.087 | 1 | 5.8 | 3 |
| 1 | 1.2 Vs at the station (loiter turn) | 16.52 | 3.34 / 0.770 / 2.01 | 1 | 0.630 / -0.002 | 3 | 1.93 / 0.290 | 1 | 0.095 | 1 | 4.7 | 3 |
| 1 | 1.2 Vs at sea level (rail exit) | 15.35 | 3.45 / 0.800 / 2.15 | 1 | 0.656 / +0.000 | 2 | 1.95 / 0.313 | 1 | 0.089 | 1 | 4.4 | 3 |
| 2 | design cruise, 1,500 m MSL (1,000 m AGL) | 17.90 | 3.61 / 0.760 / 2.04 | 1 | 0.591 / +0.008 | 2 | 2.00 / 0.258 | 1 | 0.092 | 1 | 5.7 | 3 |
| 2 | 1.2 Vs at the station (loiter turn) | 16.52 | 3.36 / 0.760 / 2.07 | 1 | 0.635 / -0.001 | 3 | 1.93 / 0.290 | 1 | 0.100 | 1 | 4.6 | 3 |
| 2 | 1.2 Vs at sea level (rail exit) | 15.35 | 3.47 / 0.790 / 2.20 | 1 | 0.661 / +0.001 | 2 | 1.94 / 0.313 | 1 | 0.093 | 1 | 4.3 | 3 |
| 3 | design cruise, 1,500 m MSL (1,000 m AGL) | 17.90 | 3.67 / 0.761 / 2.05 | 1 | 0.592 / +0.008 | 2 | 2.02 / 0.258 | 1 | 0.087 | 1 | 5.9 | 3 |
| 3 | 1.2 Vs at the station (loiter turn) | 16.52 | 3.41 / 0.761 / 2.08 | 1 | 0.636 / -0.002 | 3 | 1.94 / 0.290 | 1 | 0.095 | 1 | 4.7 | 3 |
| 3 | 1.2 Vs at sea level (rail exit) | 15.35 | 3.52 / 0.791 / 2.22 | 1 | 0.663 / +0.000 | 2 | 1.95 / 0.313 | 1 | 0.089 | 1 | 4.4 | 3 |
| 4 | design cruise, 1,500 m MSL (1,000 m AGL) | 17.90 | 3.57 / 0.791 / 1.92 | 1 | 0.573 / +0.011 | 2 | 2.02 / 0.257 | 1 | 0.087 | 1 | 6.0 | 3 |
| 4 | 1.2 Vs at the station (loiter turn) | 16.52 | 3.32 / 0.790 / 1.94 | 1 | 0.616 / +0.002 | 2 | 1.94 / 0.288 | 1 | 0.095 | 1 | 4.8 | 3 |
| 4 | 1.2 Vs at sea level (rail exit) | 15.35 | 3.44 / 0.820 / 2.08 | 1 | 0.640 / +0.005 | 2 | 1.95 / 0.310 | 1 | 0.089 | 1 | 4.5 | 3 |

Worst over all fits and points: short period 1, phugoid 3 (lowest ζ -0.0019 at '1.2 Vs at the station (loiter turn)'; the 26E's lowest +0.0025), dutch roll 1 (lowest ζ 0.257), roll 1, spiral 3 (shortest T₂ 4.3 s). With layer 2's CD_TRIM_CRUISE (0.00249) on the cruise C_D the phugoid ζ rises to 0.0120.

**The CG question.** The tail is a common part. The full EW set's CG (25.28% MAC) is +0.95% against the 26E's own full set (24.33%), -4.07% against the 26E's envelope mid-point and -10.29% against its aft limit. The same LE airframe at the station with only the CG moved:

| LE airframe at cruise | CG | ω_sp rad/s | ζ_sp | CAP | elevator per g, °/g |
|---|---:|---:|---:|---:|---:|
| at its own design CG | 25.28% | 3.541 | 0.769 | 1.966 | -19.14 |
| at the 26E's full-set CG | 24.33% | 3.598 | 0.759 | 2.029 | -19.69 |
| at the 26E's aft limit | 35.57% | 2.839 | 0.932 | 1.264 | -12.98 |

A forward CG on a common tail raises C_m_α, so ω_sp and CAP rise and the elevator per g grows; against the 26E's full set at its own cruise the difference (-1.29 °/g) is the station and the inertia, not the CG. The steady cruise elevator is layer 2's (-3.13°).

### 3. Pusher effects at the EW fit

Actuator-disc far wake at the tail (`dyn26e.slipstream_at_tail`, an upper bound with no mixing), the elevator step power-off → power-on from `sd26e.trim`, at the EW-fit mass:

| Case | T N | R_wake mm | tail span in wake | η_t on | elevator off → on (Δ) | 26E Δ |
|---|---:|---:|---:|---:|---|---:|
| rail exit, full power | 108.3 | 368 | 39.3% | 1.411 | -4.98 → -2.76 (+2.22) | +2.47 |
| design cruise, trim thrust | 37.6 | 389 | 42.3% | 1.063 | -3.13 → -2.15 (+0.98) | +1.13 |

Thrust line 18 mm below the CG: full power costs +0.27° of elevator on the full set (0.29° worst fit); a power cut pitches at +1.7 °/s². Gyroscopics at 1887 rpm: H 2.005 N m s (26E 2.246). Predicted power-on trim change 2.51° against the 2° budget: **outside** (R-DYN-LE-4; the slipstream term is the upper bound).

### 4. The gimbals as disturbances

Layer 2's slew reaction — `sd.T_SLEW` 0.227 Nm per gimbal, `sd.T_SLEW_PAIR` 0.454 Nm for both, momentum `sd.H_SLEW` 28.4 g m²/s — as a sin² torque ramp of 250 ms to 3 rad/s, a 0.27 s dwell for a 90° reposition (ASSUMED mechanical duty, not a steering law) and the mirror-image stop, integrated open loop through the I_xz-primed lateral plant (RK4, 2 ms, 6 s). Exported as `SLEW_DISTURBANCE` for `fcs`.

| Flight point | V m/s | ψ peak arcmin | β peak arcmin | φ peak arcmin | r peak °/s | rudder to hold ° | aileron if roll ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| design cruise | 17.90 | 0.61 | 0.54 | 0.26 | 0.0260 | 0.143 | 0.019 |
| 1.2 Vs at the station | 16.52 | 0.62 | 0.54 | 0.29 | 0.0260 | 0.168 | 0.023 |
| 1.2 Vs at sea level (rail exit) | 15.35 | 0.61 | 0.53 | 0.28 | 0.0259 | 0.168 | 0.023 |
| cruise, one gimbal | 17.90 | 0.31 | 0.27 | 0.13 | 0.0130 | 0.072 | 0.010 |

The response is linear in torque (asserted) and the momentum alone steps the yaw rate by 0.028 °/s on I_zz 115.2 kg m². The gyroscopic couple of a slewing pod at the full-aileron roll rate (`sd.M_GYRO_SLEW` 19.5 mNm) is 0.00292° of elevator. Nothing here concerns what the gimbals point at (D7).

### 5. Turbulence at the station

MIL-F-8785C §3.7.2: the station at 3,281 ft is above the 2,000 ft floor of the medium/high-altitude Dryden form (isotropic, L 533 m), so the parent's spectra apply unchanged; the low-altitude form (below 1,000 ft) does not. Intensity: the parent's "moderate" σ 1.54 m/s (ASSUMED; the standard's exceedance curves give more near the ground — a ×1.25 band is one multiplication, the rates being linear in σ). Open loop, rigid airframe.

| Flight point | V m/s | q_rms °/s | p_rms °/s | r_rms °/s | n_z rms g | θ rms ° | φ rms ° |
|---|---:|---:|---:|---:|---:|---:|---:|
| 26E design cruise (live) | 20.05 | 2.80 | 2.59 | 3.21 | 0.491 | 4.82 | 5.17 |
| 26E-LE design cruise | 17.90 | 3.23 | 2.60 | 3.41 | 0.550 | 5.37 | 5.14 |
| 26E-LE 1.2 Vs at the station | 16.52 | 7.80 | 2.56 | 3.27 | 0.508 | 12.33 | 4.64 |
| 26E-LE 1.2 Vs at sea level | 15.35 | 7.14 | 2.55 | 3.40 | 0.546 | 10.87 | 4.61 |

The same σ at a lower TAS is a larger gust angle (σ/V 4.94° vs 4.41°) at the same n/α; at 1.2 Vs the pitch response roughly doubles. The parent's gimbal line-of-sight residuals are not computed: the EW fit has no camera (D7). The rates go to `fcs` (R-DYN-LE-3).

### 6. Actuation at the 26E-LE's V_D

Hinge moments by `dyn26e.hinge_moment` (thin-airfoil plain flap) at `sd.V_D` 24.02 m/s EAS (26E 24.05) with the tail's trim α on the EW envelope; the parent's `hinge_cases` / `rate_requirements` / `actuation_power` bind the 26E's envelope and modes (PARENT-API FINDING 4). The 26E's servos (`dyn26e.ACT_PICKS`) are **checked, not re-chosen**:

| Surface | HM design Nm | 26E Nm | T_req Nm | 26E's servo | stall Nm | MS torque | MS rate | n |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| aileron (per side) | 4.121 | 4.132 | 6.182 | UAV industrial, 150 g | 9.00 | +0.46 | +0.40 | 2 |
| elevator (one surface) | 5.741 | 5.756 | 8.611 | UAV industrial, 150 g | 9.00 | +0.05 | +8.21 | 1 |
| rudder (per fin) | 3.445 | 3.452 | 5.167 | UAV industrial, 150 g | 9.00 | +0.74 | +9.27 | 2 |

Actuation 0.850 kg = layer 1's row 'servos + linkages' 0.850 kg (-0.000; basis '26E build-up (cited)'). Power in moderate turbulence at the station with the parent's 2 Hz autopilot: **3.5 W average** (idle 3.0), **150 W peak** = 18.8 A at 8 V, for `sys`.

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| MTOW, kg | 61.573 | 61.412 | -0.161 | pd, mass-matched |
| I_xx, kg m^2 | 57.401 | 57.426 | +0.025 | swap; pods as point masses |
| I_yy, kg m^2 | 59.885 | 59.468 | -0.417 | turret out, tray + module in |
| I_zz, kg m^2 | 115.666 | 115.243 | -0.423 | same; + 2 x sd.I_SLEW |
| I_xz, kg m^2 | 3.719 | 4.041 | +0.322 | nose mass lower, CG aft |
| design CG, % MAC | 24.33% | 25.28% | +0.95% | pd.CG_CASES[0] |
| cruise V TAS, m/s | 20.047 | 17.895 | -2.151 | station 1,500 m MSL |
| short period w_n, rad/s | 3.435 | 3.541 | +0.106 | q, I_yy, CG |
| short period zeta | 0.710 | 0.769 | +0.059 |  |
| CAP, 1/(g s^2) | 1.850 | 1.966 | +0.116 | n/alpha at the station |
| elevator per g, deg/g | -17.847 | -19.138 | -1.291 | common tail |
| phugoid zeta | 0.013 | 0.008 | -0.005 | EW polar C_D |
| dutch roll w_n, rad/s | 1.985 | 1.996 | +0.011 | q, I_zz |
| dutch roll zeta | 0.230 | 0.258 | +0.028 |  |
| roll mode tau_R, s | 0.102 | 0.092 | -0.011 | I_xx, q |
| spiral T_double, s | 6.357 | 5.716 | -0.641 | both divergent |
| turbulence q_rms, deg/s | 2.802 | 3.232 | +0.429 | denser station |
| turbulence p_rms, deg/s | 2.592 | 2.598 | +0.006 |  |
| turbulence r_rms, deg/s | 3.207 | 3.410 | +0.203 |  |
| power-on trim step at rail exit, deg | 2.475 | 2.223 | -0.252 | A-39, EW mass |
| gyroscopic H, N m s | 2.246 | 2.005 | -0.241 | cruise rpm |
| slew yaw input, Nm | 0.000 | 0.454 | +0.454 | NEW (sd) |
| slew heading excursion, deg | 0.000 | 0.010 | +0.010 | NEW, open loop |
| aileron hinge moment, Nm | 4.132 | 4.121 | -0.011 | V_D lower |
| elevator hinge moment, Nm | 5.756 | 5.741 | -0.015 |  |
| rudder hinge moment, Nm | 3.452 | 3.445 | -0.008 |  |
| least servo torque margin | 0.042 | 0.045 | +0.003 | same servos |
| actuation mass, kg | 0.850 | 0.850 | +0.000 | common part |
| actuation power avg, W | 3.419 | 3.485 | +0.066 | station turbulence |
| actuation power peak, W | 150.000 | 150.000 | +0.000 |  |

### 8. Parent-API findings

| Parent function | What it binds | What this file did |
|---|---|---|
| `fischer26e_dyn.inertia_elements(**fit)` | calls pd26e.mass_items(**fit): no rows argument | inertia_elements_rows(rows) rebuilt on _wing_strips/_rod_own/_plate_own/_block_own; the 26E's rows reproduce INERTIA_FULL to 1e-9 (asserted) |
| `fischer26e_dyn.flight_point / long_derivs / lat_derivs` | bind pd26e.drag_polar (turret + Starlink on) and MU_CR whenever rho != RHO_SL | wrappers call the parent and re-evaluate CD, CD_alpha, CX_u and C_n_r's wing term on pd.drag_polar at the station's mu; at the 26E's polar/mu they reproduce dyn26e.M_CRUISE (asserted) |
| `fischer26e_dyn.modes_at / power_pitch_coupling / power_on_trim / gyroscopic` | bind INERTIA_BY_FIT (the 26E's six fits), M_CRUISE and MODES | modes_at_state(V, rho, m, cg, zcg, I) and the three pusher functions rebuilt on the parent's matrices, slipstream_at_tail and constants; the parent's interfaces (modes_at(V, rho, fit_i, cat), ['dz']) kept for fcs |
| `fischer26e_dyn.surface_alpha_cases / hinge_cases / rate_requirements / actuation_power` | bind sd26e.V_D, V_CMAX, CG_CASES, MODES[0][2], TURB_CRUISE, ACT_PICKS | hinge_cases(V_D, V_Cmax, cg_cases), rate_requirements(M12), actuation_power_at(M, turb, picks, hinge) on dyn26e.hinge_moment, SURFACES, dryden_w, _integrate; at the 26E's inputs they reproduce HINGE and ACT_POWER (asserted) |
| `fischer26e_dyn.turbulence_rates / dryden_w / dryden_p` | bind L_DRYDEN (1,750 ft) by default argument | used as-is: the station is inside MIL-F-8785C's medium/high-altitude band (section 6 states the floor) |

**Upstream finding.** The parent's element-CG shift against layer 1's lumped servo-row station carries over to the LE statement: +0.43% MAC on the full EW set (26E +0.43%), inside the parent's 0.5% tolerance. No figure layers 1–2 publish is contradicted.

### 9. Requirements issued (R-DYN-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-DYN-LE-1** | Swing test on the built 26E-LE in the full EW set: I_yy and I_zz within 10%, I_xx within 15% of 59.47 / 115.24 / 57.43 kg m^2 (I_xz +4.04); else sections 2-3 re-run on the measured set. The 26E's swing test (R-DYN-1) does not transfer: the nose mass is different. |
| **R-DYN-LE-2** | `fcs` carries SLEW_DISTURBANCE: a 0.454 Nm yaw pulse (250 ms sin^2 ramps, 3 rad/s) gives 0.61 arcmin heading open loop at cruise, 0.61 at rail exit; acceptance: closed-loop heading excursion <= 1.2 arcmin and rudder <= 1.68 deg per slew at every point, measured by a slew-reaction test on the airframe (rate table). |
| **R-DYN-LE-3** | `fcs` yaw damper and attitude hold at the station: open-loop dutch roll zeta 0.258 (lowest 0.257 over fits/points), spiral T_double 5.7 s; acceptance: closed-loop dutch roll zeta >= 0.08, no bank divergence in 60 s hands-off, and RMS attitude in moderate turbulence (q_rms 3.23, p_rms 2.60, r_rms 3.41 deg/s open loop) below the open-loop 5.37 / 5.14 deg by >= 10 dB. |
| **R-DYN-LE-4** | Power-on/off trim test at rail-exit speed, EW fit: trim change < 2 deg of elevator (predicted 2.51 deg: thrust line 0.29 worst fit + slipstream upper bound 2.22, eta_t on 1.41) — the prediction is OUTSIDE the budget, as the 26E's was (2.95 deg); the slipstream term is a no-mixing upper bound and the test decides; `fcs` carries the step either way. |
| **R-DYN-LE-5** | The 26E's servos are common parts: each holds >= 1.5 x its 26E-LE design hinge moment (aileron 4.12, elevator 5.74, rudder 3.44 Nm; least margin +0.05) and reaches 60 deg in <= 1.5 x its class time at -40 C after a 2 h soak (R-DYN-SERVO-T); actuation 0.850 kg, 3.5 W avg / 150 W peak to `sys`. |
| **R-DYN-LE-6** | Aileron hinge moment measured on the built wing at the 26E-LE's V_D 24.02 m/s EAS: 60%-100% of 4.12 Nm (the 26E's R-DYN-HM-1 at the new V_D). |
| **R-DYN-LE-7** | C_n_beta 0.0707 and C_l_beta -0.0488 identified in flight at 1.2 Vs and V_C at the EW fit to 25% (the 26E's R-DYN-2 on the derivative; the fins, pod and wing are common, the CG is not). |

The 26E's R-DYN-3, R-DYN-5 and R-DYN-SERVO-T stand on the common parts; R-DYN-GIM-1/-2 are retired with the turret (D7).

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3 `dyn`: INERTIA, MODES, SLEW DISTURBANCE, TURBULENCE, ACTUATION
================================================================================================

1. INERTIA OF THE EW FIT (body axes, x fwd, z down, about each fit's CG) — pd.MASS_ITEMS through
   the parent's element rules; the swap's rows added (block, disc, rod); pod slew inertia from sd
  fit                                                kg   CG L1    I_xx    I_yy    I_zz    I_xz  kg m^2
  26E full set (dyn26e.INERTIA_FULL, live)        61.57  24.33%  57.401  59.885 115.666   3.719
  full EW set: core, 2 mast gimbals, DOM          61.41  25.28%  57.426  59.468 115.243   4.041
  masts removed (workshop swap), DOM on           60.06  24.73%  54.720  59.378 112.434   4.045
  DOM removed, masts on                           61.07  24.35%  57.423  59.000 114.778   4.004
  masts and DOM removed (transit fit)             59.72  23.77%  54.717  58.908 111.966   4.008
  bare frame: core, masts and DOM all removed     58.76  26.24%  54.695  57.452 110.533   3.832
  226 elements; the derivative identity: the 26E's rows through this file's dispatch give I_yy 59.884645 vs the parent's 59.884645 (asserted equal)
  full EW set: k_x 0.967 m (0.145 b), k_y 0.984 m, k_z 1.370 m; I_xx + I_yy - I_zz +1.651 (MET);
  I_xy +1.0e-15, I_yz +1.0e-15; I_xz/sqrt(I_xx I_zz) +0.050.
  DELTA: I_xx +0.025, I_yy -0.417, I_zz -0.423, I_xz +0.322 kg m^2 against the 26E full set.
  Layer 2's nose hand-off (sd.I_NOSE_OUT 7.64 out, sd.I_NOSE_IN 7.13 in) is -0.51; the rest of
  the I_yy delta (+0.09) is the common rows seen from a CG that moved +7 mm, and the
  pack-mounting/recovery rows re-scaled.
  the two mast pods' own slew inertia (sd.I_SLEW 9.46 g m^2 each) is 1.64e-04 of I_zz: the pods
  matter as point masses at y 1.50 m, not as rotors.
  element CG vs layer 1's row CG on the full fit: 25.71% vs 25.28% (+0.43% MAC) — the parent's
  UPSTREAM FINDING on the servo-row station carries over (the 26E's shift is +0.43%); the
  derivatives are evaluated at layer 1's CG, which is the envelope `sd` qualified.
  WHERE I_yy COMES FROM (full EW set), the eight largest items:
  item                                              I_xx    I_yy    I_zz   share of I_yy
    battery pack, as built                         0.170  13.609  13.525    22.9%
    h-tail plate                                   0.521   9.954  10.390    16.7%
    fin plate                                      1.519   9.910  11.185    16.7%
    forward pack module (balance strings)          0.157   5.386   5.268     9.1%
    motor + ESC + propeller + mount                0.004   3.851   3.847     6.5%
    fuselage pod                                   0.109   3.388   3.370     5.7%
    recovery system (canopy, bag, airbag)          0.003   3.371   3.369     5.7%
    boom                                           0.860   2.052   2.899     3.5%

================================================================================================
2. STABILITY DERIVATIVES (per rad) — the parent's handbook forms at the 26E-LE's point, EW polar
================================================================================================
  design cruise: V 17.90 m/s TAS (16.63 EAS), rho 1.058, q 169.4 Pa, CL 0.799, CD 0.0499
  (pd.drag_polar: turret and fairing out), full EW set CG 25.28% MAC, x_np 42.65%; the 26E's
  cruise: V 20.05, q 169.9, CL 0.799, CD 0.0536, CG 24.33%.
  LONGITUDINAL                                   26E cruise  LE cruise LE 1.2Vs st LE 1.2Vs SL
    C_L_alpha                                        5.0952     5.0952      5.0952      5.0952
    C_m_alpha  (= a_w (cg - x_np))                  -0.8761    -0.8306     -0.8306     -0.8306
    C_D_alpha  (EW polar)                            0.3425     0.3425      0.4019      0.4019
    C_L_q                                            2.6925     2.6840      2.6840      2.6840
    C_m_q                                           -8.9051    -8.8489     -8.8489     -8.8489
    C_L_alphadot                                     0.8200     0.8174      0.8174      0.8174
    C_m_alphadot                                    -2.4655    -2.4499     -2.4499     -2.4499
    C_X_u (-3 C_D, EW polar)                        -0.1608    -0.1497     -0.1811     -0.1805
    C_Z_u                                           -1.5976    -1.5976     -1.8750     -1.8750
    C_m_de                                          -0.7404    -0.7381     -0.7381     -0.7381
    C_L_de                                           0.2463     0.2463      0.2463      0.2463
  LATERAL-DIRECTIONAL                            26E cruise  LE cruise LE 1.2Vs st LE 1.2Vs SL
    C_y_beta                                        -0.2702    -0.2702     -0.2702     -0.2702
    C_l_beta                                        -0.0486    -0.0488     -0.0488     -0.0488
    C_n_beta                                         0.0709     0.0707      0.0726      0.0726
    C_l_p                                           -0.6863    -0.6863     -0.6863     -0.6863
    C_n_p                                           -0.1104    -0.1103     -0.1301     -0.1301
    C_l_r                                            0.2310     0.2311      0.2706      0.2706
    C_n_r  (wing term on the EW C_D)                -0.0600    -0.0586     -0.0616     -0.0616
    C_l_da                                           0.2688     0.2688      0.2688      0.2688
    C_n_da                                          -0.0429    -0.0429     -0.0504     -0.0504
    C_n_dr                                           0.0361     0.0361      0.0361      0.0361
    C_y_dr                                           0.1169     0.1169      0.1169      0.1169
  What moved and why: C_m_alpha follows the CG (25.28% vs 24.33% MAC on the same neutral point),
  C_D_alpha and C_X_u follow the EW polar at the station's CL, C_n_beta and C_l_beta follow the
  fin arm and height from the new CG; the tail, the wing and the handbook factors are the 26E's.
  The parent's bands (R-DYN-2: 25% on C_n_beta/C_l_beta, fin end-plating +25%) apply unchanged.

================================================================================================
3. THE MODES AND THE HANDLING GRADE — MIL-F-8785C Class I bands as the parent uses them (an
   airframe-quality proxy for the autopilot); every fit, every point, the new inertia
================================================================================================

  FIT 0: full EW set: core, 2 mast gimbals, DOM  (61.41 kg, CG 25.28%, I_xx 57.43 I_yy 59.47 I_zz 115.24 I_xz +4.04)
  flight point                                 V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 1,500 m MSL (1,000 m AGL  17.90  3.54 0.769  1.97 1  0.585  0.008 2  2.00 0.258 1  0.09 1    5.7 3
  1.2 Vs at the station (loiter turn)      16.52  3.29 0.769  2.00 1  0.629 -0.002 3  1.92 0.291 1  0.10 1    4.6 3
  1.2 Vs at sea level (rail exit)          15.35  3.40 0.799  2.13 1  0.654  0.001 2  1.93 0.314 1  0.09 1    4.3 3

  FIT 1: masts removed (workshop swap), DOM on  (60.06 kg, CG 24.73%, I_xx 54.72 I_yy 59.38 I_zz 112.43 I_xz +4.05)
  flight point                                 V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 1,500 m MSL (1,000 m AGL  17.90  3.59 0.770  1.98 1  0.586  0.008 2  2.01 0.258 1  0.09 1    5.8 3
  1.2 Vs at the station (loiter turn)      16.52  3.34 0.770  2.01 1  0.630 -0.002 3  1.93 0.290 1  0.10 1    4.7 3
  1.2 Vs at sea level (rail exit)          15.35  3.45 0.800  2.15 1  0.656  0.000 2  1.95 0.313 1  0.09 1    4.4 3

  FIT 2: DOM removed, masts on  (61.07 kg, CG 24.35%, I_xx 57.42 I_yy 59.00 I_zz 114.78 I_xz +4.00)
  flight point                                 V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 1,500 m MSL (1,000 m AGL  17.90  3.61 0.760  2.04 1  0.591  0.008 2  2.00 0.258 1  0.09 1    5.7 3
  1.2 Vs at the station (loiter turn)      16.52  3.36 0.760  2.07 1  0.635 -0.001 3  1.93 0.290 1  0.10 1    4.6 3
  1.2 Vs at sea level (rail exit)          15.35  3.47 0.790  2.20 1  0.661  0.001 2  1.94 0.313 1  0.09 1    4.3 3

  FIT 3: masts and DOM removed (transit fit)  (59.72 kg, CG 23.77%, I_xx 54.72 I_yy 58.91 I_zz 111.97 I_xz +4.01)
  flight point                                 V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 1,500 m MSL (1,000 m AGL  17.90  3.67 0.761  2.05 1  0.592  0.008 2  2.02 0.258 1  0.09 1    5.9 3
  1.2 Vs at the station (loiter turn)      16.52  3.41 0.761  2.08 1  0.636 -0.002 3  1.94 0.290 1  0.10 1    4.7 3
  1.2 Vs at sea level (rail exit)          15.35  3.52 0.791  2.22 1  0.663  0.000 2  1.95 0.313 1  0.09 1    4.4 3

  FIT 4: bare frame: core, masts and DOM all removed  (58.76 kg, CG 26.24%, I_xx 54.69 I_yy 57.45 I_zz 110.53 I_xz +3.83)
  flight point                                 V  w_sp  z_sp   CAP L   w_ph   z_ph L  w_dr  z_dr L tau_R L  T2_sp L
  design cruise, 1,500 m MSL (1,000 m AGL  17.90  3.57 0.791  1.92 1  0.573  0.011 2  2.02 0.257 1  0.09 1    6.0 3
  1.2 Vs at the station (loiter turn)      16.52  3.32 0.790  1.94 1  0.616  0.002 2  1.94 0.288 1  0.10 1    4.8 3
  1.2 Vs at sea level (rail exit)          15.35  3.44 0.820  2.08 1  0.640  0.005 2  1.95 0.310 1  0.09 1    4.5 3

  DESIGN CRUISE, FULL EW SET, beside the 26E's design cruise (dyn26e.M_CRUISE, live):
  mode                                       26E      26E-LE     delta   closed form (LE)
  short period w_n, rad/s                 3.4350      3.5410   +0.1060   3.525
  short period zeta                       0.7105      0.7695   +0.0590   0.768
  CAP, 1/(g s^2)                          1.8499      1.9658   +0.1159   n/alpha 6.38 g/rad
  phugoid w_n, rad/s                      0.5523      0.5850   +0.0327   Lanchester 0.7750
  phugoid zeta                            0.0129      0.0078   -0.0051   0.066
  dutch roll w_n, rad/s                   1.9846      1.9958   +0.0112   1.718
  dutch roll zeta                         0.2302      0.2583   +0.0280   0.154
  roll mode tau_R, s                      0.1021      0.0916   -0.0105   -1/L_p 0.089
  spiral T_double, s                      6.3568      5.7161   -0.6407   divergent
  elevator per g, deg/g                 -17.8469    -19.1379   -1.2910   static + C_m_q terms
    longitudinal eigenvalues: -2.7248-2.2615j, -2.7248+2.2615j, -0.0046-0.5850j, -0.0046+0.5850j
    lateral eigenvalues:      -10.91497, -0.5155-1.9281j, -0.5155+1.9281j, +0.12126
  LEVELS at cruise (cat B): short period 1 (CAP 1.97 against the level-1 ceiling 3.6), phugoid 2
  (zeta 0.008 vs 0.04), dutch roll 1, roll 1, spiral 3 (T2 5.7 s vs 20). The 26E's: 1/2/1/1/3.
  Worst over all 5 fits x 3 points: sp 1, ph 3, dr 1 (lowest zeta 0.257, lowest w_n 1.92), roll
  1, spiral 3 (shortest T2 4.3 s). The 26E's findings stand: the phugoid is lightly damped
  (constant-power prop, low drag), the spiral diverges, and the CAP sits inside the cat-B
  level-1 band — all of them `fcs`'s to close (R-DYN-3, R-DYN-5).
  FAILURE STATED: the open-loop phugoid is UNSTABLE at 'masts removed (workshop swap), DOM on',
  1.2 Vs at the station (loiter turn) (zeta -0.0019, T_double 572 s): at 1.2 Vs on the EW polar
  the constant-power C_X_u term no longer covers the speed-stability loss; level 3. The 26E at
  its own points: lowest phugoid zeta +0.0025. `fcs` holds airspeed (R-DYN-LE-3).
  with layer 2's CD_TRIM_CRUISE 0.00249 added to the cruise C_D: phugoid zeta 0.0120 (vs
  0.0078), dutch roll zeta 0.2596 (vs 0.2583) — the trim drag damps both by a hair.

  THE CG QUESTION — the tail is a common part; where does the EW fit's CG sit, and what does it do?
  full EW set CG 25.28% MAC: +0.95% against the 26E's own full set (24.33%), -4.07% against the
  26E's envelope mid-point (29.35%) and -10.29% against the 26E's aft limit (35.57%). The EW fit
  flies where the 26E's FULL SET flew, not 10% ahead of it; it is ~10% MAC forward of the 26E's
  most-aft (salvage-gimbal, masts-off) fit, which the EW aircraft never visits.
  the LE airframe at cruise, CG moved           CG   w_sp   z_sp    CAP  L    de/g
  at its own design CG                      25.28%  3.541  0.769  1.966  1  -19.14
  at the 26E's full-set CG                  24.33%  3.598  0.759  2.029  1  -19.69
  at the 26E's aft limit                    35.57%  2.839  0.932  1.264  1  -12.98
  Moving the CG forward on a common tail raises C_m_alpha (more static margin), so w_sp and CAP
  rise and the elevator per g grows: from the 26E's aft limit to the EW design CG the short
  period goes 2.84 -> 3.54 rad/s, CAP 1.26 -> 1.97, elevator per g -12.98 -> -19.14 deg/g.
  Against the 26E's full set at ITS cruise the difference is the station and the inertia, not
  the CG: -1.29 deg/g. Steady elevator at cruise is layer 2's (-3.13 deg).

================================================================================================
4. PUSHER EFFECTS AT THE EW FIT — slipstream at the tail (A-39), thrust line, gyroscopics
================================================================================================
  case                              T N      a R_wake mm  q_w/q  f_span  eta_on  fins   26E eta_on
  rail exit, full power           108.3  0.282       368  2.446   39.3%   1.411   out   1.410
  design cruise, trim thrust       37.6  0.097       389  1.428   42.3%   1.063   out   1.074
    rail exit, full power        elevator trim -4.98 -> -2.76 deg (+2.22; 26E +2.47); x_np +11.09% MAC; w_sp 3.40 -> 4.24 rad/s
    design cruise, trim thrust   elevator trim -3.13 -> -2.15 deg (+0.98; 26E +1.13); x_np +3.53% MAC; w_sp 3.54 -> 3.85 rad/s
  The tail IS in the pusher's far wake at rail exit (an upper bound, no mixing), as on the 26E;
  the EW fit's step is +2.22 deg at 61.41 kg against the 26E's +2.47 at 61.57. The modes of
  section 3 are on the power-OFF tail.
  thrust line vs CG, 'full EW set: core, 2 mast gimbals, DOM': thrust 18 mm BELOW the CG; cruise
  thrust 37.6 N -> +0.10 deg of elevator, full power 99.8 N -> +0.27 deg; a full-power cut
  pitches at +1.7 deg/s^2 (I_yy 59.47); prop normal force +0.47% MAC on x_np, stabilising.
  thrust line vs CG, 'bare frame: core, masts and DOM all removed': thrust 20 mm BELOW the CG;
  cruise thrust 35.9 N -> +0.11 deg of elevator, full power 95.5 N -> +0.29 deg; a full-power
  cut pitches at +1.9 deg/s^2 (I_yy 57.45); prop normal force +0.46% MAC on x_np, stabilising.
  gyroscopics at cruise: 1887 rpm (pd26e.prop_rpm_at at 844 W shaft; 26E 2114) -> H 2.005 N m s
  (26E 2.246); 1 rad/s of pitch yaws with 2.01 Nm = 0.32 deg of sideslip to balance.
  R-DYN-LE-4 (the parent's R-DYN-4 at the EW fit): power-off -> full-power trim change below 2
  deg; predicted thrust line 0.29 (worst fit) + slipstream 2.22 = 2.51 deg -> OUTSIDE the
  budget.

================================================================================================
5. THE GIMBALS AS DISTURBANCES — layer 2's slew torque through the lateral plant (for `fcs`)
================================================================================================
  input: both gimbals slewing together, T_peak 0.454 Nm (sd.T_SLEW_PAIR; one gimbal 0.227),
  S-curve sin^2 ramp 250 ms to 3 rad/s (momentum per pod 28.4 g m^2/s = sd.H_SLEW), 0.27 s dwell
  for a 90 deg reposition (ASSUMED duty), mirror-image stop; open loop, 6 s, RK4 at 2 ms through
  the I_xz-primed lateral matrices.
  flight point                             V  psi pk beta pk  phi pk    r pk  r step  rudder aileron
                                         m/s     deg     deg     deg   deg/s   deg/s     deg     deg
  design cruise                        17.90  0.0102  0.0090  0.0043  0.0260  0.0282  0.1434  0.0192
  1.2 Vs at the station                16.52  0.0103  0.0090  0.0048  0.0260  0.0282  0.1683  0.0226
  1.2 Vs at sea level (rail exit)      15.35  0.0101  0.0088  0.0047  0.0259  0.0282  0.1683  0.0226
  cruise, ONE gimbal                   17.90  0.0051  0.0045  0.0022  0.0130  0.0141  0.0717  0.0096
  The slew is a 0.61 arcmin heading excursion at cruise and 0.61 arcmin at rail exit, held by
  0.143 / 0.168 deg of rudder (static, at the torque peak); the momentum alone steps the yaw
  rate by 0.028 deg/s on I_zz 115.2 kg m^2. The response is linear in torque (x2 torque ->
  2.0000x heading, asserted). Layer 2's larger input is the one-pod-broadside drag asymmetry,
  2.75 Nm = 0.87 deg of rudder at V_C — a steady yaw trim, not a transient. The gyroscopic
  couple of a slewing pod at the full-aileron roll rate (19.5 mNm) is 0.00292 deg of elevator.
  -> an `fcs` nuisance, not a handling case: R-DYN-LE-2 hands the numbers over as
  SLEW_DISTURBANCE. Nothing here concerns what the gimbals point at (D7).

================================================================================================
6. TURBULENCE AT THE STATION — Dryden RMS rates the autopilot must reject (for `fcs`)
================================================================================================
  MIL-F-8785C §3.7.2: the station at 1,000 m AGL = 3,281 ft is above the 2,000 ft floor of the
  medium/high-altitude form (isotropic, L 533 m), so the parent's spectra apply; the
  low-altitude form (L_w = h, below 1,000 ft) does not. Intensity: the parent's 'moderate' sigma
  1.54 m/s (ASSUMED); rates are linear in sigma, so a lower-station band of x1.25 is one
  multiplication. Open loop, rigid airframe, 3000 log-spaced frequencies.
  flight point                                 V  q_rms  p_rms  r_rms    n_z  theta    phi   deg/s, g, deg
  26E design cruise (live)                 20.05   2.80   2.59   3.21  0.491   4.82   5.17
  26E-LE design cruise                     17.90   3.23   2.60   3.41  0.550   5.37   5.14
  26E-LE 1.2 Vs at the station             16.52   7.80   2.56   3.27  0.508  12.33   4.64
  26E-LE 1.2 Vs at sea level               15.35   7.14   2.55   3.40  0.546  10.87   4.61
  26E-LE cruise, lower-station band x1.25  17.90   4.04   3.25   4.26
  q_rms 3.23 deg/s against the 26E's 2.80: the same sigma at a lower TAS is a larger gust angle
  (sigma/V 4.94 vs 4.41 deg) at the same n/alpha (6.38 g/rad: q is the same at both cruises),
  and the gust's time scale L/V lengthens. At 1.2 Vs the pitch response roughly doubles (q_rms
  7.80 deg/s): the short period and the gust band sit closer. The parent's gimbal line-of-sight
  residuals are not computed here: the EW fit has no camera, and what the masts point at is the
  integrator's (D7). The rates are for `fcs` (R-DYN-LE-3).

================================================================================================
7. ACTUATION — hinge moments at the 26E-LE's V_D 24.02 m/s EAS (26E 24.05); the 26E's servos CHECKED
================================================================================================
  thin-airfoil plain flap (dyn26e.hinge_moment, Glauert); local alpha: wing at CLmax 16.2 deg;
  tail trim at V_D on the worst EW fit 4.2 + gust 18.2 -> 15.4 deg (cap cl_max 1.0); fin gust at
  V_Cmax 28.6 deg. Deflections are layer 2's (sd26e.DA/DE/DR_MAX).
  surface                   HM@V_D HM@V_Cmax  DESIGN     26E   delta   governing   Nm
  aileron (per side)         4.121     3.338   4.121   4.132   -0.3%   V_D
  elevator (one surface)     5.741     4.650   5.741   5.756   -0.3%   V_D
  rudder (per fin)           3.445     3.327   3.445   3.452   -0.2%   V_D
  the hinge moments scale with q at V_D: (0.9987)^2 = 0.9974 of the 26E's, plus the tail's trim
  alpha on the EW envelope. Structural: aileron hinge ultimate 18.34 Nm (SF_HINGE 4.45) — `lam`.
  SURFACE RATES from the LE modes at 1.2 Vs SL (full throw in tau_R, T_sp/4, T_dr/4):
    aileron (per side)          214 deg/s (0.093 s) = 0.280 s/60 deg   (26E 214 deg/s)
    elevator (one surface)       33 deg/s (0.767 s) = 1.841 s/60 deg   (26E 34 deg/s)
    rudder (per fin)             29 deg/s (0.856 s) = 2.054 s/60 deg   (26E 29 deg/s)
  THE 26E'S SERVOS (dyn26e.ACT_PICKS) AT THE 26E-LE'S LOADS — linkage 1.0:1, factor 1.5:
  surface                  T_req Nm 26E T_req   servo class (26E's)         stall   MS T MS T 26E MS rate  n   pick_servo would
  aileron (per side)          6.182     6.198   UAV industrial, 150 g        9.00  +0.46    +0.45   +0.40  2   same
  elevator (one surface)      8.611     8.634   UAV industrial, 150 g        9.00  +0.05    +0.04   +8.21  1   same
  rudder (per fin)            5.167     5.178   UAV industrial, 150 g        9.00  +0.74    +0.74   +9.27  2   same
  -> the 26E's servos hold with least torque margin +0.05 (26E +0.04); not re-chosen: a common
  part. ACTUATION 0.850 kg = layer 1's row 'servos + linkages' 0.850 kg (-0.000; basis '26E
  build-up (cited)'); `mass` composes it.
  ACTUATION POWER (for `sys`): autopilot bandwidth 2.0 Hz (the parent's ASSUMED), moderate turbulence at the station, servo eta 0.35
  surface                   d_rms ddot_rms  HM_rms  P_mech P_el each   deg, deg/s, Nm, W
  aileron (per side)         1.57      6.7  0.1044   0.012      0.63
  elevator (one surface)     5.52      4.4  0.4260   0.033      0.69
  rudder (per fin)           9.62      7.7  0.4218   0.056      0.76
  average 3.5 W (idle 3.0; 26E 3.4 W), peak 150 W = 18.8 A at 8 V (the BEC sizing case); layer
  1's hotel row 'servo quiescent + BMS + telemetry' carries 5 W. R-DYN-SERVO-T stands at -40 C
  (class floor -20 C).

================================================================================================
8. DELTA AGAINST THE 26E — 26E live from fischer26e_dyn, 26E-LE from this file, cause
================================================================================================
  quantity                               26E (frozen)     26E-LE     delta   cause
  MTOW, kg                                     61.573     61.412    -0.161   pd, mass-matched
  I_xx, kg m^2                                 57.401     57.426    +0.025   swap; pods as point masses
  I_yy, kg m^2                                 59.885     59.468    -0.417   turret out, tray + module in
  I_zz, kg m^2                                115.666    115.243    -0.423   same; + 2 x sd.I_SLEW
  I_xz, kg m^2                                  3.719      4.041    +0.322   nose mass lower, CG aft
  design CG, % MAC                             24.33%     25.28%    +0.95%   pd.CG_CASES[0]
  cruise V TAS, m/s                            20.047     17.895    -2.151   station 1,500 m MSL
  short period w_n, rad/s                       3.435      3.541    +0.106   q, I_yy, CG
  short period zeta                             0.710      0.769    +0.059   
  CAP, 1/(g s^2)                                1.850      1.966    +0.116   n/alpha at the station
  elevator per g, deg/g                       -17.847    -19.138    -1.291   common tail
  phugoid zeta                                  0.013      0.008    -0.005   EW polar C_D
  dutch roll w_n, rad/s                         1.985      1.996    +0.011   q, I_zz
  dutch roll zeta                               0.230      0.258    +0.028   
  roll mode tau_R, s                            0.102      0.092    -0.011   I_xx, q
  spiral T_double, s                            6.357      5.716    -0.641   both divergent
  turbulence q_rms, deg/s                       2.802      3.232    +0.429   denser station
  turbulence p_rms, deg/s                       2.592      2.598    +0.006   
  turbulence r_rms, deg/s                       3.207      3.410    +0.203   
  power-on trim step at rail exit, deg          2.475      2.223    -0.252   A-39, EW mass
  gyroscopic H, N m s                           2.246      2.005    -0.241   cruise rpm
  slew yaw input, Nm                            0.000      0.454    +0.454   NEW (sd)
  slew heading excursion, deg                   0.000      0.010    +0.010   NEW, open loop
  aileron hinge moment, Nm                      4.132      4.121    -0.011   V_D lower
  elevator hinge moment, Nm                     5.756      5.741    -0.015   
  rudder hinge moment, Nm                       3.452      3.445    -0.008   
  least servo torque margin                     0.042      0.045    +0.003   same servos
  actuation mass, kg                            0.850      0.850    +0.000   common part
  actuation power avg, W                        3.419      3.485    +0.066   station turbulence
  actuation power peak, W                     150.000    150.000    +0.000   

================================================================================================
PARENT-API FINDING — what fischer26e_dyn binds internally, and the wrapper rebuilt here
================================================================================================
  1. fischer26e_dyn.inertia_elements(**fit): calls pd26e.mass_items(**fit): no rows argument.
     -> inertia_elements_rows(rows) rebuilt on _wing_strips/_rod_own/_plate_own/_block_own; the
     26E's rows reproduce INERTIA_FULL to 1e-9 (asserted).
  2. fischer26e_dyn.flight_point / long_derivs / lat_derivs: bind pd26e.drag_polar (turret +
  Starlink on) and MU_CR whenever rho != RHO_SL.
     -> wrappers call the parent and re-evaluate CD, CD_alpha, CX_u and C_n_r's wing term on
     pd.drag_polar at the station's mu; at the 26E's polar/mu they reproduce dyn26e.M_CRUISE
     (asserted).
  3. fischer26e_dyn.modes_at / power_pitch_coupling / power_on_trim / gyroscopic: bind
  INERTIA_BY_FIT (the 26E's six fits), M_CRUISE and MODES.
     -> modes_at_state(V, rho, m, cg, zcg, I) and the three pusher functions rebuilt on the
     parent's matrices, slipstream_at_tail and constants; the parent's interfaces (modes_at(V,
     rho, fit_i, cat), ['dz']) kept for fcs.
  4. fischer26e_dyn.surface_alpha_cases / hinge_cases / rate_requirements / actuation_power:
  bind sd26e.V_D, V_CMAX, CG_CASES, MODES[0][2], TURB_CRUISE, ACT_PICKS.
     -> hinge_cases(V_D, V_Cmax, cg_cases), rate_requirements(M12), actuation_power_at(M, turb,
     picks, hinge) on dyn26e.hinge_moment, SURFACES, dryden_w, _integrate; at the 26E's inputs
     they reproduce HINGE and ACT_POWER (asserted).
  5. fischer26e_dyn.turbulence_rates / dryden_w / dryden_p: bind L_DRYDEN (1,750 ft) by default
  argument.
     -> used as-is: the station is inside MIL-F-8785C's medium/high-altitude band (section 6
     states the floor).

================================================================================================
UPSTREAM FINDING
================================================================================================
  1. fischer26e_pd.py (via fischer26ele_pd.MASS_ITEMS row 'servos + linkages') — servo row
  station x 2.620 m: the distributed element CG sits +0.43% MAC from layer 1's row CG on the
  full EW set (26E: +0.43%, the parent's finding); within the parent's 0.5% tolerance: True. Not
  edited (frozen); `mass` composes it.
  No number in layers 1-2 is contradicted by this file: the static rudder for the slew pair
  (0.143 deg at the station's cruise q) reproduces layer 2's sd.DR_SLEW_PAIR_DEG (0.143 at
  sea-level V_C) because the EAS construction carries the same q (asserted).

================================================================================================
REQUIREMENTS ISSUED BY THIS MODULE (R-DYN-LE-n) — each with its acceptance number
================================================================================================
  R-DYN-LE-1   Swing test on the built 26E-LE in the full EW set: I_yy and I_zz within 10%, I_xx
              within 15% of 59.47 / 115.24 / 57.43 kg m^2 (I_xz +4.04); else sections 2-3 re-run
              on the measured set. The 26E's swing test (R-DYN-1) does not transfer: the nose
              mass is different.
  R-DYN-LE-2   `fcs` carries SLEW_DISTURBANCE: a 0.454 Nm yaw pulse (250 ms sin^2 ramps, 3
              rad/s) gives 0.61 arcmin heading open loop at cruise, 0.61 at rail exit;
              acceptance: closed-loop heading excursion <= 1.2 arcmin and rudder <= 1.68 deg per
              slew at every point, measured by a slew-reaction test on the airframe (rate
              table).
  R-DYN-LE-3   `fcs` yaw damper and attitude hold at the station: open-loop dutch roll zeta
              0.258 (lowest 0.257 over fits/points), spiral T_double 5.7 s; acceptance:
              closed-loop dutch roll zeta >= 0.08, no bank divergence in 60 s hands-off, and RMS
              attitude in moderate turbulence (q_rms 3.23, p_rms 2.60, r_rms 3.41 deg/s open
              loop) below the open-loop 5.37 / 5.14 deg by >= 10 dB.
  R-DYN-LE-4   Power-on/off trim test at rail-exit speed, EW fit: trim change < 2 deg of
              elevator (predicted 2.51 deg: thrust line 0.29 worst fit + slipstream upper bound
              2.22, eta_t on 1.41) — the prediction is OUTSIDE the budget, as the 26E's was
              (2.95 deg); the slipstream term is a no-mixing upper bound and the test decides;
              `fcs` carries the step either way.
  R-DYN-LE-5   The 26E's servos are common parts: each holds >= 1.5 x its 26E-LE design hinge
              moment (aileron 4.12, elevator 5.74, rudder 3.44 Nm; least margin +0.05) and
              reaches 60 deg in <= 1.5 x its class time at -40 C after a 2 h soak
              (R-DYN-SERVO-T); actuation 0.850 kg, 3.5 W avg / 150 W peak to `sys`.
  R-DYN-LE-6   Aileron hinge moment measured on the built wing at the 26E-LE's V_D 24.02 m/s
              EAS: 60%-100% of 4.12 Nm (the 26E's R-DYN-HM-1 at the new V_D).
  R-DYN-LE-7   C_n_beta 0.0707 and C_l_beta -0.0488 identified in flight at 1.2 Vs and V_C at
              the EW fit to 25% (the 26E's R-DYN-2 on the derivative; the fins, pod and wing are
              common, the CG is not).
  The 26E's R-DYN-3 (yaw damper), R-DYN-5 (dihedral or bank hold) and R-DYN-SERVO-T stand on the
  common parts; R-DYN-GIM-1/-2 (the turret's stabilisation) are RETIRED with the turret and have
  no EW successor here (D7).

  selfcheck: 274 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * forward pack module as a 262 x 262 x 70 mm block, closure panel a 262 mm disc, cluster
  harness a 1.37 m rod, SDR core and pack mounting as points
      the own-inertia rules for the swap's rows; `loft` and the swing test (R-DYN-LE-1) replace
      them
  * the parent's element rules for the common rows (chord-proportional wing, booms at Z_WING,
  fins on Z_TAIL, pod shell, pack block, servo stations)
      inherited; the parent's R-DYN-1 swing test replaces them
  * slew duty: a 90 deg reposition at 3 rad/s with sin^2 torque ramps of 250 ms (layer 2's
  ramp), open loop for 6 s
      a mechanical duty cycle for the disturbance, not a steering law; the gimbal's controller
      sets the real profile
  * turbulence intensity: the parent's 'moderate' sigma 1.54 m/s at the station, with a x1.25
  lower-altitude band
      MIL-F-8785C fig. 7 gives a larger sigma nearer the ground at the same exceedance; `fcs`
      picks
  * the parent's handbook factors (K_WB_CMQ 1.1, K2K1 0.9, POD_VOL_FILL 0.65, K_ADVERSE_YAW
  -0.2, TAU_E 0.55, TAU_R 0.5, CX_U_POWER -3)
      inherited unchanged; R-DYN-LE-7 identifies the lateral ones in flight
  * the parent's actuation constants (linkage 1.0:1, SF 1.5, eta 0.35, class table, autopilot 2
  Hz, bus 8 V)
      inherited; the servos are the 26E's and are checked, not re-chosen
  * the parent's pusher constants (Z_THRUST 0.02 m, CN_ALPHA_PROP 0.1, bell 0.6 x 0.053 m) and
  pd26e.prop_rpm_at's advance ratio
      inherited; `prop` and `install` own the disc and the motor
  * power-on trim budget 2 deg (the parent's R-DYN-4 decision)
      inherited as R-DYN-LE-4

================================================================================================
NOT IN THIS MODULE — the next ones
================================================================================================
  - the closed loops on these plants, the notch on the wing mode, the slew rejection (fcs)
  - the composed statement with this file's inertia rows and the 26E's servos (mass)
  - the flutter of the frozen wing at the new V_D with the pods as point masses (flutter)
  - the servo bus and the actuation power in the electrical load (sys)
  - anything the gimbals point at, how well, or when (the integrator's — D7)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
