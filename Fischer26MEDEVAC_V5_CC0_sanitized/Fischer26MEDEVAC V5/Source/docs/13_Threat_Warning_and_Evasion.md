Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Threat Warning and Evasion

| Field | Value |
|---|---|
| Document | FM-DOC-13 |
| Revision | V5 final (re-baseline): gross mass re-rendered (4638 kg); no change to the subsystem, which stays sensor-only with NO weapon and NO automatic targeting. V5: adds section 4a (why warning, smoke and abort matter more given the V5 blast protection limit) |
| Date | 2026-11-05 |
| Source of numbers | `model/spec.json` (`params.m_threat_warning`, `params.aux_load_w`, `params.hotel_genset_on_w`), `model/electrical.json` (`power_budget_w.hotel`, `power_budget_w.load_shed_priority`, `aux_battery`), `model/mast.json` (`timeline`), `model/blast_sdof.json` (`protection_statement`) |
| Status | Concept. No sensor selected, no range measured, no discharger fired. |

## 1 Purpose and scope

This document defines the threat warning and evasion subsystem: sensors that detect an approaching FPV-class unmanned aircraft, four obscurant dischargers, and the ABORT_TO_COVER state of doc 05 section 6. Requirement IDs are FM-TWS-nnn; parents are FM-SYS-120 to -125 in doc 01.

**Scope exclusion.** The subsystem is sensor-only: no weapon, interceptor, jammer, directed-energy device or fire-control function. Nothing in it computes a firing solution or aims at a target. The only stores are screening grenades, which form a screen around the vehicle and are not directed at the detected object. No kinetic or electronic response exists or is provided for anywhere in the vehicle.

| ID | Requirement |
|---|---|
| FM-TWS-001 | The subsystem shall contain no weapon, no fire-control function and no automatic targeting, and shall reserve no interface for a kinetic or electronic effector. |
| FM-TWS-002 | The only reactions the subsystem can initiate shall be operator alert, speed change or drive to cover on the recorded track, door-hold and obscurant discharge. |

## 2 Sensors

| Sensor | Qty | Coverage | Output | Status |
|---|---|---|---|---|
| 24 GHz FMCW radar module | 2 (forward, rear, cage roof) | about 100 deg azimuth each; elevation OPEN | bearing, range, closing speed, confidence | DESIGN INTENT: 0.01 m2 RCS at 300 m; OPEN until measured (T-TWS-01) |
| Acoustic array, 4 microphones | 1 (cage roof corners) | 360 deg | bearing, confidence (FPV motor signature) | DESIGN INTENT; range OPEN |

| ID | Requirement |
|---|---|
| FM-TWS-010 | Sensors shall report at 10 Hz to the existing autonomy computer (AC), which fuses them into one threat list; no processor is added. |
| FM-TWS-011 | The AC shall confirm a threat only when its confidence exceeds a signed configuration threshold (default 0.7, OPEN) for two consecutive updates. |
| FM-TWS-012 | The two radar fields shall together cover not less than 180 deg of azimuth; the side arcs are acoustic only. |
| FM-TWS-013 | Radar emission shall stay in the 24.0 to 24.25 GHz ISM band and shall be switchable off by the operator, leaving the acoustic array alone. |
| FM-TWS-014 | Loss of either sensor shall be reported and shall not affect any other vehicle function. |
| FM-TWS-015 | With the overwatch mast raised, the AC shall pass every unconfirmed radar or acoustic detection to the Fischer26E-LE gimbal as a cue (doc 16 FM-MST-032); the gimbal shall not be an input to discharger pair selection or firing (FM-MST-002). |

## 3 Obscurant dischargers

Four 66 mm tubes on the cage roof frame, two forward and two rearward at about 45 deg off the axis, elevation about 30 deg (OPEN), one visual plus infrared grenade each, fired electrically at 24 V.

| ID | Requirement |
|---|---|
| FM-TWS-020 | The four tubes shall mount on the cage roof frame (doc 09 section 3.5) and come off with the roof panel. |
| FM-TWS-021 | Grenades shall be visual plus infrared screening type in a 66 mm NATO-pattern cartridge; type OPEN pending the user's stores policy. |
| FM-TWS-022 | Each tube shall have its own bridgewire circuit; a salvo is one pair, never all four. |
| FM-TWS-023 | The firing circuit shall be energised only with (a) the mechanical safe/arm key on the hull in ARM, (b) an operator arm command refreshed within 60 s, and (c) a VC state that permits firing; (a) and (b) are hardware in series. |
| FM-TWS-024 | Automatic fire shall occur only in ABORT_TO_COVER, above the confidence threshold, with the vehicle stationary or at creep (5 km/h or less). |
| FM-TWS-025 | Operator-commanded fire shall be a guarded two-action command. |
| FM-TWS-026 | Firing shall close the ventilation intake shutter for 120 s (doc 12 FM-HAZ-17) and shall be logged with bearing, state and sensor data. |

## 4 Detection-to-reaction timeline

Worked example, DESIGN INTENT only: an FPV closing at 30 m/s; confirmation 1 s, state change 0.5 s, smoke bloom 2 to 4 s.

| Detection range | Time to arrival | Left after confirmation and state change | Screen formed before arrival |
|---|---|---|---|
| 300 m (design intent) | 10 s | 8.5 s | yes, 4.5 to 6.5 s of screen |
| 150 m | 5 s | 3.5 s | marginal, 0 to 1.5 s |
| 100 m | 3.3 s | 1.8 s | no |

**Gimbal cue handoff (optional overwatch mast, doc 16).** With the mast raised (only in LOADING or HALT), every radar or acoustic detection below the confirmation threshold is passed to the Fischer26E-LE gimbal as a cue: bearing, and elevation where the radar gives one. The gimbal slews (3 s worst case at the ASSUMED 60 deg/s), searches the cue with its 12.6 deg IR field, which covers the +/-5 deg radar bearing error, then zooms the 2.44 deg EO field onto the IR track. An IR track inside the cue adds to the fused confidence; a clear cue does not lower it. At 300 m this leaves 7.0 s after a worst-case slew for the operator to see what the radar saw; at 150 m only 2.0 s. The gimbal track is sensor data only: it does not select or aim the discharger pair, which stays on the radar bearing (FM-TWS-033). ABORT_TO_COVER entered while the vehicle is stationary keeps the mast up, so the operator keeps the view of the threat at the moment it matters; the mast stows only when a motion command follows (FM-TWS-035, doc 16 FM-MST-031).

What this buys: at 300 m, an alert with bearing, a speed change, a drive to cover if one is within 150 m, and a screen formed before arrival that degrades a video-guided pilot's view and an IR seeker's lock in the last seconds. What it does not buy: it does not stop a drone already in its terminal dive on a chosen aim point; at 150 m the screen is not reliably formed in time and only the alert and speed change act; at 100 m it produces a log entry. Every range is unmeasured.

## 4a Why warning, smoke and abort matter more at V5

The V5 blast screening (doc 17, `blast_sdof.json` `protection_statement`) changes what this subsystem is for. Until V4 the package stated that the capsule stops a 1 to 3 kg FPV HE warhead; that statement is withdrawn. The screening says that **no capsule face stays within moderate damage against its reference FPV threat**, and that at the heavy-damage / no-breach threshold:

| Face | Reference threat | Largest charge within no-breach (kg TNT eq.) | Result at the reference threat |
|---|---|---|---|
| Roof (8 mm, 7 stiffeners, 0.50 m cage standoff) | 1.5 kg top attack on the roof cage | 0.15 (plates 1.71, stiffeners 0.15) | plates within no-breach; stiffeners beyond |
| Sides (6 mm, 0.60 m standoff) | 0.5 kg at the side cage | 0.21 | beyond no-breach |
| Ends (6 mm, 0.40 m standoff) | 0.5 kg at the end cage | 0.049 | beyond no-breach |
| Rear door (0.40 m standoff) | 0.5 kg at the end cage | 0.25 | beyond no-breach |

So once a warhead of the reference class detonates on the cage, the casualties are exposed: the armour is not expected to keep the cell wall within the no-breach threshold on the sides, ends or door, nor the roof stiffeners. The only parts of the system that act **before** detonation are the ones in this document: the warning, the speed change and drive to cover, the door-hold and the smoke. The reasons they now carry more weight:

1. **Not being hit is now the main protection against FPV HE, not a supplement to armour.** A hit avoided or a warhead that bursts further away is worth more than any plate change inside the 600 / 500 / 400 mm standoffs. The screening already takes the worst burst distance between the cage and 3 m, so a burst on the cage itself is inside what it covers; what it cannot cover is a warhead that is never fired at the vehicle or detonates far away, which is what warning and evasion aim for.
2. **The loading halt is the most exposed moment.** The vehicle is stationary, the rear door (the weakest face with the end walls, 0.25 kg within no-breach, 0.049 kg within moderate damage) is open or about to be, and the loaders stand behind it. The smoke pair fired from LOADING spoils a video-guided pilot's view of exactly that aim point, and the door-hold keeps a loaded casualty behind the latched door rather than an open aperture.
3. **The abort to cover moves the vehicle off the point the pilot is diving on.** A speed re-draw and a cover drive change the aim point late in the approach; against a manually flown FPV this can turn a hit on the cage into a near miss on the ground, which for a 0.5 to 1.5 kg charge is the difference the table above is about.

What does not change: none of this stops a drone already in its terminal dive (section 4), detection ranges are unmeasured, and smoke takes 2 to 4 s to form (DESIGN INTENT). At 150 m the screen is marginal and at 100 m there is none. The subsystem buys seconds; with the V5 protection limit those seconds are the main thing standing between the casualty and the warhead. Operators shall therefore treat a threat alarm during loading as a reason to close the door and move or smoke, not to finish loading, unless the casualty outside is in greater danger than inside (doc 14 section 6).

## 5 Control logic (ABORT_TO_COVER)

| ID | Requirement |
|---|---|
| FM-TWS-030 | ABORT_TO_COVER shall be a state of the FM-05 state machine, entered from any driving state or LOADING on confirmed threat, exited to the previous state (previous speed restored) after 90 s without confirmed detection or on operator override. |
| FM-TWS-031 | On entry the operator shall be alerted with bearing, range if available, closing speed and confidence, repeated every update. |
| FM-TWS-032 | From a driving state the VC shall re-draw the velocity command uniformly from 5 to 15 km/h every 3 to 6 s, never above the previous state's limit; if an operator-tagged cover waypoint exists within 150 m along the recorded track the AC shall drive to it and stop. The vehicle shall not leave the track. |
| FM-TWS-033 | From LOADING the VC shall fire the pair facing the threat (subject to FM-TWS-023, -024); with a casualty aboard the rear door shall be held closed and a door-open request refused, manual latches and in-cell e-stop unaffected (FM-SYS-093); with the cell empty, loading continues under the screen. |
| FM-TWS-034 | The operator shall be able to override every action of the state at any time by selecting any mode or by e-stop; overrides are logged. |
| FM-TWS-035 | With the overwatch mast up (LOADING or HALT), entry to ABORT_TO_COVER shall not stow the mast. Any motion command in the state (speed re-draw of FM-TWS-032 when entered from HALT, cover drive, operator drive) shall first stow the mast, and torque shall be released only when the stowed-and-locked switch closes (doc 16 FM-MST-022); a cover drive from HALT therefore starts up to 10 s after the command (stow requirement on the mast drive, doc 16 FM-MST-011). |

## 6 Interfaces

| Interface | Definition |
|---|---|
| Radar modules to AC | CAN B, M12 A-coded; 24 V threat radar branch (doc 04 section 5) |
| Acoustic array to AC | roof front-end unit, Ethernet M12 X-coded; 24 V acoustic branch |
| AC to VC | threat list in the existing 10 Hz status frame; only the VC commands the state and firing outputs |
| Firing circuit | 24 V, four bridgewire outputs from a CAN B I/O node in series with the safe/arm key and the arm relay; own 5 A fuse; shunted to ground in SAFE |
| Safe/arm key | captive key switch, rear left hull beside the MSD cover (doc 09 FM-ICD-026); removable only in SAFE; state on CAN B |
| Mechanical | four tubes on the cage roof longitudinals, off with the roof panel |

## 7 Mass and power

| Item | Value | Source |
|---|---|---|
| Mass: radars 2 x 1.5 kg, acoustic array 1 kg, 4 dischargers and mounts 14 kg, 4 grenades 6 kg, cabling 1 kg | 25 kg | `params.m_threat_warning`, BOM line "Threat warning" |
| Gross mass | 25 kg for this subsystem plus its share of margin and battery; gross is 4638 kg | `performance.gross_mass_kg` |
| Hotel load: radar 2 x 40 W, acoustic and processing 70 W | 150 W of the 825 W hotel load (600 W base + 150 W threat warning + 25 W overwatch gimbal + 50 W reserve); with the genset running the hotel is 1425 W because the 600 W cooling kit is added, the threat warning share is unchanged | `power_budget_w.hotel`, `hotel_genset_on_w`, `params.threat_warning_w` |
| Aux battery on full hotel load | 1.05 h at 825 W (cooling kit never on the aux battery). Load-shed order (FM-ELE-011, V4): 1 cooling kit, 2 gimbal, 3 acoustic processing, 4 cameras and lights, 5 comms, 6 compute, 7 radar, 8 ventilation, 9 heating pads; the acoustic channel goes early and the radar is kept until after compute | `aux_battery.runtime_h_full_hotel`, `power_budget_w.load_shed_priority` |

## 8 Safety

The dischargers are pyrotechnic stores: storage, handling, misfire and UN class are in doc 12 (FM-HAZ-15 to -17); they are installed last, after HV commissioning (doc 11 step 3.13). With the key removed no software action can fire them. A false detection in LOADING fires a pair above the loaders (residual risk FM-HAZ-16 until the grenade's muzzle blast and trajectory are known). Smoke ingress is prevented by shutting the intake on fire; 120 s on cell air is inside the 18.8 min CO2 margin (`ventilation.co2_minutes_to_alarm_no_vent`). Since V4 the cooling-kit air enters downstream of the same shutter (doc 09 FM-ICD-045), so in hot weather the cell is also without cooling for those 120 s; the temperature rise in 120 s is not calculated.

## 9 Test hooks

Tests T-TWS-01 to -04 are in doc 10 section 4.13. Hooks: a 10 Hz raw-detection log, a simulated-threat injection on the maintenance port, a firing-circuit test mode driving each bridgewire into a lamp load with tubes empty, and the cover-waypoint tag.

## 10 Open items and limitations

1. No radar module has been selected; 300 m against 0.01 m2 RCS is a design intent, not a datasheet value, and may not be achievable at 24 GHz ISM power.
2. Detection range is unmeasured for both sensors; T-TWS-01 gives the first number.
3. Fibre-optic-guided FPVs have no RF emission to detect; neither sensor here relies on RF emission, but the acoustic range against a radio-silent drone is OPEN.
4. The obscurant does not stop a drone already in its terminal dive (section 4).
5. The false-alarm rate is unknown (birds, friendly drones, vehicles, gunfire); a false abort in LOADING holds the door closed on a casualty and fires pyrotechnics beside the loaders (T-TWS-02).
6. The cover-waypoint source is the operator tag only; AC detection of cover is OPEN.
7. Grenade type, trajectory, bloom time and screen duration are OPEN.
8. The 70 W processing allocation adds to the 120 W compute budget flagged OPEN in doc 05.
9. Whether a red-cross-marked vehicle may carry obscurant dischargers is a legal and policy question for the user; OPEN.
10. No cost estimate, no part numbers, no EMC assessment of the 24 GHz emitters.
11. The gimbal cue handoff (section 4, doc 16) is useful only at a stationary halt with the mast raised, only where the radar or acoustic array detects first, and rests on ASSUMED Fischer26E-LE slew and sensor data. Keeping the mast up through ABORT_TO_COVER (FM-TWS-035) keeps the view but delays any cover drive by the stow time (up to 10 s, a requirement on a mast drive not yet selected), and the raised mast stays visible during the threat.
12. Layout: the fibre bobbin sits on the capsule roof at the rear inside the cage, and the fibre leaves through a guide tube and a roller fairlead in the cage rear-gate top rail (doc 09 FM-ICD-009b); the rear radar module and the two rear discharger tubes shall clear the guide tube and the gate swing (positions and checks: `cad/README.md`).
13. The protection limit that makes this subsystem more important (section 4a) is itself a screening result (doc 17); if T-BLAST-02 lowers it, the case for warning and abort becomes stronger, not weaker. The subsystem's own performance (detection range, false-alarm rate, bloom time) is unmeasured, so the protection it adds cannot be quantified.
