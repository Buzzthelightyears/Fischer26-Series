# BRIEF — module `rec` : reefed recovery design

The Recovery row is at 45%. Layer 2 inverted the opening shock and proved NO
flyable full-open deployment speed exists — the canopy must be reefed — then
stopped: "Missing: the reefing design itself, bridle, pickup structure, deployment
sequence." Design the whole sequence, computed. Read `recovery_report()` in layer 2
in full and import what it depends on.

## 1. Confirm the failing case first
Re-derive layer 2's finding through your own model so the page does not rest on a
claim: full-open opening force vs deployment speed against the airframe allowable,
showing the crossing speed is below stall. State it as your own result.

## 2. The reefed canopy
Choose and justify canopy type and construction (flat circular, conical, cruciform,
ringslot) for this mass, speed and packing volume. Nominal diameter; drag area
C_D*S full-open sized to the target descent rate at the recovery mass (get it from
layers 1-2, do not assume). Stage-1 reefing ratio sized so the stage-1 opening
force is within the airframe allowable at the MAXIMUM credible deployment speed;
disreef delay sized so the aircraft has decelerated enough that the stage-2 shock
also passes. Use a proper opening-shock method — Pflanz or the mass-ratio /
infinite-mass-to-finite-mass method, named, with the canopy fill constant n and its
source — not a flat 1.4 factor. Integrate the trajectory through both stages and
print the full time history: speed, load, altitude lost, per stage. Give the
envelope: max and min deployment speed and altitude, and the altitude required for
the complete sequence including drogue and disreef — the MINIMUM SAFE RECOVERY
ALTITUDE is the number the operator actually needs.

## 3. Drogue / pilot chute / extraction
Pilot chute sized against deployment-bag drag and pack friction; mortar or spring-
ejector energy required; and a geometric check that the deployment path clears the
tail (compute it from layer 1's tail arm and a stated deployment trajectory — a
canopy through the tail is the classic failure).

## 4. Bridle, risers, confluence
Layer 2 states ~6.9 kN at a pickup that is nowhere sized and calls it primary
structure. Size it: bridle geometry (single vs three-point, harness angles), leg
loads, webbing/cord selection with stated strength, joint efficiency and the safety-
factor convention for recovery textiles (name the standard), the swivel, and the
attitude the aircraft hangs at (computed from the CG and the confluence point — the
aircraft must hit the airbag on the right face, so this constrains part 5).

## 5. Airframe pickup structure
The hard point: position relative to CG and the spar carry-through, load path at
ULTIMATE recovery load (layer 2's factor convention), fitting, bolts, local laminate
reinforcement, bearing check, mass. Then the mass delta against layer 1's mass items
and whether the CG envelope still closes — recompute by calling in, do not assert.

## 6. Airbag and touchdown
Re-size against the descent rate your reefed system actually produces plus a stated
wind/gust horizontal component and a vertical gust: stroke, pressure, vent area,
blow-off pressure, the deceleration the airframe sees, and whether it is inside
layer 2's structural limit (import it) at the load-outs that can still be aboard.
Include the tip-over check from the hang attitude in part 4.

## 7. Sequence and failure modes
The full timeline in a table (engine cut, attitude, pilot chute, bag strip, stage-1
inflation, disreef, stage-2, airbag arm, touchdown, canopy disconnect in wind) with
altitude and speed at each step and the timer/sensor logic. Then an FMEA: squib
no-fire, reefing-cutter no-fire, premature disreef, bag hang-up, airbag vent
failure — cost, mitigation, redundancy required (dual cutters etc.), and the
resulting reliability target.

## selfcheck()
Opening-force method reduces to the infinite-mass result at large mass ratio; the
descent-rate/drag-area relation inverts exactly; the integrator conserves energy
without drag; reefed drag area strictly less than full-open, with consistent impulse.
