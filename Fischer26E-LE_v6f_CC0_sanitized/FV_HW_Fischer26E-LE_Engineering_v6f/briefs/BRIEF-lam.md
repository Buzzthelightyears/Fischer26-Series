# BRIEF — module `lam` : the delta laminates and the frozen ones checked

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

The 26E's laminates (`fischer26e_lam.py`: allowables chain, ply schedules, wing/pod/tail
masses) are COMMON PARTS. You add four parts and check the common ones at the EW loads.

## 1. The frozen laminates at the EW loads
* `lam26e`'s wing/pod/tail region tables at `sd`'s governing case (`sd.M_ROOT_ULT_GOV`,
  `sd.V_ROOT_ULT_GOV`, `sd.N_ULT_POS`): reserve factors on cap, web, skin buckling between
  ribs, root lug bearing (`sd.P_CAP_LE`), the keel at `sd.P_CRASH_MAIN_PACK`. A table of RF
  26E vs 26E-LE per region. No re-sizing (R-SD-LE-1).

## 2. The new parts, ply-built on `lam26e`'s laminae and allowables
* Turret-well closure panel: `sd.P_PANEL_ULT`, `sd.F_PANEL_FASTENER`, the crush-block slap
  (`sd.P_PANEL_CRASH_DOWN`), bonded flange `sd.PANEL_FLANGE_MM` at `sd.TAU_BOND_DESIGN_MPA`;
  a sandwich or solid panel sized by stiffness at the Cp band and by the slap; mass against
  `pd.M_WELL_CLOSURE` (0.25 kg ASSUMED). Flushness to the OML (R-LE-PANEL) as a tolerance.
* Nose relief flap (R-LAM-LE-9): a latched flap, sealed in flight, of at least `ops`'s vent area
  (8.77 cm2; 12 cm2 proposed), NOT a cut-out in the closure panel, which stays sealed and flush.
  Opening pressure at most `sd.P_PANEL_LIM` / 1.2 with +/-20 % scatter (ASSUMED); the site may see
  at most 0.40 x q outward suction at V_D, so not the belly (audit X-25b); the site comes from a
  measured Cp (structural lead). Mass about 8 g ESTIMATED, not booked.
* Forward tray hangers and the keel-bulkhead doubler (R-SD-LE-5): `sd.P_TRAY_FWD`,
  `M_TRAY_ROOT_FWD`, `P_TRAY_LAUNCH`; laminate, bolts, bearing; mass.
* Pylon ground-strike fuse (R-SD-LE-3): a release element between `sd.FUSE_LO` and
  `sd.FUSE_HI` upward that does NOT release under `sd.PYLON_FLIGHT` loads or the slew torque:
  a shear-pin or necked bolt design with its scatter band; `PYLON_FUSE` exported.
* DOM doubler (R-SD-LE-4): pull-through of the `sd.POD_FACE_MM` face at `sd.T_DOM_BOLT`;
  `DOM_DOUBLER` exported.

## 3. Environment and coupons
* The tray and panel at +50 C solar soak (`lam26e.skin_temperature`): Tg margin.
* The coupon delta: which of `lam26e`'s coupons the new parts add (count them).

## 4. DELTA AGAINST THE 26E
Structural mass (wing, pod, tail unchanged — print the zeros), new parts mass, least RF.

## selfcheck()
ABD symmetric; region tables cover 100 %; with the 26E's loads the common-part RFs equal
`lam26e`'s; the fuse band sits above the flight loads and below the strike load; masses > 0.
