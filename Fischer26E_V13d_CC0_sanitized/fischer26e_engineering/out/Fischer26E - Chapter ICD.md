<a id="fischer26e-icd"></a>
<!-- page: /chapters/fischer26e-icd.html | slug: fischer26e-icd -->

```yaml
id: "F.E-ICD"
title: Fischer 26E — Interface control document: rails, buses, channels, antennas, joints, ground
cluster: FISCHER26
source: /chapters/fischer26e-icd.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-INSTALL", "F.E-OPS", "F.E-RELAY", "F.E-REC", "F.E-NAV", "F.E-MODES", "F.E-ARDU"]
related: ["F.E-MFG", "F.E-FTP"]
influences: ["F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — Interface control document

*Source page:* `/chapters/fischer26e-icd.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-ICD
*Summary:* What plugs into what, at what voltage, on which bus, at what rate: the rails and loads (`sys`), the pack interface (`sys`/`ops`), 13 data links with their protocols, the servo channel map (`ardu`), 10 antennas (`relay`/`sys`/`nav`), the structural joints (`sd`), the launcher and charger (`ops`) and the configuration items with their files. Composed from the owning modules by `fischer26e_icd.py`; this page is generated from it. Connector families are ASSUMED choices (R-ICD-1).

> **KEY TAKEAWAY:** One 12S20P pack (43.2 V nominal, cut 36.0 V) feeds the ESC directly and a PDU with regulated 48/24/12/5 V rails and the 24 V servo distribution; MAVLink2 signed at 921600 baud is the only command path into the Cube, on two routes (the Jetson, and the C2 radio without the Jetson); the Jetson's external-navigation stream feeds EK3 source set 2; ESC telemetry and a DroneCAN BMS are inputs the failsafe matrix depends on (R-ICD-2, R-ICD-3). The one configuration item that does not exist yet is named: `fischer26e_motorout.lua` (R-MODES-4).

### Rails

| rail | V | η | peak W | loads |
|---|---:|---:|---:|---|
| 48V | 48.0 | 0.95 | 40 | starlink |
| 24V | 24.0 | 0.94 | 133 | dome, cryo, gimbal |
| 12V | 12.0 | 0.92 | 105 | jetson, pitot, mast_rx, manet_B8, c2 |
| 5V | 5.0 | 0.90 | 14 | fc, id_beacon, id_rx |
| PACK | 43.2 | 1.00 | 2 | bms, esc |
| 8V | 8.0 | 0.90 | 17 | servos |

### Data links

| from | to | bus | protocol | rate | owner / note |
|---|---|---|---|---|---|
| Cube Orange+ (FC) | Jetson Orin Nano Super | UART SERIAL2 | MAVLink2 signed | 921600 baud | the only command path into the FC (radio security 3) |
| Jetson | Cube SERIAL (second port) | UART | VISION_POSITION_ESTIMATE / VISION_SPEED_ESTIMATE | 10-20 Hz | nav section 8: EK3 source set 2 (external navigation) |
| Jetson | MANET radio (mast pod) | Ethernet 100BASE-TX | IP; the radio is an untrusted pipe | radio-limited | sys.RADIO_TIERS; relay |
| Jetson | Starlink Mini | Ethernet (the Mini's RJ45 / USB-C adapter) | IP, WireGuard to Delta | 12 Mbit/s uplink ASSUMED | R-SYS-8 |
| Jetson | MWIR turret | Ethernet + serial control | vendor protocol / gimbal protocol v2 via the FC | 3.0 Mbit/s stream | isr |
| Cube | C2 radio (915 MHz) | UART SERIAL1 | MAVLink2 signed | 115.2 kbit/s air rate | the second, Jetson-free command path (radio security 4) |
| Cube | ESC | PWM / DShot + ESC telemetry UART | throttle; rpm, current, temperature back | 400 Hz / 10 Hz | modes: the motor-out detection reads this telemetry (R-MODES-4) |
| Cube | servos (5) | PWM | 1,000-2,000 us | 50 Hz | ardu SERVOn_FUNCTION |
| Cube | recovery sequencer | PWM (SERVO7) + contact-switch input | release on aux 22; touchdown contact back | event | rec.T_SEQ, ardu CHUTE_* |
| Cube | pack BMS | CAN | DroneCAN battery info (voltage, current, cell min/max, temperature, SOC) | 10 Hz | sys: SOC estimator R-SYS-5; charge inhibit R-SYS-6 |
| Jetson | ID set (ESP32-C3 pair + E22 modules) | UART / Wi-Fi | SWEUKR IFF option C | beacon duty 23% | sys ID set; relay 3.3 antenna placement |
| Jetson | mast pods (2) | serial + 12 V | steering, RF suite | - | sys mast_rx |
| GCS | aircraft | C2 radio and the mesh | MAVLink2 signed; mission, rally, fence protocols | - | modes section 5: the command set |

### Listing
```
FISCHER 26E — LAYER 3 `icd`: THE INTERFACE CONTROL DOCUMENT (revision 8)

============================================================================================
0. SUMMARY
============================================================================================
  One pack (12S20P, 43.2 V nominal, 50.4 V max, cut 36.0 V) feeds the ESC directly and a
  PDU with 5 regulated rails; 13 data links, 5 servos on 24 V distribution regulated to 8 V
  at the servo, 10 antennas, 6 configuration items. Every number is the owner's; connector
  families are ASSUMED choices.

============================================================================================
1. ELECTRICAL — rails and loads (sys), the pack interface (sys/ops)
============================================================================================
  rail          V   eta   peak W  loads
  48V        48.0  0.95       40  starlink
  24V        24.0  0.94      133  dome, cryo, gimbal
  12V        12.0  0.92      105  jetson, pitot, mast_rx, manet_B8, c2
  5V          5.0  0.90       14  fc, id_beacon, id_rx
  PACK       43.2  1.00        2  bms, esc
  8V          8.0  0.90       17  servos
  Pack: XT90-S anti-spark pair, 2 x 10 AWG, keyed; BMS: JST-GH 6-pin CAN + enable
  (ASSUMED). Charge at <= 0.5 C, never below +5 C cell temperature (R-SYS-6), active
  balancing 1.5 A (R-SYS-3), stored and shipped at 30% SOC (ops). Field charger 1.5 kW, 3
  per station, 7 packs (ops). PDU connectors: Molex Micro-Fit 3.0 for rails below 10 A;
  XT30 for 12 V/24 V > 5 A (ASSUMED). Umbilical: XT60 + 4-pin signal, breakaway on the rail
  (pull-off at launch) (ASSUMED); it carries the pack and bay film heaters and the
  cryocooler cool-down on the ground (env, ops).

============================================================================================
2. DATA — buses, protocols, rates
============================================================================================
  * Cube Orange+ (FC) -> Jetson Orin Nano Super: UART SERIAL2; MAVLink2 signed; 921600
  baud. (the only command path into the FC (radio security 3))
  * Jetson -> Cube SERIAL (second port): UART; VISION_POSITION_ESTIMATE /
  VISION_SPEED_ESTIMATE; 10-20 Hz. (nav section 8: EK3 source set 2 (external navigation))
  * Jetson -> MANET radio (mast pod): Ethernet 100BASE-TX; IP; the radio is an untrusted
  pipe; radio-limited. (sys.RADIO_TIERS; relay)
  * Jetson -> Starlink Mini: Ethernet (the Mini's RJ45 / USB-C adapter); IP, WireGuard to
  Delta; 12 Mbit/s uplink ASSUMED. (R-SYS-8)
  * Jetson -> MWIR turret: Ethernet + serial control; vendor protocol / gimbal protocol v2
  via the FC; 3.0 Mbit/s stream. (isr)
  * Cube -> C2 radio (915 MHz): UART SERIAL1; MAVLink2 signed; 115.2 kbit/s air rate. (the
  second, Jetson-free command path (radio security 4))
  * Cube -> ESC: PWM / DShot + ESC telemetry UART; throttle; rpm, current, temperature
  back; 400 Hz / 10 Hz. (modes: the motor-out detection reads this telemetry (R-MODES-4))
  * Cube -> servos (5): PWM; 1,000-2,000 us; 50 Hz. (ardu SERVOn_FUNCTION)
  * Cube -> recovery sequencer: PWM (SERVO7) + contact-switch input; release on aux 22;
  touchdown contact back; event. (rec.T_SEQ, ardu CHUTE_*)
  * Cube -> pack BMS: CAN; DroneCAN battery info (voltage, current, cell min/max,
  temperature, SOC); 10 Hz. (sys: SOC estimator R-SYS-5; charge inhibit R-SYS-6)
  * Jetson -> ID set (ESP32-C3 pair + E22 modules): UART / Wi-Fi; SWEUKR IFF option C;
  beacon duty 23%. (sys ID set; relay 3.3 antenna placement)
  * Jetson -> mast pods (2): serial + 12 V; steering, RF suite; -. (sys mast_rx)
  * GCS -> aircraft: C2 radio and the mesh; MAVLink2 signed; mission, rally, fence
  protocols; -. (modes section 5: the command set)
  MAVLink2 signing is on for every command path; the Cube accepts commands only from signed
  streams, the Jetson's and the C2 radio's. The MANET radio and the Starlink are untrusted
  pipes behind the Jetson (26E-RADIO-SECURITY section 3).

============================================================================================
3. ACTUATION (ardu SERVOn_FUNCTION; sys R-SYS-16)
============================================================================================
  SERVO1   left aileron
  SERVO2   elevator
  SERVO3   pusher ESC
  SERVO4   left fin rudder
  SERVO5   right aileron
  SERVO6   right fin rudder
  SERVO7   recovery sequencer
  servo power: 24 V distribution, 8 V at each servo's local regulator; recovery sequence 0.5 s from command to canopy (rec.T_SEQ)

============================================================================================
4. RF — antennas, bands, positions (relay 3.3, sys, nav)
============================================================================================
  * ID 433 MHz (beacon + receive), left boom root: x 2.15 y -0.84 z 0.13 m
  * ID 868/915 MHz (beacon + receive), right boom root: x 2.15 y +0.84 z 0.13 m
  * ID 2.4 GHz C3 pair, avionics tray: x 0.89 y +0.00 z 0.00 m
  * MANET radio (mast pod antennas, Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8
  W): mast pods, 2.44 GHz
  * C2 radio 915 MHz whips: mast pods (coax from the tray), 915 MHz; band legality for the
  theatre unverified (radio security 4)
  * Starlink Mini phased array: dorsal, in the cold radome box (env R-PD-SL-T); Ku band
  * GNSS CRPA, 4 elements: dorsal, clear of the Starlink array; L1/E1 (nav R-NAV-6)
  * RC receiver (flight test only): not fitted on operations (modes section 6)
  * sectored pod antennas (2 per pod, rev 10 fit): mast pods, 2.4 GHz toward the ground
  users (aj section 6)
  * top-of-wing air-to-air antenna + second radio on 5.8 GHz (rev 10 fit): wing upper
  surface, shielded from below by the airframe (aj R-AJ-3)

============================================================================================
5. MECHANICAL — joints and fittings (sd, ops, pd)
============================================================================================
  catapult shoe: 4 x M8 A4-70, 5.64 kN ultimate on the corner peak (sd/ops A-28); rail 4.65 m, stroke 3.00 m, exit 17.6 m/s at the corner
  wing root: 4 x M8 double shear on the carry-through, lug 5.93 mm (lam)
  booms: 4 x M6 each, tube OD 50 mm
  turret: 262 mm ball, 3.97 kg on the belly mount (install); pack centroid at x 0.565 m, avionics tray at x 0.890 m (pd/loft)

============================================================================================
6. GROUND — launcher, charger, GCS (ops, sys)
============================================================================================
  launcher: ISO 15552 bore 200 mm, reservoir 7.18 bar(g) at the corner, stroke 3.00 m, rail folds in 2 for transport; trained into wind (R-OPS-3)
  charger 1.5 kW x 3; GCS: a laptop on the C2 radio and a mesh node, MAVLink2 signed

============================================================================================
7. SOFTWARE AND CONFIGURATION ITEMS
============================================================================================
  * ArduPlane: Plane-4.7.1. fischer26e.param (operations), fischer26e_flighttest.param
  (overlay, test airframe only)
  * Lua scripts: fischer26e_recovery.lua, fischer26e_icing.lua. fischer26e_motorout.lua is
  R-MODES-4, not yet written
  * mission files: fischer26e_sortie.waypoints, fischer26e_rally.waypoints. re-anchored per
  sortie (nav R-NAV-7)
  * Jetson: nav manager (image-referenced / VIO, EKF source-set switch), mission manager
  (degradation ladder), mesh/FHSS/whitelist manager. R-NAV-4, R-MODES-5; no vendor cloud,
  no OTA (radio security 3)
  * radio firmware: hash-checked before every flight. radio security 3
  * manifest: 26E-LE-PIN-MANIFEST.sha256. every module and parameter file pinned; R-MODES-6
  hash check at pre-flight

============================================================================================
REQUIREMENTS
============================================================================================
  R-ICD-1 [programme] Freeze the connector families (ASSUMED here) and the pin-outs in a
  wiring diagram drawn from this table before the first harness is built; every change goes
  through this file.
  R-ICD-2 [sys/ardu] The ESC telemetry (rpm, current, temperature) reaches the Cube on a
  UART at >= 10 Hz: it is the input of the motor-out detection (R-MODES-4) and of the
  thermal ladder (R-MODES-5).
  R-ICD-3 [sys] A DroneCAN BMS with cell min/max and temperature at 10 Hz; the charge
  inhibit and the heater control are the BMS's, not the FC's.

  selfcheck: 10 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * connector families
      XT90-S / XT60 / XT30 / Micro-Fit / JST-GH: choices, not derivations
  * VISION_POSITION_ESTIMATE at 10-20 Hz, ESC telemetry at 10 Hz, BMS at 10 Hz
      rates to be confirmed in HIL

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
