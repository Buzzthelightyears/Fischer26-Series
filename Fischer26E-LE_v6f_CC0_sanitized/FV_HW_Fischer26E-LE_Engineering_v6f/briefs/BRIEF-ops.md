# BRIEF — module `ops` : the 26E's launcher at the EW mass, stand-off geometry, three-up, charging, hazards

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. The launcher (common)
* `ops26e.launch_on(h, dT, m=pd.MTOW)` at sea level, the design field and the corner: the
  reservoir pressure the 26E's adopted launcher needs for `pd.LAUNCH_CORNER['V_exit']`,
  the peak g against `pd26e.CAT_G_MAX` (layer 1 says 5.87 vs 6.0 — reproduce it from the
  launcher, not from layer 1's rule), the density-altitude ceiling on a standard and a
  +35 K day; the crosswind limit `sd.XWIND_LIMIT` and the heading rule.

## 2. Stand-off geometry and the sortie
* Station 3-5 km behind the FLOT at 1,000 m AGL: the transit `pd.TRANSIT_KM`, the climb
  profile (`pd.MISSION['t_climb']`), the loiter pattern a stated turn radius at
  `pd.V_CRUISE_DESIGN` fits inside the stand-off band, the dead-stick glide from the
  station (`pd` prints 14.9 km) against the FLOT distance: where the aircraft lands if the
  motor stops at the near edge. Wind: a stated head/tail component and what it does to
  transit energy.
* The three-up rotation (`pd.FLEET`) with `ops26e`'s turnaround model: launch/recovery
  crew time, the pack swap of a 22P pack WITH a forward module (two modules to swap, or
  charge in place? price both), charging 5,170 Wh on `ops26e`'s charger and generator: kW,
  hours, fuel per sortie and per 24 h with 3 up; packs per aircraft; crews.

## 3. Recovery operations
Site size from `rec`'s footprint (or your own integration from `sd` if absent); 61 kg on
the ground in wind; the gimbals stowed (R-SD-LE-11) before the crew approaches.

## 4. Hazards
22P Li-ion thermal runaway (energy, distances); the forward module in the nose next to the
crew at recovery; RF-off distances on the ground FROM THE CITED EIRP ONLY (F.7A key) — a
distance, not a model; propeller at pusher launch; cutters.

## 5. DELTA AGAINST THE 26E
Reservoir pressure, peak g, DA ceiling, turnaround, charger hours, fuel/day, airframes,
packs, crews.

## Round 2 and 3 notes
The station time is read from `mass` (composed, with trim), not layer 1. The launcher runs at the
composed mass (`MTOW_COMPOSED`), not `pd.MTOW` as section 1 says; `ops` no longer exports a
module-level `MTOW`. Page text is read from live values.

## Round 4 note (3-string closure; values moved again in rev 10, mesh node, 2026-10-07)
At the composed 62.69 kg (12S21P): corner 7.017 bar(g), peak 5.988 g against 6.0 (margin 0.012 g, used
up by a 0.02 m/s tailwind; revision 9: 0.057 g and 0.09 m/s), g-gate DA ceiling 2,710 m standard day
and 2,697 m on a +35 K day (hot-day launch field limit 1,522 m); 3.33 h on station after the
homeward cruise (3.21 h in 10 m/s). Adopted option A2 (swap both modules, two technicians, 20 min
turn): 6 airframes, 9 21P pack sets, 6 x 1.5 kW chargers, 2 x 10 kVA, 68 L petrol and 27 crew per
24 h, 22.8 sorties per 24 h; option A (one technician, 28.3 min) now needs 7 airframes; charging in
place needs 11. The shorter station time and the larger mass are the mesh node's (`msh`, 0.452 kg,
17.4 W). D7: no link or range figure is computed here. Hazard: the forward module vents 346 L, 17x the nose compartment; the
vent need stays 8.77 cm2 (about 9 cm2, R-ops-LE-10; set by the per-cell gas flow, not the string count);
`lam` proposes a latched relief flap of 12 cm2 (R-LAM-LE-9), so X-25 passes on paper, the flap site is
open (X-25b FAIL), the flap mass (about 8 g, ESTIMATED) is not booked and the panel is unchanged.

## selfcheck()
Rail energy balances; g scales as v^2/2L; the DA ceiling is monotone in dT; the day's
energy sums; at the 26E's mass `ops26e`'s adopted-launcher numbers are reproduced.
