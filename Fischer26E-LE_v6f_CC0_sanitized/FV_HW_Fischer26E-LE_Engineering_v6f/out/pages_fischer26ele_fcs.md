<a id="fischer26ele-fcs"></a>
<!-- page: /chapters/fischer26ele-flight-control.html | slug: fischer26ele-flight-control -->

```yaml
id: "F.LE-FCS"
title: Fischer 26E-LE — Flight Control (the 26E's law on the EW plants)
cluster: FISCHER26
source: /chapters/fischer26ele-flight-control.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-FCS"]
related: ["F.7LE", "F.7A", "F.BLE", "F.M-FCS"]
influences: ["F.LE-PD", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Flight Control (the 26E's law on the EW plants)

*Source page:* `/chapters/fischer26ele-flight-control.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-FCS

*Summary:* The 26E's flight-control law (`fischer26e_fcs.GAINS`) run unchanged on the 26E-LE's plants at 1,500 m MSL: every CG fit at cruise, 1.2 Vs and rail exit, plus the icing floor. A MIL-F-9490D margin table, closed-loop poles and the dutch roll, the structural criterion on flutter's band, the scheduled-gain re-tune it forces, gimbal slew as a closed-loop disturbance, altitude hold at 1,000 m AGL over ridges, and the reversion cases (lost C2 with no second link, GNSS loss, icing air-data loss, motor-out glide). Computed by `fischer26ele_fcs.py`; this page is generated from it. Siblings found: dyn, flutter, sys, env, prop, rec, pay; missing: none.

> **KEY TAKEAWAY:** The 26E's law closes on the 26E-LE with every rigid margin met — worst **48.0 deg / 8.0 dB** over 16 conditions (26E 48.2 deg / 7.4 dB) — and every closed-loop pole stable (all stable; dutch roll zeta 0.682 against the 26E's 0.653). One thing fails as flown: the **pitch inner loop's structural peak reaches -7.11 dB** at fit4 rail exit against the -8 dB criterion, because the q schedule lifts the surface gain at slow points while the five fits' rigid pitch gain barely differs (the 26E's fit table, down to x0.56, has no counterpart here). The re-tune is one scalar, **x0.902 on the pitch scheduled gain** (roll x1.000); it costs the pitch inner loop 9.8% of its gain. The roll law rests on the GVT as on the 26E: on flutter's own un-measured band its peak is -5.4 dB. The gimbal slew, a yaw torque of 0.454 N m, moves the heading 0.53 arcmin in the closed loop and the loop tolerates **1,084x** that torque (limited by rudder travel left after the one-pod-broadside trim). At 1,000 m AGL the worst reactive ridge leaves 629 m, 216 m above rec's upset floor; climb costs 0.280 Wh/m. A lost C2 link with no second path brings the aircraft home on 470 Wh against 333 Wh needed (1.4x), and a motor-out glide reaches 9.4 km to rec's floor. TRL 2: nothing here has been flown.

### 1. Plants and the law

Plants are fischer26ele_dyn's derivatives and inertia through the 26E's own `plant()` (bound to the LE `dyn` for the call), 16 conditions: fits 0 to 4 at cruise (17.90 m/s TAS), 1.2 Vs and rail exit, plus the icing floor. With the 26E's own plants the build reproduces `fcs26e.MARGINS` to 1e-09 (selfcheck). The law is unchanged: K_q 0.6056, notch sets as designed on the 26E, surface gains scheduled on q about the 26E's datum 169.9 Pa.

### 2. MIL-F-9490D margins (worst over conditions)

Rigid loops need 6 dB and 45 deg; the structural criterion needs 8 dB over the mode anywhere in its band. Structural peak of the inner rate loop, worst over band positions, dB:

| Condition | pitch as flown | x needed | roll as flown | x needed | pitch re-tuned | roll re-tuned |
|---|---:|---:|---:|---:|---:|---:|
| fit0 cruise | -8.40 | 1.000 | -9.79 | 1.000 | -9.29 | -9.79 |
| fit0 1.2Vs stn | -7.69 | 0.965 | -9.14 | 1.000 | -8.59 | -9.14 |
| fit0 rail exit | -7.81 | 0.978 | -9.75 | 1.000 | -8.70 | -9.75 |
| fit1 cruise | -8.45 | 1.000 | -9.77 | 1.000 | -9.35 | -9.77 |
| fit1 1.2Vs stn | -7.75 | 0.971 | -9.12 | 1.000 | -8.64 | -9.12 |
| fit1 rail exit | -7.65 | 0.960 | -9.73 | 1.000 | -8.54 | -9.73 |
| fit2 cruise | -8.65 | 1.000 | -9.79 | 1.000 | -9.55 | -9.79 |
| fit2 1.2Vs stn | -7.95 | 0.994 | -9.13 | 1.000 | -8.84 | -9.13 |
| fit2 rail exit | -7.84 | 0.981 | -9.75 | 1.000 | -8.73 | -9.75 |
| fit3 cruise | -8.71 | 1.000 | -9.77 | 1.000 | -9.60 | -9.77 |
| fit3 1.2Vs stn | -8.00 | 1.000 | -9.12 | 1.000 | -8.90 | -9.12 |
| fit3 rail exit | -7.89 | 0.987 | -9.73 | 1.000 | -8.78 | -9.73 |
| fit4 cruise | -7.88 | 0.986 | -9.77 | 1.000 | -8.77 | -9.77 |
| fit4 1.2Vs stn | -7.17 | 0.909 | -9.11 | 1.000 | -8.07 | -9.11 |
| fit4 rail exit | -7.11 | 0.902 | -9.72 | 1.000 | -8.00 | -9.72 |
| fit0 icing floor | -9.24 | 1.000 | -10.58 | 1.000 | -10.14 | -10.58 |

Re-tune: pitch scheduled gain x0.902, roll x1.000; re-tuned worst pitch -8.00 dB, roll -9.11 dB: met. The mode is placed at flutter's centres (wing 6.994 Hz, tail heave 5.386 Hz).

| Loop | 26E PM deg | 26E GM dB | LE PM deg | LE GM up dB | LE GM down dB | wc rad/s | worst at |
|---|---:|---:|---:|---:|---:|---:|---|
| q_rev | 99.2 | 12.7 | 104.4 | 12.8 | 50.3 | 1.37 | fit3 rail exit |
| Ve | 69.1 | 21.2 | 71.0 | 23.0 | - | 0.60 | fit0 icing floor |
| theta | 64.0 | 15.6 | 69.7 | 16.4 | - | 1.18 | fit1 rail exit |
| h | 88.9 | 12.2 | 109.8 | 14.1 | - | 0.16 | fit0 icing floor |
| V | 78.0 | 27.7 | 77.3 | 28.1 | - | 0.22 | fit0 rail exit |
| e_all | 62.8 | 9.8 | 69.4 | 10.7 | 29.7 | 3.78 | fit0 rail exit |
| r | 135.8 | 26.0 | 150.2 | 26.3 | - | 2.20 | fit0 icing floor |
| p | 106.1 | 11.1 | 124.0 | 12.1 | - | 4.03 | fit4 1.2Vs stn |
| phi | 94.1 | 11.2 | 94.0 | 12.1 | - | 1.62 | fit0 icing floor |
| chi | 48.2 | 11.3 | 48.0 | 11.1 | - | 0.42 | fit0 rail exit |
| a_all | 57.4 | 7.4 | 66.4 | 8.0 | 18.9 | 8.09 | fit4 1.2Vs stn |
| r_all | 76.1 | 25.9 | 74.8 | 26.2 | - | 2.01 | fit0 rail exit |

### 3. Closed-loop poles and the dutch roll

| Condition | max Re 1/s | as flown | dr wn rad/s | dr zeta closed | zeta open |
|---|---:|---:|---:|---:|---:|
| fit0 cruise | -0.05539 | -0.05561 | 1.94 | 0.754 | 0.258 |
| fit0 1.2Vs stn | -0.06039 | -0.06081 | 1.95 | 0.795 | 0.291 |
| fit0 rail exit | -0.06301 | -0.06368 | 2.00 | 0.776 | 0.314 |
| fit1 cruise | -0.05471 | -0.05491 | 1.97 | 0.751 | 0.258 |
| fit1 1.2Vs stn | -0.05925 | -0.05962 | 1.97 | 0.792 | 0.290 |
| fit1 rail exit | -0.06079 | -0.06131 | 2.03 | 0.774 | 0.313 |
| fit2 cruise | -0.05517 | -0.05539 | 1.95 | 0.753 | 0.258 |
| fit2 1.2Vs stn | -0.06000 | -0.06042 | 1.95 | 0.794 | 0.290 |
| fit2 rail exit | -0.06171 | -0.06230 | 2.01 | 0.775 | 0.313 |
| fit3 cruise | -0.05451 | -0.05471 | 1.97 | 0.750 | 0.258 |
| fit3 1.2Vs stn | -0.05890 | -0.05927 | 1.97 | 0.791 | 0.290 |
| fit3 rail exit | -0.06034 | -0.06085 | 2.03 | 0.773 | 0.313 |
| fit4 cruise | -0.05419 | -0.05435 | 1.98 | 0.751 | 0.257 |
| fit4 1.2Vs stn | -0.05841 | -0.05872 | 1.98 | 0.791 | 0.288 |
| fit4 rail exit | -0.05983 | -0.06024 | 2.04 | 0.773 | 0.310 |
| fit0 icing floor | -0.05188 | -0.05200 | 1.99 | 0.682 | 0.229 |

Closed loop: **ALL STABLE**; the rightmost root is -0.05188 1/s (26E -0.05011). Dutch roll zeta >= 0.682 (open loop 0.229), wn >= 1.94 rad/s.

### 4. Notches, the GVT pin and the ASE ceiling

The notch sets are the 26E's. Phase cost at the rigid crossover: pitch -9.6 deg, roll -14.0 deg. The wing notch centre sits +0.033 Hz from flutter's centre and flutter's band is +0.088 Hz wider than the 26E's. Roll-rate crossover 4.03 rad/s (26E 5.70) against sys's ceiling 6.77 rad/s and sys's band 1.00-6.07 rad/s (inside; floor MIL-F-8785C Level 1 Cat C, by analogy); the bounded quantity is the roll gain: structural-ceiling K_p x1.137 the flown K_p, and a 1.5% K_p loss removes the crossing; pitch crossover 2.37 rad/s (26E 3.58). Inner gain ceilings from the structural criterion: K_q 0.5465 (law 0.6056), K_p 0.5917 (law 0.5205).

### 5. Gimbal slew as a closed-loop disturbance

Both gimbals slewing together at sd.T_SLEW_PAIR = 0.454 N m, applied as a yaw torque on the closed lateral model (exact zero-order hold; linearity checked at 2x: ratio 2.000). Open loop at cruise the heading moves 0.61 arcmin; dyn's own integration gives 0.61 arcmin.

| Condition | psi arcmin | rudder deg | aileron deg | rudder rate deg/s | x torque to rudder travel | x to rudder rate | x to aileron rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| fit0 cruise | 0.533 | 0.0188 | 0.0041 | 0.174 | 1,285 | 1,720 | 12,522 |
| fit0 1.2Vs stn | 0.548 | 0.0211 | 0.0053 | 0.204 | 1,144 | 1,469 | 9,622 |
| fit0 rail exit | 0.543 | 0.0210 | 0.0054 | 0.203 | 1,150 | 1,477 | 9,375 |
| fit4 cruise | 0.546 | 0.0198 | 0.0041 | 0.181 | 1,219 | 1,653 | 12,393 |
| fit4 1.2Vs stn | 0.563 | 0.0223 | 0.0053 | 0.213 | 1,084 | 1,411 | 9,521 |
| fit4 rail exit | 0.557 | 0.0222 | 0.0054 | 0.211 | 1,089 | 1,419 | 9,283 |

**SLEW_MARGIN = 1,084**, limited by rudder travel left after the one-pod-broadside trim at fit4 1.2Vs stn: the loop tolerates a pair torque of 492.2 N m (52032 rad/s^2, 3252.0 rad/s at the same ramp).

### 6. Altitude hold at 1,000 m AGL over ridges

Full-throttle climb 1.85 m/s, 0.280 Wh per metre of climb at cruise. Reactive ridge crossing (500 m ridge), rec's upset floor 413 m AGL:

| Flank | AGL lost m | AGL minimum m | above floor m | climb time s | climb energy Wh |
|---|---:|---:|---:|---:|---:|
| 5% | 0 | 1000 | +587 | 270 | 139.8 |
| 10% | 0 | 1000 | +587 | 270 | 139.8 |
| 20% | 242 | 758 | +346 | 270 | 139.8 |
| 40% | 371 | 629 | +216 | 270 | 139.8 |

### 7. Reversion

Lost C2 with no Starlink: reserve 470 Wh against 333 Wh to home from the station (1.4x) and 4358 Wh from the C2 range edge, at the 10 m/s design headwind after a 120 s loiter. GNSS loss: dead-reckoning drift 100 m/min (26E 102). Motor-out glide 9.4 km to rec's floor; home is 8 km away: reachable by glide alone. The gimbal stow line completes in 1.30 s against rec's 1.5 s window.

### 8. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| worst phase margin, all loops, all conditions, deg | 48.25 | 48.00 | -0.25 | 6 conditions on the 26E; 16 here (every fit, three points, icing floor) |
| worst gain margin, all loops, all conditions, dB | 7.380 | 7.962 | +0.582 | the same loops, the same law; the scheduled pitch gain is the only change |
| pitch scheduled-gain factor (fit table) | 0.560 | 0.902 | +0.342 | 26E: its lightest fit's factor; 26E-LE: the structural criterion's factor on the worst plant |
| roll scheduled-gain factor (fit table) | 0.998 | 1.000 | +0.002 | roll structural peak holds on the post-GVT band without a change |
| worst structural peak, pitch loop, as flown, dB | -8.000 | -7.108 | +0.892 | GM_STRUCT needs -8 dB: the LE plants' inner loop sits higher before the re-tune |
| worst structural peak, roll loop, as flown, dB | -8.000 | -9.114 | -1.114 | on the post-GVT band the law claims |
| inner pitch gain ceiling on the plants (x the law's K_q) | 1.000 | 0.902 | -0.098 | ceiling the 26E's own notch search would return on the LE plants, over the law's gain |
| closed-loop worst real part, all conditions, 1/s | -0.0501 | -0.0519 | -0.0018 | every loop closed, both axes |
| dutch roll closed-loop zeta, worst | 0.653 | 0.682 | +0.029 | yaw damper unchanged |
| dutch roll closed-loop wn, lowest, rad/s | 1.814 | 1.939 | +0.125 | open-loop frequency moves with q and the fit |
| pitch-rate loop crossover, design plant, rad/s | 3.578 | 2.374 | -1.203 | same K_q; the pitch scheduled gain x0.902 |
| roll-rate loop crossover, design plant, rad/s | 5.697 | 4.028 | -1.669 | same K_p; the LE's rigid roll gain -10.8% on the 26E's; sys ceiling 6.77 rad/s (26E 6.77) |
| notch phase cost, pitch inner loop, deg | -14.41 | -9.59 | +4.83 | the 26E's notch set at the LE crossover |
| notch phase cost, roll inner loop, deg | -19.40 | -13.97 | +5.43 | the 26E's notch set at the LE crossover |
| wing mode, flutter notch centre, Hz | 6.961 | 6.994 | +0.033 | flutter (26E-LE); the notch stays at the 26E's |
| wing mode, flutter notch band width, Hz | 2.485 | 2.573 | +0.088 | skin band + 2 x GVT tolerance |
| GVT pin on the wing mode, +/- Hz | 0.806 | 0.848 | +0.041 | how closely the GVT must locate the mode for the fixed notch to hold |
| GVT pin on the tail heave mode, +/- Hz | 0.539 | 0.539 | +0.000 | same notch, LE plants |
| heading excursion from a gimbal slew, closed loop, arcmin | 0.000 | 0.533 | +0.533 | 26E: no repositioned masts, no slew torque; here sd.T_SLEW_PAIR at cruise |
| altitude-loop ramp error at max climb, m | 34.10 | 44.99 | +10.89 | roc / K_v: the law's K_v, the LE's climb rate |
| station height, m AGL | 3,200.0 | 1,000.0 | -2,200.0 | layer 1 |
| ridge / AGL fraction (500 m ridge) | 0.156 | 0.500 | +0.344 | the same ridge is a larger part of the height |
| worst reactive ridge AGL loss / AGL | 0.118 | 0.371 | +0.253 | climb rate against the flank |
| full-throttle RoC at the station, m/s | 1.956 | 1.849 | -0.106 | prop.wot_point_le (BEMT + motor, full throttle) |
| Wh per metre of climb at cruise, Wh/m | 0.279 | 0.280 | +0.000 | prop trim map at the LE mass |
| energy to home from the C2 range edge, design headwind, Wh | 5,759.0 | 4,357.9 | -1,401.1 | like for like: sys's C2 range (26E / 26E-LE), loiter first, no second link |
| reserve over energy-to-home from the C2 edge | 0.089 | 0.108 | +0.019 | the reserve at the end of the sortie against the energy home |
| motor-out glide reach to rec's floor, km | 41.56 | 9.43 | -32.13 | from the station height down to rec's upset floor |

### 9. Requirements issued (R-fcs-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-fcs-LE-1** | Broken-loop sweeps (chirp at each actuator and outer command) in HIL and in flight at the 16 conditions of section 1 (cruise, 1.2 Vs, rail exit, icing floor; fits 0 and 4 at least); acceptance >= 6 dB / 45 deg on every loop, measured; the model's worst are 48.0 deg / 8.0 dB. Roll-rate loop: the measured K_p shall sit at or below the structural ceiling (the model gives x1.137 the flown K_p as headroom) and the measured max|L| over 3-5 rad/s shall exceed 1 (the model leaves 1.5% of K_p before the crossing is lost); the crossover is reported, not graded, inside the sys band (R-sys-LE-10). |
| **R-fcs-LE-2** | GVT on the built 26E-LE airframe (masts, DOM and forward module fitted): inner-loop gain <= -8 dB over each measured mode with the notches in; the wing mode located within +/- 0.85 Hz of the notch centre 6.96 Hz and the tail-heave mode within +/- 0.54 Hz (the whole band) of 5.39 Hz; flutter's centre is 6.994 Hz (+0.033 Hz from the notch). The roll law rests on this GVT: on flutter's un-measured band the roll loop's structural peak is -5.4 dB. |
| **R-fcs-LE-3** | Gain table loaded in the autopilot: pitch surface gain K_q x (q_ref / q) x 0.902 for every fit (the five fits' rigid pitch gain spans x0.97-x1.06, roll x1.00-x1.00); measured rate-loop gain within 1 dB of the table at cruise and at rail exit. |
| **R-fcs-LE-4** | Gimbal slew in the loop (R-SD-LE-9): both masts slewing together at sd.T_SLEW_PAIR (0.454 N m) in HIL and on the aircraft: heading excursion <= 0.6 arcmin, rudder <= 0.02 deg, rudder rate <= 0.2 deg/s; SLEW_MARGIN >= 1 measured (model 1084, limited by rudder travel left after the one-pod-broadside trim). |
| **R-fcs-LE-5** | Terrain-following over a surveyed ridge at 1,000 m AGL: AGL minimum on the 40% flank >= 629 m reactive (rec's upset floor 413 m); Wh per metre from the pack log within 15% of 0.280 Wh/m. |
| **R-fcs-LE-6** | Lost C2 on a single link (no second path): energy-to-home logic in HIL with wind; the reserve (470 Wh) covers the 8 km home leg after the 120 s loiter at the 10 m/s design headwind with 1.4x to spare (333 Wh needed); lost-link flight test from 5 km behind the FLOT. |
| **R-fcs-LE-7** | GNSS-denied flight of 15 min: dead-reckoning drift within 2995 m (2-sigma, 100 m/min). |
| **R-fcs-LE-8** | Ice-flag input and the airspeed-command limiter in HIL: the law holds >= 19.71 m/s TAS within 0.5 m/s from the flag; exit flown inside env's 19 min; heated pitot >= 13.2 W (sys budgets 14.0 W). |
| **R-fcs-LE-9** | Motor-out glide and deployment arming on rec's floors in HIL: glide reach 9.4 km still air from 1,000 m AGL to 413 m (the wind-corrected reach circle holds the recovery point); the 234 s climb-out below the upset floor accepted by `ops`. |
| **R-fcs-LE-10** | Gimbal stow interlock before deployment (R-SD-LE-11), hardware: the deployment-stow line completes in <= 1.30 s against rec's 1.5 s window (0.20 s margin), release inhibited until both stow switches read az aft, el 0; tested with the crew key out and in. |
| **R-fcs-LE-11** | The 26E's R-FCS-3 (servo latency), R-FCS-4 (bank hold, rate-only reversion), R-FCS-10 (software assurance) and R-FCS-12 (arming) stand on the common parts; R-FCS-8 (turret stabilisation loop) is retired with the turret. |

### 10. Findings

PARENT-API FINDING (the frozen parent binds module globals; wrappers here, parent not edited):

| File | Function | Binds | Wrapper |
|---|---|---|---|
| `fischer26e_fcs.py` | `plant(fit_i, pt_j)` | binds the module global `dyn` (and HAVE_POWER_ON, Q_REF, S_REF, MAC, B_SPAN) | plant_on(dyn_mod, ...): rebinds fcs26e.dyn for the call in try/finally; identity with fischer26e_dyn exact |
| `fischer26e_fcs.py` | `build_long / build_lat` | default the structural mode to the 26E's F_TAIL_HZ / F_WING_HZ module globals | build_le(): passes f_mode_hz = flutter's 26E-LE centre explicitly; fmode=None gives the parent's |
| `fischer26e_fcs.py` | `margin_table, closed_loop, notch_ceiling, notch_study, struct_peak_db` | iterate / default to the module globals PLANTS, P_REF, GAINS and the 26E bands | margin_table_le / closed_loop_le / struct_peak_le / notch_study_le / inner_gain_ceiling take the plant list |
| `fischer26e_fcs.py` | `climb_at, wh_per_metre, ridge_case, energy_to_home, lost_link, motor_out, air_data_loss, icing_envelope, deployment_arming` | bind pd26e, the 26E prop and env, MTOW, H_AGL, CLIMB_DESIGN, RIDGES, V_CRUISE_TAS as globals | climb_generic / wh_generic / ridge_generic / energy_to_home_le / *_le take the module, mass and sources; each reproduces the parent's figure with the 26E arguments (selfcheck) |
| `fischer26e_fcs.py` | `margins(tf)` | its rigid-crossover filter and W_GRID cluster use the 26E's F_WING_HZ / F_TAIL_HZ | used as is: the grid's 0.6-1.4 x clusters contain the 26E-LE's modes (asserted in selfcheck) |

UPSTREAM FINDING (this layer's figure against another layer's; not re-adjudicated):

| Symbol | Theirs | Here | What differs |
|---|---:|---:|---|
| sys.WC_MAX_OK_LE | 6.071 | 6.305 | sys's one-mode roll crossover at the structural margin (continuous notch search, post-GVT band), against this file's crossover at its structural gain ceiling on the full model with the law's notch; the law flies below both |
| sys.ROLL_RULE_MET_LE | 0.0000 | 0.0000 | the parent's roll-rate crossover rule (crossover >= 2 x break): sys's verdict against the flown law's (0 = not met) |
| sys.ROLL_BAND_OK_LE | 1.000 | 1.000 | the handling band [Level 1 floor, ceiling]: sys's band is non-empty; the flown law's crossover is inside it |
| sys.ROLL_TAU_LE_S | 0.0914 | 0.0916 | sys's placeholder against dyn's live figure |
| sys.I_XX_LE | 57.42 | 57.43 | sys's placeholder against dyn's live figure |
| pd.MISSION['roc'] (m/s) | 1.839 | 1.849 | layer 1's mission climb rate against prop's full-throttle BEMT/motor RoC at the station |
| rec.H_MIN_UPSET (m AGL) | 412.81 | 629.18 | the upset floor against the AGL the worst reactive ridge leaves: margin 216 m |

### 11. Assumptions

- the fit schedule keeps the 26E's rule (equalise the rigid DC gain) but no per-fit table is needed: the five LE fits span a few percent: the table entry is one scalar per axis, floored to three decimals (FIT_E_RESOLUTION)
- the 26E's q schedule datum (Q_REF) is kept: the law is unchanged: the 26E-LE's cruise q is within a percent of it
- the structural criterion is held with the mode anywhere in the claimed band (low edge, centre, high edge) on every plant, as the parent's search does: N_MODE_POS positions per band, parent's value
- the roll band is the post-GVT band (+/- GVT_TOL of flutter's centre) iff the parent's roll law rests on it: same rule as the 26E (R-FCS-2); flutter's un-measured band is printed beside it
- the icing-floor plant uses dyn's clean derivatives at R-ENV-7's speed: iced derivatives are not modelled, as the 26E
- the slew is the 90 deg accelerate / dwell / decelerate of dyn, both masts together, S-curve ramp from sd: dyn's ASSUMED duty; the response is linear in torque (asserted), so SLEW_MARGIN scales
- slew limits: servo no-load rate (60 / servo transit time, dyn.ACT_PICKS), sd26e's DR_MAX / DA_MAX travel with sd's one-pod-broadside rudder already spent: no load rate-derating; a rate limit at load would lower the margin
- SLEW_ALPHA_MAX is the per-gimbal angular acceleration at the tolerated torque (sd.ALPHA_SLEW x the margin): same ramp time, so the tolerated rate scales with it
- lost link: the aircraft returns to the launch / GCS site, layer 1's one-way TRANSIT_KM, after a loiter; the second link does not exist: loiter and winds are the parent's; the C2 edge case at sys.C2_RANGE_FADE_M is printed
- the end-of-sortie energy is the reserve fraction of layer 1's usable energy: RESERVE_FRAC of pd
- GNSS loss uses the parent's dead-reckoning error sources at the 26E-LE's TAS: parent's ASSUMED sources
- pitot icing catch and the stall floor rule are the parent's, with env's 26E-LE pitot and iced stall: env owns the numbers

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3: FLIGHT CONTROL (the 26E's law on the 26E-LE's plants)
================================================================================================

  Layer-3 siblings (guarded imports):
    dyn     found        state matrices, derivatives, inertia per fit, servos, slew torque
    flutter found        first wing / tail modes and the notch band
    sys     found        ASE crossover ceiling, C2 range, roll rule
    env     found        R-ENV-7 floor, pitot icing, glide
    prop    found        full-throttle climb, trim power (BEMT + motor)
    rec     found        upset and level deployment floors, stow time
    pay     found        hardware interlock table (stow before deployment)
  found: dyn, flutter, sys, env, prop, rec, pay

  The 26E-LE: 61.41 kg (26E 61.57), station 1,500 m MSL = 1,000 m AGL, cruise 17.90 m/s TAS,
  1057 W at the pack. The law is `fischer26e_fcs.GAINS`: K_q 0.6056, K_p 0.5205, K_r 0.7841,
  notch sets as designed on the 26E (pitch 2, roll 1), surface gains scheduled on q (datum 169.9
  Pa, the 26E's) and on the fit. Nothing is re-designed.

================================================================================================
1. THE PLANTS — fischer26ele_dyn's derivatives and inertia through fcs26e.plant() (16 conditions)
================================================================================================
   # condition                 V m/s    q Pa q_ref/q    k_e    k_a  sp wn  sp z  dr wn  dr z
   1 fit0 cruise               17.90   169.4   1.003  1.761  2.078   3.54  0.77   2.00  0.26
   2 fit0 1.2Vs stn            16.52   144.4   1.177  1.628  1.914   3.29  0.77   1.92  0.29
   3 fit0 rail exit *          15.35   144.4   1.177  1.603  1.779   3.40  0.80   1.93  0.31
   4 fit1 cruise               17.90   169.4   1.003  1.750  2.078   3.59  0.77   2.01  0.26
   5 fit1 1.2Vs stn            16.52   144.4   1.177  1.617  1.914   3.34  0.77   1.93  0.29
   6 fit1 rail exit            15.35   144.4   1.177  1.635  1.779   3.45  0.80   1.95  0.31
   7 fit2 cruise               17.90   169.4   1.003  1.710  2.078   3.61  0.76   2.00  0.26
   8 fit2 1.2Vs stn            16.52   144.4   1.177  1.580  1.915   3.36  0.76   1.93  0.29
   9 fit2 rail exit            15.35   144.4   1.177  1.600  1.779   3.47  0.79   1.94  0.31
  10 fit3 cruise               17.90   169.4   1.003  1.699  2.078   3.67  0.76   2.02  0.26
  11 fit3 1.2Vs stn            16.52   144.4   1.177  1.571  1.914   3.41  0.76   1.94  0.29
  12 fit3 rail exit            15.35   144.4   1.177  1.591  1.779   3.52  0.79   1.95  0.31
  13 fit4 cruise               17.90   169.4   1.003  1.869  2.079   3.57  0.79   2.02  0.26
  14 fit4 1.2Vs stn            16.52   144.4   1.177  1.727  1.916   3.32  0.79   1.94  0.29
  15 fit4 rail exit            15.35   144.4   1.177  1.740  1.780   3.44  0.82   1.95  0.31
  16 fit0 icing floor          19.71   205.6   0.826  1.938  2.294   3.87  0.77   2.12  0.23
  (* power-on derivatives at rail exit, A-39). k_e, k_a: rigid DC gain, steady q per elevator, p per aileron.
  Fit spread at cruise relative to the full set: pitch rigid gain x0.965-x1.061, roll
  x1.000-x1.001. The 26E's own fit table runs down to x0.56 in pitch (its salvage fit); the
  26E-LE's five fits never leave the frame's CG envelope by that much, so the fit schedule is
  not what moves.

================================================================================================
2. THE 26E DESIGN LAW ON THE 26E-LE PLANTS — MIL-F-9490D margins, structural criterion, re-tune
================================================================================================
  Rigid loops: >= 6 dB gain margin and >= 45 deg phase margin (sys / MIL-F-9490D table III);
  structural: inner-loop gain <= -8 dB over the mode anywhere in its band. The structural mode
  is placed at flutter (26E-LE): wing 6.994 Hz, tail heave 5.386 Hz.

  STRUCTURAL PEAK of the inner rate loop, worst over the band positions, dB (needs <= -8.0):
   # condition                pitch as flown  x needed  roll as flown  x needed  pitch re-tuned  roll re-tuned
   1 fit0 cruise                       -8.40     1.000          -9.79     1.000           -9.29          -9.79
   2 fit0 1.2Vs stn                    -7.69     0.965          -9.14     1.000           -8.59          -9.14
   3 fit0 rail exit                    -7.81     0.978          -9.75     1.000           -8.70          -9.75
   4 fit1 cruise                       -8.45     1.000          -9.77     1.000           -9.35          -9.77
   5 fit1 1.2Vs stn                    -7.75     0.971          -9.12     1.000           -8.64          -9.12
   6 fit1 rail exit                    -7.65     0.960          -9.73     1.000           -8.54          -9.73
   7 fit2 cruise                       -8.65     1.000          -9.79     1.000           -9.55          -9.79
   8 fit2 1.2Vs stn                    -7.95     0.994          -9.13     1.000           -8.84          -9.13
   9 fit2 rail exit                    -7.84     0.981          -9.75     1.000           -8.73          -9.75
  10 fit3 cruise                       -8.71     1.000          -9.77     1.000           -9.60          -9.77
  11 fit3 1.2Vs stn                    -8.00     1.000          -9.12     1.000           -8.90          -9.12
  12 fit3 rail exit                    -7.89     0.987          -9.73     1.000           -8.78          -9.73
  13 fit4 cruise                       -7.88     0.986          -9.77     1.000           -8.77          -9.77
  14 fit4 1.2Vs stn                    -7.17     0.909          -9.11     1.000           -8.07          -9.11
  15 fit4 rail exit                    -7.11     0.902          -9.72     1.000           -8.00          -9.72
  16 fit0 icing floor                  -9.24     1.000         -10.58     1.000          -10.14         -10.58
  26E: pitch -8.00 dB, roll -8.00 dB (its law capped to the criterion on its own plants).
  AS FLOWN the law's pitch inner loop reaches -7.11 dB at fit4 rail exit: +0.89 dB over the -8
  dB criterion — a FAILURE; the roll loop reaches -9.11 dB on the post-GVT band (met). On
  flutter's own band the roll peak is -5.40 dB — as on the 26E the roll law rests on the GVT
  (R-fcs-LE-2).

  WHAT MOVED: the pitch scheduled surface gain x0.902 on every plant (the worst plant needs x0.9024, floored to 0.001);
  roll scheduled gain x1.000. K_q itself is unchanged: 0.6056 -> 0.5463 at the schedule datum; the structural ceiling on these plants is 0.5465 (26E 0.6056).
  Re-tuned: pitch -8.00 dB, roll -9.11 dB -> structural criterion MET.
  Why: the structural path is modelled as G_MODE x the plant's rigid DC gain (sys's rule), so it
  follows the gain the surface sees. At fit4 rail exit the q schedule has lifted the surface
  gain to x1.177 of its datum while the rigid pitch gain is x0.988 of the design plant's:
  x1.163, +1.31 dB. The 26E capped K_q at its own plants' worst and its fit table (down to
  x0.56) kept each fit's rigid gain level; the 26E-LE's five fits are within x0.97-x1.06 and
  carry no entry, so the slow, aft-CG plants set the ceiling. The cruise plants alone would need
  only x0.986: a schedule that stops lifting the gain below the datum would keep the cruise loop
  whole — priced, not adopted (one scalar is the smaller change to the 26E's table).

  LOOP MARGINS (worst over 16 conditions; 26E over its 6); rigid: >= 6 dB, >= 45 deg
  loop      26E PM  26E GM  LE flown PM     GM  LE tuned PM  GM up  GM dn  wc rad/s  at              
  q_rev       99.2    12.7         98.2   11.9        104.4   12.8   50.3      1.37  fit3 rail exit  
  Ve          69.1    21.2         70.9   23.0         71.0   23.0      -      0.60  fit0 icing floor
  theta       64.0    15.6         70.7   15.5         69.7   16.4      -      1.18  fit1 rail exit  
  h           88.9    12.2        108.4   14.4        109.8   14.1      -      0.16  fit0 icing floor
  V           78.0    27.7         78.3   28.1         77.3   28.1      -      0.22  fit0 rail exit  
  e_all       62.8     9.8         62.3    9.8         69.4   10.7   29.7      3.78  fit0 rail exit  
  r          135.8    26.0        150.2   26.3        150.2   26.3      -      2.20  fit0 icing floor
  p          106.1    11.1        124.0   12.1        124.0   12.1      -      4.03  fit4 1.2Vs stn  
  phi         94.1    11.2         94.0   12.1         94.0   12.1      -      1.62  fit0 icing floor
  chi         48.2    11.3         48.0   11.1         48.0   11.1      -      0.42  fit0 rail exit  
  a_all       57.4     7.4         66.4    8.0         66.4    8.0   18.9      8.09  fit4 1.2Vs stn  
  r_all       76.1    25.9         74.8   26.2         74.8   26.2      -      2.01  fit0 rail exit  
  ('-': the loop has no crossover or no phase crossing there, so no margin of that kind exists.)
  Rigid margins as flown (7 conditions: the extreme fits at every point and the icing floor): 0
  of 84 loop-conditions fail; re-tuned (all 16): 0 -> ALL MET. Worst: 48.0 deg / 8.0 dB (26E
  48.2 deg / 7.4 dB). The re-tune costs the pitch inner loop 9.8% of its gain, which is -0.90
  dB.

================================================================================================
3. CLOSED-LOOP POLES AND THE DUTCH ROLL (every loop closed, re-tuned law)
================================================================================================
   # condition                 max Re 1/s  as flown   dr wn  dr zeta  open z  slowest roots
   1 fit0 cruise                 -0.05539  -0.05561    1.94    0.754   0.258  -0.0554, -0.1617-0.091j
   2 fit0 1.2Vs stn              -0.06039  -0.06081    1.95    0.795   0.291  -0.0604, -0.1450+0.078j
   3 fit0 rail exit              -0.06301  -0.06368    2.00    0.776   0.314  -0.0630, -0.1316-0.075j
   4 fit1 cruise                 -0.05471  -0.05491    1.97    0.751   0.258  -0.0547, -0.1644-0.093j
   5 fit1 1.2Vs stn              -0.05925  -0.05962    1.97    0.792   0.290  -0.0592, -0.1475+0.081j
   6 fit1 rail exit              -0.06079  -0.06131    2.03    0.774   0.313  -0.0608, -0.1380-0.076j
   7 fit2 cruise                 -0.05517  -0.05539    1.95    0.753   0.258  -0.0552, -0.1597+0.094j
   8 fit2 1.2Vs stn              -0.06000  -0.06042    1.95    0.794   0.290  -0.0600, -0.1432+0.081j
   9 fit2 rail exit              -0.06171  -0.06230    2.01    0.775   0.313  -0.0617, -0.1338+0.075j
  10 fit3 cruise                 -0.05451  -0.05471    1.97    0.750   0.258  -0.0545, -0.1624-0.096j
  11 fit3 1.2Vs stn              -0.05890  -0.05927    1.97    0.791   0.290  -0.0589, -0.1457+0.084j
  12 fit3 rail exit              -0.06034  -0.06085    2.03    0.773   0.313  -0.0603, -0.1362-0.078j
  13 fit4 cruise                 -0.05419  -0.05435    1.98    0.751   0.257  -0.0542, -0.1743+0.090j
  14 fit4 1.2Vs stn              -0.05841  -0.05872    1.98    0.791   0.288  -0.0584, -0.1565+0.078j
  15 fit4 rail exit              -0.05983  -0.06024    2.04    0.773   0.310  -0.0598, -0.1467-0.073j
  16 fit0 icing floor            -0.05188  -0.05200    1.99    0.682   0.229  -0.0519, -0.1834+0.101j
  Closed loop: ALL STABLE; the rightmost root over all 16 conditions is -0.05188 1/s (26E
  -0.05011; the h and psi integrators sit at the origin with their loops open and are pushed
  left by the outer loops). The yaw damper holds the closed-loop dutch roll at zeta >= 0.682
  (26E 0.653, target 0.50; open loop 0.229), wn >= 1.94 rad/s (26E 1.81).

================================================================================================
4. THE NOTCHES ON FLUTTER'S BAND, THE GVT PIN AND sys's ASE CEILING
================================================================================================
  The notch sets are the law's (the 26E's): pitch 2 (tail heave 5.386 Hz and tail pitch 9.891
  Hz), roll 1 (wing 6.961 Hz). `flutter` puts the 26E-LE's wing mode at 6.994 Hz, band 5.71-8.28
  Hz (2.573 wide; 26E 2.485): the centre is +0.033 Hz from the notch and the band +0.088 Hz
  wider. The tail modes are the 26E's (5.386, 9.891, roll 6.645 Hz).

  pitch / tail heave: band 4.85-5.92 Hz, worst plant fit4 rail exit
    mode at           f Hz  peak with notch dB   without dB
    low edge         4.847               -8.00        10.77
    notch centre     5.386              -12.58        10.08
    high edge        5.924              -11.39         9.29
    phase cost of the notches at the rigid crossover: -9.6 deg at 2.37 rad/s; GVT pin for the fixed notch to hold -8 dB: +/- 0.54 Hz (the whole band)
  roll / wing: band 6.29-7.69 Hz, worst plant fit4 1.2Vs stn
    mode at           f Hz  peak with notch dB   without dB
    low edge         6.295               -9.11         9.29
    notch centre     6.961              -11.87         8.13
    high edge        7.693              -11.59         6.79
    phase cost of the notches at the rigid crossover: -14.0 deg at 4.03 rad/s; GVT pin for the fixed notch to hold -8 dB: +/- 0.85 Hz

  ASE ceilings (sys, R-SYS-9): the structural rule f_struct/5 gives 6.77 rad/s (26E 6.77); sys's
  band-consistent crossover at the 20 deg notch budget, searched continuously in the notch
  width, is 6.07 rad/s (the parent's three-point grid gave 3.14: a staircase), so the design
  ceiling is 6.07. The law's roll-rate loop crosses at 4.03 rad/s (26E design 5.70), 51% below
  the design ceiling. At its own structural gain ceiling (K_p 0.5917 vs the law's 0.5205, K_q
  ceiling 0.5465 vs 0.6056) the full model crosses at 6.30 rad/s against sys's 6.07: the two
  modules agree on the ceiling within 4%.
  WHY THE NUMBERS MOVED: the loop magnitude is nearly flat below crossover (|L| 0.955-1.016 over
  3-5 rad/s), so the crossover is an ill-conditioned metric: K_p -5 % / +5 % gives no crossover
  (|L| < 1 everywhere) / 5.05 rad/s. The 3.14 vs 4.03 disagreement was a definition, not
  physics: sys's grid fell to its narrowest notch, the law flies a wider one.
  THE ROLL RULE: the parent's roll-rate crossover rule asks 21.87 rad/s (2 x the 10.91 rad/s
  break); it is NOT MET (4.03 flown, 6.07 allowed) and cannot be met on the frozen wing: it sits
  3.2x above the structural ceiling. The handling basis is the roll-mode time constant,
  MIL-F-8785C para 3.3.1.2 Level 1 Class I: Category B (cruise, loiter) <= 1.4 s (floor 0.71
  rad/s), Category C (rail launch, recovery) <= 1.0 s; the gate takes the stricter, Cat C. The
  airframe is 0.092 s, and the flown loop's equivalent lag 1/w_c is 0.248 s. The crossover must
  sit in 1.00-6.07 rad/s: it is inside. Before the GVT (wider band) the same search admits 3.27
  rad/s, so the law as flown rests on R-FCS-2. THE GAIN, WHICH IS WHAT IS BOUNDED: the
  structural ceiling K_p is x1.137 the flown K_p (0.5917 vs 0.5205), and a K_p loss of 1.5% (1 -
  1/max|L| over 3-5 rad/s) removes the crossing. LIMITS OF THIS BASIS: (1) the airframe alone is
  already inside Level 1, so the 1.00 rad/s floor constrains nothing and the real gate is the
  6.07 rad/s ceiling, i.e. the x1.137 gain headroom; (2) the loop gain is flat (0.955-1.016
  across the band), so a gain loss of only 1.5% removes the crossing altogether and a few
  percent more moves it by tens of percent: it is a damper loop, and the crossover is a fragile
  number; the quantity to bound is the loop gain against the structural ceiling gain; (3)
  MIL-F-8785C governs manned aircraft and MIL-HDBK-1797 p.836 excludes remotely piloted
  vehicles, so the basis is an analogy, not a derivation; (4) the flown crossover 4.03 rad/s is
  above the 3 rad/s 1/tau_R at which MIL-HDBK-1797 p.533 reports ratings degrading (roll
  ratcheting, a pilot-in-the-loop effect): information, not a gate.
  BASIS: MIL-F-8785C para 3.3.1.2, Table VII p.23 (primary, supplied by the owner): 'The
  roll-mode time constant, tau_R, shall be no greater than the appropriate value in table VII.'
  Class I: Cat A 1.0/1.4/10 s, Cat B (all classes) 1.4/3.0/10 s, Cat C 1.0/1.4/10 s (Levels
  1/2/3). MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 gives the same Level 1 limits. Secondary,
  corroborating: NASA NTRS 19860021266 Table 5, FAA DOT 57625 Table 10, Cook, Flight Dynamics
  Principles. Category C in MIL-F-8785C (p.3) is takeoff, catapult takeoff, power approach,
  wave-off and landing; reading the rail launch and the recovery as Cat C is this package's
  analogy, and the floor is the Cat C 1.0 s limit. Class I is taken by analogy for a 61 kg UAV.
  SIZE: MIL-HDBK-1797 p.523-524 finds 'no strong evidence in existing data or theory for
  allowing this value to increase with airplane size or mission', which supports 1.0 s without
  scaling for a small vehicle; it does not extend the limit to UAVs, and p.836 states 'Remotely
  piloted vehicles are not covered.' UPPER BOUND (information): MIL-HDBK-1797 p.533 reports
  pilot ratings degrading when 1/tau_R exceeds 3 rad/s (roll ratcheting, in the Level 3
  discussion). The airframe alone is 1/tau_R = 10.94 rad/s (above); the band's upper end, the
  design crossover, is 6.07 rad/s (above); only 1.00-3.00 rad/s of the band sits under it.
  Ratcheting is a pilot-in-the-loop effect and the 26E-LE flies its roll loop without a pilot,
  so this is a note, not a gate. SCOPE: MIL-F-8785C is written for manned airplanes and STANAG
  4671 (USAR) starts at 150 kg; the binding code for a Light UAS under 150 kg is STANAG 4703 /
  AEP-83 (UL.47, UL.50.2, with UL.42 and UL.46), which is qualitative, sets no time-constant
  limit and names launch and landing; the numbers here are an analogy that the literature
  (Cotting, VT 2010, ADA522745; Kim, AFIT 2016) says does not transfer directly to an autonomous
  UAV. CAVEAT: MIL-F-8785C puts reconnaissance in Cat A (Class I Level 1 also 1.0 s); the ISR
  orbit is taken as Cat B because the sensor loop, not a pilot, flies it, an argument the parent
  does not make. The Cat A limit equals the Cat C one, so the gate floor does not move either
  way.

================================================================================================
5. THE GIMBAL SLEW AS A CLOSED-LOOP DISTURBANCE — SLEW_MARGIN
================================================================================================
  Input: both mast gimbals slewing together, sd.T_SLEW_PAIR = 0.454 N m peak (one gimbal 0.227),
  dyn.slew_torque's S-curve (250 ms ramp, 90 deg reposition, ASSUMED duty), as a yaw torque
  through the I_xz-primed column; the lateral model is the parent's with all four loops closed,
  servos, delay and sensor lags; exact ZOH step 4 ms over 6 s. Nothing here concerns what the
  gimbals point at (D7).
  case                        psi pk   beta    phi   r pk  rudder  r rate  aileron  a rate  psi end
                              arcmin    deg    deg  deg/s     deg   deg/s      deg   deg/s   arcmin
  fit0 cruise                  0.533 0.0084 0.0013 0.0249  0.0188   0.174   0.0041   0.024   -0.011
  fit0 1.2Vs stn               0.548 0.0087 0.0013 0.0249  0.0211   0.204   0.0053   0.031   -0.010
  fit0 rail exit               0.543 0.0085 0.0014 0.0248  0.0210   0.203   0.0054   0.032    0.000
  fit4 cruise                  0.546 0.0086 0.0013 0.0259  0.0198   0.181   0.0041   0.024   -0.009
  fit4 1.2Vs stn               0.563 0.0089 0.0013 0.0259  0.0223   0.213   0.0053   0.032   -0.008
  fit4 rail exit               0.557 0.0088 0.0014 0.0258  0.0222   0.211   0.0054   0.032    0.001
  open loop (dyn check)        0.612 0.0090 0.0043 0.0260
  Open loop the heading excursion is 0.61 arcmin at cruise (0.61 by dyn's RK4: same plant, same
  torque); closed loop 0.53 arcmin at cruise and 0.56 arcmin at worst, returned to 0.011 arcmin
  by the end of the window. Linear in torque (x2 torque -> x2.0000, asserted).

  case                       rudder rate  aileron rate  rudder travel  aileron travel   (torque multiples)
  fit0 cruise                       1720         12522           1285            4876
  fit0 1.2Vs stn                    1469          9622           1144            3761
  fit0 rail exit                    1477          9375           1150            3676
  fit4 cruise                       1653         12393           1219            4888
  fit4 1.2Vs stn                    1411          9521           1084            3770
  fit4 rail exit                    1419          9283           1089            3687
  SLEW_MARGIN = 1084: the loop tolerates 1084 x sd.T_SLEW_PAIR = 492.2 N m before the first
  limit — rudder travel left after the one-pod-broadside trim, at fit4 1.2Vs stn (servo no-load
  rates 300 deg/s rudder, 300 deg/s aileron; travel 25 / 20 deg with 0.87 deg of rudder already
  holding sd's one-pod-broadside 2.75 N m). Equivalent slew acceleration 52032 rad/s^2 per
  gimbal at the same ramp (3252 rad/s) against sd's 24 rad/s^2 and 3 rad/s. The slew is a
  non-event for the loop; R-SD-LE-9 is closed on the loop side.

================================================================================================
6. ALTITUDE HOLD AT 1,000 m AGL — ridge cases and Wh per metre
================================================================================================
  maximum followable slope = asin(RoC_max / V) at layer 1's cruise speed at each altitude; RoC: prop.wot_point_le (BEMT + motor, full throttle)
     terrain m   MSL m   V m/s  RoC m/s  slope deg  grad %
             0    1000   17.46     1.81       5.94    10.4
           500    1500   17.90     1.85       5.93    10.4
          1000    2000   18.35     1.89       5.92    10.4
          1500    2500   18.82     1.94       5.91    10.3
          2000    3000   19.31     1.98       5.89    10.3
          2500    3500   19.81     2.03       5.88    10.3
  design point 1,500 m: RoC 1.85 m/s (26E 1.96), 5.9 deg (10.4%); hot day ISA +35 K: 1.94 m/s.
  ENERGY: 0.280 Wh per metre of climb at cruise (prop trim map at 1.0 m/s: 1055 -> 2061 W); potential 0.167 Wh/m -> 60%;
  a metre costs 0.95 s of station at 1057 W; 100 m of AGL command = 28.0 Wh; powered-back descent saves 0.222 Wh/m.

  THE 500 m RIDGE at design cruise (50% of the 1,000 m AGL; the 26E's was 16% of 3,200 m):
      flank  run km  reactive AGL min m  AGL lost %  preview km  climb Wh  back Wh  net Wh
         5%   10.00                1000           0        0.00     139.8    111.2    28.6
        10%    5.00                1000           0        0.00     139.8     62.5    77.3
        20%    2.50                 758          24        2.34     139.8     31.2   108.5
        40%    1.25                 629          37        3.59     139.8     15.6   124.1
  A smaller height means a larger fraction of terrain variation is above you: the worst reactive
  flank costs 37% of the height (26E 12%) and leaves 629 m AGL, +216 m against rec's 413 m upset
  floor (above it). The climb takes 270 s whatever the flank; with DEM preview the climb starts
  up to 3.6 km before the flank foot.
  Altitude loop (the law's, re-tuned): crossover 0.16 rad/s, K_v 0.041 1/s: a ramp at max climb
  is followed 45 m low (4.5% of the height; 26E 1.1%). AGL knowledge (isr): baro-DEM 12.1 m
  1-sigma = 1.2% of 1,000 m (26E 0.4% of its height), GNSS-DEM 3.2 m, against the F.7E's 5 m
  Nordic figure.

================================================================================================
7. REVERSION — rate-only, GNSS loss, lost C2 on one link, icing, motor-out, stow interlock
================================================================================================
  RATE-ONLY REVERSION (attitude reference lost; pitch-rate damper + airspeed on elevator, roll rate + yaw damper):
    slowest longitudinal root per condition: C1 -0.2284, C2 -0.2508, C3 -0.2629, C4 -0.2268, C5 -0.2486, C6 -0.2598, C7 -0.2237, C8 -0.2454, C9 -0.2566, C10 -0.2223, C11 -0.2433, C12 -0.2543, C13 -0.2373, C14 -0.2603, C15 -0.2716, C16 -0.2074 1/s
    -> stable at every condition; the cruise phugoid pair -0.228+0.507j (zeta 0.41)
    roll: spiral +0.1213 1/s open loop -> +0.0659 with rate loops: doubles in 10.5 s; a SHORT-TERM reversion, hand to a second attitude source.

  LOSS OF GNSS (dead reckoning on TAS + magnetometer heading + the last wind estimate):
    velocity error 1-sigma: wind 1.50, TAS 0.36, heading 0.62 -> 1.66 m/s
         after  position 1-sigma m   AGL 1-sigma m   (10% terrain, 1,000 m AGL)
          1 min                 100              16   (1.6% of the height)
          5 min                 499              53   (5.3% of the height)
         15 min                1497             156   (15.6% of the height)
         30 min                2995             311   (31.1% of the height)
         60 min                5990             622   (62.2% of the height)
    100 m/min (26E 102); GNSS loss on station is a return-home event.

  LOST C2, NO SECOND LINK (Starlink is not fitted; loiter 120 s, then home at cruise):
    reserve at the end of the sortie 470 Wh = 25 min at 1057 W after the loiter
      headwind  ground speed  reach km   Wh home  Wh from 5 km  Wh from C2 edge
           0 m/s        17.9 m/s      26.5       167           117             1942
           5 m/s        12.9 m/s      19.1       217           149             2682
          10 m/s         7.9 m/s      11.7       333           221             4358
          15 m/s         2.9 m/s       4.3       847           542            11822
  'Home' is layer 1's 8 km station-to-site leg; '5 km' the standoff 5 km behind the FLOT; 'C2
  edge' sys's 116 km fade range (26E 164). The reserve reaches home at 3 of 4 winds and covers
  the design headwind 10 m/s 1.4x over; from the C2 edge it would reach at 0 of 4 — the aircraft
  is never that far out (50 km is layer 1's link range). The logic works on energy-to-home, not
  a timer (R-fcs-LE-6).

  ICING (R-ENV-7: `ops` owns the rule, fcs enforces the speed floor):
    ISA at 1,500 m is +5.2 C: outside the band (it applies on a day -5.2 to -25.2 K off ISA, env); limiter floor 16.52 m/s TAS clean, 19.71 with the ice flag, ceiling 25.85 m/s TAS (V_D 24.02 EAS).
    cruise is 17.90 m/s: the floor BINDS, +1.82 m/s on entry; exit within 19 min (env); the law at the floor (condition 16): margins all MET, closed loop stable.
    air data: the probe needs 13.2 W dry, sys budgets 14.0 W -> adequate, 0.85 W spare; an under-heated probe closes in 78 s
    synthetic airspeed 1-sigma 1.50 m/s; iced stall 15.16 m/s (clean 13.77); floor 22.71 m/s TAS (synthetic-airspeed rule binds), 1.29x cruise power on the clean polar.

  MOTOR OUT: best glide L/D 16.06 at 18.59 m/s TAS (C_L 0.740), sink 1.16 m/s
    from 1,000 m AGL to rec's 413 m floor: 9.4 km still air, 8 min aloft (full height 16.1 km)
      headwind    0 m/s -> reach   9.4 km
      headwind    5 m/s -> reach   6.9 km
      headwind   10 m/s -> reach   4.4 km
      headwind   15 m/s -> reach   1.8 km
  The recovery point must lie inside the wind-corrected reach circle at all times; the 8 km home
  leg is inside the still-air reach.

  DEPLOYMENT ARMING on rec's floors: upset floor 413 m AGL, planned level deployment 290 m (ordered).
    climb-out: WOT RoC 1.77 m/s at 17.0 m/s from a 500 m field -> 234 s (4.0 km) below the upset floor (26E 243 s).
    on station the worst reactive ridge keeps 216 m above the floor (26E 2,411 m).

  GIMBAL STOW INTERLOCK (pay.INTERLOCKS, R-SD-LE-11; hardware only): trips when 'recovery armed AND not stowed';
    action: stow commanded on the CAN line; recovery release waits for both stow lines (R-SD-LE-11).
    stow time 1.30 s against rec's 1.5 s window: margin 0.20 s -> met; a mast at el -45 reaches z -202 mm, below the belly at -133 mm.

================================================================================================
8. DELTA AGAINST THE 26E (the 26E's values read live from fischer26e_fcs / dyn)
================================================================================================
  quantity                                                      26E     26E-LE     delta
  worst phase margin, all loops, all conditions, deg         48.246     47.995    -0.250
      6 conditions on the 26E; 16 here (every fit, three points, icing floor)
  worst gain margin, all loops, all conditions, dB            7.380      7.962    +0.582
      the same loops, the same law; the scheduled pitch gain is the only change
  pitch scheduled-gain factor (fit table)                     0.560      0.902    +0.342
      26E: its lightest fit's factor; 26E-LE: the structural criterion's factor on the worst plant
  roll scheduled-gain factor (fit table)                      0.998      1.000    +0.002
      roll structural peak holds on the post-GVT band without a change
  worst structural peak, pitch loop, as flown, dB            -8.000     -7.108    +0.892
      GM_STRUCT needs -8 dB: the LE plants' inner loop sits higher before the re-tune
  worst structural peak, roll loop, as flown, dB             -8.000     -9.114    -1.114
      on the post-GVT band the law claims
  inner pitch gain ceiling on the plants (x the law's K_q)      1.000      0.902    -0.098
      ceiling the 26E's own notch search would return on the LE plants, over the law's gain
  closed-loop worst real part, all conditions, 1/s           -0.050     -0.052    -0.002
      every loop closed, both axes
  dutch roll closed-loop zeta, worst                          0.653      0.682    +0.029
      yaw damper unchanged
  dutch roll closed-loop wn, lowest, rad/s                    1.814      1.939    +0.125
      open-loop frequency moves with q and the fit
  pitch-rate loop crossover, design plant, rad/s              3.578      2.374    -1.203
      same K_q; the pitch scheduled gain x0.902
  roll-rate loop crossover, design plant, rad/s               5.697      4.028    -1.669
      same K_p; the LE's rigid roll gain -10.8% on the 26E's; sys ceiling 6.77 rad/s (26E 6.77)
  notch phase cost, pitch inner loop, deg                   -14.414     -9.585    +4.829
      the 26E's notch set at the LE crossover
  notch phase cost, roll inner loop, deg                    -19.402    -13.974    +5.427
      the 26E's notch set at the LE crossover
  wing mode, flutter notch centre, Hz                         6.961      6.994    +0.033
      flutter (26E-LE); the notch stays at the 26E's
  wing mode, flutter notch band width, Hz                     2.485      2.573    +0.088
      skin band + 2 x GVT tolerance
  GVT pin on the wing mode, +/- Hz                            0.806      0.848    +0.041
      how closely the GVT must locate the mode for the fixed notch to hold
  GVT pin on the tail heave mode, +/- Hz                      0.539      0.539    +0.000
      same notch, LE plants
  heading excursion from a gimbal slew, closed loop, arcmin      0.000      0.533    +0.533
      26E: no repositioned masts, no slew torque; here sd.T_SLEW_PAIR at cruise
  altitude-loop ramp error at max climb, m                   34.096     44.991   +10.894
      roc / K_v: the law's K_v, the LE's climb rate
  station height, m AGL                                    3200.000   1000.000 -2200.000
      layer 1
  ridge / AGL fraction (500 m ridge)                          0.156      0.500    +0.344
      the same ridge is a larger part of the height
  worst reactive ridge AGL loss / AGL                         0.118      0.371    +0.253
      climb rate against the flank
  full-throttle RoC at the station, m/s                       1.956      1.849    -0.106
      prop.wot_point_le (BEMT + motor, full throttle)
  Wh per metre of climb at cruise, Wh/m                       0.279      0.280    +0.000
      prop trim map at the LE mass
  energy to home from the C2 range edge, design headwind, Wh   5758.971   4357.879 -1401.091
      like for like: sys's C2 range (26E / 26E-LE), loiter first, no second link
  reserve over energy-to-home from the C2 edge                0.089      0.108    +0.019
      the reserve at the end of the sortie against the energy home
  motor-out glide reach to rec's floor, km                   41.556      9.431   -32.126
      from the station height down to rec's upset floor

================================================================================================
PARENT-API FINDING
================================================================================================
  1. fischer26e_fcs.py, plant(fit_i, pt_j)
      binds: binds the module global `dyn` (and HAVE_POWER_ON, Q_REF, S_REF, MAC, B_SPAN)
      done: plant_on(dyn_mod, ...): rebinds fcs26e.dyn for the call in try/finally; identity
      with fischer26e_dyn exact
  2. fischer26e_fcs.py, build_long / build_lat
      binds: default the structural mode to the 26E's F_TAIL_HZ / F_WING_HZ module globals
      done: build_le(): passes f_mode_hz = flutter's 26E-LE centre explicitly; fmode=None gives
      the parent's
  3. fischer26e_fcs.py, margin_table, closed_loop, notch_ceiling, notch_study, struct_peak_db
      binds: iterate / default to the module globals PLANTS, P_REF, GAINS and the 26E bands
      done: margin_table_le / closed_loop_le / struct_peak_le / notch_study_le /
      inner_gain_ceiling take the plant list
  4. fischer26e_fcs.py, climb_at, wh_per_metre, ridge_case, energy_to_home, lost_link, motor_out, air_data_loss, icing_envelope, deployment_arming
      binds: bind pd26e, the 26E prop and env, MTOW, H_AGL, CLIMB_DESIGN, RIDGES, V_CRUISE_TAS
      as globals
      done: climb_generic / wh_generic / ridge_generic / energy_to_home_le / *_le take the
      module, mass and sources; each reproduces the parent's figure with the 26E arguments
      (selfcheck)
  5. fischer26e_fcs.py, margins(tf)
      binds: its rigid-crossover filter and W_GRID cluster use the 26E's F_WING_HZ / F_TAIL_HZ
      done: used as is: the grid's 0.6-1.4 x clusters contain the 26E-LE's modes (asserted in
      selfcheck)
  No parent file was edited.

================================================================================================
UPSTREAM FINDING
================================================================================================
  1. sys.WC_MAX_OK_LE: published 6.071, this file 6.305
      sys's one-mode roll crossover at the structural margin (continuous notch search, post-GVT
      band), against this file's crossover at its structural gain ceiling on the full model with
      the law's notch; the law flies below both
  2. sys.ROLL_RULE_MET_LE: published 0, this file 0
      the parent's roll-rate crossover rule (crossover >= 2 x break): sys's verdict against the
      flown law's (0 = not met)
  3. sys.ROLL_BAND_OK_LE: published 1, this file 1
      the handling band [Level 1 floor, ceiling]: sys's band is non-empty; the flown law's
      crossover is inside it
  4. sys.ROLL_TAU_LE_S: published 0.09144, this file 0.09162
      sys's placeholder against dyn's live figure
  5. sys.I_XX_LE: published 57.42, this file 57.43
      sys's placeholder against dyn's live figure
  6. pd.MISSION['roc'] (m/s): published 1.839, this file 1.849
      layer 1's mission climb rate against prop's full-throttle BEMT/motor RoC at the station
  7. rec.H_MIN_UPSET (m AGL): published 412.8, this file 629.2
      the upset floor against the AGL the worst reactive ridge leaves: margin 216 m
  Layers 1-2 carry no flight-control snapshot (no mass, power or geometry row is fcs's): the
  numbers this file contradicts are siblings' (sys, prop, rec). Layer 2's own statements
  (sd.DR_SLEW_PAIR_DEG 0.143 deg static rudder; sd.DR_MAST_ASYM_DEG 0.87 deg) stand: the closed
  loop's worst rudder is 0.022 deg in the transient.
  No sibling file was edited.

================================================================================================
SELF-CHECK
================================================================================================
  selfcheck: 124 checks passed — plants, margins and poles reproduce the 26E's on the 26E's own inputs (identity 1e-09); closed loop ALL STABLE.

================================================================================================
REQUIREMENTS ISSUED BY THIS MODULE (only a test answers them)
================================================================================================
  R-fcs-LE-1 Broken-loop sweeps (chirp at each actuator and outer command) in HIL and in flight
              at the 16 conditions of section 1 (cruise, 1.2 Vs, rail exit, icing floor; fits 0
              and 4 at least); acceptance >= 6 dB / 45 deg on every loop, measured; the model's
              worst are 48.0 deg / 8.0 dB. Roll-rate loop: the measured K_p shall sit at or
              below the structural ceiling (the model gives x1.137 the flown K_p as headroom)
              and the measured max|L| over 3-5 rad/s shall exceed 1 (the model leaves 1.5% of
              K_p before the crossing is lost); the crossover is reported, not graded, inside
              the sys band (R-sys-LE-10).
  R-fcs-LE-2 GVT on the built 26E-LE airframe (masts, DOM and forward module fitted): inner-loop
              gain <= -8 dB over each measured mode with the notches in; the wing mode located
              within +/- 0.85 Hz of the notch centre 6.96 Hz and the tail-heave mode within +/-
              0.54 Hz (the whole band) of 5.39 Hz; flutter's centre is 6.994 Hz (+0.033 Hz from
              the notch). The roll law rests on this GVT: on flutter's un-measured band the roll
              loop's structural peak is -5.4 dB.
  R-fcs-LE-3 Gain table loaded in the autopilot: pitch surface gain K_q x (q_ref / q) x 0.902
              for every fit (the five fits' rigid pitch gain spans x0.97-x1.06, roll
              x1.00-x1.00); measured rate-loop gain within 1 dB of the table at cruise and at
              rail exit.
  R-fcs-LE-4 Gimbal slew in the loop (R-SD-LE-9): both masts slewing together at sd.T_SLEW_PAIR
              (0.454 N m) in HIL and on the aircraft: heading excursion <= 0.6 arcmin, rudder <=
              0.02 deg, rudder rate <= 0.2 deg/s; SLEW_MARGIN >= 1 measured (model 1084, limited
              by rudder travel left after the one-pod-broadside trim).
  R-fcs-LE-5 Terrain-following over a surveyed ridge at 1,000 m AGL: AGL minimum on the 40%
              flank >= 629 m reactive (rec's upset floor 413 m); Wh per metre from the pack log
              within 15% of 0.280 Wh/m.
  R-fcs-LE-6 Lost C2 on a single link (no second path): energy-to-home logic in HIL with wind;
              the reserve (470 Wh) covers the 8 km home leg after the 120 s loiter at the 10 m/s
              design headwind with 1.4x to spare (333 Wh needed); lost-link flight test from 5
              km behind the FLOT.
  R-fcs-LE-7 GNSS-denied flight of 15 min: dead-reckoning drift within 2995 m (2-sigma, 100
              m/min).
  R-fcs-LE-8 Ice-flag input and the airspeed-command limiter in HIL: the law holds >= 19.71 m/s
              TAS within 0.5 m/s from the flag; exit flown inside env's 19 min; heated pitot >=
              13.2 W (sys budgets 14.0 W).
  R-fcs-LE-9 Motor-out glide and deployment arming on rec's floors in HIL: glide reach 9.4 km
              still air from 1,000 m AGL to 413 m (the wind-corrected reach circle holds the
              recovery point); the 234 s climb-out below the upset floor accepted by `ops`.
  R-fcs-LE-10 Gimbal stow interlock before deployment (R-SD-LE-11), hardware: the
              deployment-stow line completes in <= 1.30 s against rec's 1.5 s window (0.20 s
              margin), release inhibited until both stow switches read az aft, el 0; tested with
              the crew key out and in.
  R-fcs-LE-11 The 26E's R-FCS-3 (servo latency), R-FCS-4 (bank hold, rate-only reversion),
              R-FCS-10 (software assurance) and R-FCS-12 (arming) stand on the common parts;
              R-FCS-8 (turret stabilisation loop) is retired with the turret.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * the fit schedule keeps the 26E's rule (equalise the rigid DC gain) but no per-fit table is
  needed: the five LE fits span a few percent
      the table entry is one scalar per axis, floored to three decimals (FIT_E_RESOLUTION)
  * the 26E's q schedule datum (Q_REF) is kept: the law is unchanged
      the 26E-LE's cruise q is within a percent of it
  * the structural criterion is held with the mode anywhere in the claimed band (low edge,
  centre, high edge) on every plant, as the parent's search does
      N_MODE_POS positions per band, parent's value
  * the roll band is the post-GVT band (+/- GVT_TOL of flutter's centre) iff the parent's roll
  law rests on it
      same rule as the 26E (R-FCS-2); flutter's un-measured band is printed beside it
  * the icing-floor plant uses dyn's clean derivatives at R-ENV-7's speed
      iced derivatives are not modelled, as the 26E
  * the slew is the 90 deg accelerate / dwell / decelerate of dyn, both masts together, S-curve
  ramp from sd
      dyn's ASSUMED duty; the response is linear in torque (asserted), so SLEW_MARGIN scales
  * slew limits: servo no-load rate (60 / servo transit time, dyn.ACT_PICKS), sd26e's DR_MAX /
  DA_MAX travel with sd's one-pod-broadside rudder already spent
      no load rate-derating; a rate limit at load would lower the margin
  * SLEW_ALPHA_MAX is the per-gimbal angular acceleration at the tolerated torque (sd.ALPHA_SLEW
  x the margin)
      same ramp time, so the tolerated rate scales with it
  * lost link: the aircraft returns to the launch / GCS site, layer 1's one-way TRANSIT_KM,
  after a loiter; the second link does not exist
      loiter and winds are the parent's; the C2 edge case at sys.C2_RANGE_FADE_M is printed
  * the end-of-sortie energy is the reserve fraction of layer 1's usable energy
      RESERVE_FRAC of pd
  * GNSS loss uses the parent's dead-reckoning error sources at the 26E-LE's TAS
      parent's ASSUMED sources
  * pitot icing catch and the stall floor rule are the parent's, with env's 26E-LE pitot and
  iced stall
      env owns the numbers
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
