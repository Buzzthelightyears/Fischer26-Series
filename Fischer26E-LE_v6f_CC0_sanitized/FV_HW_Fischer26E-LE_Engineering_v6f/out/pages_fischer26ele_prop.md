<a id="fischer26ele-prop"></a>
<!-- page: /chapters/fischer26ele-propulsion.html | slug: fischer26ele-propulsion -->

```yaml
id: "F.LE-PROP"
title: Fischer 26E-LE — Propulsion (the 26E's propeller and motor at the 26E-LE's points)
cluster: FISCHER26
source: /chapters/fischer26ele-propulsion.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-PROP", "F.E-PD", "F.E-INSTALL"]
related: ["F.7LE", "F.7A", "F.BLE", "F.E-SIG"]
influences: ["F.LE-PD", "F.LE-SIG", "F.LE-INSTALL", "F.LE-MASS"]
status: reference
trl: 2
```

## Fischer 26E-LE — Propulsion (the 26E's propeller and motor at the 26E-LE's points)

*Source page:* `/chapters/fischer26ele-propulsion.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-PROP

*Summary:* The Fischer 26E's frozen propeller–motor pair — the 32x28.8 in 3-bl folding three-blade on the R-PD-MOTOR motor (KV 81.7, 9.62 Nm continuous), its BEMT map, loss-model motor and ESC — called at the 26E-LE's points: the derived cruise at 1,500 m MSL on the EW-fit polar and the 12S22P pack, the climb from the 500 m field and at the hot-and-high and arctic corners, the catapult release at the EW-fit mass, the 26E's own station as a cross-check, with the efficiencies handed back to layer 1's mission through the parent's own controlled swap. Computed by `fischer26ele_prop.py` on `fischer26e_prop.py`'s functions; this page is generated from it. Nothing here computes the payload's radiating performance (D7).

> **KEY TAKEAWAY:** The 26E's pair is the right pair for the 26E-LE, and layer 1's numbers hold. At 17.90 m/s TAS in the denser air of 1,500 m the prop turns **1,870 rpm** at J 0.706 (the 26E: 2,133 rpm, J 0.694) with **η_prop 0.8039** against the 0.7976 layer 1 carries (+0.0063); the motor and ESC at the lower torque give back less (0.8997 against the cited 0.9044), so the pack power is **1,055 W** against pd.P_CRUISE_W 1,057 (-2.5 W) and the full-chain station time **3.93 h** [3.73–4.03] against layer 1's 3.92 (+0.24%, inside the parent's 2.5%). Layer 1's cruise point does not move: the full-chain minimum sits on the same 1.3 Vs floor. With layer 2's trim drag (CD_TRIM_CRUISE 0.00249) the station is **3.75 h** (-10.9 min). The climb to the station costs 542 Wh on the frozen pair's own WOT table (-0.0% on layer 1's), at the torque rating throughout, 1.85 m/s at the top. The corner release (1,500 m, ISA+35) gives **102.8 N** at 17.53 m/s, gradient **0.106** against the 0.08 gate (met). Of the family's pitches on the frozen motor the 26E's P/D 0.90 is still the best at this point (the best other pitch, 32x32.0 in 3-bl, is -0.3 min away against a 6 min threshold); no second part number. For `sig`: tip 81.6 m/s (M 0.244), BPF **93.5 Hz** at cruise (26E 106.6). What the lower station changes thermally: its hot-and-high corner is +40 °C ambient where the 26E's was +19.4 °C, and `install`'s network puts the winding at 157 °C there — the same class of case as the 26E's own hot-field climb (159 °C), already derated; the 26E-LE `install` re-runs it (R-PROP-LE-5). TRL 2.

### 1. The pair and the points

Propeller 32x28.8 in 3-bl (P/D 0.90, pitch 28.8 in, solidity 0.0979); motor the U11 class scaled kq 2.0157 / kkv 0.6805 — KV 81.7 rpm/V, 82.3 A, 9.62 Nm continuous; ESC and loss constants `fischer26e_prop`'s. Both are **common parts** and are not re-selected. The aircraft: 61.41 kg on the EW-fit polar (turret and Starlink off), 12S22P at R_pack 10.91 mΩ (26E 12S18P, 13.33), hotel 124.5 W at EMCON-2 NORMAL; station 1,500 m MSL, ρ 1.0581 kg/m³; cruise 17.90 m/s TAS (16.63 EAS).

### 2. Parent-API finding — what `fischer26e_prop` binds, and the rebuilt wrappers

`motor_state` binds the 12S18P pack resistance at module scope; `trim_point` / `wot_point` bind the 26E's drag polar (turret on) and the 26E's hotel; `shaft_power_available_bemt(V, ρ, m)` scales the motor with the mass argument (the 26E's sizing-loop convenience). `fischer26ele_prop.py` rebuilds `motor_state_le`, `rpm_cap_le`, `trim_point_le`, `wot_point_le` and `shaft_power_available_le` on the parent's own helpers with the pack resistance, the drag function, the trim drag and the hotel as arguments, and proves them at the parent's inputs:

| figure | fischer26e_prop | rebuilt here | Δ |
|---|---:|---:|---:|
| cruise rpm | 2132.676278 | 2132.676278 | 0.0e+00 |
| cruise η_prop | 0.797746 | 0.797746 | 0.0e+00 |
| cruise P_el incl. hotel, W | 1258.153929 | 1258.153929 | 0.0e+00 |
| launch thrust, N | 103.198643 | 103.198643 | 0.0e+00 |
| launch gradient | 0.103096 | 0.103096 | 0.0e+00 |
| static thrust SL, N | 154.859867 | 154.859867 | 0.0e+00 |

`fischer26e_install.motor_point` is parameterised and is called, not copied (section 9). The 22P pack alone, at the 26E's own cruise point, changes the pack power by -0.03 W (sag 0.350 → 0.286 V).

### 3. Cruise at the station

| point | V m/s | ρ | rpm | J | T N | η_prop | P_shaft W | I_q A | V_pack | η_m | η_ESC | P_el W | limiter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| the 26E at its cruise (live) | 20.05 | 0.845 | 2,133 | 0.69 | 40.5 | 0.798 | 1,018 | 39.0 | 42.8 | 0.923 | 0.980 | 1,258 | thrust = drag |
| 26E-LE cruise 1,500 m ISA | 17.90 | 1.058 | 1,870 | 0.71 | 37.6 | 0.804 | 837 | 36.6 | 43.0 | 0.917 | 0.981 | 1,055 | thrust = drag |
| + sd.CD_TRIM_CRUISE 0.00249 | 17.90 | 1.058 | 1,894 | 0.70 | 39.5 | 0.800 | 883 | 38.1 | 43.0 | 0.917 | 0.981 | 1,106 | thrust = drag |
| end-of-mission pack | 17.90 | 1.058 | 1,870 | 0.71 | 37.6 | 0.804 | 837 | 36.6 | 39.3 | 0.917 | 0.980 | 1,056 | thrust = drag |
| cold ISA-45, heaters on | 16.38 | 1.263 | 1,702 | 0.71 | 36.9 | 0.809 | 746 | 35.8 | 43.0 | 0.923 | 0.981 | 961 | thrust = drag |
| hot-and-high 2,500 m ISA+35 | 19.99 | 0.848 | 2,098 | 0.70 | 38.3 | 0.800 | 956 | 37.2 | 42.9 | 0.916 | 0.981 | 1,190 | thrust = drag |
| mountain 2,500 m ISA | 18.82 | 0.957 | 1,967 | 0.71 | 37.7 | 0.803 | 884 | 36.7 | 43.0 | 0.920 | 0.981 | 1,104 | thrust = drag |
| the 26E's station 3,700 m, EW fit | 20.02 | 0.845 | 2,094 | 0.71 | 37.8 | 0.802 | 944 | 36.8 | 42.9 | 0.923 | 0.981 | 1,168 | thrust = drag |

P_el includes the hotel of the case (124.5 W EMCON-2; 136.5 W cold; the 26E row 132 W). The chain against layer 1's, P = D V / η_prop / (η_m η_ESC) + hotel:

| | layer 1 (pd) | this module |
|---|---:|---:|
| drag at cruise, N | 37.608 | 37.608 |
| η_prop | 0.7976 | 0.8039 |
| η_motor × η_ESC | 0.9044 | 0.8997 |
| propulsive power at the pack, W | 933.0 | 930.5 |
| P_el at the pack incl. hotel, W | 1057.5 | 1055.0 |

The prop takes -7.28 W on layer 1's chain; the motor and ESC at this torque and current give +4.82 W back; net -2.46 W (-0.23%). The η–J map at 1,870 rpm and station density:

| J | 0.30 | 0.40 | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.90 | 1.00 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| η | 0.488 | 0.597 | 0.684 | 0.720 | 0.751 | 0.779 | 0.801 | 0.819 | 0.830 | 0.822 | 0.678 |

The map peaks at J 0.80 (η 0.830); the 26E-LE flies at J 0.706, 0.026 under the peak. **Does layer 1's cruise point move?** Swept on the full chain from the 1.3 Vs floor to 1.8 Vs, the minimum pack power 1,055.0 W is at 17.90 m/s: the point does not move — the floor governs and `pd.V_CRUISE_DESIGN` stands. Back-EMF ceiling at the cruise current 3,223 rpm nominal, 2,943 at end of mission; cruise holds to the end of the pack, trimmed too.

### 4. Climb

WOT at 1.3 Vs on the frozen pair, the EW-fit drag:

| point | V m/s | ρ | rpm | J | T N | η_prop | P_shaft W | I_q A | V_pack | η_m | η_ESC | P_el W | limiter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| climb WOT 500 m ISA | 17.04 | 1.167 | 2,402 | 0.52 | 100.0 | 0.704 | 2,421 | 82.3 | 42.5 | 0.885 | 0.969 | 2,949 | rating |
| climb WOT 1,000 m ISA | 17.46 | 1.112 | 2,460 | 0.52 | 99.9 | 0.704 | 2,479 | 82.3 | 42.5 | 0.887 | 0.968 | 3,010 | rating |
| climb WOT 1,500 m ISA | 17.90 | 1.058 | 2,520 | 0.52 | 99.8 | 0.704 | 2,540 | 82.3 | 42.4 | 0.890 | 0.968 | 3,073 | rating |
| climb WOT 1,500 m ISA+35 (hot-and-high) | 18.99 | 0.940 | 2,673 | 0.52 | 99.6 | 0.702 | 2,694 | 82.3 | 42.4 | 0.883 | 0.966 | 3,284 | rating |
| climb WOT 2,500 m ISA+35 (hot-and-high) | 19.99 | 0.848 | 2,810 | 0.53 | 99.5 | 0.702 | 2,832 | 82.3 | 42.3 | 0.888 | 0.965 | 3,432 | rating |
| climb WOT 500 m ISA-45 (arctic) | 15.63 | 1.388 | 2,204 | 0.52 | 100.3 | 0.705 | 2,222 | 82.3 | 42.5 | 0.896 | 0.971 | 2,679 | rating |
| climb WOT 1,000 m ISA-45 (arctic) | 16.00 | 1.324 | 2,255 | 0.52 | 100.2 | 0.705 | 2,273 | 82.3 | 42.5 | 0.898 | 0.970 | 2,732 | rating |
| climb WOT 1,500 m ISA-45 (arctic) | 16.38 | 1.263 | 2,307 | 0.52 | 100.2 | 0.705 | 2,325 | 82.3 | 42.5 | 0.901 | 0.970 | 2,786 | rating |

The WOT table at the EW-fit climb speed, handed to `pd.mission` through `prop26e.run_pd_with` in place of `pd26e.shaft_power_available` (which layer 1 calls with m = pd.MTOW, so it flies its U11 table × motor_power_factor(61.41 kg) = 1.3190 rather than the frozen 1.32 — an upstream note, -0.08%):

| ρ kg/m³ | this module, W | pd flies (m = LE), W | 26E BEMT table, W | Δ vs pd |
|---:|---:|---:|---:|---:|
| 0.4127 | 1,833 | 1,812 | 1,814 | +1.1% |
| 0.4663 | 2,096 | 2,059 | 2,073 | +1.8% |
| 0.5252 | 2,357 | 2,309 | 2,330 | +2.1% |
| 0.5895 | 2,613 | 2,560 | 2,581 | +2.1% |
| 0.6597 | 2,857 | 2,808 | 2,822 | +1.8% |
| 0.7361 | 3,026 | 3,007 | 3,027 | +0.6% |
| 0.8191 | 2,875 | 2,861 | 2,876 | +0.5% |
| 0.9091 | 2,734 | 2,724 | 2,734 | +0.3% |
| 1.0065 | 2,602 | 2,596 | 2,603 | +0.2% |
| 1.1116 | 2,479 | 2,476 | 2,480 | +0.1% |
| 1.2250 | 2,365 | 2,363 | 2,365 | +0.1% |

| climb case (pd.mission re-run) | E Wh | t min | RoC top m/s |
|---|---:|---:|---:|
| layer 1 as published (500 → 1,500 m) | 542.3 | 9.25 | 1.84 |
| η swapped, pd's power-available | 542.4 | 9.25 | 1.84 |
| η swapped + this module's WOT table | 542.1 | 9.23 | 1.84 |
| hot-and-high 1,500 → 2,500 m ISA+35 (layer 1) | 533.9 | 8.45 | 2.01 |
| hot-and-high, this module | 533.2 | 8.40 | 2.03 |
| arctic ISA-45, heaters on (layer 1) | 542.7 | 9.33 | 1.76 |
| arctic, this module | 542.8 | 9.33 | 1.77 |

Climb energy 542.1 Wh against `pd.MISSION['E_climb']` 542.3 (-0.0%); the 26E's own climb to 3,200 m AGL was 1,797 Wh. Climb η_prop, mean of the three ISA points, 0.7036 (26E 0.7039).

### 5. On station

| construction | h | Δ |
|---|---:|---:|
| layer 1 as published (pd.T_ONSTATION) | 3.92 | +0.00 |
| pd.mission with η 0.8039 / 0.7036 swapped in | 3.95 | +0.03 |
| + this module's WOT table (climb) | 3.95 | +0.03 |
| **full chain** (BEMT prop, motor, ESC, 22P sag) | 3.93 | +0.01 |
| full chain, trimmed (CD_TRIM_CRUISE 0.00249) | 3.75 | -0.17 |
| full chain, LOW band | 3.73 | -0.19 |
| full chain, HIGH band | 4.03 | +0.10 |
| full chain, EMCON-0 silent | 4.14 | +0.22 |
| full chain, arctic (upper bound; env owns the cold) | 4.32 | +0.39 |
| full chain, hot-and-high station | 3.50 | -0.43 |
| full chain, the 26E's station 3,200 m AGL | 2.53 | -1.39 |

Published: **3.93 h** [3.73 .. 4.03] at EMCON-2 NORMAL; **3.75 h trimmed** (-10.9 min; layer 2 priced -9.9 min on layer 1's chain). Layer 1's 3.92 h holds inside the parent's 2.5% (+0.24%). Cross-check at the 26E's station with the EW fit: layer 1's `pd.MISSION_26E_ALT` 2.52 h at 1,175 W; the full chain 2.53 h at 1,168 W.

### 6. Launch

| | this module | layer 1 (pd) | Δ |
|---|---:|---:|---:|
| thrust at exit, corner, N | 102.847 | 107.756 | -4.908 |
| drag at exit, corner, N | 39.243 | 41.438 | -2.194 |
| climb gradient at release, corner | 0.106 | 0.110 | -0.005 |
| thrust at exit, design field, N | 103.187 | 108.307 | -5.120 |
| climb gradient, design field | 0.107 | 0.112 | -0.005 |
| static thrust SL, N | 154.860 | 134.537 | +20.323 |

Gate `pd.CAT_CLIMB_GATE` 0.08: corner gradient 0.106 nominal, worst over the parent's named band 0.106 → met; limiter 'rating', bus current 74.0 A against the 80 A ESC class. Upstream note: `pd.LAUNCH_CORNER` evaluates the exit drag on the 26E polar (turret on), 41.44 N against 39.24 N on the EW-fit polar — conservative. Static 155 N (+0.0 N against the 26E's; BEMT at J = 0 reads high by up to 10%, 26E R-PROP-1 stands).

### 7. Is the 26E's pitch still right at 1,000 m? (R-PROP-LE-1)

The family's pitch ratios at the chosen diameter and blade count on the frozen motor, at the 26E-LE's cruise; station time on the full chain; gates: cruise held, launch gradient ≥ 0.08 at the corner. Threshold for an option 6 min (assumed, a decision).

| prop | P/D | cruise rpm | J | η_prop | P_el W | h on station | corner gradient | |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 32x19.2 in 3-bl | 0.60 | 2,445 | 0.54 | 0.765 | 1,096 | 3.78 | 0.076 | fails the launch gate |
| 32x22.4 in 3-bl | 0.70 | 2,206 | 0.60 | 0.786 | 1,071 | 3.87 | 0.106 | ok |
| 32x25.6 in 3-bl | 0.80 | 2,020 | 0.65 | 0.798 | 1,059 | 3.92 | 0.120 | ok |
| 32x28.8 in 3-bl | 0.90 | 1,870 | 0.71 | 0.804 | 1,055 | 3.93 | 0.106 | **the 26E’s (common part)** |
| 32x32.0 in 3-bl | 1.00 | 1,748 | 0.76 | 0.806 | 1,056 | 3.93 | 0.094 | ok |

The 26E's P/D 0.90 is also the best of the family at the 26E-LE's point; the next (32x32.0 in 3-bl) is -0.3 min away. No option is opened.

### 8. Tip speed, tip Mach, BPF — for `sig`

Cruise 1,870 rpm (26E 2,133): tip 81.6 m/s, M 0.244 (26E 93.0, M 0.285), **BPF 93.5 Hz** (26E 106.6), disc loading 72.5 N/m². Climb WOT at the station 2,520 rpm, tip 108.7 m/s (M 0.325), BPF 126.0 Hz; static on the rail 2,515 rpm, M 0.315. Highest tip Mach at any 26E-LE WOT point 0.345 (26E 0.397; section model valid to M 0.5). The RF emission of the payload is not modelled (D7).

### 9. The copper at the lower climb — `fischer26e_install.motor_point`, called

| case | I_q A | rpm | T_amb °C | T_wind °C | limit 150 °C |
|---|---:|---:|---:|---:|---|
| climb WOT 500 m ISA (first metres after release) | 82.3 | 2,402 | +11.8 | 111.2 | met |
| climb WOT 1,500 m ISA (top of the design climb) | 82.3 | 2,520 | +5.2 | 108.2 | met |
| climb WOT 1,500 m ISA+35 (hot-and-high field) | 82.3 | 2,673 | +40.2 | 156.6 | **exceeded** |
| climb WOT 2,500 m ISA+35 (hot-and-high top) | 82.3 | 2,810 | +33.8 | 154.9 | **exceeded** |
| static WOT 1,500 m ISA+35 (on the rail) | 82.3 | 2,876 | +40.2 | 162.8 | **exceeded** |

The 26E's own hottest install cases, live: static 'static on the rail, +50 C at sea level' 165.5 °C, climbing 'hot field, 500 m ISA+35' 158.8 °C. The 26E-LE's ISA climb is cooler than the 26E's; its hot-and-high corner at +40 °C ambient is -2.2 °C against the 26E's hot-field climb — the same class of case, carrying install's derate. The verdict, the derate and the rail dwell are `install`'s (R-PROP-LE-5).

### 10. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| cruise TAS, m/s | 20.05 | 17.90 | -2.15 | station, mass, polar (pd) |
| cruise density, kg/m^3 | 0.85 | 1.06 | +0.21 | 1,000 m AGL |
| cruise thrust = drag, N | 40.53 | 37.61 | -2.92 | EW-fit polar, denser air |
| cruise rpm | 2,132.68 | 1,870.22 | -262.46 | lower J at lower V |
| cruise J | 0.6939 | 0.7063 | +0.0125 |  |
| cruise torque, Nm | 4.56 | 4.27 | -0.29 |  |
| cruise shaft power, W | 1,018.36 | 837.22 | -181.15 |  |
| eta_prop cruise | 0.7977 | 0.8039 | +0.0061 | where on the eta-J map |
| eta_motor cruise | 0.9226 | 0.9171 | -0.0055 | lower torque, lower rpm |
| eta_ESC cruise | 0.9804 | 0.9811 | +0.0007 | lower bus current |
| cruise bus current, A | 26.28 | 21.66 | -4.62 |  |
| cruise pack sag, V | 0.35 | 0.24 | -0.11 | 12S22P: less R, less I |
| P_el cruise incl. hotel, W | 1,258.15 | 1,055.00 | -203.15 | full chain; hotel 124.5 vs 131 |
| P_el cruise, trimmed, W | 1,258.15 | 1,106.01 | -152.14 | + sd.CD_TRIM_CRUISE (LE only) |
| eta_prop climb (mean of 3 alt.) | 0.7039 | 0.7036 | -0.0003 | 500-1,500 m vs 500-3,700 m |
| climb energy, Wh | 1,797.34 | 542.12 | -1255.22 | 1,000 m AGL vs 3,200 m |
| top-of-climb RoC, m/s | 1.96 | 1.85 | -0.11 | denser air, lighter |
| launch thrust at exit, N | 103.20 | 103.25 | +0.05 | sea level, 1.2 Vs at the LE mass |
| launch thrust at the corner, N | 87.52 | 102.85 | +15.33 | 26E: 4,700 m climb pt; LE: 1,500 m exit |
| launch gradient at release (SL) | 0.103 | 0.107 | +0.004 | EW-fit drag |
| static thrust SL, N | 154.86 | 154.86 | +0.00 | 22P pack sags less |
| tip speed at cruise, m/s | 92.95 | 81.58 | -11.37 | for sig |
| tip Mach at cruise | 0.2853 | 0.2439 | -0.0414 | warmer, slower |
| BPF at cruise, Hz | 106.63 | 93.51 | -13.12 | for sig |
| highest tip Mach at any WOT point | 0.3966 | 0.3453 | -0.0513 | LE envelope tops at 2,500 m |
| on station, h (full chain) | 1.60 | 3.93 | +2.33 | 22P pack, 1,000 m AGL, EMCON-2 |
| propeller, in x in | 32.00 | 32.00 | +0.00 | COMMON PART (D5 spirit) |
| motor torque scale kq | 2.0157 | 2.0157 | +0.0000 | COMMON PART |

Mass: the propeller and the motor are common parts; this module replaces no row of `pd.MASS_ITEMS` (the parent's +0.4 g prop and +0.1 g motor deltas against the 26E's 'motor + ESC + propeller + mount' row stand; basis '26E build-up (cited)').

### 11. Requirements issued (R-PROP-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-PROP-LE-1** | The 26E's 32x28.8 in 3-bl stays the common part: the best other pitch of the family (32x32.0 in 3-bl) buys -0.3 min against a 6 min threshold; no option is opened. Acceptance: the flight-test cruise (R-PROP-LE-3) within the band. |
| **R-PROP-LE-2** | Climb-energy acceptance: the measured pack energy from release to 1,500 m at 61.4 kg within 5% of 542 Wh (layer 1 flies 542); rate of climb at the top >= 1.66 m/s (90% of 1.85). |
| **R-PROP-LE-3** | Flight-test cruise at 17.9 m/s TAS, 1,500 m density, EMCON-2 NORMAL: pack power within 1033-1101 W (nominal 1055; trimmed 1106); bus current 21.1-22.7 A at 1,870 +/- 94 rpm. Outside it the on-station time (3.93 h) is re-published. |
| **R-PROP-LE-4** | Catapult release at the corner (1,500 m, ISA+35): thrust at 17.5 m/s >= 93 N on the stand (BEMT 103 N less the parent's 10% band), i.e. gradient >= 0.089 against the 0.08 gate; the 22P pack's sag at WOT 0.81 V measured within 20%. |
| **R-PROP-LE-5** | Winding at the hot-and-high climb: `install` (26E-LE) re-runs its network at 82.3 A / 2,673 rpm, +40 C ambient (this call: 157 C, EXCEEDED against 150; the 26E's hot-field climb 159 C carries install's derate, which applies here unchanged); the rail dwell at 82.3 A static is its. |

The 26E's R-PROP-1..9 stand on the common pair.

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3 `prop`: THE 26E'S PROPELLER AND MOTOR AT THE 26E-LE'S POINTS
================================================================================================

1. THE PAIR (frozen, fischer26e_prop) AND THE POINTS IT IS CALLED AT
  propeller 32x28.8 in 3-bl (P/D 0.90, pitch 28.8 in), folding three-blade, solidity 0.0979;
  motor R-PD-MOTOR: the U11 class scaled in torque and KV: KV 81.7 rpm/V, 82.3 A / 9.62 Nm
  continuous, kq 2.0157, kkv 0.6805; ESC and loss constants the parent's. Both are COMMON PARTS
  and are not re-selected.
  aircraft: 61.41 kg (26E 61.57), EW-fit polar (turret and Starlink off), 12S22P pack R_pack
  10.91 mOhm (26E 12S18P 13.33), hotel 124.5 W at EMCON-2 NORMAL (26E 132.2); station 1,500 m
  MSL, rho 1.0581 kg/m^3 (26E 3,700 m, 0.8454); cruise 17.90 m/s TAS = 16.63 EAS (26E 20.05
  TAS).
  the climb: 500 -> 1,500 m ISA; hot-and-high 1,500 -> 2,500 m at ISA+35; arctic ISA-45.25 (-40
  C at the station). Launch at the corner's 1.2 Vs = 17.53 m/s, 1,500 m ISA+35.

================================================================================================
2. PARENT-API FINDING — fischer26e_prop binds 26E constants inside its equilibria
================================================================================================
  (a) fischer26e_prop.motor_state binds R_PACK = pd26e.PACK['R_pack'] (12S18P) at module scope,
  no pack argument. Rebuilt as motor_state_le(..., r_pack) on the parent's rm_at / iron_loss /
  esc_loss, same arithmetic. rpm_cap -> rpm_cap_le on it.
  (b) fischer26e_prop.trim_point / wot_point bind the 26E's drag (drag_at ->
  pd26e.power_required_level, turret and Starlink ON), the 26E's HOTEL_W in P_el_total, and that
  motor_state. Rebuilt as trim_point_le / wot_point_le on bemt, rpm_for_thrust, _illinois,
  winding_temperature, induced_velocity, with the drag function, the trim drag, the hotel and
  the pack resistance as arguments. The mass argument the parent already has is used.
  (c) fischer26e_prop.shaft_power_available_bemt(V, rho, m) scales the motor by
  pd26e.motor_power_factor(m) — right for the 26E's sizing loop, wrong for a FROZEN motor on a
  derivative. Replaced by shaft_power_available_le, the same pair's WOT table re-tabulated at
  the EW-fit 1.3 Vs, ignoring m. run_pd_with is the parent's and is used as is.
  (d) fischer26e_install.motor_point(I_bus, rpm, T_amb_K, rho, V_cool) is parameterised: called,
  not copied (section 9).

  THE DERIVATIVE IDENTITY (the rebuilt wrappers at the parent's inputs, 26E pack, polar, hotel):
  figure                         fischer26e_prop    rebuilt here       delta
  cruise rpm                         2132.676278     2132.676278    0.00e+00
  cruise eta_prop                       0.797746        0.797746    0.00e+00
  cruise P_el incl. hotel, W         1258.153929     1258.153929    0.00e+00
  cruise V_pack, V                     42.849645       42.849645    0.00e+00
  cruise rpm_cap                     3210.907834     3210.907834    0.00e+00
  launch WOT rpm                     2324.982807     2324.982807    0.00e+00
  launch thrust, N                    103.198643      103.198643    0.00e+00
  launch gradient                       0.103096        0.103096    0.00e+00
  static thrust SL, N                 154.859867      154.859867    0.00e+00
  static T_wind, C                    137.870335      137.870335    0.00e+00
  the 22P pack alone, at the 26E's own cruise point: sag 0.350 -> 0.286 V, P_el 1258.15 ->
  1258.12 W (-0.03 W: the sag enters the ESC's switching term only).

================================================================================================
3. CRUISE — thrust = the EW-fit drag at 17.90 m/s TAS, 1,500 m, on the 12S22P pack
================================================================================================
  point                              V m/s    rho    rpm     J    T N  eta_p P_sh W I_q A  V_pk  eta_m e_esc P_el W T_w C  limiter
  the 26E at its cruise (live, parent) 20.05  0.845   2133  0.69   40.5  0.798   1018  39.0  42.8  0.923 0.980   1258    13  thrust=drag
  26E-LE cruise 1,500 m ISA          17.90  1.058   1870  0.71   37.6  0.804    837  36.6  43.0  0.917 0.981   1055    24  thrust=drag
    + sd.CD_TRIM_CRUISE 0.00249      17.90  1.058   1894  0.70   39.5  0.800    883  38.1  43.0  0.917 0.981   1106    25  thrust=drag
    end-of-mission pack              17.90  1.058   1870  0.71   37.6  0.804    837  36.6  39.3  0.917 0.980   1056    24  thrust=drag
    trimmed, end-of-mission pack     17.90  1.058   1894  0.70   39.5  0.800    883  38.1  39.3  0.917 0.979   1108    25  thrust=drag
    cold ISA-45, heaters on          16.38  1.263   1702  0.71   36.9  0.809    746  35.8  43.0  0.923 0.981    961   -25  thrust=drag
    hot day ISA+35, design field     17.90  0.940   1948  0.68   38.9  0.790    881  36.9  42.9  0.912 0.981   1109    62  thrust=drag
    hot-and-high 2,500 m ISA+35      19.99  0.848   2098  0.70   38.3  0.800    956  37.2  42.9  0.916 0.981   1190    57  thrust=drag
    mountain 2,500 m ISA             18.82  0.957   1967  0.71   37.7  0.803    884  36.7  43.0  0.920 0.981   1104    18  thrust=drag
    the 26E's station 3,700 m, EW fit 20.02  0.845   2094  0.71   37.8  0.802    944  36.8  42.9  0.923 0.981   1168    12  thrust=drag
  (P_el includes the hotel of the case: 124.5 W EMCON-2, 136.5 W cold; the 26E row 132 W. T_w is the copper
   temperature the losses are evaluated at, not a verdict)

  THE CHAIN AGAINST LAYER 1'S — P = D V / eta_prop / (eta_m eta_esc) + hotel:
                                                    layer 1 (pd)   this module
  drag at cruise, N                                       37.608        37.608
  eta_prop                                                0.7976        0.8039
  eta_motor x eta_ESC                                     0.9044        0.8997
    eta_motor                                             0.9226        0.9171
    eta_ESC                                               0.9803        0.9811
  propulsive power at the pack, W                         932.97        930.51
  P_el at the pack incl. hotel, W                        1057.47       1055.00
  layer 1 chain at this eta_prop, W                                    1050.19
  eta_prop at the 26E-LE's cruise is 0.8039 against the 0.7976 layer 1 carries (the 26E's own
  cruise figure, CITED there): +0.0063. The prop takes -7.28 W on layer 1's chain and the
  motor/ESC at this lower torque and current give +4.82 W back: the pack power is -2.46 W
  (-0.23%) against pd.P_CRUISE_W. With layer 2's trim drag it is 1106.0 W (+48.5 W).
  THE eta-J MAP at 1,870 rpm, station density (the 26E-LE sits at J 0.706; the 26E at J 0.694,
  2,133 rpm):
   J      0.30   0.40   0.50   0.55   0.60   0.65   0.70   0.75   0.80   0.90   1.00
   eta   0.488  0.597  0.684  0.720  0.751  0.779  0.801  0.819  0.830  0.822  0.678
   C_T  0.1489 0.1394 0.1253 0.1164 0.1066 0.0961 0.0852 0.0741 0.0626 0.0390 0.0145
  the map peaks at J 0.80 (eta 0.830); the 26E-LE flies +0.094 in J below it, 0.026 under the
  peak — denser air, a lower TAS and a lower rpm move the point down the map's shoulder; whether
  a different pitch of the family pays at this point is section 7's question.
  DOES LAYER 1'S CRUISE POINT MOVE? Layer 1 holds eta_prop constant over V and sits on its 1.3
  Vs floor (1.3 x 13.77 = 17.90 m/s). Swept on the full chain from the floor to 1.8 Vs: minimum
  pack power 1055.0 W at 17.90 m/s -> the point does NOT move: the floor still governs;
  pd.V_CRUISE_DESIGN stands.
  BACK-EMF CEILING at the cruise current: 3,223 rpm nominal, 2,943 at end of mission; cruise
  turns 1,870 -> holds to the end of the pack: MET. Blade Re 3.6e+04-2.2e+05; 0 stalled annuli.

================================================================================================
4. CLIMB — WOT at 1.3 Vs on the frozen pair; the energy by pd.mission on this module's power
================================================================================================
  point                              V m/s    rho    rpm     J    T N  eta_p P_sh W I_q A  V_pk  eta_m e_esc P_el W T_w C  limiter
  climb WOT 500 m ISA                17.04  1.167   2402  0.52  100.0  0.704   2421  82.3  42.5  0.885 0.969   2949    82  rating
  climb WOT 1,000 m ISA              17.46  1.112   2460  0.52   99.9  0.704   2479  82.3  42.5  0.887 0.968   3010    80  rating
  climb WOT 1,500 m ISA              17.90  1.058   2520  0.52   99.8  0.704   2540  82.3  42.4  0.890 0.968   3073    77  rating
  climb WOT 1,500 m ISA+35 (hot-high) 18.99  0.940   2673  0.52   99.6  0.702   2694  82.3  42.4  0.883 0.966   3284   125  rating
  climb WOT 2,500 m ISA+35 (hot-high) 19.99  0.848   2810  0.53   99.5  0.702   2832  82.3  42.3  0.888 0.965   3432   121  rating
  climb WOT 500 m ISA-45 (arctic)    15.63  1.388   2204  0.52  100.3  0.705   2222  82.3  42.5  0.896 0.971   2679    22  rating
  climb WOT 1,000 m ISA-45 (arctic)  16.00  1.324   2255  0.52  100.2  0.705   2273  82.3  42.5  0.898 0.970   2732    19  rating
  climb WOT 1,500 m ISA-45 (arctic)  16.38  1.263   2307  0.52  100.2  0.705   2325  82.3  42.5  0.901 0.970   2786    16  rating
  climb WOT 1,500 m ISA (mountain)   17.90  1.058   2520  0.52   99.8  0.704   2540  82.3  42.4  0.890 0.968   3073    77  rating
  climb WOT 2,500 m ISA (mountain)   18.82  0.957   2646  0.52   99.7  0.703   2667  82.3  42.4  0.895 0.967   3207    72  rating

  case                                         V    T N    D N    RoC   grad  L1 P_sh  L1 RoC  governs
  500 m ISA                                17.04  100.0   37.5   1.77  0.104     2421    1.77  rating
  1,000 m ISA                              17.46   99.9   37.6   1.81  0.104     2476    1.80  rating
  1,500 m ISA                              17.90   99.8   37.6   1.85  0.103     2537    1.85  rating
  1,500 m ISA+35                           18.99   99.6   38.1   1.94  0.102     2684    1.93  rating
  2,500 m ISA+35                           19.99   99.5   38.3   2.03  0.102     2818    2.02  rating
  500 m ISA-45                             15.63  100.3   36.8   1.65  0.105     2363    1.81  rating
  1,000 m ISA-45                           16.00  100.2   36.8   1.68  0.105     2363    1.78  rating
  1,500 m ISA-45                           16.38  100.2   36.9   1.72  0.105     2363    1.76  rating
  the L1 column is what pd.climb_energy flies: pd26e.shaft_power_available(V, rho, m = pd.MTOW)
  at pd26e.ETA_PROP_CLIMB 0.7037. Climb eta_prop here, mean of the three ISA points, 0.7036 (26E
  0.7039 over 500-3,700 m).

  THE WOT TABLE (1.3 Vs at the EW-fit mass, ISA; shaft W) handed to pd.mission:
    rho kg/m^3  this module  pd flies (m=LE)  pd frozen  26E BEMT  d vs pd
        0.4127         1833             1812       1814      1814    +1.1%
        0.4663         2096             2059       2061      2073    +1.8%
        0.5252         2357             2309       2311      2330    +2.1%
        0.5895         2613             2560       2562      2581    +2.1%
        0.6597         2857             2808       2810      2822    +1.8%
        0.7361         3026             3007       3009      3027    +0.6%
        0.8191         2875             2861       2863      2876    +0.5%
        0.9091         2734             2724       2726      2734    +0.3%
        1.0065         2602             2596       2598      2603    +0.2%
        1.1116         2479             2476       2478      2480    +0.1%
        1.2250         2365             2363       2365      2365    +0.1%
  worst node 2.1% against what layer 1 flies (its table x motor_power_factor(61.41 kg) = 1.3190;
  the frozen motor is 1.32); 1.26% against the 26E's own BEMT table (the climb speed moved with
  the mass, nothing else did).

  climb case (pd.mission re-run through run_pd_with)           E Wh  t min  RoC top
  layer 1 as published (500 -> 1,500 m)                       542.3   9.25     1.84
    eta swapped (brief's letter), pd's power-available        542.4   9.25     1.84
    eta swapped + this module's WOT table                     542.1   9.23     1.84
  hot-and-high 1,500 -> 2,500 m ISA+35: layer 1               533.9   8.45     2.01
    this module                                               533.2   8.40     2.03
  arctic ISA-45, heaters on: layer 1                          542.7   9.33     1.76
    this module                                               542.8   9.33     1.77
  mountain 1,500 -> 2,500 m ISA: layer 1                      536.6   8.85     1.92
    this module                                               536.3   8.82     1.93
  climb energy 542.1 Wh against pd.MISSION['E_climb'] 542.3 (-0.0%); the 26E's own climb was
  1797 Wh to 3,200 m AGL. The climb is 3 m/s-capped in layer 1's loop where the power allows;
  here the top of the design climb gives 1.85 m/s WOT (rating).

================================================================================================
5. ON STATION — layer 1's bookkeeping with this module's efficiencies, and the full chain
================================================================================================
  construction                                                                         h   delta
  layer 1 as published (pd.T_ONSTATION: eta 0.7976, cited chain, pd power-avail.)    3.92   +0.00
  pd.mission with eta 0.8039 / 0.7036 swapped in (globals set and restored)         3.95   +0.03
    + this module's WOT table in place of pd26e.shaft_power_available (climb)       3.95   +0.03
  FULL CHAIN: that climb + this cruise P_el (BEMT prop, motor, ESC, 22P sag)        3.93   +0.01
    full chain, trimmed (sd.CD_TRIM_CRUISE 0.00249, R-SD-LE-8)                      3.75   -0.17
    full chain, LOW band (section pessimistic, losses +10%)                         3.73   -0.19
    full chain, HIGH band (section optimistic, losses -10%)                         4.03   +0.10
    full chain, EMCON-0 silent (74.2 W)                                             4.14   +0.22
    full chain, arctic ISA-45, heaters on (upper bound, env owns the cold)          4.32   +0.39
    full chain, hot-and-high station 2,500 m ISA+35                                 3.50   -0.43
    full chain, mountain station 2,500 m ISA                                        3.76   -0.16
    full chain, the 26E's station 3,200 m AGL (pd.MISSION_26E_ALT 2.52)             2.53   -1.39
  PUBLISHED: 3.93 h [3.73 .. 4.03] on the full chain at EMCON-2 NORMAL; 3.75 h trimmed (-10.9
  min; layer 2 priced -9.9 min on layer 1's chain). Layer 1's 3.92 h holds inside the parent's
  2.5% convergence tolerance (+0.24%). The eta band is worth 0.29 h; a measured map (26E
  R-PROP-1) collapses it.
  cross-check at the 26E's station with the EW fit: layer 1's pd.MISSION_26E_ALT gives 2.52 h at
  1175 W; the full chain 2.53 h at 1168 W (eta_prop 0.8023 at J 0.706 — back near the 26E's own
  point).

================================================================================================
6. LAUNCH ON THE 26E'S CATAPULT — WOT at the exit speed, EW-fit mass and drag
================================================================================================
  point                              V m/s    rho    rpm     J    T N  eta_p P_sh W I_q A  V_pk  eta_m e_esc P_el W T_w C  limiter
  corner 1,500 m ISA+35, 1.2 Vs      17.53  0.940   2649  0.49  102.8  0.675   2670  82.3  42.4  0.881 0.966   3260   127  rating
  design field 500 m ISA, 1.2 Vs     15.73  1.167   2380  0.49  103.2  0.676   2399  82.3  42.5  0.883 0.969   2927    84  rating
  sea level ISA, 1.2 Vs              15.35  1.225   2325  0.49  103.3  0.677   2343  82.3  42.5  0.881 0.969   2869    87  rating
  static WOT, SL ISA                  0.00  1.225   2515  0.00  154.9  0.000   2535  82.3  42.4  0.874 0.967   3123   138  rating
  static WOT, corner ISA+35           0.00  0.940   2876  0.00  154.0  0.000   2898  82.3  42.3  0.873 0.964   3569   192  rating
  the 26E's launch (live, SL, its mass) 15.37  1.225   2325  0.49  103.2  0.677   2343  82.3  42.3  0.881 0.969   2877    87  rating

                                                this module  layer 1 (pd)    delta
  thrust at exit, corner, N                         102.847       107.756   -4.908
  drag at exit, corner, N                            39.243        41.438   -2.194
  climb gradient at release, corner                   0.106         0.110   -0.005
  T/W at exit, corner                                 0.171         0.179   -0.008
  thrust at exit, design field, N                   103.187       108.307   -5.120
  climb gradient, design field                        0.107         0.112   -0.005
  static thrust SL, N                               154.860       134.537  +20.323
  gate pd.CAT_CLIMB_GATE 0.08: corner gradient 0.106 nominal (1.32x), worst over the parent's
  named band 0.106 (nominal; the LOW set's -2 deg pitch turns faster at the torque limit, so it
  is not the low side here) -> MET; limiter at the corner 'rating', bus current 74.0 A against
  the 80 A ESC class.
  UPSTREAM note: pd.LAUNCH_CORNER evaluates the drag at exit on the 26E polar (turret ON) and
  the shaft power on a motor scaled to 61.41 kg: D 41.44 N there, 39.24 N on the EW-fit polar
  (-2.19 N). The BEMT thrust at exit on the frozen pair is -4.9 N against layer 1's
  momentum-theory figure; both margins are conservative in layer 1.
  BEMT at J = 0 reads high by up to 10% against a thrust stand (the parent's ASSUMED band);
  static 155 N here is +0.0 N against the 26E's (the 22P pack sags less at WOT). 26E R-PROP-1
  stands.

================================================================================================
7. IS THE 26E'S PITCH STILL RIGHT AT 1,000 m? — the family's pitches on the FROZEN motor (R-PROP-LE-1)
================================================================================================
  prop              P/D  cr rpm     J  eta_cr  eta_m  P_el W      h  la T N   grad  tip M  verdict
  32x19.2 in 3-bl  0.60    2445  0.54   0.765  0.923    1096   3.78    85.1  0.076  0.377  fails a gate
  32x22.4 in 3-bl  0.70    2206  0.60   0.786  0.922    1071   3.87   103.0  0.106  0.367  ok
  32x25.6 in 3-bl  0.80    2020  0.65   0.798  0.920    1059   3.92   111.2  0.120  0.351  ok
  32x28.8 in 3-bl  0.90    1870  0.71   0.804  0.917    1055   3.93   102.8  0.106  0.322  THE 26E's (common part)
  32x32.0 in 3-bl  1.00    1748  0.76   0.806  0.913    1056   3.93    95.9  0.094  0.298  best of the others
  gates: cruise held below the modulation ceiling, launch gradient >= 0.08 at the corner; the
  station time is the full chain on the design climb. Threshold for an OPTION: 6 min (ASSUMED, a
  decision).
  The 26E's P/D 0.90 is the best of the family at the 26E-LE's point too (the next, 32x32.0 in
  3-bl, is -0.3 min): no option is opened; the prop stays a common part.

================================================================================================
8. TIP SPEED, TIP MACH, BLADE-PASSING FREQUENCY — for `sig` at the new cruise rpm
================================================================================================
  cruise: 1,870 rpm (26E 2,133), tip 81.6 m/s (M 0.244; 26E 93.0, M 0.285), BPF 93.5 Hz (26E
  106.6), shaft 837 W, disc loading 72.5 N/m^2.
  climb WOT at the station: 2,520 rpm, tip 108.7 m/s (M 0.325), BPF 126.0 Hz. Static WOT SL:
  2,515 rpm, tip 107.0 m/s (M 0.315) — the loudest state, on the rail. Highest tip Mach at any
  26E-LE WOT point 0.345 (26E 0.397; section model valid to M 0.5): the lower envelope never
  asks the thin-air rpm the 26E's corner did.
  a three-blade at M 0.24 is in the loading-noise regime (Gutin/Deming), as the 26E's; `sig`
  builds the acoustic signature at the lower station on these figures. The RF emission of the
  payload is not modelled (D7).

================================================================================================
9. THE COPPER AT THE LOWER CLIMB — fischer26e_install.motor_point, called at these points
================================================================================================
  case                                                        I_q A    rpm  T_amb  T_w C  verdict (limit 150 C)
  climb WOT 500 m ISA (first metres after release)             82.3   2402   11.8  111.2  MET
  climb WOT 1,500 m ISA (top of the design climb)              82.3   2520    5.2  108.2  MET
  climb WOT 1,500 m ISA+35 (hot-and-high field)                82.3   2673   40.2  156.6  EXCEEDED
  climb WOT 2,500 m ISA+35 (hot-and-high top)                  82.3   2810   33.8  154.9  EXCEEDED
  static WOT 1,500 m ISA+35 (on the rail)                      82.3   2876   40.2  162.8  EXCEEDED
  the 26E's own hottest install cases, live: static 'static on the rail, +50 C at sea level' at
  165.5 C (its rail dwell), climbing 'hot field, 500 m ISA+35' at 158.8 C. The 26E-LE's ISA
  climb is in denser, cooler air and the copper is cooler than the 26E's design climb; but its
  HOT corner is 1,500 m at ISA+35 = +40 C ambient, where the 26E's corner was 4,700 m at +19.4
  C: the lower station makes the hot-and-high climb a HOTTER case. Worst 26E-LE climb 'climb WOT
  1,500 m ISA+35 (hot-and-high f' at 156.6 C -> EXCEEDED on install26e's network (-2.2 C against
  the 26E's own hot-field climb, which install already derates: the 26E-LE's hot corner is the
  SAME class of case, not a new one — R-PROP-LE-5); worst static 'static WOT 1,500 m ISA+35 (on
  the rail)' 162.8 C -> EXCEEDED, as the 26E on its own rail (a dwell, install R-INSTALL-5). The
  dwell, the derate and the verdict remain install's; the 26E-LE `install` re-runs them.

================================================================================================
10. DELTA AGAINST THE 26E — 26E live from fischer26e_prop, 26E-LE, cause
================================================================================================
  quantity                             26E (frozen)     26E-LE     delta   cause
  cruise TAS, m/s                             20.05      17.90     -2.15   station, mass, polar (pd)
  cruise density, kg/m^3                       0.85       1.06     +0.21   1,000 m AGL
  cruise thrust = drag, N                     40.53      37.61     -2.92   EW-fit polar, denser air
  cruise rpm                                2132.68    1870.22   -262.46   lower J at lower V
  cruise J                                   0.6939     0.7063   +0.0125   
  cruise torque, Nm                            4.56       4.27     -0.29   
  cruise shaft power, W                     1018.36     837.22   -181.15   
  eta_prop cruise                            0.7977     0.8039   +0.0061   where on the eta-J map
  eta_motor cruise                           0.9226     0.9171   -0.0055   lower torque, lower rpm
  eta_ESC cruise                             0.9804     0.9811   +0.0007   lower bus current
  cruise bus current, A                       26.28      21.66     -4.62   
  cruise pack sag, V                           0.35       0.24     -0.11   12S22P: less R, less I
  P_el cruise incl. hotel, W                1258.15    1055.00   -203.15   full chain; hotel 124.5 vs 131
  P_el cruise, trimmed, W                   1258.15    1106.01   -152.14   + sd.CD_TRIM_CRUISE (LE only)
  eta_prop climb (mean of 3 alt.)            0.7039     0.7036   -0.0003   500-1,500 m vs 500-3,700 m
  climb energy, Wh                          1797.34     542.12  -1255.22   1,000 m AGL vs 3,200 m
  top-of-climb RoC, m/s                        1.96       1.85     -0.11   denser air, lighter
  launch thrust at exit, N                   103.20     103.25     +0.05   sea level, 1.2 Vs at the LE mass
  launch thrust at the corner, N              87.52     102.85    +15.33   26E: 4,700 m climb pt; LE: 1,500 m exi
  launch gradient at release (SL)             0.103      0.107    +0.004   EW-fit drag
  static thrust SL, N                        154.86     154.86     +0.00   22P pack sags less
  tip speed at cruise, m/s                    92.95      81.58    -11.37   for sig
  tip Mach at cruise                         0.2853     0.2439   -0.0414   warmer, slower
  BPF at cruise, Hz                          106.63      93.51    -13.12   for sig
  highest tip Mach at any WOT point          0.3966     0.3453   -0.0513   LE envelope tops at 2,500 m
  on station, h (full chain)                   1.60       3.93     +2.33   22P pack, 1,000 m AGL, EMCON-2
  propeller, in x in                          32.00      32.00     +0.00   COMMON PART (D5 spirit)
  motor torque scale kq                      2.0157     2.0157   +0.0000   COMMON PART

  MASS: the propeller and the motor are COMMON PARTS; this module replaces no row of
  pd.MASS_ITEMS. The parent's build-up against the 26E's 'motor + ESC + propeller + mount' row
  stands: prop 170.6 g (+0.4 g on pd26e.PROP_MASS), motor 1.572 kg (+0.1 g on pd26e.MOTOR_MASS);
  delta against the 26E-LE row: +0.0 g (basis '26E build-up (cited)').

================================================================================================
11. REQUIREMENTS ISSUED BY THIS MODULE (R-PROP-LE-n) — the 26E's R-PROP-1..9 stand on the common pair
================================================================================================
  R-PROP-LE-1   The 26E's 32x28.8 in 3-bl stays the common part: the best other pitch of the
               family (32x32.0 in 3-bl) buys -0.3 min against a 6 min threshold; no option is
               opened. Acceptance: the flight-test cruise (R-PROP-LE-3) within the band.
  R-PROP-LE-2   Climb-energy acceptance: the measured pack energy from release to 1,500 m at
               61.4 kg within 5% of 542 Wh (layer 1 flies 542); rate of climb at the top >= 1.66
               m/s (90% of 1.85).
  R-PROP-LE-3   Flight-test cruise at 17.9 m/s TAS, 1,500 m density, EMCON-2 NORMAL: pack power
               within 1033-1101 W (nominal 1055; trimmed 1106); bus current 21.1-22.7 A at 1,870
               +/- 94 rpm. Outside it the on-station time (3.93 h) is re-published.
  R-PROP-LE-4   Catapult release at the corner (1,500 m, ISA+35): thrust at 17.5 m/s >= 93 N on
               the stand (BEMT 103 N less the parent's 10% band), i.e. gradient >= 0.089 against
               the 0.08 gate; the 22P pack's sag at WOT 0.81 V measured within 20%.
  R-PROP-LE-5   Winding at the hot-and-high climb: `install` (26E-LE) re-runs its network at
               82.3 A / 2,673 rpm, +40 C ambient (this call: 157 C, EXCEEDED against 150; the
               26E's hot-field climb 159 C carries install's derate, which applies here
               unchanged); the rail dwell at 82.3 A static is its.

================================================================================================
UPSTREAM FINDING — fischer26ele_pd.py (layer 1), recorded, not edited
================================================================================================
  * pd.climb_energy and pd.launch_case-based LAUNCH_* call pd26e.shaft_power_available(V, rho,
  m) with m = pd.MTOW, so layer 1's climb and launch run on a motor at motor_power_factor(61.41
  kg) = 1.3190 x U11 instead of the FROZEN 1.32 (-0.08%): the motor is a common part and does
  not shrink with the derivative's mass. Negligible here; the frozen pair's own table is 2.1%
  off what layer 1 flies at the worst node.
  * pd.LAUNCH_CORNER['D'] = 41.44 N is the drag on the 26E polar (pd26e.launch_case, turret and
  Starlink ON); the EW-fit polar gives 39.24 N. LAUNCH_CORNER['grad'] 0.110 is conservative;
  BEMT on the frozen pair gives 0.106.
  * pd.P_CRUISE_W = 1057.5 W -> 1055.0 W on the full chain (-2.5 W): eta_prop 0.7976 (the 26E's
  cruise figure, carried unchanged) -> 0.8039 at J 0.706; the cited motor x ESC product 0.9044
  -> 0.8997. pd.T_ONSTATION 3.92 h -> 3.93 h (+0.24%); trimmed 3.75 h.
  * pd.MISSION['E_climb'] 542.3 Wh -> 542.1 Wh on the frozen pair's WOT table (-0.0%).
  * BRIEF-prop names pd26e.ETA_MOTOR_CRUISE / ETA_ESC_CRUISE; the layer-0 symbols are
  pd26e.ETA_M_CRUISE_CITED (0.9226) and pd26e.ETA_ESC_CRUISE_CITED (0.9803); fischer26e_prop
  exports ETA_MOTOR_CRUISE / ETA_ESC_CRUISE. Compared here against both.

  selfcheck: 208 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * OPTION_THRESHOLD_H 6 min of station time before a pitch of the same family is opened as an
  option
      a decision written as a decision; the prop is a common part (D5 spirit) and stays one here
  * the EW-fit cruise is flown at pd.V_CRUISE_DESIGN (layer 1's 1.3 Vs floor) and layer 1's
  cruise speed at each corner
      the full-chain sweep in section 3 says whether the minimum moves; it is reported, not
      adopted
  * the WOT table is tabulated at ISA against density and interpolated for the hot and cold days
      the parent's construction; temperature enters the BEMT only through Re and Mach, at the
      few-tenths level
  * the climb eta is the mean of the WOT points at 500, 1,000 and 1,500 m
      the parent's rule over its own climb band, applied to this one
  * the LOW/HIGH climb energies scale the climb eta by the cruise-eta band ratio
      the parent's band is defined on the cruise point; the climb is a small share of the pack
      here
  * everything the parent assumes: the Clark-Y section fit, the planform, the loss constants,
  the 3.3 V end-of-mission cell, the 10% static optimism, the modulation limit
      imported, not restated; fischer26e_prop's ASSUMPTIONS list and its R-PROP-1..9 stand on
      the common pair
  * install26e.motor_point's network (bell convection, anchored internal resistance, 0.60 wake
  fraction)
      the parent's thermal model called at these points; the 26E-LE `install` module owns the
      verdict

================================================================================================
NOT IN THIS MODULE
================================================================================================
  - the winding verdict, the derate and the rail dwell at the EW fit (install)
  - the acoustic signature at the lower station on the tip speed and BPF published here (sig)
  - the pack heater energy and the cell capacity at -40 C: the cold row above is an upper bound
  (env)
  - the composed on-station time with every layer-3 build-up (mass); the launcher at the corner
  in detail (ops)
  - the RF payload's radiating performance and employment (D7: the integrator's; it enters here
  as pd.HOTEL_W only)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
