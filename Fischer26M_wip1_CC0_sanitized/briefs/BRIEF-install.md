# BRIEF — module `install` : engine installation

The Propulsion row of 26M-COMPLETION-STATUS.md is stuck at 60% because
"installation — mount, cooling airflow, exhaust, fuel head under g, vibration
isolation" does not exist. Design all of it, computed.

## 1. Engine mount and load path
Orbital 50 cc HFE (2.80 kW, 3.00 kg) at layer 1's arm. Size the mount for the
governing case among: ultimate flight load factor (import from layer 2), the
catapult acceleration case, gyroscopic + torque reaction at full power (prop polar
moment from a stated prop inertia, times the pitch/yaw rate of a max-rate turn),
thrust, and a crash/landing case. Bolt sizes, bearing, bolt-group moment, firewall
or bulkhead attachment, margin of safety printed per case.

## 2. Vibration isolation
Firing frequency from rpm and cycle, plus prop blade-passing order. Choose isolator
stiffness for a target transmissibility. Compute the mount's rigid-body natural
frequencies (vertical, pitch, roll about the engine CG, using the actual isolator
positions and engine inertias you estimate and state). Check the frequency ratio at
IDLE as well as cruise — idle is the dangerous case. Print transmissibility vs rpm
across the band. Isolator deflection under ultimate load factor with a snubber so
the mount cannot bottom out. State the risk to avionics/IMU/camera explicitly.

## 3. Cooling
Heat rejection from shaft power with a stated thermal split (fraction to
fins/coolant vs exhaust, with a source). Decide air-cooled vs liquid loop on
evidence. Size the inlet: required mass flow for an allowable head/coolant delta-T,
inlet area from a stated inlet velocity ratio, ram pressure recovery, fin/core
pressure drop from a named correlation. Check the duct flows what is needed at the
WORST case — climb at low speed and high power, not cruise. Print both. Compute
cooling drag by the momentum method and compare against the 6% allowance layer 1
assumed; if it differs, quantify the effect on the drag polar and range.

## 4. Exhaust
Muffler/tuned pipe sizing, back-pressure allowance and its power cost, exit
position, thermal clearance to composite structure, surface temperature vs the
resin's service temperature with a shielding/standoff recommendation, and the
IR/acoustic consequence stated qualitatively.

## 5. Fuel system
Tank shape and position consistent with layer 1's CG arms and volume closure
(4.60 kg of fuel; get the volume from a stated heavy-fuel density). Head available
at the pump inlet at the WORST attitude/acceleration combination in the envelope —
the negative-g pushover from layer 2's negative limit is the killer. Specify the
fix (clunk pickup, header tank, flop tube, pump type) with required pump pressure
and flow with margin over the max fuel demand from the prop match. Line sizing and
pressure drop, vent, filter, drain, crash safety.

## 6. CG effect
Recompute CG and static-margin consequence of everything you added (mount,
isolators, ducting, header tank, muffler) by calling into layer 1/2's machinery.
Report whether the CG envelope still closes, and whether installation mass exceeds
what layer 1's mass line allowed.

## selfcheck()
Cooling-flow energy balance, mass-flow continuity, frequency-ratio sanity,
bolt-group static equilibrium.
