# BRIEF — module `fcs` : flight control laws, margins, terrain-following, the notch

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).
(WAVE 2 — import `dyn`, `flutter`, `sys` if they exist with guarded imports; otherwise
carry stated placeholders and mark them)

## 1. Linear models and loops
* Longitudinal and lateral state-space at the design cruise and at 1.2 Vs, from dyn's
  derivatives (or your own if dyn is absent — then say so and match sd's neutral
  point). Rate loops, attitude loops, airspeed/altitude loops with stated sensor
  and actuator lags (IMU, baro, GNSS, the servo rate dyn gives). Gain and phase
  margins per MIL-F-9490D (6 dB / 45 deg) at every condition; publish a table.
* The structural notch: centred on flutter's f1 with its band (or sd's boom f1 and a
  placeholder wing f1); what it costs in phase at the roll-loop crossover; whether
  the roll loop can still control the dutch roll / roll mode dyn gives.

## 2. Terrain-following at 3,200 m AGL
* The altitude loop with DEM uncertainty (the 5 m Nordic sigma from isr or from your
  own baro+DEM budget), terrain slope vs climb capability (prop's climb rate at
  altitude or pd.climb_energy's RoC): the maximum terrain slope the aircraft can
  follow at cruise speed, and what happens over a 500 m ridge. The AGL command
  authority vs the pack energy: every metre of climb costs Wh; publish it.
* Gimbal pointing / airframe coupling: the gimbal's stabilisation loop bandwidth
  (dyn) vs the airframe's short period.

## 3. Failure modes and reversion
* Rate-only reversion, loss of GNSS (dead-reckoning drift), loss of air data (pitot
  icing at 3,700 m in cloud — `env`), loss of link (return-to-home logic and its
  energy), motor-out glide management to a recovery point (45 km at best L/D).
* Software architecture and assurance-level allocation: state what a DO-178C-like
  allocation would be and that none exists yet.

## selfcheck()
Closed-loop poles left of the axis at every condition or the report says FAILED;
margins computed from the same models the table prints; the notch's phase cost is
negative; the terrain-slope limit falls with altitude.
