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

*Source page:* `/chapters/fischer26e-flight-control.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-FCS

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* A cascaded autopilot (pitch rate → PI attitude → altitude; throttle → airspeed; roll rate → bank → GNSS track; washed-out yaw damper; airspeed-on-elevator reversion) closed on `dyn`'s state matrices for the re-baselined 61.6 kg aircraft, with the sensor lags, `sys`'s latency and servo, a structural mode in each gyro path and notches on `flutter`'s modes; MIL-F-9490D margins by frequency sweep at 6 conditions for two laws; terrain-following against `prop`'s climb; the icing speed floor as an enforced envelope limit; deployment arming on `rec`'s floors; failure and reversion cases; a DO-178C-style allocation. Computed by `fischer26e_fcs.py`; this page is generated from it. Siblings: `dyn` found, `flutter` found, `sys` found, `env` found, `isr` found, `prop` found, `rec` found.

> **KEY TAKEAWAY:** On v1's rules (the **nominal law**) the re-baselined aircraft fails 13 of 66 MIL-F-9490D cells, 11 of them structural (the tail-heave mode through flutter's narrow notch), and is closed-loop UNSTABLE at C4, C5. A-37's fit-5 aileron cells now pass (fit 5's I_xx is 0.95× fit 0's), and v1's pitch-rate-only reversion still fails at 6 of 6 conditions. The **design law** — gains scheduled on the fit (rate-loop DC gain: pitch ×0.56 on fit 5, whose aft CG multiplies its pitch DC gain, and with it the modelled structural path, by 1.78), searched notch sets, inner gains capped at the structural ceiling, and a reversion that feeds airspeed to the elevator — meets 72 of 72 cells and is closed-loop stable at all 6 conditions, including the power-on rail exit and R-ENV-7's icing floor. It costs bandwidth: pitch rate 6.09 → 3.58 rad/s, roll rate 7.19 → 5.70 rad/s. The tail-heave and wing modes are now 1.57 Hz apart, but **one notch cannot cover both** (worst peak +6.8 / +3.2 dB against −8). The design law's notches cost -14.4° (pitch) and -19.4° (roll) at the new crossovers; on flutter's full wing band no notch leaves the roll-rate loop any crossover, so the roll law rests on the GVT pinning the wing mode to ±0.81 Hz (R-FCS-2). `sys`'s 6.8 rad/s ceiling binds v1's roll rule, and the structural band binds harder. The aircraft follows **5.6° (9.8%) of terrain** at cruise and full throttle and every metre of climb costs **0.279 Wh**. R-ENV-7's iced floor (22.8 m/s TAS) binds above the 20.0 m/s cruise and is held by an airspeed-command limiter; after an entry the station time is 1.03 h against the 1.5 h requirement. Deployment is armed on `rec`'s **411 m AGL** upset floor: the climb-out spends 243 s below it, and motor-out glides **41.6 km** in still air down to it. The lost-link reserve reaches 27 km home against a 164 km C2 range, so contingency logic runs on energy-to-home. The autopilot cannot hold roll rate inside dyn's EO blur budget (1.50 vs 0.45 °/s). No flight software exists.

### 1. Models, sensors and control laws

`dyn`'s A matrices for every condition (its power-on derivatives at the rail exit), with control columns built from `dyn`'s own control derivatives, altitude and heading kinematics, gyro LPF 20 Hz, EKF height lag 0.20 s, airspeed filter 0.30 s, GNSS track latency 0.20 s, computation and servo latency 17.5 ms and a 6 Hz second-order servo (`sys`). Open-loop roots of this file's Hessenberg-QR agree with `dyn`'s to machine precision.

| Gain | Nominal | wc rad/s | Design law | wc rad/s |
|---|---:|---:|---:|---:|
| K_q | 0.9415 | 6.091 | 0.6056 | 3.578 |
| K_th | 2.9837 | 2.030 | 2.0200 | 1.193 |
| K_h | 0.0216 | 0.406 | 0.0184 | 0.239 |
| K_V | 34.1812 | 0.406 | 23.7195 | 0.239 |
| K_Ve | 0.0080 | 0.406 | 0.0151 | 0.239 |
| K_p | 0.5241 | 7.186 | 0.5205 | 5.697 |
| K_phi | 4.4958 | 2.395 | 3.7891 | 1.899 |
| K_chi | 1.0095 | 0.479 | 0.7811 | 0.380 |
| K_r | 0.7957 | — | 0.7841 | — |

### 2. Margins (MIL-F-9490D, broken one loop at a time) — PM / GM+

| Condition | Flight point | Fit | V m/s | q-schedule | Fit factor (pitch) | Nominal max Re 1/s | Design max Re 1/s | Design verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| C1 | design cruise, 3,700 m | 0 | 20.05 | 1.00 | 1.000 | -0.1006 | -0.0536 | stable |
| C2 | 1.2 Vs at the design altitude (loiter turn) | 0 | 18.50 | 1.17 | 1.000 | -0.1105 | -0.0573 | stable |
| C3 | 1.2 Vs at sea level (rail exit), power on | 0 | 15.37 | 1.17 | 1.000 | -0.1422 | -0.0615 | stable |
| C4 | design cruise, 3,700 m | 5 | 20.05 | 1.00 | 0.560 | +0.3878 | -0.0515 | stable |
| C5 | 1.2 Vs at the design altitude (loiter turn) | 5 | 18.50 | 1.17 | 0.560 | +0.6585 | -0.0541 | stable |
| C6 | R-ENV-7 icing speed floor, 3,700 m | 0 | 22.77 | 0.78 | 1.000 | -0.0929 | -0.0501 | stable |

**Design law**

| Loop | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|
| reversion: pitch rate, at elevator | 117° / 13.7 dB | 107° / 13.0 dB | 99° / 12.7 dB | 111° / 13.8 dB | 110° / 13.1 dB | 125° / 14.8 dB |
| reversion: airspeed on elevator | 71° / 24.1 dB | 74° / 23.6 dB | 84° / 26.0 dB | 70° / 21.7 dB | 72° / 21.2 dB | 69° / 25.0 dB |
| pitch attitude, at q_cmd | 73° / 16.8 dB | 73° / 16.5 dB | 75° / 15.6 dB | 65° / 19.8 dB | 64° / 19.4 dB | 73° / 17.4 dB |
| altitude, at theta_cmd | 113° / 14.1 dB | 126° / 14.8 dB | 138° / 17.9 dB | 99° / 12.2 dB | 115° / 12.9 dB | 89° / 12.9 dB |
| airspeed, at throttle (all closed) | 78° / 28.5 dB | 78° / 28.5 dB | 79° / 28.6 dB | 80° / 27.7 dB | 81° / 27.7 dB | 79° / 28.5 dB |
| elevator, all loops closed | 69° / 12.7 dB | 64° / 12.7 dB | 63° / 9.8 dB | 79° / 13.8 dB | 75° / 13.1 dB | 77° / 12.7 dB |
| yaw damper alone, at rudder | 144° / 26.7 dB | 156° / 26.7 dB | |L|<1 / 26.7 dB | 136° / 26.0 dB | 142° / 26.0 dB | 137° / 26.7 dB |
| roll rate (inner), at aileron | 117° / 11.8 dB | 107° / 11.1 dB | |L|<1 / 12.7 dB | 116° / 11.8 dB | 106° / 11.1 dB | 138° / 12.8 dB |
| bank angle, at p_cmd | 96° / 11.9 dB | 96° / 11.3 dB | 99° / 12.8 dB | 95° / 11.8 dB | 95° / 11.2 dB | 94° / 12.8 dB |
| GNSS track, at phi_cmd | 64° / 24.9 dB | 60° / 23.9 dB | 48° / 11.3 dB | 63° / 25.1 dB | 60° / 24.1 dB | 68° / 26.5 dB |
| aileron, all loops closed | 63° / 7.9 dB | 58° / 7.6 dB | 74° / 8.6 dB | 63° / 7.8 dB | 57° / 7.4 dB | 72° / 8.6 dB |
| rudder, all loops closed | 106° / 26.7 dB | 87° / 26.6 dB | 76° / 26.6 dB | 107° / 25.9 dB | 88° / 25.9 dB | 128° / 26.7 dB |

**Nominal law (v1's rules on the new plants)**

| Loop | C1 | C2 | C3 | C4 | C5 | C6 |
|---|---:|---:|---:|---:|---:|---:|
| pitch rate (inner), at elevator | 35° / 3.6 dB **FAIL** | 37° / 2.9 dB **FAIL** | 42° / 2.2 dB **FAIL** | 11° / 63.5 dB **FAIL** | 16° / 63.0 dB **FAIL** | 33° / 4.5 dB **FAIL** |
| pitch attitude, at q_cmd | 68° / 14.6 dB | 68° / 14.3 dB | 71° / 14.2 dB | 64° / 13.8 dB | 64° / 13.5 dB | 69° / 15.1 dB |
| altitude, at theta_cmd | 96° / 13.3 dB | 109° / 14.0 dB | 132° / 16.6 dB | 91° / 13.5 dB | 101° / 14.2 dB | 80° / 12.2 dB |
| airspeed, at throttle (all closed) | 78° / 25.2 dB | 79° / 25.3 dB | 82° / 25.3 dB | 79° / 24.5 dB | 81° / 24.5 dB | 76° / 25.2 dB |
| elevator, all loops closed | 60° / 3.6 dB **FAIL** | 58° / 3.0 dB **FAIL** | 58° / 2.3 dB **FAIL** | 10° / 26.3 dB **FAIL** | 16° / 24.9 dB **FAIL** | 64° / 4.6 dB **FAIL** |
| yaw damper alone, at rudder | 143° / 26.6 dB | 153° / 26.6 dB | |L|<1 / 26.6 dB | 135° / 25.8 dB | 141° / 25.8 dB | 136° / 26.6 dB |
| roll rate (inner), at aileron | 120° / 10.6 dB | 112° / 10.0 dB | 142° / 11.4 dB | 119° / 10.5 dB | 111° / 9.9 dB | 139° / 11.6 dB |
| bank angle, at p_cmd | 88° / 14.1 dB | 88° / 13.7 dB | 94° / 14.8 dB | 88° / 14.0 dB | 88° / 13.6 dB | 89° / 14.8 dB |
| GNSS track, at phi_cmd | 59° / 21.3 dB | 54° / 20.3 dB | 41° / 10.7 dB **FAIL** | 58° / 21.4 dB | 54° / 20.4 dB | 64° / 23.0 dB |
| aileron, all loops closed | 80° / 10.3 dB | 75° / 10.2 dB | 90° / 10.5 dB | 79° / 10.0 dB | 74° / 9.8 dB | 88° / 10.5 dB |
| rudder, all loops closed | 90° / 26.6 dB | 69° / 26.6 dB | 53° / 26.6 dB | 91° / 25.8 dB | 70° / 25.8 dB | 121° / 26.6 dB |

Both tables are read off the same state-space models whose re-closed eigenvalues are the closed-loop poles; `selfcheck()` re-closes each broken loop algebraically and requires the same roots.

### 3. The notches

| Axis / law | Mode placed at | f Hz | Peak loop gain, no notch dB | With notch dB | ≤ −8 dB |
|---|---|---:|---:|---:|---|
| roll, nominal | low edge | 5.72 | +10.5 | +8.0 | **FAILED** |
| roll, nominal | centre | 6.96 | +8.5 | -10.5 | met |
| roll, nominal | high edge | 8.20 | +6.2 | +2.9 | **FAILED** |
| pitch, nominal | low edge | 4.85 | +13.6 | +10.9 | **FAILED** |
| pitch, nominal | centre | 5.39 | +13.0 | -2.2 | **FAILED** |
| pitch, nominal | high edge | 5.92 | +12.2 | +9.0 | **FAILED** |
| roll, design law | low edge | 5.72 | +10.5 | -5.2 | **FAILED** |
| roll, design law | centre | 6.96 | +8.4 | -11.6 | met |
| roll, design law | high edge | 8.20 | +6.1 | -10.5 | met |
| pitch, design law | low edge | 4.85 | +9.8 | -9.0 | met |
| pitch, design law | centre | 5.39 | +9.1 | -13.5 | met |
| pitch, design law | high edge | 5.92 | +8.3 | -12.3 | met |

Design-law search (structural criterion at 3 mode positions per band, every condition; roll on the post-GVT band (R-FCS-2)):

| Axis | ζp (heave / pitch) | K_max | Admissible crossover | Notch phase there | |
|---|---|---:|---:|---:|---|
| pitch | 1.00 / 0.30 | 0.515 | 1.75 rad/s | -6.2° |  |
| pitch | 1.00 / 0.60 | 0.606 | 3.58 rad/s | -14.4° | **design law** |
| pitch | 1.00 / 1.00 | 0.777 | 4.81 rad/s | -22.5° |  |
| pitch | 1.50 / 0.30 | 0.612 | 3.50 rad/s | -17.3° |  |
| pitch | 1.50 / 0.60 | 0.719 | 4.29 rad/s | -23.2° |  |
| pitch | 1.50 / 1.00 | 0.923 | 5.35 rad/s | -32.0° |  |
| pitch | 2.00 / 0.30 | 0.661 | 3.72 rad/s | -23.3° |  |
| pitch | 2.00 / 0.60 | 0.778 | 4.42 rad/s | -29.4° |  |
| pitch | 2.00 / 1.00 | 0.998 | 5.39 rad/s | -38.3° |  |
| roll | 1.00 | 0.438 | no crossover | — |  |
| roll | 1.50 | 0.520 | 5.69 rad/s | -19.4° | **design law** |
| roll | 2.00 | 0.562 | 6.00 rad/s | -26.0° |  |

One notch spanning 4.85–8.20 Hz in both gyros: pitch +6.8 dB, roll +3.2 dB — does not cover both. The roll loop crosses at 0.58× the roll-mode break (9.8 rad/s): it cannot shape the roll mode (`sys` agrees); the yaw damper holds the dutch roll at ζ 0.79.

### 4. Terrain-following at 3,200 m AGL

| Terrain m | MSL m | V m/s | RoC m/s | Max slope ° | Hot RoC m/s | Hot slope ° |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3,200 | 19.53 | 1.91 | 5.61 (9.8%) | 2.00 | 5.54 |
| 500 | 3,700 | 20.05 | 1.96 | 5.60 (9.8%) | 2.00 | 5.38 |
| 1,000 | 4,200 | 20.58 | 2.00 | 5.58 (9.8%) | 1.86 | 4.88 |
| 1,500 | 4,700 | 21.14 | 2.05 | 5.57 (9.7%) | 1.73 | 4.40 |
| 2,000 | 5,200 | 21.72 | 2.05 | 5.42 (9.5%) | 1.58 | 3.91 |
| 2,500 | 5,700 | 22.32 | 1.91 | 4.90 (8.6%) | 1.43 | 3.43 |

| Ridge flank | Run km | Reactive AGL min m | Preview start km | Climb Wh | Recovered on descent Wh |
|---:|---:|---:|---:|---:|---:|
| 5% | 10.00 | 3,200 | 0.00 | 139.7 | 115.1 |
| 10% | 5.00 | 3,188 | 0.13 | 139.7 | 69.6 |
| 20% | 2.50 | 2,944 | 2.63 | 139.7 | 34.8 |
| 40% | 1.25 | 2,822 | 3.88 | 139.7 | 17.4 |

The altitude loop crosses at 0.24 rad/s and follows the maximum climb ramp 34 m low; `isr`'s AGL knowledge is 3.2 m (GNSS-DEM) / 12.1 m (baro-DEM) against the F.7E's 5 m. 100 m of AGL command costs 27.9 Wh = 1.3 min of station.

### 5. Envelope limits, failures and reversion

* **Icing floor (R-ENV-7, enforced here):** 22.77 m/s TAS with the ice flag, 18.50 m/s clean, ceiling 28.96 m/s TAS; iced power 1956 W at the floor; design-law margins there all met.
* **Rate-only reversion:** nominal (throttle on airspeed) divergent; design law (elevator on airspeed) stable at every condition; roll spiral +0.1090 → +0.0562 1/s, T₂ 12.3 s.
* **GNSS loss:** dead-reckoning 1.70 m/s 1σ, 102 m per minute.
* **Air data (pitot icing):** `env` needs 14.0 W, `sys` budgets 14.0 W; synthetic airspeed flies 25.5 m/s against the 20.0 m/s cruise (1.34× power).
* **Deployment arming:** upset floor 411 m AGL, level deployment 290 m AGL (`rec`); climb-out RoC 1.69 m/s → 243 s below the floor.
* **Motor out:** L/D 14.90 at 20.06 m/s, sink 1.35 m/s, 41.6 km to the upset floor.

| Headwind m/s | Ground speed m/s | Lost-link reach km | Wh from the C2 edge | Wh per km home |
|---:|---:|---:|---:|---:|
| 0 | 20.0 | 27.0 | 2,907 | 17.4 |
| 5 | 15.0 | 20.3 | 3,859 | 23.2 |
| 10 | 10.0 | 13.5 | 5,759 | 34.8 |
| 15 | 5.0 | 6.8 | 11,423 | 69.3 |

| Headwind m/s | Glide reach km |
|---:|---:|
| 0 | 41.6 |
| 5 | 31.2 |
| 10 | 20.8 |
| 15 | 10.5 |

### 6. Re-baseline 2 convergence

Layer 1 carries no `fcs` snapshot; these are the figures this file derives that layer 1 or a sibling also states.

| Figure | fcs | Other | Delta | Tolerance | Verdict | Source |
|---|---:|---:|---:|---:|---|---|
| RoC at the design point, full throttle (m/s) | 1.956 | 1.945 | +0.5% | 5% | converged | prop.wot_point vs pd.shaft_power_available |
| Wh per metre of climb at cruise (Wh/m) | 0.279 | 0.282 | -0.9% | 15% | converged | prop.trim_point vs pd's cruise chain |
| pitot heater, icing (W) | 14.004 | 14.004 | +0.0% | 5% | converged | sys.PITOT_HEAT_W vs env.P_PITOT_ICING_W (A-23) |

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
| R-FCS-2 | GVT on the built airframe, notches re-centred on the measured wing, tail-heave and tail-pitch modes; acceptance: inner-loop gain <= -8 dB over each measured mode +/- its scatter with the notch in; each mode located within +/- 0.81 Hz (wing) and +/- 0.54 Hz (tail heave) — what the design law's notches cover; the roll law rests on it: on flutter's un-measured band the roll-rate loop has no crossover; and the modal gain at each gyro measured (the ASSUMED proportional-to-DC-gain rule replaced). |
| R-FCS-3 | Servo-in-the-loop HIL at -40 C after a soak: bandwidth >= 6 Hz and total latency <= 17.5 ms, else section 3 re-run on the measured values; the power-on elevator trim step at release flown through the attitude integrator. |
| R-FCS-4 | Flight test of the bank hold on the spiral as it is: bank within 5 deg for 60 s hands-off (dyn's R-DYN-5 fcs branch); the rate-only reversion (airspeed on elevator) flown for 60 s and handed to a second attitude source within 12 s. |
| R-FCS-5 | GNSS-denied flight of 15 min: dead-reckoning drift within 3066 m (2-sigma of section 8). |
| R-FCS-6 | Heated pitot in an icing tunnel at env's design point: clear for the 20 min exposure on the installed heater (>= 14.0 W); synthetic-airspeed reversion flown in clear air at the 25.5 m/s TAS floor. |
| R-FCS-7 | Energy-to-home (bingo) and glide-reach logic in HIL with wind; lost-link flight test from >= 20 km, energy used within the model's. |
| R-FCS-8 | Turret stabilisation loop (20 Hz class) checked against the 5.4, 7.0 and 9.9 Hz modes (notch or isolating mount) on a shaker. |
| R-FCS-9 | Terrain-following over a surveyed ridge: AGL error and preview climb against section 7; Wh per metre from the pack log within 15% of 0.279. |
| R-FCS-10 | Software plan (PSAC) with the level allocation of section 9 agreed before release software flies. |
| R-FCS-11 | An ice-flag input (ice detector or declared visible moisture in R-ENV-7's band) and the airspeed-command limiter in HIL: the law holds >= 22.8 m/s TAS within 0.5 m/s from the flag and the exit is flown inside env's 15 min. |
| R-FCS-12 | Deployment arming on rec's floors in HIL: upset auto-deploy credited at >= 411 m AGL, glide and contingency paths terminate there, level recovery at 290 m AGL; the 243 s climb-out exposure below the upset floor accepted by `ops` in its hazard areas. |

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
  MTOW 61.57 kg (pd), cruise 20.05 m/s TAS at 3,700 m MSL (pd, R-PD-VC), 3,200 m AGL,
  1.5 h on station required (pd.T_ONSTATION_REQ, in clear air per R-ENV-7), span 6.67 m, S 4.45
      m^2

==========================================================================================
1. THE LINEAR MODELS  (dyn's state matrices + control columns built here)
==========================================================================================
  states: longitudinal (u, w, q, theta, h), stability axes; lateral (beta, p, r, phi, psi).
  control columns from dyn's C_L_de, C_m_de, C_l_da, C_n_da, C_n_dr, C_y_dr, C_l_dr with the
  same w-dot and I_xz-primed forms dyn's A uses; thrust along x with dyn's thrust-line offset.
  elevator in the loops is NOSE-UP positive (de_nu = -de, dyn's C_m_de -0.7404/rad)

  condition                      fit  V m/s   q Pa    M_de   Z_de    L_da   N_da   N_dr     M_T
  design cruise, 3,700 m           0  20.05  169.9   -6.41  -3.02    23.5  -1.12   1.58 +0.0004
  1.2 Vs at the design altitude    0  18.50  144.7   -5.46  -2.58    20.0  -1.23   1.35 +0.0004
  1.2 Vs at sea level (rail exi    0  15.37  144.7   -8.56  -4.04    20.0  -1.23   1.35 +0.0004
  design cruise, 3,700 m           5  20.05  169.9   -6.95  -3.32    24.8  -1.13   1.72 +0.0005
  1.2 Vs at the design altitude    5  18.50  144.7   -5.92  -2.83    21.1  -1.23   1.47 +0.0005
  R-ENV-7 icing speed floor, 3,    0  22.77  219.1   -8.27  -3.90    30.4  -0.89   2.04 +0.0004
  units: M_de 1/s^2 per rad, Z_de m/s^2 per rad, L/N 1/s^2 per rad (primed), M_T 1/(kg m) per N
  fit 0 = full set: cooled gimbal, Starlink, masts, dome; fit 5 = salvage gimbal, no Starlink,
      masts removed

  open-loop roots, this file's Hessenberg-QR on dyn's A, against dyn's own char-poly roots:
    design cruise, 3,700 m          long -2.440+/-2.417j, -0.007+/-0.552j
                                    lat  -9.7917, -0.457+/-1.931j, +0.1090
    1.2 Vs at the design altitude   long -2.270+/-2.242j, -0.001+/-0.595j
                                    lat  -8.9402, -0.495+/-1.841j, +0.1363
    1.2 Vs at sea level (rail exit  long -3.261+/-2.752j, -0.024+/-0.674j
                                    lat  -10.7248, -0.611+/-1.835j, +0.1600
    worst disagreement with dyn over all 6 conditions: 2.2e-15 1/s

  SENSORS AND ACTUATORS IN EVERY LOOP
    gyro (p, q, r) and AHRS attitude: first-order 20 Hz digital LPF (tau 8.0 ms, ASSUMED)
    height: EKF (baro + accel) lag 0.20 s (ASSUMED); airspeed filter 0.30 s (ASSUMED)
    GNSS track: 0.20 s latency as a 2nd-order Pade delay (ASSUMED)
    computation + IMU sample + servo pulse: 17.5 ms, 2nd-order Pade (sys)
    servo: 2nd order, 6 Hz (37.7 rad/s), zeta 0.7 (sys)
    thrust: first-order 0.15 s (ASSUMED)
    aileron (per side)     UAV industrial, 150 g          300 deg/s: linear below  8.0 deg
    elevator (one surface) UAV industrial, 150 g          300 deg/s: linear below  8.0 deg
    rudder (per fin)       UAV industrial, 150 g          300 deg/s: linear below  8.0 deg
    (dyn's servo picks, no-load slew; below that amplitude at 6 Hz the servo is not
        rate-limited)
    structural mode in each gyro path: 1 mode, zeta 0.02, modal gain 0.15 x the rigid
    reference gain (sys); wing 6.96 Hz (flutter.NOTCH_WING_HZ) in the roll gyro,
    tail heave 5.39 Hz (flutter.NOTCH_TAIL_HZ) in the pitch gyro

==========================================================================================
2. THE CONTROL LAWS AND THEIR GAINS  (successive loop closure at the design cruise, full fit)
==========================================================================================
  longitudinal: theta_cmd = -K_h h_m;  q_cmd = K_th (1 + w_i/s)(theta_cmd - theta_m);
                de_nu = s K_q (q_cmd - N_tail(q_m));  T = K_V (1 + w_iV/s)(V_cmd - V_m)
  lateral:      phi_cmd = -K_chi chi_m (GNSS course);  p_cmd = K_phi (phi_cmd - phi_m);
                da = s K_p (p_cmd - N_wing(p_m));  dr = -s K_r washout(r_m)
  reversion:    q_cmd = K_Ve (1 + T_Ve s) V_m (airspeed on elevator, throttle held) when the
                attitude reference is lost; roll keeps its rate loop and yaw damper
  s = q_ref/q (q_ref 169.9 Pa) x, in the DESIGN LAW, the fit factor: the fit's rate-loop DC
  gain normalised to the full fit's (it carries I_yy / I_xx AND the fit's static margin):
    fit 0  full set: cooled gimbal, Starlink, masts, do  I_xx  57.40 I_yy  59.88 kg m^2, CG 25%
        MAC -> pitch x1.000, roll x1.000
    fit 5  salvage gimbal, no Starlink, masts removed    I_xx  54.56 I_yy  53.15 kg m^2, CG 36%
        MAC -> pitch x0.560, roll x0.998

  rules (ASSUMED separations): inner <= servo/3 and <= band-low-edge f1/5; attitude = inner/3;
  outer = attitude/5; PI zeros at crossover/5; yaw damper for dutch-roll zeta 0.5 with the roll
      loops closed; reversion speed loop at the altitude loop's crossover,
  lead zero at crossover/1. The DESIGN LAW caps each inner gain at the structural ceiling of
      section 5.
  gain   unit            nominal  wc r/s    DESIGN  wc r/s  loop
  K_q    rad/(rad/s)      0.9415   6.091    0.6056   3.578  pitch-rate
  K_th   1/s              2.9837   2.030    2.0200   1.193  attitude
  K_h    rad/m            0.0216   0.406    0.0184   0.239  altitude
  K_V    N/(m/s)         34.1812   0.406   23.7195   0.239  airspeed
  K_Ve   rad/s/(m/s)      0.0080   0.406    0.0151   0.239  reversion speed
  K_p    rad/(rad/s)      0.5241   7.186    0.5205   5.697  roll-rate
  K_phi  1/s              4.4958   2.395    3.7891   1.899  bank
  K_chi  rad/rad          1.0095   0.479    0.7811   0.380  track
  K_r    rad/(rad/s)      0.7957      --    0.7841      --  yaw damper, washout 1.0 s
  PI zeros: attitude 0.406 / 0.239 rad/s, airspeed 0.081 / 0.048 rad/s (nominal / design); T_Ve
      4.19 s
  design law, pitch: the rule's crossover (6.09 rad/s) is above the structural ceiling; the
      gain is capped there -> 3.58 rad/s
  design law, roll: the rule's crossover (6.77 rad/s) is above the structural ceiling; the gain
      is capped there -> 5.70 rad/s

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
    pitch rate (inner), at elevator          6.09   34.5    3.6     --  FAILED -2.4dB @37.10
    pitch attitude, at q_cmd                 2.03   68.5   14.6     --  MET
    altitude, at theta_cmd                   0.41   95.9   13.3     --  MET
    airspeed, at throttle (all closed)       0.41   77.8   25.2     --  MET
    elevator, all loops closed               6.57   60.3    3.6   37.7  FAILED -2.4dB @37.06
    yaw damper alone, at rudder              2.34  142.8   26.6     --  MET (PM at 1.76)
    roll rate (inner), at aileron            7.19  120.5   10.6     --  MET
    bank angle, at p_cmd                     2.40   88.3   14.1     --  MET
    GNSS track, at phi_cmd                   0.48   58.6   21.3     --  MET
    aileron, all loops closed                9.23   79.6   10.3   27.1  MET
    rudder, all loops closed                 2.08   90.0   26.6     --  MET (PM at 1.02)

  NOMINAL — CONDITION 2: 1.2 Vs at the design altitude (loiter turn), fit 0, V 18.50 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          6.06   37.1    2.9     --  FAILED -3.1dB @37.10
    pitch attitude, at q_cmd                 2.11   67.9   14.3     --  MET
    altitude, at theta_cmd                   0.33  109.0   14.0     --  MET
    airspeed, at throttle (all closed)       0.38   79.0   25.3     --  MET
    elevator, all loops closed               6.53   58.2    3.0   37.8  FAILED -3.0dB @37.07
    yaw damper alone, at rudder              2.18  153.3   26.6     --  MET (PM at 1.75)
    roll rate (inner), at aileron            8.03  112.2   10.0     --  MET
    bank angle, at p_cmd                     2.47   88.3   13.7     --  MET
    GNSS track, at phi_cmd                   0.52   53.9   20.3     --  MET
    aileron, all loops closed                9.77   75.2   10.2   24.0  MET
    rudder, all loops closed                 1.95   68.9   26.6     --  MET (PM at 0.88)

  NOMINAL — CONDITION 3: 1.2 Vs at sea level (rail exit), power on, fit 0, V 15.37 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          8.70   41.7    2.2     --  FAILED -3.8dB @37.10
    pitch attitude, at q_cmd                 2.09   71.0   14.2     --  MET
    altitude, at theta_cmd                   0.17  132.5   16.6     --  MET
    airspeed, at throttle (all closed)       0.35   82.2   25.3     --  MET
    elevator, all loops closed               9.11   58.3    2.3   37.0  FAILED -3.7dB @37.04
    yaw damper alone, at rudder              none  |L|<1   26.6     --  MET
    roll rate (inner), at aileron            5.44  141.7   11.4     --  MET
    bank angle, at p_cmd                     2.11   93.7   14.8     --  MET
    GNSS track, at phi_cmd                   0.60   40.9   10.7     --  FAILED -4.1deg @0.60
    aileron, all loops closed                8.31   89.9   10.5   18.2  MET
    rudder, all loops closed                 1.79   53.1   26.6     --  MET (PM at 0.80)

  NOMINAL — CONDITION 4: design cruise, 3,700 m, fit 5, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.96   10.6   63.5    1.0  FAILED -5.0dB @37.13
    pitch attitude, at q_cmd                 2.30   64.0   13.8     --  MET
    altitude, at theta_cmd                   0.44   90.6   13.5     --  MET
    airspeed, at throttle (all closed)       0.48   78.7   24.5     --  MET
    elevator, all loops closed               6.46   10.5   26.3    1.0  FAILED -5.0dB @37.10
    yaw damper alone, at rudder              2.47  134.6   25.8     --  MET (PM at 1.70)
    roll rate (inner), at aileron            7.49  119.0   10.5     --  MET
    bank angle, at p_cmd                     2.41   87.6   14.0     --  MET
    GNSS track, at phi_cmd                   0.47   58.4   21.4     --  MET
    aileron, all loops closed                9.56   79.2   10.0   28.2  MET
    rudder, all loops closed                 2.19   90.5   25.8     --  MET (PM at 1.01)

  NOMINAL — CONDITION 5: 1.2 Vs at the design altitude (loiter turn), fit 5, V 18.50 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          5.95   16.2   63.0    1.7  FAILED -4.3dB @37.13
    pitch attitude, at q_cmd                 2.35   63.6   13.5     --  MET
    altitude, at theta_cmd                   0.37  101.0   14.2     --  MET
    airspeed, at throttle (all closed)       0.46   80.6   24.5     --  MET
    elevator, all loops closed               6.45   16.1   24.9    1.7  FAILED -4.3dB @37.11
    yaw damper alone, at rudder              2.34  140.9   25.8     --  MET (PM at 1.66)
    roll rate (inner), at aileron            8.37  110.5    9.9     --  MET
    bank angle, at p_cmd                     2.48   87.6   13.6     --  MET
    GNSS track, at phi_cmd                   0.51   53.8   20.4     --  MET
    aileron, all loops closed               10.13   74.5    9.8   25.2  MET
    rudder, all loops closed                 2.07   70.3   25.8     --  MET (PM at 0.87)

  NOMINAL — CONDITION 6: R-ENV-7 icing speed floor, 3,700 m, fit 0, V 22.77 m/s, q-schedule
      x0.78
    loop                                       wc     PM    GM+    GM-  verdict
    pitch rate (inner), at elevator          6.12   32.6    4.5     --  FAILED -12.4deg @0.31
    pitch attitude, at q_cmd                 1.91   69.2   15.1     --  MET
    altitude, at theta_cmd                   0.52   80.2   12.2     --  MET
    airspeed, at throttle (all closed)       0.44   76.2   25.2     --  MET
    elevator, all loops closed               6.61   64.2    4.6   37.1  FAILED -1.4dB @37.05
    yaw damper alone, at rudder              2.57  135.6   26.6     --  MET (PM at 1.86)
    roll rate (inner), at aileron            5.24  139.3   11.6     --  MET
    bank angle, at p_cmd                     2.24   88.9   14.8     --  MET
    GNSS track, at phi_cmd                   0.42   64.1   23.0     --  MET
    aileron, all loops closed                8.16   87.6   10.5   31.2  MET
    rudder, all loops closed                 2.30  120.6   26.6     --  MET (PM at 1.36)

  NOMINAL LAW: 66 cells, 53 MET, 13 FAILED; closed loop FAILED
    phugoid / low-frequency: C3 chi, C6 q
    structural (the mode through the notch): C1 q, C1 e_all, C2 q, C2 e_all, C3 q, C3 e_all, C4
        q, C4 e_all, C5 q, C5 e_all, C6 e_all
  A-37 RE-EVALUATED on the new plants: the fit-5 aileron cells now MEET 6 dB (worst GM+ 9.85
      dB; fit 5 I_xx is 0.951 x fit 0's);
  the pitch-rate-alone loop (v1's reversion) fails at 6 of 6 conditions; its PM at the phugoid
      crossing
  is short of 45 deg at 4 of them (the structural GM is the larger deficit elsewhere).

  3b. THE DESIGN LAW — fit schedule, the searched notch sets, sys's roll ceiling, inner gains
      at the structural ceiling, the re-tuned reversion (airspeed on elevator, throttle held).

  DESIGN — CONDITION 1: design cruise, 3,700 m, fit 0, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.67  117.1   13.7     --  MET (PM at 0.29)
    reversion: airspeed on elevator          0.58   71.4   24.1     --  MET
    pitch attitude, at q_cmd                 1.19   72.8   16.8     --  MET
    altitude, at theta_cmd                   0.24  113.0   14.1     --  MET
    airspeed, at throttle (all closed)       0.24   78.4   28.5     --  MET
    elevator, all loops closed               4.52   68.6   12.7   32.8  MET
    yaw damper alone, at rudder              2.32  144.3   26.7     --  MET (PM at 1.77)
    roll rate (inner), at aileron            5.70  116.7   11.8     --  MET
    bank angle, at p_cmd                     1.90   95.9   11.9     --  MET
    GNSS track, at phi_cmd                   0.38   63.5   24.9     --  MET
    aileron, all loops closed                8.82   62.9    7.9   26.7  MET
    rudder, all loops closed                 2.09  106.4   26.7     --  MET (PM at 1.11)

  DESIGN — CONDITION 2: 1.2 Vs at the design altitude (loiter turn), fit 0, V 18.50 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       3.25  107.5   13.0     --  MET
    reversion: airspeed on elevator          0.61   73.7   23.6     --  MET
    pitch attitude, at q_cmd                 1.25   72.6   16.5     --  MET
    altitude, at theta_cmd                   0.16  126.3   14.8     --  MET
    airspeed, at throttle (all closed)       0.22   78.0   28.5     --  MET
    elevator, all loops closed               4.56   64.5   12.7   32.2  MET
    yaw damper alone, at rudder              2.15  155.5   26.7     --  MET (PM at 1.77)
    roll rate (inner), at aileron            6.43  107.1   11.1     --  MET
    bank angle, at p_cmd                     1.99   96.3   11.3     --  MET
    GNSS track, at phi_cmd                   0.41   59.7   23.9     --  MET
    aileron, all loops closed                9.23   58.0    7.6   24.0  MET
    rudder, all loops closed                 1.96   87.0   26.6     --  MET (PM at 0.93)

  DESIGN — CONDITION 3: 1.2 Vs at sea level (rail exit), power on, fit 0, V 15.37 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       4.71   99.2   12.7     --  MET
    reversion: airspeed on elevator          0.64   84.5   26.0     --  MET
    pitch attitude, at q_cmd                 1.28   75.1   15.6     --  MET
    altitude, at theta_cmd                   0.06  138.0   17.9     --  MET
    airspeed, at throttle (all closed)       0.19   78.8   28.6     --  MET
    elevator, all loops closed               6.13   62.8    9.8   30.5  MET
    yaw damper alone, at rudder              none  |L|<1   26.7     --  MET
    roll rate (inner), at aileron            none  |L|<1   12.7     --  MET
    bank angle, at p_cmd                     1.44   98.9   12.8     --  MET
    GNSS track, at phi_cmd                   0.49   48.2   11.3     --  MET
    aileron, all loops closed                8.11   73.8    8.6   19.0  MET
    rudder, all loops closed                 1.80   76.1   26.6     --  MET (PM at 0.81)

  DESIGN — CONDITION 4: design cruise, 3,700 m, fit 5, V 20.05 m/s, q-schedule x1.00
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.04  110.9   13.8     --  MET
    reversion: airspeed on elevator          0.51   69.7   21.7     --  MET
    pitch attitude, at q_cmd                 1.12   64.7   19.8     --  MET
    altitude, at theta_cmd                   0.32   99.2   12.2     --  MET
    airspeed, at throttle (all closed)       0.28   80.3   27.7     --  MET
    elevator, all loops closed               2.25   79.1   13.8   33.4  MET
    yaw damper alone, at rudder              2.45  135.8   26.0     --  MET (PM at 1.71)
    roll rate (inner), at aileron            5.82  116.0   11.8     --  MET
    bank angle, at p_cmd                     1.94   94.7   11.8     --  MET
    GNSS track, at phi_cmd                   0.38   63.3   25.1     --  MET
    aileron, all loops closed                9.02   62.5    7.8   27.7  MET
    rudder, all loops closed                 2.20  106.6   25.9     --  MET (PM at 1.11)

  DESIGN — CONDITION 5: 1.2 Vs at the design altitude (loiter turn), fit 5, V 18.50 m/s,
      q-schedule x1.17
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.16  109.8   13.1     --  MET
    reversion: airspeed on elevator          0.53   72.2   21.2     --  MET
    pitch attitude, at q_cmd                 1.17   64.0   19.4     --  MET
    altitude, at theta_cmd                   0.23  115.1   12.9     --  MET
    airspeed, at throttle (all closed)       0.26   80.7   27.7     --  MET
    elevator, all loops closed               2.41   75.3   13.1   33.5  MET
    yaw damper alone, at rudder              2.31  142.3   26.0     --  MET (PM at 1.67)
    roll rate (inner), at aileron            6.58  106.1   11.1     --  MET
    bank angle, at p_cmd                     2.02   95.0   11.2     --  MET
    GNSS track, at phi_cmd                   0.41   59.6   24.1     --  MET
    aileron, all loops closed                9.46   57.4    7.4   25.1  MET
    rudder, all loops closed                 2.07   88.4   25.9     --  MET (PM at 0.93)

  DESIGN — CONDITION 6: R-ENV-7 icing speed floor, 3,700 m, fit 0, V 22.77 m/s, q-schedule x0.78
    loop                                       wc     PM    GM+    GM-  verdict
    reversion: pitch rate, at elevator       1.08  124.8   14.8     --  MET (PM at 0.25)
    reversion: airspeed on elevator          0.54   69.1   25.0     --  MET
    pitch attitude, at q_cmd                 1.11   72.9   17.4     --  MET
    altitude, at theta_cmd                   0.39   88.9   12.9     --  MET
    airspeed, at throttle (all closed)       0.27   78.9   28.5     --  MET
    elevator, all loops closed               4.36   77.3   12.7   33.7  MET
    yaw damper alone, at rudder              2.55  136.7   26.7     --  MET (PM at 1.87)
    roll rate (inner), at aileron            4.08  138.4   12.8     --  MET
    bank angle, at p_cmd                     1.72   94.1   12.8     --  MET
    GNSS track, at phi_cmd                   0.33   68.0   26.5     --  MET
    aileron, all loops closed                8.00   71.9    8.6   30.4  MET
    rudder, all loops closed                 2.31  127.8   26.7     --  MET (PM at 1.46)

  DESIGN LAW: 72 cells, 72 MET, 0 FAILED; closed loop ALL STABLE
  the reversion rows: all MET — the pitch-rate-only law's phugoid crossing is gone once
      airspeed feeds the elevator.
  what the design law costs: pitch-rate crossover 6.09 -> 3.58 rad/s, roll-rate 7.19 -> 5.70
      rad/s, altitude 0.41 -> 0.24 rad/s, track 0.48 -> 0.38 rad/s

==========================================================================================
4. CLOSED-LOOP POLES — every loop closed, both axes, every condition
==========================================================================================
  condition                        fit   n nominal Re  design Re   DR wn / zeta  verdict
  design cruise, 3,700 m             0  45    -0.1006    -0.0536   1.81 / 0.786  stable
  1.2 Vs at the design altitude (    0  45    -0.1105    -0.0573   1.86 / 0.833  stable
  1.2 Vs at sea level (rail exit)    0  45    -0.1422    -0.0615   2.00 / 0.776  stable
  design cruise, 3,700 m             5  45     0.3878    -0.0515   1.90 / 0.785  stable
  1.2 Vs at the design altitude (    5  45     0.6585    -0.0541   1.94 / 0.829  stable
  R-ENV-7 icing speed floor, 3,70    0  45    -0.0929    -0.0501   1.90 / 0.653  stable
  (max Re = the rightmost closed-loop root, 1/s; DR = the dutch roll, design law)
  -> nominal law FAILED; DESIGN LAW ALL STABLE.
  the open-loop spiral (+0.1090 1/s, T_double 6.4 s, dyn R-DYN-5) is closed by the bank loop:
  R-DYN-5's 'fcs demonstrates a bank hold' branch is met ANALYTICALLY, flight test R-FCS-4.
  design cruise, full fit: 22 longitudinal roots, slowest -0.0536, -0.183+/-0.093j,
      -0.471+/-0.798j
                          23 lateral roots, slowest -0.460+/-0.657j, -1.1601, -1.426+/-1.122j
  dutch roll closed loop zeta >= 0.653 at every condition against R-DYN-3's 0.08 (open loop
      0.230): MET

==========================================================================================
5. THE STRUCTURAL NOTCHES — flutter's first modes, now close together, and what they cost
==========================================================================================
  modes (flutter): tail heave 5.39 Hz band 4.85-5.92 (pitch gyro); wing bending 6.96 Hz band
  5.72-8.20 (roll gyro); tail pitch 9.89 Hz band 8.90-10.88 (pitch gyro); tail roll 6.64 Hz
      (roll gyro)
  structural criterion (sys, MIL-F-9490D): inner-loop |L| <= -8 dB over 0.7-1.4 f of the mode,
      one mode per gyro path, zeta 0.02, modal gain 0.15 x the rigid DC gain

  ROLL, nominal law, flutter's published notch: 6.96 Hz zeta_p 0.178 (-3 dB 2.48 Hz), 20 dB deep
    rigid crossover 7.19 rad/s (1.14 Hz) = f1 / 6.1; notch phase there -3.10 deg (a COST:
        negative)
    rigid loop PM 119.3 deg without the notch, 116.3 deg with it; with the mode too 120.5 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       5.72 Hz                 8.0       10.5   FAILED
      centre         6.96 Hz               -10.5        8.5   MET
      high edge      8.20 Hz                 2.9        6.2   FAILED
    holds 8 dB while the mode is within +/- 0.10 Hz of centre; flutter's band is +/- 1.24 Hz:
        the GVT must pin f1 that closely (R-FCS-2)

  PITCH, nominal law, flutter's published notch: 5.39 Hz zeta_p 0.100 (-3 dB 1.08 Hz), 20 dB
      deep
    rigid crossover 6.09 rad/s (0.97 Hz) = f1 / 5.6; notch phase there -1.92 deg (a COST:
        negative)
    rigid loop PM 88.6 deg without the notch, 86.6 deg with it; with the mode too 89.7 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       4.85 Hz                10.9       13.6   FAILED
      centre         5.39 Hz                -2.2       13.0   FAILED
      high edge      5.92 Hz                 9.0       12.2   FAILED
    even on the nominal mode the notch does not hold 8 dB at this gain

  ROLL, DESIGN LAW notch set: 6.96 Hz zeta_p 1.500 (-3 dB 20.88 Hz), 20 dB deep
    rigid crossover 5.70 rad/s (0.91 Hz) = f1 / 7.7; notch phase there -19.40 deg (a COST:
        negative)
    rigid loop PM 120.3 deg without the notch, 113.9 deg with it; with the mode too 116.7 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       5.72 Hz                -5.2       10.5   FAILED
      centre         6.96 Hz               -11.6        8.4   MET
      high edge      8.20 Hz               -10.5        6.1   MET
    holds 8 dB while the mode is within +/- 0.81 Hz of centre; flutter's band is +/- 1.24 Hz:
        the GVT must pin f1 that closely (R-FCS-2)

  PITCH, DESIGN LAW notch set: 5.39 Hz zeta_p 1.000 (-3 dB 10.77 Hz), 9.89 Hz zeta_p 0.600 (-3
      dB 11.87 Hz), 20 dB deep
    rigid crossover 3.58 rad/s (0.57 Hz) = f1 / 9.5; notch phase there -14.41 deg (a COST:
        negative)
    rigid loop PM 118.2 deg without the notch, 106.3 deg with it; with the mode too 108.4 deg
    peak |L| with the mode at:       with notch   no notch   (required <= -8 dB)
      low edge       4.85 Hz                -9.0        9.8   MET
      centre         5.39 Hz               -13.5        9.1   MET
      high edge      5.92 Hz               -12.3        8.3   MET
    holds 8 dB while the mode is within +/- 0.54 Hz of centre; flutter's band is +/- 0.54 Hz:
        COVERED

  CAN ONE NOTCH COVER BOTH? The tail-heave and wing modes are 1.57 Hz apart; one notch spanning
  4.85-8.20 Hz (centre 6.31 Hz, zeta_p 0.266) in both gyro paths, design-law gains:
    pitch  worst peak over its band   +6.8 dB   phase -2.5 deg at 3.58 rad/s
    roll   worst peak over its band   +3.2 dB   phase -4.0 deg at 5.70 rad/s
    -> NO: a notch as wide as both bands is too shallow at each band edge; the design law keeps
        one set per gyro path

  sys's crossover ceiling (R-SYS-9, f_struct/5 on the lowest mode): 6.77 rad/s; this file's v1
      roll rule gives 7.19 rad/s
    -> the ceiling BINDS the roll rule (+6.2%); the design law takes min(rule, ceiling) = 6.77
        rad/s — and then the structural ceiling below binds harder

  THE DESIGN LAW'S SEARCH — admissible inner gain K_max = 10^(-8/20) / max|L_unit| over 3 mode
      positions per band,
  all 6 conditions, fit schedule on; wc = the crossover K_max allows; phase = the notches at
      that wc (budget 20 deg)
    PITCH (tail heave + tail pitch notches, both bands):
       zeta_p heave zeta_p pitch    K_max   wc r/s  phase deg
               1.00         0.30    0.515     1.75       -6.2
               1.00         0.60    0.606     3.58      -14.4  <- design law
               1.00         1.00    0.777     4.81      -22.5
               1.50         0.30    0.612     3.50      -17.3
               1.50         0.60    0.719     4.29      -23.2
               1.50         1.00    0.923     5.35      -32.0
               2.00         0.30    0.661     3.72      -23.3
               2.00         0.60    0.778     4.42      -29.4
               2.00         1.00    0.998     5.39      -38.3
    ROLL (wing notch; wing and tail-roll modes), on post-GVT band (R-FCS-2) 6.26-7.66 Hz:
      on flutter's full band 5.72-8.20 Hz NO width leaves the roll-rate loop a crossover: the
          law rests on the GVT (+/- 10%)
             zeta_p    K_max   wc r/s  phase deg
               1.00    0.438     none         --
               1.50    0.520     5.69      -19.4  <- design law
               2.00    0.562     6.00      -26.0
    design law as built (yaw damper in): worst structural peak pitch -8.0 dB, roll -8.0 dB
    (the fit schedule matters here: fit 5's aft CG gives it 1.78x the full fit's pitch DC gain,
        so the modal path — ASSUMED proportional to it — is that much stronger)

  CAN THE NOTCHED ROLL LOOP STILL CONTROL THE MODES DYN GIVES?
    roll mode: tau_R 0.102 s (dyn), break 9.8 rad/s; roll-rate crossover 5.70 rad/s = 0.58 x
        the break
      -> the loop CANNOT shape the roll mode (sys's rule: >= 2 x the break; sys.ROLL_RULE_MET
          agrees); the airframe's own roll mode is Level 1 and needs no loop
    dutch roll: 1.98 rad/s; crossover / w_dr 2.9 (>= 2); closed-loop zeta 0.786 (the yaw damper
        does the work)
    spiral: open-loop root +0.1090 1/s; bank-loop crossover 1.90 rad/s = 17 x it: held

==========================================================================================
6. TURBULENCE THROUGH THE AUTOPILOT, AND THE GIMBAL AGAINST THE AIRFRAME
==========================================================================================
  dyn's Dryden case (sigma 1.54 m/s, L 533 m) and gust columns, 3000-point log grid; design
      cruise, full fit, design law
                                  q_rms deg/s  p_rms deg/s
    open loop, this grid                 2.80         2.59
    open loop, dyn                       2.80         2.59
    all loops closed                     0.83         1.50
  the autopilot takes 70% off the pitch rate and 42% off the roll rate the turret sees
  R-DYN-GIM-1 option 3 (fcs holds p_rms <= 0.45 deg/s, the EO blur budget): NOT MET — closed
      loop 1.50 deg/s = 3.4x it.
  The roll-rate loop is held by the structure to 5.7 rad/s,
  below the airframe's own roll break (10 rad/s): it cannot out-damp C_l_p. The fcs branch
  of R-DYN-GIM-1 is closed as NOT AVAILABLE; the turret's own stabilisation carries it.

  gimbal stabilisation crossover 20 Hz (dyn class figure) against:
    the short period 3.44 rad/s = 0.55 Hz        -> x37
    the pitch-rate loop crossover 0.57 Hz     -> x35
    the structural modes 5.39, 6.96, 9.89 Hz: the gimbal loop crosses ABOVE all of them
  the airframe loops and the gimbal loop are separated by more than a decade:
  they do not interact through the rigid body. The turret's own loop needs the same notches (or
      a
  mount that isolates them) — R-FCS-8. dyn's requirement for the EO ID channel is 14 Hz
      (R-DYN-GIM-2);
  the closed-loop base rate above is 0.30 of the open-loop one dyn sized it on.

==========================================================================================
7. TERRAIN-FOLLOWING AT 3,200 m AGL
==========================================================================================
  maximum followable terrain slope = asin(RoC_max / V) at layer 1's cruise speed at each
      altitude;
  RoC from prop.wot_point (BEMT + motor, full throttle); pd's shaft-power model (table x
      MOTOR_POWER_FACTOR) for comparison
     terrain m   MSL m   V m/s  RoC m/s  pd RoC  slope deg  grad %  hot RoC  hot deg
             0    3200   19.53     1.91    1.90       5.61     9.8     2.00     5.54
           500    3700   20.05     1.96    1.94       5.60     9.8     2.00     5.38
          1000    4200   20.58     2.00    1.99       5.58     9.8     1.86     4.88
          1500    4700   21.14     2.05    2.03       5.57     9.7     1.73     4.40
          2000    5200   21.72     2.05    2.00       5.42     9.5     1.58     3.91
          2500    5700   22.32     1.91    1.84       4.90     8.6     1.43     3.43
  hot = ISA +35 K. At the design point the aircraft follows 5.6 deg (9.8%) of terrain at
  cruise speed and full throttle; the slope limit falls with altitude (RoC itself peaks at
      4,700 m MSL, but the cruise speed rises faster than the RoC),
  and faster on the hot day. Steeper terrain is followed only with DEM preview.

  ENERGY: every metre of climb at cruise speed costs 0.279 Wh (prop trim map at 1.0 m/s: 1258
      -> 2264 W);
  the potential energy is 0.168 Wh/m, so the chain is 60% efficient in the climb increment. A
      metre
  of climb costs 0.80 s of station at 1258 W; 100 m of AGL command = 27.9 Wh = 1.3 min.
  A powered-back descent at the same rate saves 0.230 Wh/m (82% of the climb) while the
  descent gradient stays under D/W = 0.067; steeper and the rest is thrown away.

  THE 500 m RIDGE at design cruise (RoC 1.96 m/s, V 20.05 m/s):
      flank  run km  reactive AGL min m  preview start km  climb Wh  back Wh  net Wh
         5%   10.00                3200              0.00     139.7    115.1    24.6
        10%    5.00                3188              0.13     139.7     69.6    70.2
        20%    2.50                2944              2.63     139.7     34.8   104.9
        40%    1.25                2822              3.88     139.7     17.4   122.3
    the climb takes 256 s whatever the flank; on a reactive loop a 20% flank eats 256 m of the
        3,200 m
    AGL (the airframe stays 2,411 m above rec's upset floor; a GSD change of 8% for the
        sensor); with DEM preview
    the climb starts up to 3.9 km before the flank foot and AGL is held.

  ALTITUDE LOOP vs DEM (design law): crossover 0.24 rad/s, velocity constant K_v 0.057 1/s -> a
      ramp at the max
  climb rate is followed 34 m low (type-1 loop). AGL knowledge (isr): GNSS-DEM 3.2 m, baro-DEM
  12.1 m 1-sigma, against the F.7E's 5 m Nordic figure. On slopes tracking lag dominates;
  on the flat the DEM error is the AGL error. Neither matters to the airframe at 3,200 m AGL.

==========================================================================================
8. FAILURE MODES, REVERSION, THE ENVELOPE LIMITS AND DEPLOYMENT ARMING
==========================================================================================
  RATE-ONLY REVERSION (attitude reference lost, gyros and air data kept):
    nominal (v1) law — pitch-rate damper + airspeed on THROTTLE: slowest longitudinal root, per
        condition:
      C1 +0.0070, C2 +0.0067, C3 +0.0037, C4 +0.4015, C5 +0.6726, C6 +0.0076 1/s
      -> a slow DIVERGENCE at every condition where it is positive: height and attitude run away
    DESIGN LAW — pitch-rate damper + airspeed on ELEVATOR (throttle held):
      C1 -0.2269, C2 -0.2471, C3 -0.2785, C4 -0.2430, C5 -0.2674, C6 -0.2029 1/s
      -> stable at every condition; at cruise the speed/phugoid pair is -0.227+0.479j (zeta
          0.43)
    roll: spiral +0.1090 1/s open loop -> +0.0562 with the rate loops: T_double 12.3 s; a 1 deg
    bank reaches 30 deg in 61 s. Rate damping gives no restoring moment in bank: rate-only is
    a SHORT-TERM reversion, handed to a second attitude source within 12 s — or dyn's R-DYN-5
    dihedral (8.8 deg) makes it hands-off.

  LOSS OF GNSS (dead reckoning on TAS + magnetometer heading + the last wind estimate):
    velocity error 1-sigma: wind 1.50, TAS 0.40, heading 0.70 -> 1.70 m/s (ASSUMED sources)
         after  position 1-sigma m   AGL 1-sigma m   (baro-DEM + DEM read at the wrong place,
             10% terrain)
          1 min                 102              16
          5 min                 511              52
         15 min                1533             151
         30 min                3066             301
         60 min                6131             601
    102 m/min: after 5 min the position is 511 m out and the DEM is read at the wrong place;
    GNSS loss on station is a return-home event, not continue-mission. The altitude loop reverts
    to baro-DEM (12 m 1-sigma) at once.

  THE ICING SPEED FLOOR AS AN ENFORCED ENVELOPE LIMIT (R-ENV-7: `ops` owns the rule, fcs
      enforces it):
    ISA at 3,700 m is -9.1 C: INSIDE R-ENV-7's band, so any visible moisture on station sets
        the ice flag
    airspeed-command limiter: floor 18.50 m/s TAS clean (1.2 Vs, dyn), 22.77 m/s TAS (18.95
        EAS, env.R_ENV_7) with the ice flag,
    ceiling 28.96 m/s TAS (V_D 24.05 m/s EAS, sd). Cruise is 20.05 m/s: the floor BINDS — the
        law speeds up by 2.72 m/s on entry.
    at the floor: 1956 W iced (env) against 1258 W clean cruise; shaft power available 2823 W
        -> thrust suffices;
    station after an entry 1.03 h against the 1.5 h requirement: NOT met — the requirement
        holds in clear air only (R-ENV-7); exit within 15 min (env).
    the design law at the floor (condition 6): margins all MET, closed loop stable (dyn's clean
        derivatives; iced ones are not modelled)

  LOSS OF AIR DATA (pitot icing in cloud at 3,700 m, env's FAR 25 App. C point):
    env: the probe needs 14.0 W dry; sys budgets 14.0 W -> adequate (A-23 closed: sys now binds
        env)
    an under-heated probe catches E 0.80: ice grows 11.4 um/s on its face and closes a 1.5 mm
    orifice in 66 s. Reversion: synthetic airspeed = GNSS ground speed - last wind estimate,
    1-sigma 1.50 m/s. Iced stall (env) 17.51 m/s vs clean 15.39; 1.2 x iced Vs at 3-sigma =
        25.52 m/s,
    R-ENV-7's floor 22.77: the limiter flies 25.52 m/s TAS (the synthetic-airspeed floor binds)
        against the 20.01 m/s cruise,
    1.34x cruise power on the clean polar (a floor on the cost) until the probe clears. The
        heater is sized; R-FCS-6 proves it.

  RECOVERY ARMING on rec's floors (rec.H_MIN_UPSET):
    upset floor 411 m AGL (V_D upset, detection, staged opening, rec's margins): an auto-deploy
    is credited only at or above it; the motor-out glide and every contingency path end there.
    planned recovery deploys at 290 m AGL from level flight (rec) — below the upset floor,
        correctly: a level deployment needs less height
    climb-out: WOT RoC 1.69 m/s at 17.1 m/s from a 500 m field -> 243 s (4.2 km) below the
    upset floor, where a loss of control is not recoverable by the canopy (deploy anyway; not
        credited).
    on station the reactive ridge case keeps 2,411 m above the floor.

  LOST LINK (C2 and Starlink both lost; loiter 120 s, then home at cruise):
    energy left at the end of the planned sortie 513 Wh (pd reserve) = 22 min at 1258 W after
        the loiter
      headwind  ground speed  reach km  Wh from C2 edge   Wh/km   (C2 range 164 km, sys)
           0 m/s        20.0 m/s      27.0             2907    17.4
           5 m/s        15.0 m/s      20.3             3859    23.2
          10 m/s        10.0 m/s      13.5             5759    34.8
          15 m/s         5.0 m/s       6.8            11423    69.3
    from the edge of C2 range at the end of the sortie the reserve reaches home at NO wind in
        the table:
    the lost-link logic works on ENERGY-TO-HOME (energy_to_home(), a continuously computed
        bingo),
    not a timer (R-FCS-7)

  MOTOR OUT: best glide L/D 14.90 at 20.06 m/s TAS (C_L 0.798, pd.glide), sink 1.35 m/s
    from 3,200 m AGL to rec's 411 m upset floor: 41.6 km still air, 35 min aloft (full height
        47.7 km)
      headwind    0 m/s -> reach  41.6 km
      headwind    5 m/s -> reach  31.2 km
      headwind   10 m/s -> reach  20.8 km
      headwind   15 m/s -> reach  10.5 km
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
  may lower the levels for a 62 kg aircraft over sparsely populated ground.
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
    RoC at the design point, full throttle (m/s)      1.956    1.945    +0.5%     5%  CONVERGED
      (prop.wot_point vs pd.shaft_power_available)
    Wh per metre of climb at cruise (Wh/m)            0.279    0.282    -0.9%    15%  CONVERGED
      (prop.trim_point vs pd's cruise chain)
    pitot heater, icing (W)                          14.004   14.004    +0.0%     5%  CONVERGED
      (sys.PITOT_HEAT_W vs env.P_PITOT_ICING_W (A-23))
  what moved in fcs's own numbers, v1 -> re-baseline 2 (inputs imported, not retyped):
    plant: MTOW 61.57 kg, I_xx / I_yy / I_zz 57.40 / 59.88 / 115.67 kg m^2 (dyn), tau_R 0.102 s
    modes: wing 6.96 Hz, tail heave 5.39 Hz, tail pitch 9.89 Hz (flutter)
    deployment floor 411 m AGL (rec.H_MIN_UPSET; v1 carried an ASSUMED placeholder)
    icing floor 22.77 m/s TAS (env.R_ENV_7), now a condition of the margin table
    power-on trim at the rail exit (dyn, tail in the slipstream, eta_tail 1.41): elevator step
        +2.47 deg power-off -> on,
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
  1. fischer26e_sys.py, section 4 (ASE): WC_MAX_OK = 5.81 rad/s is the roll crossover that meets
     the margins on sys's one-mode model (the wing mode at its nominal frequency). With the mode
     anywhere in flutter's band (5.72-8.20 Hz), every condition and the fit schedule, this
         file's
     admissible roll-rate crossover is NONE on flutter's band and 5.69 rad/s on the post-GVT
         band.
     Corrected: sys.WC_MAX_OK -> fcs.W_TARGET['p'] (or the band-scanned figure); R-SYS-9's
         ceiling 6.77 rad/s
     is not the binding limit — the structural band is.
  2. sys's dyn values (roll tau, I_xx, spiral T2, actuation power) agree with dyn's live numbers
     to 5%: A-35 closed (sys now binds them from dyn).
  3. fischer26e_pd.py, climb_energy(): RoC at the top of climb 1.94 m/s from layer 1's
      shaft-power
     model against prop's BEMT/motor 1.96 m/s (-1%); within this file's 5% tolerance. prop owns
         the correction.
  4. fischer26e_sys.py G_MODE = 0.15: the modal gain is stated as a fraction of the RIGID DC
      gain, so
     the structural path scales with the fit's static margin (fit 5: x1.78 in pitch). A mode's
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
      scatter with the notch in; each mode located within +/- 0.81 Hz (wing) and +/- 0.54 Hz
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
  R-FCS-8   Turret stabilisation loop (20 Hz class) checked against the 5.4, 7.0 and 9.9 Hz
      modes (notch or isolating mount) on a shaker.
  R-FCS-9   Terrain-following over a surveyed ridge: AGL error and preview climb against
      section 7; Wh per metre from the pack log within 15% of 0.279.
  R-FCS-10  Software plan (PSAC) with the level allocation of section 9 agreed before release
      software flies.
  R-FCS-11  An ice-flag input (ice detector or declared visible moisture in R-ENV-7's band) and
      the airspeed-command limiter in HIL: the law holds >= 22.8 m/s TAS within 0.5 m/s from
      the flag and the exit is flown inside env's 15 min.
  R-FCS-12  Deployment arming on rec's floors in HIL: upset auto-deploy credited at >= 411 m
      AGL, glide and contingency paths terminate there, level recovery at 290 m AGL; the 243 s
      climb-out exposure below the upset floor accepted by `ops` in its hazard areas.

```
