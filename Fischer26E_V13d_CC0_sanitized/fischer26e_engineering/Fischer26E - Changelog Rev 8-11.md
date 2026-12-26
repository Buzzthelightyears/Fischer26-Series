# Fischer 26E — every change from revision 7 to revision 11 (2026-11-01 / 02)

Verified against the revision 7 zip by `diff -rq`. The aircraft (65.08 kg, 4.70 m², 12S20P, 1.595 h) is unchanged in every one
of these revisions; the changes are around it. Gate record for the tree as shipped: `Fischer26E - Build State.md` (build 56/56, 97 tests,
221/221 claims, 3 live contradictions unchanged, 260 requirement IDs).

## New analysis modules (each with a page generator and a page under `out/`)

| module | revision | what it adds |
|---|---|---|
| `fischer26e_nav.py` | 8 | Navigation and control under denial. GNSS absent rail-to-canopy as the design case; unaided DR integrated over the sortie (2.0 km / 20 min, 9.2 km at the station's end, 15.4 km at the canopy); three chains as labelled error models: VIO anchored at the launch point (364 m), image-referenced fixes with the turret (6.3 m at a fix every 10 s), GNSS under jamming with and without a 4-element CRPA (J/S table, stand-offs); mapping geolocation and mesh spacing re-budgeted per chain; the no-RTL policy: link loss = Continue, every RTL resolves to a rally point at a stand-off, time-and-energy-triggered recovery with a hard time ceiling; the station-to-rally leg's energy (free for 25 km into 10 m/s, 174 Wh at 30 km); recovery-zone size per chain; Starlink under denial; the ArduPilot rows. R-NAV-1..9. |
| `fischer26e_wind.py` | 8 | Wind aloft. Holding a ground-fixed orbit in wind (15.0 m/s at cruise, 19.6 m/s at V_Cmax for 1.13 h, none above), orbit-averaged power with the downwind bank's load factor (the 20° orbit itself costs 5.3 min layer 1 books as level flight: UPSTREAM FINDING), a monthly Weibull climatology for two theatres (PLACEHOLDER until `research/era5_wind_650hPa.py` is run), availability by month, the fleet on the expected station time, transit beyond 10 m/s, the surface limits. R-WIND-1..5. |
| `fischer26e_modes.py` | 8 | Flight-controller behaviour. The mode set (AUTO rail to canopy; LOITER/GUIDED/RTL for the operator; FBWA/AUTOTUNE flight test only; MANUAL/STABILIZE/TAKEOFF never airborne), the sortie as an 11-state machine, a 17-row failsafe matrix (none leads home, four end in the canopy), arming without GNSS (ARMING_CHECK 28598, surveyed origin), the operator's 15-command MAVLink set (HOLD, RESUME, GOTO, RE-PLAN RALLY, RECOVER NOW, DEPLOY NOW, EMCON, …), the RC handset for bench and flight test only, the parameter rows and a flight-test overlay. R-MODES-1..7. Rev 10 edit: GNSS is only ever taken when the Jetson validates it. |
| `fischer26e_ftp.py` | 8 | The flight-test plan. 8 ground gates, the rail campaign, 9 flight phases with entry gates and acceptance numbers from the owning modules; 61 flights, 93 h, 55 canopy landings (counts ASSUMED), 174 kWh, 29% chance of a loss at `sys`'s rate; function drops gate the first flight, V_D never flown. R-FTP-1..5. |
| `fischer26e_icd.py` | 8 | The interface control document: rails and loads, the pack interface, 13 data links with protocols and rates, the servo channel map, 8 antennas, the joints, launcher and charger, configuration items; connector families ASSUMED. R-ICD-1..3. |
| `fischer26e_aj.py` | 9, 10 | Anti-jamming. The jammer in every link budget: mesh ground and air-to-air hops (J/S tolerance −0.5 dB at the base rate: the lowest operating point sits at the noise floor), the C2 link (−12 dB), GNSS; stand-offs for 1/10/100/1,000 W; mitigations in dB (rate, power, sectored antenna +4, airframe shield +10 ASSUMED, processing gain +10 ASSUMED, ground directional +10, barrage dilution); stacked stand-offs (52 km ground hop, 7.9 km air-to-air for 100 W); L5 and the shield for GNSS; the inertial grade (a tactical IMU buys 8%); the mesh as a jammer locator by power ratio; buffer-and-burst; the fit. Rev 10 edits (1b, 6a): the Russian EW classes by reported band with ASSUMED ERPs, L-band rejected and 5.8 GHz adopted as the second band, the fit adopted as the flown configuration, GNSS never primary (R-AJ-8). R-AJ-1..8. |
| `fischer26e_hard.py` | 10 | The hardened ISR configuration. The threat as the design case; an audit of 12 outside dependencies (8 closed in the design); the full fit incl. the IMU, a 2 TB NVMe with a 105 GB onboard reference map + DEM, a recorder and a top-mounted antenna farm (1.06 kg, 20 W, ~EUR 13,600; −0.1 min on the frozen airframe); the aircraft re-converged to carry it with the 5% margin (69.05 kg, 4.99 m², 12S22P, unfrozen fixed point); the silent sortie (every emitter off, 103 W, 1.69 h, product offloaded at the rally); the denied-day sortie in 11 steps; what hardening does not buy. R-HARD-1..5. |
| `fischer26e_cell.py` | 11 | The cell measurement. The chain from the announced 372 Wh/kg to 250 Wh/kg flown; the cell's duty profile (climb 4.59 A, station 1.58 A, burst 4.2 A; +25/+5/−20/−40 soak/+45 °C); twelve tests with acceptance numbers from the mission; the fade budget (97.0% of the announcement holds 1.5 h at zero margin: a 3.0% energy margin, ~100 cycles at an ASSUMED 0.03%/cycle); sensitivity (71.8 kg at 90%, 82.9 kg at 80%); sample, equipment, duration; the measured-quantity → symbol mapping. R-CELL-1..5. |

## Modified modules

| file | change |
|---|---|
| `fischer26e_ardu.py` | 128 changed lines. Imports `nav` and `modes`. Parameter file 69 → 106 rows: `FS_GCS_ENABL` 1, `FS_SHORT_ACTN`/`FS_LONG_ACTN` 0 (Continue), `FS_LONG_TIMEOUT` 1200, `RALLY_TOTAL` 1, `RALLY_LIMIT_KM` 0, `RTL_AUTOLAND` 0, `EK3_SRC1/2/3_*` (set 1 = the Jetson's external navigation, GNSS only as a validated set), `FLTMODE1-6`, `INITIAL_MODE`, `ARMING_CHECK`, `ARMING_RUDDER`, `THR_FAILSAFE` 0, `ARSPD_OPTIONS`, `FENCE_ENABLE/TYPE/ACTION/ALT_MAX`; `BATT_LOW_MAH` carries `nav`'s rally leg instead of the 600 s RTL allowance; `BATT_FS_LOW_ACT` resolves to the rally; the mission's last loiter is at the rally point; new files `fischer26e_rally.waypoints` and `fischer26e_flighttest.param`; the recovery Lua releases at the rally point or on the time ceiling and never references home. UNTESTED in SITL. |
| `fischer26e_relay.py` | Sections 3.9 (the dipole rolls with the bank: 4.0 dB worst-point loss at 20°, 3 dB of it an ASSUMED shadow; ground radius 54.8 km vs 87.3; fleet 16 at 20°, 20 at 45°) and 3.10 (stand-off behind the line: n-1 reach beyond the line is zero at 75.6 km). R-RELAY-11. |
| `provable_claims.py` | 203 → 221 claims: 10 (rev 8), 4 (rev 9, one re-pinned at rev 10), 2 (rev 10), 2 (rev 11); seven new helper functions. |
| `test_26e.py` | 66 → 97 tests: `TestRevision8` (8), `TestAntiJamming` (5), `TestHardened` (5), `TestCellMeasurement` (5, incl. the reducer on a synthetic file), plus the discovered self-check tests of the eight new modules. |

## New tools (not part of the build)

| file | what |
|---|---|
| `requirements_register.py` | Indexes every `R-<TAG>-<n>` from the generated pages and the modules' lists: issuer, owner, `sys`'s verdict, the `ftp` phase, every citing page → `out/Fischer26E - Requirements Register.md` (260 IDs, 28 tags). `--check` exits 1 on an ID nobody issues (none). |
| `cell_bench_reduce.py` | Reads the cell bench CSV (`--format`) and prints the `pd`/`env`/`sys` symbols the measurement replaces (mass, Ah, Wh/kg, R_dc, cold factor, DoD from the knee, fade per cycle). |
| `research/era5_wind_650hPa.py` | CDS-API script that replaces `wind`'s placeholder climatology from ERA5 (needs a CDS account; not run). |

## Documents

| file | change |
|---|---|
| `Fischer26E - Read Me.md` | Revision paragraphs 8–11; rows for every new module and tool; register and reducer commands; scope paragraph (denial, autopilot behaviour and wind now in scope). |
| `Fischer26E - Design Report.md` | New sections 1b (rev 8), 1c (rev 9), 1d (rev 10), 1e (rev 11); five rows added to §4 "what still fails"; §6 and §7 updated. |
| `Fischer26E - Completion Status.md` | Rev 8 header; seven new discipline rows (navigation under denial, flight-controller behaviour, wind aloft, flight-test plan, interface control, anti-jamming, hardened configuration, cell measurement); outstanding list item −1; whole-package ~74% → ~76%. |
| `Fischer26E - Build State.md` | Gate records for revisions 8, 10 and 11 stacked above the rev 7 record (rev 9's run died with its session; rev 10's record covers it). |
| `Fischer26E - Radio Security.md` | §9: the 915 MHz band question (868 MHz is the SRD band; 880–915 MHz is the GSM-900 uplink), both links jammed as the design case, EMCON as a command, no RC receiver on operations, the Starlink's own GNSS dependence. |
| `26E-LE-PIN-MANIFEST.sha256` | Regenerated for the tree (32 files). |
| `Fischer26E - Handover Rev 8 (2026-11-01).md`, `-rev9.md`, `Fischer26E - Handover Rev 10 (2026-11-02).md`, `-rev11.md` | New; each lists what was done, what does not close, facts to carry, decisions owed. |
| `out/` | 8 new pages, `Fischer26E - Requirements Register.md`, two new ArduPilot files, 8 new build logs. |

## Operator decisions taken in these revisions
* 2026-11-01: no return to home under any failsafe (an RTL reveals the launch team) → the rally policy.
* 2026-11-01: fix everything the gap review found; flight-controller behaviour and modes; remote-control functions.
* 2026-11-01: continue improving the anti-jamming capabilities.
* 2026-11-02: as hardened as possible to fly through jamming on the Ukrainian front, a purely ISR aircraft.
* 2026-11-02: the cell needs to be measured.

## What none of this changes
Nothing in revisions 8–11 has been flown, simulated or measured. The rev 8–11 parameter file, rally mission and Lua are untested in
SITL. The chains in `nav`, the decibels in `aj`, the climatology in `wind`, the fit masses in `hard` and the planning figures in
`cell` and `ftp` are ASSUMED and labelled. The hardened aircraft is an unfrozen fixed point (revision 11's REBASELINE loop is not
run). The three live contradictions (A-39, A-41, A-46) are the same as at revision 6.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
