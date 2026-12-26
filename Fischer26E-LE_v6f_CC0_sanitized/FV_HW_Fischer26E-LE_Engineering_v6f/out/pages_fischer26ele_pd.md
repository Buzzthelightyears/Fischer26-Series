<a id="fischer26ele-pd"></a>
<!-- page: /chapters/fischer26ele-preliminary-design.html | slug: fischer26ele-preliminary-design -->

```yaml
id: "F.LE-PD"
title: Fischer 26E-LE — Preliminary Design (the EW fit on the frozen LE frame)
cluster: FISCHER26
source: /chapters/fischer26ele-preliminary-design.html
depends_on: ["F.E-PD", "F.7LE", "F.7A", "F.BLE"]
related: ["F.E-SD", "F.E-MASS", "F.7E", "F.3"]
influences: ["F.7LE", "F.7A", "F.BLE", "F.LE-SD"]
status: reference
trl: 2
```

## Fischer 26E-LE — Preliminary Design (the EW fit on the frozen LE frame)

*Source page:* `/chapters/fischer26ele-preliminary-design.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-PD

*Summary:* The 26E-LE's weight statement, balance closure, hotel load per EMCON mode, drag polar, station performance, launch case and fleet rotation — on the Fischer 26E's closed LE frame, which is imported from `fischer26e_pd.py` and never retyped. Computed by `fischer26ele_pd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The build page said the 26E-LE's mass, CG and endurance were not closed. They are closed here. Swapping the N6 turret and the Starlink terminal (5.234 kg) for the AD9361 SDR core and the seven-mast cluster leaves the frame **1.26% of MAC inside the 26E's balance design margin** on the most-aft fit (+5.74% against 7%): the nose is light and the main pack cannot move forward (R-LE-CG). The closure is **cells, not lead**: 1 parallel string(s) in the vacated turret well restore the margin, and the well is then filled to the 26E's own launch mass — **4 forward strings, 12S22P, 5,170 Wh usable** — so that every load case the 26E qualified bounds this aircraft's. The result is a **61.41 kg** aircraft that holds **3.92 h on station at 1,000 m AGL at continuous EMCON-2** (4.13 h silent), on a 1,057 W cruise with a 124 W hotel — against the F.7LE page's 3.42 h on 2,500 Wh at 560 W. Holding three airframes on station still needs **5**. The frame, wing, tail, motor, propeller, pack module and catapult are the 26E's, unchanged. TRL 2: nothing here has been weighed or flown.

### 1. What is frozen and what is re-closed

| Frozen with the frame (imported from `fischer26e_pd`) | Re-closed here |
|---|---|
| MTOW class 61.57 kg; S 4.45 m², b 6.67 m, SD7062; pod 2.76 m; wing root 1.300 m | payload rows, hotel and EMCON table, CG envelope, pack string count and forward module, station altitude, cruise point, endurance, launch energy, fleet |
| 12S18P module (4,230 Wh), motor 1.32× U11, 32 in pusher, 3.00 m catapult, canopy family, neutral point 42.65% MAC | the turret-well closure panel, the SDR core tray, the forward module — the only new parts |

### 2. The payload swap

| Out (26E spec-card set) | kg | x m | In (EW set) | kg | x m |
|---|---:|---:|---|---:|---:|
| cooled-MWIR N6 turret | 3.974 | 0.22 | SDR core + power conditioning (built up below) | 0.850 | 0.20 |
| Starlink Mini + mount + DC/DC | 1.260 | 0.39 | turret-well closure panel | 0.250 | 0.22 |
| | | | cluster coax + CAN + PA feed (harness delta) | 0.450 | 0.89 |
| **total out** | **5.234** | | **forward pack module (4 × 12S)** | **3.421** | 0.24 |

The two mast gimbals (0.60 kg each at x 1.574 m, y ±1.50 m) and the DOM (0.30 kg at x 2.692 m) are the frame's own and stay where the 26E's layout put them. F.7A rolls the cluster up to 1.22 kg; the frame carries 1.50 kg and the heavier figure is flown until `ew` builds it up. F.7A also describes a 3.5 m-span frame with the hardpoints at 75 % semi-span and a 2.6 m DF baseline; on the LE frame the hardpoint is at 45% semi-span and the baseline is 3.00 m.

The SDR core, built up (no page states its mass — every row is ASSUMED and `ew`/`install` replace it):

| Item | kg | Basis |
|---|---:|---|
| Zynq-7020 SoM + carrier (baseband, hop state, C2 modem) | 0.120 | ASSUMED class: industrial SoM 60 g + carrier 60 g |
| direct-RF C2 link chain (AD9361 + 0.5 W PA + filters) | 0.090 | ASSUMED class: AD9361 module 45 g + PA/filter 45 g |
| cluster power conditioning (12S -> 28/12/5 V, 250 W peak) | 0.280 | ASSUMED class: 250 W isolated converters at ~1 kW/kg + fusing |
| heatsink and ram-air duct for the core | 0.150 | ASSUMED: sized by `install` at the +50 C ground case |
| enclosure, EMI gasketing, mounting tray | 0.210 | ASSUMED: a 2 mm aluminium box 180x120x60 mm with lid and tray |

### 3. The hotel load, per EMCON mode

The 26E's hotel list is read from the frame; the Starlink, cryocooler and gimbal items (70 W) leave with the payload; 62.21 W stays; the SDR core adds 12 W (ASSUMED); the cluster adds F.7A's own decomposition (28.57 W electrical per mast at 10 W RF / 35 %):

| Mode | masts TX | duty | cluster W | hotel W | |
|---|---:|---:|---:|---:|---|
| EMCON-0 SILENT | 0 | 0.00 | 0.00 | 74.2 | all masts receive-only; 0 W radiated |
| EMCON-1 MINIMAL | 1 | 0.05 | 8.14 | 82.4 | one gimbal, 1 W peak, < 5 % duty |
| EMCON-2 NORMAL | 4 | 0.30 | 50.29 | 124.5 | both gimbals, masts A+B, 10 W peak, 30 % duty; mast C receive-only |
| EMCON-2 ALL-SIX | 6 | 0.30 | 67.43 | 141.6 | both gimbals, all six masts (fuses broken) |
| EMCON-3 SURGE | 7 | 0.70 | 156.00 | 230.2 | all seven incl. DOM, 70 % duty, 60 s max |

F.7A tabulates 74 / 207 W and flags that neither closes; the decomposed 50.29 / 156.00 W are flown. The design station hotel is **124.5 W** at EMCON-2 NORMAL; gated radiation at 15.2% of the sortie gives 95.4 W.

### 4. Weight and balance — the adopted fit

| Item | kg | x m | % MAC | Basis |
|---|---:|---:|---:|---|
| wing structure incl. ailerons | 15.249 | 1.588 | 42.0% | 26E CITED lam, ply-built areal density |
| fuselage pod | 5.163 | 1.380 | 11.6% | 26E CITED lam + loft, scaled to pod length |
| tail booms + empennage | 5.525 | 3.393 | 305.2% | 26E CITED lam, ply-built areal density |
| motor + ESC + propeller + mount | 2.300 | 2.770 | 214.3% | 26E CITED install ITEMS + prop |
| battery pack, as built | 15.395 | 0.545 | -110.1% | 26E computed, cell-by-cell (cell ASSUMED) |
| mast gimbals (2) | 1.200 | 1.574 | 40.0% | 26E ASSUMED, F.7A |
| dorsal dome mast | 0.300 | 2.692 | 202.9% | 26E ASSUMED |
| avionics (Jetson, FC, GNSS, air data) | 0.450 | 0.890 | -59.8% | 26E layer-1 estimate |
| harness | 2.130 | 1.380 | 11.6% | 26E CITED sys + ops |
| servos + linkages | 0.850 | 2.620 | 192.5% | 26E CITED dyn |
| catapult shoe | 0.250 | 1.421 | 17.7% | 26E layer-1 estimate |
| heaters (pitot, gimbal hold) | 0.135 | 0.545 | -110.1% | 26E CITED env/install |
| pack mounting + crash retention | 0.463 | 0.545 | -110.1% | 26E CITED install, scaled to the pack |
| forward pack module (balance strings) | 3.421 | 0.240 | -154.6% | R-LE-CG: 4 x 12S strings in the former turret well |
| EW SDR core + power conditioning | 0.850 | 0.200 | -160.4% | ASSUMED build-up, section 2; `ew`/`install` replace |
| turret-well closure panel | 0.250 | 0.220 | -157.5% | ASSUMED; delta part, `lam` |
| cluster coax + CAN + PA feed (harness delta) | 0.450 | 0.887 | -60.2% | ASSUMED; `sys` builds it |
| recovery system (canopy, bag, airbag) | 7.032 | 2.168 | 126.6% | 26E CITED rec fraction at the EW-fit mass; stations loft |
| **MTOW, full EW set** | **61.412** | 1.473 | 25.3% | 26E: 61.573 kg |

| Fit | kg | CG % MAC | aft static margin |
|---|---:|---:|---:|
| full EW set: core, 2 mast gimbals, DOM | 61.41 | 25.28% | 17.36% |
| masts removed (workshop swap), DOM on | 60.06 | 24.73% | 17.92% |
| DOM removed, masts on | 61.07 | 24.35% | 18.30% |
| masts and DOM removed (transit fit) | 59.72 | 23.77% | 18.88% |
| bare frame: core, masts and DOM all removed | 58.76 | 26.24% | 16.41% |

Neutral point 42.65% MAC (the frame's: same pod, same tail). Aft margin **16.41%** against the 5% gate + 2% design margin; forward margin 18.88% against the 30% limit. The envelope is 23.8%–26.2% MAC — narrower than the 26E's 23.1%–35.6%, because the heavy swappable turret is gone.

### 5. R-LE-CG — the balance closure

As the build page would have it built (turret and Starlink out, core in, nothing else) the aircraft weighs 57.45 kg and its most-aft fit has **+5.74%** of aft margin — above the 5% gate, inside the 26E's 2% design margin. The main pack cannot slide forward: the nose section is round and hangs below the pack's floor, and the module is at `loft`'s feasibility limit (0.540 against 0.545 m). The levers, priced: 1 forward string(s) restore the design margin (0.855 kg, 235 Wh); the same with lead costs 0.334 kg of dead mass; a nose re-loft to slide the main module would need a new mould and buy no energy. The well is then filled to the 26E's own launch mass (not the launcher's 62.81 kg ceiling), so the catapult peak g (5.87 against the 26E's 5.89), the shoe and the recovery loads the 26E qualified bound this aircraft's.

| Energy fit | MTOW kg | Wh usable | on station h |
|---|---:|---:|---:|
| common pack 12S18P + 0.33 kg lead | 57.83 | 4,230 | 3.40 |
| balance only 12S19P (1 forward) | 58.44 | 4,465 | 3.57 |
| **ADOPTED 12S22P (4 forward, to the 26E's mass)** | 61.41 | 5,170 | 3.92 |
| filled 12S23P (5 forward, to the launcher ceiling) | 62.40 | 5,405 | 4.03 |

### 6. Performance at the station — 1,000 m AGL, 1,500 m MSL

Cruise at minimum power on the EW-fit polar (turret and fairing gone: CD0 0.02304 against the 26E's 0.02645, L/D 16.01): **17.90 m/s TAS** (16.63 m/s EAS), 1,057 W at the pack. Climb 542 Wh in 9.3 min; 10% reserve held.

| Case | hotel W | P W | V m/s | on station h |
|---|---:|---:|---:|---:|
| design: EMCON-2 continuous, ISA, design field | 124.5 | 1057 | 17.90 | **3.92** |
| EMCON-0 silent | 74.2 | 1007 | 17.90 | **4.13** |
| EMCON-2 gated to 15.2% radiating | 95.4 | 1028 | 17.90 | **4.04** |
| cold corner (−40 °C at station, heaters on; upper bound) | 136.5 | 973 | 16.38 | **4.26** |
| hot and high (1,500 m field, ISA+35) | 124.5 | 1185 | 19.99 | **3.51** |
| the 26E's own station, 3,200 m AGL | 124.5 | 1175 | 20.02 | **2.52** |
| the 26E itself flown down to this station (its polar, its hotel) | 132.2 | 1133 | 17.92 | 2.88 |
| the 26E at its own station (`fischer26e_pd`) | 132.2 | 1258 | 20.05 | 1.60 |

One 60 s EMCON-3 surge costs 1.76 Wh: the EW fit is not energy-limited by engagements. The cold-corner row is denser air with the heaters on; the cold's real cost (pack heating, cell capacity at −40 °C) is `env`'s.

### 7. Launch and the screen

At the hot-and-high corner the EW fit leaves the rail at 17.53 m/s with 9,432 J, peak rail 5.87 g against 6.0, climb gradient 0.110 against 0.08: the 26E's launcher, reservoir and shoe, unchanged. Holding 3 airframes on station: cycle 5.33 h (station 3.92 + turnaround 1.40) → **5 airframes** (F.7LE: 5).

### 8. What the encyclopedia pages must change (R-LE-PAGES)

| Page | Currently | Should read |
|---|---|---|
| F.7LE §2 | ~2,500 Wh | 5,170 Wh usable (12S22P, 18.82 kg) |
| F.7LE §5 | 560 W airframe + servo | 1,057 W at the pack at the station (hotel 124 W) |
| F.7LE §5 | 3.42 h on station | 3.92 h (EMCON-2 NORMAL, ISA, clear air); silent 4.13 h |
| F.7LE §5 | ~109 Wh climb | 542 Wh to 1,000 m AGL |
| F.7A | cluster 74 W / 207 W | 50.29 / 156.00 W (its own decomposition) |
| F.7A | 3.5 m span, 1.3 m hardpoint, 2.6 m baseline | 6.67 m, 1.50 m, 3.00 m |
| F.3 addendum | 22 kg LE frame | 61.41 kg |
| F.BLE | mass, CG, endurance not closed | 61.41 kg, CG 23.8%–26.2% MAC, 3.92 h; 4 forward strings fitted |

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 1: THE EW FIT ON THE FROZEN LE FRAME (F.7LE)
================================================================================================

1. REQUIREMENTS OF THE EW ROLE (F.7LE, F.7A, F.BLE; the frame's own from fischer26e_pd)
  frame              Fischer 26E rev 3, FROZEN and IMPORTED: MTOW 61.57 kg, S 4.45 m^2, b 6.67 m, SD7062,
                     pod 2.76 m, 12S18P (4,230 Wh usable), motor 1.32x U11, 32 in pusher
  station            1,000 m AGL over the 500 m field = 1,500 m MSL, sigma 0.864; 3-5 km behind the FLOT
  the 26E's station  3,200 m AGL (3,700 m MSL) — kept as a cross-check
  climate            -40 to +50 C; cold corner -40 C static at THIS station: ISA-45.25 K (the 26E's is ISA-30.95 K)
  backhaul           Starlink-INDEPENDENT: direct-RF link 50 km at 500 mW, ledger margin 5.97 dB — the acceptance test
  payload            AD9361 SDR core + 2 mast gimbals x 3 masts + 1 dorsal DOM = 7 masts; no camera, no Starlink
  endurance          NOT a requirement — a RESULT of the balance closure (section 6)
  fleet              hold 3 airframes on station continuously (F.7LE: 5 airframes)
  launch             the 26E's catapult, unchanged; peak 6.0 g on the 3.00 m stroke; mass ceiling 62.81 kg at the hot-and-high corner
  balance            aft static margin >= 5% MAC on every fit, + 2% design margin

================================================================================================
2. THE PAYLOAD SWAP — what leaves the nose, what arrives, and where
================================================================================================
  OUT                                                       kg     x m
  cooled-MWIR N6 turret (26E GIMBAL_MASS)                3.974   0.220
  Starlink Mini + mount + DC/DC                          1.260   0.390
  total removed (F.BLE: 5.234 kg)                        5.234

  KEPT at the frame's stations: 2 mast gimbals at x 1.574 m, y +/-1.501 m (45% semi-span),
  0.60 kg each; DOM at x 2.692 m, 0.30 kg. F.7A's roll-up is 550 g per gimbal + 120 g DOM = 1.22 kg;
  the frame carries 1.50 kg (+23%). The heavier figure is flown; `ew` adjudicates from a build-up.

  IN — the SDR core, built up (no page states its mass):
    Zynq-7020 SoM + carrier (baseband, hop state, C2 modem)      0.120 kg   ASSUMED class: industrial SoM 60 g + carrier 60 g
    direct-RF C2 link chain (AD9361 + 0.5 W PA + filters)        0.090 kg   ASSUMED class: AD9361 module 45 g + PA/filter 45 g
    cluster power conditioning (12S -> 28/12/5 V, 250 W peak)    0.280 kg   ASSUMED class: 250 W isolated converters at ~1 kW/kg + fusing
    heatsink and ram-air duct for the core                       0.150 kg   ASSUMED: sized by `install` at the +50 C ground case
    enclosure, EMI gasketing, mounting tray                      0.210 kg   ASSUMED: a 2 mm aluminium box 180x120x60 mm with lid and tray
    SDR CORE TOTAL                                               0.850 kg   at x 0.20 m (former turret bay)
    turret-well closure panel (delta part)                       0.250 kg   at x 0.22 m
    cluster coax + CAN + PA feed (harness delta)                 0.450 kg   at x 0.89 m
  Net payload swap before any closure: -3.684 kg, all of it taken from the nose.

================================================================================================
3. THE HOTEL LOAD — the 26E's list with the camera and the satellite removed, the EW added
================================================================================================
  kept from the 26E (fischer26e_pd.HOTEL_ITEMS)                         W
    Jetson Orin NX compute, 15 W mode                               15.00   NVIDIA module spec
    flight controller, GNSS, air data, pitot heat idle               5.00   ASSUMED
    mast-gimbal RF suite, receive/relay steady                      30.00   ASSUMED, F.7A
    dome mast, standby                                               5.00   ASSUMED
    servo quiescent + BMS + telemetry                                5.00   ASSUMED
    DC/DC conversion losses and duty cycles (layer-3 correction)     2.21   CITED fischer26e_sys HOTEL_STATION_W 130.95 W, re-baseline 2 pass 1
    base, kept                                                      62.21
    removed with the turret and the Starlink                       -70.00
    EW SDR core + C2 link chain + converter idle (ASSUMED)          12.00

  the cluster, per EMCON mode (F.7A's own decomposition: 28.57 W electrical per mast at 10 W RF / 35%)
  mode               masts TX   duty  servo W  cluster W  hotel W   note
  EMCON-0 SILENT            0   0.00      0.0       0.00     74.2   all masts receive-only; 0 W radiated
  EMCON-1 MINIMAL           1   0.05      8.0       8.14     82.4   one gimbal, 1 W peak, < 5 % duty
  EMCON-2 NORMAL            4   0.30     16.0      50.29    124.5   both gimbals, masts A+B, 10 W peak, 30 % duty; mast C receive-only
  EMCON-2 ALL-SIX           6   0.30     16.0      67.43    141.6   both gimbals, all six masts (fuses broken)
  EMCON-3 SURGE             7   0.70     16.0     156.00    230.2   all seven incl. DOM, 70 % duty, 60 s max

  F.7A tabulates 74 W (EMCON-2) and 207 W (EMCON-3) and flags that neither closes against its own
  constants (50.29 / 156.00 W). The decomposed figures are flown here.
  DESIGN STATION HOTEL (EMCON-2 NORMAL): 124.5 W   silent 74.2 W   surge 230.2 W (60 s)   cold corner +12 W heaters
  the 26E's station hotel was 132.2 W; the EW fit at EMCON-2 is -7.7 W against it,
  silent -58.0 W. Gated radiation at 15.2% of the sortie: 95.4 W (34.29 W is the EMCON-2 TX term, F.7LE's 34.29 Wh/h).

================================================================================================
4. THE DRAG POLAR OF THE EW FIT (V 17.90 m/s TAS at 1,500 m)
================================================================================================
  component                            26E fit    EW fit
  wing                                 0.01048   0.01048
  mast gimbals (2)                     0.00529   0.00529
  gimbal turret                        0.00274   0.00000
  h-tail                               0.00168   0.00168
  pod                                  0.00158   0.00158
  fins (2)                             0.00157   0.00157
  protuberances, seams, hatches        0.00096   0.00096
  Starlink fairing                     0.00067   0.00000
  booms (2)                            0.00063   0.00063
  dome mast                            0.00054   0.00054
  motor cooling + pusher inflow        0.00032   0.00032
  CD0                                  0.02645   0.02304   (-12.9%); e 0.757, k 0.0421
  L/D max                                14.99     16.06   (+7.2%)
  The turret and the Starlink fairing leave; the closed well is flush (R-LE-PANEL: `loft` fairs it
  into the OML, or this polar must be re-issued with an excrescence).

================================================================================================
5. WEIGHT AND BALANCE — the EW fit as ADOPTED (datum pod nose, x aft, z up)
================================================================================================
  item                                                kg     x m     z m   basis
  wing structure incl. ailerons                   15.249   1.588   0.130   26E CITED lam, ply-built areal density
  fuselage pod                                     5.163   1.380   0.000   26E CITED lam + loft, scaled to pod length
  tail booms + empennage                           5.525   3.393   0.100   26E CITED lam, ply-built areal density
  motor + ESC + propeller + mount                  2.300   2.770   0.020   26E CITED install ITEMS + prop
  battery pack, as built                          15.395   0.545  -0.020   26E computed, cell-by-cell (cell ASSUMED)
  mast gimbals (2)                                 1.200   1.574   0.010   26E ASSUMED, F.7A
  dorsal dome mast                                 0.300   2.692   0.160   26E ASSUMED
  avionics (Jetson, FC, GNSS, air data)            0.450   0.890   0.060   26E layer-1 estimate
  harness                                          2.130   1.380   0.000   26E CITED sys + ops
  servos + linkages                                0.850   2.620   0.100   26E CITED dyn
  catapult shoe                                    0.250   1.421  -0.120   26E layer-1 estimate
  heaters (pitot, gimbal hold)                     0.135   0.545   0.000   26E CITED env/install
  pack mounting + crash retention                  0.463   0.545  -0.050   26E CITED install, scaled to the pack
  forward pack module (balance strings)            3.421   0.240  -0.140   R-LE-CG: 4 x 12S strings in the former turret well
  EW SDR core + power conditioning                 0.850   0.200  -0.100   ASSUMED build-up, section 2; `ew`/`install` replace
  turret-well closure panel                        0.250   0.220  -0.160   ASSUMED; delta part, `lam`
  cluster coax + CAN + PA feed (harness delta)     0.450   0.887   0.000   ASSUMED; `sys` builds it
  recovery system (canopy, bag, airbag)            7.032   2.168   0.079   26E CITED rec fraction at the EW-fit mass; stations loft
  MTOW, full EW set                               61.412   1.473   0.038   CG 25.28% MAC
  the 26E, full set                               61.573   (-0.161 kg)
  launcher ceiling (6 g at the corner)            62.812   (-1.400 kg)
  pack, all strings 12S22P                        18.816   5,170 Wh usable (30.6% of MTOW)
  empty less pack                                 42.596
  EW payload (core + cluster + coax)               2.800

  CG ENVELOPE — what is fitted (an electric aircraft's CG moves with what is bolted on):
  fit                                                   kg    CG m   % MAC  SM aft
  full EW set: core, 2 mast gimbals, DOM            61.412   1.473  25.28%  17.36%
  masts removed (workshop swap), DOM on             60.057   1.470  24.73%  17.92%
  DOM removed, masts on                             61.073   1.467  24.35%  18.30%
  masts and DOM removed (transit fit)               59.718   1.463  23.77%  18.88%
  bare frame: core, masts and DOM all removed       58.758   1.480  26.24%  16.41%
  neutral point (frame, handbook) 42.65% MAC; aft margin 16.41% (gate 5% + 2% design), forward 18.88% (limit 30%)
  the 26E's full-set CG was 35.57% MAC with 7.07% aft margin.

================================================================================================
6. R-LE-CG — THE BALANCE CLOSURE, SOLVED (why there is a forward pack module)
================================================================================================
  THE AIRCRAFT THE BUILD PAGE WOULD HAVE BUILT: turret and Starlink out, core in, nothing else.
    MTOW 57.454 kg, CG 35.39% MAC, aft static margin +5.74% on the 42.65% neutral point
    -> inside the design margin (gate 5%, design margin to 7%). 5.23 kg left the nose at x ~0.26 m,
    ~1.10 kg came back, and the CG followed the difference aft. The 26E's pack station
    was solved to hold 7% on ITS most-aft fit; the EW fit spends 1.26% of that.
  WHY THE MAIN PACK CANNOT SLIDE FORWARD: the nose section is round and hangs below the floor
    (loft: at x 0.20 m a 0.144 x 0.131 m section centred 0.117 m below the datum; the full 0.265 m
    section starts at x 0.37 m). The 12S18P module is 0.316 m long; it is already at loft's
    forward feasibility limit (X_PACK_FEAS_MIN 0.540 m against X_PACK_C 0.545 m).
  THE LEVERS, PRICED:
    strings forward to the bare gate (5%)                        0 x 12S
    strings forward to gate + design margin                      1 x 12S   = 0.855 kg, 235 Wh usable
    lead at the nose (x 0.05 m) instead                            0.334 kg   dead mass, 0.6% of MTOW
    the well holds (ASSUMED, loft confirms)                      8 x 12S
    the launcher ceiling allows                                   62.812 kg
  BALANCE: 1 forward string(s) restore the design margin (0.855 kg) with 0.000 kg of ballast.
  ADOPTED (mass-matched to the 26E): 4 forward strings (3.421 kg, 940 Wh usable) and 0.000 kg of ballast —
    the well filled to the 26E's own launch mass, so the catapult peak g, the shoe and the recovery
    loads the 26E qualified bound this aircraft's. MTOW 61.412 kg against the 26E's 61.573 (-0.161 kg)
    and the launcher ceiling 62.812 (-1.400 kg); aft margin +16.41% against 7%.
    Every gram added for balance is a cell: the EW fit carries +22.2% more usable energy than the 26E
    BECAUSE it had to carry something in the nose, and lead would have bought nothing.
  THE REJECTED ALTERNATIVE: re-lofting the nose to a full section so the main module slides forward would
    need a new nose mould, break D5 and the 26E's OML commonality, and buy no energy; the 3.42 kg of cells
    cost 5.6% of MTOW and are repaid in station time (section 8).
  D4 — THE ENERGY FITS, all on the same frame, well and catapult:
    COMMON PACK   12S18P + 0.33 kg lead                     MTOW  57.831 kg     4,230 Wh   3.40 h on station
    BALANCE ONLY  12S19P (1 forward)                        MTOW  58.443 kg     4,465 Wh   3.57 h
    ADOPTED       12S22P (4 forward, to the 26E mass)       MTOW  61.412 kg     5,170 Wh   3.92 h
    FILLED        12S23P (5 forward, to the ceiling)        MTOW  62.402 kg     5,405 Wh   4.03 h
    The last 0.99 kg to the ceiling buy +0.11 h and spend the catapult margin the 26E kept (5.89 -> 6.00 g); not taken.

================================================================================================
7. PERFORMANCE AT THE STATION — 1,000 m AGL, 1,500 m MSL, ISA, clear air
================================================================================================
  stall at the station          13.77 m/s TAS   cruise floor 1.3 Vs 17.90 m/s
  cruise (min power)            17.90 m/s TAS = 16.63 m/s EAS, CL 0.799, L/D 16.01
  electrical power at the pack   1057 W, of which hotel 124.5 W (12%)
  climb 500 -> 1,500 m      542 Wh in 9.3 min, RoC at the top 1.84 m/s
  glide-down                        9 Wh (hotel only)
  usable after the 10% reserve   4700 Wh -> station energy 4149 Wh
  ON STATION                     3.92 h  (235 min) at EMCON-2 NORMAL

  case                                                       hotel W    P W  V m/s      h
  design: EMCON-2 continuous, ISA, design field                124.5   1057  17.90   3.92
  EMCON-0 silent (listening only)                               74.2   1007  17.90   4.13
  EMCON-2 gated to 15.2% radiating (60 engagements/h)           95.4   1028  17.90   4.04
  cold corner: -40 C at station, cluster heaters on (see note)   136.5    973  16.38   4.26
  hot and high: 1,500 m field, ISA+35                          124.5   1185  19.99   3.51
  mountain: 1,500 m field, ISA                                 124.5   1108  18.82   3.75
  the frame's own station, 3,200 m AGL, EW fit                 124.5   1175  20.02   2.52
  the 26E itself flown down to this station (its polar, its hotel)   132.2   1133  17.92   2.88
  the 26E at its own 3,200 m AGL (fischer26e_pd)               132.2   1258  20.05   1.60
  NOTE the cold corner: denser air cuts the propulsive power by more than the 12 W of heaters
  add. What the cold really costs — pack heater energy and cell capacity at -40 C — is `env`'s, as on the 26E;
  the figure above is an upper bound, not a prediction.

  one EMCON-3 surge of 60 s costs 1.76 Wh above the design load (0.034% of the pack): 117 of them
  fit in 5% of the station energy. The EW fit is not energy-limited by engagements; it is limited by the
  pack it carries for the loiter (F.3's conclusion holds at the closed mass).

  service ceiling (0.5 m/s)    9,200 m at 61.41 kg  (26E: 9,200 m at 61.57 kg); the station is 7,700 m below it
  dead-stick glide from station 14.9 km at L/D 14.9 (frame polar, prop folded) — from 5 km behind the FLOT it stays behind it

================================================================================================
8. LAUNCH ON THE 26E'S CATAPULT — at the EW-fit mass
================================================================================================
  case                                          kg     Vs   exit    KE J  mean g  peak g   grad
  sea level, ISA                             61.41  12.79  15.35    7237    4.01    4.55  0.112
  design field 500 m, ISA                    61.41  13.11  15.73    7595    4.20    4.76  0.112
  corner 1,500 m, ISA+35                     61.41  14.61  17.53    9432    5.22    5.87  0.110
  the 26E at the same corner                 61.57  14.62  17.55    9482    5.23    5.89  0.110
  peak rail g at the corner 5.87 against 6.0: CLOSES; climb gradient at release 0.110 against 0.08: MET
  The same rail, the same reservoir, the same shoe: the EW fit launches -49 J against the 26E at the corner.

================================================================================================
9. THE SCREEN — airframes to hold three on station (F.7LE §5's construction, at the closed mass)
================================================================================================
  on station 3.92 h; turnaround 1.40 h = climb 0.15 + 2 x 8 km at 64 km/h 0.25 + recharge 1.00
  cycle 5.33 h; 3 x cycle / station = 4.07 -> 5 airframes (F.7LE said 5 on 3.42 h)
  silent sortie 4.13 h -> 5 airframes; cold corner 4.26 h -> 4 airframes
  Hold-until-relief (F.7LE): an aircraft at the 10% reserve holds station until relieved; the
  reserve is 470 Wh = 27 min at the station load.

================================================================================================
10. DELTA AGAINST THE 26E — and the numbers the F.7LE / F.7A / F.3 pages must change
================================================================================================
  quantity                                        26E (frozen)          26E-LE   cause
  MTOW, kg                                               61.57           61.41   payload swap + forward strings, mass-matched
  pack, Wh usable                                      4230.14         5170.18   12S18P + 4 forward strings
  station hotel, W                                      132.21          124.50   camera/sat out, EW in (EMCON-2)
  station altitude, m MSL                              3700.00         1500.00   stand-off tier
  cruise TAS, m/s                                        20.05           17.90   density, mass, polar
  cruise EAS, m/s                                        16.65           16.63   layer 2's V_C
  power at the pack, W                                 1258.40         1057.47   
  L/D at cruise                                          14.90           16.01   turret and fairing gone
  on station, h                                           1.60            3.92   
  aft static margin, full set                            7.07%          16.41%   R-LE-CG closure
  CG aft limit, % MAC                                   35.57%          26.24%   
  CG forward limit, % MAC                               23.13%          23.77%   
  launch KE at the corner, J                           9481.64         9432.19   
  peak rail g at the corner                               5.89            5.87   
  service ceiling, m                                   9200.00         9200.00   

  WHAT THE PAGES MUST CHANGE (R-LE-PAGES):
  F.7LE §2 '~2,500 Wh'              -> 5,170 Wh usable (12S22P, 18.82 kg)
  F.7LE §5 '560 W airframe + servo' -> 1,057 W at the pack at the station (hotel 124 W)
  F.7LE §5 '3.42 h on station'      -> 3.92 h (EMCON-2 NORMAL, ISA, clear air); silent 4.13 h; cold 4.26 h
  F.7LE §5 'five airframes'         -> 5 (cycle 5.33 h on 3.92 h)
  F.7LE §5 '~109 Wh climb'          -> 542 Wh to 1,000 m AGL at 61.4 kg
  F.7A 'cluster 74 W / 207 W'       -> 50.29 W / 156.00 W (its own decomposition, flown)
  F.7A '3.5 m wingspan, 1.3 m hardpoint, 2.6 m baseline' -> 6.67 m span, 1.50 m hardpoint, 3.00 m baseline
  F.3 addendum '22 kg LE frame'     -> 61.41 kg (the 26E's closed frame + the EW fit)
  F.BLE 'mass, CG, endurance not closed' -> closed here: 61.41 kg, CG 23.8%-26.2% MAC, 3.92 h; 1 forward string(s) restore the design margin, 4 are fitted

  selfcheck: 85 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * SDR core mass build-up, 0.85 kg in five rows
      no page states it; `ew` and `install` replace row by row
  * SDR core station x 0.20 m, well closure 0.25 kg, harness delta 0.45 kg
      layout estimates; `loft`, `lam`, `sys` replace
  * P_CORE_W 12 W
      Zynq + C2 chain + converter idle, class figures; `sys` builds it up
  * forward module station x 0.24 m and 8 strings of capacity
      from loft's nose sections; `loft` packs it
  * the forward module at the main module's cell fraction
      same holders, BMS sense, heater film; `install` builds it
  * mast gimbal 0.60 kg and DOM 0.30 kg (the frame's), against F.7A's 0.55 / 0.12
      `ew` adjudicates
  * the closed well is flush (no excrescence drag)
      R-LE-PANEL on `loft`
  * transit 8 km, recharge 1.0 h, three-up
      F.7LE §5's operational construction; `ops` refines
  * gated-radiation fraction 15.2%
      F.7LE §5 at 60 engagements/h; `ew` recomputes

================================================================================================
NOT IN THIS LAYER — the next ones
================================================================================================
  - V-n at the EW-fit cruise speed and mass; the frozen wing against a lighter aircraft's gust g (sd)
  - pylon, DOM and forward-module load paths; trim on the new envelope (sd)
  - the antenna physics the mast dimensions allow, J/S, DF baseline, pointing budget (ew)
  - the direct-RF link budget and EMC of 10 W masts beside the aircraft's own receivers (sys)
  - SDR/PA thermal at +50 C on the ground and the forward module's retention (install, env)
  - canopy and airbag at the EW-fit recovery mass with no proud ball (rec)
  - the sortie rotation, the stand-off geometry and the catapult corner in detail (ops)
  - what a deliberate emitter looks like to ESM and ARM (sig)
  - the composed statement, growth gates and the fill option (mass); the production package (mfg)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
