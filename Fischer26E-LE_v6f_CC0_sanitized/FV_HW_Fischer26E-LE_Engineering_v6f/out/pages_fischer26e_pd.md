<a id="fischer26e-pd"></a>
<!-- page: /chapters/fischer26e-preliminary-design.html | slug: fischer26e-preliminary-design -->

```yaml
id: "F.E-PD"
title: Fischer 26E — Preliminary Design (Foundation)
cluster: FISCHER26
source: /chapters/fischer26e-preliminary-design.html
depends_on: ["F.7E", "F.1", "F.3"]
related: ["F.M-PD", "F.7LE", "F.7A"]
influences: ["F.7E", "F.E-SD"]
status: reference
trl: 2
```

## Fischer 26E — Preliminary Design (Foundation)

*Source page:* `/chapters/fischer26e-preliminary-design.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-PD

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* The geometry, battery pack, drag polar, weight-and-balance, electric propulsion match and altitude performance the 26E did not previously have. Everything is computed by `fischer26e_pd.py` and this page is generated from it, so the prose cannot drift from the arithmetic.

> **KEY TAKEAWAY:** The 26E's published table — ~29 kg, 3,340 Wh, 16.4 m/s, 4 h at 3,200 m AGL — does not describe an aircraft that can be built, and neither did this file's own first answer. v1 (the package's first revision, preserved in its record) solved a 44.22 kg aircraft for 4 h; its fifteen layer-3 modules composed it at 55.24 kg and showed that, with their build-ups in the loop, the F.7E's 4 h closes only at 150.7 kg, 2.5× this aircraft. The operator set the requirement to **1.5 h** (2.0 h was tried first and grew 58 → 74 → 90 kg without settling), adopted the night-NIIRS-6 turret, and bounded the wing loading by the launcher `ops` designed. Iterated with the composed weight statement until the two agree, the aircraft is **61.57 kg** on a **4.45 m²**, **6.67 m** wing, **2.76 m** pod, with a **15.4 kg** pack (12S18P, 4,230 Wh usable) that holds **1.60 h**, sized to 1.575 h (the requirement + 5%). It needs a motor with 1.32× the U11's power (R-PD-MOTOR), its wing root at 1.300 m to balance (R-PD-CG), and a silicon-anode cell nobody has measured: on the cited −40 °C P45B the 1.5 h mission closes only at **129.1 kg** (2.1× the baseline) (R-PD-CELL). This is a **preliminary design at TRL 2**.

### Why this page exists

The F.7E pages carry an energy table that was solved from a camera-less 22 kg frame and then "grown" to 29 kg to hold the hotel load for four hours. The growth added pack and nothing else. This file starts from the mission and sizes the aircraft as a fixed point of its own mass; in re-baseline 2 every allocation in that loop is replaced by the layer-3 module that owns it, as a CITED snapshot, and the loop is iterated against `mass` until the composed statement and this file agree.

### 1. Requirements (F.7E spec-card)

| Item | Value | Source |
|---|---|---|
| Design point | 3,200 m AGL over 500 m terrain = 3,700 m MSL (σ 0.690) | F.7E; use-case D gives the terrain band |
| Mountain corner | 4,700 m MSL | top of the 500–1,500 m band |
| On station | 1.5 h, cooled camera live | operator decision 2026-09-28 (F.7E: 4 h) |
| Hotel load | 132 W (92 base + 40 cooled block) | F.7E; the 90 W base is decomposed below, ASSUMED |
| Climate | -40 to +50 °C | executive brief |
| Launch | pneumatic rail, 3.00 m stroke, peak ≤ 6.0 g at the 1,500 m ISA+35 corner, release at 1.2 V_s | `ops` (the build page's 2.5 m rail cannot hold the gimbal's g) |
| Recovery | parachute + airbag, sink 5.0 m/s | spec-card: survivable, built to be recovered |
| Payload set | gimbal 3.97 + Starlink 1.10 + 2 mast gimbals 1.20 + dome 0.30 = **6.57 kg** | spec-card items, class masses ASSUMED |

The hotel load, itemised:

| Item | W | Basis |
|---|---|---|
| Starlink Mini terminal, mean draw | 30 | Starlink Mini spec: 25-40 W |
| Jetson Orin NX compute, 15 W mode | 15 | NVIDIA module spec |
| flight controller, GNSS, air data, pitot heat idle | 5 | ASSUMED |
| mast-gimbal RF suite, receive/relay steady | 30 | ASSUMED, F.7A |
| dome mast, standby | 5 | ASSUMED |
| servo quiescent + BMS + telemetry | 5 | ASSUMED |
| cooled-MWIR cryocooler, steady state | 25 | F.7E table |
| gimbal electronics | 5 | F.7E table |
| gimbal stabilisation motors, mean | 10 | F.7E table |
| DC/DC conversion losses and duty cycles (layer-3 correction) | 2 | CITED fischer26e_sys HOTEL_STATION_W 130.95 W, re-baseline 2 pass 1 |

### 2. The fixed point — R-PD-MASS and R-PD-CELL

Wing loading is set by the launcher: the rail `ops` designed (3.00 m stroke) may put at most 6.0 g peak on the turret at its worst corner (1,500 m, ISA+35, ρ 0.940); with `ops`'s peak-to-mean ratio 1.088 that is an exit speed of 17.73 m/s = 1.2 V_s there, so **W/S ≤ 14.11 kg/m²** (v1's build-page rule gave 13.17). The loop solves at 98% of it so the frozen, rounded aircraft stays under it. The mass is then solved: m = empty(S, pack), S = m / (W/S), pack = (climb + 1.575 h + 10% reserve) at m, with the motor sized at constant power loading. The 1.575 h is the 1.5 h requirement plus the operator's 5% design margin (revision 3); the requirement is stated in clear air on an ISA day, and the cold corner is −40 °C static at station altitude (ISA-30.9 K). Cruise flies `prop`'s motor and ESC efficiencies (0.9226 × 0.9803), so this file and `mass` fly one on-station chain (A-48).

| | Baseline cell (Si-anode) | P45B, 1.5 h | P45B, 1.25 h | P45B, 1.00 h |
|---|---:|---:|---:|---:|
| usable Wh/kg (as built) | 274.8 | 171.1 | 171.1 | 171.1 |
| MTOW at the fixed point, kg | **61.25** | 129.05 | 97.72 | 82.98 |
| wing area, m² | 4.428 | 9.330 | 7.065 | 5.999 |
| pack, kg | 15.19 | 49.20 | 33.46 | 26.07 |
| cruise power, W | 1,254 | 2171 | 1751 | 1551 |

**R-PD-CELL**: the baseline is a silicon-anode 21700 class (372 Wh/kg at cell level, manufacturer announcement, quote-only, no published −40 °C rating); the qualification is a cell on the bench, capacity at 0.2 C from +25 to -40 °C, and cycle life. The same bay takes a 12S15P P45B pack at the same mass and gives **0.34 h**.

The frozen aircraft rounds the wing up to the next 0.05 m² and the pack up to whole strings, so it carries 141 Wh of string margin and lands at **61.57 kg**.

### 3. Frozen geometry

| Item | Value | Basis |
|---|---|---|
| Wing area S | 4.450 m² | launcher rule, rounded up (W/S 13.84 ≤ 14.11) |
| Span / aspect ratio | 6.671 m / 10.0 | endurance-biased |
| Root / tip chord | 0.861 / 0.473 m | taper 0.55 |
| MAC | 0.6858 m at y = 1.506 m | computed |
| Airfoil | SD7062, t/c 14%, c_l,max 1.5 | UIUC LSAT vol. 1, Re 3e5–5e5 — the Re this wing flies at |
| Washout / dihedral / incidence | -2.5° / 2.0° / 6.0° | incidence = cruise α at C_L 0.799 |
| Layout | high wing, pod, twin boom, pusher | wing root LE at 1.300 m from the nose, solved for balance (R-PD-CG) |
| Pod | 2.76 m × ⌀0.265 m | root chord + 0.599 m aft of the TE for the recovery bay (`loft`) |
| Horizontal tail | 0.593 m², V_h 0.40, arm 2.057 m | Raymer 6.4, corrected by layer 2 |
| Fins (2) | 0.289 m² each, V_v 0.040 | at the boom ends |
| Propulsion | R-PD-MOTOR: 1.32× the U11's WOT power, 1.57 kg; 32 in pusher, 12S | `prop`'s pair |

### 4. The pack, and whether it fits

12S18P = 216 cells at 43.2 V nominal: 4,977 Wh nominal, **4,230 Wh usable** at 85% DoD, 13.39 kg of cells in a 15.39 kg pack (87.0% cell fraction as `install` builds it), 8.6 L. Cruise draws 29.1 A, 0.25 C. The pod's 1,518 mm bay takes the cells vertical, 8 across, in one layer.

Two hardware limits are written as requirements rather than hidden: the pack is held above +5 °C by its own heater film and that heater's energy is `env`'s (R-PD-PACK-T); and the Starlink Mini is rated to -30 °C against a -40 °C envelope (R-PD-SL-T).

### 5. Drag build-up at the design cruise

At 20.05 m/s TAS, 3,700 m, ρ 0.845:

| Component | ΔC_D0 | share |
|---|---:|---:|
| wing | 0.01068 | 39.9% |
| mast gimbals (2) | 0.00529 | 19.7% |
| gimbal turret | 0.00274 | 10.2% |
| h-tail | 0.00171 | 6.4% |
| pod | 0.00160 | 6.0% |
| fins (2) | 0.00159 | 6.0% |
| protuberances, seams, hatches | 0.00097 | 3.6% |
| Starlink fairing | 0.00067 | 2.5% |
| booms (2) | 0.00064 | 2.4% |
| dome mast | 0.00054 | 2.0% |
| motor cooling + pusher inflow | 0.00032 | 1.2% |
| **total** | **0.02677** | e 0.757, k 0.0421 |

C_D0 is 0.02677 loaded against 0.01753 clean: the payload set is 35% of the drag, and **the two mast gimbals alone are 20%** on six bare 12 mm masts (R-PD-MAST — faired or retractable masts are worth a re-run). L/D at cruise is 14.90 at C_L 0.799; the endurance optimum would be at C_L 1.382, above the 1.3 V_s cap, so the aircraft cruises on its stall margin, not on its polar. The wing–body junction is charged Raymer's *filleted* Q = 1.00, so the fillet is mandatory (R-PD-FILLET, 4.3% of C_D0 if not built).

### 6. Weight and balance

Datum at the pod nose. Basis is stated per row; **69% of MTOW is a CITED layer-3 build-up**, the pack is computed cell by cell, and the rest are manufacturer or ASSUMED class figures.

| Item | kg | x (m) | %MAC | basis |
|---|---:|---:|---:|---|
| wing structure incl. ailerons | 15.249 | 1.588 | 42.0% | CITED lam, ply-built areal density |
| fuselage pod | 5.163 | 1.380 | 11.6% | CITED lam + loft, scaled to pod length |
| tail booms + empennage | 5.525 | 3.393 | 305.2% | CITED lam, ply-built areal density |
| motor + ESC + propeller + mount | 2.300 | 2.770 | 214.3% | CITED install ITEMS + prop |
| battery pack, as built | 15.395 | 0.545 | -110.1% | computed, cell-by-cell (cell ASSUMED) |
| pack mounting + crash retention | 0.379 | 0.545 | -110.1% | CITED install |
| gimbal (cooled-MWIR zoom, or salvage fit) | 3.974 | 0.220 | -157.5% | CITED isr N6 build-up |
| Starlink Mini + mount | 1.260 | 0.390 | -132.7% | manufacturer spec + ASSUMED mount, DC/DC |
| mast gimbals (2) | 1.200 | 1.574 | 40.0% | ASSUMED, F.7A |
| dorsal dome mast | 0.300 | 2.692 | 202.9% | ASSUMED |
| avionics (Jetson, FC, GNSS, air data) | 0.450 | 0.890 | -59.8% | layer-1 estimate |
| harness | 2.130 | 1.380 | 11.6% | CITED sys + ops |
| servos + linkages | 0.850 | 2.620 | 192.5% | CITED dyn |
| recovery system (canopy, bag, airbag) | 7.013 | 2.168 | 126.6% | CITED rec fraction; stations loft (A-51) |
| catapult shoe | 0.250 | 1.421 | 17.7% | layer-1 estimate |
| heaters (pitot, gimbal hold) | 0.135 | 0.545 | -110.1% | CITED env/install |
| **MTOW** | **61.573** | 1.467 | 24.3% | |

Nothing burns, so the CG envelope is set by **what is bolted on**: the cooled gimbal or the lighter salvage fit, the mast gimbals (workshop-swappable per the spec-card), the Starlink terminal.

| Fit | kg | CG %MAC | static margin |
|---|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 61.57 | 24.33% | 18.31% |
| salvage EO gimbal, Starlink, masts, dome | 58.80 | 32.91% | 9.74% |
| full set, masts removed (workshop swap) | 60.07 | 23.13% | 19.52% |
| salvage gimbal, masts removed | 57.30 | 31.87% | 10.77% |
| full set, no Starlink (LOS-only sortie) | 60.31 | 27.61% | 15.03% |
| salvage gimbal, no Starlink, masts removed | 56.04 | 35.57% | 7.07% |

Neutral point 42.65% MAC (handbook downwash 0.305); the pack station is the one lever this file moves and it is at 0.545 m against a most-aft 0.595 m for the 5% gate.

### 7. Propulsion and launch

The propeller efficiencies (η 0.798 cruise, 0.704 climb) and the wide-open-throttle power table are `prop`'s BEMT, cited. The U11's 60 A rating is a torque limit, so the power available rises with altitude to 5 km; the baseline carries 1.32× it (2,365 W shaft at sea level). Cruise takes 1,258 W electrical. Static thrust is 134.6 N (T/W 0.223).

Launch at 1.2 V_s is 15.37 m/s at sea level, **7,275 J** — 2.25× the 3,227 J the build page sized the LE catapult on — at 4.02 g mean on the 3.00 m stroke. At the hot-high corner: 17.55 m/s, 5.23 g mean, 5.70 g peak against 6.0. Climb gradient at release 0.112 against a 0.08 gate: met. The gimbal's own shock rating is quote-only (R-PD-GIMBAL-G).

### 8. Performance

| | |
|---|---|
| Design cruise (R-PD-VC) | **20.05 m/s TAS** = 16.65 m/s EAS at 3,700 m, 1,258 W, L/D 14.90 |
| Climb 500 → 3,700 m | 1,800 Wh in 29.5 min |
| On station, design point | **1.60 h** (met against 1.5) |
| 1,500 m field, ISA+35 (Sahel, mountain) | 1.43 h |
| 500 m field, ISA-31 (arctic, before heater energy) | 1.71 h |
| Service ceiling, RoC 0.5 m/s | 9,200 m ISA — set by the motor's back-EMF rpm ceiling, not by density |
| Dead-stick glide from 3,200 m AGL | 47.7 km at L/D 14.90 (build page: 38 km) |

The on-station figure moves -0.12 h per +2 kg and -0.05 h for a 160 W hotel.

### 9. What this layer issues and does not close

R-PD-MASS, R-PD-VC and R-PD-CELL above; R-PD-MOTOR (a motor of 1.32× the U11's power), R-PD-CG (the wing station), R-PD-PROP (the map), R-PD-PACK-T (heater energy), R-PD-SL-T (Starlink at −40 °C), R-PD-GIMBAL-G (rail g on the turret), R-PD-FILLET, R-PD-TURRET (C_D 0.41 on the 262 mm N6 turret, `isr`'s bare figure), R-PD-MAST, and **R-PD-MWIR**: the ~7.5 cm/px "identify" figure on the F.7E page is the 4K EO channel; the 640×512 cooled MWIR at 15 µm through an 85 mm lens gives **56 cm/px**, which is detect-grade, and the night/all-weather ID role the block exists for needs a focal length `isr` must state.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 1: PRELIMINARY DESIGN (ELECTRIC HIGH-ALTITUDE ISR MAPPER)
==============================================================================

1. REQUIREMENTS (F.7E spec-card and pages, 2026-09-07)
  design point       3,200 m AGL over 500 m terrain = 3,700 m MSL, sigma 0.690
  mountain corner    4,700 m MSL (terrain 1,500 m)
  on station         1.5 h with the cooled camera live, IN CLEAR AIR, ISA DAY (R-ENV-7 / R-OPS-16); sized to 1.575 h (+5% margin)
  hotel load         132 W = 92 base + 40 cooled block
  climate            -40 to +50 C
  launch             pneumatic rail, 2.5 m, exit 15.0 m/s (4.59 g), release at 1.2 Vs
  recovery           parachute + airbag, sink 5.0 m/s (ASSUMED)
  payload set        6.57 kg: gimbal 3.97, Starlink 1.10, 2 mast gimbals 1.20, dome 0.30

2. GEOMETRY (frozen from the section-7 fixed point)
  airfoil            SD7062, cl_max 1.50 (UIUC, Re 3e5-5e5), CLmax_3D 1.350
  wing loading rule  W/S <= 14.11 kg/m^2: exit 17.73 m/s at the 1,500 m ISA+35 corner = 1.2 Vs,
                     peak 6.0 g on the 3.00 m stroke (peak/mean 1.088); v1's build-page rule gave 13.17
  S_REF 4.450 m^2   b 6.671 m   AR 10.0   taper 0.55   c_root 0.861  c_tip 0.473  MAC 0.6858 m at y 1.506
  t/c 0.14  dihedral 2.0 deg  incidence 6.0 deg  twist -2.5 deg
  h-tail  S 0.5933 m^2  b 1.634  c 0.363  AR 4.5  Vh 0.400 (design 0.40)
  fins x2 S 0.2886 m^2 each  b 0.679  c 0.425  Vv 0.0400 (design 0.040)
  tail arm 2.057 m = 3.0 MAC   booms 50 mm dia, spacing 1.634 m
  pod L 2.76 m, d_eq 0.265 m, fineness 10.40
  pusher T-Motor U11 II KV120 class, prop 32 in (0.813 m)
  encyclopedia table 29 kg / 1.95 m^2 / 4.4 m span — NOT what this file builds; see section 7

==============================================================================
3. THE BATTERY PACK
==============================================================================
  BASELINE cell  Si-anode 21700, 370 Wh/kg class (BASELINE, ASSUMED)
     6.4 Ah, 3.6 V, 62 g, 23.0 Wh, 372 Wh/kg, 12 A cont, discharge to -20 C — manufacturer announcement — ASSUMED
  FALLBACK cell  Molicel INR-21700-P45B (FALLBACK, datasheet)
     4.5 Ah, 3.6 V, 70 g, 16.2 Wh, 231 Wh/kg, 45 A cont, discharge to -40 C — datasheet
     at the table's cell fraction 190 Wh/kg gross, 161.3 usable = the encyclopedia's own figures;
     at the built cell fraction (0.870, `install`) 171.1 usable
  pack   12S18P = 216 cells, 43.2 V nom / 50.4 V max
         nominal 4,977 Wh, usable 4,230 Wh at 85% DoD
         cells 13.39 kg, pack 15.39 kg at 87% cell fraction -> 323 Wh/kg gross, 274.8 usable
         volume 8.6 L, continuous 216 A, R_pack 13.3 mOhm
  cruise current 29.1 A = 0.25 C; I^2R loss 11.3 W (0.9% of cruise)
  motor max 60 A = 0.52 C against the pack's 216 A continuous -> OK
  margin: usable 4,230 - required 4,089 = +141 Wh (string rounding)
  FALLBACK pack in the same bay at the same mass: 12S15P P45B, 14.48 kg, 2,479 Wh usable -> 0.34 h on station
  cold: neither cell publishes its 0.2 C capacity at -40 C —
        R-PD-PACK-T: the pack shall be held above +5 C by its own heater film;
        the heater energy is `env`'s to compute and is NOT in this budget.

==============================================================================
4. VOLUME CLOSURE — does the pack fit the pod?
==============================================================================
  pod inside width 184 mm, height 210 mm, pack bay 1518 mm of the 2760 mm pod
  cells vertical on a 22.6 mm pitch: 8 across
  one layer:  610 mm long  -> FITS
  two layers: 316 mm long x 153 mm tall -> FITS
  gimbal turret 262 mm sphere at x 0.22 m, 55% exposed
  Starlink Mini 298x259x38.5 mm dorsal at x 0.39 m — R-PD-SL-T: rated to -30 C, envelope is -40 C

==============================================================================
5. DRAG BUILD-UP  (V = 20.05 m/s TAS, 3,700 m, rho 0.845)
==============================================================================

  full payload set
     wing                               0.01068   (39.9%)
     mast gimbals (2)                   0.00529   (19.7%)
     gimbal turret                      0.00274   (10.2%)
     h-tail                             0.00171   ( 6.4%)
     pod                                0.00160   ( 6.0%)
     fins (2)                           0.00159   ( 6.0%)
     protuberances, seams, hatches      0.00097   ( 3.6%)
     Starlink fairing                   0.00067   ( 2.5%)
     booms (2)                          0.00064   ( 2.4%)
     dome mast                          0.00054   ( 2.0%)
     motor cooling + pusher inflow      0.00032   ( 1.2%)
     TOTAL CD0                          0.02677    e 0.757   k 0.0421
     L/D max  14.90 at CL 0.798;  min-power CL 1.382 (cruise CL cap 0.799)

  masts removed
     wing                               0.01068   (51.0%)
     gimbal turret                      0.00274   (13.1%)
     h-tail                             0.00171   ( 8.2%)
     pod                                0.00160   ( 7.7%)
     fins (2)                           0.00159   ( 7.6%)
     protuberances, seams, hatches      0.00097   ( 4.6%)
     Starlink fairing                   0.00067   ( 3.2%)
     booms (2)                          0.00064   ( 3.1%)
     motor cooling + pusher inflow      0.00032   ( 1.5%)
     TOTAL CD0                          0.02094    e 0.757   k 0.0421
     L/D max  16.85 at CL 0.706;  min-power CL 1.222 (cruise CL cap 0.799)

  clean airframe (no gimbal, masts, Starlink)
     wing                               0.01068   (60.9%)
     h-tail                             0.00171   ( 9.8%)
     pod                                0.00160   ( 9.2%)
     fins (2)                           0.00159   ( 9.1%)
     protuberances, seams, hatches      0.00097   ( 5.6%)
     booms (2)                          0.00064   ( 3.7%)
     motor cooling + pusher inflow      0.00032   ( 1.9%)
     TOTAL CD0                          0.01753    e 0.757   k 0.0421
     L/D max  18.41 at CL 0.645;  min-power CL 1.118 (cruise CL cap 0.799)

  full set, UNFILLETED wing-body
     wing                               0.01174   (42.1%)
     mast gimbals (2)                   0.00529   (18.9%)
     gimbal turret                      0.00274   ( 9.8%)
     h-tail                             0.00171   ( 6.1%)
     pod                                0.00160   ( 5.7%)
     fins (2)                           0.00159   ( 5.7%)
     protuberances, seams, hatches      0.00104   ( 3.7%)
     Starlink fairing                   0.00067   ( 2.4%)
     booms (2)                          0.00064   ( 2.3%)
     dome mast                          0.00054   ( 1.9%)
     motor cooling + pusher inflow      0.00035   ( 1.2%)
     TOTAL CD0                          0.02792    e 0.757   k 0.0421
     L/D max  14.59 at CL 0.815;  min-power CL 1.411 (cruise CL cap 0.799)

  wing Re at cruise 695,727 — above the UIUC data band (3e5-5e5); cl_max and cd_min are conservative above it

==============================================================================
6. WEIGHT AND BALANCE  (datum: pod nose, x aft, z up)
==============================================================================
  item                                              kg     x m    z m   %MAC  basis
  wing structure incl. ailerons                 15.249   1.588  0.130  42.0%  CITED lam, ply-built areal density
  fuselage pod                                   5.163   1.380  0.000  11.6%  CITED lam + loft, scaled to pod length
  tail booms + empennage                         5.525   3.393  0.100 305.2%  CITED lam, ply-built areal density
  motor + ESC + propeller + mount                2.300   2.770  0.020 214.3%  CITED install ITEMS + prop
  battery pack, as built                        15.395   0.545 -0.020-110.1%  computed, cell-by-cell (cell ASSUMED)
  pack mounting + crash retention                0.379   0.545 -0.050-110.1%  CITED install
  gimbal (cooled-MWIR zoom, or salvage fit)      3.974   0.220 -0.120-157.5%  CITED isr N6 build-up
  Starlink Mini + mount                          1.260   0.390  0.140-132.7%  manufacturer spec + ASSUMED mount, DC/DC
  mast gimbals (2)                               1.200   1.574  0.010  40.0%  ASSUMED, F.7A
  dorsal dome mast                               0.300   2.692  0.160 202.9%  ASSUMED
  avionics (Jetson, FC, GNSS, air data)          0.450   0.890  0.060 -59.8%  layer-1 estimate
  harness                                        2.130   1.380  0.000  11.6%  CITED sys + ops
  servos + linkages                              0.850   2.620  0.100 192.5%  CITED dyn
  recovery system (canopy, bag, airbag)          7.013   2.168  0.079 126.6%  CITED rec fraction; stations loft (A-51)
  catapult shoe                                  0.250   1.421 -0.120  17.7%  layer-1 estimate
  heaters (pitot, gimbal hold)                   0.135   0.545  0.000-110.1%  CITED env/install
  MTOW, full set                                61.573   1.467  0.043  24.3%
  31% of MTOW (18.85 kg) is a layer-1 estimate or an assumed class figure;
  the pack (25%) is built cell-by-cell, on a cell whose figures are an announcement.

  CG ENVELOPE — set by what is FITTED (no fuel burns on this aircraft)
    full set: cooled gimbal, Starlink, masts, dome        61.57 kg  x 1.467  24.33% MAC
    salvage EO gimbal, Starlink, masts, dome              58.80 kg  x 1.526  32.91% MAC
    full set, masts removed (workshop swap)               60.07 kg  x 1.459  23.13% MAC
    salvage gimbal, masts removed                         57.30 kg  x 1.519  31.87% MAC
    full set, no Starlink (LOS-only sortie)               60.31 kg  x 1.489  27.61% MAC
    salvage gimbal, no Starlink, masts removed            56.04 kg  x 1.544  35.57% MAC
  neutral point 42.65% MAC (handbook: a_w 4.784, a_t 3.731, deps/da 0.305, pod -1.88%)
  static margin  fwd 19.52%  aft 7.07%  against gates 5% (aft) / 30% (fwd)
  the pack station is the closure lever: most-aft x_pack for the 5% gate is 0.595 m; adopted X_PACK_C 0.545 m (inside)

==============================================================================
7. THE DESIGN FIXED POINT — R-PD-MASS, R-PD-VC, R-PD-CELL
==============================================================================
  The mission is held. The mass is solved: m = empty(S, pack) with
  S = m / 13.83 kg/m^2 and the pack sized for climb + 1.5 h + 10% reserve at m.

                                                  BASELINE        FALLBACK        FALLBACK        FALLBACK
  cell                                            Si-anode            P45B            P45B            P45B
  on-station requirement, h                            1.5             1.5            1.25            1.00
  usable pack Wh/kg                                  274.8           171.1           171.1           171.1
  MTOW at the fixed point, kg                        61.25          129.05           97.72           82.98
  wing area, m^2                                     4.428           9.330           7.065           5.999
  span, m                                             6.65            9.66            8.41            7.75
  pack, kg                                           15.19           49.20           33.46           26.07
  pack fraction                                      24.8%           38.1%           34.2%           31.4%
  cruise TAS at 3,700 m, m/s                         20.04           20.04           20.04           20.04
  cruise electrical power, W                          1254            2171            1751            1551
  cruise CL                                          0.799           0.799           0.799           0.799
  cruise L/D                                         14.88           17.25           16.45           15.94
  climb energy to 3,200 m AGL, Wh                     1791            4206            2988            2475
  climb time, s                                       1769            1618            1661            1692
  station energy, Wh                                  1975            3419            2188            1551
  required usable, Wh                                 4174            8420            5726            4460

  R-PD-CELL. On the P45B — the cited, -40 C-rated cell — the 1.5 h mission
  closes only at 129.1 kg on 9.33 m^2 (2.1x the baseline): not an aircraft this programme builds.
  It closes at 83.0 kg for 1.0 h and 97.7 kg for 1.2 h. The baseline is the
  Si-anode class because it is the only cell class on which the required mission
  exists; its 372 Wh/kg is a manufacturer announcement, it is quote-only,
  and it has no published -40 C rating. Qualification is the requirement.
  The F.7E's own 4 h on the BASELINE cell, with the layer-3 build-ups in the
  loop, closes only at 150.7 kg (2.5x the design aircraft) — which is why the requirement is 1.5 h (operator, 2026-09-28).

  Encyclopedia table: 29 kg, 3,340 Wh usable -> pack 20.7 kg at the P45B density, leaving 8.3 kg for
  everything else. This file's non-pack empty mass at the fixed point is 46.06 kg (5.55x);
  the payload set alone is 6.57 kg. R-PD-MASS: the table's mass does not hold the
  table's payload. FAILED as published; SOLVED here at 61.57 kg (frozen, rounded).
  The table's 20.7 kg pack against the 15.4 kg Si-anode pack this file builds for 1.5 h:
  the table's airframe, not its pack, is what could not exist.

  What the encyclopedia's own 29 kg / 1.95 m^2 aircraft does at the design point,
  evaluated on THIS polar and motor (R-PD-VC):
    Vs at sea level 13.28 m/s -> 1.3 Vs = 17.26 m/s  (the table's 16.4)
    Vs at 3,700 m   15.99 m/s -> the table's 16.4 m/s TAS is 1.03 Vs: INSIDE the stall margin
    best-endurance point at altitude: 20.78 m/s, 844 W electrical (table: 728 W), L/D 11.50
    on-station on 3,340 Wh: 2.35 h against 1.5 h required, IF the 8.3 kg airframe existed — it does not.

  SENSITIVITY OF THE FIXED POINT (baseline cell unless stated)
  lever                                            MTOW kg   S m^2  pack kg  P_cr W
  baseline                                           61.25   4.428    15.19    1254
  gimbal 2.0 kg (light end of the class)             54.77   3.959    13.88    1164
  gimbal 4.5 kg (heavy end)                          63.00   4.554    15.55    1278
  hotel 100 W (Starlink duty-cycled)                 60.25   4.356    14.69    1208
  hotel 160 W (cryocooler at -40 C)                  62.12   4.491    15.62    1293
  eta_prop cruise 0.72 (low end)                     63.93   4.622    16.53    1415
  eta_prop cruise 0.82 (high end)                    60.60   4.381    14.87    1214
  wing 2.2 kg/m^2 (a lighter face fabric, `lam`)     47.52   3.436    12.45    1063
  motor power loading -20% (R-PD-MOTOR not met)      64.20   4.642    16.99    1294
  1.75 h on station                                  64.34   4.651    16.73    1296
  2.25 h on station                                  74.60   5.393    21.87    1437
  Wh/kg usable -10% (cell under-delivers)            67.50   4.880    18.32    1340
  Wh/kg usable -20%                                  77.24   5.584    23.19    1473
  W/S 11.0 kg/m^2 (bigger wing, slower)              80.94   7.358    18.01    1330
  W/S 15.0 kg/m^2 (smaller wing, faster rail)        58.06   3.871    15.13    1274

==============================================================================
8. PROPULSION MATCH (placeholder for `prop`'s BEMT)
==============================================================================
  motor T-Motor U11 II KV120 class: KV 120, Rm 30 mOhm (ASSUMED), I0 1.5 A (ASSUMED), 60 A cont -> 2,592 W electrical at 43.2 V
  climb: ESC eta 0.97 (ASSUMED) on the motor above; cruise: prop's motor x ESC 0.9226 x 0.9803 (CITED fischer26e_prop, A-48)
  prop 32 in, cruise eta 0.7976, climb eta 0.7037 (CITED fischer26e_prop BEMT)
  cruise: drag 40.53 N, shaft 1019 W at ~2114 rpm (J 0.70), motor eta 0.885 at 59.3 A, 19.4 V of 43.2
          electrical 1126 W propulsion + 132 W hotel = 1258 W = 48.5% of the motor's continuous rating
  22 in static thrust (FoM 0.70)  104.9 N, T/W 0.174  (build page: 111 N on 22 in at 29 kg -> T/W 0.39 there, 0.18 here)
  24 in static thrust (FoM 0.70)  111.1 N, T/W 0.184  (build page: 111 N on 22 in at 29 kg -> T/W 0.39 there, 0.18 here)
  26 in static thrust (FoM 0.70)  117.2 N, T/W 0.194  (build page: 111 N on 22 in at 29 kg -> T/W 0.39 there, 0.18 here)
  launch at 1.2 Vs: V_exit 15.37 m/s, KE 7,275 J (build page 3,227 J -> 2.25x), rail 4.02 g (mean) on the 3.00 m stroke
          thrust at exit 108.5 N, drag 40.9 N, T/W 0.180, climb gradient 0.112 against gate 0.08 -> MET
  R-PD-PROP: the propeller is a diameter and two efficiencies here. `prop` shall
  produce a BEMT map, the static thrust and the cruise eta with a band; every
  endurance figure in this file moves with that cruise eta.

==============================================================================
9. PERFORMANCE AT THE FROZEN MASS
==============================================================================
  sea level, ISA                     rho 1.225  Vs 12.81  V_endur 16.65 m/s TAS (16.65 EAS)  P  1059 W  L/D 15.05
  design point 3,700 m MSL, ISA      rho 0.845  Vs 15.42  V_endur 20.05 m/s TAS (16.65 EAS)  P  1258 W  L/D 14.90
  mountain corner 4,700 m, ISA       rho 0.760  Vs 16.26  V_endur 21.14 m/s TAS (16.65 EAS)  P  1323 W  L/D 14.86
  design point, ISA+35 (hot)         rho 0.746  Vs 16.41  V_endur 21.33 m/s TAS (16.65 EAS)  P  1348 W  L/D 14.69
  design point, ISA-31 (cold)        rho 0.958  Vs 14.49  V_endur 18.84 m/s TAS (16.65 EAS)  P  1176 W  L/D 15.10

  DESIGN CRUISE (R-PD-VC, derived): 20.05 m/s TAS = 16.65 m/s EAS at 3,700 m, CL 0.799, L/D 14.90, 1258 W
  the encyclopedia's 16.4 m/s is 1.06 Vs at this mass and altitude
  climb 500 -> 3,700 m: 1800 Wh in 29.5 min (RoC target 3.0 m/s)
  on station: 1888 Wh for 1.5 h;  descent 29 Wh;  reserve 10%
  usable 4,230 Wh -> on-station available 1.60 h (MET against 1.5 h)

  ENDURANCE ACROSS THE ENVELOPE (on-station hours at the frozen pack)
  case                                             h   V TAS    P W  RoC top  E_climb
  design, 500 m field, ISA                      1.60   20.05   1258     1.94     1800
  sea-level field, ISA                          1.63   19.53   1228     1.90     1809
  1,500 m mountain field, ISA                   1.54   21.14   1323     2.03     1783
  500 m field, ISA+35 (Sahel)                   1.50   21.33   1348     2.03     1792
  1,500 m field, ISA+35                         1.43   22.53   1420     1.80     1791
  500 m field, ISA-31 (arctic)                  1.71   18.84   1176     1.85     1808
  design, camera-less (90 W hotel)              1.68   20.05   1218     1.94     1780

  SENSITIVITY OF ON-STATION TIME (design point, frozen pack)
    eta_prop 0.72         1.46 h  (-0.14)
    eta_prop 0.82         1.64 h  (+0.04)
    hotel 160 W           1.55 h  (-0.05)
    hotel 100 W           1.66 h  (+0.06)
    MTOW +2 kg            1.48 h  (-0.12)
    MTOW -2 kg            1.73 h  (+0.13)

  service ceiling (RoC 0.5 m/s): 9,200 m ISA, 7,950 m ISA+35 — +4,500 m above the mountain corner on a standard day;
     set by the back-EMF rpm ceiling 4,769 rpm: full power holds to sigma 0.506 (6,560 m), then lapses as sigma
  glide: L/D 14.90 at CL 0.798, 20.06 m/s -> 47.7 km dead-stick from 3,200 m AGL (build page: 38 km)
  wing loading 13.84 kg/m^2 (rule 14.11); power loading 23.8 kg/kW

==============================================================================
10. REQUIREMENTS THIS FILE ISSUES AND DOES NOT CLOSE
==============================================================================
  R-PD-MASS   the encyclopedia's 29 kg does not carry its own payload; frozen at 61.57 kg. Owner: `mass` composes the layer-3 build-ups.
  R-PD-VC     cruise derived at altitude: 20.05 m/s TAS. Owner: `sd` builds the V-n on it.
  R-PD-CELL   baseline is a Si-anode cell class on announcement figures; on the cited P45B the 1.575 h design mission closes only at 129.1 kg and the same pack gives 0.34 h. Owner: programme — a cell on the bench, capacity at 0.2 C from +25 to -40 C, cycle life.
  R-PD-PROP   eta_prop 0.798/0.704 and the WOT table are `prop`'s v1 BEMT on the U11; re-run on this aircraft. Owner: `prop`.
  R-PD-MOTOR  the baseline needs 1.32x the U11's WOT shaft power at every density (2,365 W at sea level) at an ASSUMED 1.57 kg; on the U11 the 1.5 h aircraft is heavier (section 7 sensitivity). Owner: `prop`/`install` name a motor.
  R-PD-CG     the wing root LE sits at 1.300 m (v1 0.70) so the pack, hard against the turret well at 0.545 m, clears the aft gate by +2.1%. Owner: `loft`/`mass`.
  R-PD-PACK-T pack heater energy at -40 C is NOT in the budget. Owner: `env`.
  R-PD-SL-T   Starlink Mini is rated to -30 C; the envelope is -40 C. Owner: `env`/`sys`.
  R-PD-GIMBAL-G rail acceleration 4.02 g against an unpublished gimbal shock rating. Owner: `isr`/`ops`.
  R-PD-FILLET the polar charges Q = 1.00 (filleted); unfilleted costs 4.3% of CD0. Owner: `loft`.
  R-PD-TURRET C_D 0.41 on the 262 mm N6 turret is `isr`'s bare figure; the faired turret is worth a re-run. Owner: `isr`.
  R-PD-MAST   the two mast gimbals are 20% of CD0 on six bare 12 mm masts; faired or retractable masts are worth a re-run. Owner: `sys`/`loft`.
  R-PD-MWIR   the ~7.5 cm/px 'ID' GSD is the EO channel; the 640x512 MWIR at 15 um through 85 mm gives 56 cm/px. Owner: `isr`.

  selfcheck: 58 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * R-PD-MOTOR at constant power loading (1.25 x U11 at 58.2 kg), motor mass per unit factor from `prop`
      R-PD-MOTOR: a requirement on the motor/prop pair, not a selected part.
  * Motor Rm 30 mOhm, I0 1.5 A, ESC eta 0.97
      T-Motor U11-class loss constants are not published; class figures.
  * PROP_FOM_STATIC 0.70
      momentum-theory static thrust times a figure of merit for the launch case.
  * Mast gimbals 0.60 kg each, dome 0.30 kg, their C_D and dimensions; Starlink mount 0.10 kg, DC/DC 0.06 kg
      F.7A gives no masses; class figures.
  * HOTEL_ITEMS decomposition of the 90 W base
      the encyclopedia states 90 W without itemising it; `sys` builds it up (its correction is a row).
  * CITED layer-3 snapshots: WING_KG_M2, POD_MASS_REF, BOOM_TAIL_KG_M2, HARNESS, SERVO, REC_FRAC, STRUCT_PACK_FRAC, HEATER, PACK_CELL_FRAC, GIMBAL N6, CD_TURRET, D_POD_EQ, POD_AFT_OF_TE, TAIL_ROW_ARM_FRAC, eta_prop, SHAFT_WOT_TABLE, CAT_STROKE
      v1 outputs of lam/loft/sys/ops/dyn/rec/install/env/isr/prop/mfg; each owner re-derives its figure on this aircraft and publishes the difference.
  * DOD_USABLE 0.85, pack packing factor 0.62, PACK_CELL_FRAC_TABLE 0.82
      pack-level overheads; the table fraction reproduces the encyclopedia's 190/161.5 Wh/kg on the P45B.
  * BASELINE cell: 372 Wh/kg, 6.4 Ah, 62 g, 12 A continuous, -20 C, 20 mOhm
      a silicon-anode 21700 class on manufacturer announcements; quote-only; every figure to be measured (R-PD-CELL).
  * CLMAX_3D_FACTOR 0.90, X_TR 0.40/0.30/0.10, Q factors, 2%/6% cooling and protuberance
      handbook factors (Raymer ch. 12) on a wing whose section data is at the right Re.
  * CRUISE_VS_MARGIN 1.3, RESERVE_FRAC 0.10, CLIMB_ROC_TARGET 3.0 m/s, DESCENT_RATE 4 m/s, SM_DESIGN_MARGIN 0.02
      operating and design rules; each is a decision and is written as one.
  * Tail arm 3.0 MAC, VH 0.40, VV 0.040, ETA_TAIL 0.90, Multhopp k2-k1 0.90
      twin-boom pusher handbook values; layer 2 corrects them; ETA_TAIL in the slipstream is R-LOFT-6.
  * REC_BAY_X_AFT_TE 0.12 m, turret-well clearance 0.02 m
      layout figures from `loft`'s drawing; `loft` re-draws them on this aircraft.
  * FIELD_ELEV_DESIGN 500 m, FIELD_ELEV_MAX 1,500 m, DT_HOT +35 K, DT_COLD -55 K
      the envelope corners; the pages give the AGL/MSL band, not a design field.

==============================================================================
NOT IN THIS LAYER — the next one
==============================================================================
  - V-n diagram and limit/ultimate load cases at the derived cruise speed
  - Schrenk lift distribution, spar shear/moment/deflection, cap sizing
  - wing-root joint, boom attachments, catapult shoe, pack crash retention
  - neutral point with a computed downwash, static margin, derivatives, control authority
  - flutter and divergence on a 6+ m span
  - parachute and airbag sizing against the gimbal's landing load
  - the propeller map, the motor's measured losses, the pack's cold capacity
  - the sensor geometry: GSD, NIIRS, coverage, the MWIR focal length the ID role needs
  - the cold-soak and hot-day thermal cases: pack heater energy, ESC and cryocooler

```
