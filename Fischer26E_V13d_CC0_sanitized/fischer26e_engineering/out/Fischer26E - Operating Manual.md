# Fischer 26E — Operating and maintenance manual (revision 13, generated)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

**Status.** This manual is generated from the engineering package. The aircraft has not flown; every limit below is an analysis
figure (owner in brackets), and the flight-test plan (`ftp`) proves or amends each one in order. A figure marked † rests on an
input the package labels ASSUMED. Read `Fischer26E - Specification.md` first.

## 1. Limits (never exceed)

| limit | value | owner |
|---|---|---|
| MTOW | **65.1 kg** | `pd.MTOW` |
| CG range (full set, % MAC) | aft static margin ≥ 5% with the design margin; nose ballast station at x 50 mm | `sd`, `mass` |
| Airspeed | V_min 15.4, cruise 16.7, V_Cmax **21.7**, V_D 24.1 m/s EAS (V_D is never flown) | `pd`, `sd`, `ftp` R-FTP-3 |
| Load factor | +4.50 / -2.28 g limit | `sd.N_LIMIT_POS` |
| Bank | 31° (cruise speed reaches V_min × √n); 45° downwind in a windy orbit † | `ardu`, `wind` |
| Wind at station height | hold a ground-fixed orbit to **15 m/s** at cruise, 20 m/s at V_Cmax (station 1.13 h) † | `wind` R-WIND-1/3 |
| Surface wind, launch | mean ≤ **2.3 m/s** crosswind component; rail trained into wind; never a tailwind component; mean wind ceiling 10 m/s | `ops` 1c, `sd` R-SD-XWIND |
| Surface wind, recovery | ≤ **5 m/s** at 10 m in the required field | `ops` 2, `rec` |
| Ambient | -40 to +50 °C; above +45 °C pack temperature do not launch | `pd`, `env.T_PACK_LAUNCH_GATE_C` |
| Visible moisture | **no flight in cloud or precipitation at a static air temperature below +0 °C** (icing); if entered, declare icing (SCR_USER2) and leave the cloud; station 1.04 h if entered | `env` R-ENV-7, `ops` R-OPS-16 |
| Station altitude | 3,200 m AGL design; fence cap 3600 m AGL † | `pd`, `modes` |
| Pack | discharge cut 3.0 V/cell; charge ≤ 0.5 C, never below +5 °C cell; store and ship at 30% SOC | `sys` R-SYS-4/6, `ops` |
| Deployment | release at **290 m AGL** nominal; no survivable deployment from an upset below 417 m AGL; canopy only with the prop stopped and folded | `rec` R-REC-4 |
| Catapult | reservoir 5.81 bar(g) design field, **7.18 bar(g)** hot-and-high corner; hold-down 246 N at the wind ceiling | `ops` 1, 1c |

## 2. Pre-flight (≈ 23 min)

1. **Airframe.** Wing root: 4 × M8 torqued and witness-marked; boom roots 4 × M6 each; control surfaces free, no play; prop folds and unfolds freely, hub tight [`sd` §4].
2. **Pack.** Serial logged; OCV within the lot band; temperature ≥ +5 °C for charging, pack set-point +5 °C on the umbilical in the cold; at −40 °C soak the umbilical warm-up takes **30 min at 423 W** (pack) and 30 min at 18 W (avionics bay) [`env` §2, §8a].
3. **Recovery system.** Canopy repacked within its pack life; 6 reefing cutters and the pilot-chute charge serial-logged and armed last; airbag blower test; hatch latch free [`rec`].
4. **Cryocooler.** On the umbilical **8 min** before launch; turret cold before the rail [`ops` timeline].
5. **Avionics.** Parameter file hash matches the manifest (operations set, never the flight-test overlay: R-MODES-6); rally point, fence and the sortie's map tiles loaded; EKF origin set from the surveyed launch point (`SET_GPS_GLOBAL_ORIGIN`); `SCR_USER1 = 1` (recovery script armed); ARMING_CHECK 28598 (no GPS, no RC) [`modes` §4–5, `nav`].
6. **Radios.** Mesh radio firmware hash checked; MAVLink2 signing keys loaded; EMCON profile set (silent sortie: every emitter off, R-HARD-3) [`Fischer26E - Radio Security.md` §3, `hard` §5].
7. **Catapult.** Rail trained into wind within the heading tolerance; reservoir to the field's pressure (above); hold-down latched; area clear to the recovery zone.
8. **Weather.** Station wind forecast at ~650 hPa against the hold limit; surface wind against the launch and recovery limits; no visible moisture below +0 °C on the climb or the station.

## 3. Launch

1. ARM in AUTO from the GCS; the throttle comes on at the rail acceleration threshold (TKOFF_THR_MINACC); the crew fires the rail.
2. Exit at 1.2 V_s; NAV_TAKEOFF to 417 m, then the climb loiter over the field to 3,200 m AGL in about **30 min** [`pd.MISSION`].
3. **Rail abort:** DISARM before the rail fires, or the rail's own interlock. There is no abort after the rail fires: the aircraft flies.
4. Ground hazard: stand clear of the prop disc (813 mm) and of the rail's travel; the reservoir is a pressure vessel [`ops` §4].

## 4. The sortie

* The aircraft flies the whole sortie in AUTO: climb, transit, **90 min** on station, the glide-down at V_Cmax, the rally loiter, the release. Planned airborne time **2.52 h**; the recovery script's hard time ceiling is 2.97 h after arming [`nav` §6, `modes` §2].
* **Operator commands** (MAVLink, signed): HOLD (LOITER), RESUME (AUTO), GOTO (GUIDED), RE-PLAN RALLY, RECOVER NOW (RTL → rally), DEPLOY NOW (canopy, above 417 m AGL unless the aircraft is already lost), EMCON [`modes` §5].
* **Link loss, either or both:** nothing changes; the mission continues; the sortie ends at the rally point on its planned timeline. **No autonomous action ever returns the aircraft to the launch site.** Do not re-position the launch team to "help" a silent aircraft; it is not coming [`nav` R-NAV-5].
* **GNSS jammed or spoofed:** the aircraft navigates on the onboard map (image chain) by design; GNSS is a validated bonus. Expect position accuracy of the order of 6 m on the image chain †, 364 m on VIO over featureless ground †, and 2.0 km per 20 min on dead reckoning if both fail [`nav` §3].
* **Jammer in view:** the mesh falls to its lowest rate; the second band is keyed; RSSI is logged and two nodes' reports give a jammer fix to about ±4 km (R-AJ-5) [`aj` §4].
* **Energy low:** BATT_LOW → RTL to the rally (the rally leg is inside the threshold); BATT_CRT → canopy where it is [`ardu`, `modes` §3].

## 5. Recovery

1. The aircraft arrives at the rally point at 290 m AGL, holds speed and height for 10 s, and releases: motor braked, prop folded, hatch off, pilot chute, 4 reefed stages, airbag; touchdown at **5.0 m/s** about 1 min after release; drift per the surface wind [`rec`, `ops` §2].
2. **Recovery zone:** radius 0.86 km on the image chain, 31.7 km on dead reckoning alone, at the 5 m/s wind limit; clear it [`nav` R-NAV-7].
3. On the ground: approach from upwind; **safe the unfired cutters and the pilot-chute charge first**; collapse the canopy (two crew above 12.9 m/s †); disconnect the pack; offload the product by cable (silent sortie); the aircraft and the team leave by separate routes [`ops` §2, §4, `hard` §5].
4. Turnaround **20 min**: pack swap, recovery module swap, inspection (§7) [`ops` timeline].

## 6. Pack handling

* Charge at ≤ 0.5 C, 3.6 h to full on the 1.5 kW field charger; **never below +5 °C** cell temperature (plating) [`sys` R-SYS-6, `ops`].
* Store and transport at 30% SOC (IATA PI 965 ceiling adopted); packs separated from the aircraft and from each other by **0.9 m** †: a full-pack thermal runaway releases 22 MJ † [`ops` §4a].
* Pack life: the mission's energy margin is 3.0%, so a pack is retired for this mission once a capacity check (C2 of `cell`) shows it below 97.0% of its new capacity; at the class fade rate that is about **101 cycles** † (R-CELL-3). Log every cycle [`cell` §4].
* A pack that has been dropped, swollen, or exposed above +45 °C is quarantined at the storage separation and not flown.

## 7. Inspection and life

* **Every sortie:** control surfaces and hinges; prop hub and fold; shoe fitting for bearing damage (R-FLUT-FAT-2); boom roots; canopy and lines for burns and tears; airbag; the hatch; the turret window.
* **Every 10 sorties †:** root fitting bolts re-torqued; boom tube for cracks at the root; pack retention; harness chafe at the frames.
* **Fatigue:** on `flutter`'s spectrum (one launch, the gust exceedances, one opening shock, one airbag landing per sortie) the shortest detail life is the root_bolt at 590,833,740 sorties, far beyond the 1,000-sortie airframe life, so no component is life-limited by fatigue analysis; the intervals above are damage-tolerance inspections, ASSUMED until the fatigue coupons (R-FLUT-FAT-1) and the first airframe's inspections set them.
* **Life-limited by the analysis:** the pack (above); the reefing cutters and pilot charge (one event each); the canopy (repack life per the maker †).
* **Acceptance test:** 61 ATP items (`mfg`), the pack's usable energy (ATP-22 ≥ 4,560 Wh) and the compass swing at cruise current (ATP-49) among them; the ATP is run before first flight and after any pack, radio or turret change.

## 8. The silent sortie

Default where jamming or direction finding is expected: every emitter off from the rail to the canopy (mesh radio, C2, Starlink,
ID beacon, dome); the product is recorded onboard (2.0 GB per station) and offloaded by cable at the
rally; station 1.69 h; the identification beacon's silence is the operator's decision (R-HARD-5) [`hard` §5].

## 9. What this manual does not cover

The ground control station (not defined); the Jetson navigation software (specified, not written); a safety case (R-SYS-11, SORA);
field repair; spares. All are open items in `Fischer26E - Completion Status.md`.

Generated by `make_26e_manual.py`. All rights reserved; not for distribution without the owner's written consent; export-control status in
`Fischer26E - Ownership, Licence and Export Control.md`.
