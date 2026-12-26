# Fischer 26E — response to the handover of 2026-10-06 (revision 4)

# Revision 6 addendum (the aircraft re-converged on Tier B8)

Closes the items revision 5 left open (full account in `briefs/Fischer26E - Rebaseline 6.md`):

| Item | Answer |
|---|---|
| Re-converge on a tier | Done on **Tier B8** (8 W RF, 43 W DC at the 12 V rail, 258 g, Starlink Mini kept, 2.4 GHz). One constant, `pd.RADIO_TIER`; the hotel row, the avionics mass, `sys`'s phases and `mfg`'s BOM all read it. Station hotel **183.5 W**; **65.05 kg**, 4.70 m^2, span 6.86 m, 12S20P; **1.599 h** on layer 1's chain, 1.597 h on `mass`'s, 1.600 h on `prop`'s. |
| Descent (the SITL finding) | Derived from the drag polar: constant EAS at V_Cmax, no thrust, hotel drawn: 1.73 m/s mean, 30.8 min, 94.2 Wh (rev 4 booked 4 m/s, 13.3 min, 35 Wh). In `pd`, `ops`, `ardu`, `install`, `sig`. **ArduPilot SITL was not re-run (not installed here); the recorded runs are the rev 4 aircraft's.** |
| A-56 | Closed: `sys` owns the sky fraction (55 deg half-cone CITED) and R-SYS-7 is the availability rule (50% of the above-mask sky, ASSUMED): bank limit 43.5 deg. |
| Freeze residue | A-15, A-18, A-51, A-53 and the propeller-efficiency citation closed; loop 5 of 5, no limit cycle. Published: harness +0.7%, recovery row +0.5%. |
| Still live | A-39 (trim step 2.76 deg against 2.0), A-41 (cost EUR 60.2-141.6k), A-46 (winding 151 against 150 deg C; 134 on `prop`'s model). |

Tiers against the new baseline (margin to 1.5 h; all four hold it):

| Tier | Station hotel | Margin |
|---|---:|---:|
| A | 111.7 W | +0.335 h |
| B 1 W | 162.8 W | +0.139 h |
| **B 8 W (the aircraft)** | **183.5 W** | **+0.099 h** |
| B+ | 150.9 W | +0.176 h |

# Revision 5 addendum (handover of 2026-10-07)

Answers section 2 (comms architecture), section 3 (radio sourcing and security) and the re-pricing in section 5.
Full account in `briefs/Fischer26E - Rebaseline 5.md`; security note in `Fischer26E - Radio Security.md`. The aircraft is **not**
re-converged in revision 5: the tiers were an overlay on the frozen rev 4 aircraft (re-converged in revision 6, above).

| Item | Answer |
|---|---|
| 2.1 Jetson | Orin Nano Super replaces the NX in `sys`, `pd`, `loft`, `mfg`. Power- and mass-neutral at 15 W; relay-only and descent now run at 15 W (the NX's 10 W mode does not exist on the Nano). Kept on relay-only. |
| 2.2 Relay radio | `sys.RADIO_TIERS` A / B / B8 / B+ with cited vendor specs; every `relay` budget and mesh table re-run per tier. The rev 4 placeholder was optimistic: base-rate radius 51.9 km against 16.1 (A), 30.8 (B), 87.3 (B8), 68.2 km (B+). Aircraft per 100 km front for 24 h at the base rate: **56, 32, 16, 16** (rev 4: 20). |
| 2.3 Tier A without Starlink | Chain stays connected under n-1 in every row. It carries telemetry, not mapping: **under 0.2 Mbit/s per node against 11.2**. |
| 2.4 Cost | RF line split into pods and the tiered radio; `mfg` §11a options A-D per tier plus attrition. Baseline T1 EUR 59.8-140.8k; relay-only upper bound 23.3-54.2k. The tier moves a unit by under EUR 4k. |
| 2.5 Website | Not in this tree; items listed in `briefs/Fischer26E - Rebaseline 5.md`. |
| 3 | `Fischer26E - Radio Security.md`: both options on one airframe, the three grounds, the untrusted-pipe rules, the recommendation. SL5200 datasheet prints 2 W, not 12 W; Microhard is Canadian. |

Hotel and margin as revision 5 stated them, an overlay on the frozen rev 4 aircraft (superseded by the revision 6 table above):

| Tier | Station hotel | Margin | With SITL descent |
|---|---:|---:|---:|
| A | 111.4 W | +0.254 h | +0.169 h |
| B 1 W | 162.6 W | +0.071 h | -0.014 h |
| B 8 W | 183.2 W | +0.036 h | -0.049 h |
| B+ | 150.6 W | +0.105 h | +0.020 h |

New requirements: R-RELAY-9 (bench-test the radios; Silvus MCS table not public, Tier A units not the brochure's maker),
R-RELAY-10 (untrusted-pipe rules). R-RELAY-2 is now the radio tier per airframe.

---


Answers section 3 (items 3.1 to 3.6) and item 7.4, on the operator's statement of the role
(2026-10-06): the 26E is **a flying mast**. A line of them at 3,200 m AGL along the front
extends the ground radios forward and between nodes, every node backhauls to Delta over its
own Starlink, and losing one node weakens the mesh without cutting it. Mapping rides on
top. Every figure below is printed by the
module named; run it to check. The other packages' sections (26-M, IFF, 26E-LE, K4, Lisa)
are not in this tree and are not answered here, with one consequence for 26E-LE noted at
the end.

| Item | Asked | Answer | Where |
|---|---|---|---|
| 3.1 | Relay duty as a continuous power load, including the climb | Booked in every flight phase. Rev 4: station hotel **155.3 W** with a 17.3 W relay row, **63.39 kg**, 12S19P. **Rev 6: the relay row is the Tier B8 radio, hotel 183.5 W, 65.05 kg, 12S20P, 1.594 h on layer 1's chain and on `prop`'s.** | `sys`, `pd` |
| 3.2 | Burst transmit peak | Every emitter keyed at the WOT climb at end of discharge (rev 6, Tier B8 booked at its rated output continuously): 242 W hotel + 2,761 W motor = **83.4 A**, 4.17 A per cell against a 12 A rating. The 12 V converter sees 84.3 W and must be rated **105 W continuous** (R-RELAY-6). The radio is already booked continuous, so the burst costs no energy over it: a rail-sizing case, not an energy case. Burst length (2 s) is ASSUMED; AP.1 gives neither. | `relay` §3.2 |
| 3.3 | Identification receiver and beacon: mass, power, heat | SWEUKR Option C hardware (ESP32-C3 + EBYTE E22 433 and 868/915 MHz, 30 dBm, 2 s period). Beacon **1.93 W** (7.95 W keyed), courier receive bank **1.91 W**, set **322 g**. LoRa airtime 452.6 ms at SF10/125 kHz for 30 bytes (Semtech AN1200.13). Heat 1.28 W per boom-root box, 2.1 K rise: no heat path needed. Two sub-GHz boxes at opposite boom roots 1.65 m apart; CG shift +0.85% MAC, inside the 2% design margin. Isolation to the mast pods, dome and Starlink is a coupling test (R-RELAY-4). | `sys`, `pd`, `relay` §3.3 |
| 3.4 | RELAY_RESERVE: compute it or reject it | Computed: relay-only flight draws 1,266 W at the pack against 1,314 W mapping; each hour of reserve costs **18.9 kg** of aircraft (84.2 kg for 1 h). **Rejected** as a separate reserve. Replaced by R-RELAY-1: the operator states the relay-only time and the aircraft is re-sized to it. Until then the 0.100 h margin buys about 6 min of relay-only flight after mapping. | `relay` §3.4 |
| 3.5 | Starlink pointing on a banked, turning airframe | Mini field of view 110° (spec sheet). At a 25° mask the array sees 74.5% of the sky level and **68.2% at 20° bank**; the high-wing side loses the low sky and the orbit's 10.2°/s yaw rate must be tracked. Tracking of body rates and re-acquisition time are unpublished: flight test R-RELAY-3, which also confirms in-motion use is allowed on the service plan. | `relay` §3.5 |
| 3.6 | Relay-versus-mapping arbitration | `would_break_link_to(ac, masts, must_hold, ridge)` on a link budget with a knife-edge ridge and 0.6 of the first Fresnel zone kept clear. One hop to a 15 m mast holds to **51.9 km** at 3,200 m AGL; at 600 m behind a 100 m ridge 2 km from the mast, 11.7 km. The radio is `sys`'s C2 class until R-RELAY-2 picks the relay radio. | `relay` §3.6 |
| 3.7 (new) | The mesh as the primary role | Altitude is the mast: behind a 100 m ridge 2 km in front of a ground user, a 15 m ground mast reaches **2.0 km**, a 26E **52 km**. Spacing that survives any one node lost (its neighbours keep half a node's ground radius of reach across the gap and still reach each other air to air): **26 km at 115.2 kbit/s, 8.8 km at 1 Mbit/s, 4.4 km at 4 Mbit/s**, i.e. 20, 52 or 96 aircraft to hold a 100 km front for 24 h (4 per station, `ops`). The users' data rate, not the airframe, sizes the fleet. **Backhaul binds first:** mapping takes 11.2 of the Mini's 12 Mbit/s, leaving 0.8 Mbit/s for every client in a node's cell; mesh-only, 11.8 Mbit/s (R-RELAY-7). Mesh-only endurance 1.69 h against 1.63 h mapping on the same pack. | `relay` §3.7 |
| 7.4 | ArduPilot | ArduPlane Plane-4.7.1 parameter file with every line sourced, Lua recovery and icing scripts, the sortie mission, and the aircraft as a JSON SITL flight model. Flown in SITL rail to canopy: the 1.5 h design sortie held at 16.72 m/s EAS, 1,345 W in the orbit, landing 0.7 Ah above the battery-low threshold; it also lands in 6 m/s crosswind and moderate turbulence. The runs found a takeoff below stall (fixed) and that the clean glide sinks 1.2 m/s, not the 4 m/s `pd` books: 26 min and 112 Wh more per sortie (UPSTREAM FINDING). Results in `ardupilot/sitl_results.json` and the F.E-ARDU page. | `ardu`, `ardupilot/` |

## Decisions the operator owes

* **R-RELAY-1**: the station time the mesh must hold and whether mapping runs throughout
  (longer holds cost 18.9 kg per hour).
* **R-RELAY-7**: the data rate each ground user and client aircraft needs to Delta, and
  the traffic priority on each node's Starlink. It sets the spacing and the fleet.
* **R-RELAY-8**: the reach a lost node's gap must keep and the stand-off behind the line.
* **R-RELAY-5**: the fleet's channel-set count. The courier bank is one fixed-frequency
  module per set per band: 20 modules at 10 sets. One set per band is 168 g.
* **R-RELAY-2**: the relay radio, to replace the C2-class budget.

## For 26E-LE

Module files changed in revision 3, again in revision 4 and again in revision 6 (`pd`, `sys`, `relay`,
`mfg`, `loft`, `ardu`, `install`, `sig`, `ops`, `env`, `rec`, the claims ledger and the audit in revision 6), and every
output downstream of `pd` moved with the 65.05 kg aircraft. 26E-LE must re-pin its hashes against this tree before
it cites any number from it.

## Not answered

Section 4 items 4.2 (release interlock), 4.3 (separation timing), 4.4 (release-step CG
tables) and 4.6 (jettison policy) for the 26-M are weapons-release engineering. They are
not part of this package and were not worked.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
