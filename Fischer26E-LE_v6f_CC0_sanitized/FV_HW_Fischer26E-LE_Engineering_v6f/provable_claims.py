#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
═══════════════════════════════════════════════════════════════════
 PROVABLE CLAIMS — FISCHER 26E-LE ENGINEERING PACKAGE
 A SECOND IMPLEMENTATION OF THE LAYER-1 AND LAYER-2 HEADLINE NUMBERS
 Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.

 The Fischer 26E-LE is the Fischer 26E's frozen frame (revision 3) with the
 cooled-MWIR turret and the Starlink terminal removed and an RF communications
 payload fitted as a PHYSICAL SUBSYSTEM (design decision D7: mass, power per
 operating mode, heat, mounting, cabling, hardware interlocks). Its layer 1
 (fischer26ele_pd.py) re-closes mass, balance, energy and launch for that fit
 at 1,000 m AGL; its layer 2 (fischer26ele_sd.py) re-closes the V-n diagram,
 the frozen wing against its loads, the changed and added joints, trim,
 control and recovery. This file re-derives those headline numbers a second,
 independent way and checks that the two implementations agree.

   the modules       -> compute the aircraft
   provable_claims   -> re-computes what layers 1-2 publish, by other code

 Scope. Layers 1-2 only (the brief for this ledger): MTOW and its row sum, CG
 and the aft margin on the neutral point, the pack from cell counts, the cruise
 point and power, the hotel per EMCON mode, the on-station hours from the mission
 energy bookkeeping, the balance closure, launch, the fleet formula, V-n, the
 frozen spar against its loads, the pylon slew torque, the closure-panel force,
 trim drag, the rolled-touchdown geometry; plus invariants (energy
 conservation, ratios); plus the parent ledger's claims that are about COMMON
 parts and are still true for the derivative, re-pointed at fischer26e_*
 (category "Fischer 26E-LE / common parts"; they keep the parent's claim ids).
 Claims that read the 26E's turret, Starlink terminal or 3,200 m station as the
 derivative's were NOT carried. Layer-3 numbers of the derivative are not
 claimed here.

 D7. No claim in this file touches payload performance: no antenna gain, EIRP,
 J/S, DF, pointing. The payload enters only as mass, electrical power per EMCON
 mode (the F.7A decomposition), and a drag/slew/inertia item of the airframe.

 Usage:
   python3 provable_claims.py              # run every proof, show results
   python3 provable_claims.py --verbose    # with sources and page citations
   python3 provable_claims.py --markdown   # markdown table for the pages
   python3 provable_claims.py --json       # machine-readable
   python3 provable_claims.py --check      # exit 1 if any claim fails
   python3 provable_claims.py --snapshots  # the re-baseline checklist

 Each CLAIM has:
   - id          unique identifier
   - category    classification ("Fischer 26E-LE / <discipline>")
   - claim       the specific numerical statement
   - formula     the formula (documentation)
   - source      method and reference
   - calc()      function that computes the value
   - expected    the value the package publishes (or the value this file
                 derives, where the claim is a finding against the package)
   - tolerance   absolute acceptance band on |calc() - expected|
   - citation    where on the pages the number is used
   - snapshot_of NON-EMPTY if calc() pins a design quantity as a literal

 WHAT A CLAIM MAY IMPORT. Only fischer26ele_pd and fischer26ele_sd (layers 1
 and 2 of the derivative) and the frozen fischer26e_pd / fischer26e_sd (layers
 1 and 2 of the parent), lazily, via _pd(), _sd(), _pd26e(), _sd26e(). No
 layer-3 module is imported anywhere in this file. Layers 1 and 2 are the
 DESIGN: where a claim needs an input of the design (a mass, a station, a
 catalogue constant, the EMCON table) it reads it live from there; where it
 needs a number that is an OUTPUT of the layer being checked (MTOW, the cruise
 point, the CG, V_D, the root moment) it recomputes it here from those inputs
 by code that does not call the layer's own function.

 ───────────────────────────────────────────────────────────────────
 SNAPSHOT CLAIMS — the silent failure, and how it is handled here
 ───────────────────────────────────────────────────────────────────

 The sister ledgers lost their credibility once to claims of the form

     calc=lambda: 8.0 / 37.0        # "stores are 21.6% of MTOW"

 which is a second implementation of nothing: it returns the same number for
 any aeroplane, so --check went on reporting VERIFIED while the aircraft moved
 underneath it. A claim that cannot fail is not a test.

   1. PREFER AN INVARIANT: a ratio, a conservation law, an inequality that
      holds at any mass.
   2. OTHERWISE READ THE DESIGN LIVE through _pd()/_sd()/_pd26e()/_sd26e() and
      redo the physics here, so the claim FAILS LOUDLY when the aircraft moves.
   3. ONLY IF NEITHER IS POSSIBLE pin a literal and say so in `snapshot_of`.
      In this ledger the legitimate cases are CITED constants that the design
      module itself types as a literal expression (F.7A's 10 W RF at 35 %
      wall-to-RF) and model constants that live inside a frozen parent FUNCTION
      body (the trim model's zero-lift angle, elevator effectiveness and
      downwash offset; the rudder and pod terms of the yaw model; the tail's
      balancing-moment coefficient; the pack line's weld schedule).
      `python3 provable_claims.py --snapshots` prints exactly that list; it is
      the re-baseline checklist.

 Every helper below defaults its arguments to None and reads the design live;
 a helper whose default is a number would be as frozen and as invisible as a
 literal in the lambda.

 ───────────────────────────────────────────────────────────────────
 FINDINGS — claims that DISAGREE with a published number
 ───────────────────────────────────────────────────────────────────
 A claim whose independent value disagrees with a module's published figure is
 not widened until it passes. It is written with the INDEPENDENT value as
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
    # quantities as literals, because they are CITED constants typed inside a
    # module expression or a frozen function body, and importing them is not
    # possible. Such a claim CANNOT notice a re-baseline of that number on its
    # own — `python3 provable_claims.py --snapshots` lists every one of them,
    # and each must be revisited by hand whenever the design moves. An EMPTY
    # string is a promise that calc() reads its design inputs live and will
    # therefore fail loudly if the aircraft changes underneath it.
    snapshot_of: str = ""
    verified: bool = field(default=False)
    actual: float = field(default=0.0)


# ═══════════════════════════════════════════
# DESIGN HOOKS — layers 1 and 2, imported lazily
# ═══════════════════════════════════════════

def _pd():
    """The derivative's layer 1 (EW fit, closed). Lazy so the ledger loads if absent."""
    import fischer26ele_pd
    return fischer26ele_pd


def _sd():
    """The derivative's layer 2."""
    import fischer26ele_sd
    return fischer26ele_sd


def _pd26e():
    """The frozen parent's layer 1 (revision 3)."""
    import fischer26e_pd
    return fischer26e_pd


def _sd26e():
    """The frozen parent's layer 2 (revision 3)."""
    import fischer26e_sd
    return fischer26e_sd


# ═══════════════════════════════════════════
# INDEPENDENT PHYSICS — second implementations
#
# Nothing here imports a layer-3 module, and nothing here calls the function of
# fischer26ele_pd / fischer26ele_sd that a claim exists to check. Inputs are the
# design's catalogue constants, read live; arithmetic is this file's.
# ═══════════════════════════════════════════

G_STD = 9.80665               # m/s^2, standard gravity (ISO 2533)
R_GAS = 287.053               # J/(kg K), dry air (ISO 2533)
GAMMA_AIR = 1.4


def _isa(h, dT=0.0):
    """ISO 2533 troposphere, written independently of pd.isa(): geopotential
    altitude h (m), temperature offset dT (K) at constant pressure. Returns
    (rho, T, mu); viscosity from the Sutherland form
    mu = 1.458e-6 T^1.5 / (T + 110.4)."""
    T0, p0, lapse = 288.15, 101325.0, 0.0065
    T_std = T0 - lapse * h
    p = p0 * (T_std / T0) ** (G_STD / (R_GAS * lapse))
    T = T_std + dT
    rho = p / (R_GAS * T)
    mu = 1.458e-6 * T ** 1.5 / (T + 110.4)
    return rho, T, mu


def _stall(m, rho=None, cl=None):
    """Vs = sqrt(2 m g / (rho S CLmax)) on the frozen wing; rho defaults to sea level."""
    p = _pd26e()
    rho = _isa(0.0)[0] if rho is None else rho
    cl = p.CLMAX_3D if cl is None else cl
    return math.sqrt(2.0 * m * G_STD / (rho * p.S_REF * cl))


def _lift_slope(a0=None, ar=None):
    """Finite-wing lift slope, a = a0 AR / (AR + 2 (AR + 4)/(AR + 2))."""
    p = _pd26e()
    a0 = p.A0_2D if a0 is None else a0
    ar = p.AR if ar is None else ar
    return a0 * ar / (ar + 2.0 * (ar + 4.0) / (ar + 2.0))


def _neutral_point():
    """Stick-fixed neutral point (fraction of MAC) and the pod's destabilising
    shift, rebuilt: x_ac,w less the pod's Multhopp shift plus eta Vh
    (a_t/a_w)(1 - d eps/d alpha), with d eps/d alpha = 2 a_w / (pi AR). The
    frame's pod and tail are the 26E's, so this is the derivative's too."""
    p = _pd26e()
    a_w = _lift_slope()
    a_t = _lift_slope(ar=p.AR_HT)
    deps = 2.0 * a_w / (math.pi * p.AR)
    vh = p.S_HT * p.L_TAIL / (p.S_REF * p.MAC)
    pod = 0.90 * p.D_POD_EQ ** 2 * p.L_POD / (36.5 * p.S_REF * p.MAC) * 57.3 / a_w
    return 0.25 - pod + p.ETA_TAIL * vh * (a_t / a_w) * (1.0 - deps), pod


def _ws_launcher():
    """The launcher-bounded wing loading, closed form (the frame's catapult rule).
    Exit at 1.2 Vs on stroke s at a mean acceleration n_mean g gives V_exit^2 =
    2 n_mean g s, so W/S = rho n_mean s CLmax / 1.2^2 (kg/m^2) with rho the
    hot-and-high corner (FIELD_ELEV_MAX, ISA + DT_HOT) from this file's ISA and
    n_mean = CAT_G_MAX / (peak/mean) - sin(rail elevation)."""
    p = _pd26e()
    rho = _isa(p.FIELD_ELEV_MAX, p.DT_HOT)[0]
    n_mean = p.CAT_G_MAX / p.CAT_PEAK_TO_MEAN - math.sin(math.radians(p.CAT_RAIL_ELEV_DEG))
    return rho * n_mean * p.CAT_STROKE * p.CLMAX_3D / p.CAT_EXIT_V_FACTOR ** 2


# ── the drive: motor, shaft power, level flight, climb ──────────────────────

def _motor(P_shaft, V_air):
    """KV / Rm / I0 motor model from first principles (the frame's climb model):
    omega at a J = 0.70 fixed-pitch match, torque = P/omega, current =
    torque/kt + I0, terminal voltage = omega/Kv + I Rm. Catalogue constants live."""
    p = _pd26e()
    n_rps = V_air / (0.70 * p.PROP_D) if V_air > 0 else 50.0
    rpm = max(60.0 * n_rps, 1500.0)
    omega = rpm * 2.0 * math.pi / 60.0
    kt = 60.0 / (2.0 * math.pi * p.MOTOR_KV)
    current = (P_shaft / omega) / kt + p.MOTOR_I0
    volts = omega * kt + current * p.MOTOR_RM
    return P_shaft / (volts * current)


def _shaft_available(rho):
    """Shaft power the FROZEN motor delivers at density rho: the frame's WOT table
    interpolated in density (held flat outside it) times the frozen factor
    pd26e.MOTOR_POWER_FACTOR. (Layer 1 passes MTOW to pd26e.shaft_power_available,
    which then uses the constant-loading factor of THAT mass, 1.3190, not the
    frozen 1.32: see LE_CLIMB_ENERGY.)"""
    p = _pd26e()
    tab = p.SHAFT_WOT_TABLE
    if rho <= tab[0][0]:
        base = tab[0][1]
    elif rho >= tab[-1][0]:
        base = tab[-1][1]
    else:
        base = tab[-1][1]
        for (r0, p0), (r1, p1) in zip(tab, tab[1:]):
            if r0 <= rho <= r1:
                base = p0 + (p1 - p0) * (rho - r0) / (r1 - r0)
                break
    return p.MOTOR_POWER_FACTOR * base


def _le_polar(V, rho, mu):
    """The EW fit's component drag build-up, called from the frame's own build-up
    function with the turret and the Starlink fairing off and the mast gimbals
    and dome on (the closed well is flush, no excrescence). A design input."""
    return _pd26e().drag_polar(V, rho, mu, gimbal=False, masts=True, starlink=False)


def _le_level(V, m, rho, mu, hotel):
    """Level flight at (V, m, rho): D = q S (CD0 + k CL^2); shaft power at the
    cited cruise prop efficiency; electrical power through the cited motor x ESC
    efficiencies, plus hotel."""
    p = _pd26e()
    cd0, k, _e, _parts = _le_polar(V, rho, mu)
    q = 0.5 * rho * V * V
    cl = m * G_STD / (q * p.S_REF)
    cd = cd0 + k * cl * cl
    D = q * p.S_REF * cd
    P_sh = D * V / p.ETA_PROP_CRUISE
    P_el = P_sh / (p.ETA_M_CRUISE_CITED * p.ETA_ESC_CRUISE_CITED) + hotel
    return dict(V=V, cl=cl, cd0=cd0, k=k, cd=cd, D=D, P_sh=P_sh, P_el=P_el, LD=cl / cd, q=q)


def _le_min_power_speed(m, rho, mu):
    """Newton solve of dP_el/dV = 0 (derivatives by central differences): the
    unconstrained minimum-power (best-endurance) speed on the EW polar. Hotel is
    additive, so it does not move the minimiser. Returns TAS in m/s."""
    def P(v):
        return _le_level(v, m, rho, mu, 0.0)["P_el"]

    def dP(v, h=1e-3):
        return (P(v + h) - P(v - h)) / (2.0 * h)
    V = 1.6 * _stall(m, rho)
    for _ in range(80):
        f = dP(V)
        fp = (dP(V + 1e-2) - dP(V - 1e-2)) / 2e-2
        step = f / fp
        V -= step
        if abs(step) < 1e-11:
            break
    return V


def _le_cruise(m=None, h=None, dT=0.0, hotel=None):
    """(Hotel defaults to the design's pd.HOTEL_W, read live: the hotel claims check
    that number on their own, so a wrong hotel is caught there and not smeared over
    every performance claim.) The best-endurance point on the EW polar, solved here: the Newton
    minimum-power speed, bounded below by 1.3 Vs (pd26e.CRUISE_VS_MARGIN) from
    the lift equation. Returns the level-flight dict plus `V_opt`, `V_floor`
    and `bound` (True if the 1.3 Vs floor binds)."""
    p, l = _pd26e(), _pd()
    m = l.MTOW if m is None else m
    h = (l.STATION_ALT) if h is None else h
    hotel = l.HOTEL_W if hotel is None else hotel
    rho, T, mu = _isa(h, dT)
    V_opt = _le_min_power_speed(m, rho, mu)
    V_floor = p.CRUISE_VS_MARGIN * _stall(m, rho)
    V = max(V_opt, V_floor)
    out = _le_level(V, m, rho, mu, hotel)
    out.update(V_opt=V_opt, V_floor=V_floor, bound=V_floor >= V_opt, rho=rho, T=T, mu=mu)
    return out


def _le_climb(m=None, h0=None, h1=None, dT=0.0, hotel=None):
    """Climb energy by 100 m steps at 1.3 Vs: level shaft power at the CLIMB prop
    efficiency plus m g RoC / eta, RoC the smaller of 3 m/s and what the frozen
    motor gives; electrical power through the KV/Rm/I0 motor model and the flat
    ESC efficiency, plus hotel. Returns (Wh, s, RoC at the top)."""
    p, l = _pd26e(), _pd()
    m = l.MTOW if m is None else m
    h0 = l.FIELD_ELEV_DESIGN if h0 is None else h0
    h1 = l.STATION_ALT if h1 is None else h1
    hotel = l.HOTEL_W if hotel is None else hotel
    E, t, h, roc_top = 0.0, 0.0, h0, None
    while h < h1 - 1e-9:
        rho, _T, mu = _isa(h, dT)
        V = p.CRUISE_VS_MARGIN * _stall(m, rho)
        cd0, k, _e, _parts = _le_polar(V, rho, mu)
        q = 0.5 * rho * V * V
        cl = m * G_STD / (q * p.S_REF)
        D = q * p.S_REF * (cd0 + k * cl * cl)
        P_lvl = D * V / p.ETA_PROP_CLIMB
        roc = min(p.CLIMB_ROC_TARGET,
                  (_shaft_available(rho) - P_lvl) * p.ETA_PROP_CLIMB / (m * G_STD))
        if roc <= 0.05:
            return float("inf"), float("inf"), roc
        P_sh = P_lvl + m * G_STD * roc / p.ETA_PROP_CLIMB
        P_el = P_sh / (_motor(P_sh, V) * p.ETA_ESC) + hotel
        dt = p.CLIMB_STEP_M / roc
        E += P_el * dt / 3600.0
        t += dt
        h += p.CLIMB_STEP_M
        roc_top = roc
    return E, t, roc_top


# ── the hotel, per EMCON mode (F.7A decomposition) ─────────────────────────

P_MAST_RF_W, MAST_WALL_TO_RF = 10.0, 0.35     # CITED F.7A: 10 W RF at 35 % wall-to-RF
_HOTEL_KEPT = ("Jetson", "flight controller", "mast-gimbal RF suite", "dome mast",
               "servo quiescent", "DC/DC conversion")


def _le_hotel_base():
    """The 26E's hotel list with the camera, cryocooler, gimbal electronics, gimbal
    motors and the Starlink terminal left out: the six items that stay."""
    items = _pd26e().HOTEL_ITEMS
    kept = [w for n, w, _s in items if n.startswith(_HOTEL_KEPT)]
    assert len(kept) == len(_HOTEL_KEPT), "hotel item names changed in the parent"
    return sum(kept)


def _le_cluster(mode):
    """Cluster electrical draw in an EMCON mode, W: masts transmitting x
    electrical W per mast x duty + gimbal servo W. EMCON table read live."""
    n, duty, servo, _note = _pd().EMCON[mode]
    rf = _pd().EMCON1_RF_W if mode == "EMCON-1 MINIMAL" else P_MAST_RF_W
    return n * (rf / MAST_WALL_TO_RF) * duty + servo


def _le_hotel(mode=None, cold=False):
    """Hotel at the pack, W: kept base + SDR core idle + cluster in the mode
    (+ cluster heaters at the cold corner)."""
    l = _pd()
    mode = l.EMCON_DESIGN if mode is None else mode
    return (_le_hotel_base() + l.P_CORE_W + _le_cluster(mode)
            + (l.P_CLUSTER_HEATERS_W if cold else 0.0))


# ── mass, balance, pack ───────────────────────────────────────────────────

def _le_nose_module_kg(dP):
    """A forward module of dP parallel 12S strings of the frame's cell at the
    main module's cell fraction: n m_cell / f_cell."""
    p = _pd26e()
    return p.PACK_S * dP * p.BASELINE_CELL["mass"] / p.PACK_CELL_FRAC


def _le_core_kg():
    """The SDR core as the sum of its five build-up rows."""
    return sum(m for _n, m, _s in _pd().SDR_CORE_ITEMS)


def _le_rows(dP=None, ballast=0.0, masts=True, dome=True, core=True):
    """The EW-fit weight statement rebuilt here: (name, kg, x, z). The frozen
    frame's rows less the turret, the Starlink and the two rows that scale with
    the fit (pack mounting, recovery); then the pack mounting at STRUCT_PACK_FRAC
    of ALL the pack mass, the forward module, the core, the closure panel, the
    harness delta, optional ballast, and the recovery row as the fixed point
    m_rec = REC_FRAC (m_rest + m_rec). Strings default to the adopted count."""
    p, l = _pd26e(), _pd()
    dP = l.DP_NOSE if dP is None else dP
    rows = []
    for name, m, x, z, _b in p.MASS_ITEMS:
        if name.startswith(("gimbal (", "Starlink", "recovery system", "pack mounting")):
            continue
        if name.startswith("mast gimbals") and not masts:
            continue
        if name.startswith("dorsal dome") and not dome:
            continue
        rows.append((name, m, x, z))
    m_nose = _le_nose_module_kg(dP)
    rows.append(("pack mounting", p.STRUCT_PACK_FRAC * (p.PACK_MASS + m_nose),
                 p.X_PACK_C, p.Z_PACK - 0.03))
    if dP > 0:
        rows.append(("forward pack module", m_nose, l.X_NOSE_MODULE, l.Z_NOSE_MODULE))
    if core:
        rows.append(("EW SDR core", _le_core_kg(), l.X_SDR_CORE, l.Z_SDR_CORE))
    rows.append(("turret-well closure panel", l.M_WELL_CLOSURE, p.X_GIMBAL, l.Z_WELL_CLOSURE))
    rows.append(("cluster harness delta", l.M_HARNESS_DELTA,
                 0.5 * (l.X_SDR_CORE + p.X_MAST_GIMBAL), 0.0))
    if ballast > 0.0:
        rows.append(("nose ballast", ballast, p.X_BALLAST, -0.05))
    rest = sum(r[1] for r in rows)
    m_rec = p.REC_FRAC * rest / (1.0 - p.REC_FRAC)
    rows.append(("recovery system", m_rec, p.X_REC_ROW,
                 p.REC_SPLIT[0] * 0.10 + p.REC_SPLIT[1] * p.Z_REC_BAG))
    return rows


def _le_mass(rows=None, **kw):
    """(mass, x_cg, z_cg) of a weight statement."""
    rows = _le_rows(**kw) if rows is None else rows
    m = sum(r[1] for r in rows)
    return (m, sum(r[1] * r[2] for r in rows) / m, sum(r[1] * r[3] for r in rows) / m)


def _le_cg_frac(**kw):
    """CG as a fraction of MAC for a fit."""
    p = _pd26e()
    return (_le_mass(**kw)[1] - p.X_MAC_LE) / p.MAC


_LE_FITS = (dict(), dict(masts=False), dict(dome=False),
            dict(masts=False, dome=False), dict(masts=False, dome=False, core=False))


def _le_cg_limits(dP=None, ballast=0.0):
    """(forward, aft) CG over the five fits of the EW statement, % MAC as fractions."""
    cgs = [_le_cg_frac(dP=dP, ballast=ballast, **kw) for kw in _LE_FITS]
    return min(cgs), max(cgs)


def _le_sm_aft(dP=None, ballast=0.0):
    return _neutral_point()[0] - _le_cg_limits(dP, ballast)[1]


def _le_strings_to_close(sm, p_max=40):
    """Least number of forward strings with the worst-fit aft margin >= sm."""
    for dP in range(p_max + 1):
        if _le_sm_aft(dP) >= sm:
            return dP
    return None


def _le_ballast_to_close(sm, dP=0):
    """Nose ballast putting the worst-fit aft margin on sm at dP strings (bisection)."""
    if _le_sm_aft(dP, 0.0) >= sm:
        return 0.0
    lo, hi = 0.0, 12.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if _le_sm_aft(dP, mid) < sm:
            lo = mid
        else:
            hi = mid
    return hi


def _le_launcher_ceiling():
    """Mass at which the hot-and-high corner launch reaches the peak-g gate:
    the launcher rule's wing loading times the frozen wing area."""
    return _ws_launcher() * _pd26e().S_REF


def _le_strings_matched():
    """Largest string count, within the well, whose MTOW does not exceed the 26E's
    (the mass-matched fit): scan upward."""
    p, l = _pd26e(), _pd()
    best = 0
    for dP in range(1, l.NOSE_P_MAX_VOLUME + 1):
        if _le_mass(dP=dP)[0] <= p.MTOW:
            best = dP
    return best


def _le_pack(dP=None):
    """The pack from cell counts: cells, nominal Wh, usable Wh, kg."""
    p, l = _pd26e(), _pd()
    dP = l.DP_NOSE if dP is None else dP
    P = p.PACK["P"] + dP
    cells = p.PACK_S * P
    c = p.BASELINE_CELL
    return dict(P=P, cells=cells, E_nom=cells * c["Ah"] * c["V_nom"],
                E_use=cells * c["Ah"] * c["V_nom"] * p.DOD_USABLE,
                m=cells * c["mass"] / p.PACK_CELL_FRAC)


# ── the mission: climb + station + glide-down, reserve held ───────────────────

def _le_mission(m=None, h_field=None, h_agl=None, dT=0.0, hotel=None, E_usable=None):
    """On-station hours from the energy bookkeeping: usable / (1 + reserve) less the
    climb less the glide-down on hotel, divided by station power. Climb and cruise
    are this file's."""
    p, l = _pd26e(), _pd()
    m = l.MTOW if m is None else m
    h_field = l.FIELD_ELEV_DESIGN if h_field is None else h_field
    h_agl = l.H_AGL_STATION if h_agl is None else h_agl
    hotel = l.HOTEL_W if hotel is None else hotel
    E_usable = _le_pack()["E_use"] if E_usable is None else E_usable
    E_climb, t_climb, roc = _le_climb(m, h_field, h_field + h_agl, dT, hotel)
    c = _le_cruise(m=m, h=h_field + h_agl, dT=dT, hotel=hotel)
    E_desc = hotel * (h_agl / p.DESCENT_RATE) / 3600.0
    E_station = E_usable / (1.0 + p.RESERVE_FRAC) - E_climb - E_desc
    return dict(t=E_station / c["P_el"], E_climb=E_climb, t_climb=t_climb, roc=roc,
                E_desc=E_desc, E_station=E_station, cruise=c, E_usable=E_usable)


def _le_fleet(t_station=None):
    """Airframes to hold THREE_UP on station: cycle = station + climb + two transits
    + recharge; need = three_up x cycle / station; round up."""
    l = _pd()
    mis = _le_mission()
    t_station = mis["t"] if t_station is None else t_station
    V = mis["cruise"]["V"]
    t_turn = mis["t_climb"] / 3600.0 + 2.0 * l.TRANSIT_KM * 1000.0 / V / 3600.0 + l.T_RECHARGE_H
    cycle = t_station + t_turn
    need = l.THREE_UP * cycle / t_station
    return dict(t_turn=t_turn, cycle=cycle, need=need, n=math.ceil(need - 1e-9))


# ── launch ────────────────────────────────────────────────────────────────

def _le_launch(m=None, h=0.0, dT=0.0):
    """Catapult exit at 1.2 Vs at the field density, KE = m V^2 / 2, the mean rail
    acceleration on the frame's stroke, and the peak load factor
    (a/g + sin rail elevation) x peak/mean."""
    p, l = _pd26e(), _pd()
    m = l.MTOW if m is None else m
    rho = _isa(h, dT)[0]
    Vx = p.CAT_EXIT_V_FACTOR * _stall(m, rho)
    a_g = Vx * Vx / (2.0 * p.CAT_STROKE * G_STD)
    peak = p.CAT_PEAK_TO_MEAN * (a_g + math.sin(math.radians(p.CAT_RAIL_ELEV_DEG)))
    return dict(Vx=Vx, KE=0.5 * m * Vx * Vx, a_g=a_g, peak=peak, rho=rho)


# ── V-n and the frozen wing ─────────────────────────────────────────────────

def _le_speeds(m=None):
    """The V-n speeds from the independent cruise point: V_C (EAS) = V_TAS
    sqrt(sigma); V_Cmax = factor V_C; V_D = V_Cmax / 0.9 (USAR.335(b)); V_S1; V_A."""
    s = _sd26e()
    m = _pd().MTOW if m is None else m
    c = _le_cruise()
    sigma = c["rho"] / _isa(0.0)[0]
    Vc = c["V"] * math.sqrt(sigma)
    Vcmax = s.V_CMAX_FACTOR * Vc
    Vs1 = _stall(m)
    return dict(VC=Vc, VCmax=Vcmax, VD=Vcmax / 0.9, VS1=Vs1,
                VA=Vs1 * math.sqrt(s.N_LIMIT_MANOEUVRE))


def _le_gust(V_eas, ude, m):
    """Pratt-Walker gust load factor (CS-VLA 341 form).
    mu_g = 2 (W/S) / (rho0 c a g), Kg = 0.88 mu_g / (5.3 + mu_g),
    dn = rho0 V a Kg Ude / (2 W/S). Returns (n_pos, n_neg, Kg, mu_g)."""
    p = _pd26e()
    rho0 = _isa(0.0)[0]
    a = _lift_slope()
    ws = m * G_STD / p.S_REF
    mu_g = 2.0 * ws / (rho0 * p.MAC * a * G_STD)
    kg = 0.88 * mu_g / (5.3 + mu_g)
    dn = rho0 * V_eas * a * kg * ude / (2.0 * ws)
    return 1.0 + dn, 1.0 - dn, kg, mu_g


def _le_limit(m=None, speeds=None):
    """(n_pos, n_neg): the manoeuvre floor and the three gust points; the negative
    bounded by what the inverted wing can pull (sd.CLMAX_NEG_FACTOR x CLmax, the
    26E's decision, read live)."""
    s, p = _sd26e(), _pd26e()
    m = _pd().MTOW if m is None else m
    v = _le_speeds() if speeds is None else speeds
    n_pos = max(s.N_LIMIT_MANOEUVRE,
                _le_gust(v["VC"], s.UDE_VC, m)[0],
                _le_gust(v["VCmax"], s.UDE_VC, m)[0],
                _le_gust(v["VD"], s.UDE_VD, m)[0])
    vs_neg = _stall(m, cl=_sd().CLMAX_NEG_FACTOR * p.CLMAX_3D)
    n_att = -(v["VCmax"] / vs_neg) ** 2
    n_neg = min(s.N_LIMIT_NEG_MIN, _le_gust(v["VC"], s.UDE_VC, m)[1],
                _le_gust(v["VCmax"], s.UDE_VC, m)[1])
    return n_pos, max(n_neg, n_att)


def _schrenk_root(n, m, masts=True):
    """Root shear and bending moment on one semi-span, CLOSED FORM. Schrenk's
    loading is the mean of the planform and the equal-area ellipse, so its
    centroid is the mean of the two centroids: trapezoid y_t = (b/6)(1+2 lam)/
    (1+lam), ellipse y_e = 4 (b/2)/(3 pi). The frozen wing's own mass relieves
    it (WING_KG_M2 S, a common part: it does not scale with the derivative's
    MTOW); the mast gimbal is a point mass at its station."""
    p = _pd26e()
    lam = p.TAPER
    y_t = (p.B_SPAN / 6.0) * (1.0 + 2.0 * lam) / (1.0 + lam)
    y_e = 4.0 * (p.B_SPAN / 2.0) / (3.0 * math.pi)
    y_bar = 0.5 * (y_t + y_e)
    shear = n * G_STD * (m - p.WING_KG_M2 * p.S_REF) / 2.0
    moment = shear * y_bar
    if masts:
        shear -= n * G_STD * p.MAST_GIMBAL_MASS
        moment -= n * G_STD * p.MAST_GIMBAL_MASS * p.Y_MAST_GIMBAL
    return shear, moment


def _le_wing_cases():
    """Every fit at its own gust g and its own point masses: (masts?, mass, n_pos,
    ultimate root moment, ultimate root shear) for the five fits."""
    s = _sd26e()
    out = []
    for kw in _LE_FITS:
        m = _le_mass(**kw)[0]
        n = _le_limit(m)[0]
        sh, mo = _schrenk_root(n * s.SF_ULT, m, masts=kw.get("masts", True))
        out.append(dict(kw=kw, masts=kw.get("masts", True), m=m, n=n, M_ult=mo, V_ult=sh))
    return out


def _spar26e():
    """The FROZEN spar: the 26E's own sizing call on the 26E's own ultimate root
    loads (frozen parent functions, default 26E state). A common part."""
    s = _sd26e()
    _ys, _w, shear, moment = s.spanwise_loads(s.N_LIMIT_POS * s.SF_ULT)
    return s.spar_size(moment[0], shear[0])


# ── the tail, the boom, trim ─────────────────────────────────────────────────

def _le_tail_load_ult(m=None, speeds=None, n_pos=None):
    """Horizontal-tail ultimate load: the tail's own gust increment at V_Cmax plus
    the balancing load at (n - 1), times 1.5."""
    p, s = _pd26e(), _sd26e()
    m = _pd().MTOW if m is None else m
    v = _le_speeds() if speeds is None else speeds
    n_pos = _le_limit(m, v)[0] if n_pos is None else n_pos
    q = 0.5 * _isa(0.0)[0] * v["VCmax"] ** 2
    a_t = _lift_slope(ar=p.AR_HT)
    L_gust = q * p.S_HT * a_t * (s.UDE_VC / v["VCmax"]) * p.ETA_TAIL
    L_trim = (n_pos - 1.0) * m * G_STD * p.MAC * 0.15 / p.L_TAIL
    return s.SF_ULT * (L_gust + L_trim)


def _boom26e():
    """The frozen tail boom: a thin carbon tube cantilever, wall solved for the
    design bending stress on half the 26E's tail ultimate load (frozen parent
    function, 26E state), rounded up to 0.25 mm; then the Euler-Bernoulli first
    bending frequency of the bare tube."""
    p, s = _pd26e(), _sd26e()
    L = p.L_TAIL - 0.25 * p.MAC + 0.05
    M = 0.5 * s.tail_load_ult()[0] * L
    ro = s.BOOM_OD / 2.0

    def inertia(t):
        return math.pi / 4.0 * (ro ** 4 - (ro - t) ** 4)

    t = 0.00025
    while M * ro / inertia(t) > s.SIG_TUBE:
        t += 0.00025
    I = inertia(t)
    m_per_l = math.pi * (ro ** 2 - (ro - t) ** 2) * s.RHO_CFRP
    f1 = (1.875 ** 2 / (2.0 * math.pi)) * math.sqrt(s.E_TUBE * I / (m_per_l * L ** 4))
    return dict(L=L, M=M, t=t, I=I, m_per_l=m_per_l, f1=f1, sig=M * ro / I)


# model constants typed inside the parent's trim() body (snapshot-declared where used)
_TRIM_ALPHA0_DEG = -3.5       # zero-lift angle of attack of the wing
_TRIM_TAU_E = 0.55            # elevator effectiveness, 35 % chord flap
_TRIM_EPS0_NUM = 0.4          # eps0 = 0.4 / (pi AR): downwash at zero wing lift


def _le_trim(cg, V_eas, m, i_t_deg=None):
    """Longitudinal trim: wing CL, tail CL, elevator (deg), alpha (deg) at (cg as a
    fraction of MAC, V_eas, m), at the frozen tail incidence. Lift and moment
    balance, solved by eliminating the elevator (the parent solves the same two
    linear equations by Cramer's rule)."""
    p, s = _pd26e(), _sd26e()
    i_t = math.radians(s.I_TAIL_DEG if i_t_deg is None else i_t_deg)
    a_w, a_t = _lift_slope(), _lift_slope(ar=p.AR_HT)
    deps = 2.0 * a_w / (math.pi * p.AR)
    x_ac = p.X_AC_WING - _neutral_point()[1]
    q = 0.5 * _isa(0.0)[0] * V_eas ** 2
    CL = m * G_STD / (q * p.S_REF)
    st = p.S_HT / p.S_REF * p.ETA_TAIL          # tail lift in wing-area units
    vh = p.VH_EFF * p.ETA_TAIL                  # tail moment in wing-area units
    a0 = math.radians(_TRIM_ALPHA0_DEG)
    eps0 = _TRIM_EPS0_NUM / (math.pi * p.AR)
    tau = _TRIM_TAU_E
    # tail lift coefficient as a function of (alpha, de), wing lift likewise:
    #   CL_t = a_t [(1 - deps) alpha + i_t - eps0 + tau de],  CL_w = a_w (alpha - a0)
    # lift:   CL_w + st CL_t = CL ;  moment: CL_w (cg - x_ac) + Cm0 - vh CL_t = 0
    # Eliminate de through CL_t: lift gives CL_t = (CL - CL_w)/st; the moment equation
    # then fixes CL_w alone.
    #   CL_w (cg - x_ac) + Cm0 - (vh/st)(CL - CL_w) = 0
    CL_w = ((vh / st) * CL - p.CM0_AIRFOIL) / ((cg - x_ac) + vh / st)
    CL_t = (CL - CL_w) / st
    alpha = CL_w / a_w + a0
    de = (CL_t / a_t - (1.0 - deps) * alpha - i_t + eps0) / tau
    return CL_w, CL_t, math.degrees(de), math.degrees(alpha)


def _le_trim_drag(cg, m, V_eas, V_tas, rho, mu, i_t_deg=None):
    """The drag the trim costs against the untrimmed polar: the wing carrying more
    than the aircraft's lift when the tail downloads, k (CL_w^2 - CL^2); the tail's
    induced drag, (S_ht/S) eta CL_t^2 / (pi AR_ht e_ht); the elevator profile
    increment (S_ht/S) eta c de^2."""
    p, l, sd = _pd26e(), _pd(), _sd()
    CL_w, CL_t, de, _al = _le_trim(cg, V_eas, m, i_t_deg)
    cd0, k, _e, _parts = _le_polar(V_tas, rho, mu)
    q = 0.5 * _isa(0.0)[0] * V_eas ** 2
    CL = m * G_STD / (q * p.S_REF)
    st = p.S_HT / p.S_REF * p.ETA_TAIL
    cdi_w = k * (CL_w ** 2 - CL ** 2)
    cdi_t = st * CL_t ** 2 / (math.pi * p.AR_HT * p.OSWALD_HT)
    cd_de = st * sd.CD_DE_PER_DEG2 * de ** 2
    return dict(CL=CL, CL_w=CL_w, CL_t=CL_t, de=de, cdi_w=cdi_w, cdi_t=cdi_t, cd_de=cd_de,
                dCD=cdi_w + cdi_t + cd_de, CD_ref=cd0 + k * CL * CL,
                LD_ref=CL / (cd0 + k * CL * CL))


# ── control ─────────────────────────────────────────────────────────────────

def _roll(V_eas):
    """Aileron power, roll damping, helix angle and roll rate (strip theory):
    Cl_da = 2 a tau / (S b) int c(y) y dy over the aileron span,
    Clp = -(a/12)(1 + 3 lam)/(1 + lam),  pb/2V = -Cl_da da / Clp."""
    p, s = _pd26e(), _sd26e()
    a = _lift_slope()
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
    return cl_da, clp, pb2v, math.degrees(pb2v * 2.0 * V_eas / p.B_SPAN)


def _yaw_coeffs():
    """Rudder power and weathercock stiffness: Cn_dr = Vv a_v 0.5 eta_t (rudder on
    both fins, tau 0.5), Cn_beta = Vv a_v eta_t - 0.0015 (pod term). Literals 0.5
    and 0.0015 are typed inside fischer26e_sd.yaw_authority (snapshot-declared)."""
    p = _pd26e()
    a_v = _lift_slope(ar=p.AR_VT)
    vv = 2.0 * p.S_VT * p.L_TAIL / (p.S_REF * p.B_SPAN)
    return vv * a_v * 0.5 * p.ETA_TAIL, vv * a_v * p.ETA_TAIL - 0.0015


def _crosswind_limit(V_exit):
    """The crosswind the two rudders hold at full travel at the rail-exit speed:
    beta_max = Cn_dr dr_max / Cn_beta, crosswind = V tan(beta_max)."""
    cn_dr, cn_b = _yaw_coeffs()
    return V_exit * math.tan(cn_dr * math.radians(_sd26e().DR_MAX) / cn_b)


# ── the pylon, the DOM, the tray, the panel ────────────────────────────────

def _slew():
    """Mast-triplet slew reaction: I_slew = 3 x (100 g rod of the mast length pivoted
    at the pod axis, offset by the pod radius) + half the remaining pod mass as a
    solid cylinder; S-curve peak acceleration = 2 omega / ramp; T = I alpha.
    Inputs (F.7A masses, 3 rad/s, 250 ms ramp, rotating share) read from layer 2."""
    p, sd = _pd26e(), _sd()
    r = p.MAST_GIMBAL_D / 2.0
    m_mast = sd.M_MAST_LRU_G / 1000.0
    n = sd.N_MASTS_PER_GIMBAL
    I_masts = n * m_mast * (p.MAST_L ** 2 / 3.0 + r ** 2)
    I_pod = (p.MAST_GIMBAL_MASS - n * m_mast) * sd.ROT_FRAC_POD * r ** 2 / 2.0
    I = I_masts + I_pod
    alpha = 2.0 * sd.OMEGA_SLEW / (sd.T_SLEW_RAMP_MS / 1000.0)
    return dict(I=I, I_masts=I_masts, I_pod=I_pod, alpha=alpha, T=I * alpha,
                H=I * sd.OMEGA_SLEW)


def _pylon_cda():
    """Drag area of one mast-gimbal pod with its three masts, from the frame's own
    drag coefficients: CD_pod pi r^2 + CD_mast x 3 L d."""
    p = _pd26e()
    return (p.CD_MAST_POD * math.pi * (p.MAST_GIMBAL_D / 2.0) ** 2
            + p.CD_MAST * _sd().N_MASTS_PER_GIMBAL * p.MAST_L * p.MAST_D)


def _tray_kg():
    """Forward tray: the forward pack module plus the SDR core on one tray."""
    return _le_nose_module_kg(_pd().DP_NOSE) + _le_core_kg()


def _tray_geometry():
    """(x_tray, z_tray, arm to the keel bulkhead): the mass-weighted tray centroid
    and its cantilever from the gimbal bulkhead (the aft face of the turret well)."""
    p, l = _pd26e(), _pd()
    mn, mc = _le_nose_module_kg(l.DP_NOSE), _le_core_kg()
    x = (mn * l.X_NOSE_MODULE + mc * l.X_SDR_CORE) / (mn + mc)
    z = (mn * l.Z_NOSE_MODULE + mc * l.Z_SDR_CORE) / (mn + mc)
    bulkhead = p.X_GIMBAL + 0.5 * p.GIMBAL_D + 0.02
    return x, z, bulkhead - x


def _roll_strike(z_item, y_item, z_lowest):
    """Roll angle at which a wing-hung item touches the ground: atan((z - z_low)/y)."""
    return math.degrees(math.atan2(z_item - z_lowest, y_item))


def _mast_pod_bottom_z():
    """Mast pod bottom: the mast-gimbal row's z (wing station less 0.12 m) less the
    pod radius."""
    p = _pd26e()
    row = [r for r in p.MASS_ITEMS if r[0].startswith("mast gimbals")][0]
    return row[3] - p.MAST_GIMBAL_D / 2.0


def _canopy_area(m=None):
    """Canopy drag area for the 5 m/s descent at the mountain field: S = 2 m g / (rho v^2 CD)."""
    p, s = _pd26e(), _sd26e()
    m = _pd().MTOW if m is None else m
    rho = _isa(p.FIELD_ELEV_MAX)[0]
    return 2.0 * m * G_STD / (rho * p.RECOVERY_SINK_V ** 2 * s.CD_CANOPY)


def _le_glide(h_agl=None):
    """Dead-stick best glide of the EW fit with the prop folded, on the EW polar at
    the station density: CL* = sqrt(CD0/k), L/D = CL*/(2 CD0) (the parabolic-polar
    optimum), range = L/D x height. Polar evaluated at the derived cruise speed."""
    l = _pd()
    h_agl = l.H_AGL_STATION if h_agl is None else h_agl
    rho, _T, mu = _isa(l.STATION_ALT)
    cd0, k, _e, _parts = _le_polar(_le_cruise()["V"], rho, mu)
    ld = math.sqrt(cd0 / k) / (2.0 * cd0)
    return ld, ld * h_agl


def _le_launch_drag(h=0.0, dT=0.0, m=None):
    """Drag at the rail-exit speed on the EW-fit polar: q S (CD0 + k CL^2) with the
    turret and the Starlink fairing off. The frame's launch_case evaluates this on
    its own default polar (turret and Starlink on)."""
    p, l = _pd26e(), _pd()
    m = l.MTOW if m is None else m
    rho, _T, mu = _isa(h, dT)
    V = p.CAT_EXIT_V_FACTOR * _stall(m, rho)
    cd0, k, _e, _parts = _le_polar(V, rho, mu)
    q = 0.5 * rho * V * V
    cl = m * G_STD / (q * p.S_REF)
    return q * p.S_REF * (cd0 + k * cl * cl)


def _panel_pressure():
    """Limit pressure on the closure panel: the largest magnitude of the belly Cp band
    (sd.CP_PANEL_BAND_PCT, a cited assumption, live) times the dynamic pressure at the
    independent V_D."""
    return (max(abs(c) for c in _sd().CP_PANEL_BAND_PCT) / 100.0
            * 0.5 * _isa(0.0)[0] * _le_speeds()["VD"] ** 2)


def _belly_z():
    """Pod belly at its maximum section, z (m) from the pod centreline."""
    return -_pd26e().D_POD_EQ / 2.0


def _wing_tip_lower_z():
    """Lower surface of the wing at the tip: on the pod crown at the root, rising at the
    dihedral angle."""
    p = _pd26e()
    return p.D_POD_EQ / 2.0 + (p.B_SPAN / 2.0) * math.tan(math.radians(p.DIHEDRAL))


def _trim_worst():
    """Largest |elevator| (deg) over the five fits at V_C and at the slow case
    (sd.V_TRIM_SLOWEST_FACTOR x V_S1, the 26E's own rule, live)."""
    v, sd = _le_speeds(), _sd()
    return max(abs(_le_trim(_le_cg_frac(**kw), vv, _le_mass(**kw)[0])[2])
               for kw in _LE_FITS for vv in (v["VC"], sd.V_TRIM_SLOWEST_FACTOR * v["VS1"]))


def _trim_cruise(i_t_deg=None):
    """Trim drag of the full set at the derived cruise, at the station density."""
    l = _pd()
    v, c = _le_speeds(), _le_cruise()
    rho, _T, mu = _isa(l.STATION_ALT)
    return _le_trim_drag(_le_cg_frac(), _le_mass()[0], v["VC"], c["V"], rho, mu, i_t_deg)


def _trim_full():
    """Trim of the full set at V_C: (CL_w, CL_t, de deg, alpha deg)."""
    return _le_trim(_le_cg_frac(), _le_speeds()["VC"], _le_mass()[0])


# ═══════════════════════════════════════════
# THE CLAIMS
# ═══════════════════════════════════════════

_PD_PG = "pages_fischer26ele_pd.md"
_SD_PG = "pages_fischer26ele_sd.md"


# ── revision 8-11 ports (HANDOVER 2026-11-02): second implementations of the layer-3
# derivative numbers, computed here from layers 1-2 and the ASSUMED constants the layer-3
# module carries (named in snapshot_of). No layer-3 module is imported; the live cruise
# point is read through _le_cruise(), so a re-baseline fails these.
def _le_dr_sigma_v(wind_ms=1.5, tas_frac=0.02, hdg_deg=2.0):
    """Unaided dead-reckoning velocity 1-sigma: the parent fcs's three ASSUMED error sources
    RSS'd at the 26E-LE's live cruise TAS (nav section 2 / fcs section 6)."""
    V = _le_cruise()["V"]
    return math.sqrt(wind_ms ** 2 + (tas_frac * V) ** 2 + (V * math.radians(hdg_deg)) ** 2)


def _le_js_standoff_m(erp_w, tolerated_js_db, s_min_dbw=-158.5, g_rx_dbi=0.0, f_hz=1575.42e6):
    """Range at which a jammer's free-space J/S at the aircraft's own L1 antenna equals the tolerated
    value: FSPL(d) = 10 log ERP + G - S_min - J/S, inverted (FSPL = 20 log d + 20 log f - 147.55)."""
    fspl = 10.0 * math.log10(erp_w) + g_rx_dbi - s_min_dbw - tolerated_js_db
    return 10.0 ** ((fspl - 20.0 * math.log10(f_hz) + 147.55) / 20.0)


def _le_orbit_power_w(bank_deg=20.0):
    """Station pack power on a steady orbit at bank_deg: layer 1's polar at the load factor's mass
    (lift = n W), the way wind's p_orbit_mean does it through pd.power_required_level."""
    p, l = _pd26e(), _pd()
    n = 1.0 / math.cos(math.radians(bank_deg))
    rho, T, mu = _isa(l.STATION_ALT)
    return l.power_required_level(l.MTOW * n, l.V_CRUISE_DESIGN, rho, mu)[0]


def _le_racetrack(bank_deg=20.0):
    """The racetrack hold on layer 1's figures, the way mass.pattern() builds it: turn radius V^2/(g tan phi) at
    the cruise TAS, a 180 deg turn of pi R / V, the leg the stand-off band leaves after two turn radii, and the
    time fraction of the calm lap spent turning."""
    l = _pd()
    phi = math.radians(bank_deg)
    r = l.V_CRUISE_DESIGN ** 2 / (l.G0 * math.tan(phi))
    t_turn = math.pi * r / l.V_CRUISE_DESIGN
    leg = (l.STANDOFF_MAX_KM - l.STANDOFF_MIN_KM) * 1000.0 - 2.0 * r
    lap = 2.0 * leg / l.V_CRUISE_DESIGN + 2.0 * t_turn
    return dict(R=r, t_turn=t_turn, leg=leg, lap=lap, f_turn=2.0 * t_turn / lap)


CLAIMS: List[Claim] = [

    # ═══════════════════ mass and balance ═══════════════════
    Claim(
        id="LE_MTOW_ROWSUM",
        category="Fischer 26E-LE / mass and balance",
        title="MTOW from the weight statement rebuilt here",
        claim="61.412 kg: the frozen 26E rows less the turret, the Starlink and the two rows that "
              "scale with the fit, plus the pack mounting at its fraction of ALL the pack, the "
              "forward module, the SDR core, the closure panel, the harness delta and the recovery "
              "row as its fixed point (pd.MTOW 61.412)",
        formula="MTOW = sum(rows), m_rec = f_rec (m_rest + m_rec)",
        source="weight statement rebuilt here from the frame's rows (fischer26e_pd.MASS_ITEMS) and "
               "the derivative's added items (fischer26ele_pd inputs, live)",
        citation_pages=[_PD_PG + " §5"],
        calc=lambda: _le_mass()[0],
        expected=61.41200, tolerance=0.005, unit="kg",
    ),
    Claim(
        id="LE_MTOW_PD_ROWS",
        category="Fischer 26E-LE / mass and balance",
        title="The published weight statement sums to the published MTOW",
        claim="sum(pd.MASS_ITEMS) = pd.MTOW = 61.412 kg: no row is missing from the table the pages print",
        formula="sum(m_i) over MASS_ITEMS",
        source="pd.MASS_ITEMS summed here",
        citation_pages=[_PD_PG + " §5"],
        calc=lambda: sum(r[1] for r in _pd().MASS_ITEMS),
        expected=61.41200, tolerance=0.001, unit="kg",
    ),
    Claim(
        id="LE_MTOW_MATCH_26E",
        category="Fischer 26E-LE / mass and balance",
        title="The derivative is mass-matched to the 26E within 0.3 % (D2, D4)",
        claim="(MTOW_LE - MTOW_26E) / MTOW_26E = -0.261 %: 61.412 against 61.573 kg; four forward "
              "strings are the most the well takes before the derivative outweighs the frame",
        formula="(m_LE - m_26E) / m_26E",
        source="weight statement rebuilt here; the frame's MTOW live from fischer26e_pd",
        citation_pages=[_PD_PG + " §6", "26ELE-SPEC.md §3 D2/D4"],
        calc=lambda: (_le_mass()[0] - _pd26e().MTOW) / _pd26e().MTOW,
        expected=-0.0026113, tolerance=0.0003,
    ),
    Claim(
        id="LE_SWAP_MASS_OUT",
        category="Fischer 26E-LE / mass and balance",
        title="What the payload swap removes: turret and Starlink",
        claim="5.234 kg leaves the nose: the 3.974 kg MWIR turret (gimbal row) and the 1.260 kg "
              "Starlink terminal (pd.M_SWAP_OUT)",
        formula="sum of the two removed rows of the frame's statement",
        source="fischer26e_pd.MASS_ITEMS rows summed here",
        citation_pages=[_PD_PG + " §2"],
        calc=lambda: sum(m for n, m, _x, _z, _b in _pd26e().MASS_ITEMS
                         if n.startswith(("gimbal (", "Starlink"))),
        expected=5.2342, tolerance=0.001, unit="kg",
    ),
    Claim(
        id="LE_RECOVERY_FRACTION",
        category="Fischer 26E-LE / mass and balance",
        title="The recovery row stays at the frame's fraction of MTOW (invariant)",
        claim="m_recovery / MTOW = 0.1145 at the derivative's mass as at the 26E's: the row is "
              "re-solved with the fit, not carried at the frame's 7.0 kg",
        formula="m_rec / sum(m) = REC_FRAC",
        source="the row's fixed point rebuilt here; fraction live from fischer26e_pd",
        citation_pages=[_PD_PG + " §5"],
        calc=lambda: ([r[1] for r in _le_rows() if r[0] == "recovery system"][0]
                      / _le_mass()[0]),
        expected=0.1145, tolerance=0.0001,
    ),
    Claim(
        id="LE_BARE_FRAME_MASS",
        category="Fischer 26E-LE / mass and balance",
        title="Lightest fit: core, masts and DOM all removed",
        claim="58.758 kg on the bare-frame fit (forward module and closure panel stay): the "
              "lightest case of the five, the one that pulls the most gust g (sd.M_LIGHTEST)",
        formula="MTOW less core, mast gimbals, dome",
        source="weight statement rebuilt here, fifth fit",
        citation_pages=[_PD_PG + " §5", _SD_PG + " §1"],
        calc=lambda: _le_mass(masts=False, dome=False, core=False)[0],
        expected=58.75813, tolerance=0.005, unit="kg",
    ),
    Claim(
        id="LE_CG_FULL_FRAC",
        category="Fischer 26E-LE / mass and balance",
        title="CG of the full EW set as a fraction of MAC",
        claim="25.28 % MAC on the full set",
        formula="(x_cg - x_LE,MAC) / MAC",
        source="weight statement rebuilt here",
        citation_pages=[_PD_PG + " §5"],
        calc=lambda: _le_cg_frac(),
        expected=0.252845, tolerance=0.0004, unit="MAC",
    ),
    Claim(
        id="LE_CG_FWD",
        category="Fischer 26E-LE / mass and balance",
        title="Forward CG limit over the five fits",
        claim="23.77 % MAC on the transit fit (masts and DOM removed, core in)",
        formula="min over fits of (x_cg - x_LE,MAC) / MAC",
        source="five weight statements rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_cg_limits()[0],
        expected=0.237672, tolerance=0.0004, unit="MAC",
    ),
    Claim(
        id="LE_CG_AFT",
        category="Fischer 26E-LE / mass and balance",
        title="Aft CG limit over the five fits",
        claim="26.24 % MAC on the bare-frame fit (core, masts and DOM all removed)",
        formula="max over fits of (x_cg - x_LE,MAC) / MAC",
        source="five weight statements rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_cg_limits()[1],
        expected=0.262388, tolerance=0.0004, unit="MAC",
    ),
    Claim(
        id="LE_AFT_FIT_IDENTITY",
        category="Fischer 26E-LE / mass and balance",
        title="Which fit is most aft (identity)",
        claim="The most-aft fit is the fifth (bare frame, index 4): taking the core out of the nose "
              "moves the CG aft more than any other removal",
        formula="argmax over fits of x_cg",
        source="five weight statements rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: max(range(len(_LE_FITS)), key=lambda i: _le_cg_frac(**_LE_FITS[i])),
        expected=4, tolerance=0.5,
    ),
    Claim(
        id="LE_NP",
        category="Fischer 26E-LE / mass and balance",
        title="Stick-fixed neutral point, handbook, on the frame's pod and tail",
        claim="x_np = 42.65 % MAC (pd.X_NP): the pod and the tail are the 26E's, so is the NP",
        formula="x_np = 0.25 - pod + eta Vh (a_t/a_w)(1 - d eps/d alpha)",
        source="handbook, rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _neutral_point()[0],
        expected=0.426472, tolerance=0.0004, unit="MAC",
    ),
    Claim(
        id="LE_SM_AFT",
        category="Fischer 26E-LE / mass and balance",
        title="Aft static margin on pd.X_NP",
        claim="+16.41 % MAC: pd.X_NP less the aft CG limit rebuilt here, against the 5 % gate and "
              "the 2 % design margin",
        formula="SM_aft = x_np - max(x_cg)",
        source="pd.X_NP live; CG limit rebuilt here",
        citation_pages=[_PD_PG + " §6", "26ELE-SPEC.md §2"],
        calc=lambda: _pd().X_NP - _le_cg_limits()[1],
        expected=0.164084, tolerance=0.0008, unit="MAC",
    ),
    Claim(
        id="LE_SM_FWD",
        category="Fischer 26E-LE / mass and balance",
        title="Forward static margin on pd.X_NP",
        claim="+18.88 % MAC against the 30 % upper gate (the ceiling on how stable is too stable)",
        formula="SM_fwd = x_np - min(x_cg)",
        source="pd.X_NP live; CG limit rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _pd().X_NP - _le_cg_limits()[0],
        expected=0.188800, tolerance=0.0008, unit="MAC",
    ),
    Claim(
        id="LE_SM_UNCLOSED",
        category="Fischer 26E-LE / mass and balance",
        title="The EW fit with no forward strings already clears the 5 % gate",
        claim="+5.74 % MAC aft margin at zero forward strings: above the 5 % gate, inside the 7 % "
              "(gate + 2 % design margin) the frame was solved to",
        formula="x_np - max(x_cg) at P_nose = 0",
        source="five weight statements at zero forward strings, rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _neutral_point()[0] - _le_cg_limits(dP=0)[1],
        expected=0.057424, tolerance=0.0008, unit="MAC",
    ),
    Claim(
        id="LE_STRINGS_DESIGN_MARGIN",
        category="Fischer 26E-LE / mass and balance",
        title="Forward strings that restore the 7 % design margin",
        claim="1 string closes the margin; the gate alone needs none (pd.DP_CLOSE 1, DP_CLOSE_GATE 0)",
        formula="least P_nose with SM_aft >= SM_GATE + SM_DESIGN_MARGIN",
        source="scan over strings, five fits each, rebuilt here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_strings_to_close(_pd26e().SM_GATE + _pd26e().SM_DESIGN_MARGIN),
        expected=1, tolerance=0.5, unit="strings",
    ),
    Claim(
        id="LE_STRINGS_ADOPTED",
        category="Fischer 26E-LE / mass and balance",
        title="Adopted strings: the most the 26E's mass allows (mass match)",
        claim="4 forward strings (12S22P): the largest count whose MTOW does not exceed the 26E's "
              "61.573 kg; the fifth string would (pd.DP_NOSE 4)",
        formula="max P_nose : MTOW(P_nose) <= MTOW_26E",
        source="scan over strings, rebuilt here; the well's volume limit live from pd",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_strings_matched(),
        expected=4, tolerance=0.5, unit="strings",
    ),
    Claim(
        id="LE_BALLAST_ALTERNATIVE",
        category="Fischer 26E-LE / mass and balance",
        title="The lead alternative to cells (D2): 0.334 kg in the nose",
        claim="0.334 kg of nose ballast would restore the 7 % margin with no forward strings "
              "(pd.M_BALLAST_ALT): the cells do it with 1 string and carry energy",
        formula="bisection on ballast mass at P_nose = 0",
        source="five weight statements with ballast, rebuilt here; bisection here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_ballast_to_close(_pd26e().SM_GATE + _pd26e().SM_DESIGN_MARGIN),
        expected=0.334305, tolerance=0.003, unit="kg",
    ),
    Claim(
        id="LE_FILL_MTOW",
        category="Fischer 26E-LE / mass and balance",
        title="The filled fit: strings to the launcher ceiling",
        claim="62.402 kg with the filled string count (pd.DP_FILL 5), the second energy fit",
        formula="MTOW at P_nose = DP_FILL",
        source="weight statement rebuilt here at the published string count",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_mass(dP=_pd().DP_FILL)[0],
        expected=62.40162, tolerance=0.005, unit="kg",
    ),
    Claim(
        id="LE_LAUNCH_CEILING",
        category="Fischer 26E-LE / mass and balance",
        title="Launcher mass ceiling at the hot-and-high corner",
        claim="62.812 kg: the wing loading the 3.00 m, 6 g launcher allows at 1,500 m ISA+35, times "
              "the frozen wing area (pd.M_LAUNCH_CEILING)",
        formula="m_max = [rho n_mean s CLmax / 1.2^2] S",
        source="closed-form launcher rule rebuilt here, ISA here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_launcher_ceiling(),
        expected=62.81155, tolerance=0.02, unit="kg",
    ),

    # ═══════════════════ pack ═══════════════════
    Claim(
        id="LE_PACK_E_USABLE",
        category="Fischer 26E-LE / pack",
        title="Pack usable energy from cell counts",
        claim="5,170.2 Wh usable = 6,082.6 Wh x 0.85 DoD (pd.E_USABLE_WH)",
        formula="E_use = n Ah V_nom DoD",
        source="cell counts, catalogue constants and DoD live",
        citation_pages=[_PD_PG + " §6", "26ELE-SPEC.md §2"],
        calc=lambda: _le_pack()["E_use"],
        expected=5170.176, tolerance=0.5, unit="Wh",
    ),
    Claim(
        id="LE_PACK_MASS",
        category="Fischer 26E-LE / pack",
        title="Pack mass at the module build's cell fraction",
        claim="18.816 kg = 264 x 62 g / 0.8699 (pd.PACK_MASS)",
        formula="m = n m_cell / f_cell",
        source="cell mass and fraction live",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_pack()["m"],
        expected=18.81596, tolerance=0.01, unit="kg",
    ),
    Claim(
        id="LE_PACK_WHKG",
        category="Fischer 26E-LE / pack",
        title="Usable pack specific energy is independent of the string count (invariant)",
        claim="274.77 Wh/kg usable at 12S22P, the same as at 12S18P: forward strings are built at the "
              "main module's fraction, so they change the pack's size and not its specific energy",
        formula="E_use / m = (Ah V_nom / m_cell) f_cell DoD",
        source="pack rebuilt here at the published string count",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_pack()["E_use"] / _le_pack()["m"],
        expected=274.7706, tolerance=0.01, unit="Wh/kg",
    ),
    Claim(
        id="LE_PACK_MASS_ADDITIVE",
        category="Fischer 26E-LE / pack",
        title="The forward module is exactly the pack's mass increase (additivity)",
        claim="18.816 - 15.395 = 3.421 kg: the pack mass grows by the module and by nothing else",
        formula="m_pack(22P) - m_pack(18P) = m_module",
        source="pack rebuilt here at both string counts",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_pack()["m"] - _le_pack(dP=0)["m"],
        expected=3.42108, tolerance=0.002, unit="kg",
    ),

    # ═══════════════════ energy and cruise ═══════════════════
    Claim(
        id="LE_CRUISE_V_TAS",
        category="Fischer 26E-LE / energy and cruise",
        title="Derived cruise speed (TAS) at the 1,500 m station",
        claim="17.895 m/s TAS = 1.3 Vs at the station density (pd.V_CRUISE_DESIGN)",
        formula="V = max(V_minpower, 1.3 sqrt(2 m g / (rho S CLmax)))",
        source="independent Newton solve of the minimum-power speed on the EW polar, bounded by the "
               "1.3 Vs floor from this file's lift equation and ISA",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_cruise()["V"],
        expected=17.89542, tolerance=0.01, unit="m/s",
    ),
    Claim(
        id="LE_CRUISE_V_EAS",
        category="Fischer 26E-LE / energy and cruise",
        title="Cruise equivalent airspeed (the V-n diagram's V_C)",
        claim="16.631 m/s EAS = V_TAS sqrt(sigma) at 1,500 m",
        formula="V_EAS = V_TAS sqrt(rho / rho0)",
        source="independent cruise point, ISA here",
        citation_pages=[_PD_PG + " §7", _SD_PG + " §1"],
        calc=lambda: _le_speeds()["VC"],
        expected=16.63146, tolerance=0.01, unit="m/s",
    ),
    Claim(
        id="LE_CRUISE_CL",
        category="Fischer 26E-LE / energy and cruise",
        title="Cruise CL sits on the 1.3 Vs floor (invariant)",
        claim="CL = CLmax / 1.3^2 = 0.7988 at the derived cruise (pd.CL_CRUISE)",
        formula="CL = 2 m g / (rho V^2 S)",
        source="lift equation on the independent cruise point",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_cruise()["cl"],
        expected=0.798817, tolerance=0.0005,
    ),
    Claim(
        id="LE_CRUISE_FLOOR_BINDS",
        category="Fischer 26E-LE / energy and cruise",
        title="The unconstrained minimum-power speed is below the 1.3 Vs floor",
        claim="Newton on dP/dV = 0 gives 14.21 m/s on the EW polar, 0.79 of the 17.90 m/s floor: "
              "endurance wants CL 1.39, the stall margin caps it at 0.80, and the published "
              "cruise sits on the floor, not on the optimum",
        formula="V_opt : d/dV [P_sh(V)/(eta_m eta_esc)] = 0 by Newton on central differences",
        source="independent solve here (no published twin: the published cruise IS the floor)",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_cruise()["V_opt"],
        expected=14.2125, tolerance=0.02, unit="m/s",
    ),
    Claim(
        id="LE_CRUISE_LD",
        category="Fischer 26E-LE / energy and cruise",
        title="Cruise lift-to-drag on the EW polar",
        claim="L/D = 16.01 (pd.LD_CRUISE) on the polar with the turret and the Starlink fairing "
              "removed, mast gimbals and dome on",
        formula="L/D = CL / (CD0 + k CL^2)",
        source="component drag build-up of the frame (turret and Starlink off), solved here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_cruise()["LD"],
        expected=16.01367, tolerance=0.005,
    ),
    Claim(
        id="LE_CRUISE_PROP_POWER",
        category="Fischer 26E-LE / energy and cruise",
        title="Propulsive electrical power at the cruise point",
        claim="932.97 W at the pack for propulsion alone (cruise less the hotel): D V / eta_prop / "
              "(eta_motor eta_ESC), the cited efficiencies",
        formula="P = D V / (eta_prop eta_m eta_esc)",
        source="drag polar, cited efficiencies live, solved here",
        citation_pages=[_PD_PG + " §7", _SD_PG + " §4"],
        calc=lambda: _le_cruise()["P_el"] - _pd().HOTEL_W,
        expected=932.9694, tolerance=0.1, unit="W",
    ),
    Claim(
        id="LE_CRUISE_POWER",
        category="Fischer 26E-LE / energy and cruise",
        title="Total cruise power at the pack",
        claim="1,057.5 W = 932.97 W propulsion + 124.50 W hotel (pd.P_CRUISE_W)",
        formula="P_el = D V/(eta_prop eta_m eta_esc) + hotel",
        source="independent cruise solve, hotel live",
        citation_pages=[_PD_PG + " §7", "26ELE-SPEC.md §2"],
        calc=lambda: _le_cruise()["P_el"],
        expected=1057.4651, tolerance=0.1, unit="W",
    ),
    Claim(
        id="LE_CLIMB_ENERGY",
        category="Fischer 26E-LE / energy and cruise",
        title="Climb energy 500 -> 1,500 m (FINDING: the derivative's climb uses a re-scaled motor)",
        claim="FINDING: 542.12 Wh by 100 m steps at 1.3 Vs on the frozen motor (factor 1.32); "
              "pd publishes 542.28 Wh (+0.17 Wh, +0.03 %) because pd.climb_energy passes MTOW to "
              "fischer26e_pd.shaft_power_available(), which then applies the constant-power-loading "
              "factor of THAT mass (1.3190) instead of the frozen motor's 1.32. The motor is the "
              "26E's hardware, not re-sized for the derivative; the effect on hours is negligible "
              "at the design mass (+0.0001 h) and 0.009 h on the 58.4 kg balance-only fit",
        formula="E = sum over 100 m steps of P_el dh / RoC, RoC = min(3 m/s, (P_avail - P_lvl) eta / (m g))",
        source="climb integration rebuilt here: this file's polar, ISA, lift equation, KV/Rm/I0 motor "
               "model; WOT table and the frozen factor read live from fischer26e_pd",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_climb()[0],
        expected=542.1179, tolerance=0.15, unit="Wh",
    ),
    Claim(
        id="LE_CLIMB_ROC",
        category="Fischer 26E-LE / energy and cruise",
        title="Rate of climb at the station (FINDING: same re-scaled motor)",
        claim="FINDING: 1.841 m/s at 1,500 m MSL on the frozen motor; pd publishes 1.839 m/s "
              "(pd.MISSION['roc']), 0.12 % lower, from the same 1.3190 against 1.32 factor",
        formula="RoC = (P_avail - P_lvl) eta_prop / (m g) at the top step",
        source="climb integration rebuilt here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_climb()[2],
        expected=1.84095, tolerance=0.002, unit="m/s",
    ),
    Claim(
        id="LE_ONSTATION_HOURS",
        category="Fischer 26E-LE / energy and cruise",
        title="On-station hours from the energy bookkeeping redone here",
        claim="3.924 h at EMCON-2, ISA, clear air (pd.T_ONSTATION 3.924; the spec's 3.92 h)",
        formula="t = (E_use / 1.1 - E_climb - E_desc) / P_cruise",
        source="pack from cell counts, climb and cruise rebuilt here, reserve and descent rate live",
        citation_pages=[_PD_PG + " §7", "26ELE-SPEC.md §2"],
        calc=lambda: _le_mission()["t"],
        expected=3.923751, tolerance=0.003, unit="h",
    ),
    Claim(
        id="LE_ENERGY_BOOKKEEPING",
        category="Fischer 26E-LE / energy and cruise",
        title="Energy conservation: the reserve is exactly 10 % (invariant)",
        claim="E_usable / (E_climb + E_station + E_desc) - 1 = 0.100: climb, station leg and "
              "glide-down add up to the usable energy less exactly the held reserve, using the "
              "PUBLISHED hours against this file's climb, cruise power and descent",
        formula="E_use / (E_climb + P T + E_desc) - 1 = reserve fraction",
        source="published T_ONSTATION against energies rebuilt here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: (_le_pack()["E_use"]
                      / (_le_mission()["E_climb"] + _le_mission()["E_desc"]
                         + _le_cruise()["P_el"] * _pd().T_ONSTATION) - 1.0),
        expected=0.1, tolerance=0.0005,
    ),
    Claim(
        id="LE_ONSTATION_SILENT",
        category="Fischer 26E-LE / energy and cruise",
        title="On-station hours in EMCON-0 (listening only)",
        claim="4.131 h on the 74.2 W silent hotel (pd.MISSION_SILENT; spec 4.13 h)",
        formula="as LE_ONSTATION_HOURS with the silent hotel",
        source="mission rebuilt here at pd.HOTEL_SILENT_W",
        citation_pages=[_PD_PG + " §7", "26ELE-SPEC.md §2"],
        calc=lambda: _le_mission(hotel=_pd().HOTEL_SILENT_W)["t"],
        expected=4.130818, tolerance=0.003, unit="h",
    ),
    Claim(
        id="LE_ONSTATION_GATED",
        category="Fischer 26E-LE / energy and cruise",
        title="On-station hours with the transmit term gated to a 15.2 % duty",
        claim="4.041 h: EMCON-2 with the four-mast transmit term radiating only 15.2 % of the sortie",
        formula="hotel = hotel_EMCON2 - P_TX (1 - duty)",
        source="mission rebuilt here; the transmit term and duty live from pd",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_mission(hotel=_pd().HOTEL_W - _pd().P_TX_EMCON2_W
                                 * (1.0 - _pd().GATED_DUTY_DESIGN))["t"],
        expected=4.041004, tolerance=0.003, unit="h",
    ),
    Claim(
        id="LE_ONSTATION_COLD",
        category="Fischer 26E-LE / energy and cruise",
        title="On-station hours at the cold corner (-40 C at station, heaters on)",
        claim="4.262 h: the cold air is denser, the heaters add 12 W (pd.MISSION_COLD)",
        formula="mission at dT = pd.DT_COLD, hotel = pd.HOTEL_COLD_W",
        source="mission rebuilt here; ISA with a temperature offset here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_mission(dT=_pd().DT_COLD, hotel=_pd().HOTEL_COLD_W)["t"],
        expected=4.261513, tolerance=0.003, unit="h",
    ),
    Claim(
        id="LE_ONSTATION_HOT",
        category="Fischer 26E-LE / energy and cruise",
        title="On-station hours at the hot-and-high corner",
        claim="3.509 h from the 1,500 m field at ISA+35 (pd.MISSION_HOT): thin air costs 0.4 h",
        formula="mission at h_field = FIELD_ELEV_MAX, dT = DT_HOT",
        source="mission rebuilt here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_mission(h_field=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)["t"],
        expected=3.509167, tolerance=0.003, unit="h",
    ),
    Claim(
        id="LE_ONSTATION_BAL",
        category="Fischer 26E-LE / energy and cruise",
        title="Balance-only fit hours (FINDING: re-scaled motor on a different mass)",
        claim="FINDING: 3.576 h on the 12S19P balance-only fit (58.44 kg) with the frozen motor; "
              "pd publishes 3.567 h (pd.MISSION_BAL) because climb_energy applies the "
              "constant-loading factor of 58.44 kg (1.254, a motor 5 % weaker than the frozen "
              "one) to a fit that flies the same hardware",
        formula="mission at the balance-only mass and string count",
        source="mission rebuilt here at the published string count",
        citation_pages=[_PD_PG + " §6", _PD_PG + " §7"],
        calc=lambda: _le_mission(m=_le_mass(dP=_pd().DP_BAL)[0],
                                 E_usable=_le_pack(_pd().DP_BAL)["E_use"])["t"],
        expected=3.576199, tolerance=0.002, unit="h",
    ),
    Claim(
        id="LE_ONSTATION_FILL",
        category="Fischer 26E-LE / energy and cruise",
        title="Filled-fit hours (FINDING: re-scaled motor on a different mass)",
        claim="FINDING: 4.028 h on the filled 12S23P fit (62.40 kg) with the frozen motor; pd "
              "publishes 4.032 h (pd.MISSION_FILL), flattered by a motor factor scaled UP with the "
              "extra string mass",
        formula="mission at the filled mass and string count",
        source="mission rebuilt here at the published string count",
        citation_pages=[_PD_PG + " §6", _PD_PG + " §7"],
        calc=lambda: _le_mission(m=_le_mass(dP=_pd().DP_FILL)[0],
                                 E_usable=_le_pack(_pd().DP_FILL)["E_use"])["t"],
        expected=4.028384, tolerance=0.002, unit="h",
    ),
    Claim(
        id="LE_GLIDE_LD",
        category="Fischer 26E-LE / energy and cruise",
        title="Dead-stick glide ratio (FINDING: published glide is on the 26E's polar)",
        claim="FINDING: best glide L/D = 16.06 (16.1 km from 1,000 m) on the EW polar at the 1,500 m "
              "station; the published figure (fischer26e_pd.glide called with the derivative's "
              "mass, as pd prints it) is 14.90, evaluated on the 26E's polar at the 26E's 3,700 m "
              "design point WITH the turret and the Starlink fairing. The derivative glides 8 % "
              "farther than its report says",
        formula="L/D* = CL*/(2 CD0), CL* = sqrt(CD0/k)",
        source="EW-polar component drag at the station density and cruise speed, solved here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_glide()[0],
        expected=16.0602, tolerance=0.02,
    ),

    # ═══════════════════ hotel ═══════════════════
    Claim(
        id="LE_MAST_ELECTRICAL_W",
        category="Fischer 26E-LE / hotel",
        title="Electrical draw per transmitting mast: 10 W RF at 35 %",
        claim="28.57 W per mast = 10 W RF / 0.35 wall-to-RF (F.7A; pd.P_MAST_ELEC_W)",
        formula="P_el = P_RF / eta_wall",
        source="F.7A constants (cited)",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: P_MAST_RF_W / MAST_WALL_TO_RF,
        expected=28.57143, tolerance=0.001, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_HOTEL_BASE",
        category="Fischer 26E-LE / hotel",
        title="Hotel base: the six 26E items that stay",
        claim="62.21 W = Jetson, flight controller, mast-gimbal RF suite, dome mast, servo "
              "quiescent and DC/DC conversion of the 26E's own list (pd.HOTEL_BASE_W)",
        formula="sum of the six kept rows of fischer26e_pd.HOTEL_ITEMS",
        source="the frame's hotel list, summed here by item name",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_hotel_base(),
        expected=62.21, tolerance=0.01, unit="W",
    ),
    Claim(
        id="LE_CLUSTER_EMCON2",
        category="Fischer 26E-LE / hotel",
        title="Cluster draw in EMCON-2 NORMAL, decomposed",
        claim="50.29 W = 4 masts x 28.57 W x 30 % duty + 16 W gimbal servos (pd.P_CLUSTER_EMCON2_W)",
        formula="n P_mast duty + P_servo",
        source="F.7A decomposition; EMCON table (masts, duty, servo W) live",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_cluster("EMCON-2 NORMAL"),
        expected=50.28571, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_CLUSTER_F7A_TABLE",
        category="Fischer 26E-LE / hotel",
        title="The F.7A table's EMCON-2 figure does not close (FINDING)",
        claim="FINDING: the F.7A page tabulates 74.0 W for the EMCON-2 cluster; its own decomposition "
              "(4 masts, 10 W RF at 35 %, 30 % duty, 16 W servos) gives 50.29 W, a ratio of 0.680. "
              "The package carries the decomposed figure (pd says the table 'does not close')",
        formula="decomposed cluster / tabulated cluster",
        source="F.7A decomposition here; the tabulated 74.0 W read live from pd.P_CLUSTER_F7A_TABLE_W",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_cluster("EMCON-2 NORMAL") / _pd().P_CLUSTER_F7A_TABLE_W,
        expected=0.679537, tolerance=0.001,
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_CLUSTER_EMCON3",
        category="Fischer 26E-LE / hotel",
        title="Cluster draw in EMCON-3 SURGE",
        claim="156.0 W = 7 masts (six plus the DOM) x 28.57 W x 70 % duty + 16 W servos "
              "(pd.P_CLUSTER_EMCON3_W)",
        formula="n P_mast duty + P_servo",
        source="F.7A decomposition; EMCON table live",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_cluster("EMCON-3 SURGE"),
        expected=156.0, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_HOTEL_EMCON0",
        category="Fischer 26E-LE / hotel",
        title="Hotel in EMCON-0 SILENT",
        claim="74.21 W: base 62.21 W + SDR core 12 W, no radiation (pd.HOTEL_SILENT_W)",
        formula="base + core + cluster(EMCON-0)",
        source="hotel rebuilt here from the frame's list and the F.7A decomposition",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_hotel("EMCON-0 SILENT"),
        expected=74.21, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_HOTEL_EMCON1",
        category="Fischer 26E-LE / hotel",
        title="Hotel in EMCON-1 MINIMAL",
        claim="82.35 W: one mast at 1 W peak RF, 5 % duty (1 W / 0.35 x 0.05 = 0.14 W) plus 8 W of "
              "one gimbal's servo",
        formula="base + core + cluster(EMCON-1)",
        source="hotel rebuilt here; the 1 W peak is pd.EMCON1_RF_W, read live",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_hotel("EMCON-1 MINIMAL"),
        expected=82.35286, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_HOTEL_EMCON2",
        category="Fischer 26E-LE / hotel",
        title="Hotel in EMCON-2 NORMAL, the design station load",
        claim="124.50 W = 62.21 base + 12.00 core + 50.29 cluster (pd.HOTEL_W)",
        formula="base + core + cluster(EMCON-2)",
        source="hotel rebuilt here",
        citation_pages=[_PD_PG + " §3", "26ELE-SPEC.md §2"],
        calc=lambda: _le_hotel("EMCON-2 NORMAL"),
        expected=124.49571, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_HOTEL_EMCON3",
        category="Fischer 26E-LE / hotel",
        title="Hotel in EMCON-3 SURGE (60 s)",
        claim="230.21 W (pd.HOTEL_SURGE_W; spec 230.2 W surge)",
        formula="base + core + cluster(EMCON-3)",
        source="hotel rebuilt here",
        citation_pages=[_PD_PG + " §3", "26ELE-SPEC.md §2"],
        calc=lambda: _le_hotel("EMCON-3 SURGE"),
        expected=230.21, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),
    Claim(
        id="LE_HOTEL_COLD",
        category="Fischer 26E-LE / hotel",
        title="Hotel at the cold corner: cluster heaters on",
        claim="136.50 W = EMCON-2 hotel + 12 W of cluster heaters (pd.HOTEL_COLD_W)",
        formula="hotel(EMCON-2) + P_heaters",
        source="hotel rebuilt here; heater power live",
        citation_pages=[_PD_PG + " §3"],
        calc=lambda: _le_hotel("EMCON-2 NORMAL", cold=True),
        expected=136.49571, tolerance=0.01, unit="W",
        snapshot_of=("F.7A: 10 W RF per mast at 35 % wall-to-RF, typed as the literal expression "
            "10.0 / 0.35 in fischer26ele_pd.P_MAST_ELEC_W (this file's P_MAST_RF_W, MAST_WALL_TO_RF)"),
    ),

    # ═══════════════════ fleet ═══════════════════
    Claim(
        id="LE_FLEET_TURN",
        category="Fischer 26E-LE / fleet",
        title="Turnaround: climb, two transits, recharge",
        claim="1.402 h = 555 s climb + 2 x 8 km at cruise speed + 1.0 h recharge",
        formula="t_turn = t_climb + 2 d / V + t_recharge",
        source="climb and cruise rebuilt here; transit distance and recharge live",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_fleet()["t_turn"],
        expected=1.402533, tolerance=0.003, unit="h",
    ),
    Claim(
        id="LE_FLEET_N",
        category="Fischer 26E-LE / fleet",
        title="Fleet count",
        claim="5 airframes hold 3 on station (pd.FLEET['n'], the spec's fleet of 5)",
        formula="n = ceil(need)",
        source="formula rebuilt here",
        citation_pages=[_PD_PG + " §7", "26ELE-SPEC.md §2"],
        calc=lambda: _le_fleet()["n"],
        expected=5, tolerance=0.5, unit="airframes",
    ),
    Claim(
        id="LE_FLEET_THRESHOLD",
        category="Fischer 26E-LE / fleet",
        title="The station time at which a fleet of four would suffice",
        claim="4.207 h = 3 x turnaround: four airframes hold three on station only if the "
              "sortie reaches it; the design 3.92 h and the silent 4.13 h both stop short, so "
              "the fleet is 5 in either mode",
        formula="need <= 4  <=>  t_station >= 3 t_turn",
        source="algebra of the fleet formula, turnaround rebuilt here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _pd().THREE_UP * _le_fleet()["t_turn"] / (4 - _pd().THREE_UP),
        expected=4.207604, tolerance=0.01, unit="h",
    ),
    Claim(
        id="LE_FLEET_SILENT",
        category="Fischer 26E-LE / fleet",
        title="Fleet count in the silent mode",
        claim="5 airframes at 4.13 h silent: the longer sortie does not save an airframe",
        formula="n = ceil(THREE_UP (t_silent + t_turn) / t_silent)",
        source="silent-mode hours and fleet formula rebuilt here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_fleet(_le_mission(hotel=_pd().HOTEL_SILENT_W)["t"])["n"],
        expected=5, tolerance=0.5, unit="airframes",
    ),

    # ═══════════════════ launch ═══════════════════
    Claim(
        id="LE_LAUNCH_SL_VEXIT",
        category="Fischer 26E-LE / launch",
        title="Rail-exit speed at sea level",
        claim="15.352 m/s = 1.2 Vs at 61.41 kg, CLmax 1.35, sea-level density (sd.V_EXIT)",
        formula="V_exit = 1.2 sqrt(2 m g / (rho0 S CLmax))",
        source="lift equation, ISA here",
        citation_pages=[_PD_PG + " §7", _SD_PG + " §5"],
        calc=lambda: _le_launch(h=0.0)["Vx"],
        expected=15.35212, tolerance=0.01, unit="m/s",
    ),
    Claim(
        id="LE_LAUNCH_CORNER_VEXIT",
        category="Fischer 26E-LE / launch",
        title="Rail-exit speed at the hot-and-high corner",
        claim="17.526 m/s at 1,500 m ISA+35 (pd.LAUNCH_CORNER): the thin air makes the aircraft "
              "leave the rail 2.2 m/s faster than at sea level",
        formula="V_exit = 1.2 Vs(rho_corner)",
        source="lift equation, ISA with a temperature offset here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)["Vx"],
        expected=17.52648, tolerance=0.015, unit="m/s",
    ),
    Claim(
        id="LE_LAUNCH_CORNER_KE",
        category="Fischer 26E-LE / launch",
        title="Launch kinetic energy at the corner",
        claim="9,432 J at 1,500 m ISA+35 on 61.41 kg (the frame's 26E: 9,482 J)",
        formula="KE = 1/2 m V_exit^2",
        source="kinetic energy on the independent exit speed",
        citation_pages=[_PD_PG + " §7", "26ELE-SPEC.md §2"],
        calc=lambda: _le_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)["KE"],
        expected=9432.19, tolerance=6.0, unit="J",
    ),
    Claim(
        id="LE_LAUNCH_CORNER_PEAK_G",
        category="Fischer 26E-LE / launch",
        title="Peak rail load factor at the corner",
        claim="5.871 g peak against the 6.0 g gate (sd.N_RAIL_PEAK; spec: corner peak 5.87 g): "
              "(kinematic mean 4.0 + sin 10 deg rail elevation) x peak/mean 1.0883, at 1,500 m ISA+35",
        formula="n_pk = (V_exit^2 / (2 s g) + sin theta_rail) (peak/mean)",
        source="rail kinematics on the frame's stroke, elevation and peak/mean (live)",
        citation_pages=[_PD_PG + " §7", _SD_PG + " §3"],
        calc=lambda: _le_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)["peak"],
        expected=5.870520, tolerance=0.003, unit="g",
    ),
    Claim(
        id="LE_LAUNCH_WORK_ENERGY",
        category="Fischer 26E-LE / launch",
        title="Launch energy equals work on the rail (invariant)",
        claim="m a s / KE = 1.000: the published mean rail acceleration over the 3.00 m stroke on "
              "61.41 kg gives exactly the published kinetic energy",
        formula="m (a_g g) s / (1/2 m V_exit^2)",
        source="published corner case, ratio formed here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: (_pd().MTOW * _pd().LAUNCH_CORNER["a_g"] * G_STD * _pd26e().CAT_STROKE
                      / _pd().LAUNCH_CORNER["KE"]),
        expected=1.0, tolerance=0.0001,
    ),
    Claim(
        id="LE_LAUNCH_KE_RATIO_26E",
        category="Fischer 26E-LE / launch",
        title="Corner KE of the derivative against the 26E scales as mass squared (invariant)",
        claim="KE_LE / KE_26E = 0.9948 = (61.412 / 61.573)^2: V_exit goes as sqrt(m), so KE as m^2",
        formula="KE = 1/2 m (1.2 sqrt(2 m g / rho S CLmax))^2  ~  m^2",
        source="both launches rebuilt here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: (_le_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)["KE"]
                      / _le_launch(m=_pd26e().MTOW, h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)["KE"]),
        expected=0.994785, tolerance=0.0005,
    ),
    Claim(
        id="LE_LAUNCH_AT_CEILING",
        category="Fischer 26E-LE / launch",
        title="At the launcher mass ceiling the corner peak is the 6.0 g gate (invariant)",
        claim="Launching the 62.81 kg ceiling mass at the corner gives exactly 6.0 g peak: the "
              "closed-form ceiling and the rail kinematics are the same rule",
        formula="n_pk(m_ceiling) = CAT_G_MAX",
        source="ceiling from the closed form, launch from the kinematics, both here",
        citation_pages=[_PD_PG + " §6"],
        calc=lambda: _le_launch(m=_le_launcher_ceiling(), h=_pd().FIELD_ELEV_MAX,
                                dT=_pd().DT_HOT)["peak"],
        expected=6.0, tolerance=0.002, unit="g",
    ),
    Claim(
        id="LE_LAUNCH_DRAG",
        category="Fischer 26E-LE / launch",
        title="Drag at rail exit (FINDING: published drag is on the 26E's polar)",
        claim="FINDING: 39.24 N at the 1,500 m ISA+35 corner exit on the EW polar (turret and "
              "Starlink fairing off); pd.LAUNCH_CORNER publishes D = 41.44 N because "
              "fischer26e_pd.launch_case() evaluates the drag on the 26E's default polar, turret and "
              "Starlink on. The published drag is 2.19 N (5.6 %) too high for the derivative",
        formula="D = q S (CD0 + k CL^2) at V_exit",
        source="EW-polar component drag at the exit speed, solved here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: _le_launch_drag(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT),
        expected=39.2440, tolerance=0.05, unit="N",
    ),
    Claim(
        id="LE_LAUNCH_GRADIENT",
        category="Fischer 26E-LE / launch",
        title="Climb gradient at release (FINDING: published gradient understated)",
        claim="FINDING: 0.1138 at the corner on the EW polar's drag with the published thrust "
              "(41.4 N drag removed, 39.2 N put back); pd.LAUNCH_CORNER publishes 0.1101 "
              "(gate 0.08), 3.3 % low, from the same 26E-polar drag. The gate is met either way",
        formula="grad = (T - D) / (m g)",
        source="published thrust, EW-polar drag solved here",
        citation_pages=[_PD_PG + " §7"],
        calc=lambda: ((_pd().LAUNCH_CORNER["T"]
                       - _le_launch_drag(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT))
                      / (_pd().MTOW * G_STD)),
        expected=0.113760, tolerance=0.0005,
    ),

    # ═══════════════════ V-n and the frozen wing ═══════════════════
    Claim(
        id="LE_V_S1",
        category="Fischer 26E-LE / V-n and wing",
        title="Sea-level stall speed at the derivative's MTOW",
        claim="V_S1 = 12.793 m/s EAS at 61.41 kg (sd.V_S1)",
        formula="Vs = sqrt(2 m g / (rho0 S CLmax))",
        source="lift equation",
        citation_pages=[_SD_PG + " §1"],
        calc=lambda: _le_speeds()["VS1"],
        expected=12.79343, tolerance=0.01, unit="m/s",
    ),
    Claim(
        id="LE_V_CMAX",
        category="Fischer 26E-LE / V-n and wing",
        title="Maximum operating speed",
        claim="V_Cmax = 1.30 V_C = 21.621 m/s EAS (sd.V_CMAX)",
        formula="V_Cmax = 1.3 V_C",
        source="the 26E's factor (live) on the independent V_C",
        citation_pages=[_SD_PG + " §1"],
        calc=lambda: _le_speeds()["VCmax"],
        expected=21.62090, tolerance=0.02, unit="m/s",
    ),
    Claim(
        id="LE_V_D",
        category="Fischer 26E-LE / V-n and wing",
        title="Design dive speed",
        claim="V_D = V_Cmax / 0.9 = 24.023 m/s EAS (sd.V_D)",
        formula="V_D = V_Cmax / 0.9",
        source="USAR.335(b) minimum",
        citation_pages=[_SD_PG + " §1"],
        calc=lambda: _le_speeds()["VD"],
        expected=24.02322, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="LE_VD_OVER_VCMAX",
        category="Fischer 26E-LE / V-n and wing",
        title="V_D / V_Cmax is 1/0.9 (invariant)",
        claim="V_D = 1.1111 V_Cmax: the USAR.335(b) margin does not move with the aircraft",
        formula="V_D / V_Cmax",
        source="independent speeds",
        citation_pages=[_SD_PG + " §1"],
        calc=lambda: _le_speeds()["VD"] / _le_speeds()["VCmax"],
        expected=1.111111, tolerance=0.00001,
    ),
    Claim(
        id="LE_N_GUST_VCMAX",
        category="Fischer 26E-LE / V-n and wing",
        title="Gust load factor at V_Cmax",
        claim="n = +4.543 g at V_Cmax: the governing point (sd.N_GUST_VCMAX)",
        formula="n = 1 + rho0 V a K_g U_de / (2 W/S)",
        source="Pratt-Walker",
        citation_pages=[_SD_PG + " §1"],
        calc=lambda: _le_gust(_le_speeds()["VCmax"], _sd26e().UDE_VC, _pd().MTOW)[0],
        expected=4.543267, tolerance=0.01, unit="g",
    ),
    Claim(
        id="LE_N_LIMIT_POS",
        category="Fischer 26E-LE / V-n and wing",
        title="Positive limit load factor (FINDING against the spec table's 4.78 g)",
        claim="FINDING: +4.543 g (gust at V_Cmax over the 3.8 g floor), as sd.N_LIMIT_POS publishes; "
              "26ELE-SPEC.md section 2 tabulates '+4.78 g class', which no case reproduces: the full "
              "set pulls 4.543 g and the lightest fit, the worst of the five, 4.632 g. The spec's 4.78 "
              "is 5.2 % above the module it points to (the number coincides with the wing's "
              "lift-curve slope, 4.784 per radian; no load factor of this aircraft is 4.78)",
        formula="n = max(3.8, n_gust(V_C), n_gust(V_Cmax), n_gust(V_D))",
        source="V-n construction rebuilt here; spec text read against it",
        citation_pages=[_SD_PG + " §1", "26ELE-SPEC.md §2"],
        calc=lambda: _le_limit()[0],
        expected=4.543267, tolerance=0.003, unit="g",
    ),
    Claim(
        id="LE_N_LIMIT_NEG",
        category="Fischer 26E-LE / V-n and wing",
        title="Negative limit: what the inverted wing can pull",
        claim="-2.285 g: the gust asks -2.54, the inverted wing (0.8 CLmax) delivers -2.285 at V_Cmax "
              "(sd.N_LIMIT_NEG; the spec's -2.28 g)",
        formula="n = -(V_Cmax / Vs,neg)^2",
        source="V-n construction; the negative CLmax factor live",
        citation_pages=[_SD_PG + " §1", "26ELE-SPEC.md §2"],
        calc=lambda: _le_limit()[1],
        expected=-2.28488, tolerance=0.005, unit="g",
    ),
    Claim(
        id="LE_N_LIMIT_LIGHTEST",
        category="Fischer 26E-LE / V-n and wing",
        title="Limit load factor of the lightest fit",
        claim="+4.632 g on the 58.76 kg bare-frame fit: the lighter the fit, the more gust g it "
              "pulls on this wing (sd.N_LIMIT_POS_LIGHTEST)",
        formula="n_gust at m_lightest",
        source="V-n construction rebuilt here at the fifth fit's mass",
        citation_pages=[_SD_PG + " §1"],
        calc=lambda: _le_limit(m=_le_mass(masts=False, dome=False, core=False)[0])[0],
        expected=4.631850, tolerance=0.005, unit="g",
    ),
    Claim(
        id="LE_ROOT_SHEAR_LIMIT",
        category="Fischer 26E-LE / V-n and wing",
        title="Root shear at limit, closed form",
        claim="1,001.65 N per semi-span at +4.543 g, wing relief (15.25 kg) and the mast gimbal "
              "included (sd.V_ROOT_LIM)",
        formula="V = n g (m - m_wing)/2 - n g m_mast",
        source="free-body on the semi-span",
        citation_pages=[_SD_PG + " §2"],
        calc=lambda: _schrenk_root(_le_limit()[0], _pd().MTOW)[0],
        expected=1001.6500, tolerance=2.0, unit="N",
    ),
    Claim(
        id="LE_ROOT_MOMENT_LIMIT",
        category="Fischer 26E-LE / V-n and wing",
        title="Root bending moment at limit: closed form against layer 2's integration",
        claim="sd publishes 1,475.8 N m on 201 stations; the closed-form Schrenk centroid gives "
              "1,462.3 N m, 0.9 % below it (the same bias the 26E's layer shows)",
        formula="M = n g (m - m_w)/2 (y_trap + y_ell)/2 - n g m_mast y_mast",
        source="Schrenk (NACA TM 948), centroids closed form",
        citation_pages=[_SD_PG + " §2"],
        calc=lambda: _schrenk_root(_le_limit()[0], _pd().MTOW)[1],
        expected=1475.7746, tolerance=16.0, unit="N m",
    ),
    Claim(
        id="LE_ROOT_MOMENT_ULT_GOV",
        category="Fischer 26E-LE / V-n and wing",
        title="Governing root moment at ultimate: the masts-removed fit",
        claim="2,229.5 N m at ultimate on the masts-removed fit (60.06 kg, 4.588 g): the lighter "
              "fit with no mast relief governs over the full set's 2,213.7 N m (sd.M_ROOT_ULT_GOV)",
        formula="max over fits of 1.5 M(n_fit, m_fit)",
        source="five loadings rebuilt here, closed form (0.9 % below layer 2's integration)",
        citation_pages=[_SD_PG + " §2"],
        calc=lambda: max(c["M_ult"] for c in _le_wing_cases()),
        expected=2229.4611, tolerance=25.0, unit="N m",
    ),
    Claim(
        id="LE_WING_GOV_RATIO",
        category="Fischer 26E-LE / V-n and wing",
        title="The masts-removed fit loads the root 0.7 % more than the full set",
        claim="M_ult(masts off) / M_ult(full set) = 1.0071 (2,229.5 / 2,213.7): the workshop-swap "
              "fit is the governing wing case",
        formula="M_ult,masts-off / M_ult,full",
        source="two loadings rebuilt here; the closed form's bias cancels",
        citation_pages=[_SD_PG + " §2"],
        calc=lambda: _le_wing_cases()[1]["M_ult"] / _le_wing_cases()[0]["M_ult"],
        expected=1.007142, tolerance=0.002,
    ),
    Claim(
        id="LE_CAP_STRESS",
        category="Fischer 26E-LE / V-n and wing",
        title="Spar cap stress at ultimate on the frozen cap",
        claim="194.4 MPa on the frozen 110.6 mm^2 cap at the governing ultimate moment, against "
              "340 MPa (sd.SIG_CAP_LE); the closed-form moment puts it 0.9 % low",
        formula="sigma = M_ult / (A_cap h)",
        source="two-cap beam; cap area and box depth from the frozen 26E sizing call",
        citation_pages=[_SD_PG + " §2"],
        calc=lambda: (max(c["M_ult"] for c in _le_wing_cases())
                      / (_spar26e()["A_cap"] * _spar26e()["h"]) / 1e6),
        expected=194.4447, tolerance=3.0, unit="MPa",
    ),
    Claim(
        id="LE_WEB_SHEAR",
        category="Fischer 26E-LE / V-n and wing",
        title="Web shear stress at the governing ultimate root shear",
        claim="9.727 MPa on the frozen 1.5 mm web (sd.TAU_WEB_LE); the root shear is exact in "
              "closed form",
        formula="tau = V_ult / (h t_web)",
        source="governing shear rebuilt here; web and box depth from the frozen sizing call",
        citation_pages=[_SD_PG + " §2"],
        calc=lambda: (max(c["V_ult"] for c in _le_wing_cases())
                      / (_spar26e()["h"] * _spar26e()["t_web"]) / 1e6),
        expected=9.726593, tolerance=0.05, unit="MPa",
    ),
    Claim(
        id="LE_TAIL_LOAD_ULT",
        category="Fischer 26E-LE / V-n and wing",
        title="Horizontal-tail ultimate load",
        claim="763.2 N ultimate: the tail's gust increment at V_Cmax plus the balancing load at "
              "(n - 1), x 1.5 (sd.P_TAIL_ULT_LE; the 26E's 764.4 N)",
        formula="1.5 (q S_ht a_t (U/V) eta + (n-1) m g c 0.15 / l_t)",
        source="rebuilt here at the derivative's mass and limit factor",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: _le_tail_load_ult(),
        expected=763.2468, tolerance=1.5, unit="N",
        snapshot_of=("balancing-moment coefficient 0.15 c typed inside fischer26e_sd.tail_load_ult()"),
    ),
    Claim(
        id="LE_BOOM_MARGIN",
        category="Fischer 26E-LE / V-n and wing",
        title="Margin on the frozen tail boom",
        claim="MS +0.232 on the frozen 50 mm x 1.25 mm carbon tube at the derivative's tail load "
              "(sd.MS_BOOM_LE; the 26E's +0.231)",
        formula="MS = sigma_allow / (M ro / I) - 1, M = P_tail L / 2",
        source="frozen tube sized on the 26E's own load (frozen parent function), stressed here",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: (_sd26e().SIG_TUBE
                      / (0.5 * _le_tail_load_ult() * _boom26e()["L"] * (_sd26e().BOOM_OD / 2)
                         / _boom26e()["I"]) - 1.0),
        expected=0.232408, tolerance=0.003,
        snapshot_of=("balancing-moment coefficient 0.15 c typed inside fischer26e_sd.tail_load_ult()"),
    ),

    # ═══════════════════ joints ═══════════════════
    Claim(
        id="LE_PYLON_DRAG_VD",
        category="Fischer 26E-LE / joints",
        title="Drag on one pylon at V_D",
        claim="4.158 N per gimbal at V_D (sd.D_PYLON_VD)",
        formula="D = 1/2 rho0 V_D^2 CdA",
        source="independent V_D and CdA",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: 0.5 * _isa(0.0)[0] * _le_speeds()["VD"] ** 2 * _pylon_cda(),
        expected=4.157707, tolerance=0.02, unit="N",
    ),
    Claim(
        id="LE_SLEW_INERTIA",
        category="Fischer 26E-LE / joints",
        title="Slew inertia of one mast triplet and its rotating pod share",
        claim="I_slew = 9.459e-3 kg m^2: three 100 g masts as rods pivoted at the pod axis "
              "(offset 35 mm) plus half the remaining pod mass as a solid cylinder",
        formula="I = 3 m (L^2/3 + r^2) + (M_pod - 3 m) f_rot r^2 / 2",
        source="F.7A masses and the pod size live",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: _slew()["I"],
        expected=0.009459375, tolerance=0.000002, unit="kg m^2",
    ),
    Claim(
        id="LE_SLEW_ALPHA",
        category="Fischer 26E-LE / joints",
        title="Peak slew acceleration on the S-curve",
        claim="24 rad/s^2 = 2 x 3 rad/s over the 250 ms ramp (sd.ALPHA_SLEW)",
        formula="alpha = 2 omega / t_ramp",
        source="slew rate and ramp live",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: _slew()["alpha"],
        expected=24.0, tolerance=0.01, unit="rad/s^2",
    ),
    Claim(
        id="LE_SLEW_TORQUE",
        category="Fischer 26E-LE / joints",
        title="Pylon slew reaction torque",
        claim="0.2270 N m = I_slew x alpha per gimbal (sd.T_SLEW)",
        formula="T = I alpha",
        source="inertia and acceleration rebuilt here",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: _slew()["T"],
        expected=0.227025, tolerance=0.0005, unit="N m",
    ),
    Claim(
        id="LE_SLEW_GYRO",
        category="Fischer 26E-LE / joints",
        title="Gyroscopic couple of a slewing gimbal at the full-aileron roll rate",
        claim="0.01948 N m = I omega x p (sd.M_GYRO_SLEW) at 39.3 deg/s roll at V_C",
        formula="M = I omega p",
        source="inertia rebuilt here, roll rate from the strip-theory roll here",
        citation_pages=[_SD_PG + " §5"],
        calc=lambda: _slew()["H"] * math.radians(_roll(_le_speeds()["VC"])[3]),
        expected=0.019481, tolerance=0.0003, unit="N m",
    ),
    Claim(
        id="LE_PANEL_PRESSURE",
        category="Fischer 26E-LE / joints",
        title="Limit pressure on the turret-well closure panel at V_D",
        claim="212.1 Pa = 0.60 x q at V_D (belly Cp band -0.60 to +0.40, an assumption) "
              "(sd.P_PANEL_LIM)",
        formula="p = |Cp|max q_D, q_D = 1/2 rho0 V_D^2",
        source="independent V_D; Cp band live (cited assumption)",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: _panel_pressure(),
        expected=212.0898, tolerance=0.25, unit="Pa",
    ),
    Claim(
        id="LE_PANEL_FORCE",
        category="Fischer 26E-LE / joints",
        title="Closure-panel force at ultimate: pressure x aperture area",
        claim="17.15 N = 1.5 x 212.1 Pa x 0.0539 m^2 (the 262 mm turret-ring aperture) "
              "(sd.F_PANEL_ULT)",
        formula="F = SF p A, A = pi (d/2)^2",
        source="pressure rebuilt here; ultimate factor and aperture diameter live",
        citation_pages=[_SD_PG + " §3"],
        calc=lambda: (_sd26e().SF_ULT * _panel_pressure()
                      * math.pi * (_pd26e().GIMBAL_D / 2.0) ** 2),
        expected=17.15156, tolerance=0.05, unit="N",
    ),
    Claim(
        id="LE_ROLL_STRIKE_POD",
        category="Fischer 26E-LE / joints",
        title="Roll angle at which the mast pod touches the ground",
        claim="4.10 deg: a mast-gimbal pod bottom 0.025 m below the centreline, 1.50 m out, over a "
              "belly 0.133 m below it (sd.ROLL_STRIKE_POD_LE); the pod strikes first",
        formula="atan((z_item - z_lowest) / y_item)",
        source="geometry of the frame (live), roll-to-strike rebuilt here",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: _roll_strike(_mast_pod_bottom_z(), _pd26e().Y_MAST_GIMBAL, _belly_z()),
        expected=4.104234, tolerance=0.01, unit="deg",
    ),
    Claim(
        id="LE_ROLL_STRIKE_TIP",
        category="Fischer 26E-LE / joints",
        title="Roll angle at which the wingtip touches the ground",
        claim="6.53 deg for the lower surface at the tip, 3.34 m out, on the 2 deg dihedral "
              "(sd.ROLL_STRIKE_TIP_LE)",
        formula="atan((z_tip - z_lowest) / (b/2))",
        source="geometry of the frame (live), roll-to-strike rebuilt here",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: _roll_strike(_wing_tip_lower_z(), _pd26e().B_SPAN / 2.0, _belly_z()),
        expected=6.531415, tolerance=0.01, unit="deg",
    ),
    Claim(
        id="LE_ROLL_STRIKE_POD_26E",
        category="Fischer 26E-LE / joints",
        title="The 26E's pod roll-to-strike with its proud turret ball",
        claim="9.52 deg: the ball's bottom is the lowest point, so the pod clears the ground "
              "5.4 deg later than the derivative's flush belly allows (sd.ROLL_STRIKE_POD_26E)",
        formula="atan((z_pod - z_ball) / y_pod), z_ball = z_belly - exposed height",
        source="frame geometry live, roll-to-strike rebuilt here",
        citation_pages=[_SD_PG + " §6", _SD_PG + " §8"],
        calc=lambda: _roll_strike(_mast_pod_bottom_z(), _pd26e().Y_MAST_GIMBAL,
                                  _belly_z() - _pd26e().GIMBAL_EXPOSED * _pd26e().GIMBAL_D),
        expected=9.523365, tolerance=0.01, unit="deg",
    ),
    Claim(
        id="LE_MAST_BELOW_BELLY",
        category="Fischer 26E-LE / joints",
        title="A mast pointed 45 deg down reaches below the belly",
        claim="The tip of a 45 deg down-looking mast is 69 mm below the belly (sd.Z_MAST_TIP_DOWN "
              "-0.202 m against Z_BELLY -0.133 m): a mast that hangs there is the lowest part",
        formula="(z_row - L sin 45 deg) - z_belly",
        source="mast row station and length live; belly from the frame's pod diameter",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: ((_mast_pod_bottom_z() + _pd26e().MAST_GIMBAL_D / 2.0
                       - _pd26e().MAST_L * math.sin(math.radians(45.0))) - _belly_z()),
        expected=-0.069432, tolerance=0.001, unit="m",
    ),

    # ═══════════════════ trim and control ═══════════════════
    Claim(
        id="LE_TRIM_DE_FULL_VC",
        category="Fischer 26E-LE / trim and control",
        title="Elevator to trim the full set at V_C",
        claim="-3.128 deg (trailing edge up) at the full set's 25.28 % MAC and V_C, frozen tail "
              "incidence -5.5 deg (sd.DE_FULL_VC); the 26E needed -3.774 deg",
        formula="lift and moment balance, eliminate the elevator",
        source="longitudinal trim rebuilt here (closed form); neutral point and tail geometry live",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: _trim_full()[2],
        expected=-3.127804, tolerance=0.01, unit="deg",
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_TRIM_DE_WORST",
        category="Fischer 26E-LE / trim and control",
        title="Worst-case elevator over five fits at V_C and 1.1 V_S1",
        claim="8.341 deg (masts and DOM removed, at 1.1 V_S1) against 17.5 deg available "
              "(sd.DE_TRIM_WORST)",
        formula="max |de| over fits x speeds",
        source="five weight statements and trims rebuilt here",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: _trim_worst(),
        expected=8.341154, tolerance=0.02, unit="deg",
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_TRIM_DRAG_WING",
        category="Fischer 26E-LE / trim and control",
        title="Trim drag: the wing carrying the tail's download",
        claim="dCD = 0.001871 = k (CL_w^2 - CL^2) at V_C (sd.TRIM_CRUISE['cdi_w'])",
        formula="k (CL_w^2 - CL^2)",
        source="trim and EW polar rebuilt here",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: _trim_cruise()["cdi_w"],
        expected=0.00187107, tolerance=0.00002,
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_TRIM_DRAG_TOTAL",
        category="Fischer 26E-LE / trim and control",
        title="Total trim drag at cruise",
        claim="dCD = 0.002491, 5.0 % of the untrimmed 0.04988 (sd.CD_TRIM_CRUISE; the 26E's 0.002829)",
        formula="dCD = cdi_w + cdi_t + cd_de",
        source="three trim drag terms rebuilt here",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: _trim_cruise()["dCD"],
        expected=0.00249081, tolerance=0.00003,
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_LD_TRIMMED",
        category="Fischer 26E-LE / trim and control",
        title="Trimmed cruise lift-to-drag",
        claim="L/D = 15.25 trimmed against 16.01 untrimmed (sd.LD_CRUISE_TRIMMED)",
        formula="CL / (CD_ref + dCD)",
        source="polar and trim drag rebuilt here",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: _trim_cruise()["CL"] / (_trim_cruise()["CD_ref"] + _trim_cruise()["dCD"]),
        expected=15.25209, tolerance=0.01,
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_TRIM_POWER_COST",
        category="Fischer 26E-LE / trim and control",
        title="Trim drag priced in propulsive power",
        claim="46.6 W = 932.97 W x dCD / CD_ref (sd.DP_TRIM_W)",
        formula="P_prop dCD / CD_ref",
        source="propulsive power and trim drag rebuilt here",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: ((_le_cruise()["P_el"] - _pd().HOTEL_W)
                      * _trim_cruise()["dCD"] / _trim_cruise()["CD_ref"]),
        expected=46.58568, tolerance=0.1, unit="W",
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_TAIL_ZERO_INCIDENCE",
        category="Fischer 26E-LE / trim and control",
        title="Tail incidence that would zero the elevator at the full set's cruise",
        claim="-7.22 deg against the frozen -5.5 deg (sd.I_TAIL_ZERO_LE): a 1.72 deg shim would "
              "trim the full set with the elevator neutral. Closed form: the lift and moment "
              "balance do not depend on the incidence, only the elevator does, by 1/tau",
        formula="i_t,0 = i_t + tau de",
        source="trim rebuilt here",
        citation_pages=[_SD_PG + " §4"],
        calc=lambda: _sd26e().I_TAIL_DEG + _TRIM_TAU_E * _trim_full()[2],
        expected=-7.220292, tolerance=0.01, unit="deg",
        snapshot_of=("model constants typed inside fischer26e_sd.trim(): wing zero-lift angle -3.5 deg, "
            "elevator effectiveness 0.55, downwash offset 0.4/(pi AR)"),
    ),
    Claim(
        id="LE_ROLL_RATE_VC",
        category="Fischer 26E-LE / trim and control",
        title="Full-aileron roll rate at V_C",
        claim="39.3 deg/s: helix angle 0.1377 rad at 20 deg aileron, 16.63 m/s EAS "
              "(sd.ROLL_VC)",
        formula="p = (pb/2V) 2 V / b",
        source="strip-theory aileron power and roll damping rebuilt here",
        citation_pages=[_SD_PG + " §5"],
        calc=lambda: _roll(_le_speeds()["VC"])[3],
        expected=39.33237, tolerance=0.05, unit="deg/s",
    ),
    Claim(
        id="LE_XWIND_LIMIT",
        category="Fischer 26E-LE / trim and control",
        title="Launch crosswind the fins hold (a requirement NOT met, published as such)",
        claim="3.48 m/s at rail exit against the 8 m/s requirement (sd.XWIND_LIMIT; sd.XWIND_MET "
              "False): the derivative inherits the 26E's failed requirement unchanged (the 26E: 3.48)",
        formula="V tan(Cn_dr dr_max / Cn_beta)",
        source="twin-fin yaw authority rebuilt here",
        citation_pages=[_SD_PG + " §5"],
        calc=lambda: _crosswind_limit(_le_launch(h=0.0)["Vx"]),
        expected=3.478180, tolerance=0.01, unit="m/s",
        snapshot_of=("model literals typed inside fischer26e_sd.yaw_authority(): rudder effectiveness 0.5, "
            "pod weathercock term 0.0015"),
    ),

    # ═══════════════════ recovery ═══════════════════
    Claim(
        id="LE_CANOPY_AREA",
        category="Fischer 26E-LE / recovery",
        title="Canopy for 5 m/s at the derivative's MTOW at the 1,500 m field",
        claim="S_o = 60.71 m^2 (CD 0.75) at 61.41 kg (sd.S_CANOPY; the 26E's 60.87)",
        formula="S = 2 m g / (rho v^2 CD)",
        source="steady descent, ISA here",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: _canopy_area(),
        expected=60.71410, tolerance=0.1, unit="m^2",
    ),
    Claim(
        id="LE_OPEN_SHOCK_G",
        category="Fischer 26E-LE / recovery",
        title="Full-open deployment at V_D on the infinite-mass bound",
        claim="29.4 g against a 4.54 g wing: reefing is required (sd.N_OPEN; the 26E's 29.5 g)",
        formula="n = 1/2 rho0 V_D^2 S CD Cx / (m g)",
        source="Knacke eq. 5-52; V_D and canopy rebuilt here, CD and opening factor live",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: (0.5 * _isa(0.0)[0] * _le_speeds()["VD"] ** 2 * _canopy_area()
                      * _sd26e().CD_CANOPY * _sd26e().CX_OPEN / (_pd().MTOW * G_STD)),
        expected=29.39937, tolerance=0.15, unit="g",
    ),
    Claim(
        id="LE_OPEN_SAFE_SPEED",
        category="Fischer 26E-LE / recovery",
        title="Full-open deployment is only safe below the stall speed",
        claim="9.44 m/s EAS = 0.738 V_S1 (sd.V_OPEN_OK): no flyable full-open deployment exists",
        formula="V = sqrt(2 n_lim m g / (rho0 S CD Cx)) / V_S1",
        source="Knacke bound inverted at the limit load factor, all rebuilt here",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: (math.sqrt(2.0 * _le_limit()[0] * _pd().MTOW * G_STD
                                / (_isa(0.0)[0] * _canopy_area() * _sd26e().CD_CANOPY
                                   * _sd26e().CX_OPEN)) / _le_speeds()["VS1"]),
        expected=0.738175, tolerance=0.003,
    ),
    Claim(
        id="LE_AIRBAG_STROKE",
        category="Fischer 26E-LE / recovery",
        title="Airbag stroke onto the pack's 6 g, no turret ball",
        claim="326.8 mm at 5 m/s, 6 g, stroke efficiency 0.65 (sd.AIRBAG_STROKE): the derivative "
              "lands the flush belly this high above the ground at contact",
        formula="s = v^2 / (2 n g eta)",
        source="work-energy; sink speed, allowable g and efficiency live",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: (_pd26e().RECOVERY_SINK_V ** 2
                      / (2.0 * _sd().PACK_G_LAND * G_STD * _sd26e().AIRBAG_ETA) * 1000.0),
        expected=326.832, tolerance=1.0, unit="mm",
    ),
    Claim(
        id="LE_LANDING_ENERGY",
        category="Fischer 26E-LE / recovery",
        title="Landing energy under the canopy",
        claim="767.7 J at 5 m/s on 61.41 kg (sd.E_LAND)",
        formula="E = 1/2 m v^2",
        source="kinetic energy",
        citation_pages=[_SD_PG + " §6"],
        calc=lambda: 0.5 * _pd().MTOW * _pd26e().RECOVERY_SINK_V ** 2,
        expected=767.650, tolerance=1.0, unit="J",
    ),

    # ═══════════════════ common parts carried from the 26E's ledger ═══════════════════
    # Each is about a part the derivative inherits UNCHANGED (frame geometry, the main
    # 12S18P module, the boom, the aileron, the launcher) and reads the FROZEN 26E layers.
    # The 26E's turret, Starlink, cruise point at 3,200 m AGL and mass-dependent claims
    # were NOT carried; the derivative's own versions are the LE_ claims above.
    Claim(
        id="E26_ISA_RHO_1500_FIELD",
        category="Fischer 26E-LE / common parts",
        title="Density at the 1,500 m mountain field (canopy and launcher corner)",
        claim="rho = 1.058 kg/m^3 at the 1,500 m field the canopy and the launcher corner use",
        formula="ISA at pd26e.FIELD_ELEV_MAX",
        source="ISO 2533, implemented here independently of pd.isa()",
        citation_pages=["pages_fischer26e_sd.md §8", _SD_PG + " §6"],
        calc=lambda: _isa(_pd26e().FIELD_ELEV_MAX)[0],
        expected=1.0581, tolerance=0.0010, unit="kg/m^3",
    ),
    Claim(
        id="E26_WS_LAUNCHER_RULE",
        category="Fischer 26E-LE / common parts",
        title="The launcher-bounded wing loading",
        claim="W/S = 14.12 kg/m^2 = rho_corner a_mean s CLmax / 1.2^2 with rho 0.9399 kg/m^3 at the "
              "1,500 m ISA+35 corner, a_mean = 6.0 g / 1.0882 - sin 10 deg = 5.34 g, the 3.00 m "
              "stroke and CLmax 1.35: the launcher is the 26E's and is unchanged",
        formula="W/S = rho(1500 m, ISA+35)(CAT_G_MAX / peak-to-mean - sin elev) CAT_STROKE CLmax / 1.2^2",
        source="work-energy on the stroke, closed form here; ISA here; frozen pd inputs live",
        citation_pages=["pages_fischer26e_pd.md §2", _PD_PG + " §6"],
        calc=lambda: _ws_launcher(),
        expected=14.116, tolerance=0.01, unit="kg/m^2",
    ),
    Claim(
        id="E26_POD_LENGTH_RULE",
        category="Fischer 26E-LE / common parts",
        title="Pod length follows the wing (the pod is re-used, D5)",
        claim="L_pod = wing-root LE 1.300 m + root chord 0.861 m + 0.599 m aft of the TE = 2.760 m",
        formula="L = X_LE_ROOT + 2 S / (sqrt(AR S) (1 + taper)) + POD_AFT_OF_TE",
        source="planform geometry here; stations live from fischer26e_pd",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: (_pd26e().X_LE_ROOT
                      + 2.0 * _pd26e().S_REF / (math.sqrt(_pd26e().AR * _pd26e().S_REF)
                                                * (1.0 + _pd26e().TAPER))
                      + _pd26e().POD_AFT_OF_TE),
        expected=2.7598, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_SPAN",
        category="Fischer 26E-LE / common parts",
        title="Span",
        claim="b = 6.671 m from AR 10 on 4.45 m^2",
        formula="b = sqrt(AR S)",
        source="planform geometry",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: math.sqrt(_pd26e().AR * _pd26e().S_REF),
        expected=6.671, tolerance=0.005, unit="m",
    ),
    Claim(
        id="E26_MAC",
        category="Fischer 26E-LE / common parts",
        title="Mean aerodynamic chord",
        claim="MAC = 0.6858 m on a 0.55-taper trapezoid of 4.45 m^2",
        formula="c_r = 2S/(b(1+l));  MAC = (2/3) c_r (1+l+l^2)/(1+l)",
        source="trapezoidal-wing geometry",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: (2.0 / 3.0) * (2 * _pd26e().S_REF
                                    / (math.sqrt(_pd26e().AR * _pd26e().S_REF) * (1 + _pd26e().TAPER)))
        * (1 + _pd26e().TAPER + _pd26e().TAPER ** 2) / (1 + _pd26e().TAPER),
        expected=0.6858, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_TAIL_VOLUME",
        category="Fischer 26E-LE / common parts",
        title="Horizontal-tail volume coefficient",
        claim="Vh = 0.400 on the twin-boom tail (design 0.40)",
        formula="Vh = S_ht l_t / (S c)",
        source="Raymer table 6.4 target; geometry read live",
        citation_pages=["pages_fischer26e_pd.md §2"],
        calc=lambda: _pd26e().S_HT * _pd26e().L_TAIL / (_pd26e().S_REF * _pd26e().MAC),
        expected=0.400, tolerance=0.004,
    ),
    Claim(
        id="E26_PACK_E_USABLE",
        category="Fischer 26E-LE / common parts",
        title="Main-module usable energy (12S18P)",
        claim="4,230 Wh usable = 216 cells x 23.04 Wh x 0.85 DoD: the 26E's pack is the derivative's "
              "common module",
        formula="E = n Ah V_nom DoD",
        source="cell count x cell energy x usable fraction",
        citation_pages=["pages_fischer26e_pd.md §3", _PD_PG + " §6"],
        calc=lambda: (_pd26e().PACK["n"] * _pd26e().BASELINE_CELL["Ah"]
                      * _pd26e().BASELINE_CELL["V_nom"] * _pd26e().DOD_USABLE),
        expected=4230.1, tolerance=5.0, unit="Wh",
    ),
    Claim(
        id="E26_PACK_MASS",
        category="Fischer 26E-LE / common parts",
        title="Main-module mass at install's cell fraction",
        claim="15.38 kg = 216 x 62 g / 0.87 (install's built module)",
        formula="m_pack = n m_cell / f_cell",
        source="pack model of the frozen frame",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: _pd26e().PACK["n"] * _pd26e().BASELINE_CELL["mass"] / _pd26e().PACK_CELL_FRAC,
        expected=15.3825, tolerance=0.02, unit="kg",
    ),
    Claim(
        id="E26_PACK_WHKG_USABLE",
        category="Fischer 26E-LE / common parts",
        title="Pack-level usable specific energy (Si-anode baseline)",
        claim="275.0 Wh/kg usable = 371.6 Wh/kg cell x 0.87 x 0.85",
        formula="(Ah V / m) f_cell DoD",
        source="cell announcement figures",
        citation_pages=["pages_fischer26e_pd.md §3"],
        calc=lambda: (_pd26e().BASELINE_CELL["Ah"] * _pd26e().BASELINE_CELL["V_nom"]
                      / _pd26e().BASELINE_CELL["mass"] * _pd26e().PACK_CELL_FRAC
                      * _pd26e().DOD_USABLE),
        expected=274.997, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_PACK_ONE_LAYER_BLOCK",
        category="Fischer 26E-LE / common parts",
        title="The 12S18P main module fits the pod in ONE layer",
        claim="8 cells across on a 22.6 mm pitch inside the 13 mm pack walls: 27 rows = 610 mm long "
              "(the derivative's forward module sits in the vacated turret well, not in this bay)",
        formula="L = ceil(n / cols) pitch, cols = floor((0.88 d_eq - 2 x 12 mm - 2 wall) / pitch)",
        source="pd volume closure rebuilt; wall allowance and d_eq live",
        citation_pages=["pages_fischer26e_pd.md §4"],
        calc=lambda: math.ceil(_pd26e().PACK["n"]
                               / int((_pd26e().D_POD_EQ * 0.88 - 0.024 - 2 * _pd26e().PACK_WALL_ALLOW)
                                     // (_pd26e().CELL_D + 0.0015)))
        * (_pd26e().CELL_D + 0.0015),
        expected=0.6102, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_PACK_CRASH_LOAD",
        category="Fischer 26E-LE / common parts",
        title="Main-pack retention: the largest load in the aircraft",
        claim="9 g forward on the 15.38 kg main pack x 1.5 = 2.04 kN ultimate; the derivative adds "
              "a separate tray for the forward module and leaves this retention untouched",
        formula="F = 9 g m_pack 1.5",
        source="USAR.561(b) emergency landing",
        citation_pages=["pages_fischer26e_sd.md §4", _SD_PG + " §3"],
        calc=lambda: (_sd26e().N_CRASH_FWD * G_STD * _pd26e().PACK["m_pack"]
                      * _sd26e().SF_ULT / 1000.0),
        expected=2.0365, tolerance=0.01, unit="kN",
    ),
    Claim(
        id="E26_BOOM_F1_BARE",
        category="Fischer 26E-LE / common parts",
        title="Bare boom first bending (the frozen tail boom)",
        claim="50 mm x 1.25 mm carbon tube, 1.94 m cantilever: f1 = 22.0 Hz (unchanged in the "
              "derivative)",
        formula="f1 = (1.875^2 / 2 pi) sqrt(EI / (m' L^4))",
        source="Euler-Bernoulli cantilever; wall solved here for 400 MPa on the 26E's tail load",
        citation_pages=["pages_fischer26e_sd.md §4", _SD_PG + " §3"],
        calc=lambda: _boom26e()["f1"],
        expected=22.04, tolerance=0.3, unit="Hz",
    ),
    Claim(
        id="E26_DOWNWASH_GRADIENT",
        category="Fischer 26E-LE / common parts",
        title="Handbook downwash gradient",
        claim="d eps/d alpha = 2 a_w/(pi AR) = 0.305",
        formula="d eps/d alpha = 2 a_w / (pi AR)",
        source="lifting-line handbook",
        citation_pages=["pages_fischer26e_pd.md §6", "pages_fischer26e_sd.md §5"],
        calc=lambda: 2 * _lift_slope() / (math.pi * _pd26e().AR),
        expected=0.3046, tolerance=0.002,
    ),
    Claim(
        id="E26_WING_LIFT_SLOPE",
        category="Fischer 26E-LE / common parts",
        title="Wing lift-curve slope",
        claim="a_w = 4.784 /rad on AR 10 from the SD7062's 5.9 /rad",
        formula="a = a0 AR / (AR + 2 (AR + 4)/(AR + 2))",
        source="Helmbold-type finite-wing correction",
        citation_pages=["pages_fischer26e_pd.md §6"],
        calc=lambda: _lift_slope(),
        expected=4.784, tolerance=0.005, unit="1/rad",
    ),
    Claim(
        id="E26_ROLL_HELIX",
        category="Fischer 26E-LE / common parts",
        title="Roll authority: helix angle of the frozen ailerons",
        claim="pb/2V = 0.138 rad at 20 deg aileron against a 0.07 floor (independent of mass and speed)",
        formula="pb/2V = -Cl_da da / Cl_p",
        source="strip theory, rebuilt",
        citation_pages=["pages_fischer26e_sd.md §6", _SD_PG + " §5"],
        calc=lambda: _roll(1.0)[2],
        expected=0.1377, tolerance=0.002, unit="rad",
    ),

    # ═══════════════════ revision 8-11 ports (nav, wind, modes, cell) ═══════════════════
    Claim(
        id="LE_NAV_DR_RATE",
        category="Fischer 26E-LE / navigation under denial (rev 8 port)",
        title="Unaided dead-reckoning velocity error at the 26E-LE's cruise",
        claim="1.66 m/s 1-sigma: the parent fcs's 1.5 m/s wind change, 2% of TAS and 2 deg of heading RSS at the live cruise TAS",
        formula="sqrt(1.5^2 + (0.02 V)^2 + (V 2 deg)^2), V the live EW-fit cruise point",
        source="fcs section 8's velocity error (its three inputs ASSUMED there), at the 26E-LE's slower cruise (nav section 2)",
        citation_pages=["pages_fischer26ele_nav.md §2"],
        calc=lambda: _le_dr_sigma_v(),
        expected=1.6638, tolerance=0.003, unit="m/s",
        snapshot_of="fischer26e_fcs SIGMA_WIND_DR 1.5, SIGMA_TAS_FRAC 0.02, SIGMA_HDG_MAG_DEG 2.0 (ASSUMED there)",
    ),
    Claim(
        id="LE_NAV_CRPA_STANDOFF_100W",
        category="Fischer 26E-LE / navigation under denial (rev 8 port)",
        title="Stand-off at which a 100 W jammer denies L1 through a 30 dB CRPA null",
        claim="4.03 km: free-space J/S = 70 dB tolerated (40 dB tracking + 30 dB null), S_min -158.5 dBW, 0 dBi toward the jammer",
        formula="FSPL(d) = 10 log 100 + 0 + 158.5 - 70; d = 10^((FSPL - 20 log f + 147.55)/20)",
        source="ICD-GPS-200 minimum received power; Friis free-space loss at L1 (nav section 3c). The aircraft's OWN receiver (D7)",
        citation_pages=["pages_fischer26ele_nav.md §3c"],
        calc=lambda: _le_js_standoff_m(100.0, 40.0 + 30.0) / 1e3,
        expected=4.0281, tolerance=0.01, unit="km",
        snapshot_of="fischer26ele_nav JS_TRACK_DB 40, CRPA_NULL_DB 30, G_RX_L1_DBI 0 (ASSUMED there); S_MIN_DBW cited",
    ),
    Claim(
        id="LE_WIND_HOLD_CRUISE",
        category="Fischer 26E-LE / wind aloft (rev 8 port)",
        title="Wind the aircraft is credited with holding a ground-fixed orbit in at cruise",
        claim="13.42 m/s: 0.75 x the live cruise TAS (the hold fraction ASSUMED in wind)",
        formula="0.75 x V_cruise",
        source="wind section 1",
        citation_pages=["pages_fischer26ele_wind.md §1"],
        calc=lambda: 0.75 * _le_cruise()["V"],
        expected=13.4216, tolerance=0.02, unit="m/s",
        snapshot_of="fischer26ele_wind WIND_HOLD_FRAC 0.75 (ASSUMED there)",
    ),
    Claim(
        id="LE_WIND_ORBIT_STATION_H",
        category="Fischer 26E-LE / wind aloft (rev 8 port)",
        title="Layer-1 station time if the whole station were the 20 deg orbit (the fallback pattern)",
        claim="3.69 h: the layer-1 station energy over the cruise point re-evaluated at n = 1/cos 20 deg (the orbit fallback; the books carry the racetrack from revision 6)",
        formula="(E_usable/(1+r) - E_climb - E_desc) / P(m x 1/cos 20 deg)",
        source="layer 1's polar at the orbit's load factor; pd.MISSION energies (live). The 20 deg orbit is sys's (ASSUMED)",
        citation_pages=["pages_fischer26ele_wind.md §1", "pages_fischer26ele_wind.md §8"],
        calc=lambda: (_pd().E_USABLE_WH / (1.0 + _pd().RESERVE_FRAC) - _pd().MISSION["E_climb"] - _pd().MISSION["E_desc"]) / _le_orbit_power_w(20.0),
        expected=3.6916, tolerance=0.01, unit="h",
        snapshot_of="fischer26e_sys ORBIT_BANK_DEG 20 (ASSUMED there)",
    ),
    Claim(
        id="LE_WIND_RACETRACK_TURN_FRACTION",
        category="Fischer 26E-LE / wind aloft (rev 8 port)",
        title="Share of the calm racetrack lap spent in the two 20 deg turns (the hold pattern the books carry from revision 6)",
        claim="13.4%: turn radius V^2/(g tan 20 deg) = 89.7 m at the cruise TAS, two 15.8 s turns, legs of 2,000 m band less two radii",
        formula="2 (pi R / V) / (2 leg / V + 2 pi R / V), leg = band - 2 R",
        source="mass section 5b / wind section 1b: the geometry on layer 1's cruise TAS and stand-off band (live); the 20 deg bank is sys's (ASSUMED)",
        citation_pages=["pages_fischer26ele_wind.md §1b", "pages_fischer26ele_mass.md §5"],
        calc=lambda: _le_racetrack(20.0)["f_turn"],
        expected=0.13407, tolerance=0.01, unit="-",
        snapshot_of="fischer26e_sys ORBIT_BANK_DEG 20 (ASSUMED there)",
    ),
    Claim(
        id="LE_WIND_RACETRACK_POWER_RATIO",
        category="Fischer 26E-LE / wind aloft (rev 8 port)",
        title="Lap-mean station power on the racetrack against level flight, layer 1's polar",
        claim="1.0084: the turns' load factor 1/cos 20 deg raises the induced drag on 13.4% of the lap; the orbit throughout would be 1.063",
        formula="(f_leg P(m) + f_turn P(m / cos 20 deg)) / P(m)",
        source="layer 1's polar at pd.MTOW and the cruise TAS (live); the geometry of LE_WIND_RACETRACK_TURN_FRACTION",
        citation_pages=["pages_fischer26ele_wind.md §1b", "pages_fischer26ele_ops.md §2"],
        calc=lambda: ((1.0 - _le_racetrack(20.0)["f_turn"]) * _le_orbit_power_w(0.0) + _le_racetrack(20.0)["f_turn"] * _le_orbit_power_w(20.0)) / _le_orbit_power_w(0.0),
        expected=1.00843, tolerance=0.002, unit="-",
        snapshot_of="fischer26e_sys ORBIT_BANK_DEG 20 (ASSUMED there)",
    ),
    Claim(
        id="LE_MODES_ARMING_CHECK",
        category="Fischer 26E-LE / flight-controller behaviour (rev 8 port)",
        title="ARMING_CHECK for operations: every check except GPS lock, GPS configuration and RC",
        claim="28598 = 2+4+16+32+128+256+512+1024+2048+8192+16384 (the ArduPilot bitmask, cited)",
        formula="sum of the named bits",
        source="ArduPilot ARMING_CHECK parameter documentation; modes section 4",
        citation_pages=["pages_fischer26ele_modes.md §4"],
        calc=lambda: float(2 + 4 + 16 + 32 + 128 + 256 + 512 + 1024 + 2048 + 8192 + 16384),
        expected=28598.0, tolerance=0.0, unit="",
        snapshot_of="ArduPilot ARMING_CHECK bit values (cited facts, re-checked by R-MODES-LE-7)",
    ),
    Claim(
        id="LE_CELL_FADE_AT_FLOOR",
        category="Fischer 26E-LE / cell measurement (rev 11 port)",
        title="Fraction of the announced usable energy the 3.42 h page floor needs (layer 1)",
        claim="88.7% on layer 1's level-flight station power: more than the margin leaves, so the fade budget against the "
              "page floor is set by how far layer 1 sits under it; the composed aircraft (ops) is further under still (R-mass-LE-5)",
        formula="(T_floor P + E_climb + E_desc)(1 + r) / E_usable, all live from pd",
        source="pd.MISSION, pd.PACK, pd.RESERVE_FRAC (live); cell section 4",
        citation_pages=["pages_fischer26ele_cell.md §4"],
        calc=lambda: (_pd().T_ONSTATION_F7LE * _pd().P_CRUISE_W + _pd().MISSION["E_climb"] + _pd().MISSION["E_desc"]) * (1.0 + _pd().RESERVE_FRAC) / _pd().PACK["E_usable"],
        expected=0.8867, tolerance=0.002, unit="",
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
    print(f"{Colors.BOLD}{Colors.CYAN}  PROVABLE CLAIMS — FISCHER 26E-LE{Colors.RESET}")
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

    print("# Provable Claims — Fischer 26E-LE\n")
    print("Every numerical statement in the Fischer 26E-LE layers 1-2 package that is backed by a second, "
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
    one is here because its input is a cited constant typed inside a module expression or a frozen function body,
    quoted rather than imported. Everything NOT on this list reads its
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
        description="Provable Claims — a second implementation of the Fischer 26E-LE layer 1-2 numbers"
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
