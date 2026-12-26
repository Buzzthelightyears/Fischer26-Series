#!/usr/bin/env python3
"""
Fischer 26E — OUTER MOULD LINE, SECTIONS, PACKAGING AND GEOMETRY, LAYER 3 (`loft`)
===================================================================================

Gives the package a shape. Layer 1 carries the pod as an equivalent diameter,
the wing as a planform and the booms as a diameter; nothing had been drawn.
Imports layer 1 (`fischer26e_pd.py`) and layer 2 (`fischer26e_sd.py`) and never
redefines a number that exists there. Closes R-PD-VOL and R-PD-FILLET, draws
the geometry R-PD-MAST, R-REC-5, R-INSTALL-9 and R-DYN-4 point at, and writes
the geometry files the rest of the package has been describing in prose.

WHAT THIS IS
------------
* THE LOFT. The pod is a stated family of superellipse sections
  |y/a|^n + |(z-z_c)/b|^n = 1 whose semi-axes, centre height and exponent run
  along x on monotone cubic (Fritsch-Carlson) curves written inline, from a
  blunt elliptic nose that carries the turret (rec's adopted landing, A-50:
  NO retract — the ball rides 55% proud through a belly aperture and the
  nose holds only its inboard cap; the retracted round station is drawn only
  if `rec`/`isr` adopt the retract), through a pack bay whose section is SOLVED as the least-area
  superellipse that holds layer 1's two-layer cell block plus its enclosure and
  insulation, under the wing carry-through, to a boat-tail that closes on the
  motor bulkhead. The wing is the SD7062 (coordinates typed ONCE below, from
  the UIUC database) on layer 1's planform, twist and dihedral, lofted as one
  closed surface tip to tip. Booms, fins and the horizontal tail follow
  layer 1's tail sizing; the Starlink fairing, the dome, the mast-gimbal pods
  and pylons and the turret are drawn at the stations layer 1 gives them, and
  moved — with the move printed — where they collide.
* PACKAGING. A deterministic bin-packer places every pod-internal row of
  pd.MASS_ITEMS as a stated box inside the inner mould line, capped by the wing
  root's lower surface; it reports what does not fit, the pod length at which
  everything does, the pack station that restores layer 1's CG, and the CG of
  the AS-PACKED aircraft across layer 1's six fits.
* CLEARANCES. Prop disc to booms and tail, the ground line at airbag contact
  in the canopy hang attitude and at rest, the wing-tip roll margin, the mast
  and the prop blade at touchdown, the turret's field of regard ray-traced
  against the loft.
* WHAT THE LOFT DOES TO THE DRAG. pd.drag_polar() is re-run with the
  mesh-integrated wetted areas and the loft's equivalent diameter substituted
  (module globals set and restored under a context manager), and the CD0,
  L/D and on-station deltas are printed.
* OUTPUTS under out/: out/Fischer26E - Loft Outer Mould Line.obj (closed triangle meshes, one object per
  component), out/Fischer26E - Pod Sections.dxf (every pod frame, wing root and tip),
  out/Fischer26E - Loft General Arrangement 3-View.svg, out/Fischer26E - Loft Inboard Profile.svg, out/Fischer26E - Pod Station Offsets.txt —
  written by main() only, byte-deterministic.

WHAT THIS IS NOT
----------------
Not a surfaced CAD model and not a tooling master: the sections are analytic,
the fillet is a constant-radius strip, and the mesh is a faceted
approximation whose area error is measured in selfcheck(). Not a CFD result:
the drag deltas are the layer-1 handbook build-up on better areas, not a new
method. The packer boxes are envelopes stated here, not vendor drawings.

METHOD AND SOURCES
------------------
Airfoil coordinates: SD7062 (14%), UIUC Airfoil Coordinates Database
(M. Selig), file sd7062.dat, as redistributed in the AeroSandbox 4.2.10 airfoil
database — CITED, typed once. Tail sections: NACA 4-digit symmetric thickness
law, Abbott & von Doenhoff eq. 6.2, at layer 1's TC_TAIL. Superellipse (Lamé)
area by the Gamma-function closed form. Monotone interpolation: Fritsch &
Carlson, SIAM J. Numer. Anal. 17 (1980). Mesh area and enclosed volume by the
triangle cross product and the divergence theorem; closure by the Euler
characteristic V - E + F = 2 per genus-0 component. Wing-body fillet as a
constant-radius concave strip (Hoerner, *Fluid-Dynamic Drag*, ch. 8, on
fillets as the cure for junction separation). Boat-tail angle limit from
Hoerner ch. 3. Drag: layer 1's Raymer ch. 12 build-up, unchanged in method.
Anything assumed rather than derived or cited is marked ASSUMED in the output
and listed at the end.

RE-BASELINE 2 (2026-09-28)
--------------------------
Layer 1 now carries this file's v1 outputs as CITED snapshots — D_POD_EQ, the
pod length rule (root chord + POD_AFT_OF_TE), the pod mass rule, a recovery
bay aft of the root TE — and moved the wing to X_LE_ROOT with the pack solved
hard against the turret well. The loft is re-drawn on that aircraft; the
section `RE-BASELINE 2 CONVERGENCE` compares each re-derived figure with the
snapshot, checks the built pack module against the kit face and the carry-
through and the recovery bay against rec's canopy on layer 1's own pod, and
the geometry files under out/ are regenerated. The insulation the pod houses
is env's adopted thickness (A-13); the other option is priced, not adopted.
"""
import math
import os
from owner_line import OWNER_LINE_SVG  # inventor and rights owner (rev 13c)
import fischer26e_pd as pd
import fischer26e_sd as sd

# Sibling layer-3 modules: optional, each with a fallback that works if it is
# absent, and every number taken from one is labelled with its source.
try:
    import fischer26e_rec as rec
    HAVE_REC = True
except Exception:            # pragma: no cover — fallback path
    rec = None
    HAVE_REC = False
try:
    import fischer26e_prop as prop
    HAVE_PROP = True
except Exception:            # pragma: no cover
    prop = None
    HAVE_PROP = False
try:
    import fischer26e_install as install
    HAVE_INSTALL = True
except Exception:            # pragma: no cover
    install = None
    HAVE_INSTALL = False
try:
    import fischer26e_env as env
    HAVE_ENV = True
except Exception:            # pragma: no cover
    env = None
    HAVE_ENV = False

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
S_REF = pd.S_REF
B_SPAN = pd.B_SPAN
MAC = pd.MAC
C_ROOT, C_TIP = pd.C_ROOT, pd.C_TIP
X_LE_ROOT = pd.X_LE_ROOT
X_TE_ROOT = pd.X_LE_ROOT + pd.C_ROOT
X_QC_ROOT = pd.X_LE_ROOT + 0.25 * pd.C_ROOT      # sweep 0 at c/4: the c/4 line is straight
INCIDENCE_RAD = math.radians(pd.INCIDENCE)
TWIST_RAD = math.radians(pd.TWIST)
DIHEDRAL_RAD = math.radians(pd.DIHEDRAL)
L_POD_L1 = pd.L_POD
D_POD_EQ_L1 = pd.D_POD_EQ
PROP_D_LOFT = prop.PROP_D if HAVE_PROP else pd.PROP_D
PROP_SRC = "prop (BEMT selection)" if HAVE_PROP else "layer 1 PROP_D"
R_TURRET = pd.GIMBAL_D / 2

# The two layer-1 rows whose stations this file moves, found by NAME so a
# renumbering upstream cannot point the packer at the wrong row.
ROW = {r[0]: r for r in pd.MASS_ITEMS}
POD_ROW = "fuselage pod"
PACK_ROW = "battery pack, as built"
assert POD_ROW in ROW and PACK_ROW in ROW, "layer 1's pod / pack rows not found by name"

# ───────────────────────────────────────────── 1. the SD7062, typed ONCE
# UIUC Airfoil Coordinates Database, sd7062.dat (Selig), Selig format: from the
# upper-surface trailing edge round the leading edge to the lower-surface
# trailing edge. CITED. Every other airfoil quantity in this file is computed
# from this table.
SD7062_XZ = (
    (1.00000, 0.0), (0.99652, 0.00057), (0.98634, 0.00242), (0.97004, 0.00571),
    (0.94818, 0.01036), (0.92127, 0.01615), (0.88967, 0.02289), (0.85381, 0.03049),
    (0.81427, 0.03885), (0.77166, 0.04778), (0.72662, 0.05702), (0.67973, 0.06626),
    (0.63154, 0.07517), (0.58254, 0.08347), (0.53322, 0.09089), (0.48402, 0.09723),
    (0.43540, 0.10229), (0.38779, 0.10592), (0.34159, 0.10801), (0.29720, 0.10846),
    (0.25496, 0.10722), (0.21521, 0.10428), (0.17825, 0.09965), (0.14432, 0.09340),
    (0.11363, 0.08562), (0.08637, 0.07647), (0.06269, 0.06616), (0.04272, 0.05491),
    (0.02650, 0.04300), (0.01410, 0.03081), (0.00562, 0.01871), (0.00103, 0.00711),
    (0.00027, -0.00327), (0.00425, -0.01115), (0.01414, -0.01701), (0.02991, -0.02205),
    (0.05099, -0.02623), (0.07710, -0.02948), (0.10798, -0.03179), (0.14328, -0.03319),
    (0.18265, -0.03367), (0.22570, -0.03327), (0.27199, -0.03206), (0.32105, -0.03010),
    (0.37238, -0.02747), (0.42547, -0.02426), (0.47979, -0.02064), (0.53477, -0.01680),
    (0.58975, -0.01295), (0.64403, -0.00927), (0.69692, -0.00593), (0.74768, -0.00307),
    (0.79557, -0.00079), (0.83990, 0.00087), (0.87998, 0.00189), (0.91518, 0.00230),
    (0.94491, 0.00216), (0.96864, 0.00163), (0.98593, 0.00092), (0.99646, 0.00027),
    (1.00000, 0.00000),
)
_I_LE = min(range(len(SD7062_XZ)), key=lambda i: SD7062_XZ[i][0])
_UPPER = sorted(SD7062_XZ[:_I_LE + 1])            # x ascending
_LOWER = sorted(SD7062_XZ[_I_LE:])


def _interp(tab, x):
    """Linear interpolation in a table of (x, y) with x ascending, clamped."""
    if x <= tab[0][0]:
        return tab[0][1]
    if x >= tab[-1][0]:
        return tab[-1][1]
    lo, hi = 0, len(tab) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if tab[mid][0] <= x:
            lo = mid
        else:
            hi = mid
    (x0, y0), (x1, y1) = tab[lo], tab[hi]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y0


def sd7062_upper(xc):
    return _interp(_UPPER, xc)


def sd7062_lower(xc):
    return _interp(_LOWER, xc)


def airfoil_properties(n=2000):
    """Thickness, its position, camber, section area and perimeter of the
    SD7062 from the table (per unit chord)."""
    tmax, xt, cmax, xcm, area = 0.0, 0.0, 0.0, 0.0, 0.0
    dx = 1.0 / n
    for i in range(n + 1):
        x = i * dx
        u, l_ = sd7062_upper(x), sd7062_lower(x)
        t = u - l_
        c = 0.5 * (u + l_)
        if t > tmax:
            tmax, xt = t, x
        if c > cmax:
            cmax, xcm = c, x
        w = 0.5 if i in (0, n) else 1.0
        area += w * t * dx
    per = sum(math.hypot(SD7062_XZ[i + 1][0] - SD7062_XZ[i][0],
                         SD7062_XZ[i + 1][1] - SD7062_XZ[i][1])
              for i in range(len(SD7062_XZ) - 1))
    return dict(tc=tmax, x_t=xt, camber=cmax, x_camber=xcm, area=area, perimeter=per)


AIRFOIL = airfoil_properties()
TC_TABLE = AIRFOIL["tc"]
XC_MAX_T_TABLE = AIRFOIL["x_t"]
AIRFOIL_AREA_FRAC = AIRFOIL["area"]               # section area / c^2
AIRFOIL_PERIM_FRAC = AIRFOIL["perimeter"]         # wetted perimeter / c
# The unique closed loop: the table's last point repeats its first.
AIRFOIL_LOOP = SD7062_XZ[:-1]


def naca_symmetric(tc, n_side=24):
    """NACA 4-digit symmetric thickness law (Abbott & von Doenhoff eq. 6.2),
    closed trailing edge (the -0.1036 coefficient). A loop in Selig order,
    cosine-spaced, the TE point shared."""
    def yt(x):
        return 5 * tc * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x
                         + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    xs = [0.5 * (1 - math.cos(math.pi * i / n_side)) for i in range(n_side + 1)]
    upper = [(x, yt(x)) for x in reversed(xs)]          # TE -> LE
    lower = [(x, -yt(x)) for x in xs[1:-1]]             # LE+ -> TE-
    return tuple(upper + lower)


TAIL_LOOP = naca_symmetric(pd.TC_TAIL)


# ───────────────────────────────────────────────── 2. numerical helpers
def pchip(xs, ys):
    """Monotone piecewise-cubic Hermite interpolant (Fritsch-Carlson). Returns
    f(x); clamped outside the knots."""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    for i in (0, n - 1):                      # end slopes kept shape-preserving
        j = 0 if i == 0 else n - 2
        if m[i] * d[j] <= 0:
            m[i] = 0.0
        elif abs(m[i]) > 3 * abs(d[j]):
            m[i] = 3 * d[j]

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = 0
        while xs[i + 1] < x:
            i += 1
        t = (x - xs[i]) / h[i]
        h00 = (1 + 2 * t) * (1 - t) ** 2
        h10 = t * (1 - t) ** 2
        h01 = t * t * (3 - 2 * t)
        h11 = t * t * (t - 1)
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f


def superellipse_area(a, b, n):
    """Area of |y/a|^n + |z/b|^n <= 1: 4ab Gamma(1+1/n)^2 / Gamma(1+2/n)."""
    return 4 * a * b * math.gamma(1 + 1 / n) ** 2 / math.gamma(1 + 2 / n)


def superellipse_pt(a, b, n, t):
    """Point on the superellipse at parameter t (rad)."""
    c, s = math.cos(t), math.sin(t)
    e = 2.0 / n
    return (a * math.copysign(abs(c) ** e, c), b * math.copysign(abs(s) ** e, s))


def superellipse_perimeter(a, b, n, m=720):
    pts = [superellipse_pt(a, b, n, 2 * math.pi * i / m) for i in range(m)]
    return sum(math.hypot(pts[(i + 1) % m][0] - pts[i][0], pts[(i + 1) % m][1] - pts[i][1])
               for i in range(m))


def inside_superellipse(y, z, a, b, n, tol=0.0):
    if a <= 0 or b <= 0:
        return False
    return abs(y / a) ** n + abs(z / b) ** n <= 1.0 + tol


def min_superellipse_for_rect(p, q, n):
    """Least-area superellipse of exponent n that holds the rectangle of half
    sizes (p, q) centred on it: Lagrange on (p/a)^n + (q/b)^n = 1 with ab
    minimum gives a = 2^(1/n) p, b = 2^(1/n) q."""
    k = 2 ** (1 / n)
    return k * p, k * q


class Patched:
    """Set module globals for the duration of a `with` block and restore them
    — the controlled way layer 1's functions are re-run on loft numbers."""

    def __init__(self, module, **attrs):
        self.module, self.attrs, self.saved = module, attrs, {}

    def __enter__(self):
        for k, v in self.attrs.items():
            self.saved[k] = getattr(self.module, k)
            setattr(self.module, k, v)
        return self

    def __exit__(self, *exc):
        for k, v in self.saved.items():
            setattr(self.module, k, v)
        return False


# ───────────────────────────────────────────────────── 3. triangle meshes
class Mesh:
    """A named triangle mesh. Vertices are (x, y, z) tuples, faces index
    triples with outward normals by the right-hand rule."""

    def __init__(self, name):
        self.name, self.v, self.f = name, [], []

    def add_v(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def tri(self, a, b, c):
        self.f.append((a, b, c))

    def euler(self):
        edges = set()
        for a, b, c in self.f:
            for e in ((a, b), (b, c), (c, a)):
                edges.add((min(e), max(e)))
        return len(self.v) - len(edges) + len(self.f), len(edges)

    def is_closed(self):
        """Every edge used exactly twice, once in each direction."""
        cnt = {}
        for a, b, c in self.f:
            for e in ((a, b), (b, c), (c, a)):
                cnt[e] = cnt.get(e, 0) + 1
        return all(cnt.get((e[1], e[0]), 0) == 1 and n_ == 1 for e, n_ in cnt.items())

    def tri_geom(self, face):
        a, b, c = (self.v[i] for i in face)
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        cr = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        area = 0.5 * math.sqrt(cr[0] ** 2 + cr[1] ** 2 + cr[2] ** 2)
        cen = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3)
        return area, cen, cr

    def area(self, keep=None):
        """Surface area; with `keep(centroid)` only the triangles it accepts."""
        tot = 0.0
        for f in self.f:
            A, cen, _ = self.tri_geom(f)
            if keep is None or keep(cen):
                tot += A
        return tot

    def volume(self):
        vol = 0.0
        for a, b, c in self.f:
            p, q, r = self.v[a], self.v[b], self.v[c]
            vol += (p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0])
                    + p[2] * (q[0] * r[1] - q[1] * r[0])) / 6.0
        return vol

    def centroid_area(self, keep=None):
        ax = ay = az = tot = 0.0
        for f in self.f:
            A, cen, _ = self.tri_geom(f)
            if keep is None or keep(cen):
                tot += A
                ax += A * cen[0]
                ay += A * cen[1]
                az += A * cen[2]
        return (ax / tot, ay / tot, az / tot) if tot > 0 else (0.0, 0.0, 0.0)

    def bbox(self):
        xs, ys, zs = zip(*self.v)
        return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def loft_rings(mesh, rings, apex0=None, apex1=None, cap0=False, cap1=False):
    """Close a sequence of equal-length vertex rings (lists of points, ordered
    counter-clockwise seen from +x, the loft axis running +x) into a solid.
    Each end is closed by an apex point or by a fan cap on the ring centroid."""
    m = len(rings[0])
    idx = [[mesh.add_v(p) for p in ring] for ring in rings]
    for k in range(len(rings) - 1):
        r0, r1 = idx[k], idx[k + 1]
        for i in range(m):
            j = (i + 1) % m
            mesh.tri(r0[i], r1[i], r1[j])
            mesh.tri(r0[i], r1[j], r0[j])
    for end, ring, apex, cap, sgn in ((0, idx[0], apex0, cap0, -1),
                                      (1, idx[-1], apex1, cap1, 1)):
        if apex is None and not cap:
            continue
        if apex is None:
            pts = rings[0] if end == 0 else rings[-1]
            apex = tuple(sum(p[k] for p in pts) / m for k in range(3))
        c = mesh.add_v(apex)
        for i in range(m):
            j = (i + 1) % m
            if sgn < 0:                       # wound to match the side faces
                mesh.tri(c, ring[i], ring[j])
            else:
                mesh.tri(c, ring[j], ring[i])
    return mesh


# ─────────────────────────────────────── 4. the pod: sections and their sizing
# Stated envelope rules. Each is a decision or a class figure, not a result.
POD_WALL_T = 0.004        # m, pod shell: 2 x 0.3 mm carbon skins on a 3 mm foam
#                           core, plus paint — ASSUMED (the 26-M's pod layup class)
PACK_ENCL_T = 0.003       # m, pack enclosure wall (2 carbon plies + heater film) — ASSUMED
ITEM_CLEAR = 0.005        # m, clearance between packed boxes and to the inner skin — ASSUMED
TURRET_CLEAR = 0.010      # m, ball to structure (its cap, or the whole ball if retracted) —
#                           ASSUMED (the figure `isr` states; not imported, to keep this file's run time)
FIT_TOL = 1e-9            # superellipse membership tolerance: the least-area section
#                           touches the pack's corners exactly, by construction
N_MID = 3.0               # superellipse exponent of the pack-bay section: a rounded
#                           box that holds a rectangular block — ASSUMED (a decision)
N_END = 2.0               # exponent at the turret station and the bulkhead: round
NOSE_TRANSITION = 0.15    # m, turret section to full section — ASSUMED (a fairing length)
BOATTAIL_DEG = 10.0       # deg, MEAN half-angle of the tail cone the loft is drawn to —
#                           ASSUMED; Hoerner ch. 3: boat-tails stay attached below
BOATTAIL_MAX_DEG = 15.0   # ~12-15 deg of local half-angle — the limit checked
D_BULKHEAD_LOFT = install.D_BULKHEAD if HAVE_INSTALL else 0.160
D_BULKHEAD_SRC = "install.D_BULKHEAD" if HAVE_INSTALL else "ASSUMED (install absent)"
WING_ROOT_CLEAR = 0.006   # m, root rib + skin under the wing's lower surface inside the pod — ASSUMED
HATCH_CLEAR = 0.015       # m, recovery hatch edge to the wing trailing edge — ASSUMED
POD_LENGTH_STEP = 0.01    # m, the pod-length search increment

# The cell block, from layer 1's own volume closure (two layers of cells vertical).
VOL_L1 = pd.volume_closure()
BLOCK_W = VOL_L1["cols"] * VOL_L1["pitch"]
BLOCK_L = VOL_L1["L2"]
BLOCK_H = VOL_L1["H2"]
BLOCK_FITS_L1 = VOL_L1["fits_2"]


def ins_options():
    """The pack insulation thicknesses the loft is asked to house: env's
    volume-limited adoption and env's unconstrained least-mass thickness.
    Falls back to install's placeholder if env is absent."""
    if HAVE_ENV:
        best = min(env.INS_TRADE_ROWS, key=lambda r: r["m_total"])
        return [("env adopted (volume-limited)", env.INS_T_ADOPTED, env.INS_TRADE_BEST["m_total"]),
                ("env least-mass, unconstrained", best["t"], best["m_total"])]
    t = install.INS_T if HAVE_INSTALL else POD_WALL_T
    return [("install placeholder", t, float("nan"))]


INS_OPTIONS = ins_options()


def pack_module_dims(t_ins):
    """Pack module outside dimensions (L, W, H): the cell block + insulation +
    enclosure on every face."""
    e = t_ins + PACK_ENCL_T
    return BLOCK_L + 2 * e, BLOCK_W + 2 * e, BLOCK_H + 2 * e


def max_section(t_ins):
    """Outer semi-axes (a, b) of the pack-bay section: the least-area
    superellipse of exponent N_MID that holds the pack module with ITEM_CLEAR,
    plus the wall."""
    _, W, H = pack_module_dims(t_ins)
    a_in, b_in = min_superellipse_for_rect(W / 2 + ITEM_CLEAR, H / 2 + ITEM_CLEAR, N_MID)
    return a_in + POD_WALL_T, b_in + POD_WALL_T


# A-50 (revision 3): the turret decision is `rec`'s (from isr.TURRET_RETRACTS).
TURRET_RETRACTS_LOFT = bool(rec.TURRET_RETRACTS) if HAVE_REC else False
TURRET_RETRACTS_SRC = "rec.TURRET_RETRACTS (A-50)" if HAVE_REC else "FALLBACK False (rec absent)"
# The proud ball's centre sits (GIMBAL_EXPOSED - 1/2) D below the belly line (layer 1).
D_BALL_BELOW_BELLY = (pd.GIMBAL_EXPOSED - 0.5) * pd.GIMBAL_D


def proud_cap_ellipse(n_ab=400, n_th=180):
    """Least-area ellipse (n = 2) centred ON the belly line whose upper half
    holds the proud ball's inboard cap (the ball + TURRET_CLEAR above the belly
    line): inner semi-axes (a, b). A deterministic grid search on a with the
    least b each a needs over the cap's arc."""
    rho = R_TURRET + TURRET_CLEAR
    d = D_BALL_BELOW_BELLY
    w = math.sqrt(max(0.0, rho * rho - d * d))           # cap half-chord on the belly line
    th0 = math.asin(max(-1.0, min(1.0, d / rho)))        # arc from the belly line to the crown
    arc = [(rho * math.cos(th0 + (0.5 * math.pi - th0) * k / n_th),
            rho * math.sin(th0 + (0.5 * math.pi - th0) * k / n_th) - d) for k in range(n_th + 1)]
    best = None
    for i in range(1, n_ab + 1):
        a = w * (1 + 0.5 * i / n_ab)
        b = max(z / math.sqrt(1 - (y / a) ** 2) for y, z in arc if z > 0)
        if best is None or a * b < best[0] * best[1] - 1e-15:
            best = (a, b)
    return best[0], best[1], w, rho - d


def turret_section():
    """Outer semi-axes and centre offset above the belly line (a, b, dz) of
    the turret station. Retract adopted: the round station around the whole
    ball + clearance + wall, sitting on the belly line. No retract (A-50, the
    adopted case): the ball rides proud through an aperture on the belly line,
    so the station is the least-area ellipse centred ON the belly line that
    holds the cap above it + the wall; the pod below the belly line is clipped
    flat (the ball closes the aperture and its drag is pd's turret term)."""
    if TURRET_RETRACTS_LOFT:
        r = R_TURRET + TURRET_CLEAR + POD_WALL_T
        return r, r, r
    a_i, b_i, _, _ = proud_cap_ellipse()
    return a_i + POD_WALL_T, b_i + POD_WALL_T, 0.0


def clipped_area(a, b, zc, n, floor, m=400):
    """Area of the superellipse section above z = floor (the flat belly)."""
    if a <= 0 or b <= 0:
        return 0.0
    if zc - b >= floor - 1e-12:
        return superellipse_area(a, b, n)
    z0, z1 = max(floor, zc - b), zc + b
    if z1 <= z0:
        return 0.0
    dz = (z1 - z0) / m
    A = 0.0
    for k in range(m):
        u = 1 - abs((z0 + (k + 0.5) * dz - zc) / b) ** n
        A += 2 * a * max(0.0, u) ** (1 / n) * dz
    return A


def clipped_ring(a, b, zc, n, floor, m):
    """m points (y, z) round the section with z clipped to the flat belly."""
    out = []
    for i in range(m):
        y, z = superellipse_pt(a, b, n, 2 * math.pi * i / m)
        out.append((y, max(zc + z, floor)))
    return out


def clipped_perimeter(a, b, zc, n, floor, m=720):
    if a <= 0 or b <= 0:
        return 0.0
    if zc - b >= floor - 1e-12:
        return superellipse_perimeter(a, b, n, m)
    pts = clipped_ring(a, b, zc, n, floor, m)
    return sum(math.hypot(pts[(i + 1) % m][0] - pts[i][0], pts[(i + 1) % m][1] - pts[i][1])
               for i in range(m))


class Pod:
    """The pod loft for a given insulation thickness and length. Sections are
    evaluated on demand and tabulated on a fine grid for the packer."""

    GRID = 0.002          # m, the tabulation pitch

    def __init__(self, t_ins, L):
        self.t_ins, self.L = t_ins, L
        self.a_max, self.b_max = max_section(t_ins)
        self.a_t, self.b_t, dz_t = turret_section()
        self.r_t = math.sqrt(self.a_t * self.b_t)        # equivalent radius (report only)
        self.z_belly = -self.b_max                       # a flat belly line: the pod is clipped to it
        self.z_floor_in = self.z_belly + POD_WALL_T      # the inner floor it sets
        self.zc_t = self.z_belly + dz_t                  # the turret station sits on it
        self.x_t = pd.X_GIMBAL
        self.x_full = pd.X_GIMBAL + NOSE_TRANSITION
        r_b = D_BULKHEAD_LOFT / 2
        self.r_b = r_b
        self.zc_b = self._thrust_line_z()
        taper = max((self.a_max - r_b), (self.b_max - r_b)) / math.tan(math.radians(BOATTAIL_DEG))
        self.x_taper = max(self.x_full + ITEM_CLEAR, L - taper)
        xs = [self.x_t, self.x_full, self.x_taper, L]
        self.fa = pchip(xs, [self.a_t, self.a_max, self.a_max, r_b])
        self.fb = pchip(xs, [self.b_t, self.b_max, self.b_max, r_b])
        self.fz = pchip(xs, [self.zc_t, 0.0, 0.0, self.zc_b])
        self.fn = pchip(xs, [N_END, N_MID, N_MID, N_END])
        self._tab()

    @staticmethod
    def _thrust_line_z():
        """The bulkhead is centred on layer 1's motor z (the thrust line)."""
        return ROW["motor + ESC + propeller + mount"][3]

    def section(self, x):
        """(a, b, zc, n) outer, at station x."""
        if x <= 0.0:
            return 0.0, 0.0, self.zc_t, N_END
        if x < self.x_t:
            s = math.sqrt(max(0.0, 1 - (1 - x / self.x_t) ** 2))     # elliptic nose
            return self.a_t * s, self.b_t * s, self.zc_t, N_END
        if x > self.L:
            return 0.0, 0.0, self.zc_b, N_END
        return self.fa(x), self.fb(x), self.fz(x), self.fn(x)

    def inner(self, x):
        a, b, zc, n = self.section(x)
        return max(0.0, a - POD_WALL_T), max(0.0, b - POD_WALL_T), zc, n

    def _tab(self):
        n = int(self.L / self.GRID) + 1
        self.tab = [self.inner(i * self.GRID) + (wing_cap_tab(i * self.GRID),) for i in range(n + 1)]

    def tab_at(self, x):
        i = int(round(x / self.GRID))
        return self.tab[max(0, min(len(self.tab) - 1, i))]

    def contains(self, p):
        x, y, z = p
        if not (0.0 <= x <= self.L):
            return False
        if z < self.z_belly:
            return False
        a, b, zc, n = self.section(x)
        return inside_superellipse(y, z - zc, a, b, n)

    def box_fits(self, x0, x1, hw, z0, z1, n_samp=6):
        """Does the box [x0,x1] x [-hw,hw] x [z0,z1] sit inside the inner mould
        line with ITEM_CLEAR, and under the wing root's lower surface?"""
        if x0 < 0 or x1 > self.L:
            return False
        for k in range(n_samp + 1):
            x = x0 + (x1 - x0) * k / n_samp
            a, b, zc, n, cap = self.tab_at(x)
            if z1 + ITEM_CLEAR > cap + FIT_TOL or z0 - ITEM_CLEAR < self.z_floor_in - FIT_TOL:
                return False
            for zz in (z0 - ITEM_CLEAR, z1 + ITEM_CLEAR):
                if not inside_superellipse(hw + ITEM_CLEAR, zz - zc, a, b, n, FIT_TOL):
                    return False
        return True

    def z_limits(self, x):
        """Inner floor and ceiling on the centreline at x."""
        a, b, zc, n, cap = self.tab_at(x)
        return max(zc - b, self.z_floor_in), min(zc + b, cap)

    def area(self, x):
        a, b, zc, n = self.section(x)
        return clipped_area(a, b, zc, n, self.z_belly) if a > 0 else 0.0

    def perimeter(self, x):
        a, b, zc, n = self.section(x)
        return clipped_perimeter(a, b, zc, n, self.z_belly) if a > 0 else 0.0

    def volume_analytic(self, m=600):
        dx = self.L / m
        return sum(self.area((i + 0.5) * dx) for i in range(m)) * dx

    def max_local_boattail_deg(self, m=400):
        """Largest local half-angle of the side and top/bottom lines on the tail cone."""
        worst = 0.0
        x0 = self.x_taper
        dx = (self.L - x0) / m
        for i in range(m):
            xa, xb = x0 + i * dx, x0 + (i + 1) * dx
            sa, sb = self.section(xa), self.section(xb)
            for da in (sa[0] - sb[0], (sa[1] + sa[2]) - (sb[1] + sb[2]), (sa[1] - sa[2]) - (sb[1] - sb[2])):
                worst = max(worst, math.degrees(math.atan2(abs(da), dx)))
        return worst


# ─────────────────────────────────────────────────────────── 5. the wing
def wing_chord(s):
    """Chord at span coordinate s (m, along the dihedral line from the centreline)."""
    eta = min(1.0, abs(s) / (B_SPAN / 2))
    return C_ROOT * (1 - (1 - pd.TAPER) * eta)


def wing_twist(s):
    """Section incidence (rad): layer 1's root incidence plus linear washout."""
    eta = min(1.0, abs(s) / (B_SPAN / 2))
    return INCIDENCE_RAD + TWIST_RAD * eta


def wing_point(s, xc, zc_air, twist=None, chord=None):
    """3-D point of the airfoil coordinate (xc, zc_air) at span coordinate s
    (negative s is the port wing). Twist is about the quarter chord, positive
    nose-up; dihedral rotates the section plane about x."""
    c = wing_chord(s) if chord is None else chord
    th = wing_twist(s) if twist is None else twist
    dx = (xc - 0.25) * c
    dz = zc_air * c
    X = X_QC_ROOT + dx * math.cos(th) + dz * math.sin(th)
    nloc = -dx * math.sin(th) + dz * math.cos(th)
    side = 1.0 if s >= 0 else -1.0
    Y = side * (abs(s) * math.cos(DIHEDRAL_RAD) - nloc * math.sin(DIHEDRAL_RAD))
    Z = pd.Z_WING + abs(s) * math.sin(DIHEDRAL_RAD) + nloc * math.cos(DIHEDRAL_RAD)
    return (X, Y, Z)


def wing_local(p):
    """Inverse of wing_point: (s, xc, zc_air) of a 3-D point."""
    X, Y, Z = p
    ya, dz0 = abs(Y), Z - pd.Z_WING
    s = ya * math.cos(DIHEDRAL_RAD) + dz0 * math.sin(DIHEDRAL_RAD)
    nloc = -ya * math.sin(DIHEDRAL_RAD) + dz0 * math.cos(DIHEDRAL_RAD)
    c, th = wing_chord(s), wing_twist(s)
    dx = X - X_QC_ROOT
    xr = dx * math.cos(th) - nloc * math.sin(th)
    zr = dx * math.sin(th) + nloc * math.cos(th)
    return s, xr / c + 0.25, zr / c


def inside_wing(p):
    s, xc, za = wing_local(p)
    if s > B_SPAN / 2 or not (0.0 <= xc <= 1.0):
        return False
    return sd7062_lower(xc) <= za <= sd7062_upper(xc)


def root_lower_z(x):
    """z of the wing's lower surface on the centreline at station x (the
    carry-through's underside), or +inf where the wing does not cover x."""
    if not (X_LE_ROOT <= x <= X_TE_ROOT + 0.05 * C_ROOT):
        return float("inf")
    lo, hi = 0.0, 1.0
    for _ in range(50):                     # the rotated lower surface is monotone in x
        mid = 0.5 * (lo + hi)
        if wing_point(0.0, mid, sd7062_lower(mid))[0] < x:
            lo = mid
        else:
            hi = mid
    xc = 0.5 * (lo + hi)
    return wing_point(0.0, xc, sd7062_lower(xc))[2]


def root_upper_z(x):
    lo, hi = 0.0, 1.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if wing_point(0.0, mid, sd7062_upper(mid))[0] < x:
            lo = mid
        else:
            hi = mid
    xc = 0.5 * (lo + hi)
    return wing_point(0.0, xc, sd7062_upper(xc))[2]


X_TE_ROOT_ROT = wing_point(0.0, 1.0, 0.0)[0]      # the TE's x after incidence
X_LE_ROOT_ROT = min(wing_point(0.0, x, z)[0] for x, z in AIRFOIL_LOOP)


def wing_cap(x):
    """The ceiling the wing root imposes on the pod interior at station x."""
    z = root_lower_z(x)
    return z - WING_ROOT_CLEAR if math.isfinite(z) else float("inf")


_CAP_TAB = {}


def wing_cap_tab(x):
    """wing_cap() on the pod's tabulation grid, memoised (it is L-independent)."""
    k = int(round(x / Pod.GRID))
    if k not in _CAP_TAB:
        _CAP_TAB[k] = wing_cap(k * Pod.GRID)
    return _CAP_TAB[k]


# ───────────────────────────────────────────────────────── 6. the packer
# Every pod-internal row of pd.MASS_ITEMS gets an envelope. Envelopes are
# stated here (ASSUMED unless a source is named) and are boxes: the packer is
# a deterministic first-fit search outward from the station layer 1 gives.
AVIONICS_BOX = (0.14, 0.11, 0.06)       # m L x W x H: Orin Nano Super carrier + heatsink, FC,
#                                         GNSS, air data on one tray — ASSUMED
ESC_BOX = ((install.HS_L if HAVE_INSTALL else 0.085), (install.HS_W_SINK if HAVE_INSTALL else 0.045),
           0.040)                       # m; footprint from install's heatsink, 40 mm tall — ASSUMED
ESC_SRC = "install.HS_L x HS_W_SINK, the sized sink" if HAVE_INSTALL else "ASSUMED (install absent)"
BAG_STOW_DENSITY = 300.0   # kg/m^3, folded coated-nylon bag + blower in its pouch — ASSUMED
#                            (the same class as a hand-packed canopy)
CANOPY_PACK_DENSITY = rec.PACK_DENSITY if HAVE_REC else 320.0   # kg/m^3 — Knacke ch. 6
CANOPY_DENSITY_SRC = "rec.PACK_DENSITY (Knacke ch. 6)" if HAVE_REC else "Knacke ch. 6, 20 lb/ft^3 (rec absent)"
REC_ROW = "recovery system (canopy, bag, airbag)"
if HAVE_REC:
    # the packed textile and hardware that go in the bay: rec's parachute
    # assembly less the hatch, release and sequencer, which are structure/avionics
    M_CANOPY_PACKED = rec.REC["m_para"] - rec.HATCH_MASS - rec.RELEASE_MASS - rec.SEQUENCER_MASS
    M_AIRBAG_STOWED = rec.REC["m_bag"]
    # the turret-station item IN rec's adopted row: the crush block under the proud
    # ball (A-50, no retract) or the retract mechanism if rec adopts it
    M_TURRET_STN = rec.M_TURRET_STATION
    REC_SPLIT = (rec.REC["m_para"] / rec.M_REC, M_AIRBAG_STOWED / rec.M_REC, M_TURRET_STN / rec.M_REC)
    X_BAG_PREF = rec.X_BAG
else:
    M_CANOPY_PACKED = ROW[REC_ROW][1]
    M_AIRBAG_STOWED = 0.0
    M_TURRET_STN = 0.0
    REC_SPLIT = (1.0, 0.0, 0.0)
    X_BAG_PREF = pd.X_PACK_C
V_CANOPY = M_CANOPY_PACKED / CANOPY_PACK_DENSITY          # m^3
V_AIRBAG = M_AIRBAG_STOWED / BAG_STOW_DENSITY             # m^3
V_BAY_L1 = rec.bay_volume()[0] if HAVE_REC else float("nan")   # m^3, the bay layer 1 drew
CANOPY_FILL = 0.85            # fraction of the free inner section a hand-packed
#                               deployment bag occupies in a curved bay — ASSUMED
BULKHEAD_CLEAR = 0.020        # m kept free ahead of the motor bulkhead (mount backing,
#                               phase leads) — ASSUMED
AIRBAG_SHAPE = (0.70, 0.30)   # stowed bag: fraction of inner width, of inner height — ASSUMED
X_STEP = 0.005                # m, the packer's search step


class Box:
    def __init__(self, name, x0, L, hw, z0, z1, mass=0.0):
        self.name, self.x0, self.L, self.hw, self.z0, self.z1, self.mass = name, x0, L, hw, z0, z1, mass
        self.cx = None          # centroid overrides for a soft-filled item
        self.cz = None
        self.vol = L * 2 * hw * (z1 - z0)

    @property
    def x1(self):
        return self.x0 + self.L

    @property
    def xc(self):
        return self.x0 + 0.5 * self.L if self.cx is None else self.cx

    @property
    def zc(self):
        return 0.5 * (self.z0 + self.z1) if self.cz is None else self.cz

    def overlaps(self, o, gap=ITEM_CLEAR):
        return (self.x0 < o.x1 + gap and o.x0 < self.x1 + gap
                and self.z0 < o.z1 + gap and o.z0 < self.z1 + gap
                and -self.hw < o.hw + gap and -o.hw < self.hw + gap)


def _z_modes(pod, x0, x1, H, modes, hw=0.0):
    """Candidate (z0, z1) for a box of height H and half-width hw over
    [x0, x1]: resting as low as its corners allow, as high, or on the axis."""
    fl, ce = -float("inf"), float("inf")
    for x in (x0, 0.5 * (x0 + x1), x1):
        a, b, zc, n, cap = pod.tab_at(x)
        y = hw + ITEM_CLEAR
        if a <= y:
            return []
        h = b * (1 - (y / a) ** n) ** (1 / n)          # half-height of the section at |y|
        fl = max(fl, zc - h + ITEM_CLEAR, pod.z_floor_in + ITEM_CLEAR)
        ce = min(ce, zc + h - ITEM_CLEAR, cap - ITEM_CLEAR)
    out = []
    for m in modes:
        if m == "floor":
            z0 = fl
        elif m == "ceiling":
            z0 = ce - H
        else:                     # centred on the pod axis
            z0 = -0.5 * H
        out.append((z0, z0 + H))
    return out


def place(pod, placed, name, L, W, H, x_pref, modes, mass=0.0, x_min=0.0, x_max=None,
          fixed=False, top_open=False):
    """First fit, searching outward from x_pref (the box's centre station)."""
    x_max = pod.L if x_max is None else x_max
    offsets = [0.0] if fixed else [0.0] + [s * k * X_STEP for k in range(1, int(pod.L / X_STEP) + 2)
                                           for s in (1, -1)]
    for off in offsets:
        x0 = x_pref + off - 0.5 * L
        if x0 < x_min or x0 + L > x_max:
            continue
        for z0, z1 in _z_modes(pod, x0, x0 + L, H, modes, 0.5 * W):
            if not pod.box_fits(x0, x0 + L, 0.5 * W, z0, z1):
                continue
            b = Box(name, x0, L, 0.5 * W, z0, z1, mass)
            if any(b.overlaps(o) for o in placed):
                continue
            if top_open and any(o.x0 < b.x1 and b.x0 < o.x1 and o.z0 >= b.z1 - 1e-12 for o in placed):
                continue
            return b
    return None


TURRET_BOX_NAME = ("turret (retracted ball + clearance)" if TURRET_RETRACTS_LOFT
                   else "turret (proud ball: inboard cap + clearance)")


def turret_box(pod):
    """The reserved turret slab: the whole retracted ball + clearance through
    the round station, or — the ball riding proud (A-50) — its cap above the
    belly aperture + clearance."""
    rc = R_TURRET + TURRET_CLEAR
    if TURRET_RETRACTS_LOFT:
        ai = pod.inner(pod.x_t)[0]
        return Box(TURRET_BOX_NAME, pod.x_t - rc, 2 * rc, rc, pod.zc_t - ai, pod.zc_t + ai, 0.0)
    w = math.sqrt(max(0.0, rc * rc - D_BALL_BELOW_BELLY ** 2))
    return Box(TURRET_BOX_NAME, pod.x_t - rc, 2 * rc, w, pod.z_belly, pod.z_belly + rc - D_BALL_BELOW_BELLY, 0.0)


def pack_pod(pod, x_pack):
    """Place every pod-internal item. Returns (boxes, not_fitted)."""
    placed, missing = [], []
    placed.append(turret_box(pod))
    Lp, Wp, Hp = pack_module_dims(pod.t_ins)
    pk = place(pod, placed, "battery pack module", Lp, Wp, Hp, x_pack, ("centre", "floor"),
               mass=ROW[PACK_ROW][1], fixed=True)
    if pk is None:
        missing.append(("battery pack module", Lp, Wp, Hp))
    else:
        placed.append(pk)
    a_in, b_in = pod.a_max - POD_WALL_T, pod.b_max - POD_WALL_T
    # the landing airbag, stowed on the belly nearest rec's station
    if V_AIRBAG > 0:
        W, H = AIRBAG_SHAPE[0] * 2 * a_in, AIRBAG_SHAPE[1] * 2 * b_in
        ab = place(pod, placed, "landing airbag (stowed) + blower", V_AIRBAG / (W * H), W, H,
                   X_BAG_PREF, ("floor",))
        if ab is None:
            missing.append(("landing airbag (stowed) + blower", V_AIRBAG, 0, 0))
        else:
            placed.append(ab)
    av = place(pod, placed, "avionics tray (Jetson, FC, GNSS, air data)", *AVIONICS_BOX,
               pd.X_AVIONICS, ("ceiling", "centre", "floor"))
    if av is None:
        missing.append(("avionics tray", *AVIONICS_BOX))
    else:
        placed.append(av)
    x_esc = pod.L - (pd.L_POD - pd.X_ESC)             # same offset from the bulkhead as layer 1
    es = place(pod, placed, "ESC + heatsink", *ESC_BOX, x_esc, ("floor", "centre"))
    if es is None:
        missing.append(("ESC + heatsink", *ESC_BOX))
    else:
        placed.append(es)
    # the recovery canopy: soft-filled aft of the wing trailing edge, under a
    # dorsal hatch (the wing covers the crown from X_LE to X_TE)
    cb = soft_fill(pod, placed, "recovery canopy + pilot + bag", V_CANOPY,
                   X_TE_ROOT_ROT + HATCH_CLEAR, pod.L - BULKHEAD_CLEAR)
    if cb is None:
        missing.append(("recovery canopy + pilot + bag", V_CANOPY, 0, 0))
    else:
        placed.append(cb)
    return placed, missing


def free_area(pod, placed, x):
    """Inner section area at x not taken by placed boxes (with clearance) or
    by the wing root above the cap."""
    a, b, zc, n, cap = pod.tab_at(x)
    if a <= 0:
        return 0.0
    A = clipped_area(a, b, zc, n, pod.z_floor_in)
    if math.isfinite(cap) and cap < zc + b:
        # the slice above the cap, by a strip sum over z
        m = 40
        top = zc + b
        dz = (top - cap) / m
        for k in range(m):
            z = cap + (k + 0.5) * dz
            u = 1 - abs((z - zc) / b) ** n
            A -= 2 * a * max(0.0, u) ** (1 / n) * dz
    for o in placed:
        if o.x0 - ITEM_CLEAR <= x <= o.x1 + ITEM_CLEAR:
            A -= (2 * o.hw + 2 * ITEM_CLEAR) * (o.z1 - o.z0 + 2 * ITEM_CLEAR)
    return max(0.0, A)


def soft_fill(pod, placed, name, V, x_start, x_end):
    """March aft from x_start filling CANOPY_FILL of the free section until the
    volume V is housed. Returns a Box spanning the bay with its volume
    centroid, or None if the bay runs into x_end first."""
    dx = Pod.GRID
    vol, mx, x = 0.0, 0.0, x_start
    while vol < V:
        if x + dx > x_end:
            return None
        dv = CANOPY_FILL * free_area(pod, placed, x + 0.5 * dx) * dx
        vol += dv
        mx += dv * (x + 0.5 * dx)
        x += dx
    a0 = pod.tab_at(x_start)
    fl, ce = pod.z_limits(0.5 * (x_start + x))
    b = Box(name, x_start, x - x_start, a0[0], fl, ce, 0.0)
    b.cx = mx / vol
    b.cz = 0.5 * (fl + ce)
    b.vol = vol
    return b


def box_named(boxes, key):
    return next((b for b in boxes if b.name.startswith(key)), None)


# ─────────────────────────────────────── 7. dorsal externals: Starlink, dome
STARLINK_MOUNT_H = 0.010   # m, standoff under the terminal — ASSUMED
STARLINK_RAMP = 3.0        # fairing ramp length / fairing height, each end — ASSUMED
#                            (Hoerner ch. 8: a faired protuberance wants >= 3:1)
LE_GAP = 0.020             # m, fairing tail to the wing leading edge — ASSUMED
DOME_BASE_H = 0.010        # m, dome pedestal — ASSUMED
STARLINK_SKY_ELEV = 40.0   # deg: the ~100 deg clear-sky cone pd cites (Starlink FoV spec)
#                            is +/-50 deg from zenith, i.e. elevation >= 40 deg


def starlink_station(pod):
    """The Starlink fairing on the crown ahead of the wing: layer 1's station,
    moved forward if its aft ramp would run into the wing leading edge."""
    h_f = pd.STARLINK_T + STARLINK_MOUNT_H
    ramp = STARLINK_RAMP * h_f
    x_max = X_LE_ROOT_ROT - LE_GAP - ramp - 0.5 * pd.STARLINK_L
    x = min(pd.X_STARLINK, x_max)
    a, b, zc, n = pod.section(x)
    z_base = zc + b
    z_c = z_base + STARLINK_MOUNT_H + 0.5 * pd.STARLINK_T
    z_top = z_base + h_f
    # the aft sky mask: the wing root's upper surface seen from the terminal's top face
    mask = 0.0
    xa = x + 0.5 * pd.STARLINK_L
    for k in range(1, 201):
        xc = k / 200
        p = wing_point(0.0, xc, sd7062_upper(xc))
        if p[0] > xa:
            mask = max(mask, math.degrees(math.atan2(p[2] - z_top, p[0] - xa)))
    return dict(x=x, x_l1=pd.X_STARLINK, moved=x - pd.X_STARLINK, z=z_c, z_base=z_base,
                z_top=z_top, ramp=ramp, x0=x - 0.5 * pd.STARLINK_L - ramp,
                x1=x + 0.5 * pd.STARLINK_L + ramp, mask_aft=mask, h_f=h_f,
                gap_le=X_LE_ROOT_ROT - (x + 0.5 * pd.STARLINK_L + ramp),
                gap_le_l1=X_LE_ROOT_ROT - (pd.X_STARLINK + 0.5 * pd.STARLINK_L))


def dome_station(pod, canopy):
    """The dorsal dome: layer 1's station if it is clear of the recovery hatch
    and on the pod; otherwise the feasible candidate nearest it."""
    r = 0.5 * pd.DOME_D
    cands = []
    h0, h1 = (canopy.x0, canopy.x1) if canopy is not None else (pod.L, pod.L)

    def clear_of_hatch(x):
        return x + r + ITEM_CLEAR <= h0 or x - r - ITEM_CLEAR >= h1

    x = pd.X_DOME
    if x - r >= X_TE_ROOT_ROT and x + r <= pod.L and clear_of_hatch(x):
        cands.append(("layer-1 station, pod crown", x, pod.section(x)[2] + pod.section(x)[1]))
    x = h1 + ITEM_CLEAR + r
    if x + r <= pod.L:
        cands.append(("aft of the recovery hatch, pod crown", x, pod.section(x)[2] + pod.section(x)[1]))
    x = X_TE_ROOT_ROT - r - HATCH_CLEAR
    cands.append(("wing centre-section upper surface", x, root_upper_z(x)))
    name, x, zb = min(cands, key=lambda c: abs(c[1] - pd.X_DOME))
    return dict(where=name, x=x, moved=x - pd.X_DOME, z_base=zb,
                z=zb + DOME_BASE_H + 0.5 * pd.DOME_H, clear_l1=clear_of_hatch(pd.X_DOME),
                prop_gap_l1=(pod.L + (pd.X_MOTOR - pd.L_POD)) - (pd.X_DOME + r))


# Tail geometry, from layer 1's sizing
Y_BOOM = pd.BOOM_SPACING / 2


def boom_z():
    """Boom axis height: through the wing box at the spar (x/c 0.25) at the boom
    station — a decision (booms that pass through the wing, not under it)."""
    s = Y_BOOM / math.cos(DIHEDRAL_RAD)
    return wing_point(s, 0.25, 0.5 * (sd7062_upper(0.25) + sd7062_lower(0.25)))[2]


Z_BOOM = boom_z()
Z_BOOM_L1 = 0.5 * pd.Z_TAIL                         # layer 1's row z for booms + tail


# ─────────────────────────────────────── 8. the as-packed weight statement
def pod_shell_centroid(pod, m=100):
    """Perimeter-weighted centroid of the pod shell (x, z), memoised on the pod."""
    if getattr(pod, "_cent", None) is None:
        dx = pod.L / m
        sw = sx = sz = 0.0
        for i in range(m):
            x = (i + 0.5) * dx
            a, b, zc, n = pod.section(x)
            p = clipped_perimeter(a, b, zc, n, pod.z_belly, 64) if a > 0 else 0.0
            sw += p
            sx += p * x
            sz += p * zc
        pod._cent = (sx / sw, sz / sw)
    return pod._cent


def layout_l1():
    """Layer 1's own arms dressed as a layout — fed to rows_as_packed() it must
    reproduce pd.statement() exactly (selfcheck)."""
    r_mot = ROW["motor + ESC + propeller + mount"]
    return dict(L=pd.L_POD, dL=0.0, pod_c=(ROW[POD_ROW][2], ROW[POD_ROW][3]),
                pack=(pd.X_PACK_C, pd.Z_PACK), esc=(r_mot[2], r_mot[3]),
                # layer 1's recovery row carries its own split centroid (pd.X_REC_ROW, A-51):
                # all three parts at that point reproduce it whatever the split
                canopy=(ROW[REC_ROW][2], ROW[REC_ROW][3]), bag=(ROW[REC_ROW][2], ROW[REC_ROW][3]),
                turret_stn=(ROW[REC_ROW][2], ROW[REC_ROW][3]), avionics=(pd.X_AVIONICS, ROW[
                    "avionics (Jetson, FC, GNSS, air data, ID set, MANET radio)"][3]),
                gimbal_z=pd.Z_GIMBAL, starlink=(pd.X_STARLINK, pd.Z_STARLINK),
                dome=(pd.X_DOME, ROW["dorsal dome mast"][3]), z_belly=-pd.D_POD_EQ / 2,
                pod_mass=None, z_boom=0.5 * pd.Z_TAIL)


def rows_as_packed(lay, **kw):
    """pd.mass_items(**kw) with every station the loft moves replaced from the
    layout. Masses are layer 1's except the pod row when lay['pod_mass'] is set."""
    out = []
    for name, m, x, z, basis in pd.mass_items(**kw):
        if name == POD_ROW:
            x, z = lay["pod_c"]
            if lay["pod_mass"] is not None:
                m, basis = lay["pod_mass"], "loft: shell + frames + fillet"
        elif name == "motor + ESC + propeller + mount":
            m_esc = pd.ESC_MASS
            x = (m_esc * lay["esc"][0] + (m - m_esc) * (x + lay["dL"])) / m
            z = (m_esc * lay["esc"][1] + (m - m_esc) * z) / m
        elif name in (PACK_ROW, "pack mounting + crash retention") or name.startswith("heaters"):
            # rows layer 1 hangs on the pack station (the heater row was renamed in
            # re-baseline 2, so it is matched by prefix, not by its full v1 name)
            x, z = lay["pack"][0], lay["pack"][1] + (z - pd.Z_PACK)
        elif name.startswith("gimbal"):
            z = lay["gimbal_z"]
        elif name.startswith("Starlink"):
            x, z = lay["starlink"]
        elif name == "dorsal dome mast":
            x, z = lay["dome"]
        elif name.startswith("avionics"):
            x, z = lay["avionics"]
        elif name == "harness":
            x = pd.X_HARNESS_FRAC * lay["L"]
        elif name == REC_ROW:
            fp, fb, fr = REC_SPLIT
            x = fp * lay["canopy"][0] + fb * lay["bag"][0] + fr * lay["turret_stn"][0]
            z = fp * lay["canopy"][1] + fb * lay["bag"][1] + fr * lay["turret_stn"][1]
        elif name == "tail booms + empennage":
            z = lay["z_boom"] + (z - Z_BOOM_L1)
        elif name == "catapult shoe":
            z = lay["z_belly"] + (z + pd.D_POD_EQ / 2)
        out.append((name, m, x, z, basis))
    return out


FITS = (("full set", dict()),
        ("salvage EO gimbal", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS)),
        ("masts removed", dict(masts=False)),
        ("salvage gimbal, masts removed", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, masts=False)),
        ("no Starlink", dict(starlink=False)),
        ("salvage, no Starlink, no masts", dict(gimbal=pd.SUPERCAM_GIMBAL_MASS, starlink=False, masts=False)))
CG_TARGET = pd.statement()[1]              # layer 1's full-set CG, m — the loft holds it


def make_layout(pod, boxes):
    """The dict rows_as_packed() reads, from a packed pod."""
    pk = box_named(boxes, "battery pack")
    es = box_named(boxes, "ESC")
    cb = box_named(boxes, "recovery canopy")
    ab = box_named(boxes, "landing airbag")
    av = box_named(boxes, "avionics")
    sl = starlink_station(pod)
    dm = dome_station(pod, cb)
    r_mot = ROW["motor + ESC + propeller + mount"]
    zt = pod.z_belly - (pd.GIMBAL_EXPOSED - 0.5) * pd.GIMBAL_D     # deployed turret centre
    return dict(L=pod.L, dL=pod.L - pd.L_POD, pod_c=pod_shell_centroid(pod),
                pack=(pk.xc, pk.zc) if pk else (pd.X_PACK_C, pd.Z_PACK),
                esc=(es.xc, es.zc) if es else (r_mot[2] + pod.L - pd.L_POD, r_mot[3]),
                canopy=(cb.xc, cb.zc) if cb else (pd.X_REC, ROW[REC_ROW][3]),
                bag=(ab.xc, ab.zc) if ab else (X_BAG_PREF, pod.z_belly),
                turret_stn=((pod.x_t, pod.zc_t) if TURRET_RETRACTS_LOFT      # the retract, in the well
                            else (pod.x_t, pod.z_belly)),                     # the crush block, on the belly
                avionics=(av.xc, av.zc) if av else (pd.X_AVIONICS, 0.0),
                gimbal_z=zt, starlink=(sl["x"], sl["z"]), dome=(dm["x"], dm["z"]),
                z_belly=pod.z_belly, pod_mass=None, sl=sl, dome_info=dm, z_boom=boom_z())


# ─────────────────────────────────────── 9. solving the layout
def pack_feasible(pod, x_ref=None):
    """The contiguous run of stations around x_ref (layer 1's pack station) at
    which the pack module fits the pod with only the turret in it: (lo, hi),
    or None. A pack cannot jump across the wing carry-through to a second run."""
    x_ref = pd.X_PACK_C if x_ref is None else x_ref
    Lp, Wp, Hp = pack_module_dims(pod.t_ins)
    tz = [turret_box(pod)]

    def fits(x):
        return place(pod, tz, "p", Lp, Wp, Hp, x, ("centre", "floor"), fixed=True) is not None
    k0 = int(round(x_ref / X_STEP))
    k_max = int(X_TE_ROOT_ROT / X_STEP)      # the pack stays ahead of the trailing edge
    if not fits(k0 * X_STEP):                 # find the nearest feasible station first
        for d in range(1, k_max + 1):
            hit = [k for k in (k0 - d, k0 + d) if 0 <= k <= k_max and fits(k * X_STEP)]
            if hit:
                k0 = hit[0]
                break
        else:
            return None
    lo = hi = k0
    while (lo - 1) * X_STEP >= 0 and fits((lo - 1) * X_STEP):
        lo -= 1
    while hi + 1 <= k_max and fits((hi + 1) * X_STEP):
        hi += 1
    return lo * X_STEP, hi * X_STEP


def solve_layout(t_ins, L, n_newton=8):
    """Pack the pod at length L and move the pack until the full-set CG sits
    at layer 1's. Returns the solved layout record."""
    pod = Pod(t_ins, L)
    feas = pack_feasible(pod)
    m_tot = pd.MTOW
    m_pack = ROW[PACK_ROW][1] * (1 + pd.STRUCT_PACK_FRAC) + pd.HEATER_MASS
    x = pd.X_PACK_C
    rec_ = None
    for _ in range(n_newton):
        if feas:
            x = min(max(x, feas[0]), feas[1])
            x = round(x / X_STEP) * X_STEP
        boxes, missing = pack_pod(pod, x)
        lay = make_layout(pod, boxes)
        cg = pd.statement(rows_as_packed(lay))[1]
        rec_ = dict(pod=pod, boxes=boxes, missing=missing, lay=lay, cg=cg, x_pack=x,
                    feas=feas)
        err = cg - CG_TARGET
        if abs(err) < 1e-4:
            break
        x -= err * m_tot / m_pack
    return rec_


def min_length(t_ins, L0=None, L_max=None):
    """Least pod length (on the POD_LENGTH_STEP grid) at which every item fits."""
    L0 = pd.L_POD if L0 is None else L0
    L_max = L0 + 1.5 if L_max is None else L_max
    coarse = 5 * POD_LENGTH_STEP
    L = L0
    while L <= L_max and solve_layout(t_ins, L, n_newton=2)["missing"]:
        L += coarse
    lo = max(L0, L - coarse)
    L = lo
    while L <= L_max:
        r = solve_layout(t_ins, L)
        if not r["missing"]:
            return r
        L += POD_LENGTH_STEP
    return solve_layout(t_ins, L_max)


def wing_raise_for(t_ins, x_pack):
    """How far the wing (pd.Z_WING) would have to rise for a pack module with
    insulation t_ins to sit centred at x_pack under the carry-through."""
    Lp, Wp, Hp = pack_module_dims(t_ins)
    top = 0.5 * Hp + ITEM_CLEAR
    worst = -float("inf")
    for k in range(21):
        x = x_pack - 0.5 * Lp + Lp * k / 20
        worst = max(worst, top - wing_cap(x))
    return max(0.0, worst)


# ═══════════════════════════════════════ THE ADOPTED LOFT (solved at import)
# Every insulation option is solved for its least pod length. The insulation is
# `env`'s to choose (v1 cross-audit A-13), so the adopted loft houses env's
# ADOPTED thickness whenever it fits; only if it does not is the lightest option
# that fits taken. Every other option is PRICED in section 8 — insulation mass
# AND the pod section, shell and drag it costs — and a net saving there is a
# finding for `env`, not a silent re-adoption here. (v1 adopted by insulation
# mass alone, which ignores the pod the thicker foam needs; re-baseline 2 made
# both options fit, which exposed that.)
LAYOUTS = []
for _lbl, _t, _m in INS_OPTIONS:
    _r = min_length(_t)
    _r.update(label=_lbl, t_ins=_t, m_ins_total=_m, fits=not _r["missing"])
    LAYOUTS.append(_r)
_FIT = [r for r in LAYOUTS if r["fits"]]
_ENV_T = env.INS_T_ADOPTED if HAVE_ENV else None
_OWNER = [r for r in _FIT if _ENV_T is not None and abs(r["t_ins"] - _ENV_T) < 1e-12]
ADOPTION_RULE = ("env's adopted thickness (the owner's decision), which fits" if _OWNER else
                 "the lightest option that fits (env's adopted thickness does not)" if _FIT else
                 "NOTHING fits: the first option is drawn and the misses are reported")
ADOPTED = _OWNER[0] if _OWNER else (
    min(_FIT, key=lambda r: (r["m_ins_total"] if math.isfinite(r["m_ins_total"]) else 0.0))
    if _FIT else LAYOUTS[0])
POD = ADOPTED["pod"]
BOXES = ADOPTED["boxes"]
LAYOUT = ADOPTED["lay"]
T_INS_LOFT = ADOPTED["t_ins"]
L_POD_LOFT = POD.L
DL_POD = L_POD_LOFT - pd.L_POD                   # m, the stretch the recovery bay costs
X_PACK_LOFT = ADOPTED["x_pack"]
X_PACK_FEAS_MIN = ADOPTED["feas"][0] if ADOPTED["feas"] else None   # the most-forward
#   pack centroid the drawn pod holds (behind the turret well and avionics tray);
#   layer 1 solves its wing station against this, not against X_PACK_LOFT
DX_PACK = X_PACK_LOFT - pd.X_PACK_C
CG_PACKED = ADOPTED["cg"]
# the packer clamps the pack to its feasible run: at the run's forward end it can no longer
# pull the CG forward, and the aft miss is a finding against layer 1's wing station (A-51)
def m_grp_step():
    """CG shift of one packer step of the pack group, m."""
    return (ROW[PACK_ROW][1] * (1 + pd.STRUCT_PACK_FRAC) + pd.HEATER_MASS) / pd.MTOW * X_STEP


PACK_AT_FWD_LIMIT = bool(ADOPTED["feas"]) and abs(ADOPTED["x_pack"] - ADOPTED["feas"][0]) < 1e-9
POD_A_MAX, POD_B_MAX = POD.a_max, POD.b_max
POD_W_MAX, POD_H_MAX = 2 * POD.a_max, 2 * POD.b_max
A_MAX_SECTION = superellipse_area(POD.a_max, POD.b_max, N_MID)
D_POD_EQ_LOFT = math.sqrt(4 * A_MAX_SECTION / math.pi)     # the PACK-BAY section: layer 1's definition


def pod_section_dims(pod, dx=0.005):
    """The TRUE max section of a drawn pod (x, equivalent diameter) — with the
    N6 ball the turret station can out-grow the pack bay — and the Multhopp
    equivalent width sqrt(int w^2 dx / L) the pitch-moment term integrates."""
    n = int(pod.L / dx)
    xs = [dx * i for i in range(1, n + 1)]
    x_max = max(xs, key=pod.area)
    w2 = sum((2 * pod.section(x)[0]) ** 2 for x in xs) * dx
    return x_max, math.sqrt(4 * pod.area(x_max) / math.pi), math.sqrt(w2 / pod.L)


X_MAX_SECTION, D_POD_EQ_MAX_LOFT, W_MULTHOPP_LOFT = pod_section_dims(POD)
MAX_SECTION_IS_TURRET = X_MAX_SECTION < POD.x_full    # the nose, not the pack bay, is the max section


def max_section_where():
    """Words for where the true max section is, from its station."""
    if not MAX_SECTION_IS_TURRET:
        return "the pack bay"
    if abs(X_MAX_SECTION - POD.x_t) < 0.0051:
        return (f"the turret station round the {pd.GIMBAL_D*1000:.0f} mm "
                + ("retracted ball" if TURRET_RETRACTS_LOFT else "proud ball's cap"))
    return (f"the nose fairing between the turret station and the pack bay, "
            f"{(D_POD_EQ_MAX_LOFT - D_POD_EQ_LOFT)*1000:+.2f} mm on the pack-bay d_eq")
FINENESS_LOFT = L_POD_LOFT / D_POD_EQ_MAX_LOFT         # on the true max section (Raymer's f)
VOL_POD = POD.volume_analytic()
BOATTAIL_LOCAL_MAX_DEG = POD.max_local_boattail_deg()
CANOPY_BOX = box_named(BOXES, "recovery canopy")


def blockers_at(pod, boxes, key, L, W, H, x, modes):
    """What stops a box of this size at station x: the placed boxes it would
    overlap in each z mode the section allows, or 'the section'."""
    names = []
    cands = _z_modes(pod, x - 0.5 * L, x + 0.5 * L, H, modes, 0.5 * W)
    ok_sec = [(z0, z1) for z0, z1 in cands if pod.box_fits(x - 0.5 * L, x + 0.5 * L, 0.5 * W, z0, z1)]
    if not ok_sec:
        return "the section"
    for z0, z1 in ok_sec:
        b = Box("probe", x - 0.5 * L, L, 0.5 * W, z0, z1)
        for o in boxes:
            if not o.name.startswith(key) and b.overlaps(o) and o.name not in names:
                names.append(o.name)
    return ", ".join(names) if names else "nothing (first fit took another station)"


AVIONICS_BLOCKERS = blockers_at(POD, BOXES, "avionics", *AVIONICS_BOX, pd.X_AVIONICS, ("ceiling", "centre", "floor"))
HATCH_L = CANOPY_BOX.L if CANOPY_BOX else 0.0
WING_RAISE_UNFIT = {r["label"]: wing_raise_for(r["t_ins"], X_PACK_LOFT) for r in LAYOUTS if not r["fits"]}


# ═══════════════════════════════════════════════════════ 10. the meshes
N_RING_POD = 48            # points round a pod frame
N_RING_SMALL = 16          # booms, blisters, spheres
N_WING_HALF = 20           # wing stations per half-span
BOOM_NOSE = 0.05           # m, the boom's nose ahead of the wing leading edge — ASSUMED
FILLET_R = 0.030           # m, wing-body fillet radius (~4% of the root chord) — ASSUMED
FILLER_DENSITY = 350.0     # kg/m^3, microballoon/epoxy fillet filler — ASSUMED
POD_SHELL_KG_M2 = 1.05     # kg/m^2, 2 x 200 g/m^2 carbon + 3 mm foam + resin + paint — ASSUMED
FRAME_KG_M = 0.12          # kg per metre of frame perimeter, 3 mm carbon/foam ring — ASSUMED
PYLON_CHORD = 0.060        # m, mast-gimbal pylon chord — ASSUMED
MAST_SPREAD_DEG = 120.0    # three masts per pod, in the y-z plane — layer 1's "three masts"


def finalize(mesh):
    """Orient a closed mesh outward (positive enclosed volume)."""
    if mesh.volume() < 0:
        mesh.f = [(a, c, b) for a, b, c in mesh.f]
    return mesh


def cosine_stations(x0, x1, n):
    return [x0 + (x1 - x0) * 0.5 * (1 - math.cos(math.pi * i / n)) for i in range(n + 1)]


def pod_stations(pod):
    xs = [pod.x_t * (1 - math.cos(0.5 * math.pi * i / 10)) for i in range(1, 11)]
    n = max(4, int((pod.L - pod.x_t) / 0.03))
    xs += [pod.x_t + (pod.L - pod.x_t) * i / n for i in range(1, n + 1)]
    return xs


def build_pod_mesh(pod, m=N_RING_POD):
    mesh = Mesh("pod")
    rings = []
    for x in pod_stations(pod):
        a, b, zc, n = pod.section(x)
        rings.append([(x, y, z) for y, z in clipped_ring(a, b, zc, n, pod.z_belly, m)])
    loft_rings(mesh, rings, apex0=(0.0, 0.0, pod.zc_t), cap1=True)
    return finalize(mesh)


def build_body(name, x0, L, a_fn, b_fn, y0, z0, m=N_RING_SMALL, k=24, cosine=True):
    """A closed body along x with elliptic rings, semi-axes a_fn(xi), b_fn(xi)
    at xi in (0, 1), apexes at both ends."""
    mesh = Mesh(name)
    xis = [0.5 * (1 - math.cos(math.pi * i / k)) if cosine else i / k for i in range(1, k)]
    rings = []
    for xi in xis:
        a, b = a_fn(xi), b_fn(xi)
        rings.append([(x0 + xi * L, y0 + a * math.cos(2 * math.pi * i / m),
                       z0 + b * math.sin(2 * math.pi * i / m)) for i in range(m)])
    loft_rings(mesh, rings, apex0=(x0, y0, z0), apex1=(x0 + L, y0, z0))
    mesh.body = (x0, L, a_fn, b_fn, y0, z0)
    return finalize(mesh)


def inside_body(mesh, p):
    """Point-in-solid for a body built by build_body()."""
    x0, L, a_fn, b_fn, y0, z0 = mesh.body
    xi = (p[0] - x0) / L
    if not (0.0 < xi < 1.0):
        return False
    a, b = a_fn(xi), b_fn(xi)
    return a > 0 and b > 0 and ((p[1] - y0) / a) ** 2 + ((p[2] - z0) / b) ** 2 <= 1.0


def build_wing_mesh(n_half=N_WING_HALF):
    mesh = Mesh("wing")
    ss = [-(B_SPAN / 2) * (1 - i / n_half) for i in range(n_half)] + [0.0] + \
         [(B_SPAN / 2) * i / n_half for i in range(1, n_half + 1)]
    rings = [[wing_point(s, x, z) for x, z in AIRFOIL_LOOP] for s in ss]
    loft_rings(mesh, rings, cap0=True, cap1=True)
    return finalize(mesh)


def build_surface(name, loop, pts_fn, ts):
    """Extrude a section loop along a parameter t: pts_fn(t, xc, zc) -> 3-D."""
    mesh = Mesh(name)
    rings = [[pts_fn(t, x, z) for x, z in loop] for t in ts]
    loft_rings(mesh, rings, cap0=True, cap1=True)
    return finalize(mesh)


Z_HT = Z_BOOM + (pd.Z_TAIL - Z_BOOM_L1)             # layer 1's tail-above-boom offset kept
X_BOOM_0 = wing_point(Y_BOOM / math.cos(DIHEDRAL_RAD), 0.0, 0.0)[0] - BOOM_NOSE
X_BOOM_1 = pd.X_TAIL_QC + 0.75 * max(pd.C_HT, pd.C_VT)
L_BOOM = X_BOOM_1 - X_BOOM_0


def build_boom(side):
    r = pd.BOOM_D / 2

    def prof(xi):
        return r * min(1.0, math.sqrt(max(0.0, xi / 0.02)), math.sqrt(max(0.0, (1 - xi) / 0.01)))
    return build_body(f"boom_{'stbd' if side > 0 else 'port'}", X_BOOM_0, L_BOOM, prof, prof,
                      side * Y_BOOM, Z_BOOM, k=40)


def htail_point(t, xc, zc):
    return (pd.X_TAIL_QC + (xc - 0.25) * pd.C_HT, t, Z_HT + zc * pd.C_HT)


def fin_point(side):
    def f(t, xc, zc):
        return (pd.X_TAIL_QC + (xc - 0.25) * pd.C_VT, side * Y_BOOM + zc * pd.C_VT, t)
    return f


Z_FIN_0 = Z_BOOM + pd.BOOM_D / 2 * 0.5              # fin root buried half a radius in the boom
Z_FIN_1 = Z_FIN_0 + pd.B_VT


def inside_naca(xc, zc, tc):
    if not (0.0 <= xc <= 1.0):
        return False
    yt = 5 * tc * (0.2969 * math.sqrt(xc) - 0.1260 * xc - 0.3516 * xc * xc
                   + 0.2843 * xc ** 3 - 0.1036 * xc ** 4)
    return abs(zc) <= yt


def inside_htail(p):
    x, y, z = p
    return abs(y) <= Y_BOOM and inside_naca((x - pd.X_TAIL_QC) / pd.C_HT + 0.25,
                                            (z - Z_HT) / pd.C_HT, pd.TC_TAIL)


def inside_fin(p):
    x, y, z = p
    if not (Z_FIN_0 <= z <= Z_FIN_1):
        return False
    return any(inside_naca((x - pd.X_TAIL_QC) / pd.C_VT + 0.25, (y - s * Y_BOOM) / pd.C_VT, pd.TC_TAIL)
               for s in (1, -1))


def inside_boom(p):
    x, y, z = p
    if not (X_BOOM_0 <= x <= X_BOOM_1):
        return False
    return any((y - s * Y_BOOM) ** 2 + (z - Z_BOOM) ** 2 <= (pd.BOOM_D / 2) ** 2 for s in (1, -1))


def build_all_meshes(pod=None, lay=None):
    """Every component as a closed mesh, in a fixed order."""
    pod = POD if pod is None else pod
    lay = LAYOUT if lay is None else lay
    ms = [build_pod_mesh(pod), build_wing_mesh()]
    ms += [build_boom(1), build_boom(-1)]
    ms.append(build_surface("h_tail", TAIL_LOOP, htail_point,
                            [-Y_BOOM + 2 * Y_BOOM * i / 8 for i in range(9)]))
    for side in (1, -1):
        ms.append(build_surface(f"fin_{'stbd' if side > 0 else 'port'}", TAIL_LOOP, fin_point(side),
                                [Z_FIN_0 + (Z_FIN_1 - Z_FIN_0) * i / 6 for i in range(7)]))
    sl = lay["sl"]
    Lf = sl["x1"] - sl["x0"]
    fr = sl["ramp"] / Lf

    def sl_shape(xi):
        return min(1.0, xi / fr, (1 - xi) / fr) if fr > 0 else 1.0
    ms.append(build_body("starlink_fairing", sl["x0"], Lf,
                         lambda xi: 0.5 * pd.STARLINK_W * min(1.0, 0.5 + sl_shape(xi)),
                         lambda xi: sl["h_f"] * sl_shape(xi), 0.0, sl["z_base"], k=30, cosine=False))
    dm = lay["dome_info"]
    r = 0.5 * pd.DOME_D
    ms.append(build_body("dome", dm["x"] - r, pd.DOME_D,
                         lambda xi: r * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                         lambda xi: (pd.DOME_H + DOME_BASE_H) * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                         0.0, dm["z_base"]))
    zt = lay["gimbal_z"]
    ms.append(build_body("turret", pd.X_GIMBAL - R_TURRET, pd.GIMBAL_D,
                         lambda xi: R_TURRET * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                         lambda xi: R_TURRET * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                         0.0, zt))
    for side in (1, -1):
        mg = mast_geometry(side)
        rp = 0.5 * pd.MAST_GIMBAL_D
        ms.append(build_body(f"mast_pod_{mg['tag']}", mg["x"] - rp, pd.MAST_GIMBAL_D,
                             lambda xi: rp * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                             lambda xi: rp * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                             mg["y"], mg["z"]))
        ms.append(build_surface(f"pylon_{mg['tag']}", TAIL_LOOP,
                                lambda t, xc, zc, mg=mg: (mg["x"] + (xc - 0.5) * PYLON_CHORD,
                                                          mg["y"] + zc * PYLON_CHORD, t),
                                [mg["z"] + i * (mg["z_wing"] - mg["z"]) / 4 for i in range(5)]))
        for k in range(3):
            ang = math.radians(-90.0 + k * MAST_SPREAD_DEG)
            dy, dz = math.cos(ang), math.sin(ang)
            rm = 0.5 * pd.MAST_D
            mesh = Mesh(f"mast_{mg['tag']}_{k + 1}")
            rings = []
            for j in range(2):
                t = rp + j * pd.MAST_L
                cy, cz = mg["y"] + dy * t, mg["z"] + dz * t
                rings.append([(mg["x"] + rm * math.cos(2 * math.pi * i / 8),
                               cy - dz * rm * math.sin(2 * math.pi * i / 8),
                               cz + dy * rm * math.sin(2 * math.pi * i / 8)) for i in range(8)])
            loft_rings(mesh, rings, cap0=True, cap1=True)
            ms.append(finalize(mesh))
    return ms


def mast_geometry(side):
    """The mast-gimbal pod at layer 1's station and the pylon up to the wing."""
    y = side * pd.Y_MAST_GIMBAL
    z = ROW["mast gimbals (2)"][3]
    s = pd.Y_MAST_GIMBAL / math.cos(DIHEDRAL_RAD)
    xc = (pd.X_MAST_GIMBAL - X_QC_ROOT) / wing_chord(s) + 0.25
    z_wing = wing_point(s, xc, sd7062_lower(xc))[2]
    return dict(tag="stbd" if side > 0 else "port", x=pd.X_MAST_GIMBAL, y=y, z=z,
                z_wing=z_wing, pylon_L=z_wing - (z + 0.5 * pd.MAST_GIMBAL_D), eta=pd.Y_MAST_GIMBAL / (B_SPAN / 2))


MESHES = build_all_meshes()
MESH = {m.name: m for m in MESHES}
N_COMPONENTS = len(MESHES)
N_TRIANGLES = sum(len(m.f) for m in MESHES)
EULER_TOTAL = sum(m.euler()[0] for m in MESHES)


# ─────────────────────────────────── 11. wetted areas, integrated on the mesh
def _in_turret(p):
    return inside_body(MESH["turret"], p)


def wetted_areas():
    """Exposed area of each component: triangles whose centroid lies inside
    another solid are not wetted. Returns {component: m^2}."""
    pod = POD
    sl, dm = MESH["starlink_fairing"], MESH["dome"]
    out = {}
    out["pod"] = MESH["pod"].area(lambda c: not inside_wing(c) and not _in_turret(c)
                                  and not inside_body(sl, c) and not inside_body(dm, c))
    out["wing"] = MESH["wing"].area(lambda c: not pod.contains(c) and not inside_boom(c))
    out["booms (2)"] = (MESH["boom_stbd"].area(lambda c: not inside_wing(c) and not inside_fin(c))
                        + MESH["boom_port"].area(lambda c: not inside_wing(c) and not inside_fin(c)))
    out["h-tail"] = MESH["h_tail"].area(lambda c: not inside_fin(c))
    out["fins (2)"] = (MESH["fin_stbd"].area(lambda c: not inside_boom(c) and not inside_htail(c))
                       + MESH["fin_port"].area(lambda c: not inside_boom(c) and not inside_htail(c)))
    out["Starlink fairing"] = sl.area(lambda c: not pod.contains(c))
    out["dome"] = dm.area(lambda c: not pod.contains(c) and not inside_wing(c))
    return out


def handbook_wetted():
    """The wetted areas pd.drag_polar() charges, by its own expressions."""
    l_tail = pd.L_TAIL
    return {"wing": 2 * pd.S_REF * (1 + 0.2 * pd.TC_WING),
            "pod": math.pi * pd.D_POD_EQ * pd.L_POD * 0.80,
            "booms (2)": 2 * math.pi * pd.BOOM_D * l_tail * pd.BOOM_L_FRAC,
            "h-tail": 2 * pd.S_HT * (1 + 0.2 * pd.TC_TAIL),
            "fins (2)": 2 * (2 * pd.S_VT) * (1 + 0.2 * pd.TC_TAIL)}


SWET = wetted_areas()
SWET_L1 = handbook_wetted()
SWET_TOTAL = sum(SWET.values())
SWET_TOTAL_L1 = sum(SWET_L1.values())


def junction_curve(side=1):
    """The wing-pod intersection on one side: for every airfoil loop point whose
    surface starts inside the pod at the centreline, the span station at which
    it leaves the pod (bisection). Returns the 3-D polyline in loop order."""
    pts = []
    for xc, za in AIRFOIL_LOOP:
        if not POD.contains(wing_point(0.0, xc, za)):
            pts.append(None)
            continue
        lo, hi = 0.0, POD.a_max * 1.5
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if POD.contains(wing_point(side * mid, xc, za)):
                lo = mid
            else:
                hi = mid
        pts.append(wing_point(side * hi, xc, za))
    runs, cur = [], []
    for p in pts + [None]:
        if p is None:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        else:
            cur.append(p)
    return runs


JUNCTION = junction_curve()
L_JUNCTION = 2 * sum(sum(math.dist(r[i], r[i + 1]) for i in range(len(r) - 1)) for r in JUNCTION)
FILLET_DSWET = L_JUNCTION * (0.5 * math.pi - 2.0) * FILLET_R      # m^2, <0 (right-angle bound)
FILLET_MASS = (L_JUNCTION * (1 - 0.25 * math.pi) * FILLET_R ** 2 * FILLER_DENSITY
               + L_JUNCTION * 0.5 * math.pi * FILLET_R * POD_SHELL_KG_M2)
SWET["pod"] += 0.5 * FILLET_DSWET        # the fillet's saving split between the two surfaces
SWET["wing"] += 0.5 * FILLET_DSWET
SWET_TOTAL = sum(SWET.values())


# ─────────────────────────────── 12. what the loft does to the drag
_DRAG_POLAR_L1 = pd.drag_polar
BOOM_L_FRAC_LOFT = SWET["booms (2)"] / (2 * math.pi * pd.BOOM_D * pd.L_TAIL)


def drag_polar_loft(V, rho, mu, S=None, b=None, gimbal=True, masts=True, starlink=True,
                    q_wing=None, swet=None, d_eq=None, L_pod=None, boom_frac=None):
    """pd.drag_polar() re-run on the loft: its pod diameter and length and the
    boom-length fraction set as module globals, then each lifting surface and
    the pod scaled from the handbook wetted area to the mesh-integrated one
    (every part is linear in its wetted area), and the cooling and
    protuberance allowances re-taken on the new clean sum."""
    swet = SWET if swet is None else swet
    with Patched(pd, D_POD_EQ=D_POD_EQ_MAX_LOFT if d_eq is None else d_eq,
                 L_POD=L_POD_LOFT if L_pod is None else L_pod,
                 BOOM_L_FRAC=BOOM_L_FRAC_LOFT if boom_frac is None else boom_frac):
        CD0, k, e, parts = _DRAG_POLAR_L1(V, rho, mu, S=S, b=b, gimbal=gimbal, masts=masts,
                                          starlink=starlink, q_wing=q_wing)
        hb = handbook_wetted()
    parts = dict(parts)
    clean_keys = ("wing", "pod", "booms (2)", "h-tail", "fins (2)")
    clean0 = sum(parts[kk] for kk in clean_keys)
    for kk in ("wing", "pod", "h-tail", "fins (2)"):
        parts[kk] *= swet[kk] / hb[kk]
    clean1 = sum(parts[kk] for kk in clean_keys)
    for kk in ("motor cooling + pusher inflow", "protuberances, seams, hatches"):
        parts[kk] *= clean1 / clean0
    return sum(parts.values()), k, e, parts


def performance_on(dp):
    """Cruise point and on-station hours with a given drag_polar in pd."""
    with Patched(pd, drag_polar=dp):
        V, P, CL, LD = pd.cruise_point(pd.MTOW, pd.RHO_CR, pd.MU_CR)
        t = pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]
        CD0 = dp(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)[0]
    return dict(V=V, P=P, CL=CL, LD=LD, t=t, CD0=CD0)


PERF_L1 = performance_on(_DRAG_POLAR_L1)
PERF_LOFT = performance_on(drag_polar_loft)
CD0_L1 = PERF_L1["CD0"]
CD0_LOFT = PERF_LOFT["CD0"]
DCD0 = CD0_LOFT - CD0_L1
LD_CRUISE_LOFT = PERF_LOFT["LD"]
P_CRUISE_LOFT_W = PERF_LOFT["P"]
T_ONSTATION_LOFT = PERF_LOFT["t"]
DT_ONSTATION_H = PERF_LOFT["t"] - PERF_L1["t"]
CD0_PARTS_L1 = _DRAG_POLAR_L1(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)[3]
CD0_PARTS_LOFT = drag_polar_loft(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)[3]


# ─────────────────────────────── 13. the pod as a mass, and the CG it lands at
def frame_stations(pod, boxes):
    """Frames the layout needs: turret fore/aft, pack fore/aft (retention),
    the two wing pick-ups, the hatch fore/aft, and the motor bulkhead."""
    pk = box_named(boxes, "battery pack")
    cb = box_named(boxes, "recovery canopy")
    xs = [("turret fwd", pod.x_t - R_TURRET - TURRET_CLEAR), ("turret aft", pod.x_t + R_TURRET + TURRET_CLEAR)]
    if pk:
        xs += [("pack fwd (retention)", pk.x0 - ITEM_CLEAR), ("pack aft (retention)", pk.x1 + ITEM_CLEAR)]
    xs += [("wing front pick-up", X_LE_ROOT + 0.25 * C_ROOT), ("wing rear pick-up", X_LE_ROOT + 0.70 * C_ROOT)]
    if cb:
        xs += [("hatch fwd", cb.x0), ("hatch aft", cb.x1)]
    return sorted(xs, key=lambda t: t[1])


FRAMES = frame_stations(POD, BOXES)
POD_SHELL_AREA = MESH["pod"].area(lambda c: not _in_turret(c))
POD_SHELL_MASS = POD_SHELL_AREA * POD_SHELL_KG_M2
POD_FRAME_MASS = sum(FRAME_KG_M * POD.perimeter(x) for _, x in FRAMES)
POD_BULKHEAD_MASS = 2 * POD_SHELL_KG_M2 * math.pi * POD.r_b ** 2      # a doubled-skin plate
POD_MASS_LOFT = POD_SHELL_MASS + POD_FRAME_MASS + POD_BULKHEAD_MASS + FILLET_MASS
POD_MASS_DELTA = POD_MASS_LOFT - ROW[POD_ROW][1]
LAYOUT_M = dict(LAYOUT, pod_mass=POD_MASS_LOFT)

with Patched(pd, D_POD_EQ=W_MULTHOPP_LOFT, L_POD=L_POD_LOFT):   # the drawn pod's int w^2 dx
    X_NP_LOFT = pd.neutral_point()[0]
X_NP_L1 = pd.neutral_point()[0]


def fit_table(lay):
    """(fit, mass, x_cg, %MAC, SM against the loft's neutral point)."""
    out = []
    for name, kw in FITS:
        m, x, z = pd.statement(rows_as_packed(lay, **kw))
        out.append((name, m, x, pd.cg_frac(x), X_NP_LOFT - pd.cg_frac(x), z))
    return out


FIT_TABLE = fit_table(LAYOUT)
FIT_TABLE_M = fit_table(LAYOUT_M)
CG_FWD_LOFT = min(r[3] for r in FIT_TABLE)
CG_AFT_LOFT = max(r[3] for r in FIT_TABLE)
SM_AFT_LOFT = X_NP_LOFT - CG_AFT_LOFT
SM_FWD_LOFT = X_NP_LOFT - CG_FWD_LOFT
SM_AFT_LOFT_M = X_NP_LOFT - max(r[3] for r in FIT_TABLE_M)
CG_Z_PACKED = pd.statement(rows_as_packed(LAYOUT))[2]


# ─────────────────────────────────────────────── 14. clearances
X_PROP = ((install.X_PROP_PLANE if HAVE_INSTALL else pd.X_MOTOR) + DL_POD)
X_PROP_SRC = "install.X_PROP_PLANE + the pod stretch" if HAVE_INSTALL else "pd.X_MOTOR + the pod stretch"
Z_THRUST = POD.zc_b
R_PROP = PROP_D_LOFT / 2
X_HT_LE = pd.X_TAIL_QC - 0.25 * pd.C_HT


def slipstream_radius(T, V, rho):
    """Far-wake radius of the actuator disc: R sqrt((1+a)/(1+2a)), a from
    T = 2 rho A V^2 a (1+a); at V = 0 the static limit R/sqrt(2)."""
    A = math.pi * R_PROP ** 2
    if V <= 0:
        return R_PROP / math.sqrt(2)
    c = T / (2 * rho * A * V * V)
    a = 0.5 * (-1 + math.sqrt(1 + 4 * c))
    return R_PROP * math.sqrt((1 + a) / (1 + 2 * a))


D_CRUISE_N = pd.power_required_level(pd.MTOW, pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)[3]
_LC = pd.launch_case()
R_WAKE_CRUISE = slipstream_radius(D_CRUISE_N, pd.V_CRUISE_DESIGN, pd.RHO_CR)
R_WAKE_LAUNCH = slipstream_radius(_LC["T"], _LC["V_exit"], pd.RHO_SL)
R_WAKE_STATIC = slipstream_radius(1.0, 0.0, pd.RHO_SL)
HT_OFFSET = Z_HT - Z_THRUST                          # tail above the thrust line
PROP_BOOM_CLEAR = Y_BOOM - pd.BOOM_D / 2 - R_PROP
PROP_TAIL_AXIAL = X_HT_LE - X_PROP
PROP_HATCH_GAP = X_PROP - (CANOPY_BOX.x1 if CANOPY_BOX else pd.X_DOME)
PROP_HATCH_GAP_L1 = pd.X_MOTOR - (pd.X_REC + pd.REC_BAY_X_AFT_TE)   # layer 1's bay end (a bay
#                                                     from the TE, centroid X_REC) to its motor


def ground_heights(h_bag, theta_deg, x_bag, z_belly):
    """Height of each low point above a ground plane through the bag's bottom,
    with the aircraft pitched theta nose-up about the bag (x is aft-positive)."""
    th = math.radians(theta_deg)
    zb = z_belly - h_bag
    mg = mast_geometry(1)
    zt = LAYOUT["gimbal_z"]

    def h(x, z):
        return (x_bag - x) * math.sin(th) + (z - zb) * math.cos(th)
    return [
        ("prop blade stopped vertical, tip", h(X_PROP, Z_THRUST - R_PROP)),
        ("prop blade parked horizontal (hub radius)", h(X_PROP, Z_THRUST - R_PROP * (install.X_HUB_FRAC if HAVE_INSTALL else 0.15))),
        ("pod tail cone, bottom", h(POD.L, POD.zc_b - POD.r_b)),
        ("boom tail end, bottom", h(X_BOOM_1, Z_BOOM - pd.BOOM_D / 2)),
        ("mast tip, pointing down", h(mg["x"], mg["z"] - 0.5 * pd.MAST_GIMBAL_D - pd.MAST_L)),
        ("mast pod, masts horizontal", h(mg["x"], mg["z"] - 0.5 * pd.MAST_GIMBAL_D)),
        (("turret deployed, ball bottom" if TURRET_RETRACTS_LOFT else "turret ball bottom (proud, as landed)"),
         h(pd.X_GIMBAL, zt - R_TURRET)),
        ("belly at the turret station", h(pd.X_GIMBAL, z_belly)),
        ("catapult shoe", h(pd.X_QC_MAC - 0.05, z_belly)),
    ]


AB_BOX = box_named(BOXES, "landing airbag")
X_BAG_LOFT = AB_BOX.xc if AB_BOX else X_BAG_PREF
# rec's ADOPTED bag (A-50: no retract -> the bag sized to hold the proud ball clear)
H0_BAG = rec.AIRBAG_H0_ADOPTED if HAVE_REC else 2 * pd.GIMBAL_D
H0_BAG_SRC = "rec.AIRBAG_H0_ADOPTED" if HAVE_REC else "ASSUMED 2 x ball (rec absent)"
PROUD_LAND_LOFT = rec.PROUD_LAND if HAVE_REC else pd.GIMBAL_EXPOSED * pd.GIMBAL_D
# settled: the adopted flap vent reseals and the bag holds rec's rest height (worst
# corner); emptied: the bag on its residual (an orifice vent, a leak, handling)
H_RES_BAG = rec.BAG_RESIDUAL if HAVE_REC else ITEM_CLEAR
H_SETTLED_BAG = ((rec.H_REST_A_MIN if not TURRET_RETRACTS_LOFT else rec.BAG_RESIDUAL) if HAVE_REC
                 else H_RES_BAG)
H_SETTLED_SRC = (("rec.H_REST_A_MIN, the flap reseals, worst corner" if not TURRET_RETRACTS_LOFT
                  else "rec.BAG_RESIDUAL") if HAVE_REC else "ASSUMED (rec absent)")
THETA_HANG = rec.HANG_NOSE_UP_DEG if HAVE_REC else 0.0
GROUND_CONTACT = ground_heights(H0_BAG, THETA_HANG, X_BAG_LOFT, POD.z_belly)
GROUND_REST = ground_heights(H_RES_BAG, 0.0, X_BAG_LOFT, POD.z_belly)
GROUND_SETTLED = ground_heights(H_SETTLED_BAG, 0.0, X_BAG_LOFT, POD.z_belly)
BALL_ROW = next(n_ for n_, _h in GROUND_CONTACT if n_.startswith("turret"))
BALL_CLEAR_CONTACT = dict(GROUND_CONTACT)[BALL_ROW]     # m, ball bottom at first contact (hung)
BALL_CLEAR_SETTLED = dict(GROUND_SETTLED)[BALL_ROW]     # m, ball bottom on the settled bag
BALL_CLEAR_EMPTIED = dict(GROUND_REST)[BALL_ROW]        # m, ball bottom on an emptied bag
GROUND_REST_PITCHED = ground_heights(H_RES_BAG, THETA_HANG, X_BAG_LOFT, POD.z_belly)
BAG_CG_OFFSET = X_BAG_LOFT - CG_PACKED


def roll_margin_deg(h_bag):
    """Bank angle at rest on the bag at which the wing tip, or a mast tip
    pointing down, first touches."""
    zb = POD.z_belly - h_bag
    tip = wing_point(B_SPAN / 2, 1.0, 0.0)
    mg = mast_geometry(1)
    out = []
    for lbl, y, z in (("wing tip", tip[1], tip[2]),
                      ("mast pod, masts horizontal", mg["y"], mg["z"] - 0.5 * pd.MAST_GIMBAL_D),
                      ("mast tip, pointing down", mg["y"], mg["z"] - 0.5 * pd.MAST_GIMBAL_D - pd.MAST_L)):
        out.append((lbl, math.degrees(math.atan2(z - zb, y))))
    return out


ROLL_MARGIN = roll_margin_deg(H_RES_BAG)


# ─────────────────────────────────────── 15. the turret's field of regard
FOR_AZ_STEP, FOR_EL_STEP = 10.0, 5.0      # deg
FOR_MARCH, FOR_RANGE = 0.01, 3.0          # m
TURRET_EL_MIN = -90.0                     # nadir


def _blocked(p):
    x, y, z = p
    if POD.contains(p):
        return "pod"
    if 0.5 < x < 1.6 and -0.1 < z < 0.4 and abs(y) <= B_SPAN / 2 and inside_wing(p):
        return "wing"
    if inside_boom(p):
        return "boom"
    if abs(x - X_PROP) <= 0.02 and y * y + (z - Z_THRUST) ** 2 <= R_PROP ** 2:
        return "prop disc"
    for mg in _MG:
        if (x - mg["x"]) ** 2 + (y - mg["y"]) ** 2 + (z - mg["z"]) ** 2 <= _MG_R2:
            return "mast gimbal"
    return None


_MG = (mast_geometry(1), mast_geometry(-1))
_MG_R2 = (0.5 * pd.MAST_GIMBAL_D + pd.MAST_L) ** 2


def field_of_regard():
    """Ray-march from the deployed ball centre. az 0 is dead ahead (-x), 90 to
    starboard. Returns the clear solid-angle fraction of the lower hemisphere
    (to +10 deg), the blocking table and, per azimuth, the highest clear
    elevation."""
    zt = LAYOUT["gimbal_z"]
    c = (pd.X_GIMBAL, 0.0, zt)
    n_el = int((10.0 - TURRET_EL_MIN) / FOR_EL_STEP) + 1
    n_az = int(360.0 / FOR_AZ_STEP)
    w_tot = w_clr = 0.0
    by = {}
    top = {}
    for ia in range(n_az):
        az = ia * FOR_AZ_STEP
        top[az] = None
        for ie in range(n_el):
            el = TURRET_EL_MIN + ie * FOR_EL_STEP
            ce, se = math.cos(math.radians(el)), math.sin(math.radians(el))
            d = (-ce * math.cos(math.radians(az)), ce * math.sin(math.radians(az)), se)
            w = max(ce, 1e-3) if el > TURRET_EL_MIN else 1e-3
            hit = None
            t = R_TURRET + ITEM_CLEAR
            while t < FOR_RANGE:
                p = (c[0] + d[0] * t, c[1] + d[1] * t, c[2] + d[2] * t)
                hit = _blocked(p)
                if hit:
                    break
                t += FOR_MARCH
            w_tot += w
            if hit is None:
                w_clr += w
                top[az] = el
            else:
                by[hit] = by.get(hit, 0.0) + w
    return w_clr / w_tot, {k: v / w_tot for k, v in sorted(by.items())}, top


FOR_CLEAR_FRAC, FOR_BLOCKERS, FOR_TOP_EL = field_of_regard()


# ─────────────────────────── 16. the priced alternative: the other insulation
def _pod_shell_and_frames(pod, boxes):
    """Full pod-mesh area (m^2) and frame perimeter sum (m) of a packed pod —
    the two terms of the pod-mass build-up that change with the section."""
    return build_pod_mesh(pod).area(), sum(pod.perimeter(x) for _, x in frame_stations(pod, boxes))


def insulation_alternative():
    """Price every insulation option that is NOT adopted against the adopted
    loft, on the whole aircraft: env's foam + heater-energy mass difference,
    the pod shell and frames its section and length need, and the drag of its
    pod (d_eq, length and wetted area substituted in the loft polar) turned
    into pack mass for the same station time. An option that does not fit is
    priced on the wing rise it would need instead (its pod cannot be drawn)."""
    rows = [r for r in LAYOUTS if r is not ADOPTED]
    if not rows or not HAVE_ENV:
        return None
    r = rows[0]
    a1, b1 = max_section(r["t_ins"])
    d_eq1 = math.sqrt(4 * superellipse_area(a1, b1, N_MID) / math.pi)
    dm_ins = r["m_ins_total"] - ADOPTED["m_ins_total"]
    P_prop = P_CRUISE_LOFT_W - pd.HOTEL_W
    CD_cr = CD0_LOFT + pd.CL_CRUISE ** 2 * _DRAG_POLAR_L1(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR)[1]
    out = dict(label=r["label"], t=r["t_ins"], fits=r["fits"], a=a1, b=b1, d_eq=d_eq1, dm_ins=dm_ins,
               raise_=0.0, dm_pod=0.0, dL=0.0)
    if r["fits"]:
        A0, F0 = _pod_shell_and_frames(POD, BOXES)
        A1, F1 = _pod_shell_and_frames(r["pod"], r["boxes"])
        swet1 = dict(SWET, pod=SWET["pod"] + (A1 - A0))
        cd0_1 = drag_polar_loft(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR, swet=swet1,
                                d_eq=pod_section_dims(r["pod"])[1], L_pod=r["pod"].L)[0]
        dcd0 = cd0_1 - CD0_LOFT
        out.update(dm_pod=POD_SHELL_KG_M2 * (A1 - A0) + FRAME_KG_M * (F1 - F0), dL=r["pod"].L - L_POD_LOFT,
                   dA=A1 - A0)
    else:
        per_ratio = superellipse_perimeter(a1, b1, N_MID) / superellipse_perimeter(POD.a_max, POD.b_max, N_MID)
        dcd0 = CD0_PARTS_LOFT["pod"] * (per_ratio - 1) * (
            1 + (CD0_PARTS_LOFT["protuberances, seams, hatches"] + CD0_PARTS_LOFT["motor cooling + pusher inflow"])
            / sum(CD0_PARTS_LOFT[k] for k in ("wing", "pod", "booms (2)", "h-tail", "fins (2)")))
        out.update(raise_=wing_raise_for(r["t_ins"], X_PACK_LOFT), per_ratio=per_ratio)
    dP = P_prop * dcd0 / CD_cr
    dm_pack = dP * pd.T_ONSTATION_REQ / pd.PACK_WH_KG_USABLE
    out.update(dcd0=dcd0, dP=dP, dm_pack=dm_pack, net=dm_ins + out["dm_pod"] + dm_pack)
    return out


THICK_INS = insulation_alternative()


# ─────────────────────── 17. RE-BASELINE 2: the loft against layer 1's snapshots
# Layer 1 now carries v1 loft outputs as CITED snapshots: D_POD_EQ, the pod
# length rule pod_length() = X_LE_ROOT + c_root + POD_AFT_OF_TE, the pod mass
# rule pod_mass(L), the recovery bay aft of the TE at X_REC, and a pack solved
# hard against the turret well (X_NOSE_KIT_AFT). Each is re-derived here on the
# new wing station. Tolerances are decisions — ASSUMED:
TOL_D_EQ = 0.002           # m on the equivalent diameter
TOL_L_POD = 2 * POD_LENGTH_STEP   # m on the pod length (two search steps)
TOL_X_PACK = 2 * X_STEP    # m on the pack station (two packer steps)
TOL_X_REC = 0.025          # m on the recovery-bay centroid
TOL_SWET_FRAC = 0.05       # of the handbook wetted area
TOL_POD_MASS_FRAC = 0.10   # of the pod row — the band R-LOFT-9 weighs it to
X_TE_ROOT_PLANFORM = pd.X_LE_ROOT + pd.C_ROOT        # the planform TE pd's length rule uses
POD_AFT_OF_TE_LOFT = L_POD_LOFT - X_TE_ROOT_PLANFORM


def pack_at_layer1():
    """Layer 1's pack station in the loft: the built module's faces against
    pd.X_NOSE_KIT_AFT (the kit face pd solves against, with the bare cell
    block) and against the loft's own turret-well frame, and its aft face
    against the wing carry-through."""
    Lm = pack_module_dims(T_INS_LOFT)[0]
    well = pd.X_GIMBAL + R_TURRET + TURRET_CLEAR           # the loft's turret-aft frame
    out = {}
    for lbl, x in (("layer 1 X_PACK_C", pd.X_PACK_C), ("loft as packed", X_PACK_LOFT)):
        fwd = x - 0.5 * Lm
        out[lbl] = dict(x=x, fwd=fwd, aft=x + 0.5 * Lm,
                        m_kit=fwd - pd.X_NOSE_KIT_AFT,              # module vs pd's kit face
                        m_block_kit=x - 0.5 * BLOCK_L - pd.X_NOSE_KIT_AFT,   # pd's own (bare block) check
                        m_well=fwd - (well + ITEM_CLEAR),           # module vs the loft's frame
                        m_wing=X_LE_ROOT_ROT - (x + 0.5 * Lm),      # aft face ahead of the wing LE
                        in_run=ADOPTED["feas"] is not None and ADOPTED["feas"][0] - 1e-9 <= x
                        <= ADOPTED["feas"][1] + 1e-9)
    out["Lm"], out["well"] = Lm, well
    return out


def bay_at_layer1():
    """The recovery bay layer 1's pod length leaves aft of the root TE: the
    canopy volume a CANOPY_FILL hand-pack gets between the hatch edge and the
    bulkhead clearance, with every other item packed, against rec's canopy."""
    r1 = solve_layout(T_INS_LOFT, pd.L_POD)
    pod = r1["pod"]
    placed = [b for b in r1["boxes"] if not b.name.startswith("recovery")]
    x0, x1 = X_TE_ROOT_ROT + HATCH_CLEAR, pod.L - BULKHEAD_CLEAR
    dx = Pod.GRID
    n = max(0, int((x1 - x0) / dx))
    cap = sum(CANOPY_FILL * free_area(pod, placed, x0 + (i + 0.5) * dx) * dx for i in range(n))
    return dict(L=pod.L, x0=x0, x1=x1, cap=cap, need=V_CANOPY, fits=cap >= V_CANOPY,
                missing=[m[0] for m in r1["missing"]])


PACK_L1 = pack_at_layer1()
BAY_L1 = bay_at_layer1()
SWET_POD_TAPER_LOFT = SWET["pod"] / (math.pi * D_POD_EQ_LOFT * L_POD_LOFT)   # vs pd's 0.80 (pd's d_eq definition)
POD_MASS_RULE_AT_LOFT = pd.pod_mass(L_POD_LOFT)       # layer 1's length rule at the loft's length
CANOPY_XC = CANOPY_BOX.xc if CANOPY_BOX else float("nan")
AV_XC_LOFT = box_named(BOXES, "avionics").xc if box_named(BOXES, "avionics") else float("nan")


def convergence_rows():
    """(figure, loft, layer 1, delta, tolerance, converged?)"""
    sw5 = sum(SWET[k] for k in SWET_L1)
    return [
        ("pod d_eq, pack-bay section (m)", D_POD_EQ_LOFT, pd.D_POD_EQ, TOL_D_EQ),
        ("pod d_eq, true max section (m)", D_POD_EQ_MAX_LOFT, pd.D_POD_EQ, TOL_D_EQ),
        ("pod length (m)", L_POD_LOFT, pd.L_POD, TOL_L_POD),
        ("  pod aft of root TE (m, POD_AFT_OF_TE)", POD_AFT_OF_TE_LOFT, pd.POD_AFT_OF_TE, TOL_L_POD),
        ("pack centroid (m, X_PACK_C)", X_PACK_LOFT, pd.X_PACK_C, TOL_X_PACK),
        ("recovery-bay centroid (m, X_REC)", CANOPY_XC, pd.X_REC, TOL_X_REC),
        ("pod wetted area (m^2)", SWET["pod"], SWET_L1["pod"], TOL_SWET_FRAC * SWET_L1["pod"]),
        ("five-part wetted area (m^2)", sw5, SWET_TOTAL_L1, TOL_SWET_FRAC * SWET_TOTAL_L1),
        ("pod mass (kg, POD_MASS)", POD_MASS_LOFT, pd.POD_MASS, TOL_POD_MASS_FRAC * pd.POD_MASS),
        # A-51 (revision 3): the layer-1 stations pd now carries from this file
        ("avionics tray (m, X_AVIONICS, A-51)", AV_XC_LOFT, pd.X_AVIONICS, TOL_X_PACK),
        ("bay centroid aft of TE (m, REC_BAY_X_AFT_TE)", CANOPY_XC - X_TE_ROOT, pd.REC_BAY_X_AFT_TE, TOL_X_REC),
        ("dorsal dome (m, X_DOME, A-51)", LAYOUT["dome_info"]["x"], pd.X_DOME, TOL_X_PACK),
    ]


CONVERGENCE = [(n, a, b, a - b, tol, abs(a - b) <= tol) for n, a, b, tol in convergence_rows()]
N_CONVERGED = sum(1 for r in CONVERGENCE if r[5])


# ═══════════════════════════════════════════════════════════════ reports
def _hdr(t):
    print()
    print("=" * 88)
    print(t)
    print("=" * 88)


def inputs_report():
    print("=" * 88)
    print("FISCHER 26E — LAYER 3: THE LOFT, THE PACKAGING AND THE GEOMETRY FILES (`loft`)")
    print("=" * 88)
    print(f"  layer 1: MTOW {MTOW:.2f} kg, S_REF {S_REF:.3f} m^2, b {B_SPAN:.3f} m, c_root {C_ROOT:.3f} / "
          f"c_tip {C_TIP:.3f} m, MAC {MAC:.4f} m")
    print(f"           incidence {pd.INCIDENCE:.1f} deg, washout {pd.TWIST:.1f} deg, dihedral {pd.DIHEDRAL:.1f} deg, "
          f"X_LE_ROOT {X_LE_ROOT:.3f} m, Z_WING {pd.Z_WING:.3f} m")
    print(f"           pod L {pd.L_POD:.3f} m, d_eq {pd.D_POD_EQ:.3f} m; turret {pd.GIMBAL_D*1000:.0f} mm at x "
          f"{pd.X_GIMBAL:.2f} m, {pd.GIMBAL_EXPOSED:.0%} proud")
    print(f"           pack {pd.PACK['S']}S{pd.PACK['P']}P, {pd.PACK_MASS:.2f} kg; cell block (two layers) "
          f"{BLOCK_L*1000:.1f} x {BLOCK_W*1000:.1f} x {BLOCK_H*1000:.1f} mm ({VOL_L1['cols']} columns on "
          f"{VOL_L1['pitch']*1000:.1f} mm)")
    print(f"  layer 2: V_D {sd.V_D:.2f} m/s EAS, n +{sd.N_LIMIT_POS:.2f}/{sd.N_LIMIT_NEG:.2f}; "
          f"CG envelope {sd.CG_FWD:.2%}..{sd.CG_AFT:.2%} MAC")
    print(f"  siblings (each optional, each labelled where used):")
    print(f"    rec     {'present' if HAVE_REC else 'ABSENT'}: packed canopy {M_CANOPY_PACKED:.3f} kg at "
          f"{CANOPY_PACK_DENSITY:.0f} kg/m^3 ({CANOPY_DENSITY_SRC}) = {V_CANOPY*1000:.1f} L; airbag "
          f"{M_AIRBAG_STOWED:.3f} kg; turret station item {M_TURRET_STN:.3f} kg (rec.M_TURRET_STATION); "
          f"{'retract adopted' if TURRET_RETRACTS_LOFT else 'NO retract: the ball lands proud'} ({TURRET_RETRACTS_SRC})")
    print(f"    env     {'present' if HAVE_ENV else 'ABSENT'}: insulation options "
          + ", ".join(f"{t*1000:.0f} mm" for _, t, _m in INS_OPTIONS))
    print(f"    install {'present' if HAVE_INSTALL else 'ABSENT'}: bulkhead D {D_BULKHEAD_LOFT*1000:.0f} mm "
          f"({D_BULKHEAD_SRC}); ESC footprint {ESC_BOX[0]*1000:.0f} x {ESC_BOX[1]*1000:.0f} mm ({ESC_SRC})")
    print(f"    prop    {'present' if HAVE_PROP else 'ABSENT'}: propeller D {PROP_D_LOFT:.3f} m "
          f"({PROP_D_LOFT/0.0254:.0f} in, {PROP_SRC}); layer 1 drew {pd.PROP_D_IN:.0f} in")


def airfoil_report():
    _hdr("1. THE SD7062, FROM ITS COORDINATES (UIUC database, typed once)")
    print(f"  {len(SD7062_XZ)} points, Selig order; leading edge at index {_I_LE}")
    print(f"  t/c {TC_TABLE:.4f} at x/c {XC_MAX_T_TABLE:.3f}  (layer 1: TC_WING {pd.TC_WING:.2f} at XC_MAX_T "
          f"{pd.XC_MAX_T:.2f})")
    print(f"  camber {AIRFOIL['camber']:.4f} at x/c {AIRFOIL['x_camber']:.3f}; section area {AIRFOIL_AREA_FRAC:.4f} c^2; "
          f"perimeter {AIRFOIL_PERIM_FRAC:.4f} c")
    ff_l1 = pd.ff_wing(pd.TC_WING, pd.XC_MAX_T)
    ff_t = pd.ff_wing(TC_TABLE, XC_MAX_T_TABLE)
    print(f"  Raymer form factor on the table's t/c and x_t: {ff_t:.4f} vs layer 1's {ff_l1:.4f} "
          f"({ff_t/ff_l1-1:+.2%}) — inside the handbook's noise; layer 1 stands")
    print(f"  perimeter factor 2(1 + 0.2 t/c) the polar charges: {2*(1+0.2*pd.TC_WING):.4f}; the section's own "
          f"perimeter {AIRFOIL_PERIM_FRAC:.4f} ({AIRFOIL_PERIM_FRAC/(2*(1+0.2*pd.TC_WING))-1:+.2%})")
    print(f"  tail sections: NACA 4-digit symmetric at t/c {pd.TC_TAIL:.2f} (Abbott & von Doenhoff eq. 6.2)")


def pod_report():
    _hdr("2. THE POD — a superellipse family, sized by what it must hold (R-PD-VOL)")
    print(f"  sections |y/a|^n + |(z - z_c)/b|^n = 1; n {N_END:.0f} (round) at the turret and the bulkhead, "
          f"{N_MID:.0f} over the pack bay")
    print(f"  wall {POD_WALL_T*1000:.0f} mm, item clearance {ITEM_CLEAR*1000:.0f} mm, pack enclosure "
          f"{PACK_ENCL_T*1000:.0f} mm + insulation (ASSUMED / env)")
    if TURRET_RETRACTS_LOFT:
        print(f"  turret station: the RETRACTED ball ({pd.GIMBAL_D*1000:.0f} mm) + {TURRET_CLEAR*1000:.0f} mm + wall "
              f"-> round, r {POD.a_t*1000:.1f} mm, flat belly line z {POD.z_belly*1000:+.1f} mm")
    else:
        _a, _b, _w, _h = proud_cap_ellipse()
        print(f"  turret station (A-50, no retract): the {pd.GIMBAL_D*1000:.0f} mm ball rides {pd.GIMBAL_EXPOSED:.0%} proud "
              f"through a belly aperture; the pod holds its cap above the belly line + {TURRET_CLEAR*1000:.0f} mm "
              f"(half-chord {_w*1000:.1f}, height {_h*1000:.1f} mm)")
        print(f"    -> least-area ellipse centred on the belly line, outer {2*POD.a_t*1000:.1f} x {POD.b_t*1000:.1f} mm "
              f"above it; the pod is clipped flat at z {POD.z_belly*1000:+.1f} mm (the ball closes the aperture; its "
              f"drag is pd's turret term); section {POD.area(POD.x_t)*1e4:.1f} cm^2 vs the pack bay "
              f"{A_MAX_SECTION*1e4:.1f} cm^2")
    print(f"  pack-bay section = least-area superellipse (a = 2^(1/n) p, b = 2^(1/n) q) round the module:")
    print(f"    {'insulation':34s}{'module L x W x H mm':>24s}{'W x H mm':>14s}{'d_eq mm':>9s}")
    for lbl, t, _m in INS_OPTIONS:
        Lm, Wm, Hm = pack_module_dims(t)
        a, b = max_section(t)
        d = math.sqrt(4 * superellipse_area(a, b, N_MID) / math.pi)
        print(f"    {lbl + f' {t*1000:.0f} mm':34s}{Lm*1000:8.0f} x{Wm*1000:5.0f} x{Hm*1000:5.0f}"
              f"{2*a*1000:8.0f} x{2*b*1000:4.0f}{d*1000:9.1f}")
    print(f"  ADOPTED: {ADOPTED['label']}, {T_INS_LOFT*1000:.0f} mm -> max section {POD_W_MAX*1000:.0f} x "
          f"{POD_H_MAX*1000:.0f} mm, area {A_MAX_SECTION*1e4:.1f} cm^2")
    print(f"  TRUE max section at x {X_MAX_SECTION:.3f} m "
          f"({max_section_where()}): "
          f"d_eq {D_POD_EQ_MAX_LOFT*1000:.1f} mm; Multhopp width sqrt(int w^2 dx / L) {W_MULTHOPP_LOFT*1000:.1f} mm")
    print(f"  d_eq {D_POD_EQ_LOFT*1000:.1f} mm on the pack bay (layer 1 {pd.D_POD_EQ*1000:.1f}); length {L_POD_LOFT:.3f} m "
          f"(layer 1 {pd.L_POD:.3f}, {DL_POD:+.3f}); fineness {FINENESS_LOFT:.2f} "
          f"(layer 1 {pd.L_POD/pd.D_POD_EQ:.2f}); volume {VOL_POD*1000:.1f} L")
    print(f"  layer 1's volume closure used inside {VOL_L1['W_in']*1000:.0f} x {VOL_L1['H_in']*1000:.0f} mm; the loft's "
          f"pack bay inside is {2*(POD.a_max-POD_WALL_T)*1000:.0f} x {2*(POD.b_max-POD_WALL_T)*1000:.0f} mm")
    print(f"  tail cone from x {POD.x_taper:.3f} m at a mean {BOATTAIL_DEG:.0f} deg to the {D_BULKHEAD_LOFT*1000:.0f} mm "
          f"bulkhead; steepest local line {BOATTAIL_LOCAL_MAX_DEG:.1f} deg "
          f"({'inside' if BOATTAIL_LOCAL_MAX_DEG <= BOATTAIL_MAX_DEG else 'OVER'} the {BOATTAIL_MAX_DEG:.0f} deg limit)")
    print(f"  thrust line (bulkhead centre) z {Z_THRUST*1000:+.1f} mm; as-packed CG z {CG_Z_PACKED*1000:+.1f} mm "
          f"-> offset {(Z_THRUST-CG_Z_PACKED)*1000:+.1f} mm (R-DYN-4: `dyn` prices the moment)")
    print(f"\n  STATIONS (outer mould line; out/Fischer26E - Pod Station Offsets.txt carries every 25 mm)")
    print(f"  {'x m':>7s}{'half-W mm':>11s}{'half-H mm':>11s}{'z_c mm':>9s}{'n':>6s}{'area cm^2':>11s}"
          f"{'perim mm':>10s}{'cap mm':>9s}  note")
    notes = dict((round(x, 3), n) for n, x in FRAMES)
    xs = sorted(set([0.05, 0.10, pd.X_GIMBAL, POD.x_full, 0.5, pd.X_PACK_C, X_LE_ROOT, 0.9, 1.1, 1.3,
                     POD.x_taper, 1.6, 1.75, POD.L]))
    for x in xs:
        a, b, zc, n = POD.section(x)
        cap = wing_cap(x)
        print(f"  {x:7.3f}{a*1000:11.1f}{b*1000:11.1f}{zc*1000:9.1f}{n:6.2f}{POD.area(x)*1e4:11.1f}"
              f"{POD.perimeter(x)*1000:10.0f}{(cap*1000 if math.isfinite(cap) else float('nan')):9.1f}"
              f"  {'turret station' if x == pd.X_GIMBAL else ''}{'taper starts' if x == POD.x_taper else ''}"
              .replace("nan", "  -"))


def packing_report():
    _hdr("3. PACKAGING — every pod-internal row placed as a stated box")
    b1 = BAY_L1
    print(f"  AT LAYER 1's LENGTH ({pd.L_POD:.3f} m): " + ("everything fits" if not b1["missing"] else
          "does NOT fit: " + "; ".join(b1["missing"])))
    print(f"    the wing root covers the crown from x {X_LE_ROOT_ROT:.3f} to {X_TE_ROOT_ROT:.3f} m, leaving "
          f"{(pd.L_POD - X_TE_ROOT_ROT)*1000:.0f} mm of pod behind the trailing edge (pd.POD_AFT_OF_TE "
          f"{pd.POD_AFT_OF_TE:.3f} m);")
    under = pd.X_REC < X_TE_ROOT_ROT
    print(f"    layer 1's bay centroid X_REC {pd.X_REC:.3f} m is {'UNDER the wing' if under else 'aft of the trailing edge'}; "
          f"that bay holds {b1['cap']*1000:.1f} L at {CANOPY_FILL:.0%} fill against rec's {V_CANOPY*1000:.1f} L canopy"
          f" -> {'it fits' if b1['fits'] else 'SHORT: the pod stretches until it fits (R-REC-5)'}")
    if HAVE_REC and V_BAY_L1 == V_BAY_L1:
        print(f"    rec.bay_volume() (rec's own bay figure): {V_BAY_L1*1000:.1f} L -> "
              f"{V_CANOPY/V_BAY_L1:.2f}x the canopy it must hold")
    print(f"\n  {'insulation option':36s}{'fits':>6s}{'L_pod m':>9s}{'x_pack m':>10s}{'CG x m':>9s}{'CG %MAC':>9s}")
    for r in LAYOUTS:
        lbl = f"{r['label']} {r['t_ins'] * 1000:.0f} mm"
        if r["fits"]:
            print(f"  {lbl:36s}{'yes':>6s}{r['pod'].L:9.3f}{r['x_pack']:10.3f}{r['cg']:9.3f}"
                  f"{pd.cg_frac(r['cg']):9.2%}")
        else:
            print(f"  {lbl:36s}{'NO':>6s}   no pack station ahead of the trailing edge")
    for lbl, dz in WING_RAISE_UNFIT.items():
        print(f"    '{lbl}': the module does not fit under the carry-through ahead of the trailing edge;")
        print(f"     it would at the adopted pack station if the wing rose {dz*1000:.1f} mm (priced in section 8).")
    print(f"\n  ADOPTED LAYOUT, L_pod {L_POD_LOFT:.3f} m ({DL_POD:+.3f} m on layer 1)")
    print(f"  {'item':44s}{'x0':>7s}{'x1':>7s}{'W mm':>7s}{'z0 mm':>8s}{'z1 mm':>8s}{'x_c':>7s}{'L1 x':>7s}")
    l1x = {"battery pack module": pd.X_PACK_C, "avionics tray (Jetson, FC, GNSS, air data)": pd.X_AVIONICS,
           "ESC + heatsink": pd.X_ESC, "recovery canopy + pilot + bag": pd.X_REC,
           "landing airbag (stowed) + blower": X_BAG_PREF, TURRET_BOX_NAME: pd.X_GIMBAL}
    for b in BOXES:
        print(f"  {b.name:44s}{b.x0:7.3f}{b.x1:7.3f}{2*b.hw*1000:7.0f}{b.z0*1000:8.1f}{b.z1*1000:8.1f}"
              f"{b.xc:7.3f}{l1x.get(b.name, float('nan')):7.3f}")
    pk = box_named(BOXES, "battery pack")
    print(f"  the pack moves {DX_PACK*1000:+.0f} mm (to x {X_PACK_LOFT:.3f}) to hold layer 1's full-set CG "
          f"x {CG_TARGET:.4f} m: as packed {CG_PACKED:.4f} m ({(CG_PACKED-CG_TARGET)*1000:+.1f} mm, the "
          f"{X_STEP*1000:.0f} mm search step)")
    print(f"  feasible pack run ahead of the carry-through: x {ADOPTED['feas'][0]:.3f}..{ADOPTED['feas'][1]:.3f} m")
    if PACK_AT_FWD_LIMIT and CG_PACKED - CG_TARGET > m_grp_step():
        print(f"  UPSTREAM FINDING (A-51): the pack sits at the forward end of its run and cannot hold layer 1's CG: "
              f"{(CG_PACKED-CG_TARGET)*1000:+.1f} mm aft = {(CG_PACKED-CG_TARGET)/pd.MAC:+.2%} MAC, inside the "
              f"{pd.SM_DESIGN_MARGIN:.0%} design margin. R-PD-CG's wing station is that far forward of what loft packs.")
    if CANOPY_BOX is not None:
        print(f"  recovery bay: x {CANOPY_BOX.x0:.3f}..{CANOPY_BOX.x1:.3f} m under a {HATCH_L*1000:.0f} mm dorsal hatch, "
              f"{CANOPY_BOX.vol*1000:.1f} L housed; the hatch ends {PROP_HATCH_GAP*1000:.0f} mm ahead of the prop "
              f"plane (layer 1: {PROP_HATCH_GAP_L1*1000:.0f} mm)")
    av = box_named(BOXES, "avionics")
    if av:
        moved = abs(av.xc - pd.X_AVIONICS) > X_STEP
        print(f"  avionics: " + (f"no room at layer 1's x {pd.X_AVIONICS:.3f} (blocked by: {AVIONICS_BLOCKERS}); packed at "
                                 f"x {av.xc:.3f} ({av.xc-pd.X_AVIONICS:+.3f} m)" if moved else
                                 f"packed at layer 1's x {pd.X_AVIONICS:.3f}"))
    sl, dm = LAYOUT["sl"], LAYOUT["dome_info"]
    if abs(sl["moved"]) > 1e-9:
        print(f"  Starlink: layer 1's station leaves {sl['gap_le_l1']*1000:.1f} mm between the terminal and the wing "
              f"leading edge — not enough for the {sl['ramp']*1000:.0f} mm ramp and a {LE_GAP*1000:.0f} mm gap; moved to "
              f"x {sl['x']:.3f} ({sl['moved']:+.3f} m)")
    else:
        print(f"  Starlink: layer 1's station x {pd.X_STARLINK:.3f} holds the fairing ({STARLINK_RAMP:.0f}:1 ramps, "
              f"{sl['ramp']*1000:.0f} mm) with {sl['gap_le']*1000:.0f} mm to the wing leading edge — not moved")
    print(f"    base z {sl['z_base']*1000:.0f}, top {sl['z_top']*1000:.0f} mm; aft sky mask {sl['mask_aft']:.1f} deg "
          f"({'<' if sl['mask_aft'] < STARLINK_SKY_ELEV else 'NOT below'} {STARLINK_SKY_ELEV:.0f})")
    if dm["clear_l1"] and abs(dm["moved"]) < 1e-9:
        print(f"  dome: layer 1's x {pd.X_DOME:.3f} is clear of the hatch — not moved")
    else:
        on_hatch = CANOPY_BOX is not None and CANOPY_BOX.x0 - 0.5 * pd.DOME_D <= pd.X_DOME <= CANOPY_BOX.x1 + 0.5 * pd.DOME_D
        why = ("sits on the recovery hatch" if on_hatch else
               "is under the wing" if pd.X_DOME < X_TE_ROOT_ROT else "is off the pod")
        print(f"  dome: layer 1's x {pd.X_DOME:.3f} {why}; moved to the {dm['where']} at x {dm['x']:.3f} "
              f"({dm['moved']:+.3f} m), base z {dm['z_base']*1000:.0f} mm")
    print(f"  frames: " + ", ".join(f"{n} {x:.3f}" for n, x in FRAMES))


def wb_report():
    _hdr("4. WEIGHT AND BALANCE AS PACKED — layer 1's masses at the loft's stations")
    rows_l1 = pd.MASS_ITEMS
    rows = rows_as_packed(LAYOUT_M)
    print(f"  {'row (pd.MASS_ITEMS)':44s}{'kg L1':>8s}{'kg loft':>8s}{'x L1':>8s}{'x loft':>8s}{'dx mm':>8s}"
          f"{'z loft':>8s}")
    for a_, b_ in zip(rows_l1, rows):
        print(f"  {a_[0]:44s}{a_[1]:8.3f}{b_[1]:8.3f}{a_[2]:8.3f}{b_[2]:8.3f}{(b_[2]-a_[2])*1000:8.0f}{b_[3]:8.3f}")
    m0, x0, z0 = pd.statement()
    m1, x1, z1 = pd.statement(rows)
    print(f"  {'TOTAL':44s}{m0:8.3f}{m1:8.3f}{x0:8.4f}{x1:8.4f}{(x1-x0)*1000:8.1f}{z1:8.4f}")
    print(f"  the pod row: shell {POD_SHELL_AREA:.3f} m^2 x {POD_SHELL_KG_M2:.2f} kg/m^2 = {POD_SHELL_MASS:.3f} kg, "
          f"{len(FRAMES)} frames {POD_FRAME_MASS:.3f} kg,")
    print(f"     bulkhead {POD_BULKHEAD_MASS:.3f} kg, fillet {FILLET_MASS:.3f} kg -> {POD_MASS_LOFT:.3f} kg against "
          f"layer 1's {ROW[POD_ROW][1]:.2f} kg: {POD_MASS_DELTA:+.3f} kg (`mass` composes it)")
    print(f"\n  neutral point with the loft's pod (Multhopp term on the drawn width, {W_MULTHOPP_LOFT:.3f} m, L {L_POD_LOFT:.2f} m): "
          f"{X_NP_LOFT:.2%} MAC (layer 1 {X_NP_L1:.2%})")
    print(f"  {'fit':34s}{'kg':>8s}{'x m':>8s}{'%MAC':>8s}{'SM':>8s}{'SM +pod':>9s}   layer 1 %MAC")
    for (n_, m_, x_, f_, sm_, z_), r_m, c_l1 in zip(FIT_TABLE, FIT_TABLE_M, pd.cg_cases()):
        print(f"  {n_:34s}{m_:8.2f}{x_:8.3f}{f_:8.2%}{sm_:8.2%}{r_m[4]:9.2%}   {c_l1[3]:.2%}")
    print(f"  envelope {CG_FWD_LOFT:.2%}..{CG_AFT_LOFT:.2%} MAC (layer 1 {sd.CG_FWD:.2%}..{sd.CG_AFT:.2%}); "
          f"aft SM {SM_AFT_LOFT:.2%} ({SM_AFT_LOFT_M:.2%} with the loft's pod mass) against the "
          f"{pd.SM_GATE:.0%} gate -> {'MET' if SM_AFT_LOFT_M >= pd.SM_GATE else 'FAILED'}")
    print(f"  fwd SM {SM_FWD_LOFT:.2%} against the {pd.SM_GATE_HI:.0%} limit -> "
          f"{'MET' if SM_FWD_LOFT <= pd.SM_GATE_HI else 'FAILED'}")


def wing_report():
    _hdr("5. WING, BOOMS, TAIL, FILLET, PYLONS")
    area = wing_area_from_sections()
    print(f"  wing lofted tip to tip on {2*N_WING_HALF + 1} stations: planform area from the sections "
          f"{area:.6f} m^2 (S_REF {S_REF:.6f}); projected span {B_SPAN*math.cos(DIHEDRAL_RAD):.4f} m "
          f"(b {B_SPAN:.4f} along the dihedral)")
    tip = wing_point(B_SPAN / 2, 0.25, 0.0)
    print(f"  tip c/4 at z {tip[2]:.3f} m ({tip[2]-pd.Z_WING:+.3f} on the root); tip incidence "
          f"{math.degrees(wing_twist(B_SPAN/2)):.1f} deg; root LE x {X_LE_ROOT_ROT:.3f}, TE x {X_TE_ROOT_ROT:.3f} m "
          f"after incidence")
    print(f"  mesh volume {MESH['wing'].volume()*1000:.2f} L vs section-area integral "
          f"{wing_volume_analytic()*1000:.2f} L")
    eta_a = 1 - pd.FRAC_AILERON_B
    print(f"  ailerons: eta {eta_a:.2f}..1.00 (y {eta_a*B_SPAN/2:.3f}..{B_SPAN/2:.3f} m), hinge at "
          f"{1-pd.FRAC_AILERON_C:.0%} chord")
    mg = mast_geometry(1)
    print(f"  mast-gimbal pylon at eta {mg['eta']:.2f} (y {mg['y']:.3f} m), x {mg['x']:.3f}: pod centre z "
          f"{mg['z']:.3f}, wing underside {mg['z_wing']:.3f} -> pylon {mg['pylon_L']*1000:.0f} mm, chord "
          f"{PYLON_CHORD*1000:.0f} mm; {'inboard of' if mg['eta'] < eta_a else 'UNDER'} the aileron")
    print(f"  booms: {pd.BOOM_D*1000:.0f} mm at y +/-{Y_BOOM:.3f} m, x {X_BOOM_0:.3f}..{X_BOOM_1:.3f} m "
          f"({L_BOOM:.3f} m), axis z {Z_BOOM:.3f} m through the wing box (layer 1's row z {Z_BOOM_L1:.3f})")
    print(f"  h-tail: {pd.B_HT:.3f} x {pd.C_HT:.3f} m at z {Z_HT:.3f} m, c/4 x {pd.X_TAIL_QC:.3f}; fins "
          f"{pd.C_VT:.3f} x {pd.B_VT:.3f} m, z {Z_FIN_0:.3f}..{Z_FIN_1:.3f} m")
    print(f"  wing-body junction (R-PD-FILLET): {L_JUNCTION:.3f} m both sides — the pod crown meets the "
          f"wing's lower surface")
    print(f"    fillet r {FILLET_R*1000:.0f} mm drawn: wetted {FILLET_DSWET:+.4f} m^2 (right-angle bound), "
          f"{FILLET_MASS:.3f} kg; the polar's Q = {pd.Q_INTERFERENCE['wing']:.2f} now has geometry under it")


def wing_area_from_sections(n=400):
    """Planform area integrated from the lofted sections' true chords along the
    span coordinate — the check that the loft is layer 1's wing."""
    tot = 0.0
    ds = B_SPAN / n
    for i in range(n):
        s = -B_SPAN / 2 + (i + 0.5) * ds
        le = wing_point(s, 0.0, 0.0)
        te = wing_point(s, 1.0, 0.0)
        tot += math.dist(le, te) * ds
    return tot


def wing_volume_analytic():
    """Section area x chord^2 integrated: 2 A (b/2) c_r^2 (1 + l + l^2) / 3."""
    lam = pd.TAPER
    return AIRFOIL_AREA_FRAC * 2 * (B_SPAN / 2) * C_ROOT ** 2 * (1 + lam + lam * lam) / 3


def drag_report():
    _hdr("6. WHAT THE LOFT DOES TO THE DRAG — pd.drag_polar() on mesh-integrated areas")
    print(f"  {'component':22s}{'handbook m^2':>14s}{'mesh m^2':>10s}{'ratio':>8s}   basis")
    for k in ("wing", "pod", "booms (2)", "h-tail", "fins (2)"):
        print(f"  {k:22s}{SWET_L1[k]:14.4f}{SWET[k]:10.4f}{SWET[k]/SWET_L1[k]:8.3f}   "
              f"{'exposed (outside the pod), fillet' if k == 'wing' else ''}"
              f"{'outside wing/turret/fairings, fillet' if k == 'pod' else ''}")
    for k in ("Starlink fairing", "dome"):
        print(f"  {k:22s}{'(CdA)':>14s}{SWET[k]:10.4f}{'':8s}   charged by layer 1 as an excrescence")
    print(f"  total wetted, five parts: {sum(SWET[k] for k in SWET_L1):.3f} m^2 vs {SWET_TOTAL_L1:.3f} handbook")
    print(f"  set for the re-run: D_POD_EQ {D_POD_EQ_MAX_LOFT:.4f} (true max section, the fineness), L_POD {L_POD_LOFT:.3f}, BOOM_L_FRAC "
          f"{BOOM_L_FRAC_LOFT:.3f}; restored after")
    print(f"\n  {'part':34s}{'layer 1':>10s}{'loft':>10s}{'delta':>10s}")
    for k in CD0_PARTS_L1:
        print(f"  {k:34s}{CD0_PARTS_L1[k]:10.5f}{CD0_PARTS_LOFT[k]:10.5f}{CD0_PARTS_LOFT[k]-CD0_PARTS_L1[k]:+10.5f}")
    print(f"  {'CD0':34s}{CD0_L1:10.5f}{CD0_LOFT:10.5f}{DCD0:+10.5f}  ({DCD0/CD0_L1:+.2%})")
    print(f"  cruise: {PERF_L1['V']:.2f} -> {PERF_LOFT['V']:.2f} m/s, L/D {PERF_L1['LD']:.2f} -> {PERF_LOFT['LD']:.2f}, "
          f"{PERF_L1['P']:.0f} -> {PERF_LOFT['P']:.0f} W")
    print(f"  on station (design field, ISA, frozen pack): {PERF_L1['t']:.3f} -> {PERF_LOFT['t']:.3f} h "
          f"({DT_ONSTATION_H*60:+.1f} min) against {pd.T_ONSTATION_REQ:.1f} h -> "
          f"{'MET' if PERF_LOFT['t'] >= pd.T_ONSTATION_REQ else 'FAILED'}")
    dpod = CD0_PARTS_LOFT["pod"] - CD0_PARTS_L1["pod"]
    dwing = CD0_PARTS_LOFT["wing"] - CD0_PARTS_L1["wing"]
    print(f"  the pod part moves {dpod:+.5f} (the drawn pod, {DL_POD:+.3f} m on layer 1's length); the wing part "
          f"{dwing:+.5f}: the handbook")
    print(f"  wets the full S_REF on both faces, the mesh does not wet the {SWET_L1['wing']-SWET['wing']:.3f} m^2 inside "
          f"the pod — {'the net is a saving' if DCD0 < 0 else 'the net is a penalty'}.")


def clearance_report():
    _hdr("7. CLEARANCES — prop, slipstream, ground, roll, turret field of regard")
    print(f"  prop plane x {X_PROP:.3f} m ({X_PROP_SRC}), D {PROP_D_LOFT:.3f} m, thrust line z {Z_THRUST:.3f} m")
    print(f"    tip to boom skin {PROP_BOOM_CLEAR*1000:.0f} mm; disc to h-tail LE {PROP_TAIL_AXIAL:.3f} m axially")
    print(f"    slipstream (actuator disc far-wake radius): cruise {R_WAKE_CRUISE*1000:.0f} mm, launch "
          f"{R_WAKE_LAUNCH*1000:.0f} mm, static {R_WAKE_STATIC*1000:.0f} mm")
    inwake = HT_OFFSET < R_WAKE_CRUISE
    print(f"    h-tail {HT_OFFSET*1000:.0f} mm above the thrust line -> {'INSIDE' if inwake else 'outside'} the "
          f"cruise slipstream, {'INSIDE' if HT_OFFSET < R_WAKE_STATIC else 'outside'} the static one;")
    print(f"    at layer 1's own Z_TAIL the tail would sit {(pd.Z_TAIL - Z_THRUST)*1000:.0f} mm above it -> "
          f"{'INSIDE' if pd.Z_TAIL - Z_THRUST < R_WAKE_LAUNCH else 'outside'} the launch wake too;")
    print(f"    layer 1's ETA_TAIL {pd.ETA_TAIL:.2f} assumes the tail is OUT of the wash (A-39: `dyn` prices it, R-LOFT-6)")
    print(f"\n  GROUND at airbag contact. Bag h0 {H0_BAG*1000:.0f} mm ({H0_BAG_SRC}; the turret "
          f"{'retracts' if TURRET_RETRACTS_LOFT else 'lands ' + format(PROUD_LAND_LOFT*1000, '.0f') + ' mm proud'}), "
          f"settled {H_SETTLED_BAG*1000:.0f} mm ({H_SETTLED_SRC}), emptied {H_RES_BAG*1000:.0f} mm (rec residual), hang "
          f"{THETA_HANG:.0f} deg nose-up (rec); bag stowed at x {X_BAG_LOFT:.3f} ({BAG_CG_OFFSET*1000:+.0f} mm on the CG)")
    print(f"  {'low point':40s}{'first contact mm':>18s}{'settled, level':>16s}{'emptied, level':>16s}"
          f"{'emptied, hung':>15s}")
    for (n_, h1), (_, h0), (_, h2), (_, h3) in zip(GROUND_CONTACT, GROUND_SETTLED, GROUND_REST, GROUND_REST_PITCHED):
        flag = "  STRIKES" if min(h1, h0) < 0 else ("  strikes only on an emptied bag" if h2 < 0 else "")
        print(f"  {n_:40s}{h1*1000:18.0f}{h0*1000:16.0f}{h2*1000:16.0f}{h3*1000:15.0f}{flag}")
    print(f"  roll at rest on the bag before contact: " +
          "; ".join(f"{n_} {a:.1f} deg" for n_, a in ROLL_MARGIN))
    print(f"\n  TURRET FIELD OF REGARD, deployed ball at z {LAYOUT['gimbal_z']*1000:.0f} mm, ray-marched "
          f"({FOR_AZ_STEP:.0f} x {FOR_EL_STEP:.0f} deg grid, {FOR_MARCH*1000:.0f} mm steps to {FOR_RANGE:.1f} m)")
    print(f"    clear {FOR_CLEAR_FRAC:.1%} of the solid angle from nadir to +10 deg; blocked by " +
          ", ".join(f"{k} {v:.1%}" for k, v in FOR_BLOCKERS.items()))
    line = "    highest clear elevation by azimuth (0 = ahead, 90 = starboard):"
    print(line)
    az = sorted(FOR_TOP_EL)
    for i in range(0, len(az), 12):
        print("      " + "  ".join(f"{a:3.0f}:{(FOR_TOP_EL[a] if FOR_TOP_EL[a] is not None else TURRET_EL_MIN):+4.0f}"
                                  for a in az[i:i + 12]))


def alternative_report():
    _hdr("8. THE PRICED ALTERNATIVE — the insulation option not adopted")
    print(f"  adopted: {ADOPTED['label']} {T_INS_LOFT*1000:.0f} mm — rule: {ADOPTION_RULE}")
    t = THICK_INS
    if t is None:
        print("  no other insulation option (env absent or a single option); nothing to price.")
        return
    print(f"  alternative: {t['label']} {t['t']*1000:.0f} mm — foam + heater energy {t['dm_ins']:+.3f} kg (env's trade)")
    if t["fits"]:
        print(f"  it FITS: section {2*t['a']*1000:.0f} x {2*t['b']*1000:.0f} mm, d_eq {t['d_eq']*1000:.1f} mm "
              f"({(t['d_eq']-D_POD_EQ_LOFT)*1000:+.1f}), pod {t['dL']:+.3f} m long, shell {t['dA']:+.3f} m^2")
        print(f"    pod shell + frames {t['dm_pod']:+.3f} kg; CD0 {t['dcd0']:+.5f} (the loft polar on its pod) -> "
              f"{t['dP']:+.1f} W -> {t['dm_pack']:+.3f} kg of pack for the same {pd.T_ONSTATION_REQ:.1f} h")
    else:
        print(f"  it does NOT fit: the module is {pack_module_dims(t['t'])[2]*1000:.0f} mm tall and needs the wing "
              f"{t['raise_']*1000:.1f} mm higher (pd.Z_WING); section perimeter x{t['per_ratio']:.3f} -> "
              f"CD0 {t['dcd0']:+.5f} (estimate) -> {t['dP']:+.1f} W -> {t['dm_pack']:+.3f} kg of pack")
    print(f"  NET on the aircraft {t['net']:+.3f} kg -> "
          f"{'the alternative is LIGHTER: a finding for env (R-LOFT-7)' if t['net'] < 0 else 'the adopted option stands'}")


def mesh_report():
    _hdr("9. THE MESH AND THE GEOMETRY FILES")
    print(f"  {'component':22s}{'verts':>7s}{'tris':>7s}{'V-E+F':>7s}{'closed':>8s}{'area m^2':>10s}{'vol L':>9s}")
    for m in MESHES:
        print(f"  {m.name:22s}{len(m.v):7d}{len(m.f):7d}{m.euler()[0]:7d}{'yes' if m.is_closed() else 'NO':>8s}"
              f"{m.area():10.4f}{m.volume()*1000:9.3f}")
    print(f"  {N_COMPONENTS} closed components, {N_TRIANGLES:,} triangles, Euler characteristic sum "
          f"{EULER_TOTAL} = 2 x {N_COMPONENTS}")
    sph = spheroid_check()
    print(f"  area check on an analytic prolate spheroid lofted by the same code ({sph['L']:.2f} x "
          f"{2*sph['b']:.3f} m): mesh {sph['mesh']:.5f} vs exact {sph['exact']:.5f} m^2 ({sph['err']:+.3%})")
    print(f"  pod mesh volume {MESH['pod'].volume()*1000:.2f} L vs section integral {VOL_POD*1000:.2f} L")


def spheroid_check(L=None, b=None):
    """Loft a prolate spheroid on the pod's own ring count and compare its mesh
    area with the closed form 2 pi b^2 (1 + (a / (b e)) asin e)."""
    L = L_POD_LOFT if L is None else L
    b = D_POD_EQ_LOFT / 2 if b is None else b
    a = L / 2
    m = build_body("spheroid", 0.0, L, lambda xi: b * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)),
                   lambda xi: b * math.sqrt(max(0.0, 1 - (2 * xi - 1) ** 2)), 0.0, 0.0,
                   m=N_RING_POD, k=len(pod_stations(POD)))
    e = math.sqrt(1 - (b / a) ** 2)
    exact = 2 * math.pi * b * b * (1 + a / (b * e) * math.asin(e))
    return dict(L=L, b=b, mesh=m.area(), exact=exact, err=m.area() / exact - 1,
                vol=m.volume(), vol_exact=4 / 3 * math.pi * a * b * b, euler=m.euler()[0])


def convergence_report():
    _hdr("RE-BASELINE 2 CONVERGENCE — the loft against the snapshots layer 1 now carries")
    print(f"  {'figure':42s}{'loft':>10s}{'layer 1':>10s}{'delta':>10s}{'tol':>9s}  verdict")
    for n_, a_, b_, d_, tol, ok_ in CONVERGENCE:
        print(f"  {n_:42s}{a_:10.3f}{b_:10.3f}{d_:+10.3f}{tol:9.3f}  {'CONVERGED' if ok_ else 'OUTSIDE — finding'}")
    print(f"  {N_CONVERGED} of {len(CONVERGENCE)} converged. Pod mass by layer 1's own rule at the loft's length: "
          f"pd.pod_mass({L_POD_LOFT:.3f}) = {POD_MASS_RULE_AT_LOFT:.3f} kg ({POD_MASS_LOFT - POD_MASS_RULE_AT_LOFT:+.3f} "
          f"is section, frames and fillet, not length)")
    print(f"  the pod's wetted area over pi d_eq L is {SWET_POD_TAPER_LOFT:.3f} on the mesh against the 0.80 taper factor "
          f"pd.drag_polar() charges")
    pk = PACK_L1
    print(f"\n  THE PACK AGAINST THE TURRET WELL AND THE CARRY-THROUGH (module {pk['Lm']*1000:.0f} mm long at "
          f"{T_INS_LOFT*1000:.0f} mm insulation; pd.X_NOSE_KIT_AFT {pd.X_NOSE_KIT_AFT:.3f} m, loft turret frame "
          f"{pk['well']:.3f} m + {ITEM_CLEAR*1000:.0f} mm)")
    print(f"  {'station':22s}{'x m':>7s}{'fwd face':>9s}{'vs kit (block)':>16s}{'vs kit (module)':>17s}"
          f"{'vs frame':>10s}{'to wing LE':>11s}  in run")
    for lbl in ("layer 1 X_PACK_C", "loft as packed"):
        r = pk[lbl]
        print(f"  {lbl:22s}{r['x']:7.3f}{r['fwd']:9.3f}{r['m_block_kit']*1000:+14.1f} mm{r['m_kit']*1000:+15.1f} mm"
              f"{r['m_well']*1000:+8.1f} mm{r['m_wing']*1000:+9.0f} mm  {'yes' if r['in_run'] else 'NO'}")
    r = pk["layer 1 X_PACK_C"]
    print(f"  layer 1 checks the BARE cell block against its kit face ({r['m_block_kit']*1000:+.1f} mm); the built module "
          f"is {pk['Lm'] - BLOCK_L:.3f} m longer and {'clears' if r['m_kit'] >= 0 else 'OVERLAPS'} that face by "
          f"{abs(r['m_kit'])*1000:.1f} mm; against the loft's drawn frame it "
          f"{'clears' if r['m_well'] >= 0 else 'OVERLAPS'} by {abs(r['m_well'])*1000:.1f} mm.")
    print(f"  the pack is {'entirely forward of' if r['m_wing'] > 0 else 'UNDER'} the wing carry-through "
          f"({r['m_wing']*1000:+.0f} mm to the root LE at x {X_LE_ROOT_ROT:.3f} m).")
    b = BAY_L1
    print(f"\n  THE RECOVERY BAY ON LAYER 1's POD ({b['L']:.3f} m): x {b['x0']:.3f}..{b['x1']:.3f} m aft of the root TE "
          f"holds {b['cap']*1000:.1f} L at {CANOPY_FILL:.0%} fill against rec's {b['need']*1000:.1f} L -> "
          f"{'FITS' if b['fits'] else 'SHORT by ' + format((b['need'] - b['cap']) * 1000, '.1f') + ' L'}")
    print(f"  the loft's bay: x {CANOPY_BOX.x0:.3f}..{CANOPY_BOX.x1:.3f} m, {CANOPY_BOX.vol*1000:.1f} L, on a "
          f"{L_POD_LOFT:.3f} m pod ({DL_POD:+.3f} m): layer 1's POD_AFT_OF_TE would be {POD_AFT_OF_TE_LOFT:.3f} m "
          f"(it carries {pd.POD_AFT_OF_TE:.3f})")
    print(f"\n  AFT STATIC MARGIN as packed (loft neutral point {X_NP_LOFT:.2%} MAC): {SM_AFT_LOFT:.2%} on layer 1's "
          f"masses, {SM_AFT_LOFT_M:.2%} with the loft's pod mass, against the {pd.SM_GATE:.0%} gate -> "
          f"{'MET' if SM_AFT_LOFT_M >= pd.SM_GATE else 'FAILED'} (layer 1: {pd.static_margin_aft():.2%})")


def upstream_report():
    _hdr("UPSTREAM FINDING — numbers in layers 1-2 (and siblings) the loft contradicts")
    sl, dm = LAYOUT["sl"], LAYOUT["dome_info"]
    conv = {r[0]: r for r in CONVERGENCE}
    fs = []
    if not conv["pod length (m)"][5]:
        why = (f"on the pod layer 1's rule draws, the bay aft of the root TE holds {BAY_L1['cap']*1000:.1f} L against "
               f"rec's {V_CANOPY*1000:.1f} L packed canopy" if not BAY_L1["fits"] else
               "every item fits at layer 1's length; the loft's least length differs by the search")
        fs.append(f"fischer26e_pd.py POD_AFT_OF_TE = {pd.POD_AFT_OF_TE:.3f} m (L_POD {pd.L_POD:.3f} m): {why}. "
                  f"Corrected: POD_AFT_OF_TE {POD_AFT_OF_TE_LOFT:.3f} m, L_POD {L_POD_LOFT:.3f} m ({DL_POD:+.3f}); "
                  f"motor, ESC and prop plane move aft by the same amount.")
    if not conv["recovery-bay centroid (m, X_REC)"][5]:
        fs.append(f"fischer26e_pd.py X_REC = {pd.X_REC:.3f} m (REC_BAY_X_AFT_TE {pd.REC_BAY_X_AFT_TE:.2f}): the "
                  f"{V_CANOPY*1000:.1f} L canopy packs over x {CANOPY_BOX.x0:.3f}..{CANOPY_BOX.x1:.3f} m, centroid "
                  f"{CANOPY_BOX.xc:.3f} m ({CANOPY_BOX.xc - pd.X_REC:+.3f}).")
    if not dm["clear_l1"]:
        fs.append(f"fischer26e_pd.py X_DOME = {pd.X_DOME:.3f} m sits on the recovery hatch "
                  f"({CANOPY_BOX.x0:.3f}..{CANOPY_BOX.x1:.3f} m). Corrected: {dm['x']:.3f} m, {dm['where']}.")
    if abs(sl["moved"]) > 1e-9:
        fs.append(f"fischer26e_pd.py X_STARLINK = {pd.X_STARLINK:.3f} m: the fairing's aft ramp would reach the wing "
                  f"leading edge. Corrected: {sl['x']:.3f} m.")
    if not conv["pod d_eq, pack-bay section (m)"][5]:
        fs.append(f"fischer26e_pd.py D_POD_EQ = {pd.D_POD_EQ:.4f} m: the least section round the {T_INS_LOFT*1000:.0f} "
                  f"mm-insulated module is {POD_W_MAX*1000:.0f} x {POD_H_MAX*1000:.0f} mm, d_eq {D_POD_EQ_LOFT:.4f} m.")
    if not conv["pod d_eq, true max section (m)"][5]:
        fs.append(f"fischer26e_pd.py D_POD_EQ = {pd.D_POD_EQ:.4f} m is the pack-bay section; the drawn pod's max "
                  f"section is at x {X_MAX_SECTION:.3f} m "
                  f"({max_section_where()}), "
                  f"d_eq {D_POD_EQ_MAX_LOFT:.4f} m: the form factor's fineness is {L_POD_LOFT/D_POD_EQ_MAX_LOFT:.2f}, not "
                  f"{pd.L_POD/pd.D_POD_EQ:.2f}, and the Multhopp width {W_MULTHOPP_LOFT:.4f} m moves x_np "
                  f"{X_NP_LOFT - X_NP_L1:+.2%} MAC.")
    if not conv["pack centroid (m, X_PACK_C)"][5]:
        fs.append(f"fischer26e_pd.py X_PACK_C = {pd.X_PACK_C:.3f} m: holding layer 1's full-set CG on the loft's "
                  f"stations needs {X_PACK_LOFT:.3f} m ({DX_PACK*1000:+.0f} mm).")
    pk = PACK_L1["layer 1 X_PACK_C"]
    if pk["m_kit"] < 0 or not pk["in_run"]:
        fs.append(f"fischer26e_pd.py X_NOSE_KIT_AFT / pack_station_to_close(): layer 1 butts the BARE cell block "
                  f"({BLOCK_L*1000:.0f} mm) against the kit face; the built module ({PACK_L1['Lm']*1000:.0f} mm with "
                  f"{T_INS_LOFT*1000:.0f} mm foam and enclosure) at X_PACK_C {pd.X_PACK_C:.3f} m overlaps it by "
                  f"{-pk['m_kit']*1000:.1f} mm (the same bare-block error as v1 A-12, lengthwise); against the loft's "
                  f"drawn turret frame the margin is {pk['m_well']*1000:+.1f} mm, and "
                  + (f"the module fits the drawn pod there." if pk["in_run"] else
                     f"the drawn pod cannot take the module there: its feasible run starts at x "
                     f"{ADOPTED['feas'][0]:.3f} m ({(ADOPTED['feas'][0] - pd.X_PACK_C)*1000:+.0f} mm), where the "
                     f"nose transition has become the pack-bay section."))
    av = box_named(BOXES, "avionics")
    if av and abs(av.xc - pd.X_AVIONICS) > TOL_X_PACK:
        fs.append(f"fischer26e_pd.py X_AVIONICS = {pd.X_AVIONICS:.3f} m (A-51 snapshot): on the loft's layout the "
                  f"tray has no room there (blocked by: {AVIONICS_BLOCKERS}); packed at {av.xc:.3f} m "
                  f"({av.xc - pd.X_AVIONICS:+.3f}).")
    if HT_OFFSET < R_WAKE_CRUISE or (pd.Z_TAIL - Z_THRUST) < R_WAKE_LAUNCH:
        fs.append(f"fischer26e_pd.py ETA_TAIL = {pd.ETA_TAIL:.2f} 'OUT of the prop wash' (A-39): the drawn h-tail is "
                  f"{HT_OFFSET*1000:.0f} mm above the thrust line (booms through the wing box; "
                  f"{(pd.Z_TAIL - Z_THRUST)*1000:.0f} mm at layer 1's own Z_TAIL) against far-wake radii of "
                  f"{R_WAKE_CRUISE*1000:.0f} mm (cruise) and {R_WAKE_LAUNCH*1000:.0f} mm (launch): the tail is IN the "
                  f"wash; `dyn` prices eta_t power-on and the trim step (R-DYN-4, R-LOFT-6).")
    if abs(pd.ff_wing(TC_TABLE, XC_MAX_T_TABLE) / pd.ff_wing(pd.TC_WING, pd.XC_MAX_T) - 1) > 0.01:
        fs.append(f"fischer26e_pd.py XC_MAX_T = {pd.XC_MAX_T:.2f}: the SD7062 table puts it at {XC_MAX_T_TABLE:.3f}.")
    if not conv["pod mass (kg, POD_MASS)"][5]:
        fs.append(f"fischer26e_pd.py POD_MASS = {pd.POD_MASS:.3f} kg: the drawn shell, {len(FRAMES)} frames, bulkhead "
                  f"and fillet come to {POD_MASS_LOFT:.3f} kg ({POD_MASS_DELTA:+.3f}); pd.pod_mass() at the loft's "
                  f"length gives {POD_MASS_RULE_AT_LOFT:.3f}.")
    if not conv["pod wetted area (m^2)"][5]:
        fs.append(f"fischer26e_pd.py drag_polar() pod wetted area pi d_eq L x 0.80 = {SWET_L1['pod']:.3f} m^2: the "
                  f"mesh wets {SWET['pod']:.3f} m^2 (an effective factor {SWET_POD_TAPER_LOFT:.3f}); the five-part "
                  f"CD0 moves {DCD0:+.5f}.")
    if THICK_INS and THICK_INS["net"] < 0:
        fs.append(f"fischer26e_env.py INS_T_ADOPTED {T_INS_LOFT*1000:.0f} mm: the {THICK_INS['t']*1000:.0f} mm option "
                  f"{'fits the loft' if THICK_INS['fits'] else 'needs the wing ' + format(THICK_INS['raise_']*1000, '.1f') + ' mm higher'}"
                  f" and is {-THICK_INS['net']:.3f} kg lighter on the whole aircraft (section 8).")
    if not fs:
        fs.append("none: every re-derived figure converges on layer 1's snapshot.")
    for i, f in enumerate(fs, 1):
        words, line = f.split(), f"  {i}. "
        for w in words:
            if len(line) + len(w) + 1 > 94:
                print(line)
                line = "     "
            line += w + " "
        print(line.rstrip())


def requirements():
    """R-LOFT-* with acceptance numbers, and the upstream requirements closed."""
    worst_prop = min(h for n_, h in GROUND_REST if n_.startswith("prop blade stopped"))
    worst_mast = min(h for n_, h in GROUND_REST if n_.startswith("mast tip"))
    return [
        ("R-LOFT-1", f"pod length {L_POD_LOFT:.3f} m ({DL_POD:+.3f} on layer 1), {POD_AFT_OF_TE_LOFT:.3f} m aft of "
                     f"the root TE, with the recovery hatch aft of the TE; `mass`/`dyn` re-close on the motor "
                     f"{DL_POD:+.3f} m and the pack {DX_PACK*1000:+.0f} mm."),
        ("R-LOFT-2", f"the propeller is PARKED horizontal (+/-15 deg) before touchdown: a blade stopped vertical is "
                     f"{-worst_prop*1000:.0f} mm below the ground at rest on the bag; acceptance: bench park test, 20/20."),
        ("R-LOFT-3", f"the mast gimbals are parked with no mast below horizontal before touchdown: a mast pointing "
                     f"down is {-worst_mast*1000:.0f} mm into the ground at rest; acceptance as R-LOFT-2."),
        ("R-LOFT-4", (f"the turret is retracted before touchdown (deployed, the ball is {-BALL_CLEAR_EMPTIED*1000:.0f} mm "
                      f"below the ground at rest) — the nose is drawn for rec's retract; the retract is not optional."
                      if TURRET_RETRACTS_LOFT else
                      f"the turret lands PROUD (A-50, no retract): on rec's {H0_BAG*1000:.0f} mm bag the ball is "
                      f"{BALL_CLEAR_CONTACT*1000:.0f} mm clear at first contact and {BALL_CLEAR_SETTLED*1000:.0f} mm on "
                      f"the settled bag, but {-BALL_CLEAR_EMPTIED*1000:.0f} mm into the ground on an emptied one: the "
                      f"flap vent's reseal is load-bearing; acceptance: rec's drop test, ball clear at rest >= "
                      f"{(rec.BALL_REST_CLEAR if HAVE_REC else 0.03)*1000:.0f} mm, 10/10.")),
        ("R-LOFT-5", f"fillet r {FILLET_R*1000:.0f} mm verified by oil flow or tufts at Re "
                     f"{pd.reynolds(pd.RHO_CR, pd.V_CRUISE_DESIGN, C_ROOT, pd.MU_CR):,.0f}: no junction separation "
                     f"at CL {pd.CL_CRUISE:.2f}; else the polar carries Q {pd.Q_WING_UNFILLETED:.2f}."),
        ("R-LOFT-6", f"the h-tail is {HT_OFFSET*1000:.0f} mm above the thrust line, "
                     f"{'inside' if HT_OFFSET < R_WAKE_CRUISE else 'outside'} the {R_WAKE_CRUISE*1000:.0f} mm cruise "
                     f"slipstream: a power-on/off trim test; acceptance: trim change idle -> climb power < 2 deg "
                     f"elevator (R-DYN-4, which `dyn` predicts on the upper-bound wake)."),
        ("R-LOFT-7", (f"decision for `env`/`mass`: the {THICK_INS['t']*1000:.0f} mm insulation "
                      + (f"fits the loft (pod {THICK_INS['dL']:+.3f} m, d_eq {THICK_INS['d_eq']*1000:.0f} mm)"
                         if THICK_INS['fits'] else f"needs the wing {THICK_INS['raise_']*1000:.1f} mm higher")
                      + f" at a net {THICK_INS['net']:+.3f} kg on the aircraft against the adopted "
                      f"{T_INS_LOFT*1000:.0f} mm.") if THICK_INS else "no alternative to price."),
        ("R-LOFT-8", f"the first pod off the tool is measured against out/Fischer26E - Pod Station Offsets.txt: every frame "
                     f"within +/-2 mm, the pack module passes the bay with {ITEM_CLEAR*1000:.0f} mm clearance."),
        ("R-LOFT-9", f"the pod is weighed: {POD_MASS_LOFT:.2f} kg +/-10% (shell, frames, bulkhead, fillet), else "
                     f"POD_SHELL_KG_M2 / FRAME_KG_M are re-set from the weighed part."),
        ("R-LOFT-10", f"tail-cone tufts at cruise and at climb power: attached flow on the "
                      f"{BOATTAIL_LOCAL_MAX_DEG:.1f} deg local boat-tail (limit {BOATTAIL_MAX_DEG:.0f})."),
    ]


CLOSED = (
    ("R-PD-VOL", "the pack fits in two layers inside a solved pack-bay section; the pod is re-sectioned"),
    ("R-PD-FILLET", "the fillet is drawn and billed (area, mass); verification is R-LOFT-5"),
    ("R-REC-5", "the recovery bay is drawn aft of the trailing edge and houses the packed system"),
    ("R-INSTALL-9", "the pack-bay frames are drawn at the module's faces (frames table)"),
    ("R-DYN-4 (geometry)", "the thrust line is set by the bulkhead centre; its offset from the CG is printed"),
)


def requirements_report():
    _hdr("REQUIREMENTS — closed by this file, and issued by it")
    for k, why in CLOSED:
        print(f"  CLOSED  {k:19s}{why}")
    for k, txt in requirements():
        words, line = txt.split(), f"  {k:10s}"
        for w in words:
            if len(line) + len(w) + 1 > 94:
                print(line)
                line = " " * 12
            line += w + " "
        print(line.rstrip())


# ═══════════════════════════════════════════════════════ geometry writers
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUTPUT_FILES = ("Fischer26E - Loft Outer Mould Line.obj", "Fischer26E - Pod Sections.dxf", "Fischer26E - Loft General Arrangement 3-View.svg", "Fischer26E - Loft Inboard Profile.svg",
                "Fischer26E - Pod Station Offsets.txt")


def _f(v):
    s = f"{v:.5f}"
    return "0.00000" if s == "-0.00000" else s


def obj_text():
    lines = ["# Fischer 26E outer mould line — generated by fischer26e_loft.py (Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.)",
             "# units m; x aft from the pod nose, y starboard, z up; closed triangle meshes"]
    base = 0
    for m in MESHES:
        lines.append(f"o {m.name}")
        lines += [f"v {_f(x)} {_f(y)} {_f(z)}" for x, y, z in m.v]
        lines += [f"f {a + 1 + base} {b + 1 + base} {c + 1 + base}" for a, b, c in m.f]
        base += len(m.v)
    return "\n".join(lines) + "\n"


def _dxf_poly(out, layer, pts, closed=True):
    out += ["0", "POLYLINE", "8", layer, "66", "1", "70", "1" if closed else "0"]
    for x, y in pts:
        out += ["0", "VERTEX", "8", layer, "10", _f(x), "20", _f(y), "30", "0.0"]
    out += ["0", "SEQEND", "8", layer]


def _dxf_text(out, layer, x, y, h, txt):
    out += ["0", "TEXT", "8", layer, "10", _f(x), "20", _f(y), "30", "0.0", "40", _f(h), "1", txt]


DXF_FRAME_PITCH = 0.05     # m between drawn pod frames
DXF_CELL = 0.40            # m, layout grid for the frame sheet
DXF_COLS = 10


def dxf_frame_stations():
    n = int(POD.L / DXF_FRAME_PITCH)
    xs = [DXF_FRAME_PITCH * i for i in range(1, n + 1)] + [x for _, x in FRAMES] + [POD.L]
    return sorted(set(round(x, 4) for x in xs if 0 < x <= POD.L))


def dxf_text():
    out = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "6", "0", "ENDSEC",
           "0", "SECTION", "2", "ENTITIES"]
    xs = dxf_frame_stations()
    for k, x in enumerate(xs):
        cx, cy = (k % DXF_COLS) * DXF_CELL, -(k // DXF_COLS) * DXF_CELL
        a, b, zc, n = POD.section(x)
        pts = clipped_ring(a, b, zc, n, POD.z_belly, 64)
        _dxf_poly(out, "POD_FRAMES", [(cx + y, cy + z) for y, z in pts])
        cap = wing_cap(x)
        if math.isfinite(cap):
            _dxf_poly(out, "WING_CAP", [(cx - a, cy + cap), (cx + a, cy + cap)], closed=False)
        _dxf_text(out, "TEXT", cx - 0.15, cy - 0.17, 0.02, f"x = {x:.3f} m")
    y0 = -((len(xs) - 1) // DXF_COLS + 1) * DXF_CELL - 0.3
    for layer, s, lbl in (("WING_ROOT", 0.0, "wing root section"), ("WING_TIP", B_SPAN / 2, "wing tip section")):
        c = wing_chord(s)
        _dxf_poly(out, layer, [(xc * c, y0 + za * c) for xc, za in AIRFOIL_LOOP])
        _dxf_text(out, "TEXT", 0.0, y0 - 0.08, 0.02,
                  f"{lbl}: SD7062, chord {c:.4f} m, incidence {math.degrees(wing_twist(s)):.2f} deg")
        y0 -= 0.3
    for layer, c, lbl in (("HTAIL", pd.C_HT, "h-tail"), ("FIN", pd.C_VT, "fin")):
        _dxf_poly(out, layer, [(xc * c, y0 + za * c) for xc, za in TAIL_LOOP])
        _dxf_text(out, "TEXT", 0.0, y0 - 0.06, 0.02, f"{lbl}: NACA 00{pd.TC_TAIL*100:.0f}, chord {c:.4f} m")
        y0 -= 0.2
    out += ["0", "ENDSEC", "0", "EOF"]
    return "\n".join(out) + "\n"


def offsets_text():
    L = ["# Fischer 26E pod station offsets — fischer26e_loft.py (Fischer 26E. Invented and designed by Jan Fischer. All rights to the drone, its design and its software are owned by Jan Fischer / Fischer Ventures EOOD, Bulgaria. (c) 2026. Proprietary; all rights reserved.)",
         f"# outer mould line; superellipse |y/a|^n + |(z-zc)/b|^n = 1; wall {POD_WALL_T*1000:.1f} mm inside",
         f"# L_pod {L_POD_LOFT:.4f} m, max section {POD_W_MAX*1000:.1f} x {POD_H_MAX*1000:.1f} mm, "
         f"d_eq {D_POD_EQ_LOFT*1000:.1f} mm",
         "#   x_m     a_mm     b_mm    zc_mm      n   ztop_mm  zbot_mm   area_cm2  perim_mm"]
    x = 0.0
    while x <= POD.L + 1e-9:
        a, b, zc, n = POD.section(x)
        L.append(f"{x:7.3f}{a*1000:9.2f}{b*1000:9.2f}{zc*1000:9.2f}{n:7.3f}{(zc+b)*1000:10.2f}"
                 f"{max(zc-b, POD.z_belly)*1000:9.2f}{POD.area(x)*1e4:11.2f}{POD.perimeter(x)*1000:10.1f}")
        x = round(x + 0.025, 6)
    L += ["#", "# wing stations (span coordinate along the dihedral line)",
          "#   s_m   chord_m   x_le_m    x_te_m   z_qc_m  incid_deg"]
    for i in range(N_WING_HALF + 1):
        s = (B_SPAN / 2) * i / N_WING_HALF
        le, te, qc = wing_point(s, 0.0, 0.0), wing_point(s, 1.0, 0.0), wing_point(s, 0.25, 0.0)
        L.append(f"{s:7.3f}{wing_chord(s):10.4f}{le[0]:9.4f}{te[0]:10.4f}{qc[2]:9.4f}"
                 f"{math.degrees(wing_twist(s)):11.3f}")
    L += ["#", "# packed items (box envelopes, m)",
          "#  item                                         x0      x1    half_w     z0      z1"]
    for b in BOXES:
        L.append(f"  {b.name:44s}{b.x0:7.3f}{b.x1:8.3f}{b.hw:9.3f}{b.z0:8.3f}{b.z1:8.3f}")
    return "\n".join(L) + "\n"


# ── SVG
class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.items = w, h, []
        self.items.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>')
        self.text(20, 28, title, 16, weight="bold")

    def poly(self, pts, stroke="#1a1a1a", sw=1.0, fill="none", dash=None, closed=False):
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        tag = "polygon" if closed else "polyline"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<{tag} points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')

    def circle(self, x, y, r, stroke="#1a1a1a", sw=1.0, fill="none", dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" '
                          f'stroke-width="{sw}"{da}/>')

    def text(self, x, y, s, size=11, fill="#1a1a1a", weight="normal", anchor="start"):
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.items.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Helvetica, Arial, sans-serif" '
                          f'font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')

    def render(self):
        self.text(20, self.h - 8, OWNER_LINE_SVG, 9, fill="#444444")      # inventor and rights owner (rev 13c)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">\n' + "\n".join(self.items) + "\n</svg>\n")


INK, BLUE, RED, GREY, GREEN = "#1a1a1a", "#1f5fa8", "#b3261e", "#8a8a8a", "#2e7d32"
SVG_SCALE = 150.0          # px per metre on the GA sheet
SVG_SCALE_INBOARD = 520.0  # px per metre on the inboard profile


def _pod_profile_pts(side):
    xs = [POD.L * i / 120 for i in range(121)]
    return [(x, max(POD.z_belly, POD.section(x)[2] + side * POD.section(x)[1])) for x in xs]


def svg_3view():
    k = SVG_SCALE
    sv = Svg(1000, 980, "Fischer 26E — general arrangement (fischer26e_loft.py)")
    # TOP VIEW: y across, x down
    ox, oy = 500.0, 70.0

    def T(x, y):
        return ox + y * k, oy + x * k
    ss = [B_SPAN / 2 * (i / N_WING_HALF) for i in range(-N_WING_HALF, N_WING_HALF + 1)]
    le = [T(wing_point(s, 0.0, 0.0)[0], wing_point(s, 0.0, 0.0)[1]) for s in ss]
    te = [T(wing_point(s, 1.0, 0.0)[0], wing_point(s, 1.0, 0.0)[1]) for s in reversed(ss)]
    sv.poly(le + te, closed=True, fill="#eef3fa")
    for side in (1, -1):
        eta0 = 1 - pd.FRAC_AILERON_B
        hs = [side * B_SPAN / 2 * (eta0 + (1 - eta0) * i / 10) for i in range(11)]
        sv.poly([T(wing_point(s, 1 - pd.FRAC_AILERON_C, 0.0)[0], wing_point(s, 1 - pd.FRAC_AILERON_C, 0.0)[1])
                 for s in hs], stroke=GREY, dash="4,3")
    pts = [(x, POD.section(x)[0]) for x in [POD.L * i / 120 for i in range(121)]]
    sv.poly([T(x, a) for x, a in pts] + [T(x, -a) for x, a in reversed(pts)], closed=True, fill="#f4f4f4")
    for side in (1, -1):
        y = side * Y_BOOM
        r = pd.BOOM_D / 2
        sv.poly([T(X_BOOM_0, y - r), T(X_BOOM_1, y - r), T(X_BOOM_1, y + r), T(X_BOOM_0, y + r)], closed=True)
        t = pd.TC_TAIL * pd.C_VT / 2
        x0 = pd.X_TAIL_QC - 0.25 * pd.C_VT
        sv.poly([T(x0, y - t), T(x0 + pd.C_VT, y - t), T(x0 + pd.C_VT, y + t), T(x0, y + t)], closed=True,
                fill="#dddddd")
        mg = mast_geometry(side)
        sv.circle(*T(mg["x"], mg["y"]), 0.5 * pd.MAST_GIMBAL_D * k, stroke=GREEN)
        for kk in (1, 2):
            ang = math.radians(-90.0 + kk * MAST_SPREAD_DEG)
            tip = mg["y"] + math.cos(ang) * (0.5 * pd.MAST_GIMBAL_D + pd.MAST_L)
            sv.poly([T(mg["x"], mg["y"]), T(mg["x"], tip)], stroke=GREEN, sw=1.5)
    sv.poly([T(X_HT_LE, -Y_BOOM), T(X_HT_LE + pd.C_HT, -Y_BOOM), T(X_HT_LE + pd.C_HT, Y_BOOM), T(X_HT_LE, Y_BOOM)],
            closed=True, fill="#eef3fa")
    sv.poly([T(X_PROP, -R_PROP), T(X_PROP, R_PROP)], stroke=RED, sw=2.5)
    sl, dm = LAYOUT["sl"], LAYOUT["dome_info"]
    w2 = pd.STARLINK_W / 2
    sv.poly([T(sl["x0"], 0), T(sl["x"] - pd.STARLINK_L / 2, -w2), T(sl["x"] + pd.STARLINK_L / 2, -w2), T(sl["x1"], 0),
             T(sl["x"] + pd.STARLINK_L / 2, w2), T(sl["x"] - pd.STARLINK_L / 2, w2)], closed=True, stroke=BLUE)
    sv.circle(*T(dm["x"], 0.0), 0.5 * pd.DOME_D * k, stroke=BLUE)
    sv.circle(*T(pd.X_GIMBAL, 0.0), R_TURRET * k, stroke=INK, dash="3,3")
    if CANOPY_BOX:
        hw = 0.8 * CANOPY_BOX.hw
        sv.poly([T(CANOPY_BOX.x0, -hw), T(CANOPY_BOX.x1, -hw), T(CANOPY_BOX.x1, hw), T(CANOPY_BOX.x0, hw)],
                closed=True, stroke=RED, dash="5,3")
    sv.text(20, 60, "PLAN", 12, weight="bold")
    sv.text(*T(0.2, B_SPAN / 2 - 0.9), f"span {B_SPAN:.3f} m, S {S_REF:.2f} m^2", 11)
    sv.text(*T(-0.1, 0.25), f"pod {L_POD_LOFT:.3f} m", 11)
    sv.text(*T(CANOPY_BOX.xc if CANOPY_BOX else 1.6, 0.25), "recovery hatch", 10, fill=RED)
    sv.text(*T(X_PROP + 0.07, -R_PROP), f"prop {PROP_D_LOFT:.2f} m", 10, fill=RED)
    # FRONT VIEW: y across, z up
    ox, oy = 500.0, 650.0

    def F(y, z):
        return ox + y * k, oy - z * k
    up = [F(*wing_point(s, 0.3, sd7062_upper(0.3))[1:]) for s in ss]
    lo = [F(*wing_point(s, 0.3, sd7062_lower(0.3))[1:]) for s in reversed(ss)]
    sv.poly(up + lo, closed=True, fill="#eef3fa")
    a, b, zc, n = POD.section(pd.X_PACK_C)
    sv.poly([F(*(lambda p: (p[0], p[1] + zc))(superellipse_pt(a, b, n, 2 * math.pi * i / 72))) for i in range(72)],
            closed=True, fill="#f4f4f4")
    sv.circle(*F(0.0, Z_THRUST), R_PROP * k, stroke=RED, dash="6,3")
    sv.circle(*F(0.0, LAYOUT["gimbal_z"]), R_TURRET * k)
    for side in (1, -1):
        sv.circle(*F(side * Y_BOOM, Z_BOOM), pd.BOOM_D / 2 * k)
        t = pd.TC_TAIL * pd.C_VT / 2
        y = side * Y_BOOM
        sv.poly([F(y - t, Z_FIN_0), F(y + t, Z_FIN_0), F(y + t, Z_FIN_1), F(y - t, Z_FIN_1)], closed=True,
                fill="#dddddd")
        mg = mast_geometry(side)
        sv.circle(*F(mg["y"], mg["z"]), 0.5 * pd.MAST_GIMBAL_D * k, stroke=GREEN)
        sv.poly([F(mg["y"], mg["z"]), F(mg["y"], mg["z_wing"])], stroke=GREEN, sw=2)
        for kk in range(3):
            ang = math.radians(-90.0 + kk * MAST_SPREAD_DEG)
            L_ = 0.5 * pd.MAST_GIMBAL_D + pd.MAST_L
            sv.poly([F(mg["y"], mg["z"]), F(mg["y"] + math.cos(ang) * L_, mg["z"] + math.sin(ang) * L_)],
                    stroke=GREEN, sw=1.5)
    th = pd.TC_TAIL * pd.C_HT / 2
    sv.poly([F(-Y_BOOM, Z_HT - th), F(Y_BOOM, Z_HT - th), F(Y_BOOM, Z_HT + th), F(-Y_BOOM, Z_HT + th)], closed=True)
    zg = POD.z_belly - H_RES_BAG
    sv.poly([F(-B_SPAN / 2, zg), F(B_SPAN / 2, zg)], stroke=GREY, dash="8,4")
    sv.text(20, 540, "FRONT", 12, weight="bold")
    sv.text(*F(B_SPAN / 2 - 1.2, zg - 0.08), "ground, at rest on the airbag", 10, fill=GREY)
    # SIDE VIEW: x across, z up
    ox, oy = 60.0, 880.0

    def S_(x, z):
        return ox + x * k * 0.95, oy - z * k * 0.95
    sv.poly([S_(*p) for p in _pod_profile_pts(1)] + [S_(*p) for p in reversed(_pod_profile_pts(-1))],
            closed=True, fill="#f4f4f4")
    sv.poly([S_(wing_point(0.0, x, z)[0], wing_point(0.0, x, z)[2]) for x, z in AIRFOIL_LOOP], closed=True,
            fill="#eef3fa")
    sv.poly([S_(X_BOOM_0, Z_BOOM - pd.BOOM_D / 2), S_(X_BOOM_1, Z_BOOM - pd.BOOM_D / 2),
             S_(X_BOOM_1, Z_BOOM + pd.BOOM_D / 2), S_(X_BOOM_0, Z_BOOM + pd.BOOM_D / 2)], closed=True)
    x0 = pd.X_TAIL_QC - 0.25 * pd.C_VT
    sv.poly([S_(x0, Z_FIN_0), S_(x0 + pd.C_VT, Z_FIN_0), S_(x0 + pd.C_VT, Z_FIN_1), S_(x0, Z_FIN_1)], closed=True,
            fill="#dddddd")
    sv.poly([S_(*htail_point(0.0, x, z)[0::2]) for x, z in TAIL_LOOP], closed=True, fill="#eef3fa")
    sv.poly([S_(X_PROP, Z_THRUST - R_PROP), S_(X_PROP, Z_THRUST + R_PROP)], stroke=RED, sw=2.5)
    sv.circle(*S_(pd.X_GIMBAL, LAYOUT["gimbal_z"]), R_TURRET * k * 0.95)
    if TURRET_RETRACTS_LOFT:
        sv.circle(*S_(pd.X_GIMBAL, POD.zc_t), R_TURRET * k * 0.95, stroke=GREY, dash="3,3")
    sv.poly([S_(sl["x0"], sl["z_base"]), S_(sl["x0"] + sl["ramp"], sl["z_top"]), S_(sl["x1"] - sl["ramp"], sl["z_top"]),
             S_(sl["x1"], sl["z_base"])], stroke=BLUE)
    sv.poly([S_(dm["x"] + 0.5 * pd.DOME_D * math.cos(math.pi * i / 20),
                dm["z_base"] + (pd.DOME_H + DOME_BASE_H) * math.sin(math.pi * i / 20)) for i in range(21)],
            stroke=BLUE)
    mg = mast_geometry(1)
    sv.circle(*S_(mg["x"], mg["z"]), 0.5 * pd.MAST_GIMBAL_D * k * 0.95, stroke=GREEN, dash="3,2")
    sv.poly([S_(mg["x"], mg["z"]), S_(mg["x"], mg["z"] - 0.5 * pd.MAST_GIMBAL_D - pd.MAST_L)], stroke=GREEN,
            dash="3,2")
    sv.poly([S_(-0.05, zg), S_(X_BOOM_1 + 0.05, zg)], stroke=GREY, dash="8,4")
    sv.text(20, 745, "SIDE", 12, weight="bold")
    sv.text(560, 800, f"MTOW {MTOW:.2f} kg   CG {CG_PACKED:.3f} m ({pd.cg_frac(CG_PACKED):.1%} MAC)", 11)
    sv.text(560, 818, f"pod {L_POD_LOFT:.3f} x {POD_W_MAX*1000:.0f} x {POD_H_MAX*1000:.0f} mm, "
                      f"d_eq {D_POD_EQ_LOFT*1000:.0f} mm", 11)
    sv.text(560, 836, f"SD7062, AR {pd.AR:.0f}, taper {pd.TAPER:.2f}, washout {pd.TWIST:.1f} deg, "
                      f"dihedral {pd.DIHEDRAL:.0f} deg", 11)
    sv.text(560, 854, f"scale {SVG_SCALE:.0f} px/m (side {0.95*SVG_SCALE:.1f} px/m); dashed = hidden/stowed", 11)
    return sv.render()


SVG_MARK_M = 0.012        # m, label / marker offset on the inboard drawing (drafting)

def svg_inboard():
    k = SVG_SCALE_INBOARD
    W = int((POD.L + 0.25) * k) + 80
    sv = Svg(W, 470, "Fischer 26E — pod inboard profile, as packed (fischer26e_loft.py)")
    ox, oy = 40.0, 250.0

    def P(x, z):
        return ox + x * k, oy - z * k
    sv.poly([P(*p) for p in _pod_profile_pts(1)] + [P(*p) for p in reversed(_pod_profile_pts(-1))],
            closed=True, fill="#f7f7f7")
    sv.poly([P(wing_point(0.0, x, z)[0], wing_point(0.0, x, z)[2]) for x, z in AIRFOIL_LOOP], closed=True,
            fill="#eef3fa", stroke=BLUE)
    for n_, x in FRAMES:
        a, b, zc, n = POD.section(x)
        sv.poly([P(x, max(zc - b, POD.z_belly)), P(x, min(zc + b, wing_cap(x) + WING_ROOT_CLEAR))], stroke=GREY,
                dash="2,2")
    cols = {"battery": "#f9e0b0", "recovery": "#f6c9c4", "landing": "#d9ead3", "avionics": "#d0e0f5",
            "ESC": "#e6d5f0", "turret": "#ffffff"}
    for b in BOXES:
        c = next((v for kk, v in cols.items() if b.name.startswith(kk) or kk in b.name), "#eeeeee")
        sv.poly([P(b.x0, b.z0), P(b.x1, b.z0), P(b.x1, b.z1), P(b.x0, b.z1)], closed=True, fill=c, sw=0.8)
        sv.text(*P(b.x0 + 0.005, b.z1 - SVG_MARK_M), b.name.split(" (")[0], 9)
    pk = box_named(BOXES, "battery pack")
    if pk:
        sv.poly([P(pk.x0, pk.zc), P(pk.x1, pk.zc)], stroke=GREY, dash="4,2")
    if TURRET_RETRACTS_LOFT:
        sv.circle(*P(pd.X_GIMBAL, POD.zc_t), R_TURRET * k, stroke=GREY, dash="3,3")
    sv.circle(*P(pd.X_GIMBAL, LAYOUT["gimbal_z"]), R_TURRET * k)
    sv.poly([P(X_PROP, Z_THRUST - R_PROP * 0.35), P(X_PROP, Z_THRUST + R_PROP * 0.35)], stroke=RED, sw=2.5)
    sl = LAYOUT["sl"]
    sv.poly([P(sl["x0"], sl["z_base"]), P(sl["x0"] + sl["ramp"], sl["z_top"]), P(sl["x1"] - sl["ramp"], sl["z_top"]),
             P(sl["x1"], sl["z_base"])], stroke=BLUE)
    for x, lbl, col, dy in ((CG_TARGET, "CG layer 1", GREY, 0), (CG_PACKED, "CG as packed", RED, 14),
                            (pd.X_MAC_LE + X_NP_LOFT * MAC, "NP", GREEN, 28)):
        sv.poly([P(x, -0.20), P(x - SVG_MARK_M, -0.225), P(x + SVG_MARK_M, -0.225)], closed=True, fill=col, stroke=col)
        sv.text(P(x, 0)[0] + 6, P(0, -0.2)[1] + 30 + dy, f"{lbl} {x:.3f} m", 10, fill=col)
    if CANOPY_BOX:
        sv.poly([P(CANOPY_BOX.x0, POD.b_max + SVG_MARK_M), P(CANOPY_BOX.x1, POD.b_max + SVG_MARK_M)], stroke=RED, sw=3)
        sv.text(*P(CANOPY_BOX.x0, POD.b_max + 0.03), f"dorsal hatch {HATCH_L*1000:.0f} mm", 10, fill=RED)
    for i in range(int(POD.L / 0.1) + 1):
        sv.poly([P(0.1 * i, -0.17), P(0.1 * i, -0.18)], stroke=INK)
        sv.text(*P(0.1 * i - 0.008, -0.195), f"{0.1*i:.1f}", 9)
    sv.text(20, 460, f"x from the pod nose (m); scale {SVG_SCALE_INBOARD:.0f} px/m; "
                     + ("dashed circle = turret retracted; " if TURRET_RETRACTS_LOFT else
                        "turret ball proud through the belly (A-50, no retract); ")
                     + "frames dashed grey", 10)
    return sv.render()


def write_outputs(out_dir=OUT_DIR):
    """Write the five geometry files; returns [(path, bytes)]."""
    os.makedirs(out_dir, exist_ok=True)
    texts = (obj_text(), dxf_text(), svg_3view(), svg_inboard(), offsets_text())
    done = []
    for name, txt in zip(OUTPUT_FILES, texts):
        p = os.path.join(out_dir, name)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt)
        done.append((name, len(txt.encode("utf-8"))))
    return done


def outputs_report(done):
    _hdr("10. FILES WRITTEN under out/")
    for name, n in done:
        print(f"  out/{name:28s}{n:>12,d} bytes")


# ═══════════════════════════════════════════════════════════════ selfcheck
SPHEROID_TOL = 0.005       # mesh-area tolerance against the closed form, at the pod's ring count
WING_VOL_TOL = 0.005


def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(MTOW == pd.MTOW, "MTOW imported, not retyped")
    ok(S_REF == pd.S_REF and B_SPAN == pd.B_SPAN and MAC == pd.MAC, "planform imported")
    # the mesh: closed, oriented, genus 0, one per component
    for m in MESHES:
        ok(m.euler()[0] == 2, f"{m.name}: Euler characteristic {m.euler()[0]} != 2")
        ok(m.is_closed(), f"{m.name}: an edge is not shared by exactly two opposed faces")
        ok(m.volume() > 0, f"{m.name}: faces point inward")
    ok(EULER_TOTAL == 2 * N_COMPONENTS, "Euler sum = 2 x components")
    # wetted area on an analytic body of revolution
    sph = spheroid_check()
    ok(abs(sph["err"]) < SPHEROID_TOL, f"spheroid mesh area {sph['err']:+.3%} outside {SPHEROID_TOL:.1%}")
    ok(abs(sph["vol"] / sph["vol_exact"] - 1) < 2 * SPHEROID_TOL, "spheroid mesh volume")
    ok(sph["mesh"] < sph["exact"], "an inscribed faceted body under-reads its area")
    ok(abs(MESH["pod"].volume() / VOL_POD - 1) < 2 * SPHEROID_TOL, "pod mesh volume vs section integral")
    # the wing of the loft IS layer 1's wing
    ok(abs(wing_area_from_sections() / S_REF - 1) < 1e-6, "loft planform area = S_REF")
    ok(abs(MESH["wing"].volume() / wing_volume_analytic() - 1) < WING_VOL_TOL, "wing volume vs section integral")
    for s_, xc_, za_ in ((1.3, 0.4, 0.05), (-2.0, 0.8, -0.01), (0.5, 0.1, 0.02)):
        s2, x2, z2 = wing_local(wing_point(s_, xc_, za_))
        ok(abs(abs(s_) - s2) < 1e-9 and abs(x2 - xc_) < 1e-9 and abs(z2 - za_) < 1e-9, "wing_local inverts wing_point")
    ok(abs(wing_point(B_SPAN / 2, 0.25, 0.0)[2] - pd.Z_WING - B_SPAN / 2 * math.sin(DIHEDRAL_RAD)) < 1e-12,
       "dihedral rise at the tip")
    ok(abs(math.degrees(wing_twist(B_SPAN / 2)) - (pd.INCIDENCE + pd.TWIST)) < 1e-9, "washout at the tip")
    ok(abs(TC_TABLE - pd.TC_WING) / pd.TC_WING < 0.01, "the SD7062 table is the 14% section layer 1 names")
    # the packed CG reproduces layer 1 when fed layer 1's arms, for every fit
    for name, kw in FITS:
        a_, b_ = pd.statement(pd.mass_items(**kw)), pd.statement(rows_as_packed(layout_l1(), **kw))
        ok(all(abs(u - v) < 1e-12 for u, v in zip(a_, b_)), f"layer-1 arms reproduce pd.statement(): {name}")
    ok(abs(sum(r[1] for r in rows_as_packed(LAYOUT)) - pd.MTOW) < 1e-9, "packing moves mass, never adds it")
    # the packed layout
    ok(not ADOPTED["missing"], "the adopted layout houses every item")
    for i, b in enumerate(BOXES):
        if b.name.startswith("recovery"):
            continue            # the soft-filled bay is checked by volume below
        ok(b.name.startswith("turret") or POD.box_fits(b.x0, b.x1, b.hw, b.z0, b.z1),
           f"{b.name} inside the inner mould line")
        for o in BOXES[i + 1:]:
            if not o.name.startswith("recovery"):
                ok(not b.overlaps(o, gap=0.0), f"{b.name} overlaps {o.name}")
    ok(CANOPY_BOX.vol >= V_CANOPY - 1e-12, "the bay houses the packed canopy")
    ok(CANOPY_BOX.x0 >= X_TE_ROOT_ROT, "the hatch opens aft of the wing trailing edge")
    Lm, Wm, Hm = pack_module_dims(T_INS_LOFT)
    ok(abs(Lm - BLOCK_L - 2 * (T_INS_LOFT + PACK_ENCL_T)) < 1e-12, "module = block + insulation + enclosure")
    a_in, b_in = POD.a_max - POD_WALL_T, POD.b_max - POD_WALL_T
    ok(inside_superellipse(Wm / 2 + ITEM_CLEAR, Hm / 2 + ITEM_CLEAR, a_in, b_in, N_MID, FIT_TOL),
       "the least-area section holds the module's corners")
    ok(not inside_superellipse(Wm / 2 + ITEM_CLEAR, Hm / 2 + ITEM_CLEAR, 0.99 * a_in, 0.99 * b_in, N_MID),
       "... and is the least: 1% smaller does not")
    m_pack_grp = ROW[PACK_ROW][1] * (1 + pd.STRUCT_PACK_FRAC) + pd.HEATER_MASS
    ok(abs(CG_PACKED - CG_TARGET) <= m_pack_grp / pd.MTOW * X_STEP or
       (PACK_AT_FWD_LIMIT and 0.0 < (CG_PACKED - CG_TARGET) / pd.MAC < pd.SM_DESIGN_MARGIN),
       "CG held to the search step, or the pack at the run's forward end with the aft miss inside the design margin")
    r_fwd = pd.statement(rows_as_packed(dict(LAYOUT, pack=(LAYOUT["pack"][0] - 0.1, LAYOUT["pack"][1]))))[1]
    ok(r_fwd < CG_PACKED, "moving the pack forward moves the CG forward")
    # closed forms
    ok(abs(superellipse_area(1.0, 0.5, 2.0) - math.pi * 0.5) < 1e-12, "superellipse n=2 is an ellipse")
    ok(abs(superellipse_area(1.0, 1.0, 50.0) / 4.0 - 1) < 0.03, "superellipse n->inf tends to the rectangle")
    ok(abs(superellipse_perimeter(1.0, 1.0, 2.0, 2000) / (2 * math.pi) - 1) < 1e-5, "circle perimeter")
    f = pchip([0.0, 1.0, 2.0, 3.0], [0.0, 1.0, 1.0, 3.0])
    ok(f(1.0) == 1.0 and f(3.0) == 3.0, "pchip interpolates its knots")
    ok(all(abs(f(1 + i / 20) - 1.0) < 1e-12 for i in range(21)), "pchip is flat between equal knots")
    # the drag re-run: globals restored, and the limiting case reproduces layer 1
    ok(pd.drag_polar is _DRAG_POLAR_L1 and pd.D_POD_EQ == D_POD_EQ_L1 and pd.L_POD == L_POD_L1,
       "pd globals restored after the re-run")
    same = drag_polar_loft(pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR, swet=SWET_L1, d_eq=pd.D_POD_EQ,
                           L_pod=pd.L_POD, boom_frac=pd.BOOM_L_FRAC)[0]
    ok(abs(same - CD0_L1) < 1e-15, "handbook areas in -> layer 1's CD0 out")
    ok(abs(PERF_L1["t"] - pd.endurance_at(pd.FIELD_ELEV_DESIGN)[0]) < 1e-12, "baseline endurance is layer 1's")
    # clearances
    ok(abs(slipstream_radius(1.0, 0.0, pd.RHO_SL) - R_PROP / math.sqrt(2)) < 1e-12, "static wake R/sqrt2")
    ok(abs(slipstream_radius(1e-6, 1e3, pd.RHO_SL) / R_PROP - 1) < 1e-6, "lightly loaded disc: no contraction")
    ok(R_WAKE_STATIC < R_WAKE_LAUNCH < R_WAKE_CRUISE < R_PROP, "wake contracts more as the loading rises")
    g0_ = ground_heights(0.1, 0.0, X_BAG_LOFT, POD.z_belly)
    ok(abs(dict(g0_)["catapult shoe"] - 0.1) < 1e-12, "level: a belly point sits the bag height up")
    ok(0.0 < FOR_CLEAR_FRAC <= 1.0, "field-of-regard fraction")
    ok(obj_text() == obj_text() and dxf_text() == dxf_text(), "geometry text is deterministic")
    # re-baseline 2: the convergence rows are computed branches on identities
    ok(abs((L_POD_LOFT - pd.pod_length(pd.S_REF)) - (POD_AFT_OF_TE_LOFT - pd.POD_AFT_OF_TE)) < 1e-9,
       "layer 1's pod_length() is X_LE_ROOT + c_root + POD_AFT_OF_TE: the length and aft-of-TE deltas agree")
    ok(abs(pd.L_POD - pd.pod_length(pd.S_REF)) < 1e-12, "layer 1's L_POD is its own rule at S_REF")
    ok(all(r[5] == (abs(r[3]) <= r[4]) for r in CONVERGENCE), "every convergence verdict follows its numbers")
    ok(D_POD_EQ_MAX_LOFT >= D_POD_EQ_LOFT - 1e-12, "the true max section is at least the pack-bay section")
    ok(MAX_SECTION_IS_TURRET == (D_POD_EQ_MAX_LOFT > D_POD_EQ_LOFT + 1e-9),
       "the nose is the max section exactly when some nose section's area beats the pack bay")
    # A-50: the turret station follows rec's adopted landing
    ok(abs(sum(REC_SPLIT) - 1.0) < 1e-12, "the recovery-row split sums to rec's adopted row (A-50)")
    if HAVE_REC:
        ok(abs(M_CANOPY_PACKED + rec.HATCH_MASS + rec.RELEASE_MASS + rec.SEQUENCER_MASS + M_AIRBAG_STOWED
               + M_TURRET_STN - rec.M_REC) < 1e-9, "canopy + bag + turret-station item = rec.M_REC")
    tb = turret_box(POD)
    ok(all(POD.contains((x, y, z)) for x in (tb.x0 + 1e-3, POD.x_t, tb.x1 - 1e-3) for y in (-tb.hw, 0.0, tb.hw)
           for z in (POD.z_belly + 1e-4, tb.z1) if (x - POD.x_t) ** 2 + y * y + (z - POD.z_belly
           + D_BALL_BELOW_BELLY) ** 2 <= (R_TURRET + TURRET_CLEAR) ** 2 + 1e-12)
       or TURRET_RETRACTS_LOFT, "the proud ball's cap + clearance is inside the nose")
    if not TURRET_RETRACTS_LOFT:
        ok(abs(POD.zc_t - POD.z_belly) < 1e-12, "the proud station is centred on the belly line")
        ok(abs(POD.area(POD.x_t) - 0.5 * math.pi * POD.a_t * POD.b_t) / POD.area(POD.x_t) < 2e-3,
           "the clipped turret station is the upper half-ellipse")
        a_i, b_i, w_, h_ = proud_cap_ellipse()
        ok(a_i >= w_ - 1e-12 and b_i >= h_ - 1e-12, "the cap ellipse holds the cap's chord and crown")
    ok(abs(POD.area(0.9) - A_MAX_SECTION) < 1e-12, "the flat-belly clip leaves the pack bay untouched")
    for a_, b_ in zip(pd.MASS_ITEMS, rows_as_packed(LAYOUT)):
        if abs(a_[2] - pd.X_PACK_C) < 1e-12:
            ok(abs(b_[2] - LAYOUT["pack"][0]) < 1e-12, f"row '{a_[0]}' layer 1 hangs on the pack moves with it")
    ok(BAY_L1["fits"] or DL_POD > 0, "a bay short at layer 1's length is what stretches the pod")
    ok(BAY_L1["fits"] or not BAY_L1["missing"] == [], "a short bay shows up as a missing item at layer 1's length")
    pk1 = PACK_L1["layer 1 X_PACK_C"]
    ok(abs(pk1["m_kit"] - (pk1["m_block_kit"] - 0.5 * (PACK_L1["Lm"] - BLOCK_L))) < 1e-12,
       "module vs block margin differs by half the insulation + enclosure length")
    if THICK_INS is not None:
        t = THICK_INS
        ok(abs(t["net"] - (t["dm_ins"] + t["dm_pod"] + t["dm_pack"])) < 1e-12, "the alternative's net is its sum")
    if HAVE_ENV and any(r["fits"] and abs(r["t_ins"] - env.INS_T_ADOPTED) < 1e-12 for r in LAYOUTS):
        ok(abs(T_INS_LOFT - env.INS_T_ADOPTED) < 1e-12, "env's adopted insulation is housed when it fits")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    (f"POD_WALL_T {POD_WALL_T*1000:.0f} mm, PACK_ENCL_T {PACK_ENCL_T*1000:.0f} mm, ITEM_CLEAR {ITEM_CLEAR*1000:.0f} mm, "
     f"TURRET_CLEAR {TURRET_CLEAR*1000:.0f} mm, WING_ROOT_CLEAR {WING_ROOT_CLEAR*1000:.0f} mm",
     "envelope rules for the inner mould line; the pod layup is `lam`'s."),
    (f"N_MID {N_MID:.0f}, N_END {N_END:.0f}, NOSE_TRANSITION {NOSE_TRANSITION:.2f} m, BOATTAIL_DEG {BOATTAIL_DEG:.0f} "
     f"(limit {BOATTAIL_MAX_DEG:.0f}, Hoerner ch. 3)",
     "the section family and its fairing lengths are decisions; the pack-bay semi-axes are then SOLVED."),
    (f"AVIONICS_BOX {' x '.join(f'{v*1000:.0f}' for v in AVIONICS_BOX)} mm, ESC height {ESC_BOX[2]*1000:.0f} mm, "
     f"BAG_STOW_DENSITY {BAG_STOW_DENSITY:.0f} kg/m^3, AIRBAG_SHAPE, CANOPY_FILL {CANOPY_FILL:.2f}",
     "packing envelopes; no vendor drawing exists for any of them."),
    (f"HATCH_CLEAR {HATCH_CLEAR*1000:.0f} mm, BULKHEAD_CLEAR {BULKHEAD_CLEAR*1000:.0f} mm, LE_GAP {LE_GAP*1000:.0f} mm, "
     f"STARLINK_RAMP {STARLINK_RAMP:.0f}:1, STARLINK_MOUNT_H {STARLINK_MOUNT_H*1000:.0f} mm, DOME_BASE_H "
     f"{DOME_BASE_H*1000:.0f} mm",
     "clearances and fairing proportions (Hoerner ch. 8 for the ramps)."),
    (f"FILLET_R {FILLET_R*1000:.0f} mm, FILLER_DENSITY {FILLER_DENSITY:.0f} kg/m^3; right-angle fillet area formula",
     "the fillet is a constant-radius strip; its area saving is a bound, its drag benefit is the polar's Q."),
    (f"POD_SHELL_KG_M2 {POD_SHELL_KG_M2:.2f}, FRAME_KG_M {FRAME_KG_M:.2f}, doubled-skin bulkhead",
     "the pod mass build-up; R-LOFT-9 weighs it."),
    (f"booms through the wing box at x/c 0.25; BOOM_NOSE {BOOM_NOSE*1000:.0f} mm; fin root half a boom radius "
     f"into the boom; layer 1's tail-above-boom offset kept; PYLON_CHORD {PYLON_CHORD*1000:.0f} mm",
     "tail and pylon layout decisions the handbook sizing left open."),
    (f"MAST_SPREAD_DEG {MAST_SPREAD_DEG:.0f}: three masts per pod, one pointing down in the worst case",
     "the mast-gimbal geometry is F.7A prose; the down-pointing mast is the ground-clearance case."),
    (f"TURRET_EL_MIN {TURRET_EL_MIN:.0f}..+10 deg, FOR grid {FOR_AZ_STEP:.0f} x {FOR_EL_STEP:.0f} deg, march "
     f"{FOR_MARCH*1000:.0f} mm",
     "the field-of-regard sampling; `isr` owns the turret's travel."),
    ("slipstream: actuator-disc far-wake radius at the cruise drag, the launch thrust and static",
     "momentum theory; a real slipstream swirls and mixes, `dyn` owns eta_t."),
    (f"convergence tolerances: d_eq {TOL_D_EQ*1000:.0f} mm, pod length {TOL_L_POD*1000:.0f} mm, pack station "
     f"{TOL_X_PACK*1000:.0f} mm, bay centroid {TOL_X_REC*1000:.0f} mm, wetted {TOL_SWET_FRAC:.0%}, pod mass "
     f"{TOL_POD_MASS_FRAC:.0%}",
     "what counts as agreement with layer 1's snapshots (re-baseline 2)."),
    ("insulation adoption: env's INS_T_ADOPTED when it fits (env owns it, A-13); the other option priced on "
     "the whole aircraft",
     "a decision on ownership; section 8 prints the price."),
]


def main():
    inputs_report()
    airfoil_report()
    pod_report()
    packing_report()
    wb_report()
    wing_report()
    drag_report()
    clearance_report()
    alternative_report()
    mesh_report()
    done = write_outputs()
    outputs_report(done)
    convergence_report()
    upstream_report()
    requirements_report()
    selfcheck()
    print()
    print("=" * 88)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 88)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
