<a id="fischer26e-fcs"></a>
<!-- page: /chapters/fischer26e-flight-control.html | slug: fischer26e-flight-control -->

```yaml
id: "F.E-FCS"
title: Fischer 26E — Flight Control Laws, Margins, Terrain-Following and Reversion
cluster: FISCHER26
source: /chapters/fischer26e-flight-control.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-DYN", "F.E-FLUTTER", "F.E-SYS", "F.E-ENV", "F.E-ISR", "F.E-PROP", "F.E-REC"]
related: ["F.E-DYN", "F.E-SYS", "F.E-FLUTTER", "F.E-OPS", "F.E-REC"]
influences: ["F.E-SYS", "F.E-OPS", "F.E-ISR"]
status: reference
trl: 2
```

## Fischer 26E — Flight Control Laws, Margins, Terrain-Following and Reversion

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-flight-control.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-FCS

*Summary:* A cascaded autopilot (pitch rate → PI attitude → altitude; throttle → airspeed; roll rate → bank → GNSS track; washed-out yaw damper; airspeed-on-elevator reversion) closed on `dyn`'s state matrices for the re-baselined 65.1 kg aircraft, with the sensor lags, `sys`'s latency and servo, a structural mode in each gyro path and notches on `flutter`'s modes; MIL-F-9490D margins by frequency sweep at 6 conditions for two laws; terrain-following against `prop`'s climb; the icing speed floor as an enforced envelope limit; deployment arming on `rec`'s floors; failure and reversion cases; a DO-178C-style allocation. Computed by `fischer26e_fcs.py`; this page is generated from it. Siblings: `dyn` found, `flutter` found, `sys` found, `env` found, `isr` found, `prop` found, `rec` found.

> **KEY TAKEAWAY:** On v1's rules (the **nominal law**) the re-baselined aircraft fails 13 of 66 MIL-F-9490D cells, 11 of them structural (the tail-heave mode through flutter's narrow notch), and is closed-loop UNSTABLE at C5. A-37's fit-5 aileron cells now pass (fit 5's I_xx is 0.95× fit 0's), and v1's pitch-rate-only reversion still fails at 6 of 6 conditions. The **design law** — gains scheduled on the fit (rate-loop DC gain: pitch ×0.58 on fit 5, whose aft CG multiplies its pitch DC gain, and with it the modelled structural path, by 1.72), searched notch sets, inner gains capped at the structural ceiling, and a reversion that feeds airspeed to the elevator — meets 72 of 72 cells and is closed-loop stable at all 6 conditions, including the power-on rail exit and R-ENV-7's icing floor. It costs bandwidth: pitch rate 5.70 → 3.41 rad/s, roll rate 7.01 → 5.22 rad/s. The tail-heave and wing modes are now 1.75 Hz apart, but **one notch cannot cover both** (worst peak +7.0 / +3.3 dB against −8). The design law's notches cost -14.7° (pitch) and -18.3° (roll) at the new crossovers; on flutter's full wing band no notch leaves the roll-rate loop any crossover, so the roll law rests on the GVT pinning the wing mode to ±0.79 Hz (R-FCS-2). `sys`'s 6.3 rad/s ceiling binds v1's roll rule, and the structural band binds harder. The aircraft follows **5.4° (9.5%) of terrain** at cruise and full throttle and every metre of climb costs **0.301 Wh**. R-ENV-7's iced floor (22.8 m/s TAS) binds above the 20.1 m/s cruise and is held by an airspeed-command limiter; after an entry the station time is 1.04 h against the 1.5 h requirement. Deployment is armed on `rec`'s **417 m AGL** upset floor: the climb-out spends 252 s below it, and motor-out glides **42.0 km** in still air down to it. The lost-link reserve reaches 27 km home against a 164 km C2 range, so contingency logic runs on energy-to-home. The autopilot cannot hold roll rate inside dyn's EO blur budget (1.48 vs 0.45 °/s). No flight software exists.

### 1. Models, sensors and control laws

`dyn`'s A matrices for every condition (its power-on derivatives at the rail exit), with control columns built from `dyn`'s own control derivatives, altitude and heading kinematics, gyro LPF 20 Hz, EKF height lag 0.20 s, airspeed filter 0.30 s, GNSS track latency 0.20 s, computation and servo latency 17.5 ms and a 6 Hz second-order servo (`sys`). Open-loop roots of this file's Hessenberg-QR agree with `dyn`'s to machine precision.

| Gain | Nominal | wc rad/s | Design law | wc rad/s |
|---|---:|---:|---:|---:|
| K_q | 0.8533 | 5.703 | 0.5814 | 3.408 |
| K_th | 2.8913 | 1.901 | 1.9324 | 1.136 |
| K_h | 0.0208 | 0.380 | 0.0183 | 0.227 |
| K_V | 34.4302 | 0.380 | 24.1501 | 0.227 |
| K_Ve | 0.0064 | 0.380 | 0.0158 | 0.227 |
| K_p | 0.5324 | 7.010 | 0.5192 | 5.217 |
| K_phi | 4.4559 | 2.337 | 3.6726 | 1.739 |
| K_chi | 0.9790 | 0.467 | 0.7100 | 0.348 |
| K_r | 0.7876 | — | 0.8246 | — |

### 2. Margins (MIL-F-9490D, broken one loop at a time) — PM / GM+

| Condition | Flight point | Fit | V m/s | q-schedule | Fit factor (pitch) | Nominal max Re 1/s | Design max Re 1/s | Design verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| C1 | design cruise, 3,700 m | 0 | 20.05 | 1.00 | 1.000 | -0.0937 | -0.0509 | stable |
| C2 | 1.2 Vs at the design altitude (loiter turn) | 0 | 18.51 | 1.17 | 1.000 | -0.1028 | -0.0544 | stable |
| C3 | 1.2 Vs at sea level (rail exit), power on | 0 | 15.38 | 1.17 | 1.000 | -0.1359 | -0.0581 | stable |
| C4 | design cruise, 3,700 m | 5 | 20.05 | 1.00 | 0.580 | -0.0622 | -0.0490 | stable |
| C5 | 1.2 Vs at the design altitude (loiter turn) | 5 | 18.51 | 1.17 | 0.580 | +0.1797 | -0.0515 | stable |
| C6 | R-ENV-7 icing speed floor, 3,700 m | 0 | 22.76 | 0.78 | 1.000 | -0.0865 | -0.0476 | stable |

**Design law**

| Loop | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|
| reversion: pitch rate, at elevator | 120° / 13.9 dB | 113° / 13.2 dB | 105° / 13.0 dB | 109° / 14.0 dB | 108° / 13.3 dB | 124° / 15.0 dB |
| reversion: airspeed on elevator | 71° / 23.5 dB | 73° / 23.0 dB | 83° / 25.5 dB | 69° / 21.2 dB | 72° / 20.7 dB | 69° / 24.5 dB |
| pitch attitude, at q_cmd | 73° / 17.2 dB | 73° / 16.8 dB | 76° / 16.0 dB | 66° / 20.2 dB | 65° / 19.8 dB | 73° / 17.8 dB |
| altitude, at theta_cmd | 114° / 14.1 dB | 127° / 14.9 dB | 138° / 18.0 dB | 100° / 12.3 dB | 117° / 13.1 dB | 89° / 13.0 dB |
| airspeed, at throttle (all closed) | 78° / 28.8 dB | 78° / 28.9 dB | 78° / 29.0 dB | 80° / 28.1 dB | 80° / 28.1 dB | 79° / 28.8 dB |
| elevator, all loops closed | 71° / 12.8 dB | 66° / 12.8 dB | 65° / 10.0 dB | 82° / 14.0 dB | 78° / 13.3 dB | 80° / 12.9 dB |
| yaw damper alone, at rudder | 141° / 26.2 dB | 150° / 26.2 dB | |L|<1 / 26.2 dB | 134° / 25.5 dB | 140° / 25.5 dB | 134° / 26.2 dB |
| roll rate (inner), at aileron | 123° / 11.8 dB | 112° / 11.2 dB | |L|<1 / 12.7 dB | 122° / 11.8 dB | 111° / 11.2 dB | |L|<1 / 12.9 dB |
| bank angle, at p_cmd | 96° / 12.4 dB | 97° / 11.9 dB | 96° / 13.3 dB | 95° / 12.3 dB | 96° / 11.7 dB | 93° / 13.3 dB |
| GNSS track, at phi_cmd | 65° / 25.9 dB | 62° / 24.9 dB | 51° / 11.8 dB | 65° / 26.0 dB | 61° / 25.1 dB | 69° / 27.6 dB |
| aileron, all loops closed | 66° / 8.4 dB | 61° / 8.0 dB | 78° / 9.0 dB | 66° / 8.2 dB | 61° / 7.8 dB | 75° / 9.0 dB |
| rudder, all loops closed | 107° / 26.1 dB | 90° / 26.1 dB | 82° / 26.1 dB | 107° / 25.5 dB | 91° / 25.5 dB | 125° / 26.2 dB |

**Nominal law (v1's rules on the new plants)**

| Loop | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|
| pitch rate (inner), at elevator | 34° / 4.4 dB **FAIL** | 37° / 3.8 dB **FAIL** | 42° / 3.0 dB **FAIL** | 1° / 0.1 dB **FAIL** | 5° / 64.3 dB **FAIL** | 33° / 5.3 dB **FAIL** |
| pitch attitude, at q_cmd | 69° / 15.2 dB | 68° / 14.9 dB | 71° / 14.9 dB | 64° / 14.4 dB | 64° / 14.1 dB | 69° / 15.7 dB |
| altitude, at theta_cmd | 98° / 13.5 dB | 112° / 14.2 dB | 135° / 16.8 dB | 92° / 13.6 dB | 103° / 14.3 dB | 82° / 12.3 dB |
| airspeed, at throttle (all closed) | 78° / 25.7 dB | 79° / 25.7 dB | 82° / 25.8 dB | 80° / 25.0 dB | 81° / 25.0 dB | 77° / 25.6 dB |
| elevator, all loops closed | 64° / 4.4 dB **FAIL** | 61° / 3.8 dB **FAIL** | 63° / 3.1 dB **FAIL** | 2° / 0.2 dB **FAIL** | 4° / 28.3 dB **FAIL** | 68° / 5.3 dB **FAIL** |
| yaw damper alone, at rudder | 145° / 26.6 dB | 157° / 26.6 dB | |L|<1 / 26.6 dB | 137° / 25.9 dB | 144° / 25.9 dB | 137° / 26.6 dB |
| roll rate (inner), at aileron | 122° / 10.3 dB | 114° / 9.7 dB | 146° / 11.1 dB | 121° / 10.2 dB | 112° / 9.6 dB | 142° / 11.3 dB |
| bank angle, at p_cmd | 89° / 14.2 dB | 89° / 13.8 dB | 95° / 14.9 dB | 88° / 14.1 dB | 88° / 13.7 dB | 89° / 14.9 dB |
| GNSS track, at phi_cmd | 59° / 21.7 dB | 55° / 20.7 dB | 42° / 10.0 dB **FAIL** | 59° / 21.8 dB | 55° / 20.8 dB | 65° / 23.4 dB |
| aileron, all loops closed | 81° / 10.6 dB | 76° / 10.1 dB | 91° / 10.8 dB | 80° / 10.2 dB | 76° / 10.0 dB | 89° / 10.7 dB |
| rudder, all loops closed | 92° / 26.6 dB | 71° / 26.6 dB | 55° / 26.6 dB | 93° / 25.9 dB | 72° / 25.9 dB | 122° / 26.6 dB |

Both tables are read off the same state-space models whose re-closed eigenvalues are the closed-loop poles; `selfcheck()` re-closes each broken loop algebraically and requires the same roots.

### 3. The notches

| Axis / law | Mode placed at | f Hz | Peak loop gain, no notch dB | With notch dB | ≤ −8 dB |
|---|---|---:|---:|---:|---|
| roll, nominal | low edge | 5.58 | +10.7 | +8.1 | **FAILED** |
| roll, nominal | centre | 6.79 | +8.7 | -10.3 | met |
| roll, nominal | high edge | 8.00 | +6.5 | +3.2 | **FAILED** |
| pitch, nominal | low edge | 4.54 | +13.3 | +10.5 | **FAILED** |
| pitch, nominal | centre | 5.04 | +12.7 | -2.4 | **FAILED** |
| pitch, nominal | high edge | 5.55 | +12.0 | +8.9 | **FAILED** |
| roll, design law | low edge | 5.58 | +10.5 | -5.2 | **FAILED** |
| roll, design law | centre | 6.79 | +8.4 | -11.6 | met |
| roll, design law | high edge | 8.00 | +6.2 | -10.3 | met |
| pitch, design law | low edge | 4.54 | +9.9 | -8.9 | met |
| pitch, design law | centre | 5.04 | +9.4 | -13.3 | met |
| pitch, design law | high edge | 5.55 | +8.7 | -12.0 | met |

Design-law search (structural criterion at 3 mode positions per band, every condition; roll on the post-GVT band (R-FCS-2)):

| Axis | ζp (heave / pitch) | K_max | Admissible crossover | Notch phase there | |
|---|---|---:|---:|---:|---|
| pitch | 1.00 / 0.30 | 0.494 | 1.45 rad/s | -5.5° |  |
| pitch | 1.00 / 0.60 | 0.581 | 3.41 rad/s | -14.7° | **design law** |
| pitch | 1.00 / 1.00 | 0.747 | 4.70 rad/s | -23.5° |  |
| pitch | 1.50 / 0.30 | 0.586 | 3.30 rad/s | -17.5° |  |
| pitch | 1.50 / 0.60 | 0.691 | 4.16 rad/s | -24.0° |  |
| pitch | 1.50 / 1.00 | 0.887 | 5.22 rad/s | -33.3° |  |
| pitch | 2.00 / 0.30 | 0.634 | 3.54 rad/s | -23.7° |  |
| pitch | 2.00 / 0.60 | 0.746 | 4.27 rad/s | -30.2° |  |
| pitch | 2.00 / 1.00 | 0.959 | 5.24 rad/s | -39.6° |  |
| roll | 1.00 | 0.437 | no crossover | — |  |
| roll | 1.50 | 0.519 | 5.24 rad/s | -18.4° | **design law** |
| roll | 2.00 | 0.561 | 5.62 rad/s | -25.1° |  |

One notch spanning 4.54–8.00 Hz in both gyros: pitch +7.0 dB, roll +3.3 dB — does not cover both. The roll loop crosses at 0.53× the roll-mode break (9.8 rad/s): it cannot shape the roll mode (`sys` agrees); the yaw damper holds the dutch roll at ζ 0.81.

### 4. Terrain-following at 3,200 m AGL

| Terrain m | MSL m | V m/s | RoC m/s | Max slope ° | Hot RoC m/s | Hot slope ° |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3,200 | 19.54 | 1.86 | 5.46 (9.6%) | 1.95 | 5.39 |
| 500 | 3,700 | 20.05 | 1.90 | 5.45 (9.5%) | 1.92 | 5.17 |
| 1,000 | 4,200 | 20.59 | 1.95 | 5.43 (9.5%) | 1.79 | 4.69 |
| 1,500 | 4,700 | 21.15 | 1.99 | 5.41 (9.5%) | 1.66 | 4.22 |
| 2,000 | 5,200 | 21.73 | 1.96 | 5.18 (9.1%) | 1.52 | 3.75 |
| 2,500 | 5,700 | 22.33 | 1.82 | 4.69 (8.2%) | 1.37 | 3.29 |

| Ridge flank | Run km | Reactive AGL min m | Preview start km | Climb Wh | Recovered on descent Wh |
|---:|---:|---:|---:|---:|---:|
| 5% | 10.00 | 3,200 | 0.00 | 150.3 | 123.5 |
| 10% | 5.00 | 3,175 | 0.27 | 150.3 | 73.6 |
| 20% | 2.50 | 2,937 | 2.77 | 150.3 | 36.8 |
| 40% | 1.25 | 2,819 | 4.02 | 150.3 | 18.4 |

The altitude loop crosses at 0.23 rad/s and follows the maximum climb ramp 35 m low; `isr`'s AGL knowledge is 3.2 m (GNSS-DEM) / 12.1 m (baro-DEM) against the F.7E's 5 m. 100 m of AGL command costs 30.1 Wh = 1.3 min of station.

### 5. Envelope limits, failures and reversion

* **Icing floor (R-ENV-7, enforced here):** 22.76 m/s TAS with the ice flag, 18.51 m/s clean, ceiling 28.97 m/s TAS; iced power 2087 W at the floor; design-law margins there all met.
* **Rate-only reversion:** nominal (throttle on airspeed) divergent; design law (elevator on airspeed) stable at every condition; roll spiral +0.1098 → +0.0572 1/s, T₂ 12.1 s.
* **GNSS loss:** dead-reckoning 1.70 m/s 1σ, 102 m per minute.
* **Air data (pitot icing):** `env` needs 14.0 W, `sys` budgets 14.0 W; synthetic airspeed flies 25.5 m/s against the 20.0 m/s cruise (1.32× power).
* **Deployment arming:** upset floor 417 m AGL, level deployment 290 m AGL (`rec`); climb-out RoC 1.65 m/s → 252 s below the floor.
* **Motor out:** L/D 15.10 at 20.21 m/s, sink 1.34 m/s, 42.0 km to the upset floor.

| Headwind m/s | Ground speed m/s | Lost-link reach km | Wh from the C2 edge | Wh per km home |
|---:|---:|---:|---:|---:|
| 0 | 20.1 | 27.0 | 3,159 | 18.9 |
| 5 | 15.1 | 20.3 | 4,192 | 25.2 |
| 10 | 10.1 | 13.5 | 6,255 | 37.8 |
| 15 | 5.1 | 6.8 | 12,398 | 75.2 |

| Headwind m/s | Glide reach km |
|---:|---:|
| 0 | 42.0 |
| 5 | 31.6 |
| 10 | 21.2 |
| 15 | 10.8 |

### 6. Re-baseline 2 convergence

Layer 1 carries no `fcs` snapshot; these are the figures this file derives that layer 1 or a sibling also states.

| Figure | fcs | Other | Delta | Tolerance | Verdict | Source |
|---|---:|---:|---:|---:|---|---|
| RoC at the design point, full throttle (m/s) | 1.904 | 1.906 | -0.1% | 5% | converged | prop.wot_point vs pd.shaft_power_available |
| Wh per metre of climb at cruise (Wh/m) | 0.301 | 0.307 | -2.0% | 15% | converged | prop.trim_point vs pd's cruise chain |
| pitot heater, icing (W) | 14.009 | 14.009 | +0.0% | 5% | converged | sys.PITOT_HEAT_W vs env.P_PITOT_ICING_W (A-23) |

### 7. Assurance allocation — none exists yet

| Function | Worst credible effect | Class | DO-178C level |
|---|---|---|---|
| inner loops, surface commands, servo drive | loss of control, impact | catastrophic | A |
| attitude / air-data / nav estimation (EKF) | wrong state fed to the loops | catastrophic | A |
| guidance: waypoints, terrain-follow, track | flight into terrain, fly-away | hazardous | B |
| contingency: lost link, geofence, RTH, bingo | fly-away beyond the area | hazardous | B |
| recovery: canopy deployment logic | uncontrolled descent | hazardous | B |
| propulsion: ESC command, energy monitor | forced landing off the point | major | C |
| payload: gimbal, Starlink, Jetson ISR | loss of the mission product | no effect | E |
| ground station display and command entry | wrong command accepted | major | C |

### 8. Requirements

| ID | Requirement |
|---|---|
| R-FCS-1 | Broken-loop frequency sweeps (chirp at each actuator and outer command) in HIL and in flight at the design cruise, 1.2 Vs and the icing floor, fits 0 and 5; acceptance >= 6 dB / 45 deg on every loop of section 3b, measured. |
| R-FCS-2 | GVT on the built airframe, notches re-centred on the measured wing, tail-heave and tail-pitch modes; acceptance: inner-loop gain <= -8 dB over each measured mode +/- its scatter with the notch in; each mode located within +/- 0.79 Hz (wing) and +/- 0.50 Hz (tail heave) — what the design law's notches cover; the roll law rests on it: on flutter's un-measured band the roll-rate loop has no crossover; and the modal gain at each gyro measured (the ASSUMED proportional-to-DC-gain rule replaced). |
| R-FCS-3 | Servo-in-the-loop HIL at -40 C after a soak: bandwidth >= 6 Hz and total latency <= 17.5 ms, else section 3 re-run on the measured values; the power-on elevator trim step at release flown through the attitude integrator. |
| R-FCS-4 | Flight test of the bank hold on the spiral as it is: bank within 5 deg for 60 s hands-off (dyn's R-DYN-5 fcs branch); the rate-only reversion (airspeed on elevator) flown for 60 s and handed to a second attitude source within 12 s. |
| R-FCS-5 | GNSS-denied flight of 15 min: dead-reckoning drift within 3066 m (2-sigma of section 8). |
| R-FCS-6 | Heated pitot in an icing tunnel at env's design point: clear for the 20 min exposure on the installed heater (>= 14.0 W); synthetic-airspeed reversion flown in clear air at the 25.5 m/s TAS floor. |
| R-FCS-7 | Energy-to-home (bingo) and glide-reach logic in HIL with wind; lost-link flight test from >= 20 km, energy used within the model's. |
| R-FCS-8 | Turret stabilisation loop (20 Hz class) checked against the 5.0, 6.8 and 9.2 Hz modes (notch or isolating mount) on a shaker. |
| R-FCS-9 | Terrain-following over a surveyed ridge: AGL error and preview climb against section 7; Wh per metre from the pack log within 15% of 0.301. |
| R-FCS-10 | Software plan (PSAC) with the level allocation of section 9 agreed before release software flies. |
| R-FCS-11 | An ice-flag input (ice detector or declared visible moisture in R-ENV-7's band) and the airspeed-command limiter in HIL: the law holds >= 22.8 m/s TAS within 0.5 m/s from the flag and the exit is flown inside env's 15 min. |
| R-FCS-12 | Deployment arming on rec's floors in HIL: upset auto-deploy credited at >= 417 m AGL, glide and contingency paths terminate there, level recovery at 290 m AGL; the 252 s climb-out exposure below the upset floor accepted by `ops` in its hazard areas. |

### Calculator listing

```
==========================================================================================
FISCHER 26E — LAYER 3 `fcs`: FLIGHT CONTROL LAWS, MARGINS, TERRAIN-FOLLOWING, THE NOTCH
==========================================================================================
  siblings imported (guarded):
    fischer26e_dyn.py     FOUND   state matrices, control derivatives, servos, turbulence
    fischer26e_flutter.py FOUND   first wing and tail modes, the published notch band
    fischer26e_sys.py     FOUND   servo, latency, modal gain, ASE rules, C2 range, pitot heat
    fischer26e_env.py     FOUND   pitot icing power and catch, the iced polar
    fischer26e_isr.py     FOUND   AGL error budget (GNSS-DEM, baro-DEM, F.7E figure)
    fischer26e_prop.py    FOUND   full-throttle climb at cruise speed, trim power
    fischer26e_rec.py     FOUND   upset and level-flight deployment floors (arming)
  MTOW 65.08 kg (pd), cruise 20.05 m/s TAS at 3,700 m MSL (pd, R-PD-VC), 3,200 m AGL,
  1.5 h on station required (pd.T_ONSTATION_REQ, in clear air per R-ENV-7), span 6.86 m, S 4.70
      m^2

==========================================================================================
1. THE LINEAR MODELS  (dyn's state matrices + control columns built here)
==========================================================================================
  states: longitudinal (u, w, q, theta, h), stability axes; lateral (beta, p, r, phi, psi).
  control columns from dyn's C_L_de, C_m_de, C_l_da, C_n_da, C_n_dr, C_y_dr, C_l_dr with the
  same w-dot and I_xz-primed forms dyn's A uses; thrust along x with dyn's thrust-line offset.
  elevator in the loops is NOSE-UP positive (de_nu = -de, dyn's C_m_de -0.7383/rad)

  condition                      fit  V m/s   q Pa    M_de   Z_de    L_da   N_da   N_dr     M_T
  design cruise, 3,700 m           0  20.05  170.0   -6.65  -3.02    23.0  -1.17   1.60 +0.0004
  1.2 Vs at the design altitude    0  18.51  144.8   -5.67  -2.58    19.6  -1.27   1.36 +0.0004
  1.2 Vs at sea level (rail exi    0  15.38  144.8   -8.90  -4.05    19.6  -1.27   1.36 +0.0004
  design cruise, 3,700 m           5  20.05  170.0   -7.13  -3.30    24.2  -1.17   1.72 +0.0005
  1.2 Vs at the design altitude    5  18.51  144.8   -6.07  -2.82    20.6  -1.27   1.47 +0.0005
  R-ENV-7 icing speed floor, 3,    0  22.76  219.1   -8.57  -3.90    29.7  -0.96   2.06 +0.0004
  units: M_de 1/s^2 per rad, Z_de m/s^2 per rad, L/N 1/s^2 per rad (primed), M_T 1/(kg m) per N
  fit 0 = full set: cooled gimbal, Starlink, masts, dome; fit 5 = salvage gimbal, no Starlink,
      masts removed

  open-loop roots, this file's Hessenberg-QR on dyn's A, against dyn's own char-poly roots:
    design cruise, 3,700 m          long -2.490+/-2.419j, -0.009+/-0.546j
                                    lat  -9.8359, -0.470+/-1.940j, +0.1098
    1.2 Vs at the design altitude   long -2.314+/-2.243j, -0.004+/-0.589j
                                    lat  -8.9768, -0.509+/-1.849j, +0.1371
    1.2 Vs at sea level (rail exit  long -3.351+/-2.765j, -0.026+/-0.667j
                                    lat  -10.7691, -0.628+/-1.842j, +0.1609
    worst disagreement with dyn over all 6 conditions: 4.1e-15 1/s

  SENSORS AND ACTUATORS IN EVERY LOOP
    gyro (p, q, r) and AHRS attitude: first-order 20 Hz digital LPF (tau 8.0 ms, ASSUMED)
    height: EKF (baro + accel) lag 0.20 s (ASSUMED); airspeed filter 0.30 s (ASSUMED)
    GNSS track: 0.20 s latency as a 2nd-order Pade delay (ASSUMED)
    computation + IMU sample + servo pulse: 17.5 ms, 2nd-order Pade (sys)
    servo: 2nd order, 6 Hz (37.7 rad/s), zeta 0.7 (sys)
    thrust: first-order 0.15 s (ASSUMED)
    aileron (per side)     UAV industrial, 150 g          300 deg/s: linear below  8.0 deg
    elevator (one surface) UAV industrial, 200 g          300 deg/s: linear below  8.0 deg
    rudder (per fin)       UAV industrial, 150 g          300 deg/s: linear below  8.0 deg
    (dyn's servo picks, no-load slew; below that amplitude at 6 Hz the servo is not
        rate-limited)
    structural mode in each gyro path: 1 mode, zeta 0.02, modal gain 0.15 x the rigid
    reference gain (sys); wing 6.79 Hz (flutter.NOTCH_WING_HZ) in the roll gyro,
    tail heave 5.04 Hz (flutter.NOTCH_TAIL_HZ) in the pitch gyro

==========================================================================================
2. THE CONTROL LAWS AND THEIR GAINS  (successive loop closure at the design cruise, full fit)
==========================================================================================
  longitudinal: theta_cmd = -K_h h_m;  q_cmd = K_th (1 + w_i/s)(theta_cmd - theta_m);
                de_nu = s K_q (q_cmd - N_tail(q_m));  T = K_V (1 + w_iV/s)(V_cmd - V_m)
  lateral:      phi_cmd = -K_chi chi_m (GNSS course);  p_cmd = K_phi (phi_cmd - phi_m);
                da = s K_p (p_cmd - N_wing(p_m));  dr = -s K_r washout(r_m)
  reversion:    q_cmd = K_Ve (1 + T_Ve s) V_m (airspeed on elevator, throttle held) when the
                attitude reference is lost; roll keeps its rate loop and yaw damper
  s = q_ref/q (q_ref 170.0 Pa) x, in the DESIGN LAW, the fit factor: the fit's rate-loop DC
  gain normalised to the full fit's (it carries I_yy / I_xx AND the fit's static margin):
    fit 0  full set: cooled gimbal, Starlink, masts, do  I_xx  63.69 I_yy  62.49 kg m^2, CG 25%
        MAC -> pitch x1.000, roll x1.000
    fit 5  salvage gimbal, no Starlink, masts removed    I_xx  60.70 I_yy  56.29 kg m^2, CG 36%
        MAC -> pitch x0.580, roll x0.998

  rules (ASSUMED separations): inner <= servo/3 and <= band-low-edge f1/5; attitude = inner/3;
  outer = attitude/5; PI zeros at crossover/5; yaw damper for dutch-roll zeta 0.5 with the roll
      loops closed; reversion speed loop at the altitude loop's crossover,
  lead zero at crossover/1. The DESIGN LAW caps each inner gain at the structural ceiling of
      section 5.
  gain   unit            nominal  wc r/s    DESIGN  wc r/s  loop
  K_q    rad/(rad/s)      0.8533   5.703    0.5814   3.408  pitch-rate
  K_th   1/s              2.8913   1.901    1.9324   1.136  attitude
  K_h    rad/m            0.0208   0.380    0.0183   0.227  altitude
  K_V    N/(m/s)         34.4302   0.380   24.1501   0.227  airspeed
  K_Ve   rad/s/(m/s)      0.0064   0.380    0.0158   0.227  reversion speed
  K_p    rad/(rad/s)      0.5324   7.010    0.5192   5.217  roll-rate
  K_phi  1/s              4.4559   2.337    3.6726   1.739  bank
  K_chi  rad/rad          0.9790   0.467    0.7100   0.348  track
  K_r    rad/(rad/s)      0.7876      --    0.8246      --  yaw damper, washout 1.0 s
  PI zeros: attitude 0.380 / 0.227 rad/s, airspeed 0.076 / 0.045 rad/s (nominal / design); T_Ve
      4.40 s
  design law, pitch: the rule's crossover (5.70 rad/s) is above the structural ceiling; the
      gain is capped there -> 3.41 rad/s
  design law, roll: the rule's crossover (6.34 rad/s) is above the structural ceiling; the gain
      is capped there -> 5.22 rad/s

==========================================================================================
3. STABILITY MARGINS — MIL-F-9490D: 6 dB / 45 deg on every loop, broken one at a time
==========================================================================================
  L(jw) swept 0.001..300 rad/s (490 points, dense round the structural modes),
  crossings refined by bisection. wc = rigid-body gain crossover rad/s; PM = the smallest
  distance of any crossover from -1, deg; GM+ = gain-increase margin dB; GM- = gain-reduction
  margin dB (low-frequency phase crossings with |L| > 1: integrators, the unstable spiral).
  Condition 6 is R-ENV-7's icing speed floor (env.R_ENV_7), flown on the clean law.

  3a. THE NOMINAL LAW — v1's rules on the re-baselined plants: q schedule only, flutter's
      published notches, inner crossover on the mode's band edge. What A-37 found, re-run.

  NOMINAL — CONDITION 1: design cruise, 3,700 m, fit 0, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.70   34.5    4.4     --  FAILED -1.6dB @35.39
    pitch attitude, at q_cmd                 1.90   68.8   15.2     --  MET
    altitude, at theta_cmd                   0.38   98.2   13.5     --  MET
    airspeed, at throttle (all closed)       0.38   78.3   25.7     --  MET
    elevator, all loops closed               6.19   63.7    4.4   37.1  FAILED -1.6dB @35.34
    yaw damper alone, at rudder              2.33  145.2   26.6     --  MET (PM at 1.78)
    roll rate (inner), at aileron            7.01  122.2   10.3     --  MET
    bank angle, at p_cmd                     2.34   89.0   14.2     --  MET
    GNSS track, at phi_cmd                   0.47   59.3   21.7     --  MET
    aileron, all loops closed                9.09   80.7   10.6   27.0  MET
    rudder, all loops closed                 2.08   92.3   26.6     --  MET (PM at 1.03)

  NOMINAL — CONDITION 2: 1.2 Vs at the design altitude (loiter turn), fit 0, V 18.51 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.69   37.0    3.8     --  FAILED -2.2dB @35.40
    pitch attitude, at q_cmd                 1.97   68.2   14.9     --  MET
    altitude, at theta_cmd                   0.30  111.9   14.2     --  MET
    airspeed, at throttle (all closed)       0.35   79.4   25.7     --  MET
    elevator, all loops closed               6.17   61.3    3.8   37.1  FAILED -2.2dB @35.35
    yaw damper alone, at rudder              2.16  157.0   26.6     --  MET (PM at 1.79)
    roll rate (inner), at aileron            7.88  113.7    9.7     --  MET
    bank angle, at p_cmd                     2.41   89.1   13.8     --  MET
    GNSS track, at phi_cmd                   0.51   54.7   20.7     --  MET
    aileron, all loops closed                9.64   76.3   10.1   24.0  MET
    rudder, all loops closed                 1.96   70.8   26.6     --  MET (PM at 0.89)

  NOMINAL — CONDITION 3: 1.2 Vs at sea level (rail exit), power on, fit 0, V 15.38 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          8.16   41.6    3.0     --  FAILED -3.0dB @35.40
    pitch attitude, at q_cmd                 1.96   71.2   14.9     --  MET
    altitude, at theta_cmd                   0.15  135.5   16.8     --  MET
    airspeed, at throttle (all closed)       0.32   82.3   25.8     --  MET
    elevator, all loops closed               8.59   62.6    3.1   36.1  FAILED -2.9dB @35.33
    yaw damper alone, at rudder              none  |L|<1   26.6     --  MET
    roll rate (inner), at aileron            5.04  146.3   11.1     --  MET
    bank angle, at p_cmd                     2.03   94.7   14.9     --  MET
    GNSS track, at phi_cmd                   0.59   41.7   10.0     --  FAILED -3.3deg @0.59
    aileron, all loops closed                8.15   91.3   10.8   18.2  MET
    rudder, all loops closed                 1.79   55.0   26.6     --  MET (PM at 0.80)

  NOMINAL — CONDITION 4: design cruise, 3,700 m, fit 5, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.53    1.5    0.1     --  FAILED -5.9dB @35.42
    pitch attitude, at q_cmd                 2.16   64.4   14.4     --  MET
    altitude, at theta_cmd                   0.41   92.1   13.6     --  MET
    airspeed, at throttle (all closed)       0.45   79.5   25.0     --  MET
    elevator, all loops closed               6.04    1.7    0.2   37.6  FAILED -5.8dB @35.39
    yaw damper alone, at rudder              2.45  136.8   25.9     --  MET (PM at 1.72)
    roll rate (inner), at aileron            7.29  120.9   10.2     --  MET
    bank angle, at p_cmd                     2.35   88.2   14.1     --  MET
    GNSS track, at phi_cmd                   0.46   59.1   21.8     --  MET
    aileron, all loops closed                9.39   80.3   10.2   28.0  MET
    rudder, all loops closed                 2.18   92.8   25.9     --  MET (PM at 1.03)

  NOMINAL — CONDITION 5: 1.2 Vs at the design altitude (loiter turn), fit 5, V 18.51 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.53    4.6   64.3    0.5  FAILED -5.5dB @35.42
    pitch attitude, at q_cmd                 2.21   63.9   14.1     --  MET
    altitude, at theta_cmd                   0.35  103.2   14.3     --  MET
    airspeed, at throttle (all closed)       0.43   81.3   25.0     --  MET
    elevator, all loops closed               6.04    4.5   28.3    0.5  FAILED -5.5dB @35.39
    yaw damper alone, at rudder              2.31  143.7   25.9     --  MET (PM at 1.69)
    roll rate (inner), at aileron            8.20  112.1    9.6     --  MET
    bank angle, at p_cmd                     2.43   88.2   13.7     --  MET
    GNSS track, at phi_cmd                   0.50   54.6   20.8     --  MET
    aileron, all loops closed                9.98   75.6   10.0   25.0  MET
    rudder, all loops closed                 2.06   72.3   25.9     --  MET (PM at 0.88)

  NOMINAL — CONDITION 6: R-ENV-7 icing speed floor, 3,700 m, fit 0, V 22.76 m/s, q-schedule
      x0.78
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.69   32.6    5.3     --  FAILED -12.4deg @0.32
    pitch attitude, at q_cmd                 1.78   69.4   15.7     --  MET
    altitude, at theta_cmd                   0.49   81.7   12.3     --  MET
    airspeed, at throttle (all closed)       0.41   76.9   25.6     --  MET
    elevator, all loops closed               6.21   68.2    5.3   36.7  FAILED -0.7dB @35.33
    yaw damper alone, at rudder              2.56  137.4   26.6     --  MET (PM at 1.88)
    roll rate (inner), at aileron            4.96  142.2   11.3     --  MET
    bank angle, at p_cmd                     2.18   89.4   14.9     --  MET
    GNSS track, at phi_cmd                   0.41   64.7   23.4     --  MET
    aileron, all loops closed                8.01   88.7   10.7   31.1  MET
    rudder, all loops closed                 2.30  122.4   26.6     --  MET (PM at 1.39)

  NOMINAL LAW: 66 cells, 53 MET, 13 FAILED; closed loop FAILED
    phugoid / low-frequency: C3 chi, C6 q
    structural (the mode through the notch): C1 q, C1 e_all, C2 q, C2 e_all, C3 q, C3 e_all, C4
        q, C4 e_all, C5 q, C5 e_all, C6 e_all
  A-37 RE-EVALUATED on the new plants: the fit-5 aileron cells now MEET 6 dB (worst GM+ 10.05
      dB; fit 5 I_xx is 0.953 x fit 0's);
  the pitch-rate-alone loop (v1's reversion) fails at 6 of 6 conditions; its PM at the phugoid
      crossing
  is short of 45 deg at 4 of them (the structural GM is the larger deficit elsewhere).

  3b. THE DESIGN LAW — fit schedule, the searched notch sets, sys's roll ceiling, inner gains
      at the structural ceiling, the re-tuned reversion (airspeed on elevator, throttle held).

  DESIGN — CONDITION 1: design cruise, 3,700 m, fit 0, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.44  120.1   13.9     --  MET (PM at 0.27)
    reversion: airspeed on elevator          0.60   71.0   23.5     --  MET
    pitch attitude, at q_cmd                 1.14   73.1   17.2     --  MET
    altitude, at theta_cmd                   0.23  114.3   14.1     --  MET
    airspeed, at throttle (all closed)       0.23   78.1   28.8     --  MET
    elevator, all loops closed               4.41   70.9   12.8   32.4  MET
    yaw damper alone, at rudder              2.39  140.8   26.2     --  MET (PM at 1.74)
    roll rate (inner), at aileron            5.22  122.6   11.8     --  MET
    bank angle, at p_cmd                     1.74   96.3   12.4     --  MET
    GNSS track, at phi_cmd                   0.35   65.1   25.9     --  MET
    aileron, all loops closed                8.43   66.3    8.4   26.4  MET
    rudder, all loops closed                 2.16  106.9   26.1     --  MET (PM at 1.12)

  DESIGN — CONDITION 2: 1.2 Vs at the design altitude (loiter turn), fit 0, V 18.51 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       2.94  112.9   13.2     --  MET
    reversion: airspeed on elevator          0.62   73.1   23.0     --  MET
    pitch attitude, at q_cmd                 1.19   72.9   16.8     --  MET
    altitude, at theta_cmd                   0.15  127.2   14.9     --  MET
    airspeed, at throttle (all closed)       0.21   77.5   28.9     --  MET
    elevator, all loops closed               4.46   66.4   12.8   31.8  MET
    yaw damper alone, at rudder              2.23  150.3   26.2     --  MET (PM at 1.74)
    roll rate (inner), at aileron            6.02  112.0   11.2     --  MET
    bank angle, at p_cmd                     1.83   97.3   11.9     --  MET
    GNSS track, at phi_cmd                   0.38   61.6   24.9     --  MET
    aileron, all loops closed                8.86   61.2    8.0   23.8  MET
    rudder, all loops closed                 2.02   89.5   26.1     --  MET (PM at 0.94)

  DESIGN — CONDITION 3: 1.2 Vs at sea level (rail exit), power on, fit 0, V 15.38 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       4.35  105.0   13.0     --  MET
    reversion: airspeed on elevator          0.66   83.2   25.5     --  MET
    pitch attitude, at q_cmd                 1.22   75.5   16.0     --  MET
    altitude, at theta_cmd                   0.06  138.3   18.0     --  MET
    airspeed, at throttle (all closed)       0.18   77.9   29.0     --  MET
    elevator, all loops closed               5.97   65.3   10.0   29.9  MET
    yaw damper alone, at rudder              none  |L|<1   26.2     --  MET
    roll rate (inner), at aileron            none  |L|<1   12.7     --  MET
    bank angle, at p_cmd                     1.30   96.2   13.3     --  MET
    GNSS track, at phi_cmd                   0.45   50.6   11.8     --  MET
    aileron, all loops closed                7.67   77.8    9.0   19.0  MET
    rudder, all loops closed                 1.87   81.9   26.1     --  MET (PM at 0.82)

  DESIGN — CONDITION 4: design cruise, 3,700 m, fit 5, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.04  108.5   14.0     --  MET
    reversion: airspeed on elevator          0.53   69.4   21.2     --  MET
    pitch attitude, at q_cmd                 1.07   65.7   20.2     --  MET
    altitude, at theta_cmd                   0.31  100.1   12.3     --  MET
    airspeed, at throttle (all closed)       0.27   80.2   28.1     --  MET
    elevator, all loops closed               2.19   81.6   14.0   33.3  MET
    yaw damper alone, at rudder              2.51  133.6   25.5     --  MET (PM at 1.69)
    roll rate (inner), at aileron            5.32  121.9   11.8     --  MET
    bank angle, at p_cmd                     1.80   95.2   12.3     --  MET
    GNSS track, at phi_cmd                   0.34   64.9   26.0     --  MET
    aileron, all loops closed                8.61   65.9    8.2   27.4  MET
    rudder, all loops closed                 2.26  107.0   25.5     --  MET (PM at 1.12)

  DESIGN — CONDITION 5: 1.2 Vs at the design altitude (loiter turn), fit 5, V 18.51 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.16  107.7   13.3     --  MET
    reversion: airspeed on elevator          0.55   71.8   20.7     --  MET
    pitch attitude, at q_cmd                 1.11   65.2   19.8     --  MET
    altitude, at theta_cmd                   0.22  116.5   13.1     --  MET
    airspeed, at throttle (all closed)       0.25   80.4   28.1     --  MET
    elevator, all loops closed               2.37   77.7   13.3   33.3  MET
    yaw damper alone, at rudder              2.37  139.7   25.5     --  MET (PM at 1.65)
    roll rate (inner), at aileron            6.15  111.1   11.2     --  MET
    bank angle, at p_cmd                     1.88   95.8   11.7     --  MET
    GNSS track, at phi_cmd                   0.38   61.4   25.1     --  MET
    aileron, all loops closed                9.06   60.7    7.8   24.8  MET
    rudder, all loops closed                 2.13   90.7   25.5     --  MET (PM at 0.93)

  DESIGN — CONDITION 6: R-ENV-7 icing speed floor, 3,700 m, fit 0, V 22.76 m/s, q-schedule x0.78
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.06  123.8   15.0     --  MET
    reversion: airspeed on elevator          0.55   69.0   24.5     --  MET
    pitch attitude, at q_cmd                 1.05   73.1   17.8     --  MET
    altitude, at theta_cmd                   0.38   89.4   13.0     --  MET
    airspeed, at throttle (all closed)       0.25   78.8   28.8     --  MET
    elevator, all loops closed               4.19   80.5   12.9   33.4  MET
    yaw damper alone, at rudder              2.61  134.0   26.2     --  MET (PM at 1.85)
    roll rate (inner), at aileron            none  |L|<1   12.9     --  MET
    bank angle, at p_cmd                     1.61   93.3   13.3     --  MET
    GNSS track, at phi_cmd                   0.30   69.2   27.6     --  MET
    aileron, all loops closed                7.58   75.4    9.0   30.1  MET
    rudder, all loops closed                 2.39  125.4   26.2     --  MET (PM at 1.46)

  DESIGN LAW: 72 cells, 72 MET, 0 FAILED; closed loop ALL STABLE
  the reversion rows: all MET — the pitch-rate-only law's phugoid crossing is gone once
      airspeed feeds the elevator.
  what the design law costs: pitch-rate crossover 5.70 -> 3.41 rad/s, roll-rate 7.01 -> 5.22
      rad/s, altitude 0.38 -> 0.23 rad/s, track 0.47 -> 0.35 rad/s

==========================================================================================
4. CLOSED-LOOP POLES — every loop closed, both axes, every condition
==========================================================================================
  condition                        fit   n nominal Re  design Re   DR wn / zeta  verdict
  design cruise, 3,700 m             0  45    -0.0937    -0.0509   1.77 / 0.809  stable
  1.2 Vs at the design altitude (    0  45    -0.1028    -0.0544   1.83 / 0.859  stable
  1.2 Vs at sea level (rail exit)    0  45    -0.1359    -0.0581   1.95 / 0.802  stable
  design cruise, 3,700 m             5  45    -0.0622    -0.0490   1.86 / 0.808  stable
  1.2 Vs at the design altitude (    5  45     0.1797    -0.0515   1.90 / 0.856  stable
  R-ENV-7 icing speed floor, 3,70    0  45    -0.0865    -0.0476   1.89 / 0.667  stable
  (max Re = the rightmost closed-loop root, 1/s; DR = the dutch roll, design law)
  -> nominal law FAILED; DESIGN LAW ALL STABLE.
  the open-loop spiral (+0.1098 1/s, T_double 6.3 s, dyn R-DYN-5) is closed by the bank loop:
  R-DYN-5's 'fcs demonstrates a bank hold' branch is met ANALYTICALLY, flight test R-FCS-4.
  design cruise, full fit: 22 longitudinal roots, slowest -0.0509, -0.173+/-0.092j,
      -0.452+/-0.777j
                          23 lateral roots, slowest -0.493+/-0.612j, -1.1200, -1.436+/-1.044j
  dutch roll closed loop zeta >= 0.667 at every condition against R-DYN-3's 0.08 (open loop
      0.235): MET

==========================================================================================
5. THE STRUCTURAL NOTCHES — flutter's first modes, now close together, and what they cost
==========================================================================================
  modes (flutter): tail heave 5.04 Hz band 4.54-5.55 (pitch gyro); wing bending 6.79 Hz band
  5.58-8.00 (roll gyro); tail pitch 9.23 Hz band 8.31-10.16 (pitch gyro); tail roll 6.22 Hz
      (roll gyro)
  structural criterion (sys, MIL-F-9490D): inner-loop |L| <= -8 dB over 0.7-1.4 f of the mode,
      one mode per gyro path, zeta 0.02, modal gain 0.15 x the rigid DC gain

  ROLL, nominal law, flutter's published notch: 6.79 Hz zeta_p 0.179 (-3 dB 2.43 Hz), 20 dB deep
    rigid crossover 7.01 rad/s (1.12 Hz) = f1 / 6.1; notch phase there -3.11 deg (a COST:
        negative)
    rigid loop PM 121.0 deg without the notch, 118.1 deg with it; with the mode too 122.2 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       5.58 Hz                 8.1       10.7   FAILED
      centre         6.79 Hz               -10.3        8.7   MET
      high edge      8.00 Hz                 3.2        6.5   FAILED
    holds 8 dB while the mode is within +/- 0.09 Hz of centre; flutter's band is +/- 1.21 Hz:
        the GVT must pin f1 that closely (R-FCS-2)

  PITCH, nominal law, flutter's published notch: 5.04 Hz zeta_p 0.100 (-3 dB 1.01 Hz), 20 dB
      deep
    rigid crossover 5.70 rad/s (0.91 Hz) = f1 / 5.6; notch phase there -1.92 deg (a COST:
        negative)
    rigid loop PM 93.1 deg without the notch, 91.1 deg with it; with the mode too 94.2 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       4.54 Hz                10.5       13.3   FAILED
      centre         5.04 Hz                -2.4       12.7   FAILED
      high edge      5.55 Hz                 8.9       12.0   FAILED
    even on the nominal mode the notch does not hold 8 dB at this gain

  ROLL, DESIGN LAW notch set: 6.79 Hz zeta_p 1.500 (-3 dB 20.37 Hz), 20 dB deep
    rigid crossover 5.22 rad/s (0.83 Hz) = f1 / 8.2; notch phase there -18.29 deg (a COST:
        negative)
    rigid loop PM 125.4 deg without the notch, 120.1 deg with it; with the mode too 122.6 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       5.58 Hz                -5.2       10.5   FAILED
      centre         6.79 Hz               -11.6        8.4   MET
      high edge      8.00 Hz               -10.3        6.2   MET
    holds 8 dB while the mode is within +/- 0.79 Hz of centre; flutter's band is +/- 1.21 Hz:
        the GVT must pin f1 that closely (R-FCS-2)

  PITCH, DESIGN LAW notch set: 5.04 Hz zeta_p 1.000 (-3 dB 10.08 Hz), 9.23 Hz zeta_p 0.600 (-3
      dB 11.08 Hz), 20 dB deep
    rigid crossover 3.41 rad/s (0.54 Hz) = f1 / 9.3; notch phase there -14.67 deg (a COST:
        negative)
    rigid loop PM 121.5 deg without the notch, 109.8 deg with it; with the mode too 112.0 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       4.54 Hz                -8.9        9.9   MET
      centre         5.04 Hz               -13.3        9.4   MET
      high edge      5.55 Hz               -12.0        8.7   MET
    holds 8 dB while the mode is within +/- 0.50 Hz of centre; flutter's band is +/- 0.50 Hz:
        COVERED

  CAN ONE NOTCH COVER BOTH? The tail-heave and wing modes are 1.75 Hz apart; one notch spanning
  4.54-8.00 Hz (centre 6.03 Hz, zeta_p 0.288) in both gyro paths, design-law gains:
    pitch  worst peak over its band   +7.0 dB   phase -2.7 deg at 3.41 rad/s
    roll   worst peak over its band   +3.3 dB   phase -4.2 deg at 5.22 rad/s
    -> NO: a notch as wide as both bands is too shallow at each band edge; the design law keeps
        one set per gyro path

  sys's crossover ceiling (R-SYS-9, f_struct/5 on the lowest mode): 6.34 rad/s; this file's v1
      roll rule gives 7.01 rad/s
    -> the ceiling BINDS the roll rule (+10.6%); the design law takes min(rule, ceiling) = 6.34
        rad/s — and then the structural ceiling below binds harder

  THE DESIGN LAW'S SEARCH — admissible inner gain K_max = 10^(-8/20) / max|L_unit| over 3 mode
      positions per band,
  all 6 conditions, fit schedule on; wc = the crossover K_max allows; phase = the notches at
      that wc (budget 20 deg)
    PITCH (tail heave + tail pitch notches, both bands):
       zeta_p heave zeta_p pitch    K_max   wc r/s  phase deg
               1.00         0.30    0.494     1.45       -5.5
               1.00         0.60    0.581     3.41      -14.7  <- design law
               1.00         1.00    0.747     4.70      -23.5
               1.50         0.30    0.586     3.30      -17.5
               1.50         0.60    0.691     4.16      -24.0
               1.50         1.00    0.887     5.22      -33.3
               2.00         0.30    0.634     3.54      -23.7
               2.00         0.60    0.746     4.27      -30.2
               2.00         1.00    0.959     5.24      -39.6
    ROLL (wing notch; wing and tail-roll modes), on post-GVT band (R-FCS-2) 6.11-7.47 Hz:
      on flutter's full band 5.58-8.00 Hz NO width leaves the roll-rate loop a crossover: the
          law rests on the GVT (+/- 10%)
             zeta_p    K_max   wc r/s  phase deg
               1.00    0.437     none         --
               1.50    0.519     5.24      -18.4  <- design law
               2.00    0.561     5.62      -25.1
    design law as built (yaw damper in): worst structural peak pitch -8.0 dB, roll -8.0 dB
    (the fit schedule matters here: fit 5's aft CG gives it 1.72x the full fit's pitch DC gain,
        so the modal path — ASSUMED proportional to it — is that much stronger)

  CAN THE NOTCHED ROLL LOOP STILL CONTROL THE MODES DYN GIVES?
    roll mode: tau_R 0.102 s (dyn), break 9.8 rad/s; roll-rate crossover 5.22 rad/s = 0.53 x
        the break
      -> the loop CANNOT shape the roll mode (sys's rule: >= 2 x the break; sys.ROLL_RULE_MET
          agrees); the airframe's own roll mode is Level 1 and needs no loop
    dutch roll: 2.00 rad/s; crossover / w_dr 2.6 (>= 2); closed-loop zeta 0.809 (the yaw damper
        does the work)
    spiral: open-loop root +0.1098 1/s; bank-loop crossover 1.74 rad/s = 16 x it: held

==========================================================================================
6. TURBULENCE THROUGH THE AUTOPILOT, AND THE GIMBAL AGAINST THE AIRFRAME
==========================================================================================
  dyn's Dryden case (sigma 1.54 m/s, L 533 m) and gust columns, 3000-point log grid; design
      cruise, full fit, design law
                                  q_rms deg/s  p_rms deg/s
    open loop, this grid                 2.45         2.55
    open loop, dyn                       2.45         2.55
    all loops closed                     0.82         1.48
  the autopilot takes 67% off the pitch rate and 42% off the roll rate the turret sees
  R-DYN-GIM-1 option 3 (fcs holds p_rms <= 0.45 deg/s, the EO blur budget): NOT MET — closed
      loop 1.48 deg/s = 3.3x it.
  The roll-rate loop is held by the structure to 5.2 rad/s,
  below the airframe's own roll break (10 rad/s): it cannot out-damp C_l_p. The fcs branch
  of R-DYN-GIM-1 is closed as NOT AVAILABLE; the turret's own stabilisation carries it.

  gimbal stabilisation crossover 20 Hz (dyn class figure) against:
    the short period 3.47 rad/s = 0.55 Hz        -> x36
    the pitch-rate loop crossover 0.54 Hz     -> x37
    the structural modes 5.04, 6.79, 9.23 Hz: the gimbal loop crosses ABOVE all of them
  the airframe loops and the gimbal loop are separated by more than a decade:
  they do not interact through the rigid body. The turret's own loop needs the same notches (or
      a
  mount that isolates them) — R-FCS-8. dyn's requirement for the EO ID channel is 14 Hz
      (R-DYN-GIM-2);
  the closed-loop base rate above is 0.33 of the open-loop one dyn sized it on.

==========================================================================================
7. TERRAIN-FOLLOWING AT 3,200 m AGL
==========================================================================================
  maximum followable terrain slope = asin(RoC_max / V) at layer 1's cruise speed at each
      altitude;
  RoC from prop.wot_point (BEMT + motor, full throttle); pd's shaft-power model (table x
      MOTOR_POWER_FACTOR) for comparison
     terrain m   MSL m   V m/s  RoC m/s  pd RoC  slope deg  grad %  hot RoC  hot deg
             0    3200   19.54     1.86    1.86       5.46     9.6     1.95     5.39
           500    3700   20.05     1.90    1.91       5.45     9.5     1.92     5.17
          1000    4200   20.59     1.95    1.95       5.43     9.5     1.79     4.69
          1500    4700   21.15     1.99    1.99       5.41     9.5     1.66     4.22
          2000    5200   21.73     1.96    1.96       5.18     9.1     1.52     3.75
          2500    5700   22.33     1.82    1.80       4.69     8.2     1.37     3.29
  hot = ISA +35 K. At the design point the aircraft follows 5.4 deg (9.5%) of terrain at
  cruise speed and full throttle; the slope limit falls with altitude (RoC itself peaks at
      4,700 m MSL, but the cruise speed rises faster than the RoC),
  and faster on the hot day. Steeper terrain is followed only with DEM preview.

  ENERGY: every metre of climb at cruise speed costs 0.301 Wh (prop trim map at 1.0 m/s: 1368
      -> 2450 W);
  the potential energy is 0.177 Wh/m, so the chain is 59% efficient in the climb increment. A
      metre
  of climb costs 0.79 s of station at 1368 W; 100 m of AGL command = 30.1 Wh = 1.3 min.
  A powered-back descent at the same rate saves 0.247 Wh/m (82% of the climb) while the
  descent gradient stays under D/W = 0.066; steeper and the rest is thrown away.

  THE 500 m RIDGE at design cruise (RoC 1.90 m/s, V 20.05 m/s):
      flank  run km  reactive AGL min m  preview start km  climb Wh  back Wh  net Wh
         5%   10.00                3200              0.00     150.3    123.5    26.8
        10%    5.00                3175              0.27     150.3     73.6    76.7
        20%    2.50                2937              2.77     150.3     36.8   113.5
        40%    1.25                2819              4.02     150.3     18.4   131.9
    the climb takes 263 s whatever the flank; on a reactive loop a 20% flank eats 263 m of the
        3,200 m
    AGL (the airframe stays 2,402 m above rec's upset floor; a GSD change of 8% for the
        sensor); with DEM preview
    the climb starts up to 4.0 km before the flank foot and AGL is held.

  ALTITUDE LOOP vs DEM (design law): crossover 0.23 rad/s, velocity constant K_v 0.055 1/s -> a
      ramp at the max
  climb rate is followed 35 m low (type-1 loop). AGL knowledge (isr): GNSS-DEM 3.2 m, baro-DEM
  12.1 m 1-sigma, against the F.7E's 5 m Nordic figure. On slopes tracking lag dominates;
  on the flat the DEM error is the AGL error. Neither matters to the airframe at 3,200 m AGL.

==========================================================================================
8. FAILURE MODES, REVERSION, THE ENVELOPE LIMITS AND DEPLOYMENT ARMING
==========================================================================================
  RATE-ONLY REVERSION (attitude reference lost, gyros and air data kept):
    nominal (v1) law — pitch-rate damper + airspeed on THROTTLE: slowest longitudinal root, per
        condition:
      C1 +0.0066, C2 +0.0062, C3 +0.0034, C4 +0.0169, C5 +0.1870, C6 +0.0071 1/s
      -> a slow DIVERGENCE at every condition where it is positive: height and attitude run away
    DESIGN LAW — pitch-rate damper + airspeed on ELEVATOR (throttle held):
      C1 -0.2455, C2 -0.2678, C3 -0.2971, C4 -0.2641, C5 -0.2917, C6 -0.2189 1/s
      -> stable at every condition; at cruise the speed/phugoid pair is -0.245+0.477j (zeta
          0.46)
    roll: spiral +0.1098 1/s open loop -> +0.0572 with the rate loops: T_double 12.1 s; a 1 deg
    bank reaches 30 deg in 60 s. Rate damping gives no restoring moment in bank: rate-only is
    a SHORT-TERM reversion, handed to a second attitude source within 12 s — or dyn's R-DYN-5
    dihedral (8.9 deg) makes it hands-off.

  LOSS OF GNSS (dead reckoning on TAS + magnetometer heading + the last wind estimate):
    velocity error 1-sigma: wind 1.50, TAS 0.40, heading 0.70 -> 1.70 m/s (ASSUMED sources)
         after  position 1-sigma m   AGL 1-sigma m   (baro-DEM + DEM read at the wrong place,
             10% terrain)
          1 min                 102              16
          5 min                 511              50
         15 min                1533             147
         30 min                3066             293
         60 min                6132             585
    102 m/min: after 5 min the position is 511 m out and the DEM is read at the wrong place;
    GNSS loss on station is a return-home event, not continue-mission. The altitude loop reverts
    to baro-DEM (12 m 1-sigma) at once.

  THE ICING SPEED FLOOR AS AN ENFORCED ENVELOPE LIMIT (R-ENV-7: `ops` owns the rule, fcs
      enforces it):
    ISA at 3,700 m is -9.1 C: INSIDE R-ENV-7's band, so any visible moisture on station sets
        the ice flag
    airspeed-command limiter: floor 18.51 m/s TAS clean (1.2 Vs, dyn), 22.76 m/s TAS (18.95
        EAS, env.R_ENV_7) with the ice flag,
    ceiling 28.97 m/s TAS (V_D 24.06 m/s EAS, sd). Cruise is 20.05 m/s: the floor BINDS — the
        law speeds up by 2.71 m/s on entry.
    at the floor: 2087 W iced (env) against 1368 W clean cruise; shaft power available 2994 W
        -> thrust suffices;
    station after an entry 1.04 h against the 1.5 h requirement: NOT met — the requirement
        holds in clear air only (R-ENV-7); exit within 15 min (env).
    the design law at the floor (condition 6): margins all MET, closed loop stable (dyn's clean
        derivatives; iced ones are not modelled)

  LOSS OF AIR DATA (pitot icing in cloud at 3,700 m, env's FAR 25 App. C point):
    env: the probe needs 14.0 W dry; sys budgets 14.0 W -> adequate (A-23 closed: sys now binds
        env)
    an under-heated probe catches E 0.80: ice grows 11.4 um/s on its face and closes a 1.5 mm
    orifice in 66 s. Reversion: synthetic airspeed = GNSS ground speed - last wind estimate,
    1-sigma 1.50 m/s. Iced stall (env) 17.51 m/s vs clean 15.40; 1.2 x iced Vs at 3-sigma =
        25.52 m/s,
    R-ENV-7's floor 22.76: the limiter flies 25.52 m/s TAS (the synthetic-airspeed floor binds)
        against the 20.02 m/s cruise,
    1.32x cruise power on the clean polar (a floor on the cost) until the probe clears. The
        heater is sized; R-FCS-6 proves it.

  RECOVERY ARMING on rec's floors (rec.H_MIN_UPSET):
    upset floor 417 m AGL (V_D upset, detection, staged opening, rec's margins): an auto-deploy
    is credited only at or above it; the motor-out glide and every contingency path end there.
    planned recovery deploys at 290 m AGL from level flight (rec) — below the upset floor,
        correctly: a level deployment needs less height
    climb-out: WOT RoC 1.65 m/s at 17.1 m/s from a 500 m field -> 252 s (4.3 km) below the
    upset floor, where a loss of control is not recoverable by the canopy (deploy anyway; not
        credited).
    on station the reactive ridge case keeps 2,402 m above the floor.

  LOST LINK (C2 and Starlink both lost; loiter 120 s, then home at cruise):
    energy left at the end of the planned sortie 557 Wh (pd reserve) = 22 min at 1368 W after
        the loiter
      headwind  ground speed  reach km  Wh from C2 edge   Wh/km   (C2 range 164 km, sys)
           0 m/s        20.1 m/s      27.0             3159    18.9
           5 m/s        15.1 m/s      20.3             4192    25.2
          10 m/s        10.1 m/s      13.5             6255    37.8
          15 m/s         5.1 m/s       6.8            12398    75.2
    from the edge of C2 range at the end of the sortie the reserve reaches home at NO wind in
        the table:
    the lost-link logic works on ENERGY-TO-HOME (energy_to_home(), a continuously computed
        bingo),
    not a timer (R-FCS-7)

  MOTOR OUT: best glide L/D 15.10 at 20.21 m/s TAS (C_L 0.787, pd.glide), sink 1.34 m/s
    from 3,200 m AGL to rec's 417 m upset floor: 42.0 km still air, 35 min aloft (full height
        48.3 km)
      headwind    0 m/s -> reach  42.0 km
      headwind    5 m/s -> reach  31.6 km
      headwind   10 m/s -> reach  21.2 km
      headwind   15 m/s -> reach  10.8 km
    the recovery point must lie inside the wind-corrected reach circle at all times — the same
    energy-to-home function, with the pack at zero (R-FCS-7)

==========================================================================================
9. SOFTWARE ARCHITECTURE AND ASSURANCE ALLOCATION (DO-178C-style) — NONE EXISTS YET
==========================================================================================
  function                                  worst credible effect                    class  DAL
  inner loops, surface commands, servo driv loss of control, impact           catastrophic    A
  attitude / air-data / nav estimation (EKF wrong state fed to the loops      catastrophic    A
  guidance: waypoints, terrain-follow, trac flight into terrain, fly-away        hazardous    B
  contingency: lost link, geofence, RTH, bi fly-away beyond the area             hazardous    B
  recovery: canopy deployment logic         uncontrolled descent                 hazardous    B
  propulsion: ESC command, energy monitor   forced landing off the point             major    C
  payload: gimbal, Starlink, Jetson ISR     loss of the mission product          no effect    E
  ground station display and command entry  wrong command accepted                   major    C
  probability objectives per flight hour (sys, JARUS AMC RPAS.1309): catastrophic 1e-06,
      hazardous 1e-05, major 1e-04
  architecture this allocation implies: a partitioned autopilot (inner loops + estimation at the
  highest level) separated from guidance/contingency, and the Jetson/payload software with NO
  path to the surfaces except through a bounded guidance interface; a SORA/ASTM F3201 argument
  may lower the levels for a 65 kg aircraft over sparsely populated ground.
  STATUS: there is no Plan for Software Aspects of Certification, no software requirements, no
  code, no verification cases, no structural coverage and no tool qualification. Every level
      above
  is an allocation to be argued, not a claim (R-FCS-10).

==========================================================================================
RE-BASELINE 2 CONVERGENCE — this file's figures on the new aircraft
==========================================================================================
  layer 1 carries NO fcs snapshot (no mass, power or geometry row is fcs's). The figures this
      file
  derives that layer 1 or a sibling it reads also states, with the tolerance each is judged on:
    figure                                              fcs    other    delta    tol  verdict
    RoC at the design point, full throttle (m/s)      1.904    1.906    -0.1%     5%  CONVERGED
      (prop.wot_point vs pd.shaft_power_available)
    Wh per metre of climb at cruise (Wh/m)            0.301    0.307    -2.0%    15%  CONVERGED
      (prop.trim_point vs pd's cruise chain)
    pitot heater, icing (W)                          14.009   14.009    +0.0%     5%  CONVERGED
      (sys.PITOT_HEAT_W vs env.P_PITOT_ICING_W (A-23))
  what moved in fcs's own numbers, v1 -> re-baseline 2 (inputs imported, not retyped):
    plant: MTOW 65.08 kg, I_xx / I_yy / I_zz 63.69 / 62.49 / 124.46 kg m^2 (dyn), tau_R 0.102 s
    modes: wing 6.79 Hz, tail heave 5.04 Hz, tail pitch 9.23 Hz (flutter)
    deployment floor 417 m AGL (rec.H_MIN_UPSET; v1 carried an ASSUMED placeholder)
    icing floor 22.76 m/s TAS (env.R_ENV_7), now a condition of the margin table
    power-on trim at the rail exit (dyn, tail in the slipstream, eta_tail 1.41): elevator step
        +2.29 deg power-off -> on,
    inside the servo's linear amplitude (8.0 deg): the attitude integrator must carry it at
        release (R-FCS-3 HIL case)

  selfcheck: 148 assertions passed.

==========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==========================================================================================
  * Gyro LPF 20 Hz, EKF height lag 0.2 s, airspeed filter 0.3 s, GNSS latency 0.2 s, thrust lag
      0.15 s
      autopilot-class sensor and actuator lags; HIL measures them (R-FCS-3).
  * Loop-shaping rules: inner <= servo/3 and <= f1_low/5, attitude = inner/3, outer =
      attitude/5, PI zero at wc/5, airspeed wc = 1 x altitude wc, reversion speed lead at wc/1
      textbook successive-closure separations; the gains follow from them, nothing is tuned to
          the table.
  * Yaw damper: washout 1.0 s, dutch-roll zeta target 0.5
      a design choice; R-DYN-3 needs far less.
  * Notch depth 20 dB; one structural mode per gyro path at sys's modal gain 0.15 and zeta
      0.02, the rigid reference gain the steady roll rate / short-period pitch rate per rad
      the modal gain is the number a GVT and a sweep replace (R-FCS-2).
  * Design-law notch search: main zeta_p 1, 1.5, 2, tail-pitch zeta_p 0.3, 0.6, 1, 3 mode
      positions per band, phase budget 20 deg
      a grid, not an optimiser; a finer one moves the crossover a little, not the verdicts.
  * Fit schedule = the fit's rigid rate-loop DC gain at the design cruise (inertia and CG)
      the autopilot is told its fit at power-up; a wrong fit entry is a hazard the software
          must trap.
  * Ridge flanks 5%, 10%, 20%, 40%; Wh/m probed at 1.0 m/s
      a spread, not a survey.
  * Dead reckoning: wind change 1.5 m/s, TAS 2%, magnetometer 2.0 deg; GNSS ground speed 0.1 m/s
      class figures; R-FCS-5 measures the drift.
  * Pitot orifice 1.5 mm; reversion floor 1.2 x iced Vs at 3-sigma
      probe geometry and the synthetic-airspeed rule.
  * Lost-link loiter 120 s, design headwind 10 m/s
      contingency-logic parameters; `ops` owns them.
  * R-FCS test parameters: bank band 5 deg, GNSS-denied 15 min, lost-link 20 km, iced-floor
      hold 0.5 m/s
      acceptance-test definitions.
  * Convergence tolerances: RoC 5%, Wh/m 15%, pitot heater 5%
      stated bands for 'the same number'.
  * DO-178C levels by failure-condition class (A catastrophic ... E no effect)
      an allocation; no software exists.

==========================================================================================
UPSTREAM FINDING
==========================================================================================
  1. fischer26e_sys.py, section 4 (ASE): WC_MAX_OK = 5.38 rad/s is the roll crossover that meets
     the margins on sys's one-mode model (the wing mode at its nominal frequency). With the mode
     anywhere in flutter's band (5.58-8.00 Hz), every condition and the fit schedule, this
         file's
     admissible roll-rate crossover is NONE on flutter's band and 5.24 rad/s on the post-GVT
         band.
     Corrected: sys.WC_MAX_OK -> fcs.W_TARGET['p'] (or the band-scanned figure); R-SYS-9's
         ceiling 6.34 rad/s
     is not the binding limit — the structural band is.
  2. sys's dyn values (roll tau, I_xx, spiral T2, actuation power) agree with dyn's live numbers
     to 5%: A-35 closed (sys now binds them from dyn).
  3. fischer26e_pd.py, climb_energy(): RoC at the top of climb 1.89 m/s from layer 1's
      shaft-power
     model against prop's BEMT/motor 1.90 m/s (-1%); within this file's 5% tolerance. prop owns
         the correction.
  4. fischer26e_sys.py G_MODE = 0.15: the modal gain is stated as a fraction of the RIGID DC
      gain, so
     the structural path scales with the fit's static margin (fit 5: x1.72 in pitch). A mode's
         gain at
     the gyro is set by its shape and generalised mass, not the CG: flutter owns the mode
         shapes;
     the corrected symbol is a modal gain per mode from them (R-FCS-2 measures it).
  No sibling file was edited.

==========================================================================================
REQUIREMENTS ISSUED BY THIS MODULE (only a test answers them)
==========================================================================================
  R-FCS-1   Broken-loop frequency sweeps (chirp at each actuator and outer command) in HIL and
      in flight at the design cruise, 1.2 Vs and the icing floor, fits 0 and 5; acceptance >= 6
      dB / 45 deg on every loop of section 3b, measured.
  R-FCS-2   GVT on the built airframe, notches re-centred on the measured wing, tail-heave and
      tail-pitch modes; acceptance: inner-loop gain <= -8 dB over each measured mode +/- its
      scatter with the notch in; each mode located within +/- 0.79 Hz (wing) and +/- 0.50 Hz
      (tail heave) — what the design law's notches cover; the roll law rests on it: on
      flutter's un-measured band the roll-rate loop has no crossover; and the modal gain at
      each gyro measured (the ASSUMED proportional-to-DC-gain rule replaced).
  R-FCS-3   Servo-in-the-loop HIL at -40 C after a soak: bandwidth >= 6 Hz and total latency <=
      17.5 ms, else section 3 re-run on the measured values; the power-on elevator trim step at
      release flown through the attitude integrator.
  R-FCS-4   Flight test of the bank hold on the spiral as it is: bank within 5 deg for 60 s
      hands-off (dyn's R-DYN-5 fcs branch); the rate-only reversion (airspeed on elevator)
      flown for 60 s and handed to a second attitude source within 12 s.
  R-FCS-5   GNSS-denied flight of 15 min: dead-reckoning drift within 3066 m (2-sigma of
      section 8).
  R-FCS-6   Heated pitot in an icing tunnel at env's design point: clear for the 20 min
      exposure on the installed heater (>= 14.0 W); synthetic-airspeed reversion flown in clear
      air at the 25.5 m/s TAS floor.
  R-FCS-7   Energy-to-home (bingo) and glide-reach logic in HIL with wind; lost-link flight
      test from >= 20 km, energy used within the model's.
  R-FCS-8   Turret stabilisation loop (20 Hz class) checked against the 5.0, 6.8 and 9.2 Hz
      modes (notch or isolating mount) on a shaker.
  R-FCS-9   Terrain-following over a surveyed ridge: AGL error and preview climb against
      section 7; Wh per metre from the pack log within 15% of 0.301.
  R-FCS-10  Software plan (PSAC) with the level allocation of section 9 agreed before release
      software flies.
  R-FCS-11  An ice-flag input (ice detector or declared visible moisture in R-ENV-7's band) and
      the airspeed-command limiter in HIL: the law holds >= 22.8 m/s TAS within 0.5 m/s from
      the flag and the exit is flown inside env's 15 min.
  R-FCS-12  Deployment arming on rec's floors in HIL: upset auto-deploy credited at >= 417 m
      AGL, glide and contingency paths terminate there, level recovery at 290 m AGL; the 252 s
      climb-out exposure below the upset floor accepted by `ops` in its hazard areas.

```
