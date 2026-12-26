# BRIEF — module `flutter` : aeroelasticity and fatigue

Aeroelasticity is the weakest row in the ledger at 15% — flutter was DELIBERATELY
not computed and left as a requirement (V_flutter >= the speed layer 2 derives, per
load-out, on a modal model). Compute it. Import layer 2's `spar_size()`,
`spanwise_loads()`, `tip_deflection()`, `aeroelastic_report()`, the material block
and V_D. The spar you analyse must be the spar layer 2 actually sized.

## 1. Structural model
Spanwise beam from layer 2's sized spar: EI(y) from the caps and web, GJ(y) from a
torsion box (Bredt-Batho, stating the skin thickness assumption and its source),
running mass m(y) and polar inertia I_theta(y) from structural + skin + lumped
masses at their real stations, and the elastic-axis and mass-axis chord fractions
(state and justify them — their offset drives bending-torsion flutter, so run a
sensitivity on it).

## 2. Modes
Free vibration for at least 3 bending and 2 torsion modes, pure stdlib: Rayleigh-
Ritz with assumed shapes or an FE beam with a Jacobi / inverse-iteration eigen-
solver you write. Frequencies, mode shapes at stations, generalised masses.
Cross-check mode 1 against the classical cantilever formula and against layer 2's
static tip deflection.

## 3. Flutter
Unsteady aero by Theodorsen's C(k) — implement the Bessel functions by series/
asymptotic expansion, or use a documented rational approximation (Jones's) and
state which and its error. Solve the flutter determinant by p-k or V-g, sweeping
velocity and reduced frequency, at sea level AND cruise altitude, for EVERY
load-out: 4 stores, 2, 0, and empty fuel. The stores are semi-recessed in the
FUSELAGE, so state plainly if the wing load-outs barely move wing flutter — and
then find what does. Print V-g and V-f traces, flutter speed and frequency, and
which modes coalesce, per case. Compare against layer 2's required V_flutter
(IMPORT it, do not retype). If it fails, give the fix quantitatively (torsional
stiffness, mass balance, reduced EA/CG offset) and the resulting new flutter speed.
Also: control-surface flutter (aileron and elevator rotation modes with stated hinge
stiffness and free-play, and the mass-balance mass required — a hard requirement
with a number), fin/tail flutter with the fin's own beam properties, and divergence
and control reversal recomputed from YOUR GJ rather than layer 2's crude estimate.
A disagreement with layer 2 goes in an UPSTREAM FINDING section.

## 4. Honesty
A p-k solution on an analytical beam is not a cleared flutter envelope. State the
GVT requirement: what is measured, the correlation criterion (frequency bands and
mode-shape MAC), and the flight-flutter-test build-up with acceptance criteria.
Numbers, not adjectives.

## 5. Fatigue
Layer 2 leaves it entirely as a requirement. Build a load spectrum from the mission
(catapult launches, gust exceedances over the mission duration, manoeuvre spectrum,
release transients, recoveries per sortie), rainflow-count or bin it, then Miner
damage against S-N for (a) the composite spar cap in compression-dominated cycling
and (b) the metallic catapult-shoe fitting and its bolts — state the S-N source and
the scatter/life factor. Give a safe life or a damage-tolerance statement, the
inspection interval that follows, and the coupon programme with coupon count,
stress levels and acceptance criteria.

## selfcheck()
Modal orthogonality; frequency convergence with element count; C(k) -> 1 as k -> 0
and -> 0.5 as k -> inf; flutter speed must RISE with torsional stiffness and FALL
with aft mass-axis offset — assert both perturbations.
