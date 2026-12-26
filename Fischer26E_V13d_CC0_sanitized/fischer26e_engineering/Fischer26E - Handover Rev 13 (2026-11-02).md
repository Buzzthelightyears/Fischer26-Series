# HANDOVER: Fischer 26E engineering package, after revision 13 (2026-11-02)

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

Baseline: this tree; read the rev 8-12 handovers first. Operator: "remove the open source markings, this is what I built myself"
and "fix everything" (the limitations listed with rev 12). The aircraft is unchanged (65.08 kg, 4.70 m^2, 12S20P, 1.595 h).

## Done
1. **Marking removed.** The erroneous open-source licence line and the FSG-A line removed from 61 files and the page `Ref:` tag; the owner line on every file and
   every generated output; `TestLicence` now fails if the old marking reappears; `Fischer26E - Ownership, Licence and Export Control.md` §2 records it.
2. **`fischer26e_gcs.py`** (+ page): the station: 4 links, 5 seats owning all 15 `modes` commands (checked: no overlap, none
   missing), 8 display pages, 400 W / 10 m mast / 246 km horizon, emission discipline, 84 kg kit and 20/15 min set-up ASSUMED.
   Selfcheck 13. R-GCS-1..4.
3. **`fischer26e_sora.py`** (+ page): SORA 2.5 iGRC / mitigation / SAIL tables and the AEC-to-ARC table transcribed (CITED from
   the Norwegian CAA's SORA 2.5 calculator and ENAC's AEC table) and applied: 8 m column, V_D 29 m/s TAS inside the 75 m/s cap;
   test programme SAIL I in segregated airspace, IV without; rural sortie SAIL IV. 24 OSO titles with an evidence index. Selfcheck 10.
   R-SORA-1..5.
4. **Documents:** `out/Fischer26E - QA Plan.md` (`make_26e_qa.py`: ATP 61 lines with bands, incoming inspection, build record, configuration
   table, gates, life, NCR, calibration), `Fischer26E - Configuration Management Plan.md`, `out/Fischer26E - Training Syllabus.md` (`make_26e_training.py`),
   `Fischer26E - Support Terms.md` (every commercial term [owner]).
5. **`jetson/f26nav`:** the source-set manager (R-AJ-8 gate 19.0 m / 30 s dwell, spoof logging, DR on chain loss at 1.70 m/s, chain
   propagated to the GNSS time with the last two fixes), the ceiling, zone check, VISION_POSITION_ESTIMATE fields; `params.json`
   exported by `make_26e_jetson_params.py`; 7 unit tests pass. Not flight software.
6. **Drawings:** general notes on every sheet (ISO 2768-mK, OML +/-1.0 mm, incidence +/-0.1 deg, materials from `lam`, Ra 1.6 um;
   tolerance and surface ASSUMED, R-DWG-1 reworded); REV 13; GA sheet text moved clear of the notes.
7. **Correction:** the rev 12 manual's fatigue lives were 1/D with D the whole-life Miner sum; now N_SORTIES_LIFE / D
   (`flutter.life_sorties`), shortest detail 5.9e5 sorties. `TestRevision13` pins it.
8. Claims 227 (3 new), tests 116 (`TestRevision13` 7), modules 33, pages 33, documents 4 (+ the Jetson parameter export).

## What does not close (and why the package cannot close it)
1. Export classification of every row in the licence file: a determination by the owner's counsel and the Bulgarian authority.
2. Pin names and connector parts (R-WIRE-1), ground-kit / crew / fuel quotes (R-COST-1), per-feature tolerances (R-DWG-1),
   set-up times (R-GCS-1): a purchase, a quote or a measurement each.
3. OSO robustness levels per SAIL: to be read from the SORA 2.5 main body and mapped; no OSO compliance is claimed; no submission.
4. The image matcher, the VIO front end, the MAVLink framing and signing, HIL with the real FC and CRPA receiver (R-AJ-8 acceptance).
5. GCS software selection and the eight custom pages (R-GCS-2); demonstrator flights; every [owner] commercial term.
6. ~~Whether any copy of revisions 4-11 left the owner's hands~~ Closed 2026-11-03 on the owner's statement: no software and no copy
   ever left his hands; any copy elsewhere is unauthorised (licence file §2).

## Gate record
See `Fischer26E - Build State.md` (revision 13 block).
