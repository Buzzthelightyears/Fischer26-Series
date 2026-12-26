<a id="fischer26e-sd"></a>
<!-- page: /chapters/fischer26e-structures-dynamics.html | slug: fischer26e-structures-dynamics -->

```yaml
id: "F.E-SD"
title: Fischer 26E — Structures and Dynamics
cluster: FISCHER26
source: /chapters/fischer26e-structures-dynamics.html
depends_on: ["F.E-PD", "F.7E", "F.1"]
related: ["F.M-SD", "F.B", "F.9"]
influences: ["F.E-PD", "F.BE"]
status: reference
trl: 2
```

## Fischer 26E — Structures and Dynamics

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


*Source page:* `/chapters/fischer26e-structures-dynamics.html`

*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-SD

*Summary:* Flight envelope, spanwise loads, spar sizing, the four joints that carry the aircraft on the rail and on the ground, static stability and trim across a what-is-fitted CG envelope, control authority, aeroelastic requirements, and recovery sizing for a belly-mounted cooled gimbal. Computed by `fischer26e_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E is **gust-critical by a wide margin** — a 15.24 m/s gust at V_Cmax demands **4.50 g** against a 3.8 g manoeuvre floor, the direct price of a 13.8 kg/m² wing loading that the catapult and the endurance mission both want. The wing is a **stiffness structure**: strength asks for 66 mm² of cap and stiffness for 116 mm², so the cap carries a 0.75 strength margin it never uses. The largest single load in the aircraft is not aerodynamic: it is **2.27 kN** of pack retention in the USAR.561 forward crash case, arriving at the gimbal bulkhead, which `install`'s retention (2.3% of the pack, carried by layer 1) is built for. The aircraft is statically stable and trims across every fit with at most 7.9° of elevator. Two things fail and are published as failures: the rudder holds only **3.5 m/s** of crosswind at rail exit against an 8 m/s requirement, and a full-open parachute deployment is flyable only below 9.4 m/s EAS — 0.73 V_S1 — so the canopy **must be reefed**.

### 1. Flight envelope

All speeds EAS at sea level; nothing burns, so there is one mass. V_C is the cruise layer 1 **derives** at altitude (20.05 m/s TAS → 16.66 m/s EAS); V_Cmax is a decision — the mapper has no fast leg — at 1.30 V_C; V_D follows USAR.335.

| | m/s EAS |
|---|---:|
| V_S1 | 12.81 |
| V_A | 24.98 |
| V_C (derived) | 16.66 |
| V_Cmax | 21.66 |
| V_D | 24.06 |

| Gust case | μ | K_g | n |
|---|---:|---:|---:|
| VC | 6.70 | 0.491 | +3.69 / -1.69 |
| VCmax | 6.70 | 0.491 | +4.50 / -2.50 |
| VD | 6.70 | 0.491 | +2.94 / -0.94 |

Limit **4.50 / -2.28 g**, ultimate 6.75 / -3.43 g, governed by the gust at V_Cmax. V_A (24.98) exceeds V_C, so the wing is aerodynamically limited to 1.69 g at cruise and the design factor is reached only by a gust the autopilot never commanded. Every figure here is a standard-day figure by construction: EAS does not change with altitude.

### 2. Spanwise loads and the spar

Schrenk distribution with inertia relief from the wing's own mass and the 0.60 kg mast gimbal hung at 1.543 m, which relieves the root moment by 2.5%. Root ultimate moment **2,396 Nm**, shear 1,582 N.

| Cap criterion | mm² |
|---|---:|
| strength (compression, 340 MPa design) | 66.2 |
| crippling (30 mm flange, b/t 12) | 75.0 |
| stiffness (tip 5% of semi-span at limit) | 116.1 |
| **adopted, driven by stiffness** | **116.1** |

Web 1.50 mm (5 plies), driven by buckling: 9.9 MPa applied against 15.9 MPa critical. The 171 mm tip deflection is a **sizing target read back**, not a prediction — the skins are not in this section, and `flutter`'s box FE will give the number a proof test can be judged against. Spar mass 2.25 kg for both wings, 14% of the 16.07 kg layer 1 carries for the wing.

### 3. Joints and fittings

| Joint | Ultimate load | Sized on | Margin |
|---|---:|---|---:|
| wing root, 4 × M8 double shear | 22.50 kN cap load | bearing on 4 mm | 0.59 (×1.5 attachment factor) |
| catapult shoe, 4.02 g × 1.5 | 5.64 kN | bolts + bearing into the keel | 3.29 |
| pack retention, 9 g forward | **2.27 kN** | nothing yet — R-SD-PACK-1 | — |
| tail booms, ⌀50 mm carbon tube | 403 N per boom, 801 Nm | wall 1.25 mm at 400 MPa | 0.14; f1 20.9 Hz |
| gimbal mount, 6 g airbag landing | 351 N | the turret's own rating — quote-only | R-PD-GIMBAL-G |

The catapult shoe load passes **through the pack** every launch (675 N on the retention), which makes the pack mount a fatigue item (R-SD-SHOE-1).

### 4. Static stability and trim

Neutral point **42.80% MAC** on the handbook downwash gradient 0.305; no lattice value exists yet and the band is degenerate (R-SD-NP). The tail incidence is solved, not chosen: -5.50° trims the design cruise at mid-CG with the elevator at zero (adopted -5.5°).

| Fit | kg | CG | SM | δ_e at V_C |
|---|---:|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 65.08 | 25.19% | 17.61% | -3.29° |
| salvage EO gimbal, Starlink, masts, dome | 62.30 | 32.95% | 9.85% | +2.09° |
| full set, masts removed (workshop swap) | 63.58 | 24.49% | 18.31% | -3.51° |
| salvage gimbal, masts removed | 60.80 | 32.40% | 10.39% | +1.90° |
| full set, no Starlink (LOS-only sortie) | 63.82 | 28.15% | 14.65% | -1.13° |
| salvage gimbal, no Starlink, masts removed | 59.54 | 35.73% | 7.07% | +3.98° |

Static margin 18.31% forward / 7.07% aft against 30% / 5% gates: met. The largest trim deflection anywhere in the envelope, at 1.1 V_S1 on the most-forward fit, is 7.89° of the 17.5° reserved for trim.

### 5. Control authority

Ailerons (25% chord, outer 38% semi-span, ±20°): pb/2V 0.138 rad against a 0.07 floor, 38°/s at V_C. Rudders on two fins (±25°): the 8 m/s crosswind requirement at 1.2 V_S1 is 27.5° of sideslip and needs 53.8° of rudder — **FAILED**; the fins hold **3.5 m/s** (R-SD-XWIND), and `ops` writes the launch limit on that with the rail pointed into wind. The pusher puts no propwash over the tail, so this is all the authority there is at low speed. `dyn` computes the modes; the dihedral/weathercock ratio here is 0.61.

### 6. Aeroelasticity — requirements

Box GJ at the root 111,066 Nm² on web-thickness skins; strip-theory divergence 400 m/s EAS against 1.2 V_D = 28.9 — crude, and `flutter` computes it properly. **R-SD-FLUT-1**: V_flutter ≥ 1.2 V_D with every surface mass-balanced; on a 6.86 m span carried on two ⌀50 mm booms the **tail on the booms** is the likely binding case. **R-SD-GVT-1**: first wing bending, first wing torsion, first boom bending and the tail-on-booms mode measured before first flight; `fcs`'s notch is centred on them.

### 7. Recovery

Canopy for 5.0 m/s at 65.08 kg at the 1,500 m field: **S_o 64.3 m²**, D_o 9.05 m, cross, C_D 0.75. A full-open deployment at V_D is 29.5 g on the infinite-mass bound against a 4.50 g wing; the speed a full-open deployment can be taken at is **9.40 m/s EAS, 0.73 V_S1** — not a flying speed, so the canopy is reefed (R-SD-REEF, `rec`). The airbag needs 327 mm of stroke to hold the turret to 6 g and must hold the pod 471 mm off the ground at contact, because the turret sits 144 mm proud of the belly (R-SD-GIMBAL-LAND: retract it above the bag plane, or qualify it). The recovery mass this layer estimates, 4.54 kg, is against the 7.26 kg layer 1 carries; `rec` converges the fixed point.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 2: STRUCTURES AND DYNAMICS
==============================================================================

1. FLIGHT ENVELOPE (EAS, sea level, MTOW — nothing burns, so one mass)
  V_S1 12.81   V_A 24.98   V_C 16.66 (derived, 20.05 TAS at 3,700 m)   V_Cmax 21.66 (1.30 V_C, ASSUMED)   V_D 24.06 m/s
  wing loading 135.8 N/m^2 (13.85 kg/m^2) — set by the catapult rule, and it is
  what makes this aircraft GUST-critical:
    gust at VC   : mu  6.70  Kg 0.491  n = +3.69 / -1.69
    gust at VCmax: mu  6.70  Kg 0.491  n = +4.50 / -2.50
    gust at VD   : mu  6.70  Kg 0.491  n = +2.94 / -0.94
  manoeuvre floor +3.8 g;  stall-limited at V_Cmax 2.86 g
  LIMIT  +4.50 / -2.28 g   ULTIMATE +6.75 / -3.43 g
  governing: gust at V_Cmax. V_A (24.98) exceeds V_C: the wing is aerodynamically limited to 1.69 g at V_C and the
  design factor is reached only by a gust the autopilot never commanded.
  Every figure is a STANDARD-DAY figure; EAS does not change with altitude, which is
  the point of building the envelope on it.

==============================================================================
2. SPANWISE LOADS — Schrenk, inertia relief, mast gimbal hung at 1.543 m
==============================================================================
  limit    n +4.50: root shear   1054.9 N   root moment   1597.4 Nm   root running load   402.8 N/m   tip  111.5 N/m
  ULTIMATE n +6.75: root shear   1582.4 N   root moment   2396.1 Nm   root running load   604.1 N/m   tip  167.2 N/m
  without the mast gimbal: root moment   2458.1 Nm  (-2.5% with it)
  relief invariance: +0.5 kg on the wing AND on MTOW moves the root moment +0.00e+00

==============================================================================
3. SPAR — two-cap carbon box, sized by the largest of three criteria
==============================================================================
  root depth 106.5 mm (0.86 x 123.8 mm max thickness)
  cap area: strength   66.2 mm^2   crippling   75.0   stiffness  116.1  ->  ADOPTED 116.1 mm^2, driven by stiffness
  cap 30 mm wide x 3.87 mm thick (12.9 plies of UD)
  web: shear 0.33 mm, min gauge 0.90, buckling 1.28 -> 1.50 mm (5 plies), driven by buckling
       applied 9.9 MPa vs allowable 45, buckling 15.9 MPa
  tip deflection at limit 171.4 mm = 5.00% of semi-span (limit 5%) — a sizing target read back, NOT a prediction (the skins are not in this section)
  spar mass, both wings: caps 0.966 + webs 1.280 = 2.245 kg (14% of layer 1's 16.07 kg wing)
  cap stress at ultimate 194 MPa vs 340 design: MS +0.75 (the margin a stiffness-driven cap always carries)

==============================================================================
4. JOINTS AND FITTINGS
==============================================================================
  4a wing root: cap load at ultimate 22.50 kN; 4 x M8 A4-70 double shear 128.68 kN -> MS +4.72
      bearing 119 MPa on 5.93 mm lug (`lam`) vs 189 design -> MS +0.59 (x1.5 attachment factor MET)
  4b catapult shoe: corner peak 5.89 g x 65.08 kg x 1.5 = 5.64 kN ultimate, into the pack-bay keel frame
      4 x M8 single shear 64.34 kN -> MS +10.42; bearing 44 MPa -> MS +3.29
      the shoe load passes THROUGH the pack: 5.89 g on 17.13 kg = 989 N on the pack retention, every launch (fatigue: R-SD-SHOE-1)
  4c pack retention, USAR.561 emergency landing 9 g fwd on 17.13 kg: 2.27 kN ultimate forward — the largest single load in the aircraft,
      and it arrives at the gimbal bulkhead. Layer 1's 2% pack-mount allowance (0.39 kg) is install's build-up, carried by layer 1; the keel is `lam`'s and `install`'s (R-SD-PACK-1, A-8).
  4d tail booms: tail ultimate 806 N (gust 425 + trim 112, x1.5), 403 N per boom on a 1.99 m cantilever -> 801 Nm
      50 mm tube, wall 1.25 mm: 352 MPa vs 400, tip deflection at limit 112.4 mm, 0.657 kg each, f1 20.9 Hz
      R-SD-BOOM: the boom's first bending mode carries the tail; `flutter` needs it as a
      measured frequency, and this is the tube it must be measured on.
  4e gimbal mount: 3.97 kg at 6 g airbag landing x1.5 = 351 N; the turret's own shock rating is quote-only (R-PD-GIMBAL-G)

==============================================================================
5. STATIC STABILITY AND TRIM
==============================================================================
  neutral point 42.80% MAC on the handbook downwash 0.305 (a_w 4.784, a_t 3.731, pod -1.73%); no lattice value yet — R-SD-NP
  CG envelope 24.49% .. 35.73% MAC from what is fitted:
    full set: cooled gimbal, Starlink, masts, dome        65.08 kg  25.19%  SM 17.61%
    salvage EO gimbal, Starlink, masts, dome              62.30 kg  32.95%  SM  9.85%
    full set, masts removed (workshop swap)               63.58 kg  24.49%  SM 18.31%
    salvage gimbal, masts removed                         60.80 kg  32.40%  SM 10.39%
    full set, no Starlink (LOS-only sortie)               63.82 kg  28.15%  SM 14.65%
    salvage gimbal, no Starlink, masts removed            59.54 kg  35.73%  SM  7.07%
  static margin fwd 18.31% / aft 7.07% against gates 30% / 5% -> MET
  tail incidence for zero elevator at cruise, mid CG: -5.50 deg (adopted I_TAIL_DEG -5.5)
  trim across the envelope at V_C 16.66 EAS and at 1.1 V_S1 14.10:
  case                                                     V  alpha   CL_w   CL_t    d_e
  full set: cooled gimbal, Starlink, masts, dome       16.66   6.40  0.827 -0.234  -3.29
  full set: cooled gimbal, Starlink, masts, dome       14.10  10.17  1.142 -0.217  -7.59
  salvage EO gimbal, Starlink, masts, dome             16.66   5.76  0.773 -0.070   2.09
  salvage EO gimbal, Starlink, masts, dome             14.10   9.28  1.067  0.009  -0.16
  full set, masts removed (workshop swap)              16.66   6.21  0.810 -0.250  -3.51
  full set, masts removed (workshop swap)              14.10   9.90  1.119 -0.240  -7.89
  salvage gimbal, masts removed                        16.66   5.56  0.757 -0.086   1.90
  salvage gimbal, masts removed                        14.10   9.00  1.044 -0.013  -0.42
  full set, no Starlink (LOS-only sortie)              16.66   6.12  0.804 -0.169  -1.13
  full set, no Starlink (LOS-only sortie)              14.10   9.79  1.109 -0.127  -4.60
  salvage gimbal, no Starlink, masts removed           16.66   5.29  0.734 -0.024   3.98
  salvage gimbal, no Starlink, masts removed           14.10   8.62  1.012  0.073   2.45
  largest trim deflection 7.89 deg of 17.5 available (70% of 25) -> MET

==============================================================================
6. CONTROL AUTHORITY
==============================================================================
  ailerons 25% chord over the outer 38% semi-span, +/-20 deg:
    Cl_da 0.2688/rad, Clp -0.682, pb/2V 0.138 rad (floor 0.07), 38.3 deg/s at V_C -> MET
    at 1.2 V_S1: 35.4 deg/s — the roll rate on the rail exit, in a gust
  fins x2, rudders +/-25 deg: Cn_dr 0.0361, Cn_beta 0.0706 per rad
    8 m/s crosswind at 1.2 V_S1 = 27.5 deg sideslip; rudder to hold it 53.8 deg -> FAILED
    crosswind LIMIT at rail exit 3.5 m/s (R-SD-XWIND: the rail is pointed into wind and the
    autopilot crabs; this is the sideslip the fins hold, and `ops` writes the launch limit on it)
  Cl_beta -0.0429 (2 deg dihedral + high wing), |Cl_beta/Cn_beta| 0.61 (in band); `dyn` computes the modes
  the pusher gives NO propwash over the tail: authority at 1.1 V_S1 is what the table
  above says and no more; the elevator sees free stream, which is why the tail is at Vh 0.40

==============================================================================
7. AEROELASTICITY — stated as requirements, not results
==============================================================================
  box GJ at root 111,066 Nm^2 (web-thickness skins, Bredt, 40% chord box — ASSUMED)
  strip-theory divergence 400.3 m/s EAS vs 1.2 V_D 28.9 -> MET (crude; `flutter` computes it)
  R-SD-FLUT-1: V_flutter >= 1.2 V_D = 28.9 m/s EAS with all surfaces mass-balanced; the 6.86 m span and 50 mm booms make the TAIL the likely binding case, not the wing.
  R-SD-GVT-1: first wing bending, first wing torsion, first boom bending, tail on booms —
  measured by GVT before first flight; the notch `fcs` needs is centred on them.

==============================================================================
8. RECOVERY — parachute + airbag on a gimbal-carrying belly
==============================================================================
  canopy for 5.0 m/s at 65.08 kg at the 1,500 m field (rho 1.058): S_o 64.34 m^2, D_o 9.05 m, cross, C_D 0.75
  full-open at V_D 24.06 m/s EAS, infinite-mass bound: 18.8 kN = 29.5 g — against a wing built for 4.50 g limit -> FAILED
  the speed a full-open deployment can be taken at: 9.40 m/s EAS (0.73 V_S1) -> NOT FLYABLE: reefing required, R-SD-REEF
  airbag: 5.0 m/s onto 6 g (the turret's assumed limit) at eta 0.65 -> stroke 327 mm; the turret sits 144 mm proud of the belly, so the bag must hold the pod 471 mm off the ground at contact
  landing energy 813 J; a 5.0 m/s landing is a LIMIT load and carries x1.5
  mass estimate: canopy + bag + bridle 4.31 kg, airbag 0.23 kg -> 4.54 kg (layer 1 carries 7.26); `rec` converges the fixed point
  minimum safe deployment height: owned by `rec` (integrated V_D upset, staged opening)
  R-SD-GIMBAL-LAND: the turret shall either retract above the airbag contact plane or be
  qualified to 6 g x 1.5 on its mount; the cooled dewar is the fragile item.

  selfcheck: 29 assertions passed.

==============================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
==============================================================================
  * V_CMAX = 1.30 V_C
      the mapper has no fast leg; the maximum operating speed is a decision, written as one.
  * negative CLmax = 0.8 CLmax, tail trim arm 15% MAC in the tail load, 0.5 g rail side load
      handbook proportions for the load cases.
  * T_FITTING 4 mm, boom OD 50 mm, tube allowables E 110 GPa / 400 MPa, 15% boom fitting mass
      class figures for a rolled carbon tube; `lam` owns the laminate.
  * elevator tau 0.55, aileron tau 0.45, DE_MAX 25, DA_MAX 20, DR_MAX 25, 70% trim reserve, pb/2V 0.07, 8 m/s crosswind
      control-surface effectiveness and travel are handbook; the crosswind is a requirement written here.
  * box 40% chord, e = 0.10 MAC, G_WEB 12 GPa
      the torsion box the divergence estimate uses; `flutter` and `lam` replace it.
  * cross canopy C_D 0.75, Cx 1.1, airbag eta 0.65, 6 g on the turret, recovery mass 60 g/m^2 + 0.45 kg
      Knacke class figures and an assumed gimbal landing limit (R-PD-GIMBAL-G).

==============================================================================
REQUIREMENTS ISSUED BY THIS LAYER
==============================================================================
  R-SD-NP      a computed downwash gradient (lattice) to band the neutral point; the handbook is alone.
  R-SD-SHOE-1  the catapult shoe load passes through the pack retention every launch: fatigue spectrum.
  R-SD-PACK-1  the 9 g forward pack retention is the largest load in the aircraft and has no structure sized for it.
  R-SD-BOOM    boom first bending measured; `flutter` binds on the tail, not the wing.
  R-SD-FLUT-1  V_flutter >= 1.2 V_D, all surfaces balanced.   R-SD-GVT-1 four modes measured before flight.
  R-SD-REEF    if the full-open deployment speed is below 1.1 V_S1, `rec` must reef.
  R-SD-GIMBAL-LAND the turret retracts above the airbag plane or is qualified to the landing g.
  R-SD-XWIND   the launch crosswind limit the fins give is below the 8 m/s requirement; `ops` owns it.
  R-SD-REC-MASS the recovery estimate here exceeds layer 1's row; `rec` converges the fixed point and `mass` composes it.

```
