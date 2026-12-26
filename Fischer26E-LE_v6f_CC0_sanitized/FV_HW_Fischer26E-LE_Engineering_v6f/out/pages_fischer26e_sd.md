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

*Source page:* `/chapters/fischer26e-structures-dynamics.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.E-SD

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*

*Summary:* Flight envelope, spanwise loads, spar sizing, the four joints that carry the aircraft on the rail and on the ground, static stability and trim across a what-is-fitted CG envelope, control authority, aeroelastic requirements, and recovery sizing for a belly-mounted cooled gimbal. Computed by `fischer26e_sd.py`; this page is generated from it.

> **KEY TAKEAWAY:** The 26E is **gust-critical by a wide margin** — a 15.24 m/s gust at V_Cmax demands **4.54 g** against a 3.8 g manoeuvre floor, the direct price of a 13.8 kg/m² wing loading that the catapult and the endurance mission both want. The wing is a **stiffness structure**: strength asks for 63 mm² of cap and stiffness for 111 mm², so the cap carries a 0.76 strength margin it never uses. The largest single load in the aircraft is not aerodynamic: it is **2.04 kN** of pack retention in the USAR.561 forward crash case, arriving at the gimbal bulkhead, which `install`'s retention (2.5% of the pack, carried by layer 1) is built for. The aircraft is statically stable and trims across every fit with at most 9.0° of elevator. Two things fail and are published as failures: the rudder holds only **3.5 m/s** of crosswind at rail exit against an 8 m/s requirement, and a full-open parachute deployment is flyable only below 9.4 m/s EAS — 0.74 V_S1 — so the canopy **must be reefed**.

### 1. Flight envelope

All speeds EAS at sea level; nothing burns, so there is one mass. V_C is the cruise layer 1 **derives** at altitude (20.05 m/s TAS → 16.65 m/s EAS); V_Cmax is a decision — the mapper has no fast leg — at 1.30 V_C; V_D follows USAR.335.

| | m/s EAS |
|---|---:|
| V_S1 | 12.81 |
| V_A | 24.97 |
| V_C (derived) | 16.65 |
| V_Cmax | 21.65 |
| V_D | 24.05 |

| Gust case | μ | K_g | n |
|---|---:|---:|---:|
| VC | 6.89 | 0.497 | +3.73 / -1.73 |
| VCmax | 6.89 | 0.497 | +4.54 / -2.54 |
| VD | 6.89 | 0.497 | +2.97 / -0.97 |

Limit **4.54 / -2.28 g**, ultimate 6.81 / -3.43 g, governed by the gust at V_Cmax. V_A (24.97) exceeds V_C, so the wing is aerodynamically limited to 1.69 g at cruise and the design factor is reached only by a gust the autopilot never commanded. Every figure here is a standard-day figure by construction: EAS does not change with altitude.

### 2. Spanwise loads and the spar

Schrenk distribution with inertia relief from the wing's own mass and the 0.60 kg mast gimbal hung at 1.501 m, which relieves the root moment by 2.7%. Root ultimate moment **2,221 Nm**, shear 1,508 N.

| Cap criterion | mm² |
|---|---:|
| strength (compression, 340 MPa design) | 63.0 |
| crippling (30 mm flange, b/t 12) | 75.0 |
| stiffness (tip 5% of semi-span at limit) | 110.6 |
| **adopted, driven by stiffness** | **110.6** |

Web 1.50 mm (5 plies), driven by buckling: 9.7 MPa applied against 16.8 MPa critical. The 167 mm tip deflection is a **sizing target read back**, not a prediction — the skins are not in this section, and `flutter`'s box FE will give the number a proof test can be judged against. Spar mass 2.11 kg for both wings, 14% of the 15.25 kg layer 1 carries for the wing.

### 3. Joints and fittings

| Joint | Ultimate load | Sized on | Margin |
|---|---:|---|---:|
| wing root, 4 × M8 double shear | 21.43 kN cap load | bearing on 4 mm | 0.67 (×1.5 attachment factor) |
| catapult shoe, 4.02 g × 1.5 | 5.33 kN | bolts + bearing into the keel | 3.54 |
| pack retention, 9 g forward | **2.04 kN** | nothing yet — R-SD-PACK-1 | — |
| tail booms, ⌀50 mm carbon tube | 382 N per boom, 740 Nm | wall 1.25 mm at 400 MPa | 0.23; f1 22.0 Hz |
| gimbal mount, 6 g airbag landing | 351 N | the turret's own rating — quote-only | R-PD-GIMBAL-G |

The catapult shoe load passes **through the pack** every launch (606 N on the retention), which makes the pack mount a fatigue item (R-SD-SHOE-1).

### 4. Static stability and trim

Neutral point **42.65% MAC** on the handbook downwash gradient 0.305; no lattice value exists yet and the band is degenerate (R-SD-NP). The tail incidence is solved, not chosen: -5.73° trims the design cruise at mid-CG with the elevator at zero (adopted -5.5°).

| Fit | kg | CG | SM | δ_e at V_C |
|---|---:|---:|---:|---:|
| full set: cooled gimbal, Starlink, masts, dome | 61.57 | 24.33% | 18.31% | -3.77° |
| salvage EO gimbal, Starlink, masts, dome | 58.80 | 32.91% | 9.74% | +2.18° |
| full set, masts removed (workshop swap) | 60.07 | 23.13% | 19.52% | -4.30° |
| salvage gimbal, masts removed | 57.30 | 31.87% | 10.77% | +1.69° |
| full set, no Starlink (LOS-only sortie) | 60.31 | 27.61% | 15.03% | -1.37° |
| salvage gimbal, no Starlink, masts removed | 56.04 | 35.57% | 7.07% | +3.99° |

Static margin 19.52% forward / 7.07% aft against 30% / 5% gates: met. The largest trim deflection anywhere in the envelope, at 1.1 V_S1 on the most-forward fit, is 8.98° of the 17.5° reserved for trim.

### 5. Control authority

Ailerons (25% chord, outer 38% semi-span, ±20°): pb/2V 0.138 rad against a 0.07 floor, 39°/s at V_C. Rudders on two fins (±25°): the 8 m/s crosswind requirement at 1.2 V_S1 is 27.5° of sideslip and needs 53.8° of rudder — **FAILED**; the fins hold **3.5 m/s** (R-SD-XWIND), and `ops` writes the launch limit on that with the rail pointed into wind. The pusher puts no propwash over the tail, so this is all the authority there is at low speed. `dyn` computes the modes; the dihedral/weathercock ratio here is 0.61.

### 6. Aeroelasticity — requirements

Box GJ at the root 102,323 Nm² on web-thickness skins; strip-theory divergence 406 m/s EAS against 1.2 V_D = 28.9 — crude, and `flutter` computes it properly. **R-SD-FLUT-1**: V_flutter ≥ 1.2 V_D with every surface mass-balanced; on a 6.67 m span carried on two ⌀50 mm booms the **tail on the booms** is the likely binding case. **R-SD-GVT-1**: first wing bending, first wing torsion, first boom bending and the tail-on-booms mode measured before first flight; `fcs`'s notch is centred on them.

### 7. Recovery

Canopy for 5.0 m/s at 61.57 kg at the 1,500 m field: **S_o 60.9 m²**, D_o 8.80 m, cross, C_D 0.75. A full-open deployment at V_D is 29.5 g on the infinite-mass bound against a 4.54 g wing; the speed a full-open deployment can be taken at is **9.44 m/s EAS, 0.74 V_S1** — not a flying speed, so the canopy is reefed (R-SD-REEF, `rec`). The airbag needs 327 mm of stroke to hold the turret to 6 g and must hold the pod 471 mm off the ground at contact, because the turret sits 144 mm proud of the belly (R-SD-GIMBAL-LAND: retract it above the bag plane, or qualify it). The recovery mass this layer estimates, 4.33 kg, is against the 7.01 kg layer 1 carries; `rec` converges the fixed point.

### Calculator listing

```
==============================================================================
FISCHER 26E — LAYER 2: STRUCTURES AND DYNAMICS
==============================================================================

1. FLIGHT ENVELOPE (EAS, sea level, MTOW — nothing burns, so one mass)
  V_S1 12.81   V_A 24.97   V_C 16.65 (derived, 20.05 TAS at 3,700 m)   V_Cmax 21.65 (1.30 V_C, ASSUMED)   V_D 24.05 m/s
  wing loading 135.7 N/m^2 (13.84 kg/m^2) — set by the catapult rule, and it is
  what makes this aircraft GUST-critical:
    gust at VC   : mu  6.89  Kg 0.497  n = +3.73 / -1.73
    gust at VCmax: mu  6.89  Kg 0.497  n = +4.54 / -2.54
    gust at VD   : mu  6.89  Kg 0.497  n = +2.97 / -0.97
  manoeuvre floor +3.8 g;  stall-limited at V_Cmax 2.86 g
  LIMIT  +4.54 / -2.28 g   ULTIMATE +6.81 / -3.43 g
  governing: gust at V_Cmax. V_A (24.97) exceeds V_C: the wing is aerodynamically limited to 1.69 g at V_C and the
  design factor is reached only by a gust the autopilot never commanded.
  Every figure is a STANDARD-DAY figure; EAS does not change with altitude, which is
  the point of building the envelope on it.

==============================================================================
2. SPANWISE LOADS — Schrenk, inertia relief, mast gimbal hung at 1.501 m
==============================================================================
  limit    n +4.54: root shear   1005.1 N   root moment   1480.9 Nm   root running load   394.9 N/m   tip  109.3 N/m
  ULTIMATE n +6.81: root shear   1507.6 N   root moment   2221.3 Nm   root running load   592.4 N/m   tip  164.0 N/m
  without the mast gimbal: root moment   2282.1 Nm  (-2.7% with it)
  relief invariance: +0.5 kg on the wing AND on MTOW moves the root moment +0.00e+00

==============================================================================
3. SPAR — two-cap carbon box, sized by the largest of three criteria
==============================================================================
  root depth 103.6 mm (0.86 x 120.5 mm max thickness)
  cap area: strength   63.0 mm^2   crippling   75.0   stiffness  110.6  ->  ADOPTED 110.6 mm^2, driven by stiffness
  cap 30 mm wide x 3.69 mm thick (12.3 plies of UD)
  web: shear 0.32 mm, min gauge 0.90, buckling 1.25 -> 1.50 mm (5 plies), driven by buckling
       applied 9.7 MPa vs allowable 45, buckling 16.8 MPa
  tip deflection at limit 166.8 mm = 5.00% of semi-span (limit 5%) — a sizing target read back, NOT a prediction (the skins are not in this section)
  spar mass, both wings: caps 0.896 + webs 1.212 = 2.107 kg (14% of layer 1's 15.25 kg wing)
  cap stress at ultimate 194 MPa vs 340 design: MS +0.76 (the margin a stiffness-driven cap always carries)

==============================================================================
4. JOINTS AND FITTINGS
==============================================================================
  4a wing root: cap load at ultimate 21.43 kN; 4 x M8 A4-70 double shear 128.68 kN -> MS +5.00
      bearing 113 MPa on 5.93 mm lug (`lam`) vs 189 design -> MS +0.67 (x1.5 attachment factor MET)
  4b catapult shoe: corner peak 5.89 g x 61.57 kg x 1.5 = 5.33 kN ultimate, into the pack-bay keel frame
      4 x M8 single shear 64.34 kN -> MS +11.07; bearing 42 MPa -> MS +3.54
      the shoe load passes THROUGH the pack: 5.89 g on 15.39 kg = 889 N on the pack retention, every launch (fatigue: R-SD-SHOE-1)
  4c pack retention, USAR.561 emergency landing 9 g fwd on 15.39 kg: 2.04 kN ultimate forward — the largest single load in the aircraft,
      and it arrives at the gimbal bulkhead. Layer 1's 2% pack-mount allowance (0.38 kg) is install's build-up, carried by layer 1; the keel is `lam`'s and `install`'s (R-SD-PACK-1, A-8).
  4d tail booms: tail ultimate 764 N (gust 403 + trim 107, x1.5), 382 N per boom on a 1.94 m cantilever -> 740 Nm
      50 mm tube, wall 1.25 mm: 325 MPa vs 400, tip deflection at limit 98.5 mm, 0.639 kg each, f1 22.0 Hz
      R-SD-BOOM: the boom's first bending mode carries the tail; `flutter` needs it as a
      measured frequency, and this is the tube it must be measured on.
  4e gimbal mount: 3.97 kg at 6 g airbag landing x1.5 = 351 N; the turret's own shock rating is quote-only (R-PD-GIMBAL-G)

==============================================================================
5. STATIC STABILITY AND TRIM
==============================================================================
  neutral point 42.65% MAC on the handbook downwash 0.305 (a_w 4.784, a_t 3.731, pod -1.88%); no lattice value yet — R-SD-NP
  CG envelope 23.13% .. 35.57% MAC from what is fitted:
    full set: cooled gimbal, Starlink, masts, dome        61.57 kg  24.33%  SM 18.31%
    salvage EO gimbal, Starlink, masts, dome              58.80 kg  32.91%  SM  9.74%
    full set, masts removed (workshop swap)               60.07 kg  23.13%  SM 19.52%
    salvage gimbal, masts removed                         57.30 kg  31.87%  SM 10.77%
    full set, no Starlink (LOS-only sortie)               60.31 kg  27.61%  SM 15.03%
    salvage gimbal, no Starlink, masts removed            56.04 kg  35.57%  SM  7.07%
  static margin fwd 19.52% / aft 7.07% against gates 30% / 5% -> MET
  tail incidence for zero elevator at cruise, mid CG: -5.73 deg (adopted I_TAIL_DEG -5.5)
  trim across the envelope at V_C 16.65 EAS and at 1.1 V_S1 14.09:
  case                                                     V  alpha   CL_w   CL_t    d_e
  full set: cooled gimbal, Starlink, masts, dome       16.65   6.43  0.829 -0.250  -3.77
  full set: cooled gimbal, Starlink, masts, dome       14.09  10.21  1.144 -0.239  -8.26
  salvage EO gimbal, Starlink, masts, dome             16.65   5.73  0.771 -0.068   2.18
  salvage EO gimbal, Starlink, masts, dome             14.09   9.24  1.064  0.012  -0.04
  full set, masts removed (workshop swap)              16.65   6.23  0.813 -0.278  -4.30
  full set, masts removed (workshop swap)              14.09   9.94  1.122 -0.277  -8.98
  salvage gimbal, masts removed                        16.65   5.54  0.755 -0.094   1.69
  salvage gimbal, masts removed                        14.09   8.97  1.041 -0.025  -0.70
  full set, no Starlink (LOS-only sortie)              16.65   6.13  0.804 -0.177  -1.37
  full set, no Starlink (LOS-only sortie)              14.09   9.79  1.110 -0.139  -4.94
  salvage gimbal, no Starlink, masts removed           16.65   5.24  0.730 -0.025   3.99
  salvage gimbal, no Starlink, masts removed           14.09   8.56  1.007  0.071   2.47
  largest trim deflection 8.98 deg of 17.5 available (70% of 25) -> MET

==============================================================================
6. CONTROL AUTHORITY
==============================================================================
  ailerons 25% chord over the outer 38% semi-span, +/-20 deg:
    Cl_da 0.2688/rad, Clp -0.682, pb/2V 0.138 rad (floor 0.07), 39.4 deg/s at V_C -> MET
    at 1.2 V_S1: 36.4 deg/s — the roll rate on the rail exit, in a gust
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
  box GJ at root 102,323 Nm^2 (web-thickness skins, Bredt, 40% chord box — ASSUMED)
  strip-theory divergence 405.8 m/s EAS vs 1.2 V_D 28.9 -> MET (crude; `flutter` computes it)
  R-SD-FLUT-1: V_flutter >= 1.2 V_D = 28.9 m/s EAS with all surfaces mass-balanced; the 6.67 m span and 50 mm booms make the TAIL the likely binding case, not the wing.
  R-SD-GVT-1: first wing bending, first wing torsion, first boom bending, tail on booms —
  measured by GVT before first flight; the notch `fcs` needs is centred on them.

==============================================================================
8. RECOVERY — parachute + airbag on a gimbal-carrying belly
==============================================================================
  canopy for 5.0 m/s at 61.57 kg at the 1,500 m field (rho 1.058): S_o 60.87 m^2, D_o 8.80 m, cross, C_D 0.75
  full-open at V_D 24.05 m/s EAS, infinite-mass bound: 17.8 kN = 29.5 g — against a wing built for 4.54 g limit -> FAILED
  the speed a full-open deployment can be taken at: 9.44 m/s EAS (0.74 V_S1) -> NOT FLYABLE: reefing required, R-SD-REEF
  airbag: 5.0 m/s onto 6 g (the turret's assumed limit) at eta 0.65 -> stroke 327 mm; the turret sits 144 mm proud of the belly, so the bag must hold the pod 471 mm off the ground at contact
  landing energy 770 J; a 5.0 m/s landing is a LIMIT load and carries x1.5
  mass estimate: canopy + bag + bridle 4.10 kg, airbag 0.23 kg -> 4.33 kg (layer 1 carries 7.01); `rec` converges the fixed point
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
