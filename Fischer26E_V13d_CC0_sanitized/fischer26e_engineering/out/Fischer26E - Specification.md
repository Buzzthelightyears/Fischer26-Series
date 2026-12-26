# Fischer 26E — Specification sheet (revision 13, generated)

**Maturity: TRL 2, analysis only.** Every figure on this sheet is computed by the engineering package from stated inputs; none
has been measured, flown or simulated except where a line says so. A figure marked † rests on an input the package labels
ASSUMED. The design package itself (33 executable modules, 227 independently re-computed claims, a requirements
register) is the product; the aircraft is its subject. This sheet supersedes every number on the F.7E encyclopedia page.

## What it is
A battery-electric, catapult-launched, parachute-recovered fixed-wing ISR aircraft: a cooled-MWIR zoom turret on the belly, a
MANET mesh radio with Starlink Mini backhaul, two wing mast gimbals and a dorsal dome mast. No weapon, no dispensable store.
Designed to hold station at 3,200 m AGL as a flying communications mast with mapping on top, and to complete its
sortie with no satellite navigation and no link from the rail to the canopy.

## Airframe
| | |
|---|---|
| MTOW | **65.1 kg** (composed from the parts list: 65.1 kg) |
| Wing | 4.70 m², span 6.86 m, AR 10, SD7062 section, two-piece on a carry-through |
| Pod | 2.75 m; twin booms; h-tail span 1.68 m |
| Turret | 262 mm cooled-MWIR zoom ball, 3.97 kg, fixed (no retract) |
| Pack | 12S20P silicon-anode 21700, 5,530 Wh nominal, 4,700 Wh usable, 17.1 kg † (cell quote-only, unmeasured: R-PD-CELL) |
| Motor / prop | 2.6 kW class pusher, 32 in folding |
| Limit load | +4.50 g (gust-critical); V_D 24.1 m/s EAS; flutter cleared by analysis to 28.9 m/s (GVT pending) |

## Performance (ISA day, clear air, design field 500 m)
| | |
|---|---|
| On station | **1.59 h** at 3,200 m AGL with relay and mapping on; requirement 1.5 h (+5.7 min) |
| Station speed | 20.1 m/s TAS (16.7 m/s EAS), L/D 15.1, 1368 W at the pack of which 183 W hotel |
| Sortie | climb 30 min, station 90 min, glide-down 31 min: 2.52 h rail to canopy |
| Wind at station height | holds a ground-fixed orbit to 15 m/s at cruise, 20 m/s at V_Cmax for 1.13 h † |
| Cold corner | −40 °C air at station: 1.60 h with the heaters; ground soak −40 °C |
| Hot corner | 1,500 m field, ISA+35: 1.44 h (outside the requirement as written) |
| Icing | not cleared; 1.04 h if entered inadvertently, exit required |
| Temperature envelope | -40 to +50 °C ambient (avionics bay heated; hot side open, R-ENV-12) |

## Sensor
| | |
|---|---|
| MWIR 300 mm | GSD 0.16 m at nadir from 3,200 m; NIIRS 6.6 (night, Nordic); NIIRS 7 not reachable |
| EO ID channel | GSD 0.075 m; NIIRS 7.1 (day) |
| Geolocation | CEP50 4.4 m at nadir with GNSS; 8.5 m on the image chain without GNSS † |

## Links, navigation, denial
| | |
|---|---|
| Mesh radio | Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W; ground reach 87 km to a 15 m mast at the base rate; air-to-air 87 km |
| Backhaul | Starlink Mini, 12 Mbit/s uplink †; policy and in-motion terms unresolved (R-NAV-8) |
| C2 | 915 MHz MAVLink2 signed, rear-area link only (band legality for the theatre unverified) |
| GNSS | never primary: EKF source set 1 is the onboard image-referenced chain (6 m †); 4-element CRPA L1+L5 †; GNSS taken only when validated |
| Link loss | Continue; no autonomous action returns to the launch site; recovery at a pre-planned rally point; hard time ceiling 2.97 h after arming |
| Jamming | mesh J/S tolerance -0.5 dB baseline; with the hardening fit a 100 W jammer must be inside 52 km (ground hop) / 7.9 km (air-to-air) / 1.3 km (GNSS) † |
| Silent profile | every emitter off, product recorded onboard, offloaded at the rally |

## Launch, recovery, operations
| | |
|---|---|
| Launcher | pneumatic rail 4.65 m, stroke 3.0 m, folds in two; trained into wind; mean crosswind limit 2.3 m/s (8 m/s requirement not met: R-SD-XWIND) |
| Recovery | 64.4 m² reefed cross canopy, 4 stages, airbag; release 290 m AGL; sink 5.0 m/s; surface-wind limit 5 m/s |
| 24 h overwatch | 4 aircraft, 7 packs, 3 chargers per station (calm-air figure; wind-adjusted in `wind`) |
| Pack life | the 5% station margin is a 3.0% energy margin: about 101 cycles per pack at the class fade rate † (R-CELL-3) |
| Catastrophic rate | 3.7e-03/FH on class figures † against a 1e-6 objective; recovery is demanded every flight; SORA ground-risk case required (R-SYS-11) |

## Cost (first unit, EUR, rev 7 BOM)
| | |
|---|---|
| First unit | **EUR 60k – 142k** (the turret is 56% of the low figure); 10th unit EUR 48k – 115k |
| Hardening fit | + EUR 7,270 class figure †, +0.75 kg |
| F.7E page said | EUR 25k – 45k, 29 kg, 4 h: superseded |

## What the buyer gets
The executable design package (pure Python, deterministic, every number re-derivable), 33 generated chapter pages, the ArduPlane
parameter set and Lua scripts (generated, SITL-flown at rev 4, rev 8–13 changes unflown), the SITL flight model, the drawing set and
OpenSCAD source, the wiring schematic and pin-outs, the operating manual, the QA, configuration-management and training documents,
the SORA determination, the GCS definition, the fleet life-cost model, the test plan, the ICD, the cell test specification and bench
reducer, the requirements register, the Jetson navigation decision logic as a tested reference implementation (not flight software),
and the handovers. Not included: a released CAD model (the loft and SCAD are generated geometry with ASSUMED general tolerances),
any measured data, flight-cleared software, the image matcher, an authority-accepted safety case, or any export classification.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
All rights reserved; not for distribution without the owner's written consent. Export-control status: see `Fischer26E - Ownership, Licence and Export Control.md`
(every classification is open). Generated by `make_26e_spec.py`; re-run the package to regenerate.
