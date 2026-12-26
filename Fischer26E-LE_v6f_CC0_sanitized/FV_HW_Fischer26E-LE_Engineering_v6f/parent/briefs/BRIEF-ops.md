# BRIEF — module `ops` : catapult, launch and recovery operations, mission profiles, logistics

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. The catapult
* Layer 1 finds 4,750 J at 1.2 Vs, 1.47x the 3,227 J the build page sized the LE
  rail on. Design the rail: stroke, bore, reservoir volume and pressure for a stated
  constant-force pneumatic cylinder with friction; carriage mass; the g on the
  gimbal (R-PD-GIMBAL-G) vs the stroke; a table of stroke vs g vs rail length that
  fits a vehicle. Can the 26-M's launcher (a 6 m, 10.5 kJ rail in the family) launch
  the 26E? Say so with numbers.
* Launch limits: the crosswind limit from sd.crosswind_limit() (3.4 m/s) and the
  rail-heading rule; hot-and-high: the climb-gradient gate (pd.CAT_CLIMB_GATE) vs
  density altitude using pd.launch_case at pd.isa(h, dT); publish the density
  altitude at which the launch fails on a standard and a +35 K day.

## 2. Recovery operations
* Recovery site size from rec's drift footprint (or your own integration from sd's
  sink speed if rec is absent); descent time from 3,200 m; the wind limit for a
  recovery in a stated field size; ground handling of a 44 kg aircraft with a
  parachute on the ground in wind (the canopy drags it).

## 3. The 4-hour shift and the day
* A mission timeline: cryocooler cooldown, pre-flight, launch, climb 22 min, 4 h
  station, descent 13 min, recovery, turnaround; the pack swap; charge time on a
  stated charger and generator; sortie rate per aircraft and per pack; the number
  of aircraft and packs for 24 h overwatch (use case A) with a stated availability.
  Energy per day and the generator fuel per day at a stated charger efficiency.
* Transit: how far the aircraft can go out and back at cruise and still hold a
  stated station time.

## 4. Hazards
* Li-ion thermal runaway of a 6.6 kWh pack: energy release, the handling and
  storage rule, a stated distance; propeller hazard at pusher launch; the parachute
  cutters; the cryocooler pressure vessel.

## selfcheck()
Rail energy balances (stored = KE / eta + friction); the g limit scales as v^2/2L;
the density-altitude ceiling is monotone in dT; the day's energy sums.
