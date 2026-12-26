<a id="fischer26e-env"></a>
<!-- page: /chapters/fischer26e-environment.html | slug: fischer26e-environment -->

```yaml
id: "F.E-ENV"
title: Fischer 26E — Environment: Cold Soak, Hot Day, Icing
cluster: FISCHER26
source: /chapters/fischer26e-environment.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-INSTALL", "F.7E"]
related: ["F.E-PROP", "F.E-SYS", "F.E-OPS", "F.E-ISR"]
influences: ["F.E-MASS", "F.E-OPS", "F.E-SYS", "F.E-ISR"]
status: reference
trl: 2
```

## Fischer 26E — Environment: Cold Soak, Hot Day, Icing

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-environment.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-ENV

*Summary:* The pack as a lumped capacitance in the pod at the cold corners, the heater film it needs and the on-station time WITH that heater; the cryocooler, the turret, its bearing grease, the servos and the Starlink Mini at −40 °C; the pitot probe and the wing in FAR 25 Appendix C icing; the +50 °C Sahel soak, the pack's allowable and dust on the window; and every corner of the envelope with its environmental load against the 1.5 h requirement on layer 1's adopted cold corner — -40 °C static at the station altitude in flight, -40 °C at the field for the ground soak (revision 3, A-25); rev 2's ISA-55 reading survives as a sensitivity. The icing limit R-ENV-7 is exported as data (`env.R_ENV_7`, `env.OPERATING_LIMITS`, `env.R_ENV7_BAND_C`) for `ops`; layer 1 states the requirement in clear air (A-24). Computed by `fischer26e_env.py`, which imports layers 1–2 and the `install` module (found); this page is generated from it. Closes R-PD-PACK-T and R-PD-SL-T.

> **KEY TAKEAWAY:** On the re-sized 65.08 kg aircraft and its 1.5 h requirement, the cold corner is now **defined by layer 1**: -40 °C static air at the 3,700 m station in flight (`pd.DT_COLD`, ISA-30.95), -40 °C at the 500 m field for the ground soak (`pd.DT_COLD_GROUND`). Layer 1's arctic figure of 1.69 h, printed without the heater energy, becomes **1.60 h** (met, +0.10 h) once the pack film (3.3 W), the turret hold heater (8.9 W), the heated probe, the grease drag and the cold I²R — **43.2 W** in all — are charged. The mountain station in the same air (-46 °C at 4,700 m, 80.0 W) holds **1.48 h** (**fails**): layer 1 withdraws that case or accepts it. Rev 2's ISA-55 reading is kept only as a sensitivity (1.39 h). On the ground the Si-anode baseline **cannot self-heat from -40 °C** (rated to -20 °C) and the turret electronics are rated to -32 °C: **ground power of 433 W** (423 W pack film for 30 min + 9.2 W turret pre-heat) is a launch prerequisite, and the foam is **volume-limited to 5 mm** by the bay's width. The Starlink Mini fails its -30 °C rating bare at the cold corner and is held by a 2 mm foam radome on its own 30 W — a kit item that cooks it at 46 °C on the Sahel cruise. **Icing**: 6.8 kg/h of rime reaches 1 % chord in 15 min, the clean cruise's 1.3 V_s margin collapses to 1.14 V_s,iced, and the station falls to **1.04 h**; layer 1 states the requirement in clear air, so that is the published consequence of an inadvertent entry, not a failure of the requirement. Wing anti-ice would need 990 W — 72% of cruise power — so the aircraft carries an operating limit instead, **R-ENV-7**: no flight in visible moisture at 0 to -20 C static air temperature; the on-station requirement is stated IN CLEAR AIR; `ops` owns it and `fcs` enforces the 22.8 m/s TAS iced speed floor. 2 of 7 clear-air corners are below 1.5 h with the environment charged (1,500 m field, ISA+35 (hot and high), 1,500 m field, ISA-30.9 (arctic mountain)); on the P45B fallback none exceed 0.32 h. The heater row re-derives to 0.172 kg against layer 1's 0.172 kg snapshot (converged). The hot day is a ground-handling case: the cryocooler cannot be cooled down static at +50 °C (turret 90 °C, rejector 105 °C against 71), and the sunlit pack reaches its 45 °C launch gate in 3.6 h. **Avionics bay (rev 7)**: the Jetson (-25 °C) and the Cube (-10 °C) floors are above the pod air; a 5 mm foam box with a film lining (37 g) holds the bay air at +47 °C on its own 20 W (**in-flight heater 0.0 W**) and warms from the soak in 30 min on 18 W of ground power; it **does not close hot** (+112 °C bay air in the Sahel cruise, R-ENV-12).

### Revision 3: the adopted cold corner and the icing limit

| case, with the environment charged | on station h | vs 1.5 h | verdict |
|---|---:|---:|---|
| adopted corner: -40 °C static at 3,700 m, 500 m field | 1.60 | +0.10 | met |
| mountain station in the same air: -46 °C at 4,700 m | 1.48 | -0.02 | **fails** |
| iced, -10 °C in cloud | 1.03 | -0.47 | consequence — the requirement is in clear air |
| sensitivity: rev-2 ISA-55, 500 m field | 1.39 | -0.11 | not a verdict |
| sensitivity: rev-2 ISA-55, 1,500 m field | 1.30 | -0.20 | not a verdict |

Heater powers on station at the adopted corner (on the bus):

| item | W |
|---|---:|
| pack heater film | 3.3 |
| pack I^2R rise at +5 C | 12.4 |
| avionics bay heater | 0.0 |
| cryocooler input over table | 0.0 |
| turret hold heater | 8.9 |
| gimbal bearing drag (low-T grease) | 6.9 |
| pitot heat (dry probe) | 11.6 |
| **total** | **43.2** |

Ground-power prerequisite from the -40 °C soak: **yes** — 433 W on the umbilical (R-ENV-1).

R-ENV-7 as `ops` imports it: band 0 to -20 °C static in visible moisture; exit within 15 min; iced speed floor 22.8 m/s TAS (18.9 EAS); plan 1.04 h after an entry. Layer 1 states the requirement in clear air (A-24): the iced figure is its published consequence.

### 1. The pack in the cold

A two-node network: cells → foam → enclosure film → pod air → shell film → skin → forced plate over the pod + radiation → ambient. Pack 339 × 181 × 153 mm, 0.281 m² of faces, 16.3 kJ/K (install (built geometry, heat capacity, self-heating)); Biot number 0.38. Self-heating 15.5 W at cruise and 111.1 W in the climb at +25 °C, ×1.8 at the +5 °C floor (assumed); the climb's own I²R exceeds the loss, so the heater energy in the climb is zero and the pack warms.

| foam mm | film on station W | mission heater Wh | as pack kg | foam kg | total kg | fits the bay |
|---:|---:|---:|---:|---:|---:|---|
| 5 | 3.3 | 18 | 0.064 | 0.049 | 0.113 | yes |
| 10 | 0.0 | 9 | 0.032 | 0.099 | 0.131 | no |
| 15 | 0.0 | 7 | 0.025 | 0.148 | 0.173 | no |
| 20 | 0.0 | 6 | 0.021 | 0.197 | 0.218 | no |
| 25 | 0.0 | 5 | 0.018 | 0.246 | 0.264 | no |
| 30 | 0.0 | 4 | 0.015 | 0.296 | 0.311 | no |
| 35 | 0.0 | 4 | 0.013 | 0.345 | 0.358 | no |
| 40 | 0.0 | 3 | 0.012 | 0.394 | 0.406 | no |

The mass optimum is at 5 mm; the bay allows **5 mm** (block 181 mm wide in a 184 mm bay), so the insulation is volume-limited: UA 0.821 W/K, time constant 5.5 h. An aerogel blanket at the same thickness gives 9 Wh and 0.244 kg total against the foam's 0.113 kg. Warm-up from the -40 °C ground soak (`pd.DT_COLD_GROUND`) in 30 min needs a **423 W** film (0.15 W/cm², 212 Wh from the umbilical, peak 1.56 K/min against a 2 K/min ceiling); once warm the static hold costs 31.4 W and 5 min unpowered on the rail costs 0.57 K.

| cold case | ambient °C | film on station W | heater Wh, mission | layer 1, no heater h | **with heater h** | P45B, same basis h |
|---|---:|---:|---:|---:|---:|---:|
| arctic, adopted corner: 500 m field, -40 C at 3,700 m | -40 | 3.3 | 18 | 1.69 | 1.65 | 0.33 |
| arctic mountain: 1,500 m field, same air (ISA-30.9) | -46 | 8.1 | 28 | 1.63 | 1.59 | 0.33 |
| SENSITIVITY rev-2 ISA-55: 500 m field | -64 | 21.3 | 58 | 1.78 | 1.70 | 0.33 |
| SENSITIVITY rev-2 ISA-55: 1,500 m field | -71 | 26.1 | 66 | 1.72 | 1.63 | 0.32 |

The on-station time with the heater is `pd.endurance_at(hotel=…)` with the station-phase environmental load added to the hotel; the P45B column is layer 1's same-mass fallback pack on the same construction. Neither cell publishes its 0.2 C capacity at +5 °C; R-ENV-2 measures it.

### 2. Cryocooler, turret, grease, servos

The cooler is a Carnot-fraction machine (η 0.10, 80 K cold end, rejector ambient +15 K) calibrated to layer 1's 25 W at +20 °C: cold load 0.88 W, of which 60% parasitic.

| ambient °C | rejector °C | cold load W | COP | input W | vs table W | cool-down min |
|---:|---:|---:|---:|---:|---:|---:|
| -40 | -25 | 0.74 | 0.048 | 15.5 | -9.5 | 4.0 |
| +20 | +35 | 0.88 | 0.035 | 25.0 | +0.0 | 6.0 |
| +50 | +65 | 0.95 | 0.031 | 30.5 | +5.5 | 7.2 |

At cold the cooler draws less and cools faster; the cold costs are heaters. The turret (262 mm, 55% in the stream) sits at -34 °C on its own 31 W at the adopted -40 °C corner against its -32 °C class rating: a **8.9 W hold heater** (39.7 W at the mountain station; the rev-2 ISA-55 sensitivity would need 129 W). Soaked unpowered at -40 °C on the ground it is pre-heated to its rating on 9.2 W before power-on. Static at +50 °C a 60 W cool-down puts the turret at 90 °C — R-ENV-3, forced air or shade. Bearing grease by Walther/Palmgren at 10 rpm: a general lithium grease is 143× its warm torque at −40 °C and the axis stalls; the adopted low-temperature synthetic, ISO VG 15 ester base costs 6.9 W with the turret held at -32 °C (R-ENV-4). Servos: the -10 °C class will not do on the booms; R-ENV-5 asks for -40 °C-rated units, chamber-proven.

### 3. Starlink Mini — R-PD-SL-T

Bare on the dorsal fairing at cruise speed the terminal's own 30 W holds it only 8 K above the -40 °C station air, below its -30 °C rating at the cold corner. A **2 mm closed-cell PE foam radome** over the top and edges (0.038 kg, 0.0004 dB RF loss) holds it above -25 °C at the coldest adopted station (-46 °C) with no heater and no power. It is a kit item: boxed on the ISA+35 cruise the dish sits at 46 °C against its +50 °C limit, and the box comes off above a 30 °C cruise ambient (R-ENV-6).

### 4. Icing

FAR 25 Appendix C continuous maximum at -10 °C (LWC 0.5 g/m³, MVD 20 µm), collection by the Finstad/Langmuir–Blodgett cylinder correlation on each body's leading-edge diameter at 20.0 m/s:

| body | LE diameter mm | collection E | catch g/h |
|---|---:|---:|---:|
| wing leading edge | 21.1 | 0.53 | 2781 |
| h-tail leading edge | 11.2 | 0.70 | 472 |
| fins (2) leading edges | 13.1 | 0.66 | 434 |
| tail booms (2) | 50.0 | 0.30 | 2281 |
| masts (6) | 12.0 | 0.68 | 532 |
| mast gimbal pods (2) | 70.0 | 0.21 | 75 |
| pod nose | 265.4 | 0.01 | 16 |
| Starlink fairing | 96.2 | 0.14 | 127 |
| dome mast | 120.0 | 0.10 | 34 |
| turret (exposed cap) | 262.0 | 0.01 | 10 |
| **total** | | | **6,762** |

Rime on the wing LE grows 0.46 mm/min and reaches 1 % chord in **15.4 min**; after the stated 20 min the aircraft carries 2.25 kg of ice. With the adopted mid-band penalty (C_Lmax −20%, CD0 +60%) the stall speed rises from 15.40 to 17.51 m/s, the clean cruise is 1.14 V_s,iced — the 1.3 margin is gone — and holding 1.3 V_s,iced (22.76 m/s TAS) costs 2,087 W against 1,365 W clean: **1.04 h on station** (1.34–0.80 h across the band). Running-wet anti-ice on the wing and tail leading edges needs 990 W (72% of cruise); evaporative 3,550 W. The aircraft cannot carry it. **R-ENV-7**: no flight in visible moisture at 0 to -20 C static air temperature; the on-station requirement is stated IN CLEAR AIR, exit within 15 min, speed floor 1.3 V_s,iced; the probe (14 W dry) and the window are heated. Total air temperature at cruise is 0.20 K above static: no ram heating to lean on.

### 5. Hot day

ISA+35: +50 °C at sea level, 26 °C at 3,700 m; density-altitude endurance is layer 1's (1.50 h, 1.44 h hot-and-high). With 1000 W/m² on a skin of absorptivity 0.35 the static pod air reaches 67 °C and the pack (τ 5.5 h) reaches the +45 °C launch gate in 3.6 h and the cell's +60 °C limit in 9.8 h; from the gate a sortie peaks at 56.1 °C (R-ENV-8: shade, and a BMS gate). The ESC's hot-day derate is `install`'s and is cited in the listing. Dust on the 80 mm window: 0.26 mg/cm² over a 2 h haze sortie, a monolayer obscuration of 7% as an upper bound (R-ENV-9).

### 6. The corners

| corner | °C | env load W | layer 1 h | **with env h** | P45B h | vs 1.5 h |
|---|---:|---:|---:|---:|---:|---|
| design, 500 m field, ISA | -9 | 18.1 | 1.59 | **1.56** | 0.32 | met |
| sea-level field, ISA | -6 | 17.5 | 1.62 | **1.59** | 0.32 | met |
| 1,500 m mountain field, ISA | -16 | 19.3 | 1.54 | **1.50** | 0.32 | met |
| 500 m field, ISA+35 (Sahel) | +26 | 1.1 | 1.50 | **1.50** | 0.32 | met |
| 1,500 m field, ISA+35 (hot and high) | +19 | 0.0 | 1.44 | **1.44** | 0.31 | FAILED |
| 500 m field, -40 C at 3,700 m (arctic, adopted corner) | -40 | 43.2 | 1.69 | **1.60** | 0.31 | met |
| 1,500 m field, ISA-30.9 (arctic mountain) | -46 | 80.0 | 1.63 | **1.48** | 0.27 | FAILED |
| 500 m field, -10 C at 3,700 m, in cloud (icing) | -10 | 25.4 | 1.60 | **1.03** | 0.31 | in cloud — outside the clear-air requirement — iced 1.03 h |
| 500 m field, ISA-55 (SENSITIVITY: rev-2 reading) | -64 | 186.2 | 1.78 | **1.39** | 0.19 | sensitivity |
| 1,500 m field, ISA-55 (SENSITIVITY: rev-2 reading) | -71 | 217.9 | 1.72 | **1.30** | 0.16 | sensitivity |

The cryocooler's saving at cold is not banked (its 25 W is a table figure); only an excess over the table is charged.

### 6a. The avionics bay at cold (revision 7)

The verification pass (`research/r6`) found three component floors above the -40 °C envelope: the Jetson Orin Nano module -25 °C, the Cube Orange+ -10 °C, the Starlink Mini -30 °C (handled by the radome box, section 3). The pod air is -33.1 °C on station at the adopted corner (-38.9 °C at the mountain station), below both. The operator's decision is budget heaters, no parts change: a **5 mm foam box** (133 × 175 × 70 mm outside) with a polyimide film lining the inside faces (22 g) around the two, `pd.JETSON_MASS` + `pd.FC_MASS` = 0.450 kg, the controller already in the heater row.

* **In flight** the bay's own 20 W (`P_JETSON_W` + `P_FC_W`) through UA 0.251 W/K lifts its air to +47 °C at the adopted corner and +41 °C at the mountain station, against a -5 °C floor (Cube Orange+ -10 °C + 5 K, ASSUMED): **in-flight heater 0.0 W**, nothing is added to the hotel. The thermostat and film stay fitted for the Jetson-down fault (3.5 W).
* **The floor does not size the foam; the ceiling does.** The bare box already gives 0.374 W/K against the 0.589 W/K the floor allows, and a closed bay around 20 W runs warm: the wall is the thinnest buildable (5 mm) and the adopted corner sits 3.4 K under the +50 °C ceiling.
* **On the ground**, from the -40 °C soak on the umbilical with the avionics off, 18.3 W of film brings the parts (lumped, 431 J/K) to -5 °C in 30 min (9.2 Wh, parts' rate 1.55 K/min), in parallel with the pack; the umbilical carries 451 W in all.
* **Mass** 0.037 kg: foam 0.014 + film 0.022, always fitted, so `pd.HEATER_MASS` carries it (0.1718 kg).
* **It does not close on the hot side (R-ENV-12).** In the +50 °C day's cruise (33 °C pod air) the closed bay's air is +112 °C against the Cube's +55 °C: a switched path of 1.16 W/K, 4.6× the closed bay, is needed, and is not sized here.

| foam mm | UA W/K | bay air, adopted °C | bay air, mountain °C | heater W | hot-day cruise air °C | warm-up W | foam kg |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.374 | 20.4 | 14.5 | 0.0 | 86 | 23.4 | 0.000 |
| 5 (adopted) | 0.251 | 46.6 | 40.8 | 0.0 | 112 | 18.3 | 0.014 |
| 10 | 0.195 | 69.5 | 63.6 | 0.0 | 135 | 16.1 | 0.031 |
| 15 | 0.163 | 89.5 | 83.6 | 0.0 | 155 | 14.8 | 0.051 |
| 20 | 0.143 | 107.1 | 101.3 | 0.0 | 173 | 14.0 | 0.074 |
| 25 | 0.128 | 122.9 | 117.0 | 0.0 | 189 | 13.4 | 0.100 |
| 30 | 0.118 | 136.9 | 131.1 | 0.0 | 203 | 13.0 | 0.130 |

### 7. Mass against layer 1's heater row

| item | kg | basis |
|---|---:|---|
| pack heater film (install's kg/m^2 x area) | +0.084 | in install's pack module row |
| pack foam, adopted thickness less install's 5 mm | +0.000 | delta on install's foam row |
| heated pitot probe less a bare probe | +0.025 | class figure |
| turret window heater | +0.020 | class figure |
| turret base heater film | +0.030 | class figure |
| heater controller, sensors, wiring | +0.060 | ASSUMED |
| avionics bay foam box, 5 mm (Jetson + Cube) | +0.014 | computed: foam volume x RHO_FOAM |
| avionics bay film heater (lining) | +0.022 | computed: install's film kg/m^2 x inside area |
| Starlink cold radome box (cold-climate kit) | +0.038 | computed foam + skin |

Always-fitted 0.256 kg against layer 1's 0.172 kg row (0.084 kg); the pack film and foam sit in `install`'s pack module, so `mass` takes 0.000 kg on the heater row and 0.000 kg on the foam row. The Starlink box (0.038 kg) is fitted per theatre.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3 `env`: COLD SOAK, HOT DAY, ICING, THE HEATER ENERGY
==============================================================================

  aircraft 65.08 kg, cruise 20.05 m/s TAS at 3,700 m (16.66 EAS), hotel 183 W, 1.5 h required
  pack data source: install (built geometry, heat capacity, self-heating)
  fischer26e_install.py FOUND — its pack geometry, heat capacity, insulation placeholder and self-heating are used

==============================================================================
1. THE COLD CORNER — ambient states
==============================================================================
  layer 1's ADOPTED cold corner (revision 3, A-25): -40 C static air at the station altitude
  in flight, pd.DT_COLD = ISA-30.95 K (the field under it is -19.2 C); on the ground the
  aircraft soaks at -40 C at the 500 m field, pd.DT_COLD_GROUND = ISA-51.75 K.
  In-flight cases (station air) — the first two are the corner, the rest a SENSITIVITY:
    arctic, adopted corner: 500 m field, -40 C at 3,700 m       -40.0 C  rho 0.958  V 18.84 m/s
    arctic mountain: 1,500 m field, same air (ISA-30.9)         -46.5 C  rho 0.864  V 19.84 m/s
    SENSITIVITY rev-2 ISA-55: 500 m field                       -64.1 C  rho 1.068  V 17.84 m/s
    SENSITIVITY rev-2 ISA-55: 1,500 m field                     -70.6 C  rho 0.967  V 18.75 m/s
  rev 1-2's ISA-55 at every altitude (-55 C pod air) would ask 6.4x the
  adopted corner's station film; it sizes nothing here.
  total air temperature at cruise: M 0.062, kinetic rise 0.20 K — the probes and the
  skin see the static temperature; there is no ram heating to lean on.

==============================================================================
2. THE PACK THERMAL NETWORK — cold soak
==============================================================================
  pack block 339 x 181 x 153 mm, 0.281 m^2 of faces, C 16.3 kJ/K (1095 J/kg K of cells)
  pod 2.75 m x 0.265 m, wetted 1.837 m^2 (0.80 pi D L, layer 1's construction)
  network: cells -> foam (k 0.035 W/m K) -> enclosure film (5 W/m^2 K, ASSUMED) -> pod air
           -> shell film (5) -> skin -> forced plate over the pod + radiation (eps 0.90) -> ambient
  Biot number of the cell block (h 5, half-height, k ~1 W/m K): 0.38 — lumped is fair (< 0.1 strictly, < 0.4 to a few K)
  internal dissipation in the pod air: Jetson 15 + FC 5 + servo/BMS 5 = 25 W (the rest of the hotel is outside the pod)
  self-heating: I^2R 15.5 W at cruise, 111.1 W in climb at +25 C; x1.8 at +5 C (ASSUMED) = 27.9 / 200.1 W
     the extra 12.4 W of cold I^2R at cruise is charged to the bus as an environmental load

  2a. INSULATION TRADE at the adopted corner (heater energy weighs 3.64 g/Wh at the pack's usable density)
   foam mm  UA W/K  P_st W E_mission Wh as pack kg foam kg total kg fits bay t_station h
         5   0.821     3.3           18      0.064   0.049    0.113      yes        1.65
        10   0.579     0.0            9      0.032   0.099    0.131       NO        1.66
        15   0.448     0.0            7      0.025   0.148    0.173       NO        1.66
        20   0.365     0.0            6      0.021   0.197    0.218       NO        1.66
        25   0.308     0.0            5      0.018   0.246    0.264       NO        1.66
        30   0.266     0.0            4      0.015   0.296    0.311       NO        1.66
        35   0.235     0.0            4      0.013   0.345    0.358       NO        1.66
        40   0.210     0.0            3      0.012   0.394    0.406       NO        1.66
  least total mass at 5 mm; the bay allows 5 mm: the block is 181 mm wide in a 184 mm bay,
  so the insulation is VOLUME-LIMITED, not mass-optimised. ADOPTED 5 mm foam: UA 0.821 W/K, tau 5.5 h.
  install carries 5 mm, which fits the bay.
  aerogel blanket at the same 5 mm (k 0.018, 150 kg/m^3): mission heater 9 Wh, 0.211 kg blanket, total 0.244 kg vs foam 0.113 kg -> foam is lighter overall

  2b. WARM-UP FROM THE -40 C GROUND SOAK (pd.DT_COLD_GROUND), static at the 500 m field, on the umbilical
  film power for +5 C in 30 min: 423 W = 0.150 W/cm^2 (30% of a polyimide film's 0.5 W/cm^2)
     energy 212 Wh from GROUND POWER, of which 8 Wh leaks; peak rate 1.56 K/min against a 2.0 K/min ceiling -> MET
     the adiabatic power at the rate ceiling is 543 W; the film is sized by the window, not the rate
  R-ENV-1: the Si-anode baseline is rated to discharge at -20 C and CANNOT self-heat from
     -40 C; the P45B (-40 C) can. Ground power at the rail is a launch
     prerequisite on the baseline cell, not a convenience: 423 W for 30 min.
     The turret soaks with it: its electronics are rated -32 C, so it is held there UNPOWERED on
     9.2 W of base film before power-on; the umbilical carries 433 W together (a PREREQUISITE).
  once warm, static hold at -40 C on the umbilical: 31.4 W; 5 min unpowered before launch costs 0.57 K

  2c. THE MISSION HEATER ENERGY AND THE ON-STATION TIME WITH IT (pd.endurance_at(hotel=...))
  case                                                 P_st W  E_cl  E_st  E_de E_tot Wh no-htr h  with h  P45B h
  arctic, adopted corner: 500 m field, -40 C at 3,700     3.3     0     5    12       18     1.69    1.65    0.33
  arctic mountain: 1,500 m field, same air (ISA-30.9)     8.1     0    13    15       28     1.63    1.59    0.33
  SENSITIVITY rev-2 ISA-55: 500 m field                  21.3     0    36    21       58     1.78    1.70    0.33
  SENSITIVITY rev-2 ISA-55: 1,500 m field                26.1     0    43    24       66     1.72    1.63    0.32
  climb heater energy is zero: the climb current's I^2R (200 W) exceeds the loss through
  0.82 W/K; the pack WARMS in the climb. On station the film runs 3.3 W at the adopted
  corner (pod air -33 C, skin -39 C, h_ext 38 W/m^2 K).
  The pack heater ALONE costs 0.03 h of the 1.69 h layer 1 prints without it;
  section 8 adds the turret, the probe and the cold I^2R and gives the corner 1.60 h.
  P45B on the same basis (same +5 C floor, same-mass pack, R 10.9 mOhm): R-PD-CELL's 0.34 h ISA figure, less the heater.
  Neither cell's capacity at +5 C is published at 0.2 C; the endurance above assumes the +25 C
  usable energy at the +5 C floor (R-ENV-2 measures it).

==============================================================================
3. THE CRYOCOOLER, THE TURRET, THE BEARINGS, THE SERVOS
==============================================================================
  cooler as a Carnot-fraction machine (eta 0.10, cold end 80 K, rejector ambient +15 K), calibrated to
  layer 1's 25 W at +20 C: cold load 0.88 W (0.35 detector + 2.3 mW/K parasitic), COP 0.035
     ambient  T_rej C  load W    COP  input W vs table reject W  cool-down
        -40 C      -25    0.74  0.048     15.5     -9.5     16.3      4.0 min
        +20 C       35    0.88  0.035     25.0     +0.0     25.9      6.0 min
        +50 C       65    0.95  0.031     30.5     +5.5     31.5      7.2 min
  cool-down on 60 W (layer 1), cold mass 4.5 J/K calibrated to 6 min at +20 C; the compressor's own rating is -40/+71 C (class)
  at cold the cooler draws LESS (-9.5 W) and cools down faster; at +50 C it draws +5.5 W more. Layer 1's
  sensitivity row 'hotel 160 W (cryocooler at -40 C)' has the sign wrong: the cold costs are the heaters, not the cooler.

  TURRET: 262 mm sphere, 55% in the stream (0.1186 m^2), the rest to pod air;
  dissipates cooler input + cold load + electronics 5 + motors 10 W; electronics rated -32/+49 C (class)
  case                                                amb C   Q W T_int C heater W T_rej C  rejection
  arctic, adopted corner: 500 m field, -40 C at 3,70    -40  31.3   -33.8      8.9     -19  OK
  arctic mountain: 1,500 m field, same air (ISA-30.9    -46  30.3   -40.2     39.7     -25  OK
  SENSITIVITY rev-2 ISA-55: 500 m field                 -64  28.0   -58.3    129.2     -43  OK
  SENSITIVITY rev-2 ISA-55: 1,500 m field               -71  27.2   -64.8    154.8     -50  OK
  hot day cruise, ISA+35 at 3,700 m                     +26  41.9   +33.6      0.0     +49  OK
  static on the rail, +50 C, steady                     +50  46.5   +75.6      0.0     +91  FAILED: above 71 C
  static on the rail, +50 C, COOL-DOWN 60 W             +50  75.9   +89.5      0.0    +105  FAILED: above 71 C
  ground soak -40 C at the field, cool-down             -40  75.7   +11.6      0.0     +27  OK
  at the adopted corner (-40 C at station) the turret sits at -34 C on its own 31 W: a 8.9 W hold heater;
  39.7 W at the mountain station (-46 C); the rev-2 ISA-55 sensitivity would need 129.2 W.
  ON THE GROUND, soaked at -40 C and unpowered, the turret is below its -32 C rating: 9.2 W of base film
  holds it there before power-on (ground power, R-ENV-1); once on, the cool-down's own dissipation holds it at +12 C.
  R-ENV-3: the cooler shall NOT be cooled down static at +50 C without forced air: the turret would sit at
     +90 C and the rejector at +105 C against the +71 C limit. A ground blower giving the in-flight h (42 W/m^2 K) or
     shade + a cool-down in the climb is the procedure; `ops` owns the sequence.

  BEARING GREASE (Walther on two stated points; Palmgren viscous torque at 10 rpm, floor 2000 cSt.rpm)
  grease                                             nu -40 cSt T ratio -40 +W at -40 T ratio -32 +W at -32
  general lithium, ISO VG 100 mineral base              588,796       143.0     425.9        52.1     153.3
  low-temperature synthetic, ISO VG 32 PAO base          15,872        18.3      52.0         9.0      24.0
  low-temperature synthetic, ISO VG 15 ester base         3,049         6.1      15.3         3.3       6.9
  friction is 30% of the 10 W stabilisation mean at +20 C (ASSUMED). ADOPTED: low-temperature synthetic, ISO VG 15 ester base,
  pour point <= -60 C; with the turret held at -32 C the bearings cost 6.9 W more.
  A general lithium grease at -40 C is 143x the warm torque: the axis stalls (R-ENV-4).

  SERVOS: the hobby/industrial-light class is rated to -10 C; the tail servos sit on the booms in
  free stream at the ambient and cannot be heated for less than the pack film costs. R-ENV-5: servos rated
  to -40 C (a low-temperature grease and a -40 C-rated potentiometer/encoder), cold-chamber proven.

==============================================================================
4. THE STARLINK MINI AT -40 C — R-PD-SL-T
==============================================================================
  298 x 259 x 38.5 mm, 30 W, rated -30/+50 C (spec); dorsal, underside on the fairing (adiabatic, ASSUMED)
  top 0.0773 m^2 + edges 0.0429 m^2 convect (forced plate) and the top radiates to a sky 20 K below ambient
  case                                                  amb C  bare C  box mm  boxed C  verdict
  arctic, adopted corner: 500 m field, -40 C at 3,700     -40   -31.9       1    -17.6  bare FAILS by 2 K; boxed holds the margin
  arctic mountain: 1,500 m field, same air (ISA-30.9)     -46   -37.9       2    -23.7  bare FAILS by 8 K; boxed holds the margin
  SENSITIVITY rev-2 ISA-55: 500 m field                   -64   -55.3       5    -41.0  bare FAILS by 25 K; boxed FAILS
  SENSITIVITY rev-2 ISA-55: 1,500 m field                 -71   -61.4       6    -47.1  bare FAILS by 31 K; boxed FAILS
  ADOPTED: a 2 mm closed-cell PE foam radome box over the top and edges, 0.038 kg (foam + 0.25 kg/m^2 skin),
  RF loss 0.0004 dB one way at 12 GHz (tan d 2e-04) — the terminal's own 30 W is the heater;
  no heater film, no extra power. It is a COLD-CLIMATE KIT ITEM: on the ISA+35 cruise the boxed dish sits at +46 C
  against its +50 C limit (bare: +32 C); the box comes off above a +30 C cruise ambient. Sized at the coldest corner
  with a 5 K margin; at the stated -40 C floor 1 mm would do.
  R-ENV-6: the terminal is powered up on the ground and reaches -30 C before launch (its own dissipation
     in the box from a -40 C soak); ice on the radome is a link loss the kit does not remove (section 6).

==============================================================================
5. THE PITOT PROBE IN ICING
==============================================================================
  probe 6 mm x 60 mm (class) at 20.0 m/s, -10 C, LWC 0.5 g/m^3, MVD 20 um:
  collection efficiency 0.80, water catch 10.3 g/h; h 165 W/m^2 K (Churchill-Bernstein)
  surface held at +20 C: convection 5.6 W + melt/warm 1.3 W = running-wet 6.8 W; + evaporate 7.2 W = dry probe 14.0 W
  layer 1 carries the probe as 'idle' inside a 5 W line (1 W ASSUMED): icing adds 13.0 W (UPSTREAM FINDING 3)
  the rule this file charges: pitot heat ON at the running-wet level whenever T_amb < +5 C, dry-probe in cloud

==============================================================================
6. ICING AT 3,700 m OVER NORDIC TERRAIN
==============================================================================
  envelope: FAR 25 App. C continuous maximum at -10 C: LWC 0.5 g/m^3, MVD 20 um (CITED); intermittent max 2.2 g/m^3
  in cloud 30% of the station in the cold season (ASSUMED, no climatology cited); stated exposure 20 min
  collection by Finstad/Langmuir-Blodgett on each body's leading-edge diameter at 20.0 m/s, rho 0.848:
  body                           D mm    L m      K     E  catch g/h  note
  wing leading edge              21.1   6.86   2.53  0.53       2781  LE cylinder at the MAC radius
  h-tail leading edge            11.2   1.68   4.77  0.70        472  tail chord
  fins (2) leading edges         13.1   1.40   4.08  0.66        434  fin chord
  tail booms (2)                 50.0   4.23   1.07  0.30       2281  cylinders
  masts (6)                      12.0   1.80   4.45  0.68        532  bare cylinders
  mast gimbal pods (2)           70.0   0.14   0.76  0.21         75  as a cylinder of their diameter
  pod nose                      265.4   0.27   0.20  0.01         16  blunt body, as a cylinder
  Starlink fairing               96.2   0.26   0.55  0.14        127  fairing depth
  dome mast                     120.0   0.08   0.45  0.10         34  cylinder
  turret (exposed cap)          262.0   0.14   0.20  0.01         10  sphere as a cylinder
  TOTAL                                                         6762 g/h  (intermittent max: 29753 g/h)
  wing LE (21.1 mm, r/c 0.015): rime at 700 kg/m^3 grows 0.46 mm/min; 1% chord (7.0 mm) in 15.4 min
  after 20 min: 2.25 kg of ice (3.5% of MTOW), 9.1 mm on the LE, penalty fraction 1.00
  penalty band (Bragg et al. 2005 review, rime/roughness; ASSUMED reading): C_Lmax -10%..-30%, CD0 +20%..+100%; adopted -20% / +60%
  iced: C_Lmax 1.080 (clean 1.350), Vs 17.51 m/s (clean 15.40) at 67.33 kg;
     the clean cruise 20.02 m/s is 1.14 Vs_iced — the 1.3 margin is GONE; 1.3 Vs_iced = 22.76 m/s TAS (18.95 EAS, V_Cmax 21.66)
     power at 1.3 Vs_iced 2087 W vs clean 1365 W (+53%); on-station 1.04 h iced vs 1.60 h clean
     across the band: 1.34 h (light) .. 0.80 h (heavy); at the heavy edge the margin at the clean speed is 1.07 Vs_iced

  CAN IT CARRY A DE-ICING SYSTEM? Wing + tail LE wrap 16% chord = 0.95 m^2, h 42 W/m^2 K:
     running-wet anti-ice at +5 C: water 385 + convection 605 = 990 W = 72% of the 1368 W cruise
     evaporative (dry) anti-ice: 3550 W = 2.6x cruise; mats 0.28 kg at 0.30 kg/m^2
     with running-wet anti-ice on for the station: 0.50 h. NO. The aircraft cannot carry wing de-icing.
  OPERATING LIMIT (R-ENV-7, exported as env.R_ENV_7 for `ops`): no flight in visible moisture between 0 and -20 C. An inadvertent entry is
  exited within 15 min (1% chord), the autopilot holds 1.3 x the ICED stall speed (22.8 m/s TAS at full penalty)
  and the sortie is planned on 1.04 h, not 1.60: -0.46 h against the 1.5 h figure (it does not hold iced).
  THE REQUIREMENT IS QUALIFIED (A-24): layer 1 states 1.5 h on station IN CLEAR AIR (R-ENV-7 / R-OPS-16).
  The iced 1.04 h is the published CONSEQUENCE of an inadvertent entry, not a verdict on the requirement:
  over Nordic terrain in the cold season 30% of station time is in cloud as this file assumes it, and
  those sorties are NOT 1.5 h sorties — the operator plans them on 1.04 h.
  What IS protected: the probe (14 W), the turret window (heated, 20 g), the radome by its own 30 W.
  Unprotected and unmodelled: the propeller blades (thrust loss and imbalance — a whirl-rig case for `prop`).

==============================================================================
7. THE HOT DAY — +50 C, SAHEL
==============================================================================
  the +50 C day is ISA+35: +50 C at sea level, +47 C at the field, +26 C at 3,700 m
  density altitude at the field 1,677 m; layer 1 gives the corner 1.50 h and the hot-and-high 1.44 h (CITED, layer 1)
  solar 1000 W/m^2 on the projected side, absorptivity 0.35 (light grey, ASSUMED; band 0.2-0.9):
                                                skin C  h W/m2K pod air C
  static on the rail, +50 C, natural convection   +64.4     10.6     +67.1
     same, dark skin alpha 0.9                   +80.4     12.2     +83.1
     same, white skin alpha 0.2                  +59.3     10.0     +62.0
  in flight at 3,700 m, +26 C, 21.3 m/s          +30.0     37.9     +32.7
  PACK SOAK in the sunlit pod (air +67 C), from +25 C, tau 5.5 h: +32 C after 1 h, +47 C after 4 h;
     reaches the +45 C launch gate in 3.6 h and the cell's +60 C limit in 9.8 h
  MISSION from the gate: climb self-heat 111 W takes the pack to +56.1 C; on station (pod air +33 C,
     self-heat 15.5 W) it ends at +55.1 C; peak +56.1 C against +60 C -> MET
  the insulation that saves the arctic case makes the pack a 5.5 h thermal island: it neither cools in flight
  nor heats much. R-ENV-8: the aircraft is shaded before launch and the BMS gates launch at <= +45 C.

  ESC (from install): worst flight case '4,700 m at +50 C (the brief's corner)' derates to 78.3 A of 85; static on the rail at +50 C
     the junction reaches 155 C (limit 110) — NOT met; full-power static dwell 168 s (install's figures, cited)
  cryocooler at the hot cruise: input 26.1 W (+1.1), turret +34 C, rejector +49 C of +71 -> OK; electronics limit +49 C -> OK
  static at +50 C the turret is section 3's failure: cool-down needs forced air (R-ENV-3).

  DUST on the 80 mm turret window (collection 0.40 for 20 um quartz at 20.1 m/s, window into the stream 30% of the time):
     haze 0.2 mg/m^3 for 2 h: 0.26 mg/cm^2, monolayer obscuration 7% of the aperture
     a dust-storm hour at 1 mg/m^3: 0.86 mg/cm^2, 24%
  the geometric monolayer is an upper bound (particles overlap, the MWIR band sees 20 um grains as opaque);
  R-ENV-9: the window is wiped between sorties and the sortie is not flown into a visible dust front;
  `isr` carries the transmission loss against its NIIRS budget.

==============================================================================
8. THE CORNERS — on-station hours WITH the environmental loads, against 1.5 h
==============================================================================
  corner                                                       T C  env W  L1 h  env h P45B h  
  design, 500 m field, ISA                                      -9   18.1  1.59   1.56   0.32  MET
  sea-level field, ISA                                          -6   17.5  1.62   1.59   0.32  MET
  1,500 m mountain field, ISA                                  -16   19.3  1.54   1.50   0.32  MET
  500 m field, ISA+35 (Sahel)                                  +26    1.1  1.50   1.50   0.32  MET
  1,500 m field, ISA+35 (hot and high)                         +19    0.0  1.44   1.44   0.31  FAILED
  500 m field, -40 C at 3,700 m (arctic, adopted corner)       -40   43.2  1.69   1.60   0.31  MET
  1,500 m field, ISA-30.9 (arctic mountain)                    -46   80.0  1.63   1.48   0.27  FAILED
  500 m field, -10 C at 3,700 m, in cloud (icing)              -10   25.4  1.60   1.03   0.31  in cloud: outside the clear-air requirement  iced 1.03 h
  500 m field, ISA-55 (SENSITIVITY: rev-2 reading)             -64  186.2  1.78   1.39   0.19  (sensitivity)
  1,500 m field, ISA-55 (SENSITIVITY: rev-2 reading)           -71  217.9  1.72   1.30   0.16  (sensitivity)
  the environmental load, by item, at the arctic corners and the icing case:
    500 m field, -40 C at 3,700 m (arctic, adopt pack heater film +3.3  pack I^2R rise at +5 C +12.4  avionics bay heater +0.0  cryocooler input over  +0.0  turret hold heater +8.9  gimbal bearing drag +6.9  pitot heat +11.6
    1,500 m field, ISA-30.9 (arctic mountain)    pack heater film +8.1  pack I^2R rise at +5 C +12.4  avionics bay heater +0.0  cryocooler input over  +0.0  turret hold heater +39.7  gimbal bearing drag +6.9  pitot heat +12.9
    500 m field, -10 C at 3,700 m, in cloud (ici pack heater film +0.0  pack I^2R rise at +5 C +12.4  avionics bay heater +0.0  cryocooler input over  +0.0  turret hold heater +0.0  gimbal bearing drag +0.0  pitot heat +13.0

  2 of 7 clear-air corners are below 1.5 h with the environment charged (1,500 m field, ISA+35 (hot and high), 1,500 m field, ISA-30.9 (arctic mountain)); the shortest envelope case is '500 m field, -10 C at 3,700 m, in cloud (icing)' at 1.03 h.
  Layer 1's arctic figure 1.69 h becomes 1.60 h WITH the heaters (-0.09 h); the arctic mountain corner
  1.48 h; the icing sortie 1.03 h. The P45B column is R-PD-CELL's same-mass drop-in on the same basis.
  The hot corners carry almost no environmental load: the hot day is a density-altitude case (layer 1's) and a
  ground-handling case (sections 3 and 7), not a hotel-load case.

  THE ADOPTED COLD CORNER (layer 1, revision 3; A-25): -40 C static at 3,700 m in flight (pd.DT_COLD ISA-30.95),
  -40 C at the 500 m field on the ground (pd.DT_COLD_GROUND ISA-51.75).
  heater powers on station at the corner (W, on the bus):
    pack heater film                                3.3
    pack I^2R rise at +5 C                         12.4
    avionics bay heater                             0.0
    cryocooler input over table                     0.0
    turret hold heater                              8.9
    gimbal bearing drag (low-T grease)              6.9
    pitot heat (dry probe)                         11.6
    TOTAL environmental hotel                      43.2   (mountain station 80.0 W)
  on station WITH the heaters, against 1.5 h:
    adopted corner, 500 m field (-40 C at station)        1.60 h  +0.10 h  MET
    mountain station, 1,500 m field (-46 C)               1.48 h  -0.02 h  FAILED
    SENSITIVITY rev-2 ISA-55, 500 m field                 1.39 h  -0.11 h  below (not a verdict)
    SENSITIVITY rev-2 ISA-55, 1,500 m field               1.30 h  -0.20 h  below (not a verdict)
  VERDICT (R-PD-PACK-T): the arctic requirement is MET at the adopted corner (+0.10 h);
  the mountain station in the same air is FAILED (-0.02 h) — the operator withdraws the mountain arctic case or accepts it (layer 1's call).
  GROUND POWER PREREQUISITE: YES — pack warm-up 423 W for 30 min (212 Wh) + turret pre-heat
  9.2 W = 433 W on the umbilical from the -40 C soak; the baseline cell is rated to discharge at -20 C, the turret to -32 C.

==============================================================================
8a. THE AVIONICS BAY AT COLD — Jetson + Cube in a foam box with a film heater (rev 7)
==============================================================================
  operator decision: budget heaters, no parts change. Component floors (CITED research/Fischer26E - Research R6 Component Specs.md): Jetson Orin Nano
  module -25 C (TTP surface), Cube Orange+ -10 C, Starlink Mini -30 C (the last is section 5's radome box).
  Pod air at the corner is below both floors: -33.1 C in flight at the adopted corner, -38.9 C at the mountain station,
  -33.3 C quasi-static on the -40 C ground soak with the pack at +5 C and the avionics off (pod UA_skin 4.67 W/K, env.pack_network).
  binding floor: Cube Orange+ -10 C; margin 5 K (ASSUMED) -> bay-air floor -5 C; ceiling +55 C (Cube) less the margin = +50 C
  bay dissipation in flight: Jetson 15 W + FC 5 W = 20 W (env.P_JETSON_W + env.P_FC_W; the servo/BMS share stays outside)

  GEOMETRY. Parts (CITED dimensions): Jetson Super dev kit 103 x 90.5 x 34.8 mm incl. heatsink, Cube on its carrier 94.5 x 44.3 x 39.6 mm;
  masses pd.JETSON_MASS 0.250 + pd.FC_MASS 0.200 = 0.450 kg (CITED, layer 1; the r6 pass found the Cube set at 73 g, so the FC row is conservative).
  inside 123 x 165 x 60 mm (10 mm clearance, ASSUMED), 0.0748 m^2 of inside faces, 1.21 L; parts' faces 0.0515 m^2.
  lumped heat capacity 431 J/K (parts at 900 J/kg K ASSUMED, film, air); parts-to-air lag tau 18 min (film 5 + radiation, eps_eff 0.73).

  THE FOAM SWEEP (conduction on the mean area, outside film h 5 W/m^2 K; air = pod air + 20 W / UA):
   foam mm  UA W/K air C adopt air C mtn heater W ceiling hot flt C warm-up W   E Wh foam kg film kg
         0   0.374        20.4      14.5      0.0      OK        86      23.4   11.7   0.000   0.022
         5   0.251        46.6      40.8      0.0      OK       112      18.3    9.2   0.014   0.022  <- ADOPTED
        10   0.195        69.5      63.6      0.0    OVER       135      16.1    8.0   0.031   0.022
        15   0.163        89.5      83.6      0.0    OVER       155      14.8    7.4   0.051   0.022
        20   0.143       107.1     101.3      0.0    OVER       173      14.0    7.0   0.074   0.022
        25   0.128       122.9     117.0      0.0    OVER       189      13.4    6.7   0.100   0.022
        30   0.118       136.9     131.1      0.0    OVER       203      13.0    6.5   0.130   0.022
  (a) needs UA <= 0.589 W/K (20 W / (-5 C less the colder pod air)); the ceiling needs UA >= 0.241 W/K.
  The bare box's own outside film already gives 0.374 W/K, so the floor asks for no foam at all: the cold flight is NOT foam-limited, it is
  CEILING-limited — a closed bay around 20 W runs warmer than its pod air by 20 W / UA, and every extra mm of foam adds heat to the
  bay and takes almost nothing off the ground warm-up (thermal mass sets that). ADOPTED: the thinnest buildable wall, 5 mm (5 mm is the
  pack's sweep minimum, ASSUMED); outside 133 x 175 x 70 mm, fits across the pack bay's 184 x 210 mm (the avionics station's own section is `loft`'s).

  IN FLIGHT at the adopted foam, UA 0.251 W/K, bay dissipation 20 W, heater off:
    arctic, adopted corner: 500 m field, -40 C at 3,700 m    pod air  -33.1 C  bay air  +46.6 C  floor margin  +51.6 K  heater 0.0 W
    arctic mountain: 1,500 m field, same air (ISA-30.9)      pod air  -38.9 C  bay air  +40.8 C  floor margin  +45.8 K  heater 0.0 W
  in-flight heater at the corner: 0.0 W -> zero: NOTHING is added to the hotel; the thermostat and film stay fitted for the fault below.
  single fault (Jetson down, FC 5 W alone) at the colder pod air: thermostat heater 3.5 W (not a design case, not in the hotel).
  ceiling at the adopted corner: bay air +46.6 C against +50 C -> inside by 3.4 K.

  ON THE GROUND from the -40 C soak (umbilical, avionics unpowered, sink = the soak air, the cold bound):
    film 18.3 W for 30 min brings the parts to -5 C (air +9 C at the end): 9.2 Wh from ground power, 5.0 Wh of it leaks
    0.0245 W/cm^2 = 5% of the film's 0.5 W/cm^2; parts' rate 1.55 K/min against 2.0 K/min -> MET
    sensitivity, sink at the warmed pod air (-33.3 C): 14.8 W, 7.4 Wh
    on top of R-ENV-1's 433 W the umbilical carries 451 W; the bay warms in the pack's 30 min, in parallel

  THE HOT SIDE (a CHECK; nothing here sizes a vent): the closed bay at the +50 C day's cruise sits in +33 C pod air:
    bay air +112 C against the Cube's +55 C -> FAILS by 62 K (the Jetson TTP limit +80 C is a surface limit, hotter still).
    a switched path (thermostatic louvre, fan or strap to the skin) must reach 1.16 W/K open, 4.6x the closed bay: R-ENV-12.
    static on the sunlit rail the pod air itself is +67 C, above the Cube's +55 C before the bay (an existing
    ground-handling limit, R-ENV-8's shade rule; the avionics are not powered there).

  MASS: foam 0.014 kg + film 0.022 kg = 0.037 kg (rows in ENV_MASS_ROWS, always fitted; controller already in HEATER_CTRL_MASS).

==============================================================================
9. THE HEATER / ENVIRONMENT MASS — against layer 1's row
==============================================================================
  item                                                              kg  basis
  pack heater film (install's kg/m^2 x area)                    +0.084  in install's pack module row
  pack foam, adopted thickness less install's 5 mm              +0.000  delta on install's foam row
  heated pitot probe less a bare probe                          +0.025  class figure
  turret window heater                                          +0.020  class figure
  turret base heater film                                       +0.030  class figure
  heater controller, sensors, wiring                            +0.060  ASSUMED
  avionics bay foam box, 5 mm (Jetson + Cube)                   +0.014  computed: foam volume x RHO_FOAM
  avionics bay film heater (lining)                             +0.022  computed: install's film kg/m^2 x inside area
  Starlink cold radome box (cold-climate kit)                   +0.038  computed foam + skin
  TOTAL                                                         +0.295
  always fitted 0.256 kg against layer 1's 'heaters (pitot, pack film, gimbal)' 0.172 kg: +0.084 kg
  the pack film (0.084 kg) and the foam are inside install's pack module row, so `mass` must not
  count them twice: the delta this file hands `mass` on the heater row is +0.000 kg (probe, window, turret film, avionics bay, controller)
  and +0.000 kg on install's foam row. The Starlink box (0.038 kg) is a kit item, fitted per theatre.

==============================================================================
10. RE-BASELINE 2 CONVERGENCE — this file's owned numbers on the new aircraft
==============================================================================
  aircraft 65.08 kg, span 6.86 m, pod 2.75 m, 12S20P; requirement 1.5 h
  figure                                                  env       pd    delta  verdict
  heater row (probe, window, turret film, bay, ctrl), kg    0.172    0.172   +0.000  CONVERGED (tol 10 g)
  pack foam vs pd.PACK_WALL_ALLOW per side, mm            5.0     13.0     -8.0  inside the allowance
  on-station hours WITH the environment, against 1.5 h:
    arctic, adopted corner, 500 m field               1.60 h  +0.10 h  MET
    arctic, mountain station, 1,500 m field           1.48 h  -0.02 h  FAILED
    iced (-10 C in cloud, 20 min exposure)            1.03 h  -0.47 h  consequence (req. is clear air)
    SENSITIVITY rev-2 ISA-55, 500 m field             1.39 h  -0.11 h  sensitivity
  cold corner: layer 1's adopted definition (A-25 closed upstream); ground power 433 W is a launch prerequisite;
  R-ENV-7 is exported as env.R_ENV_7 / env.OPERATING_LIMITS / env.R_ENV7_BAND_C for `ops`; pd states the requirement in clear air: True (A-24).

==============================================================================
11. REQUIREMENTS THIS FILE ISSUES — the tests that replace the assumptions
==============================================================================
  R-ENV-1  GROUND POWER. Launch on the Si-anode baseline from a soak below -20 C requires an umbilical: 423 W for 30 min (212 Wh) from the -40 C ground soak (pd.DT_COLD_GROUND), plus 9.2 W holding the unpowered turret at -32 C before power-on: 433 W on the umbilical. The pack shall not be discharged below +5 C.
  R-ENV-2  COLD CHAMBER. Aircraft soaked 12 h at -40 C; warm-up to +5 C (coldest cell NTC) within 36 min at <= 466 W; then, with a fan giving h >= 38 W/m^2 K on the pod at -40 C, the film holds +5 +/- 2 C at <= 4 W mean (the model's 3 W + 25%). Cell capacity at 0.2 C measured at +5 C: >= 90% of +25 C.
  R-ENV-3  CRYOCOOLER GROUND COOL-DOWN at +50 C only with forced air or shade: rejector <= +71 C measured through a 60 W cool-down in a +50 C chamber; cool-down to 80 K in <= 9 min.
  R-ENV-4  GIMBAL GREASE pour point <= -60 C; bearing torque at -32 C <= 3 x the +20 C value, measured; stabilisation holds spec at -40 C ambient with the turret heater on.
  R-ENV-5  SERVOS rated to -40 C: after a 12 h soak, no-load rate >= 80% and stall torque >= 90% of +20 C, on every axis.
  R-ENV-6  STARLINK cold radome box 2 mm PE foam: dish >= -25 C after 30 min at -46 C in a 20 m/s stream; RF loss <= 0.1 dB; box REMOVED above a +30 C cruise ambient.
  R-ENV-7  ICING OPERATING LIMIT (ops owns, fcs enforces): no flight in visible moisture at 0 to -20 C static air temperature; the on-station requirement is stated IN CLEAR AIR; exit within 15 min; speed floor 1.3 x Vs_iced (22.8 m/s TAS at full penalty); the probe and the window heated. ICING TUNNEL: a wing section at LWC 0.5 g/m^3, MVD 20 um, -10 C, 20 m/s for 20 min: accretion <= 176 g/m of span, C_Lmax loss <= 30%.
  R-ENV-8  HOT SOAK: shaded before launch; BMS launch gate at pack <= +45 C; the pack ends a hot sortie <= 61 C (model 56 C + 5) on the coldest NTC, measured on the first hot-day flight.
  R-ENV-9  DUST: window transmission measured before and after each Sahel sortie; the loss is `isr`'s NIIRS input.
  R-ENV-10 PITOT heat 14 W dry-probe capability, proven in the icing tunnel with the section of R-ENV-7.
  R-ENV-11 AVIONICS BAY COLD (Jetson -25 C, Cube -10 C floors; RISK: the rev 7 bay is a model, the module datasheet DS-11105 is unread). Foam box 5 mm (UA 0.25 W/K), film 22 g on the inside faces. COLD CHAMBER: both parts soaked 12 h at -40 C, film on the umbilical 20 W max: the Cube's case reaches -5 C (bay NTC) within 36 min and the Jetson boots clean; then, powered (20 W), with the box in still air held at -39 C (the colder pod air), bay air >= -5 C with the heater OFF and <= +50 C for 2 h. A bay NTC thermostat holds the floor in the Jetson-down fault (4 W).
  R-ENV-12 AVIONICS BAY HOT (DOES NOT CLOSE in this file). The closed bay reaches +112 C air in the +50 C day's cruise against the Cube's +55 C: a switched path of >= 1.16 W/K when the bay air passes +45 C (louvre, fan or strap to the skin), or the foam box becomes a cold-theatre kit like the Starlink box. Acceptance: bay air <= +50 C in a +50 C chamber at cruise flow, powered.

==============================================================================
UPSTREAM FINDING
==============================================================================
  1. fischer26e_pd.py HOTEL_ITEMS carries 'pitot heat idle' inside a 5 W line; in icing the probe draws 14 W. The hotel is 183 W in clear air only.
  2. fischer26e_pd.py sensitivity row 'hotel 160 W (cryocooler at -40 C)': the cooler draws -9 W at -40 C on this
     model; the +-23 W the row explores is the right order for the arctic corner but the wrong item (section 8 gives +43 W at the adopted corner, all of it heaters).

  selfcheck: 146 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * H_IN_NAT 5 W/m^2 K internal films, EPS_SKIN 0.90, sky 20 K below ambient, 0.80 pi D L pod wetted area
      the lumped network's films; Incropera ch. 9 bands; the pod's wetted area is layer 1's own construction.
  * R_COLD_FACTOR 1.8 (cell resistance at +5 C), CP_CELL 1000 J/kg K, cell-block k ~1 W/m K (Biot)
      no cold data on the Si-anode cell exists; R-PD-CELL / R-ENV-2 measure it.
  * K_FOAM 0.035 / RHO_FOAM 35 (install's), K_AEROGEL 0.018 / 150 kg/m^3, film 0.30 kg/m^2, film limit 0.5 W/cm^2
      class figures for closed-cell foam, silica-aerogel blanket and polyimide film heaters.
  * WARMUP_TARGET 30 min, RATE_MAX 2 K/min, HOLD_UNPOWERED 5 min, T_SET +5 C
      operating decisions and layer 1's R-PD-PACK-T floor; each is written as a decision.
  * Cryocooler: 80 K cold end, eta 0.10 Carnot, rejector +15 K, 60% parasitic, 6 min cool-down at +20 C, lift cap 4x, -40/+71 C
      a rotary-Stirling class calibrated to layer 1's 25 W; the cooler is quote-only.
  * Turret electronics -32/+49 C, eps 0.85; gimbal friction 30% of 10 W at 10 rpm; greases on two-point Walther fits
      class figures; the gimbal is quote-only (R-PD-GIMBAL-G).
  * Starlink Mini -30/+50 C (spec), adiabatic underside, PE foam tan d 2e-4 / eps_r 1.05, skin 0.25 kg/m^2
      the terminal's spec and radome class figures.
  * Pitot 6 x 60 mm, surface +20 C, 1 W idle; recovery factor 0.98
      a small-UAV heated-probe class.
  * Icing: App. C continuous max 0.5 g/m^3 / 20 um at -10 C (CITED), rime 700 kg/m^3, LE r/c 0.015, cloud fraction 0.30, exposure 20 min, full penalty at 1% chord, C_Lmax -10..-30% / CD0 +20..+100% (review band)
      the envelope is cited; the SD7062 nose radius, the climatology, the exposure and the penalty band are stated.
  * Anti-ice wrap 16% chord at +5 C running wet
      the sizing rule for a system the aircraft cannot carry.
  * Hot day: 1000 W/m^2, alpha 0.35 (band 0.2-0.9), soak start +25 C, launch gate +45 C, T_CELL_MAX 60 C (install's)
      a Sahel noon and the cell's allowable; the gate is this file's decision.
  * Dust: 0.2 mg/m^3 haze / 1 mg/m^3 storm, 20 um quartz, 80 mm window, 30% into the stream, monolayer obscuration
      harmattan class figures; the obscuration is a geometric upper bound.
  * Mass rows: heated probe 40 g vs 15 g bare, window heater 20 g, turret film 30 g, controller 60 g
      class figures for the always-fitted items.
  * Avionics bay (rev 7): margin 5 K, 10 mm clearance, foam wall at the pack's 5 mm sweep minimum, parts cp 900 J/kg K, parts eps 0.80, warm-up in the pack's 30 min at the pack's 2 K/min ceiling, soak air as the sink, outside film = H_IN_NAT, parts at pd's 0.25 + 0.20 kg
      the sizing inputs; floors, ceiling and part dimensions are CITED to research/Fischer26E - Research R6 Component Specs.md (the module datasheet was not read).
  * R-ENV-7 band 0 to -20 C static in visible moisture; heater-row convergence band 10 g
      the operating limit is a decision on the App. C envelope, not a climatology; the band is a resolution choice.

==============================================================================
NOT IN THIS MODULE
==============================================================================
  - a conjugate-heat-transfer solution of the pod (this is a two-node network)
  - an ice-accretion code: the shapes, the horn/glaze regime, the propeller
  - the cell's electrochemistry at +5 C: capacity, resistance, plating risk on charge (R-PD-CELL)
  - the ESC's own thermal case (install's), the motor's (install's), the harness (sys's)
  - the ops procedures the requirements imply: the umbilical, the shade, the blower, the cloud rule

```
