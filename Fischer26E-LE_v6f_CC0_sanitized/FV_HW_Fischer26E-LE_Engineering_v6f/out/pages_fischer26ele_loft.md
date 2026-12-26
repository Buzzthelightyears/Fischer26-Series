<a id="fischer26ele-loft"></a>
<!-- page: /chapters/fischer26ele-loft.html | slug: fischer26ele-loft -->

```yaml
id: "F.LE-LOFT"
title: Fischer 26E-LE — Loft (the closed well, the forward module packed, the new ground line)
cluster: FISCHER26
source: /chapters/fischer26ele-loft.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-LOFT"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-PD", "F.LE-SD", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Loft (the closed well, the forward module packed, the new ground line)

*Source page:* `/chapters/fischer26ele-loft.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-LOFT

*Summary:* The 26E's pod outer mould line, with the turret ball and the Starlink fairing gone: the turret well closed flush by a belly panel, the wetted areas re-integrated on the closed meshes and the drag polar re-run, the forward pack module and the SDR tray packed into the vacated nose with the 26E's own packer (exhaustively for the pair), the as-packed stations and CG against layer 1's arms, the ground line with no proud ball, and the geometry files (`26ele_loft.obj`, `26ele_sections.dxf`, `26ele_ga_3view.svg`, `26ele_inboard.svg`, `26ele_station_offsets.txt`). Computed by `fischer26ele_loft.py`; this page is generated from it.

> **KEY TAKEAWAY:** The well closes flush — the belly is flat across the whole 130.3 mm-radius aperture (relief 0.00 mm), so the panel is a flat plate with no step to price when held under the admissible 92 µm — and the re-integrated polar lands on layer 1's: CD0 0.02306 against 0.02304 (+0.09%, -0.09 min on station). **But the vacated nose does not hold what layer 1 hung in it.** Layer 1 assumed room for 8 strings and adopted 4; the 26E's packer, searched exhaustively for the module-and-tray pair, finds room for **2 strings with the SDR tray** (3 with no tray), and layer 1's module, tray and closure-panel stations sit below the belly line (z -140, -100, -160 mm against the belly at -116.6). Layer 1's 4 strings and the tray both fit only if the crash keel's bulkhead and the main pack move **45 mm aft** (one grid step less does not fit): the aircraft stays 61.41 kg, 5,170 Wh and 3.92 h on station, but the CG moves +18 mm to 27.9% MAC and the aft margin falls from 16.4% to **13.6%** (target 7%, no lead). With the ball gone the belly is the lowest point of the pod: the mast-gimbal pod touches at **3.49°** of roll on the loft's belly (layer 2 drew 4.10° on a belly 16 mm too low), and a propeller stopped vertical is 217 mm into the ground at first contact on the shorter bag — park it horizontal (R-loft-LE-5). TRL 2: nothing here has been tested.

### 1. The turret well, closed

| | value |
|---|---:|
| aperture radius on the belly line (the ball's chord circle) | 130.3 mm |
| aperture area (layer 2: 539.1 cm² on the full ball diameter) | 533.7 cm² |
| OML relief inside the aperture against the belly plane | 0.00 mm |
| bond land the pod structure leaves, narrowest (at 85° from +x) | 10.0 mm (layer 2: 15) |
| share of the circle with less land than layer 2 assumed | 19% |
| bond margin on the land available, at layer 2's ultimate pressure | +6,892 |
| admissible step k_adm = 100 ν/U (Schlichting), 1,500 m MSL, 17.90 m/s | 92.0 µm |
| closure panel mass, built up (layer 1's ASSUMED row: 0.250 kg) | 0.199 kg |

The panel is a flat sandwich plate in the belly plane, flush by construction. What differs from layer 2's drawing is the bond land (R-loft-LE-2) and the panel mass.

### 2. Wetted areas on the closed meshes and the drag polar

| Component | 26E mesh, m² | 26E-LE mesh, m² | Δ |
|---|---:|---:|---:|
| wing | 8.9967 | 8.9967 | +0.0000 |
| pod | 1.9808 | 2.1157 | +0.1349 |
| booms (2) | 0.6202 | 0.6202 | +0.0000 |
| h-tail | 1.2036 | 1.2036 | +0.0000 |
| fins (2) | 1.1714 | 1.1714 | +0.0000 |
| Starlink fairing | 0.2370 | 0.0000 | -0.2370 |
| dome | 0.0325 | 0.0325 | +0.0000 |

CD0 at the station: layer 1's handbook polar 0.02304; this file's closed-well polar 0.02306 (+0.00002); the 26E configuration at the same point 0.02635. On-station time 3.9238 h → 3.9222 h. Excrescence added for the panel: 0.00000 (R-loft-LE-1).

### 3. The nose re-packed

Capacity of the unmoved well, one module: **2 strings with the tray** (2 if the tray may lie on any face), **3 with none**; layer 1 assumed 8 and adopted 4. Split modules, first-fit, do not rescue it.

| Option | fits | strings | shift, mm | aft SM | MTOW, kg | Wh | t on station, h | does not fit |
|---|:---:|---:|---:|---:|---:|---:|---:|---|
| layer 1 as drawn: 4 strings + tray, bulkhead unmoved | **no** | 4 | 0 | - | - | - | - | forward pack module, 4 strings |
| layer 1's 4 strings + tray, keel bulkhead and main pack aft 45 mm | yes | 4 | 45 | 13.65% | 61.41 | 5170 | 3.924 | - |
| most strings the unmoved well holds WITH the tray: 2 | yes | 2 | 0 | 10.95% | 59.43 | 4700 | 3.692 | - |
| most strings the unmoved well holds with NO tray: 3 | **no** | 3 | 0 | 13.78% | 60.42 | 4935 | 3.810 | SDR tray |
| balance-only: 1 string + tray, bulkhead unmoved | yes | 1 | 0 | 8.36% | 58.44 | 4465 | 3.567 | - |

Adopted (the smallest keel-bulkhead-and-pack shift on the packer's grid that holds layer 1's strings and the tray). As packed:

| Box | x0, m | x1, m | width, m | z0, m | z1, m |
|---|---:|---:|---:|---:|---:|
| forward pack module | 0.260 | 0.412 | 0.169 | -0.094 | 0.013 |
| SDR tray | 0.135 | 0.255 | 0.180 | -0.108 | -0.048 |
| battery pack module | 0.424 | 0.756 | 0.197 | -0.084 | 0.084 |
| landing airbag (stowed) + blower | 0.764 | 1.006 | 0.182 | -0.090 | -0.022 |
| avionics tray (Jetson, FC, GNSS, air data) | 0.820 | 0.960 | 0.110 | 0.044 | 0.104 |
| ESC + heatsink | 2.597 | 2.682 | 0.047 | -0.065 | -0.025 |
| recovery canopy + pilot + bag | 2.172 | 2.614 | 0.261 | -0.113 | 0.113 |

`NOSE_MODULE_BOX` 152 × 169 × 106 mm; `TRAY_BOX` 120 × 180 × 60 mm at x 0.195 m; keel bulkhead x 0.416 m.

### 4. As-packed stations and CG against layer 1's arms

| Item | x layer 1 | x packed | Δ mm | z layer 1 | z packed | Δ mm |
|---|---:|---:|---:|---:|---:|---:|
| forward pack module | 0.240 | 0.336 | +95.8 | -0.140 | -0.041 | +99.3 |
| SDR tray | 0.200 | 0.195 | -5.0 | -0.100 | -0.078 | +22.4 |
| closure panel | 0.220 | 0.220 | +0.0 | -0.160 | -0.117 | +43.4 |
| main pack | 0.545 | 0.590 | +45.0 | -0.020 | 0.000 | +20.0 |
| avionics | 0.890 | 0.890 | +0.0 | 0.060 | 0.074 | +13.8 |
| dorsal dome mast | 2.692 | 2.692 | +0.0 | 0.160 | 0.154 | -5.7 |
| pod shell centroid | 1.380 | 1.392 | +12.4 | 0.000 | -0.008 | -8.4 |

| Fit | kg | CG on layer 1's arms | CG as packed | Δ mm |
|---|---:|---:|---:|---:|
| full EW set: core, 2 mast gimbals, DOM | 61.41 | 25.28% | 27.92% | +18.1 |
| masts removed (workshop swap), DOM on | 60.06 | 24.73% | 27.42% | +18.5 |
| DOM removed, masts on | 61.07 | 24.35% | 27.00% | +18.2 |
| masts and DOM removed (transit fit) | 59.72 | 23.77% | 26.48% | +18.6 |
| bare frame: core, masts and DOM all removed | 58.76 | 26.24% | 29.00% | +18.9 |

Mass deltas against the layer-1 rows replaced (none adopted into `pd.MTOW`; layer 1's closure stands):

| pd.MASS_ITEMS row | basis (pd.MASS_BASIS) | kg layer 1 | kg here | Δ | why |
|---|---|---:|---:|---:|---|
| turret-well closure panel | layer-1 estimate (this file) | 0.250 | 0.199 | -0.051 | panel area, ring frame, bond land and fasteners from the pod's own areal figures |
| fuselage pod | 26E build-up (cited) | 5.163 | 3.351 | -1.812 | the loft's shell + frames + fillet against the 26E's length rule (the 26E's own discrepancy, inherited) |

### 5. The ground line

| Roll to first strike, ° | layer 2 | this file (centre-line pivot) | chine pivot |
|---|---:|---:|---:|
| mast-gimbal pod | 4.10 | 3.49 | 3.86 |
| wing tip | 6.53 | 5.85 | 6.11 |

| Low point | height at first contact, m | at rest, m |
|---|---:|---:|
| prop blade stopped vertical, tip | -0.217 | -0.220 |
| prop blade parked horizontal (hub radius) | 0.125 | 0.126 |
| pod tail cone, bottom | 0.119 | 0.107 |
| boom tail end, bottom | 0.187 | 0.328 |
| mast tip, pointing down | 0.021 | -0.158 |
| mast pod, masts horizontal | 0.318 | 0.142 |
| closure panel, flush with the belly | 0.416 | 0.050 |
| catapult shoe | 0.249 | 0.050 |

### 6. Findings

| File | Symbol | Layers 1–2 | This file | Corrected as |
|---|---|---:|---:|---|
| `fischer26ele_pd.py` | `NOSE_P_MAX_VOLUME` | 8.0000 | 2.0000 | the unmoved well holds 2 strings with the tray (3 alone); 4 needs the 45 mm shift |
| `fischer26ele_pd.py` | `X_NOSE_MODULE` | 0.2400 | 0.3358 | as packed (m aft of nose) |
| `fischer26ele_pd.py` | `Z_NOSE_MODULE` | -0.1400 | -0.0407 | as packed (m); layer 1's z is below the belly |
| `fischer26ele_pd.py` | `X_SDR_CORE` | 0.2000 | 0.1950 | as packed (m) |
| `fischer26ele_pd.py` | `Z_SDR_CORE` | -0.1000 | -0.0776 | as packed (m); layer 1's z puts the tray through the belly |
| `fischer26ele_pd.py` | `Z_WELL_CLOSURE` | -0.1600 | -0.1166 | the panel IS the belly (m) |
| `fischer26ele_pd.py` | `M_WELL_CLOSURE` | 0.2500 | 0.1986 | kg, built up; basis 'layer-1 estimate' replaced |
| `fischer26ele_pd.py` | `X_CG` | 1.4734 | 1.4915 | m, full set, as packed (layer 1's arms are not reachable) |
| `fischer26ele_pd.py` | `SM_AFT` | 0.1641 | 0.1365 | aft static margin as packed |
| `fischer26ele_sd.py` | `Z_BELLY` | -0.1327 | -0.1166 | m: the loft's flat belly, not the equivalent-diameter radius |
| `fischer26ele_sd.py` | `ROLL_STRIKE_POD_LE` | 4.1042 | 3.4913 | deg, centre-line pivot on the drawn belly |
| `fischer26ele_sd.py` | `ROLL_STRIKE_TIP_LE` | 6.5314 | 5.8461 | deg, the wing's own tip section |
| `fischer26ele_sd.py` | `PANEL_FLANGE_MM` | 15.0000 | 10.0000 | mm of land the pod leaves, narrowest |
| `fischer26ele_sd.py` | `A_PANEL_APERTURE` | 0.0539 | 0.0534 | m2: the chord circle on the belly, not the ball's disc |
| `fischer26ele_sd.py` | `MS_PANEL_BOND` | 7197.4487 | 6892.0739 | on the land available and this aperture |
| `fischer26ele_sd.py` | `X_KEEL_BULKHEAD` | 0.3710 | 0.4160 | m: the bulkhead moves aft to open the well |
| `fischer26ele_sd.py` | `TRAY_ARM` | 0.1390 | 0.1082 | m: cantilever as packed |
| `fischer26ele_sd.py` | `M_TRAY_ROOT_DOWN` | 39.2875 | 30.5967 | Nm at the bulkhead, down crash |

| Parent function | What it binds | What this file did |
|---|---|---|
| `pack_pod(pod, x_pack)` | hard-wires turret_box(pod) as the one reserved item and takes no item list | called as it is under Patched(loft26e, turret_box=...) returning the union of the module and the tray; the real boxes replace it |
| `rows_as_packed(lay, **kw)` | calls the 26E's pd.mass_items (gimbal and Starlink rows, no module, core or panel) | rows_le(): layer 1's pd.mass_items with each moved row replaced by name; at layer 1's arms it reproduces pd.statement |
| `wetted_areas()` | reads the module's MESH / POD globals and masks the turret and the Starlink fairing | pod_wetted(): the same centroid filter on the same pod mesh with this aircraft's hidden bodies; reproduces the 26E's pod area |
| `ground_heights(...)` | reads LAYOUT['gimbal_z'] (the ball) with no argument to leave it out | ground_heights_le(): the same low-point list and geometry, the ball replaced by the flush panel |
| `build_all_meshes / write_outputs / dxf_text / offsets_text / svg_*` | bind MESHES, BOXES, LAYOUT, FRAMES, the turret and Starlink bodies and '26E' titles | the 26E's component meshes reused by name, the dome and panel built here, writers re-drawn on the 26E's helpers |

### 7. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Δ | Cause |
|---|---:|---:|---:|---|
| wetted area, total mesh, m^2 | 14.242 | 14.140 | -0.102 | ball hole closed (+), Starlink fairing out (-) |
| wetted area, pod, m^2 | 1.981 | 2.116 | +0.135 | hole + crown under the fairing exposed |
| CD0 at each design point | 0.02666 | 0.02306 | -0.00360 | turret, Starlink out; station density |
| CD0 mesh minus handbook, dCD0 | -0.00011 | 0.00002 | +0.00013 | mesh areas vs layer 1's polar |
| on-station change from the mesh polar, h | 0.0048 | -0.0015 | -0.0063 | same, in hours |
| CG full set as packed, % MAC | 24.40% | 27.92% | +3.52% | strings fwd, pack and bulkhead aft |
| CG aft limit as packed, % MAC | 35.64% | 29.00% | -6.64% | most-aft fit, as packed |
| static margin aft as packed, % MAC | 7.05% | 13.65% | +6.60% | R-LE-CG strings; the shift costs some |
| pod max section, equivalent d, mm | 265.457 | 265.457 | +0.000 | D5: the 26E's OML |
| pod max section, width, mm | 268.552 | 268.552 | +0.000 | D5: the 26E's OML |
| pod max section, height, mm | 233.274 | 233.274 | +0.000 | D5: the 26E's OML |
| lowest point of the pod, z mm | -260.737 | -116.637 | +144.100 | ball gone: the belly |
| roll to mast-pod strike, deg | 9.523 | 3.491 | -6.032 | belly is the low point |
| items not fitted, layer 1's set | 0 | 1 | +1 | 4 strings + tray: no room |
| items not fitted, as packed | 0 | 0 | +0 | after the bulkhead shift |
| forward strings housed in the nose | 0 | 4 | +4 | layer 1's module, packed |
| keel bulkhead station, m | 0.371 | 0.416 | +0.045 | moved aft to open the well |
| main pack station, m | 0.545 | 0.590 | +0.045 | moves with the bulkhead |
| closed components, count | 20 | 19 | -1 | turret, Starlink out; panel in |

### 8. Requirements issued (R-loft-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-loft-LE-1** | Closure panel flush and sealed (R-LE-PANEL): the belly is flat across the aperture (relief 0.00 mm), so the panel is a flat sandwich plate in the belly plane; its outer face meets the adjacent OML with a step <= k_adm = 92 um (Schlichting 100 nu/U at 1500 m MSL, 17.9 m/s) and a sealed gap, checked at 8 equally spaced stations round the circle on the first article; excrescence CD0 added 0.00000. Over k_adm the panel carries an excrescence this file does not price. |
| **R-loft-LE-2** | Bond land: the pod structure leaves 10.0 mm of land at 85 deg round the aperture against the 15 mm layer 2 assumes (19% of the circle is short); the panel's flange is drawn to the land available (>= 10 mm everywhere) with an inner doubler where more is wanted; acceptance: bond shear <= 10 MPa design on 117.0 cm2 (margin +6892). |
| **R-loft-LE-3** | Volume (R-LE-VOL): the forward module (4 strings, 48 cells) is one box 152 x 169 x 106 mm at x 0.336 m and the SDR tray 120 x 180 x 60 mm at x 0.195 m, both ahead of a keel bulkhead at x 0.416 m (the 26E's 0.371 m + 45 mm) with the main pack at x 0.590 m; acceptance: every face >= 5 mm from the inner skin and from its neighbour on the first article; bulkhead and pack stations within +/-5 mm; without the shift the well holds 2 strings with the tray. |
| **R-loft-LE-4** | Balance as packed (R-LE-CG): full-set CG 27.92% MAC, envelope 26.48%-29.00%, aft margin 13.65% (target 7%, gate 5%), forward 16.17% (limit 30%); acceptance: the first article's weighed most-aft CG <= 35.65% MAC (predicted 29.00%; the 6.65% MAC between them is the allowance for as-built mass and station scatter), no lead. |
| **R-loft-LE-5** | Ground line: the pod's lowest point is the belly at z -116.6 mm; the mast-gimbal pod touches at 3.49 deg of roll (3.86 on the chine), the wing tip at 5.85; acceptance: the pylon fuse (R-SD-LE-3) releases before the tip touches and the masts stow before touchdown; the propeller is parked horizontal on recovery or the bag stands >= 546 mm at contact (a prop stopped vertical is -217 mm at 327 mm). |
| **R-loft-LE-6** | OML (D5): the pod sections, wing, tail and booms are the 26E's: 64 frame sections and 19 meshes in out/; acceptance: first-article scan within 0 mm of the 26E's mould (the same 268.6 x 233.3 mm max section), the panel the only new surface on the belly. |

### 9. Assumed, not derived or cited

| Assumption | Replaced by |
|---|---|
| the SDR tray is 180 x 120 x 60 mm and stands upright | layer 1's item note for the core's enclosure; `pay`/`install` replace it with the drawing |
| the forward module is ONE box (layer 1's one row); split modules were tried first-fit only | a lower bound; a split with a shared enclosure would need `install`'s cell-block layout |
| the module's cell slots, slot height and wrap are the main module's (pitch, height, insulation + enclosure) | the same build at a smaller P; `lam`/`install` own the enclosure |
| the keel bulkhead and the main pack move together on the packer's grid; the airbag, avionics and canopy re-pack around the pack | the 26E's packer decides; `install` owns whether the keel can move |
| the closure panel's mass: the pod's shell 1.05 kg/m2 and ring-frame 0.12 kg/m figures (ASSUMED in the 26E loft), 8 fasteners at 4 g | layer 1's 0.1 m2 sandwich figure was a class estimate; `lam` lays the real panel |
| the panel is flat and flush because the belly is flat there (a property of the 26E's OML, not a choice) | if the pod is re-lofted (D5 says it is not) the panel becomes a patch and its relief is printed |
| k_adm = 100 nu / U at layer 1's cruise point on the station | Schlichting's criterion for a turbulent wall; the test on the first article is the answer |
| the crush block stays at the turret station (layer 1's recovery row keeps its share) | `rec` decides whether it stays now the ball is gone |
| the mast-gimbal pod is a sphere at layer 1's mass-row z and y; the wing tip is the loft's tip section | loft's stations; the ground is rigid and flat; the pod rolls about the belly line or its chine |
| the airbag's height at first contact is layer 2's stroke and at rest the 26E's residual (rec) | `rec` re-sizes the bag with no ball to clear |
| wing, booms, tails, masts and pylons keep the 26E's meshes and integrated areas (D5) | same meshes, same filters |
| numerical resolutions: panel grid 4 mm, land search step 0.5 mm, 72 angles, packer grid 5 mm | stated, not tuned |

### Files written by `fischer26ele_loft.py`

| File |
|---|
| `out/26ele_loft.obj` |
| `out/26ele_sections.dxf` |
| `out/26ele_ga_3view.svg` |
| `out/26ele_inboard.svg` |
| `out/26ele_station_offsets.txt` |

### Listing

```

================================================================================================
1. THE TURRET WELL, CLOSED
================================================================================================
  The 26E's ball rode proud through the belly: its chord circle on the belly line has radius
  130.3 mm (ball R 131.0 mm, centre 13.1 mm below the belly line), centred at x 0.220 m. Layer 2
  sized the panel on the full ball diameter (539.1 cm2); the aperture is 533.7 cm2.
  closure panel, flush                                         value  unit
  aperture radius on the belly line                          130.343  mm
  pod belly line z (the loft's flat belly)                  -116.637  mm
  OML relief inside the aperture vs the belly plane            0.000  mm
  panel surface / projected area (slope factor)                1.000  -
  panel centroid x                                             0.220  m
  panel centroid z                                          -116.637  mm
  bond land available, narrowest                              10.000  mm
    ... at angle from +x (aft) round the circle               85.000  deg
  bond land layer 2 / lam require                             15.000  mm
  share of the circle with less land than required            19.444  %
  bond area available (land capped at the required width)       117.045  cm2
  bond area layer 2 assumed (pi D x flange)                  123.465  cm2
  ultimate normal load on the aperture                        16.980  N
  bond shear at ultimate on the land available                 0.001  MPa
  bond margin of safety, land available                     6892.074  -
  admissible step k_adm = 100 nu / U at the station           91.979  um
    nu = mu/rho, 1,500 m MSL                                  16.460  mm2/s
    U = layer 1's cruise TAS                                  17.895  m/s
  The belly is flat across the whole aperture (relief 0.00 mm): the panel is a flat sandwich
  plate laid in the belly plane, flush by construction, with no step to price. The excrescence
  drag of a flush, sealed panel whose step is held under k_adm is 0.00000 (R-loft-LE-1); the
  26E's own seam and hatch allowance (0.00096 of CD0 at the station) is in the polar below. What
  is NOT as layer 2 drew it is the bond land: the pod's inner skin leaves 10.0 mm at 85 degrees
  against 15 mm (R-loft-LE-2); the bond margin is still +6892, so the land is a drawing fix, not
  a strength problem.

  panel mass build-up                                             kg
  skin patch (area x the pod's shell kg/m2)                    0.056
  ring frame (perimeter x the pod's frame kg/m)                0.098
  bond flange (land area x shell kg/m2)                        0.012
  fasteners (8 x 4 g, ASSUMED)                                 0.032
  panel total                                                  0.199
  layer 1's row (ASSUMED there)                                0.250

================================================================================================
2. WETTED AREAS ON THE CLOSED MESHES, AND THE DRAG POLAR RE-RUN
================================================================================================
  component                      26E mesh m2  26E-LE mesh m2    delta m2    layer 1 handbook m2
  wing                                8.9967          8.9967     +0.0000                 9.1492
  pod                                 1.9808          2.1157     +0.1349                 1.8408
  booms (2)                           0.6202          0.6202     +0.0000                 0.6464
  h-tail                              1.2036          1.2036     +0.0000                 1.2104
  fins (2)                            1.1714          1.1714     +0.0000                 1.1773
  Starlink fairing                    0.2370          0.0000     -0.2370                      -
  dome                                0.0325          0.0325     +0.0000                      -
  total                              14.2421         14.1401     -0.1020
  The pod gains 0.135 m2: the ball's hole (0.053 m2) is belly again, and the crown under the
  Starlink fairing is exposed; the fairing itself (0.237 m2) is gone. The 26E's pod area is
  reproduced to the last digit by this file's filter with the 26E's own hidden bodies (1.980813
  vs 1.980813 m2).

  drag polar at the station: V 17.90 m/s TAS, rho 1.0581 kg/m3, mu 17.416 uPa s
                                                       CD0
  layer 1: pd.drag_polar (handbook areas)          0.02304
  26E-LE: closed-well mesh areas (this file)       0.02306
  difference, this file - layer 1                 +0.00002   (+0.09%)
  the 26E configuration, same point (turret+Starlink)     0.02635
  excrescence added for the panel                  0.00000

  CD0 part                                     layer 1   this file       delta
  wing                                         0.01048     0.01030    -0.00017
  pod                                          0.00158     0.00182    +0.00024
  booms (2)                                    0.00063     0.00061    -0.00003
  h-tail                                       0.00168     0.00167    -0.00001
  fins (2)                                     0.00157     0.00156    -0.00001
  mast gimbals (2)                             0.00529     0.00529    +0.00000
  dome mast                                    0.00054     0.00054    +0.00000
  motor cooling + pusher inflow                0.00032     0.00032    +0.00000
  protuberances, seams, hatches                0.00096     0.00096    +0.00000

  On-station time, EMCON-2, ISA: layer 1 3.9238 h; mesh polar 3.9222 h (-0.09 min); cruise power
  1057.5 -> 1057.8 W.

================================================================================================
3. THE NOSE RE-PACKED: WHAT THE WELL HOLDS
================================================================================================
  Layer 1 hung 4 forward strings (48 cells, 3.42 kg, 940 Wh) and the 0.85 kg SDR core in the
  vacated nose and ASSUMED room for 8 strings. Packed with the 26E's packer: cell slot 22.6 x
  22.6 x 76.4 mm, wrap 8.0 mm on every face, tray 180 x 120 x 60 mm upright (ASSUMED), clearance
  5 mm, the well ending at the keel bulkhead x 0.371 m. The module-and-tray pair is searched
  exhaustively on the 5 mm grid.

  capacity of the unmoved well (one module)                        strings
  with the SDR tray, tray upright                                        2
  with the SDR tray, tray free to lie on any face                        2
  with NO tray (the tray displaced out of the well)                      3
  layer 1 ASSUMED (pd.NOSE_P_MAX_VOLUME)                                 8
  layer 1 ADOPTED (pd.DP_NOSE)                                           4
  Split modules, first-fit (a lower bound, not a proof): 2+2: tray-first no, modules-first no,
  3+1: tray-first no, modules-first no, 2+1+1: tray-first no, modules-first no, 1+1+1+1:
  tray-first no, modules-first no.

  option                                         fits dP  shift  SM aft    MTOW     Wh    t h
  layer 1 as drawn: 4 strings + tray, bulkhead unmoved
                                                   NO  4    0mm       -       -      -      -
      does not fit: forward pack module, 4 strings (48 cells, no position leaves room for the
      tray)
  layer 1's 4 strings + tray, keel bulkhead and main pack aft 45 mm
                                                  yes  4   45mm  13.65%   61.41   5170  3.924
  most strings the unmoved well holds WITH the tray: 2
                                                  yes  2    0mm  10.95%   59.43   4700  3.692
  most strings the unmoved well holds with NO tray: 3
                                                   NO  3    0mm  13.78%   60.42   4935  3.810
      does not fit: SDR tray (1.30 L, no room: the modules take the well)
  balance-only: 1 string + tray, bulkhead unmoved
                                                  yes  1    0mm   8.36%   58.44   4465  3.567
  Layer 1's set does not fit the well as drawn: forward pack module, 4 strings. The least change
  that keeps layer 1's aircraft is the smallest keel-bulkhead-and-pack shift on the packer's
  grid that holds layer 1's strings and the tray: the keel bulkhead (the well's aft end) and the
  main pack move aft 45 mm, 4 forward strings, mass and energy unchanged. One step less (40 mm)
  does not fit. Balance alone needs only 1 string (layer 1's R-LE-CG); the rest of layer 1's
  strings are energy fill and are what the shift buys.

  adopted packing: box envelopes                    x0 m    x1 m     W m    z0 m    z1 m      kg
  forward pack module                              0.260   0.412   0.169  -0.094   0.013    3.42
  SDR tray                                         0.135   0.255   0.180  -0.108  -0.048    0.85
  battery pack module                              0.424   0.756   0.197  -0.084   0.084   15.39
  landing airbag (stowed) + blower                 0.764   1.006   0.182  -0.090  -0.022    0.00
  avionics tray (Jetson, FC, GNSS, air data)       0.820   0.960   0.110   0.044   0.104    0.00
  ESC + heatsink                                   2.597   2.682   0.047  -0.065  -0.025    0.00
  recovery canopy + pilot + bag                    2.172   2.614   0.261  -0.113   0.113    0.00
  Forward module: 6 x 2 x 4 cell slots, cell axis along y, 0 spare slots; box 151.6 x 168.8 x
  106.4 mm (NOSE_MODULE_BOX). SDR tray (TRAY_BOX): 120 x 180 x 60 mm at x 0.195 m, z -77.6 mm.
  Keel bulkhead x 0.416 m (26E 0.371); main pack x 0.590 m (26E 0.545); items not fitted as
  packed: 0.

================================================================================================
4. AS-PACKED STATIONS AGAINST LAYER 1'S ARMS, AND THE CG
================================================================================================
  item                     x layer 1  x packed    dx mm  z layer 1  z packed    dz mm
  forward pack module          0.240     0.336    +95.8     -0.140    -0.041    +99.3
  SDR tray                     0.200     0.195     -5.0     -0.100    -0.078    +22.4
  closure panel                0.220     0.220     +0.0     -0.160    -0.117    +43.4
  main pack                    0.545     0.590    +45.0     -0.020     0.000    +20.0
  avionics                     0.890     0.890     +0.0      0.060     0.074    +13.8
  dorsal dome mast             2.692     2.692     +0.0      0.160     0.154     -5.7
  pod shell centroid           1.380     1.392    +12.4      0.000    -0.008     -8.4

  mass row, stations moved                  kg    x l1  x pack   dx mm    z l1  z pack   dz mm
  fuselage pod                            5.16   1.380   1.392   +12.4   0.000  -0.008    -8.4
  tail booms + empennage                  5.52   3.393   3.393    +0.0   0.100   0.187   +86.8
  motor + ESC + propeller + mount         2.30   2.770   2.758   -11.3   0.020   0.014    -5.7
  battery pack, as built                 15.39   0.545   0.590   +45.0  -0.020   0.000   +20.0
  dorsal dome mast                        0.30   2.692   2.692    +0.0   0.160   0.154    -5.7
  avionics (Jetson, FC, GNSS, air data)   0.45   0.890   0.890    +0.0   0.060   0.074   +13.8
  catapult shoe                           0.25   1.421   1.421    +0.0  -0.120  -0.104   +16.1
  heaters (pitot, gimbal hold)            0.14   0.545   0.590   +45.0   0.000   0.020   +20.0
  pack mounting + crash retention         0.46   0.545   0.590   +45.0  -0.050  -0.030   +20.0
  forward pack module (balance strings)   3.42   0.240   0.336   +95.8  -0.140  -0.041   +99.3
  EW SDR core + power conditioning        0.85   0.200   0.195    -5.0  -0.100  -0.078   +22.4
  turret-well closure panel               0.25   0.220   0.220    +0.0  -0.160  -0.117   +43.4
  cluster coax + CAN + PA feed (harness   0.45   0.887   0.885    -2.5   0.000   0.000    +0.0
  recovery system (canopy, bag, airbag)   7.03   2.168   2.173    +4.2   0.079  -0.008   -87.5
  Layer 1's forward-module (z -140 mm), SDR-core (z -100 mm) and closure-panel (z -160 mm)
  stations sit below the belly line at z -116.6 mm: those items cannot be where layer 1 put
  them.

  fit                                                 kg  CG l1 arms  CG packed   dx mm
  full EW set: core, 2 mast gimbals, DOM           61.41      25.28%     27.92%   +18.1
  masts removed (workshop swap), DOM on            60.06      24.73%     27.42%   +18.5
  DOM removed, masts on                            61.07      24.35%     27.00%   +18.2
  masts and DOM removed (transit fit)              59.72      23.77%     26.48%   +18.6
  bare frame: core, masts and DOM all removed      58.76      26.24%     29.00%   +18.9
  Full-set CG x: layer 1 1.4734 m (this file on layer 1's arms 1.4734); packed 1.4915 m; height
  +46.4 mm. Static margin aft: layer 1 16.41%; packed 13.65% (target 7%, gate 5%); forward
  16.17% (limit 30%); lead needed: 0.00 kg.

  MASS DELTAS vs layer-1 rows   basis (pd.MASS_BASIS)            kg l1  kg here   delta
  turret-well closure panel     layer-1 estimate (this file)     0.250    0.199  -0.051
      panel area, ring frame, bond land and fasteners from the pod's own areal figures
  fuselage pod                  26E build-up (cited)             5.163    3.351  -1.812
      the loft's shell + frames + fillet against the 26E's length rule (the 26E's own
      discrepancy, inherited)
  Neither delta is adopted into pd.MTOW here (layer 1's closure stands, `mass` composes). If
  both were: MTOW 59.55 kg (-1.86), CG 28.52% MAC, aft margin 12.98%.

  Tray as a load path (replaces sd's arms): x_tray 0.308 m (sd 0.232); cantilever from the keel
  bulkhead 108 mm (sd 139); down-crash root moment 31 Nm (sd 39); forward-crash offset 18 mm ->
  10 Nm (sd 46).

================================================================================================
5. THE GROUND LINE (the belly is the lowest point)
================================================================================================
  The 26E's lowest point was the proud ball: z -261 mm. Without it the pod's lowest point is the
  flat belly, z -116.6 mm; layer 2 drew it at -132.7 mm (the equivalent-diameter radius, not the
  loft's belly), -16.1 mm lower than the loft has it. The mast-gimbal pod's bottom is at z -25.0
  mm (layer 2: -25.0); a mast pointing straight down reaches z -325 mm, below the belly.

  roll to first ground strike, deg              layer 2 (sd)   this file  chine pivot
  mast-gimbal pod (pylon at y 1.50 m)                   4.10        3.49         3.86
  wing tip                                              6.53        5.85         6.11
  the 26E (ball): mast-gimbal pod                       9.52
  'This file' pivots the ground plane on the centre line at the loft's belly, a mast-pod sphere
  (radius 35 mm) against the plane (the conservative bound); 'chine pivot' lets the plane rest
  on the pod's own section hull, whose widest low edge is the belly's chine at y 0.145 m, which
  takes the weight and buys 0.37 degrees. The pod still touches first, before the wing tip.

  heights above the ground plane (bag bottom), m: first contact (bag 0.327 m, nose up 8 deg) /
  at rest (bag 0.050 m)
  prop blade stopped vertical, tip                 -0.217   -0.220
  prop blade parked horizontal (hub radius)         0.125    0.126
  pod tail cone, bottom                             0.119    0.107
  boom tail end, bottom                             0.187    0.328
  mast tip, pointing down                           0.021   -0.158
  mast pod, masts horizontal                        0.318    0.142
  closure panel, flush with the belly               0.416    0.050
  catapult shoe                                     0.249    0.050
  A prop stopped vertical is 217 mm INTO the ground at first contact (the 26E: +71 mm, because
  its bag stood tall to hold the ball clear); it clears only if the bag is 546 mm at contact or
  the blades are parked horizontal (R-loft-LE-5). The flush panel itself is 416 mm above the
  ground at contact (the 26E's ball bottom: 561 mm).

================================================================================================
6. FILES WRITTEN under out/
================================================================================================
  out/26ele_loft.obj                   708,335 bytes
  out/26ele_sections.dxf               239,292 bytes
  out/26ele_ga_3view.svg                18,879 bytes
  out/26ele_inboard.svg                 16,370 bytes
  out/26ele_station_offsets.txt         11,736 bytes
  19 closed components, 23,160 triangles, Euler sum 38 (2 per component = 38); wing area from
  the sections 4.4500 m2 (pd26e.S_REF 4.4500)

================================================================================================
7. DELTA AGAINST THE 26E — 26E live from fischer26e_loft, 26E-LE this file, cause
================================================================================================
  quantity                                    26E (frozen)      26E-LE      delta
  wetted area, total mesh, m^2                      14.242      14.140     -0.102
      cause: ball hole closed (+), Starlink fairing out (-)
  wetted area, pod, m^2                              1.981       2.116     +0.135
      cause: hole + crown under the fairing exposed
  CD0 at each design point                         0.02666     0.02306   -0.00360
      cause: turret, Starlink out; station density
  CD0 mesh minus handbook, dCD0                   -0.00011     0.00002   +0.00013
      cause: mesh areas vs layer 1's polar
  on-station change from the mesh polar, h          0.0048     -0.0015    -0.0063
      cause: same, in hours
  CG full set as packed, % MAC                      24.40%      27.92%     +3.52%
      cause: strings fwd, pack and bulkhead aft
  CG aft limit as packed, % MAC                     35.64%      29.00%     -6.64%
      cause: most-aft fit, as packed
  static margin aft as packed, % MAC                 7.05%      13.65%     +6.60%
      cause: R-LE-CG strings; the shift costs some
  pod max section, equivalent d, mm                265.457     265.457     +0.000
      cause: D5: the 26E's OML
  pod max section, width, mm                       268.552     268.552     +0.000
      cause: D5: the 26E's OML
  pod max section, height, mm                      233.274     233.274     +0.000
      cause: D5: the 26E's OML
  lowest point of the pod, z mm                   -260.737    -116.637   +144.100
      cause: ball gone: the belly
  roll to mast-pod strike, deg                       9.523       3.491     -6.032
      cause: belly is the low point
  items not fitted, layer 1's set                        0           1         +1
      cause: 4 strings + tray: no room
  items not fitted, as packed                            0           0         +0
      cause: after the bulkhead shift
  forward strings housed in the nose                     0           4         +4
      cause: layer 1's module, packed
  keel bulkhead station, m                           0.371       0.416     +0.045
      cause: moved aft to open the well
  main pack station, m                               0.545       0.590     +0.045
      cause: moves with the bulkhead
  closed components, count                              20          19         -1
      cause: turret, Starlink out; panel in

================================================================================================
8. REQUIREMENTS (R-loft-LE-n) — each carries its acceptance number
================================================================================================
  R-loft-LE-1: Closure panel flush and sealed (R-LE-PANEL): the belly is flat across the
  aperture (relief 0.00 mm), so the panel is a flat sandwich plate in the belly plane; its outer
  face meets the adjacent OML with a step <= k_adm = 92 um (Schlichting 100 nu/U at 1500 m MSL,
  17.9 m/s) and a sealed gap, checked at 8 equally spaced stations round the circle on the first
  article; excrescence CD0 added 0.00000. Over k_adm the panel carries an excrescence this file
  does not price.

  R-loft-LE-2: Bond land: the pod structure leaves 10.0 mm of land at 85 deg round the aperture
  against the 15 mm layer 2 assumes (19% of the circle is short); the panel's flange is drawn to
  the land available (>= 10 mm everywhere) with an inner doubler where more is wanted;
  acceptance: bond shear <= 10 MPa design on 117.0 cm2 (margin +6892).

  R-loft-LE-3: Volume (R-LE-VOL): the forward module (4 strings, 48 cells) is one box 152 x 169
  x 106 mm at x 0.336 m and the SDR tray 120 x 180 x 60 mm at x 0.195 m, both ahead of a keel
  bulkhead at x 0.416 m (the 26E's 0.371 m + 45 mm) with the main pack at x 0.590 m; acceptance:
  every face >= 5 mm from the inner skin and from its neighbour on the first article; bulkhead
  and pack stations within +/-5 mm; without the shift the well holds 2 strings with the tray.

  R-loft-LE-4: Balance as packed (R-LE-CG): full-set CG 27.92% MAC, envelope 26.48%-29.00%, aft
  margin 13.65% (target 7%, gate 5%), forward 16.17% (limit 30%); acceptance: the first
  article's weighed most-aft CG <= 35.65% MAC (predicted 29.00%; the 6.65% MAC between them is
  the allowance for as-built mass and station scatter), no lead.

  R-loft-LE-5: Ground line: the pod's lowest point is the belly at z -116.6 mm; the mast-gimbal
  pod touches at 3.49 deg of roll (3.86 on the chine), the wing tip at 5.85; acceptance: the
  pylon fuse (R-SD-LE-3) releases before the tip touches and the masts stow before touchdown;
  the propeller is parked horizontal on recovery or the bag stands >= 546 mm at contact (a prop
  stopped vertical is -217 mm at 327 mm).

  R-loft-LE-6: OML (D5): the pod sections, wing, tail and booms are the 26E's: 64 frame sections
  and 19 meshes in out/; acceptance: first-article scan within 0 mm of the 26E's mould (the same
  268.6 x 233.3 mm max section), the panel the only new surface on the belly.


================================================================================================
9. PARENT-API FINDING — where the 26E's function binds what the derivative changes
================================================================================================
  1. fischer26e_loft.py: pack_pod(pod, x_pack) — binds: hard-wires turret_box(pod) as the one
  reserved item and takes no item list.
      What this file did: called as it is under Patched(loft26e, turret_box=...) returning the
      union of the module and the tray; the real boxes replace it.
  2. fischer26e_loft.py: rows_as_packed(lay, **kw) — binds: calls the 26E's pd.mass_items
  (gimbal and Starlink rows, no module, core or panel).
      What this file did: rows_le(): layer 1's pd.mass_items with each moved row replaced by
      name; at layer 1's arms it reproduces pd.statement.
  3. fischer26e_loft.py: wetted_areas() — binds: reads the module's MESH / POD globals and masks
  the turret and the Starlink fairing.
      What this file did: pod_wetted(): the same centroid filter on the same pod mesh with this
      aircraft's hidden bodies; reproduces the 26E's pod area.
  4. fischer26e_loft.py: ground_heights(...) — binds: reads LAYOUT['gimbal_z'] (the ball) with
  no argument to leave it out.
      What this file did: ground_heights_le(): the same low-point list and geometry, the ball
      replaced by the flush panel.
  5. fischer26e_loft.py: build_all_meshes / write_outputs / dxf_text / offsets_text / svg_* —
  binds: bind MESHES, BOXES, LAYOUT, FRAMES, the turret and Starlink bodies and '26E' titles.
      What this file did: the 26E's component meshes reused by name, the dome and panel built
      here, writers re-drawn on the 26E's helpers.

================================================================================================
10. UPSTREAM FINDING — numbers layers 1-2 publish that the loft contradicts
================================================================================================
  file                symbol                   layers 1-2    this file
  fischer26ele_pd.py  NOSE_P_MAX_VOLUME            8.0000       2.0000
      corrected as: the unmoved well holds 2 strings with the tray (3 alone); 4 needs the 45 mm
      shift
  fischer26ele_pd.py  X_NOSE_MODULE                0.2400       0.3358
      corrected as: as packed (m aft of nose)
  fischer26ele_pd.py  Z_NOSE_MODULE               -0.1400      -0.0407
      corrected as: as packed (m); layer 1's z is below the belly
  fischer26ele_pd.py  X_SDR_CORE                   0.2000       0.1950
      corrected as: as packed (m)
  fischer26ele_pd.py  Z_SDR_CORE                  -0.1000      -0.0776
      corrected as: as packed (m); layer 1's z puts the tray through the belly
  fischer26ele_pd.py  Z_WELL_CLOSURE              -0.1600      -0.1166
      corrected as: the panel IS the belly (m)
  fischer26ele_pd.py  M_WELL_CLOSURE               0.2500       0.1986
      corrected as: kg, built up; basis 'layer-1 estimate' replaced
  fischer26ele_pd.py  X_CG                         1.4734       1.4915
      corrected as: m, full set, as packed (layer 1's arms are not reachable)
  fischer26ele_pd.py  SM_AFT                       0.1641       0.1365
      corrected as: aft static margin as packed
  fischer26ele_sd.py  Z_BELLY                     -0.1327      -0.1166
      corrected as: m: the loft's flat belly, not the equivalent-diameter radius
  fischer26ele_sd.py  ROLL_STRIKE_POD_LE           4.1042       3.4913
      corrected as: deg, centre-line pivot on the drawn belly
  fischer26ele_sd.py  ROLL_STRIKE_TIP_LE           6.5314       5.8461
      corrected as: deg, the wing's own tip section
  fischer26ele_sd.py  PANEL_FLANGE_MM             15.0000      10.0000
      corrected as: mm of land the pod leaves, narrowest
  fischer26ele_sd.py  A_PANEL_APERTURE             0.0539       0.0534
      corrected as: m2: the chord circle on the belly, not the ball's disc
  fischer26ele_sd.py  MS_PANEL_BOND             7197.4487    6892.0739
      corrected as: on the land available and this aperture
  fischer26ele_sd.py  X_KEEL_BULKHEAD              0.3710       0.4160
      corrected as: m: the bulkhead moves aft to open the well
  fischer26ele_sd.py  TRAY_ARM                     0.1390       0.1082
      corrected as: m: cantilever as packed
  fischer26ele_sd.py  M_TRAY_ROOT_DOWN            39.2875      30.5967
      corrected as: Nm at the bulkhead, down crash
  Layer 1 and layer 2 are frozen: nothing above is edited; `mass` and the layer-2 owners take
  the corrected figures from the exported symbols named in the module's header.

  selfcheck: 62 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * the SDR tray is 180 x 120 x 60 mm and stands upright
      layer 1's item note for the core's enclosure; `pay`/`install` replace it with the drawing
  * the forward module is ONE box (layer 1's one row); split modules were tried first-fit only
      a lower bound; a split with a shared enclosure would need `install`'s cell-block layout
  * the module's cell slots, slot height and wrap are the main module's (pitch, height,
  insulation + enclosure)
      the same build at a smaller P; `lam`/`install` own the enclosure
  * the keel bulkhead and the main pack move together on the packer's grid; the airbag, avionics
  and canopy re-pack around the pack
      the 26E's packer decides; `install` owns whether the keel can move
  * the closure panel's mass: the pod's shell 1.05 kg/m2 and ring-frame 0.12 kg/m figures
  (ASSUMED in the 26E loft), 8 fasteners at 4 g
      layer 1's 0.1 m2 sandwich figure was a class estimate; `lam` lays the real panel
  * the panel is flat and flush because the belly is flat there (a property of the 26E's OML,
  not a choice)
      if the pod is re-lofted (D5 says it is not) the panel becomes a patch and its relief is
      printed
  * k_adm = 100 nu / U at layer 1's cruise point on the station
      Schlichting's criterion for a turbulent wall; the test on the first article is the answer
  * the crush block stays at the turret station (layer 1's recovery row keeps its share)
      `rec` decides whether it stays now the ball is gone
  * the mast-gimbal pod is a sphere at layer 1's mass-row z and y; the wing tip is the loft's
  tip section
      loft's stations; the ground is rigid and flat; the pod rolls about the belly line or its
      chine
  * the airbag's height at first contact is layer 2's stroke and at rest the 26E's residual
  (rec)
      `rec` re-sizes the bag with no ball to clear
  * wing, booms, tails, masts and pylons keep the 26E's meshes and integrated areas (D5)
      same meshes, same filters
  * numerical resolutions: panel grid 4 mm, land search step 0.5 mm, 72 angles, packer grid 5 mm
      stated, not tuned

================================================================================================
NOT IN THIS LAYER — the next ones
================================================================================================
  `lam` lays the panel, the tray's sled and the bulkhead's shift; `install` re-checks the
  forward module's cell block and the keel; `rec` re-sizes the airbag and decides the
  propeller's parked position; `mass` composes the moved rows. The SDR core's contents, the
  masts and everything they radiate are the integrator's (D7); `pay` carries them as mass, a box
  and a station.
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
