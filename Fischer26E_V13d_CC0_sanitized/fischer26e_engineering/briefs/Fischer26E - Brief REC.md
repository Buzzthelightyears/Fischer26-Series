# BRIEF — module `rec` : reefed parachute, opening shock, airbag, drift, recovery mass

Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.


Closes R-SD-REEF, R-SD-REC-MASS and R-SD-GIMBAL-LAND. Layer 2 sizes a cross canopy
(sd.canopy_area()) and shows a full-open deployment is flyable only below 0.77 V_S1.

## 1. The canopy and the reefing schedule
* Cross canopy, C_D from Knacke table 5-2; the sizing at pd.RECOVERY_SINK_V at the
  1,500 m field at pd.MTOW — at the mass YOU converge, not layer 1's.
* Opening shock by the infinite-mass bound AND a finite-mass integration (Knacke
  ch. 5, a stated inflation law) at V_D, at V_C and at 1.1 V_S1. Solve the reefing
  ratio so that stage 1 is at or below sd.N_LIMIT_POS at V_D; disreef delays each at
  the largest area the bound permits at the speed the aircraft has reached; state
  the number of stages and cutters. Say plainly that the reefed drag-area law for a
  CROSS canopy has no published source (Knacke 5-72 is solid flat circular) and write
  the drop-test requirement with its acceptance number.
* Bridle, riser, swivel, pilot chute, deployment bag, mortar or spring: sized at the
  peak with stated factors; the hang geometry and the attachment stations on the pod
  (the aircraft must hang level with the turret UP-range of the contact point).

## 2. The airbag, and the gimbal under it
* Airbag stroke and volume for pd.MTOW at the sink speed against the gimbal's assumed
  6 g (sd.GIMBAL_G_LAND); vent sizing; inflator mass; the turret retract vs qualify
  decision priced both ways (R-SD-GIMBAL-LAND).
* The pack: 20.9 kg landing at the airbag g through the pack retention — check it
  against sd.joint_report()['P_crash'].

## 3. Where it lands
* Descent time from 3,200 m AGL at the sink speed and the drift under a stated wind
  profile (3,200 m of wind at altitude is a LOT of drift): the recovery footprint
  radius vs wind; the minimum safe deployment altitude from a V_D upset and from
  level cruise, integrated.

## 4. The mass fixed point
* The canopy is sized by the mass it lowers and its own mass is part of that mass:
  converge it. Publish the recovery system mass, station, and the delta against
  layer 1's REC_FRAC row (name it), and the CG consequence through pd.statement().

## selfcheck()
Canopy area linear in mass; reefed peak <= full-open peak; the finite-mass shock is
below the infinite-mass bound; the fixed point reproduces itself; drift scales with
descent time.
