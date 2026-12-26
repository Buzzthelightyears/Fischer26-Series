# BRIEF — module `dyn` : dynamic modes, hinge moments, servo sizing

The Stability & control row is at 75%: "Missing: dynamic modes (phugoid, dutch
roll, spiral), hinge moments, servo sizing." Deliver all three, computed.
Read `neutral_point()`, `stability_report()`, `control_report()`, `_cg_envelope()`,
`wing_lift_slope()` in layer 2 and IMPORT them — do not re-derive what exists.

## 1. Mass moments of inertia
Ixx, Iyy, Izz, Ixz from layer 1's actual mass items and arms plus a stated vertical
and lateral position for each item (state your z/y assumptions — they are yours,
not layer 1's), point masses plus distributed wing/fuse/tail terms. Cross-check
against radius-of-gyration correlations for the class and print both. Per load-out:
full stores, half, empty stores, empty fuel.

## 2. Dimensional derivatives and the linear models
Full longitudinal (u, w, q, theta) and lateral-directional (beta, p, r, phi) state
matrices at cruise, at V_max and near the recovery/approach condition. Take
C_n_beta, C_l_beta, lift slopes, tail volume and downwash from layer 2; estimate
what layer 2 lacks (C_m_q, C_m_alphadot, C_L_q, C_y_beta, C_n_r, C_l_p, C_n_p,
C_l_r, C_y_r) by named handbook methods — cite Etkin/Roskam/DATCOM per derivative
and mark the uncertainty.

## 3. Eigenvalues and handling qualities
Solve the 4x4 eigenproblems in pure stdlib (QR algorithm or characteristic-
polynomial root finder with complex arithmetic — NO numpy). Report short period
(omega_n, zeta, CAP if defensible), phugoid (omega_n, zeta, period, divergent?),
dutch roll (omega_n, zeta, omega_n*zeta), roll subsidence time constant, spiral
time to double/half. Grade every mode against MIL-F-8785C / MIL-STD-1797 Level
1/2/3 for the class and category you state and justify. Do it ACROSS the CG
envelope and per load-out; print the worst case. Any Level 2/3 mode or divergent
spiral becomes a stated autopilot requirement with numbers (SAS bandwidth, minimum
yaw-damper authority).

## 4. Hinge moments and servo sizing
Elevator, aileron, rudder: chord/span fractions from layer 1/2, hinge line, then
Ch_alpha and Ch_delta by a named method with the overhang/sealed-gap assumption
stated. Hinge moment at the WORST case: max deflection at V_D, the trim case at
each corner of layer 2's trim study, and a gust case. Convert to servo torque with
the linkage ratio and mechanical advantage stated, apply layer 2's SF_HINGE
(import it), and size a servo: stall torque, slew rate derived from the mode
frequencies in part 3 (state the criterion — the servo must be several times faster
than the surface's aerodynamic response), bandwidth, mass, current. Compare the
total against layer 1's servo mass line and electrical budget; report discrepancies.
Also state the control-surface mass-balance requirement and free-play limit as
requirements for the flutter module to consume.

## 5. Trim and control power, dynamic sense
Elevator for the pull-up to layer 2's limit load factor, rudder for crosswind
landing and adverse yaw, aileron for the roll-rate requirement, and the recovery
condition.

## selfcheck()
Zero-dihedral gives near-zero C_l_beta dihedral contribution; phugoid period
approaches the classical 0.138*V estimate within a stated band; eigenvalues in
conjugate pairs; the 4x4 roll mode matches the single-DOF estimate.
