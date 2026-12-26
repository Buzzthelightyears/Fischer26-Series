# BRIEF — module `sig` : passive signatures of the EW fit (no RF emission model — D7)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Radar
`sig26e`'s facet PO at X- and L-band on the EW loft: no turret, no Starlink flat plate
(the 26E's biggest single return — publish its removal), the closure panel flush, the
masts and DOM as before. Nose/side/below. State PO's validity as the parent does.

## 2. Infrared
No cryocooler warm end, no Starlink box. New sources: the PA/converters in the tray
(`pay`'s heat if present, else the layer-1 share) through the closure panel on the belly
(`install`'s sink temperature or a stated one), the motor/ESC at the LOWER-altitude cruise
power, the skin against the sky from 1,000 m AGL. Contrast and detection range for the
parent's stated ground sensor at the shorter slant range.

## 3. Acoustic and visual
BPF and tip speed from `prop` if present (else `pd26e`'s), spreading + absorption from
1,000 m instead of 3,200 m: audibility on the ground — this is the finding of the module;
quantify what 1,000 m costs against 3,200 m. Visual contrast and angular size at 1,000 m.

## 4. What this module does NOT contain
A section that says so: RF emission, ESM/ARM detection of the payload, threat laydown
against a radiating platform. The 26E's `sig26e` threat section is called only for the
PASSIVE channels, at the new altitude. The altitude argument is priced on energy only BY
CALLING `pd.mission(...)` at 1,000 vs 3,200 m AGL (`pd.MISSION_26E_ALT`).

## 5. DELTA AGAINST THE 26E
RCS per aspect per band, IR contrast, acoustic detection range, visual range.

## selfcheck()
Flat plate reproduces 4 pi A^2/lambda^2; ranges fall with source level; at the 26E's
geometry and altitude the parent's figures are reproduced.
