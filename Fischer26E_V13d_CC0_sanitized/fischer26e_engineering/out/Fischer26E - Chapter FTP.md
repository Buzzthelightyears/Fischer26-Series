<a id="fischer26e-ftp"></a>
<!-- page: /chapters/fischer26e-ftp.html | slug: fischer26e-ftp -->

```yaml
id: "F.E-FTP"
title: Fischer 26E — The flight-test plan: build-up from the bench to the 24 h overwatch
cluster: FISCHER26
source: /chapters/fischer26e-ftp.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-REC", "F.E-OPS", "F.E-SYS", "F.E-FLUTTER", "F.E-LAM", "F.E-NAV", "F.E-WIND", "F.E-MODES"]
related: ["F.E-ARDU", "audit-26e-completion"]
influences: []
status: reference
trl: 2
```

## Fischer 26E — The flight-test plan

*Source page:* `/chapters/fischer26e-ftp.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-FTP
*Summary:* The package's sixty-odd test requirements put in the order their dependencies force: eight ground gates, the rail campaign and nine flight phases from a 20-minute FBWA first flight at 580 m to 24 h of overwatch, each with its entry gate, its acceptance numbers (the owning module's) and the requirement it closes; the programme's flights, hours, energy and the chance of losing an airframe on the way. Computed by `fischer26e_ftp.py`; this page is generated from it.

> **KEY TAKEAWAY:** No first flight before the cell, the motor, the GVT, the function drops, the chamber and the HIL are closed (R-FTP-1): every landing is a canopy landing, so 10 function drops gate the first flight and the 230-drop reliability demonstration (sys's 1e-02 at 90%) runs alongside the early phases. First flights stay inside 15.4–17.3 m/s EAS, 30° of bank and 580 m AGL on the handset; the envelope opens to V_Cmax 21.7 m/s and never to V_D 24.1 m/s, which is cleared to 28.9 m/s on the GVT-validated flutter model (R-FTP-3). As planned (counts ASSUMED) the programme is 61 flights, 93 h and 55 canopy landings for 174 kWh; at sys's catastrophic rate of 3.7e-03/FH the chance of losing an aircraft during it is 29% (R-FTP-4). The FHA objective of 1e-06/FH cannot be flown out; the programme proves the recovery and the autonomy and the SORA case carries the rest.

### The phases

| phase | after | what | acceptance | closes | flights |
|---|---|---|---|---|---:|
| G1 materials | none | cut and test the 426 coupons of lam's programme; weigh a laid-up wing panel and a pod section | allowables at or above lam's; panel mass within 5% of mass's row | R-LAM, A-14 (weighed) | - |
| G2 energy | none | the Si-anode cell on the bench at +25, -20 and -40 C; a 12S20P pack through ATP-22 and a nail test | usable Wh/kg at or above pd's 274; no propagation | R-PD-CELL, R-SYS-10, ATP-22 | - |
| G3 propulsion | G2 | motor and ESC on a dyno at the hot-field climb point; whirl rig for the folding prop | winding below 150 C (A-46); prop balanced | R-PD-MOTOR, R-INSTALL-6, A-46 | - |
| G4 structure | G1 | static test of the wing to limit and ultimate; shoe to the corner peak; boom tube torsion | no failure below 1.5 x limit at n 4.50 | R-SD, A-28, A-44 | - |
| G5 GVT | G4 | ground vibration test of the full aircraft, turret fitted | wing and tail-boom modes inside flutter's bands; notch centres re-pinned | R-FCS-2, R-SD-GVT-1, R-ARDU-2 | - |
| G6 recovery | none | 10 function drops from a helicopter or a carrier at MTOW (rec's reefing schedule, the airbag, the proud turret) gate the first flight; the reliability demonstration of 230 failure-free drops (sys's 1e-02 at 90%) continues through F1-F4, 2302 for the qualified rate | opening load below 4.50 g; touchdown below 5.0 m/s; no stow or bag failure | R-REC-1, R-SYS-13 | - |
| G7 environment | none | bay and pack in the chamber at -40 C with the film heaters; the turret's cool-down at +50 C | parts above their floors after the 30 min warm-up; the bay's hot side (R-ENV-12) resolved | R-ENV-11, R-ENV-12, R-PD-SL-T | - |
| G8 avionics | G5 | HIL of the whole state machine and the failsafe matrix; compass swing at cruise current; antenna pattern cut; the jammer bench; the C2 and mesh range on the ground | modes' matrix, ATP-49, R-RELAY-11, R-NAV-6, R-SYS-15 | R-MODES-1/2/3, R-NAV-6, R-RELAY-9/11 | - |
| R1 rail | G4 | dummy-mass shots from a low pressure up to the corner (17.6 m/s); then the aircraft restrained; then the aircraft free with the motor off and the canopy armed | exit speed within 3%, peak below 6 g on the carriage | R-OPS-3, R-SD-XWIND | 6 |
| F1 first flights | G2, G3, G5, G6, G7, G8, R1 | FBWA on the handset inside 3 km, 580 m AGL, 15.4-17.3 m/s EAS, bank <= 30 deg, 20 min, canopy at the field (every landing is a canopy landing) | trim and control response as dyn/fcs predict; the canopy sequence as rec | A-39 (first look), R-ARDU-1 | 4 |
| F2 envelope | F1 | speed to V_Cmax 21.7 m/s EAS, bank to 31 deg, the power-on/off trim step, AUTOTUNE levels 4-6, stall approach at altitude, the climb gradient | trim step at or below 2 deg (A-39) or the tail moved; no flutter sign to 21.7 m/s EAS (V_D 24.1 cleared on the GVT model to 28.9) | A-39, R-ARDU-3, R-SD-FLUT-1 | 8 |
| F3 autonomy | F2 | AUTO from the rail: NAV_TAKEOFF, the climb loiter, a short station, the glide at V_Cmax, the rally loiter and the Lua release; the time ceiling exercised once | glide-down 31 min and 94 Wh within 10% (the SITL read 155 Wh); release inside 1.5 loiter radii | R-ARDU, R-NAV-5, R-MODES-1 | 6 |
| F4 altitude | F3 | the station height in steps 580, 1000, 2000, 3200 m AGL; airspeed calibration at each; the turret's jitter and NIIRS at the station | climb time and station power within 5% of pd | R-PD-VC, R-ISR-1 | 4 |
| F5 endurance | F4 | the design sortie: 1.5 h on station with relay and mapping on, at ISA | on station >= 1.5 h, landing with >= 10% of usable | the requirement | 3 |
| F6 denial | F3 | GNSS cut on the switch at the station (65), then both links cut: the mission continues, the release at the rally inside the zone of 0.86 km on the image chain | R-NAV-1, R-NAV-4, R-NAV-5 | R-NAV-1/4/5, R-MODES-2 | 4 |
| F7 links | F4 | mesh range by waveform at the station over a ground mast; the Starlink's tracking and re-acquisition in the orbit; the uplink under load; the antenna pattern against 3.9 | R-RELAY-3/9/11, R-SYS-8 | R-RELAY-3, R-RELAY-9, R-RELAY-11, R-SYS-8 | 4 |
| F8 wind | F4 | a ground-fixed orbit in a measured 15 m/s or more at the station height | track error <= 1 orbit radius, bank <= 45 deg, power within 5% of 1447 W | R-WIND-3 | 2 |
| F9 cold | F5, G7 | the arctic corner: a -40 C ground soak and a station at the -40 C air | station >= 1.5 h with the heaters | A-25, R-ENV-11 | 2 |
| O1 overwatch | F5, F6, F7 | 24 h of continuous station with ops's fleet of 4 aircraft and 7 packs | no gap longer than the handover; the sortie rate as ops | R-OPS, R-WIND-4 | 18 |

### Listing
```
FISCHER 26E — LAYER 3 `ftp`: THE FLIGHT-TEST PLAN (revision 8)

============================================================================================
0. SUMMARY — the order of the tests
============================================================================================
  Eight ground gates, one rail campaign and nine flight phases take the 26E from the bench
  to a 24 h overwatch: 61 flights and 93 flight hours as planned (counts ASSUMED), 55 of
  them canopy landings, which is why 10 function drops come before the first flight and the
  230-drop reliability demonstration runs alongside the early phases. The programme draws
  about 174 kWh (42 sortie-equivalents of pack energy). At sys's catastrophic rate of
  3.7e-03/FH one event is expected every 274 FH, so the chance of losing an aircraft during
  the 93 h is 29%: the plan needs more than one airframe. V_D is never flown; the fastest
  point is V_Cmax 21.7 m/s EAS, with flutter cleared to 28.9 m/s on the GVT-validated
  model.

============================================================================================
THE LADDER (EAS, sea level)
============================================================================================
  Vs 12.81  V_min 15.38  cruise 16.66  first-flight max 17.33  V_Cmax 21.66  V_D 24.06 m/s; n_limit 4.50; bank limit 31 deg
  heights: deployment floor 417, nominal deployment 290, first flights 580, station 3200 m AGL

============================================================================================
1-7. THE PHASES (gate -> what -> acceptance -> closes; flights ASSUMED)
============================================================================================
  G1 materials [after none] cut and test the 426 coupons of lam's programme; weigh a
  laid-up wing panel and a pod section. ACCEPT: allowables at or above lam's; panel mass
  within 5% of mass's row. CLOSES: R-LAM, A-14 (weighed).
  G2 energy [after none] the Si-anode cell on the bench at +25, -20 and -40 C; a 12S20P
  pack through ATP-22 and a nail test. ACCEPT: usable Wh/kg at or above pd's 274; no
  propagation. CLOSES: R-PD-CELL, R-SYS-10, ATP-22.
  G3 propulsion [after G2] motor and ESC on a dyno at the hot-field climb point; whirl rig
  for the folding prop. ACCEPT: winding below 150 C (A-46); prop balanced. CLOSES:
  R-PD-MOTOR, R-INSTALL-6, A-46.
  G4 structure [after G1] static test of the wing to limit and ultimate; shoe to the corner
  peak; boom tube torsion. ACCEPT: no failure below 1.5 x limit at n 4.50. CLOSES: R-SD,
  A-28, A-44.
  G5 GVT [after G4] ground vibration test of the full aircraft, turret fitted. ACCEPT: wing
  and tail-boom modes inside flutter's bands; notch centres re-pinned. CLOSES: R-FCS-2,
  R-SD-GVT-1, R-ARDU-2.
  G6 recovery [after none] 10 function drops from a helicopter or a carrier at MTOW (rec's
  reefing schedule, the airbag, the proud turret) gate the first flight; the reliability
  demonstration of 230 failure-free drops (sys's 1e-02 at 90%) continues through F1-F4,
  2302 for the qualified rate. ACCEPT: opening load below 4.50 g; touchdown below 5.0 m/s;
  no stow or bag failure. CLOSES: R-REC-1, R-SYS-13.
  G7 environment [after none] bay and pack in the chamber at -40 C with the film heaters;
  the turret's cool-down at +50 C. ACCEPT: parts above their floors after the 30 min
  warm-up; the bay's hot side (R-ENV-12) resolved. CLOSES: R-ENV-11, R-ENV-12, R-PD-SL-T.
  G8 avionics [after G5] HIL of the whole state machine and the failsafe matrix; compass
  swing at cruise current; antenna pattern cut; the jammer bench; the C2 and mesh range on
  the ground. ACCEPT: modes' matrix, ATP-49, R-RELAY-11, R-NAV-6, R-SYS-15. CLOSES:
  R-MODES-1/2/3, R-NAV-6, R-RELAY-9/11.
  R1 rail [after G4] dummy-mass shots from a low pressure up to the corner (17.6 m/s); then
  the aircraft restrained; then the aircraft free with the motor off and the canopy armed.
  ACCEPT: exit speed within 3%, peak below 6 g on the carriage. CLOSES: R-OPS-3,
  R-SD-XWIND. 6 flights x 0.00 h.
  F1 first flights [after G2, G3, G5, G6, G7, G8, R1] FBWA on the handset inside 3 km, 580
  m AGL, 15.4-17.3 m/s EAS, bank <= 30 deg, 20 min, canopy at the field (every landing is a
  canopy landing). ACCEPT: trim and control response as dyn/fcs predict; the canopy
  sequence as rec. CLOSES: A-39 (first look), R-ARDU-1. 4 flights x 0.33 h.
  F2 envelope [after F1] speed to V_Cmax 21.7 m/s EAS, bank to 31 deg, the power-on/off
  trim step, AUTOTUNE levels 4-6, stall approach at altitude, the climb gradient. ACCEPT:
  trim step at or below 2 deg (A-39) or the tail moved; no flutter sign to 21.7 m/s EAS
  (V_D 24.1 cleared on the GVT model to 28.9). CLOSES: A-39, R-ARDU-3, R-SD-FLUT-1. 8
  flights x 0.50 h.
  F3 autonomy [after F2] AUTO from the rail: NAV_TAKEOFF, the climb loiter, a short
  station, the glide at V_Cmax, the rally loiter and the Lua release; the time ceiling
  exercised once. ACCEPT: glide-down 31 min and 94 Wh within 10% (the SITL read 155 Wh);
  release inside 1.5 loiter radii. CLOSES: R-ARDU, R-NAV-5, R-MODES-1. 6 flights x 0.75 h.
  F4 altitude [after F3] the station height in steps 580, 1000, 2000, 3200 m AGL; airspeed
  calibration at each; the turret's jitter and NIIRS at the station. ACCEPT: climb time and
  station power within 5% of pd. CLOSES: R-PD-VC, R-ISR-1. 4 flights x 1.50 h.
  F5 endurance [after F4] the design sortie: 1.5 h on station with relay and mapping on, at
  ISA. ACCEPT: on station >= 1.5 h, landing with >= 10% of usable. CLOSES: the requirement.
  3 flights x 2.52 h.
  F6 denial [after F3] GNSS cut on the switch at the station (65), then both links cut: the
  mission continues, the release at the rally inside the zone of 0.86 km on the image
  chain. ACCEPT: R-NAV-1, R-NAV-4, R-NAV-5. CLOSES: R-NAV-1/4/5, R-MODES-2. 4 flights x
  2.52 h.
  F7 links [after F4] mesh range by waveform at the station over a ground mast; the
  Starlink's tracking and re-acquisition in the orbit; the uplink under load; the antenna
  pattern against 3.9. ACCEPT: R-RELAY-3/9/11, R-SYS-8. CLOSES: R-RELAY-3, R-RELAY-9,
  R-RELAY-11, R-SYS-8. 4 flights x 1.50 h.
  F8 wind [after F4] a ground-fixed orbit in a measured 15 m/s or more at the station
  height. ACCEPT: track error <= 1 orbit radius, bank <= 45 deg, power within 5% of 1447 W.
  CLOSES: R-WIND-3. 2 flights x 1.50 h.
  F9 cold [after F5, G7] the arctic corner: a -40 C ground soak and a station at the -40 C
  air. ACCEPT: station >= 1.5 h with the heaters. CLOSES: A-25, R-ENV-11. 2 flights x 2.52
  h.
  O1 overwatch [after F5, F6, F7] 24 h of continuous station with ops's fleet of 4 aircraft
  and 7 packs. ACCEPT: no gap longer than the handover; the sortie rate as ops. CLOSES:
  R-OPS, R-WIND-4. 18 flights x 2.52 h.

============================================================================================
8. THE PROGRAMME
============================================================================================
  phase              flights  h/flight   hours        Wh
  R1 rail                  6      0.00     0.0     2,275
  F1 first flights         4      0.33     1.3     3,087
  F2 envelope              8      0.50     4.0     7,744
  F3 autonomy              6      0.75     4.5     7,575
  F4 altitude              4      1.50     6.0    16,574
  F5 endurance             3      2.52     7.6    12,430
  F6 denial                4      2.52    10.1    16,574
  F7 links                 4      1.50     6.0    16,574
  F8 wind                  2      1.50     3.0     8,287
  F9 cold                  2      2.52     5.0     8,287
  O1 overwatch            18      2.52    45.3    74,582
  total                   61              92.8   173,990
  sys's FHA objective of 1e-06/FH cannot be demonstrated by flying (1,000,000 FH for one
  expected event); the programme demonstrates the recovery (G6) and the autonomy (F3, F6)
  and the SORA case (R-SYS-11) carries the rest.

============================================================================================
REQUIREMENTS
============================================================================================
  R-FTP-1 [programme] No first flight before G2, G3, G5, G6, G7, G8 and R1 are closed: the
  drop test precedes the first flight because the first landing is a canopy landing.
  R-FTP-2 [programme] First flights inside the reduced envelope: 15.4-17.3 m/s EAS, bank <=
  30 deg, 580 m AGL, inside 3 km, on the flight-test parameter overlay with the handset
  (modes R-MODES-6).
  R-FTP-3 [programme] V_D (24.1 m/s EAS) is never flown: flutter is cleared to 28.9 m/s on
  the GVT-validated model and the programme stops at V_Cmax 21.7 m/s.
  R-FTP-4 [programme] The programme as planned is 61 flights, 93 h and 55 canopy landings
  (ASSUMED counts): at sys's catastrophic rate of 3.7e-03/FH the chance of losing an
  aircraft during it is 29%; plan the airframes accordingly.
  R-FTP-5 [programme] Every acceptance number above is the owning module's; when a test
  moves a number, the module is re-pinned and the gates re-run before the next phase.

  selfcheck: 12 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * flights per phase (61 total)
      planning figures
  * FIRST_FLIGHT_V_MAX_EAS 0.8 V_Cmax, FIRST_FLIGHT_BANK_DEG 30, FIRST_FLIGHT_H_M 580 m, 20 min
      the reduced envelope of the first flights
  * ALT_STEPS_M
      the altitude build-up steps
  * N_DROPS_FIRST_FLIGHT 10
      function drops that gate the first flight; the reliability demonstration is sys's count
  * flight_energy()
      short-flight energy from the design climb and the level-flight polar at the field

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
