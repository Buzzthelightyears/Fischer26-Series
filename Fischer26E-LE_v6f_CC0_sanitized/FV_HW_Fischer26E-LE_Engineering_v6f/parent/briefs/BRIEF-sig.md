# BRIEF — module `sig` : signatures, threat, survivability

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The F.7E pages argue survivability by altitude cost. Compute it.

## 1. Signatures, each from other modules' numbers
* Radar: physical-optics RCS of the loft (pd geometry; a stated facet model you write
  inline) at X-band and L-band, nose/side/below aspects, with the turret, the Starlink
  terminal (a flat plate!), the masts and the carbon wing's reflectivity stated.
  Say plainly PO is not valid at L-band for this size.
* Infrared: an electric aircraft has no exhaust. Sources: the ESC and motor at
  climb power (install's temperatures or a stated placeholder), the cryocooler's
  warm end, the Starlink terminal (~30 W in a thin box), the skin at ambient against
  a cold sky, the pack. LWIR and MWIR contrast vs a stated background; detection
  range for a stated ground sensor.
* Acoustic: prop blade-passing frequency and tip speed from prop (or pd.PROP_D and a
  stated rpm), a stated source level model, spherical spreading + atmospheric
  absorption from 3,200 m; audibility on the ground.
* Visual: contrast and angular size from 3,200 m; the sun-glint of the turret window.
* RF: this is the big one. Starlink Ku-band uplink EIRP from the dorsal terminal
  (spec), the C2 link on the masts, the dome mast when jamming: ESM detection and
  TDOA geolocation ranges. Buffer-and-burst EMCON (sys) vs continuous.

## 2. Threat and survival
* A stated threat laydown: FPV interceptors 0-5 km (kill probability vs altitude and
  vs the 26E's 19.5 m/s), the 5-7 km class (6,858 m confirmed kill), MANPADS, a
  SHORAD gun. P(detect) per channel per sortie from the ranges above, P(engage|detect)
  and P(hit|engage) STATED per threat because nothing here can compute them, and a
  per-sortie survival with a ranking of what buys the most: altitude, EMCON, speed
  (there is none), a decoy, evasion.
* The altitude argument itself: at 3,200 m the aircraft is inside the 5-7 km class
  envelope; quantify what 3,200 m buys vs 300 m and vs 5,000 m against each threat,
  and what 5,000 m would cost in endurance BY CALLING pd.endurance_at.

## selfcheck()
RCS of a flat plate reproduces 4 pi A^2 / lambda^2; ranges fall with source level;
the survival product is in (0,1]; EMCON reduces the RF detection range.
