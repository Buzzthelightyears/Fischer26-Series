#!/usr/bin/env python3
"""
Fischer 26-M — PROPELLER MAP AND PARTIAL-LOAD FUEL MAP
=====================================================

The third layer, and the one that removes the two largest uncertainties in the
whole package. Layer 1 (`fischer26m_pd.py`) originally carried a flat propeller
efficiency and a partial-load BSFC, both marked ASSUMED in its own assumptions
list, and every published range, radius, endurance and climb figure rested on
the pair. Layer 1 has since adopted this module's answers and keeps its own as
the conservative end of a band; both ends are imported here by name rather than
retyped, so the ladder in section 8 compares the file with layer 1 rather than
with itself. This file replaces the pair with computed models and re-runs layer
1's own performance arithmetic on them.

THE HEADLINE, AT THE RE-BASELINED MASS
--------------------------------------
Layers 1 and 2 have been re-baselined from the old MTOW to a heavier one, and
the alternator that nobody used to charge is now charged to the crankshaft.

THIS SECTION USED TO SAY THE DESIGN CRUISE SPEED NO LONGER EXISTED. It did not,
when this module was written and layer 2 carried a hand-typed cruise speed. Layer 1
has since stopped publishing a cruise speed and started DERIVING it as 0.9 Vh
at the mass that exists (`pd.V_CRUISE_DESIGN`), layer 2 imports that, and this
module's own searched best-range speed lands within a fraction of a per cent of
it. The requirement moved to the aeroplane; the propulsion did not move at all.
R-PROP-5 and UF-10 now print CLOSED, and they print it because the level-flight
solve says so on each run, not because this paragraph was rewritten.

WHAT THIS MODULE STILL FINDS, AND NEITHER OF THEM IS TUNED AWAY:

* THE LAUNCH THRUST GATE DOES NOT CLOSE, and this revision does not close it.
  No propeller in the trade meets layer 1's static T/W gate; the adopted one is
  roughly half of it. Section 2 and R-PROP-3 carry the number, the reason (a
  fixed-pitch cruise propeller is deeply stalled at J = 0, so layer 1's figure
  of merit of 0.65 is far too generous) and the climb-gradient gate that is the
  physically defensible replacement — which layer 1 has adopted, while leaving
  the 0.65 in `prop_match()`. The gate failure is REAL and it is published as a
  failure.
* THE CEILING, NOT THE CRUISE SPEED, IS NOW THE BINDING MARGIN. The service
  ceiling sits a few tens of metres above the cruise altitude on a standard
  day, and no hot-and-high case is run anywhere in this package. That is the
  corner this module would fail next, and it is stated rather than analysed
  because analysing it needs an atmosphere case nobody has agreed.

Every figure in the paragraphs above is computed in this file; none of them is
typed. Where a mission does not close it reports why and returns no radius — a
zero radius is not a small number, it is a statement that the aeroplane cannot
fly the leg, and the arithmetic downstream of it is guarded accordingly.

WHAT THIS IS
------------
* A blade-element momentum (BEMT) propeller code written from scratch: Prandtl
  tip AND hub loss, induced swirl, a stalling Reynolds-corrected 2-D section,
  and a Glauert/Buhl branch for the annuli where the momentum streamtube stops
  being single-valued. It designs the blade (Betz/Adkins-Liebeck minimum
  induced loss), rounds it to a practical constant-pitch prop, and produces
  C_T, C_P and eta against advance ratio for a family of pitch settings.
* A drive-ratio trade: direct drive against a belt reduction, decided on
  computed cruise efficiency, static thrust, tip Mach and the mass the gearbox
  costs — not on preference.
* A prop/engine equilibrium solve: a torque curve of the right SHAPE for a
  small two-stroke, intersected with the propeller's absorbed power, at cruise,
  climb and launch.
* A Willans-line partial-load fuel model anchored on the manufacturer's
  published full-load figure, giving BSFC as a function of load and rpm.
* Range, endurance and radius recomputed BY CALLING layer 1's drag polar and
  atmosphere, with best-range and best-endurance speeds found by SEARCH rather
  than assumed to sit at the classical L/D points.
* A sensitivity table over the credible bands of eta_prop and BSFC, which is
  the honest form of the answer: it shows exactly what the two assumptions were
  worth and how much of the published radius band was ever real.

WHAT THIS IS NOT
----------------
Not a measured propeller. BEMT with a 2-D section model is a design tool, not a
test: it is good to a few percent in efficiency near the design advance ratio
and poor at the static point, where the annulus-independence assumption that
underpins momentum theory is at its weakest. Static thrust here is quoted with
its caveat and its expected sign of error, not as a number to launch on. Not a
dyno map either — the Willans line has the right physics and an anchored
constant, but the shape between anchor and idle is a model. The engine torque
curve SHAPE is assumed pending a dyno run; only its two anchor conditions are
from the manufacturer. Neither the propeller nor the engine has been run.

METHOD AND SOURCES
------------------
* BEMT: Glauert's blade-element momentum formulation with Prandtl tip and hub
  loss factors; solved in induced-velocity form (u_a, u_t) rather than
  induction-factor form so the equations remain well posed at V = 0.
* Blade design: Betz minimum-induced-loss condition in the Adkins & Liebeck
  (1983, J. Propulsion 1(5)) formulation, then converted to a constant
  geometric pitch fitted at 0.75 R, which is what gets manufactured.
* Section: Clark-Y. Reference 2-D characteristics from NACA TR-502 (Silverstein,
  full-scale tunnel) with a Reynolds correction and a Viterna-style flat-plate
  post-stall extension. Cited inline at the point of use.
* High-inflow branch: Buhl (2005, NREL/TP-500-36834) empirical relation.
* Engine: Orbital 50 cc HFE, manufacturer-published anchors imported from
  layer 1. Torque-curve shape derived from two stated conditions, not typed.
* Fuel: Willans line (fmep/imep decomposition), standard in engine texts
  (Heywood, *Internal Combustion Engine Fundamentals*, ch. 2 and 13).

Everything geometric, aerodynamic and mass-related is imported from layer 1 or
layer 2. No number that exists upstream is retyped here.
"""
import math

import fischer26m_pd as pd
import fischer26m_sd as sd

# ─────────────────────────────────────────────────────────────── constants
G0 = pd.G0
MTOW = sd.MTOW                    # kg, layer 2's recomputed mid load-out mass
S_REF = pd.S_REF
RHO_CR, T_CR, MU_CR = pd.RHO_CR, pd.T_CR, pd.MU_CR
V_CRUISE = sd.V_CRUISE            # m/s, design cruise, defined in layer 2
CRUISE_ALT = pd.CRUISE_ALT
GAMMA_AIR, R_AIR = pd.GAMMA, pd.R_AIR


def sound_speed(T):
    return math.sqrt(GAMMA_AIR * R_AIR * T)


# ───────────────────────────────────────── 1. what the propeller has to do
# The duty cycle is set entirely by layer 1's drag polar and layer 2's mass.
# Nothing here is chosen; it is read off the aircraft.

def thrust_required(V, h, m=MTOW, stores=True):
    """Level-flight thrust (N) and thrust power (W) from layer 1's polar."""
    rho, _, mu = pd.isa(h)
    CD0, k, _, _ = pd.drag_polar(V, rho, mu, stores=stores)
    q = 0.5 * rho * V * V
    CL = m * G0 / (q * S_REF)
    CD = CD0 + k * CL * CL
    T = q * S_REF * CD
    return T, T * V, CL, CL / CD


# Installation limits. The 26-M is catapult-launched from a trolley, so there is
# no undercarriage ground-clearance case; the binding geometric limit is tip
# clearance to the launch rail and the nose bay length.
D_MAX_INSTALL = 0.90      # m — ASSUMED launcher/nose clearance limit
# Noise and compressibility gates. A thin propeller section tolerates a helical
# tip Mach up to about 0.8 before wave drag becomes visible (Raymer ch. 13
# propeller sizing guidance); take 0.75 as the design gate. Radiated noise of a
# light propeller climbs very steeply with tip speed; 200 m/s is the customary
# upper bound for an aircraft meant to be quiet, so it is used as the gate here.
M_TIP_GATE = 0.75
V_TIP_GATE = 200.0        # m/s
TW_LAUNCH_GATE = 0.30     # layer 1's stated catapult gate, T/W at launch

# Belt reduction penalties. A toothed (HTD/GT) belt drive on this power runs at
# about 97% and costs roughly half a kilogram installed once the pulleys, the
# jackshaft, its bearings and the housing are counted.
BELT_ETA = 0.97           # ASSUMED — typical toothed-belt drive efficiency
BELT_MASS = 0.55          # kg, ASSUMED installed mass penalty — at a fixed
                          # MTOW this displaces fuel one for one


# ─────────────────────────────────────── 2. section aerodynamics (Clark-Y)
# Clark-Y is the reference section for wooden and moulded propellers of this
# size: flat lower surface, well documented, and the section for which the
# oldest and most complete full-scale propeller data exists.
#
# Reference 2-D characteristics, NACA TR-502 (Silverstein, 1934, NACA full-scale
# tunnel, Clark-Y, Re = 3.4e6): lift-curve slope 0.0967 per degree, C_l,max 1.29,
# zero-lift angle -5.0 deg, minimum section drag 0.0090 near C_l = 0.30.
CY_RE_REF = 3.4e6
CY_A0_DEG = 0.0967        # per degree, NACA TR-502
CY_CLMAX_REF = 1.29       # at Re_ref, NACA TR-502
CY_ALPHA_L0 = math.radians(-5.0)
CY_CD_MIN_REF = 0.0090    # at Re_ref, NACA TR-502
CY_CL_CDMIN = 0.30        # C_l at which cd_min occurs
CY_K_CD = 0.015           # drag polar curvature, fitted to TR-502 cd at Cl 1.0
CY_K4_CD = 0.025          # quartic term — the drag knee approaching separation

# Reynolds corrections. Above the critical Reynolds number the profile drag
# follows the turbulent flat-plate exponent; below it a laminar separation
# bubble forms and drag rises much faster. The break and the low-Re exponent are
# taken from the shape of the UIUC low-Reynolds-number airfoil and propeller
# data (Selig et al.) and are ASSUMED here rather than fitted to a specific set.
CY_RE_CRIT = 2.0e5
CY_CD_EXP_HIGH = 0.20     # cd ~ Re^-0.20 above Re_crit (turbulent flat plate)
CY_CD_EXP_LOW = 0.60      # cd ~ Re^-0.60 below Re_crit (bubble drag rise)
CY_CLMAX_RE_SLOPE = 0.15  # C_l,max lost per decade of Reynolds below Re_ref


def section_clmax(Re):
    """C_l,max degraded from the TR-502 reference by Reynolds number."""
    Re = max(Re, 1.0e3)
    return max(0.45, CY_CLMAX_REF - CY_CLMAX_RE_SLOPE * math.log10(CY_RE_REF / Re))


def section_cdmin(Re):
    """Minimum section drag at Reynolds number Re."""
    Re = max(Re, 1.0e3)
    cd = CY_CD_MIN_REF * (CY_RE_REF / max(Re, CY_RE_CRIT)) ** CY_CD_EXP_HIGH
    if Re < CY_RE_CRIT:
        cd *= (CY_RE_CRIT / Re) ** CY_CD_EXP_LOW
    return cd


def section_lift_slope(Re):
    """2-D lift-curve slope per radian, mildly Reynolds-degraded."""
    a = math.degrees(1.0) * CY_A0_DEG        # per rad at Re_ref
    if Re < CY_RE_CRIT:
        a *= max(0.75, 1.0 - 0.10 * math.log10(CY_RE_CRIT / max(Re, 1.0e3)))
    return a


INVISCID = [False]        # selfcheck switch: zero the section drag to recover
                          # the actuator-disc limit exactly


def section(alpha, Re):
    """
    2-D Clark-Y lift and drag at angle of attack alpha (rad) and Reynolds Re.

    Attached-flow linear range from TR-502, blended over BLEND_DEG degrees into
    a flat-plate post-stall model (Viterna-style: c_n = 2 sin a, so
    c_l = 2 sin a cos a and c_d = 2 sin^2 a plus the skin friction). The blend
    matters: at the static and launch points the inboard third of the blade is
    stalled and a code without a post-stall branch will report nonsense there.
    """
    a0 = section_lift_slope(Re)
    clmax = section_clmax(Re)
    cdmin = section_cdmin(Re)

    def attached(al):
        cl = a0 * (al - CY_ALPHA_L0)
        cl = max(-clmax, min(clmax, cl))
        if INVISCID[0]:
            return cl, 0.0
        d = cl - CY_CL_CDMIN
        return cl, cdmin + CY_K_CD * d * d + CY_K4_CD * d ** 4

    def plate(al):
        s, c = math.sin(al), math.cos(al)
        return 2.0 * s * c, cdmin + 2.0 * s * s

    if INVISCID[0]:
        cdmin = 0.0
    a_stall_p = CY_ALPHA_L0 + clmax / a0
    a_stall_n = CY_ALPHA_L0 - clmax / a0
    blend = math.radians(6.0)
    if a_stall_n <= alpha <= a_stall_p:
        return attached(alpha)
    if alpha > a_stall_p:
        t = min(1.0, (alpha - a_stall_p) / blend)
    else:
        t = min(1.0, (a_stall_n - alpha) / blend)
    cla, cda = attached(alpha)
    clp, cdp = plate(alpha)
    w = t * t * (3 - 2 * t)                      # smoothstep, C1-continuous
    return (1 - w) * cla + w * clp, (1 - w) * cda + w * cdp


def section_report():
    print("=" * 88)
    print("1. SECTION AERODYNAMICS — Clark-Y, NACA TR-502 reference, Re-corrected")
    print("=" * 88)
    print(f"  reference data  NACA TR-502 (Silverstein, full-scale tunnel), Re "
          f"{CY_RE_REF:.1e}")
    print(f"    a0 {CY_A0_DEG:.4f} /deg ({section_lift_slope(CY_RE_REF):.3f} /rad)"
          f"   Cl_max {CY_CLMAX_REF:.2f}   alpha_L0 {math.degrees(CY_ALPHA_L0):.1f} deg"
          f"   cd_min {CY_CD_MIN_REF:.4f}")
    print(f"\n  Reynolds corrections (break at Re {CY_RE_CRIT:.1e}):")
    print(f"    {'Re':>10}{'cd_min':>10}{'Cl_max':>9}{'a0 /rad':>10}"
          f"{'(L/D)_max':>11}{'at Cl':>8}")
    for Re in (5.0e4, 1.0e5, 2.0e5, 3.0e5, 5.0e5, 1.0e6, CY_RE_REF):
        best = max(((section(math.radians(al / 4.0), Re), al / 4.0)
                    for al in range(-20, 60)),
                   key=lambda t: t[0][0] / t[0][1] if t[0][1] > 0 else -1e9)
        (cl_b, cd_b), _ = best
        print(f"    {Re:10.1e}{section_cdmin(Re):10.4f}{section_clmax(Re):9.2f}"
              f"{section_lift_slope(Re):10.3f}{cl_b/cd_b:11.1f}{cl_b:8.2f}")
    print("\n  Post-stall: smoothstep blend over 6 deg into a flat-plate model")
    print("  (c_n = 2 sin a). Needed — at the static point the inboard third of")
    print("  the blade is stalled and an attached-only polar reports nonsense.")


# ────────────────────────────────── 3. blade design — Betz minimum induced loss
# The blade is not drawn by eye. It is designed by the Betz condition (constant
# displacement velocity down the wake) in the Adkins & Liebeck (1983) form, which
# gives the chord and twist that minimise induced loss for a required thrust at a
# stated flight condition, and then converted to a CONSTANT GEOMETRIC PITCH,
# because that is what a moulded fixed-pitch propeller actually is. The
# difference between the two twists is reported, not hidden.
NSEC = 24                 # blade stations
R_HUB_FRAC = 0.15         # spinner + root fairing, fraction of tip radius
def alpha_for_cl(cl, Re):
    """Section incidence that produces cl at this Reynolds number."""
    return CY_ALPHA_L0 + cl / section_lift_slope(Re)


def _prandtl(B, r, R, r_hub, sphi):
    """Prandtl tip AND hub loss. Both, not just the tip."""
    s = max(abs(sphi), 1e-4)
    ft = 0.5 * B * (R - r) / (r * s)
    fh = 0.5 * B * (r - r_hub) / (r_hub * s)
    Ft = (2.0 / math.pi) * math.acos(min(1.0, math.exp(-max(ft, 0.0))))
    Fh = (2.0 / math.pi) * math.acos(min(1.0, math.exp(-max(fh, 0.0))))
    return max(Ft * Fh, 1e-4)


def design_blade(D, B, n_rps, V, rho, mu, T_req, cl_design):
    """
    Adkins & Liebeck minimum-induced-loss design for a required thrust.

    Returns the blade: station radii, chords, Betz twists, and the design
    displacement-velocity ratio zeta. Iterates on zeta to convergence.
    """
    R = D / 2.0
    r_hub = R_HUB_FRAC * R
    omega = 2.0 * math.pi * n_rps
    lam = V / (omega * R)
    xi = [r_hub / R + (1.0 - r_hub / R) * (i + 0.5) / NSEC for i in range(NSEC)]
    dxi = (1.0 - r_hub / R) / NSEC
    Tc_req = 2.0 * T_req / (rho * V * V * math.pi * R * R)

    zeta = 0.1
    for _ in range(80):
        phi_t = math.atan(lam * (1.0 + zeta / 2.0))
        I1 = I2 = 0.0
        for x_ in xi:
            x = x_ / lam                       # local speed ratio Omega r / V
            phi = math.atan(math.tan(phi_t) / x_)
            F = _prandtl(B, x_ * R, R, r_hub, math.sin(phi_t))
            Gf = F * x * math.cos(phi) * math.sin(phi)
            Wc = 4.0 * math.pi * lam * Gf * V * R * zeta / (cl_design * B)
            Re = rho * max(Wc, 1e-9) / mu      # Re = rho*W*c/mu, and Wc is known
            _, cd = section(alpha_for_cl(cl_design, Re), Re)
            eps = cd / cl_design
            i1 = 4.0 * x_ * Gf * (1.0 - eps * math.tan(phi))
            i2 = lam * (i1 / (2.0 * x_)) * (1.0 + eps / math.tan(phi)) \
                * math.cos(phi) * math.sin(phi)
            I1 += i1 * dxi
            I2 += i2 * dxi
        disc = (I1 / (2.0 * I2)) ** 2 - Tc_req / I2
        if disc < 0.0:                          # thrust beyond this disc's reach
            return None
        z_new = I1 / (2.0 * I2) - math.sqrt(disc)
        if abs(z_new - zeta) < 1e-9:
            zeta = z_new
            break
        zeta = 0.5 * (zeta + z_new)

    phi_t = math.atan(lam * (1.0 + zeta / 2.0))
    r, c, beta = [], [], []
    for x_ in xi:
        x = x_ / lam
        phi = math.atan(math.tan(phi_t) / x_)
        F = _prandtl(B, x_ * R, R, r_hub, math.sin(phi_t))
        Gf = F * x * math.cos(phi) * math.sin(phi)
        Wc = 4.0 * math.pi * lam * Gf * V * R * zeta / (cl_design * B)
        Re = rho * max(Wc, 1e-9) / mu
        al_d = alpha_for_cl(cl_design, Re)
        _, cd = section(al_d, Re)
        eps = cd / cl_design
        a = (zeta / 2.0) * math.cos(phi) ** 2 * (1.0 - eps * math.tan(phi))
        W = V * (1.0 + a) / math.sin(phi)
        r.append(x_ * R)
        c.append(Wc / W)
        beta.append(al_d + phi)
    return dict(D=D, R=R, B=B, r_hub=r_hub, r=r, c=c, beta_betz=beta,
                zeta=zeta, lam=lam, n_design=n_rps, V_design=V, cl_design=cl_design)


def to_constant_pitch(blade, fit_frac=0.75):
    """
    Convert the Betz twist to a constant geometric pitch P, fitted at 0.75 R.

    A constant-pitch blade has beta(r) = atan(P / (2 pi r)). This is what a
    moulded blade is, and the twist error against the Betz ideal is reported so
    the cost of manufacturability is visible rather than assumed away.
    """
    R = blade["R"]
    r_fit = fit_frac * R
    i = min(range(len(blade["r"])), key=lambda j: abs(blade["r"][j] - r_fit))
    # interpolate the Betz twist to exactly fit_frac*R
    if blade["r"][i] > r_fit and i > 0:
        i -= 1
    j = min(i + 1, len(blade["r"]) - 1)
    r0, r1 = blade["r"][i], blade["r"][j]
    t = 0.0 if r1 == r0 else (r_fit - r0) / (r1 - r0)
    b_fit = blade["beta_betz"][i] + t * (blade["beta_betz"][j] - blade["beta_betz"][i])
    P = 2.0 * math.pi * r_fit * math.tan(b_fit)
    beta_cp = [math.atan(P / (2.0 * math.pi * rr)) for rr in blade["r"]]
    err = [math.degrees(bc - bb) for bc, bb in zip(beta_cp, blade["beta_betz"])]
    out = dict(blade)
    out["P"] = P
    out["PD"] = P / blade["D"]
    out["beta"] = beta_cp
    out["twist_err_deg"] = err
    out["fit_frac"] = fit_frac
    return out


def twist_err_at(blade, frac):
    """
    Constant-pitch minus Betz twist, in degrees, at r = frac*R.

    `blade["twist_err_deg"]` is sampled only at the NSEC blade STATIONS, and the
    stations are panel midpoints — for NSEC = 24 and a 0.15 R hub the nearest
    one to 0.75 R sits 0.0156 R away, so the smallest station error is not the
    fit error at all, it is the local slope of the error curve times that gap.
    This evaluates the error where the fit was actually made, by interpolating
    the Betz twist the same way `to_constant_pitch` did. At frac == fit_frac it
    must return zero to machine precision, because P was SOLVED to make it zero.
    """
    R = blade["R"]
    r_fit = frac * R
    r, bb = blade["r"], blade["beta_betz"]
    i = min(range(len(r)), key=lambda j: abs(r[j] - r_fit))
    if r[i] > r_fit and i > 0:
        i -= 1
    j = min(i + 1, len(r) - 1)
    r0, r1 = r[i], r[j]
    t = 0.0 if r1 == r0 else (r_fit - r0) / (r1 - r0)
    b_betz = bb[i] + t * (bb[j] - bb[i])
    b_cp = math.atan(blade["P"] / (2.0 * math.pi * r_fit))
    return math.degrees(b_cp - b_betz)


def activity_factor(blade):
    """AF per blade — the standard measure of how much blade there is."""
    D = blade["D"]
    xi = [rr / blade["R"] for rr in blade["r"]]
    dxi = xi[1] - xi[0] if len(xi) > 1 else 0.0
    return (100000.0 / 16.0) * sum((c / D) * x ** 3 for c, x in zip(blade["c"], xi)) * dxi


def solidity(blade):
    """Disc solidity, total blade area / disc area."""
    dr = blade["r"][1] - blade["r"][0] if len(blade["r"]) > 1 else 0.0
    A_blade = blade["B"] * sum(blade["c"]) * dr
    return A_blade / (math.pi * blade["R"] ** 2)


# ───────────────────────────────────────────────────── 4. the BEMT solver
# Solved in INDUCED-VELOCITY form. The textbook induction-factor form (a, a')
# divides by the freestream and is singular at V = 0, which is exactly the
# static-thrust case the catapult needs. Working in (u_a, u_t) keeps the axial
# balance quadratic and well posed all the way to J = 0.
#
#   momentum, per annulus:  dT = 4 pi r rho F (V + u_a) u_a dr
#                           dQ = 4 pi r^2 rho F (V + u_a) u_t dr
#   blade element:          dT = 0.5 rho W^2 B c (cl cos phi - cd sin phi) dr
#                           dQ = 0.5 rho W^2 B c (cl sin phi + cd cos phi) r dr
#
# The axial equation is solved as a quadratic in u_a rather than iterated as a
# ratio, which is what makes V = 0 finite.
BEMT_TOL = 1e-6           # m/s, convergence on both induced velocities
BEMT_MAXIT = 500
BEMT_RELAX = 0.55
BUHL_A_CRIT = 0.40        # windmill-brake induction beyond which momentum fails


def _buhl_ua(C_el, F, V):
    """
    Glauert/Buhl branch for an annulus that has gone WINDMILLING.

    Momentum theory is valid for a propeller across the whole normal working
    state, including the static point: dT = 4 pi r rho F (V + u_a) u_a dr stays
    single-valued for u_a > -V/2. Where it genuinely fails is the turbulent-wake
    (windmill-brake) state, which an annulus enters when the local element makes
    NEGATIVE thrust hard enough that the streamtube would have to expand without
    limit — beyond an induction of about 0.4 in turbine convention. That happens
    on this propeller past the zero-thrust advance ratio and on the inboard
    annuli of a coarse blade at low rpm. Buhl (2005, NREL/TP-500-36834) replaces
    the momentum parabola there with

        C_T = 8/9 + (4F - 40/9) a + (50/9 - 4F) a^2 ,   a > 0.4

    which is monotonic and single-valued. C_el is the element thrust normalised
    the same way; the quadratic is inverted for a and the induced velocity taken
    from it. This is a branch of last resort and the count of annuli using it is
    reported at every operating point, so it is never invisible.
    """
    aa = 50.0 / 9.0 - 4.0 * F
    bb = 4.0 * F - 40.0 / 9.0
    cc = 8.0 / 9.0 - C_el
    if abs(aa) < 1e-12:
        return None
    disc = bb * bb - 4.0 * aa * cc
    if disc < 0.0:
        return None
    a = (-bb + math.sqrt(disc)) / (2.0 * aa)
    a = max(BUHL_A_CRIT, min(0.95, a))
    return -a * V             # windmilling: induced velocity opposes the flow


def _solve_annulus(rr, cc, beta, B, R, r_hub, V, rho, mu, omega, relax):
    """One annulus. Returns (u_a, u_t, converged, residual, buhl, stalled)."""
    Ut = omega * rr
    u_a = 0.5 * (-V + math.sqrt(V * V + 0.08 * Ut * Ut)) if Ut > 0.0 else 0.0
    u_t = 0.0
    buhl = stalled = False
    res = float("inf")
    for _ in range(BEMT_MAXIT):
        Va = V + u_a
        Vt = max(Ut - u_t, 1e-6)
        W = math.hypot(Va, Vt)
        phi = math.atan2(Va, Vt)
        alpha = beta - phi
        Re = rho * W * cc / mu
        cl, cd = section(alpha, Re)
        stalled = alpha > CY_ALPHA_L0 + section_clmax(Re) / section_lift_slope(Re)
        F = _prandtl(B, rr, R, r_hub, math.sin(phi))
        Cn = cl * math.cos(phi) - cd * math.sin(phi)
        Ct = cl * math.sin(phi) + cd * math.cos(phi)

        # axial momentum, as a quadratic in u_a: finite and exact at V = 0
        C = 0.5 * B * cc * Cn * W * W / (4.0 * math.pi * rr * F)
        disc = V * V + 4.0 * C
        buhl = False
        if disc < 0.0:
            # deep windmill-brake state: momentum parabola has no real root
            C_el = -0.5 * B * cc * Cn * W * W / (0.5 * rho * V * V * 2.0 * math.pi
                                                 * rr) * rho if V > 1e-6 else 0.0
            ub = _buhl_ua(C_el, F, V) if V > 1e-6 else None
            u_a_new = ub if ub is not None else -0.45 * V
            buhl = True
        else:
            u_a_new = 0.5 * (-V + math.sqrt(disc))
            if V > 1e-6 and u_a_new < -BUHL_A_CRIT * V:
                C_el = -0.5 * B * cc * Cn * W * W / (0.5 * rho * V * V * 2.0
                                                     * math.pi * rr) * rho
                ub = _buhl_ua(C_el, F, V)
                if ub is not None:
                    u_a_new = ub
                    buhl = True
        u_a_new = max(u_a_new, -0.95 * V) if V > 1e-6 else u_a_new

        Va_new = V + u_a_new
        if Va_new > 1e-6:
            u_t_new = 0.5 * B * cc * Ct * W * W / (4.0 * math.pi * rr * F * Va_new)
        else:
            u_t_new = u_t
        u_t_new = max(-0.5 * Ut, min(u_t_new, 0.9 * Ut))

        res = max(abs(u_a_new - u_a), abs(u_t_new - u_t))
        u_a += relax * (u_a_new - u_a)
        u_t += relax * (u_t_new - u_t)
        if res < BEMT_TOL:
            return u_a, u_t, True, res, buhl, stalled
    return u_a, u_t, False, res, buhl, stalled


def bemt(blade, V, rho, mu, n_rps, dbeta=0.0):
    """
    Run the blade at forward speed V and rotation rate n (rev/s).

    Returns thrust, torque, shaft power, the non-dimensional coefficients and a
    diagnostics block: how many annuli needed the Buhl branch, how many are
    stalled, how many failed to converge, and the worst residual left standing.
    An annulus that will not converge at the default relaxation is retried at a
    third and a ninth of it before being counted as a failure.
    """
    R, B, r_hub = blade["R"], blade["B"], blade["r_hub"]
    D = blade["D"]
    omega = 2.0 * math.pi * n_rps
    dr = blade["r"][1] - blade["r"][0]
    T = Q = 0.0
    T_mom = Q_mom = 0.0
    n_buhl = n_stall = n_bad = 0
    worst = 0.0
    for rr, cc, bb in zip(blade["r"], blade["c"], blade["beta"]):
        beta = bb + dbeta
        for relax in (BEMT_RELAX, BEMT_RELAX / 4.0, BEMT_RELAX / 16.0):
            u_a, u_t, ok, res, buhl, stalled = _solve_annulus(
                rr, cc, beta, B, R, r_hub, V, rho, mu, omega, relax)
            if ok:
                break
        worst = max(worst, res)
        n_bad += 0 if ok else 1
        n_buhl += 1 if buhl else 0
        n_stall += 1 if stalled else 0
        Va = V + u_a
        Vt = max(omega * rr - u_t, 1e-6)
        W = math.hypot(Va, Vt)
        phi = math.atan2(Va, Vt)
        Re = rho * W * cc / mu
        cl, cd = section(beta - phi, Re)
        Cn = cl * math.cos(phi) - cd * math.sin(phi)
        Ct = cl * math.sin(phi) + cd * math.cos(phi)
        F = _prandtl(B, rr, R, r_hub, math.sin(phi))
        T += 0.5 * rho * W * W * B * cc * Cn * dr
        Q += 0.5 * rho * W * W * B * cc * Ct * rr * dr
        # the same annulus from the momentum side, for the energy-balance check
        T_mom += 4.0 * math.pi * rr * rho * F * Va * u_a * dr
        Q_mom += 4.0 * math.pi * rr * rr * rho * F * Va * u_t * dr
    P = Q * omega
    CT = T / (rho * n_rps ** 2 * D ** 4) if n_rps > 0 else 0.0
    CP = P / (rho * n_rps ** 3 * D ** 5) if n_rps > 0 else 0.0
    J = V / (n_rps * D) if n_rps > 0 else 0.0
    # Propulsive efficiency is only defined where the propeller is doing useful
    # work. Past the zero-thrust advance ratio C_T goes negative and the ratio
    # C_T J / C_P becomes a meaningless negative number; report zero there and
    # say so, rather than printing an efficiency below zero.
    eta = (CT * J / CP) if (CP > 1e-12 and CT > 0.0) else 0.0
    return dict(T=T, Q=Q, P=P, CT=CT, CP=CP, J=J, eta=eta, n=n_rps, V=V,
                T_mom=T_mom, Q_mom=Q_mom,
                n_buhl=n_buhl, n_stall=n_stall, n_bad=n_bad, residual=worst,
                converged=(n_bad == 0))


# ──────────────────────────────── 5. the engine: torque curve and accessories
# Anchors are layer 1's, imported: rated power, rated rpm, published full-load
# BSFC, alternator rating. Nothing about the engine is retyped here except the
# swept volume, which layer 1 states only in a comment ("Orbital 50 cc HFE") and
# which the friction model needs as a number.
ENG_DISP = 50.0e-6        # m^3, from the engine designation (Orbital 50 cc)
ENG_STROKES = 2           # two-stroke: one firing stroke per revolution
ENG_P_RATED = pd.ENG_POWER_KW * 1000.0
ENG_N_RATED = pd.ENG_RPM / 60.0                       # rev/s
ENG_BSFC_RATED = pd.ENG_BSFC                          # kg/kWh, manufacturer
FUEL_LHV = pd.FUEL_LHV * 1e6                          # J/kg

# TORQUE CURVE SHAPE — ASSUMED, PENDING A DYNO.
# Two conditions are stated rather than a polynomial typed: brake power peaks at
# the rated speed (that is what "rated" means), and brake torque peaks at
# N_TORQUE_FRAC of rated speed, which is the one genuinely assumed number and is
# where a small carburetted two-stroke normally peaks. A cubic in x = n/n_rated
# with zero constant term is the lowest order that can satisfy both; solving the
# two conditions FIXES its coefficients, so the curve below is derived, not
# chosen. The consequence — a torque rise toward the peak — is printed so it can
# be checked against a dyno sheet the day one exists.
N_TORQUE_FRAC = 0.75


def _power_shape_coeffs(x_q=N_TORQUE_FRAC):
    """P/P_rated = a x + b x^2 + c x^3, from dP/dx = 0 at x = 1, P = 1 at x = 1,
    and dQ/dx = 0 at x = x_q (Q ~ P/x)."""
    # Q ~ a + b x + c x^2 ; dQ/dx = b + 2 c x = 0 at x_q  -> b = -2 c x_q
    # P(1) = a + b + c = 1
    # dP/dx(1) = a + 2b + 3c = 0
    # three linear equations, three unknowns -> Gauss on a 3x3
    A = [[1.0, 1.0, 1.0, 1.0],
         [1.0, 2.0, 3.0, 0.0],
         [0.0, 1.0, 2.0 * x_q, 0.0]]
    n = 3
    for i in range(n):
        p = max(range(i, n), key=lambda r_: abs(A[r_][i]))
        A[i], A[p] = A[p], A[i]
        for r_ in range(n):
            if r_ == i:
                continue
            f = A[r_][i] / A[i][i]
            for cidx in range(i, n + 1):
                A[r_][cidx] -= f * A[i][cidx]
    return tuple(A[i][n] / A[i][i] for i in range(n))


PWR_A, PWR_B, PWR_C = _power_shape_coeffs()


def eng_power_wot(n_rps, h=0.0):
    """Wide-open-throttle BRAKE power (W) at crank speed n and altitude h."""
    x = n_rps / ENG_N_RATED
    if x <= 0.0:
        return 0.0
    shape = PWR_A * x + PWR_B * x * x + PWR_C * x ** 3
    return pd.power_available(h) * shape        # layer 1 owns the altitude lapse


def eng_torque_wot(n_rps, h=0.0):
    return eng_power_wot(n_rps, h) / (2.0 * math.pi * n_rps) if n_rps > 0 else 0.0


# ACCESSORY LOAD — IMPORTED, no longer counted here.
# An earlier revision of this file re-derived the accessory load from the three
# integers layer 1 printed inside performance_report() (75 + 74 + 12 = 161 W at a
# 0.55 chain, 292.7 W of shaft power), because at the time there was no constant
# to import. Layer 1 has since promoted the whole electrical budget to module
# constants and rebuilt it from `sys` and `dyn`, so the local copy was both a
# house-rule violation and 96 W light. It is imported now. See UF-3.
ELEC_STEADY_W = pd.ELEC_STEADY_W       # W of continuous electrical demand
ALT_ETA = pd.ALT_ETA                   # alternator + rectifier + regulator chain
P_ACCESSORY = pd.P_ACCESSORY           # W of crankshaft power, continuous

# LAYER 1's ORIGINAL ASSUMPTIONS, kept as named citations so that the ladder in
# section 8 stays meaningful. `pd.ETA_PROP` and `pd.ENG_BSFC_PARTIAL` no longer
# hold layer 1's assumptions — they hold THIS module's answers, imported back
# upstream — so reading them here would make the "as published" rung compare the
# file with itself. Layer 1 keeps the historical pair under its own names:
ETA_PUB_L1 = pd.ETA_PROP_L1            # 0.72, layer 1's flat propeller efficiency
BSFC_PUB_L1 = pd.ENG_BSFC_CONS         # 0.46 kg/kWh, layer 1's conservative BSFC


# ────────────────────────────────────────── 6. Willans-line fuel model
# bmep = eta_i * (fuel energy per unit displacement) - fmep. Equivalently, in
# power: P_indicated = eta_i * mdot_f * LHV, and P_brake = P_indicated - P_fric.
# The friction (and pumping) term is what makes BSFC rise at low load, and it is
# the whole reason a part-load number differs from the published full-load one.
#
# Anchor: the manufacturer's published 0.340 kg/kWh, taken here at the RATED
# point. That placement is itself an assumption and is carried in the
# sensitivity table, because manufacturers often publish the best-island figure
# instead, which would make the model here pessimistic at cruise.
FMEP_RATED_BAR = 1.00     # bar, ASSUMED total friction+pumping mep at rated rpm
FMEP_SPEED_FRAC = 0.50    # ASSUMED fraction of fmep that scales with rpm


def fmep(n_rps):
    """Friction mean effective pressure (Pa) at crank speed n."""
    x = n_rps / ENG_N_RATED
    return FMEP_RATED_BAR * 1e5 * ((1.0 - FMEP_SPEED_FRAC) + FMEP_SPEED_FRAC * x)


def friction_power(n_rps):
    """Friction power (W). Two-stroke: displacement swept once per revolution."""
    return fmep(n_rps) * ENG_DISP * n_rps


def _eta_indicated():
    """Indicated efficiency calibrated on the published rated-point BSFC."""
    mdot_rated = ENG_BSFC_RATED / 3.6e6 * ENG_P_RATED         # kg/s
    P_ind = ENG_P_RATED + friction_power(ENG_N_RATED)
    return P_ind / (mdot_rated * FUEL_LHV)


ETA_IND = _eta_indicated()


def fuel_flow(P_brake, n_rps):
    """Fuel mass flow (kg/s) for brake power P at crank speed n."""
    if P_brake <= 0.0:
        return 0.0
    P_ind = P_brake + friction_power(n_rps)
    return P_ind / (ETA_IND * FUEL_LHV)


def bsfc(P_brake, n_rps):
    """BSFC in kg/kWh at brake power P and crank speed n."""
    if P_brake <= 0.0:
        return float("inf")
    return fuel_flow(P_brake, n_rps) / P_brake * 3.6e6


# ─────────────────────────── prop/engine equilibrium: absorbed = available
def prop_shaft_power(blade, V, rho, mu, n_crank, ratio, dbeta):
    """Crankshaft power the propeller absorbs at crank speed n_crank."""
    res = bemt(blade, V, rho, mu, n_crank / ratio, dbeta)
    drive = 1.0 if ratio == 1.0 else BELT_ETA
    res["P_crank"] = res["P"] / drive
    res["ratio"] = ratio
    return res


def equilibrium_rpm(blade, V, h, ratio, dbeta, throttle=1.0, accessory=True,
                    m=MTOW):
    """
    Solve for the crank speed where absorbed power equals available power.

    Available = throttle * indicated WOT power - friction - accessories, which is
    the Willans decomposition: throttling reduces the indicated work, not the
    friction. Bisection on crank speed; the residual is returned.
    """
    rho, _, mu = pd.isa(h)
    P_acc = P_ACCESSORY if accessory else 0.0

    def avail(n):
        P_ind_wot = eng_power_wot(n, h) + friction_power(n)
        return throttle * P_ind_wot - friction_power(n) - P_acc

    def resid(n):
        return prop_shaft_power(blade, V, rho, mu, n, ratio, dbeta)["P_crank"] - avail(n)

    # Scan for a sign change rather than assuming one. At low speed the engine
    # cannot even carry the accessories (available power is negative there), so a
    # naive bracket over the whole range fails; and if the propeller is too fine
    # there is no crossing below the overspeed limit at all. Both cases are real
    # and are reported as such rather than silently returned as a number.
    NGRID = 12
    lo_n, hi_n = 0.15 * ENG_N_RATED, 1.45 * ENG_N_RATED
    grid = [lo_n + (hi_n - lo_n) * i / NGRID for i in range(NGRID + 1)]
    brack = None
    prev_n, prev_r = grid[0], resid(grid[0])
    for nn in grid[1:]:
        rr = resid(nn)
        if prev_r < 0.0 <= rr:
            brack = (prev_n, nn)          # absorbed crosses available upward
        prev_n, prev_r = nn, rr
    if brack is None:
        return None
    lo, hi = brack
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if resid(mid) < 0.0:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-2:            # 0.6 rpm on the crank
            break
    n = 0.5 * (lo + hi)
    res = prop_shaft_power(blade, V, rho, mu, n, ratio, dbeta)
    res["n_crank"] = n
    res["rpm"] = n * 60.0
    res["P_avail"] = avail(n)
    res["P_wot"] = eng_power_wot(n, h)
    res["load_frac"] = (res["P_crank"] + P_acc) / max(eng_power_wot(n, h), 1e-9)
    res["bsfc"] = bsfc(res["P_crank"] + P_acc, n)
    res["mdot"] = fuel_flow(res["P_crank"] + P_acc, n)
    res["throttle"] = throttle
    return res


def trim_pitch_for_rated(blade, V, h, ratio, lo=-12.0, hi=12.0):
    """
    Choose the fixed-pitch setting so the engine reaches EXACTLY rated speed at
    wide-open throttle at the stated condition. This is the standard fixed-pitch
    sizing rule and it is a solve, not a preference: too fine and the engine
    overspeeds, too coarse and it never makes rated power when the aircraft
    needs it most.
    """
    rho, _, mu = pd.isa(h)

    def wot_rpm(db):
        r = equilibrium_rpm(blade, V, h, ratio, math.radians(db), throttle=1.0)
        return None if r is None else r["rpm"]

    a, b = lo, hi
    fa = wot_rpm(a)
    fb = wot_rpm(b)
    if fa is None or fb is None:
        return None
    ga, gb = fa - pd.ENG_RPM, fb - pd.ENG_RPM
    if ga * gb > 0:
        return None
    for _ in range(30):
        mid = 0.5 * (a + b)
        gm = wot_rpm(mid) - pd.ENG_RPM
        if ga * gm <= 0:
            b, gb = mid, gm
        else:
            a, ga = mid, gm
        if b - a < 0.01:              # 0.01 deg of blade pitch
            break
    return math.radians(0.5 * (a + b))


def level_flight_point(blade, V, h, ratio, dbeta, m=MTOW, stores=True):
    """
    The throttled level-flight operating point at speed V and altitude h.

    Solved the cheap way round: find the shaft speed at which the propeller
    makes exactly the thrust the aeroplane needs (one bisection on rpm), then
    read off the throttle that the Willans decomposition requires to supply the
    absorbed power plus accessories at that speed. Nesting a throttle loop
    outside an rpm loop gives the same answer for twenty times the arithmetic.
    Returns None if the speed is unreachable at wide-open throttle.
    """
    rho, _, mu = pd.isa(h)
    T_req, P_thrust, CL, LD = thrust_required(V, h, m=m, stores=stores)
    drive = 1.0 if ratio == 1.0 else BELT_ETA

    def f(n_crank):
        return bemt(blade, V, rho, mu, n_crank / ratio, dbeta)["T"] - T_req

    lo, hi = 0.10 * ENG_N_RATED, 1.60 * ENG_N_RATED
    if f(lo) > 0.0 or f(hi) < 0.0:
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0.0:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-2:
            break
    n = 0.5 * (lo + hi)
    res = bemt(blade, V, rho, mu, n / ratio, dbeta)
    P_crank = res["P"] / drive
    P_shaft = P_crank + P_ACCESSORY
    P_wot = eng_power_wot(n, h)
    Pf = friction_power(n)
    throttle = (P_shaft + Pf) / (P_wot + Pf) if (P_wot + Pf) > 0 else float("inf")
    res.update(n_crank=n, rpm=n * 60.0, P_crank=P_crank, P_shaft=P_shaft,
               P_wot=P_wot, throttle=throttle, T_req=T_req, P_thrust=P_thrust,
               CL=CL, LD=LD, ratio=ratio,
               load_frac=P_shaft / max(P_wot, 1e-9),
               bsfc=bsfc(P_shaft, n), mdot=fuel_flow(P_shaft, n),
               feasible=(throttle <= 1.0))
    return res


# ───────────────────────── 7. the configuration trade — drive, diameter, blades
# Launch speed is layer 2's: 1.2 x the sea-level stall of the mid load-out, the
# same expression its catapult section uses. Computed, not copied.
V_LAUNCH = 1.2 * pd.stall_speed(MTOW, pd.RHO_SL, sd.CLMAX)
W_MTOW = MTOW * G0
CL_DESIGN_CANDIDATES = (0.4, 0.5, 0.6, 0.7, 0.8)
N_DESIGN_RPM = 5200.0     # rev/min, crank speed the blade is DESIGNED at; the
                          # equilibrium solve below reports what it actually runs at

# Candidates. Direct drive is swept over diameter; the reduction cases are taken
# at the diameter that the design-point sweep shows is best for each ratio, so
# the comparison is best-against-best rather than a strawman.
CANDIDATES = (
    (1.0, 2, 0.51), (1.0, 2, 0.56), (1.0, 2, 0.61), (1.0, 2, 0.66),
    (1.0, 3, 0.56),
    (1.6, 2, 0.71),
    (2.2, 2, 0.81), (2.2, 2, 0.86),
)


def build_prop(D, B, ratio, cl_design, n_design_rpm=N_DESIGN_RPM):
    """Design, convert to constant pitch, and trim the pitch. Returns None if
    no pitch setting lets the engine reach rated speed without overspeeding."""
    T_cr, _, _, _ = thrust_required(V_CRUISE, CRUISE_ALT)
    n = n_design_rpm / 60.0 / ratio
    blade = design_blade(D, B, n, V_CRUISE, RHO_CR, MU_CR, T_cr, cl_design)
    if blade is None:
        return None
    blade = to_constant_pitch(blade)
    # PITCH RULE: the fixed pitch is set so that at wide-open throttle at the
    # maximum operating speed (layer 2's V_Cmax) at cruise altitude the engine
    # turns EXACTLY its rated speed. Finer overspeeds the engine in level flight;
    # coarser means it can never reach rated power, and the aircraft loses both
    # top speed and climb. This is a solve on one variable, not a preference.
    dbeta = trim_pitch_for_rated(blade, sd.V_CMAX, CRUISE_ALT, ratio)
    if dbeta is None:
        return None
    blade["ratio"] = ratio
    blade["dbeta"] = dbeta
    blade["drive_eta"] = 1.0 if ratio == 1.0 else BELT_ETA
    blade["drive_mass"] = 0.0 if ratio == 1.0 else BELT_MASS
    return blade


def evaluate_prop(blade):
    """Cruise, launch and tip-speed figures for a trimmed propeller."""
    ratio, dbeta = blade["ratio"], blade["dbeta"]
    cr = level_flight_point(blade, V_CRUISE, CRUISE_ALT, ratio, dbeta)
    la = equilibrium_rpm(blade, V_LAUNCH, 0.0, ratio, dbeta, throttle=1.0)
    if cr is None or la is None:
        return None
    v_tip = 2.0 * math.pi * (cr["n"]) * blade["R"]
    a_cr = sound_speed(T_CR)
    D_launch, _, _, _ = thrust_required(V_LAUNCH, 0.0)
    return dict(cruise=cr, launch=la,
                eta_prop=cr["eta"],
                eta_installed=cr["eta"] * blade["drive_eta"],
                v_tip=v_tip, M_helical=math.hypot(v_tip, V_CRUISE) / a_cr,
                TW_launch=la["T"] / W_MTOW,
                climb_grad_launch=(la["T"] - D_launch) / W_MTOW,
                AF=activity_factor(blade), sigma=solidity(blade))


def trade_score(blade, ev):
    """
    Selection metric: full-tank cruise range, in kilometres.

    Efficiency alone is the wrong score, because a reduction drive buys
    efficiency with mass and at fixed MTOW that mass comes out of the fuel. The
    honest comparison is specific range (metres per kilogram of fuel, straight
    out of the fuel-flow model) multiplied by the fuel each configuration can
    actually carry. The full mission budget with climb, loiter and reserves is
    computed later, on the winner; this is the like-for-like screen.
    """
    cr = ev["cruise"]
    sr = cr["V"] / cr["mdot"]                    # m per kg of fuel
    return sr * (pd.FUEL_MASS - blade["drive_mass"]) / 1000.0


_SELECTED = {}


def build_all():
    """Design, trim and evaluate every candidate. Built once, reused everywhere."""
    if "rows" not in _SELECTED:
        rows, failed = [], []
        for ratio, B, D in CANDIDATES:
            bl = build_prop(D, B, ratio, _best_cl_design())
            if bl is None:
                failed.append((ratio, B, D))
                continue
            ev = evaluate_prop(bl)
            if ev is None:
                failed.append((ratio, B, D))
                continue
            rows.append((ratio, B, D, bl, ev, trade_score(bl, ev)))
        _SELECTED["rows"] = rows
        _SELECTED["failed"] = failed
    return _SELECTED["rows"], _SELECTED["failed"]


def selected():
    """The adopted propeller, built once."""
    if "prop" not in _SELECTED:
        rows, _ = build_all()
        best = max(rows, key=lambda r: r[5])
        _SELECTED["prop"] = best[3]
        _SELECTED["eval"] = best[4]
        _SELECTED["key"] = (best[0], best[1], best[2])
    return _SELECTED["prop"], _SELECTED["eval"]


_CLD = {}


def _best_cl_design():
    """Design section lift coefficient, chosen by a design-point sweep rather
    than by the usual hand-waved 0.5."""
    if "cl" in _CLD:
        return _CLD["cl"]
    T_cr, _, _, _ = thrust_required(V_CRUISE, CRUISE_ALT)
    n = N_DESIGN_RPM / 60.0
    best = None
    for cld in CL_DESIGN_CANDIDATES:
        bl = design_blade(0.56, 2, n, V_CRUISE, RHO_CR, MU_CR, T_cr, cld)
        if bl is None:
            continue
        bl = to_constant_pitch(bl)
        r = bemt(bl, V_CRUISE, RHO_CR, MU_CR, n)
        if best is None or r["eta"] > best[0]:
            best = (r["eta"], cld)
    _CLD["cl"] = best[1]
    return best[1]


def trade_report():
    print()
    print("=" * 88)
    print("2. PROPELLER CONFIGURATION TRADE — drive ratio, diameter, blade count")
    print("=" * 88)
    T_cr, P_thrust_cr, CL_cr, LD_cr = thrust_required(V_CRUISE, CRUISE_ALT)
    print(f"  What the propeller has to do, from layer 1's polar and layer 2's mass:")
    print(f"     cruise {V_CRUISE:.0f} m/s at {CRUISE_ALT:,.0f} m, {MTOW:.2f} kg:"
          f" thrust {T_cr:.2f} N, thrust power {P_thrust_cr:,.0f} W (L/D {LD_cr:.2f})")
    T_la, P_la, _, _ = thrust_required(V_LAUNCH, 0.0)
    print(f"     launch {V_LAUNCH:.2f} m/s at sea level (1.2 Vs, layer 2's rule):"
          f" drag {T_la:.2f} N")
    print(f"     engine {ENG_P_RATED/1000:.2f} kW at {pd.ENG_RPM:,} rpm, lapsed to"
          f" {pd.power_available(CRUISE_ALT):,.0f} W at cruise altitude")
    print(f"     accessories {P_ACCESSORY:,.0f} W of crank power"
          f" ({ELEC_STEADY_W:.0f} W electrical / {ALT_ETA:.2f} chain) — see UPSTREAM FINDING")

    cld = _best_cl_design()
    print(f"\n  Design section lift coefficient, by design-point sweep at D 0.56 m:")
    n = N_DESIGN_RPM / 60.0
    print(f"     {'cl_design':>10}{'P/D':>8}{'AF/blade':>10}{'eta at design pt':>18}")
    for c in CL_DESIGN_CANDIDATES:
        bl = design_blade(0.56, 2, n, V_CRUISE, RHO_CR, MU_CR, T_cr, c)
        if bl is None:
            continue
        bl = to_constant_pitch(bl)
        r = bemt(bl, V_CRUISE, RHO_CR, MU_CR, n)
        mark = "  <- adopted" if abs(c - cld) < 1e-9 else ""
        print(f"     {c:10.2f}{bl['PD']:8.3f}{activity_factor(bl):10.1f}"
              f"{r['eta']:18.4f}{mark}")

    print(f"\n  Candidates, each designed by Betz at {N_DESIGN_RPM:,.0f} rpm crank,"
          f" converted to constant pitch,")
    print(f"  then pitch-trimmed so WOT at V_Cmax {sd.V_CMAX:.0f} m/s / {CRUISE_ALT:,.0f} m"
          f" gives exactly {pd.ENG_RPM:,} rpm:")
    print(f"\n     {'drive':>7}{'B':>3}{'D m':>7}{'P/D':>7}{'dbeta':>8}{'AF':>7}"
          f"{'eta_p':>8}{'eta_inst':>10}{'Vtip':>8}{'M_hel':>7}{'T/W lau':>9}")
    rows, failed = build_all()
    for ratio, B, D in failed:
        print(f"     {ratio:6.1f}:1{B:3d}{D:7.2f}   no pitch setting reaches"
              f" rated rpm without overspeed")
    for ratio, B, D, bl, ev, _sc in rows:
        tag = f"{ratio:5.1f}:1" if ratio != 1.0 else " direct"
        print(f"     {tag:>7}{B:3d}{D:7.2f}{bl['PD']:7.3f}"
              f"{math.degrees(bl['dbeta']):+8.2f}{activity_factor(bl):7.1f}"
              f"{ev['eta_prop']:8.4f}{ev['eta_installed']:10.4f}"
              f"{ev['v_tip']:8.1f}{ev['M_helical']:7.3f}{ev['TW_launch']:9.3f}")

    rows = list(rows)
    print(f"\n  SCORED ON WHAT THE MISSION BUYS, not on efficiency. A reduction drive"
          f" costs {BELT_MASS:.2f} kg")
    print(f"  installed and {1-BELT_ETA:.0%} of the shaft power; at a fixed MTOW set by the"
          f" catapult that mass")
    print(f"  comes out of the {pd.FUEL_MASS:.2f} kg fuel load, one for one.")
    print(f"\n     {'drive':>7}{'D m':>7}{'eta_inst':>10}{'BSFC':>9}"
          f"{'sp.range':>11}{'fuel kg':>9}{'range km':>10}{'vs best':>9}{'thr':>7}")
    rows.sort(key=lambda r: -r[5])
    for ratio, B, D, bl, ev, sc in rows:
        tag = f"{ratio:5.1f}:1" if ratio != 1.0 else " direct"
        sr = ev["cruise"]["V"] / ev["cruise"]["mdot"] / 1000.0
        print(f"     {tag:>7}{D:7.2f}{ev['eta_installed']:10.4f}"
              f"{ev['cruise']['bsfc']:9.4f}{sr:11.1f}"
              f"{pd.FUEL_MASS-bl['drive_mass']:9.2f}{sc:10.1f}"
              f"{sc/rows[0][5]-1:+9.1%}{ev['cruise']['throttle']:7.2f}")
    infeas = [r for r in rows if not r[4]["cruise"]["feasible"]]
    feas = [r for r in rows if r[4]["cruise"]["feasible"]]
    if infeas:
        print(f"     READ THE LAST COLUMN FIRST — 'thr' is the fraction of the throttle")
        print(f"     range each candidate needs to hold {V_CRUISE:.0f} m/s at"
              f" {CRUISE_ALT:,.0f} m at {MTOW:.2f} kg, and")
        print(f"     {len(infeas)} of the {len(rows)} candidates need MORE THAN ALL OF IT,"
              f" the winner included.")
        print(f"     The screen is run at the design cruise speed so that every candidate is")
        print(f"     compared at one condition, so these 'range km' are a RANKING, not a")
        print(f"     mission: for those {len(infeas)} rows they are specific range times fuel"
              f" at a point")
        print(f"     the aeroplane cannot hold. Section 8 flies the winner at a speed it can")
        print(f"     hold and reports what it actually does. See UF-10 and R-PROP-5.")
        if feas:
            g = max(feas, key=lambda r: r[5])
            gv = max_level_speed(g[3], CRUISE_ALT, MTOW)
            gm = mission(g[3], V_cr=V_CRUISE)
            print(f"     AND NOTE WHICH ROWS DO CLOSE. The {g[0]:.1f}:1 geared candidates do:")
            print(f"     the {g[2]*1000:.0f} mm {g[0]:.1f}:1 propeller holds"
                  f" {gv:.2f} m/s at MTOW, so the design cruise")
            if gm["ok"]:
                print(f"     speed survives on it — {radius_km(gm):.0f} km of radius against"
                      f" the adopted")
                print(f"     propeller's best. Losing the design cruise speed is a"
                      f" CONSEQUENCE of picking")
                print(f"     the range-optimal propeller, not an inevitability. R-PROP-5(e)"
                      f" prices it.")
    ratio, B, D, bl, ev, sc = rows[0]
    tag = "direct drive" if ratio == 1.0 else f"{ratio:.1f}:1 belt reduction"
    print(f"\n  ADOPTED: {tag}, {B} blades, D {D*1000:.0f} mm"
          f" ({D*39.3701:.1f} in), P/D {bl['PD']:.3f},")
    print(f"  fixed pitch {math.degrees(bl['dbeta']):+.2f} deg from the Betz design,"
          f" P {bl['P']*1000:.0f} mm ({bl['P']*39.3701:.1f} in).")
    print(f"  Nomenclature: a {D*39.3701:.0f} x {bl['P']*39.3701:.0f} propeller.")
    geared = [r for r in rows if r[0] != 1.0]
    if geared:
        g = max(geared, key=lambda r: r[5])
        print(f"\n  THE REDUCTION DRIVE LOSES ON RANGE AND WINS ON NOISE, and both are"
              f" quantified.")
        print(f"     best geared option {g[0]:.1f}:1 D {g[2]:.2f} m:"
              f" installed efficiency {g[4]['eta_installed']:.4f}"
              f" against {ev['eta_installed']:.4f},")
        print(f"     {g[4]['eta_installed']/ev['eta_installed']-1:+.1%} — but"
              f" {BELT_MASS:.2f} kg less fuel, and range"
              f" {g[5]/sc-1:+.1%} ({g[5]:.0f} km against {sc:.0f} km).")
        print(f"     Tip speed falls {g[4]['v_tip']:.0f} m/s against"
              f" {ev['v_tip']:.0f} m/s, a {1-g[4]['v_tip']/ev['v_tip']:.0%} reduction.")
        print(f"     Radiated propeller noise scales on roughly the fifth power of tip")
        print(f"     speed for the loading noise of a light propeller, so that is of order")
        print(f"     {-10*math.log10((g[4]['v_tip']/ev['v_tip'])**5):.0f} dB. IF acoustic signature is"
              f" the binding requirement for this")
        print(f"     aircraft, the reduction drive is the answer and it costs"
              f" {1-g[5]/sc:.0%} of the range.")
        print(f"     That is an operator decision, not an engineering one, and it is put")
        print(f"     here rather than settled here. The range-optimal choice is adopted.")
    return rows


# ─────────────────────────────────────────────────── 8. the propeller map
MAP_J = (0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.55, 0.60, 0.65,
         0.70, 0.80, 0.90, 1.00)
MAP_DBETA = (-8.0, -4.0, 0.0, 4.0, 8.0)     # deg about the adopted setting


def map_report():
    blade, ev = selected()
    ratio, dbeta = blade["ratio"], blade["dbeta"]
    n = ENG_N_RATED / ratio
    print()
    print("=" * 88)
    print("3. THE PROPELLER MAP — C_T, C_P and eta against advance ratio")
    print("=" * 88)
    print(f"  D {blade['D']:.3f} m, {blade['B']} blades, P/D {blade['PD']:.3f},"
          f" hub cut-out {R_HUB_FRAC:.0%} R, {NSEC} annuli")
    print(f"  Run at {n*60:,.0f} rpm, sea level, so J is swept by airspeed."
          f"  J = V / (n D).")
    print(f"  Convergence: both induced velocities to {BEMT_TOL:.0e} m/s, adaptive"
          f" under-relaxation")
    print(f"  from {BEMT_RELAX:.2f}; any annulus that will not converge is counted"
          f" and reported.")
    nb = sum(bemt(blade, J * n * blade["D"], pd.RHO_SL, pd.MU_SL, n,
                  dbeta + math.radians(db))["n_buhl"]
             for J in MAP_J for db in MAP_DBETA)
    print(f"  Glauert/Buhl high-inflow branch: fired on {nb} annuli across the whole"
          f" map.")
    print(f"  That is an honest null result, not an omission. The branch replaces the")
    print(f"  momentum parabola once an annulus enters the turbulent-wake state, which")
    print(f"  needs an induction past {BUHL_A_CRIT:.1f} in the braking direction; this"
          f" propeller's solidity")
    print(f"  is low enough ({solidity(blade):.4f}) that no annulus reaches it anywhere in"
          f" the envelope,")
    print(f"  windmilling included. The branch is exercised directly in the selfcheck.")
    print(f"\n  Blade geometry as built (constant geometric pitch"
          f" P = {blade['P']*1000:.0f} mm):")
    print(f"     {'r/R':>6}{'c mm':>8}{'c/D':>8}{'beta deg':>10}"
          f"{'Betz beta':>11}{'error':>8}")
    for i in range(0, NSEC, max(1, NSEC // 8)):
        rr = blade["r"][i] / blade["R"]
        print(f"     {rr:6.3f}{blade['c'][i]*1000:8.1f}"
              f"{blade['c'][i]/blade['D']:8.4f}"
              f"{math.degrees(blade['beta'][i]+dbeta):10.2f}"
              f"{math.degrees(blade['beta_betz'][i]+dbeta):11.2f}"
              f"{blade['twist_err_deg'][i]:+8.2f}")
    print(f"     activity factor {activity_factor(blade):.1f} per blade,"
          f" disc solidity {solidity(blade):.4f}")
    print(f"     The 'error' column is the price of manufacturability: a constant-pitch")
    print(f"     blade cannot hold the Betz twist inboard, and that is where the static")
    print(f"     and launch stall comes from.")
    _xs = [rr / blade["R"] for rr in blade["r"]]
    _emax_in = max(blade["twist_err_deg"])
    _emax_out = min(blade["twist_err_deg"])
    print(f"     The fit is EXACT at {blade['fit_frac']:.2f} R by construction — P is solved there,")
    print(f"     and the residual at that radius is"
          f" {abs(twist_err_at(blade, blade['fit_frac'])):.1e} deg. The error changes")
    print(f"     sign across it: at most {_emax_in:+.2f} deg coarse at the root and"
          f" {_emax_out:+.2f} deg fine")
    print(f"     at the tip. Those two, not the smallest number in the column, are the")
    print(f"     cost of a moulded blade; the smallest column entry"
          f" ({min(abs(e) for e in blade['twist_err_deg']):.4f} deg) is only")
    print(f"     how far the nearest of the {NSEC} reporting stations"
          f" ({min(_xs, key=lambda x: abs(x-blade['fit_frac'])):.4f} R) sits from"
          f" {blade['fit_frac']:.2f} R.")

    grid = {}
    for J in MAP_J:
        for db in MAP_DBETA:
            V = J * n * blade["D"]
            grid[(J, db)] = bemt(blade, V, pd.RHO_SL, pd.MU_SL, n,
                                 dbeta + math.radians(db))
    for key, title in (("CT", "C_T  thrust coefficient   T / (rho n^2 D^4)"),
                       ("CP", "C_P  power coefficient    P / (rho n^3 D^5)"),
                       ("eta", "eta  propulsive efficiency   C_T J / C_P")):
        print(f"\n  {title}")
        print(f"     {'J':>6}", end="")
        for db in MAP_DBETA:
            print(f"{'db'+format(db,'+.0f'):>10}", end="")
        print("     (deg from the adopted pitch)")
        for J in MAP_J:
            print(f"     {J:6.2f}", end="")
            for db in MAP_DBETA:
                print(f"{grid[(J, db)][key]:10.4f}", end="")
            print()
    print("  eta is identically zero at J = 0 (no useful work is done on a stationary")
    print("  aircraft) and is reported as zero beyond the zero-thrust advance ratio,")
    print("  where C_T goes negative and the ratio C_T J / C_P stops meaning anything.")
    print("  The adopted setting is the db +0 column.")
    print(f"\n  Stalled annuli at J = 0, of {NSEC}, by pitch setting:", end="")
    for db in MAP_DBETA:
        rs = bemt(blade, 0.0, pd.RHO_SL, pd.MU_SL, n, dbeta + math.radians(db))
        print(f"  {db:+.0f}: {rs['n_stall']}", end="")
    print()
    print("  The coarse columns are entirely stalled at low J and rest wholly on the")
    print("  flat-plate post-stall model. They are the least trustworthy numbers in this")
    print("  file and are printed to show the trend, not to be used as design data.")

    # peak efficiency and where it sits
    best = None
    for i in range(0, 121):
        J = i / 100.0
        V = J * n * blade["D"]
        r = bemt(blade, V, pd.RHO_SL, pd.MU_SL, n, dbeta)
        if best is None or r["eta"] > best[0]:
            best = (r["eta"], J, r)
    print(f"\n  Peak efficiency {best[0]:.4f} at J {best[1]:.2f}."
          f"  Cruise runs at J {ev['cruise']['J']:.3f},")
    print(f"  giving eta {ev['cruise']['eta']:.4f} — {best[0]-ev['cruise']['eta']:.4f}"
          f" below the peak, which is the cost of")
    print(f"  pitching for rated rpm at V_Cmax rather than for the cruise point.")

    print(f"\n  STATIC THRUST (J = 0) — with the caveat, not without it")
    st = equilibrium_rpm(blade, 0.0, 0.0, ratio, dbeta, throttle=1.0)
    s6 = bemt(blade, 0.0, pd.RHO_SL, pd.MU_SL, ENG_N_RATED / ratio, dbeta)
    print(f"     at the WOT equilibrium ({st['rpm']:,.0f} rpm, sea level):"
          f" {st['T']:.1f} N, {st['P_crank']:,.0f} W absorbed")
    print(f"     at rated {pd.ENG_RPM:,} rpm for comparison:"
          f" {s6['T']:.1f} N, {s6['P']:,.0f} W absorbed")
    over = st["rpm"] / pd.ENG_RPM - 1.0
    la_ = equilibrium_rpm(blade, V_LAUNCH, 0.0, ratio, dbeta, throttle=1.0)
    print(f"\n     A FIXED-PITCH PROPELLER NEVER SITS AT RATED SPEED except at the one")
    print(f"     condition it was trimmed for. Trimmed for rated at V_Cmax at altitude,")
    print(f"     this one runs to {st['rpm']:,.0f} rpm at the static sea-level WOT point"
          f" ({over:+.1%} past")
    print(f"     rated, because at J = 0 it unloads relative to the trim point) and only")
    print(f"     {la_['rpm']:,.0f} rpm at launch"
          f" ({la_['rpm']/pd.ENG_RPM-1:+.1%}, because at that speed it is more heavily")
    print(f"     loaded). The overspeed is small enough to hold on the governor or to")
    print(f"     throttle back on the launcher, but it belongs in the flight manual")
    print(f"     rather than being discovered on the rail.")
    print(f"     annuli stalled at the static point: {st['n_stall']} of {NSEC};"
          f" Buhl branch used on {st['n_buhl']}")
    print(f"     figure of merit FM = T^1.5 / (P sqrt(2 rho A)) ="
          f" {st['T']**1.5/(st['P']*math.sqrt(2*pd.RHO_SL*math.pi*blade['R']**2)):.3f}")
    print("     CAVEAT, and it is not a small one: at J = 0 the annulus-independence")
    print("     assumption behind blade-element momentum theory is at its weakest — there")
    print("     is no through-flow to define the streamtubes, the slipstream contracts")
    print("     violently, and most of the blade is stalled, which is exactly where a")
    print("     2-D section table is least trustworthy. Measured static thrust for props")
    print("     of this class typically falls 5-15% BELOW a BEMT prediction. Treat the")
    print("     number above as an upper bound and see the REQUIREMENTS section.")
    return best


# ────────────────────────────────────── 9. tip Mach, compressibility and noise
def tip_report():
    blade, ev = selected()
    ratio, dbeta = blade["ratio"], blade["dbeta"]
    print()
    print("=" * 88)
    print("4. TIP SPEED — compressibility and acoustic signature")
    print("=" * 88)
    print(f"  {'condition':<28}{'rpm':>7}{'V m/s':>8}{'V_tip':>8}"
          f"{'V_hel':>8}{'M_tip':>8}{'M_hel':>8}")
    conds = [("static, WOT, sea level", 0.0, 0.0),
             ("launch, WOT, sea level", V_LAUNCH, 0.0),
             ("best climb, WOT, sea level", None, 0.0),
             ("cruise, 3,000 m", V_CRUISE, CRUISE_ALT),
             ("V_Cmax WOT, 3,000 m", sd.V_CMAX, CRUISE_ALT),
             ("V_D dive, 3,000 m", sd.V_D, CRUISE_ALT)]
    worst = 0.0
    for label, V, h in conds:
        if V is None:
            V = best_climb_speed(blade)[0]
        rho, T, mu = pd.isa(h)
        a = sound_speed(T)
        if label.startswith("cruise"):
            r = level_flight_point(blade, V, h, ratio, dbeta)
        else:
            r = equilibrium_rpm(blade, V, h, ratio, dbeta, throttle=1.0)
        if r is None:
            print(f"  {label:<28}   no equilibrium (propeller cannot be driven here)")
            continue
        vt = 2.0 * math.pi * r["n"] * blade["R"]
        vh = math.hypot(vt, V)
        worst = max(worst, vh / a)
        print(f"  {label:<28}{r['rpm']:7,.0f}{V:8.1f}{vt:8.1f}{vh:8.1f}"
              f"{vt/a:8.3f}{vh/a:8.3f}")
    print(f"\n  Worst helical tip Mach in the envelope {worst:.3f} against the"
          f" {M_TIP_GATE:.2f} design gate:")
    print(f"     {'PASS' if worst <= M_TIP_GATE else 'FAIL'} —"
          f" margin {M_TIP_GATE-worst:+.3f}. Compressibility is not a driver on this")
    print("     propeller. Drag divergence for a 12%-thick propeller section sits near")
    print("     M 0.8 (Raymer, propeller sizing); nothing here approaches it.")
    cr = ev["cruise"]
    vt_cr = 2.0 * math.pi * cr["n"] * blade["R"]
    bpf = blade["B"] * cr["n"]
    print(f"\n  ACOUSTIC SIGNATURE — a statement, not a computed spectrum.")
    print(f"     cruise tip speed {vt_cr:.1f} m/s, blade passage frequency"
          f" {bpf:.0f} Hz ({blade['B']} x {cr['rpm']:,.0f} rpm)")
    print(f"     Loading and thickness noise from a light propeller scale on high powers")
    print(f"     of tip speed (fifth to sixth for loading noise, higher for thickness),")
    print(f"     so tip speed is the single most effective acoustic design variable.")
    print(f"     {vt_cr:.0f} m/s is a conventional, NOT a quiet, tip speed. The 2.2:1")
    print(f"     geared option in the trade above reaches roughly 120 m/s, of order 8 dB")
    print(f"     quieter on that scaling, at a 9% range cost. No acoustic REQUIREMENT")
    print(f"     exists in this package for the number to be measured against, and this")
    print(f"     module does not invent one. It states the trade and leaves it open.")
    return worst


# ──────────────────────────── 10. climb, and the speeds that matter, by search
def rate_of_climb(blade, V, h, m=MTOW, throttle=1.0):
    """RoC from the ACTUAL propeller thrust at the WOT equilibrium, not from an
    assumed efficiency times an assumed available power."""
    r = equilibrium_rpm(blade, V, h, blade["ratio"], blade["dbeta"],
                        throttle=throttle, m=m)
    if r is None:
        return None, None
    D, _, _, _ = thrust_required(V, h, m=m)
    return V * (r["T"] - D) / (m * G0), r


_CLIMB_CACHE = {}


def _bkey(blade):
    """A cache key that identifies the PROPELLER. The caches below were keyed on
    altitude and mass alone, which was silently correct only while every caller
    used the single adopted blade; the moment a second propeller is asked for a
    climb or a best-range speed, the first one's answer comes back. Keyed on the
    geometry that defines the blade, it cannot happen."""
    return (blade["ratio"], blade["B"], round(blade["D"], 6),
            round(blade["dbeta"], 9))


def best_climb_speed(blade, h=0.0, m=MTOW):
    """Speed for maximum rate of climb, by search over layer 1's polar."""
    key = (_bkey(blade), round(h, 1), round(m, 3))
    if key in _CLIMB_CACHE:
        return _CLIMB_CACHE[key]
    vs = pd.stall_speed(m, pd.isa(h)[0], sd.CLMAX)
    best = (None, None, None)
    V = 1.10 * vs
    while V <= 2.15 * vs:
        roc, r = rate_of_climb(blade, V, h, m=m)
        if roc is not None and (best[0] is None or roc > best[0]):
            best = (roc, V, r)
        V += 1.0
    _CLIMB_CACHE[key] = (best[1], best[0], best[2])
    return _CLIMB_CACHE[key]


_SPEED_CACHE = {}


def best_speeds(blade, h=CRUISE_ALT, m=MTOW, vlo=None, vhi=None):
    """
    Best-range and best-endurance speeds, FOUND BY SEARCH.

    The classical answers — best endurance at maximum C_L^1.5/C_D, best range at
    maximum L/D — hold only for a constant propeller efficiency and a constant
    BSFC. Neither is constant here: efficiency varies with advance ratio and BSFC
    varies with load and rpm, and both vary in the same direction as speed. So
    the speeds are searched on the real fuel flow, and the classical points are
    printed alongside to show how far they move.
    """
    key = (_bkey(blade), round(h, 1), round(m, 3), vlo, vhi)
    if key in _SPEED_CACHE:
        return _SPEED_CACHE[key]
    rho, _, _ = pd.isa(h)
    vs = pd.stall_speed(m, rho, sd.CLMAX)
    vlo = vlo if vlo is not None else 1.15 * vs
    vhi = vhi if vhi is not None else sd.V_CMAX
    pts = []
    V = vlo
    while V <= vhi + 1e-9:
        r = level_flight_point(blade, V, h, blade["ratio"], blade["dbeta"], m=m)
        if r is not None and r["feasible"]:
            pts.append((V, r))
        V += 0.5
    if not pts:
        _SPEED_CACHE[key] = None
        return None
    best_end = max(pts, key=lambda p: 1.0 / p[1]["mdot"])
    best_rng = max(pts, key=lambda p: p[0] / p[1]["mdot"])
    _SPEED_CACHE[key] = dict(points=pts, endurance=best_end, range=best_rng,
                             v_stall=vs)
    return _SPEED_CACHE[key]


def classical_speeds(h=CRUISE_ALT, m=MTOW):
    """Where the textbook says those speeds should be, on layer 1's polar."""
    rho, _, mu = pd.isa(h)
    out = {}
    for tag, expo in (("L/D max", 0.0), ("CL^1.5/CD max", 1.5)):
        best = None
        V = 15.0
        while V <= 45.0:
            CD0, k, _, _ = pd.drag_polar(V, rho, mu, stores=True)
            q = 0.5 * rho * V * V
            CL = m * G0 / (q * S_REF)
            CD = CD0 + k * CL * CL
            f = (CL / CD) if expo == 0.0 else (CL ** 1.5 / CD)
            if best is None or f > best[1]:
                best = (V, f)
            V += 0.1
        out[tag] = best
    return out


def matching_report():
    blade, ev = selected()
    ratio, dbeta = blade["ratio"], blade["dbeta"]
    print()
    print("=" * 88)
    print("5. PROP/ENGINE MATCHING — where absorbed power meets available power")
    print("=" * 88)
    print("  ENGINE MODEL. Anchors: rated power and rated speed are the manufacturer's,")
    print("  imported from layer 1. The SHAPE of the curve between them is ASSUMED and")
    print("  is the single largest modelling liberty in this file. It is not typed as a")
    print("  polynomial: two conditions are stated — brake power peaks at rated speed,")
    print(f"  brake torque peaks at {N_TORQUE_FRAC:.0%} of rated speed — and solving them"
          f" FIXES the")
    print(f"  cubic. Resulting coefficients a {PWR_A:.3f}, b {PWR_B:.3f},"
          f" c {PWR_C:.3f}; the implied")
    Qr = eng_torque_wot(ENG_N_RATED, 0.0)
    Qp = eng_torque_wot(N_TORQUE_FRAC * ENG_N_RATED, 0.0)
    print(f"  torque rise to the peak is {Qp/Qr-1:+.1%}, which a dyno sheet can confirm")
    print(f"  or destroy in an afternoon.")
    print(f"\n  {'rpm':>7}{'P_wot SL':>11}{'Q SL':>9}{'P_wot 3km':>11}{'Q 3km':>9}"
          f"{'P_fric':>9}{'P_acc':>8}{'usable SL':>11}")
    for rpm in (2000, 3000, 4000, 5000, 5500, 6000, 6500, 7000):
        n = rpm / 60.0
        print(f"  {rpm:7,d}{eng_power_wot(n,0.0):11,.0f}"
              f"{eng_torque_wot(n,0.0):9.2f}{eng_power_wot(n,CRUISE_ALT):11,.0f}"
              f"{eng_torque_wot(n,CRUISE_ALT):9.2f}{friction_power(n):9,.0f}"
              f"{P_ACCESSORY:8,.0f}"
              f"{eng_power_wot(n,0.0)-P_ACCESSORY:11,.0f}")
    print("  Units: power W, torque N.m. 'usable' is WOT brake power less the continuous")
    print("  accessory load. Below about 1,600 rpm the engine cannot carry the")
    print("  accessories at all, which is why the equilibrium solver brackets its root")
    print("  rather than assuming one exists.")

    print(f"\n  ABSORBED vs AVAILABLE at wide-open throttle")
    for label, V, h in (("launch, sea level", V_LAUNCH, 0.0),
                        ("cruise speed, 3,000 m", V_CRUISE, CRUISE_ALT)):
        print(f"\n     {label} (V = {V:.2f} m/s)")
        print(f"     {'rpm':>7}{'absorbed W':>12}{'available W':>13}{'thrust N':>10}"
              f"{'J':>7}{'eta':>8}{'stalled':>9}")
        for rpm in (3000, 4000, 5000, 5500, 6000, 6500, 7000):
            n = rpm / 60.0
            rho_h, _, mu_h = pd.isa(h)
            r = prop_shaft_power(blade, V, rho_h, mu_h, n, ratio, dbeta)
            avail = eng_power_wot(n, h) - P_ACCESSORY
            print(f"     {rpm:7,d}{r['P_crank']:12,.0f}{avail:13,.0f}{r['T']:10.1f}"
                  f"{r['J']:7.3f}{r['eta']:8.4f}{r['n_stall']:9d}")

    print(f"\n  EQUILIBRIUM OPERATING POINTS")
    print(f"     {'condition':<30}{'rpm':>7}{'thr':>6}{'J':>7}{'eta':>8}"
          f"{'T N':>8}{'P_sh W':>9}{'load':>7}{'BSFC':>8}")
    vcl, roc_sl, rcl = best_climb_speed(blade, 0.0)
    vcl3, roc3, rcl3 = best_climb_speed(blade, CRUISE_ALT)
    pts = []
    st = equilibrium_rpm(blade, 0.0, 0.0, ratio, dbeta, throttle=1.0)
    la = equilibrium_rpm(blade, V_LAUNCH, 0.0, ratio, dbeta, throttle=1.0)
    vm = equilibrium_rpm(blade, sd.V_CMAX, CRUISE_ALT, ratio, dbeta, throttle=1.0)
    cr = ev["cruise"]
    for label, r in (("static, WOT, sea level", st),
                     (f"launch {V_LAUNCH:.1f} m/s, WOT, SL", la),
                     (f"best climb {vcl:.0f} m/s, WOT, SL", rcl),
                     (f"best climb {vcl3:.0f} m/s, WOT, 3 km", rcl3),
                     (f"cruise {V_CRUISE:.0f} m/s, 3 km, trimmed", cr),
                     (f"V_Cmax {sd.V_CMAX:.0f} m/s, WOT, 3 km", vm)):
        if r is None:
            print(f"     {label:<30}  no equilibrium")
            continue
        thr = r.get("throttle", 1.0)
        Psh = r.get("P_shaft", r["P_crank"] + P_ACCESSORY)
        print(f"     {label:<30}{r['rpm']:7,.0f}{thr:6.2f}{r['J']:7.3f}"
              f"{r['eta']:8.4f}{r['T']:8.1f}{Psh:9,.0f}"
              f"{r.get('load_frac',0):7.2f}{r.get('bsfc',0):8.4f}"
              f"{'  OVER' if thr > 1.0 + 1e-9 else ''}")
    print(f"     A row marked OVER needs more than the full throttle range and is NOT an")
    print(f"     operating point — it is an extrapolation printed so the shortfall can be")
    print(f"     read. The WOT rows are wide-open-throttle EQUILIBRIA (absorbed = available")
    print(f"     at that rpm); an equilibrium exists at speeds the aeroplane cannot hold in")
    print(f"     level flight, because nothing in a WOT equilibrium requires thrust to")
    print(f"     equal drag. Level-flight feasibility is section 7's table and section 8's")
    print(f"     maximum level speed, {max_level_speed(blade, CRUISE_ALT, MTOW):.2f} m/s at"
          f" {CRUISE_ALT:,.0f} m at {MTOW:.2f} kg.")
    print(f"\n     Rate of climb, sea level, at {vcl:.0f} m/s: {roc_sl:.2f} m/s")
    print(f"     Rate of climb, {CRUISE_ALT:,.0f} m, at {vcl3:.0f} m/s:  {roc3:.2f} m/s")
    return dict(static=st, launch=la, climb_sl=(vcl, roc_sl, rcl),
                climb_cr=(vcl3, roc3, rcl3), vmax=vm)


# ─────────────────────── 11. the mission, recomputed on the real prop and fuel
# The structure is layer 1's — start, climb, loiter, reserve, then cruise on
# what is left — so that the answers are directly comparable. What changes is
# what fills it in: the propeller efficiency at each condition comes from the
# BEMT map, the fuel flow from the Willans line at the actual rpm and load, and
# the accessory load is charged against the crankshaft where layer 1 charges it
# nowhere. Every leg can also be forced to a constant eta and a constant BSFC,
# which is how the sensitivity table and the replication of the published
# figures are produced by the SAME code path.
GROUND_RUN_S = 600.0      # s of pre-launch running, ASSUMED (warm-up, checks,
                          # RF payload live) — layer 1 allows a flat 0.10 kg
GROUND_LOAD = 0.30        # ASSUMED fraction of WOT during the ground run
GROUND_RPM = 3000.0
LOITER_S = 1800.0         # 30 min over target — layer 1's mission
RESERVE_FRAC = 0.15       # layer 1's reserve rule
CLIMB_BANDS = 6
# The service-ceiling definition now lives in layer 1, which computes its own
# ceiling on its own polar, so it is IMPORTED here rather than restated. It was
# a local 0.5 until layer 1 needed the same number; two files agreeing by
# coincidence is the defect this package was built to remove.
SERVICE_CEILING_ROC = pd.SERVICE_CEILING_ROC
                          # (FAR/CS light-aircraft practice: 100 ft/min)
RADIUS_PUB_L1_KM = 276.0  # km, the radius layer 1 published before the mass
                          # re-baseline; fischer26m_pd.py still cites it in
                          # performance_report() as "the 276 km this file used
                          # to publish". Historical citation, not an input.


def _cruise_point(blade, V, h, m, eta, bsfc_c, accessories):
    """One level-flight point, either from the models or from forced constants."""
    T, P_thrust, CL, LD = thrust_required(V, h, m=m)
    P_acc = P_ACCESSORY if accessories else 0.0
    if eta is None:
        r = level_flight_point(blade, V, h, blade["ratio"], blade["dbeta"], m=m)
        if r is None:
            return None
        P_shaft = r["P_crank"] + P_acc
        if bsfc_c is None:
            mdot = fuel_flow(P_shaft, r["n_crank"])
            b = bsfc(P_shaft, r["n_crank"])
        else:
            mdot = bsfc_c / 3.6e6 * P_shaft
            b = bsfc_c
        feas = (P_shaft <= eng_power_wot(r["n_crank"], h))
        return dict(V=V, T=T, LD=LD, eta=r["eta"], rpm=r["rpm"], P_shaft=P_shaft,
                    mdot=mdot, bsfc=b, feasible=feas)
    P_shaft = P_thrust / eta + P_acc
    b = bsfc_c if bsfc_c is not None else pd.ENG_BSFC_PARTIAL
    return dict(V=V, T=T, LD=LD, eta=eta, rpm=float("nan"), P_shaft=P_shaft,
                mdot=b / 3.6e6 * P_shaft, bsfc=b,
                feasible=(P_shaft <= pd.power_available(h)))


def _climb_leg(blade, m, eta, bsfc_c, accessories):
    """Time, fuel and distance to climb to cruise altitude."""
    P_acc = P_ACCESSORY if accessories else 0.0
    t = fuel = dist = 0.0
    dh = CRUISE_ALT / CLIMB_BANDS
    ok = True
    for i in range(CLIMB_BANDS):
        h = (i + 0.5) * dh
        if eta is None:
            # The best-climb speed is searched once, at MTOW; the mass falls by
            # under half a kilogram during the climb and the optimum speed moves
            # by less than the 1 m/s search step, so re-searching it at every
            # band would cost twenty seconds to change nothing.
            V = best_climb_speed(blade, h, m=MTOW)[0]
            roc, r = rate_of_climb(blade, V, h, m=m)
            if roc is None or roc <= 0.0:
                ok = False
                break
            P_shaft = r["P_crank"] + P_acc
            md = (bsfc_c / 3.6e6 * P_shaft) if bsfc_c is not None \
                else fuel_flow(P_shaft, r["n_crank"])
        else:
            rho, _, mu = pd.isa(h)
            vs = pd.stall_speed(m, rho, sd.CLMAX)
            best = None
            V = 1.10 * vs
            while V <= 2.15 * vs:
                Pa = (pd.power_available(h) - P_acc) * eta
                Dg, Pr, _, _ = thrust_required(V, h, m=m)
                roc_ = (Pa - Pr) / (m * G0)
                if best is None or roc_ > best[0]:
                    best = (roc_, V, Pa / eta + P_acc)
                V += 1.0
            roc, V = best[0], best[1]
            if roc <= 0.0:
                ok = False
                break
            P_shaft = pd.power_available(h)
            b = bsfc_c if bsfc_c is not None else pd.ENG_BSFC_PARTIAL
            md = b / 3.6e6 * P_shaft
        dt = dh / roc
        t += dt
        fuel += md * dt
        dist += V * dt * math.sqrt(max(0.0, 1.0 - (roc / V) ** 2))
        m -= md * dt
    return dict(t=t, fuel=fuel, dist=dist, ok=ok)


def mission(blade, eta=None, bsfc_c=None, accessories=True, V_cr=None,
            fuel_total=None, m0=MTOW):
    """
    The whole mission. eta=None uses the BEMT map, bsfc_c=None uses the Willans
    line; supplying either forces it constant, which is how layer 1's published
    figures are reproduced inside this same code path.
    """
    V_cr = V_CRUISE if V_cr is None else V_cr
    fuel_total = pd.FUEL_MASS if fuel_total is None else fuel_total
    fuel_total -= blade["drive_mass"]
    P_acc = P_ACCESSORY if accessories else 0.0

    # start, taxi, launch
    if eta is None and bsfc_c is None:
        n_g = GROUND_RPM / 60.0
        P_g = GROUND_LOAD * eng_power_wot(n_g, 0.0) + P_acc
        f_start = fuel_flow(P_g, n_g) * GROUND_RUN_S
    else:
        b = bsfc_c if bsfc_c is not None else pd.ENG_BSFC_PARTIAL
        P_g = GROUND_LOAD * ENG_P_RATED + P_acc
        f_start = b / 3.6e6 * P_g * GROUND_RUN_S

    m = m0 - f_start
    cl = _climb_leg(blade, m, eta, bsfc_c, accessories)
    m -= cl["fuel"]

    # loiter over target, at the best-endurance speed at cruise altitude
    if eta is None:
        bs = best_speeds(blade, CRUISE_ALT, m=MTOW)
        V_loit = bs["endurance"][0] if bs else V_cr
    else:
        V_loit = classical_speeds(CRUISE_ALT, m)["CL^1.5/CD max"][0]
    lp = _cruise_point(blade, V_loit, CRUISE_ALT, m, eta, bsfc_c, accessories)
    f_loiter = lp["mdot"] * LOITER_S if lp else float("nan")

    f_reserve = RESERVE_FRAC * fuel_total
    f_cruise = fuel_total - f_start - cl["fuel"] - f_loiter - f_reserve

    # cruise: integrate specific range down the burn rather than assuming a
    # constant L/D, a constant efficiency and a constant BSFC as Breguet does
    #
    # WHY THIS LOOP CARRIES A DIAGNOSIS. A mission that does not close returns
    # zero range, and a zero range is not a small number — it is a statement that
    # the aeroplane cannot fly the leg. Returning the bare zero let a caller
    # divide by it, and, worse, let a report print "0 km" as though it were a
    # radius. The loop now records WHICH constraint stopped it and the two
    # numbers that failed the comparison, and every caller must read `ok` before
    # it reads `radius_m`.
    NSTEP = 10
    m_c = m - f_loiter
    m_first = m_c - 0.5 * f_cruise / NSTEP if f_cruise > 0.0 else m_c
    R = 0.0
    E = 0.0
    fail = None
    limit = None
    ok = True
    if not cl["ok"]:
        ok, fail = False, "climb: no positive rate of climb to cruise altitude"
    elif lp is None:
        ok, fail = False, (f"loiter: no level-flight solution at "
                           f"{V_loit:.1f} m/s at {CRUISE_ALT:,.0f} m")
    elif not (f_cruise > 0.0):
        ok, fail = False, ("fuel: start, climb, loiter and reserve consume the "
                           "whole tank — nothing is left for cruise")
    if ok:
        dm = f_cruise / NSTEP
        for i in range(NSTEP):
            m_step = m_c - dm / 2.0
            p = _cruise_point(blade, V_cr, CRUISE_ALT, m_step, eta,
                              bsfc_c, accessories)
            if p is None:
                ok = False
                fail = (f"cruise: the propeller makes no level-flight solution "
                        f"at {V_cr:.1f} m/s at {CRUISE_ALT:,.0f} m")
                limit = dict(step=i, m=m_step, V=V_cr)
                break
            if not p["feasible"]:
                # power-limited: the shaft power the aeroplane needs at this
                # speed, altitude and mass exceeds what the engine can make.
                P_av = (eng_power_wot(p["rpm"] / 60.0, CRUISE_ALT)
                        if eta is None else pd.power_available(CRUISE_ALT))
                ok = False
                fail = (f"cruise: power-limited at {V_cr:.1f} m/s at "
                        f"{CRUISE_ALT:,.0f} m — needs {p['P_shaft']:,.0f} W of "
                        f"shaft power against {P_av:,.0f} W available")
                limit = dict(step=i, m=m_step, V=V_cr, P_need=p["P_shaft"],
                             P_avail=P_av, deficit=p["P_shaft"] - P_av,
                             eta=p["eta"], LD=p["LD"], P_acc=P_acc)
                break
            R += p["V"] / p["mdot"] * dm
            E += dm / p["mdot"]
            m_c -= dm
    return dict(f_start=f_start, climb=cl, f_loiter=f_loiter, V_loiter=V_loit,
                f_reserve=f_reserve, f_cruise=f_cruise, fuel_total=fuel_total,
                range_m=R, cruise_time_s=E, radius_m=0.5 * R,
                m_cruise_start=m_c, m_cruise_first=m_first,
                ok=ok, fail=fail, limit=limit, V_cr=V_cr, loiter_point=lp)


# ── reading a mission result: a radius only exists if the mission closed ──────
NO_RANGE = "  no range at this condition"


def radius_km(mi):
    """Radius in km, or None if the mission does not close. There is no such
    thing as a zero-kilometre radius: the aeroplane either flies the leg or it
    does not, and the caller has to say which."""
    return mi["radius_m"] / 1000.0 if mi["ok"] else None


def fmt_radius(mi, w=11):
    return f"{radius_km(mi):{w}.0f}" if mi["ok"] else f"{'—':>{w}}"


def fmt_hours(mi, hours, w=9):
    return f"{hours:{w}.2f}" if mi["ok"] else f"{'—':>{w}}"


def max_level_speed(blade, h=CRUISE_ALT, m=MTOW, lo=15.0, hi=45.0):
    """Highest speed at which the propeller and engine can hold level flight,
    by bisection on the throttle-<=1 feasibility of level_flight_point."""
    r_lo = level_flight_point(blade, lo, h, blade["ratio"], blade["dbeta"], m=m)
    if r_lo is None or not r_lo["feasible"]:
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        r = level_flight_point(blade, mid, h, blade["ratio"], blade["dbeta"], m=m)
        if r is not None and r["feasible"]:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-3:
            break
    return lo


_ACH_CACHE = {}


def achievable_cruise(blade, m=MTOW, h=CRUISE_ALT):
    """
    The level-flight point the aeroplane can actually HOLD, and the speed of it.

    The design cruise speed is the natural place to quote an efficiency, a BSFC
    or a load fraction — but only if the aeroplane can fly there. At the
    re-baselined mass it cannot (section 8), and quoting a throttle setting above
    1.0 as an operating point would be exactly the kind of number this package
    exists to stop. So: the design cruise point if it is inside the envelope,
    otherwise the point at the searched best-range speed, with a flag saying
    which was used. Callers must print the speed.
    """
    key = (_bkey(blade), round(m, 3), round(h, 1))
    if key in _ACH_CACHE:
        return _ACH_CACHE[key]
    cr = level_flight_point(blade, V_CRUISE, h, blade["ratio"], blade["dbeta"], m=m)
    if cr is not None and cr["feasible"]:
        _ACH_CACHE[key] = (V_CRUISE, cr, True)
        return _ACH_CACHE[key]
    bs = best_speeds(blade, h, m=m)
    if bs is None:
        _ACH_CACHE[key] = (None, None, False)
        return _ACH_CACHE[key]
    V = bs["range"][0]
    _ACH_CACHE[key] = (V, bs["range"][1], False)
    return _ACH_CACHE[key]


def max_mass_at_speed(blade, V, h=CRUISE_ALT, lo=20.0, hi=80.0):
    """Heaviest mass that can hold level flight at V and h. Returns None if even
    the light end is power-limited."""
    r = level_flight_point(blade, V, h, blade["ratio"], blade["dbeta"], m=lo)
    if r is None or not r["feasible"]:
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        r = level_flight_point(blade, V, h, blade["ratio"], blade["dbeta"], m=mid)
        if r is not None and r["feasible"]:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-3:
            break
    return lo


# The search bracket for max_alt_at_speed. It used to default to CRUISE_ALT,
# which made the function incapable of returning an answer ABOVE the cruise
# altitude: at any speed the aeroplane could actually hold there, the bisection
# converged onto its own ceiling and reported "2,999 m, -1 m against the cruise
# altitude" — a bracket artefact printed as a 1 m shortfall in R-PROP-5 and in
# UF-10. The bracket is now taken above the absolute ceiling so the answer is
# the aeroplane's, not the search's. selfcheck() asserts the returned altitude
# is strictly inside the bracket, so a truncated answer fails the file instead
# of being published as a finding.
ALT_SEARCH_CEILING = 8000.0      # m, comfortably above the absolute ceiling


def max_alt_at_speed(blade, V, m=MTOW, lo=0.0, hi=None):
    """Highest altitude at which V can be held in level flight at mass m."""
    hi = ALT_SEARCH_CEILING if hi is None else hi
    r = level_flight_point(blade, V, lo, blade["ratio"], blade["dbeta"], m=m)
    if r is None or not r["feasible"]:
        return None
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        r = level_flight_point(blade, V, mid, blade["ratio"], blade["dbeta"], m=m)
        if r is not None and r["feasible"]:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1.0:
            break
    return lo


def ceiling(blade, m=MTOW, roc_target=0.0, lo=0.0, hi=8000.0):
    """Altitude at which the best rate of climb falls to roc_target. 0.5 m/s is
    the conventional service-ceiling definition; 0.0 is the absolute ceiling."""
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        _, roc, _ = best_climb_speed(blade, round(mid, 1), m=m)
        if roc is not None and roc > roc_target:
            lo = mid
        else:
            hi = mid
        if hi - lo < 5.0:
            break
    return lo


def performance_report():
    blade, ev = selected()
    print()
    print("=" * 88)
    print("8. PERFORMANCE RECOMPUTED — layer 1's mission, on the real propeller")
    print("=" * 88)
    print("  Layer 1's mission structure is kept exactly: start, climb, 30 min loiter,")
    print("  15% reserve, cruise on what is left, radius = range/2. What changes is what")
    print("  fills it in. The ladder below adds one correction at a time so that each is")
    print("  attributable. A rung that returns a dash did not close: there is no such")
    print("  thing as a zero-kilometre radius, and the reason is printed under the table.")

    rungs = [
        (f"as published: eta {ETA_PUB_L1:.2f}, BSFC {BSFC_PUB_L1:.2f},"
         f" accessories free",
         dict(eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1, accessories=False)),
        (f"+ accessory load charged to the crankshaft",
         dict(eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1, accessories=True)),
        (f"+ computed propeller efficiency (BEMT map), not {ETA_PUB_L1:.2f}",
         dict(eta=None, bsfc_c=BSFC_PUB_L1, accessories=True)),
        (f"+ computed BSFC (Willans line), not {BSFC_PUB_L1:.2f}",
         dict(eta=None, bsfc_c=None, accessories=True)),
    ]
    print(f"\n  AT THE DESIGN CRUISE SPEED, V = {V_CRUISE:.0f} m/s at"
          f" {CRUISE_ALT:,.0f} m, {MTOW:.2f} kg")
    print(f"  {'':<52}{'radius km':>11}{'endur h':>9}{'cruise kg':>11}")
    prev = None
    results = []
    for label, kw in rungs:
        mi = mission(blade, **kw)
        results.append((label, mi))
        # A rung that does not close has no radius, so it has no delta either.
        # Dividing by the previous rung is only meaningful when both closed.
        if mi["ok"] and prev is not None and prev > 0.0:
            delta = f"  ({mi['radius_m']/prev-1:+.1%})"
        else:
            delta = ""
        print(f"  {label:<52}{fmt_radius(mi)}"
              f"{fmt_hours(mi, mi['cruise_time_s']/3600)}"
              f"{mi['f_cruise']:11.2f}{delta}")
        prev = mi["radius_m"] if mi["ok"] else None
    for label, mi in results:
        if not mi["ok"]:
            print(f"     — {label.strip('+ ')}")
            print(f"       DOES NOT CLOSE: {mi['fail']}")

    # ── the headline: why the ladder collapses at the design cruise speed ─────
    broken = [r for r in results if not r[1]["ok"]]
    if broken:
        first = broken[0][1]
        vmax = max_level_speed(blade, CRUISE_ALT, MTOW)
        mmax = max_mass_at_speed(blade, V_CRUISE, CRUISE_ALT)
        hmax = max_alt_at_speed(blade, V_CRUISE, MTOW)
        cr_lfp = level_flight_point(blade, V_CRUISE, CRUISE_ALT,
                                    blade["ratio"], blade["dbeta"], m=MTOW)
        print()
        print("  " + "-" * 84)
        print(f"  NO RANGE AT THIS CONDITION — THE AIRCRAFT CANNOT FLY THIS RUNG")
        print("  " + "-" * 84)
        print(f"     {len(broken)} of the {len(results)} rungs above return no radius, and"
              f" the reason is not arithmetic.")
        print(f"     At the re-baselined {MTOW:.2f} kg the aeroplane is POWER-LIMITED at"
              f" the design cruise")
        print(f"     speed: it cannot HOLD {V_CRUISE:.0f} m/s at {CRUISE_ALT:,.0f} m at"
              f" wide-open throttle, let alone")
        print(f"     cruise there for four hours.")
        if first["limit"]:
            L = first["limit"]
            print(f"\n     At the first cruise step ({L['m']:.2f} kg):")
            print(f"       shaft power needed        {L['P_need']:8,.0f} W"
                  f"   (propeller + {L['P_acc']:,.0f} W accessories)")
            print(f"       engine can make           {L['P_avail']:8,.0f} W"
                  f"   at {CRUISE_ALT:,.0f} m")
            print(f"       deficit                   {L['deficit']:8,.0f} W"
                  f"   ({L['deficit']/L['P_avail']:.1%} of what is available)")
        if cr_lfp is not None:
            print(f"\n     Full model at the same point: the propeller needs"
                  f" {cr_lfp['throttle']:.3f} of the")
            print(f"     throttle range to hold {V_CRUISE:.0f} m/s — i.e."
                  f" {cr_lfp['throttle']-1:+.1%} more than exists.")
        print(f"\n     THE THREE NUMBERS THAT BOUND IT, all at {CRUISE_ALT:,.0f} m unless"
              f" stated:")
        if vmax is not None:
            print(f"       {'maximum level speed at '+format(MTOW,'.2f')+' kg':<38}"
                  f"{vmax:8.2f} m/s"
                  f"   ({vmax-V_CRUISE:+.2f} m/s against the design cruise)")
        if mmax is not None:
            print(f"       {'heaviest mass that holds '+format(V_CRUISE,'.0f')+' m/s':<38}"
                  f"{mmax:8.2f} kg"
                  f"   ({mmax-MTOW:+.2f} kg against MTOW)")
        if hmax is not None:
            print(f"       {'highest altitude holding '+format(V_CRUISE,'.0f')+' m/s':<38}"
                  f"{hmax:8,.0f} m"
                  f"     ({hmax-CRUISE_ALT:+,.0f} m against the cruise altitude)")
        if mmax is not None:
            mi_last = results[-1][1]
            m_cs = mi_last["m_cruise_start"]
            burn = m_cs - mmax
            f_cr = mi_last["f_cruise"]
            print(f"\n     Cruise starts at {m_cs:.2f} kg, after the ground run, the climb"
                  f" and the loiter.")
            print(f"     It would have to burn a further {burn:.2f} kg — "
                  f"{burn/f_cr:.0%} of the {f_cr:.2f} kg cruise")
            print(f"     allowance — before {V_CRUISE:.0f} m/s became available at all,"
                  f" leaving {1-burn/f_cr:.0%} of the")
            print(f"     cruise to be flown at it. A cruise speed reachable only in the last")
            print(f"     {1-burn/f_cr:.0%} of the cruise is not a cruise speed.")
        print(f"\n     THIS IS A REQUIREMENTS FAILURE, NOT A MODEL FAILURE. V_CRUISE ="
              f" {V_CRUISE:.0f} m/s is")
        print(f"     carried in fischer26m_sd.py:129 as 'design cruise, from layer 1', a")
        print(f"     requirement written against the {pd.MASS_BASELINE_L1:.2f} kg baseline."
              f" The mass has since been")
        print(f"     re-baselined to {MTOW:.2f} kg ({MTOW/pd.MASS_BASELINE_L1-1:+.0%}) and the"
              f" alternator has been charged")
        print(f"     to the crankshaft ({P_ACCESSORY:,.0f} W,"
              f" {P_ACCESSORY/pd.power_available(CRUISE_ALT):.0%} of everything the engine"
              f" makes at")
        print(f"     {CRUISE_ALT:,.0f} m). Neither change was fed back into the cruise"
              f" speed. See R-PROP-5.")

    # ── the mission that DOES close: flown at the searched best-range speed ───
    bs = best_speeds(blade, CRUISE_ALT, m=MTOW)
    v_best = bs["range"][0] if bs else None
    mi_best = mission(blade, V_cr=v_best) if v_best is not None else None
    mi = results[-1][1]
    flown = mi if mi["ok"] else mi_best
    print()
    _same = abs(flown["V_cr"] / V_CRUISE - 1) < 0.01
    print(f"  THE MISSION THAT DOES CLOSE — full model, flown at the searched")
    if _same:
        print(f"  best-range speed of {flown['V_cr']:.2f} m/s, which IS the design cruise")
        print(f"  speed of {V_CRUISE:.2f} m/s to {abs(flown['V_cr']/V_CRUISE-1):.2%}."
              f" This line used to say 'rather than")
        print(f"  the design speed'; there is no longer a 'rather than'.")
    else:
        print(f"  best-range speed of {flown['V_cr']:.2f} m/s rather than the design"
              f" {V_CRUISE:.2f} m/s")
    if flown is None or not flown["ok"]:
        print(f"     IT DOES NOT. No cruise speed in the searched band closes the"
              f" mission at")
        print(f"     {MTOW:.2f} kg. {flown['fail'] if flown else ''}")
    else:
        print(f"\n  MISSION FUEL BUDGET, computed")
        print(f"     {'start, taxi, launch':<34}{flown['f_start']:6.2f} kg"
              f"   ({GROUND_RUN_S/60:.0f} min at {GROUND_LOAD:.0%} load,"
              f" {GROUND_RPM:,.0f} rpm)")
        print(f"     {'climb to '+format(CRUISE_ALT,',.0f')+' m':<34}"
              f"{flown['climb']['fuel']:6.2f} kg"
              f"   ({flown['climb']['t']/60:.1f} min,"
              f" {flown['climb']['dist']/1000:.0f} km covered)")
        print(f"     {'30 min loiter at '+format(flown['V_loiter'],'.1f')+' m/s':<34}"
              f"{flown['f_loiter']:6.2f} kg")
        print(f"     {'reserve ('+format(RESERVE_FRAC,'.0%')+')':<34}"
              f"{flown['f_reserve']:6.2f} kg")
        print(f"     {'-> available for cruise':<34}{flown['f_cruise']:6.2f} kg"
              f"   of {flown['fuel_total']:.2f} kg")
        print(f"\n     range {flown['range_m']/1000:,.0f} km, endurance"
              f" {flown['cruise_time_s']/3600:.2f} h in the cruise leg alone;")
        print(f"     radius {flown['radius_m']/1000:,.0f} km on layer 1's convention"
              f" (range/2). The {flown['climb']['dist']/1000:.0f} km covered")
        print(f"     during the climb is NOT credited to it, which is conservative.")
        print(f"     Total time aloft including climb and loiter"
              f" {(flown['cruise_time_s']+flown['climb']['t']+LOITER_S)/3600:.2f} h.")
        if not mi["ok"]:
            print(f"\n     Read that as the answer to 'what can this aeroplane actually"
                  f" do', and the")
            print(f"     dashes in the table above as the answer to 'can it fly the"
                  f" mission as")
            print(f"     specified'. The two are different questions and only one of them"
                  f" closes.")

    # ── climb, recomputed at the re-baselined mass ───────────────────────────
    vcl, roc_sl, _ = best_climb_speed(blade, 0.0)
    vcl3, roc3, _ = best_climb_speed(blade, CRUISE_ALT)
    h_svc = ceiling(blade, MTOW, roc_target=SERVICE_CEILING_ROC)
    h_abs = ceiling(blade, MTOW, roc_target=0.0)
    print(f"\n  CLIMB AND CEILING AT {MTOW:.2f} kg, on the real propeller")
    print(f"     {'best rate, sea level':<34}{roc_sl:6.2f} m/s  at {vcl:.1f} m/s")
    print(f"     {'best rate, '+format(CRUISE_ALT,',.0f')+' m':<34}{roc3:6.2f} m/s"
          f"  at {vcl3:.1f} m/s")
    print(f"     {'time to climb to '+format(CRUISE_ALT,',.0f')+' m':<34}"
          f"{flown['climb']['t']/60:6.1f} min ({flown['climb']['fuel']:.2f} kg,"
          f" {flown['climb']['dist']/1000:.0f} km)")
    print(f"     {'service ceiling ('+format(SERVICE_CEILING_ROC,'.1f')+' m/s)':<34}"
          f"{h_svc:6,.0f} m   ({h_svc-CRUISE_ALT:+,.0f} m above the cruise altitude)")
    print(f"     {'absolute ceiling':<34}{h_abs:6,.0f} m")
    print(f"     The service ceiling is {h_svc-CRUISE_ALT:,.0f} m above the cruise"
          f" altitude the mission is")
    print(f"     flown at. That is not a margin; it is a rounding error. Any hot day, any")
    print(f"     heavier load-out, and the cruise altitude is above the ceiling.")

    r0 = results[0][1]
    if r0["ok"]:
        print(f"\n  WHY RUNG 1 IS NOT EXACTLY LAYER 1's PUBLISHED"
              f" {RADIUS_PUB_L1_KM:.0f} km AT {V_CRUISE:.0f} m/s")
        print(f"     Rung 1 gives {r0['radius_m']/1000:.0f} km on the same assumptions."
              f" Four differences, three of")
        print(f"     them method and one of them the aeroplane:")
        print(f"       - cruise is integrated in {10} mass steps rather than closed in one")
        print(f"         Breguet expression, so L/D is re-evaluated as the fuel burns;")
        print(f"       - the climb is flown at the best-rate speed found by search rather")
        print(f"         than at layer 1's fixed C_L = 0.9;")
        print(f"       - the ground run and the loiter are computed from a stated time and")
        print(f"         load rather than allowed at a flat 0.10 kg and 1.3 kW;")
        print(f"       - and the mass is {MTOW:.2f} kg, not the {pd.MASS_BASELINE_L1:.2f} kg"
              f" the {RADIUS_PUB_L1_KM:.0f} km was flown at.")
        print(f"     The gap is {r0['radius_m']/1000/RADIUS_PUB_L1_KM-1:+.0%}. The last"
              f" bullet is the one that matters: it is")
        print(f"     the only one that is a change to the aircraft rather than to the sums.")
    return results


# ────────────────────────────────────── 6-report. the partial-load fuel map
def fuel_report():
    blade, ev = selected()
    V_ach, cr, at_design = achievable_cruise(blade)
    print()
    print("=" * 88)
    print(f"6. THE PARTIAL-LOAD FUEL MAP — a Willans line, not an assumed"
          f" {BSFC_PUB_L1:.2f}")
    print("=" * 88)
    print("  A two-stroke's fuel consumption at part load is not a free parameter. Brake")
    print("  power is indicated power minus friction, and friction barely cares what the")
    print("  throttle is doing:")
    print("      P_brake = eta_i * mdot_fuel * LHV  -  fmep * V_d * n")
    print("  so   BSFC   = (1 / (eta_i * LHV)) * (1 + P_friction / P_brake)")
    print("  which rises hyperbolically as load falls and is the whole reason a part-load")
    print("  number differs from a published full-load one.")
    print(f"\n  ANCHOR: the manufacturer's {ENG_BSFC_RATED:.3f} kg/kWh, placed at the RATED")
    print(f"  point ({ENG_P_RATED/1000:.2f} kW, {pd.ENG_RPM:,} rpm). Everything else follows.")
    print(f"     swept volume {ENG_DISP*1e6:.0f} cm^3, {ENG_STROKES}-stroke"
          f" (one firing per revolution)")
    print(f"     fuel LHV {FUEL_LHV/1e6:.0f} MJ/kg (layer 1, Jet-A)")
    print(f"     fmep at rated {FMEP_RATED_BAR:.2f} bar ASSUMED,"
          f" {FMEP_SPEED_FRAC:.0%} of it speed-proportional")
    print(f"     -> friction power at rated {friction_power(ENG_N_RATED):,.0f} W")
    print(f"     -> INDICATED efficiency {ETA_IND:.4f}, brake efficiency at rated"
          f" {ENG_P_RATED/(ENG_BSFC_RATED/3.6e6*ENG_P_RATED*FUEL_LHV):.4f}")
    print(f"     A {ETA_IND:.1%} indicated efficiency is low for a spark-ignition engine and")
    print(f"     that is the point: on a two-stroke it also carries the scavenging and")
    print(f"     short-circuiting losses, which is where a 50 cc HFE's fuel goes.")

    print(f"\n  BSFC MAP, kg/kWh. Rows are brake load as a fraction of WOT power at")
    print(f"  that speed; columns are crank speed.")
    rpms = (3500, 4500, 5000, 5500, 6000, 6500, 7000)
    print(f"\n     {'load':>6}", end="")
    for rp in rpms:
        print(f"{rp:>9,}", end="")
    print()
    for load in (0.15, 0.25, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00):
        print(f"     {load:6.0%}", end="")
        for rp in rpms:
            n = rp / 60.0
            Pb = load * eng_power_wot(n, 0.0)
            print(f"{bsfc(Pb, n):9.3f}", end="")
        print()
    print(f"\n     The published 'typical' {ENG_BSFC_RATED:.3f} appears at 100% load."
          f" The {BSFC_PUB_L1:.2f} layer 1")
    lo = None
    for load_i in range(5, 101):
        load = load_i / 100.0
        if bsfc(load * eng_power_wot(cr["n_crank"], 0.0), cr["n_crank"]) <= \
                BSFC_PUB_L1:
            lo = load
            break
    print(f"     assumed at '~50% load' is what this engine would burn at about"
          f" {lo:.0%} load")
    print(f"     at the cruise speed of {cr['rpm']:,.0f} rpm — a much deeper throttle"
          f" setting than")
    print(f"     the aircraft ever uses. The assumption was not conservative; it was wrong")
    print(f"     about where on the map the cruise point sits.")

    print(f"\n  THE ACTUAL CRUISE POINT, from the propeller match")
    if not at_design:
        print(f"     Quoted at {V_ach:.1f} m/s, not the design {V_CRUISE:.0f} m/s: at"
              f" {MTOW:.2f} kg the design")
        print(f"     cruise speed is outside the power envelope at {CRUISE_ALT:,.0f} m"
              f" (section 8), so")
        print(f"     there is no cruise point there to quote.")
    print(f"     {'speed':<34}{V_ach:8.1f} m/s at {CRUISE_ALT:,.0f} m, {MTOW:.2f} kg")
    print(f"     {'crank speed':<34}{cr['rpm']:8,.0f} rpm")
    print(f"     {'shaft power (prop + accessories)':<34}{cr['P_shaft']:8,.0f} W"
          f"   ({cr['P_crank']:,.0f} + {P_ACCESSORY:,.0f})")
    print(f"     {'WOT power available at that speed':<34}"
          f"{eng_power_wot(cr['n_crank'], CRUISE_ALT):8,.0f} W  at {CRUISE_ALT:,.0f} m")
    print(f"     {'load fraction':<34}{cr['load_frac']:8.1%}")
    print(f"     {'fraction of SEA-LEVEL rated power':<34}"
          f"{cr['P_shaft']/ENG_P_RATED:8.1%}")
    print(f"     {'BSFC':<34}{cr['bsfc']:8.4f} kg/kWh")
    print(f"     {'fuel flow':<34}{cr['mdot']*3600:8.3f} kg/h")
    print(f"\n     Against layer 1's conservative {BSFC_PUB_L1:.3f}:"
          f" {cr['bsfc']/BSFC_PUB_L1-1:+.1%}.")
    print(f"     Against the {pd.ENG_BSFC_PARTIAL:.3f} layer 1 now carries (this module's"
          f" own earlier")
    print(f"     answer, imported back upstream): {cr['bsfc']/pd.ENG_BSFC_PARTIAL-1:+.1%}"
          f" — see UF-1.")
    print(f"     Against the published full-load {ENG_BSFC_RATED:.3f}:"
          f" {cr['bsfc']/ENG_BSFC_RATED-1:+.1%}.")
    print(f"     Layer 1's own comment describes the cruise point as '~50% load'."
          f" It is not: at")
    print(f"     {CRUISE_ALT:,.0f} m the engine has only"
          f" {pd.power_available(CRUISE_ALT):,.0f} W to give, and the propeller plus")
    print(f"     the accessories want {cr['P_shaft']:,.0f} W of it —"
          f" {cr['load_frac']:.0%}, not 50%. The engine is")
    print(f"     working much harder at altitude than layer 1's sea-level ratio suggests,")
    print(f"     which is good for BSFC and bad for climb margin. Both show up below.")
    return cr


# ─────────────────────── 7-report. best-range and best-endurance speeds, by search
def speeds_report():
    blade, ev = selected()
    print()
    print("=" * 88)
    print("7. BEST-RANGE AND BEST-ENDURANCE SPEEDS — searched, not assumed")
    print("=" * 88)
    print("  The classical results (best range at max L/D, best endurance at max")
    print("  C_L^1.5/C_D) assume a constant propeller efficiency and a constant BSFC.")
    print("  Neither holds here: efficiency falls away from the design advance ratio and")
    print("  BSFC rises as the throttle closes, and both move with speed. So the speeds")
    print("  are found by search on the actual fuel flow.")
    bs = best_speeds(blade, CRUISE_ALT, m=MTOW)
    cls = classical_speeds(CRUISE_ALT, MTOW)
    print(f"\n  Level flight at {CRUISE_ALT:,.0f} m, {MTOW:.2f} kg"
          f"   (stall {bs['v_stall']:.2f} m/s)")
    print(f"     {'V m/s':>6}{'CL':>7}{'L/D':>7}{'rpm':>7}{'thr':>6}{'eta':>7}"
          f"{'BSFC':>8}{'kg/h':>8}{'km/kg':>8}{'h/kg':>7}")
    for V, r in bs["points"]:
        _, _, CL, LD = thrust_required(V, CRUISE_ALT)
        tag = ""
        if abs(V - bs["range"][0]) < 1e-9:
            tag = "  <- best range"
        if abs(V - bs["endurance"][0]) < 1e-9:
            tag += "  <- best endurance"
        print(f"     {V:6.1f}{CL:7.3f}{LD:7.2f}{r['rpm']:7,.0f}{r['throttle']:6.2f}"
              f"{r['eta']:7.4f}{r['bsfc']:8.4f}{r['mdot']*3600:8.3f}"
              f"{V/r['mdot']/1000:8.1f}{1/r['mdot']/3600:7.2f}{tag}")
    vr, rr = bs["range"]
    veo, reo = bs["endurance"]
    print(f"\n     best range      {vr:5.1f} m/s   "
          f"(classical max L/D at {cls['L/D max'][0]:.1f} m/s,"
          f" {vr-cls['L/D max'][0]:+.1f})")
    print(f"     best endurance  {veo:5.1f} m/s   "
          f"(classical max CL^1.5/CD at {cls['CL^1.5/CD max'][0]:.1f} m/s,"
          f" {veo-cls['CL^1.5/CD max'][0]:+.1f})")
    sr_best = vr / rr["mdot"] / 1000.0
    at_design = [p for p in bs["points"] if abs(p[0] - V_CRUISE) < 1e-9]
    if at_design:
        sr_cruise = V_CRUISE / at_design[0][1]["mdot"] / 1000.0
        print(f"     design cruise   {V_CRUISE:5.1f} m/s   specific range"
              f" {sr_cruise:.1f} km/kg against {sr_best:.1f}")
        print(f"                                 at the best-range speed"
              f" ({sr_best/sr_cruise-1:+.1%})")
    else:
        vlim = max_level_speed(blade, CRUISE_ALT, MTOW)
        print(f"     design cruise   {V_CRUISE:5.1f} m/s   NOT IN THE TABLE. It is above the")
        print(f"                                 maximum level speed of {vlim:.2f} m/s at"
              f" {MTOW:.2f} kg, so it")
        print(f"                                 has no specific range to quote — the")
        print(f"                                 aeroplane cannot hold it. Best range is")
        print(f"                                 {sr_best:.1f} km/kg at {vr:.1f} m/s."
              f" See UF-10.")
    print("     The searched speeds sit ABOVE the classical ones because the propeller")
    print("     and the engine both get worse as the throttle closes, which penalises")
    print("     flying slowly in a way the constant-efficiency form cannot see.")
    if abs(veo - bs["points"][0][0]) < 1e-9:
        print(f"\n     NOTE: best endurance lands on the LOWER BOUND of the search"
              f" ({1.15:.2f} x stall =")
        print(f"     {veo:.1f} m/s), not on an interior optimum. Fuel flow is still falling"
              f" at that")
        print(f"     speed; what stops the aeroplane going slower is stall margin, not"
              f" economy.")
        print(f"     The loiter speed is therefore a handling decision. Anything below"
              f" {veo:.1f} m/s")
        print(f"     trades margin against a gust ({sd.N_LIMIT_POS:.2f} g design case) for"
              f" a few minutes.")

    print(f"\n  MISSION AT EACH SPEED (same budget, radius = range/2, reserves in)")
    print(f"     {'V m/s':>6}{'radius km':>11}{'cruise h':>10}{'total h':>9}"
          f"{'cruise kg':>11}")
    misses = []
    for V, tag in ((vr, "best range"), (V_CRUISE, "design cruise"),
                   (veo, "best endurance")):
        mi = mission(blade, V_cr=V)
        tot = (mi["cruise_time_s"] + mi["climb"]["t"] + LOITER_S) / 3600
        print(f"     {V:6.1f}{fmt_radius(mi)}"
              f"{fmt_hours(mi, mi['cruise_time_s']/3600, 10)}"
              f"{fmt_hours(mi, tot, 9)}"
              f"{mi['f_cruise']:11.2f}   {tag}")
        if not mi["ok"]:
            misses.append((V, tag, mi))
    print(f"     Reserves: {RESERVE_FRAC:.0%} of the fuel load"
          f" ({RESERVE_FRAC*pd.FUEL_MASS:.2f} kg) is held back and is NOT")
    print(f"     in any figure above, and the 30-minute loiter is deducted before cruise.")
    for V, tag, mi in misses:
        print(f"\n     {V:.1f} m/s ({tag}) DOES NOT CLOSE at {MTOW:.2f} kg:")
        print(f"       {mi['fail']}")
    if misses:
        vmax = max_level_speed(blade, CRUISE_ALT, MTOW)
        print(f"     The search band above ends at {bs['points'][-1][0]:.1f} m/s because"
              f" that is the last")
        print(f"     speed the engine can hold in level flight; the exact limit is"
              f" {vmax:.2f} m/s.")
        print(f"     Any speed above it is outside the aeroplane's power, not merely"
              f" uneconomic.")
    return bs, cls


# ───────────────────────── 9-report. what the two assumptions were actually worth
ETA_BAND = (0.65, 0.70, 0.72, 0.75, 0.78, 0.82)
BSFC_BAND = (0.340, 0.370, 0.400, 0.460, 0.520)


def sensitivity_report():
    blade, ev = selected()
    cr = ev["cruise"]
    print()
    print("=" * 88)
    print("9. SENSITIVITY — what the two assumptions were worth")
    print("=" * 88)
    print("  This is the point of the module. Both grids run the SAME mission code as")
    print("  everything above, with the propeller efficiency and the BSFC forced to")
    print("  constants, so the published assumption and the computed answer sit on one")
    print("  chart and can be read against each other directly. The accessory load is")
    print("  charged in every cell, including the ones that reproduce layer 1's numbers.")

    bs = best_speeds(blade, CRUISE_ALT, m=MTOW)
    V_sens = bs["range"][0]
    n_closed_design = sum(
        1 for e in ETA_BAND for b in BSFC_BAND
        if mission(blade, eta=e, bsfc_c=b, accessories=True,
                   V_cr=V_CRUISE)["ok"])
    # The grid speed and the design speed used to be different numbers, and this
    # paragraph was a finding about the gap. Layer 1 now DERIVES the design
    # cruise speed and this module SEARCHES for the best-range speed, and the
    # two land on top of each other — so the paragraph has to say which of those
    # two states it is in, and it must decide from the numbers.
    _n_cells = len(ETA_BAND) * len(BSFC_BAND)
    _n_open_design = _n_cells - n_closed_design
    _gap = abs(V_sens / V_CRUISE - 1)
    print(f"\n  THE GRID IS FLOWN AT {V_sens:.2f} m/s AGAINST A DESIGN"
          f" {V_CRUISE:.2f} m/s — {_gap:+.2%}")
    if _gap < 0.01 and _n_open_design == 0:
        print(f"     THESE ARE THE SAME SPEED, AND THAT IS THE FINDING. The searched")
        print(f"     best-range speed and layer 1's derived {pd.VC_OVER_VH:.2f} Vh agree to"
              f" {_gap:.2%}, on")
        print(f"     two methods with nothing in common: a BEMT propeller map with a")
        print(f"     Willans-line fuel model on one side, a lapsed-power Vh solve on the")
        print(f"     other. All {_n_cells} cells close at the design speed as well, so the")
        print(f"     grid measures what it is meant to measure — what eta_prop and BSFC")
        print(f"     are worth to the radius — and not a power gate. This paragraph used")
        print(f"     to report the gap between the two speeds as a finding; the gap is")
        print(f"     gone, and its disappearance is the more interesting result.")
    else:
        print(f"     At {MTOW:.2f} kg the aeroplane is power-limited below the design cruise")
        print(f"     speed (section 8). Run at {V_CRUISE:.2f} m/s,"
              f" {_n_open_design} of the {_n_cells} cells do not close")
        print(f"     at all and the table says nothing about the assumptions — only about the")
        print(f"     power gate. Flown at the searched best-range speed it measures what it is")
        print(f"     meant to measure: what eta_prop and BSFC are worth to the radius.")
    print(f"\n  MISSION RADIUS, km   (cruise at {V_sens:.1f} m/s, radius = range/2,"
          f" {RESERVE_FRAC:.0%} reserve held)")
    hdr = "BSFC / eta"
    print(f"\n     {hdr:>12}", end="")
    for e in ETA_BAND:
        print(f"{e:>9.2f}", end="")
    print()
    for b in BSFC_BAND:
        print(f"     {b:12.3f}", end="")
        for e in ETA_BAND:
            mi = mission(blade, eta=e, bsfc_c=b, accessories=True, V_cr=V_sens)
            print(fmt_radius(mi, 9), end="")
        print()
    print(f"\n     {'ENDURANCE, h':>12}", end="")
    for e in ETA_BAND:
        print(f"{e:>9.2f}", end="")
    print()
    for b in BSFC_BAND:
        print(f"     {b:12.3f}", end="")
        for e in ETA_BAND:
            mi = mission(blade, eta=e, bsfc_c=b, accessories=True, V_cr=V_sens)
            tot = (mi["cruise_time_s"] + mi["climb"]["t"] + LOITER_S) / 3600
            print(fmt_hours(mi, tot, 9), end="")
        print()

    pub = mission(blade, eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1, accessories=False,
                  V_cr=V_sens)
    pub_acc = mission(blade, eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1, accessories=True,
                      V_cr=V_sens)
    comp = mission(blade, V_cr=V_sens)
    # The point the constants are frozen AT must be a point the aeroplane can
    # actually fly. ev["cruise"] is the design cruise speed, which at this mass
    # is outside the envelope (section 8), so the achievable best-range point is
    # used instead and its speed is stated.
    cr_s = level_flight_point(blade, V_sens, CRUISE_ALT, blade["ratio"],
                              blade["dbeta"], m=MTOW)
    frozen = mission(blade, eta=cr_s["eta"], bsfc_c=cr_s["bsfc"],
                     accessories=True, V_cr=V_sens)
    print(f"\n  READING THE TABLE   (all four flown at {V_sens:.1f} m/s at"
          f" {CRUISE_ALT:,.0f} m, {MTOW:.2f} kg)")
    for tag, m_ in ((f"layer 1's pair  eta {ETA_PUB_L1:.3f},"
                     f" BSFC {BSFC_PUB_L1:.3f}, accessories free", pub),
                    ("same pair, accessories charged", pub_acc),
                    (f"computed at {V_sens:.1f} m/s  eta {cr_s['eta']:.3f},"
                     f" BSFC {cr_s['bsfc']:.3f}, frozen", frozen),
                    ("full model, eta and BSFC varying down the mission", comp)):
        val = f"{radius_km(m_):5.0f} km" if m_["ok"] else "  does not close"
        print(f"     {tag:<62} radius {val}")
    if pub["ok"] and pub_acc["ok"] and comp["ok"]:
        print(f"\n     Three effects, and they do not point the same way. The BSFC was")
        print(f"     pessimistic by {1-cr_s['bsfc']/BSFC_PUB_L1:.0%} and the propeller"
              f" efficiency by {cr_s['eta']/ETA_PUB_L1-1:.0%}, both of which")
        print(f"     ADD radius; the {P_ACCESSORY:,.0f} W of alternator load was not charged"
              f" at all, which")
        print(f"     costs {1-pub_acc['radius_m']/pub['radius_m']:.0%}. Net, at the same"
              f" speed and the same mass, the radius moves")
        print(f"     from {pub['radius_m']/1000:.0f} km to {comp['radius_m']/1000:.0f} km,"
              f" {comp['radius_m']/pub['radius_m']-1:+.0%}.")
        print(f"     Against the {RADIUS_PUB_L1_KM:.0f} km layer 1 published at"
              f" {pd.MASS_BASELINE_L1:.2f} kg the change is"
              f" {comp['radius_m']/1000/RADIUS_PUB_L1_KM-1:+.0%},")
        print(f"     and most of that is the {MTOW-pd.MASS_BASELINE_L1:+.2f} kg of mass,"
              f" not the propulsion assumptions.")
    cells = [mission(blade, eta=e, bsfc_c=b, accessories=True, V_cr=V_sens)
             for e in ETA_BAND for b in BSFC_BAND]
    closed = [c["radius_m"] for c in cells if c["ok"]]
    n_open = len(cells) - len(closed)
    print(f"\n     The gradients matter more than the point.", end="")
    if closed:
        r_lo, r_hi = min(closed), max(closed)
        print(f" Across the {len(closed)} cells that close,")
        print(f"     the radius spans {r_lo/1000:.0f} to {r_hi/1000:.0f} km — a factor of"
              f" {r_hi/r_lo:.2f}. No airframe change")
        print(f"     available at this stage of the design moves the radius that far.", end="")
    print()
    if n_open:
        print(f"     The other {n_open} cell(s) do not close at all, which is the sharper"
              f" statement: at")
        print(f"     the low end of the credible efficiency band this aeroplane has no"
              f" cruise.")
    print(f"     That is why the dyno and the whirl rig below are the cheapest engineering")
    print(f"     on the programme, and why quoting a radius to three figures before either")
    print(f"     has been run is not a defensible thing to do.")
    return dict(published=pub, published_acc=pub_acc, computed=comp, frozen=frozen)


# ───────────────────────────────── 11-report. requirements, with acceptance numbers
def requirements_report():
    blade, ev = selected()
    la = ev["launch"]
    # Acceptance numbers must be quoted at a condition the aeroplane can fly.
    V_ach, cr, at_design = achievable_cruise(blade)
    print()
    print("=" * 88)
    print("10. REQUIREMENTS — what has to be MEASURED, and what counts as a pass")
    print("=" * 88)
    print("  Nothing in this file has been run on a bench. Every number above is a model")
    print("  output, and three of them carry the whole result. These are stated as")
    print("  requirements with acceptance figures, not as margins already demonstrated.")
    if not at_design:
        print(f"  Every cruise acceptance figure below is quoted at {V_ach:.1f} m/s at"
              f" {CRUISE_ALT:,.0f} m,")
        print(f"  the fastest economical speed the aeroplane can hold at {MTOW:.2f} kg."
              f" It is NOT the")
        print(f"  design cruise speed of {V_CRUISE:.0f} m/s, which is outside the"
              f" envelope at this mass")
        print(f"  (section 8). Quoting an acceptance number at an unflyable condition"
              f" would be")
        print(f"  worse than useless.")

    print(f"\n  R-PROP-1  ENGINE DYNO MAP")
    print(f"     Measure, on the delivered engine, on the mission fuel, with the")
    print(f"     production intake, exhaust and cooling installed:")
    print(f"       a) full-load torque and power, {2500:,}-{7000:,} rpm in 250 rpm steps")
    print(f"          ACCEPT: >= {ENG_P_RATED:,.0f} W at {pd.ENG_RPM:,} rpm, within -3%")
    print(f"          ACCEPT: torque peak between"
          f" {0.60*pd.ENG_RPM:,.0f} and {0.85*pd.ENG_RPM:,.0f} rpm."
          f" The curve SHAPE in section 5")
    print(f"          is assumed and this is the measurement that replaces it.")
    print(f"       b) BSFC at 20/40/60/80/100% load at 4,000/5,000/5,500/6,000/6,500 rpm")
    print(f"          ACCEPT: BSFC <= {cr['bsfc']:.3f} kg/kWh at"
          f" {cr['P_shaft']:,.0f} W / {cr['rpm']:,.0f} rpm ({V_ach:.1f} m/s).")
    print(f"          This single cell is what the cruise radius rests on. If it comes")
    b_bad = mission(blade, eta=cr["eta"], bsfc_c=BSFC_PUB_L1,
                    accessories=True, V_cr=V_ach)
    b_good = mission(blade, eta=cr["eta"], bsfc_c=cr["bsfc"], accessories=True,
                     V_cr=V_ach)
    print(f"          back at layer 1's conservative {BSFC_PUB_L1:.2f} instead,"
          f" the radius falls from")
    if b_good["ok"] and b_bad["ok"]:
        print(f"          {radius_km(b_good):.0f} km to {radius_km(b_bad):.0f} km"
              f" ({b_bad['radius_m']/b_good['radius_m']-1:+.0%}) and the mission has to"
              f" be re-planned.")
    elif b_good["ok"]:
        print(f"          {radius_km(b_good):.0f} km to NO CRUISE AT ALL — the mission"
              f" stops closing.")
    else:
        print(f"          a radius that does not exist either way: {b_good['fail']}")
    print(f"       c) friction/motoring power at each speed (motored, ignition off)")
    print(f"          ACCEPT: within +/-25% of"
          f" {friction_power(ENG_N_RATED):,.0f} W at rated speed."
          f" The {FMEP_RATED_BAR:.2f} bar fmep")
    print(f"          is the assumption the whole part-load curve is built on.")
    print(f"       d) alternator shaft power at the {ELEC_STEADY_W:.0f} W continuous"
          f" electrical load")
    print(f"          ACCEPT: <= {P_ACCESSORY:,.0f} W of crankshaft power. Layer 1 charges"
          f" this to")
    m_free = mission(blade, eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1,
                     accessories=False, V_cr=V_ach)
    m_paid = mission(blade, eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1,
                     accessories=True, V_cr=V_ach)
    if m_free["ok"] and m_paid["ok"]:
        print(f"          nothing at all; at {V_ach:.1f} m/s it is worth"
              f" {1-m_paid['radius_m']/m_free['radius_m']:.0%} of the radius.")
    else:
        print(f"          nothing at all. At {V_ach:.1f} m/s on layer 1's own pair the")
        print(f"          mission closes with the alternator free and does NOT close with")
        print(f"          it charged — the load is worth the whole cruise leg, not a")
        print(f"          percentage of it.")

    print(f"\n  R-PROP-2  PROPELLER CHARACTERISATION")
    print(f"     Whirl rig or wind tunnel on the delivered blade:")
    st = equilibrium_rpm(blade, 0.0, 0.0, blade["ratio"], blade["dbeta"], throttle=1.0)
    print(f"       a) static thrust and absorbed power at the WOT equilibrium"
          f" ({st['rpm']:,.0f} rpm), sea level")
    print(f"          ACCEPT: >= {0.85*st['T']:.0f} N — deliberately"
          f" {0.85:.2f} x the BEMT figure of")
    print(f"          {st['T']:.0f} N, because blade-element momentum theory is"
          f" known to run 5-15%")
    print(f"          optimistic at J = 0, where there is no through-flow to define the")
    print(f"          streamtubes and {st['n_stall']} of {NSEC} annuli are stalled.")
    print(f"       b) C_T, C_P and eta against J from 0.1 to 0.9")
    print(f"          ACCEPT: eta >= {cr['eta']-0.05:.3f} at J = {cr['J']:.3f}"
          f" (computed {cr['eta']:.3f}, less a 0.05")
    print(f"          allowance for the hub, spinner and blade-root effects this method")
    print(f"          does not model). Below that the cruise radius must be re-issued.")
    rpm_max = max(r["rpm"] for r in (
        st, la,
        equilibrium_rpm(blade, best_climb_speed(blade, 0.0)[0], 0.0, blade["ratio"],
                        blade["dbeta"], throttle=1.0),
        equilibrium_rpm(blade, sd.V_D, CRUISE_ALT, blade["ratio"], blade["dbeta"],
                        throttle=1.0)) if r is not None)
    print(f"       c) the blade's own structural check at"
          f" {1.1*rpm_max:,.0f} rpm (110% of the highest")
    print(f"          equilibrium speed anywhere in the envelope,"
          f" {rpm_max:,.0f} rpm) — not analysed in this")
    print(f"          package. Centrifugal blade root stress and 1P bending are a")
    print(f"          structures item and belong with the spar, not here.")

    print(f"\n  R-PROP-3  LAUNCH THRUST — AND THE GATE THAT DOES NOT CLOSE")
    D_la, _, _, _ = thrust_required(V_LAUNCH, 0.0)
    tw = la["T"] / W_MTOW
    print(f"     Layer 1 states a catapult gate of T/W >= {TW_LAUNCH_GATE:.2f} at launch"
          f" mass.")
    print(f"     NO propeller in the configuration trade of section 2 meets it. The adopted propeller")
    print(f"     gives {la['T']:.1f} N at {V_LAUNCH:.2f} m/s at the WOT equilibrium of"
          f" {la['rpm']:,.0f} rpm,")
    print(f"     which is T/W {tw:.3f} — {tw-TW_LAUNCH_GATE:+.3f} against the gate, a"
          f" {1-tw/TW_LAUNCH_GATE:.0%} shortfall.")
    print(f"     The best case anywhere in the trade was {max_tw_in_trade():.3f}.")
    print(f"     Layer 1's own estimate came from an actuator disc with a figure of merit")
    print(f"     of 0.65 evaluated at V = 0; the BEMT figure of merit at the static point")
    print(f"     is {ev.get('FM', 0.0) or static_fm():.3f}, because a fixed-pitch cruise"
          f" propeller is deeply stalled")
    print(f"     there. That is the whole discrepancy.")
    print(f"\n     THIS IS NOT NECESSARILY A FAILURE OF THE AIRCRAFT — it may be a failure")
    print(f"     of the gate. T/W >= {TW_LAUNCH_GATE:.2f} is a conventional-takeoff"
          f" rule; a catapult")
    print(f"     launches at 1.2 Vs and the aeroplane is already flying. The physical")
    print(f"     requirement is a positive, adequate climb gradient at release:")
    print(f"        thrust at release {la['T']:.1f} N, drag {D_la:.1f} N,"
          f" excess {la['T']-D_la:.1f} N")
    print(f"        climb gradient {(la['T']-D_la)/W_MTOW:.3f} ="
          f" {math.degrees(math.asin(min(1.0,(la['T']-D_la)/W_MTOW))):.1f} deg,"
          f" rate {rate_of_climb(blade, V_LAUNCH, 0.0)[0]:.2f} m/s")
    vcl, roc_sl, _ = best_climb_speed(blade, 0.0)
    print(f"        best rate of climb {roc_sl:.2f} m/s at {vcl:.0f} m/s, sea level")
    print(f"     REQUIREMENT: adopt a climb-gradient gate in place of the static T/W gate")
    print(f"     and state its number. A conventional light-aircraft minimum is a 4%")
    print(f"     gradient one-engine-inoperative, which does not apply to a single; for a")
    print(f"     catapult-launched UAV over unknown terrain a defensible figure is a")
    print(f"     climb gradient >= {pd.CAT_CLIMB_GATE:.2f} at release at MTOW on a 35 C"
          f" day — layer 1 has")
    print(f"     since adopted exactly that as CAT_CLIMB_GATE, so it is imported here")
    print(f"     rather than restated. This propeller")
    print(f"     gives {(la['T']-D_la)/W_MTOW:.3f} on a standard day and that margin"
          f" must be re-checked hot")
    print(f"     and high, which this module has not done.")

    # ── R-PROP-5: the requirement this module's own mission work breaks ──────
    vmax = max_level_speed(blade, CRUISE_ALT, MTOW)
    mmax = max_mass_at_speed(blade, V_CRUISE, CRUISE_ALT)
    hmax = max_alt_at_speed(blade, V_CRUISE, MTOW)
    h_svc = ceiling(blade, MTOW, roc_target=SERVICE_CEILING_ROC)
    # THE VERDICT IS THE TEST, NOT A TYPED SENTENCE. This requirement was
    # written when layer 2 carried a hand-typed V_CRUISE and the
    # aeroplane could not hold it. Layer 1 has since DERIVED the design cruise
    # as 0.9 Vh (pd.V_CRUISE_DESIGN), layer 2 imports it, and this module reads
    # it through sd.V_CRUISE — so the requirement moved underneath the finding.
    # The heading, the verb and the option list are now generated from the same
    # level-flight solve the table below prints, so the two cannot disagree.
    _lfp = level_flight_point(blade, V_CRUISE, CRUISE_ALT,
                              blade["ratio"], blade["dbeta"], m=MTOW)
    _holds = _lfp is not None and _lfp["feasible"]
    _mi_design = mission(blade, V_cr=V_CRUISE)
    print(f"\n  R-PROP-5  THE DESIGN CRUISE SPEED"
          f" {'CLOSES AT THIS MASS — RESOLVED' if _holds else 'NO LONGER EXISTS AT THIS MASS'}")
    if _holds:
        print(f"     THIS WAS THE HEADLINE FAILURE OF THIS MODULE AND IT IS NOW CLOSED,")
        print(f"     by option (a) below and by nothing this module did to the propeller.")
        print(f"     fischer26m_sd.py no longer carries a typed cruise speed: it imports")
        print(f"     pd.V_CRUISE_DESIGN, which layer 1 DERIVES as"
              f" {pd.VC_OVER_VH:.2f} Vh at {MTOW:.2f} kg")
        print(f"     ({V_CRUISE:.2f} m/s), and this module's own searched best-range speed")
        print(f"     is {achievable_cruise(blade)[0]:.2f} m/s —"
              f" {abs(achievable_cruise(blade)[0]/V_CRUISE-1):.2%} away from it. The")
        print(f"     requirement and the aeroplane converged; the propulsion did not move.")
        print(f"     At the design point the aeroplane holds"
              f" {V_CRUISE:.2f} m/s at {CRUISE_ALT:,.0f} m on")
        print(f"     {_lfp['throttle']:.3f} of the throttle range —"
              f" {1-_lfp['throttle']:.1%} in hand — and the")
        print(f"     mission closes there: "
              + (f"radius {radius_km(_mi_design):.0f} km."
                 if _mi_design['ok'] else "it does not, see below."))
        print(f"     WHAT REMAINS OPEN is the size of that margin, not its sign:")
    else:
        print(f"     This is the finding of the module, and it is a requirements failure")
        print(f"     rather than a propeller one. Layer 2 carries"
              f" V_CRUISE = {V_CRUISE:.2f} m/s at")
        print(f"     {CRUISE_ALT:,.0f} m. At the re-baselined"
              f" {MTOW:.2f} kg ({MTOW/pd.MASS_BASELINE_L1-1:+.0%}), with the")
        print(f"     {P_ACCESSORY:,.0f} W alternator load charged to the crankshaft, the"
              f" aeroplane cannot")
        print(f"     hold that speed at that altitude at wide-open throttle:")
    _vs = "MARGIN" if _holds else "SHORTFALL"
    print(f"       {'maximum level speed at MTOW':<40}{vmax:8.2f} m/s"
          f"  ({vmax-V_CRUISE:+.2f} m/s)")
    print(f"       {'heaviest mass holding '+format(V_CRUISE,'.1f')+' m/s':<40}"
          f"{mmax:8.2f} kg  ({mmax-MTOW:+.2f} kg)")
    print(f"       {'highest altitude holding '+format(V_CRUISE,'.1f')+' m/s':<40}"
          f"{hmax:8,.0f} m   ({hmax-CRUISE_ALT:+,.0f} m)")
    print(f"       {'service ceiling at MTOW':<40}{h_svc:8,.0f} m"
          f"   ({h_svc-CRUISE_ALT:+,.0f} m)")
    print(f"       all four are {_vs}s against the design point.")
    if _holds:
        print(f"     The altitude row used to read {CRUISE_ALT-1:,.0f} m — a 1 m shortfall — and it")
        print(f"     was an artefact of a search bracket that could not return an answer")
        print(f"     above the cruise altitude (ALT_SEARCH_CEILING). Corrected, the")
        print(f"     aeroplane holds the design cruise speed"
              f" {hmax-CRUISE_ALT:,.0f} m above the cruise")
        print(f"     altitude. The BINDING number here is the service ceiling"
              f" ({h_svc-CRUISE_ALT:+,.0f} m at")
        print(f"     {SERVICE_CEILING_ROC:.1f} m/s of climb), NOT the cruise speed, and that is a")
        print(f"     different requirement with a different owner — see R-PROP-4.")
        print(f"     KEPT FOR THE RECORD, because the option list is what closed this:")
    else:
        print(f"     REQUIREMENT: one of the four has to move, and the choice is a programme")
        print(f"     decision this module cannot make on its own. The options, with the")
        print(f"     number each would have to deliver:")
    _a_taken = abs(achievable_cruise(blade)[0] / V_CRUISE - 1) < 0.01
    print(f"       a) re-issue the cruise requirement at the searched best-range speed,")
    print(f"          {achievable_cruise(blade)[0]:.2f} m/s at {CRUISE_ALT:,.0f} m."
          f" Costs nothing, closes today, and is what")
    print(f"          section 8 reports the radius at. It is a change to the SPEC."
          + ("  ADOPTED:" if _a_taken else ""))
    if _a_taken:
        print(f"          layer 1 derived Vc to {V_CRUISE:.2f} m/s and this is that speed to")
        print(f"          {abs(achievable_cruise(blade)[0]/V_CRUISE-1):.2%}. THIS IS THE OPTION"
              f" THE PROGRAMME TOOK.")
    print(f"       b) cruise lower. {V_CRUISE:.1f} m/s is available up to"
          f" {hmax:,.0f} m at MTOW; below that the")
    print(f"          aeroplane is faster but burns more, and the survivability case for")
    print(f"          {CRUISE_ALT:,.0f} m is not this module's to overturn.")
    if mmax >= MTOW:
        print(f"       c) take mass out — NOT NEEDED: the design speed is held at"
              f" {MTOW:.2f} kg and")
        print(f"          stays held up to {mmax:.2f} kg, i.e. {mmax-MTOW:+.2f} kg of growth"
              f" before it is not.")
    else:
        print(f"       c) take {MTOW-mmax:.2f} kg out of the aeroplane — the whole"
              f" re-baseline and then some.")
    rows, _ = build_all()
    geared_ok = [r for r in rows
                 if r[4]["cruise"]["feasible"] and r[0] != 1.0]
    if geared_ok:
        g = max(geared_ok, key=lambda r: r[5])
        gm = mission(g[3], V_cr=V_CRUISE)
        mi_best = mission(blade, V_cr=V_ach)
        print(f"       d) change the propeller. The {g[0]:.1f}:1 geared"
              f" {g[2]*1000:.0f} mm candidate from the")
        print(f"          trade in section 2 holds"
              f" {max_level_speed(g[3], CRUISE_ALT, MTOW):.2f} m/s at MTOW and its mission"
              f" DOES close at")
        if gm["ok"] and mi_best["ok"]:
            print(f"          the design {V_CRUISE:.1f} m/s: radius"
                  f" {radius_km(gm):.0f} km, against {radius_km(mi_best):.0f} km for the"
                  f" adopted")
            print(f"          propeller at {V_ach:.2f} m/s.")
            if _holds:
                print(f"          NOT NEEDED, AND NOT ADOPTED. The direct drive holds the")
                print(f"          design cruise speed itself, so the gearbox would buy"
                      f" {BELT_MASS:.2f} kg and")
                print(f"          {1-gm['radius_m']/mi_best['radius_m']:+.0%} of the radius for"
                      f" a speed the aeroplane already has.")
                print(f"          What the geared candidate still buys is TOP speed"
                      f" ({max_level_speed(g[3], CRUISE_ALT, MTOW):.2f} against")
                print(f"          {max_level_speed(blade, CRUISE_ALT, MTOW):.2f} m/s), which no"
                      f" requirement in this package asks for.")
            else:
                print(f"          So the design cruise speed can be bought back for"
                      f" {1-gm['radius_m']/mi_best['radius_m']:.0%} of the")
                print(f"          radius and {BELT_MASS:.2f} kg of gearbox. This is the only"
                      f" option on this list")
                print(f"          that needs no change to the spec, the airframe or the engine,")
                print(f"          and it is why the trade in section 2 is no longer settled by")
                print(f"          range alone.")
    _thr = _lfp["throttle"] if _lfp is not None else None
    print(f"       e) more installed power. At the design point the throttle is")
    print(f"          {_thr:.3f}, i.e. {1-_thr:+.1%} "
          + ("in hand" if _thr <= 1.0 else "MORE THAN EXISTS")
          + f"; the binding number is the ceiling, not")
    print(f"          the speed. A {SERVICE_CEILING_ROC:.1f} m/s service ceiling"
          f" {h_svc-CRUISE_ALT:,.0f} m above the cruise altitude")
    print(f"          is not a design, it is a coincidence, and it is the reason this")
    print(f"          requirement is closed on speed and STILL OPEN on altitude margin.")
    if _holds and _mi_design["ok"]:
        print(f"     THE RADIUS AT THE DESIGN POINT MAY NOW BE PUBLISHED, and it is")
        print(f"     {radius_km(_mi_design):.0f} km. This paragraph used to end 'no radius may be")
        print(f"     published at this speed, because there is not one'. There is one.")
    else:
        print(f"     Until one of them is chosen, no radius may be published at"
              f" {V_CRUISE:.1f} m/s at {CRUISE_ALT:,.0f} m,")
        print(f"     because there is not one.")

    print(f"\n  R-PROP-4  WHAT IS STILL NOT ANSWERED HERE")
    for x in ("blade structural design: centrifugal root stress, 1P bending, whirl mode",
              "propeller-airframe interference: the slipstream over a 0.43 m wide nose",
              "installed cooling drag and the actual cowl exit, which layer 1 allows at 6%",
              "hot-day and high-altitude launch cases at maximum load-out",
              "acoustic measurement against an acoustic requirement that does not yet exist",
              "torsional vibration of the crank-propeller system and its critical speeds",
              "windmilling drag after an engine failure, which sizes the glide"):
        print(f"     - {x}")


def static_fm():
    blade, ev = selected()
    st = equilibrium_rpm(blade, 0.0, 0.0, blade["ratio"], blade["dbeta"], throttle=1.0)
    A = math.pi * blade["R"] ** 2
    return st["T"] ** 1.5 / (st["P"] * math.sqrt(2.0 * pd.RHO_SL * A))


def max_tw_in_trade():
    """The best launch T/W any candidate in the trade achieved."""
    rows, _ = build_all()
    return max(r[4]["TW_launch"] for r in rows)


# ────────────────────────────────────────────────────── UPSTREAM FINDING
# Layers 1 and 2 are not edited by this module. Where this analysis contradicts
# them, the finding is written here with the file, the line and the corrected
# number, as the contributor spec requires.
def upstream_report():
    blade, ev = selected()
    V_ach, cr, at_design = achievable_cruise(blade)
    la = ev["launch"]
    print()
    print("=" * 88)
    print("UPSTREAM FINDING — defects in layers 1 and 2, not fixed here by design")
    print("=" * 88)
    print("  This section is re-adjudicated on every run against the CURRENT layers 1")
    print("  and 2, not against the versions this module was first written on. Layer 1")
    print("  has since absorbed most of what was written here; those entries are kept,")
    print("  marked CLOSED, and the closure is verified by code rather than asserted, so")
    print("  that a regression upstream re-opens them automatically. What is left OPEN")
    print("  is what still contradicts layer 1 today.")

    # UF-10 is re-adjudicated like every other entry: it prints in the CLOSED
    # half or the OPEN half according to whether the aeroplane can hold the
    # design cruise speed TODAY, not according to which half it was written in.
    _uf10_probe = level_flight_point(blade, V_CRUISE, CRUISE_ALT,
                                     blade["ratio"], blade["dbeta"], m=MTOW)
    UF10_CLOSED = _uf10_probe is not None and _uf10_probe["feasible"]

    def _uf10_block():
        _uf10 = _uf10_probe
        _uf10_holds = UF10_CLOSED
        # computed here, not captured: this block prints in whichever half of
        # the report the test puts it in, and must not depend on where it sits.
        vmax = max_level_speed(blade, CRUISE_ALT, MTOW)
        hmax = max_alt_at_speed(blade, V_CRUISE, MTOW)
        mmax = max_mass_at_speed(blade, V_CRUISE, CRUISE_ALT)
        print(f"\n  UF-10 THE DESIGN CRUISE SPEED"
              f" {'[CLOSED]' if _uf10_holds else '[OPEN]'}"
              f"   layer 2's V_CRUISE = {V_CRUISE:.2f} m/s at {CRUISE_ALT:,.0f} m")
        if _uf10_holds:
            print(f"        WAS the headline finding of this module: at the re-baselined mass")
            print(f"        the aeroplane could not hold the"
                  f" {pd.V_CRUISE_DESIGN_L1:.0f} m/s layers 1-2 then published.")
            print(f"        It is CLOSED, and not by this module: layer 2 stopped typing a")
            print(f"        cruise speed and now imports pd.V_CRUISE_DESIGN, which layer 1")
            print(f"        DERIVES as {pd.VC_OVER_VH:.2f} Vh. The finding did its job — the")
            print(f"        requirement moved to the aeroplane instead of the other way round.")
            print(f"        VERIFIED AGAINST THE CURRENT LAYERS, not asserted:")
            print(f"          {'maximum level speed at MTOW, '+format(CRUISE_ALT,',.0f')+' m':<44}"
                  f"{vmax:8.2f} m/s")
            print(f"          {'the design cruise speed it must exceed':<44}{V_CRUISE:8.2f} m/s")
            print(f"          {'throttle needed to hold it':<44}{_uf10['throttle']:8.3f}")
            print(f"          {'highest altitude it is available at':<44}{hmax:8,.0f} m")
            print(f"          {'heaviest mass it is available at':<44}{mmax:8.2f} kg")
            print(f"        A radius, an endurance and a cruise BSFC MAY be published at")
            print(f"        {V_CRUISE:.2f} m/s at {CRUISE_ALT:,.0f} m. This entry used to forbid it.")
            print(f"        WHAT IS NOT CLOSED, and is a different requirement: the service")
            print(f"        ceiling is {ceiling(blade, MTOW, roc_target=SERVICE_CEILING_ROC)-CRUISE_ALT:,.0f}"
                  f" m above the cruise altitude on a STANDARD day, and")
            print(f"        no hot-and-high case is run anywhere in this package. See R-PROP-4.")
        else:
            print(f"        is not attainable at {CRUISE_ALT:,.0f} m at the re-baselined MTOW.")
            print(f"        Maximum level speed at {MTOW:.2f} kg at {CRUISE_ALT:,.0f} m is"
                  f" {vmax:.2f} m/s. The requirement")
            print(f"        was written against {pd.MASS_BASELINE_L1:.2f} kg, where the same"
                  f" propeller and engine give")
            print(f"        {max_level_speed(blade, CRUISE_ALT, pd.MASS_BASELINE_L1):.2f} m/s and"
                  f" the requirement was comfortably met. Neither the")
            print(f"        {MTOW-pd.MASS_BASELINE_L1:+.2f} kg of mass nor the"
                  f" {P_ACCESSORY:,.0f} W of accessory load was fed back into it.")
            print(f"        {V_CRUISE:.1f} m/s is available up to {hmax:,.0f} m, or up to"
                  f" {mmax:.2f} kg at {CRUISE_ALT:,.0f} m.")
            print(f"        CORRECTED: no radius, endurance or cruise BSFC may be published at")
            print(f"        {V_CRUISE:.1f} m/s at {CRUISE_ALT:,.0f} m. See R-PROP-5 for the ways"
                  f" of closing it.")

    # ── the entries layer 1 has closed, each verified by running its code ─────
    print("\n  CLOSED — verified against the current fischer26m_pd.py")

    closed_bsfc = abs(pd.ENG_BSFC_PARTIAL - BSFC_PUB_L1) > 1e-9
    print(f"\n  UF-1  ENG_BSFC_PARTIAL was {BSFC_PUB_L1:.3f} 'ASSUMED at ~50% load'."
          f"  [{'CLOSED' if closed_bsfc else 'OPEN'}]")
    print(f"        Layer 1 now carries ENG_BSFC_PARTIAL ="
          f" {pd.ENG_BSFC_PARTIAL:.3f} kg/kWh from this")
    print(f"        module's Willans line and keeps the old figure as ENG_BSFC_CONS ="
          f" {pd.ENG_BSFC_CONS:.3f},")
    print(f"        publishing the mission as a band between them. That is the right")
    print(f"        treatment. But see UF-9: the value it imported is now stale.")

    closed_eta = abs(pd.ETA_PROP - ETA_PUB_L1) > 1e-9 and \
        abs(pd.ETA_PROP_L1 - ETA_PUB_L1) < 1e-9
    print(f"\n  UF-2  eta_prop was a flat {ETA_PUB_L1:.2f} retyped at six sites."
          f"  [{'CLOSED' if closed_eta else 'OPEN'}]")
    print(f"        Layer 1 now carries ETA_PROP = {pd.ETA_PROP:.3f} (this module's BEMT")
    print(f"        answer) and ETA_PROP_L1 = {pd.ETA_PROP_L1:.2f} (its own), both as")
    print(f"        importable constants — which is why this file can name layer 1's")
    print(f"        historical assumption without retyping it. See UF-9.")

    closed_acc = hasattr(pd, "P_ACCESSORY") and P_ACCESSORY == pd.P_ACCESSORY
    print(f"\n  UF-3  the alternator was never charged to the crankshaft."
          f"  [{'CLOSED' if closed_acc else 'OPEN'}]")
    print(f"        This was recorded here as the largest single error in the package and")
    print(f"        layer 1 has fixed it: P_ACCESSORY = ELEC_STEADY_W / ALT_ETA ="
          f" {pd.P_ACCESSORY:,.1f} W")
    print(f"        of shaft power, charged in prop_match, in the range integral and in")
    print(f"        the climb. That is {P_ACCESSORY/pd.power_available(CRUISE_ALT):.0%}"
          f" of everything the engine can make at")
    print(f"        {CRUISE_ALT:,.0f} m, and section 8 shows what it does to the mission.")
    print(f"        DEFECT IN THIS FILE, now fixed, recorded because it was the same")
    print(f"        class of error: an earlier revision of fischer26m_prop.py rebuilt the")
    print(f"        accessory load locally from the three integers layer 1 used to print")
    print(f"        inside performance_report() — {pd.ELEC_L1_STEADY_W:.0f} W at a"
          f" {ALT_ETA:.2f} chain,"
          f" {pd.ELEC_L1_STEADY_W/ALT_ETA:,.1f} W")
    print(f"        of shaft power. Layer 1's budget has since been rebuilt from `sys` and")
    print(f"        `dyn` and is {pd.ELEC_STEADY_W:.1f} W"
          f" ({pd.ELEC_EQUIP_CRUISE_W:.1f} W of equipment +"
          f" {pd.ELEC_ACTUATION_W:.1f} W of actuation),")
    print(f"        so the local copy was {pd.P_ACCESSORY-pd.ELEC_L1_STEADY_W/ALT_ETA:,.1f}"
          f" W light. It is imported now. A copied number")
    print(f"        does not stay right; that is the whole premise of this package.")

    got = pd.weights()
    want = sum(m for n_, m, _a, _n in pd.MASS_ITEMS if not n_.startswith("fuel ("))
    closed_w = abs(got - want) < 1e-9
    print(f"\n  UF-5  weights() returned the item total with the fuel still in it."
          f"  [{'CLOSED' if closed_w else 'OPEN'}]")
    print(f"        The tuple unpacking rebound `_` three times so the fuel test never")
    print(f"        fired. Running it now: weights() = {got:.2f} kg against"
          f" {want:.2f} kg computed here")
    print(f"        the long way — {'they agree' if closed_w else 'THEY STILL DISAGREE'}.")

    print(f"\n  UF-6  FUEL_MASS retyped as a bare 4.60 at six sites.  [CLOSED]")
    print(f"        fischer26m_pd.py:195 defines FUEL_MASS = {pd.FUEL_MASS:.2f} kg and the")
    print(f"        sites that used to retype it now reference it. By inspection of the")
    print(f"        current file; this module has no way to prove a negative in code.")

    closed_elec = hasattr(pd, "ELEC_LOADS") and hasattr(pd, "ELEC_STEADY_W")
    print(f"\n  UF-7  the electrical load list was a literal inside a print()."
          f"  [{'CLOSED' if closed_elec else 'OPEN'}]")
    print(f"        It is now ELEC_LOADS / ELEC_STEADY_W / ELEC_SURGE_W / ALT_ETA /")
    print(f"        ALT_RATING_W at module scope, which is what made UF-3's fix possible")
    print(f"        here. Layer 1's alternator requirement is ALT_RATING_W ="
          f" {pd.ALT_RATING_W:,.0f} W and the")
    print(f"        shaft load this module charges is {P_ACCESSORY:,.1f} W —"
          f" {P_ACCESSORY/pd.ALT_RATING_W-1:+.1%}, i.e. the same number.")

    if UF10_CLOSED:
        _uf10_block()

    # ── still open ───────────────────────────────────────────────────────────
    print("\n\n  OPEN — still contradicts layer 1 as it stands today")
    if not UF10_CLOSED:
        _uf10_block()

    print("\n  UF-4  fischer26m_pd.py:803  `return T_cruise, T_static_ideal * 0.65`")
    st = equilibrium_rpm(blade, 0.0, 0.0, blade["ratio"], blade["dbeta"], throttle=1.0)
    A = math.pi * blade["R"] ** 2
    FM_L1 = 0.65
    T_l1 = (2.0 * pd.RHO_SL * A * ENG_P_RATED ** 2) ** (1 / 3.0) * FM_L1
    print(f"        A figure of merit of {FM_L1:.2f} at V = 0 overstates a fixed-pitch")
    print(f"        propeller pitched for cruise. For the adopted"
          f" {blade['D']*1000:.0f} mm disc layer 1's")
    print(f"        expression gives {T_l1:.1f} N; BEMT at the WOT static equilibrium gives")
    print(f"        {st['T']:.1f} N ({st['T']/T_l1-1:+.0%}), figure of merit"
          f" {static_fm():.3f}, with {st['n_stall']} of {NSEC} annuli")
    print(f"        stalled. At the actual launch speed of {V_LAUNCH:.2f} m/s the thrust is")
    print(f"        {la['T']:.1f} N and T/W is {la['T']/W_MTOW:.3f} against layer 1's stated"
          f" gate of {TW_LAUNCH_GATE:.2f};")
    print(f"        the best anywhere in the trade is {max_tw_in_trade():.3f}. See R-PROP-3."
          f" Layer 1 has")
    print(f"        adopted this module's climb-gradient gate (CAT_CLIMB_GATE ="
          f" {pd.CAT_CLIMB_GATE:.2f}),")
    print(f"        which is the right answer, but the {FM_L1:.2f} FoM is still in"
          f" prop_match().")

    print(f"\n  UF-9  fischer26m_pd.py:752-759  layer 1 imports THIS module's answers as")
    print(f"        literals, and they are now stale. NEW, and it is a two-way defect.")
    print(f"        ETA_PROP = {pd.ETA_PROP:.3f}, ENG_BSFC_PARTIAL ="
          f" {pd.ENG_BSFC_PARTIAL:.3f} and ENG_CRUISE_LOAD_FRAC =")
    print(f"        {pd.ENG_CRUISE_LOAD_FRAC:.2f} are attributed in their own comments to"
          f" `prop` at the cruise")
    print(f"        point. They were computed at the"
          f" {pd.MASS_BASELINE_L1:.2f} kg baseline. At the re-baselined")
    print(f"        {MTOW:.2f} kg the configuration trade — which is itself a function of")
    print(f"        the mass, through the thrust the propeller is designed for — selects a")
    print(f"        {blade['D']*1000:.0f} mm disc, and the cruise point has moved with it:")
    lf_design = level_flight_point(blade, V_CRUISE, CRUISE_ALT, blade["ratio"],
                                   blade["dbeta"])
    print(f"          {'':<34}{'pd carries':>12}{'this module':>13}{'delta':>10}")
    print(f"          {'eta_prop at the cruise point':<34}{pd.ETA_PROP:12.3f}"
          f"{cr['eta']:13.3f}{cr['eta']/pd.ETA_PROP-1:+10.1%}")
    print(f"          {'BSFC at the cruise point':<34}{pd.ENG_BSFC_PARTIAL:12.3f}"
          f"{cr['bsfc']:13.3f}{cr['bsfc']/pd.ENG_BSFC_PARTIAL-1:+10.1%}")
    print(f"          {'engine load fraction':<34}{pd.ENG_CRUISE_LOAD_FRAC:12.2f}"
          f"{lf_design['load_frac']:13.2f}"
          f"{lf_design['load_frac']/pd.ENG_CRUISE_LOAD_FRAC-1:+10.1%}")
    _lf = lf_design["load_frac"]
    print(f"        The load fraction is the one that matters: layer 1 states"
          f" {pd.ENG_CRUISE_LOAD_FRAC:.0%} of")
    print(f"        available power at the cruise point. This module computes"
          f" {_lf:.0%},")
    print(f"        which is "
          + (f"{1-_lf:.0%} INSIDE what the engine has — a cruise condition, and"
             if _lf <= 1.0 else
             f"MORE than the engine has — not a cruise condition, and")
          + " the")
    print(f"        {'margin' if _lf <= 1.0 else 'exceedance'} the design point actually"
          f" carries. This line used to read")
    print(f"        'more than the engine has' beside a figure below 1.00, which is the")
    print(f"        defect this package exists to stop: a verdict typed instead of tested.")
    print(f"        CORRECTED: eta {cr['eta']:.3f} and BSFC {cr['bsfc']:.3f} kg/kWh, both"
          f" at {V_ach:.1f} m/s at")
    print(f"        {CRUISE_ALT:,.0f} m at {MTOW:.2f} kg, which is a condition the"
          f" aeroplane can hold.")

    print(f"\n  UF-11 fischer26m_sd.py:40  MTOW is computed correctly and then annotated")
    print(f"        `# 40.67 kg` in the same line. It evaluates to {MTOW:.2f} kg.")
    print(f"        Cosmetic, and exactly the class of stale hand-written number the")
    print(f"        package forbids: a reader who trusts the comment is wrong by"
          f" {MTOW-pd.MASS_BASELINE_L1:+.2f} kg.")

    print("\n  UF-8  fischer26m_pd.py:1030  climb.  [PARTLY CLOSED]")
    print("        The two errors this module reported have been fixed: layer 1 now")
    print("        computes Pa = (power_available(h) - P_ACCESSORY) * ETA_PROP, deducting")
    print("        the accessories and using the BEMT efficiency. Two remain: the climb")
    print("        is still flown at a fixed C_L = 0.9 rather than at the best-rate speed,")
    print("        and the power is still taken at the RATED speed rather than at the")
    print("        speed the propeller actually turns. Decomposed at sea level, each")
    print(f"       correction added to the one above it, at {MTOW:.2f} kg:")
    vcl, roc_sl, rcl = best_climb_speed(blade, 0.0)
    vcl3, roc3, rcl3 = best_climb_speed(blade, CRUISE_ALT)
    rho0, _, mu0 = pd.isa(0.0)
    V_l1 = math.sqrt(2 * MTOW * G0 / (rho0 * S_REF * 0.9))
    Pr_l1 = thrust_required(V_l1, 0.0)[1]
    eta_climb = rcl["eta"]
    steps = [
        ("layer 1 as it stands today",
         ((pd.power_available(0.0) - P_ACCESSORY) * pd.ETA_PROP - Pr_l1) / W_MTOW),
        (f"+ real climb efficiency {eta_climb:.3f}, not {pd.ETA_PROP:.3f}",
         ((pd.power_available(0.0) - P_ACCESSORY) * eta_climb - Pr_l1) / W_MTOW),
        (f"+ engine power at the actual {rcl['rpm']:,.0f} rpm, not rated",
         ((eng_power_wot(rcl["n_crank"], 0.0) - P_ACCESSORY) * eta_climb - Pr_l1)
         / W_MTOW),
        (f"+ flown at best-rate {vcl:.1f} m/s, not C_L 0.9's {V_l1:.1f} m/s",
         roc_sl),
    ]
    print(f"          {'':<52}{'RoC m/s':>9}{'delta':>9}")
    prev = None
    for label, roc in steps:
        d = "" if prev is None else f"{roc-prev:+9.2f}"
        print(f"          {label:<52}{roc:9.2f}{d}")
        prev = roc
    print(f"        All three remaining corrections push the same way, and the largest is")
    print(f"        the efficiency: {pd.ETA_PROP:.3f} is the CRUISE value and the propeller"
          f" is nowhere")
    print(f"        near its design advance ratio in the climb, where it makes"
          f" {eta_climb:.3f}. A")
    print(f"        single flat efficiency cannot be right in both places.")
    print(f"        CORRECTED CLIMB AND CEILING at {MTOW:.2f} kg:")
    print(f"          {'altitude':>10}{'layer 1 RoC':>14}{'this module':>14}{'delta':>9}")
    for h, roc2 in ((0.0, roc_sl), (CRUISE_ALT, roc3)):
        rho, _, mu = pd.isa(h)
        V1 = math.sqrt(2 * MTOW * G0 / (rho * S_REF * 0.9))
        Pr = thrust_required(V1, h)[1]
        roc1 = ((pd.power_available(h) - P_ACCESSORY) * pd.ETA_PROP - Pr) / W_MTOW
        print(f"          {h:10,.0f}{roc1:14.2f}{roc2:14.2f}{roc2/roc1-1:+9.0%}")
    h_svc = ceiling(blade, MTOW, roc_target=SERVICE_CEILING_ROC)
    h_abs = ceiling(blade, MTOW, roc_target=0.0)
    mi_cl = mission(blade, V_cr=V_ach)
    print(f"        Time to climb to {CRUISE_ALT:,.0f} m is"
          f" {mi_cl['climb']['t']/60:.1f} min burning"
          f" {mi_cl['climb']['fuel']:.2f} kg,")
    print(f"        against layer 1's 17.0 min and 0.31 kg at the old baseline.")
    print(f"        Service ceiling ({SERVICE_CEILING_ROC:.1f} m/s) {h_svc:,.0f} m,"
          f" absolute ceiling {h_abs:,.0f} m — i.e.")
    print(f"        {h_svc-CRUISE_ALT:,.0f} m of service-ceiling margin over the cruise"
          f" altitude the mission")
    print(f"        is flown at. Layer 1 quotes the engine's 20,000 ft datasheet ceiling;")
    print(f"        that is the ENGINE's ceiling, not the aeroplane's, and the aeroplane")
    print(f"        runs out first by a wide margin.")

    print("\n  NOT A FINDING, recorded so it is not re-discovered: layer 2 is untouched")
    print("  by all of this. Its loads, spar, stability and separation results depend on")
    print("  mass, geometry and the drag polar, none of which this module changes.")


# ─────────────────────────────────────────────────────────── assumptions
ASSUMPTIONS = [
    ("engine torque-curve SHAPE", f"ASSUMED. Rated power and rated speed are the "
     f"manufacturer's; the curve between them is fixed by stating that power "
     f"peaks at rated speed and torque at {N_TORQUE_FRAC:.0%} of it. That "
     f"{N_TORQUE_FRAC:.0%} is the assumption. R-PROP-1(a) replaces it with a "
     f"dyno sheet."),
    (f"fmep {FMEP_RATED_BAR:.2f} bar at rated,"
     f" {FMEP_SPEED_FRAC:.0%} of it speed-proportional",
     f"ASSUMED. It sets the indicated efficiency ({ETA_IND:.3f}) and therefore the "
     f"whole part-load BSFC curve. A motoring test measures it directly — "
     f"R-PROP-1(c)."),
    (f"the published {ENG_BSFC_RATED:.3f} kg/kWh sits at the RATED point",
     "ASSUMED placement. Manufacturers often publish the best-island figure "
     "instead, which would make this model pessimistic at cruise. The "
     "sensitivity table spans both readings."),
    (f"alternator + regulator chain efficiency {ALT_ETA:.2f}",
     f"ASSUMED — and NOT assumed here: it and the {ELEC_STEADY_W:.1f} W electrical "
     f"load are imported from layer 1, which derives them from `sys` and `dyn`. "
     f"Together they charge {P_ACCESSORY:,.0f} W to the crankshaft, which is "
     f"{P_ACCESSORY/pd.power_available(CRUISE_ALT):.0%} of everything the engine "
     f"makes at {CRUISE_ALT:,.0f} m and is the single largest term in the mission. "
     f"Measured by R-PROP-1(d)."),
    ("Clark-Y section, low-Reynolds drag rise",
     "The reference data (NACA TR-502) is measured; the Reynolds scaling below "
     "Re 2e5 and the 0.15-per-decade C_l,max loss are ASSUMED shapes taken from "
     "the character of the UIUC low-Reynolds data, not fitted to a specific set."),
    ("post-stall section model",
     "Flat-plate (Viterna-style) blend over 6 degrees. It governs the static and "
     "launch points, where most of the blade is stalled, and it is the least "
     "trustworthy part of the aerodynamic model."),
    ("hub cut-out at a fixed fraction of radius, and no spinner blockage model",
     "ASSUMED geometry. Real spinner and root fairing effects are one of the "
     "reasons BEMT runs optimistic; the 0.05 efficiency allowance in R-PROP-2(b) "
     "is where that is carried."),
    (f"belt reduction: {BELT_ETA:.2f} efficient, {BELT_MASS:.2f} kg installed",
     "ASSUMED. Both feed the drive-ratio trade directly; the conclusion (direct "
     "drive wins on range) survives a wide range of both, but the margin does not."),
    (f"ground run {GROUND_RUN_S/60:.0f} min at {GROUND_LOAD:.0%} load before launch",
     "ASSUMED. Layer 1 allows a flat 0.10 kg for the same leg; this model "
     "computes a smaller number, and the difference is not material."),
    ("no descent credit",
     "Descent fuel and the ground it covers are both ignored, which is "
     "conservative for range and slightly optimistic for endurance."),
    ("BEMT is a design tool, not a measurement",
     "Near the design advance ratio it is good to a few percent. At J = 0 it is "
     "not: measured static thrust for propellers of this class typically falls "
     "5-15% below it. Both are stated where they are used."),
]


# ────────────────────────────────────────────────────────────── selfcheck
def selfcheck(verbose=True):
    """
    Internal consistency. Every assertion here is a statement about physics or
    about a sign convention, not about whether the answer is the one wanted. If
    one fires, the file stops.
    """
    out = []

    def ck(name, cond, detail=""):
        out.append((name, bool(cond), detail))
        assert cond, f"SELFCHECK FAILED: {name}  {detail}"

    blade, ev = selected()
    ratio, dbeta = blade["ratio"], blade["dbeta"]
    rho, T_, mu = pd.isa(CRUISE_ALT)
    A_disc = math.pi * blade["R"] ** 2

    # ── the altitude search must not report its own bracket as an answer ─────
    # max_alt_at_speed() used to bracket at CRUISE_ALT, so at any speed the
    # aeroplane could hold there it converged onto the bracket and published
    # "2,999 m, -1 m against the cruise altitude" as a finding. A returned
    # altitude within a metre of either end of the bracket is the search
    # speaking, not the aeroplane, and this file must stop rather than print it.
    _h_at_vc = max_alt_at_speed(blade, V_CRUISE, MTOW)
    ck("the altitude search returns the aeroplane's answer, not its bracket",
       _h_at_vc is None or _h_at_vc < ALT_SEARCH_CEILING - 1.0,
       f"max_alt_at_speed hit the {ALT_SEARCH_CEILING:,.0f} m bracket "
       f"({_h_at_vc if _h_at_vc is None else round(_h_at_vc)} m) — widen it "
       f"before quoting the result")
    ck("the altitude at which Vc is held is at or below the absolute ceiling",
       _h_at_vc is None
       or _h_at_vc <= ceiling(blade, MTOW, roc_target=0.0) + 1.0,
       f"level flight at {V_CRUISE:.2f} m/s is reported above the altitude at "
       f"which the best rate of climb reaches zero")

    # 1. the blade-element and momentum sides of every annulus agree
    r = bemt(blade, V_CRUISE, rho, mu, 100.0, dbeta)
    ck("annulus momentum balance, thrust",
       abs(r["T"] - r["T_mom"]) / abs(r["T"]) < 1e-4,
       f"{r['T']:.6f} vs {r['T_mom']:.6f} N")
    ck("annulus momentum balance, torque",
       abs(r["Q"] - r["Q_mom"]) / abs(r["Q"]) < 1e-4,
       f"{r['Q']:.6f} vs {r['Q_mom']:.6f} N.m")
    ck("all annuli converged at the cruise point", r["n_bad"] == 0,
       f"{r['n_bad']} annuli")

    # 2. BEMT reduces to actuator-disc momentum theory in the lightly-loaded,
    #    inviscid limit, and NEVER exceeds it
    INVISCID[0] = True
    try:
        ratios = []
        for scale in (0.30, 0.10, 0.03):
            b2 = dict(blade)
            b2["c"] = [c * scale for c in blade["c"]]
            rr = bemt(b2, V_CRUISE, rho, mu, 100.0, dbeta)
            eta_ideal = 2.0 / (1.0 + math.sqrt(
                1.0 + rr["T"] / (0.5 * rho * A_disc * V_CRUISE ** 2)))
            ratios.append(rr["eta"] / eta_ideal)
            ck("inviscid BEMT never beats the actuator disc",
               rr["eta"] <= eta_ideal + 1e-6,
               f"c x{scale:.2f}: {rr['eta']:.5f} <= {eta_ideal:.5f}")
        ck("BEMT -> actuator disc as loading -> 0", ratios[-1] > 0.995,
           f"eta/eta_ideal = {ratios[-1]:.5f} at 3% chord")
        ck("the limit is approached monotonically",
           ratios[0] < ratios[1] < ratios[2],
           " < ".join(f"{x:.5f}" for x in ratios))
    finally:
        INVISCID[0] = False

    # 3. efficiency is zero at J = 0 and at the zero-thrust advance ratio
    r0 = bemt(blade, 0.0, pd.RHO_SL, pd.MU_SL, ENG_N_RATED, dbeta)
    ck("eta = 0 at J = 0", abs(r0["eta"]) < 1e-12, f"eta {r0['eta']:.3e}")
    ck("static thrust is positive", r0["T"] > 0.0, f"{r0['T']:.2f} N")
    ck("static power is positive", r0["P"] > 0.0, f"{r0['P']:.1f} W")
    lo, hi = 0.3, 1.6
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        if bemt(blade, mid * ENG_N_RATED * blade["D"], pd.RHO_SL, pd.MU_SL,
                ENG_N_RATED, dbeta)["T"] > 0.0:
            lo = mid
        else:
            hi = mid
    J0 = 0.5 * (lo + hi)
    rz = bemt(blade, J0 * ENG_N_RATED * blade["D"], pd.RHO_SL, pd.MU_SL,
              ENG_N_RATED, dbeta)
    ck("eta = 0 at the zero-thrust advance ratio", abs(rz["eta"]) < 1e-3,
       f"J0 {J0:.4f}, T {rz['T']:.4f} N")

    # 4. coefficients keep their signs across the thrusting range
    for Jv in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        rj = bemt(blade, Jv * ENG_N_RATED * blade["D"], pd.RHO_SL, pd.MU_SL,
                  ENG_N_RATED, dbeta)
        ck(f"C_P > 0 at J {Jv:.1f}", rj["CP"] > 0.0, f"CP {rj['CP']:.5f}")
        ck(f"C_T > 0 at J {Jv:.1f}", rj["CT"] > 0.0, f"CT {rj['CT']:.5f}")
        ck(f"0 <= eta < 1 at J {Jv:.1f}", 0.0 <= rj["eta"] < 1.0,
           f"eta {rj['eta']:.5f}")

    # 5. Prandtl loss factors are bounded and behave
    for rr_ in (blade["r"][0], blade["r"][len(blade["r"]) // 2], blade["r"][-1]):
        F = _prandtl(blade["B"], rr_, blade["R"], blade["r_hub"], math.sin(0.3))
        ck("0 < Prandtl F <= 1", 0.0 < F <= 1.0, f"r {rr_:.3f}, F {F:.4f}")
    F_mid = _prandtl(blade["B"], 0.5 * blade["R"], blade["R"], blade["r_hub"],
                     math.sin(0.05))
    F_tip = _prandtl(blade["B"], 0.99 * blade["R"], blade["R"], blade["r_hub"],
                     math.sin(0.05))
    ck("tip loss bites at the tip, not mid-span", F_tip < F_mid,
       f"{F_tip:.4f} vs {F_mid:.4f}")

    # 6. the Glauert/Buhl branch inverts its own quadratic
    for F in (0.6, 0.9, 1.0):
        for a_true in (0.45, 0.60, 0.80):
            CT = 8.0 / 9.0 + (4.0 * F - 40.0 / 9.0) * a_true \
                + (50.0 / 9.0 - 4.0 * F) * a_true ** 2
            ua = _buhl_ua(CT, F, 10.0)
            ck("Buhl branch inverts to the induction it was built from",
               ua is not None and abs(-ua / 10.0 - a_true) < 1e-9,
               f"F {F}, a {a_true}, got {None if ua is None else -ua/10.0:.6f}")

    # 7. the engine model reproduces its own anchors
    ck("WOT power peaks at rated speed",
       eng_power_wot(ENG_N_RATED, 0.0) >= eng_power_wot(0.98 * ENG_N_RATED, 0.0)
       and eng_power_wot(ENG_N_RATED, 0.0) >= eng_power_wot(1.02 * ENG_N_RATED, 0.0),
       "")
    ck("WOT power at rated speed = layer 1's sea-level power",
       abs(eng_power_wot(ENG_N_RATED, 0.0) - pd.power_available(0.0)) < 1e-9,
       f"{eng_power_wot(ENG_N_RATED, 0.0):.6f} W")
    ck("layer 1's sea-level lapse returns the rated power",
       abs(pd.power_available(0.0) - ENG_P_RATED) < 1e-2,
       f"{pd.power_available(0.0):.4f} W")
    qs = [(x, eng_torque_wot(x * ENG_N_RATED, 0.0)) for x in
          [0.4 + 0.005 * i for i in range(121)]]
    x_qmax = max(qs, key=lambda t: t[1])[0]
    ck("torque peaks where the shape was told to put it",
       abs(x_qmax - N_TORQUE_FRAC) < 0.01, f"{x_qmax:.3f} vs {N_TORQUE_FRAC}")

    # 8. the fuel model reproduces its anchor and is monotonic in load
    ck("BSFC at the rated point equals the published figure",
       abs(bsfc(ENG_P_RATED, ENG_N_RATED) - ENG_BSFC_RATED) < 1e-9,
       f"{bsfc(ENG_P_RATED, ENG_N_RATED):.9f} vs {ENG_BSFC_RATED}")
    ck("zero brake power burns no fuel", fuel_flow(0.0, ENG_N_RATED) == 0.0, "")
    prev = None
    for load in (0.2, 0.4, 0.6, 0.8, 1.0):
        b = bsfc(load * ENG_P_RATED, ENG_N_RATED)
        ck("BSFC falls monotonically with load", prev is None or b < prev,
           f"load {load:.1f}: {b:.4f}")
        prev = b
    ck("indicated efficiency exceeds brake efficiency",
       ETA_IND > ENG_P_RATED / (ENG_BSFC_RATED / 3.6e6 * ENG_P_RATED * FUEL_LHV),
       f"{ETA_IND:.4f}")

    # 9. the equilibrium solve really is an equilibrium
    for V, h in ((V_LAUNCH, 0.0), (V_CRUISE, CRUISE_ALT)):
        e = equilibrium_rpm(blade, V, h, ratio, dbeta, throttle=1.0)
        ck("absorbed power equals available power at the equilibrium",
           abs(e["P_crank"] - e["P_avail"]) < 5.0,
           f"V {V:.1f}: {e['P_crank']:.2f} vs {e['P_avail']:.2f} W")
    lfp = level_flight_point(blade, V_CRUISE, CRUISE_ALT, ratio, dbeta)
    T_req, _, _, _ = thrust_required(V_CRUISE, CRUISE_ALT)
    ck("the level-flight point actually makes the thrust it needs",
       abs(lfp["T"] - T_req) / T_req < 1e-3,
       f"{lfp['T']:.4f} vs {T_req:.4f} N")
    ck("propulsive power closes: eta = T V / P_shaft_prop",
       abs(lfp["eta"] - lfp["T"] * lfp["V"] / lfp["P"]) < 1e-9, "")

    # 10. the mission's fuel accounts balance, and a mission that does not
    #     close says so instead of returning a meaningless zero
    V_ach, cr_ach, at_design = achievable_cruise(blade)
    mi = mission(blade, V_cr=V_ach)
    total = (mi["f_start"] + mi["climb"]["fuel"] + mi["f_loiter"]
             + mi["f_reserve"] + mi["f_cruise"])
    ck("mission fuel legs sum to the fuel loaded",
       abs(total - mi["fuel_total"]) < 1e-9,
       f"{total:.6f} vs {mi['fuel_total']:.6f} kg")
    ck("cruise fuel is positive", mi["f_cruise"] > 0.0, f"{mi['f_cruise']:.3f} kg")
    ck("the mission closes at the achievable cruise speed", mi["ok"],
       f"V {V_ach:.1f} m/s: {mi['fail']}")
    ck("a closed mission has a positive radius", mi["radius_m"] > 0.0,
       f"{mi['radius_m']/1000:.1f} km")
    ck("radius_km agrees with radius_m when the mission closes",
       abs(radius_km(mi) - mi["radius_m"] / 1000.0) < 1e-12, "")
    # the failure path: forced far above the speed the aeroplane can hold
    v_over = sd.V_D
    mi_bad = mission(blade, V_cr=v_over)
    ck("a mission that cannot be flown does not close", not mi_bad["ok"],
       f"V {v_over:.1f} m/s")
    ck("a mission that does not close states why", bool(mi_bad["fail"]),
       str(mi_bad["fail"])[:26])
    ck("a mission that does not close reports no radius at all",
       radius_km(mi_bad) is None, "must be None, not 0.0")
    ck("the ladder's percentage guard survives a non-closing rung",
       fmt_radius(mi_bad).strip() == "—", fmt_radius(mi_bad).strip())
    # the two independent statements of the same limit must agree. Cruise starts
    # lighter than MTOW, so the comparison has to be made at the mass of the
    # FIRST cruise step, not at MTOW — otherwise the check is only accidentally
    # true for the propeller that happens to be selected.
    v_lim = max_level_speed(blade, CRUISE_ALT, MTOW)
    mi_d = mission(blade, V_cr=V_CRUISE)
    v_lim_1 = max_level_speed(blade, CRUISE_ALT, mi_d["m_cruise_first"])
    ck("max level speed and mission closure are the same statement",
       (V_CRUISE <= v_lim_1 + 1e-2) == mi_d["ok"],
       f"V_max {v_lim_1:.2f} at {mi_d['m_cruise_first']:.2f} kg")
    ck("the aeroplane gets slower as it gets heavier",
       max_level_speed(blade, CRUISE_ALT, MTOW)
       < max_level_speed(blade, CRUISE_ALT, pd.MASS_BASELINE_L1),
       f"{v_lim:.2f} at {MTOW:.2f} kg")
    ck("the accessory load is layer 1's, not a local copy",
       P_ACCESSORY == pd.P_ACCESSORY and ELEC_STEADY_W == pd.ELEC_STEADY_W,
       f"{P_ACCESSORY:,.2f} W")
    ck("the ceiling is above the altitude the climb reaches",
       ceiling(blade, MTOW, roc_target=0.0) > CRUISE_ALT,
       f"{ceiling(blade, MTOW, roc_target=0.0):,.0f} m")
    ck("the service ceiling sits below the absolute ceiling",
       ceiling(blade, MTOW, roc_target=SERVICE_CEILING_ROC)
       < ceiling(blade, MTOW, roc_target=0.0), "")

    # 11. monotonicity of the sensitivity surface: more efficiency and less fuel
    #     burn must both increase radius, or a sign is inverted somewhere. Run
    #     at the achievable cruise speed — at the design speed every cell is
    #     power-limited and the surface would be flat zeros, which tests nothing.
    r_lo = mission(blade, eta=0.65, bsfc_c=0.40, V_cr=V_ach)
    r_hi = mission(blade, eta=0.82, bsfc_c=0.40, V_cr=V_ach)
    ck("radius increases with propeller efficiency",
       r_hi["ok"] and r_lo["ok"] and r_hi["radius_m"] > r_lo["radius_m"],
       f"{r_lo['radius_m']/1000:.1f} -> {r_hi['radius_m']/1000:.1f} km")
    b_lo = mission(blade, eta=ETA_PUB_L1, bsfc_c=0.34, V_cr=V_ach)
    b_hi = mission(blade, eta=ETA_PUB_L1, bsfc_c=0.52, V_cr=V_ach)
    ck("radius decreases with BSFC",
       b_lo["ok"] and b_hi["ok"] and b_hi["radius_m"] < b_lo["radius_m"],
       f"{b_lo['radius_m']/1000:.1f} -> {b_hi['radius_m']/1000:.1f} km")
    a_paid = mission(blade, eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1,
                     accessories=True, V_cr=V_ach)
    a_free = mission(blade, eta=ETA_PUB_L1, bsfc_c=BSFC_PUB_L1,
                     accessories=False, V_cr=V_ach)
    ck("charging the accessory load cannot increase the radius",
       a_free["ok"] and a_paid["radius_m"] < a_free["radius_m"],
       f"{a_paid['radius_m']/1000:.1f} < {a_free['radius_m']/1000:.1f} km")

    # 12. limiting cases at the ends of the design space
    ck("a zero-thrust requirement designs no blade",
       design_blade(blade["D"], blade["B"], 100.0, V_CRUISE, rho, mu,
                    1e9, 0.6) is None,
       "must return None, not a blade")
    # 12b. THE CONSTANT-PITCH FIT.
    #
    #   This gate used to read `min(abs(e) for e in blade["twist_err_deg"]) <
    #   0.05`, and it failed at the settled design point with 0.0516 deg. The
    #   diagnosis is that it never measured the fit. `twist_err_deg` is sampled
    #   at the NSEC blade STATIONS, which are panel midpoints; for NSEC = 24 over
    #   a 0.15-1.0 R span the nearest station to 0.75 R lies 0.0156 R away, and
    #   the error curve passes through zero AT 0.75 R with a slope of about
    #   -3 deg per unit r/R. So the smallest station error is just slope x gap,
    #   a pure discretisation residue of the reporting grid.
    #
    #   Two things follow, and they were checked before this gate was touched:
    #
    #   (a) The fit is not worse now. Re-designing the SAME adopted blade at the
    #       superseded design point (Vc 30 m/s, 40.67 kg) gives min|e| 0.0505
    #       deg against 0.0516 deg here — it PASSED the 0.05 gate by one part in
    #       fifty, on a quantity that has nothing to do with fit quality. The
    #       gate was always this tight; the re-baseline moved the residue 2%
    #       and that was enough to cross it.
    #   (b) Refining the grid drives the old metric to zero (NSEC 192 gives
    #       0.0002 deg) without changing the blade at all, which is the
    #       signature of a discretisation artefact rather than a design defect.
    #
    #   So the gate is not widened. It is REPLACED by the statement it always
    #   claimed to be making, evaluated where the fit was actually made, and it
    #   is now EIGHT ORDERS OF MAGNITUDE TIGHTER than the number it replaces:
    #   P is solved so that beta_cp(0.75R) == beta_betz(0.75R), so the error
    #   there is zero to machine precision or the solve is broken.
    _e_fit = twist_err_at(blade, blade["fit_frac"])
    ck("the constant-pitch fit matches Betz at the fit radius",
       abs(_e_fit) < 1e-9,
       f"|error| at {blade['fit_frac']:.2f} R = {abs(_e_fit):.3e} deg")
    # and the grid-independent content of the old check: the error must CHANGE
    # SIGN across the fit radius — constant pitch is coarse inboard of it and
    # fine outboard — which is the physical claim the geometry table makes.
    _xs = [rr / blade["R"] for rr in blade["r"]]
    _e_in = [e for x, e in zip(_xs, blade["twist_err_deg"]) if x < blade["fit_frac"]]
    _e_out = [e for x, e in zip(_xs, blade["twist_err_deg"]) if x > blade["fit_frac"]]
    ck("the twist error changes sign at the fit radius",
       min(_e_in) > 0.0 > max(_e_out),
       f"inboard >= {min(_e_in):+.3f}, outboard <= {max(_e_out):+.3f} deg")
    # and the exact, tolerance-free statement that the old gate was groping at:
    # the station carrying the smallest |error| is one of the TWO stations that
    # bracket the fit radius — because the error is zero there and grows away
    # from it in both directions. Which of the two wins depends only on the
    # curvature of the error curve and on where the panel midpoints happen to
    # fall, i.e. on the reporting grid and not on the blade. (Here the FURTHER
    # station wins, 0.7698 R at 0.0516 deg against 0.7344 R at 0.0545 deg, which
    # is by itself proof that the quantity is not a fit-quality measure.)
    _i_min = min(range(len(_xs)), key=lambda j: abs(blade["twist_err_deg"][j]))
    _brack = [j for j in range(len(_xs) - 1)
              if _xs[j] <= blade["fit_frac"] <= _xs[j + 1]]
    ck("the smallest station error brackets the fit radius",
       bool(_brack) and _i_min in (_brack[0], _brack[0] + 1),
       f"station {_i_min} ({_xs[_i_min]:.4f} R), bracket "
       f"{_xs[_brack[0]]:.4f}-{_xs[_brack[0]+1]:.4f} R")
    # ...and the error curve grows away from the fit radius, so the residue
    # shrinks with the gap: refining the grid drives min|error| to zero without
    # touching the blade. Checked on the interpolant, off the station grid.
    _h = 0.5 * (_xs[1] - _xs[0])
    ck("the twist error grows away from the fit radius",
       abs(twist_err_at(blade, blade["fit_frac"] + 0.5 * _h))
       < abs(twist_err_at(blade, blade["fit_frac"] + _h))
       < abs(twist_err_at(blade, blade["fit_frac"] + 2.0 * _h)),
       f"{abs(twist_err_at(blade, blade['fit_frac'] + 0.5*_h)):.4f} < "
       f"{abs(twist_err_at(blade, blade['fit_frac'] + 2.0*_h)):.4f} deg")
    ck("geometric pitch is positive and physical",
       0.2 < blade["PD"] < 2.5, f"P/D {blade['PD']:.3f}")

    if verbose:
        print()
        print("=" * 88)
        print("SELFCHECK")
        print("=" * 88)
        for name, ok, detail in out:
            d = detail if len(detail) <= 28 else detail[:25] + "..."
            print(f"  [{'ok' if ok else 'FAIL'}] {name:<58}{d}")
        print(f"  {len(out)} assertions, all passed.")
    return out


def main():
    section_report()
    trade_report()
    map_report()
    tip_report()
    matching_report()
    fuel_report()
    speeds_report()
    performance_report()
    sensitivity_report()
    requirements_report()
    upstream_report()
    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        line = ""
        for word in why.split():
            if len(line) + len(word) + 1 > 78:
                print(f"      {line}")
                line = word
            else:
                line = (line + " " + word).strip()
        if line:
            print(f"      {line}")
    selfcheck()
    print()
    print("=" * 88)
    print("WHAT THIS MODULE CLOSES, AND WHAT IT DOES NOT")
    print("=" * 88)
    blade, _ev = selected()
    V_ach, _cr, at_design = achievable_cruise(blade)
    mi = mission(blade, V_cr=V_ach)
    # EVERY VERDICT BELOW IS A TEST. This list used to carry a typed headline —
    # "the design cruise speed does not exist at this mass" — beside a section 8
    # ladder in which all four rungs closed at that very speed. Layer 1 has since
    # DERIVED the cruise speed and the finding closed underneath the sentence.
    # The two lines that can flip are generated from the same solves the report
    # printed above, so they cannot go stale independently of it.
    _lfp_d = level_flight_point(blade, V_CRUISE, CRUISE_ALT,
                                blade["ratio"], blade["dbeta"], m=MTOW)
    _design_holds = _lfp_d is not None and _lfp_d["feasible"]
    _mi_d = mission(blade, V_cr=V_CRUISE)
    _tw = _ev["TW_launch"]
    lines = ["CLOSED: a real propeller, designed and mapped — items 2 of the "
             "completion status",
             "CLOSED: a partial-load fuel model with a stated anchor — item 3",
             "OPEN, and now quantified: the dyno map itself (R-PROP-1)",
             "OPEN, and now quantified: the propeller whirl-rig test (R-PROP-2)"]
    lines.append(
        f"OPEN, AND STILL A FAILURE: the launch thrust gate. T/W is {_tw:.3f} at "
        f"the WOT equilibrium against layer 1's {TW_LAUNCH_GATE:.2f} gate — "
        f"{_tw/TW_LAUNCH_GATE-1:+.0%}. It does NOT close and it is not closed by "
        f"anything in this revision (R-PROP-3)"
        if _tw < TW_LAUNCH_GATE else
        f"CLOSED: the launch thrust gate, T/W {_tw:.3f} against {TW_LAUNCH_GATE:.2f}")
    lines += ["OPEN: blade structural design, installation, cooling, torsional "
              "vibration (R-PROP-4)",
              "OPEN: an acoustic requirement against which to judge the tip speed"]
    lines.append(
        f"CLOSED, AND IT WAS THE HEADLINE: the design cruise speed. "
        f"{V_CRUISE:.2f} m/s at {CRUISE_ALT:,.0f} m is held at {MTOW:.2f} kg on "
        f"{_lfp_d['throttle']:.3f} throttle ({1-_lfp_d['throttle']:+.1%} in hand), "
        f"and layer 1 now DERIVES that speed rather than publishing one "
        f"(R-PROP-5, UF-10)"
        if _design_holds else
        f"OPEN, AND THE HEADLINE: the design cruise speed of {V_CRUISE:.2f} m/s "
        f"at {CRUISE_ALT:,.0f} m does not exist at {MTOW:.2f} kg (R-PROP-5, UF-10)")
    lines.append(
        f"THE MISSION CLOSES, at {V_ach:.2f} m/s: radius "
        f"{radius_km(mi):.0f} km, {mi['cruise_time_s']/3600:.2f} h of cruise, "
        f"{(mi['cruise_time_s']+mi['climb']['t']+LOITER_S)/3600:.2f} h aloft"
        + (f" — and it also closes at the design cruise speed, "
           f"{radius_km(_mi_d):.0f} km" if _mi_d["ok"] else "")
        if mi["ok"] else
        "THE MISSION DOES NOT CLOSE AT ANY SEARCHED SPEED")
    lines.append(
        f"OPEN, AND THE BINDING MARGIN NOW: the service ceiling is "
        f"{ceiling(blade, MTOW, roc_target=SERVICE_CEILING_ROC)-CRUISE_ALT:,.0f} m "
        f"above the cruise altitude on a STANDARD day, and no hot-and-high case "
        f"is run in this package")
    lines.append("NOT TOUCHED: layers 1 and 2, whose defects are listed as "
                 "findings rather than edits")
    for x in lines:
        seg, out = "", []
        for word in x.split():
            if len(seg) + len(word) + 1 > 84:
                out.append(seg)
                seg = word
            else:
                seg = (seg + " " + word).strip()
        if seg:
            out.append(seg)
        for i, ln in enumerate(out):
            print(f"  - {ln}" if i == 0 else f"    {ln}")


if __name__ == "__main__":
    main()
