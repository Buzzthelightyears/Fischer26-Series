# BRIEF — module `sys` : systems, electrical, datalink, FMECA

A gap the ledger does not even have a row for. Layer 1 carries one line,
ENG_ELEC_W = 250 W; layer 2 needs servos, release units, reefing cutters and a
flight-control computer that nothing has sized.

## 1. Electrical load analysis
A load table by equipment item (FCC/autopilot, IMU/AHRS, GNSS, air data, servos
with duty cycles taken from the control surfaces in layers 1-2, C2 transmitter,
video transmitter, payload, store release units and arming circuits, reefing
cutters, ignition and ECU, fuel pump, lights, heaters), each with continuous and
peak draw and a stated basis, summed PER PHASE (launch, climb, cruise, terminal,
recovery) against generator capacity. Margin per phase. If 250 W is wrong, say so
and state the alternator required.

## 2. Battery and bus architecture
Battery sized for the essential bus through a required post-generator-failure
endurance (state it and why — enough to reach a recovery point plus the recovery
sequence), including the peak transient (servo stall plus a squib firing together)
and a voltage-sag check. Bus architecture: primary/essential/battery split, what
sheds on a failure and in what order, protection ratings, wire gauges computed from
current, length and allowable voltage drop, and the resulting harness mass —
compared against layer 1's mass items, with any CG consequence reported.

## 3. Datalink and RF budget
C2 link and video/payload downlink at the design radius (take the radius from layer
1). Frequencies with justification, transmit power, antenna gains and what the
airframe allows (where an antenna can go given the loft and the store bays),
free-space path loss, atmospheric and rain margin, the radio-horizon limit at
cruise altitude — for a 3000 m aircraft that may bind before the link budget does,
so compute both and say which. Fade margin, required Eb/N0 for the modulation, data
rate. Report achievable range per link, the shortfall against mission radius, and
what closes it (relay, higher gain, lower rate).

## 4. Avionics architecture and the autopilot's job
Flight-control architecture (sensors, redundancy, failure detection). Derive the
control-loop requirements FROM the aircraft: sample rate and bandwidth relative to
the airframe's dynamic modes (if the `dyn` module's results are unavailable, derive
short-period and dutch-roll frequency estimates yourself from layer 1/2 geometry and
label them as your estimates pending that module), navigation accuracy required, and
the GNSS-denied fallback with its drift budget over the mission time.

## 5. A real FMECA
Tabulated over propulsion, electrical, flight control, structure, release, recovery,
datalink: failure mode, cause, local and end effect, detection means, severity class
(name the standard), estimated failure rate with its basis, criticality, mitigation.
Include the ones this design creates: a store hung up in the recess after a release
command, a reefing-cutter no-fire, a runaway servo, loss of C2 at maximum radius,
and an engine-out at the far point — compute the glide range from layer 1's L/D and
the cruise altitude and say whether it reaches a recovery area.

## 6. Reliability and mission success
Roll the FMECA into a mission-reliability estimate with a stated fault tree for
loss-of-aircraft and for mission-abort, assumptions named, top three drivers ranked,
and what testing would move each.

## 7. Safety and airworthiness accounting
Which requirements of the standard layer 2 cites (UL2.3 / UL5.2 — import the factor
names and honour them) apply to systems, and a compliance matrix: requirement,
means of compliance, status (complied / analysis only / open).

## selfcheck()
Load table sums to the printed totals; the link budget inverts (a computed range fed
back reproduces the assumed margin); battery energy equals the integrated load;
fault-tree probabilities bounded to [0,1] and consistent between cut-set and direct
calculation.
