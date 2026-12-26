# REVISION 4 — the handover of 2026-10-06 (relay duty, identification set, ArduPilot)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Read `briefs/Fischer26E - Rebaseline 3.md` for the frozen rev-3 aircraft and `Fischer26E - Layer 3 Specification.md` for the
house rules (all still apply). Revision 4 answers section 3 (items 3.1 to 3.6) and item
7.4 of `HANDOVER-2026-10-06-engineering-packages.md`. Sections that concern other
packages (26-M, IFF, 26E-LE, K4, Lisa) are not answered here.

## What changed in the aircraft's inputs

* **3.1 Relay transmit is continuous, including the climb.** `sys` books the MANET relay
  transmit in every flight phase (launch, climb, station, descent). The rev-3 phase
  "station, relay-active" is gone; its complement is "station, relay off (mapping
  only)" (`sys.HOTEL_STATION_NORELAY_W`, `sys.ENDURANCE_SYS_NORELAY`). Layer 1 carries
  the transmit as its own `HOTEL_ITEMS` row.
* **3.3 The identification set is real hardware.** The SWEUKR IFF Option C beacon
  (ESP32-C3 + EBYTE E22 433 MHz and 868/915 MHz modules, 30 dBm, 2 s period) and the
  courier receive bank, one fixed-frequency E22 per channel set per band
  (`sys.ID_SETS` = 10 gives 20 modules). Currents: Espressif (C3), EBYTE (E22 receive and
  mass), SWEUKR §6.2 (E22 transmit). LoRa airtime by Semtech AN1200.13
  (`sys.lora_airtime_s`). Layer 1 carries the set's mass in the avionics row
  (`pd.ID_SET_MASS`, cited from `sys.ID_SET_KG`) and its power as a hotel row.
* **3.2, 3.4, 3.5, 3.6** are computed in the new module `fischer26e_relay.py`: the burst
  peak, RELAY_RESERVE (computed and rejected as a separate reserve; R-RELAY-1 instead),
  Starlink Mini pointing on a banked airframe, and `would_break_link_to()` on a
  knife-edge Fresnel ridge model.
* **7.4 ArduPilot.** The new module `fischer26e_ardu.py` maps `fcs`'s laws onto
  ArduPlane Plane-4.7.1 and writes the parameter file, Lua scripts, mission and the
  SITL flight model's data; `ardupilot/` holds the JSON SITL backend and the run tools.

## The role, as the operator stated it (2026-10-06)

The 26E is a flying mast. A line of them along the front extends the ground radios forward
and between nodes; every node backhauls to Delta over its own Starlink; a lost node
weakens the mesh and does not cut it. `relay` §3.7 sizes that line: n-1 spacing per data
rate, aircraft per 100 km of front (nodes × `ops.N_AC_FLEET`), and each node's Starlink
uplink as the mesh's capacity limit while mapping. Relay is on in every phase, so station
time is mesh time.

## Re-converged

The hotel rose from 132 W to 155.3 W on station and the avionics row by 0.32 kg. The
loop (`pd` against `mass`, wing-only relaxation 0.5) limit-cycled between `prop`'s
two-blade and three-blade solutions (U11 motor group 1.39 ↔ 1.58 kg). It was frozen at
the state where `mass` composes inside all five bands: MTOW 63.39 kg, S 4.55 m²,
span 6.745 m, wing root 1.285 m, 12S19P, 1.632 h on station.

## Findings the claims re-pin wrote into the ledger

* `pd.ETA_PROP_CRUISE` (0.7952) carries the limit cycle's residue against `prop`'s
  0.7899. Within the snapshot tolerance; it moves when the loop is next run.
* Endurance on `prop`'s own chain at the composed mass is 1.600 h: the requirement
  holds by **0.100 h**, not the 0.132 h layer 1 prints. Use 0.100 h as the margin.

## Found in SITL after the freeze (UPSTREAM FINDING, not yet in the loop)

* The SITL sortie found that the 26E cannot glide down at `pd.DESCENT_RATE` (4 m/s, ASSUMED). It has no drag device, and its clean glide sinks 1.34 m/s at cruise speed and 1.92 m/s at V_Cmax (`pd.drag_polar` at 3,700 m). ArduPilot's TECS holds cruise speed at idle, so the descent from 3,200 m took 39.5 min (1.23 m/s) where `ops` books 13 min, and drew 147 Wh where `pd` books 35 Wh. On `pd`'s books the extra 112 Wh is 5 min of station: 1.600 h becomes about 1.51 h, a margin of under 1 min. In the same sortie the climb drew 1,669 Wh against the 1,880 Wh `pd` books, so the flown mission still closed: 1.5 h held, landing 0.7 Ah above the battery-low threshold. The sortie cycle grows about 26 min and `ops`'s fleet stays at 4 per station (2.54 becomes about 2.9 committed at 0.75 availability). For a flying mast the slow glide is still relay time, because relay transmit is on in descent. A DO_CHANGE_SPEED to V_Cmax for the descent leg halves the penalty. Owners: `pd` (derive the descent from the polar), `ops`, `ardu`.

## What the operator must decide

* **R-RELAY-1**: the station time the mesh must hold, and whether mapping runs throughout.
  Each extra hour costs 18.9 kg of aircraft; no separate reserve is carried.
* **R-RELAY-7 / R-RELAY-8**: the data rate users need to Delta, the uplink priority, the
  reach kept across a lost node's gap and the stand-off. They set spacing and fleet.
* **R-RELAY-5**: the fleet's channel-set count. The courier bank's 20 modules follow it.
* **R-RELAY-2**: the relay radio. The link budget uses `sys`'s C2 class until then.

## What other packages must do

* **26E-LE** pins module hashes. `pd`, `sys`, `loft`, `install` and the ledger changed, two
  modules are new, and every output downstream of `pd` moved. Re-pin before citing.

## Not answered, by decision

Handover items 4.2 (release interlock), 4.3 (separation timing), 4.4 (release-step CG
tables) and 4.6 (jettison policy) for the 26-M are weapons-release engineering and are
not part of this package.
