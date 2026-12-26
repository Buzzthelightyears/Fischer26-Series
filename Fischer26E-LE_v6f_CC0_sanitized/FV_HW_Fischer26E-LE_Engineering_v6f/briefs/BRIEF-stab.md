# BRIEF — module `stab` : airframe-side stability of the gimbal mounting base (LAYER 3; imports `pd`, `sd`, `lam`, `pay`, `flutter`; `fcs` lazily)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Scope
The airframe's side of the gimbal base only. D7 stays in force: no pointing, beam, reach or
tracking figure. The gimbal enters as a mass, a centre of mass and an inertia.

## 2. Content
* Pylon stiffness chain (spigot neck, adapter plate, wing pad, bolts) and the pod-on-base first
  mode, floor and ceiling, at three elevations.
* Separation rule against the wing's first-bending band (`flutter`); stiffened-laminate variant
  (lightest pair on a grid of whole QI units), its mass and its cost (`variant_cost`, parent's part
  functions, rates passed in). Round 2: plate and pad stiffness from an own Kirchhoff plate FE
  (Bogner-Fox-Schmit, pure Python, validated on the square-plate coefficients 0.01160 ss / 0.00560
  clamped); the beam strips (which overstated stiffness 4.5x plate, 2.8x pad) stay as cross-check
  columns only; `KD_PLATE` / `KD_PAD` removed; `SHEAR_KD` 0.95 ASSUMED on the plate; pad = 129.5 mm
  square pad laminate only, no skin credit (round 3: quantified, +14.4 %, 19.607 to 22.422 Hz; round 4: owner keeps it uncredited as a reserve); FE is a lower bound (no
  preload, no plate-pad contact). Adoption: the lightest pair whose FE floor (E -10 %, pad ss, worst
  pose) is >= `KD_MARGIN` 1.10 x 15.16 Hz. Adopted: 12 plate plies + 8 wing-pad plies, floor 19.6 Hz,
  nominal 20.6, ceiling 24.4, +92.7 g both pylons (`DM_ADOPTED` 0.0927 kg), handover 3.92 Hz. 8/8
  fails (13.5 Hz); baseline 4/4 floor 4.85 Hz. Plies block-laid in lam26e's twill unit [0,45,45,0]
  (12 plies: 0,0,0/45 x6/0,0,0). Round 3: the pad plies are CO-LAID, one cure (R-STAB-LE-7); a
  secondary-bonded doubler brackets 12.78 Hz (zero shear) to 21.02 Hz (full transfer), adhesive 0.70
  GPa 20.98 Hz, 0.07 GPa 20.65 Hz (ASSUMED); the zero-shear bound fails the 16.68 Hz adoption floor;
  co-laying needs the manufacturer's acceptance. Flutter (QA): +35 g per pylon at 45 % semi-span moves wing bending -0.06 %, flutter speed
  within +/-0.07 %: not re-run. `A_BOLT` and `E_AL` come from `fischer26e_install`.
* Turbulence at the pylon pad (round 3: von Karman, L = 2,500 ft, quasi-steady lift, no Sears
  credit, GOVERNING (`GUST_GOVERNING`); Dryden, L = 1,750 ft, kept as a column; closed loops of
  `fcs`, wing first bending by quasi-steady strip) at light/moderate/severe; `BASE_MOTION_SPEC`, `out/26ele_base_motion_spec.csv`. Round 2:
  primary sigma is MIL-F-8785C Fig. 7 at 1,000 m AGL (2.220 / 3.159 / 6.624 m/s, JSBSim
  transcription; round 4: CONFIRMED against the primary Fig. 7 p.49 digitized at 3,281 ft, about
  7.0 / 10.0 / 22 ft/s against 7.28 / 10.37 / 21.73; the severity-to-exceedance mapping is MathWorks',
  not MIL-F-8785C's); von Karman governs by MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 p.804 [678]
  (where feasible, for consistency with structural analyses); the handbook's Dryden (L_w 875 ft, 2 L_w
  form) is the same spectrum as the 8785C Dryden at 1,750 ft (band RMS ratio 0.47); the parent's 0.1 x W20 set is the CSV column
  `rms_low_alt_sigma`; wing line three ways (round 3: von Karman in `of_which_wing_line` and
  `wing_line_von_karman`, Dryden in `wing_line_dryden`, von Karman x Sears on the page as the lower
  bracket); NOT_COVERED list; propeller-order
  clearance (R-STAB-LE-6: 1P inside the 20 % guard at 1,655 to 1,758 rpm; DEFERRED by owner to
  prototype tuning, 2026-10-06; the clearances stay as information).
* Handover: gimbal-loop crossover ceiling = base floor / 5 (the 5x ratio accepted by the owner as an
  assumption for prototype tuning).

## 3. Wiring
`stab.DM_ADOPTED` goes into `mass` as one part of the mast-gimbal row (claimed once); `mfg` carries the
same mass in BOM 26ELE-761 (the 12-ply plate and the extra wing-pad plies, with their layup hours and
price from `variant_cost`) and in PAY-3 (pylon mass each = furnished LRU + half of `lam.M_FUSE_PAIR` +
`DM_ADOPTED`). The cross-audit check X-35 tests that the three masses are equal. Heavy products (`TURB`, `BASE_MOTION_SPEC`, `WING_LINE`, `REQUIREMENTS`) are lazy (PEP 562).

## selfcheck()
Plate FE against the square-plate coefficients and its mesh convergence; strip cross-check; series chain; Rayleigh bound on the first mode; lightest
feasible pair; open-loop gust pipeline against `dyn26e.turbulence_rates` to 2 % (when `fcs` is loaded).
