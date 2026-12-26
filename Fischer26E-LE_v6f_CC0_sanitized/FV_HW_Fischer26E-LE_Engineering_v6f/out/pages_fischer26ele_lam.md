<a id="fischer26ele-lam"></a>
<!-- page: /chapters/fischer26ele-laminates.html | slug: fischer26ele-laminates -->

```yaml
id: "F.LE-LAM"
title: Fischer 26E-LE — Laminates (the frozen schedules at the EW loads, and the four new parts)
cluster: FISCHER26
source: /chapters/fischer26ele-laminates.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.E-LAM"]
related: ["F.7LE", "F.7A", "F.BLE"]
influences: ["F.LE-SD", "F.7A", "F.BLE"]
status: reference
trl: 2
```

## Fischer 26E-LE — Laminates (the frozen schedules at the EW loads, and the four new parts)

*Source page:* `/chapters/fischer26ele-laminates.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-LAM

*Summary:* The 26E's laminate schedules (`fischer26e_lam.py`) held as laid and checked at layer 2's EW-fit loads, region by region, with no re-sizing; the four new ply-built parts (turret-well closure panel, forward-tray hangers with a keel-bulkhead doubler, pylon ground-strike fuse, DOM doubler) built on lam26e's laminae and allowables; the solar-soak margin to the resin's operating limit; the coupon delta; and the mass of each new part against the layer-1 row it replaces. Computed by `fischer26ele_lam.py`; this page is generated from it.

> **KEY TAKEAWAY:** **Nothing frozen is re-laid**: the least reserve factor over the wing, pod, tail, root lug, keel and hardpoint is **1.001** ('wing web front, strength+buckling, least over zones') against the 26E's 1.003, at the governing fit's 2,229 Nm. The four new parts close, with the least reserve factor among them 1.07 ('hanger bend'), and **one finding changes the aircraft**: the forward tray cannot hang where layer 2 put it. Layer 2 assumed a gimbal bulkhead at x 0.371 m (139 mm arm); the frame lam26e actually laid is the pack-forward retention disc at x 0.4825 m (250 mm arm), and that disc, loaded by the pack's crash case and the tray's bolt row together, is at face RF 0.98 and core-shear RF 0.54: it does not close. The keel-bulkhead doubler (12 mm of added PMI core, 0 added face plies, 0.089 kg) restores 2.35 / 1.29. The pylon fuse cannot be a necked tension bolt (it discriminates 0.95, below 1: the strike load reaches the bolts below the flight load on them); it is a directional spigot adapter with a 0.42 mm 6061-T6 pin in double shear, releasing at 57.4 N, whose 3-sigma band 48.3-66.4 N sits inside 40.1-80.2 N and above the 20.2 N flight ultimate. The new parts weigh **0.375 kg** against 0.334 kg carried by the layer-1 rows they replace (+0.041 kg net). The closure panel's flange is laid against lam26e's 8.15 MPa soaked adhesive, not layer 2's 10 MPa. TRL 2: nothing here has been tested; every element test is a requirement.

### 1. The frozen laminates at the EW-fit loads

Layer 2's governing wing fit ('masts removed (workshop swap), DOM on', 60.06 kg) puts 2,229.5 Nm and 1,512.0 N at the root against the 26E's 2,221.3 Nm. lam26e's schedule is held; every reserve factor is allowable over stress at ultimate. The region table covers 100.0000% of the 4.450 m² wing.

| Zone | Item | RF 26E | RF 26E-LE | Ratio |
|---|---|---:|---:|---:|
| root | cap, strength | 1.84 | 1.84 | 0.9981 |
| root | web front, strength+buckling | 1.01 | 1.00 | 0.9946 |
| root | web rear, strength+buckling | 3.42 | 3.43 | 1.0026 |
| root | box skin, buckling between ribs | 1.39 | 1.39 | 0.9983 |
| root | nose skin, buckling between ribs | 1.92 | 1.91 | 0.9963 |
| root | aft skin, buckling between ribs | 2.05 | 2.04 | 0.9963 |
| inner | cap, strength | 1.62 | 1.66 | 1.0214 |
| inner | web front, strength+buckling | 1.00 | 1.02 | 1.0209 |
| inner | web rear, strength+buckling | 5.10 | 5.11 | 1.0026 |
| inner | box skin, buckling between ribs | 1.72 | 1.72 | 0.9999 |
| inner | nose skin, buckling between ribs | 2.17 | 2.17 | 0.9990 |
| inner | aft skin, buckling between ribs | 2.37 | 2.37 | 0.9990 |
| mid | cap, strength | 2.28 | 2.33 | 1.0236 |
| mid | web front, strength+buckling | 1.21 | 1.23 | 1.0208 |
| mid | web rear, strength+buckling | 10.70 | 10.72 | 1.0026 |
| mid | box skin, buckling between ribs | 2.92 | 2.97 | 1.0195 |
| mid | nose skin, buckling between ribs | 3.28 | 3.35 | 1.0236 |
| mid | aft skin, buckling between ribs | 3.87 | 3.96 | 1.0236 |
| aileron | cap, strength | 3.39 | 3.47 | 1.0236 |
| aileron | web front, strength+buckling | 1.64 | 1.67 | 1.0207 |
| aileron | web rear, strength+buckling | 14.06 | 14.10 | 1.0026 |
| aileron | box skin, buckling between ribs | 1.16 | 1.18 | 1.0205 |
| aileron | nose skin, buckling between ribs | 5.61 | 5.74 | 1.0236 |
| aileron | aft skin, buckling between ribs | 4.80 | 4.92 | 1.0236 |

| Zone | Region | x/c | Area m² | RF 26E | RF 26E-LE |
|---|---|---|---:|---:|---:|
| root | nose | 0.00-0.15 | 0.0920 | 1.92 | 1.91 |
| root | box | 0.15-0.55 | 0.2453 | 1.39 | 1.39 |
| root | aft to TE | 0.55-1.00 | 0.2760 | 2.05 | 2.04 |
| inner | nose | 0.00-0.15 | 0.1107 | 2.17 | 2.17 |
| inner | box | 0.15-0.55 | 0.2951 | 1.72 | 1.72 |
| inner | aft to TE | 0.55-1.00 | 0.3320 | 2.37 | 2.37 |
| mid | nose | 0.00-0.15 | 0.0271 | 3.28 | 3.35 |
| mid | box | 0.15-0.55 | 0.0722 | 2.92 | 2.97 |
| mid | aft to TE | 0.55-1.00 | 0.0813 | 3.87 | 3.96 |
| aileron | nose | 0.00-0.15 | 0.1040 | 5.61 | 5.74 |
| aileron | box | 0.15-0.55 | 0.2773 | 1.16 | 1.18 |
| aileron | aft (fixed) | 0.55-0.75 | 0.1387 | 4.80 | 4.92 |
| aileron | aileron | 0.75-1.00 | 0.1733 | min gauge | min gauge |

### 2. The new parts

**Closure panel** (1+1 plies QI on 3 mm PMI, 0.1134 kg): ultimate pressure 318 Pa, fastener 2.1 N, crush-block slap 283 N, bond flange 15 mm laid against 6.88 mm required; flush to the OML within 0.83 mm (admissible roughness K_ADM 1.653 mm at cruise); least RF 1.08 (core_slap).

**Forward-tray hangers and the keel-bulkhead doubler**: 4 x M5 on 100 x 80 mm, 16-ply hangers, 4-ply pads, 250 mm arm at x 0.4825 m; governing case 'airbag landing, pack g x factor' at 590 N tension and 94 N shear per bolt.

| Case (ultimate) | T per bolt, N | V per bolt, N |
|---|---:|---:|
| USAR.561 forward crash | 431.3 | 0.0 |
| USAR.561 down crash | 442.6 | 70.7 |
| USAR.561 side crash | 118.0 | 23.6 |
| airbag landing, pack g x factor | 590.1 | 94.2 |

**Pylon fuse** (R-SD-LE-3): spigot-and-socket adapter, transverse breakaway pin in double shear, release upward only; downward, drag, side and slew load on the shoulder and flats. Pin 0.42 mm, nominal release 57.4 N, scatter 5.2% (1 sigma), band 48.3-66.4 N in 40.1-80.2 N; flight upward ultimate 20.2 N (margin +1.40). The necked-bolt alternative: strike load at the first-contact lower bound 15.4 N per bolt against 16.3 N flight, ratio 0.95.

**DOM doubler** (R-SD-LE-4): 4-ply QI pad of 64 mm under each of 4 x M4 on the pod's real 0.49 mm face (layer 2 read 2 mm); pull-through RF 29.5, bearing RF 75, 22.8 g.

### 3. The solar soak

Tray, panel and pads at 72.4 C (dark finish 102.6 C); margin to each resin's operating limit:

| Resin | Margin, K |
|---|---:|
| design resin (dry Tg 120 C) | +76.7 |
| family resin, post-cured | +45.6 |
| family resin, room cure | +19.0 |

The design resin holds by +4.3 K; `install` keeps the tray laminate at or below 76.7 C.

### 4. The coupon delta

5 element tests, 84 specimens added to lam26e's 19 types / 426: total 24 types / 510 specimens.

| Test | Method | Conditions | Each | Total |
|---|---|---|---:|---:|
| breakaway-pin double-shear release | element test (ASTM B565 method) | -40 C, RTD, +50 C | 18 | 54 |
| pylon drop test at first contact | element test | RTD | 3 | 3 |
| closure-panel proof and slap patch | element test | RTD, ETW soak | 6 | 12 |
| hanger + doubler bolted joint | element test | ETW soak | 3 | 3 |
| DOM insert pull-through | element test (sandwich insert pull-out) | RTD, ETW soak | 6 | 12 |

### 5. Mass against the layer-1 rows

| New part | kg | pd.MASS_ITEMS row | Row kg | Delta kg | pd.MASS_BASIS |
|---|---:|---|---:|---:|---|
| closure panel (disc, frame, bond, fasteners, paint) | 0.1134 | turret-well closure panel | 0.2500 | -0.1366 | layer-1 estimate (this file) |
| forward-tray hangers + bulkhead doubler pads | 0.2003 | pack mounting + crash retention | 0.0842 | +0.1161 | 26E build-up (cited) |
| pylon fuse adapters (2): spigot, socket, plate, pin | 0.0390 | mast gimbals (2) | 0.0000 | +0.0390 | 26E build-up (cited) |
| DOM doubler pads (4) | 0.0228 | dorsal dome mast | 0.0000 | +0.0228 | 26E build-up (cited) |

### 6. Delta against the 26E

| Quantity | 26E (frozen, live) | 26E-LE | Delta | Cause |
|---|---:|---:|---:|---|
| wing structure row, kg | 15.249 | 15.249 | +0.000 | common part: zero |
| fuselage pod row, kg | 5.055 | 5.055 | +0.000 | common part: zero |
| tail booms + empennage row, kg | 5.527 | 5.527 | +0.000 | common part: zero |
| pack keel + floor, kg | 0.206 | 0.206 | +0.000 | common part: zero |
| closure panel, kg | 0.000 | 0.113 | +0.113 | NEW (26E: turret, no panel) |
| forward-tray hangers + pads, kg | 0.000 | 0.200 | +0.200 | NEW |
| pylon fuse adapters (2), kg | 0.000 | 0.039 | +0.039 | NEW |
| DOM doubler pads, kg | 0.000 | 0.023 | +0.023 | NEW |
| new parts total, kg | 0.000 | 0.375 | +0.375 | layer 3 adds |
| least RF, frozen laminates | 1.003 | 1.001 | -0.002 | load: wing web front, streng |
| wing cap RF, least over zones | 1.621 | 1.655 | +0.035 | governing fit |
| wing skin RF, least (box/nose/aft) | 1.156 | 1.180 | +0.024 | min gauge dominates |
| root lug bearing RF / factor | 1.115 | 1.111 | -0.004 | cap load, same lug |
| keel cap RF | 2.453 | 2.465 | +0.013 | 10 g down, corner shoe |
| pack-fwd bulkhead face RF | 1.906 | 2.353 | +0.447 | tray hung, doubler laid |
| pack-fwd bulkhead core shear RF | 1.118 | 1.294 | +0.175 | tray hung, doubler laid |
| pack-fwd bulkhead PMI core, mm | 8.000 | 20.000 | +12.000 | keel-bulkhead doubler |
| bulkhead-to-shell bond overlap, mm | 9.127 | 9.419 | +0.292 | tray axial + moment |
| pod shell RF | 1.134 | 1.152 | +0.018 | pd weight statement |
| tail RF, least (h-tail, fin) | 1.158 | 1.160 | +0.002 | V_Cmax, mass |
| tray laminate temp margin to MOL, K | 4.314 | 4.314 | +0.000 | same soak, same resin |
| coupon types, count | 19.000 | 24.000 | +5.000 | new elements |
| coupon specimens, count | 426.000 | 510.000 | +84.000 | new elements |

### 7. Parent-API findings

| File | Function | What it binds | What was done |
|---|---|---|---|
| `fischer26e_lam.py` | `torque_ult / q_torsion / T_ULT` | bind the 26E's V_D and the 26E's mass in spanwise_loads | torque_ult_at(): the same construction with V_D and m passed in; reproduces T_ULT at the 26E's inputs |
| `fischer26e_lam.py` | `skin_strain` | reads the module-level MO_ULT (the 26E's moment) by interpolation | box_strain_at(): the same EI with the moment passed in; the laid caps and skins held |
| `fischer26e_lam.py` | `root_fitting` | reads MO_ULT[0] and re-sizes the pad | root_lug_rfs(): the laid pad at a passed-in cap load |
| `fischer26e_lam.py` | `keel_design` | reads P_PACK_DOWN and P_SHOE and re-sizes the plies | keel_rfs(): the laid plies at passed-in loads |
| `fischer26e_lam.py` | `tail_surface / boom_check` | tail_surface chooses its own candidate (no fixed-layup mode); boom_check binds BOOM_SD['M'] | tail_rfs(): the laid candidate and caps at a passed-in load; boom stress scaled with the tail load |
| `fischer26e_lam.py` | `mast_hardpoint` | binds N_LIMIT_POS and the 26E's load set | hardpoint_rf(): the laid pad at sd's per-bolt shear and tension |
| `fischer26e_lam.py` | `pod_bending` | reads the 26E's MASS_ITEMS (the module's pd is pd26e) | pod_shell_rf(): the same moment build-up on pd.MASS_ITEMS; lam26e.pod_check called as is |

### 8. Upstream findings (layers 1-2, not edited)

| File | Symbol | Layer 2 | Layer 3 | Consequence |
|---|---|---|---|---|
| `fischer26ele_sd.py` | `X_KEEL_BULKHEAD / TRAY_ARM` | keel's forward end x 0.371 m (pd26e.X_NOSE_KIT_AFT); arm 139 mm | the frame lam26e laid is loft's pack-fwd retention at x 0.4825 m; arm 250 mm | lam26e laid only a light ring at layer 2's bulkhead station; the keel starts 0.4225 m; the arm changes +80% on every cantilever moment |
| `fischer26ele_sd.py` | `POD_FACE_MM` | 2 mm face (CITED as lam's '2+2/5') | 0.49 mm: lam26e laid 2+2 plies of 0.247 mm on 4 mm PMI | the pod face is 4.0x thinner than layer 2 read; the DOM pull-through rests on 0.49 mm, not 2 mm |
| `fischer26ele_sd.py` | `TAU_BOND_DESIGN_MPA / MS_PANEL_BOND` | 10 MPa design lap shear (ASSUMED) | 8.15 MPa (lam26e.ADH_SOAK: B-basis, Chamis retention at the soak) | layer 2's panel bond margin +7197 is on an unconservative allowable; on lam26e's the panel's flange needs 6.88 mm of the 15 mm laid |

### 9. Requirements issued (R-LAM-LE-n)

| Id | Requirement and acceptance |
|---|---|
| **R-LAM-LE-1** | No frozen laminate is re-laid: the least reserve factor on the 26E-LE is 1.001 ('wing web front, strength+buckling, least over zones', 26E 1.003) at the governing fit 'masts removed (workshop swap),' (2229 Nm). First-article weights stand at lam26e's R-LAM-14 band: wing 15.25 kg, pod 5.05 kg, tail 5.53 kg. |
| **R-LAM-LE-2** | Pylon fuse (closes R-SD-LE-3): the adapter's 0.42 mm 6061-T6 pin releases at 57.4 N nominal; at -40 C, RTD and +50 C each 3-sigma band lies inside 40.1-80.2 N (3 sigma = +/-15.7%); n = 18 each; drop test at 4.1 deg roll releases in that band with the pad undamaged. Upward flight ultimate 20.2 N must not release (margin +1.40). A necked tension bolt is rejected: it discriminates 0.95. |
| **R-LAM-LE-3** | Closure panel (closes R-SD-LE-7 and R-LE-PANEL): 1+1 plies QI on 3 mm PMI, 0.113 kg; flush to the OML within 1.65 mm (step + waviness; admissible roughness at cruise), elastic deflection at the Cp band <= 0.83 mm; proof +/-318 Pa; slap 283 N on a 66 mm patch without core shear failure; bond flange >= 6.88 mm at 8.15 MPa. |
| **R-LAM-LE-4** | Tray carrier (closes R-SD-LE-5, R-SD-LE-6): the tray hangs from loft's pack-fwd retention frame at x 0.482 m (250 mm arm), 4 x M5 on 100 x 80 mm; 16-ply hangers, 4-ply doubler pads; element test: no yield below 1.5 x 590 N tension and 94 N shear per bolt at the soak; launch fatigue 246 N aft per launch on 0.60 x the soak bearing allowable (RF 36.5). |
| **R-LAM-LE-5** | Bulkhead and shell joint with the tray hung (closes R-SD-LE-5): bare disc face RF 0.98, core RF 0.54 (does not close); keel-bulkhead doubler 0 plies QI per face + 12 mm PMI -> face RF 2.35, core RF 1.29; the bulkhead-to-shell flange shall be >= 15.0 mm (laid width stands) at 4.83 kN/m. |
| **R-LAM-LE-6** | DOM doubler (closes R-SD-LE-4a): 4-ply QI pad, 64 mm diameter, under each of 4 x M4 bolts on the pod's real 0.49 mm face; pull-through no failure below 1.5 x 18 N per bolt (RF 29.5); the bond ramp 19.8 mm vs 8.84 mm required. |
| **R-LAM-LE-7** | Soak: every new laminate and bond is laid in lam26e's resin (R-LAM-5 stands: dry Tg >= 120 C, MOL 76.7 C); at 72.4 C the margin is +4.3 K; the family's post-cured resin is -26.7 K. `install` holds the tray laminate to <= 76.7 C. |
| **R-LAM-LE-9** | Nose relief flap (closes R-ops-LE-10, audit X-25), PROPOSED: a latched flap of 12 cm^2, sealed in flight, NOT cut into the closure panel. Nominal opening pressure at most 177 Pa (so that +20% scatter stays at the panel's 212 Pa limit) and at least the flight suction at its site divided by 0.80. The site must see no more than 0.40 outward suction Cp at V_D; layer 2's belly band is 0.60, so the belly is NOT feasible. Acceptance: a measured Cp at the chosen site, then a blow-down test at the nominal opening pressure. Mass about 8 g, ESTIMATED, not booked. |
| **R-LAM-LE-8** | Coupon delta: 5 element tests, 84 specimens added to lam26e's 19 types / 426: total 24 / 510. |

### Assumptions

- ('relief flap opening scatter +/-20 %, design area 12 cm^2, mass 8 g', "class figures for a latched film flap; a blow-down test and the chosen site's measured Cp replace them")
- ('hanger bolt pattern 100 x 80 mm, 4 x M5 A4-70, hanger plate width 2 x edge distance, flange lever (e/D - 0.5) D', 'layout of an install-owned tray; `install` replaces it with the drawing')
- ('crush-block footprint radius = 0.25 of the aperture radius; half the flushness budget to elastic deflection', '`rec` and `loft` give the footprint; the split is a design decision')
- ('admissible roughness applied to a step + waviness at the panel (k_adm U_tau/nu = 100, panel-length mean cf)', "Schlichting's rule is for distributed roughness; a forward step needs a smaller height; R-LAM-LE-3 tests it")
- ('6061 pin: shear CV 5 %, wire tolerance +/-0.01 mm read as 3 sigma, wire stocked to 0.01 mm; spigot 16 mm square x 1 mm wall x 25 mm; socket = one more spigot mass', 'pin and adapter class figures; the drop test replaces them')
- ('environmental strength ratio cold-dry / hot-wet: 2.0 for a PA66 pin, 1.05 for 6061', 'class figures used only to show why a polymer pin is not carried; not an input to the adopted pin')
- ('adapter stack height is taken out of the pylon strut so z_pod is unchanged', "the strut is `install`'s")
- ('panel and tray laminate temperature = the upper-skin soak (a belly panel sees less sun; conservative); payload dissipation not added', "payload heat is `pay`'s and `install`'s; T_PART_LIMIT_C is the handoff")
- ("panel frame = lam26e's ring frame (2 plies x 40 mm); 3 g per captive fastener; flat disc area for a curved belly", 'class figures; `mfg` and `loft` replace them')
- ("tray bulkhead check superposes the pack's disc stress and the tray's bolt-row stress at the centre", 'conservative for a disc with the loads at different radii; an FE model replaces it')

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3: THE DELTA LAMINATES AND THE FROZEN ONES CHECKED (`lam`)
================================================================================================

1. THE FROZEN LAMINATES AT THE 26E-LE's LOADS — lam26e's schedules held, loads from layer 2
------------------------------------------------------------------------------------------------
  governing wing fit (layer 2): 'masts removed (workshop swap), DOM on', 60.06 kg, n_ult +6.882,
  root 2229.5 Nm / 1512.0 N (the 26E: 2221.3 Nm / 1507.6 N, +0.368%); V_D 24.02 m/s EAS (26E
  24.05) for the torsion shear flow. Nothing below is re-laid; RF = allowable / stress at
  ultimate (bearing: also over the x1.5 factor).
  zone     item                                   RF 26E  RF 26E-LE   ratio
  root     cap, strength                            1.84       1.84  0.9981
  root     web front, strength+buckling             1.01       1.00  0.9946
  root     web rear, strength+buckling              3.42       3.43  1.0026
  root     box skin, buckling between ribs          1.39       1.39  0.9983
  root     nose skin, buckling between ribs         1.92       1.91  0.9963
  root     aft skin, buckling between ribs          2.05       2.04  0.9963
  inner    cap, strength                            1.62       1.66  1.0214
  inner    web front, strength+buckling             1.00       1.02  1.0209
  inner    web rear, strength+buckling              5.10       5.11  1.0026
  inner    box skin, buckling between ribs          1.72       1.72  0.9999
  inner    nose skin, buckling between ribs         2.17       2.17  0.9990
  inner    aft skin, buckling between ribs          2.37       2.37  0.9990
  mid      cap, strength                            2.28       2.33  1.0236
  mid      web front, strength+buckling             1.21       1.23  1.0208
  mid      web rear, strength+buckling             10.70      10.72  1.0026
  mid      box skin, buckling between ribs          2.92       2.97  1.0195
  mid      nose skin, buckling between ribs         3.28       3.35  1.0236
  mid      aft skin, buckling between ribs          3.87       3.96  1.0236
  aileron  cap, strength                            3.39       3.47  1.0236
  aileron  web front, strength+buckling             1.64       1.67  1.0207
  aileron  web rear, strength+buckling             14.06      14.10  1.0026
  aileron  box skin, buckling between ribs          1.16       1.18  1.0205
  aileron  nose skin, buckling between ribs         5.61       5.74  1.0236
  aileron  aft skin, buckling between ribs          4.80       4.92  1.0236
  region table (zone x chord region, both wings): covers 100.0000% of S = 4.450 m^2; the aileron
  panels are handling-minimum, not load-sized
  zone     region               x/c  area m^2          laid   RF 26E    RF LE
  root     nose          0.00-0.15    0.0920       1+1/1mm     1.92     1.91
  root     box           0.15-0.55    0.2453       1+1/2mm     1.39     1.39
  root     aft to TE     0.55-1.00    0.2760       1+1/2mm     2.05     2.04
  inner    nose          0.00-0.15    0.1107       1+1/1mm     2.17     2.17
  inner    box           0.15-0.55    0.2951       1+1/2mm     1.72     1.72
  inner    aft to TE     0.55-1.00    0.3320       1+1/2mm     2.37     2.37
  mid      nose          0.00-0.15    0.0271       1+1/1mm     3.28     3.35
  mid      box           0.15-0.55    0.0722       1+1/2mm     2.92     2.97
  mid      aft to TE     0.55-1.00    0.0813       1+1/2mm     3.87     3.96
  aileron  nose          0.00-0.15    0.1040       1+1/1mm     5.61     5.74
  aileron  box           0.15-0.55    0.2773       1+1/1mm     1.16     1.18
  aileron  aft (fixed)   0.55-0.75    0.1387       1+1/1mm     4.80     4.92
  aileron  aileron       0.75-1.00    0.1733       1+1/2mm         min gauge

  other frozen laminates                                     RF 26E  RF 26E-LE
  wing root lug, bearing / x factor                            1.12       1.11
  wing root lug, shear-out                                     5.19       5.18
  wing root lug, net tension                                   2.80       2.79
  mast-gimbal hardpoint pad (laid)                             6.02       6.02
  keel caps (down case and shoe)                               2.45       2.47
  keel webs (strength, buckling)                               5.11       5.11
  keel floor (face, core shear)                                1.54       1.54
  pack-fwd retention bulkhead, face (pack crash only)          1.91       1.91
  pod shell at carry-through (curved bay)                      1.13       1.15
  h-tail skin buckling                                         1.16       1.16
  h-tail caps                                                  1.37       1.37
  fin skin buckling                                            3.01       3.01
  fin caps                                                     3.66       3.67
  wound boom, stress vs min(first ply, shell buckling)         1.19       1.19
  -> the frozen laminates ALL HOLD at the 26E-LE's loads; least RF 1.001 on 'wing web front,
  strength+buckling, least over zones' (26E 1.003). Keel launch-fatigue margin +1.22 (26E +1.21)
  on the corner-peak shoe load; layer 2's own wing margins (sd26e's spar, cap +0.749, web
  +0.728) stand beside lam26e's laid caps, which are stiffness-sized and carry the reserve in
  the cap row above. R-LAM-LE-1.

================================================================================================
2. THE NEW PARTS — ply-built on lam26e's laminae, knockdown chain and allowables
================================================================================================
2a TURRET-WELL CLOSURE PANEL — 262 mm aperture, QI-faced PMI sandwich at the soak
     loads (layer 2): Cp band -0.60..+0.40; 318 Pa ultimate at V_D; 102 Pa limit at cruise; the
     crush-block slap 283 N ultimate on a 66 mm patch (ASSUMED footprint). Flushness: cf 0.00619
     at x 0.22 m, u_tau 0.996 m/s, k_adm = 100 nu / u_tau = 1.65 mm (step + waviness); elastic
     deflection budget 0.83 mm.
     candidate      kg/m^2   w mm RF flush  press slap f slap c   bond  binding
     1+1/3mm         1.059  0.064    12.99   71.6   1.28   1.08   2.18  core_slap  <- LAID
     laid: 1+1 plies QI on 3 mm PMI (closes; least RF 1.08, core_slap). D 34.67 Nm, shear
     stiffness 48.0 kN/m, deflection 0.064 mm at cruise. Bond: slap as 0.34 kN/m of edge,
     overlap 6.88 mm by Hart-Smith at 8.15 MPa, 15 mm laid. Fasteners: 8 x M4, 35.3 N each at
     the slap (RF 174).
     sandwich disc (QI faces, PMI core)                              0.0571 kg
     bonded frame ring (2 plies x 40 mm, lam26e's ring frame)        0.0231 kg
     adhesive (0.0123 m^2 of bond line)                              0.0048 kg
     8 captive M4 fasteners                                          0.0240 kg
     paint                                                           0.0043 kg
     PANEL MASS 0.1134 kg against layer 1's 0.25 kg (layer-1 estimate (this file)): -0.1366 kg.
     R-LAM-LE-3.

================================================================================================
2a-bis NOSE RELIEF FLAP — why it is not a cut-out in the closure panel (audit X-25, R-LAM-LE-9)
================================================================================================
     The panel is proven to 212 Pa limit, which is 0.60 x q at V_D (353 Pa): the same number is
     the outward suction it sees on the belly in a dive. A relief must stay shut at that suction
     and open below that limit, so with a +/-20% opening scatter the nominal opening pressure
     has to lie at or under 177 Pa and the site's suction at V_D must be under 0.40 x q (141
     Pa). Layer 2's belly band reaches 0.60: the window is empty on the belly. An open cut-out
     has no such window but adds a permanent flight opening whose flow and thermal effect no
     module models, and it removes net section from a panel laid without a cut. The flap goes
     where the suction is lower; the site is the structural lead's, from a measured Cp. Design
     area 12 cm^2; mass about 8 g, ESTIMATED and not booked.

2b FORWARD-TRAY HANGERS AND BULKHEAD DOUBLER — the 4.27 kg tray (module + core)
     CARRIER: layer 2 hangs the tray from 'the gimbal bulkhead' at x 0.371 m (139 mm arm).
     lam26e laid no bulkhead there: x 0.371 is a light ring frame ('turret aft', x 0.361 m, 2
     plies x 40 mm), and the keel starts at the pack-fwd RETENTION frame, x 0.4825 m, a sandwich
     disc (2+2 plies QI on 8 mm PMI). The tray is hung from that disc: arm 250 mm (+80%).
     UPSTREAM FINDING below.
     case (ultimate)                     axial N  shear N pitch Nm yaw Nm  T/bolt  V/bolt
     USAR.561 forward crash                565.4      0.0     46.4    0.0   431.3     0.0
     USAR.561 down crash                     0.0    282.7     70.8    0.0   442.6    70.7
     USAR.561 side crash                     0.0     94.2      0.0   23.6   118.0    23.6
     airbag landing, pack g x factor         0.0    377.0     94.4    0.0   590.1    94.2
     launch, corner peak (limit, per l    -245.9                              0.0    61.5
     governing: 'airbag landing, pack g x factor' at 590 N tension / 94 N shear per M5 A4-70
     (capacity 9940 / 6283 N; interaction 0.0037). The landing case governs: 6 g x 1.5 on 4.27
     kg across the longer arm.
     doubler pad: bearing needs 0.150 mm, pull-through (lam26e's ILSS rule on the soaked 21.7
     MPa) 1.301 mm total under the head; the disc face is 0.494 mm, so the pad is 4 plies QI =
     0.99 mm (RF pull 1.14, bearing 9.9), 70 x 150 mm with 20:1 ramps. Hanger plate: flange
     bending 3.82 mm needed on 101 MPa, so 16 plies = 3.95 mm (RF bend 1.07, bearing 26.4).
     Launch fatigue: 3.11 MPa bearing per launch against 0.60 x the soak allowable, RF 36.5.
     the disc with the tray hung: pack crash 2038 N gives face stress 53.0 MPa (RF 1.91); the
     tray's bolt row 1180 N on r 50 mm adds 50.6 MPa -> face RF 0.98, core shear RF 0.54 on the
     disc as laid (superposed at the centre: conservative): the 26E's own frame does NOT carry
     the tray. The keel-bulkhead doubler (0 plies QI per face and 12 mm added PMI core, whole
     disc, lightest of lam26e's face/core options that closes) restores face RF 2.35, core RF
     1.29. The disc-to-shell bond carries 2604 N axial + 94.4 Nm = 4.83 kN/m (26E 2.44): overlap
     9.42 mm required vs 15 mm laid -> stands.
     2 hangers (16 plies QI, 30 x 110 mm, plate + leg)                         0.0742 kg
     2 doubler pads on the bulkhead (4 plies QI, 70 x 150 mm)                  0.0292 kg
     adhesive under the pads                                                   0.0081 kg
     keel-bulkhead doubler (0 plies QI per face + 12 mm PMI, whole disc)       0.0887 kg
     bond-flange widening on the bulkhead's shell joint                        0.0000 kg
     CARRIER STRUCTURE 0.2003 kg against the 0.0842 kg slice of layer 1's 'pack mounting + crash
     retention' row that scales to the forward module (26E build-up (cited)): +0.1161 kg.
     R-LAM-LE-4, R-LAM-LE-5.

2c PYLON GROUND-STRIKE FUSE — release upward in [40.1, 80.2] N (layer 2's band)
     A necked TENSION bolt in the pylon's own 4-bolt pattern cannot be the fuse. At layer 2's
     first-contact roll (4.1 deg) a strike load F at the pod bottom opens the joint about the
     pad edge with lever 46.0 mm over a 60 mm bolt gauge: 15.4 N per bolt at the band floor,
     while flight (n_ult 6.81 g, drag, slew) already pulls each bolt with 16.3 N. Discrimination
     0.95 (< 1: the bolt would release in flight before the strike reaches the band floor). The
     fuse must be DIRECTIONAL.
     CONCEPT: a spigot-and-socket adapter between lam26e's frozen hardpoint pad (4 x M5 on 60
     mm) and the pylon. The 16 mm square 6061 spigot carries downward flight and crash loads on
     the socket shoulder, drag and side in the fit, and the slew torque as a couple on its
     flats; ONLY an upward push loads the transverse pin. Release F = n x 2 x tau_u x pi d^2/4,
     tau_u 207 MPa (6061-T6, MMPDS class), aimed at the band's geometric mid 56.7 N: d 0.418 mm
     -> stocked 0.42 mm -> 57.4 N.
     quantity                                                   value   basis
     pin diameter, mm                                           0.420   1 pin, double shear
     release nominal, N                                        57.357   tau_u x 2 x area
     scatter (RSS CV, 2 s_d/d), +/-                             0.052   CV 5% ASSUMED, tol 0.01 mm
     release low (3 sigma), N                                  48.331   band floor 40.1
     release high (3 sigma), N                                 66.384   band ceiling 80.2
     upward flight ultimate (n_ult negative), N                20.166   3.43 g x 0.60 kg
     margin: low release over flight upward                     1.397   must be > 0
     band ratio allowed / aluminium with env spread             2.000   1.44 for 6061
     band ratio of a PA66 pin with env spread                   2.747   > 2.00: rejected
     spigot bending at the crash moment, MPa                   33.742   9.53 Nm, RF 8.2
     slew torque on a flat, N                                  21.284   0.05 MPa brg, RF 5187
     verdict: the pin band 48.3-66.4 N is INSIDE [40.1, 80.2]; flight upward +1.40 below the
     floor. Adapter: 4-ply QI plate 90 mm square (0.99 mm), spigot 4.0 g, socket 4.0 g, plate
     11.4 g, pin 0.01 g = 19.5 g per side, 39.0 g for the pair; stack height 26 mm taken out of
     the pylon strut. The 26E's hardpoint itself (6.0 -> 6.0 RF) is unchanged. R-LAM-LE-2.

2d DOM DOUBLER — 4 x M4 on the pod crown at x 2.692 m
     the pod face is 2+2 plies = 0.49 mm on 4 mm PMI (lam26e's laid shell; layer 2 read 2 mm —
     UPSTREAM FINDING). Per bolt (layer 2): 18.3 N tension, 9.9 N shear. Face alone:
     pull-through needs 0.050 mm, bearing 0.020 mm of laminate under the head -> RF 9.82; core
     punch shear 182 kPa against 455 kPa soaked -> RF 2.51. The doubler is a handling minimum
     (strength alone would not need it).
     laid: 4 plies QI = 0.99 mm under each bolt, 64 mm diameter with 20:1 ramps -> RF
     pull-through 29.46, bearing 75.2; bond 0.09 kN/m of pad edge needs 8.84 mm, ramp gives 19.8
     mm. Mass 22.8 g for four pads. R-LAM-LE-6.

================================================================================================
3. ENVIRONMENT — the new parts at the solar soak
================================================================================================
  soak: lam26e's energy balance at +50 C, adopted finish (light grey), still air: 72.4 C; dark
  finish 102.6 C. Applied to the panel, the tray's hangers and the doubler pads as an upper
  bound (the belly sees less sun; payload heat is `pay`/`install`'s). Margin = MOL - T, MOL =
  wet Tg - 27.8 K.
  case                                        T C design resin  family resin, family resin,
  panel / tray / doubler, adopted finish, soak   72.4          +4.3         -26.7         -53.4
  same, dark finish                         102.6         -25.9         -57.0         -83.6
  the design resin (dry Tg 120 C) holds the soak by +4.3 K; the family's post-cured resin does
  not (-26.7 K): R-LAM-5 stands unchanged and these parts add no new Tg demand. PMI core 130 C:
  +27.4 K under the dark finish. Adhesive 8.15 MPa at the soak (lam26e.ADH_SOAK) is what every
  bond above is checked on. The tray laminate may reach 76.7 C before it loses its Tg margin:
  `install` holds that number.

================================================================================================
4. THE COUPON DELTA — what the new parts add to lam26e's programme
================================================================================================
  lam26e's programme is 19 test types, 426 specimens (R-LAM-15). The new laminates are the same
  twill, resin and adhesive, so these lam26e tests already cover them:
    - closure panel, tray hangers, doubler pads, DOM doubler (QI twill laminate): bearing,
    double shear; open-hole tension; twill tension / compression
    - sandwich panel, bulkhead disc: sandwich flatwise tension; sandwich core shear (flexure);
    sandwich edgewise compression
    - every bonded joint of the new parts: adhesive lap shear, composite
    - all new laminates (resin, voids, ply thickness): DMA Tg, dry and wet; fibre volume and
    voids; moisture uptake travellers
  ADDED element tests:
  test                                   conds each total  acceptance
  breakaway-pin double-shear release         3   18    54  mean 57.4 N; every condition's 3
  pylon drop test at first contact           1    3     3  releases between 40.1 and 80.2 N
  closure-panel proof and slap patch         2    6    12  +/-318 Pa without permanent set;
  hanger + doubler bolted joint              1    3     3  no yield below 1.5 x 590 N per b
  DOM insert pull-through                    2    6    12  no failure below 1.5 x 18 N per 
  TOTAL ADDED 5 types, 84 specimens -> 24 types / 510 specimens for the 26E-LE. R-LAM-LE-8.

================================================================================================
5. MASS — the new parts against the layer-1 rows they replace or attach to
================================================================================================
  new part                                       kg  pd.MASS_ITEMS row           row kg   delta
  closure panel (disc, frame, bond, fasten   0.1134  turret-well closure panel   0.2500 -0.1366
                                                     basis: layer-1 estimate (this file)
  forward-tray hangers + bulkhead doubler    0.2003  pack mounting + crash ret   0.0842 +0.1161
                                                     basis: 26E build-up (cited)
  pylon fuse adapters (2): spigot, socket,   0.0390  mast gimbals (2)            0.0000 +0.0390
                                                     basis: 26E build-up (cited)
  DOM doubler pads (4)                       0.0228  dorsal dome mast            0.0000 +0.0228
                                                     basis: 26E build-up (cited)
  new parts 0.3754 kg; the layer-1 rows carry 0.3342 kg of it; net +0.0413 kg for `mass` to
  carry (stations: panel x 0.220 m, hangers x 0.482 m, fuse y +/-1.501 m, DOM x 2.692 m). Wing,
  pod, tail and keel rows are the 26E's, unchanged: wing structure incl. ailerons 15.249 kg;
  fuselage pod 5.055 kg; tail booms + empennage 5.527 kg; pack keel + floor 0.206 kg.

================================================================================================
6. DELTA AGAINST THE 26E — the 26E's value read live from lam26e
================================================================================================
  quantity                                       26E    26E-LE     delta  cause
  wing structure row, kg                      15.249    15.249    +0.000  common part: zero
  fuselage pod row, kg                         5.055     5.055    +0.000  common part: zero
  tail booms + empennage row, kg               5.527     5.527    +0.000  common part: zero
  pack keel + floor, kg                        0.206     0.206    +0.000  common part: zero
  closure panel, kg                            0.000     0.113    +0.113  NEW (26E: turret, no p
  forward-tray hangers + pads, kg              0.000     0.200    +0.200  NEW
  pylon fuse adapters (2), kg                  0.000     0.039    +0.039  NEW
  DOM doubler pads, kg                         0.000     0.023    +0.023  NEW
  new parts total, kg                          0.000     0.375    +0.375  layer 3 adds
  least RF, frozen laminates                   1.003     1.001    -0.002  load: wing web front, 
  wing cap RF, least over zones                1.621     1.655    +0.035  governing fit
  wing skin RF, least (box/nose/aft)           1.156     1.180    +0.024  min gauge dominates
  root lug bearing RF / factor                 1.115     1.111    -0.004  cap load, same lug
  keel cap RF                                  2.453     2.465    +0.013  10 g down, corner shoe
  pack-fwd bulkhead face RF                    1.906     2.353    +0.447  tray hung, doubler lai
  pack-fwd bulkhead core shear RF              1.118     1.294    +0.175  tray hung, doubler lai
  pack-fwd bulkhead PMI core, mm               8.000    20.000   +12.000  keel-bulkhead doubler
  bulkhead-to-shell bond overlap, mm           9.127     9.419    +0.292  tray axial + moment
  pod shell RF                                 1.134     1.152    +0.018  pd weight statement
  tail RF, least (h-tail, fin)                 1.158     1.160    +0.002  V_Cmax, mass
  tray laminate temp margin to MOL, K          4.314     4.314    +0.000  same soak, same resin
  coupon types, count                         19.000    24.000    +5.000  new elements
  coupon specimens, count                    426.000   510.000   +84.000  new elements
  COMMON PARTS confirmed: wing, pod shell, frames, keel, tails, booms, root lug, hardpoint pads
  (zero mass delta). NEW: closure panel, tray hangers + bulkhead doubler, pylon fuse adapters,
  DOM doubler pads. Least RF 1.001 ('wing web front, strength+buckling, least over zones');
  least RF among the new parts 1.07 (hanger bend).

================================================================================================
PARENT-API FINDINGS — lam26e functions that bind a 26E number (not edited; wrapped here)
================================================================================================
  PARENT-API FINDING (fischer26e_lam.py, torque_ult / q_torsion / T_ULT): bind the 26E's V_D and
                                                                          the 26E's mass in
                                                                          spanwise_loads
      did: torque_ult_at(): the same construction with V_D and m passed in; reproduces T_ULT at
           the 26E's inputs
  PARENT-API FINDING (fischer26e_lam.py, skin_strain): reads the module-level MO_ULT (the 26E's
                                                       moment) by interpolation
      did: box_strain_at(): the same EI with the moment passed in; the laid caps and skins held
  PARENT-API FINDING (fischer26e_lam.py, root_fitting): reads MO_ULT[0] and re-sizes the pad
      did: root_lug_rfs(): the laid pad at a passed-in cap load
  PARENT-API FINDING (fischer26e_lam.py, keel_design): reads P_PACK_DOWN and P_SHOE and re-sizes
                                                       the plies
      did: keel_rfs(): the laid plies at passed-in loads
  PARENT-API FINDING (fischer26e_lam.py, tail_surface / boom_check): tail_surface chooses its
                                                                     own candidate (no
                                                                     fixed-layup mode);
                                                                     boom_check binds
                                                                     BOOM_SD['M']
      did: tail_rfs(): the laid candidate and caps at a passed-in load; boom stress scaled with
           the tail load
  PARENT-API FINDING (fischer26e_lam.py, mast_hardpoint): binds N_LIMIT_POS and the 26E's load
                                                          set
      did: hardpoint_rf(): the laid pad at sd's per-bolt shear and tension
  PARENT-API FINDING (fischer26e_lam.py, pod_bending): reads the 26E's MASS_ITEMS (the module's
                                                       pd is pd26e)
      did: pod_shell_rf(): the same moment build-up on pd.MASS_ITEMS; lam26e.pod_check called as
           is

================================================================================================
UPSTREAM FINDINGS — layers 1-2 (not edited; the corrected number is here)
================================================================================================
  UPSTREAM FINDING (fischer26ele_sd.py, X_KEEL_BULKHEAD / TRAY_ARM): keel's forward end x 0.371
                                                                     m (pd26e.X_NOSE_KIT_AFT);
                                                                     arm 139 mm -> the frame
                                                                     lam26e laid is loft's
                                                                     pack-fwd retention at x
                                                                     0.4825 m; arm 250 mm
      lam26e laid only a light ring at layer 2's bulkhead station; the keel starts 0.4225 m; the
      arm changes +80% on every cantilever moment
  UPSTREAM FINDING (fischer26ele_sd.py, POD_FACE_MM): 2 mm face (CITED as lam's '2+2/5') -> 0.49
                                                      mm: lam26e laid 2+2 plies of 0.247 mm on 4
                                                      mm PMI
      the pod face is 4.0x thinner than layer 2 read; the DOM pull-through rests on 0.49 mm, not
      2 mm
  UPSTREAM FINDING (fischer26ele_sd.py, TAU_BOND_DESIGN_MPA / MS_PANEL_BOND): 10 MPa design lap
                                                                              shear (ASSUMED) ->
                                                                              8.15 MPa
                                                                              (lam26e.ADH_SOAK:
                                                                              B-basis, Chamis
                                                                              retention at the
                                                                              soak)
      layer 2's panel bond margin +7197 is on an unconservative allowable; on lam26e's the
      panel's flange needs 6.88 mm of the 15 mm laid

================================================================================================
7. REQUIREMENTS ISSUED BY THIS LAYER (R-LAM-LE-n) — each with its acceptance number
================================================================================================
  R-LAM-LE-1  No frozen laminate is re-laid: the least reserve factor on the 26E-LE is 1.001
              ('wing web front, strength+buckling, least over zones', 26E 1.003) at the
              governing fit 'masts removed (workshop swap),' (2229 Nm). First-article weights
              stand at lam26e's R-LAM-14 band: wing 15.25 kg, pod 5.05 kg, tail 5.53 kg.
  R-LAM-LE-2  Pylon fuse (closes R-SD-LE-3): the adapter's 0.42 mm 6061-T6 pin releases at 57.4
              N nominal; at -40 C, RTD and +50 C each 3-sigma band lies inside 40.1-80.2 N (3
              sigma = +/-15.7%); n = 18 each; drop test at 4.1 deg roll releases in that band
              with the pad undamaged. Upward flight ultimate 20.2 N must not release (margin
              +1.40). A necked tension bolt is rejected: it discriminates 0.95.
  R-LAM-LE-3  Closure panel (closes R-SD-LE-7 and R-LE-PANEL): 1+1 plies QI on 3 mm PMI, 0.113
              kg; flush to the OML within 1.65 mm (step + waviness; admissible roughness at
              cruise), elastic deflection at the Cp band <= 0.83 mm; proof +/-318 Pa; slap 283 N
              on a 66 mm patch without core shear failure; bond flange >= 6.88 mm at 8.15 MPa.
  R-LAM-LE-4  Tray carrier (closes R-SD-LE-5, R-SD-LE-6): the tray hangs from loft's pack-fwd
              retention frame at x 0.482 m (250 mm arm), 4 x M5 on 100 x 80 mm; 16-ply hangers,
              4-ply doubler pads; element test: no yield below 1.5 x 590 N tension and 94 N
              shear per bolt at the soak; launch fatigue 246 N aft per launch on 0.60 x the soak
              bearing allowable (RF 36.5).
  R-LAM-LE-5  Bulkhead and shell joint with the tray hung (closes R-SD-LE-5): bare disc face RF
              0.98, core RF 0.54 (does not close); keel-bulkhead doubler 0 plies QI per face +
              12 mm PMI -> face RF 2.35, core RF 1.29; the bulkhead-to-shell flange shall be >=
              15.0 mm (laid width stands) at 4.83 kN/m.
  R-LAM-LE-6  DOM doubler (closes R-SD-LE-4a): 4-ply QI pad, 64 mm diameter, under each of 4 x
              M4 bolts on the pod's real 0.49 mm face; pull-through no failure below 1.5 x 18 N
              per bolt (RF 29.5); the bond ramp 19.8 mm vs 8.84 mm required.
  R-LAM-LE-7  Soak: every new laminate and bond is laid in lam26e's resin (R-LAM-5 stands: dry
              Tg >= 120 C, MOL 76.7 C); at 72.4 C the margin is +4.3 K; the family's post-cured
              resin is -26.7 K. `install` holds the tray laminate to <= 76.7 C.
  R-LAM-LE-9  Nose relief flap (closes R-ops-LE-10, audit X-25), PROPOSED: a latched flap of 12
              cm^2, sealed in flight, NOT cut into the closure panel. Nominal opening pressure
              at most 177 Pa (so that +20% scatter stays at the panel's 212 Pa limit) and at
              least the flight suction at its site divided by 0.80. The site must see no more
              than 0.40 outward suction Cp at V_D; layer 2's belly band is 0.60, so the belly is
              NOT feasible. Acceptance: a measured Cp at the chosen site, then a blow-down test
              at the nominal opening pressure. Mass about 8 g, ESTIMATED, not booked.
  R-LAM-LE-8  Coupon delta: 5 element tests, 84 specimens added to lam26e's 19 types / 426:
              total 24 / 510.
  lam26e's R-LAM-1..16 stand on the common parts and cover the new laminates (same twill, resin,
  adhesive); R-SD-LE-1 is answered by R-LAM-LE-1, R-SD-LE-3 by -2, R-SD-LE-7 by -3, R-SD-LE-5/-6
  by -4/-5, R-SD-LE-4a by -6.

  selfcheck: 99 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * relief flap opening scatter +/-20 %, design area 12 cm^2, mass 8 g
      class figures for a latched film flap; a blow-down test and the chosen site's measured Cp
      replace them
  * hanger bolt pattern 100 x 80 mm, 4 x M5 A4-70, hanger plate width 2 x edge distance, flange
  lever (e/D - 0.5) D
      layout of an install-owned tray; `install` replaces it with the drawing
  * crush-block footprint radius = 0.25 of the aperture radius; half the flushness budget to
  elastic deflection
      `rec` and `loft` give the footprint; the split is a design decision
  * admissible roughness applied to a step + waviness at the panel (k_adm U_tau/nu = 100,
  panel-length mean cf)
      Schlichting's rule is for distributed roughness; a forward step needs a smaller height;
      R-LAM-LE-3 tests it
  * 6061 pin: shear CV 5 %, wire tolerance +/-0.01 mm read as 3 sigma, wire stocked to 0.01 mm;
  spigot 16 mm square x 1 mm wall x 25 mm; socket = one more spigot mass
      pin and adapter class figures; the drop test replaces them
  * environmental strength ratio cold-dry / hot-wet: 2.0 for a PA66 pin, 1.05 for 6061
      class figures used only to show why a polymer pin is not carried; not an input to the
      adopted pin
  * adapter stack height is taken out of the pylon strut so z_pod is unchanged
      the strut is `install`'s
  * panel and tray laminate temperature = the upper-skin soak (a belly panel sees less sun;
  conservative); payload dissipation not added
      payload heat is `pay`'s and `install`'s; T_PART_LIMIT_C is the handoff
  * panel frame = lam26e's ring frame (2 plies x 40 mm); 3 g per captive fastener; flat disc
  area for a curved belly
      class figures; `mfg` and `loft` replace them
  * tray bulkhead check superposes the pack's disc stress and the tray's bolt-row stress at the
  centre
      conservative for a disc with the loads at different radii; an FE model replaces it

================================================================================================
NOT IN THIS LAYER — the next ones
================================================================================================
  - the tray's thermal sink and the payload's heat into it (install, env, pay)
  - the bulkhead frame's drawing, the hanger-to-tray joint and the harness passes (install,
  loft)
  - the crush-block footprint and the landing reaction through the panel (rec)
  - the pylon strut itself and the gimbal's stow rule (rec, fcs)
  - the composed mass, CG and growth gates with these rows (mass)
  - the first-article weights and the drawing tree for the delta parts (mfg)
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
