# BRIEF — module `mass` : consolidated weight statement, CG, and the design closure loop

This is the module that answers the only question that matters after eight parallel
analyses: **does the aircraft still close?**

Every layer-3 module found mass that layer 1 did not carry. Reported so far:
* `install` +0.92 kg (mount, isolators, ducting, header tank, silencer)
* `rec`     +1.32 kg (reefed canopy, mortar, bridle, pickup fitting, airbag)
* `dyn`     +0.81 kg (servos and linkages — layer 1 has NO actuation mass at all)
* `flutter` +2.32 kg (control-surface mass balance), and a bottom-up wing at 7.88 kg
            vs 5.10 budgeted and tail+boom 2.53 vs 1.35 (i.e. +3.96 kg of structure)
* `sys`     +0.67 kg (harness, alternator upgrade, avionics)
* `loft`    four items cannot sit at layer 1's arms at all
* `lam`     may publish a ply-built structural mass while you work — prefer it
Import each module and take these from its own functions where you can, rather than
from this list — the list is a summary and may be stale.

## 1. A real group weight statement
A proper indented weight statement by group (structure: wing, fuselage, empennage,
boom; propulsion: engine, installation, fuel system; systems: flight controls,
electrical, avionics, payload provisions; recovery; launch interface; useful load:
fuel, stores), each line with its source module and whether it is CALCULATED,
ESTIMATED or ALLOCATED. Print the empty weight, the operating empty weight, the
MTOW, and the growth against layer 1's published MTOW, in kg and in per cent.

## 2. The CG and the envelope, recomputed
Full CG envelope with the new masses at the arms each module actually specified,
through every release step and fuel state, exactly as layer 2 does it — call layer 2's
machinery where you can, and assert that with layer-1 masses you reproduce layer 2's
published CG_FWD/CG_AFT before applying any delta. Then the static margin across the
new envelope against layer 2's own gate. Several modules move the aft limit aft
(`dyn`: 30.5 -> 37.6% MAC; `rec`: 30.5 -> 33.8%). Combine them properly rather than
adding the deltas — they are not independent. Report whether the envelope still
closes and, if not, what ballast or what relocation closes it.

## 3. The performance re-baseline
Re-run the whole performance chain with every layer-3 correction applied at once:
* eta_prop 0.781 (from `prop`, not 0.72)
* BSFC 0.369 kg/kWh at the real cruise load (from `prop`, not 0.46)
* the alternator shaft-power charge (from `sys` and `prop` — it was never charged)
* CD_CAVITY 0.364 loaded, plus the empty-bay drag on the return leg (from `cav`)
* the true wetted area (from `loft`)
* the new MTOW from part 1
**ADJUDICATE THE RADIUS CONFLICT.** `prop` publishes 309 km and `sys` publishes
222 km, and both claim to have charged the alternator. Work out which is right, or
what each includes that the other does not, and publish ONE number with the reasoning
shown. This is the headline figure of the whole package.
Then: stall speed, catapult energy and the launch gate, climb rate, ceiling, cruise
speed, best-range and best-endurance speeds, endurance and radius, at the new MTOW.

## 4. The closure loop — does the design still work?
The gust load factor, the wing loading, the stall speed and the catapult energy all
scale with MTOW, and layer 2's structure was sized at 40.67 kg. State what the mass
growth does to each, and whether layer 2's spar, its V-n envelope and its catapult
interface are still valid — or by how much they are exceeded. If the aircraft no
longer closes at the frozen geometry, say so, and run the RESIZE: what wing area,
fuel load, or store count restores the mission, computed by iterating layer 1's own
sizing relations to convergence. Present the resized point alongside the frozen one
and state plainly which one the package should now carry.

## 5. Weight control
A weight-control plan for the build: the growth allowance convention, the reporting
cadence, who owns each line, and the not-to-exceed budget per group derived from the
closure loop above.

## selfcheck()
The statement must sum; with layer-1 masses the CG machinery must reproduce layer 2's
published envelope exactly; the resize iteration must converge and its converged point
must satisfy the same constraints it was iterated on; scaling laws must be
dimensionally consistent (assert n_gust and V_stall move the right way with mass).

Be blunt. If the honest answer is that the 26-M as published is 10-15% over its own
MTOW and the mission shrinks, publish that.
