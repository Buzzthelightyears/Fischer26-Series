# HANDOVER: Fischer 26E engineering package, after revision 12 (2026-11-02)

(c) 2026 Jan Fischer / Fischer Ventures EOOD, Bulgaria: proprietary design and software of the owner.

Baseline: this tree; read the rev 8-11 handovers first. Operator: "what is lacking for professional use and a professional sales
package; build it in the order you see fit without breaking the package's own rules", and mid-build: "add that the drone is proprietary
software of Jan Fischer, Fischer Ventures EOOD Bulgaria". The aircraft is unchanged (65.08 kg, 4.70 m^2, 12S20P, 1.595 h).

## Done, in build order
1. **`make_26e_spec.py` -> `out/Fischer26E - Specification.md`:** the one-page spec. TRL 2 on line one; every figure from the owning
   module; † on every figure resting on an ASSUMED input; F.7E's 4 h / 29 kg / EUR 25-45k marked superseded.
2. **`fischer26e_dwg.py` -> `out/dwg/`:** five A3 SVG sheets (GA 1:25, wing 1:10, pod 1:8 + 1:5 section, tail, sections) with
   dimensions and title blocks, `Fischer26E - Drawing Index.md`, and `Fischer26E - Parametric Model.scad` (pod 40 rings x 48 points, wing 12 stations on the
   loft airfoil loop; booms, fins, h-tail, turret, mast, prop). Selfcheck 29. R-DWG-1..3.
3. **`fischer26e_wire.py` -> `out/wire/`:** schematic (channel-routed, no crossings through boxes), routing on the pod side and plan
   from `sys.STATIONS`, pin-outs per connector, index. All runs are `sys.HARNESS`; totals 23 runs, 83 conductors, 179 m. Selfcheck 33.
   R-WIRE-1 (pin names ASSUMED), -2 (EMC plan), -3 (clamp stations).
4. **`make_26e_manual.py` -> `out/Fischer26E - Operating Manual.md`:** limits, 8-step pre-flight, launch, sortie, recovery, pack handling,
   inspection intervals from `flutter.FATIGUE` (1/damage per sortie), silent sortie, not-covered list.
5. **`fischer26e_cost.py` + `gen_26e_cost_page.py`:** unit prices (`mfg`) + fit (`aj`), station (`ops`), pack as consumable (`cell`),
   attrition (`mfg.LOSS_RATES`); one station-year by line, per hour, per sortie; sensitivity on loss, pack life, crew. Selfcheck 10.
   Finding: attrition is 88% of the year at 5% loss per sortie (197 aircraft, EUR 11.6-25.8 M); pack life is 2%. R-COST-1..3.
6. **`Fischer26E - Ownership, Licence and Export Control.md`:** the owner statement; the open-source marking of revisions 4-11 withdrawn on the owner's
   instruction ("remove the open source markings, this is what I built myself"), every file relabelled; controlled items by regime
   (9A012, 6A002/6A003, 7A005/7A105, 7A003, 7D/9E; ITAR on the Silvus tier's marked features and any US-origin FPA; Starlink terms;
   915 MHz band law), every one **open** for counsel. Nothing classified.
7. Claims 224 (3 new: E26_DWG_PLAN_FITS_A3, E26_WIRE_TOTAL_LENGTH, E26_COST_ATTRITION_YEAR, two with `snapshot_of`), tests 103
   (`TestRevision12`, 6), pages 29, modules 31 (`dwg`, `wire`, `cost`). Owner line on every new output.

## What does not close
1. **Copies already distributed.** The marking is withdrawn from this tree; whether any copy of revisions 4-11 left the owner's
   hands under the old marking is not recorded in the package. If none did, nothing follows; if one did, counsel decides what
   that copy's holder may do with it (section 2 of the export file).
2. **Export classification.** Ten rows open. The aircraft, the datalink tier, the MWIR FPA, the CRPA and the package-as-technology
   each need a classification before any export from Bulgaria. The package states facts, not a position.
3. **Pin names and connector parts** are ASSUMED (R-WIRE-1); the pin-outs are a layout, not a build document, until the connector
   parts are chosen.
4. **Cost inputs:** ground kit, crew, fuel, utilisation, spares fraction are class figures. The finding (attrition dominates) holds
   across them; the absolute numbers do not.
5. **Still absent from a sales package:** GCS definition, safety case / SORA, configuration management plan, QA plan, demonstrator
   evidence, training material, support terms, the Jetson navigation software. None was started.
6. Drawings are generated SVG/SCAD, not a released CAD model; tolerances, surface finish and material callouts are not on them.

## Gate record
See `Fischer26E - Build State.md` (revision 12 block).

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved. (the line this package has carried since revision 4; see `Fischer26E - Ownership, Licence and Export Control.md`).
