#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — PROPULSION, LAYER 3 (`prop`)
==========================================

A blade-element / momentum propeller map, a loss-model motor (its losses;
the thermal verdict is `install`'s), the ESC and the pack behind it, and the
powertrain equilibria at every flight point the mission uses — for the 26E ISR mapper. Closes R-PD-PROP, the
largest single assumption in layer 1: ETA_PROP_CRUISE 0.78, ETA_PROP_CLIMB
0.70, a momentum-theory static thrust with a figure of merit, and a back-EMF
power lapse. Imports layer 1 (`fischer26e_pd.py`) and layer 2
(`fischer26e_sd.py`) and never redefines a number that exists there.

WHAT THIS IS
------------
A propeller map computed from blade geometry and section aerodynamics (BEMT
with Prandtl tip and hub loss, swirl, and the Glauert/Buhl correction for the
windmill-brake state), a KV/Rm/I0/iron-loss motor model anchored on the
manufacturer's class figures, an ESC loss model, the pack's voltage under load,
and the equilibrium rpm where the prop absorbs what the motor delivers — at
cruise, at catapult release, at the climb speed at three altitudes, at the
mountain corner and at the hot corners. It then hands its cruise and climb
efficiencies BACK to layer 1's mission and publishes the on-station time that
follows, with a band from the named model choices. It selects a propeller from
a stated family by a stated rule and says what the choice does to the mass row
layer 1 carries.

WHAT THIS IS NOT
----------------
Not a measured map. Nothing here has been on a whirl rig, a thrust stand, a
motor dyno or in a cold chamber; the section data is a model of a Clark-Y
class section at the low Reynolds number this blade flies at, not the blade's
own polar; BEMT at J = 0 is known to be optimistic against test by a stated
band. Where a test is the only honest answer the file states a REQUIREMENT
`R-PROP-<n>` with an acceptance number, not a computed margin. Blade
structure, hub design, folding kinematics, prop-wash on the tail, and the
acoustic signature are other modules' (`sig`, `sys`, `loft`) — this file
publishes the tip speed and blade-passing frequency they need.

METHOD AND SOURCES
------------------
Blade element / momentum theory in the inflow-angle residual form (Ning,
"A simple solution method for the blade element momentum equations with
guaranteed convergence", Wind Energy 2014, adapted to the propeller state and
written so the same residual holds at J = 0), with the Prandtl tip and hub
loss factors as AeroDyn applies them (Moriarty & Hansen, NREL/EL-500-36881,
2005), and the Buhl (NREL/TP-500-36834, 2005) empirical relation replacing
momentum theory where an annulus is in the turbulent-wake windmill state
(a_w > 0.4). Section lift and drag for a Clark-Y / RAF-6 class section: linear
lift slope and zero-lift angle from the UIUC Low-Speed Airfoil Tests (Selig
et al., vol. 1-3; Clark-Y at Re 1e5-5e5) with a Reynolds-number correction on
cl_max and cd_min stated as a fit to that data band, and the Viterna-Corrigan
(1982) flat-plate extension past stall. Momentum-theory limits from Glauert,
*Airplane Propellers* (in Durand, Aerodynamic Theory vol. IV, 1935). Motor
model: T-Motor U11-II class published KV, mass and 12S current rating; loss
constants are layer 1's and are ASSUMED there; the R-PD-MOTOR motor is that
class scaled in torque and KV by the fixed-diameter similarity laws of a
surface-mount outrunner (stated in section 4, ASSUMED). Copper temperature coefficient
0.393 %/K (IEC 60287). ESC losses are a conduction + switching + quiescent
model with ASSUMED constants. Everything assumed is marked ASSUMED in the
output and listed at the end.

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now sizes a 2.0 h aircraft (pd.T_ONSTATION_REQ) of ~58 kg on a 4.4 m^2
wing and carries this module's v1 outputs (eta_prop, the prop, the WOT table)
as CITED snapshots, plus R-PD-MOTOR: a motor/prop pair giving
pd.MOTOR_POWER_FACTOR x the U11's WOT shaft power at every density. This
revision re-runs the BEMT on that aircraft, SOLVES the motor that meets the
requirement (a torque- and KV-scaled U11, section 4/6), re-screens and
re-selects the prop on it, re-derives the WOT table and publishes it against
layer 1's in a section named RE-BASELINE 2 CONVERGENCE. A family in which no
prop meets every gate is a published FAILED branch, not an assertion.

PASS 2 (74 kg, 5.60 m^2; R-PD-MOTOR scaled with mass, pd.motor_power_factor)
---------------------------------------------------------------------------
Pass 1 bounded the family at 28 in on the tip Mach it printed (0.57 at the
top of the envelope, outside the section model's M 0.5). Because every prop
is paired with its OWN motor, a larger disc is re-wound to a lower KV and
turns slower, so the family is extended to 32 in and to three blades, and
the tip Mach becomes gate (e) on every pair rather than a family edge. The
chosen pair's motor is re-solved exactly against pd.shaft_power_available.
shaft_power_available_bemt(V, rho, m) scales the table by
pd.motor_power_factor(m) / pd.MOTOR_POWER_FACTOR (fischer26e_mass calls it
through run_pd_with). The BEMT root solve hoists the per-annulus section
constants, refines the scanned bracket by Illinois and memoises each solve on
its exact arguments — the same model, about three times fewer CPU-seconds per
solve, so the wider screen imports faster than the narrow one did.

REVISION 3 (2026-09-29) — cross-audit A-46
------------------------------------------
This file owns the motor and ESC ELECTRICAL LOSSES (rm_at, iron_loss,
esc_loss, motor_state): they are the package's one loss model. It no longer
owns a thermal verdict: the heat path (heatsink, duct, winding-to-air), the
winding limit's verdict, the derate and the rail dwell are `install`'s, which
imports this file and evaluates these losses at ITS winding temperature. The
single node below survives only as the copper temperature at which this file
evaluates Rm inside its own equilibria (a loss-model input, reported as such);
the thermal current limit, the winding-limited points and the dwell are gone.
This file imports nothing from install (install imports it).
"""
import math
from dataclasses import dataclass
import fischer26e_pd as pd
import fischer26e_sd as sd

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
RHO_SL = pd.RHO_SL
S_REF = pd.S_REF
V_CRUISE_TAS = pd.V_CRUISE_DESIGN
V_CRUISE = pd.V_CRUISE_EAS
V_D = sd.V_D
V_CMAX = sd.V_CMAX
KV_U11 = pd.MOTOR_KV       # the U11 class: layer 1's published KV and rating, and its
RM_U11 = pd.MOTOR_RM       # ASSUMED loss constants. The motor this module models is
I0_U11 = pd.MOTOR_I0       # the R-PD-MOTOR motor built from them in section 4.
I_MAX_U11 = pd.MOTOR_I_MAX
V_BUS_NOM = pd.V_BUS_NOM
V_BUS_MAX = pd.V_BUS_MAX
R_PACK = pd.PACK["R_pack"]
HOTEL_W = pd.HOTEL_W
PD_ETA_AT_IMPORT = (pd.ETA_PROP_CRUISE, pd.ETA_PROP_CLIMB)   # to prove run_pd_with() restores them
IN_M = 0.0254             # m per inch — unit conversion
RPM_RAD = 2 * math.pi / 60

# ─────────────────────────────────────────────────────────── atmosphere
def atm(h, dT=0.0):
    """(rho, T, mu, a_sound) at geopotential altitude h with a temperature
    offset dT — layer 1's ISA plus the speed of sound."""
    rho, T, mu = pd.isa(h, dT)
    return rho, T, mu, math.sqrt(pd.GAMMA * pd.R_AIR * T)


# ───────────────────────────────────────────────── 1. the propeller family
# A FOLDING TWO-BLADE propeller, because: (a) the aircraft is recovered under
# a parachute onto an airbag with the pusher hub at the back of the pod — a
# rigid blade meets the ground on every landing; (b) it glides down from
# 3,200 m AGL and layer 1's glide range is quoted prop-folded; (c) between the
# twin booms the disc must clear the boom spacing, which is checked below.
# Three blades spread the load at the same diameter (more solidity, a lower
# tip speed for the same power) but carry more profile drag per unit thrust
# at light loading (Glauert), and a folding three-blade hub is a special: the
# BEMT carries B, so a three-blade family is SCREENED beside the two-blade one
# (BLADE_COUNTS) and the rule decides; the hub mass is kept at the two-blade
# figure (ASSUMED — a three-blade folding hub is heavier, which only
# strengthens a two-blade choice).
B_BLADES = 2
BLADE_COUNTS = (2, 3)
X_HUB = 0.15              # hub radius / tip radius — a folding hub of ~45 mm on
#                           a 610 mm disc; ASSUMED from the class
# Chord law c/D over x = r/R: a parabola between a root chord and a tip chord
# with its maximum near 60% radius. Stated, not measured; it approximates the
# planform of the carbon folding blades in this class (Aeronaut CAM carbon,
# Fiala, RFM) to within the manufacturers' published outlines. ASSUMED.
C_D_ROOT_TERM = 0.030     # c/D at the root and (asymptotically) the tip
C_D_BULGE = 0.042         # the parabola's height above that
C_D_X0, C_D_X1 = 0.15, 1.10   # the parabola's zeros
TC_ROOT, TC_TIP = 0.12, 0.08  # blade section thickness ratio, root -> tip (mass only)
# Pitch law: constant geometric pitch P along the radius, measured to the
# CHORD LINE of the section (beta = atan(P / 2 pi r)). Manufacturers of
# flat-bottomed sections often quote pitch on the flat lower surface, which
# is ~2 deg less than the chord-line value — the band in section 7 carries
# that as a named model choice.
PITCH_OFFSET_DEG = 0.0
DIAMETERS_IN = (22.0, 24.0, 26.0, 28.0, 30.0, 32.0)   # v1 stopped at 26 in, re-baseline 1 at 28 in (bounded
#                                           there by the tip Mach it then printed). Pass 2's 74 kg aircraft wants a
#                                           bigger, slower disc: each prop gets its OWN motor (section 6), so a larger
#                                           disc is paired with a lower KV and turns slower; the tip Mach is now a GATE
#                                           (e) on every pair at its WOT climb points instead of a family edge, and the
#                                           booms clear 32 in (section 1).
PITCH_RATIOS = (0.60, 0.70, 0.80, 0.90, 1.00)


@dataclass(frozen=True)
class Prop:
    D_in: float
    PD: float
    B: int = B_BLADES
    x_hub: float = X_HUB
    pitch_offset_deg: float = PITCH_OFFSET_DEG

    @property
    def D(self):
        return self.D_in * IN_M

    @property
    def R(self):
        return 0.5 * self.D

    @property
    def R_hub(self):
        return self.x_hub * self.R

    @property
    def pitch(self):
        return self.PD * self.D

    @property
    def name(self):
        return f"{self.D_in:.0f}x{self.PD * self.D_in:.1f} in" + ("" if self.B == B_BLADES else f" {self.B}-bl")

    def chord(self, x):
        u = 4 * (x - C_D_X0) * (C_D_X1 - x) / (C_D_X1 - C_D_X0) ** 2
        return self.D * (C_D_ROOT_TERM + C_D_BULGE * max(0.0, u))

    def beta(self, x):
        return (math.atan(self.pitch / (2 * math.pi * x * self.R))
                + math.radians(self.pitch_offset_deg))

    def tc(self, x):
        return TC_ROOT + (TC_TIP - TC_ROOT) * (x - self.x_hub) / (1 - self.x_hub)


def blade_stations(prop, n=None):
    """Annulus midpoints x and widths dr from the hub to the tip."""
    n = N_ANNULI if n is None else n
    dx = (1.0 - prop.x_hub) / n
    return [(prop.x_hub + (i + 0.5) * dx, dx * prop.R) for i in range(n)]


N_ANNULI = 24


def solidity(prop):
    """Blade solidity B * blade area / disc area, and the blade aspect ratio
    R / mean chord (which the Viterna extension needs)."""
    A_blade = sum(prop.chord(x) * dr for x, dr in blade_stations(prop, 200))
    return prop.B * A_blade / (math.pi * prop.R ** 2), prop.R / (A_blade / (prop.R * (1 - prop.x_hub)))


def prop_mass(prop):
    """Blade mass from the planform, the thickness law and a solid-CFRP
    density at a stated fill (a folding CF blade is a shell over a foam core,
    hence the fill), plus a stated hub mass. Layer 1's row is a class figure;
    this replaces it with a geometry-based estimate, still ASSUMED in its
    fill and hub."""
    vol = 0.0
    for x, dr in blade_stations(prop, 200):
        c = prop.chord(x)
        vol += BLADE_SECTION_AREA_FACTOR * c * (prop.tc(x) * c) * dr
    m_blades = prop.B * vol * sd.RHO_CFRP * BLADE_FILL
    return m_blades + HUB_MASS, m_blades


BLADE_SECTION_AREA_FACTOR = 0.60   # section area / (c * t) for a Clark-Y-like section
BLADE_FILL = 0.55                  # solid fraction of a shell-over-foam CF blade — ASSUMED
HUB_MASS = 0.045                   # kg, folding hub, yoke, pins and spinner — ASSUMED

# ───────────────────────────────────────── 2. section aerodynamics, Clark-Y
# The blade section is a Clark-Y / RAF-6 class flat-bottomed section, which
# is what the carbon folding blades in this class are moulded to. The model:
#   cl: linear at A0_SECTION per rad from ALPHA0_SECTION_DEG, rounded into
#       cl_max over the last 30% with a C1 parabola, Viterna-Corrigan past
#       stall to 90 deg; the negative side mirrored about alpha_0 on cl_min.
#   cl_max(Re): CLMAX_REF at RE_REF and above, falling CLMAX_LOGSLOPE per
#       decade below it — a fit to the UIUC Clark-Y polars (Re 1e5: ~1.05,
#       Re 3e5: ~1.20, Re 5e5: ~1.30). ASSUMED as a fit; the data is UIUC's.
#   cd: cd_min(Re) = CD0_REF (RE_REF/Re)^CD0_RE_EXP + K_CD (cl - CL_MD)^2 —
#       UIUC Clark-Y: cd_min 0.0085 at Re 5e5, ~0.011 at 2e5, ~0.014 at 1e5;
#       the exponent 0.30 reproduces those three. ASSUMED as a fit.
#   Validity: Re 5e4 to 1e6, M < 0.5 (Prandtl-Glauert on cl). Outside it the
#       model extrapolates and the report says so.
A0_SECTION = 5.7          # per rad — Clark-Y at Re 1e5-5e5, UIUC (0.0995/deg)
ALPHA0_SECTION_DEG = -3.5 # deg, zero-lift angle, chord-line datum — UIUC/NACA TR 502
CLMAX_REF, RE_REF = 1.30, 5.0e5
CLMAX_LOGSLOPE = 0.25     # per decade of Re below RE_REF
CLMAX_FLOOR = 0.60
CLMIN_SECTION = -0.75     # Clark-Y flat bottom: negative stall is early — ASSUMED
CD0_REF = 0.0085
CD0_RE_EXP = 0.30
CL_MD = 0.45              # cl of minimum drag, the section's design lift coefficient
K_CD = 0.020              # drag-bucket curvature
RE_MODEL_MIN, RE_MODEL_MAX = 5.0e4, 1.0e6
STALL_ROUND = 0.30        # the lift curve rounds over the last 30% of cl_max
ALPHA_STALL_OVERSHOOT = 1.30   # cl_max reached where the linear curve would be 1.3 cl_max
VITERNA_CDMAX_A, VITERNA_CDMAX_B = 1.11, 0.018   # cd_max = 1.11 + 0.018 AR, Viterna 1982

VARIANT_NOMINAL = dict(cd0_scale=1.0, cd_add=0.0, clmax_shift=0.0, pitch_offset_deg=0.0)


def clmax_re(Re, shift=0.0):
    return max(CLMAX_FLOOR,
               CLMAX_REF - CLMAX_LOGSLOPE * max(0.0, math.log10(RE_REF / Re)) + shift)


def cd0_re(Re, scale=1.0, add=0.0):
    return CD0_REF * (RE_REF / Re) ** CD0_RE_EXP * scale + add


def _cl_attached(a_rel, cl_side):
    """Lift on one side of alpha_0: linear, then a C1 parabola into cl_side
    at a_rel_s = ALPHA_STALL_OVERSHOOT * cl_side / A0. Returns (cl, stalled)."""
    cl_lin = A0_SECTION * a_rel
    knee = (1 - STALL_ROUND) * cl_side
    top = ALPHA_STALL_OVERSHOOT * cl_side
    if cl_lin <= knee:
        return cl_lin, False
    if cl_lin >= top:
        return cl_side, True
    return cl_side - (top - cl_lin) ** 2 / (4 * STALL_ROUND * cl_side), False


def _viterna(a_rel, a_s, cl_s, cd_s, cdmax):
    """Viterna-Corrigan post-stall extension from the stall point (a_s, cl_s,
    cd_s) to 90 deg."""
    sa, ca = math.sin(a_s), math.cos(a_s)
    A2 = (cl_s - cdmax * sa * ca) * sa / (ca * ca)
    B2 = (cd_s - cdmax * sa * sa) / ca
    s, c = math.sin(a_rel), math.cos(a_rel)
    cl = 0.5 * cdmax * math.sin(2 * a_rel) + A2 * c * c / max(s, 1e-6)
    cd = cdmax * s * s + B2 * c
    return cl, cd


def section_cl_cd(alpha, Re, M=0.0, var=None, cdmax=None):
    """2-D (cl, cd, stalled) of the blade section at angle of attack alpha
    (rad, chord-line datum), Reynolds number Re and Mach M. `var` is a model-
    choice dict (see VARIANT_NOMINAL); `cdmax` the Viterna plateau."""
    var = VARIANT_NOMINAL if var is None else var
    cdmax = CDMAX_VITERNA if cdmax is None else cdmax
    Re = max(Re, 1.0e4)
    a0 = math.radians(ALPHA0_SECTION_DEG)
    a_rel = alpha - a0
    sign = 1.0 if a_rel >= 0 else -1.0
    a_rel = abs(a_rel)
    cl_side = clmax_re(Re, var["clmax_shift"]) if sign > 0 else -CLMIN_SECTION
    cd0 = cd0_re(Re, var["cd0_scale"], var["cd_add"])
    a_s = ALPHA_STALL_OVERSHOOT * cl_side / A0_SECTION
    if a_rel <= a_s:
        cl, stalled = _cl_attached(a_rel, cl_side)
        cd = cd0 + K_CD * (sign * cl - CL_MD) ** 2
    else:
        cd_s = cd0 + K_CD * (sign * cl_side - CL_MD) ** 2
        a_rel_c = min(a_rel, 0.5 * math.pi)
        cl, cd = _viterna(a_rel_c, a_s, cl_side, cd_s, cdmax)
        stalled = True
    if 0.0 < M < 0.8:
        cl /= math.sqrt(1 - M * M)
    return sign * cl, cd, stalled


# Viterna's plateau uses the blade aspect ratio; the chord law is a function
# of x only, so R / c_mean is the same for every diameter in the family.
CDMAX_VITERNA = VITERNA_CDMAX_A + VITERNA_CDMAX_B * solidity(Prop(24.0, 0.6))[1]


# ─────────────────────────────────────────────── 3. blade element / momentum
# Per annulus, with V the flight speed, Ur = Omega r, and phi the inflow
# angle at the disc, the two momentum balances written with kappa and kappa'
#   kappa  = sigma C_x / (4 F sin^2 phi)         ->  a  = kappa  / (1 - kappa)
#   kappa' = sigma C_y / (4 F sin phi cos phi)   ->  a' = kappa' / (1 + kappa')
# and the kinematic identity tan phi = V (1 + a) / (Ur (1 - a')) give the
# residual
#   R(phi) = Ur sin phi (1 - kappa) - V cos phi (1 + kappa')
# which is finite everywhere on (0, pi/2), is negative at phi -> 0 and
# positive at phi -> pi/2 for any lift-producing section, and at V = 0
# reduces to sin^2 phi = sigma C_x / (4 F): the static case needs no special
# formulation. Where the annulus is in the windmill-brake state (a_w = -a >
# A_W_BUHL) the momentum side (1 - kappa) is replaced by 1 / (1 - a_w) with
# a_w from Buhl's quadratic, which is continuous with momentum theory at
# a_w = A_W_BUHL. The root is bracketed by a downward scan from pi/2 in
# PHI_SCAN_DEG steps (the highest-phi root is the attached-flow solution
# when several exist; the count of multi-root annuli is reported) and then
# refined inside that bracket by Illinois (regula falsi with the stale end
# halved — it keeps the bracket, so it cannot leave the root the scan chose)
# to PHI_TOL rad or a residual at round-off. Reynolds number and Mach number are taken on the
# geometric resultant sqrt(V^2 + Ur^2) — the induced velocity changes Re by
# a few percent away from the static case, and the section model's own
# scatter is larger than that.
A_W_BUHL = 0.4
PHI_SCAN_DEG = 2.0
THERMAL_ITER = 2          # outer winding-temperature iterations per equilibrium (Rm moves
#                           ~0.4%/K; two passes converge T_wind to well under 1 K)
PHI_TOL = 1e-11
F_FLOOR = 1e-4
RPM_FLOOR = 200.0


def _prandtl(B, R, R_hub, r, s):
    f_t = 0.5 * B * (R - r) / (r * s)
    f_h = 0.5 * B * (r - R_hub) / (r * s)
    F_t = 2 / math.pi * math.acos(math.exp(-min(f_t, 60.0)))
    F_h = 2 / math.pi * math.acos(math.exp(-min(f_h, 60.0)))
    return max(F_t * F_h, F_FLOOR)


def _buhl_aw(g, F):
    """Buhl's relation C_T = 8/9 + (4F - 40/9) a + (50/9 - 4F) a^2 equated to
    the blade-element thrust (1 - a)^2 g, g = sigma C_x / sin^2 phi (< 0 in
    the windmill state). Returns the root in [A_W_BUHL, 1) or None."""
    A = g + 50.0 / 9 - 4 * F
    Bq = -2 * g + 4 * F - 40.0 / 9
    C = g + 8.0 / 9
    if abs(A) < 1e-12:
        roots = [-C / Bq] if abs(Bq) > 1e-12 else []
    else:
        disc = Bq * Bq - 4 * A * C
        if disc < 0:
            return None
        sq = math.sqrt(disc)
        roots = [(-Bq - sq) / (2 * A), (-Bq + sq) / (2 * A)]
    good = [a for a in roots if A_W_BUHL - 1e-9 <= a < 1.0]
    return min(good) if good else None


_BEMT_CACHE = {}


def _var_key(var):
    return tuple(sorted(var.items()))


def bemt(prop, V, rpm, rho, T_K, mu, var=None, ideal=False, n_annuli=None):
    """BEMT solution at flight speed V (m/s, >= 0) and rotational speed rpm.
    Returns a dict with T (N), Q (Nm), P (W), CT, CP, J, eta, tip Mach, the
    Reynolds band, and the diagnostics (multi-root annuli, Buhl annuli,
    stalled annuli, worst residual). `ideal=True` switches section drag and
    the tip/hub losses off — the actuator-disc limit the selfcheck uses.
    Results are memoised on the exact arguments (a pure function of them, so
    the cache cannot change a result, only skip recomputing it)."""
    var = VARIANT_NOMINAL if var is None else var
    rpm = max(rpm, RPM_FLOOR)
    key = (prop, V, rpm, rho, T_K, mu, _var_key(var), ideal, n_annuli)
    hit = _BEMT_CACHE.get(key)
    if hit is not None:
        return dict(hit)
    out = _bemt_solve(prop, V, rpm, rho, T_K, mu, var, ideal, n_annuli)
    _BEMT_CACHE[key] = out
    return dict(out)


def _bemt_solve(prop, V, rpm, rho, T_K, mu, var, ideal, n_annuli):
    omega = rpm * RPM_RAD
    R, R_hub, B = prop.R, prop.R_hub, prop.B
    a_snd = math.sqrt(pd.GAMMA * pd.R_AIR * T_K)
    off = math.radians(var.get("pitch_offset_deg", 0.0))
    T = Q = 0.0
    n_multi = n_buhl = n_stall = 0
    worst = 0.0
    a_w_max = 0.0
    Re_lo, Re_hi = float("inf"), 0.0
    alphas = []
    stations = blade_stations(prop, n_annuli)
    # the section model of section_cl_cd(), with everything that is constant
    # along one annulus (Re, M -> cl_max, cd_min, stall angles, the
    # Prandtl-Glauert factor) hoisted out of the root solve; the arithmetic per
    # evaluation is the same model, term for term
    a0 = math.radians(ALPHA0_SECTION_DEG)
    cdmax = CDMAX_VITERNA
    shift, cscale, cadd = var["clmax_shift"], var["cd0_scale"], var["cd_add"]
    two_pi = 2 / math.pi
    knee_f, top_f = 1 - STALL_ROUND, ALPHA_STALL_OVERSHOOT
    sin, cos, acos, exp, sqrt = math.sin, math.cos, math.acos, math.exp, math.sqrt
    for x, dr in stations:
        r = x * R
        c = prop.chord(x)
        beta = prop.beta(x) + off
        sigma = B * c / (2 * math.pi * r)
        Ur = omega * r
        W_geo = sqrt(V * V + Ur * Ur)
        Re = rho * W_geo * c / mu
        M = W_geo / a_snd
        Re_lo, Re_hi = min(Re_lo, Re), max(Re_hi, Re)
        Re_s = max(Re, 1.0e4)
        cl_pos = clmax_re(Re_s, shift)
        cl_neg = -CLMIN_SECTION
        cd0 = cd0_re(Re_s, cscale, cadd)
        pg = 1.0 / sqrt(1 - M * M) if 0.0 < M < 0.8 else 1.0
        side = {}
        for sgn, cls in ((1.0, cl_pos), (-1.0, cl_neg)):
            a_s = top_f * cls / A0_SECTION
            sa, ca = sin(a_s), cos(a_s)
            cd_s = cd0 + K_CD * (sgn * cls - CL_MD) ** 2
            side[sgn] = (cls, a_s, knee_f * cls, top_f * cls, 4 * STALL_ROUND * cls,
                         (cls - cdmax * sa * ca) * sa / (ca * ca), (cd_s - cdmax * sa * sa) / ca)
        k_t = 0.5 * B * (R - r) / r
        k_h = 0.5 * B * (r - R_hub) / r

        def resid(phi):
            s, cs = sin(phi), cos(phi)
            if ideal:
                F = 1.0
            else:
                ft, fh = k_t / s, k_h / s
                F = (two_pi * acos(exp(-(ft if ft < 60.0 else 60.0)))) * (two_pi * acos(exp(-(fh if fh < 60.0 else 60.0))))
                if F < F_FLOOR:
                    F = F_FLOOR
            a_rel = beta - phi - a0
            sgn = 1.0 if a_rel >= 0 else -1.0
            a_rel = abs(a_rel)
            cls, a_s, knee, top, rnd, A2, B2 = side[sgn]
            if a_rel <= a_s:
                cl_lin = A0_SECTION * a_rel
                if cl_lin <= knee:
                    cl, st = cl_lin, False
                elif cl_lin >= top:
                    cl, st = cls, True
                else:
                    cl, st = cls - (top - cl_lin) ** 2 / rnd, False
                cd = cd0 + K_CD * (sgn * cl - CL_MD) ** 2
            else:
                ar = a_rel if a_rel < 0.5 * math.pi else 0.5 * math.pi
                sr, cr = sin(ar), cos(ar)
                cl = 0.5 * cdmax * sin(2 * ar) + A2 * cr * cr / (sr if sr > 1e-6 else 1e-6)
                cd = cdmax * sr * sr + B2 * cr
                st = True
            cl = sgn * cl * pg
            if ideal:
                cd = 0.0
            Cx = cl * cs - cd * s
            Cy = cl * s + cd * cs
            kap = sigma * Cx / (4 * F * s * s)
            kapp = sigma * Cy / (4 * F * s * cs)
            one_minus_kap = 1.0 - kap
            buhl = False
            a_w = 0.0
            if V > 0.0 and kap < 0.0:
                a_w = -kap / (1.0 - kap)
                if a_w > A_W_BUHL:
                    a_w2 = _buhl_aw(sigma * Cx / (s * s), F)
                    if a_w2 is not None:
                        one_minus_kap = 1.0 / (1.0 - a_w2)
                        a_w = a_w2
                        buhl = True
            return (Ur * s * one_minus_kap - V * cs * (1.0 + kapp),
                    (cl, cd, st, Cx, Cy, kapp, F, buhl, a_w))

        # downward scan from just below pi/2 (every sign change is counted)
        phi_hi = 0.5 * math.pi - 1e-4
        r_hi = resid(phi_hi)[0]
        step = math.radians(PHI_SCAN_DEG)
        phi = phi_hi
        bracket = None
        changes = 0
        while phi - step > 1e-4:
            phi_lo = phi - step
            r_lo = resid(phi_lo)[0]
            if (r_lo < 0.0) != (r_hi < 0.0):
                changes += 1
                if bracket is None:
                    bracket = (phi_lo, phi, r_lo, r_hi)
            phi, r_hi = phi_lo, r_lo
        if changes > 1:
            n_multi += 1
        if bracket is None:
            # no sign change: take the low end (a fully stalled, hub-adjacent
            # annulus); the residual there is reported as the worst
            phi_sol = phi
            res, extra = resid(phi_sol)
        else:
            # Illinois (regula falsi with the stale end halved) on the
            # bracket, to PHI_TOL on phi or a residual at round-off
            lo, hi, f_lo, f_hi = bracket
            phi_sol, res, extra = lo, f_lo, None
            side_ = 0
            for _ in range(60):
                xm = (lo * f_hi - hi * f_lo) / (f_hi - f_lo)
                if not (lo < xm < hi):
                    xm = 0.5 * (lo + hi)
                fm, ex = resid(xm)
                phi_sol, res, extra = xm, fm, ex
                if fm == 0.0 or abs(fm) <= 1e-14 * Ur:
                    break
                if (fm < 0.0) == (f_lo < 0.0):
                    lo, f_lo = xm, fm
                    if side_ == -1:
                        f_hi *= 0.5
                    side_ = -1
                else:
                    hi, f_hi = xm, fm
                    if side_ == 1:
                        f_lo *= 0.5
                    side_ = 1
                if hi - lo < PHI_TOL:
                    break
        cl, cd, st, Cx, Cy, kapp, F, buhl, a_w = extra
        worst = max(worst, abs(res) / max(Ur, 1e-9))
        a_w_max = max(a_w_max, a_w)
        n_buhl += 1 if buhl else 0
        n_stall += 1 if st else 0
        s, cs = sin(phi_sol), cos(phi_sol)
        a_p = kapp / (1.0 + kapp)
        W = Ur * (1.0 - a_p) / cs
        dT = 0.5 * rho * W * W * B * c * Cx * dr
        dQ = 0.5 * rho * W * W * B * c * Cy * r * dr
        T += dT
        Q += dQ
        alphas.append(math.degrees(beta - phi_sol))
    P = Q * omega
    n = rpm / 60.0
    D = prop.D
    CT = T / (rho * n * n * D ** 4)
    CP = P / (rho * n ** 3 * D ** 5)
    J = V / (n * D)
    eta = (J * CT / CP) if (CP > 0 and CT > 0) else 0.0     # zero past zero thrust
    M_tip = math.sqrt(V * V + (omega * R) ** 2) / a_snd
    return dict(T=T, Q=Q, P=P, CT=CT, CP=CP, J=J, eta=eta, rpm=rpm, V=V,
                M_tip=M_tip, V_tip=math.sqrt(V * V + (omega * R) ** 2),
                Re_lo=Re_lo, Re_hi=Re_hi, n_multi=n_multi, n_buhl=n_buhl,
                n_stall=n_stall, n_annuli=len(stations), resid=worst,
                a_w_max=a_w_max, alpha_75=alphas[int(0.7 * len(alphas))], alphas=alphas)


def bemt_J(prop, J, rho, T_K, mu, rpm=3000.0, var=None, ideal=False):
    """The map at an advance ratio: V = J n D at a stated rpm (the map's
    Reynolds number depends on the rpm chosen, and it is printed)."""
    return bemt(prop, J * rpm / 60.0 * prop.D, rpm, rho, T_K, mu, var, ideal)


def froude_eta(T, V, rho, D):
    """Ideal (actuator-disc) efficiency at thrust T and speed V."""
    if V <= 0 or T <= 0:
        return 0.0
    A = math.pi * (D / 2) ** 2
    return 2 / (1 + math.sqrt(1 + T / (0.5 * rho * V * V * A)))


def momentum_static_thrust(P, rho, D):
    """Ideal static thrust of an actuator disc absorbing P: T = (2 rho A)^(1/3) P^(2/3)."""
    A = math.pi * (D / 2) ** 2
    return (2 * rho * A) ** (1 / 3) * P ** (2 / 3)


def _illinois(f, lo, hi, tol=1e-9, maxit=80):
    """Root of f on [lo, hi] with a sign change: Illinois (modified regula
    falsi) with a bisection fallback. Returns (x, f(x), iterations)."""
    flo, fhi = f(lo), f(hi)
    if flo == 0.0:
        return lo, 0.0, 0
    if fhi == 0.0:
        return hi, 0.0, 0
    if (flo < 0) == (fhi < 0):
        raise ValueError(f"no sign change on [{lo}, {hi}]: f = {flo}, {fhi}")
    side = 0
    x, fx = lo, flo
    for it in range(1, maxit + 1):
        x = (lo * fhi - hi * flo) / (fhi - flo)
        if not (lo < x < hi):
            x = 0.5 * (lo + hi)
        fx = f(x)
        if abs(fx) < tol or hi - lo < 1e-12 * max(1.0, abs(hi)):
            return x, fx, it
        if (fx < 0) == (flo < 0):
            lo, flo = x, fx
            if side == -1:
                fhi *= 0.5
            side = -1
        else:
            hi, fhi = x, fx
            if side == 1:
                flo *= 0.5
            side = 1
    return x, fx, maxit


def rpm_for_thrust(prop, T_req, V, rho, T_K, mu, var=None, rpm_max=8000.0):
    """The rpm at which the prop gives T_req at (V, rho): Illinois on T(rpm)."""
    f = lambda n: bemt(prop, V, n, rho, T_K, mu, var)["T"] - T_req
    if f(rpm_max) < 0:
        return None
    n, fx, it = _illinois(f, RPM_FLOOR, rpm_max, tol=1e-4)
    return n


# ─────────────────────────────────────── 4. motor, ESC, pack, and heat
# Motor: a KV / Rm / iron-loss model. KV, mass and the 12S continuous current
# of the U11 class are T-Motor's published figures (layer 1). Rm and I0 are
# layer 1's ASSUMED class constants and are imported, not retyped. The iron
# loss is the no-load power V_nom * I0 at the no-load speed KV * V_nom, split
# between a hysteresis term (~n) and an eddy term (~n^2) — the split is
# ASSUMED. Copper loss is I_q^2 Rm at the winding temperature. The torque
# current is I_q = Q / KT with KT = 60 / (2 pi KV); the bus current is the
# input power over the pack voltage, so the model conserves energy by
# construction.
#
# R-PD-MOTOR (re-baseline 2). Layer 1 now REQUIRES a motor/prop pair that
# delivers MOTOR_POWER_FACTOR x the U11's wide-open-throttle shaft power at
# every density, and leaves the motor to this module. It is modelled as the
# U11 scaled by two stated rules (ASSUMED — the classic similarity laws of a
# surface-mount outrunner at fixed diameter, airgap flux density, current
# density and copper fill):
#   torque scale kq — active stack length x kq: rated torque x kq, iron volume
#     x kq (iron loss x kq at a given rpm), copper volume x kq at the same
#     current density (rated copper loss x kq, so Rm at fixed KV goes / kq),
#     mass x kq (the rule layer 1 applies to MOTOR_MASS);
#   KV scale kkv — a rewind with turns / kkv: KT / kkv, current x kkv for the
#     same torque, Rm / kkv^2 (copper loss at a given torque unchanged), iron
#     loss unchanged at a given rpm.
# So KV = KV_U11 kkv, Rm = Rm_U11 / (kq kkv^2), I_max = I_max_U11 kq kkv and
# the rated torque is kq times the U11's. kq and kkv are SOLVED in section 6
# so the pair meets layer 1's table at its dense and thin ends; the interior
# of the table is the check.
N_NOLOAD_U11 = KV_U11 * V_BUS_NOM     # rpm at no load on the nominal bus, U11
P_NOLOAD_U11 = V_BUS_NOM * I0_U11     # W, the U11's no-load loss at that speed
FE_HYST_FRAC = 0.5                    # hysteresis share of the no-load loss — ASSUMED
ALPHA_CU = 0.00393                    # per K, copper resistance temperature coefficient (IEC 60287)
T_RM_REF = 20.0                       # C, the temperature Rm is quoted at
M_MOD_MAX = 0.95                      # max modulation index of a sinusoidal/FOC ESC — ASSUMED
T_WIND_MAX = 150.0                    # C, winding limit adopted: class H (180 C) less a 30 K margin — ASSUMED
T_WIND_RATED = 110.0                  # C, the winding temperature the published continuous
#                                       rating is taken to correspond to at T_AMB_RATED — ASSUMED
T_AMB_RATED = 25.0                    # C, the ambient a manufacturer's rating is quoted at
# ESC: conduction (I^2 R_on of two legs, PCB and connectors), switching
# (~ V I f_sw t_sw) and quiescent (gate drive, logic, BEC) losses. ASSUMED
# constants for a 12S 80 A FOC controller (the class layer 1's ESC_MASS row
# names). Layer 1 assumed a flat ETA_ESC.
ESC_R_ON = 0.015                      # ohm, effective conduction resistance — ASSUMED
ESC_K_SW = 0.006                      # W per (V A) of switching loss, = f_sw (t_r + t_f) — ASSUMED
ESC_P_QUIESCENT = 5.0                 # W — ASSUMED
ESC_I_CONT = 80.0                     # A continuous bus current of that ESC class — class figure
# Pack: open-circuit voltage by state of the mission. Full is the cell
# maximum layer 1 states; nominal is the 12S nominal; end-of-mission is a
# loaded cell voltage near 85% depth of discharge on a Si-anode curve, which
# is ASSUMED because the cell is (R-PD-CELL).
V_CELL_END = 3.3
V_OC = {"full": V_BUS_MAX, "nominal": V_BUS_NOM, "end of mission": pd.PACK_S * V_CELL_END}


@dataclass(frozen=True)
class Motor:
    """The U11 class scaled by (kq, kkv) under the rules above. Every loss
    constant follows from the U11's; nothing about a scaled motor is typed."""
    name: str
    kq: float = 1.0
    kkv: float = 1.0

    @property
    def KV(self):
        return KV_U11 * self.kkv

    @property
    def KT(self):
        return 60.0 / (2 * math.pi * self.KV)

    @property
    def RM(self):
        return RM_U11 / (self.kq * self.kkv ** 2)

    @property
    def I_MAX(self):
        return I_MAX_U11 * self.kq * self.kkv

    @property
    def Q_MAX(self):
        return self.I_MAX * self.KT

    @property
    def mass(self):
        return pd.MOTOR_MASS_U11 * self.kq

    @property
    def N_NOLOAD_NOM(self):
        return self.KV * V_BUS_NOM

    @property
    def P_NOLOAD_NOM(self):
        return iron_loss(self.N_NOLOAD_NOM, mot=self)

    @property
    def I0(self):
        """No-load current at the no-load speed on the nominal bus (derived)."""
        return self.P_NOLOAD_NOM / V_BUS_NOM

    @property
    def R_TH_REF(self):
        return _anchor_r_th(self)[0]

    @property
    def V_COOL_REF(self):
        return _anchor_r_th(self)[1]


MOTOR_U11 = Motor("T-Motor U11 II KV120 class (as published)")
MOTOR = None        # the R-PD-MOTOR motor — solved in section 6, the default everywhere after


def _mot(mot):
    return MOTOR if mot is None else mot


def iron_loss(rpm, scale=1.0, mot=None):
    mot = _mot(mot)
    u = rpm / N_NOLOAD_U11
    return scale * mot.kq * P_NOLOAD_U11 * (FE_HYST_FRAC * u + (1 - FE_HYST_FRAC) * u * u)


def rm_at(T_wind, mot=None):
    return _mot(mot).RM * (1 + ALPHA_CU * (T_wind - T_RM_REF))


def esc_loss(I_bus, V_pack, scale=1.0):
    return scale * (ESC_R_ON * I_bus * I_bus + ESC_K_SW * V_pack * I_bus + ESC_P_QUIESCENT)


def motor_state(Q, rpm, V_oc, T_wind=T_RM_REF, loss_scale=1.0, mot=None):
    """Losses and terminal quantities for a shaft torque Q (Nm) at rpm, on a
    pack of open-circuit voltage V_oc, with the winding at T_wind. Iterates
    the pack sag. Returns a dict; `feasible` says whether the modulation
    limit allows the speed at this load."""
    mot = _mot(mot)
    omega = rpm * RPM_RAD
    I_q = max(Q, 0.0) / mot.KT
    R = rm_at(T_wind, mot) * loss_scale
    P_shaft = Q * omega
    P_cu = I_q * I_q * R
    P_fe = iron_loss(rpm, loss_scale, mot)
    P_in = P_shaft + P_cu + P_fe
    V_pack = V_oc
    I_bus = P_el = 0.0
    for _ in range(12):
        P_esc = esc_loss(I_bus, V_pack, loss_scale)
        P_el = P_in + P_esc
        I_bus = P_el / V_pack
        V_pack = V_oc - I_bus * R_PACK
    V_m = mot.KT * omega + I_q * R
    eta_m = P_shaft / P_in if P_in > 0 else 0.0
    eta_esc = P_in / P_el if P_el > 0 else 0.0
    return dict(Q=Q, rpm=rpm, I_q=I_q, P_shaft=P_shaft, P_cu=P_cu, P_fe=P_fe,
                P_in=P_in, P_esc=P_el - P_in, P_el=P_el, I_bus=I_bus,
                V_pack=V_pack, V_m=V_m, V_m_max=M_MOD_MAX * V_pack,
                feasible=V_m <= M_MOD_MAX * V_pack + 1e-9, eta_m=eta_m,
                eta_esc=eta_esc, eta_chain=eta_m * eta_esc, R=R, T_wind=T_wind)


def rpm_cap(V_oc, I_q, T_wind=T_RM_REF, mot=None):
    """The back-EMF ceiling: the speed at which the modulation-limited pack
    voltage, less the resistive drop at torque current I_q, equals the
    back-EMF. Moves with the sag the bus current causes."""
    mot = _mot(mot)
    n = mot.KV * M_MOD_MAX * V_oc
    for _ in range(20):
        st = motor_state(mot.KT * I_q, n, V_oc, T_wind, mot=mot)
        n = mot.KV * (M_MOD_MAX * st["V_pack"] - I_q * st["R"])
    return max(n, 0.0)


# COPPER TEMPERATURE FOR THE LOSS MODEL (rev 3, A-46: not a thermal verdict —
# `install` owns the heat path and the winding verdict and evaluates these
# losses at its own winding temperature). A single-node winding with a convective resistance that scales as
# (rho V_cool)^-1/2 — forced convection over a bluff body, Nu ~ Re^1/2 — from a
# reference resistance ANCHORED so that the motor's continuous rating,
# sustained at sea level at the launch inflow, puts the winding at
# T_WIND_RATED above T_AMB_RATED. The motor of a PUSHER sits in the disc
# inflow, so V_cool = V + v_i with v_i the momentum-theory induced velocity
# at the disc: the prop cools the motor even at static. Every constant here
# is ASSUMED and the cold/hot chamber run is the requirement. A scaled motor
# is anchored on its own (scaled) rating by the same rule.
def induced_velocity(T, rho, D):
    A = math.pi * (D / 2) ** 2
    return math.sqrt(max(T, 0.0) / (2 * rho * A))


def r_th(rho, V_cool, mot=None):
    mot = _mot(mot)
    return mot.R_TH_REF * math.sqrt((RHO_SL * mot.V_COOL_REF) / max(rho * V_cool, 1e-3))


def winding_temperature(I_q, rpm, T_amb, rho, V_cool, loss_scale=1.0, mot=None):
    """The copper temperature this file evaluates Rm at inside its equilibria
    (the copper loss rising with its own temperature; closed form of the
    fixed point). Returns (T_wind, runaway). NOT the package's winding
    verdict: that is fischer26e_install.py's network (A-46)."""
    mot = _mot(mot)
    P_cu20 = I_q * I_q * mot.RM * loss_scale
    P_fe = iron_loss(rpm, loss_scale, mot)
    Rt = r_th(rho, V_cool, mot)
    denom = 1.0 - Rt * P_cu20 * ALPHA_CU
    if denom <= 0.05:
        return T_WIND_MAX * 10, True
    T = (T_amb + Rt * (P_fe + P_cu20 * (1 - ALPHA_CU * T_RM_REF))) / denom
    return T, False


_RTH_CACHE = {}


def _anchor_r_th(mot):
    """R_TH_REF from the rating: I_MAX sustained at the sea-level launch
    inflow, at the rpm layer 1 matches full power at, winding at T_WIND_RATED."""
    if mot not in _RTH_CACHE:
        lc = pd.launch_case()
        V_cool = lc["V_exit"] + induced_velocity(lc["T"], RHO_SL, pd.PROP_D)
        P_cu = mot.I_MAX ** 2 * mot.RM * (1 + ALPHA_CU * (T_WIND_RATED - T_RM_REF))
        P_fe = iron_loss(pd.PROP_RPM_MATCH_SL, mot=mot)
        _RTH_CACHE[mot] = ((T_WIND_RATED - T_AMB_RATED) / (P_cu + P_fe), V_cool)
    return _RTH_CACHE[mot]


def motor_report():
    print()
    print("=" * 84)
    print("4. MOTOR (R-PD-MOTOR), ESC AND PACK MODELS")
    print("=" * 84)
    print(f"  U11 class ({pd.MOTOR_NAME}): KV {KV_U11:.0f} and {I_MAX_U11:.0f} A continuous (published), Rm {RM_U11*1000:.0f} mOhm "
          f"at {T_RM_REF:.0f} C and I0 {I0_U11:.1f} A (layer 1, ASSUMED)")
    print(f"  iron loss {P_NOLOAD_U11:.1f} W at the U11's {N_NOLOAD_U11:,.0f} rpm no-load speed, split {FE_HYST_FRAC:.0%} hysteresis / "
          f"{1-FE_HYST_FRAC:.0%} eddy (ASSUMED)")
    print(f"  R-PD-MOTOR: layer 1 requires {F_MOTOR:.2f} x the U11's WOT shaft power at every density. Scaling rules (ASSUMED):")
    print(f"    torque x kq (stack length): Rm / kq, iron x kq, mass x kq;  KV x kkv (rewind): KT / kkv, Rm / kkv^2")
    print(f"  first guess from the similarity laws: kq = F^(2/3) = {KQ_FIRST:.4f}, kkv = F^(1/3) = {KKV_FIRST:.4f}; every prop in")
    print(f"  the family is given its own motor by {PAIR_LAW_STEPS} law steps (section 5), and the chosen pair is solved exactly:")
    print(f"    {PROP.name}: kq {MOTOR_KQ:.4f}, kkv {MOTOR_KKV:.4f} (the law steps were {PAIR_LAW_KQ_ERR:+.2%} / {PAIR_LAW_KKV_ERR:+.2%} "
          f"off); the gate verdict {'is unchanged' if SELECTION_STABLE else 'CHANGES'} on the exact motor")
    print(f"    anchors: {H_SIZE_DENSE:,.0f} m residual {MOTOR_SIZE_RESID_DENSE_W:+.3f} W, {H_SIZE_THIN:,.0f} m residual "
          f"{MOTOR_SIZE_RESID_THIN_W:+.3f} W (root tolerance {MOTOR_SIZE_TOL_W} W)")
    print(f"  {'':34s}{'U11 class':>14s}{'R-PD-MOTOR':>14s}{'torque only':>14s}")
    for lbl, fn, f in (("KV, rpm/V", lambda m: m.KV, "14.2f"), ("KT, Nm/A", lambda m: m.KT, "14.4f"),
                       ("Rm at 20 C, mOhm", lambda m: m.RM * 1000, "14.2f"),
                       ("continuous torque current, A", lambda m: m.I_MAX, "14.2f"),
                       ("continuous torque, Nm", lambda m: m.Q_MAX, "14.3f"),
                       ("I0 at its no-load speed, A (derived)", lambda m: m.I0, "14.3f"),
                       ("rated copper loss at 20 C, W", lambda m: m.I_MAX ** 2 * m.RM, "14.1f"),
                       ("mass, kg (torque-scaled, ASSUMED)", lambda m: m.mass, "14.3f"),
                       ("R_th at the anchor, K/W", lambda m: m.R_TH_REF, "14.4f")):
        print(f"  {lbl:34s}" + "".join(f"{fn(m):{f}}" for m in (MOTOR_U11, MOTOR, MOTOR_TORQUE_ONLY)))
    print(f"  layer 1 carries MOTOR_MASS {pd.MOTOR_MASS:.3f} kg (the U11 x {F_MOTOR:.2f}: torque scaled by the POWER factor). The torque")
    print(f"  the pair needs is set by the prop it turns: x{MOTOR_KQ:.3f} on the {PROP.name} (x{KQ_V1:.3f} on v1's {PROP_V1.name}; "
          f"on a fixed prop P ~ Q^1.5,")
    print(f"  so x{KQ_FIRST:.3f} would do) -> {MOTOR_MASS:.3f} kg ({MOTOR_MASS_DELTA*1000:+.0f} g against layer 1's row)")
    if MOTOR_KKV >= 1.0:
        print(f"  the torque-only motor (KV {KV_U11:.0f} kept) meets the dense end and is {-WOT_TABLE_TQ_WORST:.1%} short at its worst node:")
        print(f"  the back-EMF ceiling is what the thin end asks to move, so KV rises x{MOTOR_KKV:.3f} to {KV:.1f} rpm/V")
    else:
        print(f"  KV FALLS x{MOTOR_KKV:.3f} to {KV:.1f} rpm/V: the larger disc absorbs the thin-end power at a lower speed, and the")
        print(f"  torque-only motor (KV {KV_U11:.0f} kept) would over-run the table there (worst node {WOT_TABLE_TQ_WORST:+.1%}, "
              f"best {WOT_TABLE_TQ_BEST:+.1%}); the rewind")
        print(f"  trades that speed for torque per amp")
    bus_max = max(p["I_bus"] for p in (STATIC_SL, LAUNCH_PT, *CLIMB_PTS.values(), CORNER_HOT, BRIEF_HOT))
    print(f"  ESC: R_on {ESC_R_ON*1000:.0f} mOhm, switching {ESC_K_SW*1000:.1f} mW/VA, quiescent {ESC_P_QUIESCENT:.0f} W (ASSUMED); "
          f"modulation limit {M_MOD_MAX:.2f}; highest bus current at any WOT point {bus_max:.1f} A vs the "
          f"{ESC_I_CONT:.0f} A class -> {'MET' if bus_max <= ESC_I_CONT else 'FAILED: a larger ESC'}")
    print(f"  pack: R {R_PACK*1000:.1f} mOhm ({pd.PACK['S']}S{pd.PACK['P']}P, cell {pd.BASELINE_CELL['R_dc']*1000:.0f} mOhm), "
          f"V_oc full {V_OC['full']:.1f} / nominal {V_OC['nominal']:.1f} / end {V_OC['end of mission']:.1f} V "
          f"({V_CELL_END:.1f} V/cell ASSUMED)")
    print()
    print("  R-PD-MOTOR EFFICIENCY MAP eta_m (shaft / motor input), winding at 20 C, nominal pack")
    torques = tuple(round(Q_MAX * f, 2) for f in (0.1, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0))
    print(f"  {'rpm / Nm':>10s}" + "".join(f"{q:8.2f}" for q in torques) + "    I_q A")
    for rpm in (1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000):
        line = f"  {rpm:10d}"
        for q in torques:
            st = motor_state(q, rpm, V_BUS_NOM)
            line += f"{st['eta_m']:8.3f}" if st["feasible"] else f"{'--':>8s}"
        print(line + "    " + " ".join(f"{q/KT:4.1f}" for q in torques))
    print(f"  ('--': the modulation limit does not allow that speed at that torque on the nominal pack)")
    print()
    print("  ESC EFFICIENCY vs bus current at nominal pack voltage")
    currents = (5, 10, 20, 30, 40, 60, ESC_I_CONT)
    print("  " + "".join(f"{I:8.0f} A" for I in currents))
    line = "  "
    for I in currents:
        P = I * V_BUS_NOM
        line += f"{(P - esc_loss(I, V_BUS_NOM))/P:10.3f}"
    print(line + f"   (layer 1 assumed a flat {pd.ETA_ESC:.2f})")
    print()
    print("  BACK-EMF CEILING (rpm) vs torque current and pack state — the rpm above which the")
    print("  motor cannot be driven; layer 1 used a flat RPM_CAP of {:,.0f} rpm (the U11's KV)".format(pd.RPM_CAP))
    print(f"  {'I_q A':>8s}" + "".join(f"{k:>18s}" for k in V_OC))
    for I_q in (0.0, 0.25 * I_MAX, 0.5 * I_MAX, 0.75 * I_MAX, I_MAX):
        print(f"  {I_q:8.1f}" + "".join(f"{rpm_cap(v, I_q):18,.0f}" for v in V_OC.values()))
    print()
    print(f"  COPPER TEMPERATURE for the losses (NOT a thermal verdict, A-46): single node, R_th {R_TH_REF:.3f} K/W at sea level")
    print(f"  and {V_COOL_REF:.1f} m/s inflow, scaling (rho V_cool)^-1/2 (ASSUMED), anchored so {I_MAX:.1f} A continuous at sea level")
    print(f"  = {T_WIND_RATED:.0f} C winding at {T_AMB_RATED:.0f} C ambient (the rating anchor install's network also uses). The winding")
    print(f"  VERDICT against the {T_WIND_MAX:.0f} C limit (class H less {180 - T_WIND_MAX:.0f} K, ASSUMED), the derate and the rail dwell are")
    print(f"  fischer26e_install.py's, on these losses at its own winding temperature.")


# ────────────────────────────────────── 5. powertrain equilibria, flight points
def drag_at(V, rho, mu, m=MTOW):
    """Level-flight drag from layer 1's polar at (V, rho)."""
    return pd.power_required_level(m, V, rho, mu, hotel=0.0)[3]


def climb_speed(h, dT=0.0, m=MTOW):
    """1.3 Vs at altitude — the speed layer 1 climbs at."""
    rho = atm(h, dT)[0]
    return pd.CRUISE_VS_MARGIN * pd.stall_speed(m, rho)


def trim_point(prop, V, h, dT=0.0, V_oc=None, var=None, loss_scale=1.0,
               T_req=None, m=MTOW, mot=None):
    """Thrust = drag equilibrium: the rpm at which the prop gives the drag
    at (V, h, dT), then the motor, ESC and pack behind it, with the winding
    temperature converged. Returns None if the prop cannot make the thrust
    below the modulation ceiling."""
    mot = _mot(mot)
    V_oc = V_BUS_NOM if V_oc is None else V_oc
    rho, T_K, mu, a = atm(h, dT)
    T_req = drag_at(V, rho, mu, m) if T_req is None else T_req
    n = rpm_for_thrust(prop, T_req, V, rho, T_K, mu, var)
    if n is None:
        return None
    b = bemt(prop, V, n, rho, T_K, mu, var)
    T_amb = T_K - 273.15
    T_wind = T_amb + 20.0
    st = None
    for _ in range(THERMAL_ITER):
        st = motor_state(b["Q"], n, V_oc, T_wind, loss_scale, mot)
        V_cool = V + induced_velocity(b["T"], rho, prop.D)
        T_wind, runaway = winding_temperature(st["I_q"], n, T_amb, rho, V_cool, loss_scale, mot)
    eta_p = b["T"] * V / b["P"] if b["P"] > 0 else 0.0
    out = dict(prop=prop, V=V, h=h, dT=dT, rho=rho, T_amb=T_amb, mode="trim",
               T=b["T"], T_req=T_req, D=T_req, rpm=n, J=b["J"], CT=b["CT"], CP=b["CP"],
               eta_prop=eta_p, P_shaft=b["P"], Q=b["Q"], M_tip=b["M_tip"],
               V_tip=b["V_tip"], Re_lo=b["Re_lo"], Re_hi=b["Re_hi"],
               n_stall=b["n_stall"], n_buhl=b["n_buhl"], n_multi=b["n_multi"],
               resid=b["resid"], a_w_max=b["a_w_max"], n_annuli=b["n_annuli"],
               alpha_75=b["alpha_75"], T_wind=T_wind, V_cool=V_cool,
               P_el_total=st["P_el"] + HOTEL_W, eta_total=b["T"] * V / st["P_el"],
               rpm_cap=rpm_cap(V_oc, st["I_q"], T_wind, mot), motor=mot)
    out.update({k: v for k, v in st.items() if k not in ("Q", "rpm")})
    return out


def wot_point(prop, V, h, dT=0.0, V_oc=None, var=None, loss_scale=1.0,
              I_lim=None, m=MTOW, mot=None):
    """Full-throttle equilibrium: the rpm where the torque the motor can
    deliver at the modulation-limited pack voltage (clipped at I_lim) equals
    the torque the prop absorbs. Pack sag and winding temperature converged.
    Returns thrust, excess power, rate of climb and the thermal limit."""
    mot = _mot(mot)
    V_oc = V_BUS_NOM if V_oc is None else V_oc
    I_lim = mot.I_MAX if I_lim is None else I_lim
    KT_, KV_ = mot.KT, mot.KV
    rho, T_K, mu, a = atm(h, dT)
    T_amb = T_K - 273.15
    T_wind = T_amb + 40.0
    b = st = None
    n = 0.0
    for _ in range(THERMAL_ITER):
        R = rm_at(T_wind, mot) * loss_scale

        def Q_motor(n_):
            V_pack = V_oc
            I_q = 0.0
            for _i in range(10):
                I_q = (M_MOD_MAX * V_pack - KT_ * n_ * RPM_RAD) / R
                I_q = min(max(I_q, 0.0), I_lim)
                s_ = motor_state(KT_ * I_q, n_, V_oc, T_wind, loss_scale, mot)
                V_pack = s_["V_pack"]
            return KT_ * I_q

        def f(n_):
            return Q_motor(n_) - bemt(prop, V, n_, rho, T_K, mu, var)["Q"]

        n_hi = KV_ * M_MOD_MAX * V_oc
        if f(n_hi) >= 0:
            n = n_hi
        else:
            n = _illinois(f, RPM_FLOOR, n_hi, tol=1e-6)[0]
        b = bemt(prop, V, n, rho, T_K, mu, var)
        st = motor_state(b["Q"], n, V_oc, T_wind, loss_scale, mot)
        V_cool = V + induced_velocity(b["T"], rho, prop.D)
        T_wind, runaway = winding_temperature(st["I_q"], n, T_amb, rho, V_cool, loss_scale, mot)
    D = drag_at(V, rho, mu, m) if V > 0 else 0.0
    roc = (b["T"] - D) * V / (m * G0) if V > 0 else 0.0
    eta_p = b["T"] * V / b["P"] if (b["P"] > 0 and V > 0) else 0.0
    limiter = ("rating" if st["I_q"] >= I_lim - 1e-6 else
               "back-EMF" if st["V_m"] >= M_MOD_MAX * st["V_pack"] - 1e-6 else "torque match")
    out = dict(prop=prop, V=V, h=h, dT=dT, rho=rho, T_amb=T_amb, mode="WOT",
               T=b["T"], D=D, rpm=n, J=b["J"], CT=b["CT"], CP=b["CP"], eta_prop=eta_p,
               P_shaft=b["P"], Q=b["Q"], M_tip=b["M_tip"], V_tip=b["V_tip"],
               Re_lo=b["Re_lo"], Re_hi=b["Re_hi"], n_stall=b["n_stall"],
               n_buhl=b["n_buhl"], n_multi=b["n_multi"], alpha_75=b["alpha_75"],
               resid=b["resid"], a_w_max=b["a_w_max"], n_annuli=b["n_annuli"],
               T_wind=T_wind, V_cool=V_cool, roc=roc, grad=(b["T"] - D) / (m * G0),
               TW=b["T"] / (m * G0), limiter=limiter, P_el_total=st["P_el"] + HOTEL_W,
               rpm_cap=rpm_cap(V_oc, st["I_q"], T_wind, mot), runaway=runaway, motor=mot)
    out.update({k: v for k, v in st.items() if k not in ("Q", "rpm")})
    return out


def service_ceiling(prop, dT=0.0, V_oc=None, roc_min=None, var=None, mot=None):
    """Altitude at which the WOT rate of climb at 1.3 Vs falls to roc_min —
    the same definition layer 1's service_ceiling() uses. Bisection on h."""
    roc_min = SC_ROC_MIN if roc_min is None else roc_min
    f = lambda h: wot_point(prop, climb_speed(h, dT), h, dT, V_oc, var, mot=mot)["roc"] - roc_min
    lo, hi = 0.0, 12000.0
    if f(lo) < 0:
        return 0.0
    if f(hi) > 0:
        return hi
    for _ in range(SC_BISECT):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


SC_BISECT = 12            # 12,000 m / 2^12 = 3 m resolution on the ceiling
SC_ROC_MIN = 0.5          # m/s, the rate of climb that defines the service ceiling —
#                           the same 0.5 m/s layer 1's service_ceiling() defaults to
LAUNCH = pd.launch_case()
V_EXIT = LAUNCH["V_exit"]
ROC_CORNER_GATE = 1.5     # m/s WOT at the mountain corner on the hot day, nominal pack —
#                           a stated operational floor (a 3,200 m climb inside ~36 min);
#                           ASSUMED, written as a decision
T_STATIC_BUILD_PAGE = 111.0   # N, the build page's static thrust on 22 in (CITED, F.1)
CLIMB_ALTS = (pd.FIELD_ELEV_DESIGN, 2000.0, pd.CRUISE_ALT)


def screen_family(var=None, mot=None, static=True, anchors=False, pair=False):
    """Every prop in the family at the points the selection rule uses (and
    the static point the report prints, unless static=False). With pair,
    each prop is put on its OWN R-PD-MOTOR motor (pair_motor) — the motor
    and the prop are chosen together; with anchors, the pair's worst shortfall
    against layer 1's WOT table at its two ends is recorded."""
    rows = []
    for B in BLADE_COUNTS:
        for D_in in DIAMETERS_IN:
            for pdr in PITCH_RATIOS:
                p = Prop(D_in, pdr, B=B)
                m = pair_motor(p) if pair else mot
                rows.append(evaluate_pair(p, m, var, static, anchors or pair))
    return rows


def evaluate_pair(p, m, var=None, static=True, anchors=True):
    """One prop on one motor at the selection points."""
    cr = trim_point(p, V_CRUISE_TAS, pd.CRUISE_ALT, var=var, mot=m)
    la = wot_point(p, V_EXIT, 0.0, var=var, mot=m)
    st0 = wot_point(p, 0.0, 0.0, var=var, mot=m) if static else None
    corner = wot_point(p, climb_speed(pd.CRUISE_ALT_MAX, pd.DT_HOT), pd.CRUISE_ALT_MAX,
                       pd.DT_HOT, var=var, mot=m)
    # the fastest-turning WOT point of the operating envelope: the ISA climb
    # at the top of the envelope (thin air, the torque rating lets the prop
    # run up) — the tip-Mach gate's point
    top = wot_point(p, climb_speed(pd.CRUISE_ALT_MAX), pd.CRUISE_ALT_MAX, var=var, mot=m)
    pts = [x for x in (la, st0, corner, top) if x is not None]
    row = dict(prop=p, cruise=cr, launch=la, static=st0, corner=corner, top=top, motor=m,
               M_tip=max(x["M_tip"] for x in pts))
    if anchors:
        row["table_short"] = max(1 - wot_shaft(p, h, m) / pd_shaft_required(h)
                                 for h in (H_SIZE_DENSE, H_SIZE_THIN))
    return row


def _gate_reasons(r):
    why = []
    if r["cruise"] is None or not r["cruise"]["feasible"]:
        why.append("cannot hold cruise")
    if r.get("table_short", 0.0) > WOT_TABLE_TOL:
        why.append(f"R-PD-MOTOR table short {r['table_short']:.1%}")
    if r["launch"]["grad"] < pd.CAT_CLIMB_GATE:
        why.append(f"launch gradient {r['launch']['grad']:.3f} < {pd.CAT_CLIMB_GATE:.2f}")
    if r["M_tip"] > M_MODEL_MAX:
        why.append(f"tip M {r['M_tip']:.3f} > {M_MODEL_MAX:.1f}")
    if r["corner"]["roc"] < ROC_CORNER_GATE:
        why.append(f"corner RoC {r['corner']['roc']:.2f} < {ROC_CORNER_GATE:.1f}")
    return why


M_MODEL_MAX = 0.5          # the section model's Mach validity (Prandtl-Glauert on cl), section 2 — gate (e)


def select_prop(rows):
    """The rule: the lowest cruise electrical power among the PAIRS (each
    prop on its own R-PD-MOTOR motor) that (a) make the catapult climb-
    gradient gate at release, (b) hold ROC_CORNER_GATE at the mountain corner
    on the hot day, (c) hold the cruise point below the modulation ceiling,
    (d) deliver layer 1's WOT table at both ends to within WOT_TABLE_TOL,
    and (e) keep the tip Mach at every screened WOT point (launch, static,
    hot corner, ISA top of the envelope) inside the section model's M_MODEL_MAX.
    Returns (row, reasons, met). If NO pair passes all five, the gates are
    taken in their stated order of authority — (c), (d) and (a) are layer
    1's; (e) is this model's validity; (b) is this module's ASSUMED operating
    floor — and the row returned is the lowest-cruise-power pair that passes
    (c), (d), (a) and (e), else (c), (d) and (a), with `met` False: the report
    publishes the failed gate and the analysis proceeds on that prop rather
    than stopping. If not even (c), (d) and (a) can be met, the row that holds
    cruise with the best launch gradient is returned, also with `met` False."""
    reasons = {r["prop"]: _gate_reasons(r) for r in rows}

    def lowest(cands):
        return min(cands, key=lambda r: r["cruise"]["P_el_total"]) if cands else None

    best = lowest([r for r in rows if not reasons[r["prop"]]])
    if best is not None:
        return best, reasons, True
    holding = [r for r in rows if r["cruise"] is not None and r["cruise"]["feasible"]
               and r.get("table_short", 0.0) <= WOT_TABLE_TOL]
    launching = [r for r in holding if r["launch"]["grad"] >= pd.CAT_CLIMB_GATE]
    best = lowest([r for r in launching if r["M_tip"] <= M_MODEL_MAX]) or lowest(launching)
    if best is None:
        best = max(holding or rows, key=lambda r: r["launch"]["grad"])
    return best, reasons, False


def windmill_point(prop, V, h=0.0, dT=0.0, var=None):
    """The zero-torque (freewheeling) state of an UNFOLDED prop at speed V:
    the rpm at which Q = 0, and the drag it makes there. This is where the
    Buhl branch does its work. Returns None if no zero-torque rpm exists
    below the no-load ceiling."""
    rho, T_K, mu, a = atm(h, dT)
    f = lambda n: bemt(prop, V, n, rho, T_K, mu, var)["Q"]
    n_hi = 12000.0
    if f(RPM_FLOOR) > 0 or f(n_hi) < 0:
        return None
    n = _illinois(f, RPM_FLOOR, n_hi, tol=1e-7)[0]
    b = bemt(prop, V, n, rho, T_K, mu, var)
    return dict(rpm=n, T=b["T"], J=b["J"], n_buhl=b["n_buhl"], n_stall=b["n_stall"],
                D_ac=drag_at(V, rho, mu), a_w_max=b["a_w_max"])


# ══════════════ 6. the R-PD-MOTOR motor and the chosen propeller, at import
# The motor and the propeller are a PAIR: layer 1's requirement is on the
# pair's shaft power, and the prop the rule picks depends on the motor. So:
#   1. screen the family on a first-guess motor from the similarity laws —
#      torque-limited, P ~ Q n with Q ~ n^2 on a fixed prop, so P ~ kq^1.5 and
#      kq = F^(2/3); back-EMF-limited, P ~ n^3 with n ~ KV, so kkv = F^(1/3);
#   2. solve kq so the chosen prop's WOT shaft power at 1.3 Vs meets layer 1's
#      table at its DENSE end (sea level, where the torque rating governs) and
#      kkv so it meets it at the THIN end (SURROGATE_H_MAX, where the back-EMF
#      ceiling governs), alternating until both hold;
#   3. re-screen the family on that motor and re-select; repeat if the choice
#      moved. Section 8 re-derives the whole WOT table on the result and
#      publishes it against layer 1's as the convergence check.
F_MOTOR = pd.MOTOR_POWER_FACTOR
KQ_FIRST = F_MOTOR ** (2 / 3)
KKV_FIRST = F_MOTOR ** (1 / 3)
MOTOR_FIRST = Motor("first guess from the similarity laws", KQ_FIRST, KKV_FIRST)
SURROGATE_H_MAX = 10000.0     # m, the top of the WOT table (layer 1's table spans the same densities)
SURROGATE_H_STEP = 1000.0     # m
H_SIZE_DENSE = 0.0
H_SIZE_THIN = SURROGATE_H_MAX
MOTOR_SIZE_TOL_W = 0.01       # W, the root tolerance on each anchor
MOTOR_SIZE_ROUNDS = 4         # alternations of the two one-dimensional solves
WOT_TABLE_TOL = 0.03          # the tolerance on the WOT table against layer 1's, fraction — a stated
#                               band (the section model's own band on eta_climb is wider)


def pd_shaft_required(h):
    """Layer 1's required WOT shaft power at 1.3 Vs at altitude h (ISA): its
    U11 table x MOTOR_POWER_FACTOR, interpolated in density."""
    return pd.shaft_power_available(climb_speed(h), atm(h)[0])


def wot_shaft(prop, h, mot):
    return wot_point(prop, climb_speed(h), h, mot=mot)["P_shaft"]


def size_motor(prop, kq=KQ_FIRST, kkv=KKV_FIRST, fix_kv=False):
    """(kq, kkv, residual_dense_W, residual_thin_W): the torque and KV scales
    at which `prop` absorbs layer 1's required shaft power at both ends of
    the table. With fix_kv the KV is held at the U11's and only the dense end
    is solved (the torque-only motor the report compares against)."""
    P_dense, P_thin = pd_shaft_required(H_SIZE_DENSE), pd_shaft_required(H_SIZE_THIN)
    kkv = 1.0 if fix_kv else kkv
    for _ in range(1 if fix_kv else MOTOR_SIZE_ROUNDS):
        f = lambda k: wot_shaft(prop, H_SIZE_DENSE, Motor("sizing", k, kkv)) - P_dense
        kq = _illinois(f, 0.5 * kq, 2.0 * kq, tol=MOTOR_SIZE_TOL_W)[0]
        if fix_kv:
            break
        g = lambda k: wot_shaft(prop, H_SIZE_THIN, Motor("sizing", kq, k)) - P_thin
        kkv = _illinois(g, 0.7 * kkv, 1.5 * kkv, tol=MOTOR_SIZE_TOL_W)[0]
    mot = Motor("sizing", kq, kkv)
    return (kq, kkv, wot_shaft(prop, H_SIZE_DENSE, mot) - P_dense,
            wot_shaft(prop, H_SIZE_THIN, mot) - P_thin)


def pair_motor(prop, steps=None):
    """The R-PD-MOTOR motor FOR this prop, by the similarity laws themselves:
    from the first guess, kq x (P_req / P)^(2/3) at the dense anchor and kkv x
    (P_req / P)^(1/3) at the thin anchor, PAIR_LAW_STEPS times. Cheap enough
    to give every prop in the family its own motor; the chosen pair is then
    solved exactly by size_motor(). Scales are held inside PAIR_SCALE_BOUNDS
    (a prop that cannot absorb the table at any sane motor fails gate (d))."""
    steps = PAIR_LAW_STEPS if steps is None else steps
    lo, hi = PAIR_SCALE_BOUNDS
    P_dense, P_thin = pd_shaft_required(H_SIZE_DENSE), pd_shaft_required(H_SIZE_THIN)
    kq, kkv = KQ_FIRST, KKV_FIRST
    for _ in range(steps):
        kq = min(hi, max(lo, kq * (P_dense / wot_shaft(prop, H_SIZE_DENSE, Motor("pair", kq, kkv))) ** (2 / 3)))
        kkv = min(hi, max(lo, kkv * (P_thin / wot_shaft(prop, H_SIZE_THIN, Motor("pair", kq, kkv))) ** (1 / 3)))
    return Motor(f"R-PD-MOTOR for {prop.name} (similarity laws)", kq, kkv)


PAIR_LAW_STEPS = 2
PAIR_SCALE_BOUNDS = (0.5, 2.0)    # search bounds on kq and kkv — a numerical guard, not a design value
SCREEN_PAIRS = screen_family(pair=True)
_row, _why, PAIR_GATES_MET = select_prop(SCREEN_PAIRS)
# the chosen pair solved exactly, and its row re-evaluated on that motor
MOTOR_KQ, MOTOR_KKV, MOTOR_SIZE_RESID_DENSE_W, MOTOR_SIZE_RESID_THIN_W = size_motor(
    _row["prop"], _row["motor"].kq, _row["motor"].kkv)
MOTOR = Motor("R-PD-MOTOR: the U11 class scaled in torque and KV", MOTOR_KQ, MOTOR_KKV)
CHOSEN_ROW = evaluate_pair(_row["prop"], MOTOR)       # every function defaults to MOTOR from here on
SCREEN = [CHOSEN_ROW if r is _row else r for r in SCREEN_PAIRS]
SCREEN_REASONS = dict(_why)
SCREEN_REASONS[CHOSEN_ROW["prop"]] = _gate_reasons(CHOSEN_ROW)
PROP_GATES_MET = not SCREEN_REASONS[CHOSEN_ROW["prop"]]
BLADE_WORD = {2: "two", 3: "three"}
BEST_28 = min((r for r in SCREEN if r["prop"].D_in == pd.PROP_D_IN and r["prop"].B == B_BLADES and r["cruise"] is not None),
              key=lambda r: (len(SCREEN_REASONS[r["prop"]]) > 0, r["cruise"]["P_el_total"]))   # at layer 1's snapshot diameter
BEST_3BL = min((r for r in SCREEN if r["prop"].B == 3 and r["cruise"] is not None),
               key=lambda r: (len(SCREEN_REASONS[r["prop"]]) > 0, r["cruise"]["P_el_total"]))
_row_at = {(r["prop"].D_in, r["prop"].PD, r["prop"].B): r for r in SCREEN}
TIP_MACH_TREND = [(d, _row_at[(d, CHOSEN_ROW["prop"].PD, CHOSEN_ROW["prop"].B)]["M_tip"])
                  for d in DIAMETERS_IN[-2:]]      # tip Mach at the chosen P/D over the last diameter step
SELECTION_STABLE = PROP_GATES_MET == PAIR_GATES_MET    # the exact motor leaves the verdict where the laws put it
PAIR_LAW_KQ_ERR = _row["motor"].kq / MOTOR_KQ - 1       # how far the similarity-law motor was from the exact one
PAIR_LAW_KKV_ERR = _row["motor"].kkv / MOTOR_KKV - 1
PROP = CHOSEN_ROW["prop"]
PROP_D_IN = PROP.D_in
PROP_D = PROP.D
PROP_PD = PROP.PD
PROP_PITCH_IN = PROP.pitch / IN_M
PROP_SOLIDITY, BLADE_AR = solidity(PROP)
PROP_MASS_BUILT, PROP_BLADE_MASS = prop_mass(PROP)
PROP_MASS_DELTA = PROP_MASS_BUILT - pd.PROP_MASS      # against the layer-1 snapshot
# the motor this module now models, as exported constants
KV = MOTOR.KV
KT = MOTOR.KT
RM = MOTOR.RM
I0 = MOTOR.I0
I_MAX = MOTOR.I_MAX
Q_MAX = MOTOR.Q_MAX
N_NOLOAD_NOM = MOTOR.N_NOLOAD_NOM
P_NOLOAD_NOM = MOTOR.P_NOLOAD_NOM
R_TH_REF = MOTOR.R_TH_REF
V_COOL_REF = MOTOR.V_COOL_REF
MOTOR_MASS = MOTOR.mass               # torque-scaled, layer 1's rule (ASSUMED)
MOTOR_MASS_DELTA = MOTOR_MASS - pd.MOTOR_MASS
# the torque-only alternative: the U11's KV kept, the rating scaled to the dense end
KQ_TORQUE_ONLY = size_motor(PROP, fix_kv=True)[0]
MOTOR_TORQUE_ONLY = Motor("U11 class scaled in torque only (KV kept)", KQ_TORQUE_ONLY, 1.0)
# what the U11 itself does on this aircraft with the chosen prop
LAUNCH_U11 = wot_point(PROP, V_EXIT, 0.0, mot=MOTOR_U11)
CORNER_HOT_U11 = wot_point(PROP, climb_speed(pd.CRUISE_ALT_MAX, pd.DT_HOT), pd.CRUISE_ALT_MAX, pd.DT_HOT,
                           mot=MOTOR_U11)
# the best corner any prop in the family reaches on this motor, and the power
# factor the chosen pair would need to hold the corner gate: the motor grown
# along the same similarity laws (kq ~ F^(2/3), kkv ~ F^(1/3)) from this one
CORNER_BEST_ROW = max(SCREEN, key=lambda r: r["corner"]["roc"])
CORNER_FACTOR_MAX = 3.0       # search bound on the power factor, x layer 1's (a search limit, not a design value)


def motor_at_factor(F):
    r = F / F_MOTOR
    return Motor(f"R-PD-MOTOR grown to factor {F:.3f}", MOTOR_KQ * r ** (2 / 3), MOTOR_KKV * r ** (1 / 3))


def _corner_roc(F):
    return wot_point(PROP, climb_speed(pd.CRUISE_ALT_MAX, pd.DT_HOT), pd.CRUISE_ALT_MAX, pd.DT_HOT,
                     mot=motor_at_factor(F))["roc"]


if CHOSEN_ROW["corner"]["roc"] >= ROC_CORNER_GATE:
    F_CORNER_GATE = None      # met on the R-PD-MOTOR motor
elif _corner_roc(CORNER_FACTOR_MAX * F_MOTOR) < ROC_CORNER_GATE:
    F_CORNER_GATE = float("inf")   # no motor along these laws reaches it on this prop
else:
    F_CORNER_GATE = _illinois(lambda F: _corner_roc(F) - ROC_CORNER_GATE, F_MOTOR,
                              CORNER_FACTOR_MAX * F_MOTOR, tol=1e-4)[0]
CRUISE = CHOSEN_ROW["cruise"]
LAUNCH_PT = CHOSEN_ROW["launch"]
STATIC_SL = CHOSEN_ROW["static"]
CORNER_HOT = CHOSEN_ROW["corner"]
CLIMB_PTS = {h: wot_point(PROP, climb_speed(h), h) for h in CLIMB_ALTS + (pd.CRUISE_ALT_MAX,)}
CORNER_ISA = CLIMB_PTS[pd.CRUISE_ALT_MAX]
# the brief's thermal corner: +50 C AMBIENT at the 4,700 m corner — an
# ISA offset derived from the envelope, not typed
DT_BRIEF_HOT = pd.T_AMB_MAX - (pd.T_SL - 273.15 - pd.LAPSE * pd.CRUISE_ALT_MAX)
BRIEF_HOT = wot_point(PROP, climb_speed(pd.CRUISE_ALT_MAX, DT_BRIEF_HOT), pd.CRUISE_ALT_MAX, DT_BRIEF_HOT)
STATIC_SL_HOT = wot_point(PROP, 0.0, 0.0, pd.DT_HOT)
_rho_c, _T_c, _mu_c, _a_c = atm(pd.CRUISE_ALT_MAX)
V_CRUISE_CORNER = pd.cruise_point(MTOW, _rho_c, _mu_c)[0]     # layer 1's best-endurance speed there
CRUISE_CORNER = trim_point(PROP, V_CRUISE_CORNER, pd.CRUISE_ALT_MAX)
CRUISE_END_OF_MISSION = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, V_oc=V_OC["end of mission"])
CRUISE_COLD = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, dT=pd.DT_COLD)
CRUISE_HOT = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, dT=pd.DT_HOT)
BUILD_22 = [r for r in SCREEN if r["prop"].D_in == 22.0 and r["prop"].B == B_BLADES]
T_STATIC_22_BEST = max(r["static"]["T"] for r in BUILD_22)

# the published efficiencies — the numbers every endurance figure moves with
ETA_PROP_CRUISE_BEMT = CRUISE["eta_prop"]
ETA_PROP_CLIMB_BEMT = sum(CLIMB_PTS[h]["eta_prop"] for h in CLIMB_ALTS) / len(CLIMB_ALTS)
ETA_MOTOR_CRUISE = CRUISE["eta_m"]
ETA_ESC_CRUISE = CRUISE["eta_esc"]
P_EL_CRUISE_W = CRUISE["P_el_total"]             # incl. hotel, at the pack terminals
P_SHAFT_CRUISE_W = CRUISE["P_shaft"]
RPM_CRUISE = CRUISE["rpm"]
J_CRUISE = CRUISE["J"]
T_STATIC_SL_N = STATIC_SL["T"]
TW_STATIC = STATIC_SL["TW"]
T_LAUNCH_N = LAUNCH_PT["T"]
GRAD_LAUNCH = LAUNCH_PT["grad"]
FOM_STATIC_BEMT = T_STATIC_SL_N / momentum_static_thrust(STATIC_SL["P_shaft"], RHO_SL, PROP_D)
TIP_SPEED_CRUISE = CRUISE["V_tip"]
TIP_MACH_CRUISE = CRUISE["M_tip"]
TIP_SPEED_WOT_SL = STATIC_SL["V_tip"]
TIP_MACH_WOT_SL = STATIC_SL["M_tip"]
TIP_MACH_MAX = max(p_["M_tip"] for p_ in (STATIC_SL, STATIC_SL_HOT, LAUNCH_PT, CORNER_HOT, BRIEF_HOT, *CLIMB_PTS.values()))
BPF_CRUISE_HZ = PROP.B * RPM_CRUISE / 60.0
BPF_CLIMB_HZ = PROP.B * CLIMB_PTS[pd.CRUISE_ALT]["rpm"] / 60.0
WINDMILL_VD = windmill_point(PROP, V_D)
SERVICE_CEILING_ISA = service_ceiling(PROP)
SERVICE_CEILING_HOT = service_ceiling(PROP, dT=pd.DT_HOT)
SERVICE_CEILING_END = service_ceiling(PROP, V_oc=V_OC["end of mission"])

# ─────────────────────────────────── 7. the band from named model choices
BAND_VARIANTS = [
    ("nominal", dict(VARIANT_NOMINAL)),
    ("section cd_min +20% (rougher blade, lower Re than the fit)", dict(VARIANT_NOMINAL, cd0_scale=1.2)),
    ("section cd_min -20% (cleaner blade)", dict(VARIANT_NOMINAL, cd0_scale=0.8)),
    ("roughness +0.003 on cd (field-worn leading edge)", dict(VARIANT_NOMINAL, cd_add=0.003)),
    ("pitch quoted on the flat bottom: chord-line pitch -2 deg", dict(VARIANT_NOMINAL, pitch_offset_deg=-2.0)),
    ("cl_max -0.10 (section data scatter at Re 1e5)", dict(VARIANT_NOMINAL, clmax_shift=-0.10)),
    ("LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg",
     dict(VARIANT_NOMINAL, cd0_scale=1.2, cd_add=0.003, clmax_shift=-0.10, pitch_offset_deg=-2.0)),
    ("HIGH: cd_min -20%", dict(VARIANT_NOMINAL, cd0_scale=0.8)),
]


def _band():
    out = []
    for name, var in BAND_VARIANTS:
        cr = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, var=var)
        cl = wot_point(PROP, climb_speed(pd.CRUISE_ALT), pd.CRUISE_ALT, var=var)
        la = st = None
        if name.startswith(("nominal", "LOW", "HIGH")):
            la = wot_point(PROP, V_EXIT, 0.0, var=var)
            st = wot_point(PROP, 0.0, 0.0, var=var)
        out.append((name, var, cr, cl, la, st))
    return out


BAND = _band()
_by_name = {n: (cr, cl, la, st) for n, _, cr, cl, la, st in BAND}
ETA_PROP_CRUISE_LO = _by_name["LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg"][0]["eta_prop"]
ETA_PROP_CRUISE_HI = _by_name["HIGH: cd_min -20%"][0]["eta_prop"]
ETA_PROP_CLIMB_LO = _by_name["LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg"][1]["eta_prop"]
ETA_PROP_CLIMB_HI = _by_name["HIGH: cd_min -20%"][1]["eta_prop"]
T_STATIC_SL_LO = _by_name["LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg"][3]["T"]
GRAD_LAUNCH_LO = _by_name["LOW: cd_min +20%, +0.003, cl_max -0.10, pitch -2 deg"][2]["grad"]
BEMT_STATIC_OPTIMISM = 0.10   # BEMT at J = 0 reads high against a thrust stand by
#                               up to this fraction on small props (UIUC propeller
#                               database, Brandt & Selig 2011, vs. BEMT) — ASSUMED band


# ─────────────────────── 8. hand the efficiencies back to layer 1's mission
def _shaft_surrogate_table(prop, var=None, h_max=SURROGATE_H_MAX, step=SURROGATE_H_STEP, mot=None):
    """WOT shaft power at 1.3 Vs, tabulated against density, so layer 1's
    climb can be re-run on the BEMT power-available without a BEMT solve
    per climb step."""
    tab = []
    h = 0.0
    while h <= h_max + 1e-9:
        rho = atm(h)[0]
        w = wot_point(prop, climb_speed(h), h, var=var, mot=mot)
        tab.append((rho, w["P_shaft"]))
        h += step
    return sorted(tab)


SHAFT_SURROGATE = _shaft_surrogate_table(PROP)
# layer 1's SHAFT_WOT_TABLE is v1's U11 on v1's prop: re-run it on THIS aircraft (the climb speed moved with
# the mass) to show the snapshot itself still holds
PD_V1 = 0.80                  # P/D of v1's selection, the "26x20.8 in" pd.ETA_PROP_CRUISE cites — CITED
PROP_V1 = Prop(pd.PROP_D_IN, PD_V1)
SHAFT_SURROGATE_U11 = _shaft_surrogate_table(PROP_V1, mot=MOTOR_U11)
SHAFT_SURROGATE_TQ = _shaft_surrogate_table(PROP, mot=MOTOR_TORQUE_ONLY)
WOT_TABLE_CHECK = [(rho, P, pd.shaft_power_available(0.0, rho), Pu, pd.shaft_power_available_u11(0.0, rho), Pt)
                   for (rho, P), (_, Pu), (_, Pt) in zip(SHAFT_SURROGATE, SHAFT_SURROGATE_U11, SHAFT_SURROGATE_TQ)]
WOT_TABLE_WORST = max(abs(P / Pr - 1) for _, P, Pr, _, _, _ in WOT_TABLE_CHECK)
WOT_TABLE_U11_WORST = max(abs(Pu / Pur - 1) for _, _, _, Pu, Pur, _ in WOT_TABLE_CHECK)
WOT_TABLE_TQ_WORST = min(Pt / Pr - 1 for _, _, Pr, _, _, Pt in WOT_TABLE_CHECK)
WOT_TABLE_TQ_BEST = max(Pt / Pr - 1 for _, _, Pr, _, _, Pt in WOT_TABLE_CHECK)
KQ_V1 = next(r["motor"].kq for r in SCREEN_PAIRS if r["prop"] == PROP_V1)   # the torque v1's prop would need
WOT_TABLE_CONVERGED = WOT_TABLE_WORST <= WOT_TABLE_TOL


def shaft_power_available_bemt(V_air, rho, m=None):
    """Drop-in for pd.shaft_power_available: linear interpolation of the
    WOT BEMT shaft power in density (the climb speed is 1.3 Vs at that
    density, which is what layer 1 calls it with). With m, the motor is
    scaled at layer 1's constant power loading (pd.motor_power_factor(m)
    against the frozen pd.MOTOR_POWER_FACTOR this table was built for), so
    pd.size_design() can be run through it."""
    k = 1.0 if m is None else pd.motor_power_factor(m) / pd.MOTOR_POWER_FACTOR
    return k * _shaft_surrogate_interp(rho)


def _shaft_surrogate_interp(rho):
    tab = SHAFT_SURROGATE
    if rho <= tab[0][0]:
        return tab[0][1]
    if rho >= tab[-1][0]:
        return tab[-1][1]
    for (r0, p0), (r1, p1) in zip(tab, tab[1:]):
        if r0 <= rho <= r1:
            return p0 + (p1 - p0) * (rho - r0) / (r1 - r0)
    return tab[-1][1]


def run_pd_with(fn, eta_cr, eta_cl, shaft_fn=None, *args, **kw):
    """Call a layer-1 function with its ETA_PROP_CRUISE / ETA_PROP_CLIMB (and
    optionally shaft_power_available) swapped for this module's, restoring
    layer 1 afterwards whatever happens. The controlled way the brief asks
    for; layer 1's own frozen constants are never rebound anywhere else."""
    saved = (pd.ETA_PROP_CRUISE, pd.ETA_PROP_CLIMB, pd.shaft_power_available)
    try:
        pd.ETA_PROP_CRUISE = eta_cr
        pd.ETA_PROP_CLIMB = eta_cl
        if shaft_fn is not None:
            pd.shaft_power_available = shaft_fn
        return fn(*args, **kw)
    finally:
        pd.ETA_PROP_CRUISE, pd.ETA_PROP_CLIMB, pd.shaft_power_available = saved


def onstation_full_chain(P_el_cruise_total, E_climb):
    """Layer 1's energy bookkeeping (endurance_at) with THIS module's cruise
    electrical power: (usable / (1 + reserve) - climb - descent) / P."""
    return (pd.E_USABLE_WH / (1 + pd.RESERVE_FRAC) - E_climb - pd.MISSION["E_desc"]) / P_el_cruise_total


T_ONSTATION_L1 = pd.T_ONSTATION_AVAIL
_ETA_SWAP = run_pd_with(pd.endurance_at, ETA_PROP_CRUISE_BEMT, ETA_PROP_CLIMB_BEMT, None, pd.FIELD_ELEV_DESIGN)
_ETA_SWAP_BEMT = run_pd_with(pd.endurance_at, ETA_PROP_CRUISE_BEMT, ETA_PROP_CLIMB_BEMT, shaft_power_available_bemt,
                             pd.FIELD_ELEV_DESIGN)
T_ONSTATION_ETA_SWAP = _ETA_SWAP[0]
T_ONSTATION_ETA_SWAP_BEMT = _ETA_SWAP_BEMT[0]
E_CLIMB_BEMT_WH = _ETA_SWAP_BEMT[4]
T_CLIMB_ROC_TOP = _ETA_SWAP_BEMT[3]
T_ONSTATION_FULL = onstation_full_chain(P_EL_CRUISE_W, E_CLIMB_BEMT_WH)
VAR_LOW = BAND_VARIANTS[6][1]
VAR_HIGH = BAND_VARIANTS[7][1]
LOSS_BAND = 0.10          # +/- on every motor and ESC loss constant — the brief's band
E_CLIMB_LO_WH = run_pd_with(pd.endurance_at, ETA_PROP_CRUISE_LO, ETA_PROP_CLIMB_LO,
                            shaft_power_available_bemt, pd.FIELD_ELEV_DESIGN)[4]
E_CLIMB_HI_WH = run_pd_with(pd.endurance_at, ETA_PROP_CRUISE_HI, ETA_PROP_CLIMB_HI,
                            shaft_power_available_bemt, pd.FIELD_ELEV_DESIGN)[4]
P_EL_CRUISE_LO_W = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, var=VAR_LOW,
                              loss_scale=1 + LOSS_BAND)["P_el_total"]
P_EL_CRUISE_HI_W = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, var=VAR_HIGH,
                              loss_scale=1 - LOSS_BAND)["P_el_total"]
T_ONSTATION_FULL_LO = onstation_full_chain(P_EL_CRUISE_LO_W, E_CLIMB_LO_WH)
T_ONSTATION_FULL_HI = onstation_full_chain(P_EL_CRUISE_HI_W, E_CLIMB_HI_WH)
SC_PD_WITH_BEMT = run_pd_with(pd.service_ceiling, ETA_PROP_CRUISE_BEMT, ETA_PROP_CLIMB_BEMT, shaft_power_available_bemt)
P_EL_CRUISE_PD_CHAIN_W = run_pd_with(pd.power_required_level, ETA_PROP_CRUISE_BEMT, ETA_PROP_CLIMB_BEMT, None,
                                     MTOW, V_CRUISE_TAS, pd.RHO_CR, pd.MU_CR)[0]


# ─────────────────────────── 9. the cold copper and the failed-fold case
# (rev 3, A-46: the thermal transient — the rail dwell to the winding limit —
# moved to fischer26e_install.py with the heat path; this file keeps the losses)
RM_COLD_RATIO = rm_at(pd.T_AMB_MIN) / RM        # copper at -40 C


def locked_prop_drag(prop, V, h=0.0, dT=0.0, var=None):
    """An unfolded prop that has STOPPED (motor braked, blades not folded)
    at speed V: the deep windmill-brake state, where the Buhl branch is the
    momentum model. Evaluated at the rpm floor; returns thrust (negative =
    drag), the annuli in the Buhl state, and the aircraft drag for scale."""
    rho, T_K, mu, a = atm(h, dT)
    b = bemt(prop, V, RPM_FLOOR, rho, T_K, mu, var)
    return dict(T=b["T"], n_buhl=b["n_buhl"], n_stall=b["n_stall"], D_ac=drag_at(V, rho, mu),
                rpm=RPM_FLOOR, a_w_max=b["a_w_max"])


LOCKED_VD = locked_prop_drag(PROP, V_D)
LOCKED_GLIDE = locked_prop_drag(PROP, pd.glide()[2], pd.CRUISE_ALT)
# The Buhl branch needs a_w > A_W_BUHL: a disc that stops nearly half the
# flow through it. A 6-7% solidity two-blade in the brake state stops a few
# percent (a_w_max is printed), so the branch is exercised on a synthetic
# turbine-pitched blade — flat pitch, negative offset, high tip-speed ratio —
# in selfcheck(), and the report says it never fires on the real family.
TURBINE_TEST_PROP = Prop(26.0, 0.05, pitch_offset_deg=-4.0)
TURBINE_TEST_RPM = 8000.0


def sensitivity_grid():
    """On-station hours (full chain) over the cruise-eta band x a +/-10% band
    on every motor and ESC loss. The climb energy is the nominal BEMT climb."""
    rows = []
    for lbl, var in (("eta LOW", VAR_LOW), ("eta nominal", VARIANT_NOMINAL),
                     ("eta HIGH", VAR_HIGH)):
        cells = []
        for ls in (1 - LOSS_BAND, 1.0, 1 + LOSS_BAND):
            cr = trim_point(PROP, V_CRUISE_TAS, pd.CRUISE_ALT, var=var, loss_scale=ls)
            cells.append((ls, cr["eta_prop"], cr["P_el_total"],
                          onstation_full_chain(cr["P_el_total"], E_CLIMB_BEMT_WH)))
        rows.append((lbl, cells))
    return rows


SENSITIVITY = sensitivity_grid()


def map_report(rho, T_K, mu, label, rpm_map=3000.0):
    print()
    print("=" * 84)
    print(f"3. BEMT MAP — C_T, C_P, eta vs J at {rpm_map:.0f} rpm, {label}")
    print("=" * 84)
    print(f"  {N_ANNULI} annuli, Prandtl tip + hub loss, swirl, Buhl for a_w > {A_W_BUHL:.1f}; root scan {PHI_SCAN_DEG:.0f} deg, "
          f"Illinois to {PHI_TOL:.0e} rad; the {B_BLADES}-blade family, plus the chosen prop's other blade counts")
    Js = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1.0]
    props = [Prop(D_in, pdr) for D_in in DIAMETERS_IN for pdr in PITCH_RATIOS]
    props += [Prop(PROP_D_IN, PROP_PD, B=B) for B in BLADE_COUNTS if B != B_BLADES]
    for p in props:
        pdr = p.PD
        rows = [bemt_J(p, J, rho, T_K, mu, rpm_map) for J in Js]
        print(f"\n  {p.name:14s} P/D {pdr:.2f}   Re band at J 0.6: {rows[7]['Re_lo']:.2e}-{rows[7]['Re_hi']:.2e}"
              f"   tip M at J 0: {rows[0]['M_tip']:.3f}   worst residual {max(r['resid'] for r in rows):.1e}")
        print("   J   " + "".join(f"{J:8.2f}" for J in Js))
        print("   C_T " + "".join(f"{r['CT']:8.4f}" for r in rows))
        print("   C_P " + "".join(f"{r['CP']:8.4f}" for r in rows))
        print("   eta " + "".join(f"{r['eta']:8.3f}" for r in rows))
        print("   stalled annuli " + "".join(f"{r['n_stall']:8d}" for r in rows) + "   (Buhl annuli: "
              f"{sum(r['n_buhl'] for r in rows)}, multi-root annuli: {sum(r['n_multi'] for r in rows)})")


# ══════════════════════════════════════════════════════════ reports (partial)
def geometry_report():
    print("=" * 84)
    print("FISCHER 26E — LAYER 3 `prop`: PROPELLER MAP, MOTOR MODEL, POWERTRAIN EQUILIBRIA")
    print("=" * 84)
    print()
    print(f"1. THE PROPELLER FAMILY — folding {'- and '.join(BLADE_WORD[B] for B in BLADE_COUNTS)}-blade, constant geometric pitch, Clark-Y class")
    p = Prop(24.0, 0.6)
    sig, ar = solidity(p)
    print(f"  blades {p.B} (also screened: {', '.join(str(B) for B in BLADE_COUNTS if B != p.B)}), hub at {X_HUB:.0%} R, "
          f"solidity {sig:.4f} per {p.B} blades, blade aspect ratio {ar:.2f} (all diameters)")
    print(f"  chord law c/D = {C_D_ROOT_TERM:.3f} + {C_D_BULGE:.3f} * 4(x-{C_D_X0:.2f})({C_D_X1:.2f}-x)/({C_D_X1:.2f}-{C_D_X0:.2f})^2  (ASSUMED planform)")
    print(f"  pitch law beta(x) = atan(P / 2 pi r) + {PITCH_OFFSET_DEG:.1f} deg, chord-line datum")
    print(f"  {'x=r/R':>7s}{'c/D':>8s}{'c mm (24in)':>13s}{'t/c':>7s}" + "".join(f"{f'beta P/D {pdr:.2f}':>16s}" for pdr in PITCH_RATIOS))
    for x in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 1.0):
        line = f"  {x:7.2f}{p.chord(x)/p.D:8.4f}{p.chord(x)*1000:13.1f}{p.tc(x):7.3f}"
        for pdr in PITCH_RATIOS:
            line += f"{math.degrees(Prop(24.0, pdr).beta(x)):16.2f}"
        print(line)
    clear = pd.BOOM_SPACING - pd.BOOM_D
    print(f"  disc vs booms: boom spacing {pd.BOOM_SPACING:.3f} m (layer 1), inside-to-inside {clear:.3f} m")
    for D_in in DIAMETERS_IN:
        D = D_in * IN_M
        m_tot, m_bl = prop_mass(Prop(D_in, 0.6))
        m3 = prop_mass(Prop(D_in, 0.6, B=3))[0]
        print(f"    {D_in:.0f} in = {D:.3f} m: clearance to each boom {(clear - D)/2*1000:6.1f} mm "
              f"{'OK' if clear - D > 0.04 else 'FAILED: disc fouls the booms'};  "
              f"mass {m_tot*1000:5.1f} g (blades {m_bl*1000:.1f} + hub {HUB_MASS*1000:.0f}), 3-bl {m3*1000:5.1f} g; layer 1 row {pd.PROP_MASS*1000:.0f} g")


def section_report():
    print()
    print("=" * 84)
    print("2. SECTION AERODYNAMICS — Clark-Y class model with Reynolds correction and Viterna post-stall")
    print("=" * 84)
    print(f"  lift slope {A0_SECTION:.2f}/rad, alpha_0 {ALPHA0_SECTION_DEG:+.1f} deg (chord line), cl_max {CLMAX_REF:.2f} at Re {RE_REF:.0e} "
          f"falling {CLMAX_LOGSLOPE:.2f}/decade, cl_min {CLMIN_SECTION:.2f}")
    print(f"  cd_min = {CD0_REF:.4f} (Re_ref/Re)^{CD0_RE_EXP:.2f} + {K_CD:.3f} (cl - {CL_MD:.2f})^2;  Viterna cd_max {CDMAX_VITERNA:.3f};  "
          f"model valid Re {RE_MODEL_MIN:.0e}-{RE_MODEL_MAX:.0e}, M < 0.5")
    print(f"  {'Re':>9s}{'cl_max':>8s}{'cd_min':>8s}{'alpha_s deg':>12s}{'L/D max':>9s}{'cl at L/Dmax':>13s}")
    for Re in (5e4, 1e5, 2e5, 3e5, 5e5, 1e6):
        clm = clmax_re(Re)
        best = max(((section_cl_cd(math.radians(a / 4), Re)[0] / section_cl_cd(math.radians(a / 4), Re)[1], a / 4)
                    for a in range(-12, 60)), key=lambda t: t[0])
        a_s = math.degrees(ALPHA_STALL_OVERSHOOT * clm / A0_SECTION) + ALPHA0_SECTION_DEG
        print(f"  {Re:9.0e}{clm:8.3f}{cd0_re(Re):8.4f}{a_s:12.2f}{best[0]:9.1f}{section_cl_cd(math.radians(best[1]), Re)[0]:13.3f}")
    print(f"  {'alpha deg':>10s}" + "".join(f"{a:8.0f}" for a in (-10, -5, 0, 4, 8, 12, 16, 20, 30, 45, 60, 90)))
    for Re in (1e5, 3e5):
        cls = [section_cl_cd(math.radians(a), Re)[0] for a in (-10, -5, 0, 4, 8, 12, 16, 20, 30, 45, 60, 90)]
        cds = [section_cl_cd(math.radians(a), Re)[1] for a in (-10, -5, 0, 4, 8, 12, 16, 20, 30, 45, 60, 90)]
        print(f"  cl Re {Re:.0e}" + "".join(f"{c:8.3f}" for c in cls))
        print(f"  cd Re {Re:.0e}" + "".join(f"{c:8.4f}" for c in cds))




def _pt_line(label, p):
    """One fixed-width line of an equilibrium point."""
    if p is None:
        return f"  {label:34s}{'CANNOT HOLD THE POINT below the modulation ceiling':>50s}"
    lim = p.get("limiter", "thrust=drag")
    return (f"  {label:34s}{p['V']:6.2f}{p['rho']:7.3f}{p['rpm']:7.0f}{p['J']:6.2f}{p['T']:7.1f}"
            f"{p['eta_prop']:7.3f}{p['P_shaft']:7.0f}{p['I_q']:6.1f}{p['V_pack']:6.1f}{p['eta_m']:7.3f}"
            f"{p['eta_esc']:6.3f}{p['P_el_total']:7.0f}{p['T_wind']:6.0f}  {lim}")


def _pt_header():
    return (f"  {'point':34s}{'V m/s':>6s}{'rho':>7s}{'rpm':>7s}{'J':>6s}{'T N':>7s}{'eta_p':>7s}"
            f"{'P_sh W':>7s}{'I_q A':>6s}{'V_pk':>6s}{'eta_m':>7s}{'e_esc':>6s}{'P_el W':>7s}{'T_w C':>6s}  limiter")


def selection_report():
    print()
    print("=" * 84)
    print("5. THE FAMILY AT THE SELECTION POINTS, ON THE R-PD-MOTOR MOTOR, AND THE CHOICE")
    print("=" * 84)
    print(f"  cruise: thrust = drag at {V_CRUISE_TAS:.2f} m/s TAS, {pd.CRUISE_ALT:,.0f} m (drag {CRUISE['D']:.2f} N, layer 1 polar, "
          f"{MTOW:.2f} kg)")
    print(f"  launch: WOT at {V_EXIT:.2f} m/s (1.2 Vs, pd.launch_case), sea level;  static: WOT at J = 0, sea level")
    print(f"  corner: WOT at 1.3 Vs = {CORNER_HOT['V']:.2f} m/s at {pd.CRUISE_ALT_MAX:,.0f} m, ISA{pd.DT_HOT:+.0f} K (T_amb {CORNER_HOT['T_amb']:+.1f} C)")
    print(f"  table: the pair's WOT shaft power at {H_SIZE_DENSE:,.0f} and {H_SIZE_THIN:,.0f} m against layer 1's R-PD-MOTOR table")
    print(f"  tip M: the highest helical tip Mach at launch, static, the hot corner and the ISA climb at {pd.CRUISE_ALT_MAX:,.0f} m")
    print(f"  rule: lowest cruise electrical power among the props that hold cruise below the modulation ceiling,")
    print(f"  meet layer 1's table to within {WOT_TABLE_TOL:.0%}, make the launch gate (gradient >= {pd.CAT_CLIMB_GATE:.2f}), keep the")
    print(f"  tip inside the section model (M <= {M_MODEL_MAX:.1f}) and hold the corner gate (RoC >= {ROC_CORNER_GATE:.1f} m/s, ASSUMED).")
    print(f"  {len(DIAMETERS_IN)} diameters x {len(PITCH_RATIOS)} pitch ratios x {len(BLADE_COUNTS)} blade counts; each prop flies on its OWN")
    print(f"  R-PD-MOTOR motor (kq, kkv below)")
    print()
    print(f"  {'prop':16s}{'P/D':>5s}{'kq':>6s}{'kkv':>6s}{'cr rpm':>7s}{'eta_cr':>7s}{'P_el W':>7s}{'short':>7s}{'grad':>7s}"
          f"{'st T N':>7s}{'st T_w':>7s}{'tip M':>7s}{'corner':>8s}  verdict")
    for r in SCREEN:
        c, la, st, k = r["cruise"], r["launch"], r["static"], r["corner"]
        why = SCREEN_REASONS[r["prop"]]
        verdict = "CHOSEN" if r is CHOSEN_ROW else ("ok" if not why else "; ".join(why))
        if c is None:
            cs = f"{'--':>7s}{'--':>7s}{'--':>7s}"
        else:
            cs = f"{c['rpm']:7.0f}{c['eta_prop']:7.3f}{c['P_el_total']:7.0f}"
        print(f"  {r['prop'].name:16s}{r['prop'].PD:5.2f}{r['motor'].kq:6.3f}{r['motor'].kkv:6.3f}{cs}"
              f"{max(r['table_short'], 0.0):7.1%}{la['grad']:7.3f}"
              f"{st['T']:7.1f}{st['T_wind']:7.0f}{r['M_tip']:7.3f}{k['roc']:8.2f}  {verdict}")
    print(f"  ('short': the pair's worst shortfall against layer 1's table at the two ends; corner: RoC m/s)")
    print()
    print(f"  CHOSEN: {PROP.name} (P/D {PROP_PD:.2f}, pitch {PROP_PITCH_IN:.1f} in), folding {BLADE_WORD[PROP.B]}-blade, "
          f"solidity {PROP_SOLIDITY:.4f}; highest tip Mach at any WOT point {TIP_MACH_MAX:.3f} "
          f"({'inside' if TIP_MACH_MAX <= M_MODEL_MAX else 'OUTSIDE'} the section model's M {M_MODEL_MAX:.1f})")
    print(f"  at layer 1's {pd.PROP_D_IN:.0f} in snapshot diameter the best pair is {BEST_28['prop'].name} at "
          f"{BEST_28['cruise']['P_el_total']:.0f} W ({'; '.join(SCREEN_REASONS[BEST_28['prop']]) or 'every gate met'}); "
          f"the chosen pair saves {BEST_28['cruise']['P_el_total'] - P_EL_CRUISE_W:.0f} W at cruise")
    print(f"  best three-blade pair {BEST_3BL['prop'].name}: {BEST_3BL['cruise']['P_el_total']:.0f} W "
          f"({'; '.join(SCREEN_REASONS[BEST_3BL['prop']]) or 'every gate met'}) — "
          + ("it is the choice" if PROP.B == 3 else
             f"{BEST_3BL['cruise']['P_el_total'] - P_EL_CRUISE_W:+.0f} W against the chosen two-blade, which the rule keeps"))
    if PROP_D_IN == max(DIAMETERS_IN):
        tm = TIP_MACH_TREND
        print(f"  the choice sits on the family's largest diameter. At its P/D each 2 in step (on its own, re-wound motor) moves")
        print(f"  the tip Mach {tm[0][1]:.3f} ({tm[0][0]:.0f} in) -> {tm[1][1]:.3f} ({tm[1][0]:.0f} in): "
              + ("the tip Mach FALLS with diameter here, so it does not bound the family from above — a larger disc is NOT"
                 if tm[1][1] < tm[0][1] else
                 "the tip Mach RISES with diameter, so gate (e) bounds the family — a larger disc is not"))
        print(f"  screened and the cruise optimum may lie beyond it, against a prop mass growing "
              f"{(prop_mass(PROP)[0] - prop_mass(Prop(PROP_D_IN - 2.0, PROP_PD, B=PROP.B))[0]) * 1000:.0f} g per 2 in and a "
              f"motor at kq {MOTOR_KQ:.2f} (the pair search stops at kq {PAIR_SCALE_BOUNDS[1]:.1f})")
    if PROP_GATES_MET:
        passing = sorted((r["cruise"]["P_el_total"], r["prop"].name) for r in SCREEN if not SCREEN_REASONS[r["prop"]])
        if len(passing) > 1:
            print(f"  the optimum is flat: {passing[1][1]} is within {passing[1][0] - passing[0][0]:.1f} W of {passing[0][1]} at cruise")
        print(f"  every gate MET: launch gradient {GRAD_LAUNCH:.3f} ({GRAD_LAUNCH/pd.CAT_CLIMB_GATE:.2f}x the gate), corner "
              f"{CORNER_HOT['roc']:.2f} m/s, tip M {CHOSEN_ROW['M_tip']:.3f}")
    else:
        why = SCREEN_REASONS[PROP]
        print(f"  FAILED: no prop in the family, each on its own R-PD-MOTOR motor, meets every gate. The chosen pair is")
        print(f"  the lowest-cruise-power one that meets layer 1's gates; it fails: {'; '.join(why)}.")
        b = CORNER_BEST_ROW
        print(f"  the best corner in the family is {b['prop'].name} at {b['corner']['roc']:.2f} m/s "
              f"({'; '.join(SCREEN_REASONS[b['prop']]) or 'no other gate failed'})")
        if F_CORNER_GATE is None:
            pass
        elif math.isinf(F_CORNER_GATE):
            print(f"  no motor grown along the similarity laws up to {CORNER_FACTOR_MAX:.0f}x layer 1's factor holds the corner on "
                  f"{PROP.name}: the corner gate needs a different prop family, or it is an ops limit (R-PROP-7)")
        else:
            print(f"  on {PROP.name} the corner gate needs the motor grown to {F_CORNER_GATE:.3f} x the U11's power "
                  f"(layer 1 carries {F_MOTOR:.2f}): R-PROP-9 states it; until then it is an ops limit (R-PROP-7)")
    print(f"  on the U11 itself this aircraft would release at gradient {LAUNCH_U11['grad']:.3f} "
          f"({'MET' if LAUNCH_U11['grad'] >= pd.CAT_CLIMB_GATE else 'FAILED'} against {pd.CAT_CLIMB_GATE:.2f}) and climb "
          f"{CORNER_HOT_U11['roc']:.2f} m/s at the hot corner on {PROP.name}")
    print(f"  mass {PROP_MASS_BUILT*1000:.1f} g (blades {PROP_BLADE_MASS*1000:.1f} + hub {HUB_MASS*1000:.0f}) against layer 1's "
          f"{pd.PROP_MASS*1000:.1f} g snapshot: {PROP_MASS_DELTA*1000:+.1f} g")
    ok22 = T_STATIC_22_BEST >= T_STATIC_BUILD_PAGE
    print(f"  the 22 in family: best static thrust on any 22 in pitch {T_STATIC_22_BEST:.1f} N against the build page's "
          f"{T_STATIC_BUILD_PAGE:.0f} N (T/W {T_STATIC_22_BEST/(MTOW*G0):.3f}): "
          + ("MET on this motor" if ok22 else
             f"FAILED at this motor and mass (limited by: {max(BUILD_22, key=lambda r: r['static']['T'])['static']['limiter']})"))


def equilibria_report():
    print()
    print("=" * 84)
    print(f"6. POWERTRAIN EQUILIBRIA ON THE CHOSEN {PROP.name} — nominal pack unless stated")
    print("=" * 84)
    print(_pt_header())
    print(_pt_line(f"cruise {pd.CRUISE_ALT:,.0f} m ISA", CRUISE))
    print(_pt_line(f"cruise, end-of-mission pack", CRUISE_END_OF_MISSION))
    print(_pt_line(f"cruise ISA{pd.DT_COLD:+.0f} (cold)", CRUISE_COLD))
    print(_pt_line(f"cruise ISA{pd.DT_HOT:+.0f} (hot)", CRUISE_HOT))
    print(_pt_line(f"cruise corner {pd.CRUISE_ALT_MAX:,.0f} m ISA", CRUISE_CORNER))
    print(_pt_line("launch WOT, SL, 1.2 Vs", LAUNCH_PT))
    print(_pt_line("static WOT, SL ISA", STATIC_SL))
    print(_pt_line(f"static WOT, SL ISA{pd.DT_HOT:+.0f}", STATIC_SL_HOT))
    for h in CLIMB_ALTS:
        print(_pt_line(f"climb WOT 1.3 Vs {h:,.0f} m ISA", CLIMB_PTS[h]))
    print(_pt_line(f"corner WOT {pd.CRUISE_ALT_MAX:,.0f} m ISA", CORNER_ISA))
    print(_pt_line(f"corner WOT ISA{pd.DT_HOT:+.0f}", CORNER_HOT))
    print(_pt_line(f"corner WOT, {pd.T_AMB_MAX:+.0f} C ambient", BRIEF_HOT))
    print(f"  (I_q is the torque current; V_pk the sagged pack voltage; P_el includes the {HOTEL_W:.0f} W hotel; T_w the copper")
    print(f"   temperature the losses are evaluated at — the winding verdict is install's)")
    print()
    print("  RATE OF CLIMB AT WOT, 1.3 Vs — against layer 1's power-available construction")
    print(f"  {'altitude / day':30s}{'V':>6s}{'T N':>7s}{'D N':>7s}{'RoC m/s':>9s}{'eta_p':>7s}{'P_sh W':>8s}"
          f"{'L1 P_sh W':>10s}{'L1 RoC':>8s}  governs")
    for lbl, p in ([(f"{h:,.0f} m ISA", CLIMB_PTS[h]) for h in CLIMB_ALTS]
                   + [(f"{pd.CRUISE_ALT_MAX:,.0f} m ISA", CORNER_ISA),
                      (f"{pd.CRUISE_ALT_MAX:,.0f} m ISA{pd.DT_HOT:+.0f}", CORNER_HOT),
                      (f"{pd.CRUISE_ALT_MAX:,.0f} m, {pd.T_AMB_MAX:+.0f} C", BRIEF_HOT)]):
        P_l1 = pd.shaft_power_available(p["V"], p["rho"])
        roc_l1 = (P_l1 * pd.ETA_PROP_CLIMB - p["D"] * p["V"]) / (MTOW * G0)
        gov = p["limiter"]
        print(f"  {lbl:30s}{p['V']:6.2f}{p['T']:7.1f}{p['D']:7.1f}{p['roc']:9.2f}{p['eta_prop']:7.3f}{p['P_shaft']:8.0f}"
              f"{P_l1:10.0f}{roc_l1:8.2f}  {gov}")
    print(f"  a {I_MAX:.1f} A rating is a TORQUE limit ({Q_MAX:.2f} Nm); the shaft power at the rpm this prop turns is what")
    print(f"  the table shows, and layer 1's column is its R-PD-MOTOR table ({F_MOTOR:.2f} x the U11's).")
    r_lo, r_hi = CLIMB_PTS[pd.FIELD_ELEV_DESIGN], CLIMB_PTS[pd.CRUISE_ALT]
    if r_hi["roc"] > r_lo["roc"]:
        print(f"  the rate of climb RISES with altitude ({r_lo['roc']:.2f} m/s at {pd.FIELD_ELEV_DESIGN:,.0f} m, {r_hi['roc']:.2f} at "
              f"{pd.CRUISE_ALT:,.0f} m): thinner air lets the prop turn faster at the torque limit, so the slowest")
        print(f"  part of the climb is the first thousand metres, right after release.")
    else:
        print(f"  the rate of climb FALLS with altitude ({r_lo['roc']:.2f} m/s at {pd.FIELD_ELEV_DESIGN:,.0f} m, {r_hi['roc']:.2f} at "
              f"{pd.CRUISE_ALT:,.0f} m): the back-EMF ceiling, not the torque rating, governs the upper climb.")
    print()
    print(f"  THERMAL (rev 3, A-46): not decided here. The copper at static WOT is evaluated at {STATIC_SL['T_wind']:.0f} C (ISA) /"
          f" {STATIC_SL_HOT['T_wind']:.0f} C (ISA{pd.DT_HOT:+.0f});")
    print(f"  the winding verdict, the hot-climb current limit and the rail dwell are fischer26e_install.py's (its network on these")
    print(f"  losses, R-INSTALL-5/-6). Rev 2's thermal current limit, winding-limited points and dwell are withdrawn from this file.")
    print(f"  copper at {pd.T_AMB_MIN:.0f} C: Rm x{RM_COLD_RATIO:.3f} — more torque per volt, and an ESC current loop tuned warm; "
          f"R-PROP-4 is the cold-chamber run")
    print()
    print(f"  BACK-EMF CEILING at the cruise current: {CRUISE['rpm_cap']:,.0f} rpm on the nominal pack, "
          f"{CRUISE_END_OF_MISSION['rpm_cap']:,.0f} at end of mission; cruise turns {RPM_CRUISE:,.0f}")
    print(f"  (layer 1's flat RPM_CAP {pd.RPM_CAP:,.0f}). Cruise holds to the end of the pack: "
          f"{'MET' if CRUISE_END_OF_MISSION['feasible'] else 'FAILED'}")


def static_launch_report():
    print()
    print("=" * 84)
    print("7. STATIC THRUST, LAUNCH, CEILING — against layer 1's placeholders")
    print("=" * 84)
    lc = LAUNCH
    T_mom = momentum_static_thrust(STATIC_SL["P_shaft"], RHO_SL, PROP_D)
    print(f"  {'':40s}{'this module':>14s}{'layer 1':>14s}{'delta':>10s}")
    rows = [
        ("static thrust, SL, N", T_STATIC_SL_N, lc["T_static"]),
        ("  T/W at MTOW", TW_STATIC, lc["T_static"] / (MTOW * G0)),
        ("  shaft power at static, W", STATIC_SL["P_shaft"], pd.shaft_power_available(0.0, RHO_SL)),
        ("  FoM, thrust ratio (layer 1's definition)", FOM_STATIC_BEMT, pd.PROP_FOM_STATIC),
        ("  FoM as a power ratio (FoM_T^1.5)", FOM_STATIC_BEMT ** 1.5, pd.PROP_FOM_STATIC ** 1.5),
        ("thrust at catapult exit, N", T_LAUNCH_N, lc["T"]),
        ("  T/W at exit", LAUNCH_PT["TW"], lc["TW"]),
        ("  climb gradient at release", GRAD_LAUNCH, lc["grad"]),
        ("cruise eta_prop", ETA_PROP_CRUISE_BEMT, pd.ETA_PROP_CRUISE),
        ("climb eta_prop (mean of 3 altitudes)", ETA_PROP_CLIMB_BEMT, pd.ETA_PROP_CLIMB),
        ("cruise motor eta", ETA_MOTOR_CRUISE, pd.motor_efficiency(P_SHAFT_CRUISE_W, pd.prop_rpm_at(V_CRUISE_TAS, P_SHAFT_CRUISE_W))[0]),
        ("cruise ESC eta", ETA_ESC_CRUISE, pd.ETA_ESC),
        ("cruise electrical, W incl. hotel", P_EL_CRUISE_W, pd.P_CRUISE_W),
        ("service ceiling ISA, m", SERVICE_CEILING_ISA, pd.service_ceiling()),
        (f"service ceiling ISA{pd.DT_HOT:+.0f}, m", SERVICE_CEILING_HOT, pd.service_ceiling(dT=pd.DT_HOT)),
        ("service ceiling, end-of-mission pack, m", SERVICE_CEILING_END, pd.service_ceiling()),
        ("propeller diameter, in", PROP_D_IN, pd.PROP_D_IN),
    ]
    for lbl, a, b in rows:
        fmt = "14.3f" if abs(a) < 20 else "14.0f"
        print(f"  {lbl:40s}{a:{fmt}}{b:{fmt}}{a - b:10.3f}" if abs(a) < 20 else
              f"  {lbl:40s}{a:{fmt}}{b:{fmt}}{a - b:10.0f}")
    print(f"  launch gate {pd.CAT_CLIMB_GATE:.2f}: gradient {GRAD_LAUNCH:.3f} nominal / {GRAD_LAUNCH_LO:.3f} at the LOW band -> "
          f"{'MET' if GRAD_LAUNCH_LO >= pd.CAT_CLIMB_GATE else 'FAILED at the low band'}")
    print(f"  static thrust caveat: BEMT at J = 0 is momentum theory on a stalled inboard blade "
          f"({STATIC_SL['n_stall']} of {STATIC_SL.get('n_annuli', N_ANNULI)} annuli stalled);")
    print(f"  against a thrust stand it reads high by up to {BEMT_STATIC_OPTIMISM:.0%} (ASSUMED band) -> "
          f"{T_STATIC_SL_N*(1-BEMT_STATIC_OPTIMISM):.0f}-{T_STATIC_SL_N:.0f} N, LOW-band section model {T_STATIC_SL_LO:.0f} N. "
          f"R-PROP-1 measures it.")
    print(f"  the momentum ideal at the same shaft power is {T_mom:.1f} N; layer 1's FoM {pd.PROP_FOM_STATIC:.2f} on its own "
          f"{pd.shaft_power_available(0.0, RHO_SL):.0f} W gave {lc['T_static']:.1f} N")
    print(f"  layer 1's service ceiling with the BEMT power-available and a constant eta_climb: {SC_PD_WITH_BEMT:,.0f} m "
          f"(its own construction, its own loop); the direct bisection here {SERVICE_CEILING_ISA:,.0f} m")
    sc_min = min(SERVICE_CEILING_ISA, SERVICE_CEILING_HOT, SERVICE_CEILING_END)
    print(f"  the lowest ceiling {'clears' if sc_min > pd.CRUISE_ALT_MAX else 'does NOT clear'} the {pd.CRUISE_ALT_MAX:,.0f} m corner: "
          f"{sc_min - pd.CRUISE_ALT_MAX:+,.0f} m")


def band_report():
    print()
    print("=" * 84)
    print("8. THE BAND — cruise and climb eta under the named model choices")
    print("=" * 84)
    print(f"  {'model choice':62s}{'eta_cr':>7s}{'rpm':>6s}{'P_el W':>7s}{'eta_cl':>7s}{'RoC':>6s}{'la grad':>8s}{'st T N':>7s}")
    for name, var, cr, cl, la, st in BAND:
        extra = (f"{la['grad']:8.3f}{st['T']:7.1f}" if la is not None else f"{'':8s}{'':7s}")
        print(f"  {name:62s}{cr['eta_prop']:7.3f}{cr['rpm']:6.0f}{cr['P_el_total']:7.0f}{cl['eta_prop']:7.3f}{cl['roc']:6.2f}{extra}")
    print(f"  PUBLISHED: eta_prop cruise {ETA_PROP_CRUISE_BEMT:.3f} [{ETA_PROP_CRUISE_LO:.3f} .. {ETA_PROP_CRUISE_HI:.3f}];  "
          f"climb {ETA_PROP_CLIMB_BEMT:.3f} [{ETA_PROP_CLIMB_LO:.3f} .. {ETA_PROP_CLIMB_HI:.3f}]")
    print(f"  layer 1 carries {pd.ETA_PROP_CRUISE:.3f} and {pd.ETA_PROP_CLIMB:.3f} (v1 snapshots): the cruise figure "
          f"{'holds' if ETA_PROP_CRUISE_LO <= pd.ETA_PROP_CRUISE <= ETA_PROP_CRUISE_HI else 'does NOT hold'} inside this band, "
          f"{ETA_PROP_CRUISE_BEMT - pd.ETA_PROP_CRUISE:+.3f} at nominal")
    below = sum(1 for x, _ in blade_stations(PROP)
                if pd.RHO_CR * math.hypot(V_CRUISE_TAS, RPM_CRUISE * RPM_RAD * x * PROP.R) * PROP.chord(x) / pd.MU_CR
                < RE_MODEL_MIN)
    print(f"  blade Re at cruise {CRUISE['Re_lo']:.1e} (hub) to {CRUISE['Re_hi']:.1e} (tip): {below} of {N_ANNULI} annuli are "
          f"below the section model's {RE_MODEL_MIN:.0e} floor and extrapolate")


def mission_report():
    print()
    print("=" * 84)
    print("9. WHAT IT DOES TO THE AIRCRAFT — layer 1's mission re-run with these efficiencies")
    print("=" * 84)
    print(f"  {'construction':82s}{'h on station':>13s}{'delta':>8s}")
    rows = [
        (f"layer 1 as published (eta {pd.ETA_PROP_CRUISE:.3f} / {pd.ETA_PROP_CLIMB:.3f}, its R-PD-MOTOR table, its motor model)",
         T_ONSTATION_L1),
        (f"pd.endurance_at with eta {ETA_PROP_CRUISE_BEMT:.3f} / {ETA_PROP_CLIMB_BEMT:.3f} swapped in (the brief's letter)", T_ONSTATION_ETA_SWAP),
        ("  + the BEMT WOT shaft power in place of pd.shaft_power_available (climb)", T_ONSTATION_ETA_SWAP_BEMT),
        ("FULL CHAIN: that climb + this module's cruise P_el (BEMT prop, motor, ESC, sag)", T_ONSTATION_FULL),
        ("  full chain, LOW band (section pessimistic, losses +10%)", T_ONSTATION_FULL_LO),
        ("  full chain, HIGH band (section optimistic, losses -10%)", T_ONSTATION_FULL_HI),
    ]
    for lbl, t in rows:
        print(f"  {lbl:82s}{t:13.2f}{t - T_ONSTATION_L1:+8.2f}")
    ok = T_ONSTATION_FULL >= pd.T_ONSTATION_REQ
    print(f"  requirement {pd.T_ONSTATION_REQ:.1f} h: nominal {'MET' if ok else 'FAILED'} by {T_ONSTATION_FULL - pd.T_ONSTATION_REQ:+.2f} h; "
          f"LOW band {'MET' if T_ONSTATION_FULL_LO >= pd.T_ONSTATION_REQ else 'FAILED'} by {T_ONSTATION_FULL_LO - pd.T_ONSTATION_REQ:+.2f} h")
    print(f"  climb energy {E_CLIMB_BEMT_WH:.0f} Wh on the BEMT power-available against layer 1's {pd.MISSION['E_climb']:.0f} Wh "
          f"({E_CLIMB_BEMT_WH/pd.MISSION['E_climb']-1:+.0%}); RoC at the top of the climb {T_CLIMB_ROC_TOP:.2f} m/s")
    print(f"  cruise P_el: this module {P_EL_CRUISE_W:.0f} W = {P_SHAFT_CRUISE_W:.0f} shaft / ({ETA_MOTOR_CRUISE:.3f} x {ETA_ESC_CRUISE:.3f}) + {HOTEL_W:.0f} hotel;")
    print(f"  layer 1's chain with this eta_prop {P_EL_CRUISE_PD_CHAIN_W:.0f} W; layer 1 as published {pd.P_CRUISE_W:.0f} W — the prop takes "
          f"{(P_EL_CRUISE_PD_CHAIN_W - pd.P_CRUISE_W):+.0f} W and the motor/ESC model gives {(P_EL_CRUISE_W - P_EL_CRUISE_PD_CHAIN_W):+.0f} W back")
    print()
    print(f"  SENSITIVITY — on-station hours, full chain, cruise-eta band x +/-{LOSS_BAND:.0%} on every motor and ESC loss")
    print(f"  {'':16s}" + "".join(f"{'losses x' + format(ls, '.1f'):>22s}" for ls in (1 - LOSS_BAND, 1.0, 1 + LOSS_BAND)))
    for lbl, cells in SENSITIVITY:
        print(f"  {lbl:16s}" + "".join(f"{t:8.2f} h ({P:5.0f} W)  " for ls, eta, P, t in cells)
              + f"   eta_prop {cells[0][1]:.3f}")
    print(f"  every cell uses the nominal BEMT climb ({E_CLIMB_BEMT_WH:.0f} Wh); the cruise-eta band alone is worth "
          f"{SENSITIVITY[2][1][1][3] - SENSITIVITY[0][1][1][3]:.2f} h, the loss band {SENSITIVITY[1][1][0][3] - SENSITIVITY[1][1][2][3]:.2f} h")


def signature_report():
    print()
    print("=" * 84)
    print("10. TIP SPEED, BLADE-PASSING FREQUENCY, AND THE UNFOLDED PROP — for `sig`, `rec`, `ops`")
    print("=" * 84)
    print(f"  cruise: {RPM_CRUISE:,.0f} rpm, tip {TIP_SPEED_CRUISE:.1f} m/s (M {TIP_MACH_CRUISE:.3f}), "
          f"BPF {BPF_CRUISE_HZ:.1f} Hz, shaft {P_SHAFT_CRUISE_W:.0f} W, disc loading {CRUISE['T']/(math.pi*PROP.R**2):.1f} N/m^2")
    print(f"  climb {pd.CRUISE_ALT:,.0f} m WOT: {CLIMB_PTS[pd.CRUISE_ALT]['rpm']:,.0f} rpm, tip {CLIMB_PTS[pd.CRUISE_ALT]['V_tip']:.1f} m/s "
          f"(M {CLIMB_PTS[pd.CRUISE_ALT]['M_tip']:.3f}), BPF {BPF_CLIMB_HZ:.1f} Hz")
    print(f"  static WOT SL: {STATIC_SL['rpm']:,.0f} rpm, tip {TIP_SPEED_WOT_SL:.1f} m/s (M {TIP_MACH_WOT_SL:.3f}) — the loudest state, on the rail")
    print(f"  a {BLADE_WORD[PROP.B]}-blade at {TIP_MACH_CRUISE:.2f} tip Mach is in the regime where loading noise, not thickness noise, dominates")
    print(f"  (Gutin/Deming; tip M < 0.5 keeps the compressibility terms out of the section model too)")
    wm = WINDMILL_VD
    print(f"  UNFOLDED prop at V_D {V_D:.2f} m/s EAS, sea level:")
    print(f"    freewheeling (Q = 0): {wm['rpm']:,.0f} rpm, J {wm['J']:.2f}, thrust {wm['T']:+.1f} N "
          f"({-wm['T']/wm['D_ac']:.1%} of the aircraft's {wm['D_ac']:.1f} N)")
    print(f"    LOCKED (motor braked, blades out): thrust {LOCKED_VD['T']:+.1f} N = {-LOCKED_VD['T']/LOCKED_VD['D_ac']:.0%} of aircraft drag; "
          f"a_w max {LOCKED_VD['a_w_max']:.3f} (Buhl threshold {A_W_BUHL:.1f})")
    print(f"    LOCKED at best glide {pd.glide()[2]:.2f} m/s, {pd.CRUISE_ALT:,.0f} m: {LOCKED_GLIDE['T']:+.1f} N vs {LOCKED_GLIDE['D_ac']:.1f} N airframe "
          f"-> L/D {pd.glide()[0]:.1f} becomes {pd.glide()[0] * LOCKED_GLIDE['D_ac'] / (LOCKED_GLIDE['D_ac'] - LOCKED_GLIDE['T']):.1f}")
    aw = max(LOCKED_VD['a_w_max'], LOCKED_GLIDE['a_w_max'], WINDMILL_VD['a_w_max'])
    print(f"  the Buhl branch {'never fires' if aw < A_W_BUHL else 'FIRES'} on this prop: a {PROP_SOLIDITY:.1%}-solidity {BLADE_WORD[PROP.B]}-blade "
          f"in the brake state stops at most")
    print(f"  {aw:.1%} of the flow through the disc, against the {A_W_BUHL:.0%} the turbulent-wake state needs. The branch is in the")
    print(f"  code, is continuous with momentum theory at the threshold, and is exercised in selfcheck() on a synthetic")
    print(f"  turbine-pitched blade. A failed fold is a glide-range item for `rec`/`ops` (R-PROP-6).")


def requirements_report():
    print()
    print("=" * 84)
    print("11. REQUIREMENTS THIS MODULE ISSUES — where a test is the only honest answer")
    print("=" * 84)
    reqs = [
        f"R-PROP-1  Thrust-stand / whirl-rig map of the {PROP.name} on the R-PD-MOTOR motor at 12S: static thrust within "
        f"{BEMT_STATIC_OPTIMISM:.0%} of the BEMT {T_STATIC_SL_N:.0f} N (accept >= {T_STATIC_SL_N*(1-BEMT_STATIC_OPTIMISM):.0f} N at "
        f"{STATIC_SL['I_q']:.0f} A); C_T and C_P at J {J_CRUISE:.2f} within 8% of the map (C_T {CRUISE['CT']:.4f}, C_P {CRUISE['CP']:.4f}).",
        f"R-PROP-2  Motor dyno: efficiency at the cruise torque {CRUISE['Q']:.2f} Nm and {RPM_CRUISE:,.0f} rpm within 2 points of "
        f"{ETA_MOTOR_CRUISE:.3f}; Rm(T) and I0 measured (the {RM*1000:.1f} mOhm / {I0:.2f} A are the U11 class figures scaled; "
        f"the winding's thermal resistance is install's R-INSTALL-6).",
        f"R-PROP-3  Wind-tunnel or flight-test cruise: measured shaft power at {V_CRUISE_TAS:.1f} m/s TAS, {pd.CRUISE_ALT:,.0f} m "
        f"density within the band {P_SHAFT_CRUISE_W*ETA_PROP_CRUISE_BEMT/ETA_PROP_CRUISE_HI:.0f}-{P_SHAFT_CRUISE_W*ETA_PROP_CRUISE_BEMT/ETA_PROP_CRUISE_LO:.0f} W "
        f"(eta {ETA_PROP_CRUISE_LO:.3f}-{ETA_PROP_CRUISE_HI:.3f}); outside it the on-station time is re-published.",
        f"R-PROP-4  Cold chamber at {pd.T_AMB_MIN:.0f} C: ESC and motor started and run to {I_MAX:.0f} A for 10 min after a 4 h soak; "
        f"FOC current loop stable with copper at x{RM_COLD_RATIO:.2f} Rm; no ESC capacitor derating below {V_BUS_MAX:.0f} V.",
        f"R-PROP-5  ESC loss map on the bench (the package's ESC loss model, A-46): loss at {I_MAX:.0f} A and {V_BUS_NOM:.1f} V within "
        f"10% of {esc_loss(I_MAX, V_BUS_NOM):.0f} W, at the cruise current within 10% of {esc_loss(CRUISE['I_bus'], V_BUS_NOM):.1f} W, "
        f"quiescent within 2 W of {ESC_P_QUIESCENT:.0f} W; the rail dwell and the thermal limits are install's (R-INSTALL-5/-6).",
        f"R-PROP-6  Fold confirmation: a locked unfolded prop costs {-LOCKED_GLIDE['T']:.1f} N at best glide; `rec`/`ops` carry the "
        f"reduced L/D {pd.glide()[0] * LOCKED_GLIDE['D_ac'] / (LOCKED_GLIDE['D_ac'] - LOCKED_GLIDE['T']):.1f} as the failed-fold glide case.",
        f"R-PROP-7  Hot-and-high climb: the {pd.T_AMB_MAX:+.0f} C corner gives {BRIEF_HOT['roc']:.2f} m/s WOT; `ops` writes the "
        f"field-elevation / temperature launch limit on RoC >= {ROC_CORNER_GATE:.1f} m/s (ASSUMED floor) — "
        f"{'MET' if BRIEF_HOT['roc'] >= ROC_CORNER_GATE else 'FAILED at that corner: the limit is real'}.",
        f"R-PROP-8  Section data: the inboard blade runs at Re {CRUISE['Re_lo']:.0e}-{RE_MODEL_MIN:.0e}, below the model; a "
        f"Clark-Y polar at Re 3e4-1e5 (UIUC-style) or a measured blade map closes it.",
        f"R-PROP-9  R-PD-MOTOR, stated as a part: a 12S outrunner of KV {KV:.1f} rpm/V (+/-2%), continuous torque >= {Q_MAX:.2f} Nm "
        f"({I_MAX:.1f} A at KT {KT:.4f} Nm/A) with the winding <= {T_WIND_RATED:.0f} C at {T_AMB_RATED:.0f} C ambient, phase "
        f"resistance <= {RM*1000:.1f} mOhm, mass <= {MOTOR_MASS:.3f} kg; accepted when its WOT table on the {PROP.name} "
        f"meets layer 1's within {WOT_TABLE_TOL:.0%} at every density (this model: {WOT_TABLE_WORST:.1%} worst)"
        + ("." if F_CORNER_GATE is None else
           f"; the {ROC_CORNER_GATE:.1f} m/s hot-corner floor needs " + ("a different prop family." if math.isinf(F_CORNER_GATE)
           else f"the motor grown to {F_CORNER_GATE:.3f} x the U11 (kq {MOTOR_KQ*(F_CORNER_GATE/F_MOTOR)**(2/3):.3f}, "
                f"KV {KV*(F_CORNER_GATE/F_MOTOR)**(1/3):.1f}).")),
    ]
    for r in reqs:
        print(f"  {r}")


# ─────────────────────── RE-BASELINE 2 convergence: this module vs pd's snapshot
# Layer 1 now carries prop's v1 outputs as CITED snapshots. Each is re-derived
# here on THIS aircraft; a difference outside the stated tolerance is a
# finding, not an error. Tolerances are a stated policy (ASSUMED): 0.010 on an
# efficiency (a third of the named-model band's half-width), WOT_TABLE_TOL on
# the power table, 5% on a mass or a force, 2.5% on an endurance.
CONV_TOL_ETA = 0.010
CONV_TOL_FRAC = 0.05
CONV_TOL_T_FRAC = 0.025
ROC_TOP_PD = pd.climb_energy(MTOW, pd.FIELD_ELEV_DESIGN, pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN)[2]
ROC_TOP_BEMT = CLIMB_PTS[pd.CRUISE_ALT]["roc"]
CONVERGENCE = [
    # (figure, this module, pd snapshot, tolerance, 'abs' | 'frac', pd symbol)
    ("cruise eta_prop", ETA_PROP_CRUISE_BEMT, pd.ETA_PROP_CRUISE, CONV_TOL_ETA, "abs", "ETA_PROP_CRUISE"),
    ("climb eta_prop (mean of 3 altitudes)", ETA_PROP_CLIMB_BEMT, pd.ETA_PROP_CLIMB, CONV_TOL_ETA, "abs", "ETA_PROP_CLIMB"),
    ("propeller diameter, in", PROP_D_IN, pd.PROP_D_IN, 0.0, "abs", "PROP_D_IN"),
    ("propeller mass, kg", PROP_MASS_BUILT, pd.PROP_MASS, CONV_TOL_FRAC, "frac", "PROP_MASS"),
    (f"U11 on v1's {PROP_V1.name}, worst node", 1 + WOT_TABLE_U11_WORST, 1.0, WOT_TABLE_TOL, "frac", "SHAFT_WOT_TABLE"),
    ("R-PD-MOTOR WOT table, worst node", 1 + WOT_TABLE_WORST, 1.0, WOT_TABLE_TOL, "frac", "shaft_power_available"),
    ("motor mass, kg (torque-scaled)", MOTOR_MASS, pd.MOTOR_MASS, CONV_TOL_FRAC, "frac", "MOTOR_MASS"),
    ("launch gradient at release", GRAD_LAUNCH, pd.launch_case()["grad"], CONV_TOL_FRAC, "frac", "launch_case()"),
    ("static thrust SL, N", T_STATIC_SL_N, pd.launch_case()["T_static"], CONV_TOL_FRAC, "frac", "launch_case()"),
    ("top-of-climb RoC, m/s (A-19)", ROC_TOP_BEMT, ROC_TOP_PD, CONV_TOL_FRAC, "frac", "climb_energy()"),
    ("climb energy, Wh", E_CLIMB_BEMT_WH, pd.MISSION["E_climb"], CONV_TOL_FRAC, "frac", "MISSION"),
    ("on-station, h (full chain)", T_ONSTATION_FULL, pd.T_ONSTATION_AVAIL, CONV_TOL_T_FRAC, "frac", "T_ONSTATION_AVAIL"),
]


def _conv_delta(mine, ref, kind):
    return mine - ref if kind == "abs" else mine / ref - 1


CONVERGENCE_OUTSIDE = [c[0] for c in CONVERGENCE if abs(_conv_delta(c[1], c[2], c[4])) > c[3] + 1e-12]


def convergence_report():
    print()
    print("=" * 84)
    print("RE-BASELINE 2 CONVERGENCE — this module on the new aircraft vs the snapshot layer 1 carries")
    print("=" * 84)
    print(f"  aircraft: {MTOW:.2f} kg, S {pd.S_REF:.2f} m^2, {pd.PACK['S']}S{pd.PACK['P']}P, requirement {pd.T_ONSTATION_REQ:.1f} h "
          f"on station; motor: R-PD-MOTOR as solved in section 4")
    print(f"  {'figure':42s}{'this module':>12s}{'pd snapshot':>12s}{'delta':>9s}{'tol':>7s}  verdict  (pd symbol)")
    for name, mine, ref, tol, kind, sym in CONVERGENCE:
        d = _conv_delta(mine, ref, kind)
        ds = f"{d:+9.3f}" if kind == "abs" else f"{d:+9.1%}"
        ts = f"{tol:7.3f}" if kind == "abs" else f"{tol:7.1%}"
        print(f"  {name:42s}{mine:12.4g}{ref:12.4g}{ds}{ts}  {'inside ' if abs(d) <= tol + 1e-12 else 'OUTSIDE'}  ({sym})")
    print(f"  the WOT table node by node (1.3 Vs, ISA; W):")
    print(f"  {'rho kg/m^3':>12s}{'R-PD-MOTOR':>12s}{'pd table':>10s}{'delta':>8s}{'U11 v1 prop':>12s}{'pd U11':>9s}{'torque-only':>13s}")
    for rho, P, Pr, Pu, Pur, Pt in WOT_TABLE_CHECK:
        print(f"  {rho:12.4f}{P:12.0f}{Pr:10.0f}{P/Pr-1:+8.1%}{Pu:12.0f}{Pur:9.0f}{Pt:13.0f}")
    print(f"  the table {'CONVERGES' if WOT_TABLE_CONVERGED else 'does NOT converge'}: worst node {WOT_TABLE_WORST:.1%} against "
          f"{WOT_TABLE_TOL:.0%}; the two end nodes are matched by construction, the interior is the check")
    if CONVERGENCE_OUTSIDE:
        print(_wrap_list("outside tolerance (findings, carried in the UPSTREAM FINDING section): "
                         + "; ".join(CONVERGENCE_OUTSIDE)))
    else:
        print("  every figure is inside its tolerance: layer 1's snapshot of this module holds on the new aircraft")


def _wrap_list(text, width=92, indent="  ", hang="     "):
    """Word-fill a prose line to the listing width (tables never pass through it)."""
    lines, cur, filled = [], indent, False
    for w in text.split():
        if filled and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = hang + w
        else:
            cur = cur + (" " if filled else "") + w
        filled = True
    lines.append(cur)
    return "\n".join(lines)


def upstream_report():
    print()
    print("=" * 84)
    print("UPSTREAM FINDING — fischer26e_pd.py")
    print("=" * 84)
    top = CLIMB_PTS[pd.CRUISE_ALT]
    items = [
        f"R-PD-MOTOR on the {PROP.name}: KV {KV:.1f} (x{MOTOR_KKV:.3f}), {Q_MAX:.2f} Nm continuous (x{MOTOR_KQ:.3f} "
        f"torque), WOT table within {WOT_TABLE_WORST:.1%} of layer 1's at every density "
        f"({'inside' if WOT_TABLE_CONVERGED else 'OUTSIDE'} {WOT_TABLE_TOL:.0%}). MOTOR_MASS {pd.MOTOR_MASS:.3f} kg "
        f"(the U11 x the POWER factor {F_MOTOR:.2f}) -> {MOTOR_MASS:.3f} kg (x the TORQUE this pair needs), "
        f"{MOTOR_MASS_DELTA*1000:+.0f} g in the 'motor + ESC + propeller + mount' row.",
        f"ETA_PROP_CRUISE = {pd.ETA_PROP_CRUISE:.3f} (v1 snapshot) -> {ETA_PROP_CRUISE_BEMT:.3f} [{ETA_PROP_CRUISE_LO:.3f}..{ETA_PROP_CRUISE_HI:.3f}] "
        f"at {MTOW:.1f} kg; ETA_PROP_CLIMB = {pd.ETA_PROP_CLIMB:.3f} -> {ETA_PROP_CLIMB_BEMT:.3f}. "
        + (f"The heavier aircraft is re-matched to a larger, slower disc ({pd.PROP_D_IN:.0f} -> {PROP_D_IN:.0f} in, "
           f"cruise {RPM_CRUISE:,.0f} rpm, C_T {CRUISE['CT']:.4f}, J {J_CRUISE:.2f})."
           if PROP_D_IN > pd.PROP_D_IN else
           f"The heavier aircraft loads the {'same' if PROP_D_IN == pd.PROP_D_IN else 'a smaller'} disc harder "
           f"(cruise C_T {CRUISE['CT']:.4f}, J {J_CRUISE:.2f})."),
        f"T_ONSTATION_AVAIL = {T_ONSTATION_L1:.2f} h -> {T_ONSTATION_FULL:.2f} h [{T_ONSTATION_FULL_LO:.2f}..{T_ONSTATION_FULL_HI:.2f}] "
        f"on the full chain: the {pd.T_ONSTATION_REQ:.1f} h requirement is "
        + (f"MET by {T_ONSTATION_FULL - pd.T_ONSTATION_REQ:+.2f} h." if T_ONSTATION_FULL >= pd.T_ONSTATION_REQ
           else f"FAILED by {T_ONSTATION_FULL - pd.T_ONSTATION_REQ:+.2f} h at nominal; layer 1's sizing loop must re-close on "
                f"eta {ETA_PROP_CRUISE_BEMT:.3f} / {ETA_PROP_CLIMB_BEMT:.3f}."),
        f"climb (A-19): top-of-climb RoC {ROC_TOP_PD:.2f} m/s in pd.climb_energy vs {ROC_TOP_BEMT:.2f} m/s WOT here "
        f"({top['limiter']}); climb energy {pd.MISSION['E_climb']:.0f} -> {E_CLIMB_BEMT_WH:.0f} Wh.",
        f"launch_case(): T at exit {LAUNCH['T']:.1f} N / gradient {LAUNCH['grad']:.3f} (FoM {pd.PROP_FOM_STATIC:.2f}, eta_climb) -> "
        f"{T_LAUNCH_N:.1f} N / {GRAD_LAUNCH:.3f} by BEMT; static {LAUNCH['T_static']:.1f} -> {T_STATIC_SL_N:.1f} N "
        f"(PROP_FOM_STATIC {pd.PROP_FOM_STATIC:.2f} -> {FOM_STATIC_BEMT:.3f}).",
        f"RPM_CAP = {pd.RPM_CAP:,.0f} rpm (flat, the U11's KV) -> a ceiling that moves with KV, sag and current: "
        f"{rpm_cap(V_OC['end of mission'], I_MAX):,.0f} rpm at end of mission and {I_MAX:.0f} A, {rpm_cap(V_OC['full'], 0.0):,.0f} rpm "
        f"full and unloaded.",
        f"ETA_ESC = {pd.ETA_ESC:.2f} flat -> {ETA_ESC_CRUISE:.3f} at the cruise current, {LAUNCH_PT['eta_esc']:.3f} at launch "
        f"(loss model, ASSUMED constants).",
        f"PROP_D_IN = {pd.PROP_D_IN:.0f} in, PROP_MASS {pd.PROP_MASS*1000:.1f} g -> {PROP_D_IN:.0f} in, {PROP_MASS_BUILT*1000:.1f} g "
        f"({'the selection holds' if PROP_D_IN == pd.PROP_D_IN else 'RE-SELECTED'}).",
    ]
    if not PROP_GATES_MET:
        items.append(f"the hot mountain corner ({pd.CRUISE_ALT_MAX:,.0f} m ISA{pd.DT_HOT:+.0f}) climbs {CORNER_HOT['roc']:.2f} m/s on "
                     f"the R-PD-MOTOR pair against this module's {ROC_CORNER_GATE:.1f} m/s floor: MOTOR_POWER_FACTOR "
                     + (f"{F_MOTOR:.2f} -> {F_CORNER_GATE:.3f} would hold it" if F_CORNER_GATE and not math.isinf(F_CORNER_GATE)
                        else "cannot be raised enough on this prop") + " (or `ops` writes the limit, R-PROP-7).")
    for f in items:
        print(_wrap_list("* " + f, indent="  ", hang="    "))


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    # geometry and section
    p = Prop(24.0, 0.6)
    ok(all(p.chord(x) > 0 for x, _ in blade_stations(p)), "chord positive over the blade")
    ok(p.beta(0.3) > p.beta(0.7) > p.beta(1.0) > 0, "blade angle falls outboard on a constant-pitch law")
    ok(abs(math.tan(p.beta(0.75)) * 2 * math.pi * 0.75 * p.R - p.pitch) < 1e-12, "pitch law inverts to the pitch")
    ok(abs(section_cl_cd(math.radians(ALPHA0_SECTION_DEG), 3e5)[0]) < 1e-12, "zero lift at alpha_0")
    ok(abs(section_cl_cd(math.radians(ALPHA0_SECTION_DEG + 2.0), 3e5)[0] - A0_SECTION * math.radians(2.0)) < 1e-12,
       "linear lift slope in the attached range")
    ok(clmax_re(1e5) < clmax_re(3e5) < clmax_re(1e6) == CLMAX_REF, "cl_max falls with Re below the reference")
    ok(cd0_re(1e5) > cd0_re(5e5) == CD0_REF, "cd_min rises with falling Re")
    prev = None
    for a in range(-40, 361):
        cl, cd, _ = section_cl_cd(math.radians(a / 4), 2e5)
        ok(cd > 0 and math.isfinite(cl), "section cd positive, cl finite over -10..90 deg")
        if prev is not None:
            ok(abs(cl - prev) < 0.08, f"lift curve continuous at {a/4:.2f} deg (jump {abs(cl-prev):.3f})")
        prev = cl
    ok(section_cl_cd(math.radians(90.0), 2e5)[1] > 1.0, "flat-plate drag at 90 deg")
    # BEMT limiting cases
    rho, T_K, mu, a_s = atm(pd.CRUISE_ALT)
    b0 = bemt(PROP, 0.0, 3000.0, rho, T_K, mu)
    ok(b0["J"] == 0.0 and b0["eta"] == 0.0 and b0["CP"] > 0 and b0["CT"] > 0, "eta = 0 at J = 0 with positive C_T, C_P")
    ok(bemt(PROP, 0.0, RPM_FLOOR, rho, T_K, mu)["T"] > 0, "thrust positive at the rpm floor, static")
    # zero-thrust advance ratio: eta -> 0 there, C_P still > 0 just below it
    fJ = lambda J: bemt_J(PROP, J, rho, T_K, mu, 3000.0)["CT"]
    J0, _, _ = _illinois(fJ, 0.3, 1.5, tol=1e-9)
    bz = bemt_J(PROP, J0, rho, T_K, mu, 3000.0)
    ok(abs(bz["eta"]) < 1e-5, f"eta -> 0 at zero thrust (J {J0:.3f}, eta {bz['eta']:.2e})")
    ok(bz["CP"] > 0, "C_P still positive at zero thrust (profile drag)")
    ok(all(bemt_J(PROP, J, rho, T_K, mu, 3000.0)["CP"] > 0 for J in (0.0, 0.2, 0.4, 0.6, 0.9 * J0)),
       "C_P > 0 across the propeller state")
    ok(bemt(PROP, 0.0, 4000.0, rho, T_K, mu)["T"] > bemt(PROP, 0.0, 3000.0, rho, T_K, mu)["T"],
       "static thrust rises with rpm")
    ok(bemt(PROP, 0.0, 4000.0, RHO_SL, pd.T_SL, pd.MU_SL)["T"] > bemt(PROP, 0.0, 4000.0, rho, T_K, mu)["T"],
       "static thrust falls with density")
    # light-loading limit: ideal BEMT (no drag, no tip loss) -> actuator disc
    T_light = 4.0
    f_id = lambda n_: bemt(PROP, V_CRUISE_TAS, n_, rho, T_K, mu, ideal=True)["T"] - T_light
    n_id, _, _ = _illinois(f_id, 600.0, 6000.0, tol=1e-6)   # 600: a larger, coarser prop reaches 4 N below 1,500 rpm
    b_id = bemt(PROP, V_CRUISE_TAS, n_id, rho, T_K, mu, ideal=True)
    eta_fr = froude_eta(b_id["T"], V_CRUISE_TAS, rho, PROP_D)
    ok(b_id["eta"] <= eta_fr + 1e-9 and eta_fr - b_id["eta"] < 0.03,
       f"ideal BEMT eta {b_id['eta']:.4f} vs Froude {eta_fr:.4f}: not within 3 points (swirl only)")
    ok(b_id["eta"] > CRUISE["eta_prop"], "real prop below the ideal one")
    ok(CRUISE["resid"] < 1e-8 and STATIC_SL["n_multi"] >= 0, "annulus residuals at machine precision at cruise")
    ok(momentum_static_thrust(0.0, RHO_SL, PROP_D) == 0.0, "zero power -> zero ideal static thrust")
    ok(0.5 < FOM_STATIC_BEMT < 1.0, f"static figure of merit {FOM_STATIC_BEMT:.3f} physical")
    # Buhl branch: continuous with momentum theory at a_w = A_W_BUHL for any F
    for F in (0.3, 0.7, 1.0):
        g = -4 * F * A_W_BUHL * (1 - A_W_BUHL) / (1 - A_W_BUHL) ** 2
        aw = _buhl_aw(g, F)
        ok(aw is not None and abs(aw - A_W_BUHL) < 1e-9, f"Buhl relation continuous with momentum at a_w {A_W_BUHL} (F {F})")
    ok(LOCKED_VD["T"] < 0 and LOCKED_VD["n_buhl"] == 0 and LOCKED_VD["a_w_max"] < A_W_BUHL,
       "the locked prop drags, and stays below the Buhl threshold (low solidity)")
    b_turb = bemt(TURBINE_TEST_PROP, V_D, TURBINE_TEST_RPM, RHO_SL, pd.T_SL, pd.MU_SL)
    ok(b_turb["n_buhl"] > 0 and b_turb["T"] < 0 and b_turb["a_w_max"] > A_W_BUHL,
       f"the synthetic turbine blade reaches the Buhl state (a_w max {b_turb['a_w_max']:.3f}, {b_turb['n_buhl']} annuli)")
    ok(all(ptx["n_buhl"] == 0 for ptx in (CRUISE, LAUNCH_PT, STATIC_SL, CORNER_HOT)), "no powered point is in the brake state")
    ok(WINDMILL_VD is not None and abs(bemt(PROP, V_D, WINDMILL_VD["rpm"], RHO_SL, pd.T_SL, pd.MU_SL)["Q"]) < 1e-5,
       "freewheel found at zero torque")
    # motor model
    ok(motor_state(0.0, 3000.0, V_BUS_NOM)["eta_m"] == 0.0, "zero torque -> zero motor efficiency")
    for q, r_ in ((1.0, 2000.0), (2.5, 3200.0), (4.5, 4000.0)):
        st = motor_state(q, r_, V_BUS_NOM)
        ok(0.0 < st["eta_m"] < 1.0 and 0.0 < st["eta_esc"] < 1.0, "motor and ESC efficiencies in (0, 1)")
        ok(abs(st["P_el"] - (st["P_shaft"] + st["P_cu"] + st["P_fe"] + st["P_esc"])) < 1e-9, "energy balance in the motor state")
        ok(abs(st["I_bus"] * st["V_pack"] - st["P_el"]) < 1e-9, "bus power = I V at the sagged pack")
        ok(st["V_pack"] < V_BUS_NOM, "the pack sags under load")
    ok(rm_at(T_WIND_MAX) > RM > rm_at(pd.T_AMB_MIN), "copper resistance rises with temperature")
    ok(rpm_cap(V_BUS_NOM, 0.0) < N_NOLOAD_NOM and rpm_cap(V_BUS_NOM, I_MAX) < rpm_cap(V_BUS_NOM, 0.0),
       "back-EMF ceiling below no-load and falling with current")
    ok(abs(winding_temperature(I_MAX, pd.PROP_RPM_MATCH_SL, T_AMB_RATED, RHO_SL, V_COOL_REF)[0] - T_WIND_RATED) < 1e-6,
       "thermal anchor reproduces the rating point")
    ok(winding_temperature(0.0, 0.0, -40.0, RHO_SL, 10.0)[0] == -40.0, "no loss -> winding at ambient")
    ok(winding_temperature(40.0, 3000.0, 45.0, RHO_SL, 20.0)[0] > winding_temperature(40.0, 3000.0, 25.0, RHO_SL, 20.0)[0],
       "hotter ambient -> hotter copper for the loss evaluation")
    # equilibria
    for name, ptx in (("cruise", CRUISE), ("launch", LAUNCH_PT), ("static", STATIC_SL), ("climb 3700", CLIMB_PTS[pd.CRUISE_ALT])):
        ok(abs(ptx["P_el"] - (ptx["P_shaft"] + ptx["P_cu"] + ptx["P_fe"] + ptx["P_esc"])) < 1e-6, f"energy balance at {name}")
        ok(abs(ptx["P_shaft"] - ptx["Q"] * ptx["rpm"] * RPM_RAD) < 1e-6, f"shaft power = Q omega at {name}")
        ok(ptx["I_q"] <= I_MAX + 1e-6, f"torque current within the rating at {name}")
        if ptx["V"] > 0:
            ok(abs(ptx["T"] * ptx["V"] - ptx["eta_prop"] * ptx["P_shaft"]) < 1e-6, f"eta_prop = T V / P at {name}")
    ok(abs(CRUISE["T"] - CRUISE["D"]) < 1e-3, "cruise thrust equals layer 1's drag")
    ok(abs(CRUISE["D"] - pd.power_required_level(MTOW, V_CRUISE_TAS, pd.RHO_CR, pd.MU_CR)[3]) < 1e-9, "the cruise drag is layer 1's")
    ok(CRUISE["feasible"] and CRUISE_END_OF_MISSION["feasible"], "cruise below the modulation ceiling to end of mission")
    ok(abs(LAUNCH_PT["V"] - pd.launch_case()["V_exit"]) < 1e-12, "launch speed is layer 1's exit speed")
    ok(STATIC_SL["T"] > LAUNCH_PT["T"], "static thrust exceeds thrust at the exit speed")
    ok(not any(k in STATIC_SL for k in ("I_thermal", "thermal_governs")), "A-46: no thermal verdict leaves this file")
    ok(BRIEF_HOT["roc"] < CORNER_ISA["roc"], "a hot day at the corner climbs slower than the ISA corner")
    ok(SERVICE_CEILING_HOT < SERVICE_CEILING_ISA, "hot day lowers the ceiling")
    ok(SERVICE_CEILING_END <= SERVICE_CEILING_ISA, "a sagged pack does not raise the ceiling")
    # the R-PD-MOTOR motor: the scaling rules, the sizing, the selection
    u = Motor("check", 1.0, 1.0)
    ok(u.KV == pd.MOTOR_KV and u.RM == pd.MOTOR_RM and u.I_MAX == pd.MOTOR_I_MAX and abs(u.I0 - pd.MOTOR_I0) < 1e-12
       and u.mass == pd.MOTOR_MASS_U11, "the unscaled motor is layer 1's U11")
    ok(abs(MOTOR.Q_MAX / MOTOR_U11.Q_MAX - MOTOR_KQ) < 1e-12, "rated torque scales with kq")
    ok(abs(MOTOR.I_MAX ** 2 * MOTOR.RM / (MOTOR_U11.I_MAX ** 2 * MOTOR_U11.RM) - MOTOR_KQ) < 1e-12,
       "rated copper loss scales with kq (same current density)")
    ok(abs(iron_loss(3000.0, mot=MOTOR) / iron_loss(3000.0, mot=MOTOR_U11) - MOTOR_KQ) < 1e-12, "iron loss scales with kq")
    ok(abs(Motor("x", 1.0, 1.3).I_MAX ** 2 * Motor("x", 1.0, 1.3).RM - MOTOR_U11.I_MAX ** 2 * MOTOR_U11.RM) < 1e-9,
       "a rewind leaves the rated copper loss unchanged")
    ok(abs(MOTOR_SIZE_RESID_DENSE_W) < 10 * MOTOR_SIZE_TOL_W and abs(MOTOR_SIZE_RESID_THIN_W) < 10 * MOTOR_SIZE_TOL_W,
       "the sized motor meets layer 1's table at both anchors")
    ok(abs(size_motor(PROP, fix_kv=True)[2]) < 10 * MOTOR_SIZE_TOL_W, "the torque-only motor meets the dense anchor")
    ok(abs(_shaft_surrogate_table(PROP_V1, mot=MOTOR_U11, h_max=0.0)[0][1] - SHAFT_SURROGATE_U11[-1][1]) < 1e-9,
       "the U11 table's dense node is reproducible")
    ok(all(P_ > pd.shaft_power_available_u11(0.0, r_) for r_, P_ in SHAFT_SURROGATE),
       "the R-PD-MOTOR pair out-delivers the U11 table at every density")
    ok(PROP_GATES_MET == (not SCREEN_REASONS[PROP]), "the published verdict is the chosen prop's gate list")
    ok(CHOSEN_ROW["cruise"]["feasible"] and CHOSEN_ROW["table_short"] <= WOT_TABLE_TOL,
       "the chosen prop meets layer 1's gates: cruise held, R-PD-MOTOR table")
    if F_CORNER_GATE is not None and not math.isinf(F_CORNER_GATE):
        ok(abs(_corner_roc(F_CORNER_GATE) - ROC_CORNER_GATE) < 1e-3 and F_CORNER_GATE > F_MOTOR,
           "the corner power factor holds the corner gate")
    # cruise reproduces layer 1 to within the eta difference
    ratio_expected = pd.ETA_PROP_CRUISE / ETA_PROP_CRUISE_BEMT
    ok(abs((P_EL_CRUISE_PD_CHAIN_W - HOTEL_W) / (pd.P_CRUISE_W - HOTEL_W) - ratio_expected) < 0.02,
       "layer 1's chain with this eta moves by the eta ratio")
    ok(abs(P_EL_CRUISE_W - P_EL_CRUISE_PD_CHAIN_W) / P_EL_CRUISE_PD_CHAIN_W < 0.08,
       f"full-chain cruise power {P_EL_CRUISE_W:.0f} W within 8% of layer 1's chain at the same eta ({P_EL_CRUISE_PD_CHAIN_W:.0f} W)")
    # layer 1 restored and the bookkeeping reproduces layer 1 exactly
    ok((pd.ETA_PROP_CRUISE, pd.ETA_PROP_CLIMB) == PD_ETA_AT_IMPORT and pd.shaft_power_available.__module__ == pd.__name__,
       "layer 1's globals restored after the re-run")
    ok(abs(run_pd_with(pd.endurance_at, pd.ETA_PROP_CRUISE, pd.ETA_PROP_CLIMB, None, pd.FIELD_ELEV_DESIGN)[0]
           - pd.T_ONSTATION_AVAIL) < 1e-12, "the controlled re-run reproduces layer 1 at layer 1's eta")
    ok(abs(onstation_full_chain(pd.P_CRUISE_W, pd.MISSION["E_climb"]) - pd.T_ONSTATION_AVAIL) < 1e-12,
       "the full-chain bookkeeping reproduces T_ONSTATION_AVAIL on layer 1's own numbers")
    ok(T_ONSTATION_FULL_LO < T_ONSTATION_FULL < T_ONSTATION_FULL_HI, "the on-station band brackets the nominal")
    ok(ETA_PROP_CRUISE_LO < ETA_PROP_CRUISE_BEMT < ETA_PROP_CRUISE_HI, "the eta band brackets the nominal")
    for rho_i, P_i in SHAFT_SURROGATE:
        ok(abs(shaft_power_available_bemt(0.0, rho_i) - P_i) < 1e-9, "surrogate interpolates through its nodes")
    ok(all(0.0 < c[3] for _, cells in SENSITIVITY for c in cells), "sensitivity grid finite and positive")
    ok(SENSITIVITY[1][1][0][3] > SENSITIVITY[1][1][2][3], "more loss -> less endurance")
    ok(PROP_MASS_BUILT > 0 and PROP_MASS_BUILT < 0.5, "prop mass estimate in a physical range")
    ok(0.0 < BPF_CRUISE_HZ < 500.0 and TIP_MACH_WOT_SL < M_MODEL_MAX, "BPF and tip Mach in the model's range")
    # pass 2: the extended family and the tip-Mach gate
    ok({r["prop"].B for r in SCREEN} == set(BLADE_COUNTS) and len(SCREEN) == len(BLADE_COUNTS) * len(DIAMETERS_IN) * len(PITCH_RATIOS),
       "the screen covers every diameter, pitch ratio and blade count")
    ok(all(r["M_tip"] >= max(r["launch"]["M_tip"], r["corner"]["M_tip"], r["top"]["M_tip"]) for r in SCREEN),
       "the gated tip Mach is the highest of the screened WOT points")
    ok((CHOSEN_ROW["M_tip"] <= M_MODEL_MAX) or not PROP_GATES_MET, "a MET verdict keeps the tip inside the section model")
    ok(all(CHOSEN_ROW["cruise"]["P_el_total"] <= r["cruise"]["P_el_total"] + 1e-9 for r in SCREEN
           if not SCREEN_REASONS[r["prop"]]) or not PROP_GATES_MET, "the choice is the lowest-power pair that meets every gate")
    ok(abs(CHOSEN_ROW["top"]["M_tip"] - CORNER_ISA["M_tip"]) < 1e-9, "the gate's top-of-envelope point is section 6's ISA corner")
    rho_c, T_c, mu_c, _ = atm(pd.CRUISE_ALT)
    fresh = _bemt_solve(PROP, V_CRUISE_TAS, RPM_CRUISE, rho_c, T_c, mu_c, VARIANT_NOMINAL, False, None)
    ok(all(fresh[k] == bemt(PROP, V_CRUISE_TAS, RPM_CRUISE, rho_c, T_c, mu_c)[k] for k in ("T", "Q", "P", "resid")),
       "the BEMT memo returns exactly what a fresh solve gives")
    # the root solve's hoisted section model IS section_cl_cd(): re-evaluate the
    # momentum residual at each annulus' solved inflow angle with the reference
    # functions (_prandtl, section_cl_cd) — it must vanish there too
    for (V_, n_, B_) in ((V_CRUISE_TAS, RPM_CRUISE, 2), (0.0, 3000.0, 2), (V_EXIT, 3500.0, 3), (V_D, 4000.0, 2)):
        p_ = Prop(PROP_D_IN, PROP_PD, B=B_)
        b_ = bemt(p_, V_, n_, rho_c, T_c, mu_c)
        a_snd = math.sqrt(pd.GAMMA * pd.R_AIR * T_c)
        worst_ = 0.0
        for (x_, dr_), al in zip(blade_stations(p_), b_["alphas"]):
            r_, c_ = x_ * p_.R, p_.chord(x_)
            phi_ = p_.beta(x_) - math.radians(al)
            s_, cs_ = math.sin(phi_), math.cos(phi_)
            Ur_ = n_ * RPM_RAD * r_
            W_ = math.sqrt(V_ * V_ + Ur_ * Ur_)
            cl_, cd_, _ = section_cl_cd(math.radians(al), rho_c * W_ * c_ / mu_c, W_ / a_snd)
            F_ = _prandtl(p_.B, p_.R, p_.R_hub, r_, s_)
            sig_ = p_.B * c_ / (2 * math.pi * r_)
            kap_ = sig_ * (cl_ * cs_ - cd_ * s_) / (4 * F_ * s_ * s_)
            kapp_ = sig_ * (cl_ * s_ + cd_ * cs_) / (4 * F_ * s_ * cs_)
            worst_ = max(worst_, abs(Ur_ * s_ * (1 - kap_) - V_ * cs_ * (1 + kapp_)) / Ur_)
        ok(worst_ < 1e-8 + b_["resid"] * 10, f"hoisted section model = section_cl_cd at the solved roots (V {V_:.1f}, B {B_}): {worst_:.1e}")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("chord law (c/D 0.030 + 0.042 parabola), hub 15% R, t/c 0.12->0.08, blade fill 0.55, hub 45 g",
     "a stated planform approximating the carbon folding blades in the class; no blade has been measured or weighed."),
    ("pitch measured to the chord line; constant geometric pitch",
     "manufacturers of flat-bottomed sections quote the flat; the -2 deg case is in the band."),
    ("Clark-Y section model: a0 5.7/rad, alpha_0 -3.5 deg, cl_max 1.30 at Re 5e5 falling 0.25/decade, cd_min 0.0085 (5e5/Re)^0.30, "
     "K 0.020 about cl 0.45, cl_min -0.75, Viterna beyond stall",
     "fits to the UIUC Clark-Y polars, not the polars themselves; the inboard blade is below the fit's Re floor."),
    (f"BEMT: {N_ANNULI} annuli, Re and Mach on the geometric resultant, Buhl at a_w > {A_W_BUHL}, the highest-phi root",
     "numerical choices; the static case is momentum theory on a stalled inboard blade and reads high by an ASSUMED 10%."),
    ("iron loss = V_nom I0 at no-load speed, split 50/50 hysteresis/eddy; Rm 30 mOhm and I0 1.5 A are layer 1's class figures",
     "T-Motor publishes KV, mass and the rating, not the loss constants; R-PROP-2 measures them."),
    ("modulation limit 0.95; ESC R_on 15 mOhm, switching 6 mW/VA, quiescent 5 W",
     "a 12S FOC controller of the class; the ESC has not been on a bench."),
    ("winding limit 150 C (class H less 30 K), rating point 110 C at 25 C ambient, R_th ~ (rho V_cool)^-1/2, V_cool = V + v_i",
     "the copper temperature the losses are evaluated at, anchored on the rating; the thermal VERDICT is install's (A-46)."),
    ("end-of-mission cell voltage 3.3 V", "a Si-anode discharge knee; the cell is itself ASSUMED (R-PD-CELL)."),
    ("R-PD-MOTOR motor = the U11 scaled: torque x kq (Rm / kq, iron x kq, mass x kq), KV x kkv (KT / kkv, Rm / kkv^2); "
     "the winding anchored on its scaled rating by the U11's rule",
     "fixed-diameter similarity laws at the same airgap flux, current density and fill; a named part's datasheet replaces "
     "them (R-PROP-9)."),
    (f"ESC class {ESC_I_CONT:.0f} A continuous",
     "the class layer 1's ESC_MASS row names; the highest WOT bus current is checked against it."),
    (f"WOT_TABLE_TOL {WOT_TABLE_TOL:.0%} on the power table; convergence tolerances {CONV_TOL_ETA} on an eta, "
     f"{CONV_TOL_FRAC:.0%} on a mass or force, {CONV_TOL_T_FRAC:.1%} on an endurance; {PAIR_LAW_STEPS} similarity-law steps "
     f"per prop in the screen",
     "stated policies; each is printed where it decides something, and the chosen pair is re-solved exactly."),
    (f"gate (e): tip Mach <= {M_MODEL_MAX:.1f} at launch, static, the hot corner and the ISA climb at the top of the envelope",
     "the section model's Prandtl-Glauert validity used as a selection gate: a prop whose tip leaves the model cannot be "
     "chosen on the model's numbers; a measured map (R-PROP-1) would replace the gate with the real compressibility loss."),
    (f"three-blade candidates carry the two-blade hub mass ({HUB_MASS*1000:.0f} g) and the same chord law per blade",
     "a folding three-blade hub is a special and heavier; the error favours the three-blade in the screen, never the choice "
     "against it."),
    (f"ROC_CORNER_GATE {ROC_CORNER_GATE:.1f} m/s at the hot mountain corner; SC_ROC_MIN 0.5 m/s",
     "operating decisions written as decisions; the family's selection depends on the first."),
    ("the band: cd_min +/-20%, +0.003 roughness, cl_max -0.10, pitch -2 deg; losses +/-10%",
     "named model choices, not a statistical uncertainty; a measured map (R-PROP-1) collapses it."),
]


def main():
    geometry_report()
    section_report()
    map_report(pd.RHO_CR, pd.T_CR, pd.MU_CR, f"{pd.CRUISE_ALT:,.0f} m ISA (cruise density)")
    motor_report()
    selection_report()
    equilibria_report()
    static_launch_report()
    band_report()
    mission_report()
    signature_report()
    requirements_report()
    convergence_report()
    upstream_report()
    selfcheck()
    print()
    print("=" * 84)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 84)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 84)
    print("NOT IN THIS MODULE")
    print("=" * 84)
    for x in ("blade structure, the folding hub's kinematics and its fatigue on every launch",
              "prop-wash on the tail (none: the tail is out of the wash on this pusher) and on the booms",
              "the acoustic signature itself — `sig` builds it on the tip speed and BPF published here",
              "the harness, connector and BMS current path — `sys` — and the pack heater energy — `env`",
              "a measured cell under load at -40 C: the sag here is on an ASSUMED R_dc"):
        print(f"  - {x}")


if __name__ == "__main__":
    main()
