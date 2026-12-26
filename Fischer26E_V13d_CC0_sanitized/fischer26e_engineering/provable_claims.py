#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════
 PROVABLE CLAIMS — FISCHER 26E ENGINEERING PACKAGE
 A SECOND IMPLEMENTATION OF EVERY HEADLINE NUMBER
 Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.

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

 REVISION 4 (2026-10-06). Layer 1 re-froze on the handover's relay and
 identification loads: 63.39 kg, 4.55 m^2, 12S19P (228 cells, 4,465 Wh
 usable), wing root at 1.285 m, a 155.3 W hotel (relay transmit continuous,
 identification set), 1.632 h on station against the 1.5 h requirement and
 the 1.575 h design point. Every snapshot was re-pinned to its rev-4 output.
 Two FINDINGS are new: pd.ETA_PROP_CRUISE (0.7952) no longer matches prop's
 0.7899 (E26_PROP_ETA_BEMT), and mass's full chain, flying prop's BEMT climb
 and that efficiency, sits 2% under this file's layer-1 chain
 (E26_COMPOSED_FULL_CHAIN_BELOW_BOUND).

 REVISION 6 (2026-10-07). Layer 1 re-converged on Tier B8 (Silvus SC4480 class: 8 W RF,
 43 W DC at the 12 V rail, 258 g, Starlink Mini kept) with the glide-down DERIVED from the
 polar at V_Cmax (1,849 s, 94.2 Wh; rev 5 assumed 4 m/s, 13.3 min, 35 Wh and the SITL
 sortie found it unreachable): 65.00 kg, 4.70 m^2, 6.856 m span, wing root at 1.270 m, 12S20P
 (240 cells, 4,700 Wh usable), 183.5 W hotel, 1.599 h on station on layer 1's chain, 1.600 h
 on prop's. pd.ETA_PROP_CRUISE now cites prop's 0.7878 (the rev 4 residue is closed), pd's
 motor mass is re-pinned to prop's (the rev 4 mount row was absorbing 0.29 kg), and the
 pd<->mass loop closes 5 of 5 without the two/three-blade limit cycle. Every snapshot was
 re-pinned to its rev-6 output. The glide-down second implementation (_e26_descent_s) replaces
 the constant pd.DESCENT_RATE in every energy balance here. Two claims are new
 (E26_DESCENT_GLIDE_TIME, E26_DESCENT_ENERGY); E26_COMPOSED_FULL_CHAIN_BELOW_BOUND now records
 that the rev 4 finding is closed.

 REVISION 7 (2026-10-07). The operator's "budget heaters" decision: the avionics bay
 (Jetson Orin Nano -25 C and Cube Orange+ -10 C floors) is wrapped in an insulated foam box
 with a film heater (env section 8a, R-ENV-11/12), so the package holds -40 C ambient without
 a parts change. The bay's mass (0.037 kg) moved pd.HEATER_MASS and, through the pd<->mass loop,
 layer 1: 65.08 kg, 4.70 m^2 (the frozen wing stands), 12S20P, motor factor 1.40, 1.595 h on
 station. Seven claims are new (E26_BAY_*), each an independent derivation of env's bay
 numbers; every snapshot was re-pinned to its rev-7 output, no tolerance was loosened.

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


def _e26_descent_s(m=None, S=None, h_field=None, h_agl=None, dT=0.0):
    """Glide-down time (s), a second implementation of pd.descent_glide() (rev 6).
    Zero thrust, constant EAS at 1.3 x the best-endurance cruise EAS (V_Cmax), lift = weight,
    sink = V CD / CL on layer 1's drag polar at each height's density and viscosity from THIS
    file's ISA. pd integrates in 100 m steps; this one in 50 m steps with a trapezoid on the
    reciprocal sink rate, so the two share the polar (the design) and not the quadrature."""
    p = _pd()
    m = p.MTOW if m is None else m
    S = p.S_REF if S is None else S
    h_field = p.FIELD_ELEV_DESIGN if h_field is None else h_field
    h_agl = p.H_AGL_DESIGN if h_agl is None else h_agl
    c = _e26_cruise(m=m, h=h_field + h_agl, dT=dT, S=S)
    rho_top = _isa(h_field + h_agl, dT)[0]
    v_eas = 1.30 * c["V"] * math.sqrt(rho_top / 1.225)
    n = max(1, int(math.ceil(h_agl / 50.0 - 1e-9)))
    dz = h_agl / n

    def inv_rate(h):
        rho, _T, mu = _isa(h, dT)
        V = v_eas * math.sqrt(1.225 / rho)
        cd0, k, _e, _parts = p.drag_polar(V, rho, mu, S=S)
        cl = 2.0 * m * G_STD / (rho * V * V * S)
        return cl / (V * (cd0 + k * cl * cl))
    t = 0.0
    for i in range(n):
        h_lo = h_field + i * dz
        t += 0.5 * (inv_rate(h_lo) + inv_rate(h_lo + dz)) * dz
    return t


# ---- the avionics bay at cold (rev 7): a second implementation, from pd and quoted inputs ------
E26_BAY_JETSON_M = (0.103, 0.0905, 0.0348)     # m, Jetson Super dev kit incl. heatsink (research/r6 row 1f, quoted)
E26_BAY_CUBE_M = (0.0945, 0.0443, 0.0173 + 0.0223)   # m, Cube carrier with the Cube on it (r6 row 2a, quoted)
E26_BAY_CLEAR_M = 0.010          # m, ASSUMED clearance (env BAY_CLEARANCE_M)
E26_BAY_FOAM_T = 0.005           # m, the adopted wall (env BAY_FOAM_T, the pack sweep's minimum)
E26_BAY_K_FOAM, E26_BAY_H_FILM = 0.035, 5.0    # W/m K closed-cell foam, W/m^2 K inside film (env K_FOAM, H_IN_NAT, quoted)
E26_BAY_RHO_FOAM, E26_BAY_FILM_KG_M2 = 35.0, 0.30   # kg/m^3, kg/m^2 (install's, quoted)
E26_BAY_FLOOR_C, E26_BAY_MARGIN_K = -10.0, 5.0     # C Cube operating minimum (r6 row 2c), K margin (ASSUMED)
E26_BAY_CEIL_C = 55.0            # C Cube operating maximum (r6 row 2c)
E26_BAY_POD_AIR_C = (-33.073, -38.934)   # C, pod air at the adopted corner and the mountain station (env pack network, quoted)
E26_BAY_POD_AIR_HOT_C = 32.707   # C, pod air in the +50 C day's cruise (env pod_air_hot, quoted)
E26_BAY_CP = 900.0               # J/kg K, parts' mean specific heat (ASSUMED, env BAY_CP_PARTS)
E26_BAY_OTHER_HEATER_KG = 0.025 + 0.020 + 0.030 + 0.060   # kg: heated pitot less bare probe, window heater, turret film, controller (env class figures, quoted)


def _e26_bay_inside():
    c = E26_BAY_CLEAR_M
    L = max(E26_BAY_JETSON_M[0], E26_BAY_CUBE_M[0]) + 2 * c
    W = E26_BAY_JETSON_M[1] + E26_BAY_CUBE_M[1] + 3 * c
    H = max(E26_BAY_JETSON_M[2], E26_BAY_CUBE_M[2]) + 2 * c
    return L, W, H


def _e26_bay_ua(t=None):
    """Bay air to pod air, W/K: the six face panels IN PARALLEL, each with its own mean area and outside film
    (env's bay_ua takes one mean area for the whole box; the panels differ from it by a fraction of a percent)."""
    t = E26_BAY_FOAM_T if t is None else t
    L, W, H = _e26_bay_inside()
    ua = 0.0
    for a, b in ((L, W), (L, W), (L, H), (L, H), (W, H), (W, H)):
        a_in, a_out = a * b, (a + 2 * t) * (b + 2 * t)
        ua += 1.0 / (t / (E26_BAY_K_FOAM * math.sqrt(a_in * a_out)) + 1.0 / (E26_BAY_H_FILM * a_out))
    return ua


def _e26_bay_dissipation_w():
    """The bay's own flight dissipation: pd's Jetson and flight-controller hotel lines, read live."""
    return sum(w for n, w, _s in _pd().HOTEL_ITEMS if n.startswith(("Jetson", "flight controller")))


def _e26_bay_parts_area():
    return sum(2 * (d[0] * d[1] + d[0] * d[2] + d[1] * d[2]) for d in (E26_BAY_JETSON_M, E26_BAY_CUBE_M))


def _e26_bay_capacity():
    """J/K: pd's parts at the assumed cp, the lining film, and the bay air at the -40 C soak."""
    p = _pd()
    L, W, H = _e26_bay_inside()
    a_in = 2 * (L * W + L * H + W * H)
    return ((p.JETSON_MASS + p.FC_MASS) * E26_BAY_CP + E26_BAY_FILM_KG_M2 * a_in * 1100.0
            + _isa(p.FIELD_ELEV_DESIGN, p.DT_COLD_GROUND)[0] * (L * W * H) * 1005.0)


def _e26_bay_warmup_power(t_s=1800.0, T0=-40.0, T1=None, t=None):
    """Film power (W) that brings the lumped parts from the soak T0 (the sink too) to T1 in t_s. With a constant
    parts-to-air conductance G (film + radiation linearised at 253 K) the two-node network is first order:
    T_p(t) = T0 + (P / U)(1 - exp(-t / tau)), tau = C (G + U) / (G U), so P = U (T1 - T0) / (1 - exp(-t_s / tau))."""
    T1 = E26_BAY_FLOOR_C + E26_BAY_MARGIN_K if T1 is None else T1
    eps = 1.0 / (1.0 / 0.80 + 1.0 / 0.90 - 1.0)      # parts 0.80, lining 0.90 (both ASSUMED, env)
    G = (E26_BAY_H_FILM + 4.0 * eps * SIGMA_SB * 253.15 ** 3) * _e26_bay_parts_area()
    U = _e26_bay_ua(t)
    tau = _e26_bay_capacity() * (G + U) / (G * U)
    return U * (T1 - T0) / (1.0 - math.exp(-t_s / tau))


def _e26_bay_mass_kg(t=None):
    t = E26_BAY_FOAM_T if t is None else t
    L, W, H = _e26_bay_inside()
    foam = ((L + 2 * t) * (W + 2 * t) * (H + 2 * t) - L * W * H) * E26_BAY_RHO_FOAM
    film = E26_BAY_FILM_KG_M2 * 2 * (L * W + L * H + W * H)
    return foam + film



def _e26_station_hours(E_climb, P_el, hotel=None, h_agl=None, E_usable=None, m=None, S=None):
    """Hours on station from an energy balance: usable less reserve, less
    climb, less the glide-down (this file's own polar glide, _e26_descent_s) on hotel,
    divided by station power."""
    p = _pd()
    hotel = p.HOTEL_W if hotel is None else hotel
    h_agl = p.H_AGL_DESIGN if h_agl is None else h_agl
    E_usable = p.E_USABLE_WH if E_usable is None else E_usable
    E_desc = hotel * _e26_descent_s(m=m, S=S, h_agl=h_agl) / 3600.0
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
    return _e26_station_hours(E_climb, c["P_el"], h_agl=h_agl, m=m)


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


def _e26_manet_range(p_tx_dbm, f_hz, sens_dbm, g_each=2.0, l_cable=1.0, margin=10.0):
    """Free-space range of a MANET hop at a margin over the radio's sensitivity: conducted power and
    sensitivity are the vendor datasheet's (quoted), 2 dBi omni at both ends, 1 dB cable each end.
    Solved here from Friis, independent of fischer26e_relay."""
    fspl_max = p_tx_dbm + 2.0 * g_each - 2.0 * l_cable - sens_dbm - margin
    return 10 ** (fspl_max / 20.0) * C_LUM / (4.0 * math.pi * f_hz)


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
    climb time, live) + station + glide-down (the polar glide at V_Cmax) + post-landing, with the
    phase times fischer26e_sys.py states (480 / 60 / 300 s)."""
    p = _pd()
    t_desc = _e26_descent_s()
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
    e_desc = p.HOTEL_W * _e26_descent_s(m=m, S=S) / 3600.0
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


# ---- helpers ---------------------------------------------------------------------------------
E26_RO_ETA_24V = 0.94            # sys RAILS_BASE['24V'] efficiency (quoted)
E26_RO_CAMERA_LOADS_W = 40.0     # W: 25 cryocooler + 5 gimbal electronics + 10 stabilisation motors (pd.HOTEL_ITEMS)
E26_RO_TURRET_HEATERS_KG = 0.02 + 0.03   # kg: env's turret window heater and base film (quoted)
E26_RO_RADIO = {"A": (0.165, 8.0, False), "B1": (0.258, 24.0, True)}   # kg, W DC, Starlink kept — sys.RADIO_TIERS (quoted)


def _e26_ro_hotel(tier):
    """Relay-only station hotel (rev 6): pd's hotel (carries the baseline tier's radio and its 12 V loss)
    with that radio swapped for this tier's at the 12 V rail (0.92), the Starlink's 30 W through its 0.95 converter removed for Tier A, and the camera
    path (40 W at its loads) removed through the 24 V converter."""
    pd = _pd()
    kg, w, sl = E26_RO_RADIO[tier]
    h = sum(x for _, x, _s in pd.HOTEL_ITEMS) + (w - pd.RADIO_DC_W) / pd.RAIL_12V_ETA
    if not sl:
        h -= 30.0 / 0.95
    return h - E26_RO_CAMERA_LOADS_W / E26_RO_ETA_24V


def _e26_ro_size(tier, hold_h=None, turret=False):
    """Converged mass (kg), wing area (m^2), pack energy (Wh usable) of the aircraft without the turret:
    a plain relaxed fixed point on the weight statement summed here, with the mission energy
    (climb in 100 m steps, best-endurance cruise, glide-down hotel, reserve) rebuilt from pd's drag
    polar, motor and propeller functions."""
    pd = _pd()
    kg, _w, sl = E26_RO_RADIO[tier]
    hotel = _e26_ro_hotel(tier)
    t_st = (pd.T_ONSTATION_REQ if hold_h is None else hold_h) * (1.0 + pd.ENDURANCE_DESIGN_MARGIN)
    g0 = pd.G0

    def p_el(m, V, rho, mu, S, eta, hot):
        cd0, k, _e, _p = pd.drag_polar(V, rho, mu, S=S, gimbal=turret, masts=True, starlink=sl)
        q = 0.5 * rho * V * V
        cl = m * g0 / (q * S)
        d = q * S * (cd0 + k * cl * cl)
        p_shaft = d * V / eta
        return pd.electric_power_for(p_shaft, V, eta) + hot, p_shaft

    def energy(m, S):
        e_cl, h = 0.0, pd.FIELD_ELEV_DESIGN
        while h < pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN - 1e-9:
            rho, _t, mu = pd.isa(h)
            V = pd.CRUISE_VS_MARGIN * math.sqrt(2 * m * g0 / (rho * S * pd.CLMAX_3D))
            _p, p_lvl = p_el(m, V, rho, mu, S, pd.ETA_PROP_CLIMB, 0.0)
            roc = min(pd.CLIMB_ROC_TARGET, (pd.shaft_power_available(V, rho, m) - p_lvl) * pd.ETA_PROP_CLIMB / (m * g0))
            p_clm = pd.electric_power_for(p_lvl + m * g0 * roc / pd.ETA_PROP_CLIMB, V, pd.ETA_PROP_CLIMB) + hotel
            e_cl += p_clm * (100.0 / roc) / 3600.0
            h += 100.0
        rho, _t, mu = pd.isa(pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN)
        v_s = math.sqrt(2 * m * g0 / (rho * S * pd.CLMAX_3D))
        best, v_best, v = None, None, pd.CRUISE_VS_MARGIN * v_s
        while v < 3.0 * v_s:
            p, _ps = p_el(m, v, rho, mu, S, pd.ETA_PROP_CRUISE, hotel)
            if best is None or p < best:
                best, v_best = p, v
            v += 0.05
        # rev 6: the glide-down is derived from the polar at 1.3 x the best-endurance EAS, no thrust
        v_eas = pd.DESCENT_V_FACTOR * v_best * math.sqrt(rho / pd.RHO_SL)
        n = max(1, int(math.ceil(pd.H_AGL_DESIGN / 100.0 - 1e-9)))
        dz = pd.H_AGL_DESIGN / n
        t_desc = 0.0
        for i in range(n):
            rho_i, _t2, mu_i = pd.isa(pd.FIELD_ELEV_DESIGN + pd.H_AGL_DESIGN - (i + 0.5) * dz)
            vi = v_eas * math.sqrt(pd.RHO_SL / rho_i)
            cd0, k, _e, _p = pd.drag_polar(vi, rho_i, mu_i, S=S, gimbal=turret, masts=True, starlink=sl)
            cl = 2 * m * g0 / (rho_i * vi * vi * S)
            t_desc += dz / (vi * (cd0 + k * cl * cl) / cl)
        e_use = e_cl + best * t_st + hotel * t_desc / 3600.0
        return e_use * (1.0 + pd.RESERVE_FRAC)

    def empty(m, S, m_pack):
        s_ht, s_vt = pd._tail_areas(S)
        rows = [pd.WING_KG_M2 * S, pd.pod_mass(pd.pod_length(S)), pd.BOOM_TAIL_KG_M2 * (s_ht + 2 * s_vt),
                pd.motor_group_mass(m), m_pack, pd.STRUCT_PACK_FRAC * m_pack,
                pd.MAST_GIMBAL_N * pd.MAST_GIMBAL_MASS, pd.DOME_MAST_MASS, pd.AVIONICS_MASS - pd.RADIO_KG + kg, pd.HARNESS_MASS,
                pd.SERVO_MASS, pd.REC_FRAC * m, pd.CAT_SHOE_MASS,
                pd.HEATER_MASS - (0.0 if turret else E26_RO_TURRET_HEATERS_KG)]
        if sl:
            rows.append(pd.STARLINK_MASS + pd.STARLINK_MOUNT_MASS + pd.STARLINK_DCDC_MASS)
        if turret:
            rows.append(pd.GIMBAL_MASS)
        return sum(rows)

    m = 30.0
    for _ in range(400):
        S = m / pd.WS_DESIGN
        e_req = energy(m, S)
        m_new = empty(m, S, e_req / pd.PACK_WH_KG_USABLE)
        if abs(m_new - m) < 1e-7:
            m = m_new
            break
        m = 0.5 * m + 0.5 * m_new
    S = m / pd.WS_DESIGN
    return m, S, energy(m, S)


def _e26_ro_cg_shift_mac(drop_starlink=False):
    """CG shift (fraction of MAC, aft positive) when the turret row leaves the frozen weight statement:
    (M x - m_t x_t) / (M - m_t) against M x / M, rows read by name prefix from pd.MASS_ITEMS."""
    pd = _pd()
    rows = [r for r in pd.MASS_ITEMS if not (drop_starlink and r[0].startswith("Starlink"))]
    m = sum(r[1] for r in rows)
    x = sum(r[1] * r[2] for r in rows) / m
    t = next(r for r in rows if r[0].startswith("gimbal"))
    x_new = (m * x - t[1] * t[2]) / (m - t[1])
    return (x_new - x) / pd.MAC


def _e26_ro_rows_a(masts=True):
    """pd.MASS_ITEMS as the Tier A airframe fits them without the turret: no gimbal, no Starlink, Tier A's radio in the
    avionics row in place of the baseline tier's, env's two turret heaters out of the heater row, masts aboard or off."""
    pd = _pd()
    d = E26_RO_RADIO["A"][0] - pd.RADIO_KG
    out = []
    for r in pd.MASS_ITEMS:
        if r[0].startswith("gimbal") or r[0].startswith("Starlink"):
            continue
        if not masts and (r[0].startswith("mast gimbals") or r[0].startswith("dorsal dome")):
            continue
        dm = d if r[0].startswith("avionics") else (-E26_RO_TURRET_HEATERS_KG if r[0].startswith("heaters") else 0.0)
        out.append((r[0], r[1] + dm, r[2]))
    return out


def _e26_ro_sm_no_turret(drop_starlink=True):
    """Static margin on the most-aft fit (no Starlink, masts on) with the turret row removed and the pack
    where it is, neutral point from pd."""
    pd = _pd()
    return min(pd.neutral_point()[0] - c for c in _e26_ro_cg_fits(drop_starlink))


def _e26_ro_cg_fits(drop_starlink=True):
    """CG (fraction of MAC) of the Tier A weight statement without the turret, masts aboard and off."""
    pd = _pd()
    out = []
    for masts in (True, False):
        rows = _e26_ro_rows_a(masts)
        m = sum(r[1] for r in rows)
        out.append(((sum(r[1] * r[2] for r in rows) / m) - pd.X_MAC_LE) / pd.MAC)
    return out


def _e26_ro_ballast_kg():
    """Nose ballast (kg at pd.X_BALLAST) that restores the aft gate plus the design margin on the worst of
    the two no-Starlink fits (masts aboard, masts off): b = M (c - c_t) / (c_t - c_b), the CG moment balance."""
    pd = _pd()
    c_t = pd.neutral_point()[0] - (pd.SM_GATE + pd.SM_DESIGN_MARGIN)
    c_b = (pd.X_BALLAST - pd.X_MAC_LE) / pd.MAC
    worst = 0.0
    for masts in (True, False):
        rows = _e26_ro_rows_a(masts)
        m = sum(r[1] for r in rows)
        c = (sum(r[1] * r[2] for r in rows) / m - pd.X_MAC_LE) / pd.MAC
        worst = max(worst, m * (c - c_t) / (c_t - c_b))
    return worst


def _e26_ro_ke_corner_kj(tier):
    """Launch kinetic energy at the worst field for the converged relay-only aircraft: exit speed 1.2 Vs at
    the wing loading the launcher rule fixes, 0.5 m V^2."""
    pd = _pd()
    m, _S, _e = _e26_ro_size(tier)
    v = pd.CAT_EXIT_V_FACTOR * math.sqrt(2.0 * pd.WS_DESIGN * pd.G0 / (pd.RHO_LAUNCH_CORNER * pd.CLMAX_3D))
    return 0.5 * m * v * v / 1000.0



def _e26_ro_snowball():
    """Central difference of the converged mass on one kilogram of payload on the Tier B (1 W) relay-only
    aircraft: the same loop as _e26_ro_size with a kilogram added to the avionics row."""
    global E26_RO_RADIO
    base = E26_RO_RADIO["B1"]
    out = []
    try:
        for dk in (-0.5, 0.5):
            E26_RO_RADIO["B1"] = (base[0] + dk, base[1], base[2])
            out.append(_e26_ro_size("B1")[0])
    finally:
        E26_RO_RADIO["B1"] = base
    return (out[1] - out[0]) / 1.0



# ── revision 8 helpers: denial, wind, the antenna in the orbit, modes, the flight-test plan
def _e26_dr_sigma(t_s, wind_ms=1.5, tas_frac=0.02, hdg_deg=2.0):
    """Unaided dead-reckoning position 1-sigma: fcs's three ASSUMED velocity errors (wind change,
    TAS fraction, magnetometer heading) RSS'd at the live cruise TAS, times the time."""
    V = _e26_cruise()["V"]
    sv = math.sqrt(wind_ms ** 2 + (tas_frac * V) ** 2 + (V * math.radians(hdg_deg)) ** 2)
    return sv * t_s


def _e26_js_standoff_m(erp_w, tolerated_js_db, s_min_dbw=-158.5, g_rx_dbi=0.0, f_hz=1575.42e6):
    """Range at which a jammer's free-space J/S at the antenna equals the tolerated value:
    FSPL(d) = 10 log ERP + G - S_min - J/S, inverted for d (FSPL = 20 log d + 20 log f - 147.55)."""
    fspl = 10.0 * math.log10(erp_w) + g_rx_dbi - s_min_dbw - tolerated_js_db
    return 10.0 ** ((fspl - 20.0 * math.log10(f_hz) + 147.55) / 20.0)


def _e26_glide_ground_m(headwind_ms):
    """Ground distance the booked glide-down covers into a headwind: layer 1's t_desc at the
    glide's EAS converted to TAS at the mean density ratio of the descent."""
    p = _pd()
    sigma_mean = 0.5 * (p.SIGMA_CR + 1.0)
    v_tas = p.MISSION["V_desc"] / math.sqrt(sigma_mean)
    return max(0.0, p.MISSION["t_desc"] * (v_tas - headwind_ms))


def _e26_orbit_power_w(bank_deg):
    """Station pack power on a steady orbit at `bank_deg`: the cruise point re-evaluated at the
    load factor's mass (lift = n W), the way wind's p_pack(v, n) does it through layer 1's polar."""
    p = _pd()
    n = 1.0 / math.cos(math.radians(bank_deg))
    rho, T, mu = _isa(p.CRUISE_ALT)
    return p.power_required_level(p.MTOW * n, p.V_CRUISE_DESIGN, rho, mu)[0]


def _e26_weibull_below(w, mean_ms, k=2.0):
    """P(W < w) for a Weibull with the given mean and shape."""
    c = mean_ms / math.gamma(1.0 + 1.0 / k)
    return 1.0 - math.exp(-((w / c) ** k))


def _e26_dipole_loss_db(bank_deg, depression_deg, az_deg, shadow_db=3.0, sector_deg=60.0):
    """Half-wave dipole (axis = body z) loss against level flight for a user at a depression angle
    and azimuth, with the aircraft banked; an ASSUMED shadow in the high-wing sector (relay 3.9)."""
    def g(ct):
        th = math.acos(max(-1.0, min(1.0, ct)))
        st = math.sin(th)
        return 0.0 if st < 1e-9 else (math.cos(0.5 * math.pi * math.cos(th)) / st) ** 2
    b, d, a = map(math.radians, (bank_deg, depression_deg, az_deg))
    uy, uz = math.cos(d) * math.sin(a), math.sin(d)
    loss = 10.0 * math.log10(g(uz) / g(-uy * math.sin(b) + uz * math.cos(b)))
    if bank_deg != 0.0 and abs(az_deg - (-90.0 if bank_deg > 0 else 90.0)) <= sector_deg / 2.0:
        loss += shadow_db
    return loss


def _e26_worst_dipole_loss_db(bank_deg, depression_deg, step_deg=5.0):
    return max(_e26_dipole_loss_db(bank_deg, depression_deg, i * step_deg - 180.0) for i in range(int(360 / step_deg)))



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
        citation_pages=["Fischer26E - Chapter PD.md §5"],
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
        citation_pages=["Fischer26E - Chapter SIG.md §2", "Fischer26E - Chapter PROP.md"],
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
        citation_pages=["Fischer26E - Chapter PD.md §1"],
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
        citation_pages=["Fischer26E - Chapter SD.md §8", "Fischer26E - Chapter REC.md"],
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
        citation_pages=["Fischer26E - Chapter PD.md §9"],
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
        citation_pages=["Fischer26E - Chapter PD.md §9"],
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
        citation_pages=["Fischer26E - Chapter PROP.md"],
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
        citation_pages=["Fischer26E - Chapter PD.md §2"],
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
        citation_pages=["Fischer26E - Chapter PD.md §2", "Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_ws_launcher(),
        expected=14.122, tolerance=0.01, unit="kg/m^2",
    ),
    Claim(
        id="E26_WS_LAUNCHER_VS_V1",
        category="Fischer 26E / sizing",
        title="The launcher rule allows 7.1% more wing loading than v1's build-page rule",
        claim="14.12 / 13.17 = 1.071: ops's 3.00 m stroke at 6 g peak more than pays for the "
              "hot-and-high corner's 23% thinner air",
        formula="W/S_launcher / W/S_build-page",
        source="both rules rebuilt here",
        citation_pages=["Fischer26E - Chapter PD.md §2"],
        calc=lambda: _e26_ws_launcher() / (0.5 * _isa(0.0)[0] * (_pd().CAT_EXIT_V_L1 / _pd().CAT_EXIT_V_FACTOR) ** 2
                                           * _pd().CLMAX_3D / G_STD),
        expected=1.0715, tolerance=0.002,
    ),
    Claim(
        id="E26_LAUNCH_CORNER_PEAK_G",
        category="Fischer 26E / sizing",
        title="The frozen aircraft launches at 5.89 g peak on the corrected rule; strokes agree",
        claim="On pd's 3.00 m CAT_STROKE the frozen 65.08 kg / 4.70 m^2 exits the 1,500 m ISA+35 "
              'corner at 17.55 m/s: kinematic mean 5.24 g, plus sin 10 deg rail elevation = 5.41 g '
              "load factor, x peak/mean 1.0878 = 5.89 g, under CAT_G_MAX 6.0; ops's RUN_CORNER "
              'publishes n_pk 5.887 on the same numbers. pd.CAT_STROKE (3.00 m) EQUALS ops.STROKE '
              '(3.00 m, re-derived by ops on this aircraft). The freeze-2 FINDING (rule omitted the '
              'rail-elevation term: 6.10 g; ops then chose 3.25 m) is CLOSED by CAT_A_MEAN_MAX_G',
        formula="n_peak = (V_exit^2 / (2 s g) + sin theta_rail) (peak/mean),  V_exit = 1.2 Vs(rho_corner)",
        source="kinematics on pd.CAT_STROKE; exit speed from this file's lift equation and ISA; "
               "rail elevation live (pd.CAT_RAIL_ELEV_DEG); NaN unless pd.CAT_STROKE equals ops's stroke",
        citation_pages=["Fischer26E - Chapter PD.md §2", "Fischer26E - Chapter OPS.md"],
        calc=lambda: ((_e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2
                       / (2.0 * _pd().CAT_STROKE * G_STD) + math.sin(math.radians(_pd().CAT_RAIL_ELEV_DEG)))
                      * _pd().CAT_PEAK_TO_MEAN
                      if abs(_pd().CAT_STROKE - 3.00) < 1e-9 else float("nan")),
        expected=5.8868, tolerance=0.0005, unit="g",
        snapshot_of="fischer26e_ops.STROKE (3.00 m), RUN_CORNER n_pk (5.887 g, rev 7)",
    ),
    Claim(
        id="E26_POD_LENGTH_RULE",
        category="Fischer 26E / sizing",
        title="Pod length follows the wing (pd.pod_length)",
        claim="L_pod = wing-root LE 1.285 m + root chord 0.885 m + 0.599 m aft of the TE = 2.754 m "
              "(v1 fixed 1.45 m, which left the recovery bay under the wing)",
        formula="L = X_LE_ROOT + 2 S / (sqrt(AR S) (1 + taper)) + POD_AFT_OF_TE",
        source="planform geometry here; stations live",
        citation_pages=["Fischer26E - Chapter PD.md §2", "Fischer26E - Chapter LOFT.md"],
        calc=lambda: (_pd().X_LE_ROOT + 2.0 * _pd().S_REF / (math.sqrt(_pd().AR * _pd().S_REF) * (1.0 + _pd().TAPER))
                      + _pd().POD_AFT_OF_TE),
        expected=2.7536, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_POD_ROW_CONVERGED",
        category="Fischer 26E / sizing",
        title="The pod row is loft's and lam's build plus the per-metre shell",
        claim="The rule's 2.754 m pod is 36 mm longer than the 2.719 m loft built POD_MASS_REF "
              "(5.096 kg) on; lam's 1.473 kg/m shell adds 0.053 kg: rebuilt 5.149 kg / pd's pod row"
              " = 1.000",
        formula="(POD_MASS_REF + POD_SHELL_KG_M (L_rule - POD_L_REF)) / row",
        source="pod rule rebuilt here; the reference build and the row live",
        citation_pages=["Fischer26E - Chapter PD.md §4", "Fischer26E - Chapter MASS.md"],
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
        claim="Sea-level WOT shaft power per kg: 1.40 x 1,791.7 W / 65.08 kg = 38.54 W/kg, within "
              "0.1% of prop's verified 1.25 x U11 at 58.20 kg (38.48): the motor grows with the "
              "mass it lifts (pass 1's fixed 1.25 diverged); the 0.01 rounding step is the residual",
        formula="f_frozen P_WOT,U11(rho_SL) / MTOW",
        source="WOT table's sea-level entry and the frozen factor live; MTOW summed here",
        citation_pages=["Fischer26E - Chapter PD.md §6", "Fischer26E - Chapter PROP.md"],
        calc=lambda: _pd().MOTOR_POWER_FACTOR * max(pw for _r, pw in _pd().SHAFT_WOT_TABLE
                                                    if _r == max(r for r, _p in _pd().SHAFT_WOT_TABLE))
        / _e26_mass_sum()[0],
        expected=38.54, tolerance=0.04, unit="W/kg",
    ),
    Claim(
        id="E26_MOTOR_FACTOR_ROUNDING",
        category="Fischer 26E / sizing",
        title="The frozen motor factor is the constant-power-loading factor rounded UP",
        claim="1.25 x 64.83 / 58.20 = 1.392 at the 1.575 h design fixed point, frozen at 1.40 (next"
              " 0.01 up; rev 6 froze 1.39 on 64.66 kg, rev 4 froze 1.36 on 62.90 kg, rev 3 froze 1.32 on 61.25 kg, rev 2 froze 1.34 on the 62.08 kg zero-margin"
              " point)",
        formula="MOTOR_POWER_FACTOR - f_ref m_fixed / m_ref in [0, 0.01)",
        source="pd section 8 rounding rule; fixed-point mass solved here (E26_FIXED_POINT_1P5H)",
        citation_pages=["Fischer26E - Chapter PD.md §6"],
        calc=lambda: _pd().MOTOR_POWER_FACTOR - _pd().MOTOR_FACTOR_REF * _e26_fixed_point() / _pd().MOTOR_FACTOR_REF_M,
        expected=0.0076, tolerance=0.0005,
    ),
    Claim(
        id="E26_WS_FROZEN",
        category="Fischer 26E / sizing",
        title="Frozen wing loading",
        claim='MTOW / S_REF = 13.85 kg/m^2 (135.8 N/m^2) on 65.08 kg and 4.70 m^2, under the 14.12 '
              'launcher bound',
        formula="W/S = MTOW / S_REF",
        source="pd MASS_ITEMS summed here / pd S_REF",
        citation_pages=["Fischer26E - Chapter PD.md §9", "Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_mass_sum()[0] / _pd().S_REF,
        expected=13.847, tolerance=0.02, unit="kg/m^2",
    ),
    Claim(
        id="E26_SREF_ROUNDING",
        category="Fischer 26E / sizing",
        title="Wing area is the fixed point rounded UP to 0.05 m^2",
        claim="S_REF 4.70 m^2 exceeds the 1.575 h design fixed point's 4.6844 m^2 (64.83 kg / "
              'WS_DESIGN 13.84 kg/m^2) by 0.016 m^2, less than one 0.05 step (rev 6: 0.028 m^2 on 64.66 kg; rev 5: 0.003 m^2 on '
              '62.90 kg; rev 3: 0.022 m^2 on 61.25 kg)',
        formula="S_REF - S_fixed in [0, 0.05)",
        source="pd section 8 rounding rule",
        citation_pages=["Fischer26E - Chapter PD.md §7"],
        calc=lambda: _pd().S_REF - _pd()._SIZED["m"] / (_e26_ws_launcher() * _pd().WS_ROUNDING_MARGIN),
        expected=0.01564, tolerance=0.0005, unit="m^2",
    ),
    Claim(
        id="E26_SPAN",
        category="Fischer 26E / sizing",
        title="Span",
        claim="b = 6.856 m from AR 10 on 4.70 m^2",
        formula="b = sqrt(AR S)",
        source="planform geometry",
        citation_pages=["Fischer26E - Chapter PD.md §2"],
        calc=lambda: math.sqrt(_pd().AR * _pd().S_REF),
        expected=6.856, tolerance=0.005, unit="m",
    ),
    Claim(
        id="E26_MAC",
        category="Fischer 26E / sizing",
        title="Mean aerodynamic chord",
        claim="MAC = 0.7048 m on a 0.55-taper trapezoid of 4.70 m^2",
        formula="c_r = 2S/(b(1+l));  MAC = (2/3) c_r (1+l+l^2)/(1+l)",
        source="trapezoidal-wing geometry",
        citation_pages=["Fischer26E - Chapter PD.md §2"],
        calc=lambda: (2.0 / 3.0) * (2 * _pd().S_REF / (math.sqrt(_pd().AR * _pd().S_REF) * (1 + _pd().TAPER)))
        * (1 + _pd().TAPER + _pd().TAPER ** 2) / (1 + _pd().TAPER),
        expected=0.7048, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_TAIL_VOLUME",
        category="Fischer 26E / sizing",
        title="Horizontal-tail volume coefficient",
        claim="Vh = 0.400 on the twin-boom tail (design 0.40)",
        formula="Vh = S_ht l_t / (S c)",
        source="Raymer table 6.4 target; geometry read live",
        citation_pages=["Fischer26E - Chapter PD.md §2"],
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
        citation_pages=["Fischer26E - Chapter PD.md §9"],
        calc=lambda: (2 * _pd().MTOW * G_STD / (_isa(_pd().CRUISE_ALT)[0] * _pd().V_CRUISE_DESIGN ** 2 * _pd().S_REF))
        / (_pd().CLMAX_3D / _pd().CRUISE_VS_MARGIN ** 2),
        expected=1.000, tolerance=0.004,
    ),
    Claim(
        id="E26_VS1_SL",
        category="Fischer 26E / sizing",
        title="Sea-level stall speed at MTOW",
        claim="V_S1 = 12.81 m/s EAS at 65.08 kg",
        formula="Vs = sqrt(2 m g / (rho0 S CLmax))",
        source="lift equation",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_stall(),
        expected=12.815, tolerance=0.02, unit="m/s",
    ),
    Claim(
        id="E26_VS_3700",
        category="Fischer 26E / sizing",
        title="Stall speed at the design altitude",
        claim="Vs = 15.42 m/s TAS at 3,700 m",
        formula="Vs = sqrt(2 m g / (rho S CLmax))",
        source="lift equation, ISA here",
        citation_pages=["Fischer26E - Chapter PD.md §9"],
        calc=lambda: _e26_stall(rho=_isa(_pd().CRUISE_ALT)[0]),
        expected=15.426, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_V_CRUISE_TAS",
        category="Fischer 26E / sizing",
        title="Derived cruise speed (R-PD-VC)",
        claim="V_cruise = 20.05 m/s TAS at 3,700 m = 1.3 Vs there (pd.V_CRUISE_DESIGN 20.05)",
        formula="V = 1.3 sqrt(2 m g / (rho S CLmax))",
        source="independent cruise point, this file",
        citation_pages=["Fischer26E - Chapter PD.md §9", "Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_cruise()["V"],
        expected=20.054, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_V_CRUISE_EAS",
        category="Fischer 26E / sizing",
        title="Cruise equivalent airspeed (layer 2's V_C)",
        claim="V_C = 16.65 m/s EAS, the speed the V-n diagram is built on",
        formula="V_EAS = V_TAS sqrt(sigma)",
        source="definition of EAS",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_speeds()["VC"],
        expected=16.659, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_F7E_V_INSIDE_STALL_MARGIN",
        category="Fischer 26E / sizing",
        title="R-PD-VC: the F.7E 16.4 m/s is 1.06 Vs at altitude",
        claim="The encyclopedia's 16.4 m/s at 3,700 m is 1.06 Vs of the 65.08 kg aircraft, inside "
              "the 1.3 Vs stall margin (v1: 1.08 Vs of 44.22 kg)",
        formula="16.4 / Vs(3,700 m, MTOW)",
        source="lift equation, ISA here",
        citation_pages=["Fischer26E - Chapter PD.md §9"],
        calc=lambda: _pd().V_CRUISE_L1 / _e26_stall(rho=_isa(_pd().CRUISE_ALT)[0]),
        expected=1.0631, tolerance=0.005,
    ),
    Claim(
        id="E26_F7E_V_IS_SEA_LEVEL_EAS",
        category="Fischer 26E / sizing",
        title="R-PD-VC: 16.4 m/s is a SEA-LEVEL 1.3 Vs class number (an EAS, not a TAS)",
        claim="16.4 m/s is 0.985 x 1.3 Vs at sea level on the 65.08 kg aircraft (v1: equal to 0.1% "
              "at 44.22 kg): the table quoted a cruise EAS as if it were the TAS at altitude",
        formula="16.4 / (1.3 Vs,SL)",
        source="lift equation",
        citation_pages=["Fischer26E - Chapter PD.md"],
        calc=lambda: _pd().V_CRUISE_L1 / (_pd().CRUISE_VS_MARGIN * _e26_stall()),
        expected=0.9850, tolerance=0.003,
    ),
    Claim(
        id="E26_PACK_CELL_COUNT",
        category="Fischer 26E / sizing",
        title="Pack cell count from the mission energy",
        claim='12S20P = 240 cells: E_req / DoD / cell Wh, rounded up to whole 12S strings (rev 4: '
              '12S19P, 228; rev 3: 12S18P, 216)',
        formula="P = ceil(E_req / 0.85 / (6.4 Ah x 3.6 V) / 12)",
        source="pd.MISSION E_req (live), cell announcement figures",
        citation_pages=["Fischer26E - Chapter PD.md §3"],
        calc=lambda: 12 * math.ceil(_pd()._SIZED["mission"]["E_req"] / _pd().DOD_USABLE
                                    / (_pd().BASELINE_CELL["Ah"] * _pd().BASELINE_CELL["V_nom"]) / 12),
        expected=240, tolerance=0.5, unit="cells",
    ),
    Claim(
        id="E26_PACK_E_USABLE",
        category="Fischer 26E / sizing",
        title="Pack usable energy",
        claim="4,700 Wh usable = 240 cells x 23.04 Wh x 0.85 DoD",
        formula="E = n Ah V_nom DoD",
        source="cell count x cell energy x usable fraction",
        citation_pages=["Fischer26E - Chapter PD.md §3", "Fischer26E - Chapter SYS.md"],
        calc=lambda: _pd().PACK["n"] * _pd().BASELINE_CELL["Ah"] * _pd().BASELINE_CELL["V_nom"] * _pd().DOD_USABLE,
        expected=4700.2, tolerance=5.0, unit="Wh",
    ),
    Claim(
        id="E26_PACK_MASS",
        category="Fischer 26E / sizing",
        title="Pack mass at install's 87% cell fraction",
        claim="17.13 kg = 240 x 62 g / 0.8689 (install's built module; v1 carried 0.82)",
        formula="m_pack = n m_cell / f_cell",
        source="pd pack model",
        citation_pages=["Fischer26E - Chapter PD.md §3"],
        calc=lambda: _pd().PACK["n"] * _pd().BASELINE_CELL["mass"] / _pd().PACK_CELL_FRAC,
        expected=17.1251, tolerance=0.02, unit="kg",
    ),
    Claim(
        id="E26_PACK_WHKG_USABLE",
        category="Fischer 26E / sizing",
        title="Pack-level usable specific energy (Si-anode baseline)",
        claim="274.5 Wh/kg usable = 371.6 Wh/kg cell x 0.8689 x 0.85",
        formula="(Ah V / m) f_cell DoD",
        source="cell announcement figures",
        citation_pages=["Fischer26E - Chapter PD.md §3"],
        calc=lambda: _pd().BASELINE_CELL["Ah"] * _pd().BASELINE_CELL["V_nom"] / _pd().BASELINE_CELL["mass"]
        * _pd().PACK_CELL_FRAC * _pd().DOD_USABLE,
        expected=274.460, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_P45B_ENCYCLOPEDIA_FIGURE",
        category="Fischer 26E / sizing",
        title="The P45B at pack level reproduces the encyclopedia's 161.5 Wh/kg",
        claim="Molicel P45B: 16.2 Wh / 70 g x 0.82 x 0.85 = 161.3 Wh/kg usable (encyclopedia: 161.5) "
              "— at the table's own 82% cell fraction (pd.PACK_CELL_FRAC_TABLE), not the as-built 87%",
        formula="(Ah V / m) f_cell DoD",
        source="Molicel datasheet",
        citation_pages=["Fischer26E - Chapter PD.md §3"],
        calc=lambda: _pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"] / _pd().FALLBACK_CELL["mass"]
        * _pd().PACK_CELL_FRAC_TABLE * _pd().DOD_USABLE,
        expected=161.5, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_PACK_ONE_LAYER_BLOCK",
        category="Fischer 26E / sizing",
        title="The 12S20P pack fits the pod in ONE layer",
        claim="8 cells across on a 22.6 mm pitch inside mfg's 13 mm pack walls (183.6 mm clear on "
              "loft's 265.4 mm d_eq): 30 rows = 678 mm long, 0.45 of the 1,515 mm bay (v1's 288 "
              "cells needed two layers of a 798 mm bay)",
        formula="L = ceil(n / cols) pitch, cols = floor((0.88 d_eq - 2 x 12 mm - 2 wall) / pitch)",
        source="pd volume closure rebuilt; wall allowance and d_eq live",
        citation_pages=["Fischer26E - Chapter PD.md §4", "Fischer26E - Chapter LOFT.md"],
        calc=lambda: math.ceil(_pd().PACK["n"] / int((_pd().D_POD_EQ * 0.88 - 0.024 - 2 * _pd().PACK_WALL_ALLOW)
                                                     // (_pd().CELL_D + 0.0015)))
        * (_pd().CELL_D + 0.0015),
        expected=0.6780, tolerance=0.001, unit="m",
    ),
    Claim(
        id="E26_P45B_AS_BUILT",
        category="Fischer 26E / sizing",
        title="The P45B in install's built module",
        claim="16.2 Wh / 70 g x 0.8689 x 0.85 = 170.9 Wh/kg usable: install's lighter module "
              "overhead lifts the fallback 6% above the encyclopedia's 161.5, and the design "
              "mission closes on it only at 2.1x the baseline mass (E26_P45B_1P5H_OVER_2X)",
        formula="(Ah V / m) f_cell,built DoD",
        source="Molicel datasheet; install's cell fraction live",
        citation_pages=["Fischer26E - Chapter PD.md §3", "Fischer26E - Chapter INSTALL.md"],
        calc=lambda: _pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"] / _pd().FALLBACK_CELL["mass"]
        * _pd().PACK_CELL_FRAC * _pd().DOD_USABLE,
        expected=170.93, tolerance=0.5, unit="Wh/kg",
    ),
    Claim(
        id="E26_PAYLOAD_SET",
        category="Fischer 26E / sizing",
        title="The canonical payload set",
        claim="6.57 kg: N6 cooled gimbal 3.974 + Starlink 1.10 + 2 mast gimbals 1.20 + dome 0.30 "
              "(v1's 3.00 kg turret class gave 5.60)",
        formula="sum of the spec-card items",
        source="pd payload definitions",
        citation_pages=["Fischer26E - Chapter PD.md §1"],
        calc=lambda: _pd().GIMBAL_MASS + _pd().STARLINK_MASS + _pd().MAST_GIMBAL_N * _pd().MAST_GIMBAL_MASS
        + _pd().DOME_MAST_MASS,
        expected=6.574, tolerance=0.01, unit="kg",
    ),
    Claim(
        id="E26_FALLBACK_STATION_HOURS",
        category="Fischer 26E / sizing",
        title="R-PD-CELL: the P45B in the same bay gives 22 minutes",
        claim='A 12S16P P45B pack at the same mass holds 0.34 h on station against the 1.5 h '
              'requirement (pd.T_ONSTATION_FALLBACK 0.340): the 1.99 kWh climb eats most of it',
        formula="t = (E_fb/1.1 - E_climb - E_desc) / P_cruise",
        source="energy balance here; fallback pack and climb energy read live",
        citation_pages=["Fischer26E - Chapter PD.md §3"],
        calc=lambda: _e26_station_hours(_pd().MISSION["E_climb"], _e26_cruise()["P_el"],
                                        E_usable=_pd().PACK_FALLBACK["E_usable"]),
        expected=0.3403, tolerance=0.02, unit="h",
    ),

    Claim(
        id="E26_ONSTATION_L1",
        category="Fischer 26E / sizing",
        title="The frozen aircraft holds the 1.575 h design point on layer 1's chain",
        claim='(4,700 Wh / 1.1 - 1,998 Wh climb - 94 Wh glide-down) / 1,368 W = 1.5946 h: the pack '
              'holds the 1.575 h design point it is sized for (pd.T_ONSTATION_DESIGN, the requirement'
              ' x 1.05) with 0.020 h (71 s) to spare, and beats the 1.5 h requirement '
              '(pd.T_ONSTATION_REQ, clear air, ISA day) by 0.095 h (5.7 min), with relay transmit '
              'continuous and the identification set in the 183 W hotel (the Tier B8 radio at 43 W '
              'DC) and the glide-down flown on the polar at V_Cmax (rev 6). pd.T_ONSTATION_AVAIL '
              '1.5946 agrees. Rev 6: 1.5991 h on 65.00 kg. Rev 5: 1.6324 h on 12S19P at 155 W hotel and the 4 m/s glide-down; rev 3: 1.6021 h on 12S18P; rev 2 froze at zero margin: 1.5002 h, 1 s '
              'over the requirement',
        formula="t = (E_us/(1 + reserve) - E_climb - E_desc) / P_cruise",
        source="energy balance and cruise point here (cruise on prop's cited drive, A-48); layer 1's "
               "climb integrator (live)",
        citation_pages=["Fischer26E - Chapter PD.md §9"],
        calc=lambda: _e26_station_hours(_pd().MISSION["E_climb"], _e26_cruise()["P_el"]),
        expected=1.5946, tolerance=0.005, unit="h",
    ),

    # ───────────────────────────────────────── propulsion
    Claim(
        id="E26_CRUISE_DRAG",
        category="Fischer 26E / propulsion",
        title="Cruise drag — the thrust prop's BEMT trims to",
        claim="D = 42.26 N at 20.05 m/s TAS, 3,700 m, 65.08 kg",
        formula="D = q S (CD0 + k CL^2)",
        source="layer-1 polar at the independent cruise point",
        citation_pages=["Fischer26E - Chapter PD.md §8", "Fischer26E - Chapter PROP.md"],
        calc=lambda: _e26_cruise()["D"],
        expected=42.259, tolerance=0.15, unit="N",
    ),
    Claim(
        id="E26_CRUISE_LD",
        category="Fischer 26E / propulsion",
        title="Cruise lift-to-drag",
        claim="L/D = 15.10 at the cruise point (pd.LD_CRUISE 15.10)",
        formula="CL / (CD0 + k CL^2)",
        source="layer-1 polar",
        citation_pages=["Fischer26E - Chapter PD.md §9"],
        calc=lambda: _e26_cruise()["LD"],
        expected=15.102, tolerance=0.05,
    ),
    Claim(
        id="E26_LD_MAX",
        category="Fischer 26E / propulsion",
        title="Maximum L/D",
        claim="L/D max = 15.10 at its CL; the 1.3 Vs cap (CL 0.799) flies within 0.1% of it",
        formula="(L/D)max = 1 / (2 sqrt(CD0 k))",
        source="parabolic polar",
        citation_pages=["Fischer26E - Chapter PD.md §5", "Fischer26E - Chapter FCS.md"],
        calc=lambda: 1.0 / (2.0 * math.sqrt(_e26_cruise()["cd0"] * _e26_cruise()["k"])),
        expected=15.103, tolerance=0.04,
    ),
    Claim(
        id="E26_MAST_DRAG_SHARE",
        category="Fischer 26E / propulsion",
        title="The mast gimbals are a fifth of CD0",
        claim="Two mast gimbals with six bare 12 mm masts are 20% of the cruise CD0 (R-PD-MAST; 25%"
              " on v1's smaller wing: the masts do not scale with S)",
        formula="dCD = 2 (0.25 pi r_pod^2 + 1.0 x 3 L d) / S ; / CD0",
        source="Hoerner cylinder Cd 1.0; pod Cd 0.25 (ASSUMED in layer 1)",
        citation_pages=["Fischer26E - Chapter PD.md §5", "Fischer26E - Chapter ISR.md"],
        calc=lambda: _pd().MAST_GIMBAL_N * (_pd().CD_MAST_POD * math.pi * (_pd().MAST_GIMBAL_D / 2) ** 2
                                            + _pd().CD_MAST * 3 * _pd().MAST_L * _pd().MAST_D)
        / _pd().S_REF / _e26_cruise()["cd0"],
        expected=0.1922, tolerance=0.004,
    ),
    Claim(
        id="E26_CRUISE_POWER_L1",
        category="Fischer 26E / propulsion",
        title="Cruise electrical power (layer-1 chain)",
        claim='1,368 W at the pack: 1,076 W shaft / (0.927 motor x 0.980 ESC) = 1,184 W propulsive + '
              '183 W hotel, Tier B8 radio and identification set included (pd.P_CRUISE_W 1,366). Rev '
              "3 (A-48): cruise flies prop's cited drive; rev 2's U11 motor model gave 1,328 W",
        formula="P = D V / (eta_prop eta_motor eta_ESC) + hotel",
        source="independent cruise point; prop's cited drive efficiencies (pd.ETA_M_CRUISE_CITED, "
               "pd.ETA_ESC_CRUISE_CITED) as inputs",
        citation_pages=["Fischer26E - Chapter PD.md §8", "Fischer26E - Chapter PD.md §9"],
        calc=lambda: _e26_cruise()["P_el"],
        expected=1367.7, tolerance=3.0, unit="W",
    ),
    Claim(
        id="E26_MOTOR_ETA_CRUISE_L1",
        category="Fischer 26E / propulsion",
        title="U11 motor-model efficiency at the cruise point (now layer 1's climb model)",
        claim="eta_motor = 0.884 at 60.9 A on the U11-class KV/Rm/I0 constants at the cruise shaft "
              "power, 0.9 A over the 60 A torque limit. That model is now layer 1's CLIMB model "
              "only: since rev 3 cruise flies the cited 0.924 x 0.980 drive (A-48). On the U11 "
              "figure cruise would draw 1,379 W, 65 W above the cited drive",
        formula="eta = P / ((omega kt + I Rm) I)",
        source="KV/Rm/I0 model, this file (returned beside the cited-drive P_el)",
        citation_pages=["Fischer26E - Chapter PD.md §8"],
        calc=lambda: _e26_cruise()["eta_m"],
        expected=0.8821, tolerance=0.003,
    ),
    Claim(
        id="E26_MOTOR_TORQUE_LIMIT",
        category="Fischer 26E / propulsion",
        title="A 60 A rating is a torque limit",
        claim="60 A x kt = 4.77 N m on KV 120 (prop: 'a 60 A rating is a torque limit (4.77 Nm)')",
        formula="T = I 60/(2 pi KV)",
        source="brushless DC: kt = 1/Kv in SI",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: _pd().MOTOR_I_MAX * 60.0 / (2 * math.pi * _pd().MOTOR_KV),
        expected=4.775, tolerance=0.01, unit="N m",
    ),
    Claim(
        id="E26_PROP_ADVANCE_RATIO",
        category="Fischer 26E / propulsion",
        title="Cruise advance ratio of the adopted 32x25.6 prop",
        claim="J = 0.583 at 2,539 rpm and 20.05 m/s on the 32 in prop, below the 0.8 pitch ratio, "
              "so the blade is loaded (prop publishes J 0.583)",
        formula="J = V / (n D)",
        source="prop's equilibrium rpm (quoted) on the live cruise speed",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: _e26_cruise()["V"] / (2538.8153 / 60.0 * 32 * 0.0254),
        expected=0.5831, tolerance=0.003,
        snapshot_of="fischer26e_prop.RPM_CRUISE (2,538.82 rpm, rev 7), fischer26e_prop.PROP_D (32 in)",
    ),
    Claim(
        id="E26_PROP_ETA_BEMT",
        category="Fischer 26E / propulsion",
        title="BEMT cruise efficiency from shaft power and live drag",
        claim="eta_prop = 0.788 from prop's 1,075.7 W shaft on the live 42.24 N x 20.05 m/s. The rev "
              "4 FINDING (pd.ETA_PROP_CRUISE cited 0.7952, 0.7% above prop's own 0.7899) is CLOSED in"
              " rev 6: pd now cites 0.7878, prop publishes 0.7878, and layer 1's cruise shaft power "
              "is the same 1,075 W as prop's",
        formula="eta = D V / P_shaft",
        source="prop's shaft power at cruise (quoted); drag and speed live",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: _e26_cruise()["D"] * _e26_cruise()["V"] / 1075.6943,
        expected=0.7878, tolerance=0.005,
        snapshot_of="fischer26e_prop.P_SHAFT_CRUISE_W (1,075.69 W, rev 7)",
    ),
    Claim(
        id="E26_PROP_FROUDE_BOUND",
        category="Fischer 26E / propulsion",
        title="BEMT efficiency is below the Froude ideal",
        claim="The ideal (actuator-disc) efficiency at the cruise disc loading of the 32 in prop is"
              " 0.904; the BEMT 0.790 is 87% of it",
        formula="eta_i = 2 / (1 + sqrt(1 + T/(q A)))",
        source="Froude momentum theory; 32 in disc quoted from prop",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: 2.0 / (1.0 + math.sqrt(1.0 + _e26_cruise()["D"] / (_e26_cruise()["q"] * math.pi
                                                                        * (32 * 0.0254 / 2) ** 2))),
        expected=0.9024, tolerance=0.004,
        snapshot_of="fischer26e_prop.PROP_D (32 in adopted)",
    ),
    Claim(
        id="E26_PROP_ELECTRIC_CHAIN",
        category="Fischer 26E / propulsion",
        title="Cruise electrical power through prop's efficiencies",
        claim='1,368 W = 1,075.7 W shaft / (0.927 motor x 0.980 ESC) + 183.5 W hotel (prop publishes '
              '1,367.7 W). Since rev 3 layer 1 flies the cited drive (A-48); on its own shaft power, '
              "pd's cited 0.7878 eta_prop and the cited motor it lands 0.00 W from it (rev 4: 4.5 W "
              'below; rev 3: 0.2 W above; rev 2: 62 W above, on the U11 model)',
        formula="P_el = P_sh / (eta_m eta_esc) + hotel",
        source="prop's motor and ESC efficiencies (quoted); hotel live",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: 1075.6943 / (0.9267699 * 0.9801117) + _pd().HOTEL_W,
        expected=1367.73, tolerance=1.0, unit="W",
        snapshot_of="fischer26e_prop.P_SHAFT_CRUISE_W, ETA_MOTOR_CRUISE, ETA_ESC_CRUISE (rev 7)",
    ),
    Claim(
        id="E26_PROP_TIP_SPEED",
        category="Fischer 26E / propulsion",
        title="Helical tip speed and Mach at cruise",
        claim="Helical tip speed 109.9 m/s = sqrt((pi D n)^2 + V^2) on the 32 in prop at 2,538 rpm;"
              " tip Mach 0.337 (prop publishes 0.337)",
        formula="M_tip = sqrt((pi D n)^2 + V^2) / sqrt(gamma R T)",
        source="kinematics; rpm quoted from prop",
        citation_pages=["Fischer26E - Chapter PROP.md", "Fischer26E - Chapter SIG.md §3"],
        calc=lambda: math.hypot(math.pi * 32 * 0.0254 * 2538.8153 / 60.0, _e26_cruise()["V"])
        / _speed_of_sound(_isa(_pd().CRUISE_ALT)[1]),
        expected=0.3371, tolerance=0.002,
        snapshot_of="fischer26e_prop.RPM_CRUISE (2,538.82 rpm, rev 7), PROP_D (32 in)",
    ),
    Claim(
        id="E26_PROP_BPF",
        category="Fischer 26E / propulsion",
        title="Blade-passing frequency at cruise",
        claim='BPF = 84.6 Hz for 2 blades at 2,538 rpm (sig.BPF_HZ 84.63); rotational tip speed 108.0'
              ' m/s',
        formula="BPF = B n",
        source="kinematics; rpm quoted from prop",
        citation_pages=["Fischer26E - Chapter SIG.md §3"],
        calc=lambda: 2 * 2538.8153 / 60.0,
        expected=84.627, tolerance=0.05, unit="Hz",
        snapshot_of="fischer26e_prop.RPM_CRUISE (2,538.82 rpm, rev 7), also sig.BPF_HZ",
    ),
    Claim(
        id="E26_PROP_STATIC_FOM",
        category="Fischer 26E / propulsion",
        title="Static figure of merit as a power ratio",
        claim="FoM = C_T^1.5 / (C_P sqrt(pi/2)) = 0.666 from prop's static C_T 0.1143 and C_P 0.0463,"
              " equal to prop's thrust-ratio FoM 0.763 raised to 1.5",
        formula="FoM = CT^1.5 / (CP sqrt(pi/2))  (n, D coefficients)",
        source="momentum theory; prop's static coefficients (quoted)",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: 0.1142386 ** 1.5 / (0.04625661 * math.sqrt(math.pi / 2)),
        expected=0.6660, tolerance=0.004,
        snapshot_of="fischer26e_prop.STATIC_SL CT/CP, FOM_STATIC_BEMT (rev 6)",
    ),
    Claim(
        id="E26_PROP_STATIC_TW",
        category="Fischer 26E / propulsion",
        title="Static thrust-to-weight",
        claim="160.8 N static at sea level (32 in, 1.40x motor) is T/W 0.252 at 65.08 kg",
        formula="T / (m g)",
        source="prop's BEMT static thrust (quoted), MTOW live",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: 160.8418 / (_pd().MTOW * G_STD),
        expected=0.2520, tolerance=0.002,
        snapshot_of="fischer26e_prop.T_STATIC_SL_N (160.84 N, rev 7)",
    ),
    Claim(
        id="E26_PROP_ONSTATION_FULL_CHAIN",
        category="Fischer 26E / propulsion",
        title="On-station time on prop's full chain (the mass FINDING is closed)",
        claim="1.593 h on prop's own chain (BEMT climb 2,000 Wh, cruise 1,367.7 W with its 1.40x "
              'motor at eta 0.927 and ESC 0.980, 183 W hotel, polar glide-down) against the 1.5 h '
              "requirement (met by 0.093 h) and the 1.575 h design point (met by 0.018 h); layer 1's "
              'chain holds 1.595 h (E26_PROP_ETA_BEMT). The rev-2 FINDING against fischer26e_mass '
              "(its full chain kept layer 1's U11 motor and understated prop's chain by about 0.07 h)"
              " is CLOSED in rev 3: mass flies prop's motor/ESC losses and rejects the U11 chain "
              '(A-48)',
        formula="t = (E_us/1.1 - E_climb,BEMT - E_desc) / P_el,BEMT",
        source="energy balance here; prop's climb energy and cruise power (quoted)",
        citation_pages=["Fischer26E - Chapter PROP.md"],
        calc=lambda: _e26_station_hours(2000.2564, 1367.7344),
        expected=1.5927, tolerance=0.01, unit="h",
        snapshot_of="fischer26e_prop.E_CLIMB_BEMT_WH (2,000.3 Wh), P_EL_CRUISE_W (1,367.7 W), rev 7",
    ),

    # ───────────────────────────────────────── loads
    Claim(
        id="E26_V_CMAX",
        category="Fischer 26E / loads",
        title="Maximum operating speed",
        claim="V_Cmax = 1.30 V_C = 21.64 m/s EAS",
        formula="V_Cmax = 1.3 V_C",
        source="layer 2 decision (ASSUMED factor)",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_speeds()["VCmax"],
        expected=21.657, tolerance=0.04, unit="m/s",
    ),
    Claim(
        id="E26_V_D",
        category="Fischer 26E / loads",
        title="Design dive speed",
        claim="V_D = V_Cmax / 0.9 = 24.05 m/s EAS",
        formula="V_D = V_Cmax / 0.9",
        source="USAR.335(b) minimum",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_speeds()["VD"],
        expected=24.063, tolerance=0.04, unit="m/s",
    ),
    Claim(
        id="E26_V_A",
        category="Fischer 26E / loads",
        title="Manoeuvre speed exceeds cruise",
        claim="V_A = V_S1 sqrt(3.8) = 24.97 m/s EAS, above V_D itself",
        formula="V_A = Vs sqrt(n_man)",
        source="V-n construction",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_speeds()["VA"],
        expected=24.981, tolerance=0.04, unit="m/s",
    ),
    Claim(
        id="E26_AERO_LIMIT_AT_VC",
        category="Fischer 26E / loads",
        title="The wing can pull only 1.69 g at V_C",
        claim="n_max at V_C = (V_C / V_S1)^2 = 1.69 g",
        formula="n = (V/Vs)^2",
        source="lift limit",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: (_e26_speeds()["VC"] / _e26_speeds()["VS1"]) ** 2,
        expected=1.690, tolerance=0.01, unit="g",
    ),
    Claim(
        id="E26_GUST_MASS_RATIO",
        category="Fischer 26E / loads",
        title="Gust mass ratio and alleviation factor",
        claim="mu_g = 6.70 so K_g = 0.491 (sd publishes the same)",
        formula="mu = 2 (W/S) / (rho0 c a g)",
        source="Pratt-Walker, CS-VLA 341",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_gust(1.0, 1.0)[3],
        expected=6.705, tolerance=0.03,
    ),
    Claim(
        id="E26_GUST_N_VCMAX",
        category="Fischer 26E / loads",
        title="Limit load factor: gust at V_Cmax governs",
        claim="n = +4.52 g from a 15.24 m/s gust at V_Cmax, above the 3.8 g manoeuvre floor "
              "(sd.N_LIMIT_POS 4.52)",
        formula="n = 1 + rho0 V a K_g U_de / (2 W/S)",
        source="Pratt-Walker, CS-VLA 341",
        citation_pages=["Fischer26E - Chapter SD.md §1", "all layer-3 pages"],
        calc=lambda: _e26_gust(_e26_speeds()["VCmax"], _sd().UDE_VC)[0],
        expected=4.500, tolerance=0.03, unit="g",
    ),
    Claim(
        id="E26_GUST_N_VC",
        category="Fischer 26E / loads",
        title="Gust at V_C",
        claim="n = +3.71 g at V_C",
        formula="Pratt-Walker",
        source="CS-VLA 341",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_gust(_e26_speeds()["VC"], _sd().UDE_VC)[0],
        expected=3.693, tolerance=0.02, unit="g",
    ),
    Claim(
        id="E26_GUST_N_VD",
        category="Fischer 26E / loads",
        title="Gust at V_D (half gust)",
        claim="n = +2.96 g at V_D on 7.62 m/s",
        formula="Pratt-Walker",
        source="CS-VLA 341",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: _e26_gust(_e26_speeds()["VD"], _sd().UDE_VD)[0],
        expected=2.945, tolerance=0.02, unit="g",
    ),
    Claim(
        id="E26_N_NEG_ATTAINABLE",
        category="Fischer 26E / loads",
        title="Negative limit is what the wing can pull",
        claim="n_neg = -2.28 g: the gust asks -2.53, the inverted wing (0.8 CLmax) delivers -2.28 "
              "(a ratio of speeds, so it does not move with mass)",
        formula="n = -(V_Cmax / Vs,neg)^2",
        source="V-n construction",
        citation_pages=["Fischer26E - Chapter SD.md §1"],
        calc=lambda: -(_e26_speeds()["VCmax"] / _e26_stall(cl=0.8 * _pd().CLMAX_3D)) ** 2,
        expected=-2.285, tolerance=0.02, unit="g",
    ),
    Claim(
        id="E26_ROOT_SHEAR_LIMIT",
        category="Fischer 26E / loads",
        title="Root shear at limit, closed form",
        claim='1,053 N per semi-span at +4.50 g, wing relief (16.07 kg) and mast gimbal included (sd '
              'publishes 1,053.2 N)',
        formula="V = n g (m - m_wing)/2 - n g m_mast",
        source="free-body on the semi-span",
        citation_pages=["Fischer26E - Chapter SD.md §2"],
        calc=lambda: _e26_schrenk_root()[0],
        expected=1054.9, tolerance=4.0, unit="N",
    ),
    Claim(
        id="E26_ROOT_MOMENT_SCHRENK",
        category="Fischer 26E / loads",
        title="Root bending moment: closed-form Schrenk vs layer 2's 201-station integration",
        claim="The closed-form Schrenk centroid gives a root moment within 1% of layer 2's "
              "discrete integration (ratio 0.991)",
        formula="M = n g (m - m_w)/2 (y_trap + y_ell)/2 - n g m_mast y_mast",
        source="Schrenk (NACA TM 948), centroids closed form",
        citation_pages=["Fischer26E - Chapter SD.md §2"],
        calc=lambda: _e26_schrenk_root()[1] / _sd().spanwise_loads(_sd().N_LIMIT_POS)[3][0],
        expected=0.991, tolerance=0.004,
    ),
    Claim(
        id="E26_ROOT_MOMENT_LIMIT",
        category="Fischer 26E / loads",
        title="Root bending moment at limit",
        claim='layer 2 publishes 1,580.3 N m at limit; the closed form gives 1,565.9 N m (0.9% below '
              'the 201-station integration)',
        formula="Schrenk centroid, closed form",
        source="this file",
        citation_pages=["Fischer26E - Chapter SD.md §2"],
        calc=lambda: _e26_schrenk_root()[1],
        expected=1580.3, tolerance=16.0, unit="N m",
    ),
    Claim(
        id="E26_CAP_STRESS_ULT",
        category="Fischer 26E / loads",
        title="Cap stress at ultimate (stiffness-driven cap)",
        claim="192 MPa at ultimate on the 113.7 mm^2 stiffness-driven cap, against 340 MPa: MS "
              "+0.77",
        formula="sigma = M_ult / (A_cap h)",
        source="two-cap beam; closed-form moment, cap area from sd.spar_size()",
        citation_pages=["Fischer26E - Chapter SD.md §3", "Fischer26E - Chapter FLUTTER.md"],
        calc=lambda: _e26_schrenk_root(n=_e26_n_limit() * _sd().SF_ULT)[1]
        / (_e26_spar()["A_cap"] * 0.86 * _pd().TC_WING * _pd().C_ROOT) / 1e6,
        expected=192.0, tolerance=3.0, unit="MPa",
    ),
    Claim(
        id="E26_PACK_CRASH_LOAD",
        category="Fischer 26E / loads",
        title="Pack retention: the largest load in the aircraft",
        claim="9 g forward on the 17.13 kg pack x 1.5 = 2.27 kN ultimate",
        formula="F = 9 g m_pack 1.5",
        source="USAR.561(b) emergency landing",
        citation_pages=["Fischer26E - Chapter SD.md §4", "Fischer26E - Chapter INSTALL.md"],
        calc=lambda: _sd().N_CRASH_FWD * G_STD * _pd().PACK["m_pack"] * _sd().SF_ULT / 1000.0,
        expected=2.2672, tolerance=0.01, unit="kN",
    ),
    Claim(
        id="E26_SHOE_LOAD",
        category="Fischer 26E / loads",
        title="Catapult-shoe ultimate load on the corner peak",
        claim='5.89 g peak at the 1,500 m ISA+35 corner (exit 17.55 m/s on the 3.00 m stroke, plus '
              'sin 10 deg rail elevation, x peak/mean 1.0878) x 65.08 kg x g x 1.5 = 5.64 kN ultimate'
              ' (sd.P_SHOE_ULT 5.64 kN: rev 3 sizes the shoe on the corner peak, A-28; the sea-level '
              'mean 4.02 g would give 3.76 kN)',
        formula="F = n_peak g m 1.5, n_peak = (V_exit^2 / (2 s g) + sin theta_rail) (peak/mean)",
        source="rail kinematics on pd.CAT_STROKE at the corner density, this file's ISA and lift "
               "equation (v1 used the build page's 2.5 m rail; rev 2 the sea-level mean)",
        citation_pages=["Fischer26E - Chapter SD.md §4", "Fischer26E - Chapter INSTALL.md"],
        calc=lambda: ((_e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2
                       / (2.0 * _pd().CAT_STROKE * G_STD) + math.sin(math.radians(_pd().CAT_RAIL_ELEV_DEG)))
                      * _pd().CAT_PEAK_TO_MEAN * G_STD * _pd().MTOW * _sd().SF_ULT / 1000.0),
        expected=5.6355, tolerance=0.01, unit="kN",
    ),
    Claim(
        id="E26_PACK_LAUNCH_LOAD",
        category="Fischer 26E / loads",
        title="Every launch loads the pack retention",
        claim="5.89 g corner peak on the 17.13 kg pack = 989 N on the pack retention (sd); the sea-"
              "level launch on the 3.00 m stroke gives 640 N at its 4.02 g mean, every sortie",
        formula="F = n_peak g m_pack",
        source="rail kinematics on pd.CAT_STROKE at the hot-and-high corner, as E26_SHOE_LOAD",
        citation_pages=["Fischer26E - Chapter SD.md §4"],
        calc=lambda: ((_e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2
                       / (2.0 * _pd().CAT_STROKE * G_STD) + math.sin(math.radians(_pd().CAT_RAIL_ELEV_DEG)))
                      * _pd().CAT_PEAK_TO_MEAN * G_STD * _pd().PACK["m_pack"]),
        expected=988.6, tolerance=3.0, unit="N",
    ),
    Claim(
        id="E26_TAIL_LOAD_ULT",
        category="Fischer 26E / loads",
        title="Horizontal-tail ultimate load",
        claim="805 N ultimate: gust + trim at V_Cmax, x1.5 (sd publishes 805 N)",
        formula="1.5 (q S_ht a_t (U/V) eta + (n-1) m g c 0.15 / l_t)",
        source="tail gust increment at V_Cmax",
        citation_pages=["Fischer26E - Chapter SD.md §4"],
        calc=lambda: _e26_tail_load_ult(),
        expected=805.12, tolerance=4.0, unit="N",
    ),
    Claim(
        id="E26_BOOM_F1_BARE",
        category="Fischer 26E / loads",
        title="Bare boom first bending (the 21.6 Hz flutter says is not the tail mode)",
        claim="50 mm x 1.25 mm carbon tube, 1.96 m cantilever: f1 = 20.9 Hz (sd publishes 20.9)",
        formula="f1 = (1.875^2 / 2 pi) sqrt(EI / (m' L^4))",
        source="Euler-Bernoulli cantilever; wall solved here for 400 MPa",
        citation_pages=["Fischer26E - Chapter SD.md §4", "Fischer26E - Chapter FLUTTER.md"],
        calc=lambda: _e26_boom()["f1"],
        expected=20.90, tolerance=0.3, unit="Hz",
    ),

    # ───────────────────────────────────────── aeroelasticity
    Claim(
        id="E26_FLUTTER_TAIL_MARGIN",
        category="Fischer 26E / aeroelasticity",
        title="Tail-on-booms flutter clears 1.2 V_D by a factor of 1.91",
        claim="55.09 m/s EAS against 1.2 V_D = 28.86 m/s: met by 91% on lam's CLT boom shear modulus "
              '(rev 4: 96%; rev 3: 102%; v1: 10.8% on an assumed 5 GPa)',
        formula="V_flutter / (1.2 V_D)",
        source="flutter's V_FLUT_TAIL (quoted); V_D live",
        citation_pages=["Fischer26E - Chapter FLUTTER.md"],
        calc=lambda: 55.085994 / (1.2 * _e26_speeds()["VD"]),
        expected=1.9088, tolerance=0.006,
        snapshot_of="fischer26e_flutter.V_FLUT_TAIL (55.09 m/s EAS, rev 6)",
    ),
    Claim(
        id="E26_FLUTTER_WING_MARGIN",
        category="Fischer 26E / aeroelasticity",
        title="The wing is nowhere near flutter",
        claim="Wing coalescence at 208 m/s EAS = 8.7 V_D",
        formula="V_flutter,wing / V_D",
        source="flutter's V_FLUT_WING (quoted); V_D live",
        citation_pages=["Fischer26E - Chapter FLUTTER.md"],
        calc=lambda: 208.4700 / _e26_speeds()["VD"],
        expected=8.669, tolerance=0.05,
        snapshot_of="fischer26e_flutter.V_FLUT_WING (208.5 m/s EAS, rev 6)",
    ),
    Claim(
        id="E26_TAIL_HEAVE_RAYLEIGH",
        category="Fischer 26E / aeroelasticity",
        title="Tail heave on the booms: single-DOF Rayleigh bound",
        claim='Half the 5.18 kg tail group on each boom tip, k = 3EI/L^3 of the 1.25 mm tube rebuilt '
              'here, gives 4.71 Hz; flutter publishes 5.04 Hz (ratio 1.070): the boom carrying the '
              "tail bends near 5 Hz, not at the bare tube's 21.6",
        formula="f = (1/2 pi) sqrt(k / (M_tip + 0.236 m' L))",
        source="Rayleigh, cantilever with tip mass; tail-group mass quoted from flutter",
        citation_pages=["Fischer26E - Chapter FLUTTER.md"],
        calc=lambda: 5.042262 / (math.sqrt(_e26_boom()["k_tip"]
                                           / (5.179109 / 2.0 + 0.2357 * _e26_boom()["m_per_l"] * _e26_boom()["L"]))
                                 / (2 * math.pi)),
        expected=1.0698, tolerance=0.012,
        snapshot_of="fischer26e_flutter.F_TAIL_HEAVE (5.042 Hz), M_TAIL_GROUP (5.179 kg), rev 6",
    ),
    Claim(
        id="E26_WING_F1_EULER_BERNOULLI",
        category="Fischer 26E / aeroelasticity",
        title="Wing first bending inside a uniform-beam Euler-Bernoulli band",
        claim="A uniform cantilever with layer 2's root-cap EI and flutter's 16.07 kg wing spread "
              'evenly gives 7.77 Hz, an upper bound for a tapered wing carrying a 0.6 kg mast gimbal;'
              " flutter's 6.79 Hz is 0.87 of it",
        formula="f1 = (1.875^2 / 2 pi) sqrt(E I_root / (m' L^4)),  m' = m_wing / b",
        source="Euler-Bernoulli; I_root from sd.spar_size(); wing mass quoted from flutter",
        citation_pages=["Fischer26E - Chapter FLUTTER.md", "Fischer26E - Chapter FCS.md"],
        calc=lambda: 6.791614 / ((1.875 ** 2 / (2 * math.pi))
                                 * math.sqrt(_sd().E_UD * _e26_spar()["I"]
                                             / (16.071881 / _pd().B_SPAN * (_pd().B_SPAN / 2) ** 4))),
        expected=0.8731, tolerance=0.012,
        snapshot_of="fischer26e_flutter.F1_BEND (6.792 Hz), M_WING_TOTAL (16.072 kg), rev 7",
    ),
    Claim(
        id="E26_TAIL_FLUTTER_G_REQ",
        category="Fischer 26E / aeroelasticity",
        title="Boom-tube shear modulus: 1.9x the requirement",
        claim="flutter closes 1.2 V_D at G >= 4.04 GPa and now carries lam's CLT 7.58 GPa: 1.87x "
              "(v1: 9% margin on an ASSUMED 5 GPa); R-LAM-10 still has to measure it",
        formula="G_assumed / G_required",
        source="flutter's G_TUBE and G_TUBE_CLOSE (quoted)",
        citation_pages=["Fischer26E - Chapter FLUTTER.md", "Fischer26E - Chapter LAM.md"],
        calc=lambda: 7.576568e9 / 4.043007e9,
        expected=1.8740, tolerance=0.005,
        snapshot_of="fischer26e_flutter.G_TUBE (7.577 GPa, lam.G_TUBE_LAM), G_TUBE_CLOSE (4.043 GPa, rev 6)",
    ),

    # ───────────────────────────────────────── stability
    Claim(
        id="E26_DOWNWASH_GRADIENT",
        category="Fischer 26E / stability",
        title="Handbook downwash gradient",
        claim="d eps/d alpha = 2 a_w/(pi AR) = 0.305",
        formula="d eps/d alpha = 2 a_w / (pi AR)",
        source="lifting-line handbook",
        citation_pages=["Fischer26E - Chapter PD.md §6", "Fischer26E - Chapter SD.md §5"],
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
        citation_pages=["Fischer26E - Chapter PD.md §6"],
        calc=lambda: _e26_lift_slope(),
        expected=4.784, tolerance=0.005, unit="1/rad",
    ),
    Claim(
        id="E26_NEUTRAL_POINT",
        category="Fischer 26E / stability",
        title="Stick-fixed neutral point",
        claim="x_np = 42.80% MAC (sd publishes 42.80%)",
        formula="x_np = 0.25 - pod + eta Vh (a_t/a_w)(1 - d eps/d alpha)",
        source="handbook, rebuilt here",
        citation_pages=["Fischer26E - Chapter PD.md §6", "Fischer26E - Chapter MASS.md §4"],
        calc=lambda: _e26_neutral_point(),
        expected=0.42799, tolerance=0.001, unit="MAC",
    ),
    Claim(
        id="E26_CG_FULL_SET",
        category="Fischer 26E / stability",
        title="Full-set CG",
        claim='25.16% MAC on the full payload set, pack at pd.X_PACK_C 0.565 m and wing root at 1.270'
              " m (R-PD-CG; rev 3 carries the recovery row at loft's canopy/airbag split, A-51)",
        formula="x_cg = sum(m x) / sum(m)",
        source="pd MASS_ITEMS summed here",
        citation_pages=["Fischer26E - Chapter MASS.md §4"],
        calc=lambda: (_e26_mass_sum()[1] - _pd().X_MAC_LE) / _pd().MAC,
        expected=0.25191, tolerance=0.001, unit="MAC",
    ),
    Claim(
        id="E26_STATIC_MARGIN_AFT",
        category="Fischer 26E / stability",
        title="Aft static margin on the most-aft fit",
        claim="7.10% MAC on the salvage-gimbal, no-Starlink, masts-off fit against a 5% gate: the "
              "gate plus pd's 2% design margin, solved by the wing and pack stations",
        formula="SM = x_np - max(x_cg over six fits)",
        source="weight and balance summed here, neutral point rebuilt here",
        citation_pages=["Fischer26E - Chapter MASS.md §4"],
        calc=lambda: _e26_neutral_point() - _e26_cg_aft(),
        expected=0.07097, tolerance=0.0015, unit="MAC",
    ),
    Claim(
        id="E26_CAP_CRUISE",
        category="Fischer 26E / stability",
        title="Control anticipation parameter inside Level 1",
        claim="CAP = w_sp^2 / (n/alpha) = 1.89, inside the 0.28-3.6 Level 1 band (v1: 4.48, above "
              "it): the heavier, longer aircraft is slower in pitch",
        formula="CAP = w_sp^2 / (CL_alpha q S / (m g))",
        source="MIL-F-8785C; dyn's w_sp and CL_alpha (quoted), q and m live",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: 3.473791 ** 2 / (5.095182 * _e26_cruise()["q"] * _pd().S_REF / (_pd().MTOW * G_STD)),
        expected=1.8919, tolerance=0.03,
        snapshot_of="fischer26e_dyn.SP_WN (3.474 rad/s), CL_ALPHA (5.095 /rad), rev 6",
    ),
    Claim(
        id="E26_SHORT_PERIOD_APPROX",
        category="Fischer 26E / stability",
        title="Short-period frequency from the two-degree-of-freedom approximation",
        claim="w_sp^2 = -M_alpha + M_q Z_alpha/V from dyn's derivatives gives 3.46 rad/s; dyn's full "
              'model publishes 3.47 (ratio 1.003)',
        formula="w^2 = -Cm_a q S c / Iyy + (Cm_q q S c^2/(2 V Iyy)) (CL_a q S/(m V))",
        source="short-period approximation (Etkin); derivatives and I_yy quoted from dyn",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: math.sqrt(0.843699 * _e26_cruise()["q"] * _pd().S_REF * _pd().MAC / 62.407207
                               + (8.856089 * _e26_cruise()["q"] * _pd().S_REF * _pd().MAC ** 2
                                  / (2 * _e26_cruise()["V"] * 62.407207))
                               * (5.095182 * _e26_cruise()["q"] * _pd().S_REF / (_pd().MTOW * _e26_cruise()["V"]))),
        expected=3.462, tolerance=0.08, unit="rad/s",
        snapshot_of="fischer26e_dyn.CM_ALPHA, CM_Q, CL_ALPHA, I_YY (rev 6)",
    ),
    Claim(
        id="E26_LANCHESTER_PERIOD",
        category="Fischer 26E / stability",
        title="Lanchester phugoid period at cruise",
        claim="T = 2 pi V / (sqrt(2) g) = 9.08 s at 20.05 m/s",
        formula="T_ph = pi sqrt(2) V / g",
        source="Lanchester's phugoid",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: 2 * math.pi * _e26_cruise()["V"] / (math.sqrt(2) * G_STD),
        expected=9.080, tolerance=0.03, unit="s",
    ),
    Claim(
        id="E26_PHUGOID_VS_LANCHESTER",
        category="Fischer 26E / stability",
        title="dyn's phugoid is 21% slower than Lanchester",
        claim="dyn's w_ph 0.547 rad/s is 0.79 of Lanchester's sqrt(2) g/V: the electric thrust-"
              "speed term (Cx_u -3) lowers it",
        formula="w_ph / (sqrt(2) g / V)",
        source="dyn's PH_WN (quoted), V live",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: 0.546895 / (math.sqrt(2) * G_STD / _e26_cruise()["V"]),
        expected=0.7903, tolerance=0.006,
        snapshot_of="fischer26e_dyn.PH_WN (0.547 rad/s, rev 6)",
    ),
    Claim(
        id="E26_DUTCH_ROLL_APPROX",
        category="Fischer 26E / stability",
        title="Dutch-roll frequency: weathercock approximation",
        claim="sqrt(Cn_beta q S b / I_zz) = 1.77 rad/s; dyn's full lateral model 2.00 (yaw damping "
              'and side force add the rest, ratio 1.128)',
        formula="w_dr ~ sqrt(Cn_b q S b / Izz)",
        source="dyn's Cn_beta and I_zz (quoted), q live",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: 1.995993 / math.sqrt(0.0712071 * _e26_cruise()["q"] * _pd().S_REF * _pd().B_SPAN / 124.377832),
        expected=1.1279, tolerance=0.012,
        snapshot_of="fischer26e_dyn.DR_WN, CN_BETA, I_ZZ (rev 6)",
    ),
    Claim(
        id="E26_ROLL_TAU",
        category="Fischer 26E / stability",
        title="Roll-mode time constant",
        claim="tau = -I_xx / L_p = 0.0992 s from dyn's Cl_p and I_xx; dyn's full model publishes "
              '0.1017 s (ratio 1.026: the I_xz product and the Cl_r coupling it omits)',
        formula="tau = -Ixx 2V / (Cl_p q S b^2)",
        source="single-DOF roll; dyn's Cl_p, I_xx (quoted), q live",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: 0.1017319 / (-63.689568 * 2 * _e26_cruise()["V"]
                                  / (-0.686283 * _e26_cruise()["q"] * _pd().S_REF * _pd().B_SPAN ** 2)),
        expected=1.0257, tolerance=0.008,
        snapshot_of="fischer26e_dyn.ROLL_TAU, CL_P, I_XX (rev 6)",
    ),
    Claim(
        id="E26_INERTIA_TRIANGLE",
        category="Fischer 26E / stability",
        title="Inertia tensor obeys the triangle inequality",
        claim="(I_xx + I_yy)/I_zz = 1.014 >= 1: the tensor is physical and the airframe is nearly "
              "planar (a flat plate gives exactly 1)",
        formula="(Ixx + Iyy) / Izz",
        source="rigid-body mechanics; dyn's tensor (quoted)",
        citation_pages=["Fischer26E - Chapter DYN.md"],
        calc=lambda: (63.689568 + 62.407207) / 124.377832,
        expected=1.0138, tolerance=0.004,
        snapshot_of="fischer26e_dyn.I_XX, I_YY, I_ZZ (rev 6)",
    ),
    Claim(
        id="E26_IXX_STRIP_ESTIMATE",
        category="Fischer 26E / stability",
        title="Roll inertia: dyn vs a three-item strip estimate",
        claim='Wing (16.07 kg) on its trapezoid, mast gimbals at 1.52 m and booms at the boom line '
              "give 60.8 kg m^2; dyn's full build-up is 63.69 (ratio 1.048)",
        formula="Ixx ~ m_w (b/2)^2 (1/3 - t/4)/(1 - t/2) + m_mast y^2 + m_tail (s/2)^2",
        source="mass items live; dyn's I_xx (quoted)",
        citation_pages=["Fischer26E - Chapter DYN.md", "Fischer26E - Chapter SYS.md"],
        calc=lambda: 63.689568 / _e26_ixx_strip(),
        expected=1.0483, tolerance=0.012,
        snapshot_of="fischer26e_dyn.I_XX (63.69 kg m^2, rev 6)",
    ),
    Claim(
        id="E26_ROLL_HELIX",
        category="Fischer 26E / stability",
        title="Roll authority: helix angle",
        claim="pb/2V = 0.138 rad at 20 deg aileron against a 0.07 floor",
        formula="pb/2V = -Cl_da da / Cl_p",
        source="strip theory, rebuilt",
        citation_pages=["Fischer26E - Chapter SD.md §6"],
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
        citation_pages=["Fischer26E - Chapter SD.md §6", "Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_crosswind_limit(),
        expected=3.4840, tolerance=0.03, unit="m/s",
    ),

    # ───────────────────────────────────────── recovery
    Claim(
        id="E26_CANOPY_AREA_L2",
        category="Fischer 26E / recovery",
        title="Canopy for 5 m/s at MTOW at the 1,500 m field",
        claim="S_o = 64.3 m^2 cross canopy, C_D 0.75, at 65.08 kg (sd publishes 64.34)",
        formula="S = 2 m g / (rho v^2 C_D)",
        source="steady descent",
        citation_pages=["Fischer26E - Chapter SD.md §8"],
        calc=lambda: _e26_canopy_area(),
        expected=64.339, tolerance=0.15, unit="m^2",
    ),
    Claim(
        id="E26_FULL_OPEN_SHOCK",
        category="Fischer 26E / recovery",
        title="A full-open deployment at V_D breaks the wing",
        claim="29.5 g on the infinite-mass bound against a 4.50 g wing: reefing required",
        formula="n = 1/2 rho0 V_D^2 S C_D C_x / (m g)",
        source="Knacke eq. 5-52",
        citation_pages=["Fischer26E - Chapter SD.md §8", "Fischer26E - Chapter REC.md"],
        calc=lambda: 0.5 * _isa(0.0)[0] * _e26_speeds()["VD"] ** 2 * _e26_canopy_area() * _sd().CD_CANOPY
        * _sd().CX_OPEN / (_pd().MTOW * G_STD),
        expected=29.46, tolerance=0.2, unit="g",
    ),
    Claim(
        id="E26_FULL_OPEN_SAFE_SPEED",
        category="Fischer 26E / recovery",
        title="Full-open deployment is only safe below the stall",
        claim="9.42 m/s EAS = 0.73 V_S1: no flyable full-open deployment exists (R-SD-REEF)",
        formula="V = sqrt(2 n m g / (rho0 S C_D C_x)) / V_S1",
        source="Knacke infinite-mass bound",
        citation_pages=["Fischer26E - Chapter SD.md §8"],
        calc=lambda: math.sqrt(2 * _e26_n_limit() * _pd().MTOW * G_STD
                               / (_isa(0.0)[0] * _e26_canopy_area() * _sd().CD_CANOPY * _sd().CX_OPEN))
        / _e26_stall(),
        expected=0.7332, tolerance=0.005,
    ),
    Claim(
        id="E26_AIRBAG_STROKE_L2",
        category="Fischer 26E / recovery",
        title="Airbag stroke onto the turret's 6 g",
        claim="327 mm at 5 m/s, 6 g, stroke efficiency 0.65",
        formula="s = v^2 / (2 n g eta)",
        source="work-energy",
        citation_pages=["Fischer26E - Chapter SD.md §8"],
        calc=lambda: _pd().RECOVERY_SINK_V ** 2 / (2 * _sd().GIMBAL_G_LAND * G_STD * _sd().AIRBAG_ETA) * 1000,
        expected=326.8, tolerance=1.0, unit="mm",
    ),
    Claim(
        id="E26_LANDING_ENERGY",
        category="Fischer 26E / recovery",
        title="Landing energy under the canopy",
        claim="813 J at 5 m/s on the 65.08 kg MTOW",
        formula="E = 1/2 m v^2",
        source="kinetic energy",
        citation_pages=["Fischer26E - Chapter SD.md §8", "Fischer26E - Chapter SYS.md"],
        calc=lambda: 0.5 * _pd().MTOW * _pd().RECOVERY_SINK_V ** 2,
        expected=813.49, tolerance=1.0, unit="J",
    ),
    Claim(
        id="E26_REC_SUSPENDED_MASS",
        category="Fischer 26E / recovery",
        title="rec's suspended mass",
        claim="65.11 kg = layer 1's 65.08 kg MTOW + rec's +0.029 kg recovery delta (v1: +2.716 kg; "
              "layer 1 now carries rec's re-converged fraction)",
        formula="m = MTOW_L1 + dm_rec",
        source="rec's DELTA_REC (quoted), MTOW live",
        citation_pages=["Fischer26E - Chapter REC.md"],
        calc=lambda: _pd().MTOW + 0.028660,
        expected=65.1077, tolerance=0.01, unit="kg",
        snapshot_of="fischer26e_rec.DELTA_REC (+0.029 kg), M_TOTAL_REC (65.11 kg), rev 7",
    ),
    Claim(
        id="E26_REC_CANOPY_AREA",
        category="Fischer 26E / recovery",
        title="rec's canopy area",
        claim="64.4 m^2 of cross for 5.0 m/s at 65.11 kg at the 1,500 m field (rec publishes 64.37)",
        formula="S = 2 m g / (rho v^2 C_D)",
        source="steady descent; suspended mass quoted from rec",
        citation_pages=["Fischer26E - Chapter REC.md", "Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_canopy_area(m=65.107707),
        expected=64.368, tolerance=0.15, unit="m^2",
        snapshot_of="fischer26e_rec.M_TOTAL_REC (65.11 kg, rev 7)",
    ),
    Claim(
        id="E26_REC_SINK_SEA_LEVEL",
        category="Fischer 26E / recovery",
        title="Descent speed under rec's canopy at sea level",
        claim="4.65 m/s at sea level under the 64.4 m^2 canopy",
        formula="v = sqrt(2 m g / (rho0 S C_D))",
        source="steady descent; canopy and mass quoted from rec",
        citation_pages=["Fischer26E - Chapter REC.md"],
        calc=lambda: math.sqrt(2 * 65.107707 * G_STD / (_isa(0.0)[0] * 64.367802 * _sd().CD_CANOPY)),
        expected=4.647, tolerance=0.02, unit="m/s",
        snapshot_of="fischer26e_rec.S_O (64.37 m^2), M_TOTAL_REC (65.11 kg), rev 7",
    ),
    Claim(
        id="E26_REC_FORCE_LIMIT",
        category="Fischer 26E / recovery",
        title="Reefing force ceiling",
        claim="Every reefed stage is held under n_limit m g = 2.87 kN on rec's 65.11 kg (rec's "
              'F_PEAK_LIMIT 2,870.7 N)',
        formula="F = n_lim m g",
        source="wing limit load on the suspended mass",
        citation_pages=["Fischer26E - Chapter REC.md"],
        calc=lambda: _e26_n_limit() * 65.043155 * G_STD / 1000,
        expected=2.8707, tolerance=0.015, unit="kN",
        snapshot_of="fischer26e_rec.M_TOTAL_REC, F_PEAK_LIMIT (rev 6)",
    ),
    Claim(
        id="E26_REC_AIRBAG_ENERGY",
        category="Fischer 26E / recovery",
        title="rec's relief-flap airbag closes its own energy balance",
        claim="5.13 g peak at stroke efficiency 0.718 needs 346 mm: rec's adopted bag (proud turret, "
              'A-50) strokes 346.0 mm',
        formula="s = v^2 / (2 n g eta)",
        source="work-energy; rec's n_peak and eta (quoted)",
        citation_pages=["Fischer26E - Chapter REC.md"],
        calc=lambda: _pd().RECOVERY_SINK_V ** 2 / (2 * 5.132348 * G_STD * 0.717871) * 1000,
        expected=345.96, tolerance=1.5, unit="mm",
        snapshot_of="fischer26e_rec.AIRBAG_ADOPTED n_peak, eta, stroke (proud turret, A-50, rev 6)",
    ),
    Claim(
        id="E26_REC_STAGE1_FRACTION",
        category="Fischer 26E / recovery",
        title="Stage-1 reefing fraction",
        claim="Stage 1 opens to 5.5% of the full drag area (2.63 of 48.23 m^2 = S_o C_D)",
        formula="CdS_1 / CdS_full",
        source="rec's STAGES (quoted)",
        citation_pages=["Fischer26E - Chapter REC.md"],
        calc=lambda: 2.630618 / 48.227989,
        expected=0.0545, tolerance=0.0005,
        snapshot_of="fischer26e_rec.STAGES (stage 1 and full S_o C_D, rev 6)",
    ),

    # ───────────────────────────────────────── ISR
    Claim(
        id="E26_GSD_MWIR_85",
        category="Fischer 26E / ISR",
        title="MWIR GSD through the 85 mm the table implies",
        claim="56 cm/px at 3,200 m AGL: 15 um x 3,200 m / 85 mm (R-PD-MWIR)",
        formula="GSD = p H / f",
        source="pinhole geometry",
        citation_pages=["Fischer26E - Chapter ISR.md", "Fischer26E - Chapter PD.md §10"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
        calc=lambda: 0.53 * 3840 * (1 - 0.20) * _e26_cruise()["V"] * 3600 / 1e6,
        expected=117.47, tolerance=0.4, unit="km^2/h",
    ),
    Claim(
        id="E26_MWIR_IFOV",
        category="Fischer 26E / ISR",
        title="MWIR instantaneous field of view at 85 mm",
        claim="IFOV = 176.5 urad",
        formula="IFOV = p / f",
        source="geometry",
        citation_pages=["Fischer26E - Chapter DYN.md", "Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter ISR.md"],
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
        citation_pages=["Fischer26E - Chapter SIG.md §1"],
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
        citation_pages=["Fischer26E - Chapter SIG.md §1"],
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
        citation_pages=["Fischer26E - Chapter SIG.md §1"],
        calc=lambda: 2 * math.pi * (_pd().GIMBAL_D / 2) / (C_LUM / 10e9),
        expected=27.456, tolerance=0.05,
    ),
    Claim(
        id="E26_RADAR_RANGE_SCALING",
        category="Fischer 26E / signatures",
        title="Fourth-root range scaling on the side-on RCS",
        claim="A class radar ranging 25 km on 1 m^2 sees the 5.68 m^2 side aspect at 38.5 km",
        formula="R = R_ref sigma^(1/4)",
        source="radar range equation; sig's X-band side RCS (quoted)",
        citation_pages=["Fischer26E - Chapter SIG.md §1"],
        calc=lambda: 25.0 * 5.637502 ** 0.25,
        expected=38.522, tolerance=0.1, unit="km",
        snapshot_of="fischer26e_sig.RCS_SIDE_X (5.638 m^2, rev 6)",
    ),
    Claim(
        id="E26_SPAN_SUBTENSE",
        category="Fischer 26E / signatures",
        title="Visual size from directly below",
        claim="The 6.86 m span subtends 7.4 arcmin at 3,200 m",
        formula="alpha = b / H",
        source="small-angle geometry",
        citation_pages=["Fischer26E - Chapter SIG.md §4"],
        calc=lambda: math.degrees(_pd().B_SPAN / _pd().H_AGL_DESIGN) * 60,
        expected=7.365, tolerance=0.02, unit="arcmin",
    ),
    Claim(
        id="E26_SKIN_SHARE_MWIR",
        category="Fischer 26E / signatures",
        title="The skin is the MWIR signature",
        claim="Airframe skin 1.813 of 1.837 W/sr overhead MWIR contrast = 98.7%: no hot spot",
        formula="dJ_skin / dJ_total",
        source="sig's contrast table (quoted)",
        citation_pages=["Fischer26E - Chapter SIG.md §2"],
        calc=lambda: 1.813 / 1.837037,
        expected=0.9869, tolerance=0.003,
        snapshot_of="fischer26e_sig.DJ_MWIR_OVERHEAD and skin row (rev 6)",
    ),
    Claim(
        id="E26_MWIR_BAND_FRACTION",
        category="Fischer 26E / signatures",
        title="How little of an ambient body's radiation is MWIR",
        claim="At the 264 K cruise air temperature only 0.32% of sigma T^4 falls in 3.7-4.8 um — "
              "why an ambient-temperature airframe is a faint MWIR target",
        formula="int_3.7um^4.8um M_lambda d lambda / (sigma T^4)",
        source="Planck's law integrated here (Simpson)",
        citation_pages=["Fischer26E - Chapter SIG.md §2"],
        calc=lambda: _e26_planck_band(_isa(_pd().CRUISE_ALT)[1], 3.7e-6, 4.8e-6)
        / (SIGMA_SB * _isa(_pd().CRUISE_ALT)[1] ** 4),
        expected=0.00324, tolerance=0.00005,
    ),
    Claim(
        id="E26_ALT_TRADE_5000",
        category="Fischer 26E / signatures",
        title="Altitude costs endurance: 5,000 m AGL",
        claim="0.70 h on station at 5,000 m AGL, climb and glide-down moved with the altitude: the "
              "extra 1,800 m of climb costs far more than the pack's design margin",
        formula="t = (E/1.1 - E_climb(500 -> 5,500) - E_desc(5,000)) / P(5,500)",
        source="layer 1's climb integrator + this file's cruise point",
        citation_pages=["Fischer26E - Chapter SIG.md §5"],
        calc=lambda: _e26_station_at_agl(5000.0),
        expected=0.6968, tolerance=0.04, unit="h",
    ),
    Claim(
        id="E26_ALT_TRADE_300",
        category="Fischer 26E / signatures",
        title="Altitude costs endurance: 300 m AGL",
        claim="3.38 h on station at 300 m AGL",
        formula="as E26_ALT_TRADE_5000",
        source="layer 1's climb integrator + this file's cruise point",
        citation_pages=["Fischer26E - Chapter SIG.md §5"],
        calc=lambda: _e26_station_at_agl(300.0),
        expected=3.399, tolerance=0.06, unit="h",
    ),
    Claim(
        id="E26_ALT_MAX_4H",
        category="Fischer 26E / signatures",
        title="Highest altitude that holds the 1.5 h requirement",
        claim="3,300 m AGL, 100 m above the 3,200 m design point: the pack's 0.099 h over the "
              'requirement buys that much climb (1.545 h at 3,300 m; 1.500 h at 3,301 m, where layer '
              "1's climb integrator takes its next 100 m step, so the answer sits on a step "
              'boundary). Rev 5: 3,400 m (1.528 h at 3,400 m); rev 3: 3,373 m; rev 2, at zero margin,'
              ' held only the design point',
        formula="bisection on t(h_AGL) = pd.T_ONSTATION_REQ",
        source="this file's altitude trade",
        citation_pages=["Fischer26E - Chapter SIG.md"],
        calc=lambda: _e26_max_agl_for(),
        expected=3303.1, tolerance=30.0, unit="m",
    ),
    Claim(
        id="E26_ENDURANCE_AT_FIELD_SHIFT_ERROR",
        category="Fischer 26E / signatures",
        title="sig's v1 UPSTREAM FINDING on pd.endurance_at(), reproduced as a misuse",
        claim="Shifting the FIELD to reach 5,000 m AGL (v1's only way), pd.endurance_at() returns "
              '1.49 h against 0.70 h when climb and descent move with the altitude, 2.14x optimistic.'
              ' pd now takes h_agl= (E26_ENDURANCE_AT_H_AGL); the field shift stays wrong',
        formula="pd.endurance_at(h_field = 500 + 1,800) / t_proper(5,000 m AGL)",
        source="pd.endurance_at (live) vs this file's altitude trade",
        citation_pages=["Fischer26E - Chapter SIG.md §5"],
        calc=lambda: _pd().endurance_at(_pd().FIELD_ELEV_DESIGN + 5000.0 - _pd().H_AGL_DESIGN)[0]
        / _e26_station_at_agl(5000.0),
        expected=2.1470, tolerance=0.01,
    ),

    Claim(
        id="E26_ENDURANCE_AT_H_AGL",
        category="Fischer 26E / signatures",
        title="pd.endurance_at(h_agl=) now moves the climb and the glide-down (A-20 closed)",
        claim="pd.endurance_at(500 m, h_agl=5,000 m) returns 0.697 h, the same as this file's "
              "altitude trade to 0.01%: re-baseline 2's h_agl argument closes sig's v1 finding",
        formula="pd.endurance_at(h_field, h_agl=5000)[0] / t_proper(5,000 m AGL)",
        source="pd.endurance_at (live) vs this file's altitude trade",
        citation_pages=["Fischer26E - Chapter SIG.md §5", "Fischer26E - Chapter PD.md §9"],
        calc=lambda: _pd().endurance_at(_pd().FIELD_ELEV_DESIGN, h_agl=5000.0)[0] / _e26_station_at_agl(5000.0),
        expected=1.000, tolerance=0.003,
    ),

    # ───────────────────────────────────────── mass
    Claim(
        id="E26_MTOW_L1",
        category="Fischer 26E / mass",
        title="Layer-1 MTOW",
        claim="65.08 kg = the sum of the 16-row weight statement (rev 6: 65.00 kg; rev 5: 63.39 kg; rev 3: 61.57 kg; v1: 44.22 kg)",
        formula="sum(MASS_ITEMS)",
        source="pd weight statement summed here",
        citation_pages=["Fischer26E - Chapter PD.md §6"],
        calc=lambda: _e26_mass_sum()[0],
        expected=65.0790, tolerance=0.005, unit="kg",
    ),
    Claim(
        id="E26_MTOW_COMPOSED",
        category="Fischer 26E / mass",
        title="Composed MTOW = layer 1 + the published row deltas",
        claim="65.11 kg = layer 1's 65.08 kg + (lam -0.173 + loft +0.173 + install +0.001 + prop "
              '-0.003 + dyn +0.000 + sys +0.000 + env +0.000 + isr -0.000 + rec +0.029) kg by module (rev 7) (v1: '
              '44.22 + 11.01 = 55.24)',
        formula="MTOW_c = MTOW_L1 + sum(row deltas)",
        source="mass's composed statement (row deltas quoted); MTOW_L1 live",
        citation_pages=["Fischer26E - Chapter MASS.md §1"],
        calc=lambda: _e26_mass_sum()[0] + (-0.172638 + 0.172975 + 0.000576 - 0.002912 + 0.000000
                                           + 0.000069 + 0.000003 - 0.000018 + 0.028525),
        expected=65.1056, tolerance=0.01, unit="kg",
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (65.106 kg) and DELTA_BY_MODULE, rev 7",
    ),
    Claim(
        id="E26_MTOW_GROWTH",
        category="Fischer 26E / mass",
        title="Mass growth on composition",
        claim="+0.04% on layer 1's 65.08 kg (rev 6: +0.08% on 65.00 kg): the composed aircraft is within the convergence band of "
              'the one layer 1 carries (rev 4: -0.55% on 63.39 kg; rev 3: +0.06% on 61.57 kg; v1: '
              '+24.9% on 44.22 kg)',
        formula="MTOW_c / MTOW_L1 - 1",
        source="mass (quoted) over pd (live)",
        citation_pages=["Fischer26E - Chapter MASS.md"],
        calc=lambda: 65.105627 / _e26_mass_sum()[0],
        expected=1.00041, tolerance=0.0005,
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (65.106 kg, rev 7)",
    ),
    Claim(
        id="E26_COMPOSED_WITHIN_2PCT",
        category="Fischer 26E / mass",
        title="Re-baseline 2 converged and frozen: the composed mass is within 2% of layer 1",
        claim="mass's composed 65.11 kg over pd.MTOW 65.08 kg = 1.000, inside the 2% convergence "
              "gate (v1 composed 1.249x its layer 1; the 2.0 h passes 63.7 kg on 58.2 and grew)",
        formula="MTOW_composed / MTOW_L1 in [0.98, 1.02]",
        source="mass (quoted) over pd weight statement summed here (live)",
        citation_pages=["Fischer26E - Chapter MASS.md", "Fischer26E - Chapter PD.md §4"],
        calc=lambda: 65.105627 / _e26_mass_sum()[0],
        expected=1.0008, tolerance=0.02,
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (65.106 kg, rev 7)",
    ),
    Claim(
        id="E26_WING_AREAL_COMPOSED",
        category="Fischer 26E / mass",
        title="The ply-built wing IS layer 1's areal density now (convergence)",
        claim="mass's composed wing row 16.073 kg on 4.70 m^2 over layer 1's 3.4197 kg/m^2 x S = "
              '1.000 (v1: 11.13 kg against 1.70 kg/m^2, x1.98)',
        formula="m_wing,c / (S WING_KG_M2)",
        source="mass's composed wing row (quoted); layer-1 density and S live",
        citation_pages=["Fischer26E - Chapter MASS.md", "Fischer26E - Chapter LAM.md"],
        calc=lambda: 16.072870 / (_pd().S_REF * _pd().WING_KG_M2),
        expected=1.0000, tolerance=0.005,
        snapshot_of="fischer26e_mass composed wing row (16.073 kg, rev 6)",
    ),
    Claim(
        id="E26_PACK_COMPOSED",
        category="Fischer 26E / mass",
        title="Composed pack: layer-1 cells, install's overhead",
        claim="17.125 kg = 14.880 kg of cells (240 x 62 g) + 2.245 kg install's built module "
              "overhead; pd's 0.8689 cell fraction gives 17.125 (v1: 20.14 kg on 288 cells)",
        formula="m = n m_cell + overhead_install",
        source="cells live; overhead quoted from install via mass's composed pack row",
        citation_pages=["Fischer26E - Chapter MASS.md §1"],
        calc=lambda: _pd().PACK["n"] * _pd().BASELINE_CELL["mass"] + 2.245340,
        expected=17.1253, tolerance=0.01, unit="kg",
        snapshot_of="fischer26e_install pack overhead (2.245 kg = mass composed pack row 17.125 - cells, rev 6)",
    ),
    Claim(
        id="E26_CANOPY_AT_COMPOSED",
        category="Fischer 26E / mass",
        title="Recovery re-converged at the composed mass",
        claim="The canopy for 5 m/s at the composed 65.11 kg is 64.37 m^2 (mass's CANOPY_S_C 64.37; "
              "rec's 64.37 at 65.11 kg)",
        formula="S = 2 m g / (rho v^2 C_D)",
        source="steady descent; composed mass quoted",
        citation_pages=["Fischer26E - Chapter MASS.md"],
        calc=lambda: _e26_canopy_area(m=65.105627),
        expected=64.366, tolerance=0.15, unit="m^2",
        snapshot_of="fischer26e_mass.MTOW_COMPOSED, CANOPY_S_C (rev 6)",
    ),
    Claim(
        id="E26_COMPOSED_SM_AFT",
        category="Fischer 26E / mass",
        title="The composed aircraft is stable on its most-aft fit (R-PD-CG closed)",
        claim="SM = 42.80% - 35.89% = +6.95% MAC against a +5% gate: MET (v1: -6.25%, FAILED)",
        formula="SM = x_np - x_cg,aft,composed",
        source="neutral point rebuilt here; composed aft CG quoted from mass",
        citation_pages=["Fischer26E - Chapter MASS.md §4"],
        calc=lambda: _e26_neutral_point() - 0.3584677,
        expected=0.0695, tolerance=0.0015, unit="MAC",
        snapshot_of="fischer26e_mass.CG_AFT_COMPOSED (35.85% MAC, rev 6)",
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
        citation_pages=["Fischer26E - Chapter PD.md §7"],
        calc=lambda: _pd().MASS_BASELINE_L1 - _pd().E_BASELINE_L1 / (
            _pd().FALLBACK_CELL["Ah"] * _pd().FALLBACK_CELL["V_nom"] / _pd().FALLBACK_CELL["mass"]
            * _pd().PACK_CELL_FRAC_TABLE * _pd().DOD_USABLE),
        expected=8.29, tolerance=0.05, unit="kg",
    ),
    Claim(
        id="E26_F7E_TABLE_DOES_NOT_CLOSE",
        category="Fischer 26E / negative findings",
        title="The F.7E 29 kg table does not hold its own payload",
        claim="29 kg - P45B pack (20.7) - payload set (6.57, N6) - the table's 1.95 m^2 wing at lam's"
              " 3.42 kg/m^2 (6.67) - install's U11 motor group (1.47) - avionics with the "
              'identification set and radio (1.03) = -7.5 kg: negative before a pod, tail, harness or'
              ' parachute is carried (v1, on layer-1 class figures: -2.3 kg)',
        formula="29 - E/(Wh/kg, table) - payload - WING_KG_M2 1.95 - motor group (U11) - avionics",
        source="independent arithmetic on the cited table and the converged layer-1 build-ups",
        citation_pages=["Fischer26E - Chapter PD.md §7"],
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
        expected=-7.465, tolerance=0.05, unit="kg",
    ),
    Claim(
        id="E26_F7E_ENERGY_SHORT",
        category="Fischer 26E / negative findings",
        title="The table's 3,340 Wh cannot hold four hours — nor 1.5 — on the frozen aircraft",
        claim="3,340 Wh on the 65.08 kg aircraft's own climb and cruise power holds 0.69 h: not the"
              " F.7E's 4 h, and not the 1.5 h requirement (v1, at 44.22 kg: 1.96 h)",
        formula="t = (3,340/1.1 - E_climb - E_desc) / P_cruise",
        source="energy balance here; climb energy live",
        citation_pages=["Fischer26E - Chapter PD.md §7"],
        calc=lambda: _e26_station_hours(_pd().MISSION["E_climb"], _e26_cruise()["P_el"],
                                        E_usable=_pd().E_BASELINE_L1),
        expected=0.6937, tolerance=0.02, unit="h",
    ),
    Claim(
        id="E26_COMPOSED_MISSES_4H",
        category="Fischer 26E / negative findings",
        title="The composed 65.11 kg aircraft holds the 1.5 h requirement and misses the F.7E's four",
        claim="At the composed 65.11 kg on layer 1's polar, prop efficiency, cited cruise drive and "
              '183 W hotel the frozen wing and 12S20P pack hold 1.593 h: the 1.5 h requirement met by'
              " 0.093 h (5.6 min) and the 1.575 h design point by 0.018 h (1.1 min); the F.7E's 4 h "
              'missed by 2.41 h (rev 6: 1.596 h at 65.05 kg; rev 4: 1.654 h at 63.03 kg; rev 3: 1.600 h at 61.61 kg; rev 2: 1.497'
              ' h at 62.21 kg, the requirement missed by 10 s; v1: 2.64 h short at 55.24 kg)',
        formula="t = (E_us/1.1 - E_climb(m_c) - E_desc) / P_cruise(m_c)",
        source="this file's cruise point + layer 1's climb integrator at the composed mass "
               "(mass quoted); mass publishes 1.593 h on the same chain (T_ONSTATION_COMPOSED_L1CHAIN)",
        citation_pages=["Fischer26E - Chapter MASS.md"],
        calc=lambda: _e26_station_hours(_pd().climb_energy(65.105627, _pd().FIELD_ELEV_DESIGN,
                                                           _pd().CRUISE_ALT)[0],
                                        _e26_cruise(m=65.105627)["P_el"]),
        expected=1.5930, tolerance=0.03, unit="h",
        snapshot_of="fischer26e_mass.MTOW_COMPOSED (65.106 kg, rev 7)",
    ),
    Claim(
        id="E26_COMPOSED_FULL_CHAIN_BELOW_BOUND",
        category="Fischer 26E / negative findings",
        title="mass's full-chain 1.591 h agrees with the layer-1-chain bound (the rev 4 finding is closed)",
        claim="mass's full-chain 1.591 h is 0.999 of this file's layer-1-chain 1.593 h at the same "
              "65.11 kg. The rev 4 FINDING (0.980: prop's 0.790 cruise eta_prop against pd's cited "
              "0.7952, prop's BEMT climb 1.9% over layer 1's) is CLOSED in rev 6 and holds in rev 7: pd cites prop's "
              "0.7878 (E26_PROP_ETA_BEMT), the BEMT climb is 2,000 against layer 1's 1,998 Wh at "
              "MTOW, and the two chains agree to 0.12%. Layer 1's 1.595 h on station rests on those "
              "citations",
        formula="t_mass / t_bound",
        source="mass's T_ONSTATION_COMPOSED (quoted) over this file's bound",
        citation_pages=["Fischer26E - Chapter MASS.md"],
        calc=lambda: 1.591161 / _e26_station_hours(_pd().climb_energy(65.105627, _pd().FIELD_ELEV_DESIGN,
                                                                      _pd().CRUISE_ALT)[0],
                                                   _e26_cruise(m=65.105627)["P_el"]),
        expected=0.9988, tolerance=0.012,
        snapshot_of="fischer26e_mass.T_ONSTATION_COMPOSED (1.591 h), MTOW_COMPOSED (65.106 kg), rev 7",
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
        citation_pages=["Fischer26E - Chapter MASS.md"],
        calc=lambda: (_e26_cruise(m=1.25 * _e26_mass_sum()[0])["P_sh"] / _e26_cruise()["P_sh"]) / 1.25 ** 1.5,
        expected=0.9907, tolerance=0.004,
    ),
    Claim(
        id="E26_FIXED_POINT_1P5H",
        category="Fischer 26E / negative findings",
        title="The 1.575 h design sizing loop closes at 64.83 kg, reproduced by bisection",
        claim="Bracketing and bisecting demanded-minus-assumed mass (wing at 0.98 x the launcher "
              "bound, pack for climb + the 1.575 h design point + glide-down + 10%, layer 1's "
              "weight model, cruise on prop's cited drive) lands on pd._SIZED's 64.83 kg to 0.001%:"
              " the frozen fixed point is a root, not an artefact of pd's relaxation",
        formula="m* : empty(m*/(W/S), E_req(m*)/(Wh/kg), m*) = m*;  m*_here / m*_pd",
        source="this file's closure function and bisection vs pd._SIZED (live)",
        citation_pages=["Fischer26E - Chapter PD.md §7"],
        calc=lambda: _e26_fixed_point() / _pd()._SIZED["m"],
        expected=1.000, tolerance=0.001,
    ),
    Claim(
        id="E26_P45B_1P5H_OVER_2X",
        category="Fischer 26E / negative findings",
        title="FINDING: on the cited P45B the design mission closes only at 2.1x the baseline",
        claim='On the -40 C-rated P45B (171.5 Wh/kg usable as built) the 1.575 h design mission '
              'closes at 149.5 kg = 2.31x the 64.83 kg baseline fixed point (the 1.5 h requirement at'
              ' 135.6 kg). Rev 2, on the U11 cruise model, had no fixed point. pd now agrees: this '
              "ledger found size_design() reporting 'no fixed point' when its relaxed loop merely ran"
              ' slow; since rev 3 it brackets and bisects, and pd._SIZED_FB publishes 149.54 kg',
        formula="m*(P45B, 1.575 h) / m*(baseline cell, 1.575 h), both roots bracketed and bisected",
        source="this file's closure function and bisection (E26_FIXED_POINT_1P5H) on both cells; "
               "checked against pd.size_design(cell=FALLBACK_CELL, n_iter=5000)",
        citation_pages=["Fischer26E - Chapter PD.md §7"],
        calc=lambda: _e26_fixed_point(whkg=_e26_pack_whkg(_pd().FALLBACK_CELL)) / _e26_fixed_point(),
        expected=2.3068, tolerance=0.002,
    ),
    Claim(
        id="E26_F7E_4H_NO_FIXED_POINT",
        category="Fischer 26E / negative findings",
        title="The F.7E's 4 h closes only at 156.5 kg, 2.49x the design aircraft",
        claim='At 4 h on the Si-anode baseline, with the cited cruise drive, the sizing loop closes '
              'at 165.7 kg (2.56x the 64.83 kg design fixed point): a fixed point, but not an '
              'aircraft this programme builds (rev 2, on the U11 cruise model, fell 5.3 kg short at '
              'every mass). pd.size_design() now brackets slow maps (rev 3, prompted by this ledger) '
              'and publishes the same point: pd._SIZED_F7E 165.66 kg',
        formula="m* : empty(m*, 4 h) = m*, bracketed on [20, 400] kg and bisected",
        source="this file's closure function and bisection; checked against "
               "pd.size_design(t_station=T_ONSTATION_F7E, n_iter=5000)",
        citation_pages=["Fischer26E - Chapter PD.md §7", "Fischer26E - Chapter MASS.md"],
        calc=lambda: _e26_fixed_point(t_station=_pd().T_ONSTATION_F7E),
        expected=165.66, tolerance=0.05, unit="kg",
    ),
    Claim(
        id="E26_2H_TRADE",
        category="Fischer 26E / negative findings",
        title="Re-baseline history: 2.0 h on the converged build-ups",
        claim='With the frozen snapshots in the loop, 2.0 h would close at 73.3 kg, 1.13x the 1.575 h'
              ' design aircraft (rev 5: 71.1 kg; rev 3: 69.2 kg; rev 2: 72.7 kg on the U11 cruise '
              "model). The operator's 1.5 h is a trade, not a necessity; the 2.0 h passes grew 58 -> "
              '74 -> 90 kg only on the earlier build-ups (pd docstring)',
        formula="m*(2.0 h) / m*(1.575 h)",
        source="this file's closure function and bisection",
        citation_pages=["Fischer26E - Chapter PD.md §7"],
        calc=lambda: _e26_fixed_point(t_station=2.0) / _e26_fixed_point(),
        expected=1.1333, tolerance=0.003,
    ),
    Claim(
        id="E26_MFG_UNIT_COST_OVER_F7E",
        category="Fischer 26E / negative findings",
        title="The F.7E EUR 25,000-45,000 per aircraft does not hold",
        claim="mfg's first unit costs at least EUR 60,318, 1.34x the top of the F.7E band",
        formula="T1_lo / F7E_hi",
        source="mfg's UNIT_T1_LO and F7E_UNIT_COST_HI (quoted)",
        citation_pages=["Fischer26E - Chapter MFG.md"],
        calc=lambda: 60318.1405 / 45000.0,
        expected=1.3404, tolerance=0.003,
        snapshot_of="fischer26e_mfg.UNIT_T1_LO (EUR 60,318, rev 7), F7E_UNIT_COST_HI (EUR 45,000)",
    ),
    Claim(
        id="E26_MFG_PAYLOAD_ALONE",
        category="Fischer 26E / negative findings",
        title="The payload alone exceeds the F.7E's low price",
        claim="The payload set's low estimate EUR 32,560 (N6 turret) exceeds the F.7E's EUR 25,000 "
              "unit price by 30% before an airframe or pack is bought",
        formula="payload_lo / F7E_lo",
        source="mfg (quoted)",
        citation_pages=["Fischer26E - Chapter MFG.md"],
        calc=lambda: 32560.0 / 25000.0,
        expected=1.3024, tolerance=0.003,
        snapshot_of="fischer26e_mfg.PAYLOAD_T1 (EUR 32,560 low), F7E_UNIT_COST_LO",
    ),
    Claim(
        id="E26_MFG_BOM_ENERGY_SHORT",
        category="Fischer 26E / negative findings",
        title="At the BOM mass the nominal pack clears the ATP energy line",
        claim="mfg's BOM (65.11 kg, the composed statement row for row since rev 3) needs 4,560 Wh "
              "against the 12S20P pack's 4,700: 3.1% to spare (rev 3: 3.3% at 61.61 kg; rev 2: 2.5% "
              'short at 63.36 kg; v1: 27% short)',
        formula="E_req(BOM) / E_usable",
        source="mfg's E_REQ_AT_BOM (quoted), pack energy live",
        citation_pages=["Fischer26E - Chapter MFG.md"],
        calc=lambda: 4560.0977 / _pd().E_USABLE_WH,
        expected=0.9693, tolerance=0.004,
        snapshot_of="fischer26e_mfg.E_REQ_AT_BOM (4,560 Wh at BOM_MASS 65.11 kg, rev 7)",
    ),

    # ───────────────────────────────────────── operations
    Claim(
        id="E26_CATAPULT_KE_SL",
        category="Fischer 26E / operations",
        title="Catapult launch energy at sea level",
        claim="KE = 7,695 J at 1.2 Vs (15.38 m/s) on the 65.08 kg MTOW",
        formula="KE = 1/2 m (1.2 Vs)^2",
        source="kinetic energy",
        citation_pages=["Fischer26E - Chapter PD.md §8", "Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_launch()[1],
        expected=7694.8, tolerance=8.0, unit="J",
    ),
    Claim(
        id="E26_CATAPULT_KE_VS_BUILD_PAGE",
        category="Fischer 26E / operations",
        title="Launch energy against the build page",
        claim="2.38x the build page's 3,227 J at sea level",
        formula="KE / 3,227 J",
        source="kinetic energy; build page (cited)",
        citation_pages=["Fischer26E - Chapter PD.md §8"],
        calc=lambda: _e26_launch()[1] / _pd().CAT_KE_L1,
        expected=2.3845, tolerance=0.004,
    ),
    Claim(
        id="E26_RAIL_ACCEL_L1",
        category="Fischer 26E / operations",
        title="Rail acceleration on the build page's 2.5 m rail",
        claim="4.82 g to reach 15.38 m/s in 2.5 m, against 4.02 g mean on ops's 3.00 m stroke. The "
              "pre-freeze FINDING (pd section 8 printed the stroke's figure as 'on 2.5 m') is "
              "CLOSED: pd now labels it the mean on CAT_STROKE",
        formula="a = V^2 / (2 L) / g",
        source="constant-acceleration kinematics",
        citation_pages=["Fischer26E - Chapter PD.md §8", "Fischer26E - Chapter SD.md §4"],
        calc=lambda: _e26_launch()[0] ** 2 / (2 * _pd().CAT_RAIL_L) / G_STD,
        expected=4.8228, tolerance=0.01, unit="g",
    ),
    Claim(
        id="E26_LAUNCH_CORNER_KE",
        category="Fischer 26E / operations",
        title="Hot-and-high launch corner needs three times the build-page energy",
        claim="10,029 J at 1,500 m, ISA+35 = 3.11x the 3,227 J the build page sized on",
        formula="KE = 1/2 m (1.2 Vs(rho_corner))^2 / 3,227",
        source="kinetic energy at the corner density",
        citation_pages=["Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[1] / _pd().CAT_KE_L1,
        expected=3.1078, tolerance=0.006,
    ),
    Claim(
        id="E26_LAUNCH_CORNER_VEXIT",
        category="Fischer 26E / operations",
        title="Exit speed at the launch corner",
        claim="17.55 m/s at 1,500 m, ISA+35 (pd.launch_case 17.55)",
        formula="V = 1.2 sqrt(2 m g / (rho S CLmax))",
        source="lift equation at the corner density",
        citation_pages=["Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0],
        expected=17.556, tolerance=0.03, unit="m/s",
    ),
    Claim(
        id="E26_OPS_RAIL_MEAN_G",
        category="Fischer 26E / operations",
        title="ops's 3.00 m stroke keeps the corner launch inside 6 g",
        claim="Mean acceleration over ops's re-derived 3.00 m stroke to 17.56 m/s is 5.24 g; plus sin"
              " 10 deg of rail elevation it is ops's n_mean 5.41, and x 1.0878 its peak 5.89 g, under"
              ' the 6.0 g allowable',
        formula="a_mean = V_exit^2 / (2 s) / g",
        source="kinematics; exit speed live, stroke quoted from ops",
        citation_pages=["Fischer26E - Chapter OPS.md"],
        calc=lambda: _e26_launch(h=_pd().FIELD_ELEV_MAX, dT=_pd().DT_HOT)[0] ** 2 / (2 * 3.00) / G_STD,
        expected=5.2380, tolerance=0.02, unit="g",
        snapshot_of="fischer26e_ops.STROKE (3.00 m)",
    ),
    Claim(
        id="E26_GLIDE_RANGE",
        category="Fischer 26E / operations",
        title="Dead-stick glide range from station",
        claim="48.3 km from 3,200 m AGL at L/D 15.10 (pd.glide 48.3 km)",
        formula="R = H (L/D)max",
        source="glide geometry",
        citation_pages=["Fischer26E - Chapter PD.md §9", "Fischer26E - Chapter SYS.md"],
        calc=lambda: _pd().H_AGL_DESIGN / (2 * math.sqrt(_e26_cruise()["cd0"] * _e26_cruise()["k"])) / 1000,
        expected=48.331, tolerance=0.15, unit="km",
    ),
    Claim(
        id="E26_GLIDE_RANGE_FCS",
        category="Fischer 26E / operations",
        title="Motor-out glide to the deployment floor",
        claim="42.0 km: glide from 3,200 m to fcs's 416 m deployment floor at L/D 15.10 (v1: 44.1 "
              "km to 150 m)",
        formula="R = (H - h_deploy) (L/D)max",
        source="glide geometry; fcs's 150 m floor (quoted)",
        citation_pages=["Fischer26E - Chapter FCS.md"],
        calc=lambda: (_pd().H_AGL_DESIGN - 416.5298) / (2 * math.sqrt(_e26_cruise()["cd0"] * _e26_cruise()["k"])) / 1000,
        expected=42.042, tolerance=0.15, unit="km",
        snapshot_of="fischer26e_fcs.H_DEPLOY_MIN (416.5 m, rev 7)",
    ),
    Claim(
        id="E26_FCS_TERRAIN_SLOPE",
        category="Fischer 26E / operations",
        title="Maximum terrain slope the aircraft can follow",
        claim="5.45 deg (9.5%) at cruise speed and full throttle (fcs publishes 5.45 deg)",
        formula="gamma = asin(RoC / V)",
        source="flight-path geometry; fcs's BEMT climb rate at cruise (quoted), V live",
        citation_pages=["Fischer26E - Chapter FCS.md"],
        calc=lambda: math.degrees(math.asin(1.903597 / _e26_cruise()["V"])),
        expected=5.447, tolerance=0.03, unit="deg",
        snapshot_of="fischer26e_fcs.CLIMB_DESIGN roc (1.904 m/s, rev 7)",
    ),
    Claim(
        id="E26_FCS_CLIMB_ENERGY_FLOOR",
        category="Fischer 26E / operations",
        title="Energy per metre of terrain-following climb",
        claim="fcs's 0.301 Wh per metre is 1.70x the potential-energy floor m g / 3600 = 0.177 Wh/m: "
              'the powertrain chain efficiency at climb',
        formula="(Wh/m) / (m g / 3600)",
        source="potential energy; fcs's WH_PER_M_CLIMB (quoted), MTOW live",
        citation_pages=["Fischer26E - Chapter FCS.md"],
        calc=lambda: 0.3005068 / (_pd().MTOW * G_STD / 3600),
        expected=1.6958, tolerance=0.01,
        snapshot_of="fischer26e_fcs.WH_PER_M_CLIMB (0.3005 Wh/m, rev 7)",
    ),
    Claim(
        id="E26_OPS_SORTIES_PER_DAY",
        category="Fischer 26E / operations",
        title="Sorties to hold one orbit for 24 h",
        claim="18.0 sorties a day at a 1.33 h relief interval (1.5 h on station less the "
              "handover)",
        formula="24 h / T_interval",
        source="ops's relief interval (quoted)",
        citation_pages=["Fischer26E - Chapter OPS.md"],
        calc=lambda: 86400.0 / 4800.0,
        expected=18.0, tolerance=0.01,
        snapshot_of="fischer26e_ops.T_INTERVAL_S (4,800 s)",
    ),
    Claim(
        id="E26_OPS_FLEET",
        category="Fischer 26E / operations",
        title="Four aircraft for continuous cover",
        claim="ceil(T_cycle / T_interval / availability) = ceil(13,262/4,800/0.75) = ceil(3.69) = 4"
              " (v1 at 4 h: 3)",
        formula="N = ceil(T_ac / T_int / A)",
        source="ops's cycle times (quoted)",
        citation_pages=["Fischer26E - Chapter OPS.md"],
        calc=lambda: math.ceil(13262.4988 / 4800.0 / 0.75),
        expected=4, tolerance=0.5, unit="aircraft",
        snapshot_of="fischer26e_ops.T_AC_CYCLE_S, T_INTERVAL_S, AVAIL_AIRCRAFT",
    ),
    Claim(
        id="E26_THERMAL_RUNAWAY_ENERGY",
        category="Fischer 26E / operations",
        title="Full-pack thermal-runaway heat release",
        claim="22.1 MJ = 4 kJ per nominal Wh x 5,530 Wh",
        formula="Q = 4 kJ/Wh E_nom",
        source="runaway heat class figure (ops, sys) on the live pack",
        citation_pages=["Fischer26E - Chapter OPS.md", "Fischer26E - Chapter SYS.md"],
        calc=lambda: 4.0 * _pd().E_NOMINAL_WH / 1000,
        expected=22.118, tolerance=0.05, unit="MJ",
    ),
    Claim(
        id="E26_IMPACT_KE_VD",
        category="Fischer 26E / operations",
        title="Uncontrolled impact energy (FHA)",
        claim="18.8 kJ at V_D against 0.79 kJ under the canopy",
        formula="KE = 1/2 m V_D^2",
        source="kinetic energy",
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: 0.5 * _pd().MTOW * _e26_speeds()["VD"] ** 2 / 1000,
        expected=18.842, tolerance=0.05, unit="kJ",
    ),
    Claim(
        id="E26_TR_SPOT_WELDS",
        category="Fischer 26E / manufacturing",
        title="Pack spot-weld time",
        claim="240 cells x 8 spots = 1,920 welds at 6 s = 3.20 h",
        formula="t = n 8 6 s",
        source="cell count live; weld schedule quoted from mfg",
        citation_pages=["Fischer26E - Chapter MFG.md"],
        calc=lambda: _pd().PACK["n"] * 8 * 6.0 / 3600,
        expected=3.20, tolerance=0.01, unit="h",
    ),
    Claim(
        id="E26_PACK_LINE_HOURS",
        category="Fischer 26E / manufacturing",
        title="Pack assembly line labour",
        claim="22.2 labour hours per 12S20P pack, summed over the eleven steps (v1's 288-cell pack: "
              "24.1); the spot-weld step is E26_TR_SPOT_WELDS's 3.20 h",
        formula="sum of step hours",
        source="mfg's pack-line table (quoted)",
        citation_pages=["Fischer26E - Chapter MFG.md"],
        calc=lambda: 2.1 + 2.1 + 1.05 + 1.00 + 1.20 + 3.20 + 2.00 + 3.00 + 1.50 + 3.00 + 2.00,
        expected=22.1500, tolerance=0.05, unit="h",
        snapshot_of="fischer26e_mfg.PACK_LINE step hours (22.150 h, rev 6)",
    ),

    # ───────────────────────────────────────── systems
    Claim(
        id="E26_HOTEL_SUM",
        category="Fischer 26E / systems",
        title="Hotel load",
        claim="183.5 W = 90 W base + 40 W cooled block + 43 W MANET radio, Tier B8 (replacing the 17.33 W relay placeholder) (continuous, climb "
              "included) + 3.84 W identification beacon and courier receive bank + 6.65 W DC/DC and"
              " duty-cycle correction, each cited from sys (rev 6; rev 4: 155.3 W; rev 3: 132.2 W)",
        formula="sum(HOTEL_ITEMS)",
        source="pd hotel table summed here",
        citation_pages=["Fischer26E - Chapter PD.md §1"],
        calc=lambda: sum(w for _, w, _s in _pd().HOTEL_ITEMS),
        expected=183.49, tolerance=0.01, unit="W",
    ),
    Claim(
        id="E26_RADIO_HORIZON",
        category="Fischer 26E / systems",
        title="Radio horizon to a 10 m GCS mast",
        claim="246 km from 3,200 m AGL on a 4/3 earth",
        formula="d = sqrt(2 k R h1) + sqrt(2 k R h2)",
        source="effective-earth geometry",
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: _e26_radio_horizon(_pd().H_AGL_DESIGN, 10.0) / 1000,
        expected=246.2, tolerance=0.3, unit="km",
    ),
    Claim(
        id="E26_TIER_A_HOP",
        category="Fischer 26E / mesh radio tiers (rev 5)",
        title="Tier A hop range at 10 dB margin",
        claim="16.4 km for a 1 W (30 dBm) 2.4 GHz radio with -102.5 dBm sensitivity (4 MHz BPSK 1/2, Microhard "
              "pMDDL2450 brochure) and 2 dBi omni at both ends: the rev 4 placeholder's 52 km was optimistic",
        formula="d = 10^(FSPL/20) c / (4 pi f), FSPL = P + 2G - 2L - S - M",
        source="pMDDL2450 brochure Rev 1.3.0 figures (quoted); Friis solved here",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.8"],
        calc=lambda: _e26_manet_range(30.0, 2.44e9, -102.5) / 1000,
        expected=16.4, tolerance=0.1, unit="km",
        snapshot_of="fischer26e_sys.RADIO_TIERS['A'] (30 dBm, 2.44 GHz, -102.5 dBm)",
    ),
    Claim(
        id="E26_TIER_B1_HOP",
        category="Fischer 26E / mesh radio tiers (rev 5)",
        title="Tier B (SC4400E class, 1 W) hop range at the lowest rate",
        claim="31.0 km at 30 dBm, 2.44 GHz and the 1.25 MHz sensitivity of -108 dBm (the datasheet's -102 dBm at 5 MHz less "
              "6 dB), 10 dB margin",
        formula="d = 10^(FSPL/20) c / (4 pi f)",
        source="Silvus SC4400E datasheet (quoted); Friis solved here",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.8"],
        calc=lambda: _e26_manet_range(30.0, 2.44e9, -102.0 - 10.0 * math.log10(5.0 / 1.25)) / 1000,
        expected=31.0, tolerance=0.2, unit="km",
        snapshot_of="fischer26e_sys.RADIO_TIERS['B1']",
    ),
    Claim(
        id="E26_TIER_B8_HOP",
        category="Fischer 26E / mesh radio tiers (rev 5)",
        title="Tier B at full power (SC4480, 8 W) hop range",
        claim="87.3 km at 39 dBm: nine dB more than 1 W, so 2.8 times the hop and a quarter of the aircraft per front",
        formula="d = 10^(FSPL/20) c / (4 pi f)",
        source="Silvus SC4400E datasheet, 8 W native (quoted); Friis solved here",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.8"],
        calc=lambda: _e26_manet_range(39.0, 2.44e9, -102.0 - 10.0 * math.log10(5.0 / 1.25)) / 1000,
        expected=87.3, tolerance=0.5, unit="km",
        snapshot_of="fischer26e_sys.RADIO_TIERS['B8']",
    ),
    Claim(
        id="E26_TIER_A_CHAIN_SHARE",
        category="Fischer 26E / mesh radio tiers (rev 5)",
        title="Starlink-free chain: each node's share of the hop to Delta",
        claim="108 kbit/s: the 1.51 Mbit/s 4 MHz BPSK 1/2 point shared by the 14 nodes a 100 km front takes at the 8.2 km "
              "n-1 spacing (half the 16.4 km hop), against the 11.2 Mbit/s a node's mapping product needs",
        formula="share = rate / (ceil(100 km / (hop/2)) + 1)",
        source="Tier A hop from E26_TIER_A_HOP; 1.51 Mbit/s CITED, pMDDL2450 brochure Rev 1.3.0 table, 4 MHz BPSK 1/2",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.8"],
        calc=lambda: 1.51e6 / (math.ceil(100.0 / (_e26_manet_range(30.0, 2.44e9, -102.5) / 2000.0)) + 1) / 1e3,
        expected=107.9, tolerance=0.5, unit="kbit/s",
    ),
    Claim(
        id="E26_TIER_B8_HOTEL",
        category="Fischer 26E / mesh radio tiers (rev 5)",
        title="Station hotel with the 8 W Silvus radio",
        claim='183.5 W: the converged hotel. Rev 6 carries Tier B8 in the aircraft, so the 43 W radio'
              " upper figure (12 V rail, 0.92) is a row of pd's hotel table and relay's overlay for "
              'the baseline tier is the aircraft itself (rev 5: 183.2 W as an overlay on the 17.33 W '
              'placeholder)',
        formula="H = sum(HOTEL_ITEMS), radio row 43 W",
        source="Silvus datasheet 8-43 W at 8 W TX (quoted); rail efficiency from sys (quoted)",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.8"],
        calc=lambda: sum(w for _, w, _s in _pd().HOTEL_ITEMS),
        expected=183.49, tolerance=0.05, unit="W",
        snapshot_of="fischer26e_relay.OVERLAY['B8']['hotel']",
    ),
    Claim(
        id="E26_TIER_A_HOTEL",
        category="Fischer 26E / mesh radio tiers (rev 5)",
        title="Station hotel of a Starlink-free Tier A airframe",
        claim='113.9 W: the Tier B8 hotel less the 43 W radio, plus the 8 W Tier A radio (both at the'
              " 12 V rail, 0.92), less the Starlink Mini's 30 W through its 0.95 converter (relay's "
              'overlay against the converged baseline)',
        formula="H = H_B8 + (8 - 43)/0.92 - 30/0.95",
        source="Tier A 8 W is ASSUMED from measured analogues (Microhard prints none); Starlink 30 W mean from layer 1 (quoted)",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.8"],
        calc=lambda: (sum(w for _, w, _s in _pd().HOTEL_ITEMS)
                      + (8.0 - _pd().RADIO_DC_W) / 0.92 - 30.0 / 0.95),
        expected=113.86, tolerance=0.05, unit="W",
        snapshot_of="fischer26e_relay.OVERLAY['A']['hotel']",
    ),
    Claim(
        id="E26_C2_LINK_RANGE",
        category="Fischer 26E / systems",
        title="C2 link-limited range",
        claim="164 km at 915 MHz, 1 W, 2/12 dBi, 200 kHz, 12 dB SNR and 10 dB fade margin, inside "
              "the 246 km horizon, so the link, not the earth, limits",
        formula="d = 10^(FSPL_max/20) c / (4 pi f)",
        source="free-space budget solved here; sys's link inputs (quoted)",
        citation_pages=["Fischer26E - Chapter SYS.md", "Fischer26E - Chapter FCS.md"],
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
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: _e26_cruise()["V"] ** 2 / (G_STD * math.tan(math.radians(20.0))),
        expected=112.67, tolerance=0.3, unit="m",
    ),
    Claim(
        id="E26_DOPPLER_AIRCRAFT",
        category="Fischer 26E / systems",
        title="Aircraft Doppler on the Ku uplink",
        claim="953 Hz at 14.25 GHz and 20.05 m/s",
        formula="df = f V / c",
        source="Doppler",
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: 14.25e9 * _e26_cruise()["V"] / C_LUM,
        expected=953.22, tolerance=2.0, unit="Hz",
    ),
    Claim(
        id="E26_LEO_SPEED",
        category="Fischer 26E / systems",
        title="Starlink shell orbital speed",
        claim="7,584 m/s at 550 km",
        formula="v = sqrt(g0 R^2 / (R + h))",
        source="circular orbit",
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: math.sqrt(G_STD * R_EARTH ** 2 / (R_EARTH + 550e3)),
        expected=7583.7, tolerance=1.0, unit="m/s",
        snapshot_of="fischer26e_sys.H_SAT (550 km shell), V_SAT",
    ),
    Claim(
        id="E26_DESCENT_GLIDE_TIME",
        category="Fischer 26E / operations",
        title="The glide-down is derived from the polar, not assumed (rev 6)",
        claim="1,849 s (30.8 min) from 3,200 m AGL: zero thrust, constant EAS at V_Cmax (1.3 x the cruise EAS), "
              "sink = V CD / CL on the drag polar at each height's density, integrated here in 50 m steps "
              "(pd: 100 m). Rev 5 booked 4 m/s (13.3 min) and the SITL sortie flew 39.5 min with the "
              "propeller folded at 1.9 m/s at the station: the assumed rate was 2.3x too fast",
        formula="t = sum dz / (V CD / CL),  V_EAS = 1.3 V_C,EAS,  CL = 2 m g / (rho V^2 S)",
        source="layer 1's polar (the design) and this file's ISA; quadrature rebuilt here",
        citation_pages=["Fischer26E - Chapter PD.md §5", "Fischer26E - Chapter OPS.md", "Fischer26E - Chapter ARDU.md"],
        calc=lambda: _e26_descent_s(),
        expected=1848.1, tolerance=2.0, unit="s",
    ),
    Claim(
        id="E26_DESCENT_ENERGY",
        category="Fischer 26E / operations",
        title="Energy of the glide-down: the hotel load for the glide's time (rev 6)",
        claim="94.2 Wh = 183.5 W hotel x 30.8 min, nothing drawn by the motor (throttle off, prop folded): "
              "rev 5 booked 35 Wh on 4 m/s, the SITL sortie measured 147 Wh on a 39.5 min descent",
        formula="E_desc = hotel x t_desc",
        source="hotel from pd's table (live); t_desc this file's polar glide",
        citation_pages=["Fischer26E - Chapter PD.md §5"],
        calc=lambda: _pd().HOTEL_W * _e26_descent_s() / 3600.0,
        expected=94.2, tolerance=0.3, unit="Wh",
    ),
    Claim(
        id="E26_SORTIE_CLOCK",
        category="Fischer 26E / systems",
        title="Sortie flight-hours",
        claim='2.75 h per sortie: cool-down, launch, 30.2 min climb, 1.5 h station, 30.8 min '
              'glide-down at V_Cmax (polar-derived, rev 6; rev 5 booked 13.3 min), post-landing',
        formula="sum of phases",
        source="layer 1's climb time (live) + sys's phase times",
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: _e26_sortie_hours(),
        expected=2.7505, tolerance=0.01, unit="h",
    ),
    Claim(
        id="E26_FHA_CATASTROPHIC_RATE",
        category="Fischer 26E / systems",
        title="Recovery demanded every flight: the catastrophic rate",
        claim="A 1% chute failure per demand on a 2.75 h sortie is 3.64e-3 per flight hour against "
              "a 1e-6 objective: the short sortie raises the rate",
        formula="lambda = P_fail / T_sortie",
        source="FHA arithmetic; 1% per demand (sys ASSUMED)",
        citation_pages=["Fischer26E - Chapter SYS.md"],
        calc=lambda: 0.01 / _e26_sortie_hours() * 1000,
        expected=3.636, tolerance=0.01, unit="1e-3 /FH",
    ),

    # ───────────────────────────────────────── environment
    Claim(
        id="E26_CRYO_COP_M40",
        category="Fischer 26E / environment",
        title="Cryocooler COP at the -40 C corner",
        claim="10% of Carnot between 80 K and a -25 C rejection (ambient + 15 K) is 0.0476",
        formula="COP = 0.1 T_c / (T_rej - T_c)",
        source="Carnot fraction; T_amb,min live",
        citation_pages=["Fischer26E - Chapter ENV.md"],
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
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: 0.1 * 80.0 / (_pd().T_AMB_MAX + 273.15 + 15.0 - 80.0),
        expected=0.03099, tolerance=0.0002,
    ),
    Claim(
        id="E26_PACK_WARMUP_FLOOR",
        category="Fischer 26E / environment",
        title="Pack warm-up from -40 C: the cells alone",
        claim="Warming 14.88 kg of cells from -40 to +5 C at 1 kJ/kg K needs 186 Wh, 88% of env's "
              '211.6 Wh ground-power warm-up (the rest is enclosure and losses)',
        formula="m_cells c_p dT / 3600 / E_env",
        source="sensible heat; cells live; env's warm-up energy (quoted)",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: _pd().PACK["m_cells"] * 1000.0 * (5.0 - _pd().T_AMB_MIN) / 3600 / 211.6436,
        expected=0.8788, tolerance=0.005,
        snapshot_of="fischer26e_env.WARMUP E_wh (211.64 Wh, rev 6)",
    ),
    Claim(
        id="E26_BAY_UA",
        category="Fischer 26E / environment",
        title="Avionics bay conductance: 5 mm foam box around the Jetson and the Cube (rev 7)",
        claim="UA = 0.251 W/K for a 123 x 165 x 60 mm bay (parts' dimensions CITED, 10 mm clearance ASSUMED) in a 5 mm "
              "closed-cell foam wall (k 0.035) and a 5 W/m^2 K outside film; the bare box would give 0.374 W/K",
        formula="UA = sum over the 6 faces of 1 / (t / (k sqrt(A_in A_out)) + 1 / (h A_out))",
        source="six face panels in parallel (env takes one mean area for the box); k, h as env's K_FOAM, H_IN_NAT",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: _e26_bay_ua(),
        expected=0.2509, tolerance=0.002, unit="W/K",
        snapshot_of="fischer26e_env JETSON_BOX_M, CUBE_STACK_M (research/r6 rows 1f, 2a), BAY_CLEARANCE_M, BAY_FOAM_T, K_FOAM, H_IN_NAT (rev 7)",
    ),
    Claim(
        id="E26_BAY_FLIGHT_AIR",
        category="Fischer 26E / environment",
        title="The bay's own dissipation holds its air above the Cube's floor: in-flight heater zero (rev 7)",
        claim="20 W (pd's Jetson 15 + flight controller 5) through 0.251 W/K lifts the bay air 79.7 K above the pod air: "
              "+46.6 C at the adopted -40 C corner (pod air -33.1 C), +40.8 C at the mountain station (-38.9 C), against a "
              "-5 C floor (Cube -10 C + 5 K) and a +50 C ceiling (Cube +55 C - 5 K): inside by 3.4 K at the warmer case",
        formula="T_bay = T_pod + (P_Jetson + P_FC) / UA;  heater = max(0, UA (T_floor - T_pod) - P)",
        source="pd's hotel lines read live; the bay UA derived here; pod air quoted from env's pod network",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: E26_BAY_POD_AIR_C[0] + _e26_bay_dissipation_w() / _e26_bay_ua(),
        expected=46.64, tolerance=0.3, unit="C",
        snapshot_of="fischer26e_env pod air at the adopted corner (-33.07 C) and the mountain station (-38.93 C), Cube floor -10 C and ceiling +55 C (r6 row 2c), margin 5 K",
    ),
    Claim(
        id="E26_BAY_FLOOR_NOT_BINDING",
        category="Fischer 26E / environment",
        title="The floor does not ask for foam: the largest conductance that needs no heater exceeds the bare box's (rev 7)",
        claim="UA_max = 20 W / (-5 C + 38.9 C) = 0.589 W/K at the colder pod air; the bare box (outside film alone) is 0.374 W/K, "
              "1.58x inside it: the cold flight is ceiling-limited, not foam-limited, so the wall is the thinnest buildable",
        formula="UA_max / UA_bare = [P / (T_floor - T_pod)] / (h A_in)",
        source="this file's bay inside area and pd's hotel lines; pod air quoted from env",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: (_e26_bay_dissipation_w() / (E26_BAY_FLOOR_C + E26_BAY_MARGIN_K - E26_BAY_POD_AIR_C[1])) / _e26_bay_ua(0.0),
        expected=1.575, tolerance=0.02,
        snapshot_of="fischer26e_env pod air at the mountain station (-38.93 C), Cube floor -10 C (r6 row 2c), margin 5 K",
    ),
    Claim(
        id="E26_BAY_WARMUP_POWER",
        category="Fischer 26E / environment",
        title="Bay warm-up from the -40 C soak: the closed-form two-node film power (rev 7)",
        claim="18.3 W of film brings pd's 0.25 + 0.20 kg of parts (900 J/kg K, ASSUMED) from -40 C to -5 C in 30 min through the "
              "bay's film and radiation coupling (tau 18 min, linearised) and the 5 mm wall, the soak air as the sink; env integrates the "
              "same network with the radiation re-linearised each step",
        formula="P = U (T1 - T0) / (1 - exp(-t / tau)),  tau = C (G + U) / (G U)",
        source="first-order closed form on constant G; env's Euler integration is the second implementation of the same network",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: _e26_bay_warmup_power(),
        expected=18.34, tolerance=0.6, unit="W",
        snapshot_of="fischer26e_env BAY_EPS_PARTS 0.80, EPS_SKIN 0.90, BAY_CP_PARTS 900, install film 0.30 kg/m^2 (rev 7)",
    ),
    Claim(
        id="E26_BAY_WARMUP_ENERGY_FLOOR",
        category="Fischer 26E / environment",
        title="Bay warm-up energy: the parts' sensible heat is the floor of env's ground energy (rev 7)",
        claim="Warming pd's 0.45 kg of parts from -40 to -5 C at 900 J/kg K takes 3.9 Wh, 43% of env's 9.2 Wh from ground power "
              "(the rest warms the film and air and leaks through the wall)",
        formula="m c_p dT / 3600 / E_env",
        source="sensible heat; masses live from pd; env's warm-up energy (quoted)",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: (_pd().JETSON_MASS + _pd().FC_MASS) * E26_BAY_CP * (E26_BAY_FLOOR_C + E26_BAY_MARGIN_K + 40.0) / 3600.0 / 9.1721,
        expected=0.4296, tolerance=0.01,
        snapshot_of="fischer26e_env BAY_WARMUP E_wh (9.17 Wh, rev 7)",
    ),
    Claim(
        id="E26_BAY_MASS_AND_HEATER_ROW",
        category="Fischer 26E / mass",
        title="The bay's 0.037 kg moves the heater row: pd.HEATER_MASS carries it (rev 7)",
        claim="Foam (outer less inner volume x 35 kg/m^3) 0.014 kg + film (0.30 kg/m^2 x the inside faces) 0.022 kg = 0.0368 kg; with "
              "pitot 0.025, window 0.020, turret film 0.030 and controller 0.060 kg the heater row is 0.1718 kg = pd.HEATER_MASS "
              "(rev 6: 0.1350 kg without the bay)",
        formula="m_row = m_other + m_foam + m_film;  m_row - pd.HEATER_MASS = 0",
        source="geometry and densities rebuilt here; pd.HEATER_MASS live; env's class-figure rows quoted",
        citation_pages=["Fischer26E - Chapter ENV.md", "Fischer26E - Chapter MASS.md"],
        calc=lambda: E26_BAY_OTHER_HEATER_KG + _e26_bay_mass_kg() - _pd().HEATER_MASS,
        expected=0.0, tolerance=0.0006, unit="kg",
        snapshot_of="fischer26e_env PITOT/WINDOW/TURRET/CTRL heater masses (0.025 + 0.020 + 0.030 + 0.060 kg) and install's foam/film densities",
    ),
    Claim(
        id="E26_BAY_HOT_CHECK",
        category="Fischer 26E / negative findings",
        title="The closed bay does NOT close on the hot side: R-ENV-12 (rev 7)",
        claim="In the +50 C day's cruise the pod air is +32.7 C; 20 W through 0.251 W/K puts the bay air at +112 C against the Cube's "
              "+55 C (Jetson TTP +80 C): a switched path of 1.16 W/K or more is needed, 4.6x the closed bay. Not sized in this package",
        formula="T_bay = T_pod,hot + P / UA;  UA_open >= P / (T_ceiling - T_pod,hot)",
        source="bay UA and pd's dissipation derived here; hot pod air quoted from env's pod_air_hot",
        citation_pages=["Fischer26E - Chapter ENV.md"],
        calc=lambda: E26_BAY_POD_AIR_HOT_C + _e26_bay_dissipation_w() / _e26_bay_ua(),
        expected=112.4, tolerance=1.0, unit="C",
        snapshot_of="fischer26e_env pod air in the hot cruise (+32.71 C), Cube ceiling +55 C (r6 row 2c)",
    ),
    Claim(
        id="E26_LAM_UD_MODULUS",
        category="Fischer 26E / environment",
        title="Wet-laid UD modulus by the rule of mixtures",
        claim="E1 = 0.92 (0.45 x 230 + 0.52 x 3) GPa = 96.7 GPa (lam), 1.7% above layer 2's 95",
        formula="E1 = eta (Vf Ef + (1 - Vf - Vv) Em)",
        source="rule of mixtures; lam's fibre/resin inputs (quoted)",
        citation_pages=["Fischer26E - Chapter LAM.md"],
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
        citation_pages=["Fischer26E - Chapter LAM.md"],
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
    # --- Fischer 26E / relay-only airframe (rev 6) ---
    Claim(
        id="E26_RO_HOTEL_A",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Station hotel of the relay-only Tier A airframe",
        claim="71.3 W: Tier A's mapping hotel (113.9 W) less the camera path, 40 W at its loads (25 W cryocooler, "
              "5 W gimbal electronics, 10 W stabilisation motors) through the 24 V converter at 0.94",
        formula="H = 183.5 + (8 - 43)/0.92 - 30/0.95 - 40/0.94",
        source="pd.HOTEL_ITEMS summed here; radio draw and rail efficiencies quoted from sys",
        citation_pages=["Fischer26E - Chapter RO.md §1"],
        calc=lambda: _e26_ro_hotel("A"),
        expected=71.31, tolerance=0.05, unit="W",
        snapshot_of="fischer26e_sys.RADIO_TIERS['A'] (8 W, ASSUMED there on analogues), RAILS_BASE['24V'] 0.94, relay.RELAY_ONLY_T['A']",
    ),
    Claim(
        id="E26_RO_HOTEL_B1",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Station hotel of the relay-only Tier B (1 W) airframe",
        claim="120.0 W: the 24 W Silvus draw at the 12 V rail, the Starlink kept, the camera path removed",
        formula="H = 183.5 + (24 - 43)/0.92 - 40/0.94",
        source="pd.HOTEL_ITEMS summed here; radio draw and rail efficiencies quoted from sys",
        citation_pages=["Fischer26E - Chapter RO.md §1"],
        calc=lambda: _e26_ro_hotel("B1"),
        expected=120.28, tolerance=0.05, unit="W",
        snapshot_of="fischer26e_sys.RADIO_TIERS['B1'] (24 W), RAILS_BASE['24V'] 0.94, relay.RELAY_ONLY_T['B1']",
    ),
    Claim(
        id="E26_RO_MTOW_A",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Relay-only Tier A aircraft: converged mass at 1.5 h",
        claim="41.10 kg against 57.46 kg for the baseline airframe converged at the same tier: no turret row (3.97 kg), no turret drag, "
              "no Starlink, the 8 W radio and the 71.3 W hotel, wing at the launcher-bounded loading, the pack and the "
              "recovery re-sized by the loop. The weight statement is summed here and the mission energy rebuilt from "
              "pd's drag polar, motor and propeller functions (not pd.size_design)",
        formula="m = sum(rows(S = m/(W/S), m_pack = E_req/Wh_kg)); E_req = (E_climb + P_cr t + H t_desc)(1 + reserve)",
        source="second implementation of the fixed point; pd drag_polar(gimbal=False), shaft_power_available, electric_power_for",
        citation_pages=["Fischer26E - Chapter RO.md §2"],
        calc=lambda: _e26_ro_size("A")[0],
        expected=41.10, tolerance=0.05, unit="kg",
        snapshot_of="fischer26e_sys.RADIO_TIERS['A'] mass, env turret-heater rows (0.02 + 0.03 kg), via the helpers",
    ),
    Claim(
        id="E26_RO_MTOW_B1",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Relay-only Tier B (1 W) aircraft: converged mass at 1.5 h",
        claim="47.54 kg: Starlink and its drag kept, the 24 W radio, the 120.3 W hotel; against 64.10 kg for the "
              "baseline airframe re-converged at the same tier",
        formula="as E26_RO_MTOW_A",
        source="second implementation of the fixed point",
        citation_pages=["Fischer26E - Chapter RO.md §2"],
        calc=lambda: _e26_ro_size("B1")[0],
        expected=47.54, tolerance=0.05, unit="kg",
        snapshot_of="fischer26e_sys.RADIO_TIERS['B1'] mass, env turret-heater rows, via the helpers",
    ),
    Claim(
        id="E26_RO_SNOWBALL",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="What a kilogram of payload costs the converged aircraft",
        claim="3.2 kg of converged mass per kilogram of payload on the baseline: the pack, the wing, the tail, the motor "
              "and the recovery all grow with it. The relay-only aircraft is 13 kg lighter from the turret mass alone "
              "(4.02 kg with its heaters)",
        formula="d(m)/d(payload) = 1 / (1 - d(empty)/dm), by a central difference on the loop of E26_RO_MTOW_B1 with a "
                "kg of payload added to the avionics row",
        source="second implementation; payload carried as an extra row of the weight statement",
        citation_pages=["Fischer26E - Chapter RO.md §3"],
        calc=lambda: _e26_ro_snowball(),
        expected=3.2, tolerance=0.1, unit="kg/kg",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_HOLD_KG_PER_H_A",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Relay-only Tier A: kg per hour of station time, 1.5 to 2 h",
        claim="12.8 kg per hour (47.52 kg at 2 h against 41.10 kg at 1.5 h); the third hour costs more (18.5 kg per hour)",
        formula="(m(2.0 h) - m(1.5 h)) / 0.5 h, both converged",
        source="second implementation of the fixed point at two holds",
        citation_pages=["Fischer26E - Chapter RO.md §5"],
        calc=lambda: (_e26_ro_size("A", 2.0)[0] - _e26_ro_size("A", 1.5)[0]) / 0.5,
        expected=12.83, tolerance=0.1, unit="kg/h",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_CG_SHIFT",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="The CG moves aft when the turret leaves the belly",
        claim="+0.113 MAC on the full-set weight statement: the 3.97 kg ball at 0.22 m is the most forward mass",
        formula="dx = (M x - m_t x_t)/(M - m_t) - x, over MAC",
        source="pd.MASS_ITEMS rows by name; centroid arithmetic here",
        citation_pages=["Fischer26E - Chapter RO.md §4"],
        calc=lambda: _e26_ro_cg_shift_mac(),
        expected=0.113, tolerance=0.004, unit="MAC",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_SM_BEYOND_GATE",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Static margin of the frozen airframe without the turret (most-aft fit)",
        claim="0.026 MAC on the worst Tier A no-Starlink fit (masts off) with the pack at pd.X_PACK_C: BELOW the 0.05 aft gate "
              "(baseline +0.071 with the turret). FINDING: the turret cannot be unbolted from the frozen airframe",
        formula="SM = x_np - (x_cg - x_LE)/MAC, x_cg from the rows less the turret",
        source="pd.MASS_ITEMS and pd.neutral_point",
        citation_pages=["Fischer26E - Chapter RO.md §4"],
        calc=lambda: _e26_ro_sm_no_turret(),
        expected=0.026, tolerance=0.003, unit="MAC",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_BALLAST",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Nose ballast that restores the margin if the pack stays where it is",
        claim="1.25 kg at 0.05 m on the most-aft fit (0.7 kg to the bare gate); pack relocation of about 0.10 m forward does it "
              "at no mass",
        formula="b = M (c - c_t)/(c_t - c_b)",
        source="CG moment balance on pd.MASS_ITEMS less the turret and the Starlink",
        citation_pages=["Fischer26E - Chapter RO.md §4"],
        calc=lambda: _e26_ro_ballast_kg(),
        expected=1.25, tolerance=0.1, unit="kg",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_LAUNCH_KE_A",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Launch energy of the relay-only Tier A aircraft at the worst field",
        claim="6.3 kJ at 17.5 m/s exit speed (10.0 kJ for the mapping baseline): the wing loading rule fixes the exit "
              "speed, so the energy scales with the mass; inside the 26-M rail's 10.5 kJ read as kinetic energy",
        formula="KE = 0.5 m (1.2 sqrt(2 (W/S) g/(rho CLmax)))^2",
        source="pd.WS_DESIGN, pd.RHO_LAUNCH_CORNER, pd.CLMAX_3D; mass from E26_RO_MTOW_A",
        citation_pages=["Fischer26E - Chapter RO.md §7"],
        calc=lambda: _e26_ro_ke_corner_kj("A"),
        expected=6.32, tolerance=0.15, unit="kJ",
        snapshot_of="",
    ),
    Claim(
        id="E26_RO_SORTIES_2H",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Sorties to hold one station for 24 h at a 2 h hold",
        claim="13.1 per station-day (18 at 1.5 h): the interval between launches is the hold less the 10 min handover",
        formula="n = 24 h / (T_hold - 10 min)",
        source="ops handover (quoted), arithmetic here",
        citation_pages=["Fischer26E - Chapter RO.md §6"],
        calc=lambda: 24.0 * 3600.0 / (2.0 * 3600.0 - 600.0),
        expected=13.09, tolerance=0.02, unit="sorties",
        snapshot_of="fischer26e_ops.T_HANDOVER_S = 600 s",
    ),
    Claim(
        id="E26_RO_TURRET_PRICE_SHARE",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Share of the baseline first-unit price that is the turret row",
        claim="44% at the low end (0.438): EUR 26,400 of the EUR 60,318 first unit (the cooled core with its cryocooler is inside "
              "that price); 51% at the high end (EUR 72,000 of 141,608)",
        formula="GIMBAL_EUR[0] / UNIT_T1_LO",
        source="mfg bands (quoted)",
        citation_pages=["Fischer26E - Chapter RO.md §8"],
        calc=lambda: 26400.0 / 60318.1,
        expected=0.438, tolerance=0.002, unit="",
        snapshot_of="fischer26e_mfg.GIMBAL_EUR[0] 26,400 and UNIT_T1_LO 60,318.1 (option A, baseline tier B8)",
    ),
    Claim(
        id="E26_RO_ATTRITION_A",
        category="Fischer 26E / relay-only airframe (rev 6)",
        title="Attrition per station-day of a Tier A relay-only unit at 5% loss per sortie",
        claim="EUR 15,749 at the low end of the re-sized option D band (EUR 17,461): 18 sorties x 5% x unit price",
        formula="18 x 0.05 x 17,461",
        source="mfg attrition rule; unit price quoted from fischer26e_ro",
        citation_pages=["Fischer26E - Chapter RO.md §9"],
        calc=lambda: 18.0 * 0.05 * 17460.64,
        expected=15714.6, tolerance=5.0, unit="EUR/day",
        snapshot_of="fischer26e_ro.PRICE['A']['D_re']['lo'] (EUR 17,460.6, UA labour)",
    ),
    # ── revision 8: denial, wind, the antenna in the orbit, modes, the flight-test plan
    Claim(
        id="E26_NAV_DR_STATION",
        category="Fischer 26E / navigation under denial (rev 8)",
        title="Unaided dead reckoning over the 1.5 h station",
        claim="9,197 m 1-sigma: fcs's 1.5 m/s wind change, 2% of TAS and 2 deg of heading RSS at the live cruise TAS, times 5,400 s",
        formula="sqrt(1.5^2 + (0.02 V)^2 + (V 2 deg)^2) x 5400",
        source="fcs section 8's velocity error (its three inputs ASSUMED there), integrated linearly (nav section 2)",
        citation_pages=["Fischer26E - Chapter NAV.md §2"],
        calc=lambda: _e26_dr_sigma(_pd().T_ONSTATION_REQ * 3600.0),
        expected=9197.3, tolerance=3.0, unit="m",
        snapshot_of="fischer26e_fcs SIGMA_WIND_DR 1.5, SIGMA_TAS_FRAC 0.02, SIGMA_HDG_MAG_DEG 2.0 (ASSUMED there)",
    ),
    Claim(
        id="E26_NAV_CRPA_STANDOFF_100W",
        category="Fischer 26E / navigation under denial (rev 8)",
        title="Stand-off at which a 100 W jammer denies L1 through a 30 dB CRPA null",
        claim="4.03 km: free-space J/S = 70 dB tolerated (40 dB tracking + 30 dB null), S_min -158.5 dBW, 0 dBi toward the jammer",
        formula="FSPL(d) = 10 log 100 + 0 + 158.5 - 70; d = 10^((FSPL - 20 log f + 147.55)/20)",
        source="ICD-GPS-200 minimum received power; Friis free-space loss at L1 (nav section 3c)",
        citation_pages=["Fischer26E - Chapter NAV.md §3c"],
        calc=lambda: _e26_js_standoff_m(100.0, 40.0 + 30.0) / 1e3,
        expected=4.029, tolerance=0.01, unit="km",
        snapshot_of="fischer26e_nav JS_TRACK_DB 40, CRPA_NULL_DB 30, G_RX_L1_DBI 0 (ASSUMED there); S_MIN_DBW cited",
    ),
    Claim(
        id="E26_NAV_GLIDE_CREDIT_10MS",
        category="Fischer 26E / navigation under denial (rev 8)",
        title="Ground distance the booked glide-down covers into a 10 m/s headwind",
        claim="25.1 km: layer 1's 30.8 min glide at V_Cmax EAS, TAS at the descent's mean density ratio, less 10 m/s",
        formula="t_desc x (V_desc_EAS / sqrt((sigma_cr + 1)/2) - 10)",
        source="pd.MISSION (live) and the mean-density conversion nav uses (section 6)",
        citation_pages=["Fischer26E - Chapter NAV.md §6"],
        calc=lambda: _e26_glide_ground_m(10.0) / 1e3,
        expected=25.06, tolerance=0.05, unit="km",
    ),
    Claim(
        id="E26_WIND_HOLD_CRUISE",
        category="Fischer 26E / wind aloft (rev 8)",
        title="Wind the aircraft is credited with holding a ground-fixed orbit in at cruise",
        claim="15.0 m/s: 0.75 x the live cruise TAS (the hold fraction ASSUMED in wind)",
        formula="0.75 x V_cruise",
        source="wind section 1",
        citation_pages=["Fischer26E - Chapter WIND.md §1"],
        calc=lambda: 0.75 * _e26_cruise()["V"],
        expected=15.04, tolerance=0.02, unit="m/s",
        snapshot_of="fischer26e_wind WIND_HOLD_FRAC 0.75 (ASSUMED there)",
    ),
    Claim(
        id="E26_WIND_ORBIT_STATION_H",
        category="Fischer 26E / wind aloft (rev 8)",
        title="Station time on the 20 deg orbit against layer 1's level-flight books",
        claim="1.507 h: the station energy over the cruise point re-evaluated at n = 1/cos 20 deg, against 1.595 h level (wind's upstream finding)",
        formula="(E_usable/(1+r) - E_climb - E_desc) / P(m x 1/cos 20 deg)",
        source="layer 1's polar at the orbit's load factor; pd.MISSION energies (live)",
        citation_pages=["Fischer26E - Chapter WIND.md §1", "Fischer26E - Chapter WIND.md §8"],
        calc=lambda: (_pd().E_USABLE_WH / (1.0 + _pd().RESERVE_FRAC) - _pd().MISSION["E_climb"] - _pd().MISSION["E_desc"]) / _e26_orbit_power_w(20.0),
        expected=1.5069, tolerance=0.002, unit="h",
        snapshot_of="fischer26e_sys ORBIT_BANK_DEG 20 (ASSUMED there)",
    ),
    Claim(
        id="E26_WIND_JAN_HOLD_PLACEHOLDER",
        category="Fischer 26E / wind aloft (rev 8)",
        title="P(hold at cruise) in January over eastern Ukraine on the PLACEHOLDER climatology",
        claim="70.9%: Weibull k 2 with a 12.0 m/s mean, evaluated at the 15.04 m/s hold wind; a placeholder, not a climatology (R-WIND-2)",
        formula="1 - exp(-(w / (mean / Gamma(1.5)))^2)",
        source="wind section 4; the mean is a PLACEHOLDER to be replaced from ERA5",
        citation_pages=["Fischer26E - Chapter WIND.md §4"],
        calc=lambda: _e26_weibull_below(0.75 * _e26_cruise()["V"], 12.0),
        expected=0.7088, tolerance=0.002, unit="",
        snapshot_of="fischer26e_wind CLIMATOLOGY_MEAN_MS[Ukraine][Jan] 12.0 (PLACEHOLDER), WEIBULL_K 2, WIND_HOLD_FRAC 0.75",
    ),
    Claim(
        id="E26_RELAY_DIPOLE_LOSS_20DEG",
        category="Fischer 26E / mesh (rev 8)",
        title="Worst-point antenna loss in the 20 deg station orbit at the disk's edge",
        claim="4.04 dB: a half-wave dipole on the body z axis, banked 20 deg, seen by a user 2.1 deg below the horizon, plus a 3 dB shadow over 60 deg under the high wing",
        formula="10 log(g(level)/g(banked)) + shadow; g = (cos(pi/2 cos th)/sin th)^2",
        source="Balanis 4-64; relay section 3.9 (shadow and sector ASSUMED)",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.9"],
        calc=lambda: _e26_worst_dipole_loss_db(20.0, math.degrees(math.atan2(_pd().H_AGL_DESIGN - 15.0, 54772.3))),
        expected=4.039, tolerance=0.02, unit="dB",
        snapshot_of="fischer26e_relay ANT_SHADOW_DB 3, ANT_SHADOW_SECTOR_DEG 60, MAST_H_M 15, R_GND_PATTERN_STATION_M 54,772 m (rev 8)",
    ),
    Claim(
        id="E26_RELAY_STANDOFF_N1_ZERO",
        category="Fischer 26E / mesh (rev 8)",
        title="Stand-off behind the line at which a lost node's gap keeps no reach beyond the line",
        claim="75.6 km: the n-1 depth sqrt(r^2 - s^2) of the baseline mesh row (r 87.35 km, s 43.67 km)",
        formula="sqrt(r_gnd^2 - s_design^2)",
        source="relay 3.7's row, restated in 3.10",
        citation_pages=["Fischer26E - Chapter RELAY.md §3.10"],
        calc=lambda: math.sqrt(87347.6 ** 2 - 43673.8 ** 2) / 1e3,
        expected=75.645, tolerance=0.01, unit="km",
        snapshot_of="fischer26e_relay MESH[0] r_gnd 87,347.6 m, s_design 43,673.8 m (rev 8 baseline B8)",
    ),
    Claim(
        id="E26_MODES_ARMING_CHECK",
        category="Fischer 26E / flight-controller behaviour (rev 8)",
        title="ARMING_CHECK for operations: every check except GPS lock, GPS configuration and RC",
        claim="28598 = 2+4+16+32+128+256+512+1024+2048+8192+16384 (the ArduPilot bitmask, cited)",
        formula="sum of the named bits",
        source="ArduPilot ARMING_CHECK parameter documentation; modes section 4",
        citation_pages=["Fischer26E - Chapter MODES.md §4"],
        calc=lambda: float(2 + 4 + 16 + 32 + 128 + 256 + 512 + 1024 + 2048 + 8192 + 16384),
        expected=28598.0, tolerance=0.0, unit="",
        snapshot_of="ArduPilot ARMING_CHECK bit values (cited facts, re-checked by R-MODES-7)",
    ),
    Claim(
        id="E26_FTP_P_LOSS",
        category="Fischer 26E / flight-test plan (rev 8)",
        title="Probability of losing an aircraft during the planned test programme",
        claim="28.7%: 1 - exp(-lambda t) at sys's catastrophic rate 3.65e-3/FH over 92.8 planned hours (counts ASSUMED)",
        formula="1 - exp(-3.6525e-3 x 92.80)",
        source="sys FHA sum; ftp section 8",
        citation_pages=["Fischer26E - Chapter FTP.md §8"],
        calc=lambda: 1.0 - math.exp(-3.6525e-3 * 92.80),
        expected=0.2875, tolerance=0.001, unit="",
        snapshot_of="fischer26e_sys LAMBDA_CAT 3.6525e-3/FH (rev 7 FHA), fischer26e_ftp HOURS 92.80 h (ASSUMED counts)",
    ),
    # ── revision 9: anti-jamming
    Claim(
        id="E26_AJ_JS_TOLERANCE_BASE",
        category="Fischer 26E / anti-jamming (rev 9)",
        title="J/S tolerance of the baseline mesh hop at the disk edge",
        claim="-0.47 dB: with the lowest operating point's sensitivity 0.01 dB above the noise floor (SNR_req from sys's derived "
              "-108.02 dBm at 1.25 MHz, NF 5 dB) and 9.994 dB of margin, S/(N+J) = SNR_req gives J/S = 10 log(10^(-SNR/10) - 10^(-(margin+SNR)/10))",
        formula="10 log10(10^(-0.0103/10) - 10^(-(9.994+0.0103)/10))",
        source="aj section 1",
        citation_pages=["Fischer26E - Chapter AJ.md §1"],
        calc=lambda: 10.0 * math.log10(10.0 ** (-0.0103 / 10.0) - 10.0 ** (-(9.994 + 0.0103) / 10.0)),
        expected=-0.4685, tolerance=0.002, unit="dB",
        snapshot_of="fischer26e_aj BASE_AC margin 9.994 dB (relay's disk edge on B8, rev 8); SNR_req 0.0103 dB (sys's derived point)",
    ),
    Claim(
        id="E26_AJ_A2A_STANDOFF_100W",
        category="Fischer 26E / anti-jamming (rev 9)",
        title="Stand-off at which a 100 W jammer breaks the air-to-air hop at the design spacing",
        claim="124.8 km: S -92.0 dBm at 43.67 km, J_max -92.12 dBm (J/S -0.12 dB), 0 dBi toward the jammer, free space at 2.44 GHz",
        formula="FSPL(d) = 50 dBm + 0 - (-92.12); d = 10^((FSPL - 20 log f + 147.55)/20)",
        source="aj section 1; Friis at the mesh band",
        citation_pages=["Fischer26E - Chapter AJ.md §1"],
        calc=lambda: 10.0 ** ((50.0 + 92.12 - 20.0 * math.log10(2.44e9) + 147.55) / 20.0) / 1e3,
        expected=124.8, tolerance=0.4, unit="km",
        snapshot_of="fischer26e_aj BASE_A2A J_max -92.12 dBm (sys B8 points, relay spacing 43,674 m, rev 8); G_RX_TOWARD_JAMMER_DBI 0 (ASSUMED)",
    ),
    Claim(
        id="E26_AJ_L5_STANDOFF_100W",
        category="Fischer 26E / anti-jamming (rev 9)",
        title="Bare-antenna GNSS denial stand-off on L5 against a 100 W narrowband jammer",
        claim="25.3 km: nav's L1 figure (127.4 km at J/S 40 dB) with 11.5 dB more tolerance (1.5 dB power, 10 dB chipping rate) "
              "and the L5 wavelength (1176.45 / 1575.42)",
        formula="d_L1(J/S 40 + 11.5) x f_L5 / f_L1",
        source="IS-GPS-705 minimum power and chipping rate (cited); aj section 3",
        citation_pages=["Fischer26E - Chapter AJ.md §3"],
        calc=lambda: _e26_js_standoff_m(100.0, 40.0 + 11.5) * (1176.45e6 / 1575.42e6) / 1e3,
        expected=25.32, tolerance=0.05, unit="km",
        snapshot_of="fischer26e_nav JS_TRACK_DB 40 (ASSUMED); L5 advantages 1.5 + 10 dB (cited)",
    ),
    Claim(
        id="E26_AJ_FIT_STATION_COST",
        category="Fischer 26E / anti-jamming (rev 9)",
        title="Station time the recommended anti-jamming fit costs",
        claim="-4.1 min: 0.748 kg and 13.8 W (rev 10 fit: 5.8 GHz second radio in place of L-band) on the live aircraft through pd.endurance_at",
        formula="endurance_at(m + 0.748, hotel + 13.8) - endurance_at(m, hotel)",
        source="aj section 6 (fit masses and powers ASSUMED class figures); pd's endurance (live)",
        citation_pages=["Fischer26E - Chapter AJ.md §6"],
        calc=lambda: (_pd().endurance_at(_pd().FIELD_ELEV_DESIGN, 0.0, _pd().MTOW + 0.748, _pd().HOTEL_W + 13.75)[0]
                      - _pd().endurance_at(_pd().FIELD_ELEV_DESIGN)[0]) * 60.0,
        expected=-4.121, tolerance=0.05, unit="min",
        snapshot_of="fischer26e_aj FIT_KG 0.748, FIT_W 13.75 (ASSUMED class figures, rev 10 fit)",
    ),
    # ── revision 10: the hardened ISR configuration
    Claim(
        id="E26_HARD_MAP_GB",
        category="Fischer 26E / hardened configuration (rev 10)",
        title="Onboard reference map for the image chain: a 100 x 175 km strip in three layers",
        claim="105 GB: 100,000 x 174,695 m / 0.5 m^2 pixels x 0.5 B/px x 3 layers (GSD, bytes and layers ASSUMED; the strip is 2 x relay's ground radius)",
        formula="L x W / GSD^2 x B/px x layers",
        source="hard section 3; relay's r_gnd 87,348 m",
        citation_pages=["Fischer26E - Chapter HARD.md §3"],
        calc=lambda: 100e3 * 2 * 87347.6 / 0.5 ** 2 * 0.5 * 3 / 1e9,
        expected=104.8, tolerance=0.3, unit="GB",
        snapshot_of="fischer26e_relay MESH[0] r_gnd 87,347.6 m (rev 8); fischer26e_hard MAP_GSD_M 0.5, MAP_BYTES_PER_PX 0.5, MAP_LAYERS 3 (ASSUMED)",
    ),
    Claim(
        id="E26_HARD_SILENT_STATION",
        category="Fischer 26E / hardened configuration (rev 10)",
        title="Station time of the silent sortie on the frozen airframe with the full fit",
        claim="1.69 h: pd.endurance_at on the live aircraft at +1.060 kg and a 103.4 W hotel (every emitter off, the fit's CRPA, SSD and IMU on)",
        formula="endurance_at(m + 1.060, hotel = 103.4)",
        source="hard section 5 (silent hotel from sys.phase_load with the emitters removed)",
        citation_pages=["Fischer26E - Chapter HARD.md §5"],
        calc=lambda: _pd().endurance_at(_pd().FIELD_ELEV_DESIGN, 0.0, _pd().MTOW + 1.060, 103.4)[0],
        expected=1.690, tolerance=0.01, unit="h",
        snapshot_of="fischer26e_hard FIT_KG 1.060, HOTEL_SILENT_FIT_W 103.4 (sys phase_load, rev 10)",
    ),
    # ── revision 11: the cell measurement
    Claim(
        id="E26_CELL_FADE_BUDGET",
        category="Fischer 26E / cell measurement (rev 11)",
        title="The fraction of the announced usable energy at which the 1.5 h requirement just holds, and the fade budget",
        claim="97.0% of the as-built usable energy holds 1.5 h at zero margin (the climb and glide are fixed costs), so the cell may fade 3.0%: "
              "f = (1.5 h x P + E_climb + E_desc)(1 + r) / E_usable, all live from pd",
        formula="(T_req P + E_climb + E_desc)(1 + r) / E_usable",
        source="pd.MISSION, pd.PACK, pd.RESERVE_FRAC (live); cell section 4",
        citation_pages=["Fischer26E - Chapter CELL.md §4"],
        calc=lambda: (_pd().T_ONSTATION_REQ * _pd().MISSION["P"] + _pd().MISSION["E_climb"] + _pd().MISSION["E_desc"]) * (1.0 + _pd().RESERVE_FRAC) / _pd().PACK["E_usable"],
        expected=0.9697, tolerance=0.001, unit="",
    ),
    Claim(
        id="E26_CELL_RESIZE_90PCT",
        category="Fischer 26E / cell measurement (rev 11)",
        title="The 1.5 h aircraft on a cell delivering 90% of the announcement",
        claim="71.8 kg: pd.size_design at 0.90 x the usable Wh/kg, the fixed point of this file's own bisection",
        formula="fixed point of m = empty(S(m), m_pack(E_req(m) / (0.9 wh_kg)))",
        source="_e26_fixed_point at 0.9 x pd.PACK_WH_KG_USABLE; cell section 5",
        citation_pages=["Fischer26E - Chapter CELL.md §5"],
        calc=lambda: float(_e26_fixed_point(whkg=0.90 * _pd().PACK_WH_KG_USABLE)),
        expected=71.83, tolerance=0.5, unit="kg",
    ),
    # ── revision 12: drawings, wiring, cost
    Claim(
        id="E26_DWG_PLAN_FITS_A3",
        category="Fischer 26E / drawing set (rev 12)",
        title="The plan view at 1:25 fits an A3 landscape sheet",
        claim="274 mm: the live span pd.B_SPAN x 1000 / 25 against a 420 mm sheet (the scale the GA sheet uses)",
        formula="B_SPAN / 25",
        source="dwg sheet_ga; pd.B_SPAN (live)",
        citation_pages=["out/dwg/Fischer26E - Drawing Index.md"],
        calc=lambda: _pd().B_SPAN * 1e3 / 25.0,
        expected=274.4, tolerance=1.0, unit="mm",
        snapshot_of="fischer26e_dwg GA plan scale 1:25 (rev 12)",
    ),
    Claim(
        id="E26_WIRE_TOTAL_LENGTH",
        category="Fischer 26E / wiring (rev 12)",
        title="Conductor length of the harness as sys lays it out",
        claim="179 m: the sum over sys.HARNESS (every row but the conductor-less regulator row) of run length x conductor count, the table the schematic is drawn from",
        formula="sum(L x n_conductors)",
        source="sys.HARNESS (live); wire L_TOTAL_M",
        citation_pages=["out/wire/Fischer26E - WIRE-03 Pin-outs.md"],
        calc=lambda: sum(r["L"] * max(1, r["n_pwr"] + r["n_sig"] + r["n_coax"]) for r in __import__("fischer26e_sys").HARNESS if r["kind"] != "regulator"),
        expected=179.0, tolerance=3.0, unit="m",
    ),
    Claim(
        id="E26_COST_ATTRITION_YEAR",
        category="Fischer 26E / fleet life-cost (rev 12)",
        title="Attrition for one station-year at 5% loss per sortie, low unit price",
        claim="EUR 11.63 M: 18 sorties/day x 365 x 0.60 utilisation x 0.05 x EUR 58,992 (lot unit + fit); the line that is 88% of the year",
        formula="sorties/day x 365 x U x loss x unit",
        source="cost section 4; ops.SORTIES_PER_DAY, mfg.LOSS_RATES[1], mfg.UNIT_LOT_AVG + aj.FIT_EUR",
        citation_pages=["Fischer26E - Chapter COST.md"],
        calc=lambda: 18 * 365 * 0.60 * 0.05 * (51721.65 + 7270.0) / 1e6,
        expected=11.63, tolerance=0.05, unit="M EUR",
        snapshot_of="fischer26e_ops SORTIES_PER_DAY 18; fischer26e_mfg LOSS_RATES[1] 0.05, UNIT_LOT_AVG lo 51,721.65; fischer26e_aj FIT_EUR 7,270; fischer26e_cost UTILISATION 0.60 (ASSUMED) (rev 12)",
    ),    # ── revision 13: GCS, SORA
    Claim(
        id="E26_GCS_C2_HORIZON",
        category="Fischer 26E / ground control station (rev 13)",
        title="Radio horizon from the station height to the GCS mast",
        claim="246 km: 4/3-earth horizon sqrt(2 k R h1) + sqrt(2 k R h2) with h1 = 3,200 m AGL (live) and h2 = 10 m (sys H_GCS_M, ASSUMED)",
        formula="sqrt(2 k R h1) + sqrt(2 k R h2), k = 4/3, R = 6371 km",
        source="sys radio_horizon_m; gcs section 4",
        citation_pages=["Fischer26E - Chapter GCS.md"],
        calc=lambda: (math.sqrt(2 * 4 / 3 * 6371e3 * _pd().H_AGL_DESIGN) + math.sqrt(2 * 4 / 3 * 6371e3 * 10.0)) / 1e3,
        expected=246.2, tolerance=1.0, unit="km",
        snapshot_of="fischer26e_sys H_GCS_M 10.0 (ASSUMED), K_EARTH 4/3, R_EARTH 6371e3 (rev 13)",
    ),
    Claim(
        id="E26_SORA_TAS_CAP",
        category="Fischer 26E / safety case (rev 13)",
        title="The dive speed as TAS at station height against the 8 m column's 75 m/s cap",
        claim="29.0 m/s: V_D 24.1 m/s EAS (sd, live) / sqrt(sigma) at 3,200 m AGL + 500 m field (pd.isa, live); inside the cap by a factor 2.6",
        formula="V_D / sqrt(rho / rho_0)",
        source="sora section 1; sd.V_D, pd.isa",
        citation_pages=["Fischer26E - Chapter SORA.md"],
        calc=lambda: _sd().V_D / math.sqrt(_pd().isa(_pd().H_AGL_DESIGN + _pd().FIELD_ELEV_DESIGN)[0] / _pd().RHO_SL),
        expected=29.0, tolerance=0.3, unit="m/s",
    ),
    Claim(
        id="E26_SORA_SAIL_RURAL",
        category="Fischer 26E / safety case (rev 13)",
        title="SAIL of a rural overwatch sortie with the canopy demonstrated",
        claim="SAIL IV: iGRC 5 (8 m column, < 50 /km2) - 1 (M2 medium) = GRC 4; ARC-c (> 500 ft AGL, uncontrolled, rural) -> IV from the SORA 2.5 table",
        formula="SAIL_TABLE[iGRC + M2][ARC]",
        source="sora sections 1-3; JARUS SORA 2.5 iGRC and SAIL tables (CITED), ENAC AEC table (CITED)",
        citation_pages=["Fischer26E - Chapter SORA.md"],
        calc=lambda: {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6}[
            {2: ("I", "II", "IV", "VI"), 3: ("II", "II", "IV", "VI"), 4: ("III", "III", "IV", "VI"), 5: ("IV", "IV", "IV", "VI")}[max(1, 5 + (-1))]["abcd".index("c")]],
        expected=4, tolerance=0, unit="SAIL",
        snapshot_of="JARUS SORA 2.5 iGRC table row '< 50 /km2' column 8 m = 5; M2 medium = -1; SAIL table GRC 4 / ARC-c = IV (CITED, transcribed in fischer26e_sora)",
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
          "runnable implementation. Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.\n")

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
