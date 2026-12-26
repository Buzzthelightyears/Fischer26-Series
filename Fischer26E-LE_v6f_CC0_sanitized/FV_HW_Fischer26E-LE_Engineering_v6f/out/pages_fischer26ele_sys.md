<a id="fischer26ele-sys"></a>
<!-- page: /chapters/fischer26ele-systems.html | slug: fischer26ele-systems -->

```yaml
id: "F.LE-SYS"
title: Fischer 26E-LE — Electrical Load, Nose Bus, Own Links, Safety and Requirements
cluster: FISCHER26
source: /chapters/fischer26ele-systems.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-SYS"]
related: ["F.7LE", "F.7A", "F.BLE", "F.M-SYS"]
influences: ["F.LE-PD", "F.7LE", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Electrical Load, Nose Bus, Own Links, Safety and Requirements

*Source page:* `/chapters/fischer26ele-systems.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-SYS

*Summary:* The load of the 26E-LE by item, rail and phase and per EMCON mode, the nose bus and its fuses, the harness delta against the 26E's loom, the 12S22P pack with a forward module on its own sense, the field charger, the aircraft's own command link and GNSS with the coexistence requirement it places on any emitter, the roll-loop ceiling at the new plant, the top-level hazard assessment and the requirements matrix. Every function is the 26E's `sys`, called at the 26E-LE's numbers or rebuilt as a parameterised wrapper with the identity at the 26E's inputs asserted. The payload is a physical subsystem here; its radiating performance is out of scope (D7). Computed by `fischer26ele_sys.py`; this page is generated from it.

> **KEY TAKEAWAY:** Built item by item with the 26E's converter model, the EMCON-2 station hotel is **158.1 W at the pack** against layer 1's 124.5 W (+33.6 W): layer 1 carries the payload with no conversion and the avionics as five lumped rows, and the 26E's single correction row was fitted to a load a tenth of this. The sign rests on one row — the RF suite is 30 W in layer 1 and 14 W in the 26E's own build-up of the same item, which brackets the hotel at 140.7–158.1 W. The corrected figure goes back to layer 1 through `pd.mission(hotel=...)`: **3.80 h** on station against 3.92 h. The SDR tray is the nose bus: 103 W mean and 282 W at an EMCON-3 burst, fused at **10 A**, with the pylons on 24 V at 5 A. The harness is **1.99 kg added** (layer 1 carries 0.45), mostly coax, with 0.44 kg leaving with the Starlink and the turret. Pack energy is 5,170 Wh usable and **cannot be recharged in 1.0 h**: the cell's own ceiling takes 1.90 h even on a 3.5 kW charger, so layer 1's turn-round is a pack swap. The aircraft's own link at 50 km is +17.3 dB on Friis against the ledger's 5.97 dB: **11.4 dB the ledger does not reproduce**, and with Starlink gone it is the only link, failing at 1e-03/FH, 204 times the 26E's rate for losing both. The C2 chain lives in the SDR tray, **57 mm from the forward pack module**: a module event takes the link with it. The roll loop may cross over in 1.00-6.07 rad/s (ceiling 0.97 Hz; floor from MIL-F-8785C Level 1 Cat C, 1.0 s, for rail launch and recovery, by analogy); the parent's roll-rate crossover rule of 21.9 rad/s is not reachable on this wing. The catastrophic rate is 2.4e-03/FH against 1e-06, dominated, as on the 26E, by the recovery system's demand every flight. The matrix holds 48 requirements (12 new here). TRL 2: nothing here has been tested.

### 1. Load by phase

Rails are the 26E's (24 V, 12 V, 8 V servo regulators, 5 V, raw bus); the aircraft's avionics rows are the 26E's, the payload rows are layer 1's by name. W at the rail, and at the pack in the last two columns.

| Phase | s | 24 V W | 12 V W | converter loss W | pack W | Wh |
|---|---:|---:|---:|---:|---:|---:|
| pre-launch, self-test on internal power | 120 | 9.8 | 80.6 | 9.4 | **120.9** | 4.0 |
| launch | 60 | 5.0 | 70.1 | 10.7 | **121.0** | 2.0 |
| climb, masts deploying | 555 | 13.0 | 69.9 | 9.7 | **119.2** | 18.4 |
| station, EMCON-0 SILENT | 13666 | 5.0 | 60.4 | 7.4 | **94.4** | 358.4 |
| station, EMCON-1 MINIMAL | 13666 | 13.1 | 69.7 | 8.7 | **113.2** | 429.9 |
| station, EMCON-2 NORMAL | 13666 | 55.3 | 69.7 | 11.4 | **158.1** | 600.1 |
| station, EMCON-2 ALL-SIX | 13666 | 72.4 | 69.7 | 12.5 | **176.3** | 669.3 |
| station, EMCON-3 SURGE | 13666 | 161.0 | 69.7 | 18.2 | **270.5** | 1027.0 |
| station, cold corner, EMCON-2 | 13666 | 67.3 | 81.2 | 13.2 | **183.3** | 696.0 |
| descent, masts stowing | 250 | 13.0 | 64.9 | 8.6 | **109.8** | 7.6 |
| post-landing | 300 | 5.0 | 46.7 | 6.1 | **79.1** | 6.6 |

Sortie hotel energy 639 Wh over 4.15 h gate to gate; the pre-launch self-test on internal power is 4.0 Wh.

### 2. Station hotel per EMCON mode, against layer 1

| Mode | pd.hotel_w W | this build-up W | Δ W | on station h at this hotel |
|---|---:|---:|---:|---:|
| EMCON-0 | 74.2 | 94.4 | +20.2 | 4.05 |
| EMCON-1 | 82.4 | 113.2 | +30.9 | 3.97 |
| EMCON-2 | 124.5 | 158.1 | +33.6 | 3.80 |
| EMCON-2 all six | 141.6 | 176.3 | +34.7 | 3.73 |
| EMCON-3 | 230.2 | 270.5 | +40.3 | 3.42 |

Waterfall from layer 1's EMCON-2 figure to the build-up:

| Step | W |
|---|---:|
| layer 1 pd.HOTEL_W (EMCON-2) | +124.50 |
| less the 26E 'layer-3 correction' row (its conversion loss is built up here) | -2.21 |
| avionics at the rail: 26E items (Jetson + carrier, FC/GNSS/air data, pitot at duty, servos, BMS, ESC) against layer 1's three rows | +5.62 |
| C2 PA transmit at the telemetry duty (not in a layer-1 row) | +0.03 |
| fleet identification set at the rail: beacon on, three radios (idn; in no layer-1 row) | +1.36 |
| Silvus mesh node at the rail: transmit permitted, mean draw (msh; in no layer-1 row) | +17.36 |
| conversion loss, avionics rails (12 V, 5 V, 24 V to the servo regulators) | +5.29 |
| conversion loss, payload rails (12 V receive, 24 V dome and cluster) | +6.14 |
| **THIS BUILD-UP at the pack, EMCON-2** | **158.08** |

The pack-side lower bound (payload supplied with no conversion) is 151.9 W; the avionics detail alone puts layer 1 below it. The cold corner is 183.3 W (layer 1 136.5 W).

### 3. The nose bus

Raw bus 43.2 V nominal, 50.4 V full, 35.62 V at the tray at the soft cut with cruise plus a surge burst on the pack; converters 0.94 (24 V) and 0.92 (12 V). Fuse = smallest standard rating at or above 1.25 × the burst peak.

| Connector | Mode | V | P mean W | P peak W | I mean A | I peak A | Fuse A |
|---|---|---:|---:|---:|---:|---:|---:|
| tray | EMCON-0 SILENT | 43.2 | 50.0 | 51.7 | 1.16 | 1.45 | 2.0 |
| tray | EMCON-2 NORMAL | 43.2 | 103.5 | 190.3 | 2.39 | 5.34 | 7.5 |
| tray | EMCON-3 SURGE | 43.2 | 215.9 | 281.5 | 5.00 | 7.90 | 10.0 |
| pylon_L | EMCON-0 SILENT | 24.0 | 0.0 | 0.0 | 0.00 | 0.00 | 1.0 |
| pylon_L | EMCON-2 NORMAL | 24.0 | 25.1 | 65.1 | 1.05 | 2.71 | 5.0 |
| pylon_L | EMCON-3 SURGE | 24.0 | 68.0 | 93.7 | 2.83 | 3.90 | 5.0 |
| pylon_R | EMCON-0 SILENT | 24.0 | 0.0 | 0.0 | 0.00 | 0.00 | 1.0 |
| pylon_R | EMCON-2 NORMAL | 24.0 | 25.1 | 65.1 | 1.05 | 2.71 | 5.0 |
| pylon_R | EMCON-3 SURGE | 24.0 | 68.0 | 93.7 | 2.83 | 3.90 | 5.0 |
| dom | EMCON-0 SILENT | 24.0 | 5.0 | 5.0 | 0.21 | 0.21 | 1.0 |
| dom | EMCON-2 NORMAL | 24.0 | 5.0 | 5.0 | 0.21 | 0.21 | 1.0 |
| dom | EMCON-3 SURGE | 24.0 | 25.0 | 33.6 | 1.04 | 1.40 | 2.0 |
| pylon_rx_12V | EMCON-0 SILENT | 12.0 | 15.0 | 15.0 | 1.25 | 1.25 | 2.0 |
| pylon_rx_12V | EMCON-2 NORMAL | 12.0 | 15.0 | 15.0 | 1.25 | 1.25 | 2.0 |
| pylon_rx_12V | EMCON-3 SURGE | 12.0 | 15.0 | 15.0 | 1.25 | 1.25 | 2.0 |

An EMCON-0 to EMCON-3 burst is a 6.5 A step at the tray, 71 mV of sag through the pack.

### 4. Harness delta

Same rules as the 26E's loom (gauge by drop and density, Manhattan route, service loops, connectors). Added 1.994 kg, removed 0.444 kg, net +1.550 kg; the whole loom 3.641 kg against the 26E's 2.091 kg.

| Run | m | AWG | kg | |
|---|---:|---:|---:|---|
| pack -> SDR tray raw feed (fused) | 0.77 | 18 | +0.0305 | ADDED |
| tray -> pylon L 24 V feed + CAN + interlocks | 3.58 | 18 | +0.1261 | ADDED |
| tray -> pylon R 24 V feed + CAN + interlocks | 3.58 | 18 | +0.1261 | ADDED |
| tray -> pylon L 12 V receive feed | 3.58 | 20 | +0.0624 | ADDED |
| tray -> pylon R 12 V receive feed | 3.58 | 20 | +0.0624 | ADDED |
| tray -> pylon L coax, one per mast | 3.58 | - | +0.5569 | ADDED |
| tray -> pylon R coax, one per mast | 3.58 | - | +0.5569 | ADDED |
| tray -> dorsal antenna 24 V + CAN + interlocks | 3.33 | 23 | +0.0694 | ADDED |
| tray -> dorsal antenna coax | 3.33 | - | +0.1807 | ADDED |
| forward module -> pack power link (its share of climb) | 0.77 | 15 | +0.0470 | ADDED |
| forward module BMS sense (12S taps, NTC, CAN), separate | 0.77 | - | +0.0509 | ADDED |
| Jetson <-> SDR core Ethernet + serial | 1.24 | - | +0.0489 | ADDED |
| flight controller <-> SDR core (EMCON state, inhibit) | 1.29 | - | +0.0310 | ADDED |
| catapult shoe weight-on-shoe -> tray TX inhibit | 1.67 | - | +0.0234 | ADDED |
| C2 coax, SDR core -> belly element | 0.39 | - | +0.0217 | ADDED |
| PDU -> Starlink 48 V (its converter at the PDU) | 0.94 | 27 | -0.0165 | REMOVED |
| Jetson <-> Starlink Ethernet | 0.94 | - | -0.0326 | REMOVED |
| PDU -> gimbal 24 V (cryo cool-down + slew) | 1.24 | 21 | -0.0272 | REMOVED |
| Jetson <-> gimbal Ethernet + control | 1.24 | - | -0.0489 | REMOVED |
| PDU -> mast pod L 12 V + data | 2.76 | 21 | -0.0661 | REMOVED |
| PDU -> mast pod R 12 V + data | 2.76 | 21 | -0.0661 | REMOVED |
| C2 radio -> mast antenna L (coax) | 2.76 | - | -0.0748 | REMOVED |
| C2 radio -> mast antenna R (coax) | 2.76 | - | -0.0748 | REMOVED |
| PDU -> dome mast 24 V + CAN | 2.39 | 24 | -0.0368 | REMOVED |

### 5. The pack and the charger

12S22P: main module 12S18P and a 4-string forward module on its own sense harness. The modules are 13.3 and 60.0 mOhm, 10.91 mOhm in parallel (pd.PACK); the join cable puts 16 mOhm in the forward leg so a forward cell carries 0.82 × a main cell. The modules join at no more than 0.57 V of open-circuit difference (4.8% SOC). Active balancing is required: passive needs 9.4 h against a 4.5 h charge.

| Charger | A | h to full | kWh AC | L petrol per sortie |
|---|---:|---:|---:|---:|
| field 1.5 kW | 29.8 | 4.49 | 5.71 | 3.14 |
| 3.0 kW | 59.5 | 2.25 | 5.71 | 3.14 |
| cell-limited 3.55 kW | 70.4 | 1.90 | 5.71 | 3.14 |

Fleet to hold 3 up: layer 1 5 airframes; at the corrected hotel with a swap 5; charging in place at the cell limit 6. With swapping, 7 packs and 3 chargers; the generator burns 3.0 L/h.

### 6. The aircraft's own links

C2 at 915 MHz, 0.5 W, belly element in the closure panel at x 0.220 m; sensitivity -104.0 dBm; radiated level at the aircraft's own antenna 28.0 dBm. This budget is the airframe's own command-and-telemetry comms, a platform item; the RF payload's figures stay out of scope (D7).

| Case | km | FSPL dB | rx dBm | margin dB |
|---|---:|---:|---:|---:|
| transit leg | 8.0 | 109.7 | -70.7 | +33.2 |
| layer-1 range | 50.0 | 125.7 | -86.7 | +17.3 |
| radio horizon | 143.4 | 134.8 | -95.8 | +8.2 |

The ledger's 5.97 dB is reproduced at 3.38 GHz or with 11.4 dB of extra loss; the inputs are not in the package. Range at the fade rule 116 km, radio horizon from 1,000 m AGL 143 km. The link count falls from 2 to 1.

GNSS L1 1575.42 MHz (cited), antenna dorsal at x 0.42 m. The coexistence requirement on any emitter (free-space coupling between isotropic points, source 40 dBm per mast cited from F.7A; no antenna is computed):

| Pair | sep m | coupling dB | isolation needed dB | extra rejection dB | emitter level limit at its port dBm |
|---|---:|---:|---:|---:|---:|
| pylon_L to gnss | 1.90 | 21.5 | 70.0 | 48.5 | -76.9 |
| pylon_R to gnss | 1.90 | 21.5 | 70.0 | 48.5 | -76.9 |
| dom to gnss | 2.27 | 23.1 | 70.0 | 46.9 | -75.4 |
| tray to gnss | 0.33 | 6.2 | 57.0 | 50.8 | -92.2 |
| pylon_L to c2 | 2.03 | 22.1 | 166.0 | 42.9 | -88.2 |
| pylon_R to c2 | 2.03 | 22.1 | 166.0 | 42.9 | -88.2 |
| dom to c2 | 2.49 | 23.9 | 166.0 | 41.1 | -86.4 |

Receive protection: GNSS port 51 dB, C2 port 43 dB out of band. EMCON-0 is a hardware line that opens the 24 V cluster rail.

### 7. The roll-loop ceiling

Roll mode break 10.94 rad/s (26E 9.79); structural modes the 26E's (wing 6.96 Hz, loaded boom 5.39 Hz). Crossover ceiling for `fcs` **6.07 rad/s**; admissible band **1.00-6.07 rad/s**. Floor: MIL-F-8785C para 3.3.1.2 Level 1 Class I roll-mode time constant, Cat C (rail launch, recovery) 1.0 s -> 1.00 rad/s; Cat B (cruise, loiter) 1.4 s -> 0.71 rad/s, reported separately; airframe alone 0.091 s. The parent's roll-rate crossover rule asks 21.87 (informational, not met).

BASIS: MIL-F-8785C para 3.3.1.2, Table VII p.23 (primary, supplied by the owner): 'The roll-mode time constant, tau_R, shall be no greater than the appropriate value in table VII.' Class I: Cat A 1.0/1.4/10 s, Cat B (all classes) 1.4/3.0/10 s, Cat C 1.0/1.4/10 s (Levels 1/2/3). MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 gives the same Level 1 limits. Secondary, corroborating: NASA NTRS 19860021266 Table 5, FAA DOT 57625 Table 10, Cook, Flight Dynamics Principles. Category C in MIL-F-8785C (p.3) is takeoff, catapult takeoff, power approach, wave-off and landing; reading the rail launch and the recovery as Cat C is this package's analogy, and the floor is the Cat C 1.0 s limit. Class I is taken by analogy for a 61 kg UAV. SIZE: MIL-HDBK-1797 p.523-524 finds 'no strong evidence in existing data or theory for allowing this value to increase with airplane size or mission', which supports 1.0 s without scaling for a small vehicle; it does not extend the limit to UAVs, and p.836 states 'Remotely piloted vehicles are not covered.' UPPER BOUND (information): MIL-HDBK-1797 p.533 reports pilot ratings degrading when 1/tau_R exceeds 3 rad/s (roll ratcheting, in the Level 3 discussion). The airframe alone is 1/tau_R = 10.94 rad/s (above); the band's upper end, the design crossover, is 6.07 rad/s (above); only 1.00-3.00 rad/s of the band sits under it. Ratcheting is a pilot-in-the-loop effect and the 26E-LE flies its roll loop without a pilot, so this is a note, not a gate. SCOPE: MIL-F-8785C is written for manned airplanes and STANAG 4671 (USAR) starts at 150 kg; the binding code for a Light UAS under 150 kg is STANAG 4703 / AEP-83 (UL.47, UL.50.2, with UL.42 and UL.46), which is qualitative, sets no time-constant limit and names launch and landing; the numbers here are an analogy that the literature (Cotting, VT 2010, ADA522745; Kim, AFIT 2016) says does not transfer directly to an autonomous UAV. CAVEAT: MIL-F-8785C puts reconnaissance in Cat A (Class I Level 1 also 1.0 s); the ISR orbit is taken as Cat B because the sensor loop, not a pilot, flies it, an argument the parent does not make. The Cat A limit equals the Cat C one, so the gate floor does not move either way.

| Wing-mode band | notch zp | crossover rad/s | phase cost deg |
|---|---:|---:|---:|
| flutter 5.72-8.20 Hz | 1.0 | none | - |
| flutter 5.72-8.20 Hz | 1.5 | none | - |
| flutter 5.72-8.20 Hz | 2.0 | none | - |
| gvt 6.26-7.66 Hz | 1.0 | 3.14 | 7.4 |
| gvt 6.26-7.66 Hz | 1.5 | 6.16 | 20.9 |
| gvt 6.26-7.66 Hz | 2.0 | 6.43 | 27.6 |

### 8. Functional hazard assessment

| Hazard | rate /FH | class | mitigation | catastrophic /FH |
|---|---:|---|---|---:|
| H1 loss of thrust | 5.5e-04 | hazardous | glide + forced recovery | 5.5e-06 |
| H2 loss of C2, the only link | 1.0e-03 | hazardous | autonomous return + recovery | 1.0e-05 |
| H3 pack thermal runaway | 1.5e-07 | catastrophic | none in flight (barriers: R-sys-LE-12) | 1.5e-07 |
| H4 gimbal failure | 5.0e-04 | minor | mission abort | 0.0e+00 |
| H5 recovery failure | 2.4e-03 | catastrophic | none (it IS the landing) | 2.4e-03 |
| H6 loss of control (FC, servo) | 1.1e-03 | catastrophic | parachute if commanded | 1.1e-05 |
| H7 pylon release in flight | 1.0e-04 | major | controllable on the aileron reserve | 0.0e+00 |

Sum 2.4e-03/FH against 1e-06; with a drop-tested recovery 2.7e-04. Loss of thrust: glide 14.9 km from 1,000 m AGL. A forward-module runaway is 57 mm from the tray that hosts the C2 chain.

### 9. Requirements (R-sys-LE-n) and the matrix

| Id | Owner | Status | Requirement and acceptance |
|---|---|---|---|
| **R-sys-LE-1** | sys/pay | open | station hotel at the pack on the bench, payload on its stated loads: EMCON-0 <= 99 W, EMCON-2 <= 166 W, EMCON-3 <= 284 W (+5%); layer 1 takes 158.1 W for 124.5 W (pd.mission(hotel=...), -7.7 min) |
| **R-sys-LE-2** | pay/install | open | nose bus: raw 35.6-50.4 V at the tray, 24 V within 3% at the pylon at burst; fuses 10 A tray, 5 A pylon, 2 A dorsal; soft start so a mode step (6.5 A) stays inside pay's inrush limit |
| **R-sys-LE-3** | sys/mass | analysis-only | harness: added runs 1.994 kg (layer 1 0.45), removed 0.444 kg, net +1.550 kg; the built loom within 5% of 3.641 kg |
| **R-sys-LE-4** | install/sys | open | forward module on its own sense: join at <= 0.57 V (4.8% SOC) open-circuit difference, join cable <= 16 mOhm, active balancing >= 1.5 A, IR-compensated cut at 3.0 V, SOC error <= 3% at recovery |
| **R-sys-LE-5** | sys/ops | open | charge: 1.90 h at the cell limit (70 A), 4.5 h on 1.5 kW; pd.T_RECHARGE_H 1.0 h is a swap; 7 packs and 3 chargers for 5 airframes; no charge below +5 C |
| **R-sys-LE-6** | sys/ops | open | C2 link: >= 10 dB at 50 km over 360 deg of azimuth and +/-20 deg of bank with the payload in EMCON-3 (Friis +17.3 dB; the ledger's 5.97 dB the floor); belly element in the closure panel |
| **R-sys-LE-7** | sys/pay | open | coexistence: GNSS port rejection >= 51 dB and C2 port >= 43 dB out of band; emitter out-of-band level <= -92 dBm at the GNSS port and -88 dBm at the C2 port; a payload carrier near 915 MHz is excluded by the frequency plan |
| **R-sys-LE-8** | pay/sys | open | EMCON-0 is a hardware line: asserted, the 24 V cluster rail is open at the tray, leakage <= 1.0 mA at each pylon connector; the shoe holds TX inhibit until separation |
| **R-sys-LE-9** | fcs/ops | open | loss of C2 (the only link, 1e-03/FH): autonomous return to the recovery point inside the 15 km glide radius, failure probability <= 1e-02, demonstrated in HIL and one live flight |
| **R-sys-LE-10** | fcs/flutter | open | roll loop crossover in 1.00-6.07 rad/s (0.16-0.97 Hz): the floor is MIL-F-8785C para 3.3.1.2 Level 1 Class I Cat C for rail launch and recovery (roll-mode lag <= 1.0 s; Cat B cruise/loiter <= 1.4 s, floor 0.71 rad/s), applied by analogy: the binding code below 150 kg is STANAG 4703 / AEP-83 UL.47 and UL.50.2, qualitative, with no time-constant limit; the ceiling the 5.39 Hz mode and the notch phase budget; |L| <= -8 dB at every GVT-measured mode, PM >= 45 deg, GM >= 6 dB. The parent's roll-rate crossover rule asks 21.9 rad/s and is not met by 3.6x on any loop this wing allows (informational) |
| **R-sys-LE-11** | ops/rec | does not comply | catastrophic rate 2.4e-03/FH vs 1e-06; recovery <= 1e-02/deployment (230 failure-free drops at 90%); a SORA ground-risk case replaces the 1309 number |
| **R-sys-LE-12** | install/sys | open | thermal barrier: a single-cell runaway in the forward module shall not propagate to the SDR tray (57 mm) or the main module (328 mm) in a nail test; vent sized for 48 cells; the tray's C2 chain stays up through the nail test |

The matrix holds 48 requirements (26E: 41): 20 common parts of the 26E, 4 of layer 1, 12 of layer 2 and 12 here; 5 retired and 16 of the 26E's R-SYS superseded.

### 10. Delta against the 26E

| Quantity | 26E (live) | 26E-LE | Cause |
|---|---:|---:|---|
| station hotel EMCON-0 silent, W at the pack (26E: steady station, Starlink on) | 132.2 | 94.41 | no Starlink or cryocooler; the payload receives and the core runs |
| station hotel EMCON-1, W at the pack (26E: steady station) | 132.2 | 113.2 | one gimbal steers, the low-power transmit at its small duty |
| station hotel EMCON-2 design, W at the pack (26E: relay-active) | 151 | 158.1 | four masts at the EMCON-2 duty and both gimbals steer; payload on 24 V and 12 V rails |
| station hotel EMCON-2 all six, W at the pack (26E: relay-active) | 151 | 176.3 | all six masts at the EMCON-2 duty |
| station hotel EMCON-3 surge, W at the pack (26E: EW-active on the dome) | 167.7 | 270.5 | all seven at the surge duty for the surge dwell |
| station hotel, cold corner EMCON-2, W at the pack (26E: with the bare-fairing heater) | 161.4 | 183.3 | cluster heaters 12 W replace the Starlink fairing heater |
| hotel figure layer 1 carries, W (pd.HOTEL_W) | 132.2 | 124.5 | layer 1's payload swap; this module's build-up is the EMCON-2 row above |
| on-station time at the design hotel, h (26E at 3,200 m AGL) | 1.602 | 3.796 | the lower station, the larger pack, the corrected hotel (layer 1: pd.T_ONSTATION) |
| sortie hotel energy, Wh (all six phases) | 327.9 | 638.7 | no cool-down on the ground; a longer station |
| pack cells | 216 | 264 | four forward strings, 12S22P |
| cell current at cruise, A | 1.618 | 1.148 | more strings share the current |
| harness mass, kg (whole loom, same rules) | 2.091 | 3.641 | coax to the masts and the dome, tray feeds, forward-module link; Starlink and turret runs out |
| field charge time on 1.5 kW, h | 3.674 | 4.491 | 5,170 Wh against 4,230 Wh |
| generator fuel per sortie, L | 2.567 | 3.138 | same cause |
| aircraft links (count) | 2 | 1 | Starlink removed; one path |
| C2 margin at the layer-1 range, dB | 20.33 | 17.32 | half the transmit power (pd.LINK_TX_RF_W against the 26E's) |
| C2 range at the 10 dB fade rule, km | 164.3 | 116.2 | less transmit power, and the horizon from a lower station |
| radio horizon to a 10 m mast, km | 246.2 | 143.4 | a lower station |
| roll-mode break, rad/s | 9.792 | 10.94 | denser air, lower speed |
| roll-loop crossover ceiling, rad/s | 5.807 | 6.071 | same wing mode, notch width searched continuously at the phase budget |
| loss of thrust glide, km | 47.68 | 14.9 | from the lower station |
| loss of all links, /FH | 4.893e-06 | 0.001 | one path: its own rate |
| FHA catastrophic sum, /FH | 0.004104 | 0.002435 | H2 up by the loss of the second path; the recovery demand spread over a longer sortie |
| requirements in the matrix | 41 | 48 | 5 retired, 16 R-SYS superseded, 28 added |

### 11. Findings

| File | Function | Binds | What was done |
|---|---|---|---|
| fischer26e_sys.py | phase_load | binds LOAD_BY_KEY (the 26E's item table) | phase_load_le(assign, table): same arithmetic, table a parameter; identity at every 26E phase |
| fischer26e_sys.py | size_run, run_length | bind STATIONS and COAX_KG_M | size_run_le / run_length_le with the station table and the coax class as parameters; identity on every 26E run |
| fischer26e_sys.py | charge_case, balance_time_h, soc_error | bind the 18P pack's group capacity, E_USABLE_WH, pd.MISSION | charge_case_le, balance_time_le_h, soc_error_le with the pack and the sortie as parameters |
| fischer26ele_pd.py | fleet_rotation | binds pd.MISSION['t_climb'] and pd.T_RECHARGE_H | fleet_le with the climb time and the turn-round as parameters; identity at layer 1's inputs |
| fischer26e_sys.py | c2_budget, range_at_margin | bind P_C2_TX_DBM | c2_budget_le, range_at_margin_le with the transmit power as a parameter; identity at the 26E's 1 W |
| fischer26e_sys.py | roll_inertia | binds pd26e.MASS_ITEMS | roll_inertia_le(items); identity on the 26E's mass items |
| fischer26e_sys.py | loop, band_crossover, band_search | bind K_RIGID_DC, ROLL_BREAK_RAD_S, WING_F1_HZ | loop_p, band_crossover_p, band_search_p with the plant as a parameter; identity at the 26E's plant |
| fischer26e_sys.py | fha | binds module globals (links, sortie, cell count) | fha_le(link_lams, t_fh, n_cells); identity at the 26E's inputs |

| Symbol | Layers 1-2 state | This module |
|---|---|---|
| pd.HOTEL_W / pd.hotel_w | 124.5 W at EMCON-2 | 158.1 W (bracket 140.7 to 158.1 W with the RF-suite row at the 26E's own sys figure) |
| pd.T_RECHARGE_H | 1.0 h | 1.90 h to charge in place at the cell limit: a swap time |
| pd.M_HARNESS_DELTA | 0.450 kg | 1.994 kg added, 0.444 kg removed, net +1.550 kg |
| pd.LINK_MARGIN_DB_LEDGER | 5.97 dB at 50 km | 17.32 dB (Friis, 915 MHz) |

The RF-suite row is a fifth finding: 30 W in layer 1 against 14 W in the 26E's own build-up of the same item.

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3 `sys`: LOAD BY PHASE, NOSE BUS, OWN LINKS, SAFETY, REQUIREMENTS
================================================================================================

1. ELECTRICAL LOAD BY ITEM AND PHASE (W at the rail; the pack sees rail / converter efficiency)
  item                                            rail  modes (W)
  Jetson Orin NX + carrier                         12V  10W 12.5, 15W 17.5, 25W 27.5   [NVIDIA power modes + ASSUMED carrier]
  flight controller + GNSS + air data               5V  on 3.7   [ASSUMED class figures]
  pitot heat                                       12V  on 14.0   [env.P_PITOT_ICING_W]
  servos (5), quiescent + actuation                 8V  quiescent 3.0, station 3.4, active 17.0   [dyn.ACTUATION_P_AVG_W; active ASSUMED]
  BMS quiescent                                   PACK  on 1.5   [ASSUMED]
  ESC logic, zero throttle                        PACK  on 1.0   [ASSUMED]
  mast-gimbal RF suite, receive/relay (pd row)     12V  on 30.0   [pd.HOTEL_BASE_ITEMS, ASSUMED F.7A]
  dorsal antenna, standby                          24V  standby 5.0   [pd.HOTEL_BASE_ITEMS]
  SDR core (Zynq, C2 chain, converter idle)       PACK  on 12.0   [pd.P_CORE_W, ASSUMED there]
  C2 power amplifier, transmit increment           12V  tx 1.7   [pd.LINK_TX_RF_W / PA efficiency]
  cluster transmit term (F.7A, pd.EMCON)           24V  E0 0.0, E1 0.1, E2 34.3, E2A 51.4, E3 140.0   [pd.cluster_power less servo]
  gimbal steering servos (pd.EMCON)                24V  E0 0.0, E1 8.0, E2 16.0, E2A 16.0, E3 16.0   [pd.P_GIMBAL_SERVO_W]
  cluster cold heaters (F.7A)                      24V  cold 12.0   [pd.P_CLUSTER_HEATERS_W, CITED F.7A]
  fleet identification set: three radios, beacon on in every mode (idn)   12V  on 1.4, cold 2.4   [idn.ID_RAIL_W: bottom-up from the IFF package's currents and air time; cold adds idn.ID_HEATER_COLD_W (thermostat film heaters on the two E22 units)]
  Silvus mesh node, transmit permitted except in EMCON-0 (msh)   12V  on 17.4, rx 8.0   [msh.P_MEAN_ACTIVE_W: the vendor's published floor and ceiling draw, mean ASSUMED; rx is the vendor floor]
  EMCON modes are labelled E0, E1, E2, E2A (all six), E3. The aircraft's own avionics rows are
     the 26E's `sys` rows unchanged; the payload rows are layer 1's, by name.

  phase                                            s   24V   12V   8V   5V   raw  loss  PACK W     Wh
  pre-launch, self-test on internal power        120   9.8  80.6  3.0  3.7  14.5   9.4   120.9    4.0
  launch                                          60   5.0  70.1 17.0  3.7  14.5  10.7   121.0    2.0
  climb, masts deploying                         555  13.0  69.9  8.5  3.7  14.5   9.7   119.2   18.4
  station, EMCON-0 SILENT                      13666   5.0  60.4  3.4  3.7  14.5   7.4    94.4  358.4
  station, EMCON-1 MINIMAL                     13666  13.1  69.7  3.4  3.7  14.5   8.7   113.2  429.9
  station, EMCON-2 NORMAL                      13666  55.3  69.7  3.4  3.7  14.5  11.4   158.1  600.1
  station, EMCON-2 ALL-SIX                     13666  72.4  69.7  3.4  3.7  14.5  12.5   176.3  669.3
  station, EMCON-3 SURGE                       13666 161.0  69.7  3.4  3.7  14.5  18.2   270.5 1027.0
  station, cold corner, EMCON-2                13666  67.3  81.2  3.4  3.7  14.5  13.2   183.3  696.0
  descent, masts stowing                         250  13.0  64.9  5.1  3.7  14.5   8.6   109.8    7.6
  post-landing                                   300   5.0  46.7  3.0  3.7  14.5   6.1    79.1    6.6
  sortie hotel energy (all six phases, station at EMCON-2): 639 Wh over 4.15 h gate to gate; the
     flight part (climb, station, descent) is 626 Wh against the 500 Wh layer 1 charges at
     pd.HOTEL_W; the pre-launch self-test on internal power is 4.0 Wh.

  STATION HOTEL PER EMCON MODE AT THE PACK (W): this build-up against pd.hotel_w(mode)
  mode                     pd W    sys W  delta W  delta %  t_st h pd t_st h
  EMCON-0 SILENT           74.2     94.4    +20.2   +27.2%    4.05      4.13
  EMCON-1 MINIMAL          82.4    113.2    +30.9   +37.5%    3.97      4.10
  EMCON-2 NORMAL          124.5    158.1    +33.6   +27.0%    3.80      3.92
  EMCON-2 ALL-SIX         141.6    176.3    +34.7   +24.5%    3.73      3.86
  EMCON-3 SURGE           230.2    270.5    +40.3   +17.5%    3.42      3.55
  cold corner, EMCON-2    136.5    183.3    +46.8   +34.3%    4.06      4.26

  WATERFALL, layer 1 EMCON-2 hotel to this build-up (W at the pack)
    layer 1 pd.HOTEL_W (EMCON-2): +124.50 W (running 124.50 W)
    less the 26E 'layer-3 correction' row (its conversion loss is built up here): -2.21 W
       (running 122.29 W)
    avionics at the rail: 26E items (Jetson + carrier, FC/GNSS/air data, pitot at duty, servos,
       BMS, ESC) against layer 1's three rows: +5.62 W (running 127.91 W)
    C2 PA transmit at the telemetry duty (not in a layer-1 row): +0.03 W (running 127.93 W)
    fleet identification set at the rail: beacon on, three radios (idn; in no layer-1 row):
       +1.36 W (running 129.29 W)
    Silvus mesh node at the rail: transmit permitted, mean draw (msh; in no layer-1 row): +17.36
       W (running 146.65 W)
    conversion loss, avionics rails (12 V, 5 V, 24 V to the servo regulators): +5.29 W (running
       151.94 W)
    conversion loss, payload rails (12 V receive, 24 V dome and cluster): +6.14 W (running
       158.08 W)
    THIS BUILD-UP at the pack, EMCON-2: 158.08 W   (closes to 158.08 W)

  UPSTREAM FINDING 1 (pd.HOTEL_W, pd.hotel_w): the item build-up gives 158.1 W at EMCON-2
     against layer 1's 124.5 W (+33.6 W, +27.0%) — DOES NOT CONVERGE at the 26E's 2% rule. Layer
     1 holds the payload at the pack with no conversion; the 24 V and 12 V rails that feed the
     cluster, the dome and the receive suite cost 6.1 W, and the single 2.21 W correction row
     layer 1 carries was fitted to the conversion of a 60 W avionics-and-suite load, not to a
     cluster drawing 50 W. With the payload supplied pack-side (a lower bound, no payload
     converters) the figure is 151.9 W (+27.4 W): the avionics detail alone (+5.6 W) puts layer
     1 below it. The sign rests on one row: with the RF-suite row at the 14 W the 26E's own
     build-up gives the same item, the figure is 140.7 W (+16.2 W; UPSTREAM FINDING 5).
  HANDED TO LAYER 1 by calling pd.mission(hotel=158.08): cruise power 1091 W (pd 1057 W), on
     station 3.80 h (-7.7 min against pd.T_ONSTATION 3.92 h); at the lower bound 3.82 h. Layer
     1's published endurance and the fleet rotation built on it are optimistic by that amount
     until `mass` and `ops` take it.

  Bus current at the design hotel: 3.66 A at 43.2 V nominal; at EMCON-3 7.51 A at the 36 V soft
     cut (peak phase 270.5 W).

================================================================================================
2. THE NOSE BUS — voltages, current, power per EMCON mode at the SDR tray and each pylon
================================================================================================
  raw bus 43.2 V nominal, 50.4 V full, 36 V at the soft cut (pd26e), 35.62 V at the tray at the
     cut with cruise plus an EMCON-3 burst on the pack (35.3 A through the 10.91 mOhm of the
     12S22P pack). Converters: 24 V at eta 0.94, 12 V at eta 0.92 (the 26E's rails, ASSUMED
     class figures); the SDR core sits on the raw bus.
  connector     mode                   V  P mean W  P peak W  I mean A  I peak A  fuse A
  tray          EMCON-0 SILENT      43.2      50.0      51.7      1.16      1.45     2.0
  tray          EMCON-1 MINIMAL     43.2      58.6      63.3      1.36      1.78     3.0
  tray          EMCON-2 NORMAL      43.2     103.5     190.3      2.39      5.34     7.5
  tray          EMCON-2 ALL-SIX     43.2     121.7     251.1      2.82      7.05    10.0
  tray          EMCON-3 SURGE       43.2     215.9     281.5      5.00      7.90    10.0
  pylon_L       EMCON-0 SILENT      24.0       0.0       0.0      0.00      0.00     1.0
  pylon_L       EMCON-1 MINIMAL     24.0       8.1      10.9      0.34      0.45     1.0
  pylon_L       EMCON-2 NORMAL      24.0      25.1      65.1      1.05      2.71     5.0
  pylon_L       EMCON-2 ALL-SIX     24.0      33.7      93.7      1.40      3.90     5.0
  pylon_L       EMCON-3 SURGE       24.0      68.0      93.7      2.83      3.90     5.0
  pylon_R       EMCON-1 MINIMAL     24.0       0.0       0.0      0.00      0.00     1.0
  dom           EMCON-0 SILENT      24.0       5.0       5.0      0.21      0.21     1.0
  dom           EMCON-1 MINIMAL     24.0       5.0       5.0      0.21      0.21     1.0
  dom           EMCON-2 NORMAL      24.0       5.0       5.0      0.21      0.21     1.0
  dom           EMCON-2 ALL-SIX     24.0       5.0       5.0      0.21      0.21     1.0
  dom           EMCON-3 SURGE       24.0      25.0      33.6      1.04      1.40     2.0
  pylon_rx_12V  EMCON-0 SILENT      12.0      15.0      15.0      1.25      1.25     2.0
  pylon_rx_12V  EMCON-1 MINIMAL     12.0      15.0      15.0      1.25      1.25     2.0
  pylon_rx_12V  EMCON-2 NORMAL      12.0      15.0      15.0      1.25      1.25     2.0
  pylon_rx_12V  EMCON-2 ALL-SIX     12.0      15.0      15.0      1.25      1.25     2.0
  pylon_rx_12V  EMCON-3 SURGE       12.0      15.0      15.0      1.25      1.25     2.0
  fuse ratings (smallest standard rating >= 1.25 x the burst peak, worst mode): tray 10.0 A, pylon_L 5.0 A, pylon_R 5.0 A, dom 2.0 A, pylon_rx_12V 2.0 A
  Mode change: EMCON-0 to EMCON-3 burst is a 6.5 A step on the raw bus at the tray; the pack's
     resistance turns it into 71 mV of sag. The converters shall soft-start so no step exceeds
     pay's inrush limit (R-sys-LE-2); the pylon feeds are burst-limited by the masts' duty, not
     by the converter.
  The right pylon is listed only where it differs from the left (EMCON-1 powers one gimbal: the
     left carries it, the right one draws 0.0 W).
  Mean attribution at EMCON-2 (W at the pack): avionics 34.3 + identification set 1.48 + mesh
     node 18.87 + tray 103.5 = 158.1, the station hotel 158.1; the tray's draw is the nose bus,
     and it holds 65% of the aircraft's electrical load.

================================================================================================
3. THE HARNESS DELTA — the 26E loom, the runs the swap removes, the runs it adds
================================================================================================
  same rules as the 26E (sys26e): 3% round-trip drop, J <= 10 A/mm^2, AWG 8-28, signal AWG 26,
     Manhattan route x 1.10 + 0.30 m loops; power runs sized at the burst peak current of
     NOSE_BUS; payload coax at 45 g/m (LMR-200 class, the figure in pd.M_HARNESS_DELTA's note),
     the C2 coax at the 26E's RG-316 class 20 g/m.
  run                                                            m      A  AWG  drop wires      kg
  pack -> SDR tray raw feed (fused)                           0.77   7.90   18  0.7%     2  0.0305
  tray -> pylon L 24 V feed + CAN + interlocks                3.58   3.90   18  2.4%     7  0.1261
  tray -> pylon R 24 V feed + CAN + interlocks                3.58   3.90   18  2.4%     7  0.1261
  tray -> pylon L 12 V receive feed                           3.58   1.25   20  2.5%     2  0.0624
  tray -> pylon R 12 V receive feed                           3.58   1.25   20  2.5%     2  0.0624
  tray -> pylon L coax, one per mast                          3.58   0.00    -  0.0%     3  0.5569
  tray -> pylon R coax, one per mast                          3.58   0.00    -  0.0%     3  0.5569
  tray -> dorsal antenna 24 V + CAN + interlocks              3.33   1.40   23  2.6%     7  0.0694
  tray -> dorsal antenna coax                                 3.33   0.00    -  0.0%     1  0.1807
  forward module -> pack power link (its share of climb)      0.77  14.40   15  0.6%     2  0.0470
  forward module BMS sense (12S taps, NTC, CAN), separate     0.77   0.00    -  0.0%    17  0.0509
  Jetson <-> SDR core Ethernet + serial                       1.24   0.00    -  0.0%    12  0.0489
  flight controller <-> SDR core (EMCON state, inhibit)       1.29   0.00    -  0.0%     6  0.0310
  catapult shoe weight-on-shoe -> tray TX inhibit             1.67   0.00    -  0.0%     3  0.0234
  C2 coax, SDR core -> belly element                          0.39   0.00    -  0.0%     1  0.0217
  ADDED                                                       35.0                          1.9941
  REMOVED with the Starlink, the turret and the old mast/dome feeds:
  PDU -> Starlink 48 V (its converter at the PDU)             0.94   0.83   27           2 -0.0165
  Jetson <-> Starlink Ethernet                                0.94   0.00    -           8 -0.0326
  PDU -> gimbal 24 V (cryo cool-down + slew)                  1.24   3.96   21           2 -0.0272
  Jetson <-> gimbal Ethernet + control                        1.24   0.00    -          12 -0.0489
  PDU -> mast pod L 12 V + data                               2.76   1.31   21           6 -0.0661
  PDU -> mast pod R 12 V + data                               2.76   1.31   21           6 -0.0661
  C2 radio -> mast antenna L (coax)                           2.76   0.00    -           1 -0.0748
  C2 radio -> mast antenna R (coax)                           2.76   0.00    -           1 -0.0748
  PDU -> dome mast 24 V + CAN                                 2.39   1.60   24           4 -0.0368
  REMOVED                                                                                        -0.4438
  NET DELTA                                                                                      +1.5503
  UPSTREAM FINDING 3 (pd.M_HARNESS_DELTA): layer 1's row 'cluster coax + CAN + PA feed (harness
     delta)' (layer-1 estimate (this file)) carries 0.450 kg at x 0.887 m; the runs built by
     gauge add 1.994 kg (+1.544 kg) with centroid x 0.903 m. Layer 1 adds the cluster's runs and
     takes nothing out: the 26E's own runs for the Starlink 48 V feed and Ethernet, the gimbal
     24 V feed and Ethernet, the C2 coax to the pods and the PDU feeds to the pods and the dome
     (0.444 kg) leave with the hardware they served, so the 'harness' row (2.130 kg, 26E) is
     over by that much and the net is +1.550 kg. The whole 26E-LE loom is 3.641 kg against the
     26E's 2.091 kg (same rules). `mass` takes the two rows from here.
  the heaviest feed is 'forward module -> pack power link (its share of climb)' at 14.4 A: AWG
     15, 0.6% drop, 8.7 A/mm^2 on 0.77 m; its fuse is 10 A.

================================================================================================
4. THE PACK AS A SYSTEM — 12S22P: main module 12S18P + four forward strings on separate sense
================================================================================================
  12S22P, 140.8 Ah per group, 6,083 Wh nominal / 5,170 Wh usable (26E 4,977 / 4,230); 264 cells (26E 216)
  cell current 1.15 A cruise, 3.60 A climb (rated 12 A); 26E: 1.62 / 4.40 A
  balancing: 1% group mismatch = 1.41 Ah; passive 0.15 A needs 9.4 h, active 1.5 A needs 0.94 h, against a 4.5 h field charge -> ACTIVE BALANCING REQUIRED (R-sys-LE-4)

  MODULE JOIN (the forward module on its own sense harness)
    R_module = S R_dc / P: main 13.33 mOhm (18 strings), forward 60.00 mOhm (4 strings); in parallel 10.909 mOhm = pd.PACK R_pack 10.909 mOhm
    join cable 0.77 m of AWG 15 = 16.00 mOhm in the forward leg: the forward module takes 14.9% of the current against 18.2% by capacity; a forward cell carries 0.82 x a main-module cell
  A module closed onto the bus at an open-circuit difference dV drives dV / (13.3 + 60.0 + 16.0
     mOhm) through the four strings; their charge-rate ceiling (0.5 C x 6.4 Ah x 4) is 12.8 A,
     reached at 1.14 V pack-level (95 mV per cell, 9.5 % SOC on the 10 mV/% mid-band slope).
     Join at no more than 50% of it: 0.57 V, 4.8 % SOC (R-sys-LE-4); the nose BMS reads its own
     12 taps and two thermistors and reports to the main BMS over CAN, so a module is never
     closed on a sense fault.

  SOC over a 4.02 h flight of 108.8 Ah: coulomb counting 0.47% of capacity (29 Wh; 26E 0.43%); voltage lookup 2.7% at the knee, 8% mid-band
  the reserve is 470 Wh (10%); the count error takes 6% of it
  cut-off at 3.0 V/cell under load, cruise, +25 C         : IR drop  23.0 mV -> 0.8% stranded (47 Wh)
  cut-off at 3.0 V/cell under load, climb, +25 C          : IR drop  72.0 mV -> 2.4% stranded (146 Wh)
  cut-off at 3.0 V/cell under load, climb, +5 C floor     : IR drop 180.0 mV -> 6.0% stranded (365 Wh)

  charger                         A   limited by  h to full  kWh AC  L petrol
  field 1.5 kW                 29.8      charger       4.49    5.71      3.14
  big 3.0 kW                   59.5      charger       2.25    5.71      3.14
  cell-limited 3.55 kW         70.4      charger       1.90    5.71      3.14
  the 26E on its 1.5 kW charger: 3.67 h, 4.67 kWh AC, 2.57 L per sortie; generator at 0.55 L/kWh, charger eta 0.92
  UPSTREAM FINDING 2 (pd.T_RECHARGE_H): layer 1 carries 1.0 h between sorties (F.7LE section 5,
     CITED). The pack's own charge-rate ceiling (0.5 C, 70 A) needs 1.90 h even on a 3.5 kW
     charger, and 4.5 h on the field 1.5 kW one. 1.0 h is therefore a PACK SWAP time, not an
     in-place charge: the field kit charges packs off the aircraft. Fleet to hold 3 up: layer 1
     5 airframes (cycle 5.33 h); at the corrected hotel with a 1.0 h swap 5 (need 4.11);
     charging IN PLACE at the cell limit plus 20 min 6 (need 5.08); on the field charger 8.
  With swapping, a pack is out of circulation 6.38 h (sortie 4.15 h + charge 1.90 h + 20 min),
     so 5 airframes on a 5.20 h cycle need 7 packs and 3 chargers at the cell limit; the fleet
     flies 0.96 sorties per hour and the generator burns 3.0 L/h at 3.14 L per sortie (5.71 kWh
     AC each). `ops` owns the field count (26E: 6 packs).

================================================================================================
5a. THE AIRCRAFT'S OWN COMMAND LINK — Friis at the layer-1 range, against the ledger margin
================================================================================================
  915 MHz (the 26E's stated band, ASSUMED), 0.5 W conducted (27.0 dBm, pd.LINK_TX_RF_W) into a 2
     dBi belly element, the GCS 12 dBi on a 10 m mast, cables 1 dB each end, NF 5 dB, 115.2
     kbit/s in 200 kHz, SNR 12 dB: sensitivity -104.0 dBm. Antenna station x 0.220 y 0.000 z
     -0.160 m (closure panel, ASSUMED). Radiated level at the aircraft's own antenna 28.0 dBm
     (the aircraft's link, not the payload's).
    at the transit leg              8.0 km  FSPL  109.7 dB  rx   -70.7 dBm  margin  +33.2 dB MET
    at 50 km (layer 1)             50.0 km  FSPL  125.7 dB  rx   -86.7 dBm  margin  +17.3 dB MET
    at the radio horizon          143.4 km  FSPL  134.8 dB  rx   -95.8 dBm  margin   +8.2 dB below the fade rule
  UPSTREAM FINDING 4 (pd.LINK_MARGIN_DB_LEDGER): the Friis budget at 50 km gives +17.32 dB
     against the ledger's 5.97 dB (key FISCHER26E_LINK_BUDGET_50KM, CITED): +11.35 dB DOES NOT
     REPRODUCE. The ledger's inputs are not in the package. The same budget gives the ledger
     figure at 3.38 GHz (a carrier 3.7x higher), or with 11.4 dB of extra loss (belly-element
     blockage by the wing and pylons, a lower-gain antenna, a longer cable run) — `ops` must say
     which band the link is licensed in; the aircraft is built to the Friis figure here and the
     ledger figure is the worst case to survive (R-sys-LE-6).
  Range at the 10 dB fade rule: 116 km power-limited, radio horizon from 1,000 m AGL to a 10 m
     mast 143 km (26E from 3,200 m: 246 km) -> 116 km (power-limited); at the ledger margin the
     power limit would be 185 km. The 26E's 1 W gave 164 km.
  WHAT STARLINK'S REMOVAL REMOVES: the beyond-line-of-sight path. The 26E had two paths
     (Starlink backhaul, C2 direct RF); the 26E-LE has 1. Loss of both was 4.9e-06/FH (2 x 1e-03
     x 1e-03 x sortie); loss of the one now is 1e-03/FH, 204x the 26E's, and 4.2e-03 per 4.15 h
     sortie. Loss of C2 is now loss of the aircraft's only link: the contingency is autonomous
     (R-sys-LE-9), and the C2 chain shares the SDR tray, 57 mm from the forward pack module
     (section 7).

================================================================================================
5b. GNSS AND COEXISTENCE — what the airframe requires of any emitter fitted to it
================================================================================================
  GNSS receiver 0.8 W (26E class figure) on the 5 V rail, antenna dorsal at x 0.42 y 0.00 z 0.14
     m (the 26E's station, ahead of the removed Starlink); L1 1575.42 MHz CITED. In-band limit
     at the port: noise -108.9 dBm (2.05 MHz, NF 2 dB) + INR -10 dB = -118.9 dBm; blocking -30
     dBm. C2 receiver: -116.0 dBm noise, in-band limit -126.0 dBm, blocking -25 dBm.
  Source level: one mast 10.0 W RF = 40.0 dBm conducted (CITED F.7A: 10 W per mast, 35 %
     wall-to-RF, layer 1's P_MAST_ELEC_W); the aircraft's own C2 PA 27.0 dBm. Carrier bands
     tried (ASSUMED, the payload band is the integrator's): 150, 433, 915, 2400, 5800 MHz.
     Coupling: free space between isotropic points, floor at 4 pi d / lambda = 2 (near field).
  emitter -> victim     sep m  cpl dB  need dB  rejection dB  at MHz  spur dBm  spur dBc
  pylon_L -> gnss        1.90    21.5     70.0          48.5     150     -76.9    -116.9
  pylon_R -> gnss        1.90    21.5     70.0          48.5     150     -76.9    -116.9
  dom -> gnss            2.27    23.1     70.0          46.9     150     -75.4    -115.4
  tray -> gnss           0.33     6.2     57.0          50.8     150     -92.2    -119.2
  pylon_L -> c2          2.03    22.1    166.0          42.9     150     -88.2    -128.2  co-band: 128 dB beyond coupling
  pylon_R -> c2          2.03    22.1    166.0          42.9     150     -88.2    -128.2  co-band: 128 dB beyond coupling
  dom -> c2              2.49    23.9    166.0          41.1     150     -86.4    -126.4  co-band: 126 dB beyond coupling
  REQUIREMENT (R-sys-LE-7): (a) the GNSS port carries a band filter giving at least 51 dB of
     rejection outside 1575 MHz +/- 1.0 MHz and the C2 receiver 43 dB outside its channel
     (out-of-band carriers only); (b) no emitter's out-of-band level at the GNSS port may exceed
     -92 dBm (worst separation) nor at the C2 port -88 dBm, which is a spurious level at the
     emitter's own port of that many dBm in the victim's band; (c) 3 of the 3 C2 pairs are
     co-band if a payload carrier falls on 915 MHz, needing 128 dB beyond the coupling: no
     filter helps there, the frequency plan and the TX inhibit must. `pay` owns the emitter side
     (pay.ISOLATION_REQ_DB, pay.RX_PROTECTION) and must meet or exceed these; the airframe fits
     the filters on its own receivers.
  EMCON-0 is a hardware line: with it asserted the 24 V cluster rail is open at the tray and
     every PA is without supply; acceptance: rail leakage <= 1.0 mA at the pylon connector
     (R-sys-LE-8). The aircraft's own C2 PA is not on that rail: it is the link.

================================================================================================
6. AEROSERVOELASTIC — the roll-loop ceiling at the 26E-LE's plant (the ceiling for `fcs`)
================================================================================================
  roll inertia: mass-statement sum 57.82 kg m^2 (26E 57.80), ratio 1.000; dyn's 26E figure 57.40
     kg m^2 scaled -> 57.42 kg m^2 (PLACEHOLDER until `dyn` is built for the EW fit).
  plant at 17.90 m/s TAS, rho 1.058 kg/m^3, q 169.4 Pa (26E 169.9 Pa): L_p -638.9 N m s/rad (26E
     -571.8), L_da 1351.9 N m/rad (26E 1355.5); roll mode tau 0.091 s (26E 0.102), break 10.94
     rad/s (26E 9.79); steady roll gain 121 deg/s per rad (26E 136).
  structural modes, the 26E's flutter figures (frame, wing, booms and pod masses frozen): wing
     first bending 6.96 Hz [flutter.NOTCH_WING_HZ], loaded boom 5.39 Hz [flutter.F_TAIL_HEAVE];
     the governing mode is the 5.39 Hz one. The EW fit moves the roll inertia, not the modes of
     a frozen wing: R-SD-LE-12 and R-SD-GVT-1 stand.
  case                                          wc rad/s   wc Hz
  roll-control rule (2 x break)                    21.87    3.48
  structural rule f_struct / 5                      6.77    1.08
  band flutter   5.72- 8.20 Hz, notch zp 1.0 (grid)         none    0.00   phase cost   0.0 deg
  band flutter   5.72- 8.20 Hz, notch zp 1.5 (grid)         none    0.00   phase cost   0.0 deg
  band flutter   5.72- 8.20 Hz, notch zp 2.0 (grid)         none    0.00   phase cost   0.0 deg
  band flutter   5.72- 8.20 Hz, notch zp 2.74 (BEST)        3.27    0.52   phase cost  20.0 deg
  band gvt       6.26- 7.66 Hz, notch zp 1.0 (grid)         3.14    0.50   phase cost   7.4 deg
  band gvt       6.26- 7.66 Hz, notch zp 1.5 (grid)         6.16    0.98   phase cost  20.9 deg
  band gvt       6.26- 7.66 Hz, notch zp 2.0 (grid)         6.43    1.02   phase cost  27.6 deg
  band gvt       6.26- 7.66 Hz, notch zp 1.45 (BEST)        6.07    0.97   phase cost  20.0 deg
  CEILING FOR `fcs`: the band-consistent admissible crossover on the post-GVT band (R-FCS-2
     gate) is 6.07 rad/s (0.97 Hz), found by a continuous search in the notch width at the 20
     deg phase budget (before the GVT the band is wider and a notch of zp 2.74 admits only 3.27
     rad/s) (the parent's three-point grid returned 3.14 rad/s: its zp 1.5 spends 20.9 deg, so
     the grid falls to zp 1.0, a staircase). With the structural rule at 6.77 rad/s the loop may
     use 6.07 rad/s (0.97 Hz). The 26E: 5.81 / 6.77 rad/s on its break 9.79. The wing mode is
     the limit and the GVT is the gate before first flight.
  ROLL RULE, TWO BASES. (1) The parent's roll-rate crossover rule (crossover >= 2 x break =
     21.87 rad/s) is NOT MET by 3.6x against the 6.07 rad/s ceiling: it is an ASSUMED rule of
     thumb that sits above the structural ceiling by construction (21.87 vs 6.77 rad/s on the
     frozen 5.39 Hz mode), and no loop design closes it. It is kept, as a stated shortfall, not
     as the gate. (2) The handling basis, MIL-F-8785C para 3.3.1.2 Level 1 Class I, roll-mode
     time constant: Category B (cruise, loiter) <= 1.4 s, floor 0.71 rad/s; Category C (rail
     launch, recovery) <= 1.0 s, floor 1.00 rad/s. The gate takes the stricter, Cat C: the
     airframe alone is 0.091 s (inside), and a crossover of 1.00 rad/s (equivalent lag 1/w_c)
     already meets the limit, so the admissible band is 1.00-6.07 rad/s -> NON-EMPTY. `fcs`
     shall land inside it.
  BASIS: MIL-F-8785C para 3.3.1.2, Table VII p.23 (primary, supplied by the owner): 'The
     roll-mode time constant, tau_R, shall be no greater than the appropriate value in table
     VII.' Class I: Cat A 1.0/1.4/10 s, Cat B (all classes) 1.4/3.0/10 s, Cat C 1.0/1.4/10 s
     (Levels 1/2/3). MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 gives the same Level 1 limits.
     Secondary, corroborating: NASA NTRS 19860021266 Table 5, FAA DOT 57625 Table 10, Cook,
     Flight Dynamics Principles. Category C in MIL-F-8785C (p.3) is takeoff, catapult takeoff,
     power approach, wave-off and landing; reading the rail launch and the recovery as Cat C is
     this package's analogy, and the floor is the Cat C 1.0 s limit. Class I is taken by analogy
     for a 61 kg UAV. SIZE: MIL-HDBK-1797 p.523-524 finds 'no strong evidence in existing data
     or theory for allowing this value to increase with airplane size or mission', which
     supports 1.0 s without scaling for a small vehicle; it does not extend the limit to UAVs,
     and p.836 states 'Remotely piloted vehicles are not covered.' UPPER BOUND (information):
     MIL-HDBK-1797 p.533 reports pilot ratings degrading when 1/tau_R exceeds 3 rad/s (roll
     ratcheting, in the Level 3 discussion). The airframe alone is 1/tau_R = 10.94 rad/s
     (above); the band's upper end, the design crossover, is 6.07 rad/s (above); only 1.00-3.00
     rad/s of the band sits under it. Ratcheting is a pilot-in-the-loop effect and the 26E-LE
     flies its roll loop without a pilot, so this is a note, not a gate. SCOPE: MIL-F-8785C is
     written for manned airplanes and STANAG 4671 (USAR) starts at 150 kg; the binding code for
     a Light UAS under 150 kg is STANAG 4703 / AEP-83 (UL.47, UL.50.2, with UL.42 and UL.46),
     which is qualitative, sets no time-constant limit and names launch and landing; the numbers
     here are an analogy that the literature (Cotting, VT 2010, ADA522745; Kim, AFIT 2016) says
     does not transfer directly to an autonomous UAV. CAVEAT: MIL-F-8785C puts reconnaissance in
     Cat A (Class I Level 1 also 1.0 s); the ISR orbit is taken as Cat B because the sensor
     loop, not a pilot, flies it, an argument the parent does not make. The Cat A limit equals
     the Cat C one, so the gate floor does not move either way.
  RULE EDGE: the widest notch (zp 1.90) reaches 6.45 rad/s but spends 26.5 deg of phase at
     crossover against the 20 deg budget (the 26E's rule, ASSUMED). The loop gain is nearly flat
     near crossover, so the crossover is an ill-conditioned metric for this loop: a few percent
     of gain moves it by a rad/s or more. `fcs` takes 0.97 Hz as the ceiling and the 1.03 Hz
     figure as what a notch design with a larger budget could reach.

================================================================================================
7. FUNCTIONAL HAZARD ASSESSMENT — top level, stated rates against a stated objective
================================================================================================
  objectives (JARUS AMC RPAS.1309 issue 2, light class, the 26E's ASSUMED): catastrophic 1e-06, hazardous 1e-05 per FH; sortie 4.15 FH (26E 2.45)
  hazard                              rate /FH  class         mitigation                               cat /FH   26E cat
  H1 loss of thrust                    5.5e-04  hazardous     glide + forced recovery                  5.5e-06   5.5e-06
  H2 loss of C2, the only link         1.0e-03  hazardous     autonomous return + recovery             1.0e-05   4.9e-08
  H3 pack thermal runaway              1.5e-07  catastrophic  none in flight (barriers: R-sys-LE-12)   1.5e-07   1.2e-07
  H4 gimbal failure                    5.0e-04  minor         mission abort                            0.0e+00   0.0e+00
  H5 recovery failure                  2.4e-03  catastrophic  none (it IS the landing)                 2.4e-03   4.1e-03
  H6 loss of control (FC, servo)       1.1e-03  catastrophic  parachute if commanded                   1.1e-05   1.1e-05
  H7 pylon release in flight           1.0e-04  major         controllable on the aileron reserve      0.0e+00         -
  SUM catastrophic                                                                                     2.4e-03   4.1e-03  vs 1e-06 -> FAILED by 2435x
  with a drop-tested recovery at 1e-03/deployment: 2.7e-04 /FH -> STILL FAILED by 267x
  The recovery system is demanded on every flight: 2.4e-03/FH now, 2.4e-04 after qualification
     (a 4.15 h sortie against the 26E's 2.45 h). The objective is out of reach of this
     architecture exactly as it was for the 26E; the honest objective is a ground-risk one
     (SORA), which `ops` owns.
  H1 loss of thrust: glide 14.9 km from 1,000 m AGL at 61.41 kg (26E from 3,200 m: 47.7 km), so
     a recovery point beyond that is not reachable; the station sits 8 km from the launch site.
  H2 loss of C2: no Starlink fallback. The rate is the link's own 1e-03/FH, 204x the 26E's
     4.9e-06/FH for losing both; its catastrophic contribution 1.0e-05/FH is 10x the 1e-06
     objective on its own (the 26E's 4.9e-08) and 0.4% of the sum. The autonomy that makes it
     that small is a stated 1e-02 failure probability with no demonstration yet (R-sys-LE-9).
  H3 pack thermal runaway: 264 cells (48 forward, 216 main) store 6.08 kWh; a full runaway
     releases 24 MJ at 4 kJ/Wh, the forward module alone 4.4 MJ, one cell 92 kJ. Rate 1.5e-07/FH
     (264 cells at 1e-11 x 100 unqualified x 0.5; 26E 1.2e-07), inside the objective on its own.
  PROPAGATION PATH: the forward module is 57 mm (centroid to centroid) from the SDR tray in the
     same well and 328 mm forward of the main module. A runaway in the forward module
     (2.6e-08/FH) reaches the tray first: it takes out the C2 chain that lives in the core, so
     the one link and the pack event fail together, and the lost-link contingency of H2 is not
     available. The tray cannot be treated as an independent path; R-sys-LE-12 puts a barrier
     and a vent between the module and the tray and between the two modules.
  H7 pylon release: a pylon with its pod (0.75 kg at 1.50 m) leaving in flight is 11.0 N m of
     roll moment at 1 g; the aileron held at 10 deg gives 236 N m: 21x, controllable (the
     structural side of the fuse is R-SD-LE-3's 40-80 N band).
  ground impact: 18 kJ at V_D 24.0 m/s; the airframe is 61.4 kg

================================================================================================
8. REQUIREMENTS-COMPLIANCE MATRIX — the 26E's that stand, layer 1-2's R-LE and R-SD-LE, and R-sys-LE
================================================================================================
  id            owner         status          
  R-PD-MASS     mass          analysis-only   
      common part, stands; MTOW 61.41 kg (26E 61.57); layer-3 rows replace layer-1 estimates one
      by one
  R-PD-VC       sd            complied        
      common part, stands; cruise 17.90 m/s TAS at the station (16.63 EAS); V-n rebuilt (sd)
  R-PD-CELL     programme     open            
      common part, stands; no change on the 26E-LE
  R-PD-MOTOR    prop/install  open            
      common part, stands; no change on the 26E-LE
  R-PD-CG       pd/mass       analysis-only   
      common part, stands; R-LE-CG: four forward strings close the aft margin (0.164 of MAC)
  R-PD-PROP     prop          analysis-only   
      common part, stands; no change on the 26E-LE
  R-PD-PACK-T   env           analysis-only   
      common part, stands; film interface covers both modules: the forward module has its own
      thermistors and film
  R-PD-FILLET   loft          open            
      common part, stands; no change on the 26E-LE
  R-PD-MAST     sys/loft      analysis-only   
      common part, stands; no change on the 26E-LE
  R-PD-VOL      loft          not raised      
      common part, stands; the forward module holds 4 of the 8 strings the well takes in one
      layer
  R-SD-NP       dyn/isr       open            
      common part, stands; no change on the 26E-LE
  R-SD-SHOE-1   install/lam   open            
      common part, stands; no change on the 26E-LE
  R-SD-PACK-1   install/lam   analysis-only   
      common part, stands; no change on the 26E-LE
  R-SD-BOOM     flutter       analysis-only   
      common part, stands; no change on the 26E-LE
  R-SD-FLUT-1   flutter       open            
      common part, stands; V_flutter >= 1.2 V_D = 28.8 m/s EAS, mast pods as 0.60 kg
      (R-SD-LE-12)
  R-SD-GVT-1    programme     open            
      common part, stands; no change on the 26E-LE
  R-SD-REEF     rec           analysis-only   
      common part, stands; no change on the 26E-LE
  R-SD-XWIND    ops           does not comply 
      common part, stands; fins hold 3.5 m/s (sd) against the launch crosswind
  R-SD-REC-MASS rec/mass      analysis-only   
      common part, stands; no change on the 26E-LE
  R-SD-TRIM     sd            not raised      
      common part, stands; no change on the 26E-LE
  R-LE-CG       pd/mass       complied        
      4 forward strings close the balance: aft margin 0.164 of MAC against the gate 0.050
  R-LE-E        pd/sys        analysis-only   
      endurance 3.92 h is a result of the closure; at this module's hotel 3.80 h
  R-LE-PAGES    pd            open            
      the F.7LE, F.7A and F.3 pages change as layer 1 lists; this module adds the figures of its
      findings
  R-LE-PANEL    loft/lam      open            
      the closed well is faired flush into the OML; the belly C2 element sits in the panel
  R-SD-LE-1     sd/lam        complied        
      The frozen wing holds at the EW fit: least strength margin +0.728 (web_buckle) on the
      governing fit 'masts removed (workshop swap' at 2229 Nm; tip at (see sd)
  R-SD-LE-2     lam           open            
      `lam` qualifies the mast-gimbal hardpoint to: 40 N down (flight ult), 79 N fwd + 9.5 Nm
      (crash), 6.2 N drag at V_D, 0.34 Nm slew torque (ult).
  R-SD-LE-3     lam/sd        open            
      The pylon-to-wing joint is a designed FUSE: releases upward between 40 and 80 N (1.0-2.0 x
      flight ult), so a mast-pod ground strike at 4.1 deg roll (see sd)
  R-SD-LE-4     lam/rec       open            
      DOM: (a) a bonded doubler under the 4 x M4 base, face pull-through >= 27 N per bolt; (b)
      `rec` proves the canopy bridle clears the DOM 0.30 m behind (see sd)
  R-SD-LE-5     install/lam   analysis-only   
      Forward tray (4.27 kg: module + core) hangs from the gimbal bulkhead at x 0.371 m, 139 mm
      cantilever: 565 N fwd + 46 Nm, 283 N down + 39 Nm, 94 N (see sd)
  R-SD-LE-6     ops/install   open            
      Launch fatigue, new path: 246 N aft per launch on the tray (5.87 g corner peak); the main
      pack's 886 N (26E R-SD-SHOE-1) stands
  R-SD-LE-7     lam/rec       open            
      Closure panel: proof to 318 Pa both ways (17 N, 8 fasteners), framed to the bulkhead,
      carrying the nose crush block's landing reaction `rec` (see sd)
  R-SD-LE-8     prop/fcs      analysis-only   
      `prop`/`mass` carry CD_TRIM_CRUISE 0.00249 (+47 W, -9.9 min); a -1.72 deg tail shim (i_t
      -7.22) is the priced option (0.00236); `fcs` carries -3.13 (see sd)
  R-SD-LE-9     dyn/fcs       analysis-only   
      `dyn`/`fcs`: gimbal disturbances — 0.454 Nm yaw (pair slewing), 2.75 Nm yaw (one pod
      broadside at V_C) = 0.87 deg rudder; gyro 19.5 mNm.
  R-SD-LE-10    rec           open            
      `rec`: airbag stroke >= 327 mm at 0.65 efficiency onto 6 g (pack), contact plane = belly
      (held 327 mm up, 26E 471); canopy S_o 60.71 m^2; reefing as (see sd)
  R-SD-LE-11    fcs/ops       open            
      Gimbal stow interlock before deployment: az aft, el 0 (a mast at el -45 reaches z -202 mm,
      below the belly at -133); `fcs`/`ops`.
  R-SD-LE-12    flutter       open            
      `flutter`: V_flutter >= 28.83 m/s EAS (1.2 V_D), mast pods as 0.60 kg at 1.50 m;
      R-SD-GVT-1 stands.
  R-sys-LE-1    sys/pay       open            
      station hotel at the pack on the bench, payload on its stated loads: EMCON-0 <= 99 W,
      EMCON-2 <= 166 W, EMCON-3 <= 284 W (+5%); layer 1 takes 158.1 W for 124.5 W
      (pd.mission(hotel=...), -7.7 min)
  R-sys-LE-2    pay/install   open            
      nose bus: raw 35.6-50.4 V at the tray, 24 V within 3% at the pylon at burst; fuses 10 A
      tray, 5 A pylon, 2 A dorsal; soft start so a mode step (6.5 A) stays inside pay's inrush
      limit
  R-sys-LE-3    sys/mass      analysis-only   
      harness: added runs 1.994 kg (layer 1 0.45), removed 0.444 kg, net +1.550 kg; the built
      loom within 5% of 3.641 kg
  R-sys-LE-4    install/sys   open            
      forward module on its own sense: join at <= 0.57 V (4.8% SOC) open-circuit difference,
      join cable <= 16 mOhm, active balancing >= 1.5 A, IR-compensated cut at 3.0 V, SOC error
      <= 3% at recovery
  R-sys-LE-5    sys/ops       open            
      charge: 1.90 h at the cell limit (70 A), 4.5 h on 1.5 kW; pd.T_RECHARGE_H 1.0 h is a swap;
      7 packs and 3 chargers for 5 airframes; no charge below +5 C
  R-sys-LE-6    sys/ops       open            
      C2 link: >= 10 dB at 50 km over 360 deg of azimuth and +/-20 deg of bank with the payload
      in EMCON-3 (Friis +17.3 dB; the ledger's 5.97 dB the floor); belly element in the closure
      panel
  R-sys-LE-7    sys/pay       open            
      coexistence: GNSS port rejection >= 51 dB and C2 port >= 43 dB out of band; emitter
      out-of-band level <= -92 dBm at the GNSS port and -88 dBm at the C2 port; a payload
      carrier near 915 MHz is excluded by the frequency plan
  R-sys-LE-8    pay/sys       open            
      EMCON-0 is a hardware line: asserted, the 24 V cluster rail is open at the tray, leakage
      <= 1.0 mA at each pylon connector; the shoe holds TX inhibit until separation
  R-sys-LE-9    fcs/ops       open            
      loss of C2 (the only link, 1e-03/FH): autonomous return to the recovery point inside the
      15 km glide radius, failure probability <= 1e-02, demonstrated in HIL and one live flight
  R-sys-LE-10   fcs/flutter   open            
      roll loop crossover in 1.00-6.07 rad/s (0.16-0.97 Hz): the floor is MIL-F-8785C para
      3.3.1.2 Level 1 Class I Cat C for rail launch and recovery (roll-mode lag <= 1.0 s; Cat B
      cruise/loiter <= 1.4 s, floor 0.71 rad/s), applied by analogy: the binding code below 150
      kg is STANAG 4703 / AEP-83 UL.47 and UL.50.2, qualitative, with no time-constant limit;
      the ceiling the 5.39 Hz mode and the notch phase budget; |L| <= -8 dB at every
      GVT-measured mode, PM >= 45 deg, GM >= 6 dB. The parent's roll-rate crossover rule asks
      21.9 rad/s and is not met by 3.6x on any loop this wing allows (informational)
  R-sys-LE-11   ops/rec       does not comply 
      catastrophic rate 2.4e-03/FH vs 1e-06; recovery <= 1e-02/deployment (230 failure-free
      drops at 90%); a SORA ground-risk case replaces the 1309 number
  R-sys-LE-12   install/sys   open            
      thermal barrier: a single-cell runaway in the forward module shall not propagate to the
      SDR tray (57 mm) or the main module (328 mm) in a nail test; vent sized for 48 cells; the
      tray's C2 chain stays up through the nail test
  RETIRED with the turret, the MWIR and the Starlink (5):
    R-PD-GIMBAL-G: the cooled-MWIR turret is removed
    R-PD-MWIR: no MWIR sensor on the 26E-LE
    R-PD-SL-T: the Starlink terminal is removed
    R-PD-TURRET: the turret C_D build-up is removed (the closed well is flush, R-LE-PANEL)
    R-SD-GIMBAL-LAND: no proud ball: recovery with a closed well (R-SD-LE-10)
  the 26E's R-SYS-* (16) are superseded: R-SYS-1 -> retired: Starlink thermal; R-SYS-7 ->
     retired: Starlink cone and bank; R-SYS-8 -> retired: Starlink uplink; R-SYS-2 ->
     R-sys-LE-1; R-SYS-3 -> R-sys-LE-4; R-SYS-4 -> R-sys-LE-4; R-SYS-5 -> R-sys-LE-4; R-SYS-6 ->
     R-sys-LE-5; R-SYS-9 -> R-sys-LE-10; R-SYS-10 -> R-sys-LE-12; R-SYS-11 -> R-sys-LE-11;
     R-SYS-12 -> R-sys-LE-9; R-SYS-13 -> R-sys-LE-11; R-SYS-14 -> R-sys-LE-3; R-SYS-15 ->
     R-sys-LE-6; R-SYS-16 -> R-sys-LE-3
  COUNT: 48 requirements stand or are added (26E: 41) — complied 3, analysis-only 14, open 27, does not comply 2, not raised 2
  of which the 26E's common parts 20, layer 1 R-LE 4, layer 2 R-SD-LE 12, this file 12; retired 5, superseded 16

================================================================================================
DELTA AGAINST THE 26E (the 26E column is read live from fischer26e_sys and its parents)
================================================================================================
  quantity                                                                           26E    26E-LE
  station hotel EMCON-0 silent, W at the pack (26E: steady station, Starlink o     132.2     94.41
      cause: no Starlink or cryocooler; the payload receives and the core runs
  station hotel EMCON-1, W at the pack (26E: steady station)                       132.2     113.2
      cause: one gimbal steers, the low-power transmit at its small duty
  station hotel EMCON-2 design, W at the pack (26E: relay-active)                    151     158.1
      cause: four masts at the EMCON-2 duty and both gimbals steer; payload on 24 V and 12 V
        rails
  station hotel EMCON-2 all six, W at the pack (26E: relay-active)                   151     176.3
      cause: all six masts at the EMCON-2 duty
  station hotel EMCON-3 surge, W at the pack (26E: EW-active on the dome)          167.7     270.5
      cause: all seven at the surge duty for the surge dwell
  station hotel, cold corner EMCON-2, W at the pack (26E: with the bare-fairin     161.4     183.3
      cause: cluster heaters 12 W replace the Starlink fairing heater
  hotel figure layer 1 carries, W (pd.HOTEL_W)                                     132.2     124.5
      cause: layer 1's payload swap; this module's build-up is the EMCON-2 row above
  on-station time at the design hotel, h (26E at 3,200 m AGL)                      1.602     3.796
      cause: the lower station, the larger pack, the corrected hotel (layer 1: pd.T_ONSTATION)
  sortie hotel energy, Wh (all six phases)                                         327.9     638.7
      cause: no cool-down on the ground; a longer station
  pack cells                                                                         216       264
      cause: four forward strings, 12S22P
  cell current at cruise, A                                                        1.618     1.148
      cause: more strings share the current
  harness mass, kg (whole loom, same rules)                                        2.091     3.641
      cause: coax to the masts and the dome, tray feeds, forward-module link; Starlink and
        turret runs out
  field charge time on 1.5 kW, h                                                   3.674     4.491
      cause: 5,170 Wh against 4,230 Wh
  generator fuel per sortie, L                                                     2.567     3.138
      cause: same cause
  aircraft links (count)                                                               2         1
      cause: Starlink removed; one path
  C2 margin at the layer-1 range, dB                                               20.33     17.32
      cause: half the transmit power (pd.LINK_TX_RF_W against the 26E's)
  C2 range at the 10 dB fade rule, km                                              164.3     116.2
      cause: less transmit power, and the horizon from a lower station
  radio horizon to a 10 m mast, km                                                 246.2     143.4
      cause: a lower station
  roll-mode break, rad/s                                                           9.792     10.94
      cause: denser air, lower speed
  roll-loop crossover ceiling, rad/s                                               5.807     6.071
      cause: same wing mode, notch width searched continuously at the phase budget
  loss of thrust glide, km                                                         47.68      14.9
      cause: from the lower station
  loss of all links, /FH                                                       4.893e-06     0.001
      cause: one path: its own rate
  FHA catastrophic sum, /FH                                                     0.004104  0.002435
      cause: H2 up by the loss of the second path; the recovery demand spread over a longer
        sortie
  requirements in the matrix                                                          41        48
      cause: 5 retired, 16 R-SYS superseded, 28 added

================================================================================================
PARENT-API FINDING — functions that bind module constants, rebuilt as wrappers
================================================================================================
  1. fischer26e_sys.py phase_load: binds LOAD_BY_KEY (the 26E's item table). Did:
     phase_load_le(assign, table): same arithmetic, table a parameter; identity at every 26E
     phase.
  2. fischer26e_sys.py size_run, run_length: bind STATIONS and COAX_KG_M. Did: size_run_le /
     run_length_le with the station table and the coax class as parameters; identity on every
     26E run.
  3. fischer26e_sys.py charge_case, balance_time_h, soc_error: bind the 18P pack's group
     capacity, E_USABLE_WH, pd.MISSION. Did: charge_case_le, balance_time_le_h, soc_error_le
     with the pack and the sortie as parameters.
  4. fischer26ele_pd.py fleet_rotation: binds pd.MISSION['t_climb'] and pd.T_RECHARGE_H. Did:
     fleet_le with the climb time and the turn-round as parameters; identity at layer 1's
     inputs.
  5. fischer26e_sys.py c2_budget, range_at_margin: bind P_C2_TX_DBM. Did: c2_budget_le,
     range_at_margin_le with the transmit power as a parameter; identity at the 26E's 1 W.
  6. fischer26e_sys.py roll_inertia: binds pd26e.MASS_ITEMS. Did: roll_inertia_le(items);
     identity on the 26E's mass items.
  7. fischer26e_sys.py loop, band_crossover, band_search: bind K_RIGID_DC, ROLL_BREAK_RAD_S,
     WING_F1_HZ. Did: loop_p, band_crossover_p, band_search_p with the plant as a parameter;
     identity at the 26E's plant.
  8. fischer26e_sys.py fha: binds module globals (links, sortie, cell count). Did:
     fha_le(link_lams, t_fh, n_cells); identity at the 26E's inputs.

================================================================================================
UPSTREAM FINDING — numbers layers 1-2 publish that this module contradicts
================================================================================================
  1. pd.HOTEL_W / pd.hotel_w: 124.5 W at EMCON-2 against 158.1 W (bracket 140.7 to 158.1 W with
     the RF-suite row at the 26E's own sys figure).
  2. pd.T_RECHARGE_H: 1.0 h against 1.90 h to charge in place at the cell limit: a swap time.
  3. pd.M_HARNESS_DELTA: 0.450 kg against 1.994 kg added, 0.444 kg removed, net +1.550 kg.
  4. pd.LINK_MARGIN_DB_LEDGER: 5.97 dB at 50 km against 17.32 dB (Friis, 915 MHz).
  5. the RF-suite hotel row: pd.HOTEL_BASE_ITEMS carries 30 W for 'mast-gimbal RF suite,
     receive/relay steady'; the 26E's own `sys` builds the same item as two pods x (receive +
     steering) = 14 W. With 14 W the EMCON-2 hotel is 140.7 W (+16.2 W against layer 1, on
     station 3.86 h); and layer 1's cluster term already carries 8 W per gimbal of steering, so
     the steering may be counted twice in the 30 W row. The build-up is 158.1 W on layer 1's row
     as stated and the bracket is the honest answer until `pay` replaces the row with a
     measurement; `ops` and `mass` should carry the upper figure.

  selfcheck: 237 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * payload converters are the 26E's rails: 24 V at its efficiency, 12 V at its efficiency
      `pay` states the real conditioning
  * the RF-suite row of layer 1 is the receive load on the 12 V rail
      `pay` measures; the bracket in UPSTREAM FINDING 5
  * C2 PA duty = telemetry rate / modem rate; pre-launch 120 s, launch, climb and descent duties
      of the 26E
      `ops`, `fcs`
  * gimbal servo duty 50% while deploying or stowing, 30% in the pre-launch self-test
      `fcs` and `ops` set the sequence
  * fuse rating >= 1.25 x burst peak from a standard series; wire gauge at the burst peak by the
      26E's rules
      `install` states its gauge
  * tray (x 0.20), forward module (x 0.24), belly C2 element (closure panel) and shoe stations;
      26E routing rules
      `loft`, `install`
  * payload coax 45 g/m, three per pylon, one to the dorsal antenna; wire counts per run
      `pay.CABLE_RUNS` replaces
  * module join at 50% of the charge-limited difference; SOC slope 10 mV per % in the mid band
      `install`, the cell bench
  * charger 1.5 and 3 kW, charger 0.92, generator 0.55 L/kWh, 20 min turn-round: the 26E's
      `ops` owns the field kit
  * C2 band 915 MHz, mast-dipole and Yagi gains, 1 dB per cable end: the 26E's `sys` figures;
      belly element station
      F.7LE section 4's cited gains and the ledger inputs are not in the package
  * GNSS bandwidth 2.046 MHz, NF 2 dB, INR -10 dB, blocking -30 dBm; C2 blocking -25 dBm
      receiver data sheets
  * candidate payload carriers 150 / 433 / 915 / 2400 / 5800 MHz; isotropic free-space coupling
      with a near-field floor
      the integrator states the band
  * EMCON-0 leakage <= 1 mA acceptance
      `pay.INTERLOCKS`
  * roll inertia scaled by the mass-statement ratio; wing and boom modes the 26E's (frozen
      frame)
      `dyn`, `flutter` for the EW fit
  * hazard rates are the 26E's class figures; pylon release 1e-4/FH; 10 deg aileron reserve;
      tray reached by a forward-module runaway
      `ops` SORA case

================================================================================================
NOT IN THIS LAYER — out of scope (D7) or another module's
================================================================================================
  - antenna gain, pattern, radiated performance, jamming or direction-finding, pointing logic,
    employment: the integrator's
  - the payload's own power conditioning, connectors, inrush limit and interlocks: `pay`
  - the pack-to-ESC propulsion cable and the nose tray's retention: `install`
  - the roll law and the loss-of-C2 logic: `fcs`; the field kit count and the SORA case: `ops`
  - the composed mass statement and the growth gates: `mass`; the ATP lines: `mfg`
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
