# BRIEF — module `install` : the forward module, the SDR tray's cooling, the nose bus

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The 26E's `fischer26e_install.py` owns the pusher installation, ESC/motor cooling, the pack as
a structure and the propulsion bus. The pusher and the main pack are COMMON PARTS: check,
do not re-size. The forward module, the SDR tray and the nose bus are NEW.

## 1. Common parts, re-checked at the EW fit
* Motor mount and bulkhead at the 26E-LE's ultimate factors (`sd.N_ULT_POS`, crash cases) and
  the new cruise rpm (prop's if present, else `pd26e`'s); margins against the 26E's.
* ESC and motor cooling at the 26E-LE's climb (lower altitude, denser, 1.3 Vs at the station)
  and the +50 C ground case: call `install26e`'s `esc_case` / `motor_case` /
  `heatsink_point` at the new (h, dT, V). Hand `env` the pack self-heating at the climb current.
* The main 12S18P module and its keel (R-SD-PACK-1, R-SD-SHOE-1): the loads are
  `sd.P_CRASH_MAIN_PACK`, `sd.P_MAIN_PACK_LAUNCH`, `sd.P_MAIN_PACK_LAND_ULT` — compare with the
  26E's and state the margin change (it is slightly lighter: say so with numbers).

## 2. The forward module — 4 x 12S strings in the turret well (NEW)
* Build it: 48 cells (`pd.NOSE_MODULE`), holders, nickel/busbar at the string current, BMS
  sense, heater film interface (`env` sizes energy), potting, the tray it sits on
  (`sd.M_FWD_TRAY`, `sd.X_FWD_TRAY`, `sd.TRAY_ARM`). Publish its mass against layer 1's row
  'forward pack module' (which carries the main module's cell fraction, ASSUMED).
* Retention: `sd.P_TRAY_FWD` / `P_TRAY_DOWN` / `P_TRAY_SIDE` crash, `sd.P_TRAY_LAUNCH` every
  launch, `sd.P_FWD_TRAY_LAND_ULT`; the tray hangs from the keel bulkhead at
  `sd.X_KEEL_BULKHEAD` (R-SD-LE-5): size the hangers and the bulkhead doubler at the
  26E's allowables (`install26e`/`lam26e` constants, imported) and publish mass + margins.
  The fatigue path (R-SD-LE-6): launches to a stated life at the shoe-equivalent spectrum.
* Electrical: the forward strings join the main pack at the 12S bus — parallel strings on
  separate BMS sense, a stated interconnect gauge for the 4-string share of the climb
  current, its voltage drop and mass; the series/parallel safety (a string fuse).
  Does the 22P pack's R_pack (`pd.PACK`) match what you build?

## 3. The SDR tray's cooling (NEW) and the nose bus
* `pay`'s heat per mode (wave 1: carry `pd.P_CORE_W` plus the PA's dissipation from
  `pd.P_MAST_ELEC_W` at the PA efficiency, as layer 1's figures, and mark it) into a
  stated sink (plate-fin in the ram duct `pd.SDR_CORE_ITEMS` allocates 0.15 kg for) at
  +50 C on the ground static and at the station: junction/PA case temperature vs a stated
  limit; the EMCON-3 60 s dwell (`SURGE_DWELL_S`); the sink temperature handed to `pay`
  (`T_SINK_TRAY_C`). Mass against the 0.15 kg allocation.
* The nose bus: 12S from the pack to the tray converters (`pd.cluster_power` peak), and the
  28 V feeds to each pylon (length from the wing stations): gauge, drop, mass
  (`NOSE_BUS_GAUGE`); against `pd.M_HARNESS_DELTA`.

## 4. DELTA AGAINST THE 26E
Pack module count, pack mass, retention load set, bus mass, ESC junction at climb, motor
winding at climb, sink mass.

## Round 4 note
The adopted aircraft is the composed 3-string closure (owner ruling 2026-10-06): 12S21P, 36 forward
cells, 62.688 kg, `loft`'s 20 mm keel shift. `install` still runs at layer 1's 4 strings / 22P and
`pd.MTOW` 61.412 kg, 0.600 kg under the composed mass; it builds the forward module at 4 strings
(`mass` scales it to 3: 2.703 kg) and its tray sizing is conservative (tray hung 3.659 kg against
`sd`'s 4.271 kg).

## selfcheck()
Energy balances in the cooling; margins from the same allowables `sd26e`/`lam26e` use;
the tray loads equal `sd`'s; the 22P interconnect current sums from the strings; at the 26E's
own points `install26e`'s cases are reproduced.
