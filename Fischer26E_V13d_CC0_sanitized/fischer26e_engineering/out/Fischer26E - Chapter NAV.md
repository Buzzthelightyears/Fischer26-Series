<a id="fischer26e-nav"></a>
<!-- page: /chapters/fischer26e-nav.html | slug: fischer26e-nav -->

```yaml
id: "F.E-NAV"
title: Fischer 26E — Navigation and control under denial: GNSS-denied chains, no-RTL policy, rally recovery
cluster: FISCHER26
source: /chapters/fischer26e-nav.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-FCS", "F.E-ISR", "F.E-RELAY", "F.E-OPS", "F.E-REC"]
related: ["F.E-ARDU", "F.E-SYS", "F.E-WIND"]
influences: ["F.E-ARDU", "F.E-OPS", "F.E-FTP"]
status: reference
trl: 2
```

## Fischer 26E — Navigation and control under denial

*Source page:* `/chapters/fischer26e-nav.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-NAV
*Summary:* Denial as the design case (revision 8, operator direction 2026-11-01): no satellite navigation from the rail to the canopy, both links jammed in episodes. Unaided dead reckoning integrated over the sortie, the three denied-mode chains (visual-inertial odometry anchored at the launch site, image-referenced fixes with the turret, GNSS under jamming with a CRPA) as error models with every input labelled, the mapping geolocation and the mesh spacing re-budgeted on each, and the link-denied policy: no return to home, the mission continues, every sortie ends at a pre-planned rally point. Computed by `fischer26e_nav.py`; this page is generated from it.

> **KEY TAKEAWAY:** `fcs` treats a GNSS loss as a 20-minute contingency that ends in a return home; where the aircraft is going, GNSS is absent for the whole 2.52 h sortie and a return home gives the launch team away. On dead reckoning alone the aircraft is 9.2 km out (1σ) at the end of the station and 15.4 km at the canopy: the mapping product has no coordinates (CEP50 10.8 km against 4.4 m with GNSS), the mesh needs 20 aircraft per 100 km instead of 16, and the recovery zone is a 31.7 km circle. An image-referenced fix every 10 s with the turret holds 6 m (CEP50 8.5 m, fleet 16, zone 0.86 km); VIO anchored at the launch site holds 364 m on station because the climb and transit have no loop to close (CEP50 428 m). A bare GNSS antenna loses L1 to a 10 W jammer anywhere inside 40 km; a 4-element CRPA shortens that to 1.3 km against one jammer and does nothing against the fourth, so GNSS is a bonus the EKF takes when present (EK3 source set 1) and the aircraft is sized on the image chain (source set 2). The policy: link-loss actions are *Continue*, every RTL resolves to the sortie's rally point, the recovery is time-and-energy triggered with a hard ceiling 2.97 h after launch. The station-to-rally leg costs nothing for the first 25 km into 10 m/s (the booked glide-down covers it) and 174 Wh at the 30 km design leg, +2.4 min of station against `ardu`'s 600 s RTL allowance. Every chain input is ASSUMED and ends in a requirement (R-NAV-1 to -9); nothing here has been flown.

### The chains, side by side (baseline radio B8, MWIR 300 mm at nadir and 45°)

| chain | nav 1σ m | CEP50 nadir m | CEP50 45° m | mesh spacing km | aircraft / 100 km | recovery zone km |
|---|---:|---:|---:|---:|---:|---:|
| GNSS L1+SBAS (isr's baseline) | 1.5 | 4.4 | 13.3 | 43.7 | 16 | 0.85 |
| unaided DR, 20 min | 2,043.8 | 2,406.4 | 2,406.5 | 40.8 | 16 | 4.94 |
| unaided DR, 1.5 h station | 9,197.3 | 10,828.9 | 10,828.9 | 30.7 | 20 | 19.24 |
| VIO, orbit loop closed each lap | 363.8 | 428.3 | 428.5 | 43.2 | 16 | 1.58 |
| image-referenced fix every 10 s | 6.3 | 8.5 | 15.2 | 43.7 | 16 | 0.86 |

### GNSS under jamming: stand-off at which L1 is denied (J/S 40 dB, CRPA null 30 dB, both ASSUMED)

| jammer ERP W | bare antenna km | with CRPA km |
|---:|---:|---:|
| 1 | 12.7 | 0.4 |
| 10 | 40.3 | 1.3 |
| 100 | 127.4 | 4.0 |
| 1000 | 402.9 | 12.7 |

### The station-to-rally leg (ops.V_BR 21.50 m/s TAS; glide credit 43.5 km calm, 25.1 km into 10 m/s)

| station→rally km | Wh at 0 m/s | Wh at 5 m/s | Wh at 10 m/s | min of station vs ardu's 600 s RTL |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | +10.0 |
| 10 | 0 | 0 | 0 | +10.0 |
| 20 | 0 | 0 | 0 | +10.0 |
| 30 | 0 | 0 | 174 | +2.4 |
| 40 | 0 | 140 | 525 | -13.0 |
| 60 | 309 | 629 | 1227 | -43.8 |

### The ArduPilot mapping `ardu` writes for the policy

| parameter | value | source |
|---|---:|---|
| `FS_GCS_ENABL` | 1 | nav R-NAV-5: the FC declares the link loss (logging, Lua); the action is Continue |
| `FS_SHORT_ACTN` | 0 | nav: continue the mission through a link outage (no RTL: operator 2026-11-01) |
| `FS_LONG_ACTN` | 0 | nav: continue the mission through a link outage (no RTL: operator 2026-11-01) |
| `FS_LONG_TIMEOUT` | 1200 | nav T_LINK_OUTAGE_DESIGN_S: 20 min before a long failsafe is even declared |
| `RALLY_TOTAL` | 1 | nav: one rally point per sortie; any RTL (battery low) goes there, never home |
| `RALLY_LIMIT_KM` | 0 | nav: the rally point is used whatever its distance (0 = no limit) |
| `RTL_AUTOLAND` | 0 | nav: no autoland; the canopy is the landing (rec) |
| `EK3_SRC1_POSXY` | 6 | source set 1 (DEFAULT, rev 10): the Jetson's image-referenced / VIO solution (nav section 3) |
| `EK3_SRC1_VELXY` | 6 | source set 1: external navigation velocity |
| `EK3_SRC1_POSZ` | 1 | baro-DEM altitude in both sets (fcs section 8) |
| `EK3_SRC1_YAW` | 6 | the Jetson's heading from the image match (replaces the magnetometer's 2 deg) |
| `EK3_SRC2_POSXY` | 3 | source set 2: GNSS (CRPA, R-NAV-6), selected by the Jetson only when validated against the image chain (aj R-AJ-8) |
| `EK3_SRC2_VELXY` | 3 | source set 2: GNSS |
| `EK3_SRC2_POSZ` | 1 | baro-DEM altitude |
| `EK3_SRC2_YAW` | 1 | compass as the fallback heading (fcs SIGMA_HDG_MAG_DEG, ATP-49 swing) |
| `EK3_SRC3_POSXY` | 0 | source set 3: dead reckoning (no position source): airspeed, wind estimate and compass only |
| `EK3_SRC3_VELXY` | 0 | source set 3: none |
| `EK3_SRC3_POSZ` | 1 | baro-DEM altitude |
| `EK3_SRC3_YAW` | 1 | compass |

### Listing
```
FISCHER 26E — LAYER 3 `nav`: NAVIGATION AND CONTROL UNDER DENIAL (revision 8)

============================================================================================
0. SUMMARY — denial as the design case
============================================================================================
  The aircraft flies a 2.52 h sortie with 1.5 h on station in a 113 m orbit (20 deg bank,
  35 s a lap, 153 laps). Unaided dead reckoning at fcs's 1.70 m/s is 2,044 m after the 20
  min design outage, 9.2 km after the station and 15.4 km at the canopy (1-sigma): on it
  the mapping CEP50 at nadir is 10.8 km against 4.4 m with GNSS, and the mesh has 20
  aircraft per 100 km. An image-referenced fix every 10 s holds 6 m (mapping CEP50 8.5 m,
  fleet 16); VIO closed every lap holds 364 m (CEP50 428 m, fleet 16). A 4-element CRPA
  keeps L1 unless a 100 W jammer is inside 4.0 km (bare antenna 127 km). No RTL: the
  station-to-rally leg of 30 km into 10 m/s costs 174 Wh against ardu's 228 Wh RTL
  allowance (+2.4 min of station). The recovery zone is 0.9 km on the image-referenced
  chain and 31.7 km on dead reckoning alone.

============================================================================================
1. THE DENIAL BASELINE (R-NAV-1, R-NAV-2)
============================================================================================
  sortie 2.52 h = climb 30.2 min + station 90 min + glide 30.8 min (pd.MISSION)
  GNSS: absent rail to canopy (design case).  Links: both jammed together in episodes of 20 min (ASSUMED, R-NAV-2).
  station orbit: V 20.05 m/s TAS, bank 20 deg (sys) -> R 113 m, lap 35 s, 153 laps, 108 km flown on station

============================================================================================
2. UNAIDED DEAD RECKONING (fcs section 8, integrated to the sortie's end)
============================================================================================
  velocity error 1-sigma 1.70 m/s: wind 1.50, TAS 0.40, heading 0.70 m/s (fcs, ASSUMED there)
                   after   1-sigma m  2-sigma km
                   5 min         511         1.0
                  15 min       1,533         3.1
                  30 min       3,066         6.1
                  90 min       9,197        18.4
                 151 min      15,434        30.9
  Against the orbit radius of 113 m and the node's ground radius of 87 km, the station-end
  error of 9.2 km (1-sigma) means the node no longer knows which users it is over; the
  mapping product cannot be georeferenced (section 4). Dead reckoning is the floor under
  the chains of section 3, not a chain.

============================================================================================
3a. VISUAL-INERTIAL ODOMETRY WITH LOOP CLOSURE ON THE ORBIT
============================================================================================
  drift 1.0% of distance flown (ASSUMED), closure leaves 30% of a lap's drift (ASSUMED)
  one lap 708 m: open-loop drift 7 m at the lap's end, 2 m just after closure -> steady state on station 364 m (1-sigma, worst point)
  the climb (30 min, 36.4 km) with no closure: 364 m (an upper bound: the climb is a loiter over the field, which closes)
  VIO needs texture and light: a nadir EO camera by day, the MWIR channel by night. Over
  snow and over featureless sand the feature density falls and the drift fraction rises;
  R-NAV-4 measures it in both.

============================================================================================
3b. IMAGE-REFERENCED FIXES WITH THE TURRET (terrain / orthoimage matching)
============================================================================================
  one fix, 1-sigma per axis 4.2 m: reference 2.3 (CE90 5 m, ASSUMED), matching 0.56 (1 px of 0.56 m, isr GSD_MWIR_85), attitude 3.4 (isr class figures), AGL 0.0 m
  between fixes the DR runs at 0.95 m/s (wind re-estimated to 0.50 m/s, ASSUMED)
     fix every s    mean 1-sigma m
               1               4.2
              10               6.3   <- design (TRN_DESIGN_DT_S)
              60              28.8
             300             142.4
  The chain is bounded, not drifting: its error is the fix's own. It needs a clear line to
  the ground (the requirement is clear air already, A-24), a reference that matches the
  sensor's spectrum at night (an EO basemap matched by MWIR is a cross-spectral problem,
  R-NAV-4), and a Jetson budget for one match every 10 s.

============================================================================================
3c. GNSS UNDER JAMMING — J/S AT THE AIRCRAFT, BARE ANTENNA AND CRPA
============================================================================================
  L1 1575.42 MHz, S_min -158.5 dBW (ICD-GPS-200), tracking holds to J/S 40 dB (ASSUMED), CRPA null 30 dB on 3 jammers at most (ASSUMED)
  every ground jammer within 239 km is in line of sight of the station (sys radio horizon)
  J/S dB at the antenna         5 km        10 km        30 km       100 km
         1 W ERP               48.1         42.1         32.6         22.1
        10 W ERP               58.1         52.1         42.6         32.1
       100 W ERP               68.1         62.1         52.6         42.1
      1000 W ERP               78.1         72.1         62.6         52.1
    jammer ERP W    stand-off to deny, bare km    with CRPA km
               1                          12.7             0.4
              10                          40.3             1.3
             100                         127.4             4.0
            1000                         402.9            12.7
  A bare antenna loses L1 to a 10 W jammer anywhere inside its horizon. The CRPA buys a
  factor of 32 in range against one jammer and nothing against the fourth; at the front the
  expectation is several. GNSS is therefore a bonus the EKF takes when it is there (source
  set 1) and the aircraft is sized on the chains of 3a/3b (source set 2). Spoofing is not a
  power question: an authenticated signal (Galileo OSNMA) or a consistency check against
  the image chain is the defence, R-NAV-6.

============================================================================================
3d. THE HEADING REFERENCE
============================================================================================
  magnetometer 2.0 deg (fcs, ASSUMED; mfg ATP-49 swings it at cruise current): 35 m of cross-track per km on heading alone
  The image chain yields heading from the match (EK3_SRC2_YAW external); VIO yields it from
  the inertial integration. Both remove the magnetometer from the loop on station; the
  magnetometer remains the reference in the climb and the fallback.

============================================================================================
4. GEOLOCATION RE-BUDGETED (isr.geo_budget with the chain's error in the GNSS term, baro-DEM AGL)
============================================================================================
  MWIR 300 mm GSD 0.160 m; CEP numeric on the bivariate normal (isr.cep_numeric)
  chain                                    nav 1-sigma m  look     sx m     sy m   CEP50 m   CEP90 m
  GNSS L1+SBAS (isr's baseline)                      1.5     0      3.8      3.8       4.4       8.1
  GNSS L1+SBAS (isr's baseline)                      1.5    45     14.0      8.7      13.3      25.3
  unaided DR, 20 min                             2,043.8     0  2,043.8  2,043.8   2,406.4   4,385.9
  unaided DR, 20 min                             2,043.8    45  2,043.9  2,043.9   2,406.5   4,386.0
  unaided DR, 1.5 h station                      9,197.3     0  9,197.3  9,197.3  10,828.9  19,736.6
  unaided DR, 1.5 h station                      9,197.3    45  9,197.3  9,197.3  10,828.9  19,736.6
  VIO, orbit loop closed each lap                  363.8     0    363.8    363.8     428.3     780.6
  VIO, orbit loop closed each lap                  363.8    45    364.0    363.9     428.5     781.0
  image-referenced fix every 10 s                    6.3     0      7.2      7.2       8.5      15.5
  image-referenced fix every 10 s                    6.3    45     15.3     10.7      15.2      28.5
  The mapping product is georeferenced by the aircraft's own position: on dead reckoning it
  is a picture with no coordinates. The image-referenced chain restores a CEP of the order
  of the reference's own accuracy; VIO restores a product usable for the relay geometry and
  for cueing, not for targeting.

============================================================================================
5. THE MESH WITH A NAVIGATION ERROR (relay's spacing rule on a shortened ground radius)
============================================================================================
  baseline radio B8: ground radius 87.3 km, air-to-air 87.3 km at the base rate (relay); 2-sigma error subtracted (K_SIGMA_MESH 2)
  chain                                     2-sigma km  r_eff km  spacing km  nodes  aircraft  binds
  GNSS L1+SBAS (isr's baseline)                    0.0      87.3        43.7      4        16  air-to-air
  unaided DR, 20 min                               4.1      83.3        40.8      4        16  air-to-air
  unaided DR, 1.5 h station                       18.4      69.0        30.7      5        20  air-to-air
  VIO, orbit loop closed each lap                  0.7      86.6        43.2      4        16  air-to-air
  image-referenced fix every 10 s                  0.0      87.3        43.7      4        16  air-to-air
  Two constraints: the node must still promise the forward reach across a lost node's gap
  from where it actually is (ground reach), and a lost node's two neighbours, each in
  error, must still hear each other across two spacings (air-to-air). The spacing is the
  smaller; the column says which.
  On the baseline radio a 100 km front held 24 h takes 16 aircraft with GNSS and 16 on the
  image-referenced chain: that chain costs nothing the mesh can see. VIO costs +0 aircraft.
  Dead reckoning at the station's end takes 20 aircraft: the relay role is sized by the
  chain fitted (R-NAV-9).

============================================================================================
6. THE LINK-DENIED POLICY — NO RTL (operator decision 2026-11-01)
============================================================================================
  A return to the launch site under a link failsafe tells an observer where the launch team
  is. The aircraft continues its planned mission through any outage (the energy is the
  planned mission's, unchanged) and ends every sortie at a pre-planned rally point at a
  stand-off from the launch site. An energy-low event also resolves to the rally point.
  Nothing the aircraft does on its own leads it home.
  the leg that costs is STATION to rally (the rally point's 10 km from the launch site is what the policy protects, R-NAV-7); the station's own stand-off behind the line is R-RELAY-8's
  transit at ops.V_BR 21.50 m/s TAS, 1454 W at the pack; the booked glide-down (30.8 min at 23.6 m/s TAS mean) covers 43.5 km in calm air and 25.1 km into 10 m/s before a watt is spent
  ardu's RTL allowance: 600 s at 1368 W = 228 Wh (ASSUMED there)
    station-rally km     Wh at W 0 m/s     Wh at W 5 m/s    Wh at W 10 m/s   min of station vs RTL
                   0                 0                 0                 0                    10.0
                  10                 0                 0                 0                    10.0
                  20                 0                 0                 0                    10.0
                  30                 0                 0               174                     2.4
                  40                 0               140               525                   -13.0
                  60               309               629              1227                   -43.8
  At the design leg of 30 km into 10 m/s the rally leg costs 174 Wh (7.2 min), +2.4 min of
  station against ardu's 600 s allowance: the first 25 km are paid for by the glide-down
  the books already carry. ardu's BATT_LOW_MAH takes E_RALLY_WH in place of its 600 s.

  the recovery zone: rec's footprint at 10 m/s surface wind 0.85 km (release 290 m AGL) plus the 2-sigma navigation error at release
  chain                                    nav 1-sigma m  zone radius km
  GNSS L1+SBAS (isr's baseline)                      1.5            0.85
  unaided DR, 20 min                             2,043.8            4.94
  unaided DR, 1.5 h station                      9,197.3           19.24
  VIO, orbit loop closed each lap                  363.8            1.58
  image-referenced fix every 10 s                    6.3            0.86
  The deployment is time-and-energy triggered at the rally loiter and needs neither a link
  nor a fix; a hard ceiling of 2.97 h after launch (sortie + rally transit + the design
  outage) releases the canopy where the aircraft believes it is (R-NAV-5). On dead
  reckoning alone that is a 31.7 km zone: the chain is what makes the rally point a point.

============================================================================================
7. THE STARLINK MINI UNDER DENIAL (R-NAV-8)
============================================================================================
  The terminal carries its own GNSS receiver and the provider geofences the service by
  policy; what the terminal does without a fix is not published. Neither is computed here.
  If the Mini is down, the backhaul is the mesh chain to the rearmost node (relay.CHAIN on
  the baseline radio): per node 78 kbit/s at the 115 kbit/s rate, 208 kbit/s at 1 Mbit/s,
  455 kbit/s at 4 Mbit/s, against 11.2 Mbit/s for mapping. The mesh survives; the mapping
  backhaul does not.

============================================================================================
8. THE ARDUPILOT MAPPING (rows ardu writes; enumerations per the ArduPlane 4.7 parameter list)
============================================================================================
  FS_GCS_ENABL               1   nav R-NAV-5: the FC declares the link loss (logging, Lua); the action is Continue
  FS_SHORT_ACTN              0   nav: continue the mission through a link outage (no RTL: operator 2026-11-01)
  FS_LONG_ACTN               0   nav: continue the mission through a link outage (no RTL: operator 2026-11-01)
  FS_LONG_TIMEOUT         1200   nav T_LINK_OUTAGE_DESIGN_S: 20 min before a long failsafe is even declared
  RALLY_TOTAL                1   nav: one rally point per sortie; any RTL (battery low) goes there, never home
  RALLY_LIMIT_KM             0   nav: the rally point is used whatever its distance (0 = no limit)
  RTL_AUTOLAND               0   nav: no autoland; the canopy is the landing (rec)
  EK3_SRC1_POSXY             6   source set 1 (DEFAULT, rev 10): the Jetson's image-referenced / VIO solution (nav section 3)
  EK3_SRC1_VELXY             6   source set 1: external navigation velocity
  EK3_SRC1_POSZ              1   baro-DEM altitude in both sets (fcs section 8)
  EK3_SRC1_YAW               6   the Jetson's heading from the image match (replaces the magnetometer's 2 deg)
  EK3_SRC2_POSXY             3   source set 2: GNSS (CRPA, R-NAV-6), selected by the Jetson only when validated against the image chain (aj R-AJ-8)
  EK3_SRC2_VELXY             3   source set 2: GNSS
  EK3_SRC2_POSZ              1   baro-DEM altitude
  EK3_SRC2_YAW               1   compass as the fallback heading (fcs SIGMA_HDG_MAG_DEG, ATP-49 swing)
  EK3_SRC3_POSXY             0   source set 3: dead reckoning (no position source): airspeed, wind estimate and compass only
  EK3_SRC3_VELXY             0   source set 3: none
  EK3_SRC3_POSZ              1   baro-DEM altitude
  EK3_SRC3_YAW               1   compass
  The recovery Lua script releases at the rally loiter, not over home; it compares the
  aircraft's position with the rally point's and, failing that, fires on T_DEPLOY_CEILING.
  The icing script is unchanged. Revision 10: source set 1 is the image chain and GNSS is
  set 2, selected by the Jetson only when its fix agrees with the image chain (aj R-AJ-8);
  set 3 is dead reckoning for a Jetson failure with no GNSS.

============================================================================================
REQUIREMENTS
============================================================================================
  R-NAV-1 [operator/nav] GNSS denial is the design case: the aircraft shall complete the
  planned sortie (2.52 h) and recover inside the rally zone with no satellite fix from the
  rail to the canopy. Acceptance: one full sortie flown with the GNSS antenna disconnected,
  release inside the zone of section 6 for the chain fitted.
  R-NAV-2 [operator] State the link-outage duration the policy must ride through (design
  value 20 min, ASSUMED) and whether the mission continues or holds position during it;
  both links are assumed jammed together.
  R-NAV-3 [nav/fcs] Unaided dead reckoning is a 2,044 m 1-sigma error after the design
  outage and 9.2 km after the station: it is the fallback below every chain, never the
  chain. Acceptance: the drift measured in R-FCS-5 is at or below fcs's rate.
  R-NAV-4 [nav/isr/programme] Image-referenced navigation with the turret: measure the
  match success rate and residual (budgeted 1 px of 0.56 m) at night in MWIR against an EO
  reference, over snow (Nordic winter) and over featureless terrain (Sahel); a fix every 10
  s with >= 90% success over the theatre's worst 10 km square. Below that rate the chain is
  VIO (section 3a) at its 364 m, not the 6 m budgeted here.
  R-NAV-5 [nav/ardu/fcs] No autonomous action leads the aircraft to the launch site:
  link-loss actions are Continue, every RTL resolves to the sortie's rally point, the
  recovery sequence is time-and-energy triggered and needs neither a link nor a fix.
  Acceptance: HIL with both links and the GNSS cut at the station, the aircraft completes
  the mission and releases at the rally loiter; the hard ceiling T_DEPLOY_CEILING 2.97 h
  after launch releases the canopy where the aircraft believes it is.
  R-NAV-6 [nav/sys] GNSS antenna: a 4-element CRPA with >= 30 dB null depth, so that a 100
  W jammer must be inside 4.0 km (bare antenna: 127 km) to deny L1; Galileo OSNMA or an
  equivalent authenticated signal where available against spoofing. Acceptance: tracking
  held on a bench against a calibrated jammer at the table's J/S.
  R-NAV-7 [operator/ops] Each sortie names its rally point at a stand-off from the launch
  site (design value 10 km) and a cleared recovery zone of radius 0.9 km (image-referenced
  chain), 1.6 km (VIO) or 31.7 km (dead reckoning only) at the 10 m/s surface-wind limit.
  R-NAV-8 [sys/programme] Starlink Mini without a GNSS fix: measure whether the terminal
  acquires and holds service with its own GNSS jammed (bench, then one flight at the
  station); and confirm the provider's geofence and in-motion policy for the theatre before
  fielding. If either fails the backhaul is the mesh chain: 455 kbit/s per node against the
  11.2 Mbit/s mapping needs (R-RELAY-7).
  R-NAV-9 [relay/operator] The mesh is spaced on the chain fitted: on the baseline radio a
  100 km front takes 16 aircraft with GNSS, 16 on the image-referenced chain, 16 on VIO and
  20 on dead reckoning (section 5). The operator states the chain per theatre.

  selfcheck: 38 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * T_LINK_OUTAGE_DESIGN_S 20 min
      the link outage the policy rides through; R-NAV-2
  * VIO_DRIFT_FRAC 1% of distance, VIO_CLOSURE_FRAC 30%
      monocular-inertial odometry class figures; R-NAV-4
  * REF_CE90_M 5 m, MATCH_RESIDUAL_PX 1 px
      commercial basemap accuracy and the registration residual; R-NAV-4
  * TRN_DESIGN_DT_S 10 s, SIGMA_WIND_REFIX = fcs's wind change / 3
      fix interval and the re-estimated wind between fixes
  * JS_TRACK_DB 40 dB, CRPA_NULL_DB 30 dB, G_RX_L1_DBI 0 dBi
      receiver tracking threshold, null depth, antenna gain toward the jammer; R-NAV-6
  * K_SIGMA_MESH 2
      the mesh and the zone are sized on the 2-sigma error
  * RALLY_STANDOFF_M 10 km, RALLY_RANGE_DESIGN_M 30 km
      rally point to launch site; station to rally point; R-NAV-7
  * rally transit at ops.V_BR, no return leg
      the aircraft recovers at the rally point; the glide-down's ground distance is credited
  * DR grows linearly in time
      a wind step; a random walk would grow as t^1.5 for the heading part (fcs section 8)
  * jammer in free space, line of sight
      at the station every ground jammer inside the radio horizon is in view

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
