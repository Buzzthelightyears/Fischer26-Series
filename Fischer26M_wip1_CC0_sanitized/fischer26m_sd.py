#!/usr/bin/env python3
"""
Fischer 26-M — STRUCTURES AND DYNAMICS LAYER
============================================

The layer above the preliminary design (`fischer26m_pd.py`): flight envelope,
spanwise loads, spar sizing, joints, the catapult interface, static and dynamic
stability, control authority, aeroelastic margins, store separation from a
cavity, and recovery.

WHY IT COMES SECOND
-------------------
Every analysis here needs geometry, a drag polar and a CG envelope as input.
Doing it before those existed is how the encyclopedia ended up with two spar
formulas disagreeing by 2.36x, a section modulus scaled linearly with ply count
when it goes as h^2, and a "gentle 3.6 g" catapult argument computed from the
stall speed of an aircraft 4 kg heavier than the design point.

TWO NUMBERS THIS FILE NO LONGER OWNS
------------------------------------
V_CRUISE and the neutral point. Both used to be written here — the first as a
literal 30.0 inherited from a 40.67 kg aeroplane, the second as a local copy of
a formula layer 1 also needs. Layer 1 now derives Vc as 0.9 Vh (pd R-PD-VC,
after `prop` showed 30 m/s does not exist at 52.22 kg) and solves the wing
station against the aft static margin (pd R-PD-CG, after `rec`'s recovery-mass
fixed point added 0.563 kg aft). This file imports both and GATES both: the
self-check requires Vc to be a speed the aeroplane can hold, and requires the
aft static margin to clear the 5% gate on both ends of the published
neutral-point band. The signatures of `neutral_point()` and `wing_lift_slope()`
are unchanged, so nothing downstream had to move.

WHAT IS STILL NOT HERE
----------------------
Detail design. No drawings, no GD&T, no ply-by-ply layup, no tooling, no
acceptance test. Two analyses are deliberately left as REQUIREMENTS rather than
results — flutter and fatigue — because an honest number for either needs a
model this method cannot supply. They are stated as criteria to be met, not as
margins already demonstrated.

MATERIAL ALLOWABLES
-------------------
The carbon numbers below are typical published values for aerospace-grade
unidirectional prepreg, used to SIZE the structure. They are not allowables. A
build must substitute the actual supplier's B-basis data and re-run this file;
the margins will move.
"""
import math
import fischer26m_pd as pd

G0 = pd.G0

# ───────────────────────────────────────────────── design state, from layer 1
# MTOW used to be re-summed here and annotated `# 40.67 kg` in the same line —
# the expression tracked the re-baseline and the comment beside it did not, so a
# reader who trusted the comment was 11 kg wrong (`prop` records it as UF-11).
# Layer 1 now DEFINES pd.MTOW and this file imports it; selfcheck() still
# re-sums layer 1's statement independently and requires the same answer, so the
# import cannot hide a divergence.
MTOW = pd.MTOW
M_EMPTY = MTOW - pd.STORE_MASS_TOTAL - pd.FUEL_MASS
S, B, AR = pd.S_REF, pd.B_SPAN, pd.AR
MAC, C_ROOT, C_TIP, TAPER = pd.MAC, pd.C_ROOT, pd.C_TIP, pd.TAPER
CLMAX = pd.clmax_3d()
# The polar is evaluated AT the design cruise speed, which is a derived quantity
# in layer 1 now. It used to be evaluated at a retyped literal 30.0 — the same
# stale number as V_CRUISE below, in a second place, where nobody would look.
CD0, K_IND, OSWALD, _ = pd.drag_polar(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR,
                                      stores=True)

def _cg_envelope():
    """
    Recompute the CG envelope from layer 1 rather than copying its answer.

    These were hardcoded as 0.189/0.305 "from the layer-1 sweep" — in a file that
    already imports MASS_ITEMS, STORE_ARMS, MAC and X_MAC_LE and could compute them.
    Moving anything in layer 1 left layer 2 checking static margin against a stale
    pair of numbers, silently.
    """
    base_m = sum(m for n_, m, a, _ in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    base_mom = sum(m * a for n_, m, a, _ in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    fwd, aft = pd.STORE_ARMS[:2], pd.STORE_ARMS[2:]
    cgs = []
    for fuel, arms in ((pd.FUEL_MASS, pd.STORE_ARMS), (pd.FUEL_MASS / 2, pd.STORE_ARMS),
                       (2.10, fwd), (2.00, []), (0.60, [])):     # aft pair released first
        m = base_m + fuel
        mom = base_mom + fuel * 0.80
        for a in arms:
            m += pd.STORE_MASS
            mom += pd.STORE_MASS * a
        cgs.append((mom / m - pd.X_MAC_LE) / pd.MAC)
    return min(cgs), max(cgs)


CG_FWD, CG_AFT = _cg_envelope()      # fractions of MAC, COMPUTED from layer 1
W_MASS_FRAC = pd.WING_STRUCT_MASS / MTOW   # wing structure mass, for inertia relief

# ───────────────────────────────────── AIRWORTHINESS BASIS: STANAG 4703 / AEP-83
# Chosen by the operator, 2026-08-24. Applies to fixed-wing light UAS at or below
# 150 kg MTOW; the 26-M at ~41 kg is comfortably inside scope.
#
#   UL5.2  symmetric limit manoeuvre load factor >= +3.8, negative <= -1.5
#   UL5.3  design gust 15.2 m/s at Vc, 7.6 m/s at VCmax, both sea level to 6,096 m
#   UL2.1  VCmax <= 0.9 * VD
#   UL2.3  ultimate factor >= 1.5 where failure is Hazardous or worse, >= 1.25 otherwise
#          composite attachments carry an ADDITIONAL 1.2-1.5
#          control-surface hinges carry >= 4.45
#
# Two of those did not exist in the first version of this file, and both bite:
# the composite-attachment factor lands on the wing-root joint and the catapult
# shoe, and 4.45 on the hinges is far beyond anything a normal margin would give.
# Note also that 4703 asks for the 15.2 m/s gust at Vc — so the gust-critical
# finding is NOT manned-aircraft over-conservatism carried over from FAR-23. It is
# what the light-UAS standard itself requires.
SF_ULT = 1.5              # UL2.3, hazardous-failure structure
SF_COMPOSITE_ATT = 1.5    # UL2.3 additional, composite attachments
SF_HINGE = 4.45           # UL2.3 special factor, control-surface hinges
N_LIMIT_MANOEUVRE = 3.8   # UL5.2 minimum
N_LIMIT_NEG_MIN = -1.5    # UL5.2 minimum

# ─────────────────────────── material: WET LAYUP, ROOM-TEMPERATURE CURE
# The operator's constraint is "whatever is cheaper and easily attained by a small
# engineering team in Africa". That rules out prepreg, an autoclave and an oven,
# and it rules out the 130 GPa / 600 MPa prepreg values the first version used.
#
# Hand wet layup under vacuum reaches roughly 45-50% fibre volume against 55-60%
# for prepreg, and carries more voids. Stiffness scales roughly with fibre volume;
# compression strength falls faster because it is fibre-alignment and void
# sensitive. The values below are TYPICAL PUBLISHED FIGURES for room-temperature
# wet-laid UD carbon/epoxy after ordinary knockdowns, used to SIZE the structure.
# They are not allowables. A build substitutes its own supplier's data and re-runs
# this file — and because this is a fork-and-adapt reference, that substitution is
# the point: change these six numbers and every margin below re-derives.
E_UD = 95e9           # Pa, wet-laid UD carbon, fibre direction (~0.73x prepreg)
SIG_C_UD = 340e6      # Pa, DESIGN compression after knockdowns (~0.57x prepreg)
SIG_T_UD = 550e6      # Pa, DESIGN tension after knockdowns
TAU_WEB = 45e6        # Pa, +/-45 wet-laid web shear
SIG_BRG_WET = 250e6   # Pa, DESIGN bearing after the same wet-layup knockdown.
#                       F-13: the joint check below used an unscaled 350 MPa
#                       PREPREG figure, 390 lines after this block argued wet
#                       layup is ~0.57x prepreg. `rec` scales it; `install` has
#                       propagated the unscaled figure one layer further and
#                       must take this constant too.
E_WEB = 15e9          # Pa, in-plane modulus of a wet-laid +/-45 laminate
K_SHEAR = 5.35        # shear-buckling coefficient, long simply-supported panel
RHO_CFRP = 1500.0     # kg/m^3, lower fibre volume than prepreg
MIN_PLY_WET = 0.30e-3 # m, a wet-laid ply is thicker than a prepreg ply

# ═══════════════════════════════════════════════════════ 1. FLIGHT ENVELOPE
# Speeds per UL2.1: VCmax is the maximum OPERATING speed and must be <= 0.9*VD.
# The first version set VD = 1.4*Vc out of FAR-23 habit, which is not what 4703
# asks for and produced a design dive speed 10 m/s faster than anything justified.
# THE DESIGN CRUISE SPEED IS NO LONGER A LITERAL. It was 30.0 here, taken from a
# layer 1 that had written it against a 40.67 kg aeroplane and never re-checked
# it at 52.22 kg. `prop` designs the real propeller, charges the real alternator
# load to the crankshaft and reports maximum level speed at this altitude and
# this mass as 29.51 m/s (R-PROP-5, UF-10): holding 30 m/s needed 101.7% of
# throttle, an engine load fraction of 1.02, and that is a power failure written
# as a number, not a cruise condition.
#
# Layer 1 has taken the decision (R-PD-VC) and derived Vc as 0.9 Vh — the
# FAR-23.335(a)(3) construction for an aeroplane whose maximum level speed sits
# below the 33*sqrt(W/S) floor — from its own polar and its own lapsed power.
# This file imports it. It does NOT retype it, and it must not: Vc sets the gust
# case, and a gust case computed at a speed the aeroplane cannot fly is a load
# case for a different aircraft.
#
# WHAT THIS COSTS, STATED RATHER THAN BURIED: the UL5.3 gust is taken AT Vc, so
# a lower Vc is a lower design gust load. The limit load factor falls with it.
# The finding does not change — the gust still governs, still above the UL5.2
# manoeuvre minimum of 3.8 g — but the margin narrows, and section 1 prints
# both numbers so the change is visible rather than absorbed.
#
# V_CMAX AND V_D ARE DELIBERATELY UNCHANGED. They are placarded operating and
# design dive speeds that a descent reaches whatever the engine can do in level
# flight, and the gust at VCmax, the dive case and the flutter requirement all
# hang off them. Lowering them because the engine got weak would relax three
# structural requirements for a propulsion reason.
V_CRUISE = pd.V_CRUISE_DESIGN         # m/s, DERIVED in layer 1, R-PD-VC
V_CRUISE_L1 = pd.V_CRUISE_DESIGN_L1   # m/s, the 30.0 this file used to carry
V_CMAX = 33.0                         # maximum operating speed
V_D = V_CMAX / 0.9                    # UL2.1 minimum design speed
UDE_VC, UDE_VCMAX = 15.2, 7.6         # UL5.3, sea level to 6,096 m


def wing_lift_slope():
    """3-D lift-curve slope, per radian (Helmbold/Polhamus for moderate AR).

    Delegated to layer 1. This file used to carry its own copy of the same three
    lines; layer 1 needs the identical slope to solve its own CG closure (the
    neutral point is what the closure is gated on), and two copies of one
    formula is how a wing station moves in one file and not in the other.
    """
    return pd.wing_lift_slope()


def gust_n(V, ude, m=MTOW, rho=pd.RHO_SL):
    """STANAG 4703 UL5.3 discrete gust load factor increment."""
    a_w = wing_lift_slope()
    mu_g = 2 * (m / S) / (rho * MAC * a_w)
    kg = 0.88 * mu_g / (5.3 + mu_g)
    return 1 + kg * rho * V * a_w * ude / (2 * m * G0 / S), kg


# Positive limit: the LARGER of the UL5.2 manoeuvre minimum and the UL5.3 gust.
# 4703 asks for the 15.2 m/s gust at Vc, so the gust-critical result is what the
# light-UAS standard itself requires, not FAR-23 conservatism carried over.
N_GUST_VC = gust_n(V_CRUISE, UDE_VC)[0]
N_GUST_VCMAX = gust_n(V_CMAX, UDE_VCMAX)[0]
N_LIMIT_POS = max(N_LIMIT_MANOEUVRE, N_GUST_VC, N_GUST_VCMAX)

# Negative limit: the more severe of the UL5.2 minimum, the down-gust, and what the
# wing can actually reach inverted before it stalls. Taking -1.5 on faith would have
# left the aircraft able to break itself in a pushover.
_vs_neg = math.sqrt(2 * MTOW * G0 / (pd.RHO_SL * S * 0.8 * CLMAX))
N_ATTAINABLE_NEG = -(V_CMAX / _vs_neg) ** 2
N_LIMIT_NEG = min(N_LIMIT_NEG_MIN, 2 - N_GUST_VC, N_ATTAINABLE_NEG)

# Tail incidence, set to trim the elevator to zero at cruise. The first pass had NO
# tail incidence at all, so the elevator carried the whole trim load of a cambered
# wing (Cm0 = -0.09) and the forward-CG low-speed corner needed -24.5 deg.
I_TAIL = math.radians(-6.0)
MIN_PLY = MIN_PLY_WET          # wet layup, not prepreg


def vn_diagram(m=MTOW, rho=pd.RHO_SL):
    vs1 = math.sqrt(2 * m * G0 / (rho * S * CLMAX))
    vs_neg = math.sqrt(2 * m * G0 / (rho * S * 0.8 * CLMAX))
    va = vs1 * math.sqrt(N_LIMIT_POS)
    npos_vc, kg = gust_n(V_CRUISE, UDE_VC, m, rho)
    npos_vcmax, _ = gust_n(V_CMAX, UDE_VCMAX, m, rho)
    gusts = {"Vc": (npos_vc, 2 - npos_vc, UDE_VC),
             "VCmax": (npos_vcmax, 2 - npos_vcmax, UDE_VCMAX)}
    return dict(vs1=vs1, vs_neg=vs_neg, va=va, vc=V_CRUISE, vcmax=V_CMAX, vd=V_D,
                n_pos=N_LIMIT_POS, n_neg=N_LIMIT_NEG, gusts=gusts, kg=kg)


def envelope_report():
    print("=" * 76)
    print("1. FLIGHT ENVELOPE (V-n)")
    print("=" * 76)
    d = vn_diagram()
    print(f"  design mass {MTOW:.2f} kg, CL_max {CLMAX:.2f}, wing loading {MTOW/S:.1f} kg/m^2")
    print(f"  Vs1  (1 g stall)          {d['vs1']:6.2f} m/s")
    print(f"  Va   (manoeuvre)          {d['va']:6.2f} m/s   = Vs1*sqrt({N_LIMIT_POS:.2f})")
    if d["va"] > d["vc"]:
        print(f"       Va EXCEEDS Vc — the wing stalls before it can reach {N_LIMIT_POS:.2f} g at any")
        print(f"       speed the aircraft flies. Aerodynamically it is stall-limited to"
              f" {(d['vc']/d['vs1'])**2:.2f} g;")
        print(f"       the design load factor is reachable only by a GUST, which adds load")
        print(f"       the autopilot never commanded. That is the whole point of section 1.")
    print(f"  Vc   (design cruise)      {d['vc']:6.2f} m/s   DERIVED in layer 1 as"
          f" 0.9 Vh")
    print(f"       Vc was {V_CRUISE_L1:.1f} m/s here until layer 1 re-issued it"
          f" (pd R-PD-VC): at {MTOW:.2f} kg")
    print(f"       {V_CRUISE_L1:.0f} m/s needed more shaft power than the lapsed engine"
          f" has, so the gust")
    print(f"       case was being taken at a speed the aeroplane cannot hold. The gust")
    print(f"       load factor is linear in Vc, so the design load factor fell with it:")
    print(f"       {gust_n(V_CRUISE_L1, UDE_VC)[0]:.2f} g at the old"
          f" {V_CRUISE_L1:.0f} m/s against {N_GUST_VC:.2f} g at {V_CRUISE:.2f} m/s,"
          f" {N_GUST_VC/gust_n(V_CRUISE_L1, UDE_VC)[0]-1:+.1%}.")
    print(f"       THAT IS A REDUCTION IN A DESIGN REQUIREMENT and it is stated, not")
    print(f"       absorbed: the airframe sized in sections 2-4 below is sized to the")
    print(f"       NEW number, and anything already built to the old one is stronger")
    print(f"       than it now has to be, not weaker. VCmax and Vd are unchanged, so")
    print(f"       the dive case, the gust at VCmax and the flutter speed are not")
    print(f"       relaxed by any of this.")
    print(f"  VCmax (max operating)     {d['vcmax']:6.2f} m/s   UL2.1\n"
          f"  Vd   (design dive)        {d['vd']:6.2f} m/s   = VCmax/0.9, UL2.1")
    print(f"  limit load factors        +{N_LIMIT_POS:.2f} / {N_LIMIT_NEG:.2f}")
    print(f"  ULTIMATE                  +{N_LIMIT_POS*SF_ULT:.2f} / {N_LIMIT_NEG*SF_ULT:.2f}"
          f"   (x{SF_ULT} factor of safety)")
    print(f"\n  gust envelope (STANAG 4703 UL5.3, Kg {d['kg']:.3f})")
    for at, (npos, nneg, ude) in d["gusts"].items():
        print(f"    {at}: +-{ude:.2f} m/s gust -> n = {npos:+.2f} / {nneg:+.2f}")
    gmax = max(v[0] for v in d["gusts"].values())
    governs = "GUST" if gmax > N_LIMIT_MANOEUVRE else "MANOEUVRE"
    print(f"\n  {governs} GOVERNS: {gmax:.2f} g worst gust vs {N_LIMIT_MANOEUVRE:.1f} g"
          f" manoeuvre limit — and the structure is built to the gust.")

    if gmax > N_LIMIT_MANOEUVRE:
        print(f"\n  This aircraft is gust-critical, and that is a direct consequence of its")
        print(f"  low wing loading ({MTOW/S:.1f} kg/m^2). A {UDE_VC} m/s gust at Vc demands"
              f" {gmax:.2f} g,")
        print(f"  {gmax/N_LIMIT_MANOEUVRE:.1f}x the manoeuvre limit the family quotes. Three ways out, and the")
        print(f"  design must pick one rather than leave it implicit:")
        print(f"    (a) design the structure to {gmax:.2f} g limit /"
              f" {gmax*SF_ULT:.2f} g ultimate — heaviest;")
        print(f"    (b) restrict Vc in turbulence to a published rough-air speed;")
        print(f"    (c) rely on the stall to shed the load before the structure sees it.")

        print(f"\n  (c) DOES NOT WORK, AND THE FIRST VERSION OF THIS PAGE SAID IT DID")
        print(f"    The FAR-23 gust form is evaluated at sea-level density, which means its")
        print(f"    V is EQUIVALENT airspeed. In EAS the stall-limited load factor is")
        print(f"    altitude-INVARIANT: n_stall = (V/Vs1)^2 with Vs1 = {d['vs1']:.2f} m/s EAS.")
        for V, tag in ((d["va"], "Vb = Va"), (V_CRUISE_L1, "old Vc"),
                       (d["vc"], "Vc")):
            print(f"      {tag:<12} {V:5.1f} m/s EAS -> stall-limited to {(V/d['vs1'])**2:5.2f} g"
                  f" at EVERY altitude")
        print(f"    So the stall sheds the gust load only down to {(d['vc']/d['vs1'])**2:.2f} g,"
              f" not to {N_LIMIT_POS:.1f} g.")
        print(f"    The earlier claim — 3.71 g at altitude, protection real high and absent")
        print(f"    low — mixed a true airspeed into an equivalent-airspeed calculation. It")
        print(f"    was wrong in both halves.")

        # the EAS at which the discrete gust exactly reaches the manoeuvre limit
        a_w = wing_lift_slope()
        v_lim = ((N_LIMIT_MANOEUVRE - 1) * (2 * MTOW * G0 / S)
                 / (d["kg"] * pd.RHO_SL * a_w * 15.24))
        print(f"\n  (b) DOES NOT WORK EITHER")
        print(f"    To stay inside {N_LIMIT_MANOEUVRE:.1f} g the aircraft would have to slow to"
              f" {v_lim:.1f} m/s EAS in rough")
        print(f"    air — {v_lim/d['vs1']:.2f}x the stall speed. That is not a flyable restriction,")
        print(f"    and layer 1 cruises at {V_CRUISE:.2f} m/s.")
        print(f"\n  (a) IS THE ANSWER, AND IT IS NOT FREE — THE FILE USED TO SAY IT WAS")
        _cap = {}
        for n in (N_LIMIT_MANOEUVRE, 5.0, N_LIMIT_POS):
            _, _, _sh, _mo = spanwise_loads(n * SF_ULT)
            _r = spar_size(_mo[0], _sh[0])
            _cap[n] = _r
            print(f"    n_limit {n:4.2f} -> M_ult {_mo[0]:6,.0f} N.m,"
                  f" strength needs {_r['A_str']*1e6:5.1f} mm^2,"
                  f" adopted {_r['A_cap']*1e6:.0f} mm^2 ({_r['driver']})")
        _a_lo = _cap[N_LIMIT_MANOEUVRE]["A_cap"]
        _a_hi = _cap[N_LIMIT_POS]["A_cap"]
        _dm = 2 * 2 * (_a_hi - _a_lo) * (B / 2) * 0.72 * RHO_CFRP
        print(f"    THIS PARAGRAPH USED TO READ 'the cap area does not move ... designing")
        print(f"    to the full gust case buys the whole envelope for no cap area at all',")
        print(f"    and it was TRUE ONLY BECAUSE spar_size() could not see the load it was")
        print(f"    handed (F-29). With the stiffness branch responding, the cap goes")
        print(f"    {_a_lo*1e6:.1f} -> {_a_hi*1e6:.1f} mm^2 across that range,"
              f" {_a_hi/_a_lo-1:+.0%}, and the driver")
        print(f"    changes from {_cap[N_LIMIT_MANOEUVRE]['driver'].upper()} to"
              f" {_cap[N_LIMIT_POS]['driver'].upper()}. Designing to the full gust case")
        print(f"    costs {_dm*1000:.0f} g of cap on both wings — {_dm/MTOW:.2%} of MTOW.")
        print(f"    It is still the right decision, and it is now priced instead of")
        print(f"    asserted. Note what this means for anything sized against the OLD")
        print(f"    claim: a conclusion that survived only because a function ignored its")
        print(f"    argument is not a conclusion.")
        print(f"\n    ADOPTED: structure to {N_LIMIT_POS:.2f} g /"
              f" {N_LIMIT_POS*SF_ULT:.2f} g ultimate positive and"
              f" {N_LIMIT_NEG:.1f} g / {N_LIMIT_NEG*SF_ULT:.2f} g negative.")
        print(f"    The {N_LIMIT_MANOEUVRE:.1f} g the family quotes remains the MANOEUVRE limit —"
              f" what the autopilot")
        print(f"    commands — but it is no longer what the structure is built to.")

        print(f"\n  NEGATIVE ENVELOPE — absent from the first version entirely")
        vs_neg = d["vs_neg"]
        print(f"    inverted stall {vs_neg:.2f} m/s EAS -> attainable negative g at Vc ="
              f" {-(d['vc']/vs_neg)**2:.2f}")
        print(f"    against a negative ultimate of {N_LIMIT_NEG*SF_ULT:.2f} g."
              f"  {'COVERED' if (d['vc']/vs_neg)**2 <= abs(N_LIMIT_NEG*SF_ULT) else 'NOT COVERED'}")
        print(f"    The conventional -1.5 g would have been exceeded in any pushover above")
        print(f"    {vs_neg*math.sqrt(1.5*1.5):.1f} m/s. Taking a textbook value on faith is how that")
        print(f"    happens; the attainable case has to be checked against the airframe.")
    return d


# ═══════════════════════════════════════════════ 2. SPANWISE LOAD (SCHRENK)
NSTATION = 201


def chord_planform(y):
    return C_ROOT * (1 - (1 - TAPER) * (2 * y / B))


def chord_elliptic(y):
    r = 2 * y / B
    return (4 * S / (math.pi * B)) * math.sqrt(max(0.0, 1 - r * r))


def schrenk(y):
    return 0.5 * (chord_planform(y) + chord_elliptic(y))


def spanwise_loads(n_factor, m=MTOW, inertia_relief=True, m_wing=None):
    """Return stations, running load, shear and bending moment for one semi-span.

    `m_wing` overrides the relieving wing mass. It defaults to W_MASS_FRAC * m —
    every existing call, so no published result moves — and exists so that the
    wing-mass adjudication (cross-check D2) can be run THROUGH this function
    instead of being argued about beside it. See relief_invariance().
    """
    half = B / 2
    ys = [half * i / (NSTATION - 1) for i in range(NSTATION)]
    dy = half / (NSTATION - 1)

    area = sum(schrenk(y) * dy for y in ys)
    L_half = n_factor * m * G0 / 2
    # running air load
    w_air = [L_half * schrenk(y) / area for y in ys]
    # inertia relief from the wing's own mass, distributed as chord
    if inertia_relief:
        m_wing_half = (W_MASS_FRAC * m if m_wing is None else m_wing) / 2
        w_in = [-n_factor * m_wing_half * G0 * schrenk(y) / area for y in ys]
    else:
        w_in = [0.0] * len(ys)
    w = [a + b for a, b in zip(w_air, w_in)]

    shear, moment = [0.0] * len(ys), [0.0] * len(ys)
    acc = 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += w[i] * dy
        shear[i] = acc
    acc = 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += shear[i] * dy
        moment[i] = acc
    return ys, w, shear, moment


def relief_invariance(dm, n_factor=None):
    """
    What happens to the root bending moment if the wing turns out to be `dm` kg
    heavier than the weight statement carries — with that same `dm` also arriving
    in MTOW, which is the only self-consistent way to ask the question.

    This is the algebra behind cross-check D2. The inertia relief distributes the
    wing's own mass with the SAME Schrenk shape as the air load, so the running
    load is proportional to (m - m_wing) and the root moment sees no other
    combination of the two. Adding dm to both leaves that difference untouched, so
    the spar does not move. Returned as numbers rather than asserted, because the
    claim is only true while the two distributions stay identical, and a future
    revision that gives the wing its own mass distribution breaks it.
    """
    n = N_LIMIT_POS * SF_ULT if n_factor is None else n_factor
    M0 = spanwise_loads(n)[3][0]
    M1 = spanwise_loads(n, m=MTOW + dm,
                        m_wing=W_MASS_FRAC * MTOW + dm)[3][0]
    return dict(dm=dm, M0=M0, M1=M1, dM=(M1 / M0 - 1.0) if M0 else 0.0,
                net0=MTOW - W_MASS_FRAC * MTOW,
                net1=(MTOW + dm) - (W_MASS_FRAC * MTOW + dm))


def loads_report():
    print()
    print("=" * 76)
    print("2. SPANWISE LOADS — Schrenk approximation")
    print("=" * 76)
    for n, tag in ((N_LIMIT_POS, "limit"), (N_LIMIT_POS * SF_ULT, "ULTIMATE")):
        ys, w, sh, mo = spanwise_loads(n)
        print(f"\n  n = {n:.2f} g ({tag}) — inertia relief from wing mass included")
        print(f"    {'y/(b/2)':>9}{'chord m':>10}{'w N/m':>10}{'shear N':>10}{'moment N.m':>12}")
        for frac in (0.0, 0.25, 0.5, 0.75, 0.9):
            i = int(frac * (NSTATION - 1))
            print(f"    {frac:9.2f}{schrenk(ys[i]):10.3f}{w[i]:10.1f}{sh[i]:10.1f}{mo[i]:12.1f}")
        print(f"    ROOT bending moment {mo[0]:,.1f} N.m   root shear {sh[0]:,.1f} N")
    ys, w, sh, mo = spanwise_loads(N_LIMIT_POS * SF_ULT)
    print("\n  INERTIA RELIEF — WHAT IT IS SENSITIVE TO, AND WHAT IT IS NOT")
    print(f"    The relief runs on the wing mass layer 1 carries,"
          f" {W_MASS_FRAC*MTOW:.3f} kg")
    print(f"    (pd.WING_STRUCT_MASS / MTOW = {W_MASS_FRAC:.5f}), and that figure is")
    print(f"    disputed: cross-check D2. It matters less than it looks, and the")
    print(f"    reason is structural rather than numerical. The relief is distributed")
    print(f"    with the SAME Schrenk shape as the air load, so the running load is")
    print(f"    proportional to (m - m_wing) and the root moment sees no other")
    print(f"    combination of the two. Mass discovered in the WING therefore also")
    print(f"    arrives in MTOW, and the difference does not move:")
    print(f"    {'dm added to BOTH, kg':>24}{'m - m_wing, kg':>17}{'root M_ult, N.m':>18}"
          f"{'change':>10}")
    for dm in (0.0, 0.25, 0.50, 1.00):
        iv = relief_invariance(dm)
        print(f"    {dm:24.2f}{iv['net1']:17.3f}{iv['M1']:18.1f}{iv['dM']:10.1e}")
    print(f"    This is exact, not approximate, and it holds only while the two")
    print(f"    distributions stay identical. A revision that gives the wing its own")
    print(f"    spanwise mass distribution breaks it and has to re-run this table.")
    print("\n  AGAINST THE PUBLISHED FIGURES")
    print(f"    The ledger's 8.5 kg claim gives 80.7 N.m; 07-fischer26.md gives 190.1 N.m")
    print(f"    for the SAME aircraft — a 2.36x contradiction, neither of them this one.")
    print(f"    The 26-M at {MTOW:.1f} kg and {N_LIMIT_POS*SF_ULT:.2f} g ultimate:"
          f" {mo[0]:,.0f} N.m at the root.")
    return mo[0], sh[0]


# ═══════════════════════════════════════════════════════ 3. SPAR SIZING
# F-05. MIN_PLY was bound AGAIN here, to the prepreg ply, 175 lines after
# line 161 bound it to MIN_PLY_WET — and the later binding won, so every ply
# count and web gauge in a file whose material block spends a paragraph ruling
# prepreg out was a PREPREG count. The line is deleted; line 161 is the binding.
MIN_WEB_PLIES = 3         # a web thinner than this cannot be laid up reliably
DEFL_LIMIT = 0.05         # tip deflection as a fraction of semi-span
# F-15. ONE cap-taper floor, referenced by both tip_deflection() and
# deflection(). The file used to size the spar against 0.25 and report it
# against 0.15, so the adopted cap met the deflection limit under the sizing law
# and missed it by 6.4% under the reporting one.
CAP_TAPER_FLOOR = 0.25    # minimum cap area at the tip, as a fraction of root
CRIPPLING_AR = 12.0       # cap width/thickness beyond which the flange crushes
CAP_WIDTH = 0.030


def tip_deflection(A_cap_root, n_factor=N_LIMIT_POS, m=MTOW, load_scale=1.0):
    """Integrate M/EI outboard with the caps tapering to local chord.

    F-29, and this is the half of it that was missing. The `m` argument was
    threaded through first: until it existed this function called
    spanwise_loads() with its DEFAULT m = MTOW, the module-scope constant, so the
    stiffness branch of spar_size() could not see a heavier aeroplane at all.
    But threading the MASS alone still left the function deaf to the LOAD: a
    caller who says "size this spar for 1.19x the root ultimate moment" — which
    is exactly what an audit regression test and every trade study does — got an
    unchanged cap, because `m` was still the module default and the M_ult
    argument reached only the strength branch (cross-audit check A10, which
    stayed FAIL after the mass argument landed).

    `load_scale` closes it. The M/EI integral is LINEAR in the applied moment, so
    a caller-supplied root moment enters as a pure ratio against the root moment
    the same mass and load factor produce. spar_size() computes that ratio; every
    call that passes a self-consistent (M_ult, m) pair gets load_scale = 1.0 and
    behaves exactly as before, which is why no existing result moves.
    """
    ys, w, sh, mo = spanwise_loads(n_factor, m=m)
    dy = (B / 2) / (NSTATION - 1)
    h_root = 0.86 * pd.TC_WING * C_ROOT
    theta = defl = 0.0
    for i in range(NSTATION):
        c = chord_planform(ys[i])
        h_i = 0.86 * pd.TC_WING * c
        # the cap taper follows the moment SHAPE, which load_scale does not change
        A_i = max(A_cap_root * (h_root / max(h_i, 1e-6)) * (mo[i] / mo[0]),
                  CAP_TAPER_FLOOR * A_cap_root)
        I_i = max(2 * A_i * (h_i / 2) ** 2, 1e-12)
        theta += (load_scale * mo[i] / (E_UD * I_i)) * dy
        defl += theta * dy
    return defl


def spar_size(M_ult, V_ult, c_local=None, tc=pd.TC_WING, m=MTOW):
    """
    Cap area and web thickness for a two-cap box spar, sized by the LARGEST of
    three criteria rather than by strength alone.

    Section modulus goes as h^2, NOT linearly with ply count — sizing a cap by
    "add plies, get proportional S" is the error in the published method. But
    fixing only that still gives the wrong answer here: on a light, high-aspect-
    ratio wing the strength requirement is tiny and the spar is a STIFFNESS
    structure. A cap sized on strength alone deflects a tenth of the semi-span
    and its flange would cripple long before the material reached 600 MPa.

    F-29. `M_ult` now reaches ALL THREE criteria, not just strength. It used to
    reach only `A_str`, which does not govern on this wing, so the adopted cap
    was invariant to the load the function was handed — 90.4 mm^2 whether it was
    asked for the design case or for 19% more. The stiffness bisection now runs
    at `M_ult` relative to the root moment that (`m`, N_LIMIT_POS*SF_ULT)
    produces, so a caller who asks for a bigger load gets a bigger spar. A load
    ratio of 1.0 — every call inside this file — reproduces the previous result
    exactly.
    """
    c_local = c_local or C_ROOT
    t_max = tc * c_local
    h = 0.86 * t_max                      # centroid-to-centroid of the caps

    A_str = M_ult / (SIG_C_UD * h)        # strength, compression critical
    A_crip = CAP_WIDTH * CAP_WIDTH / CRIPPLING_AR       # local flange stability
    # the root ultimate moment this mass actually produces, so a caller-supplied
    # M_ult enters the STIFFNESS branch as a ratio and not as a number the branch
    # is free to ignore
    M_ref = spanwise_loads(N_LIMIT_POS * SF_ULT, m=m)[3][0]
    load_ratio = (M_ult / M_ref) if M_ref > 1e-9 else 1.0
    lo, hi = 5e-6, 60000e-6               # stiffness, by bisection on deflection
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if tip_deflection(mid, m=m, load_scale=load_ratio) > DEFL_LIMIT * (B / 2):
            lo = mid
        else:
            hi = mid
    A_stiff = hi

    A_cap = max(A_str, A_stiff, A_crip)
    driver = ("stiffness" if A_cap == A_stiff else
              "crippling" if A_cap == A_crip else "strength")

    t_web_shear = V_ult / (TAU_WEB * h)
    t_web_min = MIN_WEB_PLIES * MIN_PLY
    # SHEAR BUCKLING, which the first pass never checked and which the web failed.
    # tau_cr = k_s * E_eff * (t/h)^2 for a long simply-supported panel; solving for
    # the thickness that makes tau_cr meet the applied shear. A 0.75 mm web carried
    # 15.9 MPa against a 8.7 MPa critical stress — it buckles at ~55% of ultimate,
    # and "driven by MINIMUM GAUGE" was a false pass.
    # tau_applied = V/(h*t) ; tau_cr = k_s*E*(t/h)^2 ; equate -> t^3 = V*h/(k_s*E)
    t_web_buckle = (V_ult * h / (K_SHEAR * E_WEB)) ** (1 / 3)
    # round UP to a whole ply — you cannot lay up 1.10 mm of 0.25 mm cloth, and
    # sizing exactly to the critical stress leaves a zero margin by construction
    t_web = math.ceil(max(t_web_shear, t_web_min, t_web_buckle) / MIN_PLY) * MIN_PLY
    _raw = max(t_web_shear, t_web_min, t_web_buckle)
    web_driver = ("buckling" if _raw == t_web_buckle else
                  "minimum gauge" if _raw == t_web_min else "shear")
    tau_applied = V_ult / (h * t_web)
    tau_cr = K_SHEAR * E_WEB * (t_web / h) ** 2

    I = 2 * A_cap * (h / 2) ** 2
    return dict(h=h, A_cap=A_cap, A_str=A_str, A_stiff=A_stiff, A_crip=A_crip,
                driver=driver, I=I, M_ref=M_ref, load_ratio=load_ratio,
                t_web=t_web, t_web_shear=t_web_shear,
                t_web_min=t_web_min, t_web_buckle=t_web_buckle,
                tau_applied=tau_applied, tau_cr=tau_cr,
                web_driver=web_driver, t_max=t_max, width=CAP_WIDTH)


def deflection(n_factor=N_LIMIT_POS):
    """Tip deflection by integrating M/EI outboard, with the spar tapered to chord."""
    ys, w, sh, mo = spanwise_loads(n_factor)
    dy = (B / 2) / (NSTATION - 1)
    M_ult_root = spanwise_loads(N_LIMIT_POS * SF_ULT)[3][0]
    V_ult_root = spanwise_loads(N_LIMIT_POS * SF_ULT)[2][0]
    root = spar_size(M_ult_root, V_ult_root, C_ROOT)
    theta = 0.0
    defl = 0.0
    for i in range(NSTATION):
        c = chord_planform(ys[i])
        h_i = 0.86 * pd.TC_WING * c
        # caps taper with chord; keep cap area proportional to local moment demand
        A_i = max(root["A_cap"] * (mo[i] / mo[0]) * (root["h"] / max(h_i, 1e-6)),
                  CAP_TAPER_FLOOR * root["A_cap"])
        I_i = max(2 * A_i * (h_i / 2) ** 2, 1e-12)
        theta += (mo[i] / (E_UD * I_i)) * dy
        defl += theta * dy
    return defl, root


def spar_report(M_ult, V_ult):
    print()
    print("=" * 76)
    print("3. SPAR — strength, stiffness and minimum gauge, largest wins")
    print("=" * 76)
    r = spar_size(M_ult, V_ult)
    print(f"  root chord {C_ROOT:.3f} m, t/c {pd.TC_WING:.0%}"
          f" -> max thickness {r['t_max']*1000:.1f} mm")
    print(f"  cap centroid spacing h        {r['h']*1000:6.1f} mm")
    print(f"\n  THREE CRITERIA")
    print(f"    strength  ({SIG_C_UD/1e6:.0f} MPa compression)        {r['A_str']*1e6:8.1f} mm^2")
    print(f"    stiffness (tip deflection <= {DEFL_LIMIT:.0%})       {r['A_stiff']*1e6:8.1f} mm^2")
    print(f"    crippling (w/t <= {CRIPPLING_AR:.0f} at {r['width']*1000:.0f} mm wide)   "
          f"{r['A_crip']*1e6:8.1f} mm^2")
    t_cap = r["A_cap"] / r["width"]
    print(f"    -> ADOPTED {r['A_cap']*1e6:.0f} mm^2 per cap, driven by {r['driver'].upper()}")
    print(f"       {t_cap*1000:.1f} mm thick x {r['width']*1000:.0f} mm wide"
          f" = {t_cap/MIN_PLY:.0f} plies of {MIN_PLY*1000:.2f} mm UD")
    print(f"\n  F-29 — THE SPAR NOW RESPONDS TO THE LOAD IT IS GIVEN")
    print(f"    The stiffness branch used to bisect on a deflection computed from the")
    print(f"    MODULE-SCOPE MTOW, so `M_ult` reached only the strength criterion, which")
    print(f"    does not govern here. The cap area was invariant to load: 90.4 mm^2 for")
    print(f"    the design case and 90.4 mm^2 for 19% more. Threading a MASS argument")
    print(f"    through fixed half of it; the other half is that a caller-supplied root")
    print(f"    moment now enters the stiffness integral as a ratio. Swept, at this mass:")
    for f in (1.00, 1.19, 1.50, 2.00):
        rr = spar_size(M_ult * f, V_ult * f, C_ROOT)
        print(f"      {f:4.2f}x root moment ({M_ult*f:6,.0f} N.m) ->"
              f" {rr['A_cap']*1e6:7.2f} mm^2   driver {rr['driver']}")
    print(f"    Monotonic in the load, which is the whole of the fix. Note the driver")
    print(f"    stays STIFFNESS across the sweep: strength never overtakes it, so a file")
    print(f"    that only fed M_ult to the strength branch could never have moved.")
    print(f"\n  RE-SIZED AT {MTOW:.2f} kg — WHAT THE REST OF THE PACKAGE IS STILL QUOTING")
    print(f"    cap area   90.4 mm^2 published  ->  {r['A_cap']*1e6:.1f} mm^2 here"
          f"   {r['A_cap']*1e6/90.36-1:+.1%}")
    print(f"    web gauge  1.25 mm published     ->  {r['t_web']*1000:.2f} mm here"
          f"   {r['t_web']/1.25e-3-1:+.1%}")
    print(f"    `sd`, `flutter`, `sys` and `rec` all carry the 90.4 mm^2 / 1.25 mm pair")
    print(f"    as an AGREED number (cross-audit section 2.0). It was agreed because")
    print(f"    everyone imported it, and it was wrong for everyone at once. Every one")
    print(f"    of those four modules has to be re-run against the pair above.")
    print(f"    `lam` counts the plies the deflection limit demands at 48.32 kg and gets")
    print(f"    107.4 mm^2; this two-cap beam at {MTOW:.2f} kg gets {r['A_cap']*1e6:.1f} mm^2, and at")
    print(f"    `lam`'s own mass it would get {spar_size(*[spanwise_loads(N_LIMIT_POS*SF_ULT, m=48.32)[i][0] for i in (3,2)], C_ROOT, m=48.32)['A_cap']*1e6:.1f} mm^2. The two methods are STILL")
    print(f"    {abs(1-spar_size(*[spanwise_loads(N_LIMIT_POS*SF_ULT, m=48.32)[i][0] for i in (3,2)], C_ROOT, m=48.32)['A_cap']*1e6/107.4):.0%} apart at the same mass — caps-only against a real stack — so")
    print(f"    this number is now RESPONSIVE, which is not the same as being RIGHT.")
    print(f"\n  Strength alone gives {r['A_str']*1e6:.0f} mm^2 — correct arithmetic, useless spar.")
    print(f"  It deflects {tip_deflection(r['A_str'])/(B/2):.0%} of semi-span and the flange would")
    print(f"  cripple far below {SIG_C_UD/1e6:.0f} MPa. On a light, high-AR wing the spar is a")
    print(f"  STIFFNESS structure. Sizing it by strength — or worse, by counting plies")
    print(f"  against a section modulus assumed linear in thickness — is how a spar ends")
    print(f"  up with a published '4% margin' and no flightworthiness behind it.")
    print(f"\n  WEB — three criteria, and buckling was never checked before")
    print(f"    shear strength ({TAU_WEB/1e6:.0f} MPa +-45)       {r['t_web_shear']*1000:5.2f} mm")
    print(f"    minimum layup gauge ({MIN_WEB_PLIES} plies)    {r['t_web_min']*1000:5.2f} mm")
    print(f"    SHEAR BUCKLING (k_s {K_SHEAR}, E {E_WEB/1e9:.0f} GPa) {r['t_web_buckle']*1000:5.2f} mm")
    print(f"    -> ADOPTED {r['t_web']*1000:.2f} mm, driven by {r['web_driver'].upper()}")
    print(f"       applied {r['tau_applied']/1e6:.1f} MPa vs critical"
          f" {r['tau_cr']/1e6:.1f} MPa"
          f"   MS {r['tau_cr']/r['tau_applied']-1:+.2f}")
    print(f"       At the old 0.75 mm the web carried 15.9 MPa against an 8.7 MPa")
    print(f"       critical stress — it buckled at ~55% of ultimate while the file")
    print(f"       reported a clean pass on minimum gauge.")
    cap_mass = 2 * 2 * r["A_cap"] * (B / 2) * 0.72 * RHO_CFRP
    # ONE web per wing, two wings — the previous 2*2 counted four web runs while the
    # thickness was sized for a single web, making the published spar mass 2x heavy.
    web_mass = 2 * r["t_web"] * r["h"] * (B / 2) * 0.85 * RHO_CFRP
    tot = cap_mass + web_mass
    w_budget = pd.WING_STRUCT_MASS
    print(f"\n  spar mass  caps {cap_mass:.2f} kg + webs {web_mass:.2f} kg = {tot:.2f} kg, both wings")
    print(f"    against {w_budget:.2f} kg carried in layer 1 for the ENTIRE wing"
          f" -> {tot/w_budget:.0%} of it")
    print(f"    Layer 1's wing is no longer a budget: it is `lam`'s ply-by-ply count"
          f" ({pd.WING_BOX_MASS:.2f} kg")
    print(f"    of box, skins, ribs and ailerons) plus the servos and the balance lead")
    print(f"    that `flutter`'s own requirement makes mandatory. This spar is a")
    print(f"    two-cap equivalent-area check against it, not a substitute for it.")
    d = tip_deflection(r["A_cap"])
    d2 = deflection()[0]
    lim = DEFL_LIMIT * (B / 2)
    print(f"\n  tip deflection at {N_LIMIT_POS:.2f} g limit  {d*1000:6.1f} mm"
          f" = {d/(B/2):.1%} of semi-span   "
          f"{'PASS' if d/(B/2) <= DEFL_LIMIT + 1e-3 else 'REVIEW'}")
    print(f"  the same number from deflection()  {d2*1000:6.1f} mm"
          f"   (agreement {abs(d2/d-1):.1e})")
    print(f"\n  A11 — WHAT THIS NUMBER IS, AND WHAT IT IS NOT")
    print(f"    This file used to publish TWO tip deflections that differed by 6.4%,")
    print(f"    because spar_size() bisected against one cap-taper floor and")
    print(f"    deflection() reported against another. There is now ONE floor")
    print(f"    (CAP_TAPER_FLOOR = {CAP_TAPER_FLOOR:.2f}) and the two agree to numerical")
    print(f"    precision, which is the prerequisite and not the answer.")
    print(f"    NEITHER IS A PREDICTION. spar_size() bisects A_cap until")
    print(f"    tip_deflection() EQUALS {lim*1000:.1f} mm, so quoting it as evidence that")
    print(f"    the design meets its deflection limit is circular: it is the sizing")
    print(f"    target read back ({d/lim-1:+.2%} of it). deflection() re-integrates the")
    print(f"    adopted cap and confirms the integration, not the wing.")
    print(f"    AND BOTH CARRY CAPS ONLY. This file sizes ONE web and NO skin, so the")
    print(f"    section it integrates is a bare two-cap beam. The article a proof test")
    print(f"    loads has skins, and on this planform they are not a small correction:")
    print(f"    the caps taper with the bending moment and the skins taper with chord,")
    print(f"    so the skin share of EI GROWS outboard, exactly where the deflection")
    print(f"    double-integral has its lever arm.")
    print(f"    THE PREDICTION IS NOW PUBLISHED, AND NOT HERE. It cannot be here: the")
    print(f"    model that carries the skins is the closed-cell box in")
    print(f"    `fischer26m_flutter`, which imports this file, so a number computed")
    print(f"    there cannot be computed back into this one without a cycle. The")
    print(f"    adjudication, the single predicted tip deflection, the band and the")
    print(f"    acceptance the ATP judges against are in")
    print(f"      fischer26m_flutter.proof_deflection()      section 12.1")
    print(f"    and `mfg` reads them straight from there for ATP line G-11.")
    print(f"    R-MFG-ATP-1 IS CLOSED by that publication. What it leaves behind is")
    print(f"    R-SD-STIFF-1: the stiffness branch of spar_size() is evaluated on the")
    print(f"    caps-only section above, so the adopted cap is conservative against")
    print(f"    the real box by the ratio section 12.1 computes. Re-sizing it is a")
    print(f"    DESIGN change that moves `lam`'s ply count, `mfg`'s BOM and the weight")
    print(f"    statement, and it is not taken unilaterally here.")
    print(f"\n  NOTE: {SIG_C_UD/1e6:.0f} MPa compression is a typical published figure for")
    print("  ROOM-TEMPERATURE WET-LAID UD carbon after ordinary knockdowns, used here")
    print("  to SIZE the spar. It is not an allowable, and the crippling ratio is a")
    print("  rule of thumb. (This note used to quote 600 MPa, the prepreg figure the")
    print("  material block above rules out — the same defect as F-13 one paragraph")
    print("  further on.) A build substitutes supplier B-basis data and a real")
    print("  laminate analysis — which `lam` now does — and re-runs this file.")
    return r


# ═══════════════════════════════════════════ 4. JOINTS AND CATAPULT INTERFACE
def joint_report(M_ult, V_ult):
    print()
    print("=" * 76)
    print("4. WING-ROOT JOINT, HARDPOINTS AND THE CATAPULT SHOE")
    print("=" * 76)
    r = spar_size(M_ult, V_ult, C_ROOT)
    P_cap = M_ult / r["h"]
    print(f"  root bending {M_ult:,.0f} N.m over h {r['h']*1000:.0f} mm")
    print(f"  -> cap axial load  +-{P_cap/1000:.1f} kN (tension one cap, compression the other)")
    n_bolt, d_bolt = 4, 0.008
    tau_bolt = 320e6                     # A4-70 stainless, double shear, design
    cap_bolt = n_bolt * 2 * (math.pi * d_bolt ** 2 / 4) * tau_bolt
    print(f"  {n_bolt} x M{d_bolt*1000:.0f} bolts in double shear carry {cap_bolt/1000:.1f} kN"
          f"  -> MS {cap_bolt/P_cap - 1:+.2f}")
    brg = P_cap / (n_bolt * d_bolt * 0.006)
    brg_ok = "OK" if brg < SIG_BRG_WET else "EXCEEDS"
    print(f"  bearing on a 6 mm laminate: {brg/1e6:.0f} MPa"
          f"   ({brg_ok} vs {SIG_BRG_WET/1e6:.0f} MPa wet-layup design bearing,"
          f" MS {SIG_BRG_WET/brg-1:+.2f})")

    print("\n  CATAPULT SHOE — the load path that appeared nowhere before")
    for label, mass in (("light load-out (8 kg stores)", M_EMPTY + pd.FUEL_MASS + 8.0),
                        ("mid load-out (14 kg stores)", MTOW),
                        ("heavy load-out (20 kg stores)", M_EMPTY + pd.FUEL_MASS + 20.0)):
        v_to = 1.2 * math.sqrt(2 * mass * G0 / (pd.RHO_SL * S * CLMAX))
        ke = 0.5 * mass * v_to ** 2
        a = v_to ** 2 / (2 * 5.0)
        F = mass * a
        print(f"    {label:<30} v_to {v_to:5.2f} m/s  KE {ke:6,.0f} J"
              f"  a {a/G0:4.2f} g  shoe {F:6,.0f} N")
    print("    The shoe, its backing frame and the holdback must carry the largest of")
    print("    these, with the 1.5 factor: design to"
          f" {1.5*(M_EMPTY+pd.FUEL_MASS+20.0)*((1.2*math.sqrt(2*(M_EMPTY+pd.FUEL_MASS+20.0)*G0/(pd.RHO_SL*S*CLMAX)))**2/10):,.0f} N ultimate.")

    print("\n  PER-LOAD-OUT CHARGE SCHEDULE — the fix for the inverted g-load argument")
    print("    A fixed-energy launcher fires a LIGHTER aircraft HARDER (a = E/mL).")
    print("    Charging to one published energy and flying three load-outs gives:")
    # the single charge layer 1's own 40.67 kg implied, DERIVED rather than
    # retyped — it used to be a bare 8,131.0 in this line, which agreed with
    # nothing else in the file and could not move when the mass statement did
    E_fixed = 0.5 * pd.MASS_BASELINE_L1 * (
        1.2 * math.sqrt(2 * pd.MASS_BASELINE_L1 * G0 / (pd.RHO_SL * S * CLMAX))) ** 2
    for label, mass in (("light  ", M_EMPTY + pd.FUEL_MASS + 8.0), ("mid    ", MTOW),
                        ("heavy  ", M_EMPTY + pd.FUEL_MASS + 20.0)):
        a = E_fixed / (mass * 5.0)
        print(f"      {label} {mass:5.2f} kg on a fixed {E_fixed:,.0f} J charge -> {a/G0:.2f} g")
    print("    The schedule below holds every load-out to the same 3.6 g instead:")
    for label, mass in (("light  ", M_EMPTY + pd.FUEL_MASS + 8.0), ("mid    ", MTOW),
                        ("heavy  ", M_EMPTY + pd.FUEL_MASS + 20.0)):
        v_to = 1.2 * math.sqrt(2 * mass * G0 / (pd.RHO_SL * S * CLMAX))
        E_req = 0.5 * mass * v_to ** 2
        a = v_to ** 2 / (2 * 5.0)
        print(f"      {label} {mass:5.2f} kg -> charge {E_req:6,.0f} J"
              f"  (reservoir {E_req/0.80:6,.0f} J at 80% efficiency), {a/G0:.2f} g")

    # ── IS THE INTERFACE STILL VALID AT THE RE-BASELINED MASS? ───────────────
    # The launcher, the shoe and the wing-root joint were all sized against
    # layer 1's 40.67 kg. The mass statement has since been rebuilt from eleven
    # layer-3 modules and is 27% heavier. This block states, by how much, which
    # of those three is still valid — it does not adjust anything to make one.
    m_l1 = pd.MASS_BASELINE_L1
    v_l1 = 1.2 * math.sqrt(2 * m_l1 * G0 / (pd.RHO_SL * S * CLMAX))
    e_l1 = 0.5 * m_l1 * v_l1 ** 2
    m_hi = M_EMPTY + pd.FUEL_MASS + 20.0
    v_hi = 1.2 * math.sqrt(2 * m_hi * G0 / (pd.RHO_SL * S * CLMAX))
    e_hi = 0.5 * m_hi * v_hi ** 2
    f_l1 = m_l1 * v_l1 ** 2 / 10.0
    f_hi = m_hi * v_hi ** 2 / 10.0
    print("\n  IS THE CATAPULT INTERFACE STILL VALID AT THE NEW MASS? — NO, AND HERE")
    print("  IS BY HOW MUCH")
    print(f"    Everything in this section was sized at layer 1's {m_l1:.2f} kg. The mass")
    print(f"    statement is now {MTOW:.2f} kg mid and {m_hi:.2f} kg heavy, {MTOW/m_l1-1:+.0%} and"
          f" {m_hi/m_l1-1:+.0%}.")
    print(f"      launch exit speed   {v_l1:5.2f} -> {v_hi:5.2f} m/s   {v_hi/v_l1-1:+5.1%}"
          f"   (v goes as sqrt(m), so this is the mild one)")
    print(f"      launch KINETIC ENERGY {e_l1:6,.0f} -> {e_hi:6,.0f} J  {e_hi/e_l1-1:+5.1%}"
          f"   (goes as m^2 — the stroke is fixed)")
    print(f"      shoe reaction, limit  {f_l1:6,.0f} -> {f_hi:6,.0f} N  {f_hi/f_l1-1:+5.1%}")
    print(f"    A launcher built to the {e_l1:,.0f} J the old statement implied is short by")
    print(f"    {e_hi-e_l1:,.0f} J — it cannot fly the heavy load-out at all, and at the mid")
    print(f"    load-out it is {0.5*MTOW*(1.2*math.sqrt(2*MTOW*G0/(pd.RHO_SL*S*CLMAX)))**2/e_l1-1:+.0%}. The shoe, its backing frame and the holdback")
    print(f"    are structure, and they are {f_hi/f_l1-1:.0%} under-designed, not marginal.")
    print("    NOT CLOSED, AND NOT CLOSEABLE HERE: the launcher stroke is a ground-")
    print("    equipment parameter no layer of this package owns. Either the stroke")
    print(f"    lengthens (energy is fixed by mass and exit speed; only `a` is free) or")
    print(f"    the heavy load-out is deleted. `lam` reaches the same conclusion from")
    print(f"    the other end (+41% energy at 19.3 m/s against a launcher sized for")
    print(f"    17.7 m/s) and nobody owns it there either.")
    print("\n  THE OTHER TWO, FOR THE RECORD")
    print(f"    WING-ROOT JOINT: STILL VALID at the new mass. It was re-run above at")
    print(f"    {M_ult:,.0f} N.m — the root ultimate moment at {MTOW:.2f} kg, not at {m_l1:.2f} —")
    print(f"    and the bolts clear by MS {cap_bolt/P_cap-1:+.2f} and the bearing by"
          f" MS {SIG_BRG_WET/brg-1:+.2f}")
    print(f"    on the WET-LAYUP allowable, not the prepreg one it used to quote.")
    print(f"    V-n ENVELOPE: RE-ISSUED, not merely still valid. The gust case is")
    print(f"    unchanged in metres per second and the wing loading is up {MTOW/m_l1-1:.0%}, so the")
    print(f"    gust-limited load factor FALLS: +5.95 g at {m_l1:.2f} kg -> {N_LIMIT_POS:+.2f} g here,")
    print(f"    ultimate {N_LIMIT_POS*SF_ULT:+.2f} g. Section 1 is computed at the new mass")
    print(f"    throughout. Anything downstream still quoting 5.95/8.93 g is stale.")


# ═══════════════════════════════════════════════════ 5. STATIC STABILITY
# F-07. The downwash gradient sets the neutral point, and every static margin
# in the package hangs off it. Layer 2 uses the handbook form; `cav` solves the
# same gradient on a vortex lattice and gets 0.3797, which moves the neutral
# point 45.2% -> 43.1% MAC and takes 2.2 points off every margin here.
#
# ADJUDICATION (cross-audit F-07, which offers both): the handbook form stays
# the PUBLISHED value and `cav`'s number is published beside it as a stated
# band, because cav's VLM tail HEIGHT is itself an assumption — it is a better
# estimate, not a measurement, and adopting it silently would move the whole
# CG closure the weight statement is built on. The band is printed, the margin
# is quoted at both ends, and the failure at the far end is stated, not tuned
# away. Measuring the tail height and re-running cav's VLM closes it.
DEPS_DA_VLM = pd.DEPS_DA_VLM   # cav.tail_downwash_gradient(), over the tail span
# The static-margin verdict band. The lower gate lives in layer 1 because layer
# 1 has to SOLVE against it — the wing station is chosen by bisection on this
# number (pd R-PD-CG) — and a gate that exists in two files is a gate that can
# be met in one of them.
SM_GATE_LO = pd.SM_GATE   # fraction of MAC, aft limit
SM_GATE_HI = 0.35         # fraction of MAC, forward limit: stiffer than this and
#                           the elevator cannot trim the low-speed corner


def neutral_point(deps_da=None):
    """Stick-fixed neutral point, fraction of MAC. Delegated to layer 1.

    The formula moved down to `fischer26m_pd.py` because layer 1 owns the wing
    station and has to solve for it: the CG closure gate IS the aft static
    margin, so the neutral point has to be evaluable at an arbitrary wing
    station before that station is chosen. The signature and the six returned
    values are unchanged, so every module that imports sd.neutral_point() is
    unaffected. pd.L_TAIL is still the EFFECTIVE arm — the closure moved the
    wing aft and left the empennage where it was, so the arm is shorter than the
    one the tail volume was sized on, and the neutral point comes forward with
    it. That is the price of the closure and layer 1 now pays it explicitly.
    """
    return pd.neutral_point(deps_da)


def stability_report():
    print()
    print("=" * 76)
    print("5. STATIC STABILITY — neutral point and derivatives")
    print("=" * 76)
    x_np, a_w, a_t, deps, eta, Vh = neutral_point()
    x_np_vlm = neutral_point(DEPS_DA_VLM)[0]
    print(f"  wing lift slope a_w        {a_w:6.3f} /rad ({a_w*math.pi/180:.4f} /deg)")
    print(f"  tail lift slope a_t        {a_t:6.3f} /rad")
    print(f"  downwash de/da             {deps:6.3f}   (handbook, PUBLISHED)")
    print(f"       band: cav VLM         {DEPS_DA_VLM:6.3f}"
          f"   ({DEPS_DA_VLM/deps-1:+.0%}, see F-07 above the function)")
    print(f"  tail arm (effective)       {pd.L_TAIL:6.3f} m   of a"
          f" {pd.L_TAIL_0:.3f} m design arm — the wing station moved aft")
    print(f"  effective tail volume Vh   {Vh:6.3f}   against the"
          f" {pd.VH:.3f} the tail was sized on")
    print(f"  NEUTRAL POINT              {x_np:6.1%} MAC"
          f"   (on cav's downwash: {x_np_vlm:.1%} MAC)")
    print(f"\n  static margin across the CG envelope COMPUTED from layer 1's statement")
    rows = []
    for tag, cg in (("forward limit", CG_FWD), ("aft limit", CG_AFT)):
        sm = x_np - cg
        cma = -a_w * sm
        verdict = ("OK" if SM_GATE_LO <= sm <= SM_GATE_HI
                   else ("TOO STIFF" if sm > SM_GATE_HI else "TOO LOOSE"))
        print(f"    {tag:<16} CG {cg:5.1%} MAC   SM {sm:6.1%}   Cm_alpha {cma:7.3f} /rad   {verdict}")
        rows.append((tag, cg, sm, cma, verdict))
    sm_aft_vlm = x_np_vlm - CG_AFT
    print(f"\n    Aft-pair-first release (layer 1) keeps SM >= {x_np-CG_AFT:.1%} at every step,")
    print(f"    on the mass statement layer 1 now publishes — the composed one, with the")
    print(f"    closure package of fischer26m_mass.py section 2b applied and the wing")
    print(f"    station reopened to {pd.WING_X_SHIFT*1000:.0f} mm (pd R-PD-CG).")
    print(f"    ON cav's DOWNWASH THE SAME ENVELOPE GIVES SM {sm_aft_vlm:+.2%} AT THE AFT")
    print(f"    LIMIT, {'INSIDE' if sm_aft_vlm >= SM_GATE_LO else 'BELOW'} the"
          f" {SM_GATE_LO:.0%} gate this file states — so the envelope now closes")
    print(f"    at BOTH ends of the published neutral-point band, which is what the")
    print(f"    wing station was reopened for. It did not before:"
          f" at the {pd.WING_X_SHIFT_L1*1000:.0f} mm station and")
    print(f"    with `rec`'s converged recovery mass the two ends were"
          f" {pd.static_margin_aft(pd.WING_X_SHIFT_L1):+.2%} and"
          f" {pd.static_margin_aft(pd.WING_X_SHIFT_L1, DEPS_DA_VLM):+.2%}.")
    print(f"    The {(x_np-x_np_vlm)*100:.1f} points between the two neutral points is STILL a live")
    print(f"    disagreement and it is decided by a tail HEIGHT that cav assumed.")
    print(f"    REQUIREMENT: fix the tail height on the loft, re-run cav's VLM, and")
    print(f"    re-issue this number before first flight. Until then the closure is")
    print(f"    sized on the pessimistic end, so a better VLM can only relax it.")
    print(f"    WHAT IT COST: the tail arm is {pd.L_TAIL:.3f} m against the"
          f" {pd.L_TAIL_0:.3f} m it was sized")
    print(f"    on, the forward CG limit moved to {CG_FWD:.2%} MAC, and the forward-CG")
    print(f"    low-speed elevator corner in section 6 gets harder for it.")
    print(f"    WHAT SLACK IS LEFT: {pd.aft_mass_slack(pd._REC[1], DEPS_DA_VLM):.3f} kg"
          f" of further growth at the recovery")
    print(f"    pack, {pd.aft_mass_slack(pd.X_TAIL_QC-0.05, DEPS_DA_VLM):.3f} kg at the"
          f" empennage, before the gate goes again.")

    print("\n  DIRECTIONAL AND LATERAL")
    a_v = pd.A0_2D / (1 + pd.A0_2D / (math.pi * 0.8 * pd.AR_VT))
    B_VT = math.sqrt(pd.AR_VT * pd.S_VT)       # fin height, from layer 1's areas
    Vv = (pd.S_VT * pd.L_TAIL) / (S * B)
    cn_beta_tail = a_v * 0.90 * Vv
    # Body contribution, standard volume form (Perkins & Hage / Raymer): a fuselage
    # is always destabilising in yaw, by roughly -2 * Vol_body / (S*b) per radian.
    vol_body = pd.L_FUSE * pd.W_FUSE * pd.H_FUSE * 0.62      # 0.62 for a faired body
    cn_beta_fuse = -2.0 * vol_body / (S * B)
    cn_beta = cn_beta_tail + cn_beta_fuse
    print(f"    Cn_beta  tail {cn_beta_tail:+.4f}  fuselage {cn_beta_fuse:+.4f}"
          f"  TOTAL {cn_beta:+.4f} /rad")
    print(f"      {'stable (>0)' if cn_beta > 0 else 'UNSTABLE'};"
          f" 0.05-0.15 /rad is the usual band -> "
          f"{'in band' if 0.05 <= cn_beta <= 0.15 else 'outside band, review V-tail area'}")
    cl_beta_dih = -a_w * math.radians(pd.DIHEDRAL) / 4
    cl_beta_high = -0.0006 * 57.3          # high-wing contribution
    # F-06. A fin above the CG makes a rolling moment in sideslip and this file
    # did not have the term: Cl_beta_v = (z_v/b) * Cy_beta_v. z_v is the fin
    # area centroid above the CG; the CG is taken on the waterline because
    # layer 1 gives x only (ASSUMED, and it is `dyn`'s z-column assumption too).
    z_v = pd.H_FUSE / 2 + 0.40 * B_VT
    cy_beta_v = -a_v * 0.90 * (pd.S_VT / S)
    cl_beta_v = (z_v / B) * cy_beta_v
    cl_beta = cl_beta_dih + cl_beta_high + cl_beta_v
    print(f"    Cl_beta  dihedral {cl_beta_dih:+.4f}  high-wing {cl_beta_high:+.4f}"
          f"  fin {cl_beta_v:+.4f}  TOTAL {cl_beta:+.4f} /rad")
    print(f"      {'stable (<0)' if cl_beta < 0 else 'UNSTABLE'}."
          f"  |Cl_beta/Cn_beta| = {abs(cl_beta/cn_beta):.2f}, and NO VERDICT IS PRINTED")
    print(f"      against it. This file used to publish a 'dutch-roll prone above 1.5'")
    print(f"      gate here, and layer 1 cut the dihedral from 3 to 2 deg BECAUSE of it.")
    print(f"      With the fin term the ratio crosses that gate, so 2 deg fails the same")
    print(f"      heuristic that rejected 3 deg. `dyn` settles it with an eigenvalue")
    print(f"      solution — dutch roll is Level 1 at every one of its 15 conditions,")
    print(f"      worst zeta 0.221 — so the GEOMETRY decision survives and the REASON")
    print(f"      published for it does not. The heuristic was the wrong instrument and")
    print(f"      is withdrawn rather than corrected.")
    return dict(x_np=x_np, x_np_vlm=x_np_vlm, a_w=a_w, a_t=a_t, deps_da=deps,
                deps_da_vlm=DEPS_DA_VLM, eta_t=eta, Vh_eff=Vh, a_v=a_v, Vv_eff=Vv,
                cn_beta=cn_beta, cn_beta_tail=cn_beta_tail, cn_beta_fuse=cn_beta_fuse,
                cl_beta=cl_beta, cl_beta_dih=cl_beta_dih, cl_beta_high=cl_beta_high,
                cl_beta_v=cl_beta_v, cy_beta_v=cy_beta_v, z_v=z_v,
                cg_fwd=CG_FWD, cg_aft=CG_AFT, sm_fwd=x_np - CG_FWD,
                sm_aft=x_np - CG_AFT, sm_aft_vlm=sm_aft_vlm, margins=rows)


# ═══════════════════════════════════════════════════ 6. CONTROL AUTHORITY
def control_report(x_np):
    print()
    print("=" * 76)
    print("6. CONTROL AUTHORITY")
    print("=" * 76)
    a_w = wing_lift_slope()
    # elevator effectiveness: tau for 35% chord flap
    tau = 0.55
    # the tail lift slope and the tail dynamic-pressure ratio are layer 1's, the
    # same two numbers the neutral point is built from — retyped here they went
    # stale the moment the tail changed
    a_t = pd.tail_lift_slope()
    Vh = (pd.S_HT * pd.L_TAIL) / (S * MAC)
    Cm_de = -a_t * pd.ETA_TAIL * Vh * tau
    CMT_TAIL_INCIDENCE = -a_t * pd.ETA_TAIL * Vh * I_TAIL
    print(f"  elevator {pd.FRAC_ELEVATOR_C:.0%} chord, tau {tau}"
          f"  ->  Cm_de {Cm_de:+.4f} /rad ({Cm_de*math.pi/180:+.5f} /deg)")

    print("\n  TRIM — elevator required at the CG extremes, both ends of the speed range")
    print(f"  tail incidence i_t = {math.degrees(I_TAIL):+.1f} deg, set to unload the")
    print("  elevator at the low-speed forward-CG corner. Without it the elevator")
    print("  carries the entire trim load and that corner needs -24.5 deg.")
    worst = []
    for cg_tag, cg in (("fwd CG", CG_FWD), ("aft CG", CG_AFT)):
        # 33.0 was typed here and labelled "cruise". It is V_CMAX, the maximum
        # OPERATING speed, not V_CRUISE — a retyped literal that also
        # carried the wrong name. Same number, correct symbol and correct label.
        for V, vtag in ((vn_diagram()['vs1'] * 1.15, "1.15 Vs"), (V_CMAX, "VCmax")):
            q = 0.5 * pd.RHO_SL * V * V
            CL = MTOW * G0 / (q * S)
            Cm0 = pd.CM0_AIRFOIL
            sm = x_np - cg
            # Cm = Cm0 + CL*(x_cg - x_np) = Cm0 - CL*SM.  The sign was inverted, and
            # the file contradicted itself fifty lines apart: stability_report prints
            # Cm_alpha = -a_w*SM (stable, dCm/dCL < 0) while this used +SM. Corrected,
            # two of the four corners FAIL the gate below instead of passing it.
            Cm = Cm0 - CL * sm + CMT_TAIL_INCIDENCE
            de = -Cm / Cm_de
            ok = abs(math.degrees(de)) < 15
            print(f"    {cg_tag} @ {vtag:<8} V {V:5.1f} m/s  CL {CL:5.2f}"
                  f"  elevator {math.degrees(de):+6.1f} deg"
                  f"   {'OK' if ok else 'EXCEEDS +-15 deg'}")
            if not ok:
                worst.append((cg_tag, vtag, math.degrees(de)))

    print("\n  ROLL — steady rate from aileron")
    tau_a = 0.44
    # F-25: 0.62 was 1 - pd.FRAC_AILERON_B typed out. They agree today and
    # diverge silently the moment layer 1's aileron changes.
    y1, y2 = (1 - pd.FRAC_AILERON_B) * B / 2, 1.0 * B / 2
    Cl_da = (2 * a_w * tau_a * C_ROOT / (S * B)) * (
        (y2 ** 2 / 2 + (TAPER - 1) / (B / 2) * y2 ** 3 / 3)
        - (y1 ** 2 / 2 + (TAPER - 1) / (B / 2) * y1 ** 3 / 3))
    Cl_p = -(a_w + 0.0) / 12 * (1 + 3 * TAPER) / (1 + TAPER)
    for V in (25.0, V_CMAX):
        da = math.radians(20)
        p = -Cl_da * da / Cl_p * (2 * V / B)
        pb2v = -Cl_da * da / Cl_p
        print(f"    V {V:4.1f} m/s, 20 deg aileron -> p {math.degrees(p):5.1f} deg/s,"
              f" pb/2V {pb2v:.3f}"
              f"  ({'meets the 0.07 minimum' if pb2v >= 0.07 else 'BELOW 0.07 — enlarge aileron'})")

    print("\n  RUDDER — crosswind on recovery is not sized here (parachute recovery,")
    print("  so there is no crosswind landing case). Rudder is sized by engine-out")
    print("  yaw, which a single tractor installation does not have, and by spin")
    print("  recovery, which is a flight-test item.")
    # F-19. These six derivatives used to be computed, formatted into print()
    # and lost, which is precisely why every layer-3 module that needed one had
    # to RETYPE it. neutral_point() returns its values and is therefore the one
    # thing downstream can import; so now do both report functions.
    return dict(Cm_de=Cm_de, tau=tau, tau_a=tau_a, a_t=a_t, a_w=a_w, Vh=Vh,
                Cl_da=Cl_da, Cl_p=Cl_p, y1=y1, y2=y2,
                Cm_tail_incidence=CMT_TAIL_INCIDENCE, worst=worst)


# ═══════════════════════════════════════════════ 7. AEROELASTIC (REQUIREMENTS)
def aeroelastic_report(spar):
    print()
    print("=" * 76)
    print("7. AEROELASTICITY — stated as REQUIREMENTS, not as demonstrated margins")
    print("=" * 76)
    d = vn_diagram()
    # F-16. GJ was 0.62 * E_UD * spar["I"] * 0.35 — a BENDING inertia times two
    # guessed factors. I = 2*A_cap*(h/2)^2 knows nothing about the enclosed area
    # of the torsion cell, and the torsional stiffness of a two-cap spar with one
    # web is essentially zero until the skins close the box. `flutter` solves the
    # closed cell properly (Bredt-Batho) and gets 47,282 N.m^2 at the root and a
    # shear-centre offset of 62 mm, against the 0.15*MAC = 77 mm assumed here.
    # Both are CITED from flutter.box_props(0.0) and flutter's shear-centre
    # solution; this file cannot import flutter, because flutter imports it.
    GJ_OLD = 0.62 * E_UD * spar["I"] * 0.35   # the superseded estimate, kept to price it
    GJ = 47281.5                              # N.m^2, flutter.box_props(0.0)["GJ"]
    e_ac = 0.062                              # m, flutter's solved shear-centre offset
    a_w = wing_lift_slope()
    q_div = GJ / ((B / 2) ** 2 * e_ac * a_w * MAC * 0.5)
    v_div = math.sqrt(2 * q_div / pd.RHO_SL)
    v_div_old = math.sqrt(2 * (GJ_OLD / ((B / 2) ** 2 * (0.15 * MAC)
                                         * a_w * MAC * 0.5)) / pd.RHO_SL)
    print(f"  GJ, closed cell (flutter)    {GJ:,.0f} N.m^2   e_ac {e_ac*1000:.0f} mm")
    print(f"     superseded estimate       {GJ_OLD:,.0f} N.m^2 -> V_div {v_div_old:.0f} m/s,")
    print(f"     a factor of {v_div/v_div_old:.1f} out. Both clear the gate below, so nothing")
    print(f"     FAILED — but the number this file used to publish should not be quoted.")
    print(f"  divergence speed V_div       {v_div:6.1f} m/s")
    print(f"  Vd                           {d['vd']:6.1f} m/s"
          f"   -> V_div/Vd {v_div/d['vd']:.2f}"
          f"  ({'meets the 1.2 minimum' if v_div/d['vd'] >= 1.2 else 'BELOW 1.2 — stiffen in torsion'})")
    print("\n  FLUTTER IS NOT COMPUTED HERE, and no number in this file should be read")
    print("  as a flutter margin. A binary bending-torsion estimate on a tapered,")
    print("  store-carrying wing with a boom-mounted tail is not trustworthy. The")
    print("  REQUIREMENT is:")
    print(f"     V_flutter >= 1.2 x Vd = {1.2*d['vd']:.1f} m/s, demonstrated by a proper")
    print("     modal model (measured GVT mass/stiffness) before first flight, and")
    print("     re-checked for each store load-out, since stores move the wing modes.")
    print("  FATIGUE is likewise a requirement, not a result: the catapult delivers one")
    print(f"  {N_LIMIT_POS:.1f} g-class cycle per sortie into the shoe fitting and its")
    print("  backing frame, which is a low-cycle, high-load spectrum that needs a")
    print("  coupon programme rather than a hand calculation.")
    # F-23. This paragraph used to say the same cycle goes "into the same shoe
    # fitting and spar root". It does not. The catapult accelerates along the
    # flight path: it is a LONGITUDINAL inertia case for the shoe, the backing
    # frame and the fuselage, not a wing-root bending case. The wing's launch
    # cycle is the exit rotation, at 1.44 g and not at the limit factor.
    # `flutter` section 10 counts it correctly. The coupon programme in the
    # requirements list at the end of this file still names the spar root, and
    # correctly so — that is a fatigue coupon requirement, not this claim.
    print(f"  The WING's launch cycle is the exit rotation, not the stroke:"
          f" {1.44:.2f} g-class,")
    print(f"  not {N_LIMIT_POS:.2f} g. The spar root's spectrum is the gust and manoeuvre")
    print("  spectrum, and it is counted in the aeroelastic module, not here.")


# ═══════════════════════════════════════════ 8. STORE SEPARATION FROM A CAVITY
def separation(store_m=pd.STORE_MASS, V=None, h=pd.CRUISE_ALT, eject_v=2.5,
               dt=0.001):
    """
    3-DOF (x, z, pitch) release from a semi-recessed bay.

    A recessed store is NOT in free stream at t=0: it sits in a cavity where the
    local dynamic pressure is a fraction of freestream and rises as it emerges.
    Modelling it as a pylon store in clean flow — as the earlier 1-D estimate did
    — overstates the drag separation and understates the time to clear.
    """
    V = V_CRUISE if V is None else V
    rho, _, _ = pd.isa(h)
    A = pd.STORE_FRONTAL
    L = pd.STORE_L
    # F-02. This was 0.18 m — the number layer 1's own store-definition comment
    # names as the discredited assertion the store definition REPLACED, retyped
    # into the file that imports pd. The emergence ramp was 1.76x too long, so
    # local q, drag and the nose-down moment all arrived late.
    depth = pd.RECESS_DEPTH             # m, = STORE_BURY * STORE_H
    t, x, z, vz, vx = 0.0, 0.0, 0.0, eject_v, 0.0
    theta, q_rate = 0.0, 0.0
    # F-10, three defects in four lines, all of them CITED to `cav`, which built
    # the store from an item list and flew it in 6 DOF:
    #  * Iyy was store_m * 0.09**2 — an ASSUMED 90 mm radius of gyration. cav
    #    derives 117 mm from the store's own breakdown: 1.69x the inertia, so
    #    this file over-predicted angular acceleration by that factor for ANY
    #    moment it applied.
    #  * az was G0 - 0.0: the store fell with NO aerodynamic normal force at all.
    #    A body descending at vz into the free stream sees an incidence and makes
    #    a normal force; C_N_alpha = 2.02 /rad on the frontal area (cav).
    #  * the moment was driven by an ASSUMED 40 mm offset between the drag line
    #    and the CG, GROWING with emergence, and this file then published a
    #    sensitivity study on that offset and called measuring it "the largest
    #    uncertainty in this section". It is not: cav sets the offset to exactly
    #    zero and the store still tumbles, because the driver is Cm_alpha of a
    #    finless bluff body whose centre of pressure sits at 7.6% of its length
    #    against a CG at 50.5%. The stated mechanism was also backwards — a
    #    60%-buried store presents its BELLY, so the axial force acts BELOW the
    #    CG, not above it. The offset is kept only as a cavity asymmetry that
    #    DECAYS as the store leaves the recess, which is the physical direction.
    IYY_STORE = 0.0480          # kg.m^2, cav.store_mass_properties() (k = 117 mm)
    CN_ALPHA = 2.0197           # /rad on the frontal area, cav.store_derivatives()
    CM_ALPHA = 0.8670           # /rad, nose-up positive: STATICALLY UNSTABLE
    CM_Q = -0.8812              # /rad, cav's cross-flow damping at a tumble rate
    OFFSET_0 = 0.04             # m, the cavity asymmetry at t = 0, decaying to 0
    Iyy = IYY_STORE
    trace = []
    while t < 0.6:
        emerge = min(1.0, z / depth) if depth > 0 else 1.0
        q_local = 0.5 * rho * V * V * (0.25 + 0.75 * emerge)   # cavity -> freestream
        D = q_local * A * pd.CD_STORE_PYLON
        ax = -D / store_m
        # incidence: the descent rate plus the body's own attitude
        alpha = math.atan2(vz, max(V, 1e-6)) + theta
        # sin(alpha), not alpha: identical below 10 deg and BOUNDED above it. A
        # linear derivative integrated through a tumble is not a model, and this
        # one is only asked whether the motion diverges, not what it does at
        # 200 deg — cav's 6-DOF cross-flow model owns that.
        sa = math.sin(alpha)
        N = q_local * A * CN_ALPHA * sa             # normal force, up-positive
        az = G0 - N / store_m
        # nose-up moment from the unstable Cm_alpha, plus the DECAYING cavity
        # asymmetry, opposed by cross-flow damping.
        M_drive = q_local * A * L * CM_ALPHA * sa + D * OFFSET_0 * (1.0 - emerge)
        M_damp = q_local * A * L * CM_Q * (q_rate * L / (2 * max(V, 1e-6)))
        q_rate += ((M_drive + M_damp) / Iyy) * dt
        theta += q_rate * dt
        vx += ax * dt
        vz += az * dt
        x += vx * dt
        z += vz * dt
        t += dt
        if abs(t - round(t, 2)) < dt / 2 and round(t, 2) in (0.05, 0.1, 0.2, 0.3, 0.5):
            trace.append((round(t, 2), z, -x, math.degrees(theta), vz))
    return trace


def separation_report():
    print()
    print("=" * 76)
    print("8. STORE SEPARATION — from a cavity, not from free stream")
    print("=" * 76)
    print(f"  store {pd.STORE_MASS} kg (the MID load-out, not the 2 kg light one the")
    print(f"  earlier proofs used), released at {V_CRUISE:.2f} m/s and"
          f" {pd.CRUISE_ALT:,.0f} m, 2.5 m/s ejector")
    print(f"\n    {'t s':>6}{'drop m':>9}{'aft m':>9}{'pitch deg':>11}{'vz m/s':>9}")
    for t, z, xa, th, vz in separation(store_m=pd.STORE_MASS):
        print(f"    {t:6.2f}{z:9.3f}{xa:9.3f}{th:11.2f}{vz:9.2f}")
    print("\n  CLEARANCE CHECK")
    tr = separation(store_m=pd.STORE_MASS)
    z01 = [z for t, z, *_ in tr if t == 0.1][0]
    print(f"    at 0.1 s the store is {z01*1000:.0f} mm below the bay and moving down"
          f" at {[v for t,_,_,_,v in tr if t==0.1][0]:.1f} m/s")
    print("    the wing is above the fuselage (high wing), so the store separates AWAY")
    print("    from the lifting surface — the recessed layout helps here, not hinders")
    th03 = [t_ for t_ in tr if t_[0] == 0.3][0][3]
    th05 = [t_ for t_ in tr if t_[0] == 0.5][0][3]
    print(f"\n  THE STORE TUMBLES, AND THAT IS THE REAL RESULT HERE")
    print(f"    The centre of pressure of a finless bluff body sits at 7.6% of its")
    print(f"    length and the CG at 50.5% (cav, from the store's own item list), so")
    print(f"    Cm_alpha is POSITIVE ({0.867:+.3f} /rad) and any incidence the release")
    print(f"    creates grows. The store passes {th03:.0f} deg within 0.3 s and keeps")
    print(f"    rotating past {th05:.0f} deg at 0.5 s. Cross-flow damping does not arrest")
    print(f"    it. An unpowered quad released into a {V_CRUISE:.0f} m/s stream"
          f" tumbles; this is")
    print(f"    physics, not an artefact, and no amount of ejector design prevents it.")
    print(f"    NOTE the earlier version of this file got the right conclusion from the")
    print(f"    WRONG mechanism: it said drag acts ABOVE the CG. A 60%-buried store")
    print(f"    presents its belly, so the axial force acts BELOW the CG. cav sets that")
    print(f"    offset to exactly zero and the store still tumbles.")
    print(f"\n    Two requirements fall out, and neither appears anywhere in the")
    print(f"    published material:")
    print(f"      1. SPOOL-UP. The store's own controller must arrest the tumble. That")
    print(f"         sets a motor spool-up time and a control-authority requirement at")
    print(f"         low airspeed, and it must be demonstrated from a tumbling entry,")
    print(f"         not from a benign drop.")
    print(f"      2. MINIMUM RELEASE ALTITUDE. Recovery consumes height. At the drop")
    print(f"         rates above the store falls ~{[z for t_,z,*_ in tr if t_==0.5][0]:.1f} m in the first half second")
    print(f"         alone; a 2-3 s recovery allowance is 60-120 m before any dive.")
    print(f"         Release at 3,000 m has ample margin — a low-level release does not.")
    print(f"\n    THE SENSITIVITY STUDY THAT USED TO BE HERE IS DELETED, NOT CORRECTED.")
    print(f"    It swept an assumed 40 mm drag-line offset and called measuring it 'the")
    print(f"    cheap test that removes the largest uncertainty in this section'. It")
    print(f"    removes an uncertainty that does not govern: the offset now decays as")
    print(f"    the store leaves the recess and the tumble survives setting it to zero,")
    print(f"    because Cm_alpha drives it. What DOES govern, and is still assumed, is")
    print(f"    the store's mass distribution: this file now carries cav's derived")
    print(f"    Iyy = 0.0480 kg.m^2 (k = 117 mm) in place of an assumed 90 mm radius of")
    print(f"    gyration, and cav's figure rests on an ASSUMED internal breakdown.")
    print(f"    THE CHEAP TEST IS TO WEIGH AND SWING A REAL STORE. That is unchanged")
    print(f"    from the completion ledger's item 1 and it is still the cheapest test")
    print(f"    on the list.")
    print("\n  WHAT THIS STILL DOES NOT MODEL: the carrier's own flow field, cavity")
    print("  acoustics, store-to-store interference on a salvo, and the pitch response")
    print("  to asymmetric ejector force. Those need CFD or a tunnel drop test. The")
    print("  earlier pages called a 1-D drag estimate 'the safety proof'; this is a")
    print("  3-DOF estimate and it is still not a safety proof.")


# ═══════════════════════════════════════════════════════ 9. RECOVERY
def recovery_report():
    print()
    print("=" * 76)
    print("9. RECOVERY — parachute and airbag")
    print("=" * 76)
    m_rec = M_EMPTY + 0.60                 # empty + reserve fuel, stores expended
    print(f"  recovery mass {m_rec:.2f} kg (stores expended, reserve fuel only)")
    for vdesc in (5.0, 6.0, 7.0):
        cd_s = 2 * m_rec * G0 / (pd.RHO_SL * vdesc ** 2)
        d = math.sqrt(4 * cd_s / (math.pi * 0.85))
        print(f"    descent {vdesc:.1f} m/s -> CdS {cd_s:5.2f} m^2"
              f" -> round canopy dia {d:4.2f} m at Cd 0.85")
    v_sel = 6.0
    E = 0.5 * m_rec * v_sel ** 2
    print(f"\n  at {v_sel:.0f} m/s the airbag absorbs {E:,.0f} J")
    for g_lim in (6.0, 10.0, 15.0):
        stroke = v_sel ** 2 / (2 * g_lim * G0)
        F = m_rec * g_lim * G0
        print(f"    limiting to {g_lim:4.1f} g needs {stroke*1000:5.0f} mm stroke,"
              f" reaction {F:6,.0f} N")
    print("\n  OPENING SHOCK — and why 'deploy below 25 m/s' was not a fix")
    CX_UNREEFED = 1.8      # solid flat circular canopy (Knacke); 1.4 is extended-skirt
    cd_s = 2 * m_rec * G0 / (pd.RHO_SL * v_sel ** 2)
    print(f"    The estimate reduces to Cx*(V_deploy/V_descent)^2 — the AIRCRAFT MASS")
    print(f"    CANCELS. That is worth noticing: it means no amount of airframe design")
    print(f"    changes the answer, and a ledger claim built on it cannot fail.")
    for vdep in (25.0, V_CMAX):
        q = 0.5 * pd.RHO_SL * vdep ** 2
        for cx, tag in ((1.4, "extended-skirt"), (CX_UNREEFED, "solid flat circular")):
            F = cx * q * cd_s
            print(f"      deploy {vdep:.0f} m/s, Cx {cx} ({tag:<20}) -> {F/1000:5.1f} kN"
                  f" = {F/(m_rec*G0):5.1f} g")
    print(f"\n    The canopy implied by Cd {0.85} is a solid flat circular, so Cx {CX_UNREEFED},")
    print(f"    not 1.4 — the first version understated its own finding by 29%.")
    # F-12, applied as ONE edit because its two halves pull opposite ways.
    #  (a) the deployment speed is computed at the RECOVERY mass and was then
    #      compared with vn_diagram()['vs1'], the 1 g stall at MTOW. That is an
    #      apples-to-oranges comparison, and correcting it ALONE makes this
    #      file's own case feasible and its (correct) headline wrong.
    #  (b) an opening shock is a LIMIT load event, not an ultimate one: checking
    #      it against N_LIMIT_POS * SF_ULT spends the entire factor of safety on
    #      the load itself. Correcting this ALONE makes the case harder by
    #      sqrt(1.5).
    # Applied together the CONCLUSION is unchanged and the margin is honest.
    n_ult = N_LIMIT_POS * SF_ULT
    v_ok = v_sel * math.sqrt(N_LIMIT_POS / CX_UNREEFED)
    vs_rec = math.sqrt(2 * m_rec * G0 / (pd.RHO_SL * S * CLMAX))
    print(f"\n    Solving for a SAFE full-open deployment speed at the {N_LIMIT_POS:.2f} g LIMIT")
    print(f"    factor (an opening shock is a limit load; the {n_ult:.2f} g ultimate this")
    print(f"    file used to solve against leaves no factor of safety on the event):")
    print(f"      V_deploy = V_descent * sqrt(n_limit/Cx) = {v_ok:.1f} m/s")
    print(f"      stall at the RECOVERY mass {m_rec:.2f} kg is {vs_rec:.1f} m/s"
          f"  (MTOW stall is {vn_diagram()['vs1']:.1f} m/s,")
    print(f"      and comparing against THAT was the second half of the same defect)")
    print(f"      ->  {'FEASIBLE' if v_ok > vs_rec else 'NOT FEASIBLE'}"
          f", by {abs(v_ok-vs_rec):.2f} m/s")
    if v_ok <= vs_rec:
        print(f"    There is NO flyable full-open deployment speed. 'Deploy below 25 m/s'")
        print(f"    restated the failing case as its own remedy. The recovery sequence must")
        print(f"    therefore REEF the canopy — a two-stage or sliding reefing that caps the")
        print(f"    first-stage drag area — and the reefing ratio, the disreef delay and the")
        print(f"    bridle load are design items that do not exist yet.")
    print(f"\n    Neither the bridle nor the airframe pickup is sized anywhere. At"
          f" {CX_UNREEFED*0.5*pd.RHO_SL*625*cd_s/1000:.1f} kN")
    print(f"    that is a primary-structure attachment, not a fitting.")


# ═══════════════════════════════════════════════════════ 10. SELF-CHECK
def selfcheck(verbose=True):
    """
    Internal consistency of THIS file, asserted rather than described.

    House rule 9 of `LAYER3-SPEC.md` requires it and this file did not have one,
    which is the more embarrassing half of F-00: `LAYER3-SPEC.md` names layers 1
    and 2 as the models every layer-3 author is to copy, and neither of them
    obeyed the rule they set. Three layer-3 modules were then found exiting 0
    while truncated, and two of them had written a `selfcheck()` and never called
    it — an unexecuted self-check being the exact shape of a test that cannot
    fail.

    The groups below are chosen from what has actually gone wrong in this file:
    the load path scaling with the load, the spar responding to it (F-29, which
    is asserted here as a permanent regression test), one cap-taper law rather
    than two (F-15), the CG machinery reproducing layer 1's own envelope rather
    than a stale copy of it, the wet-layup allowables not being silently swapped
    back for prepreg ones (F-05, F-13), and the store model reading layer 1's
    recess rather than the depth layer 1 discredited (F-02).
    """
    n = 0

    def ok(cond, msg):
        nonlocal n
        assert cond, "SELFCHECK FAILED (fischer26m_sd): " + msg
        n += 1

    # ── 1. GEOMETRY AND STATE, AS IMPORTED ──────────────────────────────────
    ok(abs(S - pd.S_REF) < 1e-12 and abs(B - pd.B_SPAN) < 1e-12
       and abs(MAC - pd.MAC) < 1e-12,
       "the wing geometry in this file is not layer 1's")
    ok(abs(MTOW - (sum(m for _n, m, _a, _t in pd.MASS_ITEMS)
                   + pd.STORE_MASS_TOTAL)) < 1e-12,
       "MTOW is not the sum of layer 1's own weight statement")
    ok(abs(MTOW - pd.MTOW) < 1e-15,
       "the imported MTOW is not layer 1's MTOW")
    ok(abs((M_EMPTY + pd.FUEL_MASS + pd.STORE_MASS_TOTAL) - MTOW) < 1e-12,
       "empty + fuel + stores != MTOW")
    ok(0.0 < W_MASS_FRAC < 1.0 and abs(W_MASS_FRAC * MTOW
                                       - pd.WING_STRUCT_MASS) < 1e-9,
       "the inertia-relief wing fraction is not layer 1's wing row over MTOW")

    # ── 2. THE V-n ENVELOPE ─────────────────────────────────────────────────
    d = vn_diagram()
    _iv = relief_invariance(1.0)
    ok(abs(_iv["dM"]) < 1e-12,
       "the inertia relief is NOT invariant to mass added to both the wing and "
       f"MTOW: root moment moves {_iv['dM']:+.1e} relative, so cross-check D2's "
       "wing-mass dispute does move the spar and must be settled before it is sized")
    ok(abs(spanwise_loads(N_LIMIT_POS)[3][0]
           - spanwise_loads(N_LIMIT_POS, m_wing=W_MASS_FRAC * MTOW)[3][0]) < 1e-9,
       "the m_wing argument does not default to the value every existing call "
       "used, so adding it moved a published result")
    ok(abs(d["va"] - d["vs1"] * math.sqrt(N_LIMIT_POS)) < 1e-12,
       "Va is not Vs1*sqrt(n_limit)")
    ok(abs(d["vd"] - V_CMAX / 0.9) < 1e-12, "VD does not satisfy UL2.1")
    ok(d["vd"] > d["vcmax"] > d["vc"], "the design speeds are out of order")
    ok(N_LIMIT_POS >= N_LIMIT_MANOEUVRE and N_LIMIT_NEG <= N_LIMIT_NEG_MIN,
       "the adopted limit load factors do not meet the UL5.2 minima")
    ok(abs(gust_n(V_CRUISE, 0.0)[0] - 1.0) < 1e-12,
       "a zero gust does not give 1 g — the gust formula has an offset")
    # R-PD-VC: the design cruise speed must be a speed the aeroplane can hold,
    # and it must be layer 1's derived number rather than a literal typed here.
    ok(abs(V_CRUISE - pd.V_CRUISE_DESIGN) < 1e-15,
       "V_CRUISE has been retyped rather than imported from layer 1")
    ok(V_CRUISE < pd.V_MAX_LEVEL,
       f"the design cruise speed {V_CRUISE:.2f} m/s is at or above the maximum "
       f"level speed {pd.V_MAX_LEVEL:.2f} m/s — the V-n envelope and every gust "
       f"case in this file are being built on a speed the aeroplane cannot fly")
    ok(pd.power_required_level(V_CRUISE) < pd.power_available(pd.CRUISE_ALT),
       "the engine load fraction at Vc is at or above 1.00")
    ok(V_CRUISE_L1 > pd.V_MAX_LEVEL,
       "the 30 m/s this file used to carry is attainable after all, so the "
       "re-issue has no basis")
    # the gust load factor is linear in Vc, so the re-issue MUST have reduced it,
    # and that reduction is a design change this file states rather than absorbs
    ok(gust_n(V_CRUISE, UDE_VC)[0] < gust_n(V_CRUISE_L1, UDE_VC)[0],
       "lowering Vc did not lower the gust load factor, which is linear in Vc")
    ok(N_GUST_VC > N_LIMIT_MANOEUVRE,
       f"the gust at the re-issued Vc gives {N_GUST_VC:.2f} g, at or below the "
       f"UL5.2 manoeuvre minimum of {N_LIMIT_MANOEUVRE:.1f} g — this aeroplane is no "
       f"longer gust-critical and every 'the gust governs' statement in the "
       f"package must be withdrawn, not quietly left standing")
    ok(V_CMAX > V_CRUISE,
       "the maximum operating speed is at or below the design cruise speed")
    # a HEAVIER aeroplane is LESS gust-sensitive: this is the mechanism that
    # takes the limit from 5.95 g at layer 1's mass to the value published here
    ok(gust_n(V_CRUISE, UDE_VC, m=2 * MTOW)[0]
       < gust_n(V_CRUISE, UDE_VC, m=MTOW)[0],
       "gust load factor does not fall with wing loading")
    ok(gust_n(V_CRUISE, UDE_VC, m=pd.MASS_BASELINE_L1)[0] > N_LIMIT_POS,
       "the envelope was not re-issued downward at the re-baselined mass, which "
       "is the one thing the mass growth is guaranteed to do")
    ok(abs(vn_diagram(m=4 * MTOW)["vs1"] / d["vs1"] - 2.0) < 1e-12,
       "stall speed does not scale as sqrt(mass)")

    # ── 3. SPANWISE LOADS ───────────────────────────────────────────────────
    ys, w, sh, mo = spanwise_loads(N_LIMIT_POS)
    ok(ys[0] == 0.0 and abs(ys[-1] - B / 2) < 1e-12, "the stations are not a semi-span")
    ok(mo[0] == max(mo) and sh[0] == max(sh),
       "the bending moment or shear does not peak at the root")
    # the tip must carry essentially nothing. Not exactly zero: the integration
    # is a rectangular sum from the tip inward, so the last station retains one
    # panel's worth of load — 0.2% of root shear at NSTATION = 201, and falling
    # as 1/NSTATION. Asserting exact zero would be asserting a different scheme.
    ok(abs(sh[-1] / sh[0]) < 1.0 / NSTATION and abs(mo[-1] / mo[0]) < 1e-3,
       f"the tip carries {sh[-1]/sh[0]:.4%} of root shear and "
       f"{mo[-1]/mo[0]:.4%} of root moment — more than the discretisation")
    ok(all(a >= b - 1e-9 for a, b in zip(mo, mo[1:])),
       "the bending moment is not monotonic outboard")
    # LINEARITY, which is what makes the load_scale in tip_deflection() exact
    ok(abs(spanwise_loads(2 * N_LIMIT_POS)[3][0] / mo[0] - 2.0) < 1e-9,
       "root moment is not linear in load factor")
    ok(abs(spanwise_loads(N_LIMIT_POS, m=2 * MTOW)[3][0] / mo[0] - 2.0) < 1e-9,
       "root moment is not linear in mass")
    # inertia relief must RELIEVE
    ok(spanwise_loads(N_LIMIT_POS, inertia_relief=False)[3][0] > mo[0],
       "switching inertia relief off did not increase the root moment")
    ok(abs(spanwise_loads(0.0)[3][0]) < 1e-9, "zero g gives a non-zero root moment")

    # ── 4. F-29 — THE SPAR RESPONDS TO THE LOAD IT IS GIVEN ─────────────────
    # This is the regression test for the defect that made every mass change
    # above it a no-op. It is asserted, not printed, so it cannot rot.
    M0 = spanwise_loads(N_LIMIT_POS * SF_ULT)[3][0]
    V0 = spanwise_loads(N_LIMIT_POS * SF_ULT)[2][0]
    a_base = spar_size(M0, V0, C_ROOT)
    ok(abs(a_base["load_ratio"] - 1.0) < 1e-9,
       "the design case does not have a unit load ratio, so spar_size() and "
       "spanwise_loads() disagree about what the design load is")
    prev = 0.0
    for f in (1.0, 1.19, 1.5, 2.0, 3.0):
        a = spar_size(M0 * f, V0 * f, C_ROOT)["A_cap"]
        ok(a > prev, f"A_cap did not grow between {prev*1e6:.2f} and {a*1e6:.2f} mm^2 "
                     f"at {f:.2f}x the root moment — F-29 has regressed and every "
                     "mass change above this function is being silently swallowed")
        prev = a
    ok(spar_size(M0 * 1.19, V0 * 1.19, C_ROOT)["A_cap"] / a_base["A_cap"] > 1.10,
       "a 19% heavier aeroplane does not get a materially bigger spar")
    # and it must respond to MASS by the same amount, through the other route
    a_heavy = spar_size(*[spanwise_loads(N_LIMIT_POS * SF_ULT, m=1.19 * MTOW)[i][0]
                          for i in (3, 2)], C_ROOT, m=1.19 * MTOW)["A_cap"]
    ok(a_heavy > a_base["A_cap"],
       "sizing at a heavier mass does not give a bigger spar")
    ok(abs(a_heavy / spar_size(M0 * 1.19, V0 * 1.19, C_ROOT)["A_cap"] - 1) < 0.02,
       "the mass route and the load route disagree about the same 19% growth")

    # ── 5. SPAR SIZING, CRITERIA AND LIMITING CASES ─────────────────────────
    r = a_base
    ok(r["A_cap"] == max(r["A_str"], r["A_stiff"], r["A_crip"]),
       "the adopted cap is not the largest of the three criteria")
    ok(r["driver"] in ("strength", "stiffness", "crippling"), "unknown driver")
    ok(abs(r["A_str"] - M0 / (SIG_C_UD * r["h"])) < 1e-15,
       "the strength area is not M/(sigma*h)")
    ok(r["t_web"] >= max(r["t_web_shear"], r["t_web_min"], r["t_web_buckle"]),
       "the adopted web is thinner than one of its own criteria")
    ok(abs(r["t_web"] / MIN_PLY - round(r["t_web"] / MIN_PLY)) < 1e-9,
       "the web is not a whole number of plies")
    ok(r["tau_cr"] > r["tau_applied"], "the web buckles below the applied shear")
    ok(abs(r["I"] - 2 * r["A_cap"] * (r["h"] / 2) ** 2) < 1e-18,
       "the section inertia is not that of two caps at spacing h")
    # BOTH the strength and the stiffness area are linear in the applied load —
    # sigma = M/(A h) and delta ~ M/(E A h^2) — so their RATIO is invariant and
    # the driver cannot flip with load alone. That is worth asserting, because
    # the cross-audit's own table showed the driver flipping to strength at
    # about 1.5x, and it only appeared to do so BECAUSE the stiffness branch was
    # frozen at the module MTOW (F-29). With the branch responding, stiffness
    # governs at every load on this wing, and what would change that is a
    # different deflection limit or a different allowable, not more load.
    r7 = spar_size(M0 * 7, V0 * 7, C_ROOT)
    ok(abs(r7["A_str"] / r["A_str"] - 7.0) < 1e-9,
       "the strength area is not linear in the applied moment")
    ok(abs(r7["A_stiff"] / r["A_stiff"] - 7.0) < 1e-6,
       "the stiffness area is not linear in the applied moment")
    ok(abs((r7["A_str"] / r7["A_stiff"]) / (r["A_str"] / r["A_stiff"]) - 1.0) < 1e-6,
       "the strength/stiffness ratio moved with load, which a linear beam "
       "cannot do — one of the two branches is not seeing the load")
    # a trivial load must fall through to the crippling floor
    ok(spar_size(M0 * 1e-4, V0 * 1e-4, C_ROOT)["driver"] == "crippling",
       "crippling never governs, at any load — the floor is not a floor")
    # deflection: monotone in cap area, and zero-stiff at zero load
    ok(tip_deflection(2 * r["A_cap"]) < tip_deflection(r["A_cap"]),
       "a bigger cap does not deflect less")
    ok(abs(tip_deflection(r["A_cap"], load_scale=0.0)) < 1e-15,
       "zero load gives a non-zero tip deflection")
    ok(abs(tip_deflection(r["A_cap"], load_scale=2.0)
           / tip_deflection(r["A_cap"]) - 2.0) < 1e-9,
       "tip deflection is not linear in the load scale, so the ratio spar_size() "
       "feeds the stiffness branch is not exact")

    # ── 6. F-15 — ONE CAP-TAPER LAW, NOT TWO ────────────────────────────────
    d_tip = tip_deflection(r["A_cap"])
    d_rep, _root = deflection()
    lim = DEFL_LIMIT * (B / 2)
    ok(abs(d_rep / d_tip - 1) < 1e-9,
       f"the deflection this file SIZES to ({d_tip*1000:.2f} mm) and the one it "
       f"REPORTS ({d_rep*1000:.2f} mm) disagree — F-15, two cap-taper floors")
    ok(abs(d_tip / lim - 1) < 1e-6,
       "the sizing bisection did not converge onto its own deflection limit")
    # and the circularity that F-30 turns on must remain TRUE, because the
    # honesty of the published paragraph depends on it
    ok(abs(tip_deflection(spar_size(M0, V0, C_ROOT)["A_cap"]) - lim) < 1e-6,
       "tip_deflection() at the adopted cap is no longer the sizing target read "
       "back, so the F-30 paragraph in spar_report() is now wrong")

    # ── 7. MATERIAL ALLOWABLES — WET LAYUP, NOT PREPREG ─────────────────────
    ok(MIN_PLY == MIN_PLY_WET,
       "MIN_PLY is not the wet-laid ply — F-05, the prepreg binding is back")
    ok(abs(MIN_PLY - 0.30e-3) < 1e-12, "the wet-laid ply is not 0.30 mm")
    ok(SIG_BRG_WET < 350e6,
       "the bearing allowable is back at the unscaled prepreg figure — F-13")
    ok(SIG_T_UD > SIG_C_UD > TAU_WEB,
       "the allowables are not ordered tension > compression > shear")
    ok(E_UD > E_WEB, "a +-45 web is stiffer in-plane than UD in the fibre direction")

    # ── 8. STABILITY: THE CG MACHINERY REPRODUCES LAYER 1's ENVELOPE ────────
    fwd, aft = _cg_envelope()
    ok(abs(fwd - CG_FWD) < 1e-15 and abs(aft - CG_AFT) < 1e-15,
       "the CG envelope is not reproducible from layer 1's statement")
    ok(fwd < aft, "the CG envelope is inverted")
    ok(0.0 < fwd and aft < 1.0, "the CG envelope is off the chord")
    # recompute layer 1's own published envelope by a THIRD route and require
    # the same pair, so a change in layer 1 cannot leave this file stale
    import io as _io
    import contextlib as _cl
    _b = _io.StringIO()
    with _cl.redirect_stdout(_b):
        _mt, _cg, l1_min, l1_max = pd.wb_report()
    ok(abs(l1_min - CG_FWD) < 1e-12 and abs(l1_max - CG_AFT) < 1e-12,
       f"layer 1 publishes {l1_min:.4f}-{l1_max:.4f} MAC and this file computes "
       f"{CG_FWD:.4f}-{CG_AFT:.4f} from the same statement")
    ok(abs(_mt - MTOW) < 1e-9, "layer 1's published MTOW is not this file's MTOW")

    x_np, a_w, a_t, deps, eta_t, Vh = neutral_point()
    ok(0.0 < x_np < 1.0, "the neutral point is off the chord")
    ok(neutral_point(DEPS_DA_VLM)[0] < x_np,
       "a LARGER downwash gradient must move the neutral point FORWARD")
    ok(abs(neutral_point(0.0)[0] - neutral_point(deps)[0]) > 1e-6,
       "the neutral point does not depend on the downwash gradient at all")
    ok(a_w > 0 and a_t > 0 and 0.0 < eta_t <= 1.0,
       "a lift slope or the tail efficiency is unphysical")
    ok(abs(Vh - pd.VH_EFF) < 1e-9,
       f"the tail volume used for the neutral point is not the EFFECTIVE one, so "
       f"the {pd.WING_X_SHIFT*1000:.0f} mm wing shift has not reached the "
       f"stability calculation")
    # R-PD-CG: the closure, gated here and solved in layer 1. Both ends of the
    # published neutral-point band must clear the gate — that is what the wing
    # station was reopened for, and it is the difference between a closure and
    # a knife edge.
    ok(x_np - CG_AFT >= SM_GATE_LO,
       f"the aft static margin is {x_np-CG_AFT:.2%} on the handbook downwash, "
       f"against this file's own {SM_GATE_LO:.0%} gate")
    ok(neutral_point(DEPS_DA_VLM)[0] - CG_AFT >= SM_GATE_LO,
       f"the aft static margin is {neutral_point(DEPS_DA_VLM)[0]-CG_AFT:.2%} on "
       f"cav's vortex-lattice downwash, against this file's own {SM_GATE_LO:.0%} "
       f"gate — the closure is back on one end of the band only")
    ok(x_np - CG_FWD <= SM_GATE_HI,
       f"the forward static margin is {x_np-CG_FWD:.2%}, above the {SM_GATE_HI:.0%} "
       f"verdict band: the wing has been moved aft further than the elevator can "
       f"trim for")
    ok(pd.WING_X_SHIFT >= pd.wing_shift_to_close(deps_da=DEPS_DA_VLM) - 1e-12,
       "layer 1's adopted wing station is short of what its own bisection says "
       "the gate needs on cav's downwash")
    _b = _io.StringIO()
    with _cl.redirect_stdout(_b):
        stab = stability_report()
        ctrl = control_report(stab["x_np"])
    ok(abs(stab["sm_aft"] - (x_np - CG_AFT)) < 1e-12,
       "the published aft static margin is not NP minus the aft CG limit")
    ok(stab["sm_fwd"] > stab["sm_aft"], "the static margin is not worst aft")
    ok(abs(stab["cl_beta"] - (stab["cl_beta_dih"] + stab["cl_beta_high"]
                              + stab["cl_beta_v"])) < 1e-12,
       "Cl_beta is not the sum of its own three terms — F-06, the fin term")
    ok(stab["cl_beta_v"] < 0.0 and stab["cl_beta"] < 0.0,
       "the fin term or the total Cl_beta has the wrong sign")
    ok(stab["cn_beta"] > 0.0, "the aircraft is directionally unstable")
    ok(abs(ctrl["y1"] - (1 - pd.FRAC_AILERON_B) * B / 2) < 1e-12,
       "the aileron inboard station is not layer 1's span fraction — F-25")
    ok(ctrl["Cm_de"] < 0.0 and ctrl["Cl_da"] > 0.0 and ctrl["Cl_p"] < 0.0,
       "a control derivative has the wrong sign")
    # the wing station moved aft to close the CG envelope, which moves the
    # FORWARD limit forward and makes the low-speed forward-CG trim corner
    # harder. It has to stay inside the elevator, or the closure has been bought
    # with authority the aeroplane does not have.
    ok(not ctrl["worst"],
       "the CG closure has pushed a trim corner outside the elevator: "
       + "; ".join(f"{a} @ {b} needs {c:+.1f} deg" for a, b, c in ctrl["worst"]))

    # ── 9. SEPARATION AND RECOVERY — LIMITING CASES ─────────────────────────
    tr = separation(store_m=pd.STORE_MASS)
    ok(len(tr) >= 3, "the separation trace is empty")
    ok(all(b[1] > a[1] for a, b in zip(tr, tr[1:])),
       "the released store does not fall monotonically")
    ok(all(b[2] >= a[2] - 1e-9 for a, b in zip(tr, tr[1:])),
       "the released store moves FORWARD relative to the aircraft")
    ok(abs(tr[-1][3]) > 30.0,
       "the store does not diverge in pitch, which is this section's whole result")
    # the recess depth must be layer 1's, not the 0.18 m layer 1 discredited
    ok(abs(pd.RECESS_DEPTH - pd.STORE_BURY * pd.STORE_H) < 1e-12
       and pd.RECESS_DEPTH < 0.18,
       "the separation model is back on the discredited 0.18 m recess — F-02")
    # a store ejected harder must be lower at every sample
    tr_soft = separation(store_m=pd.STORE_MASS, eject_v=0.5)
    ok(all(b[1] > a[1] for a, b in zip(tr_soft, tr)),
       "a stronger ejector does not put the store lower")
    # recovery: the opening shock is mass-independent, which is the finding
    m_rec = M_EMPTY + 0.60
    ok(m_rec < MTOW, "the recovery mass is not below MTOW")
    cds = lambda mm: 2 * mm * G0 / (pd.RHO_SL * 6.0 ** 2)
    ok(abs((1.8 * 0.5 * pd.RHO_SL * V_CMAX ** 2 * cds(m_rec)) / (m_rec * G0)
           - (1.8 * 0.5 * pd.RHO_SL * V_CMAX ** 2 * cds(2 * m_rec)) / (2 * m_rec * G0))
       < 1e-9,
       "the opening-shock g is not independent of aircraft mass, so the section's "
       "central finding — that no airframe change can fix it — is wrong")

    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    envelope_report()
    M_ult, V_ult = loads_report()
    spar = spar_report(M_ult, V_ult)
    joint_report(M_ult, V_ult)
    stab = stability_report()
    ctrl = control_report(stab["x_np"])
    aeroelastic_report(spar)
    separation_report()
    recovery_report()
    selfcheck()
    print()
    print("=" * 76)
    print("WHAT REMAINS BEFORE A SHOP CAN CUT PARTS")
    print("=" * 76)
    for x in ("supplier B-basis allowables substituted for the typical values used here",
              "ply-by-ply layup schedules and a laminate analysis, not equivalent-area caps",
              "flutter demonstrated on a modal model, per load-out",
              "fatigue coupon programme for the shoe fitting and spar root",
              "CFD or a tunnel drop test for separation and cavity acoustics",
              "engine cooling airflow, fuel head under g, vibration isolation",
              "drawings with GD&T, BOM, tooling, assembly sequence, inspection, ATP"):
        print(f"  - {x}")
    print()
    print("=" * 76)
    print("WHAT THIS RE-BASELINE DOES NOT CLOSE")
    print("=" * 76)
    r = spar_size(M_ult, V_ult, C_ROOT)
    for x in (
        "THE MASS SPIRAL IS NOT CONVERGED. spar_size() now responds to the load it",
        "  is given (F-29): at {:.2f} kg it sizes {:.1f} mm^2 of cap where the same"
        .format(MTOW, r["A_cap"] * 1e6),
        "  function returned 90.4 mm^2 for ANY load before. `lam` built the wing",
        "  mass layer 1 now carries against the OLD cap, so a heavier cap makes the",
        "  wing heavier again — one turn of the spiral is about 3%. Re-run `lam` at",
        "  this cap area and re-close it. Nobody has.",
        "THE AFT STATIC MARGIN NOW CLOSES ON BOTH DOWNWASH MODELS — {:+.2%} on the"
        .format(neutral_point()[0] - CG_AFT),
        "  handbook gradient and {:+.2%} on `cav`'s vortex lattice, against this"
        .format(neutral_point(DEPS_DA_VLM)[0] - CG_AFT),
        "  file's own {:.0%} gate — but the {:.1f} points of MAC BETWEEN the two"
        .format(SM_GATE_LO,
                (neutral_point()[0] - neutral_point(DEPS_DA_VLM)[0]) * 100),
        "  neutral points is still decided by an ASSUMED tail height, and the",
        "  closure is sized on the pessimistic end because of it. Fix the height on",
        "  the loft and re-run cav's VLM before this is called settled.",
        "AND THE CG BUDGET IS SPENT. {:.3f} kg of further growth at the recovery"
        .format(pd.aft_mass_slack(pd._REC[1], DEPS_DA_VLM)),
        "  pack, or {:.3f} kg at the empennage, takes the aft margin back through"
        .format(pd.aft_mass_slack(pd.X_TAIL_QC - 0.05, DEPS_DA_VLM)),
        "  the gate. `rec` reads layer 1's composite recovery arm back out of the",
        "  weight statement, and that arm moved when the converged masses went in,",
        "  so one more turn of that loop is due and it has not been taken.",
        "ONE PREDICTED TIP DEFLECTION, with skins and webs, per R-MFG-ATP-1. Until",
        "  it exists the static proof test records deflection rather than judging it,",
        "  which means the wing's stiffness is not verified before first flight.",
        "THE V-n ENVELOPE AND THE LAUNCHER AT THE NEW MASS. The gust limit falls",
        "  from 5.95 to {:.2f} g as the wing loading rises; the catapult energy and"
        .format(N_LIMIT_POS),
        "  exit speed rise with it, past what the launcher in section 4 is sized for.",
        "THE SEPARATION MODEL still rests on an ASSUMED store mass distribution.",
        "  Weighing and swinging a real store is still the cheapest test on the list.",
    ):
        print(f"  - {x}" if not x.startswith(" ") else f"   {x}")


if __name__ == "__main__":
    main()
