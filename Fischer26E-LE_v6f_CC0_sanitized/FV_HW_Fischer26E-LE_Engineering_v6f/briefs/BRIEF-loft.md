# BRIEF — module `loft` : the closed well, the forward module packed, the new ground line

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

`fischer26e_loft.py` owns the OML, the packer, the meshes and the outputs. D5: the pod OML is
the 26E's, nose included. What changes is INSIDE and on the belly.

## 1. The turret well closed
* The 26E's turret blister/well at `pd26e.X_GIMBAL`: with the ball gone, the closure panel
  sits on the well's rim. Draw it flush to the belly line (R-LE-PANEL) and integrate the
  wetted area delta; re-run `pd26e.drag_polar(..., gimbal=False, starlink=False)` with the
  mesh-integrated wetted areas substituted (`loft26e.with_pd_globals`-style) and publish CD0
  against `pd.drag_polar()`'s. If the panel cannot be flush without a step (the well rim
  depth), publish the excrescence drag and the UPSTREAM FINDING against layer 1's R-LE-PANEL.
* The Starlink fairing removed from the crown: the dorsal is clean; the DOM stays.

## 2. Packing
* Re-pack the pod with `loft26e.pack_pod`/`place` on the EW item list: the forward module
  (48 cells: `pd.NOSE_MODULE`, the main module's cell pitch from `loft26e.BLOCK_*`), the SDR
  tray (`pd.SDR_CORE_ITEMS`' box), the crush block, the avionics, the main module at
  `pd26e.X_PACK_C`, the recovery bay. Does the well hold 4 strings (layer 1 ASSUMED 8 of
  capacity)? Publish `TRAY_BOX`, `NOSE_MODULE_BOX`, the as-packed stations against layer 1's
  arms, and the as-packed CG through `pd.statement()` on the moved rows. If anything does
  not fit, say so and what moves (R-LE-VOL).
* The ground line: the belly is now the lowest point (`sd.Z_LOWEST_LE`); the mast-pod
  bottom (`sd.Z_MAST_POD_BOTTOM`), the strike roll angles (`sd.ROLL_STRIKE_POD_LE`) — draw
  them in the 3-view.

## 3. Outputs under out/ (deterministic bytes)
`out/26ele_loft.obj`, `out/26ele_sections.dxf`, `out/26ele_ga_3view.svg`,
`out/26ele_inboard.svg`, `out/26ele_station_offsets.txt`. Reuse the parent's mesh builders.

## 4. DELTA AGAINST THE 26E
Wetted area, CD0, as-packed CG, pod max section, lowest point, items not fitted.

## Round 4 note
The adopted aircraft is the composed 3-string closure (owner ruling 2026-10-06): 12S21P, 36 forward
cells, 62.688 kg, `loft`'s 20 mm keel shift. `loft`'s headline is layer 1's 4-string layout (45 mm
keel shift, `pd.MTOW` 61.412 kg, 0.600 kg under the composed mass); `mass` takes `loft`'s 3-string
layout, which needs the 20 mm keel shift (keel station 0.391 m).

## selfcheck()
Mesh closed; the loft's wing area equals `pd26e.S_REF`; with the 26E's items the packer
reproduces `loft26e.LAYOUT`'s stations; the as-packed CG with layer 1's arms reproduces
`pd.X_CG`.
