# BRIEF — module `mass` : the composed weight statement, CG, mission re-run, growth

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

(WAVE 2 — import every wave-1 module that exists with a guarded import; say which)

## 1. Compose, do not assume
* Decompose pd.MASS_ITEMS into parts built from pd symbols (so the decomposition moves
  when layer 1 moves), then substitute each layer-3 build-up for the row it replaces
  EXACTLY ONCE: lam's wing/pod/tail, install's motor and pack groups, rec's recovery
  mass, dyn's servos, sys's harness, env's heaters, isr's gimbal band, prop's prop.
  Assert in selfcheck() that with every substitution set to zero the composed
  statement reproduces pd.MTOW and pd.cg_envelope() to machine precision.
* Publish the composed MTOW, the delta per module, the basis mix (CALCULATED /
  ESTIMATED / CITED / ALLOCATED) by mass, and the composed CG envelope through
  every pd.cg_cases() fit against sd's neutral point.

## 2. What the composed mass does to the mission
* Re-run the mission BY CALLING pd.endurance_at() / pd.mission_energy() at the
  composed mass, with prop's eta and sys's hotel load if they exist. Publish the
  on-station time and whether 4 h still holds; if not, the pack growth or the
  endurance shortfall, both priced. Launch energy at the composed mass vs the rail.

## 3. Growth and balance
* A not-to-exceed table: how much growth the pack, the airframe, the empennage and the
  nose can each take before (a) the on-station requirement, (b) the aft static-margin
  gate, (c) the catapult, (d) the airbag stroke goes. Say which runs out first.
* Inertia from dyn if present.

## selfcheck()
The zero-revision sweep reproduces layer 1 exactly; every row claimed once; the
composed MTOW equals the sum of its parts; the mission re-run at layer 1's inputs
reproduces pd.T_ONSTATION_AVAIL.
