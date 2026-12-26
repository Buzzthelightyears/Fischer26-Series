#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
═══════════════════════════════════════════════════════════════════
 PROVABLE CLAIMS — FISCHER 26E ENGINEERING PACKAGE
 A SECOND IMPLEMENTATION OF EVERY HEADLINE NUMBER
 Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.

 The Fischer 26E package publishes numbers from seventeen modules: layer 1
 (fischer26e_pd.py), layer 2 (fischer26e_sd.py) and fifteen layer-3 modules
 (prop, dyn, flutter, rec, isr, sig, mass, mfg, ops, fcs, env, sys, lam, loft,
 install). This file re-derives those numbers a second, independent way and
 checks that the two implementations agree.

   the modules       → compute the aircraft
   provable_claims   → re-computes what the modules publish, by other code

 Purpose:
 - Every numerical statement on the F.E pages can be verified by the reader
 - Runnable code replaces "trust us" with a reproducible derivation
 - A reviewer can change a design input and watch which claims move
 - The package's NEGATIVE findings (the F.7E 29 kg table does not close;
   the table's 3,340 Wh cannot hold the requirement on this aircraft; the
   cited P45B needs about twice the baseline mass) are proved here by
   arithmetic that does not import the module that found them. Rev 3: the
   F.7E's four hours and the P45B DO have fixed points on the cited cruise
   drive; pd's "no fixed point" for both is size_design()'s iteration budget
   running out (see the FINDINGs E26_F7E_4H_NO_FIXED_POINT and
   E26_P45B_1P5H_OVER_2X)

 RE-BASELINE 2 (2026-09-28). The ledger was re-baselined onto the converged
 1.5 h aircraft (FINAL FREEZE: 62.2 kg, 4.50 m^2, 12S18P, launcher-bounded W/S, N6 turret,
 R-PD-MOTOR at constant power loading, R-SYS-16, wing root at 1.34 m).

 REVISION 3 (2026-09-29). Layer 1 re-froze: the pack is sized for the
 1.575 h design point (pd.T_ONSTATION_DESIGN = the 1.5 h requirement x 1.05;
 the requirement is stated in clear air on an ISA day), giving 62.01 kg,
 4.50 m^2, 12S18P, 1.58 h on station, wing root at 1.380 m. Cruise flies
 prop's cited motor x ESC efficiency (A-48); the U11 KV/Rm/I0 model is the
 climb model only. The cold corner is -40 C static at station altitude
 (pd.DT_COLD), not ISA-55. The closure helpers default to the design station
 time; the mass, rec and prop snapshots were re-pinned to their rev-3 outputs.
 Claims that read the design live were fixed only where they broke; claims
 that pinned a v1 number were recomputed live or re-pinned to the current
 layer-3 output (see --snapshots). Weight-statement rows are looked up by
 name PREFIX (_e26_row), never by the full name.

 Usage:
   python3 provable_claims.py              # run every proof, show results
   python3 provable_claims.py --verbose    # with sources and page citations
   python3 provable_claims.py --markdown   # markdown table for the pages
   python3 provable_claims.py --json       # machine-readable
   python3 provable_claims.py --check      # exit 1 if any claim fails
   python3 provable_claims.py --snapshots  # the re-baseline checklist

 Each CLAIM has:
   - id          unique identifier
   - category    classification ("Fischer 26E / <discipline>")
   - claim       the specific numerical statement
   - formula     the formula (documentation)
   - source      method and reference
   - calc()      function that computes the value
   - expected    the value the package publishes (or the value this file
                 derives, where the claim is a finding against the package)
   - tolerance   absolute acceptance band on |calc() - expected|
   - citation    where on the pages the number is used
   - snapshot_of NON-EMPTY if calc() pins a design quantity as a literal

 WHAT A CLAIM MAY IMPORT. Only fischer26e_pd and fischer26e_sd, lazily, via
 _pd() and _sd(). Layers 1 and 2 are the DESIGN — the inputs. No layer-3
 module is imported anywhere in this file: every layer-3 number a claim needs
 is either re-derived here from the design, or quoted as a literal and
 declared in `snapshot_of`.

 ───────────────────────────────────────────────────────────────────
 SNAPSHOT CLAIMS — the silent failure, and how it is handled here
 ───────────────────────────────────────────────────────────────────

 Every claim recomputes its own inputs. That is the point: a claim must be a
 SECOND IMPLEMENTATION of the thing it checks, so it may not import the module
 it exists to bound. But "recompute your own inputs" has a failure mode that
 cost the sister aircraft's ledger its credibility once already:

     calc=lambda: 8.0 / 37.0        # "stores are 21.6% of MTOW"

 That expression is a second implementation of nothing. It returns 0.216 for a
 37 kg aeroplane, for a 52 kg aeroplane, and for an aeroplane with no stores at
 all. When layers 1 and 2 re-baselined the design, `--check` went on reporting
 every claim VERIFIED while a growing number of those claims asserted things
 that were no longer true. A claim that cannot fail is not a test, and a
 ledger of claims that cannot fail is worse than no ledger, because it is
 trusted.

 The rule that follows from that:

   1. PREFER AN INVARIANT. If the claim can be stated so that it holds at any
      mass — a ratio, a conservation law, an inequality — state it that way.
   2. OTHERWISE READ THE DESIGN LIVE. Pull the inputs from fischer26e_pd /
      fischer26e_sd through _pd() / _sd() and redo the physics here. The claim
      then FAILS LOUDLY the next time the aircraft moves, which is the whole
      job. This is still a second implementation: pd and sd are the DESIGN, not
      the module under test.
   3. ONLY IF NEITHER IS POSSIBLE, pin a literal — and say so in `snapshot_of`.
      The legitimate case is a number that is an OUTPUT of the very module the
      claim bounds (fischer26e_prop.py's cruise rpm, fischer26e_dyn.py's
      inertia tensor, fischer26e_mass.py's composed MTOW): importing it would
      make the claim circular, so it must be quoted. Such a claim is a
      photograph, not a proof of currency, and MUST be revisited by hand at
      every re-baseline.

 `python3 provable_claims.py --snapshots` prints exactly that list. It is the
 re-baseline checklist. If you change the aircraft, you owe every entry on it a
 look; nothing else in this file can tell you when it has gone stale.

 Beware the same disease in HELPER DEFAULT ARGUMENTS — a helper whose default
 is `m=44.22` is just as frozen and just as invisible as a literal in the
 lambda. Every helper below defaults to None and reads the design live.

 ───────────────────────────────────────────────────────────────────
 FINDINGS — claims that DISAGREE with a published number
 ───────────────────────────────────────────────────────────────────
 A claim whose independent value disagrees with a module's published figure
 is not widened until it passes. It is written with the INDEPENDENT value as
 `expected`, and the disagreement is stated in its `claim` text. Search this
 file for "FINDING" to list them.
═══════════════════════════════════════════════════════════════════
"""

import math
import sys
import argparse
import json
from dataclasses import dataclass, field
from typing import Callable, List, Dict


class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    DIM = "\033[90m"
    RESET = "\033[0m"


@dataclass
class Claim:
    """One provable statement."""
    id: str
    category: str
    title: str
    claim: str                      # the numerical statement
    formula: str                    # the formula (documentation)
    source: str                     # method and reference
    citation_pages: List[str]       # where on the pages this is stated
    calc: Callable[[], float]       # the computation
    expected: float                 # the value it must reproduce
    tolerance: float = 0.01         # absolute acceptance band
    unit: str = ""
    # SNAPSHOT REGISTER. Non-empty means: this claim's calc() pins one or more
    # DESIGN quantities as literals, because they are outputs of the very module
    # the claim exists to bound and importing them would destroy the claim's
    # second-implementation property. Such a claim CANNOT notice a re-baseline of
    # the aircraft on its own — `python3 provable_claims.py --snapshots` lists
    # every one of them, and each must be revisited by hand whenever the design
    # moves. An EMPTY string is a promise that calc() reads its design inputs
    # live and will therefore fail loudly if the aircraft changes underneath it.
    snapshot_of: str = ""
    verified: bool = field(default=False)
    actual: float = field(default=0.0)


# ═══════════════════════════════════════════
# DESIGN HOOKS — layers 1 and 2, imported lazily
# ═══════════════════════════════════════════

def _pd():
    """Imported lazily so the ledger still loads if the design module is absent."""
    import fischer26e_pd
    return fischer26e_pd


def _sd():
    import fischer26e_sd
    return fischer26e_sd


# ═══════════════════════════════════════════
# INDEPENDENT PHYSICS — second implementations
#
# Nothing here imports a layer-3 module. Where a helper needs the design
# (mass, area, polar, pack) it reads it live through _pd()/_sd(); where it
# needs physics it carries its own implementation, written from the textbook
# rather than copied from the module it checks.
# ═══════════════════════════════════════════

G_STD = 9.80665               # m/s^2, standard gravity (ISO 2533)
R_GAS = 287.053               # J/(kg K), dry air (ISO 2533)
GAMMA_AIR = 1.4
H_PL = 6.62607015e-34         # J s, Planck (SI 2019, exact)
C_LUM = 299792458.0           # m/s (exact)
K_B = 1.380649e-23            # J/K (exact)
SIGMA_SB = 5.670374419e-8     # W/(m^2 K^4), CODATA 2018
R_EARTH = 6371.0e3            # m, mean radius


def _isa(h, dT=0.0):
    """ISO 2533 troposphere, written independently of pd.isa(): geopotential
    altitude h (m), temperature offset dT (K) at constant pressure. Returns
    (rho, T, mu); viscosity from the standard Sutherland form
    mu = 1.458e-6 T^1.5 / (T + 110.4)."""
    T0, p0, lapse = 288.15, 101325.0, 0.0065
    T_std = T0 - lapse * h
    p = p0 * (T_std / T0) ** (G_STD / (R_GAS * lapse))
    T = T_std + dT
    rho = p / (R_GAS * T)
    mu = 1.458e-6 * T ** 1.5 / (T + 110.4)
    return rho, T, mu


def _speed_of_sound(T):
    return math.sqrt(GAMMA_AIR * R_GAS * T)


def _e26_stall(m=None, rho=None, cl=None):
    """Vs = sqrt(2 m g / (rho S CLmax)) on the frozen wing."""
    p = _pd()
    m = p.MTOW if m is None else m
    rho = _isa(0.0)[0] if rho is None else rho
    cl = p.CLMAX_3D if cl is None else cl
    return math.sqrt(2.0 * m * G_STD / (rho * p.S_REF * cl))


def _e26_motor(P_shaft, V_air):
    """KV / Rm / I0 motor model, written from first principles:
    omega at a J = 0.70 fixed-pitch match, torque = P/omega, current =
    torque/kt + I0, terminal voltage = omega/Kv + I Rm. Motor constants are
    read live from layer 1 (they are the design's catalogue inputs)."""
    p = _pd()
    n_rps = V_air / (0.70 * p.PROP_D) if V_air > 0 else 50.0
    rpm = max(60.0 * n_rps, 1500.0)
    omega = rpm * 2.0 * math.pi / 60.0
    kt = 60.0 / (2.0 * math.pi * p.MOTOR_KV)            # N m / A == V s / rad
    current = (P_shaft / omega) / kt + p.MOTOR_I0
    volts = omega * kt + current * p.MOTOR_RM
    return P_shaft / (volts * current), current, volts


def _e26_cruise(m=None, h=None, dT=0.0, hotel=None, eta_prop=None, S=None):
    """The best-endurance point at the 1.3 Vs cap, recomputed: V from the lift
    equation at CL = CLmax/1.3^2, drag from layer 1's polar, shaft power at
    the assumed prop efficiency. A second implementation of pd.cruise_point()'s
    arithmetic (which searches over V and lands on the same bound). `S` defaults
    to the frozen S_REF; the fixed-point helpers pass the wing a mass implies.

    Electrical power (rev 3, A-48): cruise flies prop's CITED drive,
    P_el = P_sh / (pd.ETA_M_CRUISE_CITED pd.ETA_ESC_CRUISE_CITED) + hotel, the
    efficiencies read as cited inputs and the division done here. Only at the
    climb prop efficiency does P_el go through this file's own KV/Rm/I0 motor
    model and the flat pd.ETA_ESC. The U11-class model is still evaluated at
    the cruise point and returned separately as `eta_m` (with `I`), because
    it is layer 1's climb motor model and a claim publishes it."""
    p = _pd()
    m = p.MTOW if m is None else m
    S = p.S_REF if S is None else S
    h = p.CRUISE_ALT if h is None else h
    hotel = p.HOTEL_W if hotel is None else hotel
    eta_prop = p.ETA_PROP_CRUISE if eta_prop is None else eta_prop
    rho, T, mu = _isa(h, dT)
    cl = p.CLMAX_3D / p.CRUISE_VS_MARGIN ** 2
    V = math.sqrt(2.0 * m * G_STD / (rho * S * cl))
    cd0, k, e, _parts = p.drag_polar(V, rho, mu, S=S)
    q = 0.5 * rho * V * V
    cd = cd0 + k * cl * cl
    D = q * S * cd
    P_sh = D * V / eta_prop
    eta_m, I, U = _e26_motor(P_sh, V)
    if eta_prop == p.ETA_PROP_CLIMB:
        P_el = P_sh / (eta_m * p.ETA_ESC) + hotel
    else:
        P_el = P_sh / (p.ETA_M_CRUISE_CITED * p.ETA_ESC_CRUISE_CITED) + hotel
    return dict(V=V, rho=rho, T=T, cl=cl, cd0=cd0, k=k, e=e, cd=cd, D=D,
                P_sh=P_sh, eta_m=eta_m, I=I, P_el=P_el, LD=cl / cd, q=q)


def _e26_station_hours(E_climb, P_el, hotel=None, h_agl=None, E_usable=None):
    """Hours on station from an energy balance: usable less reserve, less
    climb, less the glide-down (pd.DESCENT_RATE) on hotel, divided by station
    power."""
    p = _pd()
    hotel = p.HOTEL_W if hotel is None else hotel
    h_agl = p.H_AGL_DESIGN if h_agl is None else h_agl
    E_usable = p.E_USABLE_WH if E_usable is None else E_usable
    E_desc = hotel * (h_agl / p.DESCENT_RATE) / 3600.0
    return (E_usable / (1.0 + p.RESERVE_FRAC) - E_climb - E_desc) / P_el


def _e26_station_at_agl(h_agl, m=None):
    """On-station hours at another altitude, with the climb target AND the
    descent time moved with it (the thing sig's v1 UPSTREAM FINDING said
    pd.endurance_at() does not do). Climb energy is layer 1's own
    integrator, called at the new target; cruise is this file's."""
    p = _pd()
    m = p.MTOW if m is None else m
    h0 = p.FIELD_ELEV_DESIGN
    E_climb, _t, _roc = p.climb_energy(m, h0, h0 + h_agl)
    c = _e26_cruise(m=m, h=h0 + h_agl)
    return _e26_station_hours(E_climb, c["P_el"], h_agl=h_agl)


def _e26_max_agl_for(t_req=None):
    """Highest AGL at which the frozen aircraft still holds t_req on station.
    Bisection on _e26_station_at_agl()."""
    p = _pd()
    t_req = p.T_ONSTATION_REQ if t_req is None else t_req
    lo, hi = p.H_AGL_DESIGN, 6000.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if _e26_station_at_agl(mid) >= t_req:
            lo = mid
        else:
            hi = mid
    return lo


def _e26_lift_slope(a0=None, ar=None):
    """Finite-wing lift slope, a = a0 AR / (AR + 2 (AR + 4)/(AR + 2))."""
    p = _pd()
    a0 = p.A0_2D if a0 is None else a0
    ar = p.AR if ar is None else ar
    return a0 * ar / (ar + 2.0 * (ar + 4.0) / (ar + 2.0))


def _e26_speeds():
    """The V-n speeds, rebuilt from the cruise point: V_C (EAS) = V_TAS
    sqrt(sigma); V_Cmax = factor V_C; V_D = V_Cmax / 0.9 (USAR.335(b))."""
    p, s = _pd(), _sd()
    c = _e26_cruise()
    sigma = c["rho"] / _isa(0.0)[0]
    Vc = c["V"] * math.sqrt(sigma)
    Vcmax = s.V_CMAX_FACTOR * Vc
    return dict(VC=Vc, VCmax=Vcmax, VD=Vcmax / 0.9, VS1=_e26_stall(),
                VA=_e26_stall() * math.sqrt(s.N_LIMIT_MANOEUVRE))


def _e26_gust(V_eas, ude, m=None):
    """Pratt-Walker gust load factor (CS-VLA 341 form).
    mu_g = 2 (W/S) / (rho0 c a g), Kg = 0.88 mu_g / (5.3 + mu_g),
    dn = rho0 V a Kg Ude / (2 W/S). Returns (n_pos, n_neg, Kg, mu_g)."""
    p = _pd()
    m = p.MTOW if m is None else m
    rho0 = _isa(0.0)[0]
    a = _e26_lift_slope()
    ws = m * G_STD / p.S_REF
    mu_g = 2.0 * ws / (rho0 * p.MAC * a * G_STD)
    kg = 0.88 * mu_g / (5.3 + mu_g)
    dn = rho0 * V_eas * a * kg * ude / (2.0 * ws)
    return 1.0 + dn, 1.0 - dn, kg, mu_g


def _e26_n_limit():
    """Positive limit load factor: the largest of the manoeuvre floor and the
    three gust points, rebuilt."""
    s = _sd()
    v = _e26_speeds()
    return max(s.N_LIMIT_MANOEUVRE,
               _e26_gust(v["VC"], s.UDE_VC)[0],
               _e26_gust(v["VCmax"], s.UDE_VC)[0],
               _e26_gust(v["VD"], s.UDE_VD)[0])


def _e26_schrenk_root(n=None, relief=True, mast=True):
    """Root shear and bending moment on one semi-span, CLOSED FORM.

    Schrenk's loading is the mean of the planform and the ellipse of equal
    area, so its centroid is the mean of the two centroids:
      trapezoid  y_t = (b/6)(1 + 2 lambda)/(1 + lambda)
      ellipse    y_e = 4 (b/2) / (3 pi)
    Wing inertia relief is distributed on the same shape (as layer 2 does),
    so it simply reduces the effective mass; the mast gimbal is a point mass
    at its station. layer 2 integrates the same thing on 201 stations."""
    p, s = _pd(), _sd()
    n = _e26_n_limit() if n is None else n
    lam = p.TAPER
    y_t = (p.B_SPAN / 6.0) * (1.0 + 2.0 * lam) / (1.0 + lam)
    y_e = 4.0 * (p.B_SPAN / 2.0) / (3.0 * math.pi)
    y_bar = 0.5 * (y_t + y_e)
    m_eff = p.MTOW - (p.WING_KG_M2 * p.S_REF if relief else 0.0)
    shear = n * G_STD * m_eff / 2.0
    moment = shear * y_bar
    if mast:
        shear -= n * G_STD * p.MAST_GIMBAL_MASS
        moment -= n * G_STD * p.MAST_GIMBAL_MASS * p.Y_MAST_GIMBAL
    return shear, moment, y_bar


def _e26_tail_load_ult():
    """Horizontal-tail ultimate load, rebuilt: the tail's own gust increment
    at V_Cmax plus the balancing load at (n-1), times 1.5."""
    p, s = _pd(), _sd()
    v = _e26_speeds()
    rho0 = _isa(0.0)[0]
    q = 0.5 * rho0 * v["VCmax"] ** 2
    a_t = _e26_lift_slope(ar=p.AR_HT)
    L_gust = q * p.S_HT * a_t * (s.UDE_VC / v["VCmax"]) * p.ETA_TAIL
    L_trim = (_e26_n_limit() - 1.0) * p.MTOW * G_STD * p.MAC * 0.15 / p.L_TAIL
    return s.SF_ULT * (L_gust + L_trim)


def _e26_boom():
    """The tail boom as a thin carbon tube cantilever: wall solved for the
    design bending stress at half the tail ultimate load, rounded up to
    0.25 mm, then the Euler-Bernoulli first bending frequency of the bare
    tube, f1 = (1.875^2 / 2 pi) sqrt(EI / (m' L^4))."""
    p, s = _pd(), _sd()
    L = p.L_TAIL - 0.25 * p.MAC + 0.05
    M = 0.5 * _e26_tail_load_ult() * L
    ro = p.BOOM_D / 2.0

    def inertia(t):
        return math.pi / 4.0 * (ro ** 4 - (ro - t) ** 4)

    t = 0.00025
    while M * ro / inertia(t) > s.SIG_TUBE:
        t += 0.00025
    I = inertia(t)
    m_per_l = math.pi * (ro ** 2 - (ro - t) ** 2) * s.RHO_CFRP
    f1 = (1.875 ** 2 / (2.0 * math.pi)) * math.sqrt(s.E_TUBE * I / (m_per_l * L ** 4))
    return dict(L=L, M=M, t=t, I=I, m_per_l=m_per_l, f1=f1,
                k_tip=3.0 * s.E_TUBE * I / L ** 3)


def _e26_spar():
    """Layer 2's spar as sized on layer 2's own ultimate root loads (both read
    live — no literal load is passed in)."""
    s = _sd()
    _ys, _w, shear, moment = s.spanwise_loads(s.N_LIMIT_POS * s.SF_ULT)
    return s.spar_size(moment[0], shear[0])


def _e26_mass_sum(rows=None):
    """Weight-and-balance sum over pd.MASS_ITEMS: (mass, x_cg)."""
    rows = _pd().MASS_ITEMS if rows is None else rows
    m = sum(r[1] for r in rows)
    return m, sum(r[1] * r[2] for r in rows) / m


def _e26_row(prefix, rows=None):
    """Mass of the ONE weight-statement row whose name starts with `prefix`.
    Rows are looked up by prefix, never by their full name: re-baseline 2
    renamed "wing structure incl. ailerons + servos" to "... incl. ailerons"
    (v1 cross-audit A-6) and a full-name lookup crashed the ledger."""
    rows = _pd().MASS_ITEMS if rows is None else rows
    hits = [r[1] for r in rows if r[0].startswith(prefix)]
    if len(hits) != 1:
        raise KeyError("%d weight-statement rows start with %r" % (len(hits), prefix))
    return hits[0]


def _e26_cg_frac(**kw):
    """CG of a payload fit, as a fraction of MAC, summed here from the rows
    layer 1's mass_items() returns for that fit."""
    p = _pd()
    m, x = _e26_mass_sum(p.mass_items(**kw))
    return (x - p.X_MAC_LE) / p.MAC


def _e26_cg_aft():
    p = _pd()
    fits = (dict(), dict(gimbal=p.SUPERCAM_GIMBAL_MASS), dict(masts=False),
            dict(gimbal=p.SUPERCAM_GIMBAL_MASS, masts=False),
            dict(starlink=False),
            dict(gimbal=p.SUPERCAM_GIMBAL_MASS, starlink=False, masts=False))
    return max(_e26_cg_frac(**kw) for kw in fits)


def _e26_neutral_point():
    """Stick-fixed neutral point, rebuilt: x_ac,w less the pod's Multhopp
    shift plus eta Vh (a_t/a_w)(1 - d eps/d alpha), with d eps/d alpha =
    2 a_w / (pi AR)."""
    p = _pd()
    a_w = _e26_lift_slope()
    a_t = _e26_lift_slope(ar=p.AR_HT)
    deps = 2.0 * a_w / (math.pi * p.AR)
    vh = p.S_HT * p.L_TAIL / (p.S_REF * p.MAC)
    pod = 0.90 * p.D_POD_EQ ** 2 * p.L_POD / (36.5 * p.S_REF * p.MAC) * 57.3 / a_w
    return 0.25 - pod + p.ETA_TAIL * vh * (a_t / a_w) * (1.0 - deps)


def _e26_roll():
    """Aileron power, roll damping and helix angle (strip theory):
    Cl_da = 2 a tau / (S b) * int c(y) y dy over the aileron span,
    Clp = -(a/12)(1 + 3 lambda)/(1 + lambda),  pb/2V = -Cl_da da / Clp."""
    p, s = _pd(), _sd()
    a = _e26_lift_slope()
    b2 = p.B_SPAN / 2.0
    y1, y2 = (1.0 - p.FRAC_AILERON_B) * b2, b2
    n = 400
    integ = 0.0
    for i in range(n):
        y = y1 + (y2 - y1) * (i + 0.5) / n
        c = p.C_ROOT * (1.0 - (1.0 - p.TAPER) * y / b2)
        integ += c * y * (y2 - y1) / n
    cl_da = 2.0 * a * s.TAU_A * integ / (p.S_REF * p.B_SPAN)
    clp = -a / 12.0 * (1.0 + 3.0 * p.TAPER) / (1.0 + p.TAPER)
    pb2v = -cl_da * math.radians(s.DA_MAX) / clp
    return cl_da, clp, pb2v


def _e26_crosswind_limit():
    """The crosswind the two rudders hold at full travel at 1.2 Vs1:
    beta_max = Cn_dr dr_max / Cn_beta, crosswind = V tan(beta_max)."""
    p, s = _pd(), _sd()
    a_v = _e26_lift_slope(ar=p.AR_VT)
    vv = 2.0 * p.S_VT * p.L_TAIL / (p.S_REF * p.B_SPAN)
    cn_dr = vv * a_v * 0.5 * p.ETA_TAIL
    cn_b = vv * a_v * p.ETA_TAIL - 0.0015
    V = 1.2 * _e26_stall()
    return V * math.tan(cn_dr * math.radians(s.DR_MAX) / cn_b)


def _e26_canopy_area(m=None, v=None, rho=None, cd=None):
    """Canopy drag area for a descent rate: S = 2 m g / (rho v^2 CD)."""
    p, s = _pd(), _sd()
    m = p.MTOW if m is None else m
    v = p.RECOVERY_SINK_V if v is None else v
    rho = _isa(p.FIELD_ELEV_MAX)[0] if rho is None else rho
    cd = s.CD_CANOPY if cd is None else cd
    return 2.0 * m * G_STD / (rho * v * v * cd)


def _e26_launch(m=None, h=0.0, dT=0.0):
    """Catapult exit at 1.2 Vs at the field density; KE = 1/2 m V^2."""
    p = _pd()
    m = p.MTOW if m is None else m
    rho = _isa(h, dT)[0]
    Vx = p.CAT_EXIT_V_FACTOR * _e26_stall(m=m, rho=rho)
    return Vx, 0.5 * m * Vx * Vx


def _e26_planck_band(T, lam_lo, lam_hi, n=4000):
    """Blackbody exitance (W/m^2) between two wavelengths, by Simpson's rule
    on Planck's law M(lambda) = 2 pi h c^2 / lambda^5 / (exp(hc/lambda k T) - 1)."""
    if n % 2:
        n += 1
    hstep = (lam_hi - lam_lo) / n

    def planck(lam):
        x = H_PL * C_LUM / (lam * K_B * T)
        return 2.0 * math.pi * H_PL * C_LUM ** 2 / lam ** 5 / math.expm1(x)

    acc = planck(lam_lo) + planck(lam_hi)
    for i in range(1, n):
        acc += (4 if i % 2 else 2) * planck(lam_lo + i * hstep)
    return acc * hstep / 3.0


def _e26_planck_total(T, n=6000):
    """Total exitance by integrating Planck over x = hc/(lambda k T):
    M = 2 pi k^4 T^4 / (h^3 c^2) * int_0^inf x^3/(e^x - 1) dx."""
    x_hi = 60.0
    hstep = x_hi / n
    acc = 0.0
    for i in range(1, n + 1):
        x = i * hstep
        w = 1 if i == n else (4 if i % 2 else 2)
        acc += w * x ** 3 / math.expm1(x)
    integral = acc * hstep / 3.0          # f(0) = 0
    return 2.0 * math.pi * K_B ** 4 * T ** 4 / (H_PL ** 3 * C_LUM ** 2) * integral


def _e26_radio_horizon(h_air, h_gnd, k=4.0 / 3.0):
    """Geometric radio horizon over a k-factor earth, both ends summed (m)."""
    return (math.sqrt(2.0 * k * R_EARTH * h_air)
            + math.sqrt(2.0 * k * R_EARTH * h_gnd))


def _e26_c2_range(f_hz=915e6, p_tx_dbm=30.0, g_air=2.0, g_gcs=12.0,
                  l_cable=1.0, nf=5.0, bw=200e3, snr=12.0, fade=10.0):
    """C2 link-limited range from a free-space budget, cable loss at both
    ends, kTB from Boltzmann at 290 K. Inputs are fischer26e_sys.py's stated
    link parameters (quoted); the range is solved here."""
    noise = 10.0 * math.log10(K_B * 290.0 * bw) + 30.0 + nf
    p_req = noise + snr + fade
    fspl_max = p_tx_dbm + g_air + g_gcs - 2.0 * l_cable - p_req
    # FSPL = 20 log10(4 pi d f / c)
    return 10 ** (fspl_max / 20.0) * C_LUM / (4.0 * math.pi * f_hz)


def _e26_ixx_strip():
    """Roll inertia from the three spanwise masses in the weight statement:
    the wing distributed on its trapezoid, the mast gimbals at their station,
    the booms and empennage at the boom line. Centre-line items are omitted
    (a lower bound on I_xx before z-offsets)."""
    p = _pd()
    b2 = p.B_SPAN / 2.0
    t = 1.0 - p.TAPER
    k2_wing = b2 ** 2 * (1.0 / 3.0 - t / 4.0) / (1.0 - t / 2.0)
    m_wing = _e26_row("wing structure")
    m_tail = _e26_row("tail booms")
    m_mast = _e26_row("mast gimbals")
    return (m_wing * k2_wing + m_mast * p.Y_MAST_GIMBAL ** 2
            + m_tail * (p.BOOM_SPACING / 2.0) ** 2)


def _e26_sortie_hours():
    """Sortie clock: pre-launch cool-down + launch + climb (layer 1's own
    climb time, live) + station + glide-down (pd.DESCENT_RATE) + post-landing, with the
    phase times fischer26e_sys.py states (480 / 60 / 300 s)."""
    p = _pd()
    t_desc = p.H_AGL_DESIGN / p.DESCENT_RATE
    return (480.0 + 60.0 + p.MISSION["t_climb"] + p.T_ONSTATION_REQ * 3600.0
            + t_desc + 300.0) / 3600.0


def _e26_ws_launcher():
    """The launcher-bounded wing loading, closed form. Exit at 1.2 Vs on a stroke
    s at a MEAN acceleration n_mean g gives V_exit^2 = 2 n_mean g s, so
    (ops's load factor is acceleration + sin(rail elevation), so the kinematic
    mean allowed is n_peak,allowable / (peak/mean) - sin(elev); the final
    freeze adopted that correction after this ledger's finding)
        W/S = 1/2 rho Vs^2 CLmax / g = rho n_mean s CLmax / 1.2^2   (kg/m^2)
    with n_mean = n_peak,allowable / (peak/mean) and rho the hot-and-high
    corner (FIELD_ELEV_MAX, ISA + DT_HOT) from this file's ISA. pd builds the
    same number through V_EXIT_CORNER_MAX; this form never forms a speed."""
    p = _pd()
    rho = _isa(p.FIELD_ELEV_MAX, p.DT_HOT)[0]
    n_mean = p.CAT_G_MAX / p.CAT_PEAK_TO_MEAN - math.sin(math.radians(p.CAT_RAIL_ELEV_DEG))
    return rho * n_mean * p.CAT_STROKE * p.CLMAX_3D / p.CAT_EXIT_V_FACTOR ** 2


def _e26_pack_whkg(cell=None, frac=None):
    """Usable pack Wh/kg: cell Ah V / m x cell-mass fraction x usable DoD."""
    p = _pd()
    cell = p.BASELINE_CELL if cell is None else cell
    frac = p.PACK_CELL_FRAC if frac is None else frac
    return cell["Ah"] * cell["V_nom"] / cell["mass"] * frac * p.DOD_USABLE


def _e26_closure_gap(m, t_station=None, whkg=None):
    """Mass the mission DEMANDS at an assumed MTOW m, minus m (kg).

    The wing is m / (launcher-bounded W/S rebuilt here x pd.WS_ROUNDING_MARGIN,
    the design loading pd sizes at since the final freeze); the pack is sized
    here for climb (layer 1's integrator) + station at this file's cruise
    point + glide-down on hotel, plus reserve; the empty aircraft is layer 1's
    parametric weight model (pd._mass_rows, the DESIGN) around that wing and
    pack. A root of this function is a fixed point of the sizing loop; a
    function that stays positive has none. Written without pd.size_design().
    The station time defaults to the DESIGN point the pack is sized for (rev 3:
    the 1.5 h requirement x (1 + pd.ENDURANCE_DESIGN_MARGIN) = 1.575 h), formed
    here from its two inputs."""
    p = _pd()
    t = (p.T_ONSTATION_REQ * (1.0 + p.ENDURANCE_DESIGN_MARGIN)
         if t_station is None else t_station)
    whkg = _e26_pack_whkg() if whkg is None else whkg
    S = m / (_e26_ws_launcher() * p.WS_ROUNDING_MARGIN)   # pd sizes at 98% of the bound
    h0 = p.FIELD_ELEV_DESIGN
    e_climb = p.climb_energy(m, h0, h0 + p.H_AGL_DESIGN, S=S)[0]
    if not math.isfinite(e_climb):
        return float("inf")
    P = _e26_cruise(m=m, S=S)["P_el"]
    e_desc = p.HOTEL_W * p.H_AGL_DESIGN / p.DESCENT_RATE / 3600.0
    m_pack = (e_climb + P * t + e_desc) * (1.0 + p.RESERVE_FRAC) / whkg
    return sum(v for _n, v in p._mass_rows(S, m_pack, m)) - m


def _e26_fixed_point(t_station=None, whkg=None, m_lo=20.0, m_hi=400.0, step=5.0):
    """Lowest MTOW at which the sizing loop closes: scan _e26_closure_gap()
    upward for the first sign change, then bisect. None if it never closes
    below m_hi. (pd iterates with relaxation; this brackets and bisects.)"""
    m0, g0 = m_lo, _e26_closure_gap(m_lo, t_station, whkg)
    m1 = m0
    while m1 < m_hi:
        m1 = m0 + step
        g1 = _e26_closure_gap(m1, t_station, whkg)
        if g0 > 0.0 >= g1:
            lo, hi = m0, m1
            for _ in range(50):
                mid = 0.5 * (lo + hi)
                if _e26_closure_gap(mid, t_station, whkg) > 0.0:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        m0, g0 = m1, g1
    return None


def _e26_min_closure_gap(t_station, m_lo=20.0, m_hi=400.0, step=5.0, whkg=None):
    """Smallest demanded-minus-assumed mass on a grid: positive everywhere
    means the mission has NO fixed point below m_hi."""
    n = int(round((m_hi - m_lo) / step))
    return min(_e26_closure_gap(m_lo + i * step, t_station, whkg) for i in range(n + 1))


# ═══════════════════════════════════════════
# THE CLAIMS
# ═══════════════════════════════════════════

CLAIMS: List[Claim] = [

    # ───────────────────────────────────────── atmosphere
    Claim(
        id="E26_ISA_RHO_3700",
        category="Fischer 26E / atmosphere",
        title="ISA density at the 3,700 m MSL design point",
        claim="rho = 0.8454 kg/m^3 at 3,200 m AGL over 500 m terrain (pd.RHO_CR)",
        formula="p = p0 (T/T0)^(g/(R L)), rho = p/(R T), T = 288.15 - 0.0065 h",
        source="ISO 2533 troposphere, implemented here independently of pd.isa()",
        citation_pages=["pages_fischer26e_pd.md §5"],
        calc=lambda: _isa(_pd().CRUISE_ALT)[0],
        expected=0.84538, tolerance=0.0010, unit="kg/m^3",
    ),
    Claim(
        id="E26_ISA_T_3700",
        category="Fischer 26E / atmosphere",
        title="ISA temperature at cruise",
        claim="T = 264.1 K (-9.05 C) at 3,700 m — the 'air at -9.1 C' sig uses",
        formula="T = 288.15 - 0.0065 h",
        source="ISO 2533",
        citation_pages=["pages_fischer26e_sig.md §2", "pages_fischer26e_prop.md"],
        calc=lambda: _isa(_pd().CRUISE_ALT)[1],
        expected=264.10, tolerance=0.05, unit="K",
    ),
    Claim(
        id="E26_ISA_SIGMA_3700",
        category="Fischer 26E / atmosphere",
        title="Density ratio at the design point",
        claim="sigma = 0.690 at 3,700 m (pd section 1 header)",
        formula="sigma = rho(h)/rho(0)",
        source="ISO 2533",
        citation_pages=["pages_fischer26e_pd.md §1"],
        calc=lambda: _isa(_pd().CRUISE_ALT)[0] / _isa(0.0)[0],
        expected=0.6901, tolerance=0.0010,
    ),
    Claim(
        id="E26_ISA_RHO_1500_FIELD",
        category="Fischer 26E / atmosphere",
        title="Density at the 1,500 m mountain field (canopy sizing)",
        claim="rho = 1.058 kg/m^3 at the 1,500 m field the canopy is sized at",
        formula="ISA at pd.FIELD_ELEV_MAX",
        source="ISO 2533",
        citation_pages=["pages_fischer26e_sd.md §8", "pages_fischer26e_rec.md"],
        calc=lambda: _isa(_pd().FIELD_ELEV_MAX)[0],
        expected=1.0581, tolerance=0.0010, unit="kg/m^3",
    ),
    Claim(
        id="E26_ISA_RHO_HOT",
        category="Fischer 26E / atmosphere",
        title="Hot-day density at the design point (ISA+35)",
        claim="rho = 0.746 kg/m^3 at 3,700 m on the Sahel ISA+35 day",
        formula="rho = p(h)/(R (T_std + dT)), pressure unchanged",
        source="ISO 2533 with a constant-pressure temperature offset",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: _isa(_pd().CRUISE_ALT, _pd().DT_HOT)[0],
        expected=0.7465, tolerance=0.0010, unit="kg/m^3",
    ),
    Claim(
        id="E26_ISA_RHO_COLD",
        category="Fischer 26E / atmosphere",
        title="Cold-day density at the design point (-40 C static at station)",
        claim="rho = 0.958 kg/m^3 at 3,700 m with the spec card's -40 C as the static air "
              "temperature at station altitude: pd.DT_COLD = ISA-30.95 K (rev 1-2 carried ISA-55, "
              "-64 C at cruise). The ground cold-soak case is pd.DT_COLD_GROUND at the field",
        formula="rho = p(h)/(R (T_std + dT)),  dT = T_AMB_MIN - T_std(h)",
        source="ISO 2533 with a constant-pressure temperature offset; NaN unless pd.DT_COLD puts "
               "the station air at pd.T_AMB_MIN on this file's ISA",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: (_isa(_pd().CRUISE_ALT, _pd().DT_COLD)[0]
                      if abs(_isa(_pd().CRUISE_ALT, _pd().DT_COLD)[1] - (_pd().T_AMB_MIN + 273.15)) < 1e-6
                      else float("nan")),
        expected=0.9576, tolerance=0.0015, unit="kg/m^3",
    ),
    Claim(
        id="E26_SPEED_OF_SOUND_CRUISE",
        category="Fischer 26E / atmosphere",
        title="Speed of sound at cruise",
        claim="a = 325.8 m/s at 264.1 K — the denominator of every tip Mach",
        formula="a = sqrt(gamma R T)",
        source="ideal gas",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: _speed_of_sound(_isa(_pd().CRUISE_ALT)[1]),
        expected=325.78, tolerance=0.3, unit="m/s",
    ),

    # ───────────────────────────────────────── sizing
    Claim(
        id="E26_WS_CATAPULT_RULE",
        category="Fischer 26E / sizing",
        title="v1's wing-loading rule: the build page's 2.5 m rail at sea level",
        claim="W/S = 13.17 kg/m^2 from a 15.0 m/s exit at 1.2 Vs and CLmax 1.35 — v1's rule "
              "(pd.WS_RULE_L1), superseded in re-baseline 2 pass 3 by the launcher-bounded rule "
              "(E26_WS_LAUNCHER_RULE)",
        formula="Vs = V_exit/1.2;  W/S = 1/2 rho0 Vs^2 CLmax / g",
        source="pd section 3; build page F.1 exit speed (cited)",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: 0.5 * _isa(0.0)[0] * (_pd().CAT_EXIT_V_L1 / _pd().CAT_EXIT_V_FACTOR) ** 2
        * _pd().CLMAX_3D / G_STD,
        expected=13.17, tolerance=0.02, unit="kg/m^2",
    ),
    Claim(
        id="E26_WS_LAUNCHER_RULE",
        category="Fischer 26E / sizing",
        title="The launcher-bounded wing loading (re-baseline 2 pass 3)",
        claim="W/S = 14.12 kg/m^2 = rho_corner a_mean s CLmax / 1.2^2 with rho 0.9399 kg/m^3 at the "
              "1,500 m ISA+35 corner, a_mean = 6.0 g / 1.0882 (ops's RUN_CORNER peak/mean of load "
              "factors) - sin 10 deg (rail elevation) = 5.34 g, the 3.00 m stroke and CLmax 1.35 — "
              "equal to pd.WS_RULE; pd sizes at 98% of it (WS_DESIGN 13.83)",
        formula="W/S = rho(1500 m, ISA+35) (CAT_G_MAX / peak-to-mean - sin elev) CAT_STROKE CLmax / 1.2^2",
        source="work-energy on the stroke, closed form here; ISA here; pd inputs live",
        citation_pages=["pages_fischer26e_pd.md §2", "pages_fischer26e_ops.md"],
        calc=lambda: _e26_ws_launcher(),
        expected=14.116, tolerance=0.01, unit="kg/m^2",
    ),
    Claim(
        id="E26_WS_LAUNCHER_VS_V1",
        category="Fischer 26E / sizing",
        title="The launcher rule allows 7.1% more wing loading than v1's build-page rule",
        claim="14.12 / 13.17 = 1.071: ops's 3.00 m stroke at 6 g peak more than pays for the "
              "hot-and-high corner's 23% thinner air",
        formula="W/S_launcher / W/S_build-page",
        source="both rules rebuilt here",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: _e26_ws_launcher() / (0.5 * _isa(0.0)[0] * (_pd().CAT_EXIT_V_L1 / _pd().CAT_EXIT_V_FACTOR) ** 2
                                           * _pd().CLMAX_3D / G_STD),
        expected=1.0715, tolerance=0.002,
    ),
    Claim(
        id="E26_LAUNCH_CORNER_PEAK_G",
        category="Fischer 26E / sizing",
        title="The frozen aircraft launches at 5.89 g peak on the corrected rule; strokes agree",
        claim="On pd's 3.00 m CAT_STROKE the frozen 61.57 kg / 4.45 m^2 exits the 1,500 m ISA+35 "
              "corner at 17.55 m/s: kinematic mean 5.23 g, plus sin 10 deg rail elevation = 5.41 g "
              "load factor, x peak/mean 1.0883 = 5.89 g, under CAT_G_MAX 6.0; ops's RUN_CORNER "
              "publishes n_pk 5.886 on the same numbers. pd.CAT_STROKE (3.00 m) EQUALS ops.STROKE "
              "(3.00 m, re-derived by ops on this aircraft). The freeze-2 FINDING (rule omitted the"
              " rail-elevation term: 6.10 g; ops then chose 3.25 m) is CLOSED by CAT_A_MEAN_MAX_G",
        formula="n_peak = (V_exit^2 / (2 s g) + sin theta_rail) (peak/mean),  V_exit = 1.2 Vs(rho_corner)",
        source="kinematics on pd.CAT_STROKE; exit speed from this file's lift equation and ISA; "
               "rail elevation live (pd.CAT_RAIL_ELEV_DEG); NaN unless pd.CAT_STROKE equals ops's stroke",
        citation_pages=["pages_fischer26e_pd.md §2", "pages_fischer26e_ops.md"],
        calc=lambda: ((_e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2
                       / (2.0 * _pd().CAT_STROKE * G_STD) + math.sin(math.radians(_pd().CAT_RAIL_ELEV_DEG)))
                      * _pd().CAT_PEAK_TO_MEAN
                      if abs(_pd().CAT_STROKE - 3.00) < 1e-9 else float("nan")),
        expected=5.8854, tolerance=0.0005, unit="g",
        snapshot_of="fischer26e_ops.STROKE (3.00 m), RUN_CORNER n_pk (5.886 g, rev 3)",
    ),
    Claim(
        id="E26_POD_LENGTH_RULE",
        category="Fischer 26E / sizing",
        title="Pod length follows the wing (pd.pod_length)",
        claim="L_pod = wing-root LE 1.300 m + root chord 0.861 m + 0.599 m aft of the TE = 2.760 m "
              "(v1 fixed 1.45 m, which left the recovery bay under the wing)",
        formula="L = X_LE_ROOT + 2 S / (sqrt(AR S) (1 + taper)) + POD_AFT_OF_TE",
        source="planform geometry here; stations live",
        citation_pages=["pages_fischer26e_pd.md §2", "pages_fischer26e_loft.md"],
        calc=lambda: (_pd().X_LE_ROOT + 2.0 * _pd().S_REF / (math.sqrt(_pd().AR * _pd().S_REF) * (1.0 + _pd().TAPER))
                      + _pd().POD_AFT_OF_TE),
        expected=2.7598, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_POD_ROW_CONVERGED",
        category="Fischer 26E / sizing",
        title="The pod row is loft's and lam's build plus the per-metre shell",
        claim="The rule's 2.760 m pod is 13 mm shorter than the 2.773 m loft built POD_MASS_REF "
              "(5.183 kg) on; lam's 1.473 kg/m shell removes 0.020 kg: rebuilt 5.163 kg / pd's pod "
              "row = 1.000",
        formula="(POD_MASS_REF + POD_SHELL_KG_M (L_rule - POD_L_REF)) / row",
        source="pod rule rebuilt here; the reference build and the row live",
        citation_pages=["pages_fischer26e_pd.md §4", "pages_fischer26e_mass.md"],
        calc=lambda: ((_pd().POD_MASS_REF + _pd().POD_SHELL_KG_M
                       * (_pd().X_LE_ROOT + 2.0 * _pd().S_REF / (math.sqrt(_pd().AR * _pd().S_REF) * (1.0 + _pd().TAPER))
                          + _pd().POD_AFT_OF_TE - _pd().POD_L_REF))
                      / _e26_row("fuselage pod")),
        expected=1.000, tolerance=0.001,
    ),
    Claim(
        id="E26_MOTOR_POWER_LOADING",
        category="Fischer 26E / sizing",
        title="R-PD-MOTOR: the frozen motor holds prop's pass-1 power loading",
        claim="Sea-level WOT shaft power per kg: 1.32 x 1,791.7 W / 61.57 kg = 38.41 W/kg, within "
              "0.2% of prop's verified 1.25 x U11 at 58.20 kg (38.48): the motor grows with the "
              "mass it lifts (pass 1's fixed 1.25 diverged); the 0.01 rounding step is the residual",
        formula="f_frozen P_WOT,U11(rho_SL) / MTOW",
        source="WOT table's sea-level entry and the frozen factor live; MTOW summed here",
        citation_pages=["pages_fischer26e_pd.md §6", "pages_fischer26e_prop.md"],
        calc=lambda: _pd().MOTOR_POWER_FACTOR * max(pw for _r, pw in _pd().SHAFT_WOT_TABLE
                                                    if _r == max(r for r, _p in _pd().SHAFT_WOT_TABLE))
        / _e26_mass_sum()[0],
        expected=38.41, tolerance=0.04, unit="W/kg",
    ),
    Claim(
        id="E26_MOTOR_FACTOR_ROUNDING",
        category="Fischer 26E / sizing",
        title="The frozen motor factor is the constant-power-loading factor rounded UP",
        claim="1.25 x 61.25 / 58.20 = 1.316 at the 1.575 h design fixed point, frozen at 1.32 (next"
              " 0.01 up; rev 2 froze 1.34 on the 62.08 kg zero-margin point)",
        formula="MOTOR_POWER_FACTOR - f_ref m_fixed / m_ref in [0, 0.01)",
        source="pd section 8 rounding rule; fixed-point mass solved here (E26_FIXED_POINT_1P5H)",
        citation_pages=["pages_fischer26e_pd.md §6"],
        calc=lambda: _pd().MOTOR_POWER_FACTOR - _pd().MOTOR_FACTOR_REF * _e26_fixed_point() / _pd().MOTOR_FACTOR_REF_M,
        expected=0.0044, tolerance=0.0005,
    ),
    Claim(
        id="E26_WS_FROZEN",
        category="Fischer 26E / sizing",
        title="Frozen wing loading",
        claim="MTOW / S_REF = 13.84 kg/m^2 (135.7 N/m^2) on 61.57 kg and 4.45 m^2, under the 14.11 "
              "launcher bound",
        formula="W/S = MTOW / S_REF",
        source="pd MASS_ITEMS summed here / pd S_REF",
        citation_pages=["pages_fischer26e_pd.md §9", "pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_mass_sum()[0] / _pd().S_REF,
        expected=13.837, tolerance=0.02, unit="kg/m^2",
    ),
    Claim(
        id="E26_SREF_ROUNDING",
        category="Fischer 26E / sizing",
        title="Wing area is the fixed point rounded UP to 0.05 m^2",
        claim="S_REF 4.45 m^2 exceeds the 1.575 h design fixed point's 4.4282 m^2 (61.25 kg / "
              "WS_DESIGN 13.83 kg/m^2) by 0.022 m^2, less than one 0.05 step (rev 2: 0.0125 m^2 on "
              "62.08 kg)",
        formula="S_REF - S_fixed in [0, 0.05)",
        source="pd section 8 rounding rule",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: _pd().S_REF - _pd()._SIZED["m"] / (_e26_ws_launcher() * _pd().WS_ROUNDING_MARGIN),
        expected=0.0218, tolerance=0.0005, unit="m^2",
    ),
    Claim(
        id="E26_SPAN",
        category="Fischer 26E / sizing",
        title="Span",
        claim="b = 6.671 m from AR 10 on 4.45 m^2",
        formula="b = sqrt(AR S)",
        source="planform geometry",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: math.sqrt(_pd().AR * _pd().S_REF),
        expected=6.671, tolerance=0.005, unit="m",
    ),
    Claim(
        id="E26_MAC",
        category="Fischer 26E / sizing",
        title="Mean aerodynamic chord",
        claim="MAC = 0.6858 m on a 0.55-taper trapezoid of 4.45 m^2",
        formula="c_r = 2S/(b(1+l));  MAC = (2/3) c_r (1+l+l^2)/(1+l)",
        source="trapezoidal-wing geometry",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: (2.0 / 3.0) * (2 * _pd().S_REF / (math.sqrt(_pd().AR * _pd().S_REF) * (1 + _pd().TAPER)))
        * (1 + _pd().TAPER + _pd().TAPER ** 2) / (1 + _pd().TAPER),
        expected=0.6858, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_TAIL_VOLUME",
        category="Fischer 26E / sizing",
        title="Horizontal-tail volume coefficient",
        claim="Vh = 0.400 on the twin-boom tail (design 0.40)",
        formula="Vh = S_ht l_t / (S c)",
        source="Raymer table 6.4 target; geometry read live",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: _pd().S_HT * _pd().L_TAIL / (_pd().S_REF * _pd().MAC),
        expected=0.400, tolerance=0.004,
    ),
    Claim(
        id="E26_CL_CRUISE_AT_CAP",
        category="Fischer 26E / sizing",
        title="Cruise CL sits exactly on the 1.3 Vs cap (invariant)",
        claim="CL at the derived cruise equals CLmax/1.3^2 = 0.799: endurance wants "
              "CL 1.39, the stall margin binds",
        formula="CL = 2 m g / (rho V^2 S) ; ratio to CLmax/1.3^2",
        source="lift equation on pd.V_CRUISE_DESIGN, ISA here",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: (2 * _pd().MTOW * G_STD / (_isa(_pd().CRUISE_ALT)[0] * _pd().V_CRUISE_DESIGN ** 2 * _pd().S_REF))
        / (_pd().CLMAX_3D / _pd().CRUISE_VS_MARGIN ** 2),
        expected=1.000, tolerance=0.004,
    ),
    Claim(
        id="E26_VS1_SL",
        category="Fischer 26E / sizing",
        title="Sea-level stall speed at MTOW",
        claim="V_S1 = 12.81 m/s EAS at 61.57 kg",
        formula="Vs = sqrt(2 m g / (rho0 S CLmax))",
        source="lift equation",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_stall(),
        expected=12.810, tolerance=0.02, unit="m/s",
    ),
    Claim(
        id="E26_VS_3700",
        category="Fischer 26E / sizing",
        title="Stall speed at the design altitude",
        claim="Vs = 15.42 m/s TAS at 3,700 m",
        formula="Vs = sqrt(2 m g / (rho S CLmax))",
        source="lift equation, ISA here",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: _e26_stall(rho=_isa(_pd().CRUISE_ALT)[0]),
        expected=15.421, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_V_CRUISE_TAS",
        category="Fischer 26E / sizing",
        title="Derived cruise speed (R-PD-VC)",
        claim="V_cruise = 20.05 m/s TAS at 3,700 m = 1.3 Vs there (pd.V_CRUISE_DESIGN 20.05)",
        formula="V = 1.3 sqrt(2 m g / (rho S CLmax))",
        source="independent cruise point, this file",
        citation_pages=["pages_fischer26e_pd.md §9", "pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_cruise()["V"],
        expected=20.047, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_V_CRUISE_EAS",
        category="Fischer 26E / sizing",
        title="Cruise equivalent airspeed (layer 2's V_C)",
        claim="V_C = 16.65 m/s EAS, the speed the V-n diagram is built on",
        formula="V_EAS = V_TAS sqrt(sigma)",
        source="definition of EAS",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_speeds()["VC"],
        expected=16.653, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_F7E_V_INSIDE_STALL_MARGIN",
        category="Fischer 26E / sizing",
        title="R-PD-VC: the F.7E 16.4 m/s is 1.07 Vs at altitude",
        claim="The encyclopedia's 16.4 m/s at 3,700 m is 1.06 Vs of the 61.57 kg aircraft, inside "
              "the 1.3 Vs stall margin (v1: 1.08 Vs of 44.22 kg)",
        formula="16.4 / Vs(3,700 m, MTOW)",
        source="lift equation, ISA here",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: _pd().V_CRUISE_L1 / _e26_stall(rho=_isa(_pd().CRUISE_ALT)[0]),
        expected=1.0635, tolerance=0.005,
    ),
    Claim(
        id="E26_F7E_V_IS_SEA_LEVEL_EAS",
        category="Fischer 26E / sizing",
        title="R-PD-VC: 16.4 m/s is a SEA-LEVEL 1.3 Vs class number (an EAS, not a TAS)",
        claim="16.4 m/s is 0.985 x 1.3 Vs at sea level on the 61.57 kg aircraft (v1: equal to 0.1% "
              "at 44.22 kg): the table quoted a cruise EAS as if it were the TAS at altitude",
        formula="16.4 / (1.3 Vs,SL)",
        source="lift equation",
        citation_pages=["pages_fischer26e_pd.md"],
        calc=lambda: _pd().V_CRUISE_L1 / (_pd().CRUISE_VS_MARGIN * _e26_stall()),
        expected=0.9848, tolerance=0.003,
    ),
    Claim(
        id="E26_PACK_CELL_COUNT",
        category="Fischer 26E / sizing",
        title="Pack cell count from the mission energy",
        claim="12S18P = 216 cells: E_req / DoD / cell Wh, rounded up to whole 12S strings",
        formula="P = ceil(E_req / 0.85 / (6.4 Ah x 3.6 V) / 12)",
        source="pd.MISSION E_req (live), cell announcement figures",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: 12 * math.ceil(_pd()._SIZED["mission"]["E_req"] / _pd().DOD_USABLE
                                    / (_pd().BASELINE_CELL["Ah"] * _pd().BASELINE_CELL["V_nom"]) / 12),
        expected=216, tolerance=0.5, unit="cells",
    ),
    Claim(
        id="E26_PACK_E_USABLE",
        category="Fischer 26E / sizing",
        title="Pack usable energy",
        claim="4,230 Wh usable = 216 cells x 23.04 Wh x 0.85 DoD",
        formula="E = n Ah V_nom DoD",
        source="cell count x cell energy x usable fraction",
        citation_pages=["pages_fischer26e_pd.md §3", "pages_fischer26e_sys.md"],
        calc=lambda: _pd().PACK["n"] * _pd().BASELINE_CELL["Ah"] * _pd().BASELINE_CELL["V_nom"] * _pd().DOD_USABLE,
        expected=4230.1, tolerance=5.0, unit="Wh",
    ),
    Claim(
        id="E26_PACK_MASS",
        category="Fischer 26E / sizing",
        title="Pack mass at install's 87% cell fraction",
        claim="15.38 kg = 216 x 62 g / 0.8706 (install's built module; v1 carried 0.82)",
        formula="m_pack = n m_cell / f_cell",
        source="pd pack model",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: _pd().PACK["n"] * _pd().BASELINE_CELL["mass"] / _pd().PACK_CELL_FRAC,
        expected=15.3825, tolerance=0.02, unit="kg",
    ),
    Claim(
        id="E26_PACK_WHKG_USABLE",
        category="Fischer 26E / sizing",
        title="Pack-level usable specific energy (Si-anode baseline)",
        claim="275.0 Wh/kg usable = 371.6 Wh/kg cell x 0.8706 x 0.85",
        formula="(Ah V / m) f_cell DoD",
        source="cell announcement figures",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: _pd().BASELINE_CELL["Ah"] * _pd().BASELINE_CELL["V_nom"] / _pd().BASELINE_CELL["mass"]
        * _pd().PACK_CELL_FRAC * _pd().DOD_USABLE,
        expected=274.997, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_P45B_ENCYCLOPEDIA_FIGURE",
        category="Fischer 26E / sizing",
        title="The P45B at pack level reproduces the encyclopedia's 161.5 Wh/kg",
        claim="Molicel P45B: 16.2 Wh / 70 g x 0.82 x 0.85 = 161.3 Wh/kg usable (encyclopedia: 161.5) "
              "— at the table's own 82% cell fraction (pd.PACK_CELL_FRAC_TABLE), not the as-built 87%",
        formula="(Ah V / m) f_cell DoD",
        source="Molicel datasheet",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: _pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"] / _pd().FALLBACK_CELL["mass"]
        * _pd().PACK_CELL_FRAC_TABLE * _pd().DOD_USABLE,
        expected=161.5, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_PACK_ONE_LAYER_BLOCK",
        category="Fischer 26E / sizing",
        title="The 12S18P pack now fits the pod in ONE layer",
        claim="8 cells across on a 22.6 mm pitch inside mfg's 13 mm pack walls (183.6 mm clear on "
              "loft's 265.4 mm d_eq): 27 rows = 610 mm long, 0.41 of the 1,499 mm bay "
              "(v1's 288 cells needed two layers of a 798 mm bay)",
        formula="L = ceil(n / cols) pitch, cols = floor((0.88 d_eq - 2 x 12 mm - 2 wall) / pitch)",
        source="pd volume closure rebuilt; wall allowance and d_eq live",
        citation_pages=["pages_fischer26e_pd.md §4", "pages_fischer26e_loft.md"],
        calc=lambda: math.ceil(_pd().PACK["n"] / int((_pd().D_POD_EQ * 0.88 - 0.024 - 2 * _pd().PACK_WALL_ALLOW)
                                                     // (_pd().CELL_D + 0.0015)))
        * (_pd().CELL_D + 0.0015),
        expected=0.6102, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_P45B_AS_BUILT",
        category="Fischer 26E / sizing",
        title="The P45B in install's built module",
        claim="16.2 Wh / 70 g x 0.8706 x 0.85 = 171.3 Wh/kg usable: install's lighter module "
              "overhead lifts the fallback 6% above the encyclopedia's 161.5, and the design "
              "mission closes on it only at 2.1x the baseline mass (E26_P45B_1P5H_OVER_2X)",
        formula="(Ah V / m) f_cell,built DoD",
        source="Molicel datasheet; install's cell fraction live",
        citation_pages=["pages_fischer26e_pd.md §3", "pages_fischer26e_install.md"],
        calc=lambda: _pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"] / _pd().FALLBACK_CELL["mass"]
        * _pd().PACK_CELL_FRAC * _pd().DOD_USABLE,
        expected=171.26, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_PAYLOAD_SET",
        category="Fischer 26E / sizing",
        title="The canonical payload set",
        claim="6.58 kg: N6 cooled gimbal 3.975 + Starlink 1.10 + 2 mast gimbals 1.20 + dome 0.30 "
              "(v1's 3.00 kg turret class gave 5.60)",
        formula="sum of the spec-card items",
        source="pd payload definitions",
        citation_pages=["pages_fischer26e_pd.md §1"],
        calc=lambda: _pd().GIMBAL_MASS + _pd().STARLINK_MASS + _pd().MAST_GIMBAL_N * _pd().MAST_GIMBAL_MASS
        + _pd().DOME_MAST_MASS,
        expected=6.575, tolerance=0.01, unit="kg",
    ),
    Claim(
        id="E26_FALLBACK_STATION_HOURS",
        category="Fischer 26E / sizing",
        title="R-PD-CELL: the P45B in the same bay gives 19 minutes",
        claim="A 12S15P P45B pack at the same mass holds 0.34 h on station against the 1.5 h "
              "requirement (pd.T_ONSTATION_FALLBACK 0.337): the 1.80 kWh climb eats 80% of it",
        formula="t = (E_fb/1.1 - E_climb - E_desc) / P_cruise",
        source="energy balance here; fallback pack and climb energy read live",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: _e26_station_hours(_pd().MISSION["E_climb"], _e26_cruise()["P_el"],
                                        E_usable=_pd().PACK_FALLBACK["E_usable"]),
        expected=0.3368, tolerance=0.02, unit="h",
    ),

    Claim(
        id="E26_ONSTATION_L1",
        category="Fischer 26E / sizing",
        title="The frozen aircraft holds the 1.575 h design point on layer 1's chain",
        claim="(4,230 Wh / 1.1 - 1,800 Wh climb - 29 Wh glide-down) / 1,258 W = 1.6021 h: the pack "
              "holds the 1.575 h design point it is sized for (pd.T_ONSTATION_DESIGN, the "
              "requirement x 1.05) with 0.027 h (98 s) to spare, and beats the 1.5 h requirement "
              "(pd.T_ONSTATION_REQ, clear air, ISA day) by 0.102 h (6.1 min). pd.T_ONSTATION_AVAIL "
              "1.6022 agrees. Rev 2 froze at zero margin: 1.5002 h, 1 s over the requirement",
        formula="t = (E_us/(1 + reserve) - E_climb - E_desc) / P_cruise",
        source="energy balance and cruise point here (cruise on prop's cited drive, A-48); layer 1's "
               "climb integrator (live)",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: _e26_station_hours(_pd().MISSION["E_climb"], _e26_cruise()["P_el"]),
        expected=1.6021, tolerance=0.005, unit="h",
    ),

    # ───────────────────────────────────────── propulsion
    Claim(
        id="E26_CRUISE_DRAG",
        category="Fischer 26E / propulsion",
        title="Cruise drag — the thrust prop's BEMT trims to",
        claim="D = 40.53 N at 20.05 m/s TAS, 3,700 m, 61.57 kg",
        formula="D = q S (CD0 + k CL^2)",
        source="layer-1 polar at the independent cruise point",
        citation_pages=["pages_fischer26e_pd.md §8", "pages_fischer26e_prop.md"],
        calc=lambda: _e26_cruise()["D"],
        expected=40.526, tolerance=0.15, unit="N",
    ),
    Claim(
        id="E26_CRUISE_LD",
        category="Fischer 26E / propulsion",
        title="Cruise lift-to-drag",
        claim="L/D = 14.90 at the cruise point (pd.LD_CRUISE 14.90)",
        formula="CL / (CD0 + k CL^2)",
        source="layer-1 polar",
        citation_pages=["pages_fischer26e_pd.md §9"],
        calc=lambda: _e26_cruise()["LD"],
        expected=14.900, tolerance=0.05,
    ),
    Claim(
        id="E26_LD_MAX",
        category="Fischer 26E / propulsion",
        title="Maximum L/D",
        claim="L/D max = 14.90 at CL 0.798; the 1.3 Vs cap (CL 0.799) flies within 0.01% of it",
        formula="(L/D)max = 1 / (2 sqrt(CD0 k))",
        source="parabolic polar",
        citation_pages=["pages_fischer26e_pd.md §5", "pages_fischer26e_fcs.md"],
        calc=lambda: 1.0 / (2.0 * math.sqrt(_e26_cruise()["cd0"] * _e26_cruise()["k"])),
        expected=14.900, tolerance=0.04,
    ),
    Claim(
        id="E26_MAST_DRAG_SHARE",
        category="Fischer 26E / propulsion",
        title="The mast gimbals are a fifth of CD0",
        claim="Two mast gimbals with six bare 12 mm masts are 20% of the cruise CD0 (R-PD-MAST; 25%"
              " on v1's smaller wing: the masts do not scale with S)",
        formula="dCD = 2 (0.25 pi r_pod^2 + 1.0 x 3 L d) / S ; / CD0",
        source="Hoerner cylinder Cd 1.0; pod Cd 0.25 (ASSUMED in layer 1)",
        citation_pages=["pages_fischer26e_pd.md §5", "pages_fischer26e_isr.md"],
        calc=lambda: _pd().MAST_GIMBAL_N * (_pd().CD_MAST_POD * math.pi * (_pd().MAST_GIMBAL_D / 2) ** 2
                                            + _pd().CD_MAST * 3 * _pd().MAST_L * _pd().MAST_D)
        / _pd().S_REF / _e26_cruise()["cd0"],
        expected=0.1975, tolerance=0.004,
    ),
    Claim(
        id="E26_CRUISE_POWER_L1",
        category="Fischer 26E / propulsion",
        title="Cruise electrical power (layer-1 chain)",
        claim="1,258 W at the pack: 1,019 W shaft / (0.923 motor x 0.980 ESC) = 1,126 W propulsive "
              "+ 132 W hotel (pd.P_CRUISE_W 1,258). Rev 3 (A-48): cruise flies prop's cited drive; "
              "rev 2's U11 motor model gave 1,328 W",
        formula="P = D V / (eta_prop eta_motor eta_ESC) + hotel",
        source="independent cruise point; prop's cited drive efficiencies (pd.ETA_M_CRUISE_CITED, "
               "pd.ETA_ESC_CRUISE_CITED) as inputs",
        citation_pages=["pages_fischer26e_pd.md §8", "pages_fischer26e_pd.md §9"],
        calc=lambda: _e26_cruise()["P_el"],
        expected=1258.4, tolerance=3.0, unit="W",
    ),
    Claim(
        id="E26_MOTOR_ETA_CRUISE_L1",
        category="Fischer 26E / propulsion",
        title="U11 motor-model efficiency at the cruise point (now layer 1's climb model)",
        claim="eta_motor = 0.885 at 59.7 A on the U11-class KV/Rm/I0 constants at the cruise "
              "shaft power, near the 60 A torque limit. That model is now layer 1's CLIMB model "
              "only: since rev 3 cruise flies prop's 0.923 x 0.980 (A-48). On the U11 figure "
              "cruise would draw 1,324 W, 61 W above the cited drive",
        formula="eta = P / ((omega kt + I Rm) I)",
        source="KV/Rm/I0 model, this file (returned beside the cited-drive P_el)",
        citation_pages=["pages_fischer26e_pd.md §8"],
        calc=lambda: _e26_cruise()["eta_m"],
        expected=0.8848, tolerance=0.003,
    ),
    Claim(
        id="E26_MOTOR_TORQUE_LIMIT",
        category="Fischer 26E / propulsion",
        title="A 60 A rating is a torque limit",
        claim="60 A x kt = 4.77 N m on KV 120 (prop: 'a 60 A rating is a torque limit (4.77 Nm)')",
        formula="T = I 60/(2 pi KV)",
        source="brushless DC: kt = 1/Kv in SI",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: _pd().MOTOR_I_MAX * 60.0 / (2 * math.pi * _pd().MOTOR_KV),
        expected=4.775, tolerance=0.01, unit="N m",
    ),
    Claim(
        id="E26_PROP_ADVANCE_RATIO",
        category="Fischer 26E / propulsion",
        title="Cruise advance ratio of the adopted 32x25.6 prop",
        claim="J = 0.694 at 2,133 rpm and 20.05 m/s on the 32 in prop, below the 0.8 pitch ratio, "
              "so the blade is loaded (prop publishes J 0.694)",
        formula="J = V / (n D)",
        source="prop's equilibrium rpm (quoted) on the live cruise speed",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: _e26_cruise()["V"] / (2132.6763 / 60.0 * 32 * 0.0254),
        expected=0.6939, tolerance=0.003,
        snapshot_of="fischer26e_prop.RPM_CRUISE (2,132.68 rpm, rev 3), fischer26e_prop.PROP_D (32 in)",
    ),
    Claim(
        id="E26_PROP_ETA_BEMT",
        category="Fischer 26E / propulsion",
        title="BEMT cruise efficiency from shaft power and live drag",
        claim="eta_prop = 0.798 from prop's 1,018.4 W shaft on the live 40.53 N x 20.05 m/s; "
              "pd.ETA_PROP_CRUISE carries 0.7976: converged to 0.02%",
        formula="eta = D V / P_shaft",
        source="prop's shaft power at cruise (quoted); drag and speed live",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: _e26_cruise()["D"] * _e26_cruise()["V"] / 1018.3646,
        expected=0.7978, tolerance=0.005,
        snapshot_of="fischer26e_prop.P_SHAFT_CRUISE_W (1,018.36 W, rev 3)",
    ),
    Claim(
        id="E26_PROP_FROUDE_BOUND",
        category="Fischer 26E / propulsion",
        title="BEMT efficiency is below the Froude ideal",
        claim="The ideal (actuator-disc) efficiency at the cruise disc loading of the 32 in prop is"
              " 0.906; the BEMT 0.798 is 88% of it",
        formula="eta_i = 2 / (1 + sqrt(1 + T/(q A)))",
        source="Froude momentum theory; 32 in disc quoted from prop",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: 2.0 / (1.0 + math.sqrt(1.0 + _e26_cruise()["D"] / (_e26_cruise()["q"] * math.pi
                                                                        * (32 * 0.0254 / 2) ** 2))),
        expected=0.9057, tolerance=0.004,
        snapshot_of="fischer26e_prop.PROP_D (32 in adopted)",
    ),
    Claim(
        id="E26_PROP_ELECTRIC_CHAIN",
        category="Fischer 26E / propulsion",
        title="Cruise electrical power through prop's efficiencies",
        claim="1,258 W = 1,018.4 W shaft / (0.923 motor x 0.980 ESC) + 132.2 W hotel (prop "
              "publishes 1,258.2 W). Since rev 3 layer 1 flies the same cited drive (A-48) and "
              "lands 0.2 W above it on its own shaft power (rev 2: 62 W above, on the U11 model)",
        formula="P_el = P_sh / (eta_m eta_esc) + hotel",
        source="prop's motor and ESC efficiencies (quoted); hotel live",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: 1018.3646 / (0.922573 * 0.980361) + _pd().HOTEL_W,
        expected=1258.15, tolerance=1.0, unit="W",
        snapshot_of="fischer26e_prop.P_SHAFT_CRUISE_W, ETA_MOTOR_CRUISE, ETA_ESC_CRUISE (rev 3)",
    ),
    Claim(
        id="E26_PROP_TIP_SPEED",
        category="Fischer 26E / propulsion",
        title="Helical tip speed and Mach at cruise",
        claim="Helical tip speed 93.0 m/s = sqrt((pi D n)^2 + V^2) on the 32 in prop at 2,133 rpm; "
              "tip Mach 0.285 (prop publishes 0.285)",
        formula="M_tip = sqrt((pi D n)^2 + V^2) / sqrt(gamma R T)",
        source="kinematics; rpm quoted from prop",
        citation_pages=["pages_fischer26e_prop.md", "pages_fischer26e_sig.md §3"],
        calc=lambda: math.hypot(math.pi * 32 * 0.0254 * 2132.6763 / 60.0, _e26_cruise()["V"])
        / _speed_of_sound(_isa(_pd().CRUISE_ALT)[1]),
        expected=0.2853, tolerance=0.002,
        snapshot_of="fischer26e_prop.RPM_CRUISE (2,132.68 rpm, rev 3), PROP_D (32 in)",
    ),
    Claim(
        id="E26_PROP_BPF",
        category="Fischer 26E / propulsion",
        title="Blade-passing frequency at cruise",
        claim="BPF = 71.1 Hz for 2 blades at 2,133 rpm (sig.BPF_HZ 71.09); rotational tip speed "
              "90.8 m/s",
        formula="BPF = B n",
        source="kinematics; rpm quoted from prop",
        citation_pages=["pages_fischer26e_sig.md §3"],
        calc=lambda: 2 * 2132.6763 / 60.0,
        expected=71.089, tolerance=0.05, unit="Hz",
        snapshot_of="fischer26e_prop.RPM_CRUISE (2,132.68 rpm, rev 3) — also sig.BPF_HZ",
    ),
    Claim(
        id="E26_PROP_STATIC_FOM",
        category="Fischer 26E / propulsion",
        title="Static figure of merit as a power ratio",
        claim="FoM = C_T^1.5 / (C_P sqrt(pi/2)) = 0.674 from prop's static C_T 0.1648 and C_P "
              "0.0792, equal to prop's thrust-ratio FoM 0.769 raised to 1.5",
        formula="FoM = CT^1.5 / (CP sqrt(pi/2))  (n, D coefficients)",
        source="momentum theory; prop's static coefficients (quoted)",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: 0.1648166 ** 1.5 / (0.07918231 * math.sqrt(math.pi / 2)),
        expected=0.6742, tolerance=0.004,
        snapshot_of="fischer26e_prop.STATIC_SL CT/CP, FOM_STATIC_BEMT",
    ),
    Claim(
        id="E26_PROP_STATIC_TW",
        category="Fischer 26E / propulsion",
        title="Static thrust-to-weight",
        claim="154.9 N static at sea level (32 in, 1.32x motor) is T/W 0.256 at 61.57 kg",
        formula="T / (m g)",
        source="prop's BEMT static thrust (quoted), MTOW live",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: 154.8599 / (_pd().MTOW * G_STD),
        expected=0.2565, tolerance=0.002,
        snapshot_of="fischer26e_prop.T_STATIC_SL_N (154.86 N, rev 3)",
    ),
    Claim(
        id="E26_PROP_ONSTATION_FULL_CHAIN",
        category="Fischer 26E / propulsion",
        title="On-station time on prop's full chain (the mass FINDING is closed)",
        claim="1.605 h on prop's own chain (BEMT climb 1,797 Wh, cruise 1,258.2 W with its 1.32x "
              "motor at eta 0.923 and ESC 0.980) against the 1.5 h requirement and the 1.575 h "
              "design point. The rev-2 FINDING against fischer26e_mass (its full chain kept layer "
              "1's U11 motor and understated prop's chain by about 0.07 h) is CLOSED in rev 3: mass"
              " flies prop's motor/ESC losses and rejects the U11 chain (A-48)",
        formula="t = (E_us/1.1 - E_climb,BEMT - E_desc) / P_el,BEMT",
        source="energy balance here; prop's climb energy and cruise power (quoted)",
        citation_pages=["pages_fischer26e_prop.md"],
        calc=lambda: _e26_station_hours(1797.3436, 1258.1539),
        expected=1.6046, tolerance=0.01, unit="h",
        snapshot_of="fischer26e_prop.E_CLIMB_BEMT_WH (1,797.3 Wh), P_EL_CRUISE_W (1,258.2 W), rev 3",
    ),

    # ───────────────────────────────────────── loads
    Claim(
        id="E26_V_CMAX",
        category="Fischer 26E / loads",
        title="Maximum operating speed",
        claim="V_Cmax = 1.30 V_C = 21.65 m/s EAS",
        formula="V_Cmax = 1.3 V_C",
        source="layer 2 decision (ASSUMED factor)",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_speeds()["VCmax"],
        expected=21.649, tolerance=0.04, unit="m/s",
    ),
    Claim(
        id="E26_V_D",
        category="Fischer 26E / loads",
        title="Design dive speed",
        claim="V_D = V_Cmax / 0.9 = 24.05 m/s EAS",
        formula="V_D = V_Cmax / 0.9",
        source="USAR.335(b) minimum",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_speeds()["VD"],
        expected=24.055, tolerance=0.04, unit="m/s",
    ),
    Claim(
        id="E26_V_A",
        category="Fischer 26E / loads",
        title="Manoeuvre speed exceeds cruise",
        claim="V_A = V_S1 sqrt(3.8) = 24.97 m/s EAS, above V_D itself",
        formula="V_A = Vs sqrt(n_man)",
        source="V-n construction",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_speeds()["VA"],
        expected=24.972, tolerance=0.04, unit="m/s",
    ),
    Claim(
        id="E26_AERO_LIMIT_AT_VC",
        category="Fischer 26E / loads",
        title="The wing can pull only 1.69 g at V_C",
        claim="n_max at V_C = (V_C / V_S1)^2 = 1.69 g",
        formula="n = (V/Vs)^2",
        source="lift limit",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: (_e26_speeds()["VC"] / _e26_speeds()["VS1"]) ** 2,
        expected=1.690, tolerance=0.01, unit="g",
    ),
    Claim(
        id="E26_GUST_MASS_RATIO",
        category="Fischer 26E / loads",
        title="Gust mass ratio and alleviation factor",
        claim="mu_g = 6.89 so K_g = 0.497 (sd publishes the same)",
        formula="mu = 2 (W/S) / (rho0 c a g)",
        source="Pratt-Walker, CS-VLA 341",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_gust(1.0, 1.0)[3],
        expected=6.886, tolerance=0.03,
    ),
    Claim(
        id="E26_GUST_N_VCMAX",
        category="Fischer 26E / loads",
        title="Limit load factor: gust at V_Cmax governs",
        claim="n = +4.53 g from a 15.24 m/s gust at V_Cmax — above the 3.8 g manoeuvre floor "
              "(sd.N_LIMIT_POS 4.53)",
        formula="n = 1 + rho0 V a K_g U_de / (2 W/S)",
        source="Pratt-Walker, CS-VLA 341",
        citation_pages=["pages_fischer26e_sd.md §1", "all layer-3 pages"],
        calc=lambda: _e26_gust(_e26_speeds()["VCmax"], _sd().UDE_VC)[0],
        expected=4.534, tolerance=0.03, unit="g",
    ),
    Claim(
        id="E26_GUST_N_VC",
        category="Fischer 26E / loads",
        title="Gust at V_C",
        claim="n = +3.72 g at V_C",
        formula="Pratt-Walker",
        source="CS-VLA 341",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_gust(_e26_speeds()["VC"], _sd().UDE_VC)[0],
        expected=3.719, tolerance=0.02, unit="g",
    ),
    Claim(
        id="E26_GUST_N_VD",
        category="Fischer 26E / loads",
        title="Gust at V_D (half gust)",
        claim="n = +2.96 g at V_D on 7.62 m/s",
        formula="Pratt-Walker",
        source="CS-VLA 341",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: _e26_gust(_e26_speeds()["VD"], _sd().UDE_VD)[0],
        expected=2.964, tolerance=0.02, unit="g",
    ),
    Claim(
        id="E26_N_NEG_ATTAINABLE",
        category="Fischer 26E / loads",
        title="Negative limit is what the wing can pull",
        claim="n_neg = -2.28 g: the gust asks -2.53, the inverted wing (0.8 CLmax) delivers -2.28 "
              "(a ratio of speeds, so it does not move with mass)",
        formula="n = -(V_Cmax / Vs,neg)^2",
        source="V-n construction",
        citation_pages=["pages_fischer26e_sd.md §1"],
        calc=lambda: -(_e26_speeds()["VCmax"] / _e26_stall(cl=0.8 * _pd().CLMAX_3D)) ** 2,
        expected=-2.285, tolerance=0.02, unit="g",
    ),
    Claim(
        id="E26_ROOT_SHEAR_LIMIT",
        category="Fischer 26E / loads",
        title="Root shear at limit, closed form",
        claim="1,005 N per semi-span at +4.54 g, wing relief (15.25 kg) and mast gimbal included "
              "(sd publishes 1,005.1 N)",
        formula="V = n g (m - m_wing)/2 - n g m_mast",
        source="free-body on the semi-span",
        citation_pages=["pages_fischer26e_sd.md §2"],
        calc=lambda: _e26_schrenk_root()[0],
        expected=1005.1, tolerance=4.0, unit="N",
    ),
    Claim(
        id="E26_ROOT_MOMENT_SCHRENK",
        category="Fischer 26E / loads",
        title="Root bending moment: closed-form Schrenk vs layer 2's 201-station integration",
        claim="The closed-form Schrenk centroid gives a root moment within 1% of layer 2's "
              "discrete integration (ratio 0.991)",
        formula="M = n g (m - m_w)/2 (y_trap + y_ell)/2 - n g m_mast y_mast",
        source="Schrenk (NACA TM 948), centroids closed form",
        citation_pages=["pages_fischer26e_sd.md §2"],
        calc=lambda: _e26_schrenk_root()[1] / _sd().spanwise_loads(_sd().N_LIMIT_POS)[3][0],
        expected=0.991, tolerance=0.004,
    ),
    Claim(
        id="E26_ROOT_MOMENT_LIMIT",
        category="Fischer 26E / loads",
        title="Root bending moment at limit",
        claim="layer 2 publishes 1,480.9 N m at limit; the closed form gives 1,467.3 N m (0.9% "
              "below the 201-station integration)",
        formula="Schrenk centroid, closed form",
        source="this file",
        citation_pages=["pages_fischer26e_sd.md §2"],
        calc=lambda: _e26_schrenk_root()[1],
        expected=1480.9, tolerance=16.0, unit="N m",
    ),
    Claim(
        id="E26_CAP_STRESS_ULT",
        category="Fischer 26E / loads",
        title="Cap stress at ultimate (stiffness-driven cap)",
        claim="192 MPa at ultimate on the 111.5 mm^2 stiffness-driven cap, against 340 MPa: MS "
              "+0.77",
        formula="sigma = M_ult / (A_cap h)",
        source="two-cap beam; closed-form moment, cap area from sd.spar_size()",
        citation_pages=["pages_fischer26e_sd.md §3", "pages_fischer26e_flutter.md"],
        calc=lambda: _e26_schrenk_root(n=_e26_n_limit() * _sd().SF_ULT)[1]
        / (_e26_spar()["A_cap"] * 0.86 * _pd().TC_WING * _pd().C_ROOT) / 1e6,
        expected=192.0, tolerance=3.0, unit="MPa",
    ),
    Claim(
        id="E26_PACK_CRASH_LOAD",
        category="Fischer 26E / loads",
        title="Pack retention: the largest load in the aircraft",
        claim="9 g forward on the 15.38 kg pack x 1.5 = 2.04 kN ultimate",
        formula="F = 9 g m_pack 1.5",
        source="USAR.561(b) emergency landing",
        citation_pages=["pages_fischer26e_sd.md §4", "pages_fischer26e_install.md"],
        calc=lambda: _sd().N_CRASH_FWD * G_STD * _pd().PACK["m_pack"] * _sd().SF_ULT / 1000.0,
        expected=2.0365, tolerance=0.01, unit="kN",
    ),
    Claim(
        id="E26_SHOE_LOAD",
        category="Fischer 26E / loads",
        title="Catapult-shoe ultimate load on the corner peak",
        claim="5.89 g peak at the 1,500 m ISA+35 corner (exit 17.55 m/s on the 3.00 m stroke, plus "
              "sin 10 deg rail elevation, x peak/mean 1.0883) x 61.57 kg x g x 1.5 = 5.33 kN "
              "ultimate (sd.P_SHOE_ULT 5.33 kN: rev 3 sizes the shoe on the corner peak, A-28; the "
              "sea-level mean 4.02 g would give 3.64 kN)",
        formula="F = n_peak g m 1.5, n_peak = (V_exit^2 / (2 s g) + sin theta_rail) (peak/mean)",
        source="rail kinematics on pd.CAT_STROKE at the corner density, this file's ISA and lift "
               "equation (v1 used the build page's 2.5 m rail; rev 2 the sea-level mean)",
        citation_pages=["pages_fischer26e_sd.md §4", "pages_fischer26e_install.md"],
        calc=lambda: ((_e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2
                       / (2.0 * _pd().CAT_STROKE * G_STD) + math.sin(math.radians(_pd().CAT_RAIL_ELEV_DEG)))
                      * _pd().CAT_PEAK_TO_MEAN * G_STD * _pd().MTOW * _sd().SF_ULT / 1000.0),
        expected=5.3306, tolerance=0.01, unit="kN",
    ),
    Claim(
        id="E26_PACK_LAUNCH_LOAD",
        category="Fischer 26E / loads",
        title="Every launch loads the pack retention",
        claim="5.89 g corner peak on the 15.39 kg pack = 889 N on the pack retention (sd, rev 3); "
              "the sea-level launch on the 3.00 m stroke gives 606 N at its 4.02 g mean, every "
              "sortie",
        formula="F = n_peak g m_pack",
        source="rail kinematics on pd.CAT_STROKE at the hot-and-high corner, as E26_SHOE_LOAD",
        citation_pages=["pages_fischer26e_sd.md §4"],
        calc=lambda: ((_e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2
                       / (2.0 * _pd().CAT_STROKE * G_STD) + math.sin(math.radians(_pd().CAT_RAIL_ELEV_DEG)))
                      * _pd().CAT_PEAK_TO_MEAN * G_STD * _pd().PACK["m_pack"]),
        expected=888.5, tolerance=3.0, unit="N",
    ),
    Claim(
        id="E26_TAIL_LOAD_ULT",
        category="Fischer 26E / loads",
        title="Horizontal-tail ultimate load",
        claim="764 N ultimate: gust + trim at V_Cmax, x1.5 (sd publishes 764 N)",
        formula="1.5 (q S_ht a_t (U/V) eta + (n-1) m g c 0.15 / l_t)",
        source="tail gust increment at V_Cmax",
        citation_pages=["pages_fischer26e_sd.md §4"],
        calc=lambda: _e26_tail_load_ult(),
        expected=764.43, tolerance=4.0, unit="N",
    ),
    Claim(
        id="E26_BOOM_F1_BARE",
        category="Fischer 26E / loads",
        title="Bare boom first bending (the 21.8 Hz flutter says is not the tail mode)",
        claim="50 mm x 1.25 mm carbon tube, 1.94 m cantilever: f1 = 22.0 Hz (sd publishes 22.0)",
        formula="f1 = (1.875^2 / 2 pi) sqrt(EI / (m' L^4))",
        source="Euler-Bernoulli cantilever; wall solved here for 400 MPa",
        citation_pages=["pages_fischer26e_sd.md §4", "pages_fischer26e_flutter.md"],
        calc=lambda: _e26_boom()["f1"],
        expected=22.04, tolerance=0.3, unit="Hz",
    ),

    # ───────────────────────────────────────── aeroelasticity
    Claim(
        id="E26_FLUTTER_TAIL_MARGIN",
        category="Fischer 26E / aeroelasticity",
        title="Tail-on-booms flutter clears 1.2 V_D by a factor of two",
        claim="58.28 m/s EAS against 1.2 V_D = 28.87 m/s: met by 102% on lam's CLT boom shear "
              "modulus (v1: 10.8% on an assumed 5 GPa)",
        formula="V_flutter / (1.2 V_D)",
        source="flutter's V_FLUT_TAIL (quoted); V_D live",
        citation_pages=["pages_fischer26e_flutter.md"],
        calc=lambda: 58.28221 / (1.2 * _e26_speeds()["VD"]),
        expected=2.0191, tolerance=0.006,
        snapshot_of="fischer26e_flutter.V_FLUT_TAIL (58.28 m/s EAS, rev 3)",
    ),
    Claim(
        id="E26_FLUTTER_WING_MARGIN",
        category="Fischer 26E / aeroelasticity",
        title="The wing is nowhere near flutter",
        claim="Wing coalescence at 211 m/s EAS = 8.8 V_D",
        formula="V_flutter,wing / V_D",
        source="flutter's V_FLUT_WING (quoted); V_D live",
        citation_pages=["pages_fischer26e_flutter.md"],
        calc=lambda: 210.6036 / _e26_speeds()["VD"],
        expected=8.755, tolerance=0.05,
        snapshot_of="fischer26e_flutter.V_FLUT_WING (210.6 m/s EAS, rev 3)",
    ),
    Claim(
        id="E26_TAIL_HEAVE_RAYLEIGH",
        category="Fischer 26E / aeroelasticity",
        title="Tail heave on the booms: single-DOF Rayleigh bound",
        claim="Half the 4.96 kg tail group on each boom tip, k = 3EI/L^3 of the 1.25 mm tube "
              "rebuilt here, gives 5.01 Hz; flutter publishes 5.39 Hz (ratio 1.074): the boom "
              "carrying the tail bends near 5 Hz, not at the bare tube's 22.0",
        formula="f = (1/2 pi) sqrt(k / (M_tip + 0.236 m' L))",
        source="Rayleigh, cantilever with tip mass; tail-group mass quoted from flutter",
        citation_pages=["pages_fischer26e_flutter.md"],
        calc=lambda: 5.385631 / (math.sqrt(_e26_boom()["k_tip"]
                                           / (4.956467 / 2.0 + 0.2357 * _e26_boom()["m_per_l"] * _e26_boom()["L"]))
                                 / (2 * math.pi)),
        expected=1.0745, tolerance=0.012,
        snapshot_of="fischer26e_flutter.F_TAIL_HEAVE (5.386 Hz), M_TAIL_GROUP (4.956 kg), rev 3",
    ),
    Claim(
        id="E26_WING_F1_EULER_BERNOULLI",
        category="Fischer 26E / aeroelasticity",
        title="Wing first bending inside a uniform-beam Euler-Bernoulli band",
        claim="A uniform cantilever with layer 2's root-cap EI and flutter's 15.25 kg wing spread "
              "evenly gives 7.90 Hz, an upper bound for a tapered wing carrying a 0.6 kg mast "
              "gimbal; flutter's 6.96 Hz is 0.88 of it",
        formula="f1 = (1.875^2 / 2 pi) sqrt(E I_root / (m' L^4)),  m' = m_wing / b",
        source="Euler-Bernoulli; I_root from sd.spar_size(); wing mass quoted from flutter",
        citation_pages=["pages_fischer26e_flutter.md", "pages_fischer26e_fcs.md"],
        calc=lambda: 6.960578 / ((1.875 ** 2 / (2 * math.pi))
                                 * math.sqrt(_sd().E_UD * _e26_spar()["I"]
                                             / (15.248964 / _pd().B_SPAN * (_pd().B_SPAN / 2) ** 4))),
        expected=0.8807, tolerance=0.012,
        snapshot_of="fischer26e_flutter.F1_BEND (6.961 Hz), M_WING_TOTAL (15.249 kg), rev 3",
    ),
    Claim(
        id="E26_TAIL_FLUTTER_G_REQ",
        category="Fischer 26E / aeroelasticity",
        title="Boom-tube shear modulus: twice the requirement",
        claim="flutter closes 1.2 V_D at G >= 3.86 GPa and now carries lam's CLT 7.58 GPa: 1.96x "
              "(v1: 9% margin on an ASSUMED 5 GPa); R-LAM-10 still has to measure it",
        formula="G_assumed / G_required",
        source="flutter's G_TUBE and G_TUBE_CLOSE (quoted)",
        citation_pages=["pages_fischer26e_flutter.md", "pages_fischer26e_lam.md"],
        calc=lambda: 7.576568e9 / 3.857437e9,
        expected=1.9642, tolerance=0.005,
        snapshot_of="fischer26e_flutter.G_TUBE (7.577 GPa, lam.G_TUBE_LAM), G_TUBE_CLOSE (3.857 GPa, rev 3)",
    ),

    # ───────────────────────────────────────── stability
    Claim(
        id="E26_DOWNWASH_GRADIENT",
        category="Fischer 26E / stability",
        title="Handbook downwash gradient",
        claim="d eps/d alpha = 2 a_w/(pi AR) = 0.305",
        formula="d eps/d alpha = 2 a_w / (pi AR)",
        source="lifting-line handbook",
        citation_pages=["pages_fischer26e_pd.md §6", "pages_fischer26e_sd.md §5"],
        calc=lambda: 2 * _e26_lift_slope() / (math.pi * _pd().AR),
        expected=0.3046, tolerance=0.002,
    ),
    Claim(
        id="E26_WING_LIFT_SLOPE",
        category="Fischer 26E / stability",
        title="Wing lift-curve slope",
        claim="a_w = 4.784 /rad on AR 10 from the SD7062's 5.9 /rad",
        formula="a = a0 AR / (AR + 2 (AR + 4)/(AR + 2))",
        source="Helmbold-type finite-wing correction",
        citation_pages=["pages_fischer26e_pd.md §6"],
        calc=lambda: _e26_lift_slope(),
        expected=4.784, tolerance=0.005, unit="1/rad",
    ),
    Claim(
        id="E26_NEUTRAL_POINT",
        category="Fischer 26E / stability",
        title="Stick-fixed neutral point",
        claim="x_np = 42.62% MAC (sd publishes 42.62%)",
        formula="x_np = 0.25 - pod + eta Vh (a_t/a_w)(1 - d eps/d alpha)",
        source="handbook, rebuilt here",
        citation_pages=["pages_fischer26e_pd.md §6", "pages_fischer26e_mass.md §4"],
        calc=lambda: _e26_neutral_point(),
        expected=0.42622, tolerance=0.001, unit="MAC",
    ),
    Claim(
        id="E26_CG_FULL_SET",
        category="Fischer 26E / stability",
        title="Full-set CG",
        claim="24.33% MAC on the full payload set, pack at pd.X_PACK_C 0.545 m and wing root at "
              "1.300 m (R-PD-CG; rev 3 carries the recovery row at loft's canopy/airbag split, "
              "A-51)",
        formula="x_cg = sum(m x) / sum(m)",
        source="pd MASS_ITEMS summed here",
        citation_pages=["pages_fischer26e_mass.md §4"],
        calc=lambda: (_e26_mass_sum()[1] - _pd().X_MAC_LE) / _pd().MAC,
        expected=0.24333, tolerance=0.001, unit="MAC",
    ),
    Claim(
        id="E26_STATIC_MARGIN_AFT",
        category="Fischer 26E / stability",
        title="Aft static margin on the most-aft fit",
        claim="7.08% MAC on the salvage-gimbal, no-Starlink, masts-off fit against a 5% gate — "
              "the gate plus pd's 2% design margin, solved by the wing and pack stations",
        formula="SM = x_np - max(x_cg over six fits)",
        source="weight and balance summed here, neutral point rebuilt here",
        citation_pages=["pages_fischer26e_mass.md §4"],
        calc=lambda: _e26_neutral_point() - _e26_cg_aft(),
        expected=0.07077, tolerance=0.0015, unit="MAC",
    ),
    Claim(
        id="E26_CAP_CRUISE",
        category="Fischer 26E / stability",
        title="Control anticipation parameter inside Level 1",
        claim="CAP = w_sp^2 / (n/alpha) = 1.85, inside the 0.28-3.6 Level 1 band (v1: 4.48, above "
              "it): the heavier, longer aircraft is slower in pitch",
        formula="CAP = w_sp^2 / (CL_alpha q S / (m g))",
        source="MIL-F-8785C; dyn's w_sp and CL_alpha (quoted), q and m live",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: 3.435015 ** 2 / (5.095182 * _e26_cruise()["q"] * _pd().S_REF / (_pd().MTOW * G_STD)),
        expected=1.8499, tolerance=0.03,
        snapshot_of="fischer26e_dyn.SP_WN (3.435 rad/s), CL_ALPHA (5.095 /rad), rev 3",
    ),
    Claim(
        id="E26_SHORT_PERIOD_APPROX",
        category="Fischer 26E / stability",
        title="Short-period frequency from the two-degree-of-freedom approximation",
        claim="w_sp^2 = -M_alpha + M_q Z_alpha/V from dyn's derivatives gives 3.42 rad/s; dyn's "
              "full model publishes 3.44 (ratio 1.004)",
        formula="w^2 = -Cm_a q S c / Iyy + (Cm_q q S c^2/(2 V Iyy)) (CL_a q S/(m V))",
        source="short-period approximation (Etkin); derivatives and I_yy quoted from dyn",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: math.sqrt(0.876105 * _e26_cruise()["q"] * _pd().S_REF * _pd().MAC / 59.884645
                               + (8.905149 * _e26_cruise()["q"] * _pd().S_REF * _pd().MAC ** 2
                                  / (2 * _e26_cruise()["V"] * 59.884645))
                               * (5.095182 * _e26_cruise()["q"] * _pd().S_REF / (_pd().MTOW * _e26_cruise()["V"]))),
        expected=3.435, tolerance=0.08, unit="rad/s",
        snapshot_of="fischer26e_dyn.CM_ALPHA, CM_Q, CL_ALPHA, I_YY",
    ),
    Claim(
        id="E26_LANCHESTER_PERIOD",
        category="Fischer 26E / stability",
        title="Lanchester phugoid period at cruise",
        claim="T = 2 pi V / (sqrt(2) g) = 9.08 s at 20.05 m/s",
        formula="T_ph = pi sqrt(2) V / g",
        source="Lanchester's phugoid",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: 2 * math.pi * _e26_cruise()["V"] / (math.sqrt(2) * G_STD),
        expected=9.082, tolerance=0.03, unit="s",
    ),
    Claim(
        id="E26_PHUGOID_VS_LANCHESTER",
        category="Fischer 26E / stability",
        title="dyn's phugoid is 19% slower than Lanchester",
        claim="dyn's w_ph 0.552 rad/s is 0.80 of Lanchester's sqrt(2) g/V: the electric thrust-"
              "speed term (Cx_u -3) lowers it",
        formula="w_ph / (sqrt(2) g / V)",
        source="dyn's PH_WN (quoted), V live",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: 0.552290 / (math.sqrt(2) * G_STD / _e26_cruise()["V"]),
        expected=0.7983, tolerance=0.006,
        snapshot_of="fischer26e_dyn.PH_WN (0.552 rad/s, rev 3)",
    ),
    Claim(
        id="E26_DUTCH_ROLL_APPROX",
        category="Fischer 26E / stability",
        title="Dutch-roll frequency: weathercock approximation",
        claim="sqrt(Cn_beta q S b / I_zz) = 1.76 rad/s; dyn's full lateral model 1.98 (yaw damping "
              "and side force add the rest, ratio 1.129)",
        formula="w_dr ~ sqrt(Cn_b q S b / Izz)",
        source="dyn's Cn_beta and I_zz (quoted), q live",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: 1.984640 / math.sqrt(0.0708957 * _e26_cruise()["q"] * _pd().S_REF * _pd().B_SPAN / 115.666045),
        expected=1.1289, tolerance=0.012,
        snapshot_of="fischer26e_dyn.DR_WN, CN_BETA, I_ZZ",
    ),
    Claim(
        id="E26_ROLL_TAU",
        category="Fischer 26E / stability",
        title="Roll-mode time constant",
        claim="tau = -I_xx / L_p = 0.0997 s from dyn's Cl_p and I_xx; dyn's full model publishes "
              "0.1021 s (ratio 1.024: the I_xz product and the Cl_r coupling it omits)",
        formula="tau = -Ixx 2V / (Cl_p q S b^2)",
        source="single-DOF roll; dyn's Cl_p, I_xx (quoted), q live",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: 0.1021269 / (-57.400720 * 2 * _e26_cruise()["V"]
                                  / (-0.686297 * _e26_cruise()["q"] * _pd().S_REF * _pd().B_SPAN ** 2)),
        expected=1.0244, tolerance=0.008,
        snapshot_of="fischer26e_dyn.ROLL_TAU, CL_P, I_XX",
    ),
    Claim(
        id="E26_INERTIA_TRIANGLE",
        category="Fischer 26E / stability",
        title="Inertia tensor obeys the triangle inequality",
        claim="(I_xx + I_yy)/I_zz = 1.014 >= 1: the tensor is physical and the airframe is nearly "
              "planar (a flat plate gives exactly 1)",
        formula="(Ixx + Iyy) / Izz",
        source="rigid-body mechanics; dyn's tensor (quoted)",
        citation_pages=["pages_fischer26e_dyn.md"],
        calc=lambda: (57.400720 + 59.884645) / 115.666045,
        expected=1.0140, tolerance=0.004,
        snapshot_of="fischer26e_dyn.I_XX, I_YY, I_ZZ",
    ),
    Claim(
        id="E26_IXX_STRIP_ESTIMATE",
        category="Fischer 26E / stability",
        title="Roll inertia: dyn vs a three-item strip estimate",
        claim="Wing (15.25 kg) on its trapezoid, mast gimbals at 1.50 m and booms at the boom line "
              "give 54.7 kg m^2; dyn's full build-up is 57.40 (ratio 1.049)",
        formula="Ixx ~ m_w (b/2)^2 (1/3 - t/4)/(1 - t/2) + m_mast y^2 + m_tail (s/2)^2",
        source="mass items live; dyn's I_xx (quoted)",
        citation_pages=["pages_fischer26e_dyn.md", "pages_fischer26e_sys.md"],
        calc=lambda: 57.400720 / _e26_ixx_strip(),
        expected=1.0488, tolerance=0.012,
        snapshot_of="fischer26e_dyn.I_XX (57.40 kg m^2, rev 3)",
    ),
    Claim(
        id="E26_ROLL_HELIX",
        category="Fischer 26E / stability",
        title="Roll authority: helix angle",
        claim="pb/2V = 0.138 rad at 20 deg aileron against a 0.07 floor",
        formula="pb/2V = -Cl_da da / Cl_p",
        source="strip theory, rebuilt",
        citation_pages=["pages_fischer26e_sd.md §6"],
        calc=lambda: _e26_roll()[2],
        expected=0.1377, tolerance=0.002, unit="rad",
    ),
    Claim(
        id="E26_CROSSWIND_LIMIT",
        category="Fischer 26E / stability",
        title="Launch crosswind the fins hold (R-SD-XWIND, a FAILED requirement)",
        claim="3.48 m/s at rail exit against an 8 m/s requirement (sd publishes 3.5)",
        formula="V tan(Cn_dr dr_max / Cn_beta)",
        source="twin-fin yaw authority, rebuilt",
        citation_pages=["pages_fischer26e_sd.md §6", "pages_fischer26e_ops.md"],
        calc=lambda: _e26_crosswind_limit(),
        expected=3.4827, tolerance=0.03, unit="m/s",
    ),

    # ───────────────────────────────────────── recovery
    Claim(
        id="E26_CANOPY_AREA_L2",
        category="Fischer 26E / recovery",
        title="Canopy for 5 m/s at MTOW at the 1,500 m field",
        claim="S_o = 60.9 m^2 cross canopy, C_D 0.75, at 61.57 kg (sd publishes 60.87)",
        formula="S = 2 m g / (rho v^2 C_D)",
        source="steady descent",
        citation_pages=["pages_fischer26e_sd.md §8"],
        calc=lambda: _e26_canopy_area(),
        expected=60.873, tolerance=0.15, unit="m^2",
    ),
    Claim(
        id="E26_FULL_OPEN_SHOCK",
        category="Fischer 26E / recovery",
        title="A full-open deployment at V_D breaks the wing",
        claim="29.5 g on the infinite-mass bound against a 4.54 g wing: reefing required",
        formula="n = 1/2 rho0 V_D^2 S C_D C_x / (m g)",
        source="Knacke eq. 5-52",
        citation_pages=["pages_fischer26e_sd.md §8", "pages_fischer26e_rec.md"],
        calc=lambda: 0.5 * _isa(0.0)[0] * _e26_speeds()["VD"] ** 2 * _e26_canopy_area() * _sd().CD_CANOPY
        * _sd().CX_OPEN / (_pd().MTOW * G_STD),
        expected=29.476, tolerance=0.2, unit="g",
    ),
    Claim(
        id="E26_FULL_OPEN_SAFE_SPEED",
        category="Fischer 26E / recovery",
        title="Full-open deployment is only safe below the stall",
        claim="9.44 m/s EAS = 0.74 V_S1: no flyable full-open deployment exists (R-SD-REEF)",
        formula="V = sqrt(2 n m g / (rho0 S C_D C_x)) / V_S1",
        source="Knacke infinite-mass bound",
        citation_pages=["pages_fischer26e_sd.md §8"],
        calc=lambda: math.sqrt(2 * _e26_n_limit() * _pd().MTOW * G_STD
                               / (_isa(0.0)[0] * _e26_canopy_area() * _sd().CD_CANOPY * _sd().CX_OPEN))
        / _e26_stall(),
        expected=0.7380, tolerance=0.005,
    ),
    Claim(
        id="E26_AIRBAG_STROKE_L2",
        category="Fischer 26E / recovery",
        title="Airbag stroke onto the turret's 6 g",
        claim="327 mm at 5 m/s, 6 g, stroke efficiency 0.65",
        formula="s = v^2 / (2 n g eta)",
        source="work-energy",
        citation_pages=["pages_fischer26e_sd.md §8"],
        calc=lambda: _pd().RECOVERY_SINK_V ** 2 / (2 * _sd().GIMBAL_G_LAND * G_STD * _sd().AIRBAG_ETA) * 1000,
        expected=326.8, tolerance=1.0, unit="mm",
    ),
    Claim(
        id="E26_LANDING_ENERGY",
        category="Fischer 26E / recovery",
        title="Landing energy under the canopy",
        claim="770 J at 5 m/s on the 61.57 kg MTOW",
        formula="E = 1/2 m v^2",
        source="kinetic energy",
        citation_pages=["pages_fischer26e_sd.md §8", "pages_fischer26e_sys.md"],
        calc=lambda: 0.5 * _pd().MTOW * _pd().RECOVERY_SINK_V ** 2,
        expected=769.66, tolerance=1.0, unit="J",
    ),
    Claim(
        id="E26_REC_SUSPENDED_MASS",
        category="Fischer 26E / recovery",
        title="rec's suspended mass",
        claim="61.62 kg = layer 1's 61.57 kg MTOW + rec's +0.046 kg recovery delta (v1: +2.716 kg; "
              "layer 1 now carries rec's re-converged fraction)",
        formula="m = MTOW_L1 + dm_rec",
        source="rec's DELTA_REC (quoted), MTOW live",
        citation_pages=["pages_fischer26e_rec.md"],
        calc=lambda: _pd().MTOW + 0.045981,
        expected=61.6188, tolerance=0.01, unit="kg",
        snapshot_of="fischer26e_rec.DELTA_REC (+0.046 kg), M_TOTAL_REC (61.62 kg), rev 3",
    ),
    Claim(
        id="E26_REC_CANOPY_AREA",
        category="Fischer 26E / recovery",
        title="rec's canopy area",
        claim="60.9 m^2 of cross for 5.0 m/s at 61.62 kg at the 1,500 m field (rec publishes 60.92)",
        formula="S = 2 m g / (rho v^2 C_D)",
        source="steady descent; suspended mass quoted from rec",
        citation_pages=["pages_fischer26e_rec.md", "pages_fischer26e_ops.md"],
        calc=lambda: _e26_canopy_area(m=61.618760),
        expected=60.9185, tolerance=0.15, unit="m^2",
        snapshot_of="fischer26e_rec.M_TOTAL_REC (61.62 kg, rev 3)",
    ),
    Claim(
        id="E26_REC_SINK_SEA_LEVEL",
        category="Fischer 26E / recovery",
        title="Descent speed under rec's canopy at sea level",
        claim="4.65 m/s at sea level under the 60.9 m^2 canopy",
        formula="v = sqrt(2 m g / (rho0 S C_D))",
        source="steady descent; canopy and mass quoted from rec",
        citation_pages=["pages_fischer26e_rec.md"],
        calc=lambda: math.sqrt(2 * 61.618760 * G_STD / (_isa(0.0)[0] * 60.918505 * _sd().CD_CANOPY)),
        expected=4.647, tolerance=0.02, unit="m/s",
        snapshot_of="fischer26e_rec.S_O (60.92 m^2), M_TOTAL_REC (61.62 kg), rev 3",
    ),
    Claim(
        id="E26_REC_FORCE_LIMIT",
        category="Fischer 26E / recovery",
        title="Reefing force ceiling",
        claim="Every reefed stage is held under n_limit m g = 2.75 kN on rec's 61.62 kg (rec's "
              "F_PEAK_LIMIT 2,745.0 N)",
        formula="F = n_lim m g",
        source="wing limit load on the suspended mass",
        citation_pages=["pages_fischer26e_rec.md"],
        calc=lambda: _e26_n_limit() * 61.618760 * G_STD / 1000,
        expected=2.7450, tolerance=0.015, unit="kN",
        snapshot_of="fischer26e_rec.M_TOTAL_REC, F_PEAK_LIMIT (rev 3)",
    ),
    Claim(
        id="E26_REC_AIRBAG_ENERGY",
        category="Fischer 26E / recovery",
        title="rec's relief-flap airbag closes its own energy balance",
        claim="5.14 g peak at stroke efficiency 0.721 needs 344 mm: rec's adopted bag (proud "
              "turret, A-50) strokes 343.9 mm",
        formula="s = v^2 / (2 n g eta)",
        source="work-energy; rec's n_peak and eta (quoted)",
        citation_pages=["pages_fischer26e_rec.md"],
        calc=lambda: _pd().RECOVERY_SINK_V ** 2 / (2 * 5.141106 * G_STD * 0.720841) * 1000,
        expected=343.95, tolerance=1.5, unit="mm",
        snapshot_of="fischer26e_rec.AIRBAG_ADOPTED n_peak, eta, stroke (proud turret, A-50, rev 3)",
    ),
    Claim(
        id="E26_REC_STAGE1_FRACTION",
        category="Fischer 26E / recovery",
        title="Stage-1 reefing fraction",
        claim="Stage 1 opens to 5.5% of the full drag area (2.53 of 45.69 m^2 = S_o C_D)",
        formula="CdS_1 / CdS_full",
        source="rec's STAGES (quoted)",
        citation_pages=["pages_fischer26e_rec.md"],
        calc=lambda: 2.531725 / 45.688879,
        expected=0.0554, tolerance=0.0005,
        snapshot_of="fischer26e_rec.STAGES",
    ),

    # ───────────────────────────────────────── ISR
    Claim(
        id="E26_GSD_MWIR_85",
        category="Fischer 26E / ISR",
        title="MWIR GSD through the 85 mm the table implies",
        claim="56 cm/px at 3,200 m AGL: 15 um x 3,200 m / 85 mm (R-PD-MWIR)",
        formula="GSD = p H / f",
        source="pinhole geometry",
        citation_pages=["pages_fischer26e_isr.md", "pages_fischer26e_pd.md §10"],
        calc=lambda: 15e-6 * _pd().H_AGL_DESIGN / 0.085,
        expected=0.5647, tolerance=0.002, unit="m",
    ),
    Claim(
        id="E26_EO_ID_FOCAL",
        category="Fischer 26E / ISR",
        title="The 7.5 cm 'ID' GSD is the EO channel at 85 mm",
        claim="7.5 cm/px at 3,200 m on a 2.0 um pixel needs f = 85.3 mm",
        formula="f = p H / GSD",
        source="pinhole geometry",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 2.0e-6 * _pd().H_AGL_DESIGN / 0.075 * 1000,
        expected=85.33, tolerance=0.1, unit="mm",
    ),
    Claim(
        id="E26_F7E_COVERAGE_REPRO",
        category="Fischer 26E / ISR",
        title="The F.7E 120 km^2/h reproduced — and what it assumed",
        claim="0.53 m x 3,840 px swath x 16.4 m/s with no sidelap = 120.2 km^2/h",
        formula="A = GSD N_x V 3600 / 1e6",
        source="swath x speed",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 0.53 * 3840 * _pd().V_CRUISE_L1 * 3600 / 1e6,
        expected=120.2, tolerance=0.3, unit="km^2/h",
    ),
    Claim(
        id="E26_COVERAGE_DERIVED",
        category="Fischer 26E / ISR",
        title="Area coverage at the derived cruise with 20% sidelap",
        claim="117.5 km^2/h at 20.05 m/s with 20% sidelap",
        formula="A = GSD N_x (1 - sidelap) V 3600 / 1e6",
        source="swath x speed",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 0.53 * 3840 * (1 - 0.20) * _e26_cruise()["V"] * 3600 / 1e6,
        expected=117.50, tolerance=0.4, unit="km^2/h",
    ),
    Claim(
        id="E26_MWIR_IFOV",
        category="Fischer 26E / ISR",
        title="MWIR instantaneous field of view at 85 mm",
        claim="IFOV = 176.5 urad",
        formula="IFOV = p / f",
        source="geometry",
        citation_pages=["pages_fischer26e_dyn.md", "pages_fischer26e_isr.md"],
        calc=lambda: 15e-6 / 0.085 * 1e6,
        expected=176.47, tolerance=0.1, unit="urad",
        snapshot_of="fischer26e_isr.MWIR_PITCH, F7E_MWIR_F (sensor definition)",
    ),
    Claim(
        id="E26_JITTER_PIXELS_EO",
        category="Fischer 26E / ISR",
        title="Turret jitter is the binding item on the EO ID pixel",
        claim="50 urad of turret jitter is 2.1 px at the EO ID IFOV (2.0 um / 85.3 mm) — R-ISR-1",
        formula="jitter / (p / f),  f = p H / GSD_ID",
        source="geometry; 50 urad class jitter (isr ASSUMED)",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 50e-6 / (2.0e-6 / (2.0e-6 * _pd().H_AGL_DESIGN / 0.075)),
        expected=2.133, tolerance=0.01, unit="px",
    ),
    Claim(
        id="E26_MWIR_Q",
        category="Fischer 26E / ISR",
        title="MWIR optics-to-detector sampling Q",
        claim="Q = lambda F# / p = 1.12 at 4.2 um, F/4, 15 um",
        formula="Q = lambda N / p",
        source="GIQE sampling parameter; isr sensor definition (quoted)",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 4.2e-6 * 4.0 / 15e-6,
        expected=1.12, tolerance=0.005,
        snapshot_of="fischer26e_isr.MWIR_LAMBDA, MWIR_FNUM, MWIR_PITCH",
    ),
    Claim(
        id="E26_MWIR_FOOTPRINT",
        category="Fischer 26E / ISR",
        title="MWIR footprint at 85 mm",
        claim="640 x 0.565 m = 361 m across at nadir from 3,200 m",
        formula="W = N_x p H / f",
        source="geometry",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 640 * 15e-6 * _pd().H_AGL_DESIGN / 0.085,
        expected=361.4, tolerance=0.5, unit="m",
    ),
    Claim(
        id="E26_TURRET_CD_GROWTH",
        category="Fischer 26E / ISR",
        title="Bare turret drag coefficient: layer 1 now carries isr's",
        claim="isr's bare-turret C_D 0.4117 over layer 1's CD_TURRET = 1.000: converged (v1 layer 1 "
              "carried 0.35, +18% short)",
        formula="C_D,isr / C_D,L1",
        source="isr's CD_TURRET_BARE (quoted), pd's CD_TURRET live",
        citation_pages=["pages_fischer26e_isr.md"],
        calc=lambda: 0.4117 / _pd().CD_TURRET,
        expected=1.000, tolerance=0.005,
        snapshot_of="fischer26e_isr.CD_TURRET_BARE (0.4117)",
    ),

    # ───────────────────────────────────────── signatures
    Claim(
        id="E26_STARLINK_FLAT_PLATE_RCS",
        category="Fischer 26E / signatures",
        title="Starlink array flat-plate RCS at X-band",
        claim="4 pi A^2 / lambda^2 = 83.6 m^2 at 10 GHz, normal incidence — the brightest "
              "specular on the aircraft, invisible from the ground",
        formula="sigma = 4 pi A^2 / lambda^2",
        source="physical optics, flat plate; array dimensions live",
        citation_pages=["pages_fischer26e_sig.md §1"],
        calc=lambda: 4 * math.pi * (_pd().STARLINK_L * _pd().STARLINK_W) ** 2 / (C_LUM / 10e9) ** 2,
        expected=83.57, tolerance=0.2, unit="m^2",
    ),
    Claim(
        id="E26_TURRET_OPTICAL_RCS",
        category="Fischer 26E / signatures",
        title="Turret sphere: Mie at X-band sits on the optical limit",
        claim="sig's exact Mie 0.0542 m^2 on the N6's 131 mm radius is 1.005 x pi a^2 (optical "
              "region, ka 27.5)",
        formula="sigma_Mie / (pi a^2)",
        source="sig's Mie result (quoted); turret diameter live",
        citation_pages=["pages_fischer26e_sig.md §1"],
        calc=lambda: 0.05417422 / (math.pi * (_pd().GIMBAL_D / 2) ** 2),
        expected=1.0048, tolerance=0.005,
        snapshot_of="fischer26e_sig.RCS_TURRET_X (0.0542 m^2)",
    ),
    Claim(
        id="E26_TURRET_KA_X",
        category="Fischer 26E / signatures",
        title="Turret electrical size at X-band",
        claim="ka = 27.5 at 10 GHz on the N6's 262 mm sphere (v1's 180 mm: 18.9)",
        formula="ka = 2 pi a / lambda",
        source="definition",
        citation_pages=["pages_fischer26e_sig.md §1"],
        calc=lambda: 2 * math.pi * (_pd().GIMBAL_D / 2) / (C_LUM / 10e9),
        expected=27.456, tolerance=0.05,
    ),
    Claim(
        id="E26_RADAR_RANGE_SCALING",
        category="Fischer 26E / signatures",
        title="Fourth-root range scaling on the side-on RCS",
        claim="A class radar ranging 25 km on 1 m^2 sees the 5.59 m^2 side aspect at 38.4 km",
        formula="R = R_ref sigma^(1/4)",
        source="radar range equation; sig's X-band side RCS (quoted)",
        citation_pages=["pages_fischer26e_sig.md §1"],
        calc=lambda: 25.0 * 5.590915 ** 0.25,
        expected=38.442, tolerance=0.1, unit="km",
        snapshot_of="fischer26e_sig.RCS_SIDE_X (5.591 m^2, rev 3)",
    ),
    Claim(
        id="E26_SPAN_SUBTENSE",
        category="Fischer 26E / signatures",
        title="Visual size from directly below",
        claim="The 6.67 m span subtends 7.2 arcmin at 3,200 m",
        formula="alpha = b / H",
        source="small-angle geometry",
        citation_pages=["pages_fischer26e_sig.md §4"],
        calc=lambda: math.degrees(_pd().B_SPAN / _pd().H_AGL_DESIGN) * 60,
        expected=7.166, tolerance=0.02, unit="arcmin",
    ),
    Claim(
        id="E26_SKIN_SHARE_MWIR",
        category="Fischer 26E / signatures",
        title="The skin is the MWIR signature",
        claim="Airframe skin 1.731 of 1.755 W/sr overhead MWIR contrast = 98.6%: no hot spot",
        formula="dJ_skin / dJ_total",
        source="sig's contrast table (quoted)",
        citation_pages=["pages_fischer26e_sig.md §2"],
        calc=lambda: 1.730989 / 1.755492,
        expected=0.9859, tolerance=0.003,
        snapshot_of="fischer26e_sig.DJ_MWIR_OVERHEAD and skin row",
    ),
    Claim(
        id="E26_MWIR_BAND_FRACTION",
        category="Fischer 26E / signatures",
        title="How little of an ambient body's radiation is MWIR",
        claim="At the 264 K cruise air temperature only 0.32% of sigma T^4 falls in 3.7-4.8 um — "
              "why an ambient-temperature airframe is a faint MWIR target",
        formula="int_3.7um^4.8um M_lambda d lambda / (sigma T^4)",
        source="Planck's law integrated here (Simpson)",
        citation_pages=["pages_fischer26e_sig.md §2"],
        calc=lambda: _e26_planck_band(_isa(_pd().CRUISE_ALT)[1], 3.7e-6, 4.8e-6)
        / (SIGMA_SB * _isa(_pd().CRUISE_ALT)[1] ** 4),
        expected=0.00324, tolerance=0.00005,
    ),
    Claim(
        id="E26_ALT_TRADE_5000",
        category="Fischer 26E / signatures",
        title="Altitude costs endurance: 5,000 m AGL",
        claim="0.73 h on station at 5,000 m AGL, climb and glide-down moved with the altitude: the "
              "extra 1,800 m of climb costs far more than the pack's 5% design margin",
        formula="t = (E/1.1 - E_climb(500 -> 5,500) - E_desc(5,000)) / P(5,500)",
        source="layer 1's climb integrator + this file's cruise point",
        citation_pages=["pages_fischer26e_sig.md §5"],
        calc=lambda: _e26_station_at_agl(5000.0),
        expected=0.7301, tolerance=0.04, unit="h",
    ),
    Claim(
        id="E26_ALT_TRADE_300",
        category="Fischer 26E / signatures",
        title="Altitude costs endurance: 300 m AGL",
        claim="3.35 h on station at 300 m AGL",
        formula="as E26_ALT_TRADE_5000",
        source="layer 1's climb integrator + this file's cruise point",
        citation_pages=["pages_fischer26e_sig.md §5"],
        calc=lambda: _e26_station_at_agl(300.0),
        expected=3.346, tolerance=0.06, unit="h",
    ),
    Claim(
        id="E26_ALT_MAX_4H",
        category="Fischer 26E / signatures",
        title="Highest altitude that holds the 1.5 h requirement",
        claim="3,373 m AGL, 173 m above the 3,200 m design point: the pack's 0.102 h over the "
              "requirement buys that much climb (1.55 h at 3,300 m, 1.498 h at 3,400 m). Rev 2, at "
              "zero margin, held only the design point",
        formula="bisection on t(h_AGL) = pd.T_ONSTATION_REQ",
        source="this file's altitude trade",
        citation_pages=["pages_fischer26e_sig.md"],
        calc=lambda: _e26_max_agl_for(),
        expected=3373.0, tolerance=30.0, unit="m",
    ),
    Claim(
        id="E26_ENDURANCE_AT_FIELD_SHIFT_ERROR",
        category="Fischer 26E / signatures",
        title="sig's v1 UPSTREAM FINDING on pd.endurance_at(), reproduced as a misuse",
        claim="Shifting the FIELD to reach 5,000 m AGL (v1's only way), pd.endurance_at() returns "
              "1.48 h against 0.73 h when climb and descent move with the altitude, 2.03x "
              "optimistic. pd now takes h_agl= (E26_ENDURANCE_AT_H_AGL); the field shift stays "
              "wrong",
        formula="pd.endurance_at(h_field = 500 + 1,800) / t_proper(5,000 m AGL)",
        source="pd.endurance_at (live) vs this file's altitude trade",
        citation_pages=["pages_fischer26e_sig.md §5"],
        calc=lambda: _pd().endurance_at(_pd().FIELD_ELEV_DESIGN + 5000.0 - _pd().H_AGL_DESIGN)[0]
        / _e26_station_at_agl(5000.0),
        expected=2.0293, tolerance=0.01,
    ),

    Claim(
        id="E26_ENDURANCE_AT_H_AGL",
        category="Fischer 26E / signatures",
        title="pd.endurance_at(h_agl=) now moves the climb and the glide-down (A-20 closed)",
        claim="pd.endurance_at(500 m, h_agl=5,000 m) returns 0.706 h, the same as this file's "
              "altitude trade to 0.01%: re-baseline 2's h_agl argument closes sig's v1 finding",
        formula="pd.endurance_at(h_field, h_agl=5000)[0] / t_proper(5,000 m AGL)",
        source="pd.endurance_at (live) vs this file's altitude trade",
        citation_pages=["pages_fischer26e_sig.md §5", "pages_fischer26e_pd.md §9"],
        calc=lambda: _pd().endurance_at(_pd().FIELD_ELEV_DESIGN, h_agl=5000.0)[0] / _e26_station_at_agl(5000.0),
        expected=1.000, tolerance=0.003,
    ),

    # ───────────────────────────────────────── mass
    Claim(
        id="E26_MTOW_L1",
        category="Fischer 26E / mass",
        title="Layer-1 MTOW",
        claim="61.57 kg = the sum of the 16-row weight statement (v1: 44.22 kg)",
        formula="sum(MASS_ITEMS)",
        source="pd weight statement summed here",
        citation_pages=["pages_fischer26e_pd.md §6"],
        calc=lambda: _e26_mass_sum()[0],
        expected=61.5728, tolerance=0.005, unit="kg",
    ),
    Claim(
        id="E26_MTOW_COMPOSED",
        category="Fischer 26E / mass",
        title="Composed MTOW = layer 1 + the published row deltas",
        claim="61.61 kg = layer 1's 61.57 kg + (lam -0.177 + loft +0.178 + install +0.002 + prop "
              "+0.000 + dyn -0.000 + sys -0.009 + isr -0.000 + rec +0.046) kg by module (rev 3) "
              "(v1: 44.22 + 11.01 = 55.24)",
        formula="MTOW_c = MTOW_L1 + sum(row deltas)",
        source="mass's composed statement (row deltas quoted); MTOW_L1 live",
        citation_pages=["pages_fischer26e_mass.md §1"],
        calc=lambda: _e26_mass_sum()[0] + (-0.177063 + 0.177628 + 0.001941 + 0.000469 - 0.000400
                                           - 0.009422 - 0.000035 + 0.045500),
        expected=61.6114, tolerance=0.01, unit="kg",
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (61.611 kg) and DELTA_BY_MODULE, rev 3",
    ),
    Claim(
        id="E26_MTOW_GROWTH",
        category="Fischer 26E / mass",
        title="Mass growth on composition",
        claim="+0.06% on layer 1's 61.57 kg (v1: +24.9% on 44.22 kg)",
        formula="MTOW_c / MTOW_L1 - 1",
        source="mass (quoted) over pd (live)",
        citation_pages=["pages_fischer26e_mass.md"],
        calc=lambda: 61.611398 / _e26_mass_sum()[0],
        expected=1.00063, tolerance=0.0005,
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (61.611 kg, rev 3)",
    ),
    Claim(
        id="E26_COMPOSED_WITHIN_2PCT",
        category="Fischer 26E / mass",
        title="Re-baseline 2 converged and frozen: the composed mass is within 2% of layer 1",
        claim="mass's composed 61.61 kg over pd.MTOW 61.57 kg = 1.001, inside the 2% convergence "
              "gate (v1 composed 1.249x its layer 1; the 2.0 h passes 63.7 kg on 58.2 and grew)",
        formula="MTOW_composed / MTOW_L1 in [0.98, 1.02]",
        source="mass (quoted) over pd weight statement summed here (live)",
        citation_pages=["pages_fischer26e_mass.md", "pages_fischer26e_pd.md §4"],
        calc=lambda: 61.611398 / _e26_mass_sum()[0],
        expected=1.000, tolerance=0.02,
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (61.611 kg, rev 3)",
    ),
    Claim(
        id="E26_WING_AREAL_COMPOSED",
        category="Fischer 26E / mass",
        title="The ply-built wing IS layer 1's areal density now (convergence)",
        claim="mass's composed wing row 15.249 kg on 4.45 m^2 over layer 1's 3.4267 kg/m^2 x S = "
              "1.000 (v1: 11.13 kg against 1.70 kg/m^2, x1.98)",
        formula="m_wing,c / (S WING_KG_M2)",
        source="mass's composed wing row (quoted); layer-1 density and S live",
        citation_pages=["pages_fischer26e_mass.md", "pages_fischer26e_lam.md"],
        calc=lambda: 15.249399 / (_pd().S_REF * _pd().WING_KG_M2),
        expected=1.0000, tolerance=0.005,
        snapshot_of="fischer26e_mass composed wing row (15.249 kg, rev 3)",
    ),
    Claim(
        id="E26_PACK_COMPOSED",
        category="Fischer 26E / mass",
        title="Composed pack: layer-1 cells, install's overhead",
        claim="15.396 kg = 13.392 kg of cells (216 x 62 g) + 2.004 kg install's built module "
              "overhead; pd's 0.8699 cell fraction gives 15.395 (v1: 20.14 kg on 288 cells)",
        formula="m = n m_cell + overhead_install",
        source="cells live; overhead quoted from install via mass's composed pack row",
        citation_pages=["pages_fischer26e_mass.md §1"],
        calc=lambda: _pd().PACK["n"] * _pd().BASELINE_CELL["mass"] + 2.003692,
        expected=15.396, tolerance=0.01, unit="kg",
        snapshot_of="fischer26e_install pack overhead (2.004 kg = mass composed pack row 15.396 - cells)",
    ),
    Claim(
        id="E26_CANOPY_AT_COMPOSED",
        category="Fischer 26E / mass",
        title="Recovery re-converged at the composed mass",
        claim="The canopy for 5 m/s at the composed 61.61 kg is 60.91 m^2 (mass's CANOPY_S_C 60.91;"
              " rec's 60.92 at 61.62 kg)",
        formula="S = 2 m g / (rho v^2 C_D)",
        source="steady descent; composed mass quoted",
        citation_pages=["pages_fischer26e_mass.md"],
        calc=lambda: _e26_canopy_area(m=61.611398),
        expected=60.9112, tolerance=0.15, unit="m^2",
        snapshot_of="fischer26e_mass.MTOW_COMPOSED, CANOPY_S_C (rev 3)",
    ),
    Claim(
        id="E26_COMPOSED_SM_AFT",
        category="Fischer 26E / mass",
        title="The composed aircraft is stable on its most-aft fit (R-PD-CG closed)",
        claim="SM = 42.65% - 36.22% = +6.43% MAC against a +5% gate: MET (v1: -6.25%, FAILED)",
        formula="SM = x_np - x_cg,aft,composed",
        source="neutral point rebuilt here; composed aft CG quoted from mass",
        citation_pages=["pages_fischer26e_mass.md §4"],
        calc=lambda: _e26_neutral_point() - 0.362194,
        expected=0.0643, tolerance=0.0015, unit="MAC",
        snapshot_of="fischer26e_mass.CG_AFT_COMPOSED (36.22% MAC, rev 3)",
    ),

    # ───────────────────────────────────────── negative findings
    Claim(
        id="E26_F7E_NONPACK_AT_P45B",
        category="Fischer 26E / negative findings",
        title="FINDING: the F.7E 29 kg table leaves 8.3 kg, not 16.1, at its own cell",
        claim="29 kg - 3,340 Wh / 161.3 Wh/kg (P45B) = 8.3 kg for everything that is not pack. "
              "pd.NONPACK_L1 once published 16.1 kg (it divided by the Si-anode density); "
              "corrected in layer 1 to the table's own P45B, and this claim holds it there",
        formula="m_nonpack = 29 - E_table / (Wh/kg usable, P45B)",
        source="independent arithmetic on the cited table",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: _pd().MASS_BASELINE_L1 - _pd().E_BASELINE_L1 / (
            _pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"] / _pd().FALLBACK_CELL["mass"]
            * _pd().PACK_CELL_FRAC_TABLE * _pd().DOD_USABLE),
        expected=8.29, tolerance=0.05, unit="kg",
    ),
    Claim(
        id="E26_F7E_TABLE_DOES_NOT_CLOSE",
        category="Fischer 26E / negative findings",
        title="The F.7E 29 kg table does not hold its own payload",
        claim="29 kg - P45B pack (20.7) - payload set (6.57, N6) - the table's 1.95 m^2 wing at "
              "lam's 3.43 kg/m^2 (6.68) - install's U11 motor group (1.53) - avionics (0.45) = "
              "-6.9 kg: negative before a pod, tail, harness or parachute is carried (v1, on "
              "layer-1 class figures: -2.3 kg)",
        formula="29 - E/(Wh/kg, table) - payload - WING_KG_M2 1.95 - motor group (U11) - avionics",
        source="independent arithmetic on the cited table and the converged layer-1 build-ups",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: (_pd().MASS_BASELINE_L1
                      - _pd().E_BASELINE_L1 / (_pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"]
                                               / _pd().FALLBACK_CELL["mass"] * _pd().PACK_CELL_FRAC_TABLE
                                               * _pd().DOD_USABLE)
                      - (_pd().GIMBAL_MASS + _pd().STARLINK_MASS + _pd().MAST_GIMBAL_N * _pd().MAST_GIMBAL_MASS
                         + _pd().DOME_MAST_MASS)
                      - _pd().WING_KG_M2 * 1.95
                      - (_pd().MOTOR_MASS_U11 + _pd().ESC_MASS + _pd().PROP_MASS + _pd().ESC_HEATSINK_MASS
                         + _pd().MOTOR_MOUNT_MASS)
                      - _pd().AVIONICS_MASS),
        expected=-6.920, tolerance=0.05, unit="kg",
    ),
    Claim(
        id="E26_F7E_ENERGY_SHORT",
        category="Fischer 26E / negative findings",
        title="The table's 3,340 Wh cannot hold four hours — nor 1.5 — on the frozen aircraft",
        claim="3,340 Wh on the 61.57 kg aircraft's own climb and cruise power holds 0.96 h: not the"
              " F.7E's 4 h, and not the 1.5 h requirement (v1, at 44.22 kg: 1.96 h)",
        formula="t = (3,340/1.1 - E_climb - E_desc) / P_cruise",
        source="energy balance here; climb energy live",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: _e26_station_hours(_pd().MISSION["E_climb"], _e26_cruise()["P_el"],
                                        E_usable=_pd().E_BASELINE_L1),
        expected=0.9591, tolerance=0.02, unit="h",
    ),
    Claim(
        id="E26_COMPOSED_MISSES_4H",
        category="Fischer 26E / negative findings",
        title="The composed 61.61 kg aircraft holds the 1.5 h requirement and misses the F.7E's four",
        claim="At the composed 61.61 kg on layer 1's polar, prop efficiency, cited cruise drive and"
              " 132 W hotel the frozen wing and 12S18P pack hold 1.600 h: the 1.5 h requirement met"
              " by 0.100 h (6.0 min) and the 1.575 h design point by 0.025 h (88 s); the F.7E's 4 h"
              " missed by 2.40 h (rev 2: 1.497 h at 62.21 kg, the requirement missed by 10 s; v1: "
              "2.64 h short at 55.24 kg)",
        formula="t = (E_us/1.1 - E_climb(m_c) - E_desc) / P_cruise(m_c)",
        source="this file's cruise point + layer 1's climb integrator at the composed mass "
               "(mass quoted); mass publishes 1.577 h on the same chain (T_ONSTATION_COMPOSED_L1CHAIN)",
        citation_pages=["pages_fischer26e_mass.md"],
        calc=lambda: _e26_station_hours(_pd().climb_energy(61.611398, _pd().FIELD_ELEV_DESIGN,
                                                           _pd().CRUISE_ALT)[0],
                                        _e26_cruise(m=61.611398)["P_el"]),
        expected=1.5997, tolerance=0.03, unit="h",
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (61.611 kg, rev 3)",
    ),
    Claim(
        id="E26_COMPOSED_FULL_CHAIN_BELOW_BOUND",
        category="Fischer 26E / negative findings",
        title="mass's full-chain 1.602 h sits on the layer-1-chain bound",
        claim="mass's full-chain 1.602 h is 1.002 of this file's layer-1-chain 1.600 h: prop's "
              "shaft map and sys's hotel move it by 0.2%; both chains fly prop's cited motor and "
              "ESC losses since rev 3 (A-48; v1: 2.33 h = 0.88 of 2.64)",
        formula="t_mass / t_bound",
        source="mass's T_ONSTATION_COMPOSED (quoted) over this file's bound",
        citation_pages=["pages_fischer26e_mass.md"],
        calc=lambda: 1.602179 / _e26_station_hours(_pd().climb_energy(61.611398, _pd().FIELD_ELEV_DESIGN,
                                                                      _pd().CRUISE_ALT)[0],
                                                   _e26_cruise(m=61.611398)["P_el"]),
        expected=1.0016, tolerance=0.012,
        snapshot_of="fischer26e_mass.T_ONSTATION_COMPOSED (1.602 h), MTOW_COMPOSED (61.611 kg), rev 3",
    ),
    Claim(
        id="E26_ENDURANCE_MASS_SENSITIVITY",
        category="Fischer 26E / negative findings",
        title="Why a 25% mass growth costs a third of the station time",
        claim="At fixed CL the propulsive power grows as m^1.5 — a v1-sized +25% growth on the "
              "frozen wing gives 1.25^1.5 = 1.40; the polar recomputed at the faster speed gives "
              "0.991 of the scaling law (the higher Reynolds number trims CD0 by 1%)",
        formula="[P(1.25 m)/P(m)] / 1.25^1.5 at constant CL, rho, eta",
        source="scaling law of level flight at fixed CL vs this file's cruise point (live; "
               "v1 pinned mass's 55.24 kg composed mass here)",
        citation_pages=["pages_fischer26e_mass.md"],
        calc=lambda: (_e26_cruise(m=1.25 * _e26_mass_sum()[0])["P_sh"] / _e26_cruise()["P_sh"]) / 1.25 ** 1.5,
        expected=0.9907, tolerance=0.004,
    ),
    Claim(
        id="E26_FIXED_POINT_1P5H",
        category="Fischer 26E / negative findings",
        title="The 1.575 h design sizing loop closes at 61.25 kg, reproduced by bisection",
        claim="Bracketing and bisecting demanded-minus-assumed mass (wing at 0.98 x the launcher "
              "bound, pack for climb + the 1.575 h design point + glide-down + 10%, layer 1's "
              "weight model, cruise on prop's cited drive) lands on pd._SIZED's 61.25 kg to 0.001%:"
              " the frozen fixed point is a root, not an artefact of pd's relaxation",
        formula="m* : empty(m*/(W/S), E_req(m*)/(Wh/kg), m*) = m*;  m*_here / m*_pd",
        source="this file's closure function and bisection vs pd._SIZED (live)",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: _e26_fixed_point() / _pd()._SIZED["m"],
        expected=1.000, tolerance=0.001,
    ),
    Claim(
        id="E26_P45B_1P5H_OVER_2X",
        category="Fischer 26E / negative findings",
        title="FINDING: on the cited P45B the design mission closes only at 2.1x the baseline",
        claim="On the -40 C-rated P45B (171.1 Wh/kg usable as built) the 1.575 h design mission "
              "closes at 129.1 kg = 2.11x the 61.25 kg baseline fixed point (the 1.5 h requirement "
              "at 119.7 kg). Rev 2, on the U11 cruise model, had no fixed point. pd now agrees: "
              "this ledger found size_design() reporting 'no fixed point' when its relaxed loop "
              "merely ran slow; since rev 3 it brackets and bisects, and pd._SIZED_FB publishes "
              "129.05 kg",
        formula="m*(P45B, 1.575 h) / m*(baseline cell, 1.575 h), both roots bracketed and bisected",
        source="this file's closure function and bisection (E26_FIXED_POINT_1P5H) on both cells; "
               "checked against pd.size_design(cell=FALLBACK_CELL, n_iter=5000)",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: _e26_fixed_point(whkg=_e26_pack_whkg(_pd().FALLBACK_CELL)) / _e26_fixed_point(),
        expected=2.1069, tolerance=0.002,
    ),
    Claim(
        id="E26_F7E_4H_NO_FIXED_POINT",
        category="Fischer 26E / negative findings",
        title="The F.7E's 4 h closes only at 150.7 kg, 2.46x the design aircraft",
        claim="At 4 h on the Si-anode baseline, with rev 3's cited cruise drive, the sizing loop "
              "closes at 150.7 kg (2.46x the 61.25 kg design fixed point): a fixed point, but not "
              "an aircraft this programme builds (rev 2, on the U11 cruise model, fell 5.3 kg short"
              " at every mass). pd.size_design() now brackets slow maps (rev 3, prompted by this "
              "ledger) and publishes the same point: pd._SIZED_F7E 150.66 kg",
        formula="m* : empty(m*, 4 h) = m*, bracketed on [20, 400] kg and bisected",
        source="this file's closure function and bisection; checked against "
               "pd.size_design(t_station=T_ONSTATION_F7E, n_iter=5000)",
        citation_pages=["pages_fischer26e_pd.md §7", "pages_fischer26e_mass.md"],
        calc=lambda: _e26_fixed_point(t_station=_pd().T_ONSTATION_F7E),
        expected=150.66, tolerance=0.05, unit="kg",
    ),
    Claim(
        id="E26_2H_TRADE",
        category="Fischer 26E / negative findings",
        title="Re-baseline history: 2.0 h on the converged build-ups",
        claim="With the frozen snapshots in the loop, 2.0 h would close at 69.2 kg, 1.13x the 1.575"
              " h design aircraft (rev 2: 72.7 kg on the U11 cruise model). The operator's 1.5 h is"
              " a trade, not a necessity; the 2.0 h passes grew 58 -> 74 -> 90 kg only on the "
              "earlier build-ups (pd docstring)",
        formula="m*(2.0 h) / m*(1.575 h)",
        source="this file's closure function and bisection",
        citation_pages=["pages_fischer26e_pd.md §7"],
        calc=lambda: _e26_fixed_point(t_station=2.0) / _e26_fixed_point(),
        expected=1.1294, tolerance=0.003,
    ),
    Claim(
        id="E26_MFG_UNIT_COST_OVER_F7E",
        category="Fischer 26E / negative findings",
        title="The F.7E EUR 25,000-45,000 per aircraft does not hold",
        claim="mfg's first unit costs at least EUR 58,395, 1.30x the top of the F.7E band",
        formula="T1_lo / F7E_hi",
        source="mfg's UNIT_T1_LO and F7E_UNIT_COST_HI (quoted)",
        citation_pages=["pages_fischer26e_mfg.md"],
        calc=lambda: 58394.997 / 45000.0,
        expected=1.2977, tolerance=0.003,
        snapshot_of="fischer26e_mfg.UNIT_T1_LO (EUR 58,395, rev 3), F7E_UNIT_COST_HI (EUR 45,000)",
    ),
    Claim(
        id="E26_MFG_PAYLOAD_ALONE",
        category="Fischer 26E / negative findings",
        title="The payload alone exceeds the F.7E's low price",
        claim="The payload set's low estimate EUR 32,560 (N6 turret) exceeds the F.7E's EUR 25,000 "
              "unit price by 30% before an airframe or pack is bought",
        formula="payload_lo / F7E_lo",
        source="mfg (quoted)",
        citation_pages=["pages_fischer26e_mfg.md"],
        calc=lambda: 32560.0 / 25000.0,
        expected=1.3024, tolerance=0.003,
        snapshot_of="fischer26e_mfg.PAYLOAD_T1 (EUR 32,560 low), F7E_UNIT_COST_LO",
    ),
    Claim(
        id="E26_MFG_BOM_ENERGY_SHORT",
        category="Fischer 26E / negative findings",
        title="At the BOM mass the nominal pack clears the ATP energy line",
        claim="mfg's BOM (61.61 kg, the composed statement row for row since rev 3) needs 4,092 Wh "
              "against the 12S18P pack's 4,230: 3.3% to spare (rev 2: 2.5% short at 63.36 kg; v1: "
              "27% short)",
        formula="E_req(BOM) / E_usable",
        source="mfg's E_REQ_AT_BOM (quoted), pack energy live",
        citation_pages=["pages_fischer26e_mfg.md"],
        calc=lambda: 4092.0134 / _pd().E_USABLE_WH,
        expected=0.9673, tolerance=0.004,
        snapshot_of="fischer26e_mfg.E_REQ_AT_BOM (4,092 Wh at BOM_MASS 61.61 kg, rev 3)",
    ),

    # ───────────────────────────────────────── operations
    Claim(
        id="E26_CATAPULT_KE_SL",
        category="Fischer 26E / operations",
        title="Catapult launch energy at sea level",
        claim="KE = 7,275 J at 1.2 Vs (15.37 m/s) on the 61.57 kg MTOW",
        formula="KE = 1/2 m (1.2 Vs)^2",
        source="kinetic energy",
        citation_pages=["pages_fischer26e_pd.md §8", "pages_fischer26e_ops.md"],
        calc=lambda: _e26_launch()[1],
        expected=7275.0, tolerance=8.0, unit="J",
    ),
    Claim(
        id="E26_CATAPULT_KE_VS_BUILD_PAGE",
        category="Fischer 26E / operations",
        title="Launch energy against the build page",
        claim="2.25x the build page's 3,227 J at sea level",
        formula="KE / 3,227 J",
        source="kinetic energy; build page (cited)",
        citation_pages=["pages_fischer26e_pd.md §8"],
        calc=lambda: _e26_launch()[1] / _pd().CAT_KE_L1,
        expected=2.2544, tolerance=0.004,
    ),
    Claim(
        id="E26_RAIL_ACCEL_L1",
        category="Fischer 26E / operations",
        title="Rail acceleration on the build page's 2.5 m rail",
        claim="4.82 g to reach 15.37 m/s in 2.5 m, against 4.02 g mean on ops's 3.00 m stroke. The "
              "pre-freeze FINDING (pd section 8 printed the stroke's figure as 'on 2.5 m') is "
              "CLOSED: pd now labels it the mean on CAT_STROKE",
        formula="a = V^2 / (2 L) / g",
        source="constant-acceleration kinematics",
        citation_pages=["pages_fischer26e_pd.md §8", "pages_fischer26e_sd.md §4"],
        calc=lambda: _e26_launch()[0] ** 2 / (2 * _pd().CAT_RAIL_L) / G_STD,
        expected=4.8193, tolerance=0.01, unit="g",
    ),
    Claim(
        id="E26_LAUNCH_CORNER_KE",
        category="Fischer 26E / operations",
        title="Hot-and-high launch corner needs three times the build-page energy",
        claim="9,482 J at 1,500 m, ISA+35 = 2.94x the 3,227 J the build page sized on",
        formula="KE = 1/2 m (1.2 Vs(rho_corner))^2 / 3,227",
        source="kinetic energy at the corner density",
        citation_pages=["pages_fischer26e_ops.md"],
        calc=lambda: _e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[1] / _pd().CAT_KE_L1,
        expected=2.9382, tolerance=0.006,
    ),
    Claim(
        id="E26_LAUNCH_CORNER_VEXIT",
        category="Fischer 26E / operations",
        title="Exit speed at the launch corner",
        claim="17.55 m/s at 1,500 m, ISA+35 (pd.launch_case 17.55)",
        formula="V = 1.2 sqrt(2 m g / (rho S CLmax))",
        source="lift equation at the corner density",
        citation_pages=["pages_fischer26e_ops.md"],
        calc=lambda: _e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0],
        expected=17.549, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_OPS_RAIL_MEAN_G",
        category="Fischer 26E / operations",
        title="ops's 3.00 m stroke keeps the corner launch inside 6 g",
        claim="Mean acceleration over ops's re-derived 3.00 m stroke to 17.55 m/s is 5.23 g; plus "
              "sin 10 deg of rail elevation it is ops's n_mean 5.41, and x 1.0883 its peak 5.89 g, "
              "under the 6.0 g allowable",
        formula="a_mean = V_exit^2 / (2 s) / g",
        source="kinematics; exit speed live, stroke quoted from ops",
        citation_pages=["pages_fischer26e_ops.md"],
        calc=lambda: _e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2 / (2 * 3.00) / G_STD,
        expected=5.2342, tolerance=0.02, unit="g",
        snapshot_of="fischer26e_ops.STROKE (3.00 m)",
    ),
    Claim(
        id="E26_GLIDE_RANGE",
        category="Fischer 26E / operations",
        title="Dead-stick glide range from station",
        claim="47.7 km from 3,200 m AGL at L/D 14.90 (pd.glide 47.7 km)",
        formula="R = H (L/D)max",
        source="glide geometry",
        citation_pages=["pages_fischer26e_pd.md §9", "pages_fischer26e_sys.md"],
        calc=lambda: _pd().H_AGL_DESIGN / (2 * math.sqrt(_e26_cruise()["cd0"] * _e26_cruise()["k"])) / 1000,
        expected=47.679, tolerance=0.15, unit="km",
    ),
    Claim(
        id="E26_GLIDE_RANGE_FCS",
        category="Fischer 26E / operations",
        title="Motor-out glide to the deployment floor",
        claim="41.6 km: glide from 3,200 m to fcs's 411 m deployment floor at L/D 14.90 (v1: 44.1 "
              "km to 150 m)",
        formula="R = (H - h_deploy) (L/D)max",
        source="glide geometry; fcs's 150 m floor (quoted)",
        citation_pages=["pages_fischer26e_fcs.md"],
        calc=lambda: (_pd().H_AGL_DESIGN - 410.9757) / (2 * math.sqrt(_e26_cruise()["cd0"] * _e26_cruise()["k"])) / 1000,
        expected=41.555, tolerance=0.15, unit="km",
        snapshot_of="fischer26e_fcs.H_DEPLOY_MIN (411.0 m, rev 3)",
    ),
    Claim(
        id="E26_FCS_TERRAIN_SLOPE",
        category="Fischer 26E / operations",
        title="Maximum terrain slope the aircraft can follow",
        claim="5.60 deg (9.8%) at cruise speed and full throttle (fcs publishes 5.60 deg)",
        formula="gamma = asin(RoC / V)",
        source="flight-path geometry; fcs's BEMT climb rate at cruise (quoted), V live",
        citation_pages=["pages_fischer26e_fcs.md"],
        calc=lambda: math.degrees(math.asin(1.955623 / _e26_cruise()["V"])),
        expected=5.598, tolerance=0.03, unit="deg",
        snapshot_of="fischer26e_fcs.CLIMB_DESIGN roc (1.956 m/s, rev 3)",
    ),
    Claim(
        id="E26_FCS_CLIMB_ENERGY_FLOOR",
        category="Fischer 26E / operations",
        title="Energy per metre of terrain-following climb",
        claim="fcs's 0.279 Wh per metre is 1.67x the potential-energy floor m g / 3600 = 0.168 "
              "Wh/m: the powertrain chain efficiency at climb",
        formula="(Wh/m) / (m g / 3600)",
        source="potential energy; fcs's WH_PER_M_CLIMB (quoted), MTOW live",
        citation_pages=["pages_fischer26e_fcs.md"],
        calc=lambda: 0.2794372 / (_pd().MTOW * G_STD / 3600),
        expected=1.666, tolerance=0.01,
        snapshot_of="fischer26e_fcs.WH_PER_M_CLIMB (0.2794 Wh/m, rev 3)",
    ),
    Claim(
        id="E26_OPS_SORTIES_PER_DAY",
        category="Fischer 26E / operations",
        title="Sorties to hold one orbit for 24 h",
        claim="18.0 sorties a day at a 1.33 h relief interval (1.5 h on station less the "
              "handover)",
        formula="24 h / T_interval",
        source="ops's relief interval (quoted)",
        citation_pages=["pages_fischer26e_ops.md"],
        calc=lambda: 86400.0 / 4800.0,
        expected=18.0, tolerance=0.01,
        snapshot_of="fischer26e_ops.T_INTERVAL_S (4,800 s)",
    ),
    Claim(
        id="E26_OPS_FLEET",
        category="Fischer 26E / operations",
        title="Four aircraft for continuous cover",
        claim="ceil(T_cycle / T_interval / availability) = ceil(12,168/4,800/0.75) = ceil(3.38) = 4"
              " (v1 at 4 h: 3)",
        formula="N = ceil(T_ac / T_int / A)",
        source="ops's cycle times (quoted)",
        citation_pages=["pages_fischer26e_ops.md"],
        calc=lambda: math.ceil(12167.884 / 4800.0 / 0.75),
        expected=4, tolerance=0.5, unit="aircraft",
        snapshot_of="fischer26e_ops.T_AC_CYCLE_S, T_INTERVAL_S, AVAIL_AIRCRAFT",
    ),
    Claim(
        id="E26_THERMAL_RUNAWAY_ENERGY",
        category="Fischer 26E / operations",
        title="Full-pack thermal-runaway heat release",
        claim="19.9 MJ = 4 kJ per nominal Wh x 4,977 Wh",
        formula="Q = 4 kJ/Wh E_nom",
        source="runaway heat class figure (ops, sys) on the live pack",
        citation_pages=["pages_fischer26e_ops.md", "pages_fischer26e_sys.md"],
        calc=lambda: 4.0 * _pd().E_NOMINAL_WH / 1000,
        expected=19.907, tolerance=0.05, unit="MJ",
    ),
    Claim(
        id="E26_IMPACT_KE_VD",
        category="Fischer 26E / operations",
        title="Uncontrolled impact energy (FHA)",
        claim="17.8 kJ at V_D against 0.77 kJ under the canopy",
        formula="KE = 1/2 m V_D^2",
        source="kinetic energy",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: 0.5 * _pd().MTOW * _e26_speeds()["VD"] ** 2 / 1000,
        expected=17.814, tolerance=0.05, unit="kJ",
    ),
    Claim(
        id="E26_TR_SPOT_WELDS",
        category="Fischer 26E / manufacturing",
        title="Pack spot-weld time",
        claim="216 cells x 8 spots = 1,728 welds at 6 s = 2.88 h",
        formula="t = n 8 6 s",
        source="cell count live; weld schedule quoted from mfg",
        citation_pages=["pages_fischer26e_mfg.md"],
        calc=lambda: _pd().PACK["n"] * 8 * 6.0 / 3600,
        expected=2.88, tolerance=0.01, unit="h",
    ),
    Claim(
        id="E26_PACK_LINE_HOURS",
        category="Fischer 26E / manufacturing",
        title="Pack assembly line labour",
        claim="21.2 labour hours per 12S18P pack, summed over the eleven steps (v1's 288-cell "
              "pack: 24.1); the spot-weld step is E26_TR_SPOT_WELDS's 2.88 h",
        formula="sum of step hours",
        source="mfg's pack-line table (quoted)",
        citation_pages=["pages_fischer26e_mfg.md"],
        calc=lambda: 1.89 + 1.89 + 0.945 + 1.00 + 1.08 + 2.88 + 2.00 + 3.00 + 1.50 + 3.00 + 2.00,
        expected=21.185, tolerance=0.05, unit="h",
        snapshot_of="fischer26e_mfg.PACK_LINE step hours (21.185 h)",
    ),

    # ───────────────────────────────────────── systems
    Claim(
        id="E26_HOTEL_SUM",
        category="Fischer 26E / systems",
        title="Hotel load",
        claim="132.2 W = 90 W base + 40 W cooled block + 2.22 W DC/DC and duty-cycle correction "
              "from sys (re-baseline 2)",
        formula="sum(HOTEL_ITEMS)",
        source="pd hotel table summed here",
        citation_pages=["pages_fischer26e_pd.md §1"],
        calc=lambda: sum(w for _, w, _s in _pd().HOTEL_ITEMS),
        expected=132.22, tolerance=0.01, unit="W",
    ),
    Claim(
        id="E26_RADIO_HORIZON",
        category="Fischer 26E / systems",
        title="Radio horizon to a 10 m GCS mast",
        claim="246 km from 3,200 m AGL on a 4/3 earth",
        formula="d = sqrt(2 k R h1) + sqrt(2 k R h2)",
        source="effective-earth geometry",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: _e26_radio_horizon(_pd().H_AGL_DESIGN, 10.0) / 1000,
        expected=246.2, tolerance=0.3, unit="km",
    ),
    Claim(
        id="E26_C2_LINK_RANGE",
        category="Fischer 26E / systems",
        title="C2 link-limited range",
        claim="164 km at 915 MHz, 1 W, 2/12 dBi, 200 kHz, 12 dB SNR and 10 dB fade margin, inside "
              "the 246 km horizon, so the link, not the earth, limits",
        formula="d = 10^(FSPL_max/20) c / (4 pi f)",
        source="free-space budget solved here; sys's link inputs (quoted)",
        citation_pages=["pages_fischer26e_sys.md", "pages_fischer26e_fcs.md"],
        calc=lambda: _e26_c2_range() / 1000,
        expected=163.85, tolerance=0.8, unit="km",
        snapshot_of="fischer26e_sys C2 link parameters (915 MHz, 30 dBm, 2/12 dBi, NF 5, 200 kHz)",
    ),
    Claim(
        id="E26_ORBIT_RADIUS_BANK20",
        category="Fischer 26E / systems",
        title="Loiter radius at the design bank",
        claim="113 m at 20 deg bank and 20.05 m/s",
        formula="R = V^2 / (g tan phi)",
        source="coordinated turn",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: _e26_cruise()["V"] ** 2 / (G_STD * math.tan(math.radians(20.0))),
        expected=112.59, tolerance=0.3, unit="m",
    ),
    Claim(
        id="E26_DOPPLER_AIRCRAFT",
        category="Fischer 26E / systems",
        title="Aircraft Doppler on the Ku uplink",
        claim="953 Hz at 14.25 GHz and 20.05 m/s",
        formula="df = f V / c",
        source="Doppler",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: 14.25e9 * _e26_cruise()["V"] / C_LUM,
        expected=952.87, tolerance=2.0, unit="Hz",
    ),
    Claim(
        id="E26_LEO_SPEED",
        category="Fischer 26E / systems",
        title="Starlink shell orbital speed",
        claim="7,584 m/s at 550 km",
        formula="v = sqrt(g0 R^2 / (R + h))",
        source="circular orbit",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: math.sqrt(G_STD * R_EARTH ** 2 / (R_EARTH + 550e3)),
        expected=7583.7, tolerance=1.0, unit="m/s",
        snapshot_of="fischer26e_sys.H_SAT (550 km shell), V_SAT",
    ),
    Claim(
        id="E26_SORTIE_CLOCK",
        category="Fischer 26E / systems",
        title="Sortie flight-hours",
        claim="2.45 h per sortie: cool-down, launch, 29.5 min climb, 1.5 h station, 13.3 min "
              "glide-down, post-landing",
        formula="sum of phases",
        source="layer 1's climb time (live) + sys's phase times",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: _e26_sortie_hours(),
        expected=2.4474, tolerance=0.01, unit="h",
    ),
    Claim(
        id="E26_FHA_CATASTROPHIC_RATE",
        category="Fischer 26E / systems",
        title="Recovery demanded every flight: the catastrophic rate",
        claim="A 1% chute failure per demand on a 2.45 h sortie is 4.09e-3 per flight hour "
              "against a 1e-6 objective — the shorter sortie doubles the rate",
        formula="lambda = P_fail / T_sortie",
        source="FHA arithmetic; 1% per demand (sys ASSUMED)",
        citation_pages=["pages_fischer26e_sys.md"],
        calc=lambda: 0.01 / _e26_sortie_hours() * 1000,
        expected=4.086, tolerance=0.01, unit="1e-3 /FH",
    ),

    # ───────────────────────────────────────── environment
    Claim(
        id="E26_CRYO_COP_M40",
        category="Fischer 26E / environment",
        title="Cryocooler COP at the -40 C corner",
        claim="10% of Carnot between 80 K and a -25 C rejection (ambient + 15 K) is 0.0476",
        formula="COP = 0.1 T_c / (T_rej - T_c)",
        source="Carnot fraction; T_amb,min live",
        citation_pages=["pages_fischer26e_env.md"],
        calc=lambda: 0.1 * 80.0 / (_pd().T_AMB_MIN + 273.15 + 15.0 - 80.0),
        expected=0.04758, tolerance=0.0002,
    ),
    Claim(
        id="E26_CRYO_COP_P50",
        category="Fischer 26E / environment",
        title="Cryocooler COP at the +50 C corner",
        claim="0.0310 at a +65 C rejection: the hot corner is the power-hungry one",
        formula="COP = 0.1 T_c / (T_rej - T_c)",
        source="Carnot fraction; T_amb,max live",
        citation_pages=["pages_fischer26e_env.md"],
        calc=lambda: 0.1 * 80.0 / (_pd().T_AMB_MAX + 273.15 + 15.0 - 80.0),
        expected=0.03099, tolerance=0.0002,
    ),
    Claim(
        id="E26_PACK_WARMUP_FLOOR",
        category="Fischer 26E / environment",
        title="Pack warm-up from -40 C: the cells alone",
        claim="Warming 13.39 kg of cells from -40 to +5 C at 1 kJ/kg K needs 167 Wh, 88% of env's "
              "190.9 Wh ground-power warm-up (the rest is enclosure and losses)",
        formula="m_cells c_p dT / 3600 / E_env",
        source="sensible heat; cells live; env's warm-up energy (quoted)",
        citation_pages=["pages_fischer26e_env.md"],
        calc=lambda: _pd().PACK["m_cells"] * 1000.0 * (5.0 - _pd().T_AMB_MIN) / 3600 / 190.9437,
        expected=0.8766, tolerance=0.005,
        snapshot_of="fischer26e_env.WARMUP E_wh (190.94 Wh, rev 3)",
    ),
    Claim(
        id="E26_LAM_UD_MODULUS",
        category="Fischer 26E / environment",
        title="Wet-laid UD modulus by the rule of mixtures",
        claim="E1 = 0.92 (0.45 x 230 + 0.52 x 3) GPa = 96.7 GPa (lam), 1.7% above layer 2's 95",
        formula="E1 = eta (Vf Ef + (1 - Vf - Vv) Em)",
        source="rule of mixtures; lam's fibre/resin inputs (quoted)",
        citation_pages=["pages_fischer26e_lam.md"],
        calc=lambda: 0.92 * (0.45 * 230e9 + (1 - 0.45 - 0.03) * 3e9) / _sd().E_UD,
        expected=1.0174, tolerance=0.002,
        snapshot_of="fischer26e_lam FIBRE/RESIN, VF_WET, VOID_WET, ETA_ALIGN_UD",
    ),
    Claim(
        id="E26_LAM_TG_REQUIREMENT",
        category="Fischer 26E / environment",
        title="Resin Tg requirement from the Sahel soak",
        claim="72.4 C skin soak + 50 F (27.8 K) = 100.1 C wet Tg; +15 K moisture knock-down = "
              "115.1 C dry — the family's 85 C resin fails (R-LAM-5)",
        formula="Tg_dry = T_soak + 50/1.8 + 15",
        source="MIL-HDBK-17 MOL rule; lam's soak temperature (quoted)",
        citation_pages=["pages_fischer26e_lam.md"],
        calc=lambda: 72.367164 + 50.0 / 1.8 + 15.0,
        expected=115.14, tolerance=0.05, unit="C",
        snapshot_of="fischer26e_lam.T_DESIGN_HOT (72.37 C)",
    ),

    # ───────────────────────────────────────── physics (not aircraft-specific)
    Claim(
        id="PHYS_PLANCK_INTEGRATES_TO_SIGMA",
        category="Physics / radiometry",
        title="The Planck integrator reproduces Stefan-Boltzmann",
        claim="int Planck d lambda = sigma T^4 at 264 K (the integrator the MWIR claim uses)",
        formula="2 pi k^4 T^4/(h^3 c^2) int x^3/(e^x-1) dx / (sigma T^4)",
        source="Planck, Stefan-Boltzmann; CODATA constants",
        citation_pages=["this file"],
        calc=lambda: _e26_planck_total(264.1) / (SIGMA_SB * 264.1 ** 4),
        expected=1.0, tolerance=1e-4,
    ),
    Claim(
        id="PHYS_PLANCK_BAND_CONSISTENT",
        category="Physics / radiometry",
        title="Wavelength- and x-space integrators agree",
        claim="The wavelength-space integrator over 0.5-500 um recovers 99.9%+ of sigma T^4 at 300 "
              "K",
        formula="int_0.5um^500um M d lambda / (sigma T^4)",
        source="Planck",
        citation_pages=["this file"],
        calc=lambda: _e26_planck_band(300.0, 0.5e-6, 500e-6, n=40000) / (SIGMA_SB * 300.0 ** 4),
        expected=0.99996, tolerance=0.00002,
    ),
]


# ═══════════════════════════════════════════
# VERIFICATION
# ═══════════════════════════════════════════

def verify_claim(claim: Claim) -> Claim:
    """Compute and verify one claim."""
    claim.actual = claim.calc()
    claim.verified = abs(claim.actual - claim.expected) <= claim.tolerance
    return claim


_VERIFIED: List[Claim] = []


def verify_all() -> List[Claim]:
    """Verify every claim (once per process)."""
    if not _VERIFIED:
        _VERIFIED.extend(verify_claim(c) for c in CLAIMS)
    return _VERIFIED


# ═══════════════════════════════════════════
# REPORTS
# ═══════════════════════════════════════════

def report_terminal(verbose: bool = False):
    """Human-readable terminal report."""
    claims = verify_all()
    verified_count = sum(1 for c in claims if c.verified)
    total = len(claims)

    print()
    print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}  PROVABLE CLAIMS — FISCHER 26E{Colors.RESET}")
    print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}")
    print()
    print(f"  {total} claims re-derived by runnable code")
    print(f"  {Colors.GREEN}Verified: {verified_count}/{total}{Colors.RESET}")
    print()

    by_cat: Dict[str, List[Claim]] = {}
    for c in claims:
        by_cat.setdefault(c.category, []).append(c)

    for cat, items in sorted(by_cat.items()):
        print(f"  {Colors.BOLD}{Colors.CYAN}▸ {cat}{Colors.RESET}")
        for c in items:
            status = (f"{Colors.GREEN}✓ VERIFIED{Colors.RESET}" if c.verified
                      else f"{Colors.RED}✗ MISMATCH{Colors.RESET}")
            print(f"    [{c.id}] {c.title}")
            print(f"      Claim:        {c.claim[:90]}...")
            print(f"      Formula:      {c.formula}")
            print(f"      Computed:     {c.actual:.4f} {c.unit}")
            print(f"      Expected:     {c.expected:.4f} {c.unit} (±{c.tolerance})")
            print(f"      Status:       {status}")
            if verbose:
                print(f"      Source:       {c.source}")
                print(f"      On pages:     {', '.join(c.citation_pages)}")
                if c.snapshot_of:
                    print(f"      Snapshot of:  {c.snapshot_of}")
            print()

    if verified_count == total:
        print(f"{Colors.GREEN}{Colors.BOLD}  ✓ ALL {total} CLAIMS VERIFIED{Colors.RESET}")
    else:
        failed = total - verified_count
        print(f"{Colors.RED}{Colors.BOLD}  ✗ {failed} CLAIMS FAILED VERIFICATION{Colors.RESET}")
    print()


def report_markdown():
    """Markdown table for inclusion on the pages."""
    claims = verify_all()

    print("# Provable Claims — Fischer 26E\n")
    print("Every numerical statement in the Fischer 26E package that is backed by a second, "
          "runnable implementation. Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.\n")

    by_cat: Dict[str, List[Claim]] = {}
    for c in claims:
        by_cat.setdefault(c.category, []).append(c)

    for cat, items in sorted(by_cat.items()):
        print(f"\n## {cat}\n")
        print("| ID | Claim | Formula | Computed | Expected | Status |")
        print("|----|-------|---------|----------|----------|--------|")
        for c in items:
            status = "✓" if c.verified else "✗"
            claim_short = c.claim[:60] + "..." if len(c.claim) > 60 else c.claim
            print(f"| `{c.id}` | {claim_short} | `{c.formula[:40]}...` | {c.actual:.4g} {c.unit} "
                  f"| {c.expected:.4g} {c.unit} | {status} |")


def report_json():
    """JSON for machine integration."""
    claims = verify_all()
    data = [{
        "id": c.id,
        "category": c.category,
        "title": c.title,
        "claim": c.claim,
        "formula": c.formula,
        "source": c.source,
        "citation_pages": c.citation_pages,
        "expected": c.expected,
        "actual": c.actual,
        "unit": c.unit,
        "tolerance": c.tolerance,
        "snapshot_of": c.snapshot_of,
        "verified": c.verified,
    } for c in claims]
    print(json.dumps(data, indent=2, ensure_ascii=False))


def report_snapshots():
    """The re-baseline checklist: every claim that pins a design number.

    These are the claims that CANNOT notice that the aircraft has moved. Each
    one is here because its input is an output of the layer-3 module it
    bounds, quoted rather than imported. Everything NOT on this list reads its
    design inputs live and will fail on its own the next time the design
    changes.
    """
    claims = verify_all()
    snaps = [c for c in claims if c.snapshot_of]
    print()
    print("=" * 78)
    print("  SNAPSHOT CLAIMS — the re-baseline checklist")
    print("=" * 78)
    print(f"\n  {len(snaps)} of {len(claims)} claims pin a design number and cannot")
    print("  detect a re-baseline on their own. Revisit every one of them by hand")
    print("  whenever the aircraft changes.\n")
    by_cat: Dict[str, List[Claim]] = {}
    for c in snaps:
        by_cat.setdefault(c.category, []).append(c)
    for cat in sorted(by_cat):
        print(f"  {cat}")
        for c in by_cat[cat]:
            print(f"    [{c.id}]")
            print(f"      now: {c.actual:.4f} {c.unit}")
            print(f"      pinned: {c.snapshot_of}")
        print()
    print(f"  The other {len(claims) - len(snaps)} claims read their design inputs live")
    print("  and will fail loudly on the next re-baseline. That is intended.")
    print()


# ═══════════════════════════════════════════
# MAIN CLI
# ═══════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Provable Claims — a second implementation of the Fischer 26E package's numbers"
    )
    parser.add_argument('--verbose', action='store_true', help='detailed output')
    parser.add_argument('--markdown', action='store_true', help='markdown table')
    parser.add_argument('--json', action='store_true', help='JSON output')
    parser.add_argument('--check', action='store_true', help='exit 1 if any claim fails')
    parser.add_argument('--snapshots', action='store_true',
                        help='list the claims that pin a design number '
                             '(the re-baseline checklist)')
    args = parser.parse_args()

    if args.json:
        report_json()
    elif args.markdown:
        report_markdown()
    elif args.snapshots:
        report_snapshots()
    else:
        report_terminal(verbose=args.verbose)

    if args.check:
        claims = verify_all()
        if not all(c.verified for c in claims):
            sys.exit(1)


if __name__ == "__main__":
    main()
