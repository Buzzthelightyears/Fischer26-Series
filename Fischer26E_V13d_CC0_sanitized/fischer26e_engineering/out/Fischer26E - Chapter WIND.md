<a id="fischer26e-wind"></a>
<!-- page: /chapters/fischer26e-wind.html | slug: fischer26e-wind -->

```yaml
id: "F.E-WIND"
title: Fischer 26E — Wind aloft: station holding, availability and the fleet
cluster: FISCHER26
source: /chapters/fischer26e-wind.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-OPS", "F.E-REC", "F.E-SYS"]
related: ["F.E-NAV", "F.E-FTP"]
influences: ["F.E-OPS", "F.E-FTP"]
status: reference
trl: 2
```

## Fischer 26E — Wind aloft

*Source page:* `/chapters/fischer26e-wind.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-WIND
*Summary:* In what wind the flying mast stands. The kinematics of a ground-fixed orbit at constant TAS in wind, the bank the downwind side needs, the wind the aircraft is credited with holding at each cleared speed, what flying faster costs in station time on layer 1's polar, a monthly wind climatology at station height for the two theatres (PLACEHOLDER parameters, to be replaced from ERA5 by `research/era5_wind_650hPa.py`, R-WIND-2), the availability and expected station time that follow, and `ops`'s 24 h rotation re-sized on them. Computed by `fischer26e_wind.py`; this page is generated from it.

> **KEY TAKEAWAY:** Nothing in the package said what wind the station could be held in; `ops` tables the transit to 10 m/s and books the station in calm air. At cruise (20.05 m/s TAS) the aircraft is credited with holding a ground-fixed orbit in **15.0 m/s** (WIND_HOLD_FRAC 0.75, ASSUMED, R-WIND-3), opening the orbit from 113 to 126 m to keep the downwind bank at 45°; at V_Cmax (26.1 m/s TAS) it holds **19.6 m/s** for **1.13 h** of station instead of 1.59 h, and above that there is no station. The orbit's own 20° bank costs 5.3 min that layer 1 books as level flight (upstream finding, inside the 5% margin). On the **placeholder** climatology the station holds at cruise 83% of the year over eastern Ukraine (71% in Jan) and 91% over the Sahel, cannot be held 6% and 2% of the time, and the expected station when held is 1.48 h, which leaves `ops`'s rotation at 4 aircraft per station (5 if every sortie had to fly at V_Cmax). None of the climatology-dependent figures is a result until R-WIND-2 replaces the table; the physics of sections 1-2 stands on its own.

### Holding the orbit (ground-fixed circle; downwind bank held at 45°)

| TAS m/s | wind held m/s | orbit m | mean pack W | station h |
|---:|---:|---:|---:|---:|
| 20.05 | 15.0 | 126 | 1446 | 1.51 |
| 22.00 | 16.5 | 151 | 1560 | 1.40 |
| 24.00 | 18.0 | 180 | 1721 | 1.27 |
| 26.07 | 19.6 | 212 | 1932 | 1.13 |

### Availability by month — PLACEHOLDER climatology (Weibull k = 2; R-WIND-2)

| month | Ukraine mean m/s | hold at cruise | no station | E[t_st \| held] h | Sahel mean m/s | hold at cruise | no station | E[t_st \| held] h |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Jan | 12.0 | 71% | 12% | 1.47 | 7.0 | 97% | 0% | 1.50 |
| Feb | 12.0 | 71% | 12% | 1.47 | 7.0 | 97% | 0% | 1.50 |
| Mar | 11.0 | 77% | 8% | 1.47 | 7.0 | 97% | 0% | 1.50 |
| Apr | 10.0 | 83% | 5% | 1.48 | 7.0 | 97% | 0% | 1.50 |
| May | 9.0 | 89% | 2% | 1.49 | 8.0 | 94% | 1% | 1.49 |
| Jun | 8.0 | 94% | 1% | 1.49 | 10.0 | 83% | 5% | 1.48 |
| Jul | 7.5 | 96% | 0% | 1.49 | 11.0 | 77% | 8% | 1.47 |
| Aug | 7.5 | 96% | 0% | 1.49 | 11.0 | 77% | 8% | 1.47 |
| Sep | 9.0 | 89% | 2% | 1.49 | 10.0 | 83% | 5% | 1.48 |
| Oct | 10.0 | 83% | 5% | 1.48 | 8.0 | 94% | 1% | 1.49 |
| Nov | 11.0 | 77% | 8% | 1.47 | 7.0 | 97% | 0% | 1.50 |
| Dec | 12.0 | 71% | 12% | 1.47 | 7.0 | 97% | 0% | 1.50 |
| **year** | | 83% | 6% | 1.48 | | 91% | 2% | 1.49 |

### Listing
```
FISCHER 26E — LAYER 3 `wind`: WIND ALOFT, STATION HOLDING, AVAILABILITY, FLEET (revision 8)

============================================================================================
0. SUMMARY — what wind the mast stands in
============================================================================================
  At cruise (20.05 m/s TAS) the aircraft is credited with holding a ground-fixed orbit in
  15.0 m/s of wind at station height (WIND_HOLD_FRAC 0.75, ASSUMED); the downwind side then
  needs 48 deg of bank on the 113 m orbit, so the orbit opens to 126 m to stay inside 45
  deg. Flying faster holds more wind and costs station: 19.6 m/s at V_Cmax (26.1 m/s TAS)
  for 1.13 h instead of 1.59 h (the 20 deg orbit itself costs 5.3 min against layer 1's
  level-flight books). Above 19.6 m/s there is no station. On the PLACEHOLDER climatology
  the station is held at cruise 83% of the year over eastern Ukraine (71% in Jan) and 91%
  over the Sahel; it cannot be held at all 6% and 2% of the time. The expected station time
  when held is 1.48 h (Ukraine) against the calm-air 1.59 h, which takes the 24 h rotation
  from 4 to 4 aircraft per station (4 in the worst month). None of the section 3-5 figures
  is a result until R-WIND-2 replaces the placeholder table.

============================================================================================
1. HOLDING A GROUND-FIXED ORBIT IN WIND
============================================================================================
  station TAS: cruise 20.05, V_Cmax 26.07, V_D 28.97 (never a holding speed), stall 15.43 m/s; orbit 113 m at 20 deg (sys)
  the ground track closes only if V > W; credited hold W_HOLD = 0.75 x V (ASSUMED, R-WIND-3)
  level flight at cruise 1368 W; the nominal 20 deg orbit in calm air 1447 W (1.51 h: the orbit's own bank, which layer 1 books as level flight)
     TAS m/s  W_hold m/s  orbit m  bank downwind  mean pack W   station h
       20.05        15.0      126           45.0         1446        1.51
       22.00        16.5      151           45.0         1560        1.40
       24.00        18.0      180           45.0         1721        1.27
       26.07        19.6      212           45.0         1932        1.13
  The orbit is a ground-fixed circle, so the downwind side flies at V+W over the ground and
  needs the bank of that ground speed; the aircraft opens the orbit rather than exceed the
  bank. The relay does not care where in the orbit it is; the mapping does (R-WIND-5).

============================================================================================
2. WHAT THE WIND COSTS — station time at the speed the wind forces (layer 1's polar)
============================================================================================
  station energy 2,181 Wh (ops, pd's construction); climb and glide-down unchanged
    wind m/s  TAS forced  orbit m  mean pack W   station h
         0.0       20.05      113         1447        1.51
         5.0       20.05      113         1452        1.50
        10.0       20.05      113         1462        1.49
        15.0       20.05      125         1446        1.51
        17.5       23.33      170         1662        1.31
        20.0  no station        -            -        0.00
        25.0  no station        -            -        0.00
  The wind costs energy even below the hold limit: the downwind side of a ground-fixed
  circle is flown at a higher bank and load factor, and the induced drag follows. Layer 1
  books the station as level flight; the orbit's own bank is a small debit the books do not
  carry (UPSTREAM FINDING, section 8).

============================================================================================
3. THE CLIMATOLOGY AT STATION HEIGHT — ASSUMED PLACEHOLDER (R-WIND-2 replaces it from ERA5)
============================================================================================
  Monthly mean wind speed, m/s, as a Weibull of shape 2. These numbers are an engineer's
  prior and nothing more; research/era5_wind_650hPa.py prints the table in this format from
  ERA5 (R-WIND-2). Treat every figure in sections 4 and 5 as conditional on them.
  theatre                                     Jan  Feb  Mar  Apr  May  Jun  Jul  Aug  Sep  Oct  Nov  Dec
  Eastern Ukraine (48 N 37 E), 650 hPa       12.0 12.0 11.0 10.0  9.0  8.0  7.5  7.5  9.0 10.0 11.0 12.0
  Central Sahel (14 N 2 E), 650 hPa           7.0  7.0  7.0  7.0  8.0 10.0 11.0 11.0 10.0  8.0  7.0  7.0

============================================================================================
4. AVAILABILITY BY MONTH (PLACEHOLDER climatology)
============================================================================================
  Eastern Ukraine (48 N 37 E), 650 hPa
             P(hold at cruise)  P(hold at any V)  P(no station)   E[t_st] h  E[t_st | held] h
  Jan                      71%               88%            12%        1.28              1.47
  Feb                      71%               88%            12%        1.28              1.47
  Mar                      77%               92%             8%        1.35              1.47
  Apr                      83%               95%             5%        1.41              1.48
  May                      89%               98%             2%        1.45              1.49
  Jun                      94%               99%             1%        1.48              1.49
  Jul                      96%              100%             0%        1.49              1.49
  Aug                      96%              100%             0%        1.49              1.49
  Sep                      89%               98%             2%        1.45              1.49
  Oct                      83%               95%             5%        1.41              1.48
  Nov                      77%               92%             8%        1.35              1.47
  Dec                      71%               88%            12%        1.28              1.47
  year                     83%               94%             6%        1.39              1.48

  Central Sahel (14 N 2 E), 650 hPa
             P(hold at cruise)  P(hold at any V)  P(no station)   E[t_st] h  E[t_st | held] h
  Jan                      97%              100%             0%        1.49              1.50
  Feb                      97%              100%             0%        1.49              1.50
  Mar                      97%              100%             0%        1.49              1.50
  Apr                      97%              100%             0%        1.49              1.50
  May                      94%               99%             1%        1.48              1.49
  Jun                      83%               95%             5%        1.41              1.48
  Jul                      77%               92%             8%        1.35              1.47
  Aug                      77%               92%             8%        1.35              1.47
  Sep                      83%               95%             5%        1.41              1.48
  Oct                      94%               99%             1%        1.48              1.49
  Nov                      97%              100%             0%        1.49              1.50
  Dec                      97%              100%             0%        1.49              1.50
  year                     91%               98%             2%        1.45              1.49


============================================================================================
5. THE FLEET ON THE EXPECTED STATION TIME (ops's rotation; PLACEHOLDER climatology)
============================================================================================
  ops: cycle 3.68 h, handover 10 min, availability 0.75
  case                                                  station h  interval min  rotation  fleet  sorties/day
  calm air, 1.5 h (ops)                                      1.50          80.0      2.76      4         18.0
  every sortie at V_Cmax (20 m/s)                            1.13          57.7      3.44      5         24.9
  Eastern Ukraine (48 N 37 E),: year, when held              1.48          78.8      2.79      4         18.3
  Eastern Ukraine (48 N 37 E),: Jan, when held               1.47          78.0      2.81      4         18.5
  Central Sahel (14 N 2 E), 65: year, when held              1.49          79.3      2.78      4         18.2
  Central Sahel (14 N 2 E), 65: Jul, when held               1.47          78.4      2.80      4         18.4

============================================================================================
6. TRANSIT IN WIND BEYOND ops's 10 m/s (ops.station_after_transit at the requirement radius)
============================================================================================
  requirement radius in calm air 3.4 km (ops)
    wind m/s  station h left  zero-station radius km
           0            1.50                    58.0
          10            1.47                    45.5
          15            1.41                    29.8
          20            0.89                     7.8

============================================================================================
8. UPSTREAM FINDING
============================================================================================
  fischer26e_pd: the station is booked as level flight at 1368 W. The 20 deg orbit
  `sys`/`isr`/`ops` fly carries the load factor 1.064 on the induced drag: 1447 W, 1.507 h
  against 1.595 h (5.3 min, inside the 5% design margin of 4.5 min). pd.mission_energy
  should carry the orbit's load factor, or the margin should name it. Not edited here.

============================================================================================
7. THE SURFACE — the other half of the availability (ops, rec)
============================================================================================
  launch ceiling 10 m/s mean (ops, rail trained into wind); recovery limit 5.0 m/s (ops/rec); binding 5.0 m/s
  surface mean 4.5 m/s (PLACEHOLDER) -> P(surface inside limits) 62%
  Eastern Ukraine (48 N 37 E),: combined availability 58% (independent) to 62% (perfectly correlated)
  Central Sahel (14 N 2 E), 65: combined availability 61% (independent) to 62% (perfectly correlated)

============================================================================================
REQUIREMENTS
============================================================================================
  R-WIND-1 [operator] State the wind at station height the mast must stand in. The aircraft
  holds a ground-fixed orbit to 15.0 m/s at cruise power and to 19.6 m/s at V_Cmax for 1.13
  h of station instead of 1.59 h; above that there is no station. A requirement above the
  cruise figure re-sizes the aircraft (a faster cruise or a larger pack).
  R-WIND-2 [programme] Replace the PLACEHOLDER climatology (CLIMATOLOGY_MEAN_MS,
  SURFACE_MEAN_MS) with ERA5: run research/era5_wind_650hPa.py for each theatre's station
  grid point (monthly wind-speed distribution at the station's pressure level and at 10 m,
  1991-2020), paste its table here and re-run; the availability, the expected station time
  and the fleet of sections 4-5 are not results until then.
  R-WIND-3 [flight test] Hold a ground-fixed orbit of 126 m at the station height in a
  measured wind of 15 m/s or more: track error <= 1 orbit radius, downwind bank <= 45 deg,
  mean pack power within 5% of 1368 W. The test replaces WIND_HOLD_FRAC.
  R-WIND-4 [ops] Re-size the 24 h rotation on the expected station time of the theatre's
  worst month (section 5), not on the calm-air 1.5 h; the pack count and chargers follow.
  R-WIND-5 [isr/relay] State which roles survive a drifting orbit: the relay needs only to
  be in the area, mapping needs the ground track; above W_HOLD_CRUISE the mapping product
  is flown at V_Cmax's station time or not at all.

  selfcheck: 95 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * WIND_HOLD_FRAC 0.75
      the wind credited at each TAS; the rest covers gusts and tracking; R-WIND-3
  * BANK_HOLD_MAX_DEG 45
      the most bank the downwind side of a ground-fixed orbit may need
  * WEIBULL_K 2
      Rayleigh shape for free-atmosphere winds
  * CLIMATOLOGY_MEAN_MS, SURFACE_MEAN_MS
      PLACEHOLDERS, not a climatology: R-WIND-2 replaces them from ERA5
  * surface and aloft winds independent / perfectly correlated
      the two bounds printed in section 7
  * station height ~ 650 hPa
      3,200 m AGL over the design field; the mountain corner is nearer 570 hPa and windier

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
