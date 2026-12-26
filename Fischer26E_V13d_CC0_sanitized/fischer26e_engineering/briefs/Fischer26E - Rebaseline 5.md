# REVISION 5: the handover of 2026-10-07 (comms architecture, radio tiers, security)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Read `briefs/Fischer26E - Rebaseline 4.md` for the frozen rev 4 aircraft. **The aircraft was not re-converged in
revision 5**: `pd` and `mass` still hold rev 4's fixed point (63.39 kg, 12S19P, 155.3 W on station). What
changed is the comms architecture around it, and the tiers are evaluated as overlays on that aircraft.
`relay` §3.8 prints the overlay. Re-converge when the operator picks a tier (R-RELAY-2) and the overlay says
the pack no longer closes.

## What rev 4 got wrong, and what rev 5 did

| Handover item | Rev 5 |
|---|---|
| 2.1 Jetson | Orin NX replaced by the family core's Orin Nano Super in `sys`, `pd`, `loft`, `mfg`. The swap is power-neutral at the 15 W reference mode and mass-neutral (same module footprint, 0.25 kg incl. carrier ASSUMED). The NX's 10 W mode does not exist on the Nano: relay-only and the descent now run at 15 W (ORB-SLAM3 and the mesh manager stay up), which adds about 5 W in those phases. Kept on the relay-only build. Avionics BOM re-priced: Jetson EUR 400-600 (whitepaper) + EUR 900-1,700 rest (ASSUMED). |
| 2.2 Relay radio | `sys.RADIO_TIERS`: A (pMDDL2450 class), B and B8 (SC4400E / SC4480 class at 1 W and 8 W), B+ (SL5200 class). `relay`'s `link_to`, `would_break_link_to`, `relay_radius`, `reach_over_terrain`, `hop_range` and `mesh_row` take a tier. Specs cited from vendor datasheets; points not printed there are marked DERIVED or ASSUMED. |
| 2.3 Starlink-free Tier A | Tier A drops the Starlink in the overlay. The n-1 rule already keeps a lost node's neighbours in air-to-air reach in every row, so the chain stays connected end to end. The Starlink uplink limit is replaced by the radio's throughput shared across the chain: **under 0.2 Mbit/s per node against the 11.2 Mbit/s mapping product**, so Tier A is mesh and relay, not mapping. |
| 2.4 Cost | The EUR 4,000-12,000 mast RF line is split into pods (EUR 1,300-3,500 each, ASSUMED) and the tiered radio. `mfg` §11a prices options A to D per tier and the attrition per station-day. |
| 2.5 Website | Not done: the website is not in this tree. Alignment items below. |
| 3 Security | `Fischer26E - Radio Security.md`. |

## Results (all printed by `relay` §3.6-3.8 and `mfg` §11a)

* **The rev 4 placeholder radio was optimistic.** Flat-ground radius at the base rate: 51.9 km (placeholder)
  against 16.1 (A), 30.8 (B), 87.3 (B8), 68.2 km (B+). Rev 4's 26 / 8.8 / 4.4 km spacing and 20 / 52 / 96 aircraft per 100 km
  were placeholder figures. At the base rate a 100 km front held 24 h takes **56 (A), 32 (B), 16 (B8), 16 (B+)** aircraft.
* **Overlay on the frozen aircraft** (margin against 1.5 h on prop's chain, rev 4 +0.100 h):

  | Tier | Hotel (W) | d mass (kg) | Margin (h) | With SITL descent (h) |
  |---|---:|---:|---:|---:|
  | A | 111.4 | -1.095 | +0.254 | +0.169 |
  | B (1 W) | 162.6 | +0.258 | +0.071 | -0.014 |
  | B (8 W) | 183.2 | +0.258 | +0.036 | -0.049 |
  | B+ | 150.6 | +0.052 | +0.105 | +0.020 |

  The SITL descent penalty (112 Wh, 5.1 min) is applied from REBASELINE-4's finding and is not yet in `pd`.
  On that basis B and B8 miss the 1.5 h by 0.8 and 3.0 min, 0.3 and 1.0 kg of aircraft at 19.6 kg per station hour.
  The overlay carries layer 1's endurance change onto prop's chain; the two chains differ by 0.03 h.
* **Cost** (first unit, EUR, aircraft not re-sized, baseline tier B): A as designed 59.8-140.8k; Ukrainian labour 49.7-126.2k;
  COTS gimbal 29.5-62.2k; relay-only 23.3-54.2k (an upper bound). The radio tier moves a unit by under 4k at the top of the
  band: the parts set the price, as in rev 4. The baseline T1 moved from 58.7-142.7k to 59.8-140.8k with the re-split RF line
  and the Jetson.

## Findings to act on

1. **Tier A without Starlink cannot backhaul mapping.** Decide whether the line is a mesh fleet (A, cheap, 56 aircraft per
   100 km, telemetry only) with a few Starlink-fitted mapping nodes, or a Silvus fleet. R-RELAY-2 and R-RELAY-7.
2. **The SC4400 at 1 W (B) sits below the placeholder on range** and needs twice the aircraft of 8 W for the same front.
   Power buys spacing directly; so would pod antennas with gain (+12 dB for 8 dBi at both ends quadruples the range).
3. **The separate 915 MHz C2 radio (3.3 W on station) duplicates the MANET radio's MAVLink2 path.** Not removed: a C2 path
   that survives a mesh failure is a decision for the operator.
4. **The SL5200 datasheet says 2 W, not 12 W.** The handover's B+ description does not match it. Confirm the part.
5. **Microhard is Canadian.** Tier A's figures are the class reference from its brochure, not the units that will be fitted.

## Still open, not worked in revision 5

* Re-size a relay-only airframe (no 3.97 kg turret, no 25 W cryocooler): `pd.size_design` takes `HOTEL_W` and the
  payload as globals, so it needs a parametrised sizing call. Option D's cost is therefore an upper bound.
* Handover section 7: `pd.DESCENT_RATE` from the polar, A-56, the freeze residue (A-15, A-18, A-51, A-53), A-39, A-41, A-46, the autopilot items.
* Website alignment (F.7E page: 3,700 m AGL vs 3,200 AGL = 3,700 m MSL, the 132 W hotel, the mapper-above-relay role text).
* 26E-LE must re-pin its module hashes against rev 5 (`sys`, `pd`, `loft`, `mfg`, `relay` changed).
* Decisions owed: R-RELAY-1, R-RELAY-2 (radio tier per airframe), R-RELAY-5, R-RELAY-7, R-RELAY-8, loss rate per sortie.

Not worked, by decision: the 26-M weapons-release items and the identification signal feed capacity to 26E-LE.
