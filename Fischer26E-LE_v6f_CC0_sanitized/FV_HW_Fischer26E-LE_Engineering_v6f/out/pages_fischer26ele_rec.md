<a id="fischer26ele-rec"></a>
<!-- page: /chapters/fischer26ele-recovery.html | slug: fischer26ele-recovery -->

```yaml
id: "F.LE-REC"
title: Fischer 26E-LE — Recovery (canopy, airbag, ground line, footprint)
cluster: FISCHER26
source: /chapters/fischer26ele-recovery.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-REC"]
related: ["F.7LE", "F.BLE"]
influences: ["F.LE-PD"]
status: reference
trl: 2
```

## Fischer 26E-LE — Recovery (canopy, airbag, ground line, footprint)

*Source page:* `/chapters/fischer26ele-recovery.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-REC

*Summary:* The 26E's cross-canopy recovery re-sized at the 26E-LE's mass, V_D and station: converged canopy and reefing schedule, deployment floor, airbag with no proud ball, the belly as the lowest point on a rolled touchdown with the pylon-fuse release rate and the gimbal stow rule, the dorsal bay, pitch over the stroke, and drift against the stand-off. Every function is the 26E's (`fischer26e_rec.py`), called at the 26E-LE's numbers. Computed by `fischer26ele_rec.py`; this page is generated from it.

> **KEY TAKEAWAY:** The recovery system converges at **6.915 kg** against layer 1's row of 7.032 kg (-0.117 kg) and the 26E's 7.059 kg: canopy S_o **60.60 m²** (60.92 on the 26E, 60.71 from layer 2's linear figure), 4 stages with 6 cutters, stage 1 held to the wing's 4.543 g. The deployment floor is **413 m AGL** from a V_D upset, **587 m / 10.2 s** under the 1,000 m station. The bag, with no proud ball, is 0.773 kg at 430 mm and stroke 336 mm. The belly is the lowest point: the mast pod touches at **5.4 deg** of roll at the bottom of the stroke (3.5 deg with the bag empty), a pylon-fuse release rate of **0.273 per landing** inside the wind limit, and the gimbals must stow aft within **1.30 s**. The footprint stays inside the stand-off up to **8.6 m/s** of surface wind. The bag sits ahead of the CG and pitches the aircraft nose-up over the stroke, which is an upstream finding. TRL 2: nothing here has been tested.

### 1. Canopy and reefing

| Stage | Drag area, m² | Ratio to full | Speed at start, m/s | Peak riser force, kN | Peak g | State |
|---|---:|---:|---:|---:|---:|---|
| 1 | 2.49 | 0.055 | 39.8 | 2.25 | 3.75 | reefed |
| 2 | 9.92 | 0.218 | 20.2 | 1.13 | 1.88 | reefed |
| 3 | 39.23 | 0.863 | 10.2 | 0.66 | 1.10 | reefed |
| 4 | 45.45 | 1.000 | 5.1 | 0.62 | 1.02 | full open |

Delays between stages: 3.0, 2.5, 6.5 s. Recovery mass build-up:

| Item | kg |
|---|---:|
| canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes | 2.712 |
| suspension lines, 24 x MIL-C-5040 Type II nylon cord | 1.708 |
| riser 1.0 m, MIL-W-4088 Type IV nylon webbing (1 in) | 0.022 |
| bridle legs 1.09 + 1.57 m, MIL-W-4088 Type IV nylon webbing (1 in) | 0.059 |
| swivel | 0.060 |
| bridle attachment fittings (2) | 0.080 |
| reefing: 48 rings, 3 reefing lines, 6 cutters | 0.439 |
| pilot chute D_o 1.87 m + spring | 0.345 |
| deployment bag | 0.406 |
| bay hatch, latch, release | 0.120 |
| canopy release at touchdown + contact switch | 0.060 |
| sequencer, cutter firing circuit | 0.050 |
| airbag 0.45 x 0.60 x 0.43 m, blower, doors, straps | 0.773 |
| nose crush block under the closure panel | 0.080 |

### 2. Airbag at the corners

| Corner | Stroke, mm | Peak g | End of stroke, mm | Peak pressure, kPa |
|---|---:|---:|---:|---:|
| design (adopted) | 336 | 5.15 | 94 | 11.5 |
| cold corner -40 C | 334 | 5.18 | 96 | 11.5 |
| hot corner +50 C | 337 | 5.13 | 93 | 11.4 |
| 1,500 m field, sink 4.99 m/s | 340 | 5.12 | 90 | 11.4 |
| 1,500 m ISA+35, sink 5.30 m/s | 380 | 5.12 | 50 | 11.4 |

### 3. Ground line: strike roll and stow

| Bag state | Belly height, mm | Pod strike roll, deg | Tip strike roll, deg |
|---|---:|---:|---:|
| bottom of the stroke, worst corner | 50 | 5.39 | 6.70 |
| bag at rest, cooled, worst corner | 23 | 4.37 | 6.24 |
| bag emptied (loft's belly-on-ground) | 0 | 3.49 | 5.85 |

Stow rule: the upset detection (not the deployment command) in an upset; t_stow before the command in a planned recovery. Interlock: deployment-stow line to the gimbals (pay.INTERLOCKS); the same line drops the PA supply (EMCON-0 hard line).

### 4. Dome clearance for the pilot chute

| Launch point | x, m | w at V_D, m/s | w at V_C, m/s |
|---|---:|---:|---:|
| layer 1's launch point (mid X_REC..X_DOME) | 2.540 | 20.6 | 14.3 |
| centre of the full-section bay behind the root TE | 2.312 | 8.2 | 5.7 |
| root trailing edge (forward limit of the bay) | 2.161 | 5.9 | 4.1 |

### 5. Drift and footprint from the station

| Surface wind, m/s | Footprint R, km | Drift, km | Descent, min | Touchdown sink, m/s |
|---|---:|---:|---:|---:|
| 0.0 | 0.02 | 0.00 | 3.42 | 4.76 |
| 2.0 | 0.71 | 0.69 | 3.42 | 4.76 |
| 4.0 | 1.41 | 1.38 | 3.42 | 4.76 |
| 6.0 | 2.10 | 2.07 | 3.42 | 4.76 |
| 8.0 | 2.79 | 2.76 | 3.42 | 4.76 |
| 10.0 | 3.48 | 3.46 | 3.42 | 4.76 |

### 6. Mass, CG and convergence

| Fit | kg | CG, % MAC |
|---|---:|---:|
| full EW set: core, 2 mast gimbals, DOM | 61.30 | 25.46% |
| masts removed (workshop swap), DOM on | 60.10 | 25.17% |
| DOM removed, masts on | 61.00 | 24.59% |
| masts and DOM removed (transit fit) | 59.80 | 24.28% |
| bare frame: core, masts and DOM all removed | 58.95 | 26.94% |

| Quantity | This file | Snapshot | Relative | Verdict |
|---|---:|---:|---:|---|
| recovery system mass vs pd's row | 6.9148 | 7.0317 | -1.66% | converged |
| recovery fraction of the suspended mass | 0.1128 | 0.1145 | -1.47% | converged |
| suspended mass | 61.2952 | 61.4120 | -0.19% | converged |
| canopy S_o | 60.5986 | 60.7141 | -0.19% | converged |

### 7. Delta against the 26E

| Quantity | 26E (live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| suspended mass, kg | 61.619 | 61.295 | -0.324 | pd.MTOW + recovery delta |
| recovery system mass, kg | 7.059 | 6.915 | -0.145 | no ball: shorter bag; smaller canopy |
| recovery fraction of suspended mass | 0.115 | 0.113 | -0.002 | converged |
| canopy S_o, m^2 | 60.919 | 60.599 | -0.320 | mass |
| canopy D_o, m | 8.807 | 8.784 | -0.023 | mass |
| V_D, m/s EAS | 24.055 | 24.023 | -0.031 | derived cruise |
| riser peak limit force, kN | 2.745 | 2.731 | -0.014 | limit factor x weight |
| stage-1 drag-area ratio | 0.055 | 0.055 | -0.001 | bound at line stretch |
| stages | 4.000 | 4.000 | +0.000 | reefing schedule |
| cutters | 6.000 | 6.000 | +0.000 | 2 per event |
| worst stage, integrated g | 3.735 | 3.747 | +0.012 | designed to the limit |
| line-stretch speed, upset, m/s | 39.546 | 39.794 | +0.248 | V_D, drag area |
| height lost, upset to full open, m | 304.781 | 306.246 | +1.465 | schedule |
| H_MIN_UPSET, m AGL | 410.976 | 412.807 | +1.831 | 25% + 30 m on the loss |
| H_MIN_CRUISE, m AGL | 280.468 | 281.339 | +0.871 | 25% + 30 m on the loss |
| station height, m AGL | 3,200.000 | 1,000.000 | -2,200.000 | D3: stand-off tier |
| height above upset floor, m | 2,789.024 | 587.193 | -2,201.831 | station - floor |
| dive time before the floor, s | 35.202 | 10.210 | -24.992 | free dive from V_D |
| airbag h0, mm | 623.633 | 430.005 | -193.628 | no proud ball |
| airbag stroke, mm | 343.948 | 335.985 | -7.963 | 6 g on the pack |
| airbag mass, kg | 0.895 | 0.773 | -0.122 | shorter bag |
| worst-corner peak g | 5.177 | 5.183 | +0.006 | g target |
| sink at station, m/s | 5.586 | 4.994 | -0.592 | density at the station |
| descent time from station, min | 10.371 | 3.421 | -6.950 | station height |
| footprint R at 10 m/s, km | 11.674 | 3.479 | -8.195 | lower station |
| pack landing load, ultimate, kN | 1.164 | 1.435 | +0.270 | same pack, worst corner |
| CG shift from the recovery rows, mm | -24.132 | 1.226 | +25.358 | layer 1's split stations here |

### 8. Requirements issued (R-rec-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-rec-LE-1** | Drop test of the cross canopy's reefed drag-area law at the 26E-LE's mass: 61.3 kg released at 24.0 m/s EAS, 3 reefed stages; ACCEPTANCE stage-1 riser peak <= 2.73 kN and each reefed stage's drag area within +/-15% of 2.5, 9.9, 39.2 m^2. Closes R-SD-REEF on test. |
| **R-rec-LE-2** | `mass` carries the recovery row at 6.915 kg (-0.117 kg on pd.MASS_ITEMS 'recovery system (canopy, bag, airbag)'), as three rows at layer 1's split stations (MASS_ROWS); MTOW 61.295 kg, +1.52 kg to the launcher ceiling. |
| **R-rec-LE-3** | Airbag drop test, no ball: 61.3 kg at 5.0 m/s on the 0.45 x 0.60 x 430 mm bag; ACCEPTANCE peak <= 6 g at the pack, belly >= 50 mm off the ground at the bottom of the stroke (50 mm predicted worst corner), flap reseals, no bottoming, at -40 and +50 C and at the 1,500 m field on a standard and an ISA+35 day. Closes R-SD-LE-10 (stroke >= 327 mm: 336 mm here). |
| **R-rec-LE-4** | STOW_RULE: gimbals to azimuth aft, elevation 0 deg, travel <= 1.30 s, started at upset detection (completes +0.20 s before pilot-chute launch) or 1.30 s before a planned deployment command; the deployment-stow line is `pay`'s interlock and drops the PA supply. Closes R-SD-LE-11; ground test: stow time from every pose <= 1.30 s. |
| **R-rec-LE-5** | Pylon fuse: the strike roll is 5.4 deg at the bottom of the stroke (3.5 deg bag empty); release rate <= 0.273 per landing inside the 5.0 m/s wind limit; the fuse HOLDS to 45.4 N upward (1.0 x the iced flight ultimate, env.P_PYLON_V_ULT_ICED; layer 2's floor sd.FUSE_LO 40.1 N is raised +5.3 N) and RELEASES by 80.2 N (sd.FUSE_HI): band 45.4..80.2 N, consistent (R-SD-LE-3, R-ENV-LE-8); stock 28 spare pylon pins per 100 landings. |
| **R-rec-LE-6** | Dome clearance (R-SD-LE-4b): the pilot chute launch point shall give w <= 8 m/s at V_D over the 80 mm dome + 50 mm: needs 20.6 m/s from layer 1's launch point, 8.2 m/s from the bay's centre, 5.9 m/s from the root trailing edge; the aft bridle leg shall leave the fitting above 27 deg or stand off 130 mm. Drop test R-rec-LE-1 films it. |
| **R-rec-LE-7** | Deployment floor: the autopilot commands deployment within 1.0 s of an unrecovered departure and never below 413 m AGL; from the 1,000 m station that is 587 m, 10.2 s of dive; nominal level deployment 290 m AGL at V_C. `fcs` arms on H_MIN_UPSET; `ops` draws its hazard areas from it. |
| **R-rec-LE-8** | The dorsal bay (A-31 CLOSED BY LAYOUT): 18.2 L hand-packed / 11.7 L pressure-packed vs 5.8 L drawn; `loft` gives the bay the full section for >= 303 mm behind the root TE and the canopy is pressure-packed to 500 kg/m^3. |
| **R-rec-LE-9** | Pack retention vertical case = the landing: 5.18 g x 1.5 on 18.82 kg = 1.43 kN, forward tray 326 N (both inside sd.P_MAIN_PACK_LAND_ULT / sd.P_FWD_TRAY_LAND_ULT at 6 g); a no-bag landing is 85 g: the blower and ram scoop redundancy (R-REC-7) stands. |
| **R-rec-LE-10** | Recovery from the station: the footprint stays inside the 3 km stand-off up to a surface wind of 8.6 m/s toward the FLOT; `ops` forbids recovery from the station above it and holds landing fields inside the bag's envelope (2,600 m ISA, 1,502 m ISA+35); landing wind limit 5.0 m/s at 10 m (R-REC-8). |
| **R-rec-LE-11** | Landing attitude: the bag is 0.63 m ahead of the CG (1.475 m vs 0.845 m); pitch rotation over the stroke 9.0-17.2 deg nose-up. ACCEPTANCE: hang attitude -9.0..-3.4 deg nose-up (the parent's 8 deg is outside), boom bottom and nose >= 50 mm off the ground at the bottom of the stroke; or `loft` moves the bag centre under the CG (arm zero: window +0.0..+5.7 deg). Drop test R-rec-LE-3 instruments pitch. |
| **R-rec-LE-12** | Closure panel and nose block (R-SD-LE-7): the 80 g crush block is carried; the panel/tray landing reaction is the forward tray at the bag's peak, 326 N ultimate; deleting the block (-0.080 kg) is a `loft`/`lam` decision once the nose pitch contact is measured in the drop test. |

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3: RECOVERY (CANOPY, REEFING, AIRBAG, GROUND LINE, FOOTPRINT)
================================================================================================

1. THE CANOPY — sized at the mass it lowers, converged, at the 26E-LE's state
  aircraft less layer 1's recovery row      54.380 kg (pd.MTOW 61.412 - row 7.032)
  + this file's recovery system 6.915 kg -> suspended 61.295 kg (8 mass iterations, 3 passes)
  26E (live)                                 7.059 kg -> suspended 61.619 kg
  Sink 5.0 m/s at the 1,500 m field (rho 1.058), C_D0 0.75: S_o 60.60 m^2 (26E 60.92, layer 2's
  linear figure sd.S_CANOPY 60.71: the converged system is -0.19% on it), D_o 8.78 m, arms L
  10.90 x W 3.27 m (W/L 0.30), projected D_p 6.15 m.
  Lines: 12 per arm width -> 24 continuous, 48 ends, each 28.47 m (l_e 8.78 m). Airframe drag
  under canopy 0.103 m^2 (the 26E-LE polar at its cruise point; the 26E's 0.119) = 0.2% of the
  canopy's.
  steady sink: 4.99 m/s at 1,500 m, 4.76 at 500 m, 4.64 at sea level, 4.99 at the station (1,500
      m MSL)
  cloth at the 2.73 kN peak: membrane 141 N/m x DF 2.56 = 362 vs 7355 N/m -> MS +19.3
  layer 2's full-open shock at V_D 17.71 kN = 29.4 g against the 4.54 g wing -> REEF
      (R-SD-REEF): full-open only below 9.44 m/s EAS (0.74 V_S1)

================================================================================================
2. OPENING SHOCK AND THE REEFING SCHEDULE at the new V_D, V_C and 1.1 V_S1
================================================================================================
  suspended weight 601 N; wing limit 4.54 g -> the riser may not exceed 2.73 kN limit (4.10 kN
      ultimate)
  infinite-mass bound F = q (C_D S) C_x, C_x 1.1:
    full open at V_D 24.02 m/s EAS: 17.67 kN = 29.4 g -> the bound permits 15.5% of the drag
        area (7.02 m^2)
    full open at V_Cmax 21.62 m/s EAS: 14.31 kN = 23.8 g -> the bound permits 19.1% of the drag
        area (8.67 m^2)
    full open at V_C 16.63 m/s EAS: 8.47 kN = 14.1 g -> the bound permits 32.2% of the drag area
        (14.65 m^2)
    full open at 1.1 V_S1 14.07 m/s EAS: 6.06 kN = 10.1 g -> the bound permits 45.0% of the drag
        area (20.47 m^2)

  THE SIZING CASE: command at V_D in a 60 deg dive (the parent's ASSUMED upset), 1.0 s detection
  + 0.5 s sequence + bag strip of 11.28 m at x1.5: line stretch at t 1.97 s, 39.79 m/s (1.66
  V_D), path 74 deg down, 58 m lost. The diving aircraft is faster than V_D at line stretch: the
  sequence, not V_D, sets stage 1 (26E: 39.55 m/s).

  stage C_D S m^2 ratio D_r/D_o reef line m v_open v_max t_f s bound g integ. g v_term cutter s
       1 2.49 5.5% 0.144 3.98 39.79 40.38 0.25 4.54 3.75 19.47 3.0
       2 9.92 21.8% 0.363 10.00 20.21 20.21 1.26 4.54 1.88 9.90 2.5
       3 39.23 86.3% 0.907 25.02 10.16 10.16 6.27 4.54 1.10 4.99 6.5
       4 45.45 100.0% 1.000 27.60 5.06 5.06 17.36 1.30 1.02 4.64 full
  4 stages, 3 disreef events, 6 cutters (2 redundant per event); delays rounded up to 0.5 s
  worst stage on the bound 4.54 g (designed to 4.54); finite-mass integration 3.75 g = 82% of
      the limit
  total height lost from the upset 306 m in 31.3 s (26E 305 m in 31.4 s)

  THE SAME CUTTER DELAYS FLOWN AT THE OTHER DEPLOYMENTS (level, autopilot alive to line stretch)
  case                     v_ls       stage peaks, integrated g  h lost m    t s
  V_D upset (sizing)      39.79       3.75   1.88   1.10   1.02       306   31.3
  V_C level               16.21       0.79   1.69   1.10   1.02       201   30.9
  1.1 V_S1 level          13.73       0.79   1.69   1.10   1.02       202   31.1

  SENSITIVITY OF THE SIZING CASE (stage areas re-solved each time)
  variation                                    stages cutters A1 ratio worst g h lost m
  baseline                                          4       6     5.5%    3.75      306
  dive 30 deg                                       3       4     6.6%    3.61      200
  dive 90 deg (vertical)                            4       6     5.2%    3.79      314
  inflation exponent 1 (linear)                     4       6     5.6%    3.53      299
  inflation exponent 3                              4       6     5.4%    3.85      312

  R-rec-LE-1 (the 26E's R-REC-1, restated): the reefed drag-area law of a cross canopy has no
  published source. Drop test of this canopy: 3 reefed stages at the line lengths above, a 61.3
  kg test mass released at 24.0 m/s EAS; ACCEPTANCE: measured stage-1 riser peak <= 2.73 kN and
  each reefed stage's steady drag area within +/-15% of 2.5, 9.9, 39.2 m^2, else the line
  lengths are re-cut from the measured law and the test repeats.
  The integration holds the 26E's convention: sea-level density and EAS throughout. At this
  station the density ratio is 0.864 (the 26E's station: 0.690), so the convention is -25% less
  wrong here than on the 26E.

================================================================================================
3. RISER, BRIDLE, LINES, PILOT CHUTE, THE BAY, THE DOME — at the 26E-LE's CG
================================================================================================
  textile design factor 2.56 (the parent's build-up); peak 2.73 kN limit x DF -> 6.99 kN
      required rating
  riser    MIL-W-4088 Type IV nylon webbing (1 in): 8.0 kN -> MS +0.15
  lines    48 ends at 20.5 deg: 155 N each with DF -> MIL-C-5040 Type II nylon cord, MS +10.45
  bridle legs share 0.87 / 0.18 of the weight at the 8 deg hang; 6.06 kN -> MIL-W-4088 Type IV
      nylon webbing (1 in), MS +0.32
  fittings 4 x M6 A4-70 per leg at 3.07 kN ultimate: bolt MS +22.56; bearing MS +4.91
  26E-LE CG x 1.473 z +0.038 (pd.X_CG, pd.Z_CG): bridle + riser 2.57 m confluence-to-lines
      (BRIDLE_RISER_LEN 2.5 m in the line-stretch time: consistent)
  PILOT CHUTE: 4 x the 5.08 kg canopy assembly at 14.07 m/s (1.1 V_S1) = 199 N -> S_o 2.738 m^2,
      D_o 1.87 m; 285 g

  CLEARANCES FROM THE BAY (the pilot chute rises w = dz V / dx before the airstream carries it
      past)
  obstacle / launch point                                dx m   dz m   w V_D   w V_C  vs spring
  pusher disc, turning (layer-1 launch point) 0.249 0.374 36.0 24.9 8 m/s: IMPOSSIBLE
  h-tail (layer-1 launch point)                         0.989  0.235     5.7     4.0  8 m/s: MET
  DOM, from layer 1's launch point (mid X_REC..X_DOME 0.151 0.130 20.6 14.3 8 m/s: FAILED
  DOM, from centre of the full-section bay behind the 0.379 0.130 8.2 5.7 8 m/s: FAILED
  DOM, from root trailing edge (forward limit of the    0.531  0.130     5.9     4.1  8 m/s: MET
  The prop must be stopped and folded before the pilot chute launches (the 26E's R-REC-4 stands:
  36 m/s would be needed otherwise). The DOM is the new line: it sits 80 mm proud of the crown
  0.151 m behind layer 1's launch point, and the aft bridle fitting is 0.253 m ahead of it: a
  line leaving the fitting must climb 27 deg to clear it by 50 mm. Layer 2's R-SD-LE-4(b) asks
  `rec` to prove this clearance; from layer 1's launch point it is NOT met by the 8 m/s spring
  at V_D (20.6 m/s needed), from the bay's own centre behind the root trailing edge NOT met (8.2
  m/s needed).

  BAY (A-31), 26E-LE: packed system 5.832 kg = 18.2 L hand-packed at 320 kg/m^3, 11.7 L
      pressure-packed at 500; layer 1 draws 5.8 L; the pod behind the root TE holds 23.0 L at
      full section
    full-section length needed 474 mm hand-packed / 303 mm pressure-packed of 599 mm; 296 mm
        left against the 240 mm ESC zone -> A-31 CLOSED BY LAYOUT (R-rec-LE-8)
    the chute at the bay's centre (x 2.312 vs pd26e.X_REC 2.389) moves the CG -7.6 mm (-1.10%
        MAC); layer 1's station is carried below

================================================================================================
4. THE AIRBAG WITH NO PROUD BALL, AT THE PACK'S ALLOWABLE
================================================================================================
  61.30 kg (the converged suspended mass) at 5.0 m/s = 766 J onto 6 g (sd.PACK_G_LAND, the
  cells: the governing limit now that the dewar is gone). The bag holds the belly 50 + 0 mm off
  the ground at the bottom of the stroke (no proud ball: sd.Z_BELLY - sd.Z_LOWEST_LE = 0 mm).
  bag 0.45 x 0.60 m = 0.270 m^2 packed on the belly at x 0.845 (pd26e.X_REC_BAG, loft); design
      pressure 13.4 kPa gauge
                                      26E (live)      26E-LE
  bag initial height h0, mm               623.63      430.00
  relief-flap vent diameter, mm           319.15      319.15
  stroke, mm                              343.95      335.99
  peak g, standard day                      5.14        5.15
  stroke efficiency                         0.72        0.74
  peak gauge pressure, kPa                 11.51       11.46
  bag + blower/doors/straps, kg             0.89        0.77
  Layer 2's energy-method stroke (R-SD-LE-10): 327 mm at eta 0.65; the integrated bag strokes
  336 mm at eta 0.74 on a 430 mm bag: layer 2's stroke is met. Layer 2's sd.H_CONTACT_LE 327 mm
  is the stroke alone; the belly is 430 mm above the ground at first contact (the whole inflated
  bag).
  bag wall at 11.46 kPa: hoop 2578 N/m x DF 2.56 vs 26.3 kN/m -> MS +3.0; inflator: 143 g of air
      in 116 L by the 120 g blower (cartridges 760 g, out of envelope when cold)
  the adopted bag at every acceptance condition (R-rec-LE-3):
    cold corner -40 C                  peak 5.18 g, stroke 334 mm, end of stroke 96 mm 
    hot corner +50 C                   peak 5.13 g, stroke 337 mm, end of stroke 93 mm 
    1,500 m field, sink 4.99 m/s       peak 5.12 g, stroke 340 mm, end of stroke 90 mm 
    1,500 m ISA+35, sink 5.30 m/s      peak 5.12 g, stroke 380 mm, end of stroke 50 mm 
    rest height after cooling (the flap reseals): 57, 55, 53, 23 mm
  Recovery envelope of this bag: fields up to 2,600 m on a standard day and 1,502 m at ISA+35
  (26E: 3,511 / 2,449); the hot-high corner (5.30 m/s) is in the sizing set.

  THE PACK THROUGH THE RETENTION
  worst corner 5.18 g x 1.5 on the 18.82 kg pack: 1.43 kN (sd.P_MAIN_PACK_LAND_ULT at 6 g 1.36
      kN: OVER); forward tray 326 N (sd.P_FWD_TRAY_LAND_ULT 377 N)
  against layer 2's crash case 2.04 kN (9 g forward): the landing is 0.70 of it
  bag failure: 85 g onto a 30 mm belly crush -> the pack loads its retention at 15.7 kN = 7.7x
      the crash case:
  no structure closes it; the bag's inflation redundancy does (blower + ram scoop, the 26E's
      R-REC-7)

================================================================================================
5. THE GROUND LINE — belly, mast pods, wing tip, the stow rule, the bag ahead of the CG
================================================================================================
  The roll to first contact with the belly on the ground is 3.5 deg for the mast pod and 5.8 deg
  for the wing tip on loft's drawn belly (z -116.6 mm; layer 2's 4.1 / 6.5 deg sit on the
  equivalent-diameter belly -132.7 mm). Under this bag the belly is held up: the pod bottom (z
  -25 mm at y 1.50 m) touches when y sin(roll) exceeds its height above the belly plus the bag.
  belly height above the ground                  h mm  pod deg  tip deg
  bottom of the stroke, worst corner               50      5.4      6.7
  bag at rest, cooled, worst corner                23      4.4      6.2
  bag emptied (loft's belly-on-ground)              0      3.5      5.8
  26E (its ball the lowest point): pod 9.5 deg, tip 9.0 deg

  ROLLED-TOUCHDOWN STATISTICS (a stated model). Surface wind V10 Rayleigh, mean 4.0 m/s; the
  canopy hangs 11.3 m above the aircraft; an isotropic horizontal gust of 20% of the wind there
  tilts the hang by atan(sigma_u / sink) and roll takes 0.707 of it: a zero-mean normal
  touchdown roll. Ground-handling limit R-REC-8: 5.0 m/s at 10 m (71% of landings by this
  distribution).
   V10 m/s  sigma_roll deg  P(pod strike)  P(tip strike)  P(pod, bag empty)
       2.0            3.46         0.1198         0.0532             0.3134
       4.0            6.90         0.4350         0.3319             0.6129
       5.0            8.60         0.5312         0.4364             0.6849
       8.0           13.61         0.6922         0.6227             0.7975
      10.0           16.84         0.7490         0.6908             0.8357
  Per landing: P(mast pod first, at the bottom of the stroke) = 0.375 over all winds, 0.2731
  inside the landing wind limit; wing tip 0.1939. The pylon is the designed fuse (R-SD-LE-3):
  its release rate per landing is at most the pod-strike probability, one release per 4 landings
  inside the limit (an upper bound: a strike at the bottom of the stroke arrives with little
  speed left). With the bag empty the pod would strike at 0.440 per landing: a deflated bag is
  what makes the fuse earn its place (R-rec-LE-5). Fuse band: hold to 45.4 N (1.0 x the iced
  flight ultimate; layer 2's floor 40.1 N is the dry one, +5.3 N short), release by 80.2 N
  (sd.FUSE_HI): a consistent band.

  THE STOW RULE (STOW_RULE) — a mechanical travel and an interlock line; its function is the
      integrator's
  stow position: azimuth aft, elevation 0 deg; the mast tip reaches the belly plane at el -25.0
      deg (sd.MAST_ROW z, pd26e.MAST_L, loft's drawn belly)
  worst-case travel 180 deg at 172 deg/s (sd.OMEGA_SLEW, F.7A) + 250 ms ramp = 1.30 s
  upset: detection 1.0 s + sequence 0.5 s = 1.50 s to pilot-chute launch -> stow started at
      DETECTION completes +0.20 s before it; started at the deployment command it would complete
      +0.80 s after the pilot chute
  planned recovery: command the stow 1.30 s before the deployment command
  Why it is needed, by number: during the stroke a mast hanging straight down has its tip 123 mm
  below the ground at the bottom of the worst-corner stroke, so the bag does not keep a
  down-pointed mast off the ground. The mast at el -45 deg (R-SD-LE-11's case) reaches -85 mm
  relative to the belly plane (35 mm below the ground at the bottom of the stroke): below the
  belly, in the recovery cradle, on any belly landing and once the bag has emptied, and then the
  first thing to touch. The stow is what clears the stroke, as R-SD-LE-11 reads it, and it
  protects the masts at rest and the roll margin once the bag is down. Interlock:
  deployment-stow line to the gimbals (pay.INTERLOCKS); the same line drops the PA supply
  (EMCON-0 hard line).

  THE BAG IS AHEAD OF THE CG — pitch response over the stroke (rigid body, vertical bag force)
  CG x 1.475 m; bag centre x 0.845 m (pd26e.X_REC_BAG), footprint 0.60 m long -> the bag is
      0.630 m ahead of the CG (0.330 m to its aft edge)
  pitch inertia 53.0 kg m^2 (point masses of the weight statement: a lower bound, so the
      rotation is an upper bound); mean bag force 4.80 W over 133 ms
  resultant at                       arm m  alpha rad/s2  omega rad/s  rotation deg
  bag centre (the vertical force)    0.630          34.2         4.54          17.2
  aft edge of the footprint          0.330          17.9         2.37           9.0
  under the CG (arm zero)            0.000           0.0         0.00           0.0
  ground clearance of the boom bottom at the tail / the nose belly (CLEAR_MIN 50 mm):
    the parent's 8 deg nose-up hang: at first contact tail +316 mm, nose +531 mm; at the bottom
        of the stroke after 9.0 deg more (aft-edge case) tail -482 mm, nose +269 mm
    hang window, resultant under the CG      : +0.0 .. +5.7 deg nose-up
    hang window, resultant at the aft edge   : -9.0 .. -3.4 deg nose-up
    hang window, resultant at the bag centre : -17.2 .. -11.5 deg nose-up
  The parent hangs the aircraft nose-up so that 'the bag under the CG touches first'; the bag is
  not under the CG. A bag 0.63 m ahead of it pitches the aircraft nose-up through the stroke and
  puts the tail down, and a nose-up hang adds to it. The parent's 8 deg is OUTSIDE the window of
  the aft-edge case; the window's centre -6.2 deg changes the bridle legs by -3 g, below the
  row's resolution (R-rec-LE-11).

================================================================================================
6. WHERE IT LANDS — deployment floor, descent from the station, drift, footprint
================================================================================================
  MINIMUM SAFE DEPLOYMENT ALTITUDE (integrated, this file's schedule)
  V_D upset, 60 deg dive, 1.0 s detection line stretch 58 m + opening 248 m = 306 m in 31.3 s
  level cruise at V_C, commanded line stretch 0 m + opening 201 m = 201 m in 30.9 s
  level at 1.1 V_S1, commanded line stretch 0 m + opening 202 m = 202 m in 31.1 s
  with 25% + 30 m margin: H_MIN_UPSET 413 m AGL, H_MIN_CRUISE 281 m AGL (26E 411 / 280)

  against the station                      26E    26E-LE
  station height, m AGL                   3200      1000
  height above the upset floor, m         2789       587
    as dive time before the floor, s      35.2      10.2
  height above the cruise floor, m        2920       719
    as glide-down time, s                729.9     179.7
  The station is 2,200 m lower than the 26E's, and the deployment floor is the same order of
  height: from a V_D upset the autopilot has 587 m (10.2 s of dive, reaching 83 m/s) between the
  station and the floor, against the 26E's 2789 m (35.2 s). An upset detected after 10.2 s of
  unrecovered dive is not recoverable by parachute (R-rec-LE-7). Nominal recovery: glide down,
  deploy level at V_C at 290 m AGL.

  from the station 1,000 m AGL over the 500 m field: 3.42 min (sink 4.99 m/s at the top, 4.76 at
      touchdown); over the 1,500 m field 3.25 min; 26E from its station 10.37 min
  wind: the parent's power law V10 (h/10)^0.143 to 1,000 m AGL — this station is its top, so the
      free-atmosphere ramp the 26E needed above it never enters
  surface V10 m/s  V at station  drift km  footprint R km   26E R km (same V10)
               0.0          0.0      0.00            0.02                  0.02
               2.0          3.9      0.69            0.71                  2.35
               4.0          7.7      1.38            1.41                  4.68
               6.0         11.6      2.07            2.10                  7.01
               8.0         15.5      2.76            2.79                  9.34
              10.0         19.3      3.46            3.48                 11.67

  NOMINAL RECOVERY (level deployment at V_C over the site)
    surface 0.0 m/s: 60.6 s under canopy, drift 0 m, footprint R 25 m, touchdown 4.76 m/s down +
        0.0 m/s across
    surface 3.0 m/s: 60.6 s under canopy, drift 255 m, footprint R 280 m, touchdown 4.76 m/s
        down + 0.6 m/s across
    surface 5.0 m/s: 60.6 s under canopy, drift 425 m, footprint R 450 m, touchdown 4.76 m/s
        down + 1.0 m/s across
    surface 8.0 m/s: 60.6 s under canopy, drift 680 m, footprint R 705 m, touchdown 4.76 m/s
        down + 1.6 m/s across

  THE FLOT. The station is 3-5 km behind it. An emergency recovery from the station, wind
  blowing toward the FLOT, keeps its footprint behind it up to a surface wind of 8.6 m/s (R
  reaches 3 km) at the near edge of the band and 14.4 m/s (5 km) at the far edge, the wind at
  the station being 1.93 x V10; at the top of the parent's wind cases (10 m/s) R = 3.48 km (the
  26E from its higher station: 11.67 km). The lower station is what keeps the footprint inside
  the stand-off (R-rec-LE-10).

================================================================================================
7. RECOVERY MASS, STATIONS, THE DELTA AGAINST LAYER 1, THE CG, THE MISSION
================================================================================================
  item                                                                        kg
  canopy cloth (MIL-C-7020 Type I, 1.1 oz) incl. seams/tapes               2.712
  suspension lines, 24 x MIL-C-5040 Type II nylon cord                     1.708
  riser 1.0 m, MIL-W-4088 Type IV nylon webbing (1 in)                     0.022
  bridle legs 1.09 + 1.57 m, MIL-W-4088 Type IV nylon webbing (1 in)       0.059
  swivel                                                                   0.060
  bridle attachment fittings (2)                                           0.080
  reefing: 48 rings, 3 reefing lines, 6 cutters                            0.439
  pilot chute D_o 1.87 m + spring                                          0.345
  deployment bag                                                           0.406
  bay hatch, latch, release                                                0.120
  canopy release at touchdown + contact switch                             0.060
  sequencer, cutter firing circuit                                         0.050
  airbag 0.45 x 0.60 x 0.43 m, blower, doors, straps                       0.773
  nose crush block under the closure panel                                 0.080
  RECOVERY SYSTEM, 26E-LE                                                  6.915
  layer 1's row 'recovery system (canopy, bag, airbag)' = pd26e.REC_FRAC 0.1145 x the mass it
      lowers = 7.032 kg (pd.MASS_BASIS: 26E build-up (cited))
  DELTA -0.117 kg (-1.7%); 26E's own 7.059 kg -> -0.145 kg; layer 2's estimate 4.33 kg -> +2.58
      kg
  the parachute alone is 6.062 kg = 9.9% of the suspended mass; the bag 0.773 kg at 430 mm (26E
      0.895 kg at 624 mm, ball proud)
  nose crush block 0.080 kg is KEPT under the closure panel (layer 2's R-SD-LE-7 premise);
      deleting it would be -0.080 kg

  stations: chute x 2.389 z +0.100, bag x 0.845 z -0.056, block x 0.220 (layer 1's split of its
      own row)
  CG through pd.statement(): layer 1 1.4734 m (25.28% MAC) -> with this system 1.4746 m (25.46%
      MAC), +1.23 mm; MTOW 61.412 -> 61.295 kg
  CG envelope over the pd.FITS, with this system:
    full EW set: core, 2 mast gimbals, DOM                61.30 kg  25.46% MAC
    masts removed (workshop swap), DOM on                 60.10 kg  25.17% MAC
    DOM removed, masts on                                 61.00 kg  24.59% MAC
    masts and DOM removed (transit fit)                   59.80 kg  24.28% MAC
    bare frame: core, masts and DOM all removed           58.95 kg  26.94% MAC
  envelope 24.28%..26.94% (layer 1: 23.77%..26.24%); static margin 15.70% aft / 18.37% fwd vs
      gates 5% / 30% -> MET
  MTOW with this row 61.295 kg against the launcher ceiling 62.81 kg (+1.52 kg); station time
      3.935 h vs 3.924 h (+0.6 min)

  recovery-mass convergence (tolerance 2%)             rec  snapshot     delta     rel  verdict
  recovery system mass vs pd's row 6.915 7.032 -0.117 -1.66% CONVERGED [kg]
  recovery fraction of the suspended mass 0.1128 0.1145 -0.0017 -1.47% CONVERGED [-]
  suspended mass 61.295 61.412 -0.117 -0.19% CONVERGED [kg]
  canopy S_o 60.599 60.714 -0.115 -0.19% CONVERGED [m^2]
  VERDICT: every owned figure is inside tolerance of the snapshot layer 1 carries. MASS DELTA
  for `mass`: pd.MASS_ITEMS row 'recovery system (canopy, bag, airbag)' (26E build-up (cited))
  7.032 -> 6.915 kg (-0.117); `mass` replaces the row with the three split rows of MASS_ROWS.

================================================================================================
PARENT-API FINDING. what `fischer26e_rec` binds and what this file did
================================================================================================
  design_schedule, pre_line_stretch, integrate_stages, airbag_corners, descend, sink_speed: read
  the module global CDS_AIRCRAFT (the 26E's drag area under canopy); no parameter. -> under()
  rebinds it for the call and restores it (try/finally); at the 26E's value it reproduces the
  parent.
  design_schedule (V_cmd, n_lim), peak_force (n_lim), pilot_chute (V): default arguments fixed
  at definition to the 26E's V_D, limit factor and 1.1 V_S1. -> every call passes them
  explicitly.
  recovery_mass: binds peak_force's default, pd.statement() (the 26E's CG) for the bridle, and
  the SCHEDULE and _AB globals. -> recovery_mass_le rebuilt from the same helpers; reproduces
  the parent at the 26E's inputs.
  fly_schedule, bag_holds_at, _h_recovery_max: read the 26E's STAGES / DELAYS and the 26E's
  suspended mass and bag. -> fly_schedule_le and bag_holds_at_le take them as arguments.
  mass_rows_with_rec: places the parachute assembly at the LUMPED row's x (2nd item of the
  layer-1 row), not at X_REC; the bag at X_BAG, not at pd26e.X_REC_BAG. -> mass_rows_with_rec_le
  uses layer 1's own split stations.
  _airbag_sizing: private, but parameterised in the proud height and g target: called directly
  (proud = no ball). -> no wrapper beyond under().

================================================================================================
UPSTREAM FINDING. figures layers 0-2 publish that this file contradicts
================================================================================================
  fischer26e_pd.py mass_items(): the recovery row is pd26e.REC_FRAC x the mass it lowers: 7.032
  kg here; the built-up system is 6.915 kg on 61.295 kg = 0.1128 (-1.47% on REC_FRAC).
  Corrected: 6.915 kg (-0.117).
  fischer26e_rec.py X_BAG 0.645 m, comment 'near the CG': layer 1 (loft, CITED) packs the bag at
  0.845 m and the CG is at 1.475 m, so the bag is 0.63 m ahead of it, not under it. The vertical
  1-DOF bag model does not see the nose-up pitch that follows (9.0-17.2 deg over the stroke
  here); the 26E is in the same position (its CG 1.467 m). Corrected: the pitch response and
  hang window of section 5.
  fischer26e_rec.py hang_geometry / HANG_NOSE_UP_DEG 8 deg: the rationale ('the bag under the CG
  touches first') fails for the same reason; the parent's attitude puts the boom bottom -482 mm
  from the ground at the bottom of the stroke in the aft-edge case.
  fischer26e_rec.py prop_and_tail_clearance(): checks the pusher disc and the h-tail but not the
  dorsal dome (80 mm, 0.151 m behind the launch point): 20.6 m/s needed at V_D against the 8 m/s
  spring. The 26E carries the same dome; it is a 26E finding, here priced at the 26E-LE's V_D.
  fischer26ele_sd.py ROLL_STRIKE_POD_LE 4.1 deg / H_CONTACT_LE 327 mm: superseded on the ground
  by loft's drawn belly (3.5 deg); under the bag the dynamic landing's figure is 5.4 deg (bottom
  of the worst-corner stroke), and the belly is 430 mm up at first contact.
  fischer26ele_sd.py R-SD-LE-11 reads 'masts stowed before deployment' as protecting the stroke;
  by number that reading holds: at the bottom of the stroke a down-pointed mast tip is 123 mm
  below the ground and one at el -45 deg 35 mm below the ground, and the stow also protects the
  emptied-bag state (-85 mm at el -45 deg against the belly plane). Belly plane: loft's drawn
  belly (Z_BELLY_REC), not sd.Z_BELLY.

================================================================================================
8. DELTA AGAINST THE 26E — 26E live from fischer26e_rec, 26E-LE, cause
================================================================================================
  quantity                              26E (live)      26E-LE     delta  cause
  suspended mass, kg                        61.619      61.295    -0.324  pd.MTOW + recovery d
  recovery system mass, kg                   7.059       6.915    -0.145  no ball: shorter bag
  recovery fraction of suspended mass        0.115       0.113    -0.002  converged
  canopy S_o, m^2                           60.919      60.599    -0.320  mass
  canopy D_o, m                              8.807       8.784    -0.023  mass
  V_D, m/s EAS                              24.055      24.023    -0.031  derived cruise
  riser peak limit force, kN                 2.745       2.731    -0.014  limit factor x weigh
  stage-1 drag-area ratio                    0.055       0.055    -0.001  bound at line stretc
  stages                                     4.000       4.000    +0.000  reefing schedule
  cutters                                    6.000       6.000    +0.000  2 per event
  worst stage, integrated g                  3.735       3.747    +0.012  designed to the limi
  line-stretch speed, upset, m/s            39.546      39.794    +0.248  V_D, drag area
  height lost, upset to full open, m       304.781     306.246    +1.465  schedule
  H_MIN_UPSET, m AGL                       410.976     412.807    +1.831  25% + 30 m on the lo
  H_MIN_CRUISE, m AGL                      280.468     281.339    +0.871  25% + 30 m on the lo
  station height, m AGL                   3200.000    1000.000 -2200.000  D3: stand-off tier
  height above upset floor, m             2789.024     587.193 -2201.831  station - floor
  dive time before the floor, s             35.202      10.210   -24.992  free dive from V_D
  airbag h0, mm                            623.633     430.005  -193.628  no proud ball
  airbag stroke, mm                        343.948     335.985    -7.963  6 g on the pack
  airbag mass, kg                            0.895       0.773    -0.122  shorter bag
  worst-corner peak g                        5.177       5.183    +0.006  g target
  sink at station, m/s                       5.586       4.994    -0.592  density at the stati
  descent time from station, min            10.371       3.421    -6.950  station height
  footprint R at 10 m/s, km                 11.674       3.479    -8.195  lower station
  pack landing load, ultimate, kN            1.164       1.435    +0.270  same pack, worst cor
  CG shift from the recovery rows, mm      -24.132       1.226   +25.358  layer 1's split stat

================================================================================================
9. REQUIREMENTS ISSUED BY THIS MODULE (R-rec-LE-n) — each with its acceptance number
================================================================================================
  R-rec-LE-1   Drop test of the cross canopy's reefed drag-area law at the 26E-LE's mass: 61.3
              kg released at 24.0 m/s EAS, 3 reefed stages; ACCEPTANCE stage-1 riser peak <=
              2.73 kN and each reefed stage's drag area within +/-15% of 2.5, 9.9, 39.2 m^2.
              Closes R-SD-REEF on test.
  R-rec-LE-2   `mass` carries the recovery row at 6.915 kg (-0.117 kg on pd.MASS_ITEMS 'recovery
              system (canopy, bag, airbag)'), as three rows at layer 1's split stations
              (MASS_ROWS); MTOW 61.295 kg, +1.52 kg to the launcher ceiling.
  R-rec-LE-3   Airbag drop test, no ball: 61.3 kg at 5.0 m/s on the 0.45 x 0.60 x 430 mm bag;
              ACCEPTANCE peak <= 6 g at the pack, belly >= 50 mm off the ground at the bottom of
              the stroke (50 mm predicted worst corner), flap reseals, no bottoming, at -40 and
              +50 C and at the 1,500 m field on a standard and an ISA+35 day. Closes R-SD-LE-10
              (stroke >= 327 mm: 336 mm here).
  R-rec-LE-4   STOW_RULE: gimbals to azimuth aft, elevation 0 deg, travel <= 1.30 s, started at
              upset detection (completes +0.20 s before pilot-chute launch) or 1.30 s before a
              planned deployment command; the deployment-stow line is `pay`'s interlock and
              drops the PA supply. Closes R-SD-LE-11; ground test: stow time from every pose <=
              1.30 s.
  R-rec-LE-5   Pylon fuse: the strike roll is 5.4 deg at the bottom of the stroke (3.5 deg bag
              empty); release rate <= 0.273 per landing inside the 5.0 m/s wind limit; the fuse
              HOLDS to 45.4 N upward (1.0 x the iced flight ultimate, env.P_PYLON_V_ULT_ICED;
              layer 2's floor sd.FUSE_LO 40.1 N is raised +5.3 N) and RELEASES by 80.2 N
              (sd.FUSE_HI): band 45.4..80.2 N, consistent (R-SD-LE-3, R-ENV-LE-8); stock 28
              spare pylon pins per 100 landings.
  R-rec-LE-6   Dome clearance (R-SD-LE-4b): the pilot chute launch point shall give w <= 8 m/s
              at V_D over the 80 mm dome + 50 mm: needs 20.6 m/s from layer 1's launch point,
              8.2 m/s from the bay's centre, 5.9 m/s from the root trailing edge; the aft bridle
              leg shall leave the fitting above 27 deg or stand off 130 mm. Drop test R-rec-LE-1
              films it.
  R-rec-LE-7   Deployment floor: the autopilot commands deployment within 1.0 s of an
              unrecovered departure and never below 413 m AGL; from the 1,000 m station that is
              587 m, 10.2 s of dive; nominal level deployment 290 m AGL at V_C. `fcs` arms on
              H_MIN_UPSET; `ops` draws its hazard areas from it.
  R-rec-LE-8   The dorsal bay (A-31 CLOSED BY LAYOUT): 18.2 L hand-packed / 11.7 L
              pressure-packed vs 5.8 L drawn; `loft` gives the bay the full section for >= 303
              mm behind the root TE and the canopy is pressure-packed to 500 kg/m^3.
  R-rec-LE-9   Pack retention vertical case = the landing: 5.18 g x 1.5 on 18.82 kg = 1.43 kN,
              forward tray 326 N (both inside sd.P_MAIN_PACK_LAND_ULT / sd.P_FWD_TRAY_LAND_ULT
              at 6 g); a no-bag landing is 85 g: the blower and ram scoop redundancy (R-REC-7)
              stands.
  R-rec-LE-10  Recovery from the station: the footprint stays inside the 3 km stand-off up to a
              surface wind of 8.6 m/s toward the FLOT; `ops` forbids recovery from the station
              above it and holds landing fields inside the bag's envelope (2,600 m ISA, 1,502 m
              ISA+35); landing wind limit 5.0 m/s at 10 m (R-REC-8).
  R-rec-LE-11  Landing attitude: the bag is 0.63 m ahead of the CG (1.475 m vs 0.845 m); pitch
              rotation over the stroke 9.0-17.2 deg nose-up. ACCEPTANCE: hang attitude
              -9.0..-3.4 deg nose-up (the parent's 8 deg is outside), boom bottom and nose >= 50
              mm off the ground at the bottom of the stroke; or `loft` moves the bag centre
              under the CG (arm zero: window +0.0..+5.7 deg). Drop test R-rec-LE-3 instruments
              pitch.
  R-rec-LE-12  Closure panel and nose block (R-SD-LE-7): the 80 g crush block is carried; the
              panel/tray landing reaction is the forward tray at the bag's peak, 326 N ultimate;
              deleting the block (-0.080 kg) is a `loft`/`lam` decision once the nose pitch
              contact is measured in the drop test.
  The 26E's R-REC-2 (gimbal shock rating) is retired with the turret; R-REC-4 (prop stopped and
  folded before the pilot chute), R-REC-7 (inflation redundancy), R-REC-8 and R-REC-10 stand on
  the common parts; R-SD-GIMBAL-LAND is retired and R-SD-LE-3 / -4(b) / -7 / -10 / -11 are
  answered above.

  selfcheck: 75 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * CLEAR_MIN 50 mm (boom / nose off the ground at the bottom of the stroke), DOM_CLEAR 50 mm
      clearance margins written as decisions; the drop test measures them
  * touchdown roll: zero-mean normal, sigma = isotropy x atan(0.20 x wind at canopy height /
  sink); surface wind Rayleigh, mean 4 m/s
      a stated model of the swing, not a measurement; `ops`/`env` own site winds, R-rec-LE-1's
      drop test the swing
  * stow travel 180 deg (continuous azimuth), at sd.OMEGA_SLEW with sd.T_SLEW_RAMP_MS
      F.7A gives the rate, not the azimuth range; `pay`/`dyn` replace it with the gimbal's
  * pitch over the stroke: vertical bag force at the bag centre or the footprint's aft edge,
  point-mass inertia, constant mean force
      a rigid-body bound; the real footprint moves its resultant and a real pillow rotates with
      it (R-rec-LE-11 tests it)
  * tail ground point = boom bottom at the tail station (tail on the boom tops); nose point =
  forward edge of the closure panel on the flat belly
      loft's stations; the clearances move with them
  * nose crush block kept (0.08 kg, the 26E's NOSE_SKID_MASS) under the closure panel
      layer 2's R-SD-LE-7 premise; deleting it is priced in the output, decided by `loft`/`lam`
      after the drop test
  * the chute station is layer 1's X_REC and the bag station is layer 1's X_REC_BAG; the bay's
  own centre is reported beside
      layer 1's split of its row; `loft` places the packed system
  * airframe C_D.A under canopy from the 26E-LE polar at its cruise point (the parent's recipe)
      the parent's convention; at the 26E's inputs the identity holds
  * all of the parent's textile knock-downs, canopy proportions, inflation and fill constants,
  reefed drag-area law, sequence times, bag model constants, wind profile and margins
      inherited unchanged from fischer26e_rec's ASSUMPTIONS list; the 26E's R-REC-1 stands
  * integration at sea-level density with EAS throughout (the parent's convention)
      better here (density ratio at the station is close to one) than on the 26E, still not a
      variable-density dive

================================================================================================
NOT IN THIS MODULE — the next ones
================================================================================================
  - the bag's packed volume under the CG, the bay and the ESC zone, the nose crush block (loft,
  lam)
  - the pack retention and forward tray to the landing and the stroke pitch (install, lam)
  - arming deployment on H_MIN_UPSET and the stow line in the sequence (fcs, pay)
  - recovery-field rules, hazard areas from the floor, the fuse spares (ops)
  - the recovery rows composed into the weight statement (mass)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
