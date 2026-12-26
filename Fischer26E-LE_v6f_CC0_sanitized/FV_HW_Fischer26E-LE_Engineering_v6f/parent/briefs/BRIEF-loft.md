# BRIEF — module `loft` : outer mould line, sections, packaging, 3-view and geometry outputs

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Gives the package a shape. Layer 1 has a pod as an equivalent diameter, a wing as a
planform and booms as a diameter; nothing has been drawn.

## 1. The loft
* Pod: a stated family of sections (superellipse or spline you write inline) from a
  nose that houses the turret (pd.GIMBAL_D at pd.X_GIMBAL, pd.GIMBAL_EXPOSED proud)
  and the avionics, through the pack bay (pd.volume_closure(): 8 columns of 21700
  cells on a 22.6 mm pitch, one or two layers), the wing carry-through at pd.X_LE_ROOT,
  the recovery bay (rec's canopy volume — carry a stated packed density and mark it)
  to the pusher bulkhead at pd.L_POD. Publish the sections at stated stations,
  the wetted area integrated on the mesh, the equivalent diameter and fineness,
  and compare with pd.D_POD_EQ / pd.L_POD / pd.SWET-equivalents. If the pack does
  not fit the pod layer 1 drew, say so and re-section (R-PD-VOL).
* Wing: SD7062 coordinates (type them ONCE as a cited table), planform per pd,
  washout, dihedral; the wing-body fillet (R-PD-FILLET) drawn; the aileron and the
  mast-gimbal pylon at pd.Y_MAST_GIMBAL.
* Booms at pd.BOOM_D from the wing at pd.BOOM_SPACING to the tail; the fins and the
  horizontal tail between them; the Starlink fairing on the dorsal at pd.X_STARLINK;
  the dome mast at pd.X_DOME.

## 2. Packaging
* A bin-packer for the pod: place every pd.MASS_ITEMS row with an envelope you state,
  report what does not fit and where the CG lands with the AS-PACKED stations vs
  layer 1's arms. This is where R-PD-VOL and the recovery bay collide with the pack.
* Prop disc vs booms, ground line at airbag contact, the turret's field of regard.

## 3. Outputs, written under out/
* out/26e_loft.obj (a triangle mesh), out/26e_sections.dxf (every pod frame and the
  wing root/tip sections), out/26e_ga_3view.svg, out/26e_inboard.svg, and
  out/26e_station_offsets.txt. Deterministic bytes. Keep them under a few MB.

## 4. What the loft does to the drag
* Re-run pd.drag_polar() with the mesh-integrated wetted areas substituted for the
  handbook ones (set and restore the module globals in a controlled way) and publish
  the CD0 and L/D deltas.

## selfcheck()
Mesh closed (Euler characteristic), wetted area within a stated tolerance of an
analytic body of revolution when fed one, the wing area of the loft equals pd.S_REF,
the packed CG reproduces pd.statement() when fed layer 1's arms.
