<a id="fischer26e-cell"></a>
<!-- page: /chapters/fischer26e-cell.html | slug: fischer26e-cell -->

```yaml
id: "F.E-CELL"
title: Fischer 26E — The cell measurement: test matrix, acceptance numbers, the fade budget
cluster: FISCHER26
source: /chapters/fischer26e-cell.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-ENV", "F.E-RELAY", "F.E-FLUTTER", "F.E-OPS"]
related: ["F.E-INSTALL", "F.E-MFG", "F.E-FTP"]
influences: ["F.E-PD", "F.E-ENV", "F.E-SYS", "F.E-OPS"]
status: reference
trl: 2
```

## Fischer 26E — The cell measurement

*Source page:* `/chapters/fischer26e-cell.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-CELL
*Summary:* "It needs to be measured" (operator, 2026-11-02). The package cannot measure the cell; this module turns its own numbers into the measurement: the chain from the announced 372 Wh/kg to the 250 Wh/kg actually flown, the current and temperature profile the cycler must replay, twelve tests with an acceptance number each derived from the mission, the fade budget, the sensitivity of the aircraft to what the cell delivers, the sample, the equipment and the duration, and the mapping from each measured quantity to the package symbol it replaces. `cell_bench_reduce.py` reads the bench's CSV and prints those symbols. Computed by `fischer26e_cell.py`; this page is generated from it.

> **KEY TAKEAWAY:** The mission needs 97.0% of the announced cell energy at zero margin: the 5% design margin on station time is a **3.0% margin on energy** because the climb and the glide are fixed costs, so the cell may deliver 3.0% less than announced, new or aged, before the 1.5 h fails. That makes the cycle-life test (C8) a hard, short number: at an assumed 0.03%/cycle the cell reaches the budget in 101 cycles, about 10 packs per 1000-sortie airframe life. The screen (C1–C7, C9–C11, 30 cells from 2 lots, 14 days) answers whether the cell exists at the announced energy and delivers the mission profile (17.26 Wh per cell above 3.0 V) at +25, +5 and -20 °C; the life test runs about 26 days behind it. At 90% of the announcement the 1.5 h aircraft is 71.8 kg, at 80% 82.9 kg. Every measured quantity enters the package only through the reducer's printed symbols and a re-run of the pd/mass loop (R-CELL-5); no number is typed in.

### The test matrix

| id | purpose | cells | conditions | read | acceptance | replaces |
|---|---|---:|---|---|---|---|
| C1 | mass, dimensions, OCV on receipt | 30 | as received | g, mm, V | 62 g +/- 2% (the cell fraction rests on it); no cell outside the lot's 2-sigma | pd.BASELINE_CELL['mass']; PACK_CELL_FRAC |
| C2 | capacity and energy, standard rate | 10 | +25 C, 0.2 C CC discharge to 2.5 V after a 0.5 C CC-CV charge (IEC 62660-1 class) | Ah, Wh, Wh/kg | >= 23.04 Wh (372 Wh/kg) as announced; 97.0% of it is the zero-margin floor | pd.BASELINE_CELL['Ah'], ['Wh_kg'] |
| C3 | the mission profile | 10 | +25, +5, -20 C; the pulse profile of section 2 replayed to the 3.0 V soft cut | Wh delivered above the cut, V under the climb current, V sag in the burst | >= 17.26 Wh above 3.0 V at +25 C (the mission per cell); at +5 C within the cold corner's books (env) | pd.DOD_USABLE (via the knee), env's cold-corner endurance |
| C4 | DC resistance | 10 | 10 s pulses at 1.6 and 4.6 A at 50% SOC, +25 / +5 / -20 C | mOhm | <= 20 mOhm at +25 C; <= 1.8 x that at +5 C (env.R_COLD_FACTOR) | pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR |
| C5 | OCV-SOC curve and hysteresis | 5 | +25, +5, -20 C; 5% SOC steps, 1 h rest, charge and discharge directions | V(SOC) both ways | SOC estimator error <= 3% of nominal at recovery (R-SYS-5) | sys SOC estimator (R-SYS-5) |
| C6 | the lower knee | 10 | station current from 3.2 V to 2.5 V at +25 and +5 C | Wh between 3.0 and 2.5 V | the energy stranded below the 3.0 V cut; DOD_USABLE 0.85 is re-set to the measured knee | pd.DOD_USABLE, pd.CELL_V_CUT |
| C7 | charge acceptance | 10 | 0.5 C CC-CV at +5, +25, +45 C; 0.2 C at +5 C | time to full, Ah accepted, lithium-plating sign (voltage relaxation) | full charge in ops's 3.6 h at +25 C; no plating sign at +5 C or the inhibit moves up (R-SYS-6) | sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C, ops.CHG |
| C8 | cycle life at the mission | 10 | the C3 profile at +25 C, charged at 0.5 C, repeated; capacity check every 25 cycles | Wh vs cycle | see section 4: cycles to the fade budget; the airframe's life is 1,000 sorties | pd's margin; the pack count in ops |
| C9 | cold soak and warm-up | 5 | -40 C soak 8 h, then env's film-heater warm-up to +5 C, then C3 at +5 C | Wh after the soak | within 3% of C3 at +5 C without the soak (no permanent loss from the soak) | env section 2 (R-ENV-1 class) |
| C10 | rate and the burst | 5 | 12 A continuous at +25 and -20 C; 4.2 A for 2 s on top of the station current | V, surface T | holds 12 A to the cut at +25 C with surface T <= +60 C (ASSUMED limit); burst sag inside the 12 V converter's input range (R-RELAY-6) | pd.BASELINE_CELL['I_cont']; relay.PEAK |
| C11 | storage and self-discharge | 5 | 30% SOC, +25 C and +45 C, 30 days | OCV drift, Wh after | <= 3% per month (ASSUMED class figure) | ops storage rule |
| C12 | safety and propagation | 4 | one 1S20P module: nail penetration on one cell (UN 38.3 / SAE J2464 class); overcharge; external short on single cells | propagation yes/no, vent gas volume, peak T | no cell-to-cell propagation in the module; vent sized for the gas (R-SYS-10) | sys R-SYS-10, ops section 4a |

### Sensitivity to delivered energy

| delivered | station h (frozen) | vs 1.5 h, min | 1.5 h aircraft kg |
|---:|---:|---:|---:|
| 100% | 1.595 | +5.7 | 64.8 |
| 97% | 1.501 | +0.1 | 66.6 |
| 95% | 1.438 | -3.7 | 68.0 |
| 90% | 1.282 | -13.1 | 71.8 |
| 85% | 1.126 | -22.4 | 76.7 |
| 80% | 0.970 | -31.8 | 82.9 |

### Listing
```
FISCHER 26E — LAYER 3 `cell`: THE CELL MEASUREMENT (revision 11)

============================================================================================
0. SUMMARY — the measurement the package is waiting for
============================================================================================
  The aircraft holds 1.5 h by 5.7 min on an announced 372 Wh/kg cell that becomes 274 Wh/kg
  usable and 250 Wh/kg flown; the mission needs 97.0% of the announcement at zero margin,
  so the cell may deliver 3.0% less than announced, at the start of its life or at the end
  of it, before the requirement fails. Twelve tests on 30 cells from 2 lots replace every
  cell number in `pd`, `env`, `sys` and `ops`: a 14-day screen (C1-C7, C9-C11) answers
  whether the cell exists, the life test (C8) takes about 26 days at the mission profile
  and answers how many packs an airframe life costs. At 90% of the announcement the 1.5 h
  aircraft is 71.8 kg; at 80% it is 82.9 kg. The companion cell_bench_reduce.py turns the
  bench's CSV into the package's symbols.

============================================================================================
1. FROM THE ANNOUNCEMENT TO THE FLOWN ENERGY
============================================================================================
  announced cell energy             372 Wh/kg, 23.04 Wh per cell                                  
                                      (pd.BASELINE_CELL (manufacturer announcement, ASSUMED))
  x cell fraction of the pack       0.869                                                         
                                      (pd.PACK_CELL_FRAC (busbars, BMS, film heater, case, keel share))
  x depth of discharge              0.85 (cut at 3.0 V/cell)                                      
                                      (pd.DOD_USABLE, sys.V_CELL_CUT_SOFT)
  = usable per kg of pack           274 Wh/kg                                                     
                                      (pd.PACK_WH_KG_USABLE)
  / (1 + reserve)                   250 Wh/kg flown                                               
                                      (pd.RESERVE_FRAC)
  the mission needs                 4,558 of 4,700 Wh usable = 97.0% of the announcement at ZERO margin
                                      (pd.MISSION)

============================================================================================
2. THE CELL'S DUTY IN THE SORTIE (the profile the cycler replays)
============================================================================================
  phase                                              s   A/cell  note
  climb (mean; WOT at the rail is higher)         1814     4.59  0.72 C
  station                                         5400     1.58  0.25 C, with the burst below superposed every 10 min (ASSUMED cadence)
  relay burst                                        2     4.17  sys/relay peak case, superposed on the station
  glide                                           1848     0.21  hotel only
  per cell: 17.26 Wh at nominal voltage over the mission (climb + station + glide), of 23.04 announced; rated 12 A continuous (the climb is 0.72 C)
  temperatures: +25 C (datasheet), +5 C (the film heater's set-point in the cold corner, env), -20 C (the announced floor), -40 C soak, +45 C (the hot-day launch gate)

============================================================================================
3. THE TEST MATRIX
============================================================================================
  C1 mass, dimensions, OCV on receipt [30 cells]: as received. READ: g, mm, V. ACCEPT: 62 g
  +/- 2% (the cell fraction rests on it); no cell outside the lot's 2-sigma. REPLACES:
  pd.BASELINE_CELL['mass']; PACK_CELL_FRAC.
  C2 capacity and energy, standard rate [10 cells]: +25 C, 0.2 C CC discharge to 2.5 V
  after a 0.5 C CC-CV charge (IEC 62660-1 class). READ: Ah, Wh, Wh/kg. ACCEPT: >= 23.04 Wh
  (372 Wh/kg) as announced; 97.0% of it is the zero-margin floor. REPLACES:
  pd.BASELINE_CELL['Ah'], ['Wh_kg'].
  C3 the mission profile [10 cells]: +25, +5, -20 C; the pulse profile of section 2
  replayed to the 3.0 V soft cut. READ: Wh delivered above the cut, V under the climb
  current, V sag in the burst. ACCEPT: >= 17.26 Wh above 3.0 V at +25 C (the mission per
  cell); at +5 C within the cold corner's books (env). REPLACES: pd.DOD_USABLE (via the
  knee), env's cold-corner endurance.
  C4 DC resistance [10 cells]: 10 s pulses at 1.6 and 4.6 A at 50% SOC, +25 / +5 / -20 C.
  READ: mOhm. ACCEPT: <= 20 mOhm at +25 C; <= 1.8 x that at +5 C (env.R_COLD_FACTOR).
  REPLACES: pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR.
  C5 OCV-SOC curve and hysteresis [5 cells]: +25, +5, -20 C; 5% SOC steps, 1 h rest, charge
  and discharge directions. READ: V(SOC) both ways. ACCEPT: SOC estimator error <= 3% of
  nominal at recovery (R-SYS-5). REPLACES: sys SOC estimator (R-SYS-5).
  C6 the lower knee [10 cells]: station current from 3.2 V to 2.5 V at +25 and +5 C. READ:
  Wh between 3.0 and 2.5 V. ACCEPT: the energy stranded below the 3.0 V cut; DOD_USABLE
  0.85 is re-set to the measured knee. REPLACES: pd.DOD_USABLE, pd.CELL_V_CUT.
  C7 charge acceptance [10 cells]: 0.5 C CC-CV at +5, +25, +45 C; 0.2 C at +5 C. READ: time
  to full, Ah accepted, lithium-plating sign (voltage relaxation). ACCEPT: full charge in
  ops's 3.6 h at +25 C; no plating sign at +5 C or the inhibit moves up (R-SYS-6).
  REPLACES: sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C, ops.CHG.
  C8 cycle life at the mission [10 cells]: the C3 profile at +25 C, charged at 0.5 C,
  repeated; capacity check every 25 cycles. READ: Wh vs cycle. ACCEPT: see section 4:
  cycles to the fade budget; the airframe's life is 1,000 sorties. REPLACES: pd's margin;
  the pack count in ops.
  C9 cold soak and warm-up [5 cells]: -40 C soak 8 h, then env's film-heater warm-up to +5
  C, then C3 at +5 C. READ: Wh after the soak. ACCEPT: within 3% of C3 at +5 C without the
  soak (no permanent loss from the soak). REPLACES: env section 2 (R-ENV-1 class).
  C10 rate and the burst [5 cells]: 12 A continuous at +25 and -20 C; 4.2 A for 2 s on top
  of the station current. READ: V, surface T. ACCEPT: holds 12 A to the cut at +25 C with
  surface T <= +60 C (ASSUMED limit); burst sag inside the 12 V converter's input range
  (R-RELAY-6). REPLACES: pd.BASELINE_CELL['I_cont']; relay.PEAK.
  C11 storage and self-discharge [5 cells]: 30% SOC, +25 C and +45 C, 30 days. READ: OCV
  drift, Wh after. ACCEPT: <= 3% per month (ASSUMED class figure). REPLACES: ops storage
  rule.
  C12 safety and propagation [4 cells]: one 1S20P module: nail penetration on one cell (UN
  38.3 / SAE J2464 class); overcharge; external short on single cells. READ: propagation
  yes/no, vent gas volume, peak T. ACCEPT: no cell-to-cell propagation in the module; vent
  sized for the gas (R-SYS-10). REPLACES: sys R-SYS-10, ops section 4a.
  cells consumed by the destructive tests and the module: about 104; order 50 from 2 lots (ASSUMED)

============================================================================================
4. THE FADE BUDGET — the 5% margin is also the life
============================================================================================
  station at 100% delivery 1.595 h; the requirement 1.5 h holds down to 97.0% of the announced usable energy: a fade budget of 3.0% on the design day, 3.0% at the arctic corner
  at an ASSUMED 0.03% per cycle that is 101 cycles: 9.9 packs per 1000-sortie airframe; ops's 7 packs per station are rotation, not life
  This is the finding: the 5% design margin on station time is a 3.0% margin on energy (the
  climb and the glide are fixed costs), so the cell is at end of life for this mission once
  it has faded 3.0%, which for a silicon-anode cell is early. A larger margin is a heavier
  aircraft (section 5); a shorter life is more packs. The operator picks; C8 gives the
  number.

============================================================================================
5. SENSITIVITY — the fraction of the announcement the cell delivers
============================================================================================
   delivered  station h (frozen)  vs 1.5 h min  1.5 h aircraft kg
        100%               1.595           5.7               64.8
         97%               1.501           0.1               66.6
         95%               1.438          -3.7               68.0
         90%               1.282         -13.1               71.8
         85%               1.126         -22.4               76.7
         80%               0.970         -31.8               82.9

============================================================================================
6. SAMPLE, EQUIPMENT, DURATION, ORDER
============================================================================================
  * cell cycler, 8+ channels, 0-20 A, 0-5 V, 1 ms pulse timing  [C2-C8, C10]
  * thermal chamber -45..+60 C with cell fixtures and surface thermocouples  [C3, C4, C7, C9, C10, C11]
  * precision balance 0.01 g, calipers  [C1]
  * nail-penetration rig, overcharge supply, short-circuit contactor, gas-volume capture, in a bunker  [C12]
  * a 1S20P test module built to the pack's own busbar and film-heater design  [C12, and the pack-level ATP-22 later]
  screen C1-C7, C9-C11: 14 days; life C8: 26 days (101 cycles of 6.1 h); C12 after C2 passes; cost about EUR 12,000 without equipment (ASSUMED)
  Order: C1 and C2 first (two days: does the cell exist at the announced energy); C3 and C4
  at +25 C (does it deliver the mission profile); then the cold set (+5, -20, the soak);
  then charge, storage and the module. C8 starts the day C3 passes and runs in the
  background of everything else in the programme.

============================================================================================
7. THE MAPPING — measured quantity -> package symbol -> what moves
============================================================================================
  C1 mass g                           -> pd.BASELINE_CELL['mass'] -> PACK_CELL_FRAC via the pack build-up
                                         moves: Wh/kg usable, MTOW through size_design
  C2 Wh, Wh/kg                        -> pd.BASELINE_CELL['Ah'], ['Wh_kg']
                                         moves: the fixed point: every mass and the wing
  C3 Wh above 3.0 V at +5 / -20 C     -> env's cold-corner endurance; the pack set-point
                                         moves: T at the arctic corner (A-25)
  C4 mOhm at +25 / +5 / -20           -> pd.BASELINE_CELL['R_dc'], env.R_COLD_FACTOR
                                         moves: I^2R on station, the climb sag, the burst (R-RELAY-6)
  C5 OCV(SOC)                         -> the SOC estimator (R-SYS-5)
                                         moves: BATT_LOW / BATT_CRT thresholds in ardu
  C6 knee Wh                          -> pd.DOD_USABLE (and CELL_V_CUT if the knee is above 3.0 V)
                                         moves: usable energy: 0.85 moves
  C7 charge time, plating floor       -> sys.CHARGE_C_MAX, sys.T_CHARGE_MIN_C
                                         moves: ops's pack and charger count
  C8 fade per cycle                   -> the fade budget of section 4
                                         moves: packs per airframe life, the margin policy
  C9 post-soak Wh                     -> env section 2's soak model
                                         moves: the -40 C corner
  C10 rating, burst sag               -> pd.BASELINE_CELL['I_cont']
                                         moves: R-RELAY-6, the climb current
  C11 self-discharge                  -> ops storage rule
                                         moves: pack logistics
  C12 propagation                     -> R-SYS-10
                                         moves: the FHA's H3 row, the pack vent

============================================================================================
REQUIREMENTS
============================================================================================
  R-CELL-1 [programme] Run C1-C7 and C9-C11 on 30 cells from 2 lots within 14 days of
  receipt (the screen); no aircraft number is quoted as measured before C2 and C3 are in
  `pd` through cell_bench_reduce.py.
  R-CELL-2 [programme] Acceptance of the cell: C2 >= 23.04 Wh and C3 >= 17.26 Wh above 3.0
  V at +25 C on the lot mean; a lot mean below 97.0% of the announcement does not fly the
  1.5 h on this aircraft (section 5: at 90% the re-sized aircraft is 71.8 kg).
  R-CELL-3 [programme] Cycle life C8 to the fade budget: the cell may lose 3.0% of its
  delivered energy before the 1.5 h fails on the design day (3.0% at the arctic corner);
  report cycles to that point; at the ASSUMED 0.03%/cycle that is 101 cycles and 9.9 packs
  per 1000-sortie airframe life.
  R-CELL-4 [programme] C12 on a 1S20P module built to the pack's design, not on a bare
  cell: propagation is a module property (R-SYS-10).
  R-CELL-5 [pd/env/sys] Every measured quantity enters the package only through
  cell_bench_reduce.py's printed symbols (section 7), then the pd/mass loop is re-run
  (REBASELINE-6 recipe) and the claims re-pinned; no measured number is typed into prose.

  selfcheck: 15 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * N_CELLS_SAMPLE 30 from 2 lots
      a mean and a spread, not a reliability demonstration
  * FADE_PER_CYCLE_CLASS 0.03%/cycle
      Si-anode class figure; C8 replaces it
  * T_SCREEN_DAYS 14, COST_EUR 12,000
      planning figures
  * burst every 10 min on station, surface temperature limit +60 C, self-discharge 3%/month
      test-profile choices
  * IEC 62660-1 / UN 38.3 / SAE J2464 as procedure classes
      named for the method, not cited by clause

```

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
