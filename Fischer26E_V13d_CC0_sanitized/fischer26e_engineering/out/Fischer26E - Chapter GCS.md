<a id="fischer26e-gcs"></a>
<!-- page: /chapters/fischer26e-gcs.html | slug: fischer26e-gcs -->

```yaml
id: "F.E-GCS"
title: Fischer 26E — The ground control station definition
cluster: FISCHER26
source: /chapters/fischer26e-gcs.html
depends_on: ["F.E-SYS", "F.E-OPS", "F.E-ICD", "F.E-MODES", "F.E-NAV", "F.E-AJ"]
related: ["F.E-HARD", "F.E-RELAY"]
influences: []
status: reference
trl: 2
owner: "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved."
```

## Fischer 26E — The ground control station definition

*Source page:* `/chapters/fischer26e-gcs.html`
*Ref:* Fischer Ventures EOOD // FISCHER 26 ISR // F.E-GCS
*Owner:* Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.
*Summary:* The station every earlier module names and none defines: the links that terminate at it, the five seats and which of `modes`' fifteen commands each may issue, the eight display pages, the power and mast, the emission discipline, and the ASSUMED set-up times. Computed by `fischer26e_gcs.py`; this page is generated from it.

> **KEY TAKEAWAY:** 5 seats own the 15 commands of `modes` between them with no overlap; the C2 link reaches 246 km to the station height from a 10 m mast but is rear-area only; the station is a fleet mesh node and goes silent with the aircraft. No function returns the aircraft to the launch site (R-GCS-3). Set-up 20 min and the 84 kg kit are ASSUMED (R-GCS-1).

### Seats and commands

| seat | role | commands | watches |
|---|---|---|---|
| 1 mission commander | owns the sortie: plan, origin, arm decision, early recovery, the time ceiling | UPLOAD mission / rally / fence, SET ORIGIN, ARM, RECOVER NOW, DEPLOY NOW | state machine, energy, ceiling clock |
| 2 aircraft operator | flies the plan: HOLD / GOTO / RESUME, the rally re-plan, the failsafe matrix | HOLD, RESUME, GOTO, RE-PLAN RALLY, MODE OVERRIDE to FBWA | attitude, nav solution, failsafes, link quality |
| 3 sensor operator | turret and mapping: cue, track, record, the mapping legs | GIMBAL, MAPPING LEG accept / defer | video, map progress, storage |
| 4 comms / mesh | the node, the backhaul, the emission discipline, the relay customers | EMCON, RADIO TIER / POWER | mesh topology, J/S, backhaul state |
| 5 ground chief | launcher, recovery team, packs, chargers, genset | RAIL ABORT | rail pressure, pack SoC, charger queue, weather |

### Links at the station

| link | carrier | terminates at | carries | when |
|---|---|---|---|---|
| C2 | 915 MHz, 1 W, 10 m mast 12 dBi | GCS laptop (MAVLink2 signed) | command, telemetry | rear-area link only; horizon 246 km to the station height; loss = Continue |
| mesh | Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W | GCS mesh node | telemetry mirror, product, relay traffic | ground reach 87 km to a mast; the station's node is one of the fleet's; silent sortie: off |
| backhaul | Starlink Mini, 12 Mbit/s up | GCS router | product to the rear, map tiles in | ground terminal at the GCS; in-motion terms unresolved (R-NAV-8) |
| RC | handset, 3 km LOS | handset | FBWA hand flying, mode switch | flight test only; never carried in operations (modes) |

### Display pages

| page | must show | demanded by |
|---|---|---|
| state | the 11-state machine with time in state and the ceiling countdown | modes STATES; nav ceiling 2.97 h |
| energy | pack Wh remaining vs the rally energy line, the 1.5 h requirement clock | modes E_RALLY 174 Wh |
| navigation | active EKF source set, DR time since last fix, position sigma, rally zone radius | nav ZONE, DR 9.2 km at station end |
| links | C2 RSSI, mesh neighbours and rate, backhaul up/down, J/S estimate | aj J/S tolerance -0.5 dB |
| failsafes | the 17-row matrix with each trigger's live value | modes FAILSAFES |
| map | aircraft, orbit, fence, rally point, relay customers, no-fly polygon | modes fence/rally upload |
| recovery | canopy sequence state, surface wind at the rally, airbag arm | rec release 290 m |
| sensor | video, turret state, mapping coverage, onboard storage | isr, hard MAP_GB |

### Requirements

- **R-GCS-1** [operator] Measure the set-up and tear-down times in the field trial; 20 / 15 min are ASSUMED.
- **R-GCS-2** [programme] Select the GCS software (Mission Planner or QGroundControl, MAVLink2 signed per icd) and build the eight display pages of section 3 as plugins or custom widgets; the failsafe and state pages do not exist in either stock product.
- **R-GCS-3** [operator] No GCS function shall command a return to the launch site; RTL resolves to the rally point (nav). The GCS may relocate after launch and the aircraft is never told where it went.
- **R-GCS-4** [programme] The station is a fleet mesh node: its emission is governed by the same discipline as the aircraft's (aj, hard); the silent sortie leaves it with no emitter on.

### Assumptions (not derived or cited)

- T_SETUP_MIN 20, T_TEARDOWN_MIN 15: class figures, R-GCS-1
- KIT 84 kg: class masses of a two-laptop station
- seat-to-command mapping: an operating concept, not a tested procedure

### Listing
```
FISCHER 26E — LAYER 3 `gcs`: THE GROUND CONTROL STATION DEFINITION (revision 13)

============================================================================================
0. SUMMARY — the ground control station
============================================================================================
  5 seats, 4 links terminating at the station, 8 display pages, 400 W from a 10 kVA genset (9.6 kWh/day), kit 84 kg; set-up 20 min (ASSUMED)

============================================================================================
1. LINKS
============================================================================================
  C2        915 MHz, 1 W, 10 m mast 12 dBi                   -> GCS laptop (MAVLink2 signed)
            carries command, telemetry; rear-area link only; horizon 246 km to the station height; loss = Continue
  mesh      Tier B (full power): Silvus SC4480 class, 2.4 GHz, 8 W -> GCS mesh node
            carries telemetry mirror, product, relay traffic; ground reach 87 km to a mast; the station's node is one of the fleet's; silent sortie: off
  backhaul  Starlink Mini, 12 Mbit/s up                      -> GCS router
            carries product to the rear, map tiles in; ground terminal at the GCS; in-motion terms unresolved (R-NAV-8)
  RC        handset, 3 km LOS                                -> handset
            carries FBWA hand flying, mode switch; flight test only; never carried in operations (modes)

============================================================================================
2. SEATS
============================================================================================
  1 mission commander    owns the sortie: plan, origin, arm decision, early recovery, the time ceiling
            commands: UPLOAD mission / rally / fence, SET ORIGIN, ARM, RECOVER NOW, DEPLOY NOW; watches: state machine, energy, ceiling clock
  2 aircraft operator    flies the plan: HOLD / GOTO / RESUME, the rally re-plan, the failsafe matrix
            commands: HOLD, RESUME, GOTO, RE-PLAN RALLY, MODE OVERRIDE to FBWA; watches: attitude, nav solution, failsafes, link quality
  3 sensor operator      turret and mapping: cue, track, record, the mapping legs
            commands: GIMBAL, MAPPING LEG accept / defer; watches: video, map progress, storage
  4 comms / mesh         the node, the backhaul, the emission discipline, the relay customers
            commands: EMCON, RADIO TIER / POWER; watches: mesh topology, J/S, backhaul state
  5 ground chief         launcher, recovery team, packs, chargers, genset
            commands: RAIL ABORT; watches: rail pressure, pack SoC, charger queue, weather

============================================================================================
3. DISPLAYS
============================================================================================
  state       the 11-state machine with time in state and the ceiling countdown  [modes STATES; nav ceiling 2.97 h]
  energy      pack Wh remaining vs the rally energy line, the 1.5 h requirement clock  [modes E_RALLY 174 Wh]
  navigation  active EKF source set, DR time since last fix, position sigma, rally zone radius  [nav ZONE, DR 9.2 km at station end]
  links       C2 RSSI, mesh neighbours and rate, backhaul up/down, J/S estimate  [aj J/S tolerance -0.5 dB]
  failsafes   the 17-row matrix with each trigger's live value  [modes FAILSAFES]
  map         aircraft, orbit, fence, rally point, relay customers, no-fly polygon  [modes fence/rally upload]
  recovery    canopy sequence state, surface wind at the rally, airbag arm  [rec release 290 m]
  sensor      video, turret state, mapping coverage, onboard storage  [isr, hard MAP_GB]

============================================================================================
4. POWER AND MAST
============================================================================================
  400 W continuous; mast 10 m, 12 dBi; radio horizon to 3,200 m AGL 246 km (C2 reaches less: sys c2_budget); mesh ground reach 87 km

============================================================================================
5. EMISSION DISCIPLINE
============================================================================================
  C2 915 MHz    pre-launch: on for upload and arming; airborne: receive-only unless a command is issued; no periodic uplink; silent: off
  mesh node     pre-launch: on; airborne: on: the station is a fleet node; may be relocated after launch; silent: off
  Starlink      pre-launch: on; airborne: on; silent: off, or relocated to the rally
  RC handset    pre-launch: flight test only; airborne: flight test only; silent: n/a

============================================================================================
6. SET-UP (ASSUMED)
============================================================================================
  2 x ruggedised laptop, GCS software        6.0 kg
  1 x C2 radio + 10 m mast + Yagi           12.0 kg
  1 x mesh node + omni                       2.5 kg
  1 x Starlink Mini + router                 2.0 kg
  1 x genset + fuel for a day               45.0 kg
  1 x RC handset (flight test)               1.0 kg
  1 x cases, cables, spares                 15.0 kg
  relocate = 35 min; Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

============================================================================================
REQUIREMENTS
============================================================================================
  R-GCS-1 [operator] Measure the set-up and tear-down times in the field trial; 20 / 15 min are ASSUMED.
  R-GCS-2 [programme] Select the GCS software (Mission Planner or QGroundControl, MAVLink2 signed per icd) and build the eight display pages of section 3 as plugins or custom widgets; the failsafe and state pages do not exist in either stock product.
  R-GCS-3 [operator] No GCS function shall command a return to the launch site; RTL resolves to the rally point (nav). The GCS may relocate after launch and the aircraft is never told where it went.
  R-GCS-4 [programme] The station is a fleet mesh node: its emission is governed by the same discipline as the aircraft's (aj, hard); the silent sortie leaves it with no emitter on.

  selfcheck: 13 assertions passed.

============================================================================================
ASSUMPTIONS THAT ARE NOT DERIVED OR CITED
============================================================================================
  * T_SETUP_MIN 20, T_TEARDOWN_MIN 15
      class figures, R-GCS-1
  * KIT 84 kg
      class masses of a two-laptop station
  * seat-to-command mapping
      an operating concept, not a tested procedure

```
