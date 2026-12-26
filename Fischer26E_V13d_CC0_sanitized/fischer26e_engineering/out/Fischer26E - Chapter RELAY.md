<a id="fischer26e-relay"></a>
<!-- page: /chapters/fischer26e-relay.html | slug: fischer26e-relay -->

```yaml
id: "F.E-RELAY"
title: Fischer 26E — The mesh: flying masts along the front, identification set, relay arbitration
cluster: FISCHER26
source: /chapters/fischer26e-relay.html
depends_on: ["F.E-PD", "F.E-SYS"]
related: ["F.E-ARDU", "IFF.M4", "IFF.F1", "AP.1"]
influences: ["F.E-MASS", "F.E-MFG"]
status: reference
trl: 2
```

## Fischer 26E — Mesh backbone, identification set and relay arbitration

*Source page:* `/chapters/fischer26e-relay.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-RELAY
*Summary:* The 26E as a line of flying masts backhauling to Delta (spacing, n-1, fleet, uplink), and what the backbone role costs the 26E and where it stops: continuous relay and the fleet identification set booked as load and mass, the burst as a peak-current case, RELAY_RESERVE computed and adjudicated, Starlink Mini pointing on a banked airframe, and `would_break_link_to()` with a link budget behind it. Computed by `fischer26e_relay.py`; this page is generated from it. Revision 5 (tiered radios, handover of 2026-10-07) on revision 4 (handover of 2026-10-06, section 3).

> **KEY TAKEAWAY:** The 26E's primary role is the mesh: a line of flying masts at 3,200 m AGL along the front, extending the ground radios forward and between nodes, so losing one node opens a gap and never isolates another. Altitude is what the mast buys: to a ground user behind a 100 m ridge a 15 m ground mast reaches 2.0 km, the 26E 56 km. Revision 5 budgets every link on the fleet's MANET radios by tier instead of the C2 placeholder, which was optimistic (52 km radius against 16 km for Tier A, 31 km for the Silvus SC4400E class at 1 W, 87 km at 8 W and 68 km for the SL5200 class). Spacing that survives a lost node at the 115.2 kbit/s base rate is 8 km (Tier A), 15 km (B), 44 km (B at 8 W) and 34 km (B+), so a 100 km front held 24 h takes 56, 32, 16 or 16 aircraft. Tier A carries no Starlink, so its chain is the only backhaul and carries telemetry, not mapping (under 0.2 Mbit/s per node against 11.2). Against the aircraft, which is the Tier B8 baseline, the tiers move the station hotel to 114 (A), 163 (B), 183 (B at 8 W, the baseline) and 151 W (B+); the station margin to the 1.5 h requirement becomes +0.325, +0.135, +0.095 and +0.171 h, on the derived descent. The aircraft is re-converged on Tier B8; the other tiers are overlays on it (R-RELAY-2). The identification set is 322 g (20 fixed-frequency receivers for 10 channel sets, R-RELAY-5). The burst is a rail-sizing case (4.2 A per cell against 12 A; the 12 V converter is rated for it, R-RELAY-6). A separate RELAY_RESERVE is rejected at 20.0 kg per hour. The Starlink Mini keeps 68% of the above-mask sky in the 20° orbit; its tracking and re-acquisition are a flight test (R-RELAY-3).

### Listing
```
FISCHER 26E — THE MESH BACKBONE (rev 5: tiered MANET radios; rev 4 handover 2026-10-06 section 3; the front-line mesh)
aircraft 65.08 kg, hotel 183.5 W on station (relay and ID set on)

============================================================================================
3.1 / 3.3  RELAY DUTY AND THE IDENTIFICATION SET (built up in `sys`, booked in `pd`)
============================================================================================
  Relay transmit is on in every flight phase (sys: launch, climb, station, descent). Station
     hotel 183.5 W against 136.7 W mapping-only. Identification set 322 g (pd.ID_SET_MASS
     322 g), 1.93 W beacon + 1.91 W courier bank at the 5 V rail.
  Heat: each boom-root box dissipates 1.28 W mean (its bank listening, its beacon module at
     23% duty, less the RF it radiates): 2.1 K over ambient at cruise on 0.02 m^2 (ASSUMED).
     Negligible: no heat path is needed, and the 25 g C3 pair adds 0.82 W to the avionics
     tray env already carries.

============================================================================================
3.2  THE BURST: PEAK BUS DEMAND
============================================================================================
  Every emitter keyed at once in the WOT climb at the rail exit, end of discharge (36.0 V):
     hotel peak 242 W (the MANET radio at its rated 8 W RF, Starlink 40 W, both beacon
     modules keyed) plus the motor's 2,761 W: 83.4 A from the pack, 4.17 A per cell against
     the cell's 12 A continuous (35%).
  The 12 V converter delivers 84.3 W at the burst (0.0 W of it the burst over the continuous
     relay): it must be rated 105 W continuous (R-RELAY-6) — the steady station load alone
     would size it at 101 W. A 2 s burst costs 0.0 mWh over the continuous relay: the burst
     is a rail-sizing case, not an energy case.

============================================================================================
3.4  RELAY_RESERVE — computed, then adjudicated
============================================================================================
  Relay-only flight (camera, cryocooler and gimbal off, Jetson at 15 W) draws 140.9 W hotel,
     1,325 W at the pack against 1,368 W mapping. The aircraft holds 1.595 h against 1.5 h:
     its 5.7 min of margin, spent relay-only after mapping, is 5.9 min of extra relay.
     relay reserve (h)   MTOW re-sized (kg)
                  0.00                64.83
                  0.25                69.55
                  0.50                74.81
                  1.00                87.39
  Every hour of relay reserve costs 20.0 kg of aircraft. VERDICT: REJECTED as a second,
     separate reserve: a fixed reserve is energy carried for a duty nobody has sized.
     Adopted instead: relay time is a REQUIREMENT the operator states (R-RELAY-1), and the
     aircraft is sized to T_station + t_relay x 0.969; until it is stated, the margin above
     buys the relay-only tail.

============================================================================================
3.5  STARLINK MINI POINTING ON A BANKED, TURNING AIRFRAME
============================================================================================
  The Mini's field of view is 110 deg (spec sheet), so flat on the spine it reaches 35 deg
     elevation in level flight. Rev 4's `sys` carried a 50 deg half-cone (ASSUMED) and from
     it a 15 deg bank limit (R-SYS-7) that had no geometric basis: a 25 deg satellite lies
     outside either cone in level flight and comes into view only on the LOW-wing side once
     the bank passes 10 deg (cross-audit A-56). Rev 6 closed it: `sys` now holds the cited
     cone and this function, and R-SYS-7 is the availability rule: at least 50% of the sky
     above the mask, which holds to 43.5 deg of bank (43 m orbit radius). What matters is
     the share of the above-mask sky the array sees:
  bank (deg)  mask 25 deg   mask 5 deg    reach low/high wing (deg)  yaw rate (deg/s)
           0        74.5%        47.1%            35 / 35                         0.0
          10        73.8%        46.8%            25 / 45                         4.9
          15        71.4%        46.8%            20 / 50                         7.5
          20        68.2%        46.7%            15 / 55                        10.2
          25        64.5%        46.7%            10 / 60                        13.1
          30        60.6%        46.7%             5 / 65                        16.2
  In the station orbit the array loses the low sky on the high-wing side (55 deg reach at 20
     deg bank) and must counter-steer the orbit's yaw rate. Neither the array's tracking of
     body rates nor its re-acquisition time after a blockage is published: R-RELAY-3. The
     flight code holds the orbit bank at or below 20 deg when Starlink is the egress and
     treats a Starlink outage longer than the re-acquisition time as a reason to level the
     wings, not to leave station.

============================================================================================
3.6  RELAY-VERSUS-MAPPING: would_break_link_to()
============================================================================================
  One hop, aircraft at 3,200 m AGL to a 15 m mast, 10 dB required margin, the base rate
     (115.2 kbit/s, the lowest operating point of each radio), 2 dBi omni at both ends.
     Radius that holds, by radio tier (flat ground; behind a 100 m ridge 2 km from the mast;
     the same ridge with the aircraft at 600 m AGL). Radio horizon over flat ground 249 km:
  radio                                                             flat (km)  ridge (km)  ridge, low (km)
  rev 4 placeholder (915 MHz, 1 W, C2 class)                             51.9        51.9             11.7
  A: Tier A: pMDDL2450 class, 2.4 GHz, 1 W                               16.1        16.1             12.3
  B1: Tier B (low power): Silvus SC4400E class, 2.4 GHz, 1 W             30.8        30.8             12.3
  B8: Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W             87.3        62.8             12.3
  Bp: Tier B+: Silvus SL5200 class, L-band 1.4 GHz, 2 W                  68.2        61.1             12.0
  The rev 4 placeholder flattered the link: 915 MHz loses 8.5 dB less to free space than 2.4
     GHz, and a 200 kHz GFSK modem has a cheaper noise floor than the MANET waveforms' 4 to
     5 MHz. Tiers that beat its flat-ground radius: B8, Bp. The waypoints below use the
     baseline tier (B8):
  waypoint (   20,    20) km at  3200 m: holds — mast 0: 28 km +20 dB, mast 1: 28 km +20 dB, mast 2: 45 km +16 dB
  waypoint (   90,     0) km at  3200 m: BREAKS — mast 0: 90 km +10 dB, mast 1: 50 km +15 dB, mast 2: 108 km +8 dB
  waypoint (   20,    20) km at   600 m: holds — mast 0: 28 km +20 dB, mast 1: 28 km +20 dB, mast 2: 45 km +16 dB

============================================================================================
3.7  THE MESH ALONG THE FRONT: FLYING MASTS, STARLINK HOME TO DELTA
============================================================================================
  Concept (operator, 2026-10-06): the 26Es are masts strung along the front at 3,200 m AGL,
     extending the radios forward and between each other; each node backhauls through its
     own Starlink to Delta. Every node has its own path home, so losing one never isolates
     another: it opens a gap in the coverage the chain lays. A node that loses only its
     Starlink routes through a neighbour's over the node-to-node hop, which the spacing
     below keeps even across a lost node. Radio: each tier of sys.RADIO_TIERS, 2 dBi omni
     both ends, 10 dB margin; flat terrain, line of sight. Design spacing keeps 50% of a
     node's ground radius as forward reach across a lost node's gap (ASSUMED rule), capped
     so the two neighbours of a lost node still reach each other air to air.
  rev 4 placeholder (915 MHz, 1 W, 115.2 kbit/s GFSK): kept only to show what the change did
       rate node-node  gnd 15 m low 300 m  spacing reach fwd reach n-1  nodes  aircraft
    (bit/s)      (km)      (km)      (km)     (km)      (km)      (km) /100 km      24 h
    115.2 k      52.0      52.0      52.0     26.0      50.3      45.0      5        20
      1.0 M      17.6      17.6      17.6      8.8      17.1      15.3     13        52
      4.0 M       8.8       8.8       8.8      4.4       8.5       7.6     24        96
  Tier A: pMDDL2450 class, 2.4 GHz, 1 W
       rate node-node  gnd 15 m low 300 m  spacing reach fwd reach n-1  nodes  aircraft
    (bit/s)      (km)      (km)      (km)     (km)      (km)      (km) /100 km      24 h
    115.2 k      16.4      16.4      16.4      8.2      15.9      14.2     14        56
      1.0 M      16.4      16.4      16.4      8.2      15.9      14.2     14        56
      4.0 M      11.0      11.0      11.0      5.5      10.6       9.5     20        80
  Tier B (low power): Silvus SC4400E class, 2.4 GHz, 1 W
       rate node-node  gnd 15 m low 300 m  spacing reach fwd reach n-1  nodes  aircraft
    (bit/s)      (km)      (km)      (km)     (km)      (km)      (km) /100 km      24 h
    115.2 k      31.0      31.0      31.0     15.5      30.0      26.8      8        32
      1.0 M      15.5      15.5      15.5      7.7      15.0      13.4     14        56
      4.0 M       7.7       7.7       7.7      3.9       7.5       6.7     27       108
  Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W
       rate node-node  gnd 15 m low 300 m  spacing reach fwd reach n-1  nodes  aircraft
    (bit/s)      (km)      (km)      (km)     (km)      (km)      (km) /100 km      24 h
    115.2 k      87.3      87.3      87.3     43.7      84.6      75.6      4        16
      1.0 M      43.7      43.7      43.7     21.8      42.3      37.8      6        24
      4.0 M      21.8      21.8      21.8     10.9      21.1      18.9     11        44
  Tier B+: Silvus SL5200 class, L-band 1.4 GHz, 2 W
       rate node-node  gnd 15 m low 300 m  spacing reach fwd reach n-1  nodes  aircraft
    (bit/s)      (km)      (km)      (km)     (km)      (km)      (km) /100 km      24 h
    115.2 k      68.2      68.2      68.2     34.1      66.1      59.1      4        16
      1.0 M      34.1      34.1      34.1     17.1      33.0      29.6      7        28
      4.0 M      17.1      17.1      17.1      8.5      16.5      14.8     13        52
  Reach is measured from the node's track, before any stand-off behind the line. Aircraft
     for 24 h are nodes x ops's 4 per continuously held station (1.5 h sorties, handover
     included). A rate is carried by the most sensitive operating point of the radio that
     meets it, so range falls in steps with the waveform. Tier A's rows use the full
     pMDDL2450 modulation table (revision 6; revision 5 held three points and gave 1.4 km at
     4 Mbit/s). At 3,200 m the horizon to a 15 m mast is 249 km: the link budget, not the
     horizon, binds on every tier, so antenna gain or power buys spacing directly (range
     scales as 10^(dB/20) in free space, and only the aircraft end can be upgraded: a ground
     user keeps a whip. A 70 mm pod face holds about 2 to 3.5 dBi at 2.44 GHz (about 5 dBi
     for a patch) and less at L-band; the 0.30 m mast holds two collinear elements, about 5
     dBi at 2.44 GHz and 2 to 3.5 dBi at 1.4 GHz, with a 25 degree vertical beam that loses
     about 7 dB on the low-wing side of a 20 degree bank unless the gimbal counter-rolls. 5
     dBi on the aircraft only is +3 dB, a 1.41x hop; the 4x of tracked 8 dBi at both ends
     applies to aircraft-to-aircraft hops only and needs a 460 to 620 mm antenna; grazing 2
     to 4 degree paths will not follow the free-space law). The n-1 rule keeps every
     neighbour pair of a lost node in air-to-air reach in all rows, so the chain stays
     connected end to end with any one node gone.
  Backhaul to Delta on the Starlink tiers (B, B8, B+): the Mini's 12 Mbit/s sustained uplink
     (ASSUMED class figure) carries the node's own mapping (11.2 Mbit/s) with 0.8 Mbit/s
     left for clients: 0 MWIR-class video streams, or about 400 telemetry clients at 2
     kbit/s. With mapping off the node passes 11.8 Mbit/s for clients (3 video streams). The
     uplink, not the radio, is the mesh's capacity limit when mapping: R-RELAY-7.
  What altitude buys (3.7a). Reach to a ground user's 2 m antenna at the base rate, flat and
     behind a 100 m ridge 2 km in front of the user (0.6 of the first Fresnel zone clear):
  tier                             flat (km)  behind the ridge (km)
  A      ground mast 15 m               16.4                    2.0
  A      26E at 3200 m AGL              16.1                   16.1
  B1     ground mast 15 m               21.8                    2.0
  B1     26E at 3200 m AGL              30.8                   30.8
  B8     ground mast 15 m               21.8                    2.0
  B8     26E at 3200 m AGL              87.3                   56.3
  Bp     ground mast 15 m               21.8                    2.0
  Bp     26E at 3200 m AGL              68.2                   54.9
  The ground mast is bounded by the horizon and by any ridge near the user; the 26E looks
     down on the ridge and is bounded only by the link budget. Endurance: relay is on in
     every phase, so station time is mesh time (3.8 gives it per tier).

============================================================================================
3.8  THE RADIO TIERS: HOTEL, ENDURANCE, CHAIN, SOURCES (rev 5, handover 2026-10-07 section 2)
============================================================================================
  The family runs on the MANET mesh through the shared core avionics: the Cube Orange+
     flies, the Jetson Orin Nano Super (15 W, 67 TOPS sparse; 33 TOPS dense) runs the mesh,
     FHSS and whitelist management and the ORB-SLAM3 navigation correction, and the radio
     sits on the Cube's SERIAL2 (MAVLink2, 921,600 baud) with Ethernet to the Jetson. The
     radio is a part swap. Rev 6: the aircraft (65.08 kg, 12S20P) is converged on Tier B8
     (43 W DC, 258 g, Starlink Mini kept), so that row IS the aircraft. The other tiers are
     overlays against it: the baseline radio's row is replaced by the tier's draw at its
     stated transmit power (datasheet upper figure, booked continuous), the radio-mass
     difference is added, and Tier A drops the Starlink (1.26 kg with mount and converter).
     To change the baseline set pd.RADIO_TIER and re-run the loop.
  tier      TX  DC (W) radio (g)  hotel (W)  d mass (kg) station (h)  margin (h)  re-size (kg)
  A        30d     8.0       165      113.9       -1.353       1.825      +0.325          0.00
  B1       30d    24.0       258      162.8       +0.000       1.635      +0.135          0.00
  B8       39d    43.0       258      183.5       +0.000       1.595      +0.095          0.00
  Bp       33d    13.0        52      150.9       -0.206       1.671      +0.171          0.00
  Margin is the overlay's layer 1 endurance against the 1.5 h requirement; the descent is
     booked from the polar (rev 6), so there is no separate SITL penalty. The baseline row
     is the converged aircraft (1.595 h). Tiers that hold the 1.5 h on this pack: A, B1, B8,
     Bp. The re-size column is the shortfall of the rest at 20.6 kg per station hour
     (relay_reserve_sizing's slope), at most 0.00 kg: the pack and airframe stand, the
     margin is what moves. The overlay carries the layer 1 endurance change; prop's chain
     differs from layer 1's by under the 0.04 h convergence tolerance (mass section 8).
  Mesh-only (camera, cryocooler, gimbal off), same aircraft: A 71 W, 1.92 h; B1 120 W, 1.72
     h; B8 141 W, 1.68 h; Bp 108 W, 1.76 h. The separate 915 MHz C2 radio on sys's 12 V rail
     costs 3.3 W on station; with MAVLink2 on the MANET radio's SERIAL2 it is a duplicate
     path. It is NOT removed here (a C2 link to the ground station that survives a mesh
     failure is the operator's call).
  Starlink-free chain (Tier A: the mesh radio is the only backhaul; upper bound, one channel, nothing else on the air):
  tier       rate   hop rate  nodes /100 km  per-node share  mapping needs
  A       115.2 k     1.51 M             14          108 k        11.2 M
  A         1.0 M     1.51 M             14          108 k        11.2 M
  A         4.0 M     4.40 M             20          220 k        11.2 M
  B1      115.2 k     0.31 M              8           39 k        11.2 M
  B1        1.0 M     1.25 M             14           89 k        11.2 M
  B1        4.0 M     5.00 M             27          185 k        11.2 M
  B8      115.2 k     0.31 M              4           78 k        11.2 M
  B8        1.0 M     1.25 M              6          208 k        11.2 M
  B8        4.0 M     5.00 M             11          455 k        11.2 M
  Bp      115.2 k     0.31 M              4           78 k        11.2 M
  Bp        1.0 M     1.25 M              7          179 k        11.2 M
  Bp        4.0 M     5.00 M             13          385 k        11.2 M
  On Tier A the chain carries telemetry and orders (about 2 kbit/s per client) and cannot
     carry a node's mapping product (11.2 Mbit/s) at any spacing: even the 25 Mbit/s point
     shared by the nodes behind it gives a node under 0.2 Mbit/s. A Starlink-free fleet is a
     mesh-and-relay fleet; mapping stays on board (recorded) or on the Starlink tiers. Where
     Tier A nodes are fitted with no Starlink the front still needs one egress per chain at
     its Delta end. This is the single largest consequence of the tier choice (R-RELAY-2,
     R-RELAY-7).
  Sources. A: Microhard pMDDL2450 brochure Rev 1.3.0 (microhardcorp.com): 2.402-2.478 GHz,
     up to 1 W, 7-30 V enclosed, 165 g enclosed. DC draw is NOT printed by Microhard in any
     brochure or manual retrieved; the closest measured and claimed analogues (UAVOS pMDDL
     carrier 11-12 W at 30 dBm, Doodle Labs Mini-OEM 2.4 GHz 8 W peak, Radioforce RFOB-302 8
     W typical, Mobilicom 12-13 W) put a continuously transmitting 1 W radio at about 8 W
     (11 W peak): 8 W is booked, ASSUMED on those analogues; the unit must be bench-logged
     (R-RELAY-9). EUR 80-200 is the whitepaper's class figure for Chinese-built units;
     Microhard itself is Canadian, so the datasheet figures are the class reference, not the
     fitted part's | B1: Silvus StreamCaster 4400E datasheet (2026-03): 300 MHz-6 GHz by
     band code, 1 mW-8 W native (SC4480), -102 dBm at 5 MHz, up to 100 Mbit/s adaptive, 9-20
     VDC, 8-24 W at 1 W TX, 258 g. Band 2.4 GHz is an assumed band-code choice. EUR
     2,500-3,500 from the whitepaper | B8: same datasheet: 8 W native on the SC4480, 8-43 W
     at 8 W TX | Bp: Silvus StreamCaster LITE 5200 SL5200 datasheet: L-band 1350-1440 MHz,
     S-band 2200-2500 MHz, 1 mW-2 W native (4 W effective with beamforming), -101 dBm at 5
     MHz, 100 Mbit/s adaptive, 9-32 VDC, 4-13 W at 2 W TX, 52 g with shields; the datasheet
     marks the spectrum-dominance features ITAR-controlled. The handover's '12 W mil-band'
     is NOT on this datasheet; price is quote-only, the SC4400 band is ASSUMED

============================================================================================
3.9  THE ANTENNA IN THE ORBIT (rev 8): a dipole that rolls with the airframe
============================================================================================
  The budget's 2 dBi is the dipole's broadside value in level flight. In the orbit the
     antenna tilts with the bank and a user at the edge of the disk (depression 2.1 deg at
     87 km) sees it off-axis once a lap; an ASSUMED 3 dB airframe shadow over 60 deg of
     azimuth under the high wing is added. The link is continuous, so the mesh is sized on
     the worst point of the lap, not the mean.
    bank deg  worst loss dB  ground radius km  spacing km  aircraft/100 km
           0            0.0              87.3        43.7               16
          20            4.0              54.8        43.7               16
          30            5.2              47.8        41.4               16
          45            8.1              34.4        29.8               20
  At the station's 20 deg the worst-point loss is 4.0 dB and the ground radius 54.8 km
     against 87.3 km: 16 aircraft per 100 km (16 on the omni). At the 45 deg a ground-fixed
     orbit needs in wind (`wind`), 8.1 dB and 34.4 km: 20 aircraft. The air-to-air hop is
     taken as unchanged (both ends roll, and it binds the spacing on the baseline radio
     anyway). R-RELAY-11 replaces the pattern and the shadow with a range-flight cut.

============================================================================================
3.10 THE STAND-OFF BEHIND THE LINE (rev 8, the sensitivity R-RELAY-8 asks for)
============================================================================================
  baseline radio, base rate: ground radius 87.3 km, n-1 depth 75.6 km (3.7)
    stand-off km  reach beyond line km  chord on line km   n-1 reach beyond km  holds
               0                  87.3             174.7                  75.6  yes
              10                  77.3             173.5                  65.6  yes
              20                  67.3             170.1                  55.6  yes
              30                  57.3             164.1                  45.6  yes
              40                  47.3             155.3                  35.6  yes
              60                  27.3             127.0                  15.6  yes
  The reach a lost node's gap keeps beyond the line is zero at a stand-off of 75.6 km and
     the all-up reach at 87.3 km. The stand-off is the operator's (R-RELAY-8); every
     kilometre of it is a kilometre less of the forward reach that is the mast's reason to
     exist, and the spacing along the line does not change with it.

============================================================================================
3.3  IDENTIFICATION ANTENNAS AGAINST THE PAYLOAD'S EMITTERS
============================================================================================
  pd books the set in the avionics row at x 0.89 m; 297 g of it sits at the boom roots (x
     2.15 m), +0.82% MAC aft of where pd puts it, inside the 2% design margin on the aft
     gate.
  The two sub-GHz boxes sit 1.68 m apart (opposite boom roots): one casualty takes one band.
     Closest emitters (rule 0.5 m, ASSUMED):
  ID 2.4 GHz C3 pair, avionics tray            -> Starlink Mini (Ku), dorsal    0.52 m 
  ID 433 MHz (beacon + receive), left boom roo -> dorsal dome mast              0.84 m 
  ID 868/915 MHz (beacon + receive), right boo -> dorsal dome mast              0.84 m 
  ID 433 MHz (beacon + receive), left boom roo -> mast gimbal pod, left         0.93 m 
  ID 868/915 MHz (beacon + receive), right boo -> mast gimbal pod, right        0.93 m 
  ID 2.4 GHz C3 pair, avionics tray            -> dorsal dome mast              1.20 m 

============================================================================================
REQUIREMENTS
============================================================================================
  R-RELAY-1 [operator] The mesh is the primary role and runs the whole sortie: state the
     station time the mesh must hold and whether mapping runs throughout (mesh-only holds
     longer on the same pack, 3.7a). Longer holds re-size the aircraft at the published kg
     per hour; no separate reserve is carried.
  R-RELAY-2 [radio choice] Choose the radio tier per airframe (sys.RADIO_TIERS: A pMDDL
     class, B/B8 SC4400 class, B+ SL5200 class; the interface is common, so it is a part
     swap). Every budget here is printed per tier; when a tier is picked, re-converge pd and
     mass on it. Qualify a non-Chinese radio for every airframe as the second source.
  R-RELAY-11 [range flight] Cut the aircraft antenna's pattern on the airframe (turret
     fitted, wings on) in elevation and azimuth at the mesh band, and fly a banked orbit
     over a ground mast at the disk's edge: worst-point loss at 20 deg bank within 1 dB of
     3.9's 4.0 dB, and at 45 deg within 1 dB of 8.1 dB; otherwise the mesh is re-spaced on
     the measured loss.
  R-RELAY-9 [bench test] Measure the radio's real range and throughput by waveform on the
     airframe: the Silvus MCS table is not public (derived points here) and Tier A's
     brochure prints two modulations. Ground-to-air, 3,200 m AGL, 2 dBi and the pod
     antennas, at 10 dB margin.
  R-RELAY-10 [security] Run the mesh radio as an untrusted pipe unless it is a Western part
     under a licence: end-to-end encryption and authentication on the Jetson with
     Ukrainian-held keys, no vendor cloud or OTA, firmware hash-checked before flight, the
     radio on its own segment behind the Jetson, no key material over it (docs: Fischer26E -
     Radio Security.md).
  R-RELAY-3 [flight test] Starlink Mini on the airframe in a 20 deg orbit at 20 m/s: measure
     link availability, the array's tracking of body rates, and re-acquisition time after a
     commanded 5 s blockage. Confirm in-motion use is permitted on the service plan.
  R-RELAY-4 [coupling test] Measure isolation between the ID antennas and the mast-pod,
     Starlink and dome antennas with all emitting; accept at the receivers' desense limit.
  R-RELAY-6 [power design] Rate the 12 V converter for the burst case printed in 3.2, not
     the steady station load.
  R-RELAY-7 [operator] Set the mesh's traffic to Delta per node (mapping on or off, client
     streams) and measure the Mini's sustained uplink in flight (with R-SYS-8): when
     mapping, a node passes little more than telemetry for its clients.
  R-RELAY-8 [operator] Set the forward reach a lost node's gap must keep
     (MESH_DEPTH_FRAC_N1) and the stand-off behind the line; with R-RELAY-2 they fix the
     spacing and the fleet.
  R-RELAY-5 [IFF owner] Fix the fleet channel-set count (ID_SETS): the courier's receive
     bank scales with it (sys: 20 modules for 10 sets).

  selfcheck: 33 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * BURST_S 2 s
      burst length; AP.1 defines none. The radio's burst output is its rated output, already booked continuously (rev 6)
  * RAIL_DERATE 1.25
      converter continuous rating over its peak load
  * antennas 2 dBi omni at both ends in every tier
      isolates the radio; a 0.30 m mast could give the aircraft end about 5 dBi at 2.4 GHz (+3 dB, 1.41x); 8 dBi does not fit the pod or the mast
  * radio DC draw booked continuous at the datasheet's upper figure
      conservative; Tier A's 8 W is ASSUMED from measured and claimed analogues (Microhard prints none)
  * Silvus MCS points DERIVED from the 5 MHz sensitivity and the 100 Mbit/s maximum
      R-RELAY-9 replaces them with the radio's table
  * Tier overlay is relative to the converged baseline tier
      the aircraft is re-converged on the baseline tier (pd.RADIO_TIER) only; another tier is an overlay until the loop is re-run, when R-RELAY-2 is decided
  * MESH_DEPTH_FRAC_N1 0.5
      forward reach kept across a lost node's gap; R-RELAY-8
  * flat terrain, line of sight in 3.7
      terrain shadows per 3.6's ridge case cut the ground radius
  * ANT_SEP_MIN_M 0.5 m
      isolation rule pending the coupling test R-RELAY-4
  * BOX_AREA_M2 0.02
      ID box wetted area for the heat estimate
  * H_USER_M 2 m
      the ground user's antenna in 3.7a
  * ANT_SHADOW_DB 3 dB over 60 deg, half-wave dipole pattern, ORBIT_BANK_HOLD_DEG 45
      the antenna in the orbit (3.9); R-RELAY-11 measures it
  * air-to-air hop on the air-ground budget
      omni both ends, 10 dB margin kept though air-to-air has no ground multipath
  * sky fraction as availability
      a uniform constellation; Starlink's real geometry at 60-70 N favours the polar shells overhead

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
