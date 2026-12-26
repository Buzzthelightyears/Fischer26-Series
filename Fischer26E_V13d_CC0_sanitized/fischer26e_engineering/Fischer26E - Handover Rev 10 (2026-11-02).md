# HANDOVER: Fischer 26E engineering package, after revision 10 (2026-11-02)

Baseline: this tree; read the rev 8 and rev 9 handovers first. Operator direction: "make sure the aircraft is as hardened as
possible to resist and fly during jamming conditions in the Ukraine war; it is a non-payload (no weapon), purely ISR aircraft".

## Done
* **`fischer26e_aj.py` (rev 10 edits, 1b and 6a):** the Russian EW classes by reported band (Zhitel, Pole-21, Borisoglebsk-2, the
  trench anti-drone class, Shipovnik-Aero, Tirada/Tobol; ERPs ASSUMED, R-AJ-4) and which link each can reach; L-band rejected as a
  second band (inside the wideband sets), 5.8 GHz adopted (reached only by the trench class); the recommended fit ADOPTED as the
  flown configuration (0.75 kg, 13.8 W, +1.6 min over 1.5 h on the frozen airframe); GNSS never primary (R-AJ-8). UPSTREAM
  FINDING: the fit is not in layer 1's books.
* **`fischer26e_nav.py`, `fischer26e_modes.py`:** EKF source set 1 = the Jetson's image chain (DEFAULT), GNSS = set 2 only when
  the Jetson validates it; the second band keyed when 2.4 GHz is jammed.
* **`fischer26e_hard.py` (new):** the threat as the design case; the dependency audit (12 outside dependencies, 8 closed in the
  design, the map and the recorder sized here, the image chain's match rate R-NAV-4); the FULL fit (aj's five items incl. the
  IMU, plus a 2 TB NVMe carrying a 105 GB reference map + DEM and the recorder, plus the top-mounted antenna farm): 1.06 kg, 20 W,
  about EUR 13,600, -0.1 min on the frozen airframe; the aircraft re-converged through `ro.pd_state` + `pd.size_design` to carry it
  with the 5% margin: **69.05 kg, 4.99 m^2, 12S22P** (+4.22 kg, +2 strings, UNFROZEN); the silent sortie (every emitter off:
  Starlink, mesh radio, C2, ID beacon, dome; 103 W hotel; 1.69 h on the frozen airframe; product on the SSD, on the ground 2.6 h
  after launch); the denied-day sortie in 11 steps; what hardening does not buy. R-HARD-1 to -5.
* Claims 219 (2 new), tests 89 (5 new), pages 27.

## What does not close
1. **The hardened aircraft is an unfrozen fixed point.** Freezing it (wing on the grid, whole strings, CG, pack station) is the
   REBASELINE-6 loop: revision 11, if the operator adopts R-HARD-1. Until then the fit is an overlay that costs the margin.
2. **The image chain decides everything** (R-NAV-4): over snow, sand or cloud the aircraft is on VIO's anchor error and then DR.
3. **Every decibel is a class figure** (R-AJ-1 processing gain, R-AJ-3 airframe shield) and the EW classes' ERPs are ASSUMED (R-AJ-4).
4. **The silent profile's identification question** (R-HARD-5): silent means invisible to the fleet picture.
5. **Nothing has flown.** R-HARD-4 is the acceptance sortie.
6. Everything open from revisions 8 and 9.

## Facts to carry
* `hard` imports `aj`, `nav`, `modes`, `isr`, `relay`, `ro`; it uses `ro.pd_state` and restores pd exactly (test).
* The silent hotel removes the keys ("starlink", sys.RADIO_KEY, "c2", "id_beacon", "dome") from relay.STATION_ASSIGN.
* The map strip is 100 km x 2 r_gnd; the recorder is the MWIR stream x the station.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
