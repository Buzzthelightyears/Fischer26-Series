<a id="fischer26e-hard"></a>
<!-- page: /chapters/fischer26e-hard.html | slug: fischer26e-hard -->

```yaml
id: "F.E-HARD"
title: Fischer 26E — The hardened ISR configuration: flying through jamming on the Ukrainian front
cluster: FISCHER26
source: /chapters/fischer26e-hard.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-RELAY", "F.E-NAV", "F.E-AJ", "F.E-MODES", "F.E-ISR", "F.E-RO"]
related: ["F.E-ARDU", "F.E-FTP", "F.E-ICD"]
influences: ["F.E-PD", "F.E-MASS", "F.E-SYS"]
status: reference
trl: 2
```

## Fischer 26E — The hardened ISR configuration

*Source page:* `/chapters/fischer26e-hard.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-HARD
*Summary:* "As hardened as possible to resist and fly during jamming on the Ukrainian front, a non-payload, purely ISR aircraft" (operator, 2026-11-02): the threat as the design case, an audit of every dependency the sortie has outside the airframe and what closes each, the full anti-jamming fit (everything `aj` priced, the IMU included, plus an onboard reference map, a recorder and a top-mounted antenna farm), the aircraft re-converged to carry it with its margin, a silent sortie profile (no emitter keyed from the rail to the canopy), the denied-day sortie step by step, and the list of what hardening does not buy. Computed by `fischer26e_hard.py`; this page is generated from it.

> **KEY TAKEAWAY:** 8 of the sortie's 12 outside dependencies are already closed in the design (every link loss is *Continue*, nothing leads home, GNSS is never primary); the rest are sized here (the onboard 105 GB reference map and DEM, the recorder) or rest on an assumed chain (R-NAV-4). The full fit is 1.06 kg, 20 W, about EUR 13,600; on the frozen airframe it leaves -0.1 min over the 1.5 h, which is not a margin, so the aircraft is re-converged to carry it: **69.05 kg, 4.99 m², 12S22P** (+4.22 kg, +2 strings on the unfrozen fixed point; freezing it is the REBASELINE-6 loop, revision 11, R-HARD-1). With the fit a 100 W jammer must be inside 52 km to break the ground hop, 7.9 km to break the air-to-air backbone and 1.3 km to deny GNSS; the 915 MHz C2 has no jammer tolerance on any fit and is a rear-area link. When resisting is not enough the aircraft flies **silent**: no emitter keyed, 1.69 h on station on the frozen airframe with the fit (103 W hotel against 183), the product on the SSD and on the ground 2.6 h after launch; the identification beacon is an emitter and its silence is the operator's call (R-HARD-5). What hardening does not buy is listed: a user under the jammer's own antenna, the mapping backhaul under Starlink denial, featureless or cloud-covered ground, jammers that cover every band, being found, and proof — nothing has flown, and R-HARD-4 (GNSS cut, links cut, radios silent, release in the image chain's zone) is the sortie that proves the configuration.

### The dependency audit

| dependency | lost → | closed by | status |
|---|---|---|---|
| GNSS position | EKF source set 2: image-referenced fixes with the turret (6 m) or VIO (364 m); DR floor 2.0 km per 20 min | nav 3, modes | ASSUMED chain; R-NAV-4 |
| GNSS time | the Cube's clock free-runs; the mission is time-triggered on arming time, not UTC (Lua millis) | ardu Lua, nav R-NAV-5 | closed in design |
| magnetometer heading | image-chain heading (EK3_SRC2_YAW) on station; magnetometer in the climb; a 30 A bus swing (ATP-49) | nav 3d, mfg | closed in design |
| C2 link | Continue; no action depends on it | modes 3, nav 6 | closed in design |
| mesh link | Continue; relay role suspended; neighbours' hops cover the users to the n-1 depth | modes 3, aj 2 | closed in design |
| Starlink | Continue; mapping backhaul lost; product recorded onboard (section 5) | nav 7, this file | recorder ASSUMED |
| the operator | nothing on the aircraft waits for a command after ARM; the rally and the time ceiling end the sortie | modes 2, nav 6 | closed in design |
| the launch site | never revisited by any autonomous action; the rally point is elsewhere | nav 6, ardu | closed in design |
| a georeferenced reference | needed by the image chain: carried ONBOARD (section 3), not fetched | this file | sized here |
| a DEM | baro-DEM altitude (fcs): carried onboard with the reference | fcs 8, this file | sized here |
| the Jetson | the FC continues on set 1 (GNSS if any) else DR; the time ceiling still fires | modes 3 | closed in design; HIL R-MODES-2 |
| air data | synthetic airspeed at fcs's floor; 1.32x cruise power | fcs 8, modes 3 | closed in design |

### The full fit

| item | kg | W | EUR | basis |
|---|---:|---:|---:|---|
| sectored pod antennas (2 per pod) | 0.080 | 0.0 | 150 | ASSUMED class figures |
| top-of-wing air-to-air antenna + diplexer/switch | 0.060 | 0.5 | 120 | ASSUMED; R-AJ-3 |
| second mesh radio on 5.8 GHz (band agility; L-band rejected, inside the wideband sets) | 0.258 | 10.8 | 3,000 | the baseline part on its 5 GHz band code; duty ASSUMED |
| GNSS: 4-element CRPA, L1+L5, top-mounted | 0.350 | 2.5 | 4,000 | ASSUMED class figures; nav R-NAV-6 |
| tactical IMU | 0.250 | 3.0 | 6,000 | ASSUMED class figures |
| onboard reference map + DEM (NVMe) for the image chain, no link needed | 0.012 | 3.0 | 250 | ASSUMED; sized below |
| silent-sortie recorder (same NVMe), product offloaded at the rally | 0.000 | 0.0 | 0 | shares the SSD |
| top-mounted antenna farm: GNSS CRPA + air-to-air on the wing upper surface, belly sectors for users | 0.050 | 0.0 | 80 | mounts, coax; ASSUMED |

### The re-converged aircraft (1.5 h + 5%, unfrozen fixed point)

| aircraft | MTOW kg | S m² | span m | pack | Wh usable | hotel W |
|---|---:|---:|---:|---|---:|---:|
| baseline (pd's fixed point, unfrozen) | 64.83 | 4.68 | 6.84 | 12S20P | 4,700 | 183.5 |
| hardened: full fit | 69.05 | 4.99 | 7.06 | 12S22P | 5,170 | 203.2 |
| silent-only ISR (emitters off, fit on) | 65.52 | 4.73 | 6.88 | 12S20P | 4,700 | 103.4 |

### What it resists (100 W jammer; stand-off inside which the link breaks)

| link | km |
|---|---:|
| mesh ground hop, baseline | in view |
| mesh ground hop, hardened (sector + processing) | 51.9 |
| mesh air-to-air hop, baseline | 124.8 |
| mesh air-to-air hop, hardened (sector + shield + processing) | 7.9 |
| GNSS L1, bare antenna | 127.4 |
| GNSS, top-mounted CRPA with the shield | 1.3 |
| C2 915 MHz, any fit | in view |

### The denied-day sortie

| step | what the aircraft does | rests on |
|---|---|---|
| pre-flight | origin set from the surveyed launch point (SET_GPS_GLOBAL_ORIGIN); map tiles for the sortie area verified on the SSD; rally point and fence uploaded; ARMING_CHECK without GPS/RC; radios keyed OFF if silent | modes 4-5 |
| rail | NAV_TAKEOFF on acceleration; attitude on the IMU, altitude on baro; no fix needed | modes 2, ardu |
| climb | loiter over the field: VIO closes the loop on the field every lap; magnetometer heading; the image chain takes over as soon as the ground is in the turret's field | nav 3a-3b |
| transit | image-referenced fixes against the onboard map every 10 s; DR between; wind re-estimated | nav 3b |
| station | 1.5 h mapping on the image chain (6 m); product recorded; if the mesh is up, relay on the shielded air-to-air hop and the sector to the users; if not, silent | nav 4, aj 2, this file 5 |
| link outage | nothing changes (Continue); the mission manager logs it | modes 3 |
| GNSS spoof attempt | set 2 is the truth; a GNSS fix inconsistent with the image chain is dropped | nav 3c, modes 3 |
| jammer in view | RSSI logged per link; two nodes' reports give a fix by power ratio (R-AJ-5); rate falls to the lowest point | aj 4 |
| energy low or planned end | RTL resolves to the rally; the glide covers the first 25 km into 10 m/s | nav 6, ardu |
| rally loiter | release on position (image chain) or on the time ceiling; never on a command | nav 6, ardu Lua |
| ground | product offloaded by cable at the rally; the SSD's map stays; pack swap; the aircraft never goes home | this file 5 |

### Listing
```
FISCHER 26E — LAYER 3 `hard`: THE HARDENED ISR CONFIGURATION (revision 10)

============================================================================================
0. SUMMARY — the hardened ISR aircraft
============================================================================================
  Every dependency the sortie has on anything outside the airframe is listed in section 2
  and each is either removed or duplicated: 8 of 12 are closed in the design, the rest are
  sized here or rest on an ASSUMED chain. The full fit (section 3: everything `aj` priced,
  the IMU and the 5.8 GHz second radio included, plus an onboard 105 GB reference map so
  the image chain needs no link, a top-mounted antenna farm and a recorder) is 1.06 kg, 20
  W, about EUR 13,600. On the frozen airframe it leaves -0.1 min over the 1.5 h (the
  baseline has +5.7); re-converged to carry it with the 5% margin the aircraft is 69.05 kg
  on 4.99 m^2 and 22P (+4.22 kg, +2 strings). With it a 100 W jammer must be inside 52 km
  to break the ground hop, 7.9 km to break the air-to-air hop and 1.3 km to deny GNSS; and
  when that is not enough the aircraft flies SILENT: no emitter keyed, 1.69 h on station on
  the frozen airframe (the hardened aircraft's pack is sized for the full hotel, so silent
  it holds longer still), the product on the SSD and on the ground 2.6 h after launch.
  Nothing here has flown; R-HARD-4 is the sortie that proves it.

============================================================================================
1. THE THREAT AS THE DESIGN CASE
============================================================================================
  * GNSS L1/E1: jammed continuously along the line; spoofed in places (nav 3c, aj 3)
  * GNSS L5/E5a: jammed by a share of the sets (aj assumes 50%, R-AJ-4) (aj 3)
  * 2.4 GHz (mesh, RC): jammed continuously over the line (the FPV control band) (aj 1-2)
  * 868/915 MHz (C2, ID set): jammed continuously (the other FPV band); the 915 MHz choice
  is also a band question (aj 1, radio security 9)
  * L-band 1.4 GHz: inside the wideband sets' reported coverage: rejected as a second band
  (aj 1b) (aj 1b)
  * 5.8 GHz (second mesh band): above the wideband sets; reached only by the trench
  anti-drone class (aj 1b) (aj 1b, 6a)
  * Starlink Ku: degraded in episodes; the terminal's own GNSS is the easier attack;
  provider geofence (nav R-NAV-8)
  * every emission: a direction-finding target for the EW and the artillery behind it
  (modes EMCON, section 5 here)

============================================================================================
2. THE DEPENDENCY AUDIT — the sortie must survive losing all of these at once
============================================================================================
  * GNSS position -> EKF source set 2: image-referenced fixes with the turret (6 m) or VIO
  (364 m); DR floor 2.0 km per 20 min. [nav 3, modes; ASSUMED chain; R-NAV-4]
  * GNSS time -> the Cube's clock free-runs; the mission is time-triggered on arming time,
  not UTC (Lua millis). [ardu Lua, nav R-NAV-5; closed in design]
  * magnetometer heading -> image-chain heading (EK3_SRC2_YAW) on station; magnetometer in
  the climb; a 30 A bus swing (ATP-49). [nav 3d, mfg; closed in design]
  * C2 link -> Continue; no action depends on it. [modes 3, nav 6; closed in design]
  * mesh link -> Continue; relay role suspended; neighbours' hops cover the users to the
  n-1 depth. [modes 3, aj 2; closed in design]
  * Starlink -> Continue; mapping backhaul lost; product recorded onboard (section 5). [nav
  7, this file; recorder ASSUMED]
  * the operator -> nothing on the aircraft waits for a command after ARM; the rally and
  the time ceiling end the sortie. [modes 2, nav 6; closed in design]
  * the launch site -> never revisited by any autonomous action; the rally point is
  elsewhere. [nav 6, ardu; closed in design]
  * a georeferenced reference -> needed by the image chain: carried ONBOARD (section 3),
  not fetched. [this file; sized here]
  * a DEM -> baro-DEM altitude (fcs): carried onboard with the reference. [fcs 8, this
  file; sized here]
  * the Jetson -> the FC continues on set 1 (GNSS if any) else DR; the time ceiling still
  fires. [modes 3; closed in design; HIL R-MODES-2]
  * air data -> synthetic airspeed at fcs's floor; 1.32x cruise power. [fcs 8, modes 3;
  closed in design]

============================================================================================
3. THE FULL FIT (aj section 6, everything, plus the map, the antenna farm and the recorder)
============================================================================================
  item                                                                               kg     W     EUR
  sectored pod antennas (2 per pod)                                               0.080   0.0     150
  top-of-wing air-to-air antenna + diplexer/switch                                0.060   0.5     120
  second mesh radio on 5.8 GHz (band agility; L-band rejected, inside the wideba  0.258  10.8   3,000
  GNSS: 4-element CRPA, L1+L5, top-mounted                                        0.350   2.5   4,000
  tactical IMU                                                                    0.250   3.0   6,000
  onboard reference map + DEM (NVMe) for the image chain, no link needed          0.012   3.0     250
  silent-sortie recorder (same NVMe), product offloaded at the rally              0.000   0.0       0
  top-mounted antenna farm: GNSS CRPA + air-to-air on the wing upper surface, be  0.050   0.0      80
  total                                                                           1.060  19.8  13,600
  reference map: 100 x 175 km at 0.5 m, 3 layers, 0.5 B/px -> 105 GB (ASSUMED); recorder 2.0 GB per station; the 2 TB SSD holds the map and 936 sorties
  on the frozen airframe: station 1.498 h (-0.1 min over the requirement; baseline 1.595 h, +5.7 min)
  what it resists (100 W jammer, stand-off inside which the link breaks):
    mesh ground hop, baseline                                        in view km
    mesh ground hop, hardened (sector + processing)                     51.9 km
    mesh air-to-air hop, baseline                                      124.8 km
    mesh air-to-air hop, hardened (sector + shield + processing)         7.9 km
    GNSS L1, bare antenna                                              127.4 km
    GNSS, top-mounted CRPA with the shield                               1.3 km
    C2 915 MHz, any fit                                              in view km

============================================================================================
4. THE RE-CONVERGED HARDENED AIRCRAFT (pd.size_design with the fit in the books, 1.5 h + 5%)
============================================================================================
  aircraft                              MTOW kg   S m^2  span m    pack  pack kg  Wh usable  hotel W
  baseline (pd's fixed point, unfrozen)    64.83    4.68    6.84  12S20P    16.96      4,700    183.5
  hardened: full fit                      69.05    4.99    7.06  12S22P    18.07      5,170    203.2
  silent-only ISR (emitters off, fit on)    65.52    4.73    6.88  12S20P    16.28      4,700    103.4
  The hardened aircraft is +4.22 kg and +2 pack strings on the unfrozen fixed point;
  freezing it (wing on the layout grid, whole strings, CG and pack station) is the
  REBASELINE-6 loop, to be run as revision 11 if the operator adopts R-HARD-1. The
  silent-only aircraft is +0.69 kg against the baseline and -3.53 kg against the hardened
  one: it carries the fit's mass and not the radios' hotel.

============================================================================================
5. THE SILENT SORTIE — no emitter keyed from the rail to the canopy
============================================================================================
  station hotel: baseline 183.5 W; emitters off (starlink, manet_B8, c2, id_beacon, dome) 94.4 W; with the fit's CRPA, SSD and IMU 103.4 W
  station: frozen airframe + fit 1.69 h against 1.59 h baseline (the hardened aircraft's pack is sized for 203 W, so silent it holds longer still; not computed on the unfrozen point)
  product: 2.0 GB on the SSD, on the ground 2.6 h after launch (sortie + rally leg)
  Silent is the hardest configuration there is against jamming and direction finding:
  nothing to jam, nothing to find. It costs the live product and the mesh role, which is
  why `modes` carries EMCON as a command and this file makes it a profile. the
  identification beacon is an emitter: silent means the fleet picture does not show the
  aircraft (IFF risk, operator's call) (R-HARD-5).

============================================================================================
6. THE DENIED-DAY SORTIE, STEP BY STEP
============================================================================================
  * pre-flight: origin set from the surveyed launch point (SET_GPS_GLOBAL_ORIGIN); map
  tiles for the sortie area verified on the SSD; rally point and fence uploaded;
  ARMING_CHECK without GPS/RC; radios keyed OFF if silent. [modes 4-5]
  * rail: NAV_TAKEOFF on acceleration; attitude on the IMU, altitude on baro; no fix
  needed. [modes 2, ardu]
  * climb: loiter over the field: VIO closes the loop on the field every lap; magnetometer
  heading; the image chain takes over as soon as the ground is in the turret's field. [nav
  3a-3b]
  * transit: image-referenced fixes against the onboard map every 10 s; DR between; wind
  re-estimated. [nav 3b]
  * station: 1.5 h mapping on the image chain (6 m); product recorded; if the mesh is up,
  relay on the shielded air-to-air hop and the sector to the users; if not, silent. [nav 4,
  aj 2, this file 5]
  * link outage: nothing changes (Continue); the mission manager logs it. [modes 3]
  * GNSS spoof attempt: set 2 is the truth; a GNSS fix inconsistent with the image chain is
  dropped. [nav 3c, modes 3]
  * jammer in view: RSSI logged per link; two nodes' reports give a fix by power ratio
  (R-AJ-5); rate falls to the lowest point. [aj 4]
  * energy low or planned end: RTL resolves to the rally; the glide covers the first 25 km
  into 10 m/s. [nav 6, ardu]
  * rally loiter: release on position (image chain) or on the time ceiling; never on a
  command. [nav 6, ardu Lua]
  * ground: product offloaded by cable at the rally; the SSD's map stays; pack swap; the
  aircraft never goes home. [this file 5]

============================================================================================
7. WHAT 'AS HARDENED AS POSSIBLE' DOES NOT BUY
============================================================================================
  * a user the jammer sits next to: no decibel at the aircraft reaches a ground radio under
  a jammer's own antenna; the neighbour's hop does not either
  * mapping backhaul under Starlink denial: 78 kbit/s per node through the chain against
  11.2 Mbit/s: the product waits for the rally
  * featureless or cloud-covered ground: the image chain needs the ground; VIO's anchor
  error and then DR take over (nav 3a); the IMU is in the fit for this case
  * a jammer that also covers L5 and L-band: the second bands are hedges, not guarantees
  (R-AJ-4)
  * being found: a silent aircraft is not emitting; it is still a 6.9 m aircraft at 3,200 m
  to a radar; out of scope since rev 4
  * proof: every decibel of the fit is a class figure (R-AJ-1, R-AJ-3) and nothing here has
  flown (R-AJ-6, R-NAV-1)

============================================================================================
REQUIREMENTS
============================================================================================
  R-HARD-1 [programme] Carry the full fit of section 3 (1.06 kg, 20 W, about EUR 13,600) on
  every airframe and re-converge the aircraft on it (section 4: 69.05 kg, 22P) so the 1.5 h
  keeps its 5% margin; on the frozen airframe the fit leaves -0.1 min, which is not a
  margin.
  R-HARD-2 [programme] The reference map and DEM for the theatre are carried ONBOARD (105
  GB for a 100 x 175 km strip at 0.5 m in 3 layers, ASSUMED) and refreshed by cable at the
  rally; the image chain never fetches a tile in flight.
  R-HARD-3 [modes/software] A SILENT sortie profile: no transmitter keyed from the rail to
  the canopy (radios, Starlink, ID beacon, dome), product recorded onboard, EMCON as the
  default and the mesh role as the exception; station 1.69 h on the frozen airframe with
  the fit.
  R-HARD-4 [HIL then flight] The denied-day sortie of section 6 flown end to end with GNSS
  cut, both links cut, Starlink off and the radios silent: release inside the image chain's
  zone, product on the SSD; this is the acceptance of the hardened configuration (R-NAV-1,
  R-NAV-5, R-AJ-6 together).
  R-HARD-5 [operator] the identification beacon is an emitter: silent means the fleet
  picture does not show the aircraft (IFF risk, operator's call); state whether the beacon
  stays on in the silent profile.

  selfcheck: 14 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * MAP_GSD_M 0.5, MAP_BYTES_PER_PX 0.5, MAP_LAYERS 3, SSD 2 TB / 12 g / 3 W / EUR 250
      the onboard reference map and its storage; class figures
  * antenna farm 50 g, EUR 80
      mounts and coax for the top-mounted and belly antennas
  * silent profile: every emitter off, the IMU, CRPA and SSD on
      the hotel of section 5
  * the re-convergence puts the fit in the avionics row
      the way ro books a radio swap; the CG shift is inside the design margin as for the ID set (relay 3.3) — to be re-checked by mass

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
