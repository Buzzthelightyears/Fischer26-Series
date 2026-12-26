#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E-LE — AIRFRAME-SIDE STABILITY OF THE GIMBAL MOUNTING BASE, LAYER 3 (`stab`)
=====================================================================================

Layer 3 of the Fischer 26E-LE package, module `stab`. It covers the airframe side of the
gimbal's mounting base and nothing else: how stiff the pylon, its adapter plate and the
wing pad are; where the first mode of the pod on that base sits against the wing's own
bending band; what a stiffer laminate costs in mass and money; and what the turbulent
air does to the pad (angular rate, angular acceleration, linear acceleration) at light,
moderate and severe intensity. The result leaves as a base-motion table (`BASE_MOTION_SPEC`,
also `out/26ele_base_motion_spec.csv`) for whoever closes the gimbal loop.

WHAT THIS IS
------------
  * the compliance chain of one pylon: neck (the 16 mm spigot tube), adapter plate in
    bending between its four bolts and the rigid spigot patch, wing pad in bending under
    the same four bolts, bolts in axial stretch; plate and pad by a laminated-plate finite
    element (Bogner-Fox-Schmit, Kirchhoff, full anisotropic D, section 3b) validated in
    `selfcheck` against the textbook square-plate coefficients and checked for mesh
    convergence against an independent QA's fine-mesh FE; the old beam-strip models are
    kept only as a printed cross-check (they overstate the stiffness 2 to 4.5 times);
  * the six-degree-of-freedom flexibility chain of the pod at its centre of mass on that
    base, solved as a generalised eigenproblem with the parent's own solver
    (`flutter26e.generalized_eig`), at three elevations of the pod (stowed, working,
    nadir), with the pad's two edge conditions as a bracket (simply supported = floor,
    clamped = ceiling);
  * the separation rule against the wing: the pod-on-base first mode, at its floor, shall
    sit at or above SEPARATION x the top of the wing's first-bending band (full set and
    masts-off), so the pod sees at most SEPARATION^2 / (SEPARATION^2 - 1) = 1.33 times the wing's motion at the pad;
  * the stiffened-laminate variant: the smallest-mass (plate plies, pad plies) pair on a
    grid of whole QI units that meets the rule, with its mass and its cost (`variant_cost`
    reuses the parent's own part-cost functions);
  * turbulence at the pad (lazy, `turbulence_at_pad`): Dryden gusts (MIL-F-8785C form, the
    parent's L) through the CLOSED rate/attitude loops of `fcs` (so the airframe moves as
    flown, not as a free body), plus the wing's first bending mode driven by a quasi-steady
    strip gust and lever-armed to the pad; the intensities are the MIL-F-8785C Fig. 7
    medium/high-altitude exceedance sigmas at the design height (`SIGMA_FIG7_FT_S`), the
    parent's low-altitude 0.1 x W20 set reported alongside; the wing line also under a
    von Karman spectrum, with and without a Sears attenuation bound;
  * the propeller-order clearance of the pod-on-base mode (lazy, `prop_order_clearance`):
    1P, 2P and blade pass over the flight rpm envelope read from `prop`;
  * the roll-loop consequence (`roll_rule_consequence`): the same base mode caps the
    gimbal loop at f_base / 5, and the same structural ceiling caps the airframe roll
    loop; the number `fcs` and `sys` now both use is derived once, here.

WHAT THIS IS NOT
----------------
Not the gimbal loop, not a pointing, beam, reach or tracking figure (D7, 26ELE-SPEC §3,
26ELE-NOT-IN-SCOPE): the gimbal enters as a mass, a centre of mass and an inertia. Not a
modal test: every mode here is a prediction with a stated bracket, and the ground
vibration test of the airframe with the pods on is a REQUIREMENT with an acceptance
number. Not a fatigue or random-vibration qualification.

THE FINDINGS THIS FILE MAKES
----------------------------
Read from the report (main()); they are computed, not asserted here.
"""
import math
import cmath

import fischer26e_pd as pd26e     # layer 0
import fischer26e_sd as sd26e     # layer 0
import fischer26e_lam as lam26e   # layer 0: the laminate machinery
import fischer26e_flutter as flutter26e    # layer 0: generalized_eig, wing modes
import fischer26e_install as install26e   # layer 0: 6061-T6 modulus and the M5 stress area
import fischer26e_sys as sys26e           # layer 0: the station orbit's bank (ASSUMED there)
import fischer26e_ops as ops26e           # layer 0: the wind cases of the transit table (for the orbit-rate rows)
import fischer26ele_pd as pd      # layer 1
import fischer26ele_sd as sd      # layer 2
import fischer26ele_lam as lam    # layer 3: the adapter and the hardpoint
import fischer26ele_pay as pay    # layer 3: the gimbal LRU's mass and length
import fischer26ele_flutter as flutter     # layer 3: the wing's first-bending band

L = lam26e
DEG = math.pi / 180.0
G0 = pd26e.G0

# ──────────────────────────────────────────── 1. inputs, imported, nothing retyped
Y_PYLON = sd.Y_PYLON
PYLON_DROP = sd.PYLON_DROP                       # m, wing pad to pod centre line
M_POD = pay.M_GIMBAL_LRU                         # kg, the gimbal LRU (pay's closed statement)
M_MASTS = sd.M_MASTS                             # kg, the masts' share, which stand off the body
POD_D = pd26e.MAST_GIMBAL_D                      # m, pod body diameter
POD_H = pay.L_POD_GIMBAL                         # m, pod body height
MAST_L = pd26e.MAST_L                            # m, mast length
N_PYLON = pd26e.MAST_GIMBAL_N
S_BOLT = sd.PYLON_SPACING_MM / 1000.0            # m, the 4-bolt pattern's side
SIDE_PLATE = lam.ADAPTER_SIDE                    # m, adapter plate side (square)
N_PLATE_0 = lam.N_ADAPTER                        # plies, baseline adapter plate
T_PLY = L.T_TW                                   # m, one twill ply
UNIT_QI = lam.UNIT_QI                            # plies per QI unit (the laying rule)
RHO_PLY = L.TW["rho"]                            # kg/m^3, the laminate's density
MP = L.MAST_HP                                   # the parent's hardpoint design (pad plies, side, mass)
N_PAD_0 = MP["n_pl"]
SIDE_PAD = MP["side"]
M_PAD_0 = MP["m_pad"]
SPIGOT_B, SPIGOT_WALL, SPIGOT_LEN = lam.SPIGOT_B, lam.SPIGOT_WALL, lam.SPIGOT_LEN
H_ADAPTER_0 = lam.H_ADAPTER
D_BOLT = lam.D_HBOLT
E_SCATTER = flutter26e.E_SCATTER
F_WING_HI = max(flutter.F1_BEND_HI, flutter.F1_BEND_NOMAST_HI)   # Hz, top of the wing's first-bending band
F_WING_LO = min(flutter.F1_BEND_LO, flutter.F1_BEND_NOMAST_LO)
F_WING = flutter.F1_BEND

# ──────────────────────────────────────────── 2. stated rules and assumptions (ASSUMED, listed)
E_AL = install26e.E_AL            # Pa, 6061-T6 modulus (the parent's)
G_AL = 26.0e9                    # Pa, 6061-T6 shear modulus — CITED MMPDS class value
E_STEEL = 193e9                  # Pa, A2 stainless bolt — CITED handbook
A_BOLT = install26e.A_BOLT_M5     # m^2, M5 tensile stress area (the parent's)
N_BOLT = 4
SEPARATION = 2.0                 # base mode >= 2 x the top of the wing band — ASSUMED rule (transmissibility <= 1.33)
HANDOVER_RATIO = 5.0             # a gimbal loop crosses over at or below f_base / 5 — ASSUMED engineering rule
PAD_SPAN = SIDE_PLATE            # m, span of the pad STRIP model (cross-check only; the FE pad is SIDE_PAD square)
PAD_W = SIDE_PLATE               # m, width of the pad STRIP model (cross-check only)
AC = SPIGOT_B / 2 + SPIGOT_WALL  # m, the spigot's half-width plus its wall: the plate is rigid inside it
POSES_DEG = (0.0, 45.0, 90.0)    # pod elevation below horizontal: stowed aft, working, nadir
N_GRID = (UNIT_QI, 2 * UNIT_QI, 3 * UNIT_QI, 4 * UNIT_QI)    # ply counts searched (whole QI units)

# ═══════════════════════════════════════════════════ 3. LINEAR ALGEBRA AND STRIP ELEMENTS (stdlib only)
def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _tr(A):
    return [list(r) for r in zip(*A)]


def _eye(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def _solve(K, f):
    """Gaussian elimination with partial pivoting."""
    n = len(K)
    A = [row[:] + [f[i]] for i, row in enumerate(K)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        for r in range(c + 1, n):
            m = A[r][c] / A[c][c]
            if m:
                for k in range(c, n + 1):
                    A[r][k] -= m * A[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (A[i][n] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x


def _beam_K(xs, EI):
    n = len(xs)
    K = [[0.0] * (2 * n) for _ in range(2 * n)]
    for e in range(n - 1):
        h = xs[e + 1] - xs[e]
        ke = [[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h],
              [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]]
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for i in range(4):
            for j in range(4):
                K[idx[i]][idx[j]] += EI / h ** 3 * ke[i][j]
    return K


PENALTY = 1e9


def strip_deflection(a, EI, loads, ends, nel=90):
    """Euler-Bernoulli strip of span a, EI constant, point loads [(x, P)], end conditions
    ('ss' | 'clamp') at each end. Returns (nodes, nodal [w, theta] vector)."""
    xs = [a * i / nel for i in range(nel + 1)]
    K = _beam_K(xs, EI)
    n = len(xs)
    f = [0.0] * (2 * n)
    for x, P in loads:
        i = min(range(n), key=lambda k: abs(xs[k] - x))
        f[2 * i] += P
    kmax = max(K[i][i] for i in range(2 * n))
    for end, cond in zip((0, n - 1), ends):
        K[2 * end][2 * end] += PENALTY * kmax
        if cond == "clamp":
            K[2 * end + 1][2 * end + 1] += PENALTY * kmax
    return xs, _solve(K, f)


def _node(xs, x):
    return min(range(len(xs)), key=lambda k: abs(xs[k] - x))


# ═══════════════════════════════════════════════════ 3b. LAMINATED-PLATE FINITE ELEMENT (stdlib only)
# Bogner-Fox-Schmit element: bicubic Hermite, C1-conforming Kirchhoff plate, 4 dof per node (w, w_x, w_y,
# w_xy), full 3x3 anisotropic D, 5x5 Gauss (exact for the element). Tensor grid, quarter model on the two
# symmetry lines of the bolt square (valid while D16 = D26 = 0, asserted in the selfcheck), banded LDL^T.
# Ported from the independent QA's numpy/scipy version (full plate, h = 0.75 mm), whose fine-mesh
# FE / strip ratios are kept below as the convergence reference.
_GP5 = (-0.9061798459386640, -0.5384693101056831, 0.0, 0.5384693101056831, 0.9061798459386640)
_GW5 = (0.2369268850561891, 0.4786286704993665, 0.5688888888888889, 0.4786286704993665, 0.2369268850561891)
_LOC = ((0, 0), (1, 0), (1, 1), (0, 1))          # element corner order
_SUB = ((0, 0), (1, 0), (0, 1), (1, 1))          # w, w_x, w_y, w_xy
FE_H_PLATE = 1.5e-3      # m, element size on the adapter plate (quarter: 30 x 30 elements)
FE_H_PAD = 4.0e-3        # m, element size on the wing pad (quarter: 17 x 17 elements)
# independent QA, full-plate BFS FE at h = 0.75 mm: FE / strip ratio (this module's strip functions), (rocking, pull-off)
FE_QA_RATIO = {"plate": (0.21943, 0.29859), "pad ss": (0.35724, 0.50467), "pad clamp": (0.22244, 0.25850)}
FE_QA_TOL = 0.02         # the ported FE shall reproduce them within 2 %
_FE_CACHE = {}


def _herm(xi, a):
    """1D cubic Hermite on [0, a] at xi in [0, 1]: (N, dN/dx, d2N/dx2), dof order w0, w0', w1, w1'."""
    N = (1 - 3 * xi ** 2 + 2 * xi ** 3, a * (xi - 2 * xi ** 2 + xi ** 3), 3 * xi ** 2 - 2 * xi ** 3, a * (-xi ** 2 + xi ** 3))
    dN = ((-6 * xi + 6 * xi ** 2) / a, 1 - 4 * xi + 3 * xi ** 2, (6 * xi - 6 * xi ** 2) / a, -2 * xi + 3 * xi ** 2)
    d2N = ((-6 + 12 * xi) / a ** 2, (-4 + 6 * xi) / a, (6 - 12 * xi) / a ** 2, (-2 + 6 * xi) / a)
    return N, dN, d2N


def bfs_ke(a, b, D):
    """16 x 16 BFS element stiffness of an a x b element, curvatures (w_xx, w_yy, 2 w_xy), full D."""
    K = [[0.0] * 16 for _ in range(16)]
    for gx, wx in zip(_GP5, _GW5):
        Nx, dNx, ddNx = _herm(0.5 * (gx + 1), a)
        for gy, wy in zip(_GP5, _GW5):
            Ny, dNy, ddNy = _herm(0.5 * (gy + 1), b)
            B = [[0.0] * 16 for _ in range(3)]
            c = 0
            for i, j in _LOC:
                for sx, sy in _SUB:
                    ix, iy = 2 * i + sx, 2 * j + sy
                    B[0][c] = ddNx[ix] * Ny[iy]
                    B[1][c] = Nx[ix] * ddNy[iy]
                    B[2][c] = 2 * dNx[ix] * dNy[iy]
                    c += 1
            w = 0.25 * wx * wy * a * b
            DB = [[sum(D[r][k] * B[k][c] for k in range(3)) for c in range(16)] for r in range(3)]
            for p in range(16):
                b0, b1, b2 = B[0][p], B[1][p], B[2][p]
                Kp = K[p]
                for q in range(p, 16):
                    Kp[q] += w * (b0 * DB[0][q] + b1 * DB[1][q] + b2 * DB[2][q])
    for p in range(16):
        for q in range(p):
            K[p][q] = K[q][p]
    return K


def fe_grid(keys, h):
    """Node coordinates through every key point, element size <= h."""
    keys = sorted(set(round(k, 12) for k in keys))
    xs = [keys[0]]
    for a, b in zip(keys[:-1], keys[1:]):
        n = max(1, int(math.ceil((b - a) / h - 1e-9)))
        xs += [a + (b - a) * i / n for i in range(1, n + 1)]
    return xs


def _band_solve(K, bw, f):
    """Symmetric positive-definite banded solve, upper band stored K[i][j - i] (j - i <= bw); LDL^T in place."""
    n = len(K)
    for k in range(n):
        rk = K[k]
        d = rk[0]
        m = min(bw, n - 1 - k)
        for j in range(1, m + 1):
            v = rk[j]
            if v:
                fac = v / d
                rj = K[k + j]
                for t in range(0, m - j + 1):
                    rj[t] -= fac * rk[j + t]
    y = list(f)
    for k in range(n):
        rk = K[k]
        yk = y[k] / rk[0]
        for j in range(1, min(bw, n - 1 - k) + 1):
            if rk[j]:
                y[k + j] -= rk[j] * yk
    x = [0.0] * n
    for k in range(n - 1, -1, -1):
        rk = K[k]
        s = y[k]
        for j in range(1, min(bw, n - 1 - k) + 1):
            s -= rk[j] * x[k + j]
        x[k] = s / rk[0]
    return x


def plate_fe_solve(xs, ys, D, fixed, loads):
    """BFS plate on the tensor grid xs x ys. fixed(i, j, x, y) -> set of local dofs held at zero (0 w, 1 w_x,
    2 w_y, 3 w_xy); loads {(i, j): P} transverse. Returns (w(i, j), number of free dofs)."""
    nx, ny = len(xs), len(ys)
    gid, nfree = {}, 0
    for i in range(nx):
        for j in range(ny):
            fx = fixed(i, j, xs[i], ys[j])
            for k in range(4):
                if k not in fx:
                    gid[(i, j, k)] = nfree
                    nfree += 1
    bw, kes, conn = 0, {}, []
    for i in range(nx - 1):
        for j in range(ny - 1):
            key = (round(xs[i + 1] - xs[i], 12), round(ys[j + 1] - ys[j], 12))
            if key not in kes:
                kes[key] = bfs_ke(xs[i + 1] - xs[i], ys[j + 1] - ys[j], D)
            dofs = [gid.get((i + di, j + dj, k), -1) for di, dj in _LOC for k in range(4)]
            live = [g for g in dofs if g >= 0]
            if live:
                bw = max(bw, max(live) - min(live))
            conn.append((kes[key], dofs))
    K = [[0.0] * (bw + 1) for _ in range(nfree)]
    for ke, dofs in conn:
        for p, gp in enumerate(dofs):
            if gp >= 0:
                row, Kg = ke[p], K[gp]
                for q, gq in enumerate(dofs):
                    if gq >= gp:
                        Kg[gq - gp] += row[q]
    f = [0.0] * nfree
    for (i, j), P in loads.items():
        f[gid[(i, j, 0)]] += P
    u = _band_solve(K, bw, f)
    return (lambda i, j: u[gid[(i, j, 0)]] if (i, j, 0) in gid else 0.0), nfree


def _sym(load, i, j):
    """Quarter-model lines: y = 0 is a symmetry line for both load cases; x = 0 is antisymmetric for the
    rocking couple (w, w_y held) and symmetric for the pull-off (w_x, w_xy held)."""
    s = set()
    if i == 0:
        s |= {0, 2} if load == "rot" else {1, 3}
    if j == 0:
        s |= {2, 3}
    return s


def _edge(kind, i, j, n):
    s = set()
    if i == n:
        s |= {0, 1, 2, 3} if kind == "clamp" else {0, 2}
    if j == n:
        s |= {0, 1, 2, 3} if kind == "clamp" else {0, 1}
    return s


def _bolt_k(w_bolt, load):
    """Four bolts at (+/-s/2, +/-s/2), 1 N each (signed with x for the couple): stiffness from the bolt deflection."""
    return 4 * (S_BOLT / 2) ** 2 / w_bolt if load == "rot" else 4.0 / w_bolt


def fe_unit(part, load, h=None, D=None):
    """Stiffness of one QI unit (UNIT_QI plies, nominal E) from the plate FE, cached. part: 'plate' (adapter,
    SIDE_PLATE square, free outer edges, rigid spigot patch |x|, |y| <= AC held) or 'pad ss' / 'pad clamp' (wing
    pad, SIDE_PAD square, laminate only, edges simply supported / clamped); load: 'rot' (N m/rad, the bolt couple
    about y) or 'z' (N/m, the four bolts pulling together)."""
    D = D_MAT_UNIT if D is None else D
    h = (FE_H_PLATE if part == "plate" else FE_H_PAD) if h is None else h
    key = (part, load, h, tuple(map(tuple, D)))
    if key in _FE_CACHE:
        return _FE_CACHE[key]
    if part == "plate":
        xs = fe_grid([0.0, AC, S_BOLT / 2, SIDE_PLATE / 2], h)

        def fixed(i, j, x, y):
            return {0, 1, 2, 3} if (x <= AC + 1e-12 and y <= AC + 1e-12) else _sym(load, i, j)
    else:
        kind = part.split()[1]
        xs = fe_grid([0.0, S_BOLT / 2, SIDE_PAD / 2], h)
        n = len(xs) - 1

        def fixed(i, j, x, y):
            return _sym(load, i, j) | _edge(kind, i, j, n)
    ib = _node(xs, S_BOLT / 2)
    w, _nf = plate_fe_solve(xs, xs, D, fixed, {(ib, ib): 1.0})
    _FE_CACHE[key] = _bolt_k(w(ib, ib), load)
    return _FE_CACHE[key]


def _scale(n_plies, e_scale):
    return e_scale * (n_plies / UNIT_QI) ** 3


def _ends(ends):
    kind = ends if isinstance(ends, str) else ends[0]
    if not isinstance(ends, str) and len(set(ends)) != 1:
        raise ValueError("the pad FE takes one edge condition all round")
    return kind


def fe_plate_rocking(n_plies, e_scale=1.0):
    """N m/rad, adapter plate rocking about the spigot, plate FE (D scales exactly with the cube law)."""
    return _scale(n_plies, e_scale) * fe_unit("plate", "rot")


def fe_plate_pulloff(n_plies, e_scale=1.0):
    """N/m, adapter plate under the four bolts pulling together against the spigot, plate FE."""
    return _scale(n_plies, e_scale) * fe_unit("plate", "z")


def fe_pad_rocking(n_plies, ends="ss", e_scale=1.0):
    """N m/rad, wing pad rocking under the bolt couple, plate FE; ends 'ss' or 'clamp' (or a pair of them)."""
    return _scale(n_plies, e_scale) * fe_unit("pad " + _ends(ends), "rot")


def fe_pad_pulloff(n_plies, ends="ss", e_scale=1.0):
    """N/m, wing pad under the four bolts pulling together, plate FE."""
    return _scale(n_plies, e_scale) * fe_unit("pad " + _ends(ends), "z")


def fe_validation(nel=8):
    """Isotropic square plate, centre point load, quarter model on nel x nel elements: the textbook
    coefficients alpha in w = alpha P a^2 / D (simply supported 0.01160, clamped 0.00560). Returns
    {kind: (alpha FE, alpha textbook)}."""
    nu = 0.3
    Dv = [[1.0, nu, 0.0], [nu, 1.0, 0.0], [0.0, 0.0, (1 - nu) / 2]]
    xs = [0.5 * i / nel for i in range(nel + 1)]
    out = {}
    for kind, ref in (("ss", 0.01160), ("clamp", 0.00560)):
        w, _ = plate_fe_solve(xs, xs, Dv, lambda i, j, x, y: ({1, 3} if i == 0 else set()) | ({2, 3} if j == 0 else set())
                              | _edge(kind, i, j, nel), {(0, 0): 0.25})
        out[kind] = (w(0, 0), ref)
    return out


# ═══════════════════════════════════════════════════ 4. THE COMPLIANCE CHAIN OF ONE PYLON
_LAM_UNIT = L.laminate(L.STACK_QI)
D_MAT_UNIT = [list(r) for r in _LAM_UNIT["D"]]   # N m, full 3x3 D of one QI unit (4 plies), D66 of the 45s included
D_UNIT = D_MAT_UNIT[0][0]                        # N m, bending stiffness per unit width of one QI unit
SHEAR_KD = 0.95          # ASSUMED: transverse-shear knockdown on the plate's rocking stiffness (Kirchhoff FE omits 5-9 %)


def D_of(n_plies, e_scale=1.0):
    """Bending stiffness per unit width of an n-ply QI laminate laid as scaled-thickness
    sub-laminates of the parent's QI stack: D scales with the cube of the thickness."""
    return e_scale * D_UNIT * (n_plies / UNIT_QI) ** 3


def D_matrix_of(n_plies, e_scale=1.0):
    """Full D matrix of the block-laid n-ply laminate: the QI unit's D x (n / UNIT_QI)^3 x e_scale."""
    return [[_scale(n_plies, e_scale) * v for v in r] for r in D_MAT_UNIT]


def t_of(n_plies):
    return n_plies * T_PLY


def h_adapter(n_plate):
    """Stack height of the adapter (plate + spigot engagement): the strut is shortened by the
    same amount, so the pod does not move (lam's own ASSUMED rule)."""
    return t_of(n_plate) + SPIGOT_LEN


# ---- the beam-strip models: CROSS-CHECK ONLY (they overstate the stiffness; not in the chain)
def k_pad_rot_strip(n_pad, ends, e_scale=1.0):
    """N m/rad: strip model of the pad, span PAD_SPAN, width PAD_W, the bolt-line couple of +/-1 N at +/-s/2."""
    EI = D_of(n_pad, e_scale) * PAD_W
    xs, u = strip_deflection(PAD_SPAN, EI, [(PAD_SPAN / 2 + S_BOLT / 2, 1.0), (PAD_SPAN / 2 - S_BOLT / 2, -1.0)], ends)
    d = u[2 * _node(xs, PAD_SPAN / 2 + S_BOLT / 2)]
    return 1.0 / (d / (2 * (S_BOLT / 2) ** 2))


def k_pad_z_strip(n_pad, ends, e_scale=1.0):
    """N/m: strip model of the pad under the symmetric bolt-line pair."""
    EI = D_of(n_pad, e_scale) * PAD_W
    xs, u = strip_deflection(PAD_SPAN, EI, [(PAD_SPAN / 2 + S_BOLT / 2, 1.0), (PAD_SPAN / 2 - S_BOLT / 2, 1.0)], ends)
    return 2.0 / u[2 * _node(xs, PAD_SPAN / 2 + S_BOLT / 2)]


def k_plate_rot_strip(n_plate, e_scale=1.0):
    """N m/rad: strip model of the adapter plate, a cantilever of clear length ell = s/2 - AC, full width, two sides."""
    EI = D_of(n_plate, e_scale) * SIDE_PLATE
    ell = S_BOLT / 2 - AC
    return 6.0 * EI * (S_BOLT / 2) ** 2 / ell ** 3


def k_plate_z_strip(n_plate, e_scale=1.0):
    EI = D_of(n_plate, e_scale) * SIDE_PLATE
    ell = S_BOLT / 2 - AC
    return 2.0 * 3.0 * EI / ell ** 3


# ---- the links of the chain: plate and pad from the plate FE, bolts axial
def k_pad_rot(n_pad, ends, e_scale=1.0, pad=None):
    """N m/rad: wing pad rocking stiffness, plate FE (SIDE_PAD square, pad laminate only). pad: None (the
    block-laid n_pad laminate, the adopted model) or a PAD_CASES entry (its own D, an upside or a bond case)."""
    if pad is not None:
        return e_scale * fe_unit("pad " + _ends(ends), "rot", D=pad["D"])
    return fe_pad_rocking(n_pad, ends, e_scale)


def k_pad_z(n_pad, ends, e_scale=1.0, pad=None):
    """N/m: wing pad pull-off stiffness, plate FE."""
    if pad is not None:
        return e_scale * fe_unit("pad " + _ends(ends), "z", D=pad["D"])
    return fe_pad_pulloff(n_pad, ends, e_scale)


def k_plate_rot(n_plate, e_scale=1.0):
    """N m/rad: adapter plate rocking stiffness, plate FE x SHEAR_KD."""
    return SHEAR_KD * fe_plate_rocking(n_plate, e_scale)


def k_plate_z(n_plate, e_scale=1.0):
    """N/m: adapter plate pull-off stiffness, plate FE."""
    return fe_plate_pulloff(n_plate, e_scale)


def k_bolt_z(n_plate, n_pad, pad=None):
    grip = t_of(n_plate) + (t_of(n_pad) if pad is None else pad["t"])
    return N_BOLT * E_STEEL * A_BOLT / grip


def base_stiffness(n_plate, n_pad, ends, e_scale=1.0, pad=None):
    """The base's stiffnesses, series chain: rocking (plate, pad, bolts) and pull-off (pad, plate, bolts),
    plate and pad from the plate FE. The strip models ride along as the cross-check ('strip_*'). pad: see k_pad_rot."""
    kb_rot = k_bolt_z(n_plate, n_pad, pad) * (S_BOLT / 2) ** 2
    kp, kd = k_plate_rot(n_plate, e_scale), k_pad_rot(n_pad, ends, e_scale, pad)
    kpz, kdz, kbz = k_plate_z(n_plate, e_scale), k_pad_z(n_pad, ends, e_scale, pad), k_bolt_z(n_plate, n_pad, pad)
    k_rot = 1.0 / (1.0 / kp + 1.0 / kd + 1.0 / kb_rot)
    k_z = 1.0 / (1.0 / kdz + 1.0 / kpz + 1.0 / kbz)
    return dict(k_rot=k_rot, k_z=k_z, k_plate=kp, k_pad=kd, k_bolt=kb_rot, k_plate_z=kpz, k_pad_z=kdz, k_bolt_z=kbz,
                strip_plate=k_plate_rot_strip(n_plate, e_scale), strip_pad=k_pad_rot_strip(n_pad, ends, e_scale))


# ═══════════════════════════════════════════════════ 5. THE POD ON THE BASE: FIRST MODE
def pod_inertia(pose_deg, m_total=None):
    """Mass, centre of mass (x, z) from the pod-body centre (z down) and inertia tensor about it
    of the gimbal LRU at an elevation below horizontal; the masts are a rod of M_MASTS."""
    m_total = M_POD if m_total is None else m_total
    Mb = m_total - M_MASTS
    R = POD_D / 2
    el = math.radians(pose_deg)
    pts = [(Mb, 0.0, 0.0, 0.0)]
    n = 12
    for k in range(n):
        s = (k + 0.5) / n * MAST_L
        pts.append((M_MASTS / n, R + s * math.cos(el), 0.0, s * math.sin(el)))
    M = sum(p[0] for p in pts)
    cx = sum(p[0] * p[1] for p in pts) / M
    cz = sum(p[0] * p[3] for p in pts) / M
    I = [[0.0] * 3 for _ in range(3)]
    Ibx = Mb * (3 * R * R + POD_H ** 2) / 12
    Ibz = Mb * R * R / 2
    I[0][0] += Ibx
    I[1][1] += Ibx
    I[2][2] += Ibz
    for m, x, y, z in pts:
        dx, dy, dz = x - cx, y, z - cz
        I[0][0] += m * (dy * dy + dz * dz)
        I[1][1] += m * (dx * dx + dz * dz)
        I[2][2] += m * (dx * dx + dy * dy)
        I[0][2] -= m * dx * dz
        I[2][0] -= m * dx * dz
    return M, (cx, 0.0, cz), I


def _link(r):
    """6x6 map of (u, theta) from a root to a tip rigidly offset by r."""
    rx, ry, rz = r
    A = _eye(6)
    A[0][4], A[0][5] = rz, -ry
    A[1][3], A[1][5] = -rz, rx
    A[2][3], A[2][4] = ry, -rx
    return A


def _beam_flex(Ln, EI, GJ, EA):
    C = [[0.0] * 6 for _ in range(6)]
    a, b, c = Ln ** 3 / (3 * EI), Ln ** 2 / (2 * EI), Ln / EI
    C[0][0], C[0][4], C[4][0], C[4][4] = a, b, b, c
    C[1][1], C[1][3], C[3][1], C[3][3] = a, -b, -b, c
    C[2][2], C[5][5] = Ln / EA, Ln / GJ
    return C


def strut_section():
    """Section properties of the 16 mm square spigot tube: I, J, A."""
    b, t = SPIGOT_B, SPIGOT_WALL
    Ii = (b ** 4 - (b - 2 * t) ** 4) / 12
    Am = (b - t) ** 2
    J = 4 * Am * Am * t / (4 * (b - t))
    A = b * b - (b - 2 * t) ** 2
    return Ii, J, A


def pod_modes(pose_deg, n_plate, n_pad, ends, e_scale=1.0, m_total=None, pad=None):
    """Six rigid-body-on-flexibility modes (Hz, ascending) of the pod at its centre of mass,
    on the neck + base chain of one pylon. Returns (freqs, info)."""
    M, (cx, cy, cz), I = pod_inertia(pose_deg, m_total)
    Lcg = PYLON_DROP + cz
    Ln = PYLON_DROP - POD_H / 2 - h_adapter(n_plate)
    Ii, J, A = strut_section()
    Cb = _beam_flex(Ln, E_AL * Ii, G_AL * J, E_AL * A)
    k = base_stiffness(n_plate, n_pad, ends, e_scale, pad)
    Cbase = [[0.0] * 6 for _ in range(6)]
    Cbase[2][2] = 1.0 / k["k_z"]
    Cbase[3][3] = Cbase[4][4] = 1.0 / k["k_rot"]
    B = _link((0.0, 0.0, Ln))
    BC = _mm(_mm(B, Cbase), _tr(B))
    Ctip = [[Cb[i][j] + BC[i][j] for j in range(6)] for i in range(6)]
    Acg = _link((cx, 0.0, Lcg - Ln))
    Ccg = _mm(_mm(Acg, Ctip), _tr(Acg))
    K = L.mat_inv(Ccg)
    Mm = [[0.0] * 6 for _ in range(6)]
    for i in range(3):
        Mm[i][i] = M
        for j in range(3):
            Mm[3 + i][3 + j] = I[i][j]
    vals, vecs = flutter26e.generalized_eig(K, Mm)
    fs = sorted(math.sqrt(max(v, 0.0)) / (2 * math.pi) for v in vals)
    return fs, dict(M=M, cx=cx, cz=cz, Lcg=Lcg, Ln=Ln, k=k, K=K, M6=Mm)


def first_mode_band(n_plate, n_pad, m_total=None, pad=None):
    """The first mode of the pod on its base as a bracket over the pad's edge condition and the
    laminate modulus scatter, and over the pod's elevation. Returns a dict with the floor (simply
    supported pad, E -10 %, the lowest pose), the ceiling at the same pose (clamped, E +10 %), and
    the per-pose table."""
    rows = []
    for pose in POSES_DEG:
        lo = pod_modes(pose, n_plate, n_pad, ("ss", "ss"), 1.0 - E_SCATTER, m_total, pad)[0][0]
        nom = pod_modes(pose, n_plate, n_pad, ("ss", "ss"), 1.0, m_total, pad)[0][0]
        hi = pod_modes(pose, n_plate, n_pad, ("clamp", "clamp"), 1.0 + E_SCATTER, m_total, pad)[0][0]
        rows.append(dict(pose=pose, lo=lo, nom=nom, hi=hi))
    gov = min(rows, key=lambda r: r["lo"])
    return dict(floor=gov["lo"], nominal=gov["nom"], ceiling=gov["hi"], gov_pose=gov["pose"], rows=rows)


# ═══════════════════════════════════════════════════ 6. THE SEPARATION RULE AND THE STIFFENED VARIANT
F_TARGET = SEPARATION * F_WING_HI                       # Hz, what the base floor must reach
# The plate FE is the stiffness model; it is a lower bound in preload and contact (no bolt clamp-up, no
# plate-to-pad contact) but omits transverse shear (Kirchhoff: about 5-9 % more compliance, NOT conservative),
# partly covered by SHEAR_KD on the plate. The adopted floor must clear the line by a stated design margin.
KD_MARGIN = 1.10    # ASSUMED design margin: the FE floor must clear the line by 10 % in frequency (21 % in stiffness)
TRANSMISSIBILITY_RULE = SEPARATION ** 2 / (SEPARATION ** 2 - 1.0)   # amplitude ratio of base to pod at the band top, undamped


def variant_mass(n_plate, n_pad):
    """kg added to the aircraft, over the baseline, by the pair of laminates (both pylons)."""
    d_plate = (n_plate / N_PLATE_0 - 1.0) * lam.M_PLATE
    d_pad = (n_pad - N_PAD_0) * SIDE_PAD ** 2 * T_PLY * RHO_PLY      # added pad plies carry no skin credit (M_PAD_0 is net of the skin it replaces)
    return N_PYLON * (d_plate + d_pad)


def variant_search(target_hz=None):
    """Every (plate plies, pad plies) on the grid: floor, ceiling, added mass; and the lightest whose FE floor
    (E -10 %, pad simply supported, lowest pose) clears KD_MARGIN x the target. Ties on mass go to fewer plies."""
    target_hz = F_TARGET if target_hz is None else target_hz
    rows = []
    for n_plate in N_GRID:
        for n_pad in N_GRID:
            band = first_mode_band(n_plate, n_pad)
            rows.append(dict(n_plate=n_plate, n_pad=n_pad, floor=band["floor"], ceiling=band["ceiling"],
                             nominal=band["nominal"], dm=variant_mass(n_plate, n_pad), band=band,
                             meets_line=band["floor"] >= target_hz,
                             meets=band["floor"] >= KD_MARGIN * target_hz))
    ok = [r for r in rows if r["meets"]]
    best = min(ok, key=lambda r: (r["dm"], r["n_plate"] + r["n_pad"])) if ok else None
    return rows, best


def variant_cost(n_plate, n_pad, mfg_mod, labour_eur_h):
    """EUR (lo, hi) added by the variant laminates over the baseline, through the parent's own
    part functions: `mfg_mod` is fischer26e_mfg (Part, part_hours, part_material_eur); the
    caller passes the labour rate pair. Fixed terms (bagging, mould preparation) cancel in the
    difference because the footprint is the same."""
    Pt = mfg_mod.Part

    def parts(npl, npd):
        a_pl, a_pd = SIDE_PLATE ** 2, SIDE_PAD ** 2
        return [Pt("26ELE-761", "pylon adapter plates (2)", "layup table", N_PYLON * npl * a_pl, 0.0, N_PYLON * a_pl, 0.0),
                Pt("26ELE-762", "wing pylon pads (2)", "layup table", N_PYLON * npd * a_pd, 0.0, N_PYLON * a_pd, 0.0)]

    def tot(ps):
        h = sum(mfg_mod.part_hours(p)["total"] for p in ps)
        lo = sum(mfg_mod.part_material_eur(p)[0] for p in ps)
        hi = sum(mfg_mod.part_material_eur(p)[1] for p in ps)
        return h, lo, hi

    h1, m1lo, m1hi = tot(parts(n_plate, n_pad))
    h0, m0lo, m0hi = tot(parts(N_PLATE_0, N_PAD_0))
    dh = h1 - h0
    return dict(hours=dh, material=(m1lo - m0lo, m1hi - m0hi),
                labour=(dh * labour_eur_h[0], dh * labour_eur_h[1]),
                total=((m1lo - m0lo) + dh * labour_eur_h[0], (m1hi - m0hi) + dh * labour_eur_h[1]))


# ═══════════════════════════════════════════════════ 7. TURBULENCE AT THE PAD (lazy: needs `fcs`)
# Dryden gusts (MIL-F-8785C, the parent's L and sigma) through the CLOSED loops of `fcs`, then the
# lever arms to the pad, then the wing's first bending mode. Everything is linear in sigma, so the
# responses are computed once per unit sigma and scaled to light / moderate / severe.
SEVERITIES = ("light", "moderate", "severe")
OMEGA_LO, OMEGA_HI, N_BASE_GRID, N_DENSE_GRID = 0.01, 400.0, 1600, 1400   # rad/s
WING_BAND_FRAC = 0.25            # the dense grid spans the wing mode +/- this fraction
_CACHE = {}


def _fcs():
    import fischer26ele_fcs as fcs
    return fcs


def _dyn26e():
    import fischer26e_dyn as d
    return d


# ---- turbulence intensity: MIL-F-8785C medium/high altitude (above 2,000 ft AGL: isotropic, sigma_u = sigma_v =
# sigma_w from the exceedance curves of Fig. 7). The parent's 0.1 x W20 rule (para 3.7.3.4 p.53) is the LOW-altitude
# model (below about 2,000 ft AGL, para 3.8.1 p.60; scale lengths per Figs. 10/11 for 10 < h < 1,000 ft) and is kept
# as a second set, reported alongside.
FT = 0.3048
H_DESIGN_AGL_M = pd.H_AGL_STATION                 # m AGL, the 26E-LE stand-off station (layer 1)
H_DESIGN_AGL_FT = H_DESIGN_AGL_M / FT             # ft AGL
SIGMA_FIG7_ALT_FT = (500.0, 1750.0, 3750.0, 7500.0)                 # ft, the figure's first four altitude columns
SIGMA_FIG7_FT_S = {                                                 # ft/s, sigma by probability of exceedance
    "light": (6.6, 6.9, 7.4, 6.7),        # curve 3, P = 1e-2
    "moderate": (8.6, 9.6, 10.6, 10.1),   # curve 4, P = 1e-3
    "severe": (15.6, 17.6, 23.0, 23.6),   # curve 6, P = 1e-5
}
SIGMA_FIG7_POE = {"light": 1e-2, "moderate": 1e-3, "severe": 1e-5}
SIGMA_FIG7_DIGITIZED_FT_S = {"light": 7.0, "moderate": 10.0, "severe": 22.0}   # ft/s, primary Fig. 7 read at 3,281 ft
SIGMA_FIG7_READ_TOL_FT_S = {"light": 0.5, "moderate": 0.5, "severe": 1.0}       # ft/s, reading accuracy of the digitizing
SIGMA_FIG7_SOURCE = ("MIL-F-8785C Fig. 7 p.49 ('Medium/High Altitude Only'; altitude axis in thousands of feet, MSL or "
                     "AGL not stated by the document), table values as transcribed in JSBSim FGWinds.cpp (POE_Table, "
                     "curves 3/4/6), linear in altitude; CONFIRMED against the primary figure digitized at 3,281 ft: about "
                     "7.0 / 10.0 / 22 ft/s (+/-0.5, +/-1 at 1e-5) against the package's 7.28 / 10.36 / 21.73 ft/s. The "
                     "severity mapping light 1e-2, moderate 1e-3, severe 1e-5 is NOT in MIL-F-8785C (its Fig. 7 overlays "
                     "separate simplified Light/Moderate/Severe curves, about 5 / 10 / 21 ft/s at low altitude); the mapping is "
                     "the MathWorks Dryden/von Karman block documentation's, and MIL-HDBK-1797 Fig. 262 reads similarly "
                     "(a reading of the figure, not a quotation)")
L_VON_KARMAN = 2500.0 * FT        # m, MIL-F-8785C para 3.7.2.1 p.47-48: L_u = L_v = L_w = 2,500 ft von Karman above 2,000 ft
# The design basis of the base-motion spec: von Karman, L = 2,500 ft, quasi-steady lift (no Sears credit). DECIDED here:
#  * the spec is a structural-dynamic environment (a narrow wing line well above the integral-scale break), not a
#    flying-qualities case; MIL-F-8785C para 3.7.1 p.45 itself says von Karman shall be used where feasible so that
#    the flying-qualities analyses are consistent with the comparable structural analyses (Dryden permitted
#    otherwise); MIL-HDBK-1797 App. A 4.9.2 says the same and p.818 that von Karman's advantage matters when
#    significant content is about a decade or more above the integral-scale break, which is where the wing line sits
#    (L omega / V about 1,400 on the 1,750 ft scale, 2,000 on the 2,500 ft one);
#  * the Dryden column depends on the Dryden CONVENTION, the governing von Karman does not (see DRYDEN_CONVENTIONS);
#  * the loads standards use von Karman alone: 14 CFR 25.341(b) (L = 2,500 ft, unsteady aerodynamics required) and
#    FAA AC 25.341-1 6.3.1.2; Dryden is not named there;
#  * Sears is NOT credited: the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics also
#    lowers, so applying Sears to the gust force alone is not conservative-consistent; the Liepmann form is an
#    approximation (QA, 2026-10-05: exact Sears gives |S| 0.441 at k = 0.76 against Liepmann 0.416, so the bracket
#    is about 6% low in |S|); VK x Sears is reported as the lower bracket only.
GUST_GOVERNING = "von Karman"
GUST_TAG = "_vk"                  # the result-dict suffix of the governing spectrum ('' = Dryden)
GUST_SOURCES = (
    ("https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-25/subpart-C/subject-group-ECFR3e855ea22ea15d0/section-25.341",
     "14 CFR 25.341(b): continuous turbulence by a von Karman PSD, L = 2,500 ft; the dynamic analysis must take into "
     "account unsteady aerodynamic characteristics and all significant structural degrees of freedom"),
    ("https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_25_341-1.pdf",
     "FAA AC 25.341-1 6.3.1.2: Gaussian turbulence with a von Karman PSD, L = 2,500 ft; 7.4: unsteady 2-D or 3-D "
     "aerodynamics with the build-up of lift and gust penetration; no Dryden option"),
    ("https://ntrs.nasa.gov/api/citations/19870012922/downloads/19870012922.pdf",
     "Moorhouse and Heffley (NASA N87-22355) on MIL-F-8785C: both forms are retained; von Karman yields the more "
     "correct spectrum, Dryden is easier to realise; the difference is not an issue unless the spectral content is a "
     "decade or more above the integral-scale break frequency"),
    ("https://www.mathworks.com/help/aeroblks/vonkarmanwindturbulencemodelcontinuous.html",
     "MIL-F-8785C above 2,000 ft: L_u = L_v = L_w = 2,500 ft for von Karman; MIL-HDBK-1797/1797B: L_u = 2 L_v = "
     "2 L_w = 2,500 ft (the same w spectrum in its 2 L_w form); Dryden 1,750 ft; exceedance 1e-2/1e-3/1e-5 light/"
     "moderate/severe"),
)
# PRIMARY texts read (owner-supplied MIL-F-8785C, 5 Nov 1980, and MIL-HDBK-1797, 19 Dec 1997). MIL-F-8785C: PDF page
# = printed page. MIL-HDBK-1797: PDF page with the printed page in brackets.
GUST_PRIMARY = (
    ("MIL-F-8785C para 3.7.1 p.45", "where feasible the von Karman form shall be used for the continuous turbulence "
     "model so that the flying qualities analyses will be consistent with the comparable structural analyses; Dryden is "
     "permissible when no comparable structural analysis is performed or von Karman is not feasible"),
    ("MIL-F-8785C para 3.7.1.1/3.7.1.2 p.47", "von Karman w: sigma^2 (L_w/pi) [1 + 8/3 (1.339 L_w Omega)^2] / "
     "[1 + (1.339 L_w Omega)^2]^(11/6); Dryden w: sigma^2 (L_w/pi) [1 + 3 (L_w Omega)^2] / [1 + (L_w Omega)^2]^2"),
    ("MIL-F-8785C para 3.7.2.1 p.47-48", "above 2,000 ft: L_u = L_v = L_w = 2,500 ft von Karman, 1,750 ft Dryden"),
    ("MIL-F-8785C Fig. 7 p.49", "intensity vs altitude by probability of exceedance, 'Medium/High Altitude Only'; MSL or "
     "AGL not stated; checked by digitizing at 3,281 ft (SIGMA_FIG7_SOURCE)"),
    ("MIL-F-8785C Fig. 9 p.52", "W20 about 15 / 30 / 45 kt for light / moderate / severe"),
    ("MIL-F-8785C para 3.7.3.4 p.53, 3.8.1 p.60", "0.1 x W20 is the low-altitude model (below about 2,000 ft AGL), with "
     "the Fig. 10/11 scale-length formulas for 10 < h < 1,000 ft"),
    ("MIL-HDBK-1797 App. A 4.9.2 p.804[678]", "the same von Karman-where-feasible rule; von Karman w: sigma^2 (2 L_w/pi) "
     "[1 + 8/3 (2.678 L_w Omega)^2] / [1 + (2.678 L_w Omega)^2]^(11/6); Dryden w: sigma^2 (2 L_w/pi) "
     "[1 + 12 (L_w Omega)^2] / [1 + 4 (L_w Omega)^2]^2"),
    ("MIL-HDBK-1797 p.805[679] footnote 14", "its Dryden spectra are 'the MIL-F-8785C spectra corrected for a factor of "
     "two' (AFFDL-TR-72-41); medium/high altitude isotropic with L_u = 2 L_v = 2 L_w"),
    ("MIL-HDBK-1797 p.808[682]", "L_u = 2 L_v = 2 L_w = 2,500 ft von Karman or 1,750 ft Dryden"),
    ("MIL-HDBK-1797 p.818[692]", "von Karman's advantage matters when significant content is about a decade or more above "
     "the integral-scale break"),
)


def sigma_fig7(sev, h_ft=None):
    """m/s: the Fig. 7 sigma of a severity at h_ft (ft AGL), linear between the tabulated altitudes."""
    h_ft = H_DESIGN_AGL_FT if h_ft is None else h_ft
    xs, ys = SIGMA_FIG7_ALT_FT, SIGMA_FIG7_FT_S[sev]
    if not xs[0] <= h_ft <= xs[-1]:
        raise ValueError(f"{h_ft:.0f} ft is outside the transcribed columns {xs[0]:.0f}-{xs[-1]:.0f} ft")
    return _interp(xs, ys, h_ft) * FT


def sigmas():
    """The PRIMARY intensities of the base-motion spec: MIL-F-8785C Fig. 7 at the design height, m/s."""
    return {s: sigma_fig7(s) for s in SEVERITIES}


def sigmas_low_alt():
    """The parent's low-altitude 0.1 x W20 set (W20 = 15 / 30 / 45 kt, MIL-F-8785C Fig. 9), m/s: the low-altitude model
    (below about 2,000 ft AGL, para 3.8.1), not the medium/high-altitude one used at the design height."""
    d = _dyn26e()
    return {"light": d.SIGMA_TURB_LIGHT, "moderate": d.SIGMA_TURB_MODERATE, "severe": d.SIGMA_TURB_SEVERE}


def von_karman_w(omega, V, sigma, L=L_VON_KARMAN):
    """One-sided vertical gust PSD, von Karman, MIL-F-8785C form ((m/s)^2 per rad/s; int_0^inf = sigma^2):
    sigma^2 L/(pi V) (1 + 8/3 (1.339 L omega/V)^2) / (1 + (1.339 L omega/V)^2)^(11/6). Same normalisation as the
    parent's dryden_w (L/(pi V), L = L_w); MIL-HDBK-1797's 2 L_w/(pi V) form with L_w = 1,250 ft is identical."""
    x = 1.339 * L * omega / V
    return sigma * sigma * (L / (math.pi * V)) * (1 + 8.0 / 3.0 * x * x) / (1 + x * x) ** (11.0 / 6.0)


def _dyn_free_dryden(omega, V, sigma=1.0, L=1750.0 * FT):
    """The parent's dryden_w form (MIL-F-8785C, L = 1,750 ft) for the selfcheck without importing dyn; the turbulence
    branch of the selfcheck asserts it equals fischer26e_dyn.dryden_w."""
    x = L * omega / V
    return sigma * sigma * (L / (math.pi * V)) * (1 + 3 * x * x) / (1 + x * x) ** 2


L_DRYDEN_8785C = 1750.0 * FT        # m, MIL-F-8785C Dryden L_w (= L_u = L_v), the parent's L_DRYDEN
LW_DRYDEN_HDBK = 1750.0 * FT / 2    # m, MIL-HDBK-1797 Dryden L_w (L_u = 2 L_w = 1,750 ft): 875 ft


def dryden_w_hdbk1797(omega, V, sigma=1.0, Lw=LW_DRYDEN_HDBK):
    """One-sided vertical gust PSD, Dryden, MIL-HDBK-1797 form (App. A 4.9.2 p.804[678]), Omega = omega / V:
    sigma^2 (2 L_w / (pi V)) (1 + 12 (L_w omega/V)^2) / (1 + 4 (L_w omega/V)^2)^2, L_w = 875 ft."""
    x = Lw * omega / V
    return sigma * sigma * (2 * Lw / (math.pi * V)) * (1 + 12 * x * x) / (1 + 4 * x * x) ** 2


def dryden_w_misread(omega, V, sigma=1.0):
    """The MIL-F-8785C Dryden FORM fed the handbook's L_w = 875 ft: a mixed convention that neither document
    specifies; computed only to show what mixing them does (high-frequency asymptote 3 sigma^2 V / (pi L omega^2))."""
    return _dyn_free_dryden(omega, V, sigma, LW_DRYDEN_HDBK)


# The Dryden conventions compared against the governing von Karman (tag: result-dict suffix, label). Under each,
# p_g stays the parent's dryden_p (L = 1,750 ft); v_g = w_g form / V^2 as for the others.
DRYDEN_CONVENTIONS = (
    ("", "Dryden per MIL-F-8785C / MathWorks (L_w = 1,750 ft; the parent's)"),
    ("_dh", "Dryden per MIL-HDBK-1797 (L_w = 875 ft, 2 L_w form)"),
    ("_dx", "8785C Dryden form at 875 ft (mixed, in neither document)"),
)


def dryden_w_of(tag):
    """The w_g PSD function (omega, V) at unit sigma of a DRYDEN_CONVENTIONS tag."""
    return {"": _dyn_free_dryden, "_dh": dryden_w_hdbk1797, "_dx": dryden_w_misread}[tag]


def sears_sq(k):
    """|S(k)|^2 ~ 1 / (1 + 2 pi k): the Liepmann approximation to the Sears function (APPROXIMATION, CITED form); exact Sears is about 6% higher in |S| near k = 0.76 (QA),
    k = omega b / V with b the semi-chord."""
    return 1.0 / (1.0 + 2 * math.pi * k)


def pad_arms():
    """Lever arms (m) from the CG to the pylon pad in body axes: x forward, y right, z down."""
    return dict(x=pd.X_CG - pd26e.X_MAST_GIMBAL, y=Y_PYLON, z=pd.Z_CG - pd26e.Z_WING)


def _grid(w_modes):
    lo, hi = math.log(OMEGA_LO), math.log(OMEGA_HI)
    g = [math.exp(lo + (hi - lo) * i / (N_BASE_GRID - 1)) for i in range(N_BASE_GRID)]
    a, b = min(w_modes) * (1 - WING_BAND_FRAC), max(w_modes) * (1 + WING_BAND_FRAC)
    g += [a + (b - a) * i / (N_DENSE_GRID - 1) for i in range(N_DENSE_GRID)]
    return sorted(set(g))


def _trap(ws, f):
    return sum(0.5 * (f[i] + f[i + 1]) * (ws[i + 1] - ws[i]) for i in range(len(ws) - 1))


def _gradient(xs, f):
    """Central-difference slope of a nodal shape (end nodes one-sided); the FE slope when the mode carries it."""
    n = len(xs)
    return [(f[min(i + 1, n - 1)] - f[max(i - 1, 0)]) / (xs[min(i + 1, n - 1)] - xs[max(i - 1, 0)]) for i in range(n)]


def _wing_cases():
    """First-bending cases the pylon can see: full set, masts off; skin fully effective / 30 % effective."""
    cases = []
    for lbl, modes in (("full, skin HI", flutter.MODES_FULL_HI), ("full, skin LO", flutter.MODES_FULL_LO),
                       ("masts off, skin HI", flutter.MODES_NOMAST_HI), ("masts off, skin LO", flutter.MODES_NOMAST_LO)):
        m = modes[0][0]
        slope = m.get("slope") or _gradient(list(flutter26e.NODES), m["shape"])
        cases.append(dict(label=lbl, f=m["f"], gm=m["gm"], shape=m["shape"], slope=slope))
    return cases


def _interp(xs, fs, x):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return fs[i] * (1 - t) + fs[i + 1] * t
    return fs[-1]


def _gust_models(P):
    """Closed-loop state matrices with the gust columns, long (w_g) and lat (beta_g, p_g)."""
    fcs = _fcs()
    f26 = fcs.fcs26e
    M = P["M"]
    long_m = fcs.build_le(P, "long", fcs.LONG_ALL, None)
    lat_m = fcs.build_le(P, "lat", fcs.LAT_ALL, None)
    Al, Aa = f26.closed_matrix(long_m), f26.closed_matrix(lat_m)

    def col(n, vals):
        b = [0.0] * n
        for i, v in enumerate(vals):
            b[i] = v
        return b

    def unit(n, i):
        c = [0.0] * n
        c[i] = 1.0
        return c

    nl, na = len(Al), len(Aa)
    out = {}
    bl = col(nl, M["Bg"])
    out["w"] = f26.TF(Al, bl, unit(nl, 1))          # w   <- w_g
    out["q"] = f26.TF(Al, bl, unit(nl, 2))          # q   <- w_g
    bb, bp = col(na, M["Bb"]), col(na, M["Bp"])
    for tag, b in (("b", bb), ("pg", bp)):
        out["beta_" + tag] = f26.TF(Aa, b, unit(na, 0))
        out["p_" + tag] = f26.TF(Aa, b, unit(na, 1))
        out["r_" + tag] = f26.TF(Aa, b, unit(na, 2))
    return out


def wing_modal_response(case, ws, V, rho, cla):
    """xi(jw)/w_g for the symmetric first bending mode (tip displacement coordinate, per semi-span),
    quasi-steady strip gust and aerodynamic damping; structural damping fcs's ZETA_STRUCT."""
    ys = list(flutter26e.NODES)
    q = 0.5 * rho * V * V
    ch = [flutter26e.chord(y) for y in ys]
    I1 = _trap(ys, [c * p for c, p in zip(ch, case["shape"])])
    I2 = _trap(ys, [c * p * p for c, p in zip(ch, case["shape"])])
    wn = 2 * math.pi * case["f"]
    gm = case["gm"]
    zeta_s = _fcs().fcs26e.ZETA_STRUCT
    c_a = q * cla / V * I2                                # N s/m, aerodynamic damping of the mode
    Qg = q * cla / V * I1                                 # N per (m/s of gust)
    H = []
    for w in ws:
        den = gm * (wn * wn - w * w) + 1j * w * (2 * zeta_s * gm * wn + c_a)
        H.append(Qg / den)
    zeta_a = c_a / (2 * gm * wn)
    return H, dict(zeta_aero=zeta_a, zeta_total=zeta_s + zeta_a, I1=I1, I2=I2, Qg=Qg, gm=gm)


def _rms(ws, Hs, S):
    return math.sqrt(_trap(ws, [abs(h) ** 2 * s for h, s in zip(Hs, S)]))


def _rms_band(ws, Hs, S, band=None):
    """RMS of |H|^2 S over the whole grid, or over band = (w_lo, w_hi) rad/s only."""
    if band is None:
        return _rms(ws, Hs, S)
    idx = [i for i, w in enumerate(ws) if band[0] <= w <= band[1]]
    sub = ws[idx[0]:idx[-1] + 1]
    return _rms(sub, Hs[idx[0]:idx[-1] + 1], S[idx[0]:idx[-1] + 1])


def _combine(ws, terms, band=None):
    """Root-sum-square of independent inputs: terms is a list of (H list, PSD list)."""
    return math.sqrt(sum(_rms_band(ws, H, S, band) ** 2 for H, S in terms))


def wing_band():
    """rad/s: the band-limited window of the wing line, the dense grid's span: the wing band +/- WING_BAND_FRAC."""
    return (2 * math.pi * F_WING_LO * (1 - WING_BAND_FRAC), 2 * math.pi * F_WING_HI * (1 + WING_BAND_FRAC))


def turbulence_unit_sigma(P, d=None):
    """RMS per 1 m/s of sigma at the plant P, for the pad. Returns a dict of channel -> dict(total, wing) in SI
    (rad/s, rad/s^2, m/s^2) under each spectrum: no suffix = Dryden (MIL-F-8785C form, the parent's L = 1,750 ft),
    '_dh' = Dryden per MIL-HDBK-1797 (L_w = 875 ft), '_dx' = the 8785C Dryden form at 875 ft (mixed, not specified),
    '_vk' = von Karman (MIL-F-8785C form, L = 2,500 ft; the GOVERNING spectrum, GUST_GOVERNING), '_vk_sears' = the
    wing line under von Karman with the Liepmann-Sears factor on the gust force; '_band' = the same restricted to
    the wing-line window (wing_band); plus the wing line's bookkeeping."""
    d = _dyn26e() if d is None else d
    M = P["M"]
    V, rho, cla = P["V"], P["rho"], M["dl"]["CL_a"]
    arms = pad_arms()
    wcases = _wing_cases()
    ws = _grid([2 * math.pi * c["f"] for c in wcases])
    band = wing_band()
    tfs = _gust_models(P)
    jw = [1j * w for w in ws]
    spectra = {
        "": dict(w=[d.dryden_w(w, V, 1.0) for w in ws], p=[d.dryden_p(w, V, 1.0) for w in ws]),
        # von Karman: w and v the MIL-F-8785C von Karman form at L = 2,500 ft; p_g the MIL-F-8785C rolling-gust form
        # (the same expression under both models) at L_w = 2,500 ft
        "_vk": dict(w=[von_karman_w(w, V, 1.0) for w in ws], p=[d.dryden_p(w, V, 1.0, L_VON_KARMAN) for w in ws]),
        # the other Dryden conventions (DRYDEN_CONVENTIONS): w_g per form, p_g the parent's
        "_dh": dict(w=[dryden_w_hdbk1797(w, V) for w in ws], p=[d.dryden_p(w, V, 1.0) for w in ws]),
        "_dx": dict(w=[dryden_w_misread(w, V) for w in ws], p=[d.dryden_p(w, V, 1.0) for w in ws]),
    }
    for sp in spectra.values():
        sp["b"] = [s / (V * V) for s in sp["w"]]
    ev = {k: [tf.jw(w) for w in ws] for k, tf in tfs.items()}
    # rigid body, long: w_g -> q, qdot, a_z(cg)
    q_ = ev["q"]
    qd = [j * h for j, h in zip(jw, q_)]
    az_cg = [j * hw - V * hq for j, hw, hq in zip(jw, ev["w"], q_)]
    # rigid body, lat (two independent inputs): rates, accelerations
    lat = {}
    for tag in ("b", "pg"):
        p_, r_, be = ev["p_" + tag], ev["r_" + tag], ev["beta_" + tag]
        lat[tag] = dict(p=p_, r=r_, pd=[j * h for j, h in zip(jw, p_)], rd=[j * h for j, h in zip(jw, r_)],
                        ay=[V * (j * b + r) for j, b, r in zip(jw, be, r_)])
    lat_S = {"b": "b", "pg": "p"}          # the lateral input -> its spectrum key
    x, y, z = arms["x"], arms["y"], arms["z"]
    az_long = [a - x * h for a, h in zip(az_cg, qd)]                           # a_z = a_cg + pd*y - qd*x
    ax_long = [z * h for h in qd]
    best = None
    for case in wcases:
        H_xi, info = wing_modal_response(case, ws, V, rho, cla)
        phi_p = _interp(flutter26e.NODES, case["shape"], Y_PYLON)
        slp_p = _interp(flutter26e.NODES, case["slope"], Y_PYLON)
        # flex at the pad: displacement up phi*xi, roll rotation -slope*xi (right wing, up = roll left)
        az_fx = [-phi_p * (j * j) * h for j, h in zip(jw, H_xi)]          # z down
        p_fx = [-slp_p * j * h for j, h in zip(jw, H_xi)]
        pd_fx = [-slp_p * j * j * h for j, h in zip(jw, H_xi)]
        az_pad_long = [a + f for a, f in zip(az_long, az_fx)]
        ay = {t: [a + x * h - z * k for a, h, k in zip(lat[t]["ay"], lat[t]["rd"], lat[t]["pd"])] for t in lat}

        def terms(sp):
            """channel -> (total terms, wing terms): each term an independent input (H, PSD)."""
            Sw = sp["w"]
            L_ = {t: sp[lat_S[t]] for t in lat}
            return {
                "q": ([(q_, Sw)], []), "qd": ([(qd, Sw)], []),
                "p": ([(lat[t]["p"], L_[t]) for t in lat] + [(p_fx, Sw)], [(p_fx, Sw)]),
                "pd": ([(lat[t]["pd"], L_[t]) for t in lat] + [(pd_fx, Sw)], [(pd_fx, Sw)]),
                "r": ([(lat[t]["r"], L_[t]) for t in lat], []), "rd": ([(lat[t]["rd"], L_[t]) for t in lat], []),
                "az": ([(az_pad_long, Sw)] + [([y * h for h in lat[t]["pd"]], L_[t]) for t in lat], [(az_fx, Sw)]),
                "ay": ([(ay[t], L_[t]) for t in lat], []),
                "ax": ([(ax_long, Sw)] + [([-y * h for h in lat[t]["rd"]], L_[t]) for t in lat], []),
                "n_cg": ([([a / G0 for a in az_cg], Sw)], []),
            }
        res = {}
        for tag, sp in spectra.items():
            for key, (tot, wing) in terms(sp).items():
                r = res.setdefault(key, {})
                r["total" + tag] = _combine(ws, tot)
                r["wing" + tag] = _combine(ws, wing) if wing else 0.0
                r["total" + tag + "_band"] = _combine(ws, tot, band)
                r["wing" + tag + "_band"] = _combine(ws, wing, band) if wing else 0.0
        # the wing line under von Karman with the Sears attenuation of the gust lift
        ys_ = list(flutter26e.NODES)
        c_eff = _trap(ys_, [flutter26e.chord(y_) * p for y_, p in zip(ys_, case["shape"])]) / _trap(ys_, list(case["shape"]))
        b_semi = c_eff / 2
        Svk_s = [s * sears_sq(w * b_semi / V) for w, s in zip(ws, spectra["_vk"]["w"])]
        for key, Hs in (("az", az_fx), ("p", p_fx), ("pd", pd_fx)):
            res[key]["wing_vk_sears"] = _rms(ws, Hs, Svk_s)
            res[key]["wing_vk_sears_band"] = _rms_band(ws, Hs, Svk_s, band)
        k_mode = 2 * math.pi * case["f"] * b_semi / V
        res["_case"] = dict(label=case["label"], f=case["f"], phi_p=phi_p, slope_p=slp_p, c_eff=c_eff, k_red=k_mode,
                            sears=math.sqrt(sears_sq(k_mode)), Lw_V=d.L_DRYDEN * 2 * math.pi * case["f"] / V,
                            Lvk_V=L_VON_KARMAN * 2 * math.pi * case["f"] / V,
                            psd_vk_over_dryden=von_karman_w(2 * math.pi * case["f"], V, 1.0) / d.dryden_w(2 * math.pi * case["f"], V, 1.0),
                            psd_vk_sameL=von_karman_w(2 * math.pi * case["f"], V, 1.0, d.L_DRYDEN) / d.dryden_w(2 * math.pi * case["f"], V, 1.0),
                            psd_dryden_over_vk={tg: dryden_w_of(tg)(2 * math.pi * case["f"], V) / von_karman_w(2 * math.pi * case["f"], V, 1.0)
                                                for tg, _l in DRYDEN_CONVENTIONS},
                            **info)
        g = GUST_TAG
        score = res["az"]["total" + g] + 10 * res["p"]["total" + g]          # the case that governs under the governing spectrum
        if best is None or score > best[0]:
            best = (score, res)
    res = best[1]
    res["_V"] = V
    res["_arms"] = arms
    res["_band"] = band
    res["_rigid_pgb"] = dict(p_beta=_rms(ws, lat["b"]["p"], spectra[GUST_TAG]["b"]), p_pg=_rms(ws, lat["pg"]["p"], spectra[GUST_TAG]["p"]))
    return res


def turbulence_at_pad(refresh=False):
    """Per-unit-sigma pad response at the two turbulence points (design cruise, 1.2 Vs at the station),
    the EW fit's reference plant. Cached; ~tens of seconds."""
    if "turb" in _CACHE and not refresh:
        return _CACHE["turb"]
    fcs = _fcs()
    sel = {}
    for ci, P in enumerate(fcs.PLANTS):
        if P["fit"] == 0 and P["pt"] in (0, 1) and not isinstance(P["pt"], tuple):
            sel[P["pt"]] = P
    out = {"design cruise": turbulence_unit_sigma(sel[0]), "1.2 Vs, station": turbulence_unit_sigma(sel[1])}
    _CACHE["turb"] = out
    return out


# ═══════════════════════════════════════════════════ 8. THE BASE-MOTION SPECIFICATION
SPEC_CHANNELS = (
    ("p", "roll rate at the pad, deg/s RMS", 1 / DEG), ("q", "pitch rate at the pad, deg/s RMS", 1 / DEG),
    ("r", "yaw rate at the pad, deg/s RMS", 1 / DEG),
    ("pd", "roll acceleration at the pad, rad/s^2 RMS", 1.0), ("qd", "pitch acceleration at the pad, rad/s^2 RMS", 1.0),
    ("rd", "yaw acceleration at the pad, rad/s^2 RMS", 1.0),
    ("ax", "longitudinal acceleration at the pad, m/s^2 RMS", 1.0), ("ay", "lateral acceleration at the pad, m/s^2 RMS", 1.0),
    ("az", "vertical acceleration at the pad, m/s^2 RMS", 1.0),
)


def base_motion_spec():
    """The integrator's table: one row per (channel, severity), the worse of the two turbulence points,
    plus the wing line and the base-mode figures. List of dicts."""
    turb = turbulence_at_pad()
    sg, sl = sigmas(), sigmas_low_alt()
    g = GUST_TAG
    rows = []
    for key, label, k in SPEC_CHANNELS:
        for sev in SEVERITIES:
            def per(col):
                return {pt: t[key][col] * sg[sev] * k for pt, t in turb.items()}
            vals, vdr = per("total" + g), per("total")
            gov = max(vals, key=vals.get)
            gov_dr = max(vdr, key=vdr.get)
            vdh, bdh, bdx = per("total_dh"), per("total_dh_band"), per("total_dx_band")
            rows.append(dict(channel=key, label=label, severity=sev, sigma_w=sg[sev], rms=vals[gov], at=gov,
                             governing=GUST_GOVERNING, rms_vk=per("total_vk")[gov], rms_dryden=vdr[gov_dr], at_dryden=gov_dr,
                             wing_part=per("wing" + g)[gov], wing_vk=per("wing_vk")[gov], wing_dryden=per("wing")[gov_dr],
                             band_vk=per("total_vk_band")[gov], band_dryden=per("total_band")[gov_dr], by_point=vals,
                             sigma_low_alt=sl[sev], rms_low_alt=vals[gov] * sl[sev] / sg[sev],
                             rms_dryden_hdbk=max(vdh.values()), band_dryden_hdbk=max(bdh.values()),
                             band_dryden_mixed=max(bdx.values())))
    return rows


def wing_line():
    """The narrowband line the wing puts on the pad: frequency band, and its vertical acceleration and roll rate
    RMS per severity at the governing point, three ways: von Karman quasi-steady (GOVERNING, the design basis),
    Dryden quasi-steady (the parent's convention), von Karman with the Sears factor (the lower bracket); plus the
    band-limited RMS at the pad (every input, the wing-line window only) under the two spectra."""
    turb = turbulence_at_pad()
    sg = sigmas()
    gov = max(turb, key=lambda p: turb[p]["az"]["wing" + GUST_TAG])
    c = turb[gov]["_case"]
    t = turb[gov]

    def per(key, tag, k=1.0):
        return {s: t[key][tag] * sg[s] * k for s in SEVERITIES}

    out = dict(f_lo=F_WING_LO, f_hi=F_WING_HI, point=gov, case=c["label"], f_case=c["f"], zeta=c["zeta_total"],
               k_red=c["k_red"], sears=c["sears"], c_eff=c["c_eff"], Lw_V=c["Lw_V"], Lvk_V=c["Lvk_V"],
               psd_ratio=c["psd_vk_over_dryden"], psd_ratio_sameL=c["psd_vk_sameL"], governing=GUST_GOVERNING,
               band_hz=tuple(w / (2 * math.pi) for w in t["_band"]),
               az=per("az", "wing"), p=per("p", "wing", 1 / DEG),
               az_vk=per("az", "wing_vk"), p_vk=per("p", "wing_vk", 1 / DEG),
               az_vk_sears=per("az", "wing_vk_sears"), p_vk_sears=per("p", "wing_vk_sears", 1 / DEG))
    for key, k in (("az", 1.0), ("p", 1 / DEG)):
        out[key + "_band"] = per(key, "total_band", k)
        out[key + "_vk_band"] = per(key, "total_vk_band", k)
    out["band_ratio"] = {key: t[key]["total_vk_band"] / t[key]["total_band"] for key in ("az", "p")}
    for tg, _l in DRYDEN_CONVENTIONS[1:]:
        out["az" + tg], out["p" + tg] = per("az", "wing" + tg), per("p", "wing" + tg, 1 / DEG)
        for key, k in (("az", 1.0), ("p", 1 / DEG)):
            out[key + tg + "_band"] = per(key, "total" + tg + "_band", k)
    # band-limited RMS (every input, the wing-line window) of each Dryden convention over the governing von Karman,
    # per severity: {tag: {channel: {severity: ratio}}}; linear in sigma, so the three levels agree
    out["dryden_over_vk_band"] = {tg: {key: {s: out[key + tg + "_band"][s] / out[key + "_vk_band"][s] for s in SEVERITIES}
                                       for key in ("az", "p")} for tg, _l in DRYDEN_CONVENTIONS}
    out["psd_dryden_over_vk"] = c["psd_dryden_over_vk"]
    out["az_gov"], out["p_gov"] = out["az" + GUST_TAG], out["p" + GUST_TAG]
    return out


def transmissibility(f, f_base):
    """Undamped base-to-pod amplitude ratio |1/(1 - r^2)|, r = f / f_base."""
    r = f / f_base
    return abs(1.0 / (1.0 - r * r))


# ═══════════════════════════════════════════════════ 9. THE BASELINE, THE ADOPTED BASE AND THE HANDOVER
BASELINE = first_mode_band(N_PLATE_0, N_PAD_0)
BASELINE_MEETS = BASELINE["floor"] >= F_TARGET
VARIANT_ROWS, VARIANT_BEST = variant_search()
ADOPT = (not BASELINE_MEETS) and VARIANT_BEST is not None
N_PLATE = VARIANT_BEST["n_plate"] if ADOPT else N_PLATE_0           # plies in the flown adapter plate
N_PAD = VARIANT_BEST["n_pad"] if ADOPT else N_PAD_0                 # plies in the flown wing pad
BASE_MODE = first_mode_band(N_PLATE, N_PAD)                         # the flown base
DM_ADOPTED = variant_mass(N_PLATE, N_PAD)                           # kg added over the baseline, both pylons
F_HANDOVER = BASE_MODE["floor"] / HANDOVER_RATIO                    # Hz: the gimbal loop's crossover ceiling
W_HANDOVER = 2 * math.pi * F_HANDOVER                               # rad/s


# ═══════════════════════════════════════════════════ 9a. THE WING PAD: SKIN CREDIT (UPSIDE) AND THE PLY BOND (R-STAB-LE-7)
# The adopted floor models the pad as the block-laid N_PAD laminate alone, all plies in one cure. Two questions
# around it, each answered with the same plate FE and the same pod-on-base chain, the pad's own D swapped in:
#  (1) the wing skin's faces over and under the pad (the parent's hardpoint replaces the core, the faces stay:
#      lam26e.mast_hardpoint) are NOT credited; the upside is computed here and left in hand;
#  (2) the pad is the parent's N_PAD_0-ply pad plus an (N_PAD - N_PAD_0)-ply stiffening doubler. Co-laid (one
#      cure, block order) is the adopted model; a secondary-bonded doubler is bracketed by zero shear transfer
#      (D = D_base + D_doubler, each about its own mid-plane: the lower bound) and full transfer (the two QI
#      units stacked with the bondline between them, which is the repeated-unit order, not the block order), with
#      a finite adhesive by the gamma method of mechanically jointed beams (EN 1995-1-1 Annex B form, continuous
#      bond: slip modulus G_a / t_a per unit area) between them.
SKIN_CAND = L.zone_of(Y_PYLON)["box"][0]         # (plies per face, core m): the parent's box skin at the pylon station
N_SKIN_FACE = SKIN_CAND[0]                       # twill plies at 45 per face (the parent's panel_stack)
G_BOND = 0.70e9          # Pa, adhesive shear modulus, toughened epoxy paste class, RTD, ASSUMED class figure
NU_BOND = 0.35           # ASSUMED
T_BOND = 0.20e-3         # m, controlled bondline, ASSUMED
RHO_BOND = 1200.0        # kg/m^3, ASSUMED (enters no stiffness)
G_BOND_SOFT = 0.1 * G_BOND   # Pa: a bondline at a tenth of that (hot/wet, poor cure or porosity), sensitivity only
_QI_ANGLES = [a for _l, a, _t in L.STACK_QI]


def block_stack(n_plies):
    """The block-laid n-ply pad: each angle of the QI unit repeated n / UNIT_QI times in a row (this module's laying rule)."""
    k = n_plies // UNIT_QI
    if k * UNIT_QI != n_plies or k < 1:
        raise ValueError(f"{n_plies} plies is not a whole number of QI units")
    return L.ply_stack(L.TW, [a for a in _QI_ANGLES for _ in range(k)])


def skin_face():
    return L.ply_stack(L.TW, [45] * N_SKIN_FACE)


def adhesive_lamina(G=G_BOND):
    lm = dict(L.CORE_LAMINA)
    lm.update(name="adhesive", E1=2 * G * (1 + NU_BOND), E2=2 * G * (1 + NU_BOND), G12=G, nu12=NU_BOND,
              rho=RHO_BOND, t=T_BOND)
    return lm


def _D(stack):
    return [list(r) for r in L.laminate(stack)["D"]]


def _madd(A, B, a=1.0, b=1.0):
    return [[a * x + b * y for x, y in zip(ra, rb)] for ra, rb in zip(A, B)]


def bond_gamma(n_base, n_dbl, G, ell=None):
    """Gamma method for a continuously bonded two-layer strip (per unit width, x direction): gamma = 1 / (1 + pi^2
    EA_dbl / (k ell^2)), k = G / T_BOND; returns (gamma, phi), phi the share of the full-transfer (Steiner) term that
    the bond carries. ell: the half-wave of the bending, SIDE_PAD / 2 (the rocking couple puts a full wave across the
    pad: the shorter half-wave, the lower gamma; conservative against SIDE_PAD)."""
    ell = SIDE_PAD / 2 if ell is None else ell
    l1, l2 = L.laminate(block_stack(n_dbl)), L.laminate(block_stack(n_base))
    EA1, EA2 = l1["A"][0][0], l2["A"][0][0]
    a = (l1["h"] + l2["h"]) / 2 + T_BOND
    g = 1.0 / (1.0 + math.pi ** 2 * EA1 / (G / T_BOND * ell ** 2))

    def steiner(gg):
        return gg * EA1 * EA2 * a * a / (gg * EA1 + EA2)
    return g, steiner(g) / steiner(1.0)


def pad_cases(n_pad=None):
    """The pad's D under each assumption (all per unit width, nominal E; e_scale applies on top). Keys:
    'co-laid' (adopted), 'skin credit' (co-laid pad + the skin faces, full composite action), and when the pad
    carries a doubler over the parent's N_PAD_0: 'bonded, full transfer', 'bonded, adhesive', 'bonded, soft
    adhesive', 'bonded, zero shear'. Each: dict(label, D, t, credited, note)."""
    n_pad = N_PAD if n_pad is None else n_pad
    out = {"co-laid": dict(label=f"co-laid, {n_pad} plies block order, one cure (ADOPTED)", D=D_matrix_of(n_pad),
                           t=t_of(n_pad), credited=True, note="the adopted floor")}
    st_skin = skin_face() + block_stack(n_pad) + skin_face()
    out["skin credit"] = dict(label=f"co-laid + wing skin faces ({N_SKIN_FACE} ply [45] each side)", D=_D(st_skin),
                              t=L.laminate(st_skin)["h"], credited=False, note="upside, not credited")
    n_dbl = n_pad - N_PAD_0
    if n_dbl >= UNIT_QI:
        full = block_stack(N_PAD_0) + [(adhesive_lamina(), 0.0, T_BOND)] + block_stack(n_dbl)
        D_full = _D(full)
        D_zero = _madd(_D(block_stack(N_PAD_0)), _D(block_stack(n_dbl)))
        t_b = L.laminate(full)["h"]
        out["bonded, full transfer"] = dict(label=f"bonded {N_PAD_0} + {n_dbl}, full shear transfer (bondline "
                                            f"{T_BOND * 1000:.2f} mm)", D=D_full, t=t_b, credited=False, note="upper bound of the bond")
        for key, G in (("bonded, adhesive", G_BOND), ("bonded, soft adhesive", G_BOND_SOFT)):
            g, phi = bond_gamma(N_PAD_0, n_dbl, G)
            out[key] = dict(label=f"bonded {N_PAD_0} + {n_dbl}, adhesive G {G / flutter26e.PA_PER_GPA:.2f} GPa / {T_BOND * 1000:.2f} mm "
                                  f"(gamma {g:.3f}, share {phi:.3f})", D=_madd(D_zero, _madd(D_full, D_zero, 1.0, -1.0), 1.0, phi),
                            t=t_b, credited=False, note="gamma method", gamma=g, phi=phi, G=G)
        out["bonded, zero shear"] = dict(label=f"bonded {N_PAD_0} + {n_dbl}, zero shear transfer (two plates)",
                                         D=D_zero, t=t_b, credited=False, note="lower bound of the bond")
    return out


PAD_CASES = pad_cases()
PAD_FLOORS = {k: first_mode_band(N_PLATE, N_PAD, pad=c) for k, c in PAD_CASES.items()}
F_ADOPT_FLOOR = KD_MARGIN * F_TARGET                                  # Hz, the adoption floor (FE floor >= this)
SKIN_CREDIT_GAIN = PAD_FLOORS["skin credit"]["floor"] / BASE_MODE["floor"] - 1.0   # fraction, not credited
F_FLOOR_SKIN_CREDIT = PAD_FLOORS["skin credit"]["floor"]             # Hz, the upside (not used by any verdict)
BOND_SPLIT = (N_PAD_0, N_PAD - N_PAD_0) if "bonded, zero shear" in PAD_CASES else None
F_FLOOR_BONDED_LB = PAD_FLOORS["bonded, zero shear"]["floor"] if BOND_SPLIT else BASE_MODE["floor"]   # Hz
BONDED_LB_MEETS_ADOPTION = F_FLOOR_BONDED_LB >= F_ADOPT_FLOOR
BONDED_LB_MEETS_LINE = F_FLOOR_BONDED_LB >= F_TARGET


# ═══════════════════════════════════════════════════ 9b. PROPELLER ORDERS AGAINST THE BASE MODE (lazy: needs `prop`)
PROP_ORDER_CLEAR = 0.20          # ASSUMED rule: the base mode keeps >= 20 % clear of every prop order at steady rpm
# Owner ruling 2026-10-06 on R-STAB-LE-6: 1P inside the guard at the cold (ISA-45) cruise and cold 1.2 Vs points is
# ignored for the design; the prototype builder tunes it on the prototype. The ruling covers only guard intrusions
# at the ruled points; an order inside the predicted band, or a guard intrusion elsewhere, stays OPEN.
PROP_GUARD_DEFERRED = "DEFERRED by owner to prototype tuning (2026-10-06)"
PROP_GUARD_RULED_POINTS = ("cruise, cold ISA-45", "1.2 Vs at the station, ISA-45")


def _prop():
    import fischer26ele_prop as p
    return p


def prop_operating_points():
    """Steady powered flight points of the 26E-LE from `prop` (label, kind, rpm). kind: 'cruise' | 'slow' |
    'climb' | 'launch' (the rail exit and static WOT are a transient on the catapult, listed, not steady)."""
    pr = _prop()
    pts = []

    def add(lbl, kind, p):
        if p is not None:
            pts.append((lbl, kind, p["rpm"]))
    for lbl, p in (("cruise 1,500 m ISA", pr.CRUISE), ("cruise + trim drag", pr.CRUISE_TRIM),
                   ("cruise, end-of-mission pack", pr.CRUISE_END), ("cruise, cold ISA-45", pr.CRUISE_COLD),
                   ("cruise, hot day", pr.CRUISE_HOT_STATION), ("cruise, hot-and-high 2,500 m", pr.CRUISE_HOT_HIGH),
                   ("cruise, mountain 2,500 m", pr.CRUISE_MTN), ("cruise, prop/loss band low", pr.CRUISE_LO),
                   ("cruise, prop/loss band high", pr.CRUISE_HI)):
        add(lbl, "cruise", p)
    for lbl, dT in (("1.2 Vs at the station, ISA", 0.0), ("1.2 Vs at the station, ISA-45", pr.DT_COLD)):
        rho = pr.atm(pr.STATION_ALT, dT)[0]
        add(lbl, "slow", pr.trim_point_le(pr.PROP, 1.2 * pr.pd26e.stall_speed(pr.MTOW, rho), pr.STATION_ALT, dT=dT))
    for tbl, tag in ((pr.CLIMB_PTS, "ISA"), (pr.CLIMB_HOT_HIGH, "ISA+35"), (pr.CLIMB_COLD, "ISA-45"), (pr.CLIMB_MTN, "ISA, mountain")):
        for h, p in tbl.items():
            add(f"climb WOT {h:,.0f} m {tag}", "climb", p)
    for lbl, p in (("rail exit, corner", pr.LAUNCH_CORNER), ("rail exit, design field", pr.LAUNCH_FIELD),
                   ("rail exit, sea level", pr.LAUNCH_SL), ("static WOT, sea level", pr.STATIC_SL)):
        add(lbl, "launch", p)
    return pts


def prop_order_status(po=None):
    """R-STAB-LE-6 status: 'OPEN: ...' | PROP_GUARD_DEFERRED | 'Predicted clear.'. Deferred only when no order sits in
    the predicted band and every steady guard intrusion is at a point the owner's ruling names."""
    po = prop_order_clearance() if po is None else po
    if po["any_in_band"]:
        return "OPEN: an operating order sits in the predicted band."
    if not po["any_in_guard"]:
        return "Predicted clear."
    hits = {p[0] for o in po["orders"] for p in o["steady_violations"]}
    if hits <= set(PROP_GUARD_RULED_POINTS):
        return PROP_GUARD_DEFERRED
    return "OPEN: an operating order sits inside the guard outside the owner's ruling."


def prop_order_is_open(po=None):
    """True when R-STAB-LE-6 is an open item (counted as not met); the deferred status is not open."""
    return prop_order_status(po).startswith("OPEN")


def _clear(fe, lo, hi):
    """Signed clearance of an excitation fe against a mode band [lo, hi]: distance to the nearer edge over that
    edge (positive outside, negative inside: depth into the band over the floor)."""
    if fe < lo:
        return (lo - fe) / lo
    if fe > hi:
        return (fe - hi) / hi
    return -min(fe - lo, hi - fe) / lo


def prop_order_clearance(band=None):
    """1P, 2P and blade pass of the prop over the steady flight rpm envelope against the pod-on-base mode band
    [floor, ceiling] of the flown base (isolator-free: the pod hard-mounted on the pylon, as modelled here).
    Returns dict: blades, rpm envelope, base band, the guard band (PROP_ORDER_CLEAR), per order the frequency
    band, the rpm ranges that put the order inside the mode band and inside the guard band, the margin
    (order frequency / floor - 1) at both ends of the envelope, and the per-point table."""
    if "prop_orders" in _CACHE and band is None:
        return _CACHE["prop_orders"]
    pr = _prop()
    B = pr.PROP.B
    b = BASE_MODE if band is None else band
    lo, hi = b["floor"], b["ceiling"]
    g_lo, g_hi = lo * (1 - PROP_ORDER_CLEAR), hi * (1 + PROP_ORDER_CLEAR)
    pts = prop_operating_points()
    steady = [p for p in pts if p[1] != "launch"]
    r_min, r_max = min(p[2] for p in steady), max(p[2] for p in steady)
    orders = []
    for k, name in ((1, "1P"), (2, "2P"), (B, f"{B}P (blade pass)")):
        f_lo, f_hi = k * r_min / 60, k * r_max / 60

        def rng(a, c):
            r1, r2 = max(r_min, 60 * a / k), min(r_max, 60 * c / k)
            return (r1, r2) if r1 <= r2 else None
        per = [(lbl, kind, rpm, k * rpm / 60, _clear(k * rpm / 60, lo, hi)) for lbl, kind, rpm in pts]
        orders.append(dict(order=k, name=name, f_lo=f_lo, f_hi=f_hi, in_band=rng(lo, hi), in_guard=rng(g_lo, g_hi),
                           margin_lo=f_lo / lo - 1, margin_hi=f_hi / lo - 1,
                           worst=min(_clear(k * r / 60, lo, hi) for r in (r_min, r_max, 60 * lo / k, 60 * hi / k, 30 * (lo + hi) / k)
                                     if r_min <= r <= r_max),
                           points=per, steady_violations=[p for p in per if p[1] != "launch" and p[4] < PROP_ORDER_CLEAR]))
    out = dict(blades=B, prop=pr.PROP.name, rpm_min=r_min, rpm_max=r_max, floor=lo, ceiling=hi, guard=(g_lo, g_hi),
               orders=orders, points=pts, any_in_band=any(o["in_band"] for o in orders),
               any_in_guard=any(o["in_guard"] for o in orders),
               rpm_cruise=pr.RPM_CRUISE_LE, rpm_cruise_band=(0.95 * pr.RPM_CRUISE_LE, 1.05 * pr.RPM_CRUISE_LE))
    if band is None:
        _CACHE["prop_orders"] = out
    return out


# ═══════════════════════════════════════════════════ 10. DELTA, REQUIREMENTS, ASSUMPTIONS (lazy where they need turbulence)
def _delta_rows():
    b, f = BASELINE, BASE_MODE
    return [
        ("pod-on-base first mode, floor, Hz", b["floor"], f["floor"], "adapter plate plies" if ADOPT else "no change"),
        ("pod-on-base first mode, nominal, Hz", b["nominal"], f["nominal"], ""),
        ("pod-on-base first mode, ceiling, Hz", b["ceiling"], f["ceiling"], "pad edge condition and E +10 %"),
        ("floor / wing band top (rule: >= %.1f)" % SEPARATION, b["floor"] / F_WING_HI, f["floor"] / F_WING_HI, "the separation rule"),
        ("pod / pad motion at the wing band top (T)", transmissibility(F_WING_HI, b["floor"]),
         transmissibility(F_WING_HI, f["floor"]), "1 / |1 - r^2|, undamped"),
        ("gimbal loop crossover ceiling, Hz", b["floor"] / HANDOVER_RATIO, F_HANDOVER, "f_base / %.0f" % HANDOVER_RATIO),
        ("adapter plate plies, per pylon", float(N_PLATE_0), float(N_PLATE), "lam.N_ADAPTER is the baseline"),
        ("wing pad plies, per pylon", float(N_PAD_0), float(N_PAD), "lam MAST_HP is the baseline"),
        ("added laminate mass, both pylons, kg", 0.0, DM_ADOPTED, "to `mass` as a new row"),
    ]


def _requirements():
    t = turbulence_at_pad()
    sg, sl = sigmas(), sigmas_low_alt()
    wl = wing_line()
    po = prop_order_clearance()
    az_g = t[max(t, key=lambda p: t[p]["az"]["total" + GUST_TAG])]["az"]["total" + GUST_TAG]

    def _rr(r):
        return "none" if r is None else f"{r[0]:,.0f}-{r[1]:,.0f} rpm"
    ords = "; ".join(f"{o['name']} {o['f_lo']:.1f}-{o['f_hi']:.1f} Hz (in the mode band: {_rr(o['in_band'])}; inside the "
                     f"{PROP_ORDER_CLEAR:.0%} guard: {_rr(o['in_guard'])})" for o in po["orders"])
    return [
        ("R-STAB-LE-1", f"Ground vibration test of the airframe with both pods on, at the stowed, working and nadir "
                        f"elevations: the pod-on-base first mode in {BASE_MODE['floor']:.1f}-{BASE_MODE['ceiling']:.1f} Hz at "
                        f"the governing pose ({BASE_MODE['gov_pose']:.0f} deg) and, whatever the number, >= {SEPARATION:.1f} x "
                        f"the measured top of the wing's first-bending band (predicted {F_WING_LO:.2f}-{F_WING_HI:.2f} Hz, "
                        f"floor target {F_TARGET:.1f} Hz); below that the gimbal base shall not fly."),
        ("R-STAB-LE-2", f"Rocking stiffness of the built base (plate, bolts, pad) measured at the pylon pad with the pod "
                        f"mass simulated: >= {base_stiffness(N_PLATE, N_PAD, ('ss', 'ss'), 1 - E_SCATTER)['k_rot']:.0f} N m/rad "
                        f"(predicted floor from the plate FE: pad simply supported, E -{E_SCATTER:.0%}, plate x {SHEAR_KD:g} for "
                        f"transverse shear, no preload or contact credit); the {N_PLATE}-ply plate / {N_PAD}-ply pad coupons pass the "
                        f"laminate bending modulus within {E_SCATTER:.0%} of the model's."),
        ("R-STAB-LE-3", f"Flight record of the pad's three rates and three accelerations in measured turbulence (sigma_w from the "
                        f"airspeed and vertical-accel record): RMS within a factor of 2 of BASE_MOTION_SPEC ({GUST_GOVERNING}, L = 2,500 ft) scaled to the measured "
                        f"sigma (the table is linear in sigma; at the MIL-F-8785C Fig. 7 moderate sigma {sg['moderate']:.2f} m/s at "
                        f"{H_DESIGN_AGL_M:,.0f} m AGL: vertical {az_g * sg['moderate']:.2f} m/s^2 RMS at the pad; at the parent's "
                        f"low-altitude {sl['moderate']:.2f} m/s: {az_g * sl['moderate']:.2f}); outside that, the table is re-issued "
                        f"from the measurement, and the measured sigma against the Fig. 7 value is reported."),
        ("R-STAB-LE-4", f"The gimbal loop's crossover at or below {F_HANDOVER:.2f} Hz ({W_HANDOVER:.1f} rad/s) = f_base floor / "
                        f"{HANDOVER_RATIO:.0f}, and its structural notch placed on the measured pod-on-base mode; the loop "
                        f"and its budget are the integrator's (D7) and this figure is the airframe's only claim on them."),
        ("R-STAB-LE-5", f"No gimbal servo or controller resonance in the wing's line {wl['f_lo']:.1f}-{wl['f_hi']:.1f} Hz, where the "
                        f"pad sees, in moderate turbulence (Fig. 7 sigma {sg['moderate']:.2f} m/s), {wl['az_vk']['moderate']:.2f} m/s^2 "
                        f"RMS vertical and {wl['p_vk']['moderate']:.2f} deg/s roll rate on the DESIGN BASIS (von Karman, L = 2,500 ft, "
                        f"quasi-steady lift, no Sears credit); {wl['az']['moderate']:.2f} m/s^2 and {wl['p']['moderate']:.2f} deg/s on "
                        f"the parent's Dryden convention (not the basis); "
                        f"{wl['az_vk_sears']['moderate']:.2f} m/s^2 and {wl['p_vk_sears']['moderate']:.2f} deg/s with the Sears "
                        f"factor {wl['sears']:.2f} at k {wl['k_red']:.2f} (damping {wl['zeta']:.2f} of critical, aerodynamic share "
                        f"included)."),
        ("R-STAB-LE-6", f"The pod-on-base first mode measured in the GVT (R-STAB-LE-1) shall keep at least {PROP_ORDER_CLEAR:.0%} "
                        f"clear of the propeller's 1P, 2P and blade-pass (propeller {po['prop']}, {po['blades']} blades) at every steady "
                        f"rpm of the flight envelope ({po['rpm_min']:,.0f}-{po['rpm_max']:,.0f} rpm; cruise {po['rpm_cruise']:,.0f} "
                        f"+/- 5 % per R-PROP-LE-3), or the dwell through any crossing is limited (no steady rpm inside the band) and "
                        f"the integrator isolates the gimbal. Predicted mode band {po['floor']:.1f}-{po['ceiling']:.1f} Hz, guard "
                        f"{po['guard'][0]:.1f}-{po['guard'][1]:.1f} Hz: {ords} (clearances computed, kept as "
                        f"information). Status: {prop_order_status(po)}"),
        ("R-STAB-LE-7", _bond_requirement()),
    ]


def _bond_requirement():
    """R-STAB-LE-7 text: the pad's ply bond is a manufacturing call, with the floor each call buys."""
    if BOND_SPLIT is None:
        return (f"The wing pad's {N_PAD} plies shall be laid in one cure with the block order of the ply table "
                f"(co-laid); the adopted floor {BASE_MODE['floor']:.2f} Hz assumes it.")
    fl = PAD_FLOORS
    lb = fl["bonded, zero shear"]["floor"]
    verdict = ("which BREAKS the adoption floor and the separation line" if not BONDED_LB_MEETS_LINE else
               ("which BREAKS the adoption floor" if not BONDED_LB_MEETS_ADOPTION else "which still clears the adoption floor"))
    return (f"The wing pad's {N_PAD} plies (the parent's {N_PAD_0}-ply pad plus the {BOND_SPLIT[1]}-ply stiffening plies) shall be "
            f"CO-LAID: one laminate, one cure, in the block order of the ply table; this is what the adopted floor "
            f"{BASE_MODE['floor']:.2f} Hz assumes (adoption floor {F_ADOPT_FLOOR:.2f} Hz = {KD_MARGIN:.2f} x {F_TARGET:.2f} Hz). "
            f"A secondary-bonded doubler is not accepted on the drawing: with zero shear transfer through the bondline "
            f"the floor is {lb:.2f} Hz ({lb / BASE_MODE['floor'] - 1:+.0%}), {verdict}; with full transfer "
            f"{fl['bonded, full transfer']['floor']:.2f} Hz and with the ASSUMED {G_BOND / flutter26e.PA_PER_GPA:.2f} GPa / {T_BOND * 1000:.2f} mm "
            f"bondline {fl['bonded, adhesive']['floor']:.2f} Hz (gamma {PAD_CASES['bonded, adhesive']['gamma']:.2f}), but the "
            f"bond's shear transfer is not inspectable after cure. Manufacturing (mfg) and the handover shall state "
            f"'co-laid, one cure' on the pad's ply table; any change to a bonded doubler is a concession that re-opens "
            f"R-STAB-LE-1 and R-STAB-LE-2 with the bond's lap-shear stiffness measured on coupons (G_a / t_a >= "
            f"{G_BOND / T_BOND / 1e12:.1f} x 10^12 N/m^3) and the pad's rocking stiffness measured on the article.")



def _lazy_names():
    return ("TURB", "BASE_MOTION_SPEC", "WING_LINE", "REQUIREMENTS", "DELTA_ROWS")


def __getattr__(name):
    """PEP 562: the turbulence products need `fcs` (minutes to import) and are computed on first access."""
    if name == "TURB":
        return turbulence_at_pad()
    if name == "BASE_MOTION_SPEC":
        if "spec" not in _CACHE:
            _CACHE["spec"] = base_motion_spec()
        return _CACHE["spec"]
    if name == "WING_LINE":
        if "wl" not in _CACHE:
            _CACHE["wl"] = wing_line()
        return _CACHE["wl"]
    if name == "REQUIREMENTS":
        if "req" not in _CACHE:
            _CACHE["req"] = _requirements()
        return _CACHE["req"]
    if name == "DELTA_ROWS":
        return _delta_rows()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


SPEC_CSV_HEADER = ("channel", "quantity", "severity", "sigma_w_m_s", "rms", "governing_spectrum", "rms_von_karman",
                   "rms_dryden", "of_which_wing_line", "governing_point", "rms_low_alt_sigma", "wing_line_von_karman",
                   "wing_line_dryden", "band_rms_von_karman", "band_rms_dryden", "rms_dryden_mil_hdbk_1797",
                   "band_rms_dryden_mil_hdbk_1797", "band_rms_dryden_mixed_875ft")
SPEC_CSV_NOTES = (
    ("note_rights", "Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved."),
    ("note_sigma", "sigma_w_m_s and rms: MIL-F-8785C Fig. 7 medium/high-altitude sigma (light 1e-2, moderate 1e-3, severe "
                   "1e-5 exceedance) at the design height; JSBSim FGWinds.cpp transcription confirmed against the primary "
                   "Fig. 7 p.49 by digitizing at 3,281 ft (7.0/10.0/22 ft/s +/-0.5/0.5/1); the severity-to-exceedance "
                   "mapping is MathWorks', not MIL-F-8785C's"),
    ("note_spectrum", "rms = rms_von_karman: the GOVERNING spectrum is von Karman (MIL-F-8785C form, L = 2,500 ft, "
                      "quasi-steady lift, no Sears credit; 14 CFR 25.341(b), FAA AC 25.341-1); rms_dryden is the parent's "
                      "Dryden (L = 1,750 ft) at its own governing point, kept for comparison, not the basis"),
    ("note_low_alt", "rms_low_alt_sigma: the governing rms at the parent's low-altitude 0.1 x W20 sigma (15/30/45 kt), "
                     "the low-altitude model (below about 2,000 ft AGL, MIL-F-8785C para 3.7.3.4 / 3.8.1); the table is linear "
                     "in sigma; the scale stays the medium/high-altitude one"),
    ("note_wing_line", "of_which_wing_line = wing_line_von_karman: the wing first-bending line, governing spectrum, quasi-steady "
                       "strip lift; wing_line_dryden: the same line under Dryden; wing-line terms combine with the rigid-body "
                       "terms in quadrature"),
    ("note_band", "band_rms_*: every input restricted to the wing-line window (the wing band +/- 25 %), the band-limited "
                  "RMS at the pad"),
    ("note_dryden_convention", "the Dryden columns depend on the Dryden convention, the governing von Karman does not "
                               "(identical in MIL-F-8785C and MIL-HDBK-1797): *_dryden = MIL-F-8785C/MathWorks form, "
                               "L_w = 1,750 ft (the parent's); *_dryden_mil_hdbk_1797 = the handbook form, L_w = 875 ft, "
                               "2 L_w prefactor, algebraically the same w spectrum; *_dryden_mixed_875ft = the 8785C form fed "
                               "875 ft, in neither document; each at its own governing point"),
    ("note_rms", "every value is a 1-sigma RMS per channel; the governing flight point differs by channel "
                 "(governing_point); accelerations are inertial, not specific force (an IMU adds -g phi lateral, "
                 "+g theta longitudinal); see the page's not-covered list"),
)


def spec_csv_rows():
    """The integrator's table as CSV rows (header first): the same numbers as BASE_MOTION_SPEC, plus the
    base-mode, pad-case, handover and note lines. All values are 1-sigma RMS at the pylon pad, SI/deg as the label says."""
    rows = [SPEC_CSV_HEADER]
    for r in base_motion_spec():
        rows.append((r["channel"], r["label"], r["severity"], f"{r['sigma_w']:.4f}", f"{r['rms']:.5g}", r["governing"],
                     f"{r['rms_vk']:.5g}", f"{r['rms_dryden']:.5g}", f"{r['wing_part']:.5g}", r["at"],
                     f"{r['rms_low_alt']:.5g}", f"{r['wing_vk']:.5g}", f"{r['wing_dryden']:.5g}",
                     f"{r['band_vk']:.5g}", f"{r['band_dryden']:.5g}", f"{r['rms_dryden_hdbk']:.5g}",
                     f"{r['band_dryden_hdbk']:.5g}", f"{r['band_dryden_mixed']:.5g}"))
    wl = wing_line()

    def line(ch, q, v):
        return (ch, q, "-", "-", v) + ("-",) * (len(SPEC_CSV_HEADER) - 5)
    rows.append(line("wing_line_f_lo", "wing first bending, band floor, Hz", f"{wl['f_lo']:.3f}"))
    rows.append(line("wing_line_f_hi", "wing first bending, band top, Hz", f"{wl['f_hi']:.3f}"))
    rows.append(line("base_mode_floor", "pod-on-base first mode, floor, Hz (pad co-laid, no skin credit)", f"{BASE_MODE['floor']:.3f}"))
    rows.append(line("base_mode_nominal", "pod-on-base first mode, nominal, Hz", f"{BASE_MODE['nominal']:.3f}"))
    rows.append(line("base_mode_ceiling", "pod-on-base first mode, ceiling, Hz", f"{BASE_MODE['ceiling']:.3f}"))
    rows.append(line("base_mode_floor_skin_credit", "floor with the wing skin faces credited, Hz (NOT credited, quantified)",
                     f"{F_FLOOR_SKIN_CREDIT:.3f}"))
    rows.append(line("base_mode_floor_bonded_zero_shear", "floor with the pad doubler secondary-bonded, zero shear transfer, "
                     "Hz (R-STAB-LE-7: co-laid required)", f"{F_FLOOR_BONDED_LB:.3f}"))
    rows.append(line("handover_crossover", "gimbal-loop crossover ceiling, Hz", f"{F_HANDOVER:.3f}"))
    for ch, q in SPEC_CSV_NOTES:
        rows.append((ch, q) + ("-",) * (len(SPEC_CSV_HEADER) - 2))
    return rows


def write_spec_csv(path):
    import csv
    with open(path, "w", newline="") as fh:
        csv.writer(fh).writerows(spec_csv_rows())
    return path


ASSUMPTIONS = [
    (f"the wing pad is a {SIDE_PAD * 1000:.1f} mm square plate (the parent's hardpoint side) of the pad laminate only, "
     f"loaded at the four bolts, between simply supported (floor) and clamped (ceiling) edges",
     "the true edge condition is between the two; the GVT (R-STAB-LE-1) and a pad rocking test (R-STAB-LE-2) decide"),
    (f"SKIN CREDIT: NOT CREDITED, QUANTIFIED. The parent's box skin at the pylon station ({N_SKIN_FACE} twill ply at 45 per "
     f"face over a {SKIN_CAND[1] * 1000:.0f} mm core; the pad replaces the core and the faces stay, lam26e.mast_hardpoint) "
     f"stacked over and under the {N_PAD}-ply pad in the same FE, full composite action, raises the pad D11 "
     f"{PAD_CASES['skin credit']['D'][0][0] / PAD_CASES['co-laid']['D'][0][0]:.2f}x and the floor from "
     f"{BASE_MODE['floor']:.3f} to {F_FLOOR_SKIN_CREDIT:.3f} Hz ({SKIN_CREDIT_GAIN:+.1%}; the QA's estimate on the 8/8 "
     f"pair was about +7 %). The adopted floor keeps no credit: the face-to-pad bond and the faces' edge "
     f"continuity at the pad boundary are not verified",
     "a margin in hand; the pad rocking test (R-STAB-LE-2) measures it"),
    (f"PLY BOND: the adopted floor assumes the pad CO-LAID (one laminate, one cure, block order), R-STAB-LE-7. Bonded "
     f"brackets on the same FE, the parent's {N_PAD_0}-ply pad plus a {N_PAD - N_PAD_0}-ply doubler: zero shear transfer "
     f"(D_base + D_doubler, own mid-planes) {F_FLOOR_BONDED_LB:.2f} Hz; full transfer (repeated-unit order, "
     f"{T_BOND * 1000:.2f} mm bondline) {PAD_FLOORS['bonded, full transfer']['floor']:.2f} Hz; adhesive by the gamma method "
     f"(slip modulus G_a / t_a, half-wave SIDE_PAD / 2) at G_a {G_BOND / flutter26e.PA_PER_GPA:.2f} GPa {PAD_FLOORS['bonded, adhesive']['floor']:.2f} Hz, "
     f"at {G_BOND_SOFT / flutter26e.PA_PER_GPA:.2f} GPa {PAD_FLOORS['bonded, soft adhesive']['floor']:.2f} Hz; adhesive class figures ASSUMED"
     if BOND_SPLIT else "PLY BOND: the pad has no doubler over the parent's; co-laid by construction",
     "co-laid on the ply table (R-STAB-LE-7); a bonded concession needs coupon lap-shear stiffness and the pad rocking test"),
    (f"the adapter plate is a {SIDE_PLATE * 1000:.0f} mm square with free outer edges, held rigid inside the spigot patch "
     f"(+/-{AC * 1000:.0f} mm), loaded at the four bolts on the {S_BOLT * 1000:.0f} mm square; bolts as axial springs of "
     f"{N_BOLT} x M5 stainless, the 16 mm x 1 mm 6061 spigot tube as the neck", "stated geometry from lam; a test of the stack replaces it"),
    (f"plate and pad by a Bogner-Fox-Schmit Kirchhoff plate FE (full D, quarter model on the bolt square's symmetry lines, "
     f"h {FE_H_PLATE * 1000:.1f} mm plate / {FE_H_PAD * 1000:.0f} mm pad), a lower-bound model: no bolt preload or clamp-up, no "
     f"plate-to-pad contact, point loads at the bolt centres; it omits transverse shear (about 5-9 % more compliance, not "
     f"conservative), taken as SHEAR_KD = {SHEAR_KD:g} on the plate's rocking stiffness", "a stiffness test of the stack (R-STAB-LE-2) replaces it"),
    (f"laminate plies added as scaled-thickness sub-laminates of the QI unit (D proportional to thickness^3): laid in BLOCKS, each angle of the "
     f"QI unit repeated n/{UNIT_QI} times in a row (the QI unit is the twill [0,45,45,0]; 8 plies: [0,0,45,45,45,45,0,0], 12 plies: [0,0,0,45,45,45,45,45,45,0,0,0]), not as repeated units, which carry about 0.85x of that D; "
     f"E scatter +/-{E_SCATTER:.0%} (the parent's)", "first-article coupons narrow it; the ply table of the adapter plate and the wing pad states the block order"),
    (f"adoption needs the FE floor (E -{E_SCATTER:.0%}, pad simply supported, lowest pose) to clear the separation line by the design "
     f"margin KD_MARGIN = {KD_MARGIN:.2f} in frequency, which covers the transverse shear beyond SHEAR_KD and the wing-box local "
     f"flexibility under the pad (not modelled)", "the GVT (R-STAB-LE-1) and the stiffness test (R-STAB-LE-2) replace it"),
    (f"separation rule SEPARATION = {SEPARATION:.1f} x the top of the wing's first-bending band (full set and masts off), "
     f"transmissibility {TRANSMISSIBILITY_RULE:.2f} at the band top", "an engineering rule, not a standard; the integrator may ask for more"),
    (f"handover ratio {HANDOVER_RATIO:.0f}: a gimbal loop crosses over at or below f_base / {HANDOVER_RATIO:.0f}",
     "the same kind of rule as the airframe's f_struct / 5; the integrator's notch design can move it"),
    ("gusts through the CLOSED loops of fcs at the EW fit's reference plant under both MIL-F-8785C forms, von Karman "
     "(L = 2,500 ft; w and v its form, p_g the rolling-gust form at L_w = 2,500 ft) and Dryden (the parent's L = 1,750 ft), "
     "gust penetration lag neglected; vertical gust through the wing's symmetric first bending mode by a quasi-steady "
     "strip (lift slope CL_alpha of the aircraft; gust coherent over the semi-span)",
     "the antisymmetric bending and the torsion modes are not driven here; a flight record (R-STAB-LE-3) replaces it"),
    ("DESIGN BASIS: von Karman, L = 2,500 ft, quasi-steady lift, no Sears credit (GUST_GOVERNING). The spec is a "
     "structural-dynamic environment with a wing line far above the integral-scale break, where von Karman's omega^-5/3 "
     "tail is the more correct and sits well above Dryden's omega^-2; the loads rules use von Karman alone (14 CFR "
     "25.341(b), FAA AC 25.341-1). Sears (Liepmann |S(k)|^2 = 1/(1 + 2 pi k), k on the mode-shape-weighted semi-chord) is "
     "not credited because the modal model keeps quasi-steady aerodynamic damping, which unsteady aerodynamics also "
     "lowers; it is the lower bracket, and Liepmann is an approximation (exact Sears is about 6% higher in |S| at this k). Dryden (the parent's flying-qualities convention) is kept as a column. "
     "PRIMARY: MIL-F-8785C para 3.7.1 p.45 and MIL-HDBK-1797 App. A 4.9.2 p.804[678] both require von Karman where "
     "feasible, for consistency with the structural analyses; the handbook p.818[692] puts von Karman's advantage at "
     "content a decade or more above the integral-scale break (the wing line is about 1,400 in L omega/V on the "
     "1,750 ft scale, 2,000 on the 2,500 ft one). The von "
     "Karman w spectrum is identical in both (1.339 L with L = 2,500 ft = 2.678 L_w with L_w = 1,250 ft); the Dryden "
     "column depends on the convention (DRYDEN_CONVENTIONS)",
     "a flight record of the pad at the wing line (R-STAB-LE-3, R-STAB-LE-5) replaces it"),
    ("independent lateral gust inputs (beta_g and p_g added in power, as the parent does), vertical gust independent of them",
     "the parent's convention; the correlation is small at the wing line"),
    ("lever arms from the CG to the pad in body axes (x forward, y right, z down) at the nominal CG; centripetal terms dropped",
     "second order at rates of tens of mrad/s"),
    (f"sigma: the MIL-F-8785C medium/high-altitude model applies at the design height ({H_DESIGN_AGL_M:,.0f} m = "
     f"{H_DESIGN_AGL_FT:,.0f} ft AGL, above its 2,000 ft floor), so the spec uses the Fig. 7 exceedance sigmas interpolated "
     f"linearly between 1,750 and 3,750 ft: light / moderate / severe (P 1e-2 / 1e-3 / 1e-5) "
     + " / ".join(f"{sigma_fig7(s):.3f}" for s in SEVERITIES) + " m/s. " + SIGMA_FIG7_SOURCE + ". The parent's 0.1 x W20 "
     "set (W20 15 / 30 / 45 kt, Fig. 9 p.52) is the low-altitude model (para 3.7.3.4 p.53; below about 2,000 ft AGL, "
     "para 3.8.1 p.60; Fig. 10/11 scale lengths for 10 < h < 1,000 ft) and is reported alongside (rms_low_alt_sigma); "
     "whether Fig. 7's altitude is MSL or AGL is not stated, and the design height is taken as AGL",
     "the flight record (R-STAB-LE-3); the table is linear in sigma"),
    ("the coverage of the base-motion spec is the NOT COVERED list (NOT_COVERED): what the integrator must add from other sources",
     "the integrator's environment specification"),
]

# ═══════════════════════════════════════════════════ 10b. WHAT THE BASE-MOTION SPEC DOES NOT COVER
ORBIT_BANK_DEG = sys26e.ORBIT_BANK_DEG     # deg, the station orbit's bank (sys, ASSUMED there; revision 5 took 30 deg here)
ORBIT_TURN_RATE = G0 * math.tan(math.radians(ORBIT_BANK_DEG)) / pd.V_CRUISE_DESIGN      # rad/s, level coordinated turn
ORBIT_R_BODY = ORBIT_TURN_RATE * math.cos(math.radians(ORBIT_BANK_DEG))                 # rad/s, body yaw rate
ORBIT_Q_BODY = ORBIT_TURN_RATE * math.sin(math.radians(ORBIT_BANK_DEG))                 # rad/s, body pitch rate
ORBIT_R_M = pd.V_CRUISE_DESIGN ** 2 / (G0 * math.tan(math.radians(ORBIT_BANK_DEG)))     # m, the orbit radius (== mass.pattern()['R'] at this speed)
T_TURN_S = math.pi * ORBIT_R_M / pd.V_CRUISE_DESIGN                                     # s, one 180 deg turn of the racetrack
N_ORBIT_AZ = 720                           # azimuth steps for the orbit's bank history in wind
ORBIT_RATE_WINDS = ops26e.W_TRANSIT        # m/s, the wind cases (the parent's transit table: 0, 5, 10)


def orbit_rates(w, V=pd.V_CRUISE_DESIGN, r=ORBIT_R_M):
    """The base motion a GROUND-FIXED orbit of radius r makes by itself in a steady wind w: at azimuth theta the
    ground speed is V + w cos(theta), the bank atan(gs^2 / (g r)), and the roll rate is the bank's rate of change
    along the ground track. Returns the bank's extremes (deg), the peak and time-RMS roll rate (deg/s) and the lap
    time (s). At w = 0 the bank is constant and the roll rate zero; the body yaw rate ORBIT_R_BODY is steady."""
    ph, dt = [], []
    for i in range(N_ORBIT_AZ):
        th = 2.0 * math.pi * (i + 0.5) / N_ORBIT_AZ
        gs = max(1e-6, V + w * math.cos(th))
        ph.append(math.atan(gs * gs / (G0 * r)))
        dt.append(r * (2.0 * math.pi / N_ORBIT_AZ) / gs)
    p = [(ph[(i + 1) % N_ORBIT_AZ] - ph[i]) / (0.5 * (dt[i] + dt[(i + 1) % N_ORBIT_AZ])) for i in range(N_ORBIT_AZ)]
    lap = sum(dt)
    return dict(w=w, bank_min=min(ph) / DEG, bank_max=max(ph) / DEG, p_peak=max(abs(x) for x in p) / DEG,
                p_rms=math.sqrt(sum(x * x * t for x, t in zip(p, dt)) / lap) / DEG, lap=lap)


ORBIT_RATE_ROWS = [orbit_rates(w) for w in ORBIT_RATE_WINDS]
# The planned hold is the RACETRACK (mass section 5b, wind section 1b, modes state 4): these rates occur only in the
# two turns per lap (constant bank, flown in the air mass, so no bank swing); the legs carry none of them.
NOT_COVERED = [
    "propeller 1P, 2P, blade pass and their harmonics (only the clearance of the base mode to them is checked, "
    "prop_order_clearance and R-STAB-LE-6; no forcing amplitude is computed)",
    "motor torque ripple, the motor electrical frequency and the ESC PWM; for a propeller aircraft the integrator "
    "takes a sine-on-random environment of the MIL-STD-810H Method 514.8 Annex D Category 13 (propeller aircraft) kind",
    "broadband aerodynamic excitation of the pod and the pylon wake",
    "the catapult launch pulse and the landing (parachute and airbag) shock: layer 2's design g, not this table",
    "discrete gusts (1-cosine steps) and the gust penetration lag along the span and fuselage",
    f"steady orbit and manoeuvre rates: a {ORBIT_BANK_DEG:.0f} deg bank orbit at {pd.V_CRUISE_DESIGN:.1f} m/s (radius {ORBIT_R_M:.0f} m) turns at "
    f"{ORBIT_TURN_RATE / DEG:.1f} deg/s ({ORBIT_R_BODY / DEG:.1f} deg/s body yaw, {ORBIT_Q_BODY / DEG:.1f} deg/s body pitch), "
    "a bias under the RMS table. Ground-fixed, in wind, its bank swings every lap (ORBIT_RATE_ROWS): " + "; ".join(
        f"{o['w']:.0f} m/s bank {o['bank_min']:.1f}-{o['bank_max']:.1f} deg, roll rate {o['p_peak']:.1f} deg/s peak / {o['p_rms']:.1f} RMS, lap {o['lap']:.0f} s"
        for o in ORBIT_RATE_ROWS)
    + f". On the planned RACETRACK hold these rates occur only in the two {T_TURN_S:.0f} s turns per lap; the legs are wings-level",
    "the gimbal's own reaction torque on the base when it slews",
    "the antisymmetric wing bending and the wing torsion modes (only the symmetric first bending is driven)",
    "the pitch and yaw rotary gusts q_g and r_g of MIL-F-8785C (the model applies w_g, beta_g and p_g only), and u_g "
    "(not applied)",
    "transport and ground-handling vibration",
    "accelerations are INERTIAL, not specific force: an IMU on the pad reads an extra -g phi on the lateral and +g theta "
    "on the longitudinal axis",
    "every number is a 1-sigma RMS per channel, at the flight point that governs that channel (governing_point differs "
    "by channel); the wing-line terms combine with the rest in quadrature",
]


# ═══════════════════════════════════════════════════ 11. REPORTS
W = pd.W


def _hr(ch="="):
    print(ch * W)


def say(text, indent=2):
    line = " " * indent
    for word in text.split():
        if len(line) + 1 + len(word) > W and line.strip():
            print(line)
            line = " " * indent + word
        else:
            line += ("" if not line.strip() else " ") + word
    if line.strip():
        print(line)


def chain_report():
    _hr()
    print("FISCHER 26E-LE — LAYER 3 `stab`: THE GIMBAL MOUNTING BASE, AIRFRAME SIDE")
    _hr()
    print()
    print("1. COMPLIANCE CHAIN OF ONE PYLON (rocking about the pad, N m/rad; pull-off, N/m)")
    say(f"Pod {M_POD:.3f} kg (masts {M_MASTS:.2f} kg on {MAST_L * 1000:.0f} mm), pylon drop {PYLON_DROP * 1000:.0f} mm, bolts {N_BOLT} x M5 on "
        f"{S_BOLT * 1000:.0f} mm, adapter plate {SIDE_PLATE * 1000:.0f} mm square (free edges, rigid spigot patch +/-{AC * 1000:.0f} mm), "
        f"wing pad {SIDE_PAD * 1000:.1f} mm square (pad laminate only). D11 of a {UNIT_QI}-ply QI unit {D_UNIT:.3f} N m, D66 "
        f"{D_MAT_UNIT[2][2]:.3f} N m. Plate and pad by the BFS plate FE; plate rocking x SHEAR_KD {SHEAR_KD:g}.")
    print(f"  {'laminate':<24}{'k_plate':>9}{'k_pad ss':>10}{'k_pad cl':>10}{'k_bolts':>10}{'k_rot ss':>10}{'k_z ss kN/m':>12}"
          f"{'strip/FE pl':>12}{'strip/FE pad':>13}")
    for lbl, npl, npd in (("baseline (%d / %d plies)" % (N_PLATE_0, N_PAD_0), N_PLATE_0, N_PAD_0),
                          ("flown (%d / %d plies)" % (N_PLATE, N_PAD), N_PLATE, N_PAD)):
        a = base_stiffness(npl, npd, ("ss", "ss"))
        c = base_stiffness(npl, npd, ("clamp", "clamp"))
        print(f"  {lbl:<24}{a['k_plate']:9.0f}{a['k_pad']:10.0f}{c['k_pad']:10.0f}{a['k_bolt']:10.3g}{a['k_rot']:10.0f}"
              f"{a['k_z'] / 1e3:12.1f}{a['strip_plate'] / fe_plate_rocking(npl):12.2f}{a['strip_pad'] / a['k_pad']:13.2f}")
    say("The plate and the pad are the compliance; the spigot neck and the bolts are stiff by comparison. 'strip/FE' is the old "
        "beam-strip model over the plate FE (plate: without SHEAR_KD; pad: simply supported, the strip at 90 mm span): the strips "
        "overstate the stiffness and are a cross-check only. The FE is validated against the square-plate centre-load "
        "coefficients and its mesh convergence is checked in the selfcheck.")


def modes_report():
    print()
    _hr()
    print("2. THE POD ON ITS BASE — FIRST MODE AGAINST THE WING")
    _hr()
    say(f"Wing first bending {F_WING_LO:.2f}-{F_WING_HI:.2f} Hz over the full set and masts off, both skin fits (flutter, read live). "
        f"Rule: base floor >= {SEPARATION:.1f} x {F_WING_HI:.2f} = {F_TARGET:.1f} Hz, so the pod sees at most "
        f"{TRANSMISSIBILITY_RULE:.2f}x the pad's motion at the band top.")
    print(f"  {'case':<22}{'pose':>6}{'floor Hz':>10}{'nominal':>10}{'ceiling':>10}{'floor/wing':>12}{'T at wing top':>15}")
    for lbl, band in (("baseline", BASELINE), ("flown", BASE_MODE)):
        for r in band["rows"]:
            print(f"  {lbl:<22}{r['pose']:6.0f}{r['lo']:10.2f}{r['nom']:10.2f}{r['hi']:10.2f}{r['lo'] / F_WING_HI:12.2f}"
                  f"{transmissibility(F_WING_HI, r['lo']):15.2f}")
    say(f"BASELINE ({N_PLATE_0}/{N_PAD_0} plies): floor {BASELINE['floor']:.1f} Hz at the {BASELINE['gov_pose']:.0f} deg pose = "
        f"{BASELINE['floor'] / F_WING_HI:.2f} x the wing band top -> rule {'MET' if BASELINE_MEETS else 'NOT MET'}.")
    say(f"FLOWN ({N_PLATE}/{N_PAD} plies): floor {BASE_MODE['floor']:.1f}, nominal {BASE_MODE['nominal']:.1f}, ceiling "
        f"{BASE_MODE['ceiling']:.1f} Hz = {BASE_MODE['floor'] / F_WING_HI:.2f} x -> rule "
        f"{'MET' if BASE_MODE['floor'] >= F_TARGET else 'NOT MET'}.")


def pad_report():
    print()
    _hr()
    print("2b. THE WING PAD: SKIN CREDIT (NOT CREDITED) AND THE PLY BOND (R-STAB-LE-7)")
    _hr()
    print(f"  {'pad case':<64}{'D11 N m':>9}{'t mm':>7}{'floor':>8}{'nominal':>9}{'ceiling':>9}{'vs adopted':>11}")
    for k, c in PAD_CASES.items():
        f = PAD_FLOORS[k]
        print(f"  {c['label'][:63]:<64}{c['D'][0][0]:9.3f}{c['t'] * 1000:7.3f}{f['floor']:8.2f}{f['nominal']:9.2f}{f['ceiling']:9.2f}"
              f"{f['floor'] / BASE_MODE['floor'] - 1:+11.1%}")
    say(f"Floors at {N_PLATE}/{N_PAD} plies (E -{E_SCATTER:.0%}, pad simply supported, lowest pose). Adoption floor "
        f"{F_ADOPT_FLOOR:.2f} Hz, line {F_TARGET:.2f} Hz. SKIN CREDIT, not credited, quantified: {SKIN_CREDIT_GAIN:+.1%} "
        f"({F_FLOOR_SKIN_CREDIT:.2f} Hz). PLY BOND: the adopted floor assumes co-laid; the bonded zero-shear lower bound is "
        f"{F_FLOOR_BONDED_LB:.2f} Hz, "
        + ("below the adoption floor AND the separation line: co-laid is a manufacturing requirement (R-STAB-LE-7)."
           if not BONDED_LB_MEETS_LINE else ("below the adoption floor: co-laid is a manufacturing requirement (R-STAB-LE-7)."
                                            if not BONDED_LB_MEETS_ADOPTION else "above the adoption floor.")))


def variant_report(with_cost=True):
    print()
    _hr()
    print("3. THE STIFFENED-LAMINATE VARIANT — mass and cost")
    _hr()
    print(f"  {'plate':>6}{'pad':>5}{'floor Hz':>10}{'nominal':>9}{'ceiling':>9}{'added g':>9}{'rule':>7}")
    for r in VARIANT_ROWS:
        flag = "<- flown" if (ADOPT and r is VARIANT_BEST) else ""
        print(f"  {r['n_plate']:6d}{r['n_pad']:5d}{r['floor']:10.1f}{r['nominal']:9.1f}{r['ceiling']:9.1f}{r['dm'] * 1000:9.1f}"
              f"{'met' if r['meets'] else ('line' if r['meets_line'] else '-'):>7}  {flag}")
    say(f"Floors from the plate FE (E -{E_SCATTER:.0%}, pad simply supported, lowest pose). 'met' needs the floor >= KD_MARGIN "
        f"{KD_MARGIN:g} x {F_TARGET:.1f} = {KD_MARGIN * F_TARGET:.1f} Hz (the stated design margin on the FE); 'line' means the floor "
        f"clears {F_TARGET:.1f} Hz without the margin.")
    if VARIANT_BEST is None:
        say("No pair on the grid meets the rule: the base needs a different concept, not more plies.")
        return
    say(f"The lightest pair that meets the rule with the margin: {VARIANT_BEST['n_plate']} plate plies, {VARIANT_BEST['n_pad']} pad plies; "
        f"+{VARIANT_BEST['dm'] * 1000:.1f} g for the two pylons. {'ADOPTED as the flown base' if ADOPT else 'Not adopted: the baseline meets the rule'}. "
        f"Plate and pad both stiffen with the cube of the ply count; the softer link sets the floor.")
    if with_cost:
        try:
            import fischer26e_mfg as m26
            c = variant_cost(VARIANT_BEST["n_plate"], VARIANT_BEST["n_pad"], m26, m26.LABOUR_EUR_H)
            say(f"Cost over the baseline layup (parent's part functions and rates): {c['hours']:.2f} h, material "
                f"{c['material'][0]:.1f}-{c['material'][1]:.1f} EUR, labour {c['labour'][0]:.0f}-{c['labour'][1]:.0f} EUR, total "
                f"{c['total'][0]:.0f}-{c['total'][1]:.0f} EUR per aircraft.")
        except Exception as e:                      # pragma: no cover
            say(f"(cost not computed here: {e})")


def turbulence_report():
    print()
    _hr()
    print("4. TURBULENCE AT THE PYLON PAD (closed loop, per unit sigma then scaled)")
    _hr()
    t = turbulence_at_pad()
    sg = sigmas()
    a = pad_arms()
    sl = sigmas_low_alt()
    say(f"Lever arms from the CG: {a['x']:+.3f} m forward, {a['y']:+.3f} m right, {a['z']:+.3f} m down. Sigma light/moderate/severe "
        f"{sg['light']:.3f}/{sg['moderate']:.3f}/{sg['severe']:.3f} m/s: MIL-F-8785C Fig. 7 (P 1e-2/1e-3/1e-5) at "
        f"{H_DESIGN_AGL_M:,.0f} m = {H_DESIGN_AGL_FT:,.0f} ft AGL (JSBSim transcription, confirmed against the primary figure "
        f"within reading accuracy; severity mapping MathWorks'); "
        f"the parent's low-altitude 0.1 x W20 set {sl['light']:.3f}/{sl['moderate']:.3f}/{sl['severe']:.3f} m/s "
        f"(Fig. 7 is {sg['light'] / sl['light']:.2f}/{sg['moderate'] / sl['moderate']:.2f}/{sg['severe'] / sl['severe']:.2f}x "
        f"it) is reported alongside. Rates and accelerations are RMS.")
    print(f"  {'channel (per m/s of sigma)':<34}" + "".join(f"{pt[:14] + ' VK':>18}{'Dryden':>9}" for pt in t))
    for key, label, k in SPEC_CHANNELS:
        print(f"  {label.split(',')[0][:33]:<34}" + "".join(f"{t[pt][key]['total_vk'] * k:18.5f}{t[pt][key]['total'] * k:9.5f}" for pt in t))
    print(f"  {'of which the wing line, a_z':<34}" + "".join(f"{t[pt]['az']['wing_vk']:18.5f}{t[pt]['az']['wing']:9.5f}" for pt in t))
    say(f"VK = von Karman, L = 2,500 ft (GOVERNING, the design basis); Dryden = the parent's L = 1,750 ft.")


def spec_report():
    print()
    _hr()
    print("5. BASE-MOTION SPECIFICATION FOR THE INTEGRATOR (1-sigma RMS at the pad, the worse of the two points)")
    _hr()
    rows = base_motion_spec()
    say(f"GOVERNING spectrum: {GUST_GOVERNING}, L = 2,500 ft, quasi-steady lift (14 CFR 25.341(b), AC 25.341-1); the "
        f"parent's Dryden in brackets, not the basis.")
    print(f"  {'channel':<54}" + "".join(f"{s:>19}" for s in SEVERITIES))
    for key, label, k in SPEC_CHANNELS:
        vals = {r["severity"]: (r["rms"], r["rms_dryden"]) for r in rows if r["channel"] == key}
        print(f"  {label[:53]:<54}" + "".join(f"{vals[s][0]:10.4f} ({vals[s][1]:6.4f})" for s in SEVERITIES))
    sl = sigmas_low_alt()
    print(f"  {'the same at the parent low-alt sigma':<54}" + "".join(f"{sl[s]:10.4f}" for s in SEVERITIES) + "  (sigma, m/s)")
    for key, label, k in SPEC_CHANNELS:
        vals = {r["severity"]: r["rms_low_alt"] for r in rows if r["channel"] == key}
        print(f"  {('  ' + label)[:53]:<54}" + "".join(f"{vals[s]:10.4f}" for s in SEVERITIES))
    wl = wing_line()
    say(f"Wing line {wl['f_lo']:.2f}-{wl['f_hi']:.2f} Hz ({wl['case']}, damping {wl['zeta']:.2f}; L omega/V {wl['Lw_V']:.0f} on "
        f"the Dryden L, {wl['Lvk_V']:.0f} on the von Karman L, von Karman / Dryden PSD {wl['psd_ratio']:.2f} at the mode; reduced "
        f"frequency k {wl['k_red']:.2f} on the semi-chord {wl['c_eff'] / 2 * 1000:.0f} mm, Sears |S| {wl['sears']:.2f}). Vertical at "
        f"the pad (light, moderate, severe), m/s^2 RMS:")
    for tag, lbl in (("_vk", "von Karman, quasi-steady (GOVERNING; in the spec)"),
                     ("", "Dryden, quasi-steady (parent's convention)"), ("_vk_sears", "von Karman x Sears (lower bracket)")):
        print(f"    {lbl:<56}" + "".join(f"{wl['az' + tag][s]:8.3f}" for s in SEVERITIES)
              + "   roll rate deg/s" + "".join(f"{wl['p' + tag][s]:7.3f}" for s in SEVERITIES))
    say(f"Band-limited at the pad, every input, {wl['band_hz'][0]:.2f}-{wl['band_hz'][1]:.2f} Hz (light, moderate, severe): "
        f"a_z von Karman " + "/".join(f"{wl['az_vk_band'][s]:.3f}" for s in SEVERITIES) + " vs Dryden "
        + "/".join(f"{wl['az_band'][s]:.3f}" for s in SEVERITIES) + f" m/s^2 ({wl['band_ratio']['az']:.2f}x); roll rate "
        + "/".join(f"{wl['p_vk_band'][s]:.3f}" for s in SEVERITIES) + " vs " + "/".join(f"{wl['p_band'][s]:.3f}" for s in SEVERITIES)
        + f" deg/s ({wl['band_ratio']['p']:.2f}x).")
    say("Dryden convention (the gap to von Karman depends on it; the governing von Karman is identical in MIL-F-8785C "
        "and MIL-HDBK-1797). Wing-line band RMS over von Karman, a_z / roll rate, light, moderate, severe; PSD ratio at the mode:")
    for tg, lbl in DRYDEN_CONVENTIONS:
        dv = wl["dryden_over_vk_band"][tg]
        print(f"    {lbl[:66]:<67}" + " ".join(f"{dv['az'][s]:.3f}/{dv['p'][s]:.3f}" for s in SEVERITIES)
              + f"  PSD {wl['psd_dryden_over_vk'][tg]:.3f}")
    say(f"Base: pod-on-base first mode {BASE_MODE['floor']:.1f}-{BASE_MODE['ceiling']:.1f} Hz (nominal {BASE_MODE['nominal']:.1f}). "
        f"HANDOVER: a gimbal loop with a crossover at or below {F_HANDOVER:.2f} Hz ({W_HANDOVER:.1f} rad/s) keeps "
        f"{HANDOVER_RATIO:.0f}x clear of the base mode; the pointing budget and the loop are the integrator's (D7).")


def prop_order_report():
    print()
    _hr()
    print("5b. PROPELLER ORDERS AGAINST THE POD-ON-BASE MODE (isolator-free)")
    _hr()
    po = prop_order_clearance()
    say(f"Propeller {po['prop']} ({po['blades']} blades); steady flight rpm {po['rpm_min']:,.0f}-{po['rpm_max']:,.0f} (cruise "
        f"{po['rpm_cruise']:,.0f} +/- 5 %, R-PROP-LE-3); descent is power-off with the prop folded (the parent's glide), so "
        f"spool-up and folding sweep every order transiently. Mode band {po['floor']:.1f}-{po['ceiling']:.1f} Hz, guard "
        f"(+/-{PROP_ORDER_CLEAR:.0%}) {po['guard'][0]:.1f}-{po['guard'][1]:.1f} Hz.")
    print(f"  {'order':<18}{'f Hz over envelope':>20}{'margin lo/hi vs floor':>24}{'worst clear':>13}  rpm in band / in guard")

    def rr(r):
        return "-" if r is None else f"{r[0]:,.0f}-{r[1]:,.0f}"
    for o in po["orders"]:
        print(f"  {o['name']:<18}{o['f_lo']:9.1f} - {o['f_hi']:7.1f}{o['margin_lo']:+12.2f} / {o['margin_hi']:+8.2f}"
              f"{o['worst']:+13.2f}  {rr(o['in_band'])} / {rr(o['in_guard'])}")
    print(f"  {'point':<34}{'kind':>8}{'rpm':>7}" + "".join(f"{o['name'].split()[0]:>8}{'clr':>7}" for o in po["orders"]))
    for i, (lbl, kind, rpm) in enumerate(po["points"]):
        print(f"  {lbl[:33]:<34}{kind:>8}{rpm:7.0f}" + "".join(f"{o['points'][i][3]:8.1f}{o['points'][i][4]:+7.2f}" for o in po["orders"]))
    st_ = prop_order_status(po)
    say("'clr' = signed clearance to the nearer edge of the mode band over that edge (negative: inside the band). "
        + ("OPEN ITEM: an operating propeller order sits inside the predicted mode band; R-STAB-LE-6 governs (GVT, "
           "dwell limit, gimbal isolation). The adopted pair is not changed here." if po["any_in_band"] else
           (f"R-STAB-LE-6: {st_}; the guard intrusions above "
            + "(" + ", ".join(p[0] for o in po["orders"] for p in o["steady_violations"]) + ") are kept as information."
            if st_ == PROP_GUARD_DEFERRED else
            ("OPEN ITEM: an operating order sits inside the guard band; R-STAB-LE-6 governs." if po["any_in_guard"]
             else "Every order clears the guard band at every steady rpm."))))


def delta_report():
    print()
    _hr()
    print("6. DELTA — baseline layup against the flown base")
    _hr()
    print(f"  {'quantity':<44}{'baseline':>11}{'flown':>11}{'delta':>10}   cause")
    for name, a, b, cause in _delta_rows():
        print(f"  {name[:43]:<44}{a:11.3f}{b:11.3f}{b - a:+10.3f}   {cause}")


def requirements_report():
    print()
    _hr()
    print("REQUIREMENTS ISSUED BY THIS MODULE (R-STAB-LE-n) — each with its acceptance number")
    _hr()
    for rid, text in _requirements():
        words, line = text.split(), f"  {rid:<13}"
        for w_ in words:
            if len(line) + 1 + len(w_) > W:
                print(line)
                line = " " * 15 + w_
            else:
                line += (" " if line.strip() else "") + w_
        print(line)


def open_loop_check(P=None):
    """Self-test of the gust pipeline: the OPEN-loop vertical-gust pitch rate through this module's grid and the
    transfer-function class, against the parent's turbulence_rates() on the same plant. Needs fcs loaded."""
    fcs = _fcs()
    d = _dyn26e()
    P = fcs.P_REF if P is None else P
    M = P["M"]
    ws = _grid([2 * math.pi * flutter.F1_BEND])
    tf = fcs.fcs26e.TF(M["A"], list(M["Bg"]), [0.0, 0.0, 1.0, 0.0])
    Sw = [d.dryden_w(w, M["V"], d.SIGMA_TURB_MODERATE) for w in ws]
    mine = _rms(ws, [tf.jw(w) for w in ws], Sw)
    return mine, d.turbulence_rates(M)["q_rms"]


def selfcheck(verbose=True, turbulence=None):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"fischer26ele_stab selfcheck {n}: {msg}")

    # 1. nothing retyped
    ok(M_POD == pay.M_GIMBAL_LRU and Y_PYLON == sd.Y_PYLON and N_PLATE_0 == lam.N_ADAPTER, "inputs are imported")
    ok(F_WING_HI == max(flutter.F1_BEND_HI, flutter.F1_BEND_NOMAST_HI) and F_WING_LO <= F_WING <= F_WING_HI, "wing band read live")
    # 2. strip FE against closed forms
    a, EI = 0.09, 0.318
    xs, u = strip_deflection(a, EI, [(a / 2, 1.0)], ("ss", "ss"))
    ok(abs(u[2 * _node(xs, a / 2)] - a ** 3 / (48 * EI)) / (a ** 3 / (48 * EI)) < 1e-6, "simply supported centre load")
    xs, u = strip_deflection(a, EI, [(a / 2, 1.0)], ("clamp", "clamp"))
    ok(abs(u[2 * _node(xs, a / 2)] - a ** 3 / (192 * EI)) / (a ** 3 / (192 * EI)) < 1e-6, "clamped centre load")
    # 2b. the plate FE: textbook coefficients, mesh convergence, the independent QA's fine mesh, the cube law
    for kind, (alpha, ref) in fe_validation().items():
        ok(abs(alpha / ref - 1.0) < 0.005, f"BFS FE square plate centre load, {kind}: {alpha:.5f} vs {ref:.5f}")
    ok(max(abs(D_MAT_UNIT[0][2]), abs(D_MAT_UNIT[1][2])) < 1e-9 * D_UNIT, "D16 = D26 = 0: the quarter model is exact")
    for part, (qa_rot, qa_z) in FE_QA_RATIO.items():
        h = FE_H_PLATE if part == "plate" else FE_H_PAD
        ends = ("ss", "ss") if part != "pad clamp" else ("clamp", "clamp")
        s_rot = k_plate_rot_strip(UNIT_QI) if part == "plate" else k_pad_rot_strip(UNIT_QI, ends)
        s_z = k_plate_z_strip(UNIT_QI) if part == "plate" else k_pad_z_strip(UNIT_QI, ends)
        for load, qa, strip in (("rot", qa_rot, s_rot), ("z", qa_z, s_z)):
            fine, coarse = fe_unit(part, load), fe_unit(part, load, 2 * h)
            ok(fine <= coarse * (1 + 1e-9) and coarse / fine - 1.0 < FE_QA_TOL, f"FE {part} {load}: converges from above, 2h within 2 %")
            ok(abs(fine / strip / qa - 1.0) < FE_QA_TOL, f"FE {part} {load}: FE/strip {fine / strip:.4f} vs the QA's {qa:.4f}")
    ok(abs(fe_unit("plate", "rot", 6e-3, D_matrix_of(8)) / fe_unit("plate", "rot", 6e-3) / 8.0 - 1.0) < 1e-9, "FE linear in D: cube law exact")
    ok(abs(k_plate_rot(N_PLATE_0) - SHEAR_KD * fe_plate_rocking(N_PLATE_0)) < 1e-9 and SHEAR_KD < 1.0, "shear knockdown on the plate")
    ok(fe_pad_rocking(N_PAD_0, "clamp") > fe_pad_rocking(N_PAD_0, "ss") and fe_pad_pulloff(N_PAD_0, "clamp") > fe_pad_pulloff(N_PAD_0, "ss"),
       "clamped pad FE stiffer than simply supported")
    ok(k_plate_rot_strip(N_PLATE_0) > k_plate_rot(N_PLATE_0) and k_pad_rot_strip(N_PAD_0, ("ss", "ss")) > k_pad_rot(N_PAD_0, ("ss", "ss")),
       "the strip models overstate the stiffness")
    # 3. the chain: series, monotone in plies, floor <= nominal <= ceiling
    k = base_stiffness(N_PLATE_0, N_PAD_0, ("ss", "ss"))
    ok(k["k_rot"] < min(k["k_plate"], k["k_pad"], k["k_bolt"]), "series stiffness below every link")
    ok(abs(1 / k["k_rot"] - (1 / k["k_plate"] + 1 / k["k_pad"] + 1 / k["k_bolt"])) < 1e-15, "series sum")
    ok(abs(D_of(8) / D_of(4) - 8.0) < 1e-12 and abs(D_of(UNIT_QI) - D_UNIT) < 1e-12, "D scales as thickness cubed")
    ok(k_pad_rot(N_PAD_0, ("clamp", "clamp")) > k_pad_rot(N_PAD_0, ("ss", "ss")), "clamped pad stiffer than simply supported")
    for r in BASELINE["rows"] + BASE_MODE["rows"]:
        ok(r["lo"] <= r["nom"] <= r["hi"], "floor <= nominal <= ceiling")
    for r1, r2 in zip(VARIANT_ROWS[:-1], VARIANT_ROWS[1:]):
        if r1["n_plate"] == r2["n_plate"]:
            ok(r2["floor"] >= r1["floor"] - 1e-9, "floor rises with pad plies")
    # 4. mode solver: Rayleigh quotient on the inertia-load shape bounds f1 from above
    fs, info = pod_modes(45.0, N_PLATE_0, N_PAD_0, ("ss", "ss"))
    Kk, Mm = info["K"], info["M6"]
    acc = [0.0, 1.0, 0.0, 0.0, 0.0, 0.0]
    F = [sum(Mm[i][j] * acc[j] for j in range(6)) for i in range(6)]
    u6 = _solve(Kk, F)
    num = sum(u6[i] * sum(Kk[i][j] * u6[j] for j in range(6)) for i in range(6))
    den = sum(u6[i] * sum(Mm[i][j] * u6[j] for j in range(6)) for i in range(6))
    ok(fs[0] <= math.sqrt(num / den) / (2 * math.pi) * (1 + 1e-9), "Rayleigh quotient bounds f1 from above")
    ok(all(fs[i] <= fs[i + 1] for i in range(5)) and fs[0] > 0, "modes ascending and positive")
    # 5. the rule and the variant
    ok(abs(F_TARGET - SEPARATION * F_WING_HI) < 1e-12, "target")
    ok(BASELINE_MEETS == (BASELINE["floor"] >= F_TARGET), "baseline verdict")
    if ADOPT:
        ok(BASE_MODE["floor"] >= F_TARGET, "flown base meets the rule")
        ok(all(r["dm"] >= VARIANT_BEST["dm"] - 1e-15 for r in VARIANT_ROWS if r["meets"]), "lightest feasible pair")
        ok(VARIANT_BEST["floor"] >= KD_MARGIN * F_TARGET and BASE_MODE["floor"] >= KD_MARGIN * F_TARGET, "adopted base clears the line by the margin on the FE")
        ok(all(r["meets"] == (r["floor"] >= KD_MARGIN * F_TARGET) for r in VARIANT_ROWS), "verdicts on the FE floor")
        ok(abs(base_stiffness(N_PLATE, N_PAD, ("ss", "ss"))["k_plate"] - SHEAR_KD * fe_plate_rocking(N_PLATE)) < 1e-9
           and abs(base_stiffness(N_PLATE, N_PAD, ("ss", "ss"))["k_pad"] - fe_pad_rocking(N_PAD, "ss")) < 1e-9, "the chain carries the FE, not the strip")
        ok(abs(variant_mass(N_PLATE_0, N_PAD_0)) < 1e-15, "the baseline adds no mass")
    ok(variant_mass(N_PLATE_0, N_PAD_0) == 0.0 and variant_mass(N_PLATE, N_PAD) == DM_ADOPTED, "mass of the baseline is zero")
    ok(abs(DM_ADOPTED - N_PYLON * ((N_PLATE / N_PLATE_0 - 1) * lam.M_PLATE + (N_PAD - N_PAD_0) * RHO_PLY * T_PLY * SIDE_PAD ** 2)) < 1e-15, "variant mass")
    ok(abs(F_HANDOVER - BASE_MODE["floor"] / HANDOVER_RATIO) < 1e-12 and abs(W_HANDOVER - 2 * math.pi * F_HANDOVER) < 1e-12, "handover")
    ok(abs(transmissibility(F_WING_HI, F_TARGET) - TRANSMISSIBILITY_RULE) < 1e-12, "transmissibility at the rule")
    ok(0.0 < pod_inertia(0.0)[0] and abs(pod_inertia(45.0)[0] - M_POD) < 1e-12, "pod inertia carries the LRU mass")
    # 5b. turbulence intensity, spectra and the Sears bound (no fcs needed)
    for sev in SEVERITIES:
        for hx, sx in zip(SIGMA_FIG7_ALT_FT, SIGMA_FIG7_FT_S[sev]):
            ok(abs(sigma_fig7(sev, hx) - sx * FT) < 1e-12, f"Fig. 7 interpolation reproduces the table at {hx:.0f} ft, {sev}")
    ok(H_DESIGN_AGL_M == pd.H_AGL_STATION and 2000.0 < H_DESIGN_AGL_FT < SIGMA_FIG7_ALT_FT[-1],
       "design height read from layer 1, inside the medium/high-altitude model and the transcribed columns")
    sgf = sigmas()
    ok(sgf["light"] < sgf["moderate"] < sgf["severe"], "Fig. 7 sigma ordered")
    ok(abs(sgf["moderate"] - (9.6 + (10.6 - 9.6) * (H_DESIGN_AGL_FT - 1750) / 2000) * FT) < 1e-12, "moderate sigma by hand")
    ok(all(1.5 < sgf[s] / (0.1 * w * 0.5144) < 3.5 for s, w in zip(SEVERITIES, (15.0, 30.0, 45.0))),
       "Fig. 7 sigma 1.5-3.5x the low-altitude 0.1 x W20 set (sanity on the ratio)")
    Vt, Lt = 18.0, L_VON_KARMAN
    lo_, hi_, nn = math.log(1e-6), math.log(1e6), 6000
    wsv = [math.exp(lo_ + (hi_ - lo_) * i / (nn - 1)) for i in range(nn)]
    ok(abs(_trap(wsv, [von_karman_w(w, Vt, 1.0) for w in wsv]) - 1.0) < 0.01, "von Karman integrates to sigma^2")
    ok(all(0.0 < sears_sq(kk) <= 1.0 for kk in (0.0, 0.1, 0.6, 5.0)) and sears_sq(0.0) == 1.0 and sears_sq(1.0) < sears_sq(0.5),
       "Sears factor in (0, 1], 1 at k = 0, falling with k")
    xw = 2 * math.pi * 7.0
    ok(von_karman_w(xw, Vt, 1.0) > _dyn_free_dryden(xw, Vt), "von Karman above Dryden at the wing line")
    ok(GUST_GOVERNING == "von Karman" and GUST_TAG == "_vk" and len(GUST_SOURCES) >= 3
       and all(u.startswith("https://") for u, _ in GUST_SOURCES), "governing spectrum stated, with cited sources")
    ok(abs(von_karman_w(xw, Vt, 1.0, 1250.0 * FT * 2) - von_karman_w(xw, Vt, 1.0)) < 1e-15, "MIL-HDBK-1797 2 L_w = 2,500 ft: same w PSD")
    # 5b'. the Dryden conventions (DRYDEN_CONVENTIONS) and the handbook's own von Karman form, typed from p.804[678]
    Lh = 1250.0 * FT
    for wq in (0.05, 1.0, xw, 300.0):
        xh = 2.678 * Lh * wq / Vt
        vk_h = (2 * Lh / (math.pi * Vt)) * (1 + 8.0 / 3.0 * xh * xh) / (1 + xh * xh) ** (11.0 / 6.0)
        ok(abs(vk_h / von_karman_w(wq, Vt, 1.0) - 1.0) < 1e-12, "MIL-HDBK-1797 von Karman (L_w 1,250 ft) = MIL-F-8785C (2,500 ft)")
        ok(abs(dryden_w_hdbk1797(wq, Vt) / _dyn_free_dryden(wq, Vt) - 1.0) < 1e-12,
           "MIL-HDBK-1797 Dryden (L_w 875 ft, 2 L_w form) = MIL-F-8785C Dryden (1,750 ft): the same w spectrum")
    ok(abs(LW_DRYDEN_HDBK * 2 - L_DRYDEN_8785C) < 1e-12 and abs(_trap(wsv, [dryden_w_hdbk1797(w, Vt) for w in wsv]) - 1.0) < 0.01,
       "handbook Dryden: L_u = 2 L_w, integrates to sigma^2")
    ok(abs(dryden_w_misread(1e4, Vt) / dryden_w_hdbk1797(1e4, Vt) - 2.0) < 1e-3 and dryden_w_misread(1e-6, Vt) < dryden_w_hdbk1797(1e-6, Vt),
       "the mixed convention (8785C form at 875 ft) is 2x at high frequency, half at low")
    ok([t_ for t_, _l in DRYDEN_CONVENTIONS] == ["", "_dh", "_dx"] and len(GUST_PRIMARY) >= 8, "conventions and primary citations listed")
    # 5c. the wing pad: skin credit (upside, not credited) and the ply bond (R-STAB-LE-7)
    ok(max(abs(a - b) for ra, rb in zip(_D(block_stack(N_PAD)), D_matrix_of(N_PAD)) for a, b in zip(ra, rb)) < 1e-9 * D_of(N_PAD),
       "block_stack laminate D = the cube-law D of the chain")
    ok(abs(PAD_FLOORS["co-laid"]["floor"] / BASE_MODE["floor"] - 1.0) < 1e-9 and abs(PAD_FLOORS["co-laid"]["ceiling"] / BASE_MODE["ceiling"] - 1.0) < 1e-9,
       "co-laid pad case reproduces the adopted base")
    for kk, c in PAD_CASES.items():
        ok(max(abs(c["D"][0][2]), abs(c["D"][1][2])) < 1e-9 * c["D"][0][0], f"pad case {kk}: D16 = D26 = 0, quarter model exact")
        ok(PAD_FLOORS[kk]["floor"] <= PAD_FLOORS[kk]["nominal"] <= PAD_FLOORS[kk]["ceiling"], f"pad case {kk}: floor <= nominal <= ceiling")
    ok(N_SKIN_FACE == L.zone_of(pd26e.Y_MAST_GIMBAL)["box"][0][0] >= 1, "skin faces read from the parent")
    ok(PAD_CASES["skin credit"]["D"][0][0] > PAD_CASES["co-laid"]["D"][0][0] and SKIN_CREDIT_GAIN > 0.0
       and abs(SKIN_CREDIT_GAIN - (F_FLOOR_SKIN_CREDIT / BASE_MODE["floor"] - 1.0)) < 1e-15, "skin credit is an upside, computed")
    ok(BASE_MODE["floor"] >= F_ADOPT_FLOOR and abs(F_ADOPT_FLOOR - KD_MARGIN * F_TARGET) < 1e-12, "adopted floor carries no skin credit and still clears")
    if BOND_SPLIT:
        fz, fs_, fa, ff = (PAD_FLOORS[k]["floor"] for k in ("bonded, zero shear", "bonded, soft adhesive", "bonded, adhesive", "bonded, full transfer"))
        ok(fz < fs_ < fa < ff, "bond floors ordered: zero shear < soft adhesive < adhesive < full transfer")
        Dz = _madd(_D(block_stack(BOND_SPLIT[0])), _D(block_stack(BOND_SPLIT[1])))
        ok(abs(PAD_CASES["bonded, zero shear"]["D"][0][0] - Dz[0][0]) < 1e-12 and sum(BOND_SPLIT) == N_PAD, "zero shear: D_base + D_doubler")
        g0, p0 = bond_gamma(BOND_SPLIT[0], BOND_SPLIT[1], 1e30)
        g1, p1 = bond_gamma(BOND_SPLIT[0], BOND_SPLIT[1], 1e-6)
        ok(abs(g0 - 1) < 1e-9 and abs(p0 - 1) < 1e-9 and g1 < 1e-6 and p1 < 1e-6, "gamma method: rigid bond -> 1, no bond -> 0")
        ok(F_FLOOR_BONDED_LB == fz and BONDED_LB_MEETS_ADOPTION == (fz >= F_ADOPT_FLOOR) and BONDED_LB_MEETS_LINE == (fz >= F_TARGET),
           "bonded lower bound verdicts")
    ok("CO-LAID" in _bond_requirement().upper(), "R-STAB-LE-7 calls the co-laid cure")
    ok(ORBIT_TURN_RATE > ORBIT_R_BODY > 0 and abs(math.hypot(ORBIT_R_BODY, ORBIT_Q_BODY) - ORBIT_TURN_RATE) < 1e-12, "orbit rates")
    ok(abs(ORBIT_BANK_DEG - sys26e.ORBIT_BANK_DEG) < 1e-12 and abs(2.0 * math.pi * ORBIT_R_M / pd.V_CRUISE_DESIGN - ORBIT_RATE_ROWS[0]["lap"]) < 1e-6,
       "the orbit is sys's and the calm lap is 2 pi R / V")
    ok(ORBIT_RATE_ROWS[0]["p_peak"] < 1e-9 and abs(ORBIT_RATE_ROWS[0]["bank_max"] - ORBIT_BANK_DEG) < 1e-9, "calm orbit: constant bank, no roll rate")
    ok(all(a["p_rms"] < b["p_rms"] and a["bank_max"] < b["bank_max"] and a["bank_min"] > b["bank_min"]
           for a, b in zip(ORBIT_RATE_ROWS, ORBIT_RATE_ROWS[1:])), "the bank swing and the roll rate grow with the wind")
    # 6. turbulence (only when fcs is already loaded, or when asked)
    import sys as _sys
    run_t = turbulence if turbulence is not None else ("fischer26ele_fcs" in _sys.modules)
    if run_t:
        mine, par = open_loop_check()
        ok(abs(mine / par - 1.0) < 0.02, f"open-loop q_rms through this grid {mine:.5f} vs the parent's {par:.5f}")
        t = turbulence_at_pad()
        for pt, r in t.items():
            ok(all(math.isfinite(x) and x >= 0 for kk, v in r.items() if not kk.startswith("_") for x in v.values()), "finite, >= 0")
            for tg in ("", "_vk"):
                ok(r["az"]["total" + tg] >= r["az"]["wing" + tg] - 1e-12 and r["pd"]["total" + tg] >= r["pd"]["wing" + tg] - 1e-12,
                   "wing part inside the total")
                ok(all(r[kk]["total" + tg + "_band"] <= r[kk]["total" + tg] * (1 + 1e-12) for kk in ("az", "p", "pd", "q", "ax")),
                   "band-limited RMS inside the total")
                ok(r["p"]["total" + tg] > 0 and r["q"]["total" + tg] > 0 and r["r"]["total" + tg] > 0, "rates are positive")
            ok(r["az"]["wing_vk"] > r["az"]["wing"] and r["az"]["total_vk_band"] > r["az"]["total_band"], "von Karman above Dryden at the wing line")
            ok(all(abs(r[kk][c_ + "_dh" + b_] / r[kk][c_ + b_] - 1.0) < 1e-9 for kk in ("az", "p", "q") for c_ in ("total",)
                   for b_ in ("", "_band")), "handbook Dryden reproduces the parent's Dryden at the pad")
            ok(r["az"]["total_dx_band"] > r["az"]["total_band"], "mixed convention above the parent's Dryden in the wing band")
        sg, sl = sigmas(), sigmas_low_alt()
        d = _dyn26e()
        ok(sg["light"] < sg["moderate"] < sg["severe"], "sigma ordered")
        ok(abs(sl["moderate"] - d.SIGMA_TURB_MODERATE) < 1e-15 and abs(d.L_DRYDEN - 1750.0 * FT) < 1e-9, "low-altitude set is the parent's")
        ok(abs(_dyn_free_dryden(10.0, 18.0) / d.dryden_w(10.0, 18.0, 1.0) - 1.0) < 1e-12, "local Dryden = the parent's dryden_w")
        rows = base_motion_spec()
        for key, _l, _k in SPEC_CHANNELS:
            v = [r["rms"] for r in rows if r["channel"] == key]
            ok(v[0] < v[1] < v[2] and abs(v[2] / v[0] - sg["severe"] / sg["light"]) < 1e-9, f"{key} linear in sigma")
        for r in rows:
            ok(abs(r["rms_low_alt"] / r["rms"] - sl[r["severity"]] / sg[r["severity"]]) < 1e-9, "low-altitude column scales")
            ok(r["governing"] == GUST_GOVERNING and r["rms"] == r["rms_vk"] and r["wing_part"] == r["wing_vk"],
               "spec rms is the governing (von Karman) column")
            ok(r["rms_dryden"] > 0 and r["band_vk"] <= r["rms_vk"] * (1 + 1e-12), "Dryden column kept; band inside total")
        wl = wing_line()
        ok(wl["zeta"] > 0.02, "damping above structural")
        for s in SEVERITIES:
            ok(wl["az_vk"][s] > wl["az"][s] and wl["az_vk_sears"][s] < wl["az_vk"][s], "wing line: von Karman above Dryden, Sears below")
        ok(1.0 < wl["psd_ratio"] < 20.0 and 0.0 < wl["sears"] < 1.0, "spectrum ratio and Sears factor plausible")
        ok(len(spec_csv_rows()) == 1 + len(SPEC_CHANNELS) * 3 + 8 + len(SPEC_CSV_NOTES), "csv rows")
        ok(wl["az_gov"] == wl["az_vk"] and wl["band_ratio"]["az"] > 1.0, "wing line governing column; band ratio > 1")
        dvk = wl["dryden_over_vk_band"]
        ok(all(abs(dvk[""][kk][s] * wl["band_ratio"][kk] - 1.0) < 1e-12 for kk in ("az", "p") for s in SEVERITIES),
           "Dryden/VK band ratio is the inverse of the VK/Dryden one")
        ok(all(abs(dvk[tg][kk][s] / dvk[tg][kk]["moderate"] - 1.0) < 1e-12 for tg in dvk for kk in ("az", "p") for s in SEVERITIES),
           "band ratios independent of the level (linear in sigma)")
        ok(all(abs(r["rms_dryden_hdbk"] / r["rms_dryden"] - 1.0) < 1e-9 and r["band_dryden_mixed"] > r["band_dryden"] for r in rows),
           "spec: handbook Dryden column = parent's Dryden; mixed above")
        ok(all(len(r) == len(SPEC_CSV_HEADER) for r in spec_csv_rows()), "csv rows all as wide as the header")
        po = prop_order_clearance()
        ok(po["rpm_min"] <= po["rpm_cruise"] <= po["rpm_max"] and po["blades"] >= 2, "prop envelope holds the cruise")
        st6 = prop_order_status(po)
        req6 = dict(_requirements())["R-STAB-LE-6"]
        ok(req6.endswith(st6) and (st6 == PROP_GUARD_DEFERRED) == (not po["any_in_band"] and po["any_in_guard"] and
           {p[0] for o in po["orders"] for p in o["steady_violations"]} <= set(PROP_GUARD_RULED_POINTS)),
           "R-STAB-LE-6 status: deferred only for guard intrusions at the ruled points")
        ok(prop_order_is_open(po) == st6.startswith("OPEN") and (st6 != PROP_GUARD_DEFERRED or not prop_order_is_open(po)),
           "a deferred R-STAB-LE-6 is not counted as open")
        ok(all(x in {q[0] for q in po["points"]} for x in PROP_GUARD_RULED_POINTS),
           "the ruled points exist in the operating-point table")
        for o in po["orders"]:
            ok(abs(o["f_lo"] - o["order"] * po["rpm_min"] / 60) < 1e-9 and (o["in_band"] is None or o["in_guard"] is not None),
               f"{o['name']}: order bands; inside the band implies inside the guard")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed{'' if run_t else ' (turbulence checks skipped: fcs not loaded)'}.")
    return n


def main():
    chain_report()
    modes_report()
    pad_report()
    variant_report()
    turbulence_report()
    spec_report()
    prop_order_report()
    delta_report()
    requirements_report()
    selfcheck()
    print()
    _hr()
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    _hr()
    for a, why in ASSUMPTIONS:
        say("* " + a)
        say(why, indent=6)
    print()
    _hr()
    print("NOT COVERED BY THE BASE-MOTION SPEC: the integrator adds these")
    _hr()
    for x in NOT_COVERED:
        say("- " + x)
    print()
    _hr()
    print("NOT IN THIS MODULE — the next ones")
    _hr()
    for x in ("the gimbal loop, its crossover below the handover figure and the pointing budget (the integrator's, D7)",
              "the roll-loop ceiling on the frozen wing and boom modes (sys, fcs)",
              "the added laminate mass and cost in the statement (mass, mfg)",
              "a fatigue or random-vibration qualification of the pylon base"):
        say("- " + x)


if __name__ == "__main__":
    main()
