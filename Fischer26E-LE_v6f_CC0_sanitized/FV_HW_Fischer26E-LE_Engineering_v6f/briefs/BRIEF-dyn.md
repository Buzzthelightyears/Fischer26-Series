# BRIEF — module `dyn` : inertia with the swap, modes at the new cruise, slew disturbance

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Inertia
* `dyn26e.inertia_tensor()` binds the 26E's statement: rebuild its element list from
  `pd.MASS_ITEMS` (the EW rows: tray + forward module + core in the nose, no turret, no
  Starlink) using `dyn26e`'s helpers (`_wing_strips`, `_rod_own`, `_plate_own`,
  `_block_own`) — PARENT-API FINDING if `inertia_elements()` takes no rows argument.
  Publish I_xx, I_yy, I_zz, I_xz for every `pd.CG_CASES` fit; compare with the 26E's
  `dyn26e.INERTIA_FULL`; `sd.I_NOSE_OUT` / `I_NOSE_IN` as a cross-check.
* Mast-gimbal pod own inertia about its slew axis = `sd.I_SLEW` (import; do not rebuild).

## 2. Modes at the 26E-LE's points
* `dyn26e.long_derivs(V, rho, cg, m)` and `lat_derivs(...)` at `pd.V_CRUISE_DESIGN`,
  `pd.RHO_ST`, each CG of `pd.CG_CASES`, and at 1.2 Vs at the station; the matrices with
  the new inertia. Short period, phugoid, dutch roll, roll, spiral: frequency, damping, CAP,
  MIL-F-8785C level. The CG is 10 % MAC forward of the 26E's: say what that does to the
  short period and to the elevator per g (the tail is common).
* Pusher effects at the new cruise: `power_pitch_coupling`, `gyroscopic` at prop's rpm (or
  `pd26e`'s), the A-39 power-on trim step at rail exit at the EW-fit mass.

## 3. The gimbals as disturbances (not as a payload)
* Slew: `sd.T_SLEW`, `sd.T_SLEW_PAIR`, `sd.M_GYRO_SLEW` as yaw/roll moment inputs to the
  lateral model: the attitude excursion in deg and the rudder/aileron to hold it, at V_C
  and at 1.2 Vs. Publish `SLEW_DISTURBANCE` for `fcs`.
* Turbulence: `dyn26e.turbulence_rates` at the station (1,000 m AGL: the Dryden scale and
  intensity at the LOWER altitude — state MIL-F-8785C's low-altitude form and its band):
  RMS rates for `fcs`. Nothing about what the gimbals point at.

## 4. Actuation
* Hinge moments at the new V_D (`sd.V_D`) and `sd`'s deflections; the 26E's servos
  (`dyn26e`'s chosen class) checked, not re-chosen: margin and power for `sys`.

## 5. DELTA AGAINST THE 26E
I_xx..I_xz, short-period f/zeta, dutch-roll f/zeta, spiral T2, roll tau, CAP, servo margin.

## selfcheck()
Triangle inequality on the inertias; with the 26E's rows and points your rebuild reproduces
`dyn26e.INERTIA_FULL` and its cruise modes to a stated tolerance; derivative signs; the
hinge moment scales with V^2; the slew response is linear in torque.
