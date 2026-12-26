# BRIEF — module `pay` : the RF payload as a physical subsystem (replaces `ew`)

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

Closes every ASSUMED payload row in layer 1 (`pd.SDR_CORE_ITEMS`, `pd.M_WELL_CLOSURE`,
`pd.M_HARNESS_DELTA`, `pd.P_CORE_W`, the gimbal/DOM mass adjudication) with build-ups, and
is the ONE place the package states the interfaces the integrator designs to
(`26ELE-NOT-IN-SCOPE.md` §2). Parent analogue: `fischer26e_isr.py` (the payload module of
the 26E) — read it for the house pattern of a payload module; import nothing from it that is
turret-specific.

## 0. The scope rule, enforced here first
No antenna gain, pattern, EIRP, J/S, DF, pointing or employment. The masts and DOM are
mass, drag, slew inertia, heat and a cable. Every F.7A figure you mention is CITED with its
key. `test_26ele.py` greps this file hardest.

## 1. Mass, row by row
* SDR core: Zynq-7020 SoM + carrier, AD9361 transceiver module, the C2 PA (0.5 W conducted,
  CITED F.7LE §4), filters, the cluster power conditioning (12S -> 28/12/5 V at the
  EMCON-3 peak from `pd.cluster_power('EMCON-3 SURGE')`), heatsink + duct (hand `install`
  the dissipation and take its mass back as a stated class until it exists), enclosure and
  tray: each row from a stated class part (mass, dims) with its source. Publish
  `PAYLOAD_ITEMS` [(name, kg, x, y, z, basis)] and `M_SDR_CORE` against `pd.M_SDR_CORE`.
* The mast gimbal LRU: F.7A's 550 g per gimbal (3 masts x `sd.M_MAST_LRU_G`, pod, drive,
  slip ring/harness) against the frame's 0.60 kg (`pd.M_MAST_GIMBAL`): build it up and
  ADJUDICATE — publish `M_GIMBAL_LRU` and the delta against the layer-1 row 'mast gimbals (2)'.
  Same for the DOM (0.30 vs 0.12 kg).
* Closure panel and harness delta: take `lam`'s and `sys`'s if they exist? No — wave 1:
  state your own class build-up and mark it for them.
* Publish the payload CG box (`GIMBAL_CG_BOX`: the x/z range the LRU's CG may sit in before
  `sd`'s pylon moment grows beyond its margin — read `sd.MS_PYLON`, `sd.PYLON_DROP`).

## 2. Power and heat per EMCON mode
* From `pd.EMCON` and F.7A's decomposition (`pd.P_MAST_ELEC_W`, 10 W RF at 35 % PA
  efficiency, CITED): electrical input per mast, per gimbal, the DOM, the core, the
  converters at a stated efficiency curve vs load. Publish `POWER_BY_MODE` {mode: W at the
  12S bus} and assert it reproduces `pd.hotel_w(mode)` for every mode (same decomposition,
  same answer — or an UPSTREAM FINDING with the number).
* Heat: electrical minus RADIATED (10 W per mast at duty, CITED, the only use of the RF
  figure) = dissipated, split tray / pylon pod / DOM. Publish `HEAT_BY_MODE`. The EMCON-3
  surge heat in 60 s as an energy for `install`.
* Inrush at a mode step (converter input capacitance at a stated class): `INRUSH_LIMIT_A`.

## 3. Mounting, cabling, connectors
* Mounting: the tray in the turret well (`sd.X_FWD_TRAY`, `sd.TRAY_ARM`), the pylon pad
  (`sd.PYLON_BOLTS`, `sd.PYLON_BOLT_D_MM`), the DOM (`sd.DOM_BOLTS`). State the interface
  drawing numbers `mfg` will use. The vibration/shock environment handed over: `sd.N_RAIL_PEAK`,
  `sd.PACK_G_LAND`, `sd.T_SLEW`.
* Cabling: coax per mast (count, a stated cable class with its loss per metre at a stated
  band as a CABLE PROPERTY, bend radius, mass per metre), CAN, 28 V feed; lengths from the
  pod/wing stations (`pd26e.X_MAST_GIMBAL`, `pd26e.Y_MAST_GIMBAL`, `pd26e.X_DOME`, the tray);
  publish `CABLE_RUNS` and a mass against `pd.M_HARNESS_DELTA`.
* Connectors (`CONNECTORS`): type class per interface, pins, mating cycles, IP rating.

## 4. Coexistence with the aircraft's own GNSS and C2
* The aircraft's GNSS antenna and the C2 receiver are at stated stations (`pd26e`
  avionics station). State the frequency separation to the CITED mast bands, the free-space
  coupling at the geometric separation (Friis at the separation — this is the AIRFRAME's
  coupling path, not a payload figure), and the isolation the airframe REQUIRES at the GNSS
  port (a stated receiver damage/desense level, cited) -> `ISOLATION_REQ_DB`, the filter the
  airframe fits on its own receivers (`RX_PROTECTION`: a stated class, insertion loss, mass).
  State plainly that the payload's actual out-of-band level is the integrator's number.

## 5. Hardware interlocks
`INTERLOCKS`: [(name, sensor, threshold, action, fail-safe state)] — TX inhibit on the
launcher (weight-on-shoe + crew key), PA over-temperature (install's sink temperature),
pack under-voltage, EMCON-0 hard line (PA supply removed by a relay, not software), gimbal
stow line before deployment (rec's R-SD-LE-11), ground RF-off distance (ops's, from the
CITED EIRP only). Each with the power it costs.

## 6. DELTA AGAINST THE 26E
Payload mass, payload power at design station, payload heat, cable mass, interfaces count.

## selfcheck()
Mass rows sum; POWER_BY_MODE reproduces pd.hotel_w(mode) per mode; heat <= electrical
in every mode and == electrical at EMCON-0; cable mass scales with length; coupling falls
with separation squared; no forbidden symbol (gain, EIRP, J/S, DF range) is computed.
