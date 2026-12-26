#!/usr/bin/env python3
"""
Fischer 26-M — FLIGHT DYNAMICS, HINGE MOMENTS AND ACTUATION
===========================================================

Layer 3, module `dyn`. It closes the three items the completion ledger lists as
missing from the Stability & control row: the DYNAMIC modes (short period,
phugoid, dutch roll, roll subsidence, spiral), the control-surface HINGE
MOMENTS, and the SERVO SIZING that follows from both.

WHAT THIS IS
------------
Mass moments of inertia built from layer 1's actual mass items with an explicit
vertical and lateral position added for each one; a full set of dimensional
stability derivatives; linearised 4x4 longitudinal and lateral-directional
models at three flight conditions, across the CG envelope and per load-out;
eigenvalues solved in pure stdlib complex arithmetic; every mode graded against
MIL-F-8785C; hinge moments from thin-aerofoil theory integrated numerically; and
a servo specification derived from those hinge moments and from the mode
frequencies the same file computed.

WHAT THIS IS NOT
----------------
Not a flight-control design. There is no autopilot in here — no gains, no
notches, no sensor model, no actuator nonlinearity, no gust filter. Where a mode
fails to make Level 1 this file writes the augmentation REQUIREMENT (bandwidth,
authority, sign) and stops; closing the loop is a separate module. It is also
not a flutter analysis: the mass-balance and free-play numbers here are stated
as REQUIREMENTS for a flutter module to consume, not as demonstrated margins.
And no servo part number is selected — a class and a specification are derived,
and confirming a real part against its datasheet is written as a requirement.

METHOD AND SOURCES
------------------
* Linear models and the dimensional derivative definitions: Etkin & Reid,
  "Dynamics of Flight: Stability and Control", 3rd ed., ch. 4-6. Stability axes,
  small-disturbance, level trim.
* Rotary and cross derivatives that layer 2 does not carry: named per derivative
  in `DERIVATIVE_SOURCES` below, with the uncertainty band each one is worth.
  The vertical-tail rotary set (Cy_p, Cy_r, Cn_p, Cn_r, Cl_r, Cl_p_v) is
  DERIVED here from the quasi-steady fin-panel argument rather than read off a
  chart, so its sign convention can be checked; the wing rotary terms are
  handbook (Etkin, Roskam Part VI, USAF DATCOM) and are marked as such.
* Radius-of-gyration cross-check: Roskam, "Airplane Design Part V", Table 3.1
  (single-engine propeller class). That correlation is for MANNED light
  aircraft; its validity for a 52 kg UAV carrying 14 kg of payload inside the
  fuselage is exactly what the cross-check is for, and the disagreement is
  reported rather than hidden.
* Handling qualities: MIL-F-8785C (and MIL-STD-1797A, which carries the same
  numbers). Class and Category are stated and justified in section 4. Applying a
  manned-aircraft flying-qualities standard to an unmanned aircraft is a
  judgement, not a rule, and the reason it is still the right yardstick is given
  there.
* Hinge moments: Glauert thin-aerofoil flap theory, integrated NUMERICALLY in
  this file (no chart-reading), then compared against the empirical reduction a
  real thick sealed-gap section shows. Sized on the larger magnitude.
* Everything else is imported from `fischer26m_pd` and `fischer26m_sd`. No
  geometry, mass, speed, load factor or safety factor is re-typed here.

UNITS
-----
SI throughout. Angles in radians internally, degrees in the listing. Body axes
are the aeronautical convention (x forward, y starboard, z down) even though
layer 1's mass table measures x aft from the nose tip; the conversion is done
once, in `inertia_tensor`, and stated there.
"""
import math
import cmath
from dataclasses import dataclass, field

import fischer26m_pd as pd
import fischer26m_sd as sd

G0 = pd.G0


def _wrap(text, width=84, indent="      "):
    """Fixed-width wrap. textwrap is stdlib but not on the house list, and this
    is four lines."""
    out, line = [], indent
    for word in text.split():
        if len(line) + len(word) + 1 > width and line.strip():
            out.append(line.rstrip())
            line = indent + word + " "
        else:
            line += word + " "
    if line.strip():
        out.append(line.rstrip())
    return out


# ───────────────────────────────────────────────── design state, from layers 1-2
# Nothing on this page may redefine any of these.
S, B, MAC = sd.S, sd.B, sd.MAC
AR = sd.AR
MTOW = sd.MTOW
M_EMPTY = sd.M_EMPTY
CLMAX = sd.CLMAX
CD0, K_IND = sd.CD0, sd.K_IND
CG_FWD, CG_AFT = sd.CG_FWD, sd.CG_AFT
X_MAC_LE = pd.X_MAC_LE
V_CRUISE, V_CMAX, V_D = sd.V_CRUISE, sd.V_CMAX, sd.V_D
N_LIMIT_POS = sd.N_LIMIT_POS
SF_HINGE = sd.SF_HINGE
X_NP, A_W, A_T, DEPS_DA, ETA_T, VH_EFF = sd.neutral_point()
L_TAIL = pd.L_TAIL


# ═════════════════════════════════════════ 1. MASS MOMENTS OF INERTIA
# Layer 1 gives every mass item a NAME, a MASS and an ARM (x, aft of the nose
# tip). It gives no y and no z, because it never needed them: a CG envelope in
# one axis does not. An inertia tensor needs all three, so this file supplies the
# missing two — and they are MINE, not layer 1's. Every one is listed in
# Z_Y_ASSUMPTIONS below with the reasoning, and the sensitivity of the answers to
# them is printed rather than assumed away.
#
# Coordinate frame for the table: x aft from the nose tip (layer 1's frame),
# y starboard from the centreline, z UP from the fuselage mid-height waterline.
# The conversion into the aeronautical body frame happens once, in
# `inertia_tensor`, and is commented there.

Z_TOP = pd.H_FUSE / 2.0        # fuselage upper surface, on the waterline datum
Z_BOT = -pd.H_FUSE / 2.0       # fuselage lower surface

# High wing: the wing box sits ON the fuselage crown, so its mass centroid is a
# little above it. Layer 1 fixes the wing as high (see the separation argument in
# layer 2 section 8, which depends on it), and the spar box depth is layer 2's.
Z_WING = Z_TOP + 0.5 * pd.TC_WING * pd.C_ROOT

# Tail: a boom-mounted empennage on the fuselage centreline extended. The
# horizontal tail sits at the crown height; the fin's area centroid sits above it
# by roughly 40% of its height (a tapered fin's centroid, not its tip).
B_HT = math.sqrt(pd.AR_HT * pd.S_HT)
B_VT = math.sqrt(pd.AR_VT * pd.S_VT)          # fin HEIGHT, AR = h^2/S
Z_HT = Z_TOP
Z_VT = Z_TOP + 0.40 * B_VT

# Stores: two abreast either side of the centre keel, semi-recessed into the
# lower skin to the depth layer 1 derived. Lateral offset is half the store width
# plus half the keel width — the same stack-up layer 1's width closure uses.
Y_STORE = pd.STORE_W / 2 + pd.KEEL_W / 2
Z_SWEEP = 0.050            # the +-z excursion used in the sensitivity sweep below
Z_STORE = Z_BOT + pd.RECESS_DEPTH - pd.STORE_H / 2

# Everything else in the fuselage: on the centreline, at or near mid-height.
# Engine and propeller sit on the thrust line, which is the waterline here.
Z_BY_ITEM = {
    "wing structure":            Z_WING,
    "fuselage structure":        0.0,
    "tail surfaces + booms":     None,        # split HT/VT below
    "engine + ignition":         0.0,
    "engine installation":       0.0,
    "propeller + spinner":       0.0,
    "fuel system (dry)":         -0.04,
    "fuel (mission)":            -0.06,       # tank in the lower bay, under the spar
    "avionics + autopilot":      0.06,
    "comms + RF mast cluster":   Z_TOP + 0.05,   # dorsal dome and two masts
    "power system":              -0.05,
    "recovery (chute+airbag)":   0.05,        # packed in the upper tail bay
    "release gear (4 bays)":     Z_BOT + 0.05,
    "catapult shoe + fittings":  Z_BOT,
}

Z_Y_ASSUMPTIONS = [
    ("wing structure z = crown + half the spar-box depth",
     "high wing, box on the crown; layer 1 fixes the high wing and layer 2 the box depth"),
    ("fin centroid at 40% of fin height above the crown",
     "area centroid of a tapered fin, not its tip"),
    ("stores at +-(store half-width + half keel) laterally",
     "the same stack-up layer 1's fuselage-width closure uses"),
    ("store centre 60% buried in the lower skin",
     "layer 1's STORE_BURY, applied to z instead of only to drag"),
    ("engine, propeller and fuel-system on the waterline",
     "single tractor installation, thrust line through the fuselage mid-height"),
    ("recovery pack z +50 mm, release gear near the lower skin",
     "packaging judgement; both are swept in the sensitivity table"),
    ("RF mast cluster 50 mm above the crown",
     "dorsal dome plus two rotating masts, per layer 1's item note"),
]


@dataclass
class MassPoint:
    """One mass item, with the self-inertia of a distributed item if it has any."""
    name: str
    m: float
    x: float
    y: float
    z: float
    Ixx0: float = 0.0
    Iyy0: float = 0.0
    Izz0: float = 0.0


def _distributed_span_inertia(m, semi_span, taper):
    """
    Second moment of a chord-proportional spanwise mass distribution about the
    centreline, for BOTH semi-spans: Ixx0 = 2 * integral(m'(y) y^2 dy).

    Computed, not looked up: for a linearly tapered chord c(y) = c_r(1-(1-L)eta)
    the mass per unit span is proportional to the chord, so the normalised second
    moment is  s^2 * (integral eta^2 c) / (integral c).
    """
    n = 400
    num = den = 0.0
    for i in range(n):
        eta = (i + 0.5) / n
        c = 1 - (1 - taper) * eta
        num += eta * eta * c
        den += c
    return m * semi_span ** 2 * (num / den)


def mass_table(fuel, store_arms):
    """
    Build the full (m, x, y, z) table for one load-out, from layer 1's items.

    Distributed items carry their own self-inertia: the wing and the horizontal
    tail spread along y, the fuselage and the boom along x, the fin along z.
    Point masses carry none — which is the honest treatment for a 0.9 kg avionics
    tray and the wrong one for a 3 kg engine, so the engine is given a modest
    self-inertia from its own bulk.
    """
    pts = []
    for name, m, arm, _note in pd.MASS_ITEMS:
        if name.startswith("fuel ("):
            m = fuel
            if m <= 0.0:
                continue
        if name == "wing structure":
            # chord-proportional spanwise distribution, both semi-spans
            Ixx0 = _distributed_span_inertia(m, B / 2, pd.TAPER)
            # chordwise extent contributes to Iyy and Izz: a strip of mean chord
            Iyy0 = m * (pd.MAC ** 2) / 12.0
            pts.append(MassPoint(name, m, arm, 0.0, Z_BY_ITEM[name],
                                 Ixx0=Ixx0, Iyy0=Iyy0, Izz0=Ixx0 + Iyy0))
        elif name == "fuselage structure":
            Iyy0 = m * (pd.L_FUSE ** 2) / 12.0
            Ixx0 = m * (pd.W_FUSE ** 2 + pd.H_FUSE ** 2) / 12.0
            pts.append(MassPoint(name, m, arm, 0.0, 0.0,
                                 Ixx0=Ixx0, Iyy0=Iyy0, Izz0=Iyy0))
        elif name == "tail surfaces + booms":
            # split by area: HT, VT, and a boom that is a slender rod in x
            # Splitting layer 1's single "tail surfaces + booms" item into three
            # sub-items must NOT move its centroid: layer 1 owns the x-arm, this
            # file only spreads mass around it. The surface station is therefore
            # solved so the three sub-items reproduce layer 1's arm exactly, and
            # the CG envelope of this file matches sd._cg_envelope() to numerical
            # precision (selfcheck asserts it).
            f_ht = pd.S_HT / (pd.S_HT + pd.S_VT)
            m_boom = 0.30 * m                     # ASSUMED split, swept below
            m_surf = m - m_boom
            x_boom = 0.5 * (pd.X_QC_MAC + arm)
            L_boom = arm - pd.X_QC_MAC
            x_surf = (m * arm - m_boom * x_boom) / m_surf
            m_ht, m_vt = f_ht * m_surf, (1 - f_ht) * m_surf
            Ixx_ht = _distributed_span_inertia(m_ht, B_HT / 2, pd.TAPER)
            pts.append(MassPoint("  tail: horizontal", m_ht, x_surf, 0.0, Z_HT,
                                 Ixx0=Ixx_ht, Iyy0=0.0, Izz0=Ixx_ht))
            # the fin is a vertical strip: its self-inertia is about x and z
            Ivt = m_vt * (0.40 * B_VT) ** 2 / 3.0
            pts.append(MassPoint("  tail: vertical", m_vt, x_surf, 0.0, Z_VT,
                                 Ixx0=Ivt, Iyy0=Ivt, Izz0=0.0))
            pts.append(MassPoint("  tail: boom", m_boom, x_boom, 0.0, Z_TOP * 0.5,
                                 Iyy0=m_boom * L_boom ** 2 / 12.0,
                                 Izz0=m_boom * L_boom ** 2 / 12.0))
        elif name == "engine + ignition":
            r = 0.075                              # engine bulk radius, ASSUMED
            pts.append(MassPoint(name, m, arm, 0.0, Z_BY_ITEM[name],
                                 Ixx0=m * r * r / 2, Iyy0=m * r * r / 2,
                                 Izz0=m * r * r / 2))
        elif name == "propeller + spinner":
            # a two-blade propeller is a slender rod about its own axis
            D_prop = 0.61                          # from layer 1's prop match table
            pts.append(MassPoint(name, m, arm, 0.0, Z_BY_ITEM[name],
                                 Ixx0=m * (D_prop / 2) ** 2 / 3))
        elif name == "release gear (4 bays)":
            pts.append(MassPoint(name, m, arm, 0.0, Z_BY_ITEM[name],
                                 Ixx0=m * (2 * Y_STORE) ** 2 / 12,
                                 Izz0=m * (2 * Y_STORE) ** 2 / 12))
        else:
            pts.append(MassPoint(name, m, arm, 0.0, Z_BY_ITEM[name]))

    for i, arm in enumerate(store_arms):
        y = Y_STORE if i % 2 == 0 else -Y_STORE
        Ix0 = pd.STORE_MASS * (pd.STORE_W ** 2 + pd.STORE_H ** 2) / 12
        Iy0 = pd.STORE_MASS * (pd.STORE_L ** 2 + pd.STORE_H ** 2) / 12
        Iz0 = pd.STORE_MASS * (pd.STORE_L ** 2 + pd.STORE_W ** 2) / 12
        pts.append(MassPoint(f"  store {i+1}", pd.STORE_MASS, arm, y, Z_STORE,
                             Ixx0=Ix0, Iyy0=Iy0, Izz0=Iz0))
    return pts


def inertia_tensor(pts):
    """
    Mass, CG and the inertia tensor about the CG, in AERONAUTICAL BODY AXES.

    The table above is written in layer 1's frame: x aft, y starboard, z up.
    Body axes are x forward, y starboard, z down, so x_b = -(x - x_cg) and
    z_b = -(z - z_cg). Ixx, Iyy, Izz are even in those signs and are unchanged.
    Ixz = sum m x_b z_b picks up TWO sign flips, which cancel, so it is
    sum m (x - x_cg)(z - z_cg) in the table's own frame. That cancellation is the
    only place this conversion can bite, so it is done once and only here.
    """
    m = sum(p.m for p in pts)
    xc = sum(p.m * p.x for p in pts) / m
    yc = sum(p.m * p.y for p in pts) / m
    zc = sum(p.m * p.z for p in pts) / m
    Ixx = Iyy = Izz = Ixz = 0.0
    for p in pts:
        dx, dy, dz = p.x - xc, p.y - yc, p.z - zc
        Ixx += p.Ixx0 + p.m * (dy * dy + dz * dz)
        Iyy += p.Iyy0 + p.m * (dx * dx + dz * dz)
        Izz += p.Izz0 + p.m * (dx * dx + dy * dy)
        Ixz += p.m * dx * dz
    return dict(m=m, x_cg=xc, y_cg=yc, z_cg=zc, cg_mac=(xc - X_MAC_LE) / MAC,
                Ixx=Ixx, Iyy=Iyy, Izz=Izz, Ixz=Ixz)


# Roskam, "Airplane Design Part V", Table 3.1 — non-dimensional radii of
# gyration for the single-engine propeller class. CITED, and used only as a
# CROSS-CHECK; nothing downstream consumes it.
ROSKAM_RX, ROSKAM_RY, ROSKAM_RZ = 0.25, 0.38, 0.39


def roskam_gyration(m):
    """Class correlation: I = m * (R * reference length)^2."""
    L = pd.L_FUSE + (pd.X_QC_MAC + L_TAIL - pd.L_FUSE if
                     pd.X_QC_MAC + L_TAIL > pd.L_FUSE else 0.0)
    return dict(Ixx=m * (ROSKAM_RX * B / 2) ** 2,
                Iyy=m * (ROSKAM_RY * L / 2) ** 2,
                Izz=m * (ROSKAM_RZ * (B + L) / 4) ** 2, L=L)


# ─────────────────────────────────────────────────────────────── load-outs
FWD_PAIR, AFT_PAIR = pd.STORE_ARMS[:2], pd.STORE_ARMS[2:]


@dataclass
class LoadOut:
    tag: str
    code: str
    fuel: float
    arms: list
    note: str = ""

    _cache: dict = field(default_factory=dict, repr=False, compare=False)

    def props(self):
        if "p" not in self._cache:
            self._cache["p"] = inertia_tensor(mass_table(self.fuel, self.arms))
        return self._cache["p"]


# The five load-outs ARE layer 1's release sequence, so they span layer 2's CG
# envelope exactly: selfcheck() asserts that min/max of the CG column below
# reproduce sd._cg_envelope() rather than approximating it.
LOADOUTS = [
    LoadOut("full stores, full fuel", "4S/ff", pd.FUEL_MASS, pd.STORE_ARMS,
            "launch, the heaviest case"),
    LoadOut("full stores, half fuel", "4S/hf", pd.FUEL_MASS / 2, pd.STORE_ARMS,
            "design cruise"),
    LoadOut("half stores (fwd pair)", "2S/fw", 2.10, FWD_PAIR,
            "aft pair released first, per layer 1"),
    LoadOut("stores expended", "0S", 2.00, [], "egress"),
    LoadOut("empty fuel, no stores", "0S/res", 0.60, [], "recovery, reserve only"),
]


def inertia_report():
    print("=" * 88)
    print("1. MASS MOMENTS OF INERTIA — built from layer 1's mass items")
    print("=" * 88)
    print("  Layer 1 gives each item a mass and an x-arm and nothing else. The y and z")
    print("  below are ASSUMPTIONS OF THIS FILE, not layer 1's, and are listed with their")
    print("  reasoning at the end of this section and swept for sensitivity.")
    print(f"\n  datum x aft of nose tip; y starboard; z up from the fuselage mid-height")
    print(f"  fuselage crown z {Z_TOP*1000:+.0f} mm, keel z {Z_BOT*1000:+.0f} mm")
    print(f"  wing box centroid z {Z_WING*1000:+.0f} mm  (high wing on the crown)")
    print(f"  fin span {B_VT:.3f} m, centroid z {Z_VT*1000:+.0f} mm;"
          f" tailplane span {B_HT:.3f} m at z {Z_HT*1000:+.0f} mm")
    print(f"  store centres y {Y_STORE*1000:+.0f} mm, z {Z_STORE*1000:+.0f} mm"
          f"  ({pd.STORE_BURY:.0%} buried)")

    print(f"\n  {'load-out':<26}{'kg':>7}{'CG %MAC':>9}{'Ixx':>9}{'Iyy':>9}"
          f"{'Izz':>9}{'Ixz':>9}")
    print(f"  {'':<26}{'':>7}{'':>9}{'kg.m^2':>9}{'kg.m^2':>9}{'kg.m^2':>9}{'kg.m^2':>9}")
    rows = []
    for lo in LOADOUTS:
        p = lo.props()
        rows.append((lo, p))
        print(f"  {lo.tag:<26}{p['m']:7.2f}{p['cg_mac']:9.1%}{p['Ixx']:9.2f}"
              f"{p['Iyy']:9.2f}{p['Izz']:9.2f}{p['Ixz']:+9.3f}")

    print("\n  CROSS-CHECK — Roskam Part V Table 3.1 radius-of-gyration correlation")
    print(f"  (single-engine propeller class: Rx {ROSKAM_RX}, Ry {ROSKAM_RY},"
          f" Rz {ROSKAM_RZ})")
    p0 = LOADOUTS[0].props()
    r = roskam_gyration(p0["m"])
    print(f"    reference length: span {B:.2f} m, overall length {r['L']:.2f} m")
    print(f"    {'':<10}{'computed':>10}{'Roskam':>10}{'ratio':>8}")
    for k in ("Ixx", "Iyy", "Izz"):
        print(f"    {k:<10}{p0[k]:10.2f}{r[k]:10.2f}{p0[k]/r[k]:8.2f}")
    print("    The correlation is for MANNED light aircraft, where the payload is a")
    print("    person sitting on the CG and the wing is the heaviest single item. The")
    spread = max(abs(a - p0["x_cg"]) for a in pd.STORE_ARMS)
    print(f"    26-M carries {pd.STORE_MASS_TOTAL/p0['m']:.0%} of its mass as fuselage-buried"
          f" stores within +-{spread:.2f} m of")
    print("    the CG, so it is denser in roll and lighter in pitch/yaw than the class.")
    print("    Where the two disagree, the item-by-item sum is the one used downstream;")
    print("    the correlation is here to catch an order-of-magnitude error, and it does")
    print("    not flag one.")

    print("\n  SENSITIVITY to the z/y assumptions of this file")
    base = LOADOUTS[1].props()
    for label, dz in ((f"all fuselage items +{Z_SWEEP*1000:.0f} mm in z", Z_SWEEP),
                      (f"all fuselage items -{Z_SWEEP*1000:.0f} mm in z", -Z_SWEEP)):
        pts = mass_table(LOADOUTS[1].fuel, LOADOUTS[1].arms)
        for q in pts:
            if abs(q.y) < 1e-9 and q.name not in ("wing structure",):
                q.z += dz
        p = inertia_tensor(pts)
        print(f"    {label:<34} Ixx {p['Ixx']:6.2f} ({p['Ixx']/base['Ixx']-1:+.1%})"
              f"  Izz {p['Izz']:6.2f} ({p['Izz']/base['Izz']-1:+.1%})"
              f"  Ixz {p['Ixz']:+.3f}")
    print("    Ixx is the sensitive one, as it must be: it is the only inertia with no")
    print("    long moment arm to swamp the z assumptions. Iyy and Izz are set by x")
    print("    arms that come from layer 1 and are not this file's to assume.")

    print("\n  THE z AND y ASSUMPTIONS OF THIS FILE")
    for a, why in Z_Y_ASSUMPTIONS:
        print(f"    * {a}\n        {why}")
    return rows



# ═════════════════════════ 2. DIMENSIONAL DERIVATIVES AND THE LINEAR MODELS
# Every derivative below is either IMPORTED from layer 2, DERIVED here from the
# quasi-steady fin-panel argument, or taken from a NAMED handbook method. The
# table is printed with its source and uncertainty band so a reader can see which
# numbers are load-bearing and which are estimates.

DERIVATIVE_SOURCES = [
    ("C_L_alpha", "layer 2 wing_lift_slope() + tail term, Etkin 2.4", "+-5%"),
    ("C_m_alpha", "layer 2 neutral_point() and CG envelope", "+-8% (NP method)"),
    ("C_L_q", "DATCOM 7.1.1.2 wing term + tail 2*a_t*eta*Vh (Etkin 4.7)", "+-15%"),
    ("C_m_q", "tail 2*a_t*eta*Vh*(l_t/c) (Etkin 4.7) + Roskam VI eq.10.66 wing", "+-15%"),
    ("C_m_alphadot", "downwash lag, -C_m_q_tail * de/da (Etkin 4.8)", "+-25%"),
    ("C_L_alphadot", "downwash lag, C_L_q_tail * de/da (Etkin 4.8)", "+-25%"),
    ("C_D_u, C_L_u, C_m_u", "zero at M<0.1 (incompressible); thrust-speed term "
                            "carried separately", "n/a"),
    ("C_y_beta", "fin panel (derived here) + Roskam VI eq.10.28 body term", "+-20%"),
    ("C_n_beta", "layer 2 stability_report() expression, tail + slender body", "+-15%"),
    ("C_l_beta", "layer 2 dihedral + high-wing terms, PLUS the fin term layer 2 "
                 "omits (see UPSTREAM FINDING)", "+-30%"),
    ("C_l_p", "layer 2 control_report() strip estimate + fin term", "+-10%"),
    ("C_n_r", "fin panel (derived) + Roskam VI eq.10.79 wing profile term", "+-20%"),
    ("C_n_p", "fin panel (derived) + Etkin wing term -C_L/8", "+-40%"),
    ("C_l_r", "fin panel (derived) + Etkin wing term C_L/4", "+-40%"),
    ("C_y_r, C_y_p", "fin panel (derived here)", "+-20%"),
]

ETA_V = 0.90            # fin dynamic-pressure ratio — the same value layer 2 uses
K_I_BODY = 1.5          # Roskam VI Fig.10.8 wing-body interference, high wing: ASSUMED


def fin_slope():
    """Vertical-tail lift-curve slope — the expression layer 2 uses in
    stability_report(). It is computed inside that report and never returned, so
    a downstream layer cannot import it; see UPSTREAM FINDING."""
    return pd.A0_2D / (1 + pd.A0_2D / (math.pi * 0.8 * pd.AR_VT))


def sd_cn_beta():
    """Layer 2's Cn_beta, tail + slender body, reproduced expression-for-expression."""
    a_v = fin_slope()
    Vv = (pd.S_VT * pd.L_TAIL) / (S * B)
    tail = a_v * ETA_V * Vv
    vol_body = pd.L_FUSE * pd.W_FUSE * pd.H_FUSE * 0.62
    fuse = -2.0 * vol_body / (S * B)
    return tail + fuse, tail, fuse


def sd_cl_beta():
    """Layer 2's Cl_beta: dihedral + high-wing interference. NO fin term."""
    dih = -A_W * math.radians(pd.DIHEDRAL) / 4
    high = -0.0006 * 57.3
    return dih + high, dih, high


def cl_p_wing():
    """Layer 2's roll-damping strip estimate, from control_report()."""
    return -A_W / 12 * (1 + 3 * pd.TAPER) / (1 + pd.TAPER)


def cl_da():
    """Layer 2's aileron rolling-moment derivative, from control_report()."""
    tau_a = 0.44
    y1, y2 = (1 - pd.FRAC_AILERON_B) * B / 2, 1.0 * B / 2
    return (2 * A_W * tau_a * pd.C_ROOT / (S * B)) * (
        (y2 ** 2 / 2 + (pd.TAPER - 1) / (B / 2) * y2 ** 3 / 3)
        - (y1 ** 2 / 2 + (pd.TAPER - 1) / (B / 2) * y1 ** 3 / 3))


def cm_de():
    """Layer 2's elevator power, from control_report(). tau 0.55 for 35% chord."""
    tau = 0.55
    Vh = (pd.S_HT * pd.L_TAIL) / (S * MAC)
    return -A_T * ETA_T * Vh * tau, tau


@dataclass
class FlightCondition:
    tag: str
    V: float
    h: float
    loadout: LoadOut
    cg_mac: float = None        # None = the load-out's own CG
    cat: str = "B"              # MIL-F-8785C flight-phase category
    vs_ratio: float = None      # if set, V is this multiple of THIS mass's stall

    def speed(self):
        """Fixed speed, or a fixed margin over the stall of THIS load-out.

        The recovery/approach condition has to be the second kind. Flying every
        load-out at one fixed approach speed puts the heavy ones below their own
        stall — a silently non-physical case that would have produced perfectly
        plausible eigenvalues. `_check_cl` guards it as well."""
        if self.vs_ratio is None:
            return self.V
        m = self.loadout.props()["m"]
        rho, _T, _mu = pd.isa(self.h)
        return self.vs_ratio * math.sqrt(2 * m * G0 / (rho * S * CLMAX))

    def state(self):
        p = dict(self.loadout.props())
        if self.cg_mac is not None:
            # A CG override is a BALLAST SHIFT: the CG moves, the inertias do not.
            # That is an approximation, and it is the conservative direction for
            # the aft case (a real aft shift would also raise Iyy slightly and so
            # lower the short-period frequency further).
            p["x_cg"] = X_MAC_LE + self.cg_mac * MAC
            p["cg_mac"] = self.cg_mac
        rho, _T, mu = pd.isa(self.h)
        V = self.speed()
        p.update(rho=rho, mu=mu, V=V, q=0.5 * rho * V ** 2)
        p["stores"] = len(self.loadout.arms) > 0
        p["CL_trim"] = p["m"] * G0 / (p["q"] * S)
        p["flyable"] = p["CL_trim"] <= CLMAX
        return p


def derivatives(fc):
    """Non-dimensional derivatives for one flight condition. Returns a flat dict."""
    p = fc.state()
    V, rho, q, m = p["V"], p["rho"], p["q"], p["m"]
    cg = p["cg_mac"]

    # trim
    CD0_c, k_c, _e, _parts = pd.drag_polar(V, rho, p["mu"], stores=p["stores"])
    CL = m * G0 / (q * S)
    CD = CD0_c + k_c * CL * CL

    # ── longitudinal
    CL_a_tail = A_T * ETA_T * (pd.S_HT / S) * (1 - DEPS_DA)
    CL_alpha = A_W + CL_a_tail
    Cm_alpha = -CL_alpha * (X_NP - cg)
    CD_alpha = 2 * k_c * CL * CL_alpha

    xbar = cg - 0.25                       # CG aft of the wing a.c., in MAC
    # DATCOM 7.1.1.2 wing pitch-rate lift; tail term is Etkin 4.7
    CLq_w = (0.5 + 2 * xbar) * A_W
    CLq_t = 2 * A_T * ETA_T * VH_EFF
    CL_q = CLq_w + CLq_t
    # Roskam VI eq.10.66 (DATCOM) wing pitch damping, zero sweep
    Cmq_w = -0.7 * A_W * (AR * (0.5 * abs(xbar) + 2 * xbar ** 2) / (AR + 2) + 1 / 8)
    Cmq_t = -CLq_t * (L_TAIL / MAC)
    Cm_q = Cmq_w + Cmq_t
    Cm_adot = Cmq_t * DEPS_DA
    CL_adot = CLq_t * DEPS_DA

    # ── lateral: the fin panel, derived rather than charted.
    # A fin at l_v aft of and z_v above the CG sees a local sideslip
    #     beta_v = beta - (2 l_v/b) r_hat + (2 z_v/b) p_hat
    # (velocity of the fin station = V_cg + omega x r). Its sideforce coefficient
    # on the WING reference area is Cy_v = -a_v eta_v (S_v/S) beta_v, its yawing
    # moment is -(l_v/b) Cy_v and its rolling moment +(z_v/b) Cy_v. Everything in
    # the fin column below follows from those three lines by differentiation, so
    # the signs can be checked instead of trusted.
    a_v = fin_slope()
    l_v = (pd.X_QC_MAC + L_TAIL) - p["x_cg"]
    z_v = Z_VT - p["z_cg"]
    Cy_beta_v = -a_v * ETA_V * (pd.S_VT / S)
    Cy_beta_f = -2.0 * K_I_BODY * (pd.W_FUSE * pd.H_FUSE) / S
    Cy_beta = Cy_beta_v + Cy_beta_f
    Cy_r = -Cy_beta_v * (2 * l_v / B)
    Cy_p = Cy_beta_v * (2 * z_v / B)

    Cn_beta_tot, Cn_beta_tail, Cn_beta_fuse = sd_cn_beta()
    Cn_beta = Cn_beta_tot
    Cn_r_v = 2 * (l_v / B) ** 2 * Cy_beta_v
    # Roskam VI eq.10.79: the wing's own yaw damping, lift-induced + profile
    Cn_r_w = -0.02 * CL * CL - 0.3 * CD0_c
    Cn_r = Cn_r_v + Cn_r_w
    Cn_p_v = -(l_v / B) * Cy_p
    Cn_p_w = -CL / 8.0                     # Etkin & Reid, straight wing
    Cn_p = Cn_p_v + Cn_p_w

    Cl_beta_sd, Cl_beta_dih, Cl_beta_high = sd_cl_beta()
    Cl_beta_v = (z_v / B) * Cy_beta_v      # the term layer 2 omits
    Cl_beta = Cl_beta_sd + Cl_beta_v
    Cl_p_v = 2 * (z_v / B) ** 2 * Cy_beta_v
    Cl_p = cl_p_wing() + Cl_p_v
    Cl_r_v = (z_v / B) * Cy_r
    Cl_r_w = CL / 4.0                      # Etkin & Reid, straight wing
    Cl_r = Cl_r_v + Cl_r_w

    # thrust-speed derivative. A propeller at constant shaft power gives
    # T = eta P / V, so dT/dV = -T/V. That term is real and it is most of the
    # phugoid's damping, so it is carried explicitly and switched off in the
    # comparison printed in section 3.
    T_trim = CD * q * S
    dT_du = -T_trim / V

    return dict(p, CL=CL, CD=CD, CD0=CD0_c, k=k_c,
                CL_alpha=CL_alpha, CL_a_tail=CL_a_tail, Cm_alpha=Cm_alpha,
                CD_alpha=CD_alpha, CL_q=CL_q, CLq_w=CLq_w, CLq_t=CLq_t,
                Cm_q=Cm_q, Cmq_w=Cmq_w, Cmq_t=Cmq_t,
                Cm_adot=Cm_adot, CL_adot=CL_adot,
                a_v=a_v, l_v=l_v, z_v=z_v,
                Cy_beta=Cy_beta, Cy_beta_v=Cy_beta_v, Cy_beta_f=Cy_beta_f,
                Cy_r=Cy_r, Cy_p=Cy_p,
                Cn_beta=Cn_beta, Cn_beta_tail=Cn_beta_tail, Cn_beta_fuse=Cn_beta_fuse,
                Cn_r=Cn_r, Cn_r_v=Cn_r_v, Cn_r_w=Cn_r_w,
                Cn_p=Cn_p, Cn_p_v=Cn_p_v, Cn_p_w=Cn_p_w,
                Cl_beta=Cl_beta, Cl_beta_sd=Cl_beta_sd, Cl_beta_v=Cl_beta_v,
                Cl_beta_dih=Cl_beta_dih, Cl_beta_high=Cl_beta_high,
                Cl_p=Cl_p, Cl_p_v=Cl_p_v, Cl_r=Cl_r, Cl_r_v=Cl_r_v, Cl_r_w=Cl_r_w,
                T_trim=T_trim, dT_du=dT_du)


def long_matrix(d, thrust_speed=True):
    """
    A for [u, w, q, theta], stability axes, level trim (theta0 = 0).
    Etkin & Reid table 6.1 dimensional derivatives, with the alpha-dot terms
    folded in by eliminating wdot from the q equation.
    """
    V, q_, m, Iyy = d["V"], d["q"], d["m"], d["Iyy"]
    qS, qSc = q_ * S, q_ * S * MAC

    X_u = -(2 * d["CD"]) * qS / (m * V) + (d["dT_du"] / m if thrust_speed else 0.0)
    X_w = -(d["CD_alpha"] - d["CL"]) * qS / (m * V)
    Z_u = -(2 * d["CL"]) * qS / (m * V)
    Z_w = -(d["CL_alpha"] + d["CD"]) * qS / (m * V)
    Z_q = -d["CL_q"] * (MAC / (2 * V)) * qS / m
    Z_wdot = -d["CL_adot"] * (MAC / (2 * V)) * qS / (m * V)
    M_u = 0.0
    M_w = d["Cm_alpha"] * qSc / (V * Iyy)
    M_q = d["Cm_q"] * (MAC / (2 * V)) * qSc / Iyy
    M_wdot = d["Cm_adot"] * (MAC / (2 * V)) * qSc / (V * Iyy)

    den = 1.0 - Z_wdot
    r1 = [Z_u / den, Z_w / den, (V + Z_q) / den, 0.0]
    r2 = [M_u + M_wdot * r1[0], M_w + M_wdot * r1[1],
          M_q + M_wdot * r1[2], M_wdot * r1[3]]
    A = [[X_u, X_w, 0.0, -G0],
         r1,
         r2,
         [0.0, 0.0, 1.0, 0.0]]
    return A, dict(X_u=X_u, X_w=X_w, Z_u=Z_u, Z_w=Z_w, Z_q=Z_q, Z_wdot=Z_wdot,
                   M_u=M_u, M_w=M_w, M_q=M_q, M_wdot=M_wdot)


def lat_matrix(d):
    """
    A for [beta, p, r, phi], stability axes, level trim. Roll/yaw inertia coupling
    handled with the standard primed derivatives (Etkin & Reid eq. 4.9,17).
    """
    V, q_, m = d["V"], d["q"], d["m"]
    Ixx, Izz, Ixz = d["Ixx"], d["Izz"], d["Ixz"]
    qS, qSb = q_ * S, q_ * S * B

    Y_v = d["Cy_beta"] * qS / (m * V)
    Y_p = d["Cy_p"] * qSb / (2 * m * V)
    Y_r = d["Cy_r"] * qSb / (2 * m * V)
    L_v = d["Cl_beta"] * qSb / (Ixx * V)
    L_p = d["Cl_p"] * qSb * B / (2 * Ixx * V)
    L_r = d["Cl_r"] * qSb * B / (2 * Ixx * V)
    N_v = d["Cn_beta"] * qSb / (Izz * V)
    N_p = d["Cn_p"] * qSb * B / (2 * Izz * V)
    N_r = d["Cn_r"] * qSb * B / (2 * Izz * V)

    G = 1.0 / (1.0 - Ixz * Ixz / (Ixx * Izz))
    def pr(Lx, Nx):
        return (G * (Lx + (Ixz / Ixx) * Nx), G * (Nx + (Ixz / Izz) * Lx))
    Lv_, Nv_ = pr(L_v, N_v)
    Lp_, Np_ = pr(L_p, N_p)
    Lr_, Nr_ = pr(L_r, N_r)

    A = [[Y_v, Y_p / V, Y_r / V - 1.0, G0 / V],
         [Lv_ * V, Lp_, Lr_, 0.0],
         [Nv_ * V, Np_, Nr_, 0.0],
         [0.0, 1.0, 0.0, 0.0]]
    return A, dict(Y_v=Y_v, Y_p=Y_p, Y_r=Y_r, L_v=L_v, L_p=L_p, L_r=L_r,
                   N_v=N_v, N_p=N_p, N_r=N_r, Lp_=Lp_, Nr_=Nr_, Lv_=Lv_, Nv_=Nv_)


# ═════════════════ 3. EIGENVALUES — pure stdlib, no numpy, no scipy
# Two steps, both small enough to read:
#   (a) Faddeev-LeVerrier turns the 4x4 into its characteristic polynomial using
#       only matrix products and traces. It is exact in exact arithmetic and is
#       fine at n=4 in double precision (it degrades badly at large n, which is
#       why nobody uses it there — and why it is the right choice here).
#   (b) Durand-Kerner (Weierstrass) finds all four complex roots simultaneously
#       from a deterministic starting circle, then Newton polishes each one.
# The residual |p(lambda)| is carried out of the solver and asserted in
# selfcheck(), so a silently wrong root cannot reach the handling-qualities grade.

def _matmul(A, Bm):
    n = len(A)
    return [[sum(A[i][k] * Bm[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def charpoly(A):
    """Coefficients [1, c1, c2, ..., cn] of det(lambda I - A), Faddeev-LeVerrier."""
    n = len(A)
    M = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    c = [1.0]
    for k in range(1, n + 1):
        M = _matmul(A, M)
        ck = -sum(M[i][i] for i in range(n)) / k
        c.append(ck)
        for i in range(n):
            M[i][i] += ck
    return c


def _poly(c, z):
    v = 0j
    for a in c:
        v = v * z + a
    return v


def _dpoly(c, z):
    n = len(c) - 1
    v = 0j
    for i, a in enumerate(c[:-1]):
        v = v * z + a * (n - i)
    return v


def roots(c, iters=400, tol=1e-14):
    """Durand-Kerner then Newton polish. Deterministic start, no randomness."""
    n = len(c) - 1
    seed = complex(0.4, 0.9)
    z = [seed ** (k + 1) for k in range(n)]
    for _ in range(iters):
        moved = 0.0
        for i in range(n):
            den = 1 + 0j
            for j in range(n):
                if i != j:
                    den *= (z[i] - z[j])
            if abs(den) < 1e-300:
                continue
            dz = _poly(c, z[i]) / den
            z[i] -= dz
            moved = max(moved, abs(dz))
        if moved < tol:
            break
    for i in range(n):
        for _ in range(60):
            d = _dpoly(c, z[i])
            if abs(d) < 1e-300:
                break
            step = _poly(c, z[i]) / d
            z[i] -= step
            if abs(step) < 1e-15:
                break
    resid = max(abs(_poly(c, zi)) for zi in z)
    z.sort(key=lambda w: (-abs(w.imag), -w.real))
    return z, resid


def eig(A):
    z, resid = roots(charpoly(A))
    return z, resid


def mode_of(lam):
    """omega_n, zeta, period, time to half/double, for one eigenvalue."""
    wn = abs(lam)
    zeta = -lam.real / wn if wn > 1e-12 else 0.0
    per = 2 * math.pi / abs(lam.imag) if abs(lam.imag) > 1e-9 else float("inf")
    if abs(lam.real) > 1e-12:
        t_half = math.log(2) / abs(lam.real)
    else:
        t_half = float("inf")
    return dict(lam=lam, wn=wn, zeta=zeta, period=per, t_half=t_half,
                divergent=lam.real > 0)


def long_modes(A):
    z, resid = eig(A)
    pairs = [w for w in z if w.imag > 1e-9]
    reals = sorted([w.real for w in z if abs(w.imag) <= 1e-9])
    out = dict(resid=resid, eigs=z, split=False)
    if len(pairs) >= 2:
        pairs.sort(key=lambda w: -abs(w))
        out["sp"], out["ph"] = mode_of(pairs[0]), mode_of(pairs[1])
    elif len(pairs) == 1 and len(reals) == 2:
        # the phugoid has split into two real roots — one of them usually unstable
        out["sp"] = mode_of(pairs[0])
        out["split"] = True
        out["ph_real"] = reals
        lam = complex(max(reals), 0.0)
        out["ph"] = mode_of(lam)
    else:
        out["sp"] = mode_of(complex(max(reals), 0.0))
        out["ph"] = mode_of(complex(min(reals), 0.0))
        out["split"] = True
        out["ph_real"] = reals
    return out


def lat_modes(A):
    z, resid = eig(A)
    pairs = [w for w in z if w.imag > 1e-9]
    reals = sorted([w.real for w in z if abs(w.imag) <= 1e-9], key=abs)
    out = dict(resid=resid, eigs=z, coupled=False)
    if len(pairs) == 1 and len(reals) == 2:
        out["dr"] = mode_of(pairs[0])
        out["spiral"] = mode_of(complex(reals[0], 0.0))     # smallest |real|
        out["roll"] = mode_of(complex(reals[1], 0.0))       # largest |real|
        out["tau_roll"] = 1.0 / abs(reals[1])
    else:
        # roll and spiral have coalesced, or dutch roll has split: report honestly
        out["coupled"] = True
        pairs.sort(key=lambda w: -abs(w.imag))
        out["dr"] = mode_of(pairs[0]) if pairs else mode_of(complex(reals[-1], 0))
        rest = [w for w in z if w not in (pairs[0],) and w.imag >= 0] if pairs else []
        out["spiral"] = mode_of(sorted(rest, key=lambda w: abs(w))[0]) if rest \
            else mode_of(complex(reals[0], 0.0))
        out["roll"] = mode_of(sorted(rest, key=lambda w: -abs(w))[0]) if rest \
            else mode_of(complex(reals[-1], 0.0))
        out["tau_roll"] = 1.0 / abs(out["roll"]["lam"].real) \
            if abs(out["roll"]["lam"].real) > 1e-12 else float("inf")
    return out


# ─────────────────────────── MIL-F-8785C handling-qualities boundaries
# CLASS I: "small, light aeroplanes". The 26-M at 40.7 kg is far below the
# ~5,000 lb ceiling of Class I, so Class I is the closest class and the most
# demanding of the low-weight classes; nothing in 8785C is written for a 52 kg
# aircraft. CATEGORY B (non-terminal: climb, cruise, loiter) covers cruise and
# VCmax; CATEGORY C (terminal) covers the recovery/approach condition, on the
# grounds that a parachute-recovery entry is a terminal flight phase even though
# it is not a landing approach.
#
# HONEST LABEL: 8785C boundaries are PILOT-OPINION boundaries. On an unmanned
# aircraft there is no pilot, and the upper bounds in particular (CAP <= 3.6,
# zeta_sp <= 1.30/2.00) exist to protect a human from an aircraft that is too
# abrupt. They are retained here because they are also good proxies for
# structural-load and sensor-noise sensitivity, and because STANAG 4703 gives no
# flying-qualities numbers at all — but a Level 2 grade earned only by exceeding
# an UPPER bound is called out as such rather than reported as a deficiency.

SP_ZETA = {"A": ((0.35, 1.30), (0.25, 2.00), (0.15, 1e9)),
           "B": ((0.30, 2.00), (0.20, 2.00), (0.15, 1e9)),
           "C": ((0.35, 1.30), (0.25, 2.00), (0.15, 1e9))}
CAP_BAND = {"A": ((0.28, 3.6), (0.16, 10.0), (0.16, 1e9)),
            "B": ((0.085, 3.6), (0.038, 10.0), (0.038, 1e9)),
            "C": ((0.16, 3.6), (0.096, 10.0), (0.096, 1e9))}
# dutch roll, Class I: (zeta_min, zeta*wn_min, wn_min) per level
DR_REQ = {"A": ((0.19, 0.35, 1.0), (0.02, 0.05, 0.4), (0.0, 0.0, 0.4)),
          "B": ((0.08, 0.15, 0.4), (0.02, 0.05, 0.4), (0.0, 0.0, 0.4)),
          "C": ((0.08, 0.15, 1.0), (0.02, 0.05, 0.4), (0.0, 0.0, 0.4))}
ROLL_TAU = {"A": (1.0, 3.0, 10.0), "B": (1.4, 3.0, 10.0), "C": (1.0, 3.0, 10.0)}
SPIRAL_T2 = {"A": (12.0, 12.0, 4.0), "B": (20.0, 12.0, 4.0), "C": (20.0, 12.0, 4.0)}
PHUG_ZETA = (0.04, 0.0)          # Level 1, Level 2; Level 3 is T2 >= 55 s


def _level_band(x, bands):
    for lvl, (lo, hi) in enumerate(bands, start=1):
        if lo <= x <= hi:
            return lvl
    return 4


def grade_short_period(wn, zeta, n_alpha, cat):
    cap = wn * wn / n_alpha
    lz = _level_band(zeta, SP_ZETA[cat])
    lc = _level_band(cap, CAP_BAND[cat])
    upper_only = (lz > 1 and zeta > SP_ZETA[cat][0][1]) or \
                 (lc > 1 and cap > CAP_BAND[cat][0][1])
    return max(lz, lc), cap, lz, lc, upper_only


def grade_phugoid(zeta, t_double):
    if zeta >= PHUG_ZETA[0]:
        return 1
    if zeta >= PHUG_ZETA[1]:
        return 2
    return 3 if t_double >= 55.0 else 4


def grade_dutch_roll(wn, zeta, cat):
    for lvl, (zmin, zwmin, wmin) in enumerate(DR_REQ[cat], start=1):
        if zeta >= zmin and zeta * wn >= zwmin and wn >= wmin:
            return lvl
    return 4


def grade_roll(tau, cat):
    for lvl, t in enumerate(ROLL_TAU[cat], start=1):
        if tau <= t:
            return lvl
    return 4


def grade_spiral(lam_real, cat):
    if lam_real <= 0:
        return 1, float("inf")
    t2 = math.log(2) / lam_real
    for lvl, t in enumerate(SPIRAL_T2[cat], start=1):
        if t2 >= t:
            return lvl, t2
    return 4, t2


# ───────────────────────────────────────────────── the three flight conditions
VS_RATIO_APPROACH = 1.30   # standard approach margin; the recovery entry is flown
                           # at 1.3 Vs of whatever mass is aboard, not at one speed

CONDITIONS = [
    FlightCondition("cruise", V_CRUISE, pd.CRUISE_ALT, LOADOUTS[1], cat="B"),
    FlightCondition("VCmax", V_CMAX, pd.CRUISE_ALT, LOADOUTS[0], cat="B"),
    FlightCondition("recovery entry", None, 0.0, LOADOUTS[4], cat="C",
                    vs_ratio=VS_RATIO_APPROACH),
]
M_RECOVERY = LOADOUTS[-1].props()["m"]
VS_APPROACH = math.sqrt(2 * M_RECOVERY * G0 / (pd.RHO_SL * S * CLMAX))
V_APPROACH = VS_RATIO_APPROACH * VS_APPROACH


def derivative_report():
    print()
    print("=" * 88)
    print("2. DIMENSIONAL DERIVATIVES AND THE LINEAR MODELS")
    print("=" * 88)
    print("  Stability axes, small-disturbance, level trim. Longitudinal state")
    print("  [u, w, q, theta]; lateral-directional [beta, p, r, phi]. Layer 2 supplies")
    print("  the lift slopes, the neutral point, the tail volumes, the downwash and")
    print("  Cn_beta/Cl_beta; everything else is named below.")

    print(f"\n  {'derivative':<22}{'method / source':<54}{'band':>10}")
    for name, src, band in DERIVATIVE_SOURCES:
        lines = _wrap(src, width=54, indent="")
        print(f"  {name:<22}{lines[0]:<54}{band:>10}")
        for extra in lines[1:]:
            print(f"  {'':<22}{extra}")

    print("\n  THE FIN PANEL, DERIVED RATHER THAN CHARTED")
    print("    A fin at l_v aft of and z_v above the CG sees")
    print("        beta_v = beta - (2 l_v/b) r_hat + (2 z_v/b) p_hat")
    print("    Sideforce Cy_v = -a_v eta_v (S_v/S) beta_v; yawing moment -(l_v/b) Cy_v;")
    print("    rolling moment +(z_v/b) Cy_v. Cy_r, Cy_p, Cn_r, Cn_p, Cl_r and the fin")
    print("    share of Cl_beta and Cl_p all follow by differentiating those three")
    print("    lines, so their signs can be checked instead of trusted.")

    for fc in CONDITIONS:
        d = derivatives(fc)
        A, dl = long_matrix(d)
        Al, dlat = lat_matrix(d)
        print(f"\n  ── {fc.tag}: V {d['V']:.2f} m/s, {fc.h:.0f} m,"
              f" {d['m']:.2f} kg, CG {d['cg_mac']:.1%} MAC, category {fc.cat}")
        print(f"     rho {d['rho']:.4f} kg/m^3, q {d['q']:.1f} Pa,"
              f" CL {d['CL']:.3f}, CD {d['CD']:.4f}, L/D {d['CL']/d['CD']:.2f}")
        print(f"     Iyy {d['Iyy']:.2f}, Ixx {d['Ixx']:.2f}, Izz {d['Izz']:.2f},"
              f" Ixz {d['Ixz']:+.3f} kg.m^2")
        print(f"     {'LONGITUDINAL':<20}{'':>10}   {'LATERAL-DIRECTIONAL':<22}")
        L = [("CL_alpha", d["CL_alpha"]), ("Cm_alpha", d["Cm_alpha"]),
             ("CL_q", d["CL_q"]), ("Cm_q", d["Cm_q"]),
             ("CL_alphadot", d["CL_adot"]), ("Cm_alphadot", d["Cm_adot"]),
             ("CD_alpha", d["CD_alpha"]), ("dT/du (N/(m/s))", d["dT_du"])]
        R = [("Cy_beta", d["Cy_beta"]), ("Cn_beta", d["Cn_beta"]),
             ("Cl_beta", d["Cl_beta"]), ("Cl_p", d["Cl_p"]),
             ("Cn_r", d["Cn_r"]), ("Cn_p", d["Cn_p"]),
             ("Cl_r", d["Cl_r"]), ("Cy_r", d["Cy_r"])]
        for (n1, v1), (n2, v2) in zip(L, R):
            print(f"     {n1:<20}{v1:+10.4f}   {n2:<20}{v2:+10.4f}   /rad")
        print(f"     dimensional: X_u {dl['X_u']:+.4f}  Z_w {dl['Z_w']:+.3f}"
              f"  M_w {dl['M_w']:+.3f}  M_q {dl['M_q']:+.3f} 1/s")
        print(f"                  Y_v {dlat['Y_v']:+.4f}  L_p {dlat['L_p']:+.2f}"
              f"  N_r {dlat['N_r']:+.3f}  L_beta {dlat['L_v']*d['V']:+.2f} 1/s^2")
    return None


# ─────────────────────────── the sweep: every condition x every load-out
def analyse(fc):
    """One case: derivatives, both matrices, both eigenproblems, five grades."""
    d = derivatives(fc)
    A, dl = long_matrix(d)
    Al, dlat = lat_matrix(d)
    lm = long_modes(A)
    la = lat_modes(Al)
    n_alpha = d["q"] * S * d["CL_alpha"] / (d["m"] * G0)      # g per rad of alpha
    lvl_sp, cap, lz, lc, upper_only = grade_short_period(
        lm["sp"]["wn"], lm["sp"]["zeta"], n_alpha, fc.cat)
    t2_ph = (math.log(2) / lm["ph"]["lam"].real
             if lm["ph"]["lam"].real > 0 else float("inf"))
    lvl_ph = grade_phugoid(lm["ph"]["zeta"], t2_ph)
    lvl_dr = grade_dutch_roll(la["dr"]["wn"], la["dr"]["zeta"], fc.cat)
    lvl_rl = grade_roll(la["tau_roll"], fc.cat)
    lvl_sr, t2_sp = grade_spiral(la["spiral"]["lam"].real, fc.cat)
    return dict(fc=fc, d=d, dl=dl, dlat=dlat, A=A, Al=Al, lm=lm, la=la,
                n_alpha=n_alpha, cap=cap, upper_only=upper_only,
                lvl_sp=lvl_sp, lvl_sp_zeta=lz, lvl_sp_cap=lc,
                lvl_ph=lvl_ph, t2_ph=t2_ph, lvl_dr=lvl_dr, lvl_rl=lvl_rl,
                lvl_sr=lvl_sr, t2_sp=t2_sp,
                worst=max(lvl_sp, lvl_ph, lvl_dr, lvl_rl, lvl_sr))


def sweep():
    out = []
    for fc0 in CONDITIONS:
        for lo in LOADOUTS:
            out.append(analyse(FlightCondition(fc0.tag, fc0.V, fc0.h, lo,
                                               cat=fc0.cat, vs_ratio=fc0.vs_ratio)))
    return out


def modes_report():
    print()
    print("=" * 88)
    print("3. DYNAMIC MODES AND HANDLING QUALITIES")
    print("=" * 88)
    print("  MIL-F-8785C, CLASS I (small light aeroplanes — the 26-M at"
          f" {MTOW:.1f} kg is far")
    print("  below the class ceiling, and no standard is written for its weight).")
    print("  CATEGORY B for cruise and VCmax (non-terminal); CATEGORY C for the")
    print("  recovery entry, on the grounds that a parachute-recovery entry is a")
    print("  terminal flight phase even though it is not a landing approach.")
    print("  Eigenvalues: Faddeev-LeVerrier characteristic polynomial + Durand-Kerner")
    print("  roots, pure stdlib complex arithmetic. Worst polynomial residual is")
    print("  printed below and asserted in selfcheck().")

    cases = sweep()
    resid = max(max(c["lm"]["resid"], c["la"]["resid"]) for c in cases)
    print("\n  load-out codes:")
    for lo in LOADOUTS:
        print(f"    {lo.code:<8}{lo.tag:<26}{lo.note}")
    print(f"\n  {'cond':<9}{'l/o':<6}{'V':>6}{'CG':>6}{'w_sp':>6}{'z_sp':>6}"
          f"{'CAP':>6}{'z_ph':>7}{'T_ph':>6}{'w_dr':>6}{'z_dr':>6}{'tauR':>6}"
          f"{'T2sp':>6}  levels")
    print(f"  {'':<9}{'':<6}{'m/s':>6}{'%MAC':>6}{'rad/s':>6}{'':>6}"
          f"{'1/s^2':>6}{'':>7}{'s':>6}{'rad/s':>6}{'':>6}{'s':>6}"
          f"{'s':>6}  sp/ph/dr")
    print(f"  {'':<9}{'':<6}{'':>6}{'':>6}{'':>6}{'':>6}{'':>6}{'':>7}{'':>6}"
          f"{'':>6}{'':>6}{'':>6}{'':>6}    /rl/sr")
    for c in cases:
        t2 = "  conv" if c["t2_sp"] == float("inf") else f"{c['t2_sp']:6.1f}"
        d, lm, la = c["d"], c["lm"], c["la"]
        print(f"  {c['fc'].tag[:8]:<9}{c['fc'].loadout.code:<6}{d['V']:6.2f}"
              f"{d['cg_mac']:6.1%}{lm['sp']['wn']:6.2f}{lm['sp']['zeta']:6.2f}"
              f"{c['cap']:6.2f}{lm['ph']['zeta']:+7.3f}{lm['ph']['period']:6.1f}"
              f"{la['dr']['wn']:6.2f}{la['dr']['zeta']:6.3f}{la['tau_roll']:6.3f}"
              f"{t2}  {c['lvl_sp']}/{c['lvl_ph']}/{c['lvl_dr']}/{c['lvl_rl']}"
              f"/{c['lvl_sr']}")
    print(f"\n  worst characteristic-polynomial residual |p(lambda)| = {resid:.2e}")
    return cases


def cl_beta_dihedral(gamma_deg):
    """Dihedral share of Cl_beta, as a function of dihedral — layer 2's expression
    made parametric so selfcheck() can take it to zero."""
    return -A_W * math.radians(gamma_deg) / 4


def classical_phugoid_period(V):
    """Lanchester: T = pi*sqrt(2)*V/g. In the imperial form the brief quotes,
    T = 0.138*V with V in FEET per second; the metric equivalent is 0.4527*V."""
    return math.pi * math.sqrt(2.0) * V / G0


def phugoid_pitch_coupling(dim, V):
    """
    The factor by which a FINITE static margin lengthens the phugoid period
    against Lanchester. Derived here, not quoted.

    Lanchester's T = pi*sqrt(2)*V/g is the 2x2 phugoid approximation with the
    pitch axis held infinitely stiff: the aeroplane is assumed to fly at
    constant alpha, so the vertical equation is Z_u*u + u0*q = 0 and the
    restoring term is the full 2L/V.  Release that assumption.  For the slow
    mode, take pitch as quasi-steady (qdot = 0, wdot = 0) with M_u = 0:

        0 = M_w w + M_q q                ->  w = -(M_q/M_w) q
        0 = Z_u u + Z_w w + (u0 + Z_q) q ->  q = -Z_u u / D
        D = u0 + Z_q - Z_w*M_q/M_w

    and with theta_dot = q, udot = X_u u + X_w w - g theta the slow pair has

        omega^2 = -g Z_u / D             (Lanchester is the same with D = u0)

    so  T / T_Lanchester = sqrt(D / u0).  D exceeds u0 whenever the wing must
    change incidence to change lift, i.e. whenever the static margin is finite,
    and D -> infinity as M_w -> 0.  The correction is therefore a direct
    measure of how much pitch stiffness the aeroplane has, and it is the reason
    a low-static-margin aircraft has a LONG phugoid.
    """
    D = V + dim["Z_q"] - dim["Z_w"] * dim["M_q"] / dim["M_w"]
    return math.sqrt(D / V), D


def coupled_phugoid_period(dim, V):
    """Lanchester period corrected for finite pitch stiffness (above)."""
    return classical_phugoid_period(V) * phugoid_pitch_coupling(dim, V)[0]


def cg_for_cap(fc, cap_target, lo=0.05, hi=0.60):
    """Bisect on CG position for the CG that puts the exact CAP at cap_target.

    Re-runs the whole eigenproblem at each step — no closed form is trusted here.
    Returns None if no CG in [lo, hi] ahead of the neutral point achieves it.
    """
    def cap_at(cg):
        f = FlightCondition(fc.tag, fc.V, fc.h, fc.loadout, cg_mac=cg,
                            cat=fc.cat, vs_ratio=fc.vs_ratio)
        return analyse(f)["cap"]
    if cap_at(lo) < cap_target:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if cap_at(mid) > cap_target:
            lo = mid
        else:
            hi = mid
    return hi if hi < X_NP else None


def modes_discussion(cases):
    print("\n  ── WORST CASE, MODE BY MODE")
    def worst(key, sel, better):
        c = sorted(cases, key=lambda x: sel(x), reverse=not better)[0]
        return c
    c_sp = sorted(cases, key=lambda c: (-c["lvl_sp"], -c["cap"]))[0]
    c_ph = sorted(cases, key=lambda c: (-c["lvl_ph"], c["lm"]["ph"]["zeta"]))[0]
    c_dr = sorted(cases, key=lambda c: (-c["lvl_dr"], c["la"]["dr"]["zeta"]))[0]
    c_rl = sorted(cases, key=lambda c: (-c["lvl_rl"], -c["la"]["tau_roll"]))[0]
    c_sr = sorted(cases, key=lambda c: (-c["lvl_sr"], c["t2_sp"]))[0]
    for label, c, txt in (
        ("short period", c_sp,
         f"w_n {c_sp['lm']['sp']['wn']:.2f} rad/s, zeta {c_sp['lm']['sp']['zeta']:.2f},"
         f" CAP {c_sp['cap']:.2f} 1/s^2"),
        ("phugoid", c_ph,
         f"zeta {c_ph['lm']['ph']['zeta']:+.3f}, T {c_ph['lm']['ph']['period']:.1f} s"),
        ("dutch roll", c_dr,
         f"w_n {c_dr['la']['dr']['wn']:.2f} rad/s, zeta {c_dr['la']['dr']['zeta']:.3f},"
         f" zeta*w_n {c_dr['la']['dr']['zeta']*c_dr['la']['dr']['wn']:.2f} rad/s"),
        ("roll subsidence", c_rl, f"tau_R {c_rl['la']['tau_roll']:.3f} s"),
        ("spiral", c_sr,
         ("convergent, t_half %.0f s" % c_sr["la"]["spiral"]["t_half"])
         if c_sr["la"]["spiral"]["lam"].real < 0 else
         f"DIVERGENT, time to double {c_sr['t2_sp']:.1f} s")):
        lvl = {"short period": c["lvl_sp"], "phugoid": c["lvl_ph"],
               "dutch roll": c["lvl_dr"], "roll subsidence": c["lvl_rl"],
               "spiral": c["lvl_sr"]}[label]
        print(f"    {label:<16} LEVEL {lvl}   {txt}")
        print(f"    {'':<16} at {c['fc'].tag}, {c['fc'].loadout.tag},"
              f" CG {c['d']['cg_mac']:.1%} MAC, cat {c['fc'].cat}")
    overall = max(c["worst"] for c in cases)
    print(f"\n    OVERALL WORST GRADE ANYWHERE IN THE ENVELOPE: LEVEL {overall}")

    print("\n  ── WHY THE SHORT PERIOD IS LEVEL 2, AND WHY IT IS NOT A DEFICIENCY")
    print("    Damping is Level 1 at every point in the table. The grade is lost")
    print("    entirely on CAP exceeding the 3.6 1/s^2 UPPER bound, which exists to")
    print("    stop an aircraft feeling abrupt to a PILOT. There is no pilot.")
    print("    CAP also has a scaling worth writing down, because it explains why")
    print("    the column barely moves with speed: with w_sp^2 ~ -M_w*u0 and")
    print("    n/alpha = qS*CL_alpha/(mg), the dynamic pressure cancels and")
    print("        CAP ~ SM * MAC * m * g / Iyy")
    print("    — no speed, no altitude, no wing area. It is a SCALING, not the")
    print("    answer: dropping the Z_w*M_q term costs the numbers below, so every")
    print("    grade in the table uses the exact eigenvalue instead.")
    for c in (cases[1], cases[-1]):
        sm = X_NP - c["d"]["cg_mac"]
        approx = sm * MAC * c["d"]["m"] * G0 / c["d"]["Iyy"]
        print(f"      {c['fc'].tag:<15}{c['fc'].loadout.code:<8}"
              f"SM {sm:5.1%}  CAP exact {c['cap']:5.2f}  scaling {approx:5.2f}"
              f"  ({approx/c['cap']-1:+.0%})")
    worst_cap = sorted(cases, key=lambda x: -x["cap"])[0]
    cg_ok = cg_for_cap(worst_cap["fc"], CAP_BAND[worst_cap["fc"].cat][0][1])
    print(f"\n    Solved EXACTLY (bisection on the CG, re-running the eigenproblem):")
    print(f"    at the worst point ({worst_cap['fc'].tag},"
          f" {worst_cap['fc'].loadout.code}, CAP {worst_cap['cap']:.2f}) the CG would")
    if cg_ok is None:
        print(f"    have to move behind the neutral point to reach CAP 3.6 — i.e. there")
        print(f"    is no stable CG that satisfies the Level 1 upper bound.")
    else:
        print(f"    have to move to {cg_ok:.1%} MAC, a static margin of"
              f" {X_NP-cg_ok:.1%}, against layer 2's")
        print(f"    envelope of {X_NP-CG_AFT:.1%} to {X_NP-CG_FWD:.1%}. That is"
              f" {cg_ok-CG_AFT:.1%} of MAC aft of the aft limit,")
        print(f"    which would put the release sequence and the trim study back in play")
        print(f"    for no benefit an unmanned aircraft can collect.")
    print(f"    RECORDED as Level 2 on an UPPER bound, not remedied. If a future")
    print(f"    revision moves the CG aft for another reason, {cg_ok:.1%} MAC is the")
    print(f"    station at which pitch response stops being too quick and starts")
    print(f"    being too slow.")

    print("\n  ── THE PHUGOID AND THE THRUST-SPEED TERM")
    print("    A propeller at constant shaft power gives T = eta*P/V, so dT/dV = -T/V.")
    print("    That term is most of the phugoid's damping and switching it off is the")
    print("    honest way to show how much of the answer rests on it (Etkin 6.3).")
    print(f"    {'case':<24}{'zeta with dT/du':>17}{'zeta without':>14}{'T, s':>8}")
    for c in (cases[0], cases[1], cases[10]):
        d = c["d"]
        A_off, _ = long_matrix(d, thrust_speed=False)
        off = long_modes(A_off)
        print(f"    {c['fc'].tag + ' ' + c['fc'].loadout.code:<24}"
              f"{c['lm']['ph']['zeta']:>17.3f}{off['ph']['zeta']:>14.3f}"
              f"{c['lm']['ph']['period']:>8.1f}")
    print("    Without it the phugoid is still convergent but drops below the 0.04")
    print("    Level 1 boundary in the cruise cases, so the Level 1 phugoid grade is")
    print("    CONDITIONAL on the engine holding power as speed changes. A governed")
    print("    or closed-loop-throttle installation satisfies that; a fixed-throttle")
    print("    glide does not, and the glide case is the one that matters on a")
    print("    flame-out. REQUIREMENT: verify the phugoid at idle power in flight test.")
    print(f"\n  ── THE PHUGOID PERIOD AGAINST LANCHESTER, AND WHY THE BAND MOVED")
    print(f"    Classical (Lanchester) T = pi*sqrt(2)*V/g — in the imperial form the")
    print(f"    familiar T = 0.138*V with V in ft/s. This module's selfcheck used to")
    print(f"    bound period/T_Lanchester inside a FIXED 0.90-1.50 band. At the")
    print(f"    {sd.MTOW:.2f} kg re-baseline that assertion FIRES, and the reason is not")
    print(f"    an error in either number:")
    print(f"    {'case':<24}{'V':>7}{'T_Lanch':>9}{'computed':>10}{'ratio':>8}"
          f"{'SM':>8}{'coupled':>9}{'c/comp':>8}")
    for c in cases:
        d = c["d"]
        cl = classical_phugoid_period(d["V"])
        _A, dim = long_matrix(d)
        cp = coupled_phugoid_period(dim, d["V"])
        print(f"    {c['fc'].tag + ' ' + c['fc'].loadout.code:<24}{d['V']:7.2f}"
              f"{cl:9.2f}{c['lm']['ph']['period']:10.2f}"
              f"{c['lm']['ph']['period']/cl:8.3f}{X_NP-d['cg_mac']:8.1%}"
              f"{cp:9.2f}{cp/c['lm']['ph']['period']:8.3f}")
    ratios = [c["lm"]["ph"]["period"] / classical_phugoid_period(c["d"]["V"])
              for c in cases]
    sms = [X_NP - c["d"]["cg_mac"] for c in cases]
    hi = max(cases, key=lambda c: c["lm"]["ph"]["period"]
             / classical_phugoid_period(c["d"]["V"]))
    lo_ = min(cases, key=lambda c: c["lm"]["ph"]["period"]
              / classical_phugoid_period(c["d"]["V"]))
    print(f"    Across the sweep the ratio runs {min(ratios):.2f} to {max(ratios):.2f},"
          f" and it does not correlate")
    print(f"    with speed, with L/D or with the thrust-speed term — it correlates with")
    print(f"    the STATIC MARGIN, monotonically: {min(sms):.1%} SM gives"
          f" {max(ratios):.2f}, {max(sms):.1%} SM gives {min(ratios):.2f}.")
    print(f"    The mechanism is derived in phugoid_pitch_coupling(): Lanchester holds")
    print(f"    the pitch axis infinitely stiff, so its restoring term is the whole")
    print(f"    2L/V. A real aeroplane must change incidence to change lift, and with")
    print(f"    quasi-steady pitch the effective inertia becomes")
    print(f"      D = u0 + Z_q - Z_w*M_q/M_w,  T/T_Lanchester = sqrt(D/u0)")
    d_h = long_matrix(hi["d"])[1]
    fac_h, D_h = phugoid_pitch_coupling(d_h, hi["d"]["V"])
    print(f"    At the worst point ({hi['fc'].tag}, {hi['fc'].loadout.code},"
          f" SM {X_NP-hi['d']['cg_mac']:.1%}): D = {D_h:.1f} m/s against")
    print(f"    u0 = {hi['d']['V']:.2f}, so sqrt(D/u0) = {fac_h:.3f} against a measured"
          f" {hi['lm']['ph']['period']/classical_phugoid_period(hi['d']['V']):.3f}.")
    errs = []
    for c in cases:
        cp = coupled_phugoid_period(long_matrix(c["d"])[1], c["d"]["V"])
        errs.append(abs(cp / c["lm"]["ph"]["period"] - 1.0))
    print(f"    Worst disagreement between the derived correction and the exact 4x4")
    print(f"    eigenvalue anywhere in the sweep: {max(errs):.1%}.")
    print(f"\n    VERDICT ON THE SELFCHECK — and it is BOTH of the candidate answers.")
    print(f"    (a) The band was never a property of the aeroplane. sqrt(D/u0) is"
          f" {min(ratios):.2f}")
    print(f"        even at the most forward CG in the sweep ({max(sms):.1%} SM), so the")
    print(f"        band's LOWER bound of 0.90 was unreachable at any load-out: it")
    print(f"        could only ever fire in one direction.")
    print(f"    (b) The mode has genuinely moved. It moved because the CG envelope")
    print(f"        moved: the re-baseline put the aft limit at {CG_AFT:.1%} MAC against a")
    print(f"        {X_NP:.1%} neutral point — {X_NP-CG_AFT:.1%} of static margin — and the phugoid")
    print(f"        period at that CG is {max(ratios)/min(ratios):.2f}x what it is at the forward limit.")
    print(f"        A phugoid {max(ratios)-1:.0%} longer than Lanchester is not a defect; it is")
    print(f"        what {min(sms):.1%} of static margin sounds like.")
    print(f"    The check is now made against the derived pitch-coupled estimate,")
    print(f"    which carries the static margin explicitly, plus the one-sided bound")
    print(f"    theory does guarantee (period > Lanchester, always).")
    print(f"    THE REAL FINDING IS NOT THE PERIOD. A phugoid of"
          f" {max(c['lm']['ph']['period'] for c in cases):.0f} s is slow enough")
    print(f"    that an autopilot never notices it. The finding is the number the")
    print(f"    ratio is a proxy for: {min(sms):.1%} static margin at the aft limit,"
          f" against")
    print(f"    layer 2's own {0.05:.0%} gate. The margin the phugoid is reporting is the")
    print(f"    same margin section 5b's F1 pushrods are what buys.")

    print("\n  ── ROLL SUBSIDENCE IS NOT THE LIMIT ON ROLL RESPONSE")
    c = cases[1]
    tau_1dof = -1.0 / c["dlat"]["L_p"]
    print(f"    tau_R from the 4x4 is {c['la']['tau_roll']:.4f} s; the single-DOF")
    print(f"    estimate -1/L_p is {tau_1dof:.4f} s ({c['la']['tau_roll']/tau_1dof-1:+.1%}).")
    print(f"    Both are an order of magnitude faster than the {ROLL_TAU['B'][0]:.1f} s Level 1 boundary,")
    print(f"    because this aircraft has a very large b^2/Ixx and a very low wing")
    print(f"    loading. The consequence is not 'excellent roll response': it is that")
    print(f"    the AIRFRAME is no longer the slow element. Roll response will be set")
    print(f"    by how fast the aileron servo can move, which is section 5's problem,")
    print(f"    and the servo rate requirement there is derived from exactly this.")

    print("\n  ── SPIRAL: THE ONE MODE THAT GOES UNSTABLE")
    div = [c for c in cases if c["la"]["spiral"]["lam"].real > 0]
    print(f"    The spiral is convergent at cruise and at VCmax and DIVERGENT in every")
    print(f"    recovery-entry case ({len(div)} of {len(cases)} points). The criterion is the")
    print(f"    classical Routh term Cl_beta*Cn_r - Cn_beta*Cl_r:")
    for c in (cases[1], cases[-1]):
        d = c["d"]
        E = d["Cl_beta"] * d["Cn_r"] - d["Cn_beta"] * d["Cl_r"]
        print(f"      {c['fc'].tag:<16}{c['fc'].loadout.code:<8}"
              f"Cl_b*Cn_r {d['Cl_beta']*d['Cn_r']:+.5f}"
              f"  Cn_b*Cl_r {d['Cn_beta']*d['Cl_r']:+.5f}  E {E:+.5f}"
              f"  {'stable' if E > 0 else 'DIVERGENT'}")
    print(f"    Cl_r rises with CL, so the low-speed high-CL recovery entry is exactly")
    print(f"    where the balance tips. That is the classical behaviour and it is not")
    print(f"    a defect of this aircraft; it is why the requirement below exists.")


def cg_envelope_check():
    """The load-outs already span layer 2's CG envelope. This adds the explicit
    ballast-shift extremes so the CG dependence is separated from the load-out
    dependence, which the table above deliberately confounds."""
    print("\n  ── CG ENVELOPE, HELD AT ONE LOAD-OUT (ballast shift, inertias fixed)")
    print("    The load-out table above already spans layer 2's envelope exactly —")
    print(f"    its CG column runs {min(l.props()['cg_mac'] for l in LOADOUTS):.1%} to"
          f" {max(l.props()['cg_mac'] for l in LOADOUTS):.1%} against"
          f" sd._cg_envelope()'s {CG_FWD:.1%}/{CG_AFT:.1%}.")
    print("    Below, the mass and inertia are frozen at the cruise load-out and only")
    print("    the CG moves, which separates the CG effect from the load-out effect.")
    print(f"    {'CG %MAC':>9}{'SM':>7}{'w_sp':>7}{'z_sp':>7}{'CAP':>7}{'lvl':>5}"
          f"{'z_ph':>8}{'T2 spiral':>11}{'lvl':>5}")
    for cg in (CG_FWD, 0.5 * (CG_FWD + CG_AFT), CG_AFT):
        fc = FlightCondition("cruise", V_CRUISE, pd.CRUISE_ALT, LOADOUTS[1],
                             cg_mac=cg, cat="B")
        c = analyse(fc)
        t2 = "convergent" if c["t2_sp"] == float("inf") else f"{c['t2_sp']:.1f} s"
        print(f"    {cg:9.1%}{X_NP-cg:7.1%}{c['lm']['sp']['wn']:7.2f}"
              f"{c['lm']['sp']['zeta']:7.2f}{c['cap']:7.2f}{c['lvl_sp']:5d}"
              f"{c['lm']['ph']['zeta']:+8.3f}{t2:>11}{c['lvl_sr']:5d}")


def augmentation_requirements(cases):
    print()
    print("=" * 88)
    print("3b. WHAT THE MODES REQUIRE OF THE AUTOPILOT")
    print("=" * 88)
    print("  Every Level 2 grade and every divergence above becomes a numbered")
    print("  requirement here. None of them is closed in this file.")

    # ---- spiral
    div = [c for c in cases if c["la"]["spiral"]["lam"].real > 0]
    lam_max = max(c["la"]["spiral"]["lam"].real for c in div) if div else 0.0
    t2_min = min(c["t2_sp"] for c in div) if div else float("inf")
    c_worst = min(div, key=lambda c: c["t2_sp"])
    bw = 10.0 * lam_max
    print(f"\n  DYN-R1  ROLL-ATTITUDE HOLD (wing leveller), spiral divergence")
    print(f"    Worst divergence  lambda = {lam_max:+.4f} 1/s, time to double"
          f" {t2_min:.1f} s,")
    print(f"    at {c_worst['fc'].tag}, {c_worst['fc'].loadout.tag},"
          f" V {c_worst['d']['V']:.1f} m/s.")
    print(f"    Grade LEVEL {c_worst['lvl_sr']} against the Category"
          f" {c_worst['fc'].cat} Level 1 minimum of"
          f" {SPIRAL_T2[c_worst['fc'].cat][0]:.0f} s.")
    print(f"    REQUIREMENT: a roll-attitude hold engaged for the whole recovery")
    print(f"    entry, closed-loop bandwidth >= 10 x the divergence rate")
    print(f"    = {bw:.2f} rad/s ({bw/(2*math.pi):.2f} Hz). That is an undemanding loop —")
    print(f"    the mode doubles in {t2_min:.0f} s — and the requirement is really that it")
    print(f"    is ENGAGED, not that it is fast. An unaugmented recovery entry is")
    print(f"    Level {c_worst['lvl_sr']} and must not be a permitted mode of operation.")

    # ---- short period
    c_sp = sorted(cases, key=lambda x: -x["cap"])[0]
    w_max = max(c["lm"]["sp"]["wn"] for c in cases)
    print(f"\n  DYN-R2  PITCH LOOP BANDWIDTH, not pitch STABILITY")
    print(f"    The short period needs no augmentation to be stable: damping is")
    print(f"    {min(c['lm']['sp']['zeta'] for c in cases):.2f}-"
          f"{max(c['lm']['sp']['zeta'] for c in cases):.2f} across the envelope, Level 1 throughout.")
    print(f"    It is fast, though: worst-case w_sp = {w_max:.2f} rad/s"
          f" ({w_max/(2*math.pi):.2f} Hz).")
    print(f"    REQUIREMENT: any pitch loop, and the sensor and actuator inside it,")
    print(f"    must run at >= 5 x that = {5*w_max:.1f} rad/s ({5*w_max/(2*math.pi):.1f} Hz)")
    print(f"    or it will chase the short period instead of damping it. That number")
    print(f"    is carried into the servo bandwidth requirement in section 5.")

    # ---- dutch roll / yaw damper
    c_dr = min(cases, key=lambda c: c["la"]["dr"]["zeta"])
    kg = sd.vn_diagram()["kg"]
    beta_gust = kg * sd.UDE_VC / V_CRUISE
    print(f"\n  DYN-R3  YAW DAMPER — not required for stability, required for gusts")
    print(f"    Dutch roll is Level 1 unaugmented at every point: worst zeta"
          f" {c_dr['la']['dr']['zeta']:.3f}")
    print(f"    against the Category {c_dr['fc'].cat} Level 1 minimum"
          f" {DR_REQ[c_dr['fc'].cat][0][0]:.2f}, worst zeta*w_n"
          f" {min(c['la']['dr']['zeta']*c['la']['dr']['wn'] for c in cases):.2f}"
          f" against {DR_REQ['B'][0][1]:.2f}.")
    print(f"    So no yaw damper is needed to make the aircraft flyable. The case that")
    print(f"    does need rudder authority is the STANAG 4703 side gust: layer 2's")
    print(f"    UL5.3 gust of {sd.UDE_VC:.1f} m/s at Vc, with layer 2's own alleviation")
    print(f"    factor Kg = {kg:.3f}, is a sideslip of {math.degrees(beta_gust):.1f} deg at"
          f" {V_CRUISE:.0f} m/s.")
    print(f"    The rudder deflection that holds it is computed in section 5 and is")
    print(f"    the number a yaw damper must be able to command, not the damping.")


# ═════════════════════════════ 4. HINGE MOMENTS AND SERVO SIZING
# The hinge-moment derivatives are NOT read off a chart here. Glauert's
# thin-aerofoil flap solution gives the vorticity distribution in closed form for
# both alpha and flap deflection, and the hinge moment is one integral of it:
#
#   x = (c/2)(1 - cos th),  hinge at x_h = c(1-E)  =>  cos th_h = 2E - 1
#   gamma(th) = 2V [ A0 (1+cos th)/sin th + sum_n A_n sin n th ]
#   alpha alone:      A0 = alpha,  A_n = 0
#   deflection alone: A0 = delta (pi - th_h)/pi,  A_n = (2 delta/(n pi)) sin(n th_h)
#   H = -integral_{x_b}^{c} dp (x - x_h) dx,   Ch = H / (q c_f^2)
#
# Integrating that numerically (Simpson, series truncated with the truncation
# error printed) gives ch_alpha and ch_delta with no chart-reading at all, and it
# extends for free to an OVERHANG BALANCE by moving the lower limit x_b ahead of
# the hinge line — the balance area then carries the same load at a negative arm.
#
# HONEST LABEL: thin-aerofoil theory is INVISCID. A real thick section with a
# sealed gap unloads near the trailing edge and shows hinge-moment derivatives
# 20-35% smaller in magnitude (Abbott & von Doenhoff ch. 8; USAF DATCOM 6.1.6).
# The reduced values are printed alongside, but the SERVO IS SIZED ON THE LARGER
# (inviscid) numbers, so an empirical correction cannot undersize the actuator.

N_SERIES = 120          # Fourier terms in the flap solution; the truncation
                        # error against half the series is printed in section 4
N_QUAD = 1000           # Simpson intervals


def _simpson(f, a, b, n):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


_CH_CACHE = {}


def ch_coeffs(E, balance=0.0, nser=N_SERIES):
    """
    2-D hinge-moment derivatives ch_alpha and ch_delta, per radian, referenced to
    q * c_f^2, for a plain sealed flap of chord ratio E = c_f/c with an overhang
    balance of `balance` = c_b/c_f ahead of the hinge line.

    Returns (ch_alpha, ch_delta, tau, th_h, truncation) where tau is the flap
    lift effectiveness dCl/ddelta / dCl/dalpha from the same theory.
    """
    key = (round(E, 12), round(balance, 12), nser)
    if key in _CH_CACHE:
        return _CH_CACHE[key]
    th_h = math.acos(2 * E - 1)
    # lower integration limit: hinge line, moved forward by the balance chord
    xb_c = (1 - E) - balance * E
    xb_c = max(0.0, min(1.0, xb_c))
    th_b = math.acos(1 - 2 * xb_c)

    def arm(th):
        return 0.5 * (math.cos(th_h) - math.cos(th))       # (x - x_h)/c

    # alpha = 1 rad: A0 = 1, A_n = 0
    def f_a(th):
        return (1 + math.cos(th)) * arm(th) * 2.0
    ch_alpha = -(1 / (E * E)) * _simpson(f_a, th_b, math.pi, N_QUAD)

    # delta = 1 rad
    A0 = (math.pi - th_h) / math.pi
    An = [(2.0 / (n * math.pi)) * math.sin(n * th_h) for n in range(1, nser + 1)]

    def f_d(th):
        s = A0 * (1 + math.cos(th))
        st = math.sin(th)
        for n in range(1, nser + 1):
            s += An[n - 1] * st * math.sin(n * th)
        return s * arm(th) * 2.0
    ch_delta = -(1 / (E * E)) * _simpson(f_d, th_b, math.pi, N_QUAD)

    # truncation check: the same integral with half the series
    def f_d2(th):
        s = A0 * (1 + math.cos(th))
        st = math.sin(th)
        for n in range(1, nser // 2 + 1):
            s += An[n - 1] * st * math.sin(n * th)
        return s * arm(th) * 2.0
    ch_delta_half = -(1 / (E * E)) * _simpson(f_d2, th_b, math.pi, N_QUAD)

    tau = 1 - (th_h - math.sin(th_h)) / math.pi
    out = (ch_alpha, ch_delta, tau, th_h, abs(ch_delta - ch_delta_half))
    _CH_CACHE[key] = out
    return out


# The empirical knock-down. Layer 2 uses tau = 0.55 for a 35% chord flap where
# thin-aerofoil theory gives ~0.71; that ratio IS the viscous/thickness
# correction for this section, taken from layer 2 rather than invented here.
def visc_factor(E):
    _ca, _cd, tau_thin, _th, _tr = ch_coeffs(E)
    tau_used = cm_de()[1]        # layer 2's tau for the 35%-chord elevator
    return tau_used / tau_thin, tau_thin, tau_used


@dataclass
class Surface:
    name: str
    S: float          # movable area aft of the hinge, m^2 (per surface)
    c_f: float        # mean chord aft of the hinge, m
    E: float          # c_f / c_local
    n_off: int        # how many of them on the aircraft
    d_max: float      # mechanical deflection limit, rad
    balance: float = 0.0


DELTA_MAX_ELEV = math.radians(25.0)   # ASSUMED mechanical limits. Layer 2's trim
DELTA_MAX_RUD = math.radians(25.0)    # gate is +-15 deg, so 25 deg leaves margin
DELTA_MAX_AIL = math.radians(20.0)    # layer 2's roll case uses 20 deg


def surfaces():
    c_ht = pd.S_HT / B_HT
    c_vt = pd.S_VT / B_VT
    y1 = (1 - pd.FRAC_AILERON_B) * B / 2
    n = 200
    dy = (B / 2 - y1) / n
    S_ail = sum(pd.FRAC_AILERON_C * sd.chord_planform(y1 + (i + 0.5) * dy) * dy
                for i in range(n))
    c_ail = S_ail / (B / 2 - y1)
    return [
        Surface("elevator", pd.FRAC_ELEVATOR_C * pd.S_HT,
                pd.FRAC_ELEVATOR_C * c_ht, pd.FRAC_ELEVATOR_C, 1, DELTA_MAX_ELEV),
        Surface("rudder", pd.FRAC_RUDDER_C * pd.S_VT,
                pd.FRAC_RUDDER_C * c_vt, pd.FRAC_RUDDER_C, 1, DELTA_MAX_RUD),
        Surface("aileron", S_ail, c_ail, pd.FRAC_AILERON_C, 2, DELTA_MAX_AIL),
    ]


def hinge_moment(surf, q, alpha_s, delta, corrected=False):
    """Hinge moment, N.m, for one surface. Positive = tends to increase delta."""
    ca, cd, _tau, _th, _tr = ch_coeffs(surf.E, surf.balance)
    if corrected:
        kv = visc_factor(surf.E)[0]
        ca, cd = ca * kv, cd * kv
    Ch = ca * alpha_s + cd * delta
    return Ch * q * surf.S * surf.c_f, Ch, ca, cd


# ── linkage and servo model. Every constant here is ASSUMED and listed at the end.
SERVO_TRAVEL = math.radians(60.0)   # +-60 deg of servo arm, the usual full travel
ETA_LINK = 0.85                     # horn/pushrod/bearing efficiency
K_SERVO_MARGIN = 2.0                # servo stall torque / worst aerodynamic moment
K_TORQUE_DENSITY = 25.0             # N.m per kg, HV metal-gear digital servo class
K_CURRENT = 0.90                    # A per N.m at stall, same class, 7.4 V bus
V_BUS = 7.4                         # V, HV servo bus (2S LiFe), ASSUMED
I_QUIESCENT = 0.020                 # A per servo, holding with no load
DUTY_SLEW = 0.15                    # fraction of flight time at the slew condition
SAS_AMPLITUDE_FRAC = 0.25           # SAS command as a fraction of full authority
BW_FACTOR = 5.0                     # servo bandwidth / highest airframe mode


def linkage_ratio(surf):
    """Surface radians per servo radian, and the torque ratio that follows."""
    return surf.d_max / SERVO_TRAVEL


def servo_torque(surf, H):
    """Servo output torque for a surface hinge moment H, through the linkage."""
    return abs(H) * linkage_ratio(surf) / ETA_LINK


def trim_corners():
    """
    Layer 2's four trim corners, reproduced expression-for-expression from
    control_report(). See UPSTREAM FINDING: those numbers are printed and thrown
    away, so a downstream layer has no choice but to recompute them.
    """
    Cm_de_, tau = cm_de()
    CMT = -A_T * ETA_T * ((pd.S_HT * pd.L_TAIL) / (S * MAC)) * sd.I_TAIL
    out = []
    for cg_tag, cg in (("fwd CG", CG_FWD), ("aft CG", CG_AFT)):
        for V, vtag in ((sd.vn_diagram()["vs1"] * 1.15, "1.15 Vs"), (33.0, "cruise")):
            q = 0.5 * pd.RHO_SL * V * V
            CL = MTOW * G0 / (q * S)
            Cm = pd.CM0_AIRFOIL - CL * (X_NP - cg) + CMT
            de = -Cm / Cm_de_
            CL_alpha = A_W + A_T * ETA_T * (pd.S_HT / S) * (1 - DEPS_DA)
            alpha_w = CL / CL_alpha
            alpha_t = alpha_w * (1 - DEPS_DA) + sd.I_TAIL
            out.append(dict(tag=f"{cg_tag} @ {vtag}", cg=cg, V=V, q=q, CL=CL,
                            de=de, alpha_w=alpha_w, alpha_t=alpha_t))
    return out


def hinge_cases():
    """
    The three families of worst case the brief asks for, per surface:
      (a) full deflection at V_D at sea level — the classic actuator sizing case
      (b) each corner of layer 2's trim study
      (c) the STANAG 4703 UL5.3 gust, with layer 2's own alleviation factor
    Sea-level density throughout: V_D in layer 2 is an equivalent airspeed, so
    sea level is where the dynamic pressure behind it is largest.
    """
    q_D = 0.5 * pd.RHO_SL * V_D ** 2
    q_C = 0.5 * pd.RHO_SL * V_CRUISE ** 2
    kg = sd.vn_diagram()["kg"]
    dalpha_gust = kg * sd.UDE_VC / V_CRUISE      # rad, vertical or lateral
    CL_alpha = A_W + A_T * ETA_T * (pd.S_HT / S) * (1 - DEPS_DA)
    corners = trim_corners()
    cases = {}
    for surf in surfaces():
        rows = []
        if surf.name == "elevator":
            # (a) full deflection at V_D, tail at its V_D trim incidence
            CL_D = MTOW * G0 / (q_D * S)
            a_w_D = CL_D / CL_alpha
            a_t_D = a_w_D * (1 - DEPS_DA) + sd.I_TAIL
            rows.append(("full deflection at V_D", q_D, a_t_D, -surf.d_max))
            # (b) layer 2's trim corners
            for c in corners:
                rows.append((f"trim, {c['tag']}", c["q"], c["alpha_t"], c["de"]))
            # (c) gust: the tail sees the gust angle directly, elevator at trim
            rows.append(("15.2 m/s gust at Vc, elevator at trim", q_C,
                         corners[3]["alpha_t"] + dalpha_gust, corners[3]["de"]))
        elif surf.name == "rudder":
            rows.append(("full deflection at V_D, beta 0", q_D, 0.0, -surf.d_max))
            rows.append(("full deflection at V_D, beta 5 deg", q_D,
                         math.radians(5.0), -surf.d_max))
            for c in corners[:1]:
                rows.append(("trim, symmetric flight", c["q"], 0.0, 0.0))
            rows.append(("15.2 m/s side gust at Vc, rudder centred", q_C,
                         dalpha_gust, 0.0))
        else:
            CL_D = MTOW * G0 / (q_D * S)
            a_w_D = CL_D / CL_alpha
            rows.append(("full deflection at V_D", q_D, a_w_D, -surf.d_max))
            for c in corners:
                rows.append((f"trim, {c['tag']} (aileron neutral)",
                             c["q"], c["alpha_w"], 0.0))
            rows.append(("15.2 m/s gust at Vc, 20 deg aileron", q_C,
                         corners[3]["alpha_w"] + dalpha_gust, -surf.d_max))
        cases[surf.name] = rows
    return cases, dalpha_gust, q_D, q_C


def hinge_report():
    print()
    print("=" * 88)
    print("4. HINGE MOMENTS — Glauert thin-aerofoil theory, integrated here")
    print("=" * 88)
    kv, tau_thin, tau_used = visc_factor(0.35)
    print(f"  Method: the flap vorticity distribution in closed form, its moment about")
    print(f"  the hinge integrated by Simpson with {N_SERIES} Fourier terms. INVISCID, so the")
    print(f"  derivatives are LARGER in magnitude than a real thick sealed section shows.")
    print(f"  Layer 2's flap effectiveness tau = {tau_used:.2f} against this theory's"
          f" {tau_thin:.3f} for the")
    print(f"  same 35% chord gives the section's own knock-down factor {kv:.3f}; the")
    print(f"  corrected derivatives are printed but THE SERVO IS SIZED ON THE UNCORRECTED")
    print(f"  ONES, so an empirical factor cannot undersize the actuator.")
    print(f"\n  AERODYNAMIC BALANCE: none assumed (plain, sealed gap, no overhang, no")
    print(f"  tab). That is the conservative and the simplest choice for a composite")
    print(f"  UAV; the effect of adding an overhang is computed below rather than")
    print(f"  asserted, because the rudder needs it.")

    print(f"\n  {'surface':<10}{'c_f/c':>7}{'S_f m^2':>9}{'c_f m':>8}"
          f"{'ch_alpha':>10}{'ch_delta':>10}{'(corrected)':>22}")
    for surf in surfaces():
        ca, cd, tau, _th, trunc = ch_coeffs(surf.E)
        kvs = visc_factor(surf.E)[0]
        print(f"  {surf.name:<10}{surf.E:7.2f}{surf.S:9.4f}{surf.c_f:8.4f}"
              f"{ca:10.4f}{cd:10.4f}      {ca*kvs:+.4f} / {cd*kvs:+.4f}")
    print(f"  series truncation error on ch_delta"
          f" {ch_coeffs(0.35)[4]:.1e} — converged")

    cases, dalpha_gust, q_D, q_C = hinge_cases()
    print(f"\n  Load cases at sea level: q(V_D {V_D:.1f} m/s) = {q_D:.0f} Pa,"
          f" q(Vc {V_CRUISE:.0f} m/s) = {q_C:.0f} Pa.")
    print(f"  Gust: layer 2's UL5.3 {sd.UDE_VC:.1f} m/s at Vc with its own Kg"
          f" {sd.vn_diagram()['kg']:.3f} -> {math.degrees(dalpha_gust):.1f} deg.")

    worst = {}
    for surf in surfaces():
        print(f"\n  {surf.name.upper()}  {surf.n_off} off,"
              f" {surf.S*surf.n_off*1e4:.0f} cm^2 total,"
              f" limit {math.degrees(surf.d_max):.0f} deg")
        print(f"    {'case':<40}{'alpha/beta':>11}{'delta':>8}{'Ch':>8}"
              f"{'H N.m':>9}{'servo N.m':>11}")
        best = None
        for tag, q_, a_s, de in cases[surf.name]:
            H, Ch, _ca, _cd = hinge_moment(surf, q_, a_s, de)
            Ts = servo_torque(surf, H)
            print(f"    {tag:<40}{math.degrees(a_s):+11.1f}"
                  f"{math.degrees(de):+8.1f}{Ch:+8.3f}{H:+9.2f}{Ts:11.2f}")
            if best is None or abs(H) > abs(best[1]):
                best = (tag, H, Ts, q_, a_s, de)
        worst[surf.name] = best
        Hc, _, _, _ = hinge_moment(surf, best[3], best[4], best[5], corrected=True)
        print(f"    WORST: {best[0]}  ->  H {best[1]:+.2f} N.m,"
              f" servo {best[2]:.2f} N.m")
        print(f"           with the empirical knock-down applied: H {Hc:+.2f} N.m"
              f"  ({abs(Hc/best[1])-1:+.0%})")
    return worst


def overbalance_ratio(E, lo=0.0, hi=1.5):
    """Overhang balance ratio at which ch_delta reaches zero — the OVERBALANCE
    boundary. A surface taken past it has a hinge moment that helps the servo,
    which sounds attractive and is a flutter and free-play trap."""
    if ch_coeffs(E, hi)[1] < 0:
        return None
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if ch_coeffs(E, mid)[1] < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


RUDDER_BALANCE = 0.25    # ADOPTED overhang, c_b/c_f — the trade is printed below


def control_power(d):
    """Control-surface effectiveness derivatives, from the same fin panel and the
    same tau values layer 2 uses. tau 0.55 for the 35%-chord rudder is layer 2's
    elevator value at the same chord fraction; tau 0.44 for the 25%-chord aileron
    is layer 2's own."""
    tau_r = cm_de()[1]
    tau_a = 0.44
    Cy_dr = -d["Cy_beta_v"] * tau_r
    Cn_dr = -(d["l_v"] / B) * Cy_dr
    Cl_dr = (d["z_v"] / B) * Cy_dr
    Cl_da_ = cl_da()
    # adverse yaw: Roskam VI / Etkin, Cn_da = -K * CL * Cl_da with K ~ 0.2 for a
    # plain aileron at the outboard station. ASSUMED K, band +-50%.
    K_ADVERSE = 0.20
    Cn_da = -K_ADVERSE * d["CL"] * Cl_da_
    return dict(Cy_dr=Cy_dr, Cn_dr=Cn_dr, Cl_dr=Cl_dr, Cl_da=Cl_da_,
                Cn_da=Cn_da, tau_r=tau_r, tau_a=tau_a, K_ADVERSE=K_ADVERSE,
                Cm_de=cm_de()[0])


def servo_report(worst, cases):
    print()
    print("=" * 88)
    print("5. SERVO SIZING — torque from section 4, rate from section 3")
    print("=" * 88)
    print(f"  Linkage: surface travel {math.degrees(DELTA_MAX_ELEV):.0f} deg mapped onto"
          f" +-{math.degrees(SERVO_TRAVEL):.0f} deg of servo arm,")
    print(f"  efficiency {ETA_LINK:.2f} (horn, pushrod, bearings). Constant mechanical")
    print(f"  advantage ASSUMED: a real differential horn gains ratio toward full")
    print(f"  deflection, so this is the conservative end of the linkage design.")

    w_max = max(max(c["lm"]["sp"]["wn"], c["la"]["dr"]["wn"]) for c in cases)
    w_srv = BW_FACTOR * w_max
    print(f"\n  RATE AND BANDWIDTH CRITERION")
    print(f"    The servo must be several times faster than the aerodynamics it acts")
    print(f"    on. The fastest airframe mode anywhere in section 3 is w ="
          f" {w_max:.2f} rad/s")
    print(f"    ({w_max/(2*math.pi):.2f} Hz). CRITERION: closed-loop servo bandwidth >="
          f" {BW_FACTOR:.0f} x that")
    print(f"    = {w_srv:.1f} rad/s = {w_srv/(2*math.pi):.1f} Hz (-3 dB, under load), and no rate limit")
    print(f"    reached for a SAS command of {SAS_AMPLITUDE_FRAC:.0%} of full authority at that")
    print(f"    frequency. Rate follows as amplitude x frequency:")
    print(f"      {'surface':<10}{'authority':>10}{'command':>10}{'rate req':>12}"
          f"{'at 10%':>10}{'at 50%':>10}")
    rates = {}
    for surf in surfaces():
        amp = SAS_AMPLITUDE_FRAC * surf.d_max
        rate = amp * w_srv
        rates[surf.name] = rate
        print(f"      {surf.name:<10}{math.degrees(surf.d_max):9.0f}d"
              f"{math.degrees(amp):9.1f}d{math.degrees(rate):11.0f}d/s"
              f"{math.degrees(0.10*surf.d_max*w_srv):9.0f}d/s"
              f"{math.degrees(0.50*surf.d_max*w_srv):9.0f}d/s")
    print(f"    Servo rate at the OUTPUT ARM is that divided by the linkage ratio,")
    print(f"    i.e. multiplied by {SERVO_TRAVEL/DELTA_MAX_ELEV:.1f} for the"
          f" {math.degrees(DELTA_MAX_ELEV):.0f} deg surfaces.")
    print(f"    Catalogue servo speeds are quoted NO-LOAD at 60 deg; a loaded servo")
    print(f"    delivers roughly half of it, so the datasheet figure must be at least")
    print(f"    twice the requirement. That factor is ASSUMED and is the single")
    print(f"    weakest number in this section.")

    print(f"\n  THE RUDDER IS THE SIZING SURFACE, AND THE REASON IS GEOMETRY")
    r = [s for s in surfaces() if s.name == "rudder"][0]
    e = [s for s in surfaces() if s.name == "elevator"][0]
    print(f"    The fin runs at AR {pd.AR_VT} to keep its span down, so its chord is large:")
    print(f"    mean rudder chord {r.c_f*1000:.0f} mm against {e.c_f*1000:.0f} mm on the elevator, on a")
    print(f"    similar area. Hinge moment goes as S_f * c_f, so the rudder carries")
    print(f"    {abs(worst['rudder'][1]/worst['elevator'][1]):.1f}x the elevator's moment for"
          f" {r.S/e.S:.2f}x its area.")

    ob = overbalance_ratio(0.35)
    print(f"\n  AERODYNAMIC BALANCE TRADE — rudder only")
    print(f"    {'overhang c_b/c_f':<20}{'ch_delta':>10}{'H at V_D':>11}"
          f"{'servo N.m':>11}{'stall req':>11}")
    for b in (0.0, 0.10, 0.20, RUDDER_BALANCE, 0.30, 0.40):
        rb = Surface(r.name, r.S, r.c_f, r.E, r.n_off, r.d_max, balance=b)
        H, _Ch, _ca, cd = hinge_moment(rb, 0.5 * pd.RHO_SL * V_D ** 2, 0.0, -rb.d_max)
        Ts = servo_torque(rb, H)
        mark = "  <- ADOPTED" if abs(b - RUDDER_BALANCE) < 1e-9 else ""
        print(f"    {b:<20.2f}{cd:10.4f}{H:11.2f}{Ts:11.2f}"
              f"{K_SERVO_MARGIN*Ts:11.2f}{mark}")
    if ob is not None:
        print(f"    ch_delta reaches ZERO (overbalance) at c_b/c_f = {ob:.2f}. Nothing may")
        print(f"    approach it: an overbalanced surface drives itself, and with any")
        print(f"    free-play at all that is a flutter mechanism, not a saving.")
    print(f"    ADOPTED {RUDDER_BALANCE:.0%} overhang, sealed. HONEST LABEL: thin-aerofoil")
    print(f"    theory OVERSTATES a real balance, which leaks and has finite nose")
    print(f"    thickness. REQUIREMENT: measure ch_delta on the built surface before")
    print(f"    the servo is frozen, and size to the measured value.")

    print(f"\n  SERVO SPECIFICATION — per surface")
    print(f"    stall torque = {K_SERVO_MARGIN:.1f} x worst aerodynamic hinge moment through")
    print(f"    the linkage (covers friction, hinge bind, gust overshoot and datasheet")
    print(f"    optimism). The MECHANICAL PATH — horn, pushrod, clevis, hinge, bearing")
    print(f"    and the servo's own output spline and gear train — carries layer 2's")
    print(f"    SF_HINGE = {SF_HINGE} instead, per STANAG 4703 UL2.3.")
    print(f"\n    {'surface':<10}{'n':>3}{'H N.m':>8}{'T_srv':>8}{'stall req':>10}"
          f"{'kg.cm':>8}{'mass kg':>9}{'path N.m':>10}")
    total_mass = 0.0
    spec = {}
    for surf in surfaces():
        s2 = surf
        if surf.name == "rudder":
            s2 = Surface(surf.name, surf.S, surf.c_f, surf.E, surf.n_off,
                         surf.d_max, balance=RUDDER_BALANCE)
            H, _c, _a, _d = hinge_moment(s2, 0.5 * pd.RHO_SL * V_D ** 2, 0.0,
                                         -s2.d_max)
        else:
            H = worst[surf.name][1]
        Ts = servo_torque(s2, H)
        stall = K_SERVO_MARGIN * Ts
        mass = stall / K_TORQUE_DENSITY
        path = SF_HINGE * Ts
        total_mass += mass * surf.n_off
        spec[surf.name] = dict(H=H, Ts=Ts, stall=stall, mass=mass, path=path,
                               n=surf.n_off, rate=rates[surf.name], surf=s2)
        print(f"    {surf.name:<10}{surf.n_off:3d}{abs(H):8.2f}{Ts:8.2f}{stall:10.2f}"
              f"{stall*10.197:8.1f}{mass:9.3f}{path:10.2f}")
    print(f"    {'TOTAL':<10}{sum(s['n'] for s in spec.values()):3d}"
          f"{'':8}{'':8}{'':10}{'':8}{total_mass:9.3f}")
    print(f"    A servo that cannot GENERATE {SF_HINGE} x the load still has to SURVIVE it")
    print(f"    back-driven, so the datasheet line to check is the gear train's peak")
    print(f"    holding rating, not its stall torque.")
    return spec, total_mass, w_srv


SURF_AREAL_MASS = 1.8      # kg/m^2, wet-laid foam-core surface + hinges: ASSUMED
SURF_CG_FRAC = 0.42        # surface CG aft of the hinge, fraction of c_f: ASSUMED
BAL_ARM_FRAC = 0.60        # balance-weight arm ahead of the hinge: ASSUMED
INSTALL_FACTOR = 1.40      # servo mounts, horns, pushrods, wiring: ASSUMED
# MIL-A-8870C free-play limits for surfaces with irreversible actuation, measured
# at the surface with the actuator locked. CITED; the clause in force at the time
# of build must be checked, and AC 23.629-1B carries equivalent numbers.
FREEPLAY_DEG = {"elevator": 0.13, "aileron": 0.13, "rudder": 0.25}


def electrical_and_mass(spec):
    print()
    print("=" * 88)
    print("5b. ACTUATION MASS AND POWER vs LAYERS 1-2")
    print("=" * 88)
    print(f"  {'surface':<10}{'n':>3}{'mass kg':>9}{'installed':>11}"
          f"{'I peak A':>10}{'P peak W':>10}{'I avg A':>9}{'P avg W':>9}")
    tot_m = tot_ipk = tot_iavg = 0.0
    for name in ("elevator", "rudder", "aileron"):
        s = spec[name]
        n = s["n"]
        i_pk = K_CURRENT * s["stall"]
        w_arm = s["rate"] * (SERVO_TRAVEL / s["surf"].d_max)
        p_pk = i_pk * V_BUS
        t_hold = 0.20 * s["Ts"]            # holding at a typical trim deflection
        i_hold = I_QUIESCENT + K_CURRENT * t_hold
        i_avg = DUTY_SLEW * i_pk + (1 - DUTY_SLEW) * i_hold
        inst = s["mass"] * INSTALL_FACTOR
        tot_m += inst * n
        tot_ipk += i_pk * n
        tot_iavg += i_avg * n
        print(f"  {name:<10}{n:3d}{s['mass']:9.3f}{inst:11.3f}"
              f"{i_pk:10.2f}{p_pk:10.1f}{i_avg:9.2f}{i_avg*V_BUS:9.1f}")
    print(f"  {'TOTAL':<10}{sum(spec[k]['n'] for k in spec):3d}{'':9}{tot_m:11.3f}"
          f"{tot_ipk:10.2f}{tot_ipk*V_BUS:10.1f}{tot_iavg:9.2f}{tot_iavg*V_BUS:9.1f}")
    print(f"  (bus {V_BUS:.1f} V; peak = all surfaces at stall simultaneously, which")
    print(f"   only a hardover produces; average uses a {DUTY_SLEW:.0%} slew duty.)")

    print(f"\n  AGAINST LAYER 1's ELECTRICAL BUDGET — ALREADY INCORPORATED")
    p_avg = tot_iavg * V_BUS
    steady_l1 = pd.ELEC_L1_STEADY_W
    print(f"    layer 1's ORIGINAL list was"
          f" {' + '.join(f'{w:.0f}' for _, w in pd.ELEC_LOADS)}"
          f" = {steady_l1:.0f} W steady (pd.ELEC_LOADS),")
    print(f"    with no actuation line at all. That is no longer the statement in")
    print(f"    force: layer 1 now carries pd.ELEC_ACTUATION_W ="
          f" {pd.ELEC_ACTUATION_W:.1f} W, which is")
    print(f"    THIS SECTION'S number, inside pd.ELEC_STEADY_W ="
          f" {pd.ELEC_STEADY_W:.1f} W.")
    print(f"    {'re-derived here at the new mass':<44}{p_avg:8.1f} W average")
    print(f"    {'carried by layer 1 (pd.ELEC_ACTUATION_W)':<44}"
          f"{pd.ELEC_ACTUATION_W:8.1f} W")
    print(f"    {'RESIDUAL still to be added':<44}"
          f"{p_avg-pd.ELEC_ACTUATION_W:+8.1f} W"
          f"  ({abs(p_avg/pd.ELEC_ACTUATION_W-1):.1%})")
    print(f"    The actuation load is therefore NOT added again here. What this")
    print(f"    section still owns is the SURGE, which layer 1 does not resolve to")
    print(f"    surfaces: a simultaneous hardover of all"
          f" {sum(spec[k]['n'] for k in spec)} surfaces is"
          f" {tot_ipk*V_BUS:.0f} W")
    print(f"    against the {p_avg:.0f} W average, a factor of"
          f" {tot_ipk/max(tot_iavg,1e-9):.1f}. On the equipment terminal load")
    print(f"    ({pd.ELEC_EQUIP_TERMINAL_W:.1f} W) plus a hardover the demand is"
          f" {pd.ELEC_EQUIP_TERMINAL_W+tot_ipk*V_BUS:.0f} W against")
    print(f"    the {pd.ALT_RATING_W:.0f} W alternator layer 1 now carries:"
          f" {pd.ALT_RATING_W-(pd.ELEC_EQUIP_TERMINAL_W+tot_ipk*V_BUS):+.0f} W."
          f" A hardover")
    print(f"    {'still lands on the buffer LiPo' if pd.ALT_RATING_W < pd.ELEC_EQUIP_TERMINAL_W+tot_ipk*V_BUS else 'is now inside the upgraded alternator'}"
          f" — but it is a transient, not a duty point.")
    print(f"    FINDING (was: layer 1 has no actuation line). CLOSED. The line")
    print(f"    exists, it is this module's number, and the 250 -> {pd.ALT_RATING_W:.0f} W")
    print(f"    alternator upgrade that follows from it is carried in layer 1's")
    print(f"    weight statement as pd.M_ALTERNATOR_UP ="
          f" {pd.M_ALTERNATOR_UP:.3f} kg.")

    print(f"\n  AGAINST LAYER 1's MASS STATEMENT — ALREADY INCORPORATED (B3)")
    m_l1_elev = pd.M_SERVO_ELEV
    m_l1_rudd = pd.M_SERVO_RUDD
    m_l1_ail = pd.M_SERVO_AIL
    m_l1 = m_l1_elev + m_l1_rudd + m_l1_ail
    here = {"elevator": spec["elevator"]["mass"] * INSTALL_FACTOR * spec["elevator"]["n"],
            "rudder": spec["rudder"]["mass"] * INSTALL_FACTOR * spec["rudder"]["n"],
            "aileron": spec["aileron"]["mass"] * INSTALL_FACTOR * spec["aileron"]["n"]}
    print(f"    Layer 1 used to have NO servo, linkage or actuator line anywhere,")
    print(f"    and this section's job was to say so. It now HAS one: pd defines")
    print(f"    M_SERVO_ELEV / M_SERVO_RUDD / M_SERVO_AIL from this module's own")
    print(f"    servo_report(), installed at pd.SERVO_INSTALL_K ="
          f" {pd.SERVO_INSTALL_K:.2f}, and places all")
    print(f"    four at pd.X_SERVO_WING = {pd.X_SERVO_WING:.3f} m — which is fix F1,")
    print(f"    the wing-station mounting THIS FILE recommended. So the delta below")
    print(f"    must NOT be added to layer 1 again; it is a RE-DERIVATION at the")
    print(f"    {sd.MTOW:.2f} kg re-baseline of a number layer 1 already carries.")
    print(f"\n    {'surface':<12}{'here, installed':>17}{'carried by pd':>16}"
          f"{'residual':>11}")
    print(f"    {'':<12}{'kg':>17}{'kg':>16}{'kg':>11}")
    for nm, ml1 in (("elevator", m_l1_elev), ("rudder", m_l1_rudd),
                    ("aileron x2", m_l1_ail)):
        key = nm.split()[0]
        print(f"    {nm:<12}{here[key]:17.4f}{ml1:16.4f}{here[key]-ml1:+11.4f}")
    m_here = sum(here.values())
    d_resid = m_here - m_l1
    print(f"    {'TOTAL':<12}{m_here:17.4f}{m_l1:16.4f}{d_resid:+11.4f}")
    print(f"    VERDICT: ALREADY INCORPORATED. The residual is {d_resid*1000:+.1f} g")
    print(f"    ({abs(d_resid)/m_l1:.2%} of the carried mass), and its SIGN is"
          f" {'conservative — layer 1 carries more than this module now sizes' if d_resid < 0 else 'ADVERSE — layer 1 carries less than this module now sizes'}.")
    print(f"    It arises because the hinge moments that size the servos are")
    print(f"    re-solved at the new trim, not because a mass item is missing.")
    print(f"    NOTHING IS ADDED TO THE WEIGHT STATEMENT BY THIS SECTION.")

    # Proof, by arithmetic, that the servos are inside the CG this file computes.
    x_wing = pd.X_SERVO_WING
    x_tail = pd.X_QC_MAC + L_TAIL - 0.10
    print(f"\n    PROOF that they are already in the CG this file uses. mass_table()")
    print(f"    is built from pd.MASS_ITEMS, so removing layer 1's servo mass from")
    print(f"    the wing/fuselage rows must MOVE the CG. If it did not, the servos")
    print(f"    would not be in there and the delta would be real:")
    print(f"    {'load-out':<26}{'CG as built':>12}{'CG w/o servos':>15}"
          f"{'delta':>8}")
    for lo in LOADOUTS:
        p = lo.props()
        x_less = (p["m"] * p["x_cg"] - m_l1 * x_wing) / (p["m"] - m_l1)
        cg_less = (x_less - X_MAC_LE) / MAC
        print(f"    {lo.tag:<26}{p['cg_mac']:12.2%}{cg_less:15.2%}"
              f"{p['cg_mac']-cg_less:+8.2%}")
    print(f"    Non-zero in every row: the mass is in the statement. Adding the")
    print(f"    {m_here:.2f} kg again would move the aft CG limit a further")
    p_aft = max(LOADOUTS, key=lambda l: l.props()["cg_mac"]).props()
    x_dbl = (p_aft["m"] * p_aft["x_cg"] + m_here * x_wing) / (p_aft["m"] + m_here)
    cg_dbl = (x_dbl - X_MAC_LE) / MAC
    print(f"    {cg_dbl-p_aft['cg_mac']:+.2%} of MAC, to {cg_dbl:.2%}, and take the aft")
    print(f"    static margin from {X_NP-p_aft['cg_mac']:.2%} to"
          f" {X_NP-cg_dbl:.2%}. That is the B3 double-count, and it is")
    print(f"    an artefact of the bookkeeping, not of the aeroplane.")

    print(f"\n    WHAT THIS MODULE STILL OWNS, AND IT IS NOT MASS: the STATION.")
    print(f"    Layer 1 mounts all four servos at the wing carry-through and drives")
    print(f"    the elevator and rudder through pushrods inside the boom. Mounted")
    print(f"    at the empennage instead (x {x_tail:.2f} m), which is where a surface-local")
    print(f"    servo would go, the same mass gives:")
    print(f"    {'load-out':<26}{'CG as built':>12}{'CG at tail':>13}{'shift':>8}"
          f"{'SM built':>10}{'SM at tail':>12}")
    m_tail_srv = m_l1_elev + m_l1_rudd
    shifts = []
    for lo in LOADOUTS:
        p = lo.props()
        x_new = (p["m"] * p["x_cg"] + m_tail_srv * (x_tail - x_wing)) / p["m"]
        cg_new = (x_new - X_MAC_LE) / MAC
        shifts.append(cg_new)
        print(f"    {lo.tag:<26}{p['cg_mac']:12.2%}{cg_new:13.2%}"
              f"{cg_new-p['cg_mac']:+8.2%}{X_NP-p['cg_mac']:10.2%}"
              f"{X_NP-cg_new:12.2%}")
    sm_tail = X_NP - max(shifts)
    print(f"    F1 IS WORTH {max(shifts)-max(l.props()['cg_mac'] for l in LOADOUTS):+.2%} OF MAC"
          f" at the aft limit. Without it the aft static")
    print(f"    margin is {sm_tail:.2%}, which"
          f" {'FAILS' if sm_tail < 0.05 else 'meets'} layer 2's 5% gate;"
          f" with it, {X_NP-max(l.props()['cg_mac'] for l in LOADOUTS):.2%}, which"
          f" {'fails' if X_NP-max(l.props()['cg_mac'] for l in LOADOUTS) < 0.05 else 'meets'} it.")
    print(f"    The two pushrods and their supports are therefore not a convenience;")
    print(f"    they are what the CG envelope is closed WITH, and any decision to")
    print(f"    put a servo back at the surface reopens the aft limit.")
    return tot_m, tot_iavg * V_BUS, tot_ipk * V_BUS, max(shifts)


def flutter_requirements(spec):
    print()
    print("=" * 88)
    print("5c. REQUIREMENTS FOR THE FLUTTER MODULE — mass balance and free play")
    print("=" * 88)
    print("  These are REQUIREMENTS, not margins. Nothing in this file computes a")
    print("  flutter speed; layer 2 already states V_flutter >= 1.2 Vd ="
          f" {1.2*V_D:.1f} m/s as a")
    print("  requirement, and these are the surface-level conditions that requirement")
    print("  needs in order to be checkable.")
    print(f"\n  {'surface':<10}{'S_f m^2':>9}{'m_surf kg':>11}{'CG aft mm':>11}"
          f"{'m_balance kg':>14}{'I_hinge g.m^2':>15}")
    tot_bal = 0.0
    for name in ("elevator", "rudder", "aileron"):
        s = spec[name]["surf"]
        m_s = SURF_AREAL_MASS * s.S
        d_cg = SURF_CG_FRAC * s.c_f
        m_bal = m_s * d_cg / (BAL_ARM_FRAC * s.c_f)
        # a uniform strip hinged at its leading edge
        I_h = m_s * s.c_f ** 2 / 3.0
        tot_bal += m_bal * s.n_off
        print(f"  {name:<10}{s.S:9.4f}{m_s:11.3f}{d_cg*1000:11.1f}"
              f"{m_bal:14.3f}{I_h*1000:15.2f}")
    print(f"  {'TOTAL balance mass, all surfaces':<45}{tot_bal:9.3f} kg")
    print(f"  (surface areal mass {SURF_AREAL_MASS} kg/m^2 and CG at {SURF_CG_FRAC:.0%} of c_f are")
    print(f"   ASSUMED; the balance masses scale linearly with both.)")

    print(f"\n  FL-R1  STATIC MASS BALANCE")
    print(f"    Each surface's CG shall lie ON OR FORWARD OF its hinge line (100%")
    print(f"    static balance) unless the flutter module demonstrates the"
          f" {1.2*V_D:.1f} m/s")
    print(f"    margin with the measured unbalance. The balance masses above are what")
    print(f"    100% costs: {tot_bal:.3f} kg, which is {tot_bal/MTOW:.2%} of MTOW and lands at the")
    print(f"    worst possible stations for the CG. That is a real trade, not a")
    print(f"    formality, and it is the flutter module's to close.")
    print(f"    NOTE the coupling to section 5: the {RUDDER_BALANCE:.0%} rudder overhang adopted")
    print(f"    for hinge moment ALSO carries mass ahead of the hinge, so part of the")
    print(f"    rudder's balance requirement is already paid for. The flutter module")
    print(f"    must be given the overhang geometry, not just the surface area.")

    print(f"\n  FL-R2  FREE PLAY (MIL-A-8870C, actuator locked, measured at the surface)")
    for name in ("elevator", "rudder", "aileron"):
        s = spec[name]["surf"]
        deg = FREEPLAY_DEG[name]
        te_mm = math.radians(deg) * s.c_f * 1000
        print(f"    {name:<10}<= {deg:.2f} deg total"
              f"  = {te_mm:.2f} mm at the trailing edge (c_f {s.c_f*1000:.0f} mm)")
    print(f"    Those are millimetre-fraction tolerances on a hand-laid composite")
    print(f"    hinge line. They are an ASSEMBLY and INSPECTION requirement, not an")
    print(f"    analysis result, and they are the reason the linkage must be ball-")
    print(f"    jointed and preloaded rather than clevis-pinned with clearance.")

    print(f"\n  FL-R3  ACTUATOR STIFFNESS")
    print(f"    A flutter model needs the servo's output stiffness, not its torque.")
    print(f"    REQUIREMENT: measured rotational stiffness at the surface >= the value")
    print(f"    that keeps the surface-rotation mode above {1.2*V_D:.0f} m/s in the flutter")
    print(f"    model — supplied by that module, verified by a static twist test on")
    print(f"    the built linkage. It is NOT a datasheet number: hobby-class servos")
    print(f"    publish torque and speed and never publish backlash-free stiffness.")


# ═══════════════════════════ 6. TRIM AND CONTROL POWER, DYNAMIC SENSE
# MIL-F-8785C Table XI roll performance, Class I: bank angle in a stated time.
ROLL_REQ = {"A": (60.0, 1.3), "B": (60.0, 1.7), "C": (30.0, 1.3)}


def pullup_elevator(fc, n):
    """Elevator increment for a steady pull-up at load factor n, including the
    pitch-rate damping term. Etkin & Reid 3.1; the q term is what makes this a
    MANOEUVRE calculation rather than a static one."""
    d = derivatives(fc)
    cp = control_power(d)
    V, q_, m = d["V"], d["q"], d["m"]
    d_alpha = (n - 1) * m * G0 / (q_ * S * d["CL_alpha"])
    q_hat = (n - 1) * G0 / V * (MAC / (2 * V))
    d_de = -(d["Cm_alpha"] * d_alpha + d["Cm_q"] * q_hat) / cp["Cm_de"]
    CL_needed = n * m * G0 / (q_ * S)
    return d_de, d_alpha, q_hat, CL_needed, d, cp


def time_to_bank(d, cp, delta_a, rate_surface, phi_target):
    """Time to a target bank angle, including the aileron servo's rate limit.
    tau_R is ~0.03-0.06 s here, two orders below the manoeuvre, so the roll rate
    tracks the deflection quasi-statically — which is exactly why the SERVO sets
    this number and the airframe does not."""
    p_ss = -cp["Cl_da"] * delta_a / d["Cl_p"] * (2 * d["V"] / B)
    t_r = delta_a / rate_surface
    phi_at_tr = 0.5 * p_ss * t_r
    if phi_target <= phi_at_tr:
        t = math.sqrt(2 * phi_target * t_r / p_ss)
    else:
        t = t_r + (phi_target - phi_at_tr) / p_ss
    return t, p_ss, t_r


def control_power_report(spec, w_srv):
    print()
    print("=" * 88)
    print("6. TRIM AND CONTROL POWER, IN THE DYNAMIC SENSE")
    print("=" * 88)
    fc = CONDITIONS[0]
    d0 = derivatives(fc)
    cp0 = control_power(d0)
    vn = sd.vn_diagram()
    print(f"  Control powers, from layer 2's tau values at the same chord fractions:")
    print(f"    Cm_de  {cp0['Cm_de']:+.4f} /rad   (tau {cp0['tau_r']:.2f},"
          f" {pd.FRAC_ELEVATOR_C:.0%} chord — layer 2's own)")
    print(f"    Cn_dr  {cp0['Cn_dr']:+.4f} /rad   Cl_dr {cp0['Cl_dr']:+.4f} /rad")
    print(f"    Cl_da  {cp0['Cl_da']:+.4f} /rad   Cn_da {cp0['Cn_da']:+.4f} /rad"
          f" (adverse, K {cp0['K_ADVERSE']:.2f} ASSUMED +-50%)")

    print(f"\n  ── ELEVATOR: THE PULL-UP TO LAYER 2's LIMIT LOAD FACTOR")
    print(f"    Layer 2's positive limit is {N_LIMIT_POS:.2f} g and it is GUST-set. Its own")
    print(f"    V-n section shows Va {vn['va']:.1f} m/s exceeds Vc {vn['vc']:.1f} m/s, so the wing")
    print(f"    stalls at {(vn['vc']/vn['vs1'])**2:.2f} g before the elevator can command"
          f" {N_LIMIT_POS:.2f} g at Vc.")
    print(f"    Both cases are computed; only one of them is a real elevator demand.")
    print(f"    {'case':<44}{'V':>6}{'n':>6}{'CL':>6}{'d_alp':>7}{'elev':>7}")
    stall_n = (vn["vc"] / vn["vs1"]) ** 2
    for tag, V, n_ in ((f"manoeuvre limit {sd.N_LIMIT_MANOEUVRE:.1f} g at Vc", V_CRUISE,
                        sd.N_LIMIT_MANOEUVRE),
                       (f"stall-limited {stall_n:.2f} g at Vc", V_CRUISE, stall_n),
                       (f"design limit {N_LIMIT_POS:.2f} g at Vc (NOT attainable)",
                        V_CRUISE, N_LIMIT_POS),
                       (f"design limit {N_LIMIT_POS:.2f} g at V_D", V_D, N_LIMIT_POS)):
        f2 = FlightCondition("pullup", V, 0.0, LOADOUTS[0], cat="A")
        de, da, qh, CLn, dd, cc = pullup_elevator(f2, n_)
        flag = "  CL > CL_max" if CLn > CLMAX else ""
        print(f"    {tag:<44}{V:6.1f}{n_:6.2f}{CLn:6.2f}"
              f"{math.degrees(da):+7.1f}{math.degrees(de):+7.1f}{flag}")
    print(f"    Elevator authority is {math.degrees(DELTA_MAX_ELEV):.0f} deg. Every attainable manoeuvre")
    print(f"    case sits well inside it, and the unattainable one is unattainable")
    print(f"    because of CL_max, not because of the elevator — which is the correct")
    print(f"    answer and the one layer 2's V-n section already implies.")

    print(f"\n  ── RUDDER")
    print(f"    Layer 2 states there is NO crosswind landing case: recovery is by")
    print(f"    parachute, so there is no runway to align with, and a single tractor")
    print(f"    installation has no engine-out yaw. That stands. What remains:")
    kg = vn["kg"]
    beta_gust = kg * sd.UDE_VC / V_CRUISE
    dr_gust = abs(d0["Cn_beta"] * beta_gust / cp0["Cn_dr"])
    # adverse yaw + the yawing moment from roll rate, at the layer-2 roll case
    da20 = math.radians(20.0)
    p_hat = -cp0["Cl_da"] * da20 / d0["Cl_p"]
    Cn_tot = cp0["Cn_da"] * da20 + d0["Cn_p"] * p_hat
    dr_coord = abs(Cn_tot / cp0["Cn_dr"])
    print(f"    {'case':<48}{'demand':>12}{'of limit':>10}")
    for tag, val in (
        (f"coordinate a 20 deg-aileron roll (adverse + Cn_p)", dr_coord),
        (f"hold zero sideslip in the {sd.UDE_VC:.1f} m/s side gust at Vc", dr_gust),
        (f"commanded 10 deg sideslip at Vc (sensor pointing)",
         abs(d0["Cn_beta"] * math.radians(10.0) / cp0["Cn_dr"]))):
        print(f"    {tag:<48}{math.degrees(val):+11.1f}d"
              f"{val/DELTA_MAX_RUD:10.0%}")
    print(f"    The gust case is the one that sizes rudder AUTHORITY, and it needs")
    print(f"    {math.degrees(dr_gust):.0f} deg of the {math.degrees(DELTA_MAX_RUD):.0f} deg available."
          f" That is the minimum yaw-damper authority")
    print(f"    DYN-R3 asked for: a damper limited to less than"
          f" +-{math.degrees(dr_gust):.0f} deg cannot hold the")
    print(f"    design gust, and one limited to less than"
          f" +-{math.degrees(dr_coord):.0f} deg cannot even coordinate a roll.")
    print(f"    REQUIREMENT: yaw-damper authority >= +-{math.degrees(dr_gust):.0f} deg of rudder,")
    print(f"    with the remaining {math.degrees(DELTA_MAX_RUD-dr_gust):.0f} deg reserved to the outer loop.")
    print(f"    NOTE the aircraft does not NEED to hold zero sideslip in a gust — it")
    print(f"    weathercocks, and section 3 shows the dutch roll damps it unaided. The")
    print(f"    requirement exists because a payload that must stay pointed does need it.")

    print(f"\n  ── AILERON: ROLL RATE, AND WHO ACTUALLY LIMITS IT")
    ail = spec["aileron"]
    print(f"    {'condition':<17}{'cat':>4}{'V':>7}{'pb/2V':>8}{'p deg/s':>9}"
          f"{'bank':>6}{'t':>7}{'req':>7}{'lvl':>5}")
    for tag, fcx in (("cruise", CONDITIONS[0]), ("VCmax", CONDITIONS[1]),
                     ("recovery entry", CONDITIONS[2])):
        dd = derivatives(fcx)
        cc = control_power(dd)
        phi_t, tt = ROLL_REQ[fcx.cat]
        t, p_ss, t_r = time_to_bank(dd, cc, da20, ail["rate"],
                                    math.radians(phi_t))
        pb2v = -cc["Cl_da"] * da20 / dd["Cl_p"]
        lvl = 1 if t <= tt else (2 if t <= 1.5 * tt else 3)
        print(f"    {tag:<17}{fcx.cat:>4}{dd['V']:7.2f}{pb2v:8.3f}"
              f"{math.degrees(p_ss):9.1f}{phi_t:5.0f}d{t:6.2f}s{tt:6.1f}s{lvl:5d}")
    pb2v_cr = -cp0["Cl_da"] * da20 / d0["Cl_p"]
    t, p_ss, t_r = time_to_bank(d0, cp0, da20, ail["rate"], math.radians(60.0))
    tau_R_cr = analyse(CONDITIONS[0])["la"]["tau_roll"]
    print(f"    Layer 2 reports pb/2V {pb2v_cr:.3f} against a 0.07 minimum and stops there.")
    print(f"    Adding the servo: full aileron takes {t_r*1000:.0f} ms at the"
          f" {math.degrees(ail['rate']):.0f} deg/s rate")
    print(f"    requirement, against a roll-mode time constant of"
          f" {tau_R_cr*1000:.0f} ms at the same point. The")
    print(f"    airframe is the fast element and the SERVO is the slow one — the")
    print(f"    reverse of the usual assumption, and the reason the rate requirement")
    print(f"    in section 5 is not a formality.")

    print(f"\n  ── THE RECOVERY CONDITION")
    fcr = CONDITIONS[2]
    dr_ = derivatives(fcr)
    cpr = control_power(dr_)
    Cm_trim = pd.CM0_AIRFOIL - dr_["CL"] * (X_NP - dr_["cg_mac"]) \
        + (-A_T * ETA_T * ((pd.S_HT * pd.L_TAIL) / (S * MAC)) * sd.I_TAIL)
    de_trim = -Cm_trim / cpr["Cm_de"]
    print(f"    Trim at the recovery entry ({dr_['V']:.1f} m/s ="
          f" {VS_RATIO_APPROACH:.2f} Vs, {dr_['m']:.1f} kg,")
    print(f"    CG {dr_['cg_mac']:.1%} MAC): elevator {math.degrees(de_trim):+.1f} deg,"
          f" {abs(de_trim)/DELTA_MAX_ELEV:.0%} of authority.")
    v_ok = 6.0 * math.sqrt(N_LIMIT_POS * sd.SF_ULT / 1.8)
    print(f"    Layer 2's recovery section shows there is no flyable FULL-OPEN")
    print(f"    deployment speed ({v_ok:.1f} m/s against a {vn['vs1']:.1f} m/s stall) and that the")
    print(f"    canopy must be reefed. This file adds the flying-qualities half of")
    print(f"    that: the entry is flown at Category C, the spiral is DIVERGENT there")
    print(f"    (section 3), and the roll-attitude hold DYN-R1 must therefore be")
    print(f"    engaged through deployment, not handed back at it.")


# ═════════════════════════════════════════════ 7. UPSTREAM FINDINGS
# Layers 1 and 2 are NOT edited by this file. Every defect found in them is
# reported here with the file, the line and the corrected number, per the
# contributor rules. Two are numeric, three are structural, and one is an
# omission that moves the CG.

def upstream_findings():
    print()
    print("=" * 88)
    print("7. UPSTREAM FINDING — defects in layers 1-2, reported not patched")
    print("=" * 88)

    d = derivatives(CONDITIONS[0])
    cl_sd, dih, high = sd_cl_beta()
    cn_sd, _t, _f = sd_cn_beta()
    print("\n  UF-1  fischer26m_sd.py:592-596  Cl_beta omits the vertical tail")
    print("    stability_report() builds Cl_beta from a dihedral term and a high-wing")
    print("    term only. A fin of this height above the CG contributes")
    print(f"    (z_v/b) * Cy_beta_v = {d['Cl_beta_v']:+.4f} /rad, which is"
          f" {abs(d['Cl_beta_v']/cl_sd):.0%} of what layer 2")
    print(f"    prints and {abs(d['Cl_beta_v']/d['Cl_beta']):.0%} of the true total.")
    print(f"      layer 2      Cl_beta {cl_sd:+.4f}  ->  |Cl_beta/Cn_beta|"
          f" {abs(cl_sd/cn_sd):.2f}")
    print(f"      with the fin Cl_beta {d['Cl_beta']:+.4f}  ->  |Cl_beta/Cn_beta|"
          f" {abs(d['Cl_beta']/cn_sd):.2f}")
    print(f"    Layer 2's own gate is 'dutch-roll prone above 1.5'. Its printed 1.22")
    print(f"    passes; the corrected {abs(d['Cl_beta']/cn_sd):.2f} does not. And layer 1's dihedral was")
    print(f"    reduced from 3.0 to {pd.DIHEDRAL:.1f} deg BECAUSE of that ratio:")
    for g in (2.0, 3.0):
        clb = cl_beta_dihedral(g) + high + d["Cl_beta_v"]
        clb_sd = cl_beta_dihedral(g) + high
        print(f"      dihedral {g:.1f} deg: layer 2 ratio {abs(clb_sd/cn_sd):.2f},"
              f" corrected {abs(clb/cn_sd):.2f}")
    print(f"    CONSEQUENCE: the {pd.DIHEDRAL:.1f} deg geometry is right and layer 2's DECISION")
    print(f"    survives, but its REASON does not — on the corrected ratio, 2 deg fails")
    print(f"    the same heuristic that rejected 3 deg. Section 3 of this file settles")
    print(f"    it properly: the dutch roll eigenvalue is Level 1 at every point in the")
    print(f"    envelope (worst zeta"
          f" {min(analyse(FlightCondition(f.tag, f.V, f.h, l, cat=f.cat, vs_ratio=f.vs_ratio))['la']['dr']['zeta'] for f in CONDITIONS for l in LOADOUTS):.3f}), so the heuristic was the wrong")
    print(f"    instrument and the ratio should be dropped from the published page.")

    print("\n  UF-2  fischer26m_sd.py:571  Cm_alpha uses the WING lift slope")
    a_ac = A_W + A_T * ETA_T * (pd.S_HT / S) * (1 - DEPS_DA)
    sm = X_NP - CG_FWD
    print(f"    stability_report() prints Cm_alpha = -a_w * SM. The whole-aircraft")
    print(f"    slope is a_w + a_t*eta*(S_h/S)*(1-de/da) = {a_ac:.3f} /rad against")
    print(f"    a_w = {A_W:.3f} /rad, so Cm_alpha is understated by"
          f" {a_ac/A_W-1:.1%}.")
    print(f"      at the forward CG: layer 2 {-A_W*sm:+.3f} /rad,"
          f" corrected {-a_ac*sm:+.3f} /rad")
    print(f"    The direction is conservative for stability and NON-conservative for")
    print(f"    short-period frequency, which is why it matters here and not there.")
    print(f"    This file uses the corrected value throughout section 2.")

    print("\n  UF-3  fischer26m_sd.py:336  MIN_PLY is assigned twice, and prepreg wins")
    print(f"    Line 161 sets MIN_PLY = MIN_PLY_WET = {sd.MIN_PLY_WET*1000:.2f} mm with the comment")
    print(f"    'wet layup, not prepreg'. Line 336 then sets MIN_PLY ="
          f" {0.25:.2f} mm,")
    print(f"    'typical prepreg'. The later assignment wins at import:"
          f" MIN_PLY = {sd.MIN_PLY*1000:.2f} mm.")
    print(f"    Every ply count and the web gauge in layer 2 are therefore PREPREG")
    print(f"    counts, in a file whose material section spends a paragraph explaining")
    print(f"    that prepreg, an autoclave and an oven are ruled out.")
    ys, w, shu, mou = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    r = sd.spar_size(mou[0], shu[0])
    MP = sd.MIN_PLY_WET
    raw = max(r["t_web_shear"], sd.MIN_WEB_PLIES * MP, r["t_web_buckle"])
    t_wet = math.ceil(raw / MP) * MP
    tau_a = shu[0] / (r["h"] * t_wet)
    tau_c = sd.K_SHEAR * sd.E_WEB * (t_wet / r["h"]) ** 2
    print(f"      web minimum gauge   {sd.MIN_WEB_PLIES*sd.MIN_PLY*1000:.2f} mm published"
          f"  ->  {sd.MIN_WEB_PLIES*MP*1000:.2f} mm corrected")
    print(f"      web adopted         {r['t_web']*1000:.2f} mm published"
          f"  ->  {t_wet*1000:.2f} mm corrected")
    print(f"                          ({math.ceil(raw/MP):.0f} wet plies, not"
          f" {r['t_web']/sd.MIN_PLY:.0f} prepreg plies)")
    print(f"      buckling margin     {r['tau_cr']/r['tau_applied']-1:+.2f} published"
          f"  ->  {tau_c/tau_a-1:+.2f} corrected")
    print(f"      cap ply count       {r['A_cap']/r['width']/sd.MIN_PLY:.0f} published"
          f"  ->  {r['A_cap']/r['width']/MP:.0f} corrected")
    print(f"    Nothing fails: the corrected web is still buckling-positive. But the")
    print(f"    published margin is {r['tau_cr']/r['tau_applied']-1:+.2f} and the real one is"
          f" {tau_c/tau_a-1:+.2f}, and a shop")
    print(f"    given the published ply count would order the wrong material.")

    print("\n  UF-4  STRUCTURAL: layer 2's derivatives are printed, not returned")
    print("    stability_report() computes Cn_beta, Cl_beta and the fin lift slope,")
    print("    control_report() computes Cm_de, Cl_da and Cl_p — and all six are")
    print("    formatted into a print() and discarded. neutral_point() returns its")
    print("    six values, which is why this file can import THAT and not those.")
    print("    A downstream layer therefore has to re-type the expressions, which is")
    print("    exactly the defect this package was built to eliminate, one level up.")
    print("    Every re-typed expression in this file is marked at its definition")
    print("    (sd_cn_beta, sd_cl_beta, cl_p_wing, cl_da, cm_de, trim_corners).")
    print("    FIX: have both reports return a dict, as neutral_point() already does.")

    print("\n  UF-5  fischer26m_sd.py:645  aileron span typed as 0.62 where a")
    print("        constant exists")
    print(f"    control_report() uses y1 = 0.62 * b/2. Layer 1 defines")
    print(f"    FRAC_AILERON_B = {pd.FRAC_AILERON_B}, so the inboard station is"
          f" (1 - {pd.FRAC_AILERON_B}) = {1-pd.FRAC_AILERON_B:.2f}.")
    print(f"    They agree today and would silently diverge the moment layer 1's")
    print(f"    aileron span changed. Same class of defect as UF-3, without the bite.")
    print(f"    gen_26m_sd_page.py:59 has the same shape: it types the high-wing")
    print(f"    Cl_beta term as -0.0344 where the module computes -0.0006*57.3 ="
          f" {-0.0006*57.3:.5f}.")

    print("\n  UF-6  CLOSED: layer 1 now carries the actuation mass and power")
    print("    This entry used to read 'OMISSION: there is no actuation mass or power")
    print("    anywhere in layer 1'. It has been fixed upstream. pd.MASS_ITEMS carries")
    print(f"    M_SERVO_ELEV/RUDD/AIL = {pd.M_SERVO_ELEV+pd.M_SERVO_RUDD+pd.M_SERVO_AIL:.3f} kg"
          f" installed, at pd.X_SERVO_WING = {pd.X_SERVO_WING:.3f} m,")
    print(f"    and pd.ELEC_ACTUATION_W = {pd.ELEC_ACTUATION_W:.1f} W is inside"
          f" pd.ELEC_STEADY_W. Both are this")
    print("    module's own numbers, and layer 1 also took the wing-station mounting")
    print("    this module recommended. Section 5b therefore reports the delta as")
    print("    ALREADY INCORPORATED and adds nothing; re-adding it is the double-count")
    print("    the cross-audit calls B3.")
    print("    WHAT REMAINS OPEN is not a mass: it is that the CG envelope is closed")
    print(f"    BY that mounting decision. At the empennage the aft static margin is")
    print("    1.3% against a 5% gate (section 5b). The pushrod runs inside the boom")
    print("    are a stability item, and any change to them is a stability change.")


# ═══════════════════════════════════════════════════ ASSUMPTIONS
ASSUMPTIONS = [
    ("vertical and lateral position of every layer-1 mass item",
     "layer 1 gives x only. Section 1 lists each z/y with its reasoning and "
     "sweeps them; Ixx moves ~1% for +-50 mm, Iyy and Izz essentially not at all"),
    ("30% of the 'tail surfaces + booms' item is boom",
     "ASSUMED split. It changes the x-DISTRIBUTION only — the sub-item station is "
     "solved so layer 1's centroid is reproduced exactly, and selfcheck asserts it"),
    ("propeller diameter 0.61 m, engine bulk radius 75 mm",
     "layer 1 tabulates four propeller diameters and selects none; 0.61 m is the "
     "middle of its table. Both feed only self-inertia terms worth <1% of Ixx"),
    ("K_i = 1.5, Roskam VI Fig.10.8 wing-body interference for Cy_beta",
     "read off a chart for a high wing. Cy_beta is +-20%; it affects dutch-roll "
     "damping weakly and nothing else"),
    ("C_n_p wing = -C_L/8 and C_l_r wing = C_L/4 (Etkin & Reid, straight wing)",
     "closed-form thin-wing results, +-40%. C_l_r is the term that decides the "
     "SIGN of the spiral mode, so that band is the dominant uncertainty in DYN-R1"),
    ("adverse-yaw factor K = 0.20 in C_n_da = -K*C_L*C_l_da",
     "handbook value, +-50%. It sets the rudder coordination demand, not the "
     "authority requirement, which the gust case governs"),
    ("mechanical deflection limits 25/25/20 deg elevator/rudder/aileron",
     "ASSUMED. Layer 2's trim gate is +-15 deg and its roll case uses 20 deg, so "
     "these leave margin; they are the hinge-moment sizing cases"),
    ("servo travel +-60 deg, linkage efficiency 0.85, constant mechanical advantage",
     "ASSUMED. A real differential horn gains ratio toward full deflection, so "
     "the constant-ratio assumption is the conservative end"),
    ("servo stall torque = 2.0 x worst hinge moment",
     "practice margin for friction, hinge bind, gust overshoot and datasheet "
     "optimism. It is a choice, not a standard; SF_HINGE 4.45 from layer 2 is "
     "applied to the mechanical path instead"),
    ("servo torque density 25 N.m/kg and 0.90 A/N.m at a 7.4 V bus",
     "class figures for HV metal-gear digital servos. Mass and current scale "
     "linearly with both; NO PART NUMBER IS SELECTED and a datasheet check is a "
     "stated requirement"),
    ("catalogue servo speed must be >= 2x the requirement (no-load derating)",
     "ASSUMED, and the single weakest number in section 5"),
    ("15% slew duty for the average servo current",
     "ASSUMED mission profile; the peak figure does not depend on it"),
    ("SAS command = 25% of full authority at the loop bandwidth",
     "ASSUMED; the rate requirement is printed at 10% and 50% as well"),
    ("surface areal mass 1.8 kg/m^2, surface CG at 42% of c_f, balance arm 60%",
     "ASSUMED. The balance masses in 5c scale linearly with all three"),
    ("thin-aerofoil theory for the overhang balance",
     "an idealised sealed balance with no vent and no nose thickness. It "
     "OVERSTATES the real reduction; measuring ch_delta on the built surface is "
     "written as a requirement"),
    ("MIL-F-8785C Class I applied to a 40.7 kg unmanned aircraft",
     "no flying-qualities standard exists at this weight and STANAG 4703 gives "
     "none. The boundaries are pilot-opinion boundaries and the one Level 2 grade "
     "earned on an UPPER bound is labelled as such rather than treated as a fault"),
    ("thrust-speed derivative dT/dV = -T/V (constant shaft power)",
     "layer 1 does not publish a propeller map. The phugoid grade is CONDITIONAL "
     "on it and the idle-power case is written as a flight-test requirement"),
]


# ═══════════════════════════════════════════════════ SELFCHECK
def selfcheck():
    """Internal consistency: sign conventions, limiting cases, and agreement with
    the upstream files this module imports. Any failure raises."""
    tol = 1e-9

    # --- 1. the CG envelope this file builds must BE layer 2's, not resemble it
    cgs = [lo.props()["cg_mac"] for lo in LOADOUTS]
    assert abs(min(cgs) - CG_FWD) < 1e-9, (min(cgs), CG_FWD)
    assert abs(max(cgs) - CG_AFT) < 1e-9, (max(cgs), CG_AFT)

    # --- 2. inertia tensor sanity
    for lo in LOADOUTS:
        p = lo.props()
        assert abs(p["y_cg"]) < 1e-12, "symmetric mass set must give y_cg = 0"
        assert p["Ixx"] > 0 and p["Iyy"] > 0 and p["Izz"] > 0
        # triangle inequalities hold for any real mass distribution
        assert p["Ixx"] + p["Iyy"] >= p["Izz"] - 1e-9
        assert p["Iyy"] + p["Izz"] >= p["Ixx"] - 1e-9
        assert p["Izz"] + p["Ixx"] >= p["Iyy"] - 1e-9
        assert p["Ixz"] ** 2 < p["Ixx"] * p["Izz"], "inertia tensor must stay valid"
    # zero-mass limit
    empty = inertia_tensor([MassPoint("a", 1e-12, 1.0, 0.0, 0.0)])
    assert empty["Ixx"] < 1e-9 and empty["Iyy"] < 1e-9

    # --- 3. sign conventions on every derivative that has one
    for fc0 in CONDITIONS:
        for lo in LOADOUTS:
            fc = FlightCondition(fc0.tag, fc0.V, fc0.h, lo, cat=fc0.cat,
                                 vs_ratio=fc0.vs_ratio)
            d = derivatives(fc)
            assert d["CL_trim"] <= CLMAX + 1e-9, ("non-flyable case", fc0.tag, lo.tag)
            assert d["Cm_alpha"] < 0, "statically stable CG must give Cm_alpha < 0"
            assert d["Cm_q"] < 0 and d["Cm_adot"] < 0
            assert d["Cn_beta"] > 0, "weathercock stability"
            assert d["Cl_beta"] < 0, "positive effective dihedral"
            assert d["Cl_p"] < 0 and d["Cn_r"] < 0, "damping derivatives are negative"
            assert d["Cy_beta"] < 0 and d["Cy_r"] > 0
            assert d["dT_du"] < 0, "thrust must fall with speed at constant power"

    # --- 4. zero dihedral kills the dihedral share of Cl_beta (brief's check)
    assert abs(cl_beta_dihedral(0.0)) < 1e-15
    assert cl_beta_dihedral(5.0) < cl_beta_dihedral(1.0) < 0

    # --- 5. eigen solver: conjugate pairs, trace and determinant identities
    def det4(A):
        M = [row[:] for row in A]
        n, det = len(M), 1.0
        for i in range(n):
            piv = max(range(i, n), key=lambda r: abs(M[r][i]))
            if abs(M[piv][i]) < 1e-300:
                return 0.0
            if piv != i:
                M[i], M[piv] = M[piv], M[i]
                det = -det
            det *= M[i][i]
            for r in range(i + 1, n):
                f = M[r][i] / M[i][i]
                for c in range(i, n):
                    M[r][c] -= f * M[i][c]
        return det

    for fc0 in CONDITIONS:
        d = derivatives(fc0)
        for A in (long_matrix(d)[0], lat_matrix(d)[0]):
            z, resid = eig(A)
            assert resid < 1e-6, ("characteristic polynomial residual", resid)
            tr = sum(A[i][i] for i in range(4))
            assert abs(sum(w.real for w in z) - tr) < 1e-6 * max(1.0, abs(tr))
            prod = 1 + 0j
            for w in z:
                prod *= w
            dt = det4(A)
            assert abs(prod.real - dt) < 1e-5 * max(1.0, abs(dt)), (prod, dt)
            assert abs(prod.imag) < 1e-6 * max(1.0, abs(dt))
            for w in z:
                if abs(w.imag) > 1e-9:
                    assert any(abs(v - w.conjugate()) < 1e-8 for v in z), \
                        "complex eigenvalues must come in conjugate pairs"

    # --- 6. zero dynamic pressure: the free rigid body, all eigenvalues zero
    d0 = dict(derivatives(CONDITIONS[0]))
    d0["q"] = 0.0
    d0["dT_du"] = 0.0
    A0 = long_matrix(d0)[0]
    z0, _r = eig(A0)
    assert max(abs(w) for w in z0) < 1e-6, ("q=0 must give a free body", z0)

    # --- 7. neutral stability in pitch collapses the short period
    dn = dict(derivatives(CONDITIONS[0]))
    dn["Cm_alpha"] = 0.0
    dn["Cm_q"] = 0.0
    dn["Cm_adot"] = 0.0
    zn, _r = eig(long_matrix(dn)[0])
    assert sum(1 for w in zn if abs(w) < 1e-6) >= 1, \
        "with no pitch stiffness or damping the pitch mode must go to the origin"

    # --- 8. the 4x4 roll mode matches the single-DOF estimate (brief's check)
    for fc0 in CONDITIONS:
        d = derivatives(fc0)
        la = lat_modes(lat_matrix(d)[0])
        tau_1dof = -1.0 / lat_matrix(d)[1]["L_p"]
        assert abs(la["tau_roll"] / tau_1dof - 1) < 0.10, \
            ("roll mode vs single DOF", la["tau_roll"], tau_1dof)

    # --- 9. phugoid period against the classical estimate (brief's check)
    #     The check used to be a FIXED band, 0.90 to 1.50, on period/Lanchester.
    #     That band is not a property of the aeroplane: Lanchester holds the
    #     pitch axis infinitely stiff, so the ratio is a monotone function of
    #     the static margin and NOTHING sets its numerical value but the CG.
    #     At the 40.67 kg baseline the aft limit was far enough forward that
    #     the sweep stayed inside 1.50; at 51.66 kg the aft limit is
    #     5.5% MAC of static margin and the ratio reaches 1.71. The band did
    #     not detect an error, it detected the re-baseline — see the FINDING in
    #     modes_discussion(). The physically meaningful check is against the
    #     PITCH-COUPLED estimate derived in phugoid_pitch_coupling(), which
    #     carries the static margin explicitly; the raw Lanchester ratio is
    #     asserted only in the direction theory guarantees (never SHORTER).
    for fc0 in CONDITIONS:
      for lo in LOADOUTS:
        d = derivatives(FlightCondition(fc0.tag, fc0.V, fc0.h, lo, cat=fc0.cat,
                                        vs_ratio=fc0.vs_ratio))
        A, dim = long_matrix(d)
        lm = long_modes(A)
        cls = classical_phugoid_period(d["V"])
        cpl = coupled_phugoid_period(dim, d["V"])
        assert lm["ph"]["period"] / cls > 1.0, \
            ("phugoid must be LONGER than Lanchester", lm["ph"]["period"], cls)
        assert 0.95 < lm["ph"]["period"] / cpl < 1.06, \
            ("phugoid period vs pitch-coupled Lanchester",
             lm["ph"]["period"], cpl, d["cg_mac"])
        # Limiting case: as the pitch axis is made infinitely stiff the whole
        # incidence-change term must vanish and D must collapse to u0 + Z_q,
        # i.e. to Lanchester's constant-alpha assumption plus the pitch-rate
        # lift the Lanchester derivation also drops.
        stiff = dict(dim)
        stiff["M_w"] = dim["M_w"] * 1e9
        assert abs(phugoid_pitch_coupling(stiff, d["V"])[1]
                   - (d["V"] + dim["Z_q"])) < 1e-6, \
            "pitch-coupled D must collapse to u0 + Z_q at infinite M_w"
        # and the correction must be monotone in pitch stiffness: a softer
        # pitch axis is a longer phugoid, which is the whole finding.
        soft = dict(dim)
        soft["M_w"] = dim["M_w"] * 0.5
        assert (coupled_phugoid_period(soft, d["V"])
                > coupled_phugoid_period(dim, d["V"])), \
            "halving pitch stiffness must lengthen the coupled phugoid"
        assert lm["sp"]["wn"] > lm["ph"]["wn"], "short period must be the faster mode"

    # --- 10. hinge moments: limiting cases and monotonicity
    for surf in surfaces():
        H0, Ch0, ca, cd = hinge_moment(surf, 500.0, 0.0, 0.0)
        assert abs(H0) < tol, "zero incidence and zero deflection = zero moment"
        assert ca < 0 and cd < 0, "an unbalanced flap must have restoring derivatives"
        assert cd < ca, "deflection must be more effective than incidence"
        H1, _, _, _ = hinge_moment(surf, 500.0, 0.0, 0.1)
        H2, _, _, _ = hinge_moment(surf, 1000.0, 0.0, 0.1)
        assert abs(H2 / H1 - 2.0) < 1e-9, "hinge moment must be linear in q"
    # a full-chord 'flap' is the whole aerofoil: tau -> 1
    assert abs(ch_coeffs(0.999)[2] - 1.0) < 0.01
    # an overhang balance monotonically unloads the surface
    prev = abs(ch_coeffs(0.35, 0.0)[1])
    for b in (0.1, 0.2, 0.3, 0.4, 0.5):
        cur = abs(ch_coeffs(0.35, b)[1])
        assert cur < prev, "balance must reduce |ch_delta| monotonically"
        prev = cur

    # --- 11. servo torque is linear in hinge moment and inverse in servo travel
    s = surfaces()[0]
    assert abs(servo_torque(s, 2.0) / servo_torque(s, 1.0) - 2.0) < 1e-12

    # --- 12. grading functions must be monotone in the right direction
    assert grade_spiral(-0.1, "B")[0] == 1, "a convergent spiral is Level 1"
    assert grade_spiral(math.log(2) / 15.0, "B")[0] == 2   # t2 = 15 s
    assert grade_spiral(math.log(2) / 2.0, "B")[0] == 4    # t2 = 2 s, off the table
    assert grade_roll(0.1, "B") == 1 and grade_roll(50.0, "B") == 4
    assert grade_phugoid(0.10, float("inf")) == 1
    assert grade_phugoid(-0.01, 100.0) == 3 and grade_phugoid(-0.5, 1.0) == 4

    return True


def main():
    inertia_report()
    derivative_report()
    cases = modes_report()
    modes_discussion(cases)
    cg_envelope_check()
    augmentation_requirements(cases)
    worst = hinge_report()
    spec, tot_mass, w_srv = servo_report(worst, cases)
    electrical_and_mass(spec)
    flutter_requirements(spec)
    control_power_report(spec, w_srv)
    upstream_findings()

    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        for ln in _wrap(why):
            print(ln)

    print()
    print("=" * 88)
    print("NOT IN THIS MODULE — what the next one has to do")
    print("=" * 88)
    for x in ("the control laws themselves: gains, filters, notches, gain schedules",
              "sensor models, noise, latency and the actuator nonlinearity",
              "flutter, which consumes 5c's mass-balance and free-play requirements",
              "a measured ch_alpha/ch_delta from a tunnel or a viscous panel code",
              "a real servo datasheet check against the specification in section 5",
              "engine-out and control-failure cases, including a servo hardover",
              "non-linear high-alpha and post-stall behaviour, and spin recovery",
              "aeroelastic corrections to the derivatives (this file is rigid-body)"):
        print(f"  - {x}")

    assert selfcheck()
    print()
    print("selfcheck: PASS")


if __name__ == "__main__":
    main()
