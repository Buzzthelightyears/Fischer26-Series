<a id="fischer26e-aj"></a>
<!-- page: /chapters/fischer26e-aj.html | slug: fischer26e-aj -->

```yaml
id: "F.E-AJ"
title: Fischer 26E — Anti-jamming: the links and the navigation under a jammer
cluster: FISCHER26
source: /chapters/fischer26e-aj.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-RELAY", "F.E-NAV", "F.E-FCS", "F.E-OPS"]
related: ["F.E-MODES", "F.E-FTP", "F.E-ICD"]
influences: ["F.E-RELAY", "F.E-NAV", "F.E-ICD"]
status: reference
trl: 2
```

## Fischer 26E — Anti-jamming

*Source page:* `/chapters/fischer26e-aj.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-AJ
*Summary:* The jammer put into every link budget: for the mesh's ground and air-to-air hops, the C2 link and GNSS, the jammer power that breaks the link and the stand-off at which a 1/10/100/1,000 W jammer does it; each mitigation the aircraft can carry or fly as decibels and a cost (rate, power, directional and sectored antennas, the airframe as a shield, altitude, band agility, mesh re-routing); GNSS beyond the CRPA (L5, the shield, the inertial grade); the jammer as a target the mesh locates by power ratio; buffer-and-burst against a reactive jammer; and a recommended anti-jamming fit with its mass, power, price and station cost. Computed by `fischer26e_aj.py`; this page is generated from it. Every decibel of waveform gain and airframe shielding is ASSUMED until R-AJ-1 and R-AJ-3 are measured.

> **KEY TAKEAWAY:** A link that closes with the design margin in a quiet band tolerates a jammer only to the level of its own wanted signal: the baseline mesh's lowest operating point sits at the noise floor (SNR_req 0.0 dB, from `sys`'s derived sensitivity), so its J/S tolerance is -0.5 dB and a 100 W ground jammer anywhere inside the station's 239 km line of sight breaks the ground hop at the disk edge, and breaks the air-to-air hop at the design spacing from 125 km. The C2 link (J/S tolerance -12 dB) is the first thing any jammer takes, which is why the policy (`nav`) does not depend on it. The altitude that buys the reach puts every jammer in view; what the aircraft can do is stack decibels at the receiver: a sectored pod antenna (+4 dB), a top-of-wing antenna for the air-to-air hop shielded by the airframe (+10 dB, ASSUMED, R-AJ-3), the waveform's processing gain (+10 dB, ASSUMED, R-AJ-1), a directional antenna at the ground user (+10 dB). Stacked, the 100 W jammer must be inside 52 km to break the ground hop and 7.9 km to break the air-to-air hop; the mesh then survives a jammed node through its neighbours' hops to 76 km. GNSS: L5/E5a buys 12 dB against the jammers that stop at L1, and a top-mounted CRPA with the shield takes the 100 W denial stand-off from 127 km (bare) to 1.3 km. A tactical IMU buys 8% of the dead-reckoning rate (the wind term is the floor) and is left out. The mesh itself locates a jammer by power ratio to ±4 km between two nodes, with no timing and no GNSS (R-AJ-5). The recommended fit is 0.75 kg, 14 W, about EUR 7,270 and -4.1 min of station, leaving +1.6 min over the requirement; what the mesh must survive is the operator's to state (R-AJ-2).

### The jammer in the link budget (baseline radio, base rate; stand-off in km inside which the jammer breaks the hop)

| hop | d km | S dBm | margin dB | J/S tol dB | 1 W | 10 W | 100 W | 1,000 W |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ground user at the disk edge, aircraft receiving | 87.3 | -98.0 | 10.0 | -0.5 | 26.0 | 82.2 | in view | in view |
| ground user at the disk edge, ground receiving | 87.3 | -98.0 | 10.0 | -0.5 | 26.0 | 82.2 | in view | in view |
| air-to-air hop at the design spacing | 43.7 | -92.0 | 16.0 | -0.1 | 12.5 | 39.5 | 124.8 | in view |
| air-to-air across a lost node (2 spacings) | 87.3 | -98.0 | 10.0 | -0.5 | 26.0 | 82.2 | in view | in view |

### Mitigations (ground hop, aircraft receiving)

| mitigation | dB | 1 W | 10 W | 100 W | 1,000 W | cost / note |
|---|---:|---:|---:|---:|---:|---|
| baseline B8: 8 W, 2 dBi both ends, base rate, belly antenna | 0.0 | 26.0 | 82.2 | in view | in view | the row above |
| rate fallback to the tier's lowest point | 0.0 | 26.0 | 82.2 | in view | in view | 312 kbit/s instead of 312; the base rate already rides the lowest point: nothing to fall back to |
| ground end: the user's 15 m mast with a 12 dBi directional toward the node | 10.0 | 8.2 | 26.0 | 82.2 | in view | the user must point it; a sector per node |
| aircraft end: 6 dBi sectored pod antenna toward the user | 4.0 | 16.4 | 51.9 | 164.0 | in view | two sectors per pod, steered by the mast gimbal (relay's note) |
| airframe shield: antenna on the wing's upper surface (air-to-air and GNSS only) | 10.0 | 8.2 | 26.0 | 82.2 | in view | cannot serve a ground user; ASSUMED, R-AJ-3 |
| waveform processing gain against a spot jammer | 10.0 | 8.2 | 26.0 | 82.2 | in view | ASSUMED, not public; R-AJ-1 |
| barrage jammer diluted over 100 MHz vs the 5 MHz channel | 19.0 | 2.9 | 9.2 | 29.1 | 91.9 | the jammer's problem, not a fit |
| transmit power 1 W -> 8 W (B1 -> B8), the far end's S | 9.0 | 9.2 | 29.2 | 92.2 | in view | +19 W of hotel (already in the baseline) |

### The fit

| item | dB | kg | W | EUR | basis |
|---|---:|---:|---:|---:|---|
| sectored pod antennas (2 per pod) | 4.0 | 0.080 | 0.0 | 150 | ASSUMED class figures |
| top-of-wing air-to-air antenna + diplexer/switch | 10.0 | 0.060 | 0.5 | 120 | ASSUMED; R-AJ-3 |
| second mesh radio on 5.8 GHz (band agility; L-band rejected, inside the wideband sets) | 0.0 | 0.258 | 10.8 | 3,000 | the baseline part on its 5 GHz band code; duty ASSUMED |
| GNSS: 4-element CRPA, L1+L5, top-mounted | 40.0 | 0.350 | 2.5 | 4,000 | ASSUMED class figures; nav R-NAV-6 |
| tactical IMU | 0.0 | 0.250 | 3.0 | 6,000 | ASSUMED class figures |

### Listing
```
FISCHER 26E — LAYER 3 `aj`: ANTI-JAMMING — THE LINKS AND THE NAVIGATION UNDER A JAMMER (revision 9)

============================================================================================
0. SUMMARY — what a jammer does to the links, and what the aircraft can do about it
============================================================================================
  In a quiet band the baseline mesh (Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8
  W) holds the ground hop at 87 km with 10.0 dB of margin over a sensitivity that sits at
  the noise floor (SNR_req 0.0 dB), so its J/S tolerance is -0.5 dB: a jammer breaks it by
  matching the wanted signal, -98 dBm at the disk edge. A 100 W ground jammer breaks the
  hop from anywhere in the station's 239 km line of sight (its stand-off, 260 km, is beyond
  the horizon) and the air-to-air hop at the design spacing from 125 km; the altitude that
  buys the reach puts every jammer in view. The C2 link at 164 km is broken by any jammer
  in view (J/S tolerance -12 dB) and GNSS L1 on a bare antenna from 127 km. Stacked, the
  mitigations the aircraft can carry buy 14 dB on the ground hop (lowest rate, sectored pod
  antenna, processing gain), 24 dB on the air-to-air hop (plus the airframe shield of a
  top-of-wing antenna) and 20 dB at a directional ground end: the 100 W jammer must then be
  inside 51.9 km to break the ground hop and 7.9 km for the air-to-air hop. L5 and a
  top-mounted CRPA take GNSS denial to 1.3 km. The fit costs 0.75 kg, 13.8 W, about EUR
  7,270 and -4.1 min of station, leaving +1.6 min over the requirement. Every decibel of it
  is a class figure until R-AJ-1 and R-AJ-3 are measured; what the mesh must survive is the
  operator's to state (R-AJ-2).

============================================================================================
1. THE JAMMER IN THE LINK BUDGET (baseline radio, base rate, design geometry)
============================================================================================
  receiver noise -108.0 dBm in 1.25 MHz (NF 5 dB); base-rate point '1.25 MHz lowest MCS' needs 0.0 dB SNR (sens -108 dBm); lowest point '1.25 MHz lowest MCS' 0.0 dB
  jammer at 2 m, in view of the station to 239 km; aircraft gain toward it 0 dBi (ASSUMED)
  hop                                                  d km   S dBm  margin  J/S tol       1 W      10 W     100 W    1000 W
  ground user at the disk edge, aircraft receiving     87.3   -98.0    10.0     -0.5      26.0      82.2   in view   in view
  ground user at the disk edge, ground receiving       87.3   -98.0    10.0     -0.5      26.0      82.2   in view   in view
  air-to-air hop at the design spacing                 43.7   -92.0    16.0     -0.1      12.5      39.5     124.8   in view
  air-to-air across a lost node (2 spacings)           87.3   -98.0    10.0     -0.5      26.0      82.2   in view   in view
  (the last four columns: the stand-off in km inside which the jammer breaks the hop; 'in view' = beyond the 239 km line of sight, so any jammer the station can see breaks it)
  C2 915 MHz at 164 km: S -94.0 dBm, SNR_req 12.0 dB, J_max -106.4 dBm; stand-off km (aircraft end, dipole): 173.2, in view, in view, in view; (GCS end, Yagi side lobe): 69.0, 218.0, in view, in view
  The C2 link's J/S tolerance is -12.5 dB: a 1 W link at 164 km is the weakest signal on
  the aircraft and the first thing a jammer takes. Its value (radio security 4) is a second
  path without the Jetson, not a path that survives jamming; the policy (nav) does not
  depend on it.
  GNSS L1 (nav): bare 12.7, 40.3, 127.4, 402.9 km; CRPA 0.4, 1.3, 4.0, 12.7 km
  A link that closes with the design margin in a quiet band has that margin against a
  jammer and no more: at the base rate the tier's lowest point needs 0.0 dB of SNR (sys's
  derived sensitivity sits at the noise floor), so the jammer only has to put the
  receiver's own signal level into it. The weak hops are the two long ones, the disk edge
  and the hop across a lost node; the air-to-air hop at the design spacing has 6 dB more.

============================================================================================
1b. THE RUSSIAN EW CLASSES (reported bands; ERP classes ASSUMED for sizing, R-AJ-4)
============================================================================================
  class                                               band GHz   ERP W  reaches
  R-330Zh Zhitel                                  0.10-2.00      10000  C2 915 MHz, GNSS L1, GNSS L5, L-band (rejected hedge)
  Pole-21 / Pole-21E                              1.10-1.70         20  GNSS L1, GNSS L5, L-band (rejected hedge)
  Borisoglebsk-2 (R-934 family)                   0.02-2.00       1000  C2 915 MHz, GNSS L1, GNSS L5, L-band (rejected hedge)
  trench anti-drone (Bukovel-AD, Stupor, Silok c  0.80-6.00        100  mesh 2.4 GHz, C2 915 MHz, GNSS L1, GNSS L5, second band 5.8 GHz, L-band (rejected hedge)
  Shipovnik-Aero                                  0.10-6.00        300  mesh 2.4 GHz, C2 915 MHz, GNSS L1, GNSS L5, second band 5.8 GHz, L-band (rejected hedge)
  Tirada-2S / Tobol class                        10.70-14.50      1000  Starlink Ku
  class                                           mesh gnd  mesh a2a        C2  GNSS bare  GNSS CRPA   (stand-off km inside which it breaks the link; - = not in its band)
  R-330Zh Zhitel                                         -         -   in view    in view       40.3
  Pole-21 / Pole-21E                                     -         -         -       57.0        1.8
  Borisoglebsk-2 (R-934 family)                          -         -   in view    in view       12.7
  trench anti-drone (Bukovel-AD, Stupor, Silok c   in view     124.8   in view      127.4        4.0
  Shipovnik-Aero                                   in view     216.2   in view      220.7        7.0
  Tirada-2S / Tobol class                                -         -         -          -          -
  The split that matters: the wideband area sets (Zhitel, Borisoglebsk class) stop at 2 GHz
  on their reported coverage and so never touch the 2.4 GHz mesh, however many kilowatts
  they carry; they take GNSS L1 (bare antenna anywhere in view; with the CRPA inside 40
  km), the 915 MHz C2 and any L-band radio, which is why the L-band hedge is rejected. The
  sets that reach 2.4 and 5.8 GHz are the trench anti-drone class at 100 W (ASSUMED): they
  break the baseline ground hop from 260 km and the air-to-air hop from 125 km, which the
  fit of section 2 cuts to 52 and 7.9 km. A second band at 5.8 GHz sits above every
  wideband set and is reached only by the trench class, at 7.5 dB more path loss (37 km
  ground hop at the design margin). The Ku satcom jammers are the Starlink question and are
  not computed here.

============================================================================================
2. MITIGATIONS IN DECIBELS (ground hop, aircraft receiving; the stand-off shrinks by 10^(dB/20))
============================================================================================
  mitigation                                                                        dB       1 W      10 W     100 W    1000 W
  baseline B8: 8 W, 2 dBi both ends, base rate, belly antenna                      0.0      26.0      82.2   in view   in view
        the row above
  rate fallback to the tier's lowest point                                         0.0      26.0      82.2   in view   in view
        312 kbit/s instead of 312; the base rate already rides the lowest point: nothing to
        fall back to
  ground end: the user's 15 m mast with a 12 dBi directional toward the node      10.0       8.2      26.0      82.2   in view
        the user must point it; a sector per node
  aircraft end: 6 dBi sectored pod antenna toward the user                         4.0      16.4      51.9     164.0   in view
        two sectors per pod, steered by the mast gimbal (relay's note)
  airframe shield: antenna on the wing's upper surface (air-to-air and GNSS only  10.0       8.2      26.0      82.2   in view
        cannot serve a ground user; ASSUMED, R-AJ-3
  waveform processing gain against a spot jammer                                  10.0       8.2      26.0      82.2   in view
        ASSUMED, not public; R-AJ-1
  barrage jammer diluted over 100 MHz vs the 5 MHz channel                        19.0       2.9       9.2      29.1      91.9
        the jammer's problem, not a fit
  transmit power 1 W -> 8 W (B1 -> B8), the far end's S                            9.0       9.2      29.2      92.2   in view
        +19 W of hotel (already in the baseline)
  stacked on the ground hop (rate + sector + processing): 14.0 dB -> 5.2, 16.4, 51.9, 164.0 km
  stacked on the air-to-air hop (+ airframe shield): 24.0 dB -> 0.8, 2.5, 7.9, 24.9 km
  stacked at a directional ground end (rate + 12 dBi + processing): 20.0 dB -> 2.6, 8.2, 26.0, 82.2 km
  Altitude buys nothing against the jammer: the depression angle to a 100 W jammer at its
  baseline stand-off is 0.7 deg, so a belly antenna sees it clear and a top antenna sees it
  through the airframe (the shield). Band agility: a second mesh radio on 5.8 GHz (258 g,
  11 W at the ASSUMED receive-mostly duty, -2.1 min of station) costs 7.5 dB of path loss
  and is reached only by the trench class (1b); the L-band option would have gained 4.9 dB
  of path loss and sat inside the kilowatt sets' band, so it is rejected (R-AJ-4 confirms).
  Re-routing: a jammed node still hears its neighbours on the shielded air-to-air hop, and
  their disks cover its users to 76 km (relay's n-1 depth); a jammed AREA is the ground-hop
  stand-off above, and nothing re-routes a user the jammer sits next to.

============================================================================================
3. GNSS BEYOND THE CRPA — a second band, the airframe, the inertial grade
============================================================================================
  L5/E5a 1176.45 MHz: +1.5 dB power, +10 dB chipping rate against a narrowband jammer, and a 0.747x longer wavelength: bare-antenna stand-off 2.5, 8.0, 25.3, 80.1 km (L1: 12.7, 40.3, 127.4, 402.9); counts only against the 50% of jammers that stop at L1 (ASSUMED)
  top-mounted CRPA with the airframe shield (10 dB ASSUMED): 0.13, 0.40, 1.27, 4.03 km
  the DR between fixes (nav 3b) by heading reference, 1-sigma velocity and position after the 20 min outage:
    magnetometer (fcs, ASSUMED)                     2.0 deg    1.70 m/s     2,044 m
    tactical IMU heading hold over the leg          0.5 deg    1.56 m/s     1,875 m
    image-chain heading (nav EK3_SRC2_YAW)          0.2 deg    1.55 m/s     1,865 m
  The wind term (1.5 m/s) is the floor: a tactical IMU (0.25 kg, 3 W, ASSUMED) buys 8% of
  the DR rate and the image chain's heading buys the same for nothing once it runs. What no
  inertial grade buys is a position without a fix: nav's 9.2 km at the station's end
  becomes 8.4 km. The IMU is not an anti-jamming item; it is dropped from the recommended
  fit (section 6) and kept in the table as the option it is.

============================================================================================
4. THE JAMMER AS A TARGET — the mast measures what jams it
============================================================================================
  two nodes 44 km apart, RSSI error 1 dB, jammer pattern/ERP unknown 3 dB (ASSUMED):
    jammer midway: range ratio 1.00 +/- 0.36, position along the baseline +/- 4.0 km
    jammer at a quarter: ratio 0.33 +/- 0.12, +/- 3.0 km
    a sectored antenna's bearing (15 deg ASSUMED) gives +/- 5.7 km of cross-range at half a spacing
  Three nodes give a fix in two dimensions by power ratio alone, with no timing and no
  GNSS; the mesh is already a line of receivers at known positions (the image chain's
  positions, nav). The product is a jammer map for the operator and a stand-off the mission
  manager can plan around (R-AJ-5); it is not a targeting solution.

============================================================================================
5. TIME — buffer-and-burst against a reactive jammer; the outage
============================================================================================
  buffer    1 min of telemetry (2 kbit/s) -> 0.00 s on the air at the top point (100 Mbit/s): beats a 0.5 s reactive jammer
  buffer    5 min of telemetry (2 kbit/s) -> 0.01 s on the air at the top point (100 Mbit/s): beats a 0.5 s reactive jammer
  buffer   15 min of telemetry (2 kbit/s) -> 0.02 s on the air at the top point (100 Mbit/s): beats a 0.5 s reactive jammer
  the top point reaches 2.6 km at the design margin against 87 km at the base rate: a burst at the top rate is a short hop, so the burst is flown at the rate the range allows and lasts longer in proportion
  A burst shorter than the jammer's reaction gets through a reactive jammer; it does
  nothing against a barrage jammer that is always on, which is the case the stand-offs of
  section 1 are written for. The design outage of 20 min (nav) buffers 450 MB of the MWIR
  stream on the Jetson for store-and-forward; the relay traffic of the ground users is lost
  for the outage, which is why the mesh's answer to a jammer is the neighbour's hop, not
  the buffer.

============================================================================================
6. THE ANTI-JAMMING FIT
============================================================================================
  item                                                    dB     kg     W     EUR  basis
  sectored pod antennas (2 per pod)                      4.0  0.080   0.0     150  ASSUMED class figures
  top-of-wing air-to-air antenna + diplexer/switch      10.0  0.060   0.5     120  ASSUMED; R-AJ-3
  second mesh radio on 5.8 GHz (band agility; L-band rejected, inside the wideband sets)   0.0  0.258  10.8   3,000  the baseline part on its 5 GHz band code; duty ASSUMED
  GNSS: 4-element CRPA, L1+L5, top-mounted              40.0  0.350   2.5   4,000  ASSUMED class figures; nav R-NAV-6
  tactical IMU                                           0.0  0.250   3.0   6,000  ASSUMED class figures
  recommended (without the IMU)                               0.748  13.8   7,270  station -4.1 min -> +1.6 min over the requirement
  Order of value: the sectored pod antennas and the top-of-wing air-to-air antenna are
  cheap and buy the mesh its decibels; the CRPA is the GNSS answer and nav already requires
  it; the 5.8 GHz second radio is the band the wideband sets do not reach (1b); the
  tactical IMU buys 8% of the DR rate for 0.25 kg and is left out.

============================================================================================
6a. THE HARDENED CONFIGURATION AS FLOWN (rev 10: the recommended fit is ADOPTED as the baseline)
============================================================================================
  * navigation: EKF source set 1 = the Jetson's image-referenced/VIO solution; GNSS is set
  2, taken only when the Jetson validates it against the image chain (anti-spoof); CRPA
  L1+L5 top-mounted; origin surveyed. (nav, ardu)
  * mesh radio: lowest operating point by default inside 10 kW-class reach of the line (the
  base rate already rides it); sectored pod antennas to the ground users; top-of-wing
  antenna for the air-to-air backbone; second radio on 5.8 GHz keyed when 2.4 GHz is
  jammed. (aj, relay)
  * C2 915 MHz: rear-area link only: inside the wideband sets' band, no jammer tolerance;
  its loss changes nothing (Continue). (nav, modes)
  * Starlink: keyed off (EMCON) on the transit legs and whenever the mesh backbone carries
  the traffic; the Ku question is R-NAV-8. (modes)
  * policy: Continue through any outage, rally recovery, time ceiling; no autonomous action
  leads home. (nav, modes)
  * telemetry: buffer-and-burst; store-and-forward of the MWIR product over the design
  outage. (sys 3b, aj 5)
  The fit holds the requirement on the frozen aircraft: +1.6 min over 1.5 h after its 0.75
  kg and 14 W, inside layer 1's 5% design margin. MET.

============================================================================================
UPSTREAM FINDING
============================================================================================
  fischer26e_pd / fischer26e_sys: the adopted fit is not in layer 1's books. pd.MASS_ITEMS
  needs rows for the sectored pod antennas (0.080 kg), the top-of-wing antenna and switch
  (0.060 kg), the second radio (0.258 kg) and the CRPA (0.350 kg); sys.LOAD_ITEMS needs the
  switch (0.5 W), the second radio (10.8 W at its duty) and the CRPA (2.5 W): 0.748 kg and
  13.8 W in all. Until the pd/mass loop is re-run (REBASELINE-6 recipe) the fit is an
  overlay that costs 4.1 min of the published 1.595 h. Not edited here.

============================================================================================
REQUIREMENTS
============================================================================================
  R-AJ-1 [bench] Measure the baseline radio's J/S tolerance per operating point against a
  spot and a barrage jammer (the tier's lowest point is budgeted at 0.0 dB SNR, the base
  rate at 0.0 dB, with 10 dB of processing gain ASSUMED on top); replace PROCESSING_GAIN_DB
  and the sensitivity-derived SNR figures with the measured ones.
  R-AJ-2 [operator] State the jammer the mesh must survive: ERP class and minimum stand-off
  from the line (section 1's tables: a 100 W jammer breaks the baseline ground hop inside
  260 km and the air-to-air hop inside 125 km). The fit of section 6 is sized to it.
  R-AJ-3 [range] Measure the airframe shield: a top-of-wing antenna's gain toward a ground
  emitter at 0 to 10 deg depression, turret fitted, against the belly antenna's; budgeted
  10 dB (ASSUMED).
  R-AJ-4 [operator/EW] Replace the EW class table (1b: reported bands, ASSUMED ERP classes)
  with the theatre's EW picture: which sets, which bands (does anything above 2 GHz carry
  more than the trench class?), which ERP; the second band is chosen on it (5.8 GHz here);
  50% of GNSS jammers covering L5 is ASSUMED.
  R-AJ-5 [software] The radio reports RSSI and noise floor per link to the Jetson at >= 1
  Hz; two nodes' reports are combined into a jammer fix by power ratio (sigma 4.0 km midway
  between nodes at the design spacing) and published to the operator as a jammer map; a
  sectored antenna adds a bearing (sigma 15 deg ASSUMED).
  R-AJ-6 [flight test] Fly the station with a calibrated jammer at the stand-offs of
  section 1: the ground hop drops to the lowest point and holds; the air-to-air hop on the
  top antenna holds; the GNSS on the CRPA holds; the mission continues (nav R-NAV-5) and
  the jammer fix of R-AJ-5 is within its sigma.
  R-AJ-7 [pd/mass] The fit is ADOPTED (operator 2026-11-01): carry its 0.75 kg and 13.8 W
  into pd.MASS_ITEMS and sys.LOAD_ITEMS and re-run the pd/mass loop; until then the
  published station time is -4.1 min optimistic.
  R-AJ-8 [ardu/software] GNSS is never the primary: EKF source set 1 is the Jetson's
  external navigation, set 2 is GNSS, and the Jetson switches to set 2 only when the GNSS
  fix agrees with the image chain within 19 m (3 sigma of nav's fix) for 30 s; a
  disagreement is logged as a spoofing event and set 1 is held. Acceptance: a spoofed fix
  injected in HIL never moves the aircraft's position estimate.

  selfcheck: 44 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * PROCESSING_GAIN_DB 10
      the waveform's gain against a spot jammer beyond the sensitivity; not public; R-AJ-1
  * AIRFRAME_SHIELD_DB 10
      a top-of-wing antenna against a ground jammer from below; R-AJ-3
  * G_SECTOR_DBI 6, G_RX_TOWARD_JAMMER_DBI 0
      sector antenna gain; dipole gain toward a low jammer
  * JAMMER_H_M 2 m, BW_BARRAGE_HZ 100 MHz, REACT_T_S 0.5 s
      the jammer's geometry, bandwidth and reaction time
  * P_JAMMER_COVERS_L5 50%
      front-line GNSS jammers covering L5/E5; R-AJ-4
  * IMU_TACTICAL_KG 0.25, IMU_TACTICAL_W 3, heading grades 0.5 / 0.2 deg
      inertial class figures
  * SIGMA_P_MEAS_DB 1, SIGMA_P_UNKNOWN_DB 3, SECTOR_BEARING_SIGMA_DEG 15
      the jammer-fix error model
  * GCS Yagi front-to-side 20 dB
      the C2 ground end's rejection of an off-axis jammer
  * section 6 masses, powers and prices
      class figures for the fit; the second radio is the baseline part on its 5 GHz band code at an ASSUMED receive-mostly duty
  * EW_CLASSES bands and ERP
      reported bands from open sources, ERP classes ASSUMED for sizing; R-AJ-4

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
