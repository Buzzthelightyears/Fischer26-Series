<a id="fischer26e-dwg"></a>
<!-- page: /chapters/fischer26e-dwg.html | slug: fischer26e-dwg -->

```yaml
id: "F.E-DWG"
title: Fischer 26E — The drawing set and the parametric CAD source
cluster: FISCHER26
source: /chapters/fischer26e-dwg.html
depends_on: ["F.E-PD", "F.E-SD", "F.E-LOFT", "F.E-SYS"]
related: ["F.E-WIRE", "F.E-ICD", "F.E-MFG"]
influences: []
status: reference
trl: 2
owner: "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved."
```

## Fischer 26E — The drawing set and the parametric CAD source

*Source page:* `/chapters/fischer26e-dwg.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-DWG
*Owner:* Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
*Summary:* Five A3 sheets at stated scales (general arrangement, wing, pod, tail, sections) with dimensions and a title block, an index, and `Fischer26E - Parametric Model.scad`, every coordinate from the loft, `sd` and `sys`. Computed by `fischer26e_dwg.py`; this page is generated from it.

> **KEY TAKEAWAY:** The sheets are a geometry record, not a release drawing: span 6856 mm, length 3888 mm, pod 2754 mm, 8 pod frames; the SCAD source gives the pod as 40 x 48 points and each wing half as 13 airfoil stations. Tolerances, tooling surfaces and ply drops are not on them (R-DWG-1..3).

### Sheets

| sheet | scale | title |
|---|---|---|
| 26E-DWG-01 | 1:25 | GENERAL ARRANGEMENT - three views |
| 26E-DWG-02 | 1:10 | WING PANEL (starboard; port opposite hand) - planform, spar, aileron, fittings |
| 26E-DWG-03 | 1:8 | POD - side elevation, frames, bays, bulkhead; maximum section |
| 26E-DWG-04 | 1:8 | BOOMS, FINS AND HORIZONTAL TAIL |
| 26E-DWG-05 | 1:5 | POD FRAME SECTIONS (each at scale 1:5; superellipse parameters) |

Files: `out/dwg/Fischer26E - DWG-01 General Arrangement.svg`, `out/dwg/Fischer26E - DWG-02 Wing.svg`, `out/dwg/Fischer26E - DWG-03 Pod.svg`, `out/dwg/Fischer26E - DWG-04 Tail.svg`, `out/dwg/Fischer26E - DWG-05 Sections.svg`, `out/dwg/Fischer26E - Parametric Model.scad`, `out/dwg/Fischer26E - Drawing Index.md`.

### Requirements

- **R-DWG-1** [programme] The ASSUMED general tolerance (ISO 2768-mK, OML +/-1.0 mm, incidence +/-0.1 deg; note 1 on every sheet) replaced by the shop's own scheme and per-feature tolerances before any part is cut.
- **R-DWG-2** [programme] The .scad model imported into a surfacing CAD (FreeCAD/Onshape) and the OML re-lofted as surfaces for tooling; the polyhedra here are faceted at the stated resolution.
- **R-DWG-3** [lam/dwg] A ply-drop drawing per panel from lam's schedule, on the wing and pod sheets, before layup.

### Assumptions (not derived or cited)

- sheet layout, scales, resolution: presentation choices; every dimension is the owner's
- spar line at the section's maximum-thickness chord fraction: sd sizes the spar depth as 0.86 x t_max; its chordwise station is drawn here at that point
- root-fitting and boom-bolt positions on the sheets: illustrative spacing at the spar; the counts and sizes are sd's

### Listing
```
FISCHER 26E — LAYER 3 `dwg`: THE DRAWING SET AND THE PARAMETRIC CAD SOURCE (revision 12)

============================================================================================
0. SUMMARY — the drawing set
============================================================================================
  5 sheets + 1 OpenSCAD source + index under out/dwg/; overall: span 6856 mm, length 3888 mm, pod 2754 mm, 8 pod frames, prop disc 813 mm

============================================================================================
1. SHEETS
============================================================================================
  26E-DWG-01  1:25   GENERAL ARRANGEMENT - three views
  26E-DWG-02  1:10   WING PANEL (starboard; port opposite hand) - planform, spar, aileron, fittings
  26E-DWG-03  1:8    POD - side elevation, frames, bays, bulkhead; maximum section
  26E-DWG-04  1:8    BOOMS, FINS AND HORIZONTAL TAIL
  26E-DWG-05  1:5    POD FRAME SECTIONS (each at scale 1:5; superellipse parameters)

============================================================================================
2. THE PARAMETRIC SOURCE
============================================================================================
  40 x 48 pod points, 13 x 60 wing points per half; 30 named parameters

============================================================================================
3. WHAT IS NOT ON THE SHEETS
============================================================================================
  tolerances (R-DWG-1); surfaces for tooling (R-DWG-2); ply drops (R-DWG-3); the inboard systems routing (the ICD and `wire` carry it)

============================================================================================
REQUIREMENTS
============================================================================================
  R-DWG-1 [programme] The ASSUMED general tolerance (ISO 2768-mK, OML +/-1.0 mm, incidence +/-0.1 deg; note 1 on every sheet) replaced by the shop's own scheme and per-feature tolerances before any part is cut.
  R-DWG-2 [programme] The .scad model imported into a surfacing CAD (FreeCAD/Onshape) and the OML re-lofted as surfaces for tooling; the polyhedra here are faceted at the stated resolution.
  R-DWG-3 [lam/dwg] A ply-drop drawing per panel from lam's schedule, on the wing and pod sheets, before layup.

  selfcheck: 29 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * sheet layout, scales, resolution
      presentation choices; every dimension is the owner's
  * spar line at the section's maximum-thickness chord fraction
      sd sizes the spar depth as 0.86 x t_max; its chordwise station is drawn here at that point
  * root-fitting and boom-bolt positions on the sheets
      illustrative spacing at the spar; the counts and sizes are sd's
  wrote 7 files under out/dwg/

```
