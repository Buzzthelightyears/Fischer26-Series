# HANDOVER: the station hold pattern enters the books — Fischer 26E-LE revision 6 (2026-11-02)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

This records one engineering change made after the revision 8–11 port (`26ELE-HANDOVER-2026-11-02-rev8-11-PORT.md`):
the station books (`ops`, `mass`) now carry the hold pattern the aircraft is planned to fly, and that pattern is a
**racetrack with its legs along the wind**, chosen for the gimbal pad's base motion. The orbit `sys` carries is the
fallback. The owner asked for two things in this order: (1) carry the station orbit's load factor in the books instead
of leaving it as `wind`'s UPSTREAM FINDING, and (2) a strategy for how the aircraft behaves on a command to emit in
wind. Both are implemented here as one change, because booking the orbit alone would have charged the station for a
pattern the aircraft would not fly when emitting.

The frozen parent (`FROZEN-26E-MANIFEST.txt`, 17 files) is numerically untouched; its manifest was re-pinned in the
same revision only because the licence replacement changed the footer string in `fischer26e_loft.py`,
`fischer26e_mass.py` and `fischer26e_sig.py` (see `26ELE-BUILD-STATE.md`). No airframe, structure, pack or payload
mass changed. The three fixes the owner declined on 2026-11-02 (the F.7A cluster mass, the `fcs` yaw-damper gain, the
promotion of co-laid plies to a hard inspection item) are **not** in this revision.

---

## 1. The physics that decided the pattern (and what it does not buy)

The owner's premise was that the aircraft should turn "into the direction of least turbulence and friction" when told
to emit. That premise is corrected in the modules, not just here:

* **Steady wind has no quiet direction.** The airframe flies in the air mass; airspeed, drag and the gust spectrum
  the gimbal pad sees are the same on every heading. Turbulence is carried with the wind and met at TAS whatever the
  heading (Taylor's frozen-field hypothesis), and at the station height MIL-F-8785C treats it as isotropic. Below
  about 600 m the along-wind component is the largest and legs along the wind keep it out of sideslip; that applies to
  the climb and the recovery, not the station.
* **What heading does change is the base motion the aircraft makes itself.** A ground-fixed orbit holds a steady
  bank (a steady body yaw rate at the pad, 10.7 deg/s at 20 deg and 17.9 m/s) and, in wind, a bank that swings with
  ground speed every lap. `stab`'s base-motion spec listed these as NOT COVERED without numbers; it now has them
  (`stab.ORBIT_RATE_ROWS`): at 5 m/s the bank swings 10.7–30.8 deg with 2.2 deg/s peak roll rate, at 10 m/s
  4.1–41.5 deg and 4.9 deg/s peak, on a 32–38 s lap.
* **A straight leg carries none of that.** Hence the racetrack: wings-level legs, a 180 deg turn at the orbit bank at
  each end. The legs run along the wind because the drift in the turns then stays on the pattern's own axis, the legs
  need no crab, and the upwind leg (ground speed V − w) is the long dwell.

So the strategy on an emit command is: do not re-point the aircraft; complete the turn in progress, fly the upwind
leg first, emit on the legs, and tell the payload when a turn (the degraded window) is in progress. The orbit is flown
only when the station box will not take the legs, and then opened to hold the downwind bank.

## 2. What changed, module by module

| module | change |
|---|---|
| `fischer26ele_mass.py` | New section 5b. `pattern(V, w)` sizes the racetrack to the stand-off band (leg = band − 2 R − w·T_turn; R = V²/(g tan φ), φ = `sys26e.ORBIT_BANK_DEG`); `mission_pattern()` re-books the TRIM chain on it (legs at the chain's power, turns at prop's trim point with lift n·W). **`T_ONSTATION_COMPOSED` is now the racetrack-booked time**; `T_ONSTATION_LEVEL` keeps the revision-4 level figure; `T_ONSTATION_ORBIT` is the fallback. R-mass-LE-5 is evaluated on the booked time. The string count and the growth gate (e) stay on the level chain, as in revision 4 — the pattern debit is booked after adoption and does not change the count (no count holds the floor on either chain). `mission_chain()` now also returns `E_desc`. |
| `fischer26ele_ops.py` | `P_LEVEL_W` (level, the old `P_STATION_W`), `P_TURN_W` (lift n·W through layer 1's polar, trim held), `P_ORBIT_W` (= `P_TURN_W`), and **`P_STATION_W` = the racetrack's lap mean** on `mass.pattern(V_STATION)`. `E_AVAIL_WH` = mass's racetrack time × the lap mean (the same energy to the extent the two polars agree on the debit; selfcheck requires 2 %). `T_STATION_LEVEL_H`, `T_STATION_ORBIT_H` exported. Report and selfcheck updated; the old sentence "the station is held by a racetrack across the wind" is replaced by the booked pattern. |
| `fischer26ele_wind.py` | New section 1b: `racetrack()`, `p_racetrack_mean()`, `t_station_racetrack()`, `RACETRACK_TABLE` at 0/5/10/W_hold m/s. `P_STATION_W` is ops's lap mean (selfcheck: wind's own racetrack reproduces it), `P_LEVEL_W` and `T_STATION_LEVEL_CALM_H` carry the level bound. Section 8 is no longer an UPSTREAM FINDING: it states what the books carry. The availability and fleet of sections 4–5 stay on the orbit as the conservative bound (stated in ASSUMPTIONS). **R-WIND-LE-6** (the racetrack is the planned hold; the emit-command behaviour; flight-test pass figures) and **R-WIND-LE-7** (the orbit only as fallback, opened, and announced to the payload). |
| `fischer26ele_modes.py` | State 4 is "AUTO / RACETRACK: two NAV_WAYPOINT legs along the wind + DO_JUMP, the Jetson re-writes the leg points to the EKF wind; fallback NAV_LOITER_TIME". New section 2b: `PATTERN_STATES` (leg upwind / turn / leg downwind / orbit) with what the payload is told and how EMCON commands are applied (an EMCON-up received in a turn is queued to roll-out). `WIND_REALIGN_DEG` 10 (ASSUMED). **R-MODES-LE-9** (HIL proof of the pattern logic). Imports `wind`. |
| `fischer26ele_stab.py` | `ORBIT_BANK_DEG` is now `sys26e.ORBIT_BANK_DEG` (20; revision 5 assumed 30 here), `ORBIT_R_M`, `T_TURN_S`, `orbit_rates(w)` and `ORBIT_RATE_ROWS` at the parent's transit winds (0, 5, 10 m/s). The NOT COVERED orbit line carries the numbers and says they occur only in the racetrack's two turns per lap. |
| `provable_claims.py` | +2 claims on layer 1 only: `LE_WIND_RACETRACK_TURN_FRACTION` (0.1341) and `LE_WIND_RACETRACK_POWER_RATIO` (1.0084); `LE_WIND_ORBIT_STATION_H` re-titled as the fallback. 128 claims. |
| `test_26ele.py` | +`TestHoldPatternBooking` (5 tests): one geometry across mass/ops/wind/modes/stab, orbit < racetrack < level, the two polars agree on the debit to 2 %, the racetrack beats the orbit in every wind it fits, stab's rates grow with wind, the state and the three new requirement IDs exist. |
| pages | `gen_26ele_{wind,mass,ops,modes}_page.py` takeaways and the station sentences; stab/cell/ftp/icd pages follow their modules. |
| docs | `README.md` (EN and UK table rows), `26ELE-SPEC.md`, `26ELE-DESIGN-REPORT.md` (headline and open items), the flight-logic pseudocode (STATION block, rev 11 note), `26ELE-BUILD-STATE.md` (revision 6), `26ELE-COMPLETION-STATUS.md`, `RUN-AND-VERIFY.md`, `00-FILE-GUIDE.md`. |

## 3. The numbers (composed aircraft, 62.688 kg, 12S21P, ISA, clear air, EMCON-2)

| quantity | level flight (revision 4–5 books) | **racetrack (revision 6 books)** | orbit (fallback) |
|---|---:|---:|---:|
| `mass` station power, W at the pack | 1,158 | **1,168** (lap mean) | 1,234 |
| `mass` station time, h | 3.3763 | **3.3462** | 3.1681 |
| against the 3.42 h floor (R-mass-LE-5) | −157 s | **−266 s, NOT MET** | −907 s |
| `ops` station power, W (layer 1's polar) | 1,125 | **1,134** | 1,194 |
| `ops` station after the calm transit, h | 3.33 | **3.30** | 3.13 |
| pattern | — | legs 1,817–1,821 m, turns 90–92 m / 15.8–15.9 s, 13.4–13.7 % of the calm lap turning | R 90 m, lap 32 s |

(`mass` and `ops` differ in the fourth figure because `mass` flies prop's trimmed point at 18.08 m/s and `ops` layer 1's
cruise point at 17.90 m/s; the two polars agree on the pattern debit to 2 %, which the selfcheck requires.)

**The owner should read the floor line.** The aircraft was 157 s under the page's 3.42 h floor; booked on the pattern
it will fly, it is 266 s under. Had the orbit been booked alone, as first proposed, it would be 907 s under. R-mass-LE-5
remains NOT MET and remains the owner-accepted deviation of 2026-10-07; nothing here closes it.

In wind along the legs the racetrack's lap-mean power does not rise (the slow upwind leg shrinks the turns' share of
the lap: 13.4 % at 0 m/s, 7.1 % at the 13.4 m/s hold limit), where the orbit's does; and the racetrack has no
downwind-bank limit, since its turns are flown in the air mass. Its hold limit is the credited `W_HOLD` on the upwind
leg's ground speed, the same figure as the orbit's, so the availability model is unchanged and conservative.

## 4. What this does not do

* It does not fly, simulate or measure anything. R-WIND-LE-6 and R-MODES-LE-9 are the tests; `WIND_REALIGN_DEG` is
  ASSUMED.
* It does not change the string count, the composed mass, the CG or any growth gate; those stay on the level chain.
  The growth gate (e) is therefore 1.8 min optimistic against the booked station; stated in `mass`'s report.
* It does not compute anything about the payload's emission, footprint or pointing (D7). The station box that
  decides racetrack-or-orbit is the operator's; the pattern is sized to the stand-off band on any heading.
* It does not re-run the availability on the racetrack; sections 4–5 of `wind` stay on the orbit (conservative).
* It does not implement the three declined fixes.

## 5. The gates

```sh
sha256sum -c FROZEN-26E-MANIFEST.txt     # gate 0: 17 x OK (re-pinned manifest, footer-only change)
python3 build_all.py                     # 26 modules + 26 pages
python3 test_26ele.py                    # regression suite, with TestHoldPatternBooking
python3 provable_claims.py --check       # 128 claims (120 + 8 LE_*), all VERIFIED
python3 audit_crosscheck.py              # cross-module audit (informational)
python3 requirements_register.py --check # the R-id register (informational)
```

What each said is in `26ELE-BUILD-STATE.md` (revision 6), written from the run.

Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
