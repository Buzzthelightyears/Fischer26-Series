# BRIEF — module `prop` : propeller map, motor model, powertrain equilibria

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes R-PD-PROP, the largest assumption in layer 1: ETA_PROP_CRUISE 0.78, ETA_PROP_CLIMB
0.70, a momentum-theory static thrust with FoM 0.70, and a back-EMF power lapse. Every
endurance figure in the package moves with the cruise eta this module publishes.

## 1. A real propeller map — BEMT from scratch, pure stdlib
* Blade geometry: choose and JUSTIFY a folding two-blade propeller for a T-Motor
  U11-II-class outrunner (KV 120, 12S, ~2.6 kW electrical) on a pusher. Evaluate 22, 24
  and 26 in at two or three pitches; state P/D, chord and twist distributions from a
  stated pitch law. The build page says 22 in / 111 N; check it at THIS mass.
* Section aerodynamics: 2-D cl/cd for a Clark-Y / RAF-6 class section with a stall model
  and a Reynolds correction (blade Re at 3,700 m and 20 m/s is low). Name the sources.
* Solve the BEMT per annulus with Prandtl tip AND hub loss, swirl, and a Glauert/Buhl
  high-inflow correction. Report the convergence criterion.
* Produce C_T, C_P, eta vs J for the candidate family as a table. Static thrust (J=0, with
  the momentum-theory caveat). The cruise point (pd.V_CRUISE_DESIGN at pd.CRUISE_ALT),
  the launch point (pd.launch_case()['V_exit'] at sea level, WOT), the climb point at
  1.3 Vs at 500, 2,000 and 3,700 m, and the mountain corner at pd.CRUISE_ALT_MAX.
* Tip Mach and a noise-relevant tip-speed statement (this is an ISR aircraft; `sig`
  will use the blade-passing frequency and tip speed you publish).

## 2. The motor and the pack behind it
* A KV/Rm/I0/iron-loss motor model anchored on the manufacturer's published class data
  (say plainly which constants are ASSUMED). Efficiency map vs torque and rpm.
  Thermal: copper loss at the climb current at +50 C ambient in thin air at 4,700 m —
  is the motor's continuous rating still the limit, or is the winding temperature?
* ESC efficiency vs current. Pack voltage under load from pd.PACK['R_pack'] and the
  cell's DC resistance: the back-EMF ceiling (pd.RPM_CAP) moves with sag.
* Solve the equilibrium rpm where absorbed power = available power at every flight
  point above. Publish the cruise eta_prop WITH A BAND from the named model choices,
  the static thrust, T/W at MTOW, the climb-gradient at release (pd.CAT_CLIMB_GATE),
  and the service ceiling — and compare each against layer 1's placeholder.

## 3. What it does to the aircraft — BY CALLING LAYER 1
* Re-run pd.endurance_at() / pd.mission_energy() with your cruise and climb eta in
  place of ETA_PROP_CRUISE / ETA_PROP_CLIMB (set the module globals in a controlled
  way, restore them after) and publish the on-station time and its band. Do not
  re-implement the mission.
* Sensitivity table: on-station hours across your eta band and across a +/-10% motor
  loss band. This is the point of the module.
* REQUIREMENTS with acceptance numbers: a whirl-rig / thrust-stand map of the chosen
  prop (static thrust within X% of BEMT), a motor dyno (efficiency at the cruise
  torque within Y points), a cold-chamber run of the ESC and motor at -40 C.

## selfcheck()
BEMT reduces to actuator-disc momentum theory in the lightly-loaded limit; eta -> 0 at
J=0 and at zero thrust; C_P > 0; the motor model's efficiency is in (0,1) and falls to
zero at zero torque; energy balances at every equilibrium; the equilibrium at the
cruise point reproduces pd.P_CRUISE_W to within the eta difference you report.

Report honestly. If the computed cruise eta is materially below 0.78 and the on-station
time falls below 4 h, say so and publish the corrected numbers. Do not tune the prop to
recover the old answer.
