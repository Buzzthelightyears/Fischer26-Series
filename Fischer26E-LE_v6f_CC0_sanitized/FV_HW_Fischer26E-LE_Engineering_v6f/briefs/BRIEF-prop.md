# BRIEF — module `prop` : the 26E's propeller and motor at the 26E-LE's points

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The 26E's `fischer26e_prop.py` holds a BEMT map of the chosen prop, the motor/ESC model and
the cruise/climb/launch equilibria at the 26E's points. Call it at the 26E-LE's.

## 1. The equilibria, re-run
* Cruise: `pd.V_CRUISE_DESIGN` at `pd.STATION_ALT` (rho `pd.RHO_ST`), shaft power from
  `pd.MISSION` / `pd.P_CRUISE_W` minus the hotel; the 26E's prop map at THIS J and this
  density. Publish eta_prop, rpm, torque, motor and ESC efficiency and the electrical
  power at the pack; compare with layer 1's chain (`pd26e.ETA_MOTOR_CRUISE`,
  `pd26e.ETA_ESC_CRUISE`, `pd26e.ETA_PROP_CRUISE`) and say whether layer 1's cruise point
  moves. Give the on-station time at your eta BY CALLING `pd.mission(...)` with the
  globals set and restored (the way `pd` already calls `pd26e`). Also the trimmed point:
  add `sd.CD_TRIM_CRUISE` (layer 2's finding) and publish the station time with trim drag.
* Climb: 1.3 Vs from the 500 m field to 1,500 m MSL at WOT; the hot-and-high corner
  (`pd.FIELD_ELEV_MAX`, `pd.DT_HOT`); the arctic corner (`pd.DT_COLD`). Climb energy vs
  `pd.MISSION['E_climb']`.
* Launch: `pd.LAUNCH_CORNER['V_exit']` at the corner, WOT; thrust at exit; the climb
  gradient against `pd.CAT_CLIMB_GATE`.
* The 26E's station (3,200 m AGL) with the EW fit, as a cross-check against
  `pd.MISSION_26E_ALT`.
* Tip Mach, blade-passing frequency and tip speed at the new cruise rpm for `sig`.

## 2. What is different at 1,000 m
Denser air, lower TAS, lower rpm: where on the eta-J map the aircraft now sits, and whether
the 26E's pitch is still right. If a different pitch of the SAME family buys more than a
stated threshold of station time, publish it as an OPTION (R-PROP-LE-1), not an adoption:
the prop is a common part (D5 spirit). Thermal: the motor at the lower-altitude climb is
cooler-air but higher-density; cite `install26e`'s model only if it is parameterised.

## 3. DELTA AGAINST THE 26E
eta_prop cruise, rpm, torque, P_el cruise, climb energy, launch thrust, tip speed, BPF.

## selfcheck()
At the 26E's own cruise point your call reproduces `prop26e`'s published cruise eta and rpm
to a stated tolerance; energy balances at every equilibrium; eta in (0,1); the cruise
equilibrium reproduces `pd.P_CRUISE_W` within the eta difference you report.
