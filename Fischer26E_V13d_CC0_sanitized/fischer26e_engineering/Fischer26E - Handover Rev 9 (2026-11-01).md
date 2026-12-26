# HANDOVER: Fischer 26E engineering package, after revision 9 (2026-11-01, same day as revision 8)

Baseline: this tree; read the rev 8 handover first. The aircraft is unchanged. Revision 9 answers "continue improving the
anti-jamming capabilities" with one module, `fischer26e_aj.py`, and its page; everything open in the rev 8 handover stays open.

## Done
* **`fischer26e_aj.py`:** the jammer in every link budget. J/S tolerance of the baseline mesh at the base rate is -0.5 dB
  (sys's derived lowest-MCS sensitivity sits at the noise floor, so SNR_req is 0 dB: the jammer only has to match the wanted
  signal); a 100 W ground jammer breaks the ground hop from anywhere in the station's 239 km line of sight and the air-to-air hop
  at the design spacing from 125 km; the C2 link (J/S -12 dB) is taken by any jammer in view. Mitigations in dB: sectored pod
  antenna +4, top-of-wing air-to-air antenna shielded by the airframe +10 (ASSUMED), waveform processing gain +10 (ASSUMED),
  ground user's directional +10, 8 W vs 1 W +9 (already in), barrage dilution +19 (the jammer's problem). Stacked: 52 km (ground hop)
  and 7.9 km (air-to-air) for the 100 W jammer. GNSS: L5 +11.5 dB against L1-only jammers; top-mounted CRPA with the shield 1.3 km.
  Tactical IMU buys 8% of the DR rate: left out. Jammer fix by power ratio between two nodes +/-4 km (R-AJ-5). Burst beats a 0.5 s
  reactive jammer; nothing beats a barrage jammer but decibels and the neighbour's hop. Recommended fit 0.54 kg, 16 W, about EUR
  4,300, -3.7 min of station (+2.0 min left over the requirement). R-AJ-1 to -7.
* Claims 217 (4 new), tests 84 (5 new), pages 26, register re-run.

## What does not close
1. PROCESSING_GAIN_DB (10) and AIRFRAME_SHIELD_DB (10) are guesses that carry most of the stacked gain: R-AJ-1 (bench) and R-AJ-3
   (range) before any of section 2's stand-offs is quoted.
2. The jammer the mesh must survive is not stated (R-AJ-2); the fit is sized to a 100 W class by default.
3. sys's derived lowest-MCS sensitivity equals the noise floor, which is why SNR_req reads 0 dB; a measured sensitivity table
   (R-RELAY-9) replaces it and moves every J/S figure here.
4. Which bands the theatre's jammers cover (L5, L-band) is the operator's EW picture (R-AJ-4).
5. Nothing flown; R-AJ-6 is the jammer flight.

## Facts to carry
* `aj` imports `nav`, `relay`, `sys`, `fcs`, `ops`; build order after them. Runtime about 85 s.
* The stand-off columns print "in view" when the computed stand-off exceeds the station's line of sight to a 2 m jammer
  (239 km): any jammer the station can see breaks that link.

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
