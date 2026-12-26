# BRIEF — module `env` : the environment — cold soak, hot day, icing, the heater energy

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes R-PD-PACK-T and R-PD-SL-T, and puts a number on the arctic endurance layer 1
prints WITHOUT the heater energy (4.56 h).

## 1. Cold soak at -40 C, 3,700-4,700 m
* Thermal model of the pack: a lumped-capacitance pack (20.9 kg, a stated cell heat
  capacity) in the pod with a stated insulation (thickness, k) and the convective
  outside at 19.5 m/s and -40 C (or colder at altitude — pd.isa(h, pd.DT_COLD)).
  Hold the cells above +5 C: the steady heater power, the pre-launch warm-up energy
  from a -40 C soak, and the in-flight energy over the 4 h shift. Publish the
  on-station time WITH the heater BY CALLING pd.endurance_at(hotel=...). Compare the
  P45B fallback (rated -40 C) and the Si-anode baseline (-20 C) on the same basis.
* The cryocooler at -40 C: cooldown time and power at cold vs the 25 W steady;
  the gimbal's bearings and grease; the servos; the Starlink Mini rated to -30 C
  (R-PD-SL-T: heater or enclosure, mass and power, or a stated operating limit).
* Pitot heat: the power a stated probe needs in icing at 20 m/s; total air
  temperature.

## 2. Icing
* At 3,700 m over Nordic terrain the aircraft is IN cloud a stated fraction of the
  time at 0 to -20 C: a stated icing-severity model (LWC, MVD), the collection
  efficiency of a 0.59 m chord at 20 m/s (a stated correlation), ice accretion rate,
  its mass and its drag/CLmax penalty (state a cited penalty band) after a stated
  exposure; what it does to the stall margin (1.3 Vs) and the endurance. If the
  aircraft cannot carry a de-icing system, say what the operating limit is.

## 3. Hot day, +50 C, Sahel
* Solar soak on the skin (a stated absorptivity), pod internal temperature, the
  pack's allowable discharge temperature, the ESC (install) and the cryocooler's
  heat-rejection at +50 C; dust on the turret window; density-altitude effects are
  layer 1's (cite them).

## 4. Density altitude, humidity, the mountain corner
* Summarise the envelope corners as a table: on-station hours at each corner WITH
  the environmental loads, against 4 h.

## selfcheck()
Heater energy is zero at +5 C ambient and grows monotonically with cold; the lumped
model conserves energy; icing mass grows with exposure; every corner's endurance is
at or below layer 1's no-heater figure.
