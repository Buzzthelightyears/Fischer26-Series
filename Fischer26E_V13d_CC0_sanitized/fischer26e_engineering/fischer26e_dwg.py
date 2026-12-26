#!/usr/bin/env python3
"""
Fischer 26E — THE DRAWING SET AND THE PARAMETRIC CAD SOURCE, LAYER 3 (`dwg`)
=============================================================================

Revision 12. The package had a loft (`loft`: analytic sections, an OBJ, a DXF of frames, two
illustrative SVGs) and no drawing a shop can cut from. This module writes the drawing set
and the parametric CAD source from the same numbers, so the package's rule ("no typed
number") survives into the geometry:

* `out/dwg/Fischer26E - DWG-01 General Arrangement.svg`         general arrangement, three views, overall dimensions
* `out/dwg/Fischer26E - DWG-02 Wing.svg`       wing panel: planform, chords, stations, spar line, aileron,
                                      root fitting, mast-gimbal station
* `out/dwg/Fischer26E - DWG-03 Pod.svg`        pod: side elevation with every frame station, the turret
                                      aperture, the pack bay, the recovery hatch, the bulkhead;
                                      the maximum section with its superellipse parameters
* `out/dwg/Fischer26E - DWG-04 Tail.svg`       booms, fins, horizontal tail, boom-root and tail bolts
* `out/dwg/Fischer26E - DWG-05 Sections.svg`   every pod frame section, dimensioned (a, b, z_c, n)
* `out/dwg/Fischer26E - Parametric Model.scad`       an OpenSCAD source: every dimension as a named parameter
                                      with its owning symbol in a comment; pod, wing, booms,
                                      tails, turret and the prop disc as solids. Opens in OpenSCAD
                                      (free), exports STL; STEP needs FreeCAD's OpenSCAD import.
* `out/dwg/Fischer26E - Drawing Index.md`          the sheet list with revision and the symbols each carries

Dimensions on the sheets are in millimetres, computed from `pd`/`sd`/`loft` at the time of
the build; the scale is stated on each sheet. A dimension that rests on an ASSUMED symbol
carries a † on the sheet.

WHAT THIS IS NOT
----------------
Not a surfaced CAD model: the pod is `loft`'s superellipse family, the wing is `loft`'s
airfoil loft, both faceted in the .scad at the resolution stated in it. Not a tooling
master and not a stress-released drawing: the ply schedule is `lam`'s, the joints are `sd`'s,
and this module draws what they size without re-deriving it. No tolerances: a tolerance
scheme is R-DWG-1.

METHOD AND SOURCES
------------------
Geometry from `loft` (POD.section, wing_point, FRAMES, BOXES, LAYOUT, mast_geometry, X_BOOM_*,
X_HT_LE, X_PROP, R_PROP), planform from `pd`, joints from `sd`. SVG drawn with the same
minimal writer pattern `loft` uses; OpenSCAD polyhedra built from the section rings.
"""
import math
import os
import fischer26e_pd as pd
import fischer26e_sd as sd
import fischer26e_loft as loft
import fischer26e_lam as lam

G0 = pd.G0
MTOW = pd.MTOW
LISTING_W = 92
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "out", "dwg")
REV = "13"
from owner_line import OWNER_LINE, OWNER_LINE_SVG  # inventor + rights owner (rev 13c)
LICENCE_LINE = "all rights reserved; not for distribution without the owner's written consent (Fischer26E - Ownership, Licence and Export Control.md)"
# General notes carried on every sheet (rev 13). The tolerance class and the surface note are ASSUMED defaults for a composite
# airframe shop and stand until the shop's own scheme replaces them (R-DWG-1); the materials are lam's.
GENERAL_NOTES = (
    "GENERAL TOLERANCES ISO 2768-mK unless stated (ASSUMED default, R-DWG-1); OML +/-1.0 mm to the loft; incidence +/-0.1 deg",
    f"MATERIALS: {lam.UD['name']} / {lam.TW['name']} carbon-epoxy, {lam.CORE['name']} core (lam); ply schedule per lam, ply-drop drawing pending (R-DWG-3)",
    "SURFACE: OML Ra 1.6 um painted (ASSUMED); bonded joints per sd; fasteners per sd joint table; no sharp edges < R0.5 on laminate",
)


def _hdr(title):
    print()
    print("=" * LISTING_W)
    print(title)
    print("=" * LISTING_W)


# ───────────────────────────────────────────── the SVG sheet
class Sheet:
    """An A3-landscape sheet (420 x 297 mm) at a stated scale, drawn in mm of paper."""
    W, H = 420.0, 297.0
    PX = 3.0                                   # px per mm of paper (the viewBox is in paper mm)

    def __init__(self, number, title, scale, symbols):
        self.number, self.title, self.scale, self.symbols = number, title, scale, symbols
        self.items = []

    # paper coordinates (mm) from model metres: caller supplies an origin on the sheet
    def M(self, x_m, origin):
        return origin[0] + x_m * 1000.0 / self.scale

    def line(self, p0, p1, sw=0.35, stroke="#000", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{p0[0]:.2f}" y1="{p0[1]:.2f}" x2="{p1[0]:.2f}" y2="{p1[1]:.2f}" '
                          f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, closed=True, sw=0.5, stroke="#000", fill="none", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        tag = "polygon" if closed else "polyline"
        self.items.append(f'<{tag} points="' + " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
                          + f'" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"{d}/>')

    def circle(self, c, r, sw=0.5, stroke="#000", fill="none", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}" stroke="{stroke}" '
                          f'stroke-width="{sw}" fill="{fill}"{d}/>')

    def text(self, p, s, size=3.0, anchor="start", rot=0.0, bold=False):
        w = ' font-weight="bold"' if bold else ""
        tr = f' transform="rotate({rot:.1f} {p[0]:.2f} {p[1]:.2f})"' if rot else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        self.items.append(f'<text x="{p[0]:.2f}" y="{p[1]:.2f}" font-family="monospace" font-size="{size}" '
                          f'text-anchor="{anchor}"{w}{tr}>{s}</text>')

    def dim_h(self, x0, x1, y, label, off=6.0):
        """Horizontal dimension between paper x0 and x1 at paper y, with extension lines up by off."""
        self.line((x0, y), (x0, y - off - 2), sw=0.25)
        self.line((x1, y), (x1, y - off - 2), sw=0.25)
        yy = y - off
        self.line((x0, yy), (x1, yy), sw=0.25)
        for x, s in ((x0, 1), (x1, -1)):
            self.poly([(x, yy), (x + s * 2.5, yy - 0.9), (x + s * 2.5, yy + 0.9)], fill="#000", sw=0)
        self.text(((x0 + x1) / 2, yy - 1.2), label, size=2.8, anchor="middle")

    def dim_v(self, y0, y1, x, label, off=6.0):
        self.line((x, y0), (x + off + 2, y0), sw=0.25)
        self.line((x, y1), (x + off + 2, y1), sw=0.25)
        xx = x + off
        self.line((xx, y0), (xx, y1), sw=0.25)
        for y, s in ((y0, 1), (y1, -1)):
            self.poly([(xx, y), (xx - 0.9, y + s * 2.5), (xx + 0.9, y + s * 2.5)], fill="#000", sw=0)
        self.text((xx + 1.5, (y0 + y1) / 2), label, size=2.8, anchor="start", rot=-90)

    def centreline(self, p0, p1):
        self.line(p0, p1, sw=0.25, dash="8,2,1,2")

    def frame(self):
        W, H = self.W, self.H
        self.items.insert(0, f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>')
        self.poly([(10, 10), (W - 10, 10), (W - 10, H - 10), (10, H - 10)], sw=0.7)
        # title block, bottom right
        x0, y0 = W - 10 - 150, H - 10 - 34
        self.poly([(x0, y0), (W - 10, y0), (W - 10, H - 10), (x0, H - 10)], sw=0.5)
        self.line((x0, y0 + 11), (W - 10, y0 + 11), sw=0.35)
        self.line((x0, y0 + 22), (W - 10, y0 + 22), sw=0.35)
        self.line((x0, y0 + 28), (W - 10, y0 + 28), sw=0.2)
        self.text((x0 + 2, y0 + 7.5), "FISCHER 26E", size=4.5, bold=True)
        self.text((x0 + 60, y0 + 7.5), f"DWG {self.number}   REV {REV}", size=3.5)
        self.text((x0 + 2, y0 + 18.5), self.title, size=3.2)
        self.text((x0 + 2, y0 + 26.5), f"SCALE 1:{self.scale:g}   DIMENSIONS mm   SHEET A3   generated by fischer26e_dwg.py", size=2.4)
        self.text((x0 + 2, H - 10 - 4.0), OWNER_LINE_SVG, size=1.75)
        self.text((x0 + 2, H - 10 - 1.5), "TRL 2: ANALYSIS, NOT A RELEASED DRAWING   " + chr(8224) + " = rests on an ASSUMED symbol   " + LICENCE_LINE[:60], size=1.8)
        # general notes and symbols carried
        for i, note in enumerate(GENERAL_NOTES):
            self.text((12, H - 10 - 34 + 4 + 4.2 * i), f"NOTE {i + 1}: {note}"[:170], size=2.0)
        self.text((12, H - 12), "symbols: " + ", ".join(self.symbols)[:230], size=2.0)

    def svg(self):
        self.frame()
        W, H = self.W, self.H
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * self.PX:.0f}" height="{H * self.PX:.0f}" '
                f'viewBox="0 0 {W} {H}">\n' + "\n".join(self.items) + "\n</svg>\n")


def mm(x):
    return f"{x * 1000:.0f}"


# ───────────────────────────────────────────── geometry pulled once
POD = loft.POD
L_POD = POD.L
B = pd.B_SPAN
C_ROOT, C_TIP = pd.C_ROOT, pd.C_TIP
X_LE = pd.X_LE_ROOT
FRAMES = loft.FRAMES
BOXES = {b.name: b for b in loft.BOXES}
N_WING = loft.N_WING_HALF
X_BOOM_0, X_BOOM_1 = loft.X_BOOM_0, loft.X_BOOM_1
X_HT_LE = loft.X_HT_LE
X_PROP, R_PROP = loft.X_PROP, loft.R_PROP
Y_BOOM = loft.Y_BOOM
Z_BOOM = loft.Z_BOOM
MAST = loft.mast_geometry(1)
XC_SPAR = loft.XC_MAX_T_TABLE                 # the spar at the section's maximum thickness (sd: 0.86 x t_max)
H_OVERALL = max(POD.b_max, abs(POD.z_belly)) + pd.Z_TAIL + 0.5 * pd.TC_TAIL * pd.C_VT + pd.B_VT   # a bound, not the loft's ground line
L_OVERALL = max(L_POD, X_BOOM_1, X_PROP + 0.02)
SHEETS = []


def wing_outline(side=1):
    ss = [side * B / 2 * (i / N_WING) for i in range(N_WING + 1)]
    le = [(loft.wing_point(s, 0.0, 0.0)[0], loft.wing_point(s, 0.0, 0.0)[1]) for s in ss]
    te = [(loft.wing_point(s, 1.0, 0.0)[0], loft.wing_point(s, 1.0, 0.0)[1]) for s in reversed(ss)]
    return le + te


def pod_side():
    xs = [L_POD * i / 160 for i in range(161)]
    top = [(x, POD.section(x)[2] + POD.section(x)[1]) for x in xs]
    bot = [(x, max(POD.z_belly, POD.section(x)[2] - POD.section(x)[1])) for x in reversed(xs)]
    return top + bot


def pod_plan():
    xs = [L_POD * i / 160 for i in range(161)]
    return [(x, POD.section(x)[0]) for x in xs] + [(x, -POD.section(x)[0]) for x in reversed(xs)]


def superellipse(a, b, n, zc, m=72):
    pts = []
    for i in range(m):
        t = 2 * math.pi * i / m
        c, s = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** (2 / n), c), zc + b * math.copysign(abs(s) ** (2 / n), s)))
    return pts


# ───────────────────────────────────────────── sheets
def sheet_ga():
    sh = Sheet("01", "GENERAL ARRANGEMENT - three views", 25, ["pd.B_SPAN", "pd.S_REF", "pd.L_POD", "loft.POD.L", "pd.X_LE_ROOT", "pd.BOOM_SPACING", "pd.X_TAIL_QC", "loft.X_PROP", "pd.Z_TAIL", "pd.B_VT"])
    k = 1000.0 / sh.scale
    # plan view, nose up, centred
    ox, oy = 215.0, 22.0

    def P(x, y):
        return ox + y * k, oy + x * k
    sh.poly([P(x, y) for x, y in wing_outline(1)[:N_WING + 1] + wing_outline(-1)[:N_WING + 1][::-1]
             + wing_outline(-1)[N_WING + 1:][::-1] + wing_outline(1)[N_WING + 1:]], fill="#f2f5fa")
    sh.poly([P(x, y) for x, y in pod_plan()], fill="#f7f7f7")
    for side in (1, -1):
        y = side * Y_BOOM
        r = pd.BOOM_D / 2
        sh.poly([P(X_BOOM_0, y - r), P(X_BOOM_1, y - r), P(X_BOOM_1, y + r), P(X_BOOM_0, y + r)])
        t = pd.TC_TAIL * pd.C_VT / 2
        x0 = pd.X_TAIL_QC - 0.25 * pd.C_VT
        sh.poly([P(x0, y - t), P(x0 + pd.C_VT, y - t), P(x0 + pd.C_VT, y + t), P(x0, y + t)], fill="#e8e8e8")
        mg = loft.mast_geometry(side)
        sh.circle(P(mg["x"], mg["y"]), 0.5 * pd.MAST_GIMBAL_D * k, stroke="#2a7")
    sh.poly([P(X_HT_LE, -Y_BOOM), P(X_HT_LE + pd.C_HT, -Y_BOOM), P(X_HT_LE + pd.C_HT, Y_BOOM), P(X_HT_LE, Y_BOOM)], fill="#f2f5fa")
    sh.line(P(X_PROP, -R_PROP), P(X_PROP, R_PROP), sw=1.0, stroke="#c00")
    sh.centreline(P(-0.1, 0), P(L_OVERALL + 0.1, 0))
    # dims
    sh.dim_h(P(X_LE, -B / 2)[0], P(X_LE, B / 2)[0], oy - 2, f"span {mm(B)}", off=5)
    sh.dim_v(P(0, 0)[1], P(L_OVERALL, 0)[1], ox + B / 2 * k + 8, f"overall length {mm(L_OVERALL)}", off=6)
    sh.dim_v(P(0, 0)[1], P(L_POD, 0)[1], ox - B / 2 * k - 16, f"pod {mm(L_POD)}", off=4)
    sh.dim_h(P(0, -Y_BOOM)[0], P(0, Y_BOOM)[0], P(X_BOOM_1 + 0.3, 0)[1] + 4, f"boom spacing {mm(2 * Y_BOOM)}", off=4)
    sh.text(P(X_LE - 0.35, 0.52 * B / 2), f"S {pd.S_REF:.2f} m2  AR {pd.AR:g}  root c {mm(C_ROOT)}  tip c {mm(C_TIP)}", size=2.6)
    sh.text(P(X_PROP + 0.06, R_PROP + 0.03), f"prop disc D {mm(2 * R_PROP)}", size=2.6)
    # side view, bottom left
    sx, sy = 25.0, 232.0

    def S(x, z):
        return sx + x * k, sy - z * k
    sh.poly([S(x, z) for x, z in pod_side()], fill="#f7f7f7")
    sh.circle(S(pd.X_GIMBAL, POD.zc_t), pd.GIMBAL_D / 2 * k, dash="3,2")
    sh.poly([S(X_BOOM_0, Z_BOOM - pd.BOOM_D / 2), S(X_BOOM_1, Z_BOOM - pd.BOOM_D / 2), S(X_BOOM_1, Z_BOOM + pd.BOOM_D / 2), S(X_BOOM_0, Z_BOOM + pd.BOOM_D / 2)])
    x0 = pd.X_TAIL_QC - 0.25 * pd.C_VT
    sh.poly([S(x0, Z_BOOM), S(x0 + pd.C_VT, Z_BOOM), S(x0 + 0.7 * pd.C_VT, Z_BOOM + pd.B_VT), S(x0 + 0.25 * pd.C_VT, Z_BOOM + pd.B_VT)], fill="#e8e8e8")
    # wing root section in side view
    sh.poly([S(loft.wing_point(0.0, xz[0], xz[1])[0], loft.wing_point(0.0, xz[0], xz[1])[2]) for xz in loft.AIRFOIL_LOOP], fill="#f2f5fa")
    sh.line(S(X_PROP, -R_PROP), S(X_PROP, R_PROP), sw=1.0, stroke="#c00")
    sh.dim_h(S(0, 0)[0], S(L_POD, 0)[0], sy + POD.b_max * k + 14, f"pod length {mm(L_POD)}", off=4)
    sh.dim_v(S(0, Z_BOOM + pd.B_VT)[1], S(0, POD.z_belly)[1], S(L_OVERALL + 0.3, 0)[0], f"height to fin tip {mm(Z_BOOM + pd.B_VT - POD.z_belly)}", off=4)
    sh.text((25, 252.5), f"wing root LE at x {mm(X_LE)}, incidence {pd.INCIDENCE:g} deg, dihedral {pd.DIHEDRAL:g} deg, washout {pd.TWIST:g} deg;  "
                       f"MTOW {MTOW:.2f} kg, CG (full set) at x {mm(pd.statement()[1])}, h-tail arm {mm(pd.L_TAIL)}", size=2.6)
    # front view, bottom right, at half the sheet scale
    k = 1000.0 / (2 * sh.scale)
    fx, fy = 330.0, 232.0

    def F(y, z):
        return fx + y * k, fy - z * k
    dihed = [(loft.wing_point(s, 0.25, 0.0)[1], loft.wing_point(s, 0.25, 0.0)[2]) for s in [B / 2 * (i / N_WING) for i in range(-N_WING, N_WING + 1)]]
    sh.poly([F(y, z + 0.5 * pd.TC_WING * loft.wing_chord(0)) for y, z in dihed] + [F(y, z - 0.5 * pd.TC_WING * loft.wing_chord(0)) for y, z in reversed(dihed)], fill="#f2f5fa")
    a, b, zc, n = POD.section(loft.X_MAX_SECTION)
    sh.poly([F(y, max(z, POD.z_belly)) for y, z in superellipse(a, b, n, zc)], fill="#f7f7f7")
    sh.circle(F(0, POD.zc_t), pd.GIMBAL_D / 2 * k, dash="3,2")
    for side in (1, -1):
        sh.circle(F(side * Y_BOOM, Z_BOOM), pd.BOOM_D / 2 * k)
        sh.poly([F(side * Y_BOOM - 0.005, Z_BOOM), F(side * Y_BOOM + 0.005, Z_BOOM), F(side * Y_BOOM + 0.005, Z_BOOM + pd.B_VT), F(side * Y_BOOM - 0.005, Z_BOOM + pd.B_VT)], fill="#e8e8e8")
    sh.circle(F(0, 0), R_PROP * k, stroke="#c00", dash="2,2")
    sh.dim_h(F(-Y_BOOM, 0)[0], F(Y_BOOM, 0)[0], fy - (Z_BOOM + pd.B_VT) * k - 2, f"{mm(2 * Y_BOOM)}", off=4)
    sh.dim_v(F(0, POD.section(loft.X_MAX_SECTION)[1] + zc)[1], F(0, POD.z_belly)[1], F(B / 2 + 0.1, 0)[0], f"pod height {mm(POD.section(loft.X_MAX_SECTION)[1] + zc - POD.z_belly)}", off=2)
    sh.text((fx - B / 2 * k, fy - (Z_BOOM + pd.B_VT) * k - 14), f"FRONT VIEW 1:{2 * sh.scale:g}  max section a {mm(a)} b {mm(b)} n {n:.2f} at x {mm(loft.X_MAX_SECTION)}; turret D {mm(pd.GIMBAL_D)} proud {pd.GIMBAL_EXPOSED:.0%}", size=2.4)
    return sh


def sheet_wing():
    sh = Sheet("02", "WING PANEL (starboard; port opposite hand) - planform, spar, aileron, fittings", 10,
               ["pd.C_ROOT", "pd.C_TIP", "pd.TAPER", "pd.FRAC_AILERON_B", "pd.FRAC_AILERON_C", "loft.XC_MAX_T_TABLE", "sd.N_ROOT_BOLT", "sd.D_ROOT_BOLT", "sd.T_ROOT_LUG", "loft.mast_geometry"])
    k = 1000.0 / sh.scale
    ox, oy = 30.0, 60.0

    def P(x, y):
        return ox + y * k, oy + (x - X_LE) * k
    out = wing_outline(1)
    sh.poly([P(x, y) for x, y in out], fill="#f2f5fa")
    # spar line at the max-thickness chord fraction
    sh.line(P(*loft.wing_point(0.0, XC_SPAR, 0.0)[:2]), P(*loft.wing_point(B / 2, XC_SPAR, 0.0)[:2]), sw=0.8, stroke="#333")
    sh.text(P(loft.wing_point(B / 4, XC_SPAR, 0.0)[0] - 0.03, B / 4), f"main spar at {XC_SPAR:.3f} c (section max thickness, sd)", size=2.4, rot=0)
    # aileron
    eta0 = 1 - pd.FRAC_AILERON_B
    hs = [B / 2 * (eta0 + (1 - eta0) * i / 10) for i in range(11)]
    hinge = [P(*loft.wing_point(s, 1 - pd.FRAC_AILERON_C, 0.0)[:2]) for s in hs]
    sh.poly(hinge, closed=False, dash="3,2")
    sh.text(P(loft.wing_point(hs[5], 1 - pd.FRAC_AILERON_C, 0.0)[0] + 0.05, hs[5]), f"aileron hinge {pd.FRAC_AILERON_C:.0%} c, {pd.FRAC_AILERON_B:.0%} semi-span outboard", size=2.4)
    # stations
    for i in range(0, N_WING + 1, 4):
        s = B / 2 * i / N_WING
        x0, y0 = loft.wing_point(s, 0.0, 0.0)[:2]
        x1 = loft.wing_point(s, 1.0, 0.0)[0]
        sh.line(P(x0, y0), P(x1, y0), sw=0.2, dash="1,1")
        sh.text(P(x1 + 0.02, y0), f"y {mm(s)}  c {mm(loft.wing_chord(s))}", size=2.2)
    # root fitting
    for j in range(sd.N_ROOT_BOLT):
        xb = X_LE + C_ROOT * (XC_SPAR - 0.06 + 0.04 * j)
        sh.circle(P(xb, 0.015), sd.D_ROOT_BOLT / 2 * k * 2, sw=0.4)
    sh.text(P(X_LE - 0.05, 0.02), f"root fitting: {sd.N_ROOT_BOLT} x M{sd.D_ROOT_BOLT*1e3:.0f} A4-70 double shear, lug {sd.T_ROOT_LUG*1e3:.2f} mm (lam) " + chr(8224), size=2.4)
    # mast gimbal station
    sh.circle(P(MAST["x"], MAST["y"]), 0.5 * pd.MAST_GIMBAL_D * k, stroke="#2a7")
    sh.text(P(MAST["x"] + 0.12, MAST["y"]), f"mast gimbal at eta {MAST['eta']:.2f} (y {mm(MAST['y'])}), pylon {mm(MAST['pylon_L'])} " + chr(8224), size=2.4, stroke=None) if False else sh.text(P(MAST["x"] + 0.12, MAST["y"]), f"mast gimbal at eta {MAST['eta']:.2f} (y {mm(MAST['y'])}), pylon {mm(MAST['pylon_L'])} " + chr(8224), size=2.4)
    # dims
    sh.dim_h(P(0, 0)[0], P(0, B / 2)[0], oy - 8, f"semi-span {mm(B / 2)}", off=5)
    sh.dim_v(P(loft.wing_point(0.0, 0.0, 0.0)[0], 0)[1], P(loft.wing_point(0.0, 1.0, 0.0)[0], 0)[1], ox - 12, f"root chord {mm(C_ROOT)}", off=3)
    sh.dim_v(P(loft.wing_point(B / 2, 0.0, 0.0)[0], 0)[1], P(loft.wing_point(B / 2, 1.0, 0.0)[0], 0)[1], P(0, B / 2)[0] + 4, f"tip chord {mm(C_TIP)}", off=3)
    sh.text((30, 250), f"section SD7062, t/c {loft.TC_TABLE:.3f}; incidence {pd.INCIDENCE:g} deg at root, washout {pd.TWIST:g} deg linear to tip, dihedral {pd.DIHEDRAL:g} deg; "
                        f"ply schedule per lam; limit load +{sd.N_LIMIT_POS:.2f} g, ultimate x{sd.SF_ULT:.1f}", size=2.6)
    return sh


def sheet_pod():
    sh = Sheet("03", "POD - side elevation, frames, bays, bulkhead; maximum section", 8,
               ["loft.POD.section", "loft.FRAMES", "loft.BOXES", "pd.X_GIMBAL", "pd.GIMBAL_D", "loft.X_PACK_LOFT", "loft.HATCH_L", "install.D_BULKHEAD", "loft.POD_WALL_T"])
    k = 1000.0 / sh.scale
    ox, oy = 25.0, 80.0

    def S(x, z):
        return ox + x * k, oy - z * k
    sh.poly([S(x, z) for x, z in pod_side()], fill="#f7f7f7")
    inner = [(x, POD.inner(x)[2] + POD.inner(x)[1]) for x in [L_POD * i / 160 for i in range(161)]]
    sh.poly([S(x, z) for x, z in inner], closed=False, sw=0.25, dash="2,1")
    sh.circle(S(pd.X_GIMBAL, POD.zc_t), pd.GIMBAL_D / 2 * k, dash="3,2")
    for name, b in BOXES.items():
        sh.poly([S(b.x0, b.z0), S(b.x1, b.z0), S(b.x1, b.z1), S(b.x0, b.z1)], sw=0.3, stroke="#246", dash="2,1")
        sh.text(S(b.x0 + 0.005, b.z1 - 0.012), name[:34], size=2.0)
    for label, x in FRAMES:
        a, bb, zc, n = POD.section(x)
        sh.line(S(x, max(POD.z_belly, zc - bb)), S(x, zc + bb), sw=0.6)
        sh.text(S(x, zc + bb + 0.01), f"F {mm(x)}", size=2.2, rot=-90)
    sh.line(S(X_LE, 0.3), S(X_LE + C_ROOT, 0.3), sw=0.8, stroke="#36c")
    sh.text(S(X_LE, 0.33), f"wing root LE {mm(X_LE)} to TE {mm(X_LE + C_ROOT)}", size=2.4)
    sh.circle(S(L_POD, POD.zc_b), POD.r_b * k, sw=0.5)
    sh.text(S(L_POD - 0.25, POD.zc_b - POD.r_b - 0.03), f"motor bulkhead D {mm(2 * POD.r_b)}, thrust line z {mm(POD.zc_b)}", size=2.4)
    sh.dim_h(S(0, 0)[0], S(L_POD, 0)[0], oy + POD.b_max * k + 16, f"{mm(L_POD)}", off=4)
    sh.dim_h(S(0, 0)[0], S(pd.X_GIMBAL, 0)[0], oy + POD.b_max * k + 8, f"turret {mm(pd.X_GIMBAL)}", off=3)
    sh.dim_h(S(0, 0)[0], S(loft.X_PACK_LOFT, 0)[0], oy - POD.b_max * k - 20, f"pack centroid {mm(loft.X_PACK_LOFT)}", off=3)
    frames_txt = "; ".join(f"{lbl} {mm(x)}" for lbl, x in FRAMES)
    sh.text((25, 130), f"frames (mm from nose): {frames_txt}", size=2.4)
    sh.text((25, 136), f"shell {loft.POD_WALL_T*1e3:.0f} mm (2 x 0.3 mm carbon on 3 mm foam) " + chr(8224) + f"; recovery hatch {mm(loft.HATCH_L)} long aft of the wing TE + {loft.HATCH_CLEAR*1e3:.0f} mm " + chr(8224)
            + f"; turret aperture: ball D {mm(pd.GIMBAL_D)} riding {pd.GIMBAL_EXPOSED:.0%} proud of the belly line", size=2.4)
    # max section detail
    mx, my = 120.0, 215.0
    a, b, zc, n = POD.section(loft.X_MAX_SECTION)
    k2 = 1000.0 / 5

    def F(y, z):
        return mx + y * k2, my - z * k2
    sh.poly([F(y, max(z, POD.z_belly)) for y, z in superellipse(a, b, n, zc)], fill="#f7f7f7")
    ai, bi, zci, ni = POD.inner(loft.X_MAX_SECTION)
    sh.poly([F(y, max(z, POD.z_floor_in)) for y, z in superellipse(ai, bi, ni, zci)], sw=0.25, dash="2,1")
    sh.dim_h(F(-a, 0)[0], F(a, 0)[0], my + b * k2 + 10, f"{mm(2 * a)}", off=4)
    sh.dim_v(F(0, zc + b)[1], F(0, POD.z_belly)[1], F(a, 0)[0] + 4, f"{mm(zc + b - POD.z_belly)}", off=3)
    sh.text((mx - a * k2 - 60, my - b * k2 - 12), f"SECTION at x {mm(loft.X_MAX_SECTION)} (scale 1:5): |y/a|^n + |(z-zc)/b|^n = 1, a {mm(a)} b {mm(b)} zc {mm(zc)} n {n:.2f}; belly clipped at z {mm(POD.z_belly)}", size=2.4)
    return sh


def sheet_tail():
    sh = Sheet("04", "BOOMS, FINS AND HORIZONTAL TAIL", 8,
               ["pd.BOOM_D", "pd.BOOM_SPACING", "loft.X_BOOM_0", "loft.X_BOOM_1", "pd.C_HT", "pd.B_HT", "pd.C_VT", "pd.B_VT", "pd.TC_TAIL", "sd.N_BOOM_BOLT", "sd.D_BOOM_BOLT", "pd.FRAC_ELEVATOR_C", "pd.FRAC_RUDDER_C"])
    k = 1000.0 / sh.scale
    ox, oy = 25.0, 40.0

    def P(x, y):
        return ox + (x - X_BOOM_0) * k, oy + (y + Y_BOOM) * k
    for side in (1, -1):
        y = side * Y_BOOM
        r = pd.BOOM_D / 2
        sh.poly([P(X_BOOM_0, y - r), P(X_BOOM_1, y - r), P(X_BOOM_1, y + r), P(X_BOOM_0, y + r)], fill="#eee")
        t = pd.TC_TAIL * pd.C_VT / 2
        x0 = pd.X_TAIL_QC - 0.25 * pd.C_VT
        sh.poly([P(x0, y - t), P(x0 + pd.C_VT, y - t), P(x0 + pd.C_VT, y + t), P(x0, y + t)], fill="#ddd")
        for j in range(sd.N_BOOM_BOLT):
            sh.circle(P(X_BOOM_0 + 0.03 + 0.03 * j, y), sd.D_BOOM_BOLT / 2 * k * 2, sw=0.4)
    sh.poly([P(X_HT_LE, -Y_BOOM), P(X_HT_LE + pd.C_HT, -Y_BOOM), P(X_HT_LE + pd.C_HT, Y_BOOM), P(X_HT_LE, Y_BOOM)], fill="#f2f5fa")
    xe = X_HT_LE + (1 - pd.FRAC_ELEVATOR_C) * pd.C_HT
    sh.line(P(xe, -Y_BOOM), P(xe, Y_BOOM), dash="3,2")
    sh.text(P(xe + 0.01, 0), f"elevator hinge {pd.FRAC_ELEVATOR_C:.0%} c", size=2.4, rot=-90)
    sh.dim_h(P(X_BOOM_0, 0)[0], P(X_BOOM_1, 0)[0], oy - 8, f"boom {mm(X_BOOM_1 - X_BOOM_0)} (OD {mm(pd.BOOM_D)}, wall per lam)", off=5)
    sh.dim_h(P(X_HT_LE, 0)[0], P(X_HT_LE + pd.C_HT, 0)[0], P(0, Y_BOOM)[1] + 12, f"h-tail chord {mm(pd.C_HT)}", off=4)
    sh.dim_v(P(0, -Y_BOOM)[1], P(0, Y_BOOM)[1], P(X_BOOM_1, 0)[0] + 6, f"h-tail span = boom spacing {mm(2 * Y_BOOM)}", off=4)
    # fin elevation
    fx, fy = 300.0, 150.0

    def Fz(x, z):
        return fx + (x - (pd.X_TAIL_QC - 0.25 * pd.C_VT)) * k, fy - z * k
    x0 = pd.X_TAIL_QC - 0.25 * pd.C_VT
    sh.poly([Fz(x0, 0), Fz(x0 + pd.C_VT, 0), Fz(x0 + 0.7 * pd.C_VT, pd.B_VT), Fz(x0 + 0.25 * pd.C_VT, pd.B_VT)], fill="#e8e8e8")
    xr = x0 + (1 - pd.FRAC_RUDDER_C) * pd.C_VT
    sh.line(Fz(xr, 0), Fz(xr + 0.0, pd.B_VT * 0.95), dash="3,2")
    sh.dim_v(Fz(0, pd.B_VT)[1], Fz(0, 0)[1], Fz(x0 + pd.C_VT, 0)[0] + 4, f"fin height {mm(pd.B_VT)}", off=3)
    sh.dim_h(Fz(x0, 0)[0], Fz(x0 + pd.C_VT, 0)[0], fy + 10, f"fin root chord {mm(pd.C_VT)}", off=4)
    sh.text((fx - 10, fy - pd.B_VT * k - 10), f"FIN (each; NACA 00{pd.TC_TAIL*100:.0f}) S {pd.S_VT:.3f} m2; h-tail S {pd.S_HT:.3f} m2, arm {mm(pd.L_TAIL)} to the wing MAC c/4; tail z {mm(pd.Z_TAIL)} above the boom; rudder {pd.FRAC_RUDDER_C:.0%} c", size=2.4)
    sh.text((25, 250), f"boom roots: {sd.N_BOOM_BOLT} x M{sd.D_BOOM_BOLT*1e3:.0f} each into the wing (sd 4d); boom nose {mm(loft.BOOM_NOSE)} ahead of the wing LE " + chr(8224) + f"; tail-on-booms first mode per flutter (GVT pending)", size=2.6)
    return sh


def sheet_sections():
    sh = Sheet("05", "POD FRAME SECTIONS (each at scale 1:5; superellipse parameters)", 5, ["loft.POD.section", "loft.FRAMES", "loft.POD_WALL_T", "loft.POD.z_belly"])
    k = 1000.0 / sh.scale
    cols = 4
    for i, (label, x) in enumerate(FRAMES):
        cx = 60.0 + (i % cols) * 95.0
        cy = 70.0 + (i // cols) * 110.0
        a, b, zc, n = POD.section(x)
        ai, bi, zci, ni = POD.inner(x)

        def F(y, z):
            return cx + y * k, cy - z * k
        if a > 0 and b > 0:
            sh.poly([F(y, max(z, POD.z_belly)) for y, z in superellipse(a, b, n, zc)], fill="#f7f7f7")
            sh.poly([F(y, max(z, POD.z_floor_in)) for y, z in superellipse(ai, bi, ni, zci)], sw=0.25, dash="2,1")
            sh.centreline(F(0, POD.z_belly - 0.02), F(0, zc + b + 0.02))
            sh.dim_h(F(-a, 0)[0], F(a, 0)[0], cy + b * k + 8, f"{mm(2 * a)}", off=3)
            sh.dim_v(F(0, POD.z_belly)[1], F(0, zc + b)[1], F(a, 0)[0] + 3, f"{mm(zc + b - POD.z_belly)}", off=2)
        sh.text((cx - 40, cy - b * k - 10), f"{label}: x {mm(x)}", size=2.6, bold=True)
        sh.text((cx - 40, cy - b * k - 6), f"a {mm(a)} b {mm(b)} zc {mm(zc)} n {n:.2f}; wall {loft.POD_WALL_T*1e3:.0f}", size=2.2)
    return sh


# ───────────────────────────────────────────── the OpenSCAD source
SCAD_RINGS = 40            # pod stations in the .scad polyhedron
SCAD_RING_PTS = 48         # points round a pod section
SCAD_WING_STATIONS = 12    # per half-span


def scad_text():
    lines = ["// Fischer 26E - parametric CAD source, generated by fischer26e_dwg.py (rev %s)" % REV,
             "// " + OWNER_LINE,
             "// Every parameter below is the package's value at build time, with its owning symbol.",
             "// Units: millimetres. Axes: x aft from the pod nose, y starboard, z up (the package's).",
             "// Open in OpenSCAD; F6 to render; export STL. TRL 2: analysis geometry, not a released model.",
             "",
             "span       = %.1f;   // pd.B_SPAN" % (B * 1e3),
             "c_root     = %.1f;   // pd.C_ROOT" % (C_ROOT * 1e3),
             "c_tip      = %.1f;   // pd.C_TIP" % (C_TIP * 1e3),
             "x_le_root  = %.1f;   // pd.X_LE_ROOT" % (X_LE * 1e3),
             "incidence  = %.2f;   // pd.INCIDENCE deg" % pd.INCIDENCE,
             "washout    = %.2f;   // pd.TWIST deg (tip relative to root)" % pd.TWIST,
             "dihedral   = %.2f;   // pd.DIHEDRAL deg" % pd.DIHEDRAL,
             "pod_length = %.1f;   // loft.POD.L" % (L_POD * 1e3),
             "pod_wall   = %.1f;   // loft.POD_WALL_T (ASSUMED)" % (loft.POD_WALL_T * 1e3),
             "z_belly    = %.1f;   // loft.POD.z_belly" % (POD.z_belly * 1e3),
             "turret_x   = %.1f;   // pd.X_GIMBAL" % (pd.X_GIMBAL * 1e3),
             "turret_z   = %.1f;   // loft.POD.zc_t" % (POD.zc_t * 1e3),
             "turret_d   = %.1f;   // pd.GIMBAL_D" % (pd.GIMBAL_D * 1e3),
             "boom_d     = %.1f;   // pd.BOOM_D" % (pd.BOOM_D * 1e3),
             "boom_y     = %.1f;   // pd.BOOM_SPACING / 2" % (Y_BOOM * 1e3),
             "boom_z     = %.1f;   // loft.Z_BOOM" % (Z_BOOM * 1e3),
             "boom_x0    = %.1f;   // loft.X_BOOM_0" % (X_BOOM_0 * 1e3),
             "boom_x1    = %.1f;   // loft.X_BOOM_1" % (X_BOOM_1 * 1e3),
             "ht_x_le    = %.1f;   // loft.X_HT_LE" % (X_HT_LE * 1e3),
             "ht_chord   = %.1f;   // pd.C_HT" % (pd.C_HT * 1e3),
             "ht_t       = %.1f;   // pd.TC_TAIL x pd.C_HT" % (pd.TC_TAIL * pd.C_HT * 1e3),
             "vt_x_le    = %.1f;   // pd.X_TAIL_QC - 0.25 pd.C_VT" % ((pd.X_TAIL_QC - 0.25 * pd.C_VT) * 1e3),
             "vt_chord   = %.1f;   // pd.C_VT" % (pd.C_VT * 1e3),
             "vt_height  = %.1f;   // pd.B_VT" % (pd.B_VT * 1e3),
             "vt_t       = %.1f;   // pd.TC_TAIL x pd.C_VT" % (pd.TC_TAIL * pd.C_VT * 1e3),
             "prop_x     = %.1f;   // loft.X_PROP" % (X_PROP * 1e3),
             "prop_d     = %.1f;   // 2 x loft.R_PROP" % (2 * R_PROP * 1e3),
             "mast_x     = %.1f;   // loft.mast_geometry x" % (MAST["x"] * 1e3),
             "mast_y     = %.1f;   // loft.mast_geometry y" % (MAST["y"] * 1e3),
             "mast_d     = %.1f;   // pd.MAST_GIMBAL_D" % (pd.MAST_GIMBAL_D * 1e3),
             "show_prop_disc = true;", ""]
    # pod polyhedron from section rings
    pts, faces = [], []
    xs = [L_POD * i / SCAD_RINGS for i in range(SCAD_RINGS + 1)]
    for x in xs:
        a, b, zc, n = POD.section(x)
        if a <= 0.0:
            a = b = 1e-4
        ring = [(x * 1e3, y * 1e3, max(z, POD.z_belly) * 1e3) for y, z in superellipse(a, b, n, zc, SCAD_RING_PTS)]
        pts.extend(ring)
    m = SCAD_RING_PTS
    for i in range(SCAD_RINGS):
        for j in range(m):
            p0, p1 = i * m + j, i * m + (j + 1) % m
            q0, q1 = (i + 1) * m + j, (i + 1) * m + (j + 1) % m
            faces.append((p0, q0, q1))
            faces.append((p0, q1, p1))
    faces.append(tuple(range(m - 1, -1, -1)))                         # nose cap
    faces.append(tuple(range(SCAD_RINGS * m, (SCAD_RINGS + 1) * m)))   # tail cap
    lines.append("module pod() { polyhedron(points=[")
    lines.append(",".join("[%.1f,%.1f,%.1f]" % p for p in pts))
    lines.append("], faces=[")
    lines.append(",".join("[" + ",".join(str(i) for i in f) + "]" for f in faces))
    lines.append("], convexity=10); }")
    # wing polyhedron (starboard half; port mirrored)
    wpts, wfaces = [], []
    loop = loft.AIRFOIL_LOOP
    nl = len(loop)
    ss = [B / 2 * i / SCAD_WING_STATIONS for i in range(SCAD_WING_STATIONS + 1)]
    for s in ss:
        for xc, zc in loop:
            x, y, z = loft.wing_point(s, xc, zc)
            wpts.append((x * 1e3, y * 1e3, z * 1e3))
    for i in range(SCAD_WING_STATIONS):
        for j in range(nl):
            p0, p1 = i * nl + j, i * nl + (j + 1) % nl
            q0, q1 = (i + 1) * nl + j, (i + 1) * nl + (j + 1) % nl
            wfaces.append((p0, q1, q0))
            wfaces.append((p0, p1, q1))
    wfaces.append(tuple(range(nl)))
    wfaces.append(tuple(range((SCAD_WING_STATIONS + 1) * nl - 1, SCAD_WING_STATIONS * nl - 1, -1)))
    lines.append("module wing_half() { polyhedron(points=[")
    lines.append(",".join("[%.2f,%.2f,%.2f]" % p for p in wpts))
    lines.append("], faces=[")
    lines.append(",".join("[" + ",".join(str(i) for i in f) + "]" for f in wfaces))
    lines.append("], convexity=10); }")
    lines += ["",
              "module boom(side) { translate([boom_x0, side*boom_y, boom_z]) rotate([0,90,0]) cylinder(h=boom_x1-boom_x0, d=boom_d, $fn=32); }",
              "module fin(side) { translate([vt_x_le, side*boom_y - vt_t/2, boom_z]) linear_extrude(height=vt_height, scale=[0.45,1]) square([vt_chord, vt_t]); }",
              "module htail() { translate([ht_x_le, -boom_y, boom_z - ht_t/2]) cube([ht_chord, 2*boom_y, ht_t]); }",
              "module turret() { translate([turret_x, 0, turret_z]) sphere(d=turret_d, $fn=48); }",
              "module mast_gimbal(side) { translate([mast_x, side*mast_y, 0]) sphere(d=mast_d, $fn=24); }",
              "module prop_disc() { translate([prop_x, 0, 0]) rotate([0,90,0]) cylinder(h=2, d=prop_d, center=true, $fn=64); }",
              "",
              "pod();",
              "wing_half();",
              "mirror([0,1,0]) wing_half();",
              "boom(1); boom(-1); fin(1); fin(-1); htail(); turret(); mast_gimbal(1); mast_gimbal(-1);",
              "if (show_prop_disc) %prop_disc();",
              ""]
    return "\n".join(lines)


# ───────────────────────────────────────────── outputs
SHEET_BUILDERS = [sheet_ga, sheet_wing, sheet_pod, sheet_tail, sheet_sections]
OUTPUT_FILES = ("Fischer26E - DWG-01 General Arrangement.svg", "Fischer26E - DWG-02 Wing.svg", "Fischer26E - DWG-03 Pod.svg", "Fischer26E - DWG-04 Tail.svg",
                "Fischer26E - DWG-05 Sections.svg", "Fischer26E - Parametric Model.scad", "Fischer26E - Drawing Index.md")


def index_text(sheets):
    lines = [f"# Fischer 26E — drawing set index (revision {REV}, generated by fischer26e_dwg.py)", "",
             "TRL 2: these are analysis drawings generated from the package's numbers, not released manufacturing drawings. "
             "General tolerance ISO 2768-mK ASSUMED (R-DWG-1); the ply schedule is `lam`'s; joints are `sd`'s. A † on a sheet marks a dimension that "
             "rests on an ASSUMED symbol.", "",
             "| sheet | title | scale | symbols carried |", "|---|---|---|---|"]
    for sh in sheets:
        lines.append(f"| 26E-DWG-{sh.number} | {sh.title} | 1:{sh.scale:g} | {', '.join(sh.symbols)} |")
    lines += ["", f"`Fischer26E - Parametric Model.scad`: OpenSCAD source, {SCAD_RINGS} pod stations x {SCAD_RING_PTS} points, "
                  f"{SCAD_WING_STATIONS} wing stations per half on the SD7062 loop; every parameter named with its owning symbol.",
              "", OWNER_LINE, "", "Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved. (the package's licence line; see Fischer26E - Ownership, Licence and Export Control.md)."]
    return "\n".join(lines) + "\n"


def write_outputs():
    os.makedirs(OUT_DIR, exist_ok=True)
    sheets = [b() for b in SHEET_BUILDERS]
    for sh, name in zip(sheets, OUTPUT_FILES[:5]):
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
            f.write(sh.svg())
    with open(os.path.join(OUT_DIR, OUTPUT_FILES[5]), "w", encoding="utf-8") as f:
        f.write(scad_text())
    with open(os.path.join(OUT_DIR, OUTPUT_FILES[6]), "w", encoding="utf-8") as f:
        f.write(index_text(sheets))
    return sheets


REQUIREMENTS = [
    ("R-DWG-1", "programme", "The ASSUMED general tolerance (ISO 2768-mK, OML +/-1.0 mm, incidence +/-0.1 deg; note 1 on every sheet) "
                             "replaced by the shop's own scheme and per-feature tolerances before any part is cut."),
    ("R-DWG-2", "programme", "The .scad model imported into a surfacing CAD (FreeCAD/Onshape) and the OML re-lofted as "
                             "surfaces for tooling; the polyhedra here are faceted at the stated resolution."),
    ("R-DWG-3", "lam/dwg", "A ply-drop drawing per panel from lam's schedule, on the wing and pod sheets, before layup."),
]

ASSUMPTIONS = [
    ("sheet layout, scales, resolution", "presentation choices; every dimension is the owner's"),
    ("spar line at the section's maximum-thickness chord fraction", "sd sizes the spar depth as 0.86 x t_max; its chordwise station is drawn here at that point"),
    ("root-fitting and boom-bolt positions on the sheets", "illustrative spacing at the spar; the counts and sizes are sd's"),
]


def report():
    _hdr("0. SUMMARY — the drawing set")
    print(f"  {len(SHEET_BUILDERS)} sheets + 1 OpenSCAD source + index under out/dwg/; overall: span {mm(B)} mm, length {mm(L_OVERALL)} mm, "
          f"pod {mm(L_POD)} mm, {len(FRAMES)} pod frames, prop disc {mm(2 * R_PROP)} mm")
    _hdr("1. SHEETS")
    for b in SHEET_BUILDERS:
        sh = b()
        print(f"  26E-DWG-{sh.number}  1:{sh.scale:<4g} {sh.title}")
    _hdr("2. THE PARAMETRIC SOURCE")
    print(f"  {SCAD_RINGS} x {SCAD_RING_PTS} pod points, {SCAD_WING_STATIONS + 1} x {len(loft.AIRFOIL_LOOP)} wing points per half; "
          f"{len([l for l in scad_text().splitlines() if '// ' in l and '=' in l])} named parameters")
    _hdr("3. WHAT IS NOT ON THE SHEETS")
    print("  tolerances (R-DWG-1); surfaces for tooling (R-DWG-2); ply drops (R-DWG-3); the inboard systems routing (the ICD and `wire` carry it)")


def selfcheck(verbose=True):
    n = 0

    def ok(c, msg):
        nonlocal n
        n += 1
        if not c:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW bound to layer 1")
    sheets = [b() for b in SHEET_BUILDERS]
    for sh in sheets:
        s = sh.svg()
        ok(s.startswith("<svg") and s.rstrip().endswith("</svg>"), "well-formed SVG envelope")
        ok(s.count("<polygon") + s.count("<polyline") + s.count("<circle") + s.count("<line") > 10, "sheet has geometry")
        ok("nan" not in s and "inf" not in s, "no nan/inf on the sheet")
        ok(f"DWG {sh.number}" in s and f"SCALE 1:{sh.scale:g}" in s, "title block present")
    ok(mm(B) in sheets[0].svg() and mm(L_POD) in sheets[0].svg(), "GA carries the span and the pod length")
    ok(mm(C_ROOT) in sheets[1].svg() and mm(C_TIP) in sheets[1].svg(), "wing sheet carries the chords")
    ok(all(mm(x) in sheets[2].svg() for _l, x in FRAMES), "pod sheet carries every frame station")
    sc = scad_text()
    ok(f"span       = {B*1e3:.1f}" in sc and f"pod_length = {L_POD*1e3:.1f}" in sc, "scad parameters are the package's")
    ok(sc.count("polyhedron") == 2 and "module pod()" in sc and "module wing_half()" in sc, "scad has the two polyhedra")
    # polyhedron face indices in range
    n_pod_pts = (SCAD_RINGS + 1) * SCAD_RING_PTS
    ok(n_pod_pts == sc.split("module pod()")[1].split("], faces")[0].count("[") - 1, "pod point count matches (the list bracket excluded)")
    ok(abs(L_OVERALL - max(L_POD, X_BOOM_1, X_PROP + 0.02)) < 1e-12, "overall length is the longest component")
    ids = [r[0] for r in REQUIREMENTS]
    ok(len(ids) == len(set(ids)), "requirement ids unique")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


def main():
    print("FISCHER 26E — LAYER 3 `dwg`: THE DRAWING SET AND THE PARAMETRIC CAD SOURCE (revision 12)")
    report()
    write_outputs()
    _hdr("REQUIREMENTS")
    for t, ch, what in REQUIREMENTS:
        print(f"  {t} [{ch}] {what}")
    selfcheck()
    _hdr("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print(f"  wrote {len(OUTPUT_FILES)} files under out/dwg/")


if __name__ == "__main__":
    main()
