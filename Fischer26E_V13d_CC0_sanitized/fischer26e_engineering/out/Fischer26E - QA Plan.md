# Fischer 26E — Quality plan (revision 13, generated)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

**Status: TRL 2.** This plan says what is inspected, measured and recorded on every airframe, pack and recovery set, and what
decides acceptance. Every limit is the package's own number (the module that owns it is named in each row); none has yet been
applied to a built article. Roles are the owner's to assign; the plan names functions, not people.

## 1. Scope and principle

Quality on the 26E is a measurement problem: the design is analysis, so every article is accepted by measuring the quantities the
analysis rests on, against the band the analysis tolerates. The acceptance test procedure (ATP) of `mfg` is the inspection record;
a line outside its band is a nonconformance, not a note. Nothing measured is typed into prose: measured values enter the package
through `cell_bench_reduce.py` (cells) and the build record, and the design is re-run.

## 2. Incoming inspection

| item | what is checked | by | acceptance |
|---|---|---|---|
| cells (lot) | the 14-day screen C1–C7, C9–C11 of `cell` on 30 cells from 2 lots | bench, `cell_bench_reduce.py` | each test's acceptance number in `cell`; a lot failing C2 or C3 is rejected |
| laminate (batch) | 426 coupons per the G1 phase of `ftp`: tensile, compression, ILSS at RT and cold | coupon lab | `lam` allowables at the R-LAM-14 band |
| turret, radios, Starlink, Cube, Jetson | serial, firmware version, vendor ATP sheet, boresight at ATP-33/34 | receiving | serial recorded against the airframe; firmware per the configuration table below |
| canopy, cutters, airbag | lot certificates, cutter delay bench (ATP-40a–c), fabric lot strength | receiving | `rec` limits in the ATP rows |
| pyrotechnic cutters | lot, date, storage temperature log | magazine | within shelf life (ASSUMED 3 y, vendor sheet governs) |

## 3. Build record

One build record per airframe, pack and recovery set, carrying: part and lot numbers of every row of the `mass` parts list; cure
records (time, temperature, vacuum) per laminate; fastener torque per `sd` joint; the ATP sheet with every line's measured value; the
configuration table; photographs at closure of every bay. The record is the article's identity; an airframe without one is scrap.

## 4. Acceptance test procedure (`mfg.ATP`, 52 lines, 30 h at 0.5 h/line ASSUMED)

| id | item | method | acceptance | source |
|---|---|---|---|---|
| ATP-1 | aircraft mass, full set, pack fitted | 3-point scales | 61.85 – 68.36 kg | this BOM +/-5% (R-LAM-14 band) |
| ATP-2 | aircraft mass, pack removed | 3-point scales | 45.58 – 50.38 kg | this BOM less the pack module |
| ATP-3 | CG, full set (x/MAC) | 3-point scales, datum C | 0.128 – 0.378 MAC | static margin 0.05-0.30 on x_np 0.428 (pd.cg_envelope, sd) |
| ATP-4 | CG, salvage gimbal, no Starlink, masts off (x/MAC) | 3-point scales | 0.128 – 0.378 MAC | the lightest fit in pd.cg_cases() |
| ATP-5 | wing proof +4.50 g: applied root moment, one wing | whiffletree, Schrenk | 1565 – 1629 N m | sd.spanwise_loads, held 3 s |
| ATP-6 | tip deflection at +4.50 g | tip transducer | 82.87 – 139 mm | flutter's band about 108 mm on this wing (R-FLUT-PROOF) |
| ATP-7 | permanent tip set after unloading | tip transducer | <= 2.78 mm | 2% of the band top |
| ATP-8 | tip deflection at -2.28 g | inverted whiffletree | -70.56 – -42.07 mm | flutter's box at the negative limit |
| ATP-9 | GVT: wing first bending | shaker, soft supports | 6.112 – 7.471 Hz | flutter F1_BEND, GVT_TOL (R-FLUT-GVT-1) |
| ATP-10 | GVT: tail heave on the booms | shaker | 4.538 – 5.546 Hz | flutter F_TAIL_HEAVE |
| ATP-11 | catapult shoe pull, proof at limit | pull rig, held 3 s | 3758 – 3834 N | max(pd launch g, ops peak at the corner) x 65.11 kg (the heavier of MTOW and the BOM) |
| ATP-12 | catapult shoe permanent set | dial gauge | <= 0.1 mm | ASSUMED |
| ATP-50 | root lug (fitting pad) cured thickness, each pad (24 plies) | micrometer at 4 points | 5.578 – 6.519 mm | lam t_req 5.58 mm (ETW soak, fitting factor) to lam ROOT_FIT_T 5.93 mm + the ply band |
| ATP-13 | tail incidence, each boom | inclinometer on the jig datum | -5.6 – -5.4 deg | sd.I_TAIL_DEG +/- the GD&T tolerance |
| ATP-14 | wing incidence, L and R root | inclinometer to datum A | 5.9 – 6.1 deg | pd.INCIDENCE |
| ATP-15 | wing incidence, L-R difference | inclinometer | <= 0.05 deg | ASSUMED half band |
| ATP-16 | aileron throw, each direction | protractor at the hinge | 19 – 21 deg | sd.DA_MAX |
| ATP-17 | elevator throw, each direction | protractor at the hinge | 24 – 26 deg | sd.DE_MAX |
| ATP-18 | rudder throw, each direction | protractor at the hinge | 24 – 26 deg | sd.DR_MAX |
| ATP-19 | free play, every surface | dial gauge at the trailing edge | <= 0.25 deg | ASSUMED |
| ATP-20 | aileron balance mass, each | scale | 262.3 – 289.9 g | flutter M_BAL_AIL_EACH (R-FLUT-AIL-BAL) |
| ATP-21 | cell grading: capacity about the lot median | grader, 0.5 C | -2 – 2 % | ASSUMED |
| ATP-22 | pack usable energy, +25 C, 0.2 C to cut-off | pack cycler | >= 4560 Wh | the 1.5 h mission at this BOM's 65.11 kg (A-42); nominal 4,700 Wh leaves 140 Wh (+3.1%; +5.6 min on station) |
| ATP-23 | pack usable energy, -20 C soak, 0.2 C | chamber + cycler | >= 3290 Wh | ASSUMED 70% of nominal; the heater-failure case (R-PD-CELL) |
| ATP-24 | insulation, pack +/- to airframe at 500 V DC | megger | >= 1 MOhm | max(ISO 6469-1 100 ohm/V, production 1 MOhm) |
| ATP-25 | series-group voltage spread after balance | BMS readout | <= 20 mV | ASSUMED |
| ATP-26 | BMS over-current trip | load bank | 84.73 – 120 A | above the R-PD-MOTOR climb current (install I_MAX_A), below install's fuse |
| ATP-27 | pack module mass | scale | 16.27 – 17.98 kg | install + env |
| ATP-28 | pack heater film resistance | 4-wire ohmmeter | 3.968 – 4.85 ohm | V_BUS_NOM^2 / env P_FILM_W 423 W |
| ATP-29 | pack heater set-point | NTC + chamber | 3 – 7 C | env T_SET_PACK_C (R-PD-PACK-T) |
| ATP-30 | pitot heater power at bus voltage | wattmeter | >= 14.01 W | env P_PITOT_ICING_W (R-ENV-10) |
| ATP-31 | pitot-static leak at 532 Pa | pressure hold, 1 min | <= 5.32 Pa | 1.5 x q at V_D |
| ATP-32 | indicated airspeed error, 3 points to V_D | reference manometer | -0.5 – 0.5 m/s | ASSUMED |
| ATP-33 | EO-to-MWIR boresight registration | collimator target | <= 85.91 urad | one MWIR IFOV at the N6's 175 mm |
| ATP-34 | turret-to-INS boresight residual after calibration | surveyed targets | <= 0.03 deg | isr GEO_BORESIGHT |
| ATP-35 | turret ring tilt as installed | inclinometer to datum A | <= 0.5 deg | GD&T, the calibratable range |
| ATP-36 | Starlink sky view: highest obstruction elevation | inclinometer from the dish centre | <= 40 deg | loft STARLINK_SKY_ELEV |
| ATP-37 | Starlink uplink throughput on the ground | iperf to the GCS | >= 11.2 Mbit/s | sys UPLINK_NEED_MBPS |
| ATP-38 | recovery pack mass | scale | 5.998 – 6.629 kg | rec m_para |
| ATP-39 | packed canopy volume | displacement | <= -6.064 L | rec bay_volume() (R-REC-5) |
| ATP-40a | reefing cutter delay, stage 1 (2 cutters) | firing on the bench | 2.95 – 3.05 s | rec DELAYS |
| ATP-40b | reefing cutter delay, stage 2 (2 cutters) | firing on the bench | 2.45 – 2.55 s | rec DELAYS |
| ATP-40c | reefing cutter delay, stage 3 (2 cutters) | firing on the bench | 6.45 – 6.55 s | rec DELAYS |
| ATP-41 | pilot-chute spring launch velocity | high-speed video | >= 8 m/s | rec PILOT_SPRING_V |
| ATP-42 | airbag pre-fill time to rec's pressure | stopwatch + gauge | <= 10 s | rec P_PREFILL 500 Pa |
| ATP-43 | motor braked, prop folded after the recovery command | tachometer | <= 100 rpm | within 2.0 s (R-INSTALL-1) |
| ATP-44 | propeller residual unbalance | balancing stand | <= 2.171 g mm | G6.3 at 3,567 rpm (R-INSTALL-3) |
| ATP-45 | pack swap, no tools | stopwatch | <= 180 s | R-INSTALL-8 |
| ATP-46 | static thrust, full power, SL-corrected | thrust stand | >= 144.8 N | prop, less its BEMT optimism |
| ATP-47 | GNSS C/N0 loss, every transmitter keyed | receiver log | <= 3 dB | ASSUMED |
| ATP-48 | C2 packet loss at 100 m with 10 dB inserted | range check | <= 1 % | sys FADE_MARGIN_DB |
| ATP-49 | magnetometer deviation, motor at cruise current | compass swing | <= 5 deg | ASSUMED |

### First flight of each airframe (9 lines)

| id | item | method | acceptance | source |
|---|---|---|---|---|
| FF-1 | mean surface wind at launch | anemometer | <= 10 m/s | ops W_LAUNCH_MAX |
| FF-2 | mean crosswind at launch | anemometer | <= 2.323 m/s | ops (R-SD-XWIND) |
| FF-3 | pack temperature at launch | BMS | 5 – 45 C | env (R-ENV-8) |
| FF-4 | state of charge at launch | BMS | >= 95 % | ASSUMED |
| FF-5 | climb gradient after release | air data log | >= 8 % | pd CAT_CLIMB_GATE |
| FF-6 | cruise elevator trim | servo log | -5.294 – -1.294 deg | sd.trim at the full-set CG |
| FF-7 | station power at V_C | BMS power log | 1163 – 1574 W | pd.mission_energy at this BOM's mass (pd's 1368 W at MTOW) |
| FF-8 | recovery deployment height AGL | log | 270 – 310 m | rec H_DEPLOY_NOM |
| FF-9 | sink under canopy, design field | log | 4.279 – 5.23 m/s | rec V_SINK_DESIGN_FIELD |

## 5. Configuration table (from `icd`)

| item | version | file |
|---|---|---|
| ArduPlane | Plane-4.7.1 | fischer26e.param (operations), fischer26e_flighttest.param (overlay, test airframe only) |
| Lua scripts | fischer26e_recovery.lua, fischer26e_icing.lua | fischer26e_motorout.lua is R-MODES-4, not yet written |
| mission files | fischer26e_sortie.waypoints, fischer26e_rally.waypoints | re-anchored per sortie (nav R-NAV-7) |
| Jetson | nav manager (image-referenced / VIO, EKF source-set switch), mission manager (degradation ladder), mesh/FHSS/whitelist manager | R-NAV-4, R-MODES-5; no vendor cloud, no OTA (radio security 3) |
| radio firmware | hash-checked before every flight | radio security 3 |
| manifest | 26E-LE-PIN-MANIFEST.sha256 | every module and parameter file pinned; R-MODES-6 hash check at pre-flight |

A change to any row re-opens the ATP lines that depend on it (parameter set: ATP-32, -43, -47, -48, FF-5 to FF-9 at minimum).

## 6. Qualification programme gates (`ftp`)

| phase | depends on | what is done | pass |
|---|---|---|---|
| G1 materials | none | cut and test the 426 coupons of lam's programme; weigh a laid-up wing panel and a pod section | allowables at or above lam's; panel mass within 5% of mass's row |
| G2 energy | none | the Si-anode cell on the bench at +25, -20 and -40 C; a 12S20P pack through ATP-22 and a nail test | usable Wh/kg at or above pd's 274; no propagation |
| G3 propulsion | G2 | motor and ESC on a dyno at the hot-field climb point; whirl rig for the folding prop | winding below 150 C (A-46); prop balanced |
| G4 structure | G1 | static test of the wing to limit and ultimate; shoe to the corner peak; boom tube torsion | no failure below 1.5 x limit at n 4.50 |
| G5 GVT | G4 | ground vibration test of the full aircraft, turret fitted | wing and tail-boom modes inside flutter's bands; notch centres re-pinned |
| G6 recovery | none | 10 function drops from a helicopter or a carrier at MTOW (rec's reefing schedule, the airbag, the proud turret) gate the first flight; the reliability demonstration of 230 failure-free drops (sys's 1e-02 at 90%) continues through F1-F4, 2302 for the qualified rate | opening load below 4.50 g; touchdown below 5.0 m/s; no stow or bag failure |
| G7 environment | none | bay and pack in the chamber at -40 C with the film heaters; the turret's cool-down at +50 C | parts above their floors after the 30 min warm-up; the bay's hot side (R-ENV-12) resolved |
| G8 avionics | G5 | HIL of the whole state machine and the failsafe matrix; compass swing at cruise current; antenna pattern cut; the jammer bench; the C2 and mesh range on the ground | modes' matrix, ATP-49, R-RELAY-11, R-NAV-6, R-SYS-15 |
| R1 rail | G4 | dummy-mass shots from a low pressure up to the corner (17.6 m/s); then the aircraft restrained; then the aircraft free with the motor off and the canopy armed | exit speed within 3%, peak below 6 g on the carriage |
| F1 first flights | G2, G3, G5, G6, G7, G8, R1 | FBWA on the handset inside 3 km, 580 m AGL, 15.4-17.3 m/s EAS, bank <= 30 deg, 20 min, canopy at the field (every landing is a canopy landing) | trim and control response as dyn/fcs predict; the canopy sequence as rec |
| F2 envelope | F1 | speed to V_Cmax 21.7 m/s EAS, bank to 31 deg, the power-on/off trim step, AUTOTUNE levels 4-6, stall approach at altitude, the climb gradient | trim step at or below 2 deg (A-39) or the tail moved; no flutter sign to 21.7 m/s EAS (V_D 24.1 cleared on the GVT model to 28.9) |
| F3 autonomy | F2 | AUTO from the rail: NAV_TAKEOFF, the climb loiter, a short station, the glide at V_Cmax, the rally loiter and the Lua release; the time ceiling exercised once | glide-down 31 min and 94 Wh within 10% (the SITL read 155 Wh); release inside 1.5 loiter radii |
| F4 altitude | F3 | the station height in steps 580, 1000, 2000, 3200 m AGL; airspeed calibration at each; the turret's jitter and NIIRS at the station | climb time and station power within 5% of pd |
| F5 endurance | F4 | the design sortie: 1.5 h on station with relay and mapping on, at ISA | on station >= 1.5 h, landing with >= 10% of usable |
| F6 denial | F3 | GNSS cut on the switch at the station (65), then both links cut: the mission continues, the release at the rally inside the zone of 0.86 km on the image chain | R-NAV-1, R-NAV-4, R-NAV-5 |
| F7 links | F4 | mesh range by waveform at the station over a ground mast; the Starlink's tracking and re-acquisition in the orbit; the uplink under load; the antenna pattern against 3.9 | R-RELAY-3/9/11, R-SYS-8 |
| F8 wind | F4 | a ground-fixed orbit in a measured 15 m/s or more at the station height | track error <= 1 orbit radius, bank <= 45 deg, power within 5% of 1447 W |
| F9 cold | F5, G7 | the arctic corner: a -40 C ground soak and a station at the -40 C air | station >= 1.5 h with the heaters |
| O1 overwatch | F5, F6, F7 | 24 h of continuous station with ops's fleet of 4 aircraft and 7 packs | no gap longer than the handover; the sortie rate as ops |

61 flights, 93 h, 230 canopy drops (2302 qualification), 42 pack cycles.
No phase starts before its dependency's report is signed.

## 7. In-service inspection and life

Intervals follow the Miner sum in `flutter.FATIGUE`, accumulated over the 1000-sortie design life
(life = 1000 / D, `flutter.life_sorties`) and the pack fade budget of `cell` (3.0% energy, about 101 cycles at the
class rate until C8 measures it). The operating manual carries the inspection table; a pack is retired when its measured usable
energy at +25 °C (ATP-22 repeated) falls below the announcement by the fade budget.

| location | Miner sum over the design life | life, sorties |
|---|---|---|
| root_bolt | 1.69e-06 | 590,833,740 |
| cap | 2.72e-07 | 3,673,238,693 |
| shoe_bearing | 1.61e-07 | 6,230,183,132 |
| pack_retention | 9.27e-08 | 10,785,408,047 |
| boom | 4.96e-08 | 20,172,436,199 |
| shoe_bolt | 0.00e+00 | no damage at limit load |

## 8. Nonconformance

A measured value outside its band stops the article. Disposition is one of: rework and re-measure; use-as-is with a re-run of the
owning module at the measured value and a signed note that the design still closes (the claims ledger must still verify); scrap.
Every nonconformance is logged with the ATP line, the value, the disposition and who signed it. Use-as-is on a structural line
(ATP-5 to -12, -50) or a recovery line (ATP-38 to -42) requires the owner's signature.

## 9. Calibration

Scales, inclinometers, the reference manometer, the megger, the pack cycler, the thrust stand and the cutter-delay timer are
calibrated to a traceable standard at an interval the owner sets (ASSUMED 12 months); a measurement with an out-of-date instrument
is void.

## 10. Records and retention

Build records, ATP sheets, nonconformance log, cell bench CSVs and flight logs are kept for the life of the airframe plus a period
the owner sets (ASSUMED 10 years). They are the evidence base for the SORA OSOs #02, #03, #07 (`sora`).

## 11. What this plan does not do

It does not assert conformance to any design or production standard (no OSO #04 claim), it has not been applied to any article,
and the ASSUMED intervals above are the owner's decisions to make.

Generated by `make_26e_qa.py`; MTOW bound to `pd` (65.08 kg).
