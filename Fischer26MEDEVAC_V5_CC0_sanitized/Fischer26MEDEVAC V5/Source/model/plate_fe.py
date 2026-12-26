#!/usr/bin/env python3
# Fischer26MEDEVAC V5 casevac UGV
# RIGHTS OWNER: Fischer Ventures EOOD, Bulgaria. Copyright (c) 2026 Fischer Ventures EOOD. All rights reserved.
# INVENTOR AND DESIGNER: Jan Fischer.
# All rights in this document, in the vehicle design it describes and in the software of this package belong to Fischer Ventures EOOD. No reproduction, disclosure, manufacture or use without written permission of Fischer Ventures EOOD.
"""
plate_fe.py - independent linear finite-element cross-check of the Roark
clamped-plate results published by structural.py in
structural.json -> capsule.panel_checks.

Reads  model/structural.json (every run; the panel list is not hard-coded) and, for the
       FINAL ENGINEERING PASS local hull checks, model/spec.json.
Writes model/plate_fe.json. Exits 0 (an AssertionError if calc.py's tow-base backing
or hull hard-point inputs are not the sized ones).

FINAL ENGINEERING PASS local hull checks (owner decisions 1 and 2), section "local hull
plate checks" below: (a) tow_base - the hull rear end plate at the tow-frame tie bases,
backing plate and top chord SIZED here (lightest catalogue set with every check <= 0.8),
and the tie-base rotational stiffness used by structural.py; (b) module_mount_seats -
the hull V plate at the module-mount seats (local bending, with and without doublers:
the FINAL PASS reference, which fails); (c) hull_hard_points (owner decision on D-49) -
knee boxes, bulkheads, tapped bolting blocks: SIZED here (lightest catalogue set with every
check <= 0.8: thin-walled closed-section beam, welds, block, and the V plate with the
hard-point supports by plate FE), asserted against calc.py; module_mount_seats["ok"] is
the hard-point result.

Model: Kirchhoff (thin) plate, linear elastic, small deflection, all four edges
clamped (w = 0, dw/dn = 0), uniform pressure q. E from structural.json
assumptions.steel_E_gpa, nu = 0.3.

Engines
  primary : scikit-fem, Argyris triangle (C1-conforming quintic, 21 DOF).
            Clamped BC on an edge fixes u, u_x, u_y, u_xy, u_n and the
            tangential second derivative; the normal second derivative
            (= edge moment / -D) is left free.
  fallback: self-contained numpy/scipy Bogner-Fox-Schmit rectangle
            (C1-conforming bicubic Hermite, 16 DOF). Used when scikit-fem is
            not importable. When scikit-fem is available the fallback is still
            run on the validation case only, so the fallback stays tested.

Stresses: sigma = 6 |M| / t^2.
  edge   : centre of a long edge, M = -D w_nn (w_tt = 0 on a clamped edge).
  centre : max(|M_x|, |M_y|) at the plate centre.

Large deflection (panels with linear w/t > 0.5): one-term relation
  q b^4 / (E t^4) = A (w/t) + B (w/t)^3
  A = 1 / alpha_FE  (the FE linear stiffness, so the relation reproduces FE
                     when w/t is small)
  B = 0.488 A       (ratio of the Roark Table 11.2 case 2 / Timoshenko & Woinowsky-
                     Krieger section 96 constants for a clamped, edge-held
                     circular plate, 2.6/5.33; nu = 0.3). Approximate.
  Membrane stress at the reduced deflection: edge-held strip, w ~ (1-cos 2 pi y/b),
  eps_m = pi^2 w^2 / (4 b^2), sigma_m = E eps_m / (1 - nu^2). Approximate.
  Bending stress is scaled with w_nl / w_lin (mode shape assumed unchanged).
  A one-term Ritz solution for the clamped, edge-held infinite strip gives
  B/A = 0.75; using 0.488 for every panel gives less stiffening, i.e. the
  reduction reported is on the small side for long panels.

Usage: python3 plate_fe.py
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "structural.json")
OUT = os.path.join(HERE, "plate_fe.json")
NU = 0.3
PASS_TOL_PCT = 10.0
WT_LIMIT = 0.5
B_OVER_A = 2.6 / 5.33          # 0.488, Roark Table 11.2 case 2 / Timoshenko sec. 96
B_OVER_A_STRIP = 0.75          # one-term Ritz, clamped edge-held strip (sensitivity note only)

# Timoshenko & Woinowsky-Krieger, Table 35, clamped square plate, nu = 0.3
TIM_W = 0.00126                # w_max = 0.00126 q a^4 / D
TIM_M_EDGE = 0.0513            # M at centre of edge = -0.0513 q a^2
TIM_M_CENTRE = 0.0231          # M_x = M_y at centre = 0.0231 q a^2

LIMITATIONS = (
    "Linear-elastic static check only. This is NOT a blast analysis: no dynamics, no strain-rate "
    "effects, no plasticity, no fragment or impulse loading, no weld or HAZ properties. It is not a "
    "substitute for the doc 10 tests. Edges are idealised as fully clamped (real welded or latched "
    "edges are less stiff, which raises centre deflection and moment and lowers edge moment). "
    "Kirchhoff thin-plate theory (shear deformation neglected; b/t >= 75 for all current panels). "
    "The large-deflection figures are one-term approximations with edges assumed held against "
    "in-plane pull-in; they are estimates, not FE results."
)


def header_lines():
    p = os.path.join(os.path.dirname(HERE), "HEADER.txt")
    try:
        with open(p) as f:
            return [ln.rstrip("\n") for ln in f if ln.strip()]
    except OSError:
        return []


def even(n):
    n = max(2, int(round(n)))
    return n + (n % 2)


# --------------------------------------------------------------------------
# Engine 1: scikit-fem Argyris
# --------------------------------------------------------------------------
def solve_argyris(a, b, D, q, ny):
    from skfem import MeshTri, Basis, ElementTriArgyris, BilinearForm, LinearForm, asm, solve, condense
    from skfem.helpers import dd, ddot, trace

    nx = even(ny * a / b)
    m = MeshTri.init_tensor(np.linspace(0, a, nx + 1), np.linspace(0, b, ny + 1))
    ib = Basis(m, ElementTriArgyris())

    @BilinearForm
    def bil(u, v, w):
        return D * ((1 - NU) * ddot(dd(u), dd(v)) + NU * trace(dd(u)) * trace(dd(v)))

    @LinearForm
    def lin(v, w):
        return q * v

    K = asm(bil, ib)
    f = asm(lin, ib)
    tol = 1e-9 * max(a, b)
    common = ["u", "u_x", "u_y", "u_xy", "u_n"]
    d_h = ib.get_dofs(lambda x: np.isclose(x[1], 0, atol=tol) | np.isclose(x[1], b, atol=tol)).all(common + ["u_xx"])
    d_v = ib.get_dofs(lambda x: np.isclose(x[0], 0, atol=tol) | np.isclose(x[0], a, atol=tol)).all(common + ["u_yy"])
    D_fix = np.unique(np.concatenate([d_h, d_v]))
    w = solve(*condense(K, f, D=D_fix))

    names = ib.elem.dofnames
    nd = ib.nodal_dofs

    def node(x, y):
        return int(np.argmin((m.p[0] - x) ** 2 + (m.p[1] - y) ** 2))

    def val(name, n):
        return float(w[nd[names.index(name), n]])

    nc, ne = node(a / 2, b / 2), node(a / 2, 0.0)
    wxx_c, wyy_c = val("u_xx", nc), val("u_yy", nc)
    return dict(
        nx=nx, ny=ny, ndof=int(ib.N),
        w=val("u", nc),
        M_edge=-D * val("u_yy", ne),                     # w_xx = 0 on the clamped edge
        Mx_c=-D * (wxx_c + NU * wyy_c),
        My_c=-D * (wyy_c + NU * wxx_c),
    )


# --------------------------------------------------------------------------
# Engine 2: numpy/scipy Bogner-Fox-Schmit rectangle
# --------------------------------------------------------------------------
def _herm(s, h):
    """1-D cubic Hermite shape functions on [0,h], s in [0,1]: N, dN/dx, d2N/dx2.
    Order: value@0, slope@0, value@1, slope@1."""
    N = np.array([1 - 3 * s**2 + 2 * s**3, h * (s - 2 * s**2 + s**3), 3 * s**2 - 2 * s**3, h * (-s**2 + s**3)])
    dN = np.array([-6 * s + 6 * s**2, h * (1 - 4 * s + 3 * s**2), 6 * s - 6 * s**2, h * (-2 * s + 3 * s**2)]) / h
    ddN = np.array([-6 + 12 * s, h * (-4 + 6 * s), 6 - 12 * s, h * (-2 + 6 * s)]) / h**2
    return N, dN, ddN


# element DOF map: local node (i,j) i=x-end, j=y-end; per node (w, w_x, w_y, w_xy)
# 1-D index for x: value@i -> 2i, slope@i -> 2i+1
_BFS_MAP = []
for _j in (0, 1):
    for _i in (0, 1):
        for _dx, _dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            _BFS_MAP.append((2 * _i + _dx, 2 * _j + _dy))


def _bfs_eval(sx, sy, hx, hy):
    """Return (16,) arrays: N, N_xx, N_yy, N_xy at local point."""
    Nx, dNx, ddNx = _herm(sx, hx)
    Ny, dNy, ddNy = _herm(sy, hy)
    N = np.array([Nx[p] * Ny[r] for p, r in _BFS_MAP])
    Bxx = np.array([ddNx[p] * Ny[r] for p, r in _BFS_MAP])
    Byy = np.array([Nx[p] * ddNy[r] for p, r in _BFS_MAP])
    Bxy = np.array([dNx[p] * dNy[r] for p, r in _BFS_MAP])
    return N, Bxx, Byy, Bxy


def solve_bfs(a, b, D, q, ny):
    import scipy.sparse as sp
    import scipy.sparse.linalg as spla

    nx = even(ny * a / b)
    hx, hy = a / nx, b / ny
    g, gw = np.polynomial.legendre.leggauss(4)
    g, gw = (g + 1) / 2, gw / 2
    Ke = np.zeros((16, 16))
    fe = np.zeros(16)
    Dm = D * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, 2 * (1 - NU)]])
    for sx, wx in zip(g, gw):
        for sy, wy in zip(g, gw):
            N, Bxx, Byy, Bxy = _bfs_eval(sx, sy, hx, hy)
            B = np.vstack([Bxx, Byy, Bxy])              # curvatures (w_xx, w_yy, w_xy); 2 w_xy in Dm
            Ke += (B.T @ Dm @ B) * wx * wy * hx * hy
            fe += q * N * wx * wy * hx * hy
    nnx, nny = nx + 1, ny + 1

    def nid(i, j):
        return j * nnx + i

    conn = np.zeros((nx * ny, 16), dtype=np.int64)
    e = 0
    for j in range(ny):
        for i in range(nx):
            k = 0
            for dj in (0, 1):
                for di in (0, 1):
                    n = nid(i + di, j + dj)
                    conn[e, k:k + 4] = 4 * n + np.arange(4)
                    k += 4
            e += 1
    ndof = 4 * nnx * nny
    rows = np.repeat(conn, 16, axis=1).ravel()
    cols = np.tile(conn, (1, 16)).ravel()
    K = sp.coo_matrix((np.tile(Ke.ravel(), nx * ny), (rows, cols)), shape=(ndof, ndof)).tocsr()
    f = np.bincount(conn.ravel(), weights=np.tile(fe, nx * ny), minlength=ndof)
    fixed = np.zeros(ndof, dtype=bool)
    for j in range(nny):
        for i in range(nnx):
            if i in (0, nx) or j in (0, ny):
                fixed[4 * nid(i, j):4 * nid(i, j) + 4] = True   # clamped: w, w_x, w_y, w_xy all zero
    free = ~fixed
    w = np.zeros(ndof)
    w[free] = spla.spsolve(K[free][:, free].tocsc(), f[free])

    def curv(i, j, sx, sy):
        el = j * nx + i
        we = w[conn[el]]
        _, Bxx, Byy, _ = _bfs_eval(sx, sy, hx, hy)
        return float(Bxx @ we), float(Byy @ we)

    ic, jc = nx // 2, ny // 2
    # centre node: average of the four surrounding elements
    cs = [curv(ic - 1, jc - 1, 1, 1), curv(ic, jc - 1, 0, 1), curv(ic - 1, jc, 1, 0), curv(ic, jc, 0, 0)]
    wxx_c = float(np.mean([c[0] for c in cs]))
    wyy_c = float(np.mean([c[1] for c in cs]))
    ce = [curv(ic - 1, 0, 1, 0), curv(ic, 0, 0, 0)]
    wyy_e = float(np.mean([c[1] for c in ce]))
    return dict(
        nx=nx, ny=ny, ndof=int(free.sum()),
        w=float(w[4 * nid(ic, jc)]),
        M_edge=-D * wyy_e,
        Mx_c=-D * (wxx_c + NU * wyy_c),
        My_c=-D * (wyy_c + NU * wxx_c),
    )


# --------------------------------------------------------------------------
# FINAL ENGINEERING PASS: local hull plate checks (owner decisions 1 and 2)
# Kirchhoff plate, scikit-fem Argyris, variable thickness, EXACT simple supports on straight edges of any direction (w, w_t, w_tt
# = 0 at the edge nodes, so the quintic edge trace of w vanishes; KKT solve with row-scaled constraints); nodal support forces
# from the multipliers of the w-constraints (they sum to the applied load). Layers that are not welded face to face are taken as
# non-composite (D from the sum of t^3; each layer's surface stress from the common curvature).
# --------------------------------------------------------------------------
SPEC = os.path.join(HERE, "spec.json")
FY = lambda t_mm: 355.0 if t_mm <= 16 else (345.0 if t_mm <= 40 else 335.0)     # S355 fy by thickness, EN 10025-2
FU, BETA_W, GAMMA_M2, UMAX = 470.0, 0.9, 1.25, 0.8
WELD_LIM_VM, WELD_LIM_PERP = FU / (BETA_W * GAMMA_M2), 0.9 * FU / GAMMA_M2         # as suspension_rules.py FWs


def weld_u(sig_w, tau_par=0.0):
    """EN 1993-1-8 4.5.3.2 directional method, force normal to the weld line resolved at 45 deg on the throat (as suspension_rules.py)."""
    sp_ = tp_ = abs(sig_w) / math.sqrt(2)
    return max(math.sqrt(sp_ ** 2 + 3 * (tp_ ** 2 + tau_par ** 2)) / WELD_LIM_VM, sp_ / WELD_LIM_PERP)


def kp_setup(m, t_fn, ss_facets, E, intorder=8):
    import scipy.sparse as sp
    from scipy.sparse.linalg import splu
    from skfem import Basis, ElementTriArgyris, BilinearForm, asm
    from skfem.helpers import dd, ddot, trace
    ib = Basis(m, ElementTriArgyris(), intorder=intorder)

    @BilinearForm
    def bil(u, v, w):
        D = E * t_fn(w.x[0], w.x[1]) ** 3 / (12 * (1 - NU ** 2))
        return D * ((1 - NU) * ddot(dd(u), dd(v)) + NU * trace(dd(u)) * trace(dd(v)))
    K = asm(bil, ib).tocsr()
    nd = ib.nodal_dofs
    names = list(ib.elem.dofnames[:6])
    iu, ix, iy, ixx, ixy, iyy = [names.index(n) for n in ("u", "u_x", "u_y", "u_xx", "u_xy", "u_yy")]
    tang = {}
    for fct in ss_facets:
        a, b = m.facets[:, fct]
        d = m.p[:, b] - m.p[:, a]
        d = d / np.linalg.norm(d)
        for n in (int(a), int(b)):
            tang.setdefault(n, [])
            if not any(abs(abs(float(np.dot(d, t))) - 1) < 1e-9 for t in tang[n]):
                tang[n].append(d)
    rows, cols, vals, unode, r = [], [], [], [], 0
    for n, ts in tang.items():
        rows.append(r); cols.append(nd[iu, n]); vals.append(1.0); unode.append((r, n)); r += 1
        if len(ts) >= 2:
            for i in (ix, iy):
                rows.append(r); cols.append(nd[i, n]); vals.append(1.0); r += 1
        else:
            tx, ty = ts[0]
            rows += [r, r]; cols += [nd[ix, n], nd[iy, n]]; vals += [tx, ty]; r += 1
        for tx, ty in ts:
            rows += [r, r, r]; cols += [nd[ixx, n], nd[ixy, n], nd[iyy, n]]; vals += [tx * tx, 2 * tx * ty, ty * ty]; r += 1
    sc = float(np.median(np.abs(K.diagonal())))
    C = sp.csr_matrix((np.array(vals) * sc, (rows, cols)), shape=(r, ib.N))
    lu = splu(sp.bmat([[K, C.T], [C, None]]).tocsc())
    return dict(ib=ib, m=m, lu=lu, nc=r, unode=unode, sc=sc, E=E)


def kp_load(S, p_fn):
    from skfem import LinearForm, asm

    @LinearForm
    def lin(v, w):
        return p_fn(w.x[0], w.x[1]) * v
    return asm(lin, S["ib"])


def kp_solve(S, f):
    x = S["lu"].solve(np.concatenate([f, np.zeros(S["nc"])]))
    w, lam = x[:S["ib"].N], x[S["ib"].N:]
    Wf = S["ib"].interpolate(w)
    return dict(w=w, wn=w[S["ib"].nodal_dofs[0]], H=Wf.hess, R={n: lam[r] * S["sc"] for r, n in S["unode"]},
                P=float(f[S["ib"].nodal_dofs[0]].sum()))


def layer_vm(E, kxx, kyy, kxy, t):
    c = E * t / (2 * (1 - NU ** 2))
    sx, sy, txy = c * (kxx + NU * kyy), c * (kyy + NU * kxx), c * (1 - NU) * kxy
    return np.sqrt(sx ** 2 + sy ** 2 - sx * sy + 3 * txy ** 2)


def _grid(br, h):
    out = [br[0]]
    for a, b in zip(br[:-1], br[1:]):
        n = max(1, int(math.ceil((b - a) / h - 1e-9)))
        out += list(np.linspace(a, b, n + 1)[1:])
    return np.array(out)


TOWBASE_T_CAT = [10.0, 12.0, 15.0, 16.0, 18.0, 20.0, 25.0, 30.0, 35.0, 40.0]   # backing plate catalogue (mm)


def tow_base_check(SP, ST, E):
    """Owner decision 1: hull rear end plate at the tow-frame tie bases. Pentagon end plate (Y, Z in mm, CAD frame), simple supports
    along the V edges and the side edges (the V plates and side strips meet the end plate edge-on: in-plane supports in X) and along
    the top edge (full-width top chord, an in-plane beam between the side strips, checked below); the tie footprint loads (RHS wall
    stresses N/A + M y'/I from the portal base actions, structural.json rear_tow_frame.base_actions, FIXED and SPRING bases, each
    tie's moment taken with both signs) as pressure on the wall footprints. Backing region |Y| >= y_in: backing plate only (the 6 mm
    end plate there is cut by the tie and not credited). Stresses: backing and 6 mm layers, evaluated outside one backing thickness from
    the two knee corners (simply supported corner of 102.9 deg: Kirchhoff moment singularity; the corner force is carried by the corner
    welds, included in the edge-reaction checks). Edge reactions -> welds (mean over each weld line: short welds, EN 1993-1-8 4.9),
    side-strip and V-plate end stresses, chord beam. Lightest catalogue backing (h = 6 mm mesh) confirmed at h = 4 mm."""
    from skfem import MeshTri
    P = SP["params"]
    RTF = SP["chassis"]["rear_tow_frame"]
    RTS = ST["chassis"]["mobility"]["tow_eyes"]["rear_tow_frame"]
    HW = (P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]) * 1000
    ZB = P["ground_clearance_m"] * 1000
    ZT = ZB + P["floor_pan_m"] * 1000
    ZK = ZT - P["pan_side_drop_m"] * 1000
    t6 = P["pan_t_mm"]
    by, hz, tt = P["tow_rear_tie_mm"]
    ty0, ty1 = [v * 1000 for v in RTF["tie_y_m"]]
    tz0, tz1 = [v * 1000 for v in RTF["tie_z_m"]]
    yc = (ty0 + ty1) / 2
    A_t = by * hz - (by - 2 * tt) * (hz - 2 * tt)
    I_t = (hz * by ** 3 - (hz - 2 * tt) * (by - 2 * tt) ** 3) / 12
    y_in = P["tow_base_backing_y_in_m"] * 1000
    zV = lambda y: ZB + (ZK - ZB) * np.minimum(np.abs(y), HW) / HW
    cases = RTS["base_actions"]

    def mesh(h):
        br = sorted(set([0.0, y_in, ty0, ty0 + tt, ty1 - tt, ty1, HW]))
        ys = _grid(br, h)
        ys = np.concatenate([-ys[::-1][:-1], ys])
        eta = np.linspace(0, 1, max(4, int(math.ceil((ZT - ZB) / h))) + 1)
        mt = MeshTri.init_tensor(ys, eta)
        Y, Et = mt.p
        return MeshTri(np.vstack([Y, zV(Y) + Et * (ZT - zV(Y))]), mt.t)

    def unit_p(side, kind):
        def pf(x, y):
            ya = side * x
            inside = (ya >= ty0) & (ya <= ty1) & (y >= tz0) & (y <= tz1)
            hole = (ya > ty0 + tt) & (ya < ty1 - tt) & (y > tz0 + tt) & (y < tz1 - tt)
            val = (1.0 / A_t) if kind == "N" else (ya - yc) / I_t
            return np.where(inside & ~hole, val, 0.0)
        return pf

    def evaluate(tb, h):
        m = mesh(h)
        S = kp_setup(m, lambda x, y: np.where(np.abs(x) >= y_in - 1e-9, tb, t6), m.boundary_facets(), E)
        U = {}
        for side in (1, -1):
            for kind in ("N", "M"):
                U[(side, kind)] = kp_solve(S, kp_load(S, unit_p(side, kind)))
        X = S["ib"].global_coordinates().value
        bk = np.abs(X[0]) >= y_in
        far = np.hypot(np.abs(X[0]) - HW, X[1] - ZK) > tb
        p_ = m.p
        node_sets = dict(side_L=[n for n in range(p_.shape[1]) if abs(p_[0, n] - HW) < 1e-6],
                         side_R=[n for n in range(p_.shape[1]) if abs(p_[0, n] + HW) < 1e-6],
                         top=[n for n in range(p_.shape[1]) if abs(p_[1, n] - ZT) < 1e-6],
                         V_L=[n for n in range(p_.shape[1]) if p_[0, n] >= y_in - 1e-6 and abs(p_[1, n] - zV(p_[0, n])) < 1e-6 and abs(p_[0, n] - HW) > 1e-6],
                         V_R=[n for n in range(p_.shape[1]) if p_[0, n] <= -y_in + 1e-6 and abs(p_[1, n] - zV(p_[0, n])) < 1e-6 and abs(p_[0, n] + HW) > 1e-6])
        res = dict(vm_b=0.0, vm_6=0.0, vm_b_all=0.0, at_b=None, side=0.0, V=0.0, chord_M=0.0, chord_V=0.0, chord_line=0.0,
                   top_bk_mean=0.0, eq=0.0, governing=None)
        y_ch = HW - t6                                                   # chord span: side-strip inner faces
        for c in cases:
            for sL in (1, -1):
                for sR in (1, -1):
                    co = {(1, "N"): abs(c["left"]["N_n"]), (1, "M"): sL * abs(c["left"]["M_nmm"]),
                          (-1, "N"): abs(c["right"]["N_n"]), (-1, "M"): sR * abs(c["right"]["M_nmm"])}
                    H = sum(co[k] * U[k]["H"] for k in U)
                    R = {n: sum(co[k] * U[k]["R"].get(n, 0.0) for k in U) for n in U[(1, "N")]["R"]}
                    Ptot = sum(co[k] * U[k]["P"] for k in U)
                    res["eq"] = max(res["eq"], abs(sum(R.values()) - Ptot) / max(abs(Ptot), 1.0))
                    vb = layer_vm(E, H[0, 0], H[1, 1], H[0, 1], tb)
                    v6 = layer_vm(E, H[0, 0], H[1, 1], H[0, 1], t6)
                    vbm = float(np.where(bk & far, vb, 0).max())
                    if vbm > res["vm_b"]:
                        i = np.unravel_index(np.argmax(np.where(bk & far, vb, 0)), vb.shape)
                        res.update(vm_b=vbm, at_b=[round(float(X[0][i]), 1), round(float(X[1][i]), 1)],
                                   governing="%s base, %s, %+g deg, M signs %+d / %+d" % (c["support"], c["case"], c["deg"], sL, sR))
                    res["vm_b_all"] = max(res["vm_b_all"], float(vb[bk].max()))
                    res["vm_6"] = max(res["vm_6"], float(v6[~bk].max()))
                    for sd in ("L", "R"):
                        res["side"] = max(res["side"], abs(sum(R.get(n, 0.0) for n in node_sets["side_" + sd])))
                        res["V"] = max(res["V"], abs(sum(R.get(n, 0.0) for n in node_sets["V_" + sd])))
                    # chord: simply supported in-plane beam between the side-strip inner faces, nodal top-edge reactions as loads
                    tops = sorted((p_[0, n], R.get(n, 0.0)) for n in node_sets["top"])
                    Ftop = [(y, f) for y, f in tops if abs(y) < y_ch]
                    end_f = [(y, f) for y, f in tops if abs(y) >= y_ch]           # reactions at the strip faces go straight to the strips
                    Rb = sum(f * (y + y_ch) for y, f in Ftop) / (2 * y_ch)
                    Ra = sum(f for _, f in Ftop) - Rb
                    for yq in np.linspace(-y_ch, y_ch, 201):
                        Mq = Ra * (yq + y_ch) - sum(f * (yq - y) for y, f in Ftop if y < yq)
                        res["chord_M"] = max(res["chord_M"], abs(Mq))
                    res["chord_V"] = max(res["chord_V"], abs(Ra) + sum(abs(f) for y, f in end_f if y < 0),
                                         abs(Rb) + sum(abs(f) for y, f in end_f if y > 0))
                    for sg in (1, -1):
                        fb = [f for y, f in tops if y_in - 1e-6 <= sg * y <= HW + 1e-6]
                        res["top_bk_mean"] = max(res["top_bk_mean"], abs(sum(fb)) / (HW - y_in))
                        res["chord_line"] = max(res["chord_line"], max(abs(f) for f in fb) / (h if h else 1.0))
        # base rotational stiffness: unit moment on the left tie
        Hm = U[(1, "M")]
        wn = Hm["wn"]
        Y, Z = m.p
        outer = (Y >= ty1 - tt) & (Y <= ty1) & (Z >= tz0) & (Z <= tz1)
        inner = (Y >= ty0) & (Y <= ty0 + tt) & (Z >= tz0) & (Z <= tz1)
        theta = (wn[outer].mean() - wn[inner].mean()) / (by - tt)
        res["k_nmm_rad"] = float(1.0 / theta)
        res["n_el"] = int(m.t.shape[1])
        return res

    t_cat = TOWBASE_T_CAT
    chord_cat = [(b_, t_) for t_ in (8.0, 10.0, 12.0, 15.0, 20.0) for b_ in (60.0, 80.0, 100.0, 120.0, 140.0)]
    h_screen, h_conf = 6.0, 4.0
    allow = lambda t_mm: UMAX * FY(t_mm) / 1.5
    L_side = ZT - (ZK + t6 * (HW - t6) / HW)                  # backing height at the side strip (V inner face to the chord, approx.)
    zvi = lambda y: ZB + abs(y) * (ZK - ZB) / HW + t6 * math.hypot(HW, ZK - ZB) / HW

    def welds_and_ends(r, tb, b_f, t_f):
        h_side = (ZT - t_f) - zvi(HW - t6)
        L_v = math.hypot((HW - t6) - y_in, zvi(HW - t6) - zvi(y_in))
        u = {}
        thr = {}
        for nm, F_, L_, tmax in (("backing_to_side_strip", r["side"], h_side, min(tb, t6)), ("backing_to_V_plate", r["V"], L_v, min(tb, t6)),
                                 ("chord_end_to_side_strip", r["chord_V"], b_f, min(t_f, t6)),
                                 ("chord_to_end_plate_and_backing", r["top_bk_mean"] * (HW - y_in), HW - y_in, min(t_f, t6))):
            for a in (3.0, 4.0, 5.0, 6.0, 8.0):
                if a > 0.7 * tmax + 1e-9:
                    a = None
                    break
                uu = weld_u(F_ / (2 * a * L_)) if nm != "chord_end_to_side_strip" else weld_u(0.0, F_ / (2 * a * L_))
                if uu <= UMAX + 1e-12:
                    break
            u[nm] = uu if a else 9.9
            thr[nm] = a
        u["side_strip_end_axial"] = (r["side"] + r["chord_V"]) / (P["pan_side_drop_m"] * 1000 * t6) / (FY(t6) / 1.5)
        u["V_plate_end_axial"] = r["V"] / L_v / t6 / (FY(t6) / 1.5)
        return u, thr, dict(h_side_mm=round(h_side, 1), L_V_mm=round(L_v, 1))

    sel, tried = None, []
    for tb in t_cat:
        r = evaluate(tb, h_screen)
        ok_plate = r["vm_b"] <= allow(tb) + 1e-9 and r["vm_6"] <= allow(t6) + 1e-9
        tried.append(dict(t_mm=tb, h_mm=h_screen, vm_backing_mpa=round(r["vm_b"], 1), vm_6mm_mpa=round(r["vm_6"], 1), plate_ok=ok_plate))
        if not ok_plate:
            continue
        r4_ = evaluate(tb, h_conf)
        ok4 = r4_["vm_b"] <= allow(tb) + 1e-9 and r4_["vm_6"] <= allow(t6) + 1e-9
        tried[-1]["confirm_h4"] = dict(vm_backing_mpa=round(r4_["vm_b"], 1), vm_6mm_mpa=round(r4_["vm_6"], 1), ok=ok4)
        if not ok4:
            continue
        rr = dict(r4_)                                                           # design values: the finer mesh
        for k_ in ("side", "V", "chord_M", "chord_V", "top_bk_mean"):
            rr[k_] = max(r[k_], r4_[k_])
        csel, cbest = None, None
        for b_f, t_f in sorted(chord_cat, key=lambda c: c[0] * c[1]):
            W_ = t_f * b_f ** 2 / 6
            s_ = rr["chord_M"] / W_
            ta_ = 1.5 * rr["chord_V"] / (t_f * b_f)
            uc = math.sqrt(s_ ** 2 + 3 * ta_ ** 2) / allow(t_f)
            uw, thr, geo = welds_and_ends(rr, tb, b_f, t_f)
            mx_ = max([uc * UMAX] + list(uw.values()))
            if cbest is None or mx_ < cbest[0]:
                cbest = (mx_, b_f, t_f, round(uc * UMAX, 3), {k_: round(v_, 3) for k_, v_ in uw.items()}, thr)
            if uc <= 1.0 + 1e-9 and max(uw.values()) <= UMAX + 1e-9:
                csel = (b_f, t_f, uc * UMAX, uw, thr, geo)
                break
        if csel is None:
            tried[-1]["note"] = "plate passes; no catalogue chord / weld / strip end passes"
            tried[-1]["best_chord_set"] = dict(b_t_mm=[cbest[1], cbest[2]], chord_util=cbest[3], utils=cbest[4], throats=cbest[5],
                                               reactions_n=dict(side=round(rr["side"]), V=round(rr["V"]), chord_V=round(rr["chord_V"]),
                                                                chord_M=round(rr["chord_M"]), top_mean=round(rr["top_bk_mean"], 1)))
            continue
        sel = (tb, r, r4_, rr, csel)
        break
    if sel is None:
        return dict(ok=False, tried=tried, note="no catalogue backing passes")
    tb, r6, r4_, rr, (b_f, t_f, uc, uw, thr, geo) = sel
    r8 = evaluate(tb, 8.0)
    k_fe = rr["k_nmm_rad"] / 1e6
    utils = dict(backing=round(rr["vm_b"] / allow(tb) * UMAX, 4), end_plate_6mm=round(rr["vm_6"] / allow(t6) * UMAX, 4), chord=round(uc, 4),
                 **{k_: round(v_, 4) for k_, v_ in uw.items()})
    out = dict(
        ok=True, backing_t_mm=tb, backing_y_in_mm=y_in, chord_mm=[b_f, t_f], weld_throats_mm=thr, geometry=geo,
        utils=utils, util_max=max(utils.values()),
        vm_backing_mpa=dict(h8=round(r8["vm_b"], 1), h6=round(r6["vm_b"], 1), h4=round(r4_["vm_b"], 1)),
        vm_backing_incl_knee_corner_mpa=dict(h8=round(r8["vm_b_all"], 1), h6=round(r6["vm_b_all"], 1), h4=round(r4_["vm_b_all"], 1)),
        vm_end_plate_6mm_mpa=dict(h8=round(r8["vm_6"], 1), h6=round(r6["vm_6"], 1), h4=round(r4_["vm_6"], 1)),
        allowable_mpa=dict(backing=round(allow(tb), 1), end_plate_6mm=round(allow(t6), 1), basis="0.8 x fy(t) / 1.5 (EN 10025-2 fy by thickness)"),
        governing_case=rr["governing"], governing_point_yz_mm=rr["at_b"],
        reactions_n=dict(side_edge=round(rr["side"], 1), V_edge_backing=round(rr["V"], 1), chord_end=round(rr["chord_V"], 1),
                         top_edge_backing_mean_n_per_mm=round(rr["top_bk_mean"], 2), chord_moment_nmm=round(rr["chord_M"], 1)),
        equilibrium_max_rel_error=float("%.3g" % max(r8["eq"], r6["eq"], r4_["eq"])),
        k_base_knm_rad=dict(h8=round(r8["k_nmm_rad"] / 1e6, 1), h6=round(r6["k_nmm_rad"] / 1e6, 1), h4=round(r4_["k_nmm_rad"] / 1e6, 1)),
        k_base_design_knm_rad=round(min(r8["k_nmm_rad"], r6["k_nmm_rad"], r4_["k_nmm_rad"]) / 1e6, 1),
        mesh_elements=dict(h8=r8["n_el"], h6=r6["n_el"], h4=r4_["n_el"]), tried=tried,
        n_load_cases=len(cases) * 4,
        model="Kirchhoff plate (scikit-fem Argyris), pentagon end plate with simply supported V edges, side edges and top edge (top chord); "
              "backing region |Y| >= y_in at the backing thickness, 6 mm plate elsewhere; tie wall stresses from the portal base actions "
              "(FIXED and SPRING bases, every case, each tie moment with both signs) as footprint pressure; selection on the h = 6 mm mesh, "
              "confirmed on h = 4 mm; design values = h = 4 mm (reactions: max of h 6 / 4)",
        exclusions="backing stress outside one backing thickness from the two 102.9 deg simply supported knee corners (Kirchhoff "
                   "singularity; the corner force is in the side-edge and V-edge reactions)",
        welds="double fillets: backing to side strip (height to the chord) and to the V plate (V-edge length), chord ends to the side strips "
              "(longitudinal shear), chord to the end plate and backing (top-edge reaction over the backing width); throat <= 0.7 x the "
              "thinner part; mean force over each weld line (short welds); EN 1993-1-8 4.5.3.2; tie-to-backing all-round weld: "
              "structural.json rear_tow_frame weld_tie_hull",
        not_covered="the side strip and V plate beyond their end sections (the tow pull continues into the pan in-plane), the stitch welds "
                    "of the ties to the bay side walls (not credited), lamellar tearing other than by the Z35 quality, fatigue")
    return out


def vplate_seat_check(SP, ST, E):
    """Owner decision 2: hull V plate at the module-mount seats, local plate bending. One V plate (outer surface, x along the vehicle,
    s along the slope from the keel to the knee), simply supported along the keel fold, the knee fold and the pan end plates (ASSUMED
    local plate-field supports); all four mounts of one module loaded together with the per-mount loads of structural.json
    module_mounts (equal share; LAT = 2 g x GROSS on one module + 1 g, the owner's design case), resolved at the bolt-group centroid
    into the force normal to the plate and the two plate moments, applied as a linear pressure over the 25 mm seat (seat + V plate
    stack, non-composite); every moment with both signs. Evaluated without a doubler and with doublers inside the pan (|Y| from the
    under-floor bay + 10 mm to the knee, seat length + 2 x dx), V-plate and doubler layer stresses outside 2 x 6 mm of the seat and
    doubler corners (and the unexcluded peak). Knee-fold demand: the knee reactions against the side strip as a simply supported
    in-plane beam (80 x 6 mm) between the end plates."""
    from skfem import MeshTri
    P = SP["params"]
    MMJ = ST["chassis"]["module_mounts"]
    d = MMJ["design"]
    HW = (P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]) * 1000
    dz = P["floor_pan_m"] * 1000 - P["pan_side_drop_m"] * 1000
    th = math.atan2(dz, HW)
    cth, sth = math.cos(th), math.sin(th)
    S_V = math.hypot(HW, dz)
    t6 = P["pan_t_mm"]
    t_wall = P["wall_steel_mm"] / 1000 + P["liner_mm"] / 1000 + P["wall_stiffener_m"]
    XE = ((P["cap_len"] + 2 * t_wall) / 2 - P["pan_t_mm"] / 1000) * 1000
    XM = [x * 1000 for x in MMJ["x_m"]]
    BX = d["box_bx_mm"]
    s0, s1 = d["y_seat_m"][0] * 1000 / cth, d["y_seat_m"][1] * 1000 / cth
    yb, zb = [v * 1000 for v in d["bolt_centroid_yz_m"]]
    ly, lz = [v * 1000 for v in MMJ["load_point_yz_m"]]
    ry, rz = (ly - yb) / 1000, (lz - zb) / 1000
    s_d0 = 333.0 / cth                                                       # doubler inner edge |Y| 0.333 (bays end at 0.323 + 10)
    ts = d["seat_t_mm"]
    loads = []
    for cn, (Fx, Fy, Fz) in MMJ["loads_per_mount_n"].items():
        Mx, My, Mz = ry * Fz - rz * Fy, rz * Fx, -ry * Fx                    # N m about the bolt centroid
        Fin = Fz * cth - Fy * sth
        Ms = My * cth + Mz * sth
        for sx_ in (1, -1):
            for ss_ in (1, -1):
                loads.append((cn, Fin, sx_ * abs(Mx) * 1000, ss_ * abs(Ms) * 1000))
        if Fy:
            Fin2 = Fz * cth + Fy * sth
            for sx_ in (1, -1):
                for ss_ in (1, -1):
                    loads.append((cn + "-", Fin2, sx_ * abs(ry * Fz + rz * Fy) * 1000, ss_ * abs(Ms) * 1000))

    def mesh(dx_d, hf=8.0, hc=40.0):
        xb = [-XE, XE]
        for xm in XM:
            xb += [xm - BX / 2 - dx_d, xm - BX / 2, xm, xm + BX / 2, xm + BX / 2 + dx_d]
        xb = sorted(set(min(max(v, -XE), XE) for v in xb))
        xs = [xb[0]]
        for a, b in zip(xb[:-1], xb[1:]):
            near = any(abs((a + b) / 2 - xm) < BX / 2 + dx_d + 1 for xm in XM)
            n = max(1, int(math.ceil((b - a) / (hf if near else hc) - 1e-9)))
            xs += list(np.linspace(a, b, n + 1)[1:])
        sb = sorted(set([0.0, s_d0, s0, s1, S_V]))
        ss = [0.0]
        for a, b in zip(sb[:-1], sb[1:]):
            n = max(1, int(math.ceil((b - a) / (hf if a >= s_d0 - 1e-9 else hc) - 1e-9)))
            ss += list(np.linspace(a, b, n + 1)[1:])
        return MeshTri.init_tensor(np.array(xs), np.array(ss))

    A_s, Ix, Is, sc = BX * (s1 - s0), BX * (s1 - s0) ** 3 / 12, (s1 - s0) * BX ** 3 / 12, (s0 + s1) / 2

    def run(td, dx_d):
        m = mesh(dx_d)
        in_d = lambda x, s: np.any([(np.abs(x - xm) <= BX / 2 + dx_d) & (s >= s_d0) for xm in XM], axis=0) if td else np.zeros_like(x, bool)
        in_s = lambda x, s: np.any([(np.abs(x - xm) <= BX / 2) & (s >= s0) & (s <= s1) for xm in XM], axis=0)
        S = kp_setup(m, lambda x, s: (t6 ** 3 + np.where(in_d(x, s), td, 0.0) ** 3 + np.where(in_s(x, s), ts, 0.0) ** 3) ** (1 / 3),
                     m.boundary_facets(), E, intorder=7)
        U = {}
        for kind in ("F", "Mx", "Ms"):
            def pf(x, s, kind=kind):
                p = 0 * x
                for xm in XM:
                    ins = (np.abs(x - xm) <= BX / 2) & (s >= s0) & (s <= s1)
                    v = 1.0 / A_s if kind == "F" else ((s - sc) / Ix if kind == "Mx" else (x - xm) / Is)
                    p = p + np.where(ins, v, 0.0)
                return p
            U[kind] = kp_solve(S, kp_load(S, pf))
        X = S["ib"].global_coordinates().value
        corners = [(xm + sx * BX / 2, s_) for xm in XM for sx in (1, -1) for s_ in (s0, s1)]
        if td:
            corners += [(xm + sx * (BX / 2 + dx_d), s_d0) for xm in XM for sx in (1, -1)]
        far = np.ones(X[0].shape, bool)
        for cx, cs in corners:
            far &= np.hypot(X[0] - cx, X[1] - cs) > 2 * t6
        dmask = in_d(X[0], X[1])
        kn = [n for n in U["F"]["R"] if abs(m.p[1, n] - S_V) < 1e-6]
        out = dict(v6=0.0, v6_all=0.0, vd=0.0, case=None, knee_max_n=0.0, knee_M_nmm=0.0)
        for cn, Fin, Mx, Ms in loads:
            H = Fin * U["F"]["H"] + Mx * U["Mx"]["H"] + Ms * U["Ms"]["H"]
            v6 = layer_vm(E, H[0, 0], H[1, 1], H[0, 1], t6)
            vf = float(v6[far].max())
            if vf > out["v6"]:
                out.update(v6=vf, case="%s (F_n %.0f N, M %.0f / %.0f N m)" % (cn, Fin, Mx / 1000, Ms / 1000))
            out["v6_all"] = max(out["v6_all"], float(v6.max()))
            if td:
                vd = layer_vm(E, H[0, 0], H[1, 1], H[0, 1], td)
                out["vd"] = max(out["vd"], float(vd[dmask & far].max()))
            # knee reactions: side strip as an in-plane beam between the end plates (vertical share 1/cos(12.9) ~ the normal force)
            Rk = sorted((m.p[0, n], Fin * U["F"]["R"][n] + Mx * U["Mx"]["R"][n] + Ms * U["Ms"]["R"][n]) for n in kn)
            Ra = sum(f * (XE - x) for x, f in Rk) / (2 * XE)
            Mmax = max(abs(Ra * (xq + XE) - sum(f * (xq - x) for x, f in Rk if x < xq)) for xq in np.linspace(-XE, XE, 401))
            out["knee_max_n"] = max(out["knee_max_n"], abs(sum(f for _, f in Rk)))
            out["knee_M_nmm"] = max(out["knee_M_nmm"], Mmax)
        return out

    allow6 = UMAX * FY(t6) / 1.5
    rows = []
    for td, dx in ((0.0, 0.0), (10.0, 100.0), (20.0, 100.0), (30.0, 200.0)):
        r = run(td, dx)
        W_strip = t6 * (P["pan_side_drop_m"] * 1000) ** 2 / 6
        rows.append(dict(doubler_t_mm=td, doubler_dx_mm=dx, util_v_plate=round(r["v6"] / allow6 * UMAX, 3),
                         util_v_plate_incl_corners=round(r["v6_all"] / allow6 * UMAX, 3),
                         util_doubler=round(r["vd"] / (UMAX * FY(td) / 1.5) * UMAX, 3) if td else None,
                         vm_v_plate_mpa=round(r["v6"], 1), vm_doubler_mpa=round(r["vd"], 1) if td else None, governing=r["case"],
                         knee_reaction_sum_n=round(r["knee_max_n"], 1), knee_strip_util=round(r["knee_M_nmm"] / W_strip / (FY(t6) / 1.5), 2)))
    passing = [rw for rw in rows if rw["util_v_plate"] <= UMAX + 1e-9 and (rw["util_doubler"] or 0.0) <= UMAX + 1e-9]
    return dict(ok=bool(passing), rows=rows, allowable_mpa=round(allow6, 1),
                design_case="LAT: 2 g x GROSS lateral on ONE module + 1 g vertical, equal share of its 4 mounts (owner: conservative design "
                            "case kept); also V (3 g x load per track) and LONG (braking / towing) with both moment signs",
                local_actions_per_mount=dict(ry_m=round(ry, 4), rz_m=round(rz, 4), seat_mm=[BX, round(s1 - s0, 1)], seat_s_mm=[round(s0, 1), round(s1, 1)]),
                model="Kirchhoff plate (scikit-fem Argyris), one V plate %.0f x %.1f mm (end plates x keel-to-knee), simply supported on all four "
                      "edges (keel and knee folds and end plates ASSUMED as supports), 4 seats loaded" % (2 * XE, S_V),
                verdict=("PASS with the lightest passing doubler" if passing else
                         "FAIL: the 6 mm V plate cannot carry the mount moments in local bending; doublers up to 30 mm do not close it "
                         "(the moment moves to the doubler edges and corners). The knee fold that the local model takes as a support would "
                         "itself need the side strip (80 x 6 mm, top edge free) to carry the knee reactions as a beam between the end "
                         "plates: knee_strip_util. Closure needs a hull hard point at each mount (for example transverse web frames in the "
                         "pan at the mount stations, or a closed longitudinal box at the knee), i.e. a hull pan structural design: owner "
                         "decision"),
                not_covered="the pan's global load path (pads, frames) is not designed in this package")


# --------------------------------------------------------------------------
# HULL HARD POINTS (owner decision on D-49): knee box + bulkheads + tapped bolting blocks (calc.py hull_hard_points geometry)
# --------------------------------------------------------------------------
HP_CAT = dict(top=[6.0, 8.0, 10.0, 12.0], web=[6.0, 8.0, 10.0], bulkhead=[6.0, 8.0, 10.0], block=[20.0, 25.0, 30.0], liner=[0.0, 6.0, 8.0])
WELD_CAT = [3.0, 4.0, 5.0, 6.0, 8.0]
EPS355 = math.sqrt(235.0 / 355.0)
# M16 x 2 internal thread stripping (Machinery's Handbook, shear area of the internal thread):
# A_n = pi n L_e d_min [1 / (2 n) + 0.57735 (d_min - E_n,max)], n = 1 / pitch; ISO 965 6g / 6H: external major diameter min
# 15.682 mm, internal pitch diameter max 14.913 mm; engaged length = block thickness - 1 pitch (entry chamfer); resistance
# A_n fu / (sqrt(3) gamma_M2). Rule: stripping resistance >= FtRd / 0.8 (the bolt, not the block thread, governs).
THR = dict(pitch=2.0, d_min=15.682, E_max=14.913)


def thin_section(walls, n=200):
    """Thin-walled single closed cell (mid-line polygon, walls ((y0, z0), (y1, z1), t) in order): area, centroid, second moments,
    closed-cell shear flows for unit shear forces (cut at the start of wall 0, closing flow from the zero-twist condition), shear
    centre, enclosed area, St Venant J = 4 A^2 / oint ds/t. Units mm. Validated in hull_hard_points_check on a rectangular tube."""
    pts, ds, ts, wid, tan = [], [], [], [], []
    for k, ((y0, z0), (y1, z1), t) in enumerate(walls):
        L = math.hypot(y1 - y0, z1 - z0)
        for i in range(n):
            f = (i + 0.5) / n
            pts.append((y0 + f * (y1 - y0), z0 + f * (z1 - z0)))
            ds.append(L / n); ts.append(t); wid.append(k); tan.append(((y1 - y0) / L, (z1 - z0) / L))
    p, ds, ts, wid, tan = np.array(pts), np.array(ds), np.array(ts), np.array(wid), np.array(tan)
    dA = ds * ts
    A = dA.sum()
    yc, zc = (p[:, 0] * dA).sum() / A, (p[:, 1] * dA).sum() / A
    y, z = p[:, 0] - yc, p[:, 1] - zc
    Syy, Szz, Syz = (y * y * dA).sum(), (z * z * dA).sum(), (y * z * dA).sum()
    poly = [w[0] for w in walls]
    Aenc = 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))))
    oint = (ds / ts).sum()
    M2 = np.array([[Syz, Szz], [Syy, Syz]])

    def grad(My_, Mz_):          # sigma = a y + b z; My = int z sigma dA, Mz = -int y sigma dA (moment vector on the +x face)
        return np.linalg.solve(M2, [My_, -Mz_])

    def flow(ab):
        a, b = ab
        g = (a * y + b * z) * dA
        q = -np.cumsum(g) + 0.5 * g
        q = q - (q * ds / ts).sum() / oint
        F = np.array([(q * ds * tan[:, 0]).sum(), (q * ds * tan[:, 1]).sum()])
        return q, F, (q * ds * (y * tan[:, 1] - z * tan[:, 0])).sum()
    qz, Fz_, Mzq = flow(grad(1.0, 0.0))
    qy, Fy_, Myq = flow(grad(0.0, 1.0))
    return dict(A=A, yc=yc, zc=zc, Syy=Syy, Szz=Szz, Syz=Syz, Aenc=Aenc, J=4 * Aenc ** 2 / oint, y=y, z=z, ts=ts, wid=wid, grad=grad,
                qVz=qz / Fz_[1], qVy=qy / Fy_[0], y_sc=yc + Mzq / Fz_[1], z_sc=zc - Myq / Fy_[0], pts=p)


def weld_group_u(lines, F, T, a, n_fillets):
    """Elastic weld group (lines (y0, z0, y1, z1) in one plane, throat a, n_fillets per line): in-plane force F = (Fy, Fz) through the
    group centroid + torque T; max resultant line force; utilisation = max over the two orientations (force normal to the weld line,
    resolved at 45 deg on the throat, or along it) by the EN 1993-1-8 4.5.3.2 directional method."""
    L = [math.hypot(y1 - y0, z1 - z0) for y0, z0, y1, z1 in lines]
    Lt = sum(L)
    yc = sum(l * (y0 + y1) / 2 for l, (y0, z0, y1, z1) in zip(L, lines)) / Lt
    zc = sum(l * (z0 + z1) / 2 for l, (y0, z0, y1, z1) in zip(L, lines)) / Lt
    Ip = 0.0
    for l, (y0, z0, y1, z1) in zip(L, lines):
        my, mz = (y0 + y1) / 2 - yc, (z0 + z1) / 2 - zc
        Ip += l ** 3 / 12 + l * (my * my + mz * mz)
    fmax = 0.0
    for y0, z0, y1, z1 in lines:
        for yy, zz in ((y0, z0), (y1, z1)):
            fy = F[0] / Lt - T * (zz - zc) / Ip
            fz = F[1] / Lt + T * (yy - yc) / Ip
            fmax = max(fmax, math.hypot(fy, fz))
    st = fmax / (n_fillets * a)
    return max(weld_u(st), weld_u(0.0, st)), fmax, dict(L_total_mm=round(Lt, 1), Ip_mm3=round(Ip, 1), centroid_yz_mm=[round(yc, 1), round(zc, 1)])


def hp_cells(XM, BX, x_r, x_f, t_bh):
    """Per station: (aft face, fore face) of the block cell (the bulkhead faces towards the block) and the bulkhead planes (centre x)
    where the station actions enter the box; the front station's fore bulkhead is the front end plate (x_f) and the rear station's aft
    one the tow-base backing + rear closure block (face x_r) when a separate bulkhead would leave < 50 mm to them (block runs on to
    the end support; that half of the station actions goes straight into it)."""
    cells, planes = [], []
    for xm in XM:
        xa, xf = xm - BX / 2, xm + BX / 2
        pa, pf = xa - t_bh / 2, xf + t_bh / 2
        if x_f - (xf + t_bh) < 50.0:
            xf, pf = x_f, x_f
        if (xa - t_bh) - x_r < 50.0:
            xa, pa = x_r, x_r
        cells.append((xa, xf))
        planes.append((pa, pf))
    return cells, planes


def hp_fe(SP, ST, E, G, t_blk, h, hc=40.0):
    """D-49 V-plate check with the hard points: one V plate (x along the vehicle, s along the slope from the keel), domain keel to the
    side-strip inner face (the knee support is now the knee box corner) and end plate to end plate; simple supports on the domain edges,
    along the inner web's box-side face (box x range) and along every bulkhead / closure face from the web to the side strip
    (EXACT simple supports, kp_setup). Block cells (bulkhead to bulkhead, web to side strip) with the block on the V plate, seat
    footprints with the 25 mm seat: non-composite stack (sum of t^3). Loads: the D-49 seat loads of vplate_seat_check (unchanged
    design case: every case, both moment signs, all 4 seats). Returns the V-plate and block layer stresses (outside 2 x 6 mm of every
    seat / cell / support-line corner, and unexcluded), per x bin (each cell, the rest)."""
    from skfem import MeshTri
    P = SP["params"]
    MMJ = ST["chassis"]["module_mounts"]
    d = MMJ["design"]
    HW = (P["track_inner_gap_m"] / 2 - P["pan_band_gap_m"]) * 1000
    dz = P["floor_pan_m"] * 1000 - P["pan_side_drop_m"] * 1000
    th = math.atan2(dz, HW)
    cth, sth = math.cos(th), math.sin(th)
    t6 = P["pan_t_mm"]
    XE = 1000 * G["x_m"][1]                                                      # front end-plate inner face (pan end plates at +-XE)
    s_k = G["side_strip_inner_y_m"] * 1000 / cth
    s_w = G["cell_y_m"][0] * 1000 / cth
    x_r = G["x_m"][0] * 1000
    XM = [x * 1000 for x in MMJ["x_m"]]
    BX = d["box_bx_mm"]
    s0, s1 = d["y_seat_m"][0] * 1000 / cth, d["y_seat_m"][1] * 1000 / cth
    yb, zb = [v * 1000 for v in d["bolt_centroid_yz_m"]]
    ly, lz = [v * 1000 for v in MMJ["load_point_yz_m"]]
    ry, rz = (ly - yb) / 1000, (lz - zb) / 1000
    ts = d["seat_t_mm"]
    cells, _ = hp_cells(XM, BX, x_r, XE, G["t_mm"]["bulkhead"])
    loads = []
    for cn, (Fx, Fy, Fz) in MMJ["loads_per_mount_n"].items():
        Mx, My, Mz = ry * Fz - rz * Fy, rz * Fx, -ry * Fx
        Fin = Fz * cth - Fy * sth
        Ms = My * cth + Mz * sth
        for sx_ in (1, -1):
            for ss_ in (1, -1):
                loads.append((cn, Fin, sx_ * abs(Mx) * 1000, ss_ * abs(Ms) * 1000))
        if Fy:
            Fin2 = Fz * cth + Fy * sth
            for sx_ in (1, -1):
                for ss_ in (1, -1):
                    loads.append((cn + "-", Fin2, sx_ * abs(ry * Fz + rz * Fy) * 1000, ss_ * abs(Ms) * 1000))
    tl = G["t_mm"]["liner"]
    zf_, zr_ = [v * 1000 for v in G["liner"]["x_front_m"]], [v * 1000 for v in G["liner"]["x_rear_m"]]
    xb = [-XE, XE, x_r] + ([zf_[0], zr_[1]] if tl > 0 else [])
    for xm, (xa, xf) in zip(XM, cells):
        xb += [xa, xm - BX / 2, xm, xm + BX / 2, xf]
    xb = sorted(set(round(v, 6) for v in xb if -XE <= v <= XE))
    xs = [xb[0]]
    for a, b in zip(xb[:-1], xb[1:]):
        near = any(xa - 60 < (a + b) / 2 < xf + 60 for xa, xf in cells)
        n = max(1, int(math.ceil((b - a) / (h if near else hc) - 1e-9)))
        xs += list(np.linspace(a, b, n + 1)[1:])
    sb = sorted(set([0.0, s_w, s0, s1, s_k]))
    ss = [0.0]
    for a, b in zip(sb[:-1], sb[1:]):
        n = max(1, int(math.ceil((b - a) / (h if a >= s_w - 1e-9 else hc) - 1e-9)))
        ss += list(np.linspace(a, b, n + 1)[1:])
    m = MeshTri.init_tensor(np.array(xs), np.array(ss))
    fx, fs = m.p[:, m.facets][0], m.p[:, m.facets][1]
    on = lambda arr, v: np.all(np.abs(arr - v) < 1e-6, axis=0)
    sup = set(m.boundary_facets().tolist())
    sup |= set(np.where(on(fs, s_w) & np.all(fx >= x_r - 1e-6, axis=0))[0].tolist())                 # inner web (box x range)
    for xa, xf in cells:
        for xv in (xa, xf):
            if abs(abs(xv) - XE) > 1e-6:
                sup |= set(np.where(on(fx, xv) & np.all(fs >= s_w - 1e-6, axis=0))[0].tolist())       # bulkheads / closure
    in_blk = lambda x, s: np.any([(x >= xa) & (x <= xf) & (s >= s_w) for xa, xf in cells], axis=0)
    in_seat = lambda x, s: np.any([(np.abs(x - xm) <= BX / 2) & (s >= s0) & (s <= s1) for xm in XM], axis=0)
    in_lin = lambda x, s: (tl > 0) & (s >= s_w) & (((x >= zf_[0]) & (x <= zf_[1])) | ((x >= zr_[0]) & (x <= zr_[1])))
    tf = lambda x, s: (t6 ** 3 + np.where(in_lin(x, s), tl, 0.0) ** 3 + np.where(in_blk(x, s), t_blk, 0.0) ** 3
                       + np.where(in_seat(x, s), ts, 0.0) ** 3) ** (1 / 3)
    S = kp_setup(m, tf, np.array(sorted(sup)), E, intorder=7)
    A_s, Ix, Is, sc = BX * (s1 - s0), BX * (s1 - s0) ** 3 / 12, (s1 - s0) * BX ** 3 / 12, (s0 + s1) / 2
    U = {}
    for kind in ("F", "Mx", "Ms"):
        def pf(x, s, kind=kind):
            p = 0 * x
            for xm in XM:
                ins = (np.abs(x - xm) <= BX / 2) & (s >= s0) & (s <= s1)
                v = 1.0 / A_s if kind == "F" else ((s - sc) / Ix if kind == "Mx" else (x - xm) / Is)
                p = p + np.where(ins, v, 0.0)
            return p
        U[kind] = kp_solve(S, kp_load(S, pf))
    X = S["ib"].global_coordinates().value
    corners = [(xm + sx * BX / 2, s_) for xm in XM for sx in (1, -1) for s_ in (s0, s1)]
    corners += [(xv, s_) for xa, xf in cells for xv in (xa, xf) for s_ in (s0, s1, s_w, s_k)]
    far = np.ones(X[0].shape, bool)
    for cx, cs in corners:
        far &= np.hypot(X[0] - cx, X[1] - cs) > 2 * t6
    bmask = in_blk(X[0], X[1])
    bins = [(xa, xf) for xa, xf in cells]
    binmask = [(X[0] >= xa) & (X[0] <= xf) for xa, xf in bins]
    rest = ~np.any(binmask, axis=0)
    out = dict(v6=0.0, v6_all=0.0, vb=0.0, vb_all=0.0, case=None, at=None, case_b=None, at_b=None, eq=0.0,
               v6_bins=[0.0] * len(bins), v6_rest=0.0)
    for cn, Fin, Mx, Ms in loads:
        H = Fin * U["F"]["H"] + Mx * U["Mx"]["H"] + Ms * U["Ms"]["H"]
        v6 = layer_vm(E, H[0, 0], H[1, 1], H[0, 1], t6)
        vf = float(v6[far].max())
        if vf > out["v6"]:
            i = np.unravel_index(np.argmax(np.where(far, v6, 0)), v6.shape)
            out.update(v6=vf, case="%s (F_n %.0f N, M %.0f / %.0f N m)" % (cn, Fin, Mx / 1000, Ms / 1000),
                       at=[round(float(X[0][i]), 1), round(float(X[1][i] * cth), 1)])
        out["v6_all"] = max(out["v6_all"], float(v6.max()))
        for k, bm in enumerate(binmask):
            out["v6_bins"][k] = max(out["v6_bins"][k], float(np.where(bm & far, v6, 0).max()))
        out["v6_rest"] = max(out["v6_rest"], float(np.where(rest & far, v6, 0).max()))
        vb = layer_vm(E, H[0, 0], H[1, 1], H[0, 1], t_blk)
        vbf = float(np.where(bmask & far, vb, 0).max())
        if vbf > out["vb"]:
            i = np.unravel_index(np.argmax(np.where(bmask & far, vb, 0)), vb.shape)
            out.update(vb=vbf, case_b=cn, at_b=[round(float(X[0][i]), 1), round(float(X[1][i] * cth), 1)])
        out["vb_all"] = max(out["vb_all"], float(vb[bmask].max()))
        R = sum(c * sum(U[k]["R"].values()) for c, k in ((Fin, "F"), (Mx, "Mx"), (Ms, "Ms")))
        Pt = Fin * U["F"]["P"] + Mx * U["Mx"]["P"] + Ms * U["Ms"]["P"]
        out["eq"] = max(out["eq"], abs(R - Pt) / (4 * abs(Fin) + 4 * abs(Mx) / (s1 - s0) + 4 * abs(Ms) / BX))
    out.update(n_el=int(m.t.shape[1]), cells_x_mm=[[round(a, 1), round(b, 1)] for a, b in cells], s_web_mm=round(s_w, 1), s_knee_mm=round(s_k, 1))
    return out


def hull_hard_points_check(SP, ST, E):
    """HULL HARD POINTS (owner decision on D-49). Load path: seat -> 4 x M16 10.9 threaded into the tapped bolting block -> block (on
    the V-plate inner face, welded to the two bulkheads (end stations: to a bulkhead and the end plate / tow-base backing) and to the
    web and side strip) -> bulkheads -> closed knee box (V plate, side strip, top plate, inner web) -> St Venant torsion and bending
    to the end supports (front end plate; rear: tow-base backing + rear closure block, flush faces): pinned in bending (6 mm end plates are flexible out of their plane), fixed in torsion (rigid in their
    plane), axial taken in full by the box. Each station's actions enter the box half at each bulkhead plane (the front station's fore
    half and the rear station's aft half directly at the end support). Design case unchanged (structural.json module_mounts loads:
    V, LAT = 2 g x gross on ONE module + 1 g, LONG), every sign of Fx, Fy, Fz, the same at the 4 mounts of a module.
    Checks (utilisation <= 0.8; plates vm / (fy(t) / 1.5), EN 10025-2 fy by thickness): box walls (thin-walled closed section:
    sigma from N, My, Mz with the unsymmetric bending formula; tau = (|q_Vy| + |q_Vz| + |T| / (2 A_enc)) / t, absolute sum), the V
    plate as box wall + its local plate bending (FE, hp_fe) added per x bin; wall slenderness c / t <= 42 eps (EN 1993-1-1 Table 5.2,
    class 3); block as a beam between the bulkheads under the bolt tensions (structural.py seat-plate method: b_eff = 2 m + d0) and as
    a plate (FE layer stress); block thread stripping >= FtRd / 0.8; bulkhead plate shear; welds (EN 1993-1-8 4.5.3.2 directional
    method; double fillets throat <= 0.7 x the thinner part): bulkhead to V plate, side strip and web (elastic weld group, top-plate slot
    welds NOT credited), block ends to the bulkheads (single fillet on the block top edge, elastic line), box seams (longitudinal shear
    flow; top plate single fillets from outside, web to V plate double), box ends (top plate single, web double; the V plate and side
    strip shear flow into the existing pan welds at the end plate: required throat reported). Selection: lightest catalogue set
    (top, web, bulkhead, block) passing every check on the h = 6 mm FE mesh, confirmed on h = 4 mm."""
    sys.path.insert(0, HERE)
    import calc as _calc
    P0 = SP["params"]
    MMJ = ST["chassis"]["module_mounts"]
    d = MMJ["design"]
    t6 = P0["pan_t_mm"]
    HW = (P0["track_inner_gap_m"] / 2 - P0["pan_band_gap_m"]) * 1000
    ZB = P0["ground_clearance_m"] * 1000
    ZK = ZB + P0["floor_pan_m"] * 1000 - P0["pan_side_drop_m"] * 1000
    slope = (ZK - ZB) / HW
    nz = HW / math.hypot(HW, ZK - ZB)
    zmid = lambda y: ZB + y * slope + 0.5 * t6 / nz
    zvi = lambda y: ZB + y * slope + t6 / nz
    XM = [x * 1000 for x in MMJ["x_m"]]
    BX = d["box_bx_mm"]
    sx_b, sy_b = d["bolt_sx_mm"], d["bolt_sy_mm"]
    ly, lz = [v * 1000 for v in MMJ["load_point_yz_m"]]
    FtRd = 0.9 * 1000.0 * 157.0 / GAMMA_M2
    d0 = MMJ["rules"]["bolt_d0_mm"]
    assert abs(P0["hp_block_len_m"] * 1000 - BX) < 1e-6, "calc.py hp_block_len_m %s is not the mount seat length %s mm" % (P0["hp_block_len_m"], BX)
    allow = lambda t_: FY(t_) / 1.5
    chord_under = (P0["ground_clearance_m"] + P0["floor_pan_m"]) * 1000 - P0["tow_base_chord_mm"][1]

    def counts(tbh):
        """per side: bulkheads (separate plates), those in the liner zones, blocks in the liner zones (the end stations)"""
        x_r0 = (-((P0["cap_len"] + 2 * (P0["wall_steel_mm"] / 1000 + P0["liner_mm"] / 1000 + P0["wall_stiffener_m"])) / 2 - t6 / 1000)
                + P0["tow_base_backing_t_mm"] / 1000) * 1000
        x_f0 = -x_r0 + P0["tow_base_backing_t_mm"]
        cl, pl = hp_cells(XM, BX, x_r0, x_f0, tbh)
        sep = [sum(1 for p_, x_ in zip(pl_, (x_f0, x_r0)) if abs(p_ - x_) > 1e-6) for pl_ in pl]
        return sum(sep), sep[0] + sep[-1], 2

    def liner_len(tbh):
        """end-liner lengths (front, rear) in m: from the end support to the outer face of the end station's inner bulkhead"""
        x_r0 = (-((P0["cap_len"] + 2 * (P0["wall_steel_mm"] / 1000 + P0["liner_mm"] / 1000 + P0["wall_stiffener_m"])) / 2 - t6 / 1000)
                + P0["tow_base_backing_t_mm"] / 1000) * 1000
        x_f0 = -x_r0 + P0["tow_base_backing_t_mm"]
        cl, _ = hp_cells(XM, BX, x_r0, x_f0, tbh)
        return round((x_f0 - (cl[0][0] - tbh)) / 1000, 3), round(((cl[-1][1] + tbh) - x_r0) / 1000, 3)

    def geo(tt, tw, tbh, tbk, tl):
        nb, nbl, nkl = counts(tbh)
        Pq = dict(P0, hp_top_t_mm=tt, hp_web_t_mm=tw, hp_bulkhead_t_mm=tbh, hp_block_t_mm=tbk, hp_liner_t_mm=tl, hp_liner_len_m=list(liner_len(tbh)),
                  hp_bulkheads_per_side=nb, hp_bulkheads_lined_per_side=nbl, hp_blocks_lined_per_side=nkl)
        return _calc.hull_hard_points(Pq)

    # validation of the thin-walled routine: rectangular tube 200 x 100 x 5 (mid-line), A, I, J, shear centre, max Vz flow
    _v = thin_section([((0, 0), (200, 0), 5), ((200, 0), (200, 100), 5), ((200, 100), (0, 100), 5), ((0, 100), (0, 0), 5)])
    _Iex = 2 * 200 * 5 * 50 ** 2 + 2 * 5 * 100 ** 3 / 12
    _qex = (200 * 5 * 50 / 2 + 5 * 50 * 25) / _Iex
    val = dict(case="rectangular tube 200 x 100 x 5 mm (mid-line)", A_err=abs(_v["A"] - 3000) / 3000, Szz_err=abs(_v["Szz"] - _Iex) / _Iex,
               J_err=abs(_v["J"] - 4 * 20000 ** 2 / 120) / (4 * 20000 ** 2 / 120), sc_err_mm=math.hypot(_v["y_sc"] - 100, _v["z_sc"] - 50),
               qVz_err=abs(abs(_v["qVz"]).max() - _qex) / _qex)
    assert max(val["A_err"], val["Szz_err"], val["J_err"], val["qVz_err"]) < 1e-3 and val["sc_err_mm"] < 0.1, "thin-walled section validation: %s" % val

    def beam(G):
        """knee box as a beam: pan-section bending, box torsion (variable J: end liners) and box shear flows"""
        tt, tw, tbh, tbk, tl = (G["t_mm"][k] for k in ("top", "web", "bulkhead", "block", "liner"))
        yw0, yw1 = [v * 1000 for v in G["web_y_m"]]
        ys = G["side_strip_inner_y_m"] * 1000
        z_tu, z_tp = [v * 1000 for v in G["top_z_m"]]
        x_r, x_f = [v * 1000 for v in G["x_m"]]
        L = x_f - x_r
        zone_f, zone_r = [[v * 1000 for v in G["liner"]["x_front_m"]], [v * 1000 for v in G["liner"]["x_rear_m"]]]
        lined = lambda x: tl > 0 and (zone_f[0] - 1e-6 <= x <= zone_f[1] + 1e-6 or zone_r[0] - 1e-6 <= x <= zone_r[1] + 1e-6)

        def box(tl_):
            tv = t6 + tl_
            zm = lambda y: ZB + y * slope + 0.5 * tv / nz
            yA, yB, zC = (yw0 + yw1) / 2, HW - tv / 2, z_tp - tt / 2
            walls = [((yA, zm(yA)), (yB, zm(yB)), tv), ((yB, zm(yB)), (yB, zC), tv), ((yB, zC), (yA, zC), tt), ((yA, zC), (yA, zm(yA)), tw)]
            return thin_section(walls), walls, [tv, tv, tt, tw]
        sb, walls, tws = box(0.0)
        sl, walls_l, tws_l = box(tl) if tl > 0 else (sb, walls, tws)
        names = ["V plate", "side strip", "top plate", "inner web"]
        # pan section for bending (open, both sides, no liners): V plates keel to the side-strip inner face (the inboard part, keel to
        # the web, at the EN 1993-1-5 3.2.1 effective width beta: sagging, kappa = b0 / Le, b0 = keel-to-web slope length, Le = L),
        # side strips, knee-box top plates and webs
        b0 = yw0 / nz
        kap = b0 / L
        beta = 1.0 if kap <= 0.02 else (1 / (1 + 6.4 * kap ** 2) if kap <= 0.7 else 1 / (5.9 * kap))
        segs = []
        for sg in (1, -1):
            segs += [((0.0, zmid(0.0)), (sg * yw0, zmid(yw0)), t6 * beta), ((sg * yw0, zmid(yw0)), (sg * (HW - t6), zmid(HW - t6)), t6),
                     ((sg * (HW - t6 / 2), ZK), (sg * (HW - t6 / 2), ZB + P0["floor_pan_m"] * 1000), t6),
                     ((sg * yw0, z_tp - tt / 2), (sg * ys, z_tp - tt / 2), tt), ((sg * (yw0 + yw1) / 2, zvi(yw0)), (sg * (yw0 + yw1) / 2, z_tu), tw)]
        pp, pd = [], []
        for (y0, z0), (y1, z1), t_ in segs:
            Ls = math.hypot(y1 - y0, z1 - z0)
            for i in range(200):
                f = (i + 0.5) / 200
                pp.append((y0 + f * (y1 - y0), z0 + f * (z1 - z0))); pd.append(Ls / 200 * t_)
        pp, pd = np.array(pp), np.array(pd)
        Ap = pd.sum()
        ycp, zcp = (pp[:, 0] * pd).sum() / Ap, (pp[:, 1] * pd).sum() / Ap
        yp, zp = pp[:, 0] - ycp, pp[:, 1] - zcp
        Mp = np.array([[(yp * zp * pd).sum(), (zp * zp * pd).sum()], [(yp * yp * pd).sum(), (yp * zp * pd).sum()]])
        pan = dict(A=Ap, yc=ycp, zc=zcp, Syy=float(Mp[1, 0]), Szz=float(Mp[0, 1]), Syz=float(Mp[0, 0]), beta_inboard=beta, b0=b0)
        cells, planes = hp_cells(XM, BX, x_r, x_f, tbh)
        # torsion flexibility F(x) = int dx / J (G constant)
        brk = sorted(set([x_r, x_f] + ([zone_f[0], zone_r[1]] if tl > 0 else [])))

        def Fx_(x):
            f_, a_ = 0.0, x_r
            for b_ in brk[1:]:
                if x <= a_:
                    break
                seg = min(x, b_) - a_
                if seg > 0:
                    f_ += seg / (sl["J"] if lined((a_ + min(x, b_)) / 2) else sb["J"])
                a_ = b_
            return f_
        Ftot = Fx_(x_f)
        xs = sorted(set(list(np.linspace(x_r + 1, x_f - 1, 253)) + [p_ + e for pl in planes for p_ in pl for e in (-0.5, 0.5) if x_r < p_ + e < x_f]
                        + ([v + e for v in (zone_f[0], zone_r[1]) for e in (-0.5, 0.5)] if tl > 0 else [])))
        vm_x = {k: np.zeros(len(xs)) for k in range(4)}
        res = dict(vm=[0.0] * 4, worst=[None] * 4, q_corner=[0.0] * 4, q_corner_bare=[0.0] * 4, end=dict(T=0.0, Vy=0.0, Vz=0.0), T_max=0.0,
                   q_end=0.0, end_box=dict(T=0.0, Vy=0.0, Vz=0.0), T_bare_max=0.0)
        acts = []
        for cn, F in MMJ["loads_per_mount_n"].items():
            for sxg in ((1, -1) if F[0] else (1,)):
                for syg in ((1, -1) if F[1] else (1,)):
                    for szg in ((1, -1) if F[2] else (1,)):
                        acts.append((cn, sxg * F[0], syg * F[1], szg * F[2]))
        for cn, Fx, Fy, Fz in acts:
            loads = []
            for pl in planes:
                for pp_ in pl:
                    s_ = sl if lined(pp_) else sb
                    loads.append((pp_, Fx / 2, Fy / 2, Fz / 2, ((ly - s_["y_sc"]) * Fz - (lz - s_["z_sc"]) * Fy) / 2))
            Mr_y = sum((lz - zcp) * a - (x_ - x_r) * c for x_, a, b, c, _ in loads)
            Mr_z = sum((x_ - x_r) * b - (ly - ycp) * a for x_, a, b, c, _ in loads)
            Rz_f, Ry_f = Mr_y / L, -Mr_z / L
            Tf = -sum(T_ * Fx_(x_) / Ftot for x_, _, _, _, T_ in loads)
            Tr = -sum(T_ for *_, T_ in loads) - Tf
            Nabs = sum(abs(a) for _, a, _, _, _ in loads)
            Ry_r = -sum(b for _, _, b, _, _ in loads) - Ry_f
            Rz_r = -sum(c for _, _, _, c, _ in loads) - Rz_f
            res["end"]["T"] = max(res["end"]["T"], abs(Tf), abs(Tr))
            res["end"]["Vy"] = max(res["end"]["Vy"], abs(Ry_f), abs(Ry_r))
            res["end"]["Vz"] = max(res["end"]["Vz"], abs(Rz_f), abs(Rz_r))
            for ix, x in enumerate(xs):
                s = sl if lined(x) else sb
                fr = [ld for ld in loads if ld[0] > x]
                Vy = sum(b for _, _, b, _, _ in fr) + Ry_f
                Vz = sum(c for _, _, _, c, _ in fr) + Rz_f
                My = sum((lz - zcp) * a - (x_ - x) * c for x_, a, b, c, _ in fr) - (x_f - x) * Rz_f
                Mz = sum((x_ - x) * b - (ly - ycp) * a for x_, a, b, c, _ in fr) + (x_f - x) * Ry_f
                T = sum(T_ for *_, T_ in fr) + Tf
                res["T_max"] = max(res["T_max"], abs(T))
                if not lined(x):
                    res["T_bare_max"] = max(res["T_bare_max"], abs(T))
                q = abs(Vy) * np.abs(s["qVy"]) + abs(Vz) * np.abs(s["qVz"]) + abs(T) / (2 * s["Aenc"])
                if ix in (0, len(xs) - 1):                    # box section at its ends (the end welds of the box walls)
                    res["end_box"]["T"] = max(res["end_box"]["T"], abs(T))
                    res["end_box"]["Vy"] = max(res["end_box"]["Vy"], abs(Vy))
                    res["end_box"]["Vz"] = max(res["end_box"]["Vz"], abs(Vz))
                    res["q_end"] = max(res["q_end"], float(q.max()))
                a_, b_ = np.linalg.solve(Mp, [My, -Mz])
                gy, gz = s["pts"][:, 0] - ycp, s["pts"][:, 1] - zcp
                sig = Nabs / Ap + np.abs(a_ * gy + b_ * gz)
                vm = np.sqrt(sig ** 2 + 3 * (q / s["ts"]) ** 2)
                for k in range(4):
                    mk = s["wid"] == k
                    v = float(vm[mk].max())
                    vm_x[k][ix] = max(vm_x[k][ix], v)
                    if v > res["vm"][k]:
                        res["vm"][k] = v
                        res["worst"][k] = "%s Fx %+.0f Fy %+.0f Fz %+.0f N at x %.0f mm%s: T %.2f kNm, My %.2f, Mz %.2f kNm (pan), Vy %.1f, Vz %.1f kN" % (
                            cn, Fx, Fy, Fz, x, " (lined)" if lined(x) else "", T / 1e6, My / 1e6, Mz / 1e6, Vy / 1e3, Vz / 1e3)
                    qc = max(float(q[mk][0]), float(q[mk][-1]))
                    res["q_corner"][k] = max(res["q_corner"][k], qc)
                    if not lined(x):
                        res["q_corner_bare"][k] = max(res["q_corner_bare"][k], qc)
        return dict(s=sb, s_lined=sl, names=names, tws=tws, tws_lined=tws_l, walls=walls, walls_lined=walls_l, res=res, xs=np.array(xs),
                    vm_x=vm_x, cells=cells, planes=planes, acts=acts, pan=pan, lined=lined, J=(sb["J"], sl["J"]))

    def members(G, B):
        """non-FE checks: walls (global), slenderness, block beam + thread, bulkhead shear and welds, block-end welds, seams, ends"""
        tt, tw, tbh, tbk, tl = (G["t_mm"][k] for k in ("top", "web", "bulkhead", "block", "liner"))
        s, res = B["s"], B["res"]
        u, thr, info = {}, {}, {}
        for k, nm in enumerate(B["names"]):
            u["box_wall_%s" % nm.replace(" ", "_")] = res["vm"][k] / allow(B["tws"][k])
        ys = G["side_strip_inner_y_m"] * 1000
        yw0, yw1 = [v * 1000 for v in G["web_y_m"]]
        z_tu, z_tp = [v * 1000 for v in G["top_z_m"]]
        c_V = (ys - yw1) / nz
        c_side = z_tu - zvi(ys)
        c_top = ys - yw1
        c_web = z_tu - zvi(yw1)
        sl_ = [("V_plate", c_V, t6), ("side_strip", c_side, t6), ("top_plate", c_top, tt), ("inner_web", c_web, tw)]
        if tl > 0:
            sl_.append(("liner", c_V, tl))                                     # the liner is welded at its edges only: own slenderness
        for nm, c, t_ in sl_:
            u["slenderness_%s" % nm] = (c / t_) / (42 * EPS355) * UMAX          # c/t <= 42 eps <=> util <= 0.8
        # block: beam between its supports under the tension-row bolts (structural.py seat-plate method, b_eff = 2 m + d0)
        Ft_max = 0.0
        for cn, Fx, Fy, Fz in B["acts"]:
            ry_, rz_ = ly - d["bolt_centroid_yz_m"][0] * 1000, lz - d["bolt_centroid_yz_m"][1] * 1000
            Mx = ry_ * Fz - rz_ * Fy
            My = rz_ * Fx
            Ft_max = max(Ft_max, abs(Mx) / (2 * sy_b) + abs(My) / (2 * sx_b))
        ub = 0.0
        geo_b = []
        for (xa, xf), xm in zip(B["cells"], XM):
            Lb = xf - xa
            a1, a2 = (xm - sx_b / 2) - xa, (xm + sx_b / 2) - xa
            Ra = Ft_max * ((Lb - a1) + (Lb - a2)) / Lb
            Rf = 2 * Ft_max - Ra
            M1, M2 = Ra * a1, Rf * (Lb - a2)
            be1, be2 = 2 * min(a1, Lb - a1) + d0, 2 * min(a2, Lb - a2) + d0       # b_eff = 2 m + d0 at each bolt (m to the nearer support)
            for M_, be_, R_ in ((M1, be1, Ra), (M2, be2, Rf)):
                sig = 6 * M_ / (be_ * tbk ** 2)
                tau = 1.5 * R_ / (be_ * tbk)
                ub = max(ub, math.sqrt(sig ** 2 + 3 * tau ** 2) / allow(tbk))
            geo_b.append(dict(span_mm=round(Lb, 1), bolt_from_supports_mm=[round(a1, 1), round(Lb - a2, 1)], b_eff_mm=[round(be1, 1), round(be2, 1)]))
        u["block_beam"] = ub
        Le = tbk - THR["pitch"]
        An = math.pi * (1 / THR["pitch"]) * Le * THR["d_min"] * (THR["pitch"] / 2 + 0.57735 * (THR["d_min"] - THR["E_max"]))
        Fstrip = An * FU / (math.sqrt(3) * GAMMA_M2)
        u["block_thread_stripping"] = FtRd / Fstrip * UMAX                       # <= 0.8 <=> Fstrip >= FtRd
        info["block"] = dict(Ft_max_n=round(Ft_max, 1), cells=geo_b, thread=dict(L_e_mm=Le, A_n_mm2=round(An, 1), F_strip_kn=round(Fstrip / 1000, 2),
                                                                                  FtRd_kn=round(FtRd / 1000, 2)))
        # bulkhead (each takes half a station's in-plane actions): plate shear and the 3-sided double-fillet weld group; bare cell and
        # (end stations' inner bulkheads) the lined cell
        yc0 = yw1
        cvar = [(ys, 0.0, G["areas_m2"]["bulkhead"] * 1e6)]
        if tl > 0:
            cvar.append((ys - tl, tl / nz, G["areas_m2"]["bulkhead_lined"] * 1e6))
        ubh, uw_bh, aw_bh = 0.0, None, None
        for aw in WELD_CAT:
            if aw > 0.7 * min(tbh, t6, tw, tl if tl > 0 else t6) + 1e-9:
                break
            uw = 0.0
            for yo_, dz_, A_cell in cvar:
                cell_lines = [(yc0, zvi(yc0) + dz_, yo_, zvi(yo_) + dz_), (yo_, zvi(yo_) + dz_, yo_, z_tu), (yc0, zvi(yc0) + dz_, yc0, z_tu)]
                h_min = min(z_tu - zvi(yo_) - dz_, z_tu - zvi(yc0) - dz_)
                for cn, Fx, Fy, Fz in B["acts"]:
                    L_ = [math.hypot(l[2] - l[0], l[3] - l[1]) for l in cell_lines]
                    ycg = sum(l_ * (l[0] + l[2]) / 2 for l_, l in zip(L_, cell_lines)) / sum(L_)
                    zcg = sum(l_ * (l[1] + l[3]) / 2 for l_, l in zip(L_, cell_lines)) / sum(L_)
                    T_h = ((ly - ycg) * Fz - (lz - zcg) * Fy) / 2
                    uu, fmax, wg = weld_group_u(cell_lines, (Fy / 2, Fz / 2), T_h, aw, 2)
                    uw = max(uw, uu)
                    tau_bh = abs(T_h) / (2 * A_cell * tbh) + math.hypot(Fy, Fz) / 2 / (h_min * tbh)
                    ubh = max(ubh, math.sqrt(3) * tau_bh / allow(tbh))
            if uw <= UMAX + 1e-12:
                uw_bh, aw_bh = uw, aw
                break
        u["bulkhead_plate_shear"] = ubh
        u["weld_bulkhead_to_box"] = uw_bh if uw_bh is not None else 9.9
        thr["bulkhead_to_V_plate_side_strip_web"] = aw_bh
        info["bulkhead"] = dict(weld_group=wg, top_plate_slot_welds="not credited")
        # block ends to the bulkheads: single fillet on the block top edge (length = block width), elastic line: normal force and the
        # moment about the x axis (half each end) + the couple of the moment about the slope axis (Ms / block length)
        wb = min(G["block_width_slope_m"], G["block_width_slope_lined_m"]) * 1000
        uw_bk, aw_bk = None, None
        for aw in WELD_CAT:
            if aw > 0.7 * min(tbk, tbh) + 1e-9:
                break
            uw = 0.0
            for cn, Fx, Fy, Fz in B["acts"]:
                th_ = math.atan(slope)
                ry_, rz_ = ly - d["bolt_centroid_yz_m"][0] * 1000, lz - d["bolt_centroid_yz_m"][1] * 1000
                Mx = ry_ * Fz - rz_ * Fy
                Ms = abs(rz_ * Fx * math.cos(th_)) + abs(ry_ * Fx * math.sin(th_))
                Fn = abs(Fz * math.cos(th_)) + abs(Fy * math.sin(th_))
                Lmin = min(xf - xa for xa, xf in B["cells"])
                f = (Fn / 2 + Ms / Lmin) / wb + abs(Mx) / 2 / (wb ** 2 / 6)
                uw = max(uw, weld_u(f / aw), weld_u(0.0, f / aw))
            if uw <= UMAX + 1e-12:
                uw_bk, aw_bk = uw, aw
                break
        u["weld_block_to_bulkheads"] = uw_bk if uw_bk is not None else 9.9
        thr["block_to_bulkheads"] = aw_bk
        # box seams: longitudinal shear flow at the wall junctions (envelope of |q| at the wall ends). The top plate can only be welded
        # from outside once the box is closed: single fillets (throat <= 0.7 x the thinner part); where no fillet carries the flow, a
        # single-bevel full-penetration butt weld on the top plate edge (the side liner / a backing strip as backing; EN 1993-1-8
        # 4.7.1: resistance of the weaker part) checked as base-metal shear q / t of the thinner part
        qmax = max(res["q_corner"])
        qb = max(res["q_corner_bare"])
        wtype = {}

        def seam(nm, q_, nf, tmin, t_cjp=None):
            for aw in WELD_CAT:
                if aw > 0.7 * tmin + 1e-9:
                    break
                uu = weld_u(0.0, q_ / (nf * aw))
                if uu <= UMAX + 1e-12:
                    return aw, uu, "fillet x%d" % nf
            if t_cjp:                                  # throat = the bevelled plate's thickness (the top plate edge)
                return "CJP", math.sqrt(3) * q_ / t_cjp / allow(t_cjp), "full-penetration butt (single bevel on the %g mm edge, backed)" % t_cjp
            return None, 9.9, "none"
        for nm, nf, tmin, q_, tc in (("top_plate_to_side_strip", 1, min(tt, t6), qmax, tt), ("top_plate_to_web", 1, min(tt, tw), qmax, tt),
                                     ("web_to_V_plate", 2, min(tw, t6), qmax, None)):
            a_, uu, ty = seam(nm, q_, nf, tmin, tc)
            u["weld_seam_%s" % nm], thr["seam_%s" % nm], wtype["seam_%s" % nm] = uu, a_, ty
        if tl > 0:                                     # liner edges / ends: the liner's share q tl / (t6 + tl), single fillets
            ql = qmax * tl / (t6 + tl)
            a_, uu, ty = seam("liner", ql, 1, min(tl, t6, tw))
            u["weld_liner_edges_and_ends"], thr["liner_edges_and_ends"], wtype["liner_edges_and_ends"] = (uu if a_ != "CJP" else 9.9), a_, ty
        # box ends: the box section's shear flow at its ends into the end support; the station halves applied at an end support itself
        # pass through the block-end welds (checked with the block ends)
        e, eb = res["end"], res["end_box"]
        q_end = res["q_end"]
        for nm, nf, tmin, tc in (("top_plate_end", 1, min(tt, t6), tt), ("web_end", 2, min(tw, t6), None)):
            a_, uu, ty = seam(nm, q_end, nf, tmin, tc)
            u["weld_%s" % nm], thr[nm], wtype[nm] = uu, a_, ty
        q_pan_end = q_end * t6 / (t6 + tl)
        a_req = next((aw for aw in WELD_CAT if weld_u(0.0, q_pan_end / (2 * aw)) <= UMAX + 1e-12), None)
        info["ends"] = dict(support_reactions=dict(T_knm=round(e["T"] / 1e6, 3), Vy_kn=round(e["Vy"] / 1e3, 2), Vz_kn=round(e["Vz"] / 1e3, 2),
                                                   note="what each end plate / the backing receives (box ends + the station halves at the supports)"),
                            box_end_section=dict(T_knm=round(eb["T"] / 1e6, 3), Vy_kn=round(eb["Vy"] / 1e3, 2), Vz_kn=round(eb["Vz"] / 1e3, 2)),
                            q_end_n_per_mm=round(q_end, 1), q_end_pan_plate_share_n_per_mm=round(q_pan_end, 1),
                            pan_V_plate_and_side_strip_to_end_plate_double_fillet_min_throat_mm=a_req,
                            note="the V plate and side strip pass their share of this shear flow into the existing pan welds at the end plates "
                                 "(rear: also the tow-base backing welds); the pan weld specification is OPEN: the double-fillet throat that "
                                 "carries it is reported")
        info["weld_types"] = wtype
        info["q_seam_bare_max_n_per_mm"] = round(qb, 1)
        info["q_seam_max_n_per_mm"] = round(qmax, 1)
        return u, thr, info

    cands = []
    for tt in HP_CAT["top"]:
        for tw in HP_CAT["web"]:
            for tbh in HP_CAT["bulkhead"]:
                for tbk in HP_CAT["block"]:
                    for tl in HP_CAT["liner"]:
                        G = geo(tt, tw, tbh, tbk, tl)
                        cands.append((round(G["mass_kg"], 6), tt, tw, tbh, tbk, tl))
    cands.sort()
    tried, fe_cache, sel = [], {}, None
    for mass, tt, tw, tbh, tbk, tl in cands:
        G = geo(tt, tw, tbh, tbk, tl)
        B = beam(G)
        u, thr, info = members(G, B)
        row = dict(t_mm=[tt, tw, tbh, tbk, tl], mass_kg=round(mass, 2), util_max_non_fe=round(max(u.values()), 3),
                   governing=max(u, key=u.get))
        if os.environ.get("HP_DEBUG"):
            print("HP_DEBUG", [tt, tw, tbh, tbk, tl], {k_: round(v_, 3) for k_, v_ in u.items()}, thr, info.get("ends"), B["res"]["worst"], B["res"]["T_max"])
        if max(u.values()) > UMAX + 1e-9:
            tried.append(row)
            continue
        key = (tbk, tw, tbh, tl)
        if key not in fe_cache:
            fe_cache[key] = hp_fe(SP, ST, E, G, tbk, 6.0)
        fe = fe_cache[key]
        # V plate: global (box wall, per x bin) + local (FE, same bin)
        xs, vg = B["xs"], B["vm_x"][0]
        comb = []
        for k, (xa, xf) in enumerate(B["cells"]):
            mk = (xs >= xa - 1e-6) & (xs <= xf + 1e-6)
            g_ = float(vg[mk].max()) if mk.any() else float(np.interp((xa + xf) / 2, xs, vg))
            comb.append(g_ + fe["v6_bins"][k])
        comb.append(float(vg.max()) + fe["v6_rest"])
        u_v = max(comb) / allow(t6)
        u_b = fe["vb"] / allow(tbk)
        row.update(fe_h6=dict(v_plate_local_mpa=round(fe["v6"], 1), block_mpa=round(fe["vb"], 1)), util_V_plate_combined=round(u_v, 3),
                   util_block_fe=round(u_b, 3))
        if u_v > UMAX + 1e-9 or u_b > UMAX + 1e-9:
            tried.append(row)
            continue
        fe4 = hp_fe(SP, ST, E, G, tbk, 4.0)
        comb4 = []
        for k, (xa, xf) in enumerate(B["cells"]):
            mk = (xs >= xa - 1e-6) & (xs <= xf + 1e-6)
            g_ = float(vg[mk].max()) if mk.any() else float(np.interp((xa + xf) / 2, xs, vg))
            comb4.append(g_ + max(fe["v6_bins"][k], fe4["v6_bins"][k]))
        comb4.append(float(vg.max()) + max(fe["v6_rest"], fe4["v6_rest"]))
        u_v4 = max(comb4) / allow(t6)
        u_b4 = max(fe["vb"], fe4["vb"]) / allow(tbk)
        row["confirm_h4"] = dict(v_plate_local_mpa=round(fe4["v6"], 1), block_mpa=round(fe4["vb"], 1), util_V_plate_combined=round(u_v4, 3),
                                 util_block_fe=round(u_b4, 3))
        tried.append(row)
        if u_v4 > UMAX + 1e-9 or u_b4 > UMAX + 1e-9:
            continue
        sel = (G, B, u, thr, info, fe, fe4, u_v4, u_b4, comb4)
        break
    if sel is None:
        return dict(ok=False, tried=tried, note="no catalogue hard-point set passes")
    G, B, u, thr, info, fe, fe4, u_v4, u_b4, comb4 = sel
    fe8 = hp_fe(SP, ST, E, G, G["t_mm"]["block"], 8.0)
    u["V_plate_combined_global_plus_local"] = u_v4
    u["block_plate_fe"] = u_b4
    s = B["s"]
    sel_t = G["t_mm"]
    assert G["top_z_m"][1] * 1000 <= chord_under - 10.0 - 1e-6, "knee-box top plate within 10 mm of the tow-base top chord"
    assert G["web_y_m"][0] >= G["bay_outboard_y_m"] + 0.010 - 1e-9, "knee-box web within 10 mm of the under-floor bay"
    x_r, x_f = [v * 1000 for v in G["x_m"]]
    assert XM[-1] - BX / 2 >= x_r - 1e-6 and XM[0] + BX / 2 <= x_f + 1e-6, "mount seats outside the knee-box length"
    for (xa, xf), xm in zip(B["cells"], XM):                       # bolt edge distance to the block's supports (EN 1993-1-8 e1 >= 1.2 d0)
        assert (xm - sx_b / 2) - xa >= 1.2 * d0 - 1e-6 and xf - (xm + sx_b / 2) >= 1.2 * d0 - 1e-6, "bolt edge distance in a block cell"
    th_ = math.atan(slope)
    S_V_old = math.hypot(HW, ZK - ZB)
    s_w = G["cell_y_m"][0] * 1000 / math.cos(th_)
    hp_wid = G["web_y_m"][0] * 1000 / math.cos(th_)
    return dict(
        ok=True, t_mm=sel_t, mass_kg=round(G["mass_kg"], 3), mass_parts_kg={k: round(v, 3) for k, v in G["mass_parts_kg"].items()},
        geometry=dict(web_y_mm=[round(v * 1000, 1) for v in G["web_y_m"]], top_y_mm=[round(v * 1000, 1) for v in G["top_y_m"]],
                      top_z_mm=[round(v * 1000, 1) for v in G["top_z_m"]], x_mm=[round(v * 1000, 1) for v in G["x_m"]],
                      cells_x_mm=[[round(a, 1), round(b, 1)] for a, b in B["cells"]], bulkhead_planes_x_mm=[[round(a, 1), round(b, 1)] for a, b in B["planes"]],
                      station_x_mm=[round(x, 1) for x in XM], bay_outboard_y_mm=round(G["bay_outboard_y_m"] * 1000, 1),
                      clear_web_to_bay_mm=round((G["web_y_m"][0] - G["bay_outboard_y_m"]) * 1000, 1),
                      clear_top_to_chord_mm=round(chord_under - G["top_z_m"][1] * 1000, 1)),
        section=dict(A_mm2=round(s["A"], 1), centroid_yz_mm=[round(s["yc"], 1), round(s["zc"], 1)], shear_centre_yz_mm=[round(s["y_sc"], 1), round(s["z_sc"], 1)],
                     A_enclosed_mm2=round(s["Aenc"], 1), J_mm4=round(s["J"], 0), Syy_mm4=round(s["Syy"], 0), Szz_mm4=round(s["Szz"], 0), Syz_mm4=round(s["Syz"], 0),
                     walls=[dict(wall=nm, t_mm=t_, from_yz_mm=[round(w[0][0], 1), round(w[0][1], 1)], to_yz_mm=[round(w[1][0], 1), round(w[1][1], 1)])
                            for nm, t_, w in zip(B["names"], B["tws"], B["walls"])],
                     validation={k: (round(v, 6) if isinstance(v, float) else v) for k, v in val.items()}),
        box_wall_vm_mpa={nm: round(v, 1) for nm, v in zip(B["names"], B["res"]["vm"])}, box_wall_governing={nm: w for nm, w in zip(B["names"], B["res"]["worst"])},
        section_lined=dict(A_mm2=round(B["s_lined"]["A"], 1), A_enclosed_mm2=round(B["s_lined"]["Aenc"], 1), J_mm4=round(B["s_lined"]["J"], 0),
                           walls=[dict(wall=nm, t_mm=t_, from_yz_mm=[round(w[0][0], 1), round(w[0][1], 1)], to_yz_mm=[round(w[1][0], 1), round(w[1][1], 1)])
                                  for nm, t_, w in zip(B["names"], B["tws_lined"], B["walls_lined"])]),
        pan_section_for_bending=dict(A_mm2=round(B["pan"]["A"], 1), centroid_yz_mm=[round(B["pan"]["yc"], 1), round(B["pan"]["zc"], 1)],
                                     Syy_mm4=round(B["pan"]["Syy"], 0), Szz_mm4=round(B["pan"]["Szz"], 0), Syz_mm4=round(B["pan"]["Syz"], 0),
                                     beta_inboard_V_plate=round(B["pan"]["beta_inboard"], 4), b0_mm=round(B["pan"]["b0"], 1),
                                     basis="both V plates (inboard part, keel to web, at the EN 1993-1-5 3.2.1 shear-lag effective width "
                                           "beta = 1 / (1 + 6.4 kappa^2), kappa = b0 / L), both side strips, both knee-box top plates and webs; "
                                           "liners not credited"),
        counts_per_side=dict(bulkheads=G["n_bulkheads"] // 2, bulkheads_lined=G["n_bulkheads_lined"] // 2, blocks_lined=G["n_blocks_lined"] // 2),
        liner=dict(t_mm=G["t_mm"]["liner"], x_front_mm=[round(v * 1000, 1) for v in G["liner"]["x_front_m"]],
                   x_rear_mm=[round(v * 1000, 1) for v in G["liner"]["x_rear_m"]], len_m=G["liner"]["len_m"],
                   rule="end support to the outer face of the end station's inner bulkhead (liner ends welded to that bulkhead)"),
        T_max_knm=round(B["res"]["T_max"] / 1e6, 3), T_max_unlined_knm=round(B["res"]["T_bare_max"] / 1e6, 3),
        v_plate=dict(local_fe_mpa=dict(h8=round(fe8["v6"], 1), h6=round(fe["v6"], 1), h4=round(fe4["v6"], 1)),
                     local_fe_incl_corners_mpa=dict(h8=round(fe8["v6_all"], 1), h6=round(fe["v6_all"], 1), h4=round(fe4["v6_all"], 1)),
                     local_governing=fe4["case"], local_at_x_y_mm=fe4["at"], global_box_wall_max_mpa=round(B["res"]["vm"][0], 1),
                     combined_per_bin_mpa=[round(v, 1) for v in comb4], combined_util=round(u_v4, 4), util_local_only=round(fe4["v6"] / allow(t6), 4),
                     allowable_mpa=round(allow(t6), 1)),
        block_fe_mpa=dict(h8=round(fe8["vb"], 1), h6=round(fe["vb"], 1), h4=round(fe4["vb"], 1)),
        block_fe_incl_corners_mpa=dict(h8=round(fe8["vb_all"], 1), h6=round(fe["vb_all"], 1), h4=round(fe4["vb_all"], 1)),
        fe_equilibrium_max_rel_error=float("%.3g" % max(fe8["eq"], fe["eq"], fe4["eq"])),
        fe_mesh_elements=dict(h8=fe8["n_el"], h6=fe["n_el"], h4=fe4["n_el"]),
        utils={k: round(v, 4) for k, v in u.items()}, util_max=round(max(u.values()), 4), governing=max(u, key=u.get),
        weld_throats_mm=thr, details=info, n_load_sets=len(B["acts"]), tried=tried,
        allowable_basis="vm / (fy(t) / 1.5) <= 0.8, EN 10025-2 fy by thickness; welds EN 1993-1-8 4.5.3.2 (fu 470, beta_w 0.9, gamma_M2 1.25)",
        model="beam from the tow-base backing face to the front end-plate inner face, pinned in bending, fixed in torsion at both ends, "
              "axial in full; BENDING (My, Mz, N) in the hull pan section (pan_section_for_bending; the floor and both knee boxes act "
              "together; pan taken simply supported at its end plates, a conservative idealisation of the distributed body inertia); "
              "TORSION and ALL SHEAR (Vy, Vz) in the loaded knee box alone (thin-walled closed section, mid-lines; end liners where "
              "fitted; torque split between the fixed ends by the flexibility int dx / J); tau = (|q_Vy| + |q_Vz| + |T| / (2 A_enc)) / t "
              "(absolute sum); station actions half at each bulkhead plane; box-wall von Mises = pan bending stress at the wall point + box "
              "shear; V plate local bending: Kirchhoff plate FE (scikit-fem Argyris) with the hard-point supports (hp_fe), added per x bin",
        fabrication="sequence ASSUMED: bulkheads and blocks welded to the V plate and side strip in the open pan, inner web welded to the V "
                    "plate (both sides) and to the bulkheads, end liners fillet-welded at their edges and ends, then the top plate from outside "
                    "(single fillets, or single-bevel full-penetration butt welds on a backing where details.weld_types says so; slot welds to "
                    "the bulkheads, not credited); the box is sealed (closed all round); blocks drilled and tapped M16 through "
                    "the V-plate and seat holes after welding (jig, FM-MFG-012 tolerance); S355, no Armox in the hard points",
        no_cross_floor_frames="no transverse frame crosses the hull floor: the under-floor bays fill |Y| %.0f..%.0f mm from Z 580 to the pan top over "
                              "%.0f mm of the length (0..55 mm below them); a frame through them would cut both bays (pack fit 160 Wh/L is at "
                              "its limit) and is not needed for this load path" % (83.0, G["bay_outboard_y_m"] * 1000, SP["params"]["cap_len"] * 1000 + 62 - 400),
        blast_floor_effect=dict(
            statement="blast_sdof.py does not model the floor pan or the mine / under-belly case, so the effect is NOT quantified. The hard points "
                      "add longitudinal stiff lines only (inner web at |Y| %.0f mm, the knee box) and transverse bulkhead lines inside the box "
                      "(|Y| %.0f..%.0f mm); none crosses the V floor between the webs. The V-plate field from the keel to the web is %.0f mm wide "
                      "(slope) instead of %.0f mm keel to knee: it is stiffer (one-way strip resistance and frequency scale with 1/b^2: x %.2f), so "
                      "under a given impulse its deflection is smaller, but its edge reaction is concentrated at the web-to-V-plate fillet welds, "
                      "a new hard line along which a yielding floor field can hinge or tear; the box (top Z %.0f mm) does not touch the capsule "
                      "(%.0f mm under the shear pads), so no new rigid path into the capsule is added. A frame line does stiffen the floor: this "
                      "is reported, not assessed." % (G["web_y_m"][0] * 1000, G["cell_y_m"][0] * 1000, G["side_strip_inner_y_m"] * 1000,
                                                       hp_wid, S_V_old, (S_V_old / hp_wid) ** 2, G["top_z_m"][1] * 1000,
                                                       694.0 - G["top_z_m"][1] * 1000),
            field_width_slope_mm=dict(before=round(S_V_old, 1), after_keel_to_web=round(hp_wid, 1)),
            resistance_ratio_one_way=round((S_V_old / hp_wid) ** 2, 3)),
        not_covered="the end plates and the tow-base backing as supports (taken rigid in their plane; their in-plane stresses from the box end "
                    "actions and the hull's load path beyond them to the capsule mass are not checked; end actions in details.ends); the capsule "
                    "shear-mount (pad) load path (unchanged: not designed); the V floor under the mine / under-belly case; bolt prying; fatigue; "
                    "distortion of the box between bulkheads and warping (small closed cell, bulkheads at the stations); residual stress and "
                    "weld distortion; corrosion inside the sealed box")


def local_checks(E):
    SP = json.load(open(SPEC))
    ST = json.load(open(SRC))
    t0 = time.time()
    tb = tow_base_check(SP, ST, E)
    t1 = time.time()
    vp = vplate_seat_check(SP, ST, E)
    t2 = time.time()
    hp = hull_hard_points_check(SP, ST, E) if SP["params"].get("hp_fitted") else None
    t3 = time.time()
    if hp is not None and hp.get("ok"):
        assert all(abs(SP["params"]["hp_%s_t_mm" % k] - hp["t_mm"][k]) < 1e-9 for k in ("top", "web", "bulkhead", "block", "liner")), \
            "calc.py hp_*_t_mm %s are not the sized %s" % ({k: SP["params"]["hp_%s_t_mm" % k] for k in ("top", "web", "bulkhead", "block", "liner")}, hp["t_mm"])
        _c = hp["counts_per_side"]
        assert (SP["params"]["hp_bulkheads_per_side"], SP["params"]["hp_bulkheads_lined_per_side"], SP["params"]["hp_blocks_lined_per_side"]) == \
            (_c["bulkheads"], _c["bulkheads_lined"], _c["blocks_lined"]), "calc.py hard-point counts are not the station-derived %s" % _c
        if hp["t_mm"]["liner"] > 0:
            assert all(abs(a_ - b_) < 6e-4 for a_, b_ in zip(SP["params"]["hp_liner_len_m"], hp["liner"]["len_m"])), \
                "calc.py hp_liner_len_m %s is not the station-derived %s" % (SP["params"]["hp_liner_len_m"], hp["liner"]["len_m"])
    if hp is not None:
        hp["time_s"] = round(t3 - t2, 1)
        vp["reference_without_hard_points"] = dict(ok=vp["ok"], verdict=vp["verdict"])
        vp["ok"] = bool(hp.get("ok")) and hp["util_max"] <= UMAX + 1e-9
        vp["hard_points"] = "plate_fe.json hull_hard_points"
        if hp.get("ok"):
            vp["util_v_plate_with_hard_points"] = hp["v_plate"]["combined_util"]
            vp["util_v_plate_local_with_hard_points"] = hp["v_plate"]["util_local_only"]
            vp["hard_point_util_max"] = hp["util_max"]
        vp["verdict"] = ("PASS with the hull hard points (knee box, bulkheads, tapped blocks): V plate combined (box wall + local bending) "
                         "%.3f, local %.3f; every hard-point check <= 0.8 (max %.3f, %s). The rows are the bare / doubler reference "
                         "(FINAL PASS), which fails" % (hp["v_plate"]["combined_util"], hp["v_plate"]["util_local_only"], hp["util_max"], hp["governing"])
                         if vp["ok"] else "FAIL: no hard-point set passes (plate_fe.json hull_hard_points)")
        vp["not_covered"] = hp.get("not_covered", vp["not_covered"]) if hp.get("ok") else vp["not_covered"]
    P = SP["params"]
    if tb.get("ok"):
        assert abs(P["tow_base_backing_t_mm"] - tb["backing_t_mm"]) < 1e-9 and [float(v) for v in P["tow_base_chord_mm"]] == [float(v) for v in tb["chord_mm"]], \
            "calc.py tow_base_backing_t_mm %s / tow_base_chord_mm %s are not the sized %s / %s" % (
                P["tow_base_backing_t_mm"], P["tow_base_chord_mm"], tb["backing_t_mm"], tb["chord_mm"])
        k_d = tb["k_base_design_knm_rad"]
        assert P["tow_rear_base_k_knm_rad"] <= k_d + 1e-9 and k_d - P["tow_rear_base_k_knm_rad"] < 100.0, \
            "calc.py tow_rear_base_k_knm_rad %s is not the FE base stiffness %s rounded down to 100 kNm/rad" % (P["tow_rear_base_k_knm_rad"], k_d)
    tb["time_s"] = round(t1 - t0, 1)
    vp["time_s"] = round(t2 - t1, 1)
    return tb, vp, hp


# --------------------------------------------------------------------------
def convergence(solver, levels, a, b, t, E, q):
    D = E * t**3 / (12 * (1 - NU**2))
    rows = []
    for ny in levels:
        r = solver(a, b, D, q, ny)
        r["w_mm"] = r["w"] * 1e3
        r["sigma_edge_mpa"] = 6 * abs(r["M_edge"]) / t**2 / 1e6
        r["sigma_centre_mpa"] = 6 * max(abs(r["Mx_c"]), abs(r["My_c"])) / t**2 / 1e6
        rows.append(r)
    fin, prev = rows[-1], rows[-2]

    def chg(k):
        return 100 * (fin[k] - prev[k]) / fin[k] if fin[k] else 0.0

    return D, rows, dict(
        w_mm=fin["w_mm"], sigma_edge_mpa=fin["sigma_edge_mpa"], sigma_centre_mpa=fin["sigma_centre_mpa"],
        last_change_pct=dict(w=chg("w_mm"), sigma_edge=chg("sigma_edge_mpa"), sigma_centre=chg("sigma_centre_mpa")),
    )


def r4(x):
    return float(f"{x:.4g}")


def level_table(rows):
    return [dict(nx=r["nx"], ny=r["ny"], ndof=r["ndof"], w_mm=r4(r["w_mm"]),
                 sigma_edge_mpa=r4(r["sigma_edge_mpa"]), sigma_centre_mpa=r4(r["sigma_centre_mpa"])) for r in rows]


def validate(solver, levels, name):
    a = 1.0
    t, E, q = 0.01, 210e9, 1e3
    D, rows, conv = convergence(solver, levels, a, a, t, E, q)
    fin = rows[-1]
    cw = fin["w"] * D / (q * a**4)
    ce = abs(fin["M_edge"]) / (q * a**2)
    cc = abs(fin["Mx_c"]) / (q * a**2)
    return dict(
        engine=name, case="clamped square a/b = 1, Timoshenko & Woinowsky-Krieger Table 35 (nu = 0.3)",
        levels=[dict(ny=r["ny"], ndof=r["ndof"], w_coeff=round(r["w"] * D / (q * a**4), 7),
                     edge_moment_coeff=round(abs(r["M_edge"]) / (q * a**2), 5)) for r in rows],
        w_coeff_fe=round(cw, 7), w_coeff_ref=TIM_W, w_error_pct=round(100 * (cw - TIM_W) / TIM_W, 2),
        edge_moment_coeff_fe=round(ce, 5), edge_moment_coeff_ref=TIM_M_EDGE,
        edge_moment_error_pct=round(100 * (ce - TIM_M_EDGE) / TIM_M_EDGE, 2),
        centre_moment_coeff_fe=round(cc, 5), centre_moment_coeff_ref=TIM_M_CENTRE,
        centre_moment_error_pct=round(100 * (cc - TIM_M_CENTRE) / TIM_M_CENTRE, 2),
        note="Reference coefficients are given to 3 significant figures; more precise series values are "
             "0.0012653 (w), 0.05133 (edge moment) and 0.02291 (centre moment), so errors of up to about 1 % "
             "against the 3-figure table are rounding of the reference, not FE error.",
        last_change_pct={k: round(v, 3) for k, v in conv["last_change_pct"].items()},
    )


def large_deflection(a, b, t, E, q, w_lin, sig_edge_lin):
    """One-term large-deflection estimate. Returns dict (SI in, mm / MPa out)."""
    Q = q * b**4 / (E * t**4)
    x_lin = w_lin / t
    A = Q / x_lin                     # = 1/alpha_FE
    B = B_OVER_A * A
    # solve A x + B x^3 = Q, single real positive root (monotone cubic)
    lo, hi = 0.0, x_lin
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if A * mid + B * mid**3 < Q:
            lo = mid
        else:
            hi = mid
    x = 0.5 * (lo + hi)
    w_nl = x * t
    sig_b = sig_edge_lin * (w_nl / w_lin)
    eps_m = math.pi**2 * w_nl**2 / (4 * b**2)
    sig_m = E * eps_m / (1 - NU**2) / 1e6
    tot = sig_b + sig_m
    return dict(
        Q=r4(Q), A=r4(A), B=r4(B), B_over_A=round(B_OVER_A, 3),
        w_over_t=round(x, 3), w_mm=round(w_nl * 1e3, 2),
        reduction_w_pct=round(100 * (1 - w_nl / w_lin), 1),
        sigma_edge_bending_mpa=round(sig_b), sigma_membrane_mpa=round(sig_m),
        sigma_edge_total_mpa=round(tot),
        linear_is_conservative=bool(w_nl <= w_lin and tot <= sig_edge_lin),
        basis="APPROXIMATE. q b^4/(E t^4) = A (w/t) + B (w/t)^3 with A = 1/alpha_FE and B/A = 0.488 "
              "(Roark Table 11.2 case 2 / Timoshenko & Woinowsky-Krieger sec. 96, clamped edge-held circular plate). "
              "Membrane stress from an edge-held strip, eps = pi^2 w^2/(4 b^2). Edges assumed held against in-plane "
              "pull-in; if they can pull in, stiffening is smaller. For long panels a strip Ritz solution gives "
              "B/A = 0.75 (more stiffening), so 0.488 under-states the reduction there.",
    )


def main():
    t0 = time.time()
    S = json.load(open(SRC))
    E = S["assumptions"]["steel_E_gpa"] * 1e9
    panels = S["capsule"]["panel_checks"]

    try:
        import skfem  # noqa: F401
        engine, solver, levels = f"scikit-fem {skfem.__version__} ElementTriArgyris", solve_argyris, (2, 4, 8, 16)
        have_skfem = True
    except Exception:
        engine, solver, levels = "numpy/scipy Bogner-Fox-Schmit (fallback)", solve_bfs, (6, 12, 24, 48)
        have_skfem = False
    bfs_levels = (6, 12, 24, 48)

    validation = [validate(solver, levels, engine)]
    if have_skfem:
        validation.append(validate(solve_bfs, bfs_levels, "numpy/scipy Bogner-Fox-Schmit (fallback, checked each run)"))

    results = []
    for p in panels:
        a, b = max(p["a_m"], p["b_m"]), min(p["a_m"], p["b_m"])
        t, q = p["t_mm"] / 1e3, p["q_kpa"] * 1e3
        _, rows, conv = convergence(solver, levels, a, b, t, E, q)
        w, se, sc = conv["w_mm"], conv["sigma_edge_mpa"], conv["sigma_centre_mpa"]
        rs, rw = p["sigma_static_mpa"], p["w_static_mm"]
        # Published values are rounded (stress to 1 MPa, deflection to 0.1 mm). Where the published
        # value is at the rounding floor, compare in absolute terms: half its rounding unit (the published value's own
        # rounding error) PLUS the 10 % FE tolerance (V5 FOLLOW-UP: the two add; the 0.3125 m roof field deflects 0.25 mm,
        # published as 0.2 mm).
        def pct(fe, pub, unit):
            if abs(pub) < 10 * unit:
                return 0.0 if abs(fe - pub) <= 0.5 * unit + PASS_TOL_PCT / 100 * abs(fe) else 100.0 * (fe - pub) / max(abs(pub), unit)
            return 100 * (fe - pub) / pub
        d_s = pct(se, rs, 1.0)
        d_w = pct(w, rw, 0.1)
        wt = w / p["t_mm"]
        entry = dict(
            panel=p["panel"], a_m=a, b_m=b, a_over_b=round(a / b, 3), t_mm=p["t_mm"], q_kpa=p["q_kpa"],
            fe=dict(w_max_mm=round(w, 2), sigma_edge_mpa=round(se, 1), sigma_centre_mpa=round(sc, 1),
                    alpha=r4(w / 1e3 * E * t**3 / (q * b**4)), beta=r4(se * 1e6 * t**2 / (q * b**2)),
                    last_refinement_change_pct={k: round(v, 3) for k, v in conv["last_change_pct"].items()},
                    convergence=level_table(rows)),
            roark=dict(sigma_static_mpa=rs, w_static_mm=rw, beta=p.get("beta")),
            diff_pct=dict(sigma_edge=round(d_s, 1), w=round(d_w, 1)),
            verdict="PASS" if abs(d_s) <= PASS_TOL_PCT and abs(d_w) <= PASS_TOL_PCT else "FAIL",
            w_over_t=round(wt, 3),
            small_deflection_valid=bool(wt <= WT_LIMIT),
        )
        if wt > WT_LIMIT:
            ld = large_deflection(a, b, t, E, q, w / 1e3, se)
            ld["statement"] = ("w/t > 0.5: outside small-deflection validity. Membrane action stiffens the panel; "
                               + ("the linear (Roark and FE) deflection and edge stress are conservative for this panel."
                                  if ld["linear_is_conservative"] else
                                  "WARNING: the estimate does not show the linear result to be conservative here."))
            entry["large_deflection_estimate"] = ld
        results.append(entry)

    out = dict(
        _header=header_lines(),
        title="plate_fe - linear FE cross-check of Roark clamped-plate panel checks",
        source="structural.json capsule.panel_checks (read at run time)",
        engine=engine, element_levels_ny=list(levels),
        material=dict(E_gpa=E / 1e9, nu=NU),
        boundary="all four edges clamped, uniform pressure",
        stress_definition="sigma = 6|M|/t^2; edge = centre of long edge (M = -D w_nn); centre = max(|Mx|,|My|)",
        pass_criterion=f"|diff| <= {PASS_TOL_PCT:.0f} % for both edge stress and centre deflection vs Roark",
        validation=validation,
        panels=results,
        summary=dict(n_panels=len(results), n_pass=sum(r["verdict"] == "PASS" for r in results),
                     n_outside_small_deflection=sum(not r["small_deflection_valid"] for r in results)),
        limitations=LIMITATIONS,
    )
    tbc, vpc, hpc = local_checks(E / 1e6)     # local checks in N, mm, MPa
    out["tow_base"] = tbc
    out["module_mount_seats"] = vpc
    if hpc is not None:
        out["hull_hard_points"] = hpc
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)

    print(f"engine: {engine}")
    for v in validation:
        print(f"validation [{v['engine']}]: w err {v['w_error_pct']:+.2f} %, edge M err {v['edge_moment_error_pct']:+.2f} %, "
              f"centre M err {v['centre_moment_error_pct']:+.2f} %")
    print(f"{'panel':55s} {'w FE':>6s} {'w Ro':>6s} {'dw%':>6s} {'sE FE':>6s} {'s Ro':>5s} {'ds%':>6s} {'sC FE':>6s} "
          f"{'w/t':>5s} {'chg%':>6s} verdict  NL w / sigma")
    for r in results:
        fe, ro = r["fe"], r["roark"]
        chg = max(abs(v) for v in fe["last_refinement_change_pct"].values())
        nl = r.get("large_deflection_estimate")
        nls = f"{nl['w_mm']:.1f} mm / {nl['sigma_edge_total_mpa']} MPa" if nl else "-"
        print(f"{r['panel'][:55]:55s} {fe['w_max_mm']:6.2f} {ro['w_static_mm']:6.1f} {r['diff_pct']['w']:+6.1f} "
              f"{fe['sigma_edge_mpa']:6.0f} {ro['sigma_static_mpa']:5d} {r['diff_pct']['sigma_edge']:+6.1f} "
              f"{fe['sigma_centre_mpa']:6.0f} {r['w_over_t']:5.2f} {chg:6.3f} {r['verdict']:7s}  {nls}")
    if tbc.get("ok"):
        print(f"tow base (owner decision 1): backing {tbc['backing_t_mm']:g} mm, chord {tbc['chord_mm']}, util max {tbc['util_max']:.3f} "
              f"(backing vm h8/h6/h4 {tbc['vm_backing_mpa']}), k_base {tbc['k_base_design_knm_rad']} kNm/rad, {tbc['time_s']} s")
    else:
        print("tow base (owner decision 1): NO catalogue backing passes", tbc.get("tried"))
    print(f"module-mount seats on the V plate (owner decision 2): {'PASS' if vpc['ok'] else 'FAIL'}; "
          + "; ".join(f"doubler {r_['doubler_t_mm']:g}/{r_['doubler_dx_mm']:g}: V plate {r_['util_v_plate']}, doubler {r_['util_doubler']}, "
                      f"knee strip {r_['knee_strip_util']}" for r_ in vpc["rows"]) + f" ({vpc['time_s']} s)")
    if hpc is not None:
        if hpc.get("ok"):
            print(f"hull hard points (D-49): t top / web / bulkhead / block {hpc['t_mm']}, {hpc['mass_kg']} kg, util max {hpc['util_max']:.3f} "
                  f"({hpc['governing']}); V plate combined {hpc['v_plate']['combined_util']:.3f}, local {hpc['v_plate']['util_local_only']:.3f} "
                  f"(local h8/h6/h4 {hpc['v_plate']['local_fe_mpa']} MPa); block FE {hpc['block_fe_mpa']} MPa; {hpc['time_s']} s")
        else:
            print("hull hard points (D-49): NO catalogue set passes", hpc.get("tried"))
    print(f"wrote {OUT} in {time.time() - t0:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
