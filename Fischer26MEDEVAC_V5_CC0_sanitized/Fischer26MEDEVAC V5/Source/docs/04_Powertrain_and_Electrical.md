Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Powertrain and Electrical

Document: FM-04, V5 final (re-baseline), 2026-11-05. Change: battery 108s 125 Ah (43.2 kWh) in an enlarged rear bay (0.65 m long, 270.8 L of bays); genset rating set by the genset rule (28.5 kW, 270.75 kg, ASSUMED 9.5 kg/kW; may not exist in the envelope); genset cable and fuse re-coordinated; ranges, mud speeds and the 265 kg variant's firm-field speed limit re-rendered from the re-sized vehicle (gross 4638 kg). History: V5 margins 86 Ah / 20 kW; V4 86 Ah / 20 kW in the front module. Source of numbers: `model/spec.json` (from `model/calc.py`) and `model/electrical.json` (from `model/electrical.py`). Where a value is quoted below, the JSON key is given in brackets.

## 1. Scope

This document defines the high-voltage (HV) traction system, the diesel range extender, the 24 V auxiliary system, protection, cabling, HV safety, EMC and environmental requirements for the vehicle. Mechanical packaging of the battery bays and genset module is in FM-09 (Interface Control Document).

## 2. Architecture

### 2.1 Summary

| Item | Value | Source |
|---|---|---|
| Traction battery | LFP, 108s1p, 125 Ah, 43.20 kWh nominal, 38.88 kWh usable, 288.0 kg. Governing case: generator-failure full mission, hard ground, 33.80 kWh x 1.1 contingency / 0.90 usable = 41.31 kWh sized; pack 4.58 % above the sizing (minimum 3 %). The silent leg (23.41 kWh, 32.51 kWh nominal with 25 % reserve) does not govern. Cell size picked from `params.cell_ah_options` (50 / 65 / 72 / 86 / 100 / 105 / 125 / 160 Ah) by the least-fixed-point selection rule (smallest option with pack energy >= 1.03 x sized). Only real cells are in the list above 105 Ah: 125 Ah is the EVE LF125 (200.7 x 33.25 x 172.0 mm, 2.39 kg), 160 Ah the EVE LF160; no 110 to 120 Ah LFP prismatic cell was found, so the pack carries more margin than the 3 % rule needs. Headroom: the sized energy may grow by 633 Wh (about 76 kg of gross growth) before the 125 Ah pack loses its 3 % selection margin; the next standard cell (160.0 Ah) would need 204.2 Wh/L in the 270.8 L of bays (lower bound 160 Wh/L): does NOT fit. With the 265 kg genset variant the sizing is 41.26 kWh; the variant keeps the 125 Ah pack (packaging-limited rule: pack >= sized energy), margin 4.71 %, contingency range 41.6 km (section 10a) | spec.json `battery`, `battery_packaging`, `variants` |
| Battery packaging | Three bays: two under-floor bays outboard of the V (124.5 L together, cells lying flat, stack <= 105 mm) and a rear bay low in the rear chassis module below the rear door sill (650 x 900 x 250 mm, 146.3 L; lengthened rearwards from 0.40 m by the bay rule: smallest 0.01 m step that fits the pack at 160 Wh/L, `bay_rule`); 270.8 L in total, x -1.291 / -1.941 m. Required pack-level density 160 Wh/L against an ASSUMED lower bound of 160 Wh/L for LFP packs incl. BMS, busbars and enclosure: fits, at the limit. Under-floor bays alone would need 347 Wh/L. Rear bay box (65.6 kg BOM line): 6 mm Armox 600T on the rear (outboard) and top faces (38.15 kg), 3 mm S355 on the bottom, the capsule-side (front) face and the sides (26.73 kg), 10 mm ceramic-fibre fire barrier on the capsule-facing (front) face (0.72 kg, density 320 kg/m3 ASSUMED). The bay extends behind the cage rear plane; it is covered by the standoff hood on the loading gate (doc 07 section 2a; uncovered strip and sides in section 12). One series string distributed over the three bays, inter-bay links in orange HV conduit through the HVIL | spec.json `battery_packaging`, `bay_rule` |
| Bus voltage | 345.6 V nominal, 302.4 V min (2.8 V/cell), 388.8 V max (3.6 V/cell) | `electrical.batt_v_*` |
| Bus current | 143.8 A peak (40 kW shaft / 0.92 / 302.4 V), 62.9 A continuous (20 kW shaft / 0.92 / 345.6 V) | `electrical.dc_bus_*`, `electrical.current_basis` |
| C-rate | 1.15 C peak, 0.50 C continuous, 0.75 C genset charge | electrical.json `hv_bus` |
| Traction | 2 x hub motors, 20 kW peak / 10 kW continuous each, ratings at the motor SHAFT; motor-inverter efficiency 0.92 (motor 0.95 x inverter 0.968), one inverter each | spec.json `params` |
| Range extender | 28.5 kW diesel genset (270.75 kg ASSUMED: genset rule, smallest 0.5 kW step from 20 kW with a firm-field balance of at least +1500 W at 15 km/h with the cooling kit; mass 9.5 kg/kW linear, anchored on the ASSUMED 20 kW / 190 kg custom open-frame set; no catalogue set of this rating is known to fit the envelope at this mass, so it may not exist; section 10), in the front module ahead of the cage on two S355 adapter flats, under an FPV net cover; procurement envelope 870 x 540 x 675 mm (Y x X x Z); catalogue-class fallback variant 265 kg / 17.9 kW (lighter than the baseline genset; not an upper bound) covered with an operating limit (section 10a); rectifier + DC-DC into the HV bus, current-limited to 95 A; 125 A fuse, 35 mm2 | `params.gen_kw`, `genset_rule`, `hv_bus.genset_current_limit_a`, `cables.genset_dc`, `variants`, `variant_genset_balance` |
| Auxiliary | 24 V bus, 825 W hotel load (34.4 A): 600 W base + 150 W threat warning (doc 13) + 25 W overwatch gimbal (doc 16, ASSUMED) + 50 W reserve. With the genset running the 600 W cooling kit (doc 06 section 2a) is added: 1425 W (59.4 A). Isolated DC-DC 2.5 kW (104.2 A; 1.5 kW at V3), 24 V LFP 40 Ah aux battery | `params.aux_load_w`, `params.hotel_genset_on_w`, `power_budget_w.dcdc_aux_kw`, `aux_battery` |
| Winch | 24 V, 2 t line pull, about 4.5 kW / 188 A at rated pull, intermittent, fed from the aux battery through its own 250 A fuse and solenoid pack | `power_budget_w.winch_*`, `cables.winch_24v` |
| Fibre link (doc 05) | Electrical basis: none in the tether. The 20 km G.657.A2 fibre is all-dielectric and pays off a stationary bobbin (no spool motor, no brake, no slip ring); the only electrical loads are the vehicle-end media converter and link electronics on the 24 V comms branch (5 A fuse, part of the 60 W communications hotel line) | `electrical.json` `fibre`, `hotel` |

### 2.2 Single-line diagram

```
                    ORANGE 1000 V HV ZONE (below floor, outboard of capsule V)
  +------------------------------------------------------------------------------+
  |  BATTERY PACK 108s LFP 125 Ah                                                |
  |  [BMS]--[cell taps, 2x temp/module]          HV bus 70 mm2                   |
  |   (+)--[FUSE 200 A gPV/aR]--[K1 MAIN+]--+--------------------+----------+    |
  |                                   |      |                    |          |    |
  |            [R_pre 167 ohm]--[K3 PRECHARGE]                    |          |    |
  |   (-)-----------[K2 MAIN-]-------+--------------------+-------+----------+    |
  |            [SERVICE DISCONNECT, MSD with fuse]  [IMD]  |       |          |    |
  +----------------------------------------------------|-------|----------|----+
                                                       |       |          |
          [FUSE 100 A]                            [FUSE 100 A] [FUSE 125 A] [FUSE 16 A]
               |                                       |       |          |
        [INVERTER L]                            [INVERTER R] [GENSET  ] [DC-DC 2.5 kW]
        3 ph, 16 mm2                            3 ph, 16 mm2 [RECT+DCDC]  isolated
        feed 25 mm2                             feed 25 mm2  35 mm2      2.5 mm2
               |                                       |      28.5 kW    |
        [HUB MOTOR L]                           [HUB MOTOR R]  95 A lim  |
                                                         |               |
                                                   [DIESEL 28.5 kW]      |
                                                   [25 L tank]           |
                                                                         |
  24 V AUX ZONE  ====================================================+===+========
     [AUX BATT 24 V LFP 40 Ah]--[FUSE 60 A]--+--[FUSE 160 A main, 50 mm2]--[DIST BLOCK]
              |--[FUSE 250 A]--[WINCH SOLENOID PACK]--[WINCH 2 t, 95 mm2, 188 A]
                                              |         |-- 20 A heating pads (2 x 150 W)
     HVIL loop: bay doors, MSD, inverter      |         |--  5 A ventilation fan
     lids, genset lid --> BMS --> K1/K2       |         |-- 7.5 A compute
                                              |         |--  5 A comms / fibre
                                              |         |--  5 A cameras and lights
                                              |         |--  5 A threat radar x2 (doc 13)
                                              |         |--  5 A acoustic array + processing (doc 13)
                                              |         |-- obscurant firing circuit via safe/arm key (doc 13, FM-TWS-023)
                                              |         |--  5 A Fischer26E-LE gimbal (doc 16)
                                              |         |-- 10 A mast drive, transient (doc 16)
                                              |         |-- 40 A cooling kit, 6 mm2 (genset running only, shed first; doc 06)
                                              +-- vehicle controller, BMS logic supply
```

### 2.3 Requirements

| ID | Requirement |
|---|---|
| FM-ELE-001 | The traction battery shall be a 108s LFP pack of 125 Ah cells with an integrated BMS providing per-cell voltage, per-module temperature, pack current, SoC, SoH, isolation status and contactor control over CAN. |
| FM-ELE-002 | The pack shall contain, in order from the positive terminal: a 200 A gPV or aR class fuse rated 1000 V DC, main contactor K1; the negative leg shall contain main contactor K2. Both contactors shall be rated at least 200 A continuous and 450 V DC with a documented DC breaking capacity at the bus short-circuit current (OPEN, see section 10). |
| FM-ELE-003 | A pre-charge path (K3 in series with R_pre) shall bring the inverter DC-link to at least 95 % of pack voltage before K1 closes. With 1000 uF combined DC-link capacitance (assumed), R_pre = 167 ohm, peak current 2.3 A, 75.6 J per cycle [electrical.json `precharge`]. The BMS shall abort and open K2 if 95 % is not reached within 2 s. |
| FM-ELE-004 | An insulation monitoring device (IMD) shall measure HV-to-chassis isolation continuously. Warning at 500 ohm/V (194 kohm), fault at 100 ohm/V (38.9 kohm, ISO 6469-3 minimum) [`protection.imd_*`]. On fault the vehicle shall enter SAFE_STOP (FM-05) and open the contactors after the vehicle is stationary. |
| FM-ELE-005 | A high-voltage interlock loop (HVIL) shall pass in series through every HV enclosure cover: all three battery bay covers (two under-floor, one rear), the manual service disconnect (MSD), both inverter lids, the genset DC-DC lid and the DC-DC aux converter lid. Opening any one shall open K1 and K2 within 100 ms and start active discharge. |
| FM-ELE-006 | Each motor inverter shall be fed through its own 100 A fuse and shall accept a torque command and report DC current, phase current, IGBT and motor temperature over CAN at 100 Hz minimum. Its phase current limit is the only protection of the unfused 16 mm2 motor phase conductors and shall not exceed their 94.3 A I_z (peak phase current 77.3 A). |
| FM-ELE-007 | The genset shall be DC-coupled through a rectifier and boost/buck DC-DC stage into the HV bus, with output current limited to 95 A (94.2 A at full rating and V_min; 73.3 A at V_max) and voltage-limited at 388.8 V, through a 125 A fuse on 35 mm2 cable (I_z 151.7 A) [`hv_bus.genset_*`, `cables.genset_dc`, `protection.genset_fuse_a`]. It shall follow a charge-current command from the BMS and shall never source current with K1 open. |
| FM-ELE-008 | A galvanically isolated 2.5 kW HV-to-24 V DC-DC converter (104.2 A output) shall supply the 24 V bus, including the 1425 W genset-on hotel with the cooling kit (75.4 % margin, `power_budget_w.dcdc_margin_genset_on_pct`), and float-charge the aux battery at 27.6 V maximum (LFP 8s). |
| FM-ELE-009 | A 24 V LFP 40 Ah auxiliary battery shall supply life support, controller and communications when the HV bus is down. Runtime is in section 4. |
| FM-ELE-010 | The 24 V negative shall be bonded to chassis at one point only; the HV system shall be floating (IT) with respect to chassis. |
| FM-ELE-010a | The winch shall be fed from the aux battery terminal through a 250 A fuse and its own solenoid pack, not through the 160 A distribution block; the winch circuit shall be de-energised by the e-stop and by the HVIL-independent WINCH enable from the vehicle controller. Winch duty is intermittent (1 min on / 5 min off at rated pull, OPEN to supplier). |

## 3. Power budget

Traction figures are CALCULATED in `model/calc.py` (gross mass 4638 kg, drivetrain efficiency 0.80; three terrain cases, doc 03 section 10). Traction powers are DC at the battery terminals (sprocket power / 0.80); motor ratings are shaft power, and shaft = DC x 0.92 (`performance.power_basis`). Hotel figures are DESIGN INTENT: the 825 W total is `params.aux_load_w`, built in `calc.py` as 600 W base + 150 W threat warning (doc 13) + 25 W per fitted gimbal (doc 16) + 50 W reserve; the line breakdown is in `electrical.py` and sums to the same 825 W (`hotel_breakdown_check`). The 825 W applies whenever the genset is off. With the genset running the 600 W cooling kit is added: 1425 W at 24 V, 1549 W at the HV side.

| Load | Power | Note |
|---|---|---|
| Traction, cruise 15 km/h, hard ground (c_r 0.05) | 11.85 kW DC | `performance.cruise_power_hard_kw` |
| Traction, cruise 15 km/h, firm field (c_r 0.10) | 23.70 kW DC | `performance.cruise_power_firm_field_kw` |
| Traction, cruise 15 km/h, mud (c_r 0.18, saturated chernozem) | 42.66 kW DC | `performance.cruise_power_soft_kw`; exceeds the 20 kW continuous shaft rating (`mud_cruise_exceeds_motor_cont` yes), sustained mud speed 7.6 km/h (`mud_speed_at_motor_cont_kmh`); the motors were not re-sized in the re-baseline |
| Traction, 35 % grade at 5 km/h, mud | 39.52 kW DC (36.36 kW shaft) | `performance.grade_power_kw`, `grade_power_shaft_kw`; within the 40 kW shaft peak (yes) |
| Traction, peak (both motors) | 40.0 kW shaft | 143.8 A at V_min |
| Hotel: heating pads 2 x 150 W | 300 W | 24 V |
| Hotel: ventilation fan | 80 W | at 5 mbar overpressure; 188 W at 50 mbar, see FM-06 |
| Hotel: compute (controller + autonomy) | 120 W | |
| Hotel: communications (media converter, radio standby) | 60 W | |
| Hotel: cameras and lights | 40 W | |
| Hotel: threat warning radar, 2 x 40 W | 80 W | doc 13, FM-TWS; DESIGN INTENT until a radar module is selected |
| Hotel: threat warning acoustic array and processing | 70 W | doc 13; processing allocation on the AC, additional to the 120 W compute line |
| Hotel: overwatch gimbal (Fischer26E-LE), one mast | 25 W | doc 16; ASSUMED until the owner supplies Fischer26E-LE data; `hotel.gimbal` |
| Mast drive, raise or stow only | 150 W transient, 10 s (raise/stow time is a requirement on the drive, `mast.json` `timeline.raise_time_basis`) | doc 16, `mast.json` `energy.drive_w`; 0.83 Wh per raise-stow cycle; lift needs 91.4 W electrical at 40 % drive efficiency, inside the 150 W (`energy.drive_covers_lift`); not in the continuous hotel total |
| Hotel: reserve | 50 W | `hotel.reserve`; see section 12 item 3 |
| Hotel total at 24 V / at HV side (DC-DC 92 %), genset off | 825 W / 897 W | `power_budget_w.hotel_hv_side_w` |
| Cooling kit, genset running only (doc 06 section 2a) | 600 W | `power_budget_w.genset_only_loads.cooling_kit`; first load shed |
| Hotel total at 24 V / at HV side, genset running | 1425 W / 1549 W | `hotel_genset_on_w`, `hotel_genset_on_hv_side_w` |
| Vehicle total, cruise hard / firm field / mud, genset off (traction + 897 W) | 12.75 kW / 24.60 kW / 43.56 kW | `power_budget_w.total_cruise_*` |
| Genset DC output (28.5 kW x 0.95) | 27.07 kW | `power_budget_w.genset_dc_output_w` |
| Genset balance at cruise hard (genset-on hotel incl. cooling kit) | +13676 W | `genset_balance_cruise_hard_w` |
| Genset balance at cruise firm field | +1826 W with the cooling kit, +2478 W without | the +1500 W minimum (`params.gen_balance_firm_min_kw`) is met; the genset rule sized the rating to it (one 0.5 kW step lower gives +1351.1 W, `genset_rule`) |
| Genset balance at cruise mud | -17134 W | does NOT sustain cruise; the pack lasts 2.27 h / 34 km of continuous mud at 15 km/h (`mud_cruise_with_genset_*`); genset alone drives 9.0 km/h in mud (`mud_speed_genset_only_kmh`) |
| Winch at rated pull (24 V side) | 4.5 kW / 188 A, intermittent | `power_budget_w.winch_24v_peak_w`; aux battery 40 Ah supports about 10 min at this draw (OPEN) |

Battery sizing and range (CALCULATED, `spec.json` `battery`, `performance`; battery-only ranges divide usable pack energy by traction DC power plus the 897 W hotel load, cooling kit off):

| Quantity | Value | Key |
|---|---|---|
| Silent legs (8 km, mud, hotel included) | 23.41 kWh; 32.51 kWh nominal with 25 % reserve | `silent_leg_kwh`, `silent_leg_required_kwh` |
| Full 40 km mission on battery, hard ground (generator failure) | 33.80 kWh; 41.31 kWh nominal with 10 % contingency and 90 % usable window (governs) | `full_mission_on_battery_kwh`, `sized_kwh` |
| Selected pack | 108s x 125 Ah x 3.2 V = 43.20 kWh (38.88 kWh usable), +4.58 % on the sizing, 288.0 kg at 150 Wh/kg | `pack_kwh`, `margin_pct`, `mass_kg` |
| Battery-only range hard / firm field / mud | 45.8 / 23.7 / 13.4 km | `range_battery_*_km` |
| Hard, with 25 % planning reserve | 34.3 km | `range_battery_hard_with_reserve_km` |
| Hard, generator-failure contingency (/ 1.1) | 41.6 km >= 40 km, FM-SYS-009 met | `range_battery_hard_contingency_km` |
| Genset range hard (25 L), cooling kit on / off; combined hard | 88.6 km / 93.2 km; 134.4 km | `range_generator_hard_km`, `range_generator_hard_cooling_off_km`, `range_combined_hard_km` |

Genset fuel: 25 L at 0.30 L/kWh gives 83.3 kWh, 2.92 h at the full 28.5 kW load [`hv_bus.genset_fuel_kwh`, `genset_full_load_hours`]; at the hard-ground cruise load with the genset-on hotel the same fuel gives 88.6 km at 15 km/h; with the cooling kit off, 93.2 km (`performance.range_generator_basis`).

## 4. 24 V auxiliary battery runtime (HV down)

CALCULATED in `electrical.py` section 6 from 40 Ah x 24 V x 0.90 usable = 864 Wh. The runtimes exclude the cooling kit, which runs only with the genset (`aux_battery.runtimes_basis`).

| Load case | Load | Runtime |
|---|---|---|
| Heating pads only | 300 W | 2.88 h |
| Pads + ventilation | 380 W | 2.27 h |
| Full hotel (pads, vent, compute, comms, cameras, threat warning, gimbal, reserve) | 825 W | 1.05 h |
| Pads + ventilation, cold pack (-20 C, 60 % capacity, assumed) | 380 W | 1.36 h |

Recharge from DC-DC with hotel load running: about 0.52 h at 69.8 A surplus (104.2 A minus 34.4 A), 0.8 h with the cooling kit on (44.8 A surplus) [`aux_battery.recharge_from_dcdc_h`, `recharge_from_dcdc_cooling_on_h`]. The 40 Ah figure is a design choice; it covers the 2.67 h nominal mission time (spec.json) on heating alone but not on full hotel load. FM-ELE-011: the vehicle controller shall shed 24 V loads in the order of `power_budget_w.load_shed_priority`: 1 cooling kit (also switched off whenever the genset stops), 2 overwatch gimbal (a raised mast is stowed first), 3 acoustic processing, 4 cameras and lights, 5 comms, 6 compute, 7 threat radar, 8 ventilation, 9 heating pads. Loads 2 to 7 are shed when aux SoC falls below 30 % with HV down; ventilation and heating pads are shed last.

## 5. Cable schedule

Basis: IEC 60364-5-52 Table B.52.12, copper, 90 C thermoset insulation, installation method E (free air / open tray), two loaded conductors, 30 C reference, multiplied by 0.82 for 50 C ambient (Table B.52.14) [`cables.basis`]. Automotive orange cable to ISO 19642 class D (150 C) is specified; its datasheet ampacity will be higher than the IEC figure used here, so the schedule is conservative. Volt drop uses 0.0175 ohm mm2/m, two-way length.

Coordination rule (since V3): every protected conductor satisfies I_B <= I_n <= I_z per IEC 60364-4-43 clause 433.1, with I_z the 50 C derated ampacity. Where the load alone would allow a smaller conductor (`mm2_by_load`), the conductor is raised one or more steps until I_z covers the fuse rating I_n. Fuse ratings are the smallest standard value with I_n >= 1.25 x I_B (`protection.fuse_rule`). All cases CALCULATED in `electrical.py` (`cables.*.coordinated` true) and re-derived in `proofs.py` (design-rule checks D-19 to D-25).

| Circuit | Design current I_B | Fuse I_n | Conductor (by load) | I_z at 50 C | Cable type | Volt drop |
|---|---|---|---|---|---|---|
| HV bus, pack to HV distribution | 143.8 A peak, 62.9 A cont | 200 A main | 70 mm2 (35) | 237.0 A | orange 1000 V shielded, 3 m | 0.22 V (0.07 %) at peak |
| Inverter feed, distribution to each inverter | 71.9 A peak | 100 A | 25 mm2 (16) | 122.2 A | orange 1000 V shielded, 3 m | n/a |
| Motor phase, 3 per motor | 77.3 A rms peak, 38.6 A cont (185 V_ll at V_min, pf 0.85) | none: inverter current limit | 16 mm2 | 94.3 A | orange 1000 V shielded, 2 m | n/a |
| Genset DC-DC output to bus | 95 A (current limit at the full rating) | 125 A | 35 mm2 (25) | 151.7 A | orange 1000 V, front module to the HV distribution | n/a |
| DC-DC aux converter HV input | 9.0 A | 16 A | 2.5 mm2 (2.5) | 29.5 A | orange 1000 V | n/a |
| 24 V main feeder, DC-DC to distribution | 104.2 A | 160 A | 50 mm2 (25) | 184.5 A | black/red 60 V, 3 m | 0.91 % |
| 24 V heating pads | 12.5 A | 20 A | 2.5 mm2 | 29.5 A | 4 m branch | 2.9 % |
| 24 V ventilation | 3.3 A | 5 A | 1.5 mm2 | 21.3 A | 4 m branch | 1.3 % |
| 24 V compute | 5.0 A | 7.5 A | 1.5 mm2 | 21.3 A | 4 m branch | 1.9 % |
| 24 V comms | 2.5 A | 5 A | 1.5 mm2 | 21.3 A | 4 m branch | 1.0 % |
| 24 V cameras and lights | 1.7 A | 5 A | 1.5 mm2 | 21.3 A | 4 m branch | 0.7 % |
| 24 V threat radar (two modules, one branch) | 3.3 A | 5 A | 1.5 mm2 | 21.3 A | 4 m branch | 1.3 % |
| 24 V acoustic array and processing | 2.9 A | 5 A | 1.5 mm2 | 21.3 A | 4 m branch | 1.1 % |
| 24 V obscurant firing circuit (doc 13) | pulse, 4 x bridgewire, 1 to 2 A each for 20 ms | 5 A | 1.5 mm2 | n/a | 4 m, via safe/arm key, separate fuse | n/a |
| 24 V overwatch gimbal (doc 16) | 1.04 A (25 W, ASSUMED) | 5 A | 1.5 mm2 | 21.3 A | 4 m branch to the mast mount | 0.41 % [`cables.aux_24v_branches.gimbal`] |
| 24 V mast drive (doc 16) | 6.3 A (150 W, ASSUMED), 10 s transient; stall current OPEN | 10 A time-delay | 2.5 mm2 | 29.5 A | 4 m branch to the mast mount | 1.5 % (hand calculation, same basis; not in `electrical.py`) |
| 24 V cooling kit (doc 06 section 2a), genset running only | 25 A (600 W) | 40 A | 6 mm2 | 51.7 A | 4 m branch | 2.43 % [`cables.aux_24v_branches.cooling_kit`] |
| 24 V winch feed, aux battery to solenoid pack | 187.5 A at rated pull, intermittent | 250 A | 95 mm2 (70) | 288.6 A | welding-grade flexible, 2.5 m | 0.72 % [`cables.winch_24v`] |

The motor phase conductors carry no fuse; they are protected by the inverter's own phase current limit and are sized on the 77.3 A peak phase current (`cables.motor_phase.protection`). The inverter current limit shall therefore be set not above 94 A rms per phase (FM-ELE-006). The 24 V main feeder design current is the DC-DC output rating (104.2 A), not the 34.4 A genset-off or 59.4 A genset-on hotel load. 95 mm2 is the largest size in the ampacity table used; a larger winch fuse would need a cable outside it.

The HV bus conductor is sized on the 143.8 A peak and the 200 A fuse, not the 62.9 A continuous, so that a 60 s grade climb at peak does not require a thermal duty-cycle argument. FM-ELE-012: all HV cables shall be orange, shielded, 1000 V rated, with the shield bonded to chassis at both ends; all HV connectors shall be touch-safe (IPXXB) when unmated and carry HVIL contacts.

## 6. Protection and fusing

| Location | Device | Rating | Basis |
|---|---|---|---|
| Pack positive | fuse, gPV or aR, bolt-on | 200 A, 1000 V DC | smallest standard rating >= 1.25 x 143.8 A peak (ratio 1.39, `protection.main_fuse_ratio_to_peak`); protects the 70 mm2 HV bus (I_z 237 A); must not open for a 60 s grade at 143.8 A: OPEN against supplier time-current curve |
| Pack | contactors K1, K2 | 200 A, 450 V DC | with economiser, mirror contact to BMS |
| MSD | manual service disconnect with integral fuse | 200 A | mid-pack, splits pack into two sub-300 V halves when pulled (DESIGN INTENT) |
| Each inverter feed | fuse aR | 100 A | inverter DC peak 71.9 A at V_min (20 kW shaft / 0.92 / 302.4 V); protects the 25 mm2 feed (I_z 122.2 A); coordinated below 200 A |
| Genset DC-DC output | fuse | 125 A | 95 A limit x 1.25, next standard rating [`protection.genset_fuse_a`]; protects 35 mm2 (I_z 151.7 A) |
| DC-DC aux HV input | fuse | 16 A | 9.0 A; protects 2.5 mm2 (I_z 29.5 A) |
| 24 V main | fuse | 160 A | 104.2 A DC-DC output; protects 50 mm2 (I_z 184.5 A) |
| 24 V aux battery | fuse | 60 A | distribution feed |
| 24 V winch | ANL / MEGA fuse at the aux battery | 250 A | 187.5 A rated pull, intermittent; protects 95 mm2 (I_z 288.6 A); stall current OPEN (supplier) |
| 24 V branches | blade fuses | 20 / 5 / 7.5 / 5 / 5 / 5 / 5 A | per section 5 (incl. threat radar and acoustic branches) |
| 24 V cooling kit | fuse | 40 A | 25 A x 1.25 = 31.3 A, next rating in the 24 V branch fuse list; protects 6 mm2 (I_z 51.7 A) |
| 24 V obscurant firing circuit | blade fuse behind the safe/arm key | 5 A | doc 13 FM-TWS-023; de-energised with key removed |
| 24 V overwatch gimbal | blade fuse | 5 A | 1.0 A ASSUMED; doc 16 |
| 24 V mast drive | blade fuse, time-delay | 10 A | 6.3 A run current ASSUMED; inrush and stall current OPEN until a mast is selected; doc 16 |
| Isolation | IMD | warn 194 kohm, fault 38.9 kohm | ISO 6469-3 100 ohm/V |

Short-circuit current at the pack terminals is estimated at V_max / 64 mohm (pack + bus resistance, `thermal_losses_w.pack_resistance_mohm`) = about 6 kA. This is a first estimate from an assumed cell resistance; the fuse and contactor breaking capacity shall be checked against the supplier cell datasheet (OPEN).

## 7. HV safety

| ID | Requirement |
|---|---|
| FM-ELE-013 | Touch protection shall follow ISO 6469-3: IPXXB for all HV live parts behind covers, IPXXD for openings accessible without tools. |
| FM-ELE-014 | After K1/K2 open for any reason the DC-link shall be actively discharged to below 60 V DC within 5 s (2.7 kohm, 56 W initial, 75.6 J) and passively bled to 60 V within 60 s (32 kohm, 4.7 W standing) if the active circuit fails [`discharge`]. The 60 V threshold is per ISO 6469-3 / UN R100. |
| FM-ELE-015 | The MSD shall be removable without tools by a person wearing gloves, shall be reachable from outside the capsule, and its removal shall break the HVIL before the fuse contacts part. |
| FM-ELE-016 | An HV-present indicator (red) shall be visible at the MSD and in the operator station; it shall be driven by measured bus voltage, not by contactor state. |
| FM-ELE-017 | Every HV enclosure shall carry the ISO 7010 W012 warning and the text "HIGH VOLTAGE 389 V DC". |
| FM-ELE-018 | Equipotential bonding of all HV enclosures and cable shields to chassis shall be below 0.1 ohm. |
| FM-ELE-019 | The BMS shall open K1/K2 on: cell under 2.5 V or over 3.65 V, module temperature over 55 C or under -20 C in charge, pack current over 200 A (main fuse rating) for 1 s, IMD fault, HVIL open, loss of CAN heartbeat from the vehicle controller for 500 ms. |

## 8. EMC

FM-ELE-020: the vehicle shall be designed to meet ECE R10 rev 6 (vehicle-level radiated emission and immunity) as DESIGN INTENT, verified by a test to CISPR 25 class 3 at component level and ISO 11452-2 immunity. Measures: inverters and motor cables shielded 360 degrees at both ends, DC bus filtered at the pack output with a common-mode choke and Y-capacitors sized against the IMD (the IMD vendor's maximum Y-capacitance shall be respected), all 24 V electronics fed through LC filters, fibre-optic link immune by nature. Radiated emission from the FH radio is covered in FM-05. No EMC test has been run (OPEN).

## 9. Environmental

| ID | Requirement |
|---|---|
| FM-ELE-021 | All external electrical enclosures and connectors shall be IP67 (IEC 60529) mated and IP54 unmated. The pack enclosure shall be IP67 with a pressure-equalising vent membrane. |
| FM-ELE-022 | Operating ambient -30 to +50 C. LFP cells shall not be charged below 0 C; the BMS shall use pack self-heating (pad heaters in the pack, fed from 24 V) to reach 0 C before enabling genset charge. Below -20 C the pack discharge capacity is derated (assumed 60 %, OPEN to supplier data). |
| FM-ELE-023 | Storage -40 to +60 C at 30 to 50 % SoC (same window as transport, FM-SAF-012). |
| FM-ELE-024 | Vibration and shock per MIL-STD-810H method 514.8 (tracked vehicle profile) and 516.8 as DESIGN INTENT; no test yet. |

## 10. Genset fuel and exhaust

The genset (28.5 kW in this revision; 10 kW at V1, 15 kW in the mud revision, 18 and 20 kW at V4, 20 kW at V5 margins) sits in the sacrificial front module ahead of the cage, under an FPV net cover: the front faces the threat on the approach, so a hit there costs range, not the casualties' battery. The net cover is a drone net on a light frame, not RPG protection; the genset is outside the slat cage. Rating and mass come from the genset rule (`spec.json` `genset_rule`: smallest 0.5 kW step from 20.0 kW with the firm-field balance incl. the cooling kit >= 1500 W at 15 km/h; m_gen = 9.5 kg/kW x gen_kw (ASSUMED, anchored on the ASSUMED 20 kW / 190 kg set)); the result, 28.5 kW and 270.75 kg, is ASSUMED. No catalogue set of this rating is known to fit the 870 x 540 x 675 mm envelope at this mass: such a set may not exist, and this is an open procurement risk. The risk is covered by the catalogue-class fallback variant of section 10a (lighter than the baseline genset; not an upper bound): the vehicle stays within its limits with a 265 kg / 17.9 kW catalogue set, under an operating limit.

Procurement envelope (`params.genset_envelope_m`): 870 x 540 x 675 mm (Y x X x Z), fixed by the CAD front module. The genset skid frame (inside the genset mass) stands on two S355 adapter flats 1000 x 25 x 20 mm across both module rails (BOM 8 kg; doc 03 section 12); there is no baseplate. CAD positions and clearances: see `cad/README.md`. The 870 x 540 x 675 mm envelope is the published envelope of an 18 kW DC set with marine enclosure (Fischer Panda AGT-DC 18000, published dry mass about 265 kg), the basis of the variant. FM-ELE-024a (re-baseline): the selected genset shall deliver at least 28.5 kW DC-convertible output (27.07 kW at the bus after the 0.95 rectifier efficiency), fit inside 870 x 540 x 675 mm (Y x X x Z) including its mounting feet, and weigh not more than 270.75 kg dry. A catalogue set of 17.9 kW and up to 265 kg in the same envelope is acceptable only with the operating limit of FM-ELE-029; any other set outside these limits is a package change (gross mass, ground pressure, CG, battery). DESIGN INTENT.

Genset wiring (`electrical.json`): DC output current limit 95 A (94.2 A at full rating and V_min 302.4 V), 125 A fuse at the HV distribution end, 35 mm2 orange 1000 V cable (load alone would allow 25 mm2; raised so that I_z 151.7 A covers the fuse, IEC 60364-4-43 433.1), routed from the front module back along the hull to the HV distribution under the floor; the genset DC-DC lid is in the HVIL loop (FM-ELE-005). Charge C-rate 0.75 C into the 125 Ah pack; rectifier loss about 1425 W at full load. The 17.9 kW variant set stays inside the same limit, fuse and cable.

Front module masses (`bom.csv`): genset 270.75 kg (ASSUMED), adapter flats 8 kg, fuel system and 25 L fuel 33 kg, winch 35 kg on a 26.3 kg cradle, cooling kit 14 kg, FPV net cover 10 kg, genset guard and deck 56.4 kg, on two RHS 90 / 190 / 4 rails. The front module structure is checked in doc 03 section 12. Overall length 4.652 m (`vehicle.overall_len_m`). Effect on the fore-aft CG and the wheel loads: doc 03 section 3b.

Fuel tank (`spec.json` `fuel_tank`): envelope 0.50 x 0.30 x 0.20 m (Y x X x Z, ASSUMED), 3 mm wall, 28.18 L internal against 26.25 L required (25 L plus 5 % ullage): fits (D-53); tank mass inside the 12 kg fuel-system allowance. Position x 1.461 m, y +0.095 m: in the cage front standoff on the deck beside the cooling kit, aft of the genset (`fuel_tank.placement`, V5 CAD; see `cad/README.md`); the fuel inside the front standoff space is a hazard-log item (doc 12). FM-ELE-025: fuel shall be F-34/F-63 or diesel EN 590; the tank shall have a rollover valve, a filler reachable from outside the cage, and a crash-rated quick coupling to the genset.

FM-ELE-026: the exhaust shall exit upward from the front module, more than 3 m from the cell ventilation intake, fitted with a spark arrestor and a thermal shroud so that no surface above 80 C is exposed to the cage or litter loading zone. CALCULATED: 3.466 m straight-line distance between the ASSUMED exhaust outlet (2.20 / 0.50 / 1.30 m) and the ASSUMED intake (-1.20 / 0.00 / 1.75 m) (`exhaust_intake`); the measured CAD distance: see `cad/README.md`. The straight-line distance does not prevent the plume reaching the rear-top intake in a tail wind or at creep (no CFD). FM-ELE-027: the genset shall not run in LOADING state (rear door open) and shall stop within 2 s of the door-open switch; in addition a CO sensor in the cell (FM-MED-027) shall stop the genset automatically within 2 s when cell CO exceeds 30 ppm, with an alarm to the operator. CO ingress protection is therefore the separation, the overpressure cell (FM-06), the door interlock and the CO sensor stop. A CO/NO2 measurement at the intake with the genset at full load on a still day and in a tail wind is the qualifying test.

## 10a. Catalogue-class fallback genset variant and its operating limit (V5)

Variant `genset_265kg_variant` (`spec.json` `variants`, `electrical.json` `variant_genset_balance`): a 265 kg, 17.9 kW catalogue-class set (for example Fischer Panda AGT-DC 18000; fits 870 x 540 x 675 mm) at the same position, on the same vehicle and suspension stations. Same formulas as the baseline (genset DC = kW x 0.95; hotel at the HV side via the DC-DC efficiency). With the re-baselined vehicle the variant set is much smaller in rating than the baseline set, so its operating limit is far more restrictive than at V5 margins.

| Quantity | Baseline 28.5 kW / 270.75 kg | Variant 17.9 kW / 265 kg |
|---|---|---|
| Gross mass | 4638 kg | 4632 kg |
| Battery | 108s 125 Ah, 43.20 kWh, +4.58 % (selection rule, >= 3 %) | 108s 125 Ah, +4.71 % on the 41.26 kWh sizing (packaging-limited rule: pack >= sized energy) |
| Cruise power hard / firm / mud (DC) | 11.85 / 23.70 / 42.66 kW | 11.83 / 23.67 / 42.60 kW |
| Genset DC output | 27075 W | 17005 W |
| Balance hard, cooling kit on | +13676 W | +3626 W |
| Balance firm field at 15 km/h, cooling kit on / shed | +1826 / +2478 W | -8214 / -7562 W (both below the 1500 W minimum) |
| Balance mud, cooling kit on | -17134 W | -27144 W |
| Firm-field speed for +1500 W, kit on / kit shed | - | 8.84 / 9.26 km/h |
| Genset needed for +1500 W at 15 km/h with the kit | 28.5 kW meets it (genset rule) | 28.13 kW |
| Generator-failure contingency range | 41.6 km | 41.6 km |
| Mud speed on the genset alone | 9.0 km/h | 5.4 km/h |

Operating limit (`variant_genset_balance.operating_limit`): with the 17.9 kW catalogue set: cooling kit shed, firm-field cruise <= 9.2 km/h; at the limit the balance is +1590.7 W (>= 1500 W: yes). Basis: traction power on firm field linear in speed (rolling resistance speed-independent); limit = speed at balance +1500 W rounded down to 0.1 km/h, capped at 14.0 km/h.

**FM-ELE-029** (V5, re-baseline) The genset procurement requirement shall stay at 28.5 kW or more (`variant_genset_balance.procurement_gen_kw_min`, the genset-rule rating rounded). If a 17.9 kW catalogue set (up to 265 kg) is fitted, the vehicle controller shall shed the cooling kit whenever the genset runs on firm-field cruise and shall limit firm-field cruise to 9.2 km/h; the operator display shall show the limit. CALCULATED; logic DESIGN INTENT (doc 05). Consequence: with that set the cell is not cooled on firm-field cruise (doc 06), and firm-field legs take about 15 / 9.2 times as long.

## 11. Thermal statement

No thermal model exists for the powertrain (the casualty-cell heat balance is in doc 06 section 2a and covers the cell only). The loss figures below are CALCULATED from assumed efficiencies and cell resistance (`thermal_losses_w`) and are inputs to a future model, not a result.

| Source | Loss, continuous | Loss, peak | Cooling (DESIGN INTENT) |
|---|---|---|---|
| Battery pack (64 mohm assumed) | 253 W (578 W at the genset charge current) | 1323 W | passive, enclosure conduction to hull floor pan; pack heaters for cold start |
| Inverter, each | 343 W | 686 W | passive finned enclosure on the outboard hull side, in the track airflow |
| Hub motor, each | 526 W | 1053 W | motor housing to the track module and airflow; no cooling designed (OPEN) |
| DC-DC aux (2.5 kW) | 200 W | 200 W | passive |
| Genset rectifier/DC-DC (28.5 kW) | 1425 W | 1425 W | genset cooling air |

The continuous case (253 W in 288.0 kg of pack) is plausibly passive. The peak case (1323 W during a grade climb) is bounded by the climb duration, not by steady state; FM-ELE-028: the BMS shall derate peak current to 62.9 A (the continuous rating) when any module temperature exceeds 50 C, and the inverters shall derate at 85 C heatsink. Whether passive cooling meets the +50 C ambient case at cruise in mud (42.66 kW DC traction, above the 20 kW continuous shaft rating, so the inverters will derate) is OPEN until a thermal model or a hot-climate run exists.

## 12. Open items and limitations

1. No FEA, no blast simulation, no ballistic or blast test exists for the pack enclosure or any HV component; the battery bay sits outboard of the capsule V and is not protected to any stated STANAG 4569 level (the SDOF screening of doc 17 covers the capsule faces only).
2. No thermal model; section 11 is loss estimation only. Passive cooling at +50 C ambient and mud cruise is unverified.
3. Hotel load is 825 W including a 50 W reserve. A second mast adds 25 W that `aux_load_w` carries only if `n_masts` is raised in `calc.py`. The reserve does not cover the ventilation fan at 50 mbar (+108 W at 24 V, item 4) or compute growth beyond 50 W (doc 05); either would take the firm-field genset balance (+1826 W with the cooling kit against the 1500 W minimum) down by that amount at the HV side, and the genset rule would then step the rating up.
4. Ventilation fan at the specified 50 mbar overpressure draws 188 W, not 80 W; the 80 W budget line assumes 5 mbar. See FM-06 open item on overpressure setting.
5. Pack short-circuit current, fuse time-current coordination of the 200 A main fuse against a 60 s grade climb at 143.8 A, and contactor DC breaking capacity depend on cell and part data not yet selected (OPEN).
6. DC-link capacitance (1000 uF), cell resistance (0.5 mohm), converter efficiencies and cold-capacity factor are assumptions in `electrical.py` section A, not supplier data.
7. Cable ampacities use the IEC 60364 table, not the automotive cable datasheet. Conductor sizes are set by fuse coordination (I_z >= I_n), not by load.
8. No EMC test, no vibration test, no cost estimate. Suppliers are generic categories; Fischer Panda AGT-DC 18000 is named only as an example of the variant class, and the EVE LF125 / LF160 cell data are from the cited listings; neither is verified here.
9. The 24 V aux battery (40 Ah) gives 1.05 h on full hotel load (825 W); whether that is sufficient for a stranded vehicle depends on the recovery concept (doc 03 section 11.6).
10. Genset against cruise, all three terrain cases with the genset-on hotel including the cooling kit (CALCULATED): hard +13676 W; firm field +1826 W (+2478 W with the kit off) against the 1500 W minimum; mud NOT sustained, -17134 W, pack lasts 2.27 h / 34 km. The baseline rests on the ASSUMED 28.5 kW / 270.75 kg genset, which may not exist in the envelope; no set is selected. With the 17.9 kW variant set firm-field cruise at 15 km/h is NOT sustained (-8214 W with the kit, -7562 W with it shed): the operating limit (kit shed, at most 9.2 km/h, FM-ELE-029) applies. Mud cruise is limited by the motors' continuous rating to about 7.6 km/h; the motors were not re-sized.
11. Battery: margin 4.58 % on the 41.31 kWh sizing (minimum 3 %); the sized energy may grow by 633 Wh (about 76 kg of gross growth) before the 125 Ah pack loses its 3 % selection margin; the next standard cell (160.0 Ah) would need 204.2 Wh/L in the 270.8 L of bays (lower bound 160 Wh/L): does NOT fit. The pack fit is at the 160 Wh/L ASSUMED lower bound (160 Wh/L in 270.8 L). Variant: packaging-limited rule (pack >= sized energy), margin 4.71 %, contingency range 41.6 km.
12. Winch electrical: the 4.5 kW / 188 A figure is a generic 2 t 24 V winch at first-layer rated pull; stall current, duty cycle and the 40 Ah aux battery's ability to deliver 188 A at -20 C are OPEN. The winch cannot be run from the DC-DC alone (104.2 A).
13. Rear battery bay: low in the rear chassis module below the rear door sill and extending behind the cage rear plane, exposed to fragments from the rear and above, FPV hits on the rear and mines under the rear of the tracks, and under the litter loading zone. Mitigation: bay box (65.6 kg; 6 mm Armox 600T rear and top, 3 mm S355 elsewhere, 10 mm ceramic-fibre fire barrier on the capsule-facing face); the standoff hood on the loading gate (doc 07; an unslatted strip of 0.0162 m^2 each side of the tow-rope tongue and the bay sides are not covered); BMS able to isolate the rear string. Protection DESIGN INTENT, untested; the bay and hood are not in the blast screening; fire-barrier density and fire performance ASSUMED.
14. Cooling kit: a 600 W, genset-only 24 V load, first shed; no unit is selected; with the 17.9 kW variant set it is shed on firm-field cruise.
15. Exhaust and intake positions are ASSUMED (3.466 m straight line > 3 m); no plume or CFD analysis; CO detection in the cell and the genset stop remain the mitigation.
16. Genset: the 28.5 kW / 270.75 kg set is ASSUMED (linear 9.5 kg/kW) and not selected, and may not exist in the envelope; the 265 kg / 17.9 kW variant is covered only with the operating limit. Genset, cooling-kit and fuel-tank envelopes are ASSUMED. Still thin: the heating-pad branch volt drop (2.92 % against the 3 % limit).
17. No electrical, thermal or vehicle test has been performed; every figure in this document is CALCULATED or DESIGN INTENT.
