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

*Source page:* `/chapters/fischer26e-environment.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-ENV

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The pack as a lumped capacitance in the pod at the cold corners, the heater film it needs and the on-station time WITH that heater; the cryocooler, the turret, its bearing grease, the servos and the Starlink Mini at −40 °C; the pitot probe and the wing in FAR 25 Appendix C icing; the +50 °C Sahel soak, the pack's allowable and dust on the window; and every corner of the envelope with its environmental load against the 1.5 h requirement on layer 1's adopted cold corner — -40 °C static at the station altitude in flight, -40 °C at the field for the ground soak (revision 3, A-25); rev 2's ISA-55 reading survives as a sensitivity. The icing limit R-ENV-7 is exported as data (`env.R_ENV_7`, `env.OPERATING_LIMITS`, `env.R_ENV7_BAND_C`) for `ops`; layer 1 states the requirement in clear air (A-24). Computed by `fischer26e_env.py`, which imports layers 1–2 and the `install` module (found); this page is generated from it. Closes R-PD-PACK-T and R-PD-SL-T.

> **KEY TAKEAWAY:** On the re-sized 61.57 kg aircraft and its 1.5 h requirement, the cold corner is now **defined by layer 1**: -40 °C static air at the 3,700 m station in flight (`pd.DT_COLD`, ISA-30.95), -40 °C at the 500 m field for the ground soak (`pd.DT_COLD_GROUND`). Layer 1's arctic figure of 1.71 h, printed without the heater energy, becomes **1.62 h** (met, +0.12 h) once the pack film (5.7 W), the turret hold heater (8.9 W), the heated probe, the grease drag and the cold I²R — **43.8 W** in all — are charged. The mountain station in the same air (-46 °C at 4,700 m, 80.4 W) holds **1.50 h** (**fails**): layer 1 withdraws that case or accepts it. Rev 2's ISA-55 reading is kept only as a sensitivity (1.45 h). On the ground the Si-anode baseline **cannot self-heat from -40 °C** (rated to -20 °C) and the turret electronics are rated to -32 °C: **ground power of 391 W** (382 W pack film for 30 min + 9.2 W turret pre-heat) is a launch prerequisite, and the foam is **volume-limited to 5 mm** by the bay's width. The Starlink Mini fails its -30 °C rating bare at the cold corner and is held by a 2 mm foam radome on its own 30 W — a kit item that cooks it at 46 °C on the Sahel cruise. **Icing**: 6.5 kg/h of rime reaches 1 % chord in 15 min, the clean cruise's 1.3 V_s margin collapses to 1.14 V_s,iced, and the station falls to **1.03 h**; layer 1 states the requirement in clear air, so that is the published consequence of an inadvertent entry, not a failure of the requirement. Wing anti-ice would need 950 W — 75% of cruise power — so the aircraft carries an operating limit instead, **R-ENV-7**: no flight in visible moisture at 0 to -20 C static air temperature; the on-station requirement is stated IN CLEAR AIR; `ops` owns it and `fcs` enforces the 22.8 m/s TAS iced speed floor. 2 of 7 clear-air corners are below 1.5 h with the environment charged (1,500 m field, ISA+35 (hot and high), 1,500 m field, ISA-30.9 (arctic mountain)); on the P45B fallback none exceed 0.32 h. The heater row re-derives to 0.135 kg against layer 1's 0.135 kg snapshot (converged). The hot day is a ground-handling case: the cryocooler cannot be cooled down static at +50 °C (turret 90 °C, rejector 105 °C against 71), and the sunlit pack reaches its 45 °C launch gate in 3.4 h.

### Revision 3: the adopted cold corner and the icing limit

| case, with the environment charged | on station h | vs 1.5 h | verdict |
|---|---:|---:|---|
| adopted corner: -40 °C static at 3,700 m, 500 m field | 1.62 | +0.12 | met |
| mountain station in the same air: -46 °C at 4,700 m | 1.50 | -0.00 | **fails** |
| iced, -10 °C in cloud | 1.02 | -0.48 | consequence — the requirement is in clear air |
| sensitivity: rev-2 ISA-55, 500 m field | 1.45 | -0.05 | not a verdict |
| sensitivity: rev-2 ISA-55, 1,500 m field | 1.35 | -0.15 | not a verdict |

Heater powers on station at the adopted corner (on the bus):

| item | W |
|---|---:|
| pack heater film | 5.7 |
| pack I^2R rise at +5 C | 10.7 |
| cryocooler input over table | 0.0 |
| turret hold heater | 8.9 |
| gimbal bearing drag (low-T grease) | 6.9 |
| pitot heat (dry probe) | 11.6 |
| **total** | **43.8** |

Ground-power prerequisite from the -40 °C soak: **yes** — 391 W on the umbilical (R-ENV-1).

R-ENV-7 as `ops` imports it: band 0 to -20 °C static in visible moisture; exit within 15 min; iced speed floor 22.8 m/s TAS (18.9 EAS); plan 1.03 h after an entry. Layer 1 states the requirement in clear air (A-24): the iced figure is its published consequence.

### 1. The pack in the cold

A two-node network: cells → foam → enclosure film → pod air → shell film → skin → forced plate over the pod + radiation → ambient. Pack 316 × 181 × 153 mm, 0.266 m² of faces, 14.7 kJ/K (install (built geometry, heat capacity, self-heating)); Biot number 0.38. Self-heating 13.4 W at cruise and 103.6 W in the climb at +25 °C, ×1.8 at the +5 °C floor (assumed); the climb's own I²R exceeds the loss, so the heater energy in the climb is zero and the pack warms.

| foam mm | film on station W | mission heater Wh | as pack kg | foam kg | total kg | fits the bay |
|---:|---:|---:|---:|---:|---:|---|
| 5 | 5.7 | 15 | 0.053 | 0.047 | 0.099 | yes |
| 10 | 0.0 | 4 | 0.013 | 0.093 | 0.106 | no |
| 15 | 0.0 | 3 | 0.010 | 0.140 | 0.150 | no |
| 20 | 0.0 | 2 | 0.008 | 0.186 | 0.195 | no |
| 25 | 0.0 | 2 | 0.007 | 0.233 | 0.240 | no |
| 30 | 0.0 | 2 | 0.006 | 0.280 | 0.286 | no |
| 35 | 0.0 | 2 | 0.006 | 0.326 | 0.332 | no |
| 40 | 0.0 | 1 | 0.005 | 0.373 | 0.378 | no |

The mass optimum is at 5 mm; the bay allows **5 mm** (block 181 mm wide in a 184 mm bay), so the insulation is volume-limited: UA 0.777 W/K, time constant 5.2 h. An aerogel blanket at the same thickness gives 4 Wh and 0.213 kg total against the foam's 0.099 kg. Warm-up from the -40 °C ground soak (`pd.DT_COLD_GROUND`) in 30 min needs a **382 W** film (0.14 W/cm², 191 Wh from the umbilical, peak 1.56 K/min against a 2 K/min ceiling); once warm the static hold costs 30.0 W and 5 min unpowered on the rail costs 0.61 K.

| cold case | ambient °C | film on station W | heater Wh, mission | layer 1, no heater h | **with heater h** | P45B, same basis h |
|---|---:|---:|---:|---:|---:|---:|
| arctic, adopted corner: 500 m field, -40 C at 3,700 m | -40 | 5.7 | 15 | 1.71 | 1.67 | 0.34 |
| arctic mountain: 1,500 m field, same air (ISA-30.9) | -46 | 10.3 | 22 | 1.64 | 1.60 | 0.33 |
| SENSITIVITY rev-2 ISA-55: 500 m field | -64 | 22.8 | 48 | 1.81 | 1.74 | 0.34 |
| SENSITIVITY rev-2 ISA-55: 1,500 m field | -71 | 27.3 | 55 | 1.74 | 1.66 | 0.33 |

The on-station time with the heater is `pd.endurance_at(hotel=…)` with the station-phase environmental load added to the hotel; the P45B column is layer 1's same-mass fallback pack on the same construction. Neither cell publishes its 0.2 C capacity at +5 °C; R-ENV-2 measures it.

### 2. Cryocooler, turret, grease, servos

The cooler is a Carnot-fraction machine (η 0.10, 80 K cold end, rejector ambient +15 K) calibrated to layer 1's 25 W at +20 °C: cold load 0.88 W, of which 60% parasitic.

| ambient °C | rejector °C | cold load W | COP | input W | vs table W | cool-down min |
|---:|---:|---:|---:|---:|---:|---:|
| -40 | -25 | 0.74 | 0.048 | 15.5 | -9.5 | 4.0 |
| +20 | +35 | 0.88 | 0.035 | 25.0 | +0.0 | 6.0 |
| +50 | +65 | 0.95 | 0.031 | 30.5 | +5.5 | 7.2 |

At cold the cooler draws less and cools faster; the cold costs are heaters. The turret (262 mm, 55% in the stream) sits at -34 °C on its own 31 W at the adopted -40 °C corner against its -32 °C class rating: a **8.9 W hold heater** (39.6 W at the mountain station; the rev-2 ISA-55 sensitivity would need 129 W). Soaked unpowered at -40 °C on the ground it is pre-heated to its rating on 9.2 W before power-on. Static at +50 °C a 60 W cool-down puts the turret at 90 °C — R-ENV-3, forced air or shade. Bearing grease by Walther/Palmgren at 10 rpm: a general lithium grease is 143× its warm torque at −40 °C and the axis stalls; the adopted low-temperature synthetic, ISO VG 15 ester base costs 6.9 W with the turret held at -32 °C (R-ENV-4). Servos: the -10 °C class will not do on the booms; R-ENV-5 asks for -40 °C-rated units, chamber-proven.

### 3. Starlink Mini — R-PD-SL-T

Bare on the dorsal fairing at cruise speed the terminal's own 30 W holds it only 8 K above the -40 °C station air, below its -30 °C rating at the cold corner. A **2 mm closed-cell PE foam radome** over the top and edges (0.038 kg, 0.0004 dB RF loss) holds it above -25 °C at the coldest adopted station (-46 °C) with no heater and no power. It is a kit item: boxed on the ISA+35 cruise the dish sits at 46 °C against its +50 °C limit, and the box comes off above a 30 °C cruise ambient (R-ENV-6).

### 4. Icing

FAR 25 Appendix C continuous maximum at -10 °C (LWC 0.5 g/m³, MVD 20 µm), collection by the Finstad/Langmuir–Blodgett cylinder correlation on each body's leading-edge diameter at 20.0 m/s:

| body | LE diameter mm | collection E | catch g/h |
|---|---:|---:|---:|
| wing leading edge | 20.6 | 0.54 | 2667 |
| h-tail leading edge | 10.9 | 0.70 | 450 |
| fins (2) leading edges | 12.7 | 0.67 | 419 |
| tail booms (2) | 50.0 | 0.30 | 2218 |
| masts (6) | 12.0 | 0.68 | 532 |
| mast gimbal pods (2) | 70.0 | 0.21 | 75 |
| pod nose | 265.4 | 0.01 | 16 |
| Starlink fairing | 96.2 | 0.14 | 127 |
| dome mast | 120.0 | 0.10 | 34 |
| turret (exposed cap) | 262.0 | 0.01 | 10 |
| **total** | | | **6,548** |

Rime on the wing LE grows 0.46 mm/min and reaches 1 % chord in **14.8 min**; after the stated 20 min the aircraft carries 2.18 kg of ice. With the adopted mid-band penalty (C_Lmax −20%, CD0 +60%) the stall speed rises from 15.39 to 17.51 m/s, the clean cruise is 1.14 V_s,iced — the 1.3 margin is gone — and holding 1.3 V_s,iced (22.77 m/s TAS) costs 1,956 W against 1,256 W clean: **1.03 h on station** (1.33–0.78 h across the band). Running-wet anti-ice on the wing and tail leading edges needs 950 W (75% of cruise); evaporative 3,405 W. The aircraft cannot carry it. **R-ENV-7**: no flight in visible moisture at 0 to -20 C static air temperature; the on-station requirement is stated IN CLEAR AIR, exit within 15 min, speed floor 1.3 V_s,iced; the probe (14 W dry) and the window are heated. Total air temperature at cruise is 0.20 K above static: no ram heating to lean on.

### 5. Hot day

ISA+35: +50 °C at sea level, 26 °C at 3,700 m; density-altitude endurance is layer 1's (1.50 h, 1.43 h hot-and-high). With 1000 W/m² on a skin of absorptivity 0.35 the static pod air reaches 67 °C and the pack (τ 5.2 h) reaches the +45 °C launch gate in 3.4 h and the cell's +60 °C limit in 9.4 h; from the gate a sortie peaks at 56.2 °C (R-ENV-8: shade, and a BMS gate). The ESC's hot-day derate is `install`'s and is cited in the listing. Dust on the 80 mm window: 0.26 mg/cm² over a 2 h haze sortie, a monolayer obscuration of 7% as an upper bound (R-ENV-9).

### 6. The corners

| corner | °C | env load W | layer 1 h | **with env h** | P45B h | vs 1.5 h |
|---|---:|---:|---:|---:|---:|---|
| design, 500 m field, ISA | -9 | 16.3 | 1.60 | **1.57** | 0.32 | met |
| sea-level field, ISA | -6 | 15.7 | 1.63 | **1.60** | 0.32 | met |
| 1,500 m mountain field, ISA | -16 | 17.6 | 1.54 | **1.51** | 0.32 | met |
| 500 m field, ISA+35 (Sahel) | +26 | 1.1 | 1.50 | **1.50** | 0.32 | met |
| 1,500 m field, ISA+35 (hot and high) | +19 | 0.0 | 1.43 | **1.43** | 0.31 | FAILED |
| 500 m field, -40 C at 3,700 m (arctic, adopted corner) | -40 | 43.8 | 1.71 | **1.62** | 0.31 | met |
| 1,500 m field, ISA-30.9 (arctic mountain) | -46 | 80.4 | 1.64 | **1.50** | 0.29 | FAILED |
| 500 m field, -10 C at 3,700 m, in cloud (icing) | -10 | 23.7 | 1.61 | **1.02** | 0.32 | in cloud — outside the clear-air requirement — iced 1.02 h |
| 500 m field, ISA-55 (SENSITIVITY: rev-2 reading) | -64 | 185.9 | 1.81 | **1.45** | 0.22 | sensitivity |
| 1,500 m field, ISA-55 (SENSITIVITY: rev-2 reading) | -71 | 217.4 | 1.74 | **1.35** | 0.19 | sensitivity |

The cryocooler's saving at cold is not banked (its 25 W is a table figure); only an excess over the table is charged.

### 7. Mass against layer 1's heater row

| item | kg | basis |
|---|---:|---|
| pack heater film (install's kg/m^2 x area) | +0.080 | in install's pack module row |
| pack foam, adopted thickness less install's 5 mm | +0.000 | delta on install's foam row |
| heated pitot probe less a bare probe | +0.025 | class figure |
| turret window heater | +0.020 | class figure |
| turret base heater film | +0.030 | class figure |
| heater controller, sensors, wiring | +0.060 | ASSUMED |
| Starlink cold radome box (cold-climate kit) | +0.038 | computed foam + skin |

Always-fitted 0.215 kg against layer 1's 0.135 kg row (0.080 kg); the pack film and foam sit in `install`'s pack module, so `mass` takes -0.000 kg on the heater row and 0.000 kg on the foam row. The Starlink box (0.038 kg) is fitted per theatre.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 3 `env`: COLD SOAK, HOT DAY, ICING, THE HEATER ENERGY
==============================================================================

  aircraft 61.57 kg, cruise 20.05 m/s TAS at 3,700 m (16.65 EAS), hotel 132 W, 1.5 h required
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
    arctic mountain: 1,500 m field, same air (ISA-30.9)         -46.5 C  rho 0.864  V 19.83 m/s
    SENSITIVITY rev-2 ISA-55: 500 m field                       -64.1 C  rho 1.068  V 17.84 m/s
    SENSITIVITY rev-2 ISA-55: 1,500 m field                     -70.6 C  rho 0.967  V 18.75 m/s
  rev 1-2's ISA-55 at every altitude (-55 C pod air) would ask 4.0x the
  adopted corner's station film; it sizes nothing here.
  total air temperature at cruise: M 0.062, kinetic rise 0.20 K — the probes and the
  skin see the static temperature; there is no ram heating to lean on.

==============================================================================
2. THE PACK THERMAL NETWORK — cold soak
==============================================================================
  pack block 316 x 181 x 153 mm, 0.266 m^2 of faces, C 14.7 kJ/K (1096 J/kg K of cells)
  pod 2.76 m x 0.265 m, wetted 1.841 m^2 (0.80 pi D L, layer 1's construction)
  network: cells -> foam (k 0.035 W/m K) -> enclosure film (5 W/m^2 K, ASSUMED) -> pod air
           -> shell film (5) -> skin -> forced plate over the pod + radiation (eps 0.90) -> ambient
  Biot number of the cell block (h 5, half-height, k ~1 W/m K): 0.38 — lumped is fair (< 0.1 strictly, < 0.4 to a few K)
  internal dissipation in the pod air: Jetson 15 + FC 5 + servo/BMS 5 = 25 W (the rest of the hotel is outside the pod)
  self-heating: I^2R 13.4 W at cruise, 103.6 W in climb at +25 C; x1.8 at +5 C (ASSUMED) = 24.0 / 186.5 W
     the extra 10.7 W of cold I^2R at cruise is charged to the bus as an environmental load

  2a. INSULATION TRADE at the adopted corner (heater energy weighs 3.64 g/Wh at the pack's usable density)
   foam mm  UA W/K  P_st W E_mission Wh as pack kg foam kg total kg fits bay t_station h
         5   0.777     5.7           15      0.053   0.047    0.099      yes        1.67
        10   0.548     0.0            4      0.013   0.093    0.106       NO        1.69
        15   0.424     0.0            3      0.010   0.140    0.150       NO        1.69
        20   0.345     0.0            2      0.008   0.186    0.195       NO        1.69
        25   0.291     0.0            2      0.007   0.233    0.240       NO        1.69
        30   0.252     0.0            2      0.006   0.280    0.286       NO        1.69
        35   0.222     0.0            2      0.006   0.326    0.332       NO        1.69
        40   0.198     0.0            1      0.005   0.373    0.378       NO        1.69
  least total mass at 5 mm; the bay allows 5 mm: the block is 181 mm wide in a 184 mm bay,
  so the insulation is VOLUME-LIMITED, not mass-optimised. ADOPTED 5 mm foam: UA 0.777 W/K, tau 5.2 h.
  install carries 5 mm, which fits the bay.
  aerogel blanket at the same 5 mm (k 0.018, 150 kg/m^3): mission heater 4 Wh, 0.200 kg blanket, total 0.213 kg vs foam 0.099 kg -> foam is lighter overall

  2b. WARM-UP FROM THE -40 C GROUND SOAK (pd.DT_COLD_GROUND), static at the 500 m field, on the umbilical
  film power for +5 C in 30 min: 382 W = 0.143 W/cm^2 (29% of a polyimide film's 0.5 W/cm^2)
     energy 191 Wh from GROUND POWER, of which 8 Wh leaks; peak rate 1.56 K/min against a 2.0 K/min ceiling -> MET
     the adiabatic power at the rate ceiling is 489 W; the film is sized by the window, not the rate
  R-ENV-1: the Si-anode baseline is rated to discharge at -20 C and CANNOT self-heat from
     -40 C; the P45B (-40 C) can. Ground power at the rail is a launch
     prerequisite on the baseline cell, not a convenience: 382 W for 30 min.
     The turret soaks with it: its electronics are rated -32 C, so it is held there UNPOWERED on
     9.2 W of base film before power-on; the umbilical carries 391 W together (a PREREQUISITE).
  once warm, static hold at -40 C on the umbilical: 30.0 W; 5 min unpowered before launch costs 0.61 K

  2c. THE MISSION HEATER ENERGY AND THE ON-STATION TIME WITH IT (pd.endurance_at(hotel=...))
  case                                                 P_st W  E_cl  E_st  E_de E_tot Wh no-htr h  with h  P45B h
  arctic, adopted corner: 500 m field, -40 C at 3,700     5.7     0    10     5       15     1.71    1.67    0.34
  arctic mountain: 1,500 m field, same air (ISA-30.9)    10.3     0    16     6       22     1.64    1.60    0.33
  SENSITIVITY rev-2 ISA-55: 500 m field                  22.8     0    40     9       48     1.81    1.74    0.34
  SENSITIVITY rev-2 ISA-55: 1,500 m field                27.3     0    45    10       55     1.74    1.66    0.33
  climb heater energy is zero: the climb current's I^2R (186 W) exceeds the loss through
  0.78 W/K; the pack WARMS in the climb. On station the film runs 5.7 W at the adopted
  corner (pod air -33 C, skin -39 C, h_ext 38 W/m^2 K).
  The pack heater ALONE costs 0.03 h of the 1.71 h layer 1 prints without it;
  section 8 adds the turret, the probe and the cold I^2R and gives the corner 1.62 h.
  P45B on the same basis (same +5 C floor, same-mass pack, R 11.3 mOhm): R-PD-CELL's 0.34 h ISA figure, less the heater.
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
  arctic mountain: 1,500 m field, same air (ISA-30.9    -46  30.3   -40.2     39.6     -25  OK
  SENSITIVITY rev-2 ISA-55: 500 m field                 -64  28.0   -58.3    129.2     -43  OK
  SENSITIVITY rev-2 ISA-55: 1,500 m field               -71  27.2   -64.8    154.8     -50  OK
  hot day cruise, ISA+35 at 3,700 m                     +26  41.9   +33.6      0.0     +49  OK
  static on the rail, +50 C, steady                     +50  46.5   +75.6      0.0     +91  FAILED: above 71 C
  static on the rail, +50 C, COOL-DOWN 60 W             +50  75.9   +89.5      0.0    +105  FAILED: above 71 C
  ground soak -40 C at the field, cool-down             -40  75.7   +11.6      0.0     +27  OK
  at the adopted corner (-40 C at station) the turret sits at -34 C on its own 31 W: a 8.9 W hold heater;
  39.6 W at the mountain station (-46 C); the rev-2 ISA-55 sensitivity would need 129.2 W.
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
  wing leading edge              20.6   6.67   2.59  0.54       2667  LE cylinder at the MAC radius
  h-tail leading edge            10.9   1.63   4.90  0.70        450  tail chord
  fins (2) leading edges         12.7   1.36   4.19  0.67        419  fin chord
  tail booms (2)                 50.0   4.11   1.07  0.30       2218  cylinders
  masts (6)                      12.0   1.80   4.45  0.68        532  bare cylinders
  mast gimbal pods (2)           70.0   0.14   0.76  0.21         75  as a cylinder of their diameter
  pod nose                      265.4   0.27   0.20  0.01         16  blunt body, as a cylinder
  Starlink fairing               96.2   0.26   0.55  0.14        127  fairing depth
  dome mast                     120.0   0.08   0.44  0.10         34  cylinder
  turret (exposed cap)          262.0   0.14   0.20  0.01         10  sphere as a cylinder
  TOTAL                                                         6548 g/h  (intermittent max: 28810 g/h)
  wing LE (20.6 mm, r/c 0.015): rime at 700 kg/m^3 grows 0.46 mm/min; 1% chord (6.9 mm) in 14.8 min
  after 20 min: 2.18 kg of ice (3.5% of MTOW), 9.3 mm on the LE, penalty fraction 1.00
  penalty band (Bragg et al. 2005 review, rime/roughness; ASSUMED reading): C_Lmax -10%..-30%, CD0 +20%..+100%; adopted -20% / +60%
  iced: C_Lmax 1.080 (clean 1.350), Vs 17.51 m/s (clean 15.39) at 63.76 kg;
     the clean cruise 20.01 m/s is 1.14 Vs_iced — the 1.3 margin is GONE; 1.3 Vs_iced = 22.77 m/s TAS (18.95 EAS, V_Cmax 21.65)
     power at 1.3 Vs_iced 1956 W vs clean 1256 W (+56%); on-station 1.03 h iced vs 1.61 h clean
     across the band: 1.33 h (light) .. 0.78 h (heavy); at the heavy edge the margin at the clean speed is 1.07 Vs_iced

  CAN IT CARRY A DE-ICING SYSTEM? Wing + tail LE wrap 16% chord = 0.90 m^2, h 43 W/m^2 K:
     running-wet anti-ice at +5 C: water 369 + convection 580 = 950 W = 75% of the 1258 W cruise
     evaporative (dry) anti-ice: 3405 W = 2.7x cruise; mats 0.27 kg at 0.30 kg/m^2
     with running-wet anti-ice on for the station: 0.61 h. NO. The aircraft cannot carry wing de-icing.
  OPERATING LIMIT (R-ENV-7, exported as env.R_ENV_7 for `ops`): no flight in visible moisture between 0 and -20 C. An inadvertent entry is
  exited within 15 min (1% chord), the autopilot holds 1.3 x the ICED stall speed (22.8 m/s TAS at full penalty)
  and the sortie is planned on 1.03 h, not 1.61: -0.47 h against the 1.5 h figure (it does not hold iced).
  THE REQUIREMENT IS QUALIFIED (A-24): layer 1 states 1.5 h on station IN CLEAR AIR (R-ENV-7 / R-OPS-16).
  The iced 1.03 h is the published CONSEQUENCE of an inadvertent entry, not a verdict on the requirement:
  over Nordic terrain in the cold season 30% of station time is in cloud as this file assumes it, and
  those sorties are NOT 1.5 h sorties — the operator plans them on 1.03 h.
  What IS protected: the probe (14 W), the turret window (heated, 20 g), the radome by its own 30 W.
  Unprotected and unmodelled: the propeller blades (thrust loss and imbalance — a whirl-rig case for `prop`).

==============================================================================
7. THE HOT DAY — +50 C, SAHEL
==============================================================================
  the +50 C day is ISA+35: +50 C at sea level, +47 C at the field, +26 C at 3,700 m
  density altitude at the field 1,677 m; layer 1 gives the corner 1.50 h and the hot-and-high 1.43 h (CITED, layer 1)
  solar 1000 W/m^2 on the projected side, absorptivity 0.35 (light grey, ASSUMED; band 0.2-0.9):
                                                skin C  h W/m2K pod air C
  static on the rail, +50 C, natural convection   +64.4     10.6     +67.1
     same, dark skin alpha 0.9                   +80.4     12.2     +83.1
     same, white skin alpha 0.2                  +59.3     10.0     +62.0
  in flight at 3,700 m, +26 C, 21.3 m/s          +30.0     37.9     +32.7
  PACK SOAK in the sunlit pod (air +67 C), from +25 C, tau 5.2 h: +32 C after 1 h, +47 C after 4 h;
     reaches the +45 C launch gate in 3.4 h and the cell's +60 C limit in 9.4 h
  MISSION from the gate: climb self-heat 104 W takes the pack to +56.2 C; on station (pod air +33 C,
     self-heat 13.4 W) it ends at +54.6 C; peak +56.2 C against +60 C -> MET
  the insulation that saves the arctic case makes the pack a 5.2 h thermal island: it neither cools in flight
  nor heats much. R-ENV-8: the aircraft is shaded before launch and the BMS gates launch at <= +45 C.

  ESC (from install): worst flight case '4,700 m at +50 C (the brief's corner)' derates to 73.3 A of 81; static on the rail at +50 C
     the junction reaches 160 C (limit 110) — NOT met; full-power static dwell 170 s (install's figures, cited)
  cryocooler at the hot cruise: input 26.1 W (+1.1), turret +34 C, rejector +49 C of +71 -> OK; electronics limit +49 C -> OK
  static at +50 C the turret is section 3's failure: cool-down needs forced air (R-ENV-3).

  DUST on the 80 mm turret window (collection 0.40 for 20 um quartz at 20.0 m/s, window into the stream 30% of the time):
     haze 0.2 mg/m^3 for 2 h: 0.26 mg/cm^2, monolayer obscuration 7% of the aperture
     a dust-storm hour at 1 mg/m^3: 0.86 mg/cm^2, 24%
  the geometric monolayer is an upper bound (particles overlap, the MWIR band sees 20 um grains as opaque);
  R-ENV-9: the window is wiped between sorties and the sortie is not flown into a visible dust front;
  `isr` carries the transmission loss against its NIIRS budget.

==============================================================================
8. THE CORNERS — on-station hours WITH the environmental loads, against 1.5 h
==============================================================================
  corner                                                       T C  env W  L1 h  env h P45B h  
  design, 500 m field, ISA                                      -9   16.3  1.60   1.57   0.32  MET
  sea-level field, ISA                                          -6   15.7  1.63   1.60   0.32  MET
  1,500 m mountain field, ISA                                  -16   17.6  1.54   1.51   0.32  MET
  500 m field, ISA+35 (Sahel)                                  +26    1.1  1.50   1.50   0.32  MET
  1,500 m field, ISA+35 (hot and high)                         +19    0.0  1.43   1.43   0.31  FAILED
  500 m field, -40 C at 3,700 m (arctic, adopted corner)       -40   43.8  1.71   1.62   0.31  MET
  1,500 m field, ISA-30.9 (arctic mountain)                    -46   80.4  1.64   1.50   0.29  FAILED
  500 m field, -10 C at 3,700 m, in cloud (icing)              -10   23.7  1.61   1.02   0.32  in cloud: outside the clear-air requirement  iced 1.02 h
  500 m field, ISA-55 (SENSITIVITY: rev-2 reading)             -64  185.9  1.81   1.45   0.22  (sensitivity)
  1,500 m field, ISA-55 (SENSITIVITY: rev-2 reading)           -71  217.4  1.74   1.35   0.19  (sensitivity)
  the environmental load, by item, at the arctic corners and the icing case:
    500 m field, -40 C at 3,700 m (arctic, adopt pack heater film +5.7  pack I^2R rise at +5 C +10.7  cryocooler input over  +0.0  turret hold heater +8.9  gimbal bearing drag +6.9  pitot heat +11.6
    1,500 m field, ISA-30.9 (arctic mountain)    pack heater film +10.3  pack I^2R rise at +5 C +10.7  cryocooler input over  +0.0  turret hold heater +39.6  gimbal bearing drag +6.9  pitot heat +12.9
    500 m field, -10 C at 3,700 m, in cloud (ici pack heater film +0.0  pack I^2R rise at +5 C +10.7  cryocooler input over  +0.0  turret hold heater +0.0  gimbal bearing drag +0.0  pitot heat +13.0

  2 of 7 clear-air corners are below 1.5 h with the environment charged (1,500 m field, ISA+35 (hot and high), 1,500 m field, ISA-30.9 (arctic mountain)); the shortest envelope case is '500 m field, -10 C at 3,700 m, in cloud (icing)' at 1.02 h.
  Layer 1's arctic figure 1.71 h becomes 1.62 h WITH the heaters (-0.09 h); the arctic mountain corner
  1.50 h; the icing sortie 1.02 h. The P45B column is R-PD-CELL's same-mass drop-in on the same basis.
  The hot corners carry almost no environmental load: the hot day is a density-altitude case (layer 1's) and a
  ground-handling case (sections 3 and 7), not a hotel-load case.

  THE ADOPTED COLD CORNER (layer 1, revision 3; A-25): -40 C static at 3,700 m in flight (pd.DT_COLD ISA-30.95),
  -40 C at the 500 m field on the ground (pd.DT_COLD_GROUND ISA-51.75).
  heater powers on station at the corner (W, on the bus):
    pack heater film                                5.7
    pack I^2R rise at +5 C                         10.7
    cryocooler input over table                     0.0
    turret hold heater                              8.9
    gimbal bearing drag (low-T grease)              6.9
    pitot heat (dry probe)                         11.6
    TOTAL environmental hotel                      43.8   (mountain station 80.4 W)
  on station WITH the heaters, against 1.5 h:
    adopted corner, 500 m field (-40 C at station)        1.62 h  +0.12 h  MET
    mountain station, 1,500 m field (-46 C)               1.50 h  -0.00 h  FAILED
    SENSITIVITY rev-2 ISA-55, 500 m field                 1.45 h  -0.05 h  below (not a verdict)
    SENSITIVITY rev-2 ISA-55, 1,500 m field               1.35 h  -0.15 h  below (not a verdict)
  VERDICT (R-PD-PACK-T): the arctic requirement is MET at the adopted corner (+0.12 h);
  the mountain station in the same air is FAILED (-0.00 h) — the operator withdraws the mountain arctic case or accepts it (layer 1's call).
  GROUND POWER PREREQUISITE: YES — pack warm-up 382 W for 30 min (191 Wh) + turret pre-heat
  9.2 W = 391 W on the umbilical from the -40 C soak; the baseline cell is rated to discharge at -20 C, the turret to -32 C.

==============================================================================
9. THE HEATER / ENVIRONMENT MASS — against layer 1's row
==============================================================================
  item                                                              kg  basis
  pack heater film (install's kg/m^2 x area)                    +0.080  in install's pack module row
  pack foam, adopted thickness less install's 5 mm              +0.000  delta on install's foam row
  heated pitot probe less a bare probe                          +0.025  class figure
  turret window heater                                          +0.020  class figure
  turret base heater film                                       +0.030  class figure
  heater controller, sensors, wiring                            +0.060  ASSUMED
  Starlink cold radome box (cold-climate kit)                   +0.038  computed foam + skin
  TOTAL                                                         +0.253
  always fitted 0.215 kg against layer 1's 'heaters (pitot, pack film, gimbal)' 0.135 kg: +0.080 kg
  the pack film (0.080 kg) and the foam are inside install's pack module row, so `mass` must not
  count them twice: the delta this file hands `mass` on the heater row is -0.000 kg (probe, window, turret film, controller)
  and +0.000 kg on install's foam row. The Starlink box (0.038 kg) is a kit item, fitted per theatre.

==============================================================================
10. RE-BASELINE 2 CONVERGENCE — this file's owned numbers on the new aircraft
==============================================================================
  aircraft 61.57 kg, span 6.67 m, pod 2.76 m, 12S18P; requirement 1.5 h
  figure                                                  env       pd    delta  verdict
  heater row (probe, window, turret film, ctrl), kg     0.135    0.135   -0.000  CONVERGED (tol 10 g)
  pack foam vs pd.PACK_WALL_ALLOW per side, mm            5.0     13.0     -8.0  inside the allowance
  on-station hours WITH the environment, against 1.5 h:
    arctic, adopted corner, 500 m field               1.62 h  +0.12 h  MET
    arctic, mountain station, 1,500 m field           1.50 h  -0.00 h  FAILED
    iced (-10 C in cloud, 20 min exposure)            1.02 h  -0.48 h  consequence (req. is clear air)
    SENSITIVITY rev-2 ISA-55, 500 m field             1.45 h  -0.05 h  sensitivity
  cold corner: layer 1's adopted definition (A-25 closed upstream); ground power 391 W is a launch prerequisite;
  R-ENV-7 is exported as env.R_ENV_7 / env.OPERATING_LIMITS / env.R_ENV7_BAND_C for `ops`; pd states the requirement in clear air: True (A-24).

==============================================================================
11. REQUIREMENTS THIS FILE ISSUES — the tests that replace the assumptions
==============================================================================
  R-ENV-1  GROUND POWER. Launch on the Si-anode baseline from a soak below -20 C requires an umbilical: 382 W for 30 min (191 Wh) from the -40 C ground soak (pd.DT_COLD_GROUND), plus 9.2 W holding the unpowered turret at -32 C before power-on: 391 W on the umbilical. The pack shall not be discharged below +5 C.
  R-ENV-2  COLD CHAMBER. Aircraft soaked 12 h at -40 C; warm-up to +5 C (coldest cell NTC) within 36 min at <= 420 W; then, with a fan giving h >= 38 W/m^2 K on the pod at -40 C, the film holds +5 +/- 2 C at <= 7 W mean (the model's 6 W + 25%). Cell capacity at 0.2 C measured at +5 C: >= 90% of +25 C.
  R-ENV-3  CRYOCOOLER GROUND COOL-DOWN at +50 C only with forced air or shade: rejector <= +71 C measured through a 60 W cool-down in a +50 C chamber; cool-down to 80 K in <= 9 min.
  R-ENV-4  GIMBAL GREASE pour point <= -60 C; bearing torque at -32 C <= 3 x the +20 C value, measured; stabilisation holds spec at -40 C ambient with the turret heater on.
  R-ENV-5  SERVOS rated to -40 C: after a 12 h soak, no-load rate >= 80% and stall torque >= 90% of +20 C, on every axis.
  R-ENV-6  STARLINK cold radome box 2 mm PE foam: dish >= -25 C after 30 min at -46 C in a 20 m/s stream; RF loss <= 0.1 dB; box REMOVED above a +30 C cruise ambient.
  R-ENV-7  ICING OPERATING LIMIT (ops owns, fcs enforces): no flight in visible moisture at 0 to -20 C static air temperature; the on-station requirement is stated IN CLEAR AIR; exit within 15 min; speed floor 1.3 x Vs_iced (22.8 m/s TAS at full penalty); the probe and the window heated. ICING TUNNEL: a wing section at LWC 0.5 g/m^3, MVD 20 um, -10 C, 20 m/s for 20 min: accretion <= 173 g/m of span, C_Lmax loss <= 30%.
  R-ENV-8  HOT SOAK: shaded before launch; BMS launch gate at pack <= +45 C; the pack ends a hot sortie <= 61 C (model 56 C + 5) on the coldest NTC, measured on the first hot-day flight.
  R-ENV-9  DUST: window transmission measured before and after each Sahel sortie; the loss is `isr`'s NIIRS input.
  R-ENV-10 PITOT heat 14 W dry-probe capability, proven in the icing tunnel with the section of R-ENV-7.

==============================================================================
UPSTREAM FINDING
==============================================================================
  1. fischer26e_pd.py HOTEL_ITEMS carries 'pitot heat idle' inside a 5 W line; in icing the probe draws 14 W. The hotel is 132 W in clear air only.
  2. fischer26e_pd.py sensitivity row 'hotel 160 W (cryocooler at -40 C)': the cooler draws -9 W at -40 C on this
     model; the +28 W the row explores is the right order for the arctic corner but the wrong item (section 8 gives +44 W at the adopted corner, all of it heaters).

  selfcheck: 121 assertions passed.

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
