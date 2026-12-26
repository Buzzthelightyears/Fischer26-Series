#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — AEROELASTICITY, WING-BOX FE AND FATIGUE, LAYER 3 (`flutter`)
==========================================================================

A tapered finite-element model of the wing box, its bending and torsion modes
with an honest band, the tip deflection a proof test can be judged against,
bending–torsion flutter of the wing and of the horizontal tail on its two
booms, divergence, aileron reversal, aileron mass balance, and a Miner-sum
fatigue life on the launch, gust and recovery spectra. Imports layers 1 and 2
(`fischer26e_pd.py`, `fischer26e_sd.py`) and never redefines a number that
exists there. Closes R-SD-FLUT-1 and R-SD-BOOM.

WHAT THIS IS
------------
The aeroelastic layer. Layer 2 sized a two-cap spar and a web on strength,
crippling and a 5 % tip-deflection target, wrote the flutter and GVT
requirements, and suspected the tail on the booms is the binding case. This
file builds the box that spar sits in — caps, front and rear webs, a stated
+/-45 skin, ribs, aileron, servo, the mast gimbal hung at its station — as a
tapered beam with EI(y), GJ(y), m(y), I_theta(y) and a section CG, solves its
modes with an inline Jacobi eigen-solver, and puts those modes through a p-k
flutter solution with Theodorsen aerodynamics (Jones' approximation) in strip
theory. It does the same for the horizontal tail carried between two 50 mm
carbon booms, computes divergence and aileron reversal from the same torsion
model, and integrates a fatigue spectrum through the root cap, the root bolts,
the boom root and the catapult shoe.

WHAT THIS IS NOT
----------------
Not a laminate schedule (`lam` sets the skin; a stated ply count is carried
here and marked), not a GVT, not a control-surface flutter analysis with
Theodorsen's T-functions (the ailerons and elevator are substantiated by
static mass balance, the light-aircraft practice, and the balance mass is
computed), not a whirl-flutter check of the pusher (no propeller map exists),
and not a coupon programme (the S-N curves are stated and marked). Where a
test is the only honest answer — GVT, the proof test, a coupon, a torsion
test on the boom tube — it is a REQUIREMENT with an acceptance number.

METHOD AND SOURCES
------------------
Beam FE: Euler–Bernoulli Hermite elements for bending, linear elements for
torsion, consistent mass, Cholesky reduction to a symmetric standard
eigenproblem, cyclic Jacobi (Press et al., *Numerical Recipes*, ch. 11).
Torsional stiffness by Bredt's closed-cell formula (Megson, *Aircraft
Structures*, ch. 18). Flutter: Theodorsen's unsteady lift and moment
(Bisplinghoff, Ashley & Halfman, *Aeroelasticity*, ch. 5; Hodges & Pierce,
*Introduction to Structural Dynamics and Aeroelasticity*, ch. 5) with C(k) by
R. T. Jones' two-term approximation, strip theory with the 3-D lift-slope
ratio applied to the circulatory terms (the customary finite-span
correction; valid for AR > ~6 and k < ~1, which is stated where used), solved
by p-k determinant iteration (Hassig 1971). Divergence and reversal: the
static torsion problem on the same FE (Bisplinghoff ch. 8). Gust spectrum in
the Press–Steiner form (Hoblit, *Gust Loads on Aircraft*, ch. 3) with
ASSUMED parameters. Bolt fatigue: EN 1993-1-9 detail categories. Laminate
S-N: a stated log-linear curve, marked ASSUMED, which the coupon programme
`lam` owns must replace. Anything assumed rather than derived or cited is
marked ASSUMED in the output and listed at the end.
"""
import math
import cmath
import fischer26e_pd as pd
import fischer26e_sd as sd

try:                                    # layer 3: the laminate the box, the tails and the boom
    import fischer26e_lam as lam        # tube are laid in (re-baseline 2: flutter runs on it;
    HAVE_LAM = True                     # lam imports no sibling, so there is no cycle)
except Exception:                       # a sibling mid-edit: fall back to this file's own box
    lam = None
    HAVE_LAM = False

# ─────────────────────────────────────────────────────── constants, imported
PA_PER_GPA = lam.PA_PER_GPA if HAVE_LAM else 1.0e9   # Pa per GPa, for the printed moduli
G0 = pd.G0
MTOW = pd.MTOW
S = pd.S_REF
B = pd.B_SPAN
MAC = pd.MAC
C_ROOT, C_TIP, TAPER = pd.C_ROOT, pd.C_TIP, pd.TAPER
RHO_SL = pd.RHO_SL
V_D = sd.V_D
V_CRUISE = sd.V_CRUISE
V_CMAX = sd.V_CMAX
SF_ULT = sd.SF_ULT
N_LIMIT_POS = sd.N_LIMIT_POS
N_LIMIT_NEG = sd.N_LIMIT_NEG
CLMAX = pd.CLMAX_3D
CG_FWD, CG_AFT = sd.CG_FWD, sd.CG_AFT
E_UD, E_WEB, G_WEB = sd.E_UD, sd.E_WEB, sd.G_WEB
RHO_CFRP = sd.RHO_CFRP
MIN_PLY = sd.MIN_PLY_WET
FLUTTER_MARGIN = 1.2      # V_flutter >= 1.2 V_D — R-SD-FLUT-1 (USAR.629 practice)
V_FLUT_REQ = FLUTTER_MARGIN * V_D


# ──────────────────────────────────────────────── 0. small linear algebra
# Pure stdlib. Everything the modes and the flutter determinant need: a
# symmetric Jacobi eigen-solver, a Cholesky factor, triangular solves, and a
# complex LU determinant. Sizes are at most ~50, so O(n^3) is fine.
def zeros(n, m=None):
    m = n if m is None else m
    return [[0.0] * m for _ in range(n)]


def cholesky(A):
    """Lower-triangular L with A = L L^T. Raises if A is not SPD."""
    n = len(A)
    L = zeros(n)
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 0.0:
                    raise ValueError(f"matrix not positive definite at {i}: {s}")
                L[i][j] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return L


def fwd_solve(L, b):
    """Solve L x = b for lower-triangular L."""
    n = len(L)
    x = [0.0] * n
    for i in range(n):
        x[i] = (b[i] - sum(L[i][k] * x[k] for k in range(i))) / L[i][i]
    return x


def back_solve_T(L, b):
    """Solve L^T x = b for lower-triangular L."""
    n = len(L)
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (b[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def jacobi_eig(A, tol=1e-12, max_sweeps=60):
    """Cyclic Jacobi for a real symmetric matrix. Returns (eigenvalues
    ascending, eigenvectors as columns, i.e. vecs[i][j] is component i of
    eigenvector j). Press et al., Numerical Recipes ch. 11."""
    n = len(A)
    a = [row[:] for row in A]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _sweep in range(max_sweeps):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        diag = sum(a[i][i] ** 2 for i in range(n)) + 1e-300
        if off / diag < tol * tol:
            break
        for p_ in range(n - 1):
            for q_ in range(p_ + 1, n):
                apq = a[p_][q_]
                if abs(apq) < 1e-300:
                    continue
                theta = (a[q_][q_] - a[p_][p_]) / (2.0 * apq)
                t = (1.0 if theta >= 0 else -1.0) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s_ = t * c
                for k in range(n):
                    akp, akq = a[k][p_], a[k][q_]
                    a[k][p_] = c * akp - s_ * akq
                    a[k][q_] = s_ * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p_][k], a[q_][k]
                    a[p_][k] = c * apk - s_ * aqk
                    a[q_][k] = s_ * apk + c * aqk
                for k in range(n):
                    vkp, vkq = v[k][p_], v[k][q_]
                    v[k][p_] = c * vkp - s_ * vkq
                    v[k][q_] = s_ * vkp + c * vkq
    order = sorted(range(n), key=lambda i: a[i][i])
    vals = [a[i][i] for i in order]
    vecs = [[v[k][i] for i in order] for k in range(n)]
    return vals, vecs


def generalized_eig(K, M):
    """K phi = lambda M phi with K symmetric, M SPD. Cholesky M = L L^T,
    C = L^-1 K L^-T, Jacobi on C, phi = L^-T z. Returns (lambdas ascending,
    modes as list of vectors)."""
    n = len(K)
    L = cholesky(M)
    # C = L^-1 K L^-T : first Y = L^-1 K (columns), then C = Y L^-T = (L^-1 Y^T)^T
    Y = [fwd_solve(L, [K[i][j] for i in range(n)]) for j in range(n)]   # Y[j] = column j of L^-1 K
    # Y as matrix: Ymat[i][j] = Y[j][i]
    C = zeros(n)
    for i in range(n):
        row = [Y[j][i] for j in range(n)]          # row i of L^-1 K
        ci = fwd_solve(L, row)                      # L^-1 (row i)^T = column i of C^T... symmetric
        for j in range(n):
            C[i][j] = ci[j]
    # symmetrise numerically
    for i in range(n):
        for j in range(i + 1, n):
            s_ = 0.5 * (C[i][j] + C[j][i])
            C[i][j] = C[j][i] = s_
    vals, z = jacobi_eig(C)
    modes = []
    for j in range(n):
        zj = [z[i][j] for i in range(n)]
        modes.append(back_solve_T(L, zj))
    return vals, modes


def cdet(A):
    """Determinant of a small complex matrix by LU with partial pivoting."""
    n = len(A)
    a = [[complex(x) for x in row] for row in A]
    det = complex(1.0)
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(a[r][i]))
        if abs(a[piv][i]) == 0.0:
            return complex(0.0)
        if piv != i:
            a[i], a[piv] = a[piv], a[i]
            det = -det
        det *= a[i][i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            if f != 0:
                for c in range(i, n):
                    a[r][c] -= f * a[i][c]
    return det


def solve_real(A, b):
    """Gauss elimination with partial pivoting, real."""
    n = len(A)
    a = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[piv] = a[piv], a[i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            for c in range(i, n + 1):
                a[r][c] -= f * a[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (a[i][n] - sum(a[i][c] * x[c] for c in range(i + 1, n))) / a[i][i]
    return x


def trapz(ys, fs):
    return sum(0.5 * (fs[i] + fs[i + 1]) * (ys[i + 1] - ys[i]) for i in range(len(ys) - 1))


# ─────────────────────────────────────────────── 1. the wing box, section by section
# The box layer 2 assumed (15-55 % chord, its aeroelastic_report) is built here
# with its own members. The spar caps and the web are layer 2's, imported by
# calling sd.spar_size() on layer 2's own ultimate loads; the rear web that
# closes the cell, the skin, the ribs and the aileron are this file's, and
# each is either derived from a layer-1/2 figure or ASSUMED and marked.
_YS_SD, _W_SD, _SH_ULT, _MO_ULT = sd.spanwise_loads(N_LIMIT_POS * SF_ULT)
SPAR = sd.spar_size(_MO_ULT[0], _SH_ULT[0])
_, _, _SH_LIM, _MO_LIM = sd.spanwise_loads(N_LIMIT_POS)
A_CAP_ROOT = SPAR["A_cap"]
T_WEB = SPAR["t_web"]
BOX_X_FRONT = lam.X_FRONT_WEB if HAVE_LAM else 0.15   # front web — layer 2's box (lam lays it)
BOX_X_REAR = lam.X_REAR_WEB if HAVE_LAM else 0.55     # rear web — the same box
BOX_WIDTH_FRAC = BOX_X_REAR - BOX_X_FRONT
BOX_DEPTH_FACTOR = 0.86   # box depth = 0.86 x max thickness — layer 2's spar depth (sd.spar_size)
X_EA_FRAC = lam.X_EA if HAVE_LAM else 0.5 * (BOX_X_FRONT + BOX_X_REAR)   # shear centre of a
#                           uniform-wall cell is its centroid
X_CAPS_FRAC = pd.XC_MAX_T # the caps sit at max thickness, where layer 2 gave them their depth
X_AC_FRAC = pd.X_AC_WING  # aerodynamic centre, 25 % chord
SKIN_PLIES = 2            # FALLBACK ONLY (lam absent) — +/-45 wet-laid skin over the torsion box
#                           (15-55 % chord, both faces), two plies: this file's v1 box
T_SKIN = SKIN_PLIES * MIN_PLY
SHELL_PLIES = 1           # ASSUMED — the shell outside the box: one +/-45 ply on a foam core,
#                           the sailplane-class sandwich; the D-nose cell it forms is NOT
#                           credited to GJ (conservative for torsion, stated)
T_SHELL = SHELL_PLIES * MIN_PLY
SHELL_CORE_T = 0.003      # m foam core under the shell ply — ASSUMED
# The +/-45 skin's spanwise modulus is a BOUND, not a value: `lam` derives it by
# CLT, free (sigma_y = 0) to restrained (eps_y = 0). `lam`'s sandwich skin does not
# buckle at ultimate, so the band is the restraint bound, not a post-buckled one.
# Fallback (lam absent): layer 2's E_WEB fully effective, and 30 % post-buckled
# effective width for a thin monolithic skin (Bruhn C7) — ASSUMED.
E_SKIN_HI = lam.E_WEB_RESTRAINED if HAVE_LAM else E_WEB
E_SKIN_LO = lam.E_WEB_FREE if HAVE_LAM else 0.30 * E_WEB
SKIN_EFF_LO = E_SKIN_LO / E_SKIN_HI
SKIN_LABELS = ("restrained", "free") if HAVE_LAM else ("100%", f"{SKIN_EFF_LO:.0%}")
RIB_PITCH = 0.15          # m — ASSUMED, sailplane practice for a thin +/-45 skin
RIB_CORE_T = 0.003        # m foam core in the rib sandwich — ASSUMED
RIB_CORE_RHO = 60.0       # kg/m^3 PVC foam — class figure
RIB_PLIES = 1             # +/-45 per face — ASSUMED
AIRFOIL_AREA_FACTOR = 0.68   # section area = 0.68 c t_max for a 14 % low-Re section — ASSUMED (SD7062 planimetered ~0.67-0.69)
AIRFOIL_PERIM_FACTOR = 2.0 * (1 + 0.2 * pd.TC_WING)   # wetted perimeter / chord — layer 1's swet rule
X_SKIN_CG_FRAC = 0.45     # centroid of the skin perimeter — ASSUMED (a 14 % section with max t at 28 %)
X_RIB_CG_FRAC = 0.42      # centroid of the section area — ASSUMED
AIL_KG_M2 = 2 * RIB_PLIES * MIN_PLY * RHO_CFRP + 0.006 * RIB_CORE_RHO + 0.30   # aileron areal
#                           density: two-ply skins both faces on a 6 mm core + 0.30 kg/m^2
#                           hinges, horn, TE — ASSUMED build-up
X_AIL_CG_FRAC = 1.0 - 0.5 * pd.FRAC_AILERON_C   # aileron CG at mid aileron chord
Y_AIL_IN = (1 - pd.FRAC_AILERON_B) * B / 2
SERVO_EACH = pd.SERVO_MASS / 5.0    # layer 1 (CITED dyn ACTUATION_MASS): 5 servos + linkages.
#                                     In the MODES as point masses (they are on the structure);
#                                     NOT in the wing/tail mass rows — `dyn` owns them (A-4, A-5)
X_SERVO_FRAC = 0.60        # layer 1's X_SERVO_WING is at 60 % MAC
Y_SERVO = 0.5 * (Y_AIL_IN + B / 2)
MISC_STRUCT_FRAC = 0.10   # ASSUMED — adhesive, paint, LE/TE closeouts, root fitting, as a fraction
#                           of the structural mass built up here
Z_MAST_GIMBAL = -0.12     # m below the wing reference plane — layer 1 hangs it at Z_WING - 0.12
X_MAST_FRAC = 0.40        # layer 1: X_MAST_GIMBAL at 40 % MAC
N_EL = 24                 # elements per semi-span
NODES = [B / 2 * i / N_EL for i in range(N_EL + 1)]


def chord(y):
    return sd.chord_planform(y)


def cap_area(y):
    """Layer 2's cap taper law: area follows the ultimate moment, floored."""
    M0 = _MO_ULT[0]
    M = _interp(_YS_SD, _MO_ULT, y)
    return A_CAP_ROOT * max(sd.CAP_TAPER_FLOOR, M / M0)


def _interp(xs, fs, x):
    if x <= xs[0]:
        return fs[0]
    if x >= xs[-1]:
        return fs[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x - xs[lo]) / (xs[hi] - xs[lo])
    return fs[lo] + t * (fs[hi] - fs[lo])


def section_v1(y, skin_E=E_SKIN_HI, t_skin=T_SKIN, t_web=T_WEB, A_cap=None):
    """FALLBACK (and layer 2's cell for comparison): this file's own v1 box.
    Section properties at station y: EI (bending about the chord line),
    GJ (Bredt, closed cell 15-55 % chord), mass per unit length by member,
    section CG (fraction of chord aft of LE), and the pitch inertia per unit
    length about the elastic axis. Everything per unit span."""
    c = chord(y)
    t_max = pd.TC_WING * c
    h = BOX_DEPTH_FACTOR * t_max
    w = BOX_WIDTH_FRAC * c
    A_cap = cap_area(y) if A_cap is None else A_cap
    # bending stiffness: caps at +/- h/2, two webs (h^3/12 each), two skins of width w at +/- h/2
    EI_caps = E_UD * 2 * A_cap * (h / 2) ** 2
    EI_webs = E_WEB * 2 * t_web * h ** 3 / 12
    EI_skin = skin_E * 2 * (t_skin * w) * (h / 2) ** 2
    EI = EI_caps + EI_webs + EI_skin
    # torsion, Bredt: GJ = 4 A^2 / (sum ds/(G t))
    A_cell = h * w
    path = 2 * w / (G_WEB * t_skin) + 2 * h / (G_WEB * t_web)
    GJ = 4 * A_cell ** 2 / path
    # mass per unit length, member by member (kg/m) and chordwise position (fraction of c)
    m_caps = 2 * A_cap * RHO_CFRP
    m_webs = 2 * t_web * h * RHO_CFRP
    # skin: the box faces at t_skin (both surfaces, width w each), the rest of
    # the perimeter as the one-ply shell on its foam core
    perim = AIRFOIL_PERIM_FACTOR * c
    m_skin = (2 * w * t_skin * RHO_CFRP
              + (perim - 2 * w) * (T_SHELL * RHO_CFRP + SHELL_CORE_T * RIB_CORE_RHO))
    rib_area = AIRFOIL_AREA_FACTOR * c * t_max
    m_rib_each = rib_area * (2 * RIB_PLIES * MIN_PLY * RHO_CFRP + RIB_CORE_T * RIB_CORE_RHO)
    m_ribs = m_rib_each / RIB_PITCH
    in_ail = y >= Y_AIL_IN
    m_ail = AIL_KG_M2 * pd.FRAC_AILERON_C * c if in_ail else 0.0
    members = [("caps", m_caps, X_CAPS_FRAC), ("webs", m_webs, X_EA_FRAC),
               ("skin", m_skin, X_SKIN_CG_FRAC), ("ribs", m_ribs, X_RIB_CG_FRAC),
               ("aileron", m_ail, X_AIL_CG_FRAC)]
    m_struct = m_caps + m_webs + m_skin + m_ribs
    members.append(("misc (adhesive, paint, closeouts)", MISC_STRUCT_FRAC * m_struct, X_RIB_CG_FRAC))
    m_tot = sum(mm for _, mm, _ in members)
    x_cg = sum(mm * xx for _, mm, xx in members) / m_tot
    # pitch inertia about the EA per unit span: each member as a point at its
    # chordwise station plus its own chordwise spread (skin and ribs ~ c^2/12,
    # aileron ~ (0.25 c)^2/12, caps/webs at their station only)
    I_ea = 0.0
    for name, mm, xx in members:
        own = (c ** 2 / 12 if name in ("skin", "ribs", "misc (adhesive, paint, closeouts)")
               else (pd.FRAC_AILERON_C * c) ** 2 / 12 if name == "aileron" else 0.0)
        I_ea += mm * (own + ((xx - X_EA_FRAC) * c) ** 2)
    return dict(c=c, h=h, w=w, A_cap=A_cap, EI=EI, EI_caps=EI_caps, EI_webs=EI_webs,
                EI_skin=EI_skin, GJ=GJ, m=m_tot, x_cg=x_cg, I_ea=I_ea, members=members,
                x_ea=X_EA_FRAC, m_ail=m_ail)


_SEC_CACHE = {}


def section(y, skin_E=E_SKIN_HI, t_skin=None):
    """Section properties at station y, per unit span: EI (bending about the
    chord line) by member, GJ (Bredt), mass per unit length by member with
    each member's chordwise station, the section CG (fraction of chord aft of
    the LE), the pitch inertia about the elastic axis, and the aileron's
    share. ON `lam` (re-baseline 2): its as-laid caps, webs and sandwich box
    skin (lam.wing_section_stiffness) and its mass line (lam.wing_line_members)
    — the wing this file flutters is the wing `lam` lays. t_skin overrides the
    box skin's face thickness (the sensitivity lever). Without `lam`: the v1
    box of this file (section_v1)."""
    key = (y, skin_E, t_skin)
    if key in _SEC_CACHE:
        return _SEC_CACHE[key]
    if not HAVE_LAM:
        out = section_v1(y, skin_E=skin_E, t_skin=T_SKIN if t_skin is None else t_skin)
        _SEC_CACHE[key] = out
        return out
    st = lam.wing_section_stiffness(y, skin_E, t_faces=t_skin)
    c = st["c"]
    mem = lam.wing_line_members(y)
    members = [(nm, mm, xx) for nm, mm, xx, _ in mem]
    m_tot = sum(mm for _, mm, _ in members)
    x_cg = sum(mm * xx for _, mm, xx in members) / m_tot
    I_ea = sum(mm * ((ext * c) ** 2 / 12 + ((xx - X_EA_FRAC) * c) ** 2) for _, mm, xx, ext in mem)
    m_ail = sum(mm for nm, mm, _ in members if nm.startswith("aileron"))
    out = dict(c=c, h=st["h"], w=st["w"], A_cap=st["A_cap"], EI=st["EI"], EI_caps=st["EI_caps"],
               EI_webs=st["EI_webs"], EI_skin=st["EI_skin"], GJ=st["GJ"], m=m_tot, x_cg=x_cg,
               I_ea=I_ea, members=members, x_ea=X_EA_FRAC, m_ail=m_ail, t_faces=st["t_faces"])
    _SEC_CACHE[key] = out
    return out


def _mast_x_frac():
    if HAVE_LAM:
        return lam._x_frac_of_station(pd.X_MAST_GIMBAL, pd.Y_MAST_GIMBAL)
    return X_MAST_FRAC


def point_masses():
    """[(y, kg, x/c, z m)] hung on one semi-span: the aileron servo (`dyn`'s
    mass, on the structure for the modes), the mast gimbal at layer 1's
    station, and `lam`'s point items (root pads, the pylon hardpoint, the
    aileron end ribs and balance mass)."""
    pts = [(Y_SERVO, SERVO_EACH, X_SERVO_FRAC, 0.0),
           (pd.Y_MAST_GIMBAL, pd.MAST_GIMBAL_MASS, _mast_x_frac(), Z_MAST_GIMBAL)]
    if HAVE_LAM:
        pts += [(y, kg, xf, 0.0) for _nm, y, kg, xf in lam.WING_POINTS]
    return pts


def wing_mass_buildup(skin_E=E_SKIN_HI):
    """Bottom-up wing STRUCTURE, both wings, by member (no servos — `dyn`'s —
    and no balance masses, added below): the line integrated on 401 stations
    plus the structural point items."""
    ys = [B / 2 * i / 400 for i in range(401)]
    rows = {}
    for k, y in enumerate(ys):
        sec = section(y, skin_E=skin_E)
        for name, mm, _ in sec["members"]:
            rows.setdefault(name, [0.0] * len(ys))[k] += mm
    out = [(name, 2 * trapz(ys, vals)) for name, vals in rows.items()]
    if HAVE_LAM:
        for nm, _y, kg, _x in lam.WING_POINTS:
            if not nm.startswith("aileron balance"):
                out.append((nm + " (x2)", 2 * kg))
    return out


WING_MASS_ROWS = wing_mass_buildup()
M_WING_STRUCT = sum(v for _, v in WING_MASS_ROWS)          # both wings, no balance mass, no servos
WING_ROW_NAME_L1, WING_ROW_L1 = [(r[0], r[1]) for r in pd.MASS_ITEMS if r[0].startswith("wing structure")][0]


# ─────────────────────────────────────────────────── 2. beam finite elements
def bending_fe(nodes, EI_of, m_of, points=(), clamped=True, springs=()):
    """Euler-Bernoulli Hermite beam. nodes: station list; EI_of(y), m_of(y)
    evaluated at element mid-points; points: [(y, kg)] lumped at the nearest
    node's translation; springs: [(y, N/m)] translational springs at the
    nearest node (the booms under the tail). Clamped at node 0 if `clamped`,
    else free-free (the tail on its booms). Returns (K, M, dof_map) with
    dof_map giving the global index of (node, 0=w, 1=slope) or None."""
    n = len(nodes)
    ndof = 2 * n
    K, M = zeros(ndof), zeros(ndof)
    for e in range(n - 1):
        L = nodes[e + 1] - nodes[e]
        ym = 0.5 * (nodes[e] + nodes[e + 1])
        EI, mu = EI_of(ym), m_of(ym)
        ke = [[12, 6 * L, -12, 6 * L],
              [6 * L, 4 * L * L, -6 * L, 2 * L * L],
              [-12, -6 * L, 12, -6 * L],
              [6 * L, 2 * L * L, -6 * L, 4 * L * L]]
        me = [[156, 22 * L, 54, -13 * L],
              [22 * L, 4 * L * L, 13 * L, -3 * L * L],
              [54, 13 * L, 156, -22 * L],
              [-13 * L, -3 * L * L, -22 * L, 4 * L * L]]
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for i in range(4):
            for j in range(4):
                K[idx[i]][idx[j]] += EI / L ** 3 * ke[i][j]
                M[idx[i]][idx[j]] += mu * L / 420 * me[i][j]
    for y, kg in points:
        k = min(range(n), key=lambda i: abs(nodes[i] - y))
        M[2 * k][2 * k] += kg
    for y, kN in springs:
        k = min(range(n), key=lambda i: abs(nodes[i] - y))
        K[2 * k][2 * k] += kN
    keep = list(range(2, ndof)) if clamped else list(range(ndof))
    Kr = [[K[i][j] for j in keep] for i in keep]
    Mr = [[M[i][j] for j in keep] for i in keep]
    return Kr, Mr, keep


def torsion_fe(nodes, GJ_of, I_of, points=(), clamped=True, springs=()):
    """Linear torsion elements, consistent mass. points: [(y, kg m^2)];
    springs: [(y, Nm/rad)] torsional springs (the booms' torsion)."""
    n = len(nodes)
    K, M = zeros(n), zeros(n)
    for e in range(n - 1):
        L = nodes[e + 1] - nodes[e]
        ym = 0.5 * (nodes[e] + nodes[e + 1])
        GJ, Ith = GJ_of(ym), I_of(ym)
        for i, j, kk, mm in ((0, 0, 1, 2), (0, 1, -1, 1), (1, 0, -1, 1), (1, 1, 1, 2)):
            K[e + i][e + j] += GJ / L * kk
            M[e + i][e + j] += Ith * L / 6 * mm
    for y, I in points:
        k = min(range(n), key=lambda i: abs(nodes[i] - y))
        M[k][k] += I
    for y, kt in springs:
        k = min(range(n), key=lambda i: abs(nodes[i] - y))
        K[k][k] += kt
    keep = list(range(1, n)) if clamped else list(range(n))
    Kr = [[K[i][j] for j in keep] for i in keep]
    Mr = [[M[i][j] for j in keep] for i in keep]
    return Kr, Mr, keep


def modes_from(K, M, n_modes):
    """Lowest n_modes of K phi = w^2 M phi -> [(f Hz, phi, gen. mass)]."""
    vals, vecs = generalized_eig(K, M)
    out = []
    for j in range(min(n_modes, len(vals))):
        lam = vals[j]
        phi = vecs[j]
        gm = sum(phi[i] * sum(M[i][k] * phi[k] for k in range(len(phi))) for i in range(len(phi)))
        out.append((math.sqrt(max(lam, 0.0)) / (2 * math.pi), phi, gm))
    return out


def wing_modes(skin_E=E_SKIN_HI, gj_scale=1.0, ei_scale=1.0, mass_scale=1.0,
               n_bend=3, n_tors=2, nodes=None, with_points=True):
    """First n_bend bending and n_tors torsion modes of the cantilevered
    semi-span. Bending shapes are returned as translations at the nodes
    (root included, = 0), torsion shapes as rotations at the nodes, both
    normalised to unit tip value; the generalised masses go with that
    normalisation."""
    nodes = NODES if nodes is None else nodes
    pts = point_masses() if with_points else []
    EI_of = lambda y: ei_scale * section(y, skin_E=skin_E)["EI"]
    m_of = lambda y: mass_scale * section(y, skin_E=skin_E)["m"]
    GJ_of = lambda y: gj_scale * section(y, skin_E=skin_E)["GJ"]
    I_of = lambda y: mass_scale * section(y, skin_E=skin_E)["I_ea"]
    Kb, Mb, keepb = bending_fe(nodes, EI_of, m_of,
                               points=[(y, kg) for y, kg, _, _ in pts])
    ptI = []
    for y, kg, xf, z in pts:
        c = chord(y)
        ptI.append((y, kg * (((xf - X_EA_FRAC) * c) ** 2 + z ** 2)))
    Kt, Mt, keept = torsion_fe(nodes, GJ_of, I_of, points=ptI)
    bend = []
    for f, phi, gm in modes_from(Kb, Mb, n_bend):
        full = [0.0] * (2 * len(nodes))
        for i, g in enumerate(keepb):
            full[g] = phi[i]
        w = [full[2 * k] for k in range(len(nodes))]
        tip = w[-1] if abs(w[-1]) > 1e-12 else 1.0
        bend.append(dict(f=f, shape=[x / tip for x in w], slope=[full[2 * k + 1] / tip for k in range(len(nodes))],
                         gm=gm / tip ** 2, kind="bending"))
    tors = []
    for f, psi, gm in modes_from(Kt, Mt, n_tors):
        full = [0.0] * len(nodes)
        for i, g in enumerate(keept):
            full[g] = psi[i]
        tip = full[-1] if abs(full[-1]) > 1e-12 else 1.0
        tors.append(dict(f=f, shape=[x / tip for x in full], gm=gm / tip ** 2, kind="torsion"))
    return bend, tors


def tip_deflection_box(skin_E=E_SKIN_HI, E_scale=1.0, n_factor=N_LIMIT_POS):
    """Double-integrate M/EI on the FULL box (caps + webs + skins) at limit
    load, on layer 2's own Schrenk moment — the proof-test prediction."""
    ys, w, sh, mo = sd.spanwise_loads(n_factor)
    dy = ys[1] - ys[0]
    slope, defl = 0.0, 0.0
    for y, M in zip(ys, mo):
        EI = E_scale * section(y, skin_E=skin_E)["EI"]
        slope += M / EI * dy
        defl += slope * dy
    return defl


E_SCATTER = 0.10          # ASSUMED — +/-10 % on the laminate moduli, first-article coupon scatter
#                           for a wet layup before `lam`'s coupons narrow it
MODES_HI = wing_modes(skin_E=E_SKIN_HI)          # skin fully effective
MODES_LO = wing_modes(skin_E=E_SKIN_LO)          # skin 30 % effective
F1_BEND_HI = MODES_HI[0][0]["f"]
F1_BEND_LO = MODES_LO[0][0]["f"]
F1_BEND = 0.5 * (F1_BEND_HI + F1_BEND_LO)
F2_BEND, F3_BEND = MODES_HI[0][1]["f"], MODES_HI[0][2]["f"]
F1_TORS_HI, F2_TORS_HI = MODES_HI[1][0]["f"], MODES_HI[1][1]["f"]
F1_TORS = F1_TORS_HI
TIP_DEFL_HI = tip_deflection_box(skin_E=E_SKIN_HI)     # stiff bound (small)
TIP_DEFL_LO = tip_deflection_box(skin_E=E_SKIN_LO)     # soft bound (large)
TIP_DEFL = 0.5 * (TIP_DEFL_HI + TIP_DEFL_LO)
TIP_DEFL_MIN = tip_deflection_box(skin_E=E_SKIN_HI, E_scale=1 + E_SCATTER)
TIP_DEFL_MAX = tip_deflection_box(skin_E=E_SKIN_LO, E_scale=1 - E_SCATTER)
TIP_DEFL_SD = sd.tip_deflection(A_CAP_ROOT)
GJ_SD_ROOT = section_v1(0.0, t_skin=T_WEB)["GJ"]   # layer 2's cell: web-thickness skins all round


def box_description():
    """Lines describing the box the modes are built on (lam's, or the v1 fallback)."""
    if HAVE_LAM:
        z0 = lam.WING_ZONES[0]
        return [
            f"  THE BOX `lam` LAYS (re-baseline 2; SOURCE fischer26e_lam): cell {BOX_X_FRONT:.0%}-{BOX_X_REAR:.0%} "
            f"chord on the contour, elastic axis {X_EA_FRAC:.0%} c (cell centroid)",
            f"  caps: {lam.cap_plies(0.0)} UD plies x {lam.CAP_WIDTH*1000:.0f} mm at the root "
            f"({lam.wing_section_stiffness(0.0)['A_cap']*1e6:.1f} mm^2), ply-dropped outboard; E {lam.E_UD_LAM/ PA_PER_GPA:.1f} GPa",
            f"  webs: front {lam.WEB_SCHED[0][1]} / rear {lam.WEB_SCHED[0][2]} plies +/-45 twill at the root; G "
            f"{lam.G_WEB_LAM/ PA_PER_GPA:.1f} GPa (CLT; layer 2's G_WEB {sd.G_WEB/ PA_PER_GPA:.0f})",
            f"  box skin: {lam.cand_str(z0['box'][0])} at the root ({section(0.0)['t_faces']*1000:.2f} mm of faces a "
            f"surface), sandwich shell elsewhere; ribs at {z0['a']*1000:.0f} mm; aileron, balance, hardpoints, "
            f"adhesive and paint on `lam`'s mass line",
            f"  skin spanwise modulus band: {E_SKIN_LO/ PA_PER_GPA:.1f}-{E_SKIN_HI/ PA_PER_GPA:.1f} GPa (+/-45 free .. restrained, "
            f"CLT; the sandwich does not buckle at ultimate, so no post-buckled bound)"]
    return [
        f"  FALLBACK BOX (`lam` absent): cell {BOX_X_FRONT:.0%}-{BOX_X_REAR:.0%} chord (layer 2's box), depth "
        f"{BOX_DEPTH_FACTOR:.2f} t_max, elastic axis {X_EA_FRAC:.0%} chord",
        f"  caps: layer 2's {A_CAP_ROOT*1e6:.1f} mm^2 root on its moment law; webs {T_WEB*1000:.2f} mm front and rear",
        f"  skin: box faces {SKIN_PLIES} plies +/-45 = {T_SKIN*1000:.2f} mm (ASSUMED); shell {SHELL_PLIES} ply on "
        f"{SHELL_CORE_T*1000:.0f} mm foam; ribs at {RIB_PITCH*1000:.0f} mm; aileron {AIL_KG_M2:.2f} kg/m^2 (ASSUMED)",
        f"  skin spanwise modulus band: {E_SKIN_LO/ PA_PER_GPA:.1f}-{E_SKIN_HI/ PA_PER_GPA:.1f} GPa ({SKIN_EFF_LO:.0%} post-buckled "
        f"to fully effective)"]


def section_report():
    print()
    print("=" * 78)
    print("1. THE WING BOX — members, EI(y), GJ(y), m(y), section CG (per semi-span)")
    print("=" * 78)
    for line in box_description():
        print(line)
    print()
    print(f"  {'y m':>6s}{'c m':>7s}{'h mm':>7s}{'EI Nm^2':>10s}{'  caps':>7s}{'  skin':>7s}{'GJ Nm^2':>10s}"
          f"{'m kg/m':>8s}{'x_cg/c':>8s}{'I_ea':>9s}")
    for i in range(0, N_EL + 1, 4):
        y = NODES[i]
        s_ = section(y)
        print(f"  {y:6.3f}{s_['c']:7.3f}{s_['h']*1000:7.1f}{s_['EI']:10,.0f}{s_['EI_caps']/s_['EI']:7.0%}"
              f"{s_['EI_skin']/s_['EI']:7.0%}{s_['GJ']:10,.0f}{s_['m']:8.3f}{s_['x_cg']:8.3f}{s_['I_ea']:9.4f}")
    r = section(0.0)
    print(f"  (EI at the restrained bound.) Root GJ {r['GJ']:,.0f} Nm^2 against layer 2's {GJ_SD_ROOT:,.0f} Nm^2 "
          f"(its rectangular cell, web-thickness skins, G_WEB) -> {r['GJ']/GJ_SD_ROOT:.2f}x")
    aft = [section(y)["x_cg"] > X_EA_FRAC for y in NODES]
    print(f"  section CG {section(0.0)['x_cg']:.1%} c at root, {section(B/2)['x_cg']:.1%} c at tip — "
          f"{'aft of' if all(aft) else 'straddling' if any(aft) else 'ahead of'} the {X_EA_FRAC:.0%} c elastic axis"
          f"{': the classic flutter geometry' if any(aft) else ''}")
    print()
    print("  WING MASS, BOTTOM-UP (both wings; no servos — `dyn` owns them, A-4)")
    for name, kg in WING_MASS_ROWS:
        print(f"    {name:40s}{kg:8.3f} kg")
    print(f"    {'structure':40s}{M_WING_STRUCT:8.3f} kg")
    print(f"    {'aileron balance masses (2)':40s}{2*M_BAL_AIL_EACH:8.3f} kg")
    print(f"    {'WING ROW':40s}{M_WING_TOTAL:8.3f} kg = {M_WING_TOTAL/S:.3f} kg/m^2")
    if HAVE_LAM:
        print(f"    `lam`'s row {lam.M_WING_ROW:.3f} kg: this file's integration of its line {WING_VS_LAM:+.2%}")
    print(f"    (layer 2's spar alone: {sd.spar_mass(SPAR)[0]:.2f} kg; the second web, the shell and the ribs are the rest)")


def modes_report():
    print()
    print("=" * 78)
    print("2. WING MODES — cantilevered semi-span, Hermite/linear FE, Jacobi eigen-solver")
    print("=" * 78)
    print(f"  {N_EL} elements, {2*N_EL} bending DOF, {N_EL} torsion DOF; mast gimbal {pd.MAST_GIMBAL_MASS:.2f} kg at "
          f"y {pd.Y_MAST_GIMBAL:.3f} m and the aileron servo {SERVO_EACH:.3f} kg (`dyn`'s) at y {Y_SERVO:.3f} m lumped"
          f"{', with lam' + chr(39) + 's ' + str(len(lam.WING_POINTS)) + ' point items' if HAVE_LAM else ''}")
    print(f"  {'mode':22s}{'skin ' + SKIN_LABELS[0]:>12s}{'skin ' + SKIN_LABELS[1]:>12s}{'band Hz':>18s}   gen. mass (unit tip)")
    bh, th = MODES_HI
    bl, tl = MODES_LO
    for i in range(3):
        print(f"  {'bending ' + str(i+1):22s}{bh[i]['f']:12.2f}{bl[i]['f']:12.2f}"
              f"{format(bl[i]['f'], '.1f') + '-' + format(bh[i]['f'], '.1f'):>18s}   {bh[i]['gm']:.3f} kg")
    for i in range(2):
        print(f"  {'torsion ' + str(i+1):22s}{th[i]['f']:12.2f}{tl[i]['f']:12.2f}"
              f"{format(tl[i]['f'], '.1f') + '-' + format(th[i]['f'], '.1f'):>18s}   {th[i]['gm']:.4f} kg m^2")
    print(f"  f1 bending PUBLISHED {F1_BEND:.2f} Hz, band {F1_BEND_LO:.2f}-{F1_BEND_HI:.2f} Hz from the skin-restraint bound alone;")
    print(f"  torsion does not see the bound (GJ is the box skin in shear, whose G is the +/-45 laminate's own).")
    print(f"  f_torsion / f_bending = {F1_TORS/F1_BEND:.2f} — a well-separated pair; the ratio is what sets the flutter margin.")
    print()
    print("  TIP DEFLECTION AT LIMIT LOAD ON THE FULL BOX — the proof-test prediction")
    print(f"  n = {N_LIMIT_POS:.2f} g, layer 2's Schrenk moment, EI = caps + webs + skins:")
    print(f"    skin {SKIN_LABELS[0]:14s}     {TIP_DEFL_HI*1000:7.1f} mm = {TIP_DEFL_HI/(B/2):.2%} of semi-span")
    print(f"    skin {SKIN_LABELS[1]:14s}     {TIP_DEFL_LO*1000:7.1f} mm = {TIP_DEFL_LO/(B/2):.2%}")
    print(f"    PREDICTION              {TIP_DEFL*1000:7.1f} mm  (mid-band)")
    print(f"    first-article acceptance band {TIP_DEFL_MIN*1000:.0f}-{TIP_DEFL_MAX*1000:.0f} mm "
          f"(skin bound x laminate modulus +/-{E_SCATTER:.0%}, ASSUMED scatter)")
    print(f"    layer 2 reads back {TIP_DEFL_SD*1000:.1f} mm ({sd.DEFL_LIMIT:.0%}) on caps alone: the skins and webs carry "
          f"{1 - section(0.0)['EI_caps']/section(0.0)['EI']:.0%} of the root EI at the")
    print(f"    upper bound and {1 - section(0.0, skin_E=E_SKIN_LO)['EI_caps']/section(0.0, skin_E=E_SKIN_LO)['EI']:.0%} at the lower, "
          f"which is the whole gap; the cap was sized to the target without them.")
    print(f"    R-FLUT-PROOF: static proof to limit load on the first article; tip deflection inside "
          f"{TIP_DEFL_MIN*1000:.0f}-{TIP_DEFL_MAX*1000:.0f} mm,")
    print(f"    permanent set < 1 mm on unload, no audible ply failure. Outside the band, the box as built is not the")
    print(f"    laminate {'`lam` lays' if HAVE_LAM else 'this file assumed'}: re-run this file on the measured stiffness.")


# ────────────────────────────────────────── 3. unsteady aerodynamics and p-k
# Theodorsen's lift and moment per unit span for a section plunging w (UP,
# positive) and pitching alpha (nose-up) about an axis a semi-chords aft of
# mid-chord, written in the Laplace variable p so the apparent-mass terms are
# exact and the circulatory terms carry C(k) at the harmonic reduced
# frequency k = |Im p| b_ref / V. Jones' approximation to C(k): valid to ~2 %
# for 0 < k < 1 (Bisplinghoff table 5-1); this file's k at flutter is printed
# and checked against that band. Strip theory with the 3-D lift-slope ratio
# on the circulatory part: the customary correction, adequate for AR >= 6.
def theodorsen_C(k):
    """R. T. Jones' two-term approximation to Theodorsen's function."""
    if k < 1e-9:
        return complex(1.0, 0.0)
    return 1.0 - 0.165 / (1.0 - 0.0455j / k) - 0.335 / (1.0 - 0.3j / k)


def strip_aero(p, V, rho, b, a, C, slope_ratio):
    """Coefficients (per unit span) of lift L = Lw w + La alpha and moment
    about the pitch axis M = Mw w + Ma alpha, w up, alpha nose-up, for the
    Laplace variable p. Bisplinghoff eq. 5-350 with h = -w."""
    Cc = C * slope_ratio
    nc = math.pi * rho * b * b            # non-circulatory apparent mass
    cc = 2 * math.pi * rho * V * b        # circulatory
    Lw = -nc * p * p - cc * Cc * p
    La = nc * (V * p - b * a * p * p) + cc * Cc * (V + b * (0.5 - a) * p)
    Mw = -nc * b * a * p * p - cc * b * (a + 0.5) * Cc * p
    Ma = (-nc * (V * b * (0.5 - a) * p + b * b * (0.125 + a * a) * p * p)
          + cc * b * (a + 0.5) * Cc * (V + b * (0.5 - a) * p))
    return Lw, La, Mw, Ma


class ModalFlutterModel:
    """A set of modes on a lifting surface, each given by translation phi(y)
    (up) at the reference axis and rotation psi(y) (nose-up) at the nodes,
    with generalised mass, stiffness, the section semi-chord b(y), the axis
    position a(y) and a coupling mass matrix. The p-k determinant is built
    from strip theory on the same nodes."""

    def __init__(self, nodes, modes, Mgen, Kgen, b_of, a_of, slope_ratio, q_ratio=1.0,
                 b_ref=None, label=""):
        self.nodes = nodes
        self.modes = modes            # list of dict(phi=[...], psi=[...], f=Hz)
        self.M = Mgen                 # full generalised mass matrix (with coupling)
        self.K = Kgen                 # diagonal generalised stiffness
        self.b = [b_of(y) for y in nodes]
        self.a = [a_of(y) for y in nodes]
        self.slope_ratio = slope_ratio
        self.q_ratio = q_ratio        # dynamic-pressure ratio at the surface
        self.b_ref = b_ref if b_ref else 0.5 * MAC
        self.label = label
        self.n = len(modes)

    def aero_matrix(self, p, V, rho):
        """Q_ij(p): generalised force on mode i per unit q_j, integrated over
        the span with the trapezoid rule on the nodes."""
        n, ys = self.n, self.nodes
        k_ref = abs(p.imag) * self.b_ref / V if V > 0 else 0.0
        Q = [[complex(0.0)] * n for _ in range(n)]
        coeffs = []
        for m_, y in enumerate(ys):
            b = self.b[m_]
            k_loc = k_ref * b / self.b_ref
            C = theodorsen_C(k_loc)
            coeffs.append(strip_aero(p, V, rho * self.q_ratio, b, self.a[m_], C, self.slope_ratio))
        for i in range(n):
            phi_i, psi_i = self.modes[i]["phi"], self.modes[i]["psi"]
            for j in range(n):
                phi_j, psi_j = self.modes[j]["phi"], self.modes[j]["psi"]
                f = []
                for m_ in range(len(ys)):
                    Lw, La, Mw, Ma = coeffs[m_]
                    L = Lw * phi_j[m_] + La * psi_j[m_]
                    Mo = Mw * phi_j[m_] + Ma * psi_j[m_]
                    f.append(phi_i[m_] * L + psi_i[m_] * Mo)
                Q[i][j] = sum(0.5 * (f[m_] + f[m_ + 1]) * (ys[m_ + 1] - ys[m_])
                              for m_ in range(len(ys) - 1))
        return Q

    def det(self, p, V, rho):
        n = self.n
        Q = self.aero_matrix(p, V, rho)
        A = [[p * p * self.M[i][j] + (self.K[i][j] if i == j else 0.0) - Q[i][j]
              for j in range(n)] for i in range(n)]
        # scale by the stiffness so the determinant is O(1)
        scale = 1.0
        for i in range(n):
            scale *= self.K[i][i]
        return cdet(A) / scale

    def track_root(self, p0, V, rho, avoid=(), tol=1e-9, it_max=80):
        """Newton on det(p) with a numerical complex derivative, starting at
        p0. Roots already found at this speed (`avoid`) are deflated out so
        two nearly coincident modes cannot converge to the same root."""
        p = complex(p0)

        def f_defl(x):
            f = self.det(x, V, rho)
            for r in avoid:
                d = x - r
                f = f / d if abs(d) > 1e-12 else f / 1e-12
            return f

        for _ in range(it_max):
            f = f_defl(p)
            h = 1e-6 * max(abs(p), 1.0)
            df = (f_defl(p + h) - f) / h
            if abs(df) < 1e-300:
                break
            dp = f / df
            # damp large steps so the iteration does not jump to another mode
            if abs(dp) > 0.25 * max(abs(p), 1.0):
                dp *= 0.25 * max(abs(p), 1.0) / abs(dp)
            p -= dp
            if abs(dp) < tol * max(abs(p), 1.0):
                break
        return p

    def in_vacuo(self, with_labels=False):
        """Coupled in-vacuo frequencies from the full generalised mass matrix:
        the zero-speed limit of the p-k roots. With labels: the dominant
        uncoupled mode of each, by generalised-mass-weighted content."""
        vals, vecs = generalized_eig([[self.K[i][j] if i == j else 0.0 for j in range(self.n)]
                                      for i in range(self.n)], self.M)
        fs = [math.sqrt(max(v, 0.0)) / (2 * math.pi) for v in vals]
        if not with_labels:
            return fs
        labels = []
        for j in range(self.n):
            content = [self.M[i][i] * vecs[j][i] ** 2 for i in range(self.n)]
            i_dom = max(range(self.n), key=lambda i: content[i])
            kind = self.modes[i_dom]["kind"]
            rank = sum(1 for i in range(i_dom + 1) if self.modes[i]["kind"] == kind)
            labels.append(f"{kind} {rank}")
        return fs, labels

    def sweep(self, V_max, rho=RHO_SL, dV=1.0, V_min=None):
        """p-k sweep: every mode tracked from its in-vacuo root. Returns rows of
        (V, [(f Hz, zeta, k_ref)] per mode)."""
        f0 = self.in_vacuo()
        roots = [complex(0.0, 2 * math.pi * f) for f in f0]
        rows = []
        V = dV if V_min is None else V_min
        while V <= V_max + 1e-9:
            new = []
            for j in range(self.n):
                pj = self.track_root(roots[j], V, rho, avoid=new)
                new.append(pj)
            roots = new
            out = []
            for pj in roots:
                w = abs(pj)
                zeta = -pj.real / w if w > 0 else 0.0
                out.append((abs(pj.imag) / (2 * math.pi), zeta, abs(pj.imag) * self.b_ref / V))
            rows.append((V, out))
            V += dV
        return rows

    def flutter_speed(self, V_max, rho=RHO_SL, dV=1.0):
        """First zero-damping crossing over the sweep -> (V_f, f_f, mode,
        k_ref, rows). V_f = None if no mode goes unstable below V_max."""
        rows = self.sweep(V_max, rho, dV)
        for r in range(1, len(rows)):
            V0, m0 = rows[r - 1]
            V1, m1 = rows[r]
            for j in range(self.n):
                z0, z1 = m0[j][1], m1[j][1]
                # ignore a root that has collapsed to zero frequency (divergence path)
                if m1[j][0] < 0.05:
                    continue
                if z0 >= 0 > z1:
                    t = z0 / (z0 - z1)
                    Vf = V0 + t * (V1 - V0)
                    ff = m0[j][0] + t * (m1[j][0] - m0[j][0])
                    kk = m0[j][2] + t * (m1[j][2] - m0[j][2])
                    return Vf, ff, j, kk, rows
        return None, None, None, None, rows


def wing_flutter_model(modes=None, n_bend=2, n_tors=2, skin_E=E_SKIN_HI, gj_scale=1.0,
                       mass_scale=1.0, cg_shift=0.0, with_points=True):
    """Assemble the wing's modal flutter model: n_bend bending + n_tors
    torsion modes of the cantilever, inertial coupling through the section CG
    offset (and the hung masses), strip aerodynamics about the elastic axis.
    `cg_shift` moves every section CG aft by that fraction of chord (the
    sensitivity lever)."""
    bend, tors = wing_modes(skin_E=skin_E, gj_scale=gj_scale, mass_scale=mass_scale,
                            n_bend=n_bend, n_tors=n_tors, with_points=with_points) \
        if modes is None else modes
    nodes = NODES
    zero = [0.0] * len(nodes)
    mlist = []
    for md in bend[:n_bend]:
        mlist.append(dict(phi=md["shape"], psi=zero, f=md["f"], kind="bending"))
    for md in tors[:n_tors]:
        mlist.append(dict(phi=zero, psi=md["shape"], f=md["f"], kind="torsion"))
    n = len(mlist)
    # generalised mass: FE generalised masses on the diagonal, coupling
    # -int m (x_cg - x_ea) c phi psi dy between bending and torsion modes
    # (a point aft of the EA moves up by w - x theta)
    M = zeros(n)
    K = zeros(n)
    secs = [section(y, skin_E=skin_E) for y in nodes]
    pts = point_masses() if with_points else []
    for i in range(n):
        md = mlist[i]
        gm = (bend[i]["gm"] if i < n_bend else tors[i - n_bend]["gm"]) * mass_scale
        M[i][i] = gm
        K[i][i] = gm * (2 * math.pi * md["f"]) ** 2
    for i in range(n_bend):
        for j in range(n_bend, n):
            phi, psi = mlist[i]["phi"], mlist[j]["psi"]
            f = [-mass_scale * s_["m"] * (s_["x_cg"] + cg_shift - X_EA_FRAC) * s_["c"] * phi[m_] * psi[m_]
                 for m_, s_ in enumerate(secs)]
            val = trapz(nodes, f)
            for y, kg, xf, z in pts:
                k = min(range(len(nodes)), key=lambda q_: abs(nodes[q_] - y))
                val += -mass_scale * kg * (xf + cg_shift - X_EA_FRAC) * chord(y) * phi[k] * psi[k]
            M[i][j] = M[j][i] = val
    a_of = lambda y: 2 * X_EA_FRAC - 1.0
    b_of = lambda y: 0.5 * chord(y)
    return ModalFlutterModel(nodes, mlist, M, K, b_of, a_of,
                             slope_ratio=pd.wing_lift_slope() / (2 * math.pi), label="wing")


V_SWEEP_MAX = 10.0 * V_D   # the sweep ceiling: far enough that "no flutter below" is a statement
WING_MODEL = wing_flutter_model()
V_FLUT_WING, F_FLUT_WING, MODE_FLUT_WING, K_FLUT_WING, WING_ROWS = WING_MODEL.flutter_speed(V_SWEEP_MAX, dV=2.5)
WING_MODEL_LO = wing_flutter_model(skin_E=E_SKIN_LO)
V_FLUT_WING_LO, F_FLUT_WING_LO, _, _, _ = WING_MODEL_LO.flutter_speed(V_SWEEP_MAX, dV=2.5)
WING_BINARY = wing_flutter_model(n_bend=1, n_tors=1)
V_FLUT_BINARY, F_FLUT_BINARY, _, K_FLUT_BINARY, _ = WING_BINARY.flutter_speed(V_SWEEP_MAX, dV=2.5)


# ───────────────────────────────────────────── 4. divergence and reversal
# Static torsion on the same FE. Lift per span q c a (theta + ...), moment
# about the EA = lift x e with e = (x_ea - x_ac) c. Divergence: K_theta psi =
# q A psi, smallest q. Reversal: the q at which the aileron's rolling moment
# is cancelled by the twist it induces (Bisplinghoff ch. 8).
_THETA_F = math.acos(1 - 2 * (1 - pd.FRAC_AILERON_C))       # thin-airfoil flap angle
CL_DELTA_THEORY = 2 * (math.pi - _THETA_F + math.sin(_THETA_F))   # per rad, thin airfoil
CM_DELTA_THEORY = -0.5 * (math.sin(_THETA_F) - 0.5 * math.sin(2 * _THETA_F))   # about c/4
_VISCOUS = sd.TAU_A / (CL_DELTA_THEORY / (2 * math.pi))     # layer 2's tau against theory
CL_DELTA = 2 * math.pi * sd.TAU_A                           # = theory x the same knockdown
CM_DELTA = CM_DELTA_THEORY * _VISCOUS                       # about c/4, knocked down alike


def torsion_system(gj_scale=1.0, nodes=None):
    nodes = NODES if nodes is None else nodes
    GJ_of = lambda y: gj_scale * section(y)["GJ"]
    I_of = lambda y: section(y)["I_ea"]
    K, M, keep = torsion_fe(nodes, GJ_of, I_of)
    return K, keep, nodes


def aero_torsion_matrix(a_slope, nodes, keep, e_of, chord_of=None):
    """A_ij = int a c^2 (e/c) N_i N_j dy on linear shape functions: the
    consistent 'aerodynamic mass' of the divergence problem."""
    chord_of = chord if chord_of is None else chord_of
    n = len(nodes)
    A = zeros(n)
    for el in range(n - 1):
        L = nodes[el + 1] - nodes[el]
        ym = 0.5 * (nodes[el] + nodes[el + 1])
        c = chord_of(ym)
        coef = a_slope * c * c * e_of(ym)
        for i, j, mm in ((0, 0, 2), (0, 1, 1), (1, 0, 1), (1, 1, 2)):
            A[el + i][el + j] += coef * L / 6 * mm
    return [[A[i][j] for j in keep] for i in keep]


def divergence_q(gj_scale=1.0, e_frac=None):
    """Smallest divergence dynamic pressure of the cantilever (Pa) and the
    speed EAS. Solves K psi = q A psi via A' = L^-1 A L^-T on K's Cholesky:
    the largest eigenvalue of that is 1/q_D."""
    K, keep, nodes = torsion_system(gj_scale)
    e_of = (lambda y: X_EA_FRAC - X_AC_FRAC) if e_frac is None else (lambda y: e_frac)
    A = aero_torsion_matrix(pd.wing_lift_slope(), nodes, keep, e_of)
    vals, _ = generalized_eig(A, K)          # A psi = mu K psi, mu = 1/q
    mu = max(vals)
    if mu <= 0:
        return float("inf"), float("inf")
    q = 1.0 / mu
    return q, math.sqrt(2 * q / RHO_SL)


def reversal_q(gj_scale=1.0):
    """Aileron reversal dynamic pressure: the twist theta(q) from the
    aileron's pitching moment, solved statically with the aero stiffening,
    then the rolling moment per unit deflection; bisection on its zero."""
    K, keep, nodes = torsion_system(gj_scale)
    a_w = pd.wing_lift_slope()
    e_of = lambda y: X_EA_FRAC - X_AC_FRAC
    A = aero_torsion_matrix(a_w, nodes, keep, e_of)
    n = len(keep)

    def roll_per_delta(q):
        # torsion load from unit aileron deflection: q c^2 [Cm_delta + Cl_delta (x_ea - x_ac)] over the aileron span
        Fv = [0.0] * len(nodes)
        for el in range(len(nodes) - 1):
            L = nodes[el + 1] - nodes[el]
            ym = 0.5 * (nodes[el] + nodes[el + 1])
            if ym < Y_AIL_IN:
                continue
            c = chord(ym)
            mom = q * c * c * (CM_DELTA + CL_DELTA * (X_EA_FRAC - X_AC_FRAC))
            Fv[el] += mom * L / 2
            Fv[el + 1] += mom * L / 2
        F = [Fv[g] for g in keep]
        Aq = [[K[i][j] - q * A[i][j] for j in range(n)] for i in range(n)]
        th = solve_real(Aq, F)
        theta = [0.0] * len(nodes)
        for i, g in enumerate(keep):
            theta[g] = th[i]
        # rolling moment: int q c (a_w theta + Cl_delta [aileron]) y dy
        f = []
        for m_, y in enumerate(nodes):
            c = chord(y)
            f.append(q * c * (a_w * theta[m_] + (CL_DELTA if y >= Y_AIL_IN - 1e-9 else 0.0)) * y)
        rigid = sum(0.5 * ((q * chord(nodes[m_]) * (CL_DELTA if nodes[m_] >= Y_AIL_IN - 1e-9 else 0.0) * nodes[m_])
                           + (q * chord(nodes[m_ + 1]) * (CL_DELTA if nodes[m_ + 1] >= Y_AIL_IN - 1e-9 else 0.0) * nodes[m_ + 1]))
                    * (nodes[m_ + 1] - nodes[m_]) for m_ in range(len(nodes) - 1))
        return trapz(nodes, f), rigid

    q_div = divergence_q(gj_scale)[0]
    lo, hi = 1.0, 0.999 * q_div
    r_lo = roll_per_delta(lo)[0]
    if roll_per_delta(hi)[0] * r_lo > 0:
        return q_div, math.sqrt(2 * q_div / RHO_SL), roll_per_delta   # no reversal below divergence
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if roll_per_delta(mid)[0] * r_lo > 0:
            lo = mid
        else:
            hi = mid
    q = 0.5 * (lo + hi)
    return q, math.sqrt(2 * q / RHO_SL), roll_per_delta


def divergence_uniform(GJ, c, e_frac, a_slope, l, n_el=N_EL):
    """Divergence q of a UNIFORM cantilever on the same FE — the textbook
    case q_D = (pi/2)^2 GJ / (e c^2 a l^2) that selfcheck() compares against."""
    nodes = [l * i / n_el for i in range(n_el + 1)]
    K, M, keep = torsion_fe(nodes, lambda y: GJ, lambda y: 1.0)
    A = aero_torsion_matrix(a_slope, nodes, keep, lambda y: e_frac, chord_of=lambda y: c)
    vals, _ = generalized_eig(A, K)
    return 1.0 / max(vals)


Q_DIV, V_DIV = divergence_q()
Q_REV, V_REV, _ROLL_FN = reversal_q()


def roll_effectiveness(V):
    q = 0.5 * RHO_SL * V * V
    flex, rigid = _ROLL_FN(q)
    return flex / rigid


# ──────────────────────────────────────── 5. the horizontal tail on the booms
# Layer 2's boom is a 50 mm carbon tube cantilevered from the spar to the
# tail post; its 29.8 Hz is the BARE tube. Here the tail is a beam between
# the two boom tips: vertical springs (boom bending, 3EI/L^3) and torsional
# springs (boom torsion, GJ/L) at each end, the fins as point masses on the
# ends, the elevator servo at the centre. The tail's own box is a cell centred
# on the boom axis, so one reference axis (the boom axis at the tail c/4)
# serves the structure and the aerodynamics alike.
BOOM_SD = sd.boom_sizing(sd.tail_load_ult()[0] / 2)          # layer 2's tube (E only; its f1 is the bare tube)
if HAVE_LAM:
    # re-baseline 2: the tube `lam` lays (a wound [45w]k [0]m laminate), its
    # own E, G, wall and bare mass, and the tail post at its tip (A-36)
    BOOM = dict(I=lam.BOOM["I"], J=lam.BOOM["J"], L=lam.BOOM_L, mass=lam.BOOM["mass"], t=lam.BOOM["t"],
                E=lam.BOOM["Ex"], sig=lam.BOOM["sig"], s_allow=min(lam.BOOM["s_allow"], lam.BOOM["s_buck"]),
                stack=f"[45w]{lam.BOOM['k']} [0]{lam.BOOM['m']} [45w]{lam.BOOM['k']}", src="lam")
    G_TUBE = lam.G_TUBE_LAM   # Pa — the laminate's CLT shear modulus (R-LAM-10 measures it)
    M_POST_EACH = lam.BOOM_SOCKET["m"] * lam.TAIL_POST_FRAC   # the tail post on the boom tip
else:
    BOOM = dict(I=BOOM_SD["I"], J=2 * BOOM_SD["I"], L=BOOM_SD["L"], mass=BOOM_SD["mass"] / 1.15,
                t=BOOM_SD["t"], E=sd.E_TUBE, sig=BOOM_SD["sig"], s_allow=sd.SIG_TUBE,
                stack="layer 2's tube", src="sd")
    G_TUBE = 5.0e9        # Pa — FALLBACK, ASSUMED: a pultruded/rolled UD tube's G is 4-6 GPa (v1)
    M_POST_EACH = 0.0
K_BOOM_BEND = 3 * BOOM["E"] * BOOM["I"] / BOOM["L"] ** 3      # N/m, per boom tip
G_TUBE_BAND = (3.0e9, 5.0e9, 10.0e9, 20.0e9)   # pultruded (matrix-dominated) .. +/-45 filament-wound
J_BOOM = BOOM["J"]         # polar second moment of the thin circular tube
K_BOOM_TORS = G_TUBE * J_BOOM / BOOM["L"]                      # Nm/rad, per boom
M_BOOM_EFF = (33.0 / 140.0) * BOOM["mass"] + M_POST_EACH       # cantilever tip-equivalent mass (Rayleigh) + post
TAIL_BOX_FRONT, TAIL_BOX_REAR = 0.10, 0.40   # the tail cell, centred on the boom axis at c/4 — ASSUMED by design
X_TAIL_REF = 0.5 * (TAIL_BOX_FRONT + TAIL_BOX_REAR)           # = pd.X_AC_WING, the tail c/4
TAIL_WEB_PLIES = 2
X_FIN_CG_FRAC = 0.40      # fin CG as a fraction of fin chord aft of the fin LE — ASSUMED (rudder aft)
X_FIN_LE_FRAC = -0.25     # fin LE is 0.25 c_vt ahead of the boom axis (fin c/4 on the post) — ASSUMED
N_EL_TAIL = 12
TAIL_NODES = [-pd.B_HT / 2 + pd.B_HT * i / N_EL_TAIL for i in range(N_EL_TAIL + 1)]


def tail_section_v1(t_skin=T_SKIN, skin_E=E_SKIN_HI):
    """FALLBACK (lam absent). The tail plate per unit span: a cell 10-40 %
    chord with the box skin, the one-ply shell elsewhere, front/rear webs,
    the elevator as an areal mass. Same rules as the v1 wing."""
    c = pd.C_HT
    t_max = pd.TC_TAIL * c
    h = BOX_DEPTH_FACTOR * t_max
    w = (TAIL_BOX_REAR - TAIL_BOX_FRONT) * c
    t_web = TAIL_WEB_PLIES * MIN_PLY
    EI = skin_E * 2 * (t_skin * w) * (h / 2) ** 2 + E_WEB * 2 * t_web * h ** 3 / 12
    path = 2 * w / (G_WEB * t_skin) + 2 * h / (G_WEB * t_web)
    GJ = 4 * (h * w) ** 2 / path
    perim = 2 * (1 + 0.2 * pd.TC_TAIL) * c
    m_skin = 2 * w * t_skin * RHO_CFRP + (perim - 2 * w) * (T_SHELL * RHO_CFRP + SHELL_CORE_T * RIB_CORE_RHO)
    m_webs = 2 * t_web * h * RHO_CFRP
    m_ribs = AIRFOIL_AREA_FACTOR * c * t_max * (2 * RIB_PLIES * MIN_PLY * RHO_CFRP + RIB_CORE_T * RIB_CORE_RHO) / RIB_PITCH
    m_elev = AIL_KG_M2 * pd.FRAC_ELEVATOR_C * c
    members = [("skin", m_skin, X_SKIN_CG_FRAC), ("webs", m_webs, X_TAIL_REF),
               ("ribs", m_ribs, X_RIB_CG_FRAC), ("elevator", m_elev, 1.0 - 0.5 * pd.FRAC_ELEVATOR_C)]
    m_struct = m_skin + m_webs + m_ribs
    members.append(("misc", MISC_STRUCT_FRAC * m_struct, X_RIB_CG_FRAC))
    m_tot = sum(mm for _, mm, _ in members)
    x_cg = sum(mm * xx for _, mm, xx in members) / m_tot
    I_ref = 0.0
    for name, mm, xx in members:
        own = (c ** 2 / 12 if name in ("skin", "ribs", "misc")
               else (pd.FRAC_ELEVATOR_C * c) ** 2 / 12 if name == "elevator" else 0.0)
        I_ref += mm * (own + ((xx - X_TAIL_REF) * c) ** 2)
    return dict(c=c, h=h, w=w, EI=EI, GJ=GJ, m=m_tot, x_cg=x_cg, I_ref=I_ref, members=members,
                m_elev=m_elev)


def tail_section(skin_E=E_SKIN_HI):
    """The h-tail plate per unit span as `lam` lays it: EI and GJ of its box
    (lam.tail_section_stiffness, skin at skin_E), its members' masses and
    chordwise stations (lam.tail_line_members), section CG and pitch inertia
    about the boom axis at the tail c/4 (X_TAIL_REF), the elevator's share."""
    if not HAVE_LAM:
        return tail_section_v1(skin_E=skin_E)
    c = pd.C_HT
    st = lam.tail_section_stiffness(E_skin=skin_E)
    mem = lam.tail_line_members()
    m_tot = sum(mm for _, mm, _, _ in mem)
    x_cg = sum(mm * xx for _, mm, xx, _ in mem) / m_tot
    I_ref = sum(mm * ((ext * c) ** 2 / 12 + ((xx - X_TAIL_REF) * c) ** 2) for _, mm, xx, ext in mem)
    m_elev = sum(mm for nm, mm, _, _ in mem if nm.startswith("elevator"))
    return dict(c=c, h=st["h"], w=st["w"], EI=st["EI"], GJ=st["GJ"], m=m_tot, x_cg=x_cg, I_ref=I_ref,
                members=[(nm, mm, xx) for nm, mm, xx, _ in mem], m_elev=m_elev)


TAIL_SEC = tail_section()
if HAVE_LAM:
    M_TAIL_PLATE = lam.HT["m"]
    M_FIN_EACH = lam.M_FIN_EACH
    M_RUDDER_EACH = lam.M_RUDDER_EACH
    M_BAL_RUDD_FIN = lam.M_BAL_RUDD_EACH      # the rudder's balance rides on the fin (end mass)
    M_BAL_ELEV_PT = lam.M_BAL_ELEV            # the elevator's, at the centre, ahead of the hinge
    M_TAIL_ROWS = list(lam.TAIL_ROWS) + [("balance masses (elevator, 2 rudders)", lam.M_BAL_TAIL)]
    M_TAIL_GROUP = lam.M_TAIL_LAM
else:
    M_TAIL_PLATE = TAIL_SEC["m"] * pd.B_HT
    M_FIN_EACH = (TAIL_SEC["m"] / pd.C_HT) * pd.C_VT * pd.B_VT   # the fin at the tail's areal density
    M_RUDDER_EACH = AIL_KG_M2 * pd.FRAC_RUDDER_C * pd.C_VT * pd.B_VT
    M_BAL_RUDD_FIN = 0.0
    M_BAL_ELEV_PT = 0.0
    M_TAIL_ROWS = [("h-tail plate (skin, webs, ribs, elevator, misc)", M_TAIL_PLATE),
                   ("fins (2), same construction", 2 * M_FIN_EACH),
                   ("booms (2), layer 2's tube incl. fittings", 2 * BOOM_SD["mass"])]
    M_TAIL_GROUP = sum(v for _, v in M_TAIL_ROWS)
FIN_DX = (X_FIN_LE_FRAC + X_FIN_CG_FRAC) * pd.C_VT           # fin CG aft of the boom axis, m
FIN_DZ = 0.5 * pd.B_VT                                       # fin CG above the boom axis, m
ELEV_BAL_DX = (1.0 - pd.FRAC_ELEVATOR_C - X_TAIL_REF) * pd.C_HT - (lam.L_HORN if HAVE_LAM else 0.0)
M_FIN_GROUP = M_FIN_EACH + M_RUDDER_EACH + M_BAL_RUDD_FIN   # what sits on each boom tip besides the tube
TAIL_NAME_L1, TAIL_ROW_L1 = [(r[0], r[1]) for r in pd.MASS_ITEMS if r[0].startswith("tail booms")][0]


def tail_modes(G_tube=G_TUBE, n_bend=3, n_tors=2, k_bend_scale=1.0):
    """Modes of the tail plate on its two booms: bending FE with vertical
    springs at the ends, torsion FE with the booms' torsional springs.
    Returns (bend, tors) in the wing_modes() format, normalised to unit
    CENTRE value for symmetric shapes and unit end value otherwise."""
    nodes = TAIL_NODES
    ends = [nodes[0], nodes[-1]]
    k_b = k_bend_scale * K_BOOM_BEND
    k_t = G_tube * J_BOOM / BOOM["L"]
    EI_of = lambda y: TAIL_SEC["EI"]
    m_of = lambda y: TAIL_SEC["m"]
    GJ_of = lambda y: TAIL_SEC["GJ"]
    I_of = lambda y: TAIL_SEC["I_ref"]
    end_mass = M_FIN_GROUP + M_BOOM_EFF + SERVO_EACH
    pts = [(y, end_mass) for y in ends] + [(0.0, SERVO_EACH + M_BAL_ELEV_PT)]
    Kb, Mb, keepb = bending_fe(nodes, EI_of, m_of, points=pts, clamped=False,
                               springs=[(y, k_b) for y in ends])
    I_end = M_FIN_GROUP * (FIN_DX ** 2 + FIN_DZ ** 2)
    Kt, Mt, keept = torsion_fe(nodes, GJ_of, I_of, points=[(y, I_end) for y in ends]
                               + [(0.0, M_BAL_ELEV_PT * ELEV_BAL_DX ** 2)],
                               clamped=False, springs=[(y, k_t) for y in ends])
    bend = []
    for f, phi, gm in modes_from(Kb, Mb, n_bend):
        w = [phi[2 * k] for k in range(len(nodes))]
        ref = w[len(nodes) // 2] if abs(w[len(nodes) // 2]) > 1e-6 * max(abs(x) for x in w) else w[-1]
        bend.append(dict(f=f, shape=[x / ref for x in w], gm=gm / ref ** 2, kind="bending"))
    tors = []
    for f, psi, gm in modes_from(Kt, Mt, n_tors):
        ref = psi[len(nodes) // 2] if abs(psi[len(nodes) // 2]) > 1e-6 * max(abs(x) for x in psi) else psi[-1]
        tors.append(dict(f=f, shape=[x / ref for x in psi], gm=gm / ref ** 2, kind="torsion"))
    return bend, tors


def tail_flutter_model(G_tube=G_TUBE, n_bend=3, n_tors=2, k_bend_scale=1.0, cg_shift=0.0):
    bend, tors = tail_modes(G_tube, n_bend, n_tors, k_bend_scale)
    nodes = TAIL_NODES
    zero = [0.0] * len(nodes)
    mlist = [dict(phi=md["shape"], psi=zero, f=md["f"], kind="bending") for md in bend]
    mlist += [dict(phi=zero, psi=md["shape"], f=md["f"], kind="torsion") for md in tors]
    n = len(mlist)
    M, K = zeros(n), zeros(n)
    for i, md in enumerate(mlist):
        gm = bend[i]["gm"] if i < n_bend else tors[i - n_bend]["gm"]
        M[i][i] = gm
        K[i][i] = gm * (2 * math.pi * md["f"]) ** 2
    dx_plate = (TAIL_SEC["x_cg"] + cg_shift - X_TAIL_REF) * pd.C_HT
    for i in range(n_bend):
        for j in range(n_bend, n):
            phi, psi = mlist[i]["phi"], mlist[j]["psi"]
            val = trapz(nodes, [-TAIL_SEC["m"] * dx_plate * phi[m_] * psi[m_] for m_ in range(len(nodes))])
            for k in (0, len(nodes) - 1):
                val += -M_FIN_GROUP * (FIN_DX + cg_shift * pd.C_HT) * phi[k] * psi[k]
            kc = len(nodes) // 2
            val += -M_BAL_ELEV_PT * (ELEV_BAL_DX + cg_shift * pd.C_HT) * phi[kc] * psi[kc]
            M[i][j] = M[j][i] = val
    return ModalFlutterModel(nodes, mlist, M, K, lambda y: 0.5 * pd.C_HT,
                             lambda y: 2 * X_TAIL_REF - 1.0,
                             slope_ratio=pd.tail_lift_slope() / (2 * math.pi),
                             q_ratio=pd.ETA_TAIL, b_ref=0.5 * pd.C_HT, label="tail on booms")


TAIL_MODES = tail_modes()
F_TAIL_HEAVE, F_TAIL_ROLL, F_TAIL_PLATE_BEND = [m["f"] for m in TAIL_MODES[0]]
F_TAIL_PITCH, F_TAIL_PLATE_TORS = [m["f"] for m in TAIL_MODES[1]]
F_BOOM_SD = BOOM_SD["f1"]                                     # layer 2's bare-tube figure
TAIL_MODEL = tail_flutter_model()
V_FLUT_TAIL, F_FLUT_TAIL, MODE_FLUT_TAIL, K_FLUT_TAIL, TAIL_ROWS = TAIL_MODEL.flutter_speed(V_SWEEP_MAX, dV=1.0)


V_SWEEP_TAIL_BAND = 6.0 * V_D


def tail_flutter_vs_G():
    out = []
    for G in G_TUBE_BAND:
        Vf, ff, j, kk, _ = tail_flutter_model(G_tube=G).flutter_speed(V_SWEEP_TAIL_BAND, dV=1.5)
        out.append((G, tail_modes(G)[1][0]["f"], Vf, ff))
    return out


def G_tube_to_close(rows, target=None, n=14):
    """The tube shear modulus at which the tail-on-booms flutter speed
    reaches the requirement: bisection in log G between the largest band
    value that fails and the smallest that passes. Returns (G, status) with
    status 'closes below band', 'none in band', or 'bracketed'. The sweep
    only needs to reach the target."""
    target = V_FLUT_REQ if target is None else target
    v_max = 1.15 * target

    def vf(G):
        v = tail_flutter_model(G_tube=G).flutter_speed(v_max, dV=1.0)[0]
        return v_max if v is None else v

    fails = [G for G, _, Vf, _ in rows if Vf is not None and Vf < target]
    passes = [G for G, _, Vf, _ in rows if Vf is None or Vf >= target]
    if not passes:
        return None, "none in band"
    if not fails:
        return rows[0][0], "closes below band"
    lo, hi = max(fails), min(passes)
    for _ in range(n):
        mid = math.sqrt(lo * hi)
        if vf(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi, "bracketed"


TAIL_G_ROWS = tail_flutter_vs_G()
G_TUBE_CLOSE, G_TUBE_CLOSE_STATUS = G_tube_to_close(TAIL_G_ROWS)


def vtxt(V, d=1):
    """A flutter speed for print: the number, or 'none below the sweep'."""
    return f"{V:.{d}f} m/s EAS" if V is not None else f"none below {V_SWEEP_MAX:.0f} m/s EAS"


def vratio(V, ref):
    return f"{V/ref:.2f}" if V is not None else f"> {V_SWEEP_MAX/ref:.1f}"


_CASES = [(nm, v) for nm, v in (("wing", V_FLUT_WING), ("tail", V_FLUT_TAIL)) if v is not None]
BINDING, V_FLUT_BIND = min(_CASES, key=lambda c: c[1]) if _CASES else ("none", None)
FLUTTER_MET = V_FLUT_BIND is None or V_FLUT_BIND >= V_FLUT_REQ
FLUTTER_MARGIN_PCT = (V_FLUT_BIND / V_FLUT_REQ - 1.0) if V_FLUT_BIND is not None else None
G_TUBE_MARGIN = (G_TUBE / G_TUBE_CLOSE) if G_TUBE_CLOSE else None   # the tube's G over the G that closes it
TORSION_TEST_TAU = 20e6   # Pa — ASSUMED safe shear stress for the acceptance torsion test on the tube
TORSION_TEST_NM = TORSION_TEST_TAU * J_BOOM / (sd.BOOM_OD / 2)


# ─────────────────────────────────────────── 6. control-surface mass balance
# Control-surface flutter is substantiated here the light-aircraft way: full
# static balance of every surface about its hinge, so the surface's inertia
# cannot couple to the bending of the surface that carries it (AC 23.629-1B
# accepts this for surfaces on aircraft below V_D ~ 260 kt; the elevator and
# ailerons here are well inside). A Theodorsen T-function analysis of the
# unbalanced surface is NOT done, which is why the balance is a requirement
# and the balance mass is computed rather than argued away.
L_HORN = lam.L_HORN if HAVE_LAM else 0.100   # m, the balance horn the brief specifies


def aileron_static_moment():
    """One aileron, integrated from THIS file's section members aft of the
    hinge (on `lam`, its laminate): (static moment about the hinge kg m,
    mass kg). The end ribs are `lam`'s point items (added when present)."""
    x_h = 1.0 - pd.FRAC_AILERON_C
    ys = [Y_AIL_IN + (B / 2 - Y_AIL_IN) * i / 200 for i in range(201)]
    ys = [min(y, B / 2 - 1e-9) for y in ys]
    f = [sum(mm * (xx - x_h) * chord(y) for nm, mm, xx in section(y)["members"]
             if nm.startswith("aileron")) for y in ys]
    m = trapz(ys, [section(y)["m_ail"] for y in ys])
    s_ = trapz(ys, f)
    if HAVE_LAM:
        for nm, y, kg, xf in lam.WING_POINTS:
            if nm.startswith("aileron end rib"):
                m += kg
                s_ += kg * (xf - x_h) * chord(Y_AIL_IN)
    return s_, m


AIL_STATIC_MOMENT_FL, M_AIL_EACH_FL = aileron_static_moment()   # this file's own integration
if HAVE_LAM:
    # the balance MASSES are `lam`'s (its laminate's static moments on the horn);
    # R-FLUT-AIL-BAL, the requirement they answer, is this file's
    AIL_STATIC_MOMENT, M_AIL_EACH = lam.AIL_STATIC_MOMENT, lam.M_AIL_EACH
    M_BAL_AIL_EACH = lam.M_BAL_AIL_EACH
    ELEV_STATIC_MOMENT, M_BAL_ELEV = lam.ELEV_STATIC_MOMENT, lam.M_BAL_ELEV
    RUDD_STATIC_MOMENT, M_BAL_RUDD_EACH = lam.RUDD_STATIC_MOMENT, lam.M_BAL_RUDD_EACH
    M_ELEV_SURF = lam.M_ELEV
else:
    AIL_STATIC_MOMENT, M_AIL_EACH = AIL_STATIC_MOMENT_FL, M_AIL_EACH_FL
    M_BAL_AIL_EACH = AIL_STATIC_MOMENT / L_HORN
    ELEV_STATIC_MOMENT = TAIL_SEC["m_elev"] * pd.B_HT * 0.5 * pd.FRAC_ELEVATOR_C * pd.C_HT
    M_BAL_ELEV = ELEV_STATIC_MOMENT / L_HORN
    RUDD_STATIC_MOMENT = M_RUDDER_EACH * 0.5 * pd.FRAC_RUDDER_C * pd.C_VT
    M_BAL_RUDD_EACH = RUDD_STATIC_MOMENT / L_HORN
    M_ELEV_SURF = TAIL_SEC["m_elev"] * pd.B_HT
M_BALANCE_TOTAL = 2 * M_BAL_AIL_EACH + M_BAL_ELEV + 2 * M_BAL_RUDD_EACH
M_WING_TOTAL = M_WING_STRUCT + 2 * M_BAL_AIL_EACH          # the wing row, no servos (`dyn` owns them)
M_TAIL_TOTAL = M_TAIL_GROUP + M_BAL_ELEV + 2 * M_BAL_RUDD_EACH   # the tail row, no servos
SERVOS_IN_ROWS = 0.0      # kg of servos inside M_WING_TOTAL / M_TAIL_TOTAL (v1 carried 5 x SERVO_EACH: A-4/A-5)
# RE-BASELINE 2 CONVERGENCE: this file's rows against `lam` (whose line it
# integrates) and against the snapshot layer 1 carries; tolerance = lam's
# first-article weighing band (the same band `lam` converges on)
CONV_TOL = lam.CONV_TOL if HAVE_LAM else 0.05
WING_VS_LAM = (M_WING_TOTAL / lam.M_WING_ROW - 1.0) if HAVE_LAM else None
TAIL_VS_LAM = (M_TAIL_TOTAL / lam.M_TAIL_ROW - 1.0) if HAVE_LAM else None
WING_VS_L1 = M_WING_TOTAL / WING_ROW_L1 - 1.0
TAIL_VS_L1 = M_TAIL_TOTAL / TAIL_ROW_L1 - 1.0
WING_CONVERGED = abs(WING_VS_L1) <= CONV_TOL
TAIL_CONVERGED = abs(TAIL_VS_L1) <= CONV_TOL
AIL_ROT_FREQ_FACTOR = 1.5  # ASSUMED criterion: control-surface rotation mode at least 1.5 x the
#                            first bending of the surface that carries it (sailplane practice)


# ─────────────────────────────────────────────────────────── 7. fatigue
# Spectra per sortie: one launch, the gust exceedances of the station leg
# at V_C, one reefed canopy opening, one airbag landing. Miner's rule.
N_SORTIES_LIFE = 1000
K_SN_LAMINATE = 0.07      # ASSUMED — log-linear S-N slope for wet-laid carbon, sigma_max/sigma_ult
#                           = 1 - K log10(N), R ~ 0.1; the literature band is 0.05-0.10 per decade
#                           (Mandell-style curves), and `lam`'s coupons must replace it
SN_BOLT_DELTA_C = 100e6   # Pa, EN 1993-1-9 detail category 100: bolts in single/double shear
SN_BOLT_M = 5.0           # EN 1993-1-9 slope for shear-loaded bolts
SN_BOLT_N_C = 2.0e6       # cycles at the category stress range
SN_BOLT_CUTOFF_N = 1.0e8  # EN 1993-1-9 cut-off limit
GAMMA_MF = 1.35           # EN 1993-1-9 table 3.1: safe-life, high consequence of failure
# Press-Steiner gust exceedance: N(U) = N0 [P1 exp(-U/b1) + P2 exp(-U/b2)] per second of flight
GUST_N0 = 0.5             # Hz — ASSUMED characteristic response frequency of a light aircraft
GUST_P1, GUST_B1 = 1.0, 1.0        # non-storm turbulence: proportion and scale (m/s EAS) — ASSUMED
GUST_P2, GUST_B2 = 1.0e-3, 3.5     # storm turbulence — ASSUMED, the Hoblit ch. 3 shape
GUST_U_MAX = sd.UDE_VC             # the spectrum is truncated at the design gust
N_OPEN_REEFED = 3.0       # g — ASSUMED reefing target for the canopy opening (`rec` sets it; layer 2 says reef)
N_LAND_AIRFRAME = 3.0     # g — ASSUMED airframe load at the airbag contact (the turret's 6 g is local)
T_STATION_S = pd.T_ONSTATION_AVAIL * 3600.0     # the station leg the pack holds (>= pd.T_ONSTATION_REQ)


def gust_exceedances_per_sortie(U):
    """Cumulative exceedances of gust velocity U (m/s EAS) in one station leg."""
    return T_STATION_S * GUST_N0 * (GUST_P1 * math.exp(-U / GUST_B1) + GUST_P2 * math.exp(-U / GUST_B2))


def gust_spectrum(n_bins=30):
    """[(U mid, cycles per sortie, delta-n at V_C)] from the exceedance curve."""
    out = []
    edges = [GUST_U_MAX * i / n_bins for i in range(n_bins + 1)]
    for i in range(n_bins):
        U0, U1 = edges[i], edges[i + 1]
        cyc = gust_exceedances_per_sortie(U0) - gust_exceedances_per_sortie(U1)
        Um = 0.5 * (U0 + U1)
        dn = sd.gust_n(V_CRUISE, Um)[0] - 1.0
        out.append((Um, cyc, dn))
    return out


GUST_SPECTRUM = gust_spectrum()


def laminate_cycles(r):
    """Cycles to failure at sigma_max / sigma_ult = r on the stated S-N."""
    if r >= 1.0:
        return 1.0
    if r <= 0.0:
        return float("inf")
    return 10.0 ** ((1.0 - r) / K_SN_LAMINATE)


def bolt_cycles(d_tau):
    """EN 1993-1-9: N = N_C (delta_C / (gamma_Mf delta_tau))^m, with the cut-off."""
    d_eff = GAMMA_MF * d_tau
    d_cut = SN_BOLT_DELTA_C * (SN_BOLT_N_C / SN_BOLT_CUTOFF_N) ** (1.0 / SN_BOLT_M)
    if d_eff < d_cut:
        return float("inf")
    return SN_BOLT_N_C * (SN_BOLT_DELTA_C / d_eff) ** SN_BOLT_M


# stress per g at each point, from layer 2's own loads
_JT = None


def _joints():
    global _JT
    if _JT is None:
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            _JT = sd.joint_report(_MO_ULT[0], _SH_ULT[0])
    return _JT


N_ULT_G = N_LIMIT_POS * SF_ULT
if HAVE_LAM:     # lam's root cap as laid (two caps at +/- h/2) on its design compression allowable
    _R0 = lam.wing_section_stiffness(0.0)
    SIG_CAP_ULT = _MO_ULT[0] / (_R0["A_cap"] * _R0["h"])
    CAP_ALLOW = lam.SIG_C_CAP
else:
    SIG_CAP_ULT = _MO_ULT[0] * (SPAR["h"] / 2) / SPAR["I"]     # cap stress at ultimate, layer 2's spar
    CAP_ALLOW = sd.SIG_C_UD
SIG_CAP_PER_G = SIG_CAP_ULT / N_ULT_G
A_BOLT_ROOT = math.pi * sd.D_ROOT_BOLT ** 2 / 4
TAU_ROOT_BOLT_PER_G = (_joints()["P_cap"] / N_ULT_G) / (sd.N_ROOT_BOLT * 2 * A_BOLT_ROOT)
P_SHOE_LIMIT = _joints()["P_shoe"] / SF_ULT                  # per launch, the brief's load
A_BOLT_SHOE = math.pi * sd.D_SHOE_BOLT ** 2 / 4
TAU_SHOE_BOLT = P_SHOE_LIMIT / (sd.N_SHOE_BOLT * A_BOLT_SHOE)
T_SHOE_PAD = lam.SHOE_HP["t"] if HAVE_LAM else sd.T_FITTING     # the keel pad the shoe bolts bear on
SHOE_BRG_ALLOW = lam.SIG_BRG_SOAK if HAVE_LAM else sd.SIG_BRG_WET  # on the rail: the soak value
SIG_SHOE_BRG = P_SHOE_LIMIT / (sd.N_SHOE_BOLT * sd.D_SHOE_BOLT * T_SHOE_PAD)
P_PACK_LAUNCH = pd.launch_case()["a_g"] * pd.PACK_MASS * G0      # through the pack retention
P_PACK_CRASH_ULT = _joints()["P_crash"]
_P_T_ULT, _L_GUST_ULT, _L_TRIM_ULT = sd.tail_load_ult()
SIG_BOOM_PER_N = BOOM["sig"] / (_P_T_ULT / 2)                # boom root stress per N of boom load
L_TAIL_TRIM_PER_G = (_L_TRIM_ULT / SF_ULT) / (N_LIMIT_POS - 1) # tail trim increment per g, both booms
L_TAIL_GUST_PER_MS = (_L_GUST_ULT / SF_ULT) / sd.UDE_VC * (V_CRUISE / V_CMAX)   # per m/s of gust at V_C


def sortie_spectrum():
    """Every load cycle of one sortie as (name, cycles, n or load descriptor)."""
    cyc = [("launch on the shoe", 1.0, "shoe")]
    for Um, c, dn in GUST_SPECTRUM:
        cyc.append((f"gust {Um:.2f} m/s", c, ("gust", Um, dn)))
    cyc.append(("canopy opening (reefed)", 1.0, ("n", N_OPEN_REEFED)))
    cyc.append(("airbag landing", 1.0, ("n", N_LAND_AIRFRAME)))
    return cyc


def miner(n_sorties, point):
    """Miner sum at a stress point over n_sorties. Points: 'cap', 'root_bolt',
    'boom', 'shoe_bolt', 'shoe_bearing', 'pack_retention'."""
    D = 0.0
    for name, cycles, desc in sortie_spectrum():
        cycles *= n_sorties
        if point == "shoe_bolt":
            if desc != "shoe":
                continue
            N = bolt_cycles(TAU_SHOE_BOLT)
        elif point == "shoe_bearing":
            if desc != "shoe":
                continue
            N = laminate_cycles(SIG_SHOE_BRG / SHOE_BRG_ALLOW)
        elif point == "pack_retention":
            if desc != "shoe":
                continue
            N = laminate_cycles(P_PACK_LAUNCH / P_PACK_CRASH_ULT)
        else:
            if desc == "shoe":
                continue
            if desc[0] == "gust":
                _, Um, dn = desc
                n_peak = 1.0 + dn
                dn_range = 2.0 * dn
                L_tail_peak = L_TAIL_GUST_PER_MS * Um + L_TAIL_TRIM_PER_G * dn
            else:
                n_peak = desc[1]
                dn_range = n_peak - 1.0
                L_tail_peak = L_TAIL_TRIM_PER_G * (n_peak - 1.0)
            if point == "cap":
                N = laminate_cycles(SIG_CAP_PER_G * n_peak / CAP_ALLOW)
            elif point == "root_bolt":
                N = bolt_cycles(TAU_ROOT_BOLT_PER_G * dn_range)
            elif point == "boom":
                N = laminate_cycles(SIG_BOOM_PER_N * (L_tail_peak / 2) / BOOM["s_allow"])
            else:
                raise ValueError(point)
        if math.isfinite(N):
            D += cycles / N
    return D


FATIGUE_POINTS = ["cap", "root_bolt", "boom", "shoe_bolt", "shoe_bearing", "pack_retention"]
FATIGUE = {pnt: miner(N_SORTIES_LIFE, pnt) for pnt in FATIGUE_POINTS}


def life_sorties(point):
    D = FATIGUE[point]
    return float("inf") if D <= 0 else N_SORTIES_LIFE / D


# ─────────────────────────────────────────── 8. GVT, notch, requirements
GVT_TOL = 0.10            # +/-10 % on every predicted frequency — the customary GVT acceptance
NOTCH_WING_HZ = F1_BEND
NOTCH_WING_BW_HZ = (F1_BEND_HI - F1_BEND_LO) + 2 * GVT_TOL * F1_BEND
NOTCH_TAIL_HZ = F_TAIL_HEAVE
NOTCH_TAIL_BW_HZ = 2 * GVT_TOL * F_TAIL_HEAVE
NOTCH_TAIL_PITCH_HZ = F_TAIL_PITCH
F_TAIL_PITCH_MIN = tail_modes(G_TUBE_CLOSE if G_TUBE_CLOSE else G_TUBE_BAND[-1])[1][0]["f"]   # the "does not fly" floor
TAIL_PITCH_ACCEPT = (max(F_TAIL_PITCH * (1 - GVT_TOL), F_TAIL_PITCH_MIN), F_TAIL_PITCH * (1 + GVT_TOL))


def flutter_report():
    print()
    print("=" * 78)
    print("3. WING FLUTTER — Theodorsen (Jones' C(k)), strip theory, p-k determinant iteration")
    print("=" * 78)
    fs, labels = WING_MODEL.in_vacuo(True)
    print(f"  modes in the model: {', '.join(f'{l} {f:.1f} Hz' for f, l in zip(fs, labels))} "
          f"(coupled in vacuo through the section CG offset)")
    print(f"  elastic axis {X_EA_FRAC:.0%} c (a = {2*X_EA_FRAC-1:+.2f}), AC {X_AC_FRAC:.0%} c, 3-D slope ratio "
          f"{pd.wing_lift_slope()/(2*math.pi):.3f} on the circulatory terms; rho = sea level, speeds EAS")
    print(f"  {'V EAS':>7s}" + "".join(f"{'f Hz':>9s}{'zeta':>8s}" for _ in labels))
    for V, m in WING_ROWS:
        if abs(V - round(V / 20.0) * 20.0) < 1e-6 or (V_FLUT_WING and abs(V - V_FLUT_WING) < 2.6):
            print(f"  {V:7.1f}" + "".join(f"{f:9.2f}{z:+8.3f}" for f, z, k in m))
    if V_FLUT_WING is None:
        print(f"  no mode loses damping below the sweep ceiling {V_SWEEP_MAX:.0f} m/s EAS ({V_SWEEP_MAX/V_D:.1f} V_D)")
    else:
        print(f"  FLUTTER at {V_FLUT_WING:.1f} m/s EAS, {F_FLUT_WING:.1f} Hz, in the {labels[MODE_FLUT_WING]} branch, "
              f"k_ref {K_FLUT_WING:.2f} ({'inside' if K_FLUT_WING < 1.0 else 'OUTSIDE'} Jones' k < 1 band)")
        print(f"  = {V_FLUT_WING/V_D:.2f} V_D against the {FLUTTER_MARGIN:.1f} V_D requirement ({V_FLUT_REQ:.1f} m/s) -> "
              f"{'MET' if V_FLUT_WING >= V_FLUT_REQ else 'FAILED'}, margin {V_FLUT_WING/V_FLUT_REQ - 1:+.0%}")
    lo_txt = (f"{V_FLUT_WING_LO:.1f} m/s EAS at {F_FLUT_WING_LO:.1f} Hz" if V_FLUT_WING_LO
              else f"above {V_SWEEP_MAX:.0f} m/s")
    print(f"  with the skin {SKIN_LABELS[1]} (soft bound): {lo_txt}")
    bin_txt = (f"{V_FLUT_BINARY:.1f} m/s EAS at {F_FLUT_BINARY:.1f} Hz, k {K_FLUT_BINARY:.2f}" if V_FLUT_BINARY
               else f"none below {V_SWEEP_MAX:.0f} m/s: bending 1 at {F1_BEND_HI:.1f} Hz and torsion 1 at "
                    f"{F1_TORS:.1f} Hz are too far apart to coalesce")
    print(f"  binary (bending 1 + torsion 1 only): {bin_txt}")
    print(f"  the wing {'is NOT' if BINDING != 'wing' else 'IS'} the binding case: a {F1_TORS/F1_BEND:.1f}:1 "
          f"torsion/bending ratio on a closed carbon cell puts its coalescence at "
          f"{vtxt(V_FLUT_WING)} ({vratio(V_FLUT_WING, V_D)} V_D).")
    print(f"  Validity: strip theory on AR {pd.AR:.0f}, incompressible (M < 0.1), rho constant with V (EAS).")
    print()
    print("  DIVERGENCE AND AILERON REVERSAL (static torsion on the same FE)")
    print(f"  divergence q {Q_DIV:,.0f} Pa -> {V_DIV:.0f} m/s EAS = {V_DIV/V_D:.1f} V_D (e = {X_EA_FRAC - X_AC_FRAC:.2f} c) -> "
          f"{'MET' if V_DIV >= V_FLUT_REQ else 'FAILED'}")
    print(f"  layer 2's strip estimate on its {'stiffer' if GJ_SD_ROOT > section(0.0)['GJ'] else 'softer'} cell was "
          f"{math.sqrt(2 * (math.pi ** 2 * GJ_SD_ROOT / (4 * (B/2) ** 2 * MAC * 0.10 * MAC * pd.wing_lift_slope())) / RHO_SL):.0f} m/s "
          f"(e = 0.10 MAC, root GJ everywhere)")
    print(f"  aileron: Cl_delta {CL_DELTA:.2f}/rad, Cm_delta(c/4) {CM_DELTA:.3f}/rad (thin-airfoil x layer 2's tau "
          f"{sd.TAU_A:.2f} against theory {CL_DELTA_THEORY/(2*math.pi):.2f})")
    print(f"  reversal q {Q_REV:,.0f} Pa -> {V_REV:.0f} m/s EAS = {V_REV/V_D:.1f} V_D; roll effectiveness "
          f"{roll_effectiveness(V_CRUISE):.3f} at V_C, {roll_effectiveness(V_D):.3f} at V_D "
          f"(`dyn`'s roll rates lose {1 - roll_effectiveness(V_D):.1%} at V_D)")


def tail_report():
    print()
    print("=" * 78)
    print(f"4. THE TAIL ON THE BOOMS — {'the binding case' if BINDING == 'tail' else 'layer 2 suspected it binds'} "
          f"(R-SD-BOOM, R-SD-FLUT-1)")
    print("=" * 78)
    src = "`lam`'s" if BOOM["src"] == "lam" else "layer 2's"
    print(f"  boom: {src} {sd.BOOM_OD*1000:.0f} mm tube, {BOOM['stack']}, wall {BOOM['t']*1000:.2f} mm, "
          f"I {BOOM['I']*1e12:,.0f} mm^4, L {BOOM['L']:.2f} m, {BOOM['mass']:.3f} kg bare")
    print(f"    bending stiffness at the tip 3EI/L^3 = {K_BOOM_BEND:,.0f} N/m per boom (E {BOOM['E']/ PA_PER_GPA:.1f} GPa)")
    if HAVE_LAM:
        print(f"    torsional stiffness GJ/L = {K_BOOM_TORS:,.1f} Nm/rad per boom on G {G_TUBE/ PA_PER_GPA:.2f} GPa — the "
              f"wound laminate's CLT value (lam), NOT yet measured (R-LAM-10)")
    else:
        print(f"    torsional stiffness GJ/L = {K_BOOM_TORS:,.1f} Nm/rad per boom on G {G_TUBE/ PA_PER_GPA:.0f} GPa — ASSUMED "
              f"(fallback): layer 2 specified E only")
    print(f"    band swept below: {G_TUBE_BAND[0]/ PA_PER_GPA:.0f}-{G_TUBE_BAND[1]/ PA_PER_GPA:.0f} GPa a pultruded UD tube "
          f"(matrix-dominated) .. {G_TUBE_BAND[-1]/ PA_PER_GPA:.0f} GPa a +/-45 filament-wound one")
    print(f"  tail plate: c {pd.C_HT:.3f} m on the boom axis at {X_TAIL_REF:.0%} c; EI {TAIL_SEC['EI']:,.0f} Nm^2, "
          f"GJ {TAIL_SEC['GJ']:,.0f} Nm^2{' (lam)' if HAVE_LAM else ''},")
    print(f"    {TAIL_SEC['m']:.3f} kg/m, section CG {TAIL_SEC['x_cg']:.1%} c ({(TAIL_SEC['x_cg']-X_TAIL_REF)*pd.C_HT*1000:.0f} mm aft "
          f"of the boom axis — the elevator), I {TAIL_SEC['I_ref']:.4f} kg m^2/m")
    print(f"  fins: {M_FIN_EACH:.3f} kg + rudder {M_RUDDER_EACH:.3f} kg + balance {M_BAL_RUDD_FIN:.3f} kg each, CG "
          f"{FIN_DX*1000:+.0f} mm aft and {FIN_DZ*1000:.0f} mm above the boom axis; boom tip-equivalent mass "
          f"{M_BOOM_EFF:.3f} kg (incl. the tail post); elevator balance {M_BAL_ELEV_PT:.3f} kg at the centre")
    print()
    print("  TAIL-GROUP MASS, BOTTOM-UP (no servos — `dyn` owns them, A-5)")
    for name, kg in M_TAIL_ROWS:
        print(f"    {name:52s}{kg:8.3f} kg")
    print(f"    {'TAIL ROW':52s}{M_TAIL_TOTAL:8.3f} kg vs layer 1 '{TAIL_NAME_L1}' {TAIL_ROW_L1:.3f} kg "
          f"-> {M_TAIL_TOTAL - TAIL_ROW_L1:+.3f} kg")
    print()
    print("  MODES OF THE TAIL ON ITS BOOMS (beam on two elastic supports, the fins on the ends)")
    for name, f in (("symmetric heave (both booms bend)", F_TAIL_HEAVE),
                    ("antisymmetric roll (booms out of phase)", F_TAIL_ROLL),
                    ("tail-plate first bending between the booms", F_TAIL_PLATE_BEND),
                    ("pitch on boom torsion", F_TAIL_PITCH),
                    ("tail-plate torsion between the booms", F_TAIL_PLATE_TORS)):
        print(f"    {name:48s}{f:7.2f} Hz")
    print(f"  UPSTREAM FINDING (fischer26e_sd.py, boom_sizing()['f1']): the {F_BOOM_SD:.1f} Hz layer 2 publishes is the BARE")
    print(f"  tube. With the tail, fins and servos on its end the boom's first bending is {F_TAIL_HEAVE:.2f} Hz — "
          f"{F_TAIL_HEAVE/F_BOOM_SD:.2f}x — and it sits")
    print(f"  {F_TAIL_PITCH/F_TAIL_HEAVE:.2f}x below the pitch mode on boom torsion: the classic flutter pair, "
          f"{abs(F_TAIL_PITCH - F_TAIL_HEAVE):.1f} Hz apart.")
    print()
    fs, labels = TAIL_MODEL.in_vacuo(True)
    print(f"  p-k on {len(labels)} modes ({', '.join(f'{l} {f:.1f}' for f, l in zip(fs, labels))} Hz in vacuo), "
          f"strip theory on the tail chord, a = {2*X_TAIL_REF-1:+.2f}, q ratio {pd.ETA_TAIL:.2f}:")
    print(f"  {'V EAS':>7s}" + "".join(f"{'f Hz':>9s}{'zeta':>8s}" for _ in labels))
    v_show = max(60.0, (V_FLUT_TAIL or 0.0) + 5.0)
    for V, m in TAIL_ROWS:
        if V <= v_show and (abs(V - round(V / 10.0) * 10.0) < 1e-6 or (V_FLUT_TAIL and abs(V - V_FLUT_TAIL) < 0.51)):
            print(f"  {V:7.1f}" + "".join(f"{f:9.2f}{z:+8.3f}" for f, z, k in m))
    if V_FLUT_TAIL is None:
        print(f"  no tail mode loses damping below {V_SWEEP_MAX:.0f} m/s EAS")
    else:
        print(f"  FLUTTER at {V_FLUT_TAIL:.1f} m/s EAS, {F_FLUT_TAIL:.2f} Hz, {labels[MODE_FLUT_TAIL]} branch (pitch on boom torsion "
              f"coalescing with heave on boom bending), k {K_FLUT_TAIL:.2f}")
        print(f"  = {V_FLUT_TAIL/V_D:.2f} V_D against {FLUTTER_MARGIN:.1f} V_D = {V_FLUT_REQ:.1f} m/s -> "
              f"{'MET' if V_FLUT_TAIL >= V_FLUT_REQ else 'FAILED'}, margin {V_FLUT_TAIL/V_FLUT_REQ - 1:+.0%}; "
              f"{V_FLUT_TAIL/V_CRUISE:.2f} V_C, {V_FLUT_TAIL/V_CMAX:.2f} V_Cmax")
    if BINDING == "tail":
        print(f"  THE TAIL IS THE BINDING CASE, as layer 2 suspected: the wing's flutter speed is "
              f"{'higher than the sweep' if V_FLUT_WING is None else format(V_FLUT_WING/V_FLUT_TAIL, '.1f') + 'x higher'}.")
    else:
        print(f"  the binding case is the {BINDING}, not the tail layer 2 suspected.")
    print()
    print("  SENSITIVITY TO THE ONE NUMBER NOBODY HAS MEASURED — the tube's shear modulus")
    print(f"  {'G GPa':>7s}{'pitch Hz':>10s}{'V_f EAS':>10s}{'V_f/V_D':>9s}{'f_f Hz':>8s}   verdict")
    for G, fp, Vf, ff in TAIL_G_ROWS:
        vf_txt = f"{Vf:10.1f}{Vf/V_D:9.2f}{ff:8.2f}" if Vf else f"{'> ' + format(V_SWEEP_TAIL_BAND, '.0f'):>10s}{'':9s}{'':8s}"
        verdict = "FAILED" if (Vf is not None and Vf < V_FLUT_REQ) else "met"
        print(f"  {G/ PA_PER_GPA:7.0f}{fp:10.2f}{vf_txt}   {verdict}")
    if G_TUBE_CLOSE is None:
        print(f"  no tube modulus in the band closes the requirement")
    else:
        print(f"  the requirement closes at G >= {G_TUBE_CLOSE/ PA_PER_GPA:.2f} GPa on this tube ({G_TUBE_CLOSE_STATUS}): "
              f"R-FLUT-BOOM-G below.")
        print(f"  The tube's {'CLT' if HAVE_LAM else 'ASSUMED'} {G_TUBE/ PA_PER_GPA:.2f} GPa is {G_TUBE_MARGIN:.2f}x that; "
              f"the low end of a pultruded tube's band ({G_TUBE_BAND[0]/ PA_PER_GPA:.0f} GPa) is {G_TUBE_BAND[0]/G_TUBE_CLOSE:.2f}x.")
        met_now = V_FLUT_TAIL is None or V_FLUT_TAIL >= V_FLUT_REQ
        print(f"  R-SD-FLUT-1 therefore stands {'MET' if met_now else 'FAILED'} on the predicted G and "
              f"OPEN on the fact: the tube's G decides it, and nobody has measured it"
              f"{' (margin x' + format(G_TUBE_MARGIN, '.2f') + ' on G)' if G_TUBE_MARGIN else ''}.")
    print(f"  the pitch frequency scales as sqrt(G); the flutter speed roughly as the pitch/heave separation.")
    print(f"  Alternatives to a stiffer tube, each a `loft`/`lam` decision: a torsion-stiff tail spar that")
    print(f"  ties the two boom ends (the pitch mode then loads the booms in DIFFERENTIAL bending, k = "
          f"{2*K_BOOM_BEND*(pd.B_HT/2)**2:,.0f} Nm/rad, {2*K_BOOM_BEND*(pd.B_HT/2)**2/(2*K_BOOM_TORS):.0f}x"
          f" the torsion), a larger tube, or a V-brace.")
    print(f"  Not modelled and written as requirements: fin/rudder lateral modes on the booms, the")
    print(f"  antisymmetric tail-roll + plate-torsion pair beyond what the {len(labels)}-mode model holds, whirl flutter.")


V1_F1_BEND = 8.24          # Hz — v1 wing f1 (notch 1) on its own 2-ply box — CITED 26E-CROSS-AUDIT A-4
V1_V_FLUT_TAIL = 31.5      # m/s EAS — v1 tail-on-booms flutter on G 5 GPa / 0.75 mm — CITED A-36
V1_SERVOS_IN_ROWS = 5 * SERVO_EACH   # kg — v1 counted all five servos in its wing + tail rows (A-4, A-5)


def balance_report():
    print()
    print("=" * 78)
    print("5. CONTROL-SURFACE MASS BALANCE — the substantiation for surface flutter")
    print("=" * 78)
    who = "`lam`'s laminate" if HAVE_LAM else "this file's v1 build-up"
    print(f"  ailerons: {M_AIL_EACH:.3f} kg each ({who}), static moment {AIL_STATIC_MOMENT*1000:.1f} g m about the "
          f"hinge (this file's own integration of the section: {AIL_STATIC_MOMENT_FL*1000:.1f} g m)")
    print(f"    100 % static balance on a {L_HORN*1000:.0f} mm horn: {M_BAL_AIL_EACH*1000:.0f} g per aileron, "
          f"{2*M_BAL_AIL_EACH*1000:.0f} g total (R-FLUT-AIL-BAL)")
    print(f"  elevator: {M_ELEV_SURF:.3f} kg, balance {M_BAL_ELEV*1000:.0f} g on a {L_HORN*1000:.0f} mm horn")
    print(f"  rudders: {M_RUDDER_EACH:.3f} kg each, balance {M_BAL_RUDD_EACH*1000:.0f} g each")
    print(f"  total balance mass {M_BALANCE_TOTAL:.3f} kg — inside the wing and tail rows; it is real mass,")
    print(f"  and it is cheaper than the analysis that might remove it. The balance masses are in the modal")
    print(f"  models too (ailerons at mid aileron span, elevator at the centre, rudders on the fins).")
    print(f"  R-FLUT-AIL-ROT: aileron and elevator rotation modes (servo powered, linkage as built) at least "
          f"{AIL_ROT_FREQ_FACTOR:.1f}x the")
    print(f"  first bending of the carrying surface: ailerons >= {AIL_ROT_FREQ_FACTOR*F1_BEND_HI:.1f} Hz, elevator >= "
          f"{AIL_ROT_FREQ_FACTOR*F_TAIL_PLATE_BEND:.1f} Hz (ASSUMED criterion, measured at GVT).")


def convergence_report():
    print()
    print("=" * 78)
    print("RE-BASELINE 2 CONVERGENCE — the rows this file integrates, against `lam` and layer 1")
    print("=" * 78)
    print(f"  this file {'now flutters the structure `lam` lays (its section, mass line, tails and tube)' if HAVE_LAM else 'runs on its OWN v1 box: `lam` did not import (FALLBACK)'};")
    print(f"  servos are OUT of the rows (`dyn` owns them; v1 counted all five a second time — "
          f"{V1_SERVOS_IN_ROWS:.3f} kg at today's pd.SERVO_MASS — A-4/A-5).")
    print(f"  tolerance +/-{CONV_TOL:.0%} (lam's first-article weighing band)")
    print(f"  {'row':30s}{'flutter':>9s}{'lam':>9s}{'pd':>9s}{'vs lam':>9s}{'vs pd':>9s}  verdict")
    for nm, v, vl, v1, dl, d1, okc in (
            ("wing (incl. ailerons, bal.)", M_WING_TOTAL, lam.M_WING_ROW if HAVE_LAM else None, WING_ROW_L1,
             WING_VS_LAM, WING_VS_L1, WING_CONVERGED),
            ("tail booms + empennage", M_TAIL_TOTAL, lam.M_TAIL_ROW if HAVE_LAM else None, TAIL_ROW_L1,
             TAIL_VS_LAM, TAIL_VS_L1, TAIL_CONVERGED)):
        lam_t = f"{vl:9.3f}" if vl is not None else f"{'--':>9s}"
        dl_t = f"{dl:+9.2%}" if dl is not None else f"{'--':>9s}"
        print(f"  {nm:30s}{v:9.3f}{lam_t}{v1:9.3f}{dl_t}{d1:+9.1%}  {'CONVERGED' if okc else 'DIFFERS'} (vs pd)")
    print(f"  what the re-run moves (v1 figures CITED from the cross-audit):")
    print(f"    wing f1 bending {F1_BEND:.2f} Hz (band {F1_BEND_LO:.2f}-{F1_BEND_HI:.2f}) against v1's {V1_F1_BEND:.2f}: "
          f"{F1_BEND/V1_F1_BEND - 1:+.0%} — the notch `fcs` centres moves with it")
    print(f"    tail-on-booms flutter {vtxt(V_FLUT_TAIL)} against v1's {V1_V_FLUT_TAIL:.1f} on the assumed tube; "
          f"requirement {V_FLUT_REQ:.1f} m/s")
    print(f"    tube G {G_TUBE/ PA_PER_GPA:.2f} GPa on a {BOOM['t']*1000:.2f} mm wall ({BOOM['stack']}); the requirement closes at "
          f"{(format(G_TUBE_CLOSE/ PA_PER_GPA, '.2f') + ' GPa') if G_TUBE_CLOSE else 'no G in the band'}")


def fatigue_report():
    print()
    print("=" * 78)
    print(f"6. FATIGUE — Miner's rule over {N_SORTIES_LIFE:,} sorties (R-SD-SHOE-1)")
    print("=" * 78)
    print(f"  one sortie: 1 launch at the shoe load {P_SHOE_LIMIT:,.0f} N (= layer 2's ultimate / {SF_ULT}), "
          f"{T_STATION_S/3600:.2f} h at V_C in the gust")
    print(f"  spectrum, 1 canopy opening reefed to {N_OPEN_REEFED:.1f} g (ASSUMED), 1 airbag landing at "
          f"{N_LAND_AIRFRAME:.1f} g on the airframe (ASSUMED)")
    print(f"  gust exceedances, Press-Steiner form (Hoblit ch. 3), parameters ASSUMED: N0 {GUST_N0:.1f} Hz, "
          f"P1 {GUST_P1:.0f} b1 {GUST_B1:.1f} m/s, P2 {GUST_P2:.0e} b2 {GUST_B2:.1f} m/s")
    tot = sum(c for _, c, _ in GUST_SPECTRUM)
    print(f"    {tot:,.0f} gust cycles per sortie above {GUST_SPECTRUM[0][0]:.2f} m/s; exceedances of "
          f"{', '.join(f'{U:.0f} m/s: {gust_exceedances_per_sortie(U):,.1f}' for U in (2.0, 5.0, 10.0, sd.UDE_VC))}")
    print(f"    the {sd.UDE_VC:.2f} m/s design gust is exceeded {gust_exceedances_per_sortie(sd.UDE_VC)*N_SORTIES_LIFE:.2f} "
          f"times in {N_SORTIES_LIFE:,} sorties on this curve")
    print(f"  S-N: laminate sigma_max/sigma_ult = 1 - {K_SN_LAMINATE:.2f} log10(N) (ASSUMED, wet-laid carbon); bolts "
          f"EN 1993-1-9 category {SN_BOLT_DELTA_C/1e6:.0f}, m {SN_BOLT_M:.0f}, gamma_Mf {GAMMA_MF}")
    print()
    print(f"  {'point':34s}{'stress per cycle':>22s}{'D per 1,000':>13s}{'life, sorties':>15s}   verdict")
    rows = [(f"wing root cap ({'lam' if HAVE_LAM else 'layer 2'}'s)", f"{SIG_CAP_PER_G/1e6:.1f} MPa/g, {SIG_CAP_PER_G*N_LIMIT_POS/1e6:.0f} at limit", "cap"),
            ("wing root bolts, 4 x M8 double shear", f"{TAU_ROOT_BOLT_PER_G/1e6:.1f} MPa/g range", "root_bolt"),
            ("boom root (gust + trim on the tail)", f"{SIG_BOOM_PER_N*L_TAIL_GUST_PER_MS/2/1e6:.1f} MPa per m/s gust", "boom"),
            ("catapult shoe bolts, 4 x M8", f"{TAU_SHOE_BOLT/1e6:.1f} MPa per launch", "shoe_bolt"),
            ("shoe bearing on the keel laminate", f"{SIG_SHOE_BRG/1e6:.0f} MPa per launch", "shoe_bearing"),
            ("pack retention (if sized to the crash case)", f"{P_PACK_LAUNCH/P_PACK_CRASH_ULT:.2f} of its ultimate", "pack_retention")]
    for name, st, key in rows:
        D = FATIGUE[key]
        life = life_sorties(key)
        life_txt = (f"{life:15,.0f}" if math.isfinite(life) and life < 1e6 else
                    f"{life:15.1e}" if math.isfinite(life) else f"{'unbounded':>15s}")
        verdict = "MET" if life >= N_SORTIES_LIFE else "FAILED"
        print(f"  {name:34s}{st:>22s}{D:13.2e}{life_txt}   {verdict}")
    D_open = miner(N_SORTIES_LIFE, "cap")
    print(f"  the wing is a stiffness structure: its cap sees {SIG_CAP_PER_G*N_LIMIT_POS/CAP_ALLOW:.0%} of its design stress at LIMIT")
    print(f"  load and the gust spectrum is a small fraction of that. The boom is strength-driven "
          f"({BOOM['sig']/BOOM['s_allow']:.0%} of allowable at ultimate)")
    low = [k for k in ("shoe_bolt", "shoe_bearing", "pack_retention") if life_sorties(k) >= 100 * N_SORTIES_LIFE]
    print(f"  and is the fatigue item to watch; the shoe and pack loads are "
          f"{'low-stress, high-count (every life > 100x the target)' if len(low) == 3 else 'NOT all benign: see the table'}.")
    print(f"  R-FLUT-FAT-1: `lam` coupons at R = 0.1 to 1e6 cycles on the wet-laid laminate; if the slope is worse than")
    print(f"  {K_SN_LAMINATE:.2f}/decade the boom life above is re-run. R-FLUT-FAT-2: the shoe fitting is inspected for bearing")
    print(f"  elongation every 100 launches until 500 launches have been logged on one airframe.")


def requirements_report():
    print()
    print("=" * 78)
    print("7. GVT, THE NOTCH, AND THE REQUIREMENTS THIS FILE ISSUES")
    print("=" * 78)
    print(f"  R-FLUT-GVT-1  ground vibration test before first flight, aircraft on soft supports (rigid-body")
    print(f"                modes < 1/3 of the lowest elastic mode), surfaces balanced, servos powered. Acceptance:")
    for name, f, lo, hi in (("wing first bending (sym.)", F1_BEND, F1_BEND_LO, F1_BEND_HI),
                            ("wing second bending", F2_BEND, MODES_LO[0][1]["f"], F2_BEND),
                            ("wing first torsion", F1_TORS, F1_TORS * (1 - GVT_TOL), F1_TORS * (1 + GVT_TOL)),
                            ("tail heave on the booms", F_TAIL_HEAVE, F_TAIL_HEAVE * (1 - GVT_TOL), F_TAIL_HEAVE * (1 + GVT_TOL)),
                            ("tail roll on the booms", F_TAIL_ROLL, F_TAIL_ROLL * (1 - GVT_TOL), F_TAIL_ROLL * (1 + GVT_TOL)),
                            ("tail pitch on boom torsion", F_TAIL_PITCH, TAIL_PITCH_ACCEPT[0], TAIL_PITCH_ACCEPT[1])):
        print(f"                  {name:32s}{f:7.2f} Hz predicted, accept {lo:6.2f}-{hi:6.2f} Hz")
    G_c = G_TUBE_CLOSE if G_TUBE_CLOSE else G_TUBE_BAND[-1]
    f_pitch_c = F_TAIL_PITCH_MIN
    print(f"                a tail pitch frequency below {f_pitch_c:.2f} Hz means the tube is below "
          f"{G_c/ PA_PER_GPA:.2f} GPa and the aircraft does not fly.")
    print(f"  R-FLUT-BOOM-G the boom tube shear modulus shall be >= {G_c/ PA_PER_GPA:.2f} GPa, measured by a torsion test on the "
          f"delivered tube")
    print(f"                (1 m sample, torque {TORSION_TEST_NM:.1f} Nm = {TORSION_TEST_TAU/1e6:.0f} MPa shear, twist by dial gauge, "
          f"G = T L / (J theta));")
    print(f"                a pultruded UD tube at {G_TUBE_BAND[0]/ PA_PER_GPA:.0f}-{G_TUBE_BAND[1]/ PA_PER_GPA:.0f} GPa "
          f"{'does not reliably pass' if G_c > G_TUBE_BAND[0] else 'passes'}; a +/-45 wound tube at "
          f"{G_TUBE_BAND[-1]/ PA_PER_GPA:.0f} GPa {'passes' if G_c <= G_TUBE_BAND[-1] else 'does not'}"
          f"{'; the tube `lam` lays (' + format(G_TUBE/ PA_PER_GPA, '.2f') + ' GPa CLT) ' + ('passes' if G_TUBE >= G_c else 'does NOT pass') + ' by x' + format(G_TUBE/G_c, '.2f') if HAVE_LAM else ''}.")
    print(f"  R-FLUT-1      V_flutter >= {V_FLUT_REQ:.1f} m/s EAS on the as-measured GVT modes, re-run in this file with the")
    print(f"                measured frequencies substituted; on the numbers here the binding case ({BINDING}) is "
          f"{vtxt(V_FLUT_BIND)} ({vratio(V_FLUT_BIND, V_D)} V_D) -> {'MET' if FLUTTER_MET else 'FAILED'}.")
    print(f"  R-FLUT-NOTCH  for `fcs`: notch 1 centred {NOTCH_WING_HZ:.2f} Hz, width {NOTCH_WING_BW_HZ:.2f} Hz (wing bending, the")
    print(f"                skin band plus GVT tolerance); notch 2 centred {NOTCH_TAIL_HZ:.2f} Hz, width {NOTCH_TAIL_BW_HZ:.2f} Hz "
          f"(tail heave on the booms — the")
    print(f"                mode the pod's pitch gyro sees first). Both re-centred on the GVT result. Rate-loop crossover")
    print(f"                shall sit below {NOTCH_TAIL_HZ/3:.1f} Hz (a third of the first structural mode).")
    print(f"  R-FLUT-PROOF  first-article static proof to limit load: tip {TIP_DEFL_MIN*1000:.0f}-{TIP_DEFL_MAX*1000:.0f} mm, "
          f"set < 1 mm, no acoustic emission events above the noise.")
    print(f"  R-FLUT-AIL-BAL every surface 100 % statically balanced about its hinge ({M_BALANCE_TOTAL:.3f} kg total); "
          f"checked on the bench with the horn fitted.")
    print(f"  R-FLUT-AIL-ROT surface rotation modes >= {AIL_ROT_FREQ_FACTOR:.1f}x the carrying surface's first bending, at GVT.")
    print(f"  R-FLUT-FIN    fin lateral bending on the boom and fin torsion with the rudder are not in the model: GVT")
    print(f"                measures them, and the rudder is balanced ({M_BAL_RUDD_EACH*1000:.0f} g each) until they are.")
    print(f"  R-FLUT-WHIRL  the pusher's whirl-flutter is not assessed: `prop` supplies the propeller polar moment and")
    print(f"                the motor mount's pitch/yaw stiffness before first flight above V_C.")
    if HAVE_LAM:
        print(f"  R-FLUT-SKIN   CLOSED on analysis: the modes run on `lam`'s laid box ({lam.cand_str(lam.WING_ZONES[0]['box'][0])} "
              f"skin); any")
        print(f"                change to `lam`'s schedule re-runs this file (it imports it).")
    else:
        print(f"  R-FLUT-SKIN   `lam` absent: the {SKIN_PLIES}-ply fallback skin is ASSUMED; every GJ, mode and flutter")
        print(f"                speed here is re-run on `lam`'s schedule.")


# ═══════════════════════════════════════════════════════════════ reports
def main():
    print("=" * 78)
    print("FISCHER 26E — LAYER 3: AEROELASTICITY, WING-BOX FE AND FATIGUE (`flutter`)")
    print("=" * 78)
    section_report()
    modes_report()
    flutter_report()
    tail_report()
    balance_report()
    convergence_report()
    fatigue_report()
    requirements_report()
    selfcheck()
    print()
    print("=" * 78)
    print("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    print("=" * 78)
    for a, why in ASSUMPTIONS:
        print(f"  * {a}\n      {why}")
    print()
    print("=" * 78)
    print("STATUS OF THE LAYER-2 REQUIREMENTS THIS FILE CLOSES")
    print("=" * 78)
    print(f"  R-SD-FLUT-1  computed: wing {vtxt(V_FLUT_WING, 0)}, tail {vtxt(V_FLUT_TAIL)} against {V_FLUT_REQ:.1f} -> "
          f"{'MET' if FLUTTER_MET else 'FAILED'} on G_TUBE {G_TUBE/ PA_PER_GPA:.2f} GPa; OPEN until R-FLUT-BOOM-G is measured.")
    print(f"  R-SD-BOOM    the loaded boom mode is {F_TAIL_HEAVE:.2f} Hz, not {F_BOOM_SD:.1f}; GVT acceptance written (R-FLUT-GVT-1).")
    lmin = min(life_sorties(k) for k in ("shoe_bolt", "shoe_bearing", "pack_retention"))
    print(f"  R-SD-SHOE-1  launch spectrum integrated: the shortest shoe/pack-retention life is "
          f"{('unbounded' if not math.isfinite(lmin) else format(lmin, '.1e') + ' sorties')} against {N_SORTIES_LIFE:,} -> "
          f"{'MET' if lmin >= N_SORTIES_LIFE else 'FAILED'}.")
    print(f"  R-SD-GVT-1   the modes and their acceptance bands are in section 7; the notch for `fcs` is published.")
    print(f"  tip deflection prediction {TIP_DEFL*1000:.0f} mm ({TIP_DEFL_MIN*1000:.0f}-{TIP_DEFL_MAX*1000:.0f}) replaces layer 2's "
          f"{TIP_DEFL_SD*1000:.0f} mm read-back.")
    print(f"  for `fcs`/`sys`: NOTCH_WING_HZ {NOTCH_WING_HZ:.2f} (bw {NOTCH_WING_BW_HZ:.2f}), NOTCH_TAIL_HZ {NOTCH_TAIL_HZ:.2f} "
          f"(bw {NOTCH_TAIL_BW_HZ:.2f}), NOTCH_TAIL_PITCH_HZ {NOTCH_TAIL_PITCH_HZ:.2f} Hz.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(abs(V_D - sd.V_D) < 1e-12 and abs(S - pd.S_REF) < 1e-12, "speeds and areas imported")
    # --- linear algebra on known cases
    A = [[4.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 2.0]]
    vals, vecs = jacobi_eig(A)
    ok(abs(sum(vals) - 9.0) < 1e-9, "Jacobi: trace preserved")
    for j in range(3):
        r = max(abs(sum(A[i][k] * vecs[k][j] for k in range(3)) - vals[j] * vecs[i][j]) for i in range(3))
        ok(r < 1e-8, f"Jacobi: eigenpair {j} residual {r:.1e}")
    L = cholesky(A)
    ok(all(abs(sum(L[i][k] * L[j][k] for k in range(3)) - A[i][j]) < 1e-12 for i in range(3) for j in range(3)),
       "Cholesky reproduces the matrix")
    ok(abs(cdet([[1, 2], [3, 4]]) - (-2.0)) < 1e-12, "complex determinant on a 2x2")
    ok(abs(cdet([[1j, 0, 0], [0, 2, 0], [0, 0, 3]]) - 6j) < 1e-12, "complex determinant, complex diagonal")
    x = solve_real([[2.0, 1.0], [1.0, 3.0]], [3.0, 4.0])
    ok(abs(x[0] - 1.0) < 1e-12 and abs(x[1] - 1.0) < 1e-12, "Gauss solve")
    # --- the FE reproduces the uniform cantilever closed forms to 1 %
    L_u, EI_u, m_u, GJ_u, I_u = 2.0, 5000.0, 1.5, 800.0, 0.02
    nodes_u = [L_u * i / N_EL for i in range(N_EL + 1)]
    Kb, Mb, _ = bending_fe(nodes_u, lambda y: EI_u, lambda y: m_u)
    fb = [f for f, _, _ in modes_from(Kb, Mb, 2)]
    f1_cf = (1.875104 ** 2 / (2 * math.pi)) * math.sqrt(EI_u / (m_u * L_u ** 4))
    f2_cf = (4.694091 ** 2 / (2 * math.pi)) * math.sqrt(EI_u / (m_u * L_u ** 4))
    ok(abs(fb[0] / f1_cf - 1) < 0.01, f"FE bending f1 {fb[0]:.4f} vs closed form {f1_cf:.4f}")
    ok(abs(fb[1] / f2_cf - 1) < 0.01, f"FE bending f2 {fb[1]:.4f} vs closed form {f2_cf:.4f}")
    Kt, Mt, _ = torsion_fe(nodes_u, lambda y: GJ_u, lambda y: I_u)
    ft = [f for f, _, _ in modes_from(Kt, Mt, 2)]
    ft1_cf = (1.0 / (4 * L_u)) * math.sqrt(GJ_u / I_u)
    ok(abs(ft[0] / ft1_cf - 1) < 0.01, f"FE torsion f1 {ft[0]:.4f} vs closed form {ft1_cf:.4f}")
    ok(abs(ft[1] / (3 * ft1_cf) - 1) < 0.01, "FE torsion f2 = 3 f1 for the uniform rod")
    # the boom: the same FE on layer 2's bare tube reproduces layer 2's f1
    nodes_b = [BOOM_SD["L"] * i / N_EL for i in range(N_EL + 1)]
    Kb, Mb, _ = bending_fe(nodes_b, lambda y: sd.E_TUBE * BOOM_SD["I"], lambda y: BOOM_SD["mass"] / 1.15 / BOOM_SD["L"])
    ok(abs(modes_from(Kb, Mb, 1)[0][0] / F_BOOM_SD - 1) < 0.01, "bare boom f1 matches layer 2's closed form")
    # tip stiffness of a cantilever: static check of the bending FE against 3EI/L^3
    Kb, Mb, keep = bending_fe(nodes_u, lambda y: EI_u, lambda y: m_u)
    F = [0.0] * len(keep)
    F[-2] = 1.0
    w_tip = solve_real(Kb, F)[-2]
    ok(abs(w_tip * 3 * EI_u / L_u ** 3 - 1) < 1e-6, "FE tip deflection = P L^3 / 3EI")
    # --- eigenvalues real and positive, ordered
    for md in MODES_HI[0] + MODES_HI[1] + TAIL_MODES[0] + TAIL_MODES[1]:
        ok(math.isfinite(md["f"]) and md["f"] > 0 and md["gm"] > 0, "every mode has a real positive frequency and mass")
    ok(F1_BEND_HI < F2_BEND < F3_BEND and F1_TORS_HI < F2_TORS_HI, "modes ordered")
    ok(F1_BEND_LO <= F1_BEND <= F1_BEND_HI and F1_BEND_LO < F1_BEND_HI, "f1 band brackets the published value")
    # --- section model limits
    s0 = section(0.0)
    ok(s0["EI"] > s0["EI_caps"] > 0 and s0["GJ"] > 0 and s0["m"] > 0, "root section physical")
    ok(section(0.0, skin_E=E_SKIN_LO)["EI"] < s0["EI"], "softer skin, softer section")
    ok(section(0.0, t_skin=2 * s0.get("t_faces", T_SKIN))["GJ"] > s0["GJ"], "thicker skin, stiffer cell")
    ok(section(B / 2)["EI"] < s0["EI"] and section(B / 2)["m"] < s0["m"], "taper: tip lighter and softer")
    v1 = section_v1(0.0)
    ok(abs(GJ_SD_ROOT - 4 * (v1["h"] * v1["w"]) ** 2 * G_WEB * T_WEB / (2 * (v1["h"] + v1["w"]))) < 1e-6,
       "layer 2's Bredt cell reproduced with its own thickness")
    ok(all(kg > 0 for _, kg in WING_MASS_ROWS) and M_WING_STRUCT > sd.spar_mass(SPAR)[0],
       "wing build-up positive and heavier than the spar alone")
    # re-baseline 2: the rows are the laminate's; convergence against layer 1 is a computed verdict
    if HAVE_LAM:
        ok(abs(WING_VS_LAM) < 0.01, f"this file integrates lam's wing line to lam's row ({WING_VS_LAM:+.3%})")
        ok(abs(TAIL_VS_LAM) < 1e-9, "the tail row is lam's")
        ok(abs(AIL_STATIC_MOMENT_FL / AIL_STATIC_MOMENT - 1) < 0.02, "aileron static moment: own integration = lam's")
    ok(WING_CONVERGED == (abs(M_WING_TOTAL / WING_ROW_L1 - 1) <= CONV_TOL)
       and TAIL_CONVERGED == (abs(M_TAIL_TOTAL / TAIL_ROW_L1 - 1) <= CONV_TOL), "convergence verdicts computed")
    ok(SERVOS_IN_ROWS == 0.0 and not any("servo" in nm for nm, _ in WING_MASS_ROWS + M_TAIL_ROWS),
       "no servo mass in the structure rows (dyn owns them)")
    # --- deflection band ordering and the gap to layer 2
    ok(TIP_DEFL_MIN < TIP_DEFL_HI < TIP_DEFL_LO < TIP_DEFL_MAX, "deflection band ordered")
    ok(TIP_DEFL_LO < TIP_DEFL_SD, "the full box deflects less than layer 2's caps-only target")
    ok(abs(tip_deflection_box(E_scale=2.0) * 2 - tip_deflection_box()) < 1e-9, "deflection inversely linear in E")
    ok(tip_deflection_box(n_factor=0.0) == 0.0, "zero load, zero deflection")
    # --- unsteady aerodynamics limits
    ok(abs(theodorsen_C(1e-12) - 1.0) < 1e-9, "C(k -> 0) = 1")
    ok(abs(theodorsen_C(1e6) - 0.5) < 1e-3, "C(k -> inf) = 1/2")
    ok(abs(theodorsen_C(0.5)) < abs(theodorsen_C(0.1)) < 1.0, "|C(k)| decreasing")
    Lw, La, Mw, Ma = strip_aero(complex(0.0), 20.0, RHO_SL, 0.3, -0.3, complex(1.0), 1.0)
    ok(abs(Lw) == 0.0 and abs(Mw) == 0.0, "static: no force from a fixed displacement")
    ok(abs(La - 2 * math.pi * RHO_SL * 20.0 ** 2 * 0.3) < 1e-9, "static: lift slope 2 pi q c")
    ok(abs(Ma / La - 0.3 * (-0.3 + 0.5)) < 1e-12, "static: moment = lift x (EA - AC) arm")
    # zero-speed limit: the p-k roots at V -> 0 are the still-air modes, i.e.
    # the structure plus the air's apparent mass (pi rho b^2 per unit span),
    # undamped. Build that eigenproblem directly and compare.
    Qm = WING_MODEL.aero_matrix(complex(1.0), 1e-9, RHO_SL)     # p = 1: the p^2 coefficients only
    M_still = [[WING_MODEL.M[i][j] - Qm[i][j].real for j in range(WING_MODEL.n)] for i in range(WING_MODEL.n)]
    f_still = [math.sqrt(max(v, 0.0)) / (2 * math.pi) for v in
               generalized_eig([[WING_MODEL.K[i][j] if i == j else 0.0 for j in range(WING_MODEL.n)]
                                for i in range(WING_MODEL.n)], M_still)[0]]
    low = WING_MODEL.sweep(0.5, dV=0.5)[0][1]
    ok(all(abs(f / f0 - 1) < 0.02 for (f, z, k), f0 in zip(low, f_still)),
       f"p-k at V -> 0 recovers the still-air modes {[round(f,2) for f,_,_ in low]} vs {[round(f,2) for f in f_still]}")
    ok(all(abs(z) < 0.02 for f, z, k in low), "p-k at V -> 0 is undamped")
    ok(all(f0 < fv for f0, fv in zip(f_still, WING_MODEL.in_vacuo())), "apparent mass lowers every frequency")
    ok(all(abs(M - M_) < 1e-12 for r1, r2 in zip(WING_MODEL.M, zip(*WING_MODEL.M)) for M, M_ in zip(r1, r2)),
       "generalised mass symmetric")
    # --- flutter
    ok(all(v is None or v > 0 for v in (V_FLUT_WING, V_FLUT_TAIL)), "flutter speeds positive where found")
    ok(V_FLUT_BIND == min((v for v in (V_FLUT_WING, V_FLUT_TAIL) if v is not None), default=None),
       "the binding case is the lower flutter speed")
    ok(FLUTTER_MET == (V_FLUT_BIND is None or V_FLUT_BIND >= V_FLUT_REQ), "flutter verdict computed")
    # a stiffer wing flutters faster (and a softer one slower)
    if V_FLUT_WING is not None:
        V_soft = wing_flutter_model(gj_scale=0.5).flutter_speed(V_SWEEP_MAX, dV=5.0)[0]
        ok(V_soft is not None and V_soft < V_FLUT_WING, f"halving GJ lowers the wing flutter speed ({V_soft} vs {V_FLUT_WING:.1f})")
        V_stiff = wing_flutter_model(gj_scale=1.3).flutter_speed(1.4 * V_SWEEP_MAX, dV=5.0)[0]
        ok(V_stiff is None or V_stiff > V_FLUT_WING, f"1.3x GJ raises the wing flutter speed ({V_stiff} vs {V_FLUT_WING:.1f})")
    Vfs = [Vf if Vf is not None else float("inf") for _, _, Vf, _ in TAIL_G_ROWS]
    ok(all(Vfs[i] < Vfs[i + 1] for i in range(len(Vfs) - 1)), "tail flutter speed rises monotonically with the tube's G")
    ok(G_TUBE_CLOSE is None or G_TUBE_BAND[0] <= G_TUBE_CLOSE <= G_TUBE_BAND[-1], "closure G inside the band")
    # --- divergence and reversal
    q_u = divergence_uniform(GJ_u, 0.5, 0.1, 5.0, 3.0)
    q_cf = (math.pi / 2) ** 2 * GJ_u / (0.1 * 0.5 ** 2 * 5.0 * 3.0 ** 2)
    ok(abs(q_u / q_cf - 1) < 0.01, f"FE divergence on a uniform wing {q_u:.1f} vs closed form {q_cf:.1f}")
    ok(divergence_q(gj_scale=2.0)[0] > Q_DIV, "stiffer cell diverges later")
    ok(divergence_q(e_frac=0.0)[0] == float("inf"), "no offset, no divergence")
    ok(Q_REV < Q_DIV, "reversal below divergence")
    ok(abs(roll_effectiveness(0.01) - 1.0) < 1e-4, "roll effectiveness -> 1 at q -> 0")
    ok(abs(roll_effectiveness(V_REV)) < 1e-3, "roll effectiveness = 0 at the reversal speed")
    ok(roll_effectiveness(V_D) < roll_effectiveness(V_CRUISE) < 1.0, "effectiveness falls with speed")
    # --- balance
    ok(M_BAL_AIL_EACH > 0 and abs(M_BAL_AIL_EACH * L_HORN - AIL_STATIC_MOMENT) < 1e-12, "balance mass restores the hinge CG")
    # --- fatigue: Miner monotone and linear in N
    for pnt in FATIGUE_POINTS:
        D1, D2 = miner(N_SORTIES_LIFE, pnt), miner(2 * N_SORTIES_LIFE, pnt)
        ok(D2 >= D1 and abs(D2 - 2 * D1) <= 1e-9 * max(D2, 1e-300), f"Miner sum monotone and linear in N ({pnt})")
    ok(miner(0, "cap") == 0.0, "no sorties, no damage")
    ok(laminate_cycles(1.0) == 1.0 and laminate_cycles(0.5) > laminate_cycles(0.9), "laminate S-N sense")
    ok(bolt_cycles(SN_BOLT_DELTA_C / GAMMA_MF) == SN_BOLT_N_C, "bolt S-N passes through its category point")
    ok(bolt_cycles(1.0) == float("inf"), "bolt cut-off")
    ok(gust_exceedances_per_sortie(0.0) > gust_exceedances_per_sortie(5.0) > gust_exceedances_per_sortie(15.0) > 0,
       "gust exceedance curve decreasing")
    ok(abs(sum(c for _, c, _ in GUST_SPECTRUM) - (gust_exceedances_per_sortie(0.0) - gust_exceedances_per_sortie(GUST_U_MAX))) < 1e-6,
       "gust bins sum to the exceedance difference")
    if verbose:
        print(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = ([
    ("the wing box, its mass line, the tails and the boom tube are `lam`'s (imported, re-baseline 2)",
     "every GJ, mode and flutter speed moves with lam's schedule; lam's own assumptions list covers the laminate."),
    (f"skin band = +/-45 free .. restrained (CLT, lam); E_SCATTER {E_SCATTER:.0%}",
     "the restraint bound and the coupon scatter that make the f1 band and the proof-test band."),
    (f"tube G {G_TUBE/ PA_PER_GPA:.2f} GPa is lam's CLT prediction, band swept {G_TUBE_BAND[0]/ PA_PER_GPA:.0f}-{G_TUBE_BAND[-1]/ PA_PER_GPA:.0f} GPa",
     "the boom tube's shear modulus — the number that decides R-SD-FLUT-1 — is predicted, not measured (R-FLUT-BOOM-G)."),
    (f"tail c/4 on the boom axis (the reference axis), fin c/4 on the post, fin CG at {X_FIN_CG_FRAC:.0%} c_vt; "
     f"servos (`dyn`'s) lumped at the surfaces for the modes",
     "where the tail and fins sit on the booms; `loft` draws it."),
] if HAVE_LAM else [
    (f"FALLBACK (lam absent): SKIN_PLIES {SKIN_PLIES}, SHELL_PLIES {SHELL_PLIES} on {SHELL_CORE_T*1000:.0f} mm foam, ribs "
     f"{RIB_PLIES} ply/face at {RIB_PITCH*1000:.0f} mm, misc {MISC_STRUCT_FRAC:.0%}, AIL_KG_M2 {AIL_KG_M2:.2f}",
     "this file's v1 box; every GJ, mode, flutter speed and row moves when `lam` is back."),
    (f"SKIN_EFF_LO {SKIN_EFF_LO:.2f}, E_SCATTER {E_SCATTER:.0%}",
     "the skin-restraint lower bound and the coupon scatter that make the f1 band and the proof-test band."),
    (f"G_TUBE {G_TUBE/ PA_PER_GPA:.0f} GPa, band {G_TUBE_BAND[0]/ PA_PER_GPA:.0f}-{G_TUBE_BAND[-1]/ PA_PER_GPA:.0f} GPa",
     "the boom tube's shear modulus — the one number that decides R-SD-FLUT-1 (R-FLUT-BOOM-G)."),
    (f"tail cell {TAIL_BOX_FRONT:.0%}-{TAIL_BOX_REAR:.0%} c centred on the boom axis, fin c/4 on the post, fin CG at "
     f"{X_FIN_CG_FRAC:.0%} c_vt", "the tail's construction and where the fins sit on the booms; `loft` draws it."),
]) + [
    (f"box depth {BOX_DEPTH_FACTOR:.2f} t_max (layer 2), cell {BOX_X_FRONT:.0%}-{BOX_X_REAR:.0%} c, EA at the cell centroid",
     "section-geometry proportions of the SD7062 box; the EA position is the single biggest lever on divergence."),
    (f"L_HORN {L_HORN*1000:.0f} mm (brief), rotation-mode factor {AIL_ROT_FREQ_FACTOR:.1f}",
     "the balance criterion that substitutes for a T-function analysis."),
    ("Theodorsen by Jones' approximation, strip theory with the 3-D slope ratio, EAS with sea-level rho",
     "valid for k < 1 and AR >= 6; the flutter k is printed. No unsteady tip correction, no compressibility (M < 0.1)."),
    (f"K_SN_LAMINATE {K_SN_LAMINATE:.2f}/decade; gust N0 {GUST_N0:.1f} Hz, P1 {GUST_P1:.0f}, b1 {GUST_B1:.1f}, P2 {GUST_P2:.0e}, b2 {GUST_B2:.1f}; "
     f"reefed opening {N_OPEN_REEFED:.0f} g; landing {N_LAND_AIRFRAME:.0f} g",
     "the S-N and the spectra; the bolt curve is EN 1993-1-9 and is not assumed."),
    (f"GVT_TOL {GVT_TOL:.0%}, torsion-test shear {TORSION_TEST_TAU/1e6:.0f} MPa",
     "acceptance tolerances written into the requirements."),
]


if __name__ == "__main__":
    main()
