# HANDOVER: Fischer 26E engineering package, after revision 8 (2026-11-01)

Baseline: this tree. Read `Fischer26E - Design Report.md` (section 1b), `Fischer26E - Build State.md` (gate record), `out/Fischer26E - Requirements Register.md`
(the register) and the rev 7 handover first. Everything in the rev 7 handover not listed below as done is still open. **The aircraft
is unchanged in revision 8** (65.08 kg, 4.70 m^2, 12S20P, 1.595 h): the revision adds what the package was missing around the
aircraft, not inside it.

## Operator direction of 2026-11-01
1. A return to home under a failsafe gives away the position of the launch team. **There is no RTL to home.** The aircraft continues
   its planned mission through any link outage and every sortie ends at a pre-planned RALLY point at a stand-off from the launch site.
2. Fix everything else the gap review found: GNSS denial as the design case, wind aloft, the antenna pattern in the orbit, the stand-off
   sensitivity, the Starlink's own dependence on GNSS and policy, a requirements register, a flight-test plan, an ICD, the SITL record.
3. Flight-controller behaviour and modes; the remote-control functions.

## Done in revision 8
* **`fischer26e_nav.py` (new):** denial is the design case (R-NAV-1/2). Unaided DR at `fcs`'s 1.70 m/s is 2.0 km after the 20 min
  design outage, 9.2 km after the station, 15.4 km at the canopy (1-sigma). Chains: VIO anchored at the surveyed launch point
  (364 m on station: the climb has no loop to close), image-referenced fixes with the turret (6.3 m at a fix every 10 s), GNSS under
  jamming (a bare antenna loses L1 to a 10 W jammer inside 40 km; a 4-element CRPA shortens that to 1.3 km against one jammer). The
  mapping CEP50 is 4.4 m with GNSS, 8.5 m on the image chain, 10.8 km on DR; the mesh takes 16 aircraft per 100 km on GNSS or the image
  chain and 20 on DR at the station's end. The policy: Continue on any link loss, every RTL resolves to the rally point, the recovery is
  time-and-energy triggered with a hard ceiling 2.97 h after arming. The station-to-rally leg is free for the first 25 km into 10 m/s (the
  booked glide-down covers it) and costs 174 Wh at the 30 km design leg (+2.4 min of station against `ardu`'s old 600 s RTL allowance).
  Recovery zone 0.86 km on the image chain, 31.7 km on DR alone. Starlink under denial is R-NAV-8. Every chain input is ASSUMED and
  ends in a requirement (R-NAV-1 to -9).
* **`fischer26e_ardu.py`:** `FS_SHORT_ACTN`/`FS_LONG_ACTN` 0 (Continue), `FS_GCS_ENABL` 1, `FS_LONG_TIMEOUT` 1200, `RALLY_TOTAL` 1,
  `RTL_AUTOLAND` 0, EK3 source sets (1 GNSS, 2 external navigation from the Jetson), `BATT_LOW_MAH` carries `nav.E_RALLY_WH` in place
  of the 600 s allowance, the mission's last loiter is at the rally point, a `fischer26e_rally.waypoints` file, the recovery Lua
  releases at the rally point or on the time ceiling and never references home; `modes`' rows (FLTMODE, INITIAL_MODE, ARMING_CHECK,
  ARMING_RUDDER, THR_FAILSAFE, ARSPD_OPTIONS, FENCE_*) and a `fischer26e_flighttest.param` overlay. 106 parameters. UNTESTED in SITL.
* **`fischer26e_modes.py` (new):** the mode set (AUTO for the sortie; LOITER, GUIDED, RTL for the operator; FBWA and AUTOTUNE for flight
  test; MANUAL, STABILIZE, TAKEOFF never airborne), the sortie as 11 states, a 17-row failsafe matrix (none leads home; four end in the
  canopy; two scripts still to write: motor-out R-MODES-4, the Jetson's degradation ladder R-MODES-5), arming without GNSS
  (`ARMING_CHECK` 28598, origin by SET_GPS_GLOBAL_ORIGIN), the operator's 15-command MAVLink set (HOLD, RESUME, GOTO, RE-PLAN RALLY,
  RECOVER NOW, DEPLOY NOW, EMCON, ...), the RC handset for the bench and FBWA flight test only (no receiver flies on operations:
  mass, power, the shared 2.4 GHz band, and a 65 kg aircraft at 1.3 Vs is not hand-flown).
* **`fischer26e_wind.py` (new):** a ground-fixed orbit holds 15.0 m/s at cruise (WIND_HOLD_FRAC 0.75 ASSUMED, R-WIND-3) and 19.6 m/s at
  V_Cmax for 1.13 h of station; above that there is no station. The 20 deg orbit's own bank costs 5.3 min that layer 1 books as level
  flight (UPSTREAM FINDING, inside the 5% margin). The climatology is a **PLACEHOLDER** (R-WIND-2, `research/era5_wind_650hPa.py`
  replaces it); on it the station holds at cruise 83% of the year over eastern Ukraine, 71% in January.
* **`fischer26e_relay.py` 3.9-3.10:** the dipole rolls with the bank; at 20 deg the worst-point loss is 4.0 dB (3 dB of it an ASSUMED
  airframe shadow) and the ground radius 54.8 km against 87.3 km; the air-to-air hop still binds the spacing, so the fleet stays 16 at
  20 deg and goes to 20 at the 45 deg a ground-fixed orbit needs in wind (R-RELAY-11 measures it). Stand-off: the n-1 reach beyond the
  line is zero at 75.6 km of stand-off.
* **`fischer26e_ftp.py` (new):** 8 ground gates, the rail campaign, 9 flight phases; 61 flights, 93 h, 55 canopy landings (counts
  ASSUMED), 174 kWh; 10 function drops gate the first flight, the 230-drop reliability demonstration runs alongside; V_D is never flown;
  at `sys`'s catastrophic rate the chance of losing an aircraft during the programme is 29%.
* **`fischer26e_icd.py` (new):** rails and loads, the pack interface, 13 data links, the channel map, 8 antennas, joints, launcher,
  charger, configuration items; connector families ASSUMED (R-ICD-1).
* **`requirements_register.py` (new):** `out/Fischer26E - Requirements Register.md`, 242 IDs across 25 tags; `sys`'s matrix covers 41 of them
  (1 complied, 11 analysis-only, 24 open, 3 do not comply, 2 not raised), 201 carry no compliance verdict yet. Every cited ID has
  an issuer (`--check` exits 0).
* **Claims** 213 (10 new, each with `snapshot_of` where it pins an ASSUMED input); **tests** 74 (`TestRevision8`, 8); pages 25.
* **Docs:** README, design report 1b, completion status, build state, radio security section 9, this file.

## What does not close
1. **Nothing in revision 8 has been flown or simulated.** The rev 8 parameter file, the rally mission and the new Lua are UNTESTED in
   SITL (not installed here); the SITL record in the tree is still the rev 4 run plus the rev 6 `sitl_rev6_run/` summary without its
   `sim26e_truth.csv`. The descent-energy discrepancy (155 Wh flown vs 94 derived on rev 6) is open.
2. **Every chain in `nav` rests on ASSUMED class figures** (VIO drift, reference accuracy, matching residual, J/S threshold, null depth).
   R-NAV-4 (night MWIR matching over snow and sand) is the one that decides whether the 6 m chain exists.
3. **The wind climatology is a placeholder.** Sections 3-5 of `wind` are not results until R-WIND-2 is run.
4. **The antenna shadow (3 dB over 60 deg) is a guess** and it is most of the 4 dB; R-RELAY-11.
5. **Two scripts are requirements, not code:** `fischer26e_motorout.lua` (R-MODES-4), the Jetson's degradation ladder (R-MODES-5).
6. **The 915 MHz C2 band** (radio security section 9): not a licence-free band in Ukraine and at the top edge of the GSM-900 uplink;
   868 MHz is the SRD band. Unverified against the national allocation table; the number is `sys.F_C2_HZ` (ASSUMED there).
7. All rev 7 open items (A-39, A-41, A-46, R-ENV-12, the measurements).

## Facts to carry
* The no-RTL policy is implemented as: `FS_*_ACTN` Continue, `RALLY_TOTAL` 1 (so ArduPlane's RTL resolves to the nearest rally point),
  the mission's last leg at the rally point, the Lua on the rally position and the time ceiling. If a future ArduPlane build changes
  how RTL and rally points interact, `modes` R-MODES-2 (HIL injection of every failsafe) is the test that catches it.
* `nav.RALLY_STANDOFF_M` (10 km, rally to launch site) is what the policy protects; `nav.RALLY_RANGE_DESIGN_M` (30 km, station to
  rally) is what the transit costs and what `ardu`'s `BATT_LOW_MAH` carries. Both are per-sortie operator inputs (R-NAV-7).
* `wind` restates `BANK_HOLD_MAX_DEG` 45 as `relay.ORBIT_BANK_HOLD_DEG` because `wind` imports `relay`'s siblings, not the reverse.
* Module import order (build_all's toposort): nav after relay/ops/rec/fcs/isr; modes after nav; ardu after modes; ftp after wind/modes;
  icd after ardu. The register imports everything and takes about 2 min.
* Python 3.13 here; the rev 7 gates ran on 3.11. Byte-reproducibility is per interpreter.

## Decisions owed by the operator
R-NAV-2 (the outage to ride through; continue or hold), R-NAV-7 (rally stand-off and zone per sortie), R-NAV-9 (the chain per theatre),
R-WIND-1 (the station wind requirement), R-RELAY-8 (the stand-off), R-ENV-12, R-RELAY-1/2/5/7, loss rate per sortie.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
