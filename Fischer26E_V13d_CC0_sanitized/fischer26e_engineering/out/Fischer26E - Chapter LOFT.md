<a id="fischer26e-loft"></a>
<!-- page: /chapters/fischer26e-outer-mould-line.html | slug: fischer26e-outer-mould-line -->

```yaml
id: "F.E-LOFT"
title: Fischer 26E — Outer Mould Line, Packaging and Geometry
cluster: FISCHER26
source: /chapters/fischer26e-outer-mould-line.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-REC", "F.E-PROP", "F.E-INSTALL", "F.E-ENV"]
related: ["F.E-LAM", "F.E-ISR", "F.E-OPS", "F.M-SD"]
influences: ["F.E-MASS", "F.E-DYN", "F.E-SIG", "F.E-MFG", "F.E-REC"]
status: reference
trl: 2
```

## Fischer 26E — Outer Mould Line, Packaging and Geometry

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-outer-mould-line.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-LOFT

*Summary:* The pod as a family of superellipse sections on monotone cubic curves, its pack-bay section solved as the least-area superellipse round layer 1's cell block; the SD7062 wing on layer 1's planform, twist and dihedral; booms, tails, Starlink fairing, dome, mast-gimbal pods and turret at their stations, moved where they collide. A deterministic bin-packer places every pod-internal row of `pd.MASS_ITEMS`, finds the least pod length and the pack station that holds layer 1's CG; `pd.drag_polar()` is re-run on mesh-integrated wetted areas; prop, slipstream, ground, roll and turret field-of-regard clearances are checked; and the geometry files are written. Computed by `fischer26e_loft.py`; this page is generated from it. Siblings used where they import: `rec` present; `prop` present; `install` present; `env` present.

> **KEY TAKEAWAY:** Re-lofted on the re-baselined aircraft (wing root LE at 1.27 m, 6.86 m span, 65.08 kg), 10 of 12 layer-1 snapshots converge. The pack-bay section round the 5 mm-insulated module reproduces layer 1's d_eq (**265.4 mm** against 265.4), but the true max section is the nose fairing between the turret station and the pack bay, +0.02 mm on the pack-bay d_eq (d_eq **265.5 mm**). On layer 1's 2.754 m pod the bay aft of the root TE holds 21.0 L at 85% fill against `rec`'s 19.0 L canopy — it fits; the pod is 2.754 m. The built pack module at layer 1's X_PACK_C clears X_NOSE_KIT_AFT by 16.5 mm (layer 1 checks the bare cell block) and sits 529 mm ahead of the wing carry-through; holding layer 1's CG puts it at x 0.560 m (-5 mm). Aft static margin as packed **6.47%** (met against the 5% gate). The pod mesh wets 1.971 m² against the handbook's 1.837 (five parts 14.622 vs 14.686), so CD0 moves -0.00011 and on-station time 1.595 → 1.600 h (met). The drawn pod weighs **3.345 kg** (-1.809 on pd.POD_MASS, a finding). The h-tail sits inside the cruise slipstream (A-39, R-LOFT-6), and at rest on the airbag a stopped-vertical prop blade and a down-pointing mast go 220 and 158 mm into the ground (R-LOFT-2, R-LOFT-3).

### 1. The pod

Sections |y/a|^n + |(z − z_c)/b|^n = 1, n 2 at the turret and the bulkhead and 3 over the pack bay; wall 4 mm, item clearance 5 mm, pack enclosure 3 mm. No turret retract (`rec`, A-50): the 262 mm ball rides 55% proud through a belly aperture, and the nose holds only its cap — a least-area ellipse centred on the flat belly line (z -116.6 mm), 289.1 mm wide and 131.9 mm above it, 299.5 cm² against the pack bay's 553.4 cm²; the tail cone starts at x 2.446 m and closes at a mean 10° on the 160 mm motor bulkhead (install.D_BULKHEAD). The thrust line (bulkhead centre) is at z 20.0 mm, offset -25.5 mm on the as-packed CG (R-DYN-4).

| Pod | layer 1 | loft |
|---|---:|---:|
| length (m) | 2.754 | **2.754** (+0.000) |
| equivalent diameter, pack-bay section (mm) | 265.4 | **265.4** |
| equivalent diameter, true max section (mm) | — | **265.5** at x 0.365 m |
| fineness L/d_eq (true max section) | 10.38 | **10.37** |
| pack-bay section inside W × H (mm) | 184 × 210 | 261 × 225 |
| max section outside W × H (mm) | — | 269 × 233 (553.4 cm²) |
| enclosed volume (L) | — | 138.4 |
| steepest local boat-tail (°) | — | 13.8 (inside the 15° limit) |
| pack station x (m) | 0.565 | 0.560 (-5 mm) |
| pod row mass (kg) | 5.155 | 3.345 (-1.809) |

### 2. Packaging

| Insulation option | t (mm) | fits | L_pod (m) | x_pack (m) | CG x (m) | CG %MAC |
|---|---:|---|---:|---:|---:|---:|
| env adopted (volume-limited) (**adopted**) | 5 | yes | 2.754 | 0.560 | 1.4478 | 25.23% |
| env least-mass, unconstrained | 5 | yes | 2.754 | 0.560 | 1.4478 | 25.23% |

| Item (adopted layout) | x (m) | W (mm) | z (mm) | x_c (m) |
|---|---|---:|---|---:|
| turret (proud ball: inboard cap + clearance) | 0.079–0.361 | 281 | -116.6…11.3 | 0.220 |
| battery pack module | 0.383–0.738 | 197 | -84.4…84.4 | 0.560 |
| landing airbag (stowed) + blower | 0.744–0.986 | 182 | -89.9…-22.3 | 0.865 |
| avionics tray (Jetson, FC, GNSS, air data) | 0.820–0.960 | 110 | 43.8…103.8 | 0.890 |
| ESC + heatsink | 2.591–2.676 | 50 | -65.1…-25.1 | 2.634 |
| recovery canopy + pilot + bag | 2.166–2.636 | 261 | -112.6…112.6 | 2.392 |

Feasible pack run ahead of the carry-through: x 0.550–1.400 m. Recovery bay 2.166–2.636 m under a 470 mm dorsal hatch, 19.0 L housed; the hatch ends 203 mm ahead of the prop plane. On layer 1's 2.754 m pod the bay aft of the root TE holds 21.0 L at 85% fill against `rec`'s 19.0 L canopy — it fits. Starlink at x 0.390 (+0.000 m on layer 1) with 3:1 fairing ramps (aft sky mask 3.8°, limit 40°); the dome at x 2.076 (-0.000 m), wing centre-section upper surface.

### 3. Weight and balance as packed

Rows whose mass or station changes (layer 1's masses at the loft's stations, with the drawn pod row):

| `pd.MASS_ITEMS` row | kg L1 | kg loft | x L1 (m) | x loft (m) | Δx (mm) |
|---|---:|---:|---:|---:|---:|
| fuselage pod | 5.155 | 3.345 | 1.377 | 1.389 | +12 |
| motor + ESC + propeller + mount | 2.086 | 2.086 | 2.764 | 2.751 | -12 |
| battery pack, as built | 17.125 | 17.125 | 0.565 | 0.560 | -5 |
| pack mounting + crash retention | 0.392 | 0.392 | 0.565 | 0.560 | -5 |
| dorsal dome mast | 0.300 | 0.300 | 2.076 | 2.076 | -0 |
| recovery system (canopy, bag, airbag) | 7.261 | 7.261 | 2.171 | 2.180 | +9 |
| heaters (pitot, gimbal hold) | 0.172 | 0.172 | 0.565 | 0.560 | -5 |

Neutral point with the loft's pod: 42.84% MAC (layer 1 42.80%).

| Fit | kg | x (m) | %MAC | SM | SM, loft pod mass | layer 1 %MAC |
|---|---:|---:|---:|---:|---:|---:|
| full set | 65.08 | 1.448 | 25.23% | 17.61% | 17.37% | 25.19% |
| salvage EO gimbal | 62.30 | 1.503 | 32.99% | 9.85% | 9.37% | 32.95% |
| masts removed | 63.58 | 1.443 | 24.53% | 18.31% | 18.09% | 24.49% |
| salvage gimbal, masts removed | 60.80 | 1.499 | 32.45% | 10.39% | 9.92% | 32.40% |
| no Starlink | 63.82 | 1.469 | 28.19% | 14.65% | 14.32% | 28.15% |
| salvage, no Starlink, no masts | 59.54 | 1.522 | 35.78% | 7.07% | 6.47% | 35.73% |

Envelope 24.53%..35.78% MAC (layer 2 24.49%..35.73%); forward SM 18.31% against the 30% limit (met).

### 4. What the loft does to the drag

| Component | handbook (m²) | mesh (m²) | ratio |
|---|---:|---:|---:|
| wing | 9.6632 | 9.5136 | 0.985 |
| pod | 1.8367 | 1.9711 | 1.073 |
| booms (2) | 0.6643 | 0.6358 | 0.957 |
| h-tail | 1.2784 | 1.2712 | 0.994 |
| fins (2) | 1.2435 | 1.2305 | 0.990 |
| **five parts** | **14.686** | **14.622** | 0.996 |

The wing-body junction is 1.950 m both sides; the 30 mm fillet changes the wetted area by -0.0251 m² and weighs 0.228 kg (R-PD-FILLET).

| CD0 part | layer 1 | loft | Δ |
|---|---:|---:|---:|
| wing | 0.01060 | 0.01043 | -0.00016 |
| pod | 0.00152 | 0.00163 | +0.00011 |
| booms (2) | 0.00062 | 0.00060 | -0.00003 |
| h-tail | 0.00170 | 0.00169 | -0.00001 |
| fins (2) | 0.00158 | 0.00157 | -0.00002 |
| gimbal turret | 0.00260 | 0.00260 | +0.00000 |
| Starlink fairing | 0.00064 | 0.00064 | +0.00000 |
| mast gimbals (2) | 0.00501 | 0.00501 | +0.00000 |
| dome mast | 0.00051 | 0.00051 | +0.00000 |
| motor cooling + pusher inflow | 0.00032 | 0.00032 | -0.00000 |
| protuberances, seams, hatches | 0.00096 | 0.00095 | -0.00001 |
| **CD0** | **0.02605** | **0.02593** | **-0.00011** |

Cruise 20.05 → 20.05 m/s, L/D 15.10 → 15.14, 1,368 → 1,365 W; on station 1.595 → 1.600 h against 1.5 h (met).

### 5. Clearances

Prop plane x 2.839 m (install.X_PROP_PLANE + the pod stretch), D 0.813 m (prop (BEMT selection)): tip to boom skin 408 mm, disc to h-tail LE 0.628 m. Slipstream far-wake radius 388 mm at cruise, 367 mm at launch, 287 mm static; the h-tail is 268 mm above the thrust line. Ground heights (mm) with `rec`'s adopted bag h0 625 mm, settled 174 mm (rec.H_REST_A_MIN, the flap reseals, worst corner), emptied onto its 50 mm residual, hang 8° nose-up:

| Low point | first contact | settled, level | emptied, level | emptied, hung | |
|---|---:|---:|---:|---:|---|
| prop blade stopped vertical, tip | 77 | -96 | -220 | -492 | **strikes** |
| prop blade parked horizontal (hub radius) | 419 | 250 | 126 | -150 | clear |
| pod tail cone, bottom | 412 | 231 | 107 | -157 | clear |
| boom tail end, bottom | 476 | 454 | 330 | -94 | clear |
| mast tip, pointing down | 317 | -34 | -158 | -252 | **strikes** |
| mast pod, masts horizontal | 614 | 266 | 142 | 45 | clear |
| turret ball bottom (proud, as landed) | 566 | 30 | -94 | -3 | strikes only on an emptied bag |
| belly at the turret station | 709 | 174 | 50 | 139 | clear |
| catapult shoe | 545 | 174 | 50 | -24 | clear |

Roll at rest on the bag before contact: wing tip 6.6°; mast pod, masts horizontal 5.2°; mast tip, pointing down -5.9°. Turret field of regard (deployed ball): 87.8% of the solid angle from nadir to just above the horizon is clear; blocked by mast gimbal 1.6%, pod 10.2%, prop disc 0.4%.

### 6. The priced alternative

Adopted: env adopted (volume-limited) 5 mm (env's adopted thickness (the owner's decision), which fits). The alternative, env least-mass, unconstrained 5 mm, saves -0.000 kg of foam and heater energy and FITS, but its section (269 × 233 mm, d_eq 265.4 mm) costs +0.000 kg of pod shell and frames and CD0 +0.00000 (+0.0 W, +0.000 kg of pack for the same 1.5 h). Net **+0.000 kg** — the adopted option stands.

### 7. Mesh and geometry outputs

20 closed components, 23,672 triangles, Euler characteristic sum 40. The files `main()` writes under `out/`:

* `out/Fischer26E - Loft Outer Mould Line.obj` — 725,181 bytes
* `out/Fischer26E - Pod Sections.dxf` — 235,422 bytes
* `out/Fischer26E - Loft General Arrangement 3-View.svg` — 18,176 bytes
* `out/Fischer26E - Loft Inboard Profile.svg` — 15,707 bytes
* `out/Fischer26E - Pod Station Offsets.txt` — 11,549 bytes

### 8. Upstream findings and requirements

| File | figure | layer 1 | loft | verdict |
|---|---|---|---|---|
| `fischer26e_pd.py` | pod d_eq, pack-bay section (m) | 0.265 | 0.265 | +0.000 against a 0.002 tolerance — **converged** |
| `fischer26e_pd.py` | pod d_eq, true max section (m) | 0.265 | 0.265 | +0.000 against a 0.002 tolerance — **converged** |
| `fischer26e_pd.py` | pod length (m) | 2.754 | 2.754 | +0.000 against a 0.020 tolerance — **converged** |
| `fischer26e_pd.py` | pod aft of root TE (m, POD_AFT_OF_TE) | 0.599 | 0.599 | +0.000 against a 0.020 tolerance — **converged** |
| `fischer26e_pd.py` | pack centroid (m, X_PACK_C) | 0.565 | 0.560 | -0.005 against a 0.010 tolerance — **converged** |
| `fischer26e_pd.py` | recovery-bay centroid (m, X_REC) | 2.391 | 2.392 | +0.000 against a 0.025 tolerance — **converged** |
| `fischer26e_pd.py` | pod wetted area (m^2) | 1.837 | 1.971 | +0.134 against a 0.092 tolerance — **outside: a finding** |
| `fischer26e_pd.py` | five-part wetted area (m^2) | 14.686 | 14.622 | -0.064 against a 0.734 tolerance — **converged** |
| `fischer26e_pd.py` | pod mass (kg, POD_MASS) | 5.155 | 3.345 | -1.809 against a 0.515 tolerance — **outside: a finding** |
| `fischer26e_pd.py` | avionics tray (m, X_AVIONICS, A-51) | 0.890 | 0.890 | +0.000 against a 0.010 tolerance — **converged** |
| `fischer26e_pd.py` | bay centroid aft of TE (m, REC_BAY_X_AFT_TE) | 0.237 | 0.237 | +0.000 against a 0.025 tolerance — **converged** |
| `fischer26e_pd.py` | dorsal dome (m, X_DOME, A-51) | 2.076 | 2.076 | -0.000 against a 0.010 tolerance — **converged** |
| `fischer26e_pd.py` | X_NOSE_KIT_AFT | 0.371 | module face 0.388 | the built module at X_PACK_C clears the kit face by 16.5 mm (layer 1 checks the bare block: 24.5 mm) |
| `fischer26e_pd.py` | ETA_TAIL | 0.90 | `dyn` | h-tail 268 mm above the thrust line, inside the 388 mm cruise slipstream (A-39, R-LOFT-6) |

| Closed | how |
|---|---|
| **R-PD-VOL** | the pack fits in two layers inside a solved pack-bay section; the pod is re-sectioned |
| **R-PD-FILLET** | the fillet is drawn and billed (area, mass); verification is R-LOFT-5 |
| **R-REC-5** | the recovery bay is drawn aft of the trailing edge and houses the packed system |
| **R-INSTALL-9** | the pack-bay frames are drawn at the module's faces (frames table) |
| **R-DYN-4 (geometry)** | the thrust line is set by the bulkhead centre; its offset from the CG is printed |

| Requirement | acceptance |
|---|---|
| **R-LOFT-1** | pod length 2.754 m (+0.000 on layer 1), 0.599 m aft of the root TE, with the recovery hatch aft of the TE; `mass`/`dyn` re-close on the motor +0.000 m and the pack -5 mm. |
| **R-LOFT-2** | the propeller is PARKED horizontal (+/-15 deg) before touchdown: a blade stopped vertical is 220 mm below the ground at rest on the bag; acceptance: bench park test, 20/20. |
| **R-LOFT-3** | the mast gimbals are parked with no mast below horizontal before touchdown: a mast pointing down is 158 mm into the ground at rest; acceptance as R-LOFT-2. |
| **R-LOFT-4** | the turret lands PROUD (A-50, no retract): on rec's 625 mm bag the ball is 566 mm clear at first contact and 30 mm on the settled bag, but 94 mm into the ground on an emptied one: the flap vent's reseal is load-bearing; acceptance: rec's drop test, ball clear at rest >= 30 mm, 10/10. |
| **R-LOFT-5** | fillet r 30 mm verified by oil flow or tufts at Re 897,697: no junction separation at CL 0.80; else the polar carries Q 1.10. |
| **R-LOFT-6** | the h-tail is 268 mm above the thrust line, inside the 388 mm cruise slipstream: a power-on/off trim test; acceptance: trim change idle -> climb power < 2 deg elevator (R-DYN-4, which `dyn` predicts on the upper-bound wake). |
| **R-LOFT-7** | decision for `env`/`mass`: the 5 mm insulation fits the loft (pod +0.000 m, d_eq 265 mm) at a net +0.000 kg on the aircraft against the adopted 5 mm. |
| **R-LOFT-8** | the first pod off the tool is measured against out/Fischer26E - Pod Station Offsets.txt: every frame within +/-2 mm, the pack module passes the bay with 5 mm clearance. |
| **R-LOFT-9** | the pod is weighed: 3.35 kg +/-10% (shell, frames, bulkhead, fillet), else POD_SHELL_KG_M2 / FRAME_KG_M are re-set from the weighed part. |
| **R-LOFT-10** | tail-cone tufts at cruise and at climb power: attached flow on the 13.8 deg local boat-tail (limit 15). |

### Calculator listing

```
========================================================================================
FISCHER 26E — LAYER 3: THE LOFT, THE PACKAGING AND THE GEOMETRY FILES (`loft`)
========================================================================================
  layer 1: MTOW 65.08 kg, S_REF 4.700 m^2, b 6.856 m, c_root 0.885 / c_tip 0.487 m, MAC 0.7048 m
           incidence 6.0 deg, washout -2.5 deg, dihedral 2.0 deg, X_LE_ROOT 1.270 m, Z_WING 0.130 m
           pod L 2.754 m, d_eq 0.265 m; turret 262 mm at x 0.22 m, 55% proud
           pack 12S20P, 17.13 kg; cell block (two layers) 339.0 x 180.8 x 152.8 mm (8 columns on 22.6 mm)
  layer 2: V_D 24.06 m/s EAS, n +4.50/-2.28; CG envelope 24.49%..35.73% MAC
  siblings (each optional, each labelled where used):
    rec     present: packed canopy 6.083 kg at 320 kg/m^3 (rec.PACK_DENSITY (Knacke ch. 6)) = 19.0 L; airbag 0.896 kg; turret station item 0.080 kg (rec.M_TURRET_STATION); NO retract: the ball lands proud (rec.TURRET_RETRACTS (A-50))
    env     present: insulation options 5 mm, 5 mm
    install present: bulkhead D 160 mm (install.D_BULKHEAD); ESC footprint 85 x 50 mm (install.HS_L x HS_W_SINK, the sized sink)
    prop    present: propeller D 0.813 m (32 in, prop (BEMT selection)); layer 1 drew 32 in

========================================================================================
1. THE SD7062, FROM ITS COORDINATES (UIUC database, typed once)
========================================================================================
  61 points, Selig order; leading edge at index 32
  t/c 0.1398 at x/c 0.272  (layer 1: TC_WING 0.14 at XC_MAX_T 0.28)
  camber 0.0397 at x/c 0.388; section area 0.0882 c^2; perimeter 2.0595 c
  Raymer form factor on the table's t/c and x_t: 1.3465 vs layer 1's 1.3384 (+0.60%) — inside the handbook's noise; layer 1 stands
  perimeter factor 2(1 + 0.2 t/c) the polar charges: 2.0560; the section's own perimeter 2.0595 (+0.17%)
  tail sections: NACA 4-digit symmetric at t/c 0.10 (Abbott & von Doenhoff eq. 6.2)

========================================================================================
2. THE POD — a superellipse family, sized by what it must hold (R-PD-VOL)
========================================================================================
  sections |y/a|^n + |(z - z_c)/b|^n = 1; n 2 (round) at the turret and the bulkhead, 3 over the pack bay
  wall 4 mm, item clearance 5 mm, pack enclosure 3 mm + insulation (ASSUMED / env)
  turret station (A-50, no retract): the 262 mm ball rides 55% proud through a belly aperture; the pod holds its cap above the belly line + 10 mm (half-chord 140.4, height 127.9 mm)
    -> least-area ellipse centred on the belly line, outer 289.1 x 131.9 mm above it; the pod is clipped flat at z -116.6 mm (the ball closes the aperture; its drag is pd's turret term); section 299.5 cm^2 vs the pack bay 553.4 cm^2
  pack-bay section = least-area superellipse (a = 2^(1/n) p, b = 2^(1/n) q) round the module:
    insulation                             module L x W x H mm      W x H mm  d_eq mm
    env adopted (volume-limited) 5 mm      355 x  197 x  169     269 x 233    265.4
    env least-mass, unconstrained 5 mm     355 x  197 x  169     269 x 233    265.4
  ADOPTED: env adopted (volume-limited), 5 mm -> max section 269 x 233 mm, area 553.4 cm^2
  TRUE max section at x 0.365 m (the nose fairing between the turret station and the pack bay, +0.02 mm on the pack-bay d_eq): d_eq 265.5 mm; Multhopp width sqrt(int w^2 dx / L) 262.1 mm
  d_eq 265.4 mm on the pack bay (layer 1 265.4); length 2.754 m (layer 1 2.754, +0.000); fineness 10.37 (layer 1 10.38); volume 138.4 L
  layer 1's volume closure used inside 184 x 210 mm; the loft's pack bay inside is 261 x 225 mm
  tail cone from x 2.446 m at a mean 10 deg to the 160 mm bulkhead; steepest local line 13.8 deg (inside the 15 deg limit)
  thrust line (bulkhead centre) z +20.0 mm; as-packed CG z +45.5 mm -> offset -25.5 mm (R-DYN-4: `dyn` prices the moment)

  STATIONS (outer mould line; out/Fischer26E - Pod Station Offsets.txt carries every 25 mm)
      x m  half-W mm  half-H mm   z_c mm     n  area cm^2  perim mm   cap mm  note
    0.050       91.8       83.7   -116.6  2.00      120.7       459        -  
    0.100      121.2      110.6   -116.6  2.00      210.4       607        -  
    0.220      144.6      131.9   -116.6  2.00      299.5       724        -  turret station
    0.370      134.3      116.6      0.0  3.00      553.4       847        -  
    0.500      134.3      116.6      0.0  3.00      553.4       847        -  
    0.565      134.3      116.6      0.0  3.00      553.4       847        -  
    0.900      134.3      116.6      0.0  3.00      553.4       847        -  
    1.100      134.3      116.6      0.0  3.00      553.4       847        -  
    1.270      134.3      116.6      0.0  3.00      553.4       847    144.2  
    1.300      134.3      116.6      0.0  3.00      553.4       847    123.6  
    1.600      134.3      116.6      0.0  3.00      553.4       847     88.4  
    1.750      134.3      116.6      0.0  3.00      553.4       847     82.6  
    2.446      134.3      116.6      0.0  3.00      553.4       847        -  taper starts
    2.754       80.0       80.0     20.0  2.00      201.1       503        -  

========================================================================================
3. PACKAGING — every pod-internal row placed as a stated box
========================================================================================
  AT LAYER 1's LENGTH (2.754 m): everything fits
    the wing root covers the crown from x 1.271 to 2.151 m, leaving 603 mm of pod behind the trailing edge (pd.POD_AFT_OF_TE 0.599 m);
    layer 1's bay centroid X_REC 2.391 m is aft of the trailing edge; that bay holds 21.0 L at 85% fill against rec's 19.0 L canopy -> it fits
    rec.bay_volume() (rec's own bay figure): -6.1 L -> -3.14x the canopy it must hold

  insulation option                     fits  L_pod m  x_pack m   CG x m  CG %MAC
  env adopted (volume-limited) 5 mm      yes    2.754     0.560    1.448   25.23%
  env least-mass, unconstrained 5 mm     yes    2.754     0.560    1.448   25.23%

  ADOPTED LAYOUT, L_pod 2.754 m (+0.000 m on layer 1)
  item                                             x0     x1   W mm   z0 mm   z1 mm    x_c   L1 x
  turret (proud ball: inboard cap + clearance)  0.079  0.361    281  -116.6    11.3  0.220  0.220
  battery pack module                           0.383  0.738    197   -84.4    84.4  0.560  0.565
  landing airbag (stowed) + blower              0.744  0.986    182   -89.9   -22.3  0.865  0.665
  avionics tray (Jetson, FC, GNSS, air data)    0.820  0.960    110    43.8   103.8  0.890  0.890
  ESC + heatsink                                2.591  2.676     50   -65.1   -25.1  2.634  2.634
  recovery canopy + pilot + bag                 2.166  2.636    261  -112.6   112.6  2.392  2.391
  the pack moves -5 mm (to x 0.560) to hold layer 1's full-set CG x 1.4476 m: as packed 1.4478 m (+0.3 mm, the 5 mm search step)
  feasible pack run ahead of the carry-through: x 0.550..1.400 m
  recovery bay: x 2.166..2.636 m under a 470 mm dorsal hatch, 19.0 L housed; the hatch ends 203 mm ahead of the prop plane (layer 1: 156 mm)
  avionics: packed at layer 1's x 0.890
  Starlink: layer 1's station x 0.390 holds the fairing (3:1 ramps, 146 mm) with 586 mm to the wing leading edge — not moved
    base z 117, top 165 mm; aft sky mask 3.8 deg (< 40)
  dome: layer 1's x 2.076 is under the wing; moved to the wing centre-section upper surface at x 2.076 (-0.000 m), base z 85 mm
  frames: turret fwd 0.079, turret aft 0.361, pack fwd (retention) 0.378, pack aft (retention) 0.743, wing front pick-up 1.491, wing rear pick-up 1.889, hatch fwd 2.166, hatch aft 2.636

========================================================================================
4. WEIGHT AND BALANCE AS PACKED — layer 1's masses at the loft's stations
========================================================================================
  row (pd.MASS_ITEMS)                            kg L1 kg loft    x L1  x loft   dx mm  z loft
  wing structure incl. ailerons                 16.073  16.073   1.566   1.566       0   0.130
  fuselage pod                                   5.155   3.345   1.377   1.389      12  -0.008
  tail booms + empennage                         5.799   5.799   3.421   3.421       0   0.188
  motor + ESC + propeller + mount                2.086   2.086   2.764   2.751     -12   0.014
  battery pack, as built                        17.125  17.125   0.565   0.560      -5   0.000
  pack mounting + crash retention                0.392   0.392   0.565   0.560      -5  -0.030
  gimbal (cooled-MWIR zoom, or salvage fit)      3.974   3.974   0.220   0.220       0  -0.130
  Starlink Mini + mount                          1.260   1.260   0.390   0.390       0   0.146
  mast gimbals (2)                               1.200   1.200   1.552   1.552       0   0.010
  dorsal dome mast                               0.300   0.300   2.076   2.076      -0   0.135
  avionics (Jetson, FC, GNSS, air data, ID set, MANET radio)   1.030   1.030   0.890   0.890       0   0.074
  harness                                        2.103   2.103   1.377   1.377       0   0.000
  servos + linkages                              0.900   0.900   2.853   2.853       0   0.100
  recovery system (canopy, bag, airbag)          7.261   7.261   2.171   2.180       9  -0.008
  catapult shoe                                  0.250   0.250   1.396   1.396       0  -0.104
  heaters (pitot, gimbal hold)                   0.172   0.172   0.565   0.560      -5   0.020
  TOTAL                                         65.079  63.270  1.4476  1.4495     2.0  0.0470
  the pod row: shell 2.208 m^2 x 1.05 kg/m^2 = 2.319 kg, 8 frames 0.756 kg,
     bulkhead 0.042 kg, fillet 0.228 kg -> 3.345 kg against layer 1's 5.15 kg: -1.809 kg (`mass` composes it)

  neutral point with the loft's pod (Multhopp term on the drawn width, 0.262 m, L 2.75 m): 42.84% MAC (layer 1 42.80%)
  fit                                     kg     x m    %MAC      SM  SM +pod   layer 1 %MAC
  full set                             65.08   1.448  25.23%  17.61%   17.37%   25.19%
  salvage EO gimbal                    62.30   1.503  32.99%   9.85%    9.37%   32.95%
  masts removed                        63.58   1.443  24.53%  18.31%   18.09%   24.49%
  salvage gimbal, masts removed        60.80   1.499  32.45%  10.39%    9.92%   32.40%
  no Starlink                          63.82   1.469  28.19%  14.65%   14.32%   28.15%
  salvage, no Starlink, no masts       59.54   1.522  35.78%   7.07%    6.47%   35.73%
  envelope 24.53%..35.78% MAC (layer 1 24.49%..35.73%); aft SM 7.07% (6.47% with the loft's pod mass) against the 5% gate -> MET
  fwd SM 18.31% against the 30% limit -> MET

========================================================================================
5. WING, BOOMS, TAIL, FILLET, PYLONS
========================================================================================
  wing lofted tip to tip on 41 stations: planform area from the sections 4.700000 m^2 (S_REF 4.700000); projected span 6.8515 m (b 6.8557 along the dihedral)
  tip c/4 at z 0.250 m (+0.120 on the root); tip incidence 3.5 deg; root LE x 1.271, TE x 2.151 m after incidence
  mesh volume 292.03 L vs section-area integral 292.12 L
  ailerons: eta 0.62..1.00 (y 2.125..3.428 m), hinge at 75% chord
  mast-gimbal pylon at eta 0.45 (y 1.543 m), x 1.552: pod centre z 0.010, wing underside 0.158 -> pylon 113 mm, chord 60 mm; inboard of the aileron
  booms: 50 mm at y +/-0.840 m, x 1.245..3.888 m (2.643 m), axis z 0.188 m through the wing box (layer 1's row z 0.100)
  h-tail: 1.679 x 0.373 m at z 0.288 m, c/4 x 3.561; fins 0.436 x 0.698 m, z 0.201..0.899 m
  wing-body junction (R-PD-FILLET): 1.950 m both sides — the pod crown meets the wing's lower surface
    fillet r 30 mm drawn: wetted -0.0251 m^2 (right-angle bound), 0.228 kg; the polar's Q = 1.00 now has geometry under it

========================================================================================
6. WHAT THE LOFT DOES TO THE DRAG — pd.drag_polar() on mesh-integrated areas
========================================================================================
  component               handbook m^2  mesh m^2   ratio   basis
  wing                          9.6632    9.5136   0.985   exposed (outside the pod), fillet
  pod                           1.8367    1.9711   1.073   outside wing/turret/fairings, fillet
  booms (2)                     0.6643    0.6358   0.957   
  h-tail                        1.2784    1.2712   0.994   
  fins (2)                      1.2435    1.2305   0.990   
  Starlink fairing               (CdA)    0.2370           charged by layer 1 as an excrescence
  dome                           (CdA)    0.0183           charged by layer 1 as an excrescence
  total wetted, five parts: 14.622 m^2 vs 14.686 handbook
  set for the re-run: D_POD_EQ 0.2655 (true max section, the fineness), L_POD 2.754, BOOM_L_FRAC 0.957; restored after

  part                                 layer 1      loft     delta
  wing                                 0.01060   0.01043  -0.00016
  pod                                  0.00152   0.00163  +0.00011
  booms (2)                            0.00062   0.00060  -0.00003
  h-tail                               0.00170   0.00169  -0.00001
  fins (2)                             0.00158   0.00157  -0.00002
  gimbal turret                        0.00260   0.00260  +0.00000
  Starlink fairing                     0.00064   0.00064  +0.00000
  mast gimbals (2)                     0.00501   0.00501  +0.00000
  dome mast                            0.00051   0.00051  +0.00000
  motor cooling + pusher inflow        0.00032   0.00032  -0.00000
  protuberances, seams, hatches        0.00096   0.00095  -0.00001
  CD0                                  0.02605   0.02593  -0.00011  (-0.44%)
  cruise: 20.05 -> 20.05 m/s, L/D 15.10 -> 15.14, 1368 -> 1365 W
  on station (design field, ISA, frozen pack): 1.595 -> 1.600 h (+0.3 min) against 1.5 h -> MET
  the pod part moves +0.00011 (the drawn pod, +0.000 m on layer 1's length); the wing part -0.00016: the handbook
  wets the full S_REF on both faces, the mesh does not wet the 0.150 m^2 inside the pod — the net is a saving.

========================================================================================
7. CLEARANCES — prop, slipstream, ground, roll, turret field of regard
========================================================================================
  prop plane x 2.839 m (install.X_PROP_PLANE + the pod stretch), D 0.813 m, thrust line z 0.020 m
    tip to boom skin 408 mm; disc to h-tail LE 0.628 m axially
    slipstream (actuator disc far-wake radius): cruise 388 mm, launch 367 mm, static 287 mm
    h-tail 268 mm above the thrust line -> INSIDE the cruise slipstream, INSIDE the static one;
    at layer 1's own Z_TAIL the tail would sit 180 mm above it -> INSIDE the launch wake too;
    layer 1's ETA_TAIL 0.90 assumes the tail is OUT of the wash (A-39: `dyn` prices it, R-LOFT-6)

  GROUND at airbag contact. Bag h0 625 mm (rec.AIRBAG_H0_ADOPTED; the turret lands 144 mm proud), settled 174 mm (rec.H_REST_A_MIN, the flap reseals, worst corner), emptied 50 mm (rec residual), hang 8 deg nose-up (rec); bag stowed at x 0.865 (-583 mm on the CG)
  low point                                 first contact mm  settled, level  emptied, level  emptied, hung
  prop blade stopped vertical, tip                        77             -96            -220           -492  STRIKES
  prop blade parked horizontal (hub radius)               419             250             126           -150
  pod tail cone, bottom                                  412             231             107           -157
  boom tail end, bottom                                  476             454             330            -94
  mast tip, pointing down                                317             -34            -158           -252  STRIKES
  mast pod, masts horizontal                             614             266             142             45
  turret ball bottom (proud, as landed)                  566              30             -94             -3  strikes only on an emptied bag
  belly at the turret station                            709             174              50            139
  catapult shoe                                          545             174              50            -24
  roll at rest on the bag before contact: wing tip 6.6 deg; mast pod, masts horizontal 5.2 deg; mast tip, pointing down -5.9 deg

  TURRET FIELD OF REGARD, deployed ball at z -130 mm, ray-marched (10 x 5 deg grid, 10 mm steps to 3.0 m)
    clear 87.8% of the solid angle from nadir to +10 deg; blocked by mast gimbal 1.6%, pod 10.2%, prop disc 0.4%
    highest clear elevation by azimuth (0 = ahead, 90 = starboard):
        0:  +0   10:  +0   20:  +0   30:  +0   40:  +0   50:  +0   60:  +0   70:  +5   80:  +5   90:  +5  100:  +5  110:  +5
      120:  +5  130: -10  140:  +0  150:  +5  160:  +5  170:  +0  180: -10  190:  +0  200:  +5  210:  +5  220:  +0  230: -10
      240:  +5  250:  +5  260:  +5  270:  +5  280:  +5  290:  +5  300:  +0  310:  +0  320:  +0  330:  +0  340:  +0  350:  +0

========================================================================================
8. THE PRICED ALTERNATIVE — the insulation option not adopted
========================================================================================
  adopted: env adopted (volume-limited) 5 mm — rule: env's adopted thickness (the owner's decision), which fits
  alternative: env least-mass, unconstrained 5 mm — foam + heater energy +0.000 kg (env's trade)
  it FITS: section 269 x 233 mm, d_eq 265.4 mm (+0.0), pod +0.000 m long, shell +0.000 m^2
    pod shell + frames +0.000 kg; CD0 +0.00000 (the loft polar on its pod) -> +0.0 W -> +0.000 kg of pack for the same 1.5 h
  NET on the aircraft +0.000 kg -> the adopted option stands

========================================================================================
9. THE MESH AND THE GEOMETRY FILES
========================================================================================
  component               verts   tris  V-E+F  closed  area m^2    vol L
  pod                      4514   9024      2     yes    2.2618  137.948
  wing                     2462   4920      2     yes    9.7217  292.026
  boom_stbd                 626   1248      2     yes    0.4088    4.971
  boom_port                 626   1248      2     yes    0.4088    4.971
  h_tail                    434    864      2     yes    1.2901   15.877
  fin_stbd                  338    672      2     yes    0.6441    9.031
  fin_port                  338    672      2     yes    0.6441    9.031
  starlink_fairing          466    928      2     yes    0.3145    8.395
  dome                      370    736      2     yes    0.0599    1.317
  turret                    370    736      2     yes    0.2124    9.137
  mast_pod_stbd             370    736      2     yes    0.0152    0.174
  pylon_stbd                242    480      2     yes    0.0185    0.036
  mast_stbd_1                18     32      2     yes    0.0112    0.031
  mast_stbd_2                18     32      2     yes    0.0112    0.031
  mast_stbd_3                18     32      2     yes    0.0112    0.031
  mast_pod_port             370    736      2     yes    0.0152    0.174
  pylon_port                242    480      2     yes    0.0185    0.036
  mast_port_1                18     32      2     yes    0.0112    0.031
  mast_port_2                18     32      2     yes    0.0112    0.031
  mast_port_3                18     32      2     yes    0.0112    0.031
  20 closed components, 23,672 triangles, Euler characteristic sum 40 = 2 x 20
  area check on an analytic prolate spheroid lofted by the same code (2.75 x 0.265 m): mesh 1.80954 vs exact 1.81119 m^2 (-0.091%)
  pod mesh volume 137.95 L vs section integral 138.37 L

========================================================================================
10. FILES WRITTEN under out/
========================================================================================
  out/Fischer26E - Loft Outer Mould Line.obj     725,181 bytes
  out/Fischer26E - Pod Sections.dxf     235,422 bytes
  out/Fischer26E - Loft General Arrangement 3-View.svg      18,176 bytes
  out/Fischer26E - Loft Inboard Profile.svg      15,707 bytes
  out/Fischer26E - Pod Station Offsets.txt      11,549 bytes

========================================================================================
RE-BASELINE 2 CONVERGENCE — the loft against the snapshots layer 1 now carries
========================================================================================
  figure                                          loft   layer 1     delta      tol  verdict
  pod d_eq, pack-bay section (m)                 0.265     0.265    +0.000    0.002  CONVERGED
  pod d_eq, true max section (m)                 0.265     0.265    +0.000    0.002  CONVERGED
  pod length (m)                                 2.754     2.754    +0.000    0.020  CONVERGED
    pod aft of root TE (m, POD_AFT_OF_TE)        0.599     0.599    +0.000    0.020  CONVERGED
  pack centroid (m, X_PACK_C)                    0.560     0.565    -0.005    0.010  CONVERGED
  recovery-bay centroid (m, X_REC)               2.392     2.391    +0.000    0.025  CONVERGED
  pod wetted area (m^2)                          1.971     1.837    +0.134    0.092  OUTSIDE — finding
  five-part wetted area (m^2)                   14.622    14.686    -0.064    0.734  CONVERGED
  pod mass (kg, POD_MASS)                        3.345     5.155    -1.809    0.515  OUTSIDE — finding
  avionics tray (m, X_AVIONICS, A-51)            0.890     0.890    +0.000    0.010  CONVERGED
  bay centroid aft of TE (m, REC_BAY_X_AFT_TE)     0.237     0.237    +0.000    0.025  CONVERGED
  dorsal dome (m, X_DOME, A-51)                  2.076     2.076    -0.000    0.010  CONVERGED
  10 of 12 converged. Pod mass by layer 1's own rule at the loft's length: pd.pod_mass(2.754) = 5.155 kg (-1.809 is section, frames and fillet, not length)
  the pod's wetted area over pi d_eq L is 0.858 on the mesh against the 0.80 taper factor pd.drag_polar() charges

  THE PACK AGAINST THE TURRET WELL AND THE CARRY-THROUGH (module 355 mm long at 5 mm insulation; pd.X_NOSE_KIT_AFT 0.371 m, loft turret frame 0.361 m + 5 mm)
  station                   x m fwd face  vs kit (block)  vs kit (module)  vs frame to wing LE  in run
  layer 1 X_PACK_C        0.565    0.388         +24.5 mm          +16.5 mm   +21.5 mm     +529 mm  yes
  loft as packed          0.560    0.383         +19.5 mm          +11.5 mm   +16.5 mm     +534 mm  yes
  layer 1 checks the BARE cell block against its kit face (+24.5 mm); the built module is 0.016 m longer and clears that face by 16.5 mm; against the loft's drawn frame it clears by 21.5 mm.
  the pack is entirely forward of the wing carry-through (+529 mm to the root LE at x 1.271 m).

  THE RECOVERY BAY ON LAYER 1's POD (2.754 m): x 2.166..2.734 m aft of the root TE holds 21.0 L at 85% fill against rec's 19.0 L -> FITS
  the loft's bay: x 2.166..2.636 m, 19.0 L, on a 2.754 m pod (+0.000 m): layer 1's POD_AFT_OF_TE would be 0.599 m (it carries 0.599)

  AFT STATIC MARGIN as packed (loft neutral point 42.84% MAC): 7.07% on layer 1's masses, 6.47% with the loft's pod mass, against the 5% gate -> MET (layer 1: 7.07%)

========================================================================================
UPSTREAM FINDING — numbers in layers 1-2 (and siblings) the loft contradicts
========================================================================================
  1. fischer26e_pd.py ETA_TAIL = 0.90 'OUT of the prop wash' (A-39): the drawn h-tail is 268 
     mm above the thrust line (booms through the wing box; 180 mm at layer 1's own Z_TAIL) 
     against far-wake radii of 388 mm (cruise) and 367 mm (launch): the tail is IN the wash; 
     `dyn` prices eta_t power-on and the trim step (R-DYN-4, R-LOFT-6).
  2. fischer26e_pd.py POD_MASS = 5.155 kg: the drawn shell, 8 frames, bulkhead and fillet 
     come to 3.345 kg (-1.809); pd.pod_mass() at the loft's length gives 5.155.
  3. fischer26e_pd.py drag_polar() pod wetted area pi d_eq L x 0.80 = 1.837 m^2: the mesh 
     wets 1.971 m^2 (an effective factor 0.858); the five-part CD0 moves -0.00011.

========================================================================================
REQUIREMENTS — closed by this file, and issued by it
========================================================================================
  CLOSED  R-PD-VOL           the pack fits in two layers inside a solved pack-bay section; the pod is re-sectioned
  CLOSED  R-PD-FILLET        the fillet is drawn and billed (area, mass); verification is R-LOFT-5
  CLOSED  R-REC-5            the recovery bay is drawn aft of the trailing edge and houses the packed system
  CLOSED  R-INSTALL-9        the pack-bay frames are drawn at the module's faces (frames table)
  CLOSED  R-DYN-4 (geometry) the thrust line is set by the bulkhead centre; its offset from the CG is printed
  R-LOFT-1  pod length 2.754 m (+0.000 on layer 1), 0.599 m aft of the root TE, with the 
            recovery hatch aft of the TE; `mass`/`dyn` re-close on the motor +0.000 m and the 
            pack -5 mm.
  R-LOFT-2  the propeller is PARKED horizontal (+/-15 deg) before touchdown: a blade stopped 
            vertical is 220 mm below the ground at rest on the bag; acceptance: bench park 
            test, 20/20.
  R-LOFT-3  the mast gimbals are parked with no mast below horizontal before touchdown: a 
            mast pointing down is 158 mm into the ground at rest; acceptance as R-LOFT-2.
  R-LOFT-4  the turret lands PROUD (A-50, no retract): on rec's 625 mm bag the ball is 566 mm 
            clear at first contact and 30 mm on the settled bag, but 94 mm into the ground on 
            an emptied one: the flap vent's reseal is load-bearing; acceptance: rec's drop 
            test, ball clear at rest >= 30 mm, 10/10.
  R-LOFT-5  fillet r 30 mm verified by oil flow or tufts at Re 897,697: no junction 
            separation at CL 0.80; else the polar carries Q 1.10.
  R-LOFT-6  the h-tail is 268 mm above the thrust line, inside the 388 mm cruise slipstream: 
            a power-on/off trim test; acceptance: trim change idle -> climb power < 2 deg 
            elevator (R-DYN-4, which `dyn` predicts on the upper-bound wake).
  R-LOFT-7  decision for `env`/`mass`: the 5 mm insulation fits the loft (pod +0.000 m, d_eq 
            265 mm) at a net +0.000 kg on the aircraft against the adopted 5 mm.
  R-LOFT-8  the first pod off the tool is measured against out/Fischer26E - Pod Station 
            Offsets.txt: every frame within +/-2 mm, the pack module passes the bay with 5 mm 
            clearance.
  R-LOFT-9  the pod is weighed: 3.35 kg +/-10% (shell, frames, bulkhead, fillet), else 
            POD_SHELL_KG_M2 / FRAME_KG_M are re-set from the weighed part.
  R-LOFT-10 tail-cone tufts at cruise and at climb power: attached flow on the 13.8 deg local 
            boat-tail (limit 15).

  selfcheck: 139 assertions passed.

========================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
========================================================================================
  * POD_WALL_T 4 mm, PACK_ENCL_T 3 mm, ITEM_CLEAR 5 mm, TURRET_CLEAR 10 mm, WING_ROOT_CLEAR 6 mm
      envelope rules for the inner mould line; the pod layup is `lam`'s.
  * N_MID 3, N_END 2, NOSE_TRANSITION 0.15 m, BOATTAIL_DEG 10 (limit 15, Hoerner ch. 3)
      the section family and its fairing lengths are decisions; the pack-bay semi-axes are then SOLVED.
  * AVIONICS_BOX 140 x 110 x 60 mm, ESC height 40 mm, BAG_STOW_DENSITY 300 kg/m^3, AIRBAG_SHAPE, CANOPY_FILL 0.85
      packing envelopes; no vendor drawing exists for any of them.
  * HATCH_CLEAR 15 mm, BULKHEAD_CLEAR 20 mm, LE_GAP 20 mm, STARLINK_RAMP 3:1, STARLINK_MOUNT_H 10 mm, DOME_BASE_H 10 mm
      clearances and fairing proportions (Hoerner ch. 8 for the ramps).
  * FILLET_R 30 mm, FILLER_DENSITY 350 kg/m^3; right-angle fillet area formula
      the fillet is a constant-radius strip; its area saving is a bound, its drag benefit is the polar's Q.
  * POD_SHELL_KG_M2 1.05, FRAME_KG_M 0.12, doubled-skin bulkhead
      the pod mass build-up; R-LOFT-9 weighs it.
  * booms through the wing box at x/c 0.25; BOOM_NOSE 50 mm; fin root half a boom radius into the boom; layer 1's tail-above-boom offset kept; PYLON_CHORD 60 mm
      tail and pylon layout decisions the handbook sizing left open.
  * MAST_SPREAD_DEG 120: three masts per pod, one pointing down in the worst case
      the mast-gimbal geometry is F.7A prose; the down-pointing mast is the ground-clearance case.
  * TURRET_EL_MIN -90..+10 deg, FOR grid 10 x 5 deg, march 10 mm
      the field-of-regard sampling; `isr` owns the turret's travel.
  * slipstream: actuator-disc far-wake radius at the cruise drag, the launch thrust and static
      momentum theory; a real slipstream swirls and mixes, `dyn` owns eta_t.
  * convergence tolerances: d_eq 2 mm, pod length 20 mm, pack station 10 mm, bay centroid 25 mm, wetted 5%, pod mass 10%
      what counts as agreement with layer 1's snapshots (re-baseline 2).
  * insulation adoption: env's INS_T_ADOPTED when it fits (env owns it, A-13); the other option priced on the whole aircraft
      a decision on ownership; section 8 prints the price.

```
