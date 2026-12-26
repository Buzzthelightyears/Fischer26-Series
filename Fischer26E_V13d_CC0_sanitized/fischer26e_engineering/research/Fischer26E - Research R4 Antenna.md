# R4 - Antenna gain claim for the aircraft mesh relay (wing mast pods)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Claim tested: "directional 8 dBi antennas at both ends of a hop add 12 dB and quadruple the range".
Verdict: arithmetic is right only in a narrow case (8 dBi vs the 2 dBi omni baseline = +6 dB per end, +12 dB only if BOTH ends are 8 dBi and both are pointed, free-space, no other loss). It is not achievable in the pod geometry, and it never applies to the ground-user end. Calculations: Python (scripts in session scratchpad; all numbers below reproducible from the formulas stated).

Constants: c = 299,792,458 m/s; lambda(2.44 GHz) = 122.9 mm; lambda(1.395 GHz) = 214.9 mm.

## 1. Physical aperture limit of a 70 mm pod face (G = eta*4*pi*A/lambda^2)

| Band | Face | eta 0.5 | eta 0.7 |
|---|---|---|---|
| 2.44 GHz (D = 0.57 lambda) | 70 mm circle | +2.0 dBi | +3.5 dBi |
| 2.44 GHz | 70x70 mm square | +3.1 dBi | +4.6 dBi |
| 1.395 GHz (D = 0.33 lambda) | 70 mm circle | -2.8 dBi | -1.3 dBi |
| 1.395 GHz | 70x70 mm square | -1.8 dBi | -0.3 dBi |

Aperture needed for 8 dBi (inverse of the same formula): 2.44 GHz, eta 0.5-0.7: 108-152 cm2 = 117-139 mm circle or 104-123 mm square. 1.395 GHz: 331-464 cm2 = 205-243 mm circle or 182-215 mm square.

Caveat (honest): the formula is an aperture bound that stops being tight when the aperture is under about one wavelength; small patches on a ground plane show effective area larger than their physical area. Evidence: Taoglas SWLP.2450.12.4.B.02, 12x12x4 mm SMD patch, 5.11 dBi peak, 4 g (https://www.taoglas.com/datasheets/SWLP.2450.12.4.B.02.pdf - ground-plane size of the measurement not stated in the extract); Mobile Mark PM-1350 L-band patch 4 dBi in 86x91x13 mm, 0.27 kg (https://www.everythingrf.com/products/all-antennas/mobile-mark/741-308-pm-1350). Reading: a 70 mm face at 2.44 GHz can plausibly reach about 5 dBi (inference, not a datasheet value), and at 1.395 GHz about 3-4 dBi (inference from PM-1350, which is larger than 70 mm). 8 dBi is not achievable in a 70 mm pod at either band. Cross-check that real 8 dBi panels are ~130 mm: ProSoft/Wireless A2408NJ-DP 8.5 dBi, 60 deg H and V beamwidth, 131x131x21 mm (https://de.prosoft-technology.com/node_60/node_245/Accessories/2.4-GHz-Directional-Antennas/2.4-GHz-Panel-Patch-Antennas) - matches the 104-123 mm square the formula gives. Southwest Antennas patch 1.7-2.5 GHz, 9.8 dBi max, 61-73 deg H / 54-62 deg V, 172.7x105.4x31.8 mm, 170 g (https://www.unmannedsystemstechnology.com/company/southwest-antennas/horizontally-polarized-directional-patch-antenna/).

## 2. 0.30 m vertical collinear mast, elevation coverage, bank

Elements: half-wave = 61.4 mm (2.44 GHz), 107.5 mm (1.395 GHz). 0.30 m = 2.44 lambda at 2.44 GHz, 1.40 lambda at 1.395 GHz. Collinear arrays with phasing sections need about one wavelength per radiating element.

Ideal gain 10 log N + 2.15 dBi, vertical HPBW ~ 50.8 lambda/L (uniform line source):
- 2.44 GHz: N=2 (246 mm): 5.2 dBi ideal, HPBW ~25 deg. N=3 needs 369 mm - does not fit at lambda spacing; squeezed to 0.30 m it is 6.9 dBi ideal with poor efficiency. Realistic mast: 2 elements, ~4.5-5 dBi (my allowance of 0.2-0.7 dB loss, an assumption), HPBW ~20-25 deg.
- 1.395 GHz: N=1 fits (215 mm, 2.15 dBi, HPBW ~50 deg+); N=2 needs 430 mm. Realistic: 2-3.5 dBi. Datasheet check: Octane L-band gooseneck dipole 6.0 dBi at 1350 MHz and 6.2 dBi at 1390 MHz at 20.5 in (521 mm), 7.9 oz (https://www.octanewireless.com/wp-content/uploads/2019/05/L-band-Enhanced-Gain-Gooseneck-Antenna-Datasheet-1-2.pdf). So ~6 dBi at L-band takes ~0.52 m, not 0.30 m. Silvus L-band medium-gain dipoles are 3.5-4 dBi (accessory catalog below).
- Real-world check on length vs gain/beamwidth at 2.4 GHz: Krysp 8 dBi omni: 510 mm long, 15 deg vertical beamwidth, 146 g (https://kryspwireless.com/wp-content/uploads/2020/10/2.4G-8dBi-Omni-Antenna.pdf); BTW CD2409 8.5 dBi, 460 mm, 13 deg, 2.2 kg (https://btw.com.au/shop/base-antennas/collinear-antennas/2-4-ghz-collinear-antenna-460mm-high/); Laird FG24008 8 dBi, 24.5 in (622 mm), 30 deg vertical, 0.5 lb (https://everythingrf.com/products/all-antennas/laird-technologies/741-319-fg24008). So an 8 dBi omni needs ~0.46-0.62 m: it does not fit a 0.30 m mast. 0.30 m gives about 5 dBi.

Depression angle to a ground user (aircraft 3,200 m AGL, spherical earth R=6371 km; 4/3-earth values nearly identical):
| Ground range | Depression (sphere) | Flat-earth | Slant |
|---|---|---|---|
| 8 km | 21.8 deg | 21.8 | 8.6 km |
| 15 km | 12.1 | 12.0 | 15.3 |
| 30 km | 6.2 | 6.1 | 30.2 |
| 50 km | 3.9 | 3.7 | 50.1 |
| 70 km | 2.9 | 2.6 | 70.1 |
| 90 km | 2.4 | 2.0 | 90.1 |
Earth curvature changes the far end by only ~0.4 deg. Radio horizon (aircraft 3,200 m): 202 km geometric, 233 km at 4/3 earth; horizon dip 1.8 deg. Aircraft-to-aircraft at equal altitude: dip below local horizontal is 0.04-0.40 deg for 8-90 km (d/2R), i.e. effectively zero elevation.

So a beam must cover 0 to about -22 deg (ground users 2-22 deg, aircraft ~0 deg). A 25 deg HPBW collinear aimed ~-8 to -10 deg covers about -20 to +2 deg at the -3 dB points: marginally OK for level flight at the cost of the beam being "omni in azimuth, tilted"; a 15 deg HPBW (the 8 dBi class) covers about half of that span, losing the near ground users (>~15 deg depression) or the aircraft links.

Bank, 20 deg: a mast fixed to a banked wing tilts 20 deg off vertical. Geometry (computed, depression delta 2/10/22 deg, bank 20 deg): the angle between target direction and the mast broadside plane becomes, on the wing-down side (azimuth 90 deg from heading), 22/30/42 deg, and on the wing-up side (270 deg) -18/-10/+2 deg; fore/aft is unchanged by bank. Pattern effect with the simple 2-element model (1 lambda spacing, half-wave dipole element pattern; idealized): 0.8 dB at 20 deg off broadside for a single dipole, 7 dB at 20 deg for the 2-element array, a null near 30 deg, so the high-gain array loses 7 dB or more on the low-wing side in every banked orbit for near users unless the gimbal counter-rolls to keep the mast vertical. The steering pod can do this; that is an argument to prefer the gimbal, but it is a requirement (roll axis, ~20 deg authority) that the package must state. Turn parameters: R = v^2/(g tan 20 deg) = 112 m, yaw rate 10.2 deg/s, period 35 s.

Conclusion: realistic omni-in-azimuth gain on 0.30 m: ~4.5-5 dBi at 2.44 GHz, ~2-3.5 dBi at 1.395 GHz (vs 2 dBi baseline, i.e. +2.5-3 dB and ~+0-1.5 dB). Elevation coverage cost: HPBW falls from ~80+ deg (dipole) to ~25 deg, and the bank must be counter-rolled.

## 3. Commercially available lightweight antennas (datasheets fetched)
| Item | Band | Gain | Size | Mass | Source |
|---|---|---|---|---|---|
| Doodle Labs ANT-2450-3-O dipole | 2400-2482 MHz | 3 dBi | 137 mm x 25.4 mm | 22 g | https://www.mouser.com/datasheet/3/1578/1/ANT_2450_3_O.pdf |
| Doodle Labs ANT-1700-3-O | 694-960 & 1710-2750 MHz | 3 dBi | 200 mm x 17 mm | 34 g | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7139/Doodle_Labs_ANT_1700_3_O-3197157.pdf |
| Octane AU-800-6000 | 0.8-6 GHz | 4.3 dBi @1500 MHz | 5.1x0.9x4.5 in | 75 g | https://www.octanewireless.com/wp-content/uploads/2019/05/UHF-to-C-band-UAV-Antenna-Datasheet-2.pdf |
| Octane AU-1600-4400 | 1.6-4.4 GHz | 1.3 dBi @1.8 GHz | 2.6 in | 18 g | https://www.octanewireless.com/wp-content/uploads/2019/05/L-band-to-C-band-UAV-Antenna-Datasheet-2.pdf |
| Octane L-band gooseneck | 1150-1550 MHz | 6.0-6.2 dBi @1350-1440 | 20.5 in x 1.25 in | 7.9 oz | link in section 2 |
| Mobile Mark PM-1350 patch | 1.35-1.39 GHz | 4 dBi | 86x91x13 mm | 0.27 kg | link in section 1 |
| Taoglas SWLP.2450.12.4.B.02 SMD patch | 2.4-2.5 GHz | 5.11 dBi | 12x12x4 mm | 4 g | link in section 1 |
| Taoglas ALPDF254 active L-band patch (GNSS 1525-1559 MHz, not the 1.4 GHz band - sizing reference only) | 1525-1559 MHz | 2.94 dBi | 35x35x8.3 mm | 29.5 g | https://www.taoglas.com/datasheets/ALPDF254.07.0100C.pdf |
| Southwest Antennas directional patch | 1.7-2.5 GHz | 9.8 dBi, 61-73 x 54-62 deg | 173x105x32 mm | 170 g | link in section 1 |
| ProSoft A2408NJ-DP panel | 2.4 GHz | 8.5 dBi, 60 deg | 131x131x21 mm | not given | link in section 1 |
| Krysp 8 dBi omni | 2.4 GHz | 8 dBi, V 15 deg | 510 x 21 mm | 146 g | link in section 2 |
| Laird FG24008 omni | 2.4-2.5 GHz | 8 dBi, V 30 deg | 622 x 33 mm | 0.5 lb | link in section 2 |
| Pulse RO2408NMU omni up/down-tilt | 2.4-2.5 GHz | 8 dBi | size not given | 187 g | https://everythingrf.com/products/all-antennas/pulse-electronics/741-165-ro2408nmu |
| Silvus StreamCaster accessory catalog (no sizes or masses given) | omni dipoles 2 dBi (1350-2500 MHz), 3.5-4 dBi (1350-1390, 1350-1440, 2200-2500), 5-6 dBi (1350-1390, 2200-2500); blade 3 dBi (1350-1550, 2200-2500); cylindrical sector 12 dBi (2200-2500); MIMO sector 12-16 dBi (1350-1450 4x4, 2200-2500); patches 4-5 dBi SISO, 8-23 dBi 2x2 | | | | https://silvustechnologies.com/wp-content/uploads/2023/05/Silvus_StreamCaster-MANET-Radios_Accessory_Catalog.pdf |
| Silvus StreamCaster Lite 4200 radio (context) | L (1350-1440, in development per that datasheet), S 2200-2500 | | 97x70x11.3 mm OEM | 105 g OEM, 295 g std | https://silvustechnologies.com/wp-content/uploads/2021/04/StreamCaster-Lite-4200-SL4200-Datasheet-1.pdf |

Guidance from Doodle Labs: UAS normally carry 2-3 dBi dipole/monopole omnis because attitude changes constantly; directional/tracking antennas are for the ground side (https://doodlelabs.com/wp-content/uploads/2022/09/Antenna-Recommendations-for-UAS.pdf). Not retrieved: RFelements, Laird/Taoglas 1.4 GHz directional, Mobilicom antenna datasheets (searches gave no usable datasheet; do not cite them). Note that every 12 dBi Silvus sector or 8+ dBi panel is a 100+ mm-class device, bigger than a 70 mm pod face.

## 4. Gain versus range (free space; range ratio = 10^(total dB/20))
Baseline 2 dBi at both ends. "Delta" is the gain improvement over 2 dBi.

| Antenna gain at upgraded end (dBi) | Delta per end | Both ends: total dB / range x | One end only: dB / range x |
|---|---|---|---|
| 3 | +1 | +2 dB / 1.26 | +1 dB / 1.12 |
| 5 | +3 | +6 dB / 2.00 | +3 dB / 1.41 |
| 8 | +6 | +12 dB / 3.98 | +6 dB / 2.00 |
| (10 dBi, for reference) | +8 | +16 dB / 6.31 | +8 dB / 2.51 |

Total dB to range: 3 dB 1.41x, 6 dB 2.00x, 10 dB 3.16x, 12 dB 3.98x, 16 dB 6.31x. Reference link losses (free space): 2.44 GHz 118.2 dB at 8 km, 129.7 at 30 km, 139.3 at 90 km; 1.395 GHz 113.4, 124.9, 134.4 dB. Caveats: the law holds for free space with fixed link margin; low-grazing ground paths (2-4 deg at 50-90 km) with multipath/earth bulge do not follow it, and the real gain from extra dB is usually lower (textbook point, not web-sourced here). The claim is right on "12 dB = x4" only for 8 dBi vs 2 dBi at BOTH ends; if the ground end stays 2 dBi the gain is +6 dB = x2.0; with a realistic 5 dBi aircraft antenna it is +3 dB, x1.41.

## 5. Pointing demand for a directional antenna
- Aircraft-to-aircraft (equal altitude): elevation to neighbour is 0.04-0.40 deg, so elevation steering is unnecessary but roll counter-rotation (up to 20 deg) is needed. Own orbit: yaw rate 10.2 deg/s (20 m/s, 112 m radius). A body-fixed directional antenna loses the neighbour within about HPBW/(10.2 deg/s): ~5.9 s for a 60 deg beam (8-9 dBi patch), ~1-2 s for a ~12-20 deg beam. The gimbal azimuth axis must counter-rotate continuously at ~10.2 deg/s plus attitude/GPS-based feed-forward. Bearing swing from the orbit offset itself (+/-112 m) is small: 0.8 deg at 8 km, 0.2 deg at 30 km, 0.07 deg at 90 km, so once body motion is removed the pointing error budget is easy (a 60 deg beam); the difficulty is attitude latency and fuselage/wing blockage when pointing across the airframe (not quantified here).
- Aircraft-to-ground: 2-22 deg depression, which changes slowly; but the user end stays 2 dBi omni, so directional gain only benefits the aircraft side (+6 dB, x2.0 for 8 dBi, +3 dB x1.41 for 5 dBi).
- A mesh node with several neighbours and ground users would need one beam per neighbour; one steered beam serves one link at a time. Omni-in-azimuth collinear arrays avoid this at the price of the lower gain in section 2.

## Corrected, defensible statement for the package
"With antenna gain relative to the 2 dBi omni baseline, range scales as 10^(dB/20): +6 dB total doubles it and +12 dB quadruples it. The 70 mm pod face is too small for 8 dBi at 2.44 GHz (needs a ~105-140 mm aperture) and 1.395 GHz (~180-245 mm); a 0.30 m collinear mast gives about 5 dBi at 2.44 GHz (HPBW ~25 deg) and 2-3.5 dBi at 1.395 GHz, and needs roll counter-steering in a 20 deg bank. Upgrading only the aircraft end gives +3 dB (x1.4) at 2.44 GHz; a 4x range gain would need 8 dBi directional antennas at both ends, tracked, which applies only to aircraft-to-aircraft hops, not to ground users who remain omni."

## Recommended sensitivity line
"Antenna gain, aircraft end: 2 dBi (today) / 5 dBi (0.30 m collinear, 2.44 GHz, +3 dB) / 8 dBi (tracked 105-140 mm panel, aircraft-to-aircraft only, +6 dB each end). Ground user end held at 2 dBi. Range factor = 10^((Gaircraft + Gother_end - 4)/20): 1.0 / aircraft-ground 1.41 and aircraft-aircraft 2.00 / aircraft-ground 2.00 and aircraft-aircraft 3.98 (both-ends only). L-band (B+): use 2-3.5 dBi (0 to +1.5 dB, x1.0-1.19), with 5-6 dBi needing a ~0.5 m mast." (L-band multiplier 10^(1.5/20)=1.19 for one end; compute both ends 10^(3/20)=1.41.)
