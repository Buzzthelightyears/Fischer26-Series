<a id="fischer26e-lam"></a>
<!-- page: /chapters/fischer26e-laminates.html | slug: fischer26e-laminates -->

```yaml
id: "F.E-LAM"
title: Fischer 26E — Composite Laminates, Allowables and Structural Detail
cluster: FISCHER26
source: /chapters/fischer26e-laminates.html
depends_on: ["F.E-PD", "F.E-SD"]
related: ["F.E-ENV", "F.E-MASS", "F.E-MFG", "F.E-LOFT", "F.M-SD"]
influences: ["F.E-FLUTTER", "F.E-MASS", "F.E-MFG", "F.E-PD"]
status: reference
trl: 2
```

## Fischer 26E — Composite Laminates, Allowables and Structural Detail

*Source page:* `/chapters/fischer26e-laminates.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-LAM

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Classical lamination theory written inline, the laminae of a wet-laid Toray T700S UD and twill at Vf 0.45, the knockdown chain from a handbook mean to a B-basis design allowable at -40 °C and at a Sahel solar soak, first-ply failure by Tsai-Wu and maximum strain, ply schedules for the wing, pod, booms and tails, the panel buckling that sizes the skin and rib pitch together, bolted and bonded joints at layer 2's loads, and the coupon programme. Computed by `fischer26e_lam.py`; this page is generated from it. Replaces layer 1's wing, pod, tail and pack-mount rows with ply-built masses and closes R-SD-PACK-1.

> **KEY TAKEAWAY:** Re-laid on the re-baselined 4.45 m² / 6.67 m, 61.6 kg aircraft, the wing is **3.427 kg/m²** against the 3.427 layer 1 now carries from this file's v1 — converged (+0.0%, tolerance ±5%); the tail group is 4.722 kg/m² against 4.720 (converged, +0.0%) because the v1 [45w]1 [0]6 tube fails strength on this aircraft's 740 Nm boom moment and the tube is now [45w]1 [0]10 [45w]1, wall 1.44 mm, G 7.6 GPa, 0.648 kg bare; and the pod is 5.05 kg against 5.16 (converged, -2.1%) because the pod shell, now sized as a curved sandwich cylinder between frames (NASA SP-8007, knockdown 0.846) rather than as flat panels, is 2+2 ply / 4 mm PMI (RF 1.13, bound by core crimp N=S; the flat bound would lay 2+2 ply / 5 mm PMI, 0.104 kg heavier; R-LAM-16 validates the method). The four rows this file replaces total **26.04 kg against 26.31 kg (-0.28 kg, -0.5% of MTOW)**. The root joint layer 2 checks (FAILED there: bearing ×1.5 on 189 MPa at 4.0 mm, RF 1.13) **closes on a 5.93 mm lug** (24 quasi-isotropic plies, RF 1.67, 1.072 kg for the eight pads). The balance masses are now this file's (1.080 kg on a 100 mm horn) and `flutter` runs on this file's section, mass line, tails and tube. The thermal finding stands: a light grey skin parked in the Sahel sun at +50 °C soaks to **72.4 °C** and the family's resin (dry Tg 85 °C) keeps a matrix retention of **0.13** there, so the airframe is sized on a resin with **dry Tg ≥ 120 °C** (R-LAM-5), a finish with absorptance ≤ 0.40 (R-LAM-6) and a PMI core. 426 coupons in 19 test types turn these handbook figures into a substantiation.

### 1. The Sahel soak and the resin

Upper-skin energy balance: 1000 W/m² sun normal to the skin, emissivity 0.90, a sky 20 K below ambient, back face adiabatic, Incropera's natural- and forced-convection correlations. In flight at 3,700 m on the hot day the same skin sits at 38.1 °C; the design cases are the soak on the rail (72.4 °C) and the climb-out through +50 °C air (58.1 °C).

| Finish | absorptance | still air (°C) | 2 m/s wind (°C) |
|---|---:|---:|---:|
| matt dark camouflage (olive/charcoal) | 0.90 | 102.6 | 100.8 |
| mid grey | 0.60 | 85.3 | 82.6 |
| light grey (**adopted**) | 0.40 | 72.4 | 69.4 |
| gloss white | 0.25 | 61.3 | 59.0 |

Wet Tg by Chamis at 1.2 % moisture; maximum operating limit = wet Tg − 27.8 K (CMH-17-1G):

| Cure state of the family's resin | dry Tg | wet Tg | MOL | TDS limit | vs 72 °C |
|---|---:|---:|---:|---:|---|
| room cure, no post-cure | 55.0 | 46.8 | 19.0 | 50.0 | **FAILED** |
| post-cured (TDS schedule) | 85.0 | 73.4 | 45.6 | 72.0 | **FAILED** |

Required: wet Tg 100.1 °C → dry Tg 115.1 °C with the light grey finish, 149.2 °C with a dark one.

### 2. Laminae and the allowables chain

| Lamina | UD200 | TW200 | PP125 |
|---|---:|---:|---:|
| cured ply (mm) | 0.247 | 0.247 | 0.120 |
| areal mass (kg/m²) | 0.352 | 0.352 | 0.183 |
| E1 (GPa) | 96.7 | 46.4 | 123.9 |
| E2 (GPa) | 6.12 | 46.42 | 7.46 |
| G12 (GPa) | 2.52 | 2.52 | 3.33 |
| Xt mean (MPa) | 1,567 | 752 | 2,295 |
| Xc mean, kink band (MPa) | 840 | 403 | 915 |

Chain: mean → B-basis (n 18, k_B 1.956) → voids (3%) → Chamis retention on the design resin; cold rows carry the residual of cooling from 100 °C. First-ply values in MPa:

| Environment | T (°C) | matrix retention | cap tension | cap compression | web shear | skin compression | bearing |
|---|---:|---:|---:|---:|---:|---:|---:|
| RTD | 21.0 | 1.00 | 1,269 | 581 | 236 | 71 | 332 |
| CTD | -40.0 | 1.27 | 1,205 | 626 | 228 | 71 | 332 |
| ETW flight | 58.1 | 0.68 | 1,269 | 398 | 187 | 48 | 227 |
| ETW soak | 72.4 | 0.57 | 1,269 | 331 | 156 | 40 | 189 |

| Against layer 2 | this file | layer 2 | ratio |
|---|---:|---:|---:|
| UD cap E (GPa) | 96.7 | `sd.E_UD` 95.0 | 1.02 |
| ±45 E, free (GPa) | 9.1 | `sd.E_WEB` 15.0 | 0.61 |
| ±45 E, restrained (GPa) | 26.5 | `sd.E_WEB` 15.0 | 1.77 |
| ±45 G (GPa) | 22.5 | `sd.G_WEB` 12.0 | 1.87 |
| cap compression (MPa) | 397.6 | `sd.SIG_C_UD` 340.0 | 1.17 |
| cap tension (MPa) | 1,205.3 | `sd.SIG_T_UD` 550.0 | 2.19 |
| web shear, first ply (MPa) | 186.8 | `sd.TAU_WEB` 45.0 | 4.15 |
| bearing, flight ETW (MPa) | 227.1 | `sd.SIG_BRG_WET` 189.0 | 1.20 |
| bearing, soak (MPa) | 189.1 | `sd.SIG_BRG_WET` 189.0 | 1.00 |

The ±45 skin's spanwise modulus is a bound: 9.1 GPa free, 26.5 GPa restrained.

### 3. Wing

Caps to layer 2's stiffness criterion on this laminate's modulus: 108.7 mm² at the root, 15 UD plies dropping outboard, driven by stiffness. Torsion at V_D by the lift offset and C_m0; the governing case (-n limit at V_D) puts 2,259 N/m into the cell. A monolithic ±45 box skin at the root needs ribs at 25 mm even at 4 plies, so the skin and the rib pitch are sized together over sandwich candidates:

| Zone | y (m) | rib pitch (mm) | box skin | RF | nose | aft |
|---|---|---:|---|---:|---|---|
| root | 0.00–0.75 | 600 | 1+1 ply / 2 mm PMI | 1.39 | 1+1 ply / 1 mm PMI | 1+1 ply / 2 mm PMI |
| inner | 0.75–1.78 | 600 | 1+1 ply / 2 mm PMI | 1.72 | 1+1 ply / 1 mm PMI | 1+1 ply / 2 mm PMI |
| mid | 1.78–2.07 | 600 | 1+1 ply / 2 mm PMI | 2.92 | 1+1 ply / 1 mm PMI | 1+1 ply / 2 mm PMI |
| aileron | 2.07–3.34 | 600 | 1+1 ply / 1 mm PMI | 1.16 | 1+1 ply / 1 mm PMI | 1+1 ply / 1 mm PMI |

| Zone | region | chord | planform (m²) | construction | skin mass (kg) |
|---|---|---|---:|---|---:|
| root | nose | 0%–15% | 0.0920 | 1+1 ply / 1 mm PMI | 0.200 |
| root | box | 15%–55% | 0.2453 | 1+1 ply / 2 mm PMI | 0.495 |
| root | aft to TE | 55%–100% | 0.2760 | 1+1 ply / 2 mm PMI | 0.560 |
| inner | nose | 0%–15% | 0.1107 | 1+1 ply / 1 mm PMI | 0.241 |
| inner | box | 15%–55% | 0.2951 | 1+1 ply / 2 mm PMI | 0.595 |
| inner | aft to TE | 55%–100% | 0.3320 | 1+1 ply / 2 mm PMI | 0.674 |
| mid | nose | 0%–15% | 0.0271 | 1+1 ply / 1 mm PMI | 0.059 |
| mid | box | 15%–55% | 0.0722 | 1+1 ply / 2 mm PMI | 0.146 |
| mid | aft to TE | 55%–100% | 0.0813 | 1+1 ply / 2 mm PMI | 0.165 |
| aileron | nose | 0%–15% | 0.1040 | 1+1 ply / 1 mm PMI | 0.226 |
| aileron | box | 15%–55% | 0.2773 | 1+1 ply / 1 mm PMI | 0.531 |
| aileron | aft (fixed) | 55%–75% | 0.1387 | 1+1 ply / 1 mm PMI | 0.266 |
| aileron | aileron | 75%–100% | 0.1733 | 1+1 ply / 2 mm PMI | 0.353 |

Covered planform 4.4500 m² of 4.4500 m² (100.00%). Root fitting on layer 2's 4.0 mm: bearing RF 1.13 against the ×1.5 attachment factor on the ETW soak allowable (189 MPa); the lug that closes it is 5.31 mm, laid as 24 quasi-isotropic twill plies = 5.93 mm (RF 1.67).

| Wing, both, member | kg |
|---|---:|
| spar caps (UD, ply-dropped) | 0.887 |
| webs, front + rear (+/-45 twill, flanged) | 1.544 |
| skins: nose, box, aft (sandwich, by region) | 8.318 |
| ribs (9 per wing incl. root and tip) | 0.973 |
| ailerons (skins, hinge web, hinges, end ribs) | 0.899 |
| root fitting pads, wing side (4) | 0.536 |
| mast-gimbal pylon hardpoints (pad + rib pair) x2 | 0.258 |
| LE/TE shell joints (2-ply overlap strips) | 0.188 |
| adhesive (1.05 m^2 of bond line) | 0.408 |
| paint | 0.730 |
| aileron balance masses (100 mm horn) | 0.509 |
| **wing row** | **15.249** (3.43 kg/m²) |

### 4. Pod, keel and bulkheads

The pod shell is laid on `loft`'s lofted pod, **2.006 m²** (π D L × 0.8718, cited from `fischer26e_loft.py` as a snapshot because loft → install → lam forbids the import) instead of layer 1's handbook 1.841 m²: the real pod adds +0.313 kg, and the pod row is 5.055 kg against the 5.163 kg layer 1 carries (-0.108 kg; A-10). Every pod frame is on loft's cut table (8 stations; longest shell bay 747 mm). R-SD-PACK-1 closes on ONE pack load set (`lam.PACK_LOADS`): the 2.04 kN USAR.561 forward crash on the pack-fwd retention bulkhead (2+2 ply QI / 8 mm PMI), the 6.81 g down case (flight ultimate) on two keel beams spanning loft's retention frames 365 mm apart, and the catapult shoe at the hot-high corner peak (5.885 g, 5.33 kN) through the keel caps, with the pack's 1,333 N share bearing aft on the pack-aft frame. The keel and floor weigh **0.206 kg** (rev 2 spanned layer 1's whole 1,518 mm bay); the two retention frames, 0.166 kg, are inside the pod row. `install` imports the keel into its mounting row and carries only the pack hardware (A-8, A-9).

**Pod shell method.** The longest bay between loft's frames (747 mm) is an orthotropic sandwich cylinder of R 132.7 mm: Donnell's equations on the laminate's ABD (NASA SP-8007 orthotropic form), SP-8007's axial knockdown γ = 1 − 0.901 (1 − e^−φ), its sandwich reduction (shear crimping N = S when V ≥ 1), shear on the flat Seydel value, Rc + Rs² = 1 (Bruhn C9). Batdorf Z = 157.1 on the laid wall; R/t_eq = 9.0 is a thick wall, below the band SP-8007's curve was fitted on. Ultimate loads at the carry-through: Nx 58.1 kN/m, q 9.3 kN/m. The flat quarter-circumference panel is kept as the conservative bound; the curved allowable exceeds it on every laminate (selfcheck) and reduces to it as R → ∞. The next lighter shell, 2+2 ply / 3 mm PMI, stops at RF 0.91 on core crimp N=S: below the laid shell it is the face and the core, not the curvature, that bind.

| shell | laminate | kg/m² | N_cr flat (kN/m) | γ | N_cr curved (kN/m) | RF flat | RF curved | binds |
|---|---|---:|---:|---:|---:|---:|---:|---|
| handling floor | 1+1 ply / 3 mm PMI | 1.059 | 22.9 | 0.820 | 48.0 | 0.38 | 0.62 | wrinkling |
| next lighter | 2+2 ply / 3 mm PMI | 1.762 | 35.9 | 0.828 | 55.6 | 0.60 | 0.91 | core crimp N=S |
| **laid (curved)** | 2+2 ply / 4 mm PMI | 1.814 | 48.8 | 0.846 | 69.0 | 0.82 | 1.13 | core crimp N=S |
| flat bound | 2+2 ply / 5 mm PMI | 1.866 | 62.0 | 0.859 | 82.5 | 1.04 | 1.24 | wrinkling |

| Pod member | kg |
|---|---:|
| shell (loft's pod, 2.006 m^2, 2+2 ply / 4 mm PMI) | 3.639 |
| ring frames (4 x 2 ply on loft's stations + the pack-aft retention frame, 5 ply) | 0.182 |
| gimbal/pack bulkhead = loft's pack-fwd retention frame (2+2 ply QI / 8 mm PMI) | 0.078 |
| pusher/motor bulkhead (2+2 ply QI / 5 mm PMI) | 0.072 |
| wing carry-through (caps, web, 2 frames, 4 fitting pads) | 0.762 |
| catapult-shoe hardpoint (8 plies QI pad) | 0.036 |
| cutout doublers (pack hatch, gimbal well) | 0.038 |
| adhesive (0.22 m^2) | 0.087 |
| paint | 0.160 |
| **pod row** | **5.055** |

### 5. Booms and tails

The tube must carry layer 2's boom moment at first ply and SP-8007 buckling, hold layer 2's EI (6,260 Nm²), and be wound (at least 1 woven ±45 layer a side — the v1 A-36 decision; a pultruded all-0° tube has G 3.33 GPa). The adopted tube is [45w]1 [0]10 [45w]1, wall 1.44 mm, G 7.6 GPa, 0.648 kg bare; the v1 [45w]1 [0]6 tube fails strength on this aircraft's 740 Nm boom moment. `flutter` runs the tail on it and publishes the G its requirement closes at; R-LAM-10 accepts the tube at GJ ≥ 788 Nm² (the B-basis of the prediction).

| Tail group member | kg |
|---|---:|
| h-tail + elevator (between the booms) | 1.704 |
| fins + rudders (2) | 1.651 |
| booms (2), roll-wrapped prepreg | 1.297 |
| boom sockets (2 bonded QI sleeves) | 0.171 |
| tail posts (2) | 0.085 |
| boom paint | 0.049 |
| balance masses (elevator, 2 rudders) | 0.571 |
| **tail row** | **5.527** |

### 6. Bonded joints

Adhesive design 11.5 MPa at the flight ETW and 8.2 MPa at the soak; overlap by Hart-Smith (q/τ + 6/λ).

| Joint | q (kN/m) | environment | required (mm) | laid (mm) | |
|---|---:|---|---:|---:|---|
| spar cap into root-fitting pad (double lap) | 357.2 | ETW flight | 61.2 | 198.5 | met |
| front web flange to box skin, root | 18.6 | ETW flight | 6.4 | 15.0 | met |
| upper/lower shell joint, torsion shear flow | 2.3 | ETW flight | 4.2 | 20.0 | met |
| boom into wing socket (root moment) | 376.9 | ETW flight | 57.6 | 57.6 | met |
| keel to pod shell, launch shoe load | 5.5 | ETW soak | 12.5 | 20.0 | met |
| pack-aft retention frame to shell (launch) | 1.6 | ETW soak | 11.6 | 15.0 | met |
| gimbal bulkhead to shell (pack crash) | 2.4 | ETW soak | 9.1 | 15.0 | met |

### 7. RE-BASELINE 2 convergence

Tolerance ±5%, the first-article weighing band (R-LAM-14):

| Figure | unit | this file | layer 1 snapshot | Δ | verdict | layer-1 symbol |
|---|---|---:|---:|---:|---|---|
| wing areal density | kg/m^2 | 3.427 | 3.427 | +0.000 (+0.0%) | CONVERGED | `pd.WING_KG_M2` |
| wing row | kg | 15.249 | 15.249 | +0.001 (+0.0%) | CONVERGED | `pd.WING_KG_M2 x S_REF` |
| pod row | kg | 5.055 | 5.163 | -0.108 (-2.1%) | CONVERGED | `pd.pod_mass(L_POD)`; rev 3: laid on loft's 2.006 m^2 (A-10); on pd's handbook 1.841 m^2 it would be 4.742 kg |
| tail areal density | kg/m^2 | 4.722 | 4.720 | +0.002 (+0.0%) | CONVERGED | `pd.BOOM_TAIL_KG_M2` |
| tail row | kg | 5.527 | 5.525 | +0.003 (+0.0%) | CONVERGED | `BOOM_TAIL_KG_M2 x tail area` |
| pack keel + floor | kg | 0.206 | 0.379 | -0.173 (-45.7%) | **DIFFERS** | `pd.STRUCT_PACK_FRAC x pack`; NOT like for like: the row is lam's keel + install's hardware (install.PACK_STRUCT_MASS publishes it); the retention frames are in the pod row (A-8/A-9) |


| `pd.MASS_ITEMS` row | layer 1 (kg) | this file (kg) | Δ (kg) |
|---|---:|---:|---:|
| wing structure incl. ailerons | 15.249 | 15.249 | +0.001 |
| fuselage pod | 5.163 | 5.055 | -0.108 |
| tail booms + empennage | 5.525 | 5.527 | +0.003 |
| pack mounting + crash retention | 0.379 | 0.206 | -0.173 |
| **total** | **26.315** | **26.037** | **-0.278** |

### 8. Coupon programme

| Test | standard | laminate | conditions | each | total | acceptance |
|---|---|---|---|---:|---:|---|
| UD 0-deg tension | ASTM D3039 | [0]4 UD200 | RTD, CTD, ETW | 18 | 54 | B-basis >= 1269 / 1205 / 1269 MPa |
| UD 0-deg compression (CLC) | ASTM D6641 | [0]8 UD200 | RTD, CTD, ETW | 18 | 54 | B-basis >= 581 / 626 / 398 MPa |
| +/-45 in-plane shear | ASTM D3518 | [45]4 TW200 | RTD, CTD, ETW | 18 | 54 | G12 mean >= 2.52 GPa RTD; S12 B-basis >= 26 MPa ETW |
| UD 90-deg tension | ASTM D3039 | [90]8 UD200 | RTD, ETW | 6 | 12 | mean Yt >= 35 MPa RTD |
| twill tension / compression | D3039 / D6641 | [0]4 TW200 | RTD, ETW | 12 | 24 | mean E >= 46.4 GPa; Xc mean >= 403 MPa RTD |
| open-hole tension | ASTM D5766 | [0/45]2s TW200 | RTD, CTD, ETW | 6 | 18 | OHT/unnotched >= 0.55 |
| bearing, double shear | ASTM D5961 A | [0/45]4s TW200 | RTD, ETW flight, ETW soak | 18 | 54 | B-basis >= 332 / 227 / 189 MPa |
| short-beam shear (process control) | ASTM D2344 | [0]12 UD200 | RTD | 18 | 18 | per batch; mean within 10% of the qualification mean |
| DMA Tg, dry and wet | ASTM D7028 | [0]8 UD200 | dry, wet | 3 | 6 | dry Tg >= 120 C, wet Tg >= 100.1 C (R-LAM-5) |
| moisture uptake travellers | ASTM D5229 | [0/45]2s TW200 | 85% RH | 6 | 6 | equilibrium <= 1.2 % |
| fibre volume and voids | ASTM D3171 | every panel | as made | 9 | 9 | Vf >= 0.45, voids <= 3%, ply 0.247 mm +/-10% |
| sandwich flatwise tension | ASTM C297 | 1+1 TW / 2 mm PMI | RTD, ETW soak | 6 | 12 | failure in the core, not the bond |
| sandwich core shear (flexure) | ASTM C393 | 1+1 TW / 5 mm PMI | RTD, ETW soak | 6 | 12 | core shear >= 0.46 MPa soaked |
| sandwich edgewise compression | ASTM C364 | root box skin | ETW flight | 6 | 6 | failure load >= 4.0 kN/m (root Nx, ultimate) |
| adhesive lap shear, composite | ASTM D5868 | TW200 adherends | RTD, CTD, ETW | 18 | 54 | B-basis >= 11.5 MPa flight ETW, 8.2 MPa soak |
| thermal cycling + microcracks | CMH-17 practice | boom stack + [45]4 UD | -40 C <-> soak | 6 | 6 | 200 cycles: no transverse cracks in woven plies; residual tension >= 90% RTD |
| UD tension-tension fatigue R 0.1 | ASTM D3479 | [0]4 UD200 | RTD | 18 | 18 | S-N slope no worse than the slope `flutter` assumed (R-FLUT-FAT-1) |
| boom tube torsion + 4-pt bending | supplier / ASTM D5448 | the delivered tube | RTD, ETW flight | 3 | 6 | GJ >= 788 Nm^2 (B-basis of the prediction), EI >= 6,260 Nm^2; `flutter`'s R-FLUT-BOOM-G floor |
| root-fitting joint element | element test | cap + 24-ply pad + 4 x M8 | ETW soak | 3 | 3 | no bearing yield below 1.5 x 21.43 kN |

**426 specimens.**

### 9. Upstream findings and requirements

| File | symbol | layer value | corrected | consequence |
|---|---|---|---|---|
| `fischer26e_sd.py` | `MIN_PLY_WET x RHO_CFRP` | 0.30 mm x 1,500 = 0.450 kg/m^2 | 0.247 mm x 1,424 = 0.352 kg/m^2 | a 200 g/m^2 ply at Vf 0.45; layer 2's pair is not one laminate and over-weighs every ply |
| `fischer26e_sd.py` | `G_WEB` | 12.0 GPa | 22.5 GPa | +/-45 twill by CLT; every GJ on the old figure is low |
| `fischer26e_sd.py` | `E_WEB` | 15.0 GPa | 9.1 free .. 26.5 restrained | a band, not a value; the web-buckling rule on E_WEB is replaced by Seydel on D |
| `fischer26e_sd.py` | `SIG_BRG_WET` | 189 MPa | 227 flight / 189 soak | layer 2 now carries this file's soak value (CONVERGED); its root joint at T_FITTING 4.0 mm is RF 1.13 vs x1.5 -> closed HERE by a 5.93 mm lug (RF 1.67) |
| `fischer26e_sd.py` | `T_FITTING (root)` | 4.0 mm | 5.93 mm (24 plies QI) | bearing x1.5 on 189 MPa MET; 1.072 kg of pads |
| `fischer26e_sd.py` | `SIG_C_UD / SIG_T_UD / TAU_WEB` | 340 / 550 / 45 MPa | 398 / 1205 / 187 MPa | conservative; the spar is stiffness-sized so nothing moves |
| `fischer26e_sd.py` | `E_TUBE / SIG_TUBE (boom)` | 110 GPa, G unstated | [45w]1 [0]10: 106.1 GPa, G 7.6, wall 1.44 mm | the tube is a wound laminate; `flutter` runs the tail on it |
| `fischer26e_pd.py` | `pd.WING_KG_M2` | 3.427 kg/m^2 | 3.427 kg/m^2 | CONVERGED (+0.000 kg/m^2, +0.0%; tolerance +/-5%) |
| `fischer26e_pd.py` | `pd.WING_KG_M2 x S_REF` | 15.249 kg | 15.249 kg | CONVERGED (+0.001 kg, +0.0%; tolerance +/-5%) |
| `fischer26e_pd.py` | `pd.pod_mass(L_POD)` | 5.163 kg | 5.055 kg | CONVERGED (-0.108 kg, -2.1%; tolerance +/-5%) — rev 3: laid on loft's 2.006 m^2 (A-10); on pd's handbook 1.841 m^2 it would be 4.742 kg |
| `fischer26e_pd.py` | `pd.BOOM_TAIL_KG_M2` | 4.720 kg/m^2 | 4.722 kg/m^2 | CONVERGED (+0.002 kg/m^2, +0.0%; tolerance +/-5%) |
| `fischer26e_pd.py` | `pd.STRUCT_PACK_FRAC x pack` | 0.379 kg | 0.206 kg | DIFFERS (-0.173 kg, -45.7%; tolerance +/-5%) — NOT like for like: the row is lam's keel + install's hardware (install.PACK_STRUCT_MASS publishes it); the retention frames are in the pod row (A-8/A-9) |
| `fischer26e_sd.py (family resin)` | `the allowables' resin` | dry Tg 85 C, MOL 45.6 C | dry Tg >= 115.1 C | soak 72.4 C: matrix retention 0.13 |

| Requirement | acceptance |
|---|---|
| **R-LAM-1** | process: every panel Vf >= 0.45, voids <= 3% (ASTM D3171), cured ply 0.247 mm +/-10% |
| **R-LAM-2** | UD B-basis >= 398 MPa compression and 1205 MPa tension at the flight ETW (58 C wet) |
| **R-LAM-3** | +/-45 shear: G12 >= 2.52 GPa mean RTD; web first-ply >= 187 MPa |
| **R-LAM-4** | bearing B-basis >= 227 MPa flight ETW, 189 MPa soak (ASTM D5961) |
| **R-LAM-5** | laminating resin dry Tg >= 120 C and wet Tg >= 100.1 C by DMA (ASTM D7028); the family's resin (85 C) FAILS |
| **R-LAM-6** | external finish solar absorptance <= 0.40 (ASTM E903); a dark finish needs dry Tg >= 149 C |
| **R-LAM-7** | PMI core (not PVC) rated >= 103 C; core shear >= 0.46 MPa at the soak (ASTM C393) |
| **R-LAM-8** | adhesive lap shear B-basis >= 11.5 MPa flight, 8.2 MPa soak; Tg >= 100 C dry |
| **R-LAM-9** | 200 cycles -40 C <-> 72 C: no microcracks in woven plies, residual >= 90% RTD |
| **R-LAM-10** | tube [45w]1 [0]10 [45w]1: GJ >= 788 Nm^2 (B-basis), EI >= 6,260 Nm^2 measured (closes R-FLUT-BOOM-G) |
| **R-LAM-11** | a lighter face fabric (100 g/m^2) is worth 3.21 kg if its sandwich passes the C364 panel test |
| **R-LAM-12** | root box-skin sandwich edgewise compression >= 4.0 kN/m at the flight ETW (ASTM C364) |
| **R-LAM-13** | root-fitting element: no bearing yield below 1.5 x 21.43 kN on the 5.93 mm lug at the ETW soak condition |
| **R-LAM-14** | first articles weigh within +/-5%: wing pair 15.25 kg, pod 5.05 kg, tail group 5.53 kg, keel 0.21 kg |
| **R-LAM-15** | the coupon programme of section 8: 426 specimens, 19 test types |
| **R-LAM-16** | VALIDATES THE CURVED-SHELL METHOD the pod is sized on: a 2+2 ply / 4 mm PMI pod barrel of pd's 265 mm, >= 2 bays of 747 mm (loft's longest), with the pack-hatch cutout, soaked to 72 C wet, 4-point bending to the ultimate 1,607 Nm with 1,947 N shear, crown gauged: no buckling, crimping or wrinkling below ultimate AND measured onset Nx >= the method's 69.0 kN/m (SP-8007 gamma 0.846, core-crimping-limited). A fail reverts the shell to the flat bound 2+2 ply / 5 mm PMI (+0.104 kg). Coupons with it: soaked core G_c >= 13.7 MPa (crimping), sandwich edgewise compression (ASTM C364) on the next lighter shell to measure wrinkling; a pass on the 1+1 ply / 3 mm PMI floor would release 1.51 kg |

### Calculator listing

```
========================================================================================
FISCHER 26E — LAYER 3: COMPOSITE LAMINATES, ALLOWABLES, STRUCTURAL DETAIL (`lam`)
========================================================================================

========================================================================================
1. ENVIRONMENT — the skin in the Sahel sun, and the resin it has to live in
========================================================================================
  upper wing skin at +50 C ambient (layer 1's envelope), sun 1000 W/m^2 normal, emissivity 0.90,
  sky 20 K below ambient, back face adiabatic, characteristic length MAC/2 = 343 mm:
  finish                                     alpha  still air C  2 m/s wind C
  matt dark camouflage (olive/charcoal)       0.90        102.6         100.8
  mid grey                                    0.60         85.3          82.6
  light grey                                  0.40         72.4          69.4  <- ADOPTED
  gloss white                                 0.25         61.3          59.0
  in flight at 3,700 m on the +35 K day (+25.9 C), 20.0 m/s TAS, same finish: 38.1 C — the
  airflow takes the soak away in flight; the design case is the aircraft parked on the rail and
  then launched at 4.02 g. ETW DESIGN TEMPERATURE 72.4 C (light grey, still air).

  resin EPIKOTE MGS L285/H285, moisture 1.2 % at 85 % RH (ASSUMED); wet Tg by Chamis; maximum
  operating limit MOL = wet Tg - 27.8 K (CMH-17-1G, 50 degF):
  cure state                      dry Tg  wet Tg    MOL  TDS max   vs 72 C  vs dark
  room cure, no post-cure           55.0    46.8   19.0     50.0    FAILED   FAILED
  post-cured (TDS schedule)         85.0    73.4   45.6     72.0    FAILED   FAILED
  the MOL rule asks a WET Tg of 100.1 C at the adopted finish -> a DRY Tg of 115.1 C; under the
  dark finish (102.6 C) a dry Tg of 149.2 C. Neither cure state of the family's resin reaches
  it:
  the room-cure laminate's TDS limit is the envelope's ambient itself (50 C) before any sun, and
  the post-cured one sits -26.7 K from the adopted-finish soak on the MOL rule. FINDING: the
  airframe needs an elevated-temperature post-cure or a higher-Tg laminating system with a
  measured DRY Tg >= 115.1 C (R-LAM-5). This file SIZES the airframe on a resin of dry Tg 120 C
  (the requirement on a 5 C step), stress-free at 100 C after its post-cure, and shows in
  section 2 what the family's resin would keep. Two ETW design temperatures: the SOAK 72.4 C
  (rail, launch, ground loads) and the FLIGHT 58.1 C (climb-out at 1.3 V_S1 in +50 C air:
  gusts).
  foam core: an H-grade PVC is rated to 70 C continuous -> OUTSIDE at the adopted finish,
  OUTSIDE under the dark one; a PMI core (130 C) closes both (R-LAM-7).

========================================================================================
2. LAMINAE, LAMINATES AND THE ALLOWABLES CHAIN
========================================================================================
  fibre Toray T700S (E 230 GPa, 4,900 MPa, 1,800 kg/m^3, datasheet); resin EPIKOTE MGS L285/H285
  (E 3.0 GPa, TDS)
  wet layup at Vf 0.45, voids 3% (ASSUMED, bagged); prepreg tube at Vf 0.58
  lamina                                  UD200      TW200      PP125
  cured ply thickness mm                  0.247      0.247      0.120
  areal mass kg/m^2                       0.352      0.352      0.183
  density kg/m^3                          1,424      1,424      1,528
  E1 GPa                                   96.7       46.4      123.9
  E2 GPa                                   6.12      46.42       7.46
  G12 GPa                                  2.52       2.52       3.33
  nu12                                    0.272      0.032      0.259
  Xt MPa (mean)                           1,567        752      2,295
  Xc MPa (kink band)                        840        403        915
  Yt MPa                                     35        752         35
  S12 MPa                                    55         55         55
  alpha1 1e-6/K                            0.52      23.14       0.17
  alpha2 1e-6/K                           45.76      23.14      38.04
  layer 2's ply: 0.30 mm at 1,500 kg/m^3 = 0.450 kg/m^2 — 1.28x a 200 g/m^2 ply at Vf 0.45 (it
  implies 44% fibre by mass at a thickness that implies Vf 0.37; the two do not describe one
  laminate — UPSTREAM FINDING)

  laminate moduli (RTD) against layer 2's constants:
    cap [0]n, E_x                                  96.7 GPa   sd.E_UD  95.0  ratio  1.02
    +/-45 twill, E_x FREE (sigma_y = 0)             9.1 GPa   sd.E_WEB  15.0  ratio  0.61
    +/-45 twill, E_x RESTRAINED (eps_y = 0)        26.5 GPa   sd.E_WEB  15.0  ratio  1.77
    +/-45 twill, G_xy                              22.5 GPa   sd.G_WEB  12.0  ratio  1.87
    quasi-iso twill [0/45]s, E_x                   32.9 GPa
    quasi-iso twill [0/45]s, G_xy                  12.5 GPa
  the +/-45 skin's spanwise modulus is BOUNDED: 9.1 GPa free, 26.5 GPa restrained (nu_xy 0.81: a
  +/-45 laminate stiffens 2.9x when the ribs and caps stop it necking). Layer 2's single E_WEB
  15 GPa lies inside the band; its G_WEB 12 GPa is 0.53x the laminate's — every GJ built on it
  (layer 2's divergence, `flutter`'s torsion modes) is conservative by that.

  THE KNOCKDOWN CHAIN — mean -> B-basis (n 18, k_B 1.956, CV 8% fibre / 10% matrix) -> voids (3%
  vs 1% reference: fibre x0.960, matrix x0.860) -> environment (Chamis, dry Tg 120 C, wet Tg
  104.5 C). Cold rows carry the residual of cooling from 100 C to -40 C (dT -140 K).
  environment     T C  matrix   cap t   cap c  web tau  skin c   QI t  bearing   MPa, first ply
  RTD mean       21.0    1.00    1567     840      318     103    408      480
  RTD            21.0    1.00    1269     581      236      71    320      332
  CTD           -40.0    1.27    1205     626      228      71    308      332
  ETW flight     58.1    0.68    1269     398      187      48    296      227
  ETW soak       72.4    0.57    1269     331      156      40    287      189
  governing criterion (ETW flight): cap tension max strain, cap compression Tsai-Wu, web shear
  max strain, skin compression Tsai-Wu (Tsai-Wu's interaction bites where two stresses act
  together)

  DESIGN ALLOWABLES (the lowest over RTD / CTD / ETW flight) against layer 2's:
    UD cap compression                    398 MPa   sd.SIG_C_UD       340   ratio  1.17
    UD cap tension                       1205 MPa   sd.SIG_T_UD       550   ratio  2.19
    +/-45 web shear (first ply)           187 MPa   sd.TAU_WEB         45   ratio  4.15
    bearing, ETW flight                   227 MPa   sd.SIG_BRG_WET    189   ratio  1.20
    bearing, ETW soak (rail loads)        189 MPa   sd.SIG_BRG_WET    189   ratio  1.00
  layer 2's TAU_WEB is a MATRIX shear figure (it is the lamina S12 class); a +/-45 web carries
  shear in its fibres, and its first-ply strength is 4.2x that — the web is buckling- and
  gauge-sized, not strength-sized, which layer 2 already found. The family's resin (dry Tg 85 C)
  keeps a matrix retention of 0.49 at the flight ETW and 0.13 at the soak: on the rail in the
  Sahel it has no matrix left to design with. That is the whole of R-LAM-5.
  cold residuals at -40 C (dT -140 K from stress-free): Tsai-Wu index of the residual alone
    +/-45 from UD 2.32 +/-45 from twill 0.00 (a twill ply is modelled as one balanced ply: its
    intra-ply residual is not resolved; R-LAM-9 thermal-cycles it and counts microcracks)

========================================================================================
3. WING — caps, webs, a skin whose core and rib pitch are sized together, and the mass
========================================================================================
  loads: layer 2's Schrenk at ultimate (+6.81 g), root M 2,221 Nm, V 1,508 N; depth at the caps
  103.6 mm (layer 2)
  CAPS (30 mm wide, UD200 at 0.247 mm/ply):
    stiffness 108.7 mm^2 (layer 2's 110.6 on E 95 -> this E 96.7 GPa) strength 53.9 mm^2 (on 398
    MPa, the lowest of RTD/CTD/ETW flight) crippling 75.0 -> 108.7 mm^2, driven by stiffness
    ply-drop schedule (plies per cap @ from y, m): 15@0.00 14@0.08 13@0.18 12@0.30 11@0.40
        10@0.53 9@0.65 8@0.80 7@0.95 6@1.10 5@1.28 4@1.48
    root as laid 15 plies = 111.1 mm^2: 193 MPa at ultimate vs 398 -> MS +1.06; tip deflection
    at limit (caps only, layer 2's rule) 167 mm — the same stiffness target, re-laid on this
    laminate's modulus
  TORSION at V_D 24.05 m/s EAS, ultimate, about the EA at 35% c (Cm0 -0.1, lift at 25% c):
    +n limit at V_D        root torque    +60.7 Nm
    1 g at V_D             root torque    -50.2 Nm
    -n limit at V_D        root torque   -153.1 Nm
    governing -n limit at V_D: shear flow 2,259 N/m in a 338.9 cm^2 cell (15%-55% c)
  WEBS (+/-45 twill, 0.247 mm/ply, floor 3 plies = layer 2's minimum), strength on 187 MPa,
      Seydel buckling:
    y  0.00 m: front 5 plies (h 92.4 mm, V   1508 N)   rear 3 plies (h 85.6 mm)
    y  0.83 m: front 4 plies (h 82.0 mm, V   1030 N)   rear 3 plies (h 76.0 mm)
    y  1.67 m: front 3 plies (h 71.6 mm, V    636 N)   rear 3 plies (h 66.4 mm)
    y  2.50 m: front 3 plies (h 61.2 mm, V    266 N)   rear 3 plies (h 56.7 mm)
    y  3.34 m: front 3 plies (h 50.8 mm, V      3 N)   rear 3 plies (h 47.1 mm)
  BOX SKIN — monolithic [45]n between ribs, at the root (+6.81 g, restrained modulus, ETW
      flight):
    rib pitch needed: [45]2 none  [45]3 none  [45]4 25 mm  [45]5 35 mm  [45]6 40 mm  [45]8 65 mm
        [45]10 95 mm (search floor 20 mm)
    a thin monolithic box skin ([45]2, [45]3) closes at no rib pitch the search allows at the
    root ultimate load: a sailplane-class 2-ply skin at a 100-200 mm rib pitch is buckled at
    ultimate, and the box skin below is a sandwich.
  SANDWICH SKIN — core PMI foam, 51 kg/m^3 class (Rohacell 51 WF), 0.10 kg/m^2 resin per bonded
  face, face wrinkling at 0.5 (E_f E_c G_c)^1/3; Rc + Rs^2 = 1; the lightest skin + rib system
  per zone, governed at its inboard end:
  (n+n/c = plies per face / PMI core; RF on compression + shear together)
  zone             y m ribs mm   box skin    RF  Nx N/m Nxy N/m       nose    RF        aft
      RF
  root     0.00- 0.75     600    1+1/2mm  1.39    4038    2259    1+1/1mm  1.92    1+1/2mm  2.05
  inner    0.75- 1.78     600    1+1/2mm  1.72    4082    1877    1+1/1mm  2.17    1+1/2mm  2.37
  mid      1.78- 2.07     600    1+1/2mm  2.92    3260    1253    1+1/1mm  3.28    1+1/2mm  3.87
  aileron  2.07- 3.34     600    1+1/1mm  1.16    3320    1057    1+1/1mm  5.61    1+1/1mm  4.80
  with a sandwich shell the ribs are not buckling-driven: every zone runs to the 600 mm cap of
  the search (ASSUMED: hinge brackets and shape-holding), and the skin is at its handling
  minimum — one ply a face. The WING IS MINIMUM-GAUGE; a 100 g/m^2 face fabric would save 3.21
  kg (R-LAM-11).

  REGION TABLE — chord x span, one semi-span; construction and skin mass (both surfaces):
  zone    region             chord  area m^2            construction  kg/m^2      kg
  root    nose            0%- 15%    0.0920      1+1 ply / 1 mm PMI   0.955   0.200
  root    box            15%- 55%    0.2453      1+1 ply / 2 mm PMI   1.007   0.495
  root    aft to TE      55%-100%    0.2760      1+1 ply / 2 mm PMI   1.007   0.560
  inner   nose            0%- 15%    0.1107      1+1 ply / 1 mm PMI   0.955   0.241
  inner   box            15%- 55%    0.2951      1+1 ply / 2 mm PMI   1.007   0.595
  inner   aft to TE      55%-100%    0.3320      1+1 ply / 2 mm PMI   1.007   0.674
  mid     nose            0%- 15%    0.0271      1+1 ply / 1 mm PMI   0.955   0.059
  mid     box            15%- 55%    0.0722      1+1 ply / 2 mm PMI   1.007   0.146
  mid     aft to TE      55%-100%    0.0813      1+1 ply / 2 mm PMI   1.007   0.165
  aileron nose            0%- 15%    0.1040      1+1 ply / 1 mm PMI   0.955   0.226
  aileron box            15%- 55%    0.2773      1+1 ply / 1 mm PMI   0.955   0.531
  aileron aft (fixed)    55%- 75%    0.1387      1+1 ply / 1 mm PMI   0.955   0.266
  aileron aileron        75%-100%    0.1733      1+1 ply / 2 mm PMI   1.007   0.353
  covered planform 4.4500 m^2 of 4.4500 (both wings) = 100.00%

  ROOT FITTING (layer 2: 4 x M8 double shear, cap load 21.43 kN ultimate):
    on layer 2's 4.0 mm: bearing 167 MPa vs 189 (ETW soak, the lower of flight 227 and soak 189:
    the pad is launched soaked into the climb-out gust field) -> RF 1.13 against the x1.5
    attachment factor -> FAILED (layer 2 publishes the same verdict on its SIG_BRG_WET); on the
    flight value alone RF 1.36
    LUG THICKNESS that closes it: t >= x1.5 P / (n d sigma) = 5.31 mm (4.42 on the flight value)
    -> laid as 24 plies [0/45]s twill = 5.93 mm: bearing 113 MPa, RF 1.67 -> MET; shear-out 19
    MPa vs 98, net tension 57 vs 158 (open hole)
    pad 80 x 199 mm incl. a 20:1 ramp, 134 g each; 8 pads (4 on the wing roots, 4 in the
    carry-through) 1.072 kg
  MAST-GIMBAL PYLON at y 1.501 m: 0.60 kg, 120 mm below the wing: vertical 40 N, forward crash
      79 N, moment 9.5 Nm
    4 x M5 inserts at 60 mm: bolt shear 22 N, tension 89 N -> pad 4 plies QI (0.99 mm; bearing
    needs 0.03, pull-through 0.16)
    130 mm square pad + rib pair: 129 g per wing

  WING MASS, both wings, ply-built:
    spar caps (UD, ply-dropped)                           0.887 kg
    webs, front + rear (+/-45 twill, flanged)             1.544 kg
    skins: nose, box, aft (sandwich, by region)           8.318 kg
    ribs (9 per wing incl. root and tip)                  0.973 kg
    ailerons (skins, hinge web, hinges, end ribs)         0.899 kg
    root fitting pads, wing side (4)                      0.536 kg
    mast-gimbal pylon hardpoints (pad + rib pair) x2      0.258 kg
    LE/TE shell joints (2-ply overlap strips)             0.188 kg
    adhesive (1.05 m^2 of bond line)                      0.408 kg
    paint                                                 0.730 kg
    structure                                            14.741 kg
    aileron balance masses (2 x 254 g, 100 mm horn)       0.509 kg
    WING ROW                                             15.249 kg = 3.427 kg/m^2
    layer 1 row 'wing structure incl. ailerons' 15.249 kg at 3.427 kg/m^2 -> +0.001 kg (1.000x);
        servos are `dyn`'s row, not here
  balance: each aileron 0.449 kg, static moment 25.4 g m about the hinge (skins at mid aileron
  chord, end ribs at c/3) -> 254 g on the 100 mm horn (R-FLUT-AIL-BAL is `flutter`'s
  requirement; the mass is this laminate's).
  the skins are 56% of the structure: a sandwich over 9.12 m^2 of wetted shell.
  STIFFNESS AND MASS LINE for `flutter` (wing_section_stiffness, wing_line_members,
  WING_POINTS): root EI 67,094-82,966 Nm^2 (skin free .. restrained), GJ 65,054 Nm^2 on G 22.5
  GPa; the line integrates to 15.249 kg against the row's 15.249 (-0.00%).

========================================================================================
4. POD — shell, frames, the pack keel, the bulkheads that take the crash, the hardpoints
========================================================================================
  the pod: 2.76 m x 265 mm equivalent (pd). The shell is laid on LOFT's lofted pod, 2.006 m^2 =
  pi D L x 0.8718 (the fraction CITED from fischer26e_loft.py, SWET['pod'], as a snapshot: loft
  -> install -> lam forbids the import), not layer 1's handbook 1.841 m^2 (pi D L x 0.8000,
  recovered from pd.drag_polar): +9.0% of area, the turret bulge and the section loft draws
  (A-10). loft is not loaded in this run: the snapshot stands. pack block 316 x 181 x 153 mm
  between loft's retention frames 365 mm apart (x 0.482 .. 0.848 m). All pod loads are
  rail/ground loads: SOAK allowables.
  FRAMES on loft's cut table (8 stations, CITED fischer26e_loft.py FRAMES):
    x  0.079 m  turret fwd              ring
    x  0.361 m  turret aft              ring
    x  0.482 m  pack fwd (retention)    pack-fwd bulkhead
    x  0.848 m  pack aft (retention)    pack-aft frame
    x  1.595 m  wing front pick-up      carry-through
    x  1.991 m  wing rear pick-up       carry-through
    x  2.266 m  hatch fwd               ring
    x  2.728 m  hatch aft               ring
    bays 122..747 mm; the shell is checked on the longest (pack aft (retention) -> wing front
        pick-up) with the carry-through loads (conservative: the two need not coincide)
  THE PACK LOAD SET (one set for every pack laminate; `install` reads it):
    (1) forward crash, USAR.561 9 g x 1.5 on 15.39 kg = 2.04 kN -> the pack-fwd retention
        bulkhead
    (2) down, 6.81 g ultimate = max(flight 4.54, crash 4.5) x 1.5 (flight ultimate governs) =
        1.03 kN -> keel + floor
    (3) catapult shoe at the hot-high corner PEAK, 5.885 g (sd 4b; rev 2 used the sea-level mean
        4.016 g): 5.33 kN
        on the aircraft through the shoe into the keel caps; the pack's share 1333 N AFT on the
            pack-aft frame (889 N limit, every launch)
  SHELL: bending and shear at the carry-through (x 1.541 m) from the pod's own items at 6.81 g
      ultimate:
    forward 1607 Nm, aft 567 Nm, shear 1947 N, 50% of the section left by the cutouts: Nx 58.1
    kN/m at the crown, q 9.3 kN/m at the neutral axis (both taken on the same bay). METHOD
    (R-LAM-16 validates it): the 747 mm bay between two of loft's frames is an orthotropic
    sandwich CYLINDER of R 132.7 mm (pd.D_POD_EQ) — Donnell's equations on lam's ABD, min over m
    axial half-waves and n circumferential waves (NASA SP-8007), knocked down by SP-8007's axial
    gamma = 1 - 0.901 (1 - e^-phi), phi = sqrt(R / (D11 D22/E11 E22)^(1/4)) / 29.8, then
    SP-8007's sandwich reduction (V = gamma Ncl / 2S; N = gamma Ncl (1 - V/2), or N = S, shear
    crimping, for V >= 1); shear on the flat Seydel value (curvature NOT credited in shear),
    interaction Rc + Rs^2 = 1 (Bruhn C9); face strength and wrinkling cap it exactly as before.
    The bending knockdown (0.875 on the laid wall, against 0.846 axial) is not credited: the
    cutouts break the ring.
    VALIDITY: Batdorf Z = L^2 sqrt(1-nu^2)/(R t_eq) 157.1 on the laid wall (> 1: the curvature
    governs, not the plate); R/t_eq 9.0 (t_eq = sqrt(12) (D11 D22/E11 E22)^(1/4) = 14.7 mm) is a
    THICK wall, below the R/t band SP-8007's knockdown curve was drawn through; there the fit
    tends to 1 and the band is extrapolated. At the design point V = 2.21 >= 1: the allowable is
    the core's shear-crimping load S = G_c d^2/t_c (69.0 kN/m), independent of gamma — the
    knockdown does not set the margin.
  shell                kg/m^2 Ncr flat gamma  Ncl cyl  Ncr cyl  RF fl  RF cv   curved binds
                                  kN/m           kN/m     kN/m
  1+1 ply / 3 mm PMI    1.059     22.9 0.820    132.5     48.0   0.38   0.62   wrinkling
  1+1 ply / 4 mm PMI    1.111     33.8 0.839    177.1     61.6   0.57   0.62   wrinkling
  1+1 ply / 5 mm PMI    1.163     45.3 0.853    222.8     75.2   0.62   0.62   wrinkling
  1+1 ply / 6 mm PMI    1.215     57.4 0.863    268.7     88.9   0.62   0.62   wrinkling
  2+2 ply / 1 mm PMI    1.658     11.7 0.754    118.2     30.5   0.20   0.46   core crimp N=S
  2+2 ply / 2 mm PMI    1.710     23.4 0.801    197.4     42.5   0.39   0.68   core crimp N=S
  2+2 ply / 3 mm PMI    1.762     35.9 0.828    278.5     55.6   0.60   0.91   core crimp N=S
  2+2 ply / 4 mm PMI    1.814     48.8 0.846    360.4     69.0   0.82   1.13 * core crimp N=S
  2+2 ply / 5 mm PMI    1.866     62.0 0.859    444.7     82.5   1.04   1.24 f wrinkling
  (* laid on the curved method, f what the flat bound would lay; kN/m ultimate running loads)
    -> the handling floor 1+1 ply / 3 mm PMI carries 117.6 MPa in its faces (allow 159,
    wrinkling 73): RF 0.62 curved, 0.38 flat, bound by wrinkling. The shell is LOAD-SIZED on the
    curved method at 2+2 ply / 4 mm PMI (58.8 MPa, RF 1.13, bound by core crimp N=S); the flat
    bound would lay 2+2 ply / 5 mm PMI (RF 1.04) and gives the laid shell RF 0.82. Curvature
    releases 0.104 kg (5.159 -> 5.055 kg on the pod row). What still binds below it: 2+2 ply / 3
    mm PMI (1.762 kg/m^2, 0.10 kg lighter) reaches RF 0.91 on core crimp N=S — not the shell's
    curvature but the +/-45 twill face on the 52 kg/m^3 core at the soak: face wrinkling and the
    core's shear stiffness S set this pod, and a stiffer core or a 0/90 face is what would
    release it (R-LAM-16).
  PACK KEEL (R-SD-PACK-1 closes here): two beams 40 mm deep spanning loft's retention frames 365
      mm, laid 485 mm
    (rev 2 spanned layer 1's whole 1518 mm pod bay, which is why it weighed 8x install's keel:
    A-8)
    down 1.03 kN over 316 mm: M 53 Nm, cap 2.0 mm^2 per cap
    launch 5.89 g x 1.5 on the aircraft = 5.33 kN through four keel caps: 4.0 mm^2 per cap
    -> 2 UD plies x 20 mm per cap (on 331 MPa soak), webs 3 plies +/-45; floor 2+2 QI on 5 mm
    PMI
    shoe fatigue: 3554 N limit every launch = 90.0 MPa in the caps vs 60% x 331 (ASSUMED
    threshold) -> MS +1.2; the coupon is R-INSTALL-7
    keel + floor 0.206 kg against layer 1's 'pack mounting + crash retention' 0.379 kg (2% of
    the pack): this is lam's share of that row; install adds its hardware (rails, straps,
    latches) and publishes the row
  PACK-AFT RETENTION FRAME (loft's 'pack aft (retention)'): the pack's launch inertia 1333 N AFT
      on 667 mm of flange
    = 2.00 kN/m; 20 mm bearing flange (ASSUMED) as a cantilever needs 1.09 mm -> 5 plies QI
    twill (1.23 mm), 79 MPa vs 101 soak -> RF 1.28; shell shear flow 1.60 kN/m into the bond
    (section 6); 0.088 kg
  RETENTION MASS SPLIT: keel + floor 0.206 kg (lam, carried in install's mounting row);
      retention frames 0.166 kg (lam, inside the pod row)
  GIMBAL/PACK BULKHEAD: 9 g x 1.5 forward on the pack = 2.04 kN over a 94 mm equivalent radius
      (the pack face)
    SS disc (Roark): M 222 Nm/m -> 2+2 ply QI / 8 mm PMI, face 53 MPa (allow 101), core 0.41 MPa
    (allow 0.46 soaked)
    the turret's airbag landing (layer 2 4e) 351 N is 17% of the pack case on the same frame
  PUSHER BULKHEAD: 9 g x 1.5 on 1.95 kg motor+prop+mount = 258 N on a 25 mm bolt circle -> 2+2
      ply QI / 5 mm PMI
  CATAPULT SHOE (layer 2: 4 x M8 single shear, 5.33 kN): on layer 2's 4.0 mm bearing 42 MPa
    vs 189 soak -> RF 4.54 against x1.5 -> MET; needs 1.32 mm -> 8 plies QI = 1.98 mm (within
        layer 2's T_FITTING)
  POD MASS, ply-built:
    shell (loft's pod, 2.006 m^2, 2+2 ply / 4 mm PMI)           3.639 kg
    ring frames (4 x 2 ply on loft's stations + the pack-aft retention frame, 5 ply)  0.182 kg
    gimbal/pack bulkhead = loft's pack-fwd retention frame (2+2 ply QI / 8 mm PMI)  0.078 kg
    pusher/motor bulkhead (2+2 ply QI / 5 mm PMI)               0.072 kg
    wing carry-through (caps, web, 2 frames, 4 fitting pads)    0.762 kg
    catapult-shoe hardpoint (8 plies QI pad)                    0.036 kg
    cutout doublers (pack hatch, gimbal well)                   0.038 kg
    adhesive (0.22 m^2)                                         0.087 kg
    paint                                                       0.160 kg
    POD ROW (loft area)                                         5.055 kg
    the same laminate on layer 1's handbook 1.841 m^2: 4.742 kg -> the real pod adds +0.313 kg
    against layer 1 'fuselage pod' 5.163 kg (the snapshot `mass` composes) -> -0.108 kg

========================================================================================
5. BOOMS AND TAILS — the boom as a laminate, R-FLUT-BOOM-G, the surfaces, the mass
========================================================================================
  layer 2's boom: 50 mm OD, 1.94 m cantilever, ultimate root moment 740 Nm; wall 1.25 mm on E
  110 GPa
  requirements on the tube: sigma <= first-ply (ETW flight, CTD) and <= SP-8007 shell buckling;
  EI >= layer 2's 6,260 Nm^2 (the tube layer 2 sized on these loads); WOUND: at least 1 woven
      +/-45 layer a side
  (the wound tube is ADOPTED — v1 cross-audit A-36: a pultruded tube's matrix-dominated G is the
  weak link of the tail-on-booms flutter case; `flutter` now runs on the tube laid here and
  publishes the G its requirement closes at)
  prepreg PP125 UD and a woven ply of the same, 0.120 mm/ply; stacks [45w]k [0]m [45w]k:
  stack          wall     Ex   Gxy     EI    GJ   sig allow buckl cold    kg  verdict
                   mm    GPa   GPa   Nm^2  Nm^2   MPa   MPa   MPa   TW
  [45w]0[0]10    1.20  123.9   3.3   6773   365   338   503   589 0.00 0.543  not wound
      pultruded
  [45w]1[0]10    1.44  106.1   7.6   6862   980   286   339   970 0.20 0.648  ok ADOPTED
  [45w]0[0]20    2.39  123.9   3.3  12598   678   182   503  1247 0.00 1.059  not wound
  [45w]2[0]2     0.72   50.0  20.3   1687  1372   548   130   529 0.25 0.329  FAILS sig
  a pultruded all-0 tube meets strength and EI at 0.543 kg but carries G 3.33 GPa; the wound
      stack carries 7.58 GPa.
  ADOPTED: roll-wrapped [45w]1 [0]10 [45w]1 (w = woven), wall 1.44 mm, 0.648 kg per boom bare
      against layer 2's 0.639 with fittings
  (cold-dry residual Tsai-Wu index 0.20, woven 45s against the UD 0s: no first-ply cracking at
      -40 C; R-LAM-9)
  the v1 tube [45w]1 [0]6 (wall 0.96 mm, G 9.70 GPa) on THIS aircraft's boom moment (740 Nm):
  417 MPa vs 293 allowed, EI 4,301 vs 6,260 -> it FAILS (strength); the 58 kg loads need [0]10,
  +0.212 kg per boom
  boom socket: M/(pi R^2) = 376.9 kN/m at the extreme fibre, adhesive 11.5 MPa design (flight
      ETW), lambda 242 /m
    -> overlap 58 mm (Hart-Smith), average 6.5 MPa, elastic peak 45.6 MPa; QI sleeve 85 g
  H-TAIL: ultimate root/centre moment 156 Nm, depth 36.3 mm -> caps 3 UD plies x 20 mm; skin 1+1
      ply / 1 mm PMI at 409 mm ribs (RF 1.2) -> 1.704 kg
  FIN (each): ultimate root/centre moment 45 Nm, depth 42.4 mm -> caps 2 UD plies x 20 mm; skin
      1+1 ply / 1 mm PMI at 340 mm ribs (RF 3.0) -> 0.825 kg
    tail loads: layer 2's h-tail ultimate 764 N; fin gust at V_Cmax 158 N ultimate per fin
        (layer 2's gust rule, fin slope 2.00/rad)
  TAIL GROUP MASS, ply-built:
    h-tail + elevator (between the booms)                 1.704 kg
    fins + rudders (2)                                    1.651 kg
    booms (2), roll-wrapped prepreg                       1.297 kg
    boom sockets (2 bonded QI sleeves)                    0.171 kg
    tail posts (2)                                        0.085 kg
    boom paint                                            0.049 kg
    balance masses (elevator 267 g, rudders 2 x 152 g)    0.571 kg
    TAIL ROW                                              5.527 kg = 4.722 kg/m^2 of tail area
    against layer 1 'tail booms + empennage' 5.525 kg -> +0.003 kg; servos are `dyn`'s row, not
        here

========================================================================================
6. BONDED JOINTS — Hart-Smith overlap at the layer-2 loads
========================================================================================
  adhesive: toughened two-part epoxy paste, room-temperature cure (class: Loctite EA 9394)
  25 MPa class mean, G 1.0 GPa, bond line 0.20 mm, dry Tg 100 C (all ASSUMED class); B-basis at
  CV 12%, Chamis retention:
  design 11.5 MPa at the flight ETW, 8.2 MPa at the soak. Overlap = q/tau + 6/lambda.
  joint                                             q     env  l req   laid  peak  verdict
                                                 kN/m             mm     mm   MPa
  spar cap into root-fitting pad (double lap)   357.2  flight   61.2  198.5  35.6  met
  front web flange to box skin, root             18.6  flight    6.4   15.0  11.6  met
  upper/lower shell joint, torsion shear flow     2.3  flight    4.2   20.0   1.7  met
  boom into wing socket (root moment)           376.9  flight   57.6   57.6  45.6  met
  keel to pod shell, launch shoe load             5.5    soak   12.5   20.0   1.4  met
  pack-aft retention frame to shell (launch)      1.6    soak   11.6   15.0   0.4  met
  gimbal bulkhead to shell (pack crash)           2.4    soak    9.1   15.0   0.8  met
  the elastic peak exceeds the design average everywhere: Hart-Smith's rule lets the ends go
  plastic and keeps an elastic trough for creep — which is why the adhesive's HOT ductility is a
  coupon, not an assumption (R-LAM-8).

========================================================================================
7. RE-BASELINE 2 CONVERGENCE — the ply-built structure against the snapshots layer 1 now carries
========================================================================================
  layer 1 sized this 4.45 m^2 / 6.67 m / 61.6 kg aircraft on this file's v1 build-up (CITED
  snapshots). Re-laid here on the new V-n (+4.54 g limit), spar and loads; tolerance +/-5% = the
  first-article weighing band (R-LAM-14).
  figure                   unit      lam       pd    delta      %  verdict
  wing areal density     kg/m^2    3.427    3.427   +0.000  +0.0%  CONVERGED
      pd: pd.WING_KG_M2
  wing row                   kg   15.249   15.249   +0.001  +0.0%  CONVERGED
      pd: pd.WING_KG_M2 x S_REF
  pod row                    kg    5.055    5.163   -0.108  -2.1%  CONVERGED
      pd: pd.pod_mass(L_POD); rev 3: laid on loft's 2.006 m^2 (A-10); on pd's handbook 1.841 m^2
          it would be 4.742 kg
  tail areal density     kg/m^2    4.722    4.720   +0.002  +0.0%  CONVERGED
      pd: pd.BOOM_TAIL_KG_M2
  tail row                   kg    5.527    5.525   +0.003  +0.0%  CONVERGED
      pd: BOOM_TAIL_KG_M2 x tail area
  pack keel + floor          kg    0.206    0.379   -0.173 -45.7%  DIFFERS
      pd: pd.STRUCT_PACK_FRAC x pack; NOT like for like: the row is lam's keel + install's
          hardware (install.PACK_STRUCT_MASS publishes it); the retention frames are in the pod
          row (A-8/A-9)
  -> the snapshot rows layer 1 took from this file have CONVERGED on the re-baselined aircraft.
  What moved against v1, and why:
    root lug 5.93 mm (24 plies) against layer 2's T_FITTING 4.0 mm: bearing on the ETW soak
        value closes at x1.5 (1.072 kg of pads)
    pod shell 2+2 ply / 4 mm PMI (above the 1+1 ply / 3 mm PMI floor: load-sized) on pd's 2.76 m
        x 265 mm pod, 2.006 m^2 wetted
    boom [45w]1 [0]10 (1.44 mm, G 7.58 GPa) against v1's [45w]1 [0]6 (0.96 mm): layer 2 re-sized
        the boom on the new tail load

  pd.MASS_ITEMS row                               layer 1      lam    delta
  wing structure incl. ailerons                    15.249   15.249   +0.001
  fuselage pod                                      5.163    5.055   -0.108
  tail booms + empennage                            5.525    5.527   +0.003
  pack mounting + crash retention                   0.379    0.206   -0.173
  TOTAL                                            26.315   26.037   -0.278   kg
  on a 61.57 kg aircraft: -0.5% before the fixed point iterates (`mass` composes it). Servos
  stay in layer 1's 'servos + linkages' row (`dyn`'s); the balance masses this file computes are
  inside the wing and tail rows (1.080 kg). Where the mass is: the sandwich skins (8.32 kg on
  the wing alone) — a 100 g/m^2 face fabric is worth 3.21 kg (R-LAM-11).

========================================================================================
8. THE COUPON PROGRAMME — what turns the handbook means above into a substantiation
========================================================================================
  B-basis sets: 18 specimens per condition (3 batches x 6); mean-only sets 6. ETW = conditioned
  to equilibrium at 85 % RH, tested at the flight (58 C) or soak (72 C) temperature; CTD at -40
  C dry.
  test                                        standard conds each total  acceptance
  UD 0-deg tension                          ASTM D3039     3   18    54  B-basis >= 1269 / 1205
      / 1269 MPa
  UD 0-deg compression (CLC)                ASTM D6641     3   18    54  B-basis >= 581 / 626 /
      398 MPa
  +/-45 in-plane shear                      ASTM D3518     3   18    54  G12 mean >= 2.52 GPa
      RTD; S12 B-basis >= 26 MPa ETW
  UD 90-deg tension                         ASTM D3039     2    6    12  mean Yt >= 35 MPa RTD
  twill tension / compression            D3039 / D6641     2   12    24  mean E >= 46.4 GPa; Xc
      mean >= 403 MPa RTD
  open-hole tension                         ASTM D5766     3    6    18  OHT/unnotched >= 0.55
  bearing, double shear                   ASTM D5961 A     3   18    54  B-basis >= 332 / 227 /
      189 MPa
  short-beam shear (process control)        ASTM D2344     1   18    18  per batch; mean within
      10% of the qualification mean
  DMA Tg, dry and wet                       ASTM D7028     2    3     6  dry Tg >= 120 C, wet Tg
      >= 100.1 C (R-LAM-5)
  moisture uptake travellers                ASTM D5229     1    6     6  equilibrium <= 1.2 %
  fibre volume and voids                    ASTM D3171     1    9     9  Vf >= 0.45, voids <=
      3%, ply 0.247 mm +/-10%
  sandwich flatwise tension                  ASTM C297     2    6    12  failure in the core,
      not the bond
  sandwich core shear (flexure)              ASTM C393     2    6    12  core shear >= 0.46 MPa
      soaked
  sandwich edgewise compression              ASTM C364     1    6     6  failure load >= 4.0
      kN/m (root Nx, ultimate)
  adhesive lap shear, composite             ASTM D5868     3   18    54  B-basis >= 11.5 MPa
      flight ETW, 8.2 MPa soak
  thermal cycling + microcracks        CMH-17 practice     1    6     6  200 cycles: no
      transverse cracks in woven plies; residual tension >= 90% RTD
  UD tension-tension fatigue R 0.1          ASTM D3479     1   18    18  S-N slope no worse than
      the slope `flutter` assumed (R-FLUT-FAT-1)
  boom tube torsion + 4-pt bending    supplier / ASTM D5448     2    3     6  GJ >= 788 Nm^2
      (B-basis of the prediction), EI >= 6,260 Nm^2; `flutter`'s R-FLUT-BOOM-G floor
  root-fitting joint element              element test     1    3     3  no bearing yield below
      1.5 x 21.43 kN
  TOTAL 426 specimens in 19 test types — the programme `lam` owns (R-LAM-15).

========================================================================================
9. UPSTREAM FINDINGS (layers 1-2 are not edited; the corrected number is here)
========================================================================================
  UPSTREAM FINDING (fischer26e_sd.py, MIN_PLY_WET x RHO_CFRP): 0.30 mm x 1,500 = 0.450 kg/m^2 ->
      0.247 mm x 1,424 = 0.352 kg/m^2
      a 200 g/m^2 ply at Vf 0.45; layer 2's pair is not one laminate and over-weighs every ply
  UPSTREAM FINDING (fischer26e_sd.py, G_WEB): 12.0 GPa -> 22.5 GPa
      +/-45 twill by CLT; every GJ on the old figure is low
  UPSTREAM FINDING (fischer26e_sd.py, E_WEB): 15.0 GPa -> 9.1 free .. 26.5 restrained
      a band, not a value; the web-buckling rule on E_WEB is replaced by Seydel on D
  UPSTREAM FINDING (fischer26e_sd.py, SIG_BRG_WET): 189 MPa -> 227 flight / 189 soak
      layer 2 now carries this file's soak value (CONVERGED); its root joint at T_FITTING 4.0 mm
          is RF 1.13 vs x1.5 -> closed HERE by a 5.93 mm lug (RF 1.67)
  UPSTREAM FINDING (fischer26e_sd.py, T_FITTING (root)): 4.0 mm -> 5.93 mm (24 plies QI)
      bearing x1.5 on 189 MPa MET; 1.072 kg of pads
  UPSTREAM FINDING (fischer26e_sd.py, SIG_C_UD / SIG_T_UD / TAU_WEB): 340 / 550 / 45 MPa -> 398
      / 1205 / 187 MPa
      conservative; the spar is stiffness-sized so nothing moves
  UPSTREAM FINDING (fischer26e_sd.py, E_TUBE / SIG_TUBE (boom)): 110 GPa, G unstated -> [45w]1
      [0]10: 106.1 GPa, G 7.6, wall 1.44 mm
      the tube is a wound laminate; `flutter` runs the tail on it
  UPSTREAM FINDING (fischer26e_pd.py, pd.WING_KG_M2): 3.427 kg/m^2 -> 3.427 kg/m^2
      CONVERGED (+0.000 kg/m^2, +0.0%; tolerance +/-5%)
  UPSTREAM FINDING (fischer26e_pd.py, pd.WING_KG_M2 x S_REF): 15.249 kg -> 15.249 kg
      CONVERGED (+0.001 kg, +0.0%; tolerance +/-5%)
  UPSTREAM FINDING (fischer26e_pd.py, pd.pod_mass(L_POD)): 5.163 kg -> 5.055 kg
      CONVERGED (-0.108 kg, -2.1%; tolerance +/-5%) — rev 3: laid on loft's 2.006 m^2 (A-10); on
          pd's handbook 1.841 m^2 it would be 4.742 kg
  UPSTREAM FINDING (fischer26e_pd.py, pd.BOOM_TAIL_KG_M2): 4.720 kg/m^2 -> 4.722 kg/m^2
      CONVERGED (+0.002 kg/m^2, +0.0%; tolerance +/-5%)
  UPSTREAM FINDING (fischer26e_pd.py, pd.STRUCT_PACK_FRAC x pack): 0.379 kg -> 0.206 kg
      DIFFERS (-0.173 kg, -45.7%; tolerance +/-5%) — NOT like for like: the row is lam's keel +
          install's hardware (install.PACK_STRUCT_MASS publishes it); the retention frames are
          in the pod row (A-8/A-9)
  UPSTREAM FINDING (fischer26e_sd.py (family resin), the allowables' resin): dry Tg 85 C, MOL
      45.6 C -> dry Tg >= 115.1 C
      soak 72.4 C: matrix retention 0.13

========================================================================================
REQUIREMENTS ISSUED BY THIS FILE
========================================================================================
  R-LAM-1     process: every panel Vf >= 0.45, voids <= 3% (ASTM D3171), cured ply 0.247 mm
      +/-10%
  R-LAM-2     UD B-basis >= 398 MPa compression and 1205 MPa tension at the flight ETW (58 C
      wet)
  R-LAM-3     +/-45 shear: G12 >= 2.52 GPa mean RTD; web first-ply >= 187 MPa
  R-LAM-4     bearing B-basis >= 227 MPa flight ETW, 189 MPa soak (ASTM D5961)
  R-LAM-5     laminating resin dry Tg >= 120 C and wet Tg >= 100.1 C by DMA (ASTM D7028); the
      family's resin (85 C) FAILS
  R-LAM-6     external finish solar absorptance <= 0.40 (ASTM E903); a dark finish needs dry Tg
      >= 149 C
  R-LAM-7     PMI core (not PVC) rated >= 103 C; core shear >= 0.46 MPa at the soak (ASTM C393)
  R-LAM-8     adhesive lap shear B-basis >= 11.5 MPa flight, 8.2 MPa soak; Tg >= 100 C dry
  R-LAM-9     200 cycles -40 C <-> 72 C: no microcracks in woven plies, residual >= 90% RTD
  R-LAM-10    tube [45w]1 [0]10 [45w]1: GJ >= 788 Nm^2 (B-basis), EI >= 6,260 Nm^2 measured
      (closes R-FLUT-BOOM-G)
  R-LAM-11    a lighter face fabric (100 g/m^2) is worth 3.21 kg if its sandwich passes the C364
      panel test
  R-LAM-12    root box-skin sandwich edgewise compression >= 4.0 kN/m at the flight ETW (ASTM
      C364)
  R-LAM-13    root-fitting element: no bearing yield below 1.5 x 21.43 kN on the 5.93 mm lug at
      the ETW soak condition
  R-LAM-14    first articles weigh within +/-5%: wing pair 15.25 kg, pod 5.05 kg, tail group
      5.53 kg, keel 0.21 kg
  R-LAM-15    the coupon programme of section 8: 426 specimens, 19 test types
  R-LAM-16    VALIDATES THE CURVED-SHELL METHOD the pod is sized on: a 2+2 ply / 4 mm PMI pod
      barrel of pd's 265 mm, >= 2 bays of 747 mm (loft's longest), with the pack-hatch cutout,
      soaked to 72 C wet, 4-point bending to the ultimate 1,607 Nm with 1,947 N shear, crown
      gauged: no buckling, crimping or wrinkling below ultimate AND measured onset Nx >= the
      method's 69.0 kN/m (SP-8007 gamma 0.846, core-crimping-limited). A fail reverts the shell
      to the flat bound 2+2 ply / 5 mm PMI (+0.104 kg). Coupons with it: soaked core G_c >= 13.7
      MPa (crimping), sandwich edgewise compression (ASTM C364) on the next lighter shell to
      measure wrinkling; a pass on the 1+1 ply / 3 mm PMI floor would release 1.51 kg

  STATUS OF THE UPSTREAM REQUIREMENTS THIS FILE ANSWERS
  R-SD-PACK-1   the keel is sized (0.21 kg), the pack-fwd retention bulkhead takes 2.04 kN, the
      pack-aft frame 1333 N
                (one load set, section 4): CLOSED on analysis, R-LAM-15 for the allowables,
                    R-INSTALL-10 the sled.
  A-8 / A-9 / A-10 (cross-audit rev 2): one owner (lam) for keel, frames, shell; keel 0.206 kg
      (install imports it), retention
                frames 0.166 kg in the pod row; shell on loft's 2.006 m^2 -> pod row 5.055 kg
                    (-0.108 vs pd).
  R-FLUT-SKIN   the skin is laid (1+1 ply / 2 mm PMI at the root, GJ 65,054 Nm^2); `flutter`
      runs on this file's section and mass line.
  R-SD root joint the x1.5 bearing check layer 2 FAILS at 4.0 mm closes on a 5.93 mm lug (RF
      1.67).
  R-FLUT-BOOM-G the wound tube is specified (R-LAM-10, G 7.58 GPa predicted); `flutter` sets the
      floor; OPEN until the tube is tested.
  R-FLUT-FAT-1  in the coupon programme; OPEN.

  selfcheck: 132 assertions passed.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * Vf 0.45 and 3 % voids (wet, bagged); Vf 0.58 and 1 % (prepreg tube); 200 / 125 g/m^2 fabrics
      the process the laminae are built on; R-LAM-1 measures it.
  * fibre E2 15 GPa, G12 15 GPa, radial CTE; resin CTE; eta_align 0.92, crimp 0.90, eta_Xt 0.70
      / 0.80
      micromechanics inputs not on the datasheets.
  * Yt 35, Yc 120, S12 55 MPa class means; misalignment 2.5 deg for the kink band; bearing 480
      MPa
      wet-laid class means; R-LAM-2..4 replace them.
  * CV 8 % / 10 % / 12 % (fibre / matrix / adhesive), reference voids 1 %, 2 %/1 % fibre void
      knockdown, CTD tension 0.95
      the scatter and knockdown inputs of the chain; Judd & Wright and CMH-17 cited where not
          assumed.
  * resin dry Tg 55 / 85 C by cure state, 1.2 % moisture, post-cure 20 K below the Tg it makes
      TDS class; R-LAM-5 measures by DMA.
  * paint absorptances 0.90 / 0.60 / 0.40 / 0.25, emissivity 0.90, sky 20 K below ambient, 2 m/s
      breeze; light grey ADOPTED
      the soak case; R-LAM-6 measures the finish.
  * PMI core 52 kg/m^3 (E 75, G 24 MPa, 0.8 MPa shear), 0.10 kg/m^2 resin per face, core
      retention = resin's
      datasheet class; R-LAM-7.
  * minimum gauge: 1 ply a face, 2-ply monolithic floor; rib pitch search capped at 600 mm; ribs
      1+1 on 3 mm
      handling and shape-holding; the skin is minimum-gauge everywhere, so these set the wing
          mass.
  * pod shell floor 1+1 on 3 mm, frames 2 plies x 40 mm on loft's stations, 50 % section past
      cutouts, keel 40 mm deep run 60 mm past each retention frame, 20 mm bearing flange on the
      pack-aft frame, CF fatigue threshold 0.60
      pod construction; the stations and the wetted fraction are loft's (CITED snapshots,
          section 4).
  * pod bay = a cylinder of pd's D_POD_EQ, SS at the frames; SP-8007 axial knockdown
      extrapolated below its R/t band; peak Nx and peak q combined on one bay; shear curvature
      not credited
      the curved-shell method of section 4; R-LAM-16 is the test that validates it.
  * root lug on the LOWER of the flight and soak bearing values; wound boom tube (>= 1 woven
      +/-45 a side)
      the thermal lag of a thick pad after a soaked launch; the tube decision of v1 cross-audit
          A-36.
  * adhesive 25 MPa, G 1.0 GPa, 0.20 mm, Tg 100 C, x1.5 fillet; paint 0.08 kg/m^2; OHT 0.55; e/D
      3, p/D 4, 20:1 ramps
      joint and finish class figures; R-LAM-8 and R-LAM-13 test them.
  * aileron/elevator/rudder 1+1 on 2 mm with a 2-ply hinge web, 30 g/m hinges; 5 h-tail ribs;
      tail posts half a socket
      control-surface build-up.
  * NACA 4-digit thickness form for the SD7062's areas, arcs and web heights
      layer 1 holds no ordinates; `loft` replaces it.

```
