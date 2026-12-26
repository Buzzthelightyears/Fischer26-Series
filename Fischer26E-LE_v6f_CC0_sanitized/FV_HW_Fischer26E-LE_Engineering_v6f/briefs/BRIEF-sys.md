# BRIEF — module `sys` : electrical load by phase and mode, the nose bus, the aircraft's own links, FHA, matrix

> **Rights.** The Fischer 26E-LE drone and the Fischer 26 family designs were invented by **Jan Fischer**. All rights in them, and in this document, are owned by **Fischer Ventures EOOD, Bulgaria** (owner: Jan Fischer). Proprietary; all rights reserved (see `PROPRIETARY-NOTICE.md`).
>
> **Права.** Дрон Fischer 26E-LE і конструкції сімейства Fischer 26 винайшов **Ян Фішер**. Усі права на них і на цей документ належать **Fischer Ventures EOOD, Болгарія** (власник: Ян Фішер). Пропрієтарно; усі права захищено (див. `PROPRIETARY-NOTICE.md`).

## 1. Load by phase and EMCON mode
* Build the load by item and phase from `pd.HOTEL_BASE_ITEMS`, `pd.EMCON`, `pd.P_CORE_W`,
  `pd.P_GIMBAL_SERVO_W`, with `sys26e`'s converter model and duty cycles: pre-launch, launch,
  climb, station per mode (0/1/2/2-all-six/3), descent, post-landing. Assert the station
  figure reproduces `pd.hotel_w(mode)` or publish the UPSTREAM FINDING with the number.
  Hand layer 1 the corrected steady figure BY CALLING `pd.mission(hotel=...)` if it differs.
* The nose bus and the pylon feeds (if `install` exists use its gauge; else state a class):
  harness delta mass against `pd.M_HARNESS_DELTA`; `HARNESS_DELTA_ROWS`.
* BMS for a 22P pack with a 4-string forward module on separate sense (layer 1's; the adopted
  aircraft is 12S21P with 3 forward strings, owner ruling 2026-10-06): balancing, SOC, the
  charger (kW, hours for 5,170 Wh on a stated field charger; the generator fuel per sortie).

## 2. The aircraft's OWN links (in scope: they are the aircraft's)
* C2/telemetry: the direct-RF link at `pd.LINK_RANGE_KM` with `pd.LINK_TX_RF_W` — a Friis
  budget at a stated band with CITED antenna gains (F.7LE §4) against the ledger's
  `pd.LINK_MARGIN_DB_LEDGER` (5.97 dB): does it reproduce? Radio horizon from 1,000 m AGL.
  Starlink is gone: say what that removes (the 26E's `sys26e` Starlink section is not
  called) and what the loss-of-link logic now depends on (one path).
* GNSS: the receiver and antenna station; the coexistence REQUIREMENT the airframe places
  on any emitter (`ISOLATION_REQ_DB` from `pay` if present, else state the class figure and
  mark it). Nothing about the payload's links.

## 3. Aeroservoelastic
Roll loop bandwidth vs the wing mode (`flutter`'s if present, else `sd26e`/`flutter26e`'s
band) at the new plant — the ceiling for `fcs`.

## 4. Safety and the matrix
* FHA at the top level: loss of thrust (glide from 1,000 m AGL: `pd` prints 14.9 km), loss
  of C2 (no Starlink fallback now), pack thermal runaway (a 22P pack with a module in the
  nose: the energy, the propagation path between modules), gimbal/pylon release in flight,
  recovery failure; stated rates, the objective, where the design stands.
* Requirements matrix: every R-PD-*, R-SD-* of the 26E that still applies to a common part,
  every R-LE-*, R-SD-LE-n, and your own, with owner and status; count them.

## 5. DELTA AGAINST THE 26E
Station hotel per mode, harness mass, link count, FHA rate, requirement count.

## Round 2 note
Roll gate: MIL-F-8785C para 3.3.1.2 roll-mode time constant, Level 1, Class I by analogy, manned
scope; strictest is Category C (launch/recovery) tau <= 1.0 s, band 1.00 to 6.07 rad/s; Category B
floor 0.71 rad/s reported separately. STANAG 4671 starts at 150 kg; STANAG 4703 / AEP-83 (UL.42, UL.46, UL.47,
UL.50.2) is the binding qualitative code; Cotting 2010 and Kim 2016: manned limits do not transfer
directly; Category A (reconnaissance) caveat stated.

## Round 4 note (2026-10-06)
Roll gate primary sources read (owner supplied): MIL-F-8785C para 3.3.1.2 Table VII p.23 (Class I
Cat A 1.0/1.4/10 s, Cat B 1.4/3.0/10, Cat C 1.0/1.4/10 for Levels 1/2/3; Cat C = TO, CT, PA, WO, L;
'launch, recovery' is the package's analogy) and MIL-HDBK-1797 4.5.1.1 Table XXIV p.522. The handbook
finds no strong evidence for letting the limit grow with size (p.523-524), notes roll ratcheting above
1/tau_R of 3 rad/s (p.533; airframe 10.94, band top 6.07, flown 4.03 rad/s all above it, information
only: the loop flies without a pilot) and says 'Remotely piloted vehicles are not covered' (p.836): the
UAV use stays an analogy. D7 ruling (owner-delegated): the aircraft's own C2 datalink is a platform
item, not the RF payload; `C2_LINK` keys renamed to `radiated_power_dbm` / `ant_gain_dbi`; the scope
test (dict keys, subscripts, kwargs, getattr names) has an empty `D7_KEY_ALLOWLIST` and no known hits.

## selfcheck()
Phase loads sum from items; the Friis case reproduces a closed form; the harness mass is
positive and scales with length; no duplicate IDs; at the 26E's items `sys26e`'s station
load is reproduced.
