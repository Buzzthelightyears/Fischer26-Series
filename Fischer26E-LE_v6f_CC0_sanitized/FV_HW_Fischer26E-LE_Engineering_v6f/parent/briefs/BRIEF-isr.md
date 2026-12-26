# BRIEF — module `isr` : the sensor geometry, the turret, and what the aircraft can actually see

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes R-PD-MWIR and R-PD-TURRET and owns every imaging claim the F.7E pages make:
53 cm/px wide, 7.5 cm/px ID, NIIRS 4/5/7, 120 km^2/h, 711x footprint, 34x, 5 m AGL.

## 1. Sensor geometry, both channels
* Define the EO channel (4K, 3840 px, stated pixel pitch and sensor width) and the
  cooled MWIR channel (640x512, 15 um pitch) explicitly, with their focal-length ranges.
  GSD = H * p / f at nadir and at slant range for stated look angles; compute the
  F.7E figures and say which channel each belongs to. The F.7E "7.5 cm/px ID" is the
  EO channel; the MWIR through 85 mm gives ~56 cm/px. What MWIR focal length gives
  NIIRS 6 and 7 at 3,200 m AGL? Is that lens a real class (15-300 mm cooled zoom)?
  What does it weigh and what does it do to layer 1's GIMBAL_MASS band?
* NIIRS by the GIQE (state version) from GSD, RER, SNR — do not just map GSD to NIIRS
  by a table. Publish NIIRS for wide, classify and ID at day (EO) and night (MWIR).
* Swath, footprint, coverage rate (km^2/h) at the cruise speed pd.V_CRUISE_DESIGN
  with a stated overlap; the 711x and 34x footprint ratios re-derived and labelled.

## 2. Atmosphere and motion
* Atmospheric transmission MWIR and visible over the slant path at 3,200 m AGL: a
  stated model (LOWTRAN-class band values, cited) for a Nordic clear day, Nordic
  haze, Sahel dust. Contrast and the detection range vs target size.
* Motion smear: the ground speed x integration time vs GSD; the airframe's residual
  rates (state a placeholder RMS rate; `dyn` will publish the real one) through a
  stated gimbal loop -> LOS jitter -> smear in pixels at the ID focal length.

## 3. Geolocation
* Pixel -> ground CEP from: attitude error, AGL error (the 5 m Nordic figure —
  re-derive it from baro and DEM sigma), GNSS, calibration residual, timing. Publish
  CEP50/CEP90 at nadir and at a 45 deg look angle; compare with the SDK page's 4.4 m.

## 4. The turret and the mast gimbals as aerodynamics
* Build up C_D for the partly-buried turret (pd.GIMBAL_D, pd.GIMBAL_EXPOSED) from
  Hoerner: sphere segment on a plate, with and without a fairing; publish the number
  against layer 1's 0.35 and BY CALLING pd.drag_polar() give the L/D and (through
  pd.endurance_at with the module global CD_TURRET set and restored) the on-station
  delta. Same for a faired vs bare mast set (R-PD-MAST) — the masts are 26% of CD0.
* Turret field of regard vs the pod, the prop and the airbag plane; the retract
  question (R-SD-GIMBAL-LAND) — can it retract into the pod with the pack there?

## 5. The salvage fit and calibration
* The Supercam gimbal: EO-only, what GSD/NIIRS it gives; the CG shift is in pd.

## selfcheck()
GSD scales linearly with H and 1/f; NIIRS falls with GSD; coverage rate = swath x V;
transmission in (0,1] and falls with range; CEP grows with look angle.
