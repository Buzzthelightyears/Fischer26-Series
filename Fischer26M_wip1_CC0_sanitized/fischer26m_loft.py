#!/usr/bin/env python3
"""
Fischer 26-M — LOFT, INTERNAL ARRANGEMENT AND CAD
=================================================

The third layer under `fischer26m_pd.py` (preliminary design) and
`fischer26m_sd.py` (structures and dynamics): the fuselage actually has a SHAPE
here, that shape is integrated for its own wetted area, volume and cross-section
distribution, every mass item in layer 1 is given a box and a place, the boxes
are clash-checked against each other and against the local section, and the
whole thing is written out as drawings and a CAD model a shop can open.

WHAT THIS IS
------------
A parametric loft. Every station's half-breadth, half-height, superellipse
exponent and centre offset comes from a stated analytic rule (power-law nose,
straight constant section, cosine aft closure with cosine upsweep), so the body
is reproducible from six numbers rather than from a picture. From that loft:
true wetted area, true enclosed volume, the cross-sectional area distribution
and its smoothness, the aft-closure and upsweep angles against a named
separation criterion, an internal arrangement with a real automated clash check,
and five output files — a general-arrangement SVG, an inboard-profile SVG, a
Wavefront OBJ, an ASCII DXF and a plain-text offset table.

WHAT THIS IS NOT
----------------
Not a released drawing package. There is no GD&T, no tolerance stack, no
material callout on any view, no BOM and no tooling. The item bounding boxes are
LAYOUT ESTIMATES at PDR fidelity (they are listed as assumptions); they are not
measured envelopes off real hardware, so the clash check proves that a credible
arrangement exists, not that this particular arrangement is buildable. Nothing
here is a structural analysis: the frames, longerons and bay walls that the
volume bookkeeping reserves space for are not sized.

METHOD AND SOURCES
------------------
* Cross-sections are superellipses |y/a|^n + |(z-zc)/b|^n = 1. Exact area from
  the Gamma-function closed form, 4ab*G(1+1/n)^2/G(1+2/n); perimeter by
  numerical quadrature on the parametric form.
* Wetted area and volume are taken from the SAME triangulated surface that is
  written to the OBJ, so the drawing and the number cannot disagree. Volume is
  cross-checked against the analytic axial integral of the section area.
* Aft-body separation criterion: boat-tail / closure half-angle and aft-fuselage
  upsweep. Raymer, *Aircraft Design: A Conceptual Approach*, sec. 6.3.6 and
  fig. 6.19, gives ~24 deg total aft closure (12 deg half-angle) and ~24 deg
  upsweep as the onset of separation and upsweep vortex drag; Hoerner, *Fluid
  Dynamic Drag*, ch. 6, puts attached boat-tailing below ~15 deg. Validity band:
  incompressible, smooth axisymmetric-ish bodies. Both are handbook criteria,
  not first-principles results — a body that passes them can still separate.
* Fuselage fineness ratio against the same source's minimum-drag band.
* NACA 4415 from the 4-digit equations (Abbott & von Doenhoff, *Theory of Wing
  Sections*, app. I), with the thickness applied NORMAL to the camber line, not
  added vertically. The closed-trailing-edge quartic coefficient -0.1036 is used
  in place of the classic open-TE -0.1015 so the section closes; it thins the
  section slightly, only in the aft quarter, and the report prints the resulting
  trailing-edge gap and the maximum thickness so the substitution is auditable.
* Placement is solved, not drawn: each item's x is layer 1's mass arm, and a
  grid search over (y, z) finds the least-displaced position that is inside the
  loft and clear of everything already placed. x is moved only when nothing else
  works, and then by the smallest step that does, so the CG consequence of a
  packaging failure is a computed number rather than an opinion.
* Drag is NOT recomputed here. The loft's wetted area and reference length are
  substituted into layer 1 and layer 1's own `drag_polar()` and
  `performance_report()` are re-run, so any change in CD0, L/D or range is
  layer 1's arithmetic on layer 3's geometry.

DATUM
-----
x = 0 at the nose tip, positive aft (the same datum layer 1 uses for its mass
arms). y = 0 on the plane of symmetry, positive starboard. z = 0 on the
fuselage reference line (FRL), which is the centreline of the constant section,
positive up. Layer 1 has no z datum at all — it has never needed one — so this
file defines it, and every vertical number below is relative to it.
"""
import math
import fischer26m_pd as pd
import fischer26m_sd as sd

# ────────────────────────────────────────────── 1. the loft, as an analytic rule
# Six numbers define the body. Everything else in this section is derived.
#
# The station breakpoints are NOT free: layer 1's store arms and store length fix
# where the constant section has to start and stop, and layer 1's L_FUSE fixes
# where the tailcone has to end. They are computed from those, not chosen.
_STORE_HALF_L = pd.STORE_L / 2.0
X_BAY_FWD = min(pd.STORE_ARMS) - _STORE_HALF_L      # nose-most point of any store
X_BAY_AFT = max(pd.STORE_ARMS) + _STORE_HALF_L      # tail-most point of any store
BAY_LEAD_IN = 0.02        # m, constant section starts this far ahead of the bay
BAY_LEAD_OUT = 0.04       # m, and ends this far behind it (release-gear backstop)

X_CONST_1 = X_BAY_AFT + BAY_LEAD_OUT                # end of the constant section
L_TAILCONE = pd.L_FUSE - X_CONST_1                  # cosine aft closure length

P_NOSE = 0.60             # power-law nose exponent, r/r_max = (x/L_nose)^p.
#                           p = 0.5 is a paraboloid (blunt), p = 0.75 the classic
#                           3/4-power series. 0.60 is between them: ASSUMED.
N_SECT = 2.80             # superellipse exponent of the constant section. Chosen,
#                           not derived: the bay walls and the spar carry-through
#                           deck want flat runs, a circle gives none, and n = 2.8
#                           is about as square as a wet-laid female mould releases.
N_NOSE_TIP = 2.00         # the tip is circular; n blends tip -> N_SECT over the nose
D_BOOM = 0.080            # m, tailcone/boom diameter at x = L_FUSE. ASSUMED — no
#                           layer sizes the boom; see the REQUIREMENT in the report.
Z_UPSWEEP = 0.055         # m, rise of the section centre from X_CONST_1 to L_FUSE

A_MAX = pd.W_FUSE / 2.0   # constant-section half-breadth, from layer 1
B_MAX = pd.H_FUSE / 2.0   # constant-section half-height, from layer 1

# The nose length is NOT free either. Layer 1 puts a 50 cc engine at an arm of
# 0.30 m; the nose has to be short enough that the section has grown to hold it by
# the time the engine's front face arrives. Solving (x_face/Ln)^p = f_req for Ln
# gives the LONGEST nose that still contains the engine. It is then capped by the
# bay: the straight run cannot start after the first store does.
ENGINE_L, ENGINE_W, ENGINE_H = 0.200, 0.180, 0.230   # ASSUMED, see ITEM_LAYOUT
NOSE_FIT_MARGIN = 0.005   # m, clearance between the engine and the inner skin
_T_SHELL_NOSE = pd.SKIN_T + 0.008
_x_face = _mass_arm = _ENG_MASS = None
for _n, _m, _a, _ in pd.MASS_ITEMS:
    if _n == "engine + ignition":
        _mass_arm, _ENG_MASS = _a, _m
_x_face = _mass_arm - ENGINE_L / 2
_hw = ENGINE_W / 2 + _T_SHELL_NOSE + NOSE_FIT_MARGIN
_hh = ENGINE_H / 2 + _T_SHELL_NOSE + NOSE_FIT_MARGIN


def _corner_f(g):
    """Superellipse implicit value at the engine's front-face corner when the nose
    has grown to a fraction g of full section. The corner test is stricter than a
    rectangle test — that is the whole point of lofting instead of boxing."""
    n = N_NOSE_TIP + (N_SECT - N_NOSE_TIP) * g ** (1.0 / P_NOSE)
    a, b = A_MAX * g, B_MAX * g
    if a <= 0 or b <= 0:
        return float("inf")
    return abs(_hw / a) ** n + abs(_hh / b) ** n


_lo, _hi = 1e-6, 1.0
for _ in range(80):                      # bisection for the smallest workable g
    _mid = 0.5 * (_lo + _hi)
    if _corner_f(_mid) > 1.0:
        _lo = _mid
    else:
        _hi = _mid
_G_REQ = _hi
L_NOSE_ENGINE = _x_face / _G_REQ ** (1.0 / P_NOSE)
L_NOSE_BAY = X_BAY_FWD - BAY_LEAD_IN
L_NOSE = min(L_NOSE_BAY, L_NOSE_ENGINE)


def _blend_cos(t):
    """Smooth 1 -> 0 with zero slope at both ends. t in [0, 1]."""
    return 0.5 * (1.0 + math.cos(math.pi * min(max(t, 0.0), 1.0)))


def station(x):
    """
    The loft rule. Returns (a, b, n, zc) at longitudinal station x:
    half-breadth a, half-height b, superellipse exponent n, centre height zc.
    Defined for 0 <= x <= L_FUSE; the boom aft of that is handled separately.
    """
    if x <= 0.0:
        return 0.0, 0.0, N_NOSE_TIP, 0.0
    if x < L_NOSE:                                   # power-law nose
        f = (x / L_NOSE) ** P_NOSE
        n = N_NOSE_TIP + (N_SECT - N_NOSE_TIP) * (x / L_NOSE)
        return A_MAX * f, B_MAX * f, n, 0.0
    if x <= X_CONST_1:                               # straight constant section
        return A_MAX, B_MAX, N_SECT, 0.0
    t = (x - X_CONST_1) / L_TAILCONE                 # cosine closure + upsweep
    g = _blend_cos(t)
    r_end = D_BOOM / 2.0
    a = r_end + (A_MAX - r_end) * g
    b = r_end + (B_MAX - r_end) * g
    n = N_NOSE_TIP + (N_SECT - N_NOSE_TIP) * g
    zc = Z_UPSWEEP * (1.0 - g)
    return a, b, n, zc


# The tail boom carries the empennage aft of the fuselage. Layer 1 puts the tail
# quarter-chord at X_QC_MAC + L_TAIL, which is AFT of L_FUSE — so a boom is not a
# styling choice, it is forced by layer 1's own tail arm. See the report.
X_TAIL_QC = pd.X_QC_MAC + pd.L_TAIL
B_HT = math.sqrt(pd.AR_HT * pd.S_HT)
C_HT = pd.S_HT / B_HT                    # constant-chord tail: ASSUMED planform
B_VT = math.sqrt(pd.AR_VT * pd.S_VT)
C_VT = pd.S_VT / B_VT
X_TAIL_END = X_TAIL_QC + 0.75 * max(C_HT, C_VT)
L_OVERALL = X_TAIL_END


def superellipse_point(a, b, n, zc, t):
    """Point on |y/a|^n + |(z-zc)/b|^n = 1 at parameter t (radians)."""
    ct, st = math.cos(t), math.sin(t)
    y = a * math.copysign(abs(ct) ** (2.0 / n), ct)
    z = zc + b * math.copysign(abs(st) ** (2.0 / n), st)
    return y, z


def superellipse_area(a, b, n):
    """Exact enclosed area, 4ab*Gamma(1+1/n)^2/Gamma(1+2/n)."""
    if a <= 0.0 or b <= 0.0:
        return 0.0
    return 4.0 * a * b * math.gamma(1.0 + 1.0 / n) ** 2 / math.gamma(1.0 + 2.0 / n)


def superellipse_perimeter(a, b, n, m=720):
    """Perimeter by trapezoidal quadrature on the parametric form."""
    if a <= 0.0 or b <= 0.0:
        return 0.0
    p = 0.0
    y0, z0 = superellipse_point(a, b, n, 0.0, 0.0)
    for i in range(1, m + 1):
        y1, z1 = superellipse_point(a, b, n, 0.0, 2.0 * math.pi * i / m)
        p += math.hypot(y1 - y0, z1 - z0)
        y0, z0 = y1, z1
    return p


def section_area(x):
    a, b, n, _ = station(x)
    return superellipse_area(a, b, n)


def section_perimeter(x):
    a, b, n, _ = station(x)
    return superellipse_perimeter(a, b, n)


NSTA = 241                # longitudinal stations used for every integration below
X_STATIONS = [pd.L_FUSE * i / (NSTA - 1) for i in range(NSTA)]


def loft_volume_axial():
    """Enclosed volume as the axial integral of the exact section area (Simpson)."""
    n = NSTA - 1 if (NSTA - 1) % 2 == 0 else NSTA - 2
    h = pd.L_FUSE / n
    s = section_area(0.0) + section_area(pd.L_FUSE)
    for i in range(1, n):
        s += (4.0 if i % 2 else 2.0) * section_area(i * h)
    return s * h / 3.0


def loft_wetted_axial():
    """Wetted area as the axial integral of perimeter x meridian arc correction."""
    tot = 0.0
    for i in range(NSTA - 1):
        x0, x1 = X_STATIONS[i], X_STATIONS[i + 1]
        dx = x1 - x0
        p0, p1 = section_perimeter(x0), section_perimeter(x1)
        a0, b0, _, zc0 = station(x0)
        a1, b1, _, zc1 = station(x1)
        # meridian stretch, averaged over the top/bottom/side generators
        sl = ((a1 - a0) ** 2 + (b1 - b0) ** 2 + (zc1 - zc0) ** 2) ** 0.5 / max(dx, 1e-12)
        tot += 0.5 * (p0 + p1) * dx * math.sqrt(1.0 + (sl / 1.732) ** 2)
    return tot


def aft_closure_angles():
    """
    Max meridian slope of the aft body, as a half-angle, on three generators:
    the side (half-breadth), the crown (top) and the keel (belly, upswept).
    """
    out = {"side": 0.0, "crown": 0.0, "keel": 0.0}
    xs = [X_CONST_1 + (pd.L_FUSE - X_CONST_1) * i / 400.0 for i in range(401)]
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        dx = x1 - x0
        a0, b0, _, z0 = station(x0)
        a1, b1, _, z1 = station(x1)
        out["side"] = max(out["side"], math.degrees(math.atan2(a0 - a1, dx)))
        out["crown"] = max(out["crown"], math.degrees(math.atan2((z0 + b0) - (z1 + b1), dx)))
        out["keel"] = max(out["keel"], math.degrees(math.atan2((z1 - b1) - (z0 - b0), dx)))
    return out


NOSE_SLOPE_FROM = 0.10    # fraction of nose length: the criterion is an ADVERSE-
#                           gradient criterion and does not apply in the stagnation
#                           region, where a power-law nose has unbounded slope by
#                           construction (r ~ x^p, dr/dx ~ x^(p-1)).


def nose_angles():
    """Max meridian slope over the nose aft of NOSE_SLOPE_FROM, side and crown (deg)."""
    out = {"side": 0.0, "crown": 0.0}
    x0n = NOSE_SLOPE_FROM * L_NOSE
    xs = [x0n + (L_NOSE - x0n) * i / 400.0 for i in range(401)]
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        dx = x1 - x0
        a0, b0, _, _ = station(x0)
        a1, b1, _, _ = station(x1)
        out["side"] = max(out["side"], math.degrees(math.atan2(a1 - a0, dx)))
        out["crown"] = max(out["crown"], math.degrees(math.atan2(b1 - b0, dx)))
    return out


# Handbook criteria, named with their source so the pass/fail is auditable.
CRIT_BOATTAIL_DEG = 12.0      # Raymer sec. 6.3.6: ~24 deg total closure
CRIT_UPSWEEP_DEG = 24.0       # Raymer fig. 6.19: upsweep beyond this -> vortex drag
CRIT_HOERNER_DEG = 15.0       # Hoerner ch. 6: attached boat-tailing below ~15 deg
FINENESS_BAND = (6.0, 8.0)    # Raymer: minimum-drag fuselage fineness band


def loft_report():
    print("=" * 88)
    print("1. THE LOFT — an analytic rule, not a picture")
    print("=" * 88)
    print("  datum: x aft from nose tip (layer 1's mass datum), y stbd, z up from the")
    print("  fuselage reference line (the centreline of the constant section).")
    print(f"  sections are superellipses |y/a|^n + |(z-zc)/b|^n = 1")
    print()
    print(f"  {'nose, power law r=(x/Ln)^p':<44}Ln {L_NOSE:5.3f} m   p {P_NOSE:.2f}")
    print(f"  {'constant section (bay + carry-through)':<44}{L_NOSE:5.3f} -> "
          f"{X_CONST_1:5.3f} m   n {N_SECT:.2f}")
    print(f"  {'aft closure, cosine to boom dia':<44}{X_CONST_1:5.3f} -> "
          f"{pd.L_FUSE:5.3f} m   D {D_BOOM*1000:3.0f} mm")
    print(f"  {'upsweep of section centre over tailcone':<44}{Z_UPSWEEP*1000:5.1f} mm")
    print(f"  {'max half-breadth / half-height':<44}{A_MAX*1000:5.1f} / "
          f"{B_MAX*1000:5.1f} mm   (from layer 1 W_FUSE, H_FUSE)")
    print()
    print("  the constant section is not a free choice: layer 1's store arms and store")
    print(f"  length put store metal between x = {X_BAY_FWD:.3f} and x = {X_BAY_AFT:.3f} m,")
    print(f"  so the straight run must span that plus {BAY_LEAD_IN*1000:.0f}/"
          f"{BAY_LEAD_OUT*1000:.0f} mm of lead-in/out.")
    print()
    print("  AND NEITHER IS THE NOSE LENGTH")
    print(f"    the bay would allow a nose of              {L_NOSE_BAY:.3f} m")
    print(f"    the engine at layer 1's arm allows only    {L_NOSE_ENGINE:.3f} m")
    print(f"    adopted (the binding one)                  {L_NOSE:.3f} m")
    print(f"    Layer 1 puts a {ENGINE_H*1000:.0f} mm-tall engine {_mass_arm*1000:.0f} mm from"
          f" the nose tip. For the")
    print(f"    section to have grown enough to swallow its front face at x ="
          f" {_x_face:.3f} m,")
    print(f"    the nose has to be finished by {L_NOSE_ENGINE:.3f} m — a nose fineness of")
    print(f"    {L_NOSE/(2*A_MAX):.2f} on breadth, {L_NOSE/(2*B_MAX):.2f} on depth. That is a"
          f" BLUFF nose, and it is")
    print("    layer 1's mass arm that forces it, not a styling choice here. A slender")
    print(f"    nose would need the engine at x >= "
          f"{L_NOSE_BAY * _G_REQ ** (1/P_NOSE) + ENGINE_L/2:.3f} m,"
          f" which moves {_ENG_MASS:.2f} kg aft by")
    print(f"    {L_NOSE_BAY * _G_REQ ** (1/P_NOSE) + ENGINE_L/2 - _mass_arm:.3f} m"
          f" and takes the CG with it. See section 4b.")

    print()
    print("  SHAPE FACTORS OF THE CONSTANT SECTION vs THE BOX LAYER 1 ASSUMED")
    a_box = pd.W_FUSE * pd.H_FUSE
    p_box = 2.0 * (pd.W_FUSE + pd.H_FUSE)
    a_se = superellipse_area(A_MAX, B_MAX, N_SECT)
    p_se = superellipse_perimeter(A_MAX, B_MAX, N_SECT)
    print(f"    box               area {a_box*1e4:7.1f} cm^2   perimeter {p_box*1000:7.1f} mm")
    print(f"    superellipse n={N_SECT:.1f}  area {a_se*1e4:7.1f} cm^2   perimeter "
          f"{p_se*1000:7.1f} mm")
    print(f"    area ratio {a_se/a_box:.4f}    perimeter ratio {p_se/p_box:.4f}")
    print(f"    layer 1's fuselage wetted area uses a flat 0.82 rounded-corner factor on")
    print(f"    the box perimeter. The real section's factor is {p_se/p_box:.4f} — layer 1 is")
    print(f"    {'optimistic' if p_se/p_box > 0.82 else 'conservative'} by "
          f"{abs(p_se/p_box - 0.82)/0.82:.1%} on the constant section alone.")

    print()
    print("  SEPARATION AND FINENESS CHECKS")
    aft = aft_closure_angles()
    nos = nose_angles()
    print(f"    {'nose side slope aft of ' + format(NOSE_SLOPE_FROM, '.0%') + ' Ln':<34}"
          f"{nos['side']:6.2f} deg  (no criterion: favourable gradient)")
    print(f"    {'nose crown slope aft of ' + format(NOSE_SLOPE_FROM, '.0%') + ' Ln':<34}"
          f"{nos['crown']:6.2f} deg")
    for gen, crit, src in (("side", CRIT_BOATTAIL_DEG, "Raymer 6.3.6 boat-tail"),
                           ("crown", CRIT_BOATTAIL_DEG, "Raymer 6.3.6 boat-tail"),
                           ("keel", CRIT_UPSWEEP_DEG, "Raymer fig 6.19 upsweep")):
        v = aft[gen]
        print(f"    {'aft body, max ' + gen + ' slope':<34}{v:6.2f} deg  vs {crit:4.1f} "
              f"({src})   {'PASS' if v <= crit else 'FAIL'}")
    worst = max(aft.values())
    print(f"    {'worst aft generator':<34}{worst:6.2f} deg  vs {CRIT_HOERNER_DEG:4.1f} "
          f"(Hoerner ch.6 attached)   {'PASS' if worst <= CRIT_HOERNER_DEG else 'FAIL'}")
    if worst > CRIT_BOATTAIL_DEG:
        # what would close it: a cosine closure's peak slope is
        # (r_max - r_end + upsweep) * pi / (2 L), so invert for L at the criterion.
        drop = max(A_MAX - D_BOOM / 2.0,
                   B_MAX - D_BOOM / 2.0 + Z_UPSWEEP)
        l_req = drop * math.pi / (2.0 * math.tan(math.radians(CRIT_BOATTAIL_DEG)))
        print()
        print("    THE AFT BODY DOES NOT PASS. It is not a shape that can be tuned out:")
        print(f"    layer 1 fixes L_FUSE = {pd.L_FUSE:.2f} m and the store arms fix the end of")
        print(f"    the straight run at x = {X_CONST_1:.3f} m, leaving only {L_TAILCONE:.3f} m to")
        print(f"    close {drop*1000:.0f} mm of half-depth. A cosine closure at "
              f"{CRIT_BOATTAIL_DEG:.0f} deg needs {l_req:.3f} m.")
        print("    REQUIREMENT (one of):")
        print(f"      a) lengthen the fuselage to {X_CONST_1 + l_req:.3f} m "
              f"(+{X_CONST_1 + l_req - pd.L_FUSE:.3f} m), or")
        print(f"      b) shorten the straight run to {pd.L_FUSE - l_req:.3f} m, which the "
              f"bay at {X_BAY_AFT:.3f} m forbids, or")
        print(f"      c) accept separation on the aft {L_TAILCONE:.2f} m and carry a"
              " measured base/pressure")
        print("         drag increment from a tunnel or CFD run — layer 1's build-up has no")
        print("         separated-flow term at all, so its fuselage drag is optimistic.")
    d_eq = math.sqrt(4.0 * max(section_area(x) for x in X_STATIONS) / math.pi)
    f_body = pd.L_FUSE / d_eq
    f_all = L_OVERALL / d_eq
    print(f"    {'equivalent max diameter':<34}{d_eq*1000:6.1f} mm  (layer 1 assumed "
          f"{pd.D_FUSE_EQ*1000:.1f} mm from the box)")
    print(f"    {'fineness, body only':<34}{f_body:6.2f}     minimum-drag band "
          f"{FINENESS_BAND[0]:.0f}-{FINENESS_BAND[1]:.0f} (Raymer)")
    print(f"    {'fineness, incl. boom to tail TE':<34}{f_all:6.2f}")
    if f_body < FINENESS_BAND[0]:
        print(f"    body-only fineness is BELOW the minimum-drag band: the form factor")
        print(f"    ff_body({f_body:.2f}) = {pd.ff_body(f_body):.3f} against "
              f"ff_body({FINENESS_BAND[0]:.0f}) = {pd.ff_body(FINENESS_BAND[0]):.3f}"
              f"  (+{pd.ff_body(f_body)/pd.ff_body(FINENESS_BAND[0])-1:.1%} pressure drag).")
    return dict(aft=aft, nose=nos, d_eq=d_eq, f_body=f_body, f_all=f_all,
                p_ratio=p_se / p_box, a_ratio=a_se / a_box)


# ─────────────────────────────────── 2. NACA 4415, thickness NORMAL to the camber
# The 4-digit series is a camber line plus a thickness distribution applied
# PERPENDICULAR to that camber line. Adding the thickness vertically instead is a
# common shortcut and it is wrong: the correct surface point is displaced from the
# naive one by 2*yt*sin(theta/2), where theta is the camber slope angle, so the
# error is largest near the leading edge where the camber line is steepest and the
# thickness is already substantial. The report computes that displacement in mm on
# the real root chord rather than asserting that it is small.
NACA_M, NACA_P, NACA_T = 0.04, 0.40, pd.TC_WING     # 4415, t/c imported from layer 1
# closed-TE quartic coefficient; the classic -0.1015 leaves 0.0021c of open TE
NACA_A = (0.2969, -0.1260, -0.3516, 0.2843, -0.1036)


def naca4_camber(xc, m=NACA_M, p=NACA_P):
    """Camber ordinate and slope at chord fraction xc."""
    if xc < p:
        yc = m / p ** 2 * (2 * p * xc - xc * xc)
        dy = 2 * m / p ** 2 * (p - xc)
    else:
        yc = m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * xc - xc * xc)
        dy = 2 * m / (1 - p) ** 2 * (p - xc)
    return yc, dy


def naca4_thickness(xc, t=NACA_T):
    """Half-thickness normal to the chord at chord fraction xc (closed TE)."""
    a0, a1, a2, a3, a4 = NACA_A
    return 5 * t * (a0 * math.sqrt(max(xc, 0.0)) + a1 * xc + a2 * xc ** 2
                    + a3 * xc ** 3 + a4 * xc ** 4)


def naca4_surface(xc):
    """Upper and lower surface points, thickness applied NORMAL to the camber line."""
    yc, dy = naca4_camber(xc)
    yt = naca4_thickness(xc)
    th = math.atan(dy)
    s, c = math.sin(th), math.cos(th)
    return (xc - yt * s, yc + yt * c), (xc + yt * s, yc - yt * c)


def airfoil_points(npts=81):
    """Closed contour, TE -> upper -> LE -> lower -> TE, cosine-spaced."""
    xs = [0.5 * (1 - math.cos(math.pi * i / (npts - 1))) for i in range(npts)]
    up = [naca4_surface(x)[0] for x in xs]
    lo = [naca4_surface(x)[1] for x in xs]
    return list(reversed(up)) + lo[1:]


def airfoil_metrics(npts=2001):
    """Max thickness normal to the camber line, and the naive vertical gap."""
    xs = [i / (npts - 1) for i in range(npts)]
    t_normal = max(2 * naca4_thickness(x) for x in xs)
    x_tn = max(xs, key=lambda x: naca4_thickness(x))
    # where the max VERTICAL gap of the cambered section actually sits, and how
    # far the naive vertical construction displaces the surface from the true one
    t_vert, x_tv, d_naive, x_dn = 0.0, 0.0, 0.0, 0.0
    for x in xs:
        (xu, yu), (xl, yl) = naca4_surface(x)
        if abs(yu - yl) > t_vert:
            t_vert, x_tv = abs(yu - yl), x
        yc, dy = naca4_camber(x)
        yt = naca4_thickness(x)
        th = math.atan(dy)
        d = 2 * yt * abs(math.sin(th / 2))       # |naive point - normal point|
        if d > d_naive:
            d_naive, x_dn = d, x
    (xte_u, yte_u), (xte_l, yte_l) = naca4_surface(1.0)
    te_gap = math.hypot(xte_u - xte_l, yte_u - yte_l)
    area = 0.0                                    # section area by the shoelace rule
    pts = airfoil_points(801)
    for i in range(len(pts) - 1):
        area += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
    area = abs(area) / 2.0
    return dict(t_normal=t_normal, x_t=x_tn, t_vert=t_vert, x_tv=x_tv,
                d_naive=d_naive, x_dn=x_dn, te_gap=te_gap, area=area)


def wing_chord(y):
    """Local chord at semi-span station y. Layer 2 owns the planform rule."""
    return sd.chord_planform(abs(y))


def wing_le_x(y):
    """Leading edge x at station y: quarter-chord line is unswept (layer 1)."""
    return pd.X_LE_ROOT + 0.25 * (pd.C_ROOT - wing_chord(y))


def wing_twist(y):
    """Geometric incidence at station y: root incidence plus linear washout."""
    return pd.INCIDENCE + pd.TWIST * (abs(y) / (pd.B_SPAN / 2))


Z_WING_ROOT = B_MAX       # high wing: root chord plane sits on the crown line
X_WING_ROOT_LE = pd.X_LE_ROOT


def wing_point(y, xc, surface="u"):
    """A point on the wing surface at semi-span y, chord fraction xc, in body axes."""
    c = wing_chord(y)
    up, lo = naca4_surface(xc)
    u, v = up if surface == "u" else lo
    # rotate by the local geometric incidence about the leading edge, nose-up positive
    th = math.radians(wing_twist(y))
    xr = u * math.cos(th) + v * math.sin(th)
    zr = -u * math.sin(th) + v * math.cos(th)
    x = wing_le_x(y) + c * xr
    z = Z_WING_ROOT + c * zr + abs(y) * math.tan(math.radians(pd.DIHEDRAL))
    return x, y, z


# ───────────────────────────────────────────────────────────── rib schedule
RIB_PITCH_MAX = 0.22      # m, ASSUMED — buckling of the skin between ribs is not
#                           sized in any layer; this is a workshop-typical pitch.
N_RIB_BAYS = int(math.ceil((pd.B_SPAN / 2) / RIB_PITCH_MAX))
RIB_PITCH = (pd.B_SPAN / 2) / N_RIB_BAYS
RIB_YS = [i * RIB_PITCH for i in range(N_RIB_BAYS + 1)]


def _spar_root():
    """Layer 2's root spar, imported not re-derived."""
    _, _, sh_u, mo_u = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    return sd.spar_size(mo_u[0], sh_u[0], sd.C_ROOT), sh_u, mo_u


def rib_table():
    """
    One row per rib: chord, twist, the spar cutout it must carry, and whether the
    airfoil is deep enough at the cutout's fore and aft faces to contain it.
    """
    root, sh_u, mo_u = _spar_root()
    ys_l, _, _, mo_l = sd.spanwise_loads(sd.N_LIMIT_POS * sd.SF_ULT)
    t_cap_root = root["A_cap"] / root["width"]
    rows = []
    for y in RIB_YS:
        c = wing_chord(y)
        h_i = 0.86 * pd.TC_WING * c
        # layer 2's own cap-taper law (sd.deflection): area follows the moment and
        # the inverse of the local depth, floored at 15% of root
        i = min(range(len(ys_l)), key=lambda k: abs(ys_l[k] - y))
        A_i = max(root["A_cap"] * (mo_l[i] / mo_l[0]) * (root["h"] / max(h_i, 1e-9)),
                  0.15 * root["A_cap"])
        t_cap = A_i / root["width"]
        box_h = h_i + t_cap                   # outer height of the two-cap box
        box_w = root["width"]
        x_front = pd.XC_MAX_T - 0.5 * box_w / c
        x_back = pd.XC_MAX_T + 0.5 * box_w / c
        depth_front = 2 * naca4_thickness(x_front) * c
        depth_back = 2 * naca4_thickness(x_back) * c
        fits = min(depth_front, depth_back) >= box_h
        rows.append(dict(y=y, c=c, twist=wing_twist(y), A_cap=A_i, t_cap=t_cap,
                         h=h_i, box_h=box_h, box_w=box_w, x_front=x_front,
                         x_back=x_back, depth_min=min(depth_front, depth_back),
                         fits=fits, z=abs(y) * math.tan(math.radians(pd.DIHEDRAL))))
    return rows, root


def airfoil_report():
    print()
    print("=" * 88)
    print("2. NACA 4415 AND THE WING — thickness normal to the camber line")
    print("=" * 88)
    m = airfoil_metrics()
    print(f"  4-digit series m {NACA_M:.2f}, p {NACA_P:.2f}, t {NACA_T:.2f}"
          f"   (t/c imported from layer 1 TC_WING)")
    print(f"  closed-TE quartic coefficient {NACA_A[4]:+.4f} in place of the open-TE"
          f" -0.1015")
    print(f"  {'max thickness NORMAL to camber':<44}{m['t_normal']:.5f} c"
          f"  at x/c {m['x_t']:.3f}")
    print(f"  {'max VERTICAL gap of the cambered section':<44}{m['t_vert']:.5f} c"
          f"  at x/c {m['x_tv']:.3f}")
    print(f"  {'naive vertical build displaces surface by':<44}{m['d_naive']:.5f} c"
          f"  at x/c {m['x_dn']:.3f}")
    print(f"     = {m['d_naive']*pd.C_ROOT*1000:.2f} mm on the {pd.C_ROOT*1000:.0f} mm root"
          f" chord — a mould error, not a rounding error.")
    print(f"  {'trailing-edge gap':<44}{m['te_gap']:.2e} c   (closes)")
    print(f"  {'section area':<44}{m['area']:.5f} c^2")
    print(f"  layer 1's XC_MAX_T = {pd.XC_MAX_T:.3f} feeds ff_wing(). The 4-digit thickness")
    print(f"  distribution peaks at x/c {m['x_t']:.3f} and the cambered section's vertical")
    print(f"  maximum at x/c {m['x_tv']:.3f}. Both differ from layer 1's value by"
          f" {min(abs(m['x_t']-pd.XC_MAX_T), abs(m['x_tv']-pd.XC_MAX_T))/pd.XC_MAX_T:.1%};")
    print(f"  ff_wing at {m['x_tv']:.3f} is {pd.ff_wing(pd.TC_WING, m['x_tv']):.4f} against"
          f" {pd.ff_wing(pd.TC_WING, pd.XC_MAX_T):.4f} at layer 1's value"
          f" ({pd.ff_wing(pd.TC_WING, m['x_tv'])/pd.ff_wing(pd.TC_WING, pd.XC_MAX_T)-1:+.2%}).")
    print(f"  Not a defect — Abbott tabulates the cambered maximum — but it is not the")
    print(f"  same quantity the form-factor correlation wants, and the sign is adverse.")

    rows, root = rib_table()
    print()
    print(f"  RIB SCHEDULE — {len(rows)} ribs per semi-span at {RIB_PITCH*1000:.1f} mm pitch")
    print(f"  spar cutout at x/c {pd.XC_MAX_T:.3f}, box width {root['width']*1000:.0f} mm,")
    print(f"  cap area and depth from layer 2's spar (A_cap root {root['A_cap']*1e6:.1f} mm^2,")
    print(f"  h root {root['h']*1000:.1f} mm, web {root['t_web']*1000:.2f} mm, driver"
          f" {root['driver']}/{root['web_driver']})")
    print()
    print(f"  {'rib':>4}{'y mm':>8}{'chord mm':>10}{'twist deg':>11}{'dihed z mm':>12}"
          f"{'cutout w x h mm':>18}{'airfoil mm':>12}  fit")
    for i, r in enumerate(rows):
        print(f"  {i:>4}{r['y']*1000:8.1f}{r['c']*1000:10.1f}{r['twist']:11.2f}"
              f"{r['z']*1000:12.1f}"
              f"{r['box_w']*1000:11.1f} x{r['box_h']*1000:5.1f}"
              f"{r['depth_min']*1000:12.1f}  {'OK' if r['fits'] else 'FAIL'}")
    bad = [i for i, r in enumerate(rows) if not r["fits"]]
    if bad:
        print(f"  RIB CUTOUT DOES NOT FIT INSIDE THE AIRFOIL at ribs {bad}.")
    else:
        print(f"  every rib contains its spar box with "
              f"{min(r['depth_min']-r['box_h'] for r in rows)*1000:.1f} mm to spare at worst.")
    return rows, root, m


# ──────────────────────────── 3. the loft integrated, and the loop back to layer 1
NRING = 72                # points around each section of the triangulated surface
X_BOOM_STATIONS = 16


def station_ext(x):
    """The loft rule extended aft of L_FUSE by the constant-section tail boom."""
    if x <= pd.L_FUSE:
        return station(x)
    return D_BOOM / 2.0, D_BOOM / 2.0, N_NOSE_TIP, Z_UPSWEEP


def body_stations():
    xs = list(X_STATIONS)
    for i in range(1, X_BOOM_STATIONS + 1):
        xs.append(pd.L_FUSE + (X_TAIL_END - pd.L_FUSE) * i / X_BOOM_STATIONS)
    return xs


def build_body_surface(nring=NRING):
    """
    Closed triangulated fuselage + boom. Returns (verts, tris, ncap) where the
    LAST ncap triangles are the flat base at the boom cut, which is not wetted.
    Winding is outward. This same mesh is what goes into the .obj, so the number
    in the report and the shape in the CAD file cannot drift apart.
    """
    xs = body_stations()
    verts, rings = [], []
    for x in xs:
        a, b, n, zc = station_ext(x)
        ring = []
        for j in range(nring):
            t = 2.0 * math.pi * j / nring
            y, z = superellipse_point(a, b, n, zc, t)
            ring.append(len(verts))
            verts.append((x, y, z))
        rings.append(ring)
    tris = []
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(nring):
            k = (j + 1) % nring
            tris.append((r0[j], r1[j], r1[k]))
            tris.append((r0[j], r1[k], r0[k]))
    ncap = 0
    cx, ca, cb, cn, czc = xs[-1], *station_ext(xs[-1])
    centre = len(verts)
    verts.append((cx, 0.0, czc))
    for j in range(nring):
        k = (j + 1) % nring
        tris.append((rings[-1][k], rings[-1][j], centre))
        ncap += 1
    return verts, tris, ncap


def _tri_area(p, q, r):
    ux, uy, uz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    vx, vy, vz = r[0] - p[0], r[1] - p[1], r[2] - p[2]
    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    return 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)


def mesh_area_volume(verts, tris, ncap):
    """
    Wetted area (base cap excluded), the part of it forward of L_FUSE — the
    like-for-like comparison with layer 1's SWET_FUSE — and the enclosed volume
    by the divergence theorem, V = (1/6) sum (v0 . (v1 x v2)).
    """
    swet = swet_body = vol = 0.0
    for idx, (i, j, k) in enumerate(tris):
        p, q, r = verts[i], verts[j], verts[k]
        a = _tri_area(p, q, r)
        if idx < len(tris) - ncap:
            swet += a
            if (p[0] + q[0] + r[0]) / 3.0 <= pd.L_FUSE:
                swet_body += a
        vol += (p[0] * (q[1] * r[2] - q[2] * r[1])
                - p[1] * (q[0] * r[2] - q[2] * r[0])
                + p[2] * (q[0] * r[1] - q[1] * r[0])) / 6.0
    cap = sum(_tri_area(verts[i], verts[j], verts[k])
              for i, j, k in tris[len(tris) - ncap:])
    return swet, swet_body, abs(vol), cap


_MESH = None


def mesh():
    global _MESH
    if _MESH is None:
        _MESH = build_body_surface()
    return _MESH


# Semi-recessed store bays. The recess removes belly skin over the opening and
# adds a roof and four walls. Net wetted-area change, per bay:
RECESS_L, RECESS_W = pd.STORE_L + 0.02, pd.STORE_W + 0.015    # 10/7.5 mm clearance
RECESS_NET_SWET = pd.STORES_N * 2.0 * pd.RECESS_DEPTH * (RECESS_L + RECESS_W)
RECESS_VOL = pd.STORES_N * RECESS_L * RECESS_W * pd.RECESS_DEPTH


def wing_section_area(x):
    """Exposed wing cross-sectional area cut by the plane at station x (both sides)."""
    a_body = station_ext(x)[0] if x <= X_TAIL_END else 0.0
    nseg, tot = 200, 0.0
    y0, y1 = 0.0, pd.B_SPAN / 2
    dy = (y1 - y0) / nseg
    for i in range(nseg):
        y = y0 + (i + 0.5) * dy
        if y <= a_body:
            continue
        c = wing_chord(y)
        xi = (x - wing_le_x(y)) / c
        if 0.0 <= xi <= 1.0:
            th = math.radians(wing_twist(y))
            tot += 2 * naca4_thickness(xi) * c * math.cos(th) * dy
    return 2.0 * tot


def tail_section_area(x):
    """Cross-sectional area of the horizontal and vertical tails at station x."""
    tot = 0.0
    for span, chord, x_qc in ((B_HT, C_HT, X_TAIL_QC), (B_VT, C_VT, X_TAIL_QC)):
        xle = x_qc - 0.25 * chord
        xi = (x - xle) / chord
        if 0.0 <= xi <= 1.0:
            tot += 2 * naca4_thickness(xi, pd.TC_TAIL) * chord * span
    return tot


def area_distribution(nst=97):
    """Total cross-sectional area vs station, and its first difference."""
    xs = [X_TAIL_END * i / (nst - 1) for i in range(nst)]
    a_body = [superellipse_area(*station_ext(x)[:3]) if x <= X_TAIL_END else 0.0
              for x in xs]
    a_wing = [wing_section_area(x) for x in xs]
    a_tail = [tail_section_area(x) for x in xs]
    a_tot = [b + w + t for b, w, t in zip(a_body, a_wing, a_tail)]
    dA = [0.0] * nst
    for i in range(1, nst - 1):
        dA[i] = (a_tot[i + 1] - a_tot[i - 1]) / (xs[i + 1] - xs[i - 1])
    dA[0] = (a_tot[1] - a_tot[0]) / (xs[1] - xs[0])
    dA[-1] = (a_tot[-1] - a_tot[-2]) / (xs[-1] - xs[-2])
    return xs, a_body, a_wing, a_tail, a_tot, dA


def area_jumps(xs, dA):
    """Largest step in dA/dx between adjacent stations, and where it happens."""
    worst, where = 0.0, 0.0
    for i in range(1, len(dA)):
        j = abs(dA[i] - dA[i - 1])
        if j > worst:
            worst, where = j, 0.5 * (xs[i] + xs[i - 1])
    return worst, where


class _layer1_geometry:
    """
    Substitute this loft's geometry into layer 1 and run LAYER 1's OWN drag and
    performance code on it. Nothing is recomputed here; the constants are put
    back on exit, so layer 1 is unmodified before and after.
    """

    def __init__(self, swet, d_eq, l_ref):
        self.new = (swet, d_eq, l_ref)

    def __enter__(self):
        self.old = (pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE)
        pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE = self.new
        return self

    def __exit__(self, *exc):
        pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE = self.old
        return False


def loft_geometry():
    """Everything the closure with layer 1 needs, from the mesh and the rule."""
    verts, tris, ncap = mesh()
    swet_mesh, swet_body, vol_mesh, cap = mesh_area_volume(verts, tris, ncap)
    # body-only (to L_FUSE) figures, for a like-for-like comparison with layer 1
    swet_axial = loft_wetted_axial()
    vol_axial = loft_volume_axial()
    a_max = max(section_area(x) for x in X_STATIONS)
    d_eq = math.sqrt(4.0 * a_max / math.pi)
    return dict(swet_mesh=swet_mesh, swet_body=swet_body, vol_mesh=vol_mesh, cap=cap,
                swet_axial=swet_axial, vol_axial=vol_axial,
                a_max=a_max, d_eq=d_eq)


def closure_report():
    print()
    print("=" * 88)
    print("3. THE LOFT vs LAYER 1 — wetted area, volume, area distribution")
    print("=" * 88)
    g = loft_geometry()
    swet_boom = g["swet_mesh"] - g["swet_body"]
    swet_loaded = g["swet_mesh"]
    swet_clean = g["swet_mesh"] + RECESS_NET_SWET
    print("  WETTED AREA — like for like, then the terms layer 1 has no component for")
    print(f"    {'loft body, nose to L_FUSE, triangulated':<48}{g['swet_body']:8.4f} m^2")
    print(f"    {'  same by the axial perimeter integral':<48}{g['swet_axial']:8.4f} m^2"
          f"   ({g['swet_axial']/g['swet_body']-1:+.2%})")
    print(f"    {'layer 1 SWET_FUSE = 2(LW+LH) x 0.82':<48}{pd.SWET_FUSE:8.4f} m^2")
    d_body = g["swet_body"] - pd.SWET_FUSE
    print(f"    {'DELTA, body only — the true wetted-area error':<48}{d_body:+8.4f} m^2"
          f"   ({d_body/pd.SWET_FUSE:+.1%})")
    if d_body < 0:
        print("    The box is a POOR upper bound, not an optimistic one: it charges full")
        print("    depth and full breadth over the whole 2.30 m, and the real loft spends")
        print(f"    {L_NOSE:.2f} m of nose and {L_TAILCONE:.2f} m of tailcone well inside that"
              " envelope.")
    else:
        print("    The real loft is WETTER than the box: layer 1's build-up is optimistic.")
    print()
    print(f"    {'tail boom, L_FUSE to tail TE — NOT IN LAYER 1':<48}{swet_boom:8.4f} m^2")
    print(f"    {'base cut at the boom (not wetted)':<48}{g['cap']:8.4f} m^2")
    print(f"    {'empty bay cavities, stores released':<48}{RECESS_NET_SWET:8.4f} m^2")
    print("      4 pockets of 2 x depth x (L + W); with stores loaded these walls are")
    print("      filled and layer 1's Cd 0.10 cavity term stands in for them, so they are")
    print("      charged ONLY in the stores-released case — which layer 1 calls 'clean'")
    print("      and gives no cavity term at all.")
    print()
    print(f"    {'TRUE FUSELAGE WETTED, stores loaded':<48}{swet_loaded:8.4f} m^2"
          f"   ({swet_loaded/pd.SWET_FUSE-1:+.1%} vs layer 1)")
    print(f"    {'TRUE FUSELAGE WETTED, stores released':<48}{swet_clean:8.4f} m^2"
          f"   ({swet_clean/pd.SWET_FUSE-1:+.1%} vs layer 1)")
    print()
    print("  EQUIVALENT DIAMETER AND REFERENCE LENGTH")
    print(f"    {'max section area':<46}{g['a_max']*1e4:8.1f} cm^2")
    print(f"    {'loft equivalent diameter':<46}{g['d_eq']*1000:8.1f} mm")
    print(f"    {'layer 1 D_FUSE_EQ (from the box)':<46}{pd.D_FUSE_EQ*1000:8.1f} mm"
          f"   ({g['d_eq']/pd.D_FUSE_EQ-1:+.1%})")
    print(f"    {'reference length used below (nose to tail TE)':<46}"
          f"{L_OVERALL:8.3f} m   (layer 1 uses L_FUSE {pd.L_FUSE:.3f} m)")

    print()
    print("  ENCLOSED VOLUME — two independent integrations")
    print(f"    {'divergence theorem on the triangulation':<46}"
          f"{g['vol_mesh']*1000:8.2f} L   (body + boom)")
    print(f"    {'axial Simpson integral of section area':<46}"
          f"{g['vol_axial']*1000:8.2f} L   (body only, to L_FUSE)")
    v_boom = math.pi * (D_BOOM / 2) ** 2 * (X_TAIL_END - pd.L_FUSE)
    print(f"    {'analytic boom cylinder':<46}{v_boom*1000:8.2f} L")
    print(f"    {'axial + boom':<46}{(g['vol_axial']+v_boom)*1000:8.2f} L"
          f"   (agree to {abs(g['vol_mesh']-g['vol_axial']-v_boom)/g['vol_mesh']:.3%})")
    vc = pd.volume_closure()
    print(f"    {'layer 1 gross box volume':<46}{vc['gross']:8.2f} L")
    print(f"    {'DELTA, loft body vs box':<46}"
          f"{g['vol_axial']*1000-vc['gross']:+8.2f} L"
          f"   ({g['vol_axial']*1000/vc['gross']-1:+.1%})")
    print("    A tapered nose and a 1.0 m tailcone are not free: layer 1's 62% usable")
    print("    fraction was applied to a volume the airframe does not have. Section 4")
    print("    recomputes the usable volume against the loft, station by station.")

    print()
    print("  CROSS-SECTIONAL AREA DISTRIBUTION")
    print("  At M ~ 0.09 this is not a wave-drag question — there is no wave drag. It is")
    print("  a smoothness question: a step in dA/dx is a step in the streamwise pressure")
    print("  gradient, which is where interference drag and local separation live.")
    xs, ab, aw, at_, atot, dA = area_distribution()
    print(f"    {'x m':>6}{'body':>9}{'wing':>9}{'tail':>9}"
          f"{'total':>10}{'dA/dx':>11}  profile   (cm^2, cm^2/m)")
    amax = max(atot)
    for i in range(0, len(xs), 4):
        bar = "#" * int(round(24 * atot[i] / amax))
        print(f"    {xs[i]:6.3f}{ab[i]*1e4:9.1f}{aw[i]*1e4:9.1f}{at_[i]*1e4:9.1f}"
              f"{atot[i]*1e4:10.1f}{dA[i]*1e4:11.0f}  {bar}")
    jump, where = area_jumps(xs, dA)
    print(f"    largest step in dA/dx {jump*1e4:.1f} cm^2/m at x = {where:.3f} m")
    for label, xw in (("wing leading edge", wing_le_x(A_MAX)),
                      ("wing trailing edge", wing_le_x(A_MAX) + wing_chord(A_MAX)),
                      ("bay forward face", X_BAY_FWD),
                      ("bay aft face", X_BAY_AFT),
                      ("start of aft closure", X_CONST_1)):
        print(f"      {label:<24}x = {xw:6.3f} m")
    print("    The step sits at the wing leading edge, where the exposed wing area")
    print("    appears with no fairing in this loft. REQUIREMENT: a wing-body fillet")
    print(f"    that spreads that {jump*1e4:.0f} cm^2/m step over at least one root chord")
    print(f"    ({pd.C_ROOT*1000:.0f} mm). It is not drawn here and its drag credit is not taken.")
    return g, swet_loaded, swet_clean, xs, atot, dA
# ──────────────────────── 3b. layer 1's own drag and performance, on this geometry
# `io` and `contextlib` are used for exactly one thing: to run layer 1's own
# performance_report() twice with different geometry and read its numbers back,
# rather than retyping its Breguet line here. Nothing else in this file does I/O.
import io
import contextlib

# Propulsive efficiency. This file used to carry its own ETA_PROP = 0.72 because
# layer 1 had the number inline at six sites and exposed no constant to import;
# that was written up as UPSTREAM FINDING 3 below. Layer 1 has since closed it
# (pd F-18) and now owns BOTH ends of the band, so nothing is restated here:
#   pd.ETA_PROP    - `prop`'s blade-element result at the cruise point
#   pd.ETA_PROP_L1 - layer 1's original assumption, the low end of the band
# Everything in this file that needs a propulsive efficiency uses pd's, and the
# endurance sweep is published across the band rather than at one end of it.
ETA_PROP = pd.ETA_PROP
ETA_PROP_L1 = pd.ETA_PROP_L1
MTOW = sd.MTOW            # layer 2 already computes it from layer 1's mass items

# Layer 1's loiter allowance. This one IS still a bare literal in
# pd.performance_report() (`f_loiter = (1.30 * (0.5 / 1)) * ENG_BSFC_PARTIAL`,
# "30 min at ~1.3 kW") with no constant to import, so it is named here with the
# source line stated, and the endurance section checks it. See UPSTREAM FINDING 6.
PD_LOITER_KW = 1.30       # kW, fischer26m_pd.py performance_report(), f_loiter


def _capture(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*a, **kw)
    return buf.getvalue()


def _parse_ranges(text):
    """Pull (V, bsfc tag, range km) out of layer 1's printed RANGE block."""
    out = []
    for line in text.splitlines():
        if " range " in line and " radius " in line:
            tok = line.split()
            v = float(tok[0])
            r = float(tok[tok.index("range") + 1].replace(",", ""))
            tag = "typical" if "0.340" in line else "partial"
            out.append((v, tag, r))
    return out


def _parse_value(text, marker, offset=0):
    for line in text.splitlines():
        if marker in line:
            tok = line.split(marker)[1].split()
            return float(tok[offset].replace(",", "").replace("%", ""))
    return float("nan")


def endurance(V, swet, d_eq, l_ref, fuel, bsfc, eta=None):
    """
    Endurance at a given speed. Layer 1 publishes no endurance figure at all —
    it stops at range — so this is new here, but the drag comes from layer 1's
    drag_polar() run on this loft's geometry.

    The shaft power carries layer 1's accessory load, pd.P_ACCESSORY, exactly as
    pd.performance_report() charges it. An earlier revision of this function did
    not: it burned fuel for the propeller only, which flattered the endurance by
    the whole alternator draw. That draw is no longer small — layer 1 now carries
    `sys`'s measured equipment budget and `dyn`'s actuation line rather than the
    161 W it originally assumed.
    """
    eta = ETA_PROP if eta is None else eta
    with _layer1_geometry(swet, d_eq, l_ref):
        CD0, k, _, _ = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=True)
    q = 0.5 * pd.RHO_CR * V * V
    CL = MTOW * pd.G0 / (q * pd.S_REF)
    CD = CD0 + k * CL * CL
    P_shaft = q * pd.S_REF * CD * V / eta + pd.P_ACCESSORY    # W, prop + accessories
    mdot = bsfc * (P_shaft / 1000.0) / 3600.0            # kg/s
    return fuel / mdot, P_shaft, CL / CD


def drag_impact_report(swet_loaded, swet_clean, d_eq):
    print()
    print("=" * 88)
    print("3b. LAYER 1's DRAG POLAR, RE-RUN ON THE LOFT")
    print("=" * 88)
    print("  Nothing is recomputed here. The loft's wetted area, equivalent diameter and")
    print("  reference length are substituted into layer 1 and layer 1's own")
    print("  drag_polar() and performance_report() are called. The constants are put back.")
    # The comparison speed is layer 1's own design cruise, imported. It used to be
    # typed here as 30 m/s, which was layer 1's ORIGINAL cruise; the re-baselined
    # aircraft cruises slower and pd.V_CRUISE_DESIGN_L1 keeps the old figure.
    V = pd.V_CRUISE_DESIGN
    rows = []
    for tag, swet, deq, lref, kw in (
            ("layer 1 as published, loaded", pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE,
             dict(stores=True)),
            ("loft, loaded", swet_loaded, d_eq, L_OVERALL, dict(stores=True)),
            ("layer 1 as published, clean", pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE,
             dict(stores=False)),
            ("loft, clean + empty cavities", swet_clean, d_eq, L_OVERALL,
             dict(stores=False))):
        with _layer1_geometry(swet, deq, lref):
            CD0, k, e, parts = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, **kw)
        ldmax = 0.5 * math.sqrt(1 / (k * CD0))
        q = 0.5 * pd.RHO_CR * V * V
        CL = MTOW * pd.G0 / (q * pd.S_REF)
        ld_cr = CL / (CD0 + k * CL * CL)
        rows.append((tag, CD0, parts.get("fuselage", 0.0), ldmax, ld_cr))
    print()
    print(f"  {'configuration':<32}{'CD0':>9}{'CD0_fuse':>10}{'L/D max':>9}"
          f"{'L/D @' + format(V, '.1f'):>12}")
    for tag, CD0, cdf, ldmax, ldcr in rows:
        print(f"  {tag:<32}{CD0:9.5f}{cdf:10.5f}{ldmax:9.2f}{ldcr:12.2f}")
    d_loaded = rows[1][1] / rows[0][1] - 1
    d_clean = rows[3][1] / rows[2][1] - 1
    print()
    print(f"  loaded   CD0 {d_loaded:+.2%}   L/D max {rows[1][3]/rows[0][3]-1:+.2%}")
    print(f"  clean    CD0 {d_clean:+.2%}   L/D max {rows[3][3]/rows[2][3]-1:+.2%}")
    verdict = ("CONSERVATIVE" if d_loaded < 0 else "OPTIMISTIC")
    print(f"  Layer 1's fuselage drag is {verdict} against this loft, in both configurations.")
    print("  The box charges full breadth and depth over the whole length; the loft spends")
    print(f"  {L_NOSE + L_TAILCONE:.2f} m of that length tapering. That over-estimate is larger")
    print("  than the two terms layer 1 omits — the tail boom and, with the stores gone, the")
    print(f"  empty bay cavities — so the published polar is on the safe side by"
          f" {abs(d_loaded):.1%} loaded")
    print(f"  and {abs(d_clean):.1%} clean. It is still WRONG in")
    print("  both directions of its parts, and the parts do not cancel at other load-outs.")
    with _layer1_geometry(swet_loaded, d_eq, L_OVERALL):
        cd0_nocav, _, _, _ = pd.drag_polar(V, pd.RHO_CR, pd.MU_CR, stores=False)
    print(f"  The empty bay cavities alone are {(rows[3][1]-cd0_nocav)/rows[3][1]:.1%}"
          f" of the clean CD0, a term layer 1")
    print("  does not have, and they appear exactly when the aircraft is trying to make it")
    print("  home on the fuel it has left.")

    print()
    print("  RANGE — layer 1's performance_report(), same code, two geometries")
    base = _capture(pd.performance_report, MTOW)
    with _layer1_geometry(swet_loaded, d_eq, L_OVERALL):
        loft = _capture(pd.performance_report, MTOW)
    rb, rl = _parse_ranges(base), _parse_ranges(loft)
    print(f"    {'V m/s':>7}{'BSFC':>10}{'range km, layer 1':>20}{'on the loft':>14}"
          f"{'delta':>10}")
    for (v, tg, r0), (_, _, r1) in zip(rb, rl):
        print(f"    {v:7.0f}{tg:>10}{r0:20,.0f}{r1:14,.0f}{r1/r0-1:+10.2%}")
    for marker, label, unit in (("best L/D ", "best L/D in the cruise sweep", ""),
                                ("-> available for cruise", "cruise fuel", " kg")):
        b, l = _parse_value(base, marker), _parse_value(loft, marker)
        print(f"    {label:<30}{b:8.2f}{unit} -> {l:.2f}{unit}   ({l/b-1:+.2%})")

    print()
    print("  ENDURANCE — not published by layer 1 at any speed; computed here from")
    print("  layer 1's drag_polar() on the loft. Layer 1 publishes propulsion as a")
    print("  BAND, so this table is run at both ends of it and never at one:")
    print(f"    conservative  eta {ETA_PROP_L1:.3f}  BSFC {pd.ENG_BSFC_CONS:.3f}"
          f" kg/kWh   (layer 1's own assumptions)")
    print(f"    modelled      eta {ETA_PROP:.3f}  BSFC {pd.ENG_BSFC_PARTIAL:.3f}"
          f" kg/kWh   (`prop` BEMT + Willans line)")
    print(f"  Shaft power carries layer 1's accessory load,"
          f" {pd.P_ACCESSORY:.0f} W, at every speed.")
    f_cruise = _parse_value(loft, "-> available for cruise")
    print(f"    cruise fuel {f_cruise:.2f} kg (layer 1's own budget, on the loft)")
    print(f"    {'V m/s':>7}{'L/D':>7}{'eta':>7}{'BSFC':>8}{'P_prop W':>11}"
          f"{'P_shaft W':>12}{'endurance h':>13}")
    # The sweep is bounded BELOW by the 1-g stall at cruise density and MTOW, not
    # by a round number: at the re-baselined mass the old 22 m/s bottom of this
    # table is close enough to the stall to be worth stating rather than assuming.
    v_stall_cr = math.sqrt(2 * MTOW * pd.G0 / (pd.RHO_CR * pd.S_REF * sd.CLMAX))
    best = {}
    print(f"    1-g stall at cruise density, {MTOW:.2f} kg:"
          f" {v_stall_cr:.2f} m/s — the table starts above it.")
    for V in sorted({round(v_stall_cr * 1.1, 2), 25.0,
                     round(pd.V_CRUISE_DESIGN, 2), 28.0, 30.0, 33.0}):
        for eta, bsfc, tag in ((ETA_PROP_L1, pd.ENG_BSFC_CONS, "cons"),
                               (ETA_PROP, pd.ENG_BSFC_PARTIAL, "model")):
            E, P, LD = endurance(V, swet_loaded, d_eq, L_OVERALL, f_cruise, bsfc,
                                 eta=eta)
            print(f"    {V:7.2f}{LD:7.2f}{eta:7.3f}{bsfc:8.3f}"
                  f"{P-pd.P_ACCESSORY:11,.0f}{P:12,.0f}{E/3600:13.2f}")
            if E > best.get(tag, (0.0, 0.0))[0]:
                best[tag] = (E, V)
    print(f"    ENDURANCE BAND at the best speed in this sweep:"
          f" {best['cons'][0]/3600:.2f} h (at {best['cons'][1]:.2f} m/s,")
    print(f"    conservative pair) to {best['model'][0]/3600:.2f} h (at"
          f" {best['model'][1]:.2f} m/s, modelled pair) on"
          f" {f_cruise:.2f} kg.")
    # where the minimum-power speed actually is, unconstrained by the stall
    v_lo, v_hi = 10.0, 40.0
    for _ in range(200):
        m1 = v_lo + (v_hi - v_lo) / 3.0
        m2 = v_hi - (v_hi - v_lo) / 3.0
        if endurance(m1, swet_loaded, d_eq, L_OVERALL, f_cruise,
                     pd.ENG_BSFC_PARTIAL, eta=ETA_PROP)[1] < \
           endurance(m2, swet_loaded, d_eq, L_OVERALL, f_cruise,
                     pd.ENG_BSFC_PARTIAL, eta=ETA_PROP)[1]:
            v_hi = m2
        else:
            v_lo = m1
    v_mp = 0.5 * (v_lo + v_hi)
    print(f"    Minimum-power speed on this loft is {v_mp:.2f} m/s against a"
          f" {v_stall_cr:.2f} m/s stall:")
    if v_mp < v_stall_cr:
        print("    it is BELOW the stall, so best endurance is not a power-curve")
        print("    optimum at all — it is flown at the lowest speed the wing allows,")
        print("    and endurance is bounded by CLMAX, not by the drag polar.")
    else:
        print(f"    it is flyable, with {v_mp/v_stall_cr:.2f} of stall speed in hand.")
    _e, _p, _ld = endurance(best["model"][1], swet_loaded, d_eq, L_OVERALL,
                            f_cruise, pd.ENG_BSFC_PARTIAL, eta=ETA_PROP)
    print(f"    At that point the accessories are {pd.P_ACCESSORY/_p:.0%} of shaft power"
          f" — a fixed charge no")
    print("    aerodynamic improvement to this loft can touch, and it is the single")
    print("    largest lever on endurance that is not a fuel-fraction decision.")
    # layer 1's loiter allowance, against the power this loft actually needs
    p_lo = min(endurance(best[t][1], swet_loaded, d_eq, L_OVERALL, f_cruise, b,
                         eta=e)[1]
               for t, e, b in (("cons", ETA_PROP_L1, pd.ENG_BSFC_CONS),
                               ("model", ETA_PROP, pd.ENG_BSFC_PARTIAL)))
    print(f"    LOITER: layer 1's fuel budget charges 30 min at a flat"
          f" {PD_LOITER_KW*1000:,.0f} W. The lowest")
    print(f"    shaft power this loft reaches at any flyable speed and at either end of")
    print(f"    the band is {p_lo:,.0f} W, so that allowance is OPTIMISTIC by"
          f" {p_lo/(PD_LOITER_KW*1000)-1:+.0%}")
    print(f"    at the re-baselined {MTOW:.2f} kg. It is not corrected here — layer 1 owns")
    print(f"    the fuel budget — but it is recorded as UPSTREAM FINDING 6 below.")
    return rows
# ───────────────────────────────────── 4. the internal arrangement and clash check
# x for every equipment item is LAYER 1's mass arm — not a choice made here. y and
# z are this file's design freedom, and the packer below uses that freedom
# automatically. Where no (y, z) puts an item inside the loft at layer 1's x, the
# x has to move; that moves the CG, and the move is reported rather than absorbed.
T_SHELL = pd.SKIN_T + 0.008      # m, skin plus a smeared frame/longeron allowance.
#                                  ASSUMED — no layer sizes frames.
A_MIN_USABLE = 0.0060            # m^2, a section smaller than this holds nothing
#                                  bigger than wiring. ASSUMED.
CLEARANCE = 0.004                # m, minimum gap between two boxes before it counts
#                                  as a clash. ASSUMED — assembly clearance.

# The bay. Layer 1's width stack-up is 2*STORE_W + KEEL_W + 2*SKIN_T = W_FUSE
# EXACTLY, so there is no lateral clearance to give the recess. That is reported,
# not quietly fixed: the recess is built at zero side clearance here.
RECESS_W = pd.STORE_W
RECESS_L = pd.STORE_L + 0.020
RECESS_NET_SWET = pd.STORES_N * 2.0 * pd.RECESS_DEPTH * (RECESS_L + RECESS_W)
RECESS_VOL = pd.STORES_N * RECESS_L * RECESS_W * pd.RECESS_DEPTH
Y_STORE = pd.KEEL_W / 2 + pd.STORE_W / 2
TANDEM_GAP = (max(pd.STORE_ARMS) - min(pd.STORE_ARMS)) - pd.STORE_L

# canopy pack, from a stated pack density and the canopy layer 2 sized
FABRIC_AREAL = 0.037             # kg/m^2, 1.1 oz/yd^2 ripstop nylon (MIL-C-7020 III)
LINE_MASS_FRAC = 0.35            # lines + risers as a fraction of canopy mass, ASSUMED
PACK_DENSITY = 480.0             # kg/m^3, hand-packed round canopy. Knacke,
#                                  *Parachute Recovery Systems Design Manual*, gives
#                                  320-640 kg/m^3 by packing method; 480 is mid-band.

def _mm(lx, wy, hz):
    """A layout estimate, quoted in whole millimetres, returned in metres."""
    return (lx / 1000.0, wy / 1000.0, hz / 1000.0)


# The wing box's vertical envelope is not free either: it is the root thickness
# plus the rise the dihedral gives over the half span, both of them layer 1's.
WING_BOX_H = pd.TC_WING * pd.C_ROOT + (pd.B_SPAN / 2) * math.tan(
    math.radians(pd.DIHEDRAL))

# name -> (Lx, Wy, Hz) m, nominal y, nominal z, internal?, note.
#
# Sizes are LAYOUT ESTIMATES at PDR fidelity — see ASSUMPTIONS — and are written
# in whole millimetres through _mm(), which is the resolution the estimate
# actually has and the unit every report line in this file prints them in.
#
# FOUR ROWS ARE NOT ESTIMATES and are not written as numbers at all, because
# something upstream already owns them and restating them is the defect this
# package exists to eliminate:
#   engine + ignition   -> ENGINE_L/W/H, the same box the nose length is solved
#                          from at the top of this file. It used to be typed
#                          twice, and a change to one copy would have moved the
#                          nose without moving the box inside it.
#   wing structure      -> pd.C_ROOT, pd.B_SPAN and WING_BOX_H above.
#   fuselage structure  -> pd.L_FUSE, pd.W_FUSE, pd.H_FUSE. This row was layer
#                          1's fuselage box retyped to three decimal places.
#   tail surfaces       -> B_HT and B_VT, which this file already derives from
#                          layer 1's tail areas and aspect ratios at line ~183.
# The y and z offsets stay in metres: they are compared directly against loft
# coordinates and are this file's own design freedom, not estimates of a part.
ITEM_LAYOUT = {
    "engine + ignition":       ((ENGINE_L, ENGINE_W, ENGINE_H),  0.000,  0.010, True,
                                "50cc single: crankcase, cylinder, carb, ignition"),
    "engine installation":     (_mm(180, 170, 180),  0.000, -0.010, True,
                                "mount ring, isolators, exhaust, oil cooler (the cowl"
                                " IS the loft here, not a box inside it)"),
    "propeller + spinner":     (_mm(60, 610, 610),  0.000,  0.010, False,
                                "tractor disc ahead of the nose — external"),
    "fuel system (dry)":       (_mm(100, 90, 80), -0.150, -0.005, True,
                                "pump, filter, lines, header"),
    "fuel (mission)":          (_mm(300, 180, 145),  0.000,  0.020, True,
                                "bladder tank over the bay roof"),
    "avionics + autopilot":    (_mm(190, 150, 75), -0.100, -0.010, True,
                                "FC, GNSS, air-data, harness tray"),
    "comms + RF mast cluster": (_mm(150, 150, 110),  0.000,  0.060, True,
                                "mast bases and dorsal dome mount, inside the crown"),
    "power system":            (_mm(140, 110, 75),  0.110, -0.010, True,
                                "buffer LiPo, regulators, PMU"),
    "recovery (chute+airbag)": (_mm(260, 240, 180),  0.000,  0.020, True,
                                "mortar tube, canopy pack, bag, airbag inflator"),
    "release gear (4 bays)":   (_mm(520, 300, 45),  0.000, -0.030, True,
                                "latches, ejectors, sway pads, on the bay roof"),
    "catapult shoe + fittings":(_mm(180, 30, 70),  0.000, -0.150, False,
                                "keel fitting between the bay rows; protrudes below"
                                " the skin by design, it engages the launch rail"),
    "wing structure":          ((pd.C_ROOT, pd.B_SPAN, WING_BOX_H),  0.000, 0.000, False,
                                "external surface; the carry-through is drawn separately"),
    "fuselage structure":      ((pd.L_FUSE, pd.W_FUSE, pd.H_FUSE),  0.000, 0.000, False,
                                "the shell itself — it IS the loft, not an item in it"),
    "tail surfaces + booms":   ((0.500, B_HT, B_VT),  0.000,  0.100, False,
                                "empennage on the boom, aft of the body"),
}
NOT_CLASH_TESTED = ("wing structure", "fuselage structure", "tail surfaces + booms",
                    "propeller + spinner")
FIXED_BY_DESIGN = ("catapult shoe + fittings",)   # keel position is not negotiable
# Pairs allowed to interpenetrate, each with the reason it is not a clash.
NESTED_OK = {("engine + ignition", "engine installation"):
             "the mount and cowl are built around the engine"}
for _i in range(1, pd.STORES_N + 1):
    NESTED_OK[(f"store {_i}", f"recess {_i}")] = "the store sits in its recess"
    NESTED_OK[("release gear (4 bays)", f"recess {_i}")] = \
        "the ejector foot works through the bay roof"
    NESTED_OK[("release gear (4 bays)", f"store {_i}")] = "the latch grips the store"


def arrangement(nominal=True):
    """Every item as a placed axis-aligned box, stores and recesses first."""
    items = []
    z_store = -B_MAX + pd.RECESS_DEPTH - pd.STORE_H / 2
    z_recess = -B_MAX + pd.RECESS_DEPTH / 2
    for i, arm in enumerate(pd.STORE_ARMS, 1):
        y = Y_STORE if i % 2 else -Y_STORE
        items.append(dict(name=f"recess {i}", mass=0.0, x=arm, y=y, z=z_recess,
                          size=(RECESS_L, RECESS_W, pd.RECESS_DEPTH),
                          internal=True, kind="recess", fixed=True, probe="roof",
                          note="cavity cut into the belly"))
        items.append(dict(name=f"store {i}", mass=pd.STORE_MASS, x=arm, y=y,
                          z=z_store, size=(pd.STORE_L, pd.STORE_W, pd.STORE_H),
                          internal=False, kind="store", fixed=True, probe="full",
                          note=f"{pd.STORE_BURY:.0%} buried, "
                               f"{pd.STORE_EXPOSED:.0%} in the flow"))
    for name, m, arm, _note in pd.MASS_ITEMS:
        size, y, z, internal, lay_note = ITEM_LAYOUT[name]
        items.append(dict(name=name, mass=m, x=arm, y=y, z=z, size=size,
                          internal=internal, note=lay_note, kind="equipment",
                          fixed=(name in NOT_CLASH_TESTED
                                 or name in FIXED_BY_DESIGN), probe="full",
                          y0=y, z0=z, x0=arm))
    return items


def box_extents(it):
    lx, wy, hz = it["size"]
    return ((it["x"] - lx / 2, it["x"] + lx / 2),
            (it["y"] - wy / 2, it["y"] + wy / 2),
            (it["z"] - hz / 2, it["z"] + hz / 2))


def boxes_clash(a, b, clearance=CLEARANCE):
    """AABB overlap with a clearance band. Returns the overlap volume, 0 if clear."""
    ov = 1.0
    for (a0, a1), (b0, b1) in zip(box_extents(a), box_extents(b)):
        lo = max(a0 - clearance / 2, b0 - clearance / 2)
        hi = min(a1 + clearance / 2, b1 + clearance / 2)
        if hi <= lo:
            return 0.0
        ov *= (hi - lo)
    return ov


def nested(a, b):
    return ((a["name"], b["name"]) in NESTED_OK or (b["name"], a["name"]) in NESTED_OK)


def inside_section(x, y, z, margin=T_SHELL):
    """Superellipse implicit value on the inner mould line; <= 1 is contained."""
    if x < 0.0 or x > X_TAIL_END:
        return float("inf")
    a, b, n, zc = station_ext(x)
    a -= margin
    b -= margin
    if a <= 0.0 or b <= 0.0:
        return float("inf")
    return abs(y / a) ** n + abs((z - zc) / b) ** n


def containment(it, nx=9):
    """
    Worst implicit value over the box. probe='full' tests all eight corners;
    probe='roof' tests only the top face, because a belly recess is a POCKET —
    its opening is the skin, so its lower corners are on the outside by design.
    """
    (x0, x1), (y0, y1), (z0, z1) = box_extents(it)
    zs = (z1,) if it.get("probe") == "roof" else (z0, z1)
    worst, wx = 0.0, x0
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1)
        for y in (y0, y1):
            for z in zs:
                f = inside_section(x, y, z)
                if f > worst:
                    worst, wx = f, x
    return worst, wx


def _feasible(it, placed):
    if it["internal"] and containment(it)[0] > 1.0:
        return False
    for o in placed:
        if o["name"] in NOT_CLASH_TESTED or it["name"] in NOT_CLASH_TESTED:
            continue
        if nested(it, o):
            continue
        if boxes_clash(it, o) > 0.0:
            return False
    return True


Y_SEARCH, Z_SEARCH, X_SEARCH = 0.14, 0.12, 0.40
GRID = 0.005              # m, placement search step


def pack(items):
    """
    Place every non-fixed item. y and z are free within a window about the nominal
    position; x is layer 1's arm and is moved ONLY if no (y, z) works, and then by
    the least amount that does. Deterministic: fixed order, fixed grid, least-cost
    placement with ties broken by the search order.
    """
    placed = [it for it in items if it.get("fixed")]
    log = []
    free = [it for it in items if not it.get("fixed")]
    # hardest first: biggest box gets the free volume, deterministic tie-break on name
    free.sort(key=lambda i: (-i["size"][0] * i["size"][1] * i["size"][2], i["name"]))
    for it in free:
        ny = int(Y_SEARCH / GRID)
        nz = int(Z_SEARCH / GRID)
        best = None
        for dxs in (0,):
            for iy in range(-ny, ny + 1):
                for iz in range(-nz, nz + 1):
                    cand = dict(it)
                    cand["y"] = it["y0"] + iy * GRID
                    cand["z"] = it["z0"] + iz * GRID
                    cost = abs(iy) + abs(iz)
                    if best is not None and cost >= best[0]:
                        continue
                    if _feasible(cand, placed):
                        best = (cost, cand)
        if best is None:                      # x has to move
            nx = int(X_SEARCH / GRID)
            for ix in range(1, nx + 1):
                for sgn in (+1, -1):
                    for iy in range(-ny, ny + 1):
                        for iz in range(-nz, nz + 1):
                            cand = dict(it)
                            cand["x"] = it["x0"] + sgn * ix * GRID
                            cand["y"] = it["y0"] + iy * GRID
                            cand["z"] = it["z0"] + iz * GRID
                            if _feasible(cand, placed):
                                best = (0, cand)
                                break
                        if best:
                            break
                    if best:
                        break
                if best:
                    break
        if best is None:
            it["unplaced"] = True
            log.append((it["name"], None, None, None))
            placed.append(it)
            continue
        cand = best[1]
        log.append((it["name"], cand["x"] - it["x0"], cand["y"] - it["y0"],
                    cand["z"] - it["z0"]))
        it.update(x=cand["x"], y=cand["y"], z=cand["z"])
        placed.append(it)
    return items, log


def clash_list(items):
    clashes, declared, npairs = [], [], 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a["name"] in NOT_CLASH_TESTED or b["name"] in NOT_CLASH_TESTED:
                continue
            npairs += 1
            ov = boxes_clash(a, b)
            if ov <= 0.0:
                continue
            if nested(a, b):
                declared.append((a["name"], b["name"], ov,
                                 NESTED_OK.get((a["name"], b["name"]))
                                 or NESTED_OK.get((b["name"], a["name"]))))
            else:
                clashes.append((a["name"], b["name"], ov))
    return npairs, declared, clashes


def required_x_shift(it, step=0.005, limit=1.2):
    """Smallest |dx| that brings the box fully inside the loft, or None."""
    for k in range(1, int(limit / step) + 1):
        for sgn in (+1, -1):
            probe = dict(it)
            probe["x"] = it["x"] + sgn * k * step
            if containment(probe)[0] <= 1.0:
                return sgn * k * step
    return None


def bay_breadth_check():
    """
    Half-breadth the loft actually offers at the recess ROOF line, against the
    half-breadth two stores abreast plus the keel demand. The box layer 1 checked
    has vertical sides; a rounded belly does not.
    """
    z_roof = -B_MAX + pd.RECESS_DEPTH
    a, b, n, zc = station_ext(0.5 * (X_BAY_FWD + X_BAY_AFT))
    avail_outer = a * max(0.0, 1.0 - abs((z_roof - zc) / b) ** n) ** (1.0 / n)
    avail = avail_outer - pd.SKIN_T
    need = pd.KEEL_W / 2 + pd.STORE_W
    return dict(z_roof=z_roof, avail_outer=avail_outer, avail=avail, need=need,
                short=need - avail, w_req=2 * (need + pd.SKIN_T) * (a / avail_outer)
                if avail_outer > 0 else float("inf"))


def usable_volume():
    """
    Volume inside the shell at stations big enough to hold anything, less the four
    belly recesses. The honest replacement for layer 1's flat 62% of a box.
    """
    xs = body_stations()
    vol, x_first, x_last = 0.0, None, None
    for i in range(len(xs) - 1):
        xm = 0.5 * (xs[i] + xs[i + 1])
        a, b, n, _ = station_ext(xm)
        a -= T_SHELL
        b -= T_SHELL
        if a <= 0 or b <= 0:
            continue
        A = superellipse_area(a, b, n)
        if A < A_MIN_USABLE:
            continue
        vol += A * (xs[i + 1] - xs[i])
        x_first = xm if x_first is None else x_first
        x_last = xm
    return vol - RECESS_VOL, x_first, x_last


def canopy_pack():
    """Canopy fabric area, pack mass and pack volume from layer 2's own canopy."""
    txt = _capture(sd.recovery_report)
    d = None
    for line in txt.splitlines():
        if "round canopy dia" in line and "6.0 m/s" in line:
            d = float(line.split("round canopy dia")[1].split()[0])
    s0 = math.pi * d * d / 4.0
    m_pack = s0 * FABRIC_AREAL * (1 + LINE_MASS_FRAC)
    return d, s0, m_pack, m_pack / PACK_DENSITY


def cg_of(items):
    """Mass, and the three CG coordinates, of a placed arrangement."""
    m = sum(it["mass"] for it in items)
    return (m,
            sum(it["mass"] * it["x"] for it in items) / m,
            sum(it["mass"] * it["y"] for it in items) / m,
            sum(it["mass"] * it["z"] for it in items) / m)


def arrangement_report():
    print()
    print("=" * 88)
    print("4. INTERNAL ARRANGEMENT — every item placed, every pair tested")
    print("=" * 88)
    print(f"  inner mould line = loft minus {T_SHELL*1000:.0f} mm (skin {pd.SKIN_T*1000:.0f}"
          f" mm + smeared frames); assembly clearance {CLEARANCE*1000:.0f} mm")
    print("  x is LAYER 1's mass arm. y and z are free within a")
    print(f"  +/-{Y_SEARCH*1000:.0f} / +/-{Z_SEARCH*1000:.0f} mm window on a"
          f" {GRID*1000:.0f} mm grid; x moves only if nothing else works.")

    print()
    print("  THE BAY, BEFORE ANYTHING IS PACKED")
    w_stack = 2 * pd.STORE_W + pd.KEEL_W + 2 * pd.SKIN_T
    print(f"    layer 1 width stack   2 x {pd.STORE_W*1000:.0f} + keel"
          f" {pd.KEEL_W*1000:.0f} + skins {2*pd.SKIN_T*1000:.0f}"
          f" = {w_stack*1000:.0f} mm in {pd.W_FUSE*1000:.0f} mm")
    print(f"    lateral clearance available to the recess: "
          f"{(pd.W_FUSE - w_stack)*1000:.1f} mm PER PAIR — i.e. none.")
    print("    A semi-recessed bay needs sway pads and a release-gear side rail. At")
    print("    8 mm a side that is 32 mm of extra breadth: W_FUSE would have to go to")
    print(f"    {(w_stack + 0.032)*1000:.0f} mm. REQUIREMENT, and it is a re-loft, not a detail.")
    print(f"    tandem gap between store rows = arm spacing"
          f" {(max(pd.STORE_ARMS)-min(pd.STORE_ARMS))*1000:.0f} mm"
          f" - store {pd.STORE_L*1000:.0f} mm = {TANDEM_GAP*1000:.0f} mm")
    bb = bay_breadth_check()
    print(f"    at the recess roof (z = {bb['z_roof']*1000:+.0f} mm) the ROUNDED belly offers")
    print(f"    a half-breadth of {bb['avail_outer']*1000:.1f} mm outside the skin,"
          f" {bb['avail']*1000:.1f} mm inside it;")
    print(f"    two stores abreast plus half the keel need {bb['need']*1000:.1f} mm."
          f"  SHORT BY {bb['short']*1000:.1f} mm A SIDE.")
    print("    Layer 1's width stack is a RECTANGLE check. A rectangle 430 mm wide has")
    print("    430 mm of breadth at every height; a rounded belly does not, and the store")
    print("    is at the height where it has least. Adding the sway-pad clearance on top,")
    print(f"    W_FUSE would have to reach about"
          f" {2*(bb['need']+bb['short']+0.008+pd.SKIN_T)*1000:.0f} mm — a re-loft.")
    print(f"    layer 1's own length stack-up budgets BAY_GAP_L ="
          f" {pd.BAY_GAP_L*1000:.0f} mm between the rows.")
    if abs(TANDEM_GAP - pd.BAY_GAP_L) > 1e-9:
        print(f"    THESE DISAGREE by {abs(TANDEM_GAP-pd.BAY_GAP_L)*1000:.0f} mm. The arms"
              f" and the packing check in layer 1")
        print("    describe two different aircraft; the arms win, because the CG is built")
        print("    on them. Opening the rows to the budgeted gap moves each pair"
              f" {pd.BAY_GAP_L/2*1000:.0f} mm.")

    items, log = pack(arrangement())
    print()
    print(f"  {'item':<25}{'kg':>6}{'x m':>7}{'y m':>7}{'z m':>7}"
          f"{'L x W x H mm':>19}{'moved mm':>19}")
    for it in items:
        lx, wy, hz = it["size"]
        mv = ""
        if it["kind"] == "equipment" and not it.get("fixed"):
            dx = it["x"] - it["x0"]
            dy = it["y"] - it["y0"]
            dz = it["z"] - it["z0"]
            if it.get("unplaced"):
                mv = "NO PLACEMENT"
            elif abs(dx) + abs(dy) + abs(dz) > 1e-9:
                mv = (f"{dx*1000:+.0f}/{dy*1000:+.0f}/{dz*1000:+.0f}")
        print(f"  {it['name']:<25}{it['mass']:6.2f}{it['x']:7.3f}{it['y']:7.3f}"
              f"{it['z']:7.3f}{lx*1000:6.0f}x{wy*1000:4.0f}x{hz*1000:4.0f}"
              f"{mv:>19}")

    print()
    print("  CONTAINMENT — f = |y/a|^n + |(z-zc)/b|^n on the inner mould line, f<=1 in")
    print(f"  {'item':<26}{'f_max':>8}{'at x m':>9}   verdict")
    fails = []
    for it in items:
        if not it["internal"]:
            continue
        f, wx = containment(it)
        if f > 1.0:
            fails.append(it)
        print(f"  {it['name']:<26}{f:8.3f}{wx:9.3f}   "
              f"{'inside' if f <= 1.0 else 'PROTRUDES THROUGH THE SKIN'}")

    print()
    print("  CLASH CHECK — every pair of placed boxes, axis-aligned, with clearance")
    npairs, declared, clashes = clash_list(items)
    print(f"  {npairs} pairs tested | {len(declared)} declared nested |"
          f" {len(clashes)} undeclared clash(es) | {len(fails)} containment failure(s)")
    reasons = []
    for _, _, _, why in declared:
        if why not in reasons:
            reasons.append(why)
    for n1, n2, ov, why in declared:
        print(f"    nested  {n1:<22}/{n2:<20}{ov*1e6:8.0f} cm^3"
              f"  [{reasons.index(why)+1}]")
    for k, why in enumerate(reasons, 1):
        print(f"      [{k}] {why}")
    if clashes:
        for n1, n2, ov in sorted(clashes, key=lambda c: -c[2]):
            print(f"    CLASH   {n1:<22}/{n2:<20}{ov*1e6:8.0f} cm^3 OVERLAP")
    else:
        print("    PASS — no undeclared overlap between any two boxes.")
    if fails:
        for it in fails:
            sh = required_x_shift(it)
            print(f"    OUT OF SKIN  {it['name']:<24} "
                  f"{'needs dx ' + format(sh*1000, '+.0f') + ' mm' if sh else 'no dx fixes it'}")
    else:
        print("    PASS — every internal box lies inside the loft at its own station.")
    unplaced = [it for it in items if it.get("unplaced")]
    if unplaced:
        print(f"    NOT PLACED — {len(unplaced)} item(s): the packer found NO (x, y, z)")
        print(f"    inside this loft, clear of everything already placed, anywhere in")
        print(f"    its +/-{Y_SEARCH*1000:.0f}/{Z_SEARCH*1000:.0f} mm lateral window or"
              f" +/-{X_SEARCH*1000:.0f} mm of travel along x. They are")
        print("    left at layer 1's own arm and nominal offset, so the clash and")
        print("    containment lines above are NOT satisfied for them — the overlaps")
        print("    they appear in are real, not an artefact of the search order:")
        for it in unplaced:
            lx, wy, hz = it["size"]
            print(f"      {it['name']:<26} {lx*1000:.0f}x{wy*1000:.0f}x{hz*1000:.0f} mm"
                  f"  at layer 1 arm {it['x0']:.3f} m")
        print("    This is a REQUIREMENT on the next loft, not a result: either the")
        print("    section grows where these items sit, or they are repackaged into")
        print("    shapes this body can hold. It is recorded, not packed away.")
    else:
        print("    PASS — every free item found a placement without leaving layer 1's arm"
              " window.")

    print()
    print("  FREE VOLUME — measured against the loft, not against a box")
    vu, xf, xl = usable_volume()
    vc = pd.volume_closure()
    v_items = sum(it["size"][0] * it["size"][1] * it["size"][2]
                  for it in items if it["internal"] and it["kind"] == "equipment")
    g = loft_geometry()
    print(f"    {'loft gross (body + boom)':<46}{g['vol_mesh']*1000:8.1f} L")
    print(f"    {'inside the shell, sections above the floor':<46}"
          f"{(vu+RECESS_VOL)*1000:8.1f} L")
    print(f"    {'less the four belly recesses':<46}{-RECESS_VOL*1000:8.1f} L")
    print(f"    {'USABLE VOLUME OF THE REAL LOFT':<46}{vu*1000:8.1f} L")
    print(f"    {'layer 1 usable (62% of the box)':<46}{vc['usable']:8.1f} L")
    print(f"    {'DELTA':<46}{vu*1000-vc['usable']:+8.1f} L"
          f"   ({vu*1000/vc['usable']-1:+.1%})")
    print(f"    {'layer 1 demand':<46}{vc['total']:8.1f} L")
    print(f"    {'MARGIN on the loft':<46}{vu*1000-vc['total']:+8.1f} L"
          f"   (layer 1 published {vc['margin']:+.1f} L)")
    print(f"    {'sum of the placed equipment boxes':<46}{v_items*1000:8.1f} L")
    print(f"    {'free volume after the real arrangement':<46}"
          f"{(vu-v_items)*1000:+8.1f} L")
    print(f"    usable run x = {xf:.3f} to {xl:.3f} m; outside it the inner section is")
    print(f"    below {A_MIN_USABLE*1e4:.0f} cm^2 and takes wiring, not equipment.")
    print(f"    Layer 1's 62% rule survives this test better than it deserves to: on the")
    print(f"    loft the usable fraction of the gross body is"
          f" {vu/g['vol_mesh']:.1%}, not {0.62:.0%},")
    print(f"    but it was applied to a gross volume {vc['gross']/(g['vol_mesh']*1000)-1:+.0%}"
          f" too large, and the two errors")
    print(f"    partly cancel. That is luck, not method.")

    print()
    print("  RECOVERY PACK — canopy area and a stated pack density, not a guessed box")
    d, s0, m_pack, v_pack = canopy_pack()
    rec = [it for it in items if it["name"].startswith("recovery")][0]
    v_box = rec["size"][0] * rec["size"][1] * rec["size"][2]
    print(f"    {'canopy dia from layer 2 at 6 m/s descent':<46}{d:8.2f} m")
    print(f"    {'canopy fabric area':<46}{s0:8.2f} m^2")
    print(f"    {'fabric ' + format(FABRIC_AREAL,'.3f') + ' kg/m^2 + lines':<46}"
          f"{m_pack:8.2f} kg pack mass")
    print(f"    {'pack volume at ' + format(PACK_DENSITY,'.0f') + ' kg/m^3':<46}"
          f"{v_pack*1000:8.2f} L")
    print(f"    {'recovery bay box':<46}{v_box*1000:8.2f} L"
          f"   canopy takes {v_pack/v_box:.0%}")
    print(f"    {'left for mortar, bag, airbag, inflator':<46}"
          f"{(v_box-v_pack)*1000:8.2f} L")
    print(f"    {'THE CANOPY FITS' if v_pack < v_box else 'THE CANOPY DOES NOT FIT'}"
          f" — and that is all it says. The AIRBAG is not sized in any")
    print("    layer (layer 2 gives a 184 mm stroke requirement and stops), so the")
    print("    remaining volume is unallocated, not spare.")
    return items, fails, clashes, vu


# ───────────────────────────── 4b. does the placed arrangement reproduce layer 1?
X_ENGINE_SLENDER = L_NOSE_BAY * _G_REQ ** (1 / P_NOSE) + ENGINE_L / 2


class _layer1_masses:
    """Substitute a modified mass list / store arms into layer 1 and let LAYER 2's
    own _cg_envelope() and neutral_point() work on them. Restored on exit."""

    def __init__(self, items=None, arms=None):
        self.new = (items, arms)

    def __enter__(self):
        self.old = (pd.MASS_ITEMS, pd.STORE_ARMS)
        if self.new[0] is not None:
            pd.MASS_ITEMS = self.new[0]
        if self.new[1] is not None:
            pd.STORE_ARMS = self.new[1]
        return self

    def __exit__(self, *exc):
        pd.MASS_ITEMS, pd.STORE_ARMS = self.old
        return False


def _mass_items_with(name_to_arm):
    return [(n, m, name_to_arm.get(n, a), note) for n, m, a, note in pd.MASS_ITEMS]


def cg_report(items):
    print()
    print("=" * 88)
    print("4b. THE PLACED ARRANGEMENT AGAINST LAYER 1's CG AND LAYER 2's MARGIN")
    print("=" * 88)
    equip = [it for it in items if it["kind"] in ("equipment", "store")]
    m, cx, cy, cz = cg_of(equip)
    cg_mac = (cx - pd.X_MAC_LE) / pd.MAC
    m1 = sum(mm for _, mm, _, _ in pd.MASS_ITEMS) + pd.STORE_MASS_TOTAL
    x1 = (sum(mm * aa for _, mm, aa, _ in pd.MASS_ITEMS)
          + pd.STORE_MASS * sum(pd.STORE_ARMS)) / m1
    print(f"  {'mass of the placed arrangement':<44}{m:8.2f} kg"
          f"   (layer 1 MTOW {m1:.2f} kg)")
    print(f"  {'x CG of the placed arrangement':<44}{cx:8.4f} m"
          f"   (layer 1 {x1:.4f} m, delta {(cx-x1)*1000:+.1f} mm)")
    print(f"  {'  as a fraction of MAC':<44}{cg_mac:8.1%}")
    print(f"  {'y CG (lateral) — symmetry check':<44}{cy*1000:8.2f} mm")
    print(f"  {'z CG above the fuselage reference line':<44}{cz*1000:8.1f} mm")
    print("  No layer above has a z datum, so the vertical CG has never been computed.")
    print(f"  It matters twice: the catapult shoe is {abs(cz - (-B_MAX)):.3f} m below the CG,")
    print("  so rail thrust makes a nose-down couple, and the high wing's rolling moment")
    print("  arm in sideslip is measured from it.")
    if abs(cx - x1) < 1e-9:
        print("  The x CG reproduces layer 1 EXACTLY, because every equipment item was")
        print("  placed at layer 1's own arm and every one of them fitted there. That is")
        print("  the result to want from this check, and it is not automatic — the engine")
        print("  only fits because the nose was shortened to suit it.")
    else:
        print("  The x CG DOES NOT reproduce layer 1. These items could not be placed at")
        print("  layer 1's arm in this loft and the packer moved them the least it could:")
        moved = [it for it in equip if it["kind"] == "equipment"
                 and abs(it["x"] - it.get("x0", it["x"])) > 1e-9]
        for it in sorted(moved, key=lambda i: -abs(i["mass"] * (i["x"] - i["x0"]))):
            print(f"    {it['name']:<26}{it['mass']:6.2f} kg  arm {it['x0']:.3f} ->"
                  f" {it['x']:.3f} m   ({(it['x']-it['x0'])*1000:+.0f} mm,"
                  f" {it['mass']*(it['x']-it['x0']):+.3f} kg.m)")
        print(f"  Net CG shift {(cx-x1)*1000:+.1f} mm = {(cx-x1)/pd.MAC:+.2%} MAC. Layer 1's")
        print(f"  published CG is {(x1-pd.X_MAC_LE)/pd.MAC:.1%} MAC; the arrangement that")
        print(f"  actually fits sits at {cg_mac:.1%} MAC.")
        print("  The recovery pack is the interesting one: at layer 1's 1.320 m arm the")
        print("  tailcone has already begun to close, and a 260 mm box does not fit in it.")
    if abs(cy) > 1e-4:
        roll = m * pd.G0 * cy
        print(f"  LATERAL: the arrangement is {abs(cy)*1000:.1f} mm off centreline"
              f" ({'port' if cy < 0 else 'stbd'}),")
        print(f"  a standing rolling moment of {abs(roll):.2f} N.m that has to be trimmed"
              f" out or")
        print(f"  ballasted; {abs(roll)/(pd.G0*pd.B_SPAN/2):.3f} kg at the opposite tip"
              f" nulls it. Swapping two equipment boxes")
        print("  is cheaper than carrying it, and this is the check that finds it.")

    x_np = sd.neutral_point()[0]
    print()
    print("  STATIC MARGIN — layer 2's neutral point, this file's arms")
    print(f"  neutral point (layer 2, unchanged geometry)   {x_np:.1%} MAC")
    print(f"  {'case':<46}{'CG fwd':>9}{'CG aft':>9}{'SM min':>9}  verdict")
    cases = [("as published (layer 1 arms)", {}, list(pd.STORE_ARMS))]
    cases.append((f"engine aft {X_ENGINE_SLENDER-_mass_arm:+.3f} m for a slender nose",
                  {"engine + ignition": X_ENGINE_SLENDER,
                   "engine installation": X_ENGINE_SLENDER + 0.04}, list(pd.STORE_ARMS)))
    opened = [min(pd.STORE_ARMS) - pd.BAY_GAP_L / 2] * 2 + \
             [max(pd.STORE_ARMS) + pd.BAY_GAP_L / 2] * 2
    cases.append((f"store rows opened to BAY_GAP_L = {pd.BAY_GAP_L*1000:.0f} mm", {}, opened))
    cases.append(("both changes together",
                  {"engine + ignition": X_ENGINE_SLENDER,
                   "engine installation": X_ENGINE_SLENDER + 0.04}, opened))
    base_sm = None
    for label, moves, arms in cases:
        with _layer1_masses(_mass_items_with(moves) if moves else None, arms):
            fwd, aft = sd._cg_envelope()
        sm = x_np - aft
        if base_sm is None:
            base_sm = sm
        verdict = ("OK" if 0.05 <= sm <= 0.35 else
                   "TOO STIFF" if sm > 0.35 else
                   "TOO LOOSE" if sm > 0 else "UNSTABLE")
        print(f"  {label:<46}{fwd:9.1%}{aft:9.1%}{sm:9.1%}  {verdict}")
    print("  Both fixes drive the CG AFT and eat static margin. Neither is optional if")
    print("  the aircraft is to have a slender nose and a bay with a gap in it, so the")
    print("  tail volume that layer 2 already cut from 0.55 to 0.38 has to be revisited")
    print("  the moment either is adopted. That is a layer-1/2 loop this file re-opens.")

    print()
    print("  FUSELAGE VOLUME IN LAYER 2's YAW DERIVATIVE")
    v_loft = loft_geometry()["vol_mesh"]
    v_sd = pd.L_FUSE * pd.W_FUSE * pd.H_FUSE * 0.62
    print(f"    layer 2 assumes body volume {v_sd*1000:.1f} L"
          f" (L x W x H x 0.62 of the box)")
    print(f"    the loft encloses           {v_loft*1000:.1f} L"
          f"   ({v_loft/v_sd-1:+.1%})")
    l_equiv = v_loft / (pd.W_FUSE * pd.H_FUSE * 0.62)
    base = _capture(sd.stability_report)
    with _layer1_geometry(pd.SWET_FUSE, pd.D_FUSE_EQ, l_equiv):
        alt = _capture(sd.stability_report)

    def _cn(txt):
        for line in txt.splitlines():
            if "Cn_beta" in line and "TOTAL" in line:
                return float(line.split("TOTAL")[1].split()[0])
        return float("nan")
    cb, ca = _cn(base), _cn(alt)
    print(f"    Cn_beta from layer 2's own code:  {cb:+.4f} -> {ca:+.4f} /rad"
          f"   ({(ca-cb)/abs(cb):+.2%})")
    print("    The body is destabilising in yaw and layer 2 sized the fin against a box")
    print("    volume. The loft is smaller, so the fin has a little more margin than")
    print("    published — the sign is favourable and the size is not worth a change.")
    return cx, cy, cz, x_np


# ─────────────────────────────────────────── 5. the station table and the files
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
WATERLINES = [-0.150, -0.100, -0.050, 0.000, 0.050, 0.100, 0.150]
BUTTOCKS = [0.000, 0.050, 0.100, 0.150, 0.200]
TABLE_PITCH = 0.100                # m between printed stations — a shop pitch


def half_breadth_at(x, z):
    """Half-breadth of the loft at station x and waterline z. 0 if outside."""
    a, b, n, zc = station_ext(x)
    if a <= 0 or b <= 0:
        return 0.0
    u = abs((z - zc) / b) ** n
    if u >= 1.0:
        return 0.0
    return a * (1.0 - u) ** (1.0 / n)


def heights_at(x, y):
    """Upper and lower z of the loft at station x and buttock line y."""
    a, b, n, zc = station_ext(x)
    if a <= 0 or b <= 0:
        return None
    u = abs(y / a) ** n
    if u >= 1.0:
        return None
    d = b * (1.0 - u) ** (1.0 / n)
    return zc + d, zc - d


def table_stations():
    xs = [i * TABLE_PITCH for i in range(int(pd.L_FUSE / TABLE_PITCH) + 1)]
    if abs(xs[-1] - pd.L_FUSE) > 1e-9:
        xs.append(pd.L_FUSE)
    xs += [pd.L_FUSE + 0.1 * k for k in range(1, int((X_TAIL_END - pd.L_FUSE) / 0.1) + 1)]
    return xs


def offset_table_text():
    """The table a shop or a CAD operator types in. mm throughout."""
    L = []
    L.append("FISCHER 26-M — FUSELAGE STATION OFFSET TABLE")
    L.append("=" * 78)
    L.append("Generated by fischer26m_loft.py. All dimensions in MILLIMETRES.")
    L.append("Datum: x = 0 at the nose tip, positive aft (layer 1's mass datum).")
    L.append("       y = 0 on the plane of symmetry, positive starboard.")
    L.append("       z = 0 on the fuselage reference line, positive up.")
    L.append("Sections are superellipses |y/a|^n + |(z-zc)/b|^n = 1.")
    L.append("")
    L.append("SECTION PARAMETERS")
    L.append(f"{'STA':>7}{'a half-br':>11}{'b half-ht':>11}{'n':>8}{'zc':>9}"
             f"{'area cm2':>11}{'perim mm':>10}")
    for x in table_stations():
        a, b, n, zc = station_ext(x)
        L.append(f"{x*1000:7.0f}{a*1000:11.1f}{b*1000:11.1f}{n:8.3f}{zc*1000:9.1f}"
                 f"{superellipse_area(a, b, n)*1e4:11.1f}"
                 f"{superellipse_perimeter(a, b, n)*1000:10.1f}")
    L.append("")
    L.append("HALF-BREADTHS AT WATERLINES (y for a given z; 0 = outside the section)")
    L.append(f"{'STA':>7}" + "".join(f"{'WL' + format(w*1000, '+.0f'):>9}"
                                     for w in WATERLINES))
    for x in table_stations():
        L.append(f"{x*1000:7.0f}" + "".join(f"{half_breadth_at(x, w)*1000:9.1f}"
                                            for w in WATERLINES))
    L.append("")
    L.append("HEIGHTS AT BUTTOCK LINES (upper / lower z for a given y)")
    L.append(f"{'STA':>7}" + "".join(f"{'BL' + format(b_*1000, '.0f'):>17}"
                                     for b_ in BUTTOCKS))
    for x in table_stations():
        row = f"{x*1000:7.0f}"
        for b_ in BUTTOCKS:
            h = heights_at(x, b_)
            row += "        -  /  -   " if h is None else f"{h[0]*1000:8.1f} /{h[1]*1000:8.1f}"
        L.append(row)
    L.append("")
    L.append("WING RIB SCHEDULE (NACA 4415, thickness normal to the camber line)")
    rows, root = rib_table()
    L.append(f"{'RIB':>5}{'y':>9}{'chord':>9}{'twist deg':>11}{'dihedral z':>12}"
             f"{'LE x':>9}{'spar x/c':>10}{'cutout w':>10}{'cutout h':>10}")
    for i, r in enumerate(rows):
        L.append(f"{i:5d}{r['y']*1000:9.1f}{r['c']*1000:9.1f}{r['twist']:11.2f}"
                 f"{r['z']*1000:12.1f}{wing_le_x(r['y'])*1000:9.1f}"
                 f"{pd.XC_MAX_T:10.3f}{r['box_w']*1000:10.1f}{r['box_h']*1000:10.1f}")
    L.append("")
    L.append("NACA 4415 ORDINATES, PER UNIT CHORD (x, y), TE -> upper -> LE -> lower -> TE")
    for (xx, yy) in airfoil_points(61):
        L.append(f"{xx:12.6f}{yy:12.6f}")
    return "\n".join(L) + "\n"


def station_table_report():
    print()
    print("=" * 88)
    print("5. STATION OFFSET TABLE — the numbers a shop types in")
    print("=" * 88)
    print(f"  stations every {TABLE_PITCH*1000:.0f} mm; all dimensions in mm;"
          f" the full table, the rib")
    print("  schedule and the airfoil ordinates also go to out/26m_station_offsets.txt")
    print()
    print(f"  {'STA':>6}{'a':>8}{'b':>8}{'n':>7}{'zc':>7}" +
          "".join(f"{'WL' + format(w*1000, '+.0f'):>8}" for w in WATERLINES))
    for x in table_stations():
        a, b, n, zc = station_ext(x)
        print(f"  {x*1000:6.0f}{a*1000:8.1f}{b*1000:8.1f}{n:7.2f}{zc*1000:7.1f}" +
              "".join(f"{half_breadth_at(x, w)*1000:8.1f}" for w in WATERLINES))
    print("  a, b = half-breadth and half-height; n = superellipse exponent;")
    print("  zc = height of the section centre above the fuselage reference line;")
    print("  WL+/-nnn = half-breadth at that waterline, 0.0 = the waterline misses the")
    print("  section entirely.")


# ─────────────────────────────────────────────────────── 5b. drawing primitives
SVG_SCALE = 300.0         # px per metre on the general arrangement
STROKE = 'fill="none" stroke="#111" stroke-width="1.2"'
THIN = 'fill="none" stroke="#111" stroke-width="0.6"'
DASH = 'fill="none" stroke="#111" stroke-width="0.6" stroke-dasharray="9,4,2,4"'
DIMS = 'fill="none" stroke="#b00" stroke-width="0.7"'


def _poly(pts, style=STROKE, close=False):
    d = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    tag = "polygon" if close else "polyline"
    return f'  <{tag} points="{d}" {style}/>'


def _line(x1, y1, x2, y2, style=THIN):
    return f'  <line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" {style}/>'


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _txt(x, y, t, size=11, anchor="start", col="#111"):
    t = _esc(t)
    return (f'  <text x="{x:.2f}" y="{y:.2f}" font-family="monospace" '
            f'font-size="{size}" fill="{col}" text-anchor="{anchor}">{t}</text>')


def _dim(x1, y1, x2, y2, label, off=0.0):
    """A red dimension line with ticks and a label at its midpoint."""
    o = []
    o.append(_line(x1, y1 + off, x2, y2 + off, DIMS))
    o.append(_line(x1, y1 + off - 4, x1, y1 + off + 4, DIMS))
    o.append(_line(x2, y2 + off - 4, x2, y2 + off + 4, DIMS))
    o.append(_txt((x1 + x2) / 2, y1 + off - 4, label, 10, "middle", "#b00"))
    return o


def _wing_planform_pts(sign=1.0):
    pts = []
    ys = [i * (pd.B_SPAN / 2) / 40 for i in range(41)]
    for y in ys:
        pts.append((wing_le_x(y), sign * y))
    for y in reversed(ys):
        pts.append((wing_le_x(y) + wing_chord(y), sign * y))
    return pts


def _tail_planform(span, chord, x_qc, sign=1.0):
    xle = x_qc - 0.25 * chord
    return [(xle, 0.0), (xle, sign * span / 2), (xle + chord, sign * span / 2),
            (xle + chord, 0.0)]


def write_ga_svg(path):
    """Multi-view general arrangement: plan, side, front, to scale, dimensioned."""
    s = SVG_SCALE
    W, H = 1180, 1500
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         '  <rect x="0" y="0" width="%d" height="%d" fill="#fbfaf7"/>' % (W, H)]
    xs = [X_TAIL_END * i / 200 for i in range(201)]

    # ---- SIDE VIEW (x right, z up) --------------------------------------------
    ox, oy = 90.0, 250.0
    def SX(x): return ox + x * s
    def SZ(z): return oy - z * s
    crown = [(SX(x), SZ(station_ext(x)[3] + station_ext(x)[1])) for x in xs]
    keel = [(SX(x), SZ(station_ext(x)[3] - station_ext(x)[1])) for x in xs]
    o.append(_poly(crown))
    o.append(_poly(keel))
    o.append(_line(SX(0), SZ(0), SX(X_TAIL_END), SZ(0), DASH))       # FRL
    # wing root chord, side
    up = [(SX(wing_point(0.0, i / 60, "u")[0]), SZ(wing_point(0.0, i / 60, "u")[2]))
          for i in range(61)]
    lo = [(SX(wing_point(0.0, i / 60, "l")[0]), SZ(wing_point(0.0, i / 60, "l")[2]))
          for i in range(61)]
    o.append(_poly(up + list(reversed(lo)), STROKE, True))
    # tails, side
    z_b = Z_UPSWEEP
    o.append(_poly([(SX(X_TAIL_QC - 0.25 * C_VT), SZ(z_b)),
                    (SX(X_TAIL_QC - 0.25 * C_VT + 0.35 * C_VT), SZ(z_b + B_VT)),
                    (SX(X_TAIL_QC + 0.75 * C_VT), SZ(z_b + B_VT)),
                    (SX(X_TAIL_QC + 0.75 * C_VT), SZ(z_b))], STROKE, True))
    o.append(_line(SX(X_TAIL_QC - 0.25 * C_HT), SZ(z_b),
                   SX(X_TAIL_QC + 0.75 * C_HT), SZ(z_b), STROKE))
    # stores, side
    for i, arm in enumerate(pd.STORE_ARMS[:2]):
        z0 = -B_MAX + pd.RECESS_DEPTH
        o.append(_poly([(SX(arm - pd.STORE_L / 2), SZ(z0)),
                        (SX(arm + pd.STORE_L / 2), SZ(z0)),
                        (SX(arm + pd.STORE_L / 2), SZ(z0 - pd.STORE_H)),
                        (SX(arm - pd.STORE_L / 2), SZ(z0 - pd.STORE_H))], THIN, True))
    o.append(_txt(ox, oy - 200, "SIDE ELEVATION", 13))
    o += _dim(SX(0), SZ(0) + 130, SX(X_TAIL_END), SZ(0) + 130,
              f"OVERALL LENGTH {X_TAIL_END*1000:.0f} mm")
    o += _dim(SX(0), SZ(0) + 108, SX(pd.L_FUSE), SZ(0) + 108,
              f"FUSELAGE {pd.L_FUSE*1000:.0f}")
    # CG range and MAC on the side view
    with _layer1_masses():
        cgf, cga = sd.CG_FWD, sd.CG_AFT
    xf = pd.X_MAC_LE + cgf * pd.MAC
    xa = pd.X_MAC_LE + cga * pd.MAC
    o.append(_line(SX(xf), SZ(0.30), SX(xf), SZ(-0.30), DIMS))
    o.append(_line(SX(xa), SZ(0.30), SX(xa), SZ(-0.30), DIMS))
    o += _dim(SX(xf), SZ(0.30) - 12, SX(xa), SZ(0.30) - 12,
              f"CG RANGE {cgf:.1%}-{cga:.1%} MAC")
    o.append(_line(SX(0), SZ(0.34), SX(0), SZ(-0.34), DASH))
    o.append(_txt(SX(0), SZ(0.34) - 6, "DATUM STA 0", 10, "middle", "#b00"))

    # ---- PLAN VIEW (x right, y up) --------------------------------------------
    oy2 = 900.0
    def PY(y): return oy2 - y * s
    o.append(_poly([(SX(x), PY(station_ext(x)[0])) for x in xs]))
    o.append(_poly([(SX(x), PY(-station_ext(x)[0])) for x in xs]))
    for sgn in (1.0, -1.0):
        o.append(_poly([(SX(x), PY(y)) for x, y in _wing_planform_pts(sgn)], STROKE, True))
        o.append(_poly([(SX(x), PY(y)) for x, y in
                        _tail_planform(B_HT, C_HT, X_TAIL_QC, sgn)], STROKE, True))
    o.append(_line(SX(0), PY(0), SX(X_TAIL_END), PY(0), DASH))
    # bays in plan
    for i, arm in enumerate(pd.STORE_ARMS, 1):
        y = Y_STORE if i % 2 else -Y_STORE
        o.append(_poly([(SX(arm - RECESS_L / 2), PY(y - RECESS_W / 2)),
                        (SX(arm + RECESS_L / 2), PY(y - RECESS_W / 2)),
                        (SX(arm + RECESS_L / 2), PY(y + RECESS_W / 2)),
                        (SX(arm - RECESS_L / 2), PY(y + RECESS_W / 2))], THIN, True))
    # MAC
    o.append(_line(SX(pd.X_MAC_LE), PY(pd.Y_MAC), SX(pd.X_MAC_LE + pd.MAC),
                   PY(pd.Y_MAC), DIMS))
    o.append(_txt(SX(pd.X_MAC_LE), PY(pd.Y_MAC) - 5,
                  f"MAC {pd.MAC*1000:.0f} at y={pd.Y_MAC*1000:.0f}", 10, "start", "#b00"))
    o.append(_txt(ox, oy2 - 420, "PLAN", 13))
    o += _dim(SX(0), PY(pd.B_SPAN / 2) - 30, SX(0) + pd.B_SPAN * 0, PY(pd.B_SPAN / 2) - 30,
              "")
    o.append(_line(SX(0.05), PY(-pd.B_SPAN / 2), SX(0.05), PY(pd.B_SPAN / 2), DIMS))
    o.append(_txt(SX(0.05) - 6, oy2, f"SPAN {pd.B_SPAN*1000:.0f} mm", 10, "end", "#b00"))

    # ---- FRONT VIEW (y right, z up) -------------------------------------------
    ox3, oy3 = 830.0, 250.0
    def FY(y): return ox3 + y * s
    def FZ(z): return oy3 - z * s
    x_mid = 0.5 * (X_BAY_FWD + X_BAY_AFT)
    a, b, n, zc = station_ext(x_mid)
    ring = [superellipse_point(a, b, n, zc, 2 * math.pi * i / 160) for i in range(161)]
    o.append(_poly([(FY(y), FZ(z)) for y, z in ring], STROKE, True))
    dih = math.tan(math.radians(pd.DIHEDRAL))
    o.append(_line(FY(0), FZ(Z_WING_ROOT), FY(pd.B_SPAN / 2),
                   FZ(Z_WING_ROOT + dih * pd.B_SPAN / 2), STROKE))
    o.append(_line(FY(0), FZ(Z_WING_ROOT), FY(-pd.B_SPAN / 2),
                   FZ(Z_WING_ROOT + dih * pd.B_SPAN / 2), STROKE))
    o.append(_line(FY(0), FZ(Z_UPSWEEP), FY(0), FZ(Z_UPSWEEP + B_VT), STROKE))
    for sgn in (1, -1):
        o.append(_line(FY(0), FZ(Z_UPSWEEP), FY(sgn * B_HT / 2), FZ(Z_UPSWEEP), STROKE))
    for i, arm in enumerate(pd.STORE_ARMS[:2], 1):
        y = Y_STORE if i % 2 else -Y_STORE
        z0 = -B_MAX + pd.RECESS_DEPTH
        o.append(_poly([(FY(y - pd.STORE_W / 2), FZ(z0)), (FY(y + pd.STORE_W / 2), FZ(z0)),
                        (FY(y + pd.STORE_W / 2), FZ(z0 - pd.STORE_H)),
                        (FY(y - pd.STORE_W / 2), FZ(z0 - pd.STORE_H))], THIN, True))
    o.append(_txt(ox3 - 130, oy3 - 200, "FRONT (section at the bay)", 13))
    o += _dim(FY(-a), FZ(-b) + 40, FY(a), FZ(-b) + 40, f"{pd.W_FUSE*1000:.0f} mm")
    o.append(_line(FY(a) + 25, FZ(b), FY(a) + 25, FZ(-b), DIMS))
    o.append(_txt(FY(a) + 30, oy3, f"{pd.H_FUSE*1000:.0f}", 10, "start", "#b00"))

    # ---- title block ----------------------------------------------------------
    ty = 1180
    o.append(_line(60, ty - 20, W - 60, ty - 20, THIN))
    for k, line in enumerate([
            "FISCHER 26-M  —  GENERAL ARRANGEMENT",
            f"scale 1:{1000/SVG_SCALE:.2f} at 300 px/m   |   datum: nose tip, x aft,"
            f" y stbd, z up from the fuselage reference line",
            f"span {pd.B_SPAN*1000:.0f}   overall length {X_TAIL_END*1000:.0f}"
            f"   fuselage {pd.L_FUSE*1000:.0f} x {pd.W_FUSE*1000:.0f} x"
            f" {pd.H_FUSE*1000:.0f}   MAC {pd.MAC*1000:.0f} mm",
            f"NACA 4415, taper {pd.TAPER}, washout {pd.TWIST:.1f} deg, dihedral"
            f" {pd.DIHEDRAL:.1f} deg, incidence {pd.INCIDENCE:.1f} deg",
            f"MTOW {MTOW:.2f} kg   CG {sd.CG_FWD:.1%}-{sd.CG_AFT:.1%} MAC"
            f"   4 x {pd.STORE_MASS:.1f} kg semi-recessed stores",
            "GENERATED BY fischer26m_loft.py — NOT A RELEASED DRAWING."
            " No GD&T, no tolerances, no material callout."]):
        o.append(_txt(60, ty + 16 * k, line, 12 if k == 0 else 10))
    o.append("</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(o) + "\n")
    return path


def write_inboard_svg(path, items):
    """Side view with every placed item drawn in place and labelled, plus a
    transverse section through the store bay."""
    s = SVG_SCALE * 1.35
    W, H = 1240, 1080
    ox, oy = 90.0, 300.0
    def SX(x): return ox + x * s
    def SZ(z): return oy - z * s
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         '  <rect x="0" y="0" width="%d" height="%d" fill="#fbfaf7"/>' % (W, H)]
    xs = [X_TAIL_END * i / 240 for i in range(241)]
    o.append(_poly([(SX(x), SZ(station_ext(x)[3] + station_ext(x)[1])) for x in xs]))
    o.append(_poly([(SX(x), SZ(station_ext(x)[3] - station_ext(x)[1])) for x in xs]))
    o.append(_line(SX(0), SZ(0), SX(X_TAIL_END), SZ(0), DASH))
    # inner mould line
    o.append(_poly([(SX(x), SZ(station_ext(x)[3] + station_ext(x)[1] - T_SHELL))
                    for x in xs if station_ext(x)[1] > T_SHELL], THIN))
    o.append(_poly([(SX(x), SZ(station_ext(x)[3] - station_ext(x)[1] + T_SHELL))
                    for x in xs if station_ext(x)[1] > T_SHELL], THIN))
    # frame stations every 200 mm
    for k in range(1, int(pd.L_FUSE / 0.2) + 1):
        x = k * 0.2
        a, b, n, zc = station_ext(x)
        o.append(_line(SX(x), SZ(zc + b), SX(x), SZ(zc - b), THIN))
        o.append(_txt(SX(x), SZ(0) + 245, f"{x*1000:.0f}", 8, "middle", "#777"))
    lab = 0
    for it in items:
        if it["name"] in ("fuselage structure",):
            continue
        (x0, x1), (y0, y1), (z0, z1) = box_extents(it)
        col = ("#b00" if it["kind"] == "store" else
               "#06c" if it["kind"] == "recess" else "#111")
        st = f'fill="none" stroke="{col}" stroke-width="1.0"'
        o.append(_poly([(SX(x0), SZ(z0)), (SX(x1), SZ(z0)), (SX(x1), SZ(z1)),
                        (SX(x0), SZ(z1))], st, True))
        lab += 1
        lx, ly = SX(x1) + 6, SZ(0.5 * (z0 + z1))
        yy = 470 + 15 * lab
        o.append(_line(SX(0.5 * (x0 + x1)), SZ(0.5 * (z0 + z1)), 940, yy, THIN))
        o.append(_txt(946, yy + 3,
                      f"{lab:2d}  {it['name']}  {it['mass']:.2f} kg", 9))
        o.append(_txt(SX(0.5 * (x0 + x1)), SZ(0.5 * (z0 + z1)) + 3, str(lab), 9,
                      "middle", col))
    o.append(_txt(ox, 120, "INBOARD PROFILE — items at their placed (x, z)", 13))
    o.append(_txt(ox, 138,
                  "thin outline = inner mould line (skin + smeared frames);"
                  " ticks = frame stations at 200 mm", 9))

    # ---- transverse section through the forward bay ---------------------------
    ox2, oy2 = 300.0, 830.0
    s2 = SVG_SCALE * 1.8
    def FY(y): return ox2 + y * s2
    def FZ(z): return oy2 - z * s2
    x_sec = min(pd.STORE_ARMS)
    a, b, n, zc = station_ext(x_sec)
    o.append(_poly([(FY(y), FZ(z)) for y, z in
                    [superellipse_point(a, b, n, zc, 2 * math.pi * i / 200)
                     for i in range(201)]], STROKE, True))
    o.append(_poly([(FY(y), FZ(z)) for y, z in
                    [superellipse_point(a - T_SHELL, b - T_SHELL, n, zc,
                                        2 * math.pi * i / 200) for i in range(201)]],
                   THIN, True))
    for it in items:
        (x0, x1), (y0, y1), (z0, z1) = box_extents(it)
        if not (x0 <= x_sec <= x1) or it["name"] == "fuselage structure":
            continue
        col = ("#b00" if it["kind"] == "store" else
               "#06c" if it["kind"] == "recess" else "#111")
        o.append(_poly([(FY(y0), FZ(z0)), (FY(y1), FZ(z0)), (FY(y1), FZ(z1)),
                        (FY(y0), FZ(z1))], f'fill="none" stroke="{col}"'
                       f' stroke-width="1.0"', True))
    o.append(_line(FY(0), FZ(b + 0.03), FY(0), FZ(-b - 0.03), DASH))
    o.append(_txt(ox2 - 190, oy2 - 340,
                  f"SECTION AT STA {x_sec*1000:.0f} — forward store bay", 12))
    bb = bay_breadth_check()
    for k, line in enumerate([
            f"half-breadth offered at the recess roof  {bb['avail']*1000:6.1f} mm",
            f"half-breadth two stores + keel need      {bb['need']*1000:6.1f} mm",
            f"SHORT BY                                 {bb['short']*1000:6.1f} mm a side",
            f"lateral clearance in layer 1's stack      {(pd.W_FUSE-(2*pd.STORE_W+pd.KEEL_W+2*pd.SKIN_T))*1000:6.1f} mm"]):
        o.append(_txt(650, oy2 - 60 + 16 * k, line, 10, "start",
                      "#b00" if k == 2 else "#111"))
    o.append(_txt(60, H - 40, "GENERATED BY fischer26m_loft.py — layout estimates at"
                  " PDR fidelity, not measured hardware envelopes.", 10))
    o.append("</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(o) + "\n")
    return path


# ─────────────────────────────────────────────────────────── 5c. the CAD files
def _surface_of_revolutionish(stations, nring):
    verts, rings = [], []
    for x in stations:
        a, b, n, zc = station_ext(x)
        ring = []
        for j in range(nring):
            t = 2 * math.pi * j / nring
            y, z = superellipse_point(a, b, n, zc, t)
            ring.append(len(verts))
            verts.append((x, y, z))
        rings.append(ring)
    return verts, rings


def _wing_mesh(y0, y1, nspan, nchord, base=0):
    """Closed airfoil contours lofted between two semi-span stations."""
    verts, rings = [], []
    for i in range(nspan + 1):
        y = y0 + (y1 - y0) * i / nspan
        ring = []
        for k in range(nchord):
            # one closed contour per station: LE -> TE on the upper surface, then
            # TE -> LE on the lower, cosine-spaced in both halves
            surf = "u" if k <= nchord // 2 else "l"
            frac = (2.0 * k / nchord if k <= nchord // 2 else 2.0 - 2.0 * k / nchord)
            xc = 0.5 * (1 - math.cos(math.pi * frac))
            ring.append(len(verts) + base)
            verts.append(wing_point(y, min(max(xc, 0.0), 1.0), surf))
        rings.append(ring)
    return verts, rings


def _tail_mesh(span, chord, x_qc, tc, vertical, base=0):
    verts, rings = [], []
    xle = x_qc - 0.25 * chord
    z_b = Z_UPSWEEP
    n_sp, n_ch = 6, 48
    for i in range(n_sp + 1):
        u = (i / n_sp)
        ring = []
        for k in range(n_ch):
            frac = (2.0 * k / n_ch if k <= n_ch // 2 else 2.0 - 2.0 * k / n_ch)
            xc = 0.5 * (1 - math.cos(math.pi * frac))
            t = naca4_thickness(min(max(xc, 0.0), 1.0), tc) * chord
            t = t if k <= n_ch // 2 else -t
            if vertical:
                v = (xle + xc * chord, t, z_b + u * span)
            else:
                v = (xle + xc * chord, -span / 2 + u * span, z_b + t)
            ring.append(len(verts) + base)
            verts.append(v)
        rings.append(ring)
    return verts, rings


def _quad_faces(rings, closed_ring=True):
    f = []
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        m = len(r0)
        rng = range(m) if closed_ring else range(m - 1)
        for j in rng:
            k = (j + 1) % m
            f.append((r0[j], r1[j], r1[k], r0[k]))
    return f


def write_obj(path):
    """Wavefront OBJ: lofted fuselage + boom, both wings, HT and VT. Metres."""
    lines = ["# Fischer 26-M — lofted surfaces, generated by fischer26m_loft.py",
             "# units: metres. x aft from the nose tip, y starboard, z up from the",
             "# fuselage reference line. Wing is NACA 4415 with the thickness applied",
             "# normal to the camber line, real taper, washout and dihedral.",
             f"# fuselage stations {NSTA} + boom {X_BOOM_STATIONS}, {NRING} points/ring"]
    V, F, groups = [], [], []

    def add(verts, faces, name):
        base = len(V)
        V.extend(verts)
        start = len(F)
        for f in faces:
            F.append(tuple(i + base for i in f))
        groups.append((name, start, len(F)))

    fv, frings = _surface_of_revolutionish(body_stations(), NRING)
    ff = _quad_faces(frings)
    centre = len(fv)
    cx, ca, cb, cn, czc = body_stations()[-1], *station_ext(body_stations()[-1])
    fv.append((cx, 0.0, czc))
    for j in range(NRING):
        k = (j + 1) % NRING
        ff.append((frings[-1][k], frings[-1][j], centre))
    add(fv, ff, "fuselage")
    for sgn, nm in ((1.0, "wing_stbd"), (-1.0, "wing_port")):
        wv, wr = _wing_mesh(0.0, sgn * pd.B_SPAN / 2, 24, 80)
        add(wv, _quad_faces(wr), nm)
    tv, tr = _tail_mesh(B_HT, C_HT, X_TAIL_QC, pd.TC_TAIL, False)
    add(tv, _quad_faces(tr), "horizontal_tail")
    vv, vr = _tail_mesh(B_VT, C_VT, X_TAIL_QC, pd.TC_TAIL, True)
    add(vv, _quad_faces(vr), "vertical_tail")

    for x, y, z in V:
        lines.append(f"v {x:.6f} {y:.6f} {z:.6f}")
    for name, a, b in groups:
        lines.append(f"g {name}")
        for f in F[a:b]:
            lines.append("f " + " ".join(str(i + 1) for i in f))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path, len(V), len(F)


def _dxf_lines(pts, layer, closed=True):
    out = []
    seq = list(pts) + ([pts[0]] if closed else [])
    for i in range(len(seq) - 1):
        (x1, y1), (x2, y2) = seq[i], seq[i + 1]
        out += ["0", "LINE", "8", layer,
                "10", f"{x1:.4f}", "20", f"{y1:.4f}", "30", "0.0",
                "11", f"{x2:.4f}", "21", f"{y2:.4f}", "31", "0.0"]
    return out


def write_dxf(path):
    """Plain-ASCII DXF of the station sections and the wing ribs, for cutting.
    Units millimetres, laid out flat on one sheet."""
    e = ["0", "SECTION", "2", "ENTITIES"]
    # fuselage frames, laid out in a row
    xstep, ystep, col = 520.0, 420.0, 0
    row = 0
    for k, x in enumerate(table_stations()):
        a, b, n, zc = station_ext(x)
        if a <= 0.001:
            continue
        cx0 = 100 + col * xstep
        cy0 = -100 - row * ystep
        pts = []
        for i in range(181):
            y, z = superellipse_point(a, b, n, 0.0, 2 * math.pi * i / 180)
            pts.append((cx0 + y * 1000, cy0 + z * 1000))
        e += _dxf_lines(pts, "FRAMES")
        e += _dxf_lines([(cx0 - a * 1000, cy0), (cx0 + a * 1000, cy0)], "CENTRELINES",
                        False)
        e += _dxf_lines([(cx0, cy0 - b * 1000), (cx0, cy0 + b * 1000)], "CENTRELINES",
                        False)
        col += 1
        if col == 5:
            col, row = 0, row + 1
    # wing ribs
    rows, root = rib_table()
    ry = -100 - (row + 1) * ystep
    for i, r in enumerate(rows):
        cx0 = 100 + (i % 4) * 800.0
        cy0 = ry - (i // 4) * 260.0
        c = r["c"] * 1000
        pts = [(cx0 + xx * c, cy0 + yy * c) for xx, yy in airfoil_points(121)]
        e += _dxf_lines(pts, "RIBS")
        # spar cutout, centred on the max-thickness station at mid-thickness
        xcm = pd.XC_MAX_T
        yc, _ = naca4_camber(xcm)
        x0 = cx0 + (xcm - 0.5 * r["box_w"] / r["c"]) * c
        x1 = cx0 + (xcm + 0.5 * r["box_w"] / r["c"]) * c
        z0 = cy0 + yc * c - r["box_h"] * 1000 / 2
        z1 = cy0 + yc * c + r["box_h"] * 1000 / 2
        e += _dxf_lines([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], "SPAR_CUTOUT")
    e += ["0", "ENDSEC", "0", "EOF"]
    with open(path, "w", encoding="ascii") as fh:
        fh.write("\n".join(e) + "\n")
    return path


def _wrap(text, width):
    """Greedy word wrap. Four lines of stdlib rather than an import."""
    out, line = [], ""
    for w in text.split():
        if line and len(line) + 1 + len(w) > width:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(line)
    return out


def files_report(items):
    print()
    print("=" * 88)
    print("6. FILES WRITTEN — what each one is and what a shop does with it")
    print("=" * 88)
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    made = []
    p = write_ga_svg(os.path.join(OUT_DIR, "26m_ga_3view.svg"))
    made.append((p, "general arrangement, plan/side/front to scale with the datum, MAC,"
                 " CG range and the major dimensions. Hand-written SVG, no libraries.",
                 "the drawing you hang on the wall and check every other drawing against"))
    p = write_inboard_svg(os.path.join(OUT_DIR, "26m_inboard.svg"), items)
    made.append((p, "inboard profile: every placed item drawn at its (x, z) with a"
                 " numbered key, the inner mould line, frame stations, and a"
                 " transverse section through the forward bay.",
                 "the systems installer's reference and the bay-width argument in one view"))
    p, nv, nf = write_obj(os.path.join(OUT_DIR, "26m_loft.obj"))
    made.append((p, f"Wavefront OBJ, {nv:,} vertices / {nf:,} faces in five named groups"
                 " (fuselage, wing_stbd, wing_port, horizontal_tail, vertical_tail),"
                 " metres, triangulated/quad from the same station data the report"
                 " integrates.",
                 "import into any CAD package as a reference body to build solids on,"
                 " or straight into a mesher for CFD"))
    p = write_dxf(os.path.join(OUT_DIR, "26m_sections.dxf"))
    made.append((p, "plain-ASCII DXF, millimetres: every fuselage frame section on layer"
                 " FRAMES with its centrelines, every wing rib on layer RIBS with its"
                 " spar cutout on layer SPAR_CUTOUT, laid out flat on one sheet.",
                 "send it to the router or the laser as-is; the frames cut from ply or"
                 " foam for the plug, the ribs from the rib stock"))
    txt = offset_table_text()
    p = os.path.join(OUT_DIR, "26m_station_offsets.txt")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)
    made.append((p, f"plain-text offset table, {len(txt.splitlines())} lines: section"
                 " parameters, half-breadths at seven waterlines, heights at five"
                 " buttock lines, the rib schedule and the NACA 4415 ordinates.",
                 "type it into the CAD system, or loft it by hand on the floor"))
    for path, what, use in made:
        print()
        print(f"  {os.path.relpath(path, os.path.dirname(OUT_DIR))}"
              f"   ({os.path.getsize(path):,} bytes)")
        for tag, body in (("IS ", what), ("USE", use)):
            for k, ln in enumerate(_wrap(body, 76)):
                print(f"    {tag if k == 0 else '   '}  {'|' if k else ':'} {ln}")
    print()
    print("  None of these is a released drawing. There is no GD&T on any view, no")
    print("  tolerance is stated anywhere, no material or layup is called out, and the")
    print("  item envelopes are layout estimates. They are the geometry, not the")
    print("  manufacturing definition.")
    return [m[0] for m in made]


# ─────────────────────────────────────────────────────────── upstream findings
def upstream_report():
    print()
    print("=" * 88)
    print("UPSTREAM FINDING — defects in layers 1/2 that this file did not fix")
    print("=" * 88)
    print("  Neither file was modified. Each of these is a number in layer 1 or 2 that")
    print("  this loft contradicts, with the corrected value.")
    print()
    print("  1. fischer26m_pd.py, volume_closure(): the length stack-up budgets")
    print(f"     BAY_GAP_L = {pd.BAY_GAP_L*1000:.0f} mm between the two store rows, but"
          f" STORE_ARMS place the rows")
    print(f"     {(max(pd.STORE_ARMS)-min(pd.STORE_ARMS))*1000:.0f} mm apart with a"
          f" {pd.STORE_L*1000:.0f} mm store — a gap of {TANDEM_GAP*1000:.0f} mm."
          f" The check and the")
    print("     arms describe different aircraft. CORRECTED: the arms must be")
    print(f"     {min(pd.STORE_ARMS)-pd.BAY_GAP_L/2:.4f} / "
          f"{max(pd.STORE_ARMS)+pd.BAY_GAP_L/2:.4f} m, or BAY_GAP_L must be 0.")
    bb = bay_breadth_check()
    print()
    print("  2. fischer26m_pd.py, volume_closure(), fits_width: the width check is a")
    print("     RECTANGLE check on a body that is not a rectangle. At the recess roof")
    print(f"     line the loft offers {bb['avail']*1000:.1f} mm of half-breadth inside the"
          f" skin and the")
    print(f"     store pair needs {bb['need']*1000:.1f} mm. CORRECTED: fits_width is FALSE"
          f" by {bb['short']*1000:.1f} mm a")
    print(f"     side, before any sway-pad clearance. It reports OK because"
          f" {(pd.W_FUSE-(2*pd.STORE_W+pd.KEEL_W+2*pd.SKIN_T))*1000:.0f} mm of")
    print("     margin on a rectangle is being read as margin on a rounded belly.")
    print()
    print("  3. CLOSED. Propulsive efficiency was a bare literal at six sites in layer 1")
    print("     with no constant to import, so this file had to copy it. Layer 1 now")
    print(f"     owns both ends of the band — pd.ETA_PROP = {ETA_PROP:.3f} from `prop`'s")
    print(f"     blade-element result and pd.ETA_PROP_L1 = {ETA_PROP_L1:.3f}, layer 1's own")
    print("     assumption — and this file imports them. Nothing is restated here.")
    print()
    print("  4. fischer26m_pd.py, SWET_FUSE: 2(LW + LH) x 0.82 on the box. The lofted")
    g = loft_geometry()
    print(f"     body of the same L, W, H has {g['swet_body']:.4f} m^2 against"
          f" {pd.SWET_FUSE:.4f} m^2 —")
    print(f"     {abs(g['swet_body']/pd.SWET_FUSE-1):.1%} less, because the box never"
          f" tapers. The 0.82 corner factor is")
    print(f"     also wrong for the section actually drawn: the superellipse perimeter")
    print(f"     ratio is {superellipse_perimeter(A_MAX, B_MAX, N_SECT)/(2*(pd.W_FUSE+pd.H_FUSE)):.4f}.")
    print("     CORRECTED: SWET_FUSE (body only, this loft) ="
          f" {g['swet_body']:.4f} m^2, plus {g['swet_mesh']-g['swet_body']:.4f} m^2")
    print("     of tail boom that layer 1 has no component for at all.")
    print()
    print("  5. fischer26m_pd.py: the tail arm puts the tail quarter-chord at")
    print(f"     X_QC_MAC + L_TAIL = {X_TAIL_QC:.4f} m, which is"
          f" {X_TAIL_QC-pd.L_FUSE:.3f} m AFT of L_FUSE.")
    print("     A tail boom is therefore mandatory and is nowhere in layers 1 or 2 — not")
    print("     in the drag build-up, not in the mass items except inside a combined")
    print("     'tail surfaces + booms' line, and not sized structurally.")
    print(f"     CORRECTED: overall length is {X_TAIL_END:.3f} m, not {pd.L_FUSE:.2f} m.")
    print()
    print("  6. fischer26m_pd.py, performance_report(): the 30 min loiter in the fuel")
    print(f"     budget is charged at a flat {PD_LOITER_KW*1000:,.0f} W"
          f" (f_loiter = 1.30 * 0.5 * ENG_BSFC_PARTIAL),")
    print("     which is a bare literal with no constant to import. It is also")
    print("     OPTIMISTIC: section 3b sweeps shaft power on this loft at both ends of")
    print(f"     layer 1's own propulsion band and, at the re-baselined {MTOW:.2f} kg, the")
    print("     lowest power at any FLYABLE speed — the minimum-power speed is below the")
    print("     stall — is larger than the allowance. CORRECTED: charge the loiter at")
    print("     the stall-limited minimum shaft power printed in 3b, not at 1.30 kW.")


ASSUMPTIONS = [
    ("nose power-law exponent p = %.2f" % P_NOSE,
     "ASSUMED — between the 1/2-power paraboloid and the 3/4-power series. The nose "
     "LENGTH is not assumed: it is solved from the engine that has to fit inside it."),
    ("superellipse exponent n = %.2f in the constant section" % N_SECT,
     "ASSUMED — a shape choice driven by wanting flat bay walls and a flat carry-"
     "through deck out of a mould that still releases. Every area, perimeter, volume "
     "and wetted-area number in this file moves with it."),
    ("tail boom diameter %.0f mm" % (D_BOOM * 1000),
     "ASSUMED — no layer sizes the boom. REQUIREMENT: size it for the tail limit load "
     "from layer 2's V-n case plus the recovery bridle load, and re-loft the tailcone "
     "to whatever it comes out at."),
    ("aft-body upsweep %.0f mm" % (Z_UPSWEEP * 1000),
     "ASSUMED — chosen to keep the keel line clear of a nose-down recovery attitude; "
     "it has no aerodynamic justification here and it costs upsweep drag."),
    ("smeared shell + frame allowance %.0f mm" % (T_SHELL * 1000),
     "ASSUMED — layer 1 gives a 5 mm skin and no frames. A real frame pitch and depth "
     "changes the inner mould line and therefore every containment result."),
    ("item bounding boxes", "LAYOUT ESTIMATES at PDR fidelity, not measured hardware "
     "envelopes, written in whole millimetres because that is the resolution the "
     "estimate has. The clash check proves a credible arrangement exists, not that "
     "this one is buildable. FOUR ROWS ARE NOT ASSUMED and are not in that table as "
     "numbers at all: the engine box is the same ENGINE_L/W/H the nose length is "
     "solved from, and the wing, fuselage and tail boxes come from layer 1's chord, "
     "span, fuselage envelope and tail areas."),
    ("propulsive efficiency and BSFC", "NOT assumed here — both are layer 1's, "
     "imported, and layer 1 publishes each as a BAND with a constant at each end "
     "(pd.ETA_PROP / pd.ETA_PROP_L1 and pd.ENG_BSFC_PARTIAL / pd.ENG_BSFC_CONS). "
     "Every endurance number in section 3b is run at both ends and reported as a "
     "band. BOTH ends are model outputs with no measurement behind them, so the "
     "band is not a confidence interval."),
    ("layer 1's loiter power %.2f kW" % PD_LOITER_KW,
     "CITED from fischer26m_pd.py performance_report(), where it is a bare literal "
     "with no constant to import. It is not used to size anything here; section 3b "
     "checks it against the shaft power this loft actually needs and UPSTREAM "
     "FINDING 6 records the result."),
    ("canopy pack density %.0f kg/m^3" % PACK_DENSITY,
     "Knacke, Parachute Recovery Systems Design Manual, gives 320-640 kg/m^3 by "
     "packing method; the mid-band value is used and the answer is not close to the "
     "limit either way."),
    ("rib pitch %.0f mm" % (RIB_PITCH * 1000),
     "ASSUMED — workshop-typical. Skin buckling between ribs is not sized in any "
     "layer, and it is what actually sets this number."),
    ("minimum usable section area %.0f cm^2" % (A_MIN_USABLE * 1e4),
     "ASSUMED — the cut-off below which a station is counted as holding wiring only. "
     "The usable-volume figure is sensitive to it at the 5%% level."),
    ("constant-chord horizontal and vertical tails",
     "ASSUMED — layer 1 fixes only the areas and the aspect ratios, not the taper."),
]


def selfcheck():
    """Internal consistency of this file's own results. Fails loudly."""
    print("  running selfcheck ...")
    # -- superellipse degenerates to the exact circle/ellipse at n = 2 ...
    assert abs(superellipse_area(0.3, 0.2, 2.0) - math.pi * 0.3 * 0.2) < 1e-12
    assert abs(superellipse_perimeter(0.25, 0.25, 2.0) - 2 * math.pi * 0.25) < 1e-5
    # -- ... and to the rectangle as n -> infinity
    assert abs(superellipse_area(0.3, 0.2, 200.0) - 4 * 0.3 * 0.2) < 1e-2
    # -- the loft rule is continuous at both breakpoints and closes at the tip
    for xb in (L_NOSE, X_CONST_1):
        for u, v in zip(station(xb - 1e-6), station(xb + 1e-6)):
            assert abs(u - v) < 1e-4, xb
    assert station(0.0)[0] == 0.0 and station(0.0)[1] == 0.0
    print("    loft rule continuous, superellipse limits exact")

    # -- airfoil: closes at the TE, max thickness normal to camber is t/c, the
    #    camber line is C1 at the knuckle, zero camber gives the symmetric section
    m = airfoil_metrics()
    assert m["te_gap"] < 1e-9, m["te_gap"]
    assert abs(m["t_normal"] - pd.TC_WING) < 1e-3, m["t_normal"]
    a_, da_ = naca4_camber(NACA_P - 1e-7)
    b_, db_ = naca4_camber(NACA_P + 1e-7)
    assert abs(a_ - b_) < 1e-9 and abs(da_ - db_) < 1e-6
    assert naca4_camber(0.5, m=0.0, p=0.4) == (0.0, 0.0)
    # -- the normal construction must not equal the naive one anywhere but the crest
    assert m["d_naive"] > 1e-3, "thickness is not being applied normal to the camber"
    print(f"    NACA 4415 closes at TE, t_max normal to camber = {m['t_normal']:.4f}")

    # -- volume by two independent integrations: divergence theorem on the mesh
    #    against the analytic axial integral plus the analytic boom cylinder
    g = loft_geometry()
    v_boom = math.pi * (D_BOOM / 2) ** 2 * (X_TAIL_END - pd.L_FUSE)
    rel = abs(g["vol_mesh"] - (g["vol_axial"] + v_boom)) / g["vol_mesh"]
    assert rel < 0.01, rel
    print(f"    loft volume by mesh and by axial integral agree to {rel:.3%}")

    # -- isoperimetric bound: no closed surface of volume V has less area than the
    #    sphere of the same volume, S >= (36 pi V^2)^(1/3). A slender lofted body
    #    must clear it by a wide margin; if it does not, the mesh is wrong.
    s_min = (36.0 * math.pi * g["vol_mesh"] ** 2) ** (1.0 / 3.0)
    assert g["swet_mesh"] + g["cap"] > s_min, (g["swet_mesh"], s_min)
    print(f"    wetted area {g['swet_mesh']+g['cap']:.4f} m^2 exceeds the isoperimetric"
          f" floor {s_min:.4f} m^2")

    # -- the clash checker must flag a deliberately overlapping pair, and must NOT
    #    flag the same pair once it is separated by more than the clearance
    a = dict(name="TEST A", x=1.0, y=0.0, z=0.0, size=(0.10, 0.10, 0.10))
    b = dict(name="TEST B", x=1.05, y=0.0, z=0.0, size=(0.10, 0.10, 0.10))
    ov = boxes_clash(a, b)
    assert abs(ov - (0.05 + CLEARANCE) * (0.10 + CLEARANCE) ** 2) < 1e-12, ov
    b["x"] = 1.0 + 0.10 + 2 * CLEARANCE
    assert boxes_clash(a, b) == 0.0
    b["x"] = 1.0 + 0.10 + 0.5 * CLEARANCE       # inside the clearance band
    assert boxes_clash(a, b) > 0.0
    print("    clash checker flags a 50 mm overlap and clears a separated pair")

    # -- containment: the FRL point at mid-bay is inside, a point on the skin is not
    assert inside_section(0.5 * (X_BAY_FWD + X_BAY_AFT), 0.0, 0.0) < 1.0
    assert inside_section(0.5 * (X_BAY_FWD + X_BAY_AFT), A_MAX, 0.0) > 1.0
    # -- zero-size box at the centreline is always contained
    assert containment(dict(x=1.0, y=0.0, z=0.0, size=(0.0, 0.0, 0.0)))[0] < 1.0
    print("    containment test signs correct at the centreline and at the skin")

    # -- the area distribution must integrate back to the body volume where the
    #    wing and tails are absent (nose region), a check on wing_section_area
    xs_, ab_, aw_, at_, atot_, _ = area_distribution(49)
    x_le_min = min(wing_le_x(y) for y in (0.0, pd.B_SPAN / 2))
    for x_, w_ in zip(xs_, aw_):
        if x_ < x_le_min:
            assert w_ == 0.0, (x_, w_)
        if x_ > max(wing_le_x(y) + wing_chord(y) for y in (0.0, pd.B_SPAN / 2)):
            assert w_ == 0.0, (x_, w_)
    assert max(aw_) > 0.0
    print("    area distribution carries wing area only between the wing LE and TE")

    # -- layer 1 must be handed back exactly as it was found
    assert (pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE) == _L1_SNAPSHOT[:3]
    assert pd.MASS_ITEMS is _L1_SNAPSHOT[3] and pd.STORE_ARMS is _L1_SNAPSHOT[4]
    print("    layer 1's constants are unmodified after every substitution")


_L1_SNAPSHOT = (pd.SWET_FUSE, pd.D_FUSE_EQ, pd.L_FUSE, pd.MASS_ITEMS, pd.STORE_ARMS)


def main():
    loft_report()
    airfoil_report()
    g, swet_loaded, swet_clean, xs, atot, dA = closure_report()
    drag_impact_report(swet_loaded, swet_clean, g["d_eq"])
    items, fails, clashes, vu = arrangement_report()
    cg_report(items)
    station_table_report()
    files_report(items)
    upstream_report()
    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}")
        for ln in _wrap(why, 82):
            print(f"      {ln}")
    print()
    print("=" * 88)
    print("WHAT THIS LAYER DID NOT CLOSE")
    print("=" * 88)
    for x in ("a wing-body fillet, and the drag credit for spreading the dA/dx step",
              "the tail boom: diameter, layup, and the joint at the tailcone",
              "frame pitch, frame depth and the bay wall structure — the inner mould",
              "  line here is a smeared allowance, not a structure",
              "the airbag: volume, stowage and inflator, which the recovery bay must hold",
              "a re-loft at the wider W_FUSE the bay actually needs, and the drag,",
              "  weight and CG consequences of it",
              "GD&T, tolerances, material and layup callouts on any view",
              "tooling: plug, moulds, split lines, and the assembly sequence",
              "a mass properties model with inertias — this file has the geometry for it"):
        print(f"  - {x}")
    print()
    print("=" * 88)
    print("SELFCHECK")
    print("=" * 88)
    selfcheck()


if __name__ == "__main__":
    main()
