# BRIEF — module `install` : powertrain and pack installation, cooling, high-current bus

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes the layer-1 rows "motor + ESC + propeller + mount", "pack mounting + crash
retention" (R-SD-PACK-1) and the shoe path (R-SD-SHOE-1), and gives `env` and `sys`
the thermal and electrical interfaces they need.

## 1. The pusher installation
* Motor mount and pusher bulkhead at pd.X_MOTOR: motor mass at the ultimate load
  factors from `sd`, gyroscopic moment of the prop at the pitch rate `dyn` will need
  (state it as a stated rate for now), thrust and torque, and the 9 g USAR.561 crash
  case forward. Size the bulkhead laminate and four bolts; publish margins and mass.
* Prop clearance from the booms and the ground at airbag contact (sd.recovery_report()
  gives the stroke); the folding prop's stowed envelope for the parachute deployment.

## 2. Cooling — electric, but not free
* ESC: loss at the climb current (from pd.MOTOR_P_MAX_W, pd.ETA_ESC — state the split)
  at +50 C ambient in the pod, with the ram duct at 1.3 Vs; heatsink sizing by a
  stated Nusselt correlation; junction temperature vs a stated limit. At 4,700 m the
  air is 25% thinner: re-run. State the derate if it fails.
* Motor: copper + iron loss at climb, outrunner in free stream behind the pod — is it
  in the pod's wake? State the assumption and the temperature.
* The pack in cruise: I^2R at pd.P_CRUISE_W is small; at climb current it is not.
  Compute the pack's self-heating at climb and at the 9 g... no — at the max-power
  climb, and hand `env` the number. `env` owns the cold-soak heater; you own the
  hot-day pack temperature rise and the pack's convective path.

## 3. The pack as a structure
* Pack module design: 12S24P of 21700 cells (pd.PACK), cell holders, nickel/busbar
  cross-section for the max current at a stated temperature rise, BMS placement, the
  heater film `env` will size (leave a mass and a thermal interface).
* Crash retention keel: the R-SD-PACK-1 load (sd.joint_report()['P_crash']) into the
  pod, laminate and bonded-joint sizing at sd allowables, and the catapult shoe path
  through it (sd.joint_report()['P_shoe']). Publish the mass against layer 1's
  STRUCT_PACK_FRAC placeholder.
* Pack removal for charging: a swap pack must come out and go in in a stated time
  without tools on the wing side; state the connector and its rating.

## 4. High-current bus and harness
* Bus from the pack to the ESC: gauge for the max current at a stated voltage drop,
  length from the layout stations, mass. The 12S bus to the avionics DC/DC.
* Publish `installation_items()` -> lists of (name, kg, x) for the motor group and
  the pack group so `mass` can compose them; state each row's basis.

## selfcheck()
Energy balances in the cooling; margins computed from the same allowables `sd` uses
(import them); the bus voltage drop is below its limit or the report says FAILED;
masses positive; the crash load equals sd's.
