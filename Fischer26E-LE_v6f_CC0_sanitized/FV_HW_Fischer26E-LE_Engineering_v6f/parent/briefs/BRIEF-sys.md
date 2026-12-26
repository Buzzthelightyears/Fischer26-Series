# BRIEF — module `sys` : electrical load, power system, links, RF, safety, requirements

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes the hotel-load decomposition (pd.HOTEL_ITEMS is ASSUMED), the harness, the
Starlink and C2 links, the aeroservoelastic question, and gives the package its
requirements-compliance matrix.

## 1. Electrical load by phase
* Build the load up by item and phase (pre-launch with cryocooler cooldown at
  pd.CRYO_COOLDOWN_W, launch, climb, station, relay-active, EW-active on the dome mast,
  descent, post-landing) from stated component specs: Starlink Mini 25-40 W, Jetson
  Orin NX modes, FC, GNSS, the mast-gimbal RF suite (F.7A — state it), servos from a
  stated average (dyn will replace it), pitot heat, the cryocooler. Publish the
  phase loads against pd.HOTEL_W and hand layer 1 the corrected steady figure BY
  CALLING pd.endurance_at(hotel=...).
* DC/DC converters, their efficiency, the avionics bus, BMS quiescent; a computed
  harness by gauge and length from the layout stations, its mass vs pd.HARNESS_MASS.

## 2. The pack as a system
* BMS: cell balancing, the cut-off, state-of-charge estimation for a Si-anode cell
  whose voltage curve is not the P45B's (state the risk), the heater film interface
  (`env` sizes the energy), charge time on a stated field charger — 5,640 Wh usable
  is a lot of energy for a field: kW of charger, hours, and the generator fuel.

## 3. Links
* Starlink from 3,200 m: the link is nearly free at altitude (the encyclopedia's
  0.9 dB) — re-derive it. Look angles, the terminal's field-of-view vs the dorsal
  mount and the wing, Doppler at 20 m/s (trivial — say so), rain fade at Ku.
* C2 / telemetry via the mast gimbals: a link budget at a stated band, EIRP, range vs
  the radio horizon from 3,200 m; the relay-down to the low Fischer 26. EMCON: what
  a buffer-and-burst profile costs in energy and buys in emission time.

## 4. Aeroservoelastic
* The roll loop bandwidth vs the first wing bending mode (state layer 2's boom and a
  placeholder wing f1 — `flutter` publishes the real one): the rule, the notch, and
  whether the loop can control the roll mode `dyn` will give (use a placeholder and
  mark it).

## 5. Safety and compliance
* A functional hazard assessment at the top level: loss of thrust (glide 45 km),
  loss of link (Starlink AND masts), pack thermal runaway (the 9 kWh question),
  gimbal failure, recovery failure; a quantitative objective and where the design
  stands against it with stated failure rates.
* A requirements matrix: every R-PD-* and R-SD-* in layers 1-2 plus your own, with
  owner, status (complied / analysis-only / open / does not comply). Count them.

## selfcheck()
Phase loads sum from items; link margins reproduce a closed-form Friis case; the
harness mass is positive and scales with length; the matrix has no duplicate IDs.
