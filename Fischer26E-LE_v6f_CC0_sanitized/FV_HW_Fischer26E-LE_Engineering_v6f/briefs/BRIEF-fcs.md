# BRIEF — module `fcs` : the 26E's law at the 26E-LE's plants (WAVE 2 — import `dyn`, `flutter`, `sys`, `pay` with guarded imports; say which)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Plants and margins
* `fcs26e.plant(...)` binds `dyn26e`'s plants: rebuild the plant set from `dyn`'s
  derivatives and inertia at the 26E-LE's points (cruise at 1,500 m MSL, 1.2 Vs, rail exit,
  every `pd.CG_CASES` fit) — PARENT-API FINDING as needed. Run the 26E's DESIGN LAW (its
  gains, its notches) unchanged on the new plants: margin table per MIL-F-9490D, closed-loop
  poles, the dutch roll. Then, if a margin fails, re-tune ONLY the scheduled gains and say
  what moved and why (a derivative should fly its parent's law: that is the finding either
  way).
* The notch on `flutter`'s band (or the 26E's); the ASE ceiling from `sys`.

## 2. The gimbals as disturbances
`dyn.SLEW_DISTURBANCE` (or `sd.T_SLEW_PAIR` and `sd.M_GYRO_SLEW`) into the closed loop:
attitude excursion, surface activity, and the margin `SLEW_MARGIN` the integrator gets
(the slew rate/accel the airframe tolerates without the loop saturating). Nothing about
pointing.

## 3. Altitude hold at 1,000 m AGL and reversion
* The altitude loop with the baro/DEM budget at 1,000 m (a smaller fraction of the
  terrain variation is above you now): ridge cases from `fcs26e.ridge_case` at the new
  station; Wh per metre of climb at the new point.
* Reversion: loss of C2 with NO Starlink fallback (lost-link logic on one path:
  `energy_to_home` from 5 km behind the FLOT), loss of GNSS, air-data loss in icing
  (`env`'s band at this station), motor-out glide to a recovery point from 1,000 m AGL.

## 4. DELTA AGAINST THE 26E
Margins per loop, closed-loop worst pole, notch phase cost, slew excursion, Wh/m,
lost-link energy.

## Round 2 note
Roll gate: MIL-F-8785C para 3.3.1.2 roll-mode time constant, Level 1, Class I by analogy, manned
scope; strictest is Category C (launch/recovery) tau <= 1.0 s, band 1.00 to 6.07 rad/s; Category B
floor 0.71 rad/s reported separately. Round 4: primary sources read, MIL-F-8785C para 3.3.1.2 Table
VII p.23 and MIL-HDBK-1797 4.5.1.1 Table XXIV p.522 (Cat C 1.0 s at Level 1; Cat C = TO, CT, PA, WO, L,
'launch, recovery' by analogy; the handbook p.836 excludes remotely piloted vehicles, so the UAV use
stays an analogy; roll ratcheting above 1/tau_R 3 rad/s, p.533, is information only). STANAG 4671 starts at 150 kg; STANAG 4703 / AEP-83 (UL.42, UL.46, UL.47,
UL.50.2) is the binding qualitative code; Cotting 2010 and Kim 2016: manned limits do not transfer
directly; Category A (reconnaissance) caveat stated.
Gain headroom K_p x1.137 to the structural ceiling; a 1.5 % K_p loss removes the crossing (flat loop gain).

## selfcheck()
Poles left of the axis or FAILED; margins from the models the table prints; with the 26E's
plants your build reproduces `fcs26e.MARGINS` to a stated tolerance.
