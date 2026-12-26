<a id="fischer26e-sora"></a>
<!-- page: /chapters/fischer26e-sora.html | slug: fischer26e-sora -->

```yaml
id: "F.E-SORA"
title: Fischer 26E — The safety case: SORA 2.5 ground and air risk
cluster: FISCHER26
source: /chapters/fischer26e-sora.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-SYS", "F.E-REC", "F.E-FTP"]
related: ["F.E-MODES", "F.E-NAV", "F.E-GCS"]
influences: []
status: reference
trl: 2
owner: "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved."
```

## Fischer 26E — The safety case: SORA 2.5 ground and air risk

*Source page:* `/chapters/fischer26e-sora.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-SORA
*Owner:* Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
*Summary:* JARUS SORA 2.5 run on the aircraft as defined: the 8 m dimension column (span 6.86 m, dive speed inside the 75 m/s cap), the intrinsic ground risk per population row, the canopy as M2, the initial air risk class per airspace environment, and the SAIL for the flight-test programme and a rural overwatch sortie. Tables CITED; densities and claimed robustness ASSUMED; OSO levels not transcribed. Computed by `fischer26e_sora.py`; this page is generated from it.

> **KEY TAKEAWAY:** The flight-test programme on a controlled ground area is SAIL I inside segregated airspace and SAIL IV without it: above 500 ft AGL in class G the initial ARC is c, and that, not the ground, sets the SAIL. A rural overwatch sortie (< 50 /km2) with the canopy demonstrated is GRC 4, ARC-c, SAIL IV. The package offers no detect-and-avoid, so airspace segregation is the only air-risk lever it has (R-SORA-3). The theatre sortie is outside civil SORA and is not assessed.

### The determinations

| operation | density row | iGRC | credit | GRC | ARC | SAIL |
|---|---|---|---|---|---|---|
| flight test, controlled ground area, segregated airspace (TRA/TSA) | controlled ground area | 2 | +0 | 2 | a | I |
| flight test, controlled ground area, no segregation, rural class G | controlled ground area | 2 | +0 | 2 | c | IV |
| overwatch sortie, rural < 50 /km2, class G, canopy demonstrated | < 50 /km2 | 5 | -1 | 4 | c | IV |
| overwatch sortie, rural < 500 /km2, class G, canopy demonstrated | < 500 /km2 | 6 | -1 | 5 | c | IV |

### OSO evidence index (titles CITED; required levels per SAIL to be read from the SORA 2.5 main body)

| OSO | title | what the package holds |
|---|---|---|
| #01 | operator is competent and/or proven | - |
| #02 | UAS manufactured by competent and/or proven entity | - |
| #03 | UAS maintained by competent and/or proven entity | - |
| #04 | UAS developed to authority-recognised design standards | LAYER3-SPEC, provable_claims, test_26e (no authority-recognised standard adopted) |
| #05 | UAS designed considering system safety and reliability | sys LAMBDA_CAT 3.7e-03/FH class figures; modes failsafe matrix |
| #06 | C3 link characteristics appropriate for the operation | sys C2 budget, aj J/S, icd DATA_LINKS |
| #07 | inspection of the UAS to ensure consistency to the ConOps | mfg ATP (61 lines), 26E-QA-PLAN |
| #08 | operational procedures defined, validated, adhered to (technical) | 26E-OPERATING-MANUAL, modes STATES |
| #09 | remote crew trained and current, abnormal/emergency (technical) | - |
| #10 | safe recovery from technical issue | modes FAILSAFES, rec canopy on every flight |
| #11 | procedures to handle deterioration of external systems | nav GNSS-denied design case, modes link-loss rows |
| #12 | UAS designed to manage deterioration of external systems | nav EKF source sets, hard dependency audit |
| #13 | external services adequate to the operation | nav R-NAV-8 (Starlink terms open) |
| #14 | operational procedures (human error) | 26E-OPERATING-MANUAL |
| #15 | remote crew trained (human error) | - |
| #16 | multi-crew coordination | gcs SEATS |
| #17 | remote crew fit to operate | - |
| #18 | automatic protection of the flight envelope from human error | modes fence, ardu parameter set |
| #19 | safe recovery from human error | modes RECOVER NOW / DEPLOY NOW |
| #20 | human-factors evaluation of the HMI | - |
| #21 | operational procedures (adverse conditions) | env, wind, ops limits in the manual |
| #22 | crew trained to identify and avoid critical environmental conditions | - |
| #23 | environmental conditions defined, measurable, adhered to | manual limits table |
| #24 | UAS designed and qualified for adverse environmental conditions | env (cold, hot, icing not cleared) |

### Requirements

- **R-SORA-1** [programme] The flight-test programme shall be flown on a controlled ground area inside segregated airspace: SAIL I against SAIL IV without segregation (ARC-c above 500 ft in class G).
- **R-SORA-2** [programme] Claim M2 at 'medium' only after the 2302 qualification drops of ftp and a failure-mode analysis of the canopy sequence; until then the final GRC carries no canopy credit.
- **R-SORA-3** [programme] An overwatch sortie over rural ground at 3,200 m AGL in class G is ARC-c and SAIL IV even at < 50 /km2: the air risk, not the ground risk, sets the SAIL; strategic airspace mitigation (segregation) is the only lever the package offers (no detect-and-avoid is specified).
- **R-SORA-4** [programme] Read the OSO robustness levels for the resulting SAIL from the SORA 2.5 main body and map each to the evidence index of section 5; the package does not assert compliance with any OSO.
- **R-SORA-5** [programme] The catastrophic rate of 3.7e-03/FH (sys, class figures) against a 1e-6 objective is independent of SORA and remains open (R-SYS-11).

### Assumptions (not derived or cited)

- population densities of the three operations: placeholders for the real density map of the test range and theatre
- SIGMA_STATION 0.690 for the TAS cap check: ISA density ratio at the station height
- M2 robustness 'medium' after ftp: the operator must still show the demonstration to the authority
- class G above the test range: airspace classification to be confirmed with the AIP

### Listing
```
FISCHER 26E — LAYER 3 `sora`: THE SAFETY CASE, SORA 2.5 (revision 13)

============================================================================================
0. SUMMARY — SORA 2.5 on the aircraft as defined
============================================================================================
  max dimension 6.86 m -> 8 m column (speed cap 75 m/s; V_D 24.1 m/s EAS = 29.0 m/s TAS at station: inside the cap)
  flight test, controlled ground area, segregated airspace (TRA/TSA)
      iGRC 2 (controlled ground area), credit +0 (M2 none) -> GRC 2; ARC-a -> SAIL I
  flight test, controlled ground area, no segregation, rural class G
      iGRC 2 (controlled ground area), credit +0 (M2 none) -> GRC 2; ARC-c -> SAIL IV
  overwatch sortie, rural < 50 /km2, class G, canopy demonstrated
      iGRC 5 (< 50 /km2), credit -1 (M2 medium) -> GRC 4; ARC-c -> SAIL IV
  overwatch sortie, rural < 500 /km2, class G, canopy demonstrated
      iGRC 6 (< 500 /km2), credit -1 (M2 medium) -> GRC 5; ARC-c -> SAIL IV

============================================================================================
1. THE iGRC TABLE (CITED)
============================================================================================
                                1 m      3 m      8 m     20 m     40 m
  controlled ground area          1        1        2        3        3
  < 5 /km2                        2        3        4        5        6
  < 50 /km2                       3        4        5        6        7
  < 500 /km2                      4        5        6        7        8
  < 5,000 /km2                    5        6        7        8        9
  < 50,000 /km2                   6        7        8        9       10
  > 50,000 /km2                   7        8        -        -        -

============================================================================================
2. MITIGATIONS
============================================================================================
  M2 (canopy, 5.0 m/s sink, airbag): none now, medium after 2302 qualification drops; M1(A/B/C) not claimed

============================================================================================
3. AIR RISK (CITED AEC table) — station height 10499 ft AGL
============================================================================================
  ARC-a  atypical / segregated airspace
  ARC-b  > FL600
  ARC-d  airport/heliport environment, class B/C/D
  ARC-c  airport/heliport environment, class E/F/G
  ARC-d  > 500 ft AGL, Mode-S veil / TMZ
  ARC-d  > 500 ft AGL, controlled airspace
  ARC-c  > 500 ft AGL, uncontrolled, urban
  ARC-c  > 500 ft AGL, uncontrolled, rural
  ARC-c  < 500 ft AGL, controlled airspace
  ARC-c  < 500 ft AGL, uncontrolled, urban
  ARC-b  < 500 ft AGL, uncontrolled, rural

============================================================================================
4. SAIL TABLE (CITED)
============================================================================================
  GRC 1: ARC-a I  ARC-b II  ARC-c IV  ARC-d VI
  GRC 2: ARC-a I  ARC-b II  ARC-c IV  ARC-d VI
  GRC 3: ARC-a II  ARC-b II  ARC-c IV  ARC-d VI
  GRC 4: ARC-a III  ARC-b III  ARC-c IV  ARC-d VI
  GRC 5: ARC-a IV  ARC-b IV  ARC-c IV  ARC-d VI
  GRC 6: ARC-a V  ARC-b V  ARC-c V  ARC-d VI
  GRC 7: ARC-a VI  ARC-b VI  ARC-c VI  ARC-d VI

============================================================================================
5. OSO EVIDENCE INDEX (titles CITED; levels per SAIL not transcribed)
============================================================================================
  OSO#01 operator is competent and/or proven                                -
  OSO#02 UAS manufactured by competent and/or proven entity                 -
  OSO#03 UAS maintained by competent and/or proven entity                   -
  OSO#04 UAS developed to authority-recognised design standards             LAYER3-SPEC, provable_claims, test_26e (no authority-recognised standard adopted)
  OSO#05 UAS designed considering system safety and reliability             sys LAMBDA_CAT 3.7e-03/FH class figures; modes failsafe matrix
  OSO#06 C3 link characteristics appropriate for the operation              sys C2 budget, aj J/S, icd DATA_LINKS
  OSO#07 inspection of the UAS to ensure consistency to the ConOps          mfg ATP (61 lines), 26E-QA-PLAN
  OSO#08 operational procedures defined, validated, adhered to (technical)  26E-OPERATING-MANUAL, modes STATES
  OSO#09 remote crew trained and current, abnormal/emergency (technical)    -
  OSO#10 safe recovery from technical issue                                 modes FAILSAFES, rec canopy on every flight
  OSO#11 procedures to handle deterioration of external systems             nav GNSS-denied design case, modes link-loss rows
  OSO#12 UAS designed to manage deterioration of external systems           nav EKF source sets, hard dependency audit
  OSO#13 external services adequate to the operation                        nav R-NAV-8 (Starlink terms open)
  OSO#14 operational procedures (human error)                               26E-OPERATING-MANUAL
  OSO#15 remote crew trained (human error)                                  -
  OSO#16 multi-crew coordination                                            gcs SEATS
  OSO#17 remote crew fit to operate                                         -
  OSO#18 automatic protection of the flight envelope from human error       modes fence, ardu parameter set
  OSO#19 safe recovery from human error                                     modes RECOVER NOW / DEPLOY NOW
  OSO#20 human-factors evaluation of the HMI                                -
  OSO#21 operational procedures (adverse conditions)                        env, wind, ops limits in the manual
  OSO#22 crew trained to identify and avoid critical environmental conditions -
  OSO#23 environmental conditions defined, measurable, adhered to           manual limits table
  OSO#24 UAS designed and qualified for adverse environmental conditions    env (cold, hot, icing not cleared)
  Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

============================================================================================
REQUIREMENTS
============================================================================================
  R-SORA-1 [programme] The flight-test programme shall be flown on a controlled ground area inside segregated airspace: SAIL I against SAIL IV without segregation (ARC-c above 500 ft in class G).
  R-SORA-2 [programme] Claim M2 at 'medium' only after the 2302 qualification drops of ftp and a failure-mode analysis of the canopy sequence; until then the final GRC carries no canopy credit.
  R-SORA-3 [programme] An overwatch sortie over rural ground at 3,200 m AGL in class G is ARC-c and SAIL IV even at < 50 /km2: the air risk, not the ground risk, sets the SAIL; strategic airspace mitigation (segregation) is the only lever the package offers (no detect-and-avoid is specified).
  R-SORA-4 [programme] Read the OSO robustness levels for the resulting SAIL from the SORA 2.5 main body and map each to the evidence index of section 5; the package does not assert compliance with any OSO.
  R-SORA-5 [programme] The catastrophic rate of 3.7e-03/FH (sys, class figures) against a 1e-6 objective is independent of SORA and remains open (R-SYS-11).

  selfcheck: 10 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * population densities of the three operations
      placeholders for the real density map of the test range and theatre
  * SIGMA_STATION 0.690 for the TAS cap check
      ISA density ratio at the station height
  * M2 robustness 'medium' after ftp
      the operator must still show the demonstration to the authority
  * class G above the test range
      airspace classification to be confirmed with the AIP

```
