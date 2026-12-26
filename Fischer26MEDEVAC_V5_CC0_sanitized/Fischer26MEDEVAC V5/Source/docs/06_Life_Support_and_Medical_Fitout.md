Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Life Support and Medical Fit-out

Document: FM-06, V5 final (re-baseline), 2026-11-05 (re-baseline: genset balance and the variant's cooling-kit shedding re-rendered from the re-sized model; the loading gate now carries the rear bay standoff hood, which makes it heavier to open (section 8); the rear door clear width is 895 mm minimum. V5: exhaust-to-intake separation > 3 m (FM-MED-008); cooling kit shed on firm-field cruise with the variant genset; cage standoffs 0.60 / 0.50 / 0.40 m and their effect on loading and hatch reach (section 8). V4: hot-weather cooling kit and cell heat balance, section 2a; retention straps 6.5 kN; V4 final: litter slide rails at the door sill line, about 800 mm above ground, and the cage rear loading gate opened before the rear door, section 8). Computed values come from `model/electrical.py` sections 6 to 8, written to `model/electrical.json` (`aux_battery`, `oxygen`, `ventilation`, `cell_heat_balance`). Capsule geometry from `model/spec.json`.

## 1. Scope

The casualty cell: thermal management of the casualties (heating pads; from V4 a hot-weather cooling kit that runs only while the genset runs), ventilation and filtration, oxygen, suction, CO monitoring, lighting, cameras and audio, litter loading, remains transport and decontamination. The cell is 2500 x 900 x 1000 mm internal (2.25 m3, 2.05 m3 free with two casualties, `ventilation.cell_volume_m3`, `free_volume_m3`), unmanned, carrying two NATO litters stacked. There is no attendant; every function must work without a person inside.

## 2. Heating

Casualty hypothermia prevention is the main life-support function. There is no cabin air heater: heat is applied by conduction through the litter from the heating pads. Hot weather is covered from V4 by the cooling kit of section 2a, which runs only while the genset runs. The cell air temperature target is 10 to 40 C (FM-SYS-043).

| ID | Requirement |
|---|---|
| FM-MED-001 | Each litter position shall have a 150 W, 24 V heating pad covering 1800 x 500 mm of the litter surface, with a surface thermostat set to 36 to 38 C and an independent over-temperature cut-out at 42 C. |
| FM-MED-002 | Pads shall be IP67, puncture-resistant, and shall withstand decontamination per section 10. |
| FM-MED-003 | Pad power shall be on the 24 V aux bus so it continues with HV down (FM-04 section 4). |
| FM-MED-004 | Interior air temperature shall be measured and reported with an alarm outside 10 to 40 C (FM-SW-012). Cooling is by the kit of section 2a, with the genset running only; with the kit off (silent legs, LOADING with the genset stopped, generator failure, HV down) the cell is not cooled and at +45 C ambient tends to 53.4 C (steady state, section 2a). The hot-soak result is recorded by T-ENV-02. The cell is insulated only by the 10 mm UHMWPE liner. |

Runtime on the 24 V aux battery alone (40 Ah, 864 Wh usable), CALCULATED [`aux_battery`]:

| Case | Load | Runtime |
|---|---|---|
| Both pads at full duty | 300 W | 2.88 h |
| Pads + ventilation fan (minimum life support) | 380 W | 2.27 h |
| Pads + ventilation, battery at -20 C (60 % capacity assumed) | 380 W | 1.36 h |
| Full hotel load (incl. 150 W threat warning, doc 13, 25 W overwatch gimbal, doc 16, and 50 W reserve) | 825 W | 1.05 h |

These runtimes exclude the cooling kit, which is a genset-only load and is shed first (`aux_battery.runtimes_basis`); the aux battery never runs it. Thermostat duty cycle will be below 100 % once the pads reach set point, so the pads-only case is a lower bound; the duty cycle at -30 C ambient is OPEN (no thermal model). The 2.27 h minimum life-support figure covers one nominal mission (2.67 h, spec.json) only with thermostat cycling.

## 2a. Hot-weather cooling kit (V4)

V4 adds a hot-weather cooling kit. It closes the V3 open item "no active cooling; cell temperature above 40 C ambient OPEN" for the case with the genset running only.

| Item | Value | Source |
|---|---|---|
| Unit | 24 V DC compressor unit, 600 W electrical (25 A at 24 V), 1.0 kW cooling at +45 C (owner's figure), COP 1.67 | `params.cooling_kit_w`, `params.cooling_kit_cooling_kw`, `cell_heat_balance.cooling_kit_cop` |
| Mass and location | 14 kg, on the front-module deck (model x 1.90 m; envelope ASSUMED; CAD position: see `cad/README.md`); conditioned air is ducted into the cell through the ventilation intake | `params.m_cooling_kit`, `bom.csv`, `cad/README.md` |
| Power rule | energised only while the genset runs (genset-only load); first load shed (priority 1 of 9) | `power_budget_w.genset_only_loads`, `power_budget_w.load_shed_priority` |
| Feed | 24 V branch, 40 A fuse, 6 mm2, I_z 51.7 A, 2.43 % volt drop | `cables.aux_24v_branches.cooling_kit` (doc 04 section 5) |
| Effect on the genset | hotel with the genset running 1425 W at 24 V (1549 W at the HV side); firm-field genset balance +1826 W with the kit, +2478 W without, against the 1500 W minimum of doc 04 (met with the 28.5 kW genset, whose rating the genset rule sets with the kit running). With the 17.9 kW variant genset the kit is shed on firm-field cruise (doc 04 FM-ELE-029), so the cell is not cooled on that leg | `power_budget_w.hotel_genset_on_w`, `genset_balance_cruise_firm_field_w`, `genset_balance_cruise_firm_field_cooling_off_w` (doc 04 section 3) |
| Cell air temperature at +45 C ambient, kit on | 39.5 C | `cell_heat_balance.t_cell_kit_on_c` |
| Cell air temperature at +45 C ambient, kit off | 53.4 C | `cell_heat_balance.t_cell_kit_off_c` |
| Cooling needed to hold the cell at ambient | 602.5 W | `cell_heat_balance.kit_capacity_to_hold_ambient_w` |

Heat-balance model (CALCULATED in `electrical.py`, `cell_heat_balance`; every input below is ASSUMED unless stated):

| Term | Value |
|---|---|
| Basis | steady state, sensible heat only: no latent (moisture) load, no thermal mass, no transient |
| Envelope | 11.3 m2, U = 5.0 W/m2K from inside film 8 W/m2K, 10 mm liner at 0.4 W/mK and outside film 20 W/m2K (steel neglected); UA 56.5 W/K |
| Ventilation | 50 m3/h of ambient air (rho 1.11 kg/m3, cp 1007 J/kgK): 15.52 W/K |
| Solar | 800 W/m2 on the 2.25 m2 roof projection, absorptance 0.9, shading factor 0.5 for the cage and net: 202.5 W (sol-air excess 18 K) |
| Internal | two casualties at 100 W each, 200 W of electronics in the cell: 400 W |
| Kit | 1.0 kW cooling at +45 C (owner's figure, not supplier data) |

T_cell = T_ambient + (internal + solar - kit) / (UA + ventilation). With the kit: 45 + (400 + 202.5 - 1000) / 72.0 = 39.5 C. Without: 45 + 602.5 / 72.0 = 53.4 C.

What this does and does not show: the kit holds the cell 0.5 K under the 40 C limit at +45 C ambient in this model, which is a thin margin on assumed inputs. The model is not run at the +50 C upper operating ambient of FM-SYS-060, and the kit capacity at +50 C is not known. Humidity (casualty sweat and respiration) is not modelled; a latent load would take part of the 1.0 kW. With the kit off the cell tends to 53.4 C; how fast it gets there during a silent leg or a loading halt depends on the thermal mass, which is not modelled. The kit duct adds pressure drop at the intake; its effect on the 50 m3/h fan operating point is not calculated.

| ID | Requirement |
|---|---|
| FM-MED-030 | A hot-weather cooling kit (24 V DC compressor, 600 W electrical, 1.0 kW cooling at +45 C) shall deliver conditioned air into the cell through the ventilation intake. It shall run only while the genset runs, shall be the first load shed (doc 04 FM-ELE-011), and shall never run from the aux battery. With it the cell air shall stay at or below 40 C at +45 C ambient with two casualties aboard. CALCULATED (steady-state heat balance, 39.5 C); kit capacity DESIGN INTENT (owner's figure), verified by the hot-soak run T-ENV-02. |

## 3. Ventilation and filtration

The cell is held at positive pressure through a filter so that nothing enters except through the filter.

| Parameter | Value | Status |
|---|---|---|
| Supply flow | 50 m3/h | design; 24.4 air changes per hour on the 2.05 m3 free volume [`ventilation.air_changes_per_h`] |
| Filter | P3 particulate plus activated-carbon NBC-class canister, 40 mm NATO thread (EN 148-1), two in parallel on the roof under the cage | design; pressure drop 400 Pa at 50 m3/h assumed, OPEN to supplier; the V4 cooling-kit duct shares the intake and its pressure drop is not included |
| Overpressure relief valve setting | 50 mbar as specified | see note below |
| Fan power at 50 mbar + filter | 188 W [`ventilation.fan_w_at_spec_overpressure`] | CALCULATED at 40 % fan efficiency |
| Fan power at 5 mbar + filter | 31 W | CALCULATED; the 80 W budget line in FM-04 assumes this operating point |
| Force on rear door at 50 mbar | 2.9 kN over the 0.90 x 0.65 m aperture [`ventilation.overpressure_spec_force_on_door_kn`] | the four manual over-centre latches and seal shall carry this (doc 02 FM-STR-005) |
| CO2 steady state, 2 casualties at rest, 50 m3/h | about 1020 ppm | CALCULATED |
| Time to 5000 ppm CO2 with fan stopped | 18.8 min (larger cell at V3; 13.6 min at V2) | CALCULATED; sets the alarm priority |

Note on the 50 mbar setting: 50 mbar (5 kPa) is far above the 2 to 5 mbar normally used for collective protection and costs 188 W of fan power, 23 % of the 825 W hotel budget, more than the 50 W hotel reserve can absorb, plus 2.9 kN on the rear door seal. The setting is retained as specified but flagged in section 12 for decision. The valve shall be adjustable 5 to 50 mbar so the choice can be made at trial.

| ID | Requirement |
|---|---|
| FM-MED-005 | Ventilation shall deliver 50 m3/h through the filter at the set overpressure, with the fan on the 24 V aux bus, brushless, and able to run from the aux battery with HV down. |
| FM-MED-006 | An overpressure relief valve, adjustable 5 to 50 mbar and set at 50 mbar at delivery, shall vent to the outside through a non-return flap in the rear wall. |
| FM-MED-007 | Interior CO2 shall be measured (NDIR, 0 to 10000 ppm) with an alarm at 5000 ppm reported to the operator (FM-SW-012); the alarm shall also sound inside the cell. |
| FM-MED-008 | The intake shall be more than 3 m from the genset exhaust outlet (FM-ELE-026) and shall carry a rain hood and coarse pre-filter. CALCULATED: 3.466 m straight line between the ASSUMED intake (x -1.2, y 0, z 1.75 m, rear of the capsule roof) and exhaust (x 2.2, y 0.5, z 1.3 m) positions (`exhaust_intake`, D-57); measured CAD distance: see `cad/README.md`. The plume can still reach the intake in a tail wind or at creep (no CFD); the CO sensor and genset stop (FM-MED-027) remain the mitigation. |
| FM-MED-009 | Filter canisters shall be replaceable from outside without opening the cell, with a bayonet lid under the cage, in under 2 min per canister with gloves. |
| FM-MED-028 | The intake shall carry a 24 V motorised shutter that closes within 1 s on any obscurant discharger firing and reopens after 120 s (doc 13 FM-TWS-026, FM-SYS-125, doc 12 FM-HAZ-17); the shutter fails open on loss of 24 V and the fan keeps running against it, so the cell holds its overpressure on its own air for the 120 s, inside the 18.8 min CO2 margin [`ventilation.co2_minutes_to_alarm_no_vent`]. |
| FM-MED-031 | The cage rear loading gate shall be opened before the rear door and closed after it. The order shall be stated on a label at the door latch and at the gate latch. DESIGN INTENT, T-HF-01. |
| FM-MED-027 | An electrochemical CO sensor (0 to 500 ppm) shall be fitted in the cell at litter height. CO above 30 ppm shall raise an alarm to the operator and inside the cell and shall stop the genset automatically within 2 s through the vehicle controller (FM-ELE-027, FM-SW-012); the ventilation fan continues. The genset may be restarted only by operator action after CO falls below 10 ppm. Verified by T-LS-01. |

## 4. Oxygen

Two 2 L aluminium medical oxygen cylinders at 200 bar (both required for the mission, 760.8 L usable total, 3.17 h at 4 L/min), pin-index valve with integral regulator, 0 to 15 L/min flowmeter, mounted in the forward end wall with the outlet reachable from both litters. CALCULATED [`oxygen`] per cylinder at 20 C with a 20 bar residual, free volume = V_water (p_f/Z_f - p_r/Z_r) / p_atm, with the compressibility factors from the Schmidt-Wagner (1985) oxygen reference equation of state (evaluated with CoolProp): Z = 0.939 at 200 bar and 0.987 at 20 bar. (V2 used a single Z of 0.95 applied the wrong way, which understated the contents.)

| Item (one 2 L cylinder) | Value |
|---|---|
| Free oxygen, ideal gas (200 bar x 2 L / 1.01325 bar) | 394.8 L |
| Free oxygen, real gas (Z 0.939) | 420.4 L |
| Usable (above 20 bar residual, Z 0.987) | 380.4 L |
| Duration at 6 L/min | 63.4 min |
| Duration at 15 L/min | 25.4 min |
| Duration, two casualties at 6 L/min each | 31.7 min |

One 2 L cylinder does not cover the 20 km return leg (1.33 h, 80 min at 15 km/h) for one casualty at 6 L/min: 63.4 min is less than 80 min. Two cylinders (126.8 min at 6 L/min) do cover it with 46.8 min spare, and cover 4 L/min for 3.17 h (FM-SYS-042, 2.5 h). Neither cylinder set covers 15 L/min for the trip (50.7 min with both), nor two casualties at 6 L/min each (63.4 min with both). FM-MED-010: two 2 L cylinder positions shall be provided in the forward wall (mass 3 kg each, counted in the 60 kg medical kit of the payload); both cylinders are mission equipment, not one plus a spare. FM-MED-011: the cylinder pressure shall be sensed and reported; alarm below 30 bar. FM-MED-012: oxygen shall be administered by non-rebreather mask with the tubing routed clear of the heating pads; no oxygen shall be delivered when the interior camera shows no mask fitted (operator decision, not automatic). FM-MED-013: the cylinder bay shall be ventilated to the outside and the cylinder shall be secured against the 10 Hz isolator motion and against a 20 g shock without release (DESIGN INTENT, drop test per ISO 11117 for the valve guard).

## 5. Suction

FM-MED-014: a 24 V portable suction unit (0.5 L canister, minimum 20 L/min free air, -500 mbar) shall be mounted at the head end of the lower litter, operable by the casualty or by remote command from the operator station. It is a 30 W intermittent load inside the compute/reserve margin and is not in the hotel budget as a continuous item.

## 6. Lighting, cameras and audio

| ID | Requirement |
|---|---|
| FM-MED-015 | Interior lighting: two 24 V LED strips, white 300 lm each, with a red low-level mode (10 lm), and a casualty-reachable switch at each litter. Included in the 40 W cameras and lights budget. |
| FM-MED-016 | One interior camera (wide angle, IR illuminated) viewing both litters, streamed to the operator station over fibre at reduced rate (5 fps) and recorded continuously. |
| FM-MED-017 | Two-way audio: a microphone and speaker in the cell, open to the operator headset at all times, so that a conscious casualty can speak and the operator can give instructions. Audio shall work on the 24 V aux battery with HV down. |
| FM-MED-018 | A casualty-operated alarm button at each litter shall set a flag visible to the operator. |

## 7. Litter and casualty interface

| ID | Requirement |
|---|---|
| FM-MED-019 | Two NATO litter positions, stacked, each on four wire-rope isolators tuned to 10 Hz (113.5 N/mm each, 2.48 mm static deflection, spec.json `suspension`); litter beds 150 mm and 600 mm above the cell floor (liner face), 450 mm pitch, 390 mm and 400 mm clear above the lower and upper litter (spec.json `litters`, doc 08 section 2). |
| FM-MED-020 | Litter retention shall be by two spring-loaded stirrups at the foot end and two cam locks at the head end, operable with gloves, holding the litter against 20 g vertical and 10 g longitudinal, consistent with the capsule mount case (DESIGN INTENT, no test). |
| FM-MED-021 | Each casualty shall be restrained to the litter by four straps rated 6.5 kN each (two chest, two leg) with quick-release buckles, designed to 20 g vertical and 10 g longitudinal (CALCULATED, doc 08 section 5: utilisation 0.717 in both cases against a 0.75 limit). A hip strap may be added by the medic. |
| FM-MED-022 | A fold-down kit shelf (60 kg medical kit incl. O2 cylinders, blankets, IFAKs) at the forward end, below the upper litter. |

## 8. Litter loading procedure

The rear closure is a top-hinged door (900 x 650 mm aperture, 80 mm sill) and the litters are slid in on two telescoping litter slide rails, one per litter position, that extend 1200 mm rearward at the door sill line and are supported at the outer end by a folding leg. The rails run on the sill line, not at the cell floor: the extended rail is at about 800 mm above ground on level hard standing (CAD check envelope Z 800 to 840 mm, X -2466 to -1266 mm, `cad/README.md`; cell floor liner face Z 730 mm plus the 80 mm sill). Earlier revisions of this document gave about 700 mm (cell floor height); that figure is superseded. The extended rails pass over the rear battery bay (lid at Z 750) and clear it. In mud the hull sinks and the rail height falls accordingly, which is the case the bearers will actually meet. There is no ramp; nobody walks into the vehicle. Two persons. Targets: 60 s for the litter transfer (first litter on rails to second litter locked) and 90 s from vehicle stop to rear door closed and latched (FM-SYS-110). The vehicle is in LOADING state (FM-05 section 6): torque zero, brakes applied, genset stopped.

| Step | Action | Time (target, from vehicle stop) |
|---|---|---|
| 1 | Gate first: bearer unlatches the cage rear loading gate (doc 07; top-hinged under the cage roof rear rail, hinge height for the V5 0.50 m roof standoff: see `cad/README.md`) and swings it outward and up to 90 deg, where it latches open, horizontal above head height. Only then: operator or bearer presses door-open; the top-hinged door swings up under gas spring control and locks open (with the gate closed the door leaf meets the gate, so the door shall not be opened first). Bearers pull the lower slide rail out to its stop (1200 mm) and fold down the support leg (leg length adjustable 500 to 850 mm, so that it reaches the ground from the about 800 mm rail on hard standing and still covers sinkage and slope; foot plate 150 x 150 mm for mud; see item 12 of section 12 for the 800 mm rail height) | 0 to 15 s |
| 2 | Bearers set the first litter on the extended lower rail at the sill line, slide it head-first into the cell; foot stirrups engage, head cam locks closed; retract rail | 15 to 35 s |
| 3 | Upper litter position: pull out the upper slide rail (counterbalanced, drops to the same height), slide the second litter in, retract and lock | 35 to 60 s |
| 4 | Fit oxygen mask if required, start flow, close the four straps on each casualty | parallel with 2 and 3 |
| 5 | Fold the support leg, confirm both rails retracted (switch), close door, four over-centre latches, both latch switches made, light shows green; only then lower and latch the cage loading gate (door before gate on closing, the reverse of opening) | 60 to 90 s |
| 6 | Bearers clear, operator selects RETURN_REPLAY | 90 s |

Sequence rule (FM-MED-031): the cage rear loading gate opens before the rear door and closes after it. The door leaf meets the closed gate in its swing (CAD door-swing check, `cad/README.md`, FM-ICD-010), so opening the door with the gate closed jams the door against the gate. The gate's swing clearance to the rear battery bay lid is tolerance-critical (8.9 mm at V4; V5 value: see `cad/README.md`). The gate adds an open and a close action inside the same 90 s target; this is not yet timed (T-HF-01). With the rear bay standoff hood on the gate (doc 07 section 2a) the gate is heavier: the moment at 90 deg open is 643 N m, about 446 N at the bottom rail without an assist; until an opening assist is designed (OPEN) the gate is opened by both loaders. Single-casualty load uses the lower position only. The 900 mm left side hatch is for access to a loaded casualty, not for loading. The 60 s and 90 s targets are DESIGN INTENT; the qualifying test is T-HF-01 (10 timed loads by a two-person team with 95 kg dummies, day and night). The extended rail at about 800 mm above ground on hard standing is about 50 mm above the upper end of a comfortable two-bearer carry height (a NATO litter is carried at 600 to 750 mm by the handles); it is accepted for now because the vehicle will usually be standing in soft ground, lower than the hard-standing figure, but it is not demonstrated (section 12 item 12). FM-MED-029: the support leg shall be length-adjustable from 500 to 850 mm with a 150 x 150 mm foot plate so that it reaches the ground from the about 800 mm rail on level hard standing (V4 final; 400 to 750 mm before, set for the earlier 700 mm rail, did not reach the ground from 800 mm) and the rail stays within 50 mm of level with the vehicle sunk up to 300 mm or on a 10 % slope. The rail, its support leg and the floor anchorage shall carry 115 kg at the outer end plus a 2 g handling factor (DESIGN INTENT, static load test, T-HF-01 includes a soft-ground load).

Cage standoffs (V5): the end cage stays at 0.40 m, so the loading geometry at the rear is unchanged: the rails extend 1200 mm from the door sill, about 800 mm beyond the gate plane, and the reach from the gate plane to the door is 0.40 m as before. The side cage moves out to 0.60 m (doc 07): a person at the side panel is now 0.60 m from the left side hatch instead of 0.40 m, so in-field access to a loaded casualty through the side hatch needs the side panel removed or a reach of 0.60 m plus the hatch depth (DESIGN INTENT, T-HF-02). The 0.50 m roof standoff does not affect loading. The fibre fairlead in the gate top rail moves with the gate when it is opened (doc 07 section 2a).

## 9. Remains transport mode

FM-MED-023: the vehicle shall transport remains in body bags on the same litters with the heating pads off, ventilation on, and the interior camera disabled by operator selection (logged). No separate fit-out is required. The decontamination procedure of section 10 is mandatory after remains transport.

## 10. Decontamination of the cell

FM-MED-024: all interior surfaces (UHMWPE liner, litter rails, pads, shelf) shall be smooth, without open fasteners, and tolerate a 0.5 % sodium hypochlorite wipe-down and a 70 % ethanol wipe without damage. FM-MED-025: the floor shall have a drain plug at the rear low point so the cell can be hosed; electrical items in the cell shall be IP67. FM-MED-026: after a CBRN exposure the filter canisters are discarded, the cell is ventilated for 30 min with the rear door open, then wiped; no full CBRN decontamination of the vehicle exterior is claimed or designed for.

## 11. Medical standards referenced

| Standard | Use here | Status |
|---|---|---|
| STANAG 2040 / AMedP-8.1 (NATO litter) | litter envelope 2290 x 560 mm, pole 150 mm handle each end, pole spacing | NOMINAL DIMENSIONS CONFIRMED from standard summary; the exact edition of AMedP-8.1 and its pole diameter and stirrup spacing figures are TO VERIFY against the issued text before rail design is frozen |
| STANAG 2040 stacked litter spacing | vertical clearance between stacked litters | Geometry (unchanged since V3) CALCULATED (spec.json `litters`): stack pitch 450 mm in the 1000 mm cell, 390 mm clear above the lower litter and 400 mm above the upper, against the 350 mm package minimum (`params.litter_clear_min_m`). The clear heights are at or just below the usual 400 to 450 mm; the edition of the stacked-litter spacing figure in STANAG 2040 is TO VERIFY against the issued text. |
| EN 148-1 | 40 mm filter thread | confirmed |
| ISO 80601-2-69 / EN ISO 10524 | oxygen regulator and flowmeter | confirmed as applicable class; part not selected |
| ISO 10079-1 | medical suction | confirmed as applicable class |
| MIL-STD-1472 / STANAG 2040 handling | glove-operable controls, lifts | design intent |

## 12. Open items and limitations

1. Cold case: no thermal model of the cell for heating; pad duty cycle, casualty skin temperature and interior air temperature at -30 C are unknown. The runtime figures assume 100 % pad duty. Hot case (V4, section 2a): a steady-state, sensible-heat balance gives 39.5 C in the cell at +45 C ambient with the cooling kit, 53.4 C without. The film coefficients, absorptance, shading, internal loads and the 1.0 kW kit capacity are ASSUMED (the last is the owner's figure); latent load, thermal mass and transients are not modelled; the +50 C ambient of FM-SYS-060 is not computed. The margin to the 40 C limit is 0.5 K. With the genset off (silent legs, LOADING, generator failure) the kit does not run and the cell is not cooled.
2. The 50 mbar overpressure setting costs 188 W and 2.9 kN on the rear door; 5 mbar is the usual collective-protection value. Decision needed; the fan budget (80 W) only closes at 5 mbar.
3. Resolved at V3: the cell internal height is 1000 mm and the litter stack pitch 450 mm (beds 150 / 600 mm), giving 390 mm and 400 mm clear above the litters (minimum 350 mm). This is observation and oxygen clearance; it still does not allow in-transit treatment, and nobody rides in the cell.
4. Oxygen: one 2 L cylinder gives 63.4 min at 6 L/min and does not cover the 80 min return leg; two cylinders (126.8 min) do. Two casualties at 6 L/min each (63.4 min with both) or 15 L/min (50.7 min with both) are not covered for the full trip. The compressibility factors are now from the reference equation of state; cylinder temperature other than 20 C changes the contents and is not modelled. The cylinders are in the 60 kg kit allowance, not in the mass model separately.
5. Filter pressure drop (400 Pa), fan efficiency (40 %) and CO2 generation (0.25 L/min per person) are assumptions in `electrical.py` section A.
6. No ballistic, blast or FEA work on the cell; isolator and litter retention loads are hand calculations (doc 08) or design intent. The telescoping slide rails, support leg and floor anchorage are not calculated.
7. No cost estimate; all medical items are generic categories, not part numbers.
8. AMedP-8.1 edition and exact litter hardware dimensions are to be verified against the issued standard before the rail drawings are released.
9. No attendant is possible; this vehicle moves casualties, it does not treat them. The medical authority must accept that explicitly.
12. The rail height of about 800 mm on hard standing (section 8, rails on the door sill line) is about 50 mm above the comfortable carry band (600 to 750 mm) and is not yet demonstrated with 95 kg dummies on soft ground; a drop step or a lower rail position is the fallback if T-HF-01 fails on it.
16. The support-leg range of FM-MED-029 is re-set at V4 final to 500 to 850 mm (was 400 to 750 mm, set for the earlier 700 mm rail, which did not reach the ground from the about 800 mm rail). The 850 mm maximum leaves about 50 mm over the hard-standing rail height for a downhill slope or a dip under the foot plate; the range is DESIGN INTENT, no leg is designed or load-tested, and the rail itself stays about 50 mm above the comfortable carry band (item 12).
17. Gate before door (FM-MED-031): the order is procedural only; nothing in the vehicle logic (doc 05) enforces it; the gate's swing clearance to the rear bay lid is tolerance-critical (V5 value: `cad/README.md`).
18. Exhaust to intake (FM-MED-008): 3.466 m between ASSUMED positions (> 3 m); no plume analysis; measured CAD distance: see `cad/README.md`.
19. Side-hatch access through the 0.60 m side cage (section 8) is not demonstrated.
20. With the 17.9 kW variant genset the cooling kit is shed on firm-field cruise; on that leg the cell tends towards the 53.4 C kit-off value at +45 C ambient.
21. Loading gate with the bay standoff hood: hinge, latch and opening assist not designed; two-person gate operation until then (doc 12 FM-HAZ-37).
11. The intake shutter (FM-MED-028), added at V2 for the obscurant dischargers of doc 13; its actuator, seal and fail-open behaviour are not designed, and smoke entering through the open rear door during loading is not addressed by it.
10. FM-SYS-042 (2.5 h at 4 L/min, two 2 L / 200 bar cylinders): CALCULATED 760.8 L usable, 3.17 h. Not verified by test (T-LS-01).
13. No test of any kind has been performed.
14. Cooling kit (section 2a): no unit is selected; the 600 W electrical draw, 1.0 kW capacity at +45 C and 14 kg are allocations. Its duct shares the ventilation intake; how the duct is arranged with the obscurant intake shutter (FM-MED-028) is not designed.
15. Resolved at V4: the V3 item "no active cooling, cell temperature above 40 C ambient OPEN" is closed for the genset-running case by the cooling kit (FM-MED-030); the limits in item 1 remain. The V3 strap utilisation of 0.93 is closed by the 6.5 kN straps (FM-MED-021, doc 08).
