# BRIEF — module `env` : the cold corner at 1,000 m, the 22P pack's heater, the PA at +50 C, icing lower down

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Cold soak
* `env26e.pack_steady`, `pack_transient`, `mission_heater_wh` at the 26E-LE's corner:
  `pd.DT_COLD` (-40 C static at 1,500 m MSL — a larger ISA offset than the 26E's; say what
  that means for the ground soak `pd.DT_COLD_GROUND`), the 22P pack (`pd.PACK`, mass
  `pd.PACK_MASS`) with the FORWARD MODULE as a second, smaller lump in the nose (its own
  surface/volume, the round nose shell's conductance — `install`'s if present, else a stated
  insulation): heater power steady, pre-launch warm-up energy, in-flight energy over the
  3.92 h sortie, split main/forward. Publish the on-station time WITH heaters BY CALLING
  `pd.mission(hotel=...)` and compare with layer 1's upper-bound cold row
  (`pd.MISSION_COLD`). `T_CLUSTER_MIN_C` and the cluster heater (`pd.P_CLUSTER_HEATERS_W`,
  12 W ASSUMED) checked against the gimbal/DOM's stated class limit.
* No cryocooler, no Starlink box: those sections are gone — print the zeros as a delta.

## 2. Hot day
* `env26e.pod_air_hot`, `pack_mission_hot` at the EW fit: the pod air with the PA and
  converters dissipating (`pay`'s heat if present, else `pd.P_CORE_W` + the PA's share), the
  tray's sink ambient (`T_POD_HOT_C` for `install`/`pay`), the pack through the hot sortie.

## 3. Icing at the lower station
* 1,000 m AGL over Nordic terrain is IN cloud more often and warmer: `env26e.icing_rates`
  and `endurance_iced` at `pd.STATION_ALT`, `pd.V_CRUISE_DESIGN`; the mast pods and the
  DOM as collectors (cylinders at their diameters) — ice mass on the pylons as a pylon
  load delta for `sd`'s margin; the R-ENV-7 clear-air rule restated at this station.
  Pitot heat at the new TAS.

## 4. Corners
A table of on-station hours at every corner WITH the environmental loads, against layer
1's clear-air rows (`pd.MISSION_*`).

## 5. DELTA AGAINST THE 26E
Heater energy, warm-up energy, hot-pod temperature, icing rate, corner hours.

## Round 4 note
The adopted aircraft is the composed 3-string closure (owner ruling 2026-10-06): 12S21P, 36 forward
cells, 62.688 kg, `loft`'s 20 mm keel shift. `env` still runs at layer 1's 4 strings / 22P and
`pd.MTOW` 61.412 kg, 0.600 kg under the composed mass: its heater energy and corner hours are for the
22P pack, not the adopted 21P.

## selfcheck()
Heater energy zero at +5 C and monotone in cold; energy conserved; icing mass grows with
exposure; every corner <= layer 1's clear-air figure; at the 26E's corner your calls
reproduce `env26e`'s published heater energy.
