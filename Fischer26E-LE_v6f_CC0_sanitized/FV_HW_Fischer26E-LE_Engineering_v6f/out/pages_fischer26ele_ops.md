<a id="fischer26ele-ops"></a>
<!-- page: /chapters/fischer26ele-operations.html | slug: fischer26ele-operations -->

```yaml
id: "F.LE-OPS"
title: Fischer 26E-LE — Operations (launcher, stand-off sortie, three-up, charging, recovery, hazards)
cluster: FISCHER26
source: /chapters/fischer26ele-operations.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.LE-MASS", "F.E-OPS"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Operations (launcher, stand-off sortie, three-up, charging, recovery, hazards)

*Source page:* `/chapters/fischer26ele-operations.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-OPS

*Summary:* The 26E's pneumatic launcher called at the EW mass (reservoir pressure, peak g, density-altitude ceilings, wind on the rail, crosswind heading rule), the stand-off sortie at 1,000 m AGL 3–5 km behind the FLOT (climb, transit, loiter turn, dead-stick glide and parachute drift against the FLOT), the three-up rotation with the forward-module question priced both ways, the charge of the 21P set, the airframes, pack sets, chargers, fuel and crews per 24 h, the recovery field for the EW canopy, and the ground hazards of the 21P set with the forward module in the nose. The radio-frequency content is a distance scale only. Every function is the 26E's (`fischer26e_ops.py`), called at the 26E-LE's numbers; the pack and the station time are the composed aircraft's (`fischer26ele_mass.py`: 12S21P, 3.35 h at zero radius). Computed by `fischer26ele_ops.py`; this page is generated from it.

> **KEY TAKEAWAY:** At the composed 62.69 kg (26E 61.57 kg) the corner needs **7.02 bar(g)** (26E 6.78) and peaks at **5.99 g** against the 6.0 g allowable, a margin of 0.012 g that a tailwind of **0.02 m/s** uses up, so the rail is pointed into the wind, and the g gate caps launch at **2,697 m** density altitude on a +35 K day (1,522 m field elevation). The sortie is where layer 1 is optimistic: its 3.92 h on station (22P, no trim) becomes 3.35 h for the composed aircraft (21P, trimmed) and **3.30 h** once the 54 Wh homeward cruise is paid, and the 3-up rotation that follows needs **6 airframes** (layer 1: 5), **9 pack sets**, **6 field chargers**, **2 × 10 kVA** and **69 L of petrol per 24 h** (26E 47 L), with 23.0 launches a day. Swapping BOTH modules (turnaround 20 min) is the only option that keeps the fleet that size: charging the 21P set in place ties an airframe up for 4.4 h and needs 12 airframes. Recovery is the 26E's (360 m field, V10 ≤ 5.1 m/s, deploy at 290 m AGL). The new hazard is the **forward module in the nose well next to the crew**: 3.3 MJ released in 50 s, 0.58 m to the escape level and 17× the nose compartment's volume in vent gas, so the compartment needs a **9 cm² vent** to keep the closure panel under its 212 Pa limit. Operations add **0.000 kg** to the aircraft. TRL 2: nothing here has been flown.

### 1. The launcher at the EW mass

The adopted rail is the 26E's: 3.0 m stroke, 200 mm bore, 212 L reservoir; exit speed is layer 1's 1.2 V_S at the field. Cylinder rating 10 bar(g), design line 8.0 bar(g).

| Field | h m | ΔT K | DA m | V_exit m/s | p₀ bar(g) | 26E p₀ | peak g | 26E peak g |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sea level, ISA | 0 | 0 | 0 | 15.51 | 5.426 | 5.246 | 4.663 | 4.585 |
| design field, ISA | 500 | 0 | 500 | 15.89 | 5.683 | 5.495 | 4.877 | 4.795 |
| corner: highest field, hot | 1500 | 35 | 2675 | 17.71 | 7.017 | 6.784 | 5.988 | 5.886 |

Where each launch gate fails (EW mass, adopted rail):

| Gate | std h m | std DA m | hot h m | hot DA m |
|---|---:|---:|---:|---:|
| peak g > CAT_G_MAX | 2,710 | 2,710 | 1,522 | 2,697 |
| reservoir > ISO 15552 rating | 6,057 | 6,057 | 4,883 | 6,052 |
| reservoir > design line | 3,982 | 3,982 | 2,799 | 3,972 |
| climb gradient < gate | 6,286 | 6,286 | 5,088 | 6,256 |

Wind on the rail at the corner (headwind credited at 50%, a tailwind in full):

| Mean headwind m/s | credit m/s | p₀ bar(g) | peak g | margin to 6.0 g |
|---:|---:|---:|---:|---:|
| -5.0 | -5.00 | 11.448 | 9.677 | -3.677 |
| +0.0 | +0.00 | 7.017 | 5.988 | +0.012 |
| +5.0 | +2.50 | 5.214 | 4.485 | +1.515 |
| +10.0 | +5.00 | 3.687 | 3.211 | +2.789 |

Crosswind: the fins' limit is 3.48 m/s at the sea-level exit speed (4.01 m/s at the corner) against the 8 m/s requirement: NOT met, as on the 26E. Heading rule (gust factor 1.5):

| Mean wind m/s | rail axis within, deg of the wind |
|---:|---:|
| 3.0 | ±50.6 |
| 5.0 | ±27.6 |
| 8.0 | ±16.8 |
| 10.0 | ±13.4 |

Latch: the weight stops holding the aircraft on the carriage above 8.55 m/s mean wind; at the 10 m/s ceiling the latch carries 222 N (334 N ultimate against 461 N). The corner peak is 5,521 N ultimate on the shoe against layer 2's 5,303 N: not covered.

### 2. The stand-off sortie

Station 1,500 m MSL, cruise 17.90 m/s at 1,125 W level (layer 1's polar at the composed 62.69 kg 1,079 W, 1,057 W at pd.MTOW, + layer 2's trim 46.6 W), **booked on the racetrack hold** at 1,134 W lap mean (legs 1,821 m, 20 deg turns at 1,194 W for 13.4% of the lap; the fallback orbit 1,194 W throughout); the launch site is 8 km behind it. The climb (9.3 min, 542 Wh) covers 9.8 km of track, more than the transit; the descent covers 4.8 km, so 3.2 km is cruised home at the best-range speed 20.23 m/s: 54 Wh. **Station time left: 3.30 h** (layer 1 3.92, after trim 3.76, composed aircraft 3.35).

| Wind aloft m/s | out-headwind E_tr Wh | station h | out-tailwind E_tr Wh | station h |
|---:|---:|---:|---:|---:|
| 0.0 | 54 | 3.30 | 54 | 3.30 |
| 5.0 | 49 | 3.30 | 100 | 3.26 |
| 10.0 | 134 | 3.23 | 191 | 3.18 |

Loiter turn at 17.90 m/s inside the 2 km band (stall margin allows 43.0° of bank):

| Bank ° | n g | radius m | period s | drift per orbit at 10 m/s, m | band used m | power W |
|---:|---:|---:|---:|---:|---:|---:|
| 15.0 | 1.035 | 122 | 43 | 428 | 672 | 1163 |
| 30.0 | 1.155 | 57 | 20 | 199 | 312 | 1300 |
| 43.0 | 1.368 | 35 | 12 | 123 | 193 | 1581 |

Dead stick from 1,000 m AGL: 16.2 km still air at L/D 16.2 (47.7 km reproduces `pd26e.glide()` on the 26E's inputs, +0.1%). Glide away from the FLOT; an emergency canopy at the station drifts to the FLOT at V10 = 8.8 m/s.

| V10 m/s | wind aloft m/s | glide away km | lands behind FLOT km | canopy drift km | canopy lands, km behind FLOT |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.0 | 16.2 | 19.2 | 0.00 | +3.00 |
| 3.0 | 5.8 | 11.5 | 14.5 | 1.03 | +1.97 |
| 5.0 | 9.7 | 8.8 | 11.8 | 1.71 | +1.29 |
| 8.0 | 15.5 | 5.6 | 8.6 | 2.74 | +0.26 |
| 10.0 | 19.3 | 4.2 | 7.2 | 3.42 | -0.42 |

### 3. The three-up rotation, the forward module, charging and the day

Launch every 1.04 h → 23.0 sorties per 24 h. Pack (composed): 12S21P = 18P main + 3P forward module, 4,935 Wh usable; 4,487 Wh per sortie (3,846 + 641). Modules are paralleled matched to 70 mV per cell. Timeline of option A2:

| Phase | min | holds |
|---|---:|---|
| pre-flight: pack in, rail loaded, checks, umbilical | 15.0 | aircraft+pack |
| launch: run-up, rail, first turn | 1.0 | aircraft+pack |
| climb to station (covers the transit) | 9.3 | aircraft+pack |
| ON STATION | 197.9 | aircraft+pack |
| homeward cruise at best-range speed | 2.6 | aircraft+pack |
| glide-down (layer 1's 4 m/s descent) | 4.2 | aircraft+pack |
| under canopy from the deployment height | 1.0 | aircraft+pack |
| retrieval: safe cutters, collapse, drive back | 20.0 | aircraft+pack |
| post-landing: download, safe, power down | 5.0 | aircraft+pack |
| turnaround (option) | 20.0 | aircraft |

| Option | what | charger kW | turn min | cycle h | airframes | sets | chargers | main charge h | fwd charge h | person-min |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | swap both modules, one technician | 1.5 | 28.3 | 4.74 | 7 | 9 | 6 | 3.34 | 1.73 | 188 |
| A2 | swap both modules, two technicians | 1.5 | 20.0 | 4.60 | 6 | 9 | 6 | 3.34 | 1.73 | 188 |
| B | swap main, charge the forward module in place | 1.5 | 123.6 | 6.32 | 9 | 9 | 6 | 3.34 | 1.73 | 180 |
| C | charge the whole 21P set in place | 1.5 | 263.8 | 8.66 | 12 | 12 | 5 | 3.34 | 1.73 | 180 |
| A2/3kW | as A2 with the bigger charger | 3.0 | 20.0 | 4.60 | 6 | 7 | 4 | 1.73 | 1.73 | 188 |
| C/3kW | as C with the bigger charger | 3.0 | 146.9 | 6.71 | 9 | 9 | 3 | 1.73 | 1.73 | 180 |

Adopted: **A2** on the field charger. Ground energy per 24 h, AC at the generator:

| Load | kWh |
|---|---:|
| pack charging (AC, both modules) | 113.82 |
| pre-flight on the umbilical (SDR core, no cool-down) | 0.46 |
| rail compressor | 1.13 |
| ground control station, 24 h | 9.60 |
| **Total** | **125.01** |

Fuel 68.8 L per 24 h (2.99 L per sortie), peak ground load 11.76 kW → 2 × 10.0 kVA. Crew 9 per shift, 27 per 24 h. Launches: 3.83 per airframe per day, 1,399 per airframe-year (R-SD-LE-6).

### 4. Recovery operations

Canopy at the EW mass: 62.73 kg under 60.71 m². Re-flown with rec's frozen reefing schedule the height lost is 201 m level and 306 m in a V_D upset: deploy at **290 m AGL**, upset floor 413 m AGL.

| V10 m/s | descent s | drift m | R95 m | field side m |
|---:|---:|---:|---:|---:|
| 0.0 | 59.9 | 0 | 153.8 | 336 |
| 2.0 | 59.9 | 168 | 154.9 | 340 |
| 4.0 | 59.9 | 336 | 158.0 | 347 |
| 6.0 | 59.9 | 504 | 163.0 | 358 |
| 8.0 | 59.9 | 672 | 169.8 | 373 |
| 10.0 | 59.9 | 841 | 178.2 | 391 |

Site: **360 m square**, wind limit **V10 ≤ 5.05 m/s**. On the ground the canopy drags the 62.7 kg aircraft above V10 = 13.5 m/s; one person holds it to 13.6 m/s. Gimbals stow in 1.30 s (az aft, el 0); the keep-out until stowed and unpowered is the 0.33 m sweep disc.

### 5. Hazards

| Case | cells | heat MJ | burn s | mean kW | r ignition m | r escape m | r continuous m |
|---|---:|---:|---:|---:|---:|---:|---:|
| 21P set (both modules) | 252 | 23.22 | 350 | 66.4 | 0.36 | 0.58 | 1.00 |
| main module 18P | 216 | 19.91 | 300 | 66.4 | 0.36 | 0.58 | 1.00 |
| forward module 3P | 36 | 3.32 | 50 | 66.4 | 0.36 | 0.58 | 1.00 |

The mean power belongs to the cell, so the distances stay the 26E's; the duration and the heat grow. The forward module vents 346 L of gas into a compartment of at most 21 L: the vent must be ≥ 9 cm² (R-ops-LE-10). Storage: ≤ 8 sets per group, 0.91 m apart, at 30% state of charge; quarantine ring 5 m for 60 min.

Radio-frequency off-distance is a distance scale only: r = 0.199 m × √(P_emit in W), from the 2 W/m² general-public reference level (ICNIRP 1998, CITED), applied to the emitted power the integrator cites. The reference row (one mast at F.7A's 10 W, 0.63 m) is a floor, not the crew distance. The transmit inhibit is `pay`'s hardware.

### 6. What operations change in the aircraft

| pd.MASS_ITEMS row | kg | pd.MASS_BASIS | ops delta kg |
|---|---:|---|---:|
| harness | 2.130 | 26E build-up (cited) | +0.000 |
| catapult shoe | 0.250 | 26E layer-1 estimate | +0.000 |
| turret-well closure panel | 0.250 | layer-1 estimate (this file) | +0.000 |

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| reservoir pressure, corner, bar(g) | 6.784 | 7.017 | +0.233 | mass 61.57 -> 62.69 |
| reservoir pressure, design field, bar(g) | 5.495 | 5.683 | +0.189 | mass |
| reservoir pressure, sea level, bar(g) | 5.246 | 5.426 | +0.180 | mass |
| peak rail g, corner | 5.886 | 5.988 | +0.102 | mass |
| g margin to CAT_G_MAX, corner, g | 0.114 | 0.012 | -0.102 | mass |
| DA ceiling, g gate, standard day, m | 2,887 | 2,710 | -177.13 | mass |
| DA ceiling, g gate, +35 K day, m | 2,874 | 2,697 | -176.88 | mass |
| launch limit, hot-day field elev, m | 1,699 | 1,522 | -177.22 | mass |
| max tailwind at the corner, m/s | 0.178 | 0.019 | -0.158 | mass |
| crosswind limit at the corner, m/s | 3.976 | 4.012 | +0.036 | V_exit |
| latch hold-down at the ceiling, N | 233.3 | 222.5 | -10.78 | mass |
| station time per sortie, h (26E: req) | 1.500 | 3.299 | +1.799 | 21P, 1,000 m AGL |
| energy drawn per sortie, Wh | 3,717 | 4,487 | +769.49 | 21P pack |
| dead-stick glide range, km | 47.68 | 16.19 | -31.49 | station height |
| launch interval, h | 1.333 | 1.044 | -0.289 | 3-up, 3.30 h |
| sorties per 24 h | 18.00 | 22.99 | +4.990 | 3-up |
| aircraft cycle, h | 3.380 | 4.599 | +1.219 | longer sortie |
| turnaround, min | 20.00 | 20.00 | +0.000 | fwd module swap |
| airframes | 4 | 6 | +2 | 3-up, cycle |
| pack sets | 6 | 9 | +3 | set cycle, charge |
| charge time, main / pack, h | 3.229 | 3.340 | +0.112 | 18P, 3,846 Wh |
| chargers (field class) | 3 | 6 | +3 | 2 jobs / sortie |
| ground energy per 24 h, kWh | 85.66 | 125.0 | +39.35 | charge, no cryo |
| fuel per 24 h, L | 47.11 | 68.76 | +21.64 | charge energy |
| generator capacity, kVA | 10.00 | 20.00 | +10.00 | chargers |
| crew per 24 h | 15 | 27 | +12 | 3 up, labour |
| recovery field side, m | 360.0 | 360.0 | +0.000 | canopy, mass |
| recovery wind limit V10, m/s | 5.000 | 5.054 | +0.054 | sink |
| nominal deployment height, m AGL | 290.0 | 290.0 | +0.000 | rec schedule |
| upset floor, m AGL | 411.0 | 412.6 | +1.607 | rec schedule |
| runaway heat, full pack, MJ | 19.91 | 23.22 | +3.318 | 252 cells |
| runaway burn time, s | 300.0 | 350.0 | +50.00 | 252 cells |
| escape distance, m | 0.581 | 0.581 | -0.000 | per-cell power |
| umbilical delta on harness row, kg | 0.000 | 0.000 | +0.000 | kept row |

### 8. Requirements issued (R-ops-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-ops-LE-1** | Launcher: reservoir set per field from the table (corner 7.02 bar(g) for 17.71 m/s exit, <= the 8.0 bar design line); measured peak carriage g <= 6.0 g at the corner (computed 5.988 g, margin +0.012 g). Acceptance: instrumented launch at the corner within 3 % of the computed g. |
| **R-ops-LE-2** | Wind on the rail: head into the wind; the mean TAILWIND component never exceeds 0.02 m/s at the corner (1.83 m/s at the design field); crosswind limit 3.48 m/s at sea level (4.01 at the corner), so the rail axis is within the heading table's angle of the mean wind (+/- 28 deg at 5 m/s). |
| **R-ops-LE-3** | Density-altitude ceiling for launch: 2,710 m standard day, 2,697 m on a +35 K day (1,522 m field elevation); no launch above either. Acceptance: the g gate holds at the ceiling on a pressure-instrumented rail. |
| **R-ops-LE-4** | Stand-off sortie: plan 3.30 h on station (calm; 3.18 h in 10 m/s); climb covers the 8 km transit; hold the band at wind below 18 m/s; on a lost-power event glide directly away from the FLOT (16.2 km still air; reaches the site below 10.9 m/s headwind); never deploy at the station above V10 8.8 m/s toward the FLOT. |
| **R-ops-LE-5** | Modules are paralleled only matched to 70 mV per cell (0.84 V on the pack); each module's BMS read before it is seated. `pay`/`sys` carry the read-back. |
| **R-ops-LE-6** | Rotation for 3-up 24 h cover (option A2, 20 min turn): 6 airframes, 9 21P pack sets, 6 x 1.5 kW chargers, 2 x 10 kVA, 69 L petrol per 24 h, 27 crew per 24 h. Charging in place needs 12 airframes and is not adopted. |
| **R-ops-LE-7** | Recovery site 360 m square, V10 <= 5.1 m/s, deployment >= 290 m AGL level, 413 m AGL upset floor, 10 m clearance to obstacles. |
| **R-ops-LE-8** | After landing: both gimbals stowed (1.3 s) and the slew supply off before anyone is within 0.33 m of a pylon; approach from upwind to the tail side, never the nose side; one person holds the canopy below 14 m/s, two above. |
| **R-ops-LE-9** | Forward module: nobody within 1.0 m of the nose until the post-landing check reads its voltage and temperature; a landing above 6 g or any fault goes to the 5 m ring for 60 min. |
| **R-ops-LE-10** | Nose-compartment vent >= 9 cm^2 outboard and aft, holding the closure panel below its 212 Pa limit at 15 L/s of hot gas. Acceptance: blow-down test at that flow with the panel's pressure read. |
| **R-ops-LE-11** | Radio-frequency off-distance: r = 0.199 m x sqrt(P_emit in W) from the CITED emitted power the integrator supplies; a floor of 0.63 m (one mast at F.7A's 10 W) is not the crew distance. Transmit inhibited on shoe and rail (weight-on-shoe + crew key: `pay`). |
| **R-ops-LE-12** | Storage and transport: groups of <= 8 sets, 0.91 m apart, 30% state of charge, in a vented box (a set vents 12x the LFL of a 3 m^3 box). |
| **R-ops-LE-13** | Launch count for R-SD-LE-6: 23.0 per day for the fleet, 3.83 per airframe per day (1,399 per airframe-year); peak g spectrum 4.66 to 5.99 g by field. `install` fatigues the tray on it. |
| **R-ops-LE-14** | Propeller keep-out 19 m within +/-15 deg of the disc plane at run-up (the frame's, unchanged); cutter stock 966 for 7 days. |

### 9. Findings

| Id | Parent symbol | What it binds | What was done |
|---|---|---|---|
| P-1 | `fischer26e_ops.launch_limits, _g_margin, _p_margin, _grad_margin` | call launch_on / launch_point at the module's MTOW | launch_limits_le(dT, m) on ops26e._bisect_h and launch_on(m=) |
| P-2 | `fischer26e_ops.hold_down, W_UPLIFT_ZERO, HOLD_DOWN_N` | MTOW | hold_down_le(W, m=) |
| P-3 | `fischer26e_ops.dispersion, field_needed, wind_limit_for_field, descent, canopy_ground_drag` | M_SUSP, S_O, D_O, D_P, H_DEPLOY, X_LINE_STRETCH | dispersion_le / field_needed_le / canopy_ground_drag_le with overrides |
| P-4 | `fischer26e_rec.fly_schedule` | the 26E canopy's STAGES and DELAYS (absolute drag areas) | called at the EW mass and canopy with those stages; rec's design_schedule would regenerate them (the stage fit is for 60.92 m^2) |
| P-5 | `fischer26e_ops.charge` | pd.PACK['P'] (the 26E's 18 strings) | charge_le(E, P_ch, P_str) |
| P-6 | `fischer26e_ops.sortie_energy, timeline, day_energy and the fleet block` | pd26e.MISSION['E_use'], T_ONSTATION_REQ, the cryocooler cool-down, import-time results | E_SORTIE_WH from mass.E_USABLE_COMPOSED, timeline_le, fleet_case, rotation() |
| P-7 | `fischer26e_ops.transit_power, best_range_speed, station_after_transit, radius_for_station` | pd26e's polar, RHO_CR/MU_CR at 3,700 m and the 26E's E_STATION_AVAIL | p_level_w, best_range_speed, sortie_case |
| P-8 | `fischer26e_rec.sink_speed / descend` | CDS_AIRCRAFT (the 26E polar's drag area) | CDS_AIRCRAFT_LE scaled by the EW polar's C_D0; rec.descend itself still uses the 26E's |
| P-9 | `fischer26e_ops.E_TR_KJ, Q_TR_KW, R_IGNITE, R_ESCAPE, R_CONTINUOUS, GAS_PACK_L` | pd.E_NOMINAL_WH, pd.PACK['n'] | TR_CASES per cell count, radiant_distance(q, Q_kw=) called per case |

| Id | Layer 1-2 symbol | Published | This module | Note |
|---|---|---|---|---|
| U-1 | `pd.T_ONSTATION` | 3.92 h | 3.30 h | Layer 1 takes zero radius, no trim drag and its 22P fit: sd.DT_TRIM_H -9.9 min, the composed aircraft (21P, 3.38 h at zero radius, 3.35 h booked on the racetrack) and the 54 Wh homeward cruise are not in it |
| U-2 | `pd.FLEET['n']` | 5 airframes | 6 airframes | cycle 5.33 h vs 4.60 h; no availability; recharge 1.0 h ASSUMED vs a 3.34 h charge of the main module (the turn is the module swap, 20 min) |
| U-3 | `pd.peak_rail_g at sea level` | 4.639 g | 4.663 g | Layer 1's peak/mean rule is -0.5% low at sea level; at the corner 5.989 vs 5.988 g agree |
| U-4 | `sd.XWIND_MET` | False | limit 3.48 m/s vs 8 | The fins' crosswind requirement is NOT met, as on the 26E: the rail heading rule of R-ops-LE-2 is the mitigation |
| U-5 | `sd.M_FWD_TRAY vs pd 'forward pack module'` | 3.42 kg module | 4.27 kg tray | Layer 2 hangs the module AND the SDR core on one tray; a per-sortie module swap handles the core's coax unless `install` splits it |
| U-6 | `pd26e.glide() (26E)` | 47.7 km | 16.2 km | Its default height is the 26E's 3,200 m AGL; layer 1 publishes no dead-stick range at the 1,000 m station |

### Listing

```

================================================================================================
1. THE LAUNCHER AT THE EW MASS — the parent's adopted rail, mass 62.69 kg composed (26E 61.57)
================================================================================================
  Adopted rail (frozen hardware): stroke 3.0 m, bore 200 mm, reservoir 212.3 L, carriage 9.24
  kg, rail 10 deg. Cylinder rating 10 bar(g) (ISO 15552), design line 8.0 bar(g). Exit speed is
  layer 1's 1.2 V_S at the field.
  field                         h m dT K  DA m V_exit p0 bar(g)  n_pk g rule g 26E bar  26E g
  sea level, ISA                  0    0     0  15.51     5.426   4.663  4.639   5.246  4.585
  design field, ISA             500    0   500  15.89     5.683   4.877  4.859   5.495  4.795
  corner: highest field, hot   1500   35  2675  17.71     7.017   5.988  5.989   6.784  5.886
  Reservoir pressure for the corner's exit speed 17.71 m/s (layer 1's exit rule at the composed
  62.69 kg): 7.017 bar(g) = 70% of the cylinder rating, 88% of the design line. Peak g 5.988
  against the 6.0 g gimbal/pack allowable: margin +0.012 g (layer 1's peak-to-mean rule gives
  5.989; the stroke integration is the authority). Stored energy at the corner charge 126.3 kJ,
  Brode 372.5 kJ.

  GATES — where each launch limit fails (EW mass, adopted rail)
  gate                              std h m  std DA m  +35 K h m  hot DA m
  peak g > CAT_G_MAX                   2710      2710       1522      2697
  reservoir > ISO 15552 rating         6057      6057       4883      6052
  reservoir > design line              3982      3982       2799      3972
  climb gradient < gate                6286      6286       5088      6256
  DENSITY-ALTITUDE CEILING (tightest gate): 2,710 m on a standard day (peak g > CAT_G_MAX),
  2,697 m on a +35 K day (peak g > CAT_G_MAX), i.e. a field at 1,522 m elevation that day; the
  26E's own: 2,887 m (g, standard), 1,699 m field (hot). The stated field envelope tops at 1,500
  m: inside the hot-day launch limit.

  WIND ON THE RAIL at the corner (headwind credited at 50% of the mean; a tailwind in full)
   mean headwind m/s  credit m/s  p0 bar(g)   n_pk g  g margin
                -5.0       -5.00     11.448    9.677    -3.677
                 0.0        0.00      7.017    5.988     0.012
                 5.0        2.50      5.214    4.485     1.515
                10.0        5.00      3.687    3.211     2.789
  Largest TAILWIND component the rail accepts (g and the design line both held): 0.02 m/s at the
  corner, 1.83 m/s at the design field. The launch heading is chosen into the wind, not for
  convenience (R-ops-LE-2).

  CROSSWIND. The fins' rudder limit is 3.48 m/s at the sea-level exit speed 15.35 m/s (4.01 m/s
  at the corner's 17.71 m/s) against the 8 m/s requirement: NOT MET, as on the 26E; with the
  parent's gust factor 1.5 the mean crosswind is 2.32 m/s. Heading rule: rail axis within
    mean wind  3.0 m/s -> +/-  50.6 deg of the wind
    mean wind  5.0 m/s -> +/-  27.6 deg of the wind
    mean wind  8.0 m/s -> +/-  16.8 deg of the wind
    mean wind 10.0 m/s -> +/-  13.4 deg of the wind

  SHOE AND LATCH. Hold-down: the weight stops holding the aircraft on the carriage above a 8.55
  m/s mean wind (gust x1.5, C_Lmax 1.35); at the 10 m/s ceiling the latch carries 222 N = 334 N
  ultimate against joint 4b's side/vertical case 461 N: inside it. Forward: the corner peak
  5.988 g = 5,521 N ultimate against layer 2's 5,303 N (+4.11%): NOT covered: sd re-sizes.

  g SPECTRUM (peak rail g per launch, EW mass, field elevation / day): 0 m std 4.66; 500 m std
  4.88; 1,000 m std 5.10; 1,500 m std 5.35; 0 m +35 K 5.20; 500 m +35 K 5.44; 1,000 m +35 K
  5.71; 1,500 m +35 K 5.99. The g gate's field limit falls with the day's temperature: dT +0 K
  2,710 m; dT +15 K 2,179 m; dT +35 K 1,522 m.

================================================================================================
2. STAND-OFF GEOMETRY AND THE SORTIE — transit, loiter, dead stick, drift
================================================================================================
  Station 1,500 m MSL, rho 1.0581 kg/m^3, stall 13.91 m/s, cruise 17.90 m/s TAS at 1079 W level
  (layer 1's polar at the composed 62.69 kg; 1057 W at pd.MTOW) + 46.6 W trim (layer 2) = 1125
  W; BOOKED on the racetrack hold (legs 1,821 m, turns 90 m at 20 deg, 13.4% of the calm lap
  turning at 1194 W): lap mean 1134 W. The fallback orbit would be 1194 W throughout.
  Launch/recovery site 8 km behind the station (11-13 km behind the FLOT). Best-range speed
  20.23 m/s at 1242 W (hotel included).

  CLIMB 500 -> 1,500 m: 9.3 min, 542 Wh (layer 1), flown at 17.64 m/s -> 9.8 km of track
    The climb covers MORE than the 8 km transit: outbound cruise 0.0 km; the climb is finished
    on station in orbit.
  DESCENT 1,000 m at 4 m/s: 4.2 min, 8.6 Wh (layer 1), at 19.30 m/s -> 4.8 km of track
    Homeward cruise 3.2 km at 20.23 m/s = 2.6 min, 54 Wh: the transit energy layer 1 does not
    carry.
  STATION TIME THAT IS LEFT: layer 1 publishes 3.92 h (zero radius, no trim drag, 22P); layer
  2's trim drag (+46.6 W) takes it to 3.76 h; the composed aircraft (fischer26ele_mass: 21P, its
  mass, trim and hotel) flies 3.376 h level and 3.346 h booked on the racetrack (1.8 min for the
  turns), i.e. 3,796 Wh at this file's lap-mean 1,134 W; this file's transit takes the Wh above:
  3.30 h calm, 3.18 h in the worst wind case below (UPSTREAM FINDING U-1). On the fallback orbit
  the whole station would be 3.13 h after the transit.

  WIND AND THE TRANSIT (wind W aloft; outbound leg headwind / tailwind)
    W m/s  out headwind: E_tr Wh  station h  out tailwind: E_tr Wh  station h
      0.0                     54       3.30                     54       3.30
      5.0                     49       3.30                    100       3.26
     10.0                    134       3.23                    191       3.18
  Station keeping ends where the wind equals the airspeed: 17.9 m/s at the cruise point (a
  faster speed costs power the pack rate does not hold for hours); the ground speed against W =
  10 m/s is 7.9 m/s.

  LOITER TURN at 17.90 m/s in the 2 km band (stall margin: 43.0 deg; structure: 77.3 deg)
   bank deg    n g     R m    T s drift/orbit @10 m/s  band used m     P W
       15.0  1.035     122     43                 428          672    1163
       30.0  1.155      57     20                 199          312    1300
       43.0  1.368      35     12                 123          193    1581
  Every orbit above fits the 2,000 m band with its drift: yes. The orbit is the FALLBACK
  pattern: the station is held on a racetrack with its legs ALONG the wind (mass section 5b,
  wind section 1b, modes state 4) — wings-level legs of 1,821 m, 20 deg turns of 15.8 s; the pad
  under the gimbals sees no commanded roll and no turn yaw on the legs, and the lap costs 9 W
  against level flight where the orbit costs 69 W.

  DEAD STICK from 1,000 m AGL: still-air glide 16.2 km at L/D 16.2 (19.3 m/s). pd26e.glide()
  gives 47.7 km for the 26E at ITS station; this wrapper on the 26E's own inputs gives 47.7 km
  (+0.1%).
   V10 m/s wind aloft  glide away km  lands behind FLOT km  chute drift km  chute lands km
       0.0        0.0           16.2                  19.2            0.00            3.00
       3.0        5.8           11.5                  14.5            1.03            1.97
       5.0        9.7            8.8                  11.8            1.71            1.29
       8.0       15.5            5.6                   8.6            2.74            0.26
      10.0       19.3            4.2                   7.2            3.42           -0.42
  Rule: on a lost-power event glide DIRECTLY AWAY from the FLOT (reciprocal of the FLOT
  bearing), landing 3 km plus the glide behind it from the near edge; the glide reaches the
  launch site up to a 10.9 m/s headwind aloft. A canopy deployed AT the station drifts to the
  FLOT from the near edge at V10 = 8.8 m/s toward it: the nominal recovery glides down to the
  deployment height first and deploys over the rear (the drift column is the cost of not doing
  so).

================================================================================================
3. THE THREE-UP ROTATION, THE FORWARD-MODULE QUESTION, CHARGING AND THE DAY
================================================================================================
  Layer 1 holds 3 aircraft up at all times: launch interval = (station time - handover) / 3.
  Station time here is the 3.30 h LEFT after trim and transit (section 2), handover 10 min (the
  parent's): 1.04 h between launches, 23.0 sorties per 24 h. Layer 1's pd.FLEET: cycle 5.33 h,
  4.07 airframes -> 5 (recharge 1.0 h ASSUMED there, no availability, transit time without
  transit energy: UPSTREAM FINDING U-2).

  PACK: 12S21P = 18P main + 3P forward module; 4,487 Wh drawn per sortie (= 4,935 Wh usable / (1
  + 0.10): main 3,846 Wh, forward 641 Wh). Module resistance: main 13.3 mohm, forward 80.0 mohm;
  the forward module is 36 A continuous. Paralleling two modules inside 25% of that needs them
  matched to 0.84 V = 70 mV per cell (R-ops-LE-5).

  TIMELINE of the adopted option (A2: swap both modules, two technicians)
  phase                                                         min  cum h  holds
  pre-flight: pack in, rail loaded, checks, umbilical          15.0   0.25  aircraft+pack
  launch: run-up, rail, first turn                              1.0   0.27  aircraft+pack
  climb to station (covers the transit)                         9.3   0.42  aircraft+pack
  ON STATION                                                  197.9   3.72  aircraft+pack
  homeward cruise at best-range speed                           2.6   3.76  aircraft+pack
  glide-down (layer 1's 4 m/s descent)                          4.2   3.83  aircraft+pack
  under canopy from the deployment height                       1.0   3.85  aircraft+pack
  retrieval: safe cutters, collapse, drive back                20.0   4.18  aircraft+pack
  post-landing: download, safe, power down                      5.0   4.27  aircraft+pack
  turnaround (option)                                          20.0   4.60  aircraft

  THE FORWARD MODULE: out and in = 2 x 8 fasteners x 20 s + 120 s module + 60 s check = 8.3 min
  (ASSUMED) beside the parent's 20 min turnaround. The 4.27 kg tray carries the SDR core with
  the module (layer 2): each swap disturbs its coax unless `install` splits it (1,399 mating
  cycles per airframe-year at this tempo).
  option   charger turn min cycle h airframes  sets chargers  main h  fwd h person-min
  A           1.5k     28.3    4.74         7     9        6    3.34   1.73        188
  A2          1.5k     20.0    4.60         6     9        6    3.34   1.73        188
  B           1.5k    123.6    6.32         9     9        6    3.34   1.73        180
  C           1.5k    263.8    8.66        12    12        5    3.34   1.73        180
  A2/3kW      3.0k     20.0    4.60         6     7        4    1.73   1.73        188
  C/3kW       3.0k    146.9    6.71         9     9        3    1.73   1.73        180
    A       swap both modules, one technician
    A2      swap both modules, two technicians
    B       swap main, charge the forward module in place
    C       charge the whole 21P set in place
    A2/3kW  as A2 with the bigger charger
    C/3kW   as C with the bigger charger
  Charge current per module is the smaller of 0.5 C on its strings and the charger's power at
  50.4 V; the 18P main module needs 57.6 A (2.90 kW) to be cell-limited, so the field 1.5 kW
  charger is charger-limited on it (3.34 h) and cell-limited on the forward module (1.73 h at
  9.6 A).
  ADOPTED: option A2 on the field charger (fewest airframes, then sets, then chargers): 6
  airframes (4.41 committed at 75%), 9 21P pack sets (7.76 committed at 90%, set cycle 8.11 h),
  6 x 1.5 kW chargers. Charging in place ties each airframe up for 4.40 h and needs 12
  airframes; swapping only the main module waits on the forward module's 1.73 h.

  GROUND ENERGY PER DAY (AC at the generator; 23.0 sorties, 4.95 kWh AC per sortie)
    pack charging (AC, both modules)                              113.82 kWh
    pre-flight on the umbilical (SDR core, no cool-down)            0.46 kWh
    rail compressor                                                 1.13 kWh
    ground control station, 24 h                                    9.60 kWh
    TOTAL                                                         125.01 kWh
  FUEL: 0.55 L/kWh -> 68.8 L per 24 h = 2.99 L per sortie (3.4 cans); peak load 11.76 kW -> 2 x
  10.0 kVA sets at <= 80% load (no single set in the list holds it; the parent's 3 chargers
  fitted one).
  RAIL AIR at the design field: 430 L free air per launch, 49 Wh, 2.1 min at 200 L/min
  CREW: 188 person-min of ground work per sortie x 23.0 = 72 person-h/day at 70% on task -> 13
  ground crew over 3 shifts (5 per shift) + 4 at the ground station per shift = 9 per shift, 27
  per day.
  LAUNCHES: 23.0 per day for the fleet = 3.83 per airframe per day (cycle ceiling 5.22), 1,399
  per airframe-year at this tempo; 138 reefing cutters and 23.0 canopy repacks per day
  (R-SD-LE-6).

================================================================================================
4. RECOVERY OPERATIONS — field, wind limit, 63 kg on the ground, gimbals stowed
================================================================================================
  Canopy at the EW mass: 62.73 kg under a 60.71 m^2 (8.79 m) canopy (26E 61.62 kg, 60.92 m^2).
  rec's schedule (the frozen reefing stages) re-flown at the EW inputs: level at V_C height lost
  201 m (26E 200), V_D upset 306 m (305); with rec's margin: H_MIN_CRUISE 282 m, H_MIN_UPSET 413
  m (411), nominal deployment 290 m AGL (290). Design sink 5.05 m/s (rec 5.00; the airframe's
  drag area under canopy scaled by the EW polar's C_D0, 0.104 vs 0.119 m^2): bag-first landing
  wind limit 5.05 m/s at 10 m.

   V10 m/s    t s  drift m  sigma m   R95 m  drag m  field m  v_td m/s
       0.0   59.9        0     62.8   153.8     0.0      336      4.81
       2.0   59.9      168     63.3   154.9     1.2      340      4.81
       4.0   59.9      336     64.5   158.0     2.4      347      4.81
       6.0   59.9      504     66.6   163.0     3.6      358      4.81
       8.0   59.9      672     69.4   169.8     4.8      373      4.81
      10.0   59.9      841     72.8   178.2     6.0      391      4.81
  SITE: a 360 m square (13.0 ha) holds the 95 % touchdown circle, the canopy downwind and 10 m
  of clearance up to the bag-first limit; calm-day need 336 m (26E field 360 m, calm 340 m).
  BINDING WIND LIMIT in it: V10 <= 5.05 m/s (26E 5.00); rec's footprint radius there 450 m
  (drift plus the 25 m flown to line stretch). Every sortie spends 2.8 min below the upset floor
  (413 m AGL): launch and recovery areas are ground-risk areas for an unrecovered impact too.

  63 KG ON THE GROUND IN WIND. Mass 62.69 kg (composed) slides on grass at mu 0.40 under 246 N;
  the canopy re-inflating as a sail (C_D 0.40 on 60.7 m^2, ASSUMED by the parent) drags it above
  V10 = 13.5 m/s. One crew member (250 N) holds the canopy to 13.6 m/s, two to 19.3 m/s, against
  a recovery limit of 5.1 m/s: both above it. Approach from upwind and collapse by a skirt line,
  never the riser; the release fires 3 s after touchdown, and the aircraft is NOT approached on
  the nose side (R-ops-LE-8).

  GIMBALS STOWED FIRST (R-SD-LE-11). Stow = az aft, el 0: a half turn at 3 rad/s peak plus the
  250 ms ramp = 1.30 s; the descent from 290 m is 60 s (46x) and command to line stretch 1.53 s
  (1.18x): the stow is complete under canopy but before line stretch; an unstowed mast at el -45
  deg reaches 69 mm below the belly. On the ground the crew do not approach until the telemetry
  shows both gimbals stowed AND the slew supply off (the 5 min post-landing power-down); until
  then the keep-out is the sweep disc, radius 0.335 m about each pylon (tip 1.00 m/s, 43 mJ per
  gimbal: a bruise, not a fracture; the radiated-field rule of section 5 is larger).

================================================================================================
5. GROUND-CREW HAZARDS — the 21P set, forward module, RF off-distance, propeller, cutters
================================================================================================
  5a THERMAL RUNAWAY (the parent's front model: 4.0 kJ/Wh, 1.39 s per cell, radiated fraction
  0.30, point source; r in m at 12.5 / 4.7 / 1.6 kW/m^2)
  case                     cells  heat MJ  burn s  mean kW   r ign  r esc  r cont
  21P set (both modules)     252    23.22     350     66.4    0.36   0.58    1.00
  main module 18P            216    19.91     300     66.4    0.36   0.58    1.00
  forward module 3P           36     3.32      50     66.4    0.36   0.58    1.00
  The mean power is a property of the cell (66.4 kW), so the distances do not grow with the 21P
  set (26E 0.58 m escape, 1.00 m continuous); the DURATION does: 350 s for the set against the
  26E's 300 s, the total heat 23.2 MJ against 19.9 MJ. THE FORWARD MODULE sits in the nose well,
  2.57 kg of cells under a flush panel, in the place the crew's hands go (nose skid, pitot,
  carrying). It burns 50 s and releases 3.3 MJ; inside 0.58 m of it escape is the only action.
  Nobody works within 1.0 m of the nose from landing until the post-landing check has read the
  module's voltage and temperature, and a landing above 6 g, any module fault or swelling sends
  the aircraft to the quarantine ring (5.0 m) for 60 min (R-ops-LE-9).
  VENTING. 9.6 L of gas per cell (1.5 L/Ah): the forward module's 36 cells give 346 L = 17x the
  volume of the nose compartment (at most 21 L: the pod's maximum section to the 0.37 m
  bulkhead). The closure panel is proven to 318 Pa (212 Pa limit): at one cell per 1.39 s the
  hot gas (600 K, ASSUMED) flows 15 L/s, and holding the limit load takes a vent of 9 cm^2 (C_D
  0.6 ASSUMED) leading outboard and aft, not into the pod and not toward a hand on the nose
  (R-ops-LE-10). A whole 21P set (2.42 m^3) in a 3.0 m^3 load box is 12.4x the lower
  flammability limit: sets ride in a vented box.
  STORAGE. Groups of <= 8 sets (50 kWh, NFPA 855 CITED by the parent), 0.91 m apart (the larger
  of 0.914 m and the 0.36 m ignition distance), at 30% state of charge; 9 sets need 2 groups. A
  set is 15.39 kg + 2.57 kg: two-person lift for the main module (25 kg close-to-body
  reference), one for the forward module.

  5b RF OFF-DISTANCE — a distance scale from a CITED emitted power; no transmitter is modelled
  Free-space inverse square: r = sqrt(P / (4 pi S)) with S the 2 W/m^2 general-public reference
  level (ICNIRP 1998, the lowest over 10 MHz-300 GHz: CITED, band-independent), i.e. 0.199 m per
  square root of the emitted power in watts, far field. The emitted power is the integrator's
  CITED figure; this file does not derive it. REFERENCE ROW, a floor and NOT the crew distance:
  one mast at F.7A's 10 W RF peak gives 0.63 m; with the mast sweep radius 0.33 m the crew
  distance is never below 0.63 m.
  Crew rule (hardware owned by `pay`: INTERLOCKS): on the ground and on the rail the transmit
  path is inhibited by weight-on-shoe and the crew key; nobody is inside the integrator's
  off-distance of a mast until the key is out and the EMCON-0 line is read back on the ground
  station; after landing the same, before the sweep disc of section 4 is entered.

  5c PROPELLER AT THE RAIL RUN-UP (the frame's pusher, unchanged): a released blade (85 g)
  leaves at 65 m/s with 178 J, range 19 m at 24 deg; keep-out 19 m within +/-15 deg of the disc
  plane, the launch panel 5 m abeam and >= 1.34 m forward of the disc.
  5d CUTTERS AND VESSELS: 6 cutters per recovery, 138 per day, 966 held for 7 days; rail
  reservoir 212 L at 10 bar PS = 2,123 bar L, Brode 531 kJ at PS, 372 kJ at the corner charge.

================================================================================================
6. WHAT OPERATIONS CHANGE IN THE AIRCRAFT — mass rows, loads on the shoe
================================================================================================
  pd.MASS_ITEMS row                  kg ops delta kg   pd.MASS_BASIS
  harness                         2.130        0.000   26E build-up (cited)
  catapult shoe                   0.250        0.000   26E layer-1 estimate
  turret-well closure panel       0.250        0.000   layer-1 estimate (this file)
  Operations add 0.000 kg. The 0.030 kg ground-power umbilical is already inside the kept
  harness row; the shoe carries the corner peak 5.988 g (5,521 N ult against layer 2's 5,303 N:
  NOT covered) and the latch's side/vertical load; the nose vent of 9 cm^2 is a cut-out in the
  closure panel layer 1 already prices. What ops REQUIRE of other modules, mass-free here: the
  shoe-switch and the radio-frequency inhibit key (`pay`), the stow and nose-temperature
  read-back (`pay`/`sys`), a quick-release for the forward module that leaves the SDR core and
  its coax in the tray if the swap is adopted (4.27 kg tray with the core, one-person lift under
  the 10 kg arm's-length reference: inside) (`install`).

================================================================================================
7. DELTA AGAINST THE 26E — every quantity, 26E live from fischer26e_ops, 26E-LE, cause
================================================================================================
  quantity                                26E (frozen)    26E-LE     delta   cause
  reservoir pressure, corner, bar(g)             6.784     7.017     0.233   mass 61.57 -> 62.69
  reservoir pressure, design field, bar(g        5.495     5.683     0.189   mass
  reservoir pressure, sea level, bar(g)          5.246     5.426     0.180   mass
  peak rail g, corner                            5.886     5.988     0.102   mass
  g margin to CAT_G_MAX, corner, g               0.114     0.012    -0.102   mass
  DA ceiling, g gate, standard day, m            2,887     2,710    -177.1   mass
  DA ceiling, g gate, +35 K day, m               2,874     2,697    -176.9   mass
  launch limit, hot-day field elev, m            1,699     1,522    -177.2   mass
  max tailwind at the corner, m/s                0.178     0.019    -0.158   mass
  crosswind limit at the corner, m/s             3.976     4.012     0.036   V_exit
  latch hold-down at the ceiling, N              233.3     222.5    -10.78   mass
  station time per sortie, h (26E: req)          1.500     3.299     1.799   21P, 1,000 m AGL
  energy drawn per sortie, Wh                    3,717     4,487     769.5   21P pack
  dead-stick glide range, km                     47.68     16.19    -31.49   station height
  launch interval, h                             1.333     1.044    -0.289   3-up, 3.30 h
  sorties per 24 h                               18.00     22.99     4.990   3-up
  aircraft cycle, h                              3.380     4.599     1.219   longer sortie
  turnaround, min                                20.00     20.00     0.000   fwd module swap
  airframes                                          4         6         2   3-up, cycle
  pack sets                                          6         9         3   set cycle, charge
  charge time, main / pack, h                    3.229     3.340     0.112   18P, 3,846 Wh
  chargers (field class)                             3         6         3   2 jobs / sortie
  ground energy per 24 h, kWh                    85.66     125.0     39.35   charge, no cryo
  fuel per 24 h, L                               47.11     68.76     21.64   charge energy
  generator capacity, kVA                        10.00     20.00     10.00   chargers
  crew per 24 h                                     15        27        12   3 up, labour
  recovery field side, m                         360.0     360.0     0.000   canopy, mass
  recovery wind limit V10, m/s                   5.000     5.054     0.054   sink
  nominal deployment height, m AGL               290.0     290.0     0.000   rec schedule
  upset floor, m AGL                             411.0     412.6     1.607   rec schedule
  runaway heat, full pack, MJ                    19.91     23.22     3.318   252 cells
  runaway burn time, s                           300.0     350.0     50.00   252 cells
  escape distance, m                             0.581     0.581    -0.000   per-cell power
  umbilical delta on harness row, kg             0.000     0.000     0.000   kept row
  COMMON: the rail, cylinder, reservoir, carriage, charger class, generator list, procedure
  times, runaway model and reefing hardware. CHANGED: everything above that moves with the mass,
  the 21P pack, the 3-up tempo, the stand-off station and the missing cryocooler.

================================================================================================
8. REQUIREMENTS ISSUED BY THIS MODULE (R-ops-LE-n) — each with its acceptance number
================================================================================================
  R-ops-LE-1    Launcher: reservoir set per field from the table (corner 7.02 bar(g) for 17.71
                m/s exit, <= the 8.0 bar design line); measured peak carriage g <= 6.0 g at the
                corner (computed 5.988 g, margin +0.012 g). Acceptance: instrumented launch at
                the corner within 3 % of the computed g.
  R-ops-LE-2    Wind on the rail: head into the wind; the mean TAILWIND component never exceeds
                0.02 m/s at the corner (1.83 m/s at the design field); crosswind limit 3.48 m/s
                at sea level (4.01 at the corner), so the rail axis is within the heading
                table's angle of the mean wind (+/- 28 deg at 5 m/s).
  R-ops-LE-3    Density-altitude ceiling for launch: 2,710 m standard day, 2,697 m on a +35 K
                day (1,522 m field elevation); no launch above either. Acceptance: the g gate
                holds at the ceiling on a pressure-instrumented rail.
  R-ops-LE-4    Stand-off sortie: plan 3.30 h on station (calm; 3.18 h in 10 m/s); climb covers
                the 8 km transit; hold the band at wind below 18 m/s; on a lost-power event
                glide directly away from the FLOT (16.2 km still air; reaches the site below
                10.9 m/s headwind); never deploy at the station above V10 8.8 m/s toward the
                FLOT.
  R-ops-LE-5    Modules are paralleled only matched to 70 mV per cell (0.84 V on the pack); each
                module's BMS read before it is seated. `pay`/`sys` carry the read-back.
  R-ops-LE-6    Rotation for 3-up 24 h cover (option A2, 20 min turn): 6 airframes, 9 21P pack
                sets, 6 x 1.5 kW chargers, 2 x 10 kVA, 69 L petrol per 24 h, 27 crew per 24 h.
                Charging in place needs 12 airframes and is not adopted.
  R-ops-LE-7    Recovery site 360 m square, V10 <= 5.1 m/s, deployment >= 290 m AGL level, 413 m
                AGL upset floor, 10 m clearance to obstacles.
  R-ops-LE-8    After landing: both gimbals stowed (1.3 s) and the slew supply off before anyone
                is within 0.33 m of a pylon; approach from upwind to the tail side, never the
                nose side; one person holds the canopy below 14 m/s, two above.
  R-ops-LE-9    Forward module: nobody within 1.0 m of the nose until the post-landing check
                reads its voltage and temperature; a landing above 6 g or any fault goes to the
                5 m ring for 60 min.
  R-ops-LE-10   Nose-compartment vent >= 9 cm^2 outboard and aft, holding the closure panel
                below its 212 Pa limit at 15 L/s of hot gas. Acceptance: blow-down test at that
                flow with the panel's pressure read.
  R-ops-LE-11   Radio-frequency off-distance: r = 0.199 m x sqrt(P_emit in W) from the CITED
                emitted power the integrator supplies; a floor of 0.63 m (one mast at F.7A's 10
                W) is not the crew distance. Transmit inhibited on shoe and rail (weight-on-shoe
                + crew key: `pay`).
  R-ops-LE-12   Storage and transport: groups of <= 8 sets, 0.91 m apart, 30% state of charge,
                in a vented box (a set vents 12x the LFL of a 3 m^3 box).
  R-ops-LE-13   Launch count for R-SD-LE-6: 23.0 per day for the fleet, 3.83 per airframe per
                day (1,399 per airframe-year); peak g spectrum 4.66 to 5.99 g by field.
                `install` fatigues the tray on it.
  R-ops-LE-14   Propeller keep-out 19 m within +/-15 deg of the disc plane at run-up (the
                frame's, unchanged); cutter stock 966 for 7 days.
  The parent's R-OPS-6 (field), 7, 8, 9, 11, 12, 13, 14, 15 and 16 (icing) stand on the common
  parts; R-OPS-1 to 5 are superseded by R-ops-LE-1 to 4 at the EW mass.

================================================================================================
9. PARENT-API FINDING — where the parent's function binds a 26E constant
================================================================================================
  P-1 fischer26e_ops.launch_limits, _g_margin, _p_margin, _grad_margin: binds call launch_on /
  launch_point at the module's MTOW. Done: launch_limits_le(dT, m) on ops26e._bisect_h and
  launch_on(m=).
  P-2 fischer26e_ops.hold_down, W_UPLIFT_ZERO, HOLD_DOWN_N: binds MTOW. Done: hold_down_le(W,
  m=).
  P-3 fischer26e_ops.dispersion, field_needed, wind_limit_for_field, descent,
  canopy_ground_drag: binds M_SUSP, S_O, D_O, D_P, H_DEPLOY, X_LINE_STRETCH. Done: dispersion_le
  / field_needed_le / canopy_ground_drag_le with overrides.
  P-4 fischer26e_rec.fly_schedule: binds the 26E canopy's STAGES and DELAYS (absolute drag
  areas). Done: called at the EW mass and canopy with those stages; rec's design_schedule would
  regenerate them (the stage fit is for 60.92 m^2).
  P-5 fischer26e_ops.charge: binds pd.PACK['P'] (the 26E's 18 strings). Done: charge_le(E, P_ch,
  P_str).
  P-6 fischer26e_ops.sortie_energy, timeline, day_energy and the fleet block: binds
  pd26e.MISSION['E_use'], T_ONSTATION_REQ, the cryocooler cool-down, import-time results. Done:
  E_SORTIE_WH from mass.E_USABLE_COMPOSED, timeline_le, fleet_case, rotation().
  P-7 fischer26e_ops.transit_power, best_range_speed, station_after_transit, radius_for_station:
  binds pd26e's polar, RHO_CR/MU_CR at 3,700 m and the 26E's E_STATION_AVAIL. Done: p_level_w,
  best_range_speed, sortie_case.
  P-8 fischer26e_rec.sink_speed / descend: binds CDS_AIRCRAFT (the 26E polar's drag area). Done:
  CDS_AIRCRAFT_LE scaled by the EW polar's C_D0; rec.descend itself still uses the 26E's.
  P-9 fischer26e_ops.E_TR_KJ, Q_TR_KW, R_IGNITE, R_ESCAPE, R_CONTINUOUS, GAS_PACK_L: binds
  pd.E_NOMINAL_WH, pd.PACK['n']. Done: TR_CASES per cell count, radiant_distance(q, Q_kw=)
  called per case.

================================================================================================
9b. UPSTREAM FINDING — figures layers 1-2 publish that this module contradicts
================================================================================================
  U-1 pd.T_ONSTATION: published 3.92 h; this module 3.30 h. Layer 1 takes zero radius, no trim
  drag and its 22P fit: sd.DT_TRIM_H -9.9 min, the composed aircraft (21P, 3.38 h at zero
  radius, 3.35 h booked on the racetrack) and the 54 Wh homeward cruise are not in it.
  U-2 pd.FLEET['n']: published 5 airframes; this module 6 airframes. cycle 5.33 h vs 4.60 h; no
  availability; recharge 1.0 h ASSUMED vs a 3.34 h charge of the main module (the turn is the
  module swap, 20 min).
  U-3 pd.peak_rail_g at sea level: published 4.639 g; this module 4.663 g. Layer 1's peak/mean
  rule is -0.5% low at sea level; at the corner 5.989 vs 5.988 g agree.
  U-4 sd.XWIND_MET: published False; this module limit 3.48 m/s vs 8. The fins' crosswind
  requirement is NOT met, as on the 26E: the rail heading rule of R-ops-LE-2 is the mitigation.
  U-5 sd.M_FWD_TRAY vs pd 'forward pack module': published 3.42 kg module; this module 4.27 kg
  tray. Layer 2 hangs the module AND the SDR core on one tray; a per-sortie module swap handles
  the core's coax unless `install` splits it.
  U-6 pd26e.glide() (26E): published 47.7 km; this module 16.2 km. Its default height is the
  26E's 3,200 m AGL; layer 1 publishes no dead-stick range at the 1,000 m station.

------------------------------------------------------------------------------------------------
selfcheck: 69 checks passed (26E regression, energy balances, scalings, monotonicity, sums)

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * transit and glide on the EW polar at the 10 % reserve, trim drag carried at every speed,
  hotel at EMCON-2 in transit
      conservative; `prop` replaces with a speed-resolved trim drag
  * forward-module swap time: 20 s per fastener, 120 s module handling, 60 s panel check
      procedure times; `mfg` replaces by a time study
  * ground-crew time on task 70%; one ground-station operator per aircraft on station plus a
  supervisor
      a staffing ratio; the integrator's concept of operations replaces it
  * paralleling inrush limit 25% of the forward module's continuous rating
      a design choice written as a requirement; `sys` sets the BMS
  * vent gas leaves the cells at 600 K through a sharp opening (C_D 0.6)
      handbook orifice; a blow-down test replaces it
  * the runaway front's time per cell is the parent's (ASSUMED there) and is held for the
  forward module
      a 36-cell module may propagate faster; a cell test replaces it
  * the mean wind aloft at the station is rec's profile of the 10 m wind; glide is flown at
  constant wind
      rec's profile is a power law then linear
  * the airframe's drag area under canopy scales with the EW polar's C_D0
      a ratio of two polars; `rec` replaces it
  * tailwind on the rail counted in full, a headwind at the parent's lull credit
      the parent's gust rule
  * the parent's availability (0.75 aircraft, 0.90 packs), charger duty, procedure times and
  canopy ground-drag figures
      ASSUMED in fischer26e_ops
  * ICNIRP 1998 floor of 2 W/m^2 as the band-independent reference level, far field, free space
      CITED; band-specific limits and the near field are the integrator's

================================================================================================
NOT IN THIS MODULE — the next ones
================================================================================================
  - the ground-station concept of operations and the payload's employment (the integrator)
  - the interlock hardware and the RF-inhibit key (`pay`); the BMS read-back (`sys`)
  - the tray's fatigue on the launch spectrum and a module-only quick release (`install`)
  - a re-fitted reefing schedule at the EW canopy (`rec`)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
