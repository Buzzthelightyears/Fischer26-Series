#!/usr/bin/env python3
"""
Fischer 26-M — PRELIMINARY DESIGN, FOUNDATION LAYER
===================================================

Geometry, drag, weight-and-balance, propulsion match, and corrected performance
for the 26-M FPV carrier. Re-runnable: every number below is computed here, and
the page text is generated from this file rather than typed alongside it.

WHAT THIS IS
------------
A preliminary design (PDR level). It fixes the external geometry, produces a
real drag polar, closes the weight and balance with a CG envelope, matches a
propeller to a specific published engine, and re-derives performance from those.
It is the layer everything downstream needs and the layer the encyclopedia did
not have: the previous material sized masses and energies against an *assumed*
L/D and an *assumed* propeller, with no geometry under either.

WHAT THIS IS NOT
----------------
Not a manufacturing package. There are no drawings, no GD&T, no layup schedules,
no tooling and no acceptance test here, and detail design still sits between this
and cutting parts. Structures, stability derivatives and separation are the next
layer and are deliberately NOT in this file — they depend on these numbers, and
committing to them before this is reviewed would propagate any error here.

METHOD AND SOURCES
------------------
Component drag build-up follows the standard flat-plate/form-factor method
(Raymer, *Aircraft Design: A Conceptual Approach*, ch. 12). Airfoil data is NACA
4415 from Abbott & von Doenhoff, *Theory of Wing Sections* — wind-tunnel data,
not XFOIL, chosen partly for that reason. Engine data is manufacturer-published
and cited inline. Anything assumed rather than derived or cited is marked
ASSUMED in the output and listed at the end.

DESIGN DECISIONS FIXED BY THE OPERATOR (2026-08-24)
---------------------------------------------------
* stores semi-recessed in the fuselage, not on exposed pylons
* recovery by parachute + airbag
* a specific published engine, sized and justified here

TWO REQUIREMENTS RE-ISSUED HERE AFTER THE RE-BASELINE (R-PD-VC, R-PD-CG)
------------------------------------------------------------------------
The move from 40.67 to 52.22 kg broke two things that only this layer can fix,
because both are configuration choices and neither belongs to the module that
found them.

* R-PD-VC, section 5. The design cruise speed of 30 m/s at 3,000 m was written
  against the 40.67 kg aeroplane and never re-checked. `prop` shows maximum
  level speed at the new mass is 29.51 m/s and the engine load fraction at
  30 m/s is 1.02 — a power failure written as a number. Vc is now DERIVED as
  0.9 Vh from this file's own polar and its own lapsed power with the
  alternator charged, which is the FAR-23.335(a)(3) construction for an
  aeroplane whose Vh is below the usual Vc floor. The propulsion was NOT
  changed to chase the old number; the reasoning, including the priced and
  rejected geared propeller, is in section 5.

* R-PD-CG, sections 2 and 4b. `rec` converges the recovery system's own mass
  fixed point and lands 0.563 kg above what this file was carrying, which took
  the aft static margin below layer 2's 5% gate. The wing station is reopened
  from 14 to 35 mm — the least shift, rounded up to the next 5 mm of layout,
  that holds the gate at BOTH ends of the neutral-point band layer 2 publishes.
  It is solved, not chosen: see `wing_shift_to_close()` and the assertions in
  `selfcheck()`, which fail this file loudly if the statement ever moves again.
"""
import math

# ─────────────────────────────────────────────────────────────── constants
G0 = 9.80665
RHO_SL, T_SL, P_SL = 1.225, 288.15, 101325.0
MU_SL = 1.789e-5
R_AIR, LAPSE, GAMMA = 287.053, 0.0065, 1.4


def isa(h):
    """ISA density, temperature and dynamic viscosity at altitude h (m)."""
    T = T_SL - LAPSE * h
    p = P_SL * (T / T_SL) ** (G0 / (R_AIR * LAPSE))
    rho = p / (R_AIR * T)
    mu = MU_SL * (T / T_SL) ** 1.5 * (T_SL + 110.4) / (T + 110.4)   # Sutherland
    return rho, T, mu


CRUISE_ALT = 3000.0
RHO_CR, T_CR, MU_CR = isa(CRUISE_ALT)
# V_CRUISE_DESIGN — the design cruise speed layer 2 builds the V-n on — used to
# sit HERE, as a bare 30.0 written against a 40.67 kg aeroplane. It is now
# DERIVED in section 5, after the mass statement and the lapsed power that
# decide it, so that it can never again survive a re-baseline unchanged. See
# `max_level_speed()` and R-PD-VC.

# ────────────────────────────────────────────────────────── 1. requirements
STORES_N = 4
STORE_MASS = 3.5          # kg each, mid load-out — F.M spec table ("8-9in/2 kg")
STORE_MASS_TOTAL = STORES_N * STORE_MASS          # 14.0 kg

# ───────────────────────────────────────────────────────────── 2. geometry
# Wing loading is set by the catapult, not by cruise: launch kinetic energy goes
# as m*v_to^2 and v_to goes as sqrt(W/S), so every kg/m^2 costs energy on a rail
# that is already the largest ground installation in the family.
S_REF = 2.50              # m^2  wing reference area
AR = 10.0                 # aspect ratio — endurance-biased, still catapult-able
B_SPAN = math.sqrt(AR * S_REF)                     # 5.00 m
TAPER = 0.55              # near-elliptic loading without a curved trailing edge
C_ROOT = 2 * S_REF / (B_SPAN * (1 + TAPER))
C_TIP = C_ROOT * TAPER
MAC = (2 / 3) * C_ROOT * (1 + TAPER + TAPER ** 2) / (1 + TAPER)
Y_MAC = (B_SPAN / 6) * (1 + 2 * TAPER) / (1 + TAPER)

TC_WING = 0.15            # NACA 4415 — thickness set by spar depth and bay volume
XC_MAX_T = 0.309          # chordwise position of max thickness, NACA 44xx
SWEEP_C4 = 0.0
# 2.0 deg, not 3.0. A high wing already contributes effective dihedral, and the
# layer-2 check showed 3 deg took |Cl_beta/Cn_beta| to 1.59 — dutch-roll prone.
# At 2 deg the ratio is ~1.07, comfortably inside the usual band.
DIHEDRAL = 2.0            # deg — high wing already supplies effective dihedral
INCIDENCE = 2.0           # deg — wing set near cruise alpha so the fuselage flies level
TWIST = -2.0              # deg washout — keeps the tip flying at the root's stall

# Airfoil, from Abbott & von Doenhoff wind-tunnel data, corrected to design Re
CLMAX_2D_RE3E6 = 1.45     # NACA 4415, Re 3e6, smooth
CM0_AIRFOIL = -0.09       # quarter-chord pitching moment
A0_2D = 6.0               # per rad, 2-D lift-curve slope (~0.105/deg)

# ─────────────────────────────────────────────── the store, defined not asserted
# The first pass asserted a frontal AREA (0.050 m^2) and a recess DEPTH (0.18 m)
# independently. Together they implied a store 300 mm tall and 167 mm wide, and two
# of those abreast need 334 mm inside a 340 mm fuselage — 6 mm for two skins and a
# keel. The payload did not fit, and nothing in the file could notice, because no
# dimension was ever written down. Define the store, then derive everything from it.
STORE_L, STORE_W, STORE_H = 0.42, 0.19, 0.17      # m, 9in-class quad, arms folded
STORE_FRONTAL = STORE_W * STORE_H                  # 0.0323 m^2 — DERIVED
STORE_BURY = 0.60                                  # fraction of store depth recessed
STORE_EXPOSED = 1.0 - STORE_BURY                   # fraction still in the flow
RECESS_DEPTH = STORE_BURY * STORE_H

# ─────────────────────────────────────────────── fuselage, sized by what it holds
# Four stores, two abreast x two tandem. Width is set by the pair plus a centre keel
# and two skins; length by the tandem pair plus the nose (engine, fuel) and tail
# (recovery) bays; depth by the recess plus the spar box plus structure.
KEEL_W, SKIN_T = 0.040, 0.005
# the share of the fuselage length the payload bay may occupy, once the nose bay
# (engine, fuel) and the tail bay (recovery) are allowed for. It was typed as a
# bare 0.55 at three sites in volume_closure() and volume_report() — house rule 2
# in the file that states it, and the same shape as trap 1 in the cross-audit.
BAY_L_FRAC = 0.55
# F-17. This was 0.10 m, and STORE_ARMS below place the two tandem rows 420 mm
# apart on a 420 mm store — a gap of exactly ZERO. The volume check and the
# weight-and-balance described two different aircraft and only one of them can
# be built. The arms are the ones every downstream module has used, so the gap
# is corrected to what they imply, not the other way round.
BAY_GAP_L = 0.0
W_FUSE = 2 * STORE_W + KEEL_W + 2 * SKIN_T
L_FUSE = 2.30
H_FUSE = 0.32
D_FUSE_EQ = math.sqrt(4 * W_FUSE * H_FUSE / math.pi)   # equivalent round diameter

# Tail, sized by volume coefficient (Raymer table 6.4) and then CORRECTED by the
# layer-2 stability check, which is the point of having a layer 2:
#   Vh 0.55 put the neutral point at 54.3% MAC and the static margin at 35.4% at
#   the forward CG — excessively stable, which costs trim drag and pitch response
#   for nothing. Vh 0.38 gives a 26.3%/14.7% margin across the CG envelope.
#   Vv 0.040 was in band once the fuselage yaw term was estimated properly, but
#   0.045 buys margin on a body that is destabilising in yaw and carries a large
#   dorsal mast.
VH, VV = 0.38, 0.045
L_TAIL_0 = 1.55           # DESIGN arm, wing quarter-chord to tail quarter-chord
#
# ── the wing station, moved aft by the CG closure package ──────────────────
# `fischer26m_mass.py` composes the eight layer-3 mass revisions into ONE
# statement, takes the moment once, and finds the aft CG at 50.67% MAC against a
# neutral point of 45.23% — a static margin of MINUS 5.44% in exactly the two
# stores-expended states the aircraft recovers in. It then sizes four fixes and
# adopts the package with the least disturbance:
#     F1  elevator and rudder servos to the wing station  (free; `dyn`'s own
#         recommendation, 0.583 kg from x = 2.30 m to the carry-through frame)
#     F2  control-surface balance horns lengthened to 100 mm  (free, and it
#         SAVES 0.59 kg, because m = S_beta / r)
#     +   an aft move of the wing station, the residual, by bisection on the aft
#         static margin with the neutral point re-evaluated at the shortened
#         tail arm.
# All three are applied in this file: F1 and F2 in MASS_ITEMS, the shift here.
# It is NOT free either: the empennage does not move, so the tail arm shortens
# by the same amount and the neutral point comes forward with it.
#
# R-PD-CG — WHY THE SHIFT IS 35 mm AND NOT THE 14 mm THIS FILE USED TO CARRY.
# `fischer26m_rec.py` solves the recovery system's own mass fixed point (the
# canopy is sized by the mass it lowers, and its own mass is part of that mass)
# and converges on 3.933 kg against the 3.370 kg this file was carrying. The
# +0.563 kg is genuinely additional, it lives at x 1.18 m, and at the old 14 mm
# shift it took the aft static margin to +4.53% against layer 2's 5% gate. That
# failure is published by `rec` as R-REC-CG-1, which sizes three ways out and
# adopts none, because the choice belongs to the composed weight statement —
# which is this file. It is taken here:
#   (a) REJECTED — carry the pack further forward. `mass` section 2b already
#       sized exactly this as fix F3 (2.90 kg from x 1.17 to 0.86 m, dorsal
#       mortar) and rejected it: it invalidates `rec`'s bridle hang geometry,
#       its mortar reaction path and its pack-volume closure.
#   (b) REJECTED — nose ballast. 0.099 kg buys the gate on the handbook
#       downwash and NOTHING at the other end of the published neutral-point
#       band; closing both ends costs 0.558 kg of lead, 1.07% of MTOW, spent in
#       an aeroplane whose service ceiling is 129 m above its own cruise
#       altitude and whose launch climb gradient is 0.084 against a 0.08 gate.
#       Ballast is the one fix that costs the two margins that are thinnest.
#   (c) ADOPTED — reopen the wing station. It costs no mass at all. It costs
#       tail arm, and that cost is computed rather than waved at: see
#       `wing_shift_to_close()` and the assertions in `selfcheck()`.
# The number is the LEAST shift that holds layer 2's 5% aft-static-margin gate
# on BOTH ends of the neutral-point band layer 2 publishes — the handbook
# downwash gradient AND `cav`'s vortex-lattice gradient — rounded up to the next
# 5 mm of layout. That is 33.1 mm computed, 35 mm adopted. Sizing to the
# pessimistic end of a band the package itself calls "a live disagreement, not a
# margin" is the difference between a closure and a knife edge.
WING_X_SHIFT_L1 = 0.014   # m, the shift this file carried before `rec`'s
#                           convergence residual arrived — kept so the change is
#                           visible and so the rejected alternatives can be
#                           priced against the station they were priced at
WING_X_SHIFT = 0.035      # m aft — the CG closure residual, PROVED by
#                           wing_shift_to_close() in section 4b and asserted in
#                           selfcheck()
L_TAIL = L_TAIL_0 - WING_X_SHIFT      # EFFECTIVE arm after the wing moved
# The surfaces are sized on the DESIGN arm and then frozen: moving the wing does
# not enlarge the tailplane, it devalues it, and that is what VH_EFF says.
S_HT = VH * S_REF * MAC / L_TAIL_0
S_VT = VV * S_REF * B_SPAN / L_TAIL_0
VH_EFF = S_HT * L_TAIL / (S_REF * MAC)
VV_EFF = S_VT * L_TAIL / (S_REF * B_SPAN)
AR_HT, AR_VT = 4.5, 1.5
TC_TAIL = 0.10

# Control surfaces, conventional fractions
FRAC_AILERON_C, FRAC_AILERON_B = 0.25, 0.38
FRAC_ELEVATOR_C, FRAC_RUDDER_C = 0.35, 0.35


def geometry_report():
    print("=" * 74)
    print("1. GEOMETRY — frozen")
    print("=" * 74)
    print(f"  wing area S            {S_REF:6.3f} m^2")
    print(f"  span b                 {B_SPAN:6.3f} m        AR {AR:.1f}")
    print(f"  root / tip chord       {C_ROOT:6.3f} / {C_TIP:.3f} m   taper {TAPER}")
    print(f"  MAC                    {MAC:6.3f} m   at y = {Y_MAC:.3f} m from centreline")
    print(f"  airfoil                NACA 4415 (t/c {TC_WING:.0%}), washout {TWIST:.1f} deg")
    print(f"  dihedral / incidence   {DIHEDRAL:.1f} / {INCIDENCE:.1f} deg")
    print(f"  fuselage               {L_FUSE:.2f} x {W_FUSE:.2f} x {H_FUSE:.2f} m"
          f"  (equiv. dia {D_FUSE_EQ:.3f} m, fineness {L_FUSE/D_FUSE_EQ:.2f})")
    print(f"  horizontal tail        {S_HT:6.3f} m^2   Vh {VH:.3f} as sized,"
          f" {VH_EFF:.3f} effective")
    print(f"  vertical tail          {S_VT:6.3f} m^2   Vv {VV:.3f} as sized,"
          f" {VV_EFF:.3f} effective")
    print(f"  tail arm               {L_TAIL:6.3f} m   of a {L_TAIL_0:.3f} m design arm"
          f" — the wing station moved {WING_X_SHIFT*1000:.0f} mm aft (see section 4)")
    print(f"  aileron                {FRAC_AILERON_C:.0%} chord over {FRAC_AILERON_B:.0%} semi-span")
    return dict(S=S_REF, b=B_SPAN, mac=MAC, S_ht=S_HT, S_vt=S_VT)


FUEL_MASS = 4.60          # kg, mission fuel — referenced everywhere, defined once
ENG_MASS = 3.00           # kg, engine dry — manufacturer-published, cited in section 5
#
# ══ THE STRUCTURAL AND SYSTEM MASSES, RE-BASELINED FROM LAYER 3 ══════════════
# F-08, F-20, F-31, F-01. What used to be here was a three-line budget —
# 5.10 kg of wing, 3.40 kg of fuselage, 1.35 kg of tail — with nothing built up
# behind it, and layer 2 checked only the SPAR against the 5.10, found it at 32%
# of it, printed PLAUSIBLE and never asked what the other 68% had to contain.
# Eight layer-3 modules then each revised this statement, each recomputed the CG
# sweep with its own delta alone, and each concluded the envelope still closes.
# It did not. `fischer26m_mass.py` composed all eight, took the moment ONCE, and
# found the aft CG at 50.67% MAC against a 45.23% neutral point: a static margin
# of -5.44%, i.e. statically unstable in the two stores-expended states.
#
# Every number below is the OUTPUT of the module named beside it, restated here
# because layer 1 cannot import layer 3 — those modules all import this file.
# Each is re-derivable by running the named module and calling the named
# function. Nothing here is a budget any more, and nothing here is tuned.
#
# ── structure, ply by ply, from `fischer26m_lam.py` (classical lamination
#    theory, real ply stacks, allowables with knockdowns). Against layer 1's
#    9.85 kg three-row budget lam builds 16.08 kg for the same three rows.
WING_BOX_MASS = 6.890     # kg  lam.wing_mass()['both']  — box, skins, ribs,
#                                ailerons, both wings. Budget was 5.10 (1.35x).
FUSE_STRUCT_MASS = 6.654  # kg  lam.fuselage_mass()      — budget 3.40 (1.96x).
#                                CAUTION: the 5 mm shell that drives this is a
#                                GEOMETRIC artefact — layer 1's width closure
#                                2*STORE_W + KEEL_W + 2*SKIN_T fixes SKIN_T so
#                                the payload fits exactly — and it then carries
#                                margins of +35 and +147 on the only two loads
#                                it sees. lam finds 0.74 kg recoverable by going
#                                to a solid minimum-gauge shell, which reopens
#                                the 430 mm width closure. That is a layer-1
#                                LAYOUT trade with no owner, and it is not taken
#                                here.
TAIL_STRUCT_MASS = 2.532  # kg  lam.tail_mass(), incl. a real 8-ply boom tube
#                                (0.940 kg). Budget 1.35 (1.88x). `flutter`'s
#                                independent smeared-box count lands on 2.53 kg
#                                too — two methods, three figures, one answer.
#
# ── actuation, from `fischer26m_dyn.py`. Layer 1 had NO servo, linkage or
#    actuator line anywhere; the nearest entry was "avionics + autopilot
#    0.95 kg". If that line silently contained the actuation it would leave
#    0.14 kg for a flight computer, GNSS, air data and the entire loom.
SERVO_INSTALL_K = 1.4     # dyn.INSTALL_FACTOR: horn, linkage, tray, fasteners
M_SERVO_ELEV = 0.15999 * SERVO_INSTALL_K   # kg, dyn.servo_report(), 1 off
M_SERVO_RUDD = 0.25632 * SERVO_INSTALL_K   # kg, 1 off
M_SERVO_AIL = 2 * 0.07942 * SERVO_INSTALL_K   # kg, 2 off
#    `flutter`'s bottom-up wing carries 170 g of aileron servo INSIDE its box
#    and `dyn` sizes the same servos at 111 g installed each. Adding both counts
#    them twice. It does not bite here because lam's ply-built wing contains no
#    servo at all, so they are carried exactly once, at dyn's sized mass.
#
# ── control-surface mass balance, from `fischer26m_flutter.py` via
#    `fischer26m_lam.py`. flutter's BINDING flutter case is an unbalanced
#    control surface, not the wing, and clearing it requires the surface CG on
#    the hinge line. NOTHING in the package carried the mass that requirement
#    implies: 1.26 kg of lead, 25% of layer 1's entire wing budget, in no weight
#    statement anywhere. It is not optional and it IS reducible: m = S_beta / r,
#    so the lead is set by the horn arm, and doubling the arm halves the lead.
#    A 100 mm horn is fix F2 of the closure package below and it saves 0.59 kg.
BALANCE_HORN_ARM = 0.100  # m ahead of the hinge line (was 0.050)
SBETA_AILERON = 0.01137   # kg.m static unbalance PER SURFACE, flutter.surface_props()
SBETA_ELEVATOR = 0.01163  # kg.m
SBETA_RUDDER = 0.02491    # kg.m
M_BAL_AIL = 2 * SBETA_AILERON / BALANCE_HORN_ARM
M_BAL_ELEV = SBETA_ELEVATOR / BALANCE_HORN_ARM
M_BAL_RUDD = SBETA_RUDDER / BALANCE_HORN_ARM
#
# ── the whole wing, which is what layer 2's inertia relief needs
WING_STRUCT_MASS = WING_BOX_MASS + M_SERVO_AIL + M_BAL_AIL
#
# ── the engine installation and the fuel system, DESIGNED by
#    `fischer26m_install.py` (mount plate, isolators, snubbers, firewall bolts,
#    exhaust and heat shield, cowl and plenum / bladder cells, header tank,
#    lift pump, filter, valves, lines). Layer 1 allowed 0.85 and 0.60.
M_ENG_INSTALL = 1.527     # kg  sum(install.installation_items()[0])
X_ENG_INSTALL = 0.357     # m   its moment-weighted centroid
M_FUEL_SYS = 0.839        # kg  sum(install.installation_items()[1])
X_FUEL_SYS = 0.644        # m
#
# ── electrical and avionics, from `fischer26m_sys.py`
M_BATT_PMU = 1.127        # kg  sys.BATT['pack_mass'] + sys.PMU_MASS (was 0.85)
X_BATT_PMU = 0.575        # m   loft's packer moved it forward from 0.62
M_HARNESS = 0.540         # kg  sys.HARNESS_MASS — a COMPUTED loom, by gauge and
#                                run length, against layer 1's 0.15 kg allowance
X_HARNESS = 0.833         # m   sys.HARNESS_X, the loom's own centroid
M_AVIONICS = 0.950 - 0.150   # kg  layer 1's line, less the wiring allowance that
#                                  the computed harness above replaces
X_AVIONICS = 0.550        # m   loft.pack() — it does not fit at 0.58
M_COMMS = 1.220           # kg  layer 1's mast cluster, unrevised
X_COMMS = 0.570           # m   loft.pack() — it does not fit at 0.66
#    the alternator nobody charged: `sys` derives a 389 W requirement against
#    the 250 W layer 1 assumes, and no module carried the mass of the upgrade.
M_ALTERNATOR_UP = 0.463   # kg  mass.ALT_MASS_DELTA, at 300 W/kg installed
#
# ── recovery, DESIGNED by `fischer26m_rec.py`: reefed canopy, mortar, bridle,
#    pickups, airbag — 13 items against layer 1's 2.05 kg allowance, which the
#    designed system REPLACES rather than supplements. (The one finding in the
#    cross-audit that was REFUTED as stated is rec's own CG shift, which credited
#    the allowance AND added the system: +3.38 points instead of +2.68. The
#    moment is taken once here, so the error cannot arise.)
# CONVERGED, not first-iteration. rec.mass_convergence() solves the fixed point
# m_rec = f(m_rec) — canopy cloth area is exactly proportional to the mass it
# lowers, so a heavier system needs a bigger canopy which is a heavier system —
# and lands on 3.933 kg in 5 iterations against the 3.370 kg this file carried,
# which was the value the same items took ONE iteration ago. The +0.563 kg is a
# convergence residual, not a fourteenth item, and it is the reason the wing
# station was reopened in section 2 (R-PD-CG).
M_REC_CONVERGED = 3.933   # kg  the fixed point rec published when this row was
#                                adopted, and what the three sub-items below sum
#                                to. selfcheck() asserts that sum, so this is the
#                                CARRIED number, not a claim about rec's latest run
M_REC_CARRIED_L1 = 3.370  # kg  what this file used to carry — one iteration back
# rec has since re-run the fixed point at the masses this file now publishes and
# lands slightly above what is carried. That difference is the NEXT turn of the
# loop, it is not a fourteenth item, and it is recorded rather than absorbed
# because absorbing it silently is exactly the defect this package exists to stop.
M_REC_RESIDUAL_OPEN = 0.039  # kg  rec.mass_convergence(), latest run, minus the
#                                  M_REC_* sum below. CITED from `rec`; the CG
#                                  slack that bounds it is reported in section 4b
M_REC_AFT = 2.921         # kg  canopy, bag, pilot chute, reefing, riser, swivel,
#                                mortar, gas generator, sequencer, aft pickup
#                                (rec: canopy alone grew 1.489 -> 1.510 in the loop)
X_REC_AFT = 1.290         # m   rec.X_HP_AFT, moved 30 mm forward by loft's packer
M_REC_BAG = 0.942         # kg  airbag, inflator, valve — rec.airbag_design()
X_REC_BAG = 0.877         # m
M_REC_FWD = 0.071         # kg  forward pickup lug, pad and bolts
X_REC_FWD = 0.849         # m   rec.X_HP_FWD, the spar carry-through frame
# The three arms are LOFT's packing stations and they are kept, not replaced by
# rec's own item arms. rec places its pack at 1.171 m (which is this file's
# composite recovery arm, read back out of MASS_ITEMS) and its airbag at
# 0.937 m, giving a system arm of 1.109 m; carrying the converged masses at the
# packed arms above gives 1.183 m, i.e. 74 mm FURTHER AFT. The conservative one
# is used. The next run of `rec` will read the moved composite arm and the loop
# will take one more small turn; that turn is bounded by the slack reported in
# selfcheck() and it is not converged here.


def volume_closure():
    """
    Does the payload physically fit? Supply vs demand, in litres.

    This check exists because the first pass did not have one, and an independent
    review found the fuselage 25-40 mm too narrow and roughly 45% short on volume.
    A geometry freeze that has never been asked whether the parts fit is not a
    freeze — it is a wish. Both the volume budget and the three linear stack-ups
    must close.
    """
    gross = L_FUSE * W_FUSE * H_FUSE * 1000.0
    usable = gross * 0.62          # frames, skins, spar carry-through, nose/tail taper
    demand = {
        "4 stores (recessed part)": 4 * STORE_L * STORE_W * STORE_H * 1000 * STORE_BURY,
        "engine + installation": 14.0,
        "fuel incl. tank walls": FUEL_MASS / 0.80 * 1.25,
        "avionics + power": 9.0,
        "recovery, packed": 18.0,
        "RF mast cluster": 7.0,
        "release gear": 6.0,
    }
    total = sum(demand.values())
    w_need = 2 * STORE_W + KEEL_W + 2 * SKIN_T
    l_need = 2 * STORE_L + BAY_GAP_L
    d_need = RECESS_DEPTH + TC_WING * C_ROOT + 0.02
    return dict(gross=gross, usable=usable, demand=demand, total=total,
                margin=usable - total,
                w_need=w_need, l_need=l_need, d_need=d_need,
                fits_width=w_need <= W_FUSE + 1e-9,
                fits_length=l_need <= L_FUSE * BAY_L_FRAC,
                fits_depth=d_need <= H_FUSE,
                ok=(usable >= total and w_need <= W_FUSE + 1e-9
                    and l_need <= L_FUSE * BAY_L_FRAC and d_need <= H_FUSE))


def volume_report():
    v = volume_closure()
    print()
    print("=" * 74)
    print("2b. VOLUME CLOSURE — does the payload actually fit?")
    print("=" * 74)
    print(f"  store {STORE_L*1000:.0f} x {STORE_W*1000:.0f} x {STORE_H*1000:.0f} mm"
          f"  -> frontal {STORE_FRONTAL:.4f} m^2 (DERIVED, not asserted)")
    print(f"  fuselage {L_FUSE:.2f} x {W_FUSE:.3f} x {H_FUSE:.2f} m"
          f"  gross {v['gross']:.0f} L, usable at 62% {v['usable']:.0f} L")
    for k, x in sorted(v["demand"].items(), key=lambda i: -i[1]):
        print(f"    {k:<28}{x:7.1f} L")
    print(f"    {'TOTAL DEMAND':<28}{v['total']:7.1f} L    margin {v['margin']:+.1f} L")
    print("\n  linear packing, two stores abreast x two tandem")
    print(f"    width   2x{STORE_W*1000:.0f} + keel {KEEL_W*1000:.0f} + skins"
          f" {2*SKIN_T*1000:.0f} = {v['w_need']*1000:.0f} mm in {W_FUSE*1000:.0f} mm"
          f"   {'OK' if v['fits_width'] else 'DOES NOT FIT'}")
    print(f"    length  2x{STORE_L*1000:.0f} + gap {BAY_GAP_L*1000:.0f}"
          f" = {v['l_need']*1000:.0f} mm in {L_FUSE*BAY_L_FRAC*1000:.0f} mm of bay length"
          f"   {'OK' if v['fits_length'] else 'DOES NOT FIT'}")
    print(f"    depth   recess {RECESS_DEPTH*1000:.0f} + spar box"
          f" {TC_WING*C_ROOT*1000:.0f} + structure 20 = {v['d_need']*1000:.0f} mm"
          f" in {H_FUSE*1000:.0f} mm   {'OK' if v['fits_depth'] else 'DOES NOT FIT'}")
    print(f"\n  {'VOLUME CLOSES' if v['ok'] else 'VOLUME DOES NOT CLOSE — re-loft required'}")
    return v


# ────────────────────────────────────────────────────── 3. drag build-up
def cf_turbulent(Re, M=0.0):
    """Flat-plate turbulent skin friction (Raymer eq. 12.27)."""
    return 0.455 / ((math.log10(Re) ** 2.58) * (1 + 0.144 * M * M) ** 0.65)


def ff_wing(tc, xc, M=0.0, sweep=0.0):
    return ((1 + 0.6 / xc * tc + 100 * tc ** 4)
            * (1.34 * (M ** 0.18) * (math.cos(sweep) ** 0.28) if M > 0 else 1.0))


def ff_body(f):
    return 1 + 60 / f ** 3 + f / 400


def reynolds(rho, V, L, mu):
    return rho * V * L / mu


# Wetted areas. Wing/tail use the thin-surface approximation S_wet ~ 2*S*(1+0.2 t/c).
SWET_WING = 2 * S_REF * (1 + 0.2 * TC_WING)
SWET_HT = 2 * S_HT * (1 + 0.2 * TC_TAIL)
SWET_VT = 2 * S_VT * (1 + 0.2 * TC_TAIL)
SWET_FUSE = 2 * (L_FUSE * W_FUSE + L_FUSE * H_FUSE) * 0.82   # 0.82 for rounded corners
# ── the body the aircraft actually has, from `fischer26m_loft.py` (layer 3)
# SWET_FUSE above is a box estimate on the BAY length. The lofted body is longer
# (it has a nose and a tailcone), narrower in the mean, and its wetted area is
# mesh-integrated over the real surface rather than guessed at 0.82 of a box.
# The three numbers below are loft.loft_geometry() and loft.L_OVERALL, and they
# replace the box in the drag build-up ONLY: L_FUSE stays the bay length, which
# is what the volume closure and every inertia estimate in the package use.
L_BODY = 2.7674           # m, loft.L_OVERALL — nose tip to tailcone
SWET_BODY = 2.4299        # m^2, loft.loft_geometry()['swet_mesh'], stores installed
D_BODY_EQ = 0.3904        # m, loft.loft_geometry()['d_eq'] at the maximum section
SWET_RECESS_OPEN = 0.5141 # m^2, loft.RECESS_NET_SWET — four EMPTY bays add this

# Semi-recessed store bays. A store buried to ~60% of its depth presents a cavity
# plus the exposed upper shell.
#
# F-04. This was Cd 0.10, taken from Hoerner's shallow-open-cavity band. That
# band describes a faired EMPTY notch. With a store installed, what is in the
# flow is the store's own belly, and `cav` builds it up — skin friction, forebody
# pressure, blunt base, shear-layer impingement — and gets 0.364 on the same
# reference area. It is 3.6x layer 1's figure and it moves the loaded polar by
# +14.5%, the outbound cruise L/D by -14.1% and the return leg by -7.2%.
# THE CAVEAT TRAVELS WITH THE FIX: this replaces one estimate with another. The
# completion ledger's "cavity C_d from CFD or a tunnel run" item is UNCHANGED and
# is still the required test. What has changed is that layer 1's number is now
# known to be at the wrong end of the range, not merely uncertain.
CD_CAVITY = 0.3635        # cav.CD_CAVITY_CORRECTED, section 5 build-up
# F-24. And 0.80 for the same store on a pylon was 1.86x conservative: cav's
# build-up for a folded quadrotor with a rounded cap and a blunt base gives 0.43.
# In this file it only made the pylon COMPARISON look better than it is; in
# layer 2's separation() the same 0.80 overstated the drag separation directly.
CD_STORE_PYLON = 0.43     # cav.CD_AXIAL, section 2 build-up
# Four EMPTY bays are not free either, and the clean polar used to charge nothing
# for them. cav sizes the open-cavity drag of the four bays after release:
CD_BAY_OPEN = 0.00210     # dCD0, cav section 13, four bays open

Q_INTERFERENCE = {"wing": 1.0, "fuse": 1.0, "ht": 1.04, "vt": 1.04}


# Raymer table 12.6: an UNFILLETED wing-body junction is charged Q = 1.1-1.4;
# Q = 1.00 above is the FILLETED value. The fillet is therefore not a refinement
# this package may or may not build — it is already spent in every drag number
# here. `orphan_report()` prices what leaving it off would cost. D3 lists the
# fillet as an orphaned requirement; this file accepts it, because this file is
# the one that already took credit for it.
Q_WING_UNFILLETED = 1.10   # Raymer table 12.6, low end of the unfilleted band


def drag_polar(V, rho, mu, stores=True, carriage="recessed", q_wing=None):
    """
    Component drag build-up -> (CD0, k, e). Returns the parasite coefficient, the
    induced-drag factor and the Oswald efficiency actually used.

    `q_wing` overrides the wing-body interference factor for the fillet trade in
    `orphan_report()`. It defaults to the adopted Q_INTERFERENCE["wing"], so no
    published number changes when it is not passed.
    """
    parts = {}
    swet_body = SWET_BODY if stores else SWET_BODY + SWET_RECESS_OPEN
    q_wing = Q_INTERFERENCE["wing"] if q_wing is None else q_wing
    for name, L_ref, swet, tc, q in (
            ("wing", MAC, SWET_WING, TC_WING, q_wing),
            ("fuselage", L_BODY, swet_body, None, Q_INTERFERENCE["fuse"]),
            ("h-tail", math.sqrt(S_HT / AR_HT), SWET_HT, TC_TAIL, Q_INTERFERENCE["ht"]),
            ("v-tail", math.sqrt(S_VT / AR_VT), SWET_VT, TC_TAIL, Q_INTERFERENCE["vt"])):
        Re = reynolds(rho, V, L_ref, mu)
        cf = cf_turbulent(Re)
        ff = ff_body(L_BODY / D_BODY_EQ) if tc is None else ff_wing(tc, XC_MAX_T)
        parts[name] = cf * ff * q * swet / S_REF

    # cooling drag for an air-cooled cylinder, as a fraction of the clean total
    clean = sum(parts.values())
    parts["cooling"] = 0.06 * clean
    # protuberances: masts, antennas, the parachute hatch seam, the catapult shoe
    parts["protuberances"] = 0.08 * clean

    if stores:
        if carriage == "recessed":
            parts["stores"] = (STORES_N * CD_CAVITY
                               * (STORE_FRONTAL * STORE_EXPOSED) / S_REF)
        else:
            parts["stores"] = STORES_N * CD_STORE_PYLON * STORE_FRONTAL / S_REF
            parts["pylons"] = 4 * 0.0025 / S_REF        # 25 cm^2 CdA per pylon
    else:
        # F-04, second half: the clean polar used to charge NOTHING for four open
        # bays, so releasing the stores was free twice over.
        parts["open bays"] = CD_BAY_OPEN
    CD0 = sum(parts.values())

    # Oswald efficiency, Raymer eq. 12.49 for a straight-tapered wing
    e = 1.78 * (1 - 0.045 * AR ** 0.68) - 0.64
    k = 1 / (math.pi * AR * e)
    return CD0, k, e, parts


def drag_report(V=None):
    # the polar is quoted AT the design cruise speed, which is derived in
    # section 5 — it used to default to a retyped 30.0
    V = V_CRUISE_DESIGN if V is None else V
    print()
    print("=" * 74)
    print(f"3. DRAG BUILD-UP  (V = {V:.2f} m/s, {CRUISE_ALT:.0f} m, rho {RHO_CR:.3f})")
    print("=" * 74)
    for label, kw in (("clean (stores released)", dict(stores=False)),
                      ("semi-recessed stores", dict(stores=True, carriage="recessed")),
                      ("exposed pylons (old assumption)", dict(stores=True, carriage="pylon"))):
        CD0, k, e, parts = drag_polar(V, RHO_CR, MU_CR, **kw)
        print(f"\n  {label}")
        for n, v in sorted(parts.items(), key=lambda x: -x[1]):
            print(f"     {n:<16}{v:8.5f}   ({v/CD0:5.1%})")
        print(f"     {'TOTAL CD0':<16}{CD0:8.5f}    e {e:.3f}   k {k:.4f}")
        ldmax = 0.5 * math.sqrt(1 / (k * CD0))
        cl_ldmax = math.sqrt(CD0 / k)
        print(f"     L/D max       {ldmax:8.2f}   at CL {cl_ldmax:.3f}")
    return None


# ──────────────────────────────────────────────────── 4. weight and balance
# Datum: nose tip, x positive aft. Arms are the design layout, not a wish list.
#
# The wing leading-edge station is the ONE geometric quantity the CG closure
# moves. X_LE_ROOT_BASE is layer 1's layout station (720 mm from the nose);
# WING_X_SHIFT, set in section 2, is the residual aft move the closure package
# needs after fixes F1 and F2. Everything bolted to the WING moves with it; the
# bays, the release gear, the shoe, the engine and the empennage are bolted to
# the FUSELAGE and do not, so they are dimensioned from X_QC_BAY, which is the
# quarter-chord station the bay was laid out around and which does not move.
X_LE_ROOT_BASE = 0.720    # m, layer-1 layout station of the wing root LE
X_LE_ROOT = X_LE_ROOT_BASE + WING_X_SHIFT
X_MAC_LE = X_LE_ROOT + Y_MAC * math.tan(math.radians(0.0))
X_QC_MAC = X_MAC_LE + 0.25 * MAC
X_QC_BAY = X_LE_ROOT_BASE + 0.25 * MAC     # the payload bay's own datum, fixed
X_TAIL_QC = X_QC_BAY + L_TAIL_0            # empennage quarter-chord, fixed to the
#                                            fuselage: the wing moved, it did not

# Balance-horn stations: the lead sits BALANCE_HORN_ARM ahead of each hinge line.
X_HINGE_AIL = X_MAC_LE + (1.0 - FRAC_AILERON_C) * MAC
X_HINGE_ELEV = X_TAIL_QC + (0.75 - FRAC_ELEVATOR_C) * math.sqrt(S_HT / AR_HT)
X_HINGE_RUDD = X_TAIL_QC + (0.75 - FRAC_RUDDER_C) * math.sqrt(S_VT / AR_VT)
# Flight-control servos, all four at the wing carry-through frame. Layer 1 had
# no servo line at all; `dyn` put the elevator and rudder servos at the
# empennage (x = 2.30 m) and its own report recommends moving them forward and
# driving through pushrods inside the boom. That is fix F1 and it is FREE: it
# costs two pushrods and their supports and it recovers 6.1 points of MAC.
X_SERVO_WING = X_MAC_LE + 0.60 * MAC
X_SERVO_EMPENNAGE = 2.30  # m, where `dyn` found them; kept as a symbol so the
#                           cost of NOT taking fix F1 can be computed, not
#                           remembered. Nothing is installed here.


def _rollup(parts):
    """(mass, moment-weighted arm) for a group of (mass, arm) pairs."""
    m = sum(p[0] for p in parts)
    return m, sum(p[0] * p[1] for p in parts) / m


# Three rows carry more than their name says, because layer 1's fourteen-row
# statement is the schema every downstream module reads and renaming a row would
# break them. What each row now contains is stated in its note, and the arm is
# the moment-weighted centroid of its contents, computed above, not asserted.
_WING = _rollup([(WING_BOX_MASS, X_MAC_LE + 0.42 * MAC),
                 (M_SERVO_AIL, X_SERVO_WING),
                 (M_BAL_AIL, X_HINGE_AIL - BALANCE_HORN_ARM)])
_FUSE = _rollup([(FUSE_STRUCT_MASS, 0.95),
                 (M_SERVO_ELEV + M_SERVO_RUDD, X_SERVO_WING)])
_TAIL = _rollup([(TAIL_STRUCT_MASS, X_TAIL_QC - 0.05),
                 (M_BAL_ELEV, X_HINGE_ELEV - BALANCE_HORN_ARM),
                 (M_BAL_RUDD, X_HINGE_RUDD - BALANCE_HORN_ARM)])
_PWR = _rollup([(M_BATT_PMU, X_BATT_PMU), (M_HARNESS, X_HARNESS)])
_REC = _rollup([(M_REC_AFT, X_REC_AFT), (M_REC_BAG, X_REC_BAG),
                (M_REC_FWD, X_REC_FWD)])

MASS_ITEMS = [
    # (name, mass kg, arm m from nose, note)
    ("wing structure",          _WING[0], _WING[1],
     f"lam ply count {WING_BOX_MASS:.2f} + dyn servos + {BALANCE_HORN_ARM*1000:.0f} mm balance horns"),
    ("fuselage structure",      _FUSE[0], _FUSE[1],
     f"lam shell/frames/bay walls {FUSE_STRUCT_MASS:.2f} + elevator/rudder servos, fix F1"),
    ("tail surfaces + booms",   _TAIL[0], _TAIL[1],
     f"lam HT+VT+8-ply boom {TAIL_STRUCT_MASS:.2f} + elevator/rudder balance lead"),
    ("engine + ignition",       ENG_MASS + M_ALTERNATOR_UP, 0.30,
     "Orbital 50cc HFE dry, cited + the 250->389 W alternator nobody charged"),
    ("engine installation",     M_ENG_INSTALL, X_ENG_INSTALL,
     "install: mount, isolators, snubbers, firewall, exhaust, shield, cowl"),
    ("propeller + spinner",     0.45, 0.12,  "matched below"),
    ("fuel system (dry)",       M_FUEL_SYS, X_FUEL_SYS,
     "install: bladders, header tank, lift pump, filter, valves, lines"),
    ("fuel (mission)",          FUEL_MASS, 0.80,
     "sized below; near CG so burn-off is small"),
    ("avionics + autopilot",    M_AVIONICS, X_AVIONICS,
     "FC, GNSS, air data — wiring moved to the computed harness"),
    ("comms + RF mast cluster", M_COMMS, X_COMMS, "2 rotating masts + dorsal dome"),
    ("power system",            _PWR[0], _PWR[1],
     "sys: battery pack, PMU, regulators + the harness computed by gauge and run"),
    ("recovery (chute+airbag)", _REC[0], _REC[1],
     "rec: reefed canopy, mortar, bridle, pickups, airbag — 13 designed items"),
    ("release gear (4 bays)",   1.80, X_QC_BAY + 0.02, "latches, ejectors, sway pads"),
    ("catapult shoe + fittings",0.45, X_QC_BAY - 0.06, "hardpoint, holdback"),
]
STORE_ARMS = [X_QC_BAY - 0.22, X_QC_BAY - 0.22, X_QC_BAY + 0.20, X_QC_BAY + 0.20]

# ── WHAT EACH ROW RESTS ON, so "x% is still a layer-1 estimate" is a RESULT ───
# This file used to close with the typed sentence "28% of the empty mass is still
# a layer-1 layout estimate with no build-up behind it". That number was written
# before `lam`, `install`, `sys`, `dyn` and `rec` handed their build-ups back,
# and it has been contradicted by this file's own MASS_ITEMS notes ever since —
# eleven of the fourteen rows now name the module that built them. The basis is
# therefore DECLARED per row and the fraction is COMPUTED; `selfcheck()` asserts
# that every row has an entry, so adding a row without declaring its basis stops
# the file instead of quietly moving the percentage.
MASS_BASIS = {
    "wing structure":           "lam",
    "fuselage structure":       "lam",
    "tail surfaces + booms":    "lam",
    "engine + ignition":        "cited",      # manufacturer dry mass + sys's alternator
    "engine installation":      "install",
    "propeller + spinner":      "layer-1 estimate",
    "fuel system (dry)":        "install",
    "fuel (mission)":           "derived",    # sized by the mission in section 5
    "avionics + autopilot":     "layer-1 estimate",
    "comms + RF mast cluster":  "layer-1 estimate",
    "power system":             "sys",
    "recovery (chute+airbag)":  "rec",
    "release gear (4 bays)":    "layer-1 estimate",
    "catapult shoe + fittings": "layer-1 estimate",
}
ESTIMATE_BASIS = "layer-1 estimate"


def mass_basis_split():
    """(kg still on a layer-1 layout estimate, kg of empty mass, the rows).

    Empty mass only: the mission fuel is a derived quantity, not a part, and
    counting it either way would make the percentage mean nothing.
    """
    rows = [(n, m) for n, m, _a, _t in MASS_ITEMS
            if not _startswith_fuel(n) and MASS_BASIS.get(n) == ESTIMATE_BASIS]
    return sum(m for _n, m in rows), weights(), rows

# What the re-baselining cost, kept so the growth is visible rather than buried.
MASS_BASELINE_L1 = 40.67  # kg, the MTOW this file used to publish
STRUCT_BUDGET_L1 = 9.85   # kg, the three-row structural budget it used to carry

# The design gross mass, DEFINED here rather than in layer 2. Layer 2 used to
# compute this same sum itself and annotate the line `# 40.67 kg`, which is the
# stale-comment defect `prop` records as UF-11: the expression was right and the
# number beside it was 11 kg wrong. There is now one definition and layer 2
# imports it.
MTOW = sum(m for _n, m, _a, _t in MASS_ITEMS) + STORE_MASS_TOTAL


def weights():
    """Empty mass: everything except the mission fuel.

    F-14. This was `sum(m for _, m, _, _ in MASS_ITEMS if not
    _startswith_fuel(_))`, which rebinds `_` three times, so the test received
    the item's NOTE and never fired: nothing was ever excluded and the function
    returned the fuel with the empty mass. Nothing in layers 1-2 called it, so
    nothing published was wrong — it was a loaded gun in the file whose premise
    is that numbers are computed rather than copied.
    """
    return sum(m for n, m, _a, _n in MASS_ITEMS if not _startswith_fuel(n))


def _startswith_fuel(name):
    return name.startswith("fuel (")


# ───────────────────────── 4b. THE CG CLOSURE, SOLVED RATHER THAN ASSERTED
# The wing station in section 2 is the one geometric quantity the CG closure is
# allowed to move, and WING_X_SHIFT is the number it moves it by. Everything
# below exists so that number is a RESULT: the statement above is rebuilt at an
# arbitrary shift, the neutral point is re-evaluated at the tail arm that shift
# leaves, and the least shift that meets layer 2's gate is found by bisection.
# `selfcheck()` then asserts that the adopted shift meets it, so any future aft
# mass growth fails this file loudly instead of moving a margin quietly.
#
# The neutral point lives here, in layer 1, because layer 1 owns the layout that
# sets it. Layer 2 imports these two functions rather than re-implementing them;
# it used to carry its own copy, which is how a wing station could move in this
# file and leave the static margin in that one stale.
OSWALD_HT = 0.90          # span efficiency of the tailplane, handbook
ETA_TAIL = 0.90           # dynamic-pressure ratio at the tail, handbook
X_AC_WING = 0.25          # wing aerodynamic centre, fraction of MAC
SM_GATE = 0.05            # layer 2's aft static-margin gate, fraction of MAC
# `cav` solves the same downwash gradient on a vortex lattice and gets a
# markedly larger number than the handbook form. Layer 2 publishes the handbook
# value and prints cav's beside it as a stated band; the band is defined HERE so
# that the CG closure can be sized against its pessimistic end rather than
# against its optimistic one.
DEPS_DA_VLM = 0.37972     # cav.tail_downwash_gradient(), averaged over the span


def wing_lift_slope(V=None):
    """3-D lift-curve slope of the wing, per radian (Helmbold/Polhamus)."""
    V = V_CRUISE_DESIGN if V is None else V
    oswald = drag_polar(V, RHO_CR, MU_CR, stores=True)[2]
    return A0_2D / (1 + A0_2D / (math.pi * oswald * AR))


def tail_lift_slope():
    """3-D lift-curve slope of the tailplane, per radian."""
    return A0_2D / (1 + A0_2D / (math.pi * OSWALD_HT * AR_HT))


def neutral_point(deps_da=None, wing_x_shift=None):
    """Stick-fixed neutral point, as a fraction of MAC aft of the MAC leading
    edge, at an arbitrary wing station.

    The tail arm is the EFFECTIVE one: the closure package moves the wing aft
    and leaves the empennage where it is, so the arm the tail actually works on
    is shorter than the one it was sized against, and the neutral point comes
    forward with it. That is the price of the closure and it is why the shift
    below is a bisection and not a subtraction.
    """
    shift = WING_X_SHIFT if wing_x_shift is None else wing_x_shift
    a_w = wing_lift_slope()
    a_t = tail_lift_slope()
    if deps_da is None:
        deps_da = 2 * a_w / (math.pi * AR)
    l_t = L_TAIL_0 - shift
    Vh_eff = (S_HT * l_t) / (S_REF * MAC)
    x_np = X_AC_WING + (a_t / a_w) * ETA_TAIL * Vh_eff * (1 - deps_da)
    return x_np, a_w, a_t, deps_da, ETA_TAIL, Vh_eff


def statement_at(wing_x_shift=None, extra=()):
    """The weight statement rebuilt at an arbitrary wing station.

    A SECOND implementation of MASS_ITEMS, parametric in the one thing the CG
    closure may move. `selfcheck()` requires it to reproduce MASS_ITEMS exactly
    at the adopted shift, so it cannot drift from the statement it re-derives.
    `extra` is a list of (mass, arm) pairs — ballast, or a mass growth being
    priced — appended to the statement.
    """
    shift = WING_X_SHIFT if wing_x_shift is None else wing_x_shift
    x_mac_le = X_LE_ROOT_BASE + shift + Y_MAC * math.tan(math.radians(SWEEP_C4))
    x_servo = x_mac_le + 0.60 * MAC
    x_hinge_ail = x_mac_le + (1.0 - FRAC_AILERON_C) * MAC
    wing = _rollup([(WING_BOX_MASS, x_mac_le + 0.42 * MAC),
                    (M_SERVO_AIL, x_servo),
                    (M_BAL_AIL, x_hinge_ail - BALANCE_HORN_ARM)])
    fuse = _rollup([(FUSE_STRUCT_MASS, 0.95),
                    (M_SERVO_ELEV + M_SERVO_RUDD, x_servo)])
    items = []
    for name, m, a, note in MASS_ITEMS:
        if name == "wing structure":
            items.append((name, wing[0], wing[1], note))
        elif name == "fuselage structure":
            items.append((name, fuse[0], fuse[1], note))
        else:
            items.append((name, m, a, note))       # bolted to the FUSELAGE
    for i, (m, a) in enumerate(extra):
        items.append((f"extra {i+1}", m, a, "priced by statement_at()"))
    return items, x_mac_le


def cg_envelope(wing_x_shift=None, extra=()):
    """Layer 2's five release states, as fractions of MAC, at an arbitrary wing
    station. Aft pair first, which is layer 1's adopted release sequence."""
    items, x_mac_le = statement_at(wing_x_shift, extra)
    base_m = sum(m for n, m, _a, _t in items if not _startswith_fuel(n))
    base_mom = sum(m * a for n, m, a, _t in items if not _startswith_fuel(n))
    fwd_pair = STORE_ARMS[:2]
    cgs = []
    for fuel, arms in ((FUEL_MASS, STORE_ARMS), (FUEL_MASS / 2, STORE_ARMS),
                       (2.10, fwd_pair), (2.00, []), (0.60, [])):
        m, mom = base_m + fuel, base_mom + fuel * 0.80
        for a in arms:
            m += STORE_MASS
            mom += STORE_MASS * a
        cgs.append((mom / m - x_mac_le) / MAC)
    return min(cgs), max(cgs)


def static_margin_aft(wing_x_shift=None, deps_da=None, extra=()):
    """Aft static margin, fraction of MAC — the number layer 2 gates on."""
    return (neutral_point(deps_da, wing_x_shift)[0]
            - cg_envelope(wing_x_shift, extra)[1])


def wing_shift_to_close(gate=SM_GATE, deps_da=None, extra=(), hi=0.40, n=120):
    """Least aft wing shift that puts the aft static margin ON the gate.

    Bisection on a monotone function: shifting the wing aft moves every item
    bolted to the fuselage forward in MAC fractions faster than it moves the
    neutral point forward, so the aft static margin rises with the shift.
    Returns None if the gate is unreachable inside `hi`.
    """
    if static_margin_aft(0.0, deps_da, extra) >= gate:
        return 0.0
    if static_margin_aft(hi, deps_da, extra) < gate:
        return None
    lo = 0.0
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if static_margin_aft(mid, deps_da, extra) < gate:
            lo = mid
        else:
            hi = mid
    return hi


def aft_mass_slack(x, deps_da=None, wing_x_shift=None, gate=SM_GATE,
                   hi=20.0, n=120):
    """How much MORE mass the statement can absorb at station `x` before the
    aft static margin falls to the gate. This is the CG budget's remaining
    slack, in kilograms, and it is the honest answer to 'is there room'."""
    if static_margin_aft(wing_x_shift, deps_da) < gate:
        return 0.0
    lo = 0.0
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if static_margin_aft(wing_x_shift, deps_da, [(mid, x)]) >= gate:
            lo = mid
        else:
            hi = mid
    return lo


X_BALLAST = 0.10          # m, the only station forward of the firewall a lead
#                           pad could sit at; `rec` and `mass` both price
#                           ballast here, so the comparison is like for like


def ballast_to_close(x_b=X_BALLAST, deps_da=None, wing_x_shift=None,
                     gate=SM_GATE, hi=12.0, n=120):
    """Nose ballast at station x_b that puts the aft static margin on the gate,
    at a given wing station. The rejected alternative in R-PD-CG, priced so the
    rejection is a comparison and not an opinion."""
    if static_margin_aft(wing_x_shift, deps_da) >= gate:
        return 0.0
    lo = 0.0
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if static_margin_aft(wing_x_shift, deps_da, [(mid, x_b)]) < gate:
            lo = mid
        else:
            hi = mid
    return hi


def cg_closure_report():
    print()
    print("=" * 74)
    print("4b. THE CG CLOSURE — what the wing station is doing and what it cost")
    print("=" * 74)
    x_rec = _REC[1]
    dm = M_REC_CONVERGED - M_REC_CARRIED_L1
    print(f"  THE MASS THAT REOPENED IT. `rec` converges the recovery system on")
    print(f"  {M_REC_CONVERGED:.3f} kg against the {M_REC_CARRIED_L1:.3f} kg this file used to carry:"
          f" {dm:+.3f} kg")
    print(f"  ({dm/MTOW:+.2%} of MTOW) at the packed recovery arm x = {x_rec:.3f} m."
          f" It is a")
    print(f"  convergence residual, not a new item — see the note above MASS_ITEMS.")
    print(f"\n  {'wing shift':>12}{'CG fwd':>10}{'CG aft':>10}"
          f"{'NP hb':>9}{'SM aft hb':>11}{'NP vlm':>9}{'SM aft vlm':>12}"
          f"{'tail arm':>10}")
    for sh in (0.0, WING_X_SHIFT_L1, WING_X_SHIFT):
        f, a = cg_envelope(sh)
        hb = neutral_point(None, sh)[0]
        vl = neutral_point(DEPS_DA_VLM, sh)[0]
        tag = f"{sh*1000:.0f} mm" + (" *" if abs(sh - WING_X_SHIFT) < 1e-12 else "")
        print(f"  {tag:>12}{f:10.2%}{a:10.2%}{hb:9.2%}{hb-a:11.2%}"
              f"{vl:9.2%}{vl-a:12.2%}{L_TAIL_0-sh:10.3f}")
    need_hb = wing_shift_to_close()
    need_vlm = wing_shift_to_close(deps_da=DEPS_DA_VLM)
    print(f"  * adopted.  Layer 2's gate is SM_aft >= {SM_GATE:.0%} of MAC.")
    print(f"    least shift that meets it on the handbook downwash"
          f"    {need_hb*1000:6.2f} mm")
    print(f"    least shift that meets it on cav's VLM downwash"
          f"   {need_vlm*1000:6.2f} mm   <- sized on this")
    print(f"    adopted, rounded up to the next 5 mm of layout"
          f"    {WING_X_SHIFT*1000:6.2f} mm")
    bal_hb = ballast_to_close(wing_x_shift=WING_X_SHIFT_L1)
    bal_vlm = ballast_to_close(deps_da=DEPS_DA_VLM,
                               wing_x_shift=WING_X_SHIFT_L1)
    print(f"\n  THE REJECTED ALTERNATIVE, PRICED. Nose ballast at x 0.10 m with the")
    print(f"  wing left at {WING_X_SHIFT_L1*1000:.0f} mm would need {bal_hb:.3f} kg to meet the gate on the")
    print(f"  handbook downwash and {bal_vlm:.3f} kg to meet it on cav's"
          f" — {bal_vlm/MTOW:.2%} of MTOW")
    print(f"  of dead lead. The wing shift costs {0.0:.3f} kg and"
          f" {(WING_X_SHIFT-WING_X_SHIFT_L1)*1000:.0f} mm of tail arm.")
    print(f"  WHAT THE SHIFT COST, since nothing here is free:")
    print(f"    tail arm            {L_TAIL_0-WING_X_SHIFT_L1:.3f} -> {L_TAIL:.3f} m"
          f"   ({L_TAIL/(L_TAIL_0-WING_X_SHIFT_L1)-1:+.2%})")
    print(f"    tail volume Vh      {VH*(L_TAIL_0-WING_X_SHIFT_L1)/L_TAIL_0:.4f} ->"
          f" {VH_EFF:.4f}   against the {VH:.4f} the tailplane was sized on")
    print(f"    neutral point       {neutral_point(None, WING_X_SHIFT_L1)[0]:.2%} ->"
          f" {neutral_point()[0]:.2%} MAC")
    print(f"    forward CG limit    {cg_envelope(WING_X_SHIFT_L1)[0]:.2%} ->"
          f" {cg_envelope()[0]:.2%} MAC, so the forward-CG trim corner in")
    print(f"                        layer 2 section 6 gets HARDER, not easier")
    print(f"\n  WHAT SLACK IS LEFT IN THE CG BUDGET, in kilograms of further growth")
    print(f"    {'station':<34}{'on handbook NP':>16}{'on cav VLM NP':>16}")
    for tag, x in (("at the recovery pack, x %.2f m" % x_rec, x_rec),
                   ("at the empennage, x %.2f m" % (X_TAIL_QC - 0.05),
                    X_TAIL_QC - 0.05)):
        print(f"    {tag:<34}{aft_mass_slack(x):15.3f} kg"
              f"{aft_mass_slack(x, DEPS_DA_VLM):15.3f} kg")
    print(f"    The second column is the one to plan against, and 0.2 kg is not a")
    print(f"    budget — it is a rounding error with a unit. The CG budget is spent.")
    m_sv = M_SERVO_ELEV + M_SERVO_RUDD
    undo_f1 = [(m_sv, X_SERVO_EMPENNAGE), (-m_sv, X_SERVO_WING)]
    print(f"\n  AND FIX F1 IS NOT OPTIONAL. `dyn` puts the elevator and rudder servos")
    print(f"  at the empennage, x {X_SERVO_EMPENNAGE:.2f} m, and recommends moving them"
          f" to the wing")
    print(f"  carry-through instead. Putting the {m_sv*1000:.0f} g back where `dyn` found"
          f" them, at the")
    print(f"  adopted {WING_X_SHIFT*1000:.0f} mm wing station:")
    print(f"    aft static margin  {static_margin_aft(extra=undo_f1):+.2%} on the handbook"
          f" downwash,"
          f" {static_margin_aft(deps_da=DEPS_DA_VLM, extra=undo_f1):+.2%} on cav's")
    _nf_hb = wing_shift_to_close(extra=undo_f1)
    _nf_vl = wing_shift_to_close(deps_da=DEPS_DA_VLM, extra=undo_f1)
    print(f"    against the same {SM_GATE:.0%} gate — the closure does not survive it."
          f" Buying")
    print(f"    it back with the wing station alone would take"
          f" {_nf_hb*1000:.0f} mm on the handbook")
    print(f"    gradient and {_nf_vl*1000:.0f} mm on cav's, against the"
          f" {C_ROOT*1000:.0f} mm root chord the wing")
    print(f"    has to sit on. F1 is load-bearing, and it is free.")
    return dict(need_hb=need_hb, need_vlm=need_vlm, bal_hb=bal_hb,
                bal_vlm=bal_vlm)


def wb_report():
    print()
    print("=" * 74)
    print("4. WEIGHT AND BALANCE   (datum = nose tip, x positive aft)")
    print("=" * 74)
    print(f"  MAC leading edge at x = {X_MAC_LE:.3f} m ; MAC = {MAC:.3f} m ;"
          f" quarter-chord at {X_QC_MAC:.3f} m")
    tot_m = tot_mom = 0.0
    print(f"\n  {'item':<26}{'kg':>7}{'arm m':>9}{'kg.m':>9}")
    for name, m, arm, note in MASS_ITEMS:
        tot_m += m; tot_mom += m * arm
        print(f"  {name:<26}{m:7.2f}{arm:9.3f}{m*arm:9.3f}   {note}")
    for i, arm in enumerate(STORE_ARMS, 1):
        tot_m += STORE_MASS; tot_mom += STORE_MASS * arm
        print(f"  {'store '+str(i)+' (3.5 kg)':<26}{STORE_MASS:7.2f}{arm:9.3f}"
              f"{STORE_MASS*arm:9.3f}")
    cg = tot_mom / tot_m
    cg_mac = (cg - X_MAC_LE) / MAC
    empty = tot_m - STORE_MASS_TOTAL - FUEL_MASS
    print(f"\n  {'MTOW (mid load-out)':<26}{tot_m:7.2f}{cg:9.3f}"
          f"   CG {cg_mac:.1%} MAC")
    print(f"  {'empty (no fuel/stores)':<26}{empty:7.2f}"
          f"   ({empty/tot_m:.1%} of MTOW)")
    print(f"  {'useful load':<26}{STORE_MASS_TOTAL+FUEL_MASS:7.2f}   unchanged")
    print(f"  {'wing loading':<26}{tot_m/S_REF:7.2f} kg/m^2")
    print(f"  {'weights() cross-check':<26}{weights():7.2f}   must equal empty above")

    print(f"\n  WHERE THE GROWTH CAME FROM — this statement against the one this file")
    print(f"  used to publish ({MASS_BASELINE_L1:.2f} kg MTOW). Every row below is a")
    print(f"  layer-3 module's own build-up replacing a layer-1 estimate, composed")
    print(f"  ONCE rather than eight times against the same baseline.")
    growth = [
        ("structure, ply-built", "lam (+flutter)",
         (WING_BOX_MASS + FUSE_STRUCT_MASS + TAIL_STRUCT_MASS) - STRUCT_BUDGET_L1),
        ("actuation", "dyn", M_SERVO_ELEV + M_SERVO_RUDD + M_SERVO_AIL),
        ("control-surface balance", "flutter/lam",
         M_BAL_AIL + M_BAL_ELEV + M_BAL_RUDD),
        ("engine install + fuel system", "install",
         (M_ENG_INSTALL - 0.85) + (M_FUEL_SYS - 0.60)),
        ("battery, PMU, computed harness", "sys",
         (M_BATT_PMU - 0.85) + (M_HARNESS - 0.15)),
        ("alternator 250 -> 389 W", "sys/mass", M_ALTERNATOR_UP),
        ("recovery system", "rec", (M_REC_AFT + M_REC_BAG + M_REC_FWD) - 2.05),
    ]
    for what, who, dm in growth:
        print(f"    {what:<32}{who:<16}{dm:+7.2f} kg"
              f"  {dm/MASS_BASELINE_L1:+6.2%} of the old MTOW")
    print(f"    {'TOTAL':<48}{sum(g[2] for g in growth):+7.2f} kg"
          f"  {tot_m/MASS_BASELINE_L1-1:+6.2%}")
    print(f"    Useful load is unchanged, so ALL of it is empty mass. The empty")
    print(f"    fraction goes 54.3% -> {empty/tot_m:.1%}.")
    print(f"    The 5.10/3.40/1.35 kg structural budget is now"
          f" {WING_BOX_MASS:.2f}/{FUSE_STRUCT_MASS:.2f}/{TAIL_STRUCT_MASS:.2f} kg,")
    print(f"    {(WING_BOX_MASS+FUSE_STRUCT_MASS+TAIL_STRUCT_MASS)/STRUCT_BUDGET_L1:.2f}x"
          f" the budget, from real plies. lam names 1.61 kg of that as recoverable")
    print(f"    and 6.04 kg as irreducible without a redesign, and tunes none of it away.")

    base_m = sum(m for n, m, a, _ in MASS_ITEMS if not _startswith_fuel(n))
    base_mom = sum(m * a for n, m, a, _ in MASS_ITEMS if not _startswith_fuel(n))
    fuel_arm = 0.80

    def cg_of(fuel, arms):
        m = base_m + fuel; mom = base_mom + fuel * fuel_arm
        for a in arms:
            m += STORE_MASS; mom += STORE_MASS * a
        return m, (mom / m - X_MAC_LE) / MAC

    FWD, AFT = STORE_ARMS[:2], STORE_ARMS[2:]
    print("\n  RELEASE SEQUENCE — which pair goes first is a real decision, not a")
    print("  preference. The bays are TANDEM (a semi-recessed fuselage has no inboard")
    print("  and outboard), so the family's 'inboard pair then outboard' rule does not")
    print("  transfer. Dropping the forward pair first unloads the nose and drives the")
    print("  CG aft, toward the stability limit, at the worst moment.")
    for tag, first, second in (("forward pair first", FWD, AFT),
                               ("AFT pair first", AFT, FWD)):
        seq = [("launch, full fuel, 4 stores", FUEL_MASS, STORE_ARMS),
               ("cruise, half fuel, 4 stores", FUEL_MASS / 2, STORE_ARMS),
               ("after first pair released",   2.10, second),
               ("after all four released",     2.00, []),
               ("recovery, reserve fuel only", 0.60, [])]
        cgs = []
        print(f"\n     {tag}")
        for label, fuel, arms in seq:
            m, cm = cg_of(fuel, arms); cgs.append(cm)
            print(f"        {label:<32}{m:6.2f} kg   CG {cm:6.1%} MAC")
        print(f"        CG range {min(cgs):.1%} to {max(cgs):.1%} MAC"
              f"   spread {max(cgs)-min(cgs):.1%}")
    _, cg_launch = cg_of(FUEL_MASS, STORE_ARMS)
    all_cgs = []
    for fuel, arms in ((FUEL_MASS, STORE_ARMS), (FUEL_MASS / 2, STORE_ARMS),
                       (2.10, FWD), (2.00, []), (0.60, [])):
        all_cgs.append(cg_of(fuel, arms)[1])
    print(f"\n     ADOPTED: aft pair first. CG stays within"
          f" {min(all_cgs):.1%}-{max(all_cgs):.1%} MAC.")

    print(f"\n  THE CG CLOSURE — and it did not close before it was applied")
    print(f"  Composed on layer 1's own wing station with no fix at all,")
    print(f"  `fischer26m_mass.py` puts the aft CG at 50.67% MAC against a neutral")
    print(f"  point of 45.23%: a static margin of MINUS 5.44%, i.e. the centre of")
    print(f"  gravity AFT OF THE NEUTRAL POINT in the two stores-expended states —")
    print(f"  the states the aircraft recovers in. It also shows why eight modules")
    print(f"  each checked their own delta and each got a plausible answer: the eight")
    print(f"  published shifts SUM to +24.88 points of MAC and the true combined shift")
    print(f"  is +20.21, because CG is a mass-weighted mean and not a sum. Adding")
    print(f"  published CG shifts is itself an error. The moment is taken once here.")
    print(f"  Three fixes are applied, and they are the package `mass` sized:")
    print(f"     F1  elevator and rudder servos to the wing station")
    print(f"         ({(M_SERVO_ELEV+M_SERVO_RUDD)*1000:.0f} g from x = 2.30 m to"
          f" {X_SERVO_WING:.2f} m). FREE — two pushrods.")
    print(f"     F2  balance horns 50 -> {BALANCE_HORN_ARM*1000:.0f} mm. FREE, and it"
          f" SAVES 0.59 kg of lead,")
    print(f"         because m = S_beta/r and doubling the arm halves the mass:")
    print(f"         {M_BAL_AIL+M_BAL_ELEV+M_BAL_RUDD:.2f} kg instead of"
          f" {2*(M_BAL_AIL+M_BAL_ELEV+M_BAL_RUDD):.2f} kg on the 50 mm horn.")
    print(f"     +   the wing station {WING_X_SHIFT*1000:.0f} mm aft"
          f" ({WING_X_SHIFT/C_ROOT:.1%} of root chord). NOT free: the")
    print(f"         empennage stays where it is, so the tail arm falls"
          f" {L_TAIL_0:.3f} -> {L_TAIL:.3f} m,")
    print(f"         Vh {VH:.3f} -> {VH_EFF:.3f}, and the neutral point comes forward with it.")
    print(f"  NOT adopted: moving the recovery pack forward onto the spar frame. It")
    print(f"  closes more cheaply on paper and it invalidates `rec`'s bridle hang")
    print(f"  geometry, its mortar reaction path and its pack-volume closure. `rec`")
    print(f"  would have to be re-run first, and that discipline is the point.")
    print(f"  THE STATIC MARGIN THIS BUYS IS COMPUTED IN LAYER 2, NOT ASSERTED HERE:")
    print(f"  `fischer26m_sd.py` section 5 takes this envelope against its own neutral")
    print(f"  point and publishes the handbook and the vortex-lattice answers as a band.")
    return tot_m, cg_mac, min(all_cgs), max(all_cgs)


# ─────────────────────────────────────────────────────────── 5. propulsion
# Orbital Corporation 50 cc heavy-fuel engine, manufacturer-published:
#   2.8 kW at 6500 rpm | ~3 kg dry | JP-5/JP-8/Jet-A/Jet-A1 and gasoline
#   340 g/kWh typical BSFC | ~250 W electrical | -30 to +55 C | 20,000 ft ceiling
ENG_POWER_KW = 2.80
ENG_RPM = 6500
# ENG_MASS = 3.00 is defined with the other mass constants in section 4, so that
# the weight statement REFERENCES it instead of retyping it. It used to appear
# here as a constant and again as a bare 3.00 literal inside MASS_ITEMS, which
# meant editing one of them silently moved the aeroplane and not the statement.
ENG_BSFC = 0.340          # kg/kWh, manufacturer "typical"
ENG_ELEC_W = 250.0        # W, the alternator layer 1 assumed — see ALT_RATING_W
ENG_TMIN, ENG_TMAX = -30.0, 55.0
FUEL_LHV = 43.0           # MJ/kg, Jet-A

# ── propeller efficiency, which had no symbol at all ─────────────────────────
# F-18. The cruise propeller efficiency was a bare literal retyped at six sites
# in this file, and layer 1's own assumptions list named it the single largest
# open assumption in the package — with no constant for any downstream module to
# import, so `loft` had to copy it to run an endurance sweep.
# F-22 and the propulsion adjudication: `prop` designs an actual propeller by
# blade-element momentum theory and gets 0.781 at the cruise point, and anchors
# a Willans line on the manufacturer's published 0.340 to get 0.369 kg/kWh at
# the load the engine ACTUALLY runs at in cruise. Both are model outputs with no
# measurement behind them, and layer 1's figures were honest assumptions. So
# BOTH ends are carried, the conservative pair is what the range is planned on,
# and the mission is published as a BAND rather than a point. Collapsing the
# band needs the two tests the completion ledger already lists: a propeller map
# and a dyno run.
ETA_PROP = 0.781          # prop.selected(), BEMT at the cruise point
ETA_PROP_L1 = 0.72        # layer 1's figure, the low end of the band
ENG_BSFC_PARTIAL = 0.369  # kg/kWh, prop's Willans line at the cruise load
ENG_BSFC_CONS = 0.46      # kg/kWh, layer 1's conservative figure, the high end
# and the load fraction that figure was labelled at was wrong too: at 3,000 m
# the engine can make 1,982 W and the propeller plus accessories want 1,599 W,
# which is 82% of what is available, not the "~50%" the old comment claimed.
ENG_CRUISE_LOAD_FRAC = 0.82   # prop, section 6

# ── the electrical load, promoted out of a print statement ───────────────────
# F-11. This list lived inside performance_report() as three integers in a
# print(), so the three modules that needed it could not import it and all three
# copied it. It is also wrong on both sides: `sys` builds the equipment load by
# phase and gets 190.8 W in cruise and 281.5 W in the terminal phase, and `dyn`
# adds an actuation line that layer 1 has no row for at all.
ELEC_LOADS = [("avionics + autopilot", 75.0),
              ("RF mast cluster, steady", 74.0),
              ("payload bus + release", 12.0)]
ELEC_L1_STEADY_W = sum(w for _, w in ELEC_LOADS)      # 161 W, layer 1's own count
ELEC_L1_SURGE_W = ELEC_L1_STEADY_W + 133.0            # + the dorsal jammer surge
ELEC_EQUIP_CRUISE_W = 190.8    # W, sys.PHASE_LOAD['cruise']['total']
ELEC_EQUIP_TERMINAL_W = 281.5  # W, sys.PHASE_LOAD['terminal']['total']
ELEC_ACTUATION_W = 23.0        # W average, dyn — in nobody's budget before this
ELEC_STEADY_W = ELEC_EQUIP_CRUISE_W + ELEC_ACTUATION_W
ELEC_SURGE_W = ELEC_EQUIP_TERMINAL_W + ELEC_ACTUATION_W
ALT_ETA = 0.55            # sys, PM alternator + rectifier + regulator at cruise rpm
ALT_RATING_W = 389.0      # W, sys's requirement at a 20% margin (was 250 assumed)
# What the ASSUMED 250 W machine actually DELIVERS, from `sys`'s PM-alternator
# curve. These two used to be typed inside the print statement below, which is
# the same defect as ELEC_LOADS: a number in prose that no other file could
# import and that nothing could re-derive. Cited from `sys`, not re-chosen.
ALT_DELIVERED_CRUISE_W = 224.0   # W at cruise rpm — sys, PM alternator curve
ALT_DELIVERED_DESCENT_W = 157.0  # W at descent rpm — the worst point on it
# The EW payload behind the terminal-phase load. `sys` has no specification for
# it and says so; these are ITS stated placeholders, named here because D3 lists
# the missing specification as an orphaned requirement and this file is where the
# number it drives is published.
EW_PAYLOAD_W = 130.0      # W, sys's assumed dorsal EW payload draw
EW_PAYLOAD_DUTY = 0.50    # ASSUMED duty cycle behind that draw — sys says so
CAT_CLIMB_GATE = 0.08     # prop R-PROP-3: climb gradient at release, MTOW, 35 C
# The STATIC T/W gate this file itself states for the catapult launch. It was a
# literal inside a print statement, which is why THREE other files carry their
# own copy of it: `prop` as TW_LAUNCH_GATE and `mass` as CAT_TW_GATE, each with
# a comment attributing it to this file. It is a symbol here so those copies can
# be replaced by an import; the name deliberately differs from both so that
# adopting it is a visible edit in the file that adopts it, not a silent shadow.
CATAPULT_TW_GATE = 0.30
CAT_EXIT_V_FACTOR = 1.2   # release at 1.2 Vs — the catapult exit-speed rule
CAT_EXIT_V_L1 = 17.70     # m/s, the exit speed the ORIGINAL launcher was sized
#                           for, at the 40.67 kg baseline. CITED, historical.
# `prop`'s BEMT answers at the launch condition, CITED with the module named.
# Layer 1 cannot import layer 3, so these are quoted; they are quoted ONCE and
# every derived figure below is computed from them rather than typed beside them.
PROP_T_RELEASE_N = 79.7   # N, prop: thrust at the WOT launch equilibrium, MTOW
PROP_TW_RELEASE = 0.156   # prop: the T/W that follows, at MTOW
PROP_T_RELEASE_L1_N = 83.9  # N, the same solve at the 40.67 kg baseline
OPS_STROKE_M = 6.05       # m, ops.design_hardware()['stroke'] — the launcher
#                           that DOES close at this exit speed. CITED from `ops`.
OPS_DA_CEILING_GRAD_M = 1022.0    # m, ops.density_altitude_ceiling()['grad'] —
#                                   the CLIMB-GATE ceiling, which is what binds
OPS_DA_CEILING_CHARGE_M = 2096.0  # m, the same function's launcher-charge
#                                   ceiling, which does NOT bind. Both CITED.
PROP_CLIMB_GRAD_L1 = 0.141        # prop's climb gradient at release at the
#                                   40.67 kg baseline, standard day. CITED.
# ── and the shaft power the alternator costs, which the Breguet never charged
# F-03. The range integral took the propeller's efficiency times the WHOLE shaft
# power, so the 250 W of electrical load the aircraft cannot fly without was
# generated for free. Charged properly, `sys` and `prop` independently get 222
# and 226 km against a published 276 — 1.8% apart on two different methods, and
# the largest single correction to a layer-1 headline figure in the package.
P_ACCESSORY = ELEC_STEADY_W / ALT_ETA     # W of SHAFT power, before the propeller


def power_available(h):
    """Naturally-aspirated two-stroke lapse with density (Gagg-Ferrar)."""
    rho, _, _ = isa(h)
    sig = rho / RHO_SL
    return ENG_POWER_KW * 1000 * (sig - (1 - sig) / 7.55)


# ── the design cruise speed, DERIVED — R-PD-VC ───────────────────────────────
# This file used to carry V_CRUISE_DESIGN = 30.0 at line 61, written against the
# 40.67 kg baseline and never fed the re-baseline. `prop` designs the actual
# propeller, integrates it by blade-element momentum theory, charges the
# alternator to the crankshaft and reports (R-PROP-5, UF-10) that maximum level
# speed at 3,000 m at the re-baselined mass is 29.51 m/s: holding 30 m/s needs
# 101.7% of throttle and an engine load fraction of 1.02. A load fraction above
# 1.00 is not a cruise condition; it is a power failure written as a number.
#
# THE DECISION, TAKEN HERE. `prop` prices four ways out and takes none of them,
# correctly, because the cruise requirement is a layer-1 choice. It is re-issued
# at the speed the aeroplane can hold, and NOT bought back with a gearbox:
#
#   d) REJECTED — the 2.2:1 geared 860 mm propeller. It does hold 30.49 m/s and
#      its mission does close at 30 m/s, for 0.55 kg and 11% of the radius
#      (206 km against 231 km). Three things kill it. First, 30 m/s is not the
#      best-range speed on that propeller either: its own searched best-range
#      speed is 26.19 m/s, so the gearbox buys the ABILITY to fly at a speed
#      nobody would choose to fly at. Second, holding 30 m/s on it takes 97.9%
#      of the shaft power available at 3,000 m and leaves 0.07 m/s of excess
#      climb rate — and the terminal-phase electrical load alone (ELEC_SURGE_W
#      against ELEC_STEADY_W, at ALT_ETA) costs more shaft power than that, so
#      the aeroplane could not fly its own terminal phase at its own design
#      cruise speed. Third, `prop`'s down-selection is scored on range and picks
#      the direct drive; declaring a gearbox here and leaving that unchanged
#      would publish two propellers for one aeroplane.
#   a) ADOPTED — re-issue the requirement at the speed that exists.
#
# THE NUMBER IS NOT "WHATEVER THE AEROPLANE DOES". It is the classical
# construction for an aeroplane whose maximum level speed is below the usual Vc
# floor: FAR-23.335(a) requires Vc >= 33*sqrt(W/S) but states that Vc NEED NOT
# EXCEED 0.9 Vh. At 20.9 kg/m^2 the floor is ~34.9 m/s, far above anything this
# aeroplane can fly, so the binding half of the rule is the allowance and
# Vc = 0.9 Vh. Vh is computed below from this file's own polar and its own
# lapsed power with the accessories charged. The check on the construction is
# that `prop`, searching the REAL fuel-flow model on a BEMT propeller, puts best
# range at 26.81 m/s — the two land within 0.1% of each other, from completely
# different directions.
#
# V_CMAX AND V_D ARE NOT TOUCHED. They are placarded operating and design dive
# speeds, reachable in a descent, and lowering them would relax the dive and
# flutter basis for a reason that has nothing to do with either.
def power_required_level(V, m=None, h=CRUISE_ALT, stores=True):
    """Shaft power for steady level flight: propeller power plus accessories."""
    m = MTOW if m is None else m
    rho, _, mu = isa(h)
    CD0, k, _, _ = drag_polar(V, rho, mu, stores=stores)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * S_REF)
    return q * S_REF * (CD0 + k * CL * CL) * V / ETA_PROP + P_ACCESSORY


def max_level_speed(m=None, h=CRUISE_ALT, lo=15.0, hi=60.0, n=120):
    """Vh — the fastest the lapsed engine can hold level flight, by bisection.

    Returns None if the aeroplane cannot hold level flight at `lo` at all, which
    is the honest answer and not a zero.
    """
    m = MTOW if m is None else m
    if power_required_level(lo, m, h) > power_available(h):
        return None
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if power_required_level(mid, m, h) <= power_available(h):
            lo = mid
        else:
            hi = mid
    return lo


# ── the ceiling, so "how much altitude is left above the cruise" is computed ──
# This file used to close by quoting `prop`'s service ceiling as a typed literal
# ("only 129 m above the cruise altitude") which `prop` has since re-run to a
# different number. Layer 1 cannot import layer 3, so it computes its OWN answer
# on its own polar and its own lapse, and carries `prop`'s as a named cited
# figure beside it. Two models, both named, neither typed into a sentence.
SERVICE_CEILING_ROC = 0.5   # m/s, the conventional service-ceiling definition
PROP_SERVICE_CEILING_M = 3090.0   # m, prop.ceiling() on the BEMT propeller at
#                                   MTOW — CITED from `prop`, not re-derived here
# The radius figures this file compares itself against. Both are CITED, with the
# module that computes them named: this file closes the mission in ONE Breguet
# step and is a two-point check, not the integration.
RADIUS_PUBLISHED_L1_KM = 276.0    # km, the radius this file published at the
#                                   40.67 kg baseline, before the alternator was
#                                   charged and before the polar was corrected
RADIUS_ADJUDICATED_KM = 252.0     # km, `mass`'s leg-by-leg integration at the
#                                   re-baselined mass — the package's ADJUDICATED
#                                   figure. It replaces the 233 km at 48.50 kg
#                                   this file used to quote, which `mass` has
#                                   since re-run on the corrected loaded polar.
RADIUS_ADJUDICATED_LO_KM = 183.0  # km, the low end of the same band, set by the
#                                   UNMEASURED BSFC and by nothing else


def best_roc(m=None, h=0.0):
    """Best rate of climb at altitude h, searched over speed. m/s."""
    m = MTOW if m is None else m
    best = None
    for i in range(121):
        V = 14.0 + i * 0.25
        Pr = power_required_level(V, m, h)
        roc = (power_available(h) - Pr) * ETA_PROP / (m * G0)
        if best is None or roc > best:
            best = roc
    return best


def service_ceiling(m=None, roc_target=SERVICE_CEILING_ROC, lo=0.0, hi=9000.0):
    """Altitude at which the best rate of climb falls to roc_target, by bisection.
    Returns None if the aeroplane cannot make roc_target at sea level."""
    m = MTOW if m is None else m
    if best_roc(m, lo) < roc_target:
        return None
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if best_roc(m, mid) >= roc_target:
            lo = mid
        else:
            hi = mid
    return lo


VC_OVER_VH = 0.90         # FAR-23.335(a)(3): Vc need not exceed 0.9 Vh
VC_FLOOR_COEF = 33.0      # FAR-23.335(a)(1): Vc >= 33*sqrt(W/S), knots and psf
KT_TO_MS = 0.514444       # 1 knot in m/s
KGM2_TO_PSF = 0.204816    # 1 kg/m^2 in lb/ft^2
V_MAX_LEVEL = max_level_speed()          # m/s, Vh at MTOW at CRUISE_ALT
V_CRUISE_DESIGN = VC_OVER_VH * V_MAX_LEVEL
V_CRUISE_DESIGN_L1 = 30.0  # m/s, the speed this file used to require, kept so
#                            the change is visible rather than buried


def prop_match(V, rho, P_shaft, D, eta_guess=ETA_PROP):
    """Actuator-disk with a figure of merit, to bound static and cruise thrust."""
    A = math.pi * D * D / 4
    # cruise: T = eta * (shaft power LEFT AFTER the accessories) / V
    T_cruise = eta_guess * max(P_shaft - P_ACCESSORY, 0.0) / V
    # static: ideal T = (2 rho A P^2)^(1/3), degraded by FoM
    T_static_ideal = (2 * rho * A * P_shaft ** 2) ** (1 / 3)
    return T_cruise, T_static_ideal * 0.65


def propulsion_report(mtow):
    print()
    print("=" * 74)
    print("5. PROPULSION — engine choice and propeller match")
    print("=" * 74)
    print("  SELECTED: Orbital Corporation 50 cc heavy-fuel two-stroke")
    print(f"     {ENG_POWER_KW:.1f} kW @ {ENG_RPM} rpm | {ENG_MASS:.1f} kg dry |"
          f" BSFC {ENG_BSFC:.3f} kg/kWh typical")
    print(f"     {ENG_ELEC_W:.0f} W electrical | {ENG_TMIN:.0f} to +{ENG_TMAX:.0f} C |"
          f" JP-5/JP-8/Jet-A + gasoline")
    print("\n  WHY NOT THE 100 cc CLASS THE PAGES ASSUME")
    V_cr = V_CRUISE_DESIGN
    CD0, k, e, _ = drag_polar(V_cr, RHO_CR, MU_CR, stores=True)
    W = mtow * G0
    q = 0.5 * RHO_CR * V_cr ** 2
    CL = W / (q * S_REF)
    CD = CD0 + k * CL * CL
    P_req = q * S_REF * CD * V_cr / ETA_PROP + P_ACCESSORY
    print(f"     cruise shaft power required at {V_cr:.2f} m/s = {P_req:,.0f} W"
          f"   (of which {P_ACCESSORY:,.0f} W is the alternator)")
    for name, kw in (("DA-100L (100cc)", 7300), ("DA-100 EFI (100cc)", 5500),
                     ("Orbital 50cc HFE", ENG_POWER_KW * 1000)):
        print(f"     {name:<22}{kw:6,.0f} W rated -> cruise at"
              f" {P_req/kw:5.1%} of rated")
    print(f"     A two-stroke at 15% load runs far off its BSFC island; at"
          f" {ENG_CRUISE_LOAD_FRAC:.0%} it does not.")
    print("     Right-sizing the engine is worth more range than any airframe change here.")
    print(f"     The shaft power above now CHARGES the accessories. The alternator has")
    print(f"     to make {ELEC_STEADY_W:.0f} W of continuous electrical load"
          f" ({ELEC_EQUIP_CRUISE_W:.0f} W of equipment from")
    print(f"     `sys` plus {ELEC_ACTUATION_W:.0f} W of actuation from `dyn`, which was in"
          f" neither count) at")
    print(f"     {ALT_ETA:.0%} efficiency, so it takes {P_ACCESSORY:,.0f} W off the"
          f" crankshaft before the propeller")
    print(f"     sees any of it — {P_ACCESSORY/P_req:.0%} of the cruise shaft power. Layer 1")
    print(f"     charged the crankshaft for propeller power only.")

    print("\n  PROPELLER MATCH")
    P_sh = power_available(CRUISE_ALT)
    for D in (0.56, 0.61, 0.66, 0.71):
        Tc, Ts = prop_match(V_cr, RHO_CR, P_sh, D)
        print(f"     D {D*39.37:4.1f} in  cruise thrust {Tc:6.1f} N"
              f" | static (SL, full) {prop_match(V_cr,RHO_SL,ENG_POWER_KW*1000,D)[1]:6.1f} N"
              f" | T/W {prop_match(V_cr,RHO_SL,ENG_POWER_KW*1000,D)[1]/(mtow*G0):.2f}")

    # F-21. The static T/W gate, and why it is the wrong gate.
    print(f"\n  THE CATAPULT GATE — restated, because layer 1 published a pass it did")
    print(f"  not have. The static thrust above is an actuator disc degraded by an")
    print(f"  ASSUMED figure of merit of 0.65. `prop` designs the blade and integrates")
    _tw_l1 = PROP_T_RELEASE_L1_N / (MASS_BASELINE_L1 * G0)
    print(f"  it: {PROP_T_RELEASE_L1_N:.1f} N at the {CAT_EXIT_V_L1:.2f} m/s launch"
          f" equilibrium, T/W {_tw_l1:.3f} at layer 1's")
    print(f"  {MASS_BASELINE_L1:.2f} kg — a {1-_tw_l1/CATAPULT_TW_GATE:.0%} shortfall against"
          f" the {CATAPULT_TW_GATE:.2f} gate this file")
    print(f"  used to print as met. AT THE MASS THAT EXISTS IT IS WORSE, and `prop`")
    print(f"  publishes it as a live failure: {PROP_T_RELEASE_N:.1f} N at"
          f" {CAT_EXIT_V_FACTOR*stall_speed(mtow, RHO_SL, clmax_3d()):.2f} m/s,")
    print(f"  T/W {PROP_T_RELEASE_N/(mtow*G0):.3f} against the same"
          f" {CATAPULT_TW_GATE:.2f} gate — a"
          f" {1-PROP_T_RELEASE_N/(mtow*G0)/CATAPULT_TW_GATE:.0%} shortfall,")
    print(f"  and NOTHING in this revision closes it.")
    print(f"  BUT THE GATE IS ALSO THE WRONG CRITERION, and that is `prop`'s reading:")
    print(f"  a catapult-launched aircraft is already flying at 1.2 Vs at release, so")
    print(f"  what matters is the climb gradient it can hold, not a static T/W it never")
    print(f"  operates at. R-PROP-3 replaces it with a climb-gradient gate:")
    v_rel = 1.2 * stall_speed(mtow, RHO_SL, clmax_3d())
    CD0r, kr, _, _ = drag_polar(v_rel, RHO_SL, MU_SL, stores=True)
    qr = 0.5 * RHO_SL * v_rel * v_rel
    CLr = mtow * G0 / (qr * S_REF)
    Dr = qr * S_REF * (CD0r + kr * CLr * CLr)
    Tr = ETA_PROP * max(ENG_POWER_KW * 1000 - P_ACCESSORY, 0.0) / v_rel
    grad = (Tr - Dr) / (mtow * G0)
    print(f"     release speed 1.2 Vs           {v_rel:6.2f} m/s at {mtow:.2f} kg")
    print(f"     thrust available at release    {Tr:6.1f} N"
          f"   (eta {ETA_PROP:.3f}, accessories charged)")
    print(f"     drag at release                {Dr:6.1f} N")
    print(f"     CLIMB GRADIENT                 {grad:6.3f}"
          f"   gate >= {CAT_CLIMB_GATE:.2f}   "
          f"{'MET' if grad >= CAT_CLIMB_GATE else 'NOT MET'}")
    print(f"     `prop` computes {PROP_CLIMB_GRAD_L1:.3f} at layer 1's"
          f" {MASS_BASELINE_L1:.2f} kg on a standard")
    print(f"     day and states the hot-and-high case as UNCHECKED. This aircraft is")
    print(f"     {mtow/MASS_BASELINE_L1-1:+.0%} heavier than that, so the gate has to be re-flown at"
          f" altitude and")
    print(f"     temperature before launch is claimed. THAT CASE NOW HAS AN OWNER:")
    print(f"     `ops` flies it and finds the gradient gate — not the launcher — is")
    print(f"     what binds, at {OPS_DA_CEILING_GRAD_M:,.0f} m of density altitude"
          f" ({OPS_DA_CEILING_CHARGE_M:,.0f} m for the")
    print(f"     launcher charge). So the corner is CHECKED and it DOES NOT CLOSE above")
    print(f"     that altitude — a sea-level field on a hot day. The cheap launcher fix")
    print(f"     moves the wrong ceiling; what moves the binding one is thrust or mass.")
    return P_req


# ──────────────────────────────────────────────────────── 6. performance
def stall_speed(m, rho, clmax):
    return math.sqrt(2 * m * G0 / (rho * S_REF * clmax))


def clmax_3d():
    """3-D CL_max from the 2-D section, Re-corrected and swept/taper-corrected."""
    # Re correction: 4415 at Re ~8e5 loses roughly 0.12 CL_max against Re 3e6
    cl2d = CLMAX_2D_RE3E6 - 0.12
    return 0.90 * cl2d      # 0.90 for a straight-tapered finite wing with washout


def performance_report(mtow):
    print()
    print("=" * 74)
    print("6. PERFORMANCE — re-derived from the geometry above")
    print("=" * 74)
    CLMAX = clmax_3d()
    print(f"  CL_max (3-D, Re-corrected)   {CLMAX:.2f}   "
          f"[was 1.2 asserted, family standard says 1.5]")
    vs_sl = stall_speed(mtow, RHO_SL, CLMAX)
    vs_cr = stall_speed(mtow, RHO_CR, CLMAX)
    print(f"  stall, sea level, {mtow:.1f} kg   {vs_sl:5.2f} m/s"
          f"   -> catapult exit at 1.2 Vs = {1.2*vs_sl:.2f} m/s")
    print(f"  stall at {CRUISE_ALT:.0f} m            {vs_cr:5.2f} m/s")
    ke = 0.5 * mtow * (1.2 * vs_sl) ** 2
    print(f"  launch kinetic energy        {ke:,.0f} J   (mid load-out, this geometry)")

    print("\n  CRUISE SWEEP (semi-recessed stores, loaded)")
    print(f"    {'V m/s':>7}{'CL':>8}{'CD':>9}{'L/D':>7}{'P_req W':>10}{'% rated':>9}")
    best = None
    for V in sorted((22, 25, 28, V_CRUISE_DESIGN, V_CRUISE_DESIGN_L1, 33, 36, 40)):
        CD0, k, e, _ = drag_polar(V, RHO_CR, MU_CR, stores=True)
        q = 0.5 * RHO_CR * V * V
        CL = mtow * G0 / (q * S_REF)
        CD = CD0 + k * CL * CL
        LD = CL / CD
        P = q * S_REF * CD * V / ETA_PROP + P_ACCESSORY
        frac = P / (ENG_POWER_KW * 1000)
        mark = ("  <- Vc, adopted" if abs(V - V_CRUISE_DESIGN) < 1e-9 else
                ("  <- the 30 m/s this file used to require"
                 if abs(V - V_CRUISE_DESIGN_L1) < 1e-9 else ""))
        print(f"    {V:7.2f}{CL:8.3f}{CD:9.4f}{LD:7.2f}{P:10,.0f}{frac:9.1%}{mark}")
        if best is None or LD > best[1]:
            best = (V, LD, P)
    print(f"    best L/D {best[1]:.2f} at {best[0]:.2f} m/s")
    print(f"    P_req is SHAFT power and includes the {P_ACCESSORY:,.0f} W the alternator")
    print(f"    takes; % rated is against the sea-level rating, not the lapsed power.")
    # R-PD-VC. The design cruise speed is DERIVED above, not inherited. This
    # block shows the derivation, shows what it replaced, and shows the power
    # margin that makes it a cruise setting rather than a dash.
    P_have = power_available(CRUISE_ALT)
    P_need = power_required_level(V_CRUISE_DESIGN, mtow)
    P_old = power_required_level(V_CRUISE_DESIGN_L1, mtow)
    print(f"\n    R-PD-VC  THE DESIGN CRUISE SPEED, RE-ISSUED AT THE MASS THAT EXISTS")
    print(f"      This file used to require {V_CRUISE_DESIGN_L1:.1f} m/s at"
          f" {CRUISE_ALT:,.0f} m. That requirement was written at")
    print(f"      {MASS_BASELINE_L1:.2f} kg and was never fed the re-baseline to"
          f" {mtow:.2f} kg ({mtow/MASS_BASELINE_L1-1:+.0%}), nor the")
    print(f"      {P_ACCESSORY:,.0f} W of alternator load that nobody used to charge to the"
          f" crankshaft.")
    print(f"      {'maximum level speed Vh at MTOW':<44}{V_MAX_LEVEL:8.2f} m/s")
    print(f"      {'Vc = ' + format(VC_OVER_VH, '.2f') + ' Vh, FAR-23.335(a)(3)':<44}"
          f"{V_CRUISE_DESIGN:8.2f} m/s   ADOPTED")
    print(f"      {'the requirement this replaces':<44}"
          f"{V_CRUISE_DESIGN_L1:8.2f} m/s   {V_CRUISE_DESIGN_L1-V_MAX_LEVEL:+.2f} m/s"
          f" ABOVE Vh")
    print(f"      {'`prop`, best range searched on BEMT + Willans':<44}"
          f"{26.81:8.2f} m/s   independent check,"
          f" {26.81/V_CRUISE_DESIGN-1:+.2%}")
    v_floor = (VC_FLOOR_COEF * math.sqrt((mtow / S_REF) * KGM2_TO_PSF)) * KT_TO_MS
    print(f"      The Vc floor of {VC_FLOOR_COEF:.0f}*sqrt(W/S) is {v_floor:.1f} m/s at"
          f" {mtow/S_REF:.1f} kg/m^2, which this")
    print(f"      aeroplane cannot reach at any altitude, so the binding half of the")
    print(f"      rule is the 0.9 Vh allowance and not the floor.")
    print(f"\n      POWER AT THE ADOPTED CRUISE POINT, at {mtow:.2f} kg,"
          f" {CRUISE_ALT:,.0f} m")
    print(f"        shaft power available (lapsed)   {P_have:7,.0f} W")
    print(f"        shaft power required at Vc       {P_need:7,.0f} W"
          f"   load fraction {P_need/P_have:.3f}")
    print(f"        margin                           {P_have-P_need:+7,.0f} W"
          f"   {'CLOSES' if P_have >= P_need else 'DOES NOT CLOSE'}")
    print(f"        {'the same sum at ' + format(V_CRUISE_DESIGN_L1, '.0f') + ' m/s':<33}"
          f"{P_old:7,.0f} W   load fraction {P_old/P_have:.3f}")
    print(f"        {'margin':<33}{P_have-P_old:+7,.0f} W"
          f"   {'CLOSES' if P_have >= P_old else 'DOES NOT CLOSE'}")
    p_surge = (ELEC_SURGE_W - ELEC_STEADY_W) / ALT_ETA
    print(f"\n      WHY 0.9 Vh AND NOT Vh. The 10% of speed buys"
          f" {P_have-P_need:,.0f} W of shaft power,")
    print(f"      and the aeroplane needs it: the terminal phase raises the electrical")
    print(f"      load {ELEC_STEADY_W:.1f} -> {ELEC_SURGE_W:.1f} W, which at an"
          f" {ALT_ETA:.2f} chain is a further {p_surge:,.0f} W")
    print(f"      off the crankshaft — {p_surge/P_have:.1%} of everything the engine makes"
          f" up here. At Vc the")
    print(f"      margin covers it with {P_have-P_need-p_surge:+,.0f} W to spare; at"
          f" {V_CRUISE_DESIGN_L1:.0f} m/s there is no margin to")
    print(f"      cover it with, on this propeller or on a geared one.")
    print(f"\n      THE GEARED PROPELLER, PRICED AND REJECTED. `prop`'s 2.2:1 860 mm")
    print(f"      candidate holds 30.49 m/s and closes the mission at"
          f" {V_CRUISE_DESIGN_L1:.0f} m/s for 0.55 kg")
    print(f"      of gearbox and 11% of the radius (206 km against 231 km). It is not")
    print(f"      adopted: its OWN best-range speed is 26.19 m/s, so the gearbox buys")
    print(f"      the ability to fly at a speed nobody would choose; holding"
          f" {V_CRUISE_DESIGN_L1:.0f} m/s on")
    print(f"      it takes 97.9% of available shaft power continuously and leaves")
    print(f"      0.07 m/s of excess climb rate, which is less than the terminal-phase")
    print(f"      surge above; and `prop` down-selects on range and picks the direct")
    print(f"      drive, so declaring a gearbox here would publish two propellers for")
    print(f"      one aeroplane. The requirement moved. The propulsion did not.")

    print("\n  MISSION FUEL BUDGET — taken out before any range is claimed")
    fuel_total = FUEL_MASS
    # climb: integrate excess-power time to 3,000 m at the rates computed below
    t_climb = 0.0
    for h0, h1 in ((0, 1000), (1000, 2000), (2000, 3000)):
        rho, _, mu = isa((h0 + h1) / 2)
        Pa = (power_available((h0 + h1) / 2) - P_ACCESSORY) * ETA_PROP
        V = math.sqrt(2 * mtow * G0 / (rho * S_REF * 0.9))
        CD0c, kc, _, _ = drag_polar(V, rho, mu, stores=True)
        qc = 0.5 * rho * V * V
        CLc = mtow * G0 / (qc * S_REF)
        Pr = qc * S_REF * (CD0c + kc * CLc * CLc) * V
        t_climb += (h1 - h0) / ((Pa - Pr) / (mtow * G0))
    e_climb_kwh = power_available(1500) / 1000 * (t_climb / 3600)
    f_climb = e_climb_kwh * ENG_BSFC_PARTIAL
    f_start = 0.10
    f_loiter = (1.30 * (0.5 / 1)) * ENG_BSFC_PARTIAL       # 30 min at ~1.3 kW
    f_reserve = 0.15 * fuel_total
    f_cruise = fuel_total - f_start - f_climb - f_loiter - f_reserve
    print(f"     start, taxi, launch          {f_start:5.2f} kg")
    print(f"     climb to {CRUISE_ALT:.0f} m ({t_climb/60:.1f} min)   {f_climb:5.2f} kg")
    print(f"     30 min loiter over target    {f_loiter:5.2f} kg")
    print(f"     reserve (15%)                {f_reserve:5.2f} kg")
    print(f"     -> available for cruise      {f_cruise:5.2f} kg  of {fuel_total:.2f} kg")

    print("\n  RANGE — Breguet on the CRUISE fuel only, with the real drag model")
    print("  F-03. The crankshaft is now charged for the alternator. The propeller")
    print("  gets the shaft power that is LEFT: R = (eta * (1 - P_acc/P_shaft) / (c g))")
    print("  * L/D * ln(m1/m2). Layer 1 gave the propeller the whole crankshaft and")
    print("  generated the electrical load for free — the largest single correction to")
    print("  a layer-1 headline number in the package, and `sys` and `prop` found it")
    print("  independently and agree to 1.8% on two different methods.")
    fuel = f_cruise
    m1 = mtow
    m2 = mtow - fuel
    rows = []
    for V, label in ((28, "best-endurance-ish"),
                     (V_CRUISE_DESIGN, "design cruise, adopted")):
        CD0, k, e, _ = drag_polar(V, RHO_CR, MU_CR, stores=True)
        q = 0.5 * RHO_CR * V * V
        CL = m1 * G0 / (q * S_REF)
        LD = CL / (CD0 + k * CL * CL)
        for eta, bsfc, tag in (
                (ETA_PROP_L1, ENG_BSFC_CONS,
                 "layer-1 pair, conservative"),
                (ETA_PROP, ENG_BSFC_PARTIAL,
                 "prop BEMT + Willans line")):
            P_prop = q * S_REF * (CD0 + k * CL * CL) * V / eta
            P_shaft = P_prop + P_ACCESSORY
            c = bsfc / (1000 * 3600)          # kg/Ws
            R = ((eta * (1 - P_ACCESSORY / P_shaft) / (c * G0))
                 * LD * math.log(m1 / m2) / 1000)
            print(f"    {V:5.2f} m/s ({label:<22}) eta {eta:.3f} BSFC {bsfc:.3f}"
                  f" ({tag:<26}) range {R:6.0f} km  radius {R/2:5.0f} km")
            rows.append((V, R / 2))
    r_lo = min(r for V, r in rows if V == V_CRUISE_DESIGN)
    r_hi = max(r for V, r in rows if V == V_CRUISE_DESIGN)
    print(f"\n    PUBLISH A BAND, NOT A POINT: radius {r_lo:.0f}-{r_hi:.0f} km at design")
    print(f"    cruise, against the {RADIUS_PUBLISHED_L1_KM:.0f} km this file used to publish."
          f" The low end is")
    print(f"    layer 1's own efficiency and BSFC with the alternator charged; the high")
    print(f"    end adds `prop`'s BEMT propeller and its Willans-line part-load BSFC,")
    print(f"    and BOTH of those rest on models with no measurement behind them. The")
    print(f"    band collapses when the completion ledger's items 2 and 3 are done — a")
    print(f"    propeller map and a dyno run. `fischer26m_mass.py` integrates the same")
    print(f"    mission properly (climb and cruise legs, mass steps, the corrected")
    print(f"    polar) rather than closing it in one Breguet step, and the package")
    print(f"    ADJUDICATES on that integration at"
          f" {RADIUS_ADJUDICATED_KM:.0f} km in a"
          f" {RADIUS_ADJUDICATED_LO_KM:.0f}-{RADIUS_ADJUDICATED_KM:.0f} km band.")
    print(f"    This file is a two-point Breguet check on that, not a substitute, and")
    print(f"    it reads {r_hi/RADIUS_ADJUDICATED_KM-1:+.0%} against the adjudicated point"
          f" at its own high end")
    print(f"    and {r_lo/RADIUS_ADJUDICATED_LO_KM-1:+.0%} against the low one — the two"
          f" methods bracket the same")
    print(f"    band from the same unmeasured BSFC, which is the point of publishing it.")
    print("    Radius = range/2. Start, climb, loiter and reserve are already deducted")
    print("    above, so these are out-and-back figures, not still-air maxima.")

    print("\n  CLIMB")
    for h in (0, 1000, 2000, 3000, 4000):
        rho, _, mu = isa(h)
        Pa = (power_available(h) - P_ACCESSORY) * ETA_PROP
        V = math.sqrt(2 * mtow * G0 / (rho * S_REF * 0.9))
        CD0, k, _, _ = drag_polar(V, rho, mu, stores=True)
        q = 0.5 * rho * V * V
        CL = mtow * G0 / (q * S_REF)
        Pr = q * S_REF * (CD0 + k * CL * CL) * V
        roc = (Pa - Pr) / (mtow * G0)
        print(f"    {h:5.0f} m   V {V:5.1f} m/s   P_avail {Pa:6,.0f} W"
              f"   P_req {Pr:6,.0f} W   RoC {roc:5.2f} m/s")

    print("\n  ELECTRICAL")
    for name, w in ELEC_LOADS:
        print(f"    {name:<34}{w:6.0f} W")
    print(f"    {'layer 1 steady, as it stood':<34}{ELEC_L1_STEADY_W:6.0f} W"
          f"   surge {ELEC_L1_SURGE_W:.0f} W")
    print(f"    That list used to live inside this print statement, so the three")
    print(f"    modules that needed it could not import it and all three copied it.")
    print(f"    It is now module scope — and it is also wrong on both sides:")
    print(f"    {'sys, equipment build-up, cruise':<34}{ELEC_EQUIP_CRUISE_W:6.1f} W")
    print(f"    {'sys, terminal phase (worst)':<34}{ELEC_EQUIP_TERMINAL_W:6.1f} W")
    print(f"    {'dyn, actuation, average':<34}{ELEC_ACTUATION_W:6.1f} W"
          f"   in neither count before this")
    print(f"    {'ADOPTED continuous':<34}{ELEC_STEADY_W:6.1f} W"
          f"   ADOPTED surge {ELEC_SURGE_W:.1f} W")
    # THE VERDICT IS A BRANCH, NOT A SENTENCE. This block used to end with a
    # typed "IT DOES NOT CLOSE" beside a margin the same print statement had
    # just computed as POSITIVE: the continuous load closes on the 250 W
    # assumption and always did, and it was the SURGE and the delivered-power
    # curve that never closed. Both verdicts are now generated from the
    # comparison, at every supply the file knows about, so the sentence cannot
    # go stale again while the numbers move under it.
    for tag, supply in (("layer 1's ASSUMED alternator", ENG_ELEC_W),
                        ("what that machine DELIVERS at cruise rpm (sys)",
                         ALT_DELIVERED_CRUISE_W),
                        ("...and at descent rpm, its worst point (sys)",
                         ALT_DELIVERED_DESCENT_W),
                        ("the ADOPTED upgrade, sys at a 20% margin",
                         ALT_RATING_W)):
        d_c, d_s = supply - ELEC_STEADY_W, supply - ELEC_SURGE_W
        print(f"      {tag}")
        print(f"        {supply:6.0f} W   cont {d_c:+5.0f} W"
              f" {'CLOSES' if d_c >= 0 else 'NO':<7}"
              f"surge {d_s:+5.0f} W {'CLOSES' if d_s >= 0 else 'NO'}")
    _fails = [t for t, w in (("continuous", ELEC_STEADY_W), ("surge", ELEC_SURGE_W))
              if ENG_ELEC_W - w < 0.0]
    _fails_up = [t for t, w in (("continuous", ELEC_STEADY_W), ("surge", ELEC_SURGE_W))
                 if ALT_RATING_W - w < 0.0]
    print(f"    ON THE {ENG_ELEC_W:.0f} W LAYER 1 ASSUMED:")
    print(f"    " + ("everything closes."
             if not _fails else
             f"the {' and the '.join(_fails)} load"
             f"{'s do' if len(_fails) > 1 else ' does'} NOT close,"
             f" worst case {min(ENG_ELEC_W-ELEC_STEADY_W, ENG_ELEC_W-ELEC_SURGE_W):+.0f} W."))
    print(f"    And the SUPPLY is not constant: the same machine gives"
          f" {ALT_DELIVERED_CRUISE_W:.0f} W at cruise")
    print(f"    rpm and {ALT_DELIVERED_DESCENT_W:.0f} W in descent, so the assumed rating is"
          f" not even")
    print(f"    delivered — the descent point is"
          f" {ALT_DELIVERED_DESCENT_W-ELEC_STEADY_W:+.0f} W on the CONTINUOUS load alone.")
    print(f"    ON THE {ALT_RATING_W:.0f} W UPGRADE THIS FILE HAS ADOPTED:")
    print(f"    " + ("both the continuous and the surge case CLOSE"
                     if not _fails_up else
                     f"the {' and the '.join(_fails_up)} case still does not close")
          + f", by {ALT_RATING_W-ELEC_SURGE_W:+.0f} W at the surge.")
    print(f"    That upgrade is carried in the weight statement above"
          f" ({M_ALTERNATOR_UP:.2f} kg) and")
    print(f"    charged to the crankshaft in the range calculation"
          f" ({P_ACCESSORY:,.0f} W of shaft")
    print(f"    power). Nobody carried either before. The 250 W row is kept because it")
    print(f"    is what layers 1-2 were sized against, not because anything uses it.")
    print(f"    STILL OPEN (D3 orphan): the EW payload that drives the terminal load has")
    print(f"    no specification anywhere. `sys` assumes {EW_PAYLOAD_W:.0f} W at"
          f" {EW_PAYLOAD_DUTY:.0%} duty and says so;")
    print(f"    that assumed duty is {EW_PAYLOAD_W*EW_PAYLOAD_DUTY:.0f} W of the"
          f" {ELEC_EQUIP_TERMINAL_W:.0f} W terminal figure — i.e."
          f" {EW_PAYLOAD_W*EW_PAYLOAD_DUTY/ELEC_EQUIP_TERMINAL_W:.0%}")
    print(f"    of the load that sizes the alternator rests on an assumed duty cycle.")


# ────────────────────────── D3 ORPHANED REQUIREMENTS THAT BELONG TO THIS FILE
# The cross-check's D3 list holds requirements one module STATED and no module
# ACCEPTED. Eight of them have no mechanical test in the audit, which means they
# stay open by assertion until somebody writes a resolution down. Four of the
# eight are this file's: two because this file already owns the number they are
# about, one because it owns the stack-up, and one because it is not a design
# item at all and saying so is the resolution. Each is answered here with what
# closes it, who should hold it, or why it belongs to the programme.
def orphan_report():
    print()
    print("=" * 74)
    print("4c. D3 ORPHANED REQUIREMENTS — the four that land on layer 1")
    print("=" * 74)

    # ── D3-1: the wing-body fillet and the dA/dx step ────────────────────────
    cd_f, k_f, _e, _p = drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR)
    cd_u, k_u, _e, _p = drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR,
                                   q_wing=Q_WING_UNFILLETED)
    ld_f = 0.5 * math.sqrt(1.0 / (k_f * cd_f))
    ld_u = 0.5 * math.sqrt(1.0 / (k_u * cd_u))
    print("\n  D3-1  WING-BODY FILLET AND THE DRAG CREDIT FOR THE dA/dx STEP")
    print("        stated by `loft`, owned by nobody.")
    print("        RESOLUTION: ACCEPTED HERE, because this file has already spent it.")
    print(f"        The build-up charges Q = {Q_INTERFERENCE['wing']:.2f} at the wing-body")
    print(f"        junction, which is Raymer table 12.6's FILLETED value; the")
    print(f"        unfilleted band starts at {Q_WING_UNFILLETED:.2f}. So the fillet is not an")
    print(f"        improvement this package may choose to make — every drag,")
    print(f"        power and radius number in it is already conditional on the")
    print(f"        fillet existing. Priced, at the design cruise point:")
    print(f"          {'CD0 with the fillet (adopted)':<42}{cd_f:8.5f}   L/D {ld_f:5.2f}")
    print(f"          {'CD0 with no fillet, Q = '+format(Q_WING_UNFILLETED,'.2f'):<42}"
          f"{cd_u:8.5f}   L/D {ld_u:5.2f}")
    print(f"          {'cost of not building it':<42}{cd_u-cd_f:+8.5f}"
          f"   {ld_u/ld_f-1:+.1%} of L/D,")
    print(f"        and because Breguet range is linear in L/D that is the same"
          f" {ld_u/ld_f-1:+.1%}")
    print(f"        off the radius. OWNER: this file for the drag credit; `loft` for")
    print(f"        the geometry that earns it. REQUIREMENT R-PD-FILLET: the loft must")
    print(f"        carry a wing-body fillet, and the dA/dx step through the junction")
    print(f"        must be faired, or this file's polar must be re-issued at"
          f" Q = {Q_WING_UNFILLETED:.2f}.")

    # ── D3-7: the z and y coordinates of MASS_ITEMS ──────────────────────────
    print("\n  D3-7  z AND y COORDINATES FOR MASS_ITEMS")
    print("        stated by `cav`, `dyn` and `sys`, each of which invented its own")
    print("        vertical spread to get an inertia tensor; owned by nobody.")
    print("        RESOLUTION: GENUINELY OPEN, AND IT BELONGS HERE. This file owns")
    print(f"        MASS_ITEMS and publishes {len(MASS_ITEMS)} rows with an x arm and no y or z.")
    print("        Three modules therefore each assumed a z column and their Iyy")
    print("        disagree; no analysis downstream of an inertia tensor — dutch")
    print("        roll, the tip-off rate at release, store separation — is better")
    print("        than that disagreement. It is NOT closed by this revision, because")
    print("        adding a z column is a layout decision that needs the loft's")
    print("        internal arrangement and this file must not invent a fourth one.")
    print("        REQUIREMENT R-PD-ZY: extend MASS_ITEMS to (name, m, x, y, z, note)")
    print("        from `loft`'s internal arrangement, publish Ixx/Iyy/Izz here once,")
    print("        and delete the three assumed z columns. ACCEPTANCE: the three")
    print("        modules' Iyy agree to within 5% because they read the same column.")

    # ── D3-11: the 430 mm belly width closure ────────────────────────────────
    v = volume_closure()
    short = 0.0046                 # m per side, loft's rounded-section finding
    print("\n  D3-11 THE {:.0f} mm BELLY WIDTH CLOSURE".format(W_FUSE * 1000))
    print("        stated by `loft`: the width check goes false once the belly is a")
    print("        real rounded section rather than a rectangle. Owned by nobody —")
    print("        the cross-check closed the LENGTH half of the same stack-up.")
    print("        RESOLUTION: SPLIT, AND BOTH HALVES NOW HAVE A NAME. The stack-up")
    print("        is this file's and it is DERIVED, not assumed:")
    print(f"          {'2 x store width':<34}{2*STORE_W*1000:7.1f} mm")
    print(f"          {'+ keel':<34}{KEEL_W*1000:7.1f} mm")
    print(f"          {'+ 2 x skin':<34}{2*SKIN_T*1000:7.1f} mm")
    print(f"          {'= W_FUSE, flat-sided':<34}{v['w_need']*1000:7.1f} mm"
          f"   fits: {'YES' if v['fits_width'] else 'NO'}")
    print(f"        The SHAPE is `loft`'s, and on a rounded section it loses"
          f" {short*1000:.1f} mm a")
    print(f"        side at the bay, i.e. {2*short*1000:.1f} mm of the stack-up above. Two ways")
    print("        to close it, and they belong to two different modules:")
    print(f"          a) `loft` flattens the belly locally over the bay — no mass, no")
    print(f"             width, and the fairing is already required by D3-1 above;")
    print(f"          b) this file grows W_FUSE by {2*short*1000:.1f} mm, which is"
          f" {2*short/W_FUSE:+.1%} of width and")
    print(f"             re-opens the volume closure that today carries"
          f" {v['margin']:+.1f} L of margin.")
    print("        OWNER: `loft`, on option (a), which is the cheaper of the two and")
    print("        the only one that does not move a number this file publishes.")
    print("        REQUIREMENT R-PD-BELLY: `loft` states the local belly section over")
    print(f"        the bay and confirms {v['w_need']*1000:.0f} mm of flat width at the store line,")
    print("        or this file re-runs the volume and drag closures at the wider body.")

    # ── D3-9: the EW payload specification ───────────────────────────────────
    print("\n  D3-9  EW PAYLOAD SPECIFICATION")
    print("        stated by `sys`, which assumes a draw and a duty cycle and says so;")
    print("        this file names the surge it drives. Owned by nobody.")
    print("        RESOLUTION: NOT A DESIGN ITEM. IT BELONGS TO THE PROGRAMME.")
    print(f"        There is no payload to specify: nothing in this package chooses an")
    print(f"        EW payload, and no module can derive one. What the ASSUMPTION is")
    print(f"        worth is computable, and that is the resolution this file can give:")
    print(f"          {'sys assumed draw x duty':<40}"
          f"{EW_PAYLOAD_W:.0f} W x {EW_PAYLOAD_DUTY:.0%}"
          f" = {EW_PAYLOAD_W*EW_PAYLOAD_DUTY:.0f} W")
    print(f"          {'terminal-phase electrical load':<40}{ELEC_EQUIP_TERMINAL_W:.1f} W")
    print(f"          {'fraction of it that is the assumption':<40}"
          f"{EW_PAYLOAD_W*EW_PAYLOAD_DUTY/ELEC_EQUIP_TERMINAL_W:.0%}")
    print(f"          {'alternator sized on it':<40}{ALT_RATING_W:.0f} W,"
          f" {M_ALTERNATOR_UP:.2f} kg")
    print(f"          {'shaft power it costs the crankshaft':<40}"
          f"{P_ACCESSORY:,.1f} W")
    print(f"        A {EW_PAYLOAD_DUTY:.0%} duty cycle on an unspecified payload is therefore"
          f" carrying")
    print(f"        {M_ALTERNATOR_UP*EW_PAYLOAD_W*EW_PAYLOAD_DUTY/ELEC_EQUIP_TERMINAL_W:.3f} kg"
          f" of alternator and"
          f" {P_ACCESSORY*EW_PAYLOAD_W*EW_PAYLOAD_DUTY/ELEC_EQUIP_TERMINAL_W:.0f} W of shaft power."
          f" No module may")
    print(f"        close it. REQUIREMENT R-PD-EW: the programme states the payload,")
    print(f"        its draw and its duty cycle, and `sys` re-runs the bus. Until then")
    print(f"        the alternator rating is an assumption with a mass attached to it.")
    print()
    print("  THE OTHER FOUR untestable D3 rows are answered in the modules that own")
    print("  them: the reefing design in `rec`, the firewall fire case and the")
    print("  vibration qualification in `ops` (as programme items), and skin")
    print("  buckling between ribs in `lam`.")


# ─────────────────────────────────────────────────────────── assumptions
ASSUMPTIONS = [
    ("cruise propeller efficiency ETA_PROP", "MODELLED, not measured — `prop`'s "
     "blade-element momentum design of the actual diameter and pitch. Layer 1's "
     "earlier figure is kept as ETA_PROP_L1 and the range is published as a band "
     "across the two. A propeller map collapses it."),
    ("partial-load BSFC ENG_BSFC_PARTIAL", "MODELLED — a Willans line anchored on "
     "the manufacturer's published 0.340 at an ASSUMED fmep and an ASSUMED "
     "placement of that figure at the rated point. ENG_BSFC_CONS keeps layer 1's "
     "conservative value as the other end of the band. A dyno map collapses it."),
    ("cavity Cd for a semi-recessed store", "`cav`'s build-up, which replaces one "
     "estimate with another: the completion ledger's CFD-or-tunnel item is "
     "UNCHANGED. What has changed is that the old Hoerner figure is now known to "
     "be at the wrong end of the range, not merely uncertain."),
    ("cooling drag 6%, protuberances 8% of clean CD0", "standard build-up "
     "allowances (Raymer). `install`'s momentum-method duct is 0.00144, and on "
     "the LOFTED body 6% of clean is 0.00121 — so the same physical duct is ~19% "
     "over the allowance, not the +10% install measured against the old box."),
    ("alternator specific power 300 W/kg", "ASSUMED, for the mass of the 250->389 W "
     "upgrade. It is 0.46 kg and no supplier has been asked."),
    ("the fuselage shell, 3.40 -> 6.65 kg", "`lam` builds it ply by ply, but its "
     "5 mm skin is a GEOMETRIC result — the width closure fixes it so the payload "
     "fits — and it carries margins of +35 and +147. 0.74 kg is recoverable by "
     "reopening the 430 mm width closure, which is a layout decision with no owner."),
    ("the z and y coordinates of every mass item", "this file gives x only. `cav`, "
     "`dyn` and `sys` each invented a vertical spread to get an inertia tensor and "
     "they differ by 42% in Iyy. A z column here would close it."),
    ("CL_max 3-D = 0.90 x (2-D at design Re)", "standard finite-wing factor; "
     "washout and the fuselage carry-through will move it"),
    ("Vc = 0.9 Vh, the design cruise speed", "the RULE is cited (FAR-23.335(a)(3): "
     "Vc need not exceed 0.9 Vh, which is the binding half here because the "
     "33*sqrt(W/S) floor is above anything this aeroplane can fly) and Vh is "
     "computed from this file's own polar and lapsed power. What is ASSUMED is "
     "that 10% of speed is the right margin to hold: it is chosen because it "
     "covers the terminal-phase electrical surge with a stated 95 W to spare, and "
     "`prop`'s independently searched best-range speed lands 0.03% away from it. "
     "A hot-day and high-altitude re-run has NOT been done and would move it."),
    ("the 35 mm wing station, and the neutral point it is sized against",
     "the SHIFT is solved, not assumed. What is assumed is the neutral point "
     "band it is solved against: the handbook downwash gradient at one end and "
     "`cav`'s vortex lattice at the other, and cav's answer rests on a tail "
     "HEIGHT cav assumed. Fixing that height on the loft and re-running the VLM "
     "is what turns this shift from a bracket into a number. The closure is "
     "sized on the pessimistic end, so a better VLM can only relax it."),
    ("the recovery arms X_REC_AFT / X_REC_BAG / X_REC_FWD", "loft's packing "
     "stations, kept while rec's CONVERGED masses were taken. rec reads this "
     "file's composite recovery arm back out of MASS_ITEMS, so the moment the "
     "masses moved the arm moved too, 1.171 -> 1.183 m. That loop has taken one "
     "turn here and is NOT converged; the CG slack reported in section 4b is what "
     "bounds it."),
]


# ═══════════════════════════════════════════════════════════ 8. SELF-CHECK
def selfcheck(verbose=True):
    """
    Internal consistency of THIS file, asserted rather than described.

    House rule 9 of `LAYER3-SPEC.md` requires every module to end with a
    self-check that asserts the internal consistency of its own results and is
    called from `main()`, and to fail loudly if one fires. Layers 1 and 2 —
    the two files the spec names as the models for everyone else to copy — were
    the only two modules in the package that did not have one. Three layer-3
    modules were caught by the cross-audit exiting 0 while truncated (F-00); the
    reason a return code could not tell a finished module from an empty one is
    that nothing in the file asserted anything about itself.

    Every assertion below would be FALSE if something this file publishes had
    quietly drifted from something else it publishes. None of them re-states a
    number: each one recomputes a published result by a second route and
    compares. The groups are the ones that have actually gone wrong here —
    the weight statement summing, the CG machinery reproducing its own envelope,
    the geometry closures, and the limiting cases.
    """
    n = 0

    def ok(cond, msg):
        nonlocal n
        assert cond, "SELFCHECK FAILED (fischer26m_pd): " + msg
        n += 1

    # ── 1. THE MASS STATEMENT SUMS ──────────────────────────────────────────
    # MTOW, empty and useful must be the same partition of MASS_ITEMS three ways.
    items_m = sum(m for _n, m, _a, _t in MASS_ITEMS)
    mtow = items_m + STORE_MASS_TOTAL
    empty = mtow - STORE_MASS_TOTAL - FUEL_MASS
    ok(abs(weights() - empty) < 1e-9,
       f"weights() {weights():.4f} != empty mass {empty:.4f} — F-14 has regressed "
       "and the fuel row is being counted as empty mass again")
    ok(abs((empty + FUEL_MASS + STORE_MASS_TOTAL) - mtow) < 1e-9,
       "empty + fuel + stores != MTOW")
    ok(len([1 for nm, *_ in MASS_ITEMS if _startswith_fuel(nm)]) == 1,
       "the weight statement does not contain exactly one fuel row, so the "
       "empty/useful split is ambiguous")
    ok(all(m > 0 for _n, m, _a, _t in MASS_ITEMS), "a mass row is not positive")
    ok(all(0.0 < a < L_FUSE + L_TAIL_0 for _n, _m, a, _t in MASS_ITEMS),
       "a mass row sits outside the aircraft")
    # the three composed rows must equal the parts they were rolled up from
    ok(abs(_WING[0] - (WING_BOX_MASS + M_SERVO_AIL + M_BAL_AIL)) < 1e-12,
       "the wing row does not equal its parts")
    ok(abs(_FUSE[0] - (FUSE_STRUCT_MASS + M_SERVO_ELEV + M_SERVO_RUDD)) < 1e-12,
       "the fuselage row does not equal its parts")
    ok(abs(_TAIL[0] - (TAIL_STRUCT_MASS + M_BAL_ELEV + M_BAL_RUDD)) < 1e-12,
       "the tail row does not equal its parts")
    # a roll-up arm is a moment-weighted centroid, so it must lie between the
    # extreme arms of its own contents — this is what catches a sign error
    for tag, roll, arms in (("wing", _WING,
                             [X_MAC_LE + 0.42 * MAC, X_SERVO_WING,
                              X_HINGE_AIL - BALANCE_HORN_ARM]),
                            ("tail", _TAIL,
                             [X_TAIL_QC - 0.05, X_HINGE_ELEV - BALANCE_HORN_ARM,
                              X_HINGE_RUDD - BALANCE_HORN_ARM]),
                            ("power", _PWR, [X_BATT_PMU, X_HARNESS]),
                            ("recovery", _REC, [X_REC_AFT, X_REC_BAG, X_REC_FWD])):
        ok(min(arms) - 1e-12 <= roll[1] <= max(arms) + 1e-12,
           f"the {tag} roll-up arm is outside the span of its own items")
    # the growth ledger must add up to the growth it claims
    ok(abs(mtow - MASS_BASELINE_L1) > 1e-6,
       "the statement is identical to the layer-1 baseline it claims to replace")
    ok(abs(STORE_MASS_TOTAL + FUEL_MASS - 18.60) < 1e-9,
       "useful load has moved; the re-baseline claims all growth is empty mass")

    # ── 2. THE CG MACHINERY REPRODUCES ITS OWN PUBLISHED ENVELOPE ───────────
    # wb_report() prints an envelope from a local closure. Rebuild it here by an
    # independent route and require the same answer, so the printed envelope can
    # never drift from the statement it is supposed to come from.
    base_m = sum(m for nm, m, _a, _t in MASS_ITEMS if not _startswith_fuel(nm))
    base_mom = sum(m * a for nm, m, a, _t in MASS_ITEMS if not _startswith_fuel(nm))

    def _cg(fuel, arms):
        m = base_m + fuel
        mom = base_mom + fuel * 0.80
        for a in arms:
            m += STORE_MASS
            mom += STORE_MASS * a
        return m, (mom / m - X_MAC_LE) / MAC

    fwd_pair, aft_pair = STORE_ARMS[:2], STORE_ARMS[2:]
    states = [(FUEL_MASS, STORE_ARMS), (FUEL_MASS / 2, STORE_ARMS),
              (2.10, fwd_pair), (2.00, []), (0.60, [])]   # aft pair released first
    cgs = [_cg(f, a)[1] for f, a in states]
    m_launch, cg_launch = _cg(FUEL_MASS, STORE_ARMS)
    ok(abs(m_launch - mtow) < 1e-9,
       "the launch state of the CG sweep is not the MTOW of the mass statement")
    x_cg_direct = (sum(m * a for _n, m, a, _t in MASS_ITEMS)
                   + sum(STORE_MASS * a for a in STORE_ARMS)) / mtow
    ok(abs(cg_launch - (x_cg_direct - X_MAC_LE) / MAC) < 1e-12,
       "the launch CG does not equal the moment of the whole statement over MTOW")
    ok(min(cgs) < max(cgs), "the CG envelope has zero width")
    ok(0.0 < min(cgs) < 1.0 and 0.0 < max(cgs) < 1.0,
       f"the CG envelope {min(cgs):.3f}-{max(cgs):.3f} MAC is off the chord")
    # The release ORDER is a published decision and the criterion is the AFT
    # limit, not the spread: aft-pair-first must put the aft CG limit FORWARD of
    # where forward-pair-first puts it. (It is in fact the WIDER envelope of the
    # two — 10.9% of MAC against 9.9% — which is exactly why asserting the spread
    # here would be asserting the wrong thing. Stability is set by how far aft
    # the CG ever gets, not by how far it travels.)
    cgs_fwd_first = [_cg(f, a)[1] for f, a in
                     [(FUEL_MASS, STORE_ARMS), (FUEL_MASS / 2, STORE_ARMS),
                      (2.10, aft_pair), (2.00, []), (0.60, [])]]
    ok(max(cgs) < max(cgs_fwd_first),
       f"forward-pair-first reaches {max(cgs_fwd_first):.4f} MAC and the adopted "
       f"aft-pair-first order reaches {max(cgs):.4f} — the published release "
       "sequence does not buy the aft limit it is adopted for")
    # dropping a store aft of the CG must move the CG forward, and vice versa
    _, cg_all = _cg(2.00, [])
    ok(cg_all == cgs[3], "the stores-expended state is not reproducible")
    # and the sweep must agree with what wb_report() returns, which is what
    # layer 2 imports its envelope from
    import io as _io
    import contextlib as _cl
    _b = _io.StringIO()
    with _cl.redirect_stdout(_b):
        w_mtow, w_cg, w_min, w_max = wb_report()
    ok(abs(w_mtow - mtow) < 1e-9, "wb_report() MTOW != the statement's MTOW")
    ok(abs(w_cg - cg_launch) < 1e-12, "wb_report() launch CG != recomputed")
    ok(abs(w_min - min(cgs)) < 1e-12 and abs(w_max - max(cgs)) < 1e-12,
       f"wb_report() publishes {w_min:.4f}-{w_max:.4f} MAC and the same statement "
       f"recomputes {min(cgs):.4f}-{max(cgs):.4f}")

    # ── 3. GEOMETRY RELATIONS ───────────────────────────────────────────────
    ok(abs(B_SPAN ** 2 / S_REF - AR) < 1e-12, "b^2/S != AR")
    ok(abs(0.5 * (C_ROOT + C_TIP) * B_SPAN - S_REF) < 1e-12,
       "the trapezoid does not have the reference area")
    ok(abs(C_TIP / C_ROOT - TAPER) < 1e-12, "C_TIP/C_ROOT != TAPER")
    ok(C_TIP < MAC < C_ROOT, "the MAC is not between tip and root chord")
    ok(0.0 < Y_MAC < B_SPAN / 2, "the MAC station is off the semi-span")
    ok(abs(X_QC_MAC - (X_MAC_LE + 0.25 * MAC)) < 1e-12, "quarter-chord station")
    # the width closure that fixes SKIN_T, stated as an equation so it cannot
    # drift: this is the closure `lam` shows is geometric and not structural
    ok(abs(W_FUSE - (2 * STORE_W + KEEL_W + 2 * SKIN_T)) < 1e-12,
       "the fuselage width no longer closes on two stores, a keel and two skins")
    ok(abs(RECESS_DEPTH - STORE_BURY * STORE_H) < 1e-12,
       "RECESS_DEPTH is not STORE_BURY * STORE_H — the store is asserted again")
    ok(0.0 < STORE_BURY < 1.0 and abs(STORE_EXPOSED + STORE_BURY - 1.0) < 1e-12,
       "the buried and exposed fractions of the store do not sum to one")
    ok(abs(STORE_FRONTAL - STORE_W * STORE_H) < 1e-12,
       "the store frontal area is asserted rather than derived from the store")
    # F-17: the bay-length budget and the arms the weight statement uses must
    # describe ONE aeroplane
    ok(abs(((STORE_ARMS[2] - STORE_ARMS[0]) - STORE_L) - BAY_GAP_L) < 1e-9,
       f"BAY_GAP_L {BAY_GAP_L:.4f} m disagrees with the "
       f"{(STORE_ARMS[2]-STORE_ARMS[0])-STORE_L:.4f} m gap STORE_ARMS imply")
    # the wing moved and the empennage did not, so the arm must SHORTEN by
    # exactly the shift and the tail volume must fall
    ok(abs((L_TAIL_0 - L_TAIL) - WING_X_SHIFT) < 1e-12,
       "the tail arm did not shorten by the wing shift")
    ok(VH_EFF < VH and VV_EFF < VV,
       "moving the wing aft did not devalue the tail volume")
    ok(abs(X_LE_ROOT - (X_LE_ROOT_BASE + WING_X_SHIFT)) < 1e-12,
       "the wing station is not the base station plus the closure shift")
    ok(abs(X_QC_BAY - (X_LE_ROOT_BASE + 0.25 * MAC)) < 1e-12,
       "the payload bay datum moved with the wing; it is bolted to the fuselage")

    # ── 4. LIMITING CASES AND MONOTONICITY ──────────────────────────────────
    rho0, t0, mu0 = isa(0.0)
    # 1e-5 relative, not exact: p/(R*T) at the published P_SL, T_SL and R_AIR
    # gives 1.2249995, and RHO_SL is the rounded 1.225 the tables quote. The
    # tolerance is the rounding in the ISA constants themselves, not slack.
    ok(abs(rho0 / RHO_SL - 1) < 1e-5 and abs(t0 - T_SL) < 1e-12,
       f"the atmosphere gives rho {rho0:.7f} and T {t0:.4f} at h = 0 against "
       f"RHO_SL {RHO_SL} and T_SL {T_SL}")
    ok(isa(CRUISE_ALT)[0] < rho0, "density does not fall with altitude")
    ok(power_available(0.0) > power_available(CRUISE_ALT) > 0.0,
       "engine power does not lapse with altitude")
    # stall speed must go as sqrt(m) exactly
    v1 = stall_speed(mtow, RHO_SL, clmax_3d())
    v4 = stall_speed(4 * mtow, RHO_SL, clmax_3d())
    ok(abs(v4 / v1 - 2.0) < 1e-12, "stall speed does not scale as sqrt(mass)")
    # the drag polar: stores must cost drag, and the clean polar must still
    # charge for the four open bays (F-04's second half)
    cd0_st, k_st, _e1, _ = drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR, stores=True)
    cd0_cl, k_cl, _e2, _ = drag_polar(V_CRUISE_DESIGN, RHO_CR, MU_CR, stores=False)
    ok(cd0_st > cd0_cl, "carrying stores does not cost drag")
    ok(cd0_cl > 0.0 and k_cl > 0.0, "the clean polar is not positive")
    ok(drag_polar(20.0, RHO_CR, MU_CR)[0] > drag_polar(40.0, RHO_CR, MU_CR)[0],
       "skin friction does not fall with Reynolds number")
    # the electrical build-up must sum, and the accessory shaft power must be
    # the load divided by an efficiency less than one (F-03/F-11)
    ok(abs(ELEC_L1_STEADY_W - sum(w for _l, w in ELEC_LOADS)) < 1e-12,
       "layer 1's own electrical total is not the sum of its own load list")
    ok(abs(ELEC_STEADY_W - (ELEC_EQUIP_CRUISE_W + ELEC_ACTUATION_W)) < 1e-12,
       "the steady electrical load is not equipment plus actuation")
    ok(ELEC_SURGE_W > ELEC_STEADY_W, "the surge load is not above the steady load")
    ok(0.0 < ALT_ETA < 1.0 and P_ACCESSORY > ELEC_STEADY_W,
       "the alternator costs no more shaft power than it delivers electrically")
    ok(ALT_RATING_W > ELEC_SURGE_W,
       "the alternator is rated below the surge load it must carry")
    # and the propulsion band must be a band, ordered the way the file claims
    ok(ETA_PROP > ETA_PROP_L1 and ENG_BSFC_PARTIAL < ENG_BSFC_CONS,
       "the published propulsion band is inverted")
    ok(ENG_BSFC <= ENG_BSFC_PARTIAL,
       "the part-load BSFC is better than the manufacturer's rated-point figure")

    # ── 5. R-PD-VC — THE DESIGN CRUISE SPEED IS A SPEED THAT EXISTS ─────────
    # The defect this group exists to catch is the one that produced the old
    # 30.0: a requirement written at one mass and never re-checked at another.
    ok(V_MAX_LEVEL is not None,
       "the aeroplane cannot hold level flight at 15 m/s at MTOW at the cruise "
       "altitude, so there is no cruise speed to derive")
    ok(abs(V_CRUISE_DESIGN - VC_OVER_VH * V_MAX_LEVEL) < 1e-12,
       "V_CRUISE_DESIGN is not 0.9 Vh — it has been retyped rather than derived")
    ok(V_CRUISE_DESIGN < V_MAX_LEVEL,
       f"the design cruise speed {V_CRUISE_DESIGN:.2f} m/s is at or above the "
       f"maximum level speed {V_MAX_LEVEL:.2f} m/s: it is a dash, not a cruise")
    _P_have = power_available(CRUISE_ALT)
    _P_need = power_required_level(V_CRUISE_DESIGN)
    ok(_P_need < _P_have,
       f"the design cruise point needs {_P_need:,.0f} W of shaft power against "
       f"{_P_have:,.0f} W available — the engine load fraction is above 1.00")
    # the margin must cover the terminal-phase electrical surge, which is the
    # reason a 10% speed margin is taken rather than flying at Vh
    ok(_P_have - _P_need > (ELEC_SURGE_W - ELEC_STEADY_W) / ALT_ETA,
       "the cruise power margin does not cover the terminal-phase electrical "
       "surge, so the aeroplane cannot fly its own terminal phase at Vc")
    ok(V_CRUISE_DESIGN_L1 > V_MAX_LEVEL,
       "the old 30 m/s requirement is attainable after all, so the re-issue in "
       "R-PD-VC has no basis and must be withdrawn")
    ok(power_required_level(V_CRUISE_DESIGN, m=2 * MTOW)
       > power_required_level(V_CRUISE_DESIGN),
       "power required does not rise with mass")
    ok(max_level_speed(m=2 * MTOW) is None
       or max_level_speed(m=2 * MTOW) < V_MAX_LEVEL,
       "a heavier aeroplane is not slower")
    ok(max_level_speed(h=0.0) > V_MAX_LEVEL,
       "the aeroplane is not faster at sea level than at the cruise altitude, "
       "which would mean the engine does not lapse")

    # ── 6. R-PD-CG — THE CG CLOSURE IS A SOLVE, AND IT CLOSES ───────────────
    # statement_at() is a second implementation of MASS_ITEMS, parametric in the
    # wing station. It must reproduce the first one exactly at the adopted shift,
    # or every closure number below it is about a different aeroplane.
    _items, _xmac = statement_at()
    ok(abs(_xmac - X_MAC_LE) < 1e-12,
       "statement_at() does not put the MAC leading edge where the file does")
    ok(len(_items) == len(MASS_ITEMS), "statement_at() lost or gained a row")
    for (_n1, _m1, _a1, _t1), (_n2, _m2, _a2, _t2) in zip(_items, MASS_ITEMS):
        ok(_n1 == _n2 and abs(_m1 - _m2) < 1e-12 and abs(_a1 - _a2) < 1e-12,
           f"statement_at() rebuilds row '{_n1}' as {_m1:.6f} kg at {_a1:.6f} m "
           f"against the statement's {_m2:.6f} kg at {_a2:.6f} m")
    _f, _a = cg_envelope()
    ok(abs(_f - min(cgs)) < 1e-12 and abs(_a - max(cgs)) < 1e-12,
       "cg_envelope() and the sweep in group 2 disagree about the same statement")
    # every mass row must declare what it rests on, or the "x% is still an
    # estimate" line below becomes a number nobody can re-derive
    for _n, _m, _a, _t in MASS_ITEMS:
        ok(_n in MASS_BASIS,
           f"MASS_ITEMS row '{_n}' has no entry in MASS_BASIS, so the "
           f"estimate fraction this file publishes is about a different statement")
    _est, _emp, _rows = mass_basis_split()
    ok(0.0 < _est < _emp,
       "the layer-1-estimate mass is not a proper fraction of the empty mass")
    ok(all(MASS_BASIS[_n] != ESTIMATE_BASIS
           for _n in ("wing structure", "fuselage structure", "tail surfaces + booms")),
       "a structural row is still declared a layer-1 estimate, which contradicts "
       "the statement that none of the remainder is structure")
    # the recovery row must be rec's CONVERGED system, not a first iteration
    ok(abs((M_REC_AFT + M_REC_BAG + M_REC_FWD) - M_REC_CONVERGED) < 2e-3,
       f"the recovery sub-items sum to {M_REC_AFT+M_REC_BAG+M_REC_FWD:.4f} kg "
       f"against rec's converged {M_REC_CONVERGED:.4f} kg")
    # monotonicity of the closure, which is what makes the bisection valid
    ok(static_margin_aft(0.0) < static_margin_aft(WING_X_SHIFT),
       "moving the wing aft does not increase the aft static margin")
    ok(neutral_point(None, WING_X_SHIFT)[0] < neutral_point(None, 0.0)[0],
       "moving the wing aft does not bring the neutral point forward")
    ok(neutral_point(DEPS_DA_VLM)[0] < neutral_point()[0],
       "a LARGER downwash gradient must move the neutral point FORWARD")
    # THE CLOSURE ITSELF. Both ends of the published neutral-point band.
    _need_hb = wing_shift_to_close()
    _need_vlm = wing_shift_to_close(deps_da=DEPS_DA_VLM)
    ok(_need_vlm is not None,
       "no wing station inside 400 mm closes the aft margin on cav's downwash")
    ok(WING_X_SHIFT >= _need_hb - 1e-12,
       f"the adopted {WING_X_SHIFT*1000:.0f} mm wing shift is short of the "
       f"{_need_hb*1000:.2f} mm the handbook downwash needs for a {SM_GATE:.0%} margin")
    ok(WING_X_SHIFT >= _need_vlm - 1e-12,
       f"the adopted {WING_X_SHIFT*1000:.0f} mm wing shift is short of the "
       f"{_need_vlm*1000:.2f} mm cav's downwash needs for a {SM_GATE:.0%} margin — the "
       f"closure is back on the knife edge and R-PD-CG must be re-sized")
    ok(static_margin_aft() >= SM_GATE and static_margin_aft(deps_da=DEPS_DA_VLM)
       >= SM_GATE,
       f"the aft static margin is {static_margin_aft():.2%} on the handbook "
       f"downwash and {static_margin_aft(deps_da=DEPS_DA_VLM):.2%} on cav's, "
       f"against a {SM_GATE:.0%} gate")
    ok(static_margin_aft() <= 0.35,
       "the aft static margin is above 35% of MAC — the aeroplane is too stiff")
    # and fix F1 must still be load-bearing, so nobody quietly undoes it
    _sv = M_SERVO_ELEV + M_SERVO_RUDD
    _undo = [(_sv, X_SERVO_EMPENNAGE), (-_sv, X_SERVO_WING)]
    ok(static_margin_aft(extra=_undo) < SM_GATE,
       "putting the elevator and rudder servos back at the empennage no longer "
       "breaks the closure, so fix F1 is not doing the work this file says it is")
    # ballast is priced, and must be worse than the shift on mass
    ok(ballast_to_close(deps_da=DEPS_DA_VLM,
                        wing_x_shift=WING_X_SHIFT_L1) > 0.0,
       "the rejected ballast alternative prices at zero at the old wing station, "
       "which cannot be right if the closure needed a wing shift at all")

    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    geometry_report()
    volume_report()
    drag_report()
    mtow, cg, cgmin, cgmax = wb_report()
    cg_closure_report()
    orphan_report()
    propulsion_report(mtow)
    performance_report(mtow)
    selfcheck()
    print()
    print("=" * 74)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 74)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 74)
    print("WHAT THIS RE-BASELINE DOES NOT CLOSE")
    print("=" * 74)
    for x in (
        "CLOSED IN THIS REVISION, and recorded so the closure is not re-opened by",
        "  accident: the design cruise point (R-PD-VC) and the CG envelope",
        "  (R-PD-CG). Vc is now {:.2f} m/s, derived as 0.9 Vh at {:.2f} kg, and the"
        .format(V_CRUISE_DESIGN, mtow),
        "  aft static margin is {:.2%} on the handbook downwash and {:.2%} on"
        .format(static_margin_aft(), static_margin_aft(deps_da=DEPS_DA_VLM)),
        "  `cav`'s, both above layer 2's {:.0%} gate, on a {:.0f} mm wing station."
        .format(SM_GATE, WING_X_SHIFT * 1000),
        "WHAT THE CRUISE RE-ISSUE DOES NOT CLOSE. Vc was derived on a STANDARD",
        "  day. The hot-and-high case is not run anywhere in this package, and Vh",
        "  falls with density: at 35 C the margin of {:,.0f} W at Vc is smaller by an"
        .format(power_available(CRUISE_ALT) - power_required_level(V_CRUISE_DESIGN)),
        "  amount nobody has computed. This file's own {:.1f} m/s service ceiling is"
        .format(SERVICE_CEILING_ROC),
        "  {:,.0f} m above the cruise altitude and `prop`'s BEMT one is {:,.0f} m above it,"
        .format(service_ceiling() - CRUISE_ALT,
                PROP_SERVICE_CEILING_M - CRUISE_ALT),
        "  so on the pessimistic of the two models this is not a comfortable corner.",
        "WHAT THE CG CLOSURE DOES NOT CLOSE. It is sized against a neutral-point",
        "  BAND, not a neutral point: the handbook downwash gradient at one end and",
        "  `cav`'s vortex lattice at the other, {:.1f} points of MAC apart, decided by"
        .format((neutral_point()[0] - neutral_point(DEPS_DA_VLM)[0]) * 100),
        "  a tail height `cav` assumed. Fix the height on the loft, re-run the VLM,",
        "  re-issue the margin. And the slack that is left is {:.3f} kg of further"
        .format(aft_mass_slack(_REC[1], DEPS_DA_VLM)),
        "  growth at the recovery pack, or {:.3f} kg at the empennage, before the"
        .format(aft_mass_slack(X_TAIL_QC - 0.05, DEPS_DA_VLM)),
        "  gate goes again. There is no CG budget left for anything.",
        "The launcher. Wing loading is up {:.0%} and the exit speed rises with it:"
        .format((mtow / S_REF) / (MASS_BASELINE_L1 / S_REF) - 1),
        "  this file needs {:.2f} m/s at {:.1f}x the sea-level stall, against the"
        .format(CAT_EXIT_V_FACTOR * stall_speed(mtow, RHO_SL, clmax_3d()),
                CAT_EXIT_V_FACTOR),
        "  {:.1f} m/s the original launcher was sized for. THIS NOW HAS AN OWNER:"
        .format(CAT_EXIT_V_L1),
        "  `ops` designs the launcher against this exit speed and closes it on a",
        "  {:.2f} m stroke. What is NOT closed is that the same file finds no growth"
        .format(OPS_STROKE_M),
        "  margin at the load-out it sized the launcher for, and no hot-and-high",
        "  launch case anywhere. The sentence here used to end 'nobody owns it'.",
        "The mass spiral. `lam`'s wing was built for layer 2's OLD root moment; at",
        "  this mass layer 2 now sizes a bigger cap, which makes the wing heavier",
        "  again. One turn is ~3%; it has not been iterated to convergence.",
        "{:.0%} of the empty mass ({:.2f} of {:.2f} kg, in {:d} rows) is still a"
        .format(mass_basis_split()[0] / mass_basis_split()[1],
                mass_basis_split()[0], mass_basis_split()[1],
                len(mass_basis_split()[2])),
        "  layer-1 layout estimate with no build-up behind it:",
        "    " + ", ".join(n for n, _m in mass_basis_split()[2][:2]) + ",",
        "    " + ", ".join(n for n, _m in mass_basis_split()[2][2:4]) + ",",
        "    " + ", ".join(n for n, _m in mass_basis_split()[2][4:]) + ".",
        "  That used to read 28%, and it is now COMPUTED from the declared basis",
        "  of every row (MASS_BASIS),",
        "  because the layer-3 build-ups landed and nobody re-ran the sentence. None",
        "  of the remainder is structure, and no part of the aeroplane has been weighed.",
        "The z and y coordinates of every mass item. Three modules invented their",
        "  own and their Iyy differ by 42%.",
    ):
        print(f"  - {x}" if not x.startswith(" ") else f"   {x}")
    print()
    print("=" * 74)
    print("NOT IN THIS LAYER — the next one")
    print("=" * 74)
    for x in ("V-n diagram and limit/ultimate load cases",
              "Schrenk lift distribution, spar shear/moment/deflection, cap sizing",
              "wing-root joint, fittings, catapult shoe and bay-cutout load paths",
              "neutral point, static margin, stability derivatives, control authority",
              "trim across the CG range and across each release step",
              "flutter and divergence margin",
              "3-DOF store separation from a recessed bay (cavity flow, not free stream)",
              "parachute and airbag sizing against the recovery energy",
              "engine cooling airflow, fuel head under g, vibration isolation"):
        print(f"  - {x}")


if __name__ == "__main__":
    main()
