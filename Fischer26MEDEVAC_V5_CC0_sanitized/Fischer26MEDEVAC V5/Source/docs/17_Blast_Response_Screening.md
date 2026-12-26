Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Blast Response Screening

| Field | Value |
|---|---|
| Document | FM-DOC-17 |
| Revision | V5 final (re-baseline): the rear-door element span follows the 0.895 m clear door width of the re-baselined model (was 0.90 m); the rear-door and rear-face results below are re-rendered from `blast_sdof.json`; every other element is unchanged because the SDOF elements use plate geometry, not gross mass or track geometry. The rear bay and its standoff hood (doc 07) are not screened. V5: new document |
| Date | 2026-11-05 |
| Source of numbers | `model/blast_sdof.py` writes `model/blast_sdof.json` (reads `structural.json` and `spec.json`); proofs D-58 to D-60 in `model/proofs.py` (doc 15) |
| Status | Screening analysis. Not a test, not a validated blast finite-element analysis. |

## 0 Result in one paragraph

Every number in this document is a model result from an equivalent single-degree-of-freedom (SDOF) screening model. Against the blast of a 155 mm HE shell (6.6 kg TNT equivalent, ASSUMED) at 10, 20 and 60 m, every capsule plate field and stiffener stays within the moderate-damage limits. Against FPV HE warheads bursting on the cage, no face of the capsule meets moderate damage against its reference threat. Against a 1.5 kg top attack on the roof cage the 8 mm roof plate fields stay within the no-breach threshold, but the roof stiffeners do not. Against 0.5 kg on the side cage or on the end cage, the side-wall fields, the front end-wall field, the rear door and the stiffeners exceed the no-breach threshold. The largest charges the faces survive are in section 9. This supersedes every earlier statement in this package that the capsule "stops 1-3 kg FPV HE warheads"; that claim is withdrawn. The published protection limit is the per-face statement in section 10. The model does not predict fracture of the Armox 600T, of the welds or of the fasteners, and it ignores fragments.

## 1 Scope and limits

This document screens the blast response of the capsule plate fields and stiffeners (doc 02) behind the standoff cage (doc 07). It answers one question: up to what charge, burst at or beyond the cage, does each capsule face stay within published response limits for steel plates and steel members?

What the model is (`blast_sdof.json` `scope`, `load_model`, `response_model`):

1. Load: Kinney-Graham (1985) free-air incident overpressure and positive-phase duration, multiplied by a model-uncertainty factor of 1.30 on the incident pressure (section 3), with ideal-gas Rankine-Hugoniot normal reflection (section 4), as a triangular pulse.
2. Response: Biggs (1964) / UFC 3-340-02 equivalent SDOF per element, elastic-perfectly-plastic resistance, load-mass transformation factors, central-difference integration (sections 5 and 6).
3. Limits: PDC-TR 06-08 / UFC 3-340-02 response categories, moderate damage and heavy damage / no breach, APPROXIMATE (section 7).

What the model is not and does not cover, stated plainly:

1. It is a screening model, not a test and not a validated blast finite-element analysis. No blast test of any part exists.
2. It does not predict fracture. Armox 600T is an ultra-high-hardness armour steel with low elongation; the ductility limits used are for structural steel, so a plate "within limits" here is not evidence that it does not crack. Weld and fastener failure are not modelled.
3. It ignores fragments. The AEP-55 artillery levels are fragment levels; case (a) here is only the blast that accompanies them. FPV warheads also throw fragments and, if shaped, a jet; neither is modelled.
4. It ignores clearing, confinement, multiple reflections, the cage and the net themselves (no attenuation is credited), oblique incidence (normal reflection is applied to every face), membrane action, strain-rate effects and support flexibility.
5. It applies a uniform peak pressure over the whole field, which is very conservative for a near-field burst over a long field.
6. It does not cover the mine or under-belly case (FM-SYS-023 and -024 remain as in doc 01).
7. The bending-only SDOF is far outside small-deflection validity when the deflection exceeds the plate thickness many times (column x_max in section 8); real plates then carry load in membrane tension, with less deflection than computed but edge and weld tension that the model does not capture.
8. The model-uncertainty factor is validated only between about 9 and 100 kPa incident pressure (scaled distance about 2.8 to 10.9 m/kg^(1/3)); the FPV cases are at MPa level and scaled distance 0.35 to 0.76, far outside that range (extrapolation).

## 2 Threat cases

The FPV cases burst on the cage of the face they attack: roof cage standoff 0.50 m, side cage standoff 0.60 m, end cage standoff 0.40 m (`standoffs_m`; doc 07). The reference threats are 1.5 kg TNT equivalent on the roof and 0.5 kg on the sides and ends (`threats_kg`). Cases (e) and (f) are added to show the trend. All charge masses are TNT equivalent; the 6.6 kg for a 155 mm HE shell is ASSUMED.

| Case | Description | W (kg TNT eq.) | R (m) | Z (m/kg^1/3) | ps KG (kPa) | ps x 1.30 (kPa) | pr (kPa) | pr/ps | td (ms) | Impulse pr td/2 (Pa s) | Faces |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a10 | (a) 155 mm HE shell, 6.6 kg TNT eq. (ASSUMED), 10 m from a vertical face | 6.6 | 10.0 | 5.3311 | 26.058 | 33.876 | 77.017 | 2.2735 | 4.83192 | 186.069 | side, end |
| a20 | (a) 155 mm HE shell, 6.6 kg TNT eq. (ASSUMED), 20 m from a vertical face | 6.6 | 20.0 | 10.6622 | 9.186 | 11.942 | 25.069 | 2.0993 | 6.63498 | 83.168 | side, end |
| a60 | (a) 155 mm HE shell, 6.6 kg TNT eq. (ASSUMED), 60 m from a vertical face | 6.6 | 60.0 | 31.9867 | 2.67 | 3.471 | 7.044 | 2.0292 | 7.72543 | 27.21 | side, end |
| b | (b) FPV warhead 1.5 kg TNT eq. on the roof net/cage, at the roof cage standoff 0.50 m | 1.5 | 0.5 | 0.4368 | 5076.003 | 6598.804 | 48947.805 | 7.4177 | 0.11547 | 2826.017 | roof |
| c | (c) 0.5 kg TNT eq. on the side cage, at the side cage standoff 0.60 m | 0.5 | 0.6 | 0.756 | 1814.37 | 2358.681 | 15597.652 | 6.6129 | 0.20043 | 1563.112 | side |
| c_end | (c) 0.5 kg TNT eq. on the end cage (front end wall, rear end wall, rear door), at the end cage standoff 0.40 m | 0.5 | 0.4 | 0.504 | 3947.102 | 5131.233 | 37311.024 | 7.2714 | 0.06618 | 1234.667 | end |
| e15_side | (e) 1.5 kg FPV HE (TNT eq.) at the side cage, 0.60 m | 1.5 | 0.6 | 0.5241 | 3675.938 | 4778.72 | 34524.115 | 7.2246 | 0.09613 | 1659.421 | side |
| f3_side | (f) 3 kg TNT eq. at the side cage, 0.60 m | 3.0 | 0.6 | 0.416 | 5514.369 | 7168.68 | 53476.936 | 7.4598 | 0.16314 | 4362.026 | side |
| f3_roof | (f) 3 kg TNT eq. on the roof cage, 0.50 m | 3.0 | 0.5 | 0.3467 | 7420.245 | 9646.318 | 73206.372 | 7.589 | 0.27133 | 9931.699 | roof |

ps KG is the Kinney-Graham incident overpressure; ps x 1.30 is the factored incident pressure used in every case; pr is the normally reflected pressure computed from the factored incident pressure; td is the free-air positive-phase duration (not factored).

Because the Kinney-Graham free-air duration shortens faster than the pressure rises as the scaled distance falls, the triangular-pulse impulse falls in the near field and the response is not monotonic in burst distance. A warhead can burst at or beyond the cage but not closer, so every FPV case is also evaluated over all burst distances from the face standoff out to 3.0 m in 0.05 m steps (`envelope_R_max_m`, `envelope_dR_m`), and the worst response is the basis of the protection limit.

## 3 Load model: Kinney-Graham and its validation

### 3.1 Closed form

Scaled distance Z = R / W^(1/3) (m/kg^(1/3), W in kg TNT). Kinney and Graham (1985, Explosive Shocks in Air, 2nd ed., Springer):

- ps/p0 = 808 [1 + (Z/4.5)^2] / sqrt([1 + (Z/0.048)^2][1 + (Z/0.32)^2][1 + (Z/1.35)^2]), p0 = 101.325 kPa
- td/W^(1/3) (ms) = 980 [1 + (Z/0.54)^10] / ([1 + (Z/0.02)^3][1 + (Z/0.74)^6] sqrt(1 + (Z/6.9)^2))

### 3.2 Implementation check

The incident-pressure formula is identical to the one published by Dlubal (support formula 000875, https://www.dlubal.com/en/support-and-learning/support/formulas/000875): over 60 points from Z 0.1 to 27.68 the largest relative difference is 4.4e-16 with the same p0 and 0.025 % with Dlubal's p0 of 101.3 kPa (`kinney_graham_validation.implementation_check.dlubal`). The implementation also reproduces all 16 Kinney-Graham predictions published by Wang et al. (below) with a single TNT-equivalence factor of 0.952 to 0.961 for their explosive (spread 0.99 %, from the paper's 3-digit rounding), which shows the paper used the same closed form.

For information, the formula against the values of Mills (1987) at four scaled distances (`kinney_graham_formula_points`; the tabulated Kinney-Graham values themselves were not available to this revision and were not entered from memory):

| Z (m/kg^1/3) | ps/p0 (formula) | ps (kPa, this model) | ps (kPa, Dlubal formula) | td/W^1/3 (ms/kg^1/3) | Mills (1987) ps (kPa) | formula / Mills |
|---|---|---|---|---|---|---|
| 1.0 | 9.956 | 1008.79 | 1008.541 | 0.52016 | 1766.0 | 0.5712 |
| 2.0 | 2.0521 | 207.927 | 207.876 | 1.16995 | 247.0 | 0.8418 |
| 5.0 | 0.2886 | 29.238 | 29.231 | 2.47221 | 31.216 | 0.9366 |
| 10.0 | 0.0985 | 9.985 | 9.983 | 3.46785 | 11.432 | 0.8735 |

### 3.3 Validation against measurement and the 1.30 factor

Reference: Wang et al., "Experimental and Empirical Study for Prediction of Blast Loads", Applied Sciences 2022, 12(5), 2691, https://www.mdpi.com/2076-3417/12/5/2691. Table 4 (measured peak incident overpressure, average of 5 shots) against Tables 5, 7, 9 and 11 (the paper's Kinney-Graham predictions). Semtex 10-SE, 0.1 to 0.4 kg, 2 to 5 m; charges suspended 1.25 m above the ground with the gauges at 1.25 m.

| Charge (kg Semtex 10-SE) | R (m) | Measured (kPa) | KG, paper (kPa) | Measured / KG | Z (m/kg^1/3, TNT eq.) |
|---|---|---|---|---|---|
| 0.1 | 2.0 | 44.1 | 37.6 | 1.1729 | 4.374 |
| 0.1 | 3.0 | 23.4 | 18.4 | 1.2717 | 6.557 |
| 0.1 | 4.0 | 14.3 | 12.0 | 1.1917 | 8.732 |
| 0.1 | 5.0 | 10.5 | 8.9 | 1.1798 | 10.929 |
| 0.2 | 2.0 | 66.6 | 60.0 | 1.1100 | 3.473 |
| 0.2 | 3.0 | 31.1 | 27.1 | 1.1476 | 5.215 |
| 0.2 | 4.0 | 20.1 | 16.8 | 1.1964 | 6.947 |
| 0.2 | 5.0 | 13.6 | 12.1 | 1.1240 | 8.680 |
| 0.3 | 2.0 | 81.3 | 80.3 | 1.0125 | 3.034 |
| 0.3 | 3.0 | 41.6 | 34.8 | 1.1954 | 4.554 |
| 0.3 | 4.0 | 25.9 | 20.9 | 1.2392 | 6.063 |
| 0.3 | 5.0 | 17.9 | 14.7 | 1.2177 | 7.584 |
| 0.4 | 2.0 | 93.4 | 99.4 | 0.9396 | 2.757 |
| 0.4 | 3.0 | 46.2 | 42.0 | 1.1000 | 4.134 |
| 0.4 | 4.0 | 28.0 | 24.6 | 1.1382 | 5.509 |
| 0.4 | 5.0 | 20.4 | 17.0 | 1.2000 | 6.894 |

Measured / KG over the 16 pairs: minimum 0.9396, maximum 1.2717, mean 1.1523. Kinney-Graham is mostly below the measurement in this range (unconservative by up to 27 %). Rule (`factor_rule`): the factor is the largest ratio rounded up to 0.05, i.e. 1.30, applied to the incident pressure in every SDOF case (proof D-58).

Caveats of the validation (`kinney_graham_validation.caveats`): the explosive is Semtex 10-SE, not TNT, and the paper gives no TNT equivalence, so the ratios bound the Kinney-Graham error for that explosive only; the elevated charge can add ground-reflection enhancement to the measurement (part of the ratio above 1); only the peak incident overpressure is validated, not duration or impulse; and the measured range (10.5 to 93.4 kPa, Z 2.76 to 10.93) is far from the FPV cases (Z 0.35 to 0.76, MPa level), where the factor is an extrapolation.

## 4 Reflection

Each face is loaded by the normally reflected pressure of an ideal gas (gamma 1.4), Rankine-Hugoniot:

pr = 2 ps (7 p0 + 4 ps) / (7 p0 + ps), computed from the factored incident pressure.

The factor pr/ps tends to 8 at high overpressure. Real-gas reflection factors are higher than 8 at the overpressures of the FPV cases (pr/ps 6.6 to 7.6 here), so this reflection is NON-conservative in the near field; the 1.30 factor on the incident pressure partly offsets it, but no validation of the reflected pressure exists. Normal incidence on every face is conservative for oblique bursts. The pulse is triangular, p(t) = pr (1 - t/td) on [0, td]; its impulse pr td/2 exceeds that of the real exponentially decaying pulse of the same duration (conservative on impulse).

## 5 SDOF method and transformation factors

Each element is an equivalent SDOF system K_LM M x'' + R(x) = F(t), F(t) = p(t) x loaded area (Biggs 1964, Introduction to Structural Dynamics, McGraw-Hill; UFC 3-340-02 transformation-factor method).

- Resistance: elastic-perfectly-plastic, stiffness K up to the ultimate resistance R_u, then a plastic plateau, elastic unloading.
- Plate field, clamped on four edges, isotropic: m_p = fy t^2 / 4 with fy 1500 MPa (Armox 600T, `assumptions.fy_plate_mpa`); yield-line ultimate pressure q_u = 48 m_p / (b^2 (sqrt(3 + (b/a)^2) - b/a)^2) (a long side, b short side); elastic stiffness from Roark Table 11.4 case 8a, q / w_centre = E t^3 / (alpha b^4).
- Stiffener, fixed-fixed beam under uniform load over its tributary width: K = 384 E I / L^3, R_u = 16 M_p / L, M_p of the T (web, outer flange and 40 t of plate flange) at the S355 yield (355 MPa) for every part (the Armox plate flange is not credited above 355 MPa).
- Mass: plate steel plus the 10 mm UHMWPE liner (10 kg/m^2, moves with the plate); for a stiffener, its own mass plus its tributary plate and liner.
- Transformation factors from the deflected shapes: K_L = (1/A) int(phi), K_M = (1/A) int(phi^2), K_LM = K_M / K_L. Elastic shape: the clamped static shape 16 s^2 (1 - s)^2 (product of both directions for a plate); plastic shape: the yield-line mechanism ("hipped roof") for a plate, a triangle for a beam. For the fixed-fixed beam this gives K_L / K_M / K_LM 0.533 / 0.406 / 0.762 elastic and 0.500 / 0.333 / 0.667 plastic, against Biggs Table 5.1 values of 0.53 / 0.41 / 0.77 and 0.50 / 0.33 / 0.66. K_LM elastic is used until first yield, plastic after.
- Response quantities: ductility mu = x_max / x_el; support rotation theta = atan(x_max / half span), half span = b/2 for a plate, L/2 for a stiffener.

Plate fields (`blast_sdof.json` `elements`; T is the elastic period with K_LM elastic):

| Element | Face | a x b (m) | t (mm) | Mass incl. liner (kg) | q_u (kPa) | K (MN/m) | R_u (kN) | x_el (mm) | K_LM el. / pl. | T (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| Side wall R, 6 mm, 2.50 x 0.50 m field | side | 2.5 x 0.5 | 6.0 | 71.38 | 1087.9 | 32.26 | 1359.9 | 42.15 | 0.580 / 0.628 | 7.1205 |
| Side wall L, 6 mm, 2.50 x 0.65 m hatch-band field | side | 2.5 x 0.65 | 6.0 | 92.79 | 689.5 | 14.73 | 1120.4 | 76.07 | 0.580 / 0.617 | 12.0156 |
| Front end wall, 6 mm, 0.90 x 0.50 m field | end | 0.9 x 0.5 | 6.0 | 25.70 | 1623.8 | 12.23 | 730.7 | 59.74 | 0.580 / 0.565 | 6.9384 |
| Rear end wall header, 6 mm, 0.90 x 0.27 m | end | 0.9 x 0.27 | 6.0 | 13.88 | 4182.4 | 74.13 | 1016.3 | 13.71 | 0.580 / 0.610 | 2.0712 |
| Rear end wall sill, 6 mm, 0.90 x 0.08 m | end | 0.9 x 0.08 | 6.0 | 4.11 | 37396.4 | 2819.90 | 2692.5 | 0.95 | 0.580 / 0.650 | 0.1828 |
| Roof, 8 mm, 0.90 x 0.3125 m field | roof | 0.9 x 0.3125 | 8.0 | 20.48 | 5856.1 | 113.60 | 1647.0 | 14.50 | 0.580 / 0.601 | 2.0324 |
| Rear door, 6 mm, 0.895 x 0.65 m | end | 0.895 x 0.65 | 6.0 | 33.22 | 1155.9 | 6.67 | 672.5 | 100.81 | 0.580 / 0.538 | 10.6829 |

Stiffeners:

| Element | Face | Span (m) | Tributary (m) | I (mm4) | M_p (N m) | Mass incl. tributary plate (kg) | K (MN/m) | R_u (kN) | x_el (mm) | K_LM el. / pl. | T (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Side-wall stiffener T 130x6 + 70x8 | side | 2.5 | 0.5 | 9166455 | 46168 | 97.67 | 47.31 | 295.5 | 6.25 | 0.762 / 0.667 | 7.8804 |
| Roof stiffener T 60x4 + 40x4 | roof | 0.9 | 0.3125 | 941875 | 8419 | 23.30 | 104.19 | 149.7 | 1.44 | 0.762 / 0.667 | 2.5936 |
| Front end-wall stiffener T 60x4 + 30x4 | end | 0.9 | 0.5 | 707552 | 6299 | 28.24 | 78.27 | 112.0 | 1.43 | 0.762 / 0.667 | 3.2943 |

The roof field is the V5 field between seven transverse stiffeners at 0.3125 m pitch (doc 02 section 4.2). The left side-wall field is the 0.65 m band between the hatch-sill and hatch-head angles, the weakest side-wall field. The rear door is taken as a 6 mm plate on latched edges (effective, doc 02).

## 6 Integrator validation

Central differences, x(0) = v(0) = 0, time step min(T, td)/100 (at most T/50 is required), run to td + 2 T and past the first velocity reversal after td. Checked against closed forms on a test system M 100 kg, K 4.0 MN/m, T 31.4 ms (`integrator_validation`; proof D-59):

| Check | Load | Computed | Closed form | Ratio |
|---|---|---|---|---|
| Step load, undamped elastic (triangular pulse with td = 1000 T) | F 10 kN, x_static 2.5 mm | DLF 1.9995 | DLF 2 | 0.9998 |
| Short impulse, td/T 0.001 | I 50 N s | x_max 2.499997 mm | I / (m omega) = 2.5 mm | 1.000 |
| Elastic-plastic, short impulse | I 50 N s, R_u 2.5 kN, x_el 0.625 mm | x_max 5.312489 mm | energy balance I^2/(2m) = R_u (x_m - x_el/2): 5.3125 mm | 1.000 |

All three agree within 0.5 %.

## 7 Response limits

Two limit sets, both in the PDC-TR 06-08 / UFC 3-340-02 response-category scheme (`damage_thresholds.limit_sets`):

| Limit set | Steel plates | Stiffeners (compact steel members) | Source and status |
|---|---|---|---|
| Moderate damage | mu <= 10 and theta <= 6 deg | mu <= 3 and theta <= 3 deg | UFC 3-340-02 (2008) "Structures to Resist the Effects of Accidental Explosions" and PDC-TR 06-08 Rev 1 (2008) "Single Degree of Freedom Structural Response Limits for Antiterrorism Design" (US Army Corps of Engineers Protective Design Center); plate values owner-set, stiffener values PDC-TR 06-08 hot-rolled beams; APPROXIMATE |
| Heavy damage / no breach | theta <= 12 deg (no ductility limit set; mu at the threshold is published) | mu <= 12 and theta <= 10 deg | Same documents, heavy-damage category; plate value owner-set; stiffener value a coordinator decision (replaces the owner's mu 20, conservative), APPROXIMATE, to be verified against the document |

The tabulated values were not re-verified against the current editions for this revision (`damage_thresholds.sources`). Both sets were derived for ductile structural steel. "No breach" here means the response stays within the heavy-damage category of those tables; it does not mean that the model shows the Armox 600T does not crack (section 1, item 2).

## 8 Results per panel and case

Results at the burst distance named in the case (the face standoff for the FPV cases), with the worst result over burst distances from the standoff to 3 m in the last column. The artillery cases (a) are applied to the vertical faces; applied to the roof elements as well, they give mu at most 0.25 and theta at most 0.13 deg (within both limit sets). Only the faces each case can reach are listed. "BEYOND" means the limit is exceeded.

**Side wall R, 6 mm, 2.50 x 0.50 m field** (face: side; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 0.67859 | 4.092 | 0.0971 | 0.94 | within | within | - |
| a20 | 0.93181 | 1.478 | 0.0351 | 0.34 | within | within | - |
| a60 | 1.08496 | 0.432 | 0.0102 | 0.10 | within | within | - |
| c | 0.02815 | 55.948 | 1.3273 | 12.61 | BEYOND | BEYOND | 0.7, 1.478, 13.99 (moderate beyond; no-breach beyond) |
| e15_side | 0.0135 | 60.654 | 1.439 | 13.64 | BEYOND | BEYOND | 1.0, 2.5708, 23.43 (moderate beyond; no-breach beyond) |
| f3_side | 0.02291 | 304.609 | 7.2266 | 50.62 | BEYOND | BEYOND | 0.6, 7.2266, 50.62 (moderate beyond; no-breach beyond) |

**Side wall L, 6 mm, 2.50 x 0.65 m hatch-band field** (face: side; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 0.40214 | 8.964 | 0.1178 | 1.58 | within | within | - |
| a20 | 0.5522 | 3.475 | 0.0457 | 0.61 | within | within | - |
| a60 | 0.64295 | 1.043 | 0.0137 | 0.18 | within | within | - |
| c | 0.01668 | 92.43 | 1.215 | 15.88 | BEYOND | BEYOND | 0.7, 1.3461, 17.49 (moderate beyond; no-breach beyond) |
| e15_side | 0.008 | 99.674 | 1.3103 | 17.05 | BEYOND | BEYOND | 1.0, 2.2923, 28.22 (moderate beyond; no-breach beyond) |
| f3_side | 0.01358 | 478.022 | 6.2838 | 55.79 | BEYOND | BEYOND | 0.6, 6.2838, 55.79 (moderate beyond; no-breach beyond) |

**Front end wall, 6 mm, 0.90 x 0.50 m field** (face: end; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 0.69641 | 3.923 | 0.0657 | 0.90 | within | within | - |
| a20 | 0.95627 | 1.413 | 0.0237 | 0.32 | within | within | - |
| a60 | 1.11344 | 0.412 | 0.0069 | 0.09 | within | within | - |
| c_end | 0.00954 | 41.129 | 0.6885 | 9.34 | BEYOND | within | 0.7, 0.9434, 12.70 (moderate beyond; no-breach beyond) |

**Rear end wall header, 6 mm, 0.90 x 0.27 m** (face: end; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 2.33295 | 0.453 | 0.0331 | 0.19 | within | within | - |
| a20 | 3.20351 | 0.152 | 0.0111 | 0.06 | within | within | - |
| a60 | 3.73 | 0.043 | 0.0031 | 0.02 | within | within | - |
| c_end | 0.03195 | 12.265 | 0.8945 | 5.19 | within | within | 0.7, 1.2295, 7.12 (moderate beyond; no-breach within) |

**Rear end wall sill, 6 mm, 0.90 x 0.08 m** (face: end; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 26.43456 | 0.004 | 0.0041 | 0.01 | within | within | - |
| a20 | 36.29876 | 0.001 | 0.0013 | 0.00 | within | within | - |
| a60 | 42.26444 | 0.0 | 0.0004 | 0.00 | within | within | - |
| c_end | 0.36207 | 0.937 | 0.9809 | 1.34 | within | within | 0.4, 0.9809, 1.34 (moderate within; no-breach within) |

**Roof, 8 mm, 0.90 x 0.3125 m field** (face: roof; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| b | 0.05681 | 23.584 | 1.6266 | 8.58 | BEYOND | within | 0.5, 1.6266, 8.58 (moderate beyond; no-breach within) |
| f3_roof | 0.1335 | 203.563 | 14.0397 | 52.49 | BEYOND | BEYOND | 0.5, 14.0397, 52.49 (moderate beyond; no-breach beyond) |

**Rear door, 6 mm, 0.895 x 0.65 m** (face: end; limits moderate mu <= 10.0 and theta <= 6.0 deg; no-breach theta <= 12.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 0.45230 | 7.608 | 0.0755 | 1.34 | within | within | - |
| a20 | 0.62108 | 2.894 | 0.0287 | 0.51 | within | within | - |
| a60 | 0.72316 | 0.862 | 0.0086 | 0.15 | within | within | - |
| c_end | 0.00620 | 63.329 | 0.6282 | 11.03 | BEYOND | within | 0.7, 0.8619, 14.97 (moderate beyond; no-breach beyond) |

**Side-wall stiffener T 130x6 + 70x8** (face: side; limits moderate mu <= 3.0 and theta <= 3.0 deg; no-breach mu <= 12.0 and theta <= 10.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 0.61315 | 2.679 | 0.4289 | 0.12 | within | within | - |
| a20 | 0.84196 | 0.978 | 0.1566 | 0.04 | within | within | - |
| a60 | 0.98033 | 0.287 | 0.046 | 0.01 | within | within | - |
| c | 0.02543 | 79.364 | 12.7069 | 3.63 | BEYOND | BEYOND | 0.7, 14.8222, 4.24 (moderate beyond; no-breach beyond) |
| e15_side | 0.0122 | 89.094 | 14.2647 | 4.08 | BEYOND | BEYOND | 1.0, 31.0849, 8.83 (moderate beyond; no-breach beyond) |
| f3_side | 0.0207 | 598.039 | 95.7512 | 25.57 | BEYOND | BEYOND | 0.6, 95.7512, 25.57 (moderate beyond; no-breach beyond) |

**Roof stiffener T 60x4 + 40x4** (face: roof; limits moderate mu <= 3.0 and theta <= 3.0 deg; no-breach mu <= 12.0 and theta <= 10.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| b | 0.04452 | 109.532 | 76.2479 | 13.68 | BEYOND | BEYOND | 0.5, 76.2479, 13.68 (moderate beyond; no-breach beyond) |
| f3_roof | 0.10462 | 1530.205 | 1065.2147 | 73.61 | BEYOND | BEYOND | 0.5, 1065.2147, 73.61 (moderate beyond; no-breach beyond) |

**Front end-wall stiffener T 60x4 + 30x4** (face: end; limits moderate mu <= 3.0 and theta <= 3.0 deg; no-breach mu <= 12.0 and theta <= 10.0 deg)

| Case | td/T | x_max (mm) | mu | theta (deg) | Moderate | No-breach | Worst over R standoff..3 m: R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| a10 | 1.46676 | 0.745 | 0.5206 | 0.09 | within | within | - |
| a20 | 2.01409 | 0.254 | 0.1777 | 0.03 | within | within | - |
| a60 | 2.34511 | 0.073 | 0.0508 | 0.01 | within | within | - |
| c_end | 0.02009 | 56.806 | 39.7006 | 7.19 | BEYOND | BEYOND | 0.7, 81.4137, 14.51 (moderate beyond; no-breach beyond) |

## 9 Survivable charges at both thresholds

### 9.1 Per element

Largest charge (kg TNT equivalent) with the element within the limit set at every burst distance from its face standoff out to 3.0 m (envelope), and at the standoff alone (point). Bisection in log W between 1e-4 and 20 kg (`damage_thresholds.tables`; proof D-60). The point value can be larger than the envelope because of the non-monotonic near-field response (section 2); the envelope is the published value.

| Element | Face | Standoff (m) | Moderate: envelope (kg) | Moderate: at standoff only (kg) | No-breach: envelope (kg) | No-breach: at standoff only (kg) | No-breach governing R (m), mu, theta (deg) |
|---|---|---|---|---|---|---|---|
| Side wall R, 6 mm, 2.50 x 0.50 m field | sides | 0.6 | 0.12 | 0.12 | 0.3509 | 1.2779 | 0.6, 1.2607, 12.00 |
| Side wall L, 6 mm, 2.50 x 0.65 m hatch-band field | sides | 0.6 | 0.09 | 0.09 | 0.2137 | 0.2137 | 0.6, 0.908, 12.00 |
| Front end wall, 6 mm, 0.90 x 0.50 m field | ends | 0.4 | 0.0622 | 0.0622 | 0.4185 | 0.6139 | 0.65, 0.8895, 12.00 |
| Rear end wall header, 6 mm, 0.90 x 0.27 m | ends | 0.4 | 0.3135 | 0.565 | 0.8007 | 0.8007 | 0.4, 2.0927, 12.00 |
| Rear end wall sill, 6 mm, 0.90 x 0.08 m | ends | 0.4 | 1.0855 | 1.0855 | 1.3607 | 1.3607 | 0.4, 8.9041, 12.00 |
| Roof, 8 mm, 0.90 x 0.3125 m field | roof | 0.5 | 1.1136 | 1.2542 | 1.7149 | 1.7149 | 0.5, 2.2907, 12.00 |
| Rear door, 6 mm, 0.895 x 0.65 m | rear_door | 0.4 | 0.0488 | 0.0488 | 0.2508 | 0.5399 | 0.55, 0.6852, 12.00 |
| Side-wall stiffener T 130x6 + 70x8 | sides | 0.6 | 0.1079 | 0.1079 | 0.3649 | 1.3052 | 0.65, 11.9996, 3.43 |
| Roof stiffener T 60x4 + 40x4 | roof | 0.5 | 0.0556 | 0.0556 | 0.1505 | 0.1505 | 0.5, 12.0033, 2.19 |
| Front end-wall stiffener T 60x4 + 30x4 | ends | 0.4 | 0.0207 | 0.0207 | 0.0489 | 0.0489 | 0.4, 12.0144, 2.19 |

### 9.2 Per face

The face limit is the smaller of the plate and stiffener values (`protection_statement`). The rear door is listed separately from the end walls.

| Face | Standoff (m) | Reference threat | Moderate: plates / stiffeners / face (kg) | No-breach: plates / stiffeners / face (kg) | Governed by | Reference threat result |
|---|---|---|---|---|---|---|
| roof | 0.5 | 1.5 kg at 0.5 m (b) | 1.1136 / 0.0556 / **0.0556** | 1.7149 / 0.1505 / **0.1505** | stiffener | beyond no-breach; worst limit ratio 25.416 (moderate) / 6.354 (no-breach) |
| sides | 0.6 | 0.5 kg at 0.6 m (c) | 0.09 / 0.1079 / **0.09** | 0.2137 / 0.3649 / **0.2137** | plate | beyond no-breach; worst limit ratio 4.9407 (moderate) / 1.4574 (no-breach) |
| ends | 0.4 | 0.5 kg at 0.4 m (c_end) | 0.0622 / 0.0207 / **0.0207** | 0.4185 / 0.0489 / **0.0489** | stiffener | beyond no-breach; worst limit ratio 27.1379 (moderate) / 6.7845 (no-breach) |
| rear_door | 0.4 | 0.5 kg at 0.4 m (c_end) | 0.0488 / - / **0.0488** | 0.2508 / - / **0.2508** | plate | beyond no-breach; worst limit ratio 2.4946 (moderate) / 1.2473 (no-breach) |

The roof is governed by its stiffeners at both thresholds: the roof plate fields survive 1.11 kg (moderate) and 1.71 kg (no breach), the 60 x 4 + 40 x 4 roof stiffeners 0.056 kg and 0.15 kg. The ends are governed by the front end-wall stiffener (0.021 kg moderate, 0.049 kg no breach). The sides are governed by the left side-wall hatch-band field (0.090 kg moderate, 0.21 kg no breach).

### 9.3 Reference and added cases, worst over burst distance

| Case | Element | Worst R (m) | mu | theta (deg) | Ratio to moderate limit | Moderate | Ratio to no-breach limit | No-breach |
|---|---|---|---|---|---|---|---|---|
| b (1.5 kg at 0.5 m) | Roof, 8 mm, 0.90 x 0.3125 m field | 0.5 | 1.6266 | 8.58 | 1.4305 | BEYOND | 0.7153 | within |
| b (1.5 kg at 0.5 m) | Roof stiffener T 60x4 + 40x4 | 0.5 | 76.2479 | 13.68 | 25.416 | BEYOND | 6.354 | BEYOND |
| c (0.5 kg at 0.6 m) | Side wall R, 6 mm, 2.50 x 0.50 m field | 0.7 | 1.478 | 13.99 | 2.3322 | BEYOND | 1.1661 | BEYOND |
| c (0.5 kg at 0.6 m) | Side wall L, 6 mm, 2.50 x 0.65 m hatch-band field | 0.7 | 1.3461 | 17.49 | 2.9148 | BEYOND | 1.4574 | BEYOND |
| c (0.5 kg at 0.6 m) | Side-wall stiffener T 130x6 + 70x8 | 0.7 | 14.8222 | 4.24 | 4.9407 | BEYOND | 1.2352 | BEYOND |
| c_end (0.5 kg at 0.4 m) | Front end wall, 6 mm, 0.90 x 0.50 m field | 0.7 | 0.9434 | 12.70 | 2.1173 | BEYOND | 1.0586 | BEYOND |
| c_end (0.5 kg at 0.4 m) | Rear end wall header, 6 mm, 0.90 x 0.27 m | 0.7 | 1.2295 | 7.12 | 1.1863 | BEYOND | 0.5931 | within |
| c_end (0.5 kg at 0.4 m) | Rear end wall sill, 6 mm, 0.90 x 0.08 m | 0.4 | 0.9809 | 1.34 | 0.2236 | within | 0.1118 | within |
| c_end (0.5 kg at 0.4 m) | Rear door, 6 mm, 0.895 x 0.65 m | 0.7 | 0.8619 | 14.97 | 2.4946 | BEYOND | 1.2473 | BEYOND |
| c_end (0.5 kg at 0.4 m) | Front end-wall stiffener T 60x4 + 30x4 | 0.7 | 81.4137 | 14.51 | 27.1379 | BEYOND | 6.7845 | BEYOND |
| e15_side (1.5 kg at 0.6 m) | Side wall R, 6 mm, 2.50 x 0.50 m field | 1.0 | 2.5708 | 23.43 | 3.9057 | BEYOND | 1.9529 | BEYOND |
| e15_side (1.5 kg at 0.6 m) | Side wall L, 6 mm, 2.50 x 0.65 m hatch-band field | 1.0 | 2.2923 | 28.22 | 4.7026 | BEYOND | 2.3513 | BEYOND |
| e15_side (1.5 kg at 0.6 m) | Side-wall stiffener T 130x6 + 70x8 | 1.0 | 31.0849 | 8.83 | 10.3616 | BEYOND | 2.5904 | BEYOND |
| f3_side (3.0 kg at 0.6 m) | Side wall R, 6 mm, 2.50 x 0.50 m field | 0.6 | 7.2266 | 50.62 | 8.4372 | BEYOND | 4.2186 | BEYOND |
| f3_side (3.0 kg at 0.6 m) | Side wall L, 6 mm, 2.50 x 0.65 m hatch-band field | 0.6 | 6.2838 | 55.79 | 9.2981 | BEYOND | 4.6491 | BEYOND |
| f3_side (3.0 kg at 0.6 m) | Side-wall stiffener T 130x6 + 70x8 | 0.6 | 95.7512 | 25.57 | 31.9171 | BEYOND | 7.9793 | BEYOND |
| f3_roof (3.0 kg at 0.5 m) | Roof, 8 mm, 0.90 x 0.3125 m field | 0.5 | 14.0397 | 52.49 | 8.7485 | BEYOND | 4.3743 | BEYOND |
| f3_roof (3.0 kg at 0.5 m) | Roof stiffener T 60x4 + 40x4 | 0.5 | 1065.2147 | 73.61 | 355.0716 | BEYOND | 88.7679 | BEYOND |

## 10 Protection statements (published protection limit)

These statements are taken verbatim from `blast_sdof.json` `protection_statement`. They are the protection limit of the capsule against blast for V5. Any protection claim elsewhere in the package refers to them and shall not exceed them.

- **roof.** Roof (8 mm Armox 600T, 7 transverse stiffeners, roof cage standoff 0.50 m), SDOF screening with the incident pressure x 1.30 and the worst burst distance from the cage out to 3 m. Largest charge survived without exceeding moderate damage (plates mu <= 10 and theta <= 6 deg; stiffeners mu <= 3 and theta <= 3 deg): 0.056 kg TNT eq. (plate fields 1.11 kg, stiffeners 0.056 kg). Largest charge survived without exceeding the heavy-damage / no-breach threshold (plates theta <= 12 deg; stiffeners mu <= 12 and theta <= 10 deg): 0.15 kg TNT eq. (plate fields 1.71 kg, stiffeners 0.15 kg). Reference threat 1.5 kg FPV HE top attack on the roof cage (1.5 kg at 0.50 m): plate fields beyond moderate damage but within the no-breach threshold; stiffeners beyond the no-breach threshold. 3 kg TNT eq. on the roof cage, 0.50 m: beyond the no-breach threshold. This is an SDOF screening model, not a test: it does not predict fracture of the Armox 600T (a low-elongation armour steel), of the welds or of the fasteners, ignores fragments, and the damage thresholds are approximate (PDC-TR 06-08 / UFC 3-340-02 response categories).
- **sides.** Side walls (6 mm Armox 600T, T and hatch-frame stiffeners, side cage standoff 0.60 m), SDOF screening with the incident pressure x 1.30 and the worst burst distance from the cage out to 3 m. Largest charge survived without exceeding moderate damage (plates mu <= 10 and theta <= 6 deg; stiffeners mu <= 3 and theta <= 3 deg): 0.090 kg TNT eq. (plate fields 0.090 kg, stiffeners 0.11 kg). Largest charge survived without exceeding the heavy-damage / no-breach threshold (plates theta <= 12 deg; stiffeners mu <= 12 and theta <= 10 deg): 0.21 kg TNT eq. (plate fields 0.21 kg, stiffeners 0.36 kg). Reference threat 0.5 kg at the side cage (0.5 kg at 0.60 m): beyond the no-breach threshold. 1.5 kg FPV HE (TNT eq.) at the side cage, 0.60 m: beyond the no-breach threshold. 3 kg TNT eq. at the side cage, 0.60 m: beyond the no-breach threshold. This is an SDOF screening model, not a test: it does not predict fracture of the Armox 600T (a low-elongation armour steel), of the welds or of the fasteners, ignores fragments, and the damage thresholds are approximate (PDC-TR 06-08 / UFC 3-340-02 response categories).
- **ends.** End walls (front and rear, 6 mm Armox 600T, front end-wall stiffener, end cage standoff 0.40 m), SDOF screening with the incident pressure x 1.30 and the worst burst distance from the cage out to 3 m. Largest charge survived without exceeding moderate damage (plates mu <= 10 and theta <= 6 deg; stiffeners mu <= 3 and theta <= 3 deg): 0.021 kg TNT eq. (plate fields 0.062 kg, stiffeners 0.021 kg). Largest charge survived without exceeding the heavy-damage / no-breach threshold (plates theta <= 12 deg; stiffeners mu <= 12 and theta <= 10 deg): 0.049 kg TNT eq. (plate fields 0.42 kg, stiffeners 0.049 kg). Reference threat 0.5 kg at the end cage (0.5 kg at 0.40 m): beyond the no-breach threshold. This is an SDOF screening model, not a test: it does not predict fracture of the Armox 600T (a low-elongation armour steel), of the welds or of the fasteners, ignores fragments, and the damage thresholds are approximate (PDC-TR 06-08 / UFC 3-340-02 response categories).
- **rear_door.** Rear door (6 mm effective, latched edges, end cage standoff 0.40 m), SDOF screening with the incident pressure x 1.30 and the worst burst distance from the cage out to 3 m. Largest charge survived without exceeding moderate damage (plates mu <= 10 and theta <= 6 deg; stiffeners mu <= 3 and theta <= 3 deg): 0.049 kg TNT eq. (plate fields 0.049 kg). Largest charge survived without exceeding the heavy-damage / no-breach threshold (plates theta <= 12 deg; stiffeners mu <= 12 and theta <= 10 deg): 0.25 kg TNT eq. (plate fields 0.25 kg). Reference threat 0.5 kg at the end cage (0.5 kg at 0.40 m): beyond the no-breach threshold. This is an SDOF screening model, not a test: it does not predict fracture of the Armox 600T (a low-elongation armour steel), of the welds or of the fasteners, ignores fragments, and the damage thresholds are approximate (PDC-TR 06-08 / UFC 3-340-02 response categories).

Artillery companion (all faces): against the blast of a 155 mm HE shell, 6.6 kg TNT equivalent (ASSUMED), at 10 m, 20 m and 60 m from a vertical face, every plate field and stiffener stays within the moderate-damage limits (closest to its limit: the left side-wall hatch-band field at 10 m, theta 1.58 deg against 6 deg, mu 0.118). This is the blast only; the fragment levels of AEP-55 remain DESIGN INTENT to be qualified by T-BAL-03 and T-CAP-01 (doc 10).

## 11 What this means for the casualties

1. Artillery. At the AEP-55 artillery distances (25 to 100 m) and down to 10 m from a 155 mm HE burst, the blast alone is predicted to leave the capsule walls in the elastic range (mu well below 1). For the casualties the governing artillery hazard is fragments, which this model does not address; the fragment protection remains DESIGN INTENT.
2. FPV HE warhead on the cage. For the reference threats (1.5 kg top attack, 0.5 kg side or end), the model predicts that the capsule does not stay within moderate damage on any face, and that the side walls, the front end wall, the rear door and all stiffeners exceed the heavy-damage / no-breach threshold. Above that threshold the screening cannot exclude a breach of the cell. The package therefore makes no claim that the capsule protects the casualties against these warheads. The vehicle's defence against FPV drones is avoidance: the threat warning, ABORT_TO_COVER behaviour and obscurant (doc 13), and the cage and net, which hold the burst at the standoff but are credited with no attenuation here.
3. Inward deflection, as an indication only. The bending-only SDOF overestimates deflection far beyond small-deflection validity (section 1 item 7), but the numbers show the scale: under 0.5 kg at the side cage the left side-wall hatch-band field deflects 92 mm at the standoff and the side-wall stiffener 79 mm (section 8); the lower and upper litters stand within a 900 mm wide cell with 340 mm of total width margin around the 560 mm litter (`spec.json` `litters.width_margin_mm`). Under 1.5 kg on the roof cage the roof stiffener deflects 110 mm and the roof field 24 mm, against 400 mm clear height above the upper litter (`litters.clear_above_upper_mm`). Contact of a deforming wall or roof with a casualty is therefore possible on the side faces and on the roof under the reference threats; the model cannot say whether it occurs.
4. Not modelled at all: overpressure transmitted into the cell through a breach, a door seal or the vent (blast lung, ear injury), spall behind the plate beyond what the UHMWPE liner is intended to catch (DESIGN INTENT, T-BAL-02), and the acceleration of the cell and the litters (doc 08 covers the quasi-static 20 g / 10 g case only).
5. Weakest faces. The rear door (0.049 kg moderate, 0.25 kg no breach) and the front end-wall stiffener (0.021 kg moderate, 0.049 kg no breach) are the weakest elements; the end cage has the smallest standoff (0.40 m, no owner option to increase it). When the vehicle reverses under route replay (FM-SYS-030, -032) the rear door and rear end wall lead; this is an operational consideration for doc 14, not a design change. The rear battery bay behind the rear end wall is covered by the bay standoff hood (doc 07) but neither is in this screening.
6. User documentation shall state the protection limit of section 10 and shall not describe the vehicle as protecting against FPV HE warheads (FM-SYS-027, FM-SYS-028).

## 12 Design changes that would raise the limits

The V5 decision record (`protection_limit.decision`) searched the owner's options within the V5 bounds: (i) side cage standoff up to 0.60 m (OAW <= 2.25 m); (ii) roof cage standoff up to 0.50 m (OAH <= 2.262 m); (iii) heavier roof or side plate, or closer stiffener spacing, within the mass headroom that keeps the ground-pressure margin at 8 % or more. Result: no option or combination within those bounds makes the reference cases (b) and (c) pass. The best combination is implemented: side standoff 0.60 m, roof standoff 0.50 m, seven roof stiffeners at 0.3125 m pitch, plates unchanged (roof 8 mm, walls 6 mm). The decision record was made at the V5 intermediate mass state. In the re-baselined model the mass headroom to the 8 % ground-pressure target is 12.4 kg (`performance.ground_pressure_mass_headroom_to_target_kg`) and the battery-margin headroom 76.1 kg of gross growth; the plate and stiffener options were not re-run against these figures (OPEN). The overall width is now set by the tracks (2.210 m), so a wider side cage would also have to stay within the 2.25 m bound.

Mass costs below are from the V5 model change record (V4 to V5) where it gives a figure; "not computed" means no figure exists in the model or the change record.

| Change | Effect on the limit | Mass cost | Status |
|---|---|---|---|
| Side cage standoff 0.40 to 0.60 m and roof cage standoff 0.40 to 0.50 m | Side and roof faces move from case (c) at 0.40 m and (b) at 1.0 m (V5 first pass) to the current limits; side plate fields still 0.09 kg moderate | Cage and net 268 to 314 kg (+46 kg; roof panel 76 to 93 kg, net 17 to 20 kg) | Implemented (V5); cage width 2.162 m, OAH 2.262 m (overall width now 2.210 m over the tracks) |
| Roof stiffeners 3 x (105 x 4 + 30 x 5) at 0.625 m to 7 x (60 x 4 + 40 x 4) at 0.3125 m | Roof plate field 8.98 deg (V5 first pass, 1.5 kg at 1.0 m) to 1.11 kg moderate / 1.71 kg no breach | Roof stiffeners 12.08 to 19.78 kg (+7.7 kg); stiffener line 108.8 to 116.5 kg | Implemented (V5) |
| Side cage standoff from 0.60 m up to the 2.25 m OAW bound (about 0.64 m) | not computed | not computed | Not implemented; container door width clearance 0.130 m in the re-baselined model |
| End cage standoff above 0.40 m (no owner option) | not computed | not computed | Not implemented; adds overall length (container length clearance 1.246 m) |
| Roof cage standoff above 0.50 m | not computed | not computed | Not possible within OAH <= 2.262 m (20 ft door 2.280 m, clearance 0.018 m) |
| Side plate 6 to 7 mm Armox 600T | Raises the side plate fields; amount not computed | not computed; does not fit the mass headroom with the other changes (decision record) | Not implemented |
| Extra side-wall stiffener splitting the 0.65 m hatch-band field | not computed (the field is the hatch opening band) | not computed | Not implemented |
| Heavier roof stiffener section (the roof face is stiffener-governed: 0.056 / 0.15 kg) | not computed | not computed | Not implemented |
| Heavier front end-wall stiffener (the end face is stiffener-governed: 0.021 / 0.049 kg) | not computed | not computed | Not implemented |
| Thicker or stiffened rear door | not computed | not computed | Not implemented |
| Any change above the 12.4 kg headroom | Needs a new design-rule selection of band width and contact length (doc 03 section 2a) or a lower ground-pressure target | not computed | Owner decision |

None of the options above was shown to reach the reference threats; the decision record shows the bounded options do not.

## 13 Open items and limitations

1. Screening model only: no blast test, no validated blast finite-element analysis, no fracture prediction for Armox 600T, welds or fasteners; fragments, shaped-charge jets, clearing, confinement, cage and net attenuation, oblique incidence, membrane action and strain rate are not modelled (section 1).
2. FPV HE protection limit: no face meets moderate damage against its reference threat; at the no-breach threshold only the roof plate fields survive the 1.5 kg roof threat (the roof stiffeners do not), and the sides, the front end wall and the rear door do not survive 0.5 kg. This is OPEN as a design problem; the package claims only the section 10 limits.
3. The response-limit values (moderate and no-breach) are APPROXIMATE and owner- or coordinator-set; they are to be verified against the current PDC-TR 06-08 and UFC 3-340-02 tables. The stiffener no-breach mu 12 replaces the owner's mu 20 as a conservative choice.
4. The 1.30 model-uncertainty factor is validated against one dataset (Semtex 10-SE, 9 to 100 kPa) and extrapolated to the MPa-level FPV cases; the reflected pressure (ideal gas) is non-conservative in the near field; duration and impulse are not validated.
5. The 6.6 kg TNT equivalent for a 155 mm HE shell and the TNT equivalence of FPV warheads are ASSUMED. A surface burst on soil is commonly treated with an enhanced charge factor of about 1.8; it is not modelled.
6. No mine-blast or under-belly analysis exists (FM-SYS-023 rests on geometry and standoff; FM-SYS-024 not designed for).
7. Effects on the casualties (transmitted overpressure, spall, cell and litter acceleration under blast) are not modelled (section 11).
8. Package-wide gaps (README section 6): no build and no test of any kind; Fischer26E-LE gimbal data ASSUMED; genset, winch, cooling-kit and fuel-tank envelopes ASSUMED; suspension fatigue (spring by test, doc 10), arm and weld fatigue and bolt prying not checked; CAD-derived values: see `cad/README.md`.
