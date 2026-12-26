#!/usr/bin/env python3
# Fischer 26 family (26E, 26E-LE): invented by Jan Fischer. All rights owned by
# Fischer Ventures EOOD, Bulgaria (owner: Jan Fischer). Proprietary; all rights reserved.
"""
Fischer 26E — COMPOSITE LAMINATES, ALLOWABLES AND STRUCTURAL DETAIL, LAYER 3 (`lam`)
===================================================================================

Classical lamination theory written inline, the lamina properties of the two
wet-laid carbon fabrics the airframe is built from, the knockdown chain from a
handbook mean to a design allowable at -40 C and at a Sahel solar soak, first-
ply failure, ply schedules for every structural member of the wing, the pod,
the booms and the tails, the panel and web buckling that sets the rib pitch,
the bolted and bonded joints at the loads layer 2 publishes, and the coupon
programme that turns these handbook figures into a substantiation. Imports
layers 1 and 2 (`fischer26e_pd.py`, `fischer26e_sd.py`) and never redefines a
number that exists there. Replaces layer 1's WING_KG_M2, POD_MASS,
BOOM_TAIL_KG_M2 and STRUCT_PACK_FRAC rows with ply-built masses.

WHAT THIS IS
------------
The laminate layer. Layer 2 sized a spar and four joints on a set of design
allowables it states as "the family's" (E_UD, E_WEB, G_WEB, SIG_C_UD,
SIG_T_UD, TAU_WEB, SIG_BRG_WET, MIN_PLY_WET, RHO_CFRP) and said `lam` owns the
chain behind them. This file builds that chain from a named fibre, a named
laminating resin and a stated fibre volume, derives the laminate moduli and
the design allowables layer 2 uses, and publishes where they differ. It then
lays up the aircraft: a cap ply-drop schedule, webs, a sandwich skin whose
core thickness and rib pitch are SIZED together by panel buckling under the
layer-2 loads, ribs, aileron, hardpoints, the root fitting laminate, the pod
with its pack keel and bulkheads, the booms as a laminate rather than a class
figure, and the tails, with a region table over chord and span that covers
the planform and is asserted to.

WHAT THIS IS NOT
----------------
Not a finite-element stress analysis (the wing and tail panels are flat,
simply supported and handbook-formula — curvature and the D-nose are not
credited there; only the pod bay is a curved shell), not a
substantiation (no coupon has been made), not a fatigue analysis (`flutter`
owns the spectrum), and not a drawing. Where only a coupon, a DMA scan or a
first-article weighing answers, the answer is a REQUIREMENT R-LAM-<n> with an
acceptance number.

METHOD AND SOURCES
------------------
Micromechanics: rule of mixtures for E1 and nu12, Halpin-Tsai for E2 and G12
(Jones, *Mechanics of Composite Materials*, 2nd ed., ch. 3), Schapery's
thermal expansion, compression strength by the Budiansky-Fleck kink-band
formula (J. Mech. Phys. Solids 41, 1993). Lamination theory: Q, Q-bar, ABD
with thermal resultants (Jones ch. 4; Daniel & Ishai, *Engineering Mechanics
of Composite Materials*, ch. 7). Failure: Tsai-Wu with F12* = -1/2 and
maximum strain, first ply, both reported. Hot/wet: Chamis' property-retention
and wet-Tg equations (NASA TM-83320, 1983); maximum operating limit = wet Tg
minus 28 K (CMH-17-1G section 2.2.8 practice). B-basis from a mean by the
one-sided normal tolerance factor (Natrella's approximation, NBS Handbook 91).
Voids: Judd & Wright, SAMPE J. 14, 1978. Plate buckling: orthotropic
simply-supported plate in compression (Whitney, *Structural Analysis of
Laminated Anisotropic Plates*, 1987) and in shear (Seydel's formulas), the
sandwich transverse-shear reduction and face wrinkling (HexWeb *Honeycomb
Sandwich Design Technology*, Plantema). Shell buckling of the boom: NASA
SP-8007 knockdown. The pod bay between frames: an orthotropic sandwich
cylinder (Donnell, SP-8007 orthotropic and sandwich forms, axial knockdown),
Batdorf's Z as its validity parameter (NACA TR 874), curved-panel
interaction Rc + Rs^2 = 1 (Bruhn C9); the flat panel is printed beside it as
the conservative bound. Bonded joints: Volkersen shear lag and Hart-Smith's
elastic-plastic overlap rule (NASA CR-112236, 1973). Circular sandwich
bulkheads: Roark, *Formulas for Stress and Strain*, 7th ed., table 11.2.
Skin temperature: an energy balance with Incropera's natural- and forced-
convection correlations. Anything assumed rather than derived or cited is
marked ASSUMED in the output and listed at the end.

REVISION 3 (2026-09-29) — cross-audit A-8, A-9, A-10
----------------------------------------------------
This file now owns EVERY laminate in the pod: the shell, every frame on
`loft`'s cut table (the two pack "(retention)" stations included) and the pack
keel. All three are laid on ONE pack load set, published as PACK_LOADS:
USAR.561 forward crash on the pack (sd 4c), the down case at the larger of the
flight ultimate and the crash-down ultimate (the 7.17 g class; sd's V-n and
USAR.561), and the catapult shoe at the hot-high corner PEAK rail load factor
(sd 4b, A-28). The keel spans loft's two retention frames, not layer 1's whole
pod bay. The shell is laid on loft's lofted area (A-10), cited as a snapshot
because loft -> install -> lam forbids the import. `install` owns the pack
hardware (rails, straps, latches) and imports this file's keel; it no longer
sizes a keel or frames. The retention mass split is exported: RETENTION_SPLIT.
"""
import math
import sys
import fischer26e_pd as pd
import fischer26e_sd as sd
PA_PER_GPA = 1.0e9         # Pa per GPa, unit conversion for the printed moduli
# RE-BASELINE 2: this file imports NO sibling. `flutter` imports it (the wing's
# mass and stiffness distribution, the tails, the boom tube and the balance
# masses are exported below for that), so a reference back would be a cycle.

# ─────────────────────────────────────────────────────── constants, imported
G0 = pd.G0
MTOW = pd.MTOW
S = pd.S_REF
B = pd.B_SPAN
MAC = pd.MAC
C_ROOT, C_TIP, TAPER = pd.C_ROOT, pd.C_TIP, pd.TAPER
RHO_SL = pd.RHO_SL
SF_ULT = sd.SF_ULT
N_LIMIT_POS = sd.N_LIMIT_POS
N_LIMIT_NEG = sd.N_LIMIT_NEG
V_D = sd.V_D
V_CMAX = sd.V_CMAX
V_CRUISE = sd.V_CRUISE
T_ZERO_C = 273.15         # K at 0 C — definition
F_PER_K = 1.8             # degF per K — definition
F_OFFSET = 32.0           # degF at 0 C — definition


LISTING_WIDTH = 96        # columns of the printed listing (house style: 80-96)


def say(text="", end="\n"):
    """print(), wrapped at LISTING_WIDTH on a space; continuation lines keep
    the indent plus four. Tables are laid out to fit and are never wrapped."""
    out = []
    for line in str(text).split("\n"):
        ind = len(line) - len(line.lstrip(" "))
        while len(line) > LISTING_WIDTH:
            cut = line.rfind(" ", ind + 8, LISTING_WIDTH + 1)
            if cut <= ind + 8:
                break
            out.append(line[:cut].rstrip())
            line = " " * (ind + 4) + line[cut:].lstrip()
        out.append(line)
    print("\n".join(out), end=end)


def para(text):
    """A prose paragraph: whitespace runs collapsed, wrapped at LISTING_WIDTH
    with the paragraph's own indent; a newline starts a new paragraph."""
    for piece in str(text).split("\n"):
        _para1(piece)


def _para1(text):
    ind = len(text) - len(text.lstrip(" "))
    words = text.split()
    line, out = " " * ind, []
    for w in words:
        if len(line) + len(w) + (0 if line.strip() == "" else 1) > LISTING_WIDTH and line.strip():
            out.append(line)
            line = " " * ind + w
        else:
            line = line + ("" if line.strip() == "" else " ") + w
    out.append(line)
    print("\n".join(out))


def c_to_f(t_c):
    return t_c * F_PER_K + F_OFFSET


def f_to_c(t_f):
    return (t_f - F_OFFSET) / F_PER_K


# ──────────────────────────────────────────────── 0. small linear algebra
def mat_solve(A, b):
    """Gauss elimination with partial pivoting; A is n x n, b a vector."""
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for k in range(n):
        p = max(range(k, n), key=lambda r: abs(M[r][k]))
        if abs(M[p][k]) < 1e-300:
            raise ValueError("singular matrix")
        M[k], M[p] = M[p], M[k]
        for r in range(k + 1, n):
            f = M[r][k] / M[k][k]
            if f:
                for c in range(k, n + 1):
                    M[r][c] -= f * M[k][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def mat_inv(A):
    n = len(A)
    cols = [mat_solve(A, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def mat_vec(A, v):
    return [sum(a * x for a, x in zip(row, v)) for row in A]


def phi_normal(z):
    """Standard normal CDF by math.erf."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def z_normal(p):
    """Standard normal quantile by bisection on erf (no tables)."""
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if phi_normal(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def k_b_basis(n, content=0.90, confidence=0.95):
    """One-sided normal tolerance factor, Natrella's approximation (NBS
    Handbook 91, eq. 2-15): k = (z_p + sqrt(z_p^2 - a b)) / a,
    a = 1 - z_g^2 / (2(n-1)), b = z_p^2 - z_g^2 / n. B-basis is 90 % content
    at 95 % confidence (CMH-17); A-basis 99 % / 95 %."""
    zp, zg = z_normal(content), z_normal(confidence)
    a = 1.0 - zg * zg / (2.0 * (n - 1))
    b = zp * zp - zg * zg / n
    return (zp + math.sqrt(zp * zp - a * b)) / a


# ─────────────────────────────────────── 1. constituents and micromechanics
# CITED datasheet figures unless marked. The fibre is Toray T700S (12K,
# datasheet TY-030B): the fibre both 200 g/m^2 fabrics below are woven or
# stitched from. The resin is Hexion EPIKOTE MGS L285 / H285 (LBA-approved
# aviation laminating system, technical data sheet): the room-cure/post-cure
# system the family's "wet-laid" allowables are built on.
FIBRE = dict(name="Toray T700S", E1=230e9, sigma=4900e6, rho=1800.0,
             nu=0.20,                 # CITED class: carbon fibre axial Poisson
             E2=15e9, G12=15e9,       # ASSUMED: transverse and shear moduli of a PAN
             #                          fibre, not on the datasheet (WWFE-I class)
             a1=-0.38e-6, a2=7.0e-6)  # 1/K; axial CITED, radial ASSUMED class
RESIN = dict(name="EPIKOTE MGS L285/H285", E=3.0e9, nu=0.35, rho=1180.0,
             sigma_t=75e6,            # TDS band 70-80 MPa
             a=60e-6)                 # 1/K — ASSUMED class for an amine-cured epoxy
FAW_UD = 200.0e-3         # kg/m^2 — a 200 g/m^2 stitched T700S UD (the brief's fabric)
FAW_TW = 200.0e-3         # kg/m^2 — a 200 g/m^2 2x2 twill of the same fibre
VF_WET = 0.45             # fibre volume, vacuum-bagged wet layup — ASSUMED (hand-rolled
#                           unbagged 0.35-0.40; bagged 0.42-0.50; prepreg 0.55-0.60)
VOID_WET = 0.03           # void volume fraction, bagged wet layup — ASSUMED (2-4 %)
ETA_ALIGN_UD = 0.92       # fibre-waviness efficiency on E1 of a stitched UD — ASSUMED
ETA_CRIMP = 0.90          # crimp knockdown on a 2x2 twill's in-plane modulus — ASSUMED
ETA_XT = 0.70             # strength-translation efficiency, wet-laid UD tension — ASSUMED
MISALIGN_DEG = 2.5        # fibre misalignment for the kink-band compression — ASSUMED
YT_WET = 35e6             # Pa transverse tension, wet-laid UD at VF_WET — ASSUMED class mean
YC_WET = 120e6            # Pa transverse compression — ASSUMED class mean
S12_WET = 55e6            # Pa in-plane shear (also the kink-band yield) — ASSUMED class mean
HALPIN_XI_E2 = 2.0        # Halpin-Tsai reinforcing factor, circular fibres, E2 (Jones)
HALPIN_XI_G12 = 1.0       # the same for G12 (Jones)
# the prepreg lamina the boom tubes are rolled from (a commercial roll-wrapped tube)
VF_PREPREG = 0.58         # ASSUMED, autoclave/oven-cured roll-wrapped prepreg
VOID_PREPREG = 0.01       # ASSUMED
FAW_PREPREG = 125.0e-3    # kg/m^2 UD prepreg — ASSUMED class
ETA_XT_PREPREG = 0.80     # ASSUMED


def micromech(vf, void, faw, eta_align=ETA_ALIGN_UD, eta_xt=ETA_XT, name="UD"):
    """UD lamina from the constituents: rule of mixtures, Halpin-Tsai,
    Schapery, Budiansky-Fleck. Returns a lamina dict with moduli, strengths,
    CTEs, cured ply thickness and density."""
    f, m = FIBRE, RESIN
    vm = 1.0 - vf - void
    t_ply = faw / (f["rho"] * vf)
    rho = vf * f["rho"] + vm * m["rho"]
    E1 = eta_align * (vf * f["E1"] + vm * m["E"])
    nu12 = vf * f["nu"] + vm * m["nu"]

    def halpin(Pf, Pm, xi):
        eta = (Pf / Pm - 1.0) / (Pf / Pm + xi)
        return Pm * (1.0 + xi * eta * vf) / (1.0 - eta * vf)
    E2 = halpin(f["E2"], m["E"], HALPIN_XI_E2)
    Gm = m["E"] / (2.0 * (1.0 + m["nu"]))
    G12 = halpin(f["G12"], Gm, HALPIN_XI_G12)
    a1 = (f["a1"] * f["E1"] * vf + m["a"] * m["E"] * vm) / (f["E1"] * vf + m["E"] * vm)
    a2 = (1 + f["nu"]) * f["a2"] * vf + (1 + m["nu"]) * m["a"] * vm - a1 * nu12
    Xt = eta_xt * (vf * f["sigma"] + vm * m["E"] * f["sigma"] / f["E1"])
    Xc = kink_band(S12_WET, G12)
    return dict(name=name, E1=E1, E2=E2, G12=G12, nu12=nu12, a1=a1, a2=a2,
                Xt=Xt, Xc=Xc, Yt=YT_WET, Yc=YC_WET, S12=S12_WET,
                t=t_ply, rho=rho, areal=t_ply * rho, vf=vf, void=void)


def kink_band(tau_y, G12, phi_deg=MISALIGN_DEG):
    """Budiansky-Fleck: sigma_c = tau_y / (phi + gamma_y), gamma_y = tau_y/G12."""
    return tau_y / (math.radians(phi_deg) + tau_y / G12)


def fabric_from_ud(ud, name="twill"):
    """A balanced 2x2 twill as one orthotropic ply: the in-plane stiffness of
    [0/90] half-plies of the UD, knocked down for crimp; strengths strain-
    scaled from the UD (fibre-dominated) and the matrix shear kept."""
    h = ud["t"]
    Q = q_matrix(ud)
    Q0, Q90 = qbar(Q, 0.0), qbar(Q, 90.0)
    A = [[0.5 * h * (Q0[i][j] + Q90[i][j]) for j in range(3)] for i in range(3)]
    Ex = (A[0][0] - A[0][1] ** 2 / A[1][1]) / h * ETA_CRIMP
    nu = A[0][1] / A[1][1]
    Xt = ud["Xt"] / ud["E1"] * Ex
    Xc = ud["Xc"] / ud["E1"] * Ex
    return dict(name=name, E1=Ex, E2=Ex, G12=ud["G12"], nu12=nu,
                a1=0.5 * (ud["a1"] + ud["a2"]), a2=0.5 * (ud["a1"] + ud["a2"]),
                Xt=Xt, Xc=Xc, Yt=Xt, Yc=Xc, S12=ud["S12"], t=ud["t"],
                rho=ud["rho"], areal=ud["areal"], vf=ud["vf"], void=ud["void"])


# ──────────────────────────────────────────── 2. classical lamination theory
def q_matrix(L):
    """Reduced stiffness Q of a lamina in its material axes (Pa)."""
    nu21 = L["nu12"] * L["E2"] / L["E1"]
    d = 1.0 - L["nu12"] * nu21
    return [[L["E1"] / d, L["nu12"] * L["E2"] / d, 0.0],
            [L["nu12"] * L["E2"] / d, L["E2"] / d, 0.0],
            [0.0, 0.0, L["G12"]]]


def qbar(Q, theta_deg):
    """Transformed reduced stiffness Q-bar at ply angle theta (Jones eq. 2.85)."""
    t = math.radians(theta_deg)
    c, s = math.cos(t), math.sin(t)
    c2, s2, cs = c * c, s * s, c * s
    Q11, Q12, Q22, Q66 = Q[0][0], Q[0][1], Q[1][1], Q[2][2]
    Qb11 = Q11 * c2 * c2 + 2 * (Q12 + 2 * Q66) * s2 * c2 + Q22 * s2 * s2
    Qb12 = (Q11 + Q22 - 4 * Q66) * s2 * c2 + Q12 * (s2 * s2 + c2 * c2)
    Qb22 = Q11 * s2 * s2 + 2 * (Q12 + 2 * Q66) * s2 * c2 + Q22 * c2 * c2
    Qb16 = (Q11 - Q12 - 2 * Q66) * s * c2 * c - (Q22 - Q12 - 2 * Q66) * s2 * s * c
    Qb26 = (Q11 - Q12 - 2 * Q66) * s2 * s * c - (Q22 - Q12 - 2 * Q66) * s * c2 * c
    Qb66 = (Q11 + Q22 - 2 * Q12 - 2 * Q66) * s2 * c2 + Q66 * (s2 * s2 + c2 * c2)
    return [[Qb11, Qb12, Qb16], [Qb12, Qb22, Qb26], [Qb16, Qb26, Qb66]]


def alpha_xy(L, theta_deg):
    """Lamina CTE in laminate axes (engineering shear strain convention)."""
    t = math.radians(theta_deg)
    c, s = math.cos(t), math.sin(t)
    return [L["a1"] * c * c + L["a2"] * s * s,
            L["a1"] * s * s + L["a2"] * c * c,
            2.0 * (L["a1"] - L["a2"]) * s * c]


def laminate(plies):
    """plies: [(lamina, theta_deg, t)] bottom to top. Returns the ABD matrix,
    thickness, z-coordinates, areal mass and the unit-dT thermal resultants."""
    h = sum(p[2] for p in plies)
    A = [[0.0] * 3 for _ in range(3)]
    Bm = [[0.0] * 3 for _ in range(3)]
    D = [[0.0] * 3 for _ in range(3)]
    NT, MT = [0.0] * 3, [0.0] * 3
    z = -h / 2
    zs = []
    m = 0.0
    for L, th, t in plies:
        z0, z1 = z, z + t
        zs.append((z0, z1))
        Qb = qbar(q_matrix(L), th)
        ax = alpha_xy(L, th)
        for i in range(3):
            for j in range(3):
                A[i][j] += Qb[i][j] * (z1 - z0)
                Bm[i][j] += 0.5 * Qb[i][j] * (z1 ** 2 - z0 ** 2)
                D[i][j] += Qb[i][j] * (z1 ** 3 - z0 ** 3) / 3.0
            qa = sum(Qb[i][k] * ax[k] for k in range(3))
            NT[i] += qa * (z1 - z0)
            MT[i] += 0.5 * qa * (z1 ** 2 - z0 ** 2)
        m += t * L["rho"]
        z = z1
    ABD = [A[i] + Bm[i] for i in range(3)] + [Bm[i] + D[i] for i in range(3)]
    return dict(plies=plies, h=h, A=A, B=Bm, D=D, ABD=ABD, zs=zs, areal=m,
                NT=NT, MT=MT)


def lam_constants(lm):
    """In-plane engineering constants from A^-1 (free, sigma_y = 0), plus the
    restrained axial modulus A11/h (eps_y = 0)."""
    h = lm["h"]
    a = mat_inv(lm["A"])
    return dict(Ex=1.0 / (a[0][0] * h), Ey=1.0 / (a[1][1] * h), Gxy=1.0 / (a[2][2] * h),
                nuxy=-a[0][1] / a[0][0], Ex_restrained=lm["A"][0][0] / h,
                Ey_restrained=lm["A"][1][1] / h)


def ply_response(lm, N, M=(0.0, 0.0, 0.0), dT=0.0):
    """Mid-plane strains and curvatures for resultants N (N/m), M (N) and a
    uniform temperature change dT (K) from the stress-free temperature; then,
    at the mid-surface of each ply, the material-axis strains (total, and
    free-thermal) and stresses. Returns [(lamina, theta, eps12, eps12_T, sig12)]."""
    load = [N[i] + lm["NT"][i] * dT for i in range(3)] + \
           [M[i] + lm["MT"][i] * dT for i in range(3)]
    e = mat_solve(lm["ABD"], load)
    out = []
    for (L, th, t), (z0, z1) in zip(lm["plies"], lm["zs"]):
        for z in (z0, z1):
            exy = [e[i] + z * e[3 + i] for i in range(3)]
            r = math.radians(th)
            c, s = math.cos(r), math.sin(r)
            e1 = c * c * exy[0] + s * s * exy[1] + s * c * exy[2]
            e2 = s * s * exy[0] + c * c * exy[1] - s * c * exy[2]
            g12 = -2 * s * c * exy[0] + 2 * s * c * exy[1] + (c * c - s * s) * exy[2]
            eT = [L["a1"] * dT, L["a2"] * dT, 0.0]
            Q = q_matrix(L)
            em = [e1 - eT[0], e2 - eT[1], g12]
            sig = mat_vec(Q, em)
            out.append((L, th, [e1, e2, g12], eT, sig))
    return out


def tsai_wu_ratio(L, sig_T, sig_M):
    """Strength ratio R such that sig_T + R sig_M reaches the Tsai-Wu
    surface (F12* = -1/2). Returns +inf if the mechanical load never fails."""
    F1 = 1 / L["Xt"] - 1 / L["Xc"]
    F2 = 1 / L["Yt"] - 1 / L["Yc"]
    F11 = 1 / (L["Xt"] * L["Xc"])
    F22 = 1 / (L["Yt"] * L["Yc"])
    F66 = 1 / L["S12"] ** 2
    F12 = -0.5 * math.sqrt(F11 * F22)

    def quad(a, b):
        return F11 * a[0] * b[0] + F22 * a[1] * b[1] + F66 * a[2] * b[2] + \
            F12 * (a[0] * b[1] + a[1] * b[0])
    qa = quad(sig_M, sig_M)
    qb = 2 * quad(sig_T, sig_M) + F1 * sig_M[0] + F2 * sig_M[1]
    qc = quad(sig_T, sig_T) + F1 * sig_T[0] + F2 * sig_T[1] - 1.0
    if qc >= 0:
        return 0.0                                  # thermal alone fails the ply
    if qa < 1e-30:
        return float("inf") if qb <= 0 else -qc / qb
    return (-qb + math.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa)


def max_strain_ratio(L, eps_T_mech, eps_M):
    """Maximum-strain criterion (strain allowables = strength / modulus).
    eps_T_mech is the residual MECHANICAL strain the thermal case leaves."""
    lims = [(L["Xt"] / L["E1"], L["Xc"] / L["E1"]),
            (L["Yt"] / L["E2"], L["Yc"] / L["E2"]),
            (L["S12"] / L["G12"], L["S12"] / L["G12"])]
    R = float("inf")
    for k in range(3):
        em, et = eps_M[k], eps_T_mech[k]
        lt, lc = lims[k]
        if k == 2:
            if abs(em) > 1e-30:
                R = min(R, (lt - math.copysign(1, em) * et) / abs(em))
            continue
        if em > 1e-30:
            R = min(R, (lt - et) / em)
        elif em < -1e-30:
            R = min(R, (lc + et) / (-em))
    return max(R, 0.0)


def fpf(lm, N, M=(0.0, 0.0, 0.0), dT=0.0, laminae=None):
    """First-ply failure: the factor on the MECHANICAL load (N, M) at which
    the first ply fails, with the thermal residual held. laminae optionally
    maps a lamina name to an environmentally knocked-down copy for the
    strengths. Returns (R_tsai_wu, R_max_strain, governing ply index)."""
    th = ply_response(lm, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), dT)
    me = ply_response(lm, N, M, 0.0)
    Rtw, Rms, gov = float("inf"), float("inf"), 0
    for i, ((L, a, eT_tot, eT_free, sT), (_, _, eM, _, sM)) in enumerate(zip(th, me)):
        Ls = laminae.get(L["name"], L) if laminae else L
        r1 = tsai_wu_ratio(Ls, sT, sM)
        e_res = [eT_tot[k] - eT_free[k] for k in range(3)]
        r2 = max_strain_ratio(Ls, e_res, eM)
        if min(r1, r2) < min(Rtw, Rms):
            gov = i // 2
        Rtw, Rms = min(Rtw, r1), min(Rms, r2)
    return Rtw, Rms, gov


# the three laminae every schedule below is built from
UD = micromech(VF_WET, VOID_WET, FAW_UD, name="UD200")
TW = fabric_from_ud(micromech(VF_WET, VOID_WET, FAW_TW, name="tw-ud"), name="TW200")
PP = micromech(VF_PREPREG, VOID_PREPREG, FAW_PREPREG, eta_xt=ETA_XT_PREPREG, name="PP125")
PPTW = fabric_from_ud(PP, name="PP-TW")      # a woven prepreg ply for the tube's +/-45 layers
T_UD, T_TW, T_PP = UD["t"], TW["t"], PP["t"]
AREAL_SD_PLY = sd.MIN_PLY_WET * sd.RHO_CFRP        # what layer 2's ply weighs, kg/m^2


def ply_stack(lamina, angles, t=None):
    t = lamina["t"] if t is None else t
    return [(lamina, a, t) for a in angles]


def symmetric(stack):
    return stack + list(reversed(stack))


# ─────────────────────────────── 3. environment: skin temperature and resin Tg
SIGMA_SB = 5.670374e-8    # W/m^2 K^4 — CODATA
CP_AIR_LAM = 1005.0       # J/kg K — property of air
PR_AIR_LAM = 0.71         # Prandtl number of air — property
G_SUN = 1000.0            # W/m^2, clear-sky noon irradiance normal to the sun — standard (ASTM G173 class)
EPS_PAINT = 0.90          # thermal emissivity of a painted composite — ASSUMED
SKY_DEPRESSION_K = 20.0   # clear-sky radiative sink below ambient — ASSUMED (desert, dry air)
U_BREEZE = 2.0            # m/s, the light-wind parked case — ASSUMED
PAINTS = [("matt dark camouflage (olive/charcoal)", 0.90),     # ASSUMED class absorptances
          ("mid grey", 0.60),
          ("light grey", 0.40),
          ("gloss white", 0.25)]
PAINT_ADOPTED = "light grey"    # DECISION written here; R-LAM-6 measures it
MOL_MARGIN_K = 50.0 / F_PER_K   # wet Tg minus the maximum operating limit, 50 degF (CMH-17-1G 2.2.8)
T_REF_C = 21.0            # C (70 degF) — Chamis' reference temperature
M_SAT_PCT = 1.2           # % moisture at 85 % RH equilibrium, amine epoxy at VF_WET — ASSUMED class
CURE_STATES = [            # (name, dry Tg C, the TDS's approved operating maximum C)
    ("room cure, no post-cure", 55.0, 50.0),              # L285 TDS / LBA approval (CITED): +50 C
    ("post-cured (TDS schedule)", 85.0, 72.0)]              # the same after heat treatment: +72 C
#                           dry Tg values are ASSUMED as the TDS class (DMA onset); R-LAM-5 measures them
PVC_CORE_TMAX_C = 70.0    # C, continuous service limit of an H-grade cross-linked PVC foam — CITED (DIAB class)
PMI_CORE_TMAX_C = 130.0   # C, a PMI foam (Rohacell WF class) — CITED class, conservative


def air_props(h, T_K):
    """rho, mu, k of air at altitude h and temperature T_K, by layer 1's ISA
    (the temperature offset is chosen to land on T_K at h's pressure)."""
    T_std = pd.isa(h)[1]
    rho, T, mu = pd.isa(h, T_K - T_std)
    return rho, mu, mu * CP_AIR_LAM / PR_AIR_LAM


def h_natural_up(dT, L, T_film, h_alt=0.0):
    """Hot plate facing up, Incropera eq. 9.30/9.31 on L = A/P."""
    rho, mu, k = air_props(h_alt, T_film)
    nu = mu / rho
    alpha = k / (rho * CP_AIR_LAM)
    Ra = G0 * (1.0 / T_film) * max(dT, 1e-6) * L ** 3 / (nu * alpha)
    Nu = 0.54 * Ra ** 0.25 if Ra < 1e7 else 0.15 * Ra ** (1.0 / 3.0)
    return Nu * k / L


def h_forced_plate(U, L, T_film, h_alt=0.0):
    """Flat plate, chord-averaged: laminar 0.664 Re^0.5 Pr^1/3, mixed
    (0.037 Re^0.8 - 871) Pr^1/3 above Re 5e5 (Incropera eq. 7.30/7.38)."""
    rho, mu, k = air_props(h_alt, T_film)
    Re = rho * U * L / mu
    if Re < 5e5:
        Nu = 0.664 * Re ** 0.5 * PR_AIR_LAM ** (1.0 / 3.0)
    else:
        Nu = (0.037 * Re ** 0.8 - 871.0) * PR_AIR_LAM ** (1.0 / 3.0)
    return Nu * k / L


def skin_temperature(alpha, T_amb_C, U=0.0, h_alt=0.0, chord=None):
    """Equilibrium upper-skin temperature under G_SUN, back face adiabatic
    (the foam-cored shell insulates the interior — worst case). Convection
    is the larger of natural and forced; radiation to a sky SKY_DEPRESSION_K
    below ambient. Bisection on the balance. Returns C."""
    c = MAC if chord is None else chord
    Ta = T_amb_C + T_ZERO_C
    Tsky = Ta - SKY_DEPRESSION_K
    lo, hi = Ta - SKY_DEPRESSION_K, Ta + 150.0
    for _ in range(100):
        Ts = 0.5 * (lo + hi)
        Tf = 0.5 * (Ts + Ta)
        hc = h_natural_up(Ts - Ta, c / 2.0, Tf, h_alt)
        if U > 0:
            hc = max(hc, h_forced_plate(U, c, Tf, h_alt))
        q = alpha * G_SUN - hc * (Ts - Ta) - EPS_PAINT * SIGMA_SB * (Ts ** 4 - Tsky ** 4)
        if q > 0:
            lo = Ts
        else:
            hi = Ts
    return 0.5 * (lo + hi) - T_ZERO_C


def tg_wet(tg_dry_c, m_pct=M_SAT_PCT):
    """Chamis: Tg_wet = (0.005 M^2 - 0.10 M + 1) Tg_dry, in degF."""
    return f_to_c((0.005 * m_pct ** 2 - 0.10 * m_pct + 1.0) * c_to_f(tg_dry_c))


def tg_dry_required(tg_wet_c, m_pct=M_SAT_PCT):
    return f_to_c(c_to_f(tg_wet_c) / (0.005 * m_pct ** 2 - 0.10 * m_pct + 1.0))


def chamis_factor(T_c, tg_dry_c, wet):
    """Matrix-property retention sqrt((Tg_w - T)/(Tg_d - T0)) (NASA TM-83320).
    Zero at or above the governing Tg: no matrix left to design with."""
    tg = tg_wet(tg_dry_c) if wet else tg_dry_c
    if T_c >= tg:
        return 0.0
    return math.sqrt((tg - T_c) / (tg_dry_c - T_REF_C))


T_AMB_HOT = pd.T_AMB_MAX
T_AMB_COLD = pd.T_AMB_MIN
T_SKIN_ROWS = [(nm, a, skin_temperature(a, T_AMB_HOT), skin_temperature(a, T_AMB_HOT, U=U_BREEZE))
               for nm, a in PAINTS]
ALPHA_ADOPTED = dict(PAINTS)[PAINT_ADOPTED]
T_SKIN_DARK = T_SKIN_ROWS[0][2]
T_SKIN_ADOPTED = skin_temperature(ALPHA_ADOPTED, T_AMB_HOT)
_RHO_H, _T_H, _MU_H = pd.isa(pd.CRUISE_ALT, pd.DT_HOT)
T_SKIN_FLIGHT_HOT = skin_temperature(ALPHA_ADOPTED, _T_H - T_ZERO_C, U=pd.V_CRUISE_DESIGN,
                                     h_alt=pd.CRUISE_ALT)
T_DESIGN_HOT = T_SKIN_ADOPTED          # ETW, SOAK: parked on the rail, then launched (pod, keel, shoe, fittings)
T_DESIGN_FLIGHT = skin_temperature(ALPHA_ADOPTED, T_AMB_HOT,
                                   U=pd.CRUISE_VS_MARGIN * sd.V_S1)   # ETW, FLIGHT: climb-out in the +50 C air
TG_WET_REQ = T_DESIGN_HOT + MOL_MARGIN_K
TG_DRY_REQ = tg_dry_required(TG_WET_REQ)
TG_DRY_REQ_DARK = tg_dry_required(T_SKIN_DARK + MOL_MARGIN_K)
TG_STEP = 5.0             # C — the requirement is written on a 5 C step
TG_DRY_DESIGN = math.ceil(TG_DRY_REQ / TG_STEP) * TG_STEP   # the resin this airframe is SIZED on (R-LAM-5)
CURE_ROWS = [(nm, tgd, tmax, tg_wet(tgd), tg_wet(tgd) - MOL_MARGIN_K) for nm, tgd, tmax in CURE_STATES]
CURE_FAMILY = CURE_ROWS[-1]            # the family's resin at its best (post-cured)
POSTCURE_BELOW_TG_K = 20.0             # post-cure temperature below the dry Tg it produces — ASSUMED
T_STRESS_FREE = TG_DRY_DESIGN - POSTCURE_BELOW_TG_K
#   a laminate locks its residual stress in on cool-down from its last cure
#   temperature; this is the stress-free temperature of the cold-dry residuals


def environment_report():
    say()
    say("=" * 88)
    say("1. ENVIRONMENT — the skin in the Sahel sun, and the resin it has to live in")
    say("=" * 88)
    para(f"  upper wing skin at {T_AMB_HOT:+.0f} C ambient (layer 1's envelope), sun {G_SUN:.0f} W/m^2 normal, "
          f"emissivity {EPS_PAINT:.2f},"
         f" " f"  sky {SKY_DEPRESSION_K:.0f} K below ambient, back face adiabatic, characteristic length MAC/2 = "
          f"{MAC/2*1000:.0f} mm:")
    say(f"  {'finish':42s}{'alpha':>6s}{'still air C':>13s}{f'{U_BREEZE:.0f} m/s wind C':>14s}")
    for nm, a, t0, t1 in T_SKIN_ROWS:
        tag = "  <- ADOPTED" if nm == PAINT_ADOPTED else ""
        say(f"  {nm:42s}{a:6.2f}{t0:13.1f}{t1:14.1f}{tag}")
    para(f"  in flight at {pd.CRUISE_ALT:,.0f} m on the +{pd.DT_HOT:.0f} K day ({_T_H - T_ZERO_C:+.1f} C), "
          f"{pd.V_CRUISE_DESIGN:.1f} m/s TAS, same finish: {T_SKIN_FLIGHT_HOT:.1f} C — the"
         f" " f"  airflow takes the soak away in flight; the design case is the aircraft parked on the rail and"
         f" " f"  then launched at {pd.launch_case()['a_g']:.2f} g. ETW DESIGN TEMPERATURE {T_DESIGN_HOT:.1f} C "
          f"({PAINT_ADOPTED}, still air).")
    say()
    para(f"  resin {RESIN['name']}, moisture {M_SAT_PCT:.1f} % at 85 % RH (ASSUMED); wet Tg by Chamis;"
         f" " f"  maximum operating limit MOL = wet Tg - {MOL_MARGIN_K:.1f} K (CMH-17-1G, 50 degF):")
    say(f"  {'cure state':30s}{'dry Tg':>8s}{'wet Tg':>8s}{'MOL':>7s}{'TDS max':>9s}"
          f"{'vs ' + format(T_DESIGN_HOT, '.0f') + ' C':>10s}{'vs dark':>9s}")
    for nm, tgd, tmax, tgw, mol in CURE_ROWS:
        v1 = "met" if mol >= T_DESIGN_HOT else "FAILED"
        v2 = "met" if mol >= T_SKIN_DARK else "FAILED"
        say(f"  {nm:30s}{tgd:8.1f}{tgw:8.1f}{mol:7.1f}{tmax:9.1f}{v1:>10s}{v2:>9s}")
    para(f"  the MOL rule asks a WET Tg of {TG_WET_REQ:.1f} C at the adopted finish -> a DRY Tg of "
          f"{TG_DRY_REQ:.1f} C; under the dark"
         f" " f"  finish ({T_SKIN_DARK:.1f} C) a dry Tg of {TG_DRY_REQ_DARK:.1f} C. "
          f"{'Neither cure state' if all(r[1] < TG_DRY_REQ for r in CURE_ROWS) else 'Not every cure state'} of the "
          f"family's resin reaches it:")
    para(f"  the room-cure laminate's TDS limit is the envelope's ambient itself ({CURE_ROWS[0][2]:.0f} C) "
          f"before any sun, and the"
         f" " f"  post-cured one sits {CURE_FAMILY[4] - T_DESIGN_HOT:+.1f} K from the adopted-finish soak on "
          f"the MOL rule. FINDING: the"
         f" " f"  airframe needs an elevated-temperature post-cure or a higher-Tg laminating system with a"
         f" " f"  measured DRY Tg >= {TG_DRY_REQ:.1f} C (R-LAM-5). This file SIZES the airframe on a resin of "
          f"dry Tg {TG_DRY_DESIGN:.0f} C"
         f" " f"  (the requirement on a {TG_STEP:.0f} C step), stress-free at {T_STRESS_FREE:.0f} C after its "
          f"post-cure, and shows in"
         f" " f"  section 2 what the family's resin would keep. Two ETW design temperatures: the SOAK "
          f"{T_DESIGN_HOT:.1f} C"
         f" " f"  (rail, launch, ground loads) and the FLIGHT {T_DESIGN_FLIGHT:.1f} C (climb-out at "
          f"{pd.CRUISE_VS_MARGIN:.1f} V_S1 in {T_AMB_HOT:+.0f} C air: gusts).")
    core_ok = PVC_CORE_TMAX_C >= T_DESIGN_HOT
    para(f"  foam core: an H-grade PVC is rated to {PVC_CORE_TMAX_C:.0f} C continuous -> "
          f"{'inside' if core_ok else 'OUTSIDE'} at the adopted finish, "
          f"{'inside' if PVC_CORE_TMAX_C >= T_SKIN_DARK else 'OUTSIDE'} under the dark one;"
         f" " f"  a PMI core ({PMI_CORE_TMAX_C:.0f} C) closes both (R-LAM-7).")


# ─────────────────────────────── 4. the knockdown chain and design allowables
N_COUPON_B = 18           # specimens behind a B-basis value: 3 batches x 6 (CMH-17-1G 8.3)
CV_FIBRE = 0.08           # coefficient of variation, fibre-dominated, wet layup — ASSUMED
CV_MATRIX = 0.10          # the same, matrix-dominated — ASSUMED
K_B = k_b_basis(N_COUPON_B)
VOID_REF = 0.01           # the void content the class means stand for — ASSUMED
VOID_KD_MATRIX = 0.07     # per 1 % voids, matrix-dominated (ILSS, compression) — Judd & Wright 1978
VOID_KD_FIBRE = 0.02      # per 1 % voids, fibre-dominated tension — ASSUMED (Judd & Wright: small)
K_XT_CTD = 0.95           # fibre tension at -40 C dry against RTD — ASSUMED (CMH-17 trend)
BRG_MEAN_RTD = 480e6      # Pa, quasi-isotropic wet-laid twill, ASTM D5961 proc. A, 2 % offset,
#                           finger-tight — ASSUMED class mean
ENVS = [("RTD", T_REF_C, False), ("CTD", T_AMB_COLD, False),
        ("ETW flight", T_DESIGN_FLIGHT, True), ("ETW soak", T_DESIGN_HOT, True)]
MATRIX_KEYS = ("E2", "G12", "Yt", "Yc", "S12")
STRENGTH_KEYS = ("Xt", "Xc", "Yt", "Yc", "S12")


def void_factor(fibre_dominated, void=VOID_WET):
    per = VOID_KD_FIBRE if fibre_dominated else VOID_KD_MATRIX
    return 1.0 - per * max(0.0, void - VOID_REF) * 100.0


def env_lamina(L, T_c, wet, tg_dry=TG_DRY_DESIGN, basis=False):
    """A copy of lamina L at (T, wet): matrix moduli and strengths by
    Chamis' retention (strengths never above RTD — cold does not add
    strength we would design to), compression re-derived by the kink band on
    the retained shear yield and modulus, cold fibre tension by K_XT_CTD.
    basis=True applies the B-basis and void knockdowns: a DESIGN lamina."""
    F = chamis_factor(T_c, tg_dry, wet)
    out = dict(L)
    for k in MATRIX_KEYS:
        f = F if k in ("E2", "G12") else min(F, 1.0)
        out[k] = L[k] * max(f, 1e-6)
    kb0 = kink_band(S12_WET, L["G12"])
    kb1 = kink_band(S12_WET * max(min(F, 1.0), 1e-6), L["G12"] * max(F, 1e-6))
    out["Xc"] = L["Xc"] * kb1 / kb0
    if T_c < T_REF_C:
        out["Xt"] = L["Xt"] * K_XT_CTD
    if basis:
        kf, km = 1.0 - K_B * CV_FIBRE, 1.0 - K_B * CV_MATRIX
        out["Xt"] *= kf * void_factor(True, L["void"])
        for k in ("Xc", "Yt", "Yc", "S12"):
            out[k] *= km * void_factor(False, L["void"])
    out["chamis"] = F
    return out


def design_set(T_c, wet, tg_dry=TG_DRY_DESIGN, basis=True):
    return {L["name"]: env_lamina(L, T_c, wet, tg_dry, basis) for L in (UD, TW, PP, PPTW)}


def lam_at(stack, envset):
    """Rebuild a stack with the environmental laminae (stiffness follows)."""
    return laminate([(envset[L["name"]], a, t) for L, a, t in stack])


# the reference laminates the allowables are quoted on
STACK_CAP = ply_stack(UD, [0, 0, 0, 0])
STACK_WEB = symmetric(ply_stack(TW, [45]))            # one twill ply at 45 = +/-45 fibres; [45]s
STACK_WEB_UD = symmetric(ply_stack(UD, [45, -45]))    # the same angles from UD, for the residuals
STACK_QI = symmetric(ply_stack(TW, [0, 45]))          # quasi-isotropic twill: the fitting laminate
LAM_CAP, LAM_WEB, LAM_QI = laminate(STACK_CAP), laminate(STACK_WEB), laminate(STACK_QI)
C_CAP, C_WEB, C_QI = lam_constants(LAM_CAP), lam_constants(LAM_WEB), lam_constants(LAM_QI)
E_UD_LAM = C_CAP["Ex"]
E_WEB_FREE = C_WEB["Ex"]
E_WEB_RESTRAINED = C_WEB["Ex_restrained"]
G_WEB_LAM = C_WEB["Gxy"]
RHO_LAM = UD["rho"]


def laminate_strength(stack, envset, mode, dT=0.0):
    """Laminate FPF stress (Pa, on the laminate thickness) under a unit
    resultant in `mode` ('xt', 'xc', 'xy'); returns (sigma TW, sigma MS,
    the smaller, the criterion that governs)."""
    lm = lam_at(stack, envset)
    N = {"xt": (1.0, 0.0, 0.0), "xc": (-1.0, 0.0, 0.0), "xy": (0.0, 0.0, 1.0)}[mode]
    rtw, rms, _ = fpf(lm, N, dT=dT)
    s_tw, s_ms = rtw / lm["h"], rms / lm["h"]
    return s_tw, s_ms, min(s_tw, s_ms), ("Tsai-Wu" if s_tw <= s_ms else "max strain")


ENV_SETS = {nm: design_set(T, w) for nm, T, w in ENVS}
MEAN_RTD = design_set(T_REF_C, False, basis=False)
DT_COLD = T_AMB_COLD - T_STRESS_FREE


def allowables():
    """Design allowables per environment: cap tension/compression, web
    shear, skin compression, bearing. Cold rows carry the residual dT."""
    rows = {}
    for nm, T, wet in ENVS:
        es = ENV_SETS[nm]
        dT = DT_COLD if T < T_REF_C else 0.0
        F = chamis_factor(T, TG_DRY_DESIGN, wet)
        brg = (BRG_MEAN_RTD * (1.0 - K_B * CV_MATRIX) * void_factor(False)
               * min(F, 1.0))
        rows[nm] = dict(T=T, F=F,
                        cap_t=laminate_strength(STACK_CAP, es, "xt", dT),
                        cap_c=laminate_strength(STACK_CAP, es, "xc", dT),
                        web_s=laminate_strength(STACK_WEB, es, "xy", dT),
                        skin_c=laminate_strength(STACK_WEB, es, "xc", dT),
                        qi_t=laminate_strength(STACK_QI, es, "xt", dT),
                        brg=brg)
    return rows


ALLOW = allowables()
A_FL, A_SOAK, A_CTD = ALLOW["ETW flight"], ALLOW["ETW soak"], ALLOW["CTD"]
# the governing (lowest over the envelope) design values the sizing below uses
SIG_C_CAP = min(r["cap_c"][2] for r in ALLOW.values() if r["T"] <= T_DESIGN_FLIGHT)
SIG_T_CAP = min(r["cap_t"][2] for r in ALLOW.values() if r["T"] <= T_DESIGN_FLIGHT)
TAU_WEB_LAM = min(r["web_s"][2] for r in ALLOW.values() if r["T"] <= T_DESIGN_FLIGHT)
SIG_C_SKIN = min(r["skin_c"][2] for r in ALLOW.values() if r["T"] <= T_DESIGN_FLIGHT)
SIG_BRG_FLIGHT = A_FL["brg"]
SIG_BRG_SOAK = A_SOAK["brg"]
SIG_QI_T_SOAK = A_SOAK["qi_t"][2]
FAMILY_F_SOAK = chamis_factor(T_DESIGN_HOT, CURE_FAMILY[1], True)
FAMILY_F_FLIGHT = chamis_factor(T_DESIGN_FLIGHT, CURE_FAMILY[1], True)


def thermal_index(stack, dT, envset):
    """Largest Tsai-Wu index over the plies of the residual state alone."""
    lm = lam_at(stack, envset)
    worst = 0.0
    for L, th, e, eT, sig in ply_response(lm, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), dT):
        F1 = 1 / L["Xt"] - 1 / L["Xc"]
        F2 = 1 / L["Yt"] - 1 / L["Yc"]
        F11, F22 = 1 / (L["Xt"] * L["Xc"]), 1 / (L["Yt"] * L["Yc"])
        F12 = -0.5 * math.sqrt(F11 * F22)
        fi = (F11 * sig[0] ** 2 + F22 * sig[1] ** 2 + sig[2] ** 2 / L["S12"] ** 2
              + 2 * F12 * sig[0] * sig[1] + F1 * sig[0] + F2 * sig[1])
        worst = max(worst, fi)
    return worst


def materials_report():
    say()
    say("=" * 88)
    say("2. LAMINAE, LAMINATES AND THE ALLOWABLES CHAIN")
    say("=" * 88)
    para(f"  fibre {FIBRE['name']} (E {FIBRE['E1']/PA_PER_GPA:.0f} GPa, {FIBRE['sigma']/1e6:,.0f} MPa, "
          f"{FIBRE['rho']:,.0f} kg/m^3, datasheet); resin {RESIN['name']} (E {RESIN['E']/PA_PER_GPA:.1f} GPa, TDS)"
         f"\n" f"  wet layup at Vf {VF_WET:.2f}, voids {VOID_WET:.0%} (ASSUMED, bagged); prepreg tube at Vf "
          f"{VF_PREPREG:.2f}")
    say(f"  {'lamina':34s}{'UD200':>11s}{'TW200':>11s}{'PP125':>11s}")
    for k, lab, sc, fmt in (("t", "cured ply thickness mm", 1e3, ".3f"), ("areal", "areal mass kg/m^2", 1, ".3f"),
                            ("rho", "density kg/m^3", 1, ",.0f"), ("E1", "E1 GPa", 1e-9, ".1f"),
                            ("E2", "E2 GPa", 1e-9, ".2f"), ("G12", "G12 GPa", 1e-9, ".2f"),
                            ("nu12", "nu12", 1, ".3f"), ("Xt", "Xt MPa (mean)", 1e-6, ",.0f"),
                            ("Xc", "Xc MPa (kink band)", 1e-6, ",.0f"), ("Yt", "Yt MPa", 1e-6, ",.0f"),
                            ("S12", "S12 MPa", 1e-6, ",.0f"), ("a1", "alpha1 1e-6/K", 1e6, ".2f"),
                            ("a2", "alpha2 1e-6/K", 1e6, ".2f")):
        say(f"  {lab:34s}" + "".join(f"{format(L[k] * sc, fmt):>11s}" for L in (UD, TW, PP)))
    para(f"  layer 2's ply: {sd.MIN_PLY_WET*1e3:.2f} mm at {sd.RHO_CFRP:,.0f} kg/m^3 = {AREAL_SD_PLY:.3f} "
          f"kg/m^2 — {AREAL_SD_PLY/UD['areal']:.2f}x a 200 g/m^2 ply at Vf {VF_WET:.2f}"
         f" " f"  (it implies {FAW_UD/AREAL_SD_PLY:.0%} fibre by mass at a thickness that implies Vf "
          f"{FAW_UD/(FIBRE['rho']*sd.MIN_PLY_WET):.2f}; the two do not describe one laminate — UPSTREAM FINDING)")
    say()
    say(f"  laminate moduli (RTD) against layer 2's constants:")
    rows = [("cap [0]n, E_x", E_UD_LAM, sd.E_UD, "sd.E_UD"),
            ("+/-45 twill, E_x FREE (sigma_y = 0)", E_WEB_FREE, sd.E_WEB, "sd.E_WEB"),
            ("+/-45 twill, E_x RESTRAINED (eps_y = 0)", E_WEB_RESTRAINED, sd.E_WEB, "sd.E_WEB"),
            ("+/-45 twill, G_xy", G_WEB_LAM, sd.G_WEB, "sd.G_WEB"),
            ("quasi-iso twill [0/45]s, E_x", C_QI["Ex"], None, ""),
            ("quasi-iso twill [0/45]s, G_xy", C_QI["Gxy"], None, "")]
    for lab, v, ref, nm in rows:
        tail = f"   {nm} {ref/PA_PER_GPA:5.1f}  ratio {v/ref:5.2f}" if ref else ""
        say(f"    {lab:44s}{v/PA_PER_GPA:7.1f} GPa{tail}")
    para(f"  the +/-45 skin's spanwise modulus is BOUNDED: {E_WEB_FREE/PA_PER_GPA:.1f} GPa free, "
          f"{E_WEB_RESTRAINED/PA_PER_GPA:.1f} GPa restrained"
         f" " f"  (nu_xy {C_WEB['nuxy']:.2f}: a +/-45 laminate stiffens {E_WEB_RESTRAINED/E_WEB_FREE:.1f}x when "
          f"the ribs and caps stop it necking)."
         f" " f"  Layer 2's single E_WEB {sd.E_WEB/PA_PER_GPA:.0f} GPa lies inside the band; its G_WEB {sd.G_WEB/PA_PER_GPA:.0f} "
          f"GPa is {sd.G_WEB/G_WEB_LAM:.2f}x the"
         f" " f"  laminate's — every GJ built on it (layer 2's divergence, `flutter`'s torsion modes) is "
          f"conservative by that.")
    say()
    para(f"  THE KNOCKDOWN CHAIN — mean -> B-basis (n {N_COUPON_B}, k_B {K_B:.3f}, CV {CV_FIBRE:.0%} fibre / "
          f"{CV_MATRIX:.0%} matrix)"
         f" " f"  -> voids ({VOID_WET:.0%} vs {VOID_REF:.0%} reference: fibre x{void_factor(True):.3f}, matrix "
          f"x{void_factor(False):.3f}) -> environment (Chamis, dry Tg {TG_DRY_DESIGN:.0f} C,"
         f" " f"  wet Tg {tg_wet(TG_DRY_DESIGN):.1f} C). Cold rows carry the residual of cooling from "
          f"{T_STRESS_FREE:.0f} C to {T_AMB_COLD:.0f} C (dT {DT_COLD:.0f} K).")
    say(f"  {'environment':12s}{'T C':>7s}{'matrix':>8s}{'cap t':>8s}{'cap c':>8s}{'web tau':>9s}"
          f"{'skin c':>8s}{'QI t':>7s}{'bearing':>9s}   MPa, first ply")
    r0 = dict(cap_t=laminate_strength(STACK_CAP, MEAN_RTD, "xt"), cap_c=laminate_strength(STACK_CAP, MEAN_RTD, "xc"),
              web_s=laminate_strength(STACK_WEB, MEAN_RTD, "xy"), skin_c=laminate_strength(STACK_WEB, MEAN_RTD, "xc"),
              qi_t=laminate_strength(STACK_QI, MEAN_RTD, "xt"))
    say(f"  {'RTD mean':12s}{T_REF_C:7.1f}{1.0:8.2f}{r0['cap_t'][2]/1e6:8.0f}{r0['cap_c'][2]/1e6:8.0f}"
          f"{r0['web_s'][2]/1e6:9.0f}{r0['skin_c'][2]/1e6:8.0f}{r0['qi_t'][2]/1e6:7.0f}{BRG_MEAN_RTD/1e6:9.0f}")
    for nm, T, wet in ENVS:
        r = ALLOW[nm]
        say(f"  {nm:12s}{T:7.1f}{r['F']:8.2f}{r['cap_t'][2]/1e6:8.0f}{r['cap_c'][2]/1e6:8.0f}"
              f"{r['web_s'][2]/1e6:9.0f}{r['skin_c'][2]/1e6:8.0f}{r['qi_t'][2]/1e6:7.0f}{r['brg']/1e6:9.0f}")
    gov = {k: A_FL[k][3] for k in ("cap_t", "cap_c", "web_s", "skin_c")}
    para(f"  governing criterion (ETW flight): cap tension {gov['cap_t']}, cap compression {gov['cap_c']}, "
          f"web shear {gov['web_s']},"
         f" " f"  skin compression {gov['skin_c']} (Tsai-Wu's interaction bites where two stresses act together)")
    say()
    say(f"  DESIGN ALLOWABLES (the lowest over RTD / CTD / ETW flight) against layer 2's:")
    for lab, v, ref, nm in (("UD cap compression", SIG_C_CAP, sd.SIG_C_UD, "SIG_C_UD"),
                            ("UD cap tension", SIG_T_CAP, sd.SIG_T_UD, "SIG_T_UD"),
                            ("+/-45 web shear (first ply)", TAU_WEB_LAM, sd.TAU_WEB, "TAU_WEB"),
                            ("bearing, ETW flight", SIG_BRG_FLIGHT, sd.SIG_BRG_WET, "SIG_BRG_WET"),
                            ("bearing, ETW soak (rail loads)", SIG_BRG_SOAK, sd.SIG_BRG_WET, "SIG_BRG_WET")):
        say(f"    {lab:34s}{v/1e6:7.0f} MPa   sd.{nm:12s}{ref/1e6:6.0f}   ratio {v/ref:5.2f}")
    para(f"  layer 2's TAU_WEB is a MATRIX shear figure (it is the lamina S12 class); a +/-45 web carries"
         f" " f"  shear in its fibres, and its first-ply strength is {TAU_WEB_LAM/sd.TAU_WEB:.1f}x that — the web "
          f"is buckling- and gauge-sized, not"
         f" " f"  strength-sized, which layer 2 already found. The family's resin (dry Tg {CURE_FAMILY[1]:.0f} C) "
          f"keeps a matrix retention"
         f" " f"  of {FAMILY_F_FLIGHT:.2f} at the flight ETW and {FAMILY_F_SOAK:.2f} at the soak: on the rail in "
          f"the Sahel it has no matrix left to"
         f" " f"  design with. That is the whole of R-LAM-5.")
    ti_ud = thermal_index(STACK_WEB_UD, DT_COLD, ENV_SETS["CTD"])
    ti_tw = thermal_index(STACK_WEB, DT_COLD, ENV_SETS["CTD"])
    say(f"  cold residuals at {T_AMB_COLD:.0f} C (dT {DT_COLD:.0f} K from stress-free): Tsai-Wu index of "
          f"the residual alone")
    para(f"    +/-45 from UD {ti_ud:.2f}   +/-45 from twill {ti_tw:.2f}  (a twill ply is modelled as one "
          f"balanced ply: its"
         f" " f"    intra-ply residual is not resolved; R-LAM-9 thermal-cycles it and counts microcracks)")
    return ti_ud


# ───────────────────────────────── 5. section geometry, cores, panel buckling
# The SD7062 ordinates are not in layer 1; the NACA 4-digit thickness form at
# layer 1's t/c stands in for it (max thickness at 30 % against the SD7062's
# 28 %) for areas, arc lengths and the web heights relative to layer 2's
# spar depth, which stays layer 2's.
NACA_A = (0.2969, -0.1260, -0.3516, 0.2843, -0.1015)   # NACA 4-digit thickness polynomial


def yt(x, tc=pd.TC_WING):
    """Half-thickness per unit chord of the NACA 4-digit form."""
    x = min(max(x, 0.0), 1.0)
    a0, a1, a2, a3, a4 = NACA_A
    return 5.0 * tc * (a0 * math.sqrt(x) + a1 * x + a2 * x * x + a3 * x ** 3 + a4 * x ** 4)


def arc_upper(x0, x1, tc=pd.TC_WING, n=400):
    """Arc length (per unit chord) of one surface from x0 to x1, on a grid
    clustered at the leading edge."""
    L = 0.0
    s0, s1 = math.sqrt(x0), math.sqrt(x1)
    px, py = x0, yt(x0, tc)
    for i in range(1, n + 1):
        x = (s0 + (s1 - s0) * i / n) ** 2
        y = yt(x, tc)
        L += math.hypot(x - px, y - py)
        px, py = x, y
    return L


def section_area_factor(tc=pd.TC_WING, n=2000):
    """Section area / (c^2 t/c): 2 int yt dx / tc."""
    return sum(2 * yt((i + 0.5) / n, tc) / n for i in range(n)) / tc


AREA_FACTOR = section_area_factor()
X_FRONT_WEB, X_REAR_WEB = 0.15, 0.55      # the cell `flutter` built its modes on (layer 2's box)
X_CAP = pd.XC_MAX_T                        # the caps sit where layer 2 gave them their depth
X_HINGE = 1.0 - pd.FRAC_AILERON_C
X_AC = pd.X_AC_WING
X_EA = 0.5 * (X_FRONT_WEB + X_REAR_WEB)    # centroid of a uniform-wall cell
DEPTH_FRONT = yt(X_FRONT_WEB) / yt(X_CAP)  # web heights relative to layer 2's depth at the caps
DEPTH_REAR = yt(X_REAR_WEB) / yt(X_CAP)
ARC_NOSE = arc_upper(0.0, X_FRONT_WEB)
ARC_BOX = arc_upper(X_FRONT_WEB, X_REAR_WEB)
ARC_AFT_FULL = arc_upper(X_REAR_WEB, 1.0)
ARC_AFT_AIL = arc_upper(X_REAR_WEB, X_HINGE)
ARC_AIL = arc_upper(X_HINGE, 1.0)
CELL_AREA_FACTOR = sum(2 * yt(X_FRONT_WEB + (X_REAR_WEB - X_FRONT_WEB) * (i + 0.5) / 400) / 400
                       for i in range(400)) * (X_REAR_WEB - X_FRONT_WEB) / (2 * yt(X_CAP))
#                          cell area / (depth at the caps x chord): the cell follows the contour

# the foam core: a PMI, because section 1 put the soaked skin above a PVC's rating
CORE = dict(name="PMI foam, 51 kg/m^3 class (Rohacell 51 WF)", rho=52.0, E=75e6, G=24e6,
            tau=0.8e6)            # datasheet class figures, RTD — CITED class; hot retention in R-LAM-7
CORE_RESIN = 0.10         # kg/m^2 of resin taken into the cut cells, per bonded face — ASSUMED
WRINKLE_K = 0.5           # face wrinkling coefficient, 0.5 (E_f E_c G_c)^(1/3) — HexWeb design guide
CORE_OPTIONS = [0.0, 1.0e-3, 2.0e-3, 3.0e-3, 4.0e-3, 5.0e-3, 6.0e-3]   # m; 0 = monolithic
FACE_OPTIONS = [1, 2, 3]  # twill plies per face (each at 45: a +/-45 face)
MONO_OPTIONS = [2, 3, 4, 5, 6, 8, 10]    # plies of a monolithic panel
MIN_MONO_PLIES = 2        # a monolithic skin below 2 plies is not handleable — ASSUMED
PAINT_KG_M2 = 0.08        # kg/m^2 primer + light paint — ASSUMED
CORE_LAMINA = dict(name="core", E1=CORE["E"], E2=CORE["E"], G12=CORE["G"], nu12=0.3,
                   a1=0.0, a2=0.0, Xt=1e12, Xc=1e12, Yt=1e12, Yc=1e12, S12=1e12,
                   t=0.0, rho=CORE["rho"], areal=0.0, vf=0.0, void=0.0)


def panel_stack(cand, lamina=TW):
    """cand = (plies per face, core m): a sandwich with the plies at 45 on
    each face, or a monolithic [45]n when the core is zero."""
    n, tc = cand
    if tc <= 0.0:
        return ply_stack(lamina, [45] * n)
    face = ply_stack(lamina, [45] * n)
    return face + [(CORE_LAMINA, 0.0, tc)] + face


def panel_areal(cand):
    n, tc = cand
    if tc <= 0.0:
        return n * TW["areal"]
    return 2 * n * TW["areal"] + tc * CORE["rho"] + 2 * CORE_RESIN


def candidates():
    out = [(n, 0.0) for n in MONO_OPTIONS]
    out += [(n, tc) for n in FACE_OPTIONS for tc in CORE_OPTIONS if tc > 0.0]
    return sorted(out, key=panel_areal)


def panel_props(cand, envset):
    """ABD at the environment, face thickness, the sandwich shear stiffness
    and the face wrinkling stress."""
    st = panel_stack(cand)
    lm = laminate([(envset.get(L["name"], L), a, t) for L, a, t in st])
    n, tc = cand
    tf = n * TW["t"]
    t_faces = tf if tc <= 0.0 else 2 * tf
    if tc > 0.0:
        d = tc + tf
        S_shear = CORE["G"] * min(envset[TW["name"]]["chamis"], 1.0) * d * d / tc
        face = laminate([(envset[TW["name"]], a, t) for _, a, t in ply_stack(TW, [45] * n)])
        Ef = lam_constants(face)["Ex"]
        Gc = CORE["G"] * min(envset[TW["name"]]["chamis"], 1.0)
        Ec = CORE["E"] * min(envset[TW["name"]]["chamis"], 1.0)
        s_wr = WRINKLE_K * (Ef * Ec * Gc) ** (1.0 / 3.0)
    else:
        S_shear, s_wr = float("inf"), float("inf")
    c = lam_constants(lm)
    return dict(lm=lm, D=lm["D"], t_faces=t_faces, S=S_shear, s_wr=s_wr,
                E_free=c["Ex"], E_restr=c["Ex_restrained"], G=c["Gxy"])


def nx_cr(D, a, b, S_shear=float("inf")):
    """Orthotropic SS plate in compression along a (Whitney), with the
    sandwich transverse-shear reduction N = Nb / (1 + Nb / S)."""
    best = float("inf")
    for m in range(1, 40):
        r = m * b / a
        N = math.pi ** 2 / b ** 2 * (D[0][0] * r * r + 2 * (D[0][1] + 2 * D[2][2]) + D[1][1] / (r * r))
        best = min(best, N)
    return best / (1.0 + best / S_shear) if math.isfinite(S_shear) else best


def nxy_cr(D, a, b, S_shear=float("inf")):
    """Seydel, long SS orthotropic plate in shear on its short side bs:
    theta = sqrt(D11 D22)/(D12 + 2 D66); theta >= 1: 4 (D11 D22^3)^(1/4)
    (8.125 + 5.045/theta)/bs^2; theta <= 1: 4 sqrt(D22 (D12+2D66))
    (11.71 + 1.46 theta^2)/bs^2. D22 is the stiffness across the short side."""
    bs = min(a, b)
    Dl, Ds = (D[0][0], D[1][1]) if a >= b else (D[1][1], D[0][0])
    H = D[0][1] + 2 * D[2][2]
    th = math.sqrt(Dl * Ds) / H
    if th >= 1.0:
        N = 4 * (Dl * Ds ** 3) ** 0.25 * (8.125 + 5.045 / th) / bs ** 2
    else:
        N = 4 * math.sqrt(Ds * H) * (11.71 + 1.46 * th * th) / bs ** 2
    return N / (1.0 + N / S_shear) if math.isfinite(S_shear) else N


def buckling_rf(Nx, Nxy, a, b, P, sig_face_allow):
    """Reserve factor on (Nx, Nxy) together: Rc + Rs^2 = 1 (Bruhn C5.8),
    capped by face strength and face wrinkling. Nx > 0 is compression."""
    Ncr = nx_cr(P["D"], a, b, P["S"])
    Scr = nxy_cr(P["D"], a, b, P["S"])
    rc, rs = max(Nx, 0.0) / Ncr, abs(Nxy) / Scr
    if rs < 1e-12:
        lam_b = 1.0 / rc if rc > 1e-12 else float("inf")
    elif rc < 1e-12:
        lam_b = 1.0 / rs
    else:
        lam_b = (-rc + math.sqrt(rc * rc + 4 * rs * rs)) / (2 * rs * rs)
    sf = max(Nx, 0.0) / P["t_faces"]
    lam_s = min(sig_face_allow, P["s_wr"]) / sf if sf > 1e-9 else float("inf")
    return min(lam_b, lam_s), Ncr, Scr


def plate_d_isotropic_check(E, nu, t):
    """D of an isotropic plate — used by selfcheck to reduce Seydel to 5.35."""
    return E * t ** 3 / (12 * (1 - nu * nu))


# ── curved shells: the pod bay between two frames (R-LAM-16 tests this method)
# NASA SP-8007 (1968, rev. 1965/1968), "Buckling of thin-walled circular cylinders":
#   classical load of an orthotropic (B = 0) cylinder in axial compression, its
#   eq. for layered/orthotropic walls (Donnell, SS ends), minimised over m axial
#   half-waves and n circumferential full waves;
#   knockdown gamma = 1 - 0.901 (1 - e^-phi), phi = (1/29.8) sqrt(R / (D11 D22 /
#   E11 E22)^(1/4)) — the orthotropic form of the isotropic 1/16 sqrt(R/t);
#   sandwich walls: V = gamma Ncl / (2 S), N = gamma Ncl (1 - V/2) for V < 1,
#   N = S (shear crimping) for V >= 1.
# The same Donnell energy on an SS curved panel of arc b (n half-waves across b)
# is the Batdorf curved-panel form (NACA TR 874, Z = b^2 sqrt(1-nu^2)/(R t)) and
# is identical to nx_cr() as R -> infinity: selfcheck proves both limits.
SP8007_KD_AX = 0.901        # axial-compression knockdown coefficient — CITED, SP-8007 (axial compression)
SP8007_KD_BEND = 0.731      # the bending knockdown coefficient — CITED, SP-8007 (bending); printed, NOT credited
SP8007_PHI_ORTHO = 29.8     # orthotropic phi denominator — CITED, SP-8007 (orthotropic walls)
SP8007_PHI_ISO = 16.0       # isotropic phi denominator, sqrt(R/t)/16 — CITED, SP-8007 (isotropic walls)
N_WAVES_CYL = 60            # circumferential full waves searched (a 265 mm pod buckles at n << 60)
M_WAVES_CYL = 30            # axial half-waves searched between frames


def donnell_nx(A, D, R, kx, ky):
    """Classical axial load (N/m) of a symmetric (B = 0) orthotropic shallow
    shell of radius R in the mode w = sin(kx x) sin(ky y): Donnell's three
    equations, the in-plane displacements condensed out (SP-8007 orthotropic
    form). R = inf gives the flat-plate value exactly."""
    A11, A12, A22, A66 = A[0][0], A[0][1], A[1][1], A[2][2]
    D11, D12, D22, D66 = D[0][0], D[0][1], D[1][1], D[2][2]
    inv_r = 0.0 if not math.isfinite(R) else 1.0 / R
    c11 = A11 * kx * kx + A66 * ky * ky
    c22 = A22 * ky * ky + A66 * kx * kx
    c12 = (A12 + A66) * kx * ky
    c13 = A12 * kx * inv_r
    c23 = A22 * ky * inv_r
    c33 = (D11 * kx ** 4 + 2 * (D12 + 2 * D66) * kx * kx * ky * ky + D22 * ky ** 4
           + A22 * inv_r * inv_r)
    det = c11 * c22 - c12 * c12
    extra = 0.0 if det <= 0.0 else (2 * c12 * c23 * c13 - c13 * c13 * c22 - c23 * c23 * c11) / det
    return (c33 + extra) / (kx * kx)


def nx_cl_cylinder(A, D, R, L_bay):
    """Classical (unknocked) axial buckling load, N/m, of the whole cylinder
    bay of length L_bay between two SS ring frames: min over m, n (n = 0 is
    the axisymmetric mode)."""
    best = float("inf")
    for m in range(1, M_WAVES_CYL + 1):
        kx = m * math.pi / L_bay
        for n in range(0, N_WAVES_CYL + 1):
            best = min(best, donnell_nx(A, D, R, kx, n / R))
    return best


def nx_cl_curved_panel(A, D, R, a, b):
    """Classical axial load, N/m, of an SS curved panel a long (axially) and
    b of arc wide: the Batdorf panel. nx_cr(D, a, b) when R = inf."""
    best = float("inf")
    for m in range(1, 40):
        for n in range(1, 40):
            best = min(best, donnell_nx(A, D, R, m * math.pi / a, n * math.pi / b))
    return best


def sp8007_gamma_ortho(A, D, R, coeff=SP8007_KD_AX):
    """SP-8007 knockdown for an orthotropic/sandwich wall; returns (gamma, phi,
    the equivalent thickness sqrt(12) (D11 D22 / E11 E22)^(1/4))."""
    a = mat_inv(A)
    E11, E22 = 1.0 / a[0][0], 1.0 / a[1][1]
    r4 = (D[0][0] * D[1][1] / (E11 * E22)) ** 0.25
    phi = math.sqrt(R / r4) / SP8007_PHI_ORTHO
    return 1.0 - coeff * (1.0 - math.exp(-phi)), phi, math.sqrt(12.0) * r4


def sandwich_cylinder(n_knocked, S_shear):
    """SP-8007 sandwich reduction on the knocked-down load: (N, V)."""
    if not math.isfinite(S_shear):
        return n_knocked, 0.0
    V = n_knocked / (2.0 * S_shear)
    return (n_knocked * (1.0 - V / 2.0) if V < 1.0 else S_shear), V


def batdorf_z(L_bay, R, t_eq, nu):
    """Batdorf's curvature parameter Z = L^2 sqrt(1 - nu^2) / (R t)."""
    return L_bay * L_bay * math.sqrt(max(1.0 - nu * nu, 0.0)) / (R * t_eq)


def curved_bay(P, R, L_bay):
    """The pod bay between frames as a shell: classical cylinder, SP-8007
    knockdown, sandwich shear reduction. Returns a dict with Ncl, gamma, phi,
    t_eq, Z, V, Ncr (the design allowable, N/m) and the bending gamma."""
    lm = P["lm"]
    A, D = lm["A"], P["D"]
    Ncl = nx_cl_cylinder(A, D, R, L_bay)
    g, phi, t_eq = sp8007_gamma_ortho(A, D, R)
    g_b = sp8007_gamma_ortho(A, D, R, SP8007_KD_BEND)[0]
    Ncr, V = sandwich_cylinder(g * Ncl, P["S"])
    nu = -mat_inv(A)[0][1] / mat_inv(A)[0][0]
    return dict(Ncl=Ncl, gamma=g, gamma_bend=g_b, phi=phi, t_eq=t_eq, V=V, Ncr=Ncr,
                Z=batdorf_z(L_bay, R, t_eq, nu), R_t=R / t_eq)


def curved_rf(Nx, Nxy, bay, a_shear, b_shear, P, sig_face_allow):
    """Reserve factor of the curved bay on (Nx, Nxy): Rc + Rs^2 = 1 (Bruhn
    C9, curved panels) with Rc on the SP-8007 bay allowable and Rs on the
    flat Seydel shear allowable (shear curvature NOT credited), capped by
    face strength and wrinkling exactly as buckling_rf is."""
    Scr = nxy_cr(P["D"], a_shear, b_shear, P["S"])
    rc, rs = max(Nx, 0.0) / bay["Ncr"], abs(Nxy) / Scr
    if rs < 1e-12:
        lam_b = 1.0 / rc if rc > 1e-12 else float("inf")
    elif rc < 1e-12:
        lam_b = 1.0 / rs
    else:
        lam_b = (-rc + math.sqrt(rc * rc + 4 * rs * rs)) / (2 * rs * rs)
    sf = max(Nx, 0.0) / P["t_faces"]
    lam_s = min(sig_face_allow, P["s_wr"]) / sf if sf > 1e-9 else float("inf")
    lam_str = sig_face_allow / sf if sf > 1e-9 else float("inf")
    lam_wr = P["s_wr"] / sf if sf > 1e-9 else float("inf")
    return dict(rf=min(lam_b, lam_s), rf_buck=lam_b, rf_str=lam_str, rf_wr=lam_wr, Scr=Scr)


# ───────────────────────────────────────────── 6. the wing: loads and caps
YS, W_ULT, SH_ULT, MO_ULT = sd.spanwise_loads(N_LIMIT_POS * SF_ULT)
SPAR = sd.spar_size(MO_ULT[0], SH_ULT[0])
H_ROOT = SPAR["h"]
CAP_WIDTH = sd.CAP_WIDTH
A_STIFF_LAM = SPAR["A_stiff"] * sd.E_UD / E_UD_LAM     # the same tip deflection on this laminate's E
A_STR_LAM = MO_ULT[0] / (SIG_C_CAP * H_ROOT)
A_CAP_REQ = max(A_STIFF_LAM, A_STR_LAM, SPAR["A_crip"])
CAP_DRIVER = ("stiffness" if A_CAP_REQ == A_STIFF_LAM else
              "strength" if A_CAP_REQ == A_STR_LAM else "crippling")
N_CAP_MIN = 2             # plies of UD carried to the tip — ASSUMED (handling, tip rib bond)
T_EA_OFFSET = X_EA - X_AC                  # lift at the ac, ahead of the EA: nose-up per unit lift


def depth(y):
    """Layer 2's spar depth at station y (0.86 t_max c, its convention)."""
    return H_ROOT * sd.chord_planform(y) / C_ROOT


def cap_plies(y):
    M = _interp(YS, MO_ULT, y)
    A = A_CAP_REQ * max(sd.CAP_TAPER_FLOOR, M / MO_ULT[0])
    return max(N_CAP_MIN, math.ceil(A / (CAP_WIDTH * T_UD) - 1e-9))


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


def ply_drops():
    """[(y_start, plies)] — where each cap ply ends, from the root out."""
    out, prev = [], None
    for y in YS:
        n = cap_plies(y)
        if n != prev:
            out.append((y, n))
            prev = n
    return out


def torque_ult(n_factor):
    """Ultimate torque about the EA along the semi-span at V_D (EAS, sea
    level): the lift at the ac ahead of the EA (nose-up) and the section
    Cm0 (nose-down). Returns the list T(y), nose-up positive."""
    ys, w_air, _, _ = sd.spanwise_loads(n_factor, inertia_relief=False, point_masses=[])
    q = 0.5 * RHO_SL * V_D ** 2
    dy = ys[1] - ys[0]
    t_run = [SF_ULT * (w * T_EA_OFFSET * sd.chord_planform(y) + q * sd.chord_planform(y) ** 2 * pd.CM0_AIRFOIL)
             for y, w in zip(ys, w_air)]
    T, acc = [0.0] * len(ys), 0.0
    for i in range(len(ys) - 1, -1, -1):
        acc += t_run[i] * dy
        T[i] = acc
    return ys, T


TORQUE_CASES = [("+n limit at V_D", N_LIMIT_POS), ("1 g at V_D", 1.0), ("-n limit at V_D", N_LIMIT_NEG)]
_TQ = {nm: torque_ult(n) for nm, n in TORQUE_CASES}
T_ULT = [max(abs(_TQ[nm][1][i]) for nm, _ in TORQUE_CASES) for i in range(len(YS))]
T_ROOT_CASE = max(TORQUE_CASES, key=lambda c: abs(_TQ[c[0]][1][0]))[0]


def cell_area(y):
    return CELL_AREA_FACTOR * depth(y) * sd.chord_planform(y)


def q_torsion(y):
    return _interp(YS, T_ULT, y) / (2 * cell_area(y))


def skin_strain(y, t_faces, E_skin):
    """Box-skin strain at ultimate: M (h/2) / EI with the caps and both
    box faces (restrained modulus — the bound that loads the skin most)."""
    h = depth(y)
    c = sd.chord_planform(y)
    w = (X_REAR_WEB - X_FRONT_WEB) * c
    A_cap = cap_plies(y) * CAP_WIDTH * T_UD
    EI = (E_UD_LAM * 2 * A_cap + E_skin * 2 * w * t_faces) * (h / 2) ** 2
    return _interp(YS, MO_ULT, y) * (h / 2) / EI


# ───────────────────────────────────── 7. the wing: skins, ribs, webs by zone
Y_AIL = (1 - pd.FRAC_AILERON_B) * B / 2
ZONES = [("root", 0.0, pd.Y_MAST_GIMBAL * 0.5), ("inner", pd.Y_MAST_GIMBAL * 0.5, Y_AIL * 0.5 + 0.5 * pd.Y_MAST_GIMBAL),
         ("mid", Y_AIL * 0.5 + 0.5 * pd.Y_MAST_GIMBAL, Y_AIL), ("aileron", Y_AIL, B / 2)]
RIB_PITCHES = [0.100 + 0.025 * i for i in range(21)]     # 100 .. 600 mm search grid
RIB_FACE_PLIES = 1        # rib: one twill ply per face — ASSUMED (a shear-web rib in a sandwich shell)
RIB_CORE_T = 3.0e-3       # m — ASSUMED
RIB_FLANGE_W = 0.015      # m bond flange, one ply — ASSUMED
ENV_WING = ENV_SETS["ETW flight"]


def rib_mass(c):
    area = AREA_FACTOR * pd.TC_WING * c * c
    perim = 2 * arc_upper(0.0, 1.0) * c
    return (area * (2 * RIB_FACE_PLIES * TW["areal"] + RIB_CORE_T * CORE["rho"] + 2 * CORE_RESIN)
            + perim * RIB_FLANGE_W * TW["areal"])


_PROPS_CACHE = {}


def props(cand, env="ETW flight"):
    key = (cand, env)
    if key not in _PROPS_CACHE:
        _PROPS_CACHE[key] = panel_props(cand, ENV_SETS[env])
    return _PROPS_CACHE[key]


def size_box_skin(y, a):
    """Lightest box-skin candidate with RF >= 1 at ultimate at station y,
    rib pitch a. Returns (cand, RF, Nx, Nxy, eps) or None."""
    c = sd.chord_planform(y)
    b = (X_REAR_WEB - X_FRONT_WEB) * c
    for cand in candidates():
        if cand[1] <= 0.0 and cand[0] < MIN_MONO_PLIES:
            continue
        P = props(cand)
        eps = skin_strain(y, P["t_faces"], P["E_restr"])
        Nx = P["E_restr"] * P["t_faces"] * eps
        Nxy = q_torsion(y)
        rf = buckling_rf(Nx, Nxy, a, b, P, SIG_C_SKIN)[0]
        if rf >= 1.0:
            return cand, rf, Nx, Nxy, eps
    return None


def size_open_skin(y, a, arc_w, eps_scale):
    """Lightest non-box panel (nose, aft) at the box strain scaled to its
    depth, no shear credited (open section outside the cell)."""
    c = sd.chord_planform(y)
    b = arc_w * c
    box = size_box_skin(y, a)
    eps = box[4] * eps_scale if box else 0.0
    for cand in candidates():
        if cand[1] <= 0.0 and cand[0] < MIN_MONO_PLIES:
            continue
        P = props(cand)
        Nx = P["E_restr"] * P["t_faces"] * eps
        rf = buckling_rf(Nx, 0.0, a, b, P, SIG_C_SKIN)[0]
        if rf >= 1.0:
            return cand, rf
    return None


NOSE_STRAIN = yt(X_FRONT_WEB * 0.5) / yt(X_CAP)       # panel-centre depth over the cap depth
AFT_STRAIN = yt(0.5 * (X_REAR_WEB + X_HINGE)) / yt(X_CAP)


def web_plies(V, h, a, t_q=0.0):
    """Monolithic +/-45 twill web: plies for shear strength and Seydel
    buckling (panel h x a between ribs/stiffeners), floor sd.MIN_WEB_PLIES."""
    for n in range(sd.MIN_WEB_PLIES, 40):
        cand = (n, 0.0)
        P = props(cand)
        t = n * TW["t"]
        q = abs(V) / h + abs(t_q)
        if q / t > TAU_WEB_LAM:
            continue
        if q > nxy_cr(P["D"], a, h):
            continue
        return n
    return 40


def zone_design(zone):
    """Search the rib pitch for the lightest skin + rib system over the zone,
    governed at its inboard station. Returns a dict."""
    nm, y0, y1 = zone
    yg = y0
    c = sd.chord_planform(yg)
    in_ail = y0 >= Y_AIL - 1e-9
    arc_aft = ARC_AFT_AIL if in_ail else ARC_AFT_FULL
    best = None
    for a in RIB_PITCHES:
        bx = size_box_skin(yg, a)
        if bx is None:
            continue
        nose = size_open_skin(yg, a, ARC_NOSE, NOSE_STRAIN)
        aft = size_open_skin(yg, a, arc_aft - ARC_NOSE * 0.0, AFT_STRAIN)
        if nose is None or aft is None:
            continue
        m_len = 2 * c * (panel_areal(bx[0]) * ARC_BOX + panel_areal(nose[0]) * ARC_NOSE
                         + panel_areal(aft[0]) * arc_aft) + rib_mass(c) / a
        if best is None or m_len < best["m_len"] - 1e-12:
            best = dict(name=nm, y0=y0, y1=y1, a=a, box=bx, nose=nose, aft=aft, m_len=m_len,
                        in_ail=in_ail, arc_aft=arc_aft)
    return best


WING_ZONES = [zone_design(z) for z in ZONES]
RIB_PITCH_CAP = RIB_PITCHES[-1]


def mono_rib_pitch(n_plies, y=0.0):
    """The rib pitch a monolithic [45]n box skin would need at station y
    (fine search, 5 mm steps down to 20 mm); None if even that fails."""
    c = sd.chord_planform(y)
    b = (X_REAR_WEB - X_FRONT_WEB) * c
    P = props((n_plies, 0.0))
    eps = skin_strain(y, P["t_faces"], P["E_restr"])
    Nx, Nxy = P["E_restr"] * P["t_faces"] * eps, q_torsion(y)
    best = None
    for i in range(4, 121):
        a = 0.005 * i
        if buckling_rf(Nx, Nxy, a, b, P, SIG_C_SKIN)[0] >= 1.0:
            best = a
    return best


MONO_PITCH_ROWS = [(n, mono_rib_pitch(n)) for n in MONO_OPTIONS]


# ─────────────────────────────── 8. the wing: members, hardpoints, mass, regions
AIL_CORE_T = 2.0e-3       # m, aileron sandwich core — ASSUMED (the handling minimum on a moving surface)
AIL_FACE_PLIES = 1
AIL_SPAR_PLIES = 2        # hinge-line web — ASSUMED
AIL_HINGE_KG_M = 0.030    # kg per metre of hinge line: tape/pin hinge + horn share — ASSUMED
ADH_T = 0.20e-3           # m bond-line thickness — ASSUMED
ADH_RHO = 1300.0          # kg/m^3 toughened paste — class figure
ADH_FILLET = 1.5          # fillet and squeeze-out on the nominal bond-line mass — ASSUMED
BOND_FLANGE_W = 0.015     # m, web/rib flange bond width (the same as RIB_FLANGE_W by design)
LE_TE_JOINT_W = 0.020     # m, upper/lower shell overlap at LE and TE — ASSUMED
E_OVER_D = 3.0            # edge distance / diameter at bolted fittings — practice (MIL-HDBK-17 3.0 min)
P_OVER_D = 4.0            # bolt pitch / diameter — practice
OHT_RATIO = 0.55          # open-hole / unnotched tension, quasi-iso carbon at W/D ~ 4-6 — ASSUMED class
RAMP = 20.0               # ply-drop ramp length / thickness step at a pad-up — practice (20:1)
HP_BOLTS, HP_D = 4, 0.005 # mast-gimbal pylon: 4 x M5 inserts — ASSUMED
HP_SPACING = 0.060        # m square pattern — ASSUMED
ADH_AREAL = ADH_T * ADH_RHO * ADH_FILLET


def zone_of(y):
    for z in WING_ZONES:
        if z["y0"] - 1e-12 <= y <= z["y1"] + 1e-12:
            return z
    return WING_ZONES[-1]


def trapz(xs, fs):
    return sum(0.5 * (fs[i] + fs[i + 1]) * (xs[i + 1] - xs[i]) for i in range(len(xs) - 1))


def wing_web_schedule():
    """[(y, front plies, rear plies)] at the sd stations."""
    out = []
    for y, V in zip(YS, SH_ULT):
        a = zone_of(y)["a"]
        qT = q_torsion(y)
        nf = web_plies(V, depth(y) * DEPTH_FRONT, a, qT)
        nr = web_plies(0.0, depth(y) * DEPTH_REAR, a, qT)
        out.append((y, nf, nr))
    return out


WEB_SCHED = wing_web_schedule()


ROOT_BRG_ENVS = [("ETW flight", "SIG_BRG_FLIGHT"), ("ETW soak", "SIG_BRG_SOAK")]


def root_fitting():
    """Layer 2's root joint (N x M8 double shear, cap load M/h) on the
    laminate: bearing with the composite attachment factor, shear-out, net
    tension; the lug (pad) thickness that closes it. The bearing allowable is
    the LOWER of the flight and soak ETW values: the root pad is inside the
    carry-through, a 4-8 mm pad has a thermal time constant of minutes, and
    the aircraft is launched soaked into a climb-out whose gust field is the
    design case — the first limit gust can arrive before the pad has cooled.
    That is also the value layer 2 now checks against (sd.SIG_BRG_WET)."""
    P = MO_ULT[0] / H_ROOT
    N, D = sd.N_ROOT_BOLT, sd.D_ROOT_BOLT
    t0 = sd.T_FITTING
    sig_allow = min(SIG_BRG_FLIGHT, SIG_BRG_SOAK)
    env = "ETW soak" if SIG_BRG_SOAK <= SIG_BRG_FLIGHT else "ETW flight"
    brg0 = P / (N * D * t0)
    rf0 = sig_allow / brg0
    rf0_flight = SIG_BRG_FLIGHT / brg0
    t_req = sd.SF_COMPOSITE_ATT * P / (N * D * sig_allow)
    t_req_flight = sd.SF_COMPOSITE_ATT * P / (N * D * SIG_BRG_FLIGHT)
    n_unit = len(STACK_QI)
    n_pl = max(n_unit, math.ceil(t_req / T_TW / n_unit - 1e-9) * n_unit)
    t = n_pl * T_TW
    tau_qi = laminate_strength(STACK_QI, ENV_SETS[env], "xy")[2]
    e = E_OVER_D * D
    shear_out = (P / N) / (2 * e * t)
    n_across = 2
    n_along = math.ceil(N / n_across)
    W = (n_across - 1) * P_OVER_D * D + 2 * e
    L = (n_along - 1) * P_OVER_D * D + 2 * e + RAMP * t
    net = P / ((W - n_across * D) * t)
    sig_net_allow = ALLOW[env]["qi_t"][2] * OHT_RATIO
    m_pad = W * L * t * TW["rho"]
    brg = P / (N * D * t)
    return dict(P=P, t0=t0, brg0=brg0, rf0=rf0, rf0_flight=rf0_flight, t_req=t_req,
                t_req_flight=t_req_flight, n_pl=n_pl, t=t, env=env, sig_allow=sig_allow,
                brg=brg, rf=sig_allow / brg, shear_out=shear_out, tau_qi=tau_qi, net=net,
                net_allow=sig_net_allow, W=W, L=L, m_pad=m_pad)


ROOT_FIT = root_fitting()
ROOT_FIT_T = ROOT_FIT["t"]                 # m, the root lug (pad) thickness this file lays — replaces sd.T_FITTING
ROOT_FIT_CLOSES = ROOT_FIT["rf"] >= sd.SF_COMPOSITE_ATT
M_ROOT_FIT_PADS = 8 * ROOT_FIT["m_pad"]    # kg, 4 wing-side pads (wing row) + 4 in the carry-through (pod row)


def mast_hardpoint():
    """The mast-gimbal pylon on the wing at layer 1's station: ultimate
    vertical (n limit), forward crash (USAR.561) and the moment of the
    pylon's drop below the wing; a solid quasi-iso pad replaces the core
    under a 4-insert pattern, and a rib pair frames it."""
    row = [r for r in pd.MASS_ITEMS if r[0].startswith("mast gimbals")][0]
    m = pd.MAST_GIMBAL_MASS
    arm = pd.Z_WING - row[3]
    Pv = SF_ULT * N_LIMIT_POS * m * G0
    Px = SF_ULT * sd.N_CRASH_FWD * m * G0
    M = Px * arm
    P_bolt_shear = math.hypot(Pv, Px) / HP_BOLTS
    P_bolt_tension = M / (2 * HP_SPACING) + Pv / HP_BOLTS
    t_brg = sd.SF_COMPOSITE_ATT * P_bolt_shear / (HP_D * SIG_BRG_FLIGHT)
    tau_ilss = ENV_WING[TW["name"]]["S12"]
    t_pull = sd.SF_COMPOSITE_ATT * P_bolt_tension / (math.pi * 2 * HP_D * tau_ilss)
    t_req = max(t_brg, t_pull)
    n_pl = max(len(STACK_QI), math.ceil(t_req / T_TW / len(STACK_QI) - 1e-9) * len(STACK_QI))
    t = n_pl * T_TW
    side = HP_SPACING + 2 * E_OVER_D * HP_D + 2 * RAMP * t
    c = sd.chord_planform(pd.Y_MAST_GIMBAL)
    skin_cand = zone_of(pd.Y_MAST_GIMBAL)["box"][0]
    m_pad = side * side * (t * TW["rho"] - panel_areal(skin_cand) + 2 * skin_cand[0] * TW["areal"])
    m_ribs = 2 * rib_mass(c)
    return dict(Pv=Pv, Px=Px, M=M, arm=arm, Ps=P_bolt_shear, Pt=P_bolt_tension, t_brg=t_brg,
                t_pull=t_pull, n_pl=n_pl, t=t, side=side, m_pad=max(m_pad, 0.0), m_ribs=m_ribs,
                m=m_pad + m_ribs)


MAST_HP = mast_hardpoint()


def wing_regions():
    """Region table over chord AND span, one semi-span: (zone, region,
    x0, x1, planform m^2, construction, skin kg). Both surfaces."""
    rows = []
    for z in WING_ZONES:
        ys = [z["y0"] + (z["y1"] - z["y0"]) * i / 60 for i in range(61)]
        cs = [sd.chord_planform(y) for y in ys]
        cint = trapz(ys, cs)
        c2int = trapz(ys, [c * c for c in cs])     # not used for skins; kept for the rib count below
        regions = [("nose", 0.0, X_FRONT_WEB, z["nose"][0], ARC_NOSE),
                   ("box", X_FRONT_WEB, X_REAR_WEB, z["box"][0], ARC_BOX)]
        if z["in_ail"]:
            regions += [("aft (fixed)", X_REAR_WEB, X_HINGE, z["aft"][0], ARC_AFT_AIL),
                        ("aileron", X_HINGE, 1.0, (AIL_FACE_PLIES, AIL_CORE_T), ARC_AIL)]
        else:
            regions += [("aft to TE", X_REAR_WEB, 1.0, z["aft"][0], ARC_AFT_FULL)]
        for rn, x0, x1, cand, arc in regions:
            area = (x1 - x0) * cint
            m = 2 * arc * cint * panel_areal(cand)
            rows.append((z["name"], rn, x0, x1, area, cand, m))
        del c2int
    return rows


WING_REGIONS = wing_regions()


def wing_mass():
    """Both wings, member by member (kg)."""
    rows = []
    caps = 2 * trapz(YS, [2 * cap_plies(y) * CAP_WIDTH * UD["areal"] for y in YS])
    rows.append(("spar caps (UD, ply-dropped)", caps))
    webs = 2 * trapz(YS, [(nf * (depth(y) * DEPTH_FRONT + 2 * BOND_FLANGE_W)
                           + nr * (depth(y) * DEPTH_REAR + 2 * BOND_FLANGE_W)) * TW["areal"]
                          for (y, nf, nr) in WEB_SCHED])
    rows.append(("webs, front + rear (+/-45 twill, flanged)", webs))
    skins = 2 * sum(r[6] for r in WING_REGIONS if r[1] != "aileron")
    rows.append(("skins: nose, box, aft (sandwich, by region)", skins))
    n_ribs, m_ribs = 0, 0.0
    for z in WING_ZONES:
        k = max(1, math.ceil((z["y1"] - z["y0"]) / z["a"] - 1e-9))
        for i in range(k):
            y = z["y0"] + (z["y1"] - z["y0"]) * i / k
            m_ribs += rib_mass(sd.chord_planform(y))
        n_ribs += k
    m_ribs += rib_mass(sd.chord_planform(B / 2))      # tip rib
    n_ribs += 1
    rows.append((f"ribs ({n_ribs} per wing incl. root and tip)", 2 * m_ribs))
    ail_skin = 2 * sum(r[6] for r in WING_REGIONS if r[1] == "aileron")
    ys_a = [Y_AIL + (B / 2 - Y_AIL) * i / 40 for i in range(41)]
    ail_spar = 2 * trapz(ys_a, [AIL_SPAR_PLIES * TW["areal"] * 2 * yt(X_HINGE) * sd.chord_planform(y)
                                for y in ys_a])
    ail_hinge = 2 * AIL_HINGE_KG_M * (B / 2 - Y_AIL)
    ail_ends = 2 * 2 * rib_mass(sd.chord_planform(Y_AIL)) * pd.FRAC_AILERON_C
    rows.append(("ailerons (skins, hinge web, hinges, end ribs)", ail_skin + ail_spar + ail_hinge + ail_ends))
    rows.append(("root fitting pads, wing side (4)", 4 * ROOT_FIT["m_pad"]))
    rows.append(("mast-gimbal pylon hardpoints (pad + rib pair) x2", 2 * MAST_HP["m"]))
    le_te = 2 * 2 * (B / 2) * LE_TE_JOINT_W * 2 * TW["areal"]
    rows.append(("LE/TE shell joints (2-ply overlap strips)", le_te))
    bond_web = 2 * 2 * 2 * (B / 2) * BOND_FLANGE_W          # 2 wings x 2 webs x 2 flanges
    bond_rib = 2 * n_ribs * 2 * arc_upper(0.0, 1.0) * MAC * BOND_FLANGE_W
    bond_lete = 2 * 2 * (B / 2) * LE_TE_JOINT_W
    bond_area = bond_web + bond_rib + bond_lete
    rows.append((f"adhesive ({bond_area:.2f} m^2 of bond line)", bond_area * ADH_AREAL))
    wet = 2 * S * arc_upper(0.0, 1.0)
    rows.append(("paint", wet * PAINT_KG_M2))
    return rows, n_ribs, bond_area


WING_ROWS, N_RIBS_WING, BOND_AREA_WING = wing_mass()
M_WING_LAM = sum(v for _, v in WING_ROWS)


def _row(rows, prefix):
    return [v for k, v in rows if k.startswith(prefix)][0]


# ── control-surface static balance. R-FLUT-AIL-BAL (100 % static balance about
# every hinge on a horn) is `flutter`'s requirement; the surface laminate, its
# mass and its static moment are this file's, so the balance MASS is computed
# here and `flutter` imports it (re-baseline 2: `flutter` runs on this file).
L_HORN = 0.100            # m, balance-horn arm — CITED BRIEF-flutter ("a 100 mm horn")
AIL_CANDIDATE = (AIL_FACE_PLIES, AIL_CORE_T)


def aileron_line(y):
    """One aileron at station y: (kg/m, static moment about the hinge kg m/m).
    The sandwich skins' centroid is at mid aileron chord; the hinge web and
    the hinges sit on the hinge line (no moment)."""
    c = sd.chord_planform(y)
    skin = 2 * ARC_AIL * c * panel_areal(AIL_CANDIDATE)
    spar = AIL_SPAR_PLIES * TW["areal"] * 2 * yt(X_HINGE) * c
    return skin + spar + AIL_HINGE_KG_M, skin * 0.5 * pd.FRAC_AILERON_C * c


def aileron_static_moment():
    """One aileron: (mass kg, static moment about its hinge kg m), the same
    members the wing's aileron row carries (the end ribs' share at c/3 of
    the aileron chord, the centroid of its triangular section)."""
    ys = [Y_AIL + (B / 2 - Y_AIL) * i / 40 for i in range(41)]
    lines = [aileron_line(y) for y in ys]
    m = trapz(ys, [l[0] for l in lines])
    s_ = trapz(ys, [l[1] for l in lines])
    c_a = pd.FRAC_AILERON_C * sd.chord_planform(Y_AIL)
    end = rib_mass(sd.chord_planform(Y_AIL)) * pd.FRAC_AILERON_C
    return m + 2 * end, s_ + 2 * end * c_a / 3.0


M_AIL_EACH, AIL_STATIC_MOMENT = aileron_static_moment()
M_BAL_AIL_EACH = AIL_STATIC_MOMENT / L_HORN
M_BAL_AIL = 2 * M_BAL_AIL_EACH
M_WING_ROW = M_WING_LAM + M_BAL_AIL
WING_KG_M2_LAM = M_WING_ROW / S
WING_ROW_NAME_L1, WING_ROW_L1 = [(r[0], r[1]) for r in pd.MASS_ITEMS if r[0].startswith("wing structure")][0]


# ── the wing as a line: the distribution `flutter` builds its modes on
def _area_centroid(tc=pd.TC_WING, n=2000):
    """x/c of the section-area centroid of the thickness form (a rib's CG)."""
    num = sum(((i + 0.5) / n) * 2 * yt((i + 0.5) / n, tc) / n for i in range(n))
    return num / sum(2 * yt((i + 0.5) / n, tc) / n for i in range(n))


X_RIB_CG = _area_centroid()
_WEB_F_LINE = [nf * (depth(y) * DEPTH_FRONT + 2 * BOND_FLANGE_W) * TW["areal"] for y, nf, nr in WEB_SCHED]
_WEB_R_LINE = [nr * (depth(y) * DEPTH_REAR + 2 * BOND_FLANGE_W) * TW["areal"] for y, nf, nr in WEB_SCHED]


def _zone_rib_density():
    """Per zone: the discrete ribs' mass over the smooth integral of
    rib_mass(c(y)), so the smeared rib line carries exactly the ribs laid."""
    out = []
    for iz, z in enumerate(WING_ZONES):
        k = max(1, math.ceil((z["y1"] - z["y0"]) / z["a"] - 1e-9))
        disc = sum(rib_mass(sd.chord_planform(z["y0"] + (z["y1"] - z["y0"]) * i / k)) for i in range(k))
        if iz == len(WING_ZONES) - 1:
            disc += rib_mass(sd.chord_planform(B / 2))
        ys = [z["y0"] + (z["y1"] - z["y0"]) * i / 60 for i in range(61)]
        out.append(disc / trapz(ys, [rib_mass(sd.chord_planform(y)) for y in ys]))
    return out


_RIB_DENS = _zone_rib_density()
_LE_TE_ROW = _row(WING_ROWS, "LE/TE")
_ADH_ROW = _row(WING_ROWS, "adhesive")
_PAINT_ROW = _row(WING_ROWS, "paint")


def wing_line_members(y):
    """ONE wing at station y, member by member: [(name, kg/m, x/c of the
    member's centroid, chordwise extent as a fraction of c)]. With
    WING_POINTS it integrates over both wings to M_WING_ROW (selfcheck)."""
    c = sd.chord_planform(y)
    iz = WING_ZONES.index(zone_of(y))
    z = WING_ZONES[iz]
    out = [("caps", 2 * cap_plies(y) * CAP_WIDTH * UD["areal"], X_CAP, 0.0),
           ("front web", _interp(YS, _WEB_F_LINE, y), X_FRONT_WEB, 0.0),
           ("rear web", _interp(YS, _WEB_R_LINE, y), X_REAR_WEB, 0.0),
           ("nose skin", 2 * ARC_NOSE * c * panel_areal(z["nose"][0]), 0.5 * X_FRONT_WEB, X_FRONT_WEB),
           ("box skin", 2 * ARC_BOX * c * panel_areal(z["box"][0]), 0.5 * (X_FRONT_WEB + X_REAR_WEB),
            X_REAR_WEB - X_FRONT_WEB)]
    if z["in_ail"]:
        out.append(("aft skin (fixed)", 2 * ARC_AFT_AIL * c * panel_areal(z["aft"][0]),
                    0.5 * (X_REAR_WEB + X_HINGE), X_HINGE - X_REAR_WEB))
        m_a, s_a = aileron_line(y)
        m_skin = s_a / (0.5 * pd.FRAC_AILERON_C * c)
        out.append(("aileron skins", m_skin, 0.5 * (X_HINGE + 1.0), pd.FRAC_AILERON_C))
        out.append(("aileron hinge web + hinges", m_a - m_skin, X_HINGE, 0.0))
    else:
        out.append(("aft skin", 2 * ARC_AFT_FULL * c * panel_areal(z["aft"][0]),
                    0.5 * (X_REAR_WEB + 1.0), 1.0 - X_REAR_WEB))
    out.append(("ribs", rib_mass(c) * _RIB_DENS[iz], X_RIB_CG, 1.0))
    out.append(("LE shell joint", 0.5 * _LE_TE_ROW / B, 0.0, 0.0))
    out.append(("TE shell joint", 0.5 * _LE_TE_ROW / B, 1.0, 0.0))
    out.append(("adhesive", _ADH_ROW / B, 0.5 * (X_FRONT_WEB + X_REAR_WEB), 1.0))
    out.append(("paint", _PAINT_ROW * c / S, 0.5, 1.0))
    return out


def _x_frac_of_station(x_body, y):
    """x/c at station y of a body station x (unswept quarter chord)."""
    c = sd.chord_planform(y)
    x_le = pd.X_LE_ROOT + (0.25 * C_ROOT - 0.25 * c) + y * math.tan(math.radians(pd.SWEEP_C4))
    return (x_body - x_le) / c


def wing_points():
    """ONE wing's point masses: [(name, y m, kg, x/c)]."""
    y_mid = 0.5 * (Y_AIL + B / 2)
    c_ae = pd.FRAC_AILERON_C
    return [("root fitting pads (2)", 0.0, 0.5 * _row(WING_ROWS, "root fitting pads"), X_CAP),
            ("mast-gimbal pylon hardpoint", pd.Y_MAST_GIMBAL, MAST_HP["m"],
             _x_frac_of_station(pd.X_MAST_GIMBAL, pd.Y_MAST_GIMBAL)),
            ("aileron end rib, inboard", Y_AIL, rib_mass(sd.chord_planform(Y_AIL)) * c_ae, X_HINGE + c_ae / 3.0),
            ("aileron end rib, outboard", B / 2, rib_mass(sd.chord_planform(Y_AIL)) * c_ae, X_HINGE + c_ae / 3.0),
            ("aileron balance mass", y_mid, M_BAL_AIL_EACH, X_HINGE - L_HORN / sd.chord_planform(y_mid))]


WING_POINTS = wing_points()


def wing_line_total(n=400):
    """Both wings: the line integrated zone by zone plus the points (kg)."""
    tot = 0.0
    for z in WING_ZONES:
        ys = [z["y0"] + (z["y1"] - z["y0"]) * i / n for i in range(n + 1)]
        ys = [min(max(y, z["y0"] + 1e-9), z["y1"] - 1e-9) for y in ys]
        tot += trapz(ys, [sum(m for _, m, _, _ in wing_line_members(y)) for y in ys])
    return 2 * (tot + sum(p[2] for p in WING_POINTS))


M_WING_LINE = wing_line_total()


def wing_section_stiffness(y=0.0, E_skin=None, t_faces=None):
    """The as-laid box at RTD: EI by member (caps, box skins at E_skin — the
    +/-45 bound, free by default — and the two webs) and GJ by Bredt on the
    contoured cell with the laminate's G. t_faces overrides the box skin's
    face thickness (the sensitivity lever). Returns a dict."""
    z = zone_of(y)
    cand = z["box"][0]
    t_f = (cand[0] if cand[1] <= 0 else 2 * cand[0]) * TW["t"] if t_faces is None else t_faces
    E_s = E_WEB_FREE if E_skin is None else E_skin
    c = sd.chord_planform(y)
    h = depth(y)
    w = (X_REAR_WEB - X_FRONT_WEB) * c
    A = cap_plies(y) * CAP_WIDTH * T_UD
    sch = min(WEB_SCHED, key=lambda r: abs(r[0] - y))
    tf, tr = sch[1] * TW["t"], sch[2] * TW["t"]
    EI_caps = E_UD_LAM * 2 * A * (h / 2) ** 2
    EI_skin = E_s * 2 * w * t_f * (h / 2) ** 2
    EI_webs = E_WEB_FREE * (tf * (h * DEPTH_FRONT) ** 3 + tr * (h * DEPTH_REAR) ** 3) / 12
    path = (2 * ARC_BOX * c / (G_WEB_LAM * t_f) + h * DEPTH_FRONT / (G_WEB_LAM * tf)
            + h * DEPTH_REAR / (G_WEB_LAM * tr))
    GJ = 4 * cell_area(y) ** 2 / path
    return dict(EI=EI_caps + EI_skin + EI_webs, EI_caps=EI_caps, EI_skin=EI_skin, EI_webs=EI_webs,
                GJ=GJ, h=h, w=w, c=c, A_cap=A, t_faces=t_f, t_web_f=tf, t_web_r=tr)


def wing_stiffness(y=0.0, E_skin=None):
    """(EI, GJ) of the as-laid section at RTD."""
    r = wing_section_stiffness(y, E_skin)
    return r["EI"], r["GJ"]


EI_ROOT_LO, GJ_ROOT = wing_stiffness(0.0, E_WEB_FREE)
EI_ROOT_HI, _ = wing_stiffness(0.0, E_WEB_RESTRAINED)
TIP_DEFL_LAM = sd.tip_deflection(A_CAP_REQ * E_UD_LAM / sd.E_UD)   # caps only, layer 2's rule
FACE_LIGHT_FRAC = 0.5      # a 100 g/m^2 twill against the 200: the sensitivity below — ASSUMED fabric


def cand_str(cand):
    n, tc = cand
    return f"[45]{n} mono" if tc <= 0 else f"{n}+{n} ply / {tc*1000:.0f} mm PMI"


def cand_short(cand):
    n, tc = cand
    return f"[45]{n}" if tc <= 0 else f"{n}+{n}/{tc*1000:.0f}mm"


def light_face_saving():
    """kg saved over the wing if every 1-ply face were a half-weight twill
    (buckling re-checked is NOT done: this is a mass sensitivity only)."""
    saved = 0.0
    for r in WING_REGIONS:
        cand = r[5]
        if cand[1] > 0 and cand[0] == 1:
            saved += r[6] * (2 * TW["areal"] * (1 - FACE_LIGHT_FRAC)) / panel_areal(cand)
    return 2 * saved


LIGHT_FACE_SAVING = light_face_saving()


def wing_report():
    say()
    say("=" * 88)
    say("3. WING — caps, webs, a skin whose core and rib pitch are sized together, and the mass")
    say("=" * 88)
    para(f"  loads: layer 2's Schrenk at ultimate ({N_LIMIT_POS * SF_ULT:+.2f} g), root M {MO_ULT[0]:,.0f} Nm, "
          f"V {SH_ULT[0]:,.0f} N; depth at the caps {H_ROOT*1000:.1f} mm (layer 2)"
         f"\n" f"  CAPS ({CAP_WIDTH*1000:.0f} mm wide, UD200 at {T_UD*1000:.3f} mm/ply):")
    para(f"    stiffness {A_STIFF_LAM*1e6:.1f} mm^2 (layer 2's {SPAR['A_stiff']*1e6:.1f} on E {sd.E_UD/PA_PER_GPA:.0f} "
          f"-> this E {E_UD_LAM/PA_PER_GPA:.1f} GPa)   strength {A_STR_LAM*1e6:.1f} mm^2"
         f" " f"    (on {SIG_C_CAP/1e6:.0f} MPa, the lowest of RTD/CTD/ETW flight)   crippling {SPAR['A_crip']*1e6:.1f} "
          f"-> {A_CAP_REQ*1e6:.1f} mm^2, driven by {CAP_DRIVER}")
    drops = ply_drops()
    say(f"    ply-drop schedule (plies per cap @ from y, m): " +
        " ".join(f"{n}@{y:.2f}" for y, n in drops))
    n0 = cap_plies(0.0)
    A_built = n0 * CAP_WIDTH * T_UD
    sig = MO_ULT[0] / (A_built * H_ROOT)
    para(f"    root as laid {n0} plies = {A_built*1e6:.1f} mm^2: {sig/1e6:.0f} MPa at ultimate vs "
          f"{SIG_C_CAP/1e6:.0f} -> MS {SIG_C_CAP/sig-1:+.2f}; tip deflection at limit (caps only,"
         f" " f"    layer 2's rule) {TIP_DEFL_LAM*1000:.0f} mm — the same stiffness target, re-laid on this "
          f"laminate's modulus")
    say(f"  TORSION at V_D {V_D:.2f} m/s EAS, ultimate, about the EA at {X_EA:.0%} c (Cm0 {pd.CM0_AIRFOIL}, "
          f"lift at {X_AC:.0%} c):")
    for nm, _ in TORQUE_CASES:
        say(f"    {nm:22s} root torque {_TQ[nm][1][0]:+8.1f} Nm")
    say(f"    governing {T_ROOT_CASE}: shear flow {q_torsion(0.0):,.0f} N/m in a "
          f"{cell_area(0.0)*1e4:.1f} cm^2 cell ({X_FRONT_WEB:.0%}-{X_REAR_WEB:.0%} c)")
    say(f"  WEBS (+/-45 twill, {T_TW*1000:.3f} mm/ply, floor {sd.MIN_WEB_PLIES} plies = layer 2's minimum), "
          f"strength on {TAU_WEB_LAM/1e6:.0f} MPa, Seydel buckling:")
    for i in (0, len(YS) // 4, len(YS) // 2, 3 * len(YS) // 4, len(YS) - 1):
        y, nf, nr = WEB_SCHED[i]
        say(f"    y {y:5.2f} m: front {nf} plies (h {depth(y)*DEPTH_FRONT*1000:4.1f} mm, V {SH_ULT[i]:6.0f} N)   "
              f"rear {nr} plies (h {depth(y)*DEPTH_REAR*1000:4.1f} mm)")
    say(f"  BOX SKIN — monolithic [45]n between ribs, at the root ({N_LIMIT_POS*SF_ULT:+.2f} g, restrained "
          f"modulus, ETW flight):")
    say("    rib pitch needed: " + "  ".join(f"[45]{n} " + (f"{a*1000:.0f} mm" if a else "none")
                                            for n, a in MONO_PITCH_ROWS) + " (search floor 20 mm)")
    thin = [(n_, a_) for n_, a_ in MONO_PITCH_ROWS if n_ <= 3]
    para(f"    a thin monolithic box skin ({', '.join(f'[45]{n_}' for n_, _ in thin)}) "
          f"{'closes at no rib pitch the search allows' if all(a_ is None for _, a_ in thin) else 'needs ribs at centimetres'}"
          f" at the root ultimate load: a sailplane-class 2-ply skin at a 100-200 mm rib pitch is buckled at"
          f" ultimate, and the box skin below is a sandwich.")
    para(f"  SANDWICH SKIN — core {CORE['name']}, {CORE_RESIN:.2f} kg/m^2 resin per bonded face, face wrinkling"
         f" " f"  at {WRINKLE_K} (E_f E_c G_c)^1/3; Rc + Rs^2 = 1; the lightest skin + rib system per zone, "
          f"governed at its inboard end:")
    say(f"  (n+n/c = plies per face / PMI core; RF on compression + shear together)")
    say(f"  {'zone':8s}{'y m':>12s}{'ribs mm':>8s}{'box skin':>11s}{'RF':>6s}{'Nx N/m':>8s}{'Nxy N/m':>8s}"
        f"{'nose':>11s}{'RF':>6s}{'aft':>11s}{'RF':>6s}")
    for z in WING_ZONES:
        bx = z["box"]
        say(f"  {z['name']:8s}{z['y0']:5.2f}-{z['y1']:5.2f}{z['a']*1000:8.0f}{cand_short(bx[0]):>11s}{bx[1]:6.2f}"
            f"{bx[2]:8.0f}{bx[3]:8.0f}{cand_short(z['nose'][0]):>11s}{z['nose'][1]:6.2f}"
            f"{cand_short(z['aft'][0]):>11s}{z['aft'][1]:6.2f}")
    at_cap = all(abs(z["a"] - RIB_PITCH_CAP) < 1e-9 for z in WING_ZONES)
    min_gauge = all(z[k][0][0] == 1 and z[k][0][1] > 0 for z in WING_ZONES for k in ("box", "nose", "aft"))
    para(f"  with a sandwich shell the ribs are "
          f"{'not buckling-driven: every zone runs to the ' + format(RIB_PITCH_CAP*1000, '.0f') + ' mm cap of the search (ASSUMED: hinge brackets and shape-holding)' if at_cap else 'buckling-driven in at least one zone (pitch below the ' + format(RIB_PITCH_CAP*1000, '.0f') + ' mm cap)'}"
          f", and the skin is {'at its handling minimum — one ply a face. The WING IS MINIMUM-GAUGE' if min_gauge else 'above one ply a face somewhere: load-sized there'}"
          f"; a {FACE_LIGHT_FRAC*FAW_TW*1000:.0f} g/m^2 face fabric would save {LIGHT_FACE_SAVING:.2f} kg (R-LAM-11).")
    say()
    say(f"  REGION TABLE — chord x span, one semi-span; construction and skin mass (both surfaces):")
    say(f"  {'zone':8s}{'region':13s}{'chord':>11s}{'area m^2':>10s}{'construction':>24s}{'kg/m^2':>8s}{'kg':>8s}")
    for zn, rn, x0, x1, area, cand, m in WING_REGIONS:
        say(f"  {zn:8s}{rn:13s}{x0:5.0%}-{x1:4.0%}{area:10.4f}{cand_str(cand):>24s}{panel_areal(cand):8.3f}{m:8.3f}")
    cover = 2 * sum(r[4] for r in WING_REGIONS)
    say(f"  covered planform {cover:.4f} m^2 of {S:.4f} (both wings) = {cover/S:.2%}")
    say()
    say(f"  ROOT FITTING (layer 2: {sd.N_ROOT_BOLT} x M{sd.D_ROOT_BOLT*1000:.0f} double shear, cap load "
          f"{ROOT_FIT['P']/1000:.2f} kN ultimate):")
    rf = ROOT_FIT
    para(f"    on layer 2's {sd.T_FITTING*1000:.1f} mm: bearing {rf['brg0']/1e6:.0f} MPa vs "
          f"{rf['sig_allow']/1e6:.0f} ({rf['env']}, the lower of flight {SIG_BRG_FLIGHT/1e6:.0f} and soak "
          f"{SIG_BRG_SOAK/1e6:.0f}: the pad is launched soaked into the climb-out gust field) -> RF "
          f"{rf['rf0']:.2f} against the x{sd.SF_COMPOSITE_ATT} attachment factor -> "
          f"{'MET' if rf['rf0'] >= sd.SF_COMPOSITE_ATT else 'FAILED'}"
          f"{'' if rf['rf0'] >= sd.SF_COMPOSITE_ATT else ' (layer 2 publishes the same verdict on its SIG_BRG_WET)'}"
          f"; on the flight value alone RF {rf['rf0_flight']:.2f}"
         f"\n" f"    LUG THICKNESS that closes it: t >= x{sd.SF_COMPOSITE_ATT} P / (n d sigma) = "
          f"{rf['t_req']*1000:.2f} mm ({rf['t_req_flight']*1000:.2f} on the flight value) -> laid as "
          f"{rf['n_pl']} plies [0/45]s twill = {rf['t']*1000:.2f} mm: bearing {rf['brg']/1e6:.0f} MPa, RF "
          f"{rf['rf']:.2f} -> {'MET' if ROOT_FIT_CLOSES else 'FAILED'}; shear-out {rf['shear_out']/1e6:.0f} MPa vs "
          f"{rf['tau_qi']/1e6:.0f}, net tension {rf['net']/1e6:.0f} vs {rf['net_allow']/1e6:.0f} (open hole)"
         f"\n" f"    pad {rf['W']*1000:.0f} x {rf['L']*1000:.0f} mm incl. a {RAMP:.0f}:1 ramp, "
          f"{rf['m_pad']*1000:.0f} g each; 8 pads (4 on the wing roots, 4 in the carry-through) "
          f"{M_ROOT_FIT_PADS:.3f} kg")
    mh = MAST_HP
    say(f"  MAST-GIMBAL PYLON at y {pd.Y_MAST_GIMBAL:.3f} m: {pd.MAST_GIMBAL_MASS:.2f} kg, {mh['arm']*1000:.0f} mm "
          f"below the wing: vertical {mh['Pv']:.0f} N, forward crash {mh['Px']:.0f} N, moment {mh['M']:.1f} Nm")
    para(f"    {HP_BOLTS} x M{HP_D*1000:.0f} inserts at {HP_SPACING*1000:.0f} mm: bolt shear {mh['Ps']:.0f} N, "
          f"tension {mh['Pt']:.0f} N -> pad {mh['n_pl']} plies QI ({mh['t']*1000:.2f} mm; bearing needs "
          f"{mh['t_brg']*1000:.2f}, pull-through {mh['t_pull']*1000:.2f})"
         f"\n" f"    {mh['side']*1000:.0f} mm square pad + rib pair: {mh['m']*1000:.0f} g per wing")
    say()
    say(f"  WING MASS, both wings, ply-built:")
    for nm, v in WING_ROWS:
        say(f"    {nm:52s}{v:7.3f} kg")
    say(f"    {'structure':52s}{M_WING_LAM:7.3f} kg")
    say(f"    {'aileron balance masses (2 x ' + format(M_BAL_AIL_EACH*1000, '.0f') + ' g, ' + format(L_HORN*1000, '.0f') + ' mm horn)':52s}{M_BAL_AIL:7.3f} kg")
    say(f"    {'WING ROW':52s}{M_WING_ROW:7.3f} kg = {WING_KG_M2_LAM:.3f} kg/m^2")
    say(f"    layer 1 row '{WING_ROW_NAME_L1}' {WING_ROW_L1:.3f} kg at {pd.WING_KG_M2:.3f} kg/m^2 -> "
          f"{M_WING_ROW - WING_ROW_L1:+.3f} kg ({M_WING_ROW/WING_ROW_L1:.3f}x); servos are `dyn`'s row, not here")
    para(f"  balance: each aileron {M_AIL_EACH:.3f} kg, static moment {AIL_STATIC_MOMENT*1000:.1f} g m about the hinge "
          f"(skins at mid aileron chord, end ribs at c/3) -> {M_BAL_AIL_EACH*1000:.0f} g on the {L_HORN*1000:.0f} mm horn "
          f"(R-FLUT-AIL-BAL is `flutter`'s requirement; the mass is this laminate's).")
    para(f"  the skins are {_row(WING_ROWS, 'skins')/M_WING_LAM:.0%} of the structure: a sandwich over "
          f"{2*S*arc_upper(0.0, 1.0):.2f} m^2 of wetted shell."
         f"\n" f"  STIFFNESS AND MASS LINE for `flutter` (wing_section_stiffness, wing_line_members, WING_POINTS): root EI "
          f"{EI_ROOT_LO:,.0f}-{EI_ROOT_HI:,.0f} Nm^2 (skin free .. restrained), GJ {GJ_ROOT:,.0f} Nm^2 on G "
          f"{G_WEB_LAM/PA_PER_GPA:.1f} GPa; the line integrates to {M_WING_LINE:.3f} kg against the row's "
          f"{M_WING_ROW:.3f} ({M_WING_LINE/M_WING_ROW - 1:+.2%}).")


# ───────────────────────────────────────────── 9. the pod: shell, keel, bulkheads
ENV_SOAK = ENV_SETS["ETW soak"]
VC = pd.volume_closure()
BAY_L = VC["pod_bay"]
PACK_L, PACK_H = VC["L2"], VC["H2"]
PACK_W = VC["cols"] * VC["pitch"]
R_POD = pd.D_POD_EQ / 2


def pod_wetted_area():
    """Layer 1's own pod wetted area, recovered from its drag build-up
    (parts['pod'] = cf FF Q Swet / S) so no shape factor is retyped here."""
    V, rho, mu = pd.V_CRUISE_DESIGN, pd.RHO_CR, pd.MU_CR
    parts = pd.drag_polar(V, rho, mu)[3]
    cf = pd.cf_mixed(pd.reynolds(rho, V, pd.L_POD, mu), pd.X_TR_BODY)
    ff = pd.ff_body(pd.L_POD / pd.D_POD_EQ)
    return parts["pod"] * S / (cf * ff * pd.Q_INTERFERENCE["pod"])


# ── REVISION 3 (A-10): the shell is laid on the REAL pod, loft's lofted mesh.
# lam cannot import loft: loft imports install, and install imports this file
# for the keel (A-8) — lam -> loft -> install -> lam would be a cycle. loft's
# wetted fraction and frame table are therefore CITED here as snapshots with
# their source, and checked against loft whenever loft is already loaded.
LOFT_POD_WET_FRAC = 0.8718    # loft.SWET['pod'] / (pi pd.D_POD_EQ pd.L_POD) = 0.87183 (2.0745 m^2 on the 2.854 x
#                               0.2654 m pod) — CITED fischer26e_loft.py (wetted_areas() + fillet share), run
#                               2026-09-29, to 4 figures rounded DOWN (loft moves ~1e-5 run to run while siblings re-converge)
LOFT_FRAMES = (("turret fwd", 0.079), ("turret aft", 0.361), ("pack fwd (retention)", 0.4825),
               ("pack aft (retention)", 0.8475), ("wing front pick-up", 1.5950), ("wing rear pick-up", 1.9909),
               ("hatch fwd", 2.2663), ("hatch aft", 2.7283))
#                             # (name, x m) — CITED fischer26e_loft.py FRAMES (the stations loft cuts), run 2026-09-29
A_POD_WET_PD = pod_wetted_area()                       # layer 1's handbook pod (pi D L x its shape factor)
A_POD_WET_PD_FRAC = A_POD_WET_PD / (math.pi * pd.D_POD_EQ * pd.L_POD)
A_POD_WET = LOFT_POD_WET_FRAC * math.pi * pd.D_POD_EQ * pd.L_POD   # m^2 the shell is LAID on (loft's pod)
_LOFT_LIVE = sys.modules.get("fischer26e_loft")        # read-only cross-check; never changes a number here
LOFT_LIVE_FRAC = (_LOFT_LIVE.SWET["pod"] / (math.pi * pd.D_POD_EQ * pd.L_POD)
                  if _LOFT_LIVE is not None and isinstance(getattr(_LOFT_LIVE, "SWET", None), dict) else None)
POD_CAND_MIN = (1, 3.0e-3)  # pod shell floor: 1+1 twill on 3 mm PMI — ASSUMED handling minimum (belly on the rail, airbag)
FRAME_KIND = {nm: ("carry-through" if nm.startswith("wing") else
                   "pack-fwd bulkhead" if nm.startswith("pack fwd") else
                   "pack-aft frame" if nm.startswith("pack aft") else "ring") for nm, _x in LOFT_FRAMES}
X_FRAME = dict(LOFT_FRAMES)
X_RET_FWD = X_FRAME["pack fwd (retention)"]
X_RET_AFT = X_FRAME["pack aft (retention)"]
_BAYS = [(a[0], b[0], b[1] - a[1]) for a, b in zip(LOFT_FRAMES, LOFT_FRAMES[1:])]
SHELL_BAY = max(_BAYS, key=lambda b: b[2])             # the longest shell bay between loft's frames
SHELL_BAY_L = SHELL_BAY[2]                             # m, the bay the shell is sized on (conservative: the longest)
FRAME_PITCH = (LOFT_FRAMES[-1][1] - LOFT_FRAMES[0][1]) / (len(LOFT_FRAMES) - 1)   # m, MEAN pitch of loft's table
FRAME_W = 0.040           # m developed width of a ring frame (C-section) — ASSUMED
FRAME_PLIES = 2
CT_FRAME_PLIES = 4        # the two carry-through frames — ASSUMED
POD_CUTOUT_FACTOR = 0.5   # bending section kept past the pack hatch and gimbal well — ASSUMED
DOUBLER_W, DOUBLER_PLIES = 0.030, 2    # cutout doubler — ASSUMED
KEEL_H = 0.040            # m keel beam depth under the pack — ASSUMED
KEEL_CAP_W = 0.020        # m
BULK_FILL = 0.70          # bulkhead area left after wiring/cooling passes — ASSUMED
MOTOR_R0 = 0.025          # m, motor-mount bolt circle radius on the pusher bulkhead — ASSUMED (U11 class)
BULK_CORES = [5.0e-3, 8.0e-3, 10.0e-3, 12.0e-3, 15.0e-3, 20.0e-3, 25.0e-3]
BULK_FACES = [2, 4, 6, 8]  # plies per face, [0/45] twill repeating
X_CT = pd.X_LE_ROOT + X_CAP * C_ROOT     # the carry-through at the spar


def qi_face(n):
    return [(TW, (0 if i % 2 == 0 else 45), TW["t"]) for i in range(n)]


SIG_QI_C_SOAK = laminate_strength(STACK_QI, ENV_SOAK, "xc")[2]
SIG_QI_T_SOAK_LAM = laminate_strength(STACK_QI, ENV_SOAK, "xt")[2]
SIG_QI_FACE_SOAK = min(SIG_QI_C_SOAK, SIG_QI_T_SOAK_LAM)
CORE_F_SOAK = min(ENV_SOAK[TW["name"]]["chamis"], 1.0)   # the core's hot retention, taken as the resin's — ASSUMED


def circular_plate_moment(P, a, r0, nu):
    """Roark table 11.2 case 16/17: SS circular plate, load P uniform over a
    central circle r0: centre moment per unit width."""
    return P / (4 * math.pi) * ((1 + nu) * math.log(a / r0) + 1 - (1 - nu) * r0 * r0 / (4 * a * a))


def size_bulkhead(P, r0, a=R_POD):
    """Lightest [0/45] twill-faced PMI sandwich disc: face stress M/(d t_f)
    on the soak allowable, core shear P/(2 pi r0 d) on the soaked core,
    wrinkling. Returns (faces, core, areal, sigma_f, tau_c, M)."""
    nu = C_QI["nuxy"]
    M = circular_plate_moment(P, a, r0, nu)
    best = None
    for nf in BULK_FACES:
        tf = nf * TW["t"]
        for tc in BULK_CORES:
            d = tc + tf
            sf = M / (d * tf)
            tau = P / (2 * math.pi * r0 * d)
            Ef = C_QI["Ex"]
            s_wr = WRINKLE_K * (Ef * CORE["E"] * CORE["G"]) ** (1 / 3) * CORE_F_SOAK
            if sf > SIG_QI_FACE_SOAK or sf > s_wr or tau > CORE["tau"] * CORE_F_SOAK:
                continue
            areal = 2 * tf * TW["rho"] + tc * CORE["rho"] + 2 * CORE_RESIN
            if best is None or areal < best[2]:
                best = (nf, tc, areal, sf, tau, M)
    return best


# ── THE PACK LOAD SET (revision 3, A-8/A-9): one set, every pack laminate on it.
# (1) USAR.561 forward crash on the pack, sd 4c: the pack-fwd retention bulkhead.
# (2) the DOWN case: the larger of layer 2's flight ultimate (n_limit x 1.5, the
#     7.17 g class of rev 2) and the USAR.561 crash-down ultimate: keel + floor.
# (3) the catapult shoe at the hot-high corner PEAK rail load factor, sd 4b
#     (A-28): n_pk = CAT_PEAK_TO_MEAN x (a_mean/g + sin theta) at FIELD_ELEV_MAX,
#     ISA + DT_HOT — sd's construction, re-evaluated from pd (sd computes it
#     inside joint_report and exports no symbol). The whole aircraft through the
#     shoe into the keel caps; the pack's own share bears AFT on the pack-aft frame.
def rail_peak_g():
    """sd 4b: the corner PEAK rail load factor the shoe is sized on."""
    a_mean_c = pd.launch_case(h=pd.FIELD_ELEV_MAX, dT=pd.DT_HOT)["a_g"]
    return pd.CAT_PEAK_TO_MEAN * (a_mean_c + math.sin(math.radians(pd.CAT_RAIL_ELEV_DEG)))


N_DOWN_ULT = max(N_LIMIT_POS, sd.N_CRASH_DOWN) * SF_ULT               # the down case, ultimate
N_DOWN_CASE = "flight ultimate" if N_LIMIT_POS >= sd.N_CRASH_DOWN else "USAR.561 crash-down"
P_PACK_CRASH = SF_ULT * sd.N_CRASH_FWD * pd.PACK_MASS * G0            # (1) R-SD-PACK-1
P_PACK_DOWN = N_DOWN_ULT * pd.PACK_MASS * G0                          # (2)
A_RAIL = rail_peak_g()                                                # (3) corner peak, g
A_RAIL_MEAN_SL = pd.launch_case()["a_g"]                              # rev 2's (sea-level mean) figure, printed only
P_SHOE = SF_ULT * A_RAIL * MTOW * G0                                  # layer 2's 4b load, corner peak
P_PACK_LAUNCH = SF_ULT * A_RAIL * pd.PACK_MASS * G0                   # the pack's inertia, aft, every launch (ultimate)
P_PACK_LAUNCH_LIMIT = A_RAIL * pd.PACK_MASS * G0                      # ... at limit, the fatigue load (R-SD-SHOE-1)
PACK_LOADS = dict(N_down_ult=N_DOWN_ULT, down_case=N_DOWN_CASE, P_crash_fwd=P_PACK_CRASH, P_down=P_PACK_DOWN,
                  a_rail_peak=A_RAIL, P_shoe=P_SHOE, P_pack_launch=P_PACK_LAUNCH,
                  P_pack_launch_limit=P_PACK_LAUNCH_LIMIT)
R0_PACK = math.sqrt(PACK_W * PACK_H / math.pi)
GIMBAL_BULK = size_bulkhead(P_PACK_CRASH, R0_PACK)     # = loft's 'pack fwd (retention)' frame: a bulkhead
M_MOTOR_GROUP = pd.MOTOR_MASS + pd.PROP_MASS + pd.MOTOR_MOUNT_MASS
P_MOTOR_CRASH = SF_ULT * sd.N_CRASH_FWD * M_MOTOR_GROUP * G0
MOTOR_BULK = size_bulkhead(P_MOTOR_CRASH, MOTOR_R0)
P_GIMBAL_LAND = SF_ULT * sd.GIMBAL_G_LAND * pd.GIMBAL_MASS * G0         # layer 2's 4e load
KEEL_SPAN = X_RET_AFT - X_RET_FWD         # m, the keel beams span loft's two retention frames
KEEL_OVERLAP = 0.060      # m, keel run past each retention frame into the shell — ASSUMED (install's rev-2 figure)
KEEL_L = KEEL_SPAN + 2 * KEEL_OVERLAP
RET_FLANGE_W = 0.020      # m, the pack-aft frame's inner bearing flange — ASSUMED (install's rev-2 frame flange)
PACK_CONTACT = 2 * (PACK_W + PACK_H)      # m of flange the pack face bears on


def keel_design():
    """Two keel beams under the pack, simply supported between loft's two
    retention frames: the down case (pack as a centred partial UDL over the
    span) and the launch (the corner-peak shoe load axially through the keel
    caps). UD caps, +/-45 web. The floor between the beams carries the pack."""
    P_down = P_PACK_DOWN
    l_load = min(PACK_L, KEEL_SPAN)
    M = P_down * (2 * KEEL_SPAN - l_load) / 8.0         # both beams
    V = P_down / 2.0
    s_allow = laminate_strength(STACK_CAP, ENV_SOAK, "xc")[2]
    A_bend = (M / 2) / (KEEL_H * s_allow)               # per cap, per beam
    A_launch = (P_SHOE / 4) / s_allow                    # four caps share the shoe load
    A = max(A_bend, A_launch)
    n_cap = max(N_CAP_MIN, math.ceil(A / (KEEL_CAP_W * T_UD) - 1e-9))
    tau_allow = laminate_strength(STACK_WEB, ENV_SOAK, "xy")[2]
    n_web = sd.MIN_WEB_PLIES
    while True:
        P = props((n_web, 0.0), "ETW soak")
        q = (V / 2) / KEEL_H
        if q / (n_web * TW["t"]) <= tau_allow and q <= nxy_cr(P["D"], KEEL_SPAN, KEEL_H):
            break
        n_web += 1
    m_caps = 2 * 2 * n_cap * KEEL_CAP_W * KEEL_L * UD["areal"]
    m_webs = 2 * n_web * (KEEL_H + 2 * BOND_FLANGE_W) * KEEL_L * TW["areal"]
    sig_launch_limit = P_PACK_LAUNCH_LIMIT / (4 * n_cap * KEEL_CAP_W * T_UD)   # the pack's share, every launch
    sig_shoe_limit = (P_SHOE / SF_ULT) / (4 * n_cap * KEEL_CAP_W * T_UD)       # the whole shoe load at limit
    # the floor between the keels: a sandwich strip under the pack, spanning PACK_W
    q_floor = P_down / (PACK_L * PACK_W)
    M_floor = q_floor * PACK_W ** 2 / 8.0
    floor = None
    for tc in BULK_CORES:
        for nf in BULK_FACES:
            tf = nf * TW["t"]
            d = tc + tf
            if M_floor / (d * tf) <= SIG_QI_FACE_SOAK and q_floor * PACK_W / 2 / d <= CORE["tau"] * CORE_F_SOAK:
                ar = 2 * tf * TW["rho"] + tc * CORE["rho"] + 2 * CORE_RESIN
                if floor is None or ar < floor[2]:
                    floor = (nf, tc, ar)
    m_floor = floor[2] * PACK_L * PACK_W
    return dict(P_down=P_down, M=M, V=V, A_bend=A_bend, A_launch=A_launch, n_cap=n_cap,
                n_web=n_web, m_caps=m_caps, m_webs=m_webs, floor=floor, m_floor=m_floor,
                s_allow=s_allow, m=m_caps + m_webs + m_floor, span=KEEL_SPAN, L=KEEL_L,
                sig_shoe_limit=sig_shoe_limit, sig_launch_limit=sig_launch_limit,
                fatigue_MS=FATIGUE_FRAC_CF * s_allow / sig_shoe_limit - 1)


FATIGUE_FRAC_CF = 0.60    # of static design at 1e4 cycles, R = 0.1, CF/epoxy — handbook class, ASSUMED
KEEL = keel_design()
KEEL_BAY_L_RV2 = BAY_L    # m, what rev 2 spanned the keel over (pd's whole pod bay) — printed for the record


def pack_aft_frame():
    """loft's 'pack aft (retention)' frame: a ring frame of FRAME_W developed
    width plus an inner bearing flange of RET_FLANGE_W the pack's aft face
    bears on at launch (the pack's inertia at the corner-peak rail g, AFT).
    The flange is a cantilever from the web with the load at mid-flange
    (M = q w/2, q = P / contact perimeter), QI twill on the soak allowable;
    the frame shears the load into the shell (q = P / 2 pi R) through a bond
    flange. It also takes the keel's aft end reaction in the down case."""
    P = P_PACK_LAUNCH
    q = P / PACK_CONTACT
    M_len = q * RET_FLANGE_W / 2
    t_req = math.sqrt(6 * M_len / SIG_QI_FACE_SOAK)
    n_pl = max(FRAME_PLIES, math.ceil(t_req / T_TW - 1e-9))
    t = n_pl * T_TW
    sig = 6 * M_len / t ** 2
    circ = 2 * math.pi * R_POD
    q_shell = max(P, KEEL["V"]) / circ
    m = circ * (FRAME_W + RET_FLANGE_W) * n_pl * TW["areal"]
    return dict(P=P, q=q, M_len=M_len, t_req=t_req, n_pl=n_pl, t=t, sig=sig,
                rf=SIG_QI_FACE_SOAK / sig, q_shell=q_shell, m=m)


PACK_AFT_FRAME = pack_aft_frame()


def shoe_hardpoint():
    """Layer 2's catapult shoe (N x M8 single shear) into the keel: bearing at
    the SOAK (the rail is where the sun is) with the attachment factor."""
    N, D = sd.N_SHOE_BOLT, sd.D_SHOE_BOLT
    P = P_SHOE
    brg0 = P / (N * D * sd.T_FITTING)
    rf0 = SIG_BRG_SOAK / brg0
    t_req = sd.SF_COMPOSITE_ATT * P / (N * D * SIG_BRG_SOAK)
    n_unit = len(STACK_QI)
    n_pl = max(n_unit, math.ceil(t_req / T_TW / n_unit - 1e-9) * n_unit)
    t = n_pl * T_TW
    side_w = (2 - 1) * P_OVER_D * D + 2 * E_OVER_D * D
    side_l = (math.ceil(N / 2) - 1) * P_OVER_D * D + 2 * E_OVER_D * D + 2 * RAMP * t
    m = side_w * side_l * t * TW["rho"]
    return dict(P=P, brg0=brg0, rf0=rf0, t_req=t_req, n_pl=n_pl, t=t, m=m, w=side_w, l=side_l)


SHOE_HP = shoe_hardpoint()


def pod_bending():
    """Pod bending and shear at the carry-through from what hangs on it: every
    mass item forward of the spar, and aft of it, that is not on the wing.
    Returns (M, Mf, Ma, n_case, V): the ultimate moment and the ultimate
    shear on the side that carries that moment."""
    wing_items = ("wing structure", "tail booms", "mast gimbals")
    Mf, Ma, Wf, Wa = 0.0, 0.0, 0.0, 0.0
    for name, m, x, z, _ in pd.MASS_ITEMS:
        if name.startswith(wing_items):
            continue
        if x < X_CT:
            Mf += m * (X_CT - x)
            Wf += m
        else:
            Ma += m * (x - X_CT)
            Wa += m
    n_case = max(N_LIMIT_POS, sd.N_CRASH_DOWN) * SF_ULT
    V = (Wf if Mf >= Ma else Wa) * G0 * n_case
    return max(Mf, Ma) * G0 * n_case, Mf, Ma, n_case, V


def pod_loads(M, V, P):
    """Face stress, axial and shear running loads in the pod wall at the
    carry-through: thin tube, I = pi R^3 t_faces, q_max = V / (pi R), both
    on the fraction of the section the cutouts leave."""
    I = math.pi * R_POD ** 3 * P["t_faces"] * POD_CUTOUT_FACTOR
    sig = M * R_POD / I
    return sig, sig * P["t_faces"], V / (math.pi * R_POD * POD_CUTOUT_FACTOR)


POD_PANEL_B = math.pi * R_POD / 2     # the flat bound's panel: a quarter circumference between frames


def pod_check(cand, M, V, s_face):
    """Both methods on one laminate. FLAT: the quarter-circumference flat
    panel between frames (the conservative bound, curvature not credited).
    CURVED: the bay between frames as an orthotropic/sandwich cylinder
    (SP-8007 with its knockdown) — the method the shell is SIZED on."""
    Pc = props(cand, "ETW soak")
    sig, Nx, Nxy = pod_loads(M, V, Pc)
    rf_flat, Ncr_flat, Scr_flat = buckling_rf(Nx, Nxy, SHELL_BAY_L, POD_PANEL_B, Pc, s_face)
    bay = curved_bay(Pc, R_POD, SHELL_BAY_L)
    cr = curved_rf(Nx, Nxy, bay, SHELL_BAY_L, POD_PANEL_B, Pc, s_face)
    return dict(cand=cand, sig=sig, Nx=Nx, Nxy=Nxy, rf_flat=rf_flat, Ncr_flat=Ncr_flat,
                Scr=Scr_flat, bay=bay, rf=cr["rf"], rf_buck=cr["rf_buck"], rf_str=cr["rf_str"],
                rf_wr=cr["rf_wr"], s_wr=Pc["s_wr"], areal=panel_areal(cand))


def pod_shell(M, V):
    """The lightest shell at or above the handling floor that closes on the
    CURVED method (face strength, wrinkling and the SP-8007 bay together),
    and — printed alongside — the lightest that would close on the FLAT
    bound. Returns (curved row, flat row, floor row); a row's rf < 1 means
    nothing in the candidate set closes on that method."""
    s_face = laminate_strength(ply_stack(TW, [0]), ENV_SOAK, "xc")[2]
    floor = panel_areal(POD_CAND_MIN)
    rows = [pod_check(c, M, V, s_face) for c in candidates()
            if c[1] > 0.0 and panel_areal(c) >= floor - 1e-12]
    first = rows[0]
    curved = next((r for r in rows if r["rf"] >= 1.0), first)
    flat = next((r for r in rows if r["rf_flat"] >= 1.0), first)
    return curved, flat, first, s_face, rows


def pod_rows(cand, area=None):
    """The pod row, ply-built, with the shell laid in `cand` on `area` (loft's
    pod by default) and the frames on loft's cut table: light ring frames,
    the pack-aft retention frame, the pack-fwd retention bulkhead, the two
    carry-through frames (inside the carry-through row)."""
    area = A_POD_WET if area is None else area
    rows = []
    rows.append((f"shell (loft's pod, {area:.3f} m^2, {cand_str(cand)})", area * panel_areal(cand)))
    circ = 2 * math.pi * R_POD
    light = [nm for nm, _x in LOFT_FRAMES if FRAME_KIND[nm] == "ring"]
    m_light = len(light) * circ * FRAME_W * FRAME_PLIES * TW["areal"]
    n_fr = len(light) + 1                                  # + the pack-aft retention frame
    rows.append((f"ring frames ({len(light)} x {FRAME_PLIES} ply on loft's stations + the pack-aft retention frame, "
                 f"{PACK_AFT_FRAME['n_pl']} ply)", m_light + PACK_AFT_FRAME["m"]))
    area_disc = math.pi * R_POD ** 2 * BULK_FILL
    rows.append((f"gimbal/pack bulkhead = loft's pack-fwd retention frame ({cand_bulk(GIMBAL_BULK)})",
                 area_disc * GIMBAL_BULK[2]))
    rows.append((f"pusher/motor bulkhead ({cand_bulk(MOTOR_BULK)})", area_disc * MOTOR_BULK[2]))
    ct_caps = 2 * cap_plies(0.0) * CAP_WIDTH * pd.D_POD_EQ * UD["areal"]
    ct_web = WEB_SCHED[0][1] * H_ROOT * pd.D_POD_EQ * TW["areal"]
    ct_frames = 2 * circ * FRAME_W * CT_FRAME_PLIES * TW["areal"]     # loft's two wing pick-up frames
    ct_pads = 4 * ROOT_FIT["m_pad"]
    rows.append(("wing carry-through (caps, web, 2 frames, 4 fitting pads)", ct_caps + ct_web + ct_frames + ct_pads))
    rows.append((f"catapult-shoe hardpoint ({SHOE_HP['n_pl']} plies QI pad)", SHOE_HP["m"]))
    perim = 2 * (PACK_L + PACK_W) + math.pi * pd.GIMBAL_D
    rows.append(("cutout doublers (pack hatch, gimbal well)", perim * DOUBLER_W * DOUBLER_PLIES * TW["areal"]))
    bond = (n_fr + 2) * circ * BOND_FLANGE_W + 2 * circ * BOND_FLANGE_W + 2 * pd.L_POD * LE_TE_JOINT_W
    rows.append((f"adhesive ({bond:.2f} m^2)", bond * ADH_AREAL))
    rows.append(("paint", area * PAINT_KG_M2))
    return rows, n_fr


def pod_design():
    M, Mf, Ma, n_case, V = pod_bending()
    cv, fl, f0, s_face, table = pod_shell(M, V)
    rows, n_fr = pod_rows(cv["cand"])
    rows_flat, _ = pod_rows(fl["cand"])
    rows_pd, _ = pod_rows(cv["cand"], A_POD_WET_PD)
    return dict(M=M, Mf=Mf, Ma=Ma, n_case=n_case, V=V, sig=cv["sig"], s_face=s_face, rf=cv["rf"],
                rows=rows, cand=cv["cand"], curved=cv, flat=fl, floor=f0, m_pd_area=sum(v for _, v in rows_pd),
                cand_floor=f0["cand"], sig_floor=f0["sig"], rf_floor=f0["rf"], rf_floor_flat=f0["rf_flat"],
                cand_flat=fl["cand"], rf_flat_laid=cv["rf_flat"], m_flat=sum(v for _, v in rows_flat),
                table=table, n_fr=n_fr, m=sum(v for _, v in rows))


def cand_bulk(b):
    return f"{b[0]}+{b[0]} ply QI / {b[1]*1000:.0f} mm PMI"


POD = pod_design()
POD_CAND = POD["cand"]    # the shell laid: sized on the CURVED bay (SP-8007), at or above the handling floor
POD_CAND_FLAT = POD["cand_flat"]    # what the flat-panel bound would lay (printed, not built)
M_POD_SHELL_SIZED = A_POD_WET * (panel_areal(POD_CAND) - panel_areal(POD_CAND_MIN))   # kg the load sizing adds
M_POD_LAM = POD["m"]
M_POD_LAM_FLAT = POD["m_flat"]      # kg, the pod row had the flat bound sized the shell
M_POD_CURVATURE_CREDIT = M_POD_LAM_FLAT - M_POD_LAM   # kg the curved method releases
POD_SHELL_KG_M2 = panel_areal(POD_CAND)               # kg/m^2 of the shell laid (paint excluded)
POD_GAMMA = POD["curved"]["bay"]["gamma"]             # SP-8007 knockdown on the laid shell
POD_RF_CURVED = POD["rf"]
POD_RF_FLAT_LAID = POD["rf_flat_laid"]                # the flat bound's RF on the SAME (laid) laminate


def pod_binding(r):
    """Which criterion sets the RF of a pod-check row."""
    return min((r["rf_buck"], "core crimp N=S" if r["bay"]["V"] >= 1.0 else "SP-8007 bay"),
               (r["rf_str"], "face strength"), (r["rf_wr"], "wrinkling"))[1]
M_KEEL_LAM = KEEL["m"]
PACK_ROW_L1 = pd.STRUCT_PACK_FRAC * pd.PACK_MASS
M_POD_LAM_PD_AREA = POD["m_pd_area"]                   # kg, the same laminate on layer 1's handbook area (rev 2's row)
M_POD_AREA_DELTA = M_POD_LAM - M_POD_LAM_PD_AREA       # kg the real pod's larger wetted area adds
POD_ROW_VS_PD = M_POD_LAM - pd.POD_MASS                # kg against the snapshot pd (and mass) carry
M_PACK_FWD_BULK_LAM = _row(POD["rows"], "gimbal/pack bulkhead")   # inside M_POD_LAM
M_PACK_AFT_FRAME_LAM = PACK_AFT_FRAME["m"]                       # inside M_POD_LAM ('ring frames' row)
M_RETENTION_FRAMES_LAM = M_PACK_FWD_BULK_LAM + M_PACK_AFT_FRAME_LAM
# THE RETENTION MASS SPLIT (A-8/A-9) — read ONE number each:
#   keel beams + floor  -> lam.M_KEEL_LAM: NOT in the pod row. install carries it
#                          (imported) in install.PACK_STRUCT_MASS, the 'pack mounting'
#                          row, beside its own hardware install.M_PACK_HARDWARE.
#   retention frames    -> lam.M_RETENTION_FRAMES_LAM: INSIDE lam.M_POD_LAM (the pod
#                          row); never add them to the mounting row.
RETENTION_SPLIT = dict(keel_lam=M_KEEL_LAM, frames_lam_in_pod_row=M_RETENTION_FRAMES_LAM,
                       pack_fwd_bulkhead=M_PACK_FWD_BULK_LAM, pack_aft_frame=M_PACK_AFT_FRAME_LAM)


def pod_report():
    say()
    say("=" * 88)
    say("4. POD — shell, frames, the pack keel, the bulkheads that take the crash, the hardpoints")
    say("=" * 88)
    para(f"  the pod: {pd.L_POD:.2f} m x {pd.D_POD_EQ*1000:.0f} mm equivalent (pd). The shell is laid on LOFT's lofted "
          f"pod, {A_POD_WET:.3f} m^2 = pi D L x {LOFT_POD_WET_FRAC:.4f} (the fraction CITED from fischer26e_loft.py, "
          f"SWET['pod'], as a snapshot: loft -> install -> lam forbids the import), not layer 1's handbook "
          f"{A_POD_WET_PD:.3f} m^2 (pi D L x {A_POD_WET_PD_FRAC:.4f}, recovered from pd.drag_polar): "
          f"{A_POD_WET / A_POD_WET_PD - 1:+.1%} of area, the turret bulge and the section loft draws (A-10). "
          + (f"loft is loaded in this run: live fraction {LOFT_LIVE_FRAC:.4f} "
             f"({'agrees' if abs(LOFT_LIVE_FRAC / LOFT_POD_WET_FRAC - 1) < 0.02 else 'DISAGREES — re-cite'})."
             if LOFT_LIVE_FRAC is not None else "loft is not loaded in this run: the snapshot stands.")
         + f" " f"  pack block {PACK_L*1000:.0f} x {PACK_W*1000:.0f} x {PACK_H*1000:.0f} mm between loft's retention "
          f"frames {KEEL_SPAN*1000:.0f} mm apart (x {X_RET_FWD:.3f} .. {X_RET_AFT:.3f} m). All pod loads are rail/ground "
          f"loads: SOAK allowables.")
    say(f"  FRAMES on loft's cut table ({len(LOFT_FRAMES)} stations, CITED fischer26e_loft.py FRAMES):")
    for nm, x in LOFT_FRAMES:
        say(f"    x {x:6.3f} m  {nm:24s}{FRAME_KIND[nm]}")
    say(f"    bays {min(b[2] for b in _BAYS)*1000:.0f}..{SHELL_BAY_L*1000:.0f} mm; the shell is checked on the longest "
          f"({SHELL_BAY[0]} -> {SHELL_BAY[1]}) with the carry-through loads (conservative: the two need not coincide)")
    pl = PACK_LOADS
    say(f"  THE PACK LOAD SET (one set for every pack laminate; `install` reads it):")
    say(f"    (1) forward crash, USAR.561 {sd.N_CRASH_FWD:.0f} g x {SF_ULT} on {pd.PACK_MASS:.2f} kg = "
          f"{pl['P_crash_fwd']/1000:.2f} kN -> the pack-fwd retention bulkhead")
    say(f"    (2) down, {N_DOWN_ULT:.2f} g ultimate = max(flight {N_LIMIT_POS:.2f}, crash {sd.N_CRASH_DOWN:.1f}) x "
          f"{SF_ULT} ({N_DOWN_CASE} governs) = {pl['P_down']/1000:.2f} kN -> keel + floor")
    say(f"    (3) catapult shoe at the hot-high corner PEAK, {A_RAIL:.3f} g (sd 4b; rev 2 used the sea-level mean "
          f"{A_RAIL_MEAN_SL:.3f} g): {P_SHOE/1000:.2f} kN")
    say(f"        on the aircraft through the shoe into the keel caps; the pack's share {P_PACK_LAUNCH:.0f} N AFT on the "
          f"pack-aft frame ({P_PACK_LAUNCH_LIMIT:.0f} N limit, every launch)")
    say(f"  SHELL: bending and shear at the carry-through (x {X_CT:.3f} m) from the pod's own items at "
          f"{POD['n_case']:.2f} g ultimate:")
    cv, fl, f0 = POD["curved"], POD["flat"], POD["floor"]
    bay = cv["bay"]
    para(f"    forward {POD['Mf']*G0*POD['n_case']:.0f} Nm, aft {POD['Ma']*G0*POD['n_case']:.0f} Nm, shear "
          f"{POD['V']:.0f} N, {POD_CUTOUT_FACTOR:.0%} of the section left by the cutouts: Nx "
          f"{cv['Nx']/1000:.1f} kN/m at the crown, q {cv['Nxy']/1000:.1f} kN/m at the neutral axis (both taken "
          f"on the same bay). METHOD (R-LAM-16 validates it): the {SHELL_BAY_L*1000:.0f} mm bay between two of "
          f"loft's frames is an orthotropic sandwich CYLINDER of R {R_POD*1000:.1f} mm (pd.D_POD_EQ) — Donnell's "
          f"equations on lam's ABD, min over m axial half-waves and n circumferential waves (NASA SP-8007), "
          f"knocked down by SP-8007's axial gamma = 1 - {SP8007_KD_AX} (1 - e^-phi), phi = sqrt(R / "
          f"(D11 D22/E11 E22)^(1/4)) / {SP8007_PHI_ORTHO}, then SP-8007's sandwich reduction (V = gamma Ncl / 2S; "
          f"N = gamma Ncl (1 - V/2), or N = S, shear crimping, for V >= 1); shear on the flat Seydel value "
          f"(curvature NOT credited in shear), interaction Rc + Rs^2 = 1 (Bruhn C9); face strength and "
          f"wrinkling cap it exactly as before. The bending knockdown ({bay['gamma_bend']:.3f} on the laid "
          f"wall, against {bay['gamma']:.3f} axial) is not credited: the cutouts break the ring.")
    para(f"    VALIDITY: Batdorf Z = L^2 sqrt(1-nu^2)/(R t_eq) {bay['Z']:.1f} on the laid wall "
          f"({'> 1: the curvature governs, not the plate' if bay['Z'] > 1.0 else '<= 1: the bay is plate-like'}); "
          f"R/t_eq {bay['R_t']:.1f} (t_eq = sqrt(12) (D11 D22/E11 E22)^(1/4) = {bay['t_eq']*1000:.1f} mm) is a "
          f"THICK wall, below the R/t band SP-8007's knockdown curve was drawn through; there the fit tends to 1 "
          f"and the band is extrapolated. At the design point V = {bay['V']:.2f}"
          + (f" >= 1: the allowable is the core's shear-crimping load S = G_c d^2/t_c "
             f"({bay['Ncr']/1000:.1f} kN/m), independent of gamma — the knockdown does not set the margin"
             if bay['V'] >= 1.0 else f" < 1: gamma sets the allowable ({bay['Ncr']/1000:.1f} kN/m)") + ".")
    say(f"  {'shell':20s}{'kg/m^2':>7s}{'Ncr flat':>9s}{'gamma':>6s}{'Ncl cyl':>9s}{'Ncr cyl':>9s}"
          f"{'RF fl':>7s}{'RF cv':>7s}   curved binds")
    say(f"  {'':20s}{'':>7s}{'kN/m':>9s}{'':>6s}{'kN/m':>9s}{'kN/m':>9s}")
    for r in POD["table"]:
        if r["areal"] > max(fl["areal"], cv["areal"]) + 1e-12:
            continue
        mark = ("*" if r["cand"] == POD_CAND else "") + ("f" if r["cand"] == POD_CAND_FLAT else "")
        say(f"  {cand_str(r['cand']):20s}{r['areal']:7.3f}{r['Ncr_flat']/1000:9.1f}{r['bay']['gamma']:6.3f}"
              f"{r['bay']['Ncl']/1000:9.1f}{r['bay']['Ncr']/1000:9.1f}{r['rf_flat']:7.2f}{r['rf']:7.2f} "
              f"{mark:2s}{pod_binding(r)}")
    say("  (* laid on the curved method, f what the flat bound would lay; kN/m ultimate running loads)")
    lighter = [r for r in POD["table"] if r["areal"] < cv["areal"] - 1e-12]
    near = max(lighter, key=lambda r: r["rf"]) if lighter else None
    para(f"    -> the handling floor {cand_str(POD_CAND_MIN)} carries {f0['sig']/1e6:.1f} MPa in its faces "
          f"(allow {POD['s_face']/1e6:.0f}, wrinkling {f0['s_wr']/1e6:.0f}): RF {f0['rf']:.2f} curved, "
          f"{f0['rf_flat']:.2f} flat, bound by {pod_binding(f0)}. "
          + (f"The shell is the handling floor." if POD_CAND == POD_CAND_MIN else
             f"The shell is LOAD-SIZED on the curved method at {cand_str(POD_CAND)} ({cv['sig']/1e6:.1f} MPa, RF "
             f"{cv['rf']:.2f}{'' if cv['rf'] >= 1.0 else ' — NOTHING in the candidate set closes'}, bound by "
             f"{pod_binding(cv)}); the flat bound would lay {cand_str(POD_CAND_FLAT)} (RF {fl['rf_flat']:.2f}) and "
             f"gives the laid shell RF {cv['rf_flat']:.2f}. Curvature releases {M_POD_CURVATURE_CREDIT:.3f} kg "
             f"({M_POD_LAM_FLAT:.3f} -> {M_POD_LAM:.3f} kg on the pod row).")
          + (f" What still binds below it: {cand_str(near['cand'])} ({near['areal']:.3f} kg/m^2, "
             f"{A_POD_WET * (cv['areal'] - near['areal']):.2f} kg lighter) reaches RF {near['rf']:.2f} on "
             f"{pod_binding(near)} — not the shell's curvature but the +/-45 twill face on the "
             f"{CORE['rho']:.0f} kg/m^3 core at the soak: face wrinkling and the core's shear stiffness S "
             f"set this pod, and a stiffer core or a 0/90 face is what would release it (R-LAM-16)."
             if near is not None and near["rf"] < 1.0 else ""))
    kl = KEEL
    say(f"  PACK KEEL (R-SD-PACK-1 closes here): two beams {KEEL_H*1000:.0f} mm deep spanning loft's retention frames "
          f"{KEEL_SPAN*1000:.0f} mm, laid {KEEL_L*1000:.0f} mm")
    para(f"    (rev 2 spanned layer 1's whole {KEEL_BAY_L_RV2*1000:.0f} mm pod bay, which is why it weighed 8x install's "
          f"keel: A-8)"
         f"\n" f"    down {kl['P_down']/1000:.2f} kN over {min(PACK_L, KEEL_SPAN)*1000:.0f} mm: M {kl['M']:.0f} Nm, cap "
          f"{kl['A_bend']*1e6:.1f} mm^2 per cap"
         f"\n" f"    launch {A_RAIL:.2f} g x {SF_ULT} on the aircraft = {P_SHOE/1000:.2f} kN through four keel caps: "
          f"{kl['A_launch']*1e6:.1f} mm^2 per cap"
         f"\n" f"    -> {kl['n_cap']} UD plies x {KEEL_CAP_W*1000:.0f} mm per cap (on {kl['s_allow']/1e6:.0f} MPa soak), "
          f"webs {kl['n_web']} plies +/-45; floor {kl['floor'][0]}+{kl['floor'][0]} QI on "
          f"{kl['floor'][1]*1000:.0f} mm PMI"
         f"\n" f"    shoe fatigue: {P_SHOE/SF_ULT:.0f} N limit every launch = {kl['sig_shoe_limit']/1e6:.1f} MPa in the caps vs "
          f"{FATIGUE_FRAC_CF:.0%} x {kl['s_allow']/1e6:.0f} (ASSUMED threshold) -> MS {kl['fatigue_MS']:+.1f}; the coupon "
          f"is R-INSTALL-7"
         f"\n" f"    keel + floor {M_KEEL_LAM:.3f} kg against layer 1's 'pack mounting + crash retention' "
          f"{PACK_ROW_L1:.3f} kg ({pd.STRUCT_PACK_FRAC:.0%} of the pack): this is lam's share of that row; install adds "
          f"its hardware (rails, straps, latches) and publishes the row")
    pf = PACK_AFT_FRAME
    say(f"  PACK-AFT RETENTION FRAME (loft's 'pack aft (retention)'): the pack's launch inertia {pf['P']:.0f} N AFT on "
          f"{PACK_CONTACT*1000:.0f} mm of flange")
    para(f"    = {pf['q']/1000:.2f} kN/m; {RET_FLANGE_W*1000:.0f} mm bearing flange (ASSUMED) as a cantilever needs "
          f"{pf['t_req']*1000:.2f} mm -> {pf['n_pl']} plies QI twill ({pf['t']*1000:.2f} mm), {pf['sig']/1e6:.0f} MPa vs "
          f"{SIG_QI_FACE_SOAK/1e6:.0f} soak -> RF {pf['rf']:.2f}; shell shear flow {pf['q_shell']/1000:.2f} kN/m into the "
          f"bond (section 6); {pf['m']:.3f} kg")
    say(f"  RETENTION MASS SPLIT: keel + floor {M_KEEL_LAM:.3f} kg (lam, carried in install's mounting row); retention "
          f"frames {M_RETENTION_FRAMES_LAM:.3f} kg (lam, inside the pod row)")
    gb, mb = GIMBAL_BULK, MOTOR_BULK
    say(f"  GIMBAL/PACK BULKHEAD: {sd.N_CRASH_FWD:.0f} g x {SF_ULT} forward on the pack = {P_PACK_CRASH/1000:.2f} kN "
          f"over a {R0_PACK*1000:.0f} mm equivalent radius (the pack face)")
    para(f"    SS disc (Roark): M {gb[5]:.0f} Nm/m -> {cand_bulk(gb)}, face {gb[3]/1e6:.0f} MPa "
          f"(allow {SIG_QI_FACE_SOAK/1e6:.0f}), core {gb[4]/1e6:.2f} MPa (allow {CORE['tau']*CORE_F_SOAK/1e6:.2f} soaked)"
         f"\n" f"    the turret's airbag landing (layer 2 4e) {P_GIMBAL_LAND:.0f} N is {P_GIMBAL_LAND/P_PACK_CRASH:.0%} "
          f"of the pack case on the same frame")
    say(f"  PUSHER BULKHEAD: {sd.N_CRASH_FWD:.0f} g x {SF_ULT} on {M_MOTOR_GROUP:.2f} kg motor+prop+mount = "
          f"{P_MOTOR_CRASH:.0f} N on a {MOTOR_R0*1000:.0f} mm bolt circle -> {cand_bulk(mb)}")
    sh = SHOE_HP
    say(f"  CATAPULT SHOE (layer 2: {sd.N_SHOE_BOLT} x M{sd.D_SHOE_BOLT*1000:.0f} single shear, {sh['P']/1000:.2f} kN): on "
          f"layer 2's {sd.T_FITTING*1000:.1f} mm bearing {sh['brg0']/1e6:.0f} MPa")
    say(f"    vs {SIG_BRG_SOAK/1e6:.0f} soak -> RF {sh['rf0']:.2f} against x{sd.SF_COMPOSITE_ATT} -> "
          f"{'MET' if sh['rf0'] >= sd.SF_COMPOSITE_ATT else 'FAILED'}; needs {sh['t_req']*1000:.2f} mm -> "
          f"{sh['n_pl']} plies QI = {sh['t']*1000:.2f} mm ({'thicker than' if sh['t'] > sd.T_FITTING else 'within'} "
          f"layer 2's T_FITTING)")
    say(f"  POD MASS, ply-built:")
    for nm, v in POD["rows"]:
        say(f"    {nm:58s}{v:7.3f} kg")
    say(f"    {'POD ROW (loft area)':58s}{M_POD_LAM:7.3f} kg")
    say(f"    the same laminate on layer 1's handbook {A_POD_WET_PD:.3f} m^2: {M_POD_LAM_PD_AREA:.3f} kg -> the real pod "
          f"adds {M_POD_AREA_DELTA:+.3f} kg")
    say(f"    against layer 1 'fuselage pod' {pd.POD_MASS:.3f} kg (the snapshot `mass` composes) -> {POD_ROW_VS_PD:+.3f} kg")


# ─────────────────────────────────────────────── 10. bonded joints (method)
ADH_NAME = "toughened two-part epoxy paste, room-temperature cure (class: Loctite EA 9394)"
ADH_TAU_RTD = 25e6        # Pa, lap-shear class mean on prepared carbon — ASSUMED (TDS class, R-LAM-8)
ADH_G = 1.0 * PA_PER_GPA             # Pa adhesive shear modulus — ASSUMED class
ADH_TG_DRY = 100.0        # C, the paste's dry Tg — ASSUMED class (R-LAM-8 measures it)
CV_ADH = 0.12             # ASSUMED, bonded-joint scatter
HART_SMITH_TROUGH = 6.0   # elastic trough of 6/lambda added to the plastic zones — Hart-Smith, NASA CR-112236


def adhesive_allow(T_c, wet=True):
    return ADH_TAU_RTD * (1.0 - K_B * CV_ADH) * min(chamis_factor(T_c, ADH_TG_DRY, wet), 1.0)


ADH_FLIGHT = adhesive_allow(T_DESIGN_FLIGHT)
ADH_SOAK = adhesive_allow(T_DESIGN_HOT)


def bonded_overlap(q, Et1, Et2, tau_allow, t_a=ADH_T, G_a=ADH_G):
    """Balanced-lap shear lag: lambda^2 = (G_a/t_a)(1/Et1 + 1/Et2); design
    overlap l = q/tau + 6/lambda (Hart-Smith); elastic peak on that overlap
    by Volkersen, (lambda l/2) coth(lambda l/2) x average. q in N/m of joint
    width. Returns (l, lambda, tau_avg, tau_peak_elastic)."""
    lam = math.sqrt(G_a / t_a * (1.0 / Et1 + 1.0 / Et2))
    l = q / tau_allow + HART_SMITH_TROUGH / lam
    tau_avg = q / l
    x = lam * l / 2
    peak = tau_avg * x / math.tanh(x)
    return l, lam, tau_avg, peak


# ─────────────────────────────────────────────── 11. booms and tails
BOOM_L = sd.boom_sizing(sd.tail_load_ult()[0] / 2)["L"]
BOOM_SD = sd.boom_sizing(sd.tail_load_ult()[0] / 2)
P_TAIL_ULT, L_GUST_T, L_TRIM_T = sd.tail_load_ult()
R_BOOM = sd.BOOM_OD / 2
EI_BOOM_REQ = sd.E_TUBE * BOOM_SD["I"]                      # hold layer 2's (and `flutter`'s) bending mode
J_BOOM_SD = 2 * BOOM_SD["I"]
GJ_ACCEPT_FRAC = 1.0 - K_B * CV_MATRIX                      # a measured GJ must reach the B-basis of the prediction
BOOM_K_MIN = 1            # woven +/-45 layers each side, at least: the WOUND tube is adopted (v1 cross-audit
#                           A-36: a pultruded all-0 tube's matrix-dominated G is below what the tail-on-booms
#                           flutter case needs; `flutter` judges the tube laid here and publishes the G it needs)
BOOM_V1 = (1, 6)          # the v1 adopted stack [45w]1 [0]6 — CITED fischer26e_lam v1 / cross-audit A-36
BOOM_PAIRS = [0, 1, 2, 3]  # woven +/-45 plies each side of the 0s
BOOM_ZEROS = list(range(2, 21))


def sp8007_gamma(R, t):
    """NASA SP-8007 knockdown for an isotropic-wall cylinder in bending:
    1 - 0.731 (1 - e^-phi), phi = sqrt(R/t)/16 (the constants of section 5)."""
    phi = math.sqrt(R / t) / SP8007_PHI_ISO
    return 1.0 - SP8007_KD_BEND * (1.0 - math.exp(-phi))


def boom_stack(k, m):
    """k woven prepreg plies at 45 (each a +/-45 layer) outside, m UD 0s inside, symmetric."""
    return ply_stack(PPTW, [45] * k) + ply_stack(PP, [0] * m) + ply_stack(PPTW, [45] * k)


def boom_check(k, m):
    st = boom_stack(k, m)
    lm = laminate(st)
    c = lam_constants(lm)
    t = lm["h"]
    ri = R_BOOM - t
    I = math.pi / 4 * (R_BOOM ** 4 - ri ** 4)
    J = 2 * I
    sig = BOOM_SD["M"] * R_BOOM / I
    s_allow = min(laminate_strength(st, ENV_WING, "xc")[2], laminate_strength(st, ENV_WING, "xt")[2],
                  laminate_strength(st, ENV_SETS["CTD"], "xc")[2])
    g = sp8007_gamma(R_BOOM, t)
    lmh = lam_at(st, ENV_WING)
    ch = lam_constants(lmh)
    s_buck = g * math.sqrt(ch["Ex"] * ch["Ey"]) * t / (R_BOOM * math.sqrt(3 * (1 - c["nuxy"] ** 2)))
    ti = thermal_index(st, DT_COLD, ENV_SETS["CTD"])
    ok_s = sig <= min(s_allow, s_buck)
    ok_e = c["Ex"] * I >= EI_BOOM_REQ
    ok_g = k >= BOOM_K_MIN
    mass = math.pi * (R_BOOM ** 2 - ri ** 2) * BOOM_L * PP["rho"]
    return dict(k=k, m=m, t=t, I=I, J=J, Ex=c["Ex"], Gxy=c["Gxy"], sig=sig, s_allow=s_allow,
                s_buck=s_buck, gamma=g, ok=ok_s and ok_e and ok_g, ok_s=ok_s, ok_e=ok_e, ok_g=ok_g,
                mass=mass, ti=ti)


def boom_design():
    rows = [boom_check(k, m) for k in BOOM_PAIRS for m in BOOM_ZEROS]
    good = [r for r in rows if r["ok"]]
    best = min(good, key=lambda r: r["mass"]) if good else None
    pult = min((r for r in rows if r["k"] == 0 and r["ok_s"] and r["ok_e"]), key=lambda r: r["mass"])
    return best, pult


BOOM, BOOM_PULT = boom_design()
BOOM_V1_CHECK = boom_check(*BOOM_V1)       # the v1 tube on this aircraft's boom loads
GJ_BOOM_REQ = BOOM["Gxy"] * BOOM["J"] * GJ_ACCEPT_FRAC if BOOM else 0.0   # R-LAM-10 acceptance floor
G_TUBE_LAM = BOOM["Gxy"] if BOOM else BOOM_PULT["Gxy"]                  # Pa, the tube's shear modulus (`flutter`)


def boom_socket():
    """Boom into its wing socket: the root moment as a running axial load at
    the extreme fibre, M/(pi R^2), passed through a bonded sleeve."""
    q = BOOM_SD["M"] / (math.pi * R_BOOM ** 2)
    Et_tube = BOOM["Ex"] * BOOM["t"]
    Et_sleeve = C_QI["Ex"] * ROOT_FIT["t"]
    l, lam, tav, pk = bonded_overlap(q, Et_tube, Et_sleeve, ADH_FLIGHT)
    m_sleeve = 2 * math.pi * (R_BOOM + ROOT_FIT["t"] / 2) * l * ROOT_FIT["t"] * TW["rho"]
    return dict(q=q, l=l, lam=lam, tav=tav, pk=pk, m=m_sleeve)


BOOM_SOCKET = boom_socket()
TAIL_RIBS = 5             # h-tail ribs: 2 at the booms, centre, 2 at the elevator horns — ASSUMED
TAIL_CAP_W = 0.020        # m — ASSUMED
TAIL_CAND_MIN = (1, 1.0e-3)
TAIL_CAP_END_FRAC = 0.5   # tail caps taper linearly to half at the ends — ASSUMED
TAIL_POST_FRAC = 0.5      # a tail-post sleeve against a boom socket (it carries shear, not the root moment) — ASSUMED
ENV_TAIL = ENV_WING


def a_fin():
    """Fin lift slope, layer 2's formula on layer 1's section and AR."""
    return pd.A0_2D * pd.AR_VT / (pd.AR_VT + 2 * (pd.AR_VT + 4) / (pd.AR_VT + 2))


def tail_surface(span, chord, P_ult, simply_supported, tc=pd.TC_TAIL, n_ribs=TAIL_RIBS):
    """A tail surface as a beam: caps by the ultimate moment, skin by
    buckling at the rib pitch, same candidates and rules as the wing."""
    M = P_ult * span / 8.0 if simply_supported else P_ult * span * 4 / (3 * math.pi)
    h = 2 * yt(X_CAP, tc) * chord
    A = M / (h * SIG_C_CAP)
    n_cap = max(N_CAP_MIN, math.ceil(A / (TAIL_CAP_W * T_UD) - 1e-9))
    a = span / (n_ribs - 1)
    b = (X_REAR_WEB - X_FRONT_WEB) * chord
    chosen = None
    for cand in candidates():
        if cand[1] <= 0.0 and cand[0] < MIN_MONO_PLIES:
            continue
        if panel_areal(cand) < panel_areal(TAIL_CAND_MIN) - 1e-12:
            continue
        P = props(cand)
        EI = (E_UD_LAM * 2 * n_cap * TAIL_CAP_W * T_UD + P["E_restr"] * 2 * b * P["t_faces"]) * (h / 2) ** 2
        eps = M * (h / 2) / EI
        rf = buckling_rf(P["E_restr"] * P["t_faces"] * eps, 0.0, a, b, P, SIG_C_SKIN)[0]
        if rf >= 1.0:
            chosen = (cand, rf)
            break
    arc_full = 2 * arc_upper(0.0, 1.0, tc)
    frac_fixed = arc_upper(0.0, 1.0 - pd.FRAC_ELEVATOR_C, tc) * 2
    skin = span * chord * frac_fixed * panel_areal(chosen[0])
    surf = span * chord * (arc_full - frac_fixed) * panel_areal((AIL_FACE_PLIES, AIL_CORE_T))
    caps = 2 * n_cap * TAIL_CAP_W * T_UD * span * UD["rho"] * (1 + TAIL_CAP_END_FRAC) / 2
    web = 2 * sd.MIN_WEB_PLIES * (h + 2 * BOND_FLANGE_W) * span * TW["areal"]
    ribs = n_ribs * AREA_FACTOR * tc * chord ** 2 * (2 * RIB_FACE_PLIES * TW["areal"] + RIB_CORE_T * CORE["rho"]
                                                     + 2 * CORE_RESIN)
    hinge = AIL_HINGE_KG_M * span
    paint = span * chord * arc_full * PAINT_KG_M2
    bond = (4 * span * BOND_FLANGE_W + n_ribs * arc_full * chord * BOND_FLANGE_W) * ADH_AREAL
    m = skin + surf + caps + web + ribs + hinge + paint + bond
    return dict(M=M, h=h, n_cap=n_cap, a=a, cand=chosen[0], rf=chosen[1], m=m, skin=skin, surf=surf,
                caps=caps, web=web, ribs=ribs, other=hinge + paint + bond)


HT = tail_surface(pd.BOOM_SPACING, pd.C_HT, P_TAIL_ULT, True)
_Q_VCMAX = 0.5 * RHO_SL * V_CMAX ** 2
P_FIN_ULT = SF_ULT * _Q_VCMAX * pd.S_VT * a_fin() * (sd.UDE_VC / V_CMAX) * pd.ETA_TAIL
VT = tail_surface(pd.B_VT, pd.C_VT, P_FIN_ULT, False, n_ribs=3)
# elevator and rudders: the moving part of each surface (sandwich skins aft of
# the hinge at mid surface chord, the hinge on the line) and its static balance
M_ELEV = HT["surf"] + AIL_HINGE_KG_M * pd.BOOM_SPACING
ELEV_STATIC_MOMENT = HT["surf"] * 0.5 * pd.FRAC_ELEVATOR_C * pd.C_HT
M_BAL_ELEV = ELEV_STATIC_MOMENT / L_HORN
M_RUDDER_EACH = VT["surf"] + AIL_HINGE_KG_M * pd.B_VT
RUDD_STATIC_MOMENT = VT["surf"] * 0.5 * pd.FRAC_RUDDER_C * pd.C_VT
M_BAL_RUDD_EACH = RUDD_STATIC_MOMENT / L_HORN
M_FIN_EACH = VT["m"] - M_RUDDER_EACH         # the fixed fin, everything but the rudder and its hinge
M_BAL_TAIL = M_BAL_ELEV + 2 * M_BAL_RUDD_EACH
M_BALANCE_TOTAL = M_BAL_AIL + M_BAL_TAIL


def tail_line_members():
    """The h-tail between the booms per unit span (uniform: the caps' taper
    is averaged): [(name, kg/m, x/c, chordwise extent / c)] for `flutter`."""
    sp = pd.BOOM_SPACING
    xh = 1.0 - pd.FRAC_ELEVATOR_C
    hinge = AIL_HINGE_KG_M * sp
    return [("fixed skins", HT["skin"] / sp, 0.5 * xh, xh),
            ("elevator skins", HT["surf"] / sp, 1.0 - 0.5 * pd.FRAC_ELEVATOR_C, pd.FRAC_ELEVATOR_C),
            ("elevator hinge", hinge / sp, xh, 0.0),
            ("caps", HT["caps"] / sp, X_CAP, 0.0),
            ("webs", HT["web"] / sp, 0.5 * (X_FRONT_WEB + X_REAR_WEB), 0.0),
            ("ribs", HT["ribs"] / sp, X_RIB_CG, 1.0),
            ("paint + adhesive", (HT["other"] - hinge) / sp, 0.5, 1.0)]


def tail_section_stiffness(d=None, chord=None, tc=pd.TC_TAIL, E_skin=None):
    """EI and GJ of a tail surface as laid (RTD): caps at their mean area
    (they taper to TAIL_CAP_END_FRAC at the ends), the box skin's faces at
    E_skin (free by default), two minimum-gauge webs; Bredt on the cell."""
    d = HT if d is None else d
    chord = pd.C_HT if chord is None else chord
    cand = d["cand"]
    t_f = (cand[0] if cand[1] <= 0 else 2 * cand[0]) * TW["t"]
    E_s = E_WEB_FREE if E_skin is None else E_skin
    h = d["h"]
    w = (X_REAR_WEB - X_FRONT_WEB) * chord
    A = d["n_cap"] * TAIL_CAP_W * T_UD * (1 + TAIL_CAP_END_FRAC) / 2
    t_w = sd.MIN_WEB_PLIES * TW["t"]
    EI = (E_UD_LAM * 2 * A + E_s * 2 * w * t_f) * (h / 2) ** 2 \
        + E_WEB_FREE * t_w * ((h * DEPTH_FRONT) ** 3 + (h * DEPTH_REAR) ** 3) / 12
    arc = arc_upper(X_FRONT_WEB, X_REAR_WEB, tc)
    path = 2 * arc * chord / (G_WEB_LAM * t_f) + h * (DEPTH_FRONT + DEPTH_REAR) / (G_WEB_LAM * t_w)
    GJ = 4 * (CELL_AREA_FACTOR * h * chord) ** 2 / path
    return dict(EI=EI, GJ=GJ, h=h, w=w, t_faces=t_f, A_cap=A)


TAIL_ROWS = [("h-tail + elevator (between the booms)", HT["m"]),
             ("fins + rudders (2)", 2 * VT["m"]),
             (f"booms (2), {'none closes' if BOOM is None else 'roll-wrapped prepreg'}",
              2 * (BOOM["mass"] if BOOM else BOOM_PULT["mass"])),
             ("boom sockets (2 bonded QI sleeves)", 2 * BOOM_SOCKET["m"]),
             ("tail posts (2)", 2 * BOOM_SOCKET["m"] * TAIL_POST_FRAC),
             ("boom paint", 2 * math.pi * sd.BOOM_OD * BOOM_L * PAINT_KG_M2)]
M_TAIL_LAM = sum(v for _, v in TAIL_ROWS)
M_TAIL_ROW = M_TAIL_LAM + M_BAL_TAIL
TAIL_ROW_NAME_L1, TAIL_ROW_L1 = [(r[0], r[1]) for r in pd.MASS_ITEMS if r[0].startswith("tail booms")][0]
BOOM_TAIL_KG_M2_LAM = M_TAIL_ROW / (pd.S_HT + 2 * pd.S_VT)


def tail_report():
    say()
    say("=" * 88)
    say("5. BOOMS AND TAILS — the boom as a laminate, R-FLUT-BOOM-G, the surfaces, the mass")
    say("=" * 88)
    para(f"  layer 2's boom: {sd.BOOM_OD*1000:.0f} mm OD, {BOOM_L:.2f} m cantilever, ultimate root moment "
          f"{BOOM_SD['M']:.0f} Nm; wall {BOOM_SD['t']*1000:.2f} mm on E {sd.E_TUBE/PA_PER_GPA:.0f} GPa"
         f"\n" f"  requirements on the tube: sigma <= first-ply (ETW flight, CTD) and <= SP-8007 "
          f"shell buckling;")
    say(f"  EI >= layer 2's {EI_BOOM_REQ:,.0f} Nm^2 (the tube layer 2 sized on these loads); WOUND: at least "
          f"{BOOM_K_MIN} woven +/-45 layer a side")
    para(f"  (the wound tube is ADOPTED — v1 cross-audit A-36: a pultruded tube's matrix-dominated G is the weak "
          f"link of the tail-on-booms flutter case; `flutter` now runs on the tube laid here and publishes the G "
          f"its requirement closes at)")
    say(f"  prepreg {PP['name']} UD and a woven ply of the same, {PP['t']*1000:.3f} mm/ply; stacks [45w]k [0]m [45w]k:")
    say(f"  {'stack':13s}{'wall':>6s}{'Ex':>7s}{'Gxy':>6s}{'EI':>7s}{'GJ':>6s}"
        f"{'sig':>6s}{'allow':>6s}{'buckl':>6s}{'cold':>5s}{'kg':>6s}  verdict")
    say(f"  {'':13s}{'mm':>6s}{'GPa':>7s}{'GPa':>6s}{'Nm^2':>7s}{'Nm^2':>6s}{'MPa':>6s}{'MPa':>6s}{'MPa':>6s}"
        f"{'TW':>5s}")
    show = [BOOM_PULT] + ([BOOM] if BOOM else []) + [boom_check(0, BOOM_ZEROS[-1]), boom_check(2, BOOM_ZEROS[0])]
    seen = set()
    for r in show:
        key = (r["k"], r["m"])
        if key in seen:
            continue
        seen.add(key)
        v = "ok" if r["ok"] else ("not wound" if (r["ok_s"] and r["ok_e"]) else
                                  "FAILS EI" if r["ok_s"] else "FAILS sig")
        tag = " ADOPTED" if BOOM and key == (BOOM["k"], BOOM["m"]) else (
            " pultruded" if key == (BOOM_PULT["k"], BOOM_PULT["m"]) else "")
        say(f"  {'[45w]'+str(r['k'])+'[0]'+str(r['m']):13s}{r['t']*1000:6.2f}{r['Ex']/PA_PER_GPA:7.1f}{r['Gxy']/PA_PER_GPA:6.1f}"
            f"{r['Ex']*r['I']:7.0f}{r['Gxy']*r['J']:6.0f}{r['sig']/1e6:6.0f}{r['s_allow']/1e6:6.0f}"
            f"{r['s_buck']/1e6:6.0f}{r['ti']:5.2f}{r['mass']:6.3f}  {v}{tag}")
    if BOOM:
        say(f"  a pultruded all-0 tube meets strength and EI at {BOOM_PULT['mass']:.3f} kg but carries G "
              f"{BOOM_PULT['Gxy']/PA_PER_GPA:.2f} GPa; the wound stack carries {BOOM['Gxy']/PA_PER_GPA:.2f} GPa.")
        say(f"  ADOPTED: roll-wrapped [45w]{BOOM['k']} [0]{BOOM['m']} [45w]{BOOM['k']} (w = woven), wall {BOOM['t']*1000:.2f} mm, "
              f"{BOOM['mass']:.3f} kg per boom bare against layer 2's {BOOM_SD['mass']:.3f} with fittings")
        say(f"  (cold-dry residual Tsai-Wu index {BOOM['ti']:.2f}, woven 45s against the UD 0s: "
              f"{'microcracks on the first -40 C soak' if BOOM['ti'] >= 1 else 'no first-ply cracking at -40 C'}; "
              f"R-LAM-9)")
        v1 = BOOM_V1_CHECK
        v1_same = (BOOM["k"], BOOM["m"]) == BOOM_V1
        para(f"  the v1 tube [45w]{BOOM_V1[0]} [0]{BOOM_V1[1]} (wall {v1['t']*1000:.2f} mm, G {v1['Gxy']/PA_PER_GPA:.2f} "
              f"GPa) on THIS aircraft's boom moment ({BOOM_SD['M']:.0f} Nm): {v1['sig']/1e6:.0f} MPa vs "
              f"{min(v1['s_allow'], v1['s_buck'])/1e6:.0f} allowed, EI {v1['Ex']*v1['I']:,.0f} vs {EI_BOOM_REQ:,.0f} -> "
              + ("still adopted" if v1_same else
                 ("it still closes, but a lighter stack does" if v1["ok"] else
                  f"it FAILS ({'strength' if not v1['ok_s'] else 'EI'}); the 58 kg loads need "
                  f"[0]{BOOM['m']}, {BOOM['mass'] - v1['mass']:+.3f} kg per boom")))
    sk = BOOM_SOCKET
    say(f"  boom socket: M/(pi R^2) = {sk['q']/1000:.1f} kN/m at the extreme fibre, adhesive {ADH_FLIGHT/1e6:.1f} MPa "
          f"design (flight ETW), lambda {sk['lam']:.0f} /m")
    say(f"    -> overlap {sk['l']*1000:.0f} mm (Hart-Smith), average {sk['tav']/1e6:.1f} MPa, elastic peak "
          f"{sk['pk']/1e6:.1f} MPa; QI sleeve {sk['m']*1000:.0f} g")
    for nm, d in (("H-TAIL", HT), ("FIN (each)", VT)):
        say(f"  {nm}: ultimate root/centre moment {d['M']:.0f} Nm, depth {d['h']*1000:.1f} mm -> caps {d['n_cap']} "
              f"UD plies x {TAIL_CAP_W*1000:.0f} mm; skin {cand_str(d['cand'])} at {d['a']*1000:.0f} mm ribs "
              f"(RF {d['rf']:.1f}) -> {d['m']:.3f} kg")
    say(f"    tail loads: layer 2's h-tail ultimate {P_TAIL_ULT:.0f} N; fin gust at V_Cmax "
          f"{P_FIN_ULT:.0f} N ultimate per fin (layer 2's gust rule, fin slope {a_fin():.2f}/rad)")
    say(f"  TAIL GROUP MASS, ply-built:")
    for nm, v in TAIL_ROWS:
        say(f"    {nm:52s}{v:7.3f} kg")
    say(f"    {'balance masses (elevator ' + format(M_BAL_ELEV*1000, '.0f') + ' g, rudders 2 x ' + format(M_BAL_RUDD_EACH*1000, '.0f') + ' g)':52s}{M_BAL_TAIL:7.3f} kg")
    say(f"    {'TAIL ROW':52s}{M_TAIL_ROW:7.3f} kg = {BOOM_TAIL_KG_M2_LAM:.3f} kg/m^2 of tail area")
    say(f"    against layer 1 '{TAIL_ROW_NAME_L1}' {TAIL_ROW_L1:.3f} kg -> {M_TAIL_ROW - TAIL_ROW_L1:+.3f} kg; "
          f"servos are `dyn`'s row, not here")


# ─────────────────────────────────────── 12. bonded joints at the sd loads
def joint_rows():
    """(joint, q N/m per bond plane, environment, tau design, l required, l laid)."""
    rows = []
    nc = cap_plies(0.0)
    P = ROOT_FIT["P"]
    q = P / (2 * CAP_WIDTH)                                    # double lap: pad on both faces of the cap
    l = bonded_overlap(q, E_UD_LAM * nc * T_UD, C_QI["Ex"] * ROOT_FIT["t"], ADH_FLIGHT)
    rows.append(("spar cap into root-fitting pad (double lap)", q, "ETW flight", ADH_FLIGHT, l, ROOT_FIT["L"]))
    V0 = SH_ULT[0]
    q = V0 / (H_ROOT * DEPTH_FRONT) + q_torsion(0.0)
    tw = WEB_SCHED[0][1] * T_TW
    l = bonded_overlap(q, E_WEB_FREE * tw, E_WEB_FREE * T_TW * 2, ADH_FLIGHT)
    rows.append(("front web flange to box skin, root", q, "ETW flight", ADH_FLIGHT, l, BOND_FLANGE_W))
    q = q_torsion(0.0)
    l = bonded_overlap(q, E_WEB_FREE * T_TW * 2, E_WEB_FREE * T_TW * 2, ADH_FLIGHT)
    rows.append(("upper/lower shell joint, torsion shear flow", q, "ETW flight", ADH_FLIGHT, l, LE_TE_JOINT_W))
    sk = BOOM_SOCKET
    rows.append(("boom into wing socket (root moment)", sk["q"], "ETW flight", ADH_FLIGHT,
                 (sk["l"], sk["lam"], sk["tav"], sk["pk"]), sk["l"]))
    q = P_SHOE / (2 * KEEL_L)
    l = bonded_overlap(q, C_QI["Ex"] * T_TW * 2 * POD_CAND[0], E_UD_LAM * KEEL["n_cap"] * T_UD, ADH_SOAK)
    rows.append(("keel to pod shell, launch shoe load", q, "ETW soak", ADH_SOAK, l, KEEL_CAP_W))
    pf = PACK_AFT_FRAME
    l = bonded_overlap(pf["q_shell"], C_QI["Ex"] * T_TW * 2 * POD_CAND[0], C_QI["Ex"] * pf["t"], ADH_SOAK)
    rows.append(("pack-aft retention frame to shell (launch)", pf["q_shell"], "ETW soak", ADH_SOAK, l, BOND_FLANGE_W))
    q = P_PACK_CRASH / (2 * math.pi * R_POD)
    l = bonded_overlap(q, C_QI["Ex"] * T_TW * 2 * POD_CAND[0], C_QI["Ex"] * T_TW * GIMBAL_BULK[0], ADH_SOAK)
    rows.append(("gimbal bulkhead to shell (pack crash)", q, "ETW soak", ADH_SOAK, l, BOND_FLANGE_W))
    return rows


JOINTS = joint_rows()
JOINTS_FAILED = [r[0] for r in JOINTS if r[4][0] > r[5] + 1e-9]


def joint_report():
    say()
    say("=" * 88)
    say("6. BONDED JOINTS — Hart-Smith overlap at the layer-2 loads")
    say("=" * 88)
    para(f"  adhesive: {ADH_NAME}"
         f"\n" f"  {ADH_TAU_RTD/1e6:.0f} MPa class mean, G {ADH_G/PA_PER_GPA:.1f} GPa, bond line {ADH_T*1000:.2f} mm, dry Tg "
          f"{ADH_TG_DRY:.0f} C (all ASSUMED class); B-basis at CV {CV_ADH:.0%}, Chamis retention:")
    say(f"  design {ADH_FLIGHT/1e6:.1f} MPa at the flight ETW, {ADH_SOAK/1e6:.1f} MPa at the soak. Overlap = "
          f"q/tau + {HART_SMITH_TROUGH:.0f}/lambda.")
    say(f"  {'joint':44s}{'q':>7s}{'env':>8s}{'l req':>7s}{'laid':>7s}{'peak':>6s}  verdict")
    say(f"  {'':44s}{'kN/m':>7s}{'':>8s}{'mm':>7s}{'mm':>7s}{'MPa':>6s}")
    for nm, q, env, tau, l, laid in JOINTS:
        v = "met" if l[0] <= laid + 1e-9 else "FAILED"
        say(f"  {nm[:44]:44s}{q/1000:7.1f}{env.replace('ETW ', ''):>8s}{l[0]*1000:7.1f}{laid*1000:7.1f}"
            f"{l[3]/1e6:6.1f}  {v}")
    if JOINTS_FAILED:
        say(f"  FAILED as laid: {'; '.join(JOINTS_FAILED)} — the flange/overlap is widened to the")
        say(f"  required length in the drawing (the mass effect is inside the adhesive and flange rows' "
              f"rounding); R-LAM-8.")
    para(f"  the elastic peak exceeds the design average everywhere: Hart-Smith's rule lets the ends go"
         f" " f"  plastic and keeps an elastic trough for creep — which is why the adhesive's HOT ductility is a"
         f" " f"  coupon, not an assumption (R-LAM-8).")


# ──────────────────────────────────────────── 13. mass against layer 1's rows
def row_l1(prefix):
    return [r for r in pd.MASS_ITEMS if r[0].startswith(prefix)][0]


MASS_REPLACED = [
    (row_l1("wing structure")[0], row_l1("wing structure")[1], M_WING_ROW),
    (row_l1("fuselage pod")[0], row_l1("fuselage pod")[1], M_POD_LAM),
    (row_l1("tail booms")[0], row_l1("tail booms")[1], M_TAIL_ROW),
    (row_l1("pack mounting")[0], row_l1("pack mounting")[1], M_KEEL_LAM)]
MASS_DELTA_TOTAL = sum(new - old for _, old, new in MASS_REPLACED)
M_STRUCT_LAM = sum(new for _, _, new in MASS_REPLACED)
M_STRUCT_L1 = sum(old for _, old, _ in MASS_REPLACED)
STRUCT_PACK_FRAC_LAM = M_KEEL_LAM / pd.PACK_MASS

# ── RE-BASELINE 2 CONVERGENCE. Layer 1 now carries this file's v1 build-up as
# CITED snapshots (WING_KG_M2, POD_MASS_REF/POD_SHELL_KG_M, BOOM_TAIL_KG_M2).
# Re-derived here on the aircraft those snapshots sized; the tolerance is the
# first-article weighing band (R-LAM-14): a difference a scale cannot resolve
# is convergence, a larger one is a finding.
WEIGH_TOL = 0.05           # first-article weighing band on this build-up — acceptance written here
CONV_TOL = WEIGH_TOL


def convergence_rows():
    """(figure, unit, this file, pd snapshot, pd symbol, like-for-like note)."""
    return [
        ("wing areal density", "kg/m^2", WING_KG_M2_LAM, pd.WING_KG_M2, "pd.WING_KG_M2", ""),
        ("wing row", "kg", M_WING_ROW, WING_ROW_L1, "pd.WING_KG_M2 x S_REF", ""),
        ("pod row", "kg", M_POD_LAM, pd.POD_MASS, "pd.pod_mass(L_POD)",
         f"rev 3: laid on loft's {A_POD_WET:.3f} m^2 (A-10); on pd's handbook {A_POD_WET_PD:.3f} m^2 it would be "
         f"{M_POD_LAM_PD_AREA:.3f} kg"),
        ("tail areal density", "kg/m^2", BOOM_TAIL_KG_M2_LAM, pd.BOOM_TAIL_KG_M2, "pd.BOOM_TAIL_KG_M2", ""),
        ("tail row", "kg", M_TAIL_ROW, TAIL_ROW_L1, "BOOM_TAIL_KG_M2 x tail area", ""),
        ("pack keel + floor", "kg", M_KEEL_LAM, row_l1("pack mounting")[1], "pd.STRUCT_PACK_FRAC x pack",
         "NOT like for like: the row is lam's keel + install's hardware (install.PACK_STRUCT_MASS "
         "publishes it); the retention frames are in the pod row (A-8/A-9)")]


CONVERGENCE = [(f, u, v, ref, sym, note, v - ref, v / ref - 1.0, abs(v / ref - 1.0) <= CONV_TOL)
               for f, u, v, ref, sym, note in convergence_rows()]
CONVERGED = all(r[8] for r in CONVERGENCE if not r[5].startswith("NOT"))


def convergence_report():
    say()
    say("=" * 88)
    say("7. RE-BASELINE 2 CONVERGENCE — the ply-built structure against the snapshots layer 1 now carries")
    say("=" * 88)
    para(f"  layer 1 sized this {S:.2f} m^2 / {B:.2f} m / {MTOW:.1f} kg aircraft on this file's v1 build-up (CITED "
          f"snapshots). Re-laid here on the new V-n ({N_LIMIT_POS:+.2f} g limit), spar and loads; tolerance "
          f"+/-{CONV_TOL:.0%} = the first-article weighing band (R-LAM-14).")
    say(f"  {'figure':22s}{'unit':>7s}{'lam':>9s}{'pd':>9s}{'delta':>9s}{'%':>7s}  verdict")
    for f, u, v, ref, sym, note, d, r, ok_ in CONVERGENCE:
        verdict = "CONVERGED" if ok_ else "DIFFERS"
        say(f"  {f:22s}{u:>7s}{v:9.3f}{ref:9.3f}{d:+9.3f}{r:+7.1%}  {verdict}")
        say(f"      pd: {sym}" + (f"; {note}" if note else ""))
    para(f"  -> the snapshot rows layer 1 took from this file "
          f"{'have CONVERGED' if CONVERGED else 'have NOT all converged'} on the re-baselined aircraft. What moved "
          f"against v1, and why:")
    rf = ROOT_FIT
    say(f"    root lug {rf['t']*1000:.2f} mm ({rf['n_pl']} plies) against layer 2's T_FITTING "
          f"{sd.T_FITTING*1000:.1f} mm: bearing on the {rf['env']} value closes at x{sd.SF_COMPOSITE_ATT} "
          f"({M_ROOT_FIT_PADS:.3f} kg of pads)")
    say(f"    pod shell {cand_str(POD_CAND)} "
          f"({'the handling floor' if POD_CAND == POD_CAND_MIN else 'above the ' + cand_str(POD_CAND_MIN) + ' floor: load-sized'}) "
          f"on pd's {pd.L_POD:.2f} m x {pd.D_POD_EQ*1000:.0f} mm pod, {A_POD_WET:.3f} m^2 wetted")
    if BOOM:
        say(f"    boom [45w]{BOOM['k']} [0]{BOOM['m']} ({BOOM['t']*1000:.2f} mm, G {BOOM['Gxy']/PA_PER_GPA:.2f} GPa) "
              f"against v1's [45w]{BOOM_V1[0]} [0]{BOOM_V1[1]} ({BOOM_V1_CHECK['t']*1000:.2f} mm): "
              f"{'the same tube' if (BOOM['k'], BOOM['m']) == BOOM_V1 else 'layer 2 re-sized the boom on the new tail load'}")
    say()
    say(f"  {'pd.MASS_ITEMS row':46s}{'layer 1':>9s}{'lam':>9s}{'delta':>9s}")
    for nm, old, new in MASS_REPLACED:
        say(f"  {nm:46s}{old:9.3f}{new:9.3f}{new-old:+9.3f}")
    say(f"  {'TOTAL':46s}{M_STRUCT_L1:9.3f}{M_STRUCT_LAM:9.3f}{MASS_DELTA_TOTAL:+9.3f}   kg")
    para(f"  on a {MTOW:.2f} kg aircraft: {MASS_DELTA_TOTAL/MTOW:+.1%} before the fixed point iterates (`mass` "
          f"composes it). Servos stay in layer 1's 'servos + linkages' row (`dyn`'s); the balance masses this file "
          f"computes are inside the wing and tail rows ({M_BALANCE_TOTAL:.3f} kg). Where the mass is: the "
          f"sandwich skins ({_row(WING_ROWS, 'skins'):.2f} kg on the wing alone) — a "
          f"{FACE_LIGHT_FRAC*FAW_TW*1000:.0f} g/m^2 face fabric is worth {LIGHT_FACE_SAVING:.2f} kg (R-LAM-11).")


# ──────────────────────────────────────────────── 14. the coupon programme
CONDS3 = ("RTD", "CTD", "ETW")
N_MEAN = 6                 # specimens per condition where a mean (not a basis) is enough — CMH-17 practice
N_BATCH = 3
N_CYCLES_THERMAL = 200     # -40 C <-> soak cycles for the microcrack coupon — ASSUMED
RESID_FRAC = 0.90          # residual strength after cycling, fraction of RTD — acceptance written here
SBS_TOL = 0.10             # process-control band on batch means and ply thickness — acceptance written here


def coupon_programme():
    """(test, standard, laminate, conditions, specimens each, acceptance)."""
    A = ALLOW
    return [
        ("UD 0-deg tension", "ASTM D3039", "[0]4 UD200", CONDS3, N_COUPON_B,
         f"B-basis >= {A['RTD']['cap_t'][2]/1e6:.0f} / {A['CTD']['cap_t'][2]/1e6:.0f} / "
         f"{A['ETW flight']['cap_t'][2]/1e6:.0f} MPa"),
        ("UD 0-deg compression (CLC)", "ASTM D6641", "[0]8 UD200", CONDS3, N_COUPON_B,
         f"B-basis >= {A['RTD']['cap_c'][2]/1e6:.0f} / {A['CTD']['cap_c'][2]/1e6:.0f} / "
         f"{A['ETW flight']['cap_c'][2]/1e6:.0f} MPa"),
        ("+/-45 in-plane shear", "ASTM D3518", "[45]4 TW200", CONDS3, N_COUPON_B,
         f"G12 mean >= {UD['G12']/PA_PER_GPA:.2f} GPa RTD; S12 B-basis >= {ENV_SETS['ETW flight'][UD['name']]['S12']/1e6:.0f} MPa ETW"),
        ("UD 90-deg tension", "ASTM D3039", "[90]8 UD200", ("RTD", "ETW"), N_MEAN,
         f"mean Yt >= {UD['Yt']/1e6:.0f} MPa RTD"),
        ("twill tension / compression", "D3039 / D6641", "[0]4 TW200", ("RTD", "ETW"), 2 * N_MEAN,
         f"mean E >= {TW['E1']/PA_PER_GPA:.1f} GPa; Xc mean >= {TW['Xc']/1e6:.0f} MPa RTD"),
        ("open-hole tension", "ASTM D5766", "[0/45]2s TW200", CONDS3, N_MEAN,
         f"OHT/unnotched >= {OHT_RATIO:.2f}"),
        ("bearing, double shear", "ASTM D5961 A", "[0/45]4s TW200", ("RTD", "ETW flight", "ETW soak"), N_COUPON_B,
         f"B-basis >= {A['RTD']['brg']/1e6:.0f} / {SIG_BRG_FLIGHT/1e6:.0f} / {SIG_BRG_SOAK/1e6:.0f} MPa"),
        ("short-beam shear (process control)", "ASTM D2344", "[0]12 UD200", ("RTD",), N_MEAN * N_BATCH,
         f"per batch; mean within {SBS_TOL:.0%} of the qualification mean"),
        ("DMA Tg, dry and wet", "ASTM D7028", "[0]8 UD200", ("dry", "wet"), N_BATCH,
         f"dry Tg >= {TG_DRY_DESIGN:.0f} C, wet Tg >= {TG_WET_REQ:.1f} C (R-LAM-5)"),
        ("moisture uptake travellers", "ASTM D5229", "[0/45]2s TW200", ("85% RH",), N_MEAN,
         f"equilibrium <= {M_SAT_PCT:.1f} %"),
        ("fibre volume and voids", "ASTM D3171", "every panel", ("as made",), N_BATCH * N_BATCH,
         f"Vf >= {VF_WET:.2f}, voids <= {VOID_WET:.0%}, ply {T_UD*1000:.3f} mm +/-{SBS_TOL:.0%}"),
        ("sandwich flatwise tension", "ASTM C297", "1+1 TW / 2 mm PMI", ("RTD", "ETW soak"), N_MEAN,
         "failure in the core, not the bond"),
        ("sandwich core shear (flexure)", "ASTM C393", "1+1 TW / 5 mm PMI", ("RTD", "ETW soak"), N_MEAN,
         f"core shear >= {CORE['tau']*CORE_F_SOAK/1e6:.2f} MPa soaked"),
        ("sandwich edgewise compression", "ASTM C364", "root box skin", ("ETW flight",), N_MEAN,
         f"failure load >= {WING_ZONES[0]['box'][2]/1000:.1f} kN/m (root Nx, ultimate)"),
        ("adhesive lap shear, composite", "ASTM D5868", "TW200 adherends", CONDS3, N_COUPON_B,
         f"B-basis >= {ADH_FLIGHT/1e6:.1f} MPa flight ETW, {ADH_SOAK/1e6:.1f} MPa soak"),
        ("thermal cycling + microcracks", "CMH-17 practice", "boom stack + [45]4 UD", ("-40 C <-> soak",), N_MEAN,
         f"{N_CYCLES_THERMAL} cycles: no transverse cracks in woven plies; residual tension >= "
         f"{RESID_FRAC:.0%} RTD"),
        ("UD tension-tension fatigue R 0.1", "ASTM D3479", "[0]4 UD200", ("RTD",), 3 * N_MEAN,
         "S-N slope no worse than the slope `flutter` assumed (R-FLUT-FAT-1)"),
        ("boom tube torsion + 4-pt bending", "supplier / ASTM D5448", "the delivered tube", ("RTD", "ETW flight"), N_BATCH,
         f"GJ >= {GJ_BOOM_REQ:,.0f} Nm^2 (B-basis of the prediction), EI >= {EI_BOOM_REQ:,.0f} Nm^2; "
         f"`flutter`'s R-FLUT-BOOM-G floor"),
        ("root-fitting joint element", "element test", f"cap + {ROOT_FIT['n_pl']}-ply pad + 4 x M8",
         (ROOT_FIT["env"],), N_BATCH,
         f"no bearing yield below {sd.SF_COMPOSITE_ATT:.1f} x {ROOT_FIT['P']/1000:.2f} kN"),
    ]


COUPONS = coupon_programme()
N_COUPONS = sum(len(c[3]) * c[4] for c in COUPONS)


def coupon_report():
    say()
    say("=" * 88)
    say("8. THE COUPON PROGRAMME — what turns the handbook means above into a substantiation")
    say("=" * 88)
    para(f"  B-basis sets: {N_COUPON_B} specimens per condition ({N_BATCH} batches x {N_COUPON_B // N_BATCH}); mean-only "
          f"sets {N_MEAN}. ETW = conditioned to equilibrium at 85 % RH,"
         f" " f"  tested at the flight ({T_DESIGN_FLIGHT:.0f} C) or soak ({T_DESIGN_HOT:.0f} C) temperature; CTD at "
          f"{T_AMB_COLD:.0f} C dry.")
    say(f"  {'test':36s}{'standard':>16s}{'conds':>6s}{'each':>5s}{'total':>6s}  acceptance")
    for nm, std, lamn, conds, n, acc in COUPONS:
        say(f"  {nm:36s}{std:>16s}{len(conds):6d}{n:5d}{len(conds)*n:6d}  {acc}")
    say(f"  TOTAL {N_COUPONS} specimens in {len(COUPONS)} test types — the programme `lam` owns (R-LAM-15).")


# ─────────────────────────────────────── 15. findings, requirements, status
def upstream_findings():
    """(file, symbol, layer value, corrected value, consequence) — printed,
    never edited upstream."""
    return [
        ("fischer26e_sd.py", "MIN_PLY_WET x RHO_CFRP",
         f"{sd.MIN_PLY_WET*1000:.2f} mm x {sd.RHO_CFRP:,.0f} = {AREAL_SD_PLY:.3f} kg/m^2",
         f"{T_UD*1000:.3f} mm x {UD['rho']:,.0f} = {UD['areal']:.3f} kg/m^2",
         "a 200 g/m^2 ply at Vf 0.45; layer 2's pair is not one laminate and over-weighs every ply"),
        ("fischer26e_sd.py", "G_WEB", f"{sd.G_WEB/PA_PER_GPA:.1f} GPa", f"{G_WEB_LAM/PA_PER_GPA:.1f} GPa",
         "+/-45 twill by CLT; every GJ on the old figure is low"),
        ("fischer26e_sd.py", "E_WEB", f"{sd.E_WEB/PA_PER_GPA:.1f} GPa",
         f"{E_WEB_FREE/PA_PER_GPA:.1f} free .. {E_WEB_RESTRAINED/PA_PER_GPA:.1f} restrained",
         "a band, not a value; the web-buckling rule on E_WEB is replaced by Seydel on D"),
        ("fischer26e_sd.py", "SIG_BRG_WET", f"{sd.SIG_BRG_WET/1e6:.0f} MPa",
         f"{SIG_BRG_FLIGHT/1e6:.0f} flight / {SIG_BRG_SOAK/1e6:.0f} soak",
         (f"layer 2 now carries this file's soak value (CONVERGED); its root joint at T_FITTING "
          f"{sd.T_FITTING*1000:.1f} mm is RF {ROOT_FIT['rf0']:.2f} vs x{sd.SF_COMPOSITE_ATT} -> closed HERE by a "
          f"{ROOT_FIT['t']*1000:.2f} mm lug (RF {ROOT_FIT['rf']:.2f})"
          if abs(sd.SIG_BRG_WET - SIG_BRG_SOAK) < 0.5e6 else
          f"{'UNCONSERVATIVE' if sd.SIG_BRG_WET > min(SIG_BRG_FLIGHT, SIG_BRG_SOAK) else 'conservative'}; "
          f"root lug laid {ROOT_FIT['t']*1000:.2f} mm (RF {ROOT_FIT['rf']:.2f})")),
        ("fischer26e_sd.py", "T_FITTING (root)", f"{sd.T_FITTING*1000:.1f} mm",
         f"{ROOT_FIT['t']*1000:.2f} mm ({ROOT_FIT['n_pl']} plies QI)",
         f"bearing x{sd.SF_COMPOSITE_ATT} on {ROOT_FIT['sig_allow']/1e6:.0f} MPa {'MET' if ROOT_FIT_CLOSES else 'FAILED'}; "
         f"{M_ROOT_FIT_PADS:.3f} kg of pads"),
        ("fischer26e_sd.py", "SIG_C_UD / SIG_T_UD / TAU_WEB",
         f"{sd.SIG_C_UD/1e6:.0f} / {sd.SIG_T_UD/1e6:.0f} / {sd.TAU_WEB/1e6:.0f} MPa",
         f"{SIG_C_CAP/1e6:.0f} / {SIG_T_CAP/1e6:.0f} / {TAU_WEB_LAM/1e6:.0f} MPa",
         "conservative; the spar is stiffness-sized so nothing moves"),
        ("fischer26e_sd.py", "E_TUBE / SIG_TUBE (boom)", f"{sd.E_TUBE/PA_PER_GPA:.0f} GPa, G unstated",
         f"[45w]{BOOM['k']} [0]{BOOM['m']}: {BOOM['Ex']/PA_PER_GPA:.1f} GPa, G {BOOM['Gxy']/PA_PER_GPA:.1f}, wall "
         f"{BOOM['t']*1000:.2f} mm" if BOOM else "no stack closes",
         "the tube is a wound laminate; `flutter` runs the tail on it"),
    ] + [("fischer26e_pd.py", sym, f"{ref:.3f} {u}", f"{v:.3f} {u}",
          ("CONVERGED" if ok_ else "DIFFERS") + f" ({d:+.3f} {u}, {r:+.1%}; tolerance +/-{CONV_TOL:.0%})"
          + (f" — {note}" if note else ""))
         for f_, u, v, ref, sym, note, d, r, ok_ in CONVERGENCE if sym.startswith("pd.")] + [
        ("fischer26e_sd.py (family resin)", "the allowables' resin",
         f"dry Tg {CURE_FAMILY[1]:.0f} C, MOL {CURE_FAMILY[4]:.1f} C",
         f"dry Tg >= {TG_DRY_REQ:.1f} C", f"soak {T_DESIGN_HOT:.1f} C: matrix retention {FAMILY_F_SOAK:.2f}"),
    ]


REQUIREMENTS = []


def requirements():
    rq = [
        ("R-LAM-1", f"process: every panel Vf >= {VF_WET:.2f}, voids <= {VOID_WET:.0%} (ASTM D3171), cured ply "
                    f"{T_UD*1000:.3f} mm +/-{SBS_TOL:.0%}"),
        ("R-LAM-2", f"UD B-basis >= {ALLOW['ETW flight']['cap_c'][2]/1e6:.0f} MPa compression and "
                    f"{SIG_T_CAP/1e6:.0f} MPa tension at the flight ETW ({T_DESIGN_FLIGHT:.0f} C wet)"),
        ("R-LAM-3", f"+/-45 shear: G12 >= {UD['G12']/PA_PER_GPA:.2f} GPa mean RTD; web first-ply >= {TAU_WEB_LAM/1e6:.0f} MPa"),
        ("R-LAM-4", f"bearing B-basis >= {SIG_BRG_FLIGHT/1e6:.0f} MPa flight ETW, {SIG_BRG_SOAK/1e6:.0f} MPa soak "
                    f"(ASTM D5961)"),
        ("R-LAM-5", f"laminating resin dry Tg >= {TG_DRY_DESIGN:.0f} C and wet Tg >= {TG_WET_REQ:.1f} C by DMA "
                     f"(ASTM D7028); the family's resin ({CURE_FAMILY[1]:.0f} C) "
                     f"{'FAILS' if CURE_FAMILY[1] < TG_DRY_REQ else 'meets it'}"),
        ("R-LAM-6", f"external finish solar absorptance <= {ALPHA_ADOPTED:.2f} (ASTM E903); a dark finish "
                        f"needs dry Tg >= {TG_DRY_REQ_DARK:.0f} C"),
        ("R-LAM-7", f"PMI core (not PVC) rated >= {T_SKIN_DARK:.0f} C; core shear >= "
                       f"{CORE['tau']*CORE_F_SOAK/1e6:.2f} MPa at the soak (ASTM C393)"),
        ("R-LAM-8", f"adhesive lap shear B-basis >= {ADH_FLIGHT/1e6:.1f} MPa flight, {ADH_SOAK/1e6:.1f} MPa "
                      f"soak; Tg >= {ADH_TG_DRY:.0f} C dry"),
        ("R-LAM-9", f"{N_CYCLES_THERMAL} cycles -40 C <-> {T_DESIGN_HOT:.0f} C: no microcracks in woven plies, "
                      f"residual >= {RESID_FRAC:.0%} RTD"),
        ("R-LAM-10", (f"tube [45w]{BOOM['k']} [0]{BOOM['m']} [45w]{BOOM['k']}: GJ >= {GJ_BOOM_REQ:,.0f} Nm^2 (B-basis), "
                        f"EI >= {EI_BOOM_REQ:,.0f} Nm^2 measured (closes R-FLUT-BOOM-G)") if BOOM else
                       "no tube stack closes"),
        ("R-LAM-11", f"a lighter face fabric ({FACE_LIGHT_FRAC*FAW_TW*1000:.0f} g/m^2) is worth "
                       f"{LIGHT_FACE_SAVING:.2f} kg if its sandwich passes the C364 panel test"),
        ("R-LAM-12", f"root box-skin sandwich edgewise compression >= {WING_ZONES[0]['box'][2]/1000:.1f} kN/m "
                        f"at the flight ETW (ASTM C364)"),
        ("R-LAM-13", f"root-fitting element: no bearing yield below {sd.SF_COMPOSITE_ATT:.1f} x "
                        f"{ROOT_FIT['P']/1000:.2f} kN on the {ROOT_FIT['t']*1000:.2f} mm lug at the "
                        f"{ROOT_FIT['env']} condition"),
        ("R-LAM-14", f"first articles weigh within +/-{WEIGH_TOL:.0%}: wing pair {M_WING_ROW:.2f} kg, pod "
                        f"{M_POD_LAM:.2f} kg, tail group {M_TAIL_ROW:.2f} kg, keel {M_KEEL_LAM:.2f} kg"),
        ("R-LAM-15", f"the coupon programme of section 8: {N_COUPONS} specimens, {len(COUPONS)} test types"),
        ("R-LAM-16", f"VALIDATES THE CURVED-SHELL METHOD the pod is sized on: a {cand_str(POD_CAND)} pod barrel "
                        f"of pd's {pd.D_POD_EQ*1000:.0f} mm, >= 2 bays of {SHELL_BAY_L*1000:.0f} mm (loft's longest), "
                        f"with the pack-hatch cutout, soaked to {T_DESIGN_HOT:.0f} C wet, 4-point bending to the "
                        f"ultimate {POD['M']:,.0f} Nm with {POD['V']:,.0f} N shear, crown gauged: no buckling, "
                        f"crimping or wrinkling below ultimate AND measured onset Nx >= the method's "
                        f"{POD['curved']['bay']['Ncr']/1000:.1f} kN/m (SP-8007 gamma {POD_GAMMA:.3f}, "
                        f"{'core-crimping' if POD['curved']['bay']['V'] >= 1.0 else 'knockdown'}-limited). "
                        f"A fail reverts the shell to the flat bound {cand_str(POD_CAND_FLAT)} "
                        f"(+{M_POD_CURVATURE_CREDIT:.3f} kg). Coupons with it: soaked core G_c >= "
                        f"{CORE['G']*CORE_F_SOAK/1e6:.1f} MPa (crimping), sandwich edgewise compression (ASTM C364) "
                        f"on the next lighter shell to measure wrinkling; a pass on the {cand_str(POD_CAND_MIN)} "
                        f"floor would release {M_POD_SHELL_SIZED:.2f} kg"),
    ]
    return rq


REQUIREMENTS = requirements()


def findings_report():
    say()
    say("=" * 88)
    say("9. UPSTREAM FINDINGS (layers 1-2 are not edited; the corrected number is here)")
    say("=" * 88)
    for f, sym, old, new, why in upstream_findings():
        say(f"  UPSTREAM FINDING ({f}, {sym}): {old} -> {new}")
        say(f"      {why}")
    say()
    say("=" * 88)
    say("REQUIREMENTS ISSUED BY THIS FILE")
    say("=" * 88)
    for rid, txt in REQUIREMENTS:
        say(f"  {rid:12s}{txt}")
    say()
    say("  STATUS OF THE UPSTREAM REQUIREMENTS THIS FILE ANSWERS")
    say(f"  R-SD-PACK-1   the keel is sized ({M_KEEL_LAM:.2f} kg), the pack-fwd retention bulkhead takes "
          f"{P_PACK_CRASH/1000:.2f} kN, the pack-aft frame {P_PACK_LAUNCH:.0f} N")
    say(f"                (one load set, section 4): CLOSED on analysis, R-LAM-15 for the allowables, "
          f"R-INSTALL-10 the sled.")
    say(f"  A-8 / A-9 / A-10 (cross-audit rev 2): one owner (lam) for keel, frames, shell; keel "
          f"{M_KEEL_LAM:.3f} kg (install imports it), retention")
    say(f"                frames {M_RETENTION_FRAMES_LAM:.3f} kg in the pod row; shell on loft's "
          f"{A_POD_WET:.3f} m^2 -> pod row {M_POD_LAM:.3f} kg ({POD_ROW_VS_PD:+.3f} vs pd).")
    say(f"  R-FLUT-SKIN   the skin is laid ({cand_str(WING_ZONES[0]['box'][0])} at the root, GJ {GJ_ROOT:,.0f} Nm^2); "
          f"`flutter` runs on this file's section and mass line.")
    say(f"  R-SD root joint the x{sd.SF_COMPOSITE_ATT} bearing check layer 2 FAILS at {sd.T_FITTING*1000:.1f} mm "
          f"{'closes' if ROOT_FIT_CLOSES else 'does NOT close'} on a {ROOT_FIT['t']*1000:.2f} mm lug (RF {ROOT_FIT['rf']:.2f}).")
    say(f"  R-FLUT-BOOM-G the wound tube is specified (R-LAM-10, G {G_TUBE_LAM/PA_PER_GPA:.2f} GPa predicted); "
          f"`flutter` sets the floor; OPEN until the tube is tested.")
    say(f"  R-FLUT-FAT-1  in the coupon programme; OPEN.")


# ═══════════════════════════════════════════════════════════════ selfcheck
def selfcheck(verbose=True):
    n = 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            raise AssertionError(f"selfcheck {n}: {msg}")

    ok(abs(MTOW - pd.MTOW) < 1e-12, "MTOW imported, not retyped")
    ok(S == pd.S_REF and B == pd.B_SPAN and MAC == pd.MAC, "geometry imported")
    # CLT: ABD symmetric for every laminate the file builds
    for st in (STACK_CAP, STACK_WEB, STACK_WEB_UD, STACK_QI, boom_stack(1, 6), panel_stack((1, 2.0e-3))):
        lm = laminate(st)
        ok(all(abs(lm["ABD"][i][j] - lm["ABD"][j][i]) <= 1e-9 * max(1.0, abs(lm["ABD"][i][j]))
               for i in range(6) for j in range(6)), "ABD symmetric")
        ok(all(abs(lm["B"][i][j]) <= 1e-9 * max(1.0, abs(lm["A"][0][0]) * lm["h"]) for i in range(3) for j in range(3)),
           "symmetric stack has B = 0")
    # a [0] laminate reproduces the lamina
    c0 = lam_constants(laminate(ply_stack(UD, [0])))
    ok(abs(c0["Ex"] / UD["E1"] - 1) < 1e-9 and abs(c0["Ey"] / UD["E2"] - 1) < 1e-9
       and abs(c0["Gxy"] / UD["G12"] - 1) < 1e-9 and abs(c0["nuxy"] - UD["nu12"]) < 1e-9, "[0] = lamina")
    # a [0/90]s is balanced: A16 = A26 = 0, B = 0, Ex = Ey for a square cross-ply
    lx = laminate(symmetric(ply_stack(UD, [0, 90])))
    ok(abs(lx["A"][0][2]) < 1e-6 and abs(lx["A"][1][2]) < 1e-6, "[0/90]s balanced")
    cx = lam_constants(lx)
    ok(abs(cx["Ex"] / cx["Ey"] - 1) < 1e-9, "[0/90]s square")
    # +/-45 of UD: Gxy = (Q11 + Q22 - 2 Q12)/4 (Jones)
    Q = q_matrix(UD)
    g45 = lam_constants(laminate(STACK_WEB_UD))["Gxy"]
    ok(abs(g45 / ((Q[0][0] + Q[1][1] - 2 * Q[0][1]) / 4) - 1) < 1e-9, "+/-45 shear modulus closed form")
    # quasi-isotropic is isotropic in-plane: G = E / 2(1+nu)
    ok(abs(C_QI["Gxy"] / (C_QI["Ex"] / (2 * (1 + C_QI["nuxy"]))) - 1) < 1e-6, "quasi-iso isotropy")
    ok(E_WEB_FREE < E_WEB_RESTRAINED, "restrained modulus bounds the free one")
    # first-ply failure reduces to the lamina strength uniaxially
    lm0 = laminate(STACK_CAP)
    ok(abs(fpf(lm0, (1.0, 0.0, 0.0))[0] / (UD["Xt"] * lm0["h"]) - 1) < 1e-9, "Tsai-Wu uniaxial = Xt")
    ok(abs(fpf(lm0, (-1.0, 0.0, 0.0))[1] / (UD["Xc"] * lm0["h"]) - 1) < 1e-9, "max strain uniaxial = Xc")
    ok(thermal_index(STACK_WEB, DT_COLD, ENV_SETS["CTD"]) < 1e-9, "a balanced fabric has no intra-ply residual")
    # buckling formulas reduce to the isotropic closed forms
    D_iso = plate_d_isotropic_check(70e9, 0.3, 1e-3)
    Diso = [[D_iso, 0.3 * D_iso, 0.0], [0.3 * D_iso, D_iso, 0.0], [0.0, 0.0, 0.35 * D_iso]]
    bb = 0.1
    ok(abs(nxy_cr(Diso, 10 * bb, bb) / (sd.K_SHEAR * math.pi ** 2 * D_iso / bb ** 2) - 1) < 0.015,
       "Seydel reduces to layer 2's k = 5.35 for an isotropic plate")
    ok(abs(nx_cr(Diso, bb, bb) / (4 * math.pi ** 2 * D_iso / bb ** 2) - 1) < 1e-9, "square plate k = 4")
    # statistics and environment
    ok(K_B > z_normal(0.90) and abs(k_b_basis(100000) - z_normal(0.90)) < 0.01, "B-basis factor limits")
    ok(abs(chamis_factor(T_REF_C, TG_DRY_DESIGN, False) - 1) < 1e-12, "Chamis = 1 at reference, dry")
    ok(chamis_factor(tg_wet(TG_DRY_DESIGN) + 1, TG_DRY_DESIGN, True) == 0.0, "no matrix above wet Tg")
    ok(abs(tg_wet(tg_dry_required(TG_WET_REQ)) - TG_WET_REQ) < 1e-9, "wet/dry Tg inverse")
    ok(skin_temperature(0.0, T_AMB_HOT) <= T_AMB_HOT + 1e-6, "no absorptance, no solar rise")
    ok(all(T_SKIN_ROWS[i][2] > T_SKIN_ROWS[i + 1][2] for i in range(len(T_SKIN_ROWS) - 1)), "darker is hotter")
    ok(T_DESIGN_FLIGHT < T_DESIGN_HOT, "flight cooler than soak")
    # geometry and coverage
    ok(abs(AREA_FACTOR - 0.685) < 0.001, "NACA 4-digit section area 0.685 t c^2")
    cover = 2 * sum(r[4] for r in WING_REGIONS)
    ok(abs(cover / S - 1) < 1e-9, f"region table covers the planform ({cover:.6f} of {S:.6f} m^2)")
    ok(abs(ZONES[0][1]) < 1e-12 and abs(ZONES[-1][2] - B / 2) < 1e-12 and
       all(abs(ZONES[i][2] - ZONES[i + 1][1]) < 1e-12 for i in range(len(ZONES) - 1)), "zones tile the span")
    # sizing results
    ok(A_CAP_REQ >= max(A_STIFF_LAM, A_STR_LAM, SPAR["A_crip"]) - 1e-15, "cap is the max of three")
    ok(all(cap_plies(YS[i]) >= cap_plies(YS[i + 1]) for i in range(len(YS) - 1)), "plies drop outboard only")
    ok(all(z["box"][1] >= 1.0 and z["nose"][1] >= 1.0 and z["aft"][1] >= 1.0 for z in WING_ZONES), "skins RF >= 1")
    ok(BOOM is not None and BOOM["ok"], "a boom stack closes")
    ok(ROOT_FIT["t"] >= ROOT_FIT["t_req"] and SHOE_HP["t"] >= SHOE_HP["t_req"], "fitting pads laid >= required")
    ok(GIMBAL_BULK is not None and MOTOR_BULK is not None and KEEL["floor"] is not None, "bulkheads close")
    l0 = bonded_overlap(1e-9, 1e6, 1e6, ADH_FLIGHT)
    ok(abs(l0[0] - HART_SMITH_TROUGH / l0[1]) < 1e-9, "zero load -> the elastic trough alone")
    # masses positive, and the rows add up
    for nm, v in WING_ROWS + POD["rows"] + TAIL_ROWS:
        ok(v > 0, f"mass positive: {nm}")
    ok(abs(M_WING_LAM - sum(v for _, v in WING_ROWS)) < 1e-12 and M_KEEL_LAM > 0, "wing sum")
    ok(abs(MASS_DELTA_TOTAL - (M_STRUCT_LAM - M_STRUCT_L1)) < 1e-9, "mass delta bookkeeping")
    ok(abs(M_STRUCT_L1 - (pd.WING_KG_M2 * S + pd.POD_MASS + pd.BOOM_TAIL_KG_M2 * (pd.S_HT + 2 * pd.S_VT)
                          + pd.STRUCT_PACK_FRAC * pd.PACK_MASS)) < 1e-9, "the replaced rows are layer 1's")
    ok(N_COUPONS == sum(len(c[3]) * c[4] for c in COUPONS) and N_COUPONS > 0, "coupon count")
    # balance masses restore the hinge CG; the moving parts are the rows' own
    ok(abs(M_BAL_AIL_EACH * L_HORN - AIL_STATIC_MOMENT) < 1e-12 and M_BAL_AIL_EACH > 0, "aileron balance")
    ok(abs(M_BAL_ELEV * L_HORN - ELEV_STATIC_MOMENT) < 1e-12 and abs(M_BAL_RUDD_EACH * L_HORN - RUDD_STATIC_MOMENT) < 1e-12,
       "elevator and rudder balance")
    ok(abs(2 * M_AIL_EACH / _row(WING_ROWS, "ailerons") - 1) < 0.01, "aileron static-moment mass = the aileron row")
    ok(abs(M_BALANCE_TOTAL - (M_BAL_AIL + M_BAL_ELEV + 2 * M_BAL_RUDD_EACH)) < 1e-12, "balance total")
    # the mass line `flutter` builds on integrates to the wing row
    ok(abs(M_WING_LINE / M_WING_ROW - 1) < 0.005, f"wing line {M_WING_LINE:.4f} vs row {M_WING_ROW:.4f} kg")
    ok(all(m >= 0 for _, m, _, _ in wing_line_members(0.3 * B)), "line members non-negative")
    st0, st1 = wing_section_stiffness(0.0), wing_section_stiffness(B / 2)
    ok(st0["EI"] > st1["EI"] > 0 and st0["GJ"] > st1["GJ"] > 0, "section stiffness tapers outboard")
    ok(wing_section_stiffness(0.0, E_WEB_RESTRAINED)["EI"] > st0["EI"], "restrained skin stiffer")
    ok(wing_section_stiffness(0.0, t_faces=2 * st0["t_faces"])["GJ"] > st0["GJ"], "thicker faces, stiffer cell")
    ts = tail_section_stiffness()
    ok(ts["EI"] > 0 and ts["GJ"] > 0, "tail stiffness positive")
    ok(abs(sum(m for _, m, _, _ in tail_line_members()) * pd.BOOM_SPACING - HT["m"]) < 1e-9, "tail line = h-tail mass")
    ok(abs(M_FIN_EACH + M_RUDDER_EACH - VT["m"]) < 1e-12 and M_FIN_EACH > 0, "fin split")
    # the root lug closes by construction; the pod shell is sized or says so
    ok(ROOT_FIT["rf"] >= sd.SF_COMPOSITE_ATT - 1e-9 and ROOT_FIT["t"] >= ROOT_FIT["t_req"], "root lug closes")
    ok(ROOT_FIT["sig_allow"] == min(SIG_BRG_FLIGHT, SIG_BRG_SOAK), "root lug on the governing bearing value")
    ok(panel_areal(POD_CAND) >= panel_areal(POD_CAND_MIN) - 1e-12, "pod shell at or above its floor")
    ok(POD["rf"] >= 1.0 or POD_CAND == POD["cand_floor"], "pod shell RF >= 1 unless nothing closes")
    # the curved-shell method (R-LAM-16): textbook limits and the ordering against the flat bound
    E_i, nu_i, t_i, R_i = 70e9, 0.3, 1e-3, 0.5
    Q_i = E_i * t_i / (1 - nu_i * nu_i)
    A_iso = [[Q_i, nu_i * Q_i, 0.0], [nu_i * Q_i, Q_i, 0.0], [0.0, 0.0, Q_i * (1 - nu_i) / 2]]
    ok(abs(nx_cl_cylinder(A_iso, Diso, R_i, 1.0)
           / (E_i * t_i * t_i / (R_i * math.sqrt(3 * (1 - nu_i * nu_i)))) - 1) < 0.01,
       "orthotropic cylinder reduces to the classical E t^2 / (R sqrt(3(1-nu^2)))")
    g_iso, phi_iso, _ = sp8007_gamma_ortho(A_iso, Diso, R_i)
    ok(abs(phi_iso / (math.sqrt(R_i / t_i) / SP8007_PHI_ISO) - 1) < 0.03 and 0.0 < g_iso < 1.0,
       "SP-8007 orthotropic phi reduces to sqrt(R/t)/16 for an isotropic wall")
    for r_ in (POD["curved"], POD["floor"], POD["flat"]):
        Pc = props(r_["cand"], "ETW soak")
        A_, D_ = Pc["lm"]["A"], Pc["D"]
        flat_cl = nx_cr(D_, SHELL_BAY_L, POD_PANEL_B)
        ok(abs(nx_cl_curved_panel(A_, D_, float("inf"), SHELL_BAY_L, POD_PANEL_B) / flat_cl - 1) < 1e-9,
           f"curved panel = flat plate at R = inf ({cand_str(r_['cand'])})")
        ok(abs(nx_cl_curved_panel(A_, D_, 1e4 * R_POD, SHELL_BAY_L, POD_PANEL_B) / flat_cl - 1) < 1e-3,
           f"curved panel -> flat plate as R -> inf ({cand_str(r_['cand'])})")
        ok(abs(nx_cl_cylinder(A_, D_, 1e6 * R_POD, SHELL_BAY_L) / (math.pi ** 2 * D_[0][0] / SHELL_BAY_L ** 2) - 1)
           < 1e-3, f"cylinder bay -> wide column pi^2 D11 / L^2 as R -> inf ({cand_str(r_['cand'])})")
        ok(nx_cl_curved_panel(A_, D_, R_POD, SHELL_BAY_L, POD_PANEL_B) > flat_cl
           and r_["bay"]["Ncl"] > flat_cl, f"curvature raises the classical load ({cand_str(r_['cand'])})")
        ok(r_["bay"]["Ncr"] > r_["Ncr_flat"] and r_["rf"] >= r_["rf_flat"] - 1e-12,
           f"curved critical exceeds the flat bound on the same laminate ({cand_str(r_['cand'])})")
        ok(0.0 < r_["bay"]["gamma"] <= 1.0 and r_["bay"]["gamma"] <= r_["bay"]["gamma_bend"], "knockdowns in (0, 1]")
    Sx = POD["curved"]["bay"]["Ncr"]
    ok(abs(sandwich_cylinder(2.0 * Sx, Sx)[0] - Sx) < 1e-6 * Sx and sandwich_cylinder(Sx, float("inf"))[0] == Sx,
       "SP-8007 sandwich reduction continuous at V = 1, identity for a monolithic wall")
    ok(panel_areal(POD_CAND) <= panel_areal(POD_CAND_FLAT) + 1e-12 and M_POD_CURVATURE_CREDIT >= -1e-12,
       "the curved method never lays more than the flat bound")
    ok(abs(M_POD_LAM - sum(v for _, v in POD["rows"])) < 1e-12, "pod row sum")
    # revision 3: the real pod, loft's frames, one pack load set (A-8, A-9, A-10)
    ok(abs(A_POD_WET - LOFT_POD_WET_FRAC * math.pi * pd.D_POD_EQ * pd.L_POD) < 1e-12, "shell laid on loft's area")
    ok((M_POD_LAM > M_POD_LAM_PD_AREA) == (A_POD_WET > A_POD_WET_PD), "more area, more pod")
    ok(abs(M_POD_AREA_DELTA - (A_POD_WET - A_POD_WET_PD) * (panel_areal(POD_CAND) + PAINT_KG_M2)) < 1e-9,
       "the area delta is shell + paint on the extra area, nothing else")
    ok(all(b[2] > 0 for b in _BAYS) and abs(SHELL_BAY_L - max(b[2] for b in _BAYS)) < 1e-12, "stations ascend; longest bay")
    ok(sum(1 for k in FRAME_KIND.values() if k == "carry-through") == 2
       and sum(1 for k in FRAME_KIND.values() if k.startswith("pack")) == 2, "loft's table: 2 pick-ups, 2 retention")
    ok(abs(KEEL_SPAN - (X_RET_AFT - X_RET_FWD)) < 1e-12 and KEEL_SPAN >= PACK_L, "keel spans the retention frames, pack between")
    ok(abs(KEEL["M"] - P_PACK_DOWN * (2 * KEEL_SPAN - min(PACK_L, KEEL_SPAN)) / 8) < 1e-9, "keel moment, partial UDL")
    ok(abs(N_DOWN_ULT - SF_ULT * max(sd.N_LIMIT_POS, sd.N_CRASH_DOWN)) < 1e-12, "down case = the larger ultimate")
    ok(abs(P_PACK_CRASH - sd.SF_ULT * sd.N_CRASH_FWD * pd.PACK_MASS * pd.G0) < 1e-9, "crash load = sd 4c")
    import io as _io, contextlib as _cl
    with _cl.redirect_stdout(_io.StringIO()):
        _jt = sd.joint_report(MO_ULT[0], SH_ULT[0])
    ok(isinstance(_jt, dict) and abs(_jt["P_shoe"] - P_SHOE) < 1e-6 and abs(_jt["P_crash"] - P_PACK_CRASH) < 1e-6,
       "the shoe (corner peak) and crash loads are sd's own 4b / 4c returns")
    ok(A_RAIL > A_RAIL_MEAN_SL and abs(P_PACK_LAUNCH / P_SHOE - pd.PACK_MASS / MTOW) < 1e-12, "pack's share of the shoe")
    ok(PACK_AFT_FRAME["rf"] >= 1.0 and PACK_AFT_FRAME["t"] >= PACK_AFT_FRAME["t_req"], "pack-aft frame closes")
    ok(KEEL["n_cap"] * KEEL_CAP_W * T_UD >= max(KEEL["A_bend"], KEEL["A_launch"]) - 1e-15, "keel caps carry both cases")
    ok(abs(RETENTION_SPLIT["frames_lam_in_pod_row"] - (_row(POD["rows"], "gimbal/pack bulkhead")
                                                       + PACK_AFT_FRAME["m"])) < 1e-12, "retention split bookkeeping")
    ok(abs(_row(POD["rows"], "ring frames") - (sum(1 for k in FRAME_KIND.values() if k == "ring") * 2 * math.pi * R_POD
                                               * FRAME_W * FRAME_PLIES * TW["areal"] + PACK_AFT_FRAME["m"])) < 1e-12,
       "ring-frame row = loft's light frames + the pack-aft frame")
    # convergence bookkeeping
    for f_, u, v, ref, sym, note, d, r, ok_ in CONVERGENCE:
        ok(abs(d - (v - ref)) < 1e-12 and ok_ == (abs(r) <= CONV_TOL), f"convergence row {f_}")
    ok(BOOM is None or BOOM["k"] >= BOOM_K_MIN, "the adopted tube is wound")
    if verbose:
        say(f"\n  selfcheck: {n} assertions passed.")
    return n


ASSUMPTIONS = [
    ("Vf 0.45 and 3 % voids (wet, bagged); Vf 0.58 and 1 % (prepreg tube); 200 / 125 g/m^2 fabrics",
     "the process the laminae are built on; R-LAM-1 measures it."),
    ("fibre E2 15 GPa, G12 15 GPa, radial CTE; resin CTE; eta_align 0.92, crimp 0.90, eta_Xt 0.70 / 0.80",
     "micromechanics inputs not on the datasheets."),
    ("Yt 35, Yc 120, S12 55 MPa class means; misalignment 2.5 deg for the kink band; bearing 480 MPa",
     "wet-laid class means; R-LAM-2..4 replace them."),
    ("CV 8 % / 10 % / 12 % (fibre / matrix / adhesive), reference voids 1 %, 2 %/1 % fibre void knockdown, "
     "CTD tension 0.95", "the scatter and knockdown inputs of the chain; Judd & Wright and CMH-17 cited where not assumed."),
    ("resin dry Tg 55 / 85 C by cure state, 1.2 % moisture, post-cure 20 K below the Tg it makes",
     "TDS class; R-LAM-5 measures by DMA."),
    ("paint absorptances 0.90 / 0.60 / 0.40 / 0.25, emissivity 0.90, sky 20 K below ambient, 2 m/s breeze; "
     "light grey ADOPTED", "the soak case; R-LAM-6 measures the finish."),
    ("PMI core 52 kg/m^3 (E 75, G 24 MPa, 0.8 MPa shear), 0.10 kg/m^2 resin per face, core retention = resin's",
     "datasheet class; R-LAM-7."),
    ("minimum gauge: 1 ply a face, 2-ply monolithic floor; rib pitch search capped at 600 mm; ribs 1+1 on 3 mm",
     "handling and shape-holding; the skin is minimum-gauge everywhere, so these set the wing mass."),
    ("pod shell floor 1+1 on 3 mm, frames 2 plies x 40 mm on loft's stations, 50 % section past cutouts, keel 40 mm "
     "deep run 60 mm past each retention frame, 20 mm bearing flange on the pack-aft frame, CF fatigue threshold 0.60",
     "pod construction; the stations and the wetted fraction are loft's (CITED snapshots, section 4)."),
    ("pod bay = a cylinder of pd's D_POD_EQ, SS at the frames; SP-8007 axial knockdown extrapolated below its "
     "R/t band; peak Nx and peak q combined on one bay; shear curvature not credited",
     "the curved-shell method of section 4; R-LAM-16 is the test that validates it."),
    ("root lug on the LOWER of the flight and soak bearing values; wound boom tube (>= 1 woven +/-45 a side)",
     "the thermal lag of a thick pad after a soaked launch; the tube decision of v1 cross-audit A-36."),
    ("adhesive 25 MPa, G 1.0 GPa, 0.20 mm, Tg 100 C, x1.5 fillet; paint 0.08 kg/m^2; OHT 0.55; e/D 3, p/D 4, 20:1 ramps",
     "joint and finish class figures; R-LAM-8 and R-LAM-13 test them."),
    ("aileron/elevator/rudder 1+1 on 2 mm with a 2-ply hinge web, 30 g/m hinges; 5 h-tail ribs; tail posts half a socket",
     "control-surface build-up."),
    ("NACA 4-digit thickness form for the SD7062's areas, arcs and web heights",
     "layer 1 holds no ordinates; `loft` replaces it."),
]


def main():
    say("=" * 88)
    say("FISCHER 26E — LAYER 3: COMPOSITE LAMINATES, ALLOWABLES, STRUCTURAL DETAIL (`lam`)")
    say("=" * 88)
    environment_report()
    materials_report()
    wing_report()
    pod_report()
    tail_report()
    joint_report()
    convergence_report()
    coupon_report()
    findings_report()
    selfcheck()
    say()
    say("=" * 88)
    say("ASSUMPTIONS THAT ARE NOT DERIVED OR CITED")
    say("=" * 88)
    for a, why in ASSUMPTIONS:
        say(f"  * {a}\n      {why}")


if __name__ == "__main__":
    main()
