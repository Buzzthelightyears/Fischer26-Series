<a id="fischer26ele-stab"></a>
<!-- page: /chapters/fischer26ele-stab.html | slug: fischer26ele-stab -->

```yaml
id: "F.LE-STAB"
title: Fischer 26E-LE — Airframe-Side Stability of the Gimbal Mounting Base
cluster: FISCHER26
source: /chapters/fischer26ele-stab.html
depends_on: ["F.LE-PD", "F.LE-SD", "F.LE-LAM", "F.LE-PAY", "F.LE-FLUTTER", "F.LE-FCS", "F.LE-PROP"]
related: ["F.E-FLUTTER", "F.E-DYN", "F.7LE", "F.7A"]
influences: ["F.LE-MASS", "F.LE-MFG"]
status: reference
trl: 2
```

## Fischer 26E-LE — Airframe-Side Stability of the Gimbal Mounting Base

*Source page:* `/chapters/fischer26ele-stab.html`

*Ref:* FISCHER VENTURES EOOD // FISCHER 26 ISR/EW // F.LE-STAB

*Summary:* The airframe's side of the gimbal's mounting base: the pylon's stiffness chain (adapter plate, wing pad, bolts), the first mode of the pod on that base against the wing's own first-bending band, the stiffened laminate that the baseline needs, and the turbulence-driven rates and accelerations at the pylon pad for light, moderate and severe turbulence, issued as a base-motion table for the integrator. Computed by `fischer26ele_stab.py`; this page is generated from it. No pointing, beam or reach figure is computed (D7).

> **KEY TAKEAWAY:** The baseline base (4-ply plate, 4-ply pad) puts the pod's first mode at **4.8–5.7 Hz** against a wing band that tops out at 7.58 Hz: a floor/wing ratio of **0.64** where the rule asks 2.0, so the pod mode would sit below, and within reach of, the wing band (the pod would be driven near resonance as the wing line sweeps its band). The adapter plate and the wing pad are the compliance, both with a cube law in thickness, and both now come from a laminated-plate finite element (the old beam strips overstated them 4.5x on the plate and 2.8x on the pad): **12 plate plies with 8 wing-pad plies** bring the FE floor to **19.6 Hz** (2.59x) for **+92.7 g** on the pair, and it is adopted as the lightest pair that clears the line by the 10% design margin (16.7 Hz) with the plate's rocking stiffness at 0.95x for transverse shear. In moderate turbulence at the MIL-F-8785C Fig. 7 sigma for 1,000 m AGL (3.16 m/s, P 1e-3; 2.05x the parent's low-altitude 1.54 m/s) the pad moves **2.95 m/s² RMS vertically** and **4.29 deg/s in roll**, on the design-basis spectrum (von Karman, L = 2,500 ft, quasi-steady, the structural-loads form of 14 CFR 25.341(b)), with the wing's first bending putting a narrow line on the pad at 6.41–7.58 Hz of **1.92 m/s²** (0.85 m/s² on the parent's Dryden convention, 0.75 m/s² with the Sears attenuation as the lower bracket). The Dryden-to-von Karman gap depends on the Dryden convention, the governing von Karman does not: it is the same spectrum in MIL-F-8785C and MIL-HDBK-1797. Wing-line band RMS over von Karman (a_z, every level): 0.47 for Dryden per MIL-F-8785C/MathWorks (the parent's), 0.47 for Dryden per MIL-HDBK-1797 (L_w = 875 ft in its 2 L_w form is the same w spectrum), 0.65 only if the 8785C form is fed 875 ft, a mix neither document specifies. The wing skin under the pad is not credited (it would add +14.4% to the floor, 22.42 Hz). A secondary-bonded doubler with zero shear transfer drops the floor to **12.78 Hz**, below both the 16.68 Hz adoption floor and the 15.16 Hz separation line: the pad is co-laid in one cure by requirement (R-STAB-LE-7). **R-STAB-LE-6 DEFERRED by owner to prototype tuning (2026-10-06):** no propeller order enters the predicted mode band; 1P sits inside its 20% guard at 1,655–1,758 rpm (cruise, cold ISA-45 1,702 rpm, 28.4 Hz, +16% from the band, 1.2 Vs at the station, ISA-45 1,655 rpm, 27.6 Hz, +13% from the band); the owner rules it out of the design, the prototype builder tunes it on the prototype. The clearances are kept as information; the adopted pair is not changed. A gimbal loop that crosses over at or below **3.92 Hz** stays 5x clear of the base mode. TRL 2.

### 1. The compliance chain of one pylon

Pod 0.593 kg (masts 0.30 kg on 300 mm), pylon drop 120 mm; 4 x M5 on a 60 mm square; adapter plate 90 mm square; wing pad 129.5 mm square, pad laminate only (no skin credit), between simply supported (floor) and clamped (ceiling). Plate and pad by a Bogner-Fox-Schmit Kirchhoff plate FE with the laminate's full D (quarter model, h 1.5 mm plate / 4 mm pad), validated on the square-plate centre-load coefficients (0.01160 simply supported, 0.00560 clamped) and within 2% of an independent QA's fine-mesh FE; plate rocking x 0.95 for transverse shear. The old beam strips are shown as a cross-check only ('strip / FE').

| Laminate | k_plate N·m/rad | k_pad (ss) | k_pad (clamped) | k_bolts | k_rot (ss) | k_z (ss) kN/m | strip / FE, plate | strip / FE, pad (ss) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline (4 / 4 plies) | 39 | 136 | 278 | 4.99e+06 | 30 | 24.5 | 4.54 | 2.80 |
| flown (12 / 8 plies) | 1047 | 1090 | 2222 | 2e+06 | 534 | 272.4 | 4.54 | 2.80 |

### 2. The pod on its base against the wing

Wing first bending 6.41–7.58 Hz (full set and masts off, both skin fits, read live from `flutter`). Rule: floor ≥ 2.0 × 7.58 = **15.2 Hz**, so the pod sees at most 1.33x the pad's motion at the band top (undamped).

| Base | pod elevation, deg | floor Hz | nominal | ceiling | floor / wing top | T at wing top |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 0 | 5.62 | 5.92 | 6.60 | 0.74 | 1.22 |
| baseline | 45 | 4.92 | 5.19 | 5.77 | 0.65 | 0.73 |
| baseline | 90 | 4.85 | 5.11 | 5.68 | 0.64 | 0.69 |
| flown | 0 | 22.67 | 23.79 | 28.32 | 2.99 | 1.13 |
| flown | 45 | 19.88 | 20.86 | 24.78 | 2.62 | 1.17 |
| flown | 90 | 19.61 | 20.58 | 24.42 | 2.59 | 1.18 |

### 2b. The wing pad: skin credit and ply bond

Same plate FE and pod-on-base chain, the pad's own D swapped in, at 12/8 plies (E −10%, pad simply supported, lowest pose). Adoption floor 16.68 Hz = 1.10 × 15.16 Hz.

| Pad case | D11 N·m | t mm | floor Hz | nominal | ceiling | floor vs adopted | clears adoption floor | role |
|---|---:|---:|---:|---:|---:|---:|---|---|
| co-laid, 8 plies block order, one cure (ADOPTED) | 28.240 | 1.975 | 19.61 | 20.58 | 24.42 | +0.0% | yes | the adopted floor |
| co-laid + wing skin faces (1 ply [45] each side) | 44.465 | 2.469 | 22.42 | 23.50 | 26.19 | +14.4% | yes | upside, not credited |
| bonded 4 + 4, full shear transfer (bondline 0.20 mm) | 32.475 | 2.175 | 21.02 | 22.04 | 25.24 | +7.2% | yes | upper bound of the bond |
| bonded 4 + 4, adhesive G 0.70 GPa / 0.20 mm (gamma 0.976, share 0.988) | 32.170 | 2.175 | 20.98 | 22.00 | 25.22 | +7.0% | yes | gamma method |
| bonded 4 + 4, adhesive G 0.07 GPa / 0.20 mm (gamma 0.805, share 0.892) | 29.728 | 2.175 | 20.65 | 21.66 | 24.97 | +5.3% | yes | gamma method |
| bonded 4 + 4, zero shear transfer (two plates) | 7.060 | 2.175 | 12.78 | 13.45 | 17.99 | -34.8% | **no** | lower bound of the bond |

**Skin credit: not credited, quantified.** The parent's box skin at the pylon station (1 twill ply at 45 per face; the pad replaces the 2 mm core and the faces stay) stacked over and under the pad, full composite action, adds **+14.4%** to the floor (19.607 → 22.422 Hz). On the QA's 8/8 pair the same computation gives +6.1% (the QA estimated about +7 %); on the adopted 12/8 pair the pad carries 49% of the rocking compliance against 22% on 8/8, so the gain is larger. The adopted floor keeps no credit: the face-to-pad bond and the faces' continuity at the pad edge are not verified.

**Ply bond.** The adopted floor assumes the pad co-laid: one laminate, one cure, block order. If the 4 stiffening plies were a secondary-bonded doubler over the parent's 4-ply pad, zero shear transfer (D_base + D_doubler, each about its own mid-plane) is the lower bound and full transfer (the two QI units stacked with a 0.20 mm bondline: repeated-unit order, but the bondline adds lever arm) the upper; a finite adhesive by the gamma method (slip modulus G_a/t_a, half-wave = pad side / 2; adhesive class figures ASSUMED) sits between. A secondary-bonded doubler with zero shear transfer drops the floor to **12.78 Hz**, below both the 16.68 Hz adoption floor and the 15.16 Hz separation line: the pad is co-laid in one cure by requirement (R-STAB-LE-7).

### 3. The stiffened-laminate variant

Floors from the plate FE (E −10%, pad simply supported, lowest pose). 'met' = floor ≥ 1.1 × 15.2 = 16.7 Hz (the design margin on the FE); 'line only' = clears 15.2 Hz without the margin.

| plate plies | pad plies | floor Hz | nominal Hz | ceiling Hz | added g (pair) | rule |
|---:|---:|---:|---:|---:|---:|---|
| 4 | 4 | 4.8 | 5.1 | 5.7 | 0.0 | — |
| 4 | 8 | 5.4 | 5.7 | 6.0 | 47.2 | — |
| 4 | 12 | 5.5 | 5.8 | 6.1 | 94.3 | — |
| 4 | 16 | 5.5 | 5.8 | 6.1 | 141.5 | — |
| 8 | 4 | 8.5 | 9.0 | 11.7 | 22.8 | — |
| 8 | 8 | 13.5 | 14.2 | 15.7 | 69.9 | — |
| 8 | 12 | 14.6 | 15.4 | 16.4 | 117.1 | — |
| 8 | 16 | 14.9 | 15.7 | 16.6 | 164.3 | — |
| 12 | 4 | 9.6 | 10.1 | 14.2 | 45.6 | — |
| 12 | 8 | 19.6 | 20.6 | 24.4 | 92.7 | met (flown) |
| 12 | 12 | 23.7 | 24.9 | 27.3 | 139.9 | met |
| 12 | 16 | 25.2 | 26.4 | 28.1 | 187.0 | met |
| 16 | 4 | 10.0 | 10.5 | 15.1 | 68.3 | — |
| 16 | 8 | 23.0 | 24.1 | 30.2 | 115.5 | met |
| 16 | 12 | 30.6 | 32.0 | 36.2 | 162.7 | met |
| 16 | 16 | 34.0 | 35.4 | 38.3 | 209.8 | met |

The lightest pair that meets the rule with the margin is **12 plate plies and 8 pad plies**, +92.7 g for the pair; cost over the baseline layup through the parent's part functions: 0.08 h of layup, material 8.2–14.5 EUR, labour 5–7 EUR: 13–22 EUR per aircraft. `mass` carries the plies as a new part of the mast-gimbal row and `mfg` lays them in item 26ELE-761.

### 4. Turbulence at the pad, per m/s of sigma

Gusts through the closed loops of `fcs` under both MIL-F-8785C forms: von Karman (L = 2,500 ft, the governing spectrum) and Dryden (the parent's L = 1,750 ft). The design height 1,000 m AGL (3,281 ft) is above the 2,000 ft floor of MIL-F-8785C's medium/high-altitude model (isotropic, sigma_u = sigma_v = sigma_w from the exceedance curves of Fig. 7), so the primary intensities are the Fig. 7 sigmas interpolated linearly between the 1,750 and 3,750 ft columns. The parent's 0.1 x W20 set (W20 = 15 / 30 / 45 kt, MIL-F-8785C Fig. 9 p.52; para 3.7.3.4 p.53) is the low-altitude model (below about 2,000 ft AGL, para 3.8.1 p.60, with the Fig. 10/11 scale-length formulas for 10 < h < 1,000 ft) and is reported alongside. Fig. 7 does not state whether its altitude is MSL or AGL; the design height is taken as AGL.

| severity | P exceedance | 500 ft | 1,750 ft | 3,750 ft | 7,500 ft | sigma here, m/s | parent's 0.1 x W20, m/s | ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| light | 1e-02 | 6.6 | 6.9 | 7.4 | 6.7 | **2.220** | 0.772 | 2.88 |
| moderate | 1e-03 | 8.6 | 9.6 | 10.6 | 10.1 | **3.159** | 1.543 | 2.05 |
| severe | 1e-05 | 15.6 | 17.6 | 23.0 | 23.6 | **6.624** | 2.315 | 2.86 |

Table columns in ft/s. Source: MIL-F-8785C Fig. 7 p.49 ('Medium/High Altitude Only'; altitude axis in thousands of feet, MSL or AGL not stated by the document), table values as transcribed in JSBSim FGWinds.cpp (POE_Table, curves 3/4/6), linear in altitude; CONFIRMED against the primary figure digitized at 3,281 ft: about 7.0 / 10.0 / 22 ft/s (+/-0.5, +/-1 at 1e-5) against the package's 7.28 / 10.36 / 21.73 ft/s. The severity mapping light 1e-2, moderate 1e-3, severe 1e-5 is NOT in MIL-F-8785C (its Fig. 7 overlays separate simplified Light/Moderate/Severe curves, about 5 / 10 / 21 ft/s at low altitude); the mapping is the MathWorks Dryden/von Karman block documentation's, and MIL-HDBK-1797 Fig. 262 reads similarly (a reading of the figure, not a quotation).

Lever arms from the CG: -0.101 m forward, +1.501 m right, -0.092 m down. RMS per 1 m/s of sigma:

| Channel | design cruise, von Karman | design cruise, Dryden | 1.2 Vs, station, von Karman | 1.2 Vs, station, Dryden |
|---|---:|---:|---:|---:|
| roll rate at the pad, deg/s RMS | 1.35668 | 1.12375 | 1.30785 | 1.10514 |
| pitch rate at the pad, deg/s RMS | 0.61243 | 0.52569 | 0.60868 | 0.53134 |
| yaw rate at the pad, deg/s RMS | 1.61842 | 1.63373 | 1.89581 | 1.96628 |
| roll acceleration at the pad, rad/s^2 RMS | 0.87219 | 0.41494 | 0.81083 | 0.38212 |
| pitch acceleration at the pad, rad/s^2 RMS | 0.05808 | 0.03382 | 0.05359 | 0.03103 |
| yaw acceleration at the pad, rad/s^2 RMS | 0.05198 | 0.04598 | 0.05254 | 0.04878 |
| longitudinal acceleration at the pad, m/s^2 RMS | 0.07820 | 0.06908 | 0.07901 | 0.07328 |
| lateral acceleration at the pad, m/s^2 RMS | 0.15018 | 0.15211 | 0.16051 | 0.16560 |
| vertical acceleration at the pad, m/s^2 RMS | 0.93428 | 0.55102 | 0.86566 | 0.51056 |

### 5. Base-motion specification (1-sigma RMS at the pylon pad, the worse of the two points)

**Design basis: von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (`GUST_GOVERNING`).** The spec is a structural-dynamic environment, and its one sharp feature, the wing line, sits far above the integral-scale break (L·ω/V ≈ 2028 on the von Karman scale), exactly where the two forms part: von Karman falls as ω^-5/3 and is the more correct form, Dryden falls as ω^-2 and is the form chosen for simulation convenience and flying qualities. The loads rules use von Karman alone. Sears is not credited because the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics also lowers, so attenuating only the gust force would not be a consistent bound; it stays as the lower bracket. Sources:

- <https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-25/subpart-C/subject-group-ECFR3e855ea22ea15d0/section-25.341>: 14 CFR 25.341(b): continuous turbulence by a von Karman PSD, L = 2,500 ft; the dynamic analysis must take into account unsteady aerodynamic characteristics and all significant structural degrees of freedom.
- <https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25_341-1.pdf>: FAA AC 25.341-1 6.3.1.2: Gaussian turbulence with a von Karman PSD, L = 2,500 ft; 7.4: unsteady 2-D or 3-D aerodynamics with the build-up of lift and gust penetration; no Dryden option.
- <https://ntrs.nasa.gov/api/citations/19870012922/downloads/19870012922.pdf>: Moorhouse and Heffley (NASA N87-22355) on MIL-F-8785C: both forms are retained; von Karman yields the more correct spectrum, Dryden is easier to realise; the difference is not an issue unless the spectral content is a decade or more above the integral-scale break frequency.
- <https://www.mathworks.com/help/aeroblks/vonkarmanwindturbulencemodelcontinuous.html>: MIL-F-8785C above 2,000 ft: L_u = L_v = L_w = 2,500 ft for von Karman; MIL-HDBK-1797/1797B: L_u = 2 L_v = 2 L_w = 2,500 ft (the same w spectrum in its 2 L_w form); Dryden 1,750 ft; exceedance 1e-2/1e-3/1e-5 light/moderate/severe.

Primary texts (owner-supplied MIL-F-8785C and MIL-HDBK-1797, 19 Dec 1997; 8785C PDF page = printed page; handbook PDF page with the printed page in brackets):

- MIL-F-8785C para 3.7.1 p.45: where feasible the von Karman form shall be used for the continuous turbulence model so that the flying qualities analyses will be consistent with the comparable structural analyses; Dryden is permissible when no comparable structural analysis is performed or von Karman is not feasible.
- MIL-F-8785C para 3.7.1.1/3.7.1.2 p.47: von Karman w: sigma^2 (L_w/pi) [1 + 8/3 (1.339 L_w Omega)^2] / [1 + (1.339 L_w Omega)^2]^(11/6); Dryden w: sigma^2 (L_w/pi) [1 + 3 (L_w Omega)^2] / [1 + (L_w Omega)^2]^2.
- MIL-F-8785C para 3.7.2.1 p.47-48: above 2,000 ft: L_u = L_v = L_w = 2,500 ft von Karman, 1,750 ft Dryden.
- MIL-F-8785C Fig. 7 p.49: intensity vs altitude by probability of exceedance, 'Medium/High Altitude Only'; MSL or AGL not stated; checked by digitizing at 3,281 ft (SIGMA_FIG7_SOURCE).
- MIL-F-8785C Fig. 9 p.52: W20 about 15 / 30 / 45 kt for light / moderate / severe.
- MIL-F-8785C para 3.7.3.4 p.53, 3.8.1 p.60: 0.1 x W20 is the low-altitude model (below about 2,000 ft AGL), with the Fig. 10/11 scale-length formulas for 10 < h < 1,000 ft.
- MIL-HDBK-1797 App. A 4.9.2 p.804[678]: the same von Karman-where-feasible rule; von Karman w: sigma^2 (2 L_w/pi) [1 + 8/3 (2.678 L_w Omega)^2] / [1 + (2.678 L_w Omega)^2]^(11/6); Dryden w: sigma^2 (2 L_w/pi) [1 + 12 (L_w Omega)^2] / [1 + 4 (L_w Omega)^2]^2.
- MIL-HDBK-1797 p.805[679] footnote 14: its Dryden spectra are 'the MIL-F-8785C spectra corrected for a factor of two' (AFFDL-TR-72-41); medium/high altitude isotropic with L_u = 2 L_v = 2 L_w.
- MIL-HDBK-1797 p.808[682]: L_u = 2 L_v = 2 L_w = 2,500 ft von Karman or 1,750 ft Dryden.
- MIL-HDBK-1797 p.818[692]: von Karman's advantage matters when significant content is about a decade or more above the integral-scale break.

At the MIL-F-8785C Fig. 7 sigma, light / moderate / severe 2.220 / 3.159 / 6.624 m/s (primary). Governing columns in bold; the parent's Dryden at its own governing point alongside:

| Channel | light (VK) | moderate (VK) | severe (VK) | light (Dryden) | moderate (Dryden) | severe (Dryden) | VK / Dryden |
|---|---:|---:|---:|---:|---:|---:|---:|
| roll rate at the pad, deg/s RMS | **3.0115** | **4.2863** | **8.9870** | 2.4945 | 3.5504 | 7.4441 | 1.21 |
| pitch rate at the pad, deg/s RMS | **1.3595** | **1.9349** | **4.0569** | 1.1794 | 1.6787 | 3.5197 | 1.15 |
| yaw rate at the pad, deg/s RMS | **4.2083** | **5.9896** | **12.5584** | 4.3647 | 6.2122 | 13.0252 | 0.96 |
| roll acceleration at the pad, rad/s^2 RMS | **1.9361** | **2.7556** | **5.7776** | 0.9211 | 1.3110 | 2.7487 | 2.10 |
| pitch acceleration at the pad, rad/s^2 RMS | **0.1289** | **0.1835** | **0.3847** | 0.0751 | 0.1069 | 0.2240 | 1.72 |
| yaw acceleration at the pad, rad/s^2 RMS | **0.1166** | **0.1660** | **0.3480** | 0.1083 | 0.1541 | 0.3232 | 1.08 |
| longitudinal acceleration at the pad, m/s^2 RMS | **0.1754** | **0.2496** | **0.5234** | 0.1627 | 0.2315 | 0.4854 | 1.08 |
| lateral acceleration at the pad, m/s^2 RMS | **0.3563** | **0.5071** | **1.0633** | 0.3676 | 0.5232 | 1.0970 | 0.97 |
| vertical acceleration at the pad, m/s^2 RMS | **2.0739** | **2.9518** | **6.1890** | 1.2231 | 1.7409 | 3.6501 | 1.70 |

Band-limited RMS at the pad, every input restricted to the wing-line window 4.81–9.48 Hz (CSV `band_rms_von_karman`, `band_rms_dryden`, `band_rms_dryden_mil_hdbk_1797`, `band_rms_dryden_mixed_875ft`); von Karman / Dryden (MIL-F-8785C) = 2.11x on a_z and 2.14x on roll rate:

| Channel, wing-line band | light (VK) | moderate (VK) | severe (VK) | light (Dryden 8785C) | moderate (Dryden 8785C) | severe (Dryden 8785C) | light (Dryden MIL-HDBK-1797) | moderate (Dryden MIL-HDBK-1797) | severe (Dryden MIL-HDBK-1797) | moderate (8785C form at 875 ft, mixed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| roll rate at the pad, deg/s RMS | **1.9068** | **2.7139** | **5.6903** | 0.8892 | 1.2655 | 2.6535 | 0.8892 | 1.2655 | 2.6535 | 1.7728 |
| roll acceleration at the pad, rad/s^2 RMS | **1.5325** | **2.1812** | **4.5734** | 0.7067 | 1.0058 | 2.1089 | 0.7067 | 1.0058 | 2.1089 | 1.4123 |
| vertical acceleration at the pad, m/s^2 RMS | **1.1266** | **1.6035** | **3.3621** | 0.5348 | 0.7612 | 1.5960 | 0.5348 | 0.7612 | 1.5960 | 1.0460 |

**Dryden convention.** MIL-F-8785C (para 3.7.1.2 p.47, 3.7.2.1 p.47-48) writes Dryden w as sigma² (L_w/π) [1 + 3 (L_w Ω)²] / [1 + (L_w Ω)²]² with L_w = 1,750 ft; MIL-HDBK-1797 (p.804[678], p.808[682]) writes sigma² (2 L_w/π) [1 + 12 (L_w Ω)²] / [1 + 4 (L_w Ω)²]² with L_u = 2 L_w = 1,750 ft, L_w = 875 ft, and calls its spectra "the MIL-F-8785C spectra corrected for a factor of two" (footnote 14, p.805[679]). Substituting 2 L_w = 1,750 ft turns the handbook form into the 8785C one exactly: the same w spectrum, so the parent's Dryden (8785C/MathWorks form, L = 1,750 ft, `fischer26e_dyn.dryden_w`) is also the handbook's. The factor of two sits in the scale-length definition, not in the w spectrum. Only the mixed reading (the 8785C form fed 875 ft) differs: its high-frequency asymptote is proportional to 1/L, about 2x the PSD at the wing line. The von Karman forms are identical in both documents (1.339 × 2,500 ft = 2.678 × 1,250 ft). Wing-line band RMS over the governing von Karman:

| Dryden convention | a_z light | a_z moderate | a_z severe | roll rate light | roll rate moderate | roll rate severe | PSD / von Karman at the mode |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dryden per MIL-F-8785C / MathWorks (L_w = 1,750 ft; the parent's) | 0.475 | 0.475 | 0.475 | 0.466 | 0.466 | 0.466 | 0.207 |
| Dryden per MIL-HDBK-1797 (L_w = 875 ft, 2 L_w form) | 0.475 | 0.475 | 0.475 | 0.466 | 0.466 | 0.466 | 0.207 |
| 8785C Dryden form at 875 ft (mixed, in neither document) | 0.652 | 0.652 | 0.652 | 0.653 | 0.653 | 0.653 | 0.413 |

The Dryden-to-von Karman gap depends on the Dryden convention, the governing von Karman does not: it is the same spectrum in MIL-F-8785C and MIL-HDBK-1797. Wing-line band RMS over von Karman (a_z, every level): 0.47 for Dryden per MIL-F-8785C/MathWorks (the parent's), 0.47 for Dryden per MIL-HDBK-1797 (L_w = 875 ft in its 2 L_w form is the same w spectrum), 0.65 only if the 8785C form is fed 875 ft, a mix neither document specifies.

The governing table at the parent's low-altitude sigma 0.772 / 1.543 / 2.315 m/s (CSV column `rms_low_alt_sigma`; the table is linear in sigma):

| Channel | light | moderate | severe |
|---|---:|---:|---:|
| roll rate at the pad, deg/s RMS | 1.0468 | 2.0936 | 3.1404 |
| pitch rate at the pad, deg/s RMS | 0.4726 | 0.9451 | 1.4177 |
| yaw rate at the pad, deg/s RMS | 1.4628 | 2.9256 | 4.3884 |
| roll acceleration at the pad, rad/s^2 RMS | 0.6730 | 1.3460 | 2.0189 |
| pitch acceleration at the pad, rad/s^2 RMS | 0.0448 | 0.0896 | 0.1344 |
| yaw acceleration at the pad, rad/s^2 RMS | 0.0405 | 0.0811 | 0.1216 |
| longitudinal acceleration at the pad, m/s^2 RMS | 0.0610 | 0.1219 | 0.1829 |
| lateral acceleration at the pad, m/s^2 RMS | 0.1239 | 0.2477 | 0.3716 |
| vertical acceleration at the pad, m/s^2 RMS | 0.7209 | 1.4418 | 2.1627 |

Every value is a 1-sigma RMS per channel; the governing flight point differs by channel (CSV `governing_point`); the wing-line terms combine with the rigid-body terms in quadrature. Accelerations are inertial, not specific force: an IMU on the pad reads an extra -g·phi on the lateral and +g·theta on the longitudinal axis.

**The wing line, three ways.** Wing first bending 6.41–7.58 Hz (masts off, skin HI; damping 0.16 of critical, aerodynamic share included). At the mode L·omega/V is 1420 on the Dryden scale, where Dryden falls as omega^-2 and von Karman (MIL-F-8785C form, L = 2,500 ft) as omega^-5/3: von Karman is 4.8x Dryden in PSD there (6.1x if von Karman were given the Dryden scale of 1,750 ft). The quasi-steady strip lift ignores the Sears unsteady attenuation: at reduced frequency k = 0.76 (semi-chord 285 mm, mode-shape weighted) the Liepmann approximation |S(k)|² ≈ 1/(1 + 2πk) gives |S| = 0.42. The von Karman quasi-steady figure is the **governing** one and is the CSV `of_which_wing_line` (also `wing_line_von_karman`); Dryden is `wing_line_dryden`.

| Wing line at the pad | a_z light, m/s² | moderate | severe | roll rate light, deg/s | moderate | severe |
|---|---:|---:|---:|---:|---:|---:|
| **von Karman, quasi-steady (GOVERNING; in the spec table)** | 1.349 | 1.920 | 4.025 | 2.185 | 3.109 | 6.520 |
| Dryden, quasi-steady (the parent's convention; not the basis) | 0.594 | 0.845 | 1.772 | 1.021 | 1.453 | 3.048 |
| Dryden per MIL-HDBK-1797 (L_w = 875 ft, 2 L_w form) | 0.594 | 0.845 | 1.772 | 1.021 | 1.453 | 3.048 |
| 8785C Dryden form at 875 ft (mixed, in neither document) | 0.840 | 1.195 | 2.506 | 1.444 | 2.055 | 4.309 |
| von Karman x Sears |S| 0.42 (lower bracket) | 0.527 | 0.750 | 1.572 | 0.977 | 1.391 | 2.916 |

Pod-on-base first mode 19.6–24.4 Hz (nominal 20.6). **Handover:** gimbal-loop crossover at or below 3.92 Hz (24.6 rad/s). The same table is `out/26ele_base_motion_spec.csv`. The pointing budget and the loop are the integrator's (D7).

### 5b. Propeller orders against the pod-on-base mode

Propeller 32x28.8 in 3-bl (3 blades), read from `prop`: steady powered flight 1,655–2,810 rpm (cruise 1,870 ± 5 % per R-PROP-LE-3, slow flight at 1.2 Vs, every climb WOT point); descent is power-off with the prop folded (the parent's glide), so spool-up and folding sweep every order transiently. The rail exit and static WOT points are listed but are a catapult transient. Mode band of the flown base, isolator-free (pod hard-mounted, as modelled): 19.6–24.4 Hz; guard ±20%: 15.7–29.3 Hz.

| Order | Hz over the steady envelope | f / floor − 1 at min / max rpm | worst clearance | rpm in the mode band | rpm in the guard | steady points < 20% clear |
|---|---:|---:|---:|---:|---:|---:|
| 1P | 27.6–46.8 | +0.41 / +1.39 | +0.13 | none | 1,655–1,758 | 2 |
| 2P | 55.2–93.7 | +1.81 / +3.78 | +1.26 | none | none | 0 |
| 3P (blade pass) | 82.8–140.5 | +3.22 / +6.17 | +2.39 | none | none | 0 |

| Point | kind | rpm | 1P Hz (clr) | 2P Hz (clr) | 3P (blade pass) Hz (clr) |
|---|---|---:|---:|---:|---:|
| cruise 1,500 m ISA | cruise | 1,870 | 31.2 (+0.28) | 62.3 (+1.55) | 93.5 (+2.83) |
| cruise + trim drag | cruise | 1,894 | 31.6 (+0.29) | 63.1 (+1.59) | 94.7 (+2.88) |
| cruise, end-of-mission pack | cruise | 1,870 | 31.2 (+0.28) | 62.3 (+1.55) | 93.5 (+2.83) |
| cruise, cold ISA-45 | cruise | 1,702 | 28.4 (+0.16) | 56.7 (+1.32) | 85.1 (+2.49) |
| cruise, hot day | cruise | 1,948 | 32.5 (+0.33) | 64.9 (+1.66) | 97.4 (+2.99) |
| cruise, hot-and-high 2,500 m | cruise | 2,098 | 35.0 (+0.43) | 69.9 (+1.86) | 104.9 (+3.30) |
| cruise, mountain 2,500 m | cruise | 1,967 | 32.8 (+0.34) | 65.6 (+1.69) | 98.4 (+3.03) |
| cruise, prop/loss band low | cruise | 2,005 | 33.4 (+0.37) | 66.8 (+1.74) | 100.3 (+3.11) |
| cruise, prop/loss band high | cruise | 1,869 | 31.2 (+0.28) | 62.3 (+1.55) | 93.5 (+2.83) |
| 1.2 Vs at the station, ISA | slow | 1,818 | 30.3 (+0.24) | 60.6 (+1.48) | 90.9 (+2.72) |
| 1.2 Vs at the station, ISA-45 | slow | 1,655 | 27.6 (+0.13) | 55.2 (+1.26) | 82.8 (+2.39) |
| climb WOT 500 m ISA | climb | 2,402 | 40.0 (+0.64) | 80.1 (+2.28) | 120.1 (+3.92) |
| climb WOT 1,000 m ISA | climb | 2,460 | 41.0 (+0.68) | 82.0 (+2.36) | 123.0 (+4.04) |
| climb WOT 1,500 m ISA | climb | 2,520 | 42.0 (+0.72) | 84.0 (+2.44) | 126.0 (+4.16) |
| climb WOT 1,500 m ISA+35 | climb | 2,673 | 44.5 (+0.82) | 89.1 (+2.65) | 133.6 (+4.47) |
| climb WOT 2,500 m ISA+35 | climb | 2,810 | 46.8 (+0.92) | 93.7 (+2.84) | 140.5 (+4.75) |
| climb WOT 500 m ISA-45 | climb | 2,204 | 36.7 (+0.50) | 73.5 (+2.01) | 110.2 (+3.51) |
| climb WOT 1,000 m ISA-45 | climb | 2,255 | 37.6 (+0.54) | 75.2 (+2.08) | 112.7 (+3.62) |
| climb WOT 1,500 m ISA-45 | climb | 2,307 | 38.5 (+0.57) | 76.9 (+2.15) | 115.4 (+3.72) |
| climb WOT 1,500 m ISA, mountain | climb | 2,520 | 42.0 (+0.72) | 84.0 (+2.44) | 126.0 (+4.16) |
| climb WOT 2,500 m ISA, mountain | climb | 2,646 | 44.1 (+0.81) | 88.2 (+2.61) | 132.3 (+4.42) |
| rail exit, corner | launch | 2,649 | 44.2 (+0.81) | 88.3 (+2.62) | 132.5 (+4.42) |
| rail exit, design field | launch | 2,380 | 39.7 (+0.62) | 79.3 (+2.25) | 119.0 (+3.87) |
| rail exit, sea level | launch | 2,325 | 38.7 (+0.59) | 77.5 (+2.17) | 116.2 (+3.76) |
| static WOT, sea level | launch | 2,515 | 41.9 (+0.72) | 83.8 (+2.43) | 125.8 (+4.15) |

'clr' is the signed clearance to the nearer edge of the mode band over that edge (negative: inside the band). **R-STAB-LE-6 DEFERRED by owner to prototype tuning (2026-10-06):** no propeller order enters the predicted mode band; 1P sits inside its 20% guard at 1,655–1,758 rpm (cruise, cold ISA-45 1,702 rpm, 28.4 Hz, +16% from the band, 1.2 Vs at the station, ISA-45 1,655 rpm, 27.6 Hz, +13% from the band); the owner rules it out of the design, the prototype builder tunes it on the prototype. The clearances are kept as information; the adopted pair is not changed.

### 5c. What the base-motion spec does not cover

The table is gust response at the pad and nothing else. The integrator adds:

- propeller 1P, 2P, blade pass and their harmonics (only the clearance of the base mode to them is checked, prop_order_clearance and R-STAB-LE-6; no forcing amplitude is computed)
- motor torque ripple, the motor electrical frequency and the ESC PWM; for a propeller aircraft the integrator takes a sine-on-random environment of the MIL-STD-810H Method 514.8 Annex D Category 13 (propeller aircraft) kind
- broadband aerodynamic excitation of the pod and the pylon wake
- the catapult launch pulse and the landing (parachute and airbag) shock: layer 2's design g, not this table
- discrete gusts (1-cosine steps) and the gust penetration lag along the span and fuselage
- steady orbit and manoeuvre rates: a 20 deg bank orbit at 17.9 m/s (radius 90 m) turns at 11.4 deg/s (10.7 deg/s body yaw, 3.9 deg/s body pitch), a bias under the RMS table. Ground-fixed, in wind, its bank swings every lap (ORBIT_RATE_ROWS): 0 m/s bank 20.0-20.0 deg, roll rate 0.0 deg/s peak / 0.0 RMS, lap 32 s; 5 m/s bank 10.7-30.8 deg, roll rate 2.2 deg/s peak / 1.4 RMS, lap 33 s; 10 m/s bank 4.1-41.5 deg, roll rate 4.9 deg/s peak / 2.6 RMS, lap 38 s. On the planned RACETRACK hold these rates occur only in the two 16 s turns per lap; the legs are wings-level
- the gimbal's own reaction torque on the base when it slews
- the antisymmetric wing bending and the wing torsion modes (only the symmetric first bending is driven)
- the pitch and yaw rotary gusts q_g and r_g of MIL-F-8785C (the model applies w_g, beta_g and p_g only), and u_g (not applied)
- transport and ground-handling vibration
- accelerations are INERTIAL, not specific force: an IMU on the pad reads an extra -g phi on the lateral and +g theta on the longitudinal axis
- every number is a 1-sigma RMS per channel, at the flight point that governs that channel (governing_point differs by channel); the wing-line terms combine with the rest in quadrature

### 6. Delta, requirements, assumptions

| Quantity | baseline | flown | Cause |
|---|---:|---:|---|
| pod-on-base first mode, floor, Hz | 4.848 | 19.607 | adapter plate plies |
| pod-on-base first mode, nominal, Hz | 5.108 | 20.576 |  |
| pod-on-base first mode, ceiling, Hz | 5.685 | 24.418 | pad edge condition and E +10 % |
| floor / wing band top (rule: >= 2.0) | 0.639 | 2.586 | the separation rule |
| pod / pad motion at the wing band top (T) | 0.691 | 1.176 | 1 / |1 - r^2|, undamped |
| gimbal loop crossover ceiling, Hz | 0.970 | 3.921 | f_base / 5 |
| adapter plate plies, per pylon | 4.000 | 12.000 | lam.N_ADAPTER is the baseline |
| wing pad plies, per pylon | 4.000 | 8.000 | lam MAST_HP is the baseline |
| added laminate mass, both pylons, kg | 0.000 | 0.093 | to `mass` as a new row |

| Id | Requirement and acceptance |
|---|---|
| **R-STAB-LE-1** | Ground vibration test of the airframe with both pods on, at the stowed, working and nadir elevations: the pod-on-base first mode in 19.6-24.4 Hz at the governing pose (90 deg) and, whatever the number, >= 2.0 x the measured top of the wing's first-bending band (predicted 6.41-7.58 Hz, floor target 15.2 Hz); below that the gimbal base shall not fly. |
| **R-STAB-LE-2** | Rocking stiffness of the built base (plate, bolts, pad) measured at the pylon pad with the pod mass simulated: >= 481 N m/rad (predicted floor from the plate FE: pad simply supported, E -10%, plate x 0.95 for transverse shear, no preload or contact credit); the 12-ply plate / 8-ply pad coupons pass the laminate bending modulus within 10% of the model's. |
| **R-STAB-LE-3** | Flight record of the pad's three rates and three accelerations in measured turbulence (sigma_w from the airspeed and vertical-accel record): RMS within a factor of 2 of BASE_MOTION_SPEC (von Karman, L = 2,500 ft) scaled to the measured sigma (the table is linear in sigma; at the MIL-F-8785C Fig. 7 moderate sigma 3.16 m/s at 1,000 m AGL: vertical 2.95 m/s^2 RMS at the pad; at the parent's low-altitude 1.54 m/s: 1.44); outside that, the table is re-issued from the measurement, and the measured sigma against the Fig. 7 value is reported. |
| **R-STAB-LE-4** | The gimbal loop's crossover at or below 3.92 Hz (24.6 rad/s) = f_base floor / 5, and its structural notch placed on the measured pod-on-base mode; the loop and its budget are the integrator's (D7) and this figure is the airframe's only claim on them. |
| **R-STAB-LE-5** | No gimbal servo or controller resonance in the wing's line 6.4-7.6 Hz, where the pad sees, in moderate turbulence (Fig. 7 sigma 3.16 m/s), 1.92 m/s^2 RMS vertical and 3.11 deg/s roll rate on the DESIGN BASIS (von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit); 0.85 m/s^2 and 1.45 deg/s on the parent's Dryden convention (not the basis); 0.75 m/s^2 and 1.39 deg/s with the Sears factor 0.42 at k 0.76 (damping 0.16 of critical, aerodynamic share included). |
| **R-STAB-LE-6** | The pod-on-base first mode measured in the GVT (R-STAB-LE-1) shall keep at least 20% clear of the propeller's 1P, 2P and blade-pass (propeller 32x28.8 in 3-bl, 3 blades) at every steady rpm of the flight envelope (1,655-2,810 rpm; cruise 1,870 +/- 5 % per R-PROP-LE-3), or the dwell through any crossing is limited (no steady rpm inside the band) and the integrator isolates the gimbal. Predicted mode band 19.6-24.4 Hz, guard 15.7-29.3 Hz: 1P 27.6-46.8 Hz (in the mode band: none; inside the 20% guard: 1,655-1,758 rpm); 2P 55.2-93.7 Hz (in the mode band: none; inside the 20% guard: none); 3P (blade pass) 82.8-140.5 Hz (in the mode band: none; inside the 20% guard: none) (clearances computed, kept as information). Status: DEFERRED by owner to prototype tuning (2026-10-06) |
| **R-STAB-LE-7** | The wing pad's 8 plies (the parent's 4-ply pad plus the 4-ply stiffening plies) shall be CO-LAID: one laminate, one cure, in the block order of the ply table; this is what the adopted floor 19.61 Hz assumes (adoption floor 16.68 Hz = 1.10 x 15.16 Hz). A secondary-bonded doubler is not accepted on the drawing: with zero shear transfer through the bondline the floor is 12.78 Hz (-35%), which BREAKS the adoption floor and the separation line; with full transfer 21.02 Hz and with the ASSUMED 0.70 GPa / 0.20 mm bondline 20.98 Hz (gamma 0.98), but the bond's shear transfer is not inspectable after cure. Manufacturing (mfg) and the handover shall state 'co-laid, one cure' on the pad's ply table; any change to a bonded doubler is a concession that re-opens R-STAB-LE-1 and R-STAB-LE-2 with the bond's lap-shear stiffness measured on coupons (G_a / t_a >= 3.5 x 10^12 N/m^3) and the pad's rocking stiffness measured on the article. |

| Assumption | Replaced by |
|---|---|
| the wing pad is a 129.5 mm square plate (the parent's hardpoint side) of the pad laminate only, loaded at the four bolts, between simply supported (floor) and clamped (ceiling) edges | the true edge condition is between the two; the GVT (R-STAB-LE-1) and a pad rocking test (R-STAB-LE-2) decide |
| SKIN CREDIT: NOT CREDITED, QUANTIFIED. The parent's box skin at the pylon station (1 twill ply at 45 per face over a 2 mm core; the pad replaces the core and the faces stay, lam26e.mast_hardpoint) stacked over and under the 8-ply pad in the same FE, full composite action, raises the pad D11 1.57x and the floor from 19.607 to 22.422 Hz (+14.4%; the QA's estimate on the 8/8 pair was about +7 %). The adopted floor keeps no credit: the face-to-pad bond and the faces' edge continuity at the pad boundary are not verified | a margin in hand; the pad rocking test (R-STAB-LE-2) measures it |
| PLY BOND: the adopted floor assumes the pad CO-LAID (one laminate, one cure, block order), R-STAB-LE-7. Bonded brackets on the same FE, the parent's 4-ply pad plus a 4-ply doubler: zero shear transfer (D_base + D_doubler, own mid-planes) 12.78 Hz; full transfer (repeated-unit order, 0.20 mm bondline) 21.02 Hz; adhesive by the gamma method (slip modulus G_a / t_a, half-wave SIDE_PAD / 2) at G_a 0.70 GPa 20.98 Hz, at 0.07 GPa 20.65 Hz; adhesive class figures ASSUMED | co-laid on the ply table (R-STAB-LE-7); a bonded concession needs coupon lap-shear stiffness and the pad rocking test |
| the adapter plate is a 90 mm square with free outer edges, held rigid inside the spigot patch (+/-9 mm), loaded at the four bolts on the 60 mm square; bolts as axial springs of 4 x M5 stainless, the 16 mm x 1 mm 6061 spigot tube as the neck | stated geometry from lam; a test of the stack replaces it |
| plate and pad by a Bogner-Fox-Schmit Kirchhoff plate FE (full D, quarter model on the bolt square's symmetry lines, h 1.5 mm plate / 4 mm pad), a lower-bound model: no bolt preload or clamp-up, no plate-to-pad contact, point loads at the bolt centres; it omits transverse shear (about 5-9 % more compliance, not conservative), taken as SHEAR_KD = 0.95 on the plate's rocking stiffness | a stiffness test of the stack (R-STAB-LE-2) replaces it |
| laminate plies added as scaled-thickness sub-laminates of the QI unit (D proportional to thickness^3): laid in BLOCKS, each angle of the QI unit repeated n/4 times in a row (the QI unit is the twill [0,45,45,0]; 8 plies: [0,0,45,45,45,45,0,0], 12 plies: [0,0,0,45,45,45,45,45,45,0,0,0]), not as repeated units, which carry about 0.85x of that D; E scatter +/-10% (the parent's) | first-article coupons narrow it; the ply table of the adapter plate and the wing pad states the block order |
| adoption needs the FE floor (E -10%, pad simply supported, lowest pose) to clear the separation line by the design margin KD_MARGIN = 1.10 in frequency, which covers the transverse shear beyond SHEAR_KD and the wing-box local flexibility under the pad (not modelled) | the GVT (R-STAB-LE-1) and the stiffness test (R-STAB-LE-2) replace it |
| separation rule SEPARATION = 2.0 x the top of the wing's first-bending band (full set and masts off), transmissibility 1.33 at the band top | an engineering rule, not a standard; the integrator may ask for more |
| handover ratio 5: a gimbal loop crosses over at or below f_base / 5 | the same kind of rule as the airframe's f_struct / 5; the integrator's notch design can move it |
| gusts through the CLOSED loops of fcs at the EW fit's reference plant under both MIL-F-8785C forms, von Karman (L = 2,500 ft; w and v its form, p_g the rolling-gust form at L_w = 2,500 ft) and Dryden (the parent's L = 1,750 ft), gust penetration lag neglected; vertical gust through the wing's symmetric first bending mode by a quasi-steady strip (lift slope CL_alpha of the aircraft; gust coherent over the semi-span) | the antisymmetric bending and the torsion modes are not driven here; a flight record (R-STAB-LE-3) replaces it |
| DESIGN BASIS: von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (GUST_GOVERNING). The spec is a structural-dynamic environment with a wing line far above the integral-scale break, where von Karman's omega^-5/3 tail is the more correct and sits well above Dryden's omega^-2; the loads rules use von Karman alone (14 CFR 25.341(b), FAA AC 25.341-1). Sears (Liepmann |S(k)|^2 = 1/(1 + 2 pi k), k on the mode-shape-weighted semi-chord) is not credited because the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics also lowers; it is the lower bracket, and Liepmann is an approximation (exact Sears is about 6% higher in |S| at this k). Dryden (the parent's flying-qualities convention) is kept as a column. PRIMARY: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 App. A 4.9.2 p.804[678] both require von Karman where feasible, for consistency with the structural analyses; the handbook p.818[692] puts von Karman's advantage at content a decade or more above the integral-scale break (the wing line is about 1,400 in L omega/V on the 1,750 ft scale, 2,000 on the 2,500 ft one). The von Karman w spectrum is identical in both (1.339 L with L = 2,500 ft = 2.678 L_w with L_w = 1,250 ft); the Dryden column depends on the convention (DRYDEN_CONVENTIONS) | a flight record of the pad at the wing line (R-STAB-LE-3, R-STAB-LE-5) replaces it |
| independent lateral gust inputs (beta_g and p_g added in power, as the parent does), vertical gust independent of them | the parent's convention; the correlation is small at the wing line |
| lever arms from the CG to the pad in body axes (x forward, y right, z down) at the nominal CG; centripetal terms dropped | second order at rates of tens of mrad/s |
| sigma: the MIL-F-8785C medium/high-altitude model applies at the design height (1,000 m = 3,281 ft AGL, above its 2,000 ft floor), so the spec uses the Fig. 7 exceedance sigmas interpolated linearly between 1,750 and 3,750 ft: light / moderate / severe (P 1e-2 / 1e-3 / 1e-5) 2.220 / 3.159 / 6.624 m/s. MIL-F-8785C Fig. 7 p.49 ('Medium/High Altitude Only'; altitude axis in thousands of feet, MSL or AGL not stated by the document), table values as transcribed in JSBSim FGWinds.cpp (POE_Table, curves 3/4/6), linear in altitude; CONFIRMED against the primary figure digitized at 3,281 ft: about 7.0 / 10.0 / 22 ft/s (+/-0.5, +/-1 at 1e-5) against the package's 7.28 / 10.36 / 21.73 ft/s. The severity mapping light 1e-2, moderate 1e-3, severe 1e-5 is NOT in MIL-F-8785C (its Fig. 7 overlays separate simplified Light/Moderate/Severe curves, about 5 / 10 / 21 ft/s at low altitude); the mapping is the MathWorks Dryden/von Karman block documentation's, and MIL-HDBK-1797 Fig. 262 reads similarly (a reading of the figure, not a quotation). The parent's 0.1 x W20 set (W20 15 / 30 / 45 kt, Fig. 9 p.52) is the low-altitude model (para 3.7.3.4 p.53; below about 2,000 ft AGL, para 3.8.1 p.60; Fig. 10/11 scale lengths for 10 < h < 1,000 ft) and is reported alongside (rms_low_alt_sigma); whether Fig. 7's altitude is MSL or AGL is not stated, and the design height is taken as AGL | the flight record (R-STAB-LE-3); the table is linear in sigma |
| the coverage of the base-motion spec is the NOT COVERED list (NOT_COVERED): what the integrator must add from other sources | the integrator's environment specification |

### Listing

```
================================================================================================
FISCHER 26E-LE — LAYER 3 `stab`: THE GIMBAL MOUNTING BASE, AIRFRAME SIDE
================================================================================================

1. COMPLIANCE CHAIN OF ONE PYLON (rocking about the pad, N m/rad; pull-off, N/m)
  Pod 0.593 kg (masts 0.30 kg on 300 mm), pylon drop 120 mm, bolts 4 x M5 on 60 mm, adapter
  plate 90 mm square (free edges, rigid spigot patch +/-9 mm), wing pad 129.5 mm square (pad
  laminate only). D11 of a 4-ply QI unit 3.530 N m, D66 0.403 N m. Plate and pad by the BFS
  plate FE; plate rocking x SHEAR_KD 0.95.
  laminate                  k_plate  k_pad ss  k_pad cl   k_bolts  k_rot ss k_z ss kN/m strip/FE pl strip/FE pad
  baseline (4 / 4 plies)         39       136       278  4.99e+06        30        24.5        4.54         2.80
  flown (12 / 8 plies)         1047      1090      2222     2e+06       534       272.4        4.54         2.80
  The plate and the pad are the compliance; the spigot neck and the bolts are stiff by
  comparison. 'strip/FE' is the old beam-strip model over the plate FE (plate: without SHEAR_KD;
  pad: simply supported, the strip at 90 mm span): the strips overstate the stiffness and are a
  cross-check only. The FE is validated against the square-plate centre-load coefficients and
  its mesh convergence is checked in the selfcheck.

================================================================================================
2. THE POD ON ITS BASE — FIRST MODE AGAINST THE WING
================================================================================================
  Wing first bending 6.41-7.58 Hz over the full set and masts off, both skin fits (flutter, read
  live). Rule: base floor >= 2.0 x 7.58 = 15.2 Hz, so the pod sees at most 1.33x the pad's
  motion at the band top.
  case                    pose  floor Hz   nominal   ceiling  floor/wing  T at wing top
  baseline                   0      5.62      5.92      6.60        0.74           1.22
  baseline                  45      4.92      5.19      5.77        0.65           0.73
  baseline                  90      4.85      5.11      5.68        0.64           0.69
  flown                      0     22.67     23.79     28.32        2.99           1.13
  flown                     45     19.88     20.86     24.78        2.62           1.17
  flown                     90     19.61     20.58     24.42        2.59           1.18
  BASELINE (4/4 plies): floor 4.8 Hz at the 90 deg pose = 0.64 x the wing band top -> rule NOT
  MET.
  FLOWN (12/8 plies): floor 19.6, nominal 20.6, ceiling 24.4 Hz = 2.59 x -> rule MET.

================================================================================================
2b. THE WING PAD: SKIN CREDIT (NOT CREDITED) AND THE PLY BOND (R-STAB-LE-7)
================================================================================================
  pad case                                                          D11 N m   t mm   floor  nominal  ceiling vs adopted
  co-laid, 8 plies block order, one cure (ADOPTED)                   28.240  1.975   19.61    20.58    24.42      +0.0%
  co-laid + wing skin faces (1 ply [45] each side)                   44.465  2.469   22.42    23.50    26.19     +14.4%
  bonded 4 + 4, full shear transfer (bondline 0.20 mm)               32.475  2.175   21.02    22.04    25.24      +7.2%
  bonded 4 + 4, adhesive G 0.70 GPa / 0.20 mm (gamma 0.976, share    32.170  2.175   20.98    22.00    25.22      +7.0%
  bonded 4 + 4, adhesive G 0.07 GPa / 0.20 mm (gamma 0.805, share    29.728  2.175   20.65    21.66    24.97      +5.3%
  bonded 4 + 4, zero shear transfer (two plates)                      7.060  2.175   12.78    13.45    17.99     -34.8%
  Floors at 12/8 plies (E -10%, pad simply supported, lowest pose). Adoption floor 16.68 Hz,
  line 15.16 Hz. SKIN CREDIT, not credited, quantified: +14.4% (22.42 Hz). PLY BOND: the adopted
  floor assumes co-laid; the bonded zero-shear lower bound is 12.78 Hz, below the adoption floor
  AND the separation line: co-laid is a manufacturing requirement (R-STAB-LE-7).

================================================================================================
3. THE STIFFENED-LAMINATE VARIANT — mass and cost
================================================================================================
   plate  pad  floor Hz  nominal  ceiling  added g   rule
       4    4       4.8      5.1      5.7      0.0      -  
       4    8       5.4      5.7      6.0     47.2      -  
       4   12       5.5      5.8      6.1     94.3      -  
       4   16       5.5      5.8      6.1    141.5      -  
       8    4       8.5      9.0     11.7     22.8      -  
       8    8      13.5     14.2     15.7     69.9      -  
       8   12      14.6     15.4     16.4    117.1      -  
       8   16      14.9     15.7     16.6    164.3      -  
      12    4       9.6     10.1     14.2     45.6      -  
      12    8      19.6     20.6     24.4     92.7    met  <- flown
      12   12      23.7     24.9     27.3    139.9    met  
      12   16      25.2     26.4     28.1    187.0    met  
      16    4      10.0     10.5     15.1     68.3      -  
      16    8      23.0     24.1     30.2    115.5    met  
      16   12      30.6     32.0     36.2    162.7    met  
      16   16      34.0     35.4     38.3    209.8    met  
  Floors from the plate FE (E -10%, pad simply supported, lowest pose). 'met' needs the floor >=
  KD_MARGIN 1.1 x 15.2 = 16.7 Hz (the stated design margin on the FE); 'line' means the floor
  clears 15.2 Hz without the margin.
  The lightest pair that meets the rule with the margin: 12 plate plies, 8 pad plies; +92.7 g
  for the two pylons. ADOPTED as the flown base. Plate and pad both stiffen with the cube of the
  ply count; the softer link sets the floor.
  Cost over the baseline layup (parent's part functions and rates): 0.08 h, material 8.2-14.5
  EUR, labour 5-7 EUR, total 13-22 EUR per aircraft.

================================================================================================
4. TURBULENCE AT THE PYLON PAD (closed loop, per unit sigma then scaled)
================================================================================================
  Lever arms from the CG: -0.101 m forward, +1.501 m right, -0.092 m down. Sigma
  light/moderate/severe 2.220/3.159/6.624 m/s: MIL-F-8785C Fig. 7 (P 1e-2/1e-3/1e-5) at 1,000 m
  = 3,281 ft AGL (JSBSim transcription, confirmed against the primary figure within reading
  accuracy; severity mapping MathWorks'); the parent's low-altitude 0.1 x W20 set
  0.772/1.543/2.315 m/s (Fig. 7 is 2.88/2.05/2.86x it) is reported alongside. Rates and
  accelerations are RMS.
  channel (per m/s of sigma)          design cruise VK   Dryden 1.2 Vs, statio VK   Dryden
  roll rate at the pad                         1.35668  1.12375           1.30785  1.10514
  pitch rate at the pad                        0.61243  0.52569           0.60868  0.53134
  yaw rate at the pad                          1.61842  1.63373           1.89581  1.96628
  roll acceleration at the pad                 0.87219  0.41494           0.81083  0.38212
  pitch acceleration at the pad                0.05808  0.03382           0.05359  0.03103
  yaw acceleration at the pad                  0.05198  0.04598           0.05254  0.04878
  longitudinal acceleration at the             0.07820  0.06908           0.07901  0.07328
  lateral acceleration at the pad              0.15018  0.15211           0.16051  0.16560
  vertical acceleration at the pad             0.93428  0.55102           0.86566  0.51056
  of which the wing line, a_z                  0.60768  0.26755           0.56492  0.24588
  VK = von Karman, L = 2,500 ft (GOVERNING, the design basis); Dryden = the parent's L = 1,750
  ft.

================================================================================================
5. BASE-MOTION SPECIFICATION FOR THE INTEGRATOR (1-sigma RMS at the pad, the worse of the two points)
================================================================================================
  GOVERNING spectrum: von Karman, L = 2,500 ft, quasi-steady lift (14 CFR 25.341(b), AC
  25.341-1); the parent's Dryden in brackets, not the basis.
  channel                                                             light           moderate             severe
  roll rate at the pad, deg/s RMS                           3.0115 (2.4945)    4.2863 (3.5504)    8.9870 (7.4441)
  pitch rate at the pad, deg/s RMS                          1.3595 (1.1794)    1.9349 (1.6787)    4.0569 (3.5197)
  yaw rate at the pad, deg/s RMS                            4.2083 (4.3647)    5.9896 (6.2122)   12.5584 (13.0252)
  roll acceleration at the pad, rad/s^2 RMS                 1.9361 (0.9211)    2.7556 (1.3110)    5.7776 (2.7487)
  pitch acceleration at the pad, rad/s^2 RMS                0.1289 (0.0751)    0.1835 (0.1069)    0.3847 (0.2240)
  yaw acceleration at the pad, rad/s^2 RMS                  0.1166 (0.1083)    0.1660 (0.1541)    0.3480 (0.3232)
  longitudinal acceleration at the pad, m/s^2 RMS           0.1754 (0.1627)    0.2496 (0.2315)    0.5234 (0.4854)
  lateral acceleration at the pad, m/s^2 RMS                0.3563 (0.3676)    0.5071 (0.5232)    1.0633 (1.0970)
  vertical acceleration at the pad, m/s^2 RMS               2.0739 (1.2231)    2.9518 (1.7409)    6.1890 (3.6501)
  the same at the parent low-alt sigma                      0.7716    1.5432    2.3148  (sigma, m/s)
    roll rate at the pad, deg/s RMS                         1.0468    2.0936    3.1404
    pitch rate at the pad, deg/s RMS                        0.4726    0.9451    1.4177
    yaw rate at the pad, deg/s RMS                          1.4628    2.9256    4.3884
    roll acceleration at the pad, rad/s^2 RMS               0.6730    1.3460    2.0189
    pitch acceleration at the pad, rad/s^2 RMS              0.0448    0.0896    0.1344
    yaw acceleration at the pad, rad/s^2 RMS                0.0405    0.0811    0.1216
    longitudinal acceleration at the pad, m/s^2 RMS         0.0610    0.1219    0.1829
    lateral acceleration at the pad, m/s^2 RMS              0.1239    0.2477    0.3716
    vertical acceleration at the pad, m/s^2 RMS             0.7209    1.4418    2.1627
  Wing line 6.41-7.58 Hz (masts off, skin HI, damping 0.16; L omega/V 1420 on the Dryden L, 2028
  on the von Karman L, von Karman / Dryden PSD 4.84 at the mode; reduced frequency k 0.76 on the
  semi-chord 285 mm, Sears |S| 0.42). Vertical at the pad (light, moderate, severe), m/s^2 RMS:
    von Karman, quasi-steady (GOVERNING; in the spec)          1.349   1.920   4.025   roll rate deg/s  2.185  3.109  6.520
    Dryden, quasi-steady (parent's convention)                 0.594   0.845   1.772   roll rate deg/s  1.021  1.453  3.048
    von Karman x Sears (lower bracket)                         0.527   0.750   1.572   roll rate deg/s  0.977  1.391  2.916
  Band-limited at the pad, every input, 4.81-9.48 Hz (light, moderate, severe): a_z von Karman
  1.127/1.604/3.362 vs Dryden 0.535/0.761/1.596 m/s^2 (2.11x); roll rate 1.907/2.714/5.690 vs
  0.889/1.266/2.653 deg/s (2.14x).
  Dryden convention (the gap to von Karman depends on it; the governing von Karman is identical
  in MIL-F-8785C and MIL-HDBK-1797). Wing-line band RMS over von Karman, a_z / roll rate, light,
  moderate, severe; PSD ratio at the mode:
    Dryden per MIL-F-8785C / MathWorks (L_w = 1,750 ft; the parent's)  0.475/0.466 0.475/0.466 0.475/0.466  PSD 0.207
    Dryden per MIL-HDBK-1797 (L_w = 875 ft, 2 L_w form)                0.475/0.466 0.475/0.466 0.475/0.466  PSD 0.207
    8785C Dryden form at 875 ft (mixed, in neither document)           0.652/0.653 0.652/0.653 0.652/0.653  PSD 0.413
  Base: pod-on-base first mode 19.6-24.4 Hz (nominal 20.6). HANDOVER: a gimbal loop with a
  crossover at or below 3.92 Hz (24.6 rad/s) keeps 5x clear of the base mode; the pointing
  budget and the loop are the integrator's (D7).

================================================================================================
5b. PROPELLER ORDERS AGAINST THE POD-ON-BASE MODE (isolator-free)
================================================================================================
  Propeller 32x28.8 in 3-bl (3 blades); steady flight rpm 1,655-2,810 (cruise 1,870 +/- 5 %,
  R-PROP-LE-3); descent is power-off with the prop folded (the parent's glide), so spool-up and
  folding sweep every order transiently. Mode band 19.6-24.4 Hz, guard (+/-20%) 15.7-29.3 Hz.
  order               f Hz over envelope   margin lo/hi vs floor  worst clear  rpm in band / in guard
  1P                     27.6 -    46.8       +0.41 /    +1.39        +0.13  - / 1,655-1,758
  2P                     55.2 -    93.7       +1.81 /    +3.78        +1.26  - / -
  3P (blade pass)        82.8 -   140.5       +3.22 /    +6.17        +2.39  - / -
  point                                 kind    rpm      1P    clr      2P    clr      3P    clr
  cruise 1,500 m ISA                  cruise   1870    31.2  +0.28    62.3  +1.55    93.5  +2.83
  cruise + trim drag                  cruise   1894    31.6  +0.29    63.1  +1.59    94.7  +2.88
  cruise, end-of-mission pack         cruise   1870    31.2  +0.28    62.3  +1.55    93.5  +2.83
  cruise, cold ISA-45                 cruise   1702    28.4  +0.16    56.7  +1.32    85.1  +2.49
  cruise, hot day                     cruise   1948    32.5  +0.33    64.9  +1.66    97.4  +2.99
  cruise, hot-and-high 2,500 m        cruise   2098    35.0  +0.43    69.9  +1.86   104.9  +3.30
  cruise, mountain 2,500 m            cruise   1967    32.8  +0.34    65.6  +1.69    98.4  +3.03
  cruise, prop/loss band low          cruise   2005    33.4  +0.37    66.8  +1.74   100.3  +3.11
  cruise, prop/loss band high         cruise   1869    31.2  +0.28    62.3  +1.55    93.5  +2.83
  1.2 Vs at the station, ISA            slow   1818    30.3  +0.24    60.6  +1.48    90.9  +2.72
  1.2 Vs at the station, ISA-45         slow   1655    27.6  +0.13    55.2  +1.26    82.8  +2.39
  climb WOT 500 m ISA                  climb   2402    40.0  +0.64    80.1  +2.28   120.1  +3.92
  climb WOT 1,000 m ISA                climb   2460    41.0  +0.68    82.0  +2.36   123.0  +4.04
  climb WOT 1,500 m ISA                climb   2520    42.0  +0.72    84.0  +2.44   126.0  +4.16
  climb WOT 1,500 m ISA+35             climb   2673    44.5  +0.82    89.1  +2.65   133.6  +4.47
  climb WOT 2,500 m ISA+35             climb   2810    46.8  +0.92    93.7  +2.84   140.5  +4.75
  climb WOT 500 m ISA-45               climb   2204    36.7  +0.50    73.5  +2.01   110.2  +3.51
  climb WOT 1,000 m ISA-45             climb   2255    37.6  +0.54    75.2  +2.08   112.7  +3.62
  climb WOT 1,500 m ISA-45             climb   2307    38.5  +0.57    76.9  +2.15   115.4  +3.72
  climb WOT 1,500 m ISA, mountain      climb   2520    42.0  +0.72    84.0  +2.44   126.0  +4.16
  climb WOT 2,500 m ISA, mountain      climb   2646    44.1  +0.81    88.2  +2.61   132.3  +4.42
  rail exit, corner                   launch   2649    44.2  +0.81    88.3  +2.62   132.5  +4.42
  rail exit, design field             launch   2380    39.7  +0.62    79.3  +2.25   119.0  +3.87
  rail exit, sea level                launch   2325    38.7  +0.59    77.5  +2.17   116.2  +3.76
  static WOT, sea level               launch   2515    41.9  +0.72    83.8  +2.43   125.8  +4.15
  'clr' = signed clearance to the nearer edge of the mode band over that edge (negative: inside
  the band). R-STAB-LE-6: DEFERRED by owner to prototype tuning (2026-10-06); the guard
  intrusions above (cruise, cold ISA-45, 1.2 Vs at the station, ISA-45) are kept as information.

================================================================================================
6. DELTA — baseline layup against the flown base
================================================================================================
  quantity                                       baseline      flown     delta   cause
  pod-on-base first mode, floor, Hz                 4.848     19.607   +14.759   adapter plate plies
  pod-on-base first mode, nominal, Hz               5.108     20.576   +15.468   
  pod-on-base first mode, ceiling, Hz               5.685     24.418   +18.734   pad edge condition and E +10 %
  floor / wing band top (rule: >= 2.0)              0.639      2.586    +1.947   the separation rule
  pod / pad motion at the wing band top (T)         0.691      1.176    +0.484   1 / |1 - r^2|, undamped
  gimbal loop crossover ceiling, Hz                 0.970      3.921    +2.952   f_base / 5
  adapter plate plies, per pylon                    4.000     12.000    +8.000   lam.N_ADAPTER is the baseline
  wing pad plies, per pylon                         4.000      8.000    +4.000   lam MAST_HP is the baseline
  added laminate mass, both pylons, kg              0.000      0.093    +0.093   to `mass` as a new row

================================================================================================
REQUIREMENTS ISSUED BY THIS MODULE (R-STAB-LE-n) — each with its acceptance number
================================================================================================
  R-STAB-LE-1   Ground vibration test of the airframe with both pods on, at the stowed, working
               and nadir elevations: the pod-on-base first mode in 19.6-24.4 Hz at the governing
               pose (90 deg) and, whatever the number, >= 2.0 x the measured top of the wing's
               first-bending band (predicted 6.41-7.58 Hz, floor target 15.2 Hz); below that the
               gimbal base shall not fly.
  R-STAB-LE-2   Rocking stiffness of the built base (plate, bolts, pad) measured at the pylon
               pad with the pod mass simulated: >= 481 N m/rad (predicted floor from the plate
               FE: pad simply supported, E -10%, plate x 0.95 for transverse shear, no preload
               or contact credit); the 12-ply plate / 8-ply pad coupons pass the laminate
               bending modulus within 10% of the model's.
  R-STAB-LE-3   Flight record of the pad's three rates and three accelerations in measured
               turbulence (sigma_w from the airspeed and vertical-accel record): RMS within a
               factor of 2 of BASE_MOTION_SPEC (von Karman, L = 2,500 ft) scaled to the measured
               sigma (the table is linear in sigma; at the MIL-F-8785C Fig. 7 moderate sigma
               3.16 m/s at 1,000 m AGL: vertical 2.95 m/s^2 RMS at the pad; at the parent's
               low-altitude 1.54 m/s: 1.44); outside that, the table is re-issued from the
               measurement, and the measured sigma against the Fig. 7 value is reported.
  R-STAB-LE-4   The gimbal loop's crossover at or below 3.92 Hz (24.6 rad/s) = f_base floor / 5,
               and its structural notch placed on the measured pod-on-base mode; the loop and
               its budget are the integrator's (D7) and this figure is the airframe's only claim
               on them.
  R-STAB-LE-5   No gimbal servo or controller resonance in the wing's line 6.4-7.6 Hz, where the
               pad sees, in moderate turbulence (Fig. 7 sigma 3.16 m/s), 1.92 m/s^2 RMS vertical
               and 3.11 deg/s roll rate on the DESIGN BASIS (von Karman, L = 2,500 ft,
               quasi-steady lift, no Sears credit); 0.85 m/s^2 and 1.45 deg/s on the parent's
               Dryden convention (not the basis); 0.75 m/s^2 and 1.39 deg/s with the Sears
               factor 0.42 at k 0.76 (damping 0.16 of critical, aerodynamic share included).
  R-STAB-LE-6   The pod-on-base first mode measured in the GVT (R-STAB-LE-1) shall keep at least
               20% clear of the propeller's 1P, 2P and blade-pass (propeller 32x28.8 in 3-bl, 3
               blades) at every steady rpm of the flight envelope (1,655-2,810 rpm; cruise 1,870
               +/- 5 % per R-PROP-LE-3), or the dwell through any crossing is limited (no steady
               rpm inside the band) and the integrator isolates the gimbal. Predicted mode band
               19.6-24.4 Hz, guard 15.7-29.3 Hz: 1P 27.6-46.8 Hz (in the mode band: none; inside
               the 20% guard: 1,655-1,758 rpm); 2P 55.2-93.7 Hz (in the mode band: none; inside
               the 20% guard: none); 3P (blade pass) 82.8-140.5 Hz (in the mode band: none;
               inside the 20% guard: none) (clearances computed, kept as information). Status:
               DEFERRED by owner to prototype tuning (2026-10-06)
  R-STAB-LE-7   The wing pad's 8 plies (the parent's 4-ply pad plus the 4-ply stiffening plies)
               shall be CO-LAID: one laminate, one cure, in the block order of the ply table;
               this is what the adopted floor 19.61 Hz assumes (adoption floor 16.68 Hz = 1.10 x
               15.16 Hz). A secondary-bonded doubler is not accepted on the drawing: with zero
               shear transfer through the bondline the floor is 12.78 Hz (-35%), which BREAKS
               the adoption floor and the separation line; with full transfer 21.02 Hz and with
               the ASSUMED 0.70 GPa / 0.20 mm bondline 20.98 Hz (gamma 0.98), but the bond's
               shear transfer is not inspectable after cure. Manufacturing (mfg) and the
               handover shall state 'co-laid, one cure' on the pad's ply table; any change to a
               bonded doubler is a concession that re-opens R-STAB-LE-1 and R-STAB-LE-2 with the
               bond's lap-shear stiffness measured on coupons (G_a / t_a >= 3.5 x 10^12 N/m^3)
               and the pad's rocking stiffness measured on the article.

  selfcheck: 250 assertions passed.

================================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
================================================================================================
  * the wing pad is a 129.5 mm square plate (the parent's hardpoint side) of the pad laminate
  only, loaded at the four bolts, between simply supported (floor) and clamped (ceiling) edges
      the true edge condition is between the two; the GVT (R-STAB-LE-1) and a pad rocking test
      (R-STAB-LE-2) decide
  * SKIN CREDIT: NOT CREDITED, QUANTIFIED. The parent's box skin at the pylon station (1 twill
  ply at 45 per face over a 2 mm core; the pad replaces the core and the faces stay,
  lam26e.mast_hardpoint) stacked over and under the 8-ply pad in the same FE, full composite
  action, raises the pad D11 1.57x and the floor from 19.607 to 22.422 Hz (+14.4%; the QA's
  estimate on the 8/8 pair was about +7 %). The adopted floor keeps no credit: the face-to-pad
  bond and the faces' edge continuity at the pad boundary are not verified
      a margin in hand; the pad rocking test (R-STAB-LE-2) measures it
  * PLY BOND: the adopted floor assumes the pad CO-LAID (one laminate, one cure, block order),
  R-STAB-LE-7. Bonded brackets on the same FE, the parent's 4-ply pad plus a 4-ply doubler: zero
  shear transfer (D_base + D_doubler, own mid-planes) 12.78 Hz; full transfer (repeated-unit
  order, 0.20 mm bondline) 21.02 Hz; adhesive by the gamma method (slip modulus G_a / t_a,
  half-wave SIDE_PAD / 2) at G_a 0.70 GPa 20.98 Hz, at 0.07 GPa 20.65 Hz; adhesive class figures
  ASSUMED
      co-laid on the ply table (R-STAB-LE-7); a bonded concession needs coupon lap-shear
      stiffness and the pad rocking test
  * the adapter plate is a 90 mm square with free outer edges, held rigid inside the spigot
  patch (+/-9 mm), loaded at the four bolts on the 60 mm square; bolts as axial springs of 4 x
  M5 stainless, the 16 mm x 1 mm 6061 spigot tube as the neck
      stated geometry from lam; a test of the stack replaces it
  * plate and pad by a Bogner-Fox-Schmit Kirchhoff plate FE (full D, quarter model on the bolt
  square's symmetry lines, h 1.5 mm plate / 4 mm pad), a lower-bound model: no bolt preload or
  clamp-up, no plate-to-pad contact, point loads at the bolt centres; it omits transverse shear
  (about 5-9 % more compliance, not conservative), taken as SHEAR_KD = 0.95 on the plate's
  rocking stiffness
      a stiffness test of the stack (R-STAB-LE-2) replaces it
  * laminate plies added as scaled-thickness sub-laminates of the QI unit (D proportional to
  thickness^3): laid in BLOCKS, each angle of the QI unit repeated n/4 times in a row (the QI
  unit is the twill [0,45,45,0]; 8 plies: [0,0,45,45,45,45,0,0], 12 plies:
  [0,0,0,45,45,45,45,45,45,0,0,0]), not as repeated units, which carry about 0.85x of that D; E
  scatter +/-10% (the parent's)
      first-article coupons narrow it; the ply table of the adapter plate and the wing pad
      states the block order
  * adoption needs the FE floor (E -10%, pad simply supported, lowest pose) to clear the
  separation line by the design margin KD_MARGIN = 1.10 in frequency, which covers the
  transverse shear beyond SHEAR_KD and the wing-box local flexibility under the pad (not
  modelled)
      the GVT (R-STAB-LE-1) and the stiffness test (R-STAB-LE-2) replace it
  * separation rule SEPARATION = 2.0 x the top of the wing's first-bending band (full set and
  masts off), transmissibility 1.33 at the band top
      an engineering rule, not a standard; the integrator may ask for more
  * handover ratio 5: a gimbal loop crosses over at or below f_base / 5
      the same kind of rule as the airframe's f_struct / 5; the integrator's notch design can
      move it
  * gusts through the CLOSED loops of fcs at the EW fit's reference plant under both MIL-F-8785C
  forms, von Karman (L = 2,500 ft; w and v its form, p_g the rolling-gust form at L_w = 2,500
  ft) and Dryden (the parent's L = 1,750 ft), gust penetration lag neglected; vertical gust
  through the wing's symmetric first bending mode by a quasi-steady strip (lift slope CL_alpha
  of the aircraft; gust coherent over the semi-span)
      the antisymmetric bending and the torsion modes are not driven here; a flight record
      (R-STAB-LE-3) replaces it
  * DESIGN BASIS: von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (GUST_GOVERNING).
  The spec is a structural-dynamic environment with a wing line far above the integral-scale
  break, where von Karman's omega^-5/3 tail is the more correct and sits well above Dryden's
  omega^-2; the loads rules use von Karman alone (14 CFR 25.341(b), FAA AC 25.341-1). Sears
  (Liepmann |S(k)|^2 = 1/(1 + 2 pi k), k on the mode-shape-weighted semi-chord) is not credited
  because the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics
  also lowers; it is the lower bracket, and Liepmann is an approximation (exact Sears is about
  6% higher in |S| at this k). Dryden (the parent's flying-qualities convention) is kept as a
  column. PRIMARY: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 App. A 4.9.2 p.804[678] both
  require von Karman where feasible, for consistency with the structural analyses; the handbook
  p.818[692] puts von Karman's advantage at content a decade or more above the integral-scale
  break (the wing line is about 1,400 in L omega/V on the 1,750 ft scale, 2,000 on the 2,500 ft
  one). The von Karman w spectrum is identical in both (1.339 L with L = 2,500 ft = 2.678 L_w
  with L_w = 1,250 ft); the Dryden column depends on the convention (DRYDEN_CONVENTIONS)
      a flight record of the pad at the wing line (R-STAB-LE-3, R-STAB-LE-5) replaces it
  * independent lateral gust inputs (beta_g and p_g added in power, as the parent does),
  vertical gust independent of them
      the parent's convention; the correlation is small at the wing line
  * lever arms from the CG to the pad in body axes (x forward, y right, z down) at the nominal
  CG; centripetal terms dropped
      second order at rates of tens of mrad/s
  * sigma: the MIL-F-8785C medium/high-altitude model applies at the design height (1,000 m =
  3,281 ft AGL, above its 2,000 ft floor), so the spec uses the Fig. 7 exceedance sigmas
  interpolated linearly between 1,750 and 3,750 ft: light / moderate / severe (P 1e-2 / 1e-3 /
  1e-5) 2.220 / 3.159 / 6.624 m/s. MIL-F-8785C Fig. 7 p.49 ('Medium/High Altitude Only';
  altitude axis in thousands of feet, MSL or AGL not stated by the document), table values as
  transcribed in JSBSim FGWinds.cpp (POE_Table, curves 3/4/6), linear in altitude; CONFIRMED
  against the primary figure digitized at 3,281 ft: about 7.0 / 10.0 / 22 ft/s (+/-0.5, +/-1 at
  1e-5) against the package's 7.28 / 10.36 / 21.73 ft/s. The severity mapping light 1e-2,
  moderate 1e-3, severe 1e-5 is NOT in MIL-F-8785C (its Fig. 7 overlays separate simplified
  Light/Moderate/Severe curves, about 5 / 10 / 21 ft/s at low altitude); the mapping is the
  MathWorks Dryden/von Karman block documentation's, and MIL-HDBK-1797 Fig. 262 reads similarly
  (a reading of the figure, not a quotation). The parent's 0.1 x W20 set (W20 15 / 30 / 45 kt,
  Fig. 9 p.52) is the low-altitude model (para 3.7.3.4 p.53; below about 2,000 ft AGL, para
  3.8.1 p.60; Fig. 10/11 scale lengths for 10 < h < 1,000 ft) and is reported alongside
  (rms_low_alt_sigma); whether Fig. 7's altitude is MSL or AGL is not stated, and the design
  height is taken as AGL
      the flight record (R-STAB-LE-3); the table is linear in sigma
  * the coverage of the base-motion spec is the NOT COVERED list (NOT_COVERED): what the
  integrator must add from other sources
      the integrator's environment specification

================================================================================================
NOT COVERED BY THE BASE-MOTION SPEC: the integrator adds these
================================================================================================
  - propeller 1P, 2P, blade pass and their harmonics (only the clearance of the base mode to
  them is checked, prop_order_clearance and R-STAB-LE-6; no forcing amplitude is computed)
  - motor torque ripple, the motor electrical frequency and the ESC PWM; for a propeller
  aircraft the integrator takes a sine-on-random environment of the MIL-STD-810H Method 514.8
  Annex D Category 13 (propeller aircraft) kind
  - broadband aerodynamic excitation of the pod and the pylon wake
  - the catapult launch pulse and the landing (parachute and airbag) shock: layer 2's design g,
  not this table
  - discrete gusts (1-cosine steps) and the gust penetration lag along the span and fuselage
  - steady orbit and manoeuvre rates: a 20 deg bank orbit at 17.9 m/s (radius 90 m) turns at
  11.4 deg/s (10.7 deg/s body yaw, 3.9 deg/s body pitch), a bias under the RMS table.
  Ground-fixed, in wind, its bank swings every lap (ORBIT_RATE_ROWS): 0 m/s bank 20.0-20.0 deg,
  roll rate 0.0 deg/s peak / 0.0 RMS, lap 32 s; 5 m/s bank 10.7-30.8 deg, roll rate 2.2 deg/s
  peak / 1.4 RMS, lap 33 s; 10 m/s bank 4.1-41.5 deg, roll rate 4.9 deg/s peak / 2.6 RMS, lap 38
  s. On the planned RACETRACK hold these rates occur only in the two 16 s turns per lap; the
  legs are wings-level
  - the gimbal's own reaction torque on the base when it slews
  - the antisymmetric wing bending and the wing torsion modes (only the symmetric first bending
  is driven)
  - the pitch and yaw rotary gusts q_g and r_g of MIL-F-8785C (the model applies w_g, beta_g and
  p_g only), and u_g (not applied)
  - transport and ground-handling vibration
  - accelerations are INERTIAL, not specific force: an IMU on the pad reads an extra -g phi on
  the lateral and +g theta on the longitudinal axis
  - every number is a 1-sigma RMS per channel, at the flight point that governs that channel
  (governing_point differs by channel); the wing-line terms combine with the rest in quadrature

================================================================================================
NOT IN THIS MODULE — the next ones
================================================================================================
  - the gimbal loop, its crossover below the handover figure and the pointing budget (the
  integrator's, D7)
  - the roll-loop ceiling on the frozen wing and boom modes (sys, fcs)
  - the added laminate mass and cost in the statement (mass, mfg)
  - a fatigue or random-vibration qualification of the pylon base
```

*Rights: invented by Jan Fischer; all rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary, all rights reserved. / Права: винахідник Ян Фішер; усі права належать Fischer Ventures EOOD, Болгарія (власник: Ян Фішер). Пропрієтарно, усі права захищено.*
