<a id="fischer26ele-env"></a>
<!-- page: /chapters/fischer26ele-environment.html | slug: fischer26ele-environment -->

```yaml
id: "F.LE-ENV"
title: Fischer 26E-LE — Environment (cold soak of the 22P pack, the SDR tray bay, the hot day, icing at 1,000 m AGL)
cluster: FISCHER26
source: /chapters/fischer26ele-environment.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-ENV"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Environment (cold soak of the 22P pack, the SDR tray bay, the hot day, icing at 1,000 m AGL)

*Source page:* `/chapters/fischer26ele-environment.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-ENV

*Summary:* The 26E's environment analysis re-run at the 26E-LE's lower station: the same -40 C static rule at 1,500 m MSL, the 22P pack as two thermal lumps (the 26E's main module and a forward module in the nose bay), the mast-gimbal pods, the DOM and the SDR tray bay in the cold, the +50 C ground and hot-sortie cases, and icing with the pods and the DOM as collectors. Every physics function is the 26E's (`fischer26e_env.py`), called at the 26E-LE's numbers. Computed by `fischer26ele_env.py`; this page is generated from it. Radiating performance is the integrator's and is not computed (D7).

> **KEY TAKEAWAY:** At the -40 C corner the environment costs the 22P pack **98.2 Wh** of heater energy per sortie (the 26E: 14.5 Wh) and **44.1 W** of hotel on station (the 26E: 43.8 W); the on-station time with it is **4.12 h** against layer 1's cold row of 4.26 h, so **layer 1's cold row is not an upper bound**. Launch from the -40 C soak needs **476 W** on the umbilical (the 26E: 391 W). The cluster heaters pd carries (12 W) cover the design mode but not the silent modes: the worst mode needs 81.3 W and the lowest temperature the cluster sees is **T_CLUSTER_MIN_C = -46.5 C**. On the hot day the nose bay air is **T_POD_HOT_C = 59.7 C** on the rail with the core off and 98.2 C in flight with the PAs bounded into the tray, and the forward pack module peaks at 88 C against the cell's 60 C: **the forward module fails the hot sortie unless the PAs stay out of the nose bay air** (R-ENV-LE-5, -6). Icing is the shortest corner: **2.70 h** (500 m field, -10 C at 1,500 m, in cloud (icing)), 1.66 kg of ice after 20 min, and the pylon fuse floor set in layer 2 is below the iced flight ultimate (R-ENV-LE-8). TRL 2: nothing here has been tested.

### 1. Cold soak: the 22P pack as two lumps

Heater power and energy over the sortie at the adopted corner (-40 C static at the station), by lump:

| Lump | Film on station, W | E climb, Wh | E station, Wh | E descent, Wh | E total, Wh |
|---|---:|---:|---:|---:|---:|
| main module 12S18P | 20.41 | 0.0 | 85.5 | 1.9 | 87.4 |
| forward module 12S4P | 2.50 | 0.0 | 10.5 | 0.3 | 10.8 |
| **22P pack total** | 22.91 | 0.0 | 96.0 | 2.2 | **98.2** |
| the 26E pack (live) | 5.70 | 0.0 | 9.5 | 5.0 | 14.5 |

Environmental hotel on station, design mode:

| Item | W on the bus |
|---|---:|
| pack film, main module 12S18P | 20.41 |
| pack film, forward module 12S4P | 2.50 |
| cold I^2 R rise of the 22P pack | 5.10 |
| SDR tray heater (bay held above the class floor) | 0.00 |
| mast-gimbal pod heaters (2) | 0.00 |
| DOM heater | 2.00 |
| mast-gimbal bearing drag (low-T grease, 2) | 1.80 |
| pitot heat (running wet; dry in cloud) | 12.30 |
| **total, design mode** | **44.11** |

On-station time, by calling `pd.mission(hotel=...)`:

| Case | Hotel, W | Pack, W | On station, h |
|---|---:|---:|---:|
| layer 1, clear air, no environmental load | 124.5 | 961 | 4.32 |
| layer 1 cold row (pd.MISSION_COLD), 12 W heaters only | 136.5 | 973 | 4.26 |
| with the environment, design mode | 168.6 | 1005 | 4.12 |
| with the environment, EMCON-0 silent | 127.8 | 965 | 4.30 |
| with the environment, mountain corner | 182.8 | 1063 | 3.89 |

### 2. The cluster in the cold

Coldest ambient -46.5 C; class floor -32 C; heater ratings 5 W per pod and 2 W DOM (CITED F.7A).

| Mode | Pod free, C | Pod heated, C | DOM free, C | DOM heated, C | Cluster heater need, W |
|---|---:|---:|---:|---:|---:|
| EMCON-0 SILENT | -32.1 | -27.3 | -44.3 | -43.4 | 81.3 |
| EMCON-1 MINIMAL | -32.1 | -27.3 | -44.3 | -43.4 | 81.3 |
| EMCON-2 NORMAL | -22.7 | -20.0 | -44.3 | -43.4 | 61.4 |
| EMCON-2 ALL-SIX | -22.7 | -20.0 | -44.3 | -43.4 | 61.4 |
| EMCON-3 SURGE | -22.7 | -20.0 | -44.3 | -43.4 | 61.4 |

### 3. The hot day

| Lump | End of climb, C | Peak, C | End of sortie, C | Bay air, C |
|---|---:|---:|---:|---:|
| main module 12S18P | 47.6 | 51.7 | 51.7 | 46.5 |
| forward module 12S4P | 50.2 | 88.0 | 88.0 | 98.2 |

### 4. Icing at the lower station

Ice catch by collector (FAR 25 App. C continuous maximum, CITED in the parent):

| Collector | g/h |
|---|---:|
| wing leading edge | 2128 |
| h-tail leading edge | 364 |
| fins (2) leading edges | 334 |
| tail booms (2) | 1652 |
| masts (6) | 426 |
| mast gimbal pods (2) | 54 |
| pod nose | 0 |
| dome mast | 22 |
| **total** | **4981** |

Pylon load delta handed to `sd`: 80 g per pylon and 7 g on the DOM after 20 min; the flight vertical ultimate on a pylon goes from 40.1 N to 45.4 N (the fuse band floor is 40.1 N); see the listing for the slew-torque delta.

### 5. The corners

| Corner | T, C | Environmental load, W | Layer 1 / clear air, h | With environment, h | Note |
|---|---:|---:|---:|---:|---|
| design, 500 m field, ISA | 5 | 0.0 | 3.92 | 3.92 |  |
| sea-level field, ISA | 8 | 0.0 | 4.01 | 4.01 |  |
| 1,500 m mountain field, ISA | -1 | 11.0 | 3.75 | 3.71 |  |
| 500 m field, ISA+35 (Sahel) | 40 | 0.0 | 3.68 | 3.68 |  |
| 1,500 m field, ISA+35 (hot and high) | 34 | 0.0 | 3.51 | 3.51 |  |
| 500 m field, -40 C at 1,500 m (arctic, adopted corner) | -40 | 44.1 | 4.32 | 4.12 |  |
| arctic corner, EMCON-0 silent (listening only) | -40 | 53.6 | 4.57 | 4.30 |  |
| 1,500 m field, ISA-45.2 (arctic mountain) | -46 | 58.3 | 4.13 | 3.89 |  |
| 500 m field, -10 C at 1,500 m, in cloud (icing) | -10 | 18.0 | 4.04 | 2.70 | iced 2.70 h |
| SENSITIVITY rev-2 ISA-55: 500 m field | -50 | 69.4 | 4.42 | 4.10 |  |

### 6. DELTA AGAINST THE 26E

| Quantity | 26E | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| cold corner ISA offset, K | -30.95 | -45.25 | -14.30 | the same -40 C rule at the lower station |
| station static T at the arctic mountain corner, C | -46.50 | -46.50 | +0.00 | same air mass, lower station |
| pack heater film on station, W (all lumps) | 5.70 | 22.91 | +17.21 | 22P: main + forward lump |
|   of which the forward module, W | 0.00 | 2.50 | +2.50 | NEW lump in the nose bay |
| cold I^2 R rise charged to the bus, W | 10.68 | 5.10 | -5.58 | more strings, less R |
| turret hold heater on station, W | 8.89 | 0.00 | -8.89 | turret gone |
| cryocooler input over table, W | 0.00 | 0.00 | +0.00 | cryocooler gone |
| gimbal bearing drag (low-T grease), W | 6.88 | 1.80 | -5.08 | mast gimbals, not the turret |
| cluster + tray heaters on station, W | 0.00 | 2.00 | +2.00 | NEW: pods, DOM, SDR tray |
| environmental hotel at the arctic corner, W | 43.79 | 44.11 | +0.32 | sum of the items |
| heater energy, climb + station + descent, Wh (pack) | 14.53 | 98.16 | +83.64 | 22P, two lumps |
| warm-up film power, 30 min from the soak, W | 381.89 | 467.52 | +85.63 | forward module adds its own film |
| warm-up energy from ground power, Wh | 190.94 | 233.76 | +42.82 | forward module adds |
| ground power on the umbilical, W | 391.13 | 476.33 | +85.21 | pack + tray + pods + DOM pre-heat |
| on station, arctic, layer 1 clear air, h | 1.71 | 4.32 | +2.61 | pd.mission at the corner |
| on station, arctic, with the environment, h | 1.62 | 4.12 | +2.50 | pd.mission(hotel=...) |
| on station, arctic mountain, with environment, h | 1.50 | 3.89 | +2.40 |  |
| hot static bay air, +50 C sun, C | 67.08 | 59.74 | -7.34 | nose bay (tray), core off |
| pack peak temperature, hot sortie, C | 56.22 | 87.98 | +31.76 | 22P, two lumps |
| ice catch, all collectors, g/h | 6,547.78 | 4,980.62 | -1,567.16 | lower, denser, no turret |
| rime growth on the wing LE, mm/min | 0.46 | 0.37 | -0.09 | lower station, TAS |
| exit time to 1% chord of ice, min | 14.82 | 18.58 | +3.76 | R-ENV-7 restated |
| on station iced, h | 1.03 | 2.70 | +1.67 | 20 min in the continuous maximum |
| pitot dry-probe power, W | 14.00 | 13.16 | -0.85 | the new TAS and density |
| heater row, kg | 0.13 | 0.11 | -0.03 | turret and Starlink items gone |
| shortest envelope corner, h | 1.02 | 2.70 | +1.68 | 500 m field, -10 C at 1, |

### 7. Requirements

| ID | Requirement |
|---|---|
| **R-ENV-LE-1** | GROUND POWER. Launch from the -40 C soak (pd.DT_COLD_GROUND, unchanged from the 26E: the soak is defined at the field, not the station) requires an umbilical: 382 W main film + 86 W forward film for 30 min (234 Wh), plus 4.9 W holding the SDR tray bay at -35 C and 4.0 W holding the pods and DOM at -32 C, all before power-on: 476 W on the umbilical. The baseline cell shall not be discharged below +5 C on either module. |
| **R-ENV-LE-2** | COLD CHAMBER, TWO LUMPS. Aircraft soaked 12 h at -40 C: both modules to +5 C (coldest NTC each) within 36 min at <= 420 W (main) and <= 94 W (forward); then a fan giving h >= 43 W/m^2 K on the pod at -40 C, the films hold +5 +/- 2 C at <= 26 W (main) and <= 3 W (forward) mean (model + 25%). Capacity at 0.2 C at +5 C >= 90% of +25 C, both modules. |
| **R-ENV-LE-3** | CLUSTER COLD. After 30 min at -46 C in a 17 m/s stream each mast-gimbal pod holds >= -32 C (class floor) with the heater <= 5 W (model worst mode 81.3 W for the cluster) and the DOM >= -32 C with <= 2 W; bearing torque of the adopted grease at the pod temperature <= 3.3 x the +20 C value. |
| **R-ENV-LE-4** | SDR TRAY COLD AND HOT. The core's ram-air duct is DAMPERED SHUT below -30 C ambient (its 12 W warms the bay); a tray film of <= 0 W (model + 25%) holds the bay at -35 C at the coldest corner. The core is NOT powered on the ground in the sun: bay air 81 C with the core on against the 85 C case limit, 60 C off; power-on at launch (weight-on-shoe release), shade before it. |
| **R-ENV-LE-5** | TRAY SINK AMBIENT (to `install`/`pay`): bay air 60 C static at +50 C (core off), 98 C in flight at ISA+35 with the PAs bounded into the tray, 208 C at EMCON-3 mean heat; the sink shall keep the case under 85 C: EMCON-2 flight (39 W): NO case-to-bay-air path can hold it (bay air already over the limit by 13 K): the case must be sunk outside the bay air; EMCON-3 mean (117 W): NO case-to-bay-air path can hold it (bay air already over the limit by 123 K): the case must be sunk outside the bay air. measured in a 50 C chamber. |
| **R-ENV-LE-6** | HOT SORTIE. BMS launch gate <= +45 C on either module's NTC; the aircraft shaded before launch; both modules end a hot sortie <= 93 C (model 88 C + 5) against the cell's 60 C, measured on the first hot-day flight. |
| **R-ENV-LE-7** | R-ENV-7 RESTATED AT 1,500 m MSL. No flight in visible moisture at 0 to -20 C static; at this station that is ISA-5.2 to ISA-25.2 K (the 26E's: ISA+9.0 to -11.0); an inadvertent entry is left within 19 min (1% chord), the autopilot holds 1.3 x the iced stall speed (19.7 m/s TAS at full penalty), and the sortie is planned on 2.70 h. ICING TUNNEL: wing section at LWC 0.5 g/m^3, MVD 20 um, -10 C, 17 m/s, 20 min: accretion <= 138 g/m of span, C_Lmax loss <= 30%. |
| **R-ENV-LE-8** | PYLON ICE LOAD (to `sd`, `lam`): 80 g of ice per pylon after 20 min (9 g on the pod, 71 g on the three masts) raises the flight ultimate from 40.1 to 45.4 N (+5.3 N): the fuse pin shall not release below 45.4 N (sd's band floor 40.1 N is below it); the iced slew torque is 0.267 Nm (+0.0405) against 0.227. |
| **R-ENV-LE-9** | PITOT heat 13 W dry-probe capability at 17.4 m/s TAS, proven in the icing tunnel with the section of R-ENV-LE-7; heat on whenever static air is below +5 C. |

### 8. Parent-API findings

| # | Where | What it binds | What was done |
|---|---|---|---|
| 1 | fischer26e_env.pack_steady / pack_transient / pod_network / ua_insulation | A_PACK_SURF, C_PACK_J_K and A_POD_WET as module globals: one pack lump in one pod air node | the main module (the 26E's, unchanged) calls the parent directly; the forward module and the nose bay use lump_steady / lump_transient / shell_air, the same arithmetic with the surface and shell as arguments (asserted equal to the parent at the 26E's inputs) |
| 2 | fischer26e_env.mission_heater_wh | MTOW (the 26E's), pd.H_AGL_DESIGN (in the climb and in cruise_ambient), pd.climb_energy_dT / endurance_at / cruise_point / glide on the 26E's polar and 3,700 m density, HOTEL_W, one pack lump | mission_heater(ctx, ...) is the same sequence with the aircraft and its lumps as arguments; at the 26E's context it reproduces the parent's E_total and t_station (asserted) |
| 3 | fischer26e_env.env_extras / corner_table / gimbal_case / cryo_steady | the 26E's turret, cryocooler and Starlink items, MTOW, pd.H_AGL_DESIGN, pd.endurance_at on the 26E's polar | env_extras_le: the pack lumps, the SDR tray, the mast-gimbal pods and the DOM, the pitot at the new TAS; the cryocooler, turret and Starlink items do not exist on the 26E-LE and are zeros in the delta; hours by pd.mission |
| 4 | fischer26e_env.pack_mission_hot / skin_solar / pod_air_hot | MTOW, P_SELF_CLIMB_25C_W / P_SELF_CRUISE_25C_W of the single lump, pd.endurance_at, the pod's A_POD_WET, D_POD_EQ x L_POD projected area | pack_mission_hot(ctx, hot_air) per lump; the main bay calls the parent's pod_air_hot with the 26E's internal load, the nose bay uses shell_hot (same equations, the cone shell); identity asserted at the 26E's context |
| 5 | fischer26e_env.icing_rates / iced_cruise / iced_polar / power_iced / endurance_iced / anti_ice_power | ICING_BODIES (turret, Starlink), MTOW, pd.drag_polar (the 26E's turret polar), E_STATION_AVAIL_WH (ISA, the 26E's), pd.CRUISE_ALT in the defaults | icing_rates is called with h_alt and V of the 26E-LE and its rows filtered to the 26E-LE's collectors; power_iced_le / iced_cruise_le / endurance_iced_le / anti_ice_power_le re-use the parent's penalty constants on the 26E-LE's polar and the energy of pd.mission at the icing day |

### 9. Full listing

Produced by `fischer26ele_env.py`:

```text
================================================================================================
FISCHER 26E-LE — LAYER 3 `env`: THE COLD CORNER, THE 22P PACK, THE SDR TRAY, ICING AT 1,000 m AGL
================================================================================================

1. THE COLD CORNER — ambient states (pd.DT_COLD, pd.DT_COLD_GROUND; the 26E's live beside)
                                                             26E    26E-LE
  station altitude, m MSL                                   3700      1500
  cold corner ISA offset (-40 C static at station), K     -30.95    -45.25
  station static temperature at the corner, C              -40.0     -40.0
  field temperature under the flight corner, C             -19.2     -33.5
  ground soak (pd.DT_COLD_GROUND), C                       -40.0     -40.0
  mountain station, same air mass, C                       -46.5     -46.5
  The corner is the same rule at a lower station: the ISA offset that puts -40 C at 1,500 m is
  -45.25 K against the 26E's -30.95, because the standard day is +14.3 K warmer down here. The
  ground soak does not move: it is defined at the field (pd.DT_COLD_GROUND -51.75 K, -40 C), the
  field under the flight corner is -33.5 C, so the aircraft launches from a soak 6.5 K colder
  than the day it flies in. The mountain station (2,500 m MSL) in the same air is -46.5 C: the
  lowest temperature the cluster and the SDR bay ever see is -46.5 C (mountain station, same air
  mass) — exported as T_CLUSTER_MIN_C.

================================================================================================
2. THE PACK AS TWO LUMPS — the 26E's main module and a forward module in the nose bay
================================================================================================
                                       main 12S18P     fwd 12S4P   basis
  strings / current share            18/22 = 0.818  4/22 = 0.182   equal strings
  block L x W x H, mm                  316x181x153     271x90x76   volume_closure pitch, one layer
  faces, m^2                                 0.266         0.104   six faces
  heat capacity, kJ/K                        14.67          3.26   parent's, by cell count
  R at +25 C, mOhm                           15.74         70.82   cells + parent's interconnect ratio
  foam, mm                                       5             5   env26e.INS_T_ADOPTED, both (pd: same build)
  UA to the bay air, W/K                     0.777         0.304   foam + enclosure film
  time constant, h                             5.2           3.0   C / UA
  bay shell: area m^2, L m             1.841, 2.76   0.164, 0.39   pod (parent) / nose cone
  heat into the bay air, W (design)             25          16.4   Jetson+FC+BMS / core+converters
  The main module is the 26E's, unchanged; the forward module sits ahead of the keel's forward
  bulkhead (x 0.371 m, sd's finding) behind a round nose shell of 0.164 m^2 (a cone of the pod's
  own diameter over the bay: a blunt ogive has more area). The SDR core's 12 W and the converter
  loss warm that bay air — with the ram-air duct dampered shut (R-ENV-LE-4). Self-heating is the
  parent's I^2 R at x1.8 at +5 C on each lump's current share: more strings in parallel, less
  I^2 R in the pack (0.818 of the 18P figure), so the main module warms itself less than on the
  26E.

  3. HEATER POWER ON STATION AND THE ENERGY OVER THE SORTIE — adopted corner, design field
  lump                       bay air C  film W  E climb E station E descent E total Wh
  main module 12S18P             -33.4    20.4      0.0      85.5       1.9       87.4
  forward module 12S4P           -10.1     2.5      0.0      10.5       0.3       10.8
  TOTAL 22P pack                          22.9      0.0      96.0       2.2       98.2
  the 26E (live)                           5.7      0.0       9.5       5.0       14.5
  mountain station (LE)                   27.7      0.0     110.8       2.6      113.4
  Climb heater energy is 0.0 Wh: the climb current's I^2 R exceeds the loss through the foam,
  the packs warm in the climb. On station the cold I^2 R rise of the 22P pack (1.8x, ASSUMED by
  the parent) costs the bus 5.1 W more (26E 10.7 W). The forward module's film carries 11% of
  the pack heater on 18% of the current: it has the larger surface-to-capacity ratio and the
  colder shell.

  4. THE WARM-UP FROM THE GROUND SOAK (pd.DT_COLD_GROUND), static at the field, on the umbilical
                                          main   forward       sum
  film power for +5 C in the window, W       382        86       468
  window, min (the parent's decision)        30        30
  energy from ground power, Wh             191        43       234
  film density, W/cm^2 (limit 0.5)       0.143     0.082
  peak rate, K/min (ceiling 2.0)          1.56      1.58
  SDR tray bay pre-heat to -35 C, W                  4.9
  pods (2) + DOM pre-heat to -32 C, W                 4.0
  GROUND POWER on the umbilical, W (26E: 391)                           476
  Film density inside the polyimide rating and rate inside the ceiling on both lumps. Ground
  power is a launch PREREQUISITE: the baseline cell is rated to discharge at -20 C and the soak
  is -40 C; the SDR core, taken at the -40 C class floor, would be powered on with no margin
  from the same soak — hence the 5 K held above it.

================================================================================================
5. THE CLUSTER AND THE SDR TRAY IN THE COLD — bodies in the stream (no cryocooler, no turret, no Starlink box)
================================================================================================
  mast-gimbal pod: 70 mm sphere (0.0154 m^2), receive chains 15 W each (pd26e's 30 W suite, split evenly, ASSUMED); DOM: 120 x 80 mm (0.0415 m^2), 5 W standby.
  at the coldest ambient of the envelope: -46.5 C, 17.2 m/s TAS, rho 1.148; F.7A heaters 5 W per pod and 2 W DOM below -20 C; class floor -32 C
  mode                pod W pod free C  need W pod with C DOM free C  need W cluster need W
  EMCON-0 SILENT       15.0      -32.1   12.86      -27.3      -44.3   55.55          81.27
  EMCON-1 MINIMAL      15.0      -32.1   12.86      -27.3      -44.3   55.55          81.27
  EMCON-2 NORMAL       24.9      -22.7    2.94      -20.0      -44.3   55.55          61.44
  EMCON-2 ALL-SIX      24.9      -22.7    2.94      -20.0      -44.3   55.55          61.44
  EMCON-3 SURGE        24.9      -22.7    2.94      -20.0      -44.3   55.55          61.44
  Worst mode for the heaters: EMCON-0 SILENT, 81.3 W against the 12 W pd carries
  (pd.P_CLUSTER_HEATERS_W): heater ratings DO NOT hold. Free (unheated) the coldest pod sits at
  -32.1 C and the DOM at -44.3 C: the class floor -32 C is NOT held unheated and NOT held even
  with the heaters (-27.3 / -43.4 C). At the design mode (EMCON-2 NORMAL) the servos warm the
  pods and the heaters draw 2.0 W; the bearing drag of the adopted grease is 1.80 W.

  THE SDR TRAY BAY at the corners (forward module held at +5 C, core heat credited, duct shut):
  case                                          amb C bay air C unheated C  tray W fwd film W
  adopted corner, EMCON-2                       -40.0     -10.1      -10.1     0.0        2.5
  adopted corner, EMCON-0 silent                -40.0     -14.4      -14.4     0.0        3.8
  arctic mountain, EMCON-2                      -46.5     -14.4      -14.4     0.0        3.6
  arctic mountain, EMCON-0 silent               -46.5     -18.7      -18.7     0.0        4.9
  The tray floor is the -40 C-class rating plus 5 K (-35 C): the SDR core and converters are not
  selected, the class is ASSUMED. Where the bay falls under it the tray carries a film (a delta
  part, 24 g).

  ENVIRONMENTAL HOTEL ON STATION at the adopted corner, by item (W on the bus):
    pack film, main module 12S18P                         20.41
    pack film, forward module 12S4P                        2.50
    cold I^2 R rise of the 22P pack                        5.10
    SDR tray heater (bay held above the class floor)       0.00
    mast-gimbal pod heaters (2)                            0.00
    DOM heater                                             2.00
    mast-gimbal bearing drag (low-T grease, 2)             1.80
    pitot heat (running wet; dry in cloud)                12.30
    TOTAL, design mode (EMCON-2 NORMAL)                   44.11   (26E: 43.8 W; mountain 58.3 W; silent 53.6 W)
    removed with the payload: cryocooler over table, turret hold heater, turret grease   0.00   (26E: 8.9 W + 6.9 W)

  THE ON-STATION TIME WITH THE ENVIRONMENT (fischer26ele_pd.mission(hotel=...)):
  case                                                   hotel W    P W      h
  layer 1, clear air, no environmental load (the corner,   124.5    961   4.32
  layer 1's cold row: +12 W heaters only (pd.MISSION_COL   136.5    973   4.26
  WITH the environment, design mode (this file)            168.6   1005   4.12
  WITH the environment, EMCON-0 silent                     127.8    965   4.30
  WITH the environment, mountain corner                    182.8   1063   3.89
  The environment costs 0.20 h of layer 1's clear-air 4.32 h at the corner. Layer 1's cold row
  (4.26 h) charges 12 W of heaters and no pack film: here the environment is 44.1 W, so that row
  is NOT an upper bound on the corner (-0.14 h).

================================================================================================
6. THE HOT DAY — +50 C, the nose bay, the tray's sink ambient, the pack (core and converters as heat)
================================================================================================
  solar 1000 W/m^2, absorptivity 0.35 (the parent's, ASSUMED); PAs have no supply on the ground (EMCON-0 hard line).
  case                                                       bay air C
  static on the rail, +50 C, nose bay, SDR core ON (12 W)        +81.1
  static on the rail, +50 C, nose bay, core OFF until launch     +59.7
  static on the rail, main bay (parent's pod_air_hot, 26E lo     +67.1
  flight, ISA+35 at the station (+40 C), nose, EMCON-2, PAs      +98.2
  flight, same, EMCON-3 mean heat                               +208.2
  flight, same, main bay                                         +46.5
  Heat into the tray: 12 W core idle; 39 W at EMCON-2 with every transmit watt bounded into the
  PAs (no radiated power credited, D7); 117 W at EMCON-3 mean duty. The bay is a 0.16 m^2 shell
  against the pod's 1.84 m^2 and takes the heat in concentrated form. With the core on in the
  sun the bay air is 81 C: inside the 85 C case limit even before any die-to-case rise — the
  core is not powered on the ground in the sun (R-ENV-LE-4). T_POD_HOT_C = 59.7 C,
  T_POD_HOT_FLIGHT_C = 98.2 C exported for `install`/`pay`.
  the sink's task (install owns it, case limit 85 C ASSUMED class): EMCON-2 flight (39 W): NO case-to-bay-air path can hold it (bay air already over the limit by 13 K): the case must be sunk outside the bay air; EMCON-3 mean (117 W): NO case-to-bay-air path can hold it (bay air already over the limit by 123 K): the case must be sunk outside the bay air.

  THE PACK THROUGH THE HOT SORTIE (from the BMS launch gate; climb at the climb self-heat, station at cruise):
  lump                       end climb C   peak C   end C bay air C  limit
  main module 12S18P               +47.6    +51.7   +51.7     +46.5  60 C -> MET
  forward module 12S4P             +50.2    +88.0   +88.0     +98.2  60 C -> FAILED
  the 26E pack (live)              +56.2    +56.2   +54.6     +32.7
  Soaking in the sun from +25 C the main module reaches the 45 C gate in 3.4 h (tau 5.2 h) and
  the forward module 2.6 h (tau 3.0 h, bay air 60 C core off). The forward module is the faster
  to follow the bay: shade before launch and the BMS gate on both NTCs (R-ENV-LE-6).

================================================================================================
7. ICING AT 1,000 m AGL — 1,500 m MSL, -10 C, FAR 25 App. C continuous maximum
================================================================================================
  envelope: LWC 0.5 g/m^3, MVD 20 um (CITED, env26e); the day is ISA-15.2 K at the station; cruise 17.40 m/s TAS, rho 1.119
  collector                      D mm    L m     E  catch g/h   26E g/h
  wing leading edge              20.6   6.67  0.50       2128      2667
  h-tail leading edge            10.9   1.63  0.65        364       450
  fins (2) leading edges         12.7   1.36  0.62        334       419
  tail booms (2)                 50.0   4.11  0.26       1652      2218
  masts (6)                      12.0   1.80  0.63        426       532
  mast gimbal pods (2)           70.0   0.14  0.18         54        75
  pod nose                      265.4   0.27  0.00          0        16
  dome mast                     120.0   0.08  0.07         22        34
  TOTAL 26E-LE collectors                                4981 g/h  (intermittent max 21915; 26E 6548)
  No turret and no Starlink fairing on the 26E-LE: the catch is the airframe's, the six masts,
  the two pods and the DOM. Rime on the wing LE grows 0.37 mm/min (26E 0.46); 1% chord (6.9 mm)
  in 18.6 min. After 20 min: 1.66 kg of ice (2.7% of MTOW), 7.4 mm on the LE, penalty fraction
  1.00.
  iced: C_Lmax 1.080 (clean 1.350), Vs 15.16 m/s (clean 13.38) at 63.07 kg; the clean cruise 17.40 m/s is 1.15 Vs_iced (the 1.3 margin is gone);
     1.3 Vs_iced = 19.71 m/s TAS (18.84 EAS, V_Cmax 21.62); power 1536 W vs clean 1044 W (+47%); on station 2.70 h iced vs 3.97 h clean (hotel 142.5 W)
     at the heavy edge of the penalty band the clean speed has 1.07 Vs_iced

  PYLONS AND DOM AS COLLECTORS (the load delta handed to `sd`):
    per pylon after 20 min: pod 9 g + three masts 71 g = 80 g (13.3% of the 0.60 kg pod); DOM 7 g
    flight vertical ultimate 40.1 N dry -> 45.4 N iced (+5.3 N); sd's fuse band 40.1-80.2 N: iced ultimate is 1.133 x the band floor, +13.3% of the band's width
    slew torque 0.227 Nm dry -> 0.267 Nm with ice on the masts (+0.0405; I_slew 9.46 -> 11.15 g m^2)
    The pylon's fuse floor (R-SD-LE-3) was set at 1.0 x the DRY flight ultimate; with ice the
    flight ultimate is above it by 5.3 N, so a pin set at the floor would let go in an iced
    gust: R-ENV-LE-8 raises the floor to the iced figure. The slew torque change is 17.8% of its
    value.

  CAN IT CARRY ANTI-ICE? Running-wet wing + tail LE wrap: 917 W = 87% of the 1057 W cruise; evaporative 2879 W = 2.7x. NO.
  PITOT at the new TAS (17.4 m/s, rho 1.119): collection 0.78, running-wet 7.1 W, dry probe 13.2 W (26E 14.0 W).
  R-ENV-7 AT THIS STATION: the band is 0 to -20 C static, unchanged; in ISA offset it is -5.2 to -25.2 K (26E +9.0 to -11.0).
    The station is +5.2 C on a standard day (the 26E's -9.1): it is above freezing until the day
    is 5.2 K colder than ISA, and below the band's floor beyond 25.2 K. A lower station is in
    cloud more often over Nordic terrain (the parent's 30% in-cloud share is its 3.7 km reading;
    no climatology for 1,000 m AGL is cited and the rule does not depend on it). Any on-station
    figure of this package is IN CLEAR AIR; the iced sortie is planned on 2.70 h.

================================================================================================
8. THE CORNERS — on-station hours WITH the environmental loads, against layer 1's clear-air figure
================================================================================================
  corner                                                           T C  env W  L1 h  env h
  design, 500 m field, ISA                                          +5    0.0  3.92   3.92
  sea-level field, ISA                                              +8    0.0  4.01   4.01
  1,500 m mountain field, ISA                                       -1   11.0  3.75   3.71
  500 m field, ISA+35 (Sahel)                                      +40    0.0  3.68   3.68
  1,500 m field, ISA+35 (hot and high)                             +34    0.0  3.51   3.51
  500 m field, -40 C at 1,500 m (arctic, adopted corner)           -40   44.1  4.32   4.12
  arctic corner, EMCON-0 silent (listening only)                   -40   53.6  4.57   4.30
  1,500 m field, ISA-45.2 (arctic mountain)                        -46   58.3  4.13   3.89
  500 m field, -10 C at 1,500 m, in cloud (icing)                  -10   18.0  4.04   2.70  iced 2.70 h
  SENSITIVITY rev-2 ISA-55: 500 m field                            -50   69.4  4.42   4.10  (sensitivity)
  the environmental load by item at the cold and icing corners (W):
    500 m field, -40 C at 1,500 m  pack film, main modu 20.4; pack film, forward m 2.5; cold I^2 R rise of t 5.1; DOM heater 2.0; mast-gimbal bearing  1.8; pitot heat 12.3;
    arctic corner, EMCON-0 silent  pack film, main modu 20.4; pack film, forward m 3.8; cold I^2 R rise of t 5.1; mast-gimbal pod heat 10.0; DOM heater 2.0; pitot heat 12.3;
    1,500 m field, ISA-45.2 (arcti pack film, main modu 24.1; pack film, forward m 3.6; cold I^2 R rise of t 5.6; mast-gimbal pod heat 5.9; DOM heater 2.0; mast-gimbal bearing  3.8; pitot heat 13.3;
    500 m field, -10 C at 1,500 m, cold I^2 R rise of t 5.8; pitot heat 12.2;
  The shortest envelope case is '500 m field, -10 C at 1,500 m, in cloud (icing)' at 2.70 h
  against the design station's 3.92 h: the fleet rotation at that figure is 5 airframes (design
  5). Layer 1's published rows read back: design 3.92 h, mountain 3.75 h, hot and high 3.51 h,
  cold (upper bound, heaters only) 4.26 h. The hot corners carry no environmental hotel: the hot
  day is a density-altitude case (layer 1's) and a ground-handling case (section 6), not a
  hotel-load case.

================================================================================================
9. DELTA AGAINST THE 26E — 26E read live from fischer26e_env / _pd, 26E-LE, cause
================================================================================================
  quantity                                             26E (frozen)     26E-LE     delta   cause
  cold corner ISA offset, K                                  -30.95     -45.25    -14.30   the same -40 C rule at the
  station static T at the arctic mountain corner, C          -46.50     -46.50     +0.00   same air mass, lower stati
  pack heater film on station, W (all lumps)                   5.70      22.91    +17.21   22P: main + forward lump
    of which the forward module, W                             0.00       2.50     +2.50   NEW lump in the nose bay
  cold I^2 R rise charged to the bus, W                       10.68       5.10     -5.58   more strings, less R
  turret hold heater on station, W                             8.89       0.00     -8.89   turret gone
  cryocooler input over table, W                               0.00       0.00     +0.00   cryocooler gone
  gimbal bearing drag (low-T grease), W                        6.88       1.80     -5.08   mast gimbals, not the turr
  cluster + tray heaters on station, W                         0.00       2.00     +2.00   NEW: pods, DOM, SDR tray
  environmental hotel at the arctic corner, W                 43.79      44.11     +0.32   sum of the items
  heater energy, climb + station + descent, Wh (pack)         14.53      98.16    +83.64   22P, two lumps
  warm-up film power, 30 min from the soak, W                381.89     467.52    +85.63   forward module adds its ow
  warm-up energy from ground power, Wh                       190.94     233.76    +42.82   forward module adds
  ground power on the umbilical, W                           391.13     476.33    +85.21   pack + tray + pods + DOM p
  on station, arctic, layer 1 clear air, h                     1.71       4.32     +2.61   pd.mission at the corner
  on station, arctic, with the environment, h                  1.62       4.12     +2.50   pd.mission(hotel=...)
  on station, arctic mountain, with environment, h             1.50       3.89     +2.40   
  hot static bay air, +50 C sun, C                            67.08      59.74     -7.34   nose bay (tray), core off
  pack peak temperature, hot sortie, C                        56.22      87.98    +31.76   22P, two lumps
  ice catch, all collectors, g/h                            6547.78    4980.62  -1567.16   lower, denser, no turret
  rime growth on the wing LE, mm/min                           0.46       0.37     -0.09   lower station, TAS
  exit time to 1% chord of ice, min                           14.82      18.58     +3.76   R-ENV-7 restated
  on station iced, h                                           1.03       2.70     +1.67   20 min in the continuous m
  pitot dry-probe power, W                                    14.00      13.16     -0.85   the new TAS and density
  heater row, kg                                               0.13       0.11     -0.03   turret and Starlink items 
  shortest envelope corner, h                                  1.02       2.70     +1.68   500 m field, -10 C at 1,

  MASS: the heater row of pd.MASS_ITEMS ('heaters (pitot, gimbal hold)', 0.135 kg, basis '26E CITED env/install'; pd.MASS_BASIS: 26E build-up (cited))
    heated pitot probe less a bare probe                  +0.025  26E class figure, kept (env26e)
    heater controller, sensors, wiring                    +0.060  26E ASSUMED, kept (env26e)
    SDR tray heater film (the box's faces)                +0.024  NEW: film kg/m^2 x box area, if the cold case needs it
    turret window heater                                  +0.000  GONE with the turret
    turret base heater film                               +0.000  GONE with the turret
    Starlink cold radome box                              +0.000  GONE with the terminal
    26E-LE heater row                                      0.109 kg against 0.135: -0.026 kg (`mass` replaces the row)
    the pack film and foam of both modules are inside the pack-module rows (main: install's; forward: pd's cell fraction), not here.

================================================================================================
10. REQUIREMENTS ISSUED BY THIS LAYER (R-ENV-LE-n) — each with its acceptance number
================================================================================================
  R-ENV-LE-1   GROUND POWER. Launch from the -40 C soak (pd.DT_COLD_GROUND, unchanged from the
              26E: the soak is defined at the field, not the station) requires an umbilical: 382
              W main film + 86 W forward film for 30 min (234 Wh), plus 4.9 W holding the SDR
              tray bay at -35 C and 4.0 W holding the pods and DOM at -32 C, all before
              power-on: 476 W on the umbilical. The baseline cell shall not be discharged below
              +5 C on either module.
  R-ENV-LE-2   COLD CHAMBER, TWO LUMPS. Aircraft soaked 12 h at -40 C: both modules to +5 C
              (coldest NTC each) within 36 min at <= 420 W (main) and <= 94 W (forward); then a
              fan giving h >= 43 W/m^2 K on the pod at -40 C, the films hold +5 +/- 2 C at <= 26
              W (main) and <= 3 W (forward) mean (model + 25%). Capacity at 0.2 C at +5 C >= 90%
              of +25 C, both modules.
  R-ENV-LE-3   CLUSTER COLD. After 30 min at -46 C in a 17 m/s stream each mast-gimbal pod holds
              >= -32 C (class floor) with the heater <= 5 W (model worst mode 81.3 W for the
              cluster) and the DOM >= -32 C with <= 2 W; bearing torque of the adopted grease at
              the pod temperature <= 3.3 x the +20 C value.
  R-ENV-LE-4   SDR TRAY COLD AND HOT. The core's ram-air duct is DAMPERED SHUT below -30 C
              ambient (its 12 W warms the bay); a tray film of <= 0 W (model + 25%) holds the
              bay at -35 C at the coldest corner. The core is NOT powered on the ground in the
              sun: bay air 81 C with the core on against the 85 C case limit, 60 C off; power-on
              at launch (weight-on-shoe release), shade before it.
  R-ENV-LE-5   TRAY SINK AMBIENT (to `install`/`pay`): bay air 60 C static at +50 C (core off),
              98 C in flight at ISA+35 with the PAs bounded into the tray, 208 C at EMCON-3 mean
              heat; the sink shall keep the case under 85 C: EMCON-2 flight (39 W): NO
              case-to-bay-air path can hold it (bay air already over the limit by 13 K): the
              case must be sunk outside the bay air; EMCON-3 mean (117 W): NO case-to-bay-air
              path can hold it (bay air already over the limit by 123 K): the case must be sunk
              outside the bay air. measured in a 50 C chamber.
  R-ENV-LE-6   HOT SORTIE. BMS launch gate <= +45 C on either module's NTC; the aircraft shaded
              before launch; both modules end a hot sortie <= 93 C (model 88 C + 5) against the
              cell's 60 C, measured on the first hot-day flight.
  R-ENV-LE-7   R-ENV-7 RESTATED AT 1,500 m MSL. No flight in visible moisture at 0 to -20 C
              static; at this station that is ISA-5.2 to ISA-25.2 K (the 26E's: ISA+9.0 to
              -11.0); an inadvertent entry is left within 19 min (1% chord), the autopilot holds
              1.3 x the iced stall speed (19.7 m/s TAS at full penalty), and the sortie is
              planned on 2.70 h. ICING TUNNEL: wing section at LWC 0.5 g/m^3, MVD 20 um, -10 C,
              17 m/s, 20 min: accretion <= 138 g/m of span, C_Lmax loss <= 30%.
  R-ENV-LE-8   PYLON ICE LOAD (to `sd`, `lam`): 80 g of ice per pylon after 20 min (9 g on the
              pod, 71 g on the three masts) raises the flight ultimate from 40.1 to 45.4 N (+5.3
              N): the fuse pin shall not release below 45.4 N (sd's band floor 40.1 N is below
              it); the iced slew torque is 0.267 Nm (+0.0405) against 0.227.
  R-ENV-LE-9   PITOT heat 13 W dry-probe capability at 17.4 m/s TAS, proven in the icing tunnel
              with the section of R-ENV-LE-7; heat on whenever static air is below +5 C.
  The 26E's R-ENV-3 (cooler cool-down), R-ENV-4 (turret grease), R-ENV-6 (Starlink box) and
  R-ENV-9 (window dust) are RETIRED: nothing they test is on the 26E-LE. R-ENV-5 (servos to -40
  C) stands for the tail servos, which are the 26E's. R-ENV-1, -2, -7, -8 and -10 are restated
  above for the two-lump pack, the lower station and the new TAS.

================================================================================================
PARENT-API FINDING
================================================================================================
  1. fischer26e_env.pack_steady / pack_transient / pod_network / ua_insulation: binds
  A_PACK_SURF, C_PACK_J_K and A_POD_WET as module globals: one pack lump in one pod air node.
  Did: the main module (the 26E's, unchanged) calls the parent directly; the forward module and
  the nose bay use lump_steady / lump_transient / shell_air, the same arithmetic with the
  surface and shell as arguments (asserted equal to the parent at the 26E's inputs).
  2. fischer26e_env.mission_heater_wh: binds MTOW (the 26E's), pd.H_AGL_DESIGN (in the climb and
  in cruise_ambient), pd.climb_energy_dT / endurance_at / cruise_point / glide on the 26E's
  polar and 3,700 m density, HOTEL_W, one pack lump. Did: mission_heater(ctx, ...) is the same
  sequence with the aircraft and its lumps as arguments; at the 26E's context it reproduces the
  parent's E_total and t_station (asserted).
  3. fischer26e_env.env_extras / corner_table / gimbal_case / cryo_steady: binds the 26E's
  turret, cryocooler and Starlink items, MTOW, pd.H_AGL_DESIGN, pd.endurance_at on the 26E's
  polar. Did: env_extras_le: the pack lumps, the SDR tray, the mast-gimbal pods and the DOM, the
  pitot at the new TAS; the cryocooler, turret and Starlink items do not exist on the 26E-LE and
  are zeros in the delta; hours by pd.mission.
  4. fischer26e_env.pack_mission_hot / skin_solar / pod_air_hot: binds MTOW, P_SELF_CLIMB_25C_W
  / P_SELF_CRUISE_25C_W of the single lump, pd.endurance_at, the pod's A_POD_WET, D_POD_EQ x
  L_POD projected area. Did: pack_mission_hot(ctx, hot_air) per lump; the main bay calls the
  parent's pod_air_hot with the 26E's internal load, the nose bay uses shell_hot (same
  equations, the cone shell); identity asserted at the 26E's context.
  5. fischer26e_env.icing_rates / iced_cruise / iced_polar / power_iced / endurance_iced /
  anti_ice_power: binds ICING_BODIES (turret, Starlink), MTOW, pd.drag_polar (the 26E's turret
  polar), E_STATION_AVAIL_WH (ISA, the 26E's), pd.CRUISE_ALT in the defaults. Did: icing_rates
  is called with h_alt and V of the 26E-LE and its rows filtered to the 26E-LE's collectors;
  power_iced_le / iced_cruise_le / endurance_iced_le / anti_ice_power_le re-use the parent's
  penalty constants on the 26E-LE's polar and the energy of pd.mission at the icing day.

================================================================================================
UPSTREAM FINDING
================================================================================================
  1. fischer26ele_pd.performance_report (the dead-stick glide line) calls pd26e.glide(m, h_agl),
  which evaluates the 26E's polar WITH the turret and the Starlink fairing at the 26E's 3,700 m
  density: it prints L/D 14.9, 14.9 km, 20.0 m/s. On the 26E-LE's own polar at 1,500 m (this
  file's _glide_speed_le) it is L/D 16.1, 16.1 km, 18.6 m/s. Symbol:
  fischer26ele_pd.performance_report; not edited (frozen).
  2. fischer26ele_pd.MISSION_COLD is labelled an upper bound on the cold corner. It charges 12 W
  of cluster heaters and no pack film, no cold I^2 R, no tray heater and no pitot heat; the
  environment is 44.1 W here, so the row (4.26 h) is NOT an upper bound: the corner with the
  environment is 4.12 h. Symbol: fischer26ele_pd.MISSION_COLD, HOTEL_COLD_W.

  selfcheck: 103 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * the nose bay is a cone of the pod's equivalent diameter over the keel-bulkhead length; air
  node separate from the main bay
      sd's finding puts a bulkhead at the well's aft face; `loft` draws the real nose, a blunt
      ogive has more shell area
  * forward module: one layer, S rows by one column per string on the parent's pitch; foam = the
  main module's; capacity by cell count
      pd's assumption that the module is built at the main module's cell fraction; `install`
      builds it
  * equal strings: current shares 18/22 and 4/22; the forward module's resistance on the
  parent's interconnect ratio
      no string-level data; the bay's long leads would move the split slightly
  * cold cell resistance x1.8 at +5 C and the film/foam/film coefficients of the parent's
  network
      the parent's own ASSUMED figures, carried unchanged; R-PD-CELL / R-ENV-LE-2 measure
  * SDR core class floor -40 C (+5 K margin) and a case limit of 85 C; converter 0.92; PAs
  bounded into the tray on the hot day
      the core, converter and PAs are not selected; `pay`/`install` replace; no radiated power
      is credited (D7)
  * the ram-air duct of the core is dampered shut in the cold and the core is not powered in the
  sun on the ground
      requirements R-ENV-LE-4, to `install`/`ops`; the model credits the core's heat to the bay
      air only with the duct shut
  * mast-gimbal pod as a 70 mm sphere, DOM as a 120 x 80 mm cylinder; receive chains split
  evenly over the pods; PA heat not credited to the pods
      F.7A states masses and heater ratings, not layouts; the pod class floor is the parent's
      gimbal class, not F.7A's
  * cluster heater rating 5 W per pod, 2 W DOM, threshold -20 C
      F.7A, read back from pd.P_CLUSTER_HEATERS_W with the DOM's 2 W stated inline
  * ice mass distribution on a pylon: the masts' ice as a point mass at mid-length for the slew
  inertia
      an accretion code would place it; the load delta is a few percent either way
  * cloud fraction: none stated for 1,000 m AGL
      the parent's 3.7 km reading is carried only as a reference, no hours depend on it
  * the SDR tray film area is the box's faces (180 x 120 x 60 mm)
      pd's enclosure note; `loft` places the box

================================================================================================
NOT IN THIS LAYER — the next ones
================================================================================================
  - the SDR tray's heat sink, duct and damper (install); the nose bus and heaters' supply (sys)
  - a conjugate heat-transfer solution of the nose bay, or an ice-accretion code (the shapes,
  the propeller)
  - the cell's electrochemistry at +5 C: capacity, resistance, plating on charge (R-PD-CELL)
  - the ground sequence the requirements imply: umbilical, shade, damper, launch power-on (ops)
  - the heater controller and its thresholds as software (fcs); the payload's own thermal
  acceptance (the integrator's)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
