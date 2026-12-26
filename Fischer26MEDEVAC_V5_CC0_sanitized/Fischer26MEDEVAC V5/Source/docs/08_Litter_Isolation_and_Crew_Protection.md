Fischer26MEDEVAC V5 casevac UGV  
**RIGHTS OWNER:** Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.  
**INVENTOR AND DESIGNER:** Jan Fischer.  
All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.

---

# Fischer26MEDEVAC - Litter Isolation and Crew Protection

| Field | Value |
|---|---|
| Document | FM-DOC-08 |
| Revision | V5 final (re-baseline): the litter values depend on the 115 kg sprung mass per litter, the 95 kg casualty and the 20 g / 10 g mount case, which did not change; the hull bounce frequency of the re-sized vehicle (1.623 Hz, gross 4638 kg) is re-rendered (section 9 item 8). V4: retention straps 5 kN -> 6.5 kN, section 5 |
| Date | 2026-11-05 |
| Source of numbers | `model/spec.json` (`model/calc.py`) and `model/structural.json` (`model/structural.py`) |
| Status | Draft for internal review. No occupant criterion is verified. |

## 1 Scope

This document defines the mounting of the two stacked NATO litters inside the capsule: wire-rope isolator selection, vibration transmissibility at the hull bounce frequency and at track input, litter retention straps, head and neck restraint, and the occupant-protection position for a supine casualty. There is no crew; "crew protection" here means casualty protection, since the vehicle is unmanned.

## 2 Litter installation

Two NATO litters (2290 x 560 mm) are stacked on the right side of the capsule in the 2500 x 900 x 1000 mm cell, each on four wire-rope isolators (one per corner) between the litter rail and a welded stud frame on the capsule floor and wall. Heights are measured from the cell floor (liner face) to the top surface of each litter bed (`spec.json` `litters`); the upper rail set drops to the lower rail height for loading (document 06 section 8).

| Item | Value | Key |
|---|---|---|
| Lower litter bed / underside | 150 mm / 90 mm | `lower_bed_mm`, `lower_underside_mm` |
| Upper litter bed / underside | 600 mm / 540 mm | `upper_bed_mm`, `upper_underside_mm` |
| Stack pitch | 450 mm | `pitch_mm` |
| Litter depth (bed to underside of rail) | 60 mm | `depth_mm` |
| Clear height above lower litter (to upper litter underside) | 390 mm | `clear_above_lower_mm` |
| Clear height above upper litter (to roof liner at 1000 mm) | 400 mm | `clear_above_upper_mm` |
| Required clear height | 350 mm, met in both positions | `clear_required_mm`, `clear_*_ok` |
| Length / width margin in the cell | 210 mm / 340 mm | `length_margin_mm`, `width_margin_mm` |

The 2.48 mm static deflection and the 25 mm isolator stroke are small against the 90 mm under the lower litter and the 390 mm stack clearance. CALCULATED (geometry); the 350 mm minimum is a package rule (`params.litter_clear_min_m`), not a standard value. The 900 mm side hatch and the top-hinged rear door give access to the head end of both litters; litters are slid in on telescoping slide rails through the rear door.

**FM-ISO-001** Each litter shall be carried on four wire-rope isolators in a frame that accepts the NATO litter (STANAG 2040 pole spacing) with a positive latch at each pole. DESIGN INTENT.

## 3 Wire-rope isolator selection

Sprung mass per litter is 115 kg (`params.litter_sprung_mass_kg`: 95 kg casualty plus litter and frame). Target vertical natural frequency 10 Hz (`params.litter_isolator_fn_hz`).

| Quantity | Value | Source |
|---|---|---|
| Sprung mass per litter | 115 kg | `params` |
| Target natural frequency | 10 Hz | `params` |
| Rate per isolator (4 per litter) | 113.5 N/mm | `suspension.litter_isolator_rate_each_n_per_mm` |
| Total rate per litter | 454 N/mm | 4 x 113.5 |
| Static deflection | 2.48 mm | `suspension.litter_static_deflection_mm` |
| Check frequency from rate and mass | 10.0 Hz | `isolation.fn_hz` |
| Static load per isolator | 282 N (28.8 kg) | 115 x 9.81 / 4 |
| Assumed damping ratio | 0.15 | `structural.py` assumption (typical wire rope 0.10 to 0.20) |
| Isolator stroke to bottom-out | 25 mm | `structural.py` assumption |
| Bottom-out acceleration | 10.1 g | 25 / 2.48 |

**FM-ISO-002** Isolators shall be helical wire-rope type, 4 per litter, each rated 113.5 N/mm vertical at a 28.8 kg static load, with at least 25 mm of stroke before the loops close, and with shear stiffness not less than 50 percent of vertical. CALCULATED (rate and deflection, `calc.py`); isolator part by supplier catalogue (OPEN).

The 10 Hz choice is deliberate: it is well above the 1.62 Hz hull bounce frequency so the litter does not amplify hull heave, and low enough to attenuate track input above 14 Hz. A softer mount (3 to 5 Hz) would isolate more of the track band but would require 10 to 30 mm of static deflection and eat into the 390 mm clearance under the upper litter.

## 4 Transmissibility

Transmissibility is computed in `structural.py` for a damped single degree of freedom, T = sqrt((1 + (2 z r)^2) / ((1 - r^2)^2 + (2 z r)^2)), with z = 0.15 and r = f / 10 Hz.

| Input | Frequency (Hz) | r | T | Comment |
|---|---|---|---|---|
| Hull bounce | 1.62 | 0.16 | 1.03 | litter follows the hull, 3 percent amplification |
| Isolator resonance | 10.0 | 1.00 | 3.48 | peak; avoid steady input here |
| Crossover (T = 1) | 14.1 | 1.41 | 1.00 | isolation starts above this |
| Track input | 20.0 | 2.00 | 0.38 | 62 percent attenuation |

Track-pitch excitation at the assumed 100 mm track pitch is 13.9 Hz at creep (5 km/h) and 41.7 Hz at cruise (15 km/h). The litter resonance is crossed at 3.6 km/h, which is below creep speed, so sustained driving at resonance is not expected; a brief crossing during start and stop is accepted.

**FM-ISO-003** Litter vertical transmissibility shall be not greater than 0.40 at 20 Hz and not greater than 1.10 at the hull bounce frequency. CALCULATED (`isolation`, SDOF model). The SDOF model ignores rocking of the litter, isolator non-linearity and the interaction of the two stacked litters; measured transmissibility on the test rig (document 10, vibration test per the whole-body vibration method of ISO 2631-1) shall replace these figures.

## 5 Litter retention straps

Design case: 20 g vertical and 10 g longitudinal on the 95 kg casualty, the same inertial case as the capsule shear mounts (FM-STR-006). CALCULATED in `structural.py` (`isolation.straps`).

| Item | Value |
|---|---|
| Straps per litter | 4 (two chest, two leg), 50 mm webbing, cam buckle |
| Rated load per strap | 6.5 kN (V4; 5 kN at V3) |
| Total rated | 26 kN |
| Casualty mass | 95 kg |
| Load at 20 g vertical, total / per strap (four share) | 18.6 kN / 4.66 kN |
| Utilisation at 20 g vertical, four straps | 0.717 (limit 0.75, `straps.util_max`) |
| Load at 10 g longitudinal, carried by the two straps loaded in that direction | 9.3 kN against 13 kN |
| Utilisation at 10 g longitudinal, two straps | 0.717 (limit 0.75) |
| Capacity if four straps share | 27.9 g |
| Capacity, two straps active (rollover) | 13.9 g |

**FM-ISO-004** Each litter shall have four retention straps rated 6.5 kN each, anchored to the litter frame (not to the litter poles), closed with a one-hand release that cannot be opened by load. CALCULATED (loads and utilisation, `isolation.straps`): 0.717 at 20 g vertical with four straps sharing and 0.717 at 10 g longitudinal on two straps, inside the 0.75 utilisation limit (`straps.util_ok`). At V3 the 5 kN straps reached 0.93 in both cases; the V4 rating closes that thin-margin item. Equal sharing between straps is still an assumption, and the 0.717 sits 4.4 % below the 0.75 limit. Strap anchorage DESIGN INTENT (static pull 6.5 kN per anchorage). The straps retain the casualty during a rollover or hard stop; they are not a blast restraint and have no stroke. This is the basis of FM-SYS-045 and FM-MED-021.

**FM-ISO-005** The litter latches (stirrups and cam locks, FM-MED-020) shall retain the litter itself at 20 g vertical and 10 g longitudinal, in line with the capsule mount case of FM-STR-006. DESIGN INTENT.

## 6 Head and neck restraint

A supine casualty on a NATO litter has no head support beyond the litter fabric. A head block with two lateral foam wedges and a forehead strap shall be fitted at the head end of each litter frame, as used on civilian spinal boards, with the wedges sized for a helmet-off head and the strap over the forehead, not the chin.

**FM-ISO-006** Each litter shall carry a lateral head immobiliser and forehead strap, removable by the medic in one movement, that limits lateral head travel to 30 mm at 2 g. DESIGN INTENT (sled check with an ATD head form). The restraint reduces neck loading from vehicle motion and rough terrain; it is not shown to reduce neck loading under blast.

## 7 Occupant protection position

AEP-55 Vol.2 occupant criteria (tibia force, lumbar load, head injury criterion, neck loads) are defined for a seated occupant, with the anthropomorphic test device (ATD) in a seat and the feet on the floor. There is no published injury criterion, test fixture or tolerance data for a supine casualty on a litter under under-body blast, and this configuration adds two unknowns: the casualty is already injured, and the litter couples the whole body length to the floor through four stiff (10 Hz, 2.48 mm) mounts.

**FM-ISO-007** The casualty protection claim for under-body blast shall remain OPEN until a supine-ATD test method is agreed with the certifying authority; no injury-criterion compliance is claimed. The wire-rope isolators are vibration mounts, not energy-absorbing blast mounts; they bottom out at 10.1 g and transmit floor acceleration above that directly to the litter.

## 8 Claim matrix

| Item | Value | Status |
|---|---|---|
| Isolator rate / static deflection / fn | 113.5 N/mm / 2.48 mm / 10 Hz | CALCULATED |
| Litter clear height 390 / 400 mm (min 350) | - | CALCULATED |
| T at hull bounce 1.62 Hz | 1.03 | CALCULATED (SDOF) |
| T at 20 Hz | 0.38 | CALCULATED (SDOF) |
| Straps 4 x 6.5 kN at 20 g vertical / 10 g longitudinal | utilisation 0.717 / 0.717 (limit 0.75) | CALCULATED |
| Head restraint 30 mm at 2 g | - | DESIGN INTENT |
| Supine casualty under mine 2a | - | OPEN, no criterion exists |
| Any blast-injury criterion | - | NOT CLAIMED |

## 9 Open items and limitations

1. No FEA of the litter frame, isolator studs or strap anchorages; all checks are hand calculations.
2. No under-body blast analysis; the isolators have no computed or simulated response to a floor pulse, and no under-body blast test has been performed. The SDOF blast screening of doc 17 covers the capsule walls, roof and door above ground only; it does not model the litters, the isolators or the casualties, and it shows the side walls, front end wall, rear door and stiffeners beyond the no-breach threshold under the FPV reference charges (doc 17 section 11).
3. No tolerance data or test method exists for a supine casualty under blast; the mine 2a intent of document 03 cannot be converted into a casualty-injury claim with current standards.
4. Damping ratio 0.15, stroke 25 mm, track pitch 100 mm and the SDOF model are assumptions; rocking and stacked-litter interaction are not modelled. Strap utilisation (0.717) assumes equal sharing between the loaded straps and is 4.4 % below the 0.75 limit; unequal sharing would raise it. Resolved at V4: the V3 strap utilisation of 0.93 (5 kN straps) is closed by the 6.5 kN rating.
5. Isolators, straps, buckles and head immobiliser are generic categories, not part numbers.
6. No cost estimate.
7. No test of any kind has been performed.
8. Mass check (re-baseline): the litter values depend on the 115 kg sprung mass per litter, the 95 kg casualty and the 20 g / 10 g mount case, none of which changed (`isolation`). The hull bounce frequency is 1.623 Hz (`suspension.hull_bounce_hz`): the re-baselined suspension (doc 03 section 3) sets the wheel rate by the static-deflection rule (48.26 N/mm), giving a 94.3 mm mean static deflection at 463.8 kg per wheel and 4638 kg gross; the transmissibility at hull bounce is 1.027 (`isolation.T_hull_bounce`). The track-pitch frequencies depend on speed and the 100 mm pitch only.
