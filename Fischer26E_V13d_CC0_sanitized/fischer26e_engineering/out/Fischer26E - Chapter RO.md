<a id="fischer26e-ro"></a>
<!-- page: /chapters/fischer26e-ro.html | slug: fischer26e-ro -->

```yaml
id: "F.E-RO"
title: Fischer 26E — The relay-only airframe: no turret, no cryocooler, re-sized per radio tier
cluster: FISCHER26
source: /chapters/fischer26e-ro.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-RELAY"]
related: ["F.E-MFG", "F.E-OPS", "F.E-REC", "F.E-ENV"]
influences: ["F.E-MASS", "F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — The relay-only airframe

*Source page:* `/chapters/fischer26e-ro.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-RO
*Summary:* The aircraft that is only a flying mast for the mesh: no cooled-MWIR / EO turret, no cryocooler, no gimbal power, re-converged through layer 1's own sizing loop and re-frozen with layer 1's own geometry, weight statement and balance code, for each radio tier. Computed by `fischer26e_ro.py`; this page is generated from it. It closes the open item 2 of the revision 5 handover and replaces the upper bound of `mfg` option D.

> **KEY TAKEAWAY:** Without the turret and the cryocooler the aircraft re-converges at 41.4-48.7 kg (frozen, by radio tier) against 65.1 kg for the frozen mapping aircraft, 25%-36% lighter, with a 3.00-3.50 m² wing and a 2.8-3.5 kWh pack. The turret row is only 3.97 kg (6.1%), but the sizing loop multiplies a kilogram of payload by about 3.3, and the turret's drag and the camera's 40 W do the rest: the camera path costs 26% of the mapping aircraft at the same radio tier. It is also 49%-56% cheaper to build at the same labour rate (the turret is EUR 26,400-72,000, 44%-51% of the unit); the lighter airframe, pack and recovery add only EUR 3.1-6.2k to that on top of mfg's option D, so the parts, not the size, set the price. The turret cannot just be unbolted from the existing airframe: it is the most forward mass, and without it the static margin falls to 0.024-0.028 MAC against the 0.05 aft gate on every tier; the pack must move forward 101-109 mm into the freed nose (or 1.2-1.3 kg of ballast). A longer hold costs 17-21 kg per hour on average between 1.5 and 3 h, against 29 kg for the mapping aircraft. The 26-M family rail is short of the mapping aircraft at the worst field (0.90 of the work) and has 1.19 of it for the relay-only airframe. Open: the wing, pod, recovery and harness are layer 1's rows scaled, not re-run (R-RO-2); the descent is pd's own derived glide-down, to be checked in SITL (R-RO-3).

### Re-converged aircraft at 1.5 h on station

| Tier | Mapping aircraft (kg) | Relay-only converged (kg) | Relay-only frozen (kg) | Wing (m²) | Span (m) | Pack | Cells | Usable (Wh) | On station (h) | Hotel (W) |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| A | 57.46 | 41.10 | 41.36 | 3.00 | 5.48 | 12S12P | 144 | 2,820 | 1.596 | 71.3 |
| B (1 W) | 64.10 | 47.54 | 48.37 | 3.45 | 5.87 | 12S15P | 180 | 3,525 | 1.696 | 120.3 |
| B (8 W) | 64.83 | 48.24 | 48.70 | 3.50 | 5.92 | 12S15P | 180 | 3,525 | 1.636 | 140.9 |
| B+ | 63.00 | 46.47 | 46.90 | 3.40 | 5.83 | 12S14P | 168 | 3,290 | 1.613 | 108.3 |

### Hold time: aircraft and pack for 1.5, 2, 3 h

| Tier | Hold (h) | MTOW (kg) | Wing (m²) | Pack | Cells | Usable (Wh) | Pack (kg) | Marginal kg per hour |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| A | 1.5 | 41.10 | 2.97 | 12S12P | 144 | 2,820 | 10.17 |  |
| A | 2 | 47.52 | 3.43 | 12S16P | 192 | 3,760 | 13.42 | 12.8 |
| A | 3 | 66.10 | 4.78 | 12S27P | 324 | 6,345 | 22.87 | 18.6 |
| B (1 W) | 1.5 | 47.54 | 3.43 | 12S15P | 180 | 3,525 | 12.11 |  |
| B (1 W) | 2 | 55.23 | 3.99 | 12S19P | 228 | 4,465 | 16.01 | 15.4 |
| B (1 W) | 3 | 77.78 | 5.62 | 12S33P | 396 | 7,755 | 27.49 | 22.5 |
| B (8 W) | 1.5 | 48.24 | 3.49 | 12S15P | 180 | 3,525 | 12.46 |  |
| B (8 W) | 2 | 56.19 | 4.06 | 12S20P | 240 | 4,700 | 16.50 | 15.9 |
| B (8 W) | 3 | 79.52 | 5.75 | 12S34P | 408 | 7,990 | 28.38 | 23.3 |
| B+ | 1.5 | 46.47 | 3.36 | 12S14P | 168 | 3,290 | 11.77 |  |
| B+ | 2 | 53.94 | 3.90 | 12S19P | 228 | 4,465 | 15.56 | 14.9 |
| B+ | 3 | 75.78 | 5.48 | 12S32P | 384 | 7,520 | 26.67 | 21.8 |

### The same airframe with the turret taken out

| Tier | Mass (kg) | Station time, baseline pack (h) | SM aft (MAC) | Pack to (m) | Move (mm) | Ballast to margin (kg) | Ballast to gate (kg) |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 59.70 | 2.432 | 0.026 | 0.461 | 104 | 1.25 | 0.67 |
| B (1 W) | 61.05 | 2.135 | 0.028 | 0.464 | 101 | 1.21 | 0.63 |
| B (8 W) | 61.05 | 2.079 | 0.028 | 0.464 | 101 | 1.21 | 0.63 |
| B+ | 60.85 | 2.185 | 0.024 | 0.456 | 109 | 1.30 | 0.72 |

### Price: option D re-priced on the lighter airframe (first unit, EUR)

| Tier | A, mapping (EU labour) | mfg D (upper bound) | D re-sized (UA labour) | D re-sized (EU labour) |
|---|---|---|---|---|
| A | 57.7-138.0k | 21.1-51.3k | 17.6-43.3k | 26.2-55.8k |
| B (1 W) | 60.3-141.9k | 23.7-55.2k | 21.4-49.8k | 30.5-63.0k |
| B (8 W) | 60.3-141.9k | 23.7-55.2k | 21.4-49.9k | 30.5-63.1k |
| B+ | 60.3-141.9k | 23.7-55.2k | 21.0-49.1k | 30.1-62.2k |

### Listing
```
FISCHER 26E — THE RELAY-ONLY AIRFRAME: no turret, no cryocooler, re-sized per radio tier
  baseline: the frozen mapping aircraft 65.08 kg, 4.70 m^2, 12S20P (240 cells, 4,700 Wh usable),
     183.5 W hotel on station, 1.595 h on station against the 1.5 h requirement (design 1.575 h)

================================================================================================
1. WHAT LEAVES AND WHAT STAYS (relay's relay-only hotel already drops the camera loads)
================================================================================================
  gimbal (cooled-MWIR zoom, or salvage fit) 3.974 kg LEAVES: the cooled-MWIR / EO turret (isr N6
     build-up); its drag leaves with it (exposed ball area to zero)
  cryocooler, steady - LEAVES: 25 W (pd.HOTEL_ITEMS); mass is inside the turret row (isr's
     cooled core with its cooler: 0.55 kg)
  gimbal electronics + stabilisation motors - LEAVE: 15 W (pd.HOTEL_ITEMS)
  heaters (pitot, pack film, gimbal) 0.172 kg TRIMMED: env's turret window heater and base film
     go (0.050 kg): row 0.122 kg
  Starlink Mini + mount + DC/DC 1.260 kg B1, B8, B+ stay: the tiers that backhaul
     (sys.RADIO_TIERS 'starlink'); LEAVES on Tier A (mass, drag, hotel)
  mast gimbals (2) 1.200 kg STAY: the relay antennas and receive suite ride in them
  dorsal dome mast 0.300 kg STAY: as in the baseline: no basis to drop an EW-capable mast
  avionics (Jetson Orin Nano Super, FC, ID set) 1.030 kg STAY: Jetson at 15 W runs the mesh
     manager; the tier's MANET radio is added to this row (tray)
  recovery, harness, servos, shoe - STAY: layer-1 rows as they are; recovery scales with MTOW
     (REC_FRAC); the airbag and nose crush block built for the proud ball are NOT credited
  tier A        radio   165 g,    8 W; hotel 113.9 W mapping ->  71.3 W relay-only (42.6 W less)
  tier B (1 W)  radio   258 g,   24 W; hotel 162.8 W mapping -> 120.3 W relay-only (42.6 W less)
  tier B (8 W)  radio   258 g,   43 W; hotel 183.5 W mapping -> 140.9 W relay-only (42.6 W less)
  tier B+       radio    52 g,   13 W; hotel 150.9 W mapping -> 108.3 W relay-only (42.6 W less)

================================================================================================
2. THE RE-CONVERGED AIRCRAFT AT 1.5 h (pd.size_design, then pd sections 8-10 re-run on it)
================================================================================================
  Requirement 1.5 h on station at 3,200 m AGL, pack sized for 1.575 h as in layer 1. 'converged'
     is the continuous fixed point; 'frozen' is what would be built (wing to the next 0.05 m^2,
     whole pack strings, pack station on the 5 mm grid). Wing area at the launcher-bounded wing
     loading 13.84 kg/m^2, aspect ratio 10.
                 conv MTOW   frozen      S   span     pack cells  usable pack kg  on stn  hotel
                      (kg)     (kg)  (m^2)    (m)                   (Wh)    (kg)     (h)    (W)
  baseline           64.83    65.08   4.70   6.86   12S20P   240   4,700   17.13   1.595  183.5
  A map              57.46    57.72   4.20   6.48   12S17P   204   3,995   14.56   1.578  113.9
  A relay            41.10    41.36   3.00   5.48   12S12P   144   2,820   10.28   1.596   71.3
  B (1 W) map        64.10    64.74   4.65   6.82   12S20P   240   4,700   17.13   1.641  162.8
  B (1 W) relay      47.54    48.37   3.45   5.87   12S15P   180   3,525   12.84   1.696  120.3
  B (8 W) map        64.83    65.08   4.70   6.86   12S20P   240   4,700   17.13   1.595  183.5
  B (8 W) relay      48.24    48.70   3.50   5.92   12S15P   180   3,525   12.84   1.636  140.9
  B+ map             63.00    63.27   4.60   6.78   12S19P   228   4,465   16.27   1.579  150.9
  B+ relay           46.47    46.90   3.40   5.83   12S14P   168   3,290   11.99   1.613  108.3
  map = the baseline airframe re-converged at the tier's own hotel and radio (the fair
     comparison). Frozen relay-only against the frozen baseline:
    A         -23.72 kg (-36.4%), wing -1.70 m^2, cells -96, usable -1,880 Wh, climb 30.9 min
    B (1 W)   -16.71 kg (-25.7%), wing -1.25 m^2, cells -60, usable -1,175 Wh, climb 30.7 min
    B (8 W)   -16.38 kg (-25.2%), wing -1.20 m^2, cells -60, usable -1,175 Wh, climb 30.6 min
    B+        -18.18 kg (-27.9%), wing -1.30 m^2, cells -72, usable -1,410 Wh, climb 30.6 min

================================================================================================
2a. SENSITIVITY: REC'S OWN RECOVERY BUILD
================================================================================================
  Sensitivity, rec's own recovery build in place of pd's fraction of MTOW (UPSTREAM FINDING 1):
     relay-only converged MTOW A 43.25 (+2.15) kg, B (1 W) 48.87 (+1.34) kg, B (8 W) 49.48
     (+1.25) kg, B+ 47.95 (+1.47) kg.

================================================================================================
3. WHAT THE TURRET AND THE CRYOCOOLER ACCOUNT FOR (converged, 1.5 h, per tier)
================================================================================================
            mapping turret out relay-only | hardware+ camera W+   total  share
               (kg)  camera on       (kg) |  snowball  snowball    (kg)       
  A           57.46      42.53      41.10 |     14.93      1.43   16.35  28.5%
  B (1 W)     64.10      48.98      47.54 |     15.12      1.45   16.56  25.8%
  B (8 W)     64.83      49.69      48.24 |     15.14      1.45   16.59  25.6%
  B+          63.00      47.92      46.47 |     15.09      1.44   16.53  26.2%
  A hardware step in two: the turret's mass alone 12.93 kg, its drag alone 2.01 kg (together
     14.93); (the turret adds 0.0029 to CD0 on the 4.15 m^2 wing)
  B (1 W) hardware step in two: the turret's mass alone 13.11 kg, its drag alone 2.03 kg
     (together 15.12); (the turret adds 0.0026 to CD0 on the 4.63 m^2 wing)
  B (8 W) hardware step in two: the turret's mass alone 13.14 kg, its drag alone 2.02 kg
     (together 15.14); (the turret adds 0.0026 to CD0 on the 4.68 m^2 wing)
  B+ hardware step in two: the turret's mass alone 13.08 kg, its drag alone 2.03 kg (together
     15.09); (the turret adds 0.0027 to CD0 on the 4.55 m^2 wing)
  The turret row is 3.97 kg (6.1% of the frozen baseline) and its drag is removed; the camera
     path draws 40 W at the loads (25 W cryocooler, 15 W gimbal) before conversion. 'hardware +
     snowball' re-sizes with the turret mass and drag gone and the hotel kept; 'camera W +
     snowball' then takes the camera power out. The two together are what the turret and
     cryocooler cost the mapping aircraft at the same station time. The cryocooler is 62% of the
     camera power (so about that share of the second step) and its mass is inside the turret row
     (isr's cooled core with its cooler is 0.55 kg, 14% of it).
  frozen weight statement (kg), baseline against each relay-only tier:
    row                                         base        A  B (1 W)  B (8 W)       B+
    wing structure incl. ailerons              16.07    10.26    11.80    11.97    11.63
    fuselage pod                                5.15     4.89     4.97     4.98     4.96
    tail booms + empennage                      5.80     3.70     4.26     4.32     4.19
    motor + ESC + propeller + mount             2.09     1.58     1.72     1.73     1.69
    battery pack, as built                     17.13    10.28    12.84    12.84    11.99
    pack mounting + crash retention             0.39     0.24     0.29     0.29     0.27
    gimbal (cooled-MWIR zoom, or salvage fit    3.97     0.00     0.00     0.00     0.00
    Starlink Mini + mount                       1.26     0.00     1.26     1.26     1.26
    mast gimbals (2)                            1.20     1.20     1.20     1.20     1.20
    dorsal dome mast                            0.30     0.30     0.30     0.30     0.30
    avionics (Jetson, FC, GNSS, air data, ID    1.03     0.94     1.03     1.03     0.82
    harness                                     2.10     2.10     2.10     2.10     2.10
    servos + linkages                           0.90     0.90     0.90     0.90     0.90
    recovery system (canopy, bag, airbag)       7.26     4.60     5.32     5.40     5.21
    catapult shoe                               0.25     0.25     0.25     0.25     0.25
    heaters (pitot, gimbal hold)                0.17     0.12     0.12     0.12     0.12
    MTOW                                       65.08    41.36    48.37    48.70    46.90

================================================================================================
4. THE SAME AIRFRAME, TURRET TAKEN OUT: ENDURANCE AND BALANCE
================================================================================================
  The frozen baseline (wing 4.70 m^2, 12S20P) with the turret row, its drag and its heaters
     removed, the tier's hotel and radio fitted, nothing else changed. Station time is
     pd.endurance_at at 500 m on a standard day, against 1.72 h (B) that `relay` gets with the
     turret still aboard and only the camera off.
              mass  on stn turret on      CG  SM aft  pack to   move  ballast  to gate
              (kg)     (h)       (h)   (MAC)   (MAC)      (m)   (mm)     (kg)     (kg)
  A          59.70   2.432     1.924   0.402   0.026    0.461    104     1.25     0.67
  B (1 W)    61.05   2.135     1.721   0.400   0.028    0.464    101     1.21     0.63
  B (8 W)    61.05   2.079     1.678   0.400   0.028    0.464    101     1.21     0.63
  B+         60.85   2.185     1.760   0.404   0.024    0.456    109     1.30     0.72
  (gate 0.05 MAC, design margin 0.07 MAC; 'ballast' restores the design margin, 'to gate' only
     the gate)
  Baseline: static margin +0.071 MAC with the pack at 0.565 m. Without the turret (the 3.97 kg
     ball at 0.22 m, the most forward mass) the CG moves aft by +0.113 MAC and the margin on the
     most-aft fit falls to +0.026 (A), +0.028 (B), +0.024 (B+) against the 0.05 gate: it is
     BEYOND THE AFT GATE on every tier. Two ways back to the 0.07 design margin: move the pack
     forward 101-109 mm (by tier), which the freed nose allows (the most-forward station is
     0.419 m, 50% of the ball's 262 mm ASSUMED usable, against the 0.55 m of loft's turret
     well), at no mass; or leave the pack and carry 1.21-1.30 kg at the nose (0.05 m), which
     costs 0.090 h of station time on B. Even to the bare gate it takes 0.63-0.72 kg. Pack
     relocation is the answer; ballast is the fallback if loft finds the nose cannot take the
     pack.
  re-sized, frozen: pack station against the forward limit with the turret well gone
  A pack at 0.545 m (baseline 0.565), limit 0.419 m, slack 126 mm, SM aft +0.070 MAC, CG
     0.336-0.343 MAC, ballast 0 kg, pack block 0.20 m in a 1.42 m bay fits
  B (1 W) pack at 0.580 m (baseline 0.565), limit 0.419 m, slack 161 mm, SM aft +0.071 MAC, CG
     0.294-0.348 MAC, ballast 0 kg, pack block 0.27 m in a 1.44 m bay fits
  B (8 W) pack at 0.560 m (baseline 0.565), limit 0.419 m, slack 141 mm, SM aft +0.072 MAC, CG
     0.293-0.347 MAC, ballast 0 kg, pack block 0.27 m in a 1.45 m bay fits
  B+ pack at 0.525 m (baseline 0.565), limit 0.419 m, slack 106 mm, SM aft +0.072 MAC, CG
     0.289-0.346 MAC, ballast 0 kg, pack block 0.25 m in a 1.44 m bay fits

================================================================================================
5. HOLD TIME: AIRCRAFT AND PACK FOR 1.5, 2, 3 h ON STATION (converged, pd's books)
================================================================================================
            hold     MTOW      S     pack cells  usable pack kg kg/h MTOW kg/h pack
  A          1.5    41.10   2.97   12S12P   144   2,820   10.17                    
  A          2.0    47.52   3.43   12S16P   192   3,760   13.42      12.8       6.5
  A          3.0    66.10   4.78   12S27P   324   6,345   22.87      18.6       9.4
  B (1 W)    1.5    47.54   3.43   12S15P   180   3,525   12.11                    
  B (1 W)    2.0    55.23   3.99   12S19P   228   4,465   16.01      15.4       7.8
  B (1 W)    3.0    77.78   5.62   12S33P   396   7,755   27.49      22.5      11.5
  B (8 W)    1.5    48.24   3.49   12S15P   180   3,525   12.46                    
  B (8 W)    2.0    56.19   4.06   12S20P   240   4,700   16.50      15.9       8.1
  B (8 W)    3.0    79.52   5.75   12S34P   408   7,990   28.38      23.3      11.9
  B+         1.5    46.47   3.36   12S14P   168   3,290   11.77                    
  B+         2.0    53.94   3.90   12S19P   228   4,465   15.56      14.9       7.6
  B+         3.0    75.78   5.48   12S32P   384   7,520   26.67      21.8      11.1
  A kg per hour: relay-only 12.8 (1.5 to 2 h), 18.6 (2 to 3 h), 16.7 mean; mapping aircraft 18.5
     / 27.6 / 24.6 (relay's published 20.6 at the baseline)
  B (1 W) kg per hour: relay-only 15.4 (1.5 to 2 h), 22.5 (2 to 3 h), 20.2 mean; mapping
     aircraft 21.3 / 32.3 / 28.6 (relay's published 20.6 at the baseline)
  B (8 W) kg per hour: relay-only 15.9 (1.5 to 2 h), 23.3 (2 to 3 h), 20.9 mean; mapping
     aircraft 21.8 / 33.2 / 29.4 (relay's published 20.6 at the baseline)
  B+ kg per hour: relay-only 14.9 (1.5 to 2 h), 21.8 (2 to 3 h), 19.5 mean; mapping aircraft
     20.8 / 31.5 / 27.9 (relay's published 20.6 at the baseline)
  The kg per hour rises with the hold: every kilogram of pack is carried by a wing, tail and
     recovery that grow with it, and the climb takes a growing share of the pack. The relay-only
     aircraft buys an hour for less than the mapping aircraft because it carries neither the
     camera's power nor the turret's drag.
  A        1.5 h 41.1 kg, 2.0 h 47.5 kg, 3.0 h 66.1 kg
  B (1 W)  1.5 h 47.5 kg, 2.0 h 55.2 kg, 3.0 h 77.8 kg
  B (8 W)  1.5 h 48.2 kg, 2.0 h 56.2 kg, 3.0 h 79.5 kg
  B+       1.5 h 46.5 kg, 2.0 h 53.9 kg, 3.0 h 75.8 kg

================================================================================================
6. OPS: SORTIE CYCLE AND FLEET PER STATION AND PER 100 km FRONT (ops constants, no cool-down)
================================================================================================
  The cool-down (8 min on the umbilical) goes with the cryocooler. Cycle = pre-flight, launch,
     climb, station, glide-down, canopy, retrieval, post-landing, turnaround; the interval
     between launches for 24 h cover is the hold less the 10 min handover; availability 75%
     (aircraft) and 90% (packs).
             cycle  climb interval in rot. fleet packs  charge E/sortie  nodes aircraft
             (min)  (min)    (min)          /stn         (min)     (Wh) /100 km  /100 km
  baseline   221.0   30.2     80.0    2.76     4     7   215.9     4143
  A map      221.3   30.5     80.0    2.77     4     6   184.5     3540     14       56
  A relay    213.7   30.9     80.0    2.67     4     5   129.3     2482     14       56
  B (1 W) map   221.1   30.3     80.0    2.76     4     7   212.8     4083      8       32
  B (1 W) relay   213.5   30.7     80.0    2.67     4     6   156.6     3005      8       32
  B (8 W) map   221.0   30.2     80.0    2.76     4     7   215.9     4143      4       16
  B (8 W) relay   213.4   30.6     80.0    2.67     4     6   159.6     3063      4       16
  B+ map     221.1   30.3     80.0    2.76     4     7   206.2     3956      4       16
  B+ relay   213.4   30.6     80.0    2.67     4     6   150.1     2880      4       16
  Longer holds (relay-only, each on its own re-sized aircraft):
  A 1.5 h: 18.0 sorties/day, 4 per station, 5 packs, 41.1 kg; 2.0 h: 13.1 sorties/day, 3 per
     station, 5 packs, 47.5 kg; 3.0 h: 8.5 sorties/day, 3 per station, 4 packs, 66.1 kg
  B (1 W) 1.5 h: 18.0 sorties/day, 4 per station, 6 packs, 47.5 kg; 2.0 h: 13.1 sorties/day, 3
     per station, 5 packs, 55.2 kg; 3.0 h: 8.5 sorties/day, 3 per station, 5 packs, 77.8 kg
  B (8 W) 1.5 h: 18.0 sorties/day, 4 per station, 6 packs, 48.2 kg; 2.0 h: 13.1 sorties/day, 3
     per station, 5 packs, 56.2 kg; 3.0 h: 8.5 sorties/day, 3 per station, 5 packs, 79.5 kg
  B+ 1.5 h: 18.0 sorties/day, 4 per station, 6 packs, 46.5 kg; 2.0 h: 13.1 sorties/day, 3 per
     station, 5 packs, 53.9 kg; 3.0 h: 8.5 sorties/day, 3 per station, 5 packs, 75.8 kg

================================================================================================
7. LAUNCHER AND SHOE: LAUNCH MASS AGAINST THE RAIL (worst field 1500 m, ISA+35 K)
================================================================================================
                mass  V exit      KE mean g peak g  climb  adopted 26-M rail max mass shoe ult
                (kg)   (m/s)    (kJ)    (g)    (g)   grad p / pmax  E / need     (kg)     (kN)
  baseline     65.08   17.56   10.03   5.24   5.89  0.107     0.72      0.90     57.7     5.64
  A            41.36   17.52    6.35   5.22   5.91  0.105     0.46      1.42     60.5     3.57
  B (1 W)      48.37   17.67    7.55   5.30   5.98  0.105     0.54      1.19     58.7     4.24
  B (8 W)      48.70   17.60    7.54   5.26   5.94  0.106     0.54      1.20     59.2     4.24
  B+           46.90   17.52    7.20   5.22   5.89  0.106     0.52      1.25     59.9     4.05
  The wing loading rule fixes the exit speed, so the launch energy and the shoe load scale with
     the mass and the relay-only aircraft needs 75% (B) of the baseline's. The 26-M family rail
     (10.5 kJ, CITED) is short of the baseline at the corner (0.90 of the work needed, ops 1b)
     and has 1.19 of it for the relay-only B airframe; the largest aircraft it launches at this
     exit speed is 58.7 kg. Every relay-only tier is under the adopted rail's working pressure;
     the peak rail g is unchanged (6.0 g against 6 g) because the exit speed is the wing loading
     rule's, so taking the turret out does not relax the g limit. The shoe, its bolts and the
     pack retention see 75% of the baseline's load.

================================================================================================
8. PRICE: OPTION D RE-PRICED ON THE LIGHTER AIRFRAME (first unit, EUR, mfg's rates)
================================================================================================
  Airframe parts scale by area (wing and tail by the wing area, pod by its length, the pack
     enclosure by the cell count) through mfg.Part, mfg.part_material_eur and mfg.part_hours, so
     the bag, mould-prep and inspection terms stay as mfg has them. Pack rows follow the cell
     count; canopy and airbag follow rec's own mass build; the turret row, its heaters, the nose
     crush block, the turret's share of the payload and heater assembly hours and its three ATP
     lines leave. Labour at Ukrainian shop rates as in mfg option D. Propulsion, avionics,
     servos, harness and fixed fittings keep mfg's figures (ASSUMED: conservative).
                A (EU lab.)    mfg D (bound)       D, trimmed       D re-sized         saving
  A             57.7-138.0k       21.1-51.3k       20.9-50.8k       17.6-43.3k       3.5-8.0k
  B (1 W)       60.3-141.9k       23.7-55.2k       23.6-54.7k       21.4-49.8k       2.4-5.4k
  B (8 W)       60.3-141.9k       23.7-55.2k       23.6-54.7k       21.4-49.9k       2.3-5.3k
  B+            60.3-141.9k       23.7-55.2k       23.6-54.7k       21.0-49.1k       2.7-6.1k
  A is the baseline mapping aircraft at the tier (mfg option A, EU labour); 'saving' is mfg D
     less re-sized D. D re-sized at EU labour, for the like-for-like against A: A 26.2-55.8k, B
     (1 W) 30.5-63.0k, B (8 W) 30.5-63.1k, B+ 30.1-62.2k
  What the turret and cryocooler account for at the baseline (B): the 26E-701 row is EUR
     26,400-72,000, 44%-51% of the 60.3-141.9k unit (the cooler is inside the turret price);
     with its heaters, crush block and its share of assembly and test hours the turret path is
     44%-51% of the unit. At the same (EU) labour the re-sized relay-only airframe costs
     30.5-63.0k against 60.3-141.9k (49%-56% less); the lighter airframe, pack and recovery (the
     re-sizing) account for 3.1-6.2k of that. By mass the turret row is 6.1% of the frozen
     baseline; the whole camera path (turret, cryocooler and gimbal power, and the snowball) is
     26% of the mapping aircraft at the same tier.

================================================================================================
9. ATTRITION PER STATION-DAY (EUR; 18 sorties x loss rate x unit price at 1.5 h)
================================================================================================
                               loss 2%         loss 5%        loss 10%
  A map (A)                20764-49688    51910-124219   103821-248439
  A D bound                 7591-18468     18977-46169     37954-92338
  A D re-sized              6324-15602     15811-39004     31622-78008
  B (1 W) map (A)          21715-51087    54286-127718   108573-255435
  B (1 W) D bound           8541-19867     21353-49668     42706-99335
  B (1 W) D re-sized        7687-17931     19219-44828     38437-89655
  B (8 W) map (A)          21715-51087    54286-127718   108573-255435
  B (8 W) D bound           8541-19867     21353-49668     42706-99335
  B (8 W) D re-sized        7699-17954     19247-44884     38493-89768
  B+ map (A)               21715-51087    54286-127718   108573-255435
  B+ D bound                8541-19867     21353-49668     42706-99335
  B+ D re-sized             7577-17677     18944-44192     37887-88385
  At 1.5 h a station-day takes 18 sorties; at 2 h 13.1; at 3 h 8.5, so a longer hold lowers the
     daily attrition for the same loss rate per sortie while the aircraft gets heavier and
     dearer (the loss rate per sortie is the operator's, handover 8). At the middle loss rate
     (5%) a Tier A relay-only unit costs EUR 15,811-39,004 per station-day (Ukrainian labour, as
     mfg's option D) against EUR 51,910-124,219 for the mapping aircraft (EU labour, option A);
     at the same labour the relay-only unit is 23,571-50,213.

================================================================================================
10. WHAT DOES NOT CLOSE, AND UPSTREAM FINDINGS
================================================================================================
  - UPSTREAM FINDING 1 (pd.REC_FRAC): the recovery row is a fixed fraction of MTOW. rec's own
     build at the relay-only B mass is 5.80 kg against pd's 5.32 kg (+0.48 kg): the fixed items
     (sequencer, cutters, hatch) do not scale. The smaller aircraft is slightly optimistic on
     this row; the sensitivity is in 2a. At the baseline mass the two agree (7.29 against 7.29
     kg).
  - The wing keeps lam's areal density (pd.WING_KG_M2): the spar on a smaller, lighter aircraft
     at the same wing loading carries less root moment, so the wing is conservatively heavy
     here. R-RO-2 re-runs lam.
  - The 26-M rail cannot launch the mapping aircraft at the corner (work margin 0.90, ops 1b);
     it can launch the relay-only aircraft (1.19, up to 59 kg): a relay-only variant removes the
     family launcher as a constraint.
  - The turret cannot simply be unbolted from the frozen mapping airframe: the CG goes aft of
     the gate on 4 of 4 tiers (4). Re-sizing re-solves the pack station (4, last block).
  - The descent is pd's own glide-down from the polar (rev 6, pd.descent_glide), re-derived for
     each sized aircraft inside pd.size_design; no SITL energy book is added on top (rev 5's
     +112 Wh is gone upstream).
  - Tier A: the 8 W radio draw is ASSUMED on analogues, not printed by Microhard
     (sys.RADIO_TIERS; bench-log it, R-RELAY-9), and with no Starlink the chain carries
     telemetry, not mapping (relay 3.8): this airframe is the cheap mesh node, not a mapper.
  - mfg prices the pod row on the parts prefix 26E-21, which includes the keel (26E-217) that
     row 26E-220 also prices (EUR 20-35, about 0.03% of the unit): carried as is, so the
     identity with mfg holds.

================================================================================================
REQUIREMENTS
================================================================================================
  R-RO-1 [operator] Decide whether the line is two airframes (relay-only nodes and a few mapping
     aircraft) or one. The relay-only airframe is 25%-36% lighter than the frozen mapping
     aircraft and does not need the family launcher margin the mapping one lacks; the cost is a
     second variant to stock, test and qualify (R-RELAY-2 picks the tier).
  R-RO-2 [layer 3] Re-run lam, loft, install, rec, sys and mass on the relay-only airframe: wing
     areal density, pod length and wing station, the nose with no turret well (pack-forward
     limit), the recovery build at the lower mass, the harness without the gimbal run. Close the
     weight statement in `mass`.
  R-RO-3 [SITL] Fly the relay-only glide-down in SITL and compare the flown descent energy with
     pd.descent_glide's derived figure for the lighter aircraft; the difference changes the pack
     by the energy over the usable Wh per kg.
  R-RO-4 [weigh and balance] Weigh the relay-only airframe and put the pack where the CG needs
     it; accept the CG inside the gate plus the design margin on the most-aft fit (ATP-3,
     ATP-4).
  R-RO-5 [quote] Re-quote the relay-only airframe with the supplier set: the price here scales
     mfg's rates by area and cell count; the quote replaces it.

  selfcheck: 131 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * pd's namespace override and re-freeze: sections 8-10 are executed on the new fixed point
     from pd's own source, so the frozen wing and pack rounding, the CG envelope and the pack
     station are layer 1's; the wing root station (X_LE_ROOT) is NOT re-tuned
  * turret row, its drag and env's two turret heaters leave: the heater masses are
     env.ENV_MASS_ROWS, CITED
  * the tier radio replaces the baseline tier's radio in the avionics row: pd.AVIONICS_MASS less
     pd.RADIO_KG plus the tier's mass (sys.RADIO_TIERS): as relay.tier_mass_delta
  * Tier A radio draw 8 W: ASSUMED in sys.RADIO_TIERS on analogue radios; Microhard prints no DC
     figure
  * recovery stays at pd's fraction of MTOW; airbag/crush block not credited: rec's own build is
     the sensitivity in 2a
  * wing areal density, pod length rule, harness, servos, shoe unchanged: conservative; R-RO-2
  * hold targets 2 h and 3 h: the question's; the 5% design margin applies as in pd
  * descent energy is pd.descent_glide's, derived from the polar of each sized aircraft: no
     extra book; R-RO-3 checks it in SITL
  * NOSE_FREED_FRAC 0.5: half of the turret ball's diameter becomes usable forward length for
     the pack
  * nose ballast station = pd.X_BALLAST: layer 1's station for it
  * canopy time, retrieval, charger and availability: ops's: unchanged on a lighter aircraft
  * the carriage mass is 15% of the aircraft (ops), re-scaled: ops.CARRIAGE_MASS_FRAC
  * price scaling by area and cell count; propulsion, avionics, harness fixed: mfg's own
     functions where they exist; the classification of pack steps and BOM rows is ASSUMED
  * turret's share of the assembly hours and the three ATP lines: counted from mfg's BOM rows
     and ATP list
  * tier radio prices from sys.RADIO_TIERS; Tier A Starlink out of the price: as
     mfg.option_table

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
