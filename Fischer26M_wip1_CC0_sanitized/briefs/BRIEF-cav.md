# BRIEF — module `cav` : cavity aerodynamics, carrier flow field, store separation

Closes ledger item 1 (a real store definition), item 7 (CFD/tunnel for cavity drag
and separation) and the Store-separation row at 55% (missing carrier flow field and
salvo interference). Layer 1 uses CD_CAVITY = 0.10 straight from Hoerner's band;
layer 2's separation is 3-DOF from an assumed drag-line offset. Do better.
Import layer 1's store block and layer 2's `separation()` / `separation_report()`.

## 1. A defined store
Turn layer 1's asserted 420x190x170 mm, 3.5 kg store into a full engineering
definition: mass properties (CG on all three axes, Ixx/Iyy/Izz from a plausible
internal breakdown of a folded quadrotor FPV munition — battery, motors/arms,
warhead, airframe — item by item, so the inertias are DERIVED), aerodynamic
coefficients of the folded bluff body (C_D, C_L_alpha, C_m_alpha, C_m_q by
slender-body plus cross-flow drag, method cited), the drag-line offset from the CG
that drives the tumble, and the unfolding sequence timing. Then a SENSITIVITY: how
the separation outcome moves across the credible band of CG, inertia and drag-line
offset. That sensitivity is the real deliverable, because the true values need a
measurement — state that measurement requirement with acceptance numbers (the
cheapest test on the list).

## 2. A carrier flow field, computed
Write a vortex-lattice method from scratch, pure stdlib: horseshoe vortices on the
cambered wing and tail from layer 1's planform, Gauss-elimination solve, and
VALIDATE it (computed C_L_alpha vs lifting-line/Helmbold and vs layer 1's
`wing_lift_slope()`; induced drag vs the elliptic minimum and layer 1's Oswald
factor — report disagreement as a finding). Then use it for the actual downwash,
sidewash and local flow angle IN THE REGION BELOW THE FUSELAGE where stores
separate — the input layer 2's model does not have. Also compute the tail
downwash gradient and compare to the d(eps)/d(alpha) layers 1-2 assume.

## 3. Cavity aerodynamics, properly
Classify the recess by L/D (open / transitional / closed) from the actual bay
geometry and say what that means. Compute the cavity drag increment by a real
method — shear-layer/momentum plus the closed-cavity pressure-recovery model — and
compare against Hoerner's 0.10. If it differs materially, publish the corrected
value and recompute the drag polar, L/D, range and endurance through layer 1's own
`drag_polar()`. Compute Rossiter modes: tone frequencies and an estimated SPL band
inside the bay across the speed range, checked against what the payload and
avionics must survive — state the qualification requirement (a random-vibration /
acoustic spectrum) with numbers.

## 4. 6-DOF separation
Upgrade layer 2's 3-DOF to a full rigid-body separation, pitch plane at minimum,
ideally 6-DOF, using: the store inertias from part 1; the cavity shear-layer
velocity profile (the store starts in near-stagnant air and enters the free stream
over a finite time — the transient layer 2 misses); the ejector (state its design:
spring, gas or gravity, with force, stroke and resulting separation velocity); the
carrier flow field from part 2; and the store's own aerodynamics. Run the matrix:
all four stations, the full speed range, the g and bank conditions in layer 2's
envelope, and a salvo/ripple with a stated interval — including the interference of
a released store on the next, and the carrier's CG/trim transient at each release
compared against layer 2's trim authority (an untrimmable corner is a finding).
Report miss distance vs time, pitch/tumble history, airframe clearance, and the
resulting SAFE RELEASE ENVELOPE (speed band, g band, minimum interval, minimum
altitude). Layer 2 found a tumble: confirm, refute or bound it, and state its two
requirements quantitatively.

## selfcheck()
VLM must recover elliptic-wing induced drag and 2*pi*AR/(AR+2) behaviour to a
stated tolerance; the separation integrator must conserve energy in a drag-free
gravity-only limit; a store with zero aero must fall exactly 0.5*g*t^2.
